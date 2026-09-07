#!/usr/bin/env python
"""Fetch LTCUSDT USDT-M perp hourly klines + real funding history from Binance's public API.

WHY: Caporale & Plastun (2020)'s own universe is BTCUSD / ETHUSD / LTCUSD.  This repo's local
crypto_perpbasis panel has BTC and ETH but not LTC, and LTC carries the paper's single strongest
headline (Strategy 1, positive abnormal returns: 97% win rate, 103.8%/yr).  Testing the paper's
own third asset is a specific gap that justifies a fetch.

Public, unauthenticated endpoints (no key needed):
  GET https://fapi.binance.com/fapi/v1/klines
  GET https://fapi.binance.com/fapi/v1/fundingRate
  GET https://fapi.binance.com/fapi/v1/fundingInfo
Output is written in EXACTLY the schema the local crypto_perpbasis files already use, so the
backtest loader needs no special case.
"""
import json
import pathlib
import time
import urllib.request

import pandas as pd

SYM = "LTCUSDT"
START = 1609459200000                    # 2021-01-01 00:00:00 UTC
END = 1785542399999                      # 2026-07-31 23:59:59.999 UTC
OUT = pathlib.Path(__file__).resolve().parents[1].parent / "data" / "crypto_perpbasis"
BASE = "https://fapi.binance.com"


def get(url):
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:
            print("  retry", attempt, e)
            time.sleep(2 + 2 * attempt)
    raise RuntimeError(f"failed: {url}")


def klines():
    rows, t = [], START
    while t <= END:
        b = get(f"{BASE}/fapi/v1/klines?symbol={SYM}&interval=1h&startTime={t}&limit=1500")
        if not b:
            break
        rows += b
        nxt = int(b[-1][0]) + 3_600_000
        if nxt <= t:
            break
        t = nxt
        print(f"  klines {len(rows)} -> {pd.Timestamp(t, unit='ms', tz='UTC')}", flush=True)
        time.sleep(0.25)
    df = pd.DataFrame(rows, columns=["open_time_ms", "open", "high", "low", "close", "volume",
                                     "close_time_ms", "quote_volume", "n_trades",
                                     "tb_base", "tb_quote", "ignore"])
    df = df[["open_time_ms", "open", "high", "low", "close", "volume", "close_time_ms",
             "quote_volume", "n_trades"]]
    df["open_time_ms"] = df["open_time_ms"].astype("int64")
    df = df[(df.open_time_ms >= START) & (df.open_time_ms <= END)]
    df = df.drop_duplicates("open_time_ms").sort_values("open_time_ms")
    return df


def funding():
    rows, t = [], START - 3 * 86_400_000
    while t <= END:
        b = get(f"{BASE}/fapi/v1/fundingRate?symbol={SYM}&startTime={t}&limit=1000")
        if not b:
            break
        rows += b
        nxt = int(b[-1]["fundingTime"]) + 1
        if nxt <= t:
            break
        t = nxt
        time.sleep(0.25)
    df = pd.DataFrame(rows).drop_duplicates("fundingTime").sort_values("fundingTime")
    df["funding_time_ms"] = df["fundingTime"].astype("int64")
    df["funding_time_utc"] = pd.to_datetime(df.funding_time_ms, unit="ms", utc=True).astype(str)
    df["funding_rate"] = df["fundingRate"].astype(float)
    return df[["funding_time_ms", "funding_time_utc", "funding_rate"]]


if __name__ == "__main__":
    k = klines()
    k.to_csv(OUT / f"{SYM}_perp_1h.csv", index=False)
    print(f"klines: {len(k)} rows "
          f"{pd.Timestamp(int(k.open_time_ms.iloc[0]), unit='ms', tz='UTC')} .. "
          f"{pd.Timestamp(int(k.open_time_ms.iloc[-1]), unit='ms', tz='UTC')}")
    f = funding()
    f.to_csv(OUT / f"{SYM}_funding.csv", index=False)
    print(f"funding: {len(f)} rows")
    info = get(f"{BASE}/fapi/v1/fundingInfo")
    rec = [x for x in info if x.get("symbol") == SYM]
    (OUT / f"{SYM}_fundinginfo.json").write_text(json.dumps(
        rec[0] if rec else {"symbol": SYM, "fundingIntervalHours": 8,
                            "note": "not listed in /fapi/v1/fundingInfo -> Binance default 8h"},
        indent=1))
    print("fundinginfo:", rec[0] if rec else "default 8h")
