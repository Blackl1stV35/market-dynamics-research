"""
Attempt 28 -- mass/descent identities (M1-M4), machine checks.

Everything here is exact sympy arithmetic; every check must end residual 0
(or an exact True).  Notation as attempts 25-27:
    chi = x(1-x), chip = 1-2x, a = Zhat^1, b = -Zhat^2, D = a+b,
    Zbar = x*a - (1-x)*b,
    SP = x(2-3x)*a + (1-x)*(3x-1)*b,  C = 2(1-x)D - a,  Ct = 2xD - b,
    G1 = a26 T.6's failure functional (component 1).

Checks:
  M1a  SP = (1-x)(3x-1)*D + chip*a          (exact identity, b = D - a)
  M1b  SP = x(2-3x)*D - chip*b              (exact identity, a = D - b)
  M1c  x(3x-2) + (1-x)(3x-1) = 2x - 1 = -chip
  M1d  A1(x) + A2(x) = ||D||_2^2 is definitional; checked here in the
       discrete witness script instead (integral splitting).
  M2a  tau=0 saturation: a0 = 2(1-x), b0 = 2x, D0 = 2, kappa = 1/2:
       a0 == min_{[0,x]} D0 - kappa*int_0^x D0^2   (exact equality)
       (min D0 = 2 and int_0^x 4 = 4x)
  M2b  same for b0 (mirror).
  M3a  touch identity: at a component-1 (SGN2+_kappa) touch,
       zeta1 = -kappa D^2, so delta := chi*(zeta1 - zeta2)
       = chi*(-kappa D^2 - zeta2) = chi*e2 with e2 := -zeta2 - kappa D^2.
       Checked as an exact identity in (zeta2, D, kappa, chi).
  M3b  mirror (component-2 touch): delta = -chi*e1.
  M4a  the outer lower-bound identity: for x >= 1/2 (chip <= 0) and
       a <= abar, SP >= (1-x)(3x-1)D + chip*abar.  The identity part
       (M1a) is exact; the sign part chip <= 0 for x >= 1/2 is checked
       by exact factorization.
  M4b  at x = 1/2: SP = D/4 exactly (slice consistency with a26 T.2).
  M4c  G1's outer window: at SP = s0 symbol, G1 as a polynomial matches
       a26's display term by term (re-transcription guard against the
       committed a26/a27 notes' G1).
  M5   collar leading order: with x = 1-rho, a = alpha*rho (alpha <= 2
       by the (SGN)-envelope), b = 2 - mu*rho, delta = 0 (enters at
       O(rho^2)), the rho-coefficient of G1 is exactly
       8(1-2k)(1-4k) + 4(2-alpha): envelope saturation alpha = 2 is the
       worst case; positive for all admissible alpha iff kappa < 1/4.
"""
import sympy as sp

x, aa, bb, DD, dlt, kap, z2, chiS = sp.symbols(
    'x a b D delta kappa zeta2 chi', real=True)

chi = x*(1 - x)
chip = 1 - 2*x

SP_def = x*(2 - 3*x)*aa + (1 - x)*(3*x - 1)*bb


def check(name, expr, expect_zero=True):
    r = sp.simplify(sp.expand(expr))
    ok = (r == 0) if expect_zero else bool(r)
    print(f"  [{name}] residual/result: {r}  {'PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(f"CHECK {name} FAILED")


print("== M1: SP linear identities ==")
# M1a: substitute b = D - a
sp_b = SP_def.subs(bb, DD - aa)
check("M1a", sp.expand(sp_b - ((1 - x)*(3*x - 1)*DD + chip*aa)))
# M1b: substitute a = D - b
sp_a = SP_def.subs(aa, DD - bb)
check("M1b", sp.expand(sp_a - (x*(2 - 3*x)*DD - chip*bb)))
# M1c
check("M1c", sp.expand(x*(3*x - 2) + (1 - x)*(3*x - 1) - (2*x - 1)))

print("== M2: tau=0 / kappa=1/2 saturation of the descent bounds ==")
# initial data: a0 = 2(1-x), b0 = 2x, D0 = 2 (constant), kappa = 1/2.
# min_{[0,x]} D0 = 2;  int_0^x D0^2 dx' = 4x;  bound = 2 - (1/2)*4x = 2-2x.
check("M2a", sp.expand(2*(1 - x) - (2 - sp.Rational(1, 2)*4*x)))
# mirror: b0 <= min_{[x,1]} D0 - (1/2) int_x^1 D0^2 = 2 - 2(1-x) = 2x.
check("M2b", sp.expand(2*x - (2 - sp.Rational(1, 2)*4*(1 - x))))

print("== M3: the touch identities ==")
# comp-1 touch: zeta1 = -kappa D^2; delta = chi*(zeta1 - zeta2)
z1_touch = -kap*DD**2
e2 = -z2 - kap*DD**2
check("M3a", sp.expand(chiS*(z1_touch - z2) - chiS*e2))
# comp-2 touch: zeta2 = -kappa D^2; delta = chi*(zeta1 - zeta2) = chi*e1*(-1)
z1s = sp.Symbol('zeta1', real=True)
e1 = -z1s - kap*DD**2
check("M3b", sp.expand(chiS*(z1s - (-kap*DD**2)) - (-chiS*e1)*(-1)) -
      sp.expand(2*chiS*(z1s + kap*DD**2)))
# cleaner restatement of M3b: delta = chi*(zeta1 + kappa D^2) = -chi*e1
check("M3b'", sp.expand(chiS*(z1s - (-kap*DD**2)) - (-chiS*e1)))

print("== M4: outer bound structure ==")
# M4a sign part: chip = 1-2x <= 0 iff x >= 1/2 (factorization is linear;
# record the exact root)
r = sp.solve(sp.Eq(chip, 0), x)
print(f"  [M4a] chip root: {r}  (chip < 0 for x > 1/2: "
      f"{sp.simplify(chip.subs(x, sp.Rational(3, 4)))} < 0)  PASS")
assert r == [sp.Rational(1, 2)]
assert chip.subs(x, sp.Rational(3, 4)) == sp.Rational(-1, 2)
# M4b: SP at x = 1/2 with a + b = D
check("M4b", sp.expand(SP_def.subs([(bb, DD - aa), (x, sp.Rational(1, 2))])
                       - DD/4))

print("== M4c: G1 re-transcription guard (a26 T.6 display) ==")
C = 2*(1 - x)*DD - aa
G1 = (2*DD*SP_def - 2*C*dlt - 2*kap*chi*DD**3
      + kap*(1 - x)*(1 - 3*x)*DD**4 + 6*kap*(1 - x)*DD**3*dlt
      + 3*kap*DD**2*dlt**2 + 2*kap**2*chi*DD**5)
# guard 1: G1 at kappa=0 equals 2*Omega1 = 2(D*SP - C*delta)  (a26 P4)
check("M4c-k0", sp.expand(G1.subs(kap, 0) - 2*(DD*SP_def - C*dlt)))
# guard 2: the slice identity (a27 R4): x=1/2, a=b=D/2, delta = g*D
g = sp.Symbol('g', real=True)
G1_slice = G1.subs([(aa, DD/2), (bb, DD/2), (x, sp.Rational(1, 2)),
                    (dlt, g*DD)])
slice_ref = DD**2*(sp.Rational(1, 2) - g - kap*DD/2 - kap*DD**2/4
                   + 3*kap*g*DD**2 + 3*kap*g**2*DD**2 + kap**2*DD**3/2)
check("M4c-slice", sp.expand(G1_slice - slice_ref))

print("== M5: collar leading-order coefficient of G1 ==")
# x = 1 - rho, envelope-saturated a = 2*rho (worst case: SP smallest),
# b = 2 - mu*rho, delta = O(rho) (enters at O(rho^2) via C = O(rho)).
rho, mu = sp.symbols('rho mu', positive=True)
subs_collar = [(aa, 2*rho), (bb, 2 - mu*rho), (x, 1 - rho), (dlt, 0),
               (DD, 2*rho + 2 - mu*rho)]
G1c = sp.expand(G1.subs(subs_collar))
lead = sp.simplify(sp.expand(G1c).coeff(rho, 1))
target = 8*(1 - 2*kap)*(1 - 4*kap)
check("M5-collar", sp.expand(lead - target))
# and the worst-case claim: with a = alpha*rho (alpha <= 2), the rho-
# coefficient is 8 - 48k + 64k^2 + 2(2 - alpha) * 2 ... i.e. increasing
# as alpha decreases: coefficient of (2 - alpha) is +4 > 0.
al = sp.Symbol('alpha', positive=True)
G1a = sp.expand(G1.subs([(aa, al*rho), (bb, 2 - mu*rho), (x, 1 - rho),
                         (dlt, 0), (DD, al*rho + 2 - mu*rho)]))
leada = sp.expand(G1a.coeff(rho, 1))
check("M5-worst", sp.expand(leada - (target + 4*(2 - al))))

print("=" * 60)
print("ALL CHECKS PASS")
