"""Problem 27 / experiment 2 -- exact (analytic) worst-case-family regret of the u-unaware restarted MoM-ETC of Theorem 2,
compared with Theorem 1 (lower bounds) and Theorem 2 (upper-bound exponents).

Algorithm (Theorem 2, unknown u, epsilon known or not; Upsilon needed only to tune H):
  blocks of length H; in each block explore both arms n = ceil(H^zeta) times (round robin), compute the median-of-means
  (B odd blocks of equal size, B ~ 1 + 8 ln H as in BCL13 Lemma 2 with delta = 1/H) of each arm, commit to the arm with
  the larger MoM (ties -> arm 1) for the rest of the block, then restart.  zeta = (1+e)/(1+2e) if e known, 2/3 otherwise.

Hard family (K=2, unit D=1):  arm 1 = 1 (deterministic);  arm 2 = 0 (off) or M w.p. p else 0 with M = 2/p (on).
  * off block:  regret n (arm-2 exploration pulls)         ; commit -> arm 1.
  * on  block:  regret n (arm-1 exploration pulls) + (H-2n) * (1 - P_pick(p))   [commit to arm 2 iff MoM_2 > 1]
  * a block that contains an on/off switch: regret <= H (gap is 1).
Scale normalisation (moment-free rate): u^{1/(1+e)} = 1 for an instance with no on-epoch, = 2 p^{-e/(1+e)} otherwise.
Adversary (max over): null (f=0, no switch); visible-switch instance (Upsilon switches of bounded arms, scale 1);
                      on/off instance with on-fraction 1/2 and Upsilon switches; always-on instance (f=1, no switch).
F_restart(T, Upsilon) = min_H max_adversary normalised regret.
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json, math
import numpy as np
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))

def n_blocks(H, n):
    B = int(1 + 8 * math.log(H))
    B = B if B % 2 == 1 else B - 1
    B = max(1, min(B, n if n % 2 == 1 else n - 1))
    s = max(1, n // B)
    return B, s

def p_pick(p, n, H):
    B, s = n_blocks(H, n)
    thr = math.floor(s * p / 2.0)               # block picks arm2-side iff count > s p / 2  (count >= thr+1)
    q = binom.sf(thr, s, p)
    return float(binom.sf((B - 1) // 2, B, q))   # P(Bin(B,q) >= (B+1)/2)  [CORRECTION C1: was (B-1)//2 - 1, off by one]

def F_of(T, U, H, e, zeta, ps):
    n = int(math.ceil(H ** zeta))
    n = min(n, H // 2)
    nb = T / H
    null = nb * n                                # normalisation 1
    vis = nb * n + U * H                         # visible switches, bounded arms, normalisation 1
    best_on = 0.0
    for p in ps:
        b = 2.0 * p ** (-e / (1 + e))
        pk = p_pick(p, n, H)
        on_block = n + (H - 2 * n) * (1 - pk)
        always_on = nb * on_block / b
        half = (0.5 * nb * on_block + 0.5 * nb * n + U * H) / b
        best_on = max(best_on, always_on, half)
    return max(null, vis, best_on)

def best_H(T, U, e, zeta, ps):
    Hs = np.unique(np.round(np.geomspace(8, T / 2, 60)).astype(int))
    vals = [F_of(T, U, int(H), e, zeta, ps) for H in Hs]
    i = int(np.argmin(vals))
    return int(Hs[i]), float(vals[i])

def lb_a(T, e):
    c = 8 ** (-e / (1 + 2 * e)) * 32 ** (-(1 + e) / (1 + 2 * e))
    return min(T / 64, c * T ** ((1 + e) / (1 + 2 * e)))

def lb_b(T, U, e):
    return (3 / 16) * (U + 1) ** (e / (1 + e)) * T ** (1 / (1 + e))

def main():
    out = []
    for e, known in ((1.0, True), (0.5, True), (0.5, False)):
        zeta = (1 + e) / (1 + 2 * e) if known else 2 / 3
        a = (1 + e) / (1 + 2 * e) if known else (3 + e) / (3 * (1 + e))
        ps = np.unique(np.concatenate([np.geomspace(1e-9, 0.4, 160)]))
        for U in (1, 10, 100):
            rows = []
            for T in (10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8, 10 ** 9):
                H, F = best_H(T, U, e, zeta, ps)
                lb = max(lb_a(T, e), lb_b(T, U, e))
                rows.append(dict(T=T, H=H, F=F, lower_bound=lb, ratio=F / lb))
            Ts = np.array([r["T"] for r in rows], float); Fs = np.array([r["F"] for r in rows])
            slope = float(np.polyfit(np.log(Ts), np.log(Fs), 1)[0])
            pred = 1 / (2 - a)
            out.append(dict(eps=e, eps_known=known, Upsilon=U, zeta=zeta, T_exponent_fit=slope, T_exponent_thm2=pred, rows=rows))
            print(f"eps={e} known={known} U={U}: fitted T-exponent {slope:.3f}  Thm2 exponent {pred:.3f}  min ratio F/LB = {min(r['ratio'] for r in rows):.2f}")
    # Upsilon exponent at fixed T
    for e, known in ((1.0, True), (0.5, True)):
        zeta = (1 + e) / (1 + 2 * e)
        a = (1 + e) / (1 + 2 * e)
        ps = np.unique(np.concatenate([np.geomspace(1e-9, 0.4, 160)]))
        T = 10 ** 9
        Us = np.array([1, 3, 10, 30, 100, 300, 1000])
        Fs = np.array([best_H(T, int(U), e, zeta, ps)[1] for U in Us])
        sl = float(np.polyfit(np.log(Us), np.log(Fs), 1)[0])
        print(f"eps={e} known: fitted Upsilon-exponent at T=1e9: {sl:.3f}  Thm2 exponent {(1-1/(2-a)):.3f}")
        out.append(dict(eps=e, Upsilon_grid=Us.tolist(), F=Fs.tolist(), Upsilon_exponent_fit=sl, Upsilon_exponent_thm2=1 - 1 / (2 - a)))
    json.dump(out, open(os.path.join(HERE, "results", "p27_exp2_restart_etc_hard_family.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
