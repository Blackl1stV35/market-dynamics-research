"""
Attempt 6, Gap G1'' -- (a) how large can the second-sector gain S = s/e actually get?
                       (b) does the decoupling field blow up at large horizon?

(a) matters because attempt 5 Cor 5.2 reduced full-system rigidity to an excess-mass
bound on (S-2)^+.  Attempt 6 Thm 2.3 proves rho >= 1 outright, so S <= 2 is no longer
needed; exhibiting S > 2 at RESOLVED step size, with rho = 1 throughout, shows that the
excess-mass route was strictly LOSSY -- Cor 5.2(ii) is a sufficient criterion whose
hypothesis genuinely fails on admissible families.

(b) matters because after Thm 2.3 the ONLY residue is existence of a bounded decoupling
field; the numerical signature of failure would be |U|, |W|, |S|, |D| blowing up at a
finite horizon.

Run:  python g1pp_Smax_blowup.py [experiment]
"""
import numpy as np
import math, sys
from g1pp_smooth_S import solve_full, cst, cosmode, gauss_bump, flat_top


def peaks(Th, kk, p):
    """abar = Th * ((1+cos kx)/2)^p : narrower, sharper maxima as p grows,
    still in [0, Th] and smooth."""
    return lambda k, B: Th * (0.5 * (1.0 + np.cos(kk * B))) ** p


def chirp(Th, kk0, T, n):
    """wavenumber tuned to the REMAINING horizon: k(t)^2 (T-t)/2 = y0."""
    dt = T / n
    return lambda k, B: Th * 0.5 * (1.0 + np.cos(kk0 * math.sqrt(1.0 / max(T - k * dt, 1e-9)) * B))


def E1():
    print("=" * 96)
    print("A6-S1  how large can S get?  scan over shape / sharpness p, at the resonant wavenumber")
    print("=" * 96)
    L1 = 0.5
    for (Th, T, n) in [(2.0, 10.0, 1600), (3.0, 10.0, 1600), (3.0, 20.0, 2000)]:
        print("  Th=%.1f L1=%.1f T=%.1f n=%d" % (Th, L1, T, n))
        for p in [1, 2, 4, 8]:
            best = (-np.inf, None, None)
            for y in [0.8, 1.2, 1.8, 2.6, 4.0]:
                kk = math.sqrt(2.0 * y / T)
                r, _ = solve_full(peaks(Th, kk, p), cst(L1), cst(0.0), T, n)
                if r is None:
                    continue
                if r['Smax'] > best[0]:
                    best = (r['Smax'], y, r['rmin'])
            print("     p=%d : max S = %8.4f  (y=%s, min rho = %.9f)" % (p, best[0], best[1], best[2]))
    print()


def E2():
    print("=" * 96)
    print("A6-S2  push Theta and T (structural-range caveat as in attempt 2 Thm B / attempt 4 Prop 5.2)")
    print("=" * 96)
    for (Th, L1, T, n, p) in [(3.0, 0.5, 20.0, 2000, 4), (4.0, 0.5, 20.0, 2000, 4),
                              (5.0, 0.5, 20.0, 2000, 4), (5.0, 0.5, 40.0, 3000, 4),
                              (5.0, 1.0, 40.0, 3000, 4), (8.0, 0.5, 20.0, 3000, 4)]:
        best = (-np.inf, None, None, None)
        for y in [1.0, 1.6, 2.4, 3.5, 5.0]:
            kk = math.sqrt(2.0 * y / T)
            r, _ = solve_full(peaks(Th, kk, p), cst(L1), cst(0.0), T, n)
            if r is None:
                continue
            if r['Smax'] > best[0]:
                best = (r['Smax'], y, r['rmin'], r['Umax'])
        print("  Th=%.1f L1=%.1f T=%4.1f n=%d p=%d : max S = %8.4f (y=%s)   min rho = %.9f   max U = %.3e"
              % (Th, L1, T, n, p, best[0], best[1], best[2], best[3]))
    print()


def E3():
    print("=" * 96)
    print("A6-S3  Delta-refinement of the best S > 2 configuration (is it a continuum fact?)")
    print("=" * 96)
    Th, L1, T, p, y = 5.0, 0.5, 20.0, 4, 2.4
    kk = math.sqrt(2.0 * y / T)
    for n in [500, 1000, 2000, 4000, 8000]:
        r, _ = solve_full(peaks(Th, kk, p), cst(L1), cst(0.0), T, n)
        if r is None:
            print("  n=%5d FAILED (%s)" % (n, _['err'])); continue
        print("  n=%5d Delta=%.5f : max S = %.6f  min rho = %.10f  max U = %.3e  min U = %.4f"
              % (n, T / n, r['Smax'], r['rmin'], r['Umax'], r['Umin']))
    print()


def E4():
    print("=" * 96)
    print("A6-S4  blow-up probe: growth of the field data with the horizon (existence residue)")
    print("=" * 96)
    Th, L1, p, y = 2.0, 1.0, 4, 2.0
    print("   Th=%.1f L1=%.1f, resonant cos^%d mode retuned at each T" % (Th, L1, p))
    for T in [2, 5, 10, 20, 40, 80, 160]:
        n = min(3000, max(600, int(150 * math.sqrt(T))))
        kk = math.sqrt(2.0 * y / T)
        r, _ = solve_full(peaks(Th, kk, p), cst(L1), cst(0.3), T, n)
        if r is None:
            print("  T=%4d n=%5d : FAILED (%s)" % (T, n, _['err'])); continue
        print("  T=%4d n=%5d : min U = %10.3f  max|W| = %10.3f  max S = %7.4f  "
              "rho in [%.8f, %9.3f]" % (T, n, r['Umin'], r['Wabs'], r['Smax'], r['rmin'], r['rmax']))
    print()


def E5():
    print("=" * 96)
    print("A6-S5  adversarial hill-climb on a SMOOTH low-dimensional family (Fourier coefficients)")
    print("       objective: max S ; reported alongside min rho (Thm 2.3 says rho >= 1 regardless)")
    print("=" * 96)
    rng = np.random.default_rng(31337)
    Th, L1, T, n, M = 4.0, 0.5, 20.0, 700, 5

    def build(c, kk):
        def f(k, B):
            g = np.ones_like(B) * c[0]
            for m in range(1, M + 1):
                g = g + c[m] * np.cos(m * kk * B)
            g = np.clip(g, 0.0, 1.0)
            return Th * g
        return f

    for kk_y in [1.5, 2.5]:
        kk = math.sqrt(2.0 * kk_y / T)
        c = np.array([0.5] + [0.5 / M] * M)
        best = -np.inf
        brho = None
        for it in range(260):
            cand = c.copy()
            i = rng.integers(0, M + 1)
            cand[i] = np.clip(cand[i] + rng.normal(0, 0.25), -1.5, 1.5)
            r, _ = solve_full(build(cand, kk), cst(L1), cst(0.0), T, n)
            if r is None:
                continue
            if r['Smax'] > best:
                best, brho, c = r['Smax'], r['rmin'], cand
        print("  y=%.1f : best max S = %.4f   (min rho there = %.10f)   coeffs = %s"
              % (kk_y, best, brho, np.round(c, 3)))
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    for tag, fn in (("1", E1), ("2", E2), ("3", E3), ("4", E4), ("5", E5)):
        if w in ("all", tag):
            fn()
