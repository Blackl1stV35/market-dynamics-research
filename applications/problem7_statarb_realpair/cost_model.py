"""
Measured cost model, per leg, for the real-pair test.  IN-SAMPLE ONLY.

k_leg = fee + half-spread
  fee        Binance SPOT, Regular User (VIP 0): 0.100 % maker and taker, 25 %
             BNB discount -> 0.075 %.  Both legs are spot, so maker and taker
             differ ONLY by the half-spread; the maker tier is therefore an exact
             lower bound on the round trip and needs no assumption about fills.
  half-spread  Roll (1984) on 1-minute klines from 14 consecutive days INSIDE the
             screening subsample, per leg, floored at half a tick.  Roll on 1-min
             bars is an upper bound on the quoted half-spread (it also contains
             transient impact), so the x0.5 arm brackets it from below.

Round trip of one reversal of one unit of the spread (1 unit of A against beta
units of B, both in USDT notional):

  c_tilde = 2 * ( k_A + |beta_hat| * k_B )

Today's quoted spread is fetched too, but it is measured in the held-out calendar
period and is reported as a separate arm, never as the primary.
"""
import json
import os
import sys
import time
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "results")
FEE = 0.00075
BASE = "https://api.binance.com/api/v3/klines"
# 14 days inside the screening subsample (screening ends 2023-03-27 for a
# 2021-01-01 start and a 40 % split); window chosen a priori as the 14 days
# beginning at the screening subsample's midpoint.
ROLL_START_MS = 1642723200000      # 2022-01-21T00:00:00Z
ROLL_DAYS = 14


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:                                   # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(1.5 * (k + 1))
    return None


def roll_halfspread(sym):
    end = ROLL_START_MS + ROLL_DAYS * 86400_000
    t, px = ROLL_START_MS, []
    while t < end:
        d = get(f"{BASE}?symbol={sym}&interval=1m&startTime={t}&limit=1000")
        if not d:
            break
        px.extend([(r[0], float(r[4])) for r in d])
        t = d[-1][0] + 60_000
        time.sleep(0.05)
    px = [p for p in px if ROLL_START_MS <= p[0] < end]
    if len(px) < 5000:
        return None
    p = np.log(np.array([q[1] for q in px]))
    dp = np.diff(p)
    cov = float(np.cov(dp[1:], dp[:-1])[0, 1])
    spread = 2.0 * np.sqrt(-cov) if cov < 0 else 0.0
    tick = float(np.min(np.abs(np.diff(np.unique(np.exp(p))))) /
                 np.exp(p).mean()) if np.unique(p).size > 3 else 0.0
    return dict(symbol=sym, n_min_bars=len(px), roll_cov=cov,
                roll_spread=spread, half_spread=max(spread / 2.0, tick / 2.0),
                tick_rel=tick)


def quoted_today(sym):
    try:
        d = get(f"https://api.binance.com/api/v3/ticker/bookTicker?symbol={sym}")
        b, a = float(d["bidPrice"]), float(d["askPrice"])
        return (a - b) / ((a + b) / 2)
    except Exception:                                       # noqa: BLE001
        return None


def main(symbols):
    os.makedirs(OUTD, exist_ok=True)
    out = {"fee_per_leg": FEE, "roll_start_ms": ROLL_START_MS,
           "roll_days": ROLL_DAYS, "legs": {}}
    for s in symbols:
        r = roll_halfspread(s)
        if r is None:
            print(f"{s}: insufficient 1m data", flush=True)
            continue
        r["quoted_today_spread"] = quoted_today(s)
        r["k_leg_T1_taker"] = FEE + r["half_spread"]
        r["k_leg_T2_maker"] = FEE
        out["legs"][s] = r
        print(f"{s}: half-spread {r['half_spread']*1e4:.2f} bp, "
              f"k_T1 {r['k_leg_T1_taker']*1e4:.2f} bp", flush=True)
    with open(os.path.join(OUTD, "cost_model.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
