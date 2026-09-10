#!/usr/bin/env python
"""Consolidate a COMPLETE Binance spot 1-minute close series per symbol over the full Uniswap v3
pool span (2021-05-01 .. today) into data/uniswap_v3_lp/binance_1m_full_<SYM>.npz.

Sources, in priority order (all REAL, all public, no auth):
  1. data/uniswap_v3_lp/binance_1m_backfill_<SYM>.npz   (vision monthly zips, 2021-05 .. 2023-12)
  2. data/crosschain_oev/binance_1m_fill_<SYM>.npz      (REST, 2024-01..2024-08 and 2026-08..2026-09)
  3. data/crypto_lowcap/<SYM>_1m.npz                    (2024-08-01 .. 2026-07-31)
  4. data.binance.vision monthly zips for anything still missing (e.g. USDCUSDT, whole span)
  5. /api/v3/klines REST for the ragged tail month

Output columns: open_ms (int64, sorted unique), close (float64).
"""
from __future__ import annotations

import datetime as dt
import io
import json
import pathlib
import sys
import time
import urllib.request
import zipfile

import numpy as np
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
LP = ROOT / "data" / "uniswap_v3_lp"
S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
VISION = "https://data.binance.vision/data/spot/monthly/klines"
DAYV = "https://data.binance.vision/data/spot/daily/klines"


def _norm_ms(x):
    x = np.asarray(x, dtype=np.int64)
    if x.size and x[0] > 1_000_000_000_000_000:
        x = x // 1000
    return x


def _zip_klines(url: str):
    for k in range(4):
        try:
            r = S.get(url, timeout=120)
        except Exception:                                   # noqa: BLE001
            time.sleep(2 * (k + 1)); continue
        if r.status_code == 404:
            return None
        if r.status_code != 200:
            time.sleep(2 * (k + 1)); continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        a = np.genfromtxt(io.BytesIO(z.read(z.namelist()[0])), delimiter=",", usecols=(0, 4), dtype=float, invalid_raise=False)
        if a.ndim != 2 or a.shape[0] < 5:
            return None
        return _norm_ms(a[:, 0]), a[:, 1].astype(float)
    return None


def _rest(sym: str, t0_ms: int, t1_ms: int):
    ts, cl = [], []
    cur = t0_ms
    while cur < t1_ms:
        url = f"https://api.binance.com/api/v3/klines?symbol={sym}&interval=1m&startTime={cur}&endTime={t1_ms - 1}&limit=1000"
        rows = None
        for k in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research/1.0"}), timeout=60) as r:
                    rows = json.loads(r.read())
                break
            except Exception:                               # noqa: BLE001
                time.sleep(2 * (k + 1))
        if not rows:
            break
        for r in rows:
            ts.append(int(r[0])); cl.append(float(r[4]))
        cur = int(rows[-1][0]) + 60_000
        time.sleep(0.1)
    return _norm_ms(ts), np.asarray(cl, float)


def months(a: tuple[int, int], b: tuple[int, int]) -> list[str]:
    y, m = a
    out = []
    while (y, m) <= b:
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            m = 1; y += 1
    return out


def build(sym: str, t_end_ms: int) -> pathlib.Path:
    out = LP / f"binance_1m_full_{sym}.npz"
    T, C = [], []
    for p in (LP / f"binance_1m_backfill_{sym}.npz",
              ROOT / "data" / "crosschain_oev" / f"binance_1m_fill_{sym}.npz",
              ROOT / "data" / "crypto_lowcap" / f"{sym}_1m.npz"):
        if p.exists():
            z = np.load(p)
            T.append(_norm_ms(z["open_ms"])); C.append(np.asarray(z["close"], float))
            print(f"  [{sym}] local {p.name}: {T[-1].size}", flush=True)
    if T:
        T = [np.concatenate(T)]; C = [np.concatenate(C)]
    have = set(T[0].tolist()) if T else set()
    # what calendar months are (materially) missing?
    start = dt.datetime(2021, 5, 1, tzinfo=dt.timezone.utc)
    end = dt.datetime.fromtimestamp(t_end_ms / 1000, dt.timezone.utc)
    for mo in months((start.year, start.month), (end.year, end.month)):
        y, m = int(mo[:4]), int(mo[5:7])
        a = int(dt.datetime(y, m, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
        b = int((dt.datetime(y + (m == 12), (m % 12) + 1, 1, tzinfo=dt.timezone.utc)).timestamp() * 1000)
        b = min(b, t_end_ms)
        want = (b - a) // 60_000
        got = sum(1 for t in range(a, b, 60_000) if t in have)
        if got >= want * 0.98:
            continue
        r = _zip_klines(f"{VISION}/{sym}/1m/{sym}-1m-{mo}.zip")
        if r is None:                                        # current / ragged month -> REST
            r = _rest(sym, a, b)
            src = "rest"
        else:
            src = "vision"
        if r[0].size:
            T.append(r[0]); C.append(r[1]); have |= set(r[0].tolist())
            print(f"  [{sym}] {mo} {src}: {r[0].size} (had {got}/{want})", flush=True)
        else:
            print(f"  [{sym}] {mo} MISSING (had {got}/{want})", flush=True)
        time.sleep(0.05)
    T = np.concatenate(T); C = np.concatenate(C)
    o = np.argsort(T, kind="stable"); T, C = T[o], C[o]
    _, idx = np.unique(T, return_index=True)
    T, C = T[idx], C[idx]
    m = np.isfinite(C) & (C > 0)
    T, C = T[m], C[m]
    np.savez(out, open_ms=T, close=C)
    gaps = int(np.sum(np.diff(T) > 120_000))
    print(f"WROTE {out.name} n={T.size} {dt.datetime.fromtimestamp(T[0] / 1000, dt.timezone.utc)} .. "
          f"{dt.datetime.fromtimestamp(T[-1] / 1000, dt.timezone.utc)}  gaps>2m={gaps}", flush=True)
    return out


def main():
    t_end = int(dt.datetime(2026, 9, 9, tzinfo=dt.timezone.utc).timestamp() * 1000)
    for sym in ("ETHUSDT", "BTCUSDT", "USDCUSDT"):
        build(sym, t_end)


if __name__ == "__main__":
    sys.exit(main())
