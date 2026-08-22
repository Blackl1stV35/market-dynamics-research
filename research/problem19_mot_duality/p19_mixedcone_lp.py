"""
Problem 19, attempt 4 -- the MIXED-CONE layer.

Attempts 1-3 handled two extreme drift cones:

    K = R^d_+   (X is a componentwise supermartingale)      -- attempt 3
    K = {0}     (X is a martingale)                         -- Guo-Tan-Touzi

Attempt 3's closing note named the general closed convex cone K as the sharpest
next target, and its soft spot 4 named the ONE piece that is not written
cone-generically: the identification theorem (its Theorem 4.2, worst-of puts).
This script tests, numerically and BEFORE the proofs were written, this round's
proposed answers.

Conventions.  X is a K-supermartingale iff  E[X_t - X_s | F_s] in -K  for s<=t.
K* := {y : <y,k> >= 0 for all k in K} is the dual cone.  Two families of test
functions, both inside the cone of convex K-nonincreasing functions:

    K-directional puts    (c - <a,x>)^+                 a in K*, c in R
    K*-worst-of puts      ( max_i (u_i - <z_i,x>) )^+   z_i in K*, u in R^m

Experiments (deterministic apart from M5's declared seed; exact LPs via HiGHS):

  M1  Finite-grid ranks for the genuinely mixed product cone K = R^2_+ x {0}
      in d = 3: BOTH families have full column rank on a bounded grid.  This
      reproduces, in the mixed setting, attempt 3's methodological warning
      (the Cramer-Wold-type obstruction is a pure TAIL phenomenon, invisible to
      any discretised search).

  M2  The mixed-cone continuum counterexample, by TENSORISATION: with
      K = R^2_+ x {0}^q one has K* = R^2_+ x R^q, and K* u (-K*) misses the
      mixed-sign region of the first two coordinates, so attempt 3's Fourier
      counterexample tensored with an arbitrary density in the remaining
      coordinates gives two distinct laws on R^{2+q} with IDENTICAL K-directional
      put prices, separated by a K*-worst-of put.  Checked at three resolutions.

  M3  d = 2 mixed path space (coordinate 0 a strict supermartingale, coordinate
      1 an exact martingale, dependent): the admissible dynamic hedge class is
      exactly the K*-valued one.  Three LPs:
        H in K* = R_+ x R  ->  D3^s = P  (duality holds)
        H in R^2_+         ->  D3^s > P  (over-constrained: strict gap)
        H in R^2           ->  weak duality FAILS (dual value < P / unbounded)

  M4  Mixed-cone continuum-to-finite reduction in microcosm: P(mu|G) is
      nonincreasing along refining grids.

  M5  Mixed-cone Strassen: LP feasibility of a one-period K-supermartingale
      coupling agrees with the order <=_K dual to K, on random pairs.

  M6  The killing device (attempt 2 Lemma 5.6 / attempt 3 Lemma 7.7) BREAKS for
      every K strictly inside R^d_+: killing a martingale coordinate destroys
      the martingale property.  Machine-checked, together with the repair
      (partial killing: kill the supermartingale block only).

  M7  The long-only d-barrier Doob bound d/R is unchanged by the cone: e_j in K*
      for every K contained in R^d_+, and the extremal model is a martingale in
      every coordinate, hence lies in S_K for EVERY K.
"""

import itertools
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix, vstack

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p19_rd_lp import Tree2D, worst_of_put            # noqa: E402

RESULTS = {}


# ------------------------------------------------------------- cone utilities
def in_dual_cone_product(y, p, tol=1e-12):
    """y in K* = R^p_+ x R^q  <=>  first p coordinates nonnegative."""
    return bool(np.all(np.asarray(y)[:p] >= -tol))


def kstar_worst_of(Z, u, X):
    """( max_i (u_i - <z_i,x>) )^+ on rows of X, with Z = (z_1..z_m)."""
    return np.maximum((u[None, :] - X @ Z.T).max(axis=1), 0.0)


def kstar_directional_put(a, c, X):
    """(c - <a,x>)^+ with a in K*."""
    return np.maximum(c - X @ a, 0.0)


# ------------------------------------ M1: finite-grid ranks for the mixed cone
def m1_grid_identification(p=2, q=1):
    """d = p+q = 3, K = R^2_+ x {0}, K* = R^2_+ x R.  Both test families have
    full column rank on a bounded grid -- the obstruction is a tail phenomenon."""
    d = p + q
    g = np.arange(-2.0, 2.01, 1.0)                       # 5 values per coordinate
    X = np.array(list(itertools.product(g, repeat=d)))   # 125 grid points
    n = len(X)

    # K*-worst-of puts with Z = the d coordinate directions (all in K*)
    Z = np.eye(d)
    us = np.array(list(itertools.product(np.arange(-2.5, 2.6, 1.0), repeat=d)))
    M_worst = np.array([kstar_worst_of(Z, u, X) for u in us])

    # K*-directional puts: a in K* on a sphere grid, all strikes
    dirs = []
    for b in np.linspace(0.0, np.pi / 2, 9):             # (a1,a2) in R^2_+
        for al in np.linspace(-np.pi / 2, np.pi / 2, 9):  # a3 free
            a = np.array([np.cos(al) * np.cos(b), np.cos(al) * np.sin(b),
                          np.sin(al)])
            dirs.append(a)
    cs = np.arange(-8.0, 8.01, 0.5)
    M_dir = np.array([kstar_directional_put(a, c, X) for a in dirs for c in cs])

    r_worst = int(np.linalg.matrix_rank(M_worst, tol=1e-9))
    r_dir = int(np.linalg.matrix_rank(M_dir, tol=1e-9))
    return {
        "d": d, "p": p, "q": q, "n_grid_points": n,
        "n_worst_of_functions": int(M_worst.shape[0]),
        "n_directional_functions": int(M_dir.shape[0]),
        "rank_kstar_worst_of": r_worst,
        "rank_kstar_directional": r_dir,
        "worst_of_identifies_on_grid": bool(r_worst == n),
        "directional_identifies_on_grid": bool(r_dir == n),
        "all_directions_in_Kstar": bool(all(in_dual_cone_product(a, p)
                                            for a in dirs)),
    }


# ---------------------- M2: mixed-cone continuum counterexample (tensor form)
def _theta2(L, N, xi0=(8.0, -8.0), rad=7.0):
    """attempt 3's R^2 Fourier object: theta real, Schwartz, int theta = 0, and
    theta-hat supported in the MIXED-SIGN quadrants."""
    dx = 2 * L / N
    xs = (np.arange(N) - N // 2) * dx
    freqs = 2 * np.pi * np.fft.fftfreq(N, d=dx)
    F1, F2 = np.meshgrid(freqs, freqs, indexing="ij")

    def bump(a1, a2):
        r2 = ((a1 - xi0[0]) ** 2 + (a2 - xi0[1]) ** 2) / rad ** 2
        out = np.zeros_like(a1)
        m = r2 < 1.0
        out[m] = np.exp(-1.0 / (1.0 - r2[m]))
        return out

    hat = bump(F1, F2) + bump(-F1, -F2)
    theta = np.fft.fftshift(np.real(np.fft.ifft2(hat)))
    return xs, dx, theta


def m2_mixed_counterexample(L=20.0, Ns=(256, 512, 1024), sig3=1.5):
    """K = R^2_+ x {0} in d = 3.  theta(x1,x2,x3) := theta2(x1,x2) * g(x3) with
    g a probability density on the martingale coordinate.  For every a in
    K* = R^2_+ x R the pushforward of theta under x -> <a,x> is the convolution
    of (pushforward of theta2 under (a1,a2)) -- the ZERO measure, attempt 3
    Prop. 3.1 -- with a probability measure, hence zero: ALL K-directional put
    prices of lam := theta^+/m and nu := theta^-/m agree.

    A K*-worst-of put separates them, and its 3-d gap reduces EXACTLY to a
    g-average of SHIFTED 2-d worst-of gaps: with c := (u3-x3)^+,
        max( h_{u1,u2}(x), c ) = c + ( h_{u1,u2}(x) - c )^+ = c + h_{u1-c,u2-c}(x)
    and int theta2 = 0 kills the constant c.
    """
    x3 = np.arange(-3.0, 3.01, 0.5)                      # 0.5-grid: shifts reuse
    w3 = np.exp(-0.5 * (x3 / sig3) ** 2)
    w3 = w3 / w3.sum()

    rows = []
    for N in Ns:
        xs, dx, theta = _theta2(L, N)
        cell = dx * dx
        X1, X2 = np.meshgrid(xs, xs, indexing="ij")
        X2d = np.column_stack([X1.ravel(), X2.ravel()])
        th = theta.ravel()
        m = float(np.sum(np.maximum(th, 0.0)) * cell)
        signed = th / m                                  # (lam2 - nu2) density

        # --- K-directional puts, a = (a1,a2,a3) in R^2_+ x R (a1,a2 >= 0).
        Kgrid = np.arange(-30.0, 30.001, 0.5)
        worst_dir = 0.0
        for b in np.linspace(0.0, np.pi / 2, 13):
            for al in (0.0, np.pi / 4, -np.pi / 4, np.pi / 3):
                a = np.array([np.cos(al) * np.cos(b), np.cos(al) * np.sin(b),
                              np.sin(al)])
                assert in_dual_cone_product(a, 2)
                z2 = X2d @ a[:2]
                order = np.argsort(z2)
                zs = z2[order]
                ws = signed[order] * cell
                W = np.concatenate([[0.0], np.cumsum(ws)])
                Mo = np.concatenate([[0.0], np.cumsum(ws * zs)])
                vals = np.zeros_like(Kgrid)
                for k in range(len(x3)):
                    sh = Kgrid - a[2] * x3[k]
                    idx = np.searchsorted(zs, sh, side="left")
                    vals += w3[k] * (sh * W[idx] - Mo[idx])
                worst_dir = max(worst_dir, float(np.max(np.abs(vals))))

        # --- K*-worst-of puts in R^3 via the exact shift reduction (memoised)
        cache = {}

        def gap2(v1, v2):
            key = (round(v1, 6), round(v2, 6))
            if key not in cache:
                cache[key] = float(
                    np.sum(worst_of_put(np.array([v1, v2]), X2d) * signed) * cell)
            return cache[key]

        best_worst, best_u = 0.0, None
        us = np.arange(-3.0, 6.01, 0.5)
        for u1 in us:
            for u2 in us:
                for u3 in (0.0, 1.0):
                    cs = np.maximum(u3 - x3, 0.0)
                    val = float(sum(w3[k] * gap2(u1 - cs[k], u2 - cs[k])
                                    for k in range(len(x3))))
                    if abs(val) > best_worst:
                        best_worst = abs(val)
                        best_u = (float(u1), float(u2), float(u3))
        # the u -> +infinity limit along the diagonal: h_{(t,t)}(x) = t - min(x1,x2)
        # for large t, and since int theta2 = 0 with vanishing first moments,
        # the gap tends to the price gap of a PUT ON THE SPREAD x1 - x2 at
        # strike 0 -- a direction e_1 - e_2 that lies OUTSIDE K* u (-K*).
        zsp = (X2d[:, 0] - X2d[:, 1])
        osp = np.argsort(zsp)
        zss = zsp[osp]
        wss = signed[osp] * cell
        Wsp = np.concatenate([[0.0], np.cumsum(wss)])
        Msp = np.concatenate([[0.0], np.cumsum(wss * zss)])
        Kg = np.arange(-15.0, 15.001, 0.05)
        isp = np.searchsorted(zss, Kg, side="left")
        spread_vals = Kg * Wsp[isp] - Msp[isp]
        rows.append({
            "N": N, "L": L, "n_x3": int(len(x3)), "n_gap2_evals": len(cache),
            "limit_spread_put_gap": float(np.max(np.abs(spread_vals))),
            "max_abs_K_directional_put_gap": worst_dir,
            "max_abs_Kstar_worst_of_gap": best_worst,
            "argmax_u": best_u,
            "separation_ratio": float(best_worst / max(worst_dir, 1e-300)),
        })
    return rows


# ------------------------------------- mixed-cone d = 2 path-space LP toolkit
def build_mixed_kernel(tree, w=(0.20, 0.10, 0.05, 0.15)):
    """A genuinely DEPENDENT d = 2 kernel on the grid {0,1,2}^2 whose coordinate
    0 is a strict supermartingale and whose coordinate 1 is an EXACT martingale:
    the drift cone is K = R_+ x {0}.

    Four joint shock events with probabilities w = (w1,w2,w3,w4):
        w1: (down, down)   w2: (down, up)   w3: (up, down)   w4: (up, up)
    and 'stay' with the residual probability.  Coordinate 1 is a martingale
    because w1 + w3 = w2 + w4 (down-step and up-step are both one grid unit and
    0, 2 are absorbing for it); coordinate 0 is a strict supermartingale because
    w1 + w2 > w3 + w4.  The four events are NOT a product of the two coordinate
    moves, so the coordinates are genuinely dependent.
    """
    w1, w2, w3, w4 = w
    assert abs((w1 + w3) - (w2 + w4)) < 1e-15
    assert w1 + w2 > w3 + w4
    na, ns = tree.na, tree.ns
    Kmat = np.zeros((ns, ns))
    stay = 1.0 - (w1 + w2 + w3 + w4)
    assert stay > 0
    for i in range(na):
        for j in range(na):
            s = i * na + j
            # coordinate 0: 0 absorbing, up capped at the top of the grid
            dn0 = i if i == 0 else i - 1
            up0 = i if i == 0 else min(i + 1, na - 1)
            # coordinate 1: martingale => 0 and the top are absorbing
            dn1 = j if (j == 0 or j == na - 1) else j - 1
            up1 = j if (j == 0 or j == na - 1) else j + 1
            Kmat[s, dn0 * na + dn1] += w1
            Kmat[s, dn0 * na + up1] += w2
            Kmat[s, up0 * na + dn1] += w3
            Kmat[s, up0 * na + up1] += w4
            Kmat[s, s] += stay
    return Kmat


def kernel_drifts(tree, Kmat):
    d = Kmat @ tree.SV - tree.SV
    return float(d[:, 0].max()), float(np.abs(d[:, 1]).max())


def primal_cone_generic(tree, mus, xi, grid, drift_ub=None, drift_eq=None):
    """P(mu|grid) over plans whose per-history conditional drift vector b in R^2
    satisfies  A_ub b <= 0  and  A_eq b = 0  (rows given as 2-vectors).  With
    drift_ub = [(1,0),(0,1)], drift_eq = [] this is the componentwise
    supermartingale problem; with drift_ub = [(1,0)], drift_eq = [(0,1)] the
    product cone K = R_+ x {0}; with drift_ub = [(1,0)], drift_eq = [(1,-1)]
    the ray cone K = R_+(1,1)."""
    drift_ub = [] if drift_ub is None else drift_ub
    drift_eq = [] if drift_eq is None else drift_eq
    npath, ns, N = tree.npath, tree.ns, tree.N
    raw = {}
    for pi, path in enumerate(tree.paths):
        V = tree.path_values(path)
        for j in range(N):
            h = tree.hist_index[path[:j + 1]]
            for k in range(2):
                dd = raw.setdefault((h, k), {})
                dd[pi] = dd.get(pi, 0.0) + V[j + 1, k] - V[j, k]
    hists = sorted({h for (h, _) in raw})
    ub_rows, eq_rows = [], []
    for h in hists:
        for a in drift_ub:
            row = {}
            for k in range(2):
                for pi, v in raw.get((h, k), {}).items():
                    row[pi] = row.get(pi, 0.0) + a[k] * v
            ub_rows.append(row)
        for a in drift_eq:
            row = {}
            for k in range(2):
                for pi, v in raw.get((h, k), {}).items():
                    row[pi] = row.get(pi, 0.0) + a[k] * v
            eq_rows.append(row)

    def to_mat(rows):
        Mt = lil_matrix((len(rows), npath))
        for r, row in enumerate(rows):
            for pi, v in row.items():
                Mt[r, pi] = v
        return Mt.tocsr()

    eq_rhs = []
    A_eq = lil_matrix((len(grid) * ns + 1, npath))
    r = 0
    for t in grid:
        for s in range(ns):
            for pi, path in enumerate(tree.paths):
                if path[t] == s:
                    A_eq[r, pi] = 1.0
            eq_rhs.append(mus[t][s])
            r += 1
    for pi in range(npath):
        A_eq[r, pi] = 1.0
    eq_rhs.append(1.0)
    c = -np.array([xi(tree.path_values(path)) for path in tree.paths])
    A_eq_all = vstack([A_eq.tocsr(), to_mat(eq_rows)]) if eq_rows else A_eq.tocsr()
    b_eq_all = np.concatenate([np.array(eq_rhs), np.zeros(len(eq_rows))])
    kw = {}
    if ub_rows:
        kw["A_ub"] = to_mat(ub_rows)
        kw["b_ub"] = np.zeros(len(ub_rows))
    res = linprog(c, A_eq=A_eq_all, b_eq=b_eq_all, bounds=(0, None),
                  method="highs", **kw)
    if not res.success:
        return None, res
    return -res.fun, res


def hedge_cone_generic(tree, mus, xi, grid, hedge_bounds=None, hedge_ub=None,
                       use_options=True):
    """Cheapest pathwise semi-static superhedge with H_t(omega) constrained by
    box bounds AND/OR linear rows  A_ub H <= 0  (rows as 2-vectors), the latter
    encoding a general polyhedral cone such as K* = {y : y_1 + y_2 >= 0}."""
    hedge_bounds = [(None, None), (None, None)] if hedge_bounds is None \
        else hedge_bounds
    hedge_ub = [] if hedge_ub is None else hedge_ub
    npath, ns, N = tree.npath, tree.ns, tree.N
    nlam = len(grid) * ns if use_options else 0
    nH = tree.nhist * 2
    nvar = 1 + nlam + nH
    A = lil_matrix((npath + tree.nhist * len(hedge_ub), nvar))
    b = np.zeros(npath + tree.nhist * len(hedge_ub))
    for pi, path in enumerate(tree.paths):
        V = tree.path_values(path)
        A[pi, 0] = -1.0
        if use_options:
            for gi, t in enumerate(grid):
                A[pi, 1 + gi * ns + path[t]] += -1.0
        for j in range(N):
            h = tree.hist_index[path[:j + 1]]
            for k in range(2):
                A[pi, 1 + nlam + 2 * h + k] += -(V[j + 1, k] - V[j, k])
        b[pi] = -xi(V)
    r = npath
    for h in range(tree.nhist):
        for a in hedge_ub:
            for k in range(2):
                A[r, 1 + nlam + 2 * h + k] = a[k]
            r += 1
    c = np.zeros(nvar)
    c[0] = 1.0
    if use_options:
        for gi, t in enumerate(grid):
            c[1 + gi * ns:1 + (gi + 1) * ns] = mus[t]
    bounds = [(None, None)] * (1 + nlam)
    for _ in range(tree.nhist):
        bounds += list(hedge_bounds)
    return linprog(c, A_ub=A.tocsr(), b_ub=b, bounds=bounds, method="highs")


def build_ray_kernel(tree, wa=0.15, wc=0.20):
    """A NON-degenerate kernel for the RAY cone K = R_+(1,1): every conditional
    drift is a negative multiple of (1,1).  From an interior state the three
    moves (-1,+1), (+1,-1), (-1,-1) have probabilities wa, wa, wc, giving drift
    (-wc,-wc); non-interior states are absorbing (drift 0)."""
    na, ns = tree.na, tree.ns
    Kmat = np.zeros((ns, ns))
    for i in range(na):
        for j in range(na):
            s = i * na + j
            interior = (1 <= i <= na - 2) and (1 <= j <= na - 2)
            if not interior:
                Kmat[s, s] = 1.0
                continue
            Kmat[s, (i - 1) * na + (j + 1)] += wa
            Kmat[s, (i + 1) * na + (j - 1)] += wa
            Kmat[s, (i - 1) * na + (j - 1)] += wc
            Kmat[s, s] += 1.0 - 2 * wa - wc
    return Kmat


def m3_mixed_hedge_class():
    """Product cone K = R_+ x {0} in d = 2 (coordinate 0 a strict
    supermartingale, coordinate 1 an exact martingale, dependent)."""
    tree = Tree2D([0.0, 1.0, 2.0], N=3)
    Kmat = build_mixed_kernel(tree)
    d0, d1 = kernel_drifts(tree, Kmat)
    mus = tree.marginals(Kmat)
    full = [0, 1, 2, 3]
    from p19_rd_lp import xi_2d
    out = {
        "n_paths": tree.npath, "n_histories": tree.nhist,
        "max_coord0_drift": d0, "max_abs_coord1_drift": d1,
        "means": [[float(m @ tree.SV[:, k]) for k in range(2)] for m in mus],
        "rows": [],
    }
    P_K, _ = primal_cone_generic(tree, mus, xi_2d, full,
                                 drift_ub=[(1, 0)], drift_eq=[(0, 1)])
    P_pos, _ = primal_cone_generic(tree, mus, xi_2d, full,
                                   drift_ub=[(1, 0), (0, 1)])
    out["primal_mixed_cone_P_K"] = P_K
    out["primal_componentwise_P_Rd+"] = P_pos
    out["collapse_gap_P_K_minus_P_Rd+"] = float(P_K - P_pos)
    for name, bnds in [("K* = R_+ x R", [(0, None), (None, None)]),
                       ("R^2_+ (long-only both)", [(0, None), (0, None)]),
                       ("R^2 (H unconstrained)", [(None, None), (None, None)]),
                       ("R x R_+ (wrong half)", [(None, None), (0, None)])]:
        r = hedge_cone_generic(tree, mus, xi_2d, full, hedge_bounds=bnds)
        out["rows"].append({
            "hedge_class": name, "status": int(r.status),
            "D3s": (float(r.fun) if r.success else None),
            "gap_vs_P_K": (float(r.fun - P_K) if r.success else None),
        })
    return out


def m3b_ray_cone_no_collapse():
    """The RAY cone K = R_+(1,1) is NOT a coordinate face of R^2_+, so the
    collapse S_K(mu) = S_{R^2_+}(mu) must FAIL: P_K(mu) < P_{R^2_+}(mu)."""
    tree = Tree2D([0.0, 1.0, 2.0, 3.0, 4.0], N=2, s0_val=(2.0, 2.0))
    Kmat = build_ray_kernel(tree)
    drift = Kmat @ tree.SV - tree.SV
    ray_defect = float(np.abs(drift[:, 0] - drift[:, 1]).max())
    mus = tree.marginals(Kmat)
    full = [0, 1, 2]

    def xi_ray(V):
        return float(np.tanh(V[:, 0].max() - V[:, 1].min())
                     + 0.5 * np.exp(-(V[-1, 0] * V[-1, 1] - 4.0) ** 2))

    P_K, _ = primal_cone_generic(tree, mus, xi_ray, full,
                                 drift_ub=[(1, 0)], drift_eq=[(1, -1)])
    P_pos, _ = primal_cone_generic(tree, mus, xi_ray, full,
                                   drift_ub=[(1, 0), (0, 1)])
    # K* = {y : y_1 + y_2 >= 0}  <=>  the row (-1,-1) . y <= 0
    r_ks = hedge_cone_generic(tree, mus, xi_ray, full,
                              hedge_bounds=[(None, None), (None, None)],
                              hedge_ub=[(-1, -1)])
    r_pos = hedge_cone_generic(tree, mus, xi_ray, full,
                               hedge_bounds=[(0, None), (0, None)])
    return {
        "n_paths": tree.npath, "n_histories": tree.nhist,
        "ray_drift_defect_max_abs": ray_defect,
        "max_coord_drift": float(drift.max()),
        "primal_ray_cone_P_K": P_K,
        "primal_componentwise_P_Rd+": P_pos,
        "collapse_gap_P_Rd+_minus_P_K": float(P_pos - P_K),
        "collapse_fails": bool(P_pos - P_K > 1e-8),
        "D3s_Kstar_halfspace_status": int(r_ks.status),
        "D3s_Kstar_halfspace": (float(r_ks.fun) if r_ks.success else None),
        "D3s_Rd+_status": int(r_pos.status),
        "D3s_Rd+": (float(r_pos.fun) if r_pos.success else None),
    }


def m4_reduction_mixed():
    """Mixed-cone continuum-to-finite reduction in microcosm: P(mu|G) is
    nonincreasing along refining grids."""
    from p19_rd_lp import xi_2d
    tree = Tree2D([0.0, 1.0, 2.0], N=3)
    Kmat = build_mixed_kernel(tree)
    mus = tree.marginals(Kmat)
    grids = [(0, 3), (0, 2, 3), (0, 1, 2, 3)]
    vals = []
    for g in grids:
        v, _ = primal_cone_generic(tree, mus, xi_2d, list(g),
                                   drift_ub=[(1, 0)], drift_eq=[(0, 1)])
        vals.append(v)
    return {"grids": [list(g) for g in grids], "values": vals,
            "monotone_nonincreasing": bool(
                all(vals[i] >= vals[i + 1] - 1e-12
                    for i in range(len(vals) - 1)))}


def m5_mixed_strassen(n_trials=100, seed=20260822):
    """One-period Strassen for the product cone K = R_+ x {0} on the grid
    {0,1,2}^2: LP feasibility of a K-supermartingale coupling versus the order
    <=_K dual to K (an exact LP over the cone of convex K-nonincreasing
    functions: subgradients p with p_1 <= 0 and p_2 FREE)."""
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
        A_ub = lil_matrix((ns, nvar))          # coordinate 0: drift <= 0
        A_dr = lil_matrix((ns, nvar))          # coordinate 1: drift == 0
        for x in range(ns):
            for y in range(ns):
                A_ub[x, x * ns + y] = SV[y, 0] - SV[x, 0]
                A_dr[x, x * ns + y] = SV[y, 1] - SV[x, 1]
        res = linprog(np.zeros(nvar), A_ub=A_ub.tocsr(), b_ub=np.zeros(ns),
                      A_eq=vstack([A_eq.tocsr(), A_dr.tocsr()]),
                      b_eq=np.concatenate([b_eq, np.zeros(ns)]),
                      bounds=(0, None), method="highs")
        return bool(res.success)

    def k_violation(mu, nu):
        """max { sum_x v_x (mu_x - nu_x) : v convex K-nonincreasing, |v| <= 1 }.
        Positive  <=>  mu is NOT <=_K nu."""
        nvar = ns + 2 * ns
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
        bounds = [(-1.0, 1.0)] * ns
        for _ in range(ns):
            bounds += [(None, 0.0), (None, None)]   # p_1 <= 0, p_2 free
        res = linprog(c, A_ub=A_ub, b_ub=np.zeros(len(rows)), bounds=bounds,
                      method="highs")
        return -float(res.fun)

    def random_mixed_kernel():
        """Random one-period kernel on {0,1,2}^2 whose coordinate 0 is a
        supermartingale and coordinate 1 an EXACT martingale, with genuinely
        dependent coordinate moves (a random marginal-preserving perturbation of
        the product coupling)."""
        Kr = np.zeros((ns, ns))
        for x in range(ns):
            i, j = x // 3, x % 3
            # coordinate-0 move law on {-1,0,+1}
            if i == 0:
                p0 = {0: 1.0}
            elif i == 1:
                a = rng.uniform(0.05, 0.45)
                b = rng.uniform(0.0, a)
                p0 = {-1: a, 1: b, 0: 1.0 - a - b}
            else:
                a = rng.uniform(0.05, 0.6)
                p0 = {-1: a, 0: 1.0 - a}
            # coordinate-1 move law on {-1,0,+1}: exact martingale
            if j == 1:
                p = rng.uniform(0.05, 0.45)
                p1 = {-1: p, 1: p, 0: 1.0 - 2 * p}
            else:
                p1 = {0: 1.0}
            m0, m1 = sorted(p0), sorted(p1)
            q = np.array([[p0[u] * p1[v] for v in m1] for u in m0])
            for _ in range(6):                     # marginal-preserving tilts
                if len(m0) < 2 or len(m1) < 2:
                    break
                r0, r0b = rng.choice(len(m0), size=2, replace=False)
                c0, c0b = rng.choice(len(m1), size=2, replace=False)
                lim = min(q[r0, c0b], q[r0b, c0])
                if lim <= 0:
                    continue
                dl = rng.uniform(0.0, lim)
                q[r0, c0] += dl
                q[r0b, c0b] += dl
                q[r0, c0b] -= dl
                q[r0b, c0] -= dl
            for ui, u in enumerate(m0):
                for vi, v in enumerate(m1):
                    Kr[x, (i + u) * 3 + (j + v)] += q[ui, vi]
        return Kr

    agree, n_feas, samples = 0, 0, []
    for trial in range(n_trials):
        mu = rng.dirichlet(np.ones(ns))
        if trial % 2 == 0:
            nu = rng.dirichlet(np.ones(ns))
        else:
            nu = mu @ random_mixed_kernel()
        feas = coupling_feasible(mu, nu)
        viol = k_violation(mu, nu)
        ok = (feas and viol <= 1e-8) or ((not feas) and viol > 1e-8)
        agree += ok
        n_feas += feas
        if len(samples) < 3:
            samples.append({"feasible": feas, "K_violation": viol})
    return {"n_trials": n_trials, "n_coupling_feasible": n_feas,
            "agreements": agree, "disagreements": n_trials - agree,
            "sample": samples}


def m6_killing_device(R=2.0):
    """attempt 2's Lemma 5.6 / attempt 3's Lemma 7.7 (kill the whole path at the
    first exit from a box) BREAKS for every K strictly inside R^d_+: the killing
    jump has direction -X_tau, and staying a K-supermartingale needs
    X_tau in K.  For the product cone K = R^p_+ x {0}^q this fails in the
    MARTINGALE block; the repair is to kill the supermartingale block only."""
    tree = Tree2D([0.0, 1.0, 2.0], N=3)
    Kmat = build_mixed_kernel(tree)
    # path probabilities under the Markov chain
    probs = np.zeros(tree.npath)
    for pi, path in enumerate(tree.paths):
        pr = 1.0
        for j in range(tree.N):
            pr *= Kmat[path[j], path[j + 1]]
        probs[pi] = pr
    V = np.array([tree.path_values(p) for p in tree.paths])   # (npath, N+1, 2)

    def killed(full):
        """full=True: kill BOTH coordinates at the first exit of either from
        [0,R); full=False: kill coordinate 0 only, at the first exit of
        coordinate 0."""
        Y = V.copy()
        for pi in range(tree.npath):
            if full:
                hit = np.where(V[pi].max(axis=1) >= R - 1e-12)[0]
            else:
                hit = np.where(V[pi][:, 0] >= R - 1e-12)[0]
            if len(hit):
                t = hit[0]
                if full:
                    Y[pi, t:, :] = 0.0
                else:
                    Y[pi, t:, 0] = 0.0
        return Y

    def worst_drifts(Y):
        """max over (history, coordinate) of the conditional drift, computed in
        the ORIGINAL filtration."""
        acc = {}
        for pi, path in enumerate(tree.paths):
            for j in range(tree.N):
                h = tree.hist_index[path[:j + 1]]
                cur = acc.setdefault((h, j), [0.0, np.zeros(2)])
                cur[0] += probs[pi]
                cur[1] = cur[1] + probs[pi] * (Y[pi, j + 1] - Y[pi, j])
        d0, d1 = -np.inf, 0.0
        for (_, _), (m, v) in acc.items():
            if m <= 1e-14:
                continue
            d0 = max(d0, v[0] / m)
            d1 = max(d1, abs(v[1] / m))
        return float(d0), float(d1)

    d0_X, d1_X = worst_drifts(V)
    Yf = killed(True)
    d0_f, d1_f = worst_drifts(Yf)
    Yp = killed(False)
    d0_p, d1_p = worst_drifts(Yp)
    return {
        "R": R,
        "P_hits_barrier": float(probs[[i for i in range(tree.npath)
                                       if V[i].max() >= R - 1e-12]].sum()),
        "original":        {"max_coord0_drift": d0_X, "max_abs_coord1_drift": d1_X},
        "full_killing":    {"max_coord0_drift": d0_f, "max_abs_coord1_drift": d1_f},
        "partial_killing": {"max_coord0_drift": d0_p, "max_abs_coord1_drift": d1_p},
        "full_killing_leaves_S_K": bool(d1_f > 1e-9),
        "partial_killing_stays_in_S_K": bool(d1_p <= 1e-12 and d0_p <= 1e-12),
        "sup_norm_after_partial_killing_coord0": float(Yp[:, :, 0].max()),
        "sup_norm_after_partial_killing_coord1": float(Yp[:, :, 1].max()),
    }


def m7_doob_barrier_mixed(Rs=(3.0, 4.0)):
    """The d-barrier long-only Doob bound d/R is cone-independent on the range
    {0} subset K subset R^d_+: e_j in K* for every such K, and the extremal
    model is a martingale in EVERY coordinate, hence lies in S_K for every K."""
    tree = Tree2D([0.0, 1.0, 2.0, 3.0, 4.0], N=2)
    zeros = [np.zeros(tree.ns)]
    rows = []
    for R in Rs:
        def xi_both(Vv, R=R):
            return 1.0 if Vv.max() >= R - 1e-12 else 0.0
        P_mix, _ = primal_cone_generic(tree, zeros, xi_both, [],
                                       drift_ub=[(1, 0)], drift_eq=[(0, 1)])
        P_pos, _ = primal_cone_generic(tree, zeros, xi_both, [],
                                       drift_ub=[(1, 0), (0, 1)])
        h = hedge_cone_generic(tree, None, xi_both, [],
                               hedge_bounds=[(0, None), (0, None)],
                               use_options=False)
        rows.append({"R": R, "analytic_d_over_R": min(2.0 / R, 1.0),
                     "primal_mixed_cone": P_mix,
                     "primal_componentwise": P_pos,
                     "long_only_hedge": float(h.fun) if h.success else None})
    return rows


if __name__ == "__main__":
    t0 = time.time()
    RESULTS["M1_grid_identification"] = m1_grid_identification()
    print("M1:", json.dumps(RESULTS["M1_grid_identification"], indent=2))
    RESULTS["M2_mixed_counterexample"] = m2_mixed_counterexample()
    for r in RESULTS["M2_mixed_counterexample"]:
        print("M2  N=%5d  K-directional gap=%.4e  K*-worst-of gap=%.6f  "
              "ratio=%.1f" % (r["N"], r["max_abs_K_directional_put_gap"],
                              r["max_abs_Kstar_worst_of_gap"],
                              r["separation_ratio"]))
    RESULTS["M3_mixed_hedge_class"] = m3_mixed_hedge_class()
    print("M3:", json.dumps(RESULTS["M3_mixed_hedge_class"], indent=2))
    RESULTS["M3b_ray_cone_no_collapse"] = m3b_ray_cone_no_collapse()
    print("M3b:", json.dumps(RESULTS["M3b_ray_cone_no_collapse"], indent=2))
    RESULTS["M4_reduction_mixed"] = m4_reduction_mixed()
    print("M4:", json.dumps(RESULTS["M4_reduction_mixed"], indent=2))
    RESULTS["M5_mixed_strassen"] = m5_mixed_strassen()
    print("M5:", json.dumps(RESULTS["M5_mixed_strassen"], indent=2))
    RESULTS["M6_killing_device"] = m6_killing_device()
    print("M6:", json.dumps(RESULTS["M6_killing_device"], indent=2))
    RESULTS["M7_doob_barrier_mixed"] = m7_doob_barrier_mixed()
    print("M7:", json.dumps(RESULTS["M7_doob_barrier_mixed"], indent=2))
    RESULTS["wall_time_seconds"] = time.time() - t0
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "results", "p19_mixedcone_results.json")
    with open(out, "w") as f:
        json.dump(RESULTS, f, indent=2)
    print("elapsed %.2fs -- wrote %s" % (time.time() - t0, out))
