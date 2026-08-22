"""
Problem 19, attempt 1 -- discrete LP exploration for full-marginals supermartingale
optimal transport (SMOT).

Three experiments on a finite path space (states S, times 0..N), all exact LPs:

  E1 (reduction, Theorem 5.3 in microcosm): value P(T_n) of the SMOT problem with
     marginal constraints on nested grids T_1 c T_2 c ... c T_full is nonincreasing
     and converges to (here: hits) the full-marginals value.

  E2 (first duality / dual structure, Theorem 6.4 in microcosm): LP strong duality
     holds (P = D to machine precision -- sanity, LP duality is exact), and the dual
     multipliers on the supermartingale INEQUALITY constraints are nonnegative:
     the discrete shadow of the sign-constrained ("no short-selling") dynamic hedge
     H >= 0 in BDN's continuous-time dual.

  E3 (escaping mass, Example 3.2 in microcosm): with constraints only at {0, N},
     the maximal upper tail E[(X_mid - R)^+] over SUPERMARTINGALE plans strictly
     exceeds the martingale ceiling mu_N((x-R)^+) that dominates every MARTINGALE
     plan -- the quantitative failure of two-sided uniform integrability that
     forces the one-sided truncation argument of Theorem 4.3.

Everything is written as one sparse LP per value:  maximize c'p  s.t.
  - p >= 0, sum p = 1  (path measure)
  - marginal constraints at constrained times (equalities)
  - supermartingale constraints: for every prefix history h = (x_0..x_j), j < N:
        sum_{paths extending h} p(path) * (x_{j+1} - x_j) <= 0
    (for the martingale variant: equality).

Deterministic, no seeds needed. Runtime ~ a few seconds.
"""

import itertools
import json
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix


# ----------------------------------------------------------------------------- setup
N = 6                       # times 0..6
STATES = [-2, -1, 0, 1]     # small state space; 4^7 = 16384 paths
NS = len(STATES)
PATHS = list(itertools.product(range(NS), repeat=N + 1))
NP_ = len(PATHS)
SVAL = np.array(STATES, dtype=float)

# Reference supermartingale (defines the marginal family mu_t, guaranteeing a PCOCD
# and a nonempty constraint set): from interior x: up 0.25 / down 0.35 / stay 0.40
# (drift -0.10 <= 0); at top (x=1): stay 0.65 / down 0.35 (drift -0.35 <= 0);
# at bottom (x=-2): absorbing (drift 0).  Start at x=0.
TRANS = np.zeros((NS, NS))
for i, x in enumerate(STATES):
    if x == -2:
        TRANS[i, i] = 1.0
    elif x == 1:
        TRANS[i, i] = 0.65
        TRANS[i, i - 1] = 0.35
    else:
        TRANS[i, i + 1] = 0.25
        TRANS[i, i - 1] = 0.35
        TRANS[i, i] = 0.40
assert np.allclose(TRANS.sum(axis=1), 1.0)
# drift check
for i in range(NS):
    drift = float(TRANS[i] @ SVAL - SVAL[i])
    assert drift <= 1e-12, (STATES[i], drift)

MARG = np.zeros((N + 1, NS))
MARG[0, STATES.index(0)] = 1.0
for t in range(1, N + 1):
    MARG[t] = MARG[t - 1] @ TRANS

# cd-order sanity of the marginal family: for phi convex nonincreasing (puts),
# t |-> mu_t(phi) must be nondecreasing.
for K in np.linspace(-2.5, 1.5, 9):
    puts = np.maximum(K - SVAL, 0.0)
    vals = MARG @ puts
    assert np.all(np.diff(vals) >= -1e-12), (K, vals)

# bounded path-dependent cost: running average (genuinely path-dependent) + terminal
PATH_STATES = np.array(PATHS)                       # (NP_, N+1) indices
PATH_VALS = SVAL[PATH_STATES]                       # (NP_, N+1) values
COST = np.tanh(PATH_VALS.mean(axis=1)) + 0.4 * np.exp(-((PATH_VALS[:, -1] + 1.0) ** 2))


# ------------------------------------------------------------------- LP construction
def build_lp(constrained_times, martingale=False, cost=None):
    """Rows: [marginal equalities] + [mass] as A_eq; supermartingale prefix rows as
    A_ub (or folded into A_eq when martingale=True). Returns linprog result."""
    cost = COST if cost is None else cost

    eq_rows, eq_rhs = [], []
    # marginal equalities (skip one redundant state per time via mass row; keep all,
    # HiGHS handles redundancy)
    for t in constrained_times:
        for s in range(NS):
            eq_rows.append(("marg", t, s))
            eq_rhs.append(MARG[t, s])
    eq_rows.append(("mass",))
    eq_rhs.append(1.0)

    # prefix drift rows
    prefix_rows = []
    for j in range(N):
        for h in itertools.product(range(NS), repeat=j + 1):
            prefix_rows.append(h)

    n_eq = len(eq_rows)
    n_ub = len(prefix_rows)
    A_eq = lil_matrix((n_eq, NP_))
    A_ub = lil_matrix((n_ub, NP_))

    # index maps
    marg_index = {}
    for r, row in enumerate(eq_rows):
        if row[0] == "marg":
            marg_index[(row[1], row[2])] = r
    mass_row = n_eq - 1
    prefix_index = {h: r for r, h in enumerate(prefix_rows)}

    for p_idx, path in enumerate(PATHS):
        A_eq[mass_row, p_idx] = 1.0
        for t in constrained_times:
            A_eq[marg_index[(t, path[t])], p_idx] += 1.0
        for j in range(N):
            h = path[: j + 1]
            A_ub[prefix_index[h], p_idx] += SVAL[path[j + 1]] - SVAL[path[j]]

    kw = dict(
        c=-cost,  # maximize
        A_eq=A_eq.tocsr(),
        b_eq=np.array(eq_rhs),
        bounds=(0, None),
        method="highs",
    )
    if martingale:
        # fold drift rows into equalities
        from scipy.sparse import vstack

        kw["A_eq"] = vstack([kw["A_eq"], A_ub.tocsr()])
        kw["b_eq"] = np.concatenate([kw["b_eq"], np.zeros(n_ub)])
    else:
        kw["A_ub"] = A_ub.tocsr()
        kw["b_ub"] = np.zeros(n_ub)
    res = linprog(**kw)
    assert res.status == 0, res.message
    return res, n_ub


# ------------------------------------------------------------------------ experiments
def main():
    t0 = time.time()
    out = {"config": {"N": N, "states": STATES, "n_paths": NP_}}

    # E1: nested grids
    grids = [
        [0, 6],
        [0, 3, 6],
        [0, 2, 3, 5, 6],
        [0, 1, 2, 3, 4, 5, 6],
    ]
    e1 = []
    for g in grids:
        res, _ = build_lp(g)
        e1.append({"grid": g, "value": -res.fun})
    vals = [row["value"] for row in e1]
    out["E1_reduction"] = {
        "rows": e1,
        "monotone_nonincreasing": bool(all(vals[i] >= vals[i + 1] - 1e-9 for i in range(len(vals) - 1))),
        "gap_full_vs_coarsest": vals[0] - vals[-1],
    }

    # E2: duality + sign structure on the FULL grid
    res, n_ub = build_lp(grids[-1])
    # HiGHS marginals: res.ineqlin.marginals are duals for A_ub x <= b_ub (<= 0 for max
    # problems in scipy's sign convention on the minimized -c'p; we check the sign that
    # certifies dual feasibility for the SUPERMARTINGALE rows and reconstruct the dual
    # objective).
    ineq_duals = res.ineqlin.marginals  # shape (n_ub,)
    # Reconstruct dual value: for min c'x, A_eq x = b, A_ub x <= b_ub, x >= 0,
    # dual value = b_eq'y_eq + b_ub'y_ub. b_ub = 0, so dual value = b_eq'y_eq.
    dual_val = float(np.dot(res.eqlin.marginals, build_beq(grids[-1])))
    out["E2_duality"] = {
        "primal": -res.fun,
        "dual_from_multipliers": -dual_val,
        "abs_gap": abs(-res.fun - (-dual_val)),
        # scipy sign convention: for the minimization, y_ub <= 0; the SMOT hedge ratio
        # is H = -y_ub >= 0. We report the certified sign.
        "ineq_dual_max": float(ineq_duals.max()),
        "ineq_dual_min": float(ineq_duals.min()),
        "n_active_smg_constraints": int((np.abs(ineq_duals) > 1e-9).sum()),
        "n_smg_constraints": int(n_ub),
        "sign_constraint_H_nonneg_ok": bool(ineq_duals.max() <= 1e-9),
    }

    # E3: escaping mass at an unconstrained midpoint (constraints only at {0, N})
    # For martingales, (X_t - R)^+ is a submartingale, so E[(X_mid - R)^+] <=
    # mu_N((x-R)^+) for EVERY martingale with terminal law mu_N (no initial
    # constraint needed).  A martingale run with {0, N} constraints would be
    # infeasible here (the means differ), so the martingale LP is constrained at
    # {N} only -- the ceiling still applies to it, and the supermartingale run
    # (constrained at {0, N}, strictly harder) should nevertheless EXCEED it.
    R = 0.5
    mid = 3
    tail_cost = np.maximum(PATH_VALS[:, mid] - R, 0.0)
    res_s, _ = build_lp([0, 6], cost=tail_cost)
    res_m, _ = build_lp([6], martingale=True, cost=tail_cost)
    mart_ceiling = float(MARG[6] @ np.maximum(SVAL - R, 0.0))
    out["E3_escaping_mass"] = {
        "R": R,
        "mid_time": mid,
        "supermartingale_max_tail_constrained_0_and_N": -res_s.fun,
        "martingale_max_tail_constrained_N_only": -res_m.fun,
        "martingale_ceiling_muN": mart_ceiling,
        "martingale_respects_ceiling": bool(-res_m.fun <= mart_ceiling + 1e-9),
        "supermartingale_exceeds_ceiling": bool(-res_s.fun > mart_ceiling + 1e-6),
        "excess": -res_s.fun - mart_ceiling,
    }

    out["wall_time_sec"] = time.time() - t0
    with open("research/problem19_mot_duality/results/p19_lp_results.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


def build_beq(constrained_times):
    rhs = []
    for t in constrained_times:
        for s in range(NS):
            rhs.append(MARG[t, s])
    rhs.append(1.0)
    return np.array(rhs)


if __name__ == "__main__":
    main()
