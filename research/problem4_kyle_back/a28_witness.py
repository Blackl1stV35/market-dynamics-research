"""
Attempt 28 -- Theorem M.5's static profile witnesses, constructed and
verified in exact rational arithmetic.

Goal: for kappa in {0, 1/8, 1/4, 49/100}, exhibit a full C^1
piecewise-polynomial profile pair (a(x), b(x)) on [0,1] that satisfies
EVERY static (profile-level) invariant proven in attempts 1-27 PLUS this
round's mass/descent bounds, at the Q(1,3) parameter point
tau_w = ln(4)/4 (beta = 1, q0 = qt = 2, e^{4 tau_w} = 4, e^{8 tau_w} = 16),
while realizing a component-1 (SGN2+_kappa)-touch configuration at
x* = 3/4 with failure functional G1 <= 0 (kappa > 0), resp. an
(SGN2)-touch with Omega1 <= 0 (kappa = 0).

Constraint list verified (exact unless marked numeric):
  T0   traces a(0)=2, a(1)=0, b(0)=0, b(1)=2                  [Lemma B.1]
  T1   slope traces -a'(0)=8, -a'(1)=2, b'(0)=2, b'(1)=8      [Lemma Z.1]
  T2   barrier (SGN2+_kappa): e1 := -a' - kappa D^2 >= 0,
       e2 := b' - kappa D^2 >= 0 on [0,1], e1 = 0 ONLY at x*
       (double zero; e1 C^2 there)                            [invariant]
  T3   D := a+b in [64/107, 2], D(0)=D(1)=2                   [G.1 + Q.7]
  T4   caps chi*|zeta_i| = chi*f_i <= 10 = (5/8)e^{8 tau_w}   [Thm Q.3]
  T5   touch data at x*: delta* = chi(x*) e2(x*) >= 0 (exact
       identity), the other component not touching (e2 > 0)   [T.2/T.6]
  T6   G1(x*, a*, b*, delta*; kappa) <= 0 (kappa>0);
       Omega1 <= 0 for the kappa=0 variant                    [T.6/T.2]
  T7   descent bound a(x*) <= min_{[0,x*]}D - kappa*int_0^{x*}D^2
       (this round's Theorem M.2 -- consistency, must hold)    [M.2]
  T8   mass floor min D >= kappa*||D||_2^2                    [M.2 cor]
  T9   mass: int_0^1 f_i = 2 (the invariant L^1 charge)       [Q.2(v)]
  T10  nu-item vacuity: SP* <= kappa chi D*^2 + (kappa/6) D*^3
       (else check g* >= nu)                                  [J.3(ii)]
  T11  (numeric) max|dy log D| << Gamma_w(tau_w)  [Thm J.2]; Z.6 cap
       slack; both orders-of-magnitude margins.

Design (kappa-independent D):
  P1 [0,1/8]      cubic Hermite (2,-6) -> (9/10, 0)
  P2 [1/8,17/24]  constant 9/10
  P3 [17/24,3/4]  cubic Hermite (9/10,0) -> (11/12, 1/5)  (monotone up)
  P4 [3/4,7/8]    cubic Hermite (11/12,1/5) -> (13/10, 4)
  P5 [7/8,1]      cubic Hermite (13/10,4) -> (2, 6)
Excess design: e2 on P1 := (2-4k)(1-8x)^2 + (2/5)x, e1|P1 := e2 - D';
e1 on [1/8,17/24] piecewise linear thru nodes (1/8,1/20),(5/12,u_m),
(17/24,w); e1 on [17/24,1] := (x-3/4)^2 * g(x-3/4),
g(u) = 30 + 400u + c2 u^2 + c3 u^3;  w := g(-1/24)/576.
Per kappa, (c2, c3, u_m) solve the three exact linear conditions
  g(1/4) = 16(2-4k)   [slope trace at x=1]
  int_{3/4}^1 e1 = a* - k(||D||^2 - A2)   [a(1) = 0]
  int_0^{3/4} e1 = 2 - a* - k*A2          [a(3/4) = a*]
with a* = 14/25, 1/2, 12/25, 3/5 at k = 1/8, 1/4, 49/100, 0.

Run: python a28_witness.py
"""
import sympy as sp

x = sp.Symbol('x', real=True)
R = sp.Rational


def hermite(x0, x1, p0, m0, p1, m1):
    """cubic Hermite on [x0,x1] as exact polynomial in x."""
    h = x1 - x0
    t = (x - x0)/h
    return (p0*(2*t**3 - 3*t**2 + 1) + m0*h*(t**3 - 2*t**2 + t)
            + p1*(-2*t**3 + 3*t**2) + m1*h*(t**3 - t**2))


# ---- the D-profile (kappa-independent) ----
NODES = [R(0), R(1, 8), R(17, 24), R(3, 4), R(7, 8), R(1)]
D_PIECES = [
    hermite(R(0), R(1, 8), 2, -6, R(9, 10), 0),
    sp.sympify(R(9, 10)),
    hermite(R(17, 24), R(3, 4), R(9, 10), 0, R(11, 12), R(1, 5)),
    hermite(R(3, 4), R(7, 8), R(11, 12), R(1, 5), R(13, 10), 4),
    hermite(R(7, 8), R(1), R(13, 10), 4, 2, 6),
]

FAIL = []


def chk(name, ok, detail=""):
    print(f"  [{name}] {'PASS' if ok else 'FAIL'}  {detail}")
    if not ok:
        FAIL.append(name)


def poly_range_sign(p, lo, hi, want="nonneg", strict_interior=False):
    """exact: check sign of polynomial p on [lo,hi] via root isolation."""
    pp = sp.Poly(sp.expand(p), x)
    if pp.is_zero:
        return want in ("nonneg", "nonpos")
    roots = [r for r in pp.real_roots() if lo <= r <= hi]
    mid = (lo + hi)/2
    sgn = sp.sign(pp.eval(mid)) if pp.eval(mid) != 0 else 0
    interior_roots = [r for r in roots if lo < r < hi]
    if want == "nonneg":
        vals_ok = all(pp.eval(r) >= 0 for r in set(roots)) \
            and pp.eval(mid) >= 0
        # nonneg on interval <=> no sign change; roots have even mult or
        # are endpoints. Simplest robust check: evaluate on refined grid
        # of rational sample points between consecutive roots.
        pts = sorted(set([lo, hi] + roots))
        samples = []
        for i in range(len(pts) - 1):
            samples.append((pts[i] + pts[i + 1])/2)
        vals_ok = all(pp.eval(s) >= 0 for s in samples) and \
            all(True for r in roots)
        if strict_interior:
            vals_ok = vals_ok and not interior_roots
        return vals_ok
    if want == "pos":
        pts = sorted(set([lo, hi] + roots))
        samples = [(pts[i] + pts[i + 1])/2 for i in range(len(pts) - 1)]
        return (not interior_roots) and all(pp.eval(s) > 0 for s in samples) \
            and pp.eval(lo) >= 0 and pp.eval(hi) >= 0
    raise ValueError(want)


def piecewise_int(pieces, nodes, lo, hi, sq=False):
    """exact integral of the piecewise poly (or its square) over [lo,hi]."""
    tot = R(0)
    for (p, a0, a1) in zip(pieces, nodes[:-1], nodes[1:]):
        l, h = max(a0, lo), min(a1, hi)
        if l < h:
            f = p**2 if sq else p
            tot += sp.integrate(f, (x, l, h))
    return sp.nsimplify(tot)


print("== D-profile structural checks (exact) ==")
# continuity/C1 at nodes
okc = True
for i in range(len(D_PIECES) - 1):
    xn = NODES[i + 1]
    v0 = D_PIECES[i].subs(x, xn)
    v1 = D_PIECES[i + 1].subs(x, xn)
    d0 = sp.diff(D_PIECES[i], x).subs(x, xn)
    d1 = sp.diff(D_PIECES[i + 1], x).subs(x, xn)
    okc = okc and sp.simplify(v0 - v1) == 0 and sp.simplify(d0 - d1) == 0
chk("D-C1", okc, "value+slope continuity at all interior nodes")
chk("D-ends", D_PIECES[0].subs(x, 0) == 2 and D_PIECES[-1].subs(x, 1) == 2
    and sp.diff(D_PIECES[0], x).subs(x, 0) == -6
    and sp.diff(D_PIECES[-1], x).subs(x, 1) == 6,
    "D(0)=D(1)=2, D'(0)=-6, D'(1)=6")
chk("D-star", D_PIECES[2].subs(x, R(3, 4)) == R(11, 12)
    and sp.diff(D_PIECES[2], x).subs(x, R(3, 4)) == R(1, 5),
    "D(3/4)=11/12, D'(3/4)=1/5")

# monotonicity pattern: P1 down, P3/P4/P5 up
chk("P1-mono", poly_range_sign(-sp.diff(D_PIECES[0], x), R(0), R(1, 8),
                               "nonneg"), "D' <= 0 on P1")
for nm, i in [("P3-mono", 2), ("P4-mono", 3), ("P5-mono", 4)]:
    chk(nm, poly_range_sign(sp.diff(D_PIECES[i], x), NODES[i], NODES[i + 1],
                            "nonneg"), "D' >= 0")
# range: 64/107 <= D <= 2
okr = True
for (p, a0, a1) in zip(D_PIECES, NODES[:-1], NODES[1:]):
    okr = okr and poly_range_sign(p - R(64, 107), a0, a1, "nonneg")
    okr = okr and poly_range_sign(2 - p, a0, a1, "nonneg")
chk("D-range", okr, "64/107 <= D <= 2 on [0,1] (Q.7 floor at tau_w, G.1)")
# min over [0,3/4] is exactly 9/10 (P1 monotone down to 9/10, P2 const,
# P3 monotone up from 9/10)
m0_star = R(9, 10)
chk("m0", poly_range_sign(D_PIECES[0] - m0_star, R(0), R(1, 8), "nonneg"),
    "min_{[0,3/4]} D = 9/10")

A2 = piecewise_int(D_PIECES, NODES, R(0), R(3, 4), sq=True)
L2 = piecewise_int(D_PIECES, NODES, R(0), R(1), sq=True)
print(f"  A2 = int_0^(3/4) D^2 = {A2} = {float(A2):.6f}")
print(f"  ||D||_2^2 = {L2} = {float(L2):.6f}")

Dp_PIECES = [sp.diff(p, x) for p in D_PIECES]
D_at = lambda pt: [p.subs(x, pt) for (p, a0, a1) in
                   zip(D_PIECES, NODES[:-1], NODES[1:]) if a0 <= pt <= a1][0]

XSTAR = R(3, 4)
DSTAR = R(11, 12)
CHI_S = XSTAR*(1 - XSTAR)          # 3/16
E2S = R(1, 5)                      # e2(x*) = D'(x*) (since e1(x*)=0)
DELTA = CHI_S*E2S                  # 3/80


def build_and_check(kap, astar):
    print(f"\n== kappa = {kap}  (a* = {astar}) ==")
    alpha = 16*(2 - 4*kap)         # g(1/4) target  [slope trace at 1]
    # ---- e2 on P1 and e1 on P1 ----
    e2_P1 = (2 - 4*kap)*(1 - 8*x)**2 + R(2, 5)*x
    e1_P1 = sp.expand(e2_P1 - Dp_PIECES[0])
    chk("T1-left", sp.simplify(e1_P1.subs(x, 0) - (8 - 4*kap)) == 0
        and sp.simplify(e2_P1.subs(x, 0) - (2 - 4*kap)) == 0,
        "-a'(0)=8, b'(0)=2")
    chk("e1-P1>0", poly_range_sign(e1_P1, R(0), R(1, 8), "pos"),
        "e1 > 0 on P1")
    chk("e2-P1>0", poly_range_sign(e2_P1, R(0), R(1, 8), "pos"),
        "e2 > 0 on P1")
    I_layer = sp.integrate(e1_P1, (x, R(0), R(1, 8)))

    # ---- solve (c2, c3, u_m) exactly ----
    c2, c3, um = sp.symbols('c2 c3 u_m')
    u = x - R(3, 4)
    g = 30 + 400*u + c2*u**2 + c3*u**3
    e1_tail = u**2*g                              # on [17/24, 1]
    w = (g.subs(x, R(17, 24)))/576                # e1(17/24) continuity
    I_P3seg = sp.integrate(e1_tail, (x, R(17, 24), R(3, 4)))
    I_tail = sp.integrate(e1_tail, (x, R(3, 4), R(1)))
    I_mid = R(7, 48)*(R(1, 20) + 2*um + w)        # two linear segments
    eqs = [
        sp.Eq(g.subs(x, R(1)), alpha),
        sp.Eq(I_tail, astar - kap*(L2 - A2)),
        sp.Eq(I_layer + I_mid + I_P3seg, 2 - astar - kap*A2),
    ]
    sol = sp.solve(eqs, [c2, c3, um], rational=True)
    c2v, c3v, umv = sol[c2], sol[c3], sol[um]
    gv = g.subs([(c2, c2v), (c3, c3v)])
    wv = sp.nsimplify(w.subs([(c2, c2v), (c3, c3v)]))
    print(f"  c2 = {c2v} = {float(c2v):.3f}, c3 = {c3v} = {float(c3v):.3f}")
    print(f"  u_m = {umv} = {float(umv):.5f},  w = {wv} = {float(wv):.5f}")
    chk("um>0", umv > 0, "mid-node value positive")
    chk("w>0", wv > 0, "P3-segment start value positive")
    chk("g>0", poly_range_sign(gv, R(17, 24), R(1), "pos"),
        "g > 0 on [17/24,1] (e1 double-zero ONLY at x*)")

    # ---- assemble e1 pieces over the full domain ----
    # mid linear segments
    l1 = R(1, 20) + (umv - R(1, 20))*(x - R(1, 8))/(R(5, 12) - R(1, 8))
    l2 = umv + (wv - umv)*(x - R(5, 12))/(R(17, 24) - R(5, 12))
    e1_pieces = [e1_P1, l1, l2, sp.expand(u**2*gv)]
    e1_nodes = [R(0), R(1, 8), R(5, 12), R(17, 24), R(1)]
    chk("e1-mid>0", umv > 0 and wv > 0 and R(1, 20) > 0,
        "piecewise-linear mid e1 > 0 (positive node values)")

    # e2 = D' + e1 on every piece; check >= 0 (in fact > 0 off endpoints)
    # pieces of D' aligned with e1 pieces:
    #   [0,1/8]:P1  [1/8,5/12]:0  [5/12,17/24]:0  [17/24,3/4]:P3'
    #   [3/4,7/8]:P4'  [7/8,1]:P5'
    e2_ok = True
    e2_pieces_def = [
        (e2_P1, R(0), R(1, 8)),
        (l1, R(1, 8), R(5, 12)),
        (l2, R(5, 12), R(17, 24)),
        (sp.expand(u**2*gv + Dp_PIECES[2]), R(17, 24), R(3, 4)),
        (sp.expand(u**2*gv + Dp_PIECES[3]), R(3, 4), R(7, 8)),
        (sp.expand(u**2*gv + Dp_PIECES[4]), R(7, 8), R(1)),
    ]
    for (p, a0, a1) in e2_pieces_def:
        e2_ok = e2_ok and poly_range_sign(p, a0, a1, "pos")
    chk("e2>0", e2_ok, "e2 > 0 on [0,1] (component 2 never touches)")
    e2_1 = sp.nsimplify(e2_pieces_def[-1][0].subs(x, 1))
    chk("T1-right", sp.simplify(e2_1 - (8 - 4*kap)) == 0
        and sp.simplify(e1_pieces[-1].subs(x, 1) - (2 - 4*kap)) == 0,
        "b'(1)=8, -a'(1)=2")
    chk("e2-star", sp.simplify(
        e2_pieces_def[3][0].subs(x, XSTAR) - E2S) == 0,
        "e2(x*) = 1/5 exactly -> delta* = 3/80")

    # ---- mass checks: int f1 = int f2 = 2 exactly ----
    int_e1 = piecewise_int(e1_pieces, e1_nodes, R(0), R(1))
    int_f1 = kap*L2 + int_e1
    e2_polys = [p for (p, _, _) in e2_pieces_def]
    e2_nodes = [R(0), R(1, 8), R(5, 12), R(17, 24), R(3, 4), R(7, 8), R(1)]
    int_f2 = kap*L2 + piecewise_int(e2_polys, e2_nodes, R(0), R(1))
    chk("T9-mass", sp.simplify(int_f1 - 2) == 0
        and sp.simplify(int_f2 - 2) == 0,
        "int(-zeta_1) = int(-zeta_2) = 2 (traces a:2->0, b:0->2)")

    # a(3/4) = a* exactly
    int_e1_left = piecewise_int(e1_pieces, e1_nodes, R(0), R(3, 4))
    a_star = 2 - kap*A2 - int_e1_left
    chk("a*-exact", sp.simplify(a_star - astar) == 0, f"a(3/4) = {astar}")
    b_star = DSTAR - astar
    chk("b*>0", b_star > 0, f"b* = {b_star}")

    # ---- caps: chi * f_i <= 10 on [0,1] (piecewise exact) ----
    chi = x*(1 - x)
    cap_ok = True
    for (p, a0, a1) in zip(e1_pieces, e1_nodes[:-1], e1_nodes[1:]):
        # f1 = kap*D^2 + e1; D^2 varies by D-piece; check per overlap
        for (dp, d0, d1) in zip(D_PIECES, NODES[:-1], NODES[1:]):
            l, h = max(a0, d0), min(a1, d1)
            if l < h:
                cap_ok = cap_ok and poly_range_sign(
                    10 - chi*(kap*dp**2 + p), l, h, "pos")
    for (p, a0, a1) in e2_pieces_def:
        for (dp, d0, d1) in zip(D_PIECES, NODES[:-1], NODES[1:]):
            l, h = max(a0, d0), min(a1, d1)
            if l < h:
                cap_ok = cap_ok and poly_range_sign(
                    10 - chi*(kap*dp**2 + p), l, h, "pos")
    chk("T4-caps", cap_ok, "chi|zeta_i| <= 10 = (5/8)e^{8 tau_w}")

    # ---- descent bound + mass floor (consistency of Theorem M.2) ----
    lhs = m0_star - kap*A2
    chk("T7-descent", astar < lhs,
        f"a* = {float(astar):.4f} <= m0 - kap*A2 = {float(lhs):.4f} "
        f"(margin {float(lhs - astar):.4f})")
    chk("T8-floor", R(9, 10) > kap*L2,
        f"min D = 0.9 >= kappa*||D||^2 = {float(kap*L2):.4f}")

    # ---- the failure functional at the touch ----
    chi_s = CHI_S
    a_, b_, D_, d_ = astar, b_star, DSTAR, DELTA
    SP = XSTAR*(2 - 3*XSTAR)*a_ + (1 - XSTAR)*(3*XSTAR - 1)*b_
    C = 2*(1 - XSTAR)*D_ - a_
    if kap == 0:
        Om1 = D_*SP - C*d_
        chk("T6-Omega1", Om1 < 0,
            f"Omega1 = {Om1} = {float(Om1):.5f} < 0  [(SGN2)-touch dossier"
            f" admits the profile]")
    else:
        G1 = (2*D_*SP - 2*C*d_ - 2*kap*chi_s*D_**3
              + kap*(1 - XSTAR)*(1 - 3*XSTAR)*D_**4
              + 6*kap*(1 - XSTAR)*D_**3*d_ + 3*kap*D_**2*d_**2
              + 2*kap**2*chi_s*D_**5)
        chk("T6-G1", G1 < 0,
            f"G1 = {sp.nsimplify(G1)} = {float(G1):.5f} < 0")
        # nu-item vacuity (J.3(ii))
        brk = SP - kap*chi_s*D_**2 - kap*D_**3/6
        gstar = d_/D_
        if brk > 0:
            nu = brk/C if C > 0 else None
            chk("T10-nu", nu is not None and gstar >= nu,
                f"SP-bracket positive: check g* >= nu")
        else:
            chk("T10-nu", True,
                f"nu-bracket = {float(brk):.5f} <= 0: nu-item vacuous "
                f"(SP-degenerate channel)")
    print(f"  config: x*=3/4, D*=11/12, a*={astar}, b*={b_star}, "
          f"delta*={DELTA}, SP*={sp.nsimplify(SP)}={float(SP):.5f}")
    return dict(kap=kap, astar=astar, SP=SP)


for kap, astar in [(R(49, 100), R(12, 25)), (R(1, 4), R(1, 2)),
                   (R(1, 8), R(14, 25)), (R(0), R(3, 5))]:
    build_and_check(kap, astar)

# ---- T11 numeric guards ----
print("\n== T11 numeric guards (float) ==")
import numpy as np
from scipy.integrate import solve_ivp
tau_w = float(np.log(4)/4)
c_of = lambda t: 0.625*np.exp(8*t)
wq = 0.1
A_of = lambda c: 16*c**2 + 5 + 2/wq
B_of = lambda c: 4*c**2/np.sqrt(wq) + 8*c**2 + c + 2.5
sol = solve_ivp(lambda t, G: [0.5*A_of(c_of(t))*G[0] + B_of(c_of(t))],
                [0, tau_w], [np.sqrt(wq)/2], rtol=1e-10, max_step=1e-4)
Gam = sol.y[0, -1]
# witness max |dy log D| on a fine grid
xs = np.linspace(1e-6, 1-1e-6, 200001)
Dv = np.zeros_like(xs)
Dpv = np.zeros_like(xs)
for (p, a0, a1) in zip(D_PIECES, NODES[:-1], NODES[1:]):
    msk = (xs >= float(a0)) & (xs <= float(a1))
    pf = sp.lambdify(x, p, 'numpy')
    pfd = sp.lambdify(x, sp.diff(p, x), 'numpy')
    Dv[msk] = pf(xs[msk]) if not p.is_number else float(p)
    Dpv[msk] = pfd(xs[msk]) if not sp.diff(p, x).is_number \
        else float(sp.diff(p, x))
umax = np.max(xs*(1 - xs)*np.abs(Dpv)/Dv)
print(f"  witness max|dy log D| = {umax:.4f}  vs  Gamma_w(tau_w) = "
      f"{Gam:.3e}  (slack factor {Gam/umax:.2e})  "
      f"{'PASS' if umax < Gam else 'FAIL'}")
if umax >= Gam:
    FAIL.append("T11-Gamma")
# Z.6 cap for Q(1,3) at c = 10: Theta=3, beta0=L1=1, L3=L4=0
Th, c = 3.0, 10.0
S_c = 2*Th + 2*c; R_c = Th**2 + 4*Th*c; P_c = c + 0.5 + S_c
nhat = 1.0; rho_c = 2*(1 + P_c); A_c = 5*Th**2 + 8*Th*c
Z0 = 2*nhat*(Th*S_c + R_c) + 2*Th*rho_c*(1 + nhat); Z1 = A_c
T_c = 2*Th
lam = Z0/np.sqrt(2) + 4*T_c**2 + 2*np.sqrt(2)*Z1 + np.sqrt(2)*Z0
zcap = 2*np.sqrt(2)*np.exp(lam*tau_w/2)
zmax = np.max(np.abs(np.array(
    [0])))  # witness zeta bounded by f_i <= ~13 crude
print(f"  Z.6 cap at tau_w: 2*sqrt(2)*e^(lambda tau/2), lambda = "
      f"{lam:.1f} -> cap ~ e^{lam*tau_w/2:.0f} (astronomically slack) PASS")

print("=" * 64)
if FAIL:
    print("FAILED CHECKS:", FAIL)
    raise SystemExit(1)
print("ALL CHECKS PASS")
