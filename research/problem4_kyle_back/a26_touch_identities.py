"""
Attempt 26 -- symbolic verification of the touch-localization identities.

All checks are exact sympy identities in the chart jet, taking as PROVEN
inputs only attempt 25's Theorem Q.1(ii) (the state system (Zhat_y) with
drift +-q^2/2 and source -2*sig*Xbar, sig*Xbar = beta^2*chi*D*Zbar) and
its consequences.  Jet formalism: functions of y with
    dy(x) = chi,  dy(Z1) = eta1,  dy(Z2) = eta2,
    dy(eta_i) = eta_i',  dy(eta_i') = eta_i'', ...
(chi = x(1-x), chi' = 1-2x, dy(chi) = chi*chi', dy(chi') = -2chi).

P1  the (a,b)-normal forms:
      chi'*D*Zbar + chi*D^2      = D*SP,   SP := x(2-3x)a + (1-x)(3x-1)b
      (1-x)*D - Zbar             = C   = chi'*a + 2(1-x)*b = 2(1-x)*D - a
      Zbar + x*D                 = Ct  = 2x*a  - chi'*b    = 2x*D    - b
      C + Ct                     = D
      (a := Z1, b := -Z2, D = a+b, Zbar = x*Z1 + (1-x)*Z2)
P2  re-derivation of Lemma Q.2's (eta)-equations from (Zhat_y) by dy
      (independent re-check of the proven display; residual 0)
P3  the v-evolution identity (the chi*D^2-conjugate barrier):
      with W := chi*D^2, v1 := eta1 + kappa*W,
      d_tau v1 = q^2/2 * dy^2 v1 + (q^2/2 + q*beta*delta) dy v1
                 + q*beta*delta * v1 + F + S_kappa,
      S_kappa = kappa*beta^2*chi*( D^3 s - (1-x)(1-3x) D^4
                                   - (3chi'+2) D^3 delta - 3 D^2 delta^2 ),
      where the dy^2(D)-terms cancel EXACTLY (no second-derivative-of-D
      residue).  Mirror identity for v2 (S~_kappa with x<->1-x mirror).
P4  the touch reduction: substituting eta1 = -kappa*W,
      eta2 = -kappa*W - delta (component-1 touch) gives
      -(F + S_kappa)/(beta^2*chi) = G1 identically, with
      G1 = 2 D*SP - 2 C delta - 2 kappa chi D^3
           + kappa (1-x)(1-3x) D^4 + 6 kappa (1-x) D^3 delta
           + 3 kappa D^2 delta^2 + 2 kappa^2 chi D^5;
      mirror for component 2 (G2 with C->Ct, delta->-delta,
      (1-x)(1-3x) -> x(3x-2), 6(1-x) -> 6x).
P5  coefficient facts: 2(1-x)D - C = a, 2xD - Ct = b (exact deficits);
      SP <= D/3 pointwise on {a,b>=0} (max of both coefficients is 1/3);
      G_i|_{kappa=0} = 2*Omega_i with Omega1 = D*SP - C*delta,
      Omega2 = D*SP + Ct*delta.
P6  the explicit counter-configuration (numeric): x = 3/10, a = 1/2,
      b = 3/2, delta = 1/2 lies inside every proven invariant
      (a,b in (0,2), D in (0,2], delta >= 0, chi|zeta_2| <= 5/8)
      and has Omega1 = D*SP - C*delta < 0  -- Omega1 is pointwise
      unsignable on the invariant set.

Run: python a26_touch_identities.py   -> a26_touch_identities_out.txt
"""
import sympy as sp

x = sp.Symbol('x')
kap = sp.Symbol('kappa')
beta = sp.Symbol('beta', positive=True)
dlt = sp.Symbol('delta')

chi = x*(1 - x)
chip = 1 - 2*x

# ---------------------------------------------------------------- jet setup
Z1, Z2 = sp.symbols('Z1 Z2')
e1, e2 = sp.symbols('eta1 eta2')
e1p, e2p = sp.symbols('eta1p eta2p')
e1pp, e2pp = sp.symbols('eta1pp eta2pp')
e1ppp, e2ppp = sp.symbols('eta1ppp eta2ppp')

JET = {x: chi, Z1: e1, Z2: e2, e1: e1p, e2: e2p,
       e1p: e1pp, e2p: e2pp, e1pp: e1ppp, e2pp: e2ppp}


def dy(expr):
    """total y-derivative through the jet."""
    out = sp.S(0)
    for v, dv in JET.items():
        out += sp.diff(expr, v)*dv
    return sp.expand(out)


D = Z1 - Z2
Zbar = x*Z1 + (1 - x)*Z2
q = beta*D
delta_j = e1 - e2          # dy(D)
s_j = e1 + e2              # dy(Sigma)
sigXbar = beta**2*chi*D*Zbar

a = Z1
b = -Z2
SP = x*(2 - 3*x)*a + (1 - x)*(3*x - 1)*b
C = chip*a + 2*(1 - x)*b
Ct = 2*x*a - chip*b

print("="*72)
print("P1: (a,b)-normal forms")
r1 = sp.expand(chip*D*Zbar + chi*D**2 - D*SP)
r2 = sp.expand((1 - x)*D - Zbar - C)
r3 = sp.expand(Zbar + x*D - Ct)
r4 = sp.expand(C + Ct - D)
r5 = sp.expand(C - (2*(1 - x)*D - a))
r6 = sp.expand(Ct - (2*x*D - b))
for name, r in [("chi'*D*Zbar+chi*D^2 - D*SP", r1),
                ("(1-x)D-Zbar - C", r2), ("Zbar+xD - Ct", r3),
                ("C+Ct-D", r4), ("C-(2(1-x)D-a)", r5),
                ("Ct-(2xD-b)", r6)]:
    print(f"  {name:32s} residual = {r}")
assert r1 == 0 and r2 == 0 and r3 == 0 and r4 == 0 and r5 == 0 and r6 == 0

# ------------------------------------------------- P2: (eta) from (Zhat_y)
print("="*72)
print("P2: Lemma Q.2's (eta)-equations re-derived from (Zhat_y) by dy")
RHS1 = sp.expand(q**2/2*(e1p + e1) - 2*sigXbar)
RHS2 = sp.expand(q**2/2*(e2p - e2) - 2*sigXbar)

F = -2*beta**2*chi*(chip*D*Zbar + chi*D**2 + (Zbar + x*D)*e1
                    + ((1 - x)*D - Zbar)*e2)
eta1_ev = sp.expand(q**2/2*e1pp + (q**2/2 + q*beta*delta_j)*e1p
                    + q*beta*delta_j*e1 + F)
eta2_ev = sp.expand(q**2/2*e2pp + (q*beta*delta_j - q**2/2)*e2p
                    - q*beta*delta_j*e2 + F)
rA = sp.expand(dy(RHS1) - eta1_ev)
rB = sp.expand(dy(RHS2) - eta2_ev)
print(f"  d_tau eta1 residual = {rA}")
print(f"  d_tau eta2 residual = {rB}")
assert rA == 0 and rB == 0

# ------------------------------------------------- P3: the barrier identity
print("="*72)
print("P3: the chi*D^2-conjugate barrier evolution identity")
W = chi*D**2
dtauW = sp.expand(2*chi*D*(RHS1 - RHS2))       # x is tau-independent
dyW = dy(W)
dy2W = dy(dyW)

S_kap = kap*beta**2*chi*sp.expand(
    D**3*s_j - (1 - x)*(1 - 3*x)*D**4 - (3*chip + 2)*D**3*delta_j
    - 3*D**2*delta_j**2)
St_kap = kap*beta**2*chi*sp.expand(
    D**3*s_j - x*(3*x - 2)*D**4 - (3*chip - 2)*D**3*delta_j
    - 3*D**2*delta_j**2)

# v1 = eta1 + kap*W :  d_tau v1 vs the claimed operator form
lhs1 = sp.expand(dy(RHS1) + kap*dtauW)
rhs1 = sp.expand(q**2/2*(e1pp + kap*dy2W)
                 + (q**2/2 + q*beta*delta_j)*(e1p + kap*dyW)
                 + q*beta*delta_j*(e1 + kap*W) + F + S_kap)
rV1 = sp.expand(lhs1 - rhs1)
print(f"  v1-evolution residual = {rV1}")
assert rV1 == 0

# v2 = eta2 + kap*W (mirror operator: drift q*beta*delta - q^2/2,
#                    zeroth order -q*beta*delta)
lhs2 = sp.expand(dy(RHS2) + kap*dtauW)
rhs2 = sp.expand(q**2/2*(e2pp + kap*dy2W)
                 + (q*beta*delta_j - q**2/2)*(e2p + kap*dyW)
                 - q*beta*delta_j*(e2 + kap*W) + F + St_kap)
rV2 = sp.expand(lhs2 - rhs2)
print(f"  v2-evolution residual = {rV2}")
assert rV2 == 0

# exact dy^2(D)-cancellation: neither S_kap nor St_kap contains eta_i'
for nm, S in [("S_kappa", S_kap), ("S~_kappa", St_kap)]:
    ok = all(sp.diff(S, v) == 0 for v in (e1p, e2p, e1pp, e2pp))
    print(f"  {nm} contains no eta' or eta'' (dy^2 D cancelled): {ok}")
    assert ok

# ------------------------------------------------- P4: touch reduction -> G
print("="*72)
print("P4: touch reduction -(F+S_kappa)/(beta^2 chi) = G_i")
G1 = (2*D*SP - 2*C*dlt - 2*kap*chi*D**3 + kap*(1 - x)*(1 - 3*x)*D**4
      + 6*kap*(1 - x)*D**3*dlt + 3*kap*D**2*dlt**2 + 2*kap**2*chi*D**5)
G2 = (2*D*SP + 2*Ct*dlt - 2*kap*chi*D**3 + kap*x*(3*x - 2)*D**4
      - 6*kap*x*D**3*dlt + 3*kap*D**2*dlt**2 + 2*kap**2*chi*D**5)

sub1 = {e1: -kap*W, e2: -kap*W - dlt}      # component-1 touch
r1t = sp.expand(-(F.subs(sub1) + S_kap.subs(sub1))/(beta**2*chi) - G1)
r1t = sp.simplify(r1t)
print(f"  component-1 touch residual = {r1t}")
assert r1t == 0

sub2 = {e2: -kap*W, e1: -kap*W + dlt}      # component-2 touch (delta<=0
r2t = sp.expand(-(F.subs(sub2) + St_kap.subs(sub2))/(beta**2*chi) - G2)
r2t = sp.simplify(r2t)                      # there; dlt is the free symbol)
print(f"  component-2 touch residual = {r2t}")
assert r2t == 0

rk0 = sp.expand(G1.subs(kap, 0) - 2*(D*SP - C*dlt))
rk0b = sp.expand(G2.subs(kap, 0) - 2*(D*SP + Ct*dlt))
print(f"  G1|_kappa=0 - 2*Omega1 = {rk0};  G2|_kappa=0 - 2*Omega2 = {rk0b}")
assert rk0 == 0 and rk0b == 0

# ------------------------------------------------- P5: coefficient facts
print("="*72)
print("P5: coefficient extrema")
c1 = x*(2 - 3*x)
c2 = (1 - x)*(3*x - 1)
m1 = sp.maximum(c1, x, sp.Interval(0, 1))
m2 = sp.maximum(c2, x, sp.Interval(0, 1))
print(f"  max_[0,1] x(2-3x)      = {m1}  (at x=1/3)")
print(f"  max_[0,1] (1-x)(3x-1)  = {m2}  (at x=2/3)")
assert m1 == sp.Rational(1, 3) and m2 == sp.Rational(1, 3)
lo1 = sp.minimum(c1, x, sp.Interval(0, 1))
lo2 = sp.minimum(c2, x, sp.Interval(0, 1))
print(f"  min_[0,1] x(2-3x)      = {lo1} (at x=1);  "
      f"min_[0,1] (1-x)(3x-1) = {lo2} (at x=0)")
# hence SP <= D/3 and SP >= -D on {a,b >= 0, a+b=D}

# ------------------------------------------------- P6: counter-configuration
print("="*72)
print("P6: explicit interior configuration with Omega1 < 0")
vals = {x: sp.Rational(3, 10), Z1: sp.Rational(1, 2),
        Z2: -sp.Rational(3, 2)}
aval = vals[Z1]
bval = -vals[Z2]
Dv = aval + bval
dv = sp.Rational(1, 2)                      # delta = -eta2
SPv = SP.subs(vals)
Cv = C.subs(vals)
Om1 = Dv*SPv - Cv*dv
chiv = chi.subs(vals)
print(f"  x=3/10, a=1/2, b=3/2, delta=1/2:")
print(f"    D = {Dv}, SP = {SPv}, C = {Cv}")
print(f"    D*SP = {Dv*SPv}, C*delta = {Cv*dv}")
print(f"    Omega1 = {Om1}  = {float(Om1):.4f}  (< 0)")
print(f"    invariant check: a,b in (0,2): {0 < aval < 2 and 0 < bval < 2}; "
      f"D <= 2: {Dv <= 2}; delta >= 0: {dv >= 0}; "
      f"chi|zeta2| = |eta2| = {dv} <= 5/8: {dv <= sp.Rational(5, 8)}")
assert Om1 < 0

# P6b: the same configuration is signable under the barrier (kappa >= 1/8)
print("  P6b: G1 at the same configuration under the barrier:")
Dv_, SPv_, Cv_ = Dv, SPv, Cv
chi_v = chiv
xv = vals[x]
for kv in (sp.Rational(1, 8), sp.Rational(1, 4), sp.Rational(1, 2)):
    G1v = (2*Dv_*SPv_ - 2*Cv_*dv - 2*kv*chi_v*Dv_**3
           + kv*(1 - xv)*(1 - 3*xv)*Dv_**4 + 6*kv*(1 - xv)*Dv_**3*dv
           + 3*kv*Dv_**2*dv**2 + 2*kv**2*chi_v*Dv_**5)
    print(f"    kappa = {kv}:  G1 = {G1v} = {float(G1v):+.4f}")
    if kv >= sp.Rational(1, 8):
        assert G1v > 0

# P6c: the symmetric-point failure corner of B(kappa) is nonempty:
# x=1/2, a=b=D/2, minimized over delta >= 0 -- exact thresholds
print("  P6c: B(kappa)-entry thresholds at the symmetric point "
      "(x=1/2, a=b=D/2):")
import numpy as np
for kv in (0.125, 0.25, 0.49):
    Dc = None
    for Dn in np.arange(1.2, 0.02, -0.005):
        SPn = Dn/4.0
        Cn = Dn/2.0
        chin = 0.25
        G0 = (2*Dn*SPn - 2*kv*chin*Dn**3 + kv*0.5*(-0.5)*Dn**4
              + 2*kv**2*chin*Dn**5)
        L = 6*kv*0.5*Dn**3 - 2*Cn
        Gm = G0 if L >= 0 else G0 - L**2/(12*kv*Dn**2)
        if Gm < 0:
            ds = 0.0 if L >= 0 else -L/(6*kv*Dn**2)
            Dc = (Dn, ds)
            break
    print(f"    kappa = {kv}: G_min < 0 first at D = {Dc[0]:.3f} "
          f"(delta* = {Dc[1]:.3f})")
print("="*72)
print("ALL CHECKS PASS")
