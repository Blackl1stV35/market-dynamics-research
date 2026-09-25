"""Problem 28, ADVERSARIAL ROUND 2: hunt for failures of the stated theorems (fresh code, fresh seeds).

H1  Wright-Fisher (regular ends, Theorem T2a: rho(V) >= 2 on ALL of A_all).  Attack with 'super-principal' tails
    V = p q L(p)^-e0 L(q)^-e1 exp(h(p)),  L(x)=1-ln x, h Chebyshev.  These have V/p -> 0 at the ends (V'(0)=0), a shape a
    naive proof might not cover.  Minimise sup rho over (e0,e1,h): claim min = 2 (limit e0=e1=0,h=const).
H2  Every positive solution of the Hardy profiles vanishes at both ends (Lemma 1a / T1 H-H): integrate V itself (not Riccati)
    for y0 across the positive cone found in script 04; report V(-45), V(+45).  Also outside the cone: V must change sign.
H3  'most exciting game' (subcritical at b*): V_d = psi^{1+d}, psi=paper's V*: energy finite for d>0 and rho <= (1+d)/4 (hypothesis H of T3),
    so inf_{A_E} rho = 1/4 there; check numerically (mpmath).
H4  K=3 Wright-Fisher: random concave V in C^2(closed simplex) with V(vertices)=0 : sup rho >= 2 (edge argument), equality on quadratics.
Run through runpy.ps1.  Requires results/04_general_profiles.json (for H2) and is skipped for H2 if absent.
"""
import json, os
import numpy as np
from numpy.polynomial import chebyshev as C
from scipy.optimize import minimize
from scipy.integrate import solve_ivp
from scipy.special import expit
import mpmath as mp
import sympy as sp

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}

# ---------------------------------------------------------------- H1
def rho_wf_superprincipal(theta, T=None, ret_parts=False):
    e0, e1 = np.exp(theta[0]) * 1e-1, np.exp(theta[1]) * 1e-1     # positive
    coefs = theta[2:]
    u = np.concatenate([np.geomspace(1e-9, 0.5, 6000)])
    def half(pgrid, ea, eb, flip):
        # p is the small variable (distance to the end); the far end enters through q=1-p
        p = pgrid; q = 1 - p
        Lp, Lq = 1 - np.log(p), 1 - np.log(q)
        t = 2 * (p if not flip else q) - 1
        sgn = 1.0 if not flip else -1.0                            # dh/dp sign when the roles of p,q are exchanged
        h1 = sgn * 2 * C.chebval(t, C.chebder(coefs, 1))
        h2 = 4 * C.chebval(t, C.chebder(coefs, 2)) if len(coefs) > 2 else np.zeros_like(p)
        Ap = 1 - p / q + ea / Lp - eb * p / (q * Lq) + p * h1
        B = -1 - (p / q) ** 2 - ea * (Lp - 1) / Lp ** 2 - eb * p * p * (Lq - 1) / (q * q * Lq ** 2) + p * p * h2 + Ap ** 2
        return -(q / p) * B
    r1 = half(u, e0, e1, False)
    r2 = half(u, e1, e0, True)
    vals = np.concatenate([r1, r2])
    return float(np.max(vals)) if T is None else float(np.max(vals) + np.log(np.sum(np.exp(T * (vals - np.max(vals))))) / T)

rng = np.random.default_rng(909)
best = (np.inf, None)
for _ in range(14):
    x0 = np.concatenate([rng.normal(0, 1.0, 2), rng.normal(0, 0.3, 6)])
    x = x0
    for T in (20.0, 100.0, 500.0, 3000.0):
        r = minimize(lambda th: rho_wf_superprincipal(th, T), x, method="L-BFGS-B", options={"maxiter": 200, "maxfun": 30000})
        x = r.x
    val = rho_wf_superprincipal(x)
    if val < best[0]:
        best = (val, x.copy())
OUT["H1_wf_superprincipal_min_sup_rho(claim>=2)"] = best[0]
OUT["H1_best_params(e0,e1 scaled)"] = [float(np.exp(best[1][0]) * 0.1), float(np.exp(best[1][1]) * 0.1)] + [float(v) for v in best[1][2:]]
# a hand-made instance: V = pq/L(p)^0.3 : sup rho ?
OUT["H1_pq_over_L(p)^0.3_(both ends)"] = rho_wf_superprincipal(np.array([np.log(3.0), np.log(3.0)] + [0.0] * 6))

# ---------------------------------------------------------------- H2  (needs script 04 output)
p4 = os.path.join(here, "results", "04_general_profiles.json")
H2 = {}
if os.path.exists(p4):
    D = json.load(open(p4))["A_profiles"]
    # do NOT exec script 04 (it would rerun the whole study): re-implement kappa locally for the profiles used
    from scipy.special import ndtri
    from scipy.stats import norm
    def kap_nonsym(x): return 1.0 / (1 + 0.5 * expit(x)) ** 2
    def kap_osc(x): return 1.0 / (1.5 + 0.5 * np.sin(x)) ** 2
    def kap_gauss(x):
        p, q = expit(x), expit(-x)
        return (p * q) ** 2 / norm.pdf(ndtri(min(p, q))) ** 2
    for name, kap in (("nonsym_HH", kap_nonsym), ("osc_HH", kap_osc), ("gauss", kap_gauss)):
        rec = D[name]["cone_widths_at_fractions_of_bstar"]["0.5"]
        bs = D[name]["beta_star_bracket"][0]
        b = 0.5 * bs
        yL, yR = rec["yL"], rec["yR"]
        def integrate(y0, X=45.0):
            def rhs(x, u):
                return [u[1], (1 - 2 * expit(x)) * u[1] - b * kap(x) * u[0]]
            out = {}
            for sgn in (+1, -1):
                f = lambda t, u: [sgn * v for v in rhs(sgn * t, u)]
                s = solve_ivp(f, [0, X], [1.0, y0], method="LSODA", rtol=1e-11, atol=1e-30)
                out["V(%+d*45)" % sgn] = float(s.y[0, -1]) if s.status == 0 else None
                out["min_V_on_path_%+d" % sgn] = float(np.min(s.y[0])) if s.status == 0 else None
            return out
        span = yL - yR
        H2[name] = {"b": b, "yR": yR, "yL": yL,
                    "inside_cone": {lab: integrate(yR + fr * span) for lab, fr in (("yR+0.01w", 0.01), ("mid", 0.5), ("yL-0.01w", 0.99))},
                    "outside_cone_below_yR": integrate(yR - 0.05), "outside_cone_above_yL": integrate(yL + 0.05)}
OUT["H2_positive_cone_solutions_vanish_at_both_ends_(Hardy profiles)"] = H2

# ---------------------------------------------------------------- H3  most exciting game, psi^(1+d)
mp.mp.dps = 40
def psi(y):
    th = mp.pi * y
    return (2 / mp.pi) * mp.sqrt(mp.sin(th)) * (mp.ellipk(mp.sin(th / 2) ** 2) + mp.ellipk(mp.cos(th / 2) ** 2))
G2 = lambda y: (mp.sin(mp.pi * y) / mp.pi) ** 2
H3 = []
for d in (mp.mpf("0.1"), mp.mpf("0.02")):
    Vd = lambda y, d=d: psi(y) ** (1 + d)
    worst = mp.mpf(0)
    for y in [mp.mpf(s) for s in ("1e-6", "1e-3", "0.05", "0.3", "0.5", "0.8", "0.999")]:
        r = -G2(y) * mp.diff(Vd, y, 2) / Vd(y)
        worst = max(worst, r)
    # Energy finiteness cannot be seen from partial sums (they converge like eps^d ln^(2+2d): for d=0.1 the remainder is still ~700 at eps=1e-16).
    # Instead test the ASYMPTOTIC FORM  V'^2 ~ C p^(d-1) ln(1/p)^(2+2d)  (integrable at 0 for every d>0):  r(p) = V'^2 p^(1-d) / ln(1/p)^(2+2d) -> const.
    mp.mp.dps = 150
    dV = lambda y, d=d: mp.diff(Vd, y, 1)
    en = []
    for e_ in (6, 12, 24, 48):
        y = mp.mpf(10) ** (-e_)
        en.append(mp.nstr(dV(y) ** 2 * y ** (1 - d) / mp.log(1 / y) ** (2 + 2 * d), 8))
    mp.mp.dps = 40
    H3.append({"d": mp.nstr(d, 3), "max_rho_on_points": mp.nstr(worst, 8), "bound (1+d)/4": mp.nstr((1 + d) / 4, 8), "r(p)=V'^2 p^(1-d)/ln^(2+2d)(1/p) at p=1e-6,1e-12,1e-24,1e-48": en})
OUT["H3_sine_profile_psi^(1+d)"] = H3

# ---------------------------------------------------------------- H4  K=3 WF random concave pools
p1, p2, p3 = sp.symbols("p1 p2 p3")
rng = np.random.default_rng(31415)
Amat = sp.Matrix(3, 3, lambda i, j: ((p1, p2, p3)[i] if i == j else 0) - (p1, p2, p3)[i] * (p1, p2, p3)[j])
P3 = (p1, p2, p3)
rows = []
tested = 0
while tested < 40:
    c12, c13, c23 = rng.uniform(0.3, 1.5, 3)
    e1, e2, e3 = rng.normal(0, 0.3, 3)
    V = (c12 * p1 * p2 + c13 * p1 * p3 + c23 * p2 * p3 + e1 * p1 * p2 * p3 + e2 * p1 * p2 * (p1 - p2) ** 2 + e3 * p2 * p3 * (p2 - p3) ** 2)
    H = sp.hessian(V, P3)
    trAH = sum(Amat[i, j] * H[i, j] for i in range(3) for j in range(3))
    fV = sp.lambdify(P3, V, "numpy"); fR = sp.lambdify(P3, -trAH, "numpy"); fH = sp.lambdify(P3, H, "numpy")
    # grid on the closed simplex
    g = np.linspace(0, 1, 41)
    concave, rho, nonneg = True, -np.inf, True
    Pm = np.eye(3) - np.ones((3, 3)) / 3
    for a in g:
        for b in g:
            if a + b > 1 + 1e-12: continue
            c = max(0.0, 1 - a - b)
            Hn = np.array(fH(a, b, c), dtype=float)
            ev = np.linalg.eigvalsh(Pm @ Hn @ Pm)
            if ev.max() > 1e-9: concave = False
            v = fV(a, b, c)
            if v < -1e-12: nonneg = False
            if v > 1e-6:
                rho = max(rho, fR(a, b, c) / v)
    if concave and nonneg:
        tested += 1
        rows.append(float(rho))
OUT["H4_K3_WF_random_concave_pools_sup_rho_min/median/max(claim>=2)"] = [float(np.min(rows)), float(np.median(rows)), float(np.max(rows))]
OUT["H4_n_concave_pools_tested"] = len(rows)

# ---------------------------------------------------------------- H4b  the 'equality iff' clause FAILS for K=3 (rho = 2 attained by NON-uniform concave pools)
# V = 1 - sum p_i^2 - eps p1 p2 p3:  -tr(A Hess V) = 2 V - 4 eps p1p2p3 <= 2V  (since -tr(A Hess h) = 6h),  so rho(V) <= 2, and rho >= 2 from the edges.
hh = p1 * p2 * p3
H4b = []
for eps in (0.2, 0.5, 1.0):
    Vb = 1 - (p1 ** 2 + p2 ** 2 + p3 ** 2) - eps * hh
    Hb = sp.hessian(Vb, P3)
    trb = sum(Amat[i, j] * Hb[i, j] for i in range(3) for j in range(3))
    fVb = sp.lambdify(P3, Vb, "numpy"); fRb = sp.lambdify(P3, -trb, "numpy"); fHb = sp.lambdify(P3, Hb, "numpy")
    concave, rho_all, rho_int, nonneg = True, -np.inf, -np.inf, True
    Pm = np.eye(3) - np.ones((3, 3)) / 3
    for a in np.linspace(0, 1, 61):
        for b in np.linspace(0, 1, 61):
            if a + b > 1 + 1e-12: continue
            c = max(0.0, 1 - a - b)
            ev = np.linalg.eigvalsh(Pm @ np.array(fHb(a, b, c), dtype=float) @ Pm)
            if ev.max() > 1e-9: concave = False
            v = fVb(a, b, c)
            if v < -1e-12: nonneg = False
            if v > 1e-6:
                r = fRb(a, b, c) / v
                rho_all = max(rho_all, r)
                if min(a, b, c) > 1e-3: rho_int = max(rho_int, r)
    H4b.append({"eps": eps, "concave_on_grid": concave, "V_nonneg": nonneg, "sup_rho_over_closed_simplex": float(rho_all), "sup_rho_over_interior_points(min p_i>1e-3)": float(rho_int)})
OUT["H4b_K3_nonuniform_concave_pools_with_rho_equal_2"] = H4b

# ---------------------------------------------------------------- H5  discrete Dirichlet spectrum of  -tr(A Hess .)  on the K=3 simplex
# Independent numerical check of the number that Theorem K3' relies on qualitatively: the Dirichlet problem -tr(A Hess U) = b U, U=0 on the boundary,
# has NO solution for b < 6 (ground state h = p1 p2 p3, b = 6).  Discretisation: barycentric lattice p = k/N, tr(A Hess U) = sum_{i<j} p_i p_j d^2_{ij} U,
# d^2_{ij} = second difference along e_i - e_j with step 1/N (all three edge directions are lattice directions).
H5 = {}
for N in (24, 40, 60):
    idx = {}
    nodes = []
    for k1 in range(1, N):
        for k2 in range(1, N - k1):
            k3 = N - k1 - k2
            if k3 >= 1:
                idx[(k1, k2, k3)] = len(nodes); nodes.append((k1, k2, k3))
    n = len(nodes)
    M = np.zeros((n, n))
    h2 = (1.0 / N) ** 2
    for (k1, k2, k3), r in idx.items():
        k = (k1, k2, k3)
        p = [k1 / N, k2 / N, k3 / N]
        for i in range(3):
            for j in range(i + 1, 3):
                w = p[i] * p[j] / h2
                up = list(k); up[i] += 1; up[j] -= 1
                dn = list(k); dn[i] -= 1; dn[j] += 1
                # -tr(A Hess U) = - sum w (U(up) - 2U + U(dn)); boundary neighbours have U = 0
                M[r, r] += 2 * w
                for nb in (tuple(up), tuple(dn)):
                    if nb in idx:
                        M[r, idx[nb]] -= w
    ev = np.linalg.eigvals(M)
    ev = np.sort(ev.real)
    H5["N=%d" % N] = {"n_interior_nodes": n, "smallest_5_eigenvalues": [float(v) for v in ev[:5]]}
    print("N", N, H5["N=%d" % N], flush=True)
OUT["H5_K3_discrete_dirichlet_spectrum(claim: smallest = 6, b=2 not an eigenvalue)"] = H5

with open(os.path.join(here, "results", "07_adv2_hunt.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
