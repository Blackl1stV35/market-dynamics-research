"""
Problem 19 applied bridge: the exact CHAIN-COST DECOMPOSITION, which is what
makes a converged real-data bound reachable at all.

Observation (elementary, proved both directions here, and cross-checked against
the full path-space LP in run_chain.py C1):

  Let xi(x_0,...,x_N) = sum_{i=1..N} f_i(x_{i-1}, x_i) be a CHAIN cost, and let
  P(mu) = sup { E^P[xi] : P martingale, P o X_i^{-1} = mu_i }.  Then

        P(mu) = sum_{i=1..N} M_i,       M_i := sup { E^pi[f_i] : pi in Mart(mu_{i-1}, mu_i) },

  where Mart(alpha, beta) is the set of two-marginal MARTINGALE couplings.

  (<=)  For any admissible P, the law of (X_{i-1}, X_i) is a martingale coupling
        of (mu_{i-1}, mu_i) -- E[X_i | X_0..X_{i-1}] = X_{i-1} implies
        E[X_i | X_{i-1}] = X_{i-1} by the tower property -- so
        E^P[f_i] <= M_i, and summing gives P(mu) <= sum_i M_i.
  (>=)  Pick an optimal pi_i for each leg (the feasible set is a nonempty --
        by convex order, Strassen -- compact convex polytope in the discrete
        case, so the sup is attained) and COMPOSE the disintegrations
        pi_i(dx_i | x_{i-1}) into a Markov chain started at mu_0.  Its time-i
        law is mu_i by induction, it is a martingale (Markov + each leg is a
        martingale coupling), and its value is exactly sum_i M_i.

  So the sup is ATTAINED by a Markov martingale, and the N-dimensional LP with
  prod_i n_i variables collapses to N independent LPs with n_{i-1} n_i variables
  each.  The same argument with inf in place of sup gives the lower bound.

This is a computational device, not a new theorem -- the Markov reduction for
chain costs is folklore in the MOT literature.  Its role here is that the full
LP is O(n^4) and visibly NOT converged at the largest n a laptop can reach
(n = 24, 331,776 paths, ~10 min), whereas the decomposed LP runs at n = 400
per leg in seconds and IS converged.  C1 below checks the two agree exactly at
a grid size where both can be run.
"""

import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack


def two_marginal_mot(xa, qa, xb, qb, fmat, maximise=True, martingale=True):
    """
    sup/inf of E^pi[f] over couplings pi of (qa on xa, qb on xb) that satisfy
    the martingale (or supermartingale) constraint  sum_j pi_ij (x_j - x_i) = 0
    (resp. <= 0) for every i with qa_i > 0.

    fmat : (na, nb) payoff matrix.
    """
    na, nb = len(xa), len(xb)
    nv = na * nb
    ii, jj = np.divmod(np.arange(nv), nb)

    row_A = coo_matrix((np.ones(nv), (ii, np.arange(nv))), shape=(na, nv))
    col_A = coo_matrix((np.ones(nv), (jj, np.arange(nv))), shape=(nb, nv))
    drift = coo_matrix((xb[jj] - xa[ii], (ii, np.arange(nv))), shape=(na, nv))

    c = fmat.reshape(-1)
    c = -c if maximise else c.copy()
    if martingale:
        A_eq = vstack([row_A, col_A, drift]).tocsr()
        b_eq = np.concatenate([qa, qb, np.zeros(na)])
        kw = dict(A_eq=A_eq, b_eq=b_eq)
    else:
        A_eq = vstack([row_A, col_A]).tocsr()
        b_eq = np.concatenate([qa, qb])
        kw = dict(A_ub=drift.tocsr(), b_ub=np.zeros(na), A_eq=A_eq, b_eq=b_eq)
    res = linprog(c, bounds=(0, None), method="highs", **kw)
    if not res.success:
        # Round-2 addition.  When two consecutive marginals coincide over a whole
        # interval -- which the round-2 calendar repair produces whenever two
        # closely spaced quoted slices cross inside the bid-ask -- Mart(mu_a, mu_b)
        # is a nonempty but razor-thin face, and HiGHS's PRESOLVE reports it as
        # infeasible.  Re-solving the IDENTICAL model with presolve off returns
        # the correct optimum.  The model is untouched; only the solver path is.
        # (Round 1 never hit this: its four widely spaced monthlies never cross.)
        res = linprog(c, bounds=(0, None), method="highs",
                      options={"presolve": False}, **kw)
    if not res.success:
        return dict(ok=False, status=res.message)
    v = -res.fun if maximise else res.fun
    return dict(ok=True, value=float(v), plan=res.x.reshape(na, nb),
                duals=res.eqlin.marginals if martingale else None)


def chain_bound(grids, margs, leg_payoff, maximise=True, martingale=True, x0=1.0,
                skip_zero_legs=False):
    """
    grids  : [g_1, ..., g_N] state grids at the constrained maturities
    margs  : [q_1, ..., q_N]
    leg_payoff(i, xa, xb) -> (len(xa), len(xb)) payoff matrix for leg i (1-based)
    Time 0 is the single atom x0 with unit mass.
    """
    total, legs = 0.0, []
    xa, qa = np.array([x0]), np.array([1.0])
    t0 = time.time()
    for i in range(len(grids)):
        xb, qb = grids[i], margs[i]
        f = leg_payoff(i + 1, xa, xb)
        if skip_zero_legs and not np.any(f):
            # An identically-zero leg contributes 0 under EVERY feasible coupling, and
            # feasibility of each leg is established independently by the convex-order
            # check (Strassen).  Solving its LP would only re-verify feasibility.
            legs.append(dict(leg=i + 1, value=0.0, na=len(xa), nb=len(xb), skipped=True))
            xa, qa = xb, qb
            continue
        r = two_marginal_mot(xa, qa, xb, qb, f, maximise=maximise, martingale=martingale)
        if not r["ok"]:
            return dict(ok=False, status=r["status"], leg=i + 1)
        total += r["value"]
        legs.append(dict(leg=i + 1, value=r["value"], na=len(xa), nb=len(xb)))
        xa, qa = xb, qb
    return dict(ok=True, value=float(total), legs=legs, wall=time.time() - t0)


def cliquet_leg(F, cap, floor):
    """leg_payoff for the locally capped/floored cliquet, in normalised units."""
    def f(i, xa, xb):
        R = (xb[None, :] * F[i]) / (xa[:, None] * F[i - 1]) - 1.0
        return np.minimum(cap, np.maximum(floor, R))
    return f


def forward_start_leg(F, i_leg, k):
    """(S_{T_i}/S_{T_{i-1}} - k)^+ on leg i_leg, zero on all other legs."""
    def f(i, xa, xb):
        if i != i_leg:
            return np.zeros((len(xa), len(xb)))
        R = (xb[None, :] * F[i]) / (xa[:, None] * F[i - 1])
        return np.maximum(R - k, 0.0)
    return f
