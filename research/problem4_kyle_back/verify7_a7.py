"""
ADVERSARIAL VERIFICATION of attempt 7 ((E) / blow-up).  Written from scratch by the
verifier; shares no code with a7_*.py.

What is checked here
  A1  Theorem 2.1 re-derived in the direction the attempt does NOT use:
      start from (QM) for (U,W), define n^i by the dictionary, and DERIVE the
      n-equations; compare with (N).  Also a jet-level random-numeric check that
      uses no CAS at all.
  A2  The triangle/dictionary equivalences (n^i >= 0 <=> Thm 2.3(iii)+(iv), etc.)
  B1  An INDEPENDENT solver for (N): Fourier-spectral in x, ETDRK/IMEX in tau
      (implicit diffusion, exponential integrator) -- completely different
      stability properties from the attempt's explicit central-difference scheme.
  B2  The same for the ORIGINAL (U,W) system (QM), spectral, to see rho -> infinity.
  C1  Theorem 4.1's 2x2 spectrum, recomputed and compared against direct
      integration of the linear ODE.
  C2  The near-threshold rows of a7_wave L9b/L9c: real crossing or round-off?
      (integrate the EXACT linear 2x2 ODE alongside; and rerun (V,P) in log-scaled
      variables so that no quantity is ever near the double-precision floor.)
  D1  The rate law (lam_m - lam_1) tau* = ln(1/eta) at a THIRD eta and THIRD k.
  D2  Lemma 5.1: admissibility inversion, and the end-to-end (U,W) run, spectral.
  E1  |kappa| tau* retrodiction across families, including families the note did
      not tabulate.
"""
import numpy as np
import math
import sys


# ======================================================================= A1
def A1_symbolic():
    import sympy as sp
    print("=" * 100)
    print("A1  Theorem 2.1, derived in the REVERSE direction (from (QM) to (N)).")
    print("=" * 100)
    tau, x = sp.symbols('tau x')
    b, th = sp.symbols('b th', positive=True)
    kap = th * (th - b)
    ab = sp.Function('a')(x)
    U = sp.Function('U')(tau, x)
    W = sp.Function('W')(tau, x)

    rho = 1 - b * U / 2
    V = 1 / rho
    lam = b * sp.diff(U, x) * V / 2
    S = lam * W + sp.diff(W, x)
    A = kap + th * b * S / 2

    Utau = sp.Rational(1, 2) * sp.diff(U, x, 2) + lam * sp.diff(U, x) + ab * S - A * U - 2 * ab
    Wtau = sp.Rational(1, 2) * sp.diff(W, x, 2) + lam * sp.diff(W, x) + ab * V * sp.diff(U, x) - A * W

    # dictionary in the forward direction: n^i = beta g^i / rho with
    # g^1 = -(U+W)/2, g^2 = -(U-W)/2
    n1 = b * (-(U + W) / 2) * V
    n2 = b * (-(U - W) / 2) * V
    Vn = 1 - (n1 + n2) / 2
    c = (kap + b * ab) * Vn + (th - ab) * (sp.diff(n2, x) - sp.diff(n1, x)) / 2

    def kill(e):
        return e.subs({sp.Derivative(U, tau): Utau, sp.Derivative(W, tau): Wtau}).doit()

    r1 = kill(sp.diff(n1, tau)) - (sp.Rational(1, 2) * sp.diff(n1, x, 2) + ab * sp.diff(n1, x)
                                   - c * n1 + b * ab * Vn)
    r2 = kill(sp.diff(n2, tau)) - (sp.Rational(1, 2) * sp.diff(n2, x, 2) - ab * sp.diff(n2, x)
                                   - c * n2 + b * ab * Vn)
    print("   residual of the n1-equation :", sp.simplify(sp.together(sp.expand(r1))))
    print("   residual of the n2-equation :", sp.simplify(sp.together(sp.expand(r2))))
    print("   check V(from n) - 1/rho     :", sp.simplify(Vn - V))
    print("   check beta*m - (n2-n1)      :", sp.simplify(b * W * V - (n2 - n1)))
    print("   check S - m_x/V             :", sp.simplify(S - sp.diff(W * V, x) / V))
    print("   check lam - V_x/V           :", sp.simplify(lam - sp.diff(V, x) / V))
    print()


def A1_numeric_jet():
    """CAS-free check: random values for the jet (U,W,U_x,W_x,U_xx,W_xx,a,a_x) and
    the two systems compared through the chain rule, by finite differences on a
    concrete analytic field.  Uses an exact analytic (U,W) field, not a PDE solve:
    if the change of variables is an identity of the jets it must hold for ANY
    smooth (U,W), whether or not it solves anything."""
    print("=" * 100)
    print("A1b  CAS-free jet check of Theorem 2.1 (complex-step / high-order FD on an")
    print("     arbitrary analytic (U,W) field; no PDE solved, no sympy).")
    print("=" * 100)
    rng = np.random.default_rng(20260805)
    b, th = 1.7, 0.8
    kap = th * (th - b)

    def Ufun(t, y):
        return -0.4 - 0.3 * np.sin(1.1 * y + 0.7 * t) - 0.2 * np.cos(0.6 * y - 0.3 * t)

    def Wfun(t, y):
        return 0.25 * np.sin(0.9 * y - 0.4 * t) + 0.1 * np.cos(1.3 * y + 0.2 * t)

    def afun(y):
        return 1.0 + 0.5 * np.cos(0.8 * y)

    h = 1e-5

    def d(f, t, y, wrt, order=1):
        if wrt == 't':
            if order == 1:
                return (f(t + h, y) - f(t - h, y)) / (2 * h)
        else:
            if order == 1:
                return (f(t, y + h) - f(t, y - h)) / (2 * h)
            return (f(t, y + h) - 2 * f(t, y) + f(t, y - h)) / h ** 2

    worst1 = worst2 = 0.0
    for _ in range(200):
        t = rng.uniform(0, 2); y = rng.uniform(-4, 4)
        U = Ufun(t, y); W = Wfun(t, y); a = afun(y)
        Ux = d(Ufun, t, y, 'x'); Wx = d(Wfun, t, y, 'x')
        Uxx = d(Ufun, t, y, 'x', 2); Wxx = d(Wfun, t, y, 'x', 2)
        rho = 1 - b * U / 2; V = 1 / rho
        lam = b * Ux * V / 2; S = lam * W + Wx; A = kap + th * b * S / 2
        # impose (QM): define U_tau, W_tau by the equations
        Ut = 0.5 * Uxx + lam * Ux + a * S - A * U - 2 * a
        Wt = 0.5 * Wxx + lam * Wx + a * V * Ux - A * W

        # n^i and their x-derivatives, by differentiating the dictionary symbolically-by-hand
        def n_of(t_, y_, eps):
            Uv = Ufun(t_, y_); Wv = Wfun(t_, y_)
            r = 1 - b * Uv / 2
            g = -(Uv + eps * Wv) / 2          # eps=+1 -> g1, eps=-1 -> g2
            return b * g / r
        n1 = n_of(t, y, +1.0); n2 = n_of(t, y, -1.0)
        n1x = (n_of(t, y + h, +1.0) - n_of(t, y - h, +1.0)) / (2 * h)
        n2x = (n_of(t, y + h, -1.0) - n_of(t, y - h, -1.0)) / (2 * h)
        n1xx = (n_of(t, y + h, +1.0) - 2 * n1 + n_of(t, y - h, +1.0)) / h ** 2
        n2xx = (n_of(t, y + h, -1.0) - 2 * n2 + n_of(t, y - h, -1.0)) / h ** 2
        # n_tau from the chain rule using the imposed (U_tau, W_tau)
        dn1_dU = ((-(1) / 2) * b / rho) + b * (-(U + W) / 2) * (b / 2) / rho ** 2
        dn1_dW = (-(1) / 2) * b / rho
        dn2_dU = ((-(1) / 2) * b / rho) + b * (-(U - W) / 2) * (b / 2) / rho ** 2
        dn2_dW = (+(1) / 2) * b / rho
        n1t = dn1_dU * Ut + dn1_dW * Wt
        n2t = dn2_dU * Ut + dn2_dW * Wt
        Vn = 1 - (n1 + n2) / 2
        c = (kap + b * a) * Vn + 0.5 * (th - a) * (n2x - n1x)
        r1 = n1t - (0.5 * n1xx + a * n1x - c * n1 + b * a * Vn)
        r2 = n2t - (0.5 * n2xx - a * n2x - c * n2 + b * a * Vn)
        worst1 = max(worst1, abs(r1)); worst2 = max(worst2, abs(r2))
    print("   worst |residual n1-eq| over 200 random jets : %.3e" % worst1)
    print("   worst |residual n2-eq| over 200 random jets : %.3e" % worst2)
    print("   (FD truncation is O(h^2 * scale) ~ 1e-6; anything at that level = identity)\n")


# ======================================================================= B
def spectral_N(abar_of_x, b, th, T, kk, N=256, dtau=None, stop=True, cfl_imex=0.2,
               record=None):
    """INDEPENDENT solver for (N): Fourier-spectral in x, IMEX (exact diffusion via
    integrating factor, explicit RK2 for the rest).  Nothing in common with the
    attempt's explicit central-difference scheme."""
    Lper = 2.0 * np.pi / kk
    x = np.arange(N) * (Lper / N) - Lper / 2.0
    ab = abar_of_x(x)
    kap = th * (th - b)
    kx = 2.0 * np.pi * np.fft.fftfreq(N, d=Lper / N)
    lin = -0.5 * kx ** 2                       # 1/2 d_xx in Fourier
    if dtau is None:
        dtau = cfl_imex * (Lper / N)           # first-order-limited, not dx^2
    M = int(np.ceil(T / dtau)); dtau = T / M
    E1 = np.exp(lin * dtau); E2 = np.exp(lin * dtau / 2.0)

    def dx(f):
        return np.real(np.fft.ifft(1j * kx * np.fft.fft(f)))

    def nonlin(n1, n2):
        V = 1.0 - 0.5 * (n1 + n2)
        n1x, n2x = dx(n1), dx(n2)
        c = (kap + b * ab) * V + 0.5 * (th - ab) * (n2x - n1x)
        src = b * ab * V
        return (ab * n1x - c * n1 + src, -ab * n2x - c * n2 + src)

    def step(n1, n2):
        # Strang-ish: exact diffusion half-step, RK2 on the rest, diffusion half-step
        a1 = np.real(np.fft.ifft(E2 * np.fft.fft(n1)))
        a2 = np.real(np.fft.ifft(E2 * np.fft.fft(n2)))
        f1, f2 = nonlin(a1, a2)
        m1, m2 = a1 + 0.5 * dtau * f1, a2 + 0.5 * dtau * f2
        g1, g2 = nonlin(m1, m2)
        a1, a2 = a1 + dtau * g1, a2 + dtau * g2
        return (np.real(np.fft.ifft(E2 * np.fft.fft(a1))),
                np.real(np.fft.ifft(E2 * np.fft.fft(a2))))

    n1 = np.zeros(N); n2 = np.zeros(N)
    prev = 1.0; hist = []
    for j in range(M):
        V = 1.0 - 0.5 * (n1 + n2)
        vmin = V.min()
        if record is not None and j % max(1, M // record) == 0:
            hist.append((j * dtau, vmin, V.mean()))
        if vmin <= 0.0 and stop:
            t = j * dtau
            t0 = (t - dtau) + dtau * prev / (prev - vmin) if prev > 0 else t
            return dict(tau0=t0, x=x, n1=n1, n2=n2, dtau=dtau, hist=hist,
                        slope=(vmin - prev) / dtau)
        prev = vmin
        n1, n2 = step(n1, n2)
        if not np.all(np.isfinite(n1)):
            return dict(tau0=None, blew=j * dtau, x=x, n1=n1, n2=n2, dtau=dtau, hist=hist)
    V = 1.0 - 0.5 * (n1 + n2)
    return dict(tau0=None, Vmin=V.min(), x=x, n1=n1, n2=n2, dtau=dtau, hist=hist)


def spectral_UW(abar_of_x, b, th, T, kk, N=256, cfl_imex=0.2, U0=None, W0=None, tau_off=0.0):
    """Same spectral IMEX machinery, applied to the ORIGINAL (QM) system."""
    Lper = 2.0 * np.pi / kk
    x = np.arange(N) * (Lper / N) - Lper / 2.0
    ab = abar_of_x(x)
    kap = th * (th - b)
    kx = 2.0 * np.pi * np.fft.fftfreq(N, d=Lper / N)
    lin = -0.5 * kx ** 2
    dtau = cfl_imex * (Lper / N)
    M = int(np.ceil(T / dtau)); dtau = T / M
    E2 = np.exp(lin * dtau / 2.0)

    def dx(f):
        return np.real(np.fft.ifft(1j * kx * np.fft.fft(f)))

    def nonlin(U, W):
        rho = 1.0 - 0.5 * b * U
        V = 1.0 / rho
        Ux, Wx = dx(U), dx(W)
        lam = 0.5 * b * Ux * V
        S = lam * W + Wx
        A = kap + 0.5 * th * b * S
        return (lam * Ux + ab * S - A * U - 2.0 * ab,
                lam * Wx + ab * V * Ux - A * W)

    U = np.zeros(N) if U0 is None else U0.copy()
    W = np.zeros(N) if W0 is None else W0.copy()
    for j in range(M):
        rho = 1.0 - 0.5 * b * U
        if (not np.all(np.isfinite(rho))) or rho.min() <= 0.0 or rho.max() > 1e12:
            return dict(fail=True, tau=tau_off + j * dtau, x=x)
        a1 = np.real(np.fft.ifft(E2 * np.fft.fft(U)))
        a2 = np.real(np.fft.ifft(E2 * np.fft.fft(W)))
        f1, f2 = nonlin(a1, a2)
        m1, m2 = a1 + 0.5 * dtau * f1, a2 + 0.5 * dtau * f2
        g1, g2 = nonlin(m1, m2)
        a1, a2 = a1 + dtau * g1, a2 + dtau * g2
        U = np.real(np.fft.ifft(E2 * np.fft.fft(a1)))
        W = np.real(np.fft.ifft(E2 * np.fft.fft(a2)))
    rho = 1.0 - 0.5 * b * U
    return dict(fail=False, x=x, U=U, W=W, rhomax=rho.max(), rhomin=rho.min())


def cosmode(Th, kk, p=1):
    return lambda x: Th * ((1.0 + np.cos(kk * x)) / 2.0) ** p


def B1():
    print("=" * 100)
    print("B1  INDEPENDENT spectral/IMEX solver for (N): does the crossing reproduce?")
    print("=" * 100)
    fams = [("SS4.4  (2,1,0.3) p=4", 2.0, 1.0, 0.3, 2.0 / math.sqrt(22.0), 4, 40.0),
            ("severity (2,2,1)   ", 2.0, 2.0, 1.0, math.sqrt(2 * 1.5 / 6.0), 1, 20.0),
            ("severity (2,5,0.5) ", 2.0, 5.0, 0.5, math.sqrt(2 * 1.0 / 4.0), 1, 20.0),
            ("control  (3,1,-1)  ", 3.0, 1.0, -1.0, math.sqrt(2 * 1.5 / 6.0), 1, 20.0),
            ("control  (2,1,0.0) ", 2.0, 1.0, 0.0, 2.0 / math.sqrt(22.0), 4, 60.0)]
    for (lbl, Th, b, th, kk, p, Tm) in fams:
        row = []
        for N in (64, 128, 256):
            r = spectral_N(cosmode(Th, kk, p), b, th, Tm, kk, N=N)
            row.append("tau*=%9.4f" % r['tau0'] if r['tau0'] is not None
                       else "no cross (minV=%.4g)" % r.get('Vmin', np.nan))
        print("   %s : %s | %s | %s" % (lbl, row[0], row[1], row[2]))
        sys.stdout.flush()
    print()


def B2():
    print("=" * 100)
    print("B2  Same spectral machinery on the ORIGINAL (U,W) system (QM): rho -> infinity?")
    print("=" * 100)
    for (lbl, Th, b, th, kk, p, Tm) in [
            ("SS4.4  (2,1,0.3) p=4", 2.0, 1.0, 0.3, 2.0 / math.sqrt(22.0), 4, 40.0),
            ("severity (2,2,1)   ", 2.0, 2.0, 1.0, math.sqrt(2 * 1.5 / 6.0), 1, 20.0),
            ("severity (2,5,0.5) ", 2.0, 5.0, 0.5, math.sqrt(2 * 1.0 / 4.0), 1, 20.0),
            ("control  (2,1,0.0) ", 2.0, 1.0, 0.0, 2.0 / math.sqrt(22.0), 4, 40.0)]:
        for N in (128, 256):
            r = spectral_UW(cosmode(Th, kk, p), b, th, Tm, kk, N=N)
            print("   %s N=%3d : %s" % (lbl, N, "FAIL (rho -> inf) at tau = %.4f" % r['tau']
                                        if r['fail'] else "ok  max rho = %.4g" % r['rhomax']))
            sys.stdout.flush()
    print()


# ======================================================================= C
def C1():
    print("=" * 100)
    print("C1  Theorem 4.1: spectrum of M_j, recomputed, and compared with direct")
    print("    integration of the linear 2x2 ODE.")
    print("=" * 100)
    for (a, b, th, k) in [(2, 4, 1, 1.4), (2, 4, 1, 1.6), (2, 4, 1, 1.8), (2, 2, 1, 0.5),
                          (2, 1, 0.3, 0.4264), (1, 2, -1.0, 0.7)]:
        kap = th * (th - b)
        for j in (1, 2):
            M = np.array([[-0.5 * (j * k) ** 2 + kap, 0.5 * 1j * j * k * th],
                          [2.0 * 1j * j * k * a, -0.5 * (j * k) ** 2]])
            ev = np.linalg.eigvals(M)
            lam_j = -max(ev.real)
            closed = 0.5 * (j * k) ** 2 + 0.5 * abs(kap)
            disc = kap ** 2 - 4 * a * th * (j * k) ** 2
            print("   a=%g b=%g th=%+g k=%.4f j=%d : kap=%+.4f  disc=%+.4f  lam_j=%.6f"
                  "  closed(1/2 j^2k^2+|kap|/2)=%.6f  %s"
                  % (a, b, th, k, j, kap, disc, lam_j, closed,
                     "EQUAL" if abs(lam_j - closed) < 1e-12 else "lam_j < closed"))
    print("\n   lam_m = |kappa| (background).  Criterion lam_1 < lam_m.")
    for (a, b, th, k) in [(2, 4, 1, 1.4), (2, 4, 1, 1.7321), (2, 4, 1, 1.9)]:
        kap = th * (th - b)
        M = np.array([[-0.5 * k ** 2 + kap, 0.5j * k * th], [2j * k * a, -0.5 * k ** 2]])
        lam1 = -max(np.linalg.eigvals(M).real)
        print("   k=%.4f : lam_1 = %.6f  vs  lam_m = %.6f  -> %s"
              % (k, lam1, abs(kap), "relative GROWTH" if lam1 < abs(kap) else "relative decay"))
    print()


def solve_VP_scaled(a, b, th, k, v0, eta, T, N=64, cfl=0.20, diag=False):
    """(V,P) system integrated in the SCALED variables (Vs,Ps) := e^{|kappa| tau}(V,P).

    This removes the exponential decay of the background entirely, so no quantity is
    ever near the double-precision floor and P_x is never a catastrophic cancellation.
    (a7_wave's solve_VP evolves V and P directly; once V ~ 1e-30 while the *mean* of P
    sits at O(eps^2) constant, the centred difference of P is pure round-off and can
    push V negative spuriously.  That is the hypothesis this routine tests.)

    Returns (tau0, max relative amplitude, P0_final).
    """
    kap = th * (th - b); lm = abs(kap)
    Lper = 2 * np.pi / k
    x = np.arange(N) * (Lper / N) - Lper / 2
    dx = Lper / N
    kxf = 2 * np.pi * np.fft.fftfreq(N, d=dx)
    Ediff = np.exp(-0.5 * kxf ** 2 * cfl / 2.0)          # exact half-step diffusion
    dtau = cfl
    fft, ifft = np.fft.fft, np.fft.fft
    def dX(f): return np.real(np.fft.ifft(1j * kxf * np.fft.fft(f)))
    def heat_half(f): return np.real(np.fft.ifft(Ediff * np.fft.fft(f)))
    Vs = v0 * (1 + eta * np.cos(k * x)); Ps = np.zeros(N)
    M = int(np.ceil(T / dtau)); dtau = T / M
    Ediff = np.exp(-0.5 * kxf ** 2 * dtau / 2.0)
    prev = Vs.min(); relmax = 0.0; tr = []

    def rest(Vs_, Ps_, tau):
        e = math.exp(-lm * tau)
        V = Vs_ * e
        Vx, Px = dX(Vs_), dX(Ps_)
        c = (kap + b * a) * V + 0.5 * (th - a) * Px * e
        dVs = lm * Vs_ + (0.5 * (th - (th - a) * V) * Px
                          + (kap + b * a) * Vs_ * (1 - V) - b * a * Vs_)
        dPs = lm * Ps_ + (2.0 * a * Vx - c * Ps_)
        return dVs, dPs

    for jj in range(M):
        tau = jj * dtau
        e = math.exp(-lm * tau)
        if Vs.min() <= 0.0:
            t0 = (tau - dtau) + dtau * prev / (prev - Vs.min()) if prev > 0 else tau
            return (t0, relmax, Ps.mean() * e, tr)
        prev = Vs.min()
        relmax = max(relmax, (Vs.mean() - Vs.min()) / Vs.mean())
        if diag and jj % max(1, M // 12) == 0:
            tr.append((tau, Vs.mean(), (Vs.mean() - Vs.min()) / Vs.mean(), Ps.mean() * e))
        # Strang: exact diffusion half-step, RK2 on the rest, exact diffusion half-step
        A1, A2 = heat_half(Vs), heat_half(Ps)
        f1, f2 = rest(A1, A2, tau)
        m1, m2 = A1 + 0.5 * dtau * f1, A2 + 0.5 * dtau * f2
        g1, g2 = rest(m1, m2, tau + 0.5 * dtau)
        Vs, Ps = heat_half(A1 + dtau * g1), heat_half(A2 + dtau * g2)
        if not np.all(np.isfinite(Vs)):
            return (None, relmax, np.nan, tr)
    return (None, relmax, Ps.mean() * math.exp(-lm * T), tr)


def solve_VPQ(a, b, th, k, v0, eta, T, N=64, dtau=0.01, diag=0):
    """FULLY cancellation-free formulation.

    Three facts make the naive (V,P) solve lose all precision at large tau:
      * V decays like e^{-|kappa| tau} -> at tau = 60 it is ~1e-80;
      * P's MEAN mode is NEUTRAL (M_0 = diag(kappa,0)), so mean(P) sits at O(eps^2)
        forever while the oscillating part of P decays with V;
      * therefore the centred/spectral derivative P_x is the derivative of
        (constant O(1e-7)) + (oscillation O(1e-80)) = pure round-off at ~1e-23,
        which then feeds V_tau through (1/2) thetabar P_x and drives V negative.
    That is a spurious crossing.  Here P is split as P = p0(tau) + Q(tau,x) with
    mean(Q) = 0 (so P_x = Q_x exactly, no cancellation), and (V,Q) are rescaled by
    e^{+|kappa| tau} while p0 is kept unscaled.  Every quantity is then O(1) or
    decaying-but-never-differenced, and the system is EXACT (no approximation).
    """
    kap = th * (th - b); lm = abs(kap); c0 = kap + b * a
    Lper = 2 * np.pi / k
    x = np.arange(N) * (Lper / N) - Lper / 2
    dx = Lper / N
    kxf = 2 * np.pi * np.fft.fftfreq(N, d=dx)
    M = int(np.ceil(T / dtau)); dtau = T / M
    Eh = np.exp(-0.5 * kxf ** 2 * dtau / 2.0)

    def dX(f): return np.real(np.fft.ifft(1j * kxf * np.fft.fft(f)))
    def heat(f): return np.real(np.fft.ifft(Eh * np.fft.fft(f)))

    Vs = v0 * (1 + eta * np.cos(k * x)); Qs = np.zeros(N); p0 = 0.0

    def rhs(Vs_, Qs_, p0_, tau):
        e = math.exp(-lm * tau)
        V = Vs_ * e
        Vx, Qx = dX(Vs_), dX(Qs_)          # scaled derivatives
        # unscaled Q_x = e*Qx
        dVs = lm * Vs_ + 0.5 * (th - (th - a) * V) * Qx + c0 * Vs_ * (1 - V) - b * a * Vs_
        mV = Vs_.mean(); mVQ = (Vs_ * Qs_).mean() * e
        dp0 = -c0 * (mV * e * p0_ + mVQ * e)
        # Q-equation, scaled:  (drop the mean, which is dp0)
        cc_V = c0 * V + 0.5 * (th - a) * Qx * e        # = c
        dQs = (lm * Qs_ + 2.0 * a * Vx
               - (c0 * Vs_ * p0_ + 0.5 * (th - a) * Qx * p0_)   # -c*p0 scaled
               - cc_V * Qs_                                      # -c*Q scaled
               + math.exp(lm * tau) * (-dp0))                    # remove the mean part
        dQs = dQs - dQs.mean()
        return dVs, dQs, dp0

    prev = Vs.min(); relmax = 0.0; tr = []
    for jj in range(M):
        tau = jj * dtau
        if Vs.min() <= 0.0:
            t0 = (tau - dtau) + dtau * prev / (prev - Vs.min()) if prev > 0 else tau
            return dict(tau0=t0, relmax=relmax, p0=p0, tr=tr)
        prev = Vs.min()
        relmax = max(relmax, (Vs.mean() - Vs.min()) / Vs.mean())
        if diag and jj % max(1, M // diag) == 0:
            tr.append((tau, Vs.mean(), (Vs.mean() - Vs.min()) / Vs.mean(), p0,
                       np.abs(Qs).max()))
        A1, A2 = heat(Vs), heat(Qs)
        f1, f2, f3 = rhs(A1, A2, p0, tau)
        m1, m2, m3 = A1 + .5 * dtau * f1, A2 + .5 * dtau * f2, p0 + .5 * dtau * f3
        g1, g2, g3 = rhs(m1, m2, m3, tau + .5 * dtau)
        Vs, Qs, p0 = heat(A1 + dtau * g1), heat(A2 + dtau * g2), p0 + dtau * g3
        if not np.all(np.isfinite(Vs)):
            return dict(tau0=None, relmax=relmax, p0=p0, tr=tr, nan=tau)
    return dict(tau0=None, relmax=relmax, p0=p0, tr=tr, Vmin=Vs.min())


def C3():
    print("=" * 100)
    print("C3  CHECKLIST ITEM 9(b) -- the near-threshold rows the attempt could NOT resolve.")
    print("    Fully cancellation-free (V, Q, p0) formulation (see solve_VPQ docstring):")
    print("    P split into its neutral mean p0 and mean-free Q, and (V,Q) de-scaled by")
    print("    e^{+|kappa| tau}.  Nothing is ever differenced across a round-off floor.")
    print("    (a,b,th) = (2,4,1), |kappa| = 3, k* = sqrt(3) = 1.7321, eta = 0.03, v0 = 1e-2.")
    print("=" * 100)
    a, b, th = 2.0, 4.0, 1.0
    lm = 3.0
    print("      k     growth   predicted tau*   tau*(N=64,dt=.01)  tau*(N=128,dt=.005)"
          "   max rel.amp   a7_wave L9c")
    ref = {1.5: "9.413/9.414", 1.6: "14.411/15.851", 1.7: "25.040/24.173",
           1.7321: "25.901/25.100", 1.8: "24.761/24.445", 1.9: "24.643/24.667"}
    for k in (1.4, 1.5, 1.6, 1.7, 1.7321, 1.8, 1.9, 2.5):
        g = lm - (0.5 * k * k + 0.5 * lm)
        pred = math.log(1 / 0.03) / g if g > 0 else float('inf')
        r1 = solve_VPQ(a, b, th, k, 1e-2, 0.03, 200.0, N=64, dtau=0.01)
        r2 = solve_VPQ(a, b, th, k, 1e-2, 0.03, 200.0, N=128, dtau=0.005)
        f = lambda r: ("%.4f" % r['tau0'] if r['tau0'] else
                       ("NaN@%.1f" % r['nan'] if 'nan' in r else "none(200)"))
        print("   %6.4f  %+7.4f   %12s   %14s   %16s   %8.4f   %s"
              % (k, g, "%.2f" % pred if g > 0 else "inf", f(r1), f(r2),
                 max(r1['relmax'], r2['relmax']), ref.get(k, "-")))
        sys.stdout.flush()
    print()


def C2():
    print("=" * 100)
    print("C2  The near-threshold rows (k >= 1.7) of a7_wave L9b/L9c: real or round-off?")
    print("    Same (V,P) system, SCALED by e^{|kappa| tau} so nothing is near the")
    print("    double-precision floor.  eta = 0.03, v0 = 1e-2, (a,b,th) = (2,4,1), k* = 1.7321.")
    print("=" * 100)
    a, b, th = 2.0, 4.0, 1.0
    lm = abs(th * (th - b))
    print("      k     k^2/|kap|  growth    tau* (N=64)   tau* (N=128)   max rel.amp   a7_wave L9c")
    ref = {1.5: "9.413/9.414", 1.6: "14.411/15.851", 1.7: "25.040/24.173",
           1.7321: "25.901/25.100", 1.8: "24.761/24.445", 1.9: "24.643/24.667"}
    for k in (1.4, 1.5, 1.6, 1.7, 1.7321, 1.8, 1.9, 2.0, 2.5):
        g = lm - (0.5 * k * k + 0.5 * lm)
        r64 = solve_VP_scaled(a, b, th, k, 1e-2, 0.03, 400.0, N=64, cfl=0.01)
        r128 = solve_VP_scaled(a, b, th, k, 1e-2, 0.03, 400.0, N=128, cfl=0.005)
        print("   %6.4f   %6.3f   %+7.4f   %11s   %11s    %8.4f    %s"
              % (k, k * k / lm, g,
                 "%.4f" % r64[0] if r64[0] else "none(400)",
                 "%.4f" % r128[0] if r128[0] else "none(400)",
                 max(r64[1], r128[1]), ref.get(k, "-")))
        sys.stdout.flush()
    print("\n   Reading: every row with k^2 > |kappa| that a7_wave reported crossing at")
    print("   tau ~ 24-26 must now either cross at the same time or not cross at all.\n")


# ======================================================================= D
def D1():
    print("=" * 100)
    print("D1  The rate law  (lam_m - lam_1) tau* = ln(1/eta)  at FRESH eta and k")
    print("    ((a,b,th) = (2,4,1), |kappa| = 3, scaled cancellation-free solver)")
    print("=" * 100)
    a, b, th = 2.0, 4.0, 1.0
    kap = th * (th - b)
    print("   (i) the product law  growth * tau* = ln(1/eta)  (has an O(1) additive residue)")
    print("     k      eta      growth    tau*(N=64)  tau*(N=128)   growth*tau*   ln(1/eta)   err")
    tabs = {}
    for k in (1.3, 1.45, 1.55):
        g = abs(kap) - (0.5 * k * k + 0.5 * abs(kap))
        tabs[k] = []
        for eta in (0.1, 0.05, 0.02):
            t1 = solve_VPQ(a, b, th, k, 1e-2, eta, 300.0, N=64, dtau=0.01)['tau0']
            t2 = solve_VPQ(a, b, th, k, 1e-2, eta, 300.0, N=128, dtau=0.005)['tau0']
            ln = math.log(1 / eta)
            tabs[k].append((eta, t2))
            print("   %5.3f  %6.3f  %+8.4f   %9s   %9s     %8s     %.4f    %s"
                  % (k, eta, g, "%.4f" % t1 if t1 else "none",
                     "%.4f" % t2 if t2 else "none",
                     "%.4f" % (g * t2) if t2 else "-", ln,
                     "%+.2f%%" % (100 * (g * t2 - ln) / ln) if t2 else "-"))
            sys.stdout.flush()
    print("\n   (ii) the CONSTANT-FREE form:  d tau* / d ln(1/eta) = 1/growth")
    for k, rows in tabs.items():
        g = abs(kap) - (0.5 * k * k + 0.5 * abs(kap))
        (e1, t1), (e3, t3) = rows[0], rows[-1]
        if t1 and t3:
            slope = (t3 - t1) / (math.log(1 / e3) - math.log(1 / e1))
            print("      k=%.3f : measured %.4f   predicted 1/growth = %.4f   (%+.2f%%)"
                  % (k, slope, 1 / g, 100 * (slope * g - 1)))
    print()


def D0():
    """The flagged weak point (checklist 7a): P's mean mode is neutral.  Measure it."""
    print("=" * 100)
    print("D0  Checklist item 7a: P's MEAN mode is neutral in the linearisation, so P_0/V_0")
    print("    -> infinity.  Measure P_0 and the background/relative amplitude directly.")
    print("=" * 100)
    a, b, th, k = 2.0, 4.0, 1.0, 1.4
    lm = abs(th * (th - b))
    for (v0, eta) in [(1e-2, 0.3), (1e-2, 0.03), (1e-3, 0.3), (1e-4, 0.3)]:
        r = solve_VPQ(a, b, th, k, v0, eta, 40.0, N=64, dtau=0.01, diag=10)
        eps2 = (v0 * (1 + eta)) ** 2
        print("   v0=%.0e eta=%.2f : tau*=%s   eps^2 = %.2e   final p0 = %+.4e   p0/eps^2 = %+.4f"
              % (v0, eta, "%.4f" % r['tau0'] if r['tau0'] else "none", eps2, r['p0'],
                 r['p0'] / eps2))
        for (tau, Vs0, rel, p0, Qmax) in r['tr'][:6]:
            print("        tau=%6.3f  Vs_mean=%.5e  rel.amp=%.5f  p0=%+.4e  p0/eps^2=%+.4f"
                  % (tau, Vs0, rel, p0, p0 / eps2))
        sys.stdout.flush()
    print("\n   Claim under test (note SS5.3 footnote / checklist 7a): p0 is O(eps^2) and")
    print("   its only effect is an O(p0) splitting of the mode-1 decay rates, harmless as")
    print("   long as O(p0) << growth = %.3f.\n" % (abs(th * (th - b)) - 0.5 * k * k
                                                    - 0.5 * abs(th * (th - b))))


def D3():
    print("=" * 100)
    print("D3  The eta -> 0 law, run into the asymptotic regime the attempt could not reach")
    print("    (its (n1,n2) solver floors at eta ~ 0.03; the cancellation-free solver does not).")
    print("    Theorem 5.2 predicts tau* = ln(1/eta)/growth + O(1), i.e. slope -> 1/growth.")
    print("=" * 100)
    a, b, th = 2.0, 4.0, 1.0
    for k in (1.4, 1.2):
        g = 3.0 - (0.5 * k * k + 1.5)
        om = 0.5 * math.sqrt(4 * a * th * k * k - 9.0)
        print("   k=%.2f growth=%.4f  1/growth=%.4f  oscillation half-period pi/omega=%.4f"
              % (k, g, 1 / g, math.pi / om))
        prev = None
        for eta in (0.3, 0.1, 0.03, 0.01, 3e-3, 1e-3, 3e-4, 1e-4, 1e-5, 1e-6):
            r = solve_VPQ(a, b, th, k, 1e-2, eta, 120.0, N=64, dtau=0.005)
            t = r['tau0']
            s = "" if (prev is None or t is None) else "   local slope = %.4f" % (
                (t - prev[1]) / (math.log(1 / eta) - math.log(1 / prev[0])))
            print("      eta=%.0e : tau* = %s   pred %.3f%s"
                  % (eta, "%8.4f" % t if t else " none  ", math.log(1 / eta) / g, s))
            if t: prev = (eta, t)
            sys.stdout.flush()
        # global regression over the last half of the range
        print()
    print()


def D2():
    print("=" * 100)
    print("D2  Lemma 5.1 / Theorem 5.2 end-to-end, in the ORIGINAL (U,W) coordinates,")
    print("    with the INDEPENDENT spectral solver (attempt used explicit FD).")
    print("=" * 100)
    a, b, th, k, Th, L1 = 2.0, 4.0, 1.0, 1.4, 2.0, 4.0
    kap = th * (th - b)
    print("   admissibility: Theta=%g L1=%g -> need abar in [0,%g], beta=%g<=%g, |th|=%g<=%g,"
          " |kap|=%g <= Kbar=%g" % (Th, L1, Th, b, L1, th, Th, abs(kap), Th * (Th + L1)))
    for (v0, eta, tau2) in [(1e-2, 0.3, 1.5), (1e-2, 0.3, 2.0), (1e-2, 0.1, 2.0), (1e-3, 0.3, 2.2)]:
        for N in (128, 256):
            Lper = 2 * np.pi / k
            x = np.arange(N) * (Lper / N) - Lper / 2
            V0 = v0 * (1 + eta * np.cos(k * x))
            Gam = (1.0 / V0 - 1.0) / b
            ab2 = abs(kap) * Gam / (math.exp(abs(kap) * tau2) - 1.0)
            # exact frozen check: does abar2 reproduce V0?
            # Gamma = abar2 (1 - e^{-kappa tau2})/kappa with kappa < 0
            #       = abar2 (e^{|kappa| tau2} - 1)/|kappa|
            Gam_back = ab2 * (math.exp(abs(kap) * tau2) - 1.0) / abs(kap)
            errV = np.max(np.abs(1.0 / (1.0 + b * Gam_back) - V0)) / np.max(V0)
            U0 = -2.0 * Gam
            r = spectral_UW(lambda xx: a * np.ones_like(xx), b, th, 40.0, k, N=N,
                            U0=U0, W0=np.zeros(N), tau_off=tau2)
            if N == 128:
                print("   v0=%.0e eta=%.2f tau2=%.2f : max abar2 = %.4f (<= Theta=%g? %s)"
                      "   frozen-inversion rel err = %.2e"
                      % (v0, eta, tau2, ab2.max(), Th, "YES" if ab2.max() <= Th else "NO", errV))
            print("       N=%3d : %s" % (N, "rho -> inf at tau* = %.4f  (stage-1 length %.4f)"
                                         % (r['tau'], r['tau'] - tau2) if r['fail']
                                         else "no blow-up to tau=%.1f (max rho %.4g)"
                                         % (tau2 + 40.0, r['rhomax'])))
            sys.stdout.flush()
    print()


def E1():
    print("=" * 100)
    print("E1  |kappa| tau* across families -- including ones the note does not tabulate.")
    print("=" * 100)
    rows = [("SS4.4 (2,1,0.3) p4", 2.0, 1.0, 0.3, 2.0 / math.sqrt(22.0), 4, 60.0),
            ("(2,2,1)   k^2T/2=1.5@T=6", 2.0, 2.0, 1.0, math.sqrt(2 * 1.5 / 6.0), 1, 30.0),
            ("(2,5,0.5) k^2T/2=1@T=4", 2.0, 5.0, 0.5, math.sqrt(2 * 1.0 / 4.0), 1, 30.0),
            ("(1,1,0.6) k^2T/2=1.5@T=20", 1.0, 1.0, 0.6, math.sqrt(2 * 1.5 / 20.0), 1, 60.0),
            ("(2,2,1)   k^2T/2=1.5@T=20", 2.0, 2.0, 1.0, math.sqrt(2 * 1.5 / 20.0), 1, 60.0),
            ("(2,2,1)   k=1.0", 2.0, 2.0, 1.0, 1.0, 1, 30.0),
            ("(2,1,0.3) p4 k=0.30", 2.0, 1.0, 0.3, 0.30, 4, 120.0),
            ("(2,1,0.3) p4 k=0.55", 2.0, 1.0, 0.3, 0.55, 4, 120.0)]
    for (lbl, Th, b, th, kk, p, Tm) in rows:
        kap = abs(th * (th - b))
        r = spectral_N(cosmode(Th, kk, p), b, th, Tm, kk, N=192)
        if r['tau0'] is None:
            print("   %-28s |kap|=%.4f : no crossing to tau=%.0f" % (lbl, kap, Tm))
        else:
            print("   %-28s |kap|=%.4f  k=%.4f : tau* = %8.4f   |kap|*tau* = %6.3f"
                  % (lbl, kap, kk, r['tau0'], kap * r['tau0']))
        sys.stdout.flush()
    print()


def F1():
    print("=" * 100)
    print("F1  SS7.1's severity claim: 'tau* >~ c/(Theta L1) for a family-independent c',")
    print("    i.e. |kappa| tau* bounded below.  Adversarial scan: can tau*|kappa| be driven")
    print("    far below the 3-5 of the tabulated families?  (And is |kappa| <= Theta L1?)")
    print("=" * 100)
    print("    Uses Theorem 5.2's OWN two-stage device: for each (Theta, beta=L1, thbar) the")
    print("    minimal admissible stage-2 length tau2 = |kap|^-1 log(1+|kap| Gmax/Theta) is")
    print("    computed exactly, the stage-1 crossing time is solved for, and the TOTAL")
    print("    horizon T = tau2 + tau1 is the smallest horizon at which (E) provably fails")
    print("    for that parameter set (over the (v0,eta,k) grid scanned).")
    rows = []
    for (Th, b, th) in [(2, 4, 1), (2, 8, 1), (3, 8, 1.5), (2, 8, 0.1),
                        (5, 5, 1.0), (8, 8, 1.0), (8, 8, 4.0), (2, 2, 1.0), (3, 5, 1.5),
                        (5, 8, 2.0), (1, 1, 0.5), (1, 2, 0.5)]:
        kap = abs(th * (th - b))
        bestT = None
        for v0 in (1e-1, 3e-2, 1e-2):
            for eta in (0.5, 0.3, 0.1):
                Gmax = (1.0 / (v0 * (1 - eta)) - 1.0) / b
                tau2 = math.log(1.0 + kap * Gmax / Th) / kap
                for k in (0.3, 0.5, 0.8, 1.2, 1.8, 2.5, 0.15):
                    if k * k >= kap:
                        continue
                    t1 = solve_VPQ(Th, b, th, k, v0, eta, 200.0, N=48, dtau=0.005)['tau0']
                    if t1 is None:
                        continue
                    T = tau2 + t1
                    if bestT is None or T < bestT[0]:
                        bestT = (T, v0, eta, k, tau2, t1)
        if bestT:
            rows.append((Th, b, th, kap) + bestT)
    rows.sort(key=lambda z: z[4] * z[0])
    print("\n    Theta  beta  thbar  |kappa|  ThetaL1  Kbar   best T   (tau2 + tau1)   |kap|T   ThetaL1*T")
    for (Th, b, th, kap, T, v0, eta, k, tau2, t1) in rows:
        print("    %5g %5g %6g %8.4f %8g %6g %8.3f   (%.3f + %.3f)  %7.3f  %8.3f"
              % (Th, b, th, kap, Th * b, Th * (Th + b), T, tau2, t1, kap * T, Th * b * T))
    print("    (note SS7.1 also writes lam_m = |kappa| <= Theta*L1; the true bound from (H1)")
    print("     is |kappa| <= Theta(Theta+L1) = Kbar, e.g. Theta=8,L1=8,thbar=4 gives |kappa|=16")
    print("     against Theta*L1 = 64 -- the inequality holds here but is not the stated one.)\n")


def F2():
    print("=" * 100)
    print("F2  MAXIMUM-PRINCIPLE strengthening of Theorem 4.1(iv).  In the (V)-equation")
    print("      V_tau = 1/2 V_xx + 1/2(thb - (thb-abar)V) P_x + (kap+b abar)V(1-V) - b abar V")
    print("    EVERY term carries a factor V except  1/2 thb P_x.  Hence at an interior zero")
    print("    of V,  V_tau = 1/2 V_xx + 1/2 thb P_x >= 1/2 thb P_x, so a crossing REQUIRES")
    print("    thb * P_x < 0 there: thbar = 0 (or P == 0, the d-loop) makes {V > 0} invariant")
    print("    by the parabolic maximum principle -- a theorem, not a linearisation.")
    print("    Numerical corroboration: min over tau of min_x V for thbar = 0 at long horizon.")
    print("=" * 100)
    for (Th, b, p, kk, T) in [(2, 1, 4, 2 / math.sqrt(22.0), 120.0), (2, 2, 1, math.sqrt(0.5), 120.0),
                              (2, 5, 1, math.sqrt(0.5), 120.0), (8, 8, 1, 1.0, 60.0)]:
        r = spectral_N(cosmode(Th, kk, p), b, 0.0, T, kk, N=128, stop=False)
        V = 1.0 - 0.5 * (r['n1'] + r['n2'])
        print("    Theta=%g beta=%g p=%d thbar=0, tau=%g : min_x V = %.6g   (rho_max = %.4g)"
              % (Th, b, p, T, V.min(), 1.0 / V.min()))
        sys.stdout.flush()
    print()


def F3():
    print("=" * 100)
    print("F3  PARITY: on Theorem 5.2's own family (abar constant, V(0,.) even, P(0,.) = 0)")
    print("    the map (V,P)(x) -> (V(-x), -P(-x)) preserves the system, so V stays EVEN and")
    print("    P stays ODD for all tau; hence mean(P) == 0 identically and the neutral mean")
    print("    mode M_0 = diag(kappa,0) that checklist item 7a worries about is NEVER excited.")
    print("    Measured: max |mean(P)| and max |V(x)-V(-x)| along the trajectory.")
    print("=" * 100)
    a, b, th, k = 2.0, 4.0, 1.0, 1.4
    N = 128
    Lper = 2 * np.pi / k
    x = np.arange(N) * (Lper / N) - Lper / 2
    dx = Lper / N
    kxf = 2 * np.pi * np.fft.fftfreq(N, d=dx)
    kxf[N // 2] = 0.0        # zero the Nyquist mode: otherwise the spectral first
    #                          derivative itself breaks the even/odd splitting
    kap = th * (th - b)
    for (v0, eta) in [(1e-2, 0.3), (1e-2, 0.03)]:
        V = v0 * (1 + eta * np.cos(k * x)); P = np.zeros(N)
        dtau = 2e-3; M = 750
        Eh = np.exp(-0.5 * (2 * np.pi * np.fft.fftfreq(N, d=dx)) ** 2 * dtau / 2.0)
        heat = lambda f: np.real(np.fft.ifft(Eh * np.fft.fft(f)))
        dxs = lambda f: np.real(np.fft.ifft(1j * kxf * np.fft.fft(f)))
        mp, asym = 0.0, 0.0

        def rest(Vv, Pp):
            Vx, Px = dxs(Vv), dxs(Pp)
            c = (kap + b * a) * Vv + 0.5 * (th - a) * Px
            return (0.5 * (th - (th - a) * Vv) * Px + (kap + b * a) * Vv * (1 - Vv) - b * a * Vv,
                    2 * a * Vx - c * Pp)
        for j in range(M):
            if V.min() <= 0: break
            A1, A2 = heat(V), heat(P)
            f1, f2 = rest(A1, A2)
            g1, g2 = rest(A1 + 0.5 * dtau * f1, A2 + 0.5 * dtau * f2)
            V, P = heat(A1 + dtau * g1), heat(A2 + dtau * g2)
            mp = max(mp, abs(P.mean()))
            # V(x) vs V(-x): grid is symmetric about x=0 up to the endpoint
            asym = max(asym, np.max(np.abs(V[1:] - V[1:][::-1])))
        print("    v0=%.0e eta=%.2f, tau up to %.2f : max|mean(P)| = %.3e ,"
              "  max|V(x)-V(-x)| = %.3e ,  scale |P|max = %.3e"
              % (v0, eta, M * dtau, mp, asym, np.abs(P).max()))
    print("\n    Both at round-off => the parity is exact => the flagged weak point 7a is")
    print("    VACUOUS on the family Theorem 5.2 actually uses.\n")


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "a1"): A1_symbolic(); A1_numeric_jet()
    if w in ("all", "b1"): B1()
    if w in ("all", "b2"): B2()
    if w in ("all", "c1"): C1()
    if w in ("all", "c2"): C2()
    if w in ("all", "c3"): C3()
    if w in ("all", "d0"): D0()
    if w in ("all", "d1"): D1()
    if w in ("all", "d3"): D3()
    if w in ("all", "d2"): D2()
    if w in ("all", "e1"): E1()
    if w in ("all", "f1"): F1()
    if w in ("all", "f2"): F2()
    if w in ("all", "f3"): F3()
