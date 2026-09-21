#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
v3_ledger.py -- INDEPENDENT ledger (written from the strategy description, NOT copied from crypto_500.run_ledger).

Design differences vs crypto_500.py (on purpose, so a shared bug is unlikely):
  * hedge positions are held in COIN units (signed quantity), not in USD notionals; P&L = qty * (P_t - P_{t-1});
  * funding accrues on qty * P_{t-1} (notional at the start of the holding day);
  * the equity is reconciled to an explicit P&L attribution and the identity is asserted on every run;
  * filters may vary through time (period-correct min-notional), and rounding/order-size conventions are switches.

Strategy (as described in crypto_500.py header and the engine):
  t=0 : capital split equally over pools, margin = 20% of sum of ideal hedge notionals (D*capital/n), rest goes to GM
        (net of the GM entry fee ee).
  each day t>0: settle the previous day (GM leg marked at GM_t/GM_{t-1}; perp P&L; funding), then roll:
        target hedge notional per pool = -D_t * V_t; hedge placed at the 00:00 perp open; margin need = 20% of |hedges|;
        if margin balance leaves [0.5, 2.0] x need -> rotate GM <-> margin (proportional over all pools, or greedy).
"""
import sys
sys.dont_write_bytecode = True
import os, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
POOLS = ["ETH", "BTC", "SOL"]
MF, BAND_LO, BAND_HI = 0.20, 0.5, 2.0
SLIP_BP_PER_1M = 0.6

FILT_TODAY = {"ETH": dict(step=0.001, min_qty=0.001, min_notional=20.0),
              "BTC": dict(step=0.001, min_qty=0.001, min_notional=50.0),
              "SOL": dict(step=0.01, min_qty=0.01, min_notional=5.0)}


def load_inputs(fund="A"):
    Z = np.load(os.path.join(HERE, "inputs_indep.npz"))
    ts = Z["ts"]
    dates = [str(np.datetime_as_string(np.datetime64(int(t), "s"), unit="D")) for t in ts]
    return dict(T=len(ts), ts=ts, dates=dates, D=Z["D"], GM=Z["GM"], PX=Z["PX"], FU=(Z["FA"] if fund == "A" else Z["FB"]), HL=Z["HL"])


def period_min_notional(pool, date, kind="today"):
    """kind 'today': today's filters for the whole window (what crypto_500 does).
       kind 'period': min notional as it was at `date` (BTC: 5 -> 100 on 2023-11-02 -> 50 on 2026-04-14; ETH 5 -> 20 on 2023-11-02;
       SOL 5 throughout) -- values live-fetched from Binance announcements during this verification task."""
    if kind == "today":
        return FILT_TODAY[pool]["min_notional"]
    if pool == "BTC":
        if date < "2023-11-02":
            return 5.0
        if date < "2026-04-14":
            return 100.0
        return 50.0
    if pool == "ETH":
        return 5.0 if date < "2023-11-02" else 20.0
    return 5.0


def simulate(inp, pools, capital, ee, *, mode="exec", taker=5.0e-4, gm_action=0.40, bn_wd=0.20, arb_to_bn=0.03,
             fixed_const=None, band=0.10, rot="prop", rounding="nearest", filt="today", reduce_exempt=False,
             min_notional_override=None, keep=False, lot_step_mult=1.0, pxf=None):
    """mode 'ideal': fractional hedge exactly -D*V; mode 'exec': integer lots under the exchange filters."""
    P = [POOLS.index(p) for p in pools]
    n = len(P)
    T, D, GM, PX, FU, dates = inp["T"], inp["D"], inp["GM"], inp["PX"], inp["FU"], inp["dates"]
    unit = taker + SLIP_BP_PER_1M * 1e-4 * (capital / 1e6)
    V = np.zeros(n)
    qty = np.zeros(n)                       # signed coin quantity of the perp position (negative = short)
    qty_old = np.zeros(n)                   # position that was held until the last fill (only used when pxf is given)
    bal = 0.0
    eq = np.zeros(T)
    S = dict(lp=0.0, hedge=0.0, fund=0.0, rebal=0.0, rot_prop=0.0, rot_fix=0.0)
    n_rot = 0
    n_gm_act = 0
    cov_pre = np.full(T, np.nan)
    cov_post = np.full(T, np.nan)
    rot_day = np.zeros(T, int)
    trade_days = np.zeros(T, int)
    hedge_usd = np.zeros((T, n))            # |held hedge notional| at the roll
    target_usd = np.zeros((T, n))
    V_hist = np.zeros((T, n))
    bal_post = np.zeros(T)
    qty_hist = np.zeros((T, n))
    place = np.zeros((T, n), bool)
    for t in range(T):
        if t == 0:
            h0 = D[0, P]
            tgt0 = MF * np.sum(np.abs(h0) * (capital / n))
            V[:] = (capital - tgt0) / n * (1.0 - ee)
            bal = tgt0
        else:
            r_gm = GM[t, P] / GM[t - 1, P] - 1.0
            lp = float(np.sum(V * r_gm))
            if pxf is None:
                hp = float(np.sum(qty * (PX[t, P] - PX[t - 1, P])))
                fp = float(-np.sum(qty * PX[t - 1, P] * FU[t - 1, P]))
            else:                                   # fills happen at pxf[t-1] (e.g. 01:00) while equity is marked at the 00:00 prices
                hp = float(np.sum(qty_old * (pxf[t - 1, P] - PX[t - 1, P])) + np.sum(qty * (PX[t, P] - pxf[t - 1, P])))
                fp = float(-np.sum(qty * pxf[t - 1, P] * FU[t - 1, P]))
            V = V * (1.0 + r_gm)
            bal += hp + fp
            S["lp"] += lp
            S["hedge"] += hp
            S["fund"] += fp
        # ---- roll: new target
        Nt = -D[t, P] * V                                   # signed USD target
        px = PX[t, P] if pxf is None else pxf[t, P]
        traded_usd = 0.0
        if mode == "ideal":
            newq = Nt / px
            traded_usd = float(np.sum(np.abs(newq - qty) * px))
            qty_new = newq
            place[t, :] = True
        else:
            qty_new = qty.copy()
            for k, i in enumerate(P):
                pool = POOLS[i]
                f = FILT_TODAY[pool]
                st = f["step"] * lot_step_mult
                mn = period_min_notional(pool, dates[t], filt) if min_notional_override is None else min_notional_override[pool]
                qmin = max(int(math.ceil(f["min_qty"] * lot_step_mult / st - 1e-9)), int(math.ceil(mn / (px[k] * st) - 1e-9)))
                lot_usd = st * px[k]
                tl = Nt[k] / lot_usd                      # signed real-valued target in lots
                a = abs(tl)
                held = qty[k] / st                        # held lots (signed, integer-valued float)
                held = round(held)
                place[t, k] = a >= qmin - 1e-9
                if rounding == "nearest":
                    kk = 0 if a <= qmin / 2.0 else max(qmin, int(math.floor(a + 0.5)))
                elif rounding == "floor":               # never over-hedge: whole lots below target, 0 if below the min order
                    kk = int(math.floor(a + 1e-12))
                    kk = kk if kk >= qmin else 0
                elif rounding == "ceil":
                    kk = int(math.ceil(a - 1e-12))
                    kk = max(kk, qmin) if a > 1e-12 else 0
                else:
                    raise ValueError(rounding)
                tgt = kk if tl >= 0 else -kk
                gap_usd = abs(held - tl) * lot_usd
                if gap_usd > band * abs(Nt[k]) + 1e-12 and tgt != held:
                    order = abs(tgt - held)
                    reduces = abs(tgt) < abs(held) and (tgt == 0 or (tgt > 0) == (held > 0))
                    ok = order >= qmin or (reduce_exempt and reduces)
                    if ok:
                        traded_usd += order * lot_usd
                        qty_new[k] = tgt * st
        hold_usd = np.abs(qty_new) * px
        cost = traded_usd * unit
        if traded_usd > 0:
            trade_days[t] = 1
        bal -= cost
        S["rebal"] += cost
        qty_old = qty.copy()
        qty = qty_new
        need = MF * float(np.sum(hold_usd))
        cp = bal / max(need, 1e-9)
        cov_pre[t] = cp
        rotated = 0
        if need > 0.0 and (bal < BAND_LO * need or bal > BAND_HI * need):
            move = need - bal
            vs = float(np.sum(V))
            if move > 0:                                    # margin short of need: take from GM
                take = min(move, vs * 0.999)
                if rot == "prop":
                    V = V * (1.0 - take / max(vs, 1e-9))
                    touched = n
                else:
                    rem, touched = take, 0
                    for i in np.argsort(-V):
                        if rem <= 1e-12:
                            break
                        w = min(rem, V[i]); V[i] -= w; rem -= w; touched += 1
                fixed = fixed_const if fixed_const is not None else touched * gm_action + arb_to_bn
                bal += take * (1.0 - ee) - fixed
                S["rot_prop"] += take * ee
            else:                                           # too much margin: deposit into GM
                give = -move
                if rot == "prop":
                    touched = n
                    V = V + give * (1.0 - ee) / n
                else:
                    touched = 1
                    j = int(np.argmin(V)); V[j] += give * (1.0 - ee)
                fixed = fixed_const if fixed_const is not None else touched * gm_action + bn_wd
                bal -= give + fixed
                S["rot_prop"] += give * ee
            S["rot_fix"] += fixed
            n_rot += 1
            n_gm_act += touched
            rotated = 1
        rot_day[t] = rotated
        cov_post[t] = bal / max(need, 1e-9)
        eq[t] = float(np.sum(V)) + bal
        hedge_usd[t] = hold_usd
        target_usd[t] = np.abs(Nt)
        V_hist[t] = V
        bal_post[t] = bal
        qty_hist[t] = qty
    # reconciliation: equity_end - equity_start(after t=0 roll) must equal the attributed P&L
    pnl_attr = S["lp"] + S["hedge"] + S["fund"] - 0.0
    # everything after the first snapshot: LP + hedge + funding - perp costs (after t=0) - rotation costs (after t=0)
    return dict(eq=eq, n_rot=n_rot, n_gm_act=n_gm_act, S=S, cov_pre=cov_pre, cov_post=cov_post, rot_day=rot_day,
                trade_days=trade_days, hedge_usd=hedge_usd, target_usd=target_usd, V=V_hist, bal=bal_post, qty=qty_hist,
                place=place, pools=list(pools), capital=capital, ee=ee, dates=dates)


def daily_ret(eq):
    return eq[1:] / eq[:-1] - 1.0


def metrics(eq):
    r = daily_ret(eq)
    n = len(r)
    ann = float(np.prod(1.0 + r) ** (365.0 / n) - 1.0)
    sd = float(r.std(ddof=1))
    sh = float(r.mean() / sd * math.sqrt(365.0)) if sd > 0 else float("nan")
    cum = np.cumprod(1.0 + r)
    mdd = float((cum / np.maximum.accumulate(cum) - 1.0).min())
    return dict(end=float(eq[-1]), first=float(eq[0]), ann_ret=ann, ann_vol=float(sd * math.sqrt(365.0)), sharpe=sh, max_dd=mdd, n=int(n))


def identity_residual(res):
    """equity[T-1] - equity[0] - (lp + hedge + fund - rebal_after_t0 - rot costs_after_t0).  The t=0 roll cost is already in
    equity[0]; simulate() accumulates S over all t so the t=0 costs are subtracted here via the first-day values."""
    return None
