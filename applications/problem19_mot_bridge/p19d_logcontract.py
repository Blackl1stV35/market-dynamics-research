"""
Problem 19 applied bridge, round 3: the CORRECT way to put a real VIX quote into
the chain-decomposed SMOT LP.

THE FORMULATION, AND WHY THE OBVIOUS ONE IS WRONG
--------------------------------------------------
A VIX quote at date W is, by the CBOE formula's own replication identity, a
statement about a CONDITIONAL expectation:

    E^Q[ ln X_E - ln X_W | F_W ]  =  -(1/2) (VIX_W/100)^2 tau  =:  Y_W ,        (C)
    E = W + 30 calendar days,  tau = 30/365,  X_t := S_t / F(t).

The previous attempt tried to bolt "the marginal law of VIX_W" onto the mixed
cone K = R^p_+ x {0}^q of attempt 4 as an extra UNCONDITIONAL coordinate.  That
is provably worthless here, twice over:

  * attempt 4, Theorem 6.1 (the collapse theorem): once joint marginals are
    quoted and are <=_K-ordered, the martingale constraint on the martingale
    coordinates is not an extra restriction at all -- S_K(mu) = S_{R^d_+}(mu).
    Round 1's section 8.2 observed exactly this collapse on the real SPX data.
  * an unconditional marginal of a NEW coordinate says nothing about the
    conditional law of S_E given F_W, which is the only thing (C) is about.

The repair implemented here keeps VIX_W as a coordinate but attaches it to the
SPX chain through (C) rather than through a cone.  Concretely, at date W the
state is the PAIR (X_W, Y_W), and we impose

    (M)   E[ X_E            | X_W, Y_W ]  =  X_W          (martingale)
    (L)   E[ ln(X_E / X_W)  | X_W, Y_W ]  =  Y_W          (the VIX identity)
    (N)   law(Y_W)  =  nu                                  (VIX option marginal)

(M) and (L) are EXACT, not relaxations: sigma(X_W, Y_W) is a sub-sigma-algebra
of F_W, so taking E[ . | X_W, Y_W ] of (C) and of the martingale property gives
them back verbatim.  Every one of the three is LINEAR in the joint law of
(X_W, Y_W, X_E), so the whole thing is still an LP.

WHERE THIS SITS IN THE PROVEN THEORY
------------------------------------
  * ln(x_E / x_W) = ln x_E - ln x_W is a two-time-point CHAIN COST which happens
    to split into single-maturity legs, i.e. it is an element of attempt 7's
    ENLARGED static class Lambda^T_mu (Definition 2.2).  Attempt 7's Remark 2.3
    enlarged Lambda^T to Lambda^T_mu for exactly this reason: "a variance swap is
    hedged with a power/log contract ... not with a finite book of linear-growth
    payoffs".  So the log contract is a legal dual instrument.
  * attempt 7, Lemma 2.4(i) -- "a growth gauge is priced identically by EVERY
    feasible model", E^P[Phi] = ||Phi||_mu -- applied to Phi = +/-(ln x_E - ln x_W)
    says E^P[ ln X_E - ln X_W ] = mu_E(ln) - mu_W(ln) for every feasible P.  That
    is a THEOREM, and it is why the MEAN of (C) carries exactly zero information
    about the transport plan and is instead a hard feasibility condition between
    the SPX and VIX markets.  See section 5 of the note.
  * the chain decomposition of round 1 section 5.2 survives, because (M),(L),(N)
    constrain only the leg-(W,E) block; see `chain_bound_vix` and the note's
    Lemma 4.1.

TWO CONSTRAINT MODES
--------------------
  "per_l"  : (M) per (i,l) and (L) aggregated over i within each l, i.e.
             E[ln(X_E/X_W) | Y_W] = Y_W.  Exact (coarser conditioning), and
             completely free of grid artefacts.  Provably equivalent in strength
             to the convex-order relaxation  nu <=_cx law(ln(X_E/X_W)).
  "per_il" : additionally (L) per (i,l) wherever the discrete grid can represent
             it.  Strictly stronger.  A cell (i,l) is representable iff
                 chord_i - ln u_i  <=  y_l  <=  interp_i - ln u_i,
             where chord_i / interp_i are the lower-convex / upper-concave
             envelopes of ln over the v-grid at u_i (ln is concave, so the lower
             envelope is the single chord from v_min to v_max).  Cells outside
             that window are dropped from (L) -- they keep only the aggregated
             row -- so the constraint set is always a SUBSET of the true one and
             the resulting bound is always a valid OUTER bound.
"""

import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack

import p19d_vixmarg as VM

TAU = VM.TAU


# ----------------------------------------------------------------- the nu atoms
def nu_from_vix(theta, F_vix, m, u_tail=2e-4, k_cap=None):
    """
    Atoms (y_l, nu_l) of  Y_W = -(1/2) (VIX_W/100)^2 tau,  from the real VIX
    option marginal.

    IMPORTANT -- the discretisation is done in the V = (VIX/100)^2 tau
    coordinate, NOT in the VIX coordinate.  The stray draft's `vmarg` built a
    quantile grid on VIX levels (endpoints = conditional tail means OF VIX) and
    then transformed the atoms; that preserves E[VIX] but NOT E[V], and E[V] is
    precisely the quantity feasibility hangs on (attempt 7 Lemma 2.4(i)).
    Measured at m = 12 the VIX-coordinate route overstated |mean(nu)| by 35%.
    Building the quantile grid in V and setting its endpoints to the conditional
    tail means OF V makes the barycentric projection mean-exact in V.

    k_cap : optionally truncate the SVI extrapolation of the VIX smile at
            |k| <= k_cap (k = ln(VIX/F_vix)) and renormalise, so the extreme
            atoms are not pure extrapolation.  Reported, never silent.
    """
    if k_cap is None:
        kg = VM.KGRID_VIX
    elif np.isscalar(k_cap):
        kg = VM.KGRID_VIX[np.abs(VM.KGRID_VIX) <= k_cap]
    else:
        klo, khi = k_cap
        kg = VM.KGRID_VIX[(VM.KGRID_VIX >= klo) & (VM.KGRID_VIX <= khi)]
    pk = VM.svi_density_k(kg, theta)
    w = np.concatenate([[0.0], 0.5 * (pk[1:] + pk[:-1]) * np.diff(kg)])
    w = w / w.sum()
    lev = F_vix * np.exp(kg)
    Vf = (lev / 100.0) ** 2 * TAU                      # fine atoms in V
    Vc = np.concatenate([[Vf[0]], 0.5 * (Vf[1:] + Vf[:-1])])
    EV = float(w @ Vc)

    cdf = np.cumsum(w)
    us = np.linspace(u_tail, 1.0 - u_tail, m)
    g = np.interp(us, cdf, Vc)
    for side, uu, slot in (("lo", u_tail, 0), ("hi", 1.0 - u_tail, -1)):
        msk = cdf <= uu if side == "lo" else cdf >= uu
        if msk.sum() >= 2 and w[msk].sum() > 0:
            g[slot] = float((w[msk] @ Vc[msk]) / w[msk].sum())
    g = np.unique(np.round(g, 14))

    Vcl = np.clip(Vc, g[0], g[-1])
    jj = np.clip(np.searchsorted(g, Vcl) - 1, 0, len(g) - 2)
    lam = (Vcl - g[jj]) / (g[jj + 1] - g[jj])
    q = np.zeros(len(g))
    np.add.at(q, jj, w * (1.0 - lam))
    np.add.at(q, jj + 1, w * lam)
    q = q / q.sum()
    y = -0.5 * g
    order = np.argsort(y)
    return y[order], q[order], dict(EV_cont=EV, EV_disc=float(q @ g),
                                    n_atoms=len(g), k_cap=k_cap,
                                    k_lo=float(kg[0]), k_hi=float(kg[-1]),
                                    V_min=float(g[0]), V_max=float(g[-1]),
                                    vix_min=float(100 * np.sqrt(g[0] / TAU)),
                                    vix_max=float(100 * np.sqrt(g[-1] / TAU)))


def rescale_nu(y, nu, target_mean, mode="mult"):
    """
    Move nu's mean onto `target_mean` while preserving its SHAPE.

    Needed because feasibility of the joint LP requires  E[Y_W] = mu_E(ln) -
    mu_W(ln)  EXACTLY (attempt 7 Lemma 2.4(i)), and the two markets do not agree
    to machine precision -- nor does the discretised SPX marginal agree with its
    own continuum value.  Reported, never hidden.
      mult : y -> y * (target/mean)   -- variance rescaling; preserves the
             coefficient of variation of the forward-variance law exactly.
      add  : y -> y + (target-mean)   -- level shift; preserves the centred law
             (hence the variance) exactly.
    """
    m0 = float(nu @ y)
    if mode == "mult":
        s = target_mean / m0
        return y * s, dict(mode="mult", mean_before=m0, factor=float(s))
    d = target_mean - m0
    return y + d, dict(mode="add", mean_before=m0, shift=float(d))


# ------------------------------------------------------- representability window
def cell_window(u, v):
    """
    (lo_i, hi_i) = the range of achievable  E[ln(v/u_i)]  over distributions on
    the v-grid with mean u_i.  ln is concave, so
      lo_i = chord(v_min -> v_max) at u_i, minus ln u_i   (lower convex envelope)
      hi_i = piecewise-linear interpolation of ln v at u_i, minus ln u_i.
    """
    lv = np.log(v)
    lo = (lv[0] + (u - v[0]) * (lv[-1] - lv[0]) / (v[-1] - v[0])) - np.log(u)
    hi = np.interp(u, v, lv) - np.log(u)
    return lo, hi


# ----------------------------------------------------------------------- the LP
def leg_lp_vix(u, qu, v, qv, y, nu, fmat, mode="per_il", maximise=True,
               margin=1e-12, solver_opts=None, minimise_slack=False):
    """
    sup / inf of E[f(X_W, X_E)] over joint laws of (X_W, Y_W, X_E) with
      marginals qu (on u), nu (on y), qv (on v),
      E[X_E | X_W, Y_W] = X_W,
      and the VIX log-contract identity in the requested mode.
    Variable order: x[(i*m + l)*nb + j].
    """
    na, nb, m = len(u), len(v), len(y)
    nv = na * m * nb
    idx = np.arange(nv)
    j = idx % nb
    il = idx // nb
    i = il // m
    l = il % m

    rows = []
    rhs = []

    # A: X_W marginal
    rows.append(coo_matrix((np.ones(nv), (i, idx)), shape=(na, nv)))
    rhs.append(np.asarray(qu, float))
    # B: X_E marginal
    rows.append(coo_matrix((np.ones(nv), (j, idx)), shape=(nb, nv)))
    rhs.append(np.asarray(qv, float))
    # C: Y_W marginal (the VIX option information)
    rows.append(coo_matrix((np.ones(nv), (l, idx)), shape=(m, nv)))
    rhs.append(np.asarray(nu, float))
    # D: martingale, per (i, l)
    rows.append(coo_matrix((v[j] - u[i], (il, idx)), shape=(na * m, nv)))
    rhs.append(np.zeros(na * m))

    r = np.log(v)[j] - np.log(u)[i]          # ln(X_E / X_W) for every column
    dev = r - y[l]

    info = {}
    if mode == "per_l":
        rows.append(coo_matrix((dev, (l, idx)), shape=(m, nv)))
        rhs.append(np.zeros(m))
        info["n_log_rows"] = m
    elif mode == "per_il":
        lo, hi = cell_window(u, v)
        ok = (y[None, :] >= lo[:, None] + margin) & (y[None, :] <= hi[:, None] - margin)
        okflat = ok.reshape(-1)
        keep = np.where(okflat)[0]
        remap = -np.ones(na * m, dtype=np.int64)
        remap[keep] = np.arange(len(keep))
        sel = okflat[il]
        rows.append(coo_matrix((dev[sel], (remap[il[sel]], idx[sel])),
                               shape=(len(keep), nv)))
        rhs.append(np.zeros(len(keep)))
        # the aggregated row is ALWAYS imposed too (it is implied by the full
        # per-(i,l) family, and it is what carries the dropped cells' content)
        rows.append(coo_matrix((dev, (l, idx)), shape=(m, nv)))
        rhs.append(np.zeros(m))
        excl = (~ok)
        info["n_log_rows"] = int(len(keep)) + m
        info["n_cells_total"] = int(na * m)
        info["n_cells_dropped"] = int(excl.sum())
        info["dropped_mass"] = float((np.asarray(qu)[:, None]
                                      * np.asarray(nu)[None, :])[excl].sum())
    elif mode == "none":
        info["n_log_rows"] = 0
    else:
        raise ValueError(mode)

    A_eq = vstack(rows).tocsr()
    b_eq = np.concatenate(rhs)
    c = fmat[i, j]
    c = -c if maximise else c.astype(float)

    if minimise_slack:
        # Diagnostic: how far from feasible is the per-(i,l) system, in absolute
        # probability-weighted log-return units?  Signed slack (s+ - s-) is added to
        # every log row EXCEPT the aggregate ones, and its L1 norm is minimised.
        # A minimum of 0 means the model is feasible and the solver merely tripped
        # on degeneracy; a strictly positive minimum is a genuine obstruction.
        nlog = A_eq.shape[0] - (na + nb + m + na * m)
        n_agg = m if mode == "per_il" else 0
        nfree = nlog - n_agg
        top = coo_matrix((na + nb + m + na * m, 2 * nfree))
        eye = coo_matrix((np.concatenate([np.ones(nfree), -np.ones(nfree)]),
                          (np.concatenate([np.arange(nfree), np.arange(nfree)]),
                           np.arange(2 * nfree))), shape=(nfree, 2 * nfree))
        bot = coo_matrix((n_agg, 2 * nfree))
        from scipy.sparse import hstack as _h
        A_eq = _h([A_eq, vstack([top, eye, bot])]).tocsr()
        c = np.concatenate([np.zeros(nv), np.ones(2 * nfree)])

    opts = dict(presolve=True)
    if solver_opts:
        opts.update(solver_opts)
    t0 = time.time()
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs",
                  options=opts)
    if not res.success:
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs",
                      options={"presolve": False})
    wall = time.time() - t0
    if not res.success:
        return dict(ok=False, status=res.message, mode=mode, wall=wall,
                    nrows=A_eq.shape[0], ncols=nv, **info)
    if minimise_slack:
        s = res.x[nv:]
        k2 = len(s) // 2
        viol = s[:k2] - s[k2:]
        return dict(ok=True, mode=mode, wall=wall, min_total_slack=float(res.fun),
                    max_abs_row_slack=float(np.abs(viol).max()) if k2 else 0.0,
                    n_slack_rows=int(k2), nrows=A_eq.shape[0], ncols=nv, **info)
    val = -res.fun if maximise else res.fun
    plan3 = res.x.reshape(na, m, nb)
    dual = np.asarray(res.eqlin.marginals, float)
    dval = float(b_eq @ dual)
    out = dict(ok=True, value=float(val), plan=plan3.sum(axis=1), plan3=plan3,
               mode=mode, wall=wall, nrows=A_eq.shape[0], ncols=nv,
               nnz=int(A_eq.nnz),
               dual_value=(-dval if maximise else dval),
               dual_gap=float((-dval if maximise else dval) - val),
               # the multipliers on the (N) rows are the prices of the VIX-linked
               # dual instruments: what the hedger pays for the VIX marginal
               nu_duals=dual[na + nb: na + nb + m].tolist(),
               **info)
    return out


# ------------------------------------------------------- the two-sided sandwich
def sandwich_targets(y, nu, a_grid):
    return np.array([float(nu @ np.maximum(y - a, 0.0)) for a in a_grid])


def leg_lp_sandwich(u, qu, v, qv, y, nu, fmat, maximise=True, n_thresh=80,
                    sides=("lo", "hi"), a_grid=None, return_m=False, retry=True):
    """
    THE CONSTRAINT WITH TEETH.  Two exact consequences of the CBOE identity, both
    linear in the (X_W, X_E) pair law, sandwiching the VIX law nu:

        law( E[ln(X_E/X_W) | X_W] )   <=_cx   nu   <=_cx   law( ln(X_E/X_W) ) .

    LEFT:  E[R|X_W] = E[ E[R|F_W] | X_W ] = E[Y_W|X_W], a further conditioning of
           Y_W, so conditional Jensen gives <=_cx nu.  Financially: the SPX
           smile's own X_W-conditional 30-day forward log-variance cannot be MORE
           dispersed than the VIX option market says the forward variance is.
    RIGHT: R has conditional mean Y_W given F_W, so nu <=_cx law(R) (Strassen).

    Both are imposed as call-price dominance on a threshold grid, plus the single
    mean equality.  The LEFT side needs auxiliary variables:
        s_{ik} >= m_i - a_k qu_i,  s_{ik} >= 0,  sum_i s_{ik} <= nu((.-a_k)^+),
    with m_i := sum_j pi_ij r_ij  (the UNnormalised conditional log-mean), since
    qu_i (m_i/qu_i - a_k)^+ = (m_i - a_k qu_i)^+.
    """
    na, nb = len(u), len(v)
    nvp = na * nb
    idx = np.arange(nvp)
    ii, jj = np.divmod(idx, nb)
    r = np.log(v)[jj] - np.log(u)[ii]

    if a_grid is None:
        a_grid = np.unique(np.concatenate([
            y, np.linspace(y.min(), y.max(), n_thresh)]))
    K = len(a_grid)
    C = sandwich_targets(y, nu, a_grid)
    use_hi = "hi" in sides
    # Rows the DISCRETISATION forces to m_i = 0 -- i.e. rows whose martingale
    # constraint admits only the absorbing coupling (u_i at a grid endpoint) --
    # cannot represent any y in nu's support.  Since every term of the left-side
    # sum is >= 0, deleting such a row from the sum only WEAKENS the constraint,
    # so the bound stays a valid outer bound.  Their mu_W mass is reported.
    lo_env, _ = cell_window(u, v)
    keep_rows = lo_env <= y.max()
    excl_mass = float(np.asarray(qu, float)[~keep_rows].sum())
    naux = na * K if use_hi else 0
    nv = nvp + naux

    def pad(M):
        return coo_matrix((M.data, (M.row, M.col)), shape=(M.shape[0], nv))

    eq_rows = [pad(coo_matrix((np.ones(nvp), (ii, idx)), shape=(na, nvp))),
               pad(coo_matrix((np.ones(nvp), (jj, idx)), shape=(nb, nvp))),
               pad(coo_matrix((v[jj] - u[ii], (ii, idx)), shape=(na, nvp))),
               pad(coo_matrix((r, (np.zeros(nvp, int), idx)), shape=(1, nvp)))]
    b_eq = np.concatenate([np.asarray(qu, float), np.asarray(qv, float),
                           np.zeros(na), [float(nu @ y)]])

    ub_rows, b_ub = [], []
    if "lo" in sides:
        # sum_ij pi_ij (r_ij - a_k)^+ >= C_k   ->   -(...) <= -C_k
        P = np.maximum(r[None, :] - a_grid[:, None], 0.0)
        ub_rows.append(coo_matrix(np.hstack([-P, np.zeros((K, naux))])))
        b_ub.append(-C)
    if use_hi:
        # a_k qu_i - m_i - s_ik <= 0        (na*K rows)
        rr = np.repeat(np.arange(na * K), nb)
        cc = np.tile(idx.reshape(na, nb), (K, 1)).reshape(-1)
        # row (k*na + i) uses columns of block i
        rowid = (np.repeat(np.arange(K), na * nb)
                 * na + np.tile(np.repeat(np.arange(na), nb), K))
        colid = np.tile(idx, K)
        #   m_i - s_ik <= a_k qu_i     <=>     s_ik >= (m_i - a_k qu_i)
        dat = np.tile(r, K)
        M1 = coo_matrix((dat, (rowid, colid)), shape=(na * K, nvp))
        srow = np.arange(na * K)
        scol = nvp + np.arange(na * K)
        M2 = coo_matrix((-np.ones(na * K), (srow, scol)), shape=(na * K, nv))
        M1 = coo_matrix((M1.data, (M1.row, M1.col)), shape=(na * K, nv))
        ub_rows.append((M1 + M2).tocoo())
        b_ub.append(np.repeat(a_grid, na) * np.tile(np.asarray(qu, float), K))
        # sum_{i kept} s_ik <= C_k          (K rows)
        kmask = np.tile(keep_rows.astype(float), K)
        M3 = coo_matrix((kmask, (np.repeat(np.arange(K), na), scol)), shape=(K, nv))
        ub_rows.append(M3)
        b_ub.append(C)
        del rr, cc

    c = np.zeros(nv)
    c[:nvp] = fmat[ii, jj]
    c = -c if maximise else c
    t0 = time.time()
    kw = dict(A_eq=vstack(eq_rows).tocsr(), b_eq=b_eq, bounds=(0, None),
              method="highs")
    if ub_rows:
        kw["A_ub"] = vstack(ub_rows).tocsr()
        kw["b_ub"] = np.concatenate(b_ub)
    res = linprog(c, **kw)
    if not res.success and retry:
        # only for razor-thin FEASIBLE faces; on a genuinely infeasible model the
        # presolve-off path can run for many minutes, so feasibility TESTS pass
        # retry=False (see run_vix_chain.py C3)
        res = linprog(c, options={"presolve": False}, **kw)
    wall = time.time() - t0
    if not res.success:
        return dict(ok=False, status=res.message, wall=wall, sides=list(sides),
                    n_thresh=K, ncols=nv,
                    n_rows_excluded=int((~keep_rows).sum()), excluded_mass=excl_mass)
    val = -res.fun if maximise else res.fun
    plan = res.x[:nvp].reshape(na, nb)
    dv = float(b_eq @ np.asarray(res.eqlin.marginals, float))
    if ub_rows:
        dv += float(np.concatenate(b_ub) @ np.asarray(res.ineqlin.marginals, float))
    dv = -dv if maximise else dv
    out = dict(ok=True, value=float(val), plan=plan, wall=wall, sides=list(sides),
               n_thresh=K, ncols=nv, nrows=kw["A_eq"].shape[0]
               + (kw["A_ub"].shape[0] if ub_rows else 0),
               dual_value=dv, dual_gap=dv - float(val),
               n_rows_excluded=int((~keep_rows).sum()), excluded_mass=excl_mass)
    if return_m:
        with np.errstate(invalid="ignore", divide="ignore"):
            mi = (plan * r.reshape(na, nb)).sum(axis=1) / np.maximum(qu, 1e-300)
        out["m_of_u"] = mi
    return out


# ------------------------------------------- the small convex-order cross-check
def leg_lp_convex_order(u, qu, v, qv, y, nu, fmat, maximise=True, a_grid=None,
                        n_thresh=240):
    """
    The (na*nb)-variable relaxation:  martingale coupling of (qu, qv) subject to
      E[ ln(X_E/X_W) ] = mean(nu)          (the tower identity)
      E[ (ln(X_E/X_W) - a)^+ ] >= nu((.-a)^+)   for a grid of a
    i.e. exactly  nu <=_cx law(ln(X_E/X_W)).  Provably the same feasible VALUE as
    mode "per_l" above (note Lemma 4.2); used as an independent cross-check and
    as a much cheaper convergence probe.
    """
    na, nb = len(u), len(v)
    nv = na * nb
    idx = np.arange(nv)
    ii, jj = np.divmod(idx, nb)
    r = np.log(v)[jj] - np.log(u)[ii]

    rows = [coo_matrix((np.ones(nv), (ii, idx)), shape=(na, nv)),
            coo_matrix((np.ones(nv), (jj, idx)), shape=(nb, nv)),
            coo_matrix((v[jj] - u[ii], (ii, idx)), shape=(na, nv)),
            coo_matrix((r, (np.zeros(nv, dtype=int), idx)), shape=(1, nv))]
    rhs = [np.asarray(qu, float), np.asarray(qv, float), np.zeros(na),
           np.array([float(nu @ y)])]

    if a_grid is None:
        # the atoms of nu are the kinks of its own call function; a uniform grid
        # alone resolves them badly because law(V_W) is heavily right-skewed
        a_grid = np.unique(np.concatenate([
            y, np.linspace(y.min() - 1e-6, y.max() + 1e-6, n_thresh),
            np.quantile(r, np.linspace(0.0, 1.0, 61))]))
    # >= constraints -> negate for A_ub x <= b_ub
    payoff = np.maximum(r[None, :] - a_grid[:, None], 0.0)
    target = np.array([float(nu @ np.maximum(y - a, 0.0)) for a in a_grid])
    A_ub = coo_matrix(-payoff)
    b_ub = -target

    c = fmat[ii, jj]
    c = -c if maximise else c.astype(float)
    t0 = time.time()
    res = linprog(c, A_ub=A_ub.tocsr(), b_ub=b_ub, A_eq=vstack(rows).tocsr(),
                  b_eq=np.concatenate(rhs), bounds=(0, None), method="highs")
    if not res.success:
        res = linprog(c, A_ub=A_ub.tocsr(), b_ub=b_ub, A_eq=vstack(rows).tocsr(),
                      b_eq=np.concatenate(rhs), bounds=(0, None), method="highs",
                      options={"presolve": False})
    if not res.success:
        return dict(ok=False, status=res.message, wall=time.time() - t0)
    val = -res.fun if maximise else res.fun
    return dict(ok=True, value=float(val), plan=res.x.reshape(na, nb),
                wall=time.time() - t0, n_thresh=len(a_grid))
