"""Fetch Binance SPOT 1h klines for BTCUSDT / ETHUSDT over the full Whale-Alert archive span.

WHY: the on-disk data/crypto_perpbasis/*_1h.csv start 2021-01-01.  The Whale Alert archive starts
2018-09-12.  Pulling 2018-08-01 -> 2026-08-01 fresh from Binance's public, unauthenticated
/api/v3/klines gives ONE consistent price source across the whole span, so that
  * the volatility-spike TARGET definition can be checked on 2018-2020 (pre-trading), and
  * the walk-forward classifier can warm up on 2018-2020,
leaving 2021-01-01..2026-07-31 fully out-of-sample for both.

The overlap with the local file is compared bar-for-bar as a source-consistency bug check.

Endpoint: https://api.binance.com/api/v3/klines  (public, no key)
Output:   data/crypto_whalealert/<SYM>_spot_1h_full.csv   (Binance kline schema, UTC ms)

Run:  python fetch_whale_prices.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import urllib.request

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "data" / "crypto_whalealert"
LOCAL = ROOT / "data" / "crypto_perpbasis"

BASE = "https://api.binance.com/api/v3/klines"
START_MS = int(pd.Timestamp("2018-08-01", tz="UTC").timestamp() * 1000)
END_MS = int(pd.Timestamp("2026-08-01", tz="UTC").timestamp() * 1000)
COLS = ["open_time_ms", "open", "high", "low", "close", "volume", "close_time_ms",
        "quote_volume", "n_trades", "taker_base", "taker_quote", "ignore"]


def get(url: str, tries: int = 6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research/1.0"})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if i == tries - 1:
                raise
            print(f"    retry {i+1} ({e})", flush=True)
            time.sleep(2 * (i + 1))


def fetch(symbol: str) -> pd.DataFrame:
    rows, t = [], START_MS
    while t < END_MS:
        url = f"{BASE}?symbol={symbol}&interval=1h&startTime={t}&endTime={END_MS}&limit=1000"
        b = get(url)
        if not b:
            break
        rows.extend(b)
        t = int(b[-1][0]) + 3_600_000
        if len(rows) % 20000 < 1000:
            print(f"  {symbol} {len(rows):,} bars ... {pd.to_datetime(t, unit='ms')}", flush=True)
        time.sleep(0.12)
    df = pd.DataFrame(rows, columns=COLS)[COLS[:9]]
    for c in COLS[1:6] + COLS[7:9]:
        df[c] = pd.to_numeric(df[c])
    df["open_time_ms"] = df["open_time_ms"].astype("int64")
    df = df.drop_duplicates("open_time_ms").sort_values("open_time_ms").reset_index(drop=True)
    return df


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        p = OUT / f"{sym}_spot_1h_full.csv"
        if p.exists():
            print(f"{sym}: cached {p}")
            df = pd.read_csv(p)
        else:
            df = fetch(sym)
            df.to_csv(p, index=False)
            print(f"{sym}: wrote {p} rows={len(df):,}")
        ts = pd.to_datetime(df.open_time_ms, unit="ms", utc=True)
        print(f"  span {ts.min()} -> {ts.max()}  n={len(df):,}")

        # ---- source-consistency check against the on-disk local file (2021+ overlap)
        lp = LOCAL / f"{sym}_spot_1h.csv"
        chk = {}
        if lp.exists():
            loc = pd.read_csv(lp)
            m = df.merge(loc, on="open_time_ms", suffixes=("_new", "_loc"))
            if len(m):
                d_open = (m.open_new - m.open_loc).abs().max()
                d_close = (m.close_new - m.close_loc).abs().max()
                chk = dict(overlap_bars=int(len(m)), max_abs_open_diff=float(d_open),
                           max_abs_close_diff=float(d_close))
                print(f"  overlap vs local: {len(m):,} bars, "
                      f"max|dopen|={d_open:.8f} max|dclose|={d_close:.8f}")
        meta[sym] = dict(rows=int(len(df)), span=[str(ts.min()), str(ts.max())],
                         local_consistency=chk)
    (OUT / "price_fetch_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
