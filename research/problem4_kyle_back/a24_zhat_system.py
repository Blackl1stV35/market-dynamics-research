"""
Attempt 24 -- symbolic derivation of the closed quasilinear system for
(Zhat1, Zhat2) and its first-order structure.

Claims machine-guarded here (see attempt24 note):

  A1 (jet framework): with sigma the implicit consistency root, all
      sigma-derivatives (sigma_x, sigma_xx, sigma_t, sigma_tx) are solved
      from the constraint; w_i's tau-derivatives are attempt 22's Lemma
      W.0 (twice-CONFIRMED).

  A2 (the affine dictionary):
        S  = chi'*q + chi*(b1*zeta1 - b2*zeta2)          [residual 0]
        R  = q + x*b1*zeta1 + (1-x)*b2*zeta2             [residual 0]
      with zeta_i := dx(Zhat_i) -- S and R are AFFINE in zeta with
      polynomial (denominator-free) coefficients.

  A3 (diagonal principal part): B_i := dtau(Zhat_i) - (1/2) sigma^2 *
      dx^2(Zhat_i) contains NO second or third x-derivatives of w --
      the Zhat-system is diagonal quasilinear first-order coupled:
        dtau Zhat_i = (1/2) sigma^2 Zhat_i'' + B_i(x, w, zeta).

  A4 (structure of B_i): after eliminating (w1x, w2x) in favor of
      (zeta1, zeta2), B_i is a polynomial of degree <= 2 in zeta whose
      coefficients are algebraic in (x, sigma, w, theta, beta, H3) with
      only rho_gen-denominators; the output prints the collected
      coefficients for inspection, and verifies:
        (i)  deg <= 2 in (zeta1, zeta2);
        (ii) every coefficient of a degree-1 or degree-2 monomial
             vanishes at sigma = 0 (the "sigma-pairing": all
             zeta-dependence of B_i carries a factor sigma);
        (iii) denominators: only powers of rho_gen (no 1/sigma, 1/chi).

Run:  python a24_zhat_system.py
"""
import sympy as sp


def main():
    x, s = sp.symbols('x sigma')
    w1, w2 = sp.symbols('w1 w2')
    w1x, w2x = sp.symbols('w1x w2x')
    w1xx, w2xx = sp.symbols('w1xx w2xx')
    w1xxx, w2xxx = sp.symbols('w1xxx w2xxx')

    # chained abstract derivatives of dzH
    dH3 = sp.Function('dH3')          # third derivative of H

    class dHp(sp.Function):           # second derivative of H
        def fdiff(self, argindex=1):
            return dH3(self.args[0])

    class dHc(sp.Function):           # first derivative of H (= dzH)
        def fdiff(self, argindex=1):
            return dHp(self.args[0])

    chi = x*(1 - x)
    A1 = 2*(1 - x)
    A2 = -2*x
    Z1 = A1 + w1*s
    Z2 = A2 + w2*s
    th1, th2 = dHc(Z1), dHc(Z2)
    b1, b2 = dHp(Z1), dHp(Z2)
    q = th1 - th2
    Xbar = x*th1 + (1 - x)*th2
    rho = 1 - chi*(b1*w1 - b2*w2)

    # ---- total-derivative operator in x on the jet -------------------
    # jet symbols and their x-images; sigma-derivatives kept as symbols
    sx, sxx, sxxx = sp.symbols('sx sxx sxxx')
    w1xxxx, w2xxxx = sp.symbols('w1xxxx w2xxxx')
    ximg = {w1: w1x, w2: w2x, w1x: w1xx, w2x: w2xx, w1xx: w1xxx,
            w2xx: w2xxx, w1xxx: w1xxxx, w2xxx: w2xxxx,
            s: sx, sx: sxx, sxx: sxxx}

    def Dx(e):
        out = sp.diff(e, x)
        for a, b in ximg.items():
            out = out + sp.diff(e, a)*b
        return out

    # ---- solve the constraint for sigma_x, sigma_xx ------------------
    C = s - chi*(dHc(Z1) - dHc(Z2))
    C1 = Dx(C)
    Ssol = sp.solve(C1, sx)
    assert len(Ssol) == 1
    S_expr = sp.together(Ssol[0])
    C2 = Dx(C1)
    Sxsol = sp.solve(C2.subs(sx, S_expr), sxx)
    assert len(Sxsol) == 1
    Sx_expr = sp.together(Sxsol[0])

    # A2: the affine dictionary ---------------------------------------
    zeta1 = Dx(Z1)          # -2 + w1x*s + w1*sx
    zeta2 = Dx(Z2)
    chip = 1 - 2*x
    S_dict = chip*q + chi*(b1*zeta1 - b2*zeta2)
    res_S = sp.simplify(sp.together(S_expr - S_dict.subs(sx, S_expr)))
    R_direct = Dx(Xbar).subs(sx, S_expr)
    R_dict = q + x*b1*zeta1 + (1 - x)*b2*zeta2
    res_R = sp.simplify(sp.together(R_direct - R_dict.subs(sx, S_expr)))
    print("A2 residual [S dictionary]:", res_S)
    print("A2 residual [R dictionary]:", res_R)

    # ---- tau-derivatives --------------------------------------------
    # attempt 22 Lemma W.0 (S, R as the resolved expressions):
    def W_rhs(wi, wix, wixx, thi):
        return (sp.Rational(1, 2)*s**2*wixx + s*(sx - Xbar)*wix
                - (sx*Xbar + s*Dx(Xbar))*wi + thi*(-2 + wi*sx + s*wix))

    w1t = W_rhs(w1, w1x, w1xx, th1)
    w2t = W_rhs(w2, w2x, w2xx, th2)

    # sigma_t from the T-derivative of the constraint:
    #   st = chi*(b1*(w1t*s + w1*st) - b2*(w2t*s + w2*st))
    st = sp.symbols('st')
    Ct = st - chi*(b1*(w1t*s + w1*st) - b2*(w2t*s + w2*st))
    st_sol = sp.solve(Ct, st)
    assert len(st_sol) == 1
    st_expr = sp.together(st_sol[0])

    # ---- the Zhat-system --------------------------------------------
    # dtau Zhat_i = w_i*st + s*w_it ; Zhat_i'' = Dx(zeta_i)
    zeta1x = Dx(zeta1)
    zeta2x = Dx(zeta2)

    def subs_sigma(e):
        # resolve sigma-derivative symbols (order matters: sxx uses sx)
        e = e.subs(sxx, Sx_expr).subs(sx, S_expr)
        return e

    B1 = sp.together(subs_sigma(w1*st_expr + s*w1t
                                - sp.Rational(1, 2)*s**2*zeta1x))
    B2 = sp.together(subs_sigma(w2*st_expr + s*w2t
                                - sp.Rational(1, 2)*s**2*zeta2x))

    # A3: no second/third derivatives of w in B_i ----------------------
    ok3 = True
    for nm, B in (('B1', B1), ('B2', B2)):
        for d in (w1xx, w2xx, w1xxx, w2xxx, w1xxxx, w2xxxx, sxxx):
            r = sp.simplify(sp.diff(sp.cancel(B), d))
            if r != 0:
                ok3 = False
                print(f"A3 FAIL: {nm} depends on {d}: {r}")
    print("A3 [B_i is first-order]:", "PASS" if ok3 else "FAIL")

    # A4: eliminate (w1x, w2x) in favor of (zeta1, zeta2) --------------
    z1s, z2s = sp.symbols('zeta1 zeta2')
    eqs = [sp.Eq(z1s, sp.expand(subs_sigma(zeta1))),
           sp.Eq(z2s, sp.expand(subs_sigma(zeta2)))]
    sol = sp.solve(eqs, [w1x, w2x], dict=True)
    assert len(sol) == 1
    w1x_of_z = sp.together(sol[0][w1x])
    w2x_of_z = sp.together(sol[0][w2x])

    B1z = sp.cancel(sp.together(B1.subs([(w1x, w1x_of_z), (w2x, w2x_of_z)])))
    B2z = sp.cancel(sp.together(B2.subs([(w1x, w1x_of_z), (w2x, w2x_of_z)])))

    # abbreviations for printing
    T1, T2, Bb1, Bb2, G1, G2 = sp.symbols('theta1 theta2 beta1 beta2 H31 H32')
    abbr = [(dH3(Z1), G1), (dH3(Z2), G2), (dHp(Z1), Bb1), (dHp(Z2), Bb2),
            (dHc(Z1), T1), (dHc(Z2), T2)]

    for nm, Bz in (('B1', B1z), ('B2', B2z)):
        num, den = sp.fraction(sp.cancel(Bz))
        den_a = den.subs(abbr)
        rho_a = sp.expand(rho.subs(abbr))
        # check denominator is a power of rho (up to sign/constant)
        pow_ok = None
        for k in (1, 2, 3):
            ratio = sp.simplify(sp.expand(den_a) - sp.expand(rho_a**k))
            if ratio == 0:
                pow_ok = k
                break
            ratio = sp.simplify(sp.expand(den_a) + sp.expand(rho_a**k))
            if ratio == 0:
                pow_ok = -k
                break
        print(f"A4 [{nm}] denominator = rho_gen^k with k = {pow_ok}")
        polyn = sp.Poly(sp.expand(num.subs(abbr)), z1s, z2s)
        print(f"A4 [{nm}] degree in (zeta1, zeta2): {polyn.total_degree()}")
        allsig = True
        for mono, coef in zip(polyn.monoms(), polyn.coeffs()):
            if sum(mono) >= 1:
                c0 = sp.simplify(coef.subs(s, 0))
                if c0 != 0:
                    allsig = False
                    print(f"    monomial z1^{mono[0]} z2^{mono[1]}: "
                          f"coefficient does NOT vanish at sigma=0: {c0}")
        print(f"A4 [{nm}] all zeta-carrying coefficients vanish at sigma=0:",
              "PASS" if allsig else "FAIL")

    # print the collected coefficients of B1 (numerator/rho^k), compactly
    print()
    print("== collected numerator of B1 (abbrev: theta_i, beta_i, H3i) ==")
    num1, den1 = sp.fraction(sp.cancel(B1z))
    p1 = sp.Poly(sp.expand(num1.subs(abbr)), z1s, z2s)
    for mono, coef in zip(p1.monoms(), p1.coeffs()):
        cs = sp.factor(sp.simplify(coef))
        print(f"  z1^{mono[0]} z2^{mono[1]} :", cs)
    print()
    print("(denominator:) ", sp.factor(den1.subs(abbr)))


if __name__ == '__main__':
    main()
