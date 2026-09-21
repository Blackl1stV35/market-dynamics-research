#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
crypto_500.py  --  Naive full-delta-neutral GMX-GM-pool LP (hedged on Binance USD-M perps) at $500.

Question answered: what does deploying $500 of real capital in strategy (B) look like, using the SAME ledger
machinery that was verified at $250k, with the real fixed costs and the live Binance lot rules?

Nothing here places an order, holds a credential or writes outside deploy500/out/.  Inputs are the repo's cached
backtest data (read only) plus one optional public read-only Binance exchangeInfo call (filter cross-check).

STEPS (all in one run)
  1  Anchor: replay the imported paper-harness engine at $250k, and prove that the generalised ledger written here
     (run_ledger) reproduces the committed results.json (57 rotations / 46 rotations, identical Sharpe).
  2  At $500: per pool GM leg USD and required perp hedge notional day by day; test placeability against the
     live Binance filters (step, min qty, min notional): placeable fraction, tracking error, zero-hedge days.
  3  Simulate at $500 with real fixed costs:
        (a) idealised, no lot rules, real per-action fixed costs (GM exec fee+gas, Binance transfer fee) instead of $5
        (b) executable under the filters with a no-trade band
        (c) pool sets ETH / ETH+BTC / ETH+SOL / ETH+BTC+SOL
     plus cost cases (low / central / high / BNB / maker), rotation policy and band sensitivities.
     The one-time Thai on/off-ramp round trip is a separate line (never folded into the strategy return).
  4  By calendar year and for the full window (window mapping written into the JSON).
  5  Block bootstrap (block 20, 2000 paths, fixed seed) of the daily net returns of the executable variant.
  6  Rotation count and fixed-cost drag at $500 vs $250k; capital ladder; smallest capital that is executable on all
     three pools and smallest capital with fixed costs under 1 %/yr.

Run:  python crypto_500.py [--skip-live]
"""
import sys
sys.dont_write_bytecode = True          # never create __pycache__ inside the (read-only) repo folders

import os
import json
import math
import time
import argparse
import csv
import datetime as dt
import platform
import urllib.request
from collections import OrderedDict

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PT = os.path.dirname(HERE)                  # paper_trading/
CT = os.path.dirname(PT)                    # crypto_prop_trading/
OUT = os.path.join(HERE, "out")
for _p in (PT, CT):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import paper_candidate_pdlp_delta_hedged_vault_lp as pdlp          # noqa: E402
import paper_candidate_naive_delta_neutral_gm_lp as naive          # noqa: E402
import paper_trade_naive_hedge as paper                            # noqa: E402

_T0 = time.time()


def log(msg=""):
    print(f"[{time.time() - _T0:7.1f}s] {msg}", flush=True)


# ============================================================================ constants (pre-registered)
POOLS = list(paper.POOLS_ALL)                       # ETH, BTC, SOL
MF = paper.MF                                       # 20 % margin fraction
BAND_LO, BAND_HI = paper.BAND_LO, paper.BAND_HI     # 0.5x / 2.0x rotation band
CAP_BASE = 250_000.0
CAP = 500.0
SLIP_BP_PER_1M = paper.SC["perp_slip_bp_per_1m"]    # 0.6 bp per $1M, as in the engine
MODEL_FIXED_USD = paper.TRANSFER_FIXED_USD          # the model's $5 per rotation
BOOT_N, BOOT_BLOCK, BOOT_SEED = 2000, 20, 20260921
HORIZONS = (180, 365, 730)
HEADLINE_HORIZON = 365
EXEC_BAND = 0.10                                    # no-trade band: trade only if |gap| >= 10 % of target hedge
PLACEABLE_MIN_FRAC = 0.95                           # "executable" needs the hedge placeable on >= 95 % of days
TRACK_OK_BP = 1000.0                                # "well-sized hedge": mean tracking error <= 10 % of position
FIXED_DRAG_TARGET_PCT = 1.0                         # fixed costs under 1 % per year

SETS = OrderedDict([("ETH+BTC+SOL", ["ETH", "BTC", "SOL"]), ("ETH+BTC", ["ETH", "BTC"]),
                    ("ETH+SOL", ["ETH", "SOL"]), ("ETH", ["ETH"])])

# ---- live Binance USD-M filters (research stage 2026-09-21, cross-checked live in this run when the network allows)
FILTERS_RESEARCH = OrderedDict([
    ("ETH", dict(symbol="ETHUSDT", step=0.001, min_qty=0.001, min_notional=20.0)),
    ("BTC", dict(symbol="BTCUSDT", step=0.001, min_qty=0.001, min_notional=50.0)),
    ("SOL", dict(symbol="SOLUSDT", step=0.01, min_qty=0.01, min_notional=5.0)),
])

# ---- cost cases at $500 (all numbers are the research stage's live-verified cost basis, 2026-09-21)
#   taker/maker/BNB          : Binance USD-M fee table (5 bp taker, 2 bp maker, 4.5 bp with the 10 % BNB discount)
#   ee (GM entry/exit)       : central = the engine's own formula at the deployed leg size (fee 7 bp + price impact);
#                              low = 5 bp fee factor with no price impact, high = 11.2 bp (worst long-token deposit)
#   gm_action                : GMX exec fee + Arbitrum gas per GM deposit or withdrawal (0.30-0.85, central 0.40)
#   bn_wd                    : Binance withdrawal to Arbitrum for a margin -> GM rotation (0.10 USDT .. 0.20 USDC)
#   arb_to_bn                : Arbitrum transfer to Binance for a GM -> margin rotation (Binance deposits are free)
COST_CASES = OrderedDict([
    ("central", dict(taker_bp=5.0, ee_override=None, gm_action=0.40, bn_wd=0.20, arb_to_bn=0.03)),
    ("low",     dict(taker_bp=4.5, ee_override=0.0005, gm_action=0.30, bn_wd=0.10, arb_to_bn=0.03)),
    ("high",    dict(taker_bp=5.0, ee_override=0.00112, gm_action=0.85, bn_wd=0.20, arb_to_bn=0.03)),
    ("bnb",     dict(taker_bp=4.5, ee_override=None, gm_action=0.40, bn_wd=0.20, arb_to_bn=0.03)),
    ("maker",   dict(taker_bp=2.0, ee_override=None, gm_action=0.40, bn_wd=0.20, arb_to_bn=0.03)),
])

# ---- one-time on/off-ramp and onboarding costs (research stage; USD; NOT part of the strategy return)
ONE_TIME = OrderedDict([
    ("thai_ramp_round_trip_thb_usdt_usd", dict(base=3.25, with_arbitrum_network_fees=3.45, pct_of_500="0.65%-0.69%",
        components=dict(buy_fee_0_25pct=1.25, buy_half_spread=0.075, sell_fee_0_25pct=1.25, sell_half_spread=0.075,
                        thb_withdrawal_20_thb=0.6))),
    ("entry_total_usd", dict(low=3.2, central=3.6, high=5.3)),
    ("exit_total_usd", dict(low=3.6, high=4.2, central_midpoint_of_range=3.9)),
    ("round_trip_reported_by_research_stage_usd", "7.2-9.5 (1.4%-1.9% of $500)"),
    ("gas_reserve_principal_not_a_cost_usd", 13.5),
])

COMMITTED = OrderedDict([
    ("ETH+BTC+SOL", os.path.join(CT, "results_naive_delta_neutral_gm_lp", "results.json")),
    ("ETH+BTC", os.path.join(CT, "results_naive_delta_neutral_gm_lp_ETHBTC_ONLY", "results.json")),
])

PARAMS = None            # on-chain fee/impact params (cached in the repo, read only)


# ============================================================================ data feed
def build_feed():
    """Daily 00:00-UTC panel exactly as in selftest_paper_engine.build_feed, restricted to the valid span."""
    panels, _ = pdlp.build_panel()
    idx, M = pdlp.align_panel(panels)
    perp = {s: naive.load_perp_daily_open(paper.BINANCE[s]).reindex(idx) for s in POOLS}
    fund = {s: naive.load_funding_daily(paper.BINANCE[s]).reindex(idx) for s in POOLS}
    Dm = M["D"].values
    gm = M["gm_px"].values
    r_gm = M["r_gm"].values
    perp_df = pd.DataFrame(perp)
    r_perp = perp_df.pct_change().values

    def fwd(v):
        return np.vstack([v[1:], np.full((1, v.shape[1]), np.nan)])
    valid = (np.isfinite(Dm).all(axis=1) & np.isfinite(fwd(r_gm)).all(axis=1) & np.isfinite(fwd(r_perp)).all(axis=1))
    vi = np.where(valid)[0]
    f0, l0 = int(vi[0]), int(vi[-1])
    sl = slice(f0, l0 + 1)
    PX = perp_df.values[sl]
    FU = np.column_stack([fund[s].values for s in POOLS])[sl]
    D = Dm[sl]
    GM = gm[sl]
    assert np.isfinite(D).all() and np.isfinite(GM).all() and np.isfinite(PX).all()
    assert np.isfinite(FU[:-1]).all(), "funding gap inside the span"
    dates = [str(x.date()) for x in idx[sl]]
    ts = [int(x.timestamp()) for x in idx[sl]]
    return dict(T=len(dates), dates=dates, ts=ts, D=D.tolist(), GM=GM.tolist(), PX=PX.tolist(), FU=FU.tolist())


# ============================================================================ costs
def unit_cost(capital, taker):
    return taker + SLIP_BP_PER_1M * 1e-4 * (capital / 1e6)


def make_cost(case, capital, pools, fixed_const=None):
    c = COST_CASES[case]
    ee = c["ee_override"] if c["ee_override"] is not None else paper.ee_rate_for(PARAMS, pools, capital)
    return dict(case=case, taker=c["taker_bp"] * 1e-4, ee=ee, gm_action=c["gm_action"], bn_wd=c["bn_wd"],
                arb_to_bn=c["arb_to_bn"], fixed_const=fixed_const, capital=capital)


# ============================================================================ the generalised ledger
def run_ledger(F, pools, capital, cost, mode="ideal", rule="nearest", band=0.0, filters=None,
               rot="proportional", diag=False):
    """Line-for-line generalisation of paper_trade_naive_hedge's self-funding ledger (open_arm / settle / roll).

    mode 'ideal' : hedge = -D_t * V_t exactly (the engine's rule; fractional units, no lot rules)
    mode 'exec'  : the hedge is held in integer lots and every order must pass the exchange filters
        rule 'harness_floor' : order = floor(gap / step) lots, skipped below min qty / min notional (paper harness)
        rule 'nearest'       : position moved to the nearest feasible lot count; feasible = 0 or >= min executable lots
        band                 : an order is only sent when |held - target| >= band * |target| (no-trade band)
    rot 'proportional' : a rotation scales EVERY pool (engine rule), so it needs n_pools GM actions
    rot 'greedy'       : withdraw from the largest pool(s) / deposit into the smallest pool (fewest GM actions)
    cost['fixed_const'] : None -> real per-action fixed costs; a number -> that flat USD per rotation (the model's $5)
    """
    P = [POOLS.index(p) for p in pools]
    n = len(P)
    T, D, GM, PX, FU = F["T"], F["D"], F["GM"], F["PX"], F["FU"]
    ee = cost["ee"]
    unit = unit_cost(capital, cost["taker"])
    fx_const = cost["fixed_const"]
    V = [0.0] * n
    prevN = [0.0] * n
    last_rp = [0.0] * n
    lots = [0] * n
    step = [0.0] * n
    mq_lots = [0] * n
    fl = None
    if mode == "exec":
        fl = [filters[p] for p in pools]
        step = [f["step"] for f in fl]
    bal = 0.0
    n_tx = 0
    tx_prop = 0.0
    tx_fixed = 0.0
    n_gm_act = 0
    n_rot_to_margin = 0
    minbal = None
    minpre = None
    S = dict(lp=0.0, hedge=0.0, fnd=0.0, rebal=0.0)
    eq = []
    rot_day = []
    fix_day = []
    cov_day = []
    dg = None
    if diag:
        dg = dict(V=[], N=[], H=[], PL=[], REF=[], QMIN_USD=[], LOTS=[], LOT_USD=[])
    for t in range(T):
        if t == 0:
            h0 = [D[0][p] for p in P]
            tgt0 = MF * sum(abs(h0[i]) * (capital / n) for i in range(n))
            gm0 = capital - tgt0
            V = [gm0 / n * (1.0 - ee) for _ in range(n)]
            bal = tgt0
            prevN = [0.0] * n
            last_rp = [0.0] * n
        else:
            r_gm = [GM[t][P[i]] / GM[t - 1][P[i]] - 1.0 for i in range(n)]
            r_pp = [PX[t][P[i]] / PX[t - 1][P[i]] - 1.0 for i in range(n)]
            fu = [FU[t - 1][P[i]] for i in range(n)]
            lp = sum(V[i] * r_gm[i] for i in range(n))
            hedge = sum(prevN[i] * r_pp[i] for i in range(n))
            fnd = sum(-prevN[i] * fu[i] for i in range(n))
            bal += hedge + fnd
            for i in range(n):
                V[i] *= (1.0 + r_gm[i])
            last_rp = r_pp
            S["lp"] += lp
            S["hedge"] += hedge
            S["fnd"] += fnd
        # ---- roll
        h = [D[t][P[i]] for i in range(n)]
        Nt = [-h[i] * V[i] for i in range(n)]
        refs = [PX[t][P[i]] for i in range(n)]
        if mode == "ideal":
            need = MF * sum(abs(x) for x in Nt)
            drift = [prevN[i] * (1.0 + last_rp[i]) for i in range(n)]
            trade = [Nt[i] - drift[i] for i in range(n)]
            rebal = sum(abs(x) for x in trade) * unit
            newN = Nt
            qmin_usd = None
            placeable = None
        else:
            traded = 0.0
            newN = [0.0] * n
            qmin_usd = [0.0] * n
            lot_l = [0.0] * n
            placeable = [False] * n
            for i in range(n):
                ref = refs[i]
                st = step[i]
                qmin = max(int(math.ceil(fl[i]["min_qty"] / st - 1e-9)),
                           int(math.ceil(fl[i]["min_notional"] / (ref * st) - 1e-9)))
                tl = Nt[i] / ref / st                     # signed target in lots (negative = short)
                a = abs(tl)
                cur = lots[i]
                placeable[i] = bool(a >= qmin - 1e-9)
                qmin_usd[i] = qmin * st * ref
                lot_usd = st * ref
                lot_l[i] = lot_usd
                if rule == "nearest":
                    cand = max(qmin, int(math.floor(a + 0.5)))
                    qhat = cand if abs(cand - a) < a else 0
                    tgt = qhat if tl >= 0 else -qhat
                    if abs(cur - tl) * lot_usd > band * abs(Nt[i]) + 1e-12 and tgt != cur:
                        order = abs(tgt - cur)
                        if order >= qmin:
                            traded += order * lot_usd
                            lots[i] = tgt
                else:                                     # harness_floor
                    gap = tl - cur
                    if abs(gap) * lot_usd >= band * abs(Nt[i]) - 1e-12 and abs(gap) * lot_usd > 1e-9:
                        qr = int(math.floor(abs(gap) + 1e-12))
                        if qr >= qmin:
                            lots[i] += qr if gap > 0 else -qr
                            traded += qr * lot_usd
                newN[i] = lots[i] * lot_usd
            need = MF * sum(abs(x) for x in newN)
            rebal = traded * unit
        bal -= rebal
        S["rebal"] += rebal
        cov_pre = bal / max(need, 1e-9)
        minpre = cov_pre if minpre is None else min(minpre, cov_pre)
        rot_cost_prop = 0.0
        rot_cost_fix = 0.0
        rotated = 0
        if need > 0.0 and (bal < BAND_LO * need or bal > BAND_HI * need):
            move = need - bal
            vs = sum(V)
            if move > 0:
                take = min(move, vs * 0.999)
                if rot == "proportional":
                    scale = 1.0 - take / max(vs, 1e-9)
                    for i in range(n):
                        V[i] *= scale
                    touched = n
                else:
                    rem = take
                    touched = 0
                    for i in sorted(range(n), key=lambda k: -V[k]):
                        if rem <= 1e-12:
                            break
                        w = min(rem, V[i])
                        V[i] -= w
                        rem -= w
                        touched += 1
                fixed = fx_const if fx_const is not None else touched * cost["gm_action"] + cost["arb_to_bn"]
                bal += take * (1.0 - ee) - fixed
                rot_cost_prop = take * ee
                n_rot_to_margin += 1
            else:
                give = -move
                if rot == "proportional":
                    touched = n
                    fixed = fx_const if fx_const is not None else touched * cost["gm_action"] + cost["bn_wd"]
                    bal -= give + fixed
                    for i in range(n):
                        V[i] += give * (1.0 - ee) / n
                else:
                    touched = 1
                    fixed = fx_const if fx_const is not None else touched * cost["gm_action"] + cost["bn_wd"]
                    bal -= give + fixed
                    j = min(range(n), key=lambda k: V[k])
                    V[j] += give * (1.0 - ee)
                rot_cost_prop = give * ee
            rot_cost_fix = fixed
            n_gm_act += touched
            n_tx += 1
            tx_prop += rot_cost_prop
            tx_fixed += rot_cost_fix
            rotated = 1
        cov = bal / max(need, 1e-9)
        minbal = cov if minbal is None else min(minbal, cov)
        prevN = list(newN)
        eq.append(sum(V) + bal)
        rot_day.append(rotated)
        fix_day.append(rot_cost_fix)
        cov_day.append(cov_pre)
        if diag:
            dg["V"].append(list(V))
            dg["N"].append([abs(x) for x in Nt])
            dg["H"].append([abs(x) for x in newN])
            dg["REF"].append(refs)
            if mode == "exec":
                dg["PL"].append(placeable)
                dg["QMIN_USD"].append(qmin_usd)
                dg["LOT_USD"].append(lot_l)
                dg["LOTS"].append(list(lots))
    return dict(eq=eq, n_tx=n_tx, tx_prop=tx_prop, tx_fixed=tx_fixed, tx_cost=tx_prop + tx_fixed, n_gm_actions=n_gm_act,
                n_to_margin=n_rot_to_margin, minbal=minbal, minpre=minpre, S=S, rot_day=rot_day, fix_day=fix_day,
                cov_day=cov_day, diag=dg, pools=list(pools), capital=capital, mode=mode, rule=rule, band=band, rot=rot)


def run_unhedged(F, pools, capital, ee):
    P = [POOLS.index(p) for p in pools]
    n = len(P)
    V = [capital / n * (1.0 - ee) for _ in range(n)]
    eq = [sum(V)]
    for t in range(1, F["T"]):
        for i in range(n):
            V[i] *= F["GM"][t][P[i]] / F["GM"][t - 1][P[i]]
        eq.append(sum(V))
    return dict(eq=eq, n_tx=0, tx_prop=0.0, tx_fixed=0.0, tx_cost=0.0, n_gm_actions=0, n_to_margin=0, minbal=None,
                minpre=None, S=dict(lp=eq[-1] - eq[0], hedge=0.0, fnd=0.0, rebal=0.0), rot_day=[0] * F["T"],
                fix_day=[0.0] * F["T"], cov_day=[None] * F["T"], diag=None, pools=list(pools), capital=capital,
                mode="unhedged", rule=None, band=None, rot=None)


# ============================================================================ metrics packaging
def daily_returns(eq):
    e = np.asarray(eq, float)
    return e[1:] / e[:-1] - 1.0


def core_metrics(eq, dates, label):
    r = pd.Series(daily_returns(eq), index=pd.to_datetime(dates[1:]))
    m = naive.metrics(r, label, ci=False)
    for k in ("sharpe_ci", "pf_ci", "gate4", "gate7"):
        m.pop(k, None)
    return m


def per_year(res, dates):
    eq = np.asarray(res["eq"], float)
    yrs = sorted({d[:4] for d in dates})
    out = OrderedDict()
    for y in yrs:
        ix = [t for t, d in enumerate(dates) if d[:4] == y and t >= 1]
        if not ix:
            continue
        t0, t1 = ix[0], ix[-1]
        r = eq[t0:t1 + 1] / eq[t0 - 1:t1] - 1.0
        out[y] = dict(first_date=dates[t0], last_date=dates[t1], n_days=len(ix),
                      return_pct=float((eq[t1] / eq[t0 - 1] - 1.0) * 100.0),
                      pnl_usd=float(eq[t1] - eq[t0 - 1]),
                      start_equity=float(eq[t0 - 1]), end_equity=float(eq[t1]),
                      sharpe=naive.sharpe(r), pf=naive.profit_factor(r), max_dd_pct=naive.max_drawdown(r) * 100.0,
                      n_rotations=int(sum(res["rot_day"][t0:t1 + 1])),
                      fixed_cost_usd=float(sum(res["fix_day"][t0:t1 + 1])))
    return out


def pool_diag(res, pools):
    """Per-pool placeability / tracking diagnostics of a diag run (mode exec) or target sizing (mode ideal)."""
    dg = res["diag"]
    T = len(dg["V"])
    out = OrderedDict()
    for i, p in enumerate(pools):
        V = np.array([dg["V"][t][i] for t in range(T)])
        N = np.array([dg["N"][t][i] for t in range(T)])
        ref = np.array([dg["REF"][t][i] for t in range(T)])
        d = OrderedDict(gm_leg_usd=summ(V), target_hedge_usd=summ(N), ref_price=summ(ref))
        if res["mode"] == "exec":
            H = np.array([dg["H"][t][i] for t in range(T)])
            PL = np.array([dg["PL"][t][i] for t in range(T)], dtype=bool)
            Q = np.array([dg["QMIN_USD"][t][i] for t in range(T)])
            LU = np.array([dg["LOT_USD"][t][i] for t in range(T)])
            err = np.abs(H - N)
            rel_bp = err / np.maximum(N, 1e-12) * 1e4
            d.update(min_executable_position_usd=summ(Q),
                     placeable_fraction=float(PL.mean()), placeable_days=int(PL.sum()), n_days=int(T),
                     mean_abs_tracking_error_bp_of_position=float(rel_bp.mean()),
                     median_abs_tracking_error_bp=float(np.median(rel_bp)),
                     mean_abs_tracking_error_usd=float(err.mean()),
                     zero_hedge_days=int((H <= 1e-12).sum()),
                     days_target_below_min_executable=int(T - PL.sum()),
                     fraction_overhedged_gt25pct=float((H > 1.25 * N).mean()),
                     fraction_underhedged_gt25pct=float((H < 0.75 * N).mean()),
                     lot_step_usd=summ(LU),
                     lot_le_10pct_of_target_fraction=float((LU <= 0.10 * N).mean()),
                     fraction_within_25pct_of_target=float((rel_bp <= 2500.0).mean()),
                     mean_held_over_target=float((H / np.maximum(N, 1e-12)).mean()),
                     mean_residual_delta_pct_of_gm_leg=float(((N - H) / np.maximum(V, 1e-12)).mean() * 100.0))
        out[p] = d
    return out


def summ(a):
    a = np.asarray(a, float)
    return dict(mean=float(a.mean()), min=float(a.min()), p05=float(np.percentile(a, 5)),
                median=float(np.median(a)), p95=float(np.percentile(a, 95)), max=float(a.max()))


def pack(name, res, capital, dates, extra=None, with_year=True):
    eq = res["eq"]
    n_days = len(eq) - 1
    yrs = n_days / 365.0
    S = res["S"]
    m = core_metrics(eq, dates, name)
    d = OrderedDict(name=name, capital=capital, mode=res["mode"], rule=res["rule"], band=res["band"], rot=res["rot"],
                    pools=res["pools"], metrics=m,
                    equity_first=float(eq[0]), equity_end=float(eq[-1]),
                    entry_cost_inside_engine_usd=float(capital - eq[0]),
                    pnl_vs_capital_usd=float(eq[-1] - capital), pnl_from_first_snapshot_usd=float(eq[-1] - eq[0]),
                    total_return_pct_from_first_snapshot=float((eq[-1] / eq[0] - 1.0) * 100.0),
                    n_days=n_days, years=yrs,
                    n_rotations=int(res["n_tx"]), rotations_per_year=float(res["n_tx"] / yrs),
                    n_gm_actions=int(res["n_gm_actions"]),
                    attribution_usd=dict(lp_pnl=S["lp"], perp_hedge_pnl=S["hedge"], funding_received=S["fnd"],
                                         perp_trading_cost=-S["rebal"], rotation_proportional_cost=-res["tx_prop"],
                                         rotation_fixed_cost=-res["tx_fixed"]),
                    fixed_cost_usd_total=float(res["tx_fixed"]),
                    fixed_cost_drag_pct_per_year=float(res["tx_fixed"] / yrs / capital * 100.0),
                    rotation_proportional_cost_pct_per_year=float(res["tx_prop"] / yrs / capital * 100.0),
                    perp_trading_cost_pct_per_year=float(S["rebal"] / yrs / capital * 100.0),
                    total_rotation_cost_usd=float(res["tx_cost"]),
                    total_rotation_cost_bp_per_year_of_capital=float(res["tx_cost"] / yrs / capital * 1e4),
                    min_margin_coverage_pre_rotation=res["minpre"], min_margin_coverage_post=res["minbal"],
                    days_coverage_pre_below_0p25=int(sum(1 for c in res["cov_day"] if c is not None and c < 0.25)),
                    days_coverage_pre_below_0p05_liquidation_zone_proxy=int(sum(1 for c in res["cov_day"] if c is not None and c < 0.05)),
                    days_coverage_pre_below_0_margin_exhausted=int(sum(1 for c in res["cov_day"] if c is not None and c < 0.0)))
    if with_year:
        d["per_year"] = per_year(res, dates)
    if extra:
        d.update(extra)
    return d


# ============================================================================ step 1: anchor at $250k
def paper_engine_replay(F, arm_names):
    """Replay the imported paper-harness engine (paper.advance_engine) exactly as selftest_paper_engine does."""
    arms = {n: paper.new_arm(n) for n in arm_names}
    prev = None
    for t in range(F["T"]):
        snap = dict(ts=F["ts"][t], date=F["dates"][t],
                    pools={s: dict(D=float(F["D"][t][i]), gm_px=float(F["GM"][t][i])) for i, s in enumerate(POOLS)},
                    perp_open={s: float(F["PX"][t][i]) for i, s in enumerate(POOLS)})
        fnd = None if prev is None else {s: float(F["FU"][t - 1][i]) for i, s in enumerate(POOLS)}
        paper.advance_engine(arms, prev, snap, fnd, PARAMS)
        prev = snap
    return arms


def close(a, b, rel=1e-9, ab=1e-12):
    return abs(a - b) <= max(ab, rel * max(abs(a), abs(b)))


def step1_anchor(F):
    log("STEP 1  anchor: engine replay + generalised ledger at $250k vs committed results.json")
    arms = paper_engine_replay(F, ["primary", "ethbtc"])
    out = OrderedDict()
    checks = []
    for (label, arm_name), path in zip([("ETH+BTC+SOL", "primary"), ("ETH+BTC", "ethbtc")], COMMITTED.values()):
        ref = json.load(open(path, encoding="utf-8"))["self_funding_ledger"]
        arm = arms[arm_name]
        eq_engine = [x["eq"] for x in arm["eq"]]
        m_engine = core_metrics(eq_engine, F["dates"], "engine")
        pools = SETS[label]
        cost = make_cost("central", CAP_BASE, pools, fixed_const=MODEL_FIXED_USD)
        cost["taker"] = paper.SC["perp_taker"]                     # engine 'typical' = 5 bp taker
        cost["ee"] = paper.ee_rate_for(PARAMS, pools)              # engine ee at the engine's CAPITAL
        res = run_ledger(F, pools, CAP_BASE, cost, mode="ideal")
        m_mine = core_metrics(res["eq"], F["dates"], "mine")
        maxdiff = max(abs(a - b) / max(abs(a), 1.0) for a, b in zip(eq_engine, res["eq"]))
        row = OrderedDict(
            committed=dict(n_rotations=ref["n_rotations"], rotation_cost_usd=ref["rotation_cost_usd"],
                           worst_margin_coverage_post_rotation=ref["worst_margin_coverage"], sharpe=ref["metrics"]["sharpe"],
                           ann_ret=ref["metrics"]["ann_ret"], ann_vol=ref["metrics"]["ann_vol"], pf=ref["metrics"]["pf"],
                           max_dd=ref["metrics"]["max_dd"], n=ref["metrics"]["n"]),
            imported_engine=dict(n_rotations=arm["n_tx"], rotation_cost_usd=arm["tx_cost"],
                                 worst_margin_coverage=arm["minbal_ratio"],
                                 min_margin_coverage_PRE_rotation=arm["minpre_ratio"], sharpe=m_engine["sharpe"],
                                 ann_ret=m_engine["ann_ret"], ann_vol=m_engine["ann_vol"], pf=m_engine["pf"],
                                 max_dd=m_engine["max_dd"], n=m_engine["n"]),
            generalised_ledger=dict(n_rotations=res["n_tx"], rotation_cost_usd=res["tx_cost"],
                                    rotation_fixed_usd=res["tx_fixed"], rotation_proportional_usd=res["tx_prop"],
                                    worst_margin_coverage=res["minbal"], min_margin_coverage_PRE_rotation=res["minpre"],
                                    sharpe=m_mine["sharpe"],
                                    ann_ret=m_mine["ann_ret"], ann_vol=m_mine["ann_vol"], pf=m_mine["pf"],
                                    max_dd=m_mine["max_dd"], n=m_mine["n"]),
            max_rel_equity_diff_engine_vs_generalised=maxdiff,
            note_margin=("The committed 'worst_margin_coverage' is measured AFTER the daily rotation. Before rotation the same ledger dips "
                         "lower (see min_margin_coverage_PRE_rotation); a value below 0 means the margin balance was exhausted between "
                         "daily top-ups. The ledger does not model liquidation."))
        out[label] = row
        for who, blk in (("imported_engine", row["imported_engine"]), ("generalised_ledger", row["generalised_ledger"])):
            checks.append((f"{label} {who}: rotations", blk["n_rotations"] == ref["n_rotations"],
                           f"{blk['n_rotations']} vs {ref['n_rotations']}"))
            checks.append((f"{label} {who}: rotation cost", close(blk["rotation_cost_usd"], ref["rotation_cost_usd"]),
                           f"{blk['rotation_cost_usd']:.6f} vs {ref['rotation_cost_usd']:.6f}"))
            checks.append((f"{label} {who}: worst margin coverage",
                           close(blk["worst_margin_coverage"], ref["worst_margin_coverage"]),
                           f"{blk['worst_margin_coverage']:.9f} vs {ref['worst_margin_coverage']:.9f}"))
            for k in ("n", "ann_ret", "ann_vol", "sharpe", "pf", "max_dd"):
                checks.append((f"{label} {who}: {k}", close(float(blk[k]), float(ref["metrics"][k])),
                               f"{float(blk[k]):.12g} vs {float(ref['metrics'][k]):.12g}"))
        checks.append((f"{label}: generalised equity path == engine equity path (max rel diff < 1e-9)",
                       maxdiff < 1e-9, f"{maxdiff:.3e}"))
        checks.append((f"{label}: pre-rotation min coverage engine == generalised",
                       close(arm["minpre_ratio"], res["minpre"]), f"{arm['minpre_ratio']:.9f} vs {res['minpre']:.9f}"))
    # exec machinery: with non-binding filters it must reduce to the ideal engine; with real filters it must stay close
    free = {p: dict(step=1e-7, min_qty=0.0, min_notional=0.0) for p in POOLS}
    cost = make_cost("central", CAP_BASE, POOLS, fixed_const=MODEL_FIXED_USD)
    cost["taker"] = paper.SC["perp_taker"]
    cost["ee"] = paper.ee_rate_for(PARAMS, POOLS)
    r_ideal = run_ledger(F, POOLS, CAP_BASE, cost, mode="ideal")
    r_free = run_ledger(F, POOLS, CAP_BASE, cost, mode="exec", rule="nearest", band=0.0, filters=free)
    md = max(abs(a - b) / max(abs(a), 1.0) for a, b in zip(r_ideal["eq"], r_free["eq"]))
    checks.append(("exec machinery with non-binding filters == ideal ledger at $250k (max rel equity diff < 1e-6)",
                   md < 1e-6 and r_free["n_tx"] == r_ideal["n_tx"], f"{md:.3e}, rotations {r_free['n_tx']} vs {r_ideal['n_tx']}"))
    real_f = {p: FILTERS_RESEARCH[p] for p in POOLS}
    r_real = run_ledger(F, POOLS, CAP_BASE, cost, mode="exec", rule="nearest", band=0.0, filters=real_f, diag=True)
    r_floor = run_ledger(F, POOLS, CAP_BASE, cost, mode="exec", rule="harness_floor", band=0.0, filters=real_f, diag=True)
    m_real = core_metrics(r_real["eq"], F["dates"], "x")
    m_floor = core_metrics(r_floor["eq"], F["dates"], "x")
    out["exec_at_250k_with_real_filters"] = dict(
        nearest=dict(sharpe=m_real["sharpe"], ann_ret=m_real["ann_ret"], n_rotations=r_real["n_tx"],
                     pool_tracking=pool_diag(r_real, POOLS)),
        harness_floor=dict(sharpe=m_floor["sharpe"], ann_ret=m_floor["ann_ret"], n_rotations=r_floor["n_tx"],
                           pool_tracking=pool_diag(r_floor, POOLS)),
        note="At $250k the lot rules bind only at the bp level; this shows the executable path collapses to the ideal ledger at scale.")
    out["exec_free_filters_vs_ideal_max_rel_equity_diff"] = md
    ok = all(c[1] for c in checks)
    for name, good, det in checks:
        log(f"  [{'PASS' if good else 'FAIL'}] {name}  ({det})")
    out["checks"] = [dict(name=n_, passed=bool(g), detail=d_) for n_, g, d_ in checks]
    out["all_checks_passed"] = bool(ok)
    return out, ok


# ============================================================================ fan / bootstrap
def fan(r, horizon, seed, start_equity=CAP, demean=False, n_paths=BOOT_N, block=BOOT_BLOCK):
    r = np.asarray(r, float)
    if demean:
        r = r - r.mean()
    n = len(r)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(horizon / block))
    starts = rng.integers(0, n, size=(n_paths, nb))
    ii = ((starts[:, :, None] + np.arange(block)[None, None, :]) % n).reshape(n_paths, -1)[:, :horizon]
    B = r[ii]
    eq = start_equity * np.cumprod(1.0 + B, axis=1)
    eq0 = np.concatenate([np.full((n_paths, 1), start_equity), eq], axis=1)
    peak = np.maximum.accumulate(eq0, axis=1)
    dd = 1.0 - eq0 / peak
    final = eq[:, -1]
    mdd = dd.max(axis=1)
    pts = sorted(set(list(range(0, horizon + 1, 30)) + [horizon]))
    qs = [5, 25, 50, 75, 95]
    pct = [1, 5, 10, 25, 50, 75, 90, 95, 99]
    return OrderedDict(
        horizon_days=horizon, n_paths=n_paths, block=block, seed=seed, demeaned=bool(demean),
        equity_final_percentiles={f"p{q:02d}": float(np.percentile(final, q)) for q in pct},
        equity_final_mean=float(final.mean()),
        p_final_below_start=float((final < start_equity).mean()),
        p_equity_ever_at_or_below_250=float((eq0.min(axis=1) <= 250.0).mean()),
        p_max_drawdown_above_30pct=float((mdd > 0.30).mean()),
        max_drawdown_percentiles_pct={f"p{q:02d}": float(np.percentile(mdd, q) * 100.0) for q in (50, 90, 95, 99)},
        equity_min_over_path_percentiles={f"p{q:02d}": float(np.percentile(eq0.min(axis=1), q)) for q in (1, 5, 50)},
        fan_points_day=pts,
        fan_equity_percentiles={f"p{q:02d}": [float(x) for x in np.percentile(eq0[:, pts], q, axis=0)] for q in qs})


# ============================================================================ live filter cross-check (optional)
def crosscheck_filters():
    url = "https://fapi.binance.com/fapi/v1/exchangeInfo"
    rec = OrderedDict(url=url, accessed_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            info = json.loads(resp.read().decode("utf-8"))
        rec["server_time_ms"] = info.get("serverTime")
        found = {}
        for s in info["symbols"]:
            for p, f in FILTERS_RESEARCH.items():
                if s["symbol"] == f["symbol"]:
                    fl = {x["filterType"]: x for x in s["filters"]}
                    found[p] = dict(step=float(fl["LOT_SIZE"]["stepSize"]), min_qty=float(fl["LOT_SIZE"]["minQty"]),
                                    market_step=float(fl["MARKET_LOT_SIZE"]["stepSize"]),
                                    market_min_qty=float(fl["MARKET_LOT_SIZE"]["minQty"]),
                                    min_notional=float(fl["MIN_NOTIONAL"]["notional"]))
        del info
        rec["live"] = found
        rec["matches_research_stage"] = all(
            p in found and found[p]["step"] == f["step"] and found[p]["min_qty"] == f["min_qty"]
            and found[p]["min_notional"] == f["min_notional"] for p, f in FILTERS_RESEARCH.items())
    except Exception as e:  # noqa: BLE001
        rec["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        rec["matches_research_stage"] = None
    return rec


# ============================================================================ helpers
def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return f if math.isfinite(f) else None
    return o


def first_stable(caps, flags):
    """Smallest capital such that the condition holds there and at every larger grid capital."""
    k = None
    for i in range(len(caps) - 1, -1, -1):
        if flags[i]:
            k = i
        else:
            break
    return caps[k] if k is not None else None


def first_any(caps, flags):
    for c, f in zip(caps, flags):
        if f:
            return c
    return None


def slug(s):
    return s.replace("+", "_")


# ============================================================================ main
def main():
    global PARAMS
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-live", action="store_true", help="skip the optional public Binance exchangeInfo cross-check")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    PARAMS = pdlp.fetch_market_params()          # cached market_params.json (read only)
    log("building feed from the repo caches ...")
    F = build_feed()
    dates = F["dates"]
    n_days = F["T"] - 1
    years = n_days / 365.0
    log(f"feed: {dates[0]} .. {dates[-1]}  snapshots={F['T']}  daily returns={n_days}  years={years:.3f}")
    R = OrderedDict()
    R["meta"] = OrderedDict(
        script="crypto_500.py", generated_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
        capital_usd=CAP, data_first_snapshot=dates[0], data_last_snapshot=dates[-1], n_snapshots=F["T"],
        n_daily_returns=n_days, years=years,
        bootstrap=dict(n_paths=BOOT_N, block=BOOT_BLOCK, seed=BOOT_SEED, horizons=list(HORIZONS),
                       headline_horizon_days=HEADLINE_HORIZON),
        policy=dict(margin_fraction=MF, rotation_band=[BAND_LO, BAND_HI], model_fixed_usd_per_rotation=MODEL_FIXED_USD,
                    exec_no_trade_band=EXEC_BAND, placeable_min_fraction=PLACEABLE_MIN_FRAC,
                    tracking_ok_bp=TRACK_OK_BP, fixed_drag_target_pct_per_year=FIXED_DRAG_TARGET_PCT),
        source_of_truth=["paper_trade_naive_hedge.py (engine, imported read-only)",
                         "selftest_paper_engine.py (replay method)", "results_naive_delta_neutral_gm_lp/results.json",
                         "results_naive_delta_neutral_gm_lp_ETHBTC_ONLY/results.json"],
        note_windows=("Pre-COVID is not applicable: GMX v2 GM pools began in Aug 2023 (first usable daily snapshot "
                      f"{dates[0]}), so no GM-pool history exists before the 2020 pandemic. The post-pandemic window "
                      "and the full-history window therefore coincide."))
    R["windows"] = OrderedDict(
        pre_covid=dict(applicable=False, reason="GMX v2 GM pools launched Aug 2023; no pool, no funding-hedge history exists before 2020-03."),
        post_pandemic=dict(applicable=True, first=dates[0], last=dates[-1], identical_to="full_history"),
        full_history=dict(applicable=True, first=dates[0], last=dates[-1], n_daily_returns=n_days))

    # ---------------------------------------------------------------- live filters
    if args.skip_live:
        R["filters"] = dict(used=FILTERS_RESEARCH, live_crosscheck="skipped (--skip-live)")
    else:
        log("cross-checking Binance USD-M filters (public exchangeInfo) ...")
        cc = crosscheck_filters()
        log(f"  live cross-check: matches={cc.get('matches_research_stage')} err={cc.get('error')}")
        R["filters"] = dict(used=FILTERS_RESEARCH, live_crosscheck=cc)
    FILT = {p: FILTERS_RESEARCH[p] for p in POOLS}

    # ---------------------------------------------------------------- step 1
    anchor, ok = step1_anchor(F)
    R["step1_anchor_250k"] = anchor
    if not ok:
        R["status"] = "ANCHOR_FAILED"
        with open(os.path.join(OUT, "crypto_500_results.json"), "w", encoding="utf-8") as f:
            json.dump(clean(R), f, indent=1)
        log("ANCHOR FAILED -- stopping; nothing further is reported as a result")
        sys.exit(1)

    # ---------------------------------------------------------------- step 2: hedge feasibility at $500
    log("STEP 2  hedge sizing and placeability at $500")
    step2 = OrderedDict()
    diag_runs = {}
    for sname, pools in SETS.items():
        cost = make_cost("central", CAP, pools)
        r_ideal = run_ledger(F, pools, CAP, cost, mode="ideal", diag=True)
        r_floor = run_ledger(F, pools, CAP, cost, mode="exec", rule="harness_floor", band=0.0, filters=FILT, diag=True)
        r_near = run_ledger(F, pools, CAP, cost, mode="exec", rule="nearest", band=0.0, filters=FILT, diag=True)
        diag_runs[sname] = dict(ideal=r_ideal, floor=r_floor, near=r_near)
        pd_floor, pd_near = pool_diag(r_floor, pools), pool_diag(r_near, pools)
        pd_ideal = pool_diag(r_ideal, pools)
        per_pool = OrderedDict()
        for p in pools:
            per_pool[p] = OrderedDict(
                allocation_rule=("equal weight of the deployed capital across the pools in the set at opening (margin 20 % of hedge notional, rest in GM); "
                                 "afterwards the engine never re-equalises the legs, they drift with pool returns and pro-rata rotations"),
                gm_leg_usd_ideal_run=pd_ideal[p]["gm_leg_usd"], required_hedge_notional_usd_ideal_run=pd_ideal[p]["target_hedge_usd"],
                ref_price_usd=pd_ideal[p]["ref_price"],
                harness_floor_rule=pd_floor[p], nearest_lot_rule=pd_near[p])
        placeable_ok = {p: pd_near[p]["placeable_fraction"] >= PLACEABLE_MIN_FRAC for p in pools}
        v0 = float(sum(r_ideal["diag"]["V"][0]))
        step2[sname] = OrderedDict(
            per_pool=per_pool, all_pools_placeable_at_least_95pct_of_days=bool(all(placeable_ok.values())),
            placeable_ok_by_pool=placeable_ok,
            opening_split_ideal_run=dict(initial_gm_usd_after_entry_cost=v0, initial_margin_usd=float(r_ideal["eq"][0] - v0),
                                         gm_leg_usd_per_pool=[float(x) for x in r_ideal["diag"]["V"][0]],
                                         required_hedge_usd_per_pool=[float(x) for x in r_ideal["diag"]["N"][0]]))
        line = "  ".join(f"{p}: placeable {pd_near[p]['placeable_fraction']:.1%} track {pd_near[p]['mean_abs_tracking_error_bp_of_position']:.0f}bp zero {pd_near[p]['zero_hedge_days']}d" for p in pools)
        log(f"  {sname:12s} {line}")
    R["step2_hedge_feasibility_500"] = step2
    # headline executable set: widest set whose pools are ALL placeable >= 95 % of days (pre-registered order)
    headline_set = None
    for sname in SETS:
        if step2[sname]["all_pools_placeable_at_least_95pct_of_days"]:
            headline_set = sname
            break
    R["headline_executable_set_rule"] = ("widest pool set (3 pools > 2 pools > 1 pool, in the order ETH+BTC+SOL, ETH+BTC, ETH+SOL, ETH) whose every "
                                         "pool can place the required hedge on >= 95 % of days under the live filters; if none, ETH")
    if headline_set is None:
        headline_set = "ETH"
    R["headline_executable_set"] = headline_set
    log(f"  headline executable set = {headline_set}")

    # ---------------------------------------------------------------- step 3: variants at $500
    log("STEP 3  variants at $500")
    variants = OrderedDict()
    eq_csv = OrderedDict()

    def add(name, res, pools, csv_out=False, with_year=True, extra=None):
        variants[name] = pack(name, res, CAP, dates, extra=extra, with_year=with_year)
        if csv_out:
            eq_csv[name] = res["eq"]
        return res

    runs = {}
    for sname, pools in SETS.items():
        s = slug(sname)
        cst = make_cost("central", CAP, pools)
        runs[("unhedged", sname)] = add(f"unhedged__{s}", run_unhedged(F, pools, CAP, cst["ee"]), pools, True)
        c5 = make_cost("central", CAP, pools, fixed_const=MODEL_FIXED_USD)
        runs[("ideal_model5", sname)] = add(f"ideal_model5__{s}", run_ledger(F, pools, CAP, c5, mode="ideal"), pools, True)
        runs[("ideal_real", sname)] = add(f"ideal_real__{s}", run_ledger(F, pools, CAP, cst, mode="ideal", diag=True), pools, True)
        r_ex = run_ledger(F, pools, CAP, cst, mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT, rot="proportional", diag=True)
        runs[("exec", sname)] = add(f"exec__{s}", r_ex, pools, True,
                                    extra=dict(pool_tracking=pool_diag(r_ex, pools)))
        # sensitivities (cheap): band sweep, harness rule, rotation policy, cost cases
        for b in (0.0, 0.05, 0.20, 0.30):
            add(f"exec_band{int(round(b * 100)):02d}__{s}",
                run_ledger(F, pools, CAP, cst, mode="exec", rule="nearest", band=b, filters=FILT), pools, False, False)
        add(f"exec_harness_floor_band00__{s}",
            run_ledger(F, pools, CAP, cst, mode="exec", rule="harness_floor", band=0.0, filters=FILT), pools, False, False)
        add(f"exec_greedy_rotation__{s}",
            run_ledger(F, pools, CAP, cst, mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT, rot="greedy"), pools, False, False)
        add(f"ideal_real_greedy_rotation__{s}",
            run_ledger(F, pools, CAP, cst, mode="ideal", rot="greedy"), pools, False, False)
        for case in ("low", "high", "bnb", "maker"):
            cc_ = make_cost(case, CAP, pools)
            add(f"exec_cost_{case}__{s}",
                run_ledger(F, pools, CAP, cc_, mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT), pools,
                case in ("low", "high") and sname == "ETH+BTC+SOL", False)
            add(f"ideal_real_cost_{case}__{s}", run_ledger(F, pools, CAP, cc_, mode="ideal"), pools, False, False)
        m = variants[f"exec__{s}"]["metrics"]
        log(f"  {sname:12s} exec: end ${variants[f'exec__{s}']['equity_end']:.2f}  ann {m['ann_ret']:.2%} sharpe {m['sharpe']:.2f} "
            f"rot {variants[f'exec__{s}']['n_rotations']} fixed drag {variants[f'exec__{s}']['fixed_cost_drag_pct_per_year']:.2f}%/yr "
            f"| ideal_real end ${variants[f'ideal_real__{s}']['equity_end']:.2f} ann {variants[f'ideal_real__{s}']['metrics']['ann_ret']:.2%}")
    R["variants"] = variants

    # ---------------------------------------------------------------- one-time Thai on/off-ramp (separate line)
    hs = slug(headline_set)
    hv = variants[f"exec__{hs}"]
    # engine-internal entry cost = (capital - first equity): GM entry fee/impact + first-day perp taker fees
    overlap = float(CAP - runs[("exec", headline_set)]["eq"][0])
    ot = OrderedDict(
        as_of="2026-09-21 (research-stage live-verified cost basis; not re-fetched in this compute stage)",
        items=ONE_TIME, engine_internal_entry_cost_usd_already_in_strategy_return=overlap,
        note=("The engine already charges the GM deposit fee and price impact and the opening perp taker fee inside the "
              "strategy return (equity at the first snapshot is already net of them). The research stage's entry total "
              "also contains those items, so the non-overlapping entry line below subtracts them; exit costs are not in "
              "the strategy return at all (the series ends at mark-to-market)."))
    ot["entry_non_overlapping_usd"] = dict(low=ONE_TIME["entry_total_usd"]["low"] - overlap,
                                           central=ONE_TIME["entry_total_usd"]["central"] - overlap,
                                           high=ONE_TIME["entry_total_usd"]["high"] - overlap)
    ot["exit_usd"] = dict(low=ONE_TIME["exit_total_usd"]["low"], central=ONE_TIME["exit_total_usd"]["central_midpoint_of_range"],
                          high=ONE_TIME["exit_total_usd"]["high"])
    ot["one_time_total_non_overlapping_usd"] = dict(
        low=ot["entry_non_overlapping_usd"]["low"] + ot["exit_usd"]["low"],
        central=ot["entry_non_overlapping_usd"]["central"] + ot["exit_usd"]["central"],
        high=ot["entry_non_overlapping_usd"]["high"] + ot["exit_usd"]["high"])
    R["one_time_thai_ramp_and_onboarding"] = ot

    def net_after_one_time(v):
        e = v["equity_end"]
        return OrderedDict(
            equity_end_before_one_time_usd=e,
            after_one_time_low_cost_usd=e - ot["one_time_total_non_overlapping_usd"]["low"],
            after_one_time_central_usd=e - ot["one_time_total_non_overlapping_usd"]["central"],
            after_one_time_high_cost_usd=e - ot["one_time_total_non_overlapping_usd"]["high"])
    for name, v in variants.items():
        if name.startswith(("exec__", "ideal_real__", "ideal_model5__")):
            v["after_one_time_thai_ramp_and_onboarding"] = net_after_one_time(v)

    # ---------------------------------------------------------------- step 4: by year and full window
    log("STEP 4  by calendar year / full window")
    tbl = OrderedDict()
    for name, v in variants.items():
        if name.startswith(("exec__", "ideal_real__", "ideal_model5__", "unhedged__")):
            tbl[name] = OrderedDict(per_year=v["per_year"],
                                    full_window=OrderedDict(
                                        first=dates[0], last=dates[-1], n_days=n_days, equity_first=v["equity_first"],
                                        equity_end=v["equity_end"], pnl_from_first_snapshot_usd=v["pnl_from_first_snapshot_usd"],
                                        ann_ret=v["metrics"]["ann_ret"], sharpe=v["metrics"]["sharpe"], pf=v["metrics"]["pf"],
                                        max_dd=v["metrics"]["max_dd"], n_rotations=v["n_rotations"]))
    R["per_year_and_full_window"] = tbl
    R["per_window_summary"] = OrderedDict(
        pre_covid=dict(applicable=False, result="n/a (no GM pools before Aug 2023)"),
        post_pandemic_and_full_history=OrderedDict(
            headline_variant=f"exec__{hs}", first=dates[0], last=dates[-1],
            end_equity_usd_from_500=hv["equity_end"], pnl_usd=hv["pnl_from_first_snapshot_usd"],
            ann_ret=hv["metrics"]["ann_ret"], sharpe=hv["metrics"]["sharpe"], max_dd=hv["metrics"]["max_dd"],
            end_equity_after_one_time_central_usd=hv["after_one_time_thai_ramp_and_onboarding"]["after_one_time_central_usd"]))

    # ---------------------------------------------------------------- step 5: bootstrap fan
    log("STEP 5  block bootstrap")
    fans = OrderedDict()
    fan_src = [(f"exec__{slug(s)}", runs[("exec", s)]) for s in SETS]
    fan_src += [(f"ideal_real__{slug('ETH+BTC+SOL')}", runs[("ideal_real", "ETH+BTC+SOL")]),
                (f"ideal_model5__{slug('ETH+BTC+SOL')}", runs[("ideal_model5", "ETH+BTC+SOL")])]
    for name, res in fan_src:
        r = daily_returns(res["eq"])
        fans[name] = OrderedDict(source_daily_returns=dict(n=len(r), mean=float(r.mean()), sd=float(r.std(ddof=1))),
                                 by_horizon={str(h): fan(r, h, BOOT_SEED) for h in HORIZONS},
                                 no_edge_null_demeaned_365=fan(r, HEADLINE_HORIZON, BOOT_SEED, demean=True))
    R["fan"] = OrderedDict(
        headline_variant=f"exec__{hs}",
        method=("circular moving-block bootstrap of the variant's daily net returns (block 20, 2000 paths, fixed seed), "
                "compounded from $500; returns already include the fixed costs and lot effects at $500. The sample is the "
                "single 2023-09..2026-09 window, so the tails are lower bounds, not stress tests."),
        variants=fans)
    hf = fans[f"exec__{hs}"]["by_horizon"][str(HEADLINE_HORIZON)]
    log(f"  headline {hs}: 365d median ${hf['equity_final_percentiles']['p50']:.0f}  P5 ${hf['equity_final_percentiles']['p05']:.0f}  "
        f"P95 ${hf['equity_final_percentiles']['p95']:.0f}  P(final<500)={hf['p_final_below_start']:.3f}  "
        f"P(min<=250)={hf['p_equity_ever_at_or_below_250']:.3f}  P(mdd>30%)={hf['p_max_drawdown_above_30pct']:.3f}")

    # ---------------------------------------------------------------- step 6: capital ladder, thresholds, drag table
    log("STEP 6  capital ladder")
    anchors = [250, 500, 1000, 2000, 5000, 10000, 25000, 50000, 100000, 250000]
    GRID_MIN = 100.0
    grid = sorted(set([float(round(x)) for x in np.geomspace(GRID_MIN, 250000, 161)] + [float(a) for a in anchors]))
    pools3 = SETS["ETH+BTC+SOL"]
    ladder = []
    for c in grid:
        cst = make_cost("central", c, pools3)
        r_feas = run_ledger(F, pools3, c, cst, mode="exec", rule="nearest", band=0.0, filters=FILT, diag=True)
        pdg = pool_diag(r_feas, pools3)
        fbs = OrderedDict()
        for sname_, pl_ in SETS.items():
            if sname_ == "ETH+BTC+SOL":
                pdg_ = pdg
            else:
                pdg_ = pool_diag(run_ledger(F, pl_, c, make_cost("central", c, pl_), mode="exec", rule="nearest", band=0.0,
                                            filters=FILT, diag=True), pl_)
            fbs[sname_] = dict(min_placeable_fraction=min(pdg_[p]["placeable_fraction"] for p in pl_),
                               max_mean_tracking_error_bp=max(pdg_[p]["mean_abs_tracking_error_bp_of_position"] for p in pl_),
                               min_lot_le_10pct_fraction=min(pdg_[p]["lot_le_10pct_of_target_fraction"] for p in pl_))
        r_c = run_ledger(F, pools3, c, cst, mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT)
        r_g = run_ledger(F, pools3, c, cst, mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT, rot="greedy")
        r_lo = run_ledger(F, pools3, c, make_cost("low", c, pools3), mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT)
        r_hi = run_ledger(F, pools3, c, make_cost("high", c, pools3), mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT)
        r_m5 = run_ledger(F, pools3, c, make_cost("central", c, pools3, fixed_const=MODEL_FIXED_USD), mode="ideal")
        r_i = run_ledger(F, pools3, c, cst, mode="ideal")
        yrs = n_days / 365.0

        def drag(r_):
            return r_["tx_fixed"] / yrs / c * 100.0
        met_c = core_metrics(r_c["eq"], dates, "x")
        met_i = core_metrics(r_i["eq"], dates, "x")
        row = OrderedDict(
            capital=c,
            placeable_fraction={p: pdg[p]["placeable_fraction"] for p in pools3},
            mean_tracking_error_bp={p: pdg[p]["mean_abs_tracking_error_bp_of_position"] for p in pools3},
            zero_hedge_days={p: pdg[p]["zero_hedge_days"] for p in pools3},
            lot_le_10pct_of_target_fraction={p: pdg[p]["lot_le_10pct_of_target_fraction"] for p in pools3},
            min_placeable_fraction=min(pdg[p]["placeable_fraction"] for p in pools3),
            max_mean_tracking_error_bp=max(pdg[p]["mean_abs_tracking_error_bp_of_position"] for p in pools3),
            min_lot_le_10pct_fraction=min(pdg[p]["lot_le_10pct_of_target_fraction"] for p in pools3),
            feasibility_by_set=fbs,
            n_rotations_exec=r_c["n_tx"], rotations_per_year_exec=r_c["n_tx"] / yrs,
            fixed_cost_drag_pct_per_year=dict(central_proportional=drag(r_c), central_greedy=drag(r_g), low_proportional=drag(r_lo),
                                              high_proportional=drag(r_hi), model_5usd_ideal=r_m5["tx_fixed"] / yrs / c * 100.0,
                                              ideal_real_proportional=drag(r_i)),
            rotations_greedy=r_g["n_tx"],
            proportional_rotation_cost_pct_per_year=r_c["tx_prop"] / yrs / c * 100.0,
            perp_trading_cost_pct_per_year=r_c["S"]["rebal"] / yrs / c * 100.0,
            ann_ret_exec=met_c["ann_ret"], sharpe_exec=met_c["sharpe"], ann_ret_ideal_real=met_i["ann_ret"],
            sharpe_ideal_real=met_i["sharpe"], equity_end_per_dollar_exec=r_c["eq"][-1] / c)
        ladder.append(row)
    caps = [r["capital"] for r in ladder]
    thr = OrderedDict()
    for lvl, frac in (("placeable_ge_95pct", 0.95), ("placeable_ge_99pct", 0.99), ("placeable_all_days", 1.0)):
        flags = [r["min_placeable_fraction"] >= frac - 1e-12 for r in ladder]
        thr[f"executable_all_three_pools__{lvl}"] = dict(smallest_capital_stable=first_stable(caps, flags),
                                                         first_capital_where_it_holds=first_any(caps, flags))
    flags = [r["max_mean_tracking_error_bp"] <= TRACK_OK_BP for r in ladder]
    thr["well_sized_hedge_all_three_pools__mean_tracking_le_10pct"] = dict(smallest_capital_stable=first_stable(caps, flags),
                                                                          first_capital_where_it_holds=first_any(caps, flags))
    flags = [r["min_lot_le_10pct_fraction"] >= PLACEABLE_MIN_FRAC for r in ladder]
    thr["fine_grained_hedge_all_three_pools__lot_le_10pct_of_target_on_ge_95pct_days"] = dict(
        smallest_capital_stable=first_stable(caps, flags), first_capital_where_it_holds=first_any(caps, flags),
        note="same definition as the research stage's static 'lot under 10 % of target' estimate ($5,830 at BTC ~ $83.8k), evaluated on the 2023-2026 price path")
    by_set = OrderedDict()
    for sname_ in SETS:
        f95 = [r["feasibility_by_set"][sname_]["min_placeable_fraction"] >= PLACEABLE_MIN_FRAC - 1e-12 for r in ladder]
        f99 = [r["feasibility_by_set"][sname_]["min_placeable_fraction"] >= 0.99 - 1e-12 for r in ladder]
        ftr = [r["feasibility_by_set"][sname_]["max_mean_tracking_error_bp"] <= TRACK_OK_BP for r in ladder]
        flt = [r["feasibility_by_set"][sname_]["min_lot_le_10pct_fraction"] >= PLACEABLE_MIN_FRAC for r in ladder]
        by_set[sname_] = dict(executable_placeable_ge_95pct=first_stable(caps, f95), executable_placeable_ge_99pct=first_stable(caps, f99),
                              mean_tracking_le_10pct=first_stable(caps, ftr), lot_le_10pct_of_target_on_ge_95pct_days=first_stable(caps, flt))
    thr["smallest_capital_by_pool_set_stable"] = by_set
    for key in ("central_proportional", "central_greedy", "low_proportional", "high_proportional", "model_5usd_ideal"):
        flags = [r["fixed_cost_drag_pct_per_year"][key] < FIXED_DRAG_TARGET_PCT for r in ladder]
        thr[f"fixed_cost_drag_below_1pct_per_year__{key}"] = dict(smallest_capital_stable=first_stable(caps, flags),
                                                                  first_capital_where_it_holds=first_any(caps, flags))
    a95 = thr["executable_all_three_pools__placeable_ge_95pct"]["smallest_capital_stable"]
    f1 = thr["fixed_cost_drag_below_1pct_per_year__central_proportional"]["smallest_capital_stable"]
    thr["both_executable_95pct_and_fixed_drag_below_1pct_central"] = max(a95, f1) if (a95 is not None and f1 is not None) else None
    thr["research_stage_static_estimates_at_current_prices_usd"] = dict(
        btc_one_lot_capital=583, btc_lot_under_10pct_of_target_capital=5830,
        note="Static estimates at BTC ~ $83.8k from the research stage; the ladder above uses the full 2023-2026 price path.")
    thr["grid_note"] = ("Grid = 161 capitals, geometric from $100 to $250,000 (~5 % spacing) plus the anchor capitals; 'stable' means the "
                        "condition holds at that capital and at every larger grid capital. A threshold equal to the grid floor ($100) means the "
                        "condition held at every tested capital, so the true threshold is at or below $100.")
    thr["grid_floor_usd"] = GRID_MIN
    R["capital_ladder_thresholds"] = thr
    R["capital_ladder_grid"] = ladder
    R["capital_ladder_anchors"] = [r for r in ladder if r["capital"] in set(float(a) for a in anchors)]

    # fixed-cost drag / rotation table: $500 vs $250k
    ref250 = anchor["ETH+BTC+SOL"]["generalised_ledger"]
    c250 = make_cost("central", CAP_BASE, pools3)
    r250_real = run_ledger(F, pools3, CAP_BASE, c250, mode="ideal")
    r250_exec = run_ledger(F, pools3, CAP_BASE, c250, mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT)
    dt_rows = OrderedDict()

    def drow(label, res, capital):
        yrs = n_days / 365.0
        return OrderedDict(label=label, capital=capital, n_rotations=res["n_tx"], rotations_per_year=res["n_tx"] / yrs,
                           fixed_cost_usd_total=res["tx_fixed"], fixed_cost_usd_per_year=res["tx_fixed"] / yrs,
                           fixed_cost_drag_pct_per_year=res["tx_fixed"] / yrs / capital * 100.0,
                           proportional_rotation_cost_pct_per_year=res["tx_prop"] / yrs / capital * 100.0,
                           perp_trading_cost_pct_per_year=res["S"]["rebal"] / yrs / capital * 100.0,
                           ann_ret=core_metrics(res["eq"], dates, "x")["ann_ret"],
                           sharpe=core_metrics(res["eq"], dates, "x")["sharpe"])
    rows = [
        drow("$250k, model $5 per rotation (committed backtest)", run_ledger(F, pools3, CAP_BASE, make_cost("central", CAP_BASE, pools3, fixed_const=MODEL_FIXED_USD), mode="ideal"), CAP_BASE),
        drow("$250k, real per-action fixed costs, ideal", r250_real, CAP_BASE),
        drow("$250k, real fixed costs, executable under filters", r250_exec, CAP_BASE),
        drow("$500, model $5 per rotation (ideal)", runs[("ideal_model5", "ETH+BTC+SOL")], CAP),
        drow("$500, real fixed costs, ideal, proportional rotation (n GM actions)", runs[("ideal_real", "ETH+BTC+SOL")], CAP),
        drow("$500, real fixed costs, executable ETH+BTC+SOL", runs[("exec", "ETH+BTC+SOL")], CAP),
        drow(f"$500, real fixed costs, executable {headline_set} (headline)", runs[("exec", headline_set)], CAP),
    ]
    r500_g = run_ledger(F, pools3, CAP, make_cost("central", CAP, pools3), mode="exec", rule="nearest", band=EXEC_BAND, filters=FILT, rot="greedy")
    rows.append(drow("$500, real fixed costs, executable ETH+BTC+SOL, greedy single-pool rotation", r500_g, CAP))
    R["rotation_and_fixed_cost_drag_table"] = OrderedDict(
        rows=rows,
        note=("Fixed drag counts only the per-rotation USD costs (model: $5; real: n GM actions x exec fee+gas plus the Binance/Arbitrum "
              "transfer). Proportional rotation cost (GM fee+impact on the moved amount) and perp taker cost are listed separately."))

    st = lambda k: thr[k]["smallest_capital_stable"]      # noqa: E731
    R["step6_table"] = OrderedDict(
        columns=["metric", "at_$500", "at_$250k"],
        rows=[
            dict(metric="rotations over the window (ideal ledger, model $5)", at_500=rows[3]["n_rotations"], at_250k=rows[0]["n_rotations"]),
            dict(metric="rotations per year (ideal ledger, real fixed costs)", at_500=rows[4]["rotations_per_year"], at_250k=rows[1]["rotations_per_year"]),
            dict(metric="rotations per year (executable, real fixed costs, ETH+BTC+SOL)", at_500=rows[5]["rotations_per_year"], at_250k=rows[2]["rotations_per_year"]),
            dict(metric="fixed-cost drag %/yr, model $5 per rotation", at_500=rows[3]["fixed_cost_drag_pct_per_year"], at_250k=rows[0]["fixed_cost_drag_pct_per_year"]),
            dict(metric="fixed-cost drag %/yr, real per-action costs, proportional rotation (ideal)", at_500=rows[4]["fixed_cost_drag_pct_per_year"], at_250k=rows[1]["fixed_cost_drag_pct_per_year"]),
            dict(metric="fixed-cost drag %/yr, real per-action costs, executable ETH+BTC+SOL", at_500=rows[5]["fixed_cost_drag_pct_per_year"], at_250k=rows[2]["fixed_cost_drag_pct_per_year"]),
            dict(metric="fixed-cost drag %/yr, real per-action costs, executable, greedy single-pool rotation", at_500=rows[7]["fixed_cost_drag_pct_per_year"], at_250k=None),
        ],
        smallest_capital_usd=OrderedDict(
            executable_on_all_three_pools_placeable_ge_95pct_of_days=st("executable_all_three_pools__placeable_ge_95pct"),
            executable_on_all_three_pools_placeable_ge_99pct_of_days=st("executable_all_three_pools__placeable_ge_99pct"),
            executable_on_all_three_pools_placeable_every_day=st("executable_all_three_pools__placeable_all_days"),
            all_three_pools_mean_tracking_error_le_10pct=st("well_sized_hedge_all_three_pools__mean_tracking_le_10pct"),
            all_three_pools_lot_le_10pct_of_target_on_ge_95pct_days=st("fine_grained_hedge_all_three_pools__lot_le_10pct_of_target_on_ge_95pct_days"),
            fixed_costs_below_1pct_per_year_central_proportional=st("fixed_cost_drag_below_1pct_per_year__central_proportional"),
            fixed_costs_below_1pct_per_year_central_greedy=st("fixed_cost_drag_below_1pct_per_year__central_greedy"),
            fixed_costs_below_1pct_per_year_low_cost_case=st("fixed_cost_drag_below_1pct_per_year__low_proportional"),
            fixed_costs_below_1pct_per_year_high_cost_case=st("fixed_cost_drag_below_1pct_per_year__high_proportional"),
            fixed_costs_below_1pct_per_year_model_5usd=st("fixed_cost_drag_below_1pct_per_year__model_5usd_ideal"),
            both_executable_95pct_and_fixed_below_1pct_central=thr["both_executable_95pct_and_fixed_drag_below_1pct_central"]))

    # ---------------------------------------------------------------- cost basis used
    R["cost_basis_used"] = OrderedDict(
        provenance=("Live-verified by the research stage on 2026-09-21 and supplied to this stage as JSON; this compute stage did not re-fetch "
                    "any fee/terms page. The only external call made here is the optional public Binance exchangeInfo cross-check recorded under filters."),
        cost_cases=COST_CASES,
        ee_engine_central_by_set_at_500={s: paper.ee_rate_for(PARAMS, pl, CAP) for s, pl in SETS.items()},
        ee_engine_at_250k_3pool=paper.ee_rate_for(PARAMS, POOLS),
        perp_unit_cost_at_500=unit_cost(CAP, 0.0005), perp_unit_cost_at_250k=unit_cost(CAP_BASE, 0.0005),
        gm_fee_factors_bp=dict(positive_impact=5, negative_impact=7, ee_bounds_in_engine_bp=[1.0, 50.0]),
        gm_all_in_bp=dict(best_usdc_deposit=2.7, worst_long_token_deposit=11.2, backtest_typical=7.6),
        filters=FILTERS_RESEARCH,
        funding="real Binance USD-M funding history, as in the committed ledger (short perp receives when rates are positive; no fee on funding)",
        fixed_cost_per_action_usd=dict(gm_action_low_central_high=[0.30, 0.40, 0.85], binance_withdraw_to_arbitrum_usdt_usdc=[0.10, 0.20],
                                       arbitrum_to_binance=0.03, model_assumption=MODEL_FIXED_USD),
        rotation_rule=("engine rule: rotate when margin balance leaves [0.5x, 2.0x] of the 20 % requirement; 'proportional' scales every pool "
                       "(n GM actions), 'greedy' touches the fewest pools (sensitivity)."),
        not_modelled=["margin liquidation between daily 00:00 UTC ticks (the ledger lets the margin balance go negative for a day; the committed $250k ledger itself dips to -0.014 pre-rotation coverage on 2025-03-03)", "Thai tax", "THB/USD FX moves", "~$13.5 ETH gas-reserve principal kept outside the $500", "Binance account minimums (unverified)",
                      "exchange/venue/smart-contract/regulatory risk", "GM deposit/withdraw latency between the 00:00 UTC snapshot and execution"])
    R["unverified_from_research_stage"] = [
        "Whether Binance's own Terms permit a Thai resident to open and trade USD-M futures on Binance.com (no venue clearly permitted; Thai-licensed venues are spot-only).",
        "Thai SEC announcements and licensed-operator list (sec.or.th returned 403); grace-period claim after 2026-06-28 unsupported.",
        "Bank of Thailand statements and capital-account rules for remitting THB abroad; bank-side fees.",
        "Bitkub USDT withdrawal fee by network, Orbix fees, Satang fees.",
        "Whether GMX deposit/withdraw actually use swapFeeFactorForPositive/NegativeImpact; execution-fee formula assumes 3 oracle prices; only 2 live deposit-creation samples.",
        "Whether Binance MIN_NOTIONAL is waived for reduce-only orders (not relied on); live fee-rate table taken from a support article dated 2026-05-01.",
        "Thai tax treatment of offshore perpetual-futures P&L and GMX LP fee income (not tax advice).",
        "Slippage on Binance for $72-$215 orders is inferred from top-of-book depth, not a measured fill.",
        "Whether a $500 account meets Binance's actual futures requirements."]

    # ---------------------------------------------------------------- headline block
    hv_ideal = variants[f"ideal_real__{slug('ETH+BTC+SOL')}"]
    hv_exec3 = variants[f"exec__{slug('ETH+BTC+SOL')}"]
    hv_m5 = variants[f"ideal_model5__{slug('ETH+BTC+SOL')}"]
    hv_unh = variants[f"unhedged__{slug('ETH+BTC+SOL')}"]
    R["headline"] = OrderedDict(
        headline_executable_set=headline_set,
        anchor_all_checks_passed=True,
        end_equity_from_500=OrderedDict(
            ideal_model5_3pool=hv_m5["equity_end"], ideal_real_3pool=hv_ideal["equity_end"],
            exec_3pool=hv_exec3["equity_end"], exec_headline=hv["equity_end"], unhedged_3pool=hv_unh["equity_end"]),
        ann_ret=OrderedDict(ideal_model5_3pool=hv_m5["metrics"]["ann_ret"], ideal_real_3pool=hv_ideal["metrics"]["ann_ret"],
                            exec_3pool=hv_exec3["metrics"]["ann_ret"], exec_headline=hv["metrics"]["ann_ret"],
                            unhedged_3pool=hv_unh["metrics"]["ann_ret"]),
        sharpe=OrderedDict(ideal_model5_3pool=hv_m5["metrics"]["sharpe"], ideal_real_3pool=hv_ideal["metrics"]["sharpe"],
                           exec_3pool=hv_exec3["metrics"]["sharpe"], exec_headline=hv["metrics"]["sharpe"],
                           unhedged_3pool=hv_unh["metrics"]["sharpe"]),
        max_dd_pct=OrderedDict(exec_3pool=hv_exec3["metrics"]["max_dd"] * 100, exec_headline=hv["metrics"]["max_dd"] * 100,
                               unhedged_3pool=hv_unh["metrics"]["max_dd"] * 100),
        rotations=OrderedDict(committed_250k=57, ideal_real_3pool=hv_ideal["n_rotations"], exec_3pool=hv_exec3["n_rotations"],
                              exec_headline=hv["n_rotations"]),
        fixed_cost_drag_pct_per_year=OrderedDict(
            at_250k_model5=rows[0]["fixed_cost_drag_pct_per_year"], at_500_model5=rows[3]["fixed_cost_drag_pct_per_year"],
            at_500_real_ideal=rows[4]["fixed_cost_drag_pct_per_year"], at_500_real_exec_3pool=rows[5]["fixed_cost_drag_pct_per_year"],
            at_500_real_exec_headline=rows[6]["fixed_cost_drag_pct_per_year"], at_500_real_exec_3pool_greedy=rows[7]["fixed_cost_drag_pct_per_year"]),
        per_year_exec_headline={y: dict(return_pct=d["return_pct"], pnl_usd=d["pnl_usd"], sharpe=d["sharpe"], n_rotations=d["n_rotations"])
                                for y, d in hv["per_year"].items()},
        per_year_exec_3pool={y: dict(return_pct=d["return_pct"], pnl_usd=d["pnl_usd"], sharpe=d["sharpe"], n_rotations=d["n_rotations"])
                             for y, d in hv_exec3["per_year"].items()},
        btc_placeable_fraction_at_500_3pool=step2["ETH+BTC+SOL"]["per_pool"]["BTC"]["nearest_lot_rule"]["placeable_fraction"],
        fan_headline_365d=OrderedDict((k, hf[k]) for k in ("equity_final_percentiles", "p_final_below_start",
                                                            "p_equity_ever_at_or_below_250", "p_max_drawdown_above_30pct")),
        thresholds=OrderedDict((k, v) for k, v in thr.items() if k.startswith(("executable_all", "well_sized", "fine_grained", "fixed_cost_drag_below_1pct__central", "both", "smallest_capital_by_pool_set"))),
        margin_coverage_pre_rotation=OrderedDict(
            committed_250k_3pool_min=anchor["ETH+BTC+SOL"]["imported_engine"]["min_margin_coverage_PRE_rotation"],
            committed_250k_ethbtc_min=anchor["ETH+BTC"]["imported_engine"]["min_margin_coverage_PRE_rotation"],
            at_500_exec_3pool_min=hv_exec3["min_margin_coverage_pre_rotation"], at_500_exec_headline_min=hv["min_margin_coverage_pre_rotation"],
            note="value < 0 = margin balance exhausted between daily top-ups (liquidation risk, not modelled); the 250k ledger itself dips below 0 on 2025-03-03"))

    # ---------------------------------------------------------------- write outputs
    R["status"] = "OK"
    R["runtime_s"] = time.time() - _T0
    jpath = os.path.join(OUT, "crypto_500_results.json")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(clean(R), f, indent=1)
    cpath = os.path.join(OUT, "crypto_500_equity.csv")
    names = list(eq_csv.keys())
    with open(cpath, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date"] + names)
        for t in range(F["T"]):
            w.writerow([dates[t]] + [f"{eq_csv[nm][t]:.4f}" for nm in names])
    # day-by-day GM leg / required hedge / held hedge for the 3-pool set
    hpath = os.path.join(OUT, "crypto_500_hedge_daily.csv")
    di = diag_runs["ETH+BTC+SOL"]
    rid = runs[("ideal_real", "ETH+BTC+SOL")]
    with open(hpath, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        cols = ["date"]
        for p in pools3:
            cols += [f"{p}_perp_price", f"{p}_gm_leg_usd_ideal", f"{p}_required_hedge_usd_ideal", f"{p}_min_exec_position_usd",
                     f"{p}_placeable", f"{p}_held_hedge_usd_harness_floor", f"{p}_held_hedge_usd_nearest"]
        w.writerow(cols)
        for t in range(F["T"]):
            row = [dates[t]]
            for i, p in enumerate(pools3):
                row += [f"{rid['diag']['REF'][t][i]:.4f}", f"{rid['diag']['V'][t][i]:.4f}", f"{rid['diag']['N'][t][i]:.4f}",
                        f"{di['near']['diag']['QMIN_USD'][t][i]:.4f}", int(di['near']['diag']['PL'][t][i]),
                        f"{di['floor']['diag']['H'][t][i]:.4f}", f"{di['near']['diag']['H'][t][i]:.4f}"]
            w.writerow(row)
    log(f"wrote {jpath}")
    log(f"wrote {cpath}  ({len(names)} variants)")
    log(f"wrote {hpath}")
    log("DONE")


if __name__ == "__main__":
    main()
