#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""INDEPENDENT re-implementation of the DeFi liquidation-barrier primary arm.

Deliberately shares NO code with paper_candidate_defi_liquidation_barrier_probability.py
(no imports from it, different loop structure, plain-python trade accounting instead of
the vectorised engine).  Its only job is to reproduce the primary arm's headline numbers
from the raw CSVs by a different route.  If the two disagree, the candidate's engine has
a bug; if they agree, the reported null is not an artefact of the engine.

Also re-derives, from scratch, the two numbers that a sign error would most easily
corrupt: total funding P&L on the short book, and total transaction cost.
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "crypto_perpbasis"
COST = json.loads((ROOT / "applications" / "problem7_statarb_perpbasis" / "results" /
                   "cost_model.json").read_text())
AAVE = json.loads((ROOT / "data" / "aave_v3_params" /
                   "aave_v3_ethereum_reserve_config.json").read_text())

SYMS = {"BTCUSDT": "WBTC", "ETHUSDT": "WETH"}
K, VOLD, T7, QP, MINH, LAG = 90, 30, 7, 0.80, 365, 1
FEE = 0.00050          # VIP-0 USDT-M taker
DAY = 86_400_000
HOUR = 3_600_000


def ncdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def load(sym):
    p = pd.read_csv(DATA / f"{sym}_perp_1h.csv")
    pt = p["open_time_ms"].to_numpy(np.int64)
    op = p["open"].to_numpy(float)
    nd = pt.size // 24
    days = pt[0::24]
    p_open = op[0::24]                       # execution price, 00:00 open

    s = pd.read_csv(DATA / f"{sym}_spot_1h.csv").sort_values("open_time_ms")
    st = s["open_time_ms"].to_numpy(np.int64)
    sc = s["close"].to_numpy(float)
    dser = pd.Series(sc, index=(st // DAY) * DAY).groupby(level=0).last()
    s_close = np.array([dser.get(d, np.nan) for d in days])

    f = pd.read_csv(DATA / f"{sym}_funding.csv")
    ft = f["funding_time_ms"].to_numpy(np.int64)
    fr = f["funding_rate"].to_numpy(float)
    fmap = {}
    for t, r in zip(ft, fr):
        fmap[(t // DAY) * DAY] = fmap.get((t // DAY) * DAY, 0.0) + r
    fund = np.array([fmap.get(d, 0.0) for d in days])
    return days, p_open, s_close, st, sc, fund, nd


def main():
    tot = {}
    all_daily = []
    for sym, an in SYMS.items():
        days, p_open, s_close, st, sc, fund, nd = load(sym)
        ratio = AAVE["assets"][an]["ltv"] / AAVE["assets"][an]["liq_threshold"]
        hs = COST["per_symbol"][sym]["hs_perp_used"]
        c1 = FEE + 1.0 * hs                     # TYPICAL

        # ---- sigma: last 720 consecutive-hour log returns ending at or before 23:00 of T
        lr, ets = [], []
        for i in range(1, st.size):
            if st[i] - st[i - 1] == HOUR:
                lr.append(math.log(sc[i] / sc[i - 1]))
                ets.append(st[i])
        lr = np.array(lr)
        ets = np.array(ets, np.int64)
        sigma = np.full(nd, np.nan)
        for j in range(nd):
            e = int(np.searchsorted(ets, days[j] + DAY, "left"))
            if e >= VOLD * 24:
                w = lr[e - VOLD * 24:e]
                sigma[j] = w.std(ddof=1) * math.sqrt(24 * 365)

        # ---- Pbar
        pbar = np.full(nd, np.nan)
        for T in range(K - 1, nd):
            if not (np.isfinite(sigma[T]) and np.isfinite(s_close[T])):
                continue
            den = sigma[T] * math.sqrt(T7 / 365.0)
            acc = 0.0
            for d in range(T - K + 1, T + 1):
                sl = s_close[d] * ratio
                acc += 1.0 if s_close[T] <= sl else \
                    min(1.0, max(0.0, 2.0 * ncdf(math.log(sl / s_close[T]) / den)))
            pbar[T] = acc / K

        # ---- causal expanding q80 and trades
        hist, thr = [], np.full(nd, np.nan)
        for T in range(nd):
            if np.isfinite(pbar[T]):
                hist.append(pbar[T])
            if len(hist) >= MINH:
                thr[T] = float(np.quantile(np.array(hist), QP))

        daily = np.zeros(nd)
        trades, cost_tot, fund_tot = [], 0.0, 0.0
        T = 0
        while T < nd:
            if not (np.isfinite(pbar[T]) and np.isfinite(thr[T]) and pbar[T] > thr[T]):
                T += 1
                continue
            a = T + LAG
            b = min(a + T7 - 1, nd - 2)
            if a > nd - 2:
                break
            px = 0.0
            fu = 0.0
            for j in range(a, b + 1):
                rj = p_open[j + 1] / p_open[j] - 1.0
                px += -rj                        # SHORT
                fu += fund[j]                    # SHORT RECEIVES positive funding
                daily[j] += -rj + fund[j]
            daily[a] -= c1
            daily[b] -= c1                       # both legs; placement inside the trade
            cost_tot += 2 * c1
            fund_tot += fu
            trades.append(px + fu - 2 * c1)
            T = a + T7
        tot[sym] = dict(n_trades=len(trades), net=float(np.sum(trades)),
                        cost=cost_tot, funding=fund_tot,
                        wins=int(sum(1 for t in trades if t > 0)),
                        gross_pos=float(sum(t for t in trades if t > 0)),
                        gross_neg=float(-sum(t for t in trades if t < 0)),
                        daily=daily)
        all_daily.append(daily)
        print(f"{sym}: {len(trades)} trades  net {np.sum(trades)*100:+.4f}%  "
              f"cost {cost_tot*100:.4f}%  funding {fund_tot*100:+.4f}%  "
              f"win {tot[sym]['wins']}/{len(trades)} "
              f"({100*tot[sym]['wins']/len(trades):.1f}%)  "
              f"mean/trade {np.mean(trades)*1e4:+.2f} bp  round-trip cost {2*c1*1e4:.3f} bp")

    port = 0.5 * (all_daily[0] + all_daily[1])
    m, sd = port.mean(), port.std(ddof=0)
    sh = m / sd * math.sqrt(365)
    P = 0.5 * sum(tot[s]["gross_pos"] for s in SYMS)
    G = 0.5 * sum(tot[s]["gross_neg"] for s in SYMS)
    print(f"\nPORTFOLIO (equal weight, TYPICAL costs):")
    print(f"  trades      {sum(tot[s]['n_trades'] for s in SYMS)}")
    print(f"  total P&L   {port.sum()*100:+.4f}% of notional")
    print(f"  cost paid   {0.5*sum(tot[s]['cost'] for s in SYMS)*100:.4f}%")
    print(f"  funding P&L {0.5*sum(tot[s]['funding'] for s in SYMS)*100:+.4f}% "
          f"(positive = the short was PAID)")
    print(f"  Sharpe      {sh:+.4f}   (annualised, all {port.size} daily bars)")
    print(f"  PF          {P/G:.4f}")
    print("\nCompare against the candidate script's PRIMARY TYPICAL line "
          "(Sharpe +0.0049, PF 1.0047, 97 trades, total P&L +0.770%).")


if __name__ == "__main__":
    main()
