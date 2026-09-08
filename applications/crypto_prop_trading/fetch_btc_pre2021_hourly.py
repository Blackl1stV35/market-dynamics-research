#!/usr/bin/env python
"""Fetch Binance BTCUSDT (and ETHUSDT) SPOT 1h klines for 2017-08-17 .. 2021-01-01.

WHY: the on-disk data/crypto_perpbasis/*_1h.csv start 2021-01-01, but Padysak & Vojtko
(2022) sample 2015-10-09..2022-02-03 on Gemini.  Without pre-2021 bars the 22:00-00:00
test cannot distinguish "the effect decayed after publication" from "the effect was never
there on this venue".  Binance spot BTCUSDT starts 2017-08-17, which covers 4.4 of the
paper's 6.3 sample years.  Public, unauthenticated /api/v3/klines.  Real data only.

Writes data/crypto_intraday_seasonality/<SYM>_spot_1h_pre2021.csv in exactly the on-disk
schema so the main script can concatenate it without special-casing.
"""
import pathlib
import sys
import time

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_intraday_seasonality"
OUT.mkdir(parents=True, exist_ok=True)

START = int(pd.Timestamp("2017-08-01T00:00:00Z").value // 1_000_000)
END = int(pd.Timestamp("2021-01-01T00:00:00Z").value // 1_000_000)   # exclusive
COLS = ["open_time_ms", "open", "high", "low", "close", "volume", "close_time_ms",
        "quote_volume", "n_trades"]

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def fetch(sym: str):
    rows, t = [], START
    while t < END:
        r = S.get("https://api.binance.com/api/v3/klines",
                  params=dict(symbol=sym, interval="1h", startTime=t, endTime=END,
                              limit=1000), timeout=60)
        r.raise_for_status()
        k = r.json()
        if not k:
            break
        rows += k
        t = int(k[-1][0]) + 3_600_000
        time.sleep(0.12)
        print(f"\r  {sym} {pd.Timestamp(t, unit='ms', tz='UTC')} n={len(rows)}",
              end="", flush=True)
    df = pd.DataFrame(rows).iloc[:, [0, 1, 2, 3, 4, 5, 6, 7, 8]]
    df.columns = COLS
    for c in COLS:
        df[c] = pd.to_numeric(df[c])
    df["open_time_ms"] = df["open_time_ms"].astype("int64")
    df["close_time_ms"] = df["close_time_ms"].astype("int64")
    df = df[df["open_time_ms"] < END].drop_duplicates("open_time_ms").sort_values("open_time_ms")
    p = OUT / f"{sym}_spot_1h_pre2021.csv"
    df.to_csv(p, index=False)
    print(f"\n  wrote {p}  n={len(df)}  "
          f"{pd.Timestamp(int(df['open_time_ms'].iloc[0]), unit='ms', tz='UTC')} .. "
          f"{pd.Timestamp(int(df['open_time_ms'].iloc[-1]), unit='ms', tz='UTC')}")


def provenance_check(sym: str):
    """Cross-check the EXISTING on-disk 2021+ file against the live public API."""
    old = pd.read_csv(ROOT / "data" / "crypto_perpbasis" / f"{sym}_spot_1h.csv")
    for lab, ts in [("2021-03", "2021-03-01T00:00:00Z"), ("2022-11", "2022-11-01T00:00:00Z"),
                    ("2024-06", "2024-06-01T00:00:00Z"), ("2026-05", "2026-05-01T00:00:00Z")]:
        t0 = int(pd.Timestamp(ts).value // 1_000_000)
        r = S.get("https://api.binance.com/api/v3/klines",
                  params=dict(symbol=sym, interval="1h", startTime=t0, limit=500),
                  timeout=60).json()
        api = pd.DataFrame([{"open_time_ms": int(x[0]), "open": float(x[1]),
                             "close": float(x[4])} for x in r])
        m = old.merge(api, on="open_time_ms", suffixes=("_disk", "_api"))
        do = (m["open_disk"] - m["open_api"]).abs().max()
        dc = (m["close_disk"] - m["close_api"]).abs().max()
        print(f"  {sym} {lab}: matched {len(m)} bars, max|open diff| = {do:.10f}, "
              f"max|close diff| = {dc:.10f}")
        time.sleep(0.2)


if __name__ == "__main__":
    for s in (sys.argv[1:] or ["BTCUSDT", "ETHUSDT"]):
        fetch(s)
    print("\nPROVENANCE: on-disk 2021+ spot file vs live public /api/v3/klines")
    for s in (sys.argv[1:] or ["BTCUSDT"]):
        provenance_check(s)
