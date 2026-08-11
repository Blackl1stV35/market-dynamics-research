"""
Fetch Binance SPOT hourly klines for the problem-7 real-pair (hedge-ratio) test.

UNIVERSE RULE -- FROZEN BEFORE THE FIRST FETCH, AND INHERITED VERBATIM.
======================================================================
The 57-symbol universe is *not* chosen here. It is taken verbatim from the frozen
universe rule of the second applied test (applications/problem7_statarb_perpbasis_
preregistration.md, section 3, branch applications/problem7-statarb-perpbasis):

    Binance USDT-M PERPETUAL, quoteAsset == USDT, status == TRADING,
    onboardDate <= 2020-12-31, with a Binance SPOT pair of the same symbol that is
    TRADING and whose own first daily bar is <= 2020-12-31; stablecoins, index
    products and leveraged tokens excluded by name.

Only the SPOT leg of each of those 57 symbols is used here (the perpetual leg is
irrelevant to this test).  Re-using an already-frozen universe rule means the
candidate set cannot have been chosen after seeing anything about pair behaviour.

Sample: [2021-01-01, 2026-08-01) UTC, interval 1h, close prices, keyless public
endpoint api/v3/klines.  Stored as one .npz per symbol with open_time_ms (int64),
close (float64), quote_volume (float64).  Raw data is gitignored (see manifest).
"""
import json
import os
import sys
import time
import urllib.request
import urllib.error

import numpy as np

UNIVERSE = [
    "BTCUSDT", "ETHUSDT", "XRPUSDT", "SOLUSDT", "DOGEUSDT", "BNBUSDT", "ADAUSDT",
    "ETCUSDT", "DOTUSDT", "LTCUSDT", "AVAXUSDT", "LINKUSDT", "AXSUSDT", "FILUSDT",
    "NEARUSDT", "ATOMUSDT", "BCHUSDT", "TRXUSDT", "AAVEUSDT", "CRVUSDT",
    "SUSHIUSDT", "UNIUSDT", "THETAUSDT", "XLMUSDT", "VETUSDT", "ZILUSDT",
    "XTZUSDT", "ALGOUSDT", "RUNEUSDT", "ENJUSDT", "GRTUSDT", "EGLDUSDT",
    "YFIUSDT", "1INCHUSDT", "KNCUSDT", "ZECUSDT", "NEOUSDT", "SNXUSDT",
    "RSRUSDT", "RLCUSDT", "KAVAUSDT", "KSMUSDT", "STORJUSDT", "QTUMUSDT",
    "BANDUSDT", "COMPUSDT", "BELUSDT", "TRBUSDT", "IOSTUSDT", "DASHUSDT",
    "IOTAUSDT", "BATUSDT", "ONTUSDT", "SKLUSDT", "ZRXUSDT", "ZENUSDT", "ICXUSDT",
]

START_MS = 1609459200000          # 2021-01-01T00:00:00Z
END_MS = 1785542400000            # 2026-08-01T00:00:00Z
INTERVAL = "1h"
BAR_MS = 3600_000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data",
                   "realpair_spot")
BASE = "https://api.binance.com/api/v3/klines"


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception as e:                      # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(1.5 * (k + 1))
    return None


def fetch_symbol(sym):
    rows = []
    t = START_MS
    while t < END_MS:
        url = f"{BASE}?symbol={sym}&interval={INTERVAL}&startTime={t}&limit=1000"
        d = get(url)
        if not d:
            break
        rows.extend(d)
        last = d[-1][0]
        if last <= t and len(d) < 2:
            break
        t = last + BAR_MS
        time.sleep(0.05)
    if not rows:
        return None
    ot = np.array([r[0] for r in rows], dtype=np.int64)
    cl = np.array([float(r[4]) for r in rows], dtype=np.float64)
    qv = np.array([float(r[7]) for r in rows], dtype=np.float64)
    keep = (ot >= START_MS) & (ot < END_MS)
    ot, cl, qv = ot[keep], cl[keep], qv[keep]
    _, idx = np.unique(ot, return_index=True)
    return ot[idx], cl[idx], qv[idx]


def main():
    os.makedirs(OUT, exist_ok=True)
    man = {}
    for i, sym in enumerate(UNIVERSE):
        path = os.path.join(OUT, f"{sym}_spot_1h.npz")
        if os.path.exists(path):
            z = np.load(path)
            man[sym] = {"bars": int(z["open_time_ms"].size),
                        "first": int(z["open_time_ms"][0]),
                        "last": int(z["open_time_ms"][-1]), "cached": True}
            print(f"[{i+1:2d}/57] {sym} cached {man[sym]['bars']}", flush=True)
            continue
        try:
            res = fetch_symbol(sym)
        except Exception as e:                      # noqa: BLE001
            print(f"[{i+1:2d}/57] {sym} FAILED {e}", flush=True)
            man[sym] = {"error": str(e)}
            continue
        if res is None:
            man[sym] = {"error": "empty"}
            continue
        ot, cl, qv = res
        np.savez_compressed(path, open_time_ms=ot, close=cl, quote_volume=qv)
        man[sym] = {"bars": int(ot.size), "first": int(ot[0]), "last": int(ot[-1]),
                    "cached": False}
        print(f"[{i+1:2d}/57] {sym} {ot.size} bars", flush=True)
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump({"universe_rule": "inherited verbatim from perp-basis test",
                   "interval": INTERVAL, "start_ms": START_MS, "end_ms": END_MS,
                   "symbols": man}, f, indent=1)
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
