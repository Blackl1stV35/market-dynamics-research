"""
Problem 19, attempt 7 -- discrete LP tests of the UNBOUNDED-COST (growth-class)
extension of the SMOT duality package of attempts 1-6.

Question of the round: attempts 1-6 all assume the path-dependent cost xi is
BOUNDED (the pathwise layer) or bounded above (the Kantorovich layer).  A vanilla
call is unbounded above; a variance swap grows quadratically.  Which growth class
is the right one, and does the existing machinery already control the truncation
error?

The proposed answer (see notes/problem19_mot_duality/attempt7_*.md) is the
STATICALLY DOMINATED class:

    |xi(omega)|  <=  Phi(omega) := c0 + sum_i phi_i(omega_{s_i}),   s_i in T,
    with  mu_{s_i}(phi_i) < infinity,

i.e. the cost is dominated by a mu-integrable STATIC portfolio of vanillas at
CONSTRAINED maturities -- NOT by a power of the sup-norm ||omega||.

Experiments (all exact LPs, HiGHS; deterministic, no seeds):

  W1  (sup-norm growth classes are inadequate for SMOT).  T = {0,N}, mu_0 = delta_1,
      mu_N = delta_0 (compact support, all moments finite).  Cost
      xi = (time-average of x)^q, which is S-continuous and lies in the sup-norm
      growth class C_q(Omega) used by Cheridito-Kiiski-Proemel-Soner.  Show that
      P(mu) grows without bound as the state grid widens, for q = 2, while a
      statically dominated cost of the same nominal "growth" stays bounded.

  W2  (the two-scale truncation bound).  For a linear-growth chain cost (arithmetic
      cliquet) and a quadratic-growth chain cost (discretely monitored realized
      variance), compare the exact truncation error P(mu,xi) - P(mu,xi_R) against
      the analytic two-scale bound  d*M/R + eta(M)  minimised over the cap M,
      where eta(M) := sum_i mu_{s_i}((phi_i - M/(n+1))^+).

  W3  (pathwise semi-static duality at an UNBOUNDED cost).  Solve the semi-static
      superhedging LP (static lambda_t free, dynamic H >= 0 adapted, domination on
      EVERY path) for the unbounded cliquet and variance-swap costs and compare
      with the SMOT primal.

  W4  (the rate exponent).  For phi(x) = x^p and marginals with a power tail of
      index q, check eta(M) ~ M^{1 - q/p} and hence the predicted overall rate
      err(R) ~ R^{-(1 - p/q)} at the optimal cap M ~ R^{p/q}.

  W5  (how lossy is the split?).  Cheapest long-only superhedge of Phi*1_{||x||>=R}
      by LP, against the split bound d*M/R + eta(M).
"""

import itertools
import json
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix, vstack

RESULTS = {}
LOG = []


def log(msg):
    print(msg)
    LOG.append(str(msg))


# --------------------------------------------------------------- generic engine
def make_paths(states, n_steps, i0):
    """All paths x_0 = states[i0], x_1..x_n free on the grid."""
    return [(i0,) + tail for tail in itertools.product(range(len(states)), repeat=n_steps)]


def history_nodes(paths, n_steps):
    """Map prefix (x_0..x_j) -> column index, for j = 0..n_steps-1 (H_j lives here)."""
    nodes = {}
    for p in paths:
        for j in range(n_steps):
            key = (j, p[: j + 1])
            if key not in nodes:
                nodes[key] = len(nodes)
    return nodes


def smot_primal(states, n_steps, i0, cost, marg_times, margs, martingale=False):
    """
    sup over supermartingale plans P on the discrete path space with
    P o X_t^{-1} = margs[t] for t in marg_times, of E^P[cost(path)].

    Variables: p_path >= 0.  Constraints:
      (a) sum p = 1
      (b) for each history node (j, prefix): sum over continuations of
          p * (x_{j+1} - x_j) <= 0   (=0 if martingale)
      (c) marginals at the constrained times.
    Returns (value, status).
    """
    sval = np.asarray(states, dtype=float)
    paths = make_paths(states, n_steps, i0)
    npaths = len(paths)
    nodes = history_nodes(paths, n_steps)

    c = np.array([-cost(p) for p in paths], dtype=float)  # maximise

    # drift rows
    A_ub = lil_matrix((len(nodes), npaths))
    for k, p in enumerate(paths):
        for j in range(n_steps):
            r = nodes[(j, p[: j + 1])]
            A_ub[r, k] = sval[p[j + 1]] - sval[p[j]]
    b_ub = np.zeros(len(nodes))

    # equality rows: total mass + marginals
    rows = [np.ones((1, npaths))]
    beq = [1.0]
    for t in marg_times:
        m = margs[t]
        blk = lil_matrix((len(states), npaths))
        for k, p in enumerate(paths):
            blk[p[t], k] = 1.0
        rows.append(blk)
        beq.extend(list(m))
    A_eq = vstack([r if not isinstance(r, np.ndarray) else lil_matrix(r) for r in rows]).tocsr()
    b_eq = np.array(beq, dtype=float)

    if martingale:
        A_eq = vstack([A_eq, A_ub.tocsr()]).tocsr()
        b_eq = np.concatenate([b_eq, b_ub])
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    else:
        res = linprog(c, A_ub=A_ub.tocsr(), b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                      bounds=(0, None), method="highs")
    if not res.success:
        return None, res.message
    return -res.fun, "ok"


def smot_pathwise_dual(states, n_steps, i0, cost, marg_times, margs):
    """
    Cheapest PATHWISE semi-static superhedge:
        min  z + sum_{t in marg_times} mu_t(lambda_t)
        over z in R, lambda_t : states -> R free, H_{j,prefix} >= 0
        s.t. z + sum_t lambda_t(x_t) + sum_j H_{j,x_{0..j}} (x_{j+1}-x_j) >= cost(x)
             for EVERY path x.
    """
    sval = np.asarray(states, dtype=float)
    paths = make_paths(states, n_steps, i0)
    npaths = len(paths)
    nodes = history_nodes(paths, n_steps)
    ns = len(states)

    # variable layout: [z] + [lambda_t for t in marg_times] + [H_node]
    nlam = len(marg_times) * ns
    nvar = 1 + nlam + len(nodes)

    c = np.zeros(nvar)
    c[0] = 1.0
    for a, t in enumerate(marg_times):
        c[1 + a * ns: 1 + (a + 1) * ns] = margs[t]

    # domination rows written as -(...) <= -cost
    A = lil_matrix((npaths, nvar))
    b = np.zeros(npaths)
    for k, p in enumerate(paths):
        A[k, 0] = -1.0
        for a, t in enumerate(marg_times):
            A[k, 1 + a * ns + p[t]] -= 1.0
        for j in range(n_steps):
            A[k, 1 + nlam + nodes[(j, p[: j + 1])]] -= sval[p[j + 1]] - sval[p[j]]
        b[k] = -cost(p)

    bounds = [(None, None)] * (1 + nlam) + [(0, None)] * len(nodes)
    res = linprog(c, A_ub=A.tocsr(), b_ub=b, bounds=bounds, method="highs")
    if not res.success:
        return None, res.message, None
    return res.fun, "ok", res.x


def reference_peacock(states, n_steps, i0, p_down=0.30, p_up=0.20):
    """Marginal flow of an explicit nonnegative supermartingale on the grid."""
    sval = np.asarray(states, dtype=float)
    ns = len(states)
    trans = np.zeros((ns, ns))
    for i in range(ns):
        if i == 0:
            trans[i, i] = 1.0
        elif i == ns - 1:
            trans[i, i - 1] = p_down
            trans[i, i] = 1.0 - p_down
        else:
            trans[i, i - 1] = p_down
            trans[i, i + 1] = p_up
            trans[i, i] = 1.0 - p_down - p_up
    assert np.allclose(trans.sum(axis=1), 1.0)
    for i in range(ns):
        assert trans[i] @ sval - sval[i] <= 1e-12, i
    marg = np.zeros((n_steps + 1, ns))
    marg[0, i0] = 1.0
    for t in range(1, n_steps + 1):
        marg[t] = marg[t - 1] @ trans
    # PCOCD check: t -> mu_t(put) nondecreasing
    for K in np.linspace(-0.5, sval.max() + 0.5, 21):
        v = marg @ np.maximum(K - sval, 0.0)
        assert np.all(np.diff(v) >= -1e-11), (K, v)
    return marg


# =============================================================== W1: sup-norm growth
def exp_W1():
    """
    T = {0, N}, mu_0 = delta_1, mu_N = delta_0.  Compact support, all moments finite.
    Cost A: xi = (time-average of x)^q -- S-continuous, in the sup-norm growth class
            C_q(Omega); NOT statically dominated.
    Cost B: xi = (x_0 + x_N)^q -- statically dominated by definition.
    Widen the grid and watch A blow up while B stays put.
    """
    log("\n=== W1: sup-norm growth class vs statically dominated class ===")
    n_steps = 2
    out = {"q": 2.0, "n_steps": n_steps, "rows": []}
    q = 2.0
    for smax in [2, 4, 8, 16, 32, 64]:
        states = [0.0, 1.0] + [float(v) for v in range(2, smax + 1)]
        i0 = states.index(1.0)
        sval = np.array(states)
        margs = {}
        m0 = np.zeros(len(states)); m0[i0] = 1.0
        mN = np.zeros(len(states)); mN[states.index(0.0)] = 1.0
        margs[0], margs[n_steps] = m0, mN

        def costA(p, sval=sval, q=q, n=n_steps):
            return (sval[list(p)].mean()) ** q

        def costB(p, sval=sval, q=q, n=n_steps):
            return (sval[p[0]] + sval[p[n]]) ** q

        vA, sA = smot_primal(states, n_steps, i0, costA, [0, n_steps], margs)
        vB, sB = smot_primal(states, n_steps, i0, costB, [0, n_steps], margs)
        out["rows"].append({"smax": smax, "P_supnorm_cost": vA, "P_static_cost": vB})
        log(f"  grid max {smax:3d}:  P[(mean x)^2] = {vA:12.4f}   P[(x_0+x_N)^2] = {vB:8.4f}")
    ratios = [out["rows"][i + 1]["P_supnorm_cost"] / out["rows"][i]["P_supnorm_cost"]
              for i in range(len(out["rows"]) - 1)]
    out["successive_ratios_supnorm"] = ratios
    log(f"  successive ratios (grid doubling), sup-norm cost: "
        f"{['%.3f' % r for r in ratios]}   (predicted 2^(q-1) = {2 ** (q - 1):.1f})")
    log("  => the sup-norm growth class gives an INFINITE primal; the statically")
    log("     dominated class is bounded by mu(Phi) = (1+0)^2 = 1 exactly.")
    RESULTS["W1"] = out


# ================================================ W2/W3: truncation bound + duality
def _grid_instance(smax=6.0, step=0.5, n_steps=4):
    states = [round(step * k, 10) for k in range(int(smax / step) + 1)]
    i0 = states.index(1.0)
    sval = np.array(states, dtype=float)
    marg = reference_peacock(states, n_steps, i0)
    return states, sval, i0, n_steps, marg


def _costs(sval, n_steps):
    """(name, cost_fn, phi_i list, c0) for the two unbounded chain costs."""
    def cliquet(p):
        v = sval[list(p)]
        return float(np.maximum(np.diff(v), 0.0).sum())

    def realized_var(p):
        v = sval[list(p)]
        return float((np.diff(v) ** 2).sum())

    # domination:  cliquet <= sum_i x_{t_i}   (phi_i(x) = x)
    # realized var <= 4 * sum_i x_{t_i}^2     (phi_i(x) = 4 x^2)
    return [
        ("cliquet (linear growth p=1)", cliquet, (lambda x: x), 0.0),
        ("realized variance (quadratic growth p=2)", realized_var, (lambda x: 4.0 * x ** 2), 0.0),
    ]


def _eta(marg, sval, phi, n_terms, M, c0=0.0):
    """eta(M) = sum_i mu_{t_i}( (phi(x) - (M-c0)/n_terms)^+ )."""
    thr = max((M - c0) / n_terms, 0.0)
    per = np.maximum(phi(sval) - thr, 0.0)
    return float(sum(marg[t] @ per for t in range(marg.shape[0])))


def exp_W2_W3():
    log("\n=== W2/W3: two-scale truncation bound, and duality at an unbounded cost ===")
    states, sval, i0, n_steps, marg = _grid_instance()
    marg_times = list(range(n_steps + 1))
    margs = {t: marg[t] for t in marg_times}
    n_terms = n_steps + 1
    log(f"  instance: times 0..{n_steps}, states {states[0]}..{states[-1]} "
        f"(step {states[1]-states[0]}), {len(states)**n_steps} paths, "
        f"means m_t = {np.round(marg @ sval, 4).tolist()}")

    out = {"states_max": states[-1], "n_steps": n_steps, "costs": []}
    for name, cost, phi, c0 in _costs(sval, n_steps):
        t0 = time.time()
        P_full, st = smot_primal(states, n_steps, i0, cost, marg_times, margs)
        D_full, st2, xsol = smot_pathwise_dual(states, n_steps, i0, cost, marg_times, margs)
        muPhi = c0 + sum(marg[t] @ phi(sval) for t in marg_times)
        rec = {"name": name, "P": P_full, "D3s": D_full, "gap": D_full - P_full,
               "mu(Phi)": muPhi, "rows": []}
        log(f"\n  [{name}]")
        log(f"    W3: primal P(mu) = {P_full!r}")
        log(f"        pathwise semi-static dual D3s(mu) = {D_full!r}")
        log(f"        duality gap = {D_full - P_full:.3e}   (static domination price mu(Phi) = {muPhi:.4f})")
        # W2: truncation error vs the two-scale bound
        for R in [1.5, 2.0, 3.0, 4.0, 5.0]:
            def costR(p, cost=cost, R=R, sval=sval):
                v = sval[list(p)]
                chi = min(max(R + 1.0 - v.max(), 0.0), 1.0)
                return cost(p) * chi
            P_R, _ = smot_primal(states, n_steps, i0, costR, marg_times, margs)
            err = P_full - P_R
            Ms = np.linspace(0.0, 4.0 * muPhi + 40.0, 4001)
            bnd = min(M / R + _eta(marg, sval, phi, n_terms, M, c0) for M in Ms)
            Mstar = min(Ms, key=lambda M: M / R + _eta(marg, sval, phi, n_terms, M, c0))
            rec["rows"].append({"R": R, "P_R": P_R, "err": err, "bound": bnd, "M_star": Mstar})
            log(f"    W2: R={R:4.1f}   P(xi_R)={P_R:9.6f}   err={err:9.6f}   "
                f"bound(min over M)={bnd:9.6f}  at M*={Mstar:7.3f}   "
                f"{'OK' if err <= bnd + 1e-9 else 'VIOLATED'}")
        rec["wall_s"] = round(time.time() - t0, 2)
        out["costs"].append(rec)
    RESULTS["W2_W3"] = out


# ============== W2b: ON-calendar vs OFF-calendar growth (where the class is sharp)
def exp_W2b():
    """
    Three questions about growth at times that are NOT constrained maturities.
      (a) LINEAR off-calendar growth (arithmetic cliquet monitored at an unquoted
          date): is the primal finite?   -> YES, bounded by the buy-and-hold price
          X_0 = 1, and the bound is ATTAINED in the limit (escaping mass).
      (b) SUPERLINEAR off-calendar growth (squared cliquet): -> primal DIVERGES.
      (c) does the truncation tail vanish?  Compare
          sup_P E[X_u 1_{||X||>=R}] for u unconstrained (no decay: escaping mass)
          against u constrained (decays to 0) -- this is exactly the place where
          the truncation wrapper needs 's_i in T'.
    """
    log("\n=== W2b: on-calendar vs off-calendar growth ===")
    n_steps = 2
    out = {"a_linear_offcal": [], "b_superlinear_offcal": [], "c_tail": []}
    for smax in [2, 4, 8, 16, 32, 64]:
        states = [0.0, 1.0] + [float(v) for v in range(2, smax + 1)]
        i0 = states.index(1.0)
        sval = np.array(states)
        m0 = np.zeros(len(states)); m0[i0] = 1.0
        mN = np.zeros(len(states)); mN[states.index(0.0)] = 1.0
        margs = {0: m0, n_steps: mN}

        def cliquet(p, sval=sval):
            return float(np.maximum(np.diff(sval[list(p)]), 0.0).sum())

        def cliquet2(p, sval=sval):
            return float((np.maximum(np.diff(sval[list(p)]), 0.0) ** 2).sum())

        va, _ = smot_primal(states, n_steps, i0, cliquet, [0, n_steps], margs)
        vb, _ = smot_primal(states, n_steps, i0, cliquet2, [0, n_steps], margs)
        out["a_linear_offcal"].append({"smax": smax, "P": va})
        out["b_superlinear_offcal"].append({"smax": smax, "P": vb})
        log(f"  grid max {smax:3d}:  P[cliquet off-calendar] = {va:9.5f}   "
            f"P[squared cliquet off-calendar] = {vb:11.4f}")
    log("  (a) linear off-calendar: finite, increasing to the buy-and-hold price X_0 = 1")
    log("  (b) superlinear off-calendar: DIVERGES -- outside any growth class")

    # (c) the truncation tail, on a fixed wide grid
    states = [0.0] + [0.5 * k for k in range(2, 41)]      # 0, 1.0, 1.5, ..., 20.0
    i0 = states.index(1.0)
    sval = np.array(states)
    n_steps = 2
    marg = reference_peacock(states, n_steps, i0)
    log("  (c) truncation tail  sup_P E[ X_u * 1_{max_t X_t >= R} ]:")
    for R in [2.0, 4.0, 8.0, 16.0]:
        def tail_unc(p, sval=sval, R=R):
            v = sval[list(p)]
            return float(v[1] * (v.max() >= R - 1e-12))
        def tail_con(p, sval=sval, R=R):
            v = sval[list(p)]
            return float(v[2] * (v.max() >= R - 1e-12))
        vu, _ = smot_primal(states, n_steps, i0, tail_unc, [0, 2], {0: marg[0], 2: marg[2]})
        vc, _ = smot_primal(states, n_steps, i0, tail_con, [0, 2], {0: marg[0], 2: marg[2]})
        out["c_tail"].append({"R": R, "u_unconstrained": vu, "u_constrained": vc})
        log(f"      R={R:5.1f}:  u = 1 (UNconstrained) -> {vu:9.6f} ;  "
            f"u = 2 (constrained) -> {vc:9.6f}  (static bound mu_2((x-M)^+)+M/R)")
    log("      => at an unconstrained time the tail decays far more slowly, and only")
    log("         because mu_2 here has little mass at 0.  Extremal case, mu_2 = delta_0:")
    out["c_tail_extremal"] = []
    m0 = np.zeros(len(states)); m0[i0] = 1.0
    mN = np.zeros(len(states)); mN[states.index(0.0)] = 1.0
    for R in [2.0, 4.0, 8.0, 16.0]:
        def tail_unc(p, sval=sval, R=R):
            v = sval[list(p)]
            return float(v[1] * (v.max() >= R - 1e-12))
        vu, _ = smot_primal(states, n_steps, i0, tail_unc, [0, 2], {0: m0, 2: mN})
        out["c_tail_extremal"].append({"R": R, "u_unconstrained": vu})
        log(f"      R={R:5.1f}:  sup_P E[X_1 1_{{max>=R}}] = {vu!r}   (= X_0 = 1, NO decay)")
    log("      => escaping mass (attempt 1's Ex. 3.2 / attempt 2's Rmk 5.5) makes the")
    log("         truncation tail at an UNCONSTRAINED time not vanish at all.")
    RESULTS["W2b"] = out


# ========================================== W4: the rate exponent of the two-scale bound
def exp_W4():
    """
    phi(x) = x^p, marginal with a power tail of index q (P(X > x) ~ x^{-q}).
    Predicted: eta(M) ~ M^{1 - q/p}, and min_M (M/R + eta(M)) ~ R^{-(1 - p/q)}
    attained at M ~ R^{p/q}.
    """
    log("\n=== W4: rate exponent of the two-scale truncation bound ===")
    out = {"cases": []}
    xs = np.arange(1.0, 2_000_001.0)          # discretised Pareto support
    for p, q in [(1.0, 2.0), (1.0, 3.0), (2.0, 3.0), (2.0, 4.0), (2.0, 8.0)]:
        w = xs ** (-(q + 1.0))
        w = w / w.sum()                        # Pareto(q) on the grid
        phi = xs ** p                          # sorted increasing
        suf_wphi = np.concatenate([np.cumsum((w * phi)[::-1])[::-1], [0.0]])
        suf_w = np.concatenate([np.cumsum(w[::-1])[::-1], [0.0]])
        def eta(M, phi=phi, sw=suf_w, swp=suf_wphi):
            j = int(np.searchsorted(phi, M, side="left"))
            return float(swp[j] - M * sw[j])
        rows = []
        Ms = np.exp(np.linspace(0.0, np.log(1e7), 4000))
        etas = np.array([eta(M) for M in Ms])
        for R in [1e2, 1e3, 1e4, 1e5, 1e6]:
            vals = Ms / R + etas
            k = int(np.argmin(vals))
            rows.append({"R": R, "bound": float(vals[k]), "M_star": float(Ms[k])})
        # measured exponents from successive decades
        e_bound = [np.log10(rows[i]["bound"] / rows[i + 1]["bound"]) for i in range(len(rows) - 1)]
        e_M = [np.log10(rows[i + 1]["M_star"] / rows[i]["M_star"]) for i in range(len(rows) - 1)]
        pred_bound, pred_M = 1.0 - p / q, p / q
        out["cases"].append({"p": p, "q": q, "rows": rows,
                             "measured_bound_exponent": e_bound,
                             "measured_Mstar_exponent": e_M,
                             "predicted_bound_exponent": pred_bound,
                             "predicted_Mstar_exponent": pred_M})
        log(f"  p={p}, q={q}:  bound exponent measured {['%.3f' % e for e in e_bound]} "
            f"(predicted {pred_bound:.3f});  M* exponent {['%.3f' % e for e in e_M]} "
            f"(predicted {pred_M:.3f})")
    RESULTS["W4"] = out


# ================ W5: how lossy is the two-scale split, and the martingale by-product
def exp_W5():
    log("\n=== W5: tightness of the two-scale split, and the martingale by-product ===")
    states, sval, i0, n_steps, marg = _grid_instance(smax=8.0, step=0.5, n_steps=3)
    marg_times = list(range(n_steps + 1))
    margs = {t: marg[t] for t in marg_times}
    n_terms = n_steps + 1
    phi = lambda x: x ** 2
    out = {"rows": [], "martingale": []}
    log("  Phi(omega) = sum_{t in T} omega_t^2  (quadratic, EVERY maturity constrained)")
    log("  comparing sup_P E[Phi 1_{||X||>=R}]  (exact LP)  with  min_M ( M/R + eta(M) ).")
    log("  Note: when every maturity is quoted and the quotes are compactly supported,")
    log("  ||X|| is a.s. bounded by that support, so the exact tail vanishes identically")
    log("  beyond it while the analytic split bound only decays like 1/R.")
    for R in [2.0, 3.0, 4.0, 6.0]:
        def tailcost(p, sval=sval, R=R):
            v = sval[list(p)]
            return float((v ** 2).sum() * (v.max() >= R - 1e-12))
        v, _ = smot_primal(states, n_steps, i0, tailcost, marg_times, margs)
        vh, _, _ = smot_pathwise_dual(states, n_steps, i0, tailcost, marg_times, margs)
        Ms = np.linspace(0.0, 400.0, 8001)
        bnd = min(M / R + _eta(marg, sval, phi, n_terms, M, 0.0) for M in Ms)
        out["rows"].append({"R": R, "exact_LP": v, "pathwise_hedge": vh, "split_bound": bnd,
                            "slack": bnd - v})
        log(f"    R={R:4.1f}:  exact sup_P = {v:9.6f}   cheapest long-only semi-static "
            f"hedge = {vh:9.6f}   split bound = {bnd:9.6f}   slack = {bnd - v:8.4f}")
    # supermartingale vs martingale: is realized variance marginal-determined?
    Ps, _ = smot_primal(states, n_steps, i0,
                        lambda p, sval=sval: float((np.diff(sval[list(p)]) ** 2).sum()),
                        marg_times, margs)
    ito = float(marg[n_steps] @ sval ** 2 - marg[0] @ sval ** 2)
    out["supermartingale_variance"] = {"P": Ps, "mu_N(x2)-mu_0(x2)": ito}
    log(f"  realized variance under SUPERmartingale models: P = {Ps!r}")
    log(f"     vs the Ito/martingale identity mu_N(x^2) - mu_0(x^2) = {ito!r}   "
        f"(gap {Ps - ito:+.6f}: the drift breaks the identity, so the robust bound "
        f"has genuine content)")
    # martingale cone K = {0}: same statically dominated cost, unbounded
    log("  martingale by-product (cone K = {0}, hedge H unconstrained in sign):")
    states2, sval2, i02, n2, marg2 = _grid_instance(smax=6.0, step=0.5, n_steps=3)
    # a martingale peacock on the same grid: symmetric random walk reflected at 0 / top
    ns = len(states2)
    tr = np.zeros((ns, ns))
    for i in range(ns):
        if i == 0 or i == ns - 1:
            tr[i, i] = 1.0
        else:
            tr[i, i - 1] = 0.25; tr[i, i + 1] = 0.25; tr[i, i] = 0.5
    mg = np.zeros((n2 + 1, ns)); mg[0, i02] = 1.0
    for t in range(1, n2 + 1):
        mg[t] = mg[t - 1] @ tr
    assert abs(mg @ sval2 - 1.0).max() < 1e-12, "means must be constant for a martingale peacock"
    mt = list(range(n2 + 1))
    def rv(p, sval=sval2):
        return float((np.diff(sval[list(p)]) ** 2).sum())
    Pm, _ = smot_primal(states2, n2, i02, rv, mt, {t: mg[t] for t in mt}, martingale=True)
    log(f"    realized variance, martingale models: P = {Pm!r}   "
        f"(mu_N(x^2) - mu_0(x^2) = {float(mg[n2] @ sval2 ** 2 - mg[0] @ sval2 ** 2)!r})")
    out["martingale"].append({"P_realized_variance": Pm,
                              "mu_N(x2)-mu_0(x2)": float(mg[n2] @ sval2 ** 2 - mg[0] @ sval2 ** 2)})
    RESULTS["W5"] = out


def main():
    t0 = time.time()
    exp_W1()
    exp_W2_W3()
    exp_W2b()
    exp_W4()
    exp_W5()
    RESULTS["wall_seconds"] = round(time.time() - t0, 2)
    log(f"\ntotal wall time {RESULTS['wall_seconds']} s")
    with open("results/p19_growth_results.json", "w") as f:
        json.dump(RESULTS, f, indent=1, default=float)
    with open("results/p19_growth_run_log.txt", "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
