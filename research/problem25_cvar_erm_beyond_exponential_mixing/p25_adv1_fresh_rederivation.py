"""
Problem 25 -- ADVERSARIAL ROUND 1 (fresh notation, fresh code, fresh RNG seeds; designed to REFUTE).

Attack list (each is a way the claim could be wrong):
 A. Algebra: re-verify every exponent identity of the upper-bound proof SYMBOLICALLY (sympy), not by hand.
 B. A second, independent lower-bound route.  The proof uses Pinsker+KL (TV<=0.48).  Here: the Hellinger route
    (TV <= sqrt(1 - A^(2T)), A = Bhattacharyya affinity of Bern(a),Bern(2a), T = n+m-1 xi's).  It must (i) be a valid
    bound, i.e. lie ABOVE the exact-likelihood Bayes error of check 2 turned into TV, and (ii) is sharper.
 C. Fresh optimiser.  Maximise Delta(m,p0) over integers m and reals p0 subject to the EXACT mixing constraint for
    EVERY k (not only k=m-1) and the Hellinger indistinguishability constraint TV<=1/2, and compare with the closed
    form of the theorem: the theorem's choice is one feasible point, so Delta_opt >= Delta_formula must hold; the
    ratio Delta_opt/Delta_formula must stay bounded as n grows (else the closed form would be the wrong SCALING).
 D. A DIFFERENT family inside the same class: a two-state Markov-modulated cluster process (geometric clusters),
    with its exact beta(k) = 2 pi0 pi1 lambda^k, admissible under beta_bar(k) = c0 k^-gamma.  Its worst-case error
    must not decay slower than the theorem's exponent (a SHALLOWER slope than -gamma*eps/((1+gamma)(1+eps)) would
    refute the upper bound).  Compared with the moving-window family of check 4.
 E. Is the factor 2 in beta(k) <= 2(m-k)q sharp?  Window-TV for growing windows and small q: the ratio to 2(m-k)q must
    approach 1 from below; a smaller constant (e.g. 1.5) would be refuted if the ratio exceeds 0.75.
"""
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "p25_adv1_fresh_rederivation.json")
rng = np.random.Generator(np.random.PCG64DXSM(4242001))          # different seed/stream from checks 2-4
out = {}

# ------------------------------------------------------------------ A. symbolic algebra
import sympy as sp
N, M, eps, B, s, s0 = sp.symbols("N M epsilon B s s0", positive=True)
Bexpr = (M * N) ** (1 / (1 + eps))
# (i) M^(1/2) B^((1-eps)/2) N^(-1/2)  ==  M^(1/(1+eps)) N^(-eps/(1+eps))
lhs = sp.sqrt(M) * Bexpr ** ((1 - eps) / 2) / sp.sqrt(N)
rhs = M ** (1 / (1 + eps)) * N ** (-eps / (1 + eps))
r1 = sp.simplify(sp.powsimp(sp.expand_power_base(lhs / rhs, force=True), force=True))
# (ii) M B^(-eps) == rho
r2 = sp.simplify(sp.powsimp(sp.expand_power_base(M * Bexpr ** (-eps) / rhs, force=True), force=True))
# (iii) integral of s^{-(1+eps)/2} from s0 to B  <=  (2/(1-eps)) B^{(1-eps)/2}   (antiderivative check)
F = sp.integrate(s ** (-(1 + eps) / 2), s)
r3 = sp.simplify(F - s ** ((1 - eps) / 2) / ((1 - eps) / 2))
# (iv) exponent: (1-eps)/(2(1+eps)) - 1/2 == -eps/(1+eps)
r4 = sp.simplify((1 - eps) / (2 * (1 + eps)) - sp.Rational(1, 2) + eps / (1 + eps))
# (v) lower-bound scaling: m p0 with m=(c0 n/c)^(1/(1+g)), p0=1/(5n)  ->  n^(-g/(1+g))
g, c0, n = sp.symbols("g c0 n", positive=True)
m_ = (c0 * n * sp.Rational(5, 4)) ** (1 / (1 + g))
sc = sp.simplify(sp.powsimp(sp.expand_power_base(m_ / (5 * n) / (n ** (-g / (1 + g))), force=True), force=True))
# numeric residuals at random parameter draws (high precision), in addition to the symbolic simplifications above
import random
random.seed(7)
num_res = []
for _ in range(20):
    sub = {eps: sp.Rational(random.randint(5, 95), 100), N: sp.Rational(random.randint(10, 10 ** 6)), M: sp.Rational(random.randint(1, 500), 10), g: sp.Rational(random.randint(5, 40), 10), c0: sp.Rational(random.randint(1, 10), 10), n: sp.Rational(random.randint(10 ** 3, 10 ** 9))}
    num_res.append([float(sp.N((lhs / rhs).subs(sub), 30) - 1), float(sp.N((M * Bexpr ** (-eps) / rhs).subs(sub), 30) - 1), float(sp.N(r4.subs(sub), 30))])
    # (v): n-freeness verified by comparing two n values at the same g,c0
    v1 = sp.N((m_ / (5 * n) / (n ** (-g / (1 + g)))).subs({**sub, n: sp.Integer(10 ** 4)}), 30)
    v2 = sp.N((m_ / (5 * n) / (n ** (-g / (1 + g)))).subs({**sub, n: sp.Integer(10 ** 12)}), 30)
    num_res[-1].append(float(v1 / v2 - 1))
max_abs = float(np.max(np.abs(np.array(num_res))))
out["A_symbolic"] = {"i_simplified": str(r1), "ii_simplified": str(r2), "iii_residual": str(r3), "iv_residual": str(r4),
                     "v_ratio_simplified": str(sc), "max_abs_numeric_residual_over_20_random_draws": max_abs}
print("A. symbolic simplifications:", out["A_symbolic"])
assert max_abs < 1e-12

# ------------------------------------------------------------------ B. Hellinger route
def hell_tv_bound(n, m, a):
    T = n + m - 1
    aff = math.sqrt(a * 2 * a) + math.sqrt((1 - a) * (1 - 2 * a))      # Bhattacharyya affinity Bern(a) vs Bern(2a)
    # TV <= sqrt(1 - (aff^T)^2)   (standard: TV <= sqrt(1 - BC^2)), computed in log space
    logBC = T * math.log(aff)
    return math.sqrt(-math.expm1(2 * logBC))

c2 = json.load(open(os.path.join(HERE, "results", "p25_check2_bayes_error_schedule.json")))
rowsB = []
for r in c2["schedule"]:
    n, m, p0 = r["n"], r["m"], r["p0"]
    tvh = hell_tv_bound(n, m, p0)
    bayes_lb_from_hell = 0.5 * (1 - tvh)
    rowsB.append({"gamma": r["gamma"], "n": n, "m": m, "TV_hellinger_upper": tvh, "bayes_floor_from_hellinger": bayes_lb_from_hell,
                  "bayes_error_exact_LR_MC": r["cluster_bayes_error"], "floor_valid": bool(bayes_lb_from_hell <= r["cluster_bayes_error"] + 3 * r["mc_se_approx"]),
                  "proof_floor_0.26": 0.26})
out["B_hellinger"] = rowsB
print("B. Hellinger-route floor vs exact-LR Bayes error (all valid?):", all(x["floor_valid"] for x in rowsB),
      " | hellinger floor range:", round(min(x["bayes_floor_from_hellinger"] for x in rowsB), 3), round(max(x["bayes_floor_from_hellinger"] for x in rowsB), 3),
      " | MC exact range:", round(min(x["bayes_error_exact_LR_MC"] for x in rowsB), 3), round(max(x["bayes_error_exact_LR_MC"] for x in rowsB), 3))

# ------------------------------------------------------------------ C. fresh optimiser for Delta
EPS, ALPHA, MM = 0.5, 0.1, 1.0

def mixing_ok(m, q_max, bb):
    if m <= 1:
        return True
    k = np.arange(1, m, dtype=np.float64)
    return bool(np.all(2.0 * (m - k) * q_max <= bb(k) + 1e-18))

def delta_of(m, p0):
    p1 = -math.expm1(m * math.log1p(-p0))
    p2 = -math.expm1(m * math.log1p(-2 * p0))
    b = (MM / p2) ** (1 / (1 + EPS))
    return (p2 - p1) * b / (2 * ALPHA), p1, p2

def a_c(nn, bb, c):
    ok = lambda a: nn * bb(a) <= c * a
    if ok(1):
        return 1
    hi = 2
    while not ok(hi):
        hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi

rowsC = []
for gamma in (0.5, 1.0, 2.0):
    bb = lambda k, g=gamma: np.minimum(1.0, np.asarray(k, dtype=float) ** (-g))
    for nn in (10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7):
        m_form = a_c(nn, lambda k, g=gamma: min(1.0, k ** (-g)), 0.8)
        d_form, _, p2_form = delta_of(m_form, 1.0 / (5 * nn))
        form_feasible = bool(p2_form <= ALPHA)
        best = (0.0, None, None)
        for m in sorted(set(int(x) for x in np.unique(np.round(np.geomspace(2, min(nn // 2, 40 * m_form), 60))))):
            # largest p0 with (a) exact mixing constraint at th=2 for all k, (b) Hellinger TV <= 1/2
            lo, hi = 0.0, 1.0 / (8 * m)
            def feasible(p0):
                if p0 <= 0:
                    return True
                return mixing_ok(m, 2 * p0, bb) and hell_tv_bound(nn, m, p0) <= 0.5
            if not feasible(1e-300 if lo == 0 else lo):
                continue
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if feasible(mid):
                    lo = mid
                else:
                    hi = mid
            p0 = lo
            if p0 <= 0:
                continue
            p1 = -math.expm1(m * math.log1p(-p0)); p2 = -math.expm1(m * math.log1p(-2 * p0))
            if p2 > ALPHA:
                continue
            d, _, _ = delta_of(m, p0)
            if d > best[0]:
                best = (d, m, p0)
        rowsC.append({"gamma": gamma, "n": nn, "m_formula": m_form, "Delta_formula": d_form, "Delta_opt": best[0], "m_opt": best[1], "p0_opt": best[2],
                      "opt_over_formula": best[0] / d_form if d_form > 0 else None,
                      "formula_feasible_(p2<=alpha)": form_feasible,
                      "opt_ge_formula_when_formula_feasible": (bool(best[0] >= d_form * (1 - 1e-9)) if form_feasible else None)})
        print("C.", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in rowsC[-1].items()})
out["C_fresh_optimiser"] = rowsC

# ------------------------------------------------------------------ D. Markov-modulated family
C0 = 1.0

def markov_L_max(pi, gamma):
    """largest cluster length L (mean sojourn in state 1) such that beta(k)=2 pi(1-pi) lam^k <= C0 k^-gamma for all k>=1."""
    def ok(L):
        s_ = pi / (L * (1 - pi))
        lam = 1 - 1.0 / L - s_
        if lam <= 0:
            return True
        ks = np.unique(np.concatenate([np.arange(1, 400), np.geomspace(1, 60 * L * (1 + math.log(L + 1) * gamma) + 10, 3000)]).astype(np.int64)).astype(float)
        return bool(np.all(2 * pi * (1 - pi) * lam ** ks <= C0 * ks ** (-gamma) + 1e-18))
    if not ok(1.0000001):
        return 1.0
    lo, hi = 1.0, 2.0
    while ok(hi) and hi < 5e6:
        lo, hi = hi, hi * 2
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo

def sim_markov_phat(n, pi, L, nsim):
    s_ = pi / (L * (1 - pi))
    d_ = 1.0 / L
    res = np.empty(nsim)
    for i in range(nsim):
        state = 1 if rng.random() < pi else 0
        t = 0                      # time consumed
        ones = 0
        while t < n:
            dur = int(rng.geometric(d_ if state == 1 else s_))
            take = min(dur, n - t)
            if state == 1:
                ones += take
            t += dur
            state = 1 - state
        res[i] = ones / n
    return res

rowsD = []
c4 = json.load(open(os.path.join(HERE, "results", "p25_check4_minimax_exponent_simulation.json")))
for gamma in (1.0, 2.0):
    series = []
    for nn in (10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7):
        best = None
        for lam in (0.2, 0.5, 1, 2, 5, 10):
            # pi ~ lam * L / n  and L = markov_L_max(pi): solve by fixed-point iteration
            L = 10.0
            for _ in range(12):
                pi = min(0.05, lam * L / nn)
                Lnew = markov_L_max(pi, gamma)
                L = 0.5 * (L + Lnew) if Lnew > 1 else 1.0
            for Lc in sorted(set([L, L / 2, L / 4])):
                if Lc < 1:
                    continue
                pi = min(0.05, lam * Lc / nn)
                Lc = min(Lc, markov_L_max(pi, gamma))
                if pi > ALPHA * 0.98:
                    continue
                b = (MM / pi) ** (1 / (1 + EPS))
                ph = sim_markov_phat(nn, pi, max(Lc, 1.0000001), 600)
                Rhat = b * np.minimum(1.0, ph / ALPHA)
                err = np.abs(Rhat - b * pi / ALPHA)
                q75 = float(np.quantile(err, 0.75))
                if best is None or q75 > best["q75"]:
                    best = {"n": nn, "lam": lam, "pi": pi, "L": Lc, "q75": q75}
        window = [r for r in c4["series"][str(gamma)] if r["n"] == nn][0]["q75"]
        best["window_family_q75"] = window
        best["markov_over_window"] = best["q75"] / window
        series.append(best)
        print("D.", gamma, {k: (round(v, 5) if isinstance(v, float) else v) for k, v in best.items()})
    x = np.log([r["n"] for r in series]); y = np.log([r["q75"] for r in series])
    slope = float(np.polyfit(x, y, 1)[0])
    pred = -(gamma * EPS / ((1 + gamma) * (1 + EPS)))
    rowsD.append({"gamma": gamma, "series": series, "markov_slope": slope, "predicted_slope": pred,
                  "markov_slope_shallower_than_prediction_by_more_than_0.03": bool(slope > pred + 0.03)})
    print("D. gamma", gamma, "Markov-family slope", round(slope, 4), "predicted", round(pred, 4))
out["D_markov_family"] = rowsD

# ------------------------------------------------------------------ E. sharpness of the factor 2
import itertools
def window_tv(m, L, q, k):
    t_lo = -L + 1 - (m - 1); t_hi = k + L - 1; nb = t_hi - t_lo + 1
    Nn = 1 << nb
    idx = np.arange(Nn, dtype=np.int64)
    bits = ((idx[:, None] >> np.arange(nb)[None, :]) & 1).astype(np.int8)
    kk = bits.sum(axis=1)
    pr = (q ** kk) * ((1 - q) ** (nb - kk))
    def zt(t):
        lo = (t - m + 1) - t_lo
        return bits[:, lo:lo + m].max(axis=1).astype(np.int64)
    pc = np.zeros(Nn, dtype=np.int64); fc = np.zeros(Nn, dtype=np.int64)
    for r_, t in enumerate(range(-L + 1, 1)):
        pc |= (zt(t) << r_)
    for r_, t in enumerate(range(k, k + L)):
        fc |= (zt(t) << r_)
    J = np.zeros((1 << L, 1 << L)); np.add.at(J, (pc, fc), pr)
    Pm, Fm = J.sum(1), J.sum(0)
    return 0.5 * float(np.abs(J - np.outer(Pm, Fm)).sum())

rowsE = []
for (m, k, q) in ((3, 1, 0.005), (3, 1, 0.001), (4, 2, 0.001)):
    for L in (4, 6, 7):
        tv = window_tv(m, L, q, k)
        rowsE.append({"m": m, "k": k, "q": q, "L": L, "window_TV": tv, "bound_2(m-k)q": 2 * (m - k) * q, "ratio": tv / (2 * (m - k) * q)})
        print("E.", {kk_: (round(v, 6) if isinstance(v, float) else v) for kk_, v in rowsE[-1].items()})
out["E_factor2_sharpness"] = rowsE

os.makedirs(os.path.dirname(RES), exist_ok=True)
with open(RES, "w") as f:
    json.dump(out, f, indent=1)
print("wrote", RES)
