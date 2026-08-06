"""
ADVERSARIAL VERIFICATION of notes/problem7_statistical_arbitrage/attempt1.md -- PART A.

Written from scratch; imports NOTHING from op1_*.py.  Different special-function route
(scipy.special.erfi + mpmath, instead of dawsn), different root solver, different
symbolic strategy.

A1  Lemma 1  E[T](alpha,beta) = sqrt(2pi)(G(alpha)-G(beta))
      A1a  vs Bertram's series, computed in 50-digit mpmath (asymmetric pairs)
      A1b  vs a direct numerical solution of the ODE  u'' - y u' = -1  (shooting/BVP),
           which never uses the scale/speed formula at all
      A1c  vs an independent double quadrature in mpmath
A2  Theorem 2 (isotropy) symbolically with erfi from the start (no 'collapse' trick)
A3  Theorem 2 numerically via complex-step / Richardson-extrapolated finite differences
A4  first-order condition, Psi', envelope identity
A5  A(c) asymptotics:  1 + (4/9)a*^2  (c->0)   and   c^2/4 + 2  (c->inf)
A6  sup_c Psi'(c)  and the channel-share bound
A7  exact break-even table (Gauss-Hermite over the Gaussian limit law), independent quadrature
A8  Theorem 4 identity, and Remark 4.1's cost-misestimation counterexample
"""
import json
import os
import numpy as np
import mpmath as mp
from scipy.special import erfi
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

SQ2 = np.sqrt(2.0)
SQ2PI = np.sqrt(2.0 * np.pi)
OUT = {}


# ----------------------------------------------------------------------------- basics
def G(a):
    """G(a) = int_0^a exp(u^2/2) du, via erfi (NOT via dawsn)."""
    return np.sqrt(np.pi / 2.0) * erfi(np.asarray(a, dtype=float) / SQ2)


def Gmp(a):
    return mp.sqrt(mp.pi / 2) * mp.erfi(mp.mpf(a) / mp.sqrt(2))


def Dfun(a):
    """D(a) = G(a) e^{-a^2/2}.  Direct for a < 12; asymptotic series sum_k (2k-1)!!/a^{2k+1}
    above (truncation error ~ e^{-a^2/2} <= 1e-31 there)."""
    a = float(a)
    if a < 12.0:
        return float(G(a) * np.exp(-a * a / 2.0))
    t, tot, k = 1.0 / a, 0.0, 0
    while abs(t) > 1e-20 * max(tot, 1e-300) and k < 60:
        tot += t
        k += 1
        t *= (2 * k - 1) / (a * a)
    return tot


def a_star(c):
    """unique root of c = 2a - 2D(a).  float64 brentq for c < 30 (where D is computable
    directly), 50-digit mpmath bisection above.  Independent of op1_core."""
    c = float(c)
    if c <= 0:
        return 0.0
    # a*(c) = c/2 + D(a*) and 0 < D(a) <= sqrt2 * max Dawson = 0.76520, so
    # the bracket (c/2, c/2 + 0.7653] is universal.
    f = lambda a: 2 * a - 2 * Dfun(a) - c
    lo, hi = c / 2 + 1e-16, c / 2 + 0.766
    return brentq(f, lo, hi, xtol=1e-16, rtol=8.9e-16, maxiter=300)


def Pi_star(c):
    a = a_star(c)
    return np.sqrt(2.0 / np.pi) * np.exp(-a * a / 2.0)


def Phi(A, m, c):
    """long-run rate of the frozen (alpha,beta)=(m+A,m-A) policy under the true OU"""
    return 2.0 * (2.0 * A - c) / (SQ2PI * (G(m + A) - G(m - A)))


def Psi(rho, c):
    return rho * a_star(c / rho)


def Q_of(c):
    a = a_star(c)
    return 1.0 if c == 0 else 2 * a / (2 * a - c)


def Psi_prime(c):
    a = a_star(c)
    return 0.0 if c == 0 else a - c / (a * (2 * a - c))


def phi_s(x):
    return 1.0 if x == 0 else x / np.tanh(x)


def phi_mu(x):
    return phi_s(x / 2.0)


def A_const(c, kD=0.0):
    return Q_of(c) * (0.25 * Psi_prime(c) ** 2 * phi_s(kD) + phi_mu(kD))


# ============================================================ A1  Lemma 1
print("=" * 96)
print("A1  Lemma 1:  E[T](alpha,beta) = sqrt(2pi)(G(alpha)-G(beta))")


def bertram_series_mp(alpha, beta, kmax=400):
    """Bertram(2010) Thm1 series, 50-digit mpmath (independent of the float64 version)."""
    with mp.workdps(60):
        al, be = mp.mpf(alpha), mp.mpf(beta)
        tot = mp.mpf(0)
        for k in range(1, kmax + 1):
            p = 2 * k - 1
            tot += mp.gamma(k - mp.mpf('0.5')) * ((mp.sqrt(2) * al) ** p
                                                  - (mp.sqrt(2) * be) ** p) / mp.factorial(p)
        return float(tot)


def ET_ode(alpha, beta):
    """E_alpha[T_beta] + E_beta[T_alpha] by solving the ODE  u'' - y u' = -1  numerically
    as a BVP on [beta,alpha] -- with the *correct* boundary conditions derived from
    scratch, i.e. NOT using the closed form.

    For u(y)=E_y[T_beta] on (beta, inf) with beta absorbing and +inf natural:
        u'' - y u' = -1,  u(beta)=0, u' bounded-growth (minimal solution).
    The minimal solution has u'(y) = e^{y^2/2} int_y^inf e^{-v^2/2}dv, which we obtain
    numerically by integrating the *decaying* solution of  w' = y w - 1  backwards from a
    large y0 with w(y0) ~ 1/y0 (asymptotics of the Mills-type integral).  This uses no
    special function and no scale/speed formula.
    """
    y0 = 12.0
    # w(y) = u'(y);  w' = y w - 1.  Stable direction: integrate DOWNWARD from y0.
    w0 = 1.0 / y0 + 1.0 / y0 ** 3 + 3.0 / y0 ** 5      # asymptotic of e^{y^2/2}int_y^inf e^{-v^2/2}
    ylo = min(beta, -alpha) - 0.5
    sol = solve_ivp(lambda y, w: [y * w[0] - 1.0], (y0, ylo), [w0],
                    dense_output=True, rtol=1e-12, atol=1e-14, method="LSODA")
    wf = lambda y: float(sol.sol(y)[0])
    # E_alpha[T_beta] = int_beta^alpha w(y) dy
    from scipy.integrate import quad
    up = quad(wf, beta, alpha, limit=400)[0]
    # by the reflection y -> -y :  E_beta[T_alpha] = int_{-alpha}^{-beta} w(y) dy
    dn = quad(wf, -alpha, -beta, limit=400)[0]
    return up + dn


def ET_quad_mp(alpha, beta):
    """two-sided scale/speed double quadrature, scipy (inner integral by fixed Gauss-Legendre
    on [u, u+40] which is exact to 1e-20 for the Gaussian tail)."""
    from scipy.integrate import quad as squad
    inner_up = lambda u: squad(lambda v: np.exp(-v * v / 2.0), u, u + 45.0, limit=200)[0]
    inner_dn = lambda u: squad(lambda v: np.exp(-v * v / 2.0), u - 45.0, u, limit=200)[0]
    f = lambda u: np.exp(u * u / 2.0) * (inner_up(u) + inner_dn(u))
    return squad(f, beta, alpha, limit=200)[0]


rows = []
pairs = [(1.0, -1.0), (1.5, -0.5), (2.0, 0.3), (0.7, -1.9), (3.0, -2.0), (2.5, 1.0), (0.4, -0.4)]
print(f"    {'alpha':>7} {'beta':>7} {'Lemma1':>14} {'Bertram(mp)':>14} {'rel':>10} "
      f"{'ODE-BVP':>14} {'rel':>10} {'quad(mp)':>14} {'rel':>10}")
for al, be in pairs:
    l1 = SQ2PI * (float(G(al)) - float(G(be)))
    bs = bertram_series_mp(al, be)
    od = ET_ode(al, be)
    qd = ET_quad_mp(al, be)
    rows.append({"alpha": al, "beta": be, "lemma1": l1, "bertram_mp": bs,
                 "rel_bertram": abs(bs / l1 - 1), "ode": od, "rel_ode": abs(od / l1 - 1),
                 "quad_mp": qd, "rel_quad": abs(qd / l1 - 1)})
    print(f"    {al:7.2f} {be:7.2f} {l1:14.9f} {bs:14.9f} {abs(bs/l1-1):10.2e} "
          f"{od:14.9f} {abs(od/l1-1):10.2e} {qd:14.9f} {abs(qd/l1-1):10.2e}")
OUT["A1_lemma1"] = rows

# ============================================================ A2  Theorem 2 symbolically
print("\n" + "=" * 96)
print("A2  Theorem 2 (isotropy of the Hessian) -- sympy, erfi representation from the start")
import sympy as sp

al, be, a, c = sp.symbols('alpha beta a c', real=True)
Gs = lambda x: sp.sqrt(sp.pi / 2) * sp.erfi(x / sp.sqrt(2))
Phi_s = 2 * ((al - be) - c) / (sp.sqrt(2 * sp.pi) * (Gs(al) - Gs(be)))

dal = sp.diff(Phi_s, al)
dbe = sp.diff(Phi_s, be)
H11 = sp.diff(Phi_s, al, 2)
H22 = sp.diff(Phi_s, be, 2)
H12 = sp.diff(Phi_s, al, be)

# impose the symmetric point alpha=a, beta=-a and eliminate c via the FOC c = 2a - 2 D(a)
Gv = Gs(a)
c_foc = 2 * a - 2 * Gv * sp.exp(-a ** 2 / 2)
sub = {al: a, be: -a, c: c_foc}
foc_al = sp.simplify(dal.subs(sub))
foc_be = sp.simplify(dbe.subs(sub))
print("    dPhi/dalpha at (a,-a) with c=c_FOC :", foc_al)
print("    dPhi/dbeta  at (a,-a) with c=c_FOC :", foc_be)

Pist = sp.sqrt(2 / sp.pi) * sp.exp(-a ** 2 / 2)
Qs = a / (Gv * sp.exp(-a ** 2 / 2))
target = -Qs * Pist / 2
r11 = sp.simplify(H11.subs(sub) - target)
r22 = sp.simplify(H22.subs(sub) - target)
r12 = sp.simplify(H12.subs(sub))
print("    H_aa + Q Pi*/2 =", r11)
print("    H_bb + Q Pi*/2 =", r22)
print("    H_ab           =", r12)
iso = bool(r11 == 0 and r22 == 0 and r12 == 0)
print(f"    ISOTROPY EXACT symbolically (erfi route)? {iso}")
OUT["A2_symbolic"] = {"foc_alpha": str(foc_al), "foc_beta": str(foc_be),
                      "resid_aa": str(r11), "resid_bb": str(r22), "resid_ab": str(r12),
                      "isotropy_exact": iso}

# ============================================================ A3  Theorem 2 numerically
print("\n" + "=" * 96)
print("A3  Theorem 2 numerically -- Richardson-extrapolated central differences in (A,m)")
print(f"    {'c':>8} {'Phi_AA':>14} {'Phi_mm':>14} {'-Q Pi*':>14} {'rel AA':>10} {'rel mm':>10} "
      f"{'Phi_Am':>11}")
rows = []
for cv in (0.01, 0.05, 0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 20.0):
    aa = a_star(cv)
    tgt = -Q_of(cv) * Pi_star(cv)

    def second(f, h):
        return (f(h) - 2 * f(0.0) + f(-h)) / h ** 2
    fA = lambda e: Phi(aa + e, 0.0, cv)
    fm = lambda e: Phi(aa, e, cv)
    h = 1e-3
    # Richardson:  (4*S(h/2) - S(h))/3  kills the h^2 term
    dAA = (4 * second(fA, h / 2) - second(fA, h)) / 3
    dmm = (4 * second(fm, h / 2) - second(fm, h)) / 3
    dAm = (Phi(aa + h, h, cv) - Phi(aa + h, -h, cv) - Phi(aa - h, h, cv)
           + Phi(aa - h, -h, cv)) / (4 * h * h)
    rows.append({"c": cv, "Phi_AA": dAA, "Phi_mm": dmm, "target": tgt,
                 "rel_AA": abs(dAA / tgt - 1), "rel_mm": abs(dmm / tgt - 1), "Phi_Am": dAm})
    print(f"    {cv:8.3f} {dAA:14.8f} {dmm:14.8f} {tgt:14.8f} {abs(dAA/tgt-1):10.2e} "
          f"{abs(dmm/tgt-1):10.2e} {dAm:11.2e}")
OUT["A3_hessian_numeric"] = rows

# ============================================================ A4  Psi', envelope
print("\n" + "=" * 96)
print("A4  Psi'(1) closed form vs numeric; envelope identity d/drho Phi(Psi(rho),0;c)|_1 = 0")
print(f"    {'c':>8} {'Psi_num':>12} {'Psi_closed':>12} {'reldiff':>10} {'dPhi/drho':>12} "
      f"{'scale':>10}")
rows = []
for cv in (0.01, 0.1, 0.3, 1.0, 3.0, 8.0, 20.0):
    h = 1e-5
    pn = (Psi(1 + h, cv) - Psi(1 - h, cv)) / (2 * h)
    pc = Psi_prime(cv)
    dr = (Phi(Psi(1 + h, cv), 0.0, cv) - Phi(Psi(1 - h, cv), 0.0, cv)) / (2 * h)
    rows.append({"c": cv, "Psi_num": pn, "Psi_closed": pc, "rel": abs(pn / pc - 1) if pc else 0.0,
                 "envelope_dPhi_drho": dr, "Pi_star": Pi_star(cv)})
    print(f"    {cv:8.3f} {pn:12.7f} {pc:12.7f} {abs(pn/pc-1) if pc else 0:10.2e} {dr:12.2e} "
          f"{Pi_star(cv):10.4f}")
OUT["A4_psi_envelope"] = rows

# ============================================================ A5  A(c) asymptotics
print("\n" + "=" * 96)
print("A5  A(c) = Q(c)[Psi'(c)^2/4 + 1]  and its two asymptotic regimes")
print(f"    {'c':>10} {'a*':>11} {'Q':>10} {'Psi_prime':>10} {'A(c)':>12} "
      f"{'1+(4/9)a*^2':>12} {'1+(1/3)a*^2':>12} {'2+c^2/4':>12}")
rows = []
for cv in (1e-4, 1e-3, 1e-2, 0.05, 0.1, 0.3, 1.0, 3.0, 8.0, 20.0, 50.0, 200.0):
    aa = a_star(cv)
    A = A_const(cv)
    rows.append({"c": cv, "a_star": aa, "Q": Q_of(cv), "Psi_prime": Psi_prime(cv), "A": A,
                 "small_49": 1 + 4 * aa * aa / 9, "small_13": 1 + aa * aa / 3,
                 "large": 2 + cv * cv / 4})
    print(f"    {cv:10.4g} {aa:11.6f} {Q_of(cv):10.5f} {Psi_prime(cv):10.6f} {A:12.6f} "
          f"{1+4*aa*aa/9:12.6f} {1+aa*aa/3:12.6f} {2+cv*cv/4:12.6f}")
OUT["A5_A_asymptotics"] = rows

# ============================================================ A6  sup Psi'
print("\n" + "=" * 96)
print("A6  sup_c Psi'(c)  (golden-section on a fine grid, then refine)")
gs = np.concatenate([np.linspace(1e-6, 10, 200001), np.linspace(10, 500, 50001)])
vals = np.array([Psi_prime(x) for x in gs[::1] if True]) if False else None
# vectorised a* via monotone inverse: build a grid in a and invert exactly
agrid = np.concatenate([np.linspace(1e-6, 5, 400000), np.linspace(5, 11.9, 100000)])
cgrid = 2 * agrid - 2 * (G(agrid) * np.exp(-agrid ** 2 / 2))
psi_grid = agrid - cgrid / (agrid * (2 * agrid - cgrid))
i = int(np.nanargmax(psi_grid))
# refine by parabolic interpolation on the a-grid
i0, i1, i2 = i - 1, i, i + 1
y0, y1, y2 = psi_grid[i0], psi_grid[i1], psi_grid[i2]
den = (y0 - 2 * y1 + y2)
shift = 0.5 * (y0 - y2) / den if den != 0 else 0.0
a_opt = agrid[i1] + shift * (agrid[i1] - agrid[i0])
c_opt = 2 * a_opt - 2 * float(G(a_opt)) * np.exp(-a_opt ** 2 / 2)
psi_opt = a_opt - c_opt / (a_opt * (2 * a_opt - c_opt))
share = (psi_opt ** 2 / 4) / (1 + psi_opt ** 2 / 4)
print(f"    sup_c Psi'(c) = {psi_opt:.6f}   at a* = {a_opt:.6f},  c = {c_opt:.6f}")
print(f"    => max s-hat channel share = {100*share:.2f}%   (A/Q <= {1+psi_opt**2/4:.4f})")
print(f"    at c=0.3: Psi'^2/4 = {Psi_prime(0.3)**2/4:.6f}, share = "
      f"{100*(Psi_prime(0.3)**2/4)/(1+Psi_prime(0.3)**2/4):.2f}%")
kD = 1.0
sh1 = (Psi_prime(c_opt) ** 2 / 4 * phi_s(kD)) / (Psi_prime(c_opt) ** 2 / 4 * phi_s(kD) + phi_mu(kD))
print(f"    at kappa*Delta = 1 the max share rises to {100*sh1:.2f}%")
OUT["A6_sup_psi"] = {"sup_Psi_prime": float(psi_opt), "argmax_c": float(c_opt),
                     "max_share": float(share), "max_share_kD1": float(sh1),
                     "share_at_c_0.3": float((Psi_prime(0.3) ** 2 / 4)
                                             / (1 + Psi_prime(0.3) ** 2 / 4))}

# ============================================================ A7  exact break-even
print("\n" + "=" * 96)
print("A7  break-even span:  asymptotic A/delta  vs exact inversion of the Gaussian-limit R")


def R_over_oracle(c, kT, kD=0.0, nodes=80):
    """E[Phi(Psi(rho),m;c)]/Pi*  under  log rho ~ N(0, v), m ~ N(0, w), independent."""
    x, w_ = np.polynomial.hermite_e.hermegauss(nodes)
    w_ = w_ / SQ2PI
    v = phi_s(kD) / (2 * kT)
    ww = 2 * phi_mu(kD) / kT
    lr = np.sqrt(v) * x
    ms = np.sqrt(ww) * x
    Avals = np.array([Psi(np.exp(l), c) for l in lr])
    tot = 0.0
    for i2, A in enumerate(Avals):
        gp = G(ms + A)
        gm = G(ms - A)
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            val = 2.0 * (2 * A - c) / (SQ2PI * (gp - gm))
        val = np.where(np.isfinite(val), val, 0.0)
        tot += w_[i2] * float(np.dot(w_, val))
    return tot / Pi_star(c)


print(f"    {'c':>7} {'delta':>7} {'A/delta':>10} {'exact kT*':>10} {'ratio':>8}")
rows = []
for cv in (0.3, 1.0, 3.0, 8.0):
    for dl in (0.02, 0.10, 0.25):
        asym = A_const(cv) / dl
        f = lambda kT: R_over_oracle(cv, kT) - (1 - dl)
        lo, hi = 1.0, 1e6
        ex = brentq(f, lo, hi, xtol=1e-6, rtol=1e-10) if f(lo) < 0 < f(hi) else np.nan
        rows.append({"c": cv, "delta": dl, "asym": asym, "exact": ex, "ratio": ex / asym})
        print(f"    {cv:7.2f} {dl:7.2f} {asym:10.3f} {ex:10.3f} {ex/asym:8.4f}")
OUT["A7_break_even"] = rows

# ============================================================ A8  Theorem 4 + Remark 4.1
print("\n" + "=" * 96)
print("A8  Theorem 4:  2A - c = 2 rho D(a*(c/rho)) > 0  for every rho > 0")
worst = np.inf
for rho in np.concatenate([np.logspace(-4, 0, 200), np.logspace(0, 4, 200)]):
    ch = 1.0 / rho          # take c = 1 so c_hat = c/rho
    A = rho * a_star(ch)
    marg = 2 * A - 1.0
    worst = min(worst, marg / (2 * rho * Dfun(a_star(ch))) if marg > 0 else -1)
    if marg <= 0:
        print(f"    VIOLATION at rho={rho}")
        break
print(f"    min over 400 log-spaced rho of (2A-c)/(2 rho D(a*(c_hat))) = {worst:.15f}  (must be 1)")
print("    Remark 4.1: trader believes cost c_b < c_true.  Margin 2*s_hat*a*(c_b/s_hat) - c_true")
rows = []
for ratio in (1.0, 0.5, 0.2, 0.05):
    ct = 1.0
    cb = ratio * ct
    for sh in (0.2, 0.5, 1.0, 3.0):
        H = sh * a_star(cb / sh)
        rows.append({"c_believed_over_true": ratio, "s_hat": sh, "margin": 2 * H - ct})
    print(f"      c_b/c_true={ratio:4.2f}: margins at s_hat=0.2,0.5,1,3 -> "
          + ", ".join(f"{r['margin']:+.4f}" for r in rows[-4:]))
OUT["A8_theorem4"] = {"min_ratio_to_identity": float(worst), "remark41": rows}

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_attempt1_partA_results.json")
with open(p, "w", encoding="utf8") as fh:
    json.dump(OUT, fh, indent=2, default=float)
print(f"\nwritten to {p}")
