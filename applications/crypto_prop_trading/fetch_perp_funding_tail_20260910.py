#!/usr/bin/env python
"""Fetch the Binance USDT-M PERP 1h klines + funding-rate tail (2026-08-01 .. now).

The on-disk *_perp_1h_tail_20260908.csv / *_funding_tail_20260908.csv stop on 2026-09-08.
The on-chain lending panel's last state is 2026-09-07 23:00 UTC, so a position entered on the
last signal day can still be open for several days after 2026-09-08.  This pulls the real
public (no-auth) fapi series up to now so no trade is truncated by a data boundary rather than
by the strategy's own exit rule.

Written fresh for the DeFi-aggregate-fragility candidate (2026-09-10).
"""
import csv
import json
import time
import urllib.request

KL = "https://fapi.binance.com/fapi/v1/klines"
FR = "https://fapi.binance.com/fapi/v1/fundingRate"
START_MS = 1785542400000  # 2026-08-01 00:00:00 UTC
OUT_K = "D:/market-dynamics-research/data/crypto_perpbasis/{sym}_perp_1h_tail_20260910.csv"
OUT_F = "D:/market-dynamics-research/data/crypto_perpbasis/{sym}_funding_tail_20260910.csv"
HDR_K = ["open_time_ms", "open", "high", "low", "close", "volume",
         "close_time_ms", "quote_volume", "n_trades"]
HDR_F = ["funding_time_ms", "funding_rate", "mark_price"]


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read().decode())


for sym in ("BTCUSDT", "ETHUSDT"):
    rows, t = [], START_MS
    while True:
        d = get(f"{KL}?symbol={sym}&interval=1h&startTime={t}&limit=1500")
        if not d:
            break
        rows += [[k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8]] for k in d]
        if len(d) < 1500:
            break
        t = d[-1][0] + 3_600_000
        time.sleep(0.25)
    with open(OUT_K.format(sym=sym), "w", newline="") as f:
        w = csv.writer(f); w.writerow(HDR_K); w.writerows(rows)
    print(f"{sym} perp: {len(rows)} rows {rows[0][0]}..{rows[-1][0]}")

    frows, t = [], START_MS
    while True:
        d = get(f"{FR}?symbol={sym}&startTime={t}&limit=1000")
        if not d:
            break
        frows += [[x["fundingTime"], x["fundingRate"], x.get("markPrice", "")] for x in d]
        if len(d) < 1000:
            break
        t = int(d[-1]["fundingTime"]) + 1
        time.sleep(0.25)
    with open(OUT_F.format(sym=sym), "w", newline="") as f:
        w = csv.writer(f); w.writerow(HDR_F); w.writerows(frows)
    print(f"{sym} funding: {len(frows)} rows {frows[0][0]}..{frows[-1][0]}")
