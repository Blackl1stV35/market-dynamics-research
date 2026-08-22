"""
Problem 19, attempt 6 -- UNIQUENESS of the extremal SMOT coupling: numerics.

Attempt 5 (Theorem B) showed that a primal optimizer exists for every peacock
and every bounded S-continuous cost IF AND ONLY IF T^ra = T (no right-isolated
point of T below 1).  So "is the optimizer unique?" is only a well-posed
question on T^ra = T, and attempt 5's section 11.2(c) says exactly that.  This
round attacks uniqueness THERE.

Discrete dictionary used throughout (see the note, section 4):

  continuum object                                discrete analogue
  ----------------------------------------------  -------------------------
  T = [0,1], every time constrained                every grid time constrained
  a piecewise-constant peacock on [0,1] with       an (N+1)-time discrete
  N+1 levels                                       marginal family
  S_K(mu) on D([0,1],R^d)                          the (N+1)-time polytope

The note's Lemma 4.1 proves this dictionary is an EXACT bijection (not an
approximation): if mu_s = mu_t for s < t then every P in S_K(mu) has X
constant on [s,t] a.s.  So the finite LPs below are literally the continuum
problem for that class of peacocks, not a discretisation of it.

Everything here is a FULL PATH-SPACE LP: the decision variable is the joint law
P(x_0, ..., x_N) on the product grid, NOT a chain of one-step couplings.  That
is the whole point.  Attempt 5's own numerics (p19_generalT_lp.py) state in
their header that "all costs used here are Markov ... so the problem is EXACTLY
a chain LP over one-step couplings" -- and this round's Theorem N1/N2 say that
that entire cost class is BLIND to the non-Markov directions, hence can never
see the non-uniqueness.  A chain LP cannot detect the phenomenon under study;
a path-space LP can.

Experiments (all run BEFORE the proofs in the note were written):

  U1  blindness ladder: face width of the optimal set for costs of increasing
      "path-dependence order" (European / additive / chain / genuinely
      3-variable / generic random) on one fixed martingale instance.
  U2  the explicit segment example of the note's section 5, verified exactly:
      M(mu) is a 1-parameter segment, chain costs are constant on it, and a
      lookback cost picks out an endpoint.
  U3  the gauge-rigidity criterion (note's Lemma 6.1/6.2): LP-measured width of
      the GLUING set versus the predicted criterion (the Q-images of the atoms
      of the forward fiber are affinely independent), swept over many random
      instances, martingale and supermartingale.
  U4  the supermartingale sharpening: a strictly mean-decreasing step with a
      2-point fiber is rigid for K = {0} but NOT for K = R_+.
  U5  the R^d count: for d = 2 martingales the threshold is 3 = d+1, not 2.
  U6  dual (hedge) uniqueness: is the superhedging dual optimizer unique when
      the primal is not?

Exact LPs via HiGHS; deterministic (all randomness seeded).
"""

import itertools
import json
import os
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack as spvstack

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)

LOG_LINES = []


def log(msg=""):
    print(msg)
    LOG_LINES.append(msg)


# --------------------------------------------------------------------------
# Core path-space LP machinery
# --------------------------------------------------------------------------

class PathLP:
    """Full path-space LP for the (N+1)-time K-supermartingale transport problem.

    states : (S, d) array of grid points in R^d
    n_times: N+1
    cone_gens : list of generators z of K*, or None for the martingale cone
                K = {0} (which is encoded as two-sided inequalities, i.e. as
                equality constraints).
    """

    def __init__(self, states, n_times, cone_gens=None):
        self.states = np.atleast_2d(np.asarray(states, dtype=float))
        if self.states.shape[0] == 1 and self.states.shape[1] > 1:
            # a 1-d list was passed as a row; treat as S points in R^1
            self.states = self.states.T
        self.S, self.d = self.states.shape
        self.N1 = n_times
        self.paths = list(itertools.product(range(self.S), repeat=self.N1))
        self.nvar = len(self.paths)
        self.path_arr = np.array(self.paths, dtype=int)      # (nvar, N1)
        self.cone_gens = None if cone_gens is None else [
            np.asarray(z, dtype=float) for z in cone_gens]

    # ---- constraint blocks -------------------------------------------------

    def marginal_rows(self, marginals):
        """marginals: list of length N1 of arrays of length S (probabilities)."""
        rows, cols, vals, rhs = [], [], [], []
        r = 0
        for k in range(self.N1):
            for s in range(self.S):
                idx = np.nonzero(self.path_arr[:, k] == s)[0]
                rows.extend([r] * len(idx))
                cols.extend(idx.tolist())
                vals.extend([1.0] * len(idx))
                rhs.append(float(marginals[k][s]))
                r += 1
        A = coo_matrix((vals, (rows, cols)), shape=(r, self.nvar))
        return A, np.array(rhs)

    def dynamic_rows(self):
        """(Super)martingale constraints w.r.t. the FULL past.

        Martingale (cone_gens is None): for every k and every history
        h = (x_0..x_k),  E[(X_{k+1}-X_k) 1_h] = 0  componentwise  -> equalities.
        K-supermartingale: for every generator z of K*,
        E[<z, X_{k+1}-X_k> 1_h] <= 0                              -> inequalities.
        """
        eq_rows, eq_cols, eq_vals = [], [], []
        ub_rows, ub_cols, ub_vals = [], [], []
        req = 0
        rub = 0
        for k in range(self.N1 - 1):
            hist = self.path_arr[:, :k + 1]
            # group variables by history
            keys = {}
            for i in range(self.nvar):
                keys.setdefault(tuple(hist[i]), []).append(i)
            for h, idx in sorted(keys.items()):
                idx = np.array(idx, dtype=int)
                inc = (self.states[self.path_arr[idx, k + 1]]
                       - self.states[self.path_arr[idx, k]])   # (m, d)
                if self.cone_gens is None:
                    for j in range(self.d):
                        eq_rows.extend([req] * len(idx))
                        eq_cols.extend(idx.tolist())
                        eq_vals.extend(inc[:, j].tolist())
                        req += 1
                else:
                    for z in self.cone_gens:
                        proj = inc @ z
                        ub_rows.extend([rub] * len(idx))
                        ub_cols.extend(idx.tolist())
                        ub_vals.extend(proj.tolist())
                        rub += 1
        A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)),
                          shape=(req, self.nvar)) if req else None
        A_ub = coo_matrix((ub_vals, (ub_rows, ub_cols)),
                          shape=(rub, self.nvar)) if rub else None
        return A_eq, np.zeros(req), A_ub, np.zeros(rub)

    def build(self, marginals):
        Am, bm = self.marginal_rows(marginals)
        Ad, bd, Au, bu = self.dynamic_rows()
        blocks = [Am] + ([Ad] if Ad is not None and Ad.shape[0] else [])
        rhs = [bm] + ([bd] if Ad is not None and Ad.shape[0] else [])
        A_eq = spvstack(blocks).tocsr()
        b_eq = np.concatenate(rhs)
        A_ub = Au.tocsr() if (Au is not None and Au.shape[0]) else None
        b_ub = bu if (Au is not None and Au.shape[0]) else None
        return A_eq, b_eq, A_ub, b_ub


def _lp(c, A_eq, b_eq, A_ub, b_ub, nvar):
    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                  bounds=(0, None), method="highs")
    return res


def face_width(c, A_eq, b_eq, A_ub, b_ub, nvar, probes, tol=1e-9):
    """Solve max c.P, then measure the extent of the OPTIMAL FACE along probes.

    Returns (value, width, per_probe) where width = max over probes of
    (max psi.P - min psi.P) subject to feasibility and c.P >= V - tol.
    width == 0 (to LP tolerance) <=> the optimizer is unique in every probed
    direction.  A nonzero width is a CERTIFICATE of non-uniqueness.
    """
    res = _lp(-np.asarray(c, dtype=float), A_eq, b_eq, A_ub, b_ub, nvar)
    if not res.success:
        return None, None, None, res.message
    V = -res.fun
    crow = coo_matrix(-np.asarray(c, dtype=float).reshape(1, -1))
    if A_ub is None:
        A_ub2, b_ub2 = crow.tocsr(), np.array([-(V - tol)])
    else:
        A_ub2 = spvstack([A_ub, crow]).tocsr()
        b_ub2 = np.concatenate([b_ub, np.array([-(V - tol)])])
    per = []
    width = 0.0
    for psi in probes:
        psi = np.asarray(psi, dtype=float)
        rmax = _lp(-psi, A_eq, b_eq, A_ub2, b_ub2, nvar)
        rmin = _lp(psi, A_eq, b_eq, A_ub2, b_ub2, nvar)
        if not (rmax.success and rmin.success):
            per.append(None)
            continue
        w = (-rmax.fun) - rmin.fun
        per.append(w)
        width = max(width, w)
    return V, width, per, "ok"


def set_width(A_eq, b_eq, A_ub, b_ub, nvar, probes):
    """Extent of the whole FEASIBLE set along probes (no cost)."""
    return face_width(np.zeros(nvar), A_eq, b_eq, A_ub, b_ub, nvar, probes)


def make_probes(lp, rng, n_random=6):
    """Structured + random linear probes on path space."""
    st = lp.states
    P = lp.path_arr
    probes = []
    # all pairwise products of coordinates at distinct times (sees dependence)
    for k in range(lp.N1):
        for m in range(k + 1, lp.N1):
            for j1 in range(lp.d):
                for j2 in range(lp.d):
                    probes.append(st[P[:, k], j1] * st[P[:, m], j2])
    # indicator-weighted probes: x_0 * 1{x_N = s}
    for s in range(lp.S):
        probes.append(st[P[:, 0], 0] * (P[:, lp.N1 - 1] == s))
    for _ in range(n_random):
        probes.append(rng.standard_normal(lp.nvar))
    return probes


# --------------------------------------------------------------------------
# The GLUING problem: fix the consecutive couplings, measure the gauge freedom
# --------------------------------------------------------------------------

def glue_lp(states, pi01, pi12, cone_gens=None):
    """LP over P(x0,x1,x2) >= 0 with prescribed consecutive couplings.

    Constraints: sum_{x2} P = pi01, sum_{x0} P = pi12, and the step-1 dynamic
    constraint E[X_2 - X_1 | X_0, X_1] in -K (equality for K = {0}).
    """
    st = np.atleast_2d(np.asarray(states, dtype=float))
    if st.shape[0] == 1 and st.shape[1] > 1:
        st = st.T
    S, d = st.shape
    nvar = S ** 3
    def ix(a, b, c):
        return (a * S + b) * S + c
    rows, cols, vals, rhs = [], [], [], []
    r = 0
    for a in range(S):
        for b in range(S):
            for c in range(S):
                rows.append(r); cols.append(ix(a, b, c)); vals.append(1.0)
            rhs.append(float(pi01[a, b])); r += 1
    for b in range(S):
        for c in range(S):
            for a in range(S):
                rows.append(r); cols.append(ix(a, b, c)); vals.append(1.0)
            rhs.append(float(pi12[b, c])); r += 1
    eq_extra_rows, eq_extra_cols, eq_extra_vals = [], [], []
    ub_rows, ub_cols, ub_vals = [], [], []
    rub = 0
    for a in range(S):
        for b in range(S):
            inc = st - st[b]                      # (S, d), x2 - x1
            if cone_gens is None:
                for j in range(d):
                    for c in range(S):
                        eq_extra_rows.append(r); eq_extra_cols.append(ix(a, b, c))
                        eq_extra_vals.append(float(inc[c, j]))
                    rhs.append(0.0); r += 1
            else:
                for z in cone_gens:
                    proj = inc @ np.asarray(z, dtype=float)
                    for c in range(S):
                        ub_rows.append(rub); ub_cols.append(ix(a, b, c))
                        ub_vals.append(float(proj[c]))
                    rub += 1
    rows += eq_extra_rows; cols += eq_extra_cols; vals += eq_extra_vals
    A_eq = coo_matrix((vals, (rows, cols)), shape=(r, nvar)).tocsr()
    b_eq = np.array(rhs)
    if rub:
        A_ub = coo_matrix((ub_vals, (ub_rows, ub_cols)),
                          shape=(rub, nvar)).tocsr()
        b_ub = np.zeros(rub)
    else:
        A_ub, b_ub = None, None
    return A_eq, b_eq, A_ub, b_ub, nvar, st, S, d


def glue_probes(st, S, d, rng, n_random=4):
    idx = np.array(list(itertools.product(range(S), repeat=3)), dtype=int)
    probes = []
    for j1 in range(d):
        for j2 in range(d):
            probes.append(st[idx[:, 0], j1] * st[idx[:, 2], j2])
    for c in range(S):
        probes.append(st[idx[:, 0], 0] * (idx[:, 2] == c))
    for _ in range(n_random):
        probes.append(rng.standard_normal(S ** 3))
    return probes


def rigid_fiber_gen(atoms, weights, x, cone_gens, tol=1e-10):
    """Note's Lemma 6.1 (EXACT form).  (nu, x) is K-rigid iff the linear map
        Lambda'(g) = ( int g dnu ,  Q int (x'-x) g dnu )
    is injective on L^inf(nu), where Q is the orthogonal projection onto
    L^perp and L = span of the minimal face of K containing y = x - bar(nu).
    For a finitely supported nu this says exactly: the Q-images of the atoms
    are AFFINELY INDEPENDENT.  That forces |supp nu| <= 1 + d - dim L but is
    strictly stronger -- three COLLINEAR atoms in R^2 are NOT rigid even
    though 3 <= 1 + d.  Supports K = {0} (cone_gens None) and K = R^d_+."""
    atoms = np.atleast_2d(np.asarray(atoms, dtype=float))
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    n, d = atoms.shape
    x = np.asarray(x, dtype=float).ravel()
    y = x - w @ atoms
    if cone_gens is None:
        keep = np.arange(d)
        dimL = 0
    else:
        pos = np.abs(y) > 1e-10
        keep = np.nonzero(~pos)[0]                # L^perp = zero coords of y
        dimL = int(pos.sum())
    M = np.hstack([np.ones((n, 1))] + ([atoms[:, keep]] if len(keep) else []))
    rank = np.linalg.matrix_rank(M, tol=1e-9)
    return bool(rank == n), dimL, n


def predict_glue_rigid(st, pi01, pi12, cone_gens, d, tol=1e-10):
    """Note's Lemma 6.2: the gluing set is a singleton iff at every x1 carrying
    mass, either the backward fiber is a Dirac or (pi12(x1,.), x1) is K-rigid
    in the exact sense of Lemma 6.1."""
    S = st.shape[0]
    detail = []
    rigid = True
    mu1 = pi01.sum(axis=0)
    for b in range(S):
        if mu1[b] <= tol:
            continue
        back = int(np.sum(pi01[:, b] > tol))
        fwd_w = pi12[b, :]
        supp = np.nonzero(fwd_w > tol)[0]
        nsupp = len(supp)
        loc_rigid_fiber, dimL, _ = rigid_fiber_gen(
            st[supp], fwd_w[supp], st[b], cone_gens)
        loc_rigid = (back <= 1) or loc_rigid_fiber
        detail.append(dict(x1=(float(st[b][0]) if d == 1 else st[b].tolist()),
                           backward_fiber=back, forward_supp=nsupp,
                           dimL=dimL, threshold=1 + d - dimL,
                           fiber_rigid=bool(loc_rigid_fiber),
                           rigid=bool(loc_rigid)))
        rigid = rigid and loc_rigid
    return rigid, detail


# --------------------------------------------------------------------------
# Random 3-time instances (d = 1)
# --------------------------------------------------------------------------

def random_mean_kernel(st1, target_idx, rng, max_terms=3):
    """Random probability weights on the grid with barycenter EXACTLY st1[target_idx].

    Built as a convex mixture of two-point kernels {a, b} with a <= x <= b, so
    the barycenter is exact by construction and the support size varies.
    """
    S = len(st1)
    x = st1[target_idx]
    w = np.zeros(S)
    n = rng.integers(1, max_terms + 1)
    coef = rng.dirichlet(np.ones(n))
    for t in range(n):
        lo = rng.integers(0, target_idx + 1)
        hi = rng.integers(target_idx, S)
        a, b = st1[lo], st1[hi]
        if hi == lo:
            w[lo] += coef[t]
        else:
            p = (x - a) / (b - a)
            w[lo] += coef[t] * (1.0 - p)
            w[hi] += coef[t] * p
    return w / w.sum()


def random_instance(st1, rng, cone_gens, max_terms=3, drift=False):
    """Random (pi01, pi12) for a 3-time chain on the 1-d grid st1."""
    S = len(st1)
    supp0 = rng.choice(S, size=int(rng.integers(1, 4)), replace=False)
    mu0 = np.zeros(S)
    mu0[supp0] = rng.dirichlet(np.ones(len(supp0)))
    pi01 = np.zeros((S, S))
    for a in range(S):
        if mu0[a] <= 1e-12:
            continue
        tgt = a
        if drift and cone_gens is not None and a > 0:
            tgt = int(rng.integers(0, a + 1))
        pi01[a] = mu0[a] * random_mean_kernel(st1, tgt, rng, max_terms)
    mu1 = pi01.sum(axis=0)
    pi12 = np.zeros((S, S))
    for b in range(S):
        if mu1[b] <= 1e-12:
            continue
        tgt = b
        if drift and cone_gens is not None and b > 0:
            tgt = int(rng.integers(0, b + 1))
        pi12[b] = mu1[b] * random_mean_kernel(st1, tgt, rng, max_terms)
    return pi01, pi12


# --------------------------------------------------------------------------
# Cost functionals on paths
# --------------------------------------------------------------------------

def cost_vector(lp, kind, rng=None):
    st, P, N1 = lp.states, lp.path_arr, lp.N1
    x = [st[P[:, k], 0] for k in range(N1)]
    if kind == "european":                       # u(x_N) only
        return x[-1] ** 2
    if kind == "additive":                       # sum_k u_k(x_k)
        return sum((k + 1) * np.abs(x[k]) for k in range(N1))
    if kind == "chain_absdiff":                  # sum_k c(x_k, x_{k+1})
        return sum(np.abs(x[k + 1] - x[k]) for k in range(N1 - 1))
    if kind == "chain_varswap":                  # realized variance
        return sum((x[k + 1] - x[k]) ** 2 for k in range(N1 - 1))
    if kind == "chain_smirrlees":                # sum_k x_k * (x_{k+1})^2 style
        return sum(x[k] * (x[k + 1] ** 2) for k in range(N1 - 1))
    if kind == "lookback_max":                   # genuinely N1-variate
        return -np.max(np.stack(x, axis=1), axis=1)
    if kind == "cross_0N":                       # f(x_0, x_N), non-consecutive
        return -np.abs(x[0] - x[-1])
    if kind == "random":
        return rng.standard_normal(lp.nvar)
    raise ValueError(kind)


# --------------------------------------------------------------------------
# U1 / U2 : the blindness ladder on the note's explicit segment instance
# --------------------------------------------------------------------------

SEG_STATES = np.array([[-2.], [-1.], [0.], [1.], [2.]])
SEG_MU0 = np.array([0.0, 0.5, 0.0, 0.5, 0.0])
SEG_MU1 = np.array([0.25, 0.0, 0.5, 0.0, 0.25])
SEG_MU2 = np.array([0.25, 1.0 / 6, 1.0 / 6, 1.0 / 6, 0.25])


def seg_measure(alpha, S=5):
    """The explicit family P^alpha of the note's section 5 (alpha in [1/6,1/2])."""
    P = np.zeros((S, S, S))
    P[3, 4, 4] = 0.25          # x0=+1 -> x1=+2 -> x2=+2
    P[1, 0, 0] = 0.25          # x0=-1 -> x1=-2 -> x2=-2
    ap = 2.0 / 3 - alpha
    # x0=+1 -> x1=0 -> nu_{+1} = a d_{-1} + (1-2a) d_0 + a d_{+1}
    P[3, 2, 1] = 0.25 * alpha
    P[3, 2, 2] = 0.25 * (1 - 2 * alpha)
    P[3, 2, 3] = 0.25 * alpha
    P[1, 2, 1] = 0.25 * ap
    P[1, 2, 2] = 0.25 * (1 - 2 * ap)
    P[1, 2, 3] = 0.25 * ap
    return P.reshape(-1)


def exp_U1_U2(rng):
    log("=" * 74)
    log("U1/U2  blindness ladder + the explicit segment instance  (martingale, d=1)")
    log("=" * 74)
    lp = PathLP(SEG_STATES, 3, cone_gens=None)
    A_eq, b_eq, A_ub, b_ub = lp.build([SEG_MU0, SEG_MU1, SEG_MU2])
    probes = make_probes(lp, rng)
    targeted = lp.states[lp.path_arr[:, 0], 0] * (lp.path_arr[:, 2] == 3)
    out = {}

    # (a) the feasible set itself
    _, w_feas, _, _ = set_width(A_eq, b_eq, A_ub, b_ub, lp.nvar, probes)
    _, w_feas_t, _, _ = set_width(A_eq, b_eq, A_ub, b_ub, lp.nvar, [targeted])
    log(f"  feasible-set width (max over probes)        = {w_feas:.9f}")
    log(f"  feasible-set width on the targeted probe    = {w_feas_t:.9f} "
        f"(analytic prediction 1/6 = {1/6:.9f})")
    out["feasible_width"] = w_feas
    out["feasible_width_targeted"] = w_feas_t
    out["targeted_prediction"] = 1.0 / 6

    # (b) the explicit alpha-family: feasibility, chain-blindness, separation
    kinds_chain = ["european", "additive", "chain_absdiff", "chain_varswap",
                   "chain_smirrlees"]
    kinds_path = ["lookback_max", "cross_0N", "random"]
    alphas = [1.0 / 6, 1.0 / 4, 1.0 / 3, 1.0 / 2]
    feas_ok, chain_const, path_sep = True, {}, {}
    for a in alphas:
        v = seg_measure(a)
        r1 = np.abs(A_eq @ v - b_eq).max()
        feas_ok = feas_ok and (r1 < 1e-12) and (v.min() > -1e-15)
    log(f"  P^alpha feasible for alpha in {alphas}: {feas_ok}")
    out["seg_family_feasible"] = bool(feas_ok)
    for kind in kinds_chain + kinds_path:
        c = cost_vector(lp, kind, rng)
        vals = [float(c @ seg_measure(a)) for a in alphas]
        spread = max(vals) - min(vals)
        (chain_const if kind in kinds_chain else path_sep)[kind] = spread
        log(f"    cost {kind:<16s} spread over the alpha-segment = {spread:.3e}")
    out["chain_cost_spread"] = chain_const
    out["path_cost_spread"] = path_sep

    # (c) the ladder: optimal-face width per cost
    ladder = {}
    for kind in kinds_chain + kinds_path:
        c = cost_vector(lp, kind, rng)
        V, w, _, msg = face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar, probes)
        Vt, wt, _, _ = face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar, [targeted])
        ladder[kind] = dict(value=V, face_width=w, face_width_targeted=wt)
        verdict = "NON-UNIQUE" if w > 1e-6 else "unique"
        log(f"  cost {kind:<16s} value = {V: .6f}   face width = {w:.3e}   "
            f"[{verdict}]")
    out["ladder"] = ladder
    return out


# --------------------------------------------------------------------------
# U3 : the gauge-rigidity criterion, swept
# --------------------------------------------------------------------------

def exp_U3(rng, n_inst=200, S=7, tol=1e-7):
    log("=" * 74)
    log("U3  gauge-rigidity criterion vs LP-measured gluing width")
    log("    predicted rigid  <=>  at every x1: backward fiber is a Dirac, or")
    log("                          the Q-images of the atoms of pi12(x1,.) are")
    log("                          AFFINELY INDEPENDENT (Lemma 6.1, exact form)")
    log("=" * 74)
    st1 = np.linspace(-3.0, 3.0, S)
    st = st1.reshape(-1, 1)
    out = {}
    for label, cone_gens, drift in [
            ("martingale  K={0}", None, False),
            ("supermart.  K=R_+ (mean-saturating steps)", [np.array([1.0])], False),
            ("supermart.  K=R_+ (with strict drift)", [np.array([1.0])], True)]:
        agree = 0
        both = {"rigid_pred_width0": 0, "free_pred_widthpos": 0,
                "mismatch": []}
        for i in range(n_inst):
            pi01, pi12 = random_instance(st1, rng, cone_gens, drift=drift)
            A_eq, b_eq, A_ub, b_ub, nvar, st2, S2, d = glue_lp(
                st, pi01, pi12, cone_gens)
            probes = glue_probes(st2, S2, d, rng, n_random=3)
            _, w, _, msg = set_width(A_eq, b_eq, A_ub, b_ub, nvar, probes)
            if w is None:
                continue
            pred, detail = predict_glue_rigid(st2, pi01, pi12, cone_gens, d)
            obs_rigid = (w <= tol)
            if pred == obs_rigid:
                agree += 1
                if pred:
                    both["rigid_pred_width0"] += 1
                else:
                    both["free_pred_widthpos"] += 1
            else:
                both["mismatch"].append(dict(i=i, width=float(w),
                                             predicted_rigid=bool(pred),
                                             detail=detail))
        log(f"  {label:<44s} agreement {agree}/{n_inst}   "
            f"(rigid {both['rigid_pred_width0']}, free "
            f"{both['free_pred_widthpos']}, mismatch {len(both['mismatch'])})")
        out[label] = dict(agreement=agree, n=n_inst,
                          rigid=both["rigid_pred_width0"],
                          free=both["free_pred_widthpos"],
                          n_mismatch=len(both["mismatch"]),
                          mismatch_sample=both["mismatch"][:3])
    return out


# --------------------------------------------------------------------------
# U4 : the supermartingale sharpening -- drift destroys rigidity
# --------------------------------------------------------------------------

def _designed_glue(st, pi01, pi12, cone_gens, rng, label, pred_note):
    A_eq, b_eq, A_ub, b_ub, nvar, st2, S2, d = glue_lp(st, pi01, pi12, cone_gens)
    probes = glue_probes(st2, S2, d, rng, n_random=4)
    _, w, _, msg = set_width(A_eq, b_eq, A_ub, b_ub, nvar, probes)
    pred, detail = predict_glue_rigid(st2, pi01, pi12, cone_gens, d)
    obs = "RIGID (unique gluing)" if (w is not None and w <= 1e-7) else \
          f"FREE  (gluing width {w:.4f})" if w is not None else f"infeasible: {msg}"
    ok = (w is not None) and (pred == (w <= 1e-7))
    log(f"  {label:<52s} predicted {'rigid' if pred else 'free ':<5s} | "
        f"observed {obs:<28s} {'PASS' if ok else 'FAIL'}")
    return dict(label=label, predicted_rigid=bool(pred), width=None if w is None else float(w),
                pass_=bool(ok), note=pred_note, detail=detail)


def exp_U4(rng):
    log("=" * 74)
    log("U4  supermartingale sharpening: a 2-point fiber is gauge-rigid for a")
    log("    MEAN-SATURATING step and NOT rigid once the step has strict drift")
    log("=" * 74)
    st1 = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
    st = st1.reshape(-1, 1)
    S = 5
    K = [np.array([1.0])]           # K = R_+, K* = R_+
    # pi01: x0 in {0,1} each 1/2, both mapped to x1 = 0 (supermartingale-admissible)
    pi01 = np.zeros((S, S)); pi01[2, 2] = 0.5; pi01[3, 2] = 0.5
    res = []
    # (A) 2-point fiber, mean-saturating (mean = x1 = 0)
    piA = np.zeros((S, S)); piA[2, 1] = 0.5; piA[2, 3] = 0.5
    res.append(_designed_glue(st, pi01, piA, K, rng,
                              "A  K=R_+, 2-point fiber, mean = x1 (saturating)",
                              "threshold 1+d-0 = 2 >= 2"))
    # (B) 2-point fiber with strict drift (mean = -1 < x1 = 0)
    piB = np.zeros((S, S)); piB[2, 0] = 0.5; piB[2, 2] = 0.5
    res.append(_designed_glue(st, pi01, piB, K, rng,
                              "B  K=R_+, 2-point fiber, mean < x1 (strict drift)",
                              "threshold 1+d-1 = 1 < 2"))
    # (C) same saturating fiber, martingale cone
    res.append(_designed_glue(st, pi01, piA, None, rng,
                              "C  K={0}, 2-point fiber (martingale)",
                              "threshold 1+d-0 = 2 >= 2"))
    # (D) 3-point saturating fiber, martingale cone
    piD = np.zeros((S, S)); piD[2, 1] = 1/3; piD[2, 2] = 1/3; piD[2, 3] = 1/3
    res.append(_designed_glue(st, pi01, piD, None, rng,
                              "D  K={0}, 3-point fiber (martingale)",
                              "threshold 2 < 3"))
    # (E) same 3-point fiber under K = R_+ (still saturating)
    res.append(_designed_glue(st, pi01, piD, K, rng,
                              "E  K=R_+, 3-point saturating fiber",
                              "threshold 2 < 3"))
    return res


# --------------------------------------------------------------------------
# U5 : the R^d count -- the rigidity threshold is d+1, not 2
# --------------------------------------------------------------------------

def exp_U5(rng):
    log("=" * 74)
    log("U5  R^d count: for K = {0} the rigidity threshold is 1 + d = 3 in d = 2")
    log("=" * 74)
    xs = [-2.0, -1.0, 0.0, 1.0, 2.0]
    ys = [-1.0, 0.0, 1.0]
    st = np.array([[x, y] for x in xs for y in ys])
    S = len(st)
    ind = {tuple(p): i for i, p in enumerate(st)}
    pi01 = np.zeros((S, S))
    pi01[ind[(1.0, 0.0)], ind[(0.0, 0.0)]] = 0.25
    pi01[ind[(1.0, 0.0)], ind[(2.0, 0.0)]] = 0.25
    pi01[ind[(-1.0, 0.0)], ind[(0.0, 0.0)]] = 0.25
    pi01[ind[(-1.0, 0.0)], ind[(-2.0, 0.0)]] = 0.25
    res = []
    fibers = {
        "2-point fiber  (|supp| = 2 <= 3)":
            [((1.0, 0.0), 0.25), ((-1.0, 0.0), 0.25)],
        "3-point fiber  (|supp| = 3 <= 3 = d+1)":
            [((1.0, 0.0), 0.25), ((-1.0, 1.0), 0.125), ((-1.0, -1.0), 0.125)],
        "4-point fiber  (|supp| = 4 >  3 = d+1)":
            [((1.0, 0.0), 0.125), ((-1.0, 0.0), 0.125),
             ((0.0, 1.0), 0.125), ((0.0, -1.0), 0.125)],
        "3-point COLLINEAR fiber (|supp| = 3 <= 3 but not affinely indep.)":
            [((1.0, 0.0), 1/6), ((0.0, 0.0), 1/6), ((-1.0, 0.0), 1/6)],
    }
    for lab, fib in fibers.items():
        pi12 = np.zeros((S, S))
        pi12[ind[(2.0, 0.0)], ind[(2.0, 0.0)]] = 0.25
        pi12[ind[(-2.0, 0.0)], ind[(-2.0, 0.0)]] = 0.25
        for pt, m in fib:
            pi12[ind[(0.0, 0.0)], ind[pt]] = m
        res.append(_designed_glue(st, pi01, pi12, None, rng, lab, "d = 2"))
    return res


# --------------------------------------------------------------------------
# U6 : dual (superhedge) uniqueness when the primal optimizer is not unique
# --------------------------------------------------------------------------

def dual_face_width(c, A_eq, b_eq, A_ub, b_ub, nvar, path_idx, tol=1e-9):
    """Width of the SUPERHEDGE FUNCTION h = A_eq'y + A_ub'u over the dual
    optimal face.  h is invariant under the two known dual gauge moves
    (adding constants summing to zero across maturities; moving a linear
    payoff between maturities against a dynamic trade), so its width is a
    gauge-invariant measure of hedge non-uniqueness.
    """
    ne = A_eq.shape[0]
    nu = 0 if A_ub is None else A_ub.shape[0]
    blocks = [(-A_eq.T)] + ([(-A_ub.T)] if nu else [])
    Ad = spvstack(blocks).tocsr() if len(blocks) > 1 else blocks[0].tocsr()
    bd = -np.asarray(c, dtype=float)
    obj = np.concatenate([b_eq] + ([b_ub] if nu else []))
    bounds = [(None, None)] * ne + [(0, None)] * nu
    r = linprog(obj, A_ub=Ad, b_ub=bd, bounds=bounds, method="highs")
    if not r.success:
        return None, None, r.message
    D = r.fun
    Aeq_extra = coo_matrix(obj.reshape(1, -1))
    Ad2 = spvstack([Ad, Aeq_extra]).tocsr()
    bd2 = np.concatenate([bd, np.array([D + tol])])
    hrows = spvstack(blocks).tocsr() * (-1.0)      # h = A_eq'y + A_ub'u
    width = 0.0
    for p in path_idx:
        row = np.asarray(hrows[p].todense()).ravel()
        rmax = linprog(-row, A_ub=Ad2, b_ub=bd2, bounds=bounds, method="highs")
        rmin = linprog(row, A_ub=Ad2, b_ub=bd2, bounds=bounds, method="highs")
        if rmax.success and rmin.success:
            width = max(width, (-rmax.fun) - rmin.fun)
    return D, width, "ok"


def exp_U6(rng):
    log("=" * 74)
    log("U6  is the SUPERHEDGE unique when the optimal model is not?")
    log("=" * 74)
    lp = PathLP(SEG_STATES, 3, cone_gens=None)
    A_eq, b_eq, A_ub, b_ub = lp.build([SEG_MU0, SEG_MU1, SEG_MU2])
    probes = make_probes(lp, rng)
    # probe the hedge on the paths that actually carry mass in the segment family
    carry = np.nonzero(seg_measure(0.3) > 1e-12)[0].tolist()
    extra = rng.choice(lp.nvar, size=10, replace=False).tolist()
    path_idx = sorted(set(carry + extra))
    out = {}
    for kind in ["chain_absdiff", "chain_varswap", "lookback_max", "random"]:
        c = cost_vector(lp, kind, rng)
        V, wprim, _, _ = face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar, probes)
        D, wdual, msg = dual_face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar,
                                        path_idx)
        gap = None if (V is None or D is None) else abs(V - D)
        log(f"  cost {kind:<16s} P = {V: .6f}  D = {D: .6f}  |P-D| = {gap:.2e}   "
            f"primal face {wprim:.3e}   hedge face {wdual:.3e}")
        out[kind] = dict(P=V, D=D, duality_gap=gap, primal_face_width=wprim,
                         hedge_face_width=wdual)
    return out


# --------------------------------------------------------------------------
# U7 : sweep -- primal face width vs hedge face width
# --------------------------------------------------------------------------

def optimal_face_interior(c, A_eq, b_eq, A_ub, b_ub, nvar, rng, k=8, tol=1e-9):
    """A relative-interior point of the optimal face: the average of the
    maximisers/minimisers of k random probes over that face.  Its support is
    exactly U = union of the supports of ALL optimal models."""
    res = _lp(-np.asarray(c, dtype=float), A_eq, b_eq, A_ub, b_ub, nvar)
    if not res.success:
        return None, None
    V = -res.fun
    crow = coo_matrix(-np.asarray(c, dtype=float).reshape(1, -1))
    if A_ub is None:
        A_ub2, b_ub2 = crow.tocsr(), np.array([-(V - tol)])
    else:
        A_ub2 = spvstack([A_ub, crow]).tocsr()
        b_ub2 = np.concatenate([b_ub, np.array([-(V - tol)])])
    pts = [res.x]
    for _ in range(k):
        psi = rng.standard_normal(nvar)
        for sgn in (1.0, -1.0):
            r = _lp(sgn * psi, A_eq, b_eq, A_ub2, b_ub2, nvar)
            if r.success:
                pts.append(r.x)
    return V, np.mean(np.array(pts), axis=0)


def exp_U7(rng, n_inst=30, S=5, tol=1e-6):
    log("=" * 74)
    log("U7  sweep: primal optimal-face width vs superhedge-face width, split")
    log("    ON-support / OFF-support.  Proposition H predicts the ON-support")
    log("    hedge width is ALWAYS 0 (complementary slackness), while the")
    log("    OFF-support part of the hedge is genuinely free.")
    log("=" * 74)
    st1 = np.linspace(-2.0, 2.0, S)
    st = st1.reshape(-1, 1)
    tab = {"primal_nonunique": 0, "primal_unique": 0,
           "on_support_hedge_nonunique": 0, "off_support_hedge_nonunique": 0}
    rows = []
    for i in range(n_inst):
        pi01, pi12 = random_instance(st1, rng, None, drift=False)
        mu0 = pi01.sum(axis=1); mu1 = pi01.sum(axis=0); mu2 = pi12.sum(axis=0)
        lp = PathLP(st, 3, cone_gens=None)
        A_eq, b_eq, A_ub, b_ub = lp.build([mu0, mu1, mu2])
        probes = make_probes(lp, rng, n_random=3)
        for kind in ["chain_absdiff", "random"]:
            c = cost_vector(lp, kind, rng)
            V, wp, _, _ = face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar, probes)
            if V is None:
                continue
            _, interior = optimal_face_interior(c, A_eq, b_eq, A_ub, b_ub,
                                                lp.nvar, rng)
            if interior is None:
                continue
            on = np.nonzero(interior > 1e-7)[0].tolist()
            off = np.nonzero(interior <= 1e-9)[0].tolist()
            off = off[:: max(1, len(off) // 20)][:20]
            D, w_on, _ = dual_face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar, on,
                                         tol=1e-12)
            _, w_off, _ = dual_face_width(c, A_eq, b_eq, A_ub, b_ub, lp.nvar, off,
                                          tol=1e-12)
            if D is None:
                continue
            pn = wp > tol
            tab["primal_nonunique" if pn else "primal_unique"] += 1
            if w_on is not None and w_on > tol:
                tab["on_support_hedge_nonunique"] += 1
            if w_off is not None and w_off > tol:
                tab["off_support_hedge_nonunique"] += 1
            rows.append(dict(i=i, cost=kind, P=float(V), D=float(D),
                             primal_width=float(wp), n_on=len(on),
                             hedge_width_on=float(w_on),
                             hedge_width_off=float(w_off)))
    for k, v in tab.items():
        log(f"    {k:<40s} {v}")
    log(f"    (total LP instances scored: {len(rows)})")
    log("    max ON-support hedge width over the sweep: "
        f"{max([r[chr(39)+chr(39)] if False else r['hedge_width_on'] for r in rows], default=0.0):.3e}")
    return dict(table=tab, n_inst=n_inst, n_scored=len(rows), sample=rows[:6])


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main():
    t0 = time.time()
    rng = np.random.default_rng(20260822)
    results = {}
    results["U1_U2_blindness_ladder"] = exp_U1_U2(rng)
    results["U3_rigidity_sweep"] = exp_U3(rng, n_inst=200, S=7)
    results["U4_supermartingale_drift"] = exp_U4(rng)
    results["U5_Rd_count"] = exp_U5(rng)
    results["U6_hedge_uniqueness"] = exp_U6(rng)
    results["U7_hedge_sweep"] = exp_U7(rng, n_inst=30, S=5)
    wall = time.time() - t0
    results["wall_seconds"] = round(wall, 1)
    log("")
    log(f"total wall time {wall:.1f} s")
    with open(os.path.join(RESULTS, "p19_uniqueness_results.json"), "w") as f:
        json.dump(results, f, indent=1, default=float)
    with open(os.path.join(RESULTS, "p19_uniqueness_run_log.txt"), "w") as f:
        f.write("\n".join(LOG_LINES) + "\n")


if __name__ == "__main__":
    main()
