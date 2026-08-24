"""
C6': round 2's own H6/C6 grid-refinement check, run on the CAPPED payoff.

Round 2 section 6 C6 found that the safe continuum extension of a discrete MOT
dual is CURVATURE-dependent: for the convex forward-start call the superhedge's
linear-interpolation extension dominates the realised payoff at every grid size
(0/14 violations at n = 48, 96, 192), while round 1's capped/floored cliquet --
which has a CONCAVE cap region -- did not, and needed refinement to clear.  Its
own words:

    "if H >= f at the nodes and f is convex in each argument, the linear
     interpolant of H dominates the interpolant of f, which dominates f.
     A `min(cap, .)` breaks that; (R-k)^+ does not."

A forward-start call SPREAD is exactly a `min(cap, .)`: it is convex up to k1 and
CONCAVE at k2.  So round 2's own argument predicts, in advance, that capping the
payoff REINTRODUCES the continuum-extension failure it was immune to -- which is
a cost of the reformulation that neither round 3 section 6.2 nor round 5's
recommendation anticipated.  This script measures it, and measures whether grid
refinement clears it.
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
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 84       # 12-weekly, ~23 dates
NS = [int(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2
                       else ["48", "96", "192"])]
MS = [float(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3
                         else ["inf", "4", "2"])]
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])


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

log(f"C6' {CCY.upper()} continuum extension of the SUPERHEDGE, "
    f"{len(dates)} candidate dates (step {STEP} d)")
log("    `naked` is round 2's own control and must show 0 violations at every n.")
log("")
log(f"    {'n':>5} {'payoff':>7} {'viol.':>8} {'worst slack bp':>16} "
    f"{'mean slack bp':>15} {'worst NODE slack bp':>21}")
OUT = []
for n in NS:
    for m in MS:
        nm = mname(m)
        sl, nodes, nviol, nn = [], [], 0, 0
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
            mm = cached_marginals(TH0, c, n)
            if mm is None:
                continue
            g, qW, qE, wATM = mm
            sig_t = float(np.sqrt(wATM))
            k_t = 1.0 + Z * sig_t
            k2 = k_t + m * sig_t if np.isfinite(m) else float("inf")
            Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
            fm = np.maximum(Rm - k_t, 0.0)
            R_real = S_E / S_W
            xi = max(R_real - k_t, 0.0)
            if np.isfinite(k2):
                fm = fm - np.maximum(Rm - k2, 0.0)
                xi -= max(R_real - k2, 0.0)
            up = leg_hedge(g, qW, g, qE, fm, maximise=True)
            if up is None:
                continue
            hv, _ = hedge_value_at(g, up["phi"], up["psi"], up["delta"], g,
                                   S_W / F_W, S_E / F_E)
            sl.append(hv - xi)
            nodes.append(up["node_min_slack"])
            nviol += int(hv - xi < 0)
            nn += 1
        s = np.array(sl, float)
        OUT.append(dict(n=n, payoff=nm, n_dates=nn, viol=nviol,
                        worst_bp=1e4 * float(s.min()),
                        mean_bp=1e4 * float(s.mean()),
                        worst_node_bp=1e4 * float(min(nodes))))
        log(f"    {n:5d} {nm:>7} {nviol:4d}/{nn:<3d} {1e4*s.min():15.3f} "
            f"{1e4*s.mean():14.1f} {1e4*min(nodes):20.3e}")
    log("")

log("    READING.  The `worst NODE slack` column is the LP dual's own domination")
log("    on the grid; the `worst slack` column is the same hedge evaluated at the")
log("    REALISED point by linear interpolation.  A gap between them is the")
log("    continuum-extension error, and round 2's C6 argument says it can only")
log("    open where the payoff is CONCAVE -- which for a call spread is the cap.")

with open(os.path.join(RES, f"spread_c6_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, step=STEP, ns=NS, ms=MS, rows=OUT), f, indent=1,
              default=float)
log("")
log(f"    -> results_crypto/spread_c6_{CCY}.json")
dump_log(f"spread_c6_{CCY}_log.txt")
