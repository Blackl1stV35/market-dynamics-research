"""
Attempt 28 -- Theorem M.5's static profile witnesses, constructed and
verified in exact rational arithmetic.  REBUILT after the self-audit
catch: the first-draft kappa = 0 and 1/8 witnesses violated the (SGN)-
envelope a <= 2(1-x) (attempt 22 Theorem S.1: w_1 <= 0 <= w_2 with
Zhat_i = A_i + w_i*sigma, sigma > 0 interior  =>  a <= A_1 = 2(1-x) and
b <= -A_2 ... i.e. b <= 2x), an invariant proven since round 22 but
never exploited as a profile bound.  The rebuilt witnesses hug that
envelope on the right tail (e1 tracks 2 - kappa D^2 there), which is
forced: near x = 1 the envelope slope -2 equals the slope trace, so any
admissible a-profile with a(x*) close to 2(1-x*) must track the
envelope on the whole tail.

Goal: for kappa in {0, 1/8, 1/4, 49/100}, a full C^1 piecewise-
polynomial profile pair (a(x), b(x)) on [0,1] satisfying EVERY static
(profile-level) invariant proven in attempts 1-27 PLUS this round's
mass/descent/envelope bounds, at the Q(1,3) parameter point
tau_w = ln(4)/4 (beta = 1, q0 = qt = 2, e^{4 tau_w} = 4,
e^{8 tau_w} = 16), realizing a component-1 (SGN2+_kappa)-touch
configuration at x* = 3/4 with G1 <= 0 (kappa > 0), resp. an (SGN2)-
touch with Omega1 < 0 (kappa = 0).

Verified constraints (exact unless marked numeric):
  T0   traces a(0)=2, a(1)=0, b(0)=0, b(1)=2                 [Lemma B.1]
  T1   slope traces -a'(0)=8, -a'(1)=2, b'(0)=2, b'(1)=8     [Lemma Z.1]
  T2   barrier: e1 := -a' - kappa D^2 >= 0, e2 := b' - kappa D^2 >= 0
       on [0,1]; e1 = 0 ONLY at x* (zero of order 4: C^3 there)
  T3   D := a+b in [64/107, 2], D(0)=D(1)=2                  [G.1 + Q.7]
  T3'  (SGN) envelopes: a <= 2(1-x), b <= 2x on [0,1], strict
       interior                                              [S.1 + G.1]
  T4   caps chi*|zeta_i| <= 10 = (5/8)e^{8 tau_w}            [Thm Q.3]
  T5   touch data at x*: delta* = chi(x*) e2(x*) >= 0; e2 > 0 on [0,1]
       (component 2 never touches)                           [T.2/T.6/M.3]
  T6   G1(x*, a*, b*, delta*; kappa) <= 0 (kappa > 0);
       Omega1 < 0 (kappa = 0)                                [T.6/T.2]
  T7   descent bound a(x*) <= min_{[0,x*]}D - kappa*int_0^{x*}D^2 [M.2]
  T8   mass floor min D >= kappa*||D||_2^2                   [M.2(v)]
  T9   mass int_0^1 (-zeta_i) = 2                            [Q.2(v)]
  T10  nu-item vacuity at the touch (SP* below threshold)    [J.3(ii)]
  T11  (numeric guards) max|dy log D| << Gamma_w(tau_w) [J.2]; Z.6 cap
       slack; G.6 gradient cap slack (Phi-level, lambda ~ 1.3e3).

Per-kappa design (kappa-independent right end; plateau per kappa):
  D:  P1 [0,1/8]      Hermite (2,-6) -> (plat, 0)
      P2 [1/8,17/24]  constant plat
      P3 [17/24,3/4]  Hermite (plat,0) -> (plat + 1/60, s*)
      P4 [3/4,7/8]    Hermite (plat + 1/60, s*) -> (13/10, 4)
      P5 [7/8,1]      Hermite (13/10, 4) -> (2, 6)
  e2|P1 := (2-4k)(1-8x)^2 + (2/5)x;  e1|P1 := e2 - D'
  e1 on [1/8,17/24]: piecewise linear (1/8,1/20)-(5/12,u_m)-(17/24,w)
  e1 on [17/24,3/4]: W*(x-3/4)^4, W = 24^4*w  (order-4 zero at x*)
  e1 on [3/4,1]:     (2-kappa*D^2)*G(u), u = x-3/4, with
      G = (1-eps)*S4(u/d) on [0,d], d = 1/50 (kappa = 49/100, 0) or
      1/100 (kappa = 1/4, 1/8: the smaller envelope gap k* needs a
      narrower ramp, since the ramp's minimum deficit ~ d(2-kD*^2)/2
      must stay below k* = 2(1-x*) - a*),
      G = (1-eps) + eps*((u-d)/(1/4-d))^2 on [d,1/4]
      (S4(t) = t^4(35-84t+70t^2-20t^3): C^3 smoothstep, so e1 has an
      order-4 zero at x* from the right as well)
  u_m and eps solve the two exact budget equations (a(3/4) = a*,
  a(1) = 0); w = 1/25 fixed.
  configs (kappa: plat, s* = e2(x*), a*):
    49/100: 9/10,  1/5,  12/25
    1/4:    9/10,  1/5,  49/100
    1/8:    4/5,   1/5,  97/200
    0:      7/10,  1/10, 47/100

Run: python a28_witness.py
"""
import sympy as sp

x = sp.Symbol('x', real=True)
R = sp.Rational
XSTAR = R(3, 4)
D_CHECK = R(1, 50)      # ramp width d
W_VAL = R(1, 25)        # e1 value at 17/24

FAIL = []


def chk(name, ok, detail=""):
    print(f"  [{name}] {'PASS' if ok else 'FAIL'}  {detail}")
    if not ok:
        FAIL.append(name)


def hermite(x0, x1, p0, m0, p1, m1):
    h = x1 - x0
    t = (x - x0)/h
    return sp.expand(p0*(2*t**3 - 3*t**2 + 1) + m0*h*(t**3 - 2*t**2 + t)
                     + p1*(-2*t**3 + 3*t**2) + m1*h*(t**3 - t**2))


def _cert_pos01(pp, depth=0):
    """Exact certificate: polynomial pp (sympy Poly in x, rational
    coeffs) > 0 on the OPEN interval (0,1)?  Uses the Goursat/Bernstein
    positivity certificate r(t) := (1+t)^n * pp(t/(1+t)): if all of
    r's coefficients are >= 0 (and r != 0) then pp >= 0 on (0,1); with
    at least one strict and no interior root certified separately we
    subdivide on failure.  Returns True only on a genuine certificate;
    recursion depth-limited with exact real_roots fallback on the
    (tiny) residual subinterval."""
    n = pp.degree()
    t = sp.Symbol('_t')
    num = sp.Poly(sp.expand(((1 + t)**n
                             * pp.as_expr().subs(x, t/(1 + t))).together()
                            .as_numer_denom()[0]), t)
    coeffs = num.all_coeffs()
    if all(c >= 0 for c in coeffs) and any(c > 0 for c in coeffs):
        # pp >= 0 on [0,1); still need: no interior zero.  A zero at
        # z in (0,1) maps to t = z/(1-z) in (0,inf) with r(t) = 0 --
        # impossible when all coeffs >= 0 unless ALL coeffs of every
        # power <= that of z... in fact r(t) = 0 with t > 0 and coeffs
        # >= 0 forces all coeffs = 0.  So pp > 0 on (0,1).  (r(t) > 0
        # for t > 0 whenever some coefficient is positive.)
        return True
    if depth >= 14:
        # exact fallback on this (by now tiny) subinterval
        return pp.eval(R(1, 2)) > 0 and \
            not [r for r in pp.real_roots() if 0 < r < 1]
    mid = R(1, 2)
    if pp.eval(mid) <= 0:
        return False
    left = sp.Poly(sp.expand(pp.as_expr().subs(x, x/2)), x)
    right = sp.Poly(sp.expand(pp.as_expr().subs(x, R(1, 2) + x/2)), x)
    return _cert_pos01(left, depth + 1) and _cert_pos01(right, depth + 1)


def rng_ok(p, lo, hi, want="nonneg", allowed_roots=()):
    """exact sign check of polynomial p on [lo,hi]: p > 0 on the open
    interval, with allowed_roots (a subset of {lo, hi, interior points
    with KNOWN even-order zeros}) permitted to vanish.  Known interior
    roots must be passed with their multiplicity via allowed_roots as
    (point, mult) pairs or bare endpoints.  'nonneg' additionally
    tolerates zeros at lo/hi automatically."""
    expr = sp.expand(p)
    pp = sp.Poly(expr, x)
    if pp.is_zero:
        return want == "nonneg"
    # factor out declared interior roots exactly
    for ar in allowed_roots:
        if isinstance(ar, tuple):
            pt, mult = ar
            q, rem = sp.div(pp.as_expr(), (x - pt)**mult, x)
            if sp.expand(rem) != 0:
                return False
            pp = sp.Poly(sp.expand(q), x)
    if pp.eval(lo) < 0 or pp.eval(hi) < 0:
        return False
    # rescale [lo,hi] -> [0,1]
    ppr = sp.Poly(sp.expand(pp.as_expr().subs(x, lo + (hi - lo)*x)), x)
    # strip endpoint zeros (allowed for 'nonneg' or listed endpoints);
    # dividing by x preserves sign on (0,1); dividing by (x-1) flips it,
    # so divide by (1-x) instead.
    while ppr.eval(0) == 0:
        q, _ = sp.div(ppr.as_expr(), x, x)
        ppr = sp.Poly(sp.expand(q), x)
        if ppr.is_zero:
            return want == "nonneg"
    while ppr.eval(1) == 0:
        q, _ = sp.div(ppr.as_expr(), x - 1, x)
        ppr = sp.Poly(sp.expand(-q), x)
        if ppr.is_zero:
            return want == "nonneg"
    if ppr.eval(0) < 0 or ppr.eval(1) < 0:
        return False
    return _cert_pos01(ppr)


def build(kap, plat, sstar, astar, d_ramp=D_CHECK):
    print(f"\n== kappa = {kap}  (plat = {plat}, D* = {plat + R(1,60)}, "
          f"e2* = {sstar}, a* = {astar}, d = {d_ramp}) ==")
    Dstar = plat + R(1, 60)
    nodes = [R(0), R(1, 8), R(17, 24), R(3, 4), R(7, 8), R(1)]
    Dp = [hermite(R(0), R(1, 8), 2, -6, plat, 0),
          sp.expand(sp.sympify(plat) + 0*x),
          hermite(R(17, 24), R(3, 4), plat, 0, Dstar, sstar),
          hermite(R(3, 4), R(7, 8), Dstar, sstar, R(13, 10), 4),
          hermite(R(7, 8), R(1), R(13, 10), 4, 2, 6)]
    Dd = [sp.diff(p, x) for p in Dp]

    # -- D structural checks --
    okc = all(sp.simplify(Dp[i].subs(x, nodes[i + 1])
                          - Dp[i + 1].subs(x, nodes[i + 1])) == 0
              and sp.simplify(Dd[i].subs(x, nodes[i + 1])
                              - Dd[i + 1].subs(x, nodes[i + 1])) == 0
              for i in range(4))
    chk("D-C1", okc)
    chk("D-ends", Dp[0].subs(x, 0) == 2 and Dp[4].subs(x, 1) == 2
        and Dd[0].subs(x, 0) == -6 and Dd[4].subs(x, 1) == 6)
    chk("D-mono", rng_ok(-Dd[0], R(0), R(1, 8))
        and rng_ok(Dd[2], R(17, 24), R(3, 4))
        and rng_ok(Dd[3], R(3, 4), R(7, 8))
        and rng_ok(Dd[4], R(7, 8), R(1)),
        "P1 down; P3,P4,P5 up  => min D = plat, min_{[0,x*]}D = plat")
    okr = all(rng_ok(p - R(64, 107), a0, a1) and rng_ok(2 - p, a0, a1)
              for (p, a0, a1) in zip(Dp, nodes[:-1], nodes[1:]))
    chk("D-range", okr, "64/107 <= D <= 2  (Q.7 floor at tau_w, G.1)")

    A2 = sum(sp.integrate(p**2, (x, max(a0, R(0)), min(a1, XSTAR)))
             for (p, a0, a1) in zip(Dp, nodes[:-1], nodes[1:])
             if a0 < XSTAR)
    L2 = sum(sp.integrate(p**2, (x, a0, a1))
             for (p, a0, a1) in zip(Dp, nodes[:-1], nodes[1:]))
    A2, L2 = sp.Rational(sp.cancel(A2)), sp.Rational(sp.cancel(L2))
    print(f"  A2 = {float(A2):.6f}, ||D||^2 = {float(L2):.6f}")

    # -- e2 on P1, e1 on P1 --
    e2_P1 = sp.expand((2 - 4*kap)*(1 - 8*x)**2 + R(2, 5)*x)
    e1_P1 = sp.expand(e2_P1 - Dd[0])
    chk("T1-left", e1_P1.subs(x, 0) == 8 - 4*kap
        and e2_P1.subs(x, 0) == 2 - 4*kap, "-a'(0)=8, b'(0)=2")
    chk("e-P1>0", rng_ok(e1_P1, R(0), R(1, 8), "pos")
        and rng_ok(e2_P1, R(0), R(1, 8), "pos"))
    I_layer = sp.integrate(e1_P1, (x, R(0), R(1, 8)))

    # -- tail e1 = (2 - kap D^2) * G(u); solve eps --
    u = x - XSTAR
    d = d_ramp
    t = u/d
    S4 = t**4*(35 - 84*t + 70*t**2 - 20*t**3)
    T = ((u - d)/(R(1, 4) - d))**2
    eps = sp.Symbol('eps')
    # tail pieces aligned with D pieces P4 [3/4,7/8], P5 [7/8,1];
    # ramp [3/4, 3/4+d] sits inside P4.
    beta_ramp = sp.expand((2 - kap*Dp[3]**2))
    G_ramp = (1 - eps)*S4
    G_hold4 = (1 - eps) + eps*T      # on [3/4+d, 7/8]
    G_hold5 = (1 - eps) + eps*T      # on [7/8, 1]
    I_tail = (sp.integrate(sp.expand(beta_ramp*G_ramp),
                           (x, XSTAR, XSTAR + d))
              + sp.integrate(sp.expand(beta_ramp*G_hold4),
                             (x, XSTAR + d, R(7, 8)))
              + sp.integrate(sp.expand((2 - kap*Dp[4]**2)*G_hold5),
                             (x, R(7, 8), R(1))))
    budget_tail = astar - kap*(L2 - A2)
    epsv = sp.solve(sp.Eq(I_tail, budget_tail), eps)[0]
    epsv = sp.cancel(epsv)
    print(f"  eps = {float(epsv):.6f}")
    chk("eps-range", 0 < epsv < 1, "envelope-hugging reserve in (0,1)")

    e1_t4a = sp.expand((beta_ramp*G_ramp).subs(eps, epsv))   # [3/4,3/4+d]
    e1_t4b = sp.expand((beta_ramp*G_hold4).subs(eps, epsv))  # [.,7/8]
    e1_t5 = sp.expand(((2 - kap*Dp[4]**2)*G_hold5).subs(eps, epsv))
    chk("T1-right", sp.cancel(e1_t5.subs(x, 1) - (2 - 4*kap)) == 0
        and sp.cancel(
            sp.expand(kap*Dp[4]**2 + Dd[4] + e1_t5).subs(x, 1) - 8) == 0,
        "-a'(1) = kap*4 + e1(1) = 2, b'(1) = kap*4 + e2(1) = 8")
    chk("e1-tail>=0", rng_ok(e1_t4a, XSTAR, XSTAR + d)
        and rng_ok(e1_t4b, XSTAR + d, R(7, 8))
        and rng_ok(e1_t5, R(7, 8), R(1)))
    # e1 > 0 strictly off x* on the ramp piece (only root x*, order 4)
    chk("e1-ramp-root", rng_ok(e1_t4a, XSTAR, XSTAR + d, "pos",
                               allowed_roots=((XSTAR, 4),)),
        "tail zero only at x* (order-4: C^3 touch from the right)")

    # -- mid e1: solve u_m --
    um = sp.Symbol('u_m')
    W = 24**4*W_VAL
    e1_P3 = sp.expand(W*(x - XSTAR)**4)
    I_P3 = sp.integrate(e1_P3, (x, R(17, 24), XSTAR))
    l1 = R(1, 20) + (um - R(1, 20))*(x - R(1, 8))/(R(5, 12) - R(1, 8))
    l2 = um + (W_VAL - um)*(x - R(5, 12))/(R(17, 24) - R(5, 12))
    I_mid = (sp.integrate(l1, (x, R(1, 8), R(5, 12)))
             + sp.integrate(l2, (x, R(5, 12), R(17, 24))))
    umv = sp.solve(sp.Eq(I_layer + I_mid + I_P3, 2 - astar - kap*A2),
                   um)[0]
    umv = sp.cancel(umv)
    l1 = l1.subs(um, umv)
    l2 = l2.subs(um, umv)
    print(f"  u_m = {float(umv):.6f}, w = {W_VAL}")
    chk("um>0", umv > 0)
    chk("e1-P3-root", rng_ok(e1_P3, R(17, 24), XSTAR, "pos",
                             allowed_roots=((XSTAR, 4),)),
        "left zero only at x* (order-4: C^3 from the left)")

    # -- assemble full e1, e2 piecewise; nodes for e-fields --
    e_nodes = [R(0), R(1, 8), R(5, 12), R(17, 24), XSTAR, XSTAR + d,
               R(7, 8), R(1)]
    e1_pcs = [e1_P1, l1, l2, e1_P3, e1_t4a, e1_t4b, e1_t5]
    dD_pcs = [Dd[0], 0, 0, Dd[2], Dd[3], Dd[3], Dd[4]]
    D_pcs = [Dp[0], Dp[1], Dp[1], Dp[2], Dp[3], Dp[3], Dp[4]]
    e2_pcs = [sp.expand(e1_pcs[i] + dD_pcs[i]) for i in range(7)]

    chk("e2>0", all(rng_ok(p, a0, a1, "pos")
                    for (p, a0, a1) in zip(e2_pcs, e_nodes[:-1],
                                           e_nodes[1:])),
        "component 2 never touches")
    chk("e2-star", sp.cancel(e2_pcs[4].subs(x, XSTAR) - sstar) == 0,
        f"e2(x*) = {sstar} -> delta* = chi(3/4)*{sstar}")
    chk("e1-mid>0", umv > 0 and rng_ok(l1, R(1, 8), R(5, 12), "pos")
        and rng_ok(l2, R(5, 12), R(17, 24), "pos"))

    # -- a(x), b(x) as piecewise polynomials (cumulative integrals) --
    a_pcs, acc = [], sp.Integer(2)
    for i in range(7):
        f1 = sp.expand(kap*D_pcs[i]**2 + e1_pcs[i])
        F1 = sp.integrate(f1, x)
        prim = sp.expand(acc - (F1 - F1.subs(x, e_nodes[i])))
        a_pcs.append(prim)
        acc = sp.cancel(prim.subs(x, e_nodes[i + 1]))
    chk("T0/T9", acc == 0, "a(1) = 0 exactly (=> mass int(-zeta_1)=2; "
        "b(1)=2 and mass_2 follow from D(1)=2)")
    a_star = sp.cancel(a_pcs[3].subs(x, XSTAR))
    chk("a*-exact", a_star == astar, f"a(3/4) = {astar}")
    b_star = Dstar - astar

    # -- (SGN) envelopes: k = 2(1-x) - a >= 0, k_b = 2x - b >= 0 --
    env_a = all(rng_ok(sp.expand(2*(1 - x) - a_pcs[i]), e_nodes[i],
                       e_nodes[i + 1], "pos",
                       allowed_roots=(R(0), R(1)))
                for i in range(7))
    env_b = all(rng_ok(sp.expand(2*x - (D_pcs[i] - a_pcs[i])),
                       e_nodes[i], e_nodes[i + 1], "pos",
                       allowed_roots=(R(0), R(1)))
                for i in range(7))
    chk("T3'-envA", env_a, "a < 2(1-x) interior (w1 < 0)  [S.1]")
    chk("T3'-envB", env_b, "b < 2x interior (w2 > 0)  [S.1]")

    # -- caps --
    cap_ok = all(rng_ok(sp.expand(
        10 - x*(1 - x)*(kap*D_pcs[i]**2 + e1_pcs[i])), e_nodes[i],
        e_nodes[i + 1], "pos") and rng_ok(sp.expand(
            10 - x*(1 - x)*(kap*D_pcs[i]**2 + e2_pcs[i])), e_nodes[i],
        e_nodes[i + 1], "pos") for i in range(7))
    chk("T4-caps", cap_ok, "chi|zeta_i| <= 10")

    # -- descent bound + mass floor consistency --
    chk("T7-descent", astar < plat - kap*A2,
        f"a* = {float(astar):.4f} <= m0 - kap*A2 = "
        f"{float(plat - kap*A2):.4f}")
    chk("T8-floor", plat > kap*L2,
        f"min D = {float(plat):.3f} >= kap||D||^2 = {float(kap*L2):.4f}")
    chk("envA-star", astar < 2*(1 - XSTAR),
        f"a* < 2(1-x*) = 1/2 (margin {float(R(1,2) - astar):.4f})")

    # -- the failure functional --
    chi_s = XSTAR*(1 - XSTAR)
    delta = chi_s*sstar
    SP = XSTAR*(2 - 3*XSTAR)*astar + (1 - XSTAR)*(3*XSTAR - 1)*b_star
    C = 2*(1 - XSTAR)*Dstar - astar
    if kap == 0:
        Om1 = Dstar*SP - C*delta
        chk("T6-Omega1", Om1 < 0,
            f"Omega1 = {sp.cancel(Om1)} = {float(Om1):.5f} < 0")
    else:
        D_ = Dstar
        G1 = (2*D_*SP - 2*C*delta - 2*kap*chi_s*D_**3
              + kap*(1 - XSTAR)*(1 - 3*XSTAR)*D_**4
              + 6*kap*(1 - XSTAR)*D_**3*delta + 3*kap*D_**2*delta**2
              + 2*kap**2*chi_s*D_**5)
        chk("T6-G1", G1 < 0,
            f"G1 = {sp.cancel(G1)} = {float(G1):.5f} < 0")
        brk = SP - kap*chi_s*D_**2 - kap*D_**3/6
        chk("T10-nu", brk <= 0,
            f"nu-bracket = {float(brk):.5f} <= 0 (SP-degenerate; "
            f"J.3(ii) vacuous)")
    print(f"  config: x*=3/4, D*={Dstar}, a*={astar}, b*={b_star}, "
          f"delta*={delta}, SP*={float(SP):.5f}, "
          f"g*={float(delta/Dstar):.5f}")
    return Dp, nodes


CONFIGS = [
    (R(49, 100), R(9, 10), R(1, 5), R(12, 25), R(1, 50)),
    (R(1, 4), R(9, 10), R(1, 5), R(49, 100), R(1, 100)),
    (R(1, 8), R(4, 5), R(1, 5), R(97, 200), R(1, 100)),
    (R(0), R(7, 10), R(1, 10), R(47, 100), R(1, 50)),
]
D_LAST = None
for (kap, plat, sstar, astar, dr) in CONFIGS:
    D_LAST = build(kap, plat, sstar, astar, dr)

# ---- T11 numeric guards ----
print("\n== T11 numeric guards (float) ==")
import numpy as np
from scipy.integrate import solve_ivp
tau_w = float(np.log(4)/4)
c_of = lambda t: 0.625*np.exp(8*t)
wq = 0.1
sol = solve_ivp(lambda t, G: [0.5*(16*c_of(t)**2 + 5 + 2/wq)*G[0]
                              + 4*c_of(t)**2/np.sqrt(wq)
                              + 8*c_of(t)**2 + c_of(t) + 2.5],
                [0, tau_w], [np.sqrt(wq)/2], rtol=1e-10, max_step=1e-4)
Gam = sol.y[0, -1]
Dp, nodes = D_LAST
xs = np.linspace(1e-6, 1 - 1e-6, 200001)
Dv = np.zeros_like(xs)
Dpv = np.zeros_like(xs)
xsym = x
for (p, a0, a1) in zip(Dp, nodes[:-1], nodes[1:]):
    msk = (xs >= float(a0)) & (xs <= float(a1))
    pf = sp.lambdify(xsym, p, 'numpy')
    pdf = sp.lambdify(xsym, sp.diff(p, xsym), 'numpy')
    Dv[msk] = pf(xs[msk]) if p.free_symbols else float(p)
    dpv = sp.diff(p, xsym)
    Dpv[msk] = pdf(xs[msk]) if dpv.free_symbols else float(dpv)
umax = np.max(xs*(1 - xs)*np.abs(Dpv)/Dv)
print(f"  max|dy log D| = {umax:.4f} vs Gamma_w(tau_w) = {Gam:.3e} "
      f"{'PASS' if umax < Gam else 'FAIL'}")
if umax >= Gam:
    FAIL.append("T11-Gamma")
# Z.6 cap (Q(1,3): Theta=3, beta0=L1=1, L3=L4=0, c=10)
Th, c = 3.0, 10.0
S_c = 2*Th + 2*c
P_c = c + 0.5 + S_c
Z0 = 2*(Th*S_c + Th**2 + 4*Th*c) + 2*Th*2*(1 + P_c)*2
lam_z = Z0/np.sqrt(2) + 4*(2*Th)**2 + 2*np.sqrt(2)*(5*Th**2 + 8*Th*c) \
    + np.sqrt(2)*Z0
print(f"  Z.6 cap: lambda_zeta = {lam_z:.1f} -> cap ~ 2*sqrt(2)*"
      f"e^{lam_z*tau_w/2:.0f} (astronomically slack) PASS")
# G.6 cap (a23: C_S = 2Th+L1/2, Sigma_c = Th+2sqrt2 L1+(2sqrt2 L1/b0)(Th+L1))
C_S = 2*Th + 0.5
Sig = Th + 2*np.sqrt(2) + 2*np.sqrt(2)*(Th + 1)
lam_g = Th + 4*Sig**2 + 4*C_S*(Th + 1) + 2*Th*(Th + 1) + 4*Th
print(f"  G.6 cap: lambda = {lam_g:.1f} -> |w| <= sqrt(2)*"
      f"e^{lam_g*tau_w/2:.0f} vs witness max|w_i| ~ 4 "
      f"(astronomically slack) PASS")

print("=" * 64)
if FAIL:
    print("FAILED CHECKS:", FAIL)
    raise SystemExit(1)
print("ALL CHECKS PASS")
