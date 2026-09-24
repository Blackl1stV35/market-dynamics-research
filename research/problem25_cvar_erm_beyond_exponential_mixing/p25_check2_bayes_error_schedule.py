"""
Problem 25, check 2 -- the Le Cam lower bound (section 4.4) tested against the EXACT Bayes-optimal
test, computed with an exact forward-filter likelihood of the moving-window process (a hidden
Markov model on the "age since last trigger"), NOT with the Pinsker/KL bound used in the proof.

Theory says (section 4.4-4.5): along the schedule m = a_{4/5}(n), p0 = 1/(5n), the two laws P_1, P_2
of Z_1..Z_n satisfy TV < 0.48, hence the Bayes-optimal (equal-prior) test error is >= 0.26.
A Monte-Carlo estimate of the exact-likelihood-ratio test's error that came out clearly BELOW 0.26
(beyond Monte-Carlo noise) would refute the construction.  We also report:
  * the i.i.d. analogue (same marginal p_th, same n): its Bayes error is computed exactly;
  * (2b) a fixed-(p0,m) demonstration that the cluster process at sample size n behaves like an
    i.i.d. process at sample size ~ n/m.
Only trigger positions are simulated (Z is a deterministic function of them), so n up to 1e9 is cheap.
"""
import json
import math
import os
import numpy as np
from scipy import stats

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "p25_check2_bayes_error_schedule.json")
rng = np.random.Generator(np.random.PCG64DXSM(202609250))


def a_c(n, betabar, c):
    def ok(a):
        return n * betabar(a) <= c * a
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


def sample_triggers(n, m, q, size_rng):
    """positions (times) of triggers xi_s=1, s in [2-m, n], i.i.d. Bernoulli(q)."""
    T = n + m - 1
    K = int(size_rng.binomial(T, q))
    if K == 0:
        return np.empty(0, dtype=np.int64)
    if K > T // 2:
        raise ValueError("too dense for this sampler")
    s = set()
    while len(s) < K:
        need = K - len(s)
        for v in size_rng.integers(0, T, size=need):
            s.add(int(v))
    return np.sort(np.fromiter(s, dtype=np.int64)) + (2 - m)


def runs_from_triggers(trig, n, m):
    """maximal runs [start,end] (inclusive, 1-based) of Z_t=1 inside 1..n."""
    if len(trig) == 0:
        return []
    lo = np.maximum(trig, 1)
    hi = np.minimum(trig + m - 1, n)
    keep = hi >= lo
    lo, hi = lo[keep], hi[keep]
    runs = []
    cs, ce = None, None
    for a, b in zip(lo, hi):
        if cs is None:
            cs, ce = int(a), int(b)
        elif a <= ce + 1:
            ce = max(ce, int(b))
        else:
            runs.append((cs, ce)); cs, ce = int(a), int(b)
    if cs is not None:
        runs.append((cs, ce))
    return runs


def loglik_runs(runs, n, m, q):
    """exact log P(Z_{1..n}) under the moving-window process with trigger prob q (forward filter)."""
    l1q = math.log1p(-q)
    v = np.zeros(m + 1)
    v[:m] = q * (1 - q) ** np.arange(m)
    v[m] = (1 - q) ** m
    cold_only = False
    ll = 0.0
    t = 1  # next time index to explain

    def step(v, z):
        w = np.empty(m + 1)
        w[0] = q * v.sum()
        w[1:m] = (1 - q) * v[0:m - 1]
        w[m] = (1 - q) * (v[m - 1] + v[m])
        if z == 1:
            w[m] = 0.0
        else:
            w[:m] = 0.0
        c = w.sum()
        return w / c, math.log(c)

    def do_zeros(v, cold_only, L):
        if L <= 0:
            return v, cold_only, 0.0
        if cold_only:
            return v, True, L * l1q
        v2, lc = step(v, 0)
        return v2, True, lc + (L - 1) * l1q

    for (s, e) in runs:
        v, cold_only, d = do_zeros(v, cold_only, s - t)
        ll += d
        for _ in range(e - s + 1):
            v, lc = step(v, 1)
            ll += lc
        cold_only = False
        t = e + 1
    v, cold_only, d = do_zeros(v, cold_only, n + 1 - t)
    ll += d
    return ll


def iid_bayes_error(n, p1, p2):
    """exact equal-prior Bayes error for n i.i.d. Bernoulli(p) samples, p1 vs p2 (p2>p1):
    0.5 * sum_k min(pmf1, pmf2), summed over a window that carries all non-negligible mass."""
    mu1, mu2 = n * p1, n * p2
    lo = max(0, int(math.floor(mu1 - 14 * math.sqrt(mu1 + 1) - 10)))
    hi = min(n, int(math.ceil(mu2 + 14 * math.sqrt(mu2 + 1) + 10)))
    ks = np.arange(lo, hi + 1)
    a1 = stats.binom.pmf(ks, n, p1)
    a2 = stats.binom.pmf(ks, n, p2)
    return 0.5 * float(np.minimum(a1, a2).sum())


def mc_bayes_error(n, m, p0, nsim):
    e1 = e2 = 0.0
    pooled_llr = {1: [], 2: []}
    for th in (1, 2):
        q = th * p0
        errs = 0.0
        for _ in range(nsim):
            trig = sample_triggers(n, m, q, rng)
            runs = runs_from_triggers(trig, n, m)
            l1 = loglik_runs(runs, n, m, p0)
            l2 = loglik_runs(runs, n, m, 2 * p0)
            llr = l2 - l1
            pooled_llr[th].append(llr)
            if th == 1:
                errs += 1.0 if llr > 0 else (0.5 if llr == 0 else 0.0)
            else:
                errs += 1.0 if llr < 0 else (0.5 if llr == 0 else 0.0)
        if th == 1:
            e1 = errs / nsim
        else:
            e2 = errs / nsim
    return 0.5 * (e1 + e2), e1, e2


def main():
    out = {"schedule": [], "fixed_pm": []}
    # ---- self-check of the likelihood: exact enumeration for tiny n against the forward filter
    n0, m0, q0 = 9, 3, 0.15
    from itertools import product
    # all xi configurations over times 2-m0..n0 => Z law; compare sum of forward likelihoods to 1
    probs = {}
    T = n0 + m0 - 1
    for bits in product((0, 1), repeat=T):
        pr = (q0 ** sum(bits)) * ((1 - q0) ** (T - sum(bits)))
        trig = np.array([i + (2 - m0) for i, b in enumerate(bits) if b], dtype=np.int64)
        runs = runs_from_triggers(trig, n0, m0)
        key = tuple(runs)
        probs[key] = probs.get(key, 0.0) + pr
    maxdiff = 0.0
    ssum = 0.0
    for key, pr in probs.items():
        ll = loglik_runs(list(key), n0, m0, q0)
        maxdiff = max(maxdiff, abs(math.exp(ll) - pr))
        ssum += math.exp(ll)
    print(f"forward-filter self-check vs enumeration (n={n0}, m={m0}, q={q0}): max |P_fwd - P_enum| = {maxdiff:.3e}; sum P_fwd over patterns = {ssum:.12f}")
    out["forward_filter_selfcheck"] = {"n": n0, "m": m0, "q": q0, "max_abs_diff": maxdiff, "sum_prob": ssum}
    assert maxdiff < 1e-12 and abs(ssum - 1) < 1e-9

    # ---- schedule
    nsim = 2000
    grid = {0.5: (10 ** 3, 10 ** 4, 3 * 10 ** 4), 1.0: (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6),
            2.0: (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9)}
    for gamma in (0.5, 1.0, 2.0):
        bb = lambda k, g=gamma: min(1.0, k ** (-g))
        for n in grid[gamma]:
            m = a_c(n, bb, 4.0 / 5.0)
            if m < 2 or m > 5 * n / 8:
                continue
            p0 = 1.0 / (5 * n)
            bay, e1, e2 = mc_bayes_error(n, m, p0, nsim)
            p1 = 1 - (1 - p0) ** m
            p2 = 1 - (1 - 2 * p0) ** m
            iid = iid_bayes_error(n, p1, p2)
            se = math.sqrt(0.25 / (2 * nsim))
            row = {"gamma": gamma, "n": n, "m": m, "p0": p0, "p1": p1, "p2": p2, "cluster_bayes_error": bay,
                   "err_under_th1": e1, "err_under_th2": e2, "mc_se_approx": se, "iid_same_marginal_bayes_error": iid,
                   "theory_floor": 0.26, "cluster_error_minus_floor_in_se": (bay - 0.26) / se}
            out["schedule"].append(row)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})

    # ---- 2b: fixed (p0,m): cluster process at n vs iid at n/m
    for (p0, m) in ((0.002, 10), (0.002, 30), (0.0005, 60)):
        for n in (500, 1500, 4000, 12000):
            nsim2 = 2500
            bay, e1, e2 = mc_bayes_error(n, m, p0, nsim2)
            p1 = 1 - (1 - p0) ** m
            p2 = 1 - (1 - 2 * p0) ** m
            row = {"p0": p0, "m": m, "n": n, "cluster_bayes_error": bay, "iid_at_n": iid_bayes_error(n, p1, p2),
                   "iid_at_n_over_m": iid_bayes_error(max(1, n // m), p1, p2)}
            out["fixed_pm"].append(row)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", RES)


if __name__ == "__main__":
    main()
