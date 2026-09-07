#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Fetch REAL Binance USDT-M funding-rate settlement history for the crypto_lowcap symbols that
have 1-minute klines on disk but NO funding file (LINKUSDT, NEARUSDT, ARBUSDT, 1000PEPEUSDT,
XMRUSDT).  BTCUSDT / ETHUSDT already have funding in data/crypto_perpbasis/.

Written for paper_candidate_liquidation_cascade_reactive_fade.py (1-minute mechanism arm).
This is the ONLY fetch that candidate needed: every other input was already on disk.

Endpoint: GET https://fapi.binance.com/fapi/v1/fundingRate  (public, no auth, limit<=1000)
Output:   data/crypto_lowcap/<SYM>_funding.csv      columns funding_time_ms, funding_time_utc,
                                                    funding_rate  (same schema as
                                                    data/crypto_perpbasis/<SYM>_funding.csv)
          data/crypto_lowcap/<SYM>_fundinginfo.json (from /fapi/v1/fundingInfo; symbols not
                                                    listed there use the exchange default 8h,
                                                    recorded explicitly)
Window:   one settlement before 2024-08-01 00:00 UTC .. past 2026-07-31 23:59 UTC (the exact
          span of the 1-minute npz files).

BUG NOTE (found on the first attempt, 2026-09-07): the first pull broke on `len(page) < 1000`
and stopped at 2025-08-01 -- Binance returned a short page mid-range.  The loop now advances
until a page is EMPTY or its last stamp passes the window end, and asserts the median
settlement interval afterwards.
"""
import json
import pathlib
import time

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "crypto_lowcap"
SYMS = ["LINKUSDT", "NEARUSDT", "ARBUSDT", "1000PEPEUSDT", "XMRUSDT"]
START_MS = 1722470400000 - 8 * 3600 * 1000       # 2024-07-31 16:00 UTC
END_MS = 1785542400000 + 2 * 24 * 3600 * 1000     # 2026-08-03 00:00 UTC (window end + 2d)
# BUG NOTE 2 (second attempt): END_MS was first typed as 1753999140000 (= 2025-07-31, one year
# too early), so the pull "stopped" at 2025-08-02.  The endpoint was never at fault.  The
# assertion on the last stamp below now guards the window end explicitly.
assert pd.to_datetime(END_MS, unit="ms", utc=True).year == 2026
S = requests.Session()


def fetch(sym):
    rows, t = [], START_MS
    for _ in range(100):
        r = S.get("https://fapi.binance.com/fapi/v1/fundingRate",
                  params=dict(symbol=sym, startTime=t, endTime=END_MS, limit=1000), timeout=30)
        r.raise_for_status()
        j = r.json()
        if not j:
            break
        rows.extend(j)
        last = int(j[-1]["fundingTime"])
        if last >= END_MS:
            break
        t = last + 1
        time.sleep(0.25)
    df = pd.DataFrame(rows).drop_duplicates("fundingTime").sort_values("fundingTime")
    ft = df["fundingTime"].astype("int64")
    out = pd.DataFrame(dict(
        funding_time_ms=ft,
        funding_time_utc=pd.to_datetime(ft, unit="ms", utc=True).astype(str),
        funding_rate=df["fundingRate"].astype(float)))
    return out


def main():
    info = S.get("https://fapi.binance.com/fapi/v1/fundingInfo", timeout=30).json()
    fetched = pd.Timestamp.now("UTC").isoformat()
    for s in SYMS:
        df = fetch(s)
        df.to_csv(OUT / f"{s}_funding.csv", index=False)
        fi = next((x for x in info if x["symbol"] == s), None)
        if fi is None:
            fi = {"symbol": s, "fundingIntervalHours": 8,
                  "note": "not listed in /fapi/v1/fundingInfo -> exchange default 8h"}
        fi["fetched_utc"] = fetched
        (OUT / f"{s}_fundinginfo.json").write_text(json.dumps(fi, indent=1))
        gaps = df["funding_time_ms"].diff().dropna() / 3.6e6
        assert abs(gaps.median() - 8.0) < 0.01, f"{s}: median interval {gaps.median()} h"
        assert int(df["funding_time_ms"].iloc[-1]) >= 1785542400000 - 8 * 3600 * 1000, \
            f"{s}: last settlement {df.funding_time_utc.iloc[-1]} is before the window end"
        print(f"{s:13s} {len(df):5d} settlements  {df.funding_time_utc.iloc[0][:16]} .. "
              f"{df.funding_time_utc.iloc[-1][:16]}  median interval {gaps.median():.1f} h "
              f"(min {gaps.min():.1f}, max {gaps.max():.1f})  mean rate {df.funding_rate.mean()*1e4:+.3f} bp")
    print("fetched_utc", fetched)


if __name__ == "__main__":
    main()
