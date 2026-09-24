"""
Problem 25, check 4 -- does the ERM estimation error, maximised over the moving-window family that is
admissible under a polynomial mixing certificate betabar(k) = c0 k^-gamma, decay with the exponent the theorem
predicts?

For each n, gamma (and eps = 0.5, alpha = 0.1, M = 1, c0 = 1) we scan a grid of trigger probabilities
q = lam/n and cluster lengths m <= m_max(q), where m_max(q) is the LARGEST m for which the exact
Claim-4.2 constraint  2 (m-k) q <= betabar(k)  holds for every k = 1..m-1 (so the process is a member of
the class P(M,eps,betabar)); the hypothesis is h_B with loss b*Z, b = (M/p)^(1/(1+eps)) (moment-saturating),
p = 1-(1-q)^m <= alpha.  ERM error = |R^ - R| = (b/alpha)|p^ - p| (exact for p^ <= alpha).
We record the 75% quantile of the error and take the sup over the (q,m) grid, as a function of n.

Theory (sections 2.2 / 3 / 4):   sup_grid Q75(n)  ~  alpha^-1 M^(1/(1+eps)) (a*(n)/n)^(eps/(1+eps)),
i.e. a log-log slope of  - gamma*eps/((1+gamma)(1+eps))  (polynomial mixing)  vs  - eps/(1+eps)  (i.i.d., m=1).
Only trigger positions are simulated (Z is their deterministic image), so n up to 1e8 is cheap.
"""
import json
import math
import os
import numpy as np

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "p25_check4_minimax_exponent_simulation.json")
rng = np.random.Generator(np.random.PCG64DXSM(777001))

EPS, ALPHA, M, C0 = 0.5, 0.1, 1.0, 1.0


def m_max(q, gamma, cap=200000):
    """largest m with 2(m-k) q <= C0 k^-gamma for all 1<=k<=m-1 (exact constraint of Claim 4.2)."""
    def feasible(m):
        if m <= 1:
            return True
        k = np.arange(1, m, dtype=np.float64)
        return bool(np.all(2.0 * (m - k) * q <= C0 * k ** (-gamma) + 1e-18))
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


def coverage(trig, n, m):
    if len(trig) == 0:
        return 0
    s = np.maximum(trig, 1)
    e = np.minimum(trig + m - 1, n)
    keep = e >= s
    s, e = s[keep], e[keep]
    if len(s) == 0:
        return 0
    nxt = np.append(s[1:] - 1, np.iinfo(np.int64).max)
    return int(np.sum(np.minimum(e, nxt) - s + 1))


def sim_phat(n, m, q, nsim):
    T = n + m - 1
    Ks = rng.binomial(T, q, size=nsim)
    out = np.empty(nsim)
    for i, K in enumerate(Ks):
        if K == 0:
            out[i] = 0.0
            continue
        pos = np.unique(rng.integers(0, T, size=int(K))) + (2 - m)
        out[i] = coverage(pos, n, m) / n
    return out


def cell_q75(n, m, q, nsim):
    p = 1 - (1 - q) ** m
    if p > ALPHA * 0.98:
        return None
    b = (M / p) ** (1 / (1 + EPS))
    ph = sim_phat(n, m, q, nsim)
    # exact ERM value for the two-point loss X in {0,b}:  R^ = b * min(1, p^/alpha)
    Rhat = b * np.minimum(1.0, ph / ALPHA)
    err = np.abs(Rhat - b * p / ALPHA)
    return float(np.quantile(err, 0.75)), float(np.median(err)), float(p), float(b)


def main():
    nsim = 1200
    ns = [10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8]
    lams = [0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]
    out = {"params": {"eps": EPS, "alpha": ALPHA, "M": M, "c0": C0, "nsim": nsim}, "series": {}}
    for gamma in (0.5, 1.0, 2.0, "iid"):
        rows = []
        for n in ns:
            best = None
            for lam in lams:
                q = lam / n
                if gamma == "iid":
                    ms = [1]
                else:
                    mm = m_max(q, gamma)
                    ms = sorted(set([mm, max(1, mm // 2), max(1, mm // 4), max(1, mm // 8)]))
                for m in ms:
                    r = cell_q75(n, m, q, nsim)
                    if r is None:
                        continue
                    q75, med, p, b = r
                    if best is None or q75 > best["q75"]:
                        best = {"n": n, "lam": lam, "q": q, "m": m, "p": p, "b": b, "q75": q75, "median": med}
            rows.append(best)
            print(gamma, best)
        out["series"][str(gamma)] = rows
    # fit slopes on n >= 1e4
    fits = {}
    for gamma in ("0.5", "1.0", "2.0", "iid"):
        rows = [r for r in out["series"][gamma] if r is not None and r["n"] >= 10 ** 4]
        x = np.log([r["n"] for r in rows]); y = np.log([r["q75"] for r in rows])
        slope = float(np.polyfit(x, y, 1)[0])
        pred = -(EPS / (1 + EPS)) if gamma == "iid" else -(float(gamma) * EPS / ((1 + float(gamma)) * (1 + EPS)))
        fits[gamma] = {"empirical_slope": slope, "predicted_slope": pred}
        print("gamma", gamma, "empirical log-log slope", round(slope, 4), "predicted", round(pred, 4))
    out["fits"] = fits
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", RES)


if __name__ == "__main__":
    main()
