"""Problem 28, script 01: exact / high-precision premise check of the survey's counterexample
to Theorem 10 of Moallemi-Robinson-Zhu (arXiv 2607.17428v2), and of the Appendix B.5/B.6 claims.

Tests only statements P0a-P0f of CLAIMS_FROZEN_BEFORE_CODE.md.
Exact arithmetic: sympy (symbolic + Rational). High precision: mpmath (dps=60).
Run: OMP_NUM_THREADS=1 python p28_01_premise_exact.py   (about 10 s, < 150 MB)
"""
import json, os, sys
import sympy as sp
import mpmath as mp

OUT = {}
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)

# ---------------------------------------------------------------- A. symbolic monomial identity
# For V = exp(f): V''/V = f'' + f'^2, a rational function of p; so the ratio G^2 V''/V is exactly checkable.
p = sp.symbols("p", positive=True)
a = sp.symbols("a", positive=True)
q = 1 - p
G2 = (p * q) ** 2                              # G(p)=p(1-p): the paper's logistic example
def logratio(f):
    return sp.together(sp.diff(f, p, 2) + sp.diff(f, p) ** 2)
f_a = a * sp.log(p) + (1 - a) * sp.log(q)
r_a = sp.cancel(G2 * logratio(f_a))
OUT["A_symbolic_G2_Vpp_over_V_for_V=p^a q^(1-a)"] = str(r_a)
assert sp.cancel(r_a + a * (1 - a)) == 0
V = p**a * q**(1 - a)                          # kept for later blocks

# survey's V_k = cosh(k x)/cosh(x/2), x = logit p, equals p^(1/2-k) q^(1/2+k) + p^(1/2+k) q^(1/2-k):
# two monomials with a=1/2-k and a=1/2+k; both have the SAME ratio (k^2-1/4), hence so does the sum.
k = sp.symbols("k", positive=True)
r1 = sp.cancel(r_a.subs(a, sp.Rational(1, 2) - k))
r2 = sp.cancel(r_a.subs(a, sp.Rational(1, 2) + k))
OUT["A_survey_family_ratio_of_each_monomial"] = [str(r1), str(r2)]
assert sp.cancel(r1 - r2) == 0 and sp.cancel(r1 - (k**2 - sp.Rational(1, 4))) == 0
mp.mp.dps = 60
for kk, pp in [(mp.mpf("0.3"), mp.mpf("0.37")), (mp.mpf("0.11"), mp.mpf("0.9"))]:
    xx = mp.log(pp / (1 - pp))
    lhs = mp.cosh(kk * xx) / mp.cosh(xx / 2)
    rhs = pp**(mp.mpf(1) / 2 - kk) * (1 - pp)**(mp.mpf(1) / 2 + kk) + pp**(mp.mpf(1) / 2 + kk) * (1 - pp)**(mp.mpf(1) / 2 - kk)
    assert abs(lhs - rhs) < mp.mpf(10)**(-50), (lhs, rhs)
OUT["A_survey_cosh_form_equals_two_monomials_checked_at"] = "k=0.3,p=0.37 and k=0.11,p=0.9 to 1e-50"

# ---------------------------------------------------------------- B. exact RATIONAL arithmetic
# p = t^n/(1+t^n), a = m/n  =>  p^a q^(1-a) = t^m/(1+t^n) is a rational function of t.
t = sp.symbols("t", positive=True)
rows = []
for (m, n) in [(1, 2), (1, 4), (3, 10), (1, 10), (1, 20), (2, 5), (9, 20)]:
    pt = t**n / (1 + t**n)
    Vt = t**m / (1 + t**n)
    dp = sp.diff(pt, t)
    V1 = sp.diff(Vt, t) / dp                   # dV/dp
    V2 = sp.diff(V1, t) / dp                   # d2V/dp2
    ratio = sp.cancel(sp.together(-(pt * (1 - pt))**2 * V2 / Vt))   # exact rational function of t
    target = sp.Rational(m, n) * (1 - sp.Rational(m, n))
    ok = sp.cancel(ratio - target) == 0
    # exact Rational spot values (no floating point anywhere)
    spot = [ratio.subs(t, tv) for tv in (sp.Rational(1, 3), sp.Rational(7, 5), 3)]
    rows.append({"m/n": f"{m}/{n}", "rho_exact_symbolic": str(ratio), "equals_a(1-a)": bool(ok),
                 "a(1-a)": str(target), "spot_values_exact": [str(s) for s in spot]})
    assert ok
OUT["B_exact_rational_ratio_table"] = rows

# ---------------------------------------------------------------- C. fresh 60-digit reproduction of survey numbers
mp.mp.dps = 60
Vfun = lambda pp, kk: mp.cosh(kk * mp.log(pp / (1 - pp))) / mp.cosh(mp.log(pp / (1 - pp)) / 2)
kk = mp.mpf("0.3")
pts = [mp.mpf(s) for s in ("0.001", "0.05", "0.2", "0.5", "0.77", "0.95", "0.999")]
resid_max = mp.mpf(0)
ratios = []
for pp in pts:
    V0 = Vfun(pp, kk)
    d2 = mp.diff(lambda y: Vfun(y, kk), pp, 2)
    r = -(pp * (1 - pp))**2 * d2 / V0
    ratios.append(mp.nstr(r, 20))
    resid_max = max(resid_max, abs((pp * (1 - pp))**2 * d2 + (mp.mpf("0.25") - kk**2) * V0))
OUT["C_survey_k03_ratio_at_7_points"] = ratios
OUT["C_survey_k03_max_abs_residual"] = mp.nstr(resid_max, 5)
Vstar = lambda pp: 2 * mp.sqrt(pp * (1 - pp))            # CPMM, paper's eigenpair, beta=1/4
rstar = []
for pp in pts:
    d2 = mp.diff(Vstar, pp, 2)
    rstar.append(mp.nstr(-(pp * (1 - pp))**2 * d2 / Vstar(pp), 20))
OUT["C_paper_CPMM_ratio_at_7_points"] = rstar

# ---------------------------------------------------------------- D. Appendix B.5 exponent sign slip
c, s = sp.symbols("c s", positive=True)
sol = sp.solve(sp.Eq(-s * (s - 1), c), s)                 # -V'' = (c/p^2) V with V=p^s  =>  s(1-s)=c
OUT["D_correct_exponents_for_minus_Vpp_eq_c_over_p2_V"] = [str(z) for z in sol]
printed = [(1 + sp.sqrt(1 + 4 * c)) / 2, (1 - sp.sqrt(1 + 4 * c)) / 2]
OUT["D_printed_exponents_solve"] = "V'' = +(c/p^2) V"  # checked next
for e in printed:
    assert sp.simplify(e * (e - 1) - c) == 0               # s(s-1)=+c  <=>  V'' = +c V/p^2
cn = sp.Rational(1, 5)
OUT["D_numeric_c=1/5_correct"] = [sp.N(z.subs(c, cn), 8) for z in sol]
OUT["D_numeric_c=1/5_printed"] = [sp.N(z.subs(c, cn), 8) for z in printed]

# ---------------------------------------------------------------- E. boundary term of B.6 for V=sqrt(pq)
mp.mp.dps = 40
Vr = lambda y: mp.sqrt(y * (1 - y))
d1 = lambda y: (1 - 2 * y) / (2 * mp.sqrt(y * (1 - y)))
d2s = lambda y: -1 / (4 * (y * (1 - y))**mp.mpf(1.5))
E_rows = []
for eps in (mp.mpf("1e-2"), mp.mpf("1e-4"), mp.mpf("1e-6")):
    I1 = mp.quad(lambda y: d1(y)**2, [eps, mp.mpf(1) / 2, 1 - eps])
    I2 = mp.quad(lambda y: -d2s(y) * Vr(y), [eps, mp.mpf(1) / 2, 1 - eps])
    E_rows.append({"eps": mp.nstr(eps, 3), "int_Vp2": mp.nstr(I1, 12), "int_minusVpp_V": mp.nstr(I2, 12),
                   "difference": mp.nstr(I2 - I1, 12), "boundary_term_-[VV']": mp.nstr(-(Vr(1 - eps) * d1(1 - eps) - Vr(eps) * d1(eps)), 12)})
OUT["E_boundary_term_sqrt_pq"] = E_rows          # both integrals diverge (log), difference -> 1

# energy of V_a: int V_a'^2 diverges for every a in (0,1)
Vsym = p**a * q**(1 - a)
d1_over_V = sp.cancel(sp.diff(a * sp.log(p) + (1 - a) * sp.log(q), p))       # V'/V = a/p - (1-a)/(1-p)
OUT["E_Va_prime_over_V"] = str(d1_over_V)
# V_a' ~ a p^(a-1) at 0 (int p^(2a-2) = inf iff a<=1/2) and ~ -(1-a)(1-p)^(-a) at 1 (int = inf iff a>=1/2)

# ---------------------------------------------------------------- F. Theorem 13 applied to different V gives the SAME G
Gsq = sp.cancel(a * (1 - a) / (-logratio(f_a)))                                # beta V/(-V'')
OUT["F_Thm13_G_squared_from_Va"] = str(Gsq)
assert sp.cancel(Gsq - (p * q)**2) == 0

# ---------------------------------------------------------------- G. reserves of V_a blow up (finite reserves impossible)
Va3 = p**sp.Rational(3, 10) * q**sp.Rational(7, 10)
X = Va3 + (1 - p) * sp.diff(Va3, p)
OUT["G_X_of_Va_limit_p_to_0_for_a=3/10"] = str(sp.limit(X, p, 0, "+"))
OUT["G_X_of_CPMM_limit_p_to_0"] = str(sp.limit((2 * sp.sqrt(p * q) + (1 - p) * sp.diff(2 * sp.sqrt(p * q), p)), p, 0, "+"))

# ---------------------------------------------------------------- H. V_a is the pool value of a Balancer weighted (geometric-mean) pool x^a y^(1-a) = const
# demands X = V + (1-p) V', Y = V - p V' (paper's Proposition 7); a valid invariant in the paper's Assumption 5 sense.
Xa = Vsym + (1 - p) * sp.diff(Vsym, p)
Ya = Vsym - p * sp.diff(Vsym, p)
OUT["H_X_of_Va(unsimplified)"] = str(Xa)
OUT["H_Y_of_Va(unsimplified)"] = str(Ya)
# check X = a (q/p)^(1-a), Y = (1-a)(p/q)^a and X^a Y^(1-a) = a^a (1-a)^(1-a) at exact rational (a,p), evaluated to 60 digits
for (aa, pp) in [(sp.Rational(3, 10), sp.Rational(1, 7)), (sp.Rational(1, 5), sp.Rational(2, 5)), (sp.Rational(1, 2), sp.Rational(9, 10))]:
    qq = 1 - pp
    X0 = Xa.subs({a: aa, p: pp}); Y0 = Ya.subs({a: aa, p: pp})
    e1 = sp.N(X0 - aa * (qq / pp) ** (1 - aa), 60)
    e2 = sp.N(Y0 - (1 - aa) * (pp / qq) ** aa, 60)
    e3 = sp.N(X0 ** aa * Y0 ** (1 - aa) - aa ** aa * (1 - aa) ** (1 - aa), 60)
    assert abs(e1) < 1e-50 and abs(e2) < 1e-50 and abs(e3) < 1e-50, (e1, e2, e3)
OUT["H_invariant_is_x^a y^(1-a)=a^a(1-a)^(1-a)"] = "verified to 1e-50 at (a,p)=(3/10,1/7),(1/5,2/5),(1/2,9/10)"
x_, y_ = sp.symbols("x y", positive=True)
Fa = a * sp.log(x_) + (1 - a) * sp.log(y_)
Fx, Fy = sp.diff(Fa, x_), sp.diff(Fa, y_)
curv = sp.simplify(Fy ** 2 * sp.diff(Fa, x_, 2) - 2 * Fx * Fy * sp.diff(Fa, x_, y_) + Fx ** 2 * sp.diff(Fa, y_, 2))
OUT["H_Assumption5_curvature_term"] = str(curv)     # = -a(1-a)/(x^2 y^2) < 0

with open(os.path.join(here, "results", "01_premise_exact.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str)[:6000])
