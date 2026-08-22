"""
Problem 19 applied bridge, ROUND 2: the CALENDAR-REFINEMENT LP -- the test that
isolates calendar density as INFORMATION rather than as product redesign.

The weekly-legged cliquet of run_weekly_bound.py changes two things at once: the
gaps between quoted maturities shrink, but the product itself gains legs (and
each new leg's cap sits at a different multiple of that leg's own standard
deviation).  Any width comparison across those calendars is therefore confounded.

This module removes the confound.  Fix the PRODUCT completely -- round 1's own
payoff, monitored at round 1's own dates -- and add the intervening weekly
maturities purely as extra MARGINAL CONSTRAINTS.  If round 1's diagnosis ("the
lever is quoting density along the calendar", 10(d)) is right, the band must
narrow; nothing else about the problem has moved.

--------------------------------------------------------------------------------
The reduction that makes it computable
--------------------------------------------------------------------------------
Block decomposition still applies.  For a chain cost xi = sum_i f_i(X_{T_{i-1}},
X_{T_i}) whose monitoring dates T_0 < ... < T_N are a SUBSET of the constrained
maturities, group the constrained maturities into consecutive blocks with the
monitoring dates as block endpoints.  Then

      P(mu) = sum_i M_i,   M_i = sup{ E[f_i(X_{T_{i-1}}, X_{T_i})] : martingale
                                      carrying every constrained marginal in block i },

by exactly round 1's argument (p19b_chain.py): (<=) restriction of an admissible
P to block i's times is admissible for block i; (>=) disintegrate each block's
optimiser at its own initial value and compose the blocks into a Markov chain of
BLOCKS, whose time-t laws are the prescribed marginals by induction.

Within a block with times t_0 < t_1 < ... < t_m and cost f(x_{t_0}, x_{t_m}), the
optimiser may be taken MARKOV IN THE PAIR (X_{t_0}, X_{t_j}).  Given any
admissible P, the pair-Markov chain built from the kernels
K_j((u,x), dy) = P(X_{t_{j+1}} in dy | X_{t_0}=u, X_{t_j}=x) reproduces the joint
law of (X_{t_0}, X_{t_j}) for every j (induction), hence every prescribed
marginal; it is a martingale because E[X_{t_{j+1}} | X_{t_0}, X_{t_j}] = X_{t_j}
by the tower property; and it has the same cost, since the cost only reads
(X_{t_0}, X_{t_m}).  So the LP over pair-transition masses

      z_j(u, x, y) = P(X_{t_0}=u, X_{t_j}=x, X_{t_{j+1}}=y),   j = 0..m-1

is EXACT, not a relaxation, and costs (m-1) n^3 + n^2 variables instead of the
n^{m+1} of the literal path-space formulation.  (At m = 1 it degenerates to round
1's two-marginal martingale LP, which is the built-in consistency check.)
"""

import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack


def refined_block(grid, margs, fmat, maximise=True):
    """
    sup / inf of E[f(X_0, X_m)] over martingales on a common `grid` carrying the
    marginals `margs` = [nu_0, nu_1, ..., nu_m] in order.

    grid  : (n,) common state grid
    margs : list of m+1 discrete marginals on `grid`
    fmat  : (n, n) payoff matrix f(x_0, x_m)
    """
    t0 = time.time()
    n = len(grid)
    m = len(margs) - 1
    if m < 1:
        raise ValueError("need at least two marginals")
    n2, n3 = n * n, n * n * n
    off = [0] + [n2 + (j - 1) * n3 for j in range(1, m)]
    nvar = n2 + max(m - 1, 0) * n3

    idx2 = np.arange(n2)
    A2, B2 = np.divmod(idx2, n)
    if m > 1:
        idx3 = np.arange(n3)
        A3 = idx3 // n2
        B3 = (idx3 // n) % n
        C3 = idx3 % n

    rows, rhs = [], []

    def add(rmat, b):
        rows.append(rmat)
        rhs.append(b)

    # ---- R1: time-0 marginal, and R2: the first martingale step -------------
    add(coo_matrix((np.ones(n2), (A2, idx2)), shape=(n, nvar)), margs[0])
    add(coo_matrix((grid[B2] - grid[A2], (A2, idx2)), shape=(n, nvar)), np.zeros(n))

    # ---- R3: the marginal at every later constrained time -------------------
    add(coo_matrix((np.ones(n2), (B2, idx2)), shape=(n, nvar)), margs[1])
    for j in range(1, m):
        add(coo_matrix((np.ones(n3), (C3, off[j] + idx3)), shape=(n, nvar)), margs[j + 1])

    # ---- R4: consistency, R5: martingale, for every later step --------------
    for j in range(1, m):
        r_out = A3 * n + B3
        M = coo_matrix((np.ones(n3), (r_out, off[j] + idx3)), shape=(n2, nvar))
        if j == 1:
            P = coo_matrix((-np.ones(n2), (idx2, idx2)), shape=(n2, nvar))
        else:
            P = coo_matrix((-np.ones(n3), (A3 * n + C3, off[j - 1] + idx3)),
                           shape=(n2, nvar))
        add((M + P).tocoo(), np.zeros(n2))
        add(coo_matrix((grid[C3] - grid[B3], (r_out, off[j] + idx3)), shape=(n2, nvar)),
            np.zeros(n2))

    A_eq = vstack(rows).tocsr()
    b_eq = np.concatenate(rhs)

    c = np.zeros(nvar)
    if m == 1:
        c[:n2] = fmat.reshape(-1)
    else:
        c[off[m - 1]:off[m - 1] + n3] = fmat[A3, C3]
    obj = -c if maximise else c
    res = linprog(obj, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    if not res.success:
        # same degenerate-face presolve issue as p19b_chain.two_marginal_mot
        res = linprog(obj, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs",
                      options={"presolve": False})
    if not res.success:
        return dict(ok=False, status=res.message, nvar=nvar, nrow=A_eq.shape[0],
                    wall=time.time() - t0)
    v = -res.fun if maximise else res.fun
    return dict(ok=True, value=float(v), nvar=nvar, nrow=int(A_eq.shape[0]),
                nnz=int(A_eq.nnz), wall=time.time() - t0, x=res.x)


def cliquet_block_payoff(grid, F_start, F_end, cap, floor):
    """f(x_start, x_end) = min(cap, max(floor, (x_end F_end)/(x_start F_start) - 1))."""
    R = (grid[None, :] * F_end) / (grid[:, None] * F_start) - 1.0
    return np.minimum(cap, np.maximum(floor, R))


def forward_start_block_payoff(grid, F_start, F_end, k):
    """f(x_start, x_end) = (S_end/S_start - k)^+."""
    R = (grid[None, :] * F_end) / (grid[:, None] * F_start)
    return np.maximum(R - k, 0.0)
