#!/usr/bin/env python
"""Supplementary fetch: Binance USDT-M SOLUSDT perp 1h klines + funding tail.

The on-disk SOLUSDT_perp_1h.csv / SOLUSDT_funding.csv stop on 2026-07-30 / 2026-07-31,
but the GMX GM-pool on-chain panel runs to 2026-09-10.  BTCUSDT / ETHUSDT already have
*_tail_20260910.csv files; SOLUSDT does not.  This pulls the same real public (no-auth)
fapi series for SOLUSDT so the naive-delta-neutral GM-LP candidate can use the full
on-chain span instead of being truncated by a hedge-leg data boundary.

Start date is deliberately BEFORE the existing files end so the overlap can be verified
byte-for-byte against what is already on disk (printed below).
"""
import csv
import json
import time
import urllib.request

KL = "https://fapi.binance.com/fapi/v1/klines"
FR = "https://fapi.binance.com/fapi/v1/fundingRate"
START_MS = 1782950400000  # 2026-07-01 00:00:00 UTC  (overlaps existing files)
OUT_K = "D:/market-dynamics-research/data/crypto_perpbasis/SOLUSDT_perp_1h_tail_20260910.csv"
OUT_F = "D:/market-dynamics-research/data/crypto_perpbasis/SOLUSDT_funding_tail_20260910.csv"
HDR_K = ["open_time_ms", "open", "high", "low", "close", "volume",
         "close_time_ms", "quote_volume", "n_trades"]
HDR_F = ["funding_time_ms", "funding_rate", "mark_price"]


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read().decode())


sym = "SOLUSDT"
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
with open(OUT_K, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HDR_K)
    w.writerows(rows)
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
with open(OUT_F, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HDR_F)
    w.writerows(frows)
print(f"{sym} funding: {len(frows)} rows {frows[0][0]}..{frows[-1][0]}")

# ---- overlap verification against the already-on-disk history --------------
import pandas as pd  # noqa: E402

old_k = pd.read_csv("D:/market-dynamics-research/data/crypto_perpbasis/SOLUSDT_perp_1h.csv")
new_k = pd.read_csv(OUT_K)
m = old_k.merge(new_k, on="open_time_ms", suffixes=("_old", "_new"))
print(f"perp overlap n={len(m)} max|open diff|="
      f"{(m['open_old'].astype(float) - m['open_new'].astype(float)).abs().max()}")

old_f = pd.read_csv("D:/market-dynamics-research/data/crypto_perpbasis/SOLUSDT_funding.csv")
new_f = pd.read_csv(OUT_F)
old_f["k"] = (old_f["funding_time_ms"] // 1000) * 1000
new_f["k"] = (new_f["funding_time_ms"] // 1000) * 1000
mf = old_f.merge(new_f, on="k", suffixes=("_old", "_new"))
print(f"funding overlap n={len(mf)} max|rate diff|="
      f"{(mf['funding_rate_old'].astype(float) - mf['funding_rate_new'].astype(float)).abs().max()}")
