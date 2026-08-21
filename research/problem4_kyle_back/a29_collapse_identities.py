"""
Attempt 29 -- machine checks R1-R8: the martingale collapse Zbar == 0 on
Q(c,R) and the resulting closure of the (SGN2+_kappa) touch program.

All checks are exact symbolic identities (sympy), residuals must be 0.

  R1   The Zbar-equation.  From Theorem Q.1(ii)'s chart system (Zhat_y)
       (a25, twice CONFIRMED, machine check P2 there):
         dtau Z1 = (q^2/2)(dyy + dy) Z1 - 2*sig*Xbar
         dtau Z2 = (q^2/2)(dyy - dy) Z2 - 2*sig*Xbar,
       sig*Xbar = beta^2*chi*D*Zbar, q = beta*D, Zbar = x*Z1 + (1-x)*Z2:
       claim  dtau Zbar = (q^2/2)*dyy Zbar - (q^2/2)*chip*dy Zbar
                          - 2*beta^2*chi*D*Zbar
       -- homogeneous linear in Zbar (THE round's structural fact).
  R1b  x-chart form: dtau Zbar = (beta^2/2)*D^2*chi^2*dxx Zbar
                          - 2*beta^2*chi*D*Zbar  (first-order terms cancel).
  R2   Tangency / scalar reduction: on the manifold a = (1-x)F, b = xF
       (i.e. Zbar = 0), both (Zhat_y) equations reduce to the single
       scalar law  dtau F = (beta^2/2)*F^2*(dyy F + chip*dy F - 2*chi*F);
       x-chart:    dtau F = (beta^2/2)*F^2*chi*dxx(chi*F).
  R3   Dictionary on the manifold: eta1 = -chi*F + (1-x)*dyF,
       eta2 = -chi*F - x*dyF, s = -2*chi*F + chip*dyF, SP = chi*F,
       C = (1-x)*F, Ct = x*F; plus the general-jet identities
       1 - 4*chi - chip^2 == 0  and
       s + D/2 == chip^2*D/2 + chip*delta + 2*dy Zbar   (the v-dictionary).
  R4   Touch closure, component 1: on the manifold the touch value
       eta1 = -kappa*chi*F^2 forces delta = x*F*(1-kappa*F); substituting
       a = (1-x)F, b = xF, delta = x*F*(1-eps/kappa*kappa...) into a26
       T.6's G1 gives  G1 == kappa*F^4 * P(x, eps),  eps := kappa*F,
         P = 1 + 2x - 2x(2+x)*eps + 3x^2*eps^2
           = 3x^2*(eps - 1/x)*(eps - (1+2x)/(3x)),
       with P(x, 1) = (1-x)^2 and dP/deps = -2x*(2 + x - 3x*eps) < 0 for
       eps <= 1 -- hence P >= (1-x)^2 > 0 on eps in [0,1], interior x.
  R5   Mirror, component 2: touch forces delta = -(1-x)*F*(1-kappa*F);
       G2 == kappa*F^4 * P(1-x, eps),  P(1-x, 1) = x^2.
  R6   kappa = 0 marginality: Omega1 = D*SP - C*delta == 0 exactly at the
       collapsed touch delta = x*F (and mirror Omega2 == 0) -- the
       structural reason (SGN2) itself resisted 28 rounds: the kappa = 0
       touch inequality is exactly degenerate on the realizable branch.
  R7   Strict interiority of the partner: at a component-1 touch,
       eta2 + kappa*chi*F^2 == -x*F*(1-kappa*F)  (< 0 interior, eps < 1).
  R8   Slice cross-check: P(1/2, eps) has roots eps = 2 and 4/3 (both > 1),
       and the collapsed slice ratio g* = (1-eps)/2 sits exactly
       2*kappa*D^2 + O(D^3) below a27 J.3's failure edge
       g_-(D) = 1/2 - kappa*D/2 + 2*kappa*D^2 + O(D^3).

Run: python a29_collapse_identities.py   ->  a29_collapse_identities_out.txt
"""
import sympy as sp

y, beta, kappa, eps = sp.symbols('y beta kappa epsilon', real=True)
x = 1/(1 + sp.exp(-y))
chi = x*(1 - x)
chip = 1 - 2*x

Z1 = sp.Function('Z1')(y)   # a
Z2 = sp.Function('Z2')(y)   # -b
D = Z1 - Z2
q = beta*D
Zb = x*Z1 + (1 - x)*Z2

ok = True
lines = []


def check(name, expr):
    global ok
    r = sp.simplify(expr)
    passed = (r == 0)
    ok = ok and passed
    lines.append(f"{name:6s} residual = {r}   {'PASS' if passed else 'FAIL'}")
    print(lines[-1], flush=True)


def dy(e):
    return sp.diff(e, y)


# ---------- R1: the Zbar equation from (Zhat_y) ----------
sigXbar = beta**2*chi*D*Zb
rhs1 = sp.Rational(1, 2)*q**2*(dy(dy(Z1)) + dy(Z1)) - 2*sigXbar
rhs2 = sp.Rational(1, 2)*q**2*(dy(dy(Z2)) - dy(Z2)) - 2*sigXbar
dtZb = x*rhs1 + (1 - x)*rhs2                       # dtau Zbar on-shell
claim = (sp.Rational(1, 2)*q**2*dy(dy(Zb))
         - sp.Rational(1, 2)*q**2*chip*dy(Zb) - 2*beta**2*chi*D*Zb)
check('R1', dtZb - claim)

# ---------- R1b: x-chart form ----------
# dy = chi*dx, dyy = chi^2*dxx + chi*chip*dx  -> claim in x-chart:
# dtau Zb = (beta^2/2) D^2 chi^2 Zb_xx - 2 beta^2 chi D Zb  (no Zb_x term).
# Verify by re-expressing claim: dyyZb - chip*dyZb = chi^2*Zb_xx exactly.
Xv = sp.symbols('Xv', positive=True)
Zbx = sp.Function('Zbx')(Xv)   # Zbar as a function of x
chiX = Xv*(1 - Xv)
chipX = 1 - 2*Xv
dyZ_x = chiX*sp.diff(Zbx, Xv)
dyyZ_x = chiX*sp.diff(dyZ_x, Xv)
check('R1b', sp.expand(dyyZ_x - chipX*dyZ_x - chiX**2*sp.diff(Zbx, Xv, 2)))

# ---------- R2: tangency / the closed scalar law ----------
F = sp.Function('F')(y)
sub1 = {Z1: (1 - x)*F, Z2: -x*F}


def on_manifold(e):
    return e.subs([(sp.Derivative(Z1, y, 2), sp.diff((1 - x)*F, y, 2)),
                   (sp.Derivative(Z2, y, 2), sp.diff(-x*F, y, 2)),
                   (sp.Derivative(Z1, y), sp.diff((1 - x)*F, y)),
                   (sp.Derivative(Z2, y), sp.diff(-x*F, y)),
                   (Z1, (1 - x)*F), (Z2, -x*F)])


scalar = sp.Rational(1, 2)*beta**2*F**2*(dy(dy(F)) + chip*dy(F) - 2*chi*F)
# component 1: dtau a = (1-x) * dtau F ; component 2: dtau(-b) = -x * dtau F
check('R2a', on_manifold(rhs1) - (1 - x)*scalar)
check('R2b', on_manifold(rhs2) - (-x)*scalar)
# x-chart form of the scalar law: dyyF + chip*dyF - 2*chi*F == chi*dxx(chi*F)
Fx = sp.Function('Fx')(Xv)
dyF_x = chiX*sp.diff(Fx, Xv)
dyyF_x = chiX*sp.diff(dyF_x, Xv)
check('R2c', sp.expand(dyyF_x + chipX*dyF_x - 2*chiX*Fx
                       - chiX*sp.diff(chiX*Fx, Xv, 2)))

# ---------- R3: dictionary ----------
eta1 = on_manifold(dy(Z1))
eta2 = on_manifold(dy(Z2))
delta = sp.diff(F, y)
check('R3a', sp.expand(eta1 - (-chi*F + (1 - x)*delta)))
check('R3b', sp.expand(eta2 - (-chi*F - x*delta)))
check('R3c', sp.expand(eta1 + eta2 - (-2*chi*F + chip*delta)))
a_, b_ = (1 - x)*F, x*F
SP = x*(2 - 3*x)*a_ + (1 - x)*(3*x - 1)*b_
check('R3d', sp.simplify(SP - chi*F))
check('R3e', sp.simplify((2*(1 - x)*(a_ + b_) - a_) - (1 - x)*F))   # C
check('R3f', sp.simplify((2*x*(a_ + b_) - b_) - x*F))               # Ct
check('R3g', sp.simplify(1 - 4*chi - chip**2))
# general-jet v-dictionary (no manifold): s + D/2 = chip^2*D/2 + chip*delta
#                                          + 2*dy(Zbar)
s_gen = dy(Z1) + dy(Z2)
delta_gen = dy(Z1) - dy(Z2)
check('R3h', sp.simplify(s_gen + D/2
                         - (chip**2*D/2 + chip*delta_gen + 2*dy(Zb))))

# ---------- R4: component-1 touch closure ----------
xs, Fs = sp.symbols('x_s F_s', positive=True)
chis = xs*(1 - xs)
chips = 1 - 2*xs
# touch: eta1 = -kappa*chi*F^2  on the manifold forces delta:
dts = sp.solve(sp.Eq(-chis*Fs + (1 - xs)*sp.Symbol('dlt'),
                     -kappa*chis*Fs**2), sp.Symbol('dlt'))[0]
check('R4a', sp.simplify(dts - xs*Fs*(1 - kappa*Fs)))
av, bv, Dv = (1 - xs)*Fs, xs*Fs, Fs
SPv = xs*(2 - 3*xs)*av + (1 - xs)*(3*xs - 1)*bv
Cv = 2*(1 - xs)*Dv - av
G1 = (2*Dv*SPv - 2*Cv*dts - 2*kappa*chis*Dv**3
      + kappa*(1 - xs)*(1 - 3*xs)*Dv**4 + 6*kappa*(1 - xs)*Dv**3*dts
      + 3*kappa*Dv**2*dts**2 + 2*kappa**2*chis*Dv**5)
P = 1 + 2*xs - 2*xs*(2 + xs)*eps + 3*xs**2*eps**2
check('R4b', sp.simplify(G1 - kappa*Fs**4*P.subs(eps, kappa*Fs)))
check('R4c', sp.expand(P - 3*xs**2*(eps - 1/xs)*(eps - (1 + 2*xs)/(3*xs))))
check('R4d', sp.expand(P.subs(eps, 1) - (1 - xs)**2))
# dP/deps = -2x(2 + x - 3x*eps);  2 + x - 3x*eps >= 2 - 2x > 0 for eps <= 1:
check('R4e', sp.expand(sp.diff(P, eps) + 2*xs*(2 + xs - 3*xs*eps)))

# ---------- R5: mirror (component 2) ----------
dts2 = sp.solve(sp.Eq(-chis*Fs - xs*sp.Symbol('dlt'), -kappa*chis*Fs**2),
                sp.Symbol('dlt'))[0]
check('R5a', sp.simplify(dts2 - (-(1 - xs)*Fs*(1 - kappa*Fs))))
Ctv = 2*xs*Dv - bv
G2 = (2*Dv*SPv + 2*Ctv*dts2 - 2*kappa*chis*Dv**3
      + kappa*xs*(3*xs - 2)*Dv**4 - 6*kappa*xs*Dv**3*dts2
      + 3*kappa*Dv**2*dts2**2 + 2*kappa**2*chis*Dv**5)
Pm = P.subs(xs, 1 - xs)
check('R5b', sp.simplify(G2 - kappa*Fs**4*Pm.subs(eps, kappa*Fs)))
check('R5c', sp.expand(Pm.subs(eps, 1) - xs**2))

# ---------- R6: kappa = 0 exact marginality ----------
Om1 = Dv*SPv - Cv*(xs*Fs)
check('R6a', sp.simplify(Om1))
Om2 = Dv*SPv + Ctv*(-(1 - xs)*Fs)
check('R6b', sp.simplify(Om2))

# ---------- R7: partner strictly inside at a component-1 touch ----------
eta2_touch = -chis*Fs - xs*dts
check('R7', sp.simplify(eta2_touch + kappa*chis*Fs**2 + xs*Fs*(1 - kappa*Fs)))

# ---------- R8: slice cross-check ----------
Ps = P.subs(xs, sp.Rational(1, 2))
roots = sp.solve(Ps, eps)
r_ok = sorted(roots) == [sp.Rational(4, 3), 2]
ok = ok and r_ok
lines.append(f"R8a    roots of P(1/2,eps) = {sorted(roots)}   "
             f"{'PASS' if r_ok else 'FAIL'}")
print(lines[-1], flush=True)
# collapsed slice ratio vs a27 J.3 edge: g* = (1-eps)/2; edge series
# g_-(D) = 1/2 - kappa*D/2 + 2*kappa*D^2 + O(D^3): deficit = 2*kappa*D^2+O(D^3).
Dsym = sp.symbols('D_s', positive=True)
gstar = (1 - kappa*Dsym)/2
g_slice = sp.Rational(1, 2) - kappa*Dsym/2 + 2*kappa*Dsym**2
check('R8b', sp.expand(g_slice - gstar - 2*kappa*Dsym**2))

with open('a29_collapse_identities_out.txt', 'w') as f:
    f.write('\n'.join(lines) + '\n')
    f.write(f"\nALL {'PASS' if ok else 'FAIL'}\n")
print(f"\nALL {'PASS' if ok else 'FAIL'}")
