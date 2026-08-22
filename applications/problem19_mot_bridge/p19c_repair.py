"""
Problem 19 applied bridge, ROUND 2: the POST-HOC CALENDAR REPAIR that round 1
predicted would become necessary, and that the dense weekly calendar in fact
makes necessary.

Round 1 (spx_first_test.md 4.2) closed its peacock section with:

    "the smoother must be calibrated jointly across maturities (or at least
     post-hoc calendar-repaired) or it will inject infeasibility the market
     never had.  In this run the discretised marginals do pass ... but that is
     luck of resolution rather than a property of the pipeline."

On the dense weekly calendar the luck runs out, exactly as predicted: slices one
to four calendar days apart differ in true total variance by well under the SVI
fit's own residual, so independently fitted slices cross, and 10 of the 22
consecutive W23 pairs carry discrete convex-order violations at n = 256.  Every
one of those makes its leg's martingale LP INFEASIBLE (Strassen needs
mu_i <=_cx mu_{i+1}, not nearly).

The repair, in put-price space.  For a discrete measure q on the common grid g,
      P(k) = sum_j q_j (k - g_j)^+
is piecewise linear and convex, with P(g_0) = 0, slopes in [0, 1], and
P(g_last) = g_last - 1 exactly when E[X] = 1.  Convex order between two such
measures with equal means is EXACTLY the pointwise inequality P_i <= P_{i+1} on
the grid.  So enforce it by a running maximum along the calendar:

      Ptilde_1 = P_1,      Ptilde_i = max(Ptilde_{i-1}, P_i)   pointwise,

and read the repaired measure back off the second differences of Ptilde.

Why this is legitimate rather than cosmetic:
  * a pointwise max of convex functions is convex, so qtilde >= 0;
  * each P_i has slopes in [0, 1], so the max does too, so qtilde has total mass
    exactly 1 and no atom outside the grid;
  * Ptilde_i(g_last) = max_j (g_last - 1) = g_last - 1, so E[Xtilde_i] = 1
    EXACTLY -- the repair is mean-preserving, which is what the LP's drift
    equalities need;
  * Ptilde_i >= P_i pointwise, so mu_i <=_cx mutilde_i: every marginal is moved
    OUTWARD in convex order.  The bound therefore moves in the CONSERVATIVE
    (wider) direction, the same direction as round 1's two discretisation
    repairs, and cannot manufacture an artificially tight band;
  * the size of the move is reported in index points and in quoted half-spreads,
    so it can be checked against the market it is supposed to respect.
"""

import numpy as np


def put_curve_on_grid(grid, q):
    """P(g_i) = sum_j q_j (g_i - g_j)^+, computed exactly in O(n)."""
    cum_q = np.cumsum(q)                       # sum_{j<=i} q_j
    cum_qg = np.cumsum(q * grid)               # sum_{j<=i} q_j g_j
    return cum_q * grid - cum_qg


def measure_from_put_curve(grid, P):
    """Inverse of put_curve_on_grid: second differences of a convex P."""
    h = np.diff(grid)
    slope = np.diff(P) / h                     # = CDF at the left node, length n-1
    q = np.empty(len(grid))
    q[0] = slope[0]
    q[1:-1] = np.diff(slope)
    q[-1] = 1.0 - slope[-1]
    return q


def repair_calendar(grid, qs, tol=0.0):
    """
    Running-maximum repair of the put-price surface along the calendar.

    Returns (qs_repaired, report) where report records, per marginal, the largest
    pointwise increase in the normalised put price (units of D*F) and the mass
    that had to move.
    """
    Ps = [put_curve_on_grid(grid, q) for q in qs]
    out_P, rep = [], []
    run = Ps[0].copy()
    out_P.append(run.copy())
    rep.append(dict(index=0, max_put_increase=0.0, max_increase_kappa=float(grid[0]),
                    total_variation=0.0))
    for i in range(1, len(Ps)):
        new = np.maximum(run, Ps[i])
        d = new - Ps[i]
        j = int(np.argmax(d))
        rep.append(dict(index=i, max_put_increase=float(d.max()),
                        max_increase_kappa=float(grid[j]),
                        total_variation=None))
        run = new
        out_P.append(run.copy())
    qs_new = []
    for i, P in enumerate(out_P):
        qn = measure_from_put_curve(grid, P)
        qn = np.maximum(qn, 0.0)               # kill O(1e-18) negative float dust
        s = qn.sum()
        if s > 0:
            qn = qn / s
        rep[i]["total_variation"] = float(0.5 * np.abs(qn - qs[i]).sum())
        rep[i]["mean_after"] = float(qn @ grid)
        rep[i]["mean_before"] = float(qs[i] @ grid)
        qs_new.append(qn)
    return qs_new, rep


def convex_order_violations(grid, qs, tol=1e-12):
    """(n_violations, worst_gap) over all consecutive pairs, on the grid nodes."""
    Ps = [put_curve_on_grid(grid, q) for q in qs]
    n, worst = 0, 0.0
    for i in range(len(Ps) - 1):
        d = Ps[i + 1] - Ps[i]
        n += int(np.sum(d < -tol))
        worst = min(worst, float(d.min()))
    return n, worst
