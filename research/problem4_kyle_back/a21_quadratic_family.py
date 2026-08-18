"""
Attempt 21 -- the explicit realizable family: N=2 symmetric [QZ] model with
capped-quadratic cost, and its class-R variational data along the equilibrium.

Model Q(c,R):  H(z) = z^2/(2c) for |z| <= R, = (R/c)|z| - R^2/(2c) beyond
  (dH = clip(z,-R,R)/c Lipschitz: Theta = R/c, L1 = 1/c; H convex, H(0)=0,
  dH(0)=0 -- [QZ] Assumption 3.1 admissible).  Here c = 1, R = 3, v = +-1,
  p = (1/2, 1/2).

On the event {|Zhat^i| <= R} (verified below to hold with margin everywhere on
the computed branch) the equilibrium linearization has
    beta^i == 1/c   (deterministic constant -- realizable because theta^i is
                     random; RG.3 forbids only deterministic *alpha*),
    theta^i = alpha^i = Zhat^i / c   (random, riding the posterior),
    X^1 = the true posterior diffusion.
This is the simplest fully-specified member of attempt 20's class R.

Stages (python a21_quadratic_family.py [CTRL|MAIN]):
  CTRL: control -- re-solve attempt 1's reference model (H = sqrt(1+z^2)-1) at
        coarse resolution and compare the gain table against attempt 1 SS7.1's
        committed values (gain 0.302/0.643/0.971 at tau = 1/2/3, tau* = 3.09).
  MAIN: the quadratic family.  Per output tau: no-bluffing (min Zhat1, max
        Zhat2), belief-monotonicity (max w1, min w2), cap margin (max|Zhat^i|
        vs R), gain g = max_x |psi'|, rho_gen range [min,max] (claim: min = 1,
        max = 1+g), symmetry + boundary residuals.  Locates the gain crossing
        tau*_quad (the horizon beyond which every Lipschitz certificate fails
        for this family, attempt 1 SS7.2's criterion).  Then two identity
        checks along the equilibrium at tau in {2.0, 5.0}:
          (ID1)  S-identity:  S = (p0 + p1 uh1 + p2 uh2)/rho_gen  equals
                 d(sigma)/dx (finite difference) -- the D-solve of a21_symbolic
                 S2 against the actual equilibrium;
          (ID2)  (Q_R)-residual: the drift u^i of U^i_t = w_i(t, x_t) (Ito, via
                 finite differences: -d(w_i)/dtau - sigma*Xbar*w_i' + 1/2
                 sigma^2 w_i'') minus the (Q_R) right side -- the chain-rule
                 proposition (gradient field solves (Q_R)) checked numerically.
Both identity checks are finite-difference corroboration (NUMERICAL) of
hand-proved identities; the symbolic identities themselves are in
a21_symbolic.py.
"""
import sys
import numpy as np

R_CAP = 3.0
C_COST = 1.0


def make_model(kind):
    if kind == 'quad':
        def dH(z):
            return np.clip(z, -R_CAP, R_CAP) / C_COST

        def d2H(z):
            return (np.abs(z) < R_CAP).astype(float) / C_COST

        def Hfun(z):
            az = np.abs(z)
            return np.where(az <= R_CAP, 0.5*z*z/C_COST,
                            (R_CAP*az - 0.5*R_CAP**2)/C_COST)
        return dH, d2H, Hfun
    # reference (attempt 1 / [QZ] Example 4.6)
    def dH(z):
        return z/np.sqrt(1.0 + z*z)

    def d2H(z):
        return (1.0 + z*z)**(-1.5)

    def Hfun(z):
        return np.sqrt(1.0 + z*z) - 1.0
    return dH, d2H, Hfun


def solve_branch(kind, M, dtau, tau_out, checks=(), verbose=True):
    dH, d2H, Hfun = make_model(kind)
    x = np.linspace(0.0, 1.0, M)
    dx = x[1] - x[0]
    xf = x*(1.0 - x)
    A1 = 2.0*(1.0 - x)
    A2 = -2.0*x
    nsteps = int(round(tau_out[-1]/dtau))
    out_steps = {int(round(t/dtau)): t for t in tau_out}
    check_steps = {int(round(t/dtau)): t for t in checks}
    u1 = np.zeros(M)
    u2 = np.zeros(M)
    sigma = np.zeros(M)

    def grad(u):
        w = np.empty_like(u)
        w[1:-1] = (u[2:] - u[:-2])/(2*dx)
        w[0] = (u[1] - u[0])/dx
        w[-1] = (u[-1] - u[-2])/dx
        return w

    def lap(u):
        l = np.zeros_like(u)
        l[1:-1] = (u[2:] - 2*u[1:-1] + u[:-2])/dx**2
        return l

    def solve_sigma(w1, w2, s0):
        s = s0.copy()
        for _ in range(80):
            z1 = A1 + w1*s
            z2 = A2 + w2*s
            G = s - xf*(dH(z1) - dH(z2))
            Gp = 1.0 - xf*(d2H(z1)*w1 - d2H(z2)*w2)
            Gp = np.where(np.abs(Gp) < 1e-10, 1e-10, Gp)
            s_new = s - G/Gp
            if np.max(np.abs(s_new - s)) < 1e-13:
                return s_new
            s = s_new
        return s

    rows = []
    gain_prev, tau_prev, tau_star = None, None, None
    if verbose:
        print(f"{'tau':>5} {'gain':>8} {'maxw1':>9} {'minw2':>9} {'minZh1':>8} "
              f"{'maxZh2':>8} {'max|Zh|':>8} {'rho_min':>8} {'rho_max':>8} "
              f"{'sym':>8} {'bnd':>8}")
    for n in range(1, nsteps + 1):
        w1 = grad(u1)
        w2 = grad(u2)
        sigma = solve_sigma(w1, w2, sigma)
        z1 = A1 + w1*sigma
        z2 = A2 + w2*sigma
        Xbar = x*dH(z1) + (1.0 - x)*dH(z2)
        drift = -sigma*Xbar
        u1 = u1 + dtau*(0.5*sigma**2*lap(u1) + drift*w1 + Hfun(z1))
        u2 = u2 + dtau*(0.5*sigma**2*lap(u2) + drift*w2 + Hfun(z2))

        if n in out_steps or n in check_steps:
            tau = out_steps.get(n, check_steps.get(n))
            w1c, w2c = grad(u1), grad(u2)
            sg = solve_sigma(w1c, w2c, sigma)
            zz1, zz2 = A1 + w1c*sg, A2 + w2c*sg
            psip = xf*(d2H(zz1)*w1c - d2H(zz2)*w2c)   # psi' (<= 0 if monotone)
            gain = np.max(np.abs(psip))
            rho = 1.0 - psip                          # rho_gen(tau, x)
            if n in out_steps:
                sym = np.max(np.abs(u2 - u1[::-1]))
                bnd = abs(u1[0] - tau*Hfun(np.array([2.0]))[0])
                rows.append((tau, gain, np.max(w1c), np.min(w2c),
                             np.min(zz1), np.max(zz2),
                             max(np.max(np.abs(zz1)), np.max(np.abs(zz2))),
                             np.min(rho), np.max(rho), sym, bnd))
                if verbose:
                    print(f"{tau:5.2f} {gain:8.4f} {np.max(w1c):9.4f} "
                          f"{np.min(w2c):9.4f} {np.min(zz1):8.4f} "
                          f"{np.max(zz2):8.4f} "
                          f"{max(np.max(np.abs(zz1)), np.max(np.abs(zz2))):8.4f} "
                          f"{np.min(rho):8.5f} {np.max(rho):8.4f} {sym:8.1e} "
                          f"{bnd:8.1e}", flush=True)
                if gain_prev is not None and gain_prev < 1.0 <= gain and tau_star is None:
                    tau_star = tau_prev + (tau - tau_prev)*(1.0 - gain_prev)/(gain - gain_prev)
                gain_prev, tau_prev = gain, tau
            if n in check_steps and kind == 'quad':
                # (w1, w2) from the top of this iteration are the state-(n-1)
                # gradients: exactly one dtau behind (w1c, w2c).
                run_identity_checks(check_steps[n], x, dx, dtau, xf, A1, A2,
                                    u1, u2, sg, w1c, w2c,
                                    (w1.copy(), w2.copy()),
                                    dH, d2H, grad)
    return rows, tau_star, (x, u1, u2, sigma)


def run_identity_checks(tau, x, dx, dtau, xf, A1, A2, u1, u2, sigma, w1, w2,
                        prev, dH, d2H, grad):
    """(ID1) S = d(sigma)/dx and (ID2) the (Q_R)-residual, at interior points."""
    z1 = A1 + w1*sigma
    z2 = A2 + w2*sigma
    th1, th2 = dH(z1), dH(z2)
    b1, b2 = d2H(z1), d2H(z2)
    Xbar = x*th1 + (1.0 - x)*th2
    # field data
    w1p, w2p = grad(w1), grad(w2)         # second derivatives u_i''
    uh1, uh2 = w1p*sigma, w2p*sigma       # uhat^i = u_i'' sigma
    # D-solve pieces (a21_symbolic S2)
    r0 = (th1 - th2) - 2.0*(x*b1 + (1.0 - x)*b2)
    p0 = (th1 - Xbar) + x*(-2.0*b1 - r0)
    p1 = xf*b1
    p2 = -xf*b2
    rho = 1.0 - (p1*w1 + p2*w2)
    S = (p0 + p1*uh1 + p2*uh2)/rho
    D1, D2 = w1*S + uh1, w2*S + uh2
    Rr = r0 + x*b1*D1 + (1.0 - x)*b2*D2
    # (ID1): S vs finite-difference d(sigma)/dx
    dsig = grad(sigma)
    core = slice(10, len(x) - 10)
    err1 = np.max(np.abs(S[core] - dsig[core]))
    scale = np.max(np.abs(dsig[core]))
    print(f"    [ID1] tau={tau:4.1f}: max|S - dsigma/dx| = {err1:.2e}  "
          f"(scale {scale:.3f}, rel {err1/max(scale,1e-12):.1e})")
    # (ID2): (Q_R)-residual for both components.
    if prev is None:
        print("    [ID2] skipped (no snapshot)")
        return
    w1_prev, w2_prev = prev
    # u^i = -d(w_i)/dtau - sigma*Xbar*w_i' + 0.5 sigma^2 w_i''   (Ito drift of
    #  U^i_t = w_i(t,x_t); d/dt = -d/dtau; forward difference in tau)
    dw1dtau = (w1 - w1_prev)/dtau
    dw2dtau = (w2 - w2_prev)/dtau
    w1pp, w2pp = grad(w1p), grad(w2p)     # third derivatives
    ui1 = -dw1dtau - sigma*Xbar*w1p + 0.5*sigma**2*w1pp
    ui2 = -dw2dtau - sigma*Xbar*w2p + 0.5*sigma**2*w2pp
    QR1 = w1*(S*Xbar + sigma*Rr) - uh1*S - th1*(D1 - 2.0)
    QR2 = w2*(S*Xbar + sigma*Rr) - uh2*S - th2*(D2 - 2.0)
    res1 = np.max(np.abs(ui1[core] - QR1[core]))
    res2 = np.max(np.abs(ui2[core] - QR2[core]))
    sc1 = np.max(np.abs(QR1[core]))
    sc2 = np.max(np.abs(QR2[core]))
    deep = slice(int(0.15*len(x)), int(0.85*len(x)))   # x in [0.15, 0.85]
    d1 = np.max(np.abs(ui1[deep] - QR1[deep]))
    d2 = np.max(np.abs(ui2[deep] - QR2[deep]))
    print(f"    [ID2] tau={tau:4.1f}: max|u^1 - (Q_R)^1| = {res1:.2e} "
          f"(scale {sc1:.3f}, rel {res1/max(sc1,1e-12):.1e}); "
          f"max|u^2 - (Q_R)^2| = {res2:.2e} (scale {sc2:.3f}, "
          f"rel {res2/max(sc2,1e-12):.1e}); deep-interior x in [.15,.85]: "
          f"{d1:.2e} / {d2:.2e}")


def CTRL():
    print("="*78)
    print("CTRL: reference model (attempt 1) at coarse resolution -- gain table")
    print("      committed attempt 1 SS7.1: gain(1)=0.302 gain(2)=0.643 "
          "gain(3)=0.971, tau* = 3.0902")
    print("="*78)
    rows, tau_star, _ = solve_branch('ref', M=101, dtau=1.6e-4,
                                     tau_out=[0.25, 1.0, 2.0, 3.0, 3.25, 3.5])
    print(f"  --> gain crossing (linear interp): tau* = {tau_star}")


def MAIN():
    print("="*78)
    print(f"MAIN: capped-quadratic family Q(c={C_COST}, R={R_CAP})  "
          f"[Theta = {R_CAP/C_COST}, L1 = {1/C_COST}]")
    print("="*78)
    tau_out = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0, 8.0]
    rows, tau_star, final = solve_branch('quad', M=201, dtau=2.0e-5,
                                         tau_out=tau_out, checks=(2.0, 5.0))
    print(f"  --> gain crossing (linear interp): tau*_quad = {tau_star}")
    # refinement pass at doubled resolution for tau* stability
    print("  refinement (M=301, dtau=1e-5), outputs near the crossing:")
    if tau_star is not None:
        lo = max(0.5, round(tau_star - 0.5, 1))
        hi = round(tau_star + 0.5, 1)
        rows2, tau_star2, _ = solve_branch(
            'quad', M=301, dtau=1.0e-5,
            tau_out=[lo, round(tau_star, 1), hi], verbose=True)
        print(f"  --> refined tau*_quad = {tau_star2}")


if __name__ == '__main__':
    stages = sys.argv[1:] or ['CTRL', 'MAIN']
    for st in stages:
        {'CTRL': CTRL, 'MAIN': MAIN}[st]()
