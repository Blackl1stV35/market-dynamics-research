"""
Attempt 25 -- the quadratic family Q(c,R) (R > 2, cap inactive on the
operating range, beta := 1/c = d2H, H3 = H4 = 0): exact structural
collapse of the Zhat/zeta system in the logit chart, machine-checked.

All checks are FULLY ON-SHELL for this family: the consistency root has
the explicit closed form
    sigma = 2*chi*beta / (1 + chi*beta*M),   M := w2 - w1,
(solve sigma = chi*beta*(Zhat1 - Zhat2) = chi*beta*(2 - M*sigma)), so
every identity below is verified as a literal rational-function identity
in (x, beta, w1, w2) and the w-jet -- no abbreviation of theta/beta into
independent symbols anywhere (stronger than the a24 abbreviated checks,
possible only because H is quadratic).

Checks:
  P1  rho = N1 = N2 = 1 + chi*beta*M  (the a24 weight collapse), and the
      closed forms  B1 = sigma*q*(1-x)*zeta1 - 2*sigma*Xbar,
                    B2 = -sigma*q*x*zeta2   - 2*sigma*Xbar   on-shell.
  P2  chart collapse: (1/2)sigma^2*dx(zeta_i) + B_i equals
        (1/2)q^2*[dy^2 Zhat_i (+/-) dy Zhat_i] - 2*sigma*Xbar
      with dy = chi*dx, i.e. drift coefficient EXACTLY +-(1/2)q^2.
  P3  the eta-evolution (eta_i := chi*zeta_i = dy Zhat_i):
        dtau eta_1 = (1/2)q^2 chi^2 dxx(eta1)
                     + [ (1/2)q^2 chi chi' + chi((1/2)q^2 + q*beta*delta) ] dx(eta1)
                     + q*beta*delta*eta1 + F,
        dtau eta_2 = same with (1/2)q^2 -> -(1/2)q^2 in the drift bracket
                     and -q*beta*delta*eta2,
      where delta := eta1 - eta2 and
        F = -2*beta^2*chi*[ chi'*Dg*Zb + chi*Dg^2
                            + (Zb + x*Dg)*eta1 + ((1-x)*Dg - Zb)*eta2 ],
        Dg := Zhat1 - Zhat2,  Zb := x*Zhat1 + (1-x)*Zhat2.
      Verified against the machine total derivative chi*Dx(dtau Zhat_i).
  P4  (D,Sigma) form: dtau D = (1/2)q^2( dy^2 D + dy Sigma ) exactly
      (the source -2*sigma*Xbar cancels), and
      sigma*Xbar = (1/2)*beta^2*chi*Dg*(Sigma - chi'*Dg).
  P5  phi-conjugation kills the zeroth order: with phi1 := x^2*zeta1,
      phi2 := (1-x)^2*zeta2,
        dtau phi1 = (1/2)q^2 chi^2 dxx(phi1)
                    + [ (1/2)q^2 chi chi' + chi(q*beta*delta - (1/2)q^2) ] dx(phi1)
                    + G1,       G1 = (x^2/chi)*F      (NO phi1-term),
        dtau phi2 = mirror with +(1/2)q^2 in the bracket,
                    G2 = ((1-x)^2/chi)*F.
  P6  the collected C0_1 for this family: cubic part = 0, quadratic part
      = 2*beta*q*x*(1-x)^2 * zeta1*(zeta1 - zeta2)  (attempt 24 SS8.2's
      recorded coefficient), verified from the machine C0.
  P7  time-rescaling: RHS of the Zhat-system is beta^2 * (beta-free
      expression of the state jet); hence Q(c,R) for all c is ONE system
      up to tau -> beta^2*tau.

Run:  python a25_quad_chart.py
"""
import sympy as sp


def build():
    x, s, b = sp.symbols('x sigma beta', positive=True)
    w1, w2 = sp.symbols('w1 w2')
    w1x, w2x, w1xx, w2xx, w1xxx, w2xxx = sp.symbols(
        'w1x w2x w1xx w2xx w1xxx w2xxx')

    chi = x*(1 - x)
    A1 = 2*(1 - x)
    A2 = -2*x
    Z1 = A1 + w1*s
    Z2 = A2 + w2*s
    th1, th2 = b*Z1, b*Z2          # dH(z) = beta*z on the operating range
    q = th1 - th2
    Xbar = x*th1 + (1 - x)*th2

    sx, sxx, sxxx = sp.symbols('sx sxx sxxx')
    ximg = {w1: w1x, w2: w2x, w1x: w1xx, w2x: w2xx, w1xx: w1xxx,
            w2xx: w2xxx, s: sx, sx: sxx, sxx: sxxx}

    def Dx(e):
        out = sp.diff(e, x)
        for a_, b_ in ximg.items():
            out = out + sp.diff(e, a_)*b_
        return out

    # implicit solves of the consistency identity (C): sigma = chi*(th1-th2)
    C = s - chi*(th1 - th2)
    C1 = Dx(C)
    S_expr = sp.together(sp.solve(C1, sx)[0])
    C2 = Dx(C1)
    Sx_expr = sp.together(sp.solve(C2.subs(sx, S_expr), sxx)[0])
    C3 = Dx(C2)
    Sxx_expr = sp.together(sp.solve(
        C3.subs(sxx, Sx_expr).subs(sx, S_expr), sxxx)[0])

    # tau-derivatives: Lemma W.0 for w_i, consistency for sigma_t
    def W_rhs(wi, wix, wixx, thi):
        return (sp.Rational(1, 2)*s**2*wixx + s*(sx - Xbar)*wix
                - (sx*Xbar + s*Dx(Xbar))*wi + thi*(-2 + wi*sx + s*wix))

    w1t = W_rhs(w1, w1x, w1xx, th1)
    w2t = W_rhs(w2, w2x, w2xx, th2)
    st = sp.symbols('st')
    Ct = st - chi*(b*(w1t*s + w1*st) - b*(w2t*s + w2*st))
    st_expr = sp.together(sp.solve(Ct, st)[0])

    zeta1 = Dx(Z1)
    zeta2 = Dx(Z2)

    # on-shell closed form of the root for the quadratic family:
    #   sigma*(1 + chi*b*(w2-w1)) = 2*chi*b
    M = w2 - w1
    sig_cf = 2*chi*b/(1 + chi*b*M)

    return dict(x=x, s=s, b=b, w1=w1, w2=w2, chi=chi, A1=A1, A2=A2,
                Z1=Z1, Z2=Z2, q=q, Xbar=Xbar, Dx=Dx, S_expr=S_expr,
                Sx_expr=Sx_expr, Sxx_expr=Sxx_expr, w1t=w1t, w2t=w2t,
                st_expr=st_expr, zeta1=zeta1, zeta2=zeta2, sig_cf=sig_cf,
                M=M, sx=sx, sxx=sxx, sxxx=sxxx)


def onshell(e, d):
    """substitute the implicit jet solves, then the closed-form root."""
    e = e.subs(d['sxxx'], d['Sxx_expr'])
    for _ in range(3):
        e = e.subs(d['sxx'], d['Sx_expr']).subs(d['sx'], d['S_expr'])
    return sp.cancel(sp.together(e.subs(d['s'], d['sig_cf'])))


def main():
    d = build()
    x, s, b, w1, w2 = d['x'], d['s'], d['b'], d['w1'], d['w2']
    chi, Z1, Z2, q, Xbar = d['chi'], d['Z1'], d['Z2'], d['q'], d['Xbar']
    Dx = d['Dx']
    zeta1, zeta2 = d['zeta1'], d['zeta2']
    chip = 1 - 2*x

    # ---------------- P1: weight collapse + closed B_i ----------------
    print("== P1: rho = N = 1 + chi*beta*M, closed forms of B_i ==")
    rho = 1 - chi*(b*w1 - b*w2)
    N = 1 + chi*b*d['M']
    print("   rho - (1+chi*beta*M):", sp.simplify(rho - N))

    B1 = d['w1']*d['st_expr'] + s*d['w1t'] - sp.Rational(1, 2)*s**2*Dx(zeta1)
    B2 = d['w2']*d['st_expr'] + s*d['w2t'] - sp.Rational(1, 2)*s**2*Dx(zeta2)
    B1_claim = s*q*(1 - x)*zeta1 - 2*s*Xbar
    B2_claim = -s*q*x*zeta2 - 2*s*Xbar
    r1 = sp.simplify(onshell(B1 - B1_claim, d))
    r2 = sp.simplify(onshell(B2 - B2_claim, d))
    print("   residual [B1 = sigma*q*(1-x)*zeta1 - 2*sigma*Xbar]:", r1)
    print("   residual [B2 = -sigma*q*x*zeta2   - 2*sigma*Xbar]:", r2)

    # ---------------- P2: the chart collapse --------------------------
    print()
    print("== P2: chart collapse, drift exactly +-(1/2)q^2 ==")
    # dtau Zhat_i = (1/2)sigma^2*dx(zeta_i) + B_i  should equal
    # (1/2)q^2*[chi*(chip*zeta_i + chi*dx zeta_i) +- chi*zeta_i] - 2 s Xbar
    lhs1 = sp.Rational(1, 2)*s**2*Dx(zeta1) + B1
    rhs1 = (sp.Rational(1, 2)*q**2*(chi*(chip*zeta1 + chi*Dx(zeta1))
                                    + chi*zeta1) - 2*s*Xbar)
    lhs2 = sp.Rational(1, 2)*s**2*Dx(zeta2) + B2
    rhs2 = (sp.Rational(1, 2)*q**2*(chi*(chip*zeta2 + chi*Dx(zeta2))
                                    - chi*zeta2) - 2*s*Xbar)
    print("   residual [Zhat1: dy^2 + dy]:", sp.simplify(onshell(lhs1 - rhs1, d)))
    print("   residual [Zhat2: dy^2 - dy]:", sp.simplify(onshell(lhs2 - rhs2, d)))

    # ---------------- P3: the eta-evolution ---------------------------
    print()
    print("== P3: eta-evolution (the equation Theorems Q.3/Q.3' run on) ==")
    eta1 = chi*zeta1
    eta2 = chi*zeta2
    delta = eta1 - eta2
    Dg = Z1 - Z2
    Zb = x*Z1 + (1 - x)*Z2
    F = -2*b**2*chi*(chip*Dg*Zb + chi*Dg**2
                     + (Zb + x*Dg)*eta1 + ((1 - x)*Dg - Zb)*eta2)

    lhs_e1 = chi*Dx(lhs1)                     # chi * dtau(zeta1), Schwarz at jet level
    rhs_e1 = (sp.Rational(1, 2)*q**2*chi**2*Dx(Dx(eta1))
              + (sp.Rational(1, 2)*q**2*chi*chip
                 + chi*(sp.Rational(1, 2)*q**2 + q*b*delta))*Dx(eta1)
              + q*b*delta*eta1 + F)
    print("   residual [eta1-equation]:", sp.simplify(onshell(lhs_e1 - rhs_e1, d)))

    lhs_e2 = chi*Dx(lhs2)
    rhs_e2 = (sp.Rational(1, 2)*q**2*chi**2*Dx(Dx(eta2))
              + (sp.Rational(1, 2)*q**2*chi*chip
                 + chi*(-sp.Rational(1, 2)*q**2 + q*b*delta))*Dx(eta2)
              - q*b*delta*eta2 + F)
    print("   residual [eta2-equation]:", sp.simplify(onshell(lhs_e2 - rhs_e2, d)))

    # ---------------- P4: (D, Sigma) form ------------------------------
    print()
    print("== P4: (D,Sigma) variables ==")
    Sg = Z1 + Z2
    lhs_D = lhs1 - lhs2         # dtau D
    rhs_D = sp.Rational(1, 2)*q**2*(chi*(chip*Dx(Dg) + chi*Dx(Dx(Dg)))
                                    + chi*Dx(Sg))
    print("   residual [dtau D = (1/2)q^2 (dy^2 D + dy Sigma)]:",
          sp.simplify(onshell(lhs_D - rhs_D, d)))
    r_sx = sp.simplify(onshell(
        s*Xbar - sp.Rational(1, 2)*b**2*chi*Dg*(Sg - chip*Dg), d))
    print("   residual [sigma*Xbar = (1/2)beta^2*chi*D*(Sigma-chi'*D)]:", r_sx)

    # ---------------- P5: phi-conjugation ------------------------------
    print()
    print("== P5: phi = (x^2 zeta1, (1-x)^2 zeta2): no zeroth-order term ==")
    phi1 = x**2*zeta1
    lhs_p1 = x**2*Dx(lhs1)                    # dtau phi1
    rhs_p1 = (sp.Rational(1, 2)*q**2*chi**2*Dx(Dx(phi1))
              + (sp.Rational(1, 2)*q**2*chi*chip
                 + chi*(q*b*delta - sp.Rational(1, 2)*q**2))*Dx(phi1)
              + (x**2/chi)*F)
    print("   residual [phi1-equation]:", sp.simplify(onshell(lhs_p1 - rhs_p1, d)))

    phi2 = (1 - x)**2*zeta2
    lhs_p2 = (1 - x)**2*Dx(lhs2)
    rhs_p2 = (sp.Rational(1, 2)*q**2*chi**2*Dx(Dx(phi2))
              + (sp.Rational(1, 2)*q**2*chi*chip
                 + chi*(q*b*delta + sp.Rational(1, 2)*q**2))*Dx(phi2)
              + ((1 - x)**2/chi)*F)
    print("   residual [phi2-equation]:", sp.simplify(onshell(lhs_p2 - rhs_p2, d)))

    # ---------------- P6: collected C0_1 -------------------------------
    print()
    print("== P6: collected C0_1 (quadratic family) ==")
    # C0_1 = the zeta'-free part of chi^{-1}*(eta1-equation RHS) read at
    # zeta' = zeta'' = 0 after removing diffusion/transport -- equivalently
    # evaluate the FULL dtau(zeta1) at a jet point with zeta held symbolic:
    # simplest honest check: collect dtau(zeta1) - [(1/2)s^2 z1'' + ...] via
    # the a24 route: C0 := Dx-total of B1 with zeta as free symbols.
    z1s, z2s = sp.symbols('zeta1 zeta2')
    # write B1 in the (x, sigma, w, zeta)-variables:
    B1z = s*q*(1 - x)*z1s - 2*s*Xbar        # closed form (P1, proven above)
    S_dict = chip*q/s*s + chi*(b*z1s - b*z2s)   # chi'q + chi*b*(z1-z2)
    S_dict = chip*(b*(Z1 - Z2)) + chi*b*(z1s - z2s)
    P1_ = z1s + 2 - w1*S_dict
    P2_ = z2s + 2 - w2*S_dict
    C0 = (sp.diff(B1z, x) + sp.diff(B1z, s)*S_dict
          + sp.diff(B1z, w1)*P1_/s + sp.diff(B1z, w2)*P2_/s)
    C0_on = onshell(sp.cancel(sp.together(C0)), d)
    num, den = sp.fraction(sp.cancel(C0_on))
    poly = sp.Poly(sp.expand(num), z1s, z2s)
    quad_claim = 2*b*(b*onshell(Dg, d))*x*(1 - x)**2*(z1s**2 - z1s*z2s)
    quad_machine = sp.S(0)
    cubic_machine = sp.S(0)
    for mono, coef in zip(poly.monoms(), poly.coeffs()):
        if sum(mono) == 2:
            quad_machine += coef*z1s**mono[0]*z2s**mono[1]
        if sum(mono) == 3:
            cubic_machine += coef*z1s**mono[0]*z2s**mono[1]
    quad_machine = quad_machine/den
    print("   cubic part of C0_1:", sp.simplify(cubic_machine))
    print("   residual [quad part = 2*beta*q*x*(1-x)^2*z1*(z1-z2)]:",
          sp.simplify(sp.cancel(quad_machine - quad_claim)))

    # ---------------- P7: time rescaling -------------------------------
    print()
    print("== P7: beta enters the Zhat-RHS only as an overall beta^2 ==")
    # express the RHS in state-jet variables: substitute w_i = (Zhat_i - A_i)/sigma
    # is implicit; instead check d/db [ RHS / b^2 ] = 0 with the state jet held
    # fixed.  The state jet is (Zhat_i and its x-derivatives); our jet is
    # (w_i and derivatives, sigma).  Fix the state jet by expressing RHS/b^2
    # in the variables (x, Zhat-jet) directly:
    #   RHS_1 = (1/2)b^2 Dg^2 [dy^2 Zhat1 + dy Zhat1] - b^2 chi Dg (Sigma-chi'Dg)
    # -- manifestly b^2 * (b-free).  The content is that RHS_1 equals the
    # machine dtau Zhat1; that is exactly P2 + P4's sigma*Xbar identity, so
    # P7 is a corollary; we confirm by direct residual:
    rhs_state = (sp.Rational(1, 2)*b**2*Dg**2*(chi*(chip*zeta1 + chi*Dx(zeta1))
                                               + chi*zeta1)
                 - b**2*chi*Dg*(Sg - chip*Dg))
    print("   residual [dtau Zhat1 = b^2*(state-only expr)]:",
          sp.simplify(onshell(lhs1 - rhs_state, d)))
    print()
    print("all P1-P7 done.")


if __name__ == '__main__':
    main()
