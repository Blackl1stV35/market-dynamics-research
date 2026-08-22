"""
Problem 19 applied bridge, step 4: the semi-static superhedging duality LP,
adapted from research/problem19_mot_duality/p19_growth_lp.py (attempt 7's
chain-cost machinery) to consume REAL extracted marginals.

Differences from the research version:
  * per-time state sets (the t=0 marginal is a single atom, so the path space is
    prod_i n_i rather than n^N);
  * COO assembly instead of lil_matrix (the research version's 6x6x6 toys do not
    need it; 20^4 = 160k paths do);
  * both cones: K = {0} (martingale -- the economically correct cone for a
    forward-normalised equity index) and K = R_- (supermartingale -- the default
    cone of attempts 1-7, and the one the SPX/VIX mixed-cone extension needs).

Primal   P(mu) = sup { E^P[xi] : P o X_i^{-1} = mu_i, X a (super)martingale }
Dual   D3s(mu) = inf { z + sum_i mu_i(lambda_i) :
                       z + sum_i lambda_i(x_i) + sum_j H_j(x_1..x_j)(x_{j+1}-x_j)
                       >= xi(x)  for EVERY path x },  H_j >= 0 for the
                       supermartingale cone, H_j free for the martingale cone.
"""

import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack


# ------------------------------------------------------------- path machinery
def path_index_arrays(sizes):
    """
    sizes = [n_1, ..., n_N] (time 0 is the single atom and is implicit).
    Returns a list of N integer arrays of length prod(sizes), giving the state
    index at each time along every path, in lexicographic path order.
    """
    N = int(np.prod(sizes))
    out = []
    rep = N
    for n in sizes:
        rep //= n
        blk = np.repeat(np.arange(n), rep)
        out.append(np.tile(blk, N // (n * rep)))
    return out


def prefix_flat(idx, sizes, j):
    """Flat index of the prefix (x_1..x_j) for every path; j = 0 gives all zeros."""
    N = len(idx[0]) if idx else 1
    f = np.zeros(N, dtype=np.int64)
    for a in range(j):
        f = f * sizes[a] + idx[a]
    return f


def build_drift_rows(states, sizes, idx, x0=1.0):
    """
    COO pieces of the conditional-drift constraint matrix.
    Row block j (j = 0..N-1) has prod(sizes[:j]) rows, one per history prefix.
    Entry = x_{j+1} - x_j for the path's own states.
    """
    N = int(np.prod(sizes))
    rows, cols, vals = [], [], []
    offset, offsets = 0, []
    for j in range(len(sizes)):
        nrow = int(np.prod(sizes[:j])) if j > 0 else 1
        offsets.append(offset)
        pf = prefix_flat(idx, sizes, j)
        xj = x0 * np.ones(N) if j == 0 else states[j - 1][idx[j - 1]]
        xj1 = states[j][idx[j]]
        rows.append(offset + pf)
        cols.append(np.arange(N))
        vals.append(xj1 - xj)
        offset += nrow
    A = coo_matrix((np.concatenate(vals),
                    (np.concatenate(rows), np.concatenate(cols))),
                   shape=(offset, N)).tocsr()
    return A, offsets, offset


def build_marginal_rows(sizes, idx):
    N = int(np.prod(sizes))
    rows, cols = [], []
    offset, offsets = 0, []
    for j, n in enumerate(sizes):
        offsets.append(offset)
        rows.append(offset + idx[j])
        cols.append(np.arange(N))
        offset += n
    A = coo_matrix((np.ones(sum(len(r) for r in rows)),
                    (np.concatenate(rows), np.concatenate(cols))),
                   shape=(offset, N)).tocsr()
    return A, offsets, offset


# ------------------------------------------------------------------- primal
def mot_primal(states, margs, cost_vec, martingale=True, x0=1.0, verbose=False):
    """
    states : list of N arrays (state values at times 1..N)
    margs  : list of N arrays (probabilities, same shapes)
    cost_vec : length-prod(sizes) array of payoff values in path order
    """
    sizes = [len(s) for s in states]
    N = int(np.prod(sizes))
    idx = path_index_arrays(sizes)
    Ad, _, ndrift = build_drift_rows(states, sizes, idx, x0)
    Am, _, nmarg = build_marginal_rows(sizes, idx)
    ones = coo_matrix((np.ones(N), (np.zeros(N, dtype=np.int64), np.arange(N))),
                      shape=(1, N)).tocsr()

    c = -np.asarray(cost_vec, dtype=float)
    beq = np.concatenate([[1.0], np.concatenate(margs)])
    t0 = time.time()
    if martingale:
        A_eq = vstack([ones, Am, Ad]).tocsr()
        b_eq = np.concatenate([beq, np.zeros(ndrift)])
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    else:
        A_eq = vstack([ones, Am]).tocsr()
        res = linprog(c, A_ub=Ad, b_ub=np.zeros(ndrift), A_eq=A_eq, b_eq=beq,
                      bounds=(0, None), method="highs")
    wall = time.time() - t0
    if not res.success:
        return dict(ok=False, status=res.message, wall=wall, n_paths=N,
                    n_rows=int(ndrift + nmarg + 1))
    return dict(ok=True, value=float(-res.fun), wall=wall, n_paths=N,
                n_rows=int(ndrift + nmarg + 1), plan=res.x, sizes=sizes)


# --------------------------------------------------------------------- dual
def mot_dual(states, margs, cost_vec, martingale=True, x0=1.0):
    """
    Cheapest PATHWISE semi-static superhedge.  Variables [z, lambda_1..lambda_N,
    H_nodes]; H free for the martingale cone, H >= 0 for the supermartingale cone
    (a supermartingale can only be hedged with long positions in the drifting
    asset -- attempt 2's K-admissibility).
    """
    sizes = [len(s) for s in states]
    N = int(np.prod(sizes))
    idx = path_index_arrays(sizes)
    Ad, _, ndrift = build_drift_rows(states, sizes, idx, x0)
    Am, _, nmarg = build_marginal_rows(sizes, idx)

    nvar = 1 + nmarg + ndrift
    c = np.concatenate([[1.0], np.concatenate(margs), np.zeros(ndrift)])
    # rows: -(z + sum lambda + sum H dX) <= -xi
    zcol = coo_matrix((-np.ones(N), (np.arange(N), np.zeros(N, dtype=np.int64))),
                      shape=(N, 1)).tocsr()
    A = vstack([zcol.T, -Am, -Ad]).T.tocsr()
    b = -np.asarray(cost_vec, dtype=float)
    bounds = [(None, None)] * (1 + nmarg) + \
             ([(None, None)] * ndrift if martingale else [(0, None)] * ndrift)
    t0 = time.time()
    res = linprog(c, A_ub=A, b_ub=b, bounds=bounds, method="highs")
    wall = time.time() - t0
    if not res.success:
        return dict(ok=False, status=res.message, wall=wall)
    return dict(ok=True, value=float(res.fun), wall=wall, x=res.x,
                nmarg=nmarg, ndrift=ndrift, sizes=sizes)


# ------------------------------------------------------------------ payoffs
def path_states(states, sizes, x0=1.0):
    """(N, n_times+1) array of the normalised state values along every path."""
    idx = path_index_arrays(sizes)
    cols = [np.full(len(idx[0]), x0)] + [states[j][idx[j]] for j in range(len(sizes))]
    return np.column_stack(cols)


def cliquet_cost(states, F, cap, floor, x0=1.0):
    """
    Locally capped-and-floored cliquet on the REAL index:
        sum_{i=1..N} min(cap, max(floor, S_{T_i}/S_{T_{i-1}} - 1)),
    with S_{T_i} = X_i * F_i and S_{T_0} = F_0 (= spot).  Chain-structured and
    bounded, i.e. inside attempt 7's statically dominated class with the trivial
    dominating portfolio Phi = N*max(|cap|,|floor|).
    """
    sizes = [len(s) for s in states]
    X = path_states(states, sizes, x0)
    S = X * np.asarray(F)[None, :]
    R = S[:, 1:] / S[:, :-1] - 1.0
    return np.minimum(cap, np.maximum(floor, R)).sum(axis=1)


def forward_start_cost(states, F, i0, i1, k, x0=1.0):
    """Forward-start call  (S_{T_{i1}}/S_{T_{i0}} - k)^+  (i0 = 0 means spot)."""
    sizes = [len(s) for s in states]
    X = path_states(states, sizes, x0)
    S = X * np.asarray(F)[None, :]
    return np.maximum(S[:, i1] / S[:, i0] - k, 0.0)


def vanilla_cost(states, i, kappa, x0=1.0, cp="C"):
    """Single-maturity vanilla on the normalised variable: (X_i - kappa)^+ etc."""
    sizes = [len(s) for s in states]
    X = path_states(states, sizes, x0)
    if cp == "C":
        return np.maximum(X[:, i] - kappa, 0.0)
    return np.maximum(kappa - X[:, i], 0.0)
