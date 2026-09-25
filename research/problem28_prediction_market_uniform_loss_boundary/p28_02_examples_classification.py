"""Problem 28, script 02: explicit uniform-pool families for the paper's own examples.

Tests (CLAIMS_FROZEN_BEFORE_CODE.md, T1 'Explicit' and P0f):
  (i)  Gaussian score G=phi(Phi^-1(p)):  V_b(z)=exp(-z^2/4) D_{b-1}(z) solves G^2 V_pp + b V = 0 for every
       b in (0,1], is positive, vanishes at BOTH ends (slowly, like |z|^-b), and equals the Widder/heat-kernel
       integral (1/Gamma(1-b)) int_0^inf exp(-(z+t)^2/2) t^-b dt.   b=1 gives phi(z).
  (ii) Most exciting game G=sin(pi p)/pi: the paper's V* = sqrt(sin pi p)[P_{-1/2}(cos)+P_{-1/2}(-cos)] solves the ODE
       with b=1/4 (checked), equals (2/pi) sqrt(sin pi p)[K(sin(pi p/2))+K(cos(pi p/2))], grows like sqrt(p) log(1/p)
       (nonprincipal), and the whole family V = sqrt(sin)*P^{-mu}_{-1/2}(+-cos), mu=sqrt(1/4-b), solves the ODE.
Everything is checked in the p-coordinate by direct numerical differentiation at 60 digits (independent of the
substitutions used to build the closed forms).
Run through runpy.ps1 (RAM-guarded).  ~30 s.
"""
import json, os
import mpmath as mp

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
mp.mp.dps = 60
OUT = {}

Phi = lambda z: mp.ncdf(z)
Phinv = lambda p: mp.sqrt(2) * mp.erfinv(2 * p - 1)
phi = lambda z: mp.npdf(z)

# ------------------------------------------------------------------ (i) Gaussian score
def Vg_z(b, z, sign=+1):
    """e^{-z^2/4} D_{b-1}(sign*z): sign=+1 principal at p->1, nonprincipal at p->0; sign=-1 the reverse."""
    return mp.exp(-z * z / 4) * mp.pcfd(b - 1, sign * z)

def Vg_widder(b, z):
    # (1/Gamma(1-b)) int_0^inf exp(-(z+t)^2/2) t^{-b} dt   (b<1)
    # substitution t = u^(1/(1-b)) removes the integrable singularity t^-b:  dt t^-b = du/(1-b)
    e = 1 / (1 - b)
    return mp.quad(lambda u: mp.exp(-(z + u ** e) ** 2 / 2) * e, [0, 1, 4, mp.inf]) / mp.gamma(1 - b)

pts_z = [mp.mpf(s) for s in ("-6", "-3", "-1", "0", "1.5", "3")]
gauss_rows = []
for b in [mp.mpf("0.3"), mp.mpf("0.5"), mp.mpf("0.9"), mp.mpf(1)]:
    max_resid, min_val, ratios = mp.mpf(0), mp.inf, []
    widder_err = mp.mpf(0)
    for z0 in pts_z:
        p0 = Phi(z0)
        Vp = lambda y: Vg_z(b, Phinv(y))
        d2 = mp.diff(Vp, p0, 2)
        G2 = phi(z0) ** 2
        v = Vp(p0)
        min_val = min(min_val, v)
        ratios.append(mp.nstr(-G2 * d2 / v, 15))
        max_resid = max(max_resid, abs(G2 * d2 + b * v) / abs(v))
        if b < 1:
            widder_err = max(widder_err, abs(v - Vg_widder(b, z0)) / abs(v))
    gauss_rows.append({"b": mp.nstr(b, 3), "ratio_-G2Vpp/V_at_pts": ratios, "max_rel_residual": mp.nstr(max_resid, 5),
                       "min_V_over_pts(>0)": mp.nstr(min_val, 8),
                       "max_rel_diff_to_Widder_integral": (mp.nstr(widder_err, 5) if b < 1 else "n/a (b=1: V=phi(z)*sqrt(2 pi))")})
OUT["i_gaussian_family_checks"] = gauss_rows
# b=1: V = e^{-z^2/2}
z = mp.mpf("1.3")
OUT["i_b1_equals_e^{-z^2/2}"] = mp.nstr(Vg_z(1, z) - mp.exp(-z * z / 2), 5)

# decay at the nonprincipal end p->0 (z -> -inf): V ~ C |z|^{-b}, C = sqrt(2 pi)/Gamma(1-b)
decay = []
for b in [mp.mpf("0.3"), mp.mpf("0.5"), mp.mpf("0.9")]:
    C = mp.sqrt(2 * mp.pi) / mp.gamma(1 - b)
    rows = []
    for zz in (-5, -10, -20, -40):
        zz = mp.mpf(zz)
        V0 = Vg_z(b, zz)
        p0 = Phi(zz)
        rows.append({"z": mp.nstr(zz, 3), "p": mp.nstr(p0, 5), "V": mp.nstr(V0, 8), "V*|z|^b/C": mp.nstr(V0 * abs(zz) ** b / C, 8)})
    # principal end p->1 (z -> +inf): V ~ z^{b-1} e^{-z^2/2}: fast
    zz = mp.mpf(10)
    rows.append({"z": "+10 (p->1, principal)", "V": mp.nstr(Vg_z(b, zz), 8), "compare z^{b-1}e^{-z^2/2}": mp.nstr(zz ** (b - 1) * mp.exp(-zz * zz / 2), 8)})
    decay.append({"b": mp.nstr(b, 3), "rows": rows})
OUT["i_gaussian_endpoint_behaviour"] = decay

# V(p) at extremely small p (continuity at the endpoint: vanishes only like (2 log 1/p)^(-b/2))
tiny = []
for b in [mp.mpf("0.5")]:
    for e in (6, 12, 50, 300):
        p0 = mp.mpf(10) ** (-e)
        zg = -mp.sqrt(2 * mp.log(1 / p0) - mp.log(4 * mp.pi * mp.log(1 / p0)))       # Mills-ratio start
        z0 = Phinv(p0) if e < 20 else mp.findroot(lambda zz: mp.log(mp.ncdf(zz)) - mp.log(p0), zg)
        tiny.append({"p": "1e-%d" % e, "z": mp.nstr(z0, 8), "V": mp.nstr(Vg_z(b, z0), 8), "(2 ln 1/p)^(-b/2) scaled": mp.nstr((2 * mp.log(1 / p0)) ** (-b / 2), 8)})
OUT["i_gaussian_b0.5_tiny_p"] = tiny

# ------------------------------------------------------------------ (ii) most exciting game
Gme = lambda y: mp.sin(mp.pi * y) / mp.pi
def Vstar(y):
    th = mp.pi * y
    return mp.sqrt(mp.sin(th)) * (mp.legenp(-mp.mpf(1) / 2, 0, mp.cos(th), type=2) + mp.legenp(-mp.mpf(1) / 2, 0, -mp.cos(th), type=2))
def Vstar_K(y):
    th = mp.pi * y
    return (2 / mp.pi) * mp.sqrt(mp.sin(th)) * (mp.ellipk(mp.sin(th / 2) ** 2) + mp.ellipk(mp.cos(th / 2) ** 2))

rows = []
for y in [mp.mpf(s) for s in ("0.02", "0.2", "0.5", "0.61", "0.97")]:
    d2 = mp.diff(Vstar, y, 2)
    rows.append({"p": mp.nstr(y, 3), "V*": mp.nstr(Vstar(y), 12), "V*_via_K": mp.nstr(Vstar_K(y), 12),
                 "ratio_-G2V''/V": mp.nstr(-Gme(y) ** 2 * d2 / Vstar(y), 15)})
OUT["ii_most_exciting_paper_Vstar"] = rows

# growth at the end: V* / (sqrt(pi p) log(1/p))  -> const (nonprincipal, log-enhanced)
gr = []
for e in (3, 6, 12, 24):
    y = mp.mpf(10) ** (-e)
    th = mp.pi * y
    v = (2 / mp.pi) * mp.sqrt(mp.sin(th)) * (mp.ellipk(mp.sin(th / 2) ** 2) + mp.ellipk(mp.cos(th / 2) ** 2))
    gr.append({"p": "1e-%d" % e, "V*/sqrt(p)": mp.nstr(v / mp.sqrt(y), 10), "V*/(sqrt(p) ln(1/p))": mp.nstr(v / (mp.sqrt(y) * mp.log(1 / y)), 10)})
OUT["ii_Vstar_growth_near_0"] = gr

# associated Legendre family
fam = []
for b in [mp.mpf("0.10"), mp.mpf("0.2"), mp.mpf("0.24")]:
    mu = mp.sqrt(mp.mpf(1) / 4 - b)
    for sgn in (+1, -1):
        Vf = lambda y, sgn=sgn, mu=mu: mp.sqrt(mp.sin(mp.pi * y)) * mp.legenp(-mp.mpf(1) / 2, -mu, sgn * mp.cos(mp.pi * y), type=2)
        worst, minv = mp.mpf(0), mp.inf
        for y in [mp.mpf(s) for s in ("0.03", "0.25", "0.5", "0.8", "0.98")]:
            d2 = mp.diff(Vf, y, 2)
            v = Vf(y)
            minv = min(minv, v)
            worst = max(worst, abs(Gme(y) ** 2 * d2 + b * v) / abs(v))
        # local exponents at both ends: V ~ y^(1/2+-mu)
        e0 = mp.log(Vf(mp.mpf("1e-8")) / Vf(mp.mpf("1e-6"))) / mp.log(mp.mpf("1e-8") / mp.mpf("1e-6"))
        e1 = mp.log(Vf(1 - mp.mpf("1e-8")) / Vf(1 - mp.mpf("1e-6"))) / mp.log(mp.mpf("1e-8") / mp.mpf("1e-6"))
        fam.append({"b": mp.nstr(b, 3), "sign": sgn, "mu": mp.nstr(mu, 8), "max_rel_ode_residual": mp.nstr(worst, 5), "min_V(>0)": mp.nstr(minv, 6),
                    "local_exponent_at_0": mp.nstr(e0, 6), "local_exponent_at_1": mp.nstr(e1, 6),
                    "1/2+mu": mp.nstr(mp.mpf(1) / 2 + mu, 6), "1/2-mu": mp.nstr(mp.mpf(1) / 2 - mu, 6)})
OUT["ii_assoc_legendre_family"] = fam

# (iii) log-odds cone: U = A e^{kx} + B e^{-kx}, V = U / cosh(x/2), positivity for A,B >= 0 and sign failure for A<0
lo = []
for (A, B) in [(1, 0), (0, 1), (1, 1), (1, 0.3), (1, -0.2)]:
    k = mp.mpf("0.3")
    Vlo = lambda y: (A * mp.exp(k * mp.log(y / (1 - y))) + B * mp.exp(-k * mp.log(y / (1 - y)))) / mp.cosh(mp.log(y / (1 - y)) / 2)
    vals = [Vlo(mp.mpf(s)) for s in ("1e-30", "1e-6", "0.1", "0.5", "0.9", "1-1e-6", "1-1e-30")] if False else [Vlo(mp.mpf(s)) for s in ("1e-30", "1e-6", "0.1", "0.5", "0.9")] + [Vlo(1 - mp.mpf("1e-6")), Vlo(1 - mp.mpf("1e-30"))]
    lo.append({"A": A, "B": B, "min_over_test_points": mp.nstr(min(vals), 6), "positive_everywhere_at_test_points": bool(min(vals) > 0)})
OUT["iii_logodds_cone_signs(k=0.3)"] = lo

with open(os.path.join(here, "results", "02_examples_classification.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str)[:9000])
