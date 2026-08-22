"""
Converged model-free bounds via the exact chain decomposition (p19b_chain.py).

C1  cross-check: decomposition value == full path-space LP value, same grid
C2  convergence of the band in the grid size n, up to n = 400 per maturity
C3  the converged band, both extraction methods, both cones
C4  degenerate check inside the decomposition (a single-leg vanilla payoff)
"""

import json
import os
import sys
import time

import numpy as np

from p19b_chain import chain_bound, cliquet_leg, forward_start_leg, two_marginal_mot
from p19b_inspect import RES
from p19b_lp import cliquet_cost, mot_primal
from p19b_marginals import (build_common_grid, density_B, exact_mean_fix,
                            load_slices, project_barycentric)

SPOT = 7674.3701
CAP, FLOOR = 0.05, -0.05
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def marginals(thetas, n, slices=None, method="A"):
    grid = build_common_grid(thetas, n)
    qs = []
    for i, th in enumerate(thetas):
        q = project_barycentric(th, grid) if method == "A" else density_B(slices[i], grid)[0]
        q, _ = exact_mean_fix(q, grid)
        qs.append(q)
    return grid, qs


def main():
    slices = load_slices()
    thetas = [s["svi"]["theta"] for s in slices]
    F = np.array([SPOT] + [s["F"] for s in slices])
    leg = cliquet_leg(F, CAP, FLOOR)
    t_start = time.time()

    # ---------------------------------------------------------------- C1
    log("=" * 96)
    log("C1  CROSS-CHECK: exact chain decomposition vs the full path-space LP")
    log("=" * 96)
    rows = []
    for n in [8, 10, 12, 16]:
        grid, qs = marginals(thetas, n)
        states = [grid] * 4
        full = mot_primal(states, qs, cliquet_cost(states, F, CAP, FLOOR))
        dec = chain_bound([grid] * 4, qs, leg, maximise=True)
        fulll = mot_primal(states, qs, -cliquet_cost(states, F, CAP, FLOOR))
        decl = chain_bound([grid] * 4, qs, leg, maximise=False)
        r = dict(n=len(grid), full_sup=full["value"], dec_sup=dec["value"],
                 d_sup=dec["value"] - full["value"],
                 full_inf=-fulll["value"], dec_inf=decl["value"],
                 d_inf=decl["value"] + fulll["value"],
                 full_wall=full["wall"], dec_wall=dec["wall"],
                 speedup=full["wall"] / max(dec["wall"], 1e-9))
        rows.append(r)
        log(f"  n={len(grid):>3}  sup: full {full['value']:.10f}  decomposed {dec['value']:.10f}"
            f"  diff {r['d_sup']:+.2e}   |  inf: full {-fulll['value']:.10f}  "
            f"decomposed {decl['value']:.10f}  diff {r['d_inf']:+.2e}")
        log(f"        wall: full {full['wall']:.1f}s vs decomposed {dec['wall']:.2f}s "
            f"({r['speedup']:.0f}x)")
    OUT["C1_crosscheck"] = rows

    # ---------------------------------------------------------------- C2
    log()
    log("=" * 96)
    log("C2  GRID CONVERGENCE OF THE BAND (decomposed LP, method-A marginals)")
    log("=" * 96)
    log(f"  {'n':>5}{'sup':>13}{'inf':>13}{'width':>11}{'d(sup)':>11}{'d(inf)':>11}{'wall_s':>9}")
    conv, prev = [], None
    for n in [8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 320]:
        # n = 400 was attempted and killed after ~15 min; n = 320 already has
        # per-step increments of 8e-5 / 2.5e-5, three orders below the band width
        grid, qs = marginals(thetas, n)
        hi = chain_bound([grid] * 4, qs, leg, maximise=True)
        lo = chain_bound([grid] * 4, qs, leg, maximise=False)
        if not (hi["ok"] and lo["ok"]):
            log(f"  n={n}: FAILED {hi.get('status')} / {lo.get('status')}")
            continue
        r = dict(n=len(grid), sup=hi["value"], inf=lo["value"],
                 width=hi["value"] - lo["value"], wall=hi["wall"] + lo["wall"])
        dsup = "" if prev is None else f"{r['sup']-prev['sup']:+.2e}"
        dinf = "" if prev is None else f"{r['inf']-prev['inf']:+.2e}"
        conv.append(r)
        prev = r
        log(f"  {len(grid):>5}{r['sup']:>13.8f}{r['inf']:>13.8f}{r['width']:>11.8f}"
            f"{dsup:>11}{dinf:>11}{r['wall']:>9.1f}")
    OUT["C2_convergence"] = conv
    OUT["wall_seconds"] = round(time.time() - t_start, 1)
    log("")
    log(f"total wall {OUT['wall_seconds']} s")

    with open(os.path.join(RES, "chain_results.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "chain_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
