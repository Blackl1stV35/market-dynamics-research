"""
Attempt 21 -- symbolic machine checks for the realizable-slice (class-R) variational
system: the general-position linearization of the N=2 [QZ] equilibrium system at a
single equilibrium (attempt 20 Definition 5.1's class R, made concrete), its
decoupling weight rho_gen = 1 - psi', the generalized Riccati system (Q_R), and the
verification identity that gives rigidity given an admissible variational field.

Stages (run: python a21_symbolic.py [S1|S2|S3|S4|ALL]):
  S1: the general-position variational system -- reduction to (e,d,s,delta,sigmaY)
      coordinates, the freeze specialization (x=1/2, th1=-th2, b1=b2) reproduces
      attempt 2 SS1.1's frozen system with abar = thetabar (the diagonal), and the
      RG.4 lost couplings are present in general position.
  S2: the D-solve: the linear system for the generated integrands DeltaZ^i = D^i xi,
      its determinant rho_gen = 1 - x(1-x)(b1*U1 - b2*U2) = 1 - psi'(attempt 1
      Lemma 6.1's consistency-map derivative, evaluated at w_i = U^i), and the
      closed forms S = (p0 + p1*uh1 + p2*uh2)/rho_gen, D^i = U^i S + uh^i.
  S3: the verification identity: for an ARBITRARY (H4)-solution parametrized by
      (xi, nu1, nu2), Lambda^i := DeltaY^i - U^i xi has
        integrand(Lambda^i) = [(I - U (x) p) nu]^i          (exactly; xi-free)
        drift(Lambda^i)     = Mtilde^i_j nu^j               (exactly; xi-free)
      given the field solves (Q_R).  Both residuals must be identically 0 in all
      jet variables.  Mtilde is printed.
  S4: the sign fact: rho_gen >= 1 under U1 <= 0 <= U2, b_i >= 0 (belief-
      monotonicity + convexity) -- symbolic decomposition + grid check; and the
      frozen-slice dictionary rho_gen|_freeze = 1 - (b/2) U_frozen = attempt 2-8's
      rho, via U_frozen = (U1 - U2)/2.

House rule: every check must print an identically-zero residual (or an explicit
inequality certificate); no numerical tolerance on symbolic stages.
"""
import sys
import sympy as sp

# ----------------------------------------------------------------------------
# shared symbols
# ----------------------------------------------------------------------------
# coefficients along the equilibrium (all progressively measurable processes):
th1, th2 = sp.symbols('theta1 theta2', real=True)          # rates dH(Zhat^i)
b1, b2 = sp.symbols('beta1 beta2', real=True)              # d2H(Zhat^i) >= 0
X = sp.symbols('x', real=True)                             # posterior X^1_t
# variational unknowns (arbitrary solution):
xi, Z1, Z2 = sp.symbols('xi DZ1 DZ2', real=True)           # DeltaX^1, DeltaZ^i
nu1, nu2 = sp.symbols('nu1 nu2', real=True)
# field:
U1, U2, uh1, uh2, u1d, u2d = sp.symbols('U1 U2 uhat1 uhat2 udrift1 udrift2',
                                        real=True)

# derived equilibrium quantities
Xbar = X*th1 + (1 - X)*th2
sig_eq = X*(1 - X)*(th1 - th2)      # equilibrium forward diffusion of X^1

def var_quantities(xi_, Z1_, Z2_):
    """DeltaXbar and Deltasigma^1 of the exact variational system, from the
    coalescence limit of attempt 1 SS3 (alpha^i -> theta^i, beta^i -> d2H,
    Xtilde^i -> X^i, sigmatilde^i -> sigma^i)."""
    dZh1 = Z1_ - 2*xi_          # DeltaZhat^1 = DeltaZ^1 - v.DeltaX, v.DeltaX = 2 xi
    dZh2 = Z2_ - 2*xi_
    dXbar = xi_*th1 - xi_*th2 + X*b1*dZh1 + (1 - X)*b2*dZh2
    dsig1 = xi_*(th1 - Xbar) + X*(b1*dZh1 - dXbar)
    return sp.expand(dXbar), sp.expand(dsig1)

dXbar, dsig1 = var_quantities(xi, Z1, Z2)

# forward drift of xi:  dxi = dsig1 dB - [dsig1*Xbar + sig_eq*dXbar] dt
fwd_drift = sp.expand(-(dsig1*Xbar + sig_eq*dXbar))
# backward drifts:  d DeltaY^i = -th_i (Z_i - 2 xi) dt + Z_i dB
bwd_drift1 = sp.expand(-th1*(Z1 - 2*xi))
bwd_drift2 = sp.expand(-th2*(Z2 - 2*xi))


def S1():
    print("="*78)
    print("S1: the general-position variational system, its reduction, the freeze")
    print("="*78)
    d = sp.symbols('d', real=True)   # DZ1 - DZ2
    s = sp.symbols('s', real=True)   # DZ1 + DZ2
    e = 2*xi
    sub_ds = {Z1: (s + d)/2, Z2: (s - d)/2}

    # (a) reduction of DeltaXbar
    bx = X*b1 + (1 - X)*b2
    bd = X*b1 - (1 - X)*b2
    dXbar_ds = sp.expand(dXbar.subs(sub_ds))
    dXbar_claim = sp.expand(e*((th1 - th2)/2 - bx) + sp.Rational(1, 2)*bx*s
                            + sp.Rational(1, 2)*bd*d)
    print("  (a) DeltaXbar reduction residual:",
          sp.simplify(dXbar_ds - dXbar_claim))

    # (b) backward drifts in (d,s):  the RG.4 general-position display with
    #     alpha^i = theta^i (the diagonal constraint, RG.1)
    ddelta_drift = sp.expand((bwd_drift1 - bwd_drift2).subs(sub_ds))
    ddelta_claim = sp.expand(-((th1 - th2)/2*s + (th1 + th2)/2*d - (th1 - th2)*e))
    print("  (b) delta_Y-drift (RG.4 display, alpha=theta) residual:",
          sp.simplify(ddelta_drift - ddelta_claim))
    dsigY_drift = sp.expand((bwd_drift1 + bwd_drift2).subs(sub_ds))
    dsigY_claim = sp.expand(-((th1 + th2)/2*s + (th1 - th2)/2*d - (th1 + th2)*e))
    print("      sigma_Y-drift general-position residual:",
          sp.simplify(dsigY_drift - dsigY_claim))

    # (c) freeze specialization: X=1/2, th1=tb, th2=-tb, b1=b2=bb  ==> attempt 2
    #     SS1.1's system with abar = tb (the diagonal slice of the frozen class)
    tb, bb = sp.symbols('thetabar betabar', real=True)
    freeze = {X: sp.Rational(1, 2), th1: tb, th2: -tb, b1: bb, b2: bb}
    dXbar_f = sp.expand(dXbar_ds.subs(freeze))
    dXbar_frozen_claim = sp.expand((tb - bb)*e + sp.Rational(1, 2)*bb*s)
    print("  (c) freeze: DeltaXbar - [(th-b)e + b s/2] =",
          sp.simplify(dXbar_f - dXbar_frozen_claim))
    dsig1_f = sp.expand(dsig1.subs(sub_ds).subs(freeze))
    print("      freeze: Deltasigma^1 - (b/4) d =",
          sp.simplify(dsig1_f - bb*d/4))
    fwd_f = sp.expand(fwd_drift.subs(sub_ds).subs(freeze))
    # attempt 2: d(DeltaX^1) drift = -(1/2)*thetabar*[(tb-bb)e + bb s/2]  (=1/2 of e-drift)
    kappa = tb*(tb - bb)
    fwd_frozen_claim = sp.expand(-(kappa*e + sp.Rational(1, 2)*tb*bb*s)/2)
    print("      freeze: xi-drift - [-(kappa e + th b s/2)/2] =",
          sp.simplify(fwd_f - fwd_frozen_claim))
    bwd1_f = sp.expand(bwd_drift1.subs(sub_ds).subs(freeze))
    # frozen (B-)+(B+) combination for DeltaY^1 with abar = tb:
    #   dDY1 drift = -(tb)(DZ1 - e)  [i.e. the diagonal abar=thetabar frozen system]
    bwd1_claim = sp.expand(-tb*((s + d)/2 - e))
    print("      freeze: DeltaY^1-drift - [-th(DZ1 - e)] =",
          sp.simplify(bwd1_f - bwd1_claim))

    # (d) the RG.4 lost couplings are PRESENT off the freeze:
    dcoeff = sp.simplify(sp.expand(ddelta_drift).coeff(d))
    print("  (d) general-position delta_Y-drift d-coefficient  =", dcoeff,
          "   [-(th1+th2)/2; frozen class sets this to 0]")
    scoeff_fwd = sp.simplify(sp.expand(fwd_drift.subs(sub_ds)).coeff(d))
    print("      general-position xi-drift d-coefficient       =",
          sp.factor(scoeff_fwd), "   [nonzero off the freeze]")


def d_solve():
    """Return p0,p1,p2, r0,r1,r2, rho, S, D1, D2 (the generated-integrand solve)."""
    p0 = sp.expand(sp.diff(dsig1, xi))
    p1 = sp.expand(sp.diff(dsig1, Z1))
    p2 = sp.expand(sp.diff(dsig1, Z2))
    r0 = sp.expand(sp.diff(dXbar, xi))
    r1 = sp.expand(sp.diff(dXbar, Z1))
    r2 = sp.expand(sp.diff(dXbar, Z2))
    rho = sp.expand(1 - p1*U1 - p2*U2)
    S = (p0 + p1*uh1 + p2*uh2)/rho
    D1 = U1*S + uh1
    D2 = U2*S + uh2
    return p0, p1, p2, r0, r1, r2, rho, S, D1, D2


def S2():
    print("="*78)
    print("S2: the D-solve, rho_gen = 1 - psi', and the closed forms")
    print("="*78)
    p0, p1, p2, r0, r1, r2, rho, S, D1, D2 = d_solve()
    print("  p1 =", sp.factor(p1), "   p2 =", sp.factor(p2))
    print("  rho_gen =", sp.factor(rho))
    # (a) rho_gen = 1 - x(1-x)(b1 U1 - b2 U2)  = 1 - psi'(Lemma 6.1, w_i -> U_i)
    psi_prime = X*(1 - X)*(b1*U1 - b2*U2)
    print("  (a) rho_gen - (1 - psi') residual:",
          sp.simplify(rho - (1 - psi_prime)))
    # (b) the linear system: DeltaZ^i = U^i*Deltasigma^1 + uhat^i*xi with
    #     DeltaZ = D xi must be solved exactly by (S, D1, D2):
    Dsig_gen = sp.expand(dsig1.subs({Z1: D1*xi, Z2: D2*xi}))
    res1 = sp.simplify(sp.together(D1*xi - (U1*Dsig_gen + uh1*xi)))
    res2 = sp.simplify(sp.together(D2*xi - (U2*Dsig_gen + uh2*xi)))
    print("  (b) integrand-matching residuals (must be 0):", res1, ",", res2)
    # (c) S is the generated Deltasigma^1/xi:
    print("  (c) S - Deltasigma^1/xi residual:",
          sp.simplify(sp.together(S*xi - Dsig_gen)))
    # (d) determinant of (I - U (x) p) is rho_gen:
    Mmat = sp.Matrix([[1 - U1*p1, -U1*p2], [-U2*p1, 1 - U2*p2]])
    print("  (d) det(I - U(x)p) - rho_gen residual:",
          sp.simplify(Mmat.det() - rho))


def S3():
    print("="*78)
    print("S3: the verification identity (rigidity engine) for class R")
    print("="*78)
    p0, p1, p2, r0, r1, r2, rho, S, D1, D2 = d_solve()
    R = r0 + r1*D1 + r2*D2
    # (Q_R): the drift equations of the field
    QR1 = U1*(S*Xbar + sig_eq*R) - uh1*S - th1*(D1 - 2)
    QR2 = U2*(S*Xbar + sig_eq*R) - uh2*S - th2*(D2 - 2)

    # arbitrary solution: DeltaZ^i = nu^i + D^i xi
    Z1a = nu1 + D1*xi
    Z2a = nu2 + D2*xi
    dXbar_a, dsig1_a = var_quantities(xi, Z1a, Z2a)

    # integrand of Lambda^i = DeltaZ^i - U^i*Deltasigma^1 - uhat^i*xi
    int1 = sp.together(Z1a - U1*dsig1_a - uh1*xi)
    int2 = sp.together(Z2a - U2*dsig1_a - uh2*xi)
    int1_claim = nu1 - U1*(p1*nu1 + p2*nu2)
    int2_claim = nu2 - U2*(p1*nu1 + p2*nu2)
    print("  (a) integrand(Lambda^1) - [(I-U(x)p)nu]^1 residual:",
          sp.simplify(int1 - int1_claim))
    print("      integrand(Lambda^2) - [(I-U(x)p)nu]^2 residual:",
          sp.simplify(int2 - int2_claim))

    # drift of Lambda^i, with u^i := (Q_R)^i substituted
    dr1 = sp.together(-th1*(Z1a - 2*xi) + U1*(dsig1_a*Xbar + sig_eq*dXbar_a)
                      - QR1*xi - uh1*dsig1_a)
    dr2 = sp.together(-th2*(Z2a - 2*xi) + U2*(dsig1_a*Xbar + sig_eq*dXbar_a)
                      - QR2*xi - uh2*dsig1_a)
    # xi-coefficient must vanish identically:
    print("  (b) d/dxi drift(Lambda^1) residual:",
          sp.simplify(sp.diff(sp.expand(sp.together(dr1).as_numer_denom()[0]
                                        / sp.together(dr1).as_numer_denom()[1]), xi)))
    # cleaner: expand over common denominator and take xi-coefficient of numerator
    n1, dd1 = sp.fraction(sp.together(dr1))
    n2, dd2 = sp.fraction(sp.together(dr2))
    print("      [numerator route] xi-coeff of drift(Lambda^1):",
          sp.simplify(sp.expand(n1).coeff(xi, 1)))
    print("      [numerator route] xi-coeff of drift(Lambda^2):",
          sp.simplify(sp.expand(n2).coeff(xi, 1)))

    # and the remaining drift must be  Mtilde nu  with
    #   Mtilde^i_j = -th_i delta_ij + U^i(Xbar p_j + sig_eq r_j) - uh^i p_j
    Mt = sp.zeros(2, 2)
    ths = [th1, th2]; Us = [U1, U2]; uhs = [uh1, uh2]
    ps = [p1, p2]; rs = [r1, r2]
    for i in range(2):
        for j in range(2):
            Mt[i, j] = (-ths[i]*sp.eye(2)[i, j] + Us[i]*(Xbar*ps[j] + sig_eq*rs[j])
                        - uhs[i]*ps[j])
    drift_claim1 = Mt[0, 0]*nu1 + Mt[0, 1]*nu2
    drift_claim2 = Mt[1, 0]*nu1 + Mt[1, 1]*nu2
    print("  (c) drift(Lambda^1) - Mtilde^1.nu residual:",
          sp.simplify(dr1 - drift_claim1))
    print("      drift(Lambda^2) - Mtilde^2.nu residual:",
          sp.simplify(dr2 - drift_claim2))
    print("  Mtilde (bounded whenever U, uhat in Linf; no rho_gen anywhere):")
    for i in range(2):
        for j in range(2):
            print(f"    Mtilde[{i+1},{j+1}] =", sp.factor(sp.expand(Mt[i, j])))


def S4():
    print("="*78)
    print("S4: signs -- rho_gen >= 1 under belief-monotonicity; frozen dictionary")
    print("="*78)
    p0, p1, p2, r0, r1, r2, rho, S, D1, D2 = d_solve()
    # rho_gen = 1 - x(1-x) b1 U1 + x(1-x) b2 U2:  with x in [0,1], b_i >= 0,
    # U1 <= 0 <= U2 each of the two subtracted terms is <= 0 / added >= 0:
    expr = sp.expand(rho - 1)
    print("  rho_gen - 1 =", sp.factor(expr),
          "  [= -x(1-x) b1 U1 + x(1-x) b2 U2 >= 0 under U1<=0<=U2, b_i>=0]")
    # decomposition certificate:
    dec = sp.simplify(expr - (X*(1 - X)*b1*(-U1) + X*(1 - X)*b2*U2))
    print("  decomposition residual (must be 0):", dec)
    # grid check
    import itertools, random
    random.seed(0)
    worst = 10.0
    for _ in range(200000):
        xv = random.random()
        b1v, b2v = random.uniform(0, 5), random.uniform(0, 5)
        U1v, U2v = -random.uniform(0, 10), random.uniform(0, 10)
        r = 1 - xv*(1 - xv)*(b1v*U1v - b2v*U2v)
        worst = min(worst, r)
    print("  grid check over 2e5 random sign-respecting draws: min rho_gen =",
          worst, " (>= 1 required)")
    # frozen dictionary: at the freeze rho_gen = 1 - (b/2) U_frozen,
    # U_frozen := (U1-U2)/2  (delta_Y = U_frozen e, e = 2 xi)
    tb, bb = sp.symbols('thetabar betabar', real=True)
    freeze = {X: sp.Rational(1, 2), b1: bb, b2: bb, th1: tb, th2: -tb}
    rho_f = sp.expand(rho.subs(freeze))
    Ufro = (U1 - U2)/2
    print("  freeze: rho_gen - (1 - (b/2) U_frozen) residual:",
          sp.simplify(rho_f - (1 - sp.Rational(1, 2)*bb*Ufro)))


if __name__ == '__main__':
    stages = sys.argv[1:] or ['ALL']
    todo = {'S1': S1, 'S2': S2, 'S3': S3, 'S4': S4}
    if 'ALL' in stages:
        stages = ['S1', 'S2', 'S3', 'S4']
    for st in stages:
        todo[st]()
