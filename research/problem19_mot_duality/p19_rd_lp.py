"""
Problem 19, attempt 3 -- the R^d (d >= 2) extension of the SMOT existence +
duality package of attempts 1-2.

Attempt 1 (Remark 6.6) flagged ONE genuinely one-dimensional step in the whole
programme: the "put-sandwich" identification inside its continuum-to-finite
reduction (its Theorem 5.3), which it diagnosed as failing in R^d "via
Cramer-Wold on the nonneg cone".  This script tests, numerically and before the
proofs were written, the repair proposed in attempt 3:

    the correct multi-dimensional analogue of a vanilla put is NOT the basket
    put (K - a.x)^+ with a >= 0, but the WORST-OF put

        h_u(x) := max_j (u^j - x^j)^+ = ( max_j (u^j - x^j) )^+,   u in R^d,

    which is convex, componentwise nonincreasing, nonnegative and 1-Lipschitz
    (hence in the convex-decreasing test cone AND dominated by
    |u| + sum_j (x^j)^-, the only side that stays uniformly integrable for
    supermartingales), and whose expectations over u in Q^d determine the law.

Experiments (deterministic, no seeds; exact LPs via HiGHS where LPs are used):

  R1  Worst-of puts identify a law on a finite d=2 grid: the matrix
      [h_u(x)]_{u,x} has full column rank.

  R2  Basket puts ALSO identify a compactly supported law (full column rank),
      confirming the analyticity sharpening of attempt 3 Prop. 3.2: the
      Cramer-Wold-on-the-cone failure is a genuine TAIL phenomenon and cannot be
      exhibited on a finite grid.

  R3  Basket puts genuinely fail in the continuum: an explicit pair of smooth
      probability densities on R^2 with IDENTICAL basket-put prices for every
      a >= 0 and every strike, separated by a worst-of put.  (Fourier
      construction: theta-hat supported in the mixed-sign quadrants.)

  R4  d=2 SMOT continuum-to-finite reduction in microcosm: P(mu|G) is
      nonincreasing along refining grids.

  R5  d=2 pathwise semi-static superhedging duality P = D1 = D3^s with the
      dynamic hedge H in R^2_+ ("long only in every asset"), and the collapse to
      -infinity when the sign constraint is dropped.

  R6  The long-only pathwise Doob inequality in R^d: cheapest long-only hedge of
      1_{max_t max_j X^j_t >= R} equals d/R, and d/R is attained by a
      supermartingale model (so the union bound is SHARP, not lossy).

  R7  R^d supermartingale Strassen (attempt 3 Prop. 6.1): LP feasibility of a
      one-period supermartingale coupling agrees with the convex-decreasing
      order, tested on random pairs.
"""

import itertools
import json
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix, vstack

RESULTS = {}


# ------------------------------------------------------------------ test cones
def worst_of_put(u, X):
    """h_u(x) = (max_j (u^j - x^j))^+  evaluated on rows of X (n_pts, d)."""
    return np.maximum((u[None, :] - X).max(axis=1), 0.0)


def basket_put(a, K, X):
    """(K - a.x)^+ with a >= 0."""
    return np.maximum(K - X @ a, 0.0)


# --------------------------------------------------- R1/R2: finite-grid ranks
def r1_r2_grid_identification():
    """Rank of the price map lambda -> (lambda(phi))_phi on a finite d=2 grid."""
    g = np.arange(-3.0, 3.01, 1.0)                     # 7 values per coordinate
    X = np.array([[x, y] for x in g for y in g])       # 49 grid points
    n = len(X)

    # worst-of puts with u on a finer rational grid
    us = np.array([[a, b] for a in np.arange(-3.5, 3.6, 0.5)
                   for b in np.arange(-3.5, 3.6, 0.5)])
    M_worst = np.array([worst_of_put(u, X) for u in us])

    # basket puts with a in the nonnegative cone
    phis = np.linspace(0.0, np.pi / 2, 25)
    Ks = np.arange(-6.0, 6.01, 0.25)
    rows = []
    for ph in phis:
        a = np.array([np.cos(ph), np.sin(ph)])
        for K in Ks:
            rows.append(basket_put(a, K, X))
    M_basket = np.array(rows)

    r_worst = int(np.linalg.matrix_rank(M_worst, tol=1e-9))
    r_basket = int(np.linalg.matrix_rank(M_basket, tol=1e-9))
    out = {
        "n_grid_points": n,
        "rank_worst_of_puts": r_worst,
        "rank_basket_puts": r_basket,
        "worst_of_identifies_on_grid": bool(r_worst == n),
        "basket_identifies_on_grid": bool(r_basket == n),
        "n_worst_of_functions": int(M_worst.shape[0]),
        "n_basket_functions": int(M_basket.shape[0]),
    }
    return out


# ------------------------- R3: continuum counterexample for BASKET puts (d = 2)
def r3_basket_counterexample(L=20.0, N=1024, xi0=(8.0, -8.0), rad=7.0):
    """theta = F^{-1}[bump supported in the MIXED-SIGN quadrants].

    theta-hat(xi) = 0 for every xi in R^2_+ u (-R^2_+), so the pushforward of
    theta under x -> a.x is the zero measure for every a >= 0: ALL basket-put
    (indeed all basket-option) prices agree.  theta is real, Schwartz, integrates
    to 0, so lam := theta^+/m and nu := theta^-/m are distinct probability
    densities with all moments finite.
    """
    dx = 2 * L / N
    xs = (np.arange(N) - N // 2) * dx
    freqs = 2 * np.pi * np.fft.fftfreq(N, d=dx)        # fft-ordered
    F1, F2 = np.meshgrid(freqs, freqs, indexing="ij")

    def bump(a1, a2):
        r2 = ((a1 - xi0[0]) ** 2 + (a2 - xi0[1]) ** 2) / rad ** 2
        out = np.zeros_like(a1)
        m = r2 < 1.0
        out[m] = np.exp(-1.0 / (1.0 - r2[m]))
        return out

    hat = bump(F1, F2) + bump(-F1, -F2)                # even => theta real
    theta = np.fft.fftshift(np.real(np.fft.ifft2(hat)))
    imag_leak = float(np.max(np.abs(np.imag(np.fft.ifft2(hat)))))

    X1, X2 = np.meshgrid(xs, xs, indexing="ij")
    X = np.column_stack([X1.ravel(), X2.ravel()])
    th = theta.ravel()
    cell = dx * dx

    mass_pos = float(np.sum(np.maximum(th, 0.0)) * cell)
    mass_neg = float(np.sum(np.maximum(-th, 0.0)) * cell)
    total = float(np.sum(th) * cell)
    l1 = float(np.sum(np.abs(th)) * cell)
    # decay check: |theta| on the outer frame of the box vs its maximum
    frame = max(np.max(np.abs(theta[0, :])), np.max(np.abs(theta[-1, :])),
                np.max(np.abs(theta[:, 0])), np.max(np.abs(theta[:, -1])))

    # normalised probability densities
    m = mass_pos
    signed = th / m                                     # (lam - nu) as a density

    # --- basket puts over the whole nonnegative cone of directions.
    # int (K - a.x)^+ dtheta = K*W(K) - M(K) with W,M the signed cumulative
    # mass/first moment of the projection a.x below K -- computed by sorting.
    worst_basket = 0.0
    Kgrid = np.arange(-30.0, 30.001, 0.25)
    for ph in np.linspace(0.0, np.pi / 2, 31):
        a = np.array([np.cos(ph), np.sin(ph)])
        z = X @ a
        order = np.argsort(z)
        zs = z[order]
        ws = signed[order] * cell
        W = np.concatenate([[0.0], np.cumsum(ws)])
        M = np.concatenate([[0.0], np.cumsum(ws * zs)])
        idx = np.searchsorted(zs, Kgrid, side="left")
        vals = Kgrid * W[idx] - M[idx]
        worst_basket = max(worst_basket, float(np.max(np.abs(vals))))

    # --- worst-of puts
    best_worstof, best_u = 0.0, None
    for u1 in np.arange(-4.0, 4.01, 0.25):
        for u2 in np.arange(-4.0, 4.01, 0.25):
            u = np.array([u1, u2])
            val = float(np.sum(worst_of_put(u, X) * signed) * cell)
            if abs(val) > best_worstof:
                best_worstof, best_u = abs(val), (float(u1), float(u2))

    # first moments of lam and nu (finite <=> Schwartz decay is real)
    lam = np.maximum(signed, 0.0)
    nu = np.maximum(-signed, 0.0)
    absx = np.abs(X).sum(axis=1)
    return {
        "L": L, "N": N, "xi0": list(xi0), "radius": rad,
        "imag_part_leak": imag_leak,
        "theta_total_mass": total,
        "theta_L1": l1,
        "boundary_decay_over_max": float(frame / np.max(np.abs(theta))),
        "lam_mass": float(np.sum(lam) * cell),
        "nu_mass": float(np.sum(nu) * cell),
        "lam_first_moment": float(np.sum(absx * lam) * cell),
        "nu_first_moment": float(np.sum(absx * nu) * cell),
        "max_abs_basket_put_price_difference": worst_basket,
        "max_abs_worst_of_put_price_difference": best_worstof,
        "argmax_u": best_u,
        "separation_ratio": float(best_worstof / max(worst_basket, 1e-300)),
    }


# ------------------------------------------- d = 2 discrete path-space toolkit
class Tree2D:
    """Discrete R^2-valued path space: times 0..N, each coordinate on grid A,
    joint state space A x A, x_0 = (1,1) fixed (the GTT normalisation)."""

    def __init__(self, A, N, s0_val=(1.0, 1.0)):
        self.A = np.asarray(A, dtype=float)
        self.na = len(A)
        self.N = N
        self.ns = self.na * self.na
        self.SV = np.array([[self.A[i], self.A[j]]
                            for i in range(self.na) for j in range(self.na)])
        self.s0 = int(np.argmin(np.abs(self.SV - np.array(s0_val)).sum(axis=1)))
        self.paths = [(self.s0,) + tail
                      for tail in itertools.product(range(self.ns), repeat=N)]
        self.npath = len(self.paths)
        # histories (prefixes) at times 0..N-1
        self.hist_index = {}
        for p in self.paths:
            for j in range(N):
                self.hist_index.setdefault(p[:j + 1], len(self.hist_index))
        self.nhist = len(self.hist_index)

    def path_values(self, p):
        return self.SV[list(p)]                     # (N+1, 2)

    def marginals(self, kernel):
        """Marginal laws mu_t on the joint state space of the Markov chain with
        transition matrix `kernel` started at s0."""
        mus = [np.zeros(self.ns)]
        mus[0][self.s0] = 1.0
        for _ in range(self.N):
            mus.append(mus[-1] @ kernel)
        return mus


def build_kernel(tree, p_down=0.25, p_up1=0.15, p_up2=0.15):
    """A genuinely 2-dimensional (dependent-coordinate) supermartingale kernel:
    a COMMON downward shock moves both coordinates down one grid step; two
    idiosyncratic shocks move one coordinate up one step; 0 is absorbing in each
    coordinate, and up-moves are capped at the top of the grid."""
    na, ns = tree.na, tree.ns
    K = np.zeros((ns, ns))
    p_stay = 1.0 - p_down - p_up1 - p_up2
    assert p_stay > 0
    for i in range(na):
        for j in range(na):
            s = i * na + j
            dn_i = 0 if i == 0 else i - 1          # 0 absorbing
            dn_j = 0 if j == 0 else j - 1
            up_i = 0 if i == 0 else min(i + 1, na - 1)
            up_j = 0 if j == 0 else min(j + 1, na - 1)
            K[s, dn_i * na + dn_j] += p_down
            K[s, up_i * na + j] += p_up1
            K[s, i * na + up_j] += p_up2
            K[s, s] += p_stay
    return K


def check_supermartingale_kernel(tree, K):
    """max over states of the coordinatewise conditional drift (must be <= 0)."""
    drift = K @ tree.SV - tree.SV
    return float(drift.max())


def primal_smot_2d(tree, mus, xi, grid, martingale=False):
    """P(mu|grid) = sup over discrete R^2 supermartingale plans with the given
    marginals at the times in `grid`.  Exact LP (HiGHS)."""
    npath, ns, N = tree.npath, tree.ns, tree.N
    # supermartingale (or martingale) drift rows: one per (history, coordinate)
    drift = {}
    for pi, p in enumerate(tree.paths):
        V = tree.path_values(p)
        for j in range(N):
            h = tree.hist_index[p[:j + 1]]
            for k in range(2):
                drift.setdefault((h, k), {})[pi] = (
                    drift.get((h, k), {}).get(pi, 0.0) + V[j + 1, k] - V[j, k])
    A_ub = lil_matrix((len(drift), npath))
    for r, (_, col) in enumerate(sorted(drift.items())):
        for pi, v in col.items():
            A_ub[r, pi] = v
    rhs_ub = np.zeros(len(drift))
    # marginals
    eq_rhs = []
    A_eq = lil_matrix((len(grid) * ns + 1, npath))
    r = 0
    for t in grid:
        for s in range(ns):
            for pi, p in enumerate(tree.paths):
                if p[t] == s:
                    A_eq[r, pi] = 1.0
            eq_rhs.append(mus[t][s])
            r += 1
    for pi in range(npath):
        A_eq[r, pi] = 1.0
    eq_rhs.append(1.0)
    c = -np.array([xi(tree.path_values(p)) for p in tree.paths])
    if martingale:
        res = linprog(c, A_eq=vstack([A_eq.tocsr(), A_ub.tocsr()]),
                      b_eq=np.concatenate([eq_rhs, rhs_ub]),
                      bounds=(0, None), method="highs")
    else:
        res = linprog(c, A_ub=A_ub.tocsr(), b_ub=rhs_ub, A_eq=A_eq.tocsr(),
                      b_eq=np.array(eq_rhs), bounds=(0, None), method="highs")
    if not res.success:
        return None, res
    return -res.fun, res


def hedge_lp_2d(tree, mus, xi, grid, sign_constrained=True, use_options=True):
    """D3^s(mu) = cheapest PATHWISE semi-static superhedge: static vanillas at
    the constrained maturities plus a dynamic hedge H in R^2 (constrained to
    R^2_+ = long-only iff sign_constrained)."""
    npath, ns, N = tree.npath, tree.ns, tree.N
    nlam = len(grid) * ns if use_options else 0
    nH = tree.nhist * 2
    nvar = 1 + nlam + nH
    A = lil_matrix((npath, nvar))
    b = np.zeros(npath)
    for pi, p in enumerate(tree.paths):
        V = tree.path_values(p)
        A[pi, 0] = -1.0                                   # -z
        if use_options:
            for gi, t in enumerate(grid):
                A[pi, 1 + gi * ns + p[t]] += -1.0          # -lambda_t(x_t)
        for j in range(N):
            h = tree.hist_index[p[:j + 1]]
            for k in range(2):
                A[pi, 1 + nlam + 2 * h + k] += -(V[j + 1, k] - V[j, k])
        b[pi] = -xi(V)
    c = np.zeros(nvar)
    c[0] = 1.0
    if use_options:
        for gi, t in enumerate(grid):
            c[1 + gi * ns:1 + (gi + 1) * ns] = mus[t]
    bounds = [(None, None)] * (1 + nlam)
    bounds += [((0, None) if sign_constrained else (None, None))] * nH
    res = linprog(c, A_ub=A.tocsr(), b_ub=b, bounds=bounds, method="highs")
    return res


def r3_refinement_study():
    """The exact statement is a theorem; the residual basket-put price gap seen
    on a grid is pure aliasing (the discretised measure's Fourier transform is
    the PERIODISATION of theta-hat, which does put spurious copies of the bump
    inside the orthants at frequency ~2pi/dx, contributing O((dx)^2) to a put
    price because a put's Fourier weight decays like t^-2).  So we refine and
    check the basket gap goes to 0 like dx^2 while the worst-of gap does not."""
    runs = []
    for N in (256, 512, 1024):
        r = r3_basket_counterexample(L=20.0, N=N)
        runs.append({"N": N,
                     "basket_gap": r["max_abs_basket_put_price_difference"],
                     "worst_of_gap": r["max_abs_worst_of_put_price_difference"],
                     "boundary_decay": r["boundary_decay_over_max"],
                     "full": r})
    for k in range(1, len(runs)):
        runs[k]["basket_gap_ratio_vs_prev"] = (
            runs[k - 1]["basket_gap"] / runs[k]["basket_gap"])
        runs[k]["worst_of_gap_ratio_vs_prev"] = (
            runs[k - 1]["worst_of_gap"] / runs[k]["worst_of_gap"])
    return runs


def xi_2d(V):
    """Bounded, genuinely path-dependent, genuinely two-dimensional reward."""
    spread = float(np.mean(V[:, 0] - V[:, 1]))
    term = float(V[-1, 0] * V[-1, 1])
    return np.tanh(spread) + 0.4 * np.exp(-(term - 1.0) ** 2)


def r4_r5_duality_2d():
    tree = Tree2D([0.0, 1.0, 2.0], N=3)
    K = build_kernel(tree)
    mus = tree.marginals(K)
    out = {
        "n_paths": tree.npath, "n_histories": tree.nhist,
        "n_joint_states": tree.ns,
        "max_kernel_drift": check_supermartingale_kernel(tree, K),
        "means": [[float(m @ tree.SV[:, k]) for k in range(2)] for m in mus],
    }
    # R4: reduction along refining grids
    grids = [(0, 3), (0, 2, 3), (0, 1, 2, 3)]
    vals = []
    for g in grids:
        v, _ = primal_smot_2d(tree, mus, xi_2d, list(g))
        vals.append(v)
    out["R4_grids"] = [list(g) for g in grids]
    out["R4_values"] = vals
    out["R4_monotone_nonincreasing"] = bool(
        all(vals[i] >= vals[i + 1] - 1e-12 for i in range(len(vals) - 1)))

    # R5: pathwise semi-static superhedging duality on the full grid
    full = [0, 1, 2, 3]
    P, _ = primal_smot_2d(tree, mus, xi_2d, full)
    res_long = hedge_lp_2d(tree, mus, xi_2d, full, sign_constrained=True)
    D3 = float(res_long.fun) if res_long.success else None
    H = res_long.x[1 + len(full) * tree.ns:] if res_long.success else None
    res_free = hedge_lp_2d(tree, mus, xi_2d, full, sign_constrained=False)
    out["R5_primal_P"] = P
    out["R5_dual_D3s_long_only"] = D3
    out["R5_gap"] = None if D3 is None else abs(P - D3)
    out["R5_H_min"] = None if H is None else float(H.min())
    out["R5_H_max"] = None if H is None else float(H.max())
    out["R5_H_active"] = None if H is None else int((H > 1e-9).sum())
    out["R5_H_slots"] = None if H is None else int(H.size)
    out["R5_free_sign_status"] = res_free.status      # 3 == unbounded
    out["R5_free_sign_message"] = res_free.message
    return out


def r6_longonly_doob_rd(Rs=(3.0, 4.0)):
    """Long-only pathwise Doob in R^d: hedge 1_{max_t max_j X^j_t >= R} with
    H >= 0 and NO options.  Analytic claim: value = min(d/R, 1), attained."""
    tree = Tree2D([0.0, 1.0, 2.0, 3.0, 4.0], N=2)
    mus = None
    out = {"n_paths": tree.npath, "n_histories": tree.nhist, "rows": []}
    for R in Rs:
        def xi_both(V, R=R):
            return 1.0 if V.max() >= R - 1e-12 else 0.0

        def xi_one(V, R=R):
            return 1.0 if V[:, 0].max() >= R - 1e-12 else 0.0

        P_both, _ = primal_smot_2d(tree, [np.zeros(tree.ns)], xi_both, [])
        P_one, _ = primal_smot_2d(tree, [np.zeros(tree.ns)], xi_one, [])
        h_both = hedge_lp_2d(tree, None, xi_both, [], sign_constrained=True,
                             use_options=False)
        h_one = hedge_lp_2d(tree, None, xi_one, [], sign_constrained=True,
                            use_options=False)
        out["rows"].append({
            "R": R,
            "primal_sup_P_max_over_BOTH_coords": P_both,
            "long_only_hedge_BOTH": float(h_both.fun),
            "analytic_d_over_R": min(2.0 / R, 1.0),
            "primal_sup_P_max_over_ONE_coord": P_one,
            "long_only_hedge_ONE": float(h_one.fun),
            "analytic_1_over_R": min(1.0 / R, 1.0),
        })
    return out


def r7_rd_strassen(n_trials=100, seed=20260822):
    """R^d supermartingale Strassen: LP feasibility of a one-period
    supermartingale coupling  <=>  mu <=_cd nu (tested by an exact LP over the
    cone of convex componentwise-nonincreasing functions on the grid)."""
    A = np.array([0.0, 1.0, 2.0])
    SV = np.array([[A[i], A[j]] for i in range(3) for j in range(3)])
    ns = len(SV)
    rng = np.random.default_rng(seed)

    def coupling_feasible(mu, nu):
        nvar = ns * ns
        A_eq = lil_matrix((2 * ns, nvar))
        b_eq = np.concatenate([mu, nu])
        for x in range(ns):
            for y in range(ns):
                A_eq[x, x * ns + y] = 1.0
                A_eq[ns + y, x * ns + y] = 1.0
        A_ub = lil_matrix((2 * ns, nvar))
        for x in range(ns):
            for k in range(2):
                for y in range(ns):
                    A_ub[2 * x + k, x * ns + y] = SV[y, k] - SV[x, k]
        res = linprog(np.zeros(nvar), A_ub=A_ub.tocsr(), b_ub=np.zeros(2 * ns),
                      A_eq=A_eq.tocsr(), b_eq=b_eq, bounds=(0, None),
                      method="highs")
        return bool(res.success)

    def cd_violation(mu, nu):
        """max { sum_x v_x (mu_x - nu_x) : v in the convex-nonincreasing cone,
        |v| <= 1 }.  Positive  <=>  mu is NOT <=_cd nu."""
        nvar = ns + 2 * ns                     # v, then p (subgradients, <= 0)
        rows = []
        for x in range(ns):
            for y in range(ns):
                r = np.zeros(nvar)
                r[x] += 1.0
                r[y] -= 1.0
                r[ns + 2 * x:ns + 2 * x + 2] = SV[y] - SV[x]
                rows.append(r)
        A_ub = np.array(rows)
        c = np.zeros(nvar)
        c[:ns] = -(mu - nu)
        bounds = [(-1.0, 1.0)] * ns + [(None, 0.0)] * (2 * ns)
        res = linprog(c, A_ub=A_ub, b_ub=np.zeros(len(rows)), bounds=bounds,
                      method="highs")
        return -float(res.fun)

    agree, disagree, n_feas = 0, 0, 0
    examples = []
    for trial in range(n_trials):
        mu = rng.dirichlet(np.ones(ns))
        if trial % 2 == 0:                     # unrelated pair (usually not <=_cd)
            nu = rng.dirichlet(np.ones(ns))
        else:                                  # nu = mu pushed by a random SM kernel
            Kr = rng.dirichlet(np.ones(ns), size=ns)
            for x in range(ns):
                for _ in range(200):
                    d = Kr[x] @ SV - SV[x]
                    if d.max() <= 1e-12:
                        break
                    # tilt mass toward states dominated by x
                    w = np.exp(-3.0 * np.maximum(SV - SV[x], 0.0).sum(axis=1))
                    Kr[x] = Kr[x] * w
                    Kr[x] /= Kr[x].sum()
            nu = mu @ Kr
        feas = coupling_feasible(mu, nu)
        viol = cd_violation(mu, nu)
        ok = (feas and viol <= 1e-9) or ((not feas) and viol > 1e-9)
        agree += ok
        disagree += (not ok)
        n_feas += feas
        if len(examples) < 3:
            examples.append({"feasible": feas, "cd_violation": viol})
    return {"n_trials": n_trials, "n_supermartingale_coupling_feasible": n_feas,
            "agreements": agree, "disagreements": disagree,
            "sample": examples}


if __name__ == "__main__":
    t0 = time.time()
    RESULTS["R1_R2_grid_identification"] = r1_r2_grid_identification()
    print("R1/R2:", json.dumps(RESULTS["R1_R2_grid_identification"], indent=2))
    RESULTS["R3_refinement_study"] = r3_refinement_study()
    for r in RESULTS["R3_refinement_study"]:
        print("R3  N=%5d  basket_gap=%.3e  worst_of_gap=%.6f  "
              "boundary_decay=%.2e" % (r["N"], r["basket_gap"],
                                       r["worst_of_gap"], r["boundary_decay"]))
    RESULTS["R4_R5_duality_2d"] = r4_r5_duality_2d()
    print("R4/R5:", json.dumps(RESULTS["R4_R5_duality_2d"], indent=2))
    RESULTS["R6_longonly_doob_rd"] = r6_longonly_doob_rd()
    print("R6:", json.dumps(RESULTS["R6_longonly_doob_rd"], indent=2))
    RESULTS["R7_rd_strassen"] = r7_rd_strassen()
    print("R7:", json.dumps(RESULTS["R7_rd_strassen"], indent=2))
    RESULTS["wall_time_seconds"] = time.time() - t0
    with open("results/p19_rd_results.json", "w") as f:
        json.dump(RESULTS, f, indent=2)
    print("elapsed %.2fs -- wrote results/p19_rd_results.json"
          % (time.time() - t0))
