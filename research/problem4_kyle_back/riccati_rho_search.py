"""
Attempt 5, Gap G1' -- the decisive adversarial search for the FULL two-sector system:
can any adapted (alphabar >= 0, beta, thetabar) in the structural ranges drive
rho = 1 - beta*U/2 below 1 (equivalently U above 0), at a resolved time step?

Also records max S = s/e, since Theorem 4 gives rho >= 1 whenever the Q-mass of
alphabar*(2 - S) is nonnegative; S > 2 pointwise is necessary but not sufficient for
a violation.

Run: python riccati_rho_search.py
"""
import numpy as np
import math, sys
from riccati_rho_markov import full


def search(Th, L1, T, n, moves, seed, mode):
    rng = np.random.default_rng(seed)
    a_t = [rng.uniform(0, Th, k + 1) for k in range(n + 1)]
    b_t = [rng.uniform(0, L1, k + 1) for k in range(n + 1)]
    t_t = [rng.uniform(-Th, Th, k + 1) for k in range(n + 1)]
    A = lambda k: a_t[k]; B = lambda k: b_t[k]; TH = lambda k: t_t[k]

    def ev():
        o, err = full(A, B, TH, T, n, iters=60, tol=1e-11)
        if err:
            return None
        return o                       # (rmin, rmax, Smin, Smax, Wabs)

    o = ev()
    if o is None:
        return None
    best = o[0] if mode == 'rho' else o[3]
    bo = o
    step = 0.8
    acc = 0
    for it in range(moves):
        k = int(rng.integers(0, n)); j = int(rng.integers(0, k + 1))
        which = int(rng.integers(0, 3))
        tab, lo, hi = [(a_t, 0.0, Th), (b_t, 0.0, L1), (t_t, -Th, Th)][which]
        old = tab[k][j]
        tab[k][j] = float(np.clip(old + rng.normal(0, step) * (hi - lo), lo, hi))
        o = ev()
        if o is None:
            tab[k][j] = old
            continue
        cand = o[0] if mode == 'rho' else o[3]
        better = (cand < best - 1e-14) if mode == 'rho' else (cand > best + 1e-14)
        if better:
            best = cand; bo = o; acc += 1
        else:
            tab[k][j] = old
        if it % max(1, moves // 5) == max(1, moves // 5) - 1:
            step *= 0.55
    return best, bo, acc


if __name__ == "__main__":
    print("=" * 92)
    print("S1  FULL system adversarial search.  mode='rho': minimise min rho ; mode='S': maximise max S")
    print("    (H2) beta in [0,L1], (H3) alphabar in [0,Th] -- the no-bluffing sign is IN FORCE")
    print("=" * 92)
    cfgs = [(1, 1, 6, 60, 900, 1), (1, 1, 20, 80, 700, 2), (2, 2, 20, 100, 500, 3),
            (1, 1, 40, 100, 400, 4), (2, 2, 40, 120, 300, 5)]
    for mode in ('rho', 'S'):
        for (Th, L1, T, n, mv, sd) in cfgs:
            r = search(Th, L1, T, n, mv, sd, mode)
            if r is None:
                print("  mode=%s Th=%d L1=%d T=%2d n=%3d : initialisation failed" % (mode, Th, L1, T, n))
                continue
            best, bo, acc = r
            print("  mode=%-3s Th=%d L1=%d T=%2d n=%3d (Delta=%.4f, %d moves, %d accepted) : "
                  "best = %12.8f   [min rho = %.9f, max rho = %8.3f, S in (%.3f, %.3f)]"
                  % (mode, Th, L1, T, n, T / n, mv, acc, best, bo[0], bo[1], bo[2], bo[3]))
    print()
    print("  Delta-refinement of the S>2 reading at Th=L1=2, T=20:")
    for n in (40, 60, 100, 160, 240):
        r = search(2, 2, 20, n, 300, 3, 'S')
        if r is None:
            print("    n=%3d : failed" % n); continue
        best, bo, acc = r
        print("    n=%3d (Delta=%.4f) : max S = %8.4f   min rho = %.9f" % (n, 20.0 / n, best, bo[0]))
