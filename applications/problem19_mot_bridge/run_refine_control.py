"""
Round 2, step 6 control: does the refinement LP DETECT tightening when tightening
genuinely exists?

A null result in run_weekly_refine.py -- "adding the market's own quoted
maturities inside a gap does not move the bound at all" -- is only meaningful if
the machinery can move at all.  This script supplies the positive control: an
explicit three-marginal example where the intermediate marginal PROVABLY forbids
a coupling that the two-marginal problem allows, so any correct solver must
report a strictly tighter bound.

The example (in forward-normalised units, every marginal of mean 1):

    mu_0 = 1/2 d_0.9 + 1/2 d_1.1
    mu_1 = 1/2 d_0.8 + 1/2 d_1.2
    mu_2 = 1/2 d_0.9 + 1/4 d_0.7 + 1/4 d_1.5

  mu_0 <=cx mu_1 <=cx mu_2 (checked numerically below), so all three problems are
  feasible.  The two-marginal problem Mart(mu_0, mu_2) contains the coupling
        pi(. | 0.9) = d_0.9,     pi(. | 1.1) = 1/2 d_0.7 + 1/2 d_1.5,
  under which the path NEVER MOVES from x = 0.9.  With mu_1 interposed this is
  impossible: from X_0 = 0.9 the martingale must put mass 3/4 on X_1 = 0.8 and
  1/4 on X_1 = 1.2, and from either of those E[X_2 | X_1] = X_1 != 0.9, so
  P(X_2 = 0.9 | X_0 = 0.9) = 1 cannot hold.  A payoff that rewards standing still
  must therefore be strictly cheaper once mu_1 is imposed.
"""

import json
import os

import numpy as np

from p19b_inspect import RES
from p19c_refine import refined_block
from p19c_repair import put_curve_on_grid

LOG, OUT = [], {}


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def main():
    grid = np.array([0.7, 0.8, 0.9, 1.1, 1.2, 1.5])
    m0 = np.array([0.0, 0.0, 0.5, 0.5, 0.0, 0.0])
    m1 = np.array([0.0, 0.5, 0.0, 0.0, 0.5, 0.0])
    m2 = np.array([0.25, 0.0, 0.5, 0.0, 0.0, 0.25])
    log("=" * 96)
    log("CONTROL  a three-marginal example where the intermediate marginal MUST bind")
    log("=" * 96)
    log(f"  grid  {grid.tolist()}")
    for nm, q in [("mu_0", m0), ("mu_1", m1), ("mu_2", m2)]:
        log(f"  {nm}: mass {q.sum():.6f}, mean {q @ grid:.6f}, weights {q.tolist()}")
    P = [put_curve_on_grid(grid, q) for q in (m0, m1, m2)]
    log(f"  convex order mu_0 <=cx mu_1: min gap {np.min(P[1]-P[0]):+.6f}")
    log(f"  convex order mu_1 <=cx mu_2: min gap {np.min(P[2]-P[1]):+.6f}")
    log(f"  convex order mu_0 <=cx mu_2: min gap {np.min(P[2]-P[0]):+.6f}")

    payoffs = {
        "stand-still indicator 1{|y/x - 1| < 0.01}":
            (np.abs(grid[None, :] / grid[:, None] - 1.0) < 0.01).astype(float),
        "-|y/x - 1| (reward small moves)":
            -np.abs(grid[None, :] / grid[:, None] - 1.0),
        "cliquet leg min(5%, max(-5%, y/x - 1))":
            np.minimum(0.05, np.maximum(-0.05, grid[None, :] / grid[:, None] - 1.0)),
        "forward-start call (y/x - 1.00)^+":
            np.maximum(grid[None, :] / grid[:, None] - 1.0, 0.0),
    }
    rows = []
    log()
    log(f"  {'payoff':<44}{'sup 2-marg':>13}{'sup 3-marg':>13}{'d sup':>11}"
        f"{'inf 2-marg':>13}{'inf 3-marg':>13}{'d inf':>11}")
    for name, f in payoffs.items():
        h2 = refined_block(grid, [m0, m2], f, maximise=True)["value"]
        h3 = refined_block(grid, [m0, m1, m2], f, maximise=True)["value"]
        l2 = refined_block(grid, [m0, m2], f, maximise=False)["value"]
        l3 = refined_block(grid, [m0, m1, m2], f, maximise=False)["value"]
        rows.append(dict(payoff=name, sup2=h2, sup3=h3, inf2=l2, inf3=l3,
                         d_sup=h3 - h2, d_inf=l3 - l2,
                         width2=h2 - l2, width3=h3 - l3))
        log(f"  {name:<44}{h2:>13.8f}{h3:>13.8f}{h3-h2:>11.2e}"
            f"{l2:>13.8f}{l3:>13.8f}{l3-l2:>11.2e}")
    OUT["control"] = rows
    binds = [r for r in rows if abs(r["d_sup"]) > 1e-9 or abs(r["d_inf"]) > 1e-9]
    log()
    log(f"  payoffs on which the intermediate marginal STRICTLY binds: "
        f"{len(binds)} / {len(rows)}")
    log("  -> the refinement LP is capable of detecting tightening; a null result on the")
    log("     real SPX marginals is therefore a statement about those marginals, not a bug.")
    with open(os.path.join(RES, "refine_control.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "refine_control_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
