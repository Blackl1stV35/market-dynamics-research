"""
Attempt 6, Gap G1'' -- independent Monte-Carlo test of Corollary 2.3', the
single-measure (cosh / sinh) form of Theorem 2.3:

    U_t = -2 E_t[ int_t^T abar_v Phi^t_v exp(-1/2 int_t^v abar^2) cosh(int_t^v abar dB) dv ]
    W_t = -2 E_t[ int_t^T abar_v Phi^t_v exp(-1/2 int_t^v abar^2) sinh(int_t^v abar dB) dv ]

On the slice beta == 0, thetabar == 0 the decoupled flow is frozen, Phi == 1, and the
right-hand sides are pure Brownian functionals: no BSDE, no tree, no measure change.
So this is a THIRD route to U and W, sharing no code with either the Riccati sweep of
g1pp_smooth_S.py or the two tilted linear sweeps of g1pp_twomeasure.py.

Run:  python g1pp_cosh_mc.py
"""
import numpy as np
import math

from g1pp_smooth_S import solve_full, cst


def mc(abar_fn, T, npaths, nsteps, seed):
    """E[ int_0^T abar_v exp(-1/2 int abar^2) {cosh, sinh}(int abar dB) dv ] at t = 0, x = 0."""
    rng = np.random.default_rng(seed)
    dt = T / nsteps
    sq = math.sqrt(dt)
    B = np.zeros(npaths)
    ia2 = np.zeros(npaths)      # int_0^v abar^2 dr
    iadB = np.zeros(npaths)     # int_0^v abar dB
    accU = np.zeros(npaths)
    accW = np.zeros(npaths)
    for k in range(nsteps):
        a = abar_fn(B)
        w = np.exp(-0.5 * ia2)
        accU += a * w * np.cosh(iadB) * dt
        accW += a * w * np.sinh(iadB) * dt
        dB = rng.standard_normal(npaths) * sq
        ia2 += a ** 2 * dt
        iadB += a * dB
        B = B + dB
    return -2.0 * accU.mean(), -2.0 * accW.mean(), \
           2.0 * accU.std(ddof=1) / math.sqrt(npaths), 2.0 * accW.std(ddof=1) / math.sqrt(npaths)


def profile(Th, kk, shift):
    """abar in [0, Th].  shift != 0 breaks the mirror symmetry x -> -x, which is what
    makes W(t, 0) nonzero -- with an even abar, W(t,0) == 0 by symmetry (G^1 = G^2) and
    the W half of the test is vacuous."""
    return lambda Bv: Th * 0.5 * (1.0 + np.cos(kk * (Bv - shift)))


def tree(Th, kk, T, n, shift=0.0):
    """Riccati sweep at beta = 0, thetabar = 0; returns U(0,0), W(0,0)."""
    f = lambda k, Bv: profile(Th, kk, shift)(Bv)
    dt = T / n
    sq = math.sqrt(dt)
    U = np.zeros(n + 1); W = np.zeros(n + 1)
    for k in range(n - 1, -1, -1):
        j = np.arange(k + 1)
        Bv = (2 * j - k) * sq
        Ubar = 0.5 * (U[1:] + U[:-1]); Wbar = 0.5 * (W[1:] + W[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq); wh = (W[1:] - W[:-1]) / (2.0 * sq)
        a = f(k, Bv)
        # beta = 0 => rho = 1, V = 1, lam = 0, S = wh, A = 0
        S = wh
        U = Ubar - a * (2.0 - S) * dt
        W = Wbar + a * uh * dt
    return U[0], W[0]


if __name__ == "__main__":
    print("=" * 92)
    print("A6-MC  Corollary 2.3' (cosh/sinh form) by Monte Carlo vs the Riccati sweep, beta = 0")
    print("=" * 92)
    print("  (shift = 0 is mirror-symmetric, so W(0,0) = 0 identically and only U is tested;")
    print("   shift != 0 breaks the symmetry and gives a genuine test of the sinh formula.)")
    for (Th, kk, T, sh) in [(1.0, 0.8, 2.0, 0.0), (1.0, 0.5, 4.0, 0.0),
                            (1.0, 0.8, 2.0, 1.0), (2.0, 0.6, 3.0, 1.3),
                            (1.0, 1.5, 2.0, 0.7)]:
        Ut, Wt = tree(Th, kk, T, 1200, sh)
        f = profile(Th, kk, sh)
        Um, Wm, seU, seW = mc(f, T, 400000, 800, seed=7 + int(10 * kk) + int(10 * sh))
        print("  Th=%.1f k=%.1f T=%.1f shift=%.1f :  U tree = %+10.6f  MC = %+10.6f +- %.6f  (%.2f sd)"
              % (Th, kk, T, sh, Ut, Um, seU, abs(Ut - Um) / max(seU, 1e-12)))
        print("                                  W tree = %+10.6f  MC = %+10.6f +- %.6f  (%.2f sd)"
              % (Wt, Wm, seW, abs(Wt - Wm) / max(seW, 1e-12)))
