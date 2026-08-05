"""
Attempt 6 -- Delta-refinement of the two readings that g1pp_Smax_blowup.py produced and
that the note must not report without resolving:

 (a) S5's adversarial MARKOV hill-climb reached max S = 2.2411 at n = 700 (Delta = 0.029)
     on a clipped 6-term Fourier profile.  Proposition 3.2 proves S <= 2 only on the
     beta == 0 slice; this configuration has L1 = 0.5, so it is OUTSIDE the proof and, if
     it survives refinement, it REFUTES the general-beta Markov conjecture of SS3.4.
     Note the profile is CLIPPED, hence only Lipschitz, not smooth -- refinement is
     exactly the right test.

 (b) S4's blow-up probe FAILED at T = 40, 80, 160 with "rho collapse", i.e. the discrete
     rho went <= 0 -- which Theorem 2.3 forbids in the continuum.  Is that a genuine
     failure of the field, or the same node-quadratic breakdown as attempt 5 SS8.2?
     Refining at fixed T decides.

Run:  python g1pp_S5_refine.py
"""
import numpy as np
import math
from g1pp_smooth_S import solve_full, cst


def clipped_fourier(Th, kk, c):
    def f(k, B):
        g = np.ones_like(B) * c[0]
        for m in range(1, len(c)):
            g = g + c[m] * np.cos(m * kk * B)
        return Th * np.clip(g, 0.0, 1.0)
    return f


def smooth_fourier(Th, kk, c):
    """same shape, no clip: pass through a smooth squashing so abar stays in [0, Th]
    and abar is C^infinity -- isolates the clip kink as a possible cause."""
    def f(k, B):
        g = np.ones_like(B) * c[0]
        for m in range(1, len(c)):
            g = g + c[m] * np.cos(m * kk * B)
        return Th * 0.5 * (1.0 + np.tanh(3.0 * (g - 0.5)))
    return f


if __name__ == "__main__":
    print("=" * 96)
    print("A6-R1  Delta-refinement of S5's adversarial MARKOV optimum (max S = 2.2411 at n=700)")
    print("=" * 96)
    Th, L1, T, y = 4.0, 0.5, 20.0, 1.5
    kk = math.sqrt(2.0 * y / T)
    c = np.array([1.058, 1.188, -1.422, 0.411, 0.097, -0.583])
    for label, fn in (("clipped", clipped_fourier), ("smooth ", smooth_fourier)):
        for n in [700, 1400, 2800]:
            r, info = solve_full(fn(Th, kk, c), cst(L1), cst(0.0), T, n)
            if r is None:
                print("  %s n=%6d : FAILED (%s)" % (label, n, info['err'])); continue
            print("  %s n=%6d Delta=%.5f : max S = %.6f   min rho = %.10f   max U = %.3e"
                  % (label, n, T / n, r['Smax'], r['rmin'], r['Umax']))
        print()

    print("=" * 96)
    print("A6-R2  S4's failures: refine at fixed T to separate field blow-up from scheme breakdown")
    print("=" * 96)
    from g1pp_Smax_blowup import peaks
    Th2, L12, p, y2 = 2.0, 1.0, 4, 2.0
    for T2 in [20.0, 30.0, 40.0]:
        kk2 = math.sqrt(2.0 * y2 / T2)
        for n in [670, 1340, 2680]:
            r, info = solve_full(peaks(Th2, kk2, p), cst(L12), cst(0.3), T2, n)
            if r is None:
                print("  T=%4.0f n=%6d Delta=%.5f : FAILED (%s)" % (T2, n, T2 / n, info['err'])); continue
            print("  T=%4.0f n=%6d Delta=%.5f : min U = %12.3f  max rho = %12.3f  max S = %.4f  min rho = %.9f"
                  % (T2, n, T2 / n, r['Umin'], r['rmax'], r['Smax'], r['rmin']))
        print()
