"""
Problem 25 -- ADVERSARIAL ROUND 2 (hostile stress; fresh seeds).  Each block tries to break a specific claim.

 F. Exponential mixing (beta_bar = c0 e^(-c1 k)): the theorem claims N* ~ n/ln n, i.e. worst-case error
    ~ (ln n / n)^(eps/(1+eps)).  Test on the moving-window family: the ratio  Q75(n) / n^(-eps/(1+eps))  must GROW like
    (ln n)^(eps/(1+eps)) -- fit its log-log slope against ln n (predicted 1/3 for eps = 1/2).  A slope near 0 would mean
    "no log loss" (refuting the exponential-case lower bound); a much larger slope would mean a worse-than-log loss.
 G. Multi-scale adversary.  Two independent cluster streams (q_j, m_j, b_j), beta budget split between them (the beta of
    independent components is bounded by the SUM of their betas, so budget-splitting keeps the process in the class),
    E X^(1+eps) scaled to M.  Random search for the largest 75%-quantile error at n = 1e5, gamma = 1.  If a multi-scale
    mixture beat the single-scale worst case by a large factor the "matching up to constants" claim would need a bigger
    constant (the upper bound itself would still hold; only its tightness constant is at issue).
 H. Boundary eps.  Slopes of the window-family worst case at eps = 0.1 and eps = 0.9 (gamma = 1): predicted
    -gamma*eps/((1+gamma)(1+eps)).
"""
import json
import math
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "p25_adv2_stress.json")
rng = np.random.Generator(np.random.PCG64DXSM(9090909))
out = {}


def m_max_generic(q, beta_fun, cap=200000):
    def feasible(m):
        if m <= 1:
            return True
        k = np.arange(1, m, dtype=np.float64)
        return bool(np.all(2.0 * (m - k) * q <= beta_fun(k) + 1e-18))
    if not feasible(2):
        return 1
    lo, hi = 2, 4
    while hi < cap and feasible(hi):
        lo, hi = hi, hi * 2
    hi = min(hi, cap)
    if feasible(hi):
        return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if feasible(mid):
            lo = mid
        else:
            hi = mid
    return lo


def runs_of(trig, n, m):
    if len(trig) == 0:
        return np.empty((0, 2), dtype=np.int64)
    s = np.maximum(trig, 1)
    e = np.minimum(trig + m - 1, n)
    keep = e >= s
    s, e = s[keep], e[keep]
    if len(s) == 0:
        return np.empty((0, 2), dtype=np.int64)
    # merge (s sorted, e sorted since equal length)
    runs = []
    cs, ce = int(s[0]), int(e[0])
    for a, b in zip(s[1:], e[1:]):
        if a <= ce + 1:
            ce = max(ce, int(b))
        else:
            runs.append((cs, ce)); cs, ce = int(a), int(b)
    runs.append((cs, ce))
    return np.array(runs, dtype=np.int64)


def draw_triggers(n, m, q):
    T = n + m - 1
    K = int(rng.binomial(T, q))
    if K == 0:
        return np.empty(0, dtype=np.int64)
    return np.sort(np.unique(rng.integers(0, T, size=K))) + (2 - m)


def inter_len(A, B):
    i = j = 0
    tot = 0
    while i < len(A) and j < len(B):
        lo = max(A[i, 0], B[j, 0]); hi = min(A[i, 1], B[j, 1])
        if hi >= lo:
            tot += int(hi - lo + 1)
        if A[i, 1] < B[j, 1]:
            i += 1
        else:
            j += 1
    return tot


def cvar_atoms(vals, w, alpha):
    vals = np.asarray(vals, float); w = np.asarray(w, float)
    ts = np.concatenate([[0.0], vals])
    G = [t + np.sum(w * np.maximum(vals - t, 0.0)) / alpha for t in ts]
    return float(min(G))


EPS, ALPHA, MM = 0.5, 0.1, 1.0

# ---------------------------------------------------------------- F. exponential mixing
def sim_phat(n, m, q, nsim):
    res = np.empty(nsim)
    for i in range(nsim):
        trig = draw_triggers(n, m, q)
        r = runs_of(trig, n, m)
        res[i] = (np.sum(r[:, 1] - r[:, 0] + 1) / n) if len(r) else 0.0
    return res


def worst_q75(n, beta_fun, eps, alpha, nsim=1000, lams=(0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20)):
    best = None
    for lam in lams:
        q = lam / n
        mm = m_max_generic(q, beta_fun)
        for m in sorted(set([mm, max(1, mm // 2), max(1, mm // 4)])):
            p = 1 - (1 - q) ** m
            if p > 0.98 * alpha:
                continue
            b = (MM / p) ** (1 / (1 + eps))
            ph = sim_phat(n, m, q, nsim) if m > 1 else rng.binomial(n, q, size=nsim) / n
            err = np.abs(b * np.minimum(1.0, ph / alpha) - b * p / alpha)
            q75 = float(np.quantile(err, 0.75))
            if best is None or q75 > best["q75"]:
                best = {"n": n, "lam": lam, "m": m, "p": p, "q75": q75}
    return best

expo = lambda k: np.minimum(1.0, 1.0 * np.exp(-1.0 * np.asarray(k, dtype=float)))
rowsF = []
for n in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8):
    r = worst_q75(n, expo, EPS, ALPHA)
    r["q75_over_n_pow"] = r["q75"] / n ** (-EPS / (1 + EPS))
    rowsF.append(r)
    print("F.", {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
x = np.log(np.log([r["n"] for r in rowsF])); y = np.log([r["q75_over_n_pow"] for r in rowsF])
slope_log = float(np.polyfit(x, y, 1)[0])
# same statistic for the iid case (m=1): must be ~ flat in ln n
def iid_q75(n, eps, alpha):
    best = 0
    for lam in (0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20):
        q = lam / n
        b = (MM / q) ** (1 / (1 + eps))
        ph = rng.binomial(n, q, size=2000) / n
        err = np.abs(b * np.minimum(1.0, ph / alpha) - b * q / alpha)
        best = max(best, float(np.quantile(err, 0.75)))
    return best
yi = np.log([iid_q75(r["n"], EPS, ALPHA) / r["n"] ** (-EPS / (1 + EPS)) for r in rowsF])
slope_iid = float(np.polyfit(x, yi, 1)[0])
out["F_exponential"] = {"rows": rowsF, "log_log_slope_of_ratio_vs_ln_n": slope_log, "predicted": EPS / (1 + EPS),
                        "iid_control_slope": slope_iid}
print("F. slope of log(Q75/n^-1/3) vs log(ln n):", round(slope_log, 3), "(predicted 1/3=0.333; iid control", round(slope_iid, 3), ")")

# ---------------------------------------------------------------- G. multi-scale adversary
def expcap(n, gamma):
    return lambda k: np.minimum(1.0, np.asarray(k, dtype=float) ** (-gamma))

def eval_mixture(n, cfg, gamma, nsim):
    (q1, m1, om1), (q2, m2, om2) = cfg
    pf = lambda om: (lambda k: om * np.minimum(1.0, np.asarray(k, dtype=float) ** (-gamma)))
    p1 = 1 - (1 - q1) ** m1; p2 = 1 - (1 - q2) ** m2
    # unscaled b's: b1 = 1, b2 = r (relative scale chosen at random by caller through cfg[2] ... use cfg tuple extension)
    return p1, p2

best_single = None
rowsG = []
n = 10 ** 5
gamma = 1.0
# single-scale reference (moving window, gamma=1, n=1e5) is check 4's value
c4 = json.load(open(os.path.join(HERE, "results", "p25_check4_minimax_exponent_simulation.json")))
ref = [r for r in c4["series"]["1.0"] if r["n"] == n][0]["q75"]
Q_best = 0.0
cfg_best = None
for trial in range(220):
    om1 = float(rng.uniform(0.2, 0.8)); om2 = 1.0 - om1
    lam1, lam2 = float(np.exp(rng.uniform(math.log(0.05), math.log(20)))), float(np.exp(rng.uniform(math.log(0.05), math.log(20))))
    q1, q2 = lam1 / n, lam2 / n
    m1 = m_max_generic(q1, lambda k, om=om1: om * np.minimum(1.0, np.asarray(k, dtype=float) ** (-gamma)))
    m2 = m_max_generic(q2, lambda k, om=om2: om * np.minimum(1.0, np.asarray(k, dtype=float) ** (-gamma)))
    m1 = max(1, int(m1 * rng.uniform(0.3, 1.0))); m2 = max(1, int(m2 * rng.uniform(0.3, 1.0)))
    p1 = 1 - (1 - q1) ** m1; p2 = 1 - (1 - q2) ** m2
    rscale = float(np.exp(rng.uniform(math.log(0.02), math.log(50))))       # b2 / b1
    wts = np.array([p1 * (1 - p2), (1 - p1) * p2, p1 * p2])
    vals_unit = np.array([1.0, rscale, 1.0 + rscale])
    b1 = (MM / np.sum(wts * vals_unit ** (1 + EPS))) ** (1 / (1 + EPS))
    vals = b1 * vals_unit
    if p1 + p2 > 0.9 * ALPHA:
        continue
    Rpop = cvar_atoms(vals, wts, ALPHA)
    errs = np.empty(300)
    for i in range(300):
        A = runs_of(draw_triggers(n, m1, q1), n, m1)
        Bq = runs_of(draw_triggers(n, m2, q2), n, m2)
        c1 = int(np.sum(A[:, 1] - A[:, 0] + 1)) if len(A) else 0
        c2 = int(np.sum(Bq[:, 1] - Bq[:, 0] + 1)) if len(Bq) else 0
        c12 = inter_len(A, Bq) if (len(A) and len(Bq)) else 0
        w_hat = np.array([c1 - c12, c2 - c12, c12]) / n
        errs[i] = abs(cvar_atoms(vals, w_hat, ALPHA) - Rpop)
    q75 = float(np.quantile(errs, 0.75))
    rowsG.append({"lam1": lam1, "lam2": lam2, "m1": m1, "m2": m2, "b2_over_b1": rscale, "q75": q75})
    if q75 > Q_best:
        Q_best, cfg_best = q75, rowsG[-1]
out["G_multiscale"] = {"n": n, "gamma": gamma, "single_scale_reference_q75": ref, "best_mixture_q75": Q_best,
                       "ratio_best_mixture_over_single": Q_best / ref, "best_cfg": cfg_best, "n_configs_evaluated": len(rowsG)}
print("G. multi-scale best Q75 =", round(Q_best, 4), " single-scale reference =", round(ref, 4), " ratio =", round(Q_best / ref, 3), cfg_best)

# ---------------------------------------------------------------- H. boundary eps
rowsH = []
for eps in (0.1, 0.9):
    series = []
    for n in (10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7):
        bf = lambda k: np.minimum(1.0, np.asarray(k, dtype=float) ** (-1.0))
        r = worst_q75(n, bf, eps, 0.1, nsim=800)
        series.append(r)
    x = np.log([r["n"] for r in series]); y = np.log([r["q75"] for r in series])
    slope = float(np.polyfit(x, y, 1)[0])
    pred = -(1.0 * eps / ((1 + 1.0) * (1 + eps)))
    rowsH.append({"eps": eps, "series": series, "empirical_slope": slope, "predicted_slope": pred})
    print("H. eps", eps, "empirical slope", round(slope, 4), "predicted", round(pred, 4))
out["H_boundary_eps"] = rowsH

with open(RES, "w") as f:
    json.dump(out, f, indent=1)
print("wrote", RES)
