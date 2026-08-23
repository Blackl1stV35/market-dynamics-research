"""
S3: the sanity checks for the 2-leg structure.

  C1  LP duality gap: the chain-decomposed primal vs. the semi-static dual's own
      cost, and node-level pathwise domination
  C2  degenerate case A -- a single QUOTED vanilla at T2 must collapse the band
      to a point and reprice the market
  C3  degenerate case B -- the SAME forward-start call placed on LEG 1, which
      starts from a KNOWN spot, is a plain vanilla and must have exactly zero
      width.  This is the check that the 2-leg width is genuinely about the
      unknown starting point, not about anything else.
  C4  the supermartingale cone must collapse onto the martingale cone
  C5  NO LOOK-AHEAD, checked mechanically rather than asserted: re-run the
      historical panel with the FUTURE path replaced by garbage and confirm that
      every bound, strike and hedge cost is bit-identical, while the realised
      payoff changes (so the test has teeth)
  C6  grid refinement of the CONTINUUM extension of the hedge (round 1's H6),
      on a subsample, linear-interpolated vs piecewise-constant Delta
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19b_chain import chain_bound
from p19b_marginals import (build_common_grid, exact_mean_fix,
                            project_barycentric)
from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import leg_hedge
from p19e_slices import build_slice, fit_slice
from p19f_shortchain import (BTC_SEL2, SPX_FS, discretise,
                             fit_slices_cached, fs_call, leg_sigma,
                             two_leg_band, volmatched_strike, walk_forward)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
N = 256
CAP = 0.1417

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
today = asof.date()
slices = fit_slices_cached(rows, BTC_SEL2, S, today, stamp, CCY, RES)
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]
T = [sl["T"] for sl in slices]
atm = [sl["svi"]["atm_iv"] for sl in slices]
w1, w2 = atm[0] ** 2 * T[0], atm[1] ** 2 * T[1]
fwd_vol = float(np.sqrt(max(w2 - w1, 1e-12) / (T[1] - T[0])))
sig = leg_sigma(T[0], T[1], fwd_vol)
kVM, zSPX = volmatched_strike(SPX_FS["k"], T1=T[0], T2=T[1], fwd_vol=fwd_vol)
out = dict(ccy=CCY, k_vm=kVM, n=N)

g, ms = discretise(thetas, N)
gs = [g] * 2

# ------------------------------------------------------------------ C1
log(f"C1  LP duality gap and pathwise domination, {CCY.upper()} 2-leg fwd-start call "
    f"k = {kVM:.4f}, n = {len(g)}")
Rm = (g[None, :] * F[2]) / (g[:, None] * F[1])
fm = np.maximum(Rm - kVM, 0.0)
up = leg_hedge(g, ms[0], g, ms[1], fm, maximise=True)
dn = leg_hedge(g, ms[0], g, ms[1], fm, maximise=False)
b = two_leg_band(thetas, F, fs_call(F, 2, kVM), N, disc=(g, ms))
log(f"    chain-decomposed primal   sup = {b['sup']:.12f}   inf = {b['inf']:.12f}")
log(f"    semi-static dual cost     sup = {up['cost']:.12f}   inf = {dn['cost']:.12f}")
log(f"    |primal - dual|                {abs(b['sup']-up['cost']):.2e}        "
    f"{abs(b['inf']-dn['cost']):.2e}")
log(f"    node-level domination  superhedge - payoff, min = {up['node_min_slack']:.2e}"
    f"   (must be >= 0)")
log(f"    node-level domination  payoff - subhedge,  min = {dn['node_min_slack']:.2e}")
log(f"    dynamic leg: Delta over [{up['delta'].min():+.4f}, {up['delta'].max():+.4f}], "
    f"{int((np.abs(up['delta'])>1e-9).sum())}/{len(g)} nonzero  "
    f"(a genuinely semi-static hedge, not a static one in disguise)")
out["C1"] = dict(sup=b["sup"], inf=b["inf"], dual_sup=up["cost"], dual_inf=dn["cost"],
                 gap_sup=abs(b["sup"] - up["cost"]), gap_inf=abs(b["inf"] - dn["cost"]),
                 node_min_up=up["node_min_slack"], node_min_dn=dn["node_min_slack"])

# ------------------------------------------------------------------ C2
log("")
log(f"C2  degenerate A: a single QUOTED vanilla at {slices[1]['expiry']} -- the band must")
log("    collapse to a point (no model risk) and reprice the market")
sl2 = slices[1]
qs = [q for q in sl2["quotes"] if 0.85 <= q["K"] / sl2["F"] <= 1.20]
qs = qs[:: max(1, len(qs) // 8)][:8]
log(f"    {'K':>9} {'kappa':>7} {'LP sup':>13} {'LP inf':>13} {'|s-i|':>10} "
    f"{'LP $':>10} {'bid $':>9} {'ask $':>9} {'in':>4} {'err/hs':>7}")
c2 = []
for q in qs:
    kap = q["K"] / sl2["F"]
    cp = q["cp"]

    def pay(i, xa, xb, kap=kap, cp=cp):
        if i != 2:
            return np.zeros((len(xa), len(xb)))
        v = (np.maximum(xb - kap, 0.0) if cp == "C" else np.maximum(kap - xb, 0.0))
        return v[None, :] * np.ones((len(xa), 1))

    hi = chain_bound(gs, ms, pay, maximise=True, martingale=True, x0=1.0,
                     skip_zero_legs=True)
    lo = chain_bound(gs, ms, pay, maximise=False, martingale=True, x0=1.0,
                     skip_zero_legs=True)
    px = hi["value"] * sl2["D"] * sl2["F"]
    hs = 0.5 * q["spread"]
    inside = q["bid"] <= px <= q["ask"]
    err = (px - q["mid"]) / hs
    log(f"    {q['K']:9,.0f}{cp:>2s} {kap:7.4f} {hi['value']:13.10f} {lo['value']:13.10f} "
        f"{abs(hi['value']-lo['value']):10.2e} {px:10,.1f} {q['bid']:9,.1f} "
        f"{q['ask']:9,.1f} {'YES' if inside else 'no':>4} {err:+7.2f}")
    c2.append(dict(K=q["K"], kappa=kap, gap=abs(hi["value"] - lo["value"]),
                   lp_usd=px, bid=q["bid"], ask=q["ask"], inside=bool(inside),
                   err_hs=float(err)))
log(f"    max |sup - inf| = {max(r['gap'] for r in c2):.2e}   |   "
    f"{sum(r['inside'] for r in c2)}/{len(c2)} inside the quoted spread, RMSE "
    f"{np.sqrt(np.mean([r['err_hs']**2 for r in c2])):.2f} half-spreads")
out["C2"] = dict(rows=c2, max_gap=max(r["gap"] for r in c2),
                 n_inside=sum(r["inside"] for r in c2), n=len(c2),
                 rmse_hs=float(np.sqrt(np.mean([r["err_hs"] ** 2 for r in c2]))))

# ------------------------------------------------------------------ C3
log("")
log("C3  degenerate B: the SAME forward-start call on LEG 1, which starts from the")
log("    KNOWN spot -- a plain vanilla, so the band must be exactly a point.")
hi1 = chain_bound(gs, ms, fs_call(F, 1, kVM), maximise=True, martingale=True, x0=1.0)
lo1 = chain_bound(gs, ms, fs_call(F, 1, kVM), maximise=False, martingale=True, x0=1.0)
log(f"    leg-1 version:  sup {hi1['value']:.12f}   inf {lo1['value']:.12f}   "
    f"|gap| = {abs(hi1['value']-lo1['value']):.2e}")
log(f"    leg-2 version:  sup {b['sup']:.12f}   inf {b['inf']:.12f}   "
    f"|gap| = {b['width']:.6f}")
log("    So the ENTIRE width of the 2-leg band is attributable to the one thing the")
log("    marginals do not pin down: the joint law of (X_1, X_2) given the strike is")
log("    set by an unknown S(T_1).")
out["C3"] = dict(leg1_gap=abs(hi1["value"] - lo1["value"]), leg1_sup=hi1["value"],
                 leg2_width=b["width"])

# ------------------------------------------------------------------ C4
log("")
log("C4  supermartingale cone vs martingale cone (attempt 4 Theorem 6.1)")
bs_ = two_leg_band(thetas, F, fs_call(F, 2, kVM), N, martingale=False,
                   disc=(g, ms))
log(f"    martingale   sup {b['sup']:.12f}   inf {b['inf']:.12f}")
log(f"    supermart.   sup {bs_['sup']:.12f}   inf {bs_['inf']:.12f}")
log(f"    diff              {abs(bs_['sup']-b['sup']):.2e}        "
    f"{abs(bs_['inf']-b['inf']):.2e}")
out["C4"] = dict(dsup=abs(bs_["sup"] - b["sup"]), dinf=abs(bs_["inf"] - b["inf"]))

# ------------------------------------------------------------------ C5 / C6
TH0 = tuple(slices[0]["svi"]["theta"])       # the 33d slice is the shape source
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos]

log("")
log("C5  NO LOOK-AHEAD, checked mechanically.  For each of a handful of dates, re-run")
log("    FUTURE index path corrupted (every level from t onward multiplied by 1.37).  Every")
log("    bound, strike and hedge COST must be bit-identical; the realised payoff must")
log("    change -- otherwise the test has no teeth.")
# The corruption has to be applied SEPARATELY for each date, because "the future"
# is date-relative: a single global corruption would also poison the S_t of every
# later date and the test would trivially fail for the wrong reason.
cands = dates[::260][:8]
dsup = dk = dSt = 0.0
dxi = 0.0
m = 0
for d0 in cands:
    b0 = walk_forward(dv, ix, ds, pos, [d0], TH0, zSPX, 96, CAP, step=1,
                      tag="c5", verbose=False)
    if not b0:
        continue
    cut = pos[d0] - 1                # S_t is the ds[pos-1] print; nothing later is admissible
    ix2 = {d: ((v[0] * 1.37, v[1], v[2]) if pos[d] > cut else v) for d, v in ix.items()}
    a0 = walk_forward(dv, ix2, ds, pos, [d0], TH0, zSPX, 96, CAP, step=1,
                      tag="c5", verbose=False)
    if not a0:
        continue
    m += 1
    dsup = max(dsup, abs(b0[0]["fs_sup"] - a0[0]["fs_sup"]))
    dk = max(dk, abs(b0[0]["k"] - a0[0]["k"]))
    dSt = max(dSt, abs(b0[0]["S_t"] - a0[0]["S_t"]))
    dxi = max(dxi, abs(b0[0]["fs_payoff"] - a0[0]["fs_payoff"]))
log(f"    dates tested (each with its OWN future corrupted): {m}")
log(f"    max |change in sup|            = {dsup:.2e}   (must be 0)")
log(f"    max |change in strike k_t|     = {dk:.2e}   (must be 0)")
log(f"    max |change in S_t|            = {dSt:.2e}   (must be 0)")
log(f"    max |change in realised payoff|= {dxi:.4f}   (must be > 0: the test has teeth)")
out["C5"] = dict(n=m, dsup=dsup, dk=dk, dSt=dSt, dpayoff=dxi,
                 passes=bool(dsup == 0.0 and dk == 0.0 and dSt == 0.0 and dxi > 0))

log("")
log("C6  grid refinement of the CONTINUUM extension of the hedge (round 1's H6).")
log("    Round 1 found 13/275 continuum violations at n = 96 for the CAPPED/FLOORED")
log("    leg, converging to 0 at n = 288, and traced them to the payoff's CONCAVE")
log("    cap region.  A forward-start call has no concave region, so this is a real")
log("    prediction: the fwd-start call should show far fewer, or none.")
# 12-weekly subsample and SUPERHEDGE only: the domination test does not need the
# inf LP, and the n = 288 LPs are what dominates the runtime.  Both continuum
# extensions come out of the SAME LP solve, so they cost nothing extra.
log(f"    {'n':>5} {'ext':>16} {'fwd-start viol':>16} {'fs worst':>12} {'fs mean':>11} "
    f"{'cap/floor viol':>16} {'cf worst':>12} {'cf mean':>11}")
c6 = []
for n in (48, 96, 192, 288):
    rr = walk_forward(dv, ix, ds, pos, dates, TH0, zSPX, n, CAP, step=140,
                      tag=f"c6-{n}", verbose=False, sup_only=True)
    for ext, key in (("linear interp", "_slack_up"), ("Delta pwc", "_slack_up_pwc")):
        row = dict(n=n, ext=ext, n_dates=len(rr))
        for nm in ("fs", "cf"):
            sl_ = np.array([r[f"{nm}{key}"] for r in rr])
            row[f"{nm}_viol"] = int((sl_ < -1e-12).sum())
            row[f"{nm}_worst"] = float(sl_.min())
            row[f"{nm}_mean"] = float(sl_.mean())
        log(f"    {n:5d} {ext:>16} {row['fs_viol']:9d}/{row['n_dates']:<6d} "
            f"{row['fs_worst']:12.6f} {row['fs_mean']:11.6f} "
            f"{row['cf_viol']:9d}/{row['n_dates']:<6d} "
            f"{row['cf_worst']:12.6f} {row['cf_mean']:11.6f}")
        c6.append(row)
out["C6"] = c6

with open(os.path.join(RES, f"shortchain_checks_{CCY}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log(f"shortchain_checks_{CCY}_log.txt")
