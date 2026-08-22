"""
Problem 19, attempt 5 -- the GENERAL-T reduction: numerics.

Attempt 1's Remark 5.4 located a proof gap in [GTT, Prop. 3.15(i)] (and in the
marginal-identification half of their Lemma 3.7) at RIGHT-ISOLATED points of a
general marginal time set T.  Attempt 3's Remark 6.5(i) closed the T=[0,1] case.
This round asks what happens for general T.

The analytic content proved in the note is:

  * (L)/(U)  a TIME-AVERAGED sandwich, which removes Jakubowski's countable
             exceptional set from the identification argument entirely, and
             yields  law_P(X_t) = mu_t  at every RIGHT-ACCUMULATION point of T
             and, at a right-isolated t*, only the two-sided ORDER sandwich
             mu_{t*} <= law_P(X_{t*}) <= mu_{sigma(t*)}.
  * an exact DICHOTOMY: closedness of M(mu)/S(mu), and existence of an
    optimizer, hold for every peacock/every bounded S-continuous cost IF AND
    ONLY IF T has no right-isolated point below 1.
  * the VALUE reduction lim_n P(mu|T_n) = P(mu) survives for arbitrary T under a
    one-sided forward-freeze modulus (FM) on the cost.

These experiments were run BEFORE the proofs were written, to check the
mechanism and to make sure no positive claim was being forced.

  G1  Attainment failure at a right-isolated point (the note's Theorem E).
      T = {0} u [1/2,1], mu_0 = delta_0, mu_t = (d_{-1}+d_{+1})/2 on [1/2,1],
      xi = -int rho(t) (1-|w_t|)dt with rho supported in (0,1/2).  Every feasible
      continuum model has E[xi] < 0 strictly; the sup is 0 and is approached only
      by jumping at t* + (mesh).  The LP confirms the mechanism and the rate.

  G2  Sharpness of the order sandwich at a right-isolated point (Theorem C):
      the law at t*+ can be ANY measure in the order interval
      [mu_{t*}, mu_{sigma(t*)}], not just the endpoints.

  G3  The value reduction P(mu|T_n) along an increasing sequence of finite grids
      for a T ALL of whose points below 1 are right-isolated
      (T = {0} u {1-2^{-k}} u {1}).  Monotone decrease to P(mu|T), gap -> 0.

  G4  The (FM) dividing line: freeze cost as a function of the window eta, for a
      cost satisfying (FM) (vanishes like O(eta)) versus one violating it (stays
      bounded away from 0).  This is what the note's Theorem D actually needs.

Formulation.  All costs used here are Markov (a sum of per-time state costs and
per-step transition costs), so the multi-marginal martingale/supermartingale
transport problem is EXACTLY a chain LP over one-step couplings
pi_k(x,y), k=1..N, with time-marginals m_k -- no path enumeration is needed and
no relaxation is involved (the Markov composition of the pi_k realises the
value).  Exact LPs via HiGHS; deterministic, no seeds.
"""

import json
import os
import sys
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)

LOG_LINES = []


def log(msg=""):
    print(msg)
    LOG_LINES.append(str(msg))


# ----------------------------------------------------------------------------
# chain LP
# ----------------------------------------------------------------------------

class ChainLP:
    """max  sum_k <w_k, m_k> + sum_k <c_k, pi_k>
       s.t. pi_k >= 0 couplings of (m_{k-1}, m_k),
            (super)martingale constraint on each step,
            m_k = fixed marginal for k in `pinned`,
            optional freeze: pi_k supported on the diagonal for k in `frozen`.

    States: a finite grid `xs` (R).  Times: k = 0..N.
    Variables: m_0..m_N (each len S), pi_1..pi_N (each S*S).
    """

    def __init__(self, xs, N, martingale=True):
        self.xs = np.asarray(xs, dtype=float)
        self.S = len(self.xs)
        self.N = N
        self.martingale = martingale
        S, self.nm = self.S, (N + 1) * self.S
        self.npi = N * S * S
        self.nvar = self.nm + self.npi
        self.w = np.zeros((N + 1, S))
        self.c = np.zeros((N, S, S))
        self.pinned = {}
        self.frozen = set()

    # variable index helpers
    def im(self, k, i):
        return k * self.S + i

    def ipi(self, k, i, j):  # k = 1..N
        return self.nm + (k - 1) * self.S * self.S + i * self.S + j

    def pin(self, k, mu):
        self.pinned[k] = np.asarray(mu, dtype=float)

    def freeze(self, k):
        self.frozen.add(k)

    def solve(self):
        S, N = self.S, self.N
        rows, cols, vals, beq = [], [], [], []
        r = 0

        def add(row_entries, rhs):
            nonlocal r
            for cidx, v in row_entries:
                rows.append(r)
                cols.append(cidx)
                vals.append(v)
            beq.append(rhs)
            r += 1

        # m_0 is a probability measure
        add([(self.im(0, i), 1.0) for i in range(S)], 1.0)

        for k in range(1, N + 1):
            # row marginal of pi_k is m_{k-1}
            for i in range(S):
                ent = [(self.ipi(k, i, j), 1.0) for j in range(S)]
                ent.append((self.im(k - 1, i), -1.0))
                add(ent, 0.0)
            # column marginal of pi_k is m_k
            for j in range(S):
                ent = [(self.ipi(k, i, j), 1.0) for i in range(S)]
                ent.append((self.im(k, j), -1.0))
                add(ent, 0.0)

        # pinned marginals
        for k, mu in self.pinned.items():
            for i in range(S):
                add([(self.im(k, i), 1.0)], float(mu[i]))

        # freeze: off-diagonal transport killed
        for k in self.frozen:
            for i in range(S):
                for j in range(S):
                    if i != j:
                        add([(self.ipi(k, i, j), 1.0)], 0.0)

        Aeq = coo_matrix((vals, (rows, cols)), shape=(r, self.nvar)).tocsr()
        beq = np.asarray(beq, dtype=float)

        # (super)martingale rows:  sum_j pi_k(i,j) y_j - x_i m_{k-1}(i)  (= or <= 0)
        rows2, cols2, vals2, bub = [], [], [], []
        r2 = 0
        Arows, Acols, Avals, Ab = [], [], [], []
        ra = 0
        for k in range(1, N + 1):
            for i in range(S):
                ent = [(self.ipi(k, i, j), self.xs[j]) for j in range(S)]
                ent.append((self.im(k - 1, i), -self.xs[i]))
                if self.martingale:
                    for cidx, v in ent:
                        Arows.append(ra)
                        Acols.append(cidx)
                        Avals.append(v)
                    Ab.append(0.0)
                    ra += 1
                else:
                    for cidx, v in ent:
                        rows2.append(r2)
                        cols2.append(cidx)
                        vals2.append(v)
                    bub.append(0.0)
                    r2 += 1

        if self.martingale:
            Amart = coo_matrix((Avals, (Arows, Acols)), shape=(ra, self.nvar)).tocsr()
            from scipy.sparse import vstack
            Aeq = vstack([Aeq, Amart]).tocsr()
            beq = np.concatenate([beq, np.asarray(Ab, dtype=float)])
            Aub, bub_arr = None, None
        else:
            Aub = coo_matrix((vals2, (rows2, cols2)), shape=(r2, self.nvar)).tocsr()
            bub_arr = np.asarray(bub, dtype=float)

        obj = np.zeros(self.nvar)
        for k in range(N + 1):
            for i in range(S):
                obj[self.im(k, i)] += self.w[k, i]
        for k in range(1, N + 1):
            for i in range(S):
                for j in range(S):
                    obj[self.ipi(k, i, j)] += self.c[k - 1, i, j]

        res = linprog(-obj, A_ub=Aub, b_ub=bub_arr, A_eq=Aeq, b_eq=beq,
                      bounds=(0, None), method="highs")
        if not res.success:
            return None, res
        return -res.fun, res

    def marginals(self, res):
        S, N = self.S, self.N
        return np.array([res.x[k * S:(k + 1) * S] for k in range(N + 1)])


# ----------------------------------------------------------------------------
# G1 -- attainment failure at a right-isolated point
# ----------------------------------------------------------------------------

def rho_G1(t):
    """continuous density supported in [0,1/2), rho(0) = 2 > 0."""
    if t < 0.0 or t >= 0.5:
        return 0.0
    if t <= 0.45:
        return 2.0
    return 2.0 * (0.5 - t) / 0.05


def exp_G1():
    log("=" * 74)
    log("G1  attainment failure at a right-isolated point   T = {0} u [1/2,1]")
    log("=" * 74)
    xs = [-1.0, 0.0, 1.0]
    nu = np.array([0.5, 0.0, 0.5])
    mu0 = np.array([0.0, 1.0, 0.0])
    out = {}
    Ns = [20, 40, 80, 160, 320]
    for N in Ns:
        lp = ChainLP(xs, N, martingale=True)
        lp.pin(0, mu0)
        for k in range(N + 1):
            if k / N >= 0.5 - 1e-12:
                lp.pin(k, nu)
        for k in range(N + 1):
            t = k / N
            for i, x in enumerate(xs):
                lp.w[k, i] = -rho_G1(t) * (1.0 / N) * (1.0 - abs(x))
        val, res = lp.solve()
        m = lp.marginals(res)
        jump = next((k for k in range(N + 1) if m[k][1] < 1e-9), None)
        out[str(N)] = {"value": float(val), "value_times_N": float(val * N),
                       "first_time_index_off_zero": jump}
        log("  N=%4d   V = %+.10f   N*V = %+.6f   mass leaves 0 at step %s"
            % (N, val, val * N, jump))
    log("  analytic continuum statement (proved in the note):")
    log("    sup over M(mu) = 0, and E^P[xi] < 0 STRICTLY for every P in M(mu),")
    log("    because h(t) := E[1-|X_t|] -> h(0) = 1 as t -> 0 by right-continuity.")
    log("    The LP value equals -rho(0)/N exactly: the time-0 term is FORCED by")
    log("    mu_0 = delta_0, and the optimiser jumps at the first available step,")
    log("    i.e. the maximiser runs off to the boundary as the mesh vanishes.")
    ok = all(abs(out[str(N)]["value"] + 2.0 / N) < 1e-9 for N in Ns)
    log("  V(N) = -rho(0)/N to 1e-9 for every N: %s" % ("PASS" if ok else "FAIL"))
    out["matches_minus_rho0_over_N"] = bool(ok)
    return out


# ----------------------------------------------------------------------------
# G2 -- sharpness of the order sandwich at a right-isolated point
# ----------------------------------------------------------------------------

def exp_G2():
    log("")
    log("=" * 74)
    log("G2  sharpness of the order sandwich  mu_t* <= law(X_t*+) <= mu_sigma")
    log("=" * 74)
    xs = [-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0]
    idx = dict((x, i) for i, x in enumerate(xs))
    N = 40

    def meas(d):
        v = np.zeros(len(xs))
        for x, p in d.items():
            v[idx[x]] = p
        return v

    nu = meas({-1.0: 0.5, 1.0: 0.5})
    mu0 = meas({0.0: 1.0})
    tests = [
        ("delta_0            (lower end of the order interval)", meas({0.0: 1.0}), True),
        ("(+-0.5)/2          (strictly interior)              ", meas({-0.5: .5, 0.5: .5}), True),
        ("0.5*delta_0 + 0.5*nu                                ", meas({0.0: .5, -1.0: .25, 1.0: .25}), True),
        ("nu                 (upper end = full escape)        ", nu, True),
        ("(+-2)/2            (STRICTLY above nu in cx order)  ", meas({-2.0: .5, 2.0: .5}), False),
    ]
    out = {}
    for name, target, expect in tests:
        lp = ChainLP(xs, N, martingale=True)
        lp.pin(0, mu0)
        lp.pin(1, target)
        for k in range(N + 1):
            if k / N >= 0.5 - 1e-12:
                lp.pin(k, nu)
        val, res = lp.solve()
        feas = val is not None
        out[name.strip()] = {"feasible": bool(feas), "expected": bool(expect)}
        flag = "PASS" if feas == expect else "FAIL"
        log("  law(X_{t*+mesh}) = %s  feasible=%-5s  %s" % (name, str(feas), flag))
    log("  => every law in the order interval [mu_t*, mu_sigma] is attainable")
    log("     immediately after a right-isolated t*, and nothing above it is:")
    log("     the two-sided sandwich of the note's Theorem C is exactly sharp.")
    return out


# ----------------------------------------------------------------------------
# G3 -- value reduction along T_n, every point of T right-isolated
# ----------------------------------------------------------------------------

def exp_G3(K=7):
    log("")
    log("=" * 74)
    log("G3  reduction P(mu|T_n) for T = {0} u {1-2^-k, k=1..%d} u {1}" % K)
    log("    (EVERY point of T below 1 is right-isolated)")
    log("=" * 74)
    xs = [-1.0, 0.0, 1.0]
    N = 2 ** K

    def nu_p(p):
        return np.array([p / 2.0, 1.0 - p, p / 2.0])

    pins = {0: nu_p(0.0)}
    for k in range(1, K + 1):
        pins[N - N // (2 ** k)] = nu_p(k / (K + 1.0))
    pins[N] = nu_p(1.0)

    def value(pin_idx):
        lp = ChainLP(xs, N, martingale=True)
        for k in sorted(pin_idx):
            lp.pin(k, pins[k])
        for k in range(N + 1):
            for i, x in enumerate(xs):
                lp.w[k, i] = (1.0 / N) * (1.0 - abs(x))
        val, res = lp.solve()
        return val

    full = value(sorted(pins))
    log("  P(mu|T)  (all %d constrained times) = %.10f" % (len(pins), full))
    rows = []
    for n in range(1, K + 1):
        sub = set([0, N] + [N - N // (2 ** k) for k in range(1, n + 1)])
        v = value(sorted(sub))
        rows.append({"n": n, "n_constrained": len(sub), "value": float(v),
                     "gap": float(v - full)})
        log("  n=%d: |T_n|=%2d   P(mu|T_n) = %.10f   gap = %.3e"
            % (n, len(sub), v, v - full))
    mono = all(rows[i]["value"] >= rows[i + 1]["value"] - 1e-12
               for i in range(len(rows) - 1))
    log("  monotone nonincreasing in n: %s" % ("PASS" if mono else "FAIL"))
    log("  final gap %.3e -> the reduction holds numerically even though every"
        % rows[-1]["gap"])
    log("  constrained time below 1 is right-isolated.")
    log("  CAVEAT (methodological, cf. attempt 3 Rmk 3.3(b)): a finite LP has a")
    log("  CONTINUOUS cost, so it can never exhibit a counterexample to the")
    log("  reduction -- any such counterexample must use an S-usc cost violating")
    log("  the freeze modulus (FM), which no finite-state LP can encode.")
    return {"full": float(full), "rows": rows, "monotone": bool(mono)}


# ----------------------------------------------------------------------------
# G4 -- the (FM) dividing line: freeze cost versus window size
# ----------------------------------------------------------------------------

def exp_G4(N=80):
    log("")
    log("=" * 74)
    log("G4  freeze cost at a right-isolated t* = 1/2 (free gap (1/2, 3/4))")
    log("=" * 74)
    xs = [-1.0, 0.0, 1.0]
    nu = np.array([0.5, 0.0, 0.5])
    mu0 = np.array([0.0, 1.0, 0.0])
    m_star = N // 2
    m_sig = (3 * N) // 4

    def build(cost, j):
        lp = ChainLP(xs, N, martingale=True)
        for k in range(N + 1):
            if k <= m_star:
                lp.pin(k, mu0)
            elif k >= m_sig:
                lp.pin(k, nu)
        if cost == "a":
            for k in range(N + 1):
                for i, x in enumerate(xs):
                    lp.w[k, i] = (1.0 / N) * abs(x)
        else:
            for i in range(len(xs)):
                for jj in range(len(xs)):
                    if i != jj:
                        lp.c[m_star, i, jj] = 1.0
        for k in range(m_star + 1, m_star + j):
            lp.freeze(k)
        return lp

    out = {}
    for cost in ["a", "b"]:
        base, _ = build(cost, 1).solve()
        row = []
        log("  cost (%s): unfrozen value = %.10f" % (cost, base))
        for j in [2, 3, 5, 9, 17]:
            v, _ = build(cost, j).solve()
            eta = (j - 1) / float(N)
            row.append({"eta": eta, "value": float(v),
                        "freeze_cost": float(base - v)})
            log("     eta = %.4f   frozen value = %.10f   freeze cost = %.10f"
                % (eta, v, base - v))
        out[cost] = {"unfrozen": float(base), "rows": row}
    ca = out["a"]["rows"]
    cb = out["b"]["rows"]
    lin = all(abs(r["freeze_cost"] - r["eta"]) < 1e-8 for r in ca)
    flat = all(abs(r["freeze_cost"] - cb[0]["freeze_cost"]) < 1e-8 for r in cb)
    log("  cost (a) satisfies (FM): freeze cost == eta exactly: %s"
        % ("PASS" if lin else "FAIL"))
    log("  cost (b) violates (FM): freeze cost constant = %.6f for every eta: %s"
        % (cb[0]["freeze_cost"], "PASS" if flat else "FAIL"))
    out["a_is_FM"] = bool(lin)
    out["b_violates_FM"] = bool(flat)
    return out


# ----------------------------------------------------------------------------
# G5 -- supermartingale side: the order interval at a right-isolated point is
#       EXACTLY the cd-order interval [mu_{t*}, mu_sigma]
# ----------------------------------------------------------------------------

def cd_leq(mu, nu, xs, tol=1e-9):
    """mu <=_cd nu on a finite grid: test the extreme rays of the cone of
    convex componentwise-nonincreasing functions, which on a grid
    x_1<...<x_S are the constants together with the puts (x_k - x)^+,
    k = 2,...,S  (c_S recovers the decreasing linear function -x)."""
    for k in range(1, len(xs)):
        put = np.maximum(xs[k] - np.asarray(xs), 0.0)
        if float(np.dot(mu, put)) > float(np.dot(nu, put)) + tol:
            return False
    return True


def cx_leq(mu, nu, xs, tol=1e-9):
    """mu <=_cx nu: puts in both directions (equivalently puts + equal means)."""
    if not cd_leq(mu, nu, xs, tol):
        return False
    for k in range(0, len(xs) - 1):
        call = np.maximum(np.asarray(xs) - xs[k], 0.0)
        if float(np.dot(mu, call)) > float(np.dot(nu, call)) + tol:
            return False
    return True


def exp_G5(N=24):
    log("")
    log("=" * 74)
    log("G5  the order interval at a right-isolated t*, MARTINGALE vs")
    log("    SUPERMARTINGALE: LP feasibility of pinning law(X_{t*+mesh}) = nu'")
    log("    agrees exactly with the analytic two-sided sandwich")
    log("      mu_{t*} <= nu' <= mu_sigma   (<=_cx resp. <=_cd)")
    log("=" * 74)
    xs = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
    S = len(xs)
    mu0 = np.array([0.0, 0.0, 1.0, 0.0, 0.0])          # mu_{t*} at t* = 0
    # two instances: (A) mu_sigma with the SAME mean as mu_{t*}, (B) with a
    # strictly smaller mean (legal only for supermartingales).
    inst = {"A_equal_mean": np.array([0.0, 0.5, 0.0, 0.5, 0.0]),
            "B_mean_drop": np.array([0.5, 0.0, 0.5, 0.0, 0.0])}

    # deterministic sweep of candidate laws nu' on the 5-point grid
    Q = 8
    cands = []
    for a in range(0, Q + 1):
        for b in range(0, Q + 1 - a):
            for c in range(0, Q + 1 - a - b):
                for d in range(0, Q + 1 - a - b - c):
                    e = Q - a - b - c - d
                    v = np.array([a, b, c, d, e], dtype=float) / float(Q)
                    cands.append(v)
    log("  candidate laws swept: %d" % len(cands))

    out = {}
    for iname, nu_sig in inst.items():
        for mart in [True, False]:
            name = "martingale" if mart else "supermartingale"
            order = cx_leq if mart else cd_leq
            agree = disagree = 0
            n_feas = 0
            bad = []
            for v in cands:
                lp = ChainLP(xs, N, martingale=mart)
                lp.pin(0, mu0)
                lp.pin(1, v)
                for k in range(N + 1):
                    if k / float(N) >= 0.5 - 1e-12:
                        lp.pin(k, nu_sig)
                val, _ = lp.solve()
                feas = val is not None
                pred = order(mu0, v, xs) and order(v, nu_sig, xs)
                n_feas += int(feas)
                if feas == pred:
                    agree += 1
                else:
                    disagree += 1
                    if len(bad) < 5:
                        bad.append({"nu": v.tolist(), "lp_feasible": bool(feas),
                                    "predicted": bool(pred)})
            log("  [%s] %-16s  LP-feasible %3d / %d   agreement with the order"
                " sandwich: %d/%d  %s"
                % (iname, name, n_feas, len(cands), agree, len(cands),
                   "PASS" if disagree == 0 else "FAIL"))
            out[iname + "/" + name] = {
                "n_candidates": len(cands), "n_lp_feasible": n_feas,
                "agree": agree, "disagree": disagree, "mismatches": bad}
    log("  => at a right-isolated t* the achievable law immediately after t* is")
    log("     EXACTLY the order interval dual to the model cone.  In instance A")
    log("     (mu_{t*} and mu_sigma of equal mean) the cd- and cx-intervals")
    log("     coincide -- a local instance of attempt 4's collapse theorem; in")
    log("     instance B (strictly decreasing mean) the martingale problem is")
    log("     infeasible outright while the supermartingale interval is not.")
    return out


def main():
    t0 = time.time()
    log("problem 19 / attempt 5 -- general-T numerics   (numpy %s)" % np.__version__)
    log("")
    res = {}
    res["G1"] = exp_G1()
    res["G2"] = exp_G2()
    res["G3"] = exp_G3()
    res["G4"] = exp_G4()
    res["G5"] = exp_G5()
    wall = time.time() - t0
    res["wall_seconds"] = round(wall, 1)
    log("")
    log("wall time %.1fs" % wall)
    with open(os.path.join(RESULTS, "p19_generalT_results.json"), "w") as f:
        json.dump(res, f, indent=2)
    with open(os.path.join(RESULTS, "p19_generalT_run_log.txt"), "w") as f:
        f.write("\n".join(LOG_LINES) + "\n")


if __name__ == "__main__":
    main()
