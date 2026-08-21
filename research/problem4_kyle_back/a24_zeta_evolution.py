"""
Attempt 24 -- stage E: on-shell closed forms of B_1, B_2 and the exact
zeta-evolution structure.

  E1: on-shell (sigma = chi*q) closed forms:
        B1 = sigma*q*(1-x)*zeta1
             - chi*w1*sigma^2*(H31*zeta1^2 - H32*zeta2^2)/(2*rho)
             - 2*sigma*Xbar*(1 + chi*beta2*(w2-w1))/rho
        B2 = (computed/printed; verified analogously)
      residuals after substituting sigma -> chi*(theta1-theta2) must be 0.

  E2: the zeta-evolution by chain rule through the established system
        dtau Zhat_i = (1/2) sigma^2 Zhat_i'' + B_i :
        dtau zeta_i = (1/2) sigma^2 zeta_i'' + sigma*S*zeta_i'
                      + sum_j dB_i/dzeta_j * zeta_j'
                      + C0_i(x, w, zeta),
      with C0_i := dB_i/dx|expl + dB_i/dsigma * S + sum_j dB_i/dw_j * w_jx,
      w_jx = P_j/sigma, P_j = zeta_j + 2 - w_j*S,
      S = chi'*q + chi*(beta1*zeta1 - beta2*zeta2)  [the affine dictionary].
      Machine checks:
        (i)   the 1/sigma introduced by w_jx cancels: C0_i's denominator is
              free of sigma and of chi (only rho-powers) -- on-shell;
        (ii)  transport entries dB_i/dzeta_j vanish at sigma = 0;
        (iii) C0_i is a polynomial of degree <= 3 in (zeta1, zeta2); its
              degree-3 coefficients carry sigma^2, degree-2 coefficients
              carry sigma (on-shell inspection printed).

Run:  python a24_zeta_evolution.py
"""
import sympy as sp


def build():
    x, s = sp.symbols('x sigma')
    w1, w2 = sp.symbols('w1 w2')
    w1x, w2x = sp.symbols('w1x w2x')
    w1xx, w2xx = sp.symbols('w1xx w2xx')

    dH4 = sp.Function('dH4')

    class dH3(sp.Function):
        def fdiff(self, argindex=1):
            return dH4(self.args[0])

    class dHp(sp.Function):
        def fdiff(self, argindex=1):
            return dH3(self.args[0])

    class dHc(sp.Function):
        def fdiff(self, argindex=1):
            return dHp(self.args[0])

    chi = x*(1 - x)
    A1 = 2*(1 - x)
    A2 = -2*x
    Z1 = A1 + w1*s
    Z2 = -2*x + w2*s
    th1, th2 = dHc(Z1), dHc(Z2)
    b1, b2 = dHp(Z1), dHp(Z2)
    q = th1 - th2
    Xbar = x*th1 + (1 - x)*th2
    rho = 1 - chi*(b1*w1 - b2*w2)

    # jet machinery (as in a24_zhat_system.py)
    sx, sxx = sp.symbols('sx sxx')
    w1xxx, w2xxx = sp.symbols('w1xxx w2xxx')
    ximg = {w1: w1x, w2: w2x, w1x: w1xx, w2x: w2xx, w1xx: w1xxx,
            w2xx: w2xxx, s: sx, sx: sxx}

    def Dx(e):
        out = sp.diff(e, x)
        for a, b in ximg.items():
            out = out + sp.diff(e, a)*b
        return out

    C = s - chi*(dHc(Z1) - dHc(Z2))
    C1 = Dx(C)
    S_expr = sp.together(sp.solve(C1, sx)[0])
    C2 = Dx(C1)
    Sx_expr = sp.together(sp.solve(C2.subs(sx, S_expr), sxx)[0])

    def W_rhs(wi, wix, wixx, thi):
        return (sp.Rational(1, 2)*s**2*wixx + s*(sx - Xbar)*wix
                - (sx*Xbar + s*Dx(Xbar))*wi + thi*(-2 + wi*sx + s*wix))

    w1t = W_rhs(w1, w1x, w1xx, th1)
    w2t = W_rhs(w2, w2x, w2xx, th2)
    st = sp.symbols('st')
    Ct = st - chi*(b1*(w1t*s + w1*st) - b2*(w2t*s + w2*st))
    st_expr = sp.together(sp.solve(Ct, st)[0])

    zeta1 = Dx(Z1)
    zeta2 = Dx(Z2)
    zeta1x = Dx(zeta1)
    zeta2x = Dx(zeta2)

    def subs_sigma(e):
        return e.subs(sxx, Sx_expr).subs(sx, S_expr)

    B1 = sp.together(subs_sigma(w1*st_expr + s*w1t
                                - sp.Rational(1, 2)*s**2*zeta1x))
    B2 = sp.together(subs_sigma(w2*st_expr + s*w2t
                                - sp.Rational(1, 2)*s**2*zeta2x))

    z1s, z2s = sp.symbols('zeta1 zeta2')
    eqs = [sp.Eq(z1s, sp.expand(subs_sigma(zeta1))),
           sp.Eq(z2s, sp.expand(subs_sigma(zeta2)))]
    sol = sp.solve(eqs, [w1x, w2x], dict=True)[0]
    B1z = sp.cancel(sp.together(B1.subs([(w1x, sol[w1x]), (w2x, sol[w2x])])))
    B2z = sp.cancel(sp.together(B2.subs([(w1x, sol[w1x]), (w2x, sol[w2x])])))

    return dict(x=x, s=s, w1=w1, w2=w2, z1s=z1s, z2s=z2s, chi=chi,
                A1=A1, A2=A2, Z1=Z1, Z2=Z2, th1=th1, th2=th2, b1=b1, b2=b2,
                q=q, Xbar=Xbar, rho=rho, B1z=B1z, B2z=B2z,
                dHc=dHc, dHp=dHp, dH3=dH3, dH4=dH4)


def onshell(e, d, abbr):
    T1, T2 = [a[1] for a in abbr if str(a[1]) in ('theta1', 'theta2')]
    return sp.cancel(sp.together(e).subs(abbr).subs(
        d['s'], d['x']*(1 - d['x'])*(T1 - T2)))


def main():
    d = build()
    x, s = d['x'], d['s']
    w1, w2, z1s, z2s = d['w1'], d['w2'], d['z1s'], d['z2s']
    chi, q, Xbar, rho = d['chi'], d['q'], d['Xbar'], d['rho']
    Z1, Z2 = d['Z1'], d['Z2']
    b1, b2 = d['b1'], d['b2']
    B1z, B2z = d['B1z'], d['B2z']

    T1, T2, Bb1, Bb2, G1, G2, F1, F2 = sp.symbols(
        'theta1 theta2 beta1 beta2 H31 H32 H41 H42')
    abbr = [(d['dH4'](Z1), F1), (d['dH4'](Z2), F2),
            (d['dH3'](Z1), G1), (d['dH3'](Z2), G2),
            (d['dHp'](Z1), Bb1), (d['dHp'](Z2), Bb2),
            (d['dHc'](Z1), T1), (d['dHc'](Z2), T2)]

    # ---- E1: on-shell closed forms ----------------------------------
    print("== E1: on-shell closed forms of B1, B2 ==")
    B1_claim = (s*q*(1 - x)*z1s
                - chi*w1*s**2*(d['dH3'](Z1)*z1s**2 - d['dH3'](Z2)*z2s**2)
                / (2*rho)
                - 2*s*Xbar*(1 + chi*b2*(w2 - w1))/rho)
    r1 = sp.simplify(onshell(B1z, d, abbr) - onshell(B1_claim, d, abbr))
    print("   residual [B1 on-shell claim]:", r1)

    # discover B2's on-shell coefficients
    B2_on = onshell(B2z, d, abbr)
    num2, den2 = sp.fraction(sp.cancel(B2_on))
    p2 = sp.Poly(sp.expand(num2), z1s, z2s)
    print("   B2 on-shell numerator coefficients (denominator:",
          sp.factor(den2), ")")
    for mono, coef in zip(p2.monoms(), p2.coeffs()):
        print(f"     z1^{mono[0]} z2^{mono[1]} :", sp.factor(sp.simplify(coef)))

    # mirror claim for B2 (from the printed structure): the quadratic part
    # is the SAME common scalar h = sigma^2*(H31*z1^2 - H32*z2^2)/(2 rho),
    # entering as -chi*w_i*h for BOTH components.
    B2_claim = (-s*q*x*z2s
                - chi*w2*s**2*(d['dH3'](Z1)*z1s**2 - d['dH3'](Z2)*z2s**2)
                / (2*rho)
                - 2*s*Xbar*(1 + chi*b1*(w2 - w1))/rho)
    r2 = sp.simplify(onshell(B2z, d, abbr) - onshell(B2_claim, d, abbr))
    print("   residual [B2 on-shell claim]:", r2)

    # ---- E2: the zeta-evolution chain-rule expansion ----------------
    print()
    print("== E2: zeta-evolution structure ==")
    chip = 1 - 2*x
    S_dict = chip*q + chi*(b1*z1s - b2*z2s)
    P1 = z1s + 2 - w1*S_dict
    P2 = z2s + 2 - w2*S_dict

    for nm, B in (('1', B1z), ('2', B2z)):
        # transport entries dB/dzeta_j
        t1 = sp.cancel(sp.diff(B, z1s))
        t2 = sp.cancel(sp.diff(B, z2s))
        v1 = sp.simplify(onshell(t1, d, abbr).subs(s, 0))
        v2 = sp.simplify(onshell(t2, d, abbr).subs(s, 0))
        print(f"   [B{nm}] dB/dz1|_(sigma=0) = {v1},  dB/dz2|_(sigma=0) = {v2}")

        # zeroth-order part C0 (chain rule; w_jx = P_j/sigma)
        C0 = (sp.diff(B, x) + sp.diff(B, s)*S_dict
              + sp.diff(B, w1)*P1/s + sp.diff(B, w2)*P2/s)
        # chain rule through the function arguments Z_i: total d/dx of
        # dHc(Z1) etc. along the branch is (dHp(Z1))*zeta1 -- but diff
        # w.r.t. x, s, w already produced dZ/d(arg) pieces; the residual
        # argument-derivative is exactly captured because Z_i = A_i + w_i s
        # depends only on (x, w_i, s), all three already differentiated.
        C0 = sp.cancel(sp.together(C0))
        C0_on = onshell(C0, d, abbr)
        num, den = sp.fraction(sp.cancel(C0_on))
        # (i) denominator free of sigma and chi
        den_f = sp.factor(den)
        print(f"   [C0_{nm}] denominator:", den_f)
        poly = sp.Poly(sp.expand(num), z1s, z2s)
        print(f"   [C0_{nm}] degree in zeta: {poly.total_degree()}")
        # (iii) sigma-carrying structure of top-degree coefficients:
        for mono, coef in zip(poly.monoms(), poly.coeffs()):
            degree = sum(mono)
            if degree >= 2:
                c_at0 = sp.simplify(coef.subs(x, sp.Rational(1, 2)).subs(
                    [(T1, 0), (T2, 0)]))
                # on-shell sigma = chi*q -> setting theta1=theta2=0 makes
                # sigma = 0: check whether coefficient vanishes there
                tag = "vanishes at q=0" if c_at0 == 0 else f"NONZERO at q=0: {c_at0}"
                print(f"     deg{degree}  z1^{mono[0]} z2^{mono[1]}: {tag}")
        print()

    # ---- E2b: decisive structural checks on C0_i ---------------------
    print()
    print("== E2b: structural facts about C0_i ==")
    T1s, T2s = T1, T2
    for nm, B in (('1', B1z), ('2', B2z)):
        C0 = (sp.diff(B, x) + sp.diff(B, s)*S_dict
              + sp.diff(B, w1)*P1/s + sp.diff(B, w2)*P2/s)
        C0on = onshell(sp.cancel(sp.together(C0)), d, abbr)
        num, den = sp.fraction(sp.cancel(C0on))
        poly = sp.Poly(sp.expand(num), z1s, z2s)
        okchi, okq = True, True
        for mono, coef in zip(poly.monoms(), poly.coeffs()):
            deg = sum(mono)
            if deg >= 2:
                # chi^(deg-1)-divisibility: coefficient/(x(1-x))^(deg-1)
                # must be a polynomial in x
                r = sp.cancel(coef/(x*(1 - x))**(deg - 1))
                if sp.denom(sp.together(r)).has(x):
                    okchi = False
                    print(f"   [C0_{nm}] deg{deg} z1^{mono[0]}z2^{mono[1]}: "
                          f"NOT divisible by chi^{deg-1}")
                # q-divisibility
                rq = sp.simplify(coef.subs(T2s, T1s))
                if rq != 0 and not coef.has(G1, G2, F1, F2):
                    okq = False
                    print(f"   [C0_{nm}] deg{deg}: q-check ambiguous")
        print(f"   [C0_{nm}] all deg>=2 coefficients divisible by "
              f"chi^(deg-1): {'PASS' if okchi else 'FAIL'}")
        # corner consistency at x=0 for i=1: C0_1 = q0^2 * zeta1 there
        if nm == '1':
            corner = sp.simplify(C0on.subs([(x, 0), (T2s, 0)]))
            print("   [C0_1] value at x=0 (theta2 -> dH(0) = 0):", corner,
                  "   [claim: theta1^2*zeta1 = q0^2*zeta1]")

    # transport matrix is diagonal iff H3 == 0 (check off-diag carries H3)
    t12 = sp.cancel(sp.diff(B1z, z2s))
    t21 = sp.cancel(sp.diff(B2z, z1s))
    ok_offdiag = (sp.simplify(onshell(t12, d, abbr).subs([(G1, 0), (G2, 0)]))
                  == 0) and \
                 (sp.simplify(onshell(t21, d, abbr).subs([(G1, 0), (G2, 0)]))
                  == 0)
    print("   off-diagonal transport vanishes when H3 == 0:",
          "PASS" if ok_offdiag else "FAIL")

    # ---- E3: Schwarz guard (exact rational evaluation) ---------------
    # Verify dtau(zeta_1) computed DIRECTLY (total tau-derivative of the
    # jet expression, requiring the third implicit solve) equals the
    # assembled chain-rule RHS  (1/2)s^2 zeta1'' + s*S*zeta1'
    # + sum_j dB1/dzeta_j * zeta_j' + C0_1  at random exact rational
    # points.  Deferred to a24_mc_guard.py (numerical, high precision).
    print()
    print("== E3: deferred to a24_mc_guard.py (see note) ==")

    # full printout of C0_1 coefficients for the note (on-shell)
    print()
    print("== C0_1 collected on-shell coefficients ==")
    C0_1 = (sp.diff(B1z, x) + sp.diff(B1z, s)*S_dict
            + sp.diff(B1z, w1)*P1/s + sp.diff(B1z, w2)*P2/s)
    C0_1on = onshell(sp.cancel(sp.together(C0_1)), d, abbr)
    num, den = sp.fraction(sp.cancel(C0_1on))
    poly = sp.Poly(sp.expand(num), z1s, z2s)
    print("   denominator:", sp.factor(den))
    for mono, coef in zip(poly.monoms(), poly.coeffs()):
        print(f"   z1^{mono[0]} z2^{mono[1]} :",
              sp.factor(sp.simplify(coef)))


if __name__ == '__main__':
    main()
