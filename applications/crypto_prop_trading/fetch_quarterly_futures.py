"""Fetch Binance USDT-M DATED QUARTERLY delivery-contract klines, per contract (BUILT FRESH).

Why per-contract and not /fapi/v1/continuousKlines?contractType=CURRENT_QUARTER:
  the stitched series has no explicit expiry attached to each bar, so DTE, roll-day
  contamination and post-settlement bars all have to be *inferred*.  Every delivered contract
  is still served by /fapi/v1/klines under its own symbol (BTCUSDT_210326 ...), with the expiry
  encoded in the symbol, so the cleanest construction is one series per contract plus an
  explicit expiry calendar.  The stitched series is fetched too, ONLY as a cross-check.

Also fetched here (cached under data/crypto_quarterly/):
  * the hourly SPOT and PERP tails for 2026-08 (the on-disk crypto_perpbasis panels stop
    2026-07-31; the quarterlies and funding run to 2026-08-31)
  * 1-minute Vision bars (15th of each month of each contract's life) for a Roll (1984)
    half-spread estimate on the quarterly leg itself -- the quarterlies are thinner than the
    perp, so the perp half-spread must not be borrowed for them.

Session/retry pattern reused in spirit from applications/problem7_statarb_perpbasis/fetch_data.py.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import pathlib
import re
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_quarterly"
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "roll_1m").mkdir(exist_ok=True)

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
KCOLS = ["open_time_ms", "open", "high", "low", "close", "volume", "close_time_ms",
         "quote_volume", "n_trades", "tb_base", "tb_quote", "ignore"]
PAIRS = ["BTCUSDT", "ETHUSDT"]
FAPI = "https://fapi.binance.com"
SAPI = "https://api.binance.com"
VISION = "https://data.binance.vision/data"


def _get(url, params=None, tries=6, timeout=60):
    for k in range(tries):
        try:
            r = S.get(url, params=params, timeout=timeout)
            if r.status_code == 200:
                return r
            if r.status_code in (418, 429):
                time.sleep(10 * (k + 1))
                continue
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"GET failed: {url} {params}")


def last_friday(year: int, month: int) -> dt.date:
    d = dt.date(year, month, 1)
    nxt = dt.date(year + (month == 12), (month % 12) + 1, 1)
    d = nxt - dt.timedelta(days=1)
    while d.weekday() != 4:
        d -= dt.timedelta(days=1)
    return d


def expected_calendar(first=(2021, 3), last=(2026, 12)):
    out = []
    y, m = first
    while (y, m) <= last:
        out.append(last_friday(y, m))
        m += 3
        if m > 12:
            m -= 12
            y += 1
    return out


def list_vision_quarterlies():
    r = _get("https://s3-ap-northeast-1.amazonaws.com/data.binance.vision",
             params={"delimiter": "/", "prefix": "data/futures/um/monthly/klines/", "max-keys": 1000})
    pre = re.findall(r"<Prefix>data/futures/um/monthly/klines/([^<]+)/</Prefix>", r.text)
    # follow continuation if truncated
    while "<IsTruncated>true</IsTruncated>" in r.text:
        nxt = re.search(r"<NextMarker>([^<]+)</NextMarker>", r.text)
        if not nxt:
            # S3 v1 listing without NextMarker: use last key/prefix
            nxt_marker = pre[-1] if pre else None
            if nxt_marker is None:
                break
            marker = f"data/futures/um/monthly/klines/{nxt_marker}/"
        else:
            marker = nxt.group(1)
        r = _get("https://s3-ap-northeast-1.amazonaws.com/data.binance.vision",
                 params={"delimiter": "/", "prefix": "data/futures/um/monthly/klines/",
                         "max-keys": 1000, "marker": marker})
        pre += re.findall(r"<Prefix>data/futures/um/monthly/klines/([^<]+)/</Prefix>", r.text)
    q = sorted({p for p in pre if re.fullmatch(r"(BTCUSDT|ETHUSDT)_\d{6}", p)})
    return q


def klines(url, params):
    """Page through klines from startTime=0 until exhausted."""
    rows, start = [], 0
    while True:
        p = dict(params, startTime=start, limit=1500)
        r = _get(url, p)
        js = r.json() if r is not None else []
        if not js:
            break
        rows += js
        if len(js) < 1500:
            break
        start = js[-1][0] + 1
        time.sleep(0.15)
    if not rows:
        return pd.DataFrame(columns=KCOLS)
    df = pd.DataFrame(rows, columns=KCOLS)
    for c in KCOLS:
        df[c] = pd.to_numeric(df[c])
    df = df.drop_duplicates("open_time_ms").sort_values("open_time_ms").reset_index(drop=True)
    return df


def fetch_contract(sym: str):
    for iv in ("1d", "1h"):
        f = OUT / f"{sym}_{iv}.csv"
        if f.exists():
            continue
        df = klines(f"{FAPI}/fapi/v1/klines", dict(symbol=sym, interval=iv))
        df.to_csv(f, index=False)
        print(f"  {sym} {iv}: {len(df)} bars "
              f"{dt.datetime.fromtimestamp(df.open_time_ms.iloc[0]/1000, dt.timezone.utc):%Y-%m-%d %H:%M}"
              f" .. {dt.datetime.fromtimestamp(df.open_time_ms.iloc[-1]/1000, dt.timezone.utc):%Y-%m-%d %H:%M}",
              flush=True)


def fetch_stitched(pair: str):
    for ct in ("CURRENT_QUARTER", "NEXT_QUARTER"):
        for iv in ("1d", "1h"):
            f = OUT / f"{pair}_stitched_{ct}_{iv}.csv"
            if f.exists():
                continue
            df = klines(f"{FAPI}/fapi/v1/continuousKlines", dict(pair=pair, contractType=ct, interval=iv))
            df.to_csv(f, index=False)
            print(f"  {pair} stitched {ct} {iv}: {len(df)} bars", flush=True)


def fetch_tails(pair: str):
    """Hourly spot + perp for 2026-08-01..2026-09-01 (extends the on-disk 1h panels)."""
    for leg, url in (("spot", f"{SAPI}/api/v3/klines"), ("perp", f"{FAPI}/fapi/v1/klines")):
        f = OUT / f"{pair}_{leg}_1h_tail2026-08.csv"
        if f.exists():
            continue
        start = int(dt.datetime(2026, 7, 25, tzinfo=dt.timezone.utc).timestamp() * 1000)
        end = int(dt.datetime(2026, 9, 2, tzinfo=dt.timezone.utc).timestamp() * 1000)
        rows, s = [], start
        while s < end:
            r = _get(url, dict(symbol=pair, interval="1h", startTime=s, endTime=end, limit=1000))
            js = r.json()
            if not js:
                break
            rows += js
            s = js[-1][0] + 1
            if len(js) < 1000:
                break
        df = pd.DataFrame(rows, columns=KCOLS)
        for c in KCOLS:
            df[c] = pd.to_numeric(df[c])
        df.to_csv(f, index=False)
        print(f"  {pair} {leg} 1h tail: {len(df)} bars", flush=True)


def roll_days_for(sym: str, first_ms: int, last_ms: int):
    d0 = dt.datetime.fromtimestamp(first_ms / 1000, dt.timezone.utc).date()
    d1 = dt.datetime.fromtimestamp(last_ms / 1000, dt.timezone.utc).date()
    days = []
    y, m = d0.year, d0.month
    while dt.date(y, m, 1) <= d1:
        d = dt.date(y, m, 15)
        if d0 + dt.timedelta(days=2) <= d <= d1 - dt.timedelta(days=2):
            days.append(d)
        m += 1
        if m > 12:
            m = 1
            y += 1
    return days


def fetch_roll_1m(sym: str):
    """Roll (1984) half-spread on real 1-minute bars of the contract itself.

    halfspread = sqrt(-cov(r_t, r_{t-1})) on 1m log returns (same estimator as
    problem7_statarb_perpbasis/cost_model.py::roll_halfspread, re-implemented here so that
    this file has no import dependency on that thread's lib.py).
    """
    f = OUT / "roll_1m" / f"{sym}_roll.json"
    if f.exists():
        return json.loads(f.read_text())
    d = pd.read_csv(OUT / f"{sym}_1d.csv")
    days = roll_days_for(sym, int(d.open_time_ms.iloc[0]), int(d.open_time_ms.iloc[-1]))
    vals, used = [], []
    for day in days:
        url = f"{VISION}/futures/um/daily/klines/{sym}/1m/{sym}-1m-{day:%Y-%m-%d}.zip"
        r = _get(url, timeout=90)
        time.sleep(0.05)
        if r is None:
            continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        raw = z.read(z.namelist()[0]).decode()
        a = np.genfromtxt(io.StringIO(raw), delimiter=",", dtype=float, invalid_raise=False)
        if a.ndim != 2 or a.shape[0] < 200:
            continue
        cl = a[:, 4]
        cl = cl[np.isfinite(cl) & (cl > 0)]
        r_ = np.diff(np.log(cl))
        cv = float(np.mean((r_[1:] - r_.mean()) * (r_[:-1] - r_.mean())))
        used.append(str(day))
        vals.append(float(np.sqrt(-cv)) if cv < 0 else None)
    out = dict(symbol=sym, days=used, halfspread=vals,
               median_hs=float(np.median([v for v in vals if v is not None])) if any(v is not None for v in vals) else None,
               n_neg_cov=sum(v is not None for v in vals), n_days=len(used))
    f.write_text(json.dumps(out, indent=1))
    print(f"  {sym} roll: n={out['n_days']} neg_cov={out['n_neg_cov']} median_hs={out['median_hs']}", flush=True)
    return out


def main():
    t0 = time.time()
    q = list_vision_quarterlies()
    cal = expected_calendar()
    print(f"Vision lists {len(q)} BTC/ETH quarterly contracts: {q}")
    print(f"expected last-Friday calendar 2021Q1..2026Q4: {[str(c) for c in cal]}")
    codes = sorted({s.split('_')[1] for s in q})
    exp_codes = [f"{c:%y%m%d}" for c in cal]
    print("calendar match:", codes == exp_codes, "| only-in-vision:", sorted(set(codes) - set(exp_codes)),
          "| only-in-calendar:", sorted(set(exp_codes) - set(codes)))
    # live exchangeInfo for the currently listed ones (onboard/delivery timestamps)
    info = _get(f"{FAPI}/fapi/v1/exchangeInfo").json()
    live = {s["symbol"]: dict(contractType=s["contractType"], onboardDate=s.get("onboardDate"),
                              deliveryDate=s.get("deliveryDate"), status=s["status"],
                              tickSize=[f["tickSize"] for f in s["filters"] if f["filterType"] == "PRICE_FILTER"][0])
            for s in info["symbols"] if s["pair"] in PAIRS and s["contractType"] in ("CURRENT_QUARTER", "NEXT_QUARTER")}
    (OUT / "live_exchangeinfo_quarterlies.json").write_text(json.dumps(
        dict(fetched_utc=dt.datetime.now(dt.timezone.utc).isoformat(), symbols=live), indent=1))
    print("live quarterlies:", json.dumps(live))
    (OUT / "contracts.json").write_text(json.dumps(dict(contracts=q, calendar=[str(c) for c in cal]), indent=1))
    for sym in q:
        fetch_contract(sym)
    for pair in PAIRS:
        fetch_stitched(pair)
        fetch_tails(pair)
    for sym in q:
        try:
            fetch_roll_1m(sym)
        except Exception as e:  # noqa: BLE001
            print(f"  {sym} roll FAILED: {e}", flush=True)
    print(f"done in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
