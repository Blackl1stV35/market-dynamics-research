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
def nu_from_vix(theta, F_vix, m, method="A", slice_=None):
    """
    Atoms (y_l, nu_l) of  Y_W = -(1/2) (VIX_W/100)^2 tau,  from the real VIX
    option marginal.  y is strictly negative and strictly DECREASING in VIX, so
    the transform is applied atom-wise (exact, no Jensen error).
    """
    Vg, q = VM.vmarg(theta, F_vix, m, method=method, slice_=slice_)
    y = -0.5 * np.asarray(Vg, dtype=float)
    order = np.argsort(y)
    return y[order], np.asarray(q, dtype=float)[order]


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
               margin=1e-12, solver_opts=None):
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
    val = -res.fun if maximise else res.fun
    plan3 = res.x.reshape(na, m, nb)
    return dict(ok=True, value=float(val), plan=plan3.sum(axis=1), plan3=plan3,
                mode=mode, wall=wall, nrows=A_eq.shape[0], ncols=nv,
                nnz=int(A_eq.nnz), **info)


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
        a_grid = np.linspace(y.min() - 1e-6, y.max() + 1e-6, n_thresh)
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
