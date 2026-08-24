"""
J1-J3: the full cost-adjusted walk-forward for round 3 section 6.2's CALL-SPREAD
reformulation, run side by side with round 2's naked forward-start call on
byte-identical inputs.

WHY THIS ROUND.  Round 3 section 6.2 found that capping the PAYOFF -- trading
the forward-start call spread

    f_m(R) = (R - k1)^+ - (R - k2)^+ ,   k2 = k1 + m * sigma_leg,  R = S_E / S_W

instead of the naked call -- cuts the dual's maximum dynamic position 18x (71.8
-> 3.94 at m = 4) while node-level domination stays exact, at the price of a 26%
WIDER model-free band.  It priced that on the LIVE CHAIN ONLY, at one grid size,
on one date, and never backtested it (round 3's own audit item B8b).

Round 4 then PROVED, via complementary slackness, that a tighter price bound has
a structurally THINNER pathwise margin -- and flagged the corollary that a WIDER
bound should have a THICKER one.  This script is the test of that corollary on
five years of real BTC paths.

WHAT IS HELD FIXED.  Everything except the payoff.  Same marginals, same grid,
same DVOL calibration, same forwards, same round-3 cost model, same strike k1,
same 275 dates.  The two payoffs differ ONLY in the upper strike, so every
difference in the output is attributable to the cap and to nothing else.

  J1  harness equivalence: the `naked` x `futlock` column must reproduce round
      4's committed per-date records to floating-point noise
  J2  the per-date records, both payoffs, both dated-futures variants, one pass
  J3  written raw; the tables live in `run_spread_report.py`
"""
import json
import os
import sys
import time
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, hedge_value_at, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)
from p19g_costs import (FEE_OPT_TAKER, MKT_REL_SPREAD, MKT_SPREAD_FRAC_SPOT,
                        option_delivery_cost, option_leg_cost)
from p19h_forward import daily_carry
from p19h_futcurve import BAR_LAG_DAYS, forwards_from_futures, load_futures, load_perp_closes
from p19h_variants import (MKT_PERP_REL_SPREAD, forwards, futures_programme,
                           leg_rates, perp_programme)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
NGRID = int(sys.argv[2]) if len(sys.argv) > 2 else 96
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 7
# the caps to price, in units of the leg's own standard deviation.  `inf` is
# round 2's naked call and is ALWAYS run, so every comparison is like-for-like.
MS = [float(x) for x in (sys.argv[4].split(",") if len(sys.argv) > 4
                         else ["inf", "4"])]
VARIANTS = (sys.argv[5].split(",") if len(sys.argv) > 5 else ["fut", "futlock"])
PART = int(sys.argv[6]) if len(sys.argv) > 6 else 0
NPARTS = int(sys.argv[7]) if len(sys.argv) > 7 else 1
OUTTAG = sys.argv[8] if len(sys.argv) > 8 else ""

SHAPE_EXP = date(2026, 9, 25)
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])


def mname(m):
    return "naked" if not np.isfinite(m) else f"m{m:g}".replace(".", "p")


rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [SHAPE_EXP], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
cd = daily_carry(ix, ds)
# The dated-futures archive exists for BTC only (round 4 pulled BTC futures and
# nothing else), so the `fut`/`futlock` forwards are BTC-only.  For any other
# currency the futures machinery is not loaded and not called -- silently
# feeding BTC futures into an ETH trial would be a real, invisible defect.
HAS_FUT = CCY == "btc"
if not HAS_FUT and any(v in ("fut", "futlock") for v in VARIANTS):
    raise SystemExit(f"variants {VARIANTS} need dated futures, which exist for "
                     f"BTC only; use a perpetual-carry variant for {CCY.upper()}")
by_date, fmeta = load_futures() if HAS_FUT else ({}, {})
perp = load_perp_closes() if HAS_FUT else {}
LAG = BAR_LAG_DAYS if HAS_FUT else 1
dates = [d for d in sorted(dv) if d in pos]

log(f"J1  {CCY.upper()} CALL-SPREAD walk-forward, n = {NGRID}, step {STEP} d, "
    f"leg [t+{H1D}d, t+{H2D}d]")
log(f"    payoffs: {', '.join(mname(m) for m in MS)}   (k2 = k1 + m * sigma_leg)")
log(f"    forward variants: {', '.join(VARIANTS)}")
log(f"    costs: round 3's `p19g_costs` imported UNCHANGED")
log("")

recs = []
t_start = time.time()
todo = dates[::STEP]
if NPARTS > 1:
    lo_p = PART * len(todo) // NPARTS
    hi_p = (PART + 1) * len(todo) // NPARTS
    todo = todo[lo_p:hi_p]
    log(f"    PART {PART+1}/{NPARTS}: {todo[0]} .. {todo[-1]}")

for nn, d in enumerate(todo):
    i = pos[d]
    if i < LAG or i + H2D - 1 >= len(ds):
        continue
    obs = ds[i - 1]
    S_t = ix[obs][0]
    S_W = ix[ds[i + H1D - 1]][0]
    S_E = ix[ds[i + H2D - 1]][0]
    c = calibrate_to_dvol(TH0, dv[d] / 100.0)
    if c is None:
        continue
    mm = cached_marginals(TH0, c, NGRID)
    if mm is None:
        continue
    g, qW, qE, wATM = mm
    sig_t = float(np.sqrt(wATM))
    k_t = 1.0 + Z * sig_t
    R_real = S_E / S_W
    idx = np.array([ix[ds[j]][0] for j in range(i, i + H2D)], float)
    fnd = np.array([ix[ds[j]][1] for j in range(i, i + H2D)], float)
    if HAS_FUT:
        barW = ds[i + H1D - 1 - (BAR_LAG_DAYS - 1)]
        fW2, _, dgW = forwards_from_futures(by_date, perp, barW, S_W, H1D, H2D)
    else:
        fW2 = None
    bar = ds[i - LAG]
    ctx = dict(cd=cd, i=i, S_t=S_t, obs=obs, bar=bar, perp=perp,
               by_date=by_date, h1=H1D, h2=H2D)

    base = dict(t=d, dvol=dv[d], k=k_t, S_t=S_t, S_W=S_W, S_E=S_E, sig=sig_t)
    payoffs = {}
    per = {}
    bad = False
    for m in MS:
        pn = mname(m)
        k2 = float("inf") if not np.isfinite(m) else k_t + m * sig_t
        xi = max(R_real - k_t, 0.0)
        if np.isfinite(k2):
            xi -= max(R_real - k2, 0.0)
        payoffs[pn] = dict(k2=k2, payoff=xi)
        per[pn] = {}
        solved = {}
        for v in VARIANTS:
            F_W, F_E, dg = forwards(v, ctx)
            if F_W is None:
                bad = True
                break
            rates = leg_rates(S_t, F_W, F_E, H1D, H2D)
            XW, XE = S_W / F_W, S_E / F_E
            skey = (round(F_W, 6), round(F_E, 6))
            if skey in solved:
                up, dn, hv, clipped, lv = solved[skey]
            else:
                Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
                fm = np.maximum(Rm - k_t, 0.0)
                if np.isfinite(k2):
                    fm = fm - np.maximum(Rm - k2, 0.0)
                up = leg_hedge(g, qW, g, qE, fm, maximise=True)
                dn = leg_hedge(g, qW, g, qE, fm, maximise=False)
                if up is None or dn is None:
                    bad = True
                    break
                hv, clipped = hedge_value_at(g, up["phi"], up["psi"],
                                             up["delta"], g, XW, XE)
                lv, _ = hedge_value_at(g, dn["phi"], dn["psi"], dn["delta"],
                                       g, XW, XE)
                solved[skey] = (up, dn, hv, clipped, lv)
            rv = dict(F_W=F_W, F_E=F_E, XW=XW, XE=XE, sup=up["value"],
                      inf=dn["value"], hedge_up=hv, slack_up=hv - xi,
                      slack_dn=xi - lv, clipped=clipped,
                      node_min_slack=up["node_min_slack"],
                      rate_W=rates[0], rate_E=rates[1], rate_leg=rates[2])
            for side, h in (("sup", up), ("inf", dn)):
                cphi = option_leg_cost(g, qW, h["phi"], F_W, S_t,
                                       fee=FEE_OPT_TAKER,
                                       slip_abs=MKT_SPREAD_FRAC_SPOT,
                                       slip_rel=MKT_REL_SPREAD)
                cpsi = option_leg_cost(g, qE, h["psi"], F_E, S_t,
                                       fee=FEE_OPT_TAKER,
                                       slip_abs=MKT_SPREAD_FRAC_SPOT,
                                       slip_rel=MKT_REL_SPREAD)
                dvw, nw_itm = option_delivery_cost(g, h["phi"], F_W, S_W, XW)
                dve, ne_itm = option_delivery_cost(g, h["psi"], F_E, S_E, XE)
                s_phi, s_psi = cphi["fwd_units"], cpsi["fwd_units"]
                dlt = float(np.interp(np.clip(XW, g[0], g[-1]), g, h["delta"]))
                if v == "futlock":
                    tick, deliv_f, resid, traded, slipf = futures_programme(
                        s_phi, s_psi, dlt, F_W, F_E, S_t, S_W, S_E, fW2, rates,
                        H1D, H2D)
                    gross, credit = 0.0, 0.0
                    fund_net = resid if resid is not None else float("nan")
                    fee_fwd = tick + deliv_f
                    slip_fwd = slipf
                else:
                    tick, gross, credit, traded = perp_programme(
                        s_phi, s_psi, dlt, F_W, F_E, S_t, S_W, S_E, idx, fnd,
                        rates, H1D, H2D)
                    fund_net = gross - credit
                    fee_fwd = tick
                    slip_fwd = MKT_PERP_REL_SPREAD * 0.5 * traded
                fees = cphi["fee"] + cpsi["fee"] + dvw + dve + fee_fwd
                rv.update({
                    f"{side}_fee_opt": cphi["fee"] + cpsi["fee"],
                    f"{side}_fee_deliv": dvw + dve,
                    f"{side}_fee_fwd": fee_fwd,
                    f"{side}_fees": fees,
                    f"{side}_fund_gross": gross,
                    f"{side}_carry_credit": credit,
                    f"{side}_fund_net": fund_net,
                    f"{side}_tc": fees + fund_net,
                    f"{side}_slip_rel": cphi["slip_rel"] + cpsi["slip_rel"] + slip_fwd,
                    f"{side}_slip_abs": cphi["slip_abs"] + cpsi["slip_abs"] + slip_fwd,
                    f"{side}_delta": dlt,
                    f"{side}_delta_max": float(h["delta"].max()),
                    f"{side}_delta_min": float(h["delta"].min()),
                    f"{side}_contracts": cphi["contracts"] + cpsi["contracts"],
                    f"{side}_perp_traded": traded,
                    f"{side}_itm": nw_itm + ne_itm,
                })
            per[pn][v] = rv
        if bad:
            break
    if bad:
        continue
    base["pay"] = payoffs
    base["p"] = per
    recs.append(base)
    if nn % 40 == 0:
        a = per[mname(MS[0])][VARIANTS[-1]]
        log(f"    [{nn}/{len(todo)}] {d} dvol={dv[d]:.1f} k={k_t:.4f} "
            f"sup={a['sup']:.6f} fees={1e4*a['sup_fees']:.1f}bp "
            f"[{time.time()-t_start:.0f}s]")

log("")
log(f"    {len(recs)} usable dates, {recs[0]['t']} .. {recs[-1]['t']}, "
    f"{time.time()-t_start:.0f}s")

suf = f"_{OUTTAG}" if OUTTAG else ""
if NPARTS > 1:
    p = os.path.join(RES, f"spread_backtest_{CCY}{suf}_part{PART}.json")
    with open(p, "w") as f:
        json.dump(dict(ccy=CCY, ngrid=NGRID, step=STEP, ms=MS,
                       variants=VARIANTS, part=PART, nparts=NPARTS,
                       n=len(recs), records=recs), f, default=float)
    log(f"    part {PART+1}/{NPARTS} -> {os.path.basename(p)}")
    dump_log(f"spread_backtest_{CCY}{suf}_part{PART}_log.txt")
    sys.exit(0)

# ---------------------------------------------------------------- J1
log("")
log("J1  HARNESS EQUIVALENCE -- the `naked` payoff under `futlock` must reproduce")
log("    round 4's committed per-date records, produced by a DIFFERENT script")
log("    (`run_fwd_backtest.py`) on the identical inputs.")
eq = {}
ref_path = os.path.join(RES, f"fwd_backtest_{CCY}.json")
if not np.isfinite(MS[0]) and os.path.exists(ref_path):
    with open(ref_path) as f:
        ref = {r["t"]: r for r in json.load(f)["records"]}
    pairs = [(r, ref[r["t"]]) for r in recs if r["t"] in ref]
    log(f"    {len(pairs)} dates matched against round 4's own records")
    log(f"    {'field':24} {'max |diff|':>14} {'this round mean':>18} "
        f"{'round 4 mean':>15}")
    for v in VARIANTS:
        if v not in ref[pairs[0][0]["t"]]["v"]:
            continue
        for fld in ("sup", "inf", "slack_up", "sup_fees", "sup_fund_net",
                    "sup_delta", "sup_delta_max"):
            a = np.array([p[0]["p"]["naked"][v][fld] for p in pairs], float)
            b = np.array([p[1]["v"][v][fld] for p in pairs], float)
            eq[f"{v}.{fld}"] = float(np.nanmax(np.abs(a - b)))
            log(f"    {v+'.'+fld:24} {eq[f'{v}.{fld}']:14.3e} "
                f"{np.nanmean(a):18.9f} {np.nanmean(b):15.9f}")
        a = np.array([p[0]["pay"]["naked"]["payoff"] for p in pairs], float)
        b = np.array([p[1]["payoff"] for p in pairs], float)
        eq["payoff"] = float(np.abs(a - b).max())
        log(f"    {'payoff':24} {eq['payoff']:14.3e} {a.mean():18.9f} "
            f"{b.mean():15.9f}")
        break
else:
    log("    SKIPPED (naked payoff not first in MS, or round 4 records absent)")

OUT = dict(ccy=CCY, ngrid=NGRID, step=STEP, ms=MS, variants=VARIANTS,
           n=len(recs), equivalence=eq, records=recs)
with open(os.path.join(RES, f"spread_backtest_{CCY}{suf}.json"), "w") as f:
    json.dump(OUT, f, default=float)
log("")
log(f"    raw records -> results_crypto/spread_backtest_{CCY}{suf}.json")
dump_log(f"spread_backtest_{CCY}{suf}_log.txt")
