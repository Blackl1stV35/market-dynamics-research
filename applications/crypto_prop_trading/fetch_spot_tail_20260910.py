#!/usr/bin/env python
"""Fetch the missing Binance SPOT 1h klines tail (2026-08-01 .. now) for BTCUSDT/ETHUSDT.

Why: data/crypto_perpbasis/<SYM>_spot_1h.csv stops at 2026-07-31 23:00 UTC while the on-chain
lending panel (data/defi_nvenue/daily_panel_onchain.csv) runs to 2026-09-07.  The DeFi fragility
metric needs a real USD price for the WETH/WBTC legs of the collateral basket on every panel day,
so the spot series has to reach the panel's last day.  Perp close is NOT substituted -- spot is
fetched for real from Binance's public (no-auth) /api/v3/klines endpoint.

Written fresh for the DeFi-aggregate-fragility candidate (2026-09-10).
"""
import csv
import json
import time
import urllib.request

BASE = "https://api.binance.com/api/v3/klines"
OUT = "D:/market-dynamics-research/data/crypto_perpbasis/{sym}_spot_1h_tail_20260910.csv"
START_MS = 1785542400000  # 2026-08-01 00:00:00 UTC
HDR = ["open_time_ms", "open", "high", "low", "close", "volume",
       "close_time_ms", "quote_volume", "n_trades"]


def fetch(sym: str):
    rows, t = [], START_MS
    while True:
        url = f"{BASE}?symbol={sym}&interval=1h&startTime={t}&limit=1000"
        with urllib.request.urlopen(url, timeout=60) as r:
            data = json.loads(r.read().decode())
        if not data:
            break
        for k in data:
            rows.append([k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], k[8]])
        if len(data) < 1000:
            break
        t = data[-1][0] + 3_600_000
        time.sleep(0.25)
    return rows


for sym in ("BTCUSDT", "ETHUSDT"):
    rows = fetch(sym)
    p = OUT.format(sym=sym)
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HDR)
        w.writerows(rows)
    print(f"{sym}: {len(rows)} rows  {rows[0][0]} .. {rows[-1][0]}  -> {p}")
