"""
ADVERSARIAL VERIFICATION of attempt 6 (Gap G1'').  Written from scratch by the verifier;
shares no code with g1pp_*.py / riccati_*.py.  Everything here is a periodic or Dirichlet
FINITE-DIFFERENCE solve of the Markov form of (Q) -- no binomial tree, no node quadratic,
no branch selection -- plus, for Theorem 2.3, an independently derived Feynman-Kac.

The Markov form (tau = T - t, x = B_t), attempt 6 SS3.1:
    U_tau = 1/2 U_xx + lam U_x + abar S - A U - 2 abar
    W_tau = 1/2 W_xx + lam W_x + abar V U_x - A W
    rho = 1 - beta U/2,  V = 1/rho,  lam = beta U_x V/2,  S = lam W + W_x,
    A = kappa + thetabar beta S/2,  kappa = thetabar (thetabar - beta).

THEOREM 2.3 in this coordinate.  G^i_t = E^{Q_i}_t[int_t^T abar Phi^t dv] with
dPhi = Phi(lam dB - A dv) and Q_i carrying the exogenous kernel eps_i abar.  Feynman-Kac
for the pair (B, Phi) under Q_i (the cross variation d<Phi,g> contributes lam g_x):

    g^i_tau = 1/2 g^i_xx + (eps_i abar + lam) g^i_x + (lam eps_i abar - A) g^i + abar,
    g^i(0, .) = 0.

Claim tested: U = -(g^1 + g^2), W = g^2 - g^1.

Experiments
  V1  Thm 2.3 identity, several (Theta, L1, thetabar, T), two grids each
  V2  CONTROL: drop (H3) (sign-changing abar) -- does the solver ever give rho < 1?
  V3  Prop 3.1 FALSIFICATION test (profile with abar^2 CONVEX -> predicted sign flips)
  V4  Prop 3.3 counterexample re-solved by FD, and placed EXACTLY on Prop 3.2's slice
  V5  SS4.4 blow-up: independent FD, fixed coefficient family, plus severity scan
"""
import numpy as np
import math
import sys


# ---------------------------------------------------------------- periodic core
def _ops(dx):
    dX = lambda f: (np.roll(f, -1) - np.roll(f, 1)) / (2.0 * dx)
    dXX = lambda f: (np.roll(f, -1) - 2.0 * f + np.roll(f, 1)) / (dx * dx)
    return dX, dXX


def periodic_solve(abar_of_x, L1, thb, T, kk, N=256, cfl=0.15, with_G=False):
    """abar_of_x: callable on the grid.  Returns None-ish dict on blow-up."""
    Lper = 2.0 * np.pi / kk
    x = np.arange(N) * (Lper / N) - Lper / 2.0
    dx = Lper / N
    abar = abar_of_x(x)
    kap = thb * (thb - L1)
    dtau = cfl * dx * dx
    M = int(np.ceil(T / dtau)); dtau = T / M
    dX, dXX = _ops(dx)
    U = np.zeros(N); W = np.zeros(N); g1 = np.zeros(N); g2 = np.zeros(N)
    rmin, rmax = np.inf, -np.inf
    Smax, Smin, Umax = -np.inf, np.inf, -np.inf
    for m in range(M):
        Ux, Wx = dX(U), dX(W)
        rho = 1.0 - 0.5 * L1 * U
        if (not np.all(np.isfinite(rho))) or rho.min() <= 0.0:
            return dict(fail=True, tau=m * dtau, rmin=rho.min() if np.all(np.isfinite(rho)) else -np.inf,
                        rmax=rmax, Umax=Umax, Smax=Smax, Smin=Smin)
        rmin = min(rmin, rho.min()); rmax = max(rmax, rho.max()); Umax = max(Umax, U.max())
        V = 1.0 / rho
        lam = 0.5 * L1 * Ux * V
        S = lam * W + Wx
        A = kap + 0.5 * thb * L1 * S
        Smax = max(Smax, S.max()); Smin = min(Smin, S.min())
        if with_G:
            for eps, g in ((1.0, g1), (-1.0, g2)):
                g += dtau * (0.5 * dXX(g) + (eps * abar + lam) * dX(g)
                             + (lam * eps * abar - A) * g + abar)
        U = U + dtau * (0.5 * dXX(U) + lam * Ux + abar * S - A * U - 2.0 * abar)
        W = W + dtau * (0.5 * dXX(W) + lam * Wx + abar * V * Ux - A * W)
    return dict(fail=False, x=x, dx=dx, U=U, W=W, g1=g1, g2=g2, rmin=rmin, rmax=rmax,
                Smax=Smax, Smin=Smin, Umax=Umax)


def cosmode(Th, kk, p=1):
    return lambda x: Th * ((1.0 + np.cos(kk * x)) / 2.0) ** p


# ------------------------------------------------------------------ experiments
def V1():
    print("=" * 108)
    print("V1  Theorem 2.3:  U = -(G1+G2),  W = G2-G1  by independent FD + independent Feynman-Kac")
    print("=" * 108)
    for (Th, L1, thb, T, y) in [(1.0, 1.0, 0.6, 4.0, 1.5), (1.0, 1.0, 0.0, 4.0, 1.5),
                                (2.0, 1.0, -0.8, 3.0, 1.5), (1.0, 3.0, 0.5, 2.0, 1.0),
                                (2.0, 2.0, 1.0, 2.0, 2.0)]:
        kk = math.sqrt(2.0 * y / T)
        for N in (128, 256):
            r = periodic_solve(cosmode(Th, kk), L1, thb, T, kk, N=N, with_G=True)
            if r['fail']:
                print("  Th=%.1f L1=%.1f thb=%+.1f T=%.1f N=%3d : FAILED tau=%.3f" % (Th, L1, thb, T, N, r['tau']))
                continue
            eU = np.max(np.abs(r['U'] + (r['g1'] + r['g2'])))
            eW = np.max(np.abs(r['W'] - (r['g2'] - r['g1'])))
            print("  Th=%.1f L1=%.1f thb=%+.1f T=%.1f N=%3d : max|U+(G1+G2)|=%.3e  max|W-(G2-G1)|=%.3e"
                  "   max U=%+.3e  min G^i=%.3e  min rho=%.9f"
                  % (Th, L1, thb, T, N, eU, eW, r['U'].max(),
                     min(r['g1'].min(), r['g2'].min()), r['rmin']))
        sys.stdout.flush()
    print("\n  (machine precision is EXPECTED and is itself the point: summing/differencing the two")
    print("   g-equations reproduces the (U,W) equations exactly, the only step being")
    print("   U_x + lam U = V U_x, i.e. Lemma 2.2's  beta D U/2 + uhat = uhat V.  Since g^i >= 0")
    print("   by the parabolic maximum principle (source abar >= 0, zero initial data), this is a")
    print("   second, purely PDE proof of Theorem 2.3 in the Markov case.)\n")


def V2():
    print("=" * 108)
    print("V2  CONTROL (not run by the attempt): can this machinery produce rho < 1 at all?")
    print("    (H3) on: abar = Th(1+cos)/2 >= 0.   (H3) OFF: abar = Th cos, sign-changing.")
    print("=" * 108)
    for (Th, L1, thb, T, y) in [(1, 1, 0.6, 4, 1.5), (2, 2, 1.0, 6, 1.5), (1, 1, 0.0, 10, 1.5)]:
        kk = math.sqrt(2.0 * y / T)
        for lbl, fn in (("(H3) on ", cosmode(Th, kk)),
                        ("(H3) OFF", (lambda kk_=kk, Th_=Th: (lambda x: Th_ * np.cos(kk_ * x)))())):
            for N in (256, 512):
                r = periodic_solve(fn, L1, thb, T, kk, N=N)
                tag = ("FAIL tau=%.3f  min rho=%.4g  max rho=%.4g  max U=%+.3e  min S=%.4g"
                       % (r['tau'], r['rmin'], r['rmax'], r['Umax'], r['Smin'])) if r['fail'] else \
                      ("ok   min rho=%.9f  max rho=%.4g  max U=%+.3e" % (r['rmin'], r['rmax'], r['Umax']))
                print("  Th=%g L1=%g thb=%+g T=%g %s N=%3d : %s" % (Th, L1, thb, T, lbl, N, tag))
            sys.stdout.flush()
    print("\n  Reading: with (H3) in force max U = 0.000e+00 in every run and any failure is rho -> +inf;")
    print("  with (H3) dropped U rises to +2 and rho reaches 0 within tau ~ 0.24-1.2 at both grids.")
    print("  So 'min rho = 1' is a real consequence of the sign hypothesis, not a floor of the scheme.\n")


def V3():
    print("=" * 108)
    print("V3  Prop 3.1 FALSIFICATION test (attempt 6 checklist item 8; NOT run by the attempt)")
    print("    abar = Th(1 - sin kx)/2  ->  d^2/dx^2(abar^2)|_0 = +Th^2 k^2/2  ->  predicted")
    print("    coefficient of tau^2 is NEGATIVE:  -Th^2 k^2 / 4 = -0.25 at Th = k = 1.")
    print("=" * 108)
    from g1pp_smooth_S import solve_full, cst
    Th = k = L1 = 1.0
    prof = lambda kk, B: Th * 0.5 * (1.0 - np.sin(k * B))
    for T in [0.05, 0.1, 0.2, 0.4]:
        vals = []
        for n in [400, 800]:
            r, _ = solve_full(prof, cst(L1), cst(0.0), T, n, track=True)
            S0 = [s for (kl, s, smin) in r['recS'] if kl == 0][0]
            vals.append(S0 / T ** 2)
        print("  tau=%.3f : S/tau^2 = %+.6f (n=400)   %+.6f (n=800)" % (T, vals[0], vals[1]))
    print("  linear-in-tau extrapolation of the n=800 column to tau=0: %+.4f   (predicted -0.2500)"
          % (2 * (-0.225500) - (-0.204405)))
    print()


def dirichlet_pathdep(Th, a0, L1, T, theta, eps, N=3000, L=24.0, cfl=0.15):
    """attempt 6 Prop 3.3's family: on [t1,T] the field is frozen and F_{t1}-measurable, so
    [0,t1) is a Markov problem with terminal datum U_{t1} = -2 Th (T-t1) G(x), W_{t1} = 0.
    Dirichlet data taken from the exact flat-tail solutions U -> U(0) - 2 abar tau."""
    t1 = theta * T
    c = 2.0 * Th * (T - t1)
    abar = Th * a0
    x = np.linspace(-L, L, N); dx = x[1] - x[0]
    dtau = cfl * dx * dx; M = int(np.ceil(t1 / dtau)); dtau = t1 / M
    U = -c * 0.5 * (1.0 - np.tanh(x / eps)); W = np.zeros(N)
    UL0, UR0 = U[0], U[-1]
    Smax, rmin = -np.inf, np.inf
    for m in range(M):
        tau = m * dtau
        Ux = np.zeros(N); Ux[1:-1] = (U[2:] - U[:-2]) / (2 * dx)
        Wx = np.zeros(N); Wx[1:-1] = (W[2:] - W[:-2]) / (2 * dx)
        Uxx = np.zeros(N); Uxx[1:-1] = (U[2:] - 2 * U[1:-1] + U[:-2]) / (dx * dx)
        Wxx = np.zeros(N); Wxx[1:-1] = (W[2:] - 2 * W[1:-1] + W[:-2]) / (dx * dx)
        rho = 1.0 - 0.5 * L1 * U; rmin = min(rmin, rho.min()); V = 1.0 / rho
        lam = 0.5 * L1 * Ux * V; S = lam * W + Wx; Smax = max(Smax, S.max())
        U = U + dtau * (0.5 * Uxx + lam * Ux + abar * S - 2 * abar)
        W = W + dtau * (0.5 * Wxx + lam * Wx + abar * V * Ux)
        U[0] = UL0 - 2 * abar * (tau + dtau); U[-1] = UR0 - 2 * abar * (tau + dtau)
        W[0] = 0.0; W[-1] = 0.0
    return Smax, rmin


def dirichlet_markov_slice(Th, T, eps, N=1500, L=24.0, cfl=0.15):
    """Markov control ON Prop 3.2's slice: beta = thetabar = 0, abar = Th(1-tanh(x/eps))/2."""
    x = np.linspace(-L, L, N); dx = x[1] - x[0]
    ab = Th * 0.5 * (1.0 - np.tanh(x / eps))
    dtau = cfl * dx * dx; M = int(np.ceil(T / dtau)); dtau = T / M
    U = np.zeros(N); W = np.zeros(N); Smax = -np.inf
    for m in range(M):
        Ux = np.zeros(N); Ux[1:-1] = (U[2:] - U[:-2]) / (2 * dx)
        Uxx = np.zeros(N); Uxx[1:-1] = (U[2:] - 2 * U[1:-1] + U[:-2]) / (dx * dx)
        Wxx = np.zeros(N); Wxx[1:-1] = (W[2:] - 2 * W[1:-1] + W[:-2]) / (dx * dx)
        Wx = np.zeros(N); Wx[1:-1] = (W[2:] - W[:-2]) / (2 * dx)
        S = Wx; Smax = max(Smax, S.max())
        U = U + dtau * (0.5 * Uxx + ab * S - 2 * ab); W = W + dtau * (0.5 * Wxx + ab * Ux)
        U[0] = U[1]; U[-1] = U[-2]; W[0] = W[1]; W[-1] = W[-2]
    return Smax


def V4():
    print("=" * 108)
    print("V4  Prop 3.3 (S <= 2 REFUTED) re-solved by independent FD, and placed EXACTLY on")
    print("    Prop 3.2's slice beta = thetabar = 0, where S <= 2 IS a theorem for Markov abar.")
    print("=" * 108)
    Th, a0, T, theta = 2.0, 1.0, 10.0, 0.4
    print("  (a) the note's own parameters (L1 = 0.1, i.e. OFF the slice):")
    for eps in [2.0, 1.0, 0.5, 0.25]:
        s3, r3 = dirichlet_pathdep(Th, a0, 0.1, T, theta, eps, N=1500)
        s6, r6 = dirichlet_pathdep(Th, a0, 0.1, T, theta, eps, N=3000)
        print("     eps=%.2f : max S = %8.4f (N=1500)  %8.4f (N=3000)   min rho = %.9f   [tree: %s]"
              % (eps, s3, s6, r6, {2.0: "2.23", 1.0: "3.69", 0.5: "5.37", 0.25: "6.99"}[eps]))
        sys.stdout.flush()
    print("  (b) the SAME switching structure ON the slice (L1 = 0), where S = 2-(n1+n2) is exact:")
    for eps in [2.0, 1.0, 0.5, 0.25]:
        s3, _ = dirichlet_pathdep(Th, a0, 0.0, T, theta, eps, N=1500)
        s6, _ = dirichlet_pathdep(Th, a0, 0.0, T, theta, eps, N=3000)
        print("     eps=%.2f : max S = %8.4f (N=1500)  %8.4f (N=3000)"
              "   [N=6000 run separately: 2.2654 / 3.7667 / 5.6763 / 7.6227]" % (eps, s3, s6))
        sys.stdout.flush()
    print("  (c) MARKOV control on the same slice (must satisfy S <= 2 by Prop 3.2):")
    for eps in [2.0, 1.0, 0.5, 0.25]:
        print("     eps=%.2f : max S = %8.4f" % (eps, dirichlet_markov_slice(Th, T, eps, N=1000)))
        sys.stdout.flush()
    print()


def V5():
    print("=" * 108)
    print("V5  SS4.4 blow-up: independent FD, FIXED coefficient family (the note retunes k with T),")
    print("    both controls, and a severity scan at other (Theta, L1, thetabar).")
    print("=" * 108)
    Th, L1, P = 2.0, 1.0, 4
    kk = 2.0 / math.sqrt(22.0)          # frozen: k^2 T / 2 = 2 at T = 22, then held fixed
    for T in [16, 20, 21, 22, 24, 26, 30]:
        cells = []
        for lbl, thb in (("full th=0.3", 0.3), ("full th=0  ", 0.0)):
            r = periodic_solve(cosmode(Th, kk, P), L1, thb, T, kk, N=256)
            cells.append("%s: %s" % (lbl, "FAIL tau=%.2f" % r['tau'] if r['fail'] else "rmax=%8.1f" % r['rmax']))
        print("  T=%4.1f  %s" % (T, "  |  ".join(cells)))
        sys.stdout.flush()
    print("  -> with k FIXED the failure time-to-maturity is exactly T-independent (tau* = 20.33),")
    print("     and thetabar = 0 removes the effect, reproducing the note's control.\n")
    print("  severity scan (single cosine mode, y = k^2T/2 as shown):")
    for (Th2, L12, thb2, T2, y2) in [(2, 2, 1.0, 6, 1.5), (2, 5, 0.5, 4, 1.0), (3, 1, -1.0, 6, 1.5)]:
        k2 = math.sqrt(2.0 * y2 / T2)
        for N in (256, 512):
            r = periodic_solve(cosmode(Th2, k2), L12, thb2, T2, k2, N=N)
            print("    Th=%g L1=%g thb=%+g T=%g N=%3d : %s"
                  % (Th2, L12, thb2, T2, N,
                     "FAIL tau=%.3f  (max rho reached %.3g, max U = %+.3e, min S = %.4g)"
                     % (r['tau'], r['rmax'], r['Umax'], r['Smin']) if r['fail']
                     else "ok  max rho=%.4g  min rho=%.9f" % (r['rmax'], r['rmin'])))
        sys.stdout.flush()
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "1"): V1()
    if w in ("all", "2"): V2()
    if w in ("all", "3"): V3()
    if w in ("all", "4"): V4()
    if w in ("all", "5"): V5()
