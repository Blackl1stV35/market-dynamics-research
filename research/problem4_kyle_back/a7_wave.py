"""
Attempt 7 -- the WAVE mechanism, and the two-stage family that makes it provable.

In the n-coordinates of a7_nsystem.py, with V := 1 - (n1+n2)/2 and P := n2 - n1,

    V_tau = 1/2 V_xx + 1/2 (thb - (thb-ab)V) P_x + (kap + b ab) V (1-V) - b ab V
    P_tau = 1/2 P_xx + 2 ab V_x - [ (kap + b ab) V + 1/2 (thb-ab) P_x ] P

Linearise around a SPATIALLY UNIFORM small-V state (Vbar(tau), P = 0).  The off-diagonal
couplings are  V <- (thb/2) d_x P   and  P <- 2 ab d_x V, whose product is
(thb*ab)(ik)^2 = -thb*ab*k^2 < 0 when thb*ab > 0.  So the (V,P) pair is a DAMPED WAVE
system with speed sqrt(thb*ab), NOT a diffusion:

    vhat' = (-k^2/2 + mu) vhat - nu k qhat,     qhat' = -k^2/2 qhat + 2 ab k vhat
    (P = i q),  mu -> kappa = thb(thb-beta),  nu -> thb/2.

Two rates matter:
    lam_m = |kappa|                      decay rate of the uniform background Vbar
    lam_p = k^2/2 + |kappa|/2            decay rate of the oscillating perturbation
    omega = sqrt(4 ab thb k^2 - kappa^2)/2   oscillation frequency (needs |kappa| < 2k sqrt(ab thb))
The RELATIVE amplitude grows iff  lam_p < lam_m  <=>  k^2 < |kappa|.  Once it exceeds 1
during a negative half-cycle, min_x V < 0: the field ceases to exist.  Both conditions
hold simultaneously iff  |kappa|/(2 sqrt(ab thb)) < k < sqrt(|kappa|),  i.e. iff
beta < thb + 4 ab -- satisfiable inside (H1).

The initial data (Vbar small, cos-perturbed, P = 0) is MANUFACTURED by attempt 6 Prop 3.3's
two-stage device: coefficients that are F_{t1}-measurable and t-constant on [t1,T] give the
FROZEN field there, V(t1,x) = 1/(1 + beta Gamma(x)) with Gamma = abar_2(x)(1-e^{-kappa tau2})/kappa
and W = 0, i.e. P = 0.  Choosing abar_2 realises any prescribed positive profile V_0.

Experiments
  L1  linear dispersion table: are the two conditions simultaneously satisfiable in (H1)?
  L2  the full nonlinear n-system from the manufactured data: does V cross 0, and when?
  L3  eta -> 0: does the crossing time follow the linear law tau ~ ln(1/eta)/(lam_m-lam_p)?
  L4  admissibility of the stage-2 coefficient that manufactures the data
  L5  falsification: thetabar*abar < 0 and thetabar = 0 must behave differently
"""
import numpy as np
import math
import sys


def _ops(dx):
    dX = lambda f: (np.roll(f, -1) - np.roll(f, 1)) / (2.0 * dx)
    dXX = lambda f: (np.roll(f, -1) - 2.0 * f + np.roll(f, 1)) / (dx * dx)
    return dX, dXX


def rates(a, b, th, k):
    kap = th * (th - b)
    disc = 4.0 * a * th * k * k - kap * kap
    lam_m = -kap                      # background decay (kap < 0)
    lam_p = 0.5 * k * k - 0.5 * kap   # perturbation decay
    om = 0.5 * math.sqrt(disc) if disc > 0 else 0.0
    return dict(kap=kap, lam_m=lam_m, lam_p=lam_p, omega=om, osc=disc > 0,
                grow=lam_m - lam_p, halfper=(math.pi / om if om > 0 else np.inf))


def solve_const(a, b, th, k, v0, eta, T, N=512, cfl=0.15, ret_hist=False):
    """Constant-coefficient n-system, initial data V = v0(1+eta cos kx), P = 0."""
    Lper = 2.0 * np.pi / k
    x = np.arange(N) * (Lper / N) - Lper / 2.0
    dx = Lper / N
    kap = th * (th - b)
    dtau = cfl * dx * dx
    M = int(np.ceil(T / dtau)); dtau = T / M
    dX, dXX = _ops(dx)
    V0 = v0 * (1.0 + eta * np.cos(k * x))
    n1 = 1.0 - V0; n2 = 1.0 - V0          # P = 0
    hist = []
    prev = V0.min()
    for j in range(M):
        tau = j * dtau
        V = 1.0 - 0.5 * (n1 + n2)
        if ret_hist and j % max(1, M // 400) == 0:
            hist.append((tau, V.min(), V.mean(), (n2 - n1).max()))
        if V.min() <= 0.0:
            t0 = tau - dtau * (0.0 if prev == V.min() else -prev / (V.min() - prev)) \
                if prev > 0 else tau
            t0 = (tau - dtau) + dtau * prev / (prev - V.min()) if prev > 0 else tau
            return dict(tau0=t0, hist=hist, x=x, V=V)
        prev = V.min()
        n1x, n2x = dX(n1), dX(n2)
        c = (kap + b * a) * V + 0.5 * (th - a) * (n2x - n1x)
        src = b * a * V
        n1 = n1 + dtau * (0.5 * dXX(n1) + a * n1x - c * n1 + src)
        n2 = n2 + dtau * (0.5 * dXX(n2) - a * n2x - c * n2 + src)
    V = 1.0 - 0.5 * (n1 + n2)
    return dict(tau0=None, hist=hist, x=x, V=V, Vmin=V.min())


def L1():
    print("=" * 100)
    print("L1  Linear dispersion: is 'underdamped AND relatively growing' reachable inside (H1)?")
    print("    need  |kappa|/(2 sqrt(a th)) < k < sqrt(|kappa|),  kappa = th(th-b)")
    print("=" * 100)
    print("    Theta  a     b     th    k     kappa   omega   lam_m  lam_p  growth  half-period")
    for (Th, a, b, th, k) in [(2, 2, 4, 1, 1.4), (2, 2, 4, 1, 1.2), (2, 2, 4, 1, 1.6),
                              (1, 1, 2, .5, .7), (2, 2, 3, 1, 1.2), (2, 1, 4, 1, 1.4),
                              (2, 2, 8, 1, 2.4), (3, 3, 5, 1.5, 2.0)]:
        r = rates(a, b, th, k)
        ok = "OK" if (r['osc'] and r['grow'] > 0 and a <= Th and abs(th) <= Th) else "--"
        print("    %-5g  %-5g %-5g %-5g %-5g %+.3f  %.4f  %.3f  %.3f  %+.3f   %.3f   %s"
              % (Th, a, b, th, k, r['kap'], r['omega'], r['lam_m'], r['lam_p'],
                 r['grow'], r['halfper'], ok))
    print()


CFG = dict(Th=2.0, a=2.0, b=4.0, th=1.0, k=1.4)


def L2():
    print("=" * 100)
    print("L2  Full NONLINEAR n-system from the manufactured initial data (V = v0(1+eta cos kx), P=0)")
    print("    Prediction: V crosses 0 at tau ~ ln(1/eta)/growth, modulo the half-cycle phase.")
    print("=" * 100)
    C = CFG; r = rates(C['a'], C['b'], C['th'], C['k'])
    print("    kappa=%+.3f  omega=%.4f  lam_m=%.3f  lam_p=%.3f  growth=%+.3f  half-period=%.3f"
          % (r['kap'], r['omega'], r['lam_m'], r['lam_p'], r['grow'], r['halfper']))
    for v0 in (1e-2, 1e-3):
        for eta in (0.3, 0.1, 0.03, 0.01):
            pred = math.log(1.0 / eta) / r['grow']
            out = []
            for N in (64, 128):
                s = solve_const(C['a'], C['b'], C['th'], C['k'], v0, eta, 40.0, N=N)
                out.append(s['tau0'])
            print("      v0=%.0e eta=%.3f : tau* = %s (N=64)  %s (N=128)    [linear-amplitude"
                  " estimate %.2f]" % (v0, eta,
                                       "%8.4f" % out[0] if out[0] else "  none  ",
                                       "%8.4f" % out[1] if out[1] else "  none  ", pred))
            sys.stdout.flush()
    print()


def L3():
    print("=" * 100)
    print("L3  eta -> 0 scaling.  If the mechanism is the linear oscillation, tau*(eta) must be")
    print("    (ln(1/eta) + const)/growth, i.e. d tau*/d ln(1/eta) -> 1/growth.")
    print("=" * 100)
    C = CFG; r = rates(C['a'], C['b'], C['th'], C['k'])
    prev = None
    for eta in (0.4, 0.3, 0.2, 0.1, 0.05, 0.03, 0.02):
        s = solve_const(C['a'], C['b'], C['th'], C['k'], 1e-2, eta, 60.0, N=96)
        if s['tau0'] is None:
            print("      eta=%.4f : no crossing (min V = %.3e)" % (eta, s['Vmin'])); continue
        slope = "" if prev is None else "   d tau*/d ln(1/eta) = %.4f" % (
            (s['tau0'] - prev[1]) / (math.log(1 / eta) - math.log(1 / prev[0])))
        print("      eta=%.4f : tau* = %8.4f%s" % (eta, s['tau0'], slope))
        prev = (eta, s['tau0'])
        sys.stdout.flush()
    print("      predicted asymptotic slope 1/growth = %.4f" % (1.0 / r['grow']))
    print()


def L4():
    print("=" * 100)
    print("L4  Admissibility of the stage-2 coefficient that manufactures (V_0, P=0).")
    print("    On [t1,T] the field is frozen: V = 1/(1+b*Gamma), Gamma = abar2 (1-e^{-kappa tau2})/kappa,")
    print("    so abar2(x) = |kappa| Gamma(x) / (e^{|kappa| tau2} - 1) with Gamma = (1/V_0 - 1)/b.")
    print("    Need 0 <= abar2 <= Theta.")
    print("=" * 100)
    C = CFG; kap = C['th'] * (C['th'] - C['b'])
    for v0 in (1e-2, 1e-3, 1e-4):
        for eta in (0.1, 0.01):
            Gmax = (1.0 / (v0 * (1 - eta)) - 1.0) / C['b']
            tau2 = math.log(1.0 + abs(kap) * Gmax / C['Th']) / abs(kap)
            print("      v0=%.0e eta=%.3f : max Gamma = %10.2f  ->  tau2 >= %.4f gives max abar2 = Theta = %g"
                  % (v0, eta, Gmax, tau2, C['Th']))
    print("    (tau2 is the length of stage 2; total horizon T = tau2 + tau*.)")
    print()


def L5():
    print("=" * 100)
    print("L5  FALSIFICATION of the wave mechanism.  The oscillation needs thetabar*abar > 0.")
    print("    (a) thetabar = 0  -> no coupling at all -> V must stay positive.")
    print("    (b) thetabar < 0  -> real eigenvalues (no oscillation); the coupled pair is then")
    print("        exponentially unstable instead (one root  -k^2/2 + sqrt(|th*a|)k > 0 for small k),")
    print("        so the outcome is regime-dependent, not oscillatory.")
    print("=" * 100)
    C = CFG
    for th in (1.0, 0.0, -1.0):
        kap = th * (th - C['b'])
        r = rates(C['a'], C['b'], th, C['k']) if th > 0 else None
        for eta in (0.1, 0.01):
            s = solve_const(C['a'], C['b'], th, C['k'], 1e-3, eta, 40.0, N=96)
            print("      thetabar=%+g eta=%.2f (kappa=%+.2f, discriminant %s) : %s"
                  % (th, eta, kap,
                     "%.3f" % (4 * C['a'] * th * C['k'] ** 2 - kap ** 2),
                     "V crosses 0 at tau* = %.4f" % s['tau0'] if s['tau0'] is not None
                     else "no crossing to tau=40 (min V = %.3e)" % s['Vmin']))
            sys.stdout.flush()
    print()


def L6():
    print("=" * 100)
    print("L6  PARAMETER-FREE FALSIFICATION TEST of the mechanism, on attempt 6's OWN SS4.4 family.")
    print("    The mechanism says the mode-k perturbation of V decays at  lam_p = k^2/2 + |kappa|/2")
    print("    while the background decays at |kappa|, so blow-up needs  k^2 < |kappa| = |thb(thb-beta)|.")
    print("    For Th=2, L1=1, thb=0.3: |kappa| = 0.21, so the threshold is k* = sqrt(0.21) = 0.4583.")
    print("    Attempt 6 used k = 2/sqrt(22) = 0.4264 -- just inside.  PREDICTION: pushing k past")
    print("    0.4583 must REMOVE the blow-up entirely, and tau* must diverge as k -> k*_-.")
    print("=" * 100)
    sys.path.insert(0, '.')
    from a7_nsystem import solve_n, cosmode
    Th, L1, thb, P = 2.0, 1.0, 0.3, 4
    kstar = math.sqrt(abs(thb * (thb - L1)))
    print("    predicted threshold k* = %.4f" % kstar)
    for kk in (0.30, 0.38, 0.4264, 0.45, 0.48, 0.55, 0.70, 0.9, 1.2, 1.6):
        out = []
        for N in (192, 384):
            r = solve_n(cosmode(Th, kk, P), L1, thb, 400.0, kk, N=N)
            out.append(r['tau0'])
        tag = "  <-- attempt 6's k" if abs(kk - 0.4264) < 1e-3 else ""
        if out[0] is None and out[1] is None:
            print("      k=%.4f (k^2=%.4f) : NO blow-up to tau=400 at either grid%s" % (kk, kk * kk, tag))
        else:
            print("      k=%.4f (k^2=%.4f) : tau* = %s (N=192)  %s (N=384)%s"
                  % (kk, kk * kk, "%9.3f" % out[0] if out[0] else "  none   ",
                     "%9.3f" % out[1] if out[1] else "  none   ", tag))
        sys.stdout.flush()
    print()


def L7():
    print("=" * 100)
    print("L7  The k-threshold tested IN THE REGIME WHERE IT IS DERIVED: abar = a CONSTANT.")
    print("    Theorem 4.1 gives lam_1 = k^2/2 + |kappa|/2 (oscillatory case) so the criterion")
    print("    lam_1 < lam_m = |kappa| reads exactly k^2 < |kappa|.  For (a,b,th) = (2,4,1),")
    print("    |kappa| = 3 and the predicted threshold is k* = sqrt(3) = 1.7321.")
    print("=" * 100)
    C = CFG
    for kk in (0.8, 1.2, 1.4, 1.6, 1.70, 1.75, 1.80, 1.9, 2.2, 3.0):
        r = rates(C['a'], C['b'], C['th'], kk)
        out = []
        for N in (64, 128):
            s = solve_const(C['a'], C['b'], C['th'], kk, 1e-2, 0.3, 80.0, N=N)
            out.append(s['tau0'])
        pred = "blow-up" if kk * kk < abs(r['kap']) else "NO blow-up"
        got = ("tau* = %8.4f / %8.4f" % (out[0], out[1])) if out[0] and out[1] else \
              ("none / none" if not out[0] and not out[1] else
               "%s / %s" % (out[0], out[1]))
        print("      k=%.4f (k^2=%.4f, lam_1=%.3f vs lam_m=%.3f) : predicted %-11s  got %s"
              % (kk, kk * kk, r['lam_p'], r['lam_m'], pred, got))
        sys.stdout.flush()
    print()


def L8():
    print("=" * 100)
    print("L8  END-TO-END check of Theorem 5.2's family, in the ORIGINAL (U,W) coordinates.")
    print("    Stage 2 (tau <= tau2): abar = abar2(B_t1), F_{t1}-measurable and t-constant, so the")
    print("      field is FROZEN:  U = -2 Gamma,  W = 0,  Gamma = abar2 (1-e^{-kappa tau2})/kappa.")
    print("    Stage 1 (tau > tau2): abar = a constant.  Markov, initial data U(tau2,.) = -2 Gamma(x).")
    print("    Admissibility of abar2 is checked explicitly.  Blow-up = rho -> infinity.")
    print("=" * 100)
    C = CFG
    a, b, th, k, Th = C['a'], C['b'], C['th'], C['k'], C['Th']
    kap = th * (th - b)
    for (v0, eta, tau2) in [(1e-2, 0.3, 1.5), (1e-2, 0.3, 2.0), (1e-2, 0.1, 2.0),
                            (1e-3, 0.3, 2.2)]:
        for N in (128, 256):
            Lper = 2.0 * np.pi / k
            x = np.arange(N) * (Lper / N) - Lper / 2.0
            dx = Lper / N
            V0 = v0 * (1.0 + eta * np.cos(k * x))
            Gam = (1.0 / V0 - 1.0) / b
            ab2 = abs(kap) * Gam / (math.exp(abs(kap) * tau2) - 1.0)
            U = -2.0 * Gam
            W = np.zeros(N)
            dX, dXX = _ops(dx)
            dtau = 0.15 * dx * dx
            M = int(np.ceil(60.0 / dtau)); dtau = 60.0 / M
            tstar = None
            for j in range(M):
                rho = 1.0 - 0.5 * b * U
                if (not np.all(np.isfinite(rho))) or rho.min() <= 0.0 or rho.max() > 1e12:
                    tstar = tau2 + j * dtau; break
                Vv = 1.0 / rho
                Ux, Wx = dX(U), dX(W)
                lam = 0.5 * b * Ux * Vv
                S = lam * W + Wx
                A = kap + 0.5 * th * b * S
                U = U + dtau * (0.5 * dXX(U) + lam * Ux + a * S - A * U - 2.0 * a)
                W = W + dtau * (0.5 * dXX(W) + lam * Wx + a * Vv * Ux - A * W)
            if N == 128:
                print("    v0=%.0e eta=%.2f tau2=%.2f : max abar2 = %.4f (need <= Theta = %g) %s"
                      % (v0, eta, tau2, ab2.max(), Th, "OK" if ab2.max() <= Th else "INADMISSIBLE"))
            print("        N=%3d : %s" % (N, "rho blows up at tau* = %.4f  (T = tau* , t1 = T - %.2f)"
                                          % (tstar, tau2) if tstar else
                                          "no blow-up to tau = %.1f" % (tau2 + 60.0)))
            sys.stdout.flush()
    print()


def solve_VP(a, b, th, k, v0, eta, T, N=96, cfl=0.15):
    """Same system, but evolving (V,P) DIRECTLY instead of (n1,n2).

    In the n-coordinates V = 1 - (n1+n2)/2 is a difference of O(1) numbers, so once
    V << 1e-16 it is pure round-off; the mechanism is scale-free but the arithmetic is not.
    Evolving V itself removes the cancellation entirely (V ~ 1e-40 is a perfectly good
    double), which is what makes the k-threshold testable at small growth rates.
    """
    Lper = 2.0 * np.pi / k
    x = np.arange(N) * (Lper / N) - Lper / 2.0
    dx = Lper / N
    kap = th * (th - b)
    dtau = cfl * dx * dx
    M = int(np.ceil(T / dtau)); dtau = T / M
    dX, dXX = _ops(dx)
    V = v0 * (1.0 + eta * np.cos(k * x))
    P = np.zeros(N)
    prev = V.min()
    for j in range(M):
        if not np.all(np.isfinite(V)):
            return dict(tau0=None, blew=j * dtau, Vmin=np.nan, ratio=np.nan)
        if V.min() <= 0.0:
            tau = j * dtau
            return dict(tau0=(tau - dtau) + dtau * prev / (prev - V.min()) if prev > 0 else tau,
                        Vmin=V.min(), ratio=np.nan)
        prev = V.min()
        Vx, Px = dX(V), dX(P)
        c = (kap + b * a) * V + 0.5 * (th - a) * Px
        Vn = V + dtau * (0.5 * dXX(V) + 0.5 * (th - (th - a) * V) * Px
                         + (kap + b * a) * V * (1 - V) - b * a * V)
        Pn = P + dtau * (0.5 * dXX(P) + 2.0 * a * Vx - c * P)
        V, P = Vn, Pn
    return dict(tau0=None, Vmin=V.min(), ratio=(V.mean() - V.min()) / V.mean())


def L9():
    print("=" * 100)
    print("L9  The k-threshold, retested with the cancellation-free (V,P) solver.")
    print("    (a,b,th) = (2,4,1): |kappa| = 3, predicted threshold k* = sqrt(3) = 1.7321,")
    print("    predicted growth rate of the RELATIVE perturbation = |kappa| - k^2/2 - |kappa|/2.")
    print("    Reported: tau* if V crosses 0; otherwise the terminal relative amplitude")
    print("    (mean V - min V)/mean V, which must stay < 1 forever iff there is no blow-up.")
    print("=" * 100)
    C = CFG
    for kk in (1.2, 1.4, 1.6, 1.7, 1.72, 1.7321, 1.75, 1.8, 2.0, 2.5):
        r = rates(C['a'], C['b'], C['th'], kk)
        g = r['lam_m'] - r['lam_p']
        row = []
        for N in (96, 192):
            s = solve_VP(C['a'], C['b'], C['th'], kk, 1e-2, 0.3, 200.0, N=N)
            row.append(s)
        def fmt(s):
            if s['tau0'] is not None: return "tau*=%8.4f" % s['tau0']
            if not np.isfinite(s.get('Vmin', np.nan)): return "NaN at tau=%.2f" % s['blew']
            return "no cross, rel.amp=%.4f" % s['ratio']
        print("      k=%.4f (k^2=%.4f) growth=%+.4f, predicted %-11s : %s | %s"
              % (kk, kk * kk, g, "blow-up" if kk * kk < abs(r['kap']) else "NO blow-up",
                 fmt(row[0]), fmt(row[1])))
        sys.stdout.flush()
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "9"): L9()
    if w in ("all", "8"): L8()
    if w in ("all", "7"): L7()
    if w in ("all", "6"): L6()
    if w in ("all", "1"): L1()
    if w in ("all", "2"): L2()
    if w in ("all", "3"): L3()
    if w in ("all", "4"): L4()
    if w in ("all", "5"): L5()
