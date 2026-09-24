"""Problem 27 / experiment 5 -- a computational BARRIER certificate: the on/off hidden-rare-event family cannot yield a lower bound
above max{Theorem 1(a), Theorem 1(b)} (up to constants), because a scale-POOLING learner has worst-case ratio ~ additive rate on it.

Family G(p, S):  m epochs of length L (T = mL), boundaries known;  D = 1.  arm 1 = 1;  arm 2 = 0 in an off epoch, = M w.p. p (else 0),
M = 2/p, in an on epoch j in S.  Adversary picks p in (0, 1/2] and the on-set S (any subset).  Moment-free normalisation
b(p) = 2 p^{-e/(1+e)} if S non-empty, b = 1 if S is empty (null instance).

Pooling learner Lrn(nbar): in every epoch explore arm 2 nbar times (first), then commit to arm 1.  On the FIRST revealed rare event it
learns (p, M) exactly and from then on uses the Bayes-optimal per-epoch rule for known p: explore n*(p) = argmin_n [n + (L-n)(1-p)^n],
then commit; in the epoch where the reveal happens it plays arm 2 to the end of the epoch.
Expected regret is computed EXACTLY (no simulation) by dynamic programming over (epoch, number of on-epochs so far) maximised over S.
Value:  F(nbar) = max( m*nbar [null] , max_p max_S R(p,S)/b(p) );  V = min_nbar F(nbar).  V is an UPPER bound on the game value of the
family, hence on any lower bound obtainable from it.  We compare V with  T^{d}  and  (m)^{e/(1+e)} T^{1/(1+e)}  and with the H-rate
m^{e/(1+2e)} T^{d} that per-epoch independent exploration would give.
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def n_star(L, p):
    n = np.arange(0, L + 1, dtype=float)
    h = n + (L - n) * (1 - p) ** n
    return int(np.argmin(h))


def worst_S_regret(m, L, p, nbar):
    """max over on-sets S of the expected total regret of the pooling learner (exact DP over (j, c))."""
    ns = n_star(L, p)
    a_pre = (1 - p) ** nbar            # survive one on-epoch without reveal
    on_pre = (L - nbar) * a_pre        # regret of an on epoch in pre-reveal mode (no reveal in it)
    off_pre = float(nbar)
    on_post = (L - ns) * (1 - p) ** ns
    off_post = float(ns)
    # dp[c] = max expected regret accumulated so far, c = number of on epochs so far
    NEG = -1e300
    cs = np.arange(m + 1, dtype=float)
    q = a_pre ** cs
    r_off = q * off_pre + (1 - q) * off_post
    r_on = q * on_pre + (1 - q) * on_post
    dp = np.full(m + 1, NEG)
    dp[0] = 0.0
    for j in range(m):
        new = dp + r_off                                   # epoch j off: c unchanged
        cand = np.full(m + 1, NEG)
        cand[1:] = dp[:-1] + r_on[:-1]                      # epoch j on: c -> c+1
        dp = np.maximum(new, cand)
    return float(dp.max())


def value(m, L, e, ps, nbars):
    best = (1e300, None)
    for nb in nbars:
        F = float(m * nb)                               # null
        for p in ps:
            b = 2.0 * p ** (-e / (1 + e))
            F = max(F, worst_S_regret(m, L, p, nb) / b)
            if F >= best[0]:
                break
        if F < best[0]:
            best = (F, nb)
    return best


def main():
    out = []
    for e in (1.0, 0.5):
        d = (1 + e) / (1 + 2 * e)
        for L in (2000, 20000):
            for m in (1, 4, 16, 64):
                T = m * L
                ps = np.geomspace(1e-9, 0.45, 70)
                nbars = np.unique(np.round(np.geomspace(1, min(L / 2, 3 * T ** d / max(m, 1) + 5), 60)).astype(int))
                F, nb = value(m, L, e, ps, nbars)
                Aa = T ** d
                Ab = (m) ** (e / (1 + e)) * T ** (1 / (1 + e))
                Hh = m ** (e / (1 + 2 * e)) * T ** d
                row = dict(eps=e, L=L, m=m, T=T, V=F, nbar=int(nb), T_pow_d=Aa, known_scale_term=Ab, H_rate=Hh,
                           V_over_T_pow_d=F / Aa, V_over_max_lb_terms=F / max(Aa, Ab), V_over_H=F / Hh)
                out.append(row)
                print("eps=%.1f L=%d m=%d T=%d : V=%.1f (nbar=%d)  V/T^d=%.2f  V/max(T^d, m^{e/(1+e)}T^{1/(1+e)})=%.2f  V/H=%.2f" % (
                    e, L, m, T, F, nb, F / Aa, F / max(Aa, Ab), F / Hh), flush=True)
    json.dump(out, open(os.path.join(HERE, "results", "p27_exp5_pooling_family_value.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
