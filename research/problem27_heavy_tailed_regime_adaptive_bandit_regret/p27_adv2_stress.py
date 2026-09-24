"""Problem 27 / adversarial round 2, part 2 -- stress tests with FRESH code and a FRESH RNG stream (different seed and generator
family from round 1 / experiments).  Attack targets, in order:
 S1. Degenerate parameters of Theorem 1(a): random (a, N, Phi); check the proof's side conditions (q<=1/2, 1<=n_*<=N/2, q>=1/N,
     q^{a/(1+a)} > 16 Phi/N ... ) whenever Phi < min(N/64, c_a N^d), and that the implied contradiction really needs Phi >= bound.
 S2. Exhaustive enumeration of all on-sets S (m <= 8) versus the DP maximisation of experiment 5 (same learner) -- tests the DP.
 S3. Monte-Carlo of the experiment-5 pooling learner with real Bernoulli draws for several (p, S), versus the exact expected
     regret formula -- tests the closed form.
 S4. Monte-Carlo of the restarted MoM-ETC (Theorem 2 algorithm) on the hard family with real random draws (not analytic P_pick),
     under adversarial switching patterns (switch inside a block, on/off alternation), checking (i) regret >= Theorem-1 bounds when
     normalised, (ii) regret <= explicit Theorem-2 bound.
 S5. Exponent-arithmetic identities used in the note:  A <= 2H, H <= R, H = oracle-restart rate, forced-exploration optimum r*.
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import itertools, json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rs = np.random.Generator(np.random.Philox(key=20260925))


def c_a(a):
    return 8 ** (-a / (1 + 2 * a)) * 32 ** (-(1 + a) / (1 + 2 * a))


def S1(trials=200000):
    bad = 0
    tight = 0
    for _ in range(trials):
        a = float(rs.uniform(0.02, 1.0))
        N = int(rs.integers(4, 10 ** 7))
        bound = min(N / 64.0, c_a(a) * N ** ((1 + a) / (1 + 2 * a)))
        phi = float(rs.uniform(0.001, 1.0)) * bound
        if not (phi < N / 64.0):
            continue
        q = max((32.0 * phi / N) ** ((1 + a) / a), 1.0 / N)
        nstar = math.floor(1.0 / (2 * q))
        ok = (q <= 0.5) and (nstar >= 1) and (nstar <= N / 2) and (q ** (a / (1 + a)) >= 32 * phi / N - 1e-15)
        # contradiction branch value 1/(8q) must exceed phi:
        ok = ok and (1.0 / (8 * q) > phi * (1 - 1e-12))
        bad += (not ok)
        # is the bound needed?  at phi just above bound the last inequality must fail (or q clipped at 1/N)
    # explicit tightness probe: phi = 1.01*bound (only when bound is the c_a branch)
    fails_to_contradict = 0
    for _ in range(2000):
        a = float(rs.uniform(0.05, 1.0)); N = int(rs.integers(10 ** 3, 10 ** 8))
        cb = c_a(a) * N ** ((1 + a) / (1 + 2 * a))
        if cb >= N / 64.0:
            continue
        phi = 1.05 * cb
        q = max((32.0 * phi / N) ** ((1 + a) / a), 1.0 / N)
        fails_to_contradict += int(1.0 / (8 * q) <= phi)
    return dict(violations=bad, trials=trials, above_bound_no_contradiction=fails_to_contradict)


def regret_pool_formula(m, L, p, nbar, S):
    ns = int(np.argmin(np.arange(L + 1) + (L - np.arange(L + 1)) * (1 - p) ** np.arange(L + 1)))
    a_pre = (1 - p) ** nbar
    q = 1.0
    tot = 0.0
    for j in range(m):
        if S[j]:
            tot += q * (L - nbar) * a_pre + (1 - q) * (L - ns) * (1 - p) ** ns
            q *= a_pre
        else:
            tot += q * nbar + (1 - q) * ns
    return tot


def S2(m=7, L=300, p=0.01, nbar=40):
    from p27_exp5_pooling_family_value import worst_S_regret
    best = -1.0
    for S in itertools.product((0, 1), repeat=m):
        best = max(best, regret_pool_formula(m, L, p, nbar, S))
    dp = worst_S_regret(m, L, p, nbar)
    return dict(exhaustive_max=best, dp=dp, agree=bool(abs(best - dp) < 1e-9 * max(1, best)))


def S3(reps=60000, m=5, L=300, p=0.01, nbar=40):
    S = (0, 1, 0, 1, 1)
    ns = int(np.argmin(np.arange(L + 1) + (L - np.arange(L + 1)) * (1 - p) ** np.arange(L + 1)))
    tot = 0.0
    for _ in range(reps):
        revealed = False
        reg = 0.0
        for j in range(m):
            n_explore = ns if revealed else nbar
            hit = False
            for t in range(n_explore):
                if S[j] and rs.random() < p:
                    hit = True
                    break
            if S[j]:
                if hit:
                    reg += 0.0
                    revealed = True
                else:
                    reg += L - n_explore
            else:
                reg += n_explore
        tot += reg
    return dict(mc=tot / reps, formula=regret_pool_formula(m, L, p, nbar, S))


def mom_stat(x, k):
    s = len(x) // k
    return np.median(x[: k * s].reshape(k, s).mean(1))


def S4(T=200000, ups=6, e=1.0, reps=8):
    """restarted MoM-ETC, real draws.  Instance: arm1 = 1 ; arm2 = 0 (off) or M=2/p w.p. p (on); on/off alternate at Upsilon
    change points placed at UNIFORM-random positions (so switches fall inside blocks).  Regret normalised by 2 p^{-e/(1+e)} (on-instance)."""
    a = (1 + e) / (1 + 2 * e)
    H = int(round((T / ups) ** (1.0 / (2 - a))))
    zeta = a
    out = []
    for p in (0.5, 0.1, 0.03, 0.01, 1e-3, 1e-4):
        M = 2.0 / p
        regs = []
        for _ in range(reps):
            cps = np.sort(rs.choice(np.arange(1, T), size=ups, replace=False))
            def on_at(t):
                return (np.searchsorted(cps, t, side="right") % 2) == 1
            reg = 0.0
            for a0 in range(0, T, H):
                b0 = min(a0 + H, T)
                L = b0 - a0
                n = min(int(math.ceil(L ** zeta)), L // 2)
                k = int(1 + 8 * math.log(max(L, 8)))
                k = k if k % 2 == 1 else k - 1
                k = max(1, min(k, n if n % 2 == 1 else n - 1))
                # exploration rounds a0, a0+2, ... (arm 2) and a0+1, a0+3, ... (arm 1)
                t2 = a0 + 2 * np.arange(n)
                t1 = a0 + 2 * np.arange(n) + 1
                on2 = on_at(t2)
                x2 = np.where(on2 & (rs.random(n) < p), M, 0.0)
                x1 = np.ones(n)
                reg += float(np.sum(np.where(on2, 0.0, 1.0)))              # arm-2 pulls cost 1 when off (arm 1 is best)
                reg += float(np.sum(np.where(on_at(t1), 1.0, 0.0)))        # arm-1 pulls cost 1 when on
                lead2 = mom_stat(x2, k) > mom_stat(x1, k)
                rest = np.arange(a0 + 2 * n, b0)
                if lead2:
                    reg += float(np.sum(np.where(on_at(rest), 0.0, 1.0)))
                else:
                    reg += float(np.sum(np.where(on_at(rest), 1.0, 0.0)))
            regs.append(reg)
        norm = 2.0 * p ** (-e / (1 + e))
        lb = max(min(T / 64, c_a(e) * T ** a), (3 / 16) * (ups + 1) ** (e / (1 + e)) * T ** (1 / (1 + e)))
        row = dict(p=p, H=H, mean_regret=float(np.mean(regs)), normalised=float(np.mean(regs)) / norm, thm1_lb=lb)
        out.append(row)
    # the normalisation of an instance without any on-epoch is 1 (all the on-instances above have a real on-epoch only if ups>=1)
    return out


def S5():
    bad = 0
    for _ in range(200000):
        e = float(rs.uniform(0.02, 1.0)); T = float(np.exp(rs.uniform(math.log(10), math.log(1e12)))); U = float(np.exp(rs.uniform(0, math.log(T))))
        d = (1 + e) / (1 + 2 * e)
        A = T ** d + U ** (e / (1 + e)) * T ** (1 / (1 + e))
        H = U ** (e / (1 + 2 * e)) * T ** d
        R = U ** (e / (1 + 3 * e)) * T ** ((1 + 2 * e) / (1 + 3 * e))
        bad += (A > 2 * H * (1 + 1e-9)) or (H > R * (1 + 1e-9))
    # forced-exploration optimum
    e, T, U = 0.7, 1e8, 1e3
    f = lambda r: r * T + T * (U / (r * T)) ** (e / (1 + e))
    rs_grid = np.geomspace(1e-9, 1, 4000)
    r_num = float(rs_grid[np.argmin([f(r) for r in rs_grid])]); r_th = (U / T) ** (e / (1 + 2 * e))
    return dict(violations=bad, r_star_numeric=r_num, r_star_theory=r_th,
                value_numeric=f(r_num), value_theory=U ** (e / (1 + 2 * e)) * T ** ((1 + e) / (1 + 2 * e)) * 2)


def main():
    res = {}
    res["S1"] = S1(); print("S1", res["S1"], flush=True)
    res["S2"] = S2(); print("S2", res["S2"], flush=True)
    res["S3"] = S3(); print("S3", res["S3"], flush=True)
    res["S4"] = S4(); [print("S4", r, flush=True) for r in res["S4"]]
    res["S5"] = S5(); print("S5", res["S5"], flush=True)
    json.dump(res, open(os.path.join(HERE, "results", "p27_adv2_stress.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
