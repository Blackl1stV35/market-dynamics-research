"""
S8: the WALK-FORWARD HEDGE BACKTEST (task item 5).

For each historical date t (weekly, 2021-03-24 .. 2026-06, so that both the
30-day and the 60-day outcomes are realised):

  H0  build the two approximate risk-neutral marginals (30d and 60d) whose
      LEVEL is the REAL DVOL_t and whose SHAPE is frozen from the real
      2026-08-23 BTC smile (p19e_hedge, module docstring);
  H1  solve the leg LP, extract the semi-static SUPERHEDGE from the dual, and
      verify pathwise domination at every grid node;
  H2  evaluate that hedge on the REALISED path (S_{t+30}, S_{t+60}) and check
      that it dominates the REALISED payoff -- a genuine historical test, since
      the payoff and the path are real;
  H3  the measure-free consequence: because the superhedge dominates PATHWISE,
      E^P[payoff] <= cost for ANY P.  So the historical AVERAGE realised payoff
      must lie inside the average model-free band.  This is the one prediction
      of the theory that the P/Q wedge cannot excuse -- test it.
  H4  the price of robustness: how much slack does the superhedge leave on real
      paths, against a naive Black-Scholes price for the same leg?
  H5  sensitivity of everything to the frozen-shape approximation.
"""
import json
import os
from datetime import date, datetime, timedelta, timezone

import numpy as np

from p19b_svi import durrleman_g
from p19e_backtest import load_dvol, load_index, nw_se
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import (calibrate_to_dvol, hedge_value_at, leg_hedge,
                        log_moment, logcontract_vol, marginals_for, scale_theta)
from p19e_slices import build_slice, fit_slice

CCY = "btc"
NGRID = 96
CAP = 0.1417            # the vol-matched cap of the main product (run_crypto_bound)
H1D, H2D = 30, 60
STEP = 7                # weekly walk-forward

# ---- the REAL smile shape, from the real 2026-08-23 33-day BTC slice ---------
rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
sl0 = fit_slice(build_slice(rows, date(2026, 9, 25), S0, asof.date()))
TH0 = tuple(sl0["svi"]["theta"])
log(f"H0  shape source: real {sl0['expiry']} BTC slice, dte {sl0['dte']}, "
    f"SVI theta = {[round(t,6) for t in TH0]}")
log(f"    its own log-contract vol = {100*logcontract_vol(TH0):.2f}%   "
    f"(ATM iv {100*sl0['svi']['atm_iv']:.2f}%)")
# term-structure check on the real chain
sl1 = fit_slice(build_slice(rows, date(2026, 10, 30), S0, asof.date()))
log(f"    flat-forward-vol check on the REAL chain: 33d ATM {100*sl0['svi']['atm_iv']:.2f}% "
    f"vs 68d ATM {100*sl1['svi']['atm_iv']:.2f}%  -> {100*(sl1['svi']['atm_iv']-sl0['svi']['atm_iv']):+.2f} vol pts")

dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos]

OUT = {}


_MCACHE = {}


def cached_marginals(shape_theta, c):
    """Grid + marginals depend only on (shape, c); cache on c rounded to 1e-4.

    The rounding is a pure speed device: c enters only through the scaled slices,
    and d(log-contract vol)/dc is ~0.25 vol points per 1e-2 of c near c = 1, so a
    1e-4 bucket is worth < 0.003 vol points of calibration error -- four orders of
    magnitude inside the DVOL variation being tracked.
    """
    key = (shape_theta, round(c, 4))
    v = _MCACHE.get(key)
    if v is None:
        thW = scale_theta(shape_theta, c)
        thE = scale_theta(shape_theta, 2.0 * c)
        kk = np.linspace(-4, 4, 801)
        if durrleman_g(kk, thW).min() < 0 or durrleman_g(kk, thE).min() < 0:
            v = None
        else:
            g, (qW, qE) = marginals_for([thW, thE], NGRID)
            v = (g, qW, qE)
        _MCACHE[key] = v
    return v


def run(shape_theta, tag, verbose=True):
    recs = []
    todo = dates[::STEP]
    for nn, d in enumerate(todo):
        i = pos[d]
        if i == 0 or i + H2D - 1 >= len(ds):
            continue
        S_t = ix[ds[i - 1]][0]
        S_W = ix[ds[i + H1D - 1]][0]
        S_E = ix[ds[i + H2D - 1]][0]
        nh = max(ix[ds[i]][2], 1)
        carry_d = ix[ds[i]][1] / nh * 24.0            # per-day carry, observable at t
        F_W = S_t * np.exp(carry_d * H1D)
        F_E = S_t * np.exp(carry_d * H2D)
        V = dv[d] / 100.0
        c = calibrate_to_dvol(shape_theta, V)
        if c is None:
            continue
        mm = cached_marginals(shape_theta, c)
        if mm is None:
            continue
        g, qW, qE = mm
        if verbose and nn % 25 == 0:
            print(f"    [{tag}] {nn}/{len(todo)} {d} dvol={dv[d]:.1f} c={c:.3f}",
                  flush=True)
        R = (g[None, :] * F_E) / (g[:, None] * F_W) - 1.0
        f = np.minimum(CAP, np.maximum(-CAP, R))
        up = leg_hedge(g, qW, g, qE, f, maximise=True)
        dn = leg_hedge(g, qW, g, qE, f, maximise=False)
        if up is None or dn is None:
            continue
        XW, XE = S_W / F_W, S_E / F_E
        hv, clipped = hedge_value_at(g, up["phi"], up["psi"], up["delta"], g, XW, XE)
        lv, _ = hedge_value_at(g, dn["phi"], dn["psi"], dn["delta"], g, XW, XE)
        xi = float(min(CAP, max(-CAP, S_E / S_W - 1.0)))
        recs.append(dict(t=d, dvol=dv[d], c=c, S_t=S_t, S_W=S_W, S_E=S_E,
                         F_W=F_W, F_E=F_E, XW=XW, XE=XE,
                         sup=up["value"], inf=dn["value"],
                         sup_cost=up["cost"], inf_cost=dn["cost"],
                         node_slack_up=up["node_min_slack"],
                         node_slack_dn=dn["node_min_slack"],
                         hedge_up=hv, hedge_dn=lv, payoff=xi,
                         slack_up=hv - xi, slack_dn=xi - lv, clipped=clipped))
    return recs


recs = run(TH0, "base")
n = len(recs)
sup = np.array([r["sup"] for r in recs])
inf = np.array([r["inf"] for r in recs])
xi = np.array([r["payoff"] for r in recs])
su = np.array([r["slack_up"] for r in recs])
sd_ = np.array([r["slack_dn"] for r in recs])
log("")
log(f"H1  {n} weekly walk-forward dates, {recs[0]['t']} .. {recs[-1]['t']}, grid n = {NGRID}")
log(f"    LP dual consistency  max |cost - value|      = "
    f"{max(abs(r['sup_cost']-r['sup']) for r in recs):.2e}")
log(f"    node-level domination, worst over all dates  = "
    f"{min(r['node_slack_up'] for r in recs):.2e}   (must be >= 0)")
log(f"    sub-hedge node-level, worst over all dates   = "
    f"{min(r['node_slack_dn'] for r in recs):.2e}")
log(f"    realised (X_W, X_E) fell outside the grid on {sum(r['clipped'] for r in recs)}"
    f"/{n} dates")

log("")
log("H2  the semi-static superhedge evaluated on the REALISED path")
log(f"    superhedge value - realised payoff:  min {su.min():+.6f}, "
    f"mean {su.mean():+.6f}, max {su.max():+.6f}")
log(f"    violations (slack < 0): {int((su < -1e-12).sum())}/{n}")
log(f"    sub-hedge: realised payoff - subhedge value:  min {sd_.min():+.6f}, "
    f"mean {sd_.mean():+.6f};  violations {int((sd_ < -1e-12).sum())}/{n}")

log("")
log("H3  the MEASURE-FREE prediction: E^P[payoff] must lie inside the band.")
log(f"    mean model-free UPPER bound  = {sup.mean():+.6f}  (sd across dates {sup.std(ddof=1):.6f})")
log(f"    mean REALISED payoff         = {xi.mean():+.6f}  "
    f"(NW se {nw_se(xi, 2*H2D//STEP):.6f})")
log(f"    mean model-free LOWER bound  = {inf.mean():+.6f}")
log(f"    inside the band: {bool(inf.mean() <= xi.mean() <= sup.mean())}")
log(f"    date-by-date: payoff <= sup on {int((xi <= sup + 1e-12).sum())}/{n},"
    f"  payoff >= inf on {int((xi >= inf - 1e-12).sum())}/{n}")
log("    (the date-by-date counts are NOT a prediction of the theory -- a single")
log("     realised payoff may sit outside a bound on EXPECTATIONS; only the")
log("     AVERAGE is constrained, and only the superhedge is pathwise.)")

log("")
log("H4  the price of robustness on real paths")
log(f"    band width per date: mean {np.mean(sup-inf):.6f}  "
    f"(= {100*np.mean(sup-inf):.3f}% of notional for a ONE-leg product)")
log(f"    superhedge slack as a fraction of the band width: "
    f"{np.mean(su)/np.mean(sup-inf):.3f}")
log(f"    upper bound as a multiple of the realised mean payoff: "
    f"{sup.mean()/abs(xi.mean()):.2f}x")

OUT["base"] = dict(n=n, first=recs[0]["t"], last=recs[-1]["t"], cap=CAP, ngrid=NGRID,
                   mean_sup=float(sup.mean()), mean_inf=float(inf.mean()),
                   mean_payoff=float(xi.mean()), payoff_nw_se=nw_se(xi, 2*H2D//STEP),
                   mean_slack_up=float(su.mean()), min_slack_up=float(su.min()),
                   n_violations=int((su < -1e-12).sum()),
                   worst_node_slack=float(min(r["node_slack_up"] for r in recs)),
                   n_clipped=int(sum(r["clipped"] for r in recs)),
                   records=recs)

# ------------------------------------------------------------------ H5
log("")
log("H5  sensitivity to the FROZEN SHAPE (the round's main approximation).")
log("    Re-run with the shape taken from two other REAL slices of the same chain.")
log(f"    {'shape source':>28} {'mean sup':>10} {'mean inf':>10} {'mean payoff':>12} "
    f"{'mean slack':>11} {'viol':>6}")
log(f"    {'2026-09-25 (base)':>28} {sup.mean():10.6f} {inf.mean():10.6f} "
    f"{xi.mean():12.6f} {su.mean():11.6f} {int((su<-1e-12).sum()):6d}")
sens = {}
for e in (date(2026, 12, 25), date(2027, 3, 26)):
    slx = fit_slice(build_slice(rows, e, S0, asof.date()))
    thx = tuple(slx["svi"]["theta"])
    rr = run(thx, str(e))
    if not rr:
        continue
    s2 = np.array([r["sup"] for r in rr])
    i2 = np.array([r["inf"] for r in rr])
    x2 = np.array([r["payoff"] for r in rr])
    u2 = np.array([r["slack_up"] for r in rr])
    log(f"    {str(e):>28} {s2.mean():10.6f} {i2.mean():10.6f} {x2.mean():12.6f} "
        f"{u2.mean():11.6f} {int((u2<-1e-12).sum()):6d}")
    sens[str(e)] = dict(n=len(rr), mean_sup=float(s2.mean()), mean_inf=float(i2.mean()),
                        mean_payoff=float(x2.mean()), mean_slack=float(u2.mean()),
                        n_viol=int((u2 < -1e-12).sum()))
OUT["shape_sensitivity"] = sens

with open(os.path.join(RES, "crypto_hedge.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=float)
dump_log("crypto_hedge_log.txt")
