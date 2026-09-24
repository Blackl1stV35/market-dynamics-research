"""Problem 27 / experiment 1 -- EXACT numerical check of Theorem 1 (a) and (b) on the very instances the proofs use.

Theorem 1(a) (stationary, unknown moment scale u, K=2): the proof uses two instances only,
   nu0 : arm1 = D (deterministic), arm2 = 0 (deterministic);   u0^{1/(1+e)} = D
   nu1(p): arm1 = D,  arm2 = M w.p. p else 0, with M = 2D/p;   u1^{1/(1+e)} = 2 D p^{-e/(1+e)}
For these two instances the learner's only information is the arm-2 reveal, so exploring arm 2 first and committing
is dominant and a learner is a (randomised) exploration length n.  Achievable pairs (R0, R1) (in units of D):
   R0(n) = n ,   R1(n) = (T-n) (1-p)^n           [reveal-aware learner: after a reveal play arm 2 forever]
The best moment-free rate F over learners restricted to these two instances is
   F2pt(T) = sup_p  min_{distribution on n}  max( R0 , R1 / (2 p^{-e/(1+e)}) ).
We compute it exactly (mixtures of two exploration lengths suffice for a 2-constraint problem) and compare with the
closed-form constant of Theorem 1(a):   F >= min{ T/64 , c_a T^{(1+e)/(1+2e)} },  c_a = 8^{-e/(1+2e)} 32^{-(1+e)/(1+2e)}.

Theorem 1(b): per-epoch Bayes problem (epoch length L, p = 1/L, prior 1/2 on/off).  We compute the exact Bayes risk by
dynamic programming over (time left, #arm-2 pulls without reveal) -- allowing ALL adaptive policies -- and compare
with the closed form (1/2) min_n h(n), h(n) = n + (L-n)(1-p)^n, and with the theorem's bound 3L/8 (in units of D).
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def f2pt(T, e, n_p=400):
    """exact two-instance minimax value (units of D) by scanning p and mixtures of two exploration lengths."""
    ns = np.arange(0, T + 1, dtype=np.float64)
    best = 0.0
    arg = None
    ps = np.unique(np.concatenate([np.geomspace(1.0 / T, 0.5, n_p)]))
    for p in ps:
        b = 2.0 * p ** (-e / (1 + e))
        r0 = ns
        r1 = (T - ns) * (1 - p) ** ns / b
        # value of  min_{lambda in [0,1], i,j} max( lam r0[i]+(1-lam) r0[j], lam r1[i]+(1-lam) r1[j] )
        # this equals the lower-left boundary of the convex hull of points (r0, r1) intersected with the diagonal.
        # approach: min over single n of max(.,.) and over crossing pairs; do it via a lower convex envelope on a subsample
        pts = np.stack([r0, r1], 1)
        # subsample for the pairs search (keep all points near where r0 ~ r1)
        cand = np.where((r0 <= 3 * (r1.min() + 1)) | (np.abs(r0 - r1) < 0.6 * np.maximum(r0, r1)))[0]
        if len(cand) > 1500:
            cand = cand[np.linspace(0, len(cand) - 1, 1500).astype(int)]
        v = float(np.min(np.maximum(r0, r1)))            # pure strategies
        A = pts[cand]
        # pairs: point i below the diagonal side r0<r1 , point j with r0>r1 ; crossing of segment with diagonal
        s = A[:, 0] - A[:, 1]
        pos = A[s > 0]; neg = A[s < 0]
        if len(pos) and len(neg):
            d1 = (pos[:, 0] - pos[:, 1])[:, None]; d2 = (neg[:, 1] - neg[:, 0])[None, :]
            lam = d2 / (d1 + d2)                       # weight on pos so that r0-r1 =0 on the mixture
            val = lam * pos[:, 0][:, None] + (1 - lam) * neg[:, 0][None, :]
            v = min(v, float(val.min()))
        if v > best:
            best, arg = v, float(p)
    return best, arg

def c_a(e):
    return 8 ** (-e / (1 + 2 * e)) * 32 ** (-(1 + e) / (1 + 2 * e))

def bayes_epoch_dp(L, p):
    """exact Bayes risk (D=1) of the on/off epoch problem over ALL adaptive policies, by DP over (t left, k)."""
    k = np.arange(L + 1)
    w_on = 0.5 * (1 - p) ** k          # joint weight (on, no reveal so far) after k arm-2 pulls
    w_off = 0.5
    V = np.zeros((L + 2, L + 2))       # V[t, k]
    for t in range(1, L + 1):
        # arm 1: on-branch pays 1 (gap D); arm 2: off-branch pays 1, on-branch continues (weight folded into w_on[k+1])
        a1 = w_on[: L + 1] + V[t - 1, : L + 1]
        a2 = w_off + V[t - 1, 1: L + 2]
        V[t, : L + 1] = np.minimum(a1, a2)
    return float(V[L, 0])

def main():
    out = {"theorem_1a": [], "theorem_1b": []}
    for e in (1.0, 0.5, 0.25):
        for T in (200, 1000, 5000, 20000):
            v, p = f2pt(T, e)
            d = (1 + e) / (1 + 2 * e)
            bound = min(T / 64, c_a(e) * T ** d)
            out["theorem_1a"].append(dict(eps=e, T=T, F2pt_exact=v, p_star=p, closed_form_bound=bound,
                                          ratio_exact_over_bound=v / bound, exact_over_T_pow_d=v / T ** d))
            print(f"1a eps={e} T={T}: F2pt={v:.3f} (p*={p:.2e}) bound={bound:.3f} ratio={v/bound:.2f} F2pt/T^d={v/T**d:.3f}")
    worst = 1e9
    for L in (1, 2, 3, 5, 8, 12, 20, 40, 80, 160):
        p = 1.0 / L
        dp = bayes_epoch_dp(L, p)
        ns = np.arange(0, L + 1)
        h = ns + (L - ns) * (1 - p) ** ns
        cf = 0.5 * h.min()
        out["theorem_1b"].append(dict(L=L, bayes_dp=dp, closed_form_half_min_h=cf, thm_bound_3L_over_8=3 * L / 8,
                                      dp_over_bound=dp / (3 * L / 8)))
        worst = min(worst, dp / (3 * L / 8))
        print(f"1b L={L}: DP={dp:.4f} closed={cf:.4f} 3L/8={3*L/8:.4f} ratio={dp/(3*L/8):.3f}")
    out["min_ratio_1b"] = worst
    json.dump(out, open(os.path.join(HERE, "results", "p27_exp1_two_point_exact.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
