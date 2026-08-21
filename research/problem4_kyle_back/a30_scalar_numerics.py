"""Attempt 30 — numerics for the collapsed scalar law via the heat linearization.

Three independent routes to the same object, cross-validated:
  (A) the heat representation (exact up to quadrature error): U = G_{beta^2 tau} * U0,
      U0 = (1/2) sech^2 eta, x = CDF(U), u = U, D = u/chi(x);
  (B) an independent finite-difference solve of the nonlinear y-chart scalar law
      d_tau D = (1/2) beta^2 D^2 (D_yy + chi' D_y - 2 chi D), D0 = 2, at two resolutions;
  (C) attempt 29's committed primitive w-system values (min D columns) — a third,
      already-committed route that never saw the scalar law.

Then: reconstruction check ((P)-residual of the lifted branch), long-horizon behavior,
floor/ceiling barriers, boundary-expansion coefficients, (SGN2)/(CAP) diagnostics.
beta = 1 throughout (Q(1,3); Q(c,R) is the same system at tau/c^2 by Q.1(iv)).
"""
import numpy as np

beta = 1.0
b2 = beta**2

# ---------------------------------------------------------------------------- route A
def heat_rep(tau, H=None, h=2.5e-3):
    """Return eta, U, U_eta, U_etaeta, x on a fine grid via exact mode-free quadrature
    (direct Gaussian convolution, truncated at 12 sigma)."""
    v = b2*tau
    sig = np.sqrt(v) if v > 0 else 0.0
    if H is None:
        H = 30.0 + 6.0*sig
    eta = np.arange(-H, H + h/2, h)
    if tau == 0:
        U = 0.5/np.cosh(eta)**2
    else:
        # convolution: U(eta) = int G_v(s) U0(eta - s) ds, gaussian truncated
        L = np.ceil(12.0*sig/h)*h  # snap to grid so the kernel is exactly centered
        s = np.arange(-L, L + h/2, h)
        G = np.exp(-s**2/(2*v))/np.sqrt(2*np.pi*v)
        G /= G.sum()*h  # renormalize quadrature mass
        U0 = 0.5/np.cosh(eta)**2
        # linear convolution via FFT
        n = len(eta) + len(s) - 1
        nfft = 1 << (n - 1).bit_length()
        U = np.fft.irfft(np.fft.rfft(U0, nfft)*np.fft.rfft(G*h, nfft), nfft)
        off = len(s)//2
        U = U[off:off + len(eta)]
    U_eta = np.gradient(U, h)
    U_etaeta = np.gradient(U_eta, h)
    # x = CDF of U (mass exactly 1 in exact arithmetic)
    xg = np.concatenate([[0.0], np.cumsum((U[1:] + U[:-1])/2*h)])
    return eta, U, U_eta, U_etaeta, xg

def fields_from_heat(tau):
    eta, U, U_eta, U_etaeta, xg = heat_rep(tau)
    h = eta[1] - eta[0]
    mass = xg[-1]
    # right-tail CDF, accumulated from the right so it is absolutely accurate near x=1
    xr_raw = np.concatenate([np.cumsum(((U[1:] + U[:-1])/2*np.diff(eta))[::-1])[::-1], [0.0]])
    x = xg/mass
    xr = xr_raw/mass          # = 1-x, accurate near the right end
    chi = x*xr                # accurate on BOTH ends
    good = (x > 1e-280) & (xr > 1e-280)
    D = np.where(good, U/np.maximum(chi, 1e-300), 2.0)
    # logit coordinate, accurate everywhere (log of two accurate positive quantities)
    y_of = np.where(good, np.log(np.maximum(x, 1e-300)) - np.log(np.maximum(xr, 1e-300)), 0.0)
    u_x = np.where(U > 0, U_eta/np.maximum(U, 1e-300), 0.0)
    chip = xr - x             # 1 - 2x without cancellation
    D_x = np.where(good, u_x/np.maximum(chi, 1e-300) - U*chip/np.maximum(chi, 1e-300)**2, 0.0)
    return dict(eta=eta, U=U, U_eta=U_eta, x=x, xr=xr, chi=chi, D=D, D_x=D_x,
                mass=mass, good=good, y_of=y_of)

print("=" * 78)
print("A. heat representation: fidelity + committed-value cross-check (route C)")
print("=" * 78)
committed = {0.5: 1.453, 1.0: 1.211, 1.5: 1.063, 2.0: 0.960, 2.5: 0.882}
print(f"{'tau':>5} {'mass':>10} {'minD(heat)':>11} {'minD(a29)':>10} {'floor':>7} "
      f"{'D(x=.5)':>8} {'asymp':>7} {'maxD':>7}")
for tau in (0.5, 1.0, 1.5, 2.0, 2.5):
    f = fields_from_heat(tau)
    g = f['good'] & (f['x'] > 1e-6) & (f['x'] < 1 - 1e-6)
    minD = f['D'][g].min()
    floor = 2/np.sqrt(1 + 2*b2*tau)
    ihalf = np.argmin(np.abs(f['x'] - 0.5))
    Dhalf = f['D'][ihalf]
    asym = 4/np.sqrt(2*np.pi*b2*tau)
    print(f"{tau:5.1f} {f['mass']:10.7f} {minD:11.4f} {committed[tau]:10.3f} "
          f"{floor:7.4f} {Dhalf:8.4f} {asym:7.3f} {f['D'][g].max():7.4f}")

print()
print("long horizon (heat representation is unconditionally stable):")
print(f"{'tau':>6} {'minD':>8} {'floor':>8} {'minD*sqrt(tau)':>14} {'maxD':>8} "
      f"{'max chi|zeta1|':>14} {'max|dy log D|':>13}")
for tau in (5.0, 10.0, 25.0, 50.0, 100.0):
    f = fields_from_heat(tau)
    g = f['good'] & (f['x'] > 1e-8) & (f['x'] < 1 - 1e-8)
    D, Dx, x, chi = f['D'][g], f['D_x'][g], f['x'][g], f['chi'][g]
    zeta1 = -D + (1 - x)*Dx           # dictionary on the collapse
    capq = np.abs(chi*zeta1).max()    # (CAP) diagnostic
    dylogD = np.abs(chi*Dx/D).max()   # (RATIO) diagnostic |d_y log D|
    print(f"{tau:6.1f} {D.min():8.4f} {2/np.sqrt(1+2*b2*tau):8.4f} "
          f"{D.min()*np.sqrt(tau):14.4f} {D.max():8.4f} {capq:14.4f} {dylogD:13.4f}")

# ------------------------------------------------------- boundary expansion check
print()
print("=" * 78)
print("B. boundary expansion checks")
print("=" * 78)
print("B1. mode expansion of U at deep eta: r2 := (U - 2e^{2v+2eta})/(-4e^{8v+4eta}) -> 1")
print(f"{'tau':>5} {'eta':>6} {'r2':>12} {'|r2-1|':>10}")
for tau in (0.25, 0.5, 1.0):
    eta, U, _, _, _ = heat_rep(tau)
    v = b2*tau
    for ep in (-6.0, -7.0):
        i = np.argmin(np.abs(eta - ep))
        r2 = (U[i] - 2*np.exp(2*v + 2*eta[i]))/(-4*np.exp(8*v + 4*eta[i]))
        print(f"{tau:5.2f} {eta[i]:6.1f} {r2:12.6f} {abs(r2-1):10.2e}")

print()
print("B2. x-chart series: (D-2)/x vs c1 + c2*x, c1 = 2-2e^{4v}, "
     "c2 = 2-2e^{4v}-4e^{8v}+4e^{12v}")
print(f"{'tau':>5} {'x probe':>9} {'(D-2)/x':>13} {'c1+c2*x':>13} {'rel.err':>9}")
for tau in (0.25, 0.5):
    f = fields_from_heat(tau)
    v = b2*tau
    c1 = 2 - 2*np.exp(4*v)
    c2 = 2 - 2*np.exp(4*v) - 4*np.exp(8*v) + 4*np.exp(12*v)
    for xp in (3e-3, 1e-3):
        i = np.argmin(np.abs(f['x'] - xp))
        val = (f['D'][i] - 2)/f['x'][i]
        pred = c1 + c2*f['x'][i]
        print(f"{tau:5.2f} {f['x'][i]:9.2e} {val:13.6f} {pred:13.6f} {abs(val/pred-1):9.2e}")

# ---------------------------------------------------------------------------- route B
print()
print("=" * 78)
print("C. independent nonlinear FD solve (y-chart) vs heat representation")
print("=" * 78)

def fd_solve(Y, N, dtau, tau_out):
    y = np.linspace(-Y, Y, N)
    dy = y[1] - y[0]
    xg = 1/(1 + np.exp(-y))
    chi = xg*(1 - xg)
    chip = 1 - 2*xg
    D = np.full(N, 2.0)
    out = {}
    nst = int(round(max(tau_out)/dtau))
    targets = {int(round(t/dtau)): t for t in tau_out}
    for it in range(1, nst + 1):
        Dyy = np.empty_like(D)
        Dyy[1:-1] = (D[2:] - 2*D[1:-1] + D[:-2])/dy**2
        Dy = np.empty_like(D)
        Dy[1:-1] = (D[2:] - D[:-2])/(2*dy)
        rhs = 0.5*b2*D**2*(Dyy + chip*Dy - 2*chi*D)
        rhs[0] = rhs[-1] = 0.0  # D = 2 pinned at the (far) ends
        D = D + dtau*rhs
        if it in targets:
            out[targets[it]] = (y.copy(), xg.copy(), D.copy())
    return out

taus = (0.5, 1.0, 2.0, 4.0, 6.0)
coarse = fd_solve(40.0, 2001, 2.0e-4, taus)
fine = fd_solve(40.0, 4001, 5.0e-5, taus)
print(f"{'tau':>5} {'minD coarse':>12} {'minD fine':>10} {'minD heat':>10} "
      f"{'sup|FD-heat| c':>14} {'sup|FD-heat| f':>14}")
for tau in taus:
    f = fields_from_heat(tau)
    row = []
    for grid in (coarse, fine):
        y, xg, D = grid[tau]
        interior = (xg > 1e-4) & (xg < 1 - 1e-4)
        Dh = np.interp(xg[interior], f['x'], f['D'])
        row.append((D[interior].min(), np.abs(D[interior] - Dh).max()))
    fg = f['good'] & (f['x'] > 1e-4) & (f['x'] < 1 - 1e-4)
    print(f"{tau:5.1f} {row[0][0]:12.4f} {row[1][0]:10.4f} {f['D'][fg].min():10.4f} "
          f"{row[0][1]:14.2e} {row[1][1]:14.2e}")

# ------------------------------------------------- reconstruction: (P)-residual
print()
print("=" * 78)
print("D. branch reconstruction: primitive-system (P) residual of the lifted branch")
print("=" * 78)
print("u1(tau,x) = -int_x^1 w1;  (P): d_tau u1 = (1/2) s^2 u1'' - s Xbar u1' + H(Zh1)")

def lifted_branch(tau, Y=28.0, N=4001):
    """Build w_i, u_i, sigma on an x-grid from the heat representation at time tau.
    Y = 28 keeps x = logistic(y) and 1-x strictly inside machine-representable
    (e^{-28} ~ 7e-13); tail contributions to the u_i integrals are O((1-x_cut)^2)
    times the trace slope and are recorded as negligible."""
    f = fields_from_heat(tau)
    # resample to the logit grid for stable differentiation; interpolate D over the
    # LOGIT coordinate (accurate at both ends), never over x near x=1
    y = np.linspace(-Y, Y, N)
    xg = 1/(1 + np.exp(-y))
    one_minus = 1/(1 + np.exp(y))          # 1-x computed without cancellation
    g = f['good']
    D = np.interp(y, f['y_of'][g], f['D'][g])
    chi = xg*one_minus
    u = chi*D
    sig = beta*u
    Zh1 = u/xg
    Zh2 = -u/one_minus
    w1 = np.where(u > 0, (u - 2*chi)/(beta*xg*np.maximum(u, 1e-300)), 0.0)
    w2 = np.where(u > 0, (2*chi - u)/(beta*one_minus*np.maximum(u, 1e-300)), 0.0)
    # u1 = -int_x^1 w1 dx ; u2 = int_0^x w2 dx  (trapezoid on the x-grid)
    dxg = np.diff(xg)
    I1 = np.concatenate([[0.0], np.cumsum((w1[1:] + w1[:-1])/2*dxg)])
    u1 = -(I1[-1] - I1)      # -int_x^1
    I2 = np.concatenate([[0.0], np.cumsum((w2[1:] + w2[:-1])/2*dxg)])
    u2 = I2
    return dict(y=y, x=xg, chi=chi, D=D, u=u, sig=sig, Zh1=Zh1, Zh2=Zh2,
                w1=w1, w2=w2, u1=u1, u2=u2, one_minus=one_minus)

def H_of(z):
    # Q(1,3): quadratic on |z| <= 3 (operating range is [-2,2])
    return z**2/2

for (N, dt, label) in ((4001, 2e-4, "N=4001 dt=2e-4"), (8001, 1e-4, "N=8001 dt=1e-4")):
    print(f"-- resolution {label}")
    for tau in (0.5, 1.5, 3.0):
        Lm = lifted_branch(tau - dt, N=N)
        L0 = lifted_branch(tau, N=N)
        Lp = lifted_branch(tau + dt, N=N)
        x, y = L0['x'], L0['y']
        dy = y[1] - y[0]
        chi = L0['chi']
        # d_tau u_i by central difference
        du1 = (Lp['u1'] - Lm['u1'])/(2*dt)
        du2 = (Lp['u2'] - Lm['u2'])/(2*dt)
        # x-derivatives: u_i' = w_i (exact by construction); u_i'' = w_i' via y-chart
        w1p = np.gradient(L0['w1'], dy)/np.maximum(chi, 1e-300)
        w2p = np.gradient(L0['w2'], dy)/np.maximum(chi, 1e-300)
        th1 = beta*L0['Zh1']
        th2 = beta*L0['Zh2']
        Xbar = x*th1 + L0['one_minus']*th2
        N1 = du1 - (0.5*L0['sig']**2*w1p - L0['sig']*Xbar*L0['w1'] + H_of(L0['Zh1']))
        N2 = du2 - (0.5*L0['sig']**2*w2p - L0['sig']*Xbar*L0['w2'] + H_of(L0['Zh2']))
        interior = (x > 1e-4) & (x < 1 - 1e-4)
        # boundary identities u1(tau,0) = tau*H(2) = 2 tau = u2(tau,1)
        print(f"tau={tau:4.1f}: max|N1|={np.abs(N1[interior]).max():.2e} "
              f"max|N2|={np.abs(N2[interior]).max():.2e}  "
              f"u1(0)={L0['u1'][0]:.6f} (target {2*tau:.4f})  "
              f"u2(1)={L0['u2'][-1]:.6f} (target {2*tau:.4f})")

# ------------------------------------------------- sign/cap diagnostics of the branch
print()
print("=" * 78)
print("E. sign and barrier diagnostics of the constructed branch")
print("=" * 78)
print(f"{'tau':>5} {'max Zh1':>8} {'min Zh2':>8} {'max w1':>10} {'min w2':>10} "
      f"{'max(zeta+D^2/2)':>16} {'minD':>7}")
for tau in (0.5, 2.0, 6.0, 20.0):
    L0 = lifted_branch(tau)
    x, y = L0['x'], L0['y']
    dy = y[1] - y[0]
    interior = (x > 1e-6) & (x < 1 - 1e-6)
    Dx = np.gradient(L0['D'], dy)/np.maximum(L0['chi'], 1e-300)
    zeta1 = -L0['D'] + (1 - x)*Dx
    zeta2 = -L0['D'] - x*Dx
    barrier = np.maximum(zeta1, zeta2) + L0['D']**2/2  # must be <= 0 (R.2)
    print(f"{tau:5.1f} {L0['Zh1'][interior].max():8.4f} {L0['Zh2'][interior].min():8.4f} "
          f"{L0['w1'][interior].max():10.2e} {L0['w2'][interior].min():10.2e} "
          f"{barrier[interior].max():16.4e} {L0['D'][interior].min():7.4f}")

print()
print("done.")
