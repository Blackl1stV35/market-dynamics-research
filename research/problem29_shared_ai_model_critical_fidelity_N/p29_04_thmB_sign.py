"""p29_04: claim C5 (Theorem B).  (a) Bernstein/Jensen monotonicity, exact;  (b) quadratic class exact identity and both signs;
(c) opposed convexity;  (d) large-N curvature expansion vs computed rho_c(N)."""
from p29_common import *
from p29_rc import *
import numpy as np
import random

start("p29_04")
out = {}
random.seed(1)

# ---- (a) Bernstein monotonicity in degree for convex f (exact rational arithmetic) ----
fs = {"x^2": lambda x: x * x, "x^4": lambda x: x**4, "max(x-1/3,0)": lambda x: max(x - Fr(1, 3), 0),
      "(1-x)^3": lambda x: (1 - x)**3}
res = []
for name, f in fs.items():
    viol = 0
    strict = 0
    tot = 0
    for n in range(1, 40):
        pi_n = [f(Fr(m, n)) for m in range(n + 1)]
        pi_n1 = [f(Fr(m, n + 1)) for m in range(n + 2)]
        for q in [Fr(1, 10), Fr(1, 3), Fr(1, 2), Fr(7, 10), Fr(19, 20)]:
            d = bern(pi_n, q) - bern(pi_n1, q)
            tot += 1
            if d < 0:
                viol += 1
            if d > 0:
                strict += 1
    res.append({"f": name, "checks": tot, "violations_B_n>=B_{n+1}": viol, "strictly_greater": strict})
out["a_bernstein_monotone_convex"] = res
print("(a) convex f: violations of B_n f >= B_{n+1} f, strictly greater, checks:",
      [(r["f"], r["violations_B_n>=B_{n+1}"], r["strictly_greater"], r["checks"]) for r in res])


# ---- (b) quadratic class: exact identity ----
def quad_pair(N, AH, BH, CH, AL, BL, CL):
    n = N - 1
    return ([AH + BH * Fr(m, n) + CH * Fr(m, n)**2 for m in range(n + 1)],
            [AL + BL * Fr(m, n) + CL * Fr(m, n)**2 for m in range(n + 1)])


def quad_limit_delta(AH, BH, CH, AL, BL, CL, th, rho):
    fH = lambda q: AH + BH * q + CH * q * q
    fL = lambda q: AL + BL * q + CL * q * q
    wH, wL = post_weights(th, rho)
    return wH * fH(rho) + (1 - wH) * fH(1 - rho) - wL * fL(rho) - (1 - wL) * fL(1 - rho)


maxdev = Fr(0)
ncheck = 0
for _ in range(60):
    AH, BH, CH, AL, BL, CL = [Fr(random.randint(-9, 9), random.randint(1, 5)) for _ in range(6)]
    N = random.randint(2, 12)
    piH, piL = quad_pair(N, AH, BH, CH, AL, BL, CL)
    th = Fr(random.randint(1, 30), 31)
    rho = Fr(random.randint(17, 30), 31)
    lhs = delta_mix(piH, piL, th, rho) - quad_limit_delta(AH, BH, CH, AL, BL, CL, th, rho)
    rhs = rho * (1 - rho) * (CH - CL) / (N - 1)
    maxdev = max(maxdev, abs(lhs - rhs))
    ncheck += 1
out["b_quadratic_identity"] = {"checks": ncheck, "max_abs_deviation_exact": str(maxdev)}
print("(b) exact identity Delta_N - Delta_inf = rho(1-rho)(C_H-C_L)/(N-1): checks", ncheck, "max |deviation|", maxdev)

r = 1.5
cases = {"C_H=0.3,C_L=0.0 (dC=+0.3)": (0.3, 0.0), "C_H=0.0,C_L=0.3 (dC=-0.3)": (0.0, 0.3),
         "C_H=0.6,C_L=0.4 both convex (dC=+0.2)": (0.6, 0.4), "C_H=0.4,C_L=0.6 both convex (dC=-0.2)": (0.4, 0.6),
         "C_H=C_L=0.5 (dC=0)": (0.5, 0.5), "C_H=-0.3,C_L=-0.5 both concave (dC=+0.2)": (-0.3, -0.5)}
Ns = [2, 3, 4, 5, 6, 8, 11, 16, 26, 51, 101]
tab = {}
for name, (CH, CL) in cases.items():
    phiH = lambda x, CH=CH: r + r * x + CH * x * x
    phiL = lambda x, CL=CL: 2 + r * x + CL * x * x
    xs = np.linspace(0, 1, 2001)
    assert np.all(phiH(xs) < phiL(xs)) and phiH(1.0) > phiL(0.0), name
    rc = [rho_c_first(*mf_pair(phiH, phiL, N)) for N in Ns]
    rinf = rho_c_first(*mf_pair(phiH, phiL, 4001))
    mono_up = all(rc[i] < rc[i + 1] for i in range(len(rc) - 1))
    mono_dn = all(rc[i] > rc[i + 1] for i in range(len(rc) - 1))
    tab[name] = {"N": Ns, "rho_c": rc, "rho_c(N=4001)": rinf, "strictly_increasing": mono_up, "strictly_decreasing": mono_dn}
    print("(b)", name, "rho_c(N):", [round(x, 5) for x in rc], "| N=4001:", round(rinf, 5),
          "| up" if mono_up else ("| down" if mono_dn else "| flat/none"))
out["b_quadratic_rho_c"] = tab


def rho_c_bruteforce(piH, piL):
    TH = np.linspace(0.0005, 0.9995, 1999)

    def Fb(rho):
        return max(delta_mix(list(piH), list(piL), float(t_), rho) for t_ in TH)
    grid = np.linspace(0.51, 0.999, 60)
    prev = None
    for g in grid:
        if Fb(float(g)) > 0:
            l, h = prev, float(g)
            for _ in range(30):
                mid = 0.5 * (l + h)
                if Fb(mid) > 0:
                    h = mid
                else:
                    l = mid
            return 0.5 * (l + h)
        prev = float(g)


brute = []
for name in list(cases)[:2]:
    CH, CL = cases[name]
    phiH = lambda x, CH=CH: r + r * x + CH * x * x
    phiL = lambda x, CL=CL: 2 + r * x + CL * x * x
    for N in (3, 6):
        pH_, pL_ = mf_pair(phiH, phiL, N)
        rb = rho_c_bruteforce(pH_, pL_)
        rcf = rho_c_first(pH_, pL_)
        brute.append({"case": name, "N": N, "closed_form": rcf, "grid_bisection": rb, "abs_diff": abs(rb - rcf)})
        print("   brute-force check", name, "N=", N, "closed", round(rcf, 6), "grid", round(rb, 6))
out["b_bruteforce_check"] = brute


# ---- (c) opposed convexity, non-quadratic ----
def opposed(name, phiH, phiL, expect):
    xs = np.linspace(0, 1, 2001)
    assert np.all(phiH(xs) < phiL(xs)) and phiH(1.0) > phiL(0.0)
    rc = [rho_c_first(*mf_pair(phiH, phiL, N)) for N in Ns]
    rinf = rho_c_first(*mf_pair(phiH, phiL, 4001))
    viol = 0
    tot = 0
    for th in np.linspace(0.05, 0.95, 10):
        for rho in np.linspace(0.55, 0.98, 10):
            prev = None
            for N in Ns:
                piH, piL = mf_pair(phiH, phiL, N)
                D0, a, b = abD(piH, piL, rho)
                wH, wL = post_weights(th, rho)
                d = D0 + wH * a - wL * b
                if prev is not None:
                    tot += 1
                    if (expect == "down" and d > prev + 1e-12) or (expect == "up" and d < prev - 1e-12):
                        viol += 1
                prev = d
    print("(c)", name, "rho_c(N):", [round(x, 5) for x in rc], "N=4001:", round(rinf, 5),
          "| pointwise Delta_N monotone violations:", viol, "/", tot)
    return {"rho_c": rc, "rho_c(N=4001)": rinf, "pointwise_violations": viol, "checks": tot,
            "expected_Delta_N_direction_in_N": expect}


out["c_opposed_convexity"] = {
    "H_convex_L_concave": opposed("H convex (1+1.5x^3) / L concave (2.2+1.5sqrt x): Delta_N should DEcrease in N",
                                  lambda x: 1 + 1.5 * x**3, lambda x: 2.2 + 1.5 * np.sqrt(x), "down"),
    "H_concave_L_convex": opposed("H concave (1+1.5sqrt x) / L convex (2.2+1.5x^3): Delta_N should INcrease in N",
                                  lambda x: 1 + 1.5 * np.sqrt(x), lambda x: 2.2 + 1.5 * x**3, "up"),
}


# ---- (d) large-N expansion:  rho_c(N) ~ rho_inf - K*/(2 F'(rho_inf)) /(N-1) ----
def Finf_fn(phiH, phiL):
    def Finf(rho):
        D0 = phiH(1 - rho) - phiL(1 - rho)
        a = phiH(rho) - phiH(1 - rho)
        b = phiL(rho) - phiL(1 - rho)
        t = 2 * rho - 1
        end = max(D0, D0 + rho * a - (1 - rho) * b)
        if a > 0 and b > 0:
            sa, sb = np.sqrt(a), np.sqrt(b)
            if rho * sa >= (1 - rho) * sb and rho * sb >= (1 - rho) * sa:
                return max(end, D0 + (rho * sa - (1 - rho) * sb)**2 / t), sa / (sa + sb)
        return end, None
    return Finf


def expansion_check(name, phiH, phiL, d2H, d2L):
    Finf = Finf_fn(phiH, phiL)
    grid = np.linspace(0.505, 0.9995, 3000)
    prev = None
    for g in grid:
        if Finf(g)[0] > 0:
            lo_, hi_ = prev, g
            break
        prev = g
    for _ in range(100):
        mid = 0.5 * (lo_ + hi_)
        if Finf(mid)[0] > 0:
            hi_ = mid
        else:
            lo_ = mid
    rho_inf = 0.5 * (lo_ + hi_)
    Fp = (Finf(rho_inf + 1e-6)[0] - Finf(rho_inf - 1e-6)[0]) / 2e-6
    zs = Finf(rho_inf + 1e-9)[1]
    t = 2 * rho_inf - 1
    th = (zs - (1 - rho_inf)) / t
    wH, wL = post_weights(th, rho_inf)
    Kstar = rho_inf * (1 - rho_inf) * ((wH * d2H(rho_inf) + (1 - wH) * d2H(1 - rho_inf))
                                       - (wL * d2L(rho_inf) + (1 - wL) * d2L(1 - rho_inf)))
    slope_pred = -Kstar / (2 * Fp)
    rows = []
    for N in (11, 21, 41, 81, 161, 321, 641):
        rc = rho_c_first(*mf_pair(phiH, phiL, N), ngrid=1200)
        rows.append({"N": N, "rho_c": rc, "(rho_c-rho_inf)*(N-1)": (rc - rho_inf) * (N - 1)})
    print("(d)", name, "rho_inf =", round(rho_inf, 7), "theta* =", round(th, 4), "K* =", round(Kstar, 5), "F' =", round(Fp, 5),
          "predicted slope", round(slope_pred, 5))
    for row in rows:
        print("      N=%4d  rho_c=%.7f  (rho_c-rho_inf)(N-1)=%.5f" % (row["N"], row["rho_c"], row["(rho_c-rho_inf)*(N-1)"]))
    return {"rho_inf": rho_inf, "theta_star": th, "K_star": Kstar, "F_prime": Fp, "predicted_slope": slope_pred, "rows": rows}


beta = 1.0
pL_, pH_ = 1.0, 1.6
c = 0.05
eH, eL = np.exp(-beta * pH_), np.exp(-beta * pL_)
KH, KL = pH_ * eH, pL_ * eL
phiH_l = lambda x: KH / (c + x * eH + (1 - x) * eL)
phiL_l = lambda x: KL / (c + x * eH + (1 - x) * eL)
d2H_l = lambda x: 2 * KH * (eL - eH)**2 / (c + x * eH + (1 - x) * eL)**3
d2L_l = lambda x: 2 * KL * (eL - eH)**2 / (c + x * eH + (1 - x) * eL)**3
assert KL > KH and phiH_l(1.0) > phiL_l(0.0)
out["d_expansion_meanfield_logit"] = expansion_check("mean-field logit (pH=1.6,pL=1,c=.05,beta=1)", phiH_l, phiL_l, d2H_l, d2L_l)
phiH_c = lambda x: 1.5 + 1.5 * x + 0.5 * x**3
phiL_c = lambda x: 2.0 + 1.5 * x + 0.2 * x**3
d2H_c = lambda x: 3.0 * x
d2L_c = lambda x: 1.2 * x
xs = np.linspace(0, 1, 2001)
assert np.all(phiH_c(xs) < phiL_c(xs)) and phiH_c(1.0) > phiL_c(0.0)
out["d_expansion_cubic"] = expansion_check("cubic (H=1.5+1.5x+.5x^3, L=2+1.5x+.2x^3)", phiH_c, phiL_c, d2H_c, d2L_c)

save_json(out, os.path.join(RES, "04_thmB_sign.json"))
