"""
Problem 19, attempt 2 -- discrete LP tests of the SECOND (pathwise, semi-static)
duality layer for supermartingale optimal transport (SMOT).

Setting: nonnegative discrete paths x_0 = 1, x_1, ..., x_N with values in a finite
grid STATES subset of R_+.  This is the discrete shadow of Guo-Tan-Touzi's
Omega_+ = {omega in D([0,1],R): omega_0 = 1, omega_t >= 0}.

Experiments (all exact LPs, HiGHS; deterministic, no seeds):

  E4  (pathwise duality + admissibility class).  Solve the semi-static robust
      superhedging LP
          minimize   z + sum_t mu_t(lambda_t)
          over       z in R, lambda_t : STATES -> R,  H_{j,h} >= 0 (adapted)
          s.t.       z + sum_t lambda_t(x_t) + sum_j H_{j,x_{0..j}}(x_{j+1}-x_j)
                     >= xi(x)   for EVERY path x
      and compare with the SMOT primal P(mu) = sup over supermartingale plans.
      Then re-solve with H unconstrained in sign and compare with the MARTINGALE
      transport value.  This certifies that H >= 0 ("no short selling") is exactly
      the admissibility class conjugate to the supermartingale constraint.

  E5  (the one-sided Foellmer-Kramkov penalty -- the round's key analytic device).
      With the trading constraint H in [0,n] the support function of the
      constraint set is n*b^+ (b = drift), so the FK dual penalises only the
      UPWARD drift; with H in [-n,n] it is n|b| and penalises both directions.
      Solve, WITHOUT marginal constraints,
          v_one(n) = max_Q E^Q[xi] - n * sum_h (drift_h(Q))^+
          v_two(n) = max_Q E^Q[xi] - n * sum_h |drift_h(Q)|
      and check v_one(n) decreases to the SUPERmartingale value and v_two(n) to
      the MARTINGALE value.

  E6  (the located obstruction).  GTT's Proposition 4.4 normalises the static
      hedge by lambda -> lambda - L(1 + x), which is free for martingales because
      E^P[X_t] = X_0 for every model.  For supermartingales the same move costs
      L * sum_i (1 - m_i), m_i := mu_{t_i}(x).  E6 reports both sides.

  E7  (long-only pathwise Doob inequality).  Cheapest LONG-ONLY (H >= 0)
      superhedge of 1_{max_t x_t >= R}, compared with the analytic bound 1/R
      (= X_0/R) that replaces GTT's Brown-Hobson-Rogers inequality (whose hedge
      is SHORT and hence inadmissible for supermartingales).
"""

import itertools
import json
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix, vstack

# ----------------------------------------------------------------------- setup
N = 4                                     # times 0..4
STATES = [0.0, 0.5, 1.0, 1.5, 2.0]        # nonnegative uniform grid
NS = len(STATES)
SVAL = np.array(STATES, dtype=float)
I0 = STATES.index(1.0)                    # X_0 = 1 (GTT normalisation omega_0 = 1)

# paths with x_0 = 1 fixed
PATHS = [(I0,) + tail for tail in itertools.product(range(NS), repeat=N)]
NP_ = len(PATHS)
PATH_IDX = np.array(PATHS)
PATH_VALS = SVAL[PATH_IDX]                # (NP_, N+1)

# reference nonnegative supermartingale (defines the marginal family mu):
# from state v, move down one grid point w.p. 0.30, up one w.p. 0.20, stay 0.50;
# 0.0 is absorbing, top state cannot move up (redistributed to "stay").
TRANS = np.zeros((NS, NS))
for i in range(NS):
    if i == 0:
        TRANS[i, i] = 1.0
    elif i == NS - 1:
        TRANS[i, i - 1] = 0.30
        TRANS[i, i] = 0.70
    else:
        TRANS[i, i - 1] = 0.30
        TRANS[i, i + 1] = 0.20
        TRANS[i, i] = 0.50
assert np.allclose(TRANS.sum(axis=1), 1.0)
for i in range(NS):
    assert TRANS[i] @ SVAL - SVAL[i] <= 1e-12, i     # drift <= 0 at every state

MARG = np.zeros((N + 1, NS))
MARG[0, I0] = 1.0
for t in range(1, N + 1):
    MARG[t] = MARG[t - 1] @ TRANS
MEANS = MARG @ SVAL                        # m_t = mu_t(x), nonincreasing, <= 1

# convex-decreasing (PCOCD) sanity check: t -> mu_t(phi) nondecreasing for puts
for K in np.linspace(-0.5, 3.0, 15):
    vals = MARG @ np.maximum(K - SVAL, 0.0)
    assert np.all(np.diff(vals) >= -1e-12), (K, vals)

# bounded path-dependent cost, in [0, 1]
COST = 0.5 * np.tanh(PATH_VALS.mean(axis=1)) + 0.5 * np.exp(
    -4.0 * (PATH_VALS.max(axis=1) - 1.5) ** 2
)
COST = (COST - COST.min()) / (COST.max() - COST.min())     # normalise to [0,1]

# prefix (history) enumeration: h = (x_0,...,x_j), j = 0..N-1
PREFIXES = []
for j in range(N):
    for tail in itertools.product(range(NS), repeat=j):
        PREFIXES.append((I0,) + tail)
PREF_IDX = {h: r for r, h in enumerate(PREFIXES)}
NPREF = len(PREFIXES)

# drift matrix: DRIFT[r, p] = (x_{j+1} - x_j) if path p extends prefix r, else 0
DRIFT = lil_matrix((NPREF, NP_))
for p, path in enumerate(PATHS):
    for j in range(N):
        DRIFT[PREF_IDX[path[: j + 1]], p] += SVAL[path[j + 1]] - SVAL[path[j]]
DRIFT = DRIFT.tocsr()


# ------------------------------------------------------------------ LP helpers
def primal_smot(constrained_times, martingale=False, cost=None):
    """sup E[cost] over (super)martingale plans with the given marginals."""
    cost = COST if cost is None else cost
    rows, rhs = [], []
    A = lil_matrix((len(constrained_times) * NS + 1, NP_))
    r = 0
    for t in constrained_times:
        for s in range(NS):
            for p, path in enumerate(PATHS):
                if path[t] == s:
                    A[r, p] = 1.0
            rhs.append(MARG[t, s])
            rows.append(("marg", t, s))
            r += 1
    A[r, :] = 1.0
    rhs.append(1.0)
    kw = dict(c=-cost, A_eq=A.tocsr(), b_eq=np.array(rhs), bounds=(0, None),
              method="highs")
    if martingale:
        kw["A_eq"] = vstack([kw["A_eq"], DRIFT])
        kw["b_eq"] = np.concatenate([kw["b_eq"], np.zeros(NPREF)])
    else:
        kw["A_ub"] = DRIFT
        kw["b_ub"] = np.zeros(NPREF)
    res = linprog(**kw)
    assert res.status == 0, res.message
    return -res.fun, res


def hedge_lp(constrained_times, h_nonneg=True, cost=None, use_static=True):
    """Pathwise semi-static superhedging LP.  Variables [z, lambda, H]."""
    cost = COST if cost is None else cost
    nlam = len(constrained_times) * NS if use_static else 0
    nvar = 1 + nlam + NPREF
    lam_col = {}
    if use_static:
        c = 1
        for t in constrained_times:
            for s in range(NS):
                lam_col[(t, s)] = c
                c += 1
    A = lil_matrix((NP_, nvar))
    for p, path in enumerate(PATHS):
        A[p, 0] = -1.0
        if use_static:
            for t in constrained_times:
                A[p, lam_col[(t, path[t])]] -= 1.0
    Hblock = (-DRIFT.T).tocsr()
    A = vstack([A.tocsr()])
    # append H block columns
    A = A.tolil()
    Hd = Hblock.toarray()
    A[:, 1 + nlam:] = Hd
    obj = np.zeros(nvar)
    obj[0] = 1.0
    if use_static:
        for t in constrained_times:
            for s in range(NS):
                obj[lam_col[(t, s)]] = MARG[t, s]
    bounds = [(None, None)] * (1 + nlam) + (
        [(0, None)] * NPREF if h_nonneg else [(None, None)] * NPREF
    )
    res = linprog(c=obj, A_ub=A.tocsr(), b_ub=-cost, bounds=bounds, method="highs")
    assert res.status == 0, res.message
    return res.fun, res


def fk_penalised(n, two_sided=False, cost=None):
    """max_Q E^Q[cost] - n * sum_h pen_h,  pen = (drift)^+  or  |drift|."""
    cost = COST if cost is None else cost
    nvar = NP_ + NPREF
    obj = np.concatenate([-cost, n * np.ones(NPREF)])
    # DRIFT p - u <= 0
    Aub = lil_matrix((NPREF * (2 if two_sided else 1), nvar))
    Aub[:NPREF, :NP_] = DRIFT
    Aub[:NPREF, NP_:] = -np.eye(NPREF)
    if two_sided:
        Aub[NPREF:, :NP_] = -DRIFT
        Aub[NPREF:, NP_:] = -np.eye(NPREF)
    bub = np.zeros(Aub.shape[0])
    Aeq = lil_matrix((1, nvar))
    Aeq[0, :NP_] = 1.0
    res = linprog(c=obj, A_ub=Aub.tocsr(), b_ub=bub, A_eq=Aeq.tocsr(),
                  b_eq=np.array([1.0]), bounds=(0, None), method="highs")
    assert res.status == 0, res.message
    return -res.fun


# ------------------------------------------------------------------ experiments
# discriminating bounded cost for E5 (rewards BOTH drifting down and spiking up,
# so neither the martingale nor the extreme-supermartingale corner is trivial)
COST_FK = 0.55 * np.exp(-1.5 * PATH_VALS.mean(axis=1)) + 0.45 * np.exp(
    -6.0 * (PATH_VALS.max(axis=1) - 1.5) ** 2
)
COST_FK = (COST_FK - COST_FK.min()) / (COST_FK.max() - COST_FK.min())


def main():
    t0 = time.time()
    out = {"config": {"N": N, "states": STATES, "x0": 1.0, "n_paths": NP_,
                      "n_prefixes": NPREF, "means_mu_t": MEANS.tolist()}}
    CT = list(range(N + 1))

    # ---- E4: pathwise semi-static duality, and the role of H >= 0
    P_s, res_p = primal_smot(CT)
    D3_s, res_d = hedge_lp(CT, h_nonneg=True)
    H_opt = res_d.x[1 + len(CT) * NS:]
    try:
        D3_free, _ = hedge_lp(CT, h_nonneg=False)
        free_status = "finite"
    except AssertionError as e:
        D3_free, free_status = None, str(e).split("(")[0].strip()
    out["E4_pathwise_duality"] = {
        "primal_P_s": P_s,
        "pathwise_semistatic_D3_s": D3_s,
        "abs_gap": abs(P_s - D3_s),
        "H_min": float(H_opt.min()),
        "H_max": float(H_opt.max()),
        "n_active_H": int((H_opt > 1e-9).sum()),
        "n_H": int(NPREF),
        "D3_with_unconstrained_H": D3_free,
        "D3_with_unconstrained_H_status": free_status,
        "comment": ("H >= 0 is exactly conjugate to the supermartingale drift "
                    "constraint; dropping it makes the hedging LP unbounded "
                    "below because its dual (martingale transport with these "
                    "marginals) is infeasible."),
    }

    # ---- E5: one-sided vs two-sided Foellmer-Kramkov penalty (no marginals)
    sup_all = float(COST_FK.max())
    sup_smg = primal_smot([0], cost=COST_FK)[0]
    sup_mart = primal_smot([0], martingale=True, cost=COST_FK)[0]
    rows = []
    for n in [0.0, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 8.0]:
        rows.append({"n": n,
                     "one_sided": fk_penalised(n, cost=COST_FK),
                     "two_sided": fk_penalised(n, two_sided=True, cost=COST_FK)})
    out["E5_one_sided_FK_penalty"] = {
        "sup_over_all_measures": sup_all,
        "sup_over_supermartingales": sup_smg,
        "sup_over_martingales": sup_mart,
        "rows": rows,
        "one_sided_limit_matches_supermartingale":
            bool(abs(rows[-1]["one_sided"] - sup_smg) < 1e-9),
        "two_sided_limit_matches_martingale":
            bool(abs(rows[-1]["two_sided"] - sup_mart) < 1e-9),
    }

    # ---- E6: the located obstruction (GTT Prop. 4.4 has no SMOT analogue)
    e6 = []
    for t in range(N + 1):
        lin = PATH_VALS[:, t].copy()
        sup_lin = primal_smot([0], cost=lin)[0]      # sup_{P in S_+} E^P[X_t]
        e6.append({"t": t, "sup_over_S_plus_E_Xt": sup_lin,
                   "mu_t_mean": float(MEANS[t]),
                   "gap_per_unit_L": sup_lin - float(MEANS[t])})
    out["E6_lambda_normalisation_obstruction"] = {
        "rows": e6,
        "total_gap_per_unit_L": float(sum(r["gap_per_unit_L"] for r in e6)),
        "comment": ("For martingales sup_P E^P[X_t] = X_0 = mu_t(x) so GTT's "
                    "normalisation lambda -> lambda - L(1+x) is free; here the "
                    "same move costs L * sum_t (1 - m_t) > 0."),
    }

    # ---- E7: long-only pathwise Doob maximal inequality
    e7 = []
    for R in [1.5, 2.0]:
        payoff = (PATH_VALS.max(axis=1) >= R - 1e-12).astype(float)
        z_only, _ = hedge_lp([0], h_nonneg=True, cost=payoff, use_static=False)
        sup_prob = primal_smot([0], cost=payoff)[0]
        e7.append({"R": R, "cheapest_long_only_superhedge": z_only,
                   "analytic_bound_x0_over_R": 1.0 / R,
                   "sup_over_S_plus_P_max_ge_R": sup_prob,
                   "bound_respected": bool(z_only <= 1.0 / R + 1e-9)})
    out["E7_long_only_doob"] = {"rows": e7,
                                "comment": ("replaces GTT's Brown-Hobson-Rogers "
                                            "reduction, whose hedge is SHORT and "
                                            "therefore inadmissible here.")}

    out["wall_time_sec"] = time.time() - t0
    with open("research/problem19_mot_duality/results/p19_pathwise_results.json",
              "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
