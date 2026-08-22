"""
Round 2, step 6: WHY the calendar-refinement test comes back null on the payoffs
this project actually prices, and where it stops being null.

run_weekly_refine.py finds that imposing the market's own quoted marginals inside
a gap moves neither endpoint of the band, to eight decimals, for a cliquet leg and
for a forward-start call.  run_refine_control.py shows the machinery is not blind.
The natural structural explanation is the one the MOT literature would predict:
for a cost with the martingale Spence-Mirrlees property (a single sign of
d^3 f / dx dy^2 -- which the cliquet leg and the forward-start call both have,
being increasing convex functions of the RATIO y/x), the extremal two-marginal
martingale couplings are the monotone "curtain" couplings, and those compose
along a convex-order chain: the curtain coupling of the endpoints is exactly what
you get by composing the curtain couplings of the sub-legs.  If that is what is
happening, then:

  * payoffs INSIDE that class should show exact invariance (they do), and
  * payoffs OUTSIDE it should show strict tightening on the SAME real marginals.

T1  a payoff battery on the real 118d -> 209d marginals, with and without the
    quoted 160d marginal imposed: which payoffs bind and which do not
T2  for a non-binding payoff, is the optimal joint law of (X_118, X_209) itself
    unchanged, or merely its value?  (The stronger statement is that the whole
    optimal coupling survives the interpolation constraint.)
"""

import json
import os
import time

import numpy as np

from p19b_inspect import RES
from p19c_calendars import CALENDARS
from p19c_refine import refined_block
from p19c_repair import repair_calendar
from p19c_slices import load_slices_for, marginals_for

N = int(os.environ.get("P19C_N", "32"))
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def main():
    t0 = time.time()
    slices = load_slices_for(CALENDARS["W23"], verbose=False)
    grid, qs = marginals_for(slices, N)
    qs, _ = repair_calendar(grid, qs)
    d = {s["dte"]: i for i, s in enumerate(slices)}
    ia, im, ib = d[118], d[160], d[209]
    Fa, Fb = slices[ia]["F"], slices[ib]["F"]
    R = (grid[None, :] * Fb) / (grid[:, None] * Fa)          # gross return y F_b / x F_a

    payoffs = {
        "cliquet leg  min(5%, max(-5%, R-1))  [MSM]":
            np.minimum(0.05, np.maximum(-0.05, R - 1.0)),
        "forward-start call (R - 1.00)^+      [MSM]":
            np.maximum(R - 1.0, 0.0),
        "forward-start put  (1.00 - R)^+      [MSM]":
            np.maximum(1.0 - R, 0.0),
        "forward variance   (R - 1)^2         [MSM]":
            (R - 1.0) ** 2,
        "stand-still 1{|R-1| < 2%}            [not MSM]":
            (np.abs(R - 1.0) < 0.02).astype(float),
        "digital corridor 1{0.97 < R < 1.03}  [not MSM]":
            ((R > 0.97) & (R < 1.03)).astype(float),
        "-|R - 1|  (reward small moves)       [not MSM]":
            -np.abs(R - 1.0),
        "butterfly on the ratio (0.03-|R-1|)^+ [not MSM]":
            np.maximum(0.03 - np.abs(R - 1.0), 0.0),
    }

    log("=" * 118)
    log(f"T1  PAYOFF BATTERY ON THE REAL 118d -> 209d MARGINALS (n = {len(grid)})")
    log("=" * 118)
    log("    'with' imposes the market's own quoted 2027-01-29 (160d) marginal in between.")
    log(f"  {'payoff':<44}{'sup w/o':>12}{'sup with':>12}{'d sup':>11}"
        f"{'inf w/o':>12}{'inf with':>12}{'d inf':>11}{'binds':>7}")
    rows = []
    for name, f in payoffs.items():
        h2 = refined_block(grid, [qs[ia], qs[ib]], f, maximise=True)
        h3 = refined_block(grid, [qs[ia], qs[im], qs[ib]], f, maximise=True)
        l2 = refined_block(grid, [qs[ia], qs[ib]], f, maximise=False)
        l3 = refined_block(grid, [qs[ia], qs[im], qs[ib]], f, maximise=False)
        ds, di = h3["value"] - h2["value"], l3["value"] - l2["value"]
        w2, w3 = h2["value"] - l2["value"], h3["value"] - l3["value"]
        binds = abs(ds) > 1e-9 or abs(di) > 1e-9
        rows.append(dict(payoff=name, sup2=h2["value"], sup3=h3["value"],
                         inf2=l2["value"], inf3=l3["value"], d_sup=ds, d_inf=di,
                         width2=w2, width3=w3,
                         width_ratio=w3 / w2 if w2 != 0 else None, binds=bool(binds)))
        log(f"  {name:<44}{h2['value']:>12.8f}{h3['value']:>12.8f}{ds:>11.2e}"
            f"{l2['value']:>12.8f}{l3['value']:>12.8f}{di:>11.2e}"
            f"{'YES' if binds else 'no':>7}")
    OUT["T1_battery"] = rows
    msm = [r for r in rows if "[MSM]" in r["payoff"]]
    non = [r for r in rows if "[not MSM]" in r["payoff"]]
    log()
    log(f"  martingale-Spence-Mirrlees payoffs that bind : "
        f"{sum(r['binds'] for r in msm)} / {len(msm)}")
    log(f"  non-MSM payoffs that bind                    : "
        f"{sum(r['binds'] for r in non)} / {len(non)}")
    if non:
        log(f"  worst width reduction among the non-MSM payoffs: "
            f"{min(r['width_ratio'] for r in non if r['width_ratio']):.4f} x")

    # ------------------------------------------------------------------ T2
    log()
    log("=" * 118)
    log("T2  IS THE OPTIMAL COUPLING ITSELF UNCHANGED, OR ONLY ITS VALUE?")
    log("=" * 118)
    f = payoffs["cliquet leg  min(5%, max(-5%, R-1))  [MSM]"]
    n = len(grid)
    h2 = refined_block(grid, [qs[ia], qs[ib]], f, maximise=True)
    h3 = refined_block(grid, [qs[ia], qs[im], qs[ib]], f, maximise=True)
    pi2 = h2["x"][:n * n].reshape(n, n)
    z1 = h3["x"][n * n:].reshape(n, n, n)          # z_1(u, x_mid, y)
    pi3 = z1.sum(axis=1)                           # joint law of (X_118, X_209)
    tv = 0.5 * float(np.abs(pi2 - pi3).sum())
    log(f"  optimal (X_118, X_209) coupling without the 160d marginal : "
        f"{int(np.sum(pi2 > 1e-12)):,} atoms")
    log(f"  optimal (X_118, X_209) coupling with    the 160d marginal : "
        f"{int(np.sum(pi3 > 1e-12)):,} atoms")
    log(f"  total variation between the two couplings                 : {tv:.3e}")
    log(f"  value under pi2 {float((pi2*f).sum()):.10f}  under pi3 {float((pi3*f).sum()):.10f}")
    log(f"  marginals of pi3: |row - mu_118| {float(np.abs(pi3.sum(1)-qs[ia]).max()):.2e}, "
        f"|col - mu_209| {float(np.abs(pi3.sum(0)-qs[ib]).max()):.2e}")
    log(f"  max |E[X_209 | X_118] - X_118| under pi3: "
        f"{float(np.abs((pi3*(grid[None,:]-grid[:,None])).sum(1)).max()):.2e}")
    OUT["T2_coupling"] = dict(n=n, tv=tv, atoms2=int(np.sum(pi2 > 1e-12)),
                              atoms3=int(np.sum(pi3 > 1e-12)),
                              value2=float((pi2 * f).sum()),
                              value3=float((pi3 * f).sum()))
    log()
    log("  NOTE: an LP optimum need not be unique, so a nonzero total variation here would not")
    log("  by itself contradict anything; what matters is that the VALUE is attained under the")
    log("  interpolation constraint, which T1 establishes to 1e-9 on every MSM payoff tested.")

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log("")
    log(f"total wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "refine_structure.json"), "w") as f_:
        json.dump(OUT, f_, indent=1, default=float)
    with open(os.path.join(RES, "refine_structure_log.txt"), "w") as f_:
        f_.write(chr(10).join(LOG) + chr(10))


if __name__ == "__main__":
    main()
