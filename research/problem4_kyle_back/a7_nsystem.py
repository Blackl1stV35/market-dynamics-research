"""
Attempt 7 -- the (n1, n2) NORMALISED SYSTEM, and what it says about (E).

Attempt 6's Markov form of the Riccati system (Q) (tau = T-t, x = B_t):

    U_tau = 1/2 U_xx + lam U_x + abar S - A U - 2 abar
    W_tau = 1/2 W_xx + lam W_x + abar V U_x - A W
    rho = 1 - beta U / 2,  V = 1/rho,  lam = beta U_x V / 2,  S = lam W + W_x,
    A = kappa + thetabar beta S / 2,  kappa = thetabar (thetabar - beta).

Attempt 7 change of variables (beta, thetabar constant in x; abar = abar(x)):

    n^i := beta g^i / rho,   g^1 = -(U+W)/2, g^2 = -(U-W)/2   (attempt 6 Thm 2.3)
    <=>  V = 1 - (n1+n2)/2,   beta m = n2 - n1  where m := W/rho,
         rho = 1/V,  U = -2(1-V)/(beta V),  W = (n2-n1)/(beta V),  S = m_x / V.

The system becomes (derivation in notes/.../attempt7_blowup.md SS2):

    n^i_tau = 1/2 n^i_xx + eps_i abar n^i_x - c n^i + beta abar V,   n^i(0,.) = 0
    c := (kappa + beta abar) V + (thetabar - abar) (n2_x - n1_x) / 2,
    eps_1 = +1, eps_2 = -1.

Everything in it is BOUNDED on the invariant triangle {n^i >= 0, n1+n2 <= 2}:
  n^i >= 0   <=>  rho >= 1 and |W| <= |U|          (attempt 6 Thm 2.3 (iii),(iv))
  n1+n2 <= 2 <=>  V >= 0                            (i.e. the field exists)
so blow-up of the decoupling field is EXACTLY  V = 1 - (n1+n2)/2  reaching 0,
and the n-system runs straight through it.

Experiments
  E1  equivalence: n-solver vs a direct (U,W) solver, several families, two grids
  E2  the attempt-6 SS4.4 blow-up family in n-coordinates: does V reach 0, and how?
  E3  refinement study of tau* and of the crossing slope dV/dtau at V=0
  E4  severity scan / the two controls (d-loop analogue, thetabar = 0)
  E5  the local structure at the crossing: profiles of V, m, m_x, S near tau*
"""
import numpy as np
import math
import sys


# ------------------------------------------------------------------ periodic FD
def _ops(dx):
    dX = lambda f: (np.roll(f, -1) - np.roll(f, 1)) / (2.0 * dx)
    dXX = lambda f: (np.roll(f, -1) - 2.0 * f + np.roll(f, 1)) / (dx * dx)
    return dX, dXX


def grid(kk, N):
    Lper = 2.0 * np.pi / kk
    x = np.arange(N) * (Lper / N) - Lper / 2.0
    return x, Lper / N


def solve_n(abar_of_x, L1, thb, T, kk, N=256, cfl=0.15, trace_dtau=0.0, stop_at_zero=True):
    """Solve the n-system.  Returns dict; 'tau0' = first time min V <= 0 (None if never)."""
    x, dx = grid(kk, N)
    ab = abar_of_x(x)
    kap = thb * (thb - L1)
    dtau = cfl * dx * dx
    M = int(np.ceil(T / dtau)); dtau = T / M
    dX, dXX = _ops(dx)
    n1 = np.zeros(N); n2 = np.zeros(N)
    tau0 = None; Vmin_hist = []; trace = []
    Smin, Smax = np.inf, -np.inf
    trace_every = int(round(trace_dtau / dtau)) if trace_dtau else 0
    for k in range(M):
        tau = k * dtau
        V = 1.0 - 0.5 * (n1 + n2)
        if trace_every and k % trace_every == 0:
            m = (n2 - n1) / L1
            mx = dX(m)
            with np.errstate(divide='ignore', invalid='ignore'):
                S = np.where(V > 1e-14, mx / np.maximum(V, 1e-300), np.nan)
            trace.append(dict(tau=tau, Vmin=V.min(), rhomax=1.0 / max(V.min(), 1e-300),
                              mmin=m.min(), mmax=m.max(), mxmin=mx.min(), mxmax=mx.max(),
                              Smin=np.nanmin(S), Smax=np.nanmax(S),
                              argVmin=x[np.argmin(V)]))
        Vmin_hist.append(V.min())
        if V.min() <= 0.0 and tau0 is None:
            # linear interpolation on the last step for the crossing time
            tau0 = tau
            if len(Vmin_hist) >= 2 and Vmin_hist[-2] > 0:
                f0, f1 = Vmin_hist[-2], Vmin_hist[-1]
                tau0 = (tau - dtau) + dtau * f0 / (f0 - f1)
            slope = (Vmin_hist[-1] - Vmin_hist[-2]) / dtau if len(Vmin_hist) >= 2 else np.nan
            if stop_at_zero:
                return dict(tau0=tau0, slope=slope, x=x, dx=dx, n1=n1, n2=n2, trace=trace,
                            Vmin_hist=np.array(Vmin_hist), dtau=dtau, Smin=Smin, Smax=Smax)
        if not np.all(np.isfinite(n1)) or not np.all(np.isfinite(n2)):
            return dict(tau0=tau0, slope=np.nan, x=x, dx=dx, n1=n1, n2=n2, trace=trace,
                        Vmin_hist=np.array(Vmin_hist), dtau=dtau, blewup=tau, Smin=Smin, Smax=Smax)
        n1x, n2x = dX(n1), dX(n2)
        mx = (n2x - n1x) / L1
        with np.errstate(divide='ignore', invalid='ignore'):
            if V.min() > 1e-12:
                Smin = min(Smin, (mx / V).min()); Smax = max(Smax, (mx / V).max())
        c = (kap + L1 * ab) * V + 0.5 * (thb - ab) * (n2x - n1x)
        src = L1 * ab * V
        n1 = n1 + dtau * (0.5 * dXX(n1) + ab * n1x - c * n1 + src)
        n2 = n2 + dtau * (0.5 * dXX(n2) - ab * n2x - c * n2 + src)
    V = 1.0 - 0.5 * (n1 + n2)
    return dict(tau0=tau0, slope=np.nan, x=x, dx=dx, n1=n1, n2=n2, trace=trace,
                Vmin_hist=np.array(Vmin_hist), dtau=dtau, Vmin=V.min(), Smin=Smin, Smax=Smax)


def solve_UW(abar_of_x, L1, thb, T, kk, N=256, cfl=0.15):
    """Attempt 6's own Markov form, for cross-validation (same scheme as verify6_g1pp)."""
    x, dx = grid(kk, N)
    ab = abar_of_x(x)
    kap = thb * (thb - L1)
    dtau = cfl * dx * dx
    M = int(np.ceil(T / dtau)); dtau = T / M
    dX, dXX = _ops(dx)
    U = np.zeros(N); W = np.zeros(N)
    for k in range(M):
        Ux, Wx = dX(U), dX(W)
        rho = 1.0 - 0.5 * L1 * U
        if (not np.all(np.isfinite(rho))) or rho.min() <= 0.0:
            return dict(fail=True, tau=k * dtau)
        V = 1.0 / rho
        lam = 0.5 * L1 * Ux * V
        S = lam * W + Wx
        A = kap + 0.5 * thb * L1 * S
        U = U + dtau * (0.5 * dXX(U) + lam * Ux + ab * S - A * U - 2.0 * ab)
        W = W + dtau * (0.5 * dXX(W) + lam * Wx + ab * V * Ux - A * W)
    return dict(fail=False, x=x, U=U, W=W, rho=1.0 - 0.5 * L1 * U)


def cosmode(Th, kk, p=1):
    return lambda x: Th * ((1.0 + np.cos(kk * x)) / 2.0) ** p


# ---------------------------------------------------------------------- E1
def E1():
    print("=" * 100)
    print("E1  EQUIVALENCE of the n-system with attempt 6's (U,W) system")
    print("    compare rho = 1/V from the n-solver against rho = 1 - L1 U/2 from the (U,W) solver")
    print("=" * 100)
    cfgs = [(1.0, 1.0, 0.6, 4.0, 1.5, 1), (2.0, 1.0, -0.8, 3.0, 1.5, 1),
            (1.0, 3.0, 0.5, 2.0, 1.0, 1), (2.0, 2.0, 1.0, 2.0, 2.0, 1),
            (2.0, 1.0, 0.3, 12.0, 2.0, 4)]
    for (Th, L1, thb, T, y, p) in cfgs:
        kk = math.sqrt(2.0 * y / T)
        for N in (128, 256):
            a = solve_n(cosmode(Th, kk, p), L1, thb, T, kk, N=N)
            b = solve_UW(cosmode(Th, kk, p), L1, thb, T, kk, N=N)
            if b['fail'] or a['tau0'] is not None:
                print("   Th=%g L1=%g thb=%+g T=%g p=%d N=%3d : UW %s | n-sys %s"
                      % (Th, L1, thb, T, p, N,
                         "FAIL tau=%.3f" % b['tau'] if b['fail'] else "ok",
                         "V<=0 at tau=%.3f" % a['tau0'] if a['tau0'] is not None else "ok"))
                continue
            rho_n = 1.0 / (1.0 - 0.5 * (a['n1'] + a['n2']))
            W_n = (a['n2'] - a['n1']) / L1 * rho_n
            e_rho = np.max(np.abs(rho_n - b['rho'])) / np.max(np.abs(b['rho']))
            e_W = np.max(np.abs(W_n - b['W'])) / max(np.max(np.abs(b['W'])), 1e-30)
            print("   Th=%g L1=%g thb=%+g T=%g p=%d N=%3d : rel err rho = %.3e   rel err W = %.3e"
                  "   (max rho = %.4g, min n^i = %.3e)"
                  % (Th, L1, thb, T, p, N, e_rho, e_W, rho_n.max(),
                     min(a['n1'].min(), a['n2'].min())))
            sys.stdout.flush()
    print("\n   Both solvers discretise DIFFERENT equations (nonlinearity in different places);")
    print("   agreement to discretisation error confirms the change of variables is exact.")
    print("   min n^i >= 0 is attempt 6 Thm 2.3 (iii)+(iv) in the new coordinates.\n")


# ---------------------------------------------------------------------- E2/E3
BLOWUP = dict(Th=2.0, L1=1.0, thb=0.3, P=4, kk=2.0 / math.sqrt(22.0))


def E2():
    print("=" * 100)
    print("E2  The attempt-6 SS4.4 blow-up family in n-coordinates (Th=2, L1=1, thb=0.3,")
    print("    abar = Th((1+cos kx)/2)^4, k = 2/sqrt(22) FIXED as the round-6 verifier froze it).")
    print("    The n-system is bounded, so it does not 'die': it either keeps V > 0 or crosses 0.")
    print("=" * 100)
    B = BLOWUP
    for N in (256, 512):
        r = solve_n(cosmode(B['Th'], B['kk'], B['P']), B['L1'], B['thb'], 40.0, B['kk'],
                    N=N, trace_dtau=2.0)
        if r['tau0'] is None:
            print("   N=%3d : V stayed positive to tau=40; min V = %.6g" % (N, r['Vmin']))
        else:
            print("   N=%3d : min_x V reaches 0 at tau* = %.4f   (dVmin/dtau at crossing = %+.4g)"
                  % (N, r['tau0'], r['slope']))
        for t in r['trace']:
            print("        tau=%6.2f  minV=%11.4e  rho_max=%11.4e  m in [%+.4f,%+.4f]"
                  "  m_x in [%+.4f,%+.4f]  S in [%.4g,%.4g]"
                  % (t['tau'], t['Vmin'], t['rhomax'], t['mmin'], t['mmax'],
                     t['mxmin'], t['mxmax'], t['Smin'], t['Smax']))
        sys.stdout.flush()
    print()


def E3():
    print("=" * 100)
    print("E3  Grid refinement of tau* and of the crossing slope.  A genuine continuum")
    print("    transversal crossing shows tau* and dV/dtau|_0 both converging.")
    print("=" * 100)
    B = BLOWUP
    prev = None
    for N in (128, 192, 256, 384, 512, 768, 1024):
        r = solve_n(cosmode(B['Th'], B['kk'], B['P']), B['L1'], B['thb'], 40.0, B['kk'], N=N)
        if r['tau0'] is None:
            print("   N=%4d : no crossing to tau=40 (min V = %.4g)" % (N, r.get('Vmin', np.nan)))
        else:
            d = "" if prev is None else "   d(tau*) = %+.4f" % (r['tau0'] - prev)
            print("   N=%4d  dx=%.4f : tau* = %.4f   slope = %+.5f%s" % (N, r['dx'], r['tau0'], r['slope'], d))
            prev = r['tau0']
        sys.stdout.flush()
    print()


def E4():
    print("=" * 100)
    print("E4  Controls and severity scan, all in n-coordinates.")
    print("=" * 100)
    B = BLOWUP
    print("   (a) the two round-6 controls on the SS4.4 family:")
    for thb in (0.3, 0.0):
        r = solve_n(cosmode(B['Th'], B['kk'], B['P']), B['L1'], thb, 60.0, B['kk'], N=256)
        print("       thetabar=%.1f : %s" % (
            thb, "V crosses 0 at tau* = %.4f" % r['tau0'] if r['tau0'] is not None
            else "min V = %.6g at tau=60 (rho_max = %.4g) -- no blow-up" % (r['Vmin'], 1.0 / r['Vmin'])))
        sys.stdout.flush()
    print("   (b) severity scan (single cosine mode), verify6 V5's families:")
    for (Th, L1, thb, T, y) in [(2, 2, 1.0, 6, 1.5), (2, 5, 0.5, 4, 1.0), (3, 1, -1.0, 6, 1.5),
                                (1, 1, 0.6, 20, 1.5), (2, 2, 1.0, 20, 1.5)]:
        kk = math.sqrt(2.0 * y / T)
        out = []
        for N in (256, 512):
            r = solve_n(cosmode(Th, kk), L1, thb, 3.0 * T, kk, N=N)
            out.append("tau*=%.4f" % r['tau0'] if r['tau0'] is not None
                       else "minV=%.4g@tau=%.0f" % (r['Vmin'], 3.0 * T))
        print("       Th=%g L1=%g thb=%+g (k^2T/2=%g at T=%g) : %s | %s"
              % (Th, L1, thb, y, T, out[0], out[1]))
        sys.stdout.flush()
    print()


def E5():
    print("=" * 100)
    print("E5  Local structure at the crossing (N=512): profiles just before tau*.")
    print("=" * 100)
    B = BLOWUP
    r = solve_n(cosmode(B['Th'], B['kk'], B['P']), B['L1'], B['thb'], 40.0, B['kk'], N=512)
    tstar = r['tau0']
    print("   tau* = %.4f" % tstar)
    for frac in (0.5, 0.8, 0.9, 0.95, 0.99, 0.999):
        T = frac * tstar
        rr = solve_n(cosmode(B['Th'], B['kk'], B['P']), B['L1'], B['thb'], T, B['kk'], N=512)
        n1, n2, x, dx = rr['n1'], rr['n2'], rr['x'], rr['dx']
        V = 1.0 - 0.5 * (n1 + n2)
        m = (n2 - n1) / B['L1']
        dX, _ = _ops(dx)
        mx = dX(m)
        i = int(np.argmin(V))
        print("   tau=%7.3f (%.3f tau*): minV=%.5e  rho=%.4e  at x=%+.3f | m=%+.5f m_x=%+.5f"
              "  S=%.5g | width of {V<2 minV} = %.3f"
              % (T, frac, V.min(), 1.0 / V.min(), x[i], m[i], mx[i], mx[i] / V[i],
                 dx * np.sum(V < 2 * V.min())))
        sys.stdout.flush()
    print()


def E6():
    print("=" * 100)
    print("E6  beta-scan.  SS4 predicts that for large beta the system is SLAVED:")
    print("      V  ~  P_x / (2 beta)   with relaxation rate beta*thetabar,")
    print("    so blow-up (V -> 0) must occur once P_x <= 0 anywhere, i.e. almost at once for")
    print("    large beta*thetabar.  Test: tau* should fall like ~1/(beta thetabar).")
    print("=" * 100)
    Th, thb, y, T0 = 2.0, 1.0, 1.5, 6.0
    kk = math.sqrt(2.0 * y / T0)
    print("   Th=%g thetabar=%g, single cosine mode k=%.4f" % (Th, thb, kk))
    for L1 in (0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0):
        row = []
        for N in (96, 192):
            r = solve_n(cosmode(Th, kk), L1, thb, 60.0, kk, N=N)
            row.append(r['tau0'])
        t1, t2 = row
        if t1 is None:
            print("     beta=%5.1f : no crossing to tau=60 at either grid" % L1)
        else:
            print("     beta=%5.1f : tau* = %8.4f (N=96)  %8.4f (N=192)   beta*thetabar*tau* = %8.3f"
                  % (L1, t1, t2 if t2 else float('nan'), L1 * thb * (t2 or float("nan"))))
        sys.stdout.flush()
    print()


def E7():
    print("=" * 100)
    print("E7  Structure AT the crossing: is it a transversal zero of a regular solution?")
    print("    At V=0 the V-equation reduces EXACTLY to  V_tau = 1/2 V_xx + 1/2 thetabar P_x")
    print("    (all abar-terms carry a factor V).  Check that identity at the crossing point,")
    print("    and check the large-beta slaving ratio 2 beta V / P_x.")
    print("=" * 100)
    B = BLOWUP
    for (Th, L1, thb, kk, P, Tmax, lbl) in [
            (B['Th'], B['L1'], B['thb'], B['kk'], B['P'], 40.0, "SS4.4 family"),
            (2.0, 2.0, 1.0, math.sqrt(2 * 1.5 / 6.0), 1, 20.0, "severity (2,2,1)"),
            (2.0, 5.0, 0.5, math.sqrt(2 * 1.0 / 4.0), 1, 20.0, "severity (2,5,0.5)")]:
        for N in (256, 512):
            r = solve_n(cosmode(Th, kk, P), L1, thb, Tmax, kk, N=N)
            if r['tau0'] is None:
                print("   %s N=%d : no crossing" % (lbl, N)); continue
            ts = r['tau0']
            rr = solve_n(cosmode(Th, kk, P), L1, thb, ts * 0.9995, kk, N=N)
            n1, n2, x, dx = rr['n1'], rr['n2'], rr['x'], rr['dx']
            V = 1.0 - 0.5 * (n1 + n2); Pn = n2 - n1
            dX, dXX = _ops(dx)
            Px, Vxx = dX(Pn), dXX(V)
            i = int(np.argmin(V))
            rhs = 0.5 * Vxx[i] + 0.5 * thb * Px[i] * (1 - V[i]) \
                + (thb * (thb - L1) * V[i] + 0.5 * L1 * cosmode(Th, kk, P)(x)[i]
                   * (0)) * 0  # displayed pieces only
            print("   %-18s N=%3d tau*=%8.4f | at argmin x=%+.3f: V=%.3e  V_xx=%+.5f  P_x=%+.5f"
                  "   1/2V_xx+1/2*thb*P_x = %+.6f   dVmin/dtau = %+.6f   2*beta*V/P_x = %+.4f"
                  % (lbl, N, ts, x[i], V[i], Vxx[i], Px[i],
                     0.5 * Vxx[i] + 0.5 * thb * Px[i], r['slope'], 2 * L1 * V[i] / Px[i]))
            sys.stdout.flush()
    print()


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("all", "6"): E6()
    if w in ("all", "7"): E7()
    if w in ("all", "1"): E1()
    if w in ("all", "2"): E2()
    if w in ("all", "3"): E3()
    if w in ("all", "4"): E4()
    if w in ("all", "5"): E5()
