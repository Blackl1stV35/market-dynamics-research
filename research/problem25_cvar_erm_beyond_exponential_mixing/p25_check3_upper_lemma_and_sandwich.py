"""
Problem 25, check 3 --
3a. The Step-4 lemma of the upper bound (section 3):   E sup_{t in [0,B]} |(P_N - P)(min(X,B) - t)_+|
        <=  Psi(N) = (1 + 2/(1-eps)) M^(1/(1+eps)) N^(-eps/(1+eps)),   B = (M N)^(1/(1+eps)),
    tested by Monte Carlo on i.i.d. Pareto samples that saturate the moment bound (tail index
    kappa = 1+eps+0.02, scaled so that E X^(1+eps) = M = 1).  The supremum over t of the piecewise-linear
    process is computed EXACTLY (its maximum is at a knot min(X_(i),B), or at 0 or B).
3b. The sandwich: the empirical sup-over-family 75%-quantile of the ERM estimation error (from check 4's JSON)
    must lie above the Le Cam constant Delta (a two-point estimation bound for ANY estimator: |R~ - R_th| >= Delta
    with probability >= 1/4 for some th) and below the upper-bound scale alpha^-1 C_eps rho(N)/delta.
"""
import json
import math
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "p25_check3_upper_lemma_and_sandwich.json")
rng = np.random.Generator(np.random.PCG64DXSM(31415926))


def pareto_scaled(eps, size, kappa):
    # P(X > s) = min(1, (s0/s)^kappa); E X^(1+eps) = kappa s0^(1+eps)/(kappa-1-eps) = 1
    s0 = ((kappa - 1 - eps) / kappa) ** (1 / (1 + eps))
    u = rng.random(size)
    return s0 * u ** (-1.0 / kappa), s0


def exact_mean_trunc(s0, kappa, t, B):
    """P(min(X,B) - t)_+ = int_t^B Fbar(s) ds for the Pareto tail Fbar(s)=min(1,(s0/s)^kappa)."""
    def I(a, b):  # int_a^b min(1,(s0/s)^kappa) ds
        if b <= a:
            return 0.0
        lo1, hi1 = a, min(b, s0)
        part1 = max(0.0, hi1 - lo1)
        lo2 = max(a, s0)
        if b <= lo2:
            return part1
        part2 = (s0 ** kappa) * (lo2 ** (1 - kappa) - b ** (1 - kappa)) / (kappa - 1)
        return part1 + part2
    return I(t, B)


def sup_dev(x, s0, kappa, B):
    """exact sup_{t in [0,B]} | (1/N) sum (min(x_i,B)-t)_+ - int_t^B Fbar |  (knots + endpoints)."""
    y = np.sort(np.minimum(x, B))
    N = len(y)
    cs = np.concatenate([[0.0], np.cumsum(y)])
    knots = np.unique(np.concatenate([[0.0, B], y]))
    # empirical mean of (y-t)_+ at each knot t: (1/N) sum_{y_i>t}(y_i - t)
    idx = np.searchsorted(y, knots, side="right")     # number of y_i <= t
    emp = ((cs[N] - cs[idx]) - (N - idx) * knots) / N
    # population part: vectorised closed form for Pareto tail
    def pop(t):
        """J(t) = int_t^B Fbar(s) ds,  Fbar(s) = min(1,(s0/s)^kappa), assuming B >= s0."""
        t = np.asarray(t, dtype=float)
        tail = (s0 ** kappa) / (kappa - 1)
        out = np.where(t < s0,
                       (s0 - t) + tail * (s0 ** (1 - kappa) - B ** (1 - kappa)),
                       tail * (np.maximum(t, s0) ** (1 - kappa) - B ** (1 - kappa)))
        return out
    # emp - pop is CONCAVE between consecutive knots (emp linear, pop convex), so the maximum of (emp - pop) may be
    # interior: it sits where the empirical survival fraction c equals Fbar(t), i.e. t* = s0 * c^(-1/kappa).
    c = (N - idx) / N                                  # survival fraction on (knot_i, knot_{i+1})
    cand = np.where(c > 0, s0 * np.maximum(c, 1e-300) ** (-1.0 / kappa), np.inf)
    nxt = np.append(knots[1:], np.inf)
    ok = (c > 0) & (c <= 1) & (cand > knots) & (cand < nxt) & (cand <= B)
    cand = cand[ok]
    tt = np.concatenate([knots, cand])
    ys_idx = np.searchsorted(y, tt, side="right")
    emp2 = ((cs[N] - cs[ys_idx]) - (N - ys_idx) * tt) / N
    pv = pop(tt)
    return float(np.max(np.abs(emp2 - pv)))


def main():
    out = {"lemma": [], "sandwich": []}
    for eps in (0.2, 0.5, 0.8):
        kappa = 1 + eps + 0.02
        for N in (100, 1000, 10000, 100000):
            reps = 300 if N <= 10000 else 60
            B = (1.0 * N) ** (1 / (1 + eps))
            vals = []
            for _ in range(reps):
                x, s0 = pareto_scaled(eps, N, kappa)
                vals.append(sup_dev(x, s0, kappa, B))
            Psi = (1 + 2 / (1 - eps)) * N ** (-eps / (1 + eps))
            rho = N ** (-eps / (1 + eps))
            row = {"eps": eps, "N": N, "reps": reps, "E_sup_mc": float(np.mean(vals)), "Psi": Psi, "rho": rho,
                   "ratio_E_over_Psi": float(np.mean(vals) / Psi), "ratio_E_over_rho": float(np.mean(vals) / rho)}
            out["lemma"].append(row)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    # 3b sandwich
    c4 = json.load(open(os.path.join(HERE, "results", "p25_check4_minimax_exponent_simulation.json")))
    eps, alpha, M = c4["params"]["eps"], c4["params"]["alpha"], c4["params"]["M"]

    def a_c(n, bb, c):
        ok = lambda a: n * bb(a) <= c * a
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
    for g in ("0.5", "1.0", "2.0"):
        gamma = float(g)
        bb = lambda k, gm=gamma: min(1.0, k ** (-gm))
        for r in c4["series"][g]:
            n = r["n"]
            m_lo = a_c(n, bb, 0.8)
            a_up = a_c(n, bb, 1.0 / 8.0)
            Delta = 0.1875 * M ** (1 / (1 + eps)) / alpha * (m_lo / (5.0 * n)) ** (eps / (1 + eps))
            N_up = n / (2.0 * a_up)
            Cps = 2 + 2 / (1 - eps)
            rho = M ** (1 / (1 + eps)) * N_up ** (-eps / (1 + eps))
            U = Cps * rho / (alpha * (1 / 48.0))
            row = {"gamma": gamma, "n": n, "m_lower": m_lo, "a_upper": a_up, "grid_Q75": r["q75"], "Delta_lower": Delta,
                   "U_upper_(delta=1/48)": U, "Q75_over_Delta": r["q75"] / Delta, "U_over_Q75": U / r["q75"],
                   "sandwich_holds": bool(Delta <= r["q75"] <= U)}
            out["sandwich"].append(row)
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()})
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w") as f:
        json.dump(out, f, indent=1)
    print("all sandwich cells hold:", all(r["sandwich_holds"] for r in out["sandwich"]),
          " | lemma max ratio E/Psi:", max(r["ratio_E_over_Psi"] for r in out["lemma"]))


if __name__ == "__main__":
    main()
