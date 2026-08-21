"""
Attempt 27 -- symbolic verification of the D-gradient (ratio) coupling
identities.

All checks are exact sympy identities in the chart jet (same formalism as
a26_touch_identities.py), taking as PROVEN inputs only attempt 25's
Theorem Q.1(ii) (the state system (Zhat_y)) and its consequences
(Lemma Q.2's (eta)-equations, re-derived from (Zhat_y) as in a26 P2).

R1  the D-factorization of the source:
      F = -2 beta^2 chi [ D*SP + D*s/2 + delta*(Zbar - chi'*D/2) ]
    (exact; every term of F carries a factor D or delta = dy(D), so
    F/D is regular in the ratio variables u = delta/D, v = s/D).

R2  the closed ratio-jet system (u = delta/D = dy(log D), v = s/D):
      d_tau u = q^2 [ 1/2 dy^2 u + 2 u dy u + u^3 + 1/2 dy v + u v ]
      d_tau v = q^2 [ 1/2 dy^2 v + 2 u dy v + 1/2 dy u + u^2 v
                      + (3/2) u^2 - v^2/2 ] + 2F/D
    -- exact rational-function identities in the jet; both transports
    are the SAME 2 q^2 u dy (so they cancel against dy P = 0 at an
    extremum of the pair functional), the mismatch is the pair
    (1/2 dy v, 1/2 dy u), and every superlinear term carries q^2
    (so it linearizes under |delta|,|s| <= 2c via q^2 u^4 =
    beta^2 delta^2 u^2 etc.).

R3  the linearization identities:
      q^2 u^4 = beta^2 delta^2 u^2,   q^2 u^2 v^2 = beta^2 delta^2 v^2,
      q^2 u^2 = beta^2 delta^2,       q^2 v^3   = beta^2 s^2 v.

R4  corner geometry at the symmetric slice (x=1/2, a=b=D/2, delta=g*D):
      G1/D^2 = 1/2 - g - kappa D/2 - kappa D^2/4 + 3 kappa g D^2
               + 3 kappa g^2 D^2 + kappa^2 D^3/2   (exact identity);
      the failure edge g_-(D) = 1/2 - kappa D/2 + 2 kappa D^2 + O(D^3)
      (exact series);
      witness: g = 1/2, kappa = 49/100, D = 1/5 gives G1 < 0 (failure
      configs with g = 1/2 exist at small D: no ratio bound with
      g0 >= 1/2 can empty the corner);
      slice failure threshold: for D < 1/sqrt(3 kappa), slice failure
      possible iff psi(D) := 12 kappa D^2 - 6 kappa^2 D^3
      - 12 kappa^2 D^4 + 6 kappa^3 D^5 <= 1; for D >= 1/sqrt(3 kappa)
      iff G1(delta=0) <= 0, which is FALSE on [1/sqrt(3 kappa), 2] at
      kappa = 49/100 -- so slice failure  <=>  D <= D_sym(kappa),
      D_sym the smallest root of psi = 1; exact root isolation at
      kappa = 1/8, 1/4, 49/100 (calibrates a26 P6c's scans
      0.88 / 0.63 / 0.46).

R5  the nu-necessary condition (general x):  for delta >= 0,
      G1 >= 2 D*SP - 2 C delta + 3 kappa D^2 delta^2 - 2 kappa chi D^3
            - (kappa/3) D^4
    (dropped terms 6 kappa (1-x) D^3 delta >= 0, 2 kappa^2 chi D^5 >= 0,
     and kappa (1-x)(1-3x) D^4 >= -(kappa/3) D^4 since
     min_[0,1] (1-x)(1-3x) = -1/3); hence G1 <= 0 and delta >= 0 force
     C > 0 and  g = delta/D >= nu := [SP - kappa chi D^2
     - (kappa/6) D^3]_+ / C  whenever the bracket is positive.
     Mirror for component 2 with C -> Ct, delta -> -delta,
     x(3x-2) whose min on [0,1] is also -1/3.

R6  g_crit(kappa) := min over the slice corner D in (0, D_sym] of the
      failure edge g_-(D; kappa)  -- dense scan (NUMERICAL constant)
      at kappa = 49/100, 1/4, 1/8.

Run: python a27_ratio_identities.py  -> a27_ratio_identities_out.txt
"""
import sympy as sp

x = sp.Symbol('x')
kap = sp.Symbol('kappa', positive=True)
beta = sp.Symbol('beta', positive=True)
dlt = sp.Symbol('delta')
gsym = sp.Symbol('g')
Dsym = sp.Symbol('D', positive=True)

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
    for v_, dv in JET.items():
        out += sp.diff(expr, v_)*dv
    return sp.together(out)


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

# the proven state system (Zhat_y), attempt 25 Theorem Q.1(ii)
RHS1 = sp.expand(q**2/2*(e1p + e1) - 2*sigXbar)
RHS2 = sp.expand(q**2/2*(e2p - e2) - 2*sigXbar)

# Lemma Q.2's source (re-derived from (Zhat_y) in a26 P2, residual 0)
F = -2*beta**2*chi*(chip*D*Zbar + chi*D**2 + (Zbar + x*D)*e1
                    + ((1 - x)*D - Zbar)*e2)

print("="*72)
print("R1: the D-factorization of F")
Ffac = -2*beta**2*chi*(D*SP + D*s_j/2 + delta_j*(Zbar - chip*D/2))
r1 = sp.expand(F - Ffac)
print(f"  F - (-2 b^2 chi [D*SP + D*s/2 + delta*(Zbar - chi'D/2)]) = {r1}")
assert r1 == 0

# ------------------------------------------------- R2: the ratio-jet system
print("="*72)
print("R2: the closed (u,v) ratio-jet system")
u = delta_j/D
v = s_j/D

# tau-derivatives from the (eta)-equations (a26 P2: d_tau eta_i = dy(RHS_i))
dtau_e1 = dy(RHS1)
dtau_e2 = dy(RHS2)
dtau_D = RHS1 - RHS2
dtau_u = sp.together((dtau_e1 - dtau_e2)/D - delta_j*dtau_D/D**2)
dtau_v = sp.together((dtau_e1 + dtau_e2)/D - s_j*dtau_D/D**2)

claim_u = q**2*(sp.Rational(1, 2)*dy(dy(u)) + 2*u*dy(u) + u**3
                + sp.Rational(1, 2)*dy(v) + u*v)
claim_v = (q**2*(sp.Rational(1, 2)*dy(dy(v)) + 2*u*dy(v)
                 + sp.Rational(1, 2)*dy(u) + u**2*v
                 + sp.Rational(3, 2)*u**2
                 - sp.Rational(1, 2)*v**2)
           + 2*F/D)

rU = sp.simplify(sp.together(dtau_u - claim_u))
rV = sp.simplify(sp.together(dtau_v - claim_v))
print(f"  d_tau u residual = {rU}")
print(f"  d_tau v residual = {rV}")
assert rU == 0 and rV == 0

# ------------------------------------------------- R3: linearizations
print("="*72)
print("R3: q^2-weighted linearization identities")
for nm, lhs, rhs in [
        ("q^2 u^4 = b^2 delta^2 u^2", q**2*u**4, beta**2*delta_j**2*u**2),
        ("q^2 u^2 v^2 = b^2 delta^2 v^2", q**2*u**2*v**2,
         beta**2*delta_j**2*v**2),
        ("q^2 u^2 = b^2 delta^2", q**2*u**2, beta**2*delta_j**2),
        ("q^2 v^3 = b^2 s^2 v", q**2*v**3, beta**2*s_j**2*v)]:
    r = sp.simplify(lhs - rhs)
    print(f"  {nm}: residual = {r}")
    assert r == 0

# ------------------------------------------------- R4: slice corner geometry
print("="*72)
print("R4: symmetric-slice corner geometry")
G1 = (2*D*SP - 2*C*dlt - 2*kap*chi*D**3 + kap*(1 - x)*(1 - 3*x)*D**4
      + 6*kap*(1 - x)*D**3*dlt + 3*kap*D**2*dlt**2 + 2*kap**2*chi*D**5)
# slice substitution: x=1/2, Z1 = D/2, Z2 = -D/2, delta = g*D, D -> Dsym
slice_sub = {x: sp.Rational(1, 2), Z1: Dsym/2, Z2: -Dsym/2, dlt: gsym*Dsym}
G1s = sp.expand(G1.subs(slice_sub)/Dsym**2)
claim_slice = (sp.Rational(1, 2) - gsym - kap*Dsym/2 - kap*Dsym**2/4
               + 3*kap*gsym*Dsym**2 + 3*kap*gsym**2*Dsym**2
               + kap**2*Dsym**3/2)
r4 = sp.expand(G1s - claim_slice)
print(f"  G1/D^2 |slice - claim = {r4}")
assert r4 == 0

# failure edge series: smaller root g_-(D) of the g-quadratic
Aq = 3*kap*Dsym**2
Bq = -1 + 3*kap*Dsym**2
Cq = (sp.Rational(1, 2) - kap*Dsym/2 - kap*Dsym**2/4 + kap**2*Dsym**3/2)
# claim_slice = Aq g^2 + Bq g + Cq
rquad = sp.expand(claim_slice - (Aq*gsym**2 + Bq*gsym + Cq))
assert rquad == 0
gminus = (-Bq - sp.sqrt(Bq**2 - 4*Aq*Cq))/(2*Aq)
ser = sp.series(gminus, Dsym, 0, 3).removeO()
ser = sp.expand(ser)
print(f"  g_-(D) series at D=0: {ser}")
# expected: 1/2 - kap*D/2 + (2*kap + ...)*D^2 -- print and check low order
c0 = ser.coeff(Dsym, 0)
c1 = ser.coeff(Dsym, 1)
assert c0 == sp.Rational(1, 2) and c1 == -kap/2
print(f"    constant term = {c0}, linear coefficient = {c1}  "
      "(edge -> 1/2 from below as D -> 0)")

# witness: g = 1/2, kappa = 49/100, D = 1/5
wit = claim_slice.subs({gsym: sp.Rational(1, 2), kap: sp.Rational(49, 100),
                        Dsym: sp.Rational(1, 5)})
print(f"  witness G1/D^2 at g=1/2, kappa=49/100, D=1/5: {wit} "
      f"= {float(wit):+.5f}  (< 0: in B(kappa))")
assert wit < 0

# slice failure threshold: psi(D) and exact roots
psi = sp.expand(12*kap*Dsym**2 - 6*kap**2*Dsym**3 - 12*kap**2*Dsym**4
                + 6*kap**3*Dsym**5)
# psi is exactly (L^2 - 12 kap D^2 G0)/D^2 ... verify the identity:
L = 6*kap*sp.Rational(1, 2)*Dsym**3 - 2*(Dsym/2)     # 3 kap D^3 - D
G0 = sp.expand(claim_slice.subs(gsym, 0)*Dsym**2)    # G1(delta=0) on slice
rpsi = sp.expand((L**2 - 12*kap*Dsym**2*G0)/Dsym**2 - (1 - psi))
print(f"  (L^2 - 12 kap D^2 G0)/D^2 - (1 - psi) = {rpsi}")
assert rpsi == 0
print("  slice failure for D < 1/sqrt(3 kap)  <=>  psi(D) <= 1;")
print("  exact D_sym(kappa) (smallest positive root of psi = 1):")
for kv in (sp.Rational(1, 8), sp.Rational(1, 4), sp.Rational(49, 100)):
    poly = sp.Poly(sp.expand((psi - 1).subs(kap, kv)), Dsym)
    roots = [r for r in sp.polys.polyroots.roots(poly, multiple=True)
             if r.is_real and r > 0]
    if not roots:
        rts = sp.polys.rootoftools.CRootOf
        n = sp.degree(poly)
        roots = []
        for i in range(n):
            rt = sp.CRootOf(poly, i)
            if rt.is_real and rt > 0:
                roots.append(rt)
    Ds = min(roots)
    print(f"    kappa = {kv}:  D_sym = {sp.nsimplify(Ds, rational=False)}"
          f" = {float(Ds):.6f}")
    # uniqueness of the threshold on the vertex branch: psi - 1 has
    # exactly ONE root in (0, 1/sqrt(3 kap)), so on that branch
    # failure <=> D <= D_sym (psi(0)=0 <= 1 fixes the side).
    _bound = 1/sp.sqrt(3*kv)
    nr = sum(1 for r in poly.real_roots() if r > 0 and r < _bound)
    print(f"      roots of psi-1 in (0, 1/sqrt(3 kappa)): {nr} (= 1)")
    assert nr == 1
    # check G0 > 0 on (0, 2] EXACTLY (real-root count of the quartic/D^2
    # on the interval is zero, plus positivity at one point) -- so for
    # D >= 1/sqrt(3 kap) (where the delta-parabola's vertex is at
    # delta <= 0) slice failure would need G0 <= 0: excluded.
    G0red = sp.Poly(sp.expand(G0.subs(kap, kv)/Dsym**2), Dsym)
    nroots = G0red.count_roots(0, 2)
    val1 = G0red.eval(1)
    print(f"      G1(delta=0)/D^2 on slice: real roots in (0,2] = "
          f"{nroots}; value at D=1: {val1} = {float(val1):+.4f} (> 0)")
    assert nroots == 0 and val1 > 0

# ------------------------------------------------- R5: nu-necessary cond.
print("="*72)
print("R5: the nu-necessary condition (coefficient extrema)")
m1 = sp.minimum((1 - x)*(1 - 3*x), x, sp.Interval(0, 1))
m2 = sp.minimum(x*(3*x - 2), x, sp.Interval(0, 1))
print(f"  min_[0,1] (1-x)(1-3x) = {m1}  (at x = 2/3)")
print(f"  min_[0,1] x(3x-2)     = {m2}  (at x = 1/3)")
assert m1 == sp.Rational(-1, 3) and m2 == sp.Rational(-1, 3)
# identity behind the chain: G1 - [2 D SP - 2 C dlt + 3 kap D^2 dlt^2
#   - 2 kap chi D^3 + kap (1-x)(1-3x) D^4] = 6 kap (1-x) D^3 dlt
#   + 2 kap^2 chi D^5  (both >= 0 for dlt >= 0)
chain = sp.expand(G1 - (2*D*SP - 2*C*dlt + 3*kap*D**2*dlt**2
                        - 2*kap*chi*D**3 + kap*(1 - x)*(1 - 3*x)*D**4)
                  - 6*kap*(1 - x)*D**3*dlt - 2*kap**2*chi*D**5)
print(f"  chain identity residual = {chain}")
assert chain == 0
G2m = (2*D*SP + 2*Ct*dlt - 2*kap*chi*D**3 + kap*x*(3*x - 2)*D**4
       - 6*kap*x*D**3*dlt + 3*kap*D**2*dlt**2 + 2*kap**2*chi*D**5)
chain2 = sp.expand(G2m - (2*D*SP + 2*Ct*dlt + 3*kap*D**2*dlt**2
                          - 2*kap*chi*D**3 + kap*x*(3*x - 2)*D**4)
                   + 6*kap*x*D**3*dlt - 2*kap**2*chi*D**5)
print(f"  mirror chain identity residual = {chain2}")
assert chain2 == 0

# ------------------------------------------------- R6: g_crit scan
print("="*72)
print("R6: g_crit(kappa) = min over the slice corner of the failure edge")
import numpy as np
for kv in (0.125, 0.25, 0.49):
    # D_sym numerically
    co = [6*kv**3, -12*kv**2, -6*kv**2, 12*kv, 0, -1]
    rts = np.roots(co)
    rts = [r.real for r in rts if abs(r.imag) < 1e-12 and r.real > 0]
    Ds = min(rts)
    Dg = np.linspace(1e-4, Ds, 20000)
    Aqn = 3*kv*Dg**2
    Bqn = -1 + 3*kv*Dg**2
    Cqn = 0.5 - kv*Dg/2 - kv*Dg**2/4 + kv**2*Dg**3/2
    disc = Bqn**2 - 4*Aqn*Cqn
    ok = disc >= 0
    gm = (-Bqn[ok] - np.sqrt(disc[ok]))/(2*Aqn[ok])
    i = int(np.argmin(gm))
    print(f"  kappa = {kv}: D_sym = {Ds:.4f};  g_crit = {gm.min():.4f} "
          f"at D = {Dg[ok][i]:.4f}   (edge at D_sym: {gm[-1]:.4f})")
print("="*72)
print("ALL CHECKS PASS")
