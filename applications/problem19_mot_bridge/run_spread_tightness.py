"""
J7-J8: THE KEY TEST -- does the pathwise margin actually THICKEN, as round 4's
complementary-slackness mechanism predicts it should?

Round 4 section 6.2 proved the mechanism and measured it: a neutral,
marginal-consistent reference measure (the independent coupling qW (x) qE) puts
23.32% of its mass within 29 bp -- round 3's measured fee bill -- of the contact
set where the optimal superhedge touches the payoff exactly.  The measured
fraction of realised paths whose frictionless slack falls below 29 bp was 25.5%.
Two numbers from opposite directions, two percentage points apart: the LP's own
geometry PREDICTS the empirical loss rate.

Round 4 then flagged the corollary it could not test: since a TIGHTER bound has a
THINNER margin, a WIDER bound should have a THICKER one -- so capping the payoff
(which widens the band 26%) should move that mass curve DOWN, and should predict
a lower loss rate.

This script runs the identical diagnostic on the identical dates with the
identical forward construction (round 2's `r2` carry, as round 4's own
`run_fwd_tightness.py` used), for the naked call AND for each capped variant, so
the naked column REPRODUCES round 4's published table and the capped columns are
the new measurement.  The prediction is falsifiable in both direction and size.
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, hedge_value_at, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)
from p19h_forward import daily_carry

CCY = "btc"
NGRID = int(sys.argv[1]) if len(sys.argv) > 1 else 96
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 28
MS = [float(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3
                         else ["inf", "4", "2"])]
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])
THRESH = [0.1, 1.0, 3.0, 10.0, 29.0, 100.0]      # bp of notional


def mname(m):
    return "naked" if not np.isfinite(m) else f"m{m:g}".replace(".", "p")


rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [date(2026, 9, 25)], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
cd = daily_carry(ix, ds)
dates = [d for d in sorted(dv) if d in pos][::STEP]

log(f"J7  node-level slack of the OPTIMAL superhedge, n = {NGRID}, "
    f"{len(dates)} candidate dates (step {STEP} d)")
log(f"    payoffs: {', '.join(mname(m) for m in MS)};  `naked` must REPRODUCE")
log(f"    round 4's own `run_fwd_tightness.py` table (3.48% / 23.32% at 0.1 / 29 bp)")
log("")

recs = []
for d in dates:
    i = pos[d]
    if i == 0 or i + H2D - 1 >= len(ds):
        continue
    S_t = ix[ds[i - 1]][0]
    S_W = ix[ds[i + H1D - 1]][0]
    S_E = ix[ds[i + H2D - 1]][0]
    carry = float(cd[i])
    F_W, F_E = S_t * np.exp(carry * H1D), S_t * np.exp(carry * H2D)
    c = calibrate_to_dvol(TH0, dv[d] / 100.0)
    if c is None:
        continue
    mm = cached_marginals(TH0, c, NGRID)
    if mm is None:
        continue
    g, qW, qE, wATM = mm
    sig_t = float(np.sqrt(wATM))
    k_t = 1.0 + Z * sig_t
    Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
    XW, XE = S_W / F_W, S_E / F_E
    R_real = S_E / S_W
    P = qW[:, None] * qE[None, :]
    P = P / P.sum()
    row = dict(t=d, dvol=dv[d], per={})
    ok = True
    for m in MS:
        k2 = k_t + m * sig_t if np.isfinite(m) else float("inf")
        fm = np.maximum(Rm - k_t, 0.0)
        xi = max(R_real - k_t, 0.0)
        if np.isfinite(k2):
            fm = fm - np.maximum(Rm - k2, 0.0)
            xi -= max(R_real - k2, 0.0)
        up = leg_hedge(g, qW, g, qE, fm, maximise=True)
        dn = leg_hedge(g, qW, g, qE, fm, maximise=False)
        if up is None or dn is None:
            ok = False
            break
        H = (up["phi"][:, None] + up["psi"][None, :]
             + up["delta"][:, None] * (g[None, :] - g[:, None]))
        slack = H - fm
        hv, _ = hedge_value_at(g, up["phi"], up["psi"], up["delta"], g, XW, XE)
        row["per"][mname(m)] = dict(
            mass=[float(P[slack < t * 1e-4].sum()) for t in THRESH],
            min_slack=float(slack.min()), width=float(up["value"] - dn["value"]),
            realised_slack=float(hv - xi))
    if ok:
        recs.append(row)

log(f"    {len(recs)}/{len(dates)} candidate dates usable")
log("")
log(f"    mass of qW (x) qE at node-level slack BELOW each threshold, mean over dates")
log(f"    {'payoff':10} {'band %':>8} " +
    " ".join(f"{t:>8.1f}bp" for t in THRESH) + f" {'min slack bp':>14}")
SUM = {}
for m in MS:
    nm = mname(m)
    M = np.array([r["per"][nm]["mass"] for r in recs], float)
    W = np.array([r["per"][nm]["width"] for r in recs], float)
    mn = min(r["per"][nm]["min_slack"] for r in recs)
    SUM[nm] = dict(mean_mass=[float(M[:, j].mean()) for j in range(len(THRESH))],
                   lo=[float(M[:, j].min()) for j in range(len(THRESH))],
                   hi=[float(M[:, j].max()) for j in range(len(THRESH))],
                   mean_width=float(W.mean()), min_slack=float(mn))
    log(f"    {nm:10} {100*W.mean():7.3f}% " +
        " ".join(f"{100*M[:, j].mean():8.2f}% " for j in range(len(THRESH))) +
        f" {1e4*mn:13.2e}")
log("")
log(f"    range across the {len(recs)} dates:")
for m in MS:
    nm = mname(m)
    s = SUM[nm]
    log(f"    {nm:10} " + " ".join(
        f"{100*s['lo'][j]:5.2f}-{100*s['hi'][j]:5.2f}%" for j in range(len(THRESH))))

log("")
log("J8  THE PREDICTION, stated before it is checked against the backtest")
log("    Round 4's reading: the mass within `toll` bp of the contact set is a")
log("    lower bound on -- and empirically a two-percentage-point-accurate")
log("    predictor of -- the fraction of realised paths on which a toll of that")
log("    size wipes out the pathwise margin.  Round 3's measured fee bill is")
log("    ~29 bp of notional, so the 29 bp column is the one to read.")
base = SUM[mname(MS[0])]
for m in MS:
    nm = mname(m)
    s = SUM[nm]
    log(f"    {nm:10} band {100*s['mean_width']:6.3f}% "
        f"({s['mean_width']/base['mean_width']:5.3f}x naked)   "
        f"predicted loss rate at 29 bp = {100*s['mean_mass'][4]:5.2f}%  "
        f"({s['mean_mass'][4]/base['mean_mass'][4]:5.3f}x naked)")

# realised frictionless slack on these same dates, as an internal cross-check
log("")
log("    realised FRICTIONLESS slack on these same dates (a coarse subsample --")
log("    the authoritative distribution is the 275-date one in run_spread_report):")
log(f"    {'payoff':10} {'mean bp':>10} {'p5 bp':>9} {'min bp':>9} "
    f"{'< 29 bp':>9} {'< 0':>7}")
for m in MS:
    nm = mname(m)
    x = np.array([r["per"][nm]["realised_slack"] for r in recs], float)
    log(f"    {nm:10} {1e4*x.mean():10.1f} {1e4*np.percentile(x, 5):9.1f} "
        f"{1e4*x.min():9.1f} {100*(x < 29e-4).mean():8.1f}% "
        f"{100*(x < 0).mean():6.1f}%")
    SUM[nm]["realised"] = dict(mean_bp=1e4 * float(x.mean()),
                               p5_bp=1e4 * float(np.percentile(x, 5)),
                               min_bp=1e4 * float(x.min()),
                               frac_below_29=float((x < 29e-4).mean()),
                               frac_below_0=float((x < 0).mean()))

with open(os.path.join(RES, f"spread_tightness_{CCY}.json"), "w") as f:
    json.dump(dict(ngrid=NGRID, step=STEP, thresholds_bp=THRESH, ms=MS,
                   n=len(recs), summary=SUM, records=recs), f, indent=1,
              default=float)
log("")
log(f"    -> results_crypto/spread_tightness_{CCY}.json")
dump_log(f"spread_tightness_{CCY}_log.txt")
