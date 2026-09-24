"""Problem 27 / experiment 3 -- Monte-Carlo validation (real random draws, fresh RNG) of
 (i)  the analytic block-decision probability P_pick used in experiment 2 (hard family, actual median-of-means);
 (ii) restarted MoM-ETC (Theorem 2 algorithm) vs an ORACLE that knows the change points, on piecewise-stationary
      centred-Pareto instances (finite (1+e)-moment only), K=2.
NOT a worst-case test: the Pareto instance is a benign heavy-tailed instance; it shows practical behaviour and
that the restarted algorithm's regret is below the (vacuous) explicit Theorem-2 bound.
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json, math
import numpy as np
from p27_exp2_restart_etc_hard_family import p_pick, n_blocks

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.Generator(np.random.PCG64DXSM(20260925))

def mom(x, B):
    """median of B equal-size block means of the 1-D sample x (leftover samples dropped); B odd."""
    s = len(x) // B
    return np.median(x[: B * s].reshape(B, s).mean(1))

def check_ppick():
    rows = []
    for (n, p, H) in [(500, 0.07, 5000), (500, 0.08, 5000), (500, 0.09, 5000), (500, 0.10, 5000), (200, 0.15, 2000), (200, 0.20, 2000), (200, 0.30, 2000), (60, 0.30, 1000), (60, 0.50, 1000)]:
        B, s = n_blocks(H, n)
        M = 2.0 / p
        reps = 20000
        hits = 0
        for _ in range(reps):
            x2 = M * (rng.random(n) < p)
            hits += mom(x2, B) > 1.0
        rows.append(dict(n=n, p=p, H=H, B=B, s=s, analytic=p_pick(p, n, H), mc=hits / reps,
                         se=math.sqrt(max(1e-12, (hits / reps) * (1 - hits / reps) / reps))))
        print("P_pick", rows[-1])
    return rows

def pareto_centered(alpha, size):
    u = rng.random(size)
    x = u ** (-1.0 / alpha)                      # Pareto(alpha), x_m = 1
    return x - alpha / (alpha - 1.0)             # centred

def run_instance(T, ups, e, alpha, delta, H, zeta, oracle=False):
    """returns pseudo-regret. arms: mean (0, delta) / (delta, 0), best arm flips at every change point."""
    cps = np.sort(rng.choice(np.arange(T // 10, T - T // 10), size=ups, replace=False)) if ups > 0 else np.array([], int)
    bounds = np.concatenate([[0], cps, [T]])
    best_of = lambda t: (np.searchsorted(cps, t, side="right") % 2)      # epoch parity -> best arm index (0 or 1)
    def mean(arm, t):
        return delta if best_of(t) == arm else 0.0
    regret = 0.0
    if oracle:
        blocks = [(int(bounds[i]), int(bounds[i + 1])) for i in range(len(bounds) - 1)]
    else:
        blocks = [(a, min(a + H, T)) for a in range(0, T, H)]
    for (a, b) in blocks:
        L = b - a
        n = min(int(math.ceil(L ** zeta)), L // 2)
        B, s = n_blocks(max(L, 8), max(n, 1))
        # exploration: n pulls of each arm; the reward draws use the CURRENT epoch means (block may straddle a change)
        est = []
        for arm in (0, 1):
            ts = a + np.arange(n) * 2 + arm
            mus = np.where(best_of(ts) == arm, delta, 0.0)
            x = mus + pareto_centered(alpha, n)
            est.append(mom(x, B))
            regret += float(np.sum(delta - mus))
        lead = 0 if est[0] >= est[1] else 1
        ts = np.arange(a + 2 * n, b)
        regret += float(np.sum(np.where(best_of(ts) == lead, 0.0, delta)))
    return regret

def main():
    out = {"p_pick_check": check_ppick(), "pareto": []}
    for e in (1.0, 0.5):
        alpha = 1.0 + e + 0.1                    # finite (1+e)-th moment, infinite moments of order >= alpha
        zeta = (1 + e) / (1 + 2 * e)
        a = zeta
        for ups in (2, 8):
            for T in (20000, 100000, 400000):
                H = int(max(16, round((T / ups) ** (1 / (2 - a)))))
                r_rest = [run_instance(T, ups, e, alpha, 0.5, H, zeta) for _ in range(16)]
                r_orac = [run_instance(T, ups, e, alpha, 0.5, H, zeta, oracle=True) for _ in range(16)]
                row = dict(eps=e, alpha=alpha, Upsilon=ups, T=T, H=H, restart_mean=float(np.mean(r_rest)),
                           restart_se=float(np.std(r_rest) / 4), oracle_mean=float(np.mean(r_orac)),
                           oracle_se=float(np.std(r_orac) / 4), trivial_max=0.5 * T)
                out["pareto"].append(row)
                print(row, flush=True)
    json.dump(out, open(os.path.join(HERE, "results", "p27_exp3_mc_validation.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
