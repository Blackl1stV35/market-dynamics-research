"""
Round 2: how much of the M4 -> W23 width increase is the CALENDAR REPAIR itself?

The dense calendars need a repair (50 violated grid points on W23) and round 1's
does not (0).  Since the repair moves every marginal OUTWARD in convex order, an
obvious objection to 6.2 is that the widening is an artefact of the repair rather
than of the calendar.  This measures it.

By LP duality the chain bound is  sup = sum_i [ phi_i . mu_{i-1} + psi_i . mu_i ]
with (phi_i, psi_i, h_i) the leg duals, so the exact first-order response of the
bound to a marginal perturbation dq is  sum_i [ phi_i . dq_{i-1} + psi_i . dq_i ].
Evaluating that at dq = (repaired - unrepaired) gives the derivative-accurate
attribution of the repair's contribution to sup and to inf, and hence to the
width, with no extra LP solves beyond the ones already needed.
"""

import json
import os
import time

import numpy as np

from p19b_chain import cliquet_leg, two_marginal_mot
from p19b_inspect import RES
from p19c_calendars import CALENDARS
from p19c_repair import repair_calendar
from p19c_slices import forwards, load_slices_for, marginals_for

N = int(os.environ.get("P19C_N", "128"))
CAP, FLOOR = 0.05, -0.05
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def duals_and_value(grid, qs, F, maximise):
    lg = cliquet_leg(F, CAP, FLOOR)
    xa, qa = np.array([1.0]), np.array([1.0])
    total, phis, psis = 0.0, [], []
    for i in range(len(qs)):
        xb, qb = grid, qs[i]
        r = two_marginal_mot(xa, qa, xb, qb, lg(i + 1, xa, xb),
                             maximise=maximise, martingale=True)
        du = np.asarray(r["duals"])
        na, nb = len(xa), len(xb)
        sgn = -1.0 if maximise else 1.0
        phis.append(sgn * du[:na])
        psis.append(sgn * du[na:na + nb])
        total += r["value"]
        xa, qa = xb, qb
    return total, phis, psis


def main():
    t0 = time.time()
    log("=" * 108)
    log(f"REPAIR IMPACT: first-order attribution of the calendar repair (n = {N})")
    log("=" * 108)
    log(f"  {'cal':<6}{'legs':>6}{'width':>12}{'d sup (repair)':>17}{'d inf (repair)':>17}"
        f"{'d width':>12}{'as % of width':>15}")
    rows = []
    for name in ["M4", "M7", "W12", "W23"]:
        slices = load_slices_for(CALENDARS[name], verbose=False)
        grid, q0 = marginals_for(slices, N)
        q1, _ = repair_calendar(grid, q0)
        F = forwards(slices)
        dq = [a - b for a, b in zip(q1, q0)]
        sup, phS, psS = duals_and_value(grid, q1, F, True)
        inf, phI, psI = duals_and_value(grid, q1, F, False)

        def foc(ph, ps):
            tot = 0.0
            prev = np.zeros(1)                      # time 0 is a known atom: dq = 0
            for i in range(len(q1)):
                tot += float(ph[i] @ prev) + float(ps[i] @ dq[i])
                prev = dq[i]
            return tot

        d_sup, d_inf = foc(phS, psS), foc(phI, psI)
        w = sup - inf
        rows.append(dict(cal=name, legs=len(q1), sup=sup, inf=inf, width=w,
                         d_sup=d_sup, d_inf=d_inf, d_width=d_sup - d_inf,
                         frac_of_width=(d_sup - d_inf) / w,
                         max_abs_dq=float(max(np.abs(d).max() for d in dq))))
        log(f"  {name:<6}{len(q1):>6}{w:>12.6f}{d_sup:>17.3e}{d_inf:>17.3e}"
            f"{d_sup-d_inf:>12.3e}{100*(d_sup-d_inf)/w:>14.3f}%")
    OUT["repair_impact"] = rows
    base = rows[0]["width"]
    log()
    log(f"  M4 -> W23 width increase                       : "
        f"{rows[-1]['width'] - base:+.6f}")
    log(f"  of which attributable to the repair (1st order): "
        f"{rows[-1]['d_width'] - rows[0]['d_width']:+.3e}  "
        f"({100*(rows[-1]['d_width']-rows[0]['d_width'])/(rows[-1]['width']-base):.3f}% of it)")
    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log("")
    log(f"total wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "repair_impact.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "repair_impact_log.txt"), "w") as f:
        f.write(chr(10).join(LOG) + chr(10))


if __name__ == "__main__":
    main()
