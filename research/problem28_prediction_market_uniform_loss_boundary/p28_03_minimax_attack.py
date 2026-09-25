"""Problem 28, script 03: numerical ATTACK on the minimax statements (T2, T3, T4).

Goal is refutation: try to find V in the stated admissible class with sup_p(-G^2 V''/V) BELOW the claimed bound.
  A. logistic G=p(1-p) in logit coordinates x=log(p/(1-p)).  With U=cosh(x/2) V one has (checked below against
     direct differentiation in p)  rho(V) = 1/4 - inf_x U''/U.  Classes by tail slope of g=log U:
        all    : g'(+inf) in (-1/2,1/2), g'(-inf) in (-1/2,1/2)            (V in C[0,1], V(0)=V(1)=0)
        dom    : U bounded  (g'(+inf)<=0<=g'(-inf))                        (V <= C sqrt(p(1-p)))
        energy : U -> 0 exponentially (g'(+inf)<0<g'(-inf))                (V in H^1_0)
     Claims: inf over all = 0 (not attained); min over dom = 1/4 (attained at U=const); over energy >= 1/4.
  B. Gaussian score in z=Phi^-1(p): G^2 V'' = V_zz + z V_z.  Energy class needs V decaying like exp(-c z^2/2), c>1/2.
     Claim: rho >= 1 in the energy class (min 1 attained at c=1, V=phi(z)).  Explicit competitor V=(1+z^2)^(-b/2)
     in the printed class has rho = b.
  C. Wright-Fisher G^2=p(1-p) (regular ends): claim rho(V) >= 2 for ALL V in the printed class, equality iff V ~ p(1-p).
Seeds fixed; nothing here is used to derive a claim.
Run through runpy.ps1.
"""
import json, os
import numpy as np
from scipy.optimize import minimize
import mpmath as mp

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}

# ---------------------------------------------------------------------------------------------- A. logistic
X = np.linspace(-70, 70, 7001)
XJ = np.linspace(-10, 10, 11)
H = 2.0

def gprime(params, cls):
    c = params[:11]
    u1, u2 = params[11], params[12]
    if cls == "all":
        sp_, sm = 0.5 * np.tanh(u1), -0.5 * np.tanh(u2)            # g'(+inf) in (-1/2,1/2), g'(-inf)=sm in (-1/2,1/2)
    elif cls == "dom":
        sp_, sm = -np.exp(u1) * 0.0 - (u1 ** 2), (u2 ** 2)       # <=0 and >=0 (allow exactly 0)
    else:  # energy
        sp_, sm = -np.exp(u1), np.exp(u2)
    S = 0.5 * (1 + np.tanh(X / 2))
    gp = sm + (sp_ - sm) * S
    gpp = (sp_ - sm) * 0.25 / np.cosh(X / 2) ** 2
    for cj, xj in zip(c, XJ):
        e = np.exp(-(X - xj) ** 2 / (2 * H ** 2))
        gp = gp + cj * e
        gpp = gpp + cj * e * (-(X - xj) / H ** 2)
    return gp, gpp

def softsup(vals, T):
    m = np.max(vals)
    return m + np.log(np.sum(np.exp(T * (vals - m)))) / T

def rho_logistic(params, cls, T=None):
    gp, gpp = gprime(params, cls)
    vals = 0.25 - (gpp + gp ** 2)
    return float(np.max(vals)) if T is None else float(softsup(vals, T))

def anneal(fun, x0, Ts=(30.0, 150.0, 800.0, 4000.0), maxiter=250):
    x = x0
    for T in Ts:
        r = minimize(lambda pr: fun(pr, T), x, method="L-BFGS-B", options={"maxiter": maxiter, "maxfun": 40000})
        x = r.x
    return x, float(fun(x, None))

def run_class(cls, nstart, seed):
    rng = np.random.default_rng(seed)
    best = (np.inf, None)
    for _ in range(nstart):
        x0 = np.concatenate([rng.normal(0, 0.15, 11), rng.normal(0, 1.0, 2)])
        if cls == "energy":
            x0[11:] = rng.normal(-2.0, 0.7, 2)
        xb, fb = anneal(lambda pr, T: rho_logistic(pr, cls, T), x0)
        if fb < best[0]:
            best = (fb, xb.copy())
    return best

A = {}
for cls, ns, sd in (("all", 10, 101), ("dom", 10, 202), ("energy", 10, 303)):
    val, par = run_class(cls, ns, sd)
    gp, gpp = gprime(par, cls)
    A[cls] = {"best_rho_found": val, "tail_slopes(+inf,-inf)": [float(gp[-1]), float(gp[0])], "n_restarts": ns, "seed": sd}
OUT["A_logistic_search"] = A

# identity check rho(V)=1/4 - inf U''/U against direct differentiation in p (mpmath, independent of x-coordinates)
mp.mp.dps = 50
rng = np.random.default_rng(7)
chk = []
for _ in range(3):
    a0, a1, a2 = [mp.mpf(float(v)) for v in rng.normal(0, 0.3, 3)]
    g = lambda x: a0 + a1 * mp.sin(x / 3) + a2 * mp.tanh(x)      # log U (arbitrary smooth), U = e^g
    Vp = lambda pp: mp.exp(g(mp.log(pp / (1 - pp)))) / mp.cosh(mp.log(pp / (1 - pp)) / 2)
    for pp in (mp.mpf("0.13"), mp.mpf("0.5"), mp.mpf("0.81")):
        x = mp.log(pp / (1 - pp))
        lhs = -(pp * (1 - pp)) ** 2 * mp.diff(Vp, pp, 2) / Vp(pp)
        gx1, gx2 = mp.diff(g, x, 1), mp.diff(g, x, 2)
        rhs = mp.mpf(1) / 4 - (gx2 + gx1 ** 2)
        chk.append(mp.nstr(abs(lhs - rhs), 5))
OUT["A_identity_rho_eq_quarter_minus_Upp_over_U_max_abs_error"] = max(float(v) for v in chk)

# explicit sequences: V_s=(pq)^s, rho=s/2 (s>=1/2), rho=s(1-s) (s<=1/2); check on a grid in x
def rho_power(s):
    p = 1 / (1 + np.exp(-X[(X > -40) & (X < 40)]))
    q = 1 - p
    return float(np.max(s * (1 - s) + 2 * s * (2 * s - 1) * p * q))
OUT["A_power_family_rho(s)_grid_sup"] = {str(s): rho_power(s) for s in (0.05, 0.3, 0.45, 0.5, 0.505, 0.55, 0.75)}
OUT["A_power_family_formula"] = {str(s): (s / 2 if s >= 0.5 else s * (1 - s)) for s in (0.05, 0.3, 0.45, 0.5, 0.505, 0.55, 0.75)}

# ---------------------------------------------------------------------------------------------- B. Gaussian score
Z = np.linspace(-14, 14, 11201)
ZJ = np.linspace(-6, 6, 13)

def rho_gauss_energy(params, T=None):
    c = 0.5 + np.exp(params[13])          # tail curvature c > 1/2  (energy class); g = -c z^2/2 + bumps
    a = params[:13]
    g1 = -c * Z
    g2 = -c * np.ones_like(Z)
    for aj, zj in zip(a, ZJ):
        e = np.exp(-(Z - zj) ** 2 / 2)
        g1 = g1 + aj * (-(Z - zj)) * e
        g2 = g2 + aj * ((Z - zj) ** 2 - 1) * e
    vals = -(g2 + g1 ** 2 + Z * g1)
    return float(np.max(vals)) if T is None else float(softsup(vals, T))

rng = np.random.default_rng(404)
bestB = (np.inf, None)
for _ in range(10):
    x0 = np.concatenate([rng.normal(0, 0.1, 13), [rng.normal(-0.3, 0.5)]])
    xb, fb = anneal(rho_gauss_energy, x0)
    if fb < bestB[0]:
        bestB = (fb, xb.copy())
OUT["B_gauss_energy_search_best_rho"] = bestB[0]
OUT["B_gauss_energy_search_best_c"] = float(0.5 + np.exp(bestB[1][13]))
# ground state check and explicit slow-decay competitor V=(1+z^2)^(-b/2)
zz = Z
OUT["B_ground_state_phi_rho"] = float(np.max(-((-1.0) + zz ** 2 + zz * (-zz))))
comp = {}
for b in (0.5, 0.1, 0.01):
    g1 = -b * zz / (1 + zz ** 2)
    g2 = -b * (1 - zz ** 2) / (1 + zz ** 2) ** 2
    comp[str(b)] = float(np.max(-(g2 + g1 ** 2 + zz * g1)))
OUT["B_competitor_(1+z^2)^(-b/2)_rho"] = comp

# ---------------------------------------------------------------------------------------------- C. Wright-Fisher (regular ends)
P = np.concatenate([np.linspace(1e-9, 1e-3, 500), np.linspace(1e-3, 1 - 1e-3, 8000), 1 - np.linspace(1e-3, 1e-9, 500)])
def cheb_h(coefs, pp):
    t = 2 * pp - 1
    h = np.zeros_like(pp); h1 = np.zeros_like(pp); h2 = np.zeros_like(pp)
    for j, cj in enumerate(coefs):
        # T_j(t) and derivatives w.r.t. p (chain factor 2)
        Tj = np.cos(j * np.arccos(np.clip(t, -1, 1)))
        h += cj * Tj
    return h

def rho_wf_smooth(coefs, T=None):
    # V = p q exp(h),  h = sum c_j T_j(2p-1);  rho = sup [2 - 2(1-2p)h' - pq(h''+h'^2)]
    t = 2 * P - 1
    # derivatives of Chebyshev via numpy polynomial
    from numpy.polynomial import chebyshev as C
    h1 = 2 * C.chebval(t, C.chebder(coefs, 1))
    h2 = 4 * C.chebval(t, C.chebder(coefs, 2)) if len(coefs) > 2 else np.zeros_like(P)
    val = 2 - 2 * (1 - 2 * P) * h1 - P * (1 - P) * (h2 + h1 ** 2)
    return float(np.max(val)) if T is None else float(softsup(val, T))

rng = np.random.default_rng(505)
bestC = (np.inf, None)
for _ in range(12):
    x0 = rng.normal(0, 0.4, 7)
    xb, fb = anneal(rho_wf_smooth, x0)
    if fb < bestC[0]:
        bestC = (fb, xb.copy())
OUT["C_wf_search_best_rho(claim>=2)"] = bestC[0]
OUT["C_wf_best_h_coefs"] = [float(v) for v in bestC[1]]
# other endpoint exponents: V=(pq)^a (a=1.5,2,3), and V = p q (1 + eps sin(k p)) wild perturbations
def rho_num(Vfun, pp):
    mp.mp.dps = 40
    vals = []
    for y in pp:
        y = mp.mpf(float(y))
        vals.append(-y * (1 - y) * mp.diff(Vfun, y, 2) / Vfun(y))
    return float(max(vals))
pp_test = np.linspace(0.002, 0.998, 200)
wild = {}
for name, Vf in {
    "(pq)^1.5": lambda y: (y * (1 - y)) ** mp.mpf("1.5"),
    "(pq)^2": lambda y: (y * (1 - y)) ** 2,
    "pq(1+0.2 sin(15p))": lambda y: y * (1 - y) * (1 + mp.mpf("0.2") * mp.sin(15 * y)),
    "pq(1+0.05 sin(60p))": lambda y: y * (1 - y) * (1 + mp.mpf("0.05") * mp.sin(60 * y)),
    "p(1-p)^2": lambda y: y * (1 - y) ** 2,
    "sin(pi p)": lambda y: mp.sin(mp.pi * y),
}.items():
    wild[name] = rho_num(Vf, pp_test)
OUT["C_wf_wild_competitors_sup_rho_on_grid(claim>=2)"] = wild

with open(os.path.join(here, "results", "03_minimax_attack.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
