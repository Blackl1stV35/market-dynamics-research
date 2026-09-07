#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Binance Vision archive fetcher for the cross-sectional factor candidate.
=======================================================================

NEW CODE (built fresh for paper_candidate_xsec_size_momentum_volume_factors.py).  Modelled on
applications/problem7_statarb_perpbasis/fetch_data.py (Session + retry-on-418/429/5xx pattern)
and scan_universe.py (enumerate the whole universe, keep raw data on disk, derive later), but the
SOURCE is different: data.binance.vision's public S3 bucket, listed via the S3 ListObjects XML API
with `delimiter=/` + `marker` pagination, and downloaded as MONTHLY 1d-kline zips.  This is the
only public Binance source that RETAINS DELISTED SYMBOLS (BCCUSDT 2017-11..2018-11, VENUSDT,
WAVESUSDT ...), which is what makes the panel survivorship-bias-free.  The REST API
(/api/v3/klines) was NOT used for the panel because it serves only currently-listed symbols.

Three stages (all resumable, all idempotent, all keyless):
    spot     data/spot/monthly/klines/<SYM>/1d/<SYM>-1d-YYYY-MM.zip   -> spot_1d/<SYM>.csv
    um       data/futures/um/monthly/klines/<SYM>/1d/  (FIRST and LAST month only) -> um_meta.json
             = exact first / last trading day of every USDT-M perpetual, incl. delisted ones.
             (A perp's existence at week w is what makes the short leg REAL.)
    funding  data/futures/um/monthly/fundingRate/<SYM>/<SYM>-fundingRate-YYYY-MM.zip
             -> um_funding/<SYM>.csv   (real settlement history, every USDT-M perp)

Timestamp-unit gotcha handled here (verified 2026-09-08 on BTCUSDT-1d-2025-06.zip): Binance
switched the archive timestamp columns from MILLISECONDS to MICROSECONDS starting with the
2025-01 files.  Every timestamp > 1e14 is divided by 1000 so the on-disk CSVs are uniformly ms.

Output -> data/crypto_xsec_vision/
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import io
import json
import pathlib
import re
import sys
import threading
import time
import zipfile

import numpy as np
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_xsec_vision"
OUT.mkdir(parents=True, exist_ok=True)
SPOT_DIR = OUT / "spot_1d"
SPOT_DIR.mkdir(exist_ok=True)
FUND_DIR = OUT / "um_funding"
FUND_DIR.mkdir(exist_ok=True)
SPOT_MANIFEST = OUT / "spot_manifest.json"
UM_META = OUT / "um_meta.json"
FUND_MANIFEST = OUT / "um_funding_manifest.json"
FETCH_LOG = OUT / "fetch_log.txt"

S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
DL = "https://data.binance.vision/"
WORKERS = 24

KLINE_COLS = ["open_time_ms", "open", "high", "low", "close", "volume", "close_time_ms",
              "quote_volume", "trades", "tb_base", "tb_quote", "ignore"]

_tls = threading.local()
_log_lock = threading.Lock()


def log(*a):
    s = " ".join(str(x) for x in a)
    with _log_lock:
        print(s, flush=True)
        with FETCH_LOG.open("a", encoding="utf-8") as f:
            f.write(s + "\n")


def sess() -> requests.Session:
    s = getattr(_tls, "s", None)
    if s is None:
        s = requests.Session()
        s.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
        _tls.s = s
    return s


def _get(url, params=None, tries=6, timeout=60):
    """REUSED PATTERN from problem7_statarb_perpbasis/fetch_data.py::_get (retry/back-off)."""
    last = None
    for i in range(tries):
        try:
            r = sess().get(url, params=params, timeout=timeout)
        except Exception as e:                                        # noqa: BLE001
            last = e
            time.sleep(1.5 * (i + 1))
            continue
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return r
        if r.status_code in (418, 429, 500, 502, 503, 504):
            time.sleep(2.0 * (i + 1))
            continue
        raise RuntimeError(f"{url} {r.status_code} {r.text[:200]}")
    raise RuntimeError(f"{url} failed after {tries} tries: {last}")


# ------------------------------------------------------------------ S3 listing
def list_prefixes(prefix: str) -> list[str]:
    """Sub-'directories' directly under `prefix` (S3 CommonPrefixes), fully paginated."""
    out, marker = [], None
    while True:
        p = {"delimiter": "/", "prefix": prefix}
        if marker:
            p["marker"] = marker
        s = _get(S3, params=p).text
        ps = re.findall(r"<Prefix>" + re.escape(prefix) + r"([^/]+)/</Prefix>", s)
        out += ps
        if re.search(r"<IsTruncated>true</IsTruncated>", s):
            nm = re.findall(r"<NextMarker>([^<]+)</NextMarker>", s)
            marker = nm[0] if nm else prefix + ps[-1] + "/"
        else:
            break
    return out


def list_keys(prefix: str) -> list[str]:
    """Object keys directly under `prefix` (zip files only, CHECKSUMs dropped), paginated."""
    out, marker = [], None
    while True:
        p = {"delimiter": "/", "prefix": prefix}
        if marker:
            p["marker"] = marker
        s = _get(S3, params=p).text
        ks = re.findall(r"<Key>([^<]+)</Key>", s)
        out += ks
        if re.search(r"<IsTruncated>true</IsTruncated>", s):
            nm = re.findall(r"<NextMarker>([^<]+)</NextMarker>", s)
            marker = nm[0] if nm else ks[-1]
        else:
            break
    return [k for k in out if k.endswith(".zip")]


# ------------------------------------------------------------------ zip parsing
def _norm_ts(x: np.ndarray) -> np.ndarray:
    """microseconds (2025+ archives) -> milliseconds; ms passes through unchanged."""
    x = x.astype(np.int64)
    return np.where(x > 100_000_000_000_000, x // 1000, x)


def read_kline_zip(content: bytes) -> pd.DataFrame | None:
    try:
        z = zipfile.ZipFile(io.BytesIO(content))
        raw = z.read(z.namelist()[0])
    except Exception:                                                 # noqa: BLE001
        return None
    if not raw.strip():
        return None
    df = pd.read_csv(io.BytesIO(raw), header=None)
    # some newer archives carry a header row
    if isinstance(df.iloc[0, 0], str) and not df.iloc[0, 0].strip().lstrip("-").isdigit():
        df = pd.read_csv(io.BytesIO(raw))
        df.columns = KLINE_COLS[: df.shape[1]]
    else:
        df.columns = KLINE_COLS[: df.shape[1]]
    df["open_time_ms"] = _norm_ts(pd.to_numeric(df["open_time_ms"]).to_numpy())
    df["close_time_ms"] = _norm_ts(pd.to_numeric(df["close_time_ms"]).to_numpy())
    for c in ("open", "high", "low", "close", "volume", "quote_volume", "tb_base", "tb_quote"):
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype(float)
    df["trades"] = pd.to_numeric(df["trades"], errors="coerce").fillna(0).astype(np.int64)
    return df[KLINE_COLS[:-1]]


def read_funding_zip(content: bytes) -> pd.DataFrame | None:
    try:
        z = zipfile.ZipFile(io.BytesIO(content))
        raw = z.read(z.namelist()[0])
    except Exception:                                                 # noqa: BLE001
        return None
    if not raw.strip():
        return None
    df = pd.read_csv(io.BytesIO(raw))
    df.columns = [c.strip() for c in df.columns]
    df["calc_time"] = _norm_ts(pd.to_numeric(df["calc_time"]).to_numpy())
    df["last_funding_rate"] = pd.to_numeric(df["last_funding_rate"], errors="coerce")
    return df


# ------------------------------------------------------------------ universe
# stablecoin / fiat bases (the candidate rule excludes stablecoin-vs-stablecoin pairs; fiat-vs-
# USDT pairs are not cryptocurrencies either).  Anything whose base contains "USD" is treated as
# a dollar-stable, plus this explicit list.
FIAT_STABLE_BASES = {"DAI", "PAX", "UST", "USTC", "EUR", "GBP", "AUD", "RUB", "UAH", "NGN",
                     "BIDR", "IDRT", "VAI", "BKRW", "EURI", "AEUR", "BVND", "BGBP", "USDSB",
                     "TRY", "BRL", "ZAR", "JPY", "ARS", "COP", "MXN", "CZK", "PLN", "RON"}
LEV_SUFFIXES = ("UP", "DOWN", "BULL", "BEAR")


def is_excluded_base(base: str, all_bases: set[str]) -> str | None:
    if "USD" in base:
        return "stablecoin"
    if base in FIAT_STABLE_BASES:
        return "fiat_or_stable"
    for suf in LEV_SUFFIXES:
        if base.endswith(suf) and len(base) > len(suf):
            root = base[: -len(suf)]
            # a real coin whose name happens to end in UP (e.g. JUP) has no <root> sibling
            if root in all_bases or suf in ("BULL", "BEAR"):
                return "leveraged_token"
    return None


def spot_universe() -> tuple[list[str], dict]:
    pre = list_prefixes("data/spot/monthly/klines/")
    usdt = sorted(p for p in pre if p.endswith("USDT") and "_" not in p)
    bases = {p[:-4] for p in usdt}
    keep, excl = [], {}
    for p in usdt:
        why = is_excluded_base(p[:-4], bases)
        if why:
            excl[p] = why
        else:
            keep.append(p)
    return keep, excl


# ------------------------------------------------------------------ stage: spot
def fetch_spot_symbol(sym: str) -> dict:
    keys = list_keys(f"data/spot/monthly/klines/{sym}/1d/")
    months = sorted(re.findall(rf"{sym}-1d-(\d{{4}}-\d{{2}})\.zip$", k)[0] for k in keys)
    dfs, missing = [], []
    for k in keys:
        r = _get(DL + k)
        if r.status_code != 200:
            missing.append(k)
            continue
        df = read_kline_zip(r.content)
        if df is None or df.empty:
            missing.append(k)
            continue
        dfs.append(df)
    if not dfs:
        return dict(sym=sym, months=months, n_rows=0, missing=missing)
    df = pd.concat(dfs, ignore_index=True).sort_values("open_time_ms")
    df = df.drop_duplicates("open_time_ms", keep="last").reset_index(drop=True)
    df.to_csv(SPOT_DIR / f"{sym}.csv", index=False)
    return dict(sym=sym, months=months, n_months=len(months), n_rows=int(df.shape[0]),
                first_ms=int(df["open_time_ms"].iloc[0]), last_ms=int(df["open_time_ms"].iloc[-1]),
                missing=missing)


def stage_spot():
    syms, excl = spot_universe()
    man = json.loads(SPOT_MANIFEST.read_text()) if SPOT_MANIFEST.exists() else {}
    man.setdefault("_excluded", excl)
    man["_universe_listed_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    man["_n_usdt_prefixes"] = len(syms) + len(excl)
    todo = [s for s in syms if s not in man or not (SPOT_DIR / f"{s}.csv").exists()]
    log(f"[spot] {len(syms)} USDT spot symbols after exclusions ({len(excl)} excluded); "
        f"{len(todo)} to fetch")
    t0 = time.time()
    done = 0
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(fetch_spot_symbol, s): s for s in todo}
        for f in cf.as_completed(futs):
            s = futs[f]
            try:
                man[s] = f.result()
            except Exception as e:                                    # noqa: BLE001
                man[s] = dict(sym=s, error=str(e)[:300])
                log(f"[spot] ERROR {s}: {e}")
            done += 1
            if done % 25 == 0 or done == len(todo):
                log(f"[spot] {done}/{len(todo)}  {time.time()-t0:.0f}s")
                SPOT_MANIFEST.write_text(json.dumps(man, indent=0))
    SPOT_MANIFEST.write_text(json.dumps(man, indent=0))
    log(f"[spot] done in {time.time()-t0:.0f}s")


# ------------------------------------------------------------------ stage: um meta
def fetch_um_symbol(sym: str) -> dict:
    keys = list_keys(f"data/futures/um/monthly/klines/{sym}/1d/")
    months = sorted(re.findall(rf"{sym}-1d-(\d{{4}}-\d{{2}})\.zip$", k)[0] for k in keys)
    if not months:
        return dict(sym=sym, n_months=0)
    out = dict(sym=sym, n_months=len(months), first_month=months[0], last_month=months[-1])
    for tag, m in (("first", months[0]), ("last", months[-1])):
        r = _get(DL + f"data/futures/um/monthly/klines/{sym}/1d/{sym}-1d-{m}.zip")
        df = read_kline_zip(r.content) if r.status_code == 200 else None
        if df is not None and not df.empty:
            out[f"{tag}_day_ms"] = int(df["open_time_ms"].iloc[0] if tag == "first"
                                       else df["open_time_ms"].iloc[-1])
    return out


def stage_um():
    pre = list_prefixes("data/futures/um/monthly/klines/")
    syms = sorted(p for p in pre if p.endswith("USDT") and "_" not in p)
    meta = json.loads(UM_META.read_text()) if UM_META.exists() else {}
    todo = [s for s in syms if s not in meta]
    log(f"[um] {len(syms)} USDT-M perpetual symbols in the archive; {len(todo)} to fetch")
    t0 = time.time()
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(fetch_um_symbol, s): s for s in todo}
        for i, f in enumerate(cf.as_completed(futs), 1):
            s = futs[f]
            try:
                meta[s] = f.result()
            except Exception as e:                                    # noqa: BLE001
                meta[s] = dict(sym=s, error=str(e)[:300])
                log(f"[um] ERROR {s}: {e}")
            if i % 50 == 0 or i == len(todo):
                log(f"[um] {i}/{len(todo)}  {time.time()-t0:.0f}s")
                UM_META.write_text(json.dumps(meta, indent=0))
    # cross-check against the live exchangeInfo onboardDate where the symbol still exists
    try:
        j = _get("https://fapi.binance.com/fapi/v1/exchangeInfo").json()
        live = {x["symbol"]: x for x in j["symbols"]
                if x.get("quoteAsset") == "USDT" and x.get("contractType") == "PERPETUAL"}
        n_ok = n_chk = 0
        for s, m in meta.items():
            if s in live and "first_day_ms" in m:
                n_chk += 1
                ob = int(live[s]["onboardDate"])
                m["onboard_ms_live"] = ob
                m["first_day_vs_onboard_days"] = (m["first_day_ms"] - ob) / 86_400_000
                if abs(m["first_day_vs_onboard_days"]) <= 1.5:
                    n_ok += 1
        meta["_onboard_crosscheck"] = dict(checked=n_chk, within_1_5_days=n_ok,
                                           live_usdt_perps=len(live))
        log(f"[um] onboardDate cross-check: {n_ok}/{n_chk} archive first-days within 1.5 d of "
            f"the live onboardDate")
    except Exception as e:                                            # noqa: BLE001
        log(f"[um] exchangeInfo cross-check failed: {e}")
    UM_META.write_text(json.dumps(meta, indent=0))
    log(f"[um] done in {time.time()-t0:.0f}s")


# ------------------------------------------------------------------ stage: funding
def fetch_funding_symbol(sym: str) -> dict:
    keys = list_keys(f"data/futures/um/monthly/fundingRate/{sym}/")
    dfs, missing = [], []
    for k in keys:
        r = _get(DL + k)
        if r.status_code != 200:
            missing.append(k)
            continue
        df = read_funding_zip(r.content)
        if df is None or df.empty:
            missing.append(k)
            continue
        dfs.append(df)
    if not dfs:
        return dict(sym=sym, n_rows=0, n_files=len(keys), missing=missing)
    df = pd.concat(dfs, ignore_index=True).sort_values("calc_time")
    df = df.drop_duplicates("calc_time", keep="last").reset_index(drop=True)
    df.to_csv(FUND_DIR / f"{sym}.csv", index=False)
    return dict(sym=sym, n_rows=int(df.shape[0]), n_files=len(keys),
                first_ms=int(df["calc_time"].iloc[0]), last_ms=int(df["calc_time"].iloc[-1]),
                missing=missing)


def stage_funding():
    meta = json.loads(UM_META.read_text())
    syms = sorted(s for s in meta if not s.startswith("_") and meta[s].get("n_months", 0) > 0)
    man = json.loads(FUND_MANIFEST.read_text()) if FUND_MANIFEST.exists() else {}
    todo = [s for s in syms if s not in man]
    log(f"[funding] {len(syms)} perp symbols; {len(todo)} to fetch")
    t0 = time.time()
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(fetch_funding_symbol, s): s for s in todo}
        for i, f in enumerate(cf.as_completed(futs), 1):
            s = futs[f]
            try:
                man[s] = f.result()
            except Exception as e:                                    # noqa: BLE001
                man[s] = dict(sym=s, error=str(e)[:300])
                log(f"[funding] ERROR {s}: {e}")
            if i % 50 == 0 or i == len(todo):
                log(f"[funding] {i}/{len(todo)}  {time.time()-t0:.0f}s")
                FUND_MANIFEST.write_text(json.dumps(man, indent=0))
    FUND_MANIFEST.write_text(json.dumps(man, indent=0))
    log(f"[funding] done in {time.time()-t0:.0f}s")


# ------------------------------------------------------------------ stage: Roll half-spreads
# REUSED PATTERN (re-implemented, not imported) from
# paper_candidate_stablecoin_depeg_reversion_binance.py::_roll_one_day / measure_spreads and its
# results_stablecoin_depeg/roll_halfspread_cache.json "<SYM>|<YYYY-MM-DD>" cache layout:
# Roll (1984) effective half-spread = sqrt(-cov(dp_t, dp_{t-1})) on one UTC day of 1-minute log
# closes, None when the autocovariance is non-negative.  Measured PER SYMBOL-YEAR here (3 days
# sampled evenly inside each calendar year the symbol traded) because a coin's spread in its
# thin first / last months is nothing like its spread at peak liquidity.
ROLL_CACHE = OUT / "roll_halfspread_cache.json"
ROLL_DAYS_PER_SYMBOL_YEAR = 3
VISION_1M = "https://data.binance.vision/data/spot/daily/klines"


def roll_one_day(sym: str, day: str) -> float | None:
    r = _get(f"{VISION_1M}/{sym}/1m/{sym}-1m-{day}.zip")
    if r.status_code != 200:
        return None
    try:
        z = zipfile.ZipFile(io.BytesIO(r.content))
        a = np.genfromtxt(io.BytesIO(z.read(z.namelist()[0])), delimiter=",", dtype=float,
                          invalid_raise=False)
    except Exception:                                                 # noqa: BLE001
        return None
    if a.ndim != 2 or a.shape[0] < 100:
        return None
    cl = a[:, 4]
    cl = cl[np.isfinite(cl) & (cl > 0)]
    if cl.size < 100:
        return None
    r_ = np.diff(np.log(cl))
    cv = float(np.mean((r_[1:] - r_.mean()) * (r_[:-1] - r_.mean())))
    return float(np.sqrt(-cv)) if cv < 0 else None


def stage_roll():
    man = json.loads(SPOT_MANIFEST.read_text())
    cache = json.loads(ROLL_CACHE.read_text()) if ROLL_CACHE.exists() else {}
    jobs = []
    for s, m in man.items():
        if s.startswith("_") or m.get("n_rows", 0) == 0:
            continue
        d0 = pd.Timestamp(m["first_ms"], unit="ms", tz="UTC")
        d1 = pd.Timestamp(m["last_ms"], unit="ms", tz="UTC")
        for y in range(d0.year, d1.year + 1):
            a = max(d0, pd.Timestamp(f"{y}-01-01", tz="UTC"))
            b = min(d1, pd.Timestamp(f"{y}-12-31", tz="UTC"))
            if b < a:
                continue
            # 3 days evenly inside [a, b], avoiding the very first/last day (listing-day chaos)
            span = (b - a).days
            picks = sorted({(a + pd.Timedelta(days=int(round(span * f)))).strftime("%Y-%m-%d")
                            for f in (0.15, 0.5, 0.85)})
            for d in picks:
                key = f"{s}|{d}"
                if key not in cache:
                    jobs.append((s, d, key))
    log(f"[roll] {len(jobs)} symbol-days to measure ({len(cache)} cached)")
    t0 = time.time()
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(roll_one_day, s, d): key for s, d, key in jobs}
        for i, f in enumerate(cf.as_completed(futs), 1):
            key = futs[f]
            try:
                cache[key] = f.result()
            except Exception as e:                                    # noqa: BLE001
                cache[key] = None
                log(f"[roll] ERROR {key}: {e}")
            if i % 200 == 0 or i == len(jobs):
                log(f"[roll] {i}/{len(jobs)}  {time.time()-t0:.0f}s")
                ROLL_CACHE.write_text(json.dumps(cache, indent=0))
    ROLL_CACHE.write_text(json.dumps(cache, indent=0))
    vals = [v for v in cache.values() if v is not None]
    log(f"[roll] done in {time.time()-t0:.0f}s; {len(vals)}/{len(cache)} valid; "
        f"median {np.median(vals)*1e4:.2f} bp, p75 {np.percentile(vals,75)*1e4:.2f} bp")


if __name__ == "__main__":
    stages = sys.argv[1:] or ["spot", "um", "funding", "roll"]
    log(f"=== fetch_vision_xsec {stages} start {dt.datetime.now(dt.timezone.utc).isoformat()}")
    for st in stages:
        {"spot": stage_spot, "um": stage_um, "funding": stage_funding,
         "roll": stage_roll}[st]()
    log(f"=== fetch_vision_xsec done {dt.datetime.now(dt.timezone.utc).isoformat()}")
