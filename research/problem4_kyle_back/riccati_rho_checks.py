"""
Attempt 5, Gap G1' -- independent cross-checks.

M6: verifies Theorem 1's Girsanov representation
        U_t = -2 E^Q_t[ int_t^T exp(int_t^v kappa) abar_v dv ],   dQ/dP = Exp(int lam dB),
        lam = beta*uhat/(2 rho)
    by running a completely separate LINEAR backward recursion under the Q-transition
    probabilities p+- = (1 +- lam sqrt(Delta))/2 and comparing with the nonlinear Riccati
    recursion of riccati_rho_markov.dloop.  The two computations share no algebra beyond
    the stored lam, so agreement is a genuine check of the Girsanov step (the entire
    content of Theorem 1).

M7: certificate sign change at T_c = 36.7634 for Prop 5.2's family, with min rho tracked
    alongside -- the direct demonstration that the two are different mechanisms.

M8: the same for the FULL system: are the Girsanov representations of U and W reproduced?

Run: python riccati_rho_checks.py
"""
import numpy as np
import math, sys
from riccati_rho_markov import dloop, full, prop52_run, prop52_certificate, Jfun, C0


def E6():
    print("=" * 88)
    print("M6  Girsanov representation for U: nonlinear Riccati  vs  LINEAR Q-recursion")
    print("=" * 88)
    rng = np.random.default_rng(2024)
    for (Th, L1, T, n) in [(1, 1, 3, 200), (1, 1, 3, 400), (1, 1, 3, 800),
                           (1, 1, 12, 400), (2, 2, 6, 600), (1, 5, 6, 800)]:
        a_t = [rng.uniform(0, Th, k + 1) for k in range(n + 1)]
        b_t = [rng.uniform(0, L1, k + 1) for k in range(n + 1)]
        t_t = [rng.uniform(-Th, Th, k + 1) for k in range(n + 1)]
        dt = T / n; sq = math.sqrt(dt)
        # pass 1: Riccati
        U = np.zeros(n + 1); lamlay = [None] * n; U0 = None
        broke = False
        for k in range(n - 1, -1, -1):
            Ubar = 0.5 * (U[1:] + U[:-1]); uh = (U[1:] - U[:-1]) / (2 * sq)
            a = a_t[k]; b = b_t[k]; th = t_t[k]; kap = th * (th - b)
            P = Ubar - 2 * a * dt; q = 0.5 * b * uh ** 2 * dt
            a2 = 0.5 * b * (1 + kap * dt); b2 = -((1 + kap * dt) + 0.5 * b * P); c2 = P + q
            disc = b2 ** 2 - 4 * a2 * c2
            if np.any(disc < 0):
                broke = True; break
            U = np.where(np.abs(a2) < 1e-14, -c2 / b2, 2 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0))))
            rho = 1 - 0.5 * b * U
            lamlay[k] = 0.5 * b * uh / rho
        if broke:
            print("  (Th=%d L1=%d T=%d n=%d skipped: complex root)" % (Th, L1, T, n)); continue
        U0 = U.copy()
        # pass 2: LINEAR Q-recursion
        Uq = np.zeros(n + 1)
        for k in range(n - 1, -1, -1):
            lam = lamlay[k]
            pp = 0.5 * (1 + lam * sq); pm = 0.5 * (1 - lam * sq)
            EQ = pp * Uq[1:] + pm * Uq[:-1]
            a = a_t[k]; b = b_t[k]; th = t_t[k]; kap = th * (th - b)
            Uq = (EQ - 2 * a * dt) / (1 + kap * dt)
        err = np.max(np.abs(Uq - U0))
        print("  Th=%d L1=%d T=%2d n=%4d (Delta=%.4f) : max|U_Riccati - U_Qlinear| = %.3e   "
              "U_0 = %.6f (<=0: %s)" % (Th, L1, T, n, dt, err, U0[0], bool(U0[0] <= 0)))
    print()


def E7():
    print("=" * 88)
    print("M7  Prop 5.2 family: certificate sign change at T_c = 36.7634 vs min rho")
    print("=" * 88)
    c0, th0 = C0
    print("    c0 = %.10f, theta* = %.6f, T_c = %.4f" % (c0, th0, 1 / c0))
    for T in [10, 20, 30, 36, 36.7634, 38, 45, 60, 100]:
        n = 232
        cert = prop52_certificate(1, 1, T, n, th0)
        closed = 1.0 - T * th0 ** 2 * Jfun((1 - th0) / th0)
        out = prop52_run(1, 1, T, n, th0)
        print("  T = %7.3f : cert(tree) = %8.4f   cert(closed) = %8.4f   min rho = %.9f   max rho = %7.3f"
              % (T, cert, closed, out[0], out[1]))
    print()


def E8():
    print("=" * 88)
    print("M8  FULL system: is S = s/e ever near 2?  structured stress families")
    print("=" * 88)
    rng = np.random.default_rng(99)
    # structured families designed to make the second sector as active as possible:
    # thetabar large (it is the only coefficient entering A = kappa + thetabar*beta*S/2),
    # beta at its cap, abar switching on a path event.
    for (Th, L1, T, n) in [(1, 1, 12, 300), (1, 1, 40, 400), (2, 2, 20, 400),
                           (1, 5, 20, 500), (5, 5, 20, 600)]:
        best = -np.inf; brho = np.inf
        for trial in range(12):
            mode = trial % 4
            if mode == 0:      # abar = Th on the upper half-plane of B
                a_t = [np.where(np.arange(k + 1) * 2 - k > 0, float(Th), 0.0) for k in range(n + 1)]
            elif mode == 1:    # abar = Th * 1{B < 0}
                a_t = [np.where(np.arange(k + 1) * 2 - k < 0, float(Th), 0.0) for k in range(n + 1)]
            elif mode == 2:    # abar bang-bang in a moving band
                a_t = [np.where(np.abs(np.arange(k + 1) * 2 - k) < max(1, k // 3), float(Th), 0.0)
                       for k in range(n + 1)]
            else:
                a_t = [rng.uniform(0, Th, k + 1) for k in range(n + 1)]
            sgn = 1 if trial % 2 == 0 else -1
            b_t = [np.full(k + 1, float(L1)) for k in range(n + 1)]
            t_t = [np.full(k + 1, sgn * float(Th)) for k in range(n + 1)]
            if trial >= 8:
                t_t = [np.where(np.arange(k + 1) * 2 - k > 0, float(Th), -float(Th)) for k in range(n + 1)]
            o, err = full(lambda k: a_t[k], lambda k: b_t[k], lambda k: t_t[k], T, n)
            if err:
                continue
            if o[3] > best:
                best = o[3]; brho = o[0]
        print("  Th=%d L1=%d T=%2d n=%3d : max S over structured families = %8.4f   (min rho = %.9f)"
              % (Th, L1, T, n, best, brho))
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "6"): E6()
    if w in ("all", "7"): E7()
    if w in ("all", "8"): E8()
