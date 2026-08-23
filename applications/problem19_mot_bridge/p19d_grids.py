"""
Round-3 grid helper.

Round 1 put every maturity on ONE common grid because its first formulation was a
full path-space LP.  With the chain decomposition (round 1 section 5.2) each leg
only ever sees the pair (grid_{i-1}, grid_i), so per-maturity grids are legal --
and for this round they are NECESSARY, for two independent reasons:

  * the log moment.  E[ln X] on a grid shared with a 209-day maturity is badly
    resolved for a 25-day one: run_vix_diag.py measures the discretised 30-day
    forward log-contract vol at 20.82 / 20.05 / 19.70 / 18.87 / 18.56 for
    n = 32/64/128/192/256 against a continuum value of 18.18.  The whole SPX-VIX
    discrepancy this round is about is 0.37 vol points, so a common grid's own
    discretisation bias swamps it until n is very large.
  * the top atom.  On a common grid u_max = v_max, and the martingale row at the
    top atom forces it to be ABSORBING: the only coupling with mean u_max is
    delta_{v_max}, whose conditional log-return is 0.  Since nu has no atom at 0,
    the log-contract row at that cell has no nonzero solution and the joint LP is
    infeasible for a purely numerical reason.  With mu_W on its own (narrower)
    25-day grid and mu_E on its own (wider) 55-day grid, u_max < v_max and the
    degeneracy disappears.

Both marginals still get round 1's exact recipe otherwise: quantile grid with
conditional-tail-mean endpoints, barycentric projection, exact mean fix.
"""

import numpy as np

from p19b_marginals import (KGRID, build_common_grid, exact_mean_fix,
                            project_barycentric)
from p19b_svi import svi_density_k


def per_maturity_grids(slices, n, method="A"):
    """[(grid_i, q_i)] with each maturity on its OWN n-point quantile grid."""
    out = []
    for sl in slices:
        th = sl["svi"]["theta"]
        g = build_common_grid([th], n)
        q = project_barycentric(th, g)
        q, moved = exact_mean_fix(q, g)
        out.append((g, q, float(moved)))
    return out


def log_moment_cont(theta):
    pk = svi_density_k(KGRID, theta)
    return float(np.trapezoid(KGRID * pk, KGRID) / np.trapezoid(pk, KGRID))
