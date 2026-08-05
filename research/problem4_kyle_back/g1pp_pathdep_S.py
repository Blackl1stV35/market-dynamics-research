"""
Attempt 6, Gap G1'' -- the Markov / path-dependent DICHOTOMY for the second-sector gain S.

Attempt 6 Prop 3.2: in the slice beta == 0, thetabar == 0 (forward flow frozen, Phi == 1)
the gain has the exact closed form

        S = 2 - (n_1 + n_2),     n_i := the Q_i-martingale integrand of E^{Q_i}[B_T],

Q_i being the measure with the exogenous Girsanov kernel eps_i * alphabar.  For alphabar
MARKOV -- alphabar = alphabar(t, B_t) -- n_i = d/dx E[X^{t,x}_T] >= 0 by monotonicity of
the one-dimensional SDE flow  dX = eps_i alphabar(r, X) dr + dW.  Hence S <= 2, SHARPLY.
That is why every Markov family (this round's, and all of attempt 5's) saturates just
below 2, and it predicts S > 2 needs a genuinely PATH-DEPENDENT alphabar.

THE FAMILY.  Fix t1 = theta T and a smooth profile G: R -> [0,1] of width eps.  Put

        alphabar_t = Theta * a0            for t < t1
        alphabar_t = Theta * G(B_{t1})     for t >= t1        (path-dependent!)

which is bounded, adapted, and in [0, Theta]: fully admissible under (H1), (H3).  With
thetabar = 0 (so kappa = 0) the coefficients on [t1, T] are, conditionally on F_{t1},
CONSTANT in t, so the field there is the frozen one and is F_{t1}-measurable:

        U_t = -2 Theta G(B_{t1}) (T - t),  W_t = 0,  uhat = what = 0,  S = 0,   t in [t1,T].

Only the terminal layer of the [0,t1) problem is affected -- U_{t1}(x) = -c G(x) with
c := 2 Theta (T - t1) -- and the whole computation on [0, t1) is an ordinary Markov
backward sweep with that non-zero terminal datum.  So the family is exactly solvable on
[t1,T] and needs no path-dependent tree.

Run:  python g1pp_pathdep_S.py [experiment]
"""
import numpy as np
import math, sys


def sweep(Th, a0, L1, T, n, theta, eps, Gname="tanh"):
    """Backward sweep on [0, t1) with terminal datum U_{t1} = -c G, W_{t1} = 0.
    thetabar == 0 throughout (kappa = 0, A = 0)."""
    dt = T / n
    sq = math.sqrt(dt)
    ks = int(round(theta * n))
    if ks < 2 or ks >= n:
        return None
    t1 = ks * dt
    c = 2.0 * Th * (T - t1)
    j = np.arange(ks + 1)
    B = (2 * j - ks) * sq
    if Gname == "tanh":
        G = 0.5 * (1.0 - np.tanh(B / eps))
    elif Gname == "bump":
        G = np.exp(-(B / eps) ** 2)
    else:
        raise ValueError(Gname)
    U = -c * G
    W = np.zeros(ks + 1)
    rmin = np.inf; rmax = -np.inf; Smax = -np.inf; Smin = np.inf; Umax = -np.inf
    kS = -1
    a = Th * a0
    for k in range(ks - 1, -1, -1):
        Ubar = 0.5 * (U[1:] + U[:-1]); Wbar = 0.5 * (W[1:] + W[:-1])
        uh = (U[1:] - U[:-1]) / (2.0 * sq); wh = (W[1:] - W[:-1]) / (2.0 * sq)
        u_cur = Ubar.copy(); w_cur = Wbar.copy()
        ok = True
        for _ in range(500):
            rho = 1.0 - 0.5 * L1 * u_cur
            if np.any(rho <= 1e-9):
                ok = False; break
            V = 1.0 / rho
            lam = 0.5 * L1 * uh * V
            S = lam * w_cur + wh
            P = Ubar - a * (2.0 - S) * dt
            qq = 0.5 * L1 * uh ** 2 * dt
            a2 = 0.5 * L1
            b2 = -(1.0 + 0.5 * L1 * P)
            c2 = P + qq
            disc = b2 ** 2 - 4.0 * a2 * c2
            if np.any(disc < 0):
                ok = False; break
            u_new = 2.0 * c2 / (-b2 + np.sqrt(np.maximum(disc, 0.0)))
            rho_n = 1.0 - 0.5 * L1 * u_new
            if np.any(rho_n <= 1e-9):
                ok = False; break
            Vn = 1.0 / rho_n
            lamn = 0.5 * L1 * uh * Vn
            w_new = Wbar + (a * uh * Vn + lamn * wh) * dt
            err = max(np.max(np.abs(u_new - u_cur)), np.max(np.abs(w_new - w_cur)))
            u_cur, w_cur = u_new, w_new
            if err < 1e-13:
                break
        if not ok:
            return None
        U, W = u_cur, w_cur
        rho = 1.0 - 0.5 * L1 * U
        lam = 0.5 * L1 * uh / rho
        S = lam * W + wh
        rmin = min(rmin, rho.min()); rmax = max(rmax, rho.max())
        if S.max() > Smax:
            Smax = S.max(); kS = k
        Smin = min(Smin, S.min()); Umax = max(Umax, U.max())
    return dict(rmin=rmin, rmax=rmax, Smin=Smin, Smax=Smax, Umax=Umax, kS=kS, ks=ks, t1=t1)


def E1():
    print("=" * 98)
    print("A6-P1  path-dependent family:  does S exceed 2?   (Thm 2.3 says rho >= 1 regardless)")
    print("=" * 98)
    for (Th, a0, L1, T, theta) in [(1.0, 1.0, 1.0, 6.0, 0.5), (1.0, 1.0, 0.3, 6.0, 0.5),
                                   (2.0, 1.0, 0.3, 6.0, 0.5), (2.0, 1.0, 0.1, 10.0, 0.4)]:
        print("  Th=%.1f a0=%.1f L1=%.1f T=%.1f theta=%.2f  (c = 2 Th (T-t1) = %.1f)"
              % (Th, a0, L1, T, theta, 2 * Th * (1 - theta) * T))
        for eps in [2.0, 1.0, 0.5, 0.25]:
            r = sweep(Th, a0, L1, T, 2000, theta, eps)
            if r is None:
                print("     eps=%.2f : SCHEME FAILED" % eps); continue
            print("     eps=%.2f n=2000 : max S = %9.4f   min S = %9.4f   min rho = %.10f   max U = %.3e"
                  % (eps, r['Smax'], r['Smin'], r['rmin'], r['Umax']))
    print()


def E2():
    print("=" * 98)
    print("A6-P2  Delta-refinement of the best S > 2 configuration (continuum fact, not lattice)")
    print("=" * 98)
    Th, a0, L1, T, theta, eps = 2.0, 1.0, 0.1, 10.0, 0.4, 0.5
    for n in [500, 1000, 2000, 4000, 8000]:
        r = sweep(Th, a0, L1, T, n, theta, eps)
        if r is None:
            print("  n=%5d : SCHEME FAILED" % n); continue
        print("  n=%5d Delta=%.6f : max S = %9.5f   min rho = %.11f   max U = %.3e"
              % (n, T / n, r['Smax'], r['rmin'], r['Umax']))
    print()


def E3():
    print("=" * 98)
    print("A6-P3  Markov control: the SAME profile used as a function of B_t (Markov) -- S must stay <= 2")
    print("=" * 98)
    from g1pp_smooth_S import solve_full, cst
    Th, L1, T = 2.0, 0.1, 10.0
    for eps in [2.0, 1.0, 0.5, 0.25]:
        f = lambda k, Bv, e=eps: Th * 0.5 * (1.0 - np.tanh(Bv / e))
        r, info = solve_full(f, cst(L1), cst(0.0), T, 2000)
        if r is None:
            print("     eps=%.2f : FAILED (%s)" % (eps, info['err'])); continue
        print("     eps=%.2f (MARKOV) : max S = %9.4f   min rho = %.10f   max U = %.3e"
              % (eps, r['Smax'], r['rmin'], r['Umax']))
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "1"): E1()
    if w in ("all", "2"): E2()
    if w in ("all", "3"): E3()
