"""Problem 27 / adversarial round 1 -- FRESH notation, FRESH code, FRESH RNG.  Goal: refute Theorem 1 (a),(b) and Theorem 2's lemmas.

Notation here is deliberately different from the note/experiment 1:  gap g>0 ("g" not D), rare-event probability q ("q" not p),
horizon N ("N" not T), tail order a ("a" not eps), regret ratio = Regret / (moment scale).

A1. Theorem 1(a) proof chain, executed literally.  For a grid of candidate rates Phi (the guarantee), form q(Phi) exactly as in the
    proof, solve by LINEAR PROGRAMMING (scipy linprog, no candidate filtering, all exploration lengths 0..N) the problem
        V(q) = min over randomised exploration lengths of  max( E R0/g , E R1/(g * 2 q^{-a/(1+a)}) ),
    and check (i) the proof's claim V(q(Phi)) > Phi whenever Phi < min(N/64, c_a N^{(1+a)/(1+2a)});  (ii) sup over q of V(q) versus the
    closed-form bound.
A2. Exact Bayes risk of the on/off epoch by BRUTE-FORCE ENUMERATION of all action strings (all interleavings) for L <= 8
    (independent of the DP in experiment 1).
A3. Cross-epoch-adaptive learner: on m epochs (fresh RNG) a learner that uses earlier reveals to raise its exploration; average
    regret over uniformly random on/off patterns must be >= m * 3 g L / 8 (Theorem 1(b) decomposition).
A4. Lemma checks for Theorem 2:  (a) v <= 2^{1+a} u for random discrete laws; (b) BCL13 Lemma 2 coverage:
    P( |MoM - mu| > (12 v)^{1/(1+a)} (16 ln(e^{1/8}/delta)/n)^{a/(1+a)} ) <= 2 delta  on centred Pareto data, several (n, delta, a).
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json, math, itertools
import numpy as np
from scipy.optimize import linprog

HERE = os.path.dirname(os.path.abspath(__file__))
gen = np.random.Generator(np.random.PCG64DXSM(777001))


def q_of_phi(N, a, phi):
    return max((32.0 * phi / N) ** ((1 + a) / a), 1.0 / N)


def V_lp(N, a, q):
    """LP over distributions lam on n in {0..N}: minimise z s.t. sum lam_n n <= z ; sum lam_n (N-n)(1-q)^n /(2 q^{-a/(1+a)}) <= z."""
    n = np.arange(N + 1, dtype=float)
    r0 = n
    r1 = (N - n) * (1 - q) ** n / (2.0 * q ** (-a / (1 + a)))
    c = np.zeros(N + 2)
    c[-1] = 1.0
    A_ub = np.zeros((2, N + 2))
    A_ub[0, :N + 1] = r0
    A_ub[1, :N + 1] = r1
    A_ub[:, -1] = -1.0
    A_eq = np.zeros((1, N + 2))
    A_eq[0, :N + 1] = 1.0
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(2), A_eq=A_eq, b_eq=[1.0], bounds=[(0, None)] * (N + 2), method="highs")
    return float(res.x[-1])


def c_a(a):
    return 8 ** (-a / (1 + 2 * a)) * 32 ** (-(1 + a) / (1 + 2 * a))


def A1():
    rows = []
    viol = 0
    for a in (1.0, 0.5, 0.2):
        for N in (100, 400, 1500):
            bound = min(N / 64.0, c_a(a) * N ** ((1 + a) / (1 + 2 * a)))
            for frac in (0.25, 0.5, 0.9, 0.999):
                phi = frac * bound
                q = q_of_phi(N, a, phi)
                if q > 0.5:
                    continue
                v = V_lp(N, a, q)
                ok = v > phi
                viol += (not ok)
                rows.append(dict(a=a, N=N, phi=phi, q=q, V=v, proof_claim_V_gt_phi=bool(ok)))
            qs = np.geomspace(1.0 / N, 0.5, 60)
            sup = max(V_lp(N, a, float(q)) for q in qs)
            rows.append(dict(a=a, N=N, sup_q_V=sup, bound=bound, ratio=sup / bound))
            print("A1", a, N, "sup_q V = %.3f  bound = %.3f  ratio %.2f" % (sup, bound, sup / bound), flush=True)
    print("A1 proof-chain violations:", viol)
    return rows, viol


def A2_bruteforce(L):
    """Enumerate every action string s in {1,2}^L (arm 1 / arm 2) as the PRE-REVEAL schedule; after a reveal play arm 2 forever.
    g=1, q=1/L, prior 1/2 on/off.  Regret = 0.5*[#arm2 pulls] (off epoch) + 0.5*[on-regret]; on-regret = arm-1 pulls made before
    the first reveal; a reveal happens at each arm-2 pull with prob q."""
    q = 1.0 / L
    best = 1e9
    for s in itertools.product((1, 2), repeat=L):
        off = sum(1 for x in s if x == 2)
        on = 0.0
        surv = 1.0
        for x in s:
            if x == 1:
                on += surv
            else:
                surv *= (1 - q)
        best = min(best, 0.5 * off + 0.5 * on)
    return best


def A3(m=6, L=40, reps=4000):
    q = 1.0 / L
    g = 1.0
    tot = 0.0
    for _ in range(reps):
        S = gen.random(m) < 0.5
        seen = 0
        reg = 0.0
        for j in range(m):
            n = int(round(L * (0.35 + 0.1 * min(seen, 3))))
            revealed = False
            for t in range(L):
                pull2 = True if revealed else (t < n)
                if pull2:
                    if S[j] and gen.random() < q:
                        revealed = True
                    reg += 0.0 if S[j] else g
                else:
                    reg += g if S[j] else 0.0
            seen += int(revealed)
        tot += reg
    return tot / reps, m * 3 * g * L / 8


def mom_np(x, k):
    n = len(x)
    s = n // k
    return np.median(x[: k * s].reshape(k, s).mean(1))


def A4():
    out = {"moment_inequality_violations": 0, "coverage": []}
    for _ in range(20000):
        a = float(gen.uniform(0.05, 1.0))
        K = int(gen.integers(2, 6))
        vals = gen.normal(size=K) * np.exp(gen.normal(size=K) * 2.0)
        pr = gen.dirichlet(np.ones(K))
        mu = float((pr * vals).sum())
        u = float((pr * np.abs(vals) ** (1 + a)).sum())
        v = float((pr * np.abs(vals - mu) ** (1 + a)).sum())
        if v > 2 ** (1 + a) * u * (1 + 1e-12):
            out["moment_inequality_violations"] += 1
    for a, alpha in ((1.0, 2.2), (0.5, 1.7), (0.25, 1.4)):
        acc = 0.0
        nn = 0
        mu_p = alpha / (alpha - 1)
        for _ in range(20):
            x = gen.random(1_000_000) ** (-1.0 / alpha)
            acc += float(np.sum(np.abs(x - mu_p) ** (1 + a)))
            nn += len(x)
        vhat = acc / nn * 1.10          # inflate 10% to be conservative about MC error
        for n in (200, 2000):
            for delta in (0.1, 0.01):
                k = int(min(8 * math.log(math.exp(1 / 8) / delta), n / 2))
                k = k if k % 2 == 1 else k - 1
                thr = (12 * vhat) ** (1 / (1 + a)) * (16 * math.log(math.exp(1 / 8) / delta) / n) ** (a / (1 + a))
                reps = 4000
                bad = 0
                for _ in range(reps):
                    x = gen.random(n) ** (-1.0 / alpha) - mu_p
                    bad += abs(mom_np(x, k)) > thr
                out["coverage"].append(dict(a=a, alpha=alpha, n=n, delta=delta, k=k, viol_rate=bad / reps, allowed_2delta=2 * delta))
                print("A4 cov", out["coverage"][-1], flush=True)
    return out


def main():
    res = {}
    res["A1_rows"], res["A1_violations"] = A1()
    res["A2"] = []
    for L in range(1, 9):
        bf = A2_bruteforce(L)
        q = 1.0 / L
        nn = np.arange(0, L + 1)
        cf = 0.5 * float(np.min(nn + (L - nn) * (1 - q) ** nn))
        res["A2"].append(dict(L=L, brute=bf, closed=cf, thm_3L_over_8=3 * L / 8,
                              ok=bool(bf >= 3 * L / 8 - 1e-12 and abs(bf - cf) < 1e-9)))
        print("A2", res["A2"][-1])
    avg, bound = A3()
    res["A3"] = dict(avg_regret=avg, thm_bound=bound, ok=bool(avg >= bound))
    print("A3", res["A3"])
    res["A4"] = A4()
    json.dump(res, open(os.path.join(HERE, "results", "p27_adv1_fresh_rederivation.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
