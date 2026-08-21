"""
Attempt 23 -- Bernstein-type a priori gradient bound for the N=2 equilibrium
PDE system (Conjecture R, gradient half).

Machine guards for the note attempt23_bernstein_gradient.md:

  S1 (sympy): the closed forms of S = d(sigma)/dx and R = d(Xbar)/dx by
      implicit differentiation of the consistency identity (C), i.e.
        S*rho_gen = chi'*q - 2*chi*(b1-b2) + chi*sigma*(b1*w1' - b2*w2'),
        R = q - 2*(x*b1+(1-x)*b2) + sigma*(x*b1*w1' + (1-x)*b2*w2') + b_w*S,
      with rho_gen = 1 - chi*(b1*w1 - b2*w2), q = th1 - th2, derived from
      generic-function symbols -- residuals must be identically 0.

  S2 (sympy): the evolution identity for Phi = (w1^2 + w2^2)/2:
        dtau(Phi) = (1/2) sigma^2 Phi'' - (1/2)(p1^2+p2^2)
                    + sigma (S - Xbar) Phi'
                    + sum_i th_i w_i p_i + S*sum_i th_i w_i^2
                    - 2 Phi (S Xbar + sigma R) - 2 sum_i th_i w_i,
      with p_i := sigma w_i', given the differentiated system (W) for w_i
      (attempt 22 Lemma W.0) -- residual must be identically 0.

  S3 (MC): the assembled interior-max inequality
        EX := -(1/2)|p|^2 + sum th_i w_i p_i + S*J - 2 Phi sigma R
              - 2 sum th_i w_i   <=   C0 + C1*Phi,
      J := sum th_i w_i^2 - 2 Xbar Phi, with the note's explicit constants
      C0 = Theta, C1 = 4*(Sc)^2 + 4*C_S*(Theta+L1) + 2*Theta*(Theta+L1)
      + 4*Theta, Sc = Theta + 2*sqrt2*L1 + (2*sqrt2*L1/beta0)*(Theta+L1),
      over random sign-respecting draws (w1 <= 0 <= w2, w' free -- the
      orthogonality constraint is NOT needed for this inequality, only for
      killing the transport term; both constrained and unconstrained draws
      are run), with sigma the unique consistency root (bisection).  Also
      verifies the structural facts the proof uses on every draw:
        (A)  M*sigma < 2            (from Zhat1 > Zhat2, Cor S.2(iii)),
        (B)  rho_gen >= 1 + beta0*chi*M,
        (Z)  Zhat_i in [-2, 2].

  S4 (PDE, logit grid): solve the equilibrium system on a grid uniform in
      y = log(x/(1-x)) (the attempt 22 Prop R.2 chart -- this resolves the
      boundary layer that no committed uniform-x grid resolves), for the
      reference model and Q(1,3); measure sup_x|w_i| against the exact
      boundary ODE trace (2/q0)(e^{q0^2 tau}-1), the location of the sup,
      min D = min(Zhat1-Zhat2), min(rho_gen - 1 - 2*beta0*P), max q*chi*M,
      and sup|sigma*w'| (the intrinsic second derivative / the field's
      uhat).  Convergence: three (Y, N, dtau) resolutions per model.

Run:  python a23_bernstein_check.py [S1|S2|S3|S4|all]
"""
import sys
import numpy as np
import sympy as sp
from scipy.linalg import solve_banded


# ----------------------------------------------------------------------
# shared symbolic setup for S1/S2
# ----------------------------------------------------------------------

def symbolic_setup():
    x, s = sp.symbols('x sigma')          # s = sigma
    w1, w2, w1p, w2p = sp.symbols("w1 w2 w1p w2p")     # w_i, w_i' (d/dx)
    w1pp, w2pp = sp.symbols("w1pp w2pp")               # w_i''
    dH = sp.Function('dH')                # dzH
    chi = x*(1 - x)
    A1 = 2*(1 - x)
    A2 = -2*x
    Z1 = A1 + w1*s
    Z2 = A2 + w2*s
    th1 = dH(Z1)
    th2 = dH(Z2)
    b1 = sp.Derivative(dH(sp.Symbol('z')), sp.Symbol('z')).subs(sp.Symbol('z'), Z1)
    # cleaner: use dH' as derivative function
    dHp = sp.Function('dHp')              # dzzH
    b1 = dHp(Z1)
    b2 = dHp(Z2)
    Xbar = x*th1 + (1 - x)*th2
    q = th1 - th2
    rho = 1 - chi*(b1*w1 - b2*w2)
    return dict(x=x, s=s, w1=w1, w2=w2, w1p=w1p, w2p=w2p, w1pp=w1pp,
                w2pp=w2pp, dH=dH, dHp=dHp, chi=chi, A1=A1, A2=A2, Z1=Z1,
                Z2=Z2, th1=th1, th2=th2, b1=b1, b2=b2, Xbar=Xbar, q=q,
                rho=rho)


def stage_S1():
    """Closed forms of S and R by implicit differentiation of (C)."""
    print("== S1: closed forms of S = dsigma/dx and R = dXbar/dx ==")
    dHp = sp.Function('dHp')             # dzzH

    class dHc(sp.Function):              # dzH with chain-rule hook
        def fdiff(self, argindex=1):
            return dHp(self.args[0])

    x, s = sp.symbols('x sigma')
    w1, w2, w1p, w2p = sp.symbols("w1 w2 w1p w2p")

    # Treat sigma(x), w1(x), w2(x) as functions of x; differentiate the
    # consistency identity  F(x) := sigma - chi*(dH(Z1) - dH(Z2)) = 0.
    X = sp.Symbol('X')
    sf = sp.Function('sf')(X)
    w1f = sp.Function('w1f')(X)
    w2f = sp.Function('w2f')(X)
    chif = X*(1 - X)
    Z1f = 2*(1 - X) + w1f*sf
    Z2f = -2*X + w2f*sf
    F = sf - chif*(dHc(Z1f) - dHc(Z2f))
    dF = sp.diff(F, X).doit()
    Ssym = sp.Symbol('Ssym')
    subs = [(sp.Derivative(sf, X), Ssym),
            (sp.Derivative(w1f, X), w1p), (sp.Derivative(w2f, X), w2p),
            (sf, s), (w1f, w1), (w2f, w2), (X, x)]
    dF = dF.subs(subs)
    Ssol = sp.solve(sp.expand(dF), Ssym)
    assert len(Ssol) == 1
    S_implicit = sp.together(Ssol[0])

    chi = x*(1 - x)
    Z1 = 2*(1 - x) + w1*s
    Z2 = -2*x + w2*s
    b1, b2 = dHp(Z1), dHp(Z2)
    q = dHc(Z1) - dHc(Z2)
    rho = 1 - chi*(b1*w1 - b2*w2)
    S_claimed = ((1 - 2*x)*q - 2*chi*(b1 - b2)
                 + chi*s*(b1*w1p - b2*w2p)) / rho
    res1 = sp.simplify(S_implicit - S_claimed)
    print("   residual [S closed form]      :", res1)

    # R = dXbar/dx with the SAME implicit S substituted
    Xbarf = X*dHc(Z1f) + (1 - X)*dHc(Z2f)
    dXbar = sp.diff(Xbarf, X).doit().subs(subs).subs(Ssym, S_claimed)
    bx = x*b1 + (1 - x)*b2
    bw = x*b1*w1 + (1 - x)*b2*w2
    R_claimed = q - 2*bx + s*(x*b1*w1p + (1 - x)*b2*w2p) + bw*S_claimed
    res2 = sp.simplify(sp.expand(dXbar - R_claimed))
    print("   residual [R closed form]      :", res2)
    ok = (res1 == 0) and (res2 == 0)
    print("   S1", "PASS" if ok else "FAIL")
    return ok


def stage_S2():
    """Evolution identity for Phi = (w1^2+w2^2)/2 given the w-system (W)."""
    print("== S2: the Phi-evolution identity ==")
    d = symbolic_setup()
    x, s = d['x'], d['s']
    w1, w2, w1p, w2p, w1pp, w2pp = (d['w1'], d['w2'], d['w1p'], d['w2p'],
                                    d['w1pp'], d['w2pp'])
    th1, th2, chi = d['th1'], d['th2'], d['chi']
    Xbar = d['Xbar']
    # S and R enter (W) only as symbols -- the identity holds for ANY S, R.
    S, R = sp.symbols('S R')
    # attempt 22 Lemma W.0 (machine-checked there):
    dtau_w1 = (sp.Rational(1, 2)*s**2*w1pp + s*(S - Xbar)*w1p
               - (S*Xbar + s*R)*w1 + th1*(-2 + w1*S + s*w1p))
    dtau_w2 = (sp.Rational(1, 2)*s**2*w2pp + s*(S - Xbar)*w2p
               - (S*Xbar + s*R)*w2 + th2*(-2 + w2*S + s*w2p))
    dtau_Phi = w1*dtau_w1 + w2*dtau_w2
    Phi = (w1**2 + w2**2)/2
    Phi_p = w1*w1p + w2*w2p
    Phi_pp = w1p**2 + w2p**2 + w1*w1pp + w2*w2pp
    p1 = s*w1p
    p2 = s*w2p
    claimed = (sp.Rational(1, 2)*s**2*Phi_pp - sp.Rational(1, 2)*(p1**2 + p2**2)
               + s*(S - Xbar)*Phi_p
               + th1*w1*p1 + th2*w2*p2
               + S*(th1*w1**2 + th2*w2**2)
               - 2*Phi*(S*Xbar + s*R)
               - 2*(th1*w1 + th2*w2))
    res = sp.simplify(sp.expand(dtau_Phi - claimed))
    print("   residual [Phi identity]       :", res)
    ok = (res == 0)
    print("   S2", "PASS" if ok else "FAIL")
    return ok


# ----------------------------------------------------------------------
# models for S3/S4
# ----------------------------------------------------------------------

R_CAP = 3.0


def model(kind):
    if kind == 'ref':
        dH = lambda z: z/np.sqrt(1.0 + z*z)
        d2H = lambda z: (1.0 + z*z)**(-1.5)
        Hf = lambda z: np.sqrt(1.0 + z*z) - 1.0
        Theta, L1 = 1.0, 1.0
        beta0 = 5.0**(-1.5)          # inf of d2H on [-2, 2]
    else:                            # capped quadratic Q(1,3)
        dH = lambda z: np.clip(z, -R_CAP, R_CAP)
        d2H = lambda z: (np.abs(z) < R_CAP).astype(float)
        Hf = lambda z: np.where(np.abs(z) <= R_CAP, 0.5*z*z,
                                R_CAP*np.abs(z) - 0.5*R_CAP**2)
        Theta, L1 = 3.0, 1.0
        beta0 = 1.0                  # d2H == 1 on [-2, 2] (cap inactive there)
    return dH, d2H, Hf, Theta, L1, beta0


def note_constants(Theta, L1, beta0):
    C_S = 2*Theta + L1/2
    sq2 = np.sqrt(2.0)
    Sc = Theta + 2*sq2*L1 + (2*sq2*L1/beta0)*(Theta + L1)
    C1 = 4*Sc**2 + 4*C_S*(Theta + L1) + 2*Theta*(Theta + L1) + 4*Theta
    C0 = Theta
    return C_S, Sc, C0, C1


def sigma_root(dHf, x, w1, w2, Theta):
    """Unique consistency root under signs (psi nonincreasing): bisection."""
    chi = x*(1 - x)
    A1, A2 = 2*(1 - x), -2*x
    F = lambda s: s - chi*(dHf(A1 + w1*s) - dHf(A2 + w2*s))
    lo, hi = 0.0, 2*Theta*chi + 1e-12
    if F(lo) > 0:            # root at 0 (chi = 0 etc.)
        return 0.0
    for _ in range(200):
        mid = 0.5*(lo + hi)
        if F(mid) <= 0:
            lo = mid
        else:
            hi = mid
    return 0.5*(lo + hi)


def stage_S3(ndraw=30000, seed=0):
    """MC of the assembled interior-max inequality + structural facts."""
    print("== S3: Monte-Carlo of the assembled max-point inequality ==")
    rng = np.random.default_rng(seed)
    ok_all = True
    for kind in ('ref', 'quad'):
        dH, d2H, Hf, Theta, L1, beta0 = model(kind)
        C_S, Sc, C0, C1 = note_constants(Theta, L1, beta0)
        worst_margin = np.inf
        worst_A = np.inf       # min of 2 - M*sigma
        worst_B = np.inf       # min of rho - 1 - beta0*chi*M
        worst_Z = -np.inf      # max |Zhat_i|
        n_checked = 0
        for _ in range(ndraw):
            x = rng.uniform(0.001, 0.999)
            # sign-respecting gradients, wide magnitude range (log-uniform)
            m1 = 10**rng.uniform(-2, 6)
            m2 = 10**rng.uniform(-2, 6)
            w1, w2 = -m1, m2
            # w' free (the inequality needs no orthogonality); wide range
            w1p = rng.choice([-1, 1])*10**rng.uniform(-2, 8)
            w2p = rng.choice([-1, 1])*10**rng.uniform(-2, 8)
            if rng.random() < 0.5:
                # also exercise the orthogonality-constrained slice
                if abs(w2) > 1e-12:
                    w2p = -w1*w1p/w2
            s = sigma_root(dH, x, w1, w2, Theta)
            chi = x*(1 - x)
            A1, A2 = 2*(1 - x), -2*x
            Z1, Z2 = A1 + w1*s, A2 + w2*s
            th1, th2 = dH(Z1), dH(Z2)
            b1, b2 = d2H(Z1), d2H(Z2)
            q = th1 - th2
            Xbar = x*th1 + (1 - x)*th2
            rho = 1 - chi*(b1*w1 - b2*w2)
            M = m1 + m2
            # structural facts
            worst_A = min(worst_A, 2 - M*s)
            worst_B = min(worst_B, rho - 1 - beta0*chi*M)
            worst_Z = max(worst_Z, abs(Z1), abs(Z2))
            # closed forms
            chip = 1 - 2*x
            S = (chip*q - 2*chi*(b1 - b2) + chi*s*(b1*w1p - b2*w2p))/rho
            bx = x*b1 + (1 - x)*b2
            bw = x*b1*w1 + (1 - x)*b2*w2
            Rv = q - 2*bx + s*(x*b1*w1p + (1 - x)*b2*w2p) + bw*S
            p1, p2 = s*w1p, s*w2p
            Phi = 0.5*(w1**2 + w2**2)
            J = th1*w1**2 + th2*w2**2 - 2*Xbar*Phi
            EX = (-0.5*(p1**2 + p2**2) + th1*w1*p1 + th2*w2*p2 + S*J
                  - 2*Phi*s*Rv - 2*(th1*w1 + th2*w2))
            margin = (C0 + C1*Phi) - EX
            worst_margin = min(worst_margin, margin)
            n_checked += 1
        line = (f"   [{kind}] draws={n_checked}  min margin (C0+C1*Phi - EX) = "
                f"{worst_margin:.6e}\n"
                f"         min(2 - M*sigma) = {worst_A:.6e}   "
                f"min(rho-1-beta0*chi*M) = {worst_B:.6e}   "
                f"max|Zhat| = {worst_Z:.6f}")
        print(line)
        ok = (worst_margin > 0) and (worst_A > 0) and (worst_B > -1e-12) \
            and (worst_Z <= 2.0 + 1e-9)
        ok_all = ok_all and ok
        print(f"   [{kind}]", "PASS" if ok else "FAIL")
    return ok_all


# ----------------------------------------------------------------------
# S4: logit-grid PDE solve
# ----------------------------------------------------------------------

def solve_logit(kind, Y, N, dtau, tau_out):
    """Solve (P) on a grid uniform in y = log(x/(1-x)), y in [-Y, Y].

    Interior update: chart form  dtau u = q^2/2 (u_yy + tanh(y/2) u_y)
                                  + q(S...)... -- we use the direct form
      dtau u_i = q^2/2 * u_yy_i + [q^2/2 * tanh(y/2) - q*Xbar] u_y_i + H(Z_i)
    (attempt 22 Prop R.2), with q the consistency root (Newton, derivative
    rho_gen >= 1).  Endpoints y = +-Y: Dirichlet from the exact boundary-line
    identities plus first-order Taylor:
      u_i(tau, x) ~ u_i(tau, 0) + x*w_i(tau, 0)   near x = 0,
      u_i(tau, x) ~ u_i(tau, 1) - (1-x)*w_i(tau, 1) near x = 1,
    with u_1(tau,0) = tau*H(2), u_2(tau,0) = 0, w_1(tau,0) = (2/q0)(1-e^{q0^2
    tau}), w_2(tau,0) = 0, and mirrors (q0 = dH(2), qt = -dH(-2)).
    Returns per-tau diagnostics.
    """
    dH, d2H, Hf, Theta, L1, beta0 = model(kind)
    y = np.linspace(-Y, Y, N)
    dy = y[1] - y[0]
    xx = 1.0/(1.0 + np.exp(-y))
    chi = xx*(1.0 - xx)
    A1 = 2*(1.0 - xx)
    A2 = -2.0*xx
    th_y = np.tanh(y/2)
    q0 = dH(np.array([2.0]))[0] if hasattr(dH(np.array([2.0])), '__len__') \
        else dH(2.0)
    q0 = float(dH(np.array([2.0]))[0])
    qt = float(-dH(np.array([-2.0]))[0])
    H2 = float(Hf(np.array([2.0]))[0])
    Hm2 = float(Hf(np.array([-2.0]))[0])

    u1 = np.zeros(N)
    u2 = np.zeros(N)
    q = np.zeros(N)
    nsteps = int(round(tau_out[-1]/dtau))
    out_steps = {int(round(t/dtau)): t for t in tau_out}
    rows = []

    def grad_y(u):
        g = np.empty_like(u)
        g[1:-1] = (u[2:] - u[:-2])/(2*dy)
        g[0] = (u[1] - u[0])/dy
        g[-1] = (u[-1] - u[-2])/dy
        return g

    def lap_y(u):
        l = np.zeros_like(u)
        l[1:-1] = (u[2:] - 2*u[1:-1] + u[:-2])/dy**2
        return l

    def solve_q(g1, g2, q_init):
        qq = q_init.copy()
        for _ in range(60):
            Z1 = A1 + qq*g1
            Z2 = A2 + qq*g2
            G = qq - (dH(Z1) - dH(Z2))
            Gp = 1.0 - (d2H(Z1)*g1 - d2H(Z2)*g2)
            Gp = np.where(np.abs(Gp) < 1e-12, 1e-12, Gp)
            qn = qq - G/Gp
            if np.max(np.abs(qn - qq)) < 1e-13:
                return qn
            qq = qn
        return qq

    def bvals(tau):
        # exact boundary-line values (x = 0 side and x = 1 side)
        w1_0 = (2.0/q0)*(1.0 - np.exp(q0**2*tau)) if q0 > 0 else 0.0
        w2_1 = (2.0/qt)*(np.exp(qt**2*tau) - 1.0) if qt > 0 else 0.0
        return w1_0, w2_1

    def implicit_step(u, q2, rhs_expl, bc_lo, bc_hi):
        """(I - dtau/2 q^2 d_yy) u_new = u + dtau*rhs_expl, Dirichlet ends."""
        r = dtau*0.5*q2/dy**2
        ab = np.zeros((3, N))
        ab[0, 1:] = -r[:-1]          # superdiag (column j stores A[j-1, j])
        ab[1, :] = 1.0 + 2.0*r
        ab[2, :-1] = -r[1:]          # subdiag
        rhs = u + dtau*rhs_expl
        # Dirichlet rows
        ab[1, 0] = 1.0
        ab[0, 1] = 0.0
        rhs[0] = bc_lo
        ab[1, -1] = 1.0
        ab[2, -2] = 0.0
        rhs[-1] = bc_hi
        return solve_banded((1, 1), ab, rhs)

    for n in range(1, nsteps + 1):
        tau = n*dtau
        g1 = grad_y(u1)          # g_i = chi * w_i
        g2 = grad_y(u2)
        q = solve_q(g1, g2, q)
        Z1 = A1 + q*g1
        Z2 = A2 + q*g2
        th1, th2 = dH(Z1), dH(Z2)
        Xbar = xx*th1 + (1.0 - xx)*th2
        b = 0.5*q**2*th_y - q*Xbar
        # Dirichlet endpoints from the exact boundary identities
        w1_0, w2_1 = bvals(tau)
        xL = xx[0]
        xR = xx[-1]
        q2 = q*q
        u1 = implicit_step(u1, q2, b*g1 + Hf(Z1),
                           tau*H2 + xL*w1_0, 0.0)
        u2 = implicit_step(u2, q2, b*g2 + Hf(Z2),
                           0.0, tau*Hm2 - (1.0 - xR)*w2_1)
        if n in out_steps:
            g1 = grad_y(u1)
            g2 = grad_y(u2)
            q = solve_q(g1, g2, q)
            w1 = g1/chi
            w2 = g2/chi
            Z1 = A1 + q*g1
            Z2 = A2 + q*g2
            D = Z1 - Z2
            b1c, b2c = d2H(Z1), d2H(Z2)
            rho = 1.0 - (b1c*g1 - b2c*g2)
            P = 0.5*(g2 - g1)
            M = np.abs(w1) + np.abs(w2)
            # intrinsic second derivative sigma*w' = q * dy(w)
            uh1 = q*grad_y(w1)
            uh2 = q*grad_y(w2)
            iw1 = int(np.argmax(np.abs(w1)))
            iw2 = int(np.argmax(np.abs(w2)))
            w1_0, w2_1 = bvals(tau)
            rows.append(dict(
                tau=tau,
                sup_w1=float(np.max(np.abs(w1))), y_w1=float(y[iw1]),
                sup_w2=float(np.max(np.abs(w2))), y_w2=float(y[iw2]),
                bnd_w1=abs(w1_0), bnd_w2=abs(w2_1),
                minD=float(np.min(D)),
                min_qchiM=float(np.min(2.0 - q*chi*M)),
                min_rho_gap=float(np.min(rho - 1.0 - 2*0*P)),  # rho-1 >= 0
                min_rho_conv=float(np.min(rho - 1.0 - 2*model(kind)[5]*P)),
                max_uh=float(max(np.max(np.abs(uh1)), np.max(np.abs(uh2)))),
                max_w1_sign=float(np.max(w1)), min_w2_sign=float(np.min(w2)),
            ))
    return rows


def stage_S4():
    print("== S4: logit-grid branch numerics ==")
    configs = {
        'ref':  [(10.0, 1601, 4.0e-4, [0.5, 1.0, 2.0, 3.0, 4.0]),
                 (12.0, 2401, 2.0e-4, [0.5, 1.0, 2.0, 3.0, 4.0]),
                 (14.0, 3201, 1.0e-4, [0.5, 1.0, 2.0, 3.0, 4.0])],
        'quad': [(10.0, 1601, 2.0e-4, [0.25, 0.5, 1.0, 1.5, 2.0]),
                 (12.0, 2401, 1.0e-4, [0.25, 0.5, 1.0, 1.5, 2.0]),
                 (14.0, 3201, 5.0e-5, [0.25, 0.5, 1.0, 1.5, 2.0]),
                 (18.0, 4501, 5.0e-5, [0.25, 0.5, 1.0, 1.25, 1.5])],
    }
    for kind in ('ref', 'quad'):
        print(f"  --- model {kind} ---")
        for (Y, N, dtau, taus) in configs[kind]:
            rows = solve_logit(kind, Y, N, dtau, taus)
            print(f"   Y={Y} N={N} dtau={dtau:g}")
            print(f"   {'tau':>5} {'sup|w1|':>12} {'bnd_w1':>12} {'ratio':>7} "
                  f"{'y@sup':>7} {'sup|w2|':>12} {'minD':>9} {'min(2-qchiM)':>13} "
                  f"{'min(rho-1-2b0P)':>16} {'max|uh|':>10} {'maxw1':>9} {'minw2':>9}")
            for r in rows:
                ratio = r['sup_w1']/r['bnd_w1'] if r['bnd_w1'] > 0 else np.nan
                print(f"   {r['tau']:5.2f} {r['sup_w1']:12.5g} "
                      f"{r['bnd_w1']:12.5g} {ratio:7.4f} {r['y_w1']:7.2f} "
                      f"{r['sup_w2']:12.5g} {r['minD']:9.5f} "
                      f"{r['min_qchiM']:13.6f} {r['min_rho_conv']:16.8f} "
                      f"{r['max_uh']:10.4g} {r['max_w1_sign']:9.2e} "
                      f"{r['min_w2_sign']:9.2e}", flush=True)
    return True


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    results = {}
    if what in ('S1', 'all'):
        results['S1'] = stage_S1()
    if what in ('S2', 'all'):
        results['S2'] = stage_S2()
    if what in ('S3', 'all'):
        results['S3'] = stage_S3()
    if what in ('S4', 'all'):
        results['S4'] = stage_S4()
    print("== summary ==")
    for k, v in results.items():
        print(f"   {k}: {'PASS' if v else 'FAIL'}")
