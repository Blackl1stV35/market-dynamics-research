"""Problem 28, ADVERSARIAL ROUND 1 (fresh notation, fresh code): variational / finite-element cross-check.

Nothing here imports or reuses scripts 01-05.  Different method, different coordinates:
  Rayleigh quotient in the logit variable x (p = 1/(1+e^-x), pq = p(1-p)):
      R[f] = int f_x^2 /(pq) dx  /  int kappa f^2 /(pq) dx ,   kappa = (pq)^2 / G^2 ,
  which is  int f_p^2 dp / int f^2/G^2 dp  after dp = pq dx.   P1 finite elements on a uniform x-grid,
  lumped mass, Dirichlet f(+-X)=0, smallest generalised eigenvalue by eigh_tridiagonal.
Claims cross-checked:
  (1) b*(X) := lambda_1^Dirichlet(-X,X) equals the Riccati-shooting bracket of script 04 (independent algorithm).
  (2) logistic: lambda_1(X) = 1/4 + pi^2/(4 X^2) exactly (Dirichlet U''=(1/4-b)U, U=cosh(x/2) V):  b*=1/4 approached, never attained.
  (3) Gaussian score: Rayleigh problem = harmonic oscillator, spectrum b_n = n+1 (n=0,1,..): b*=1 IS attained, V=e^{-z^2/2}.
  (4) Wright-Fisher: lambda_1 = 2 ; absorbed BM: pi^2  (regular ends, attained).
  (5) Energy of the truncated logistic ground state  psi*chi_L : Rayleigh -> 1/4 from above (T3: inf not attained).
Run through runpy.ps1.
"""
import json, os
import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.special import expit, ndtri
from scipy.stats import norm

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}

# Profiles: (left end type, right end type, w(p,q) = 1/G^2), H = Hardy-type end (int p w = inf), R = regular end (int p w < inf).
# END-ADAPTED COORDINATE (the first version of this script used the logit coordinate for every profile; that is ill-conditioned when an end is regular:
# stiffness entries ~1e19 against mass weights ~1, so the smallest eigenvalue was lost in round-off and came out NEGATIVE for abs_BM, WF, mixed_*.
# Those numbers were caught by a sanity check (Rayleigh quotients cannot be negative) and discarded).
#   (H,H): x = logit p, dp = pq dx;   (H,R): t = ln p, dp = p dt, grid up to t=0 (p=1, Dirichlet);   (R,R): t = p.
def _pdf(z): return np.exp(-z * z / 2) / np.sqrt(2 * np.pi)
PROFILES = {
    "abs_BM": ("R", "R", lambda p, q, x: np.ones_like(p)),
    "WF": ("R", "R", lambda p, q, x: 1.0 / (p * q)),
    "logistic": ("H", "H", lambda p, q, x: 1.0 / (p * q) ** 2),
    "gauss": ("H", "H", lambda p, q, x: 1.0 / _pdf(ndtri(np.minimum(p, q))) ** 2),
    "sine": ("H", "H", lambda p, q, x: np.pi ** 2 / np.sin(np.pi * np.minimum(p, q)) ** 2),
    "mixed_edge": ("H", "R", lambda p, q, x: 1.0 / (p * p * q)),
    "mixed_attained": ("H", "R", lambda p, q, x: 1.0 / p ** 2 + 20.0 / (p * q)),
    "nonsym_HH": ("H", "H", lambda p, q, x: 1.0 / (p * q * (1 + 0.5 * p)) ** 2),
    "osc_HH": ("H", "H", lambda p, q, x: 1.0 / (p * q * (1.5 + 0.5 * np.sin(x))) ** 2),
}

def lam_min(name, X, h, k=1):
    ltype, rtype, wfun = PROFILES[name]
    if (ltype, rtype) == ("H", "H"):
        t = np.arange(-X, X + h / 2, h); x = t
        p, q = expit(t), expit(-t); m = lambda pp, qq: pp * qq
    elif (ltype, rtype) == ("H", "R"):
        t = np.arange(-X, 0.0 + h / 2, h); x = np.log(np.maximum(np.exp(t), 1e-300))
        p = np.exp(t); q = -np.expm1(t); m = lambda pp, qq: pp
        q[-1] = 0.0                                           # node t=0 is p=1 (Dirichlet, not used as interior)
    else:
        n_el = int(round(1.0 / h)); t = np.linspace(0.0, 1.0, n_el + 1); x = t
        p = t; q = 1 - t; h = t[1] - t[0]; m = lambda pp, qq: np.ones_like(pp)
    n = len(t)
    tm = 0.5 * (t[:-1] + t[1:])
    if (ltype, rtype) == ("H", "H"):
        pm, qm = expit(tm), expit(-tm)
    elif (ltype, rtype) == ("H", "R"):
        pm, qm = np.exp(tm), -np.expm1(tm)
    else:
        pm, qm = tm, 1 - tm
    c = 1.0 / m(pm, qm)                                       # stiffness coefficient 1/m at element midpoints
    diag_K = (c[:-1] + c[1:]) / h
    off_K = -c[1:-1] / h
    pi_, qi_ = p[1:-1], q[1:-1]
    D = wfun(pi_, qi_, x[1:-1]) * m(pi_, qi_) * h             # lumped mass  w m h  at interior nodes
    Dm = 1.0 / np.sqrt(D)
    d = diag_K * Dm * Dm
    e = off_K * Dm[:-1] * Dm[1:]
    w, v = eigh_tridiagonal(d, e, select="i", select_range=(0, k - 1))
    return w, x[1:-1], v * Dm[:, None]

# ---------------------------------------------------------------- (2) logistic exact formula
rows = []
for X in (10.0, 20.0, 45.0):
    for h in (0.05, 0.025):
        w, _, _ = lam_min("logistic", X, h)
        rows.append({"X": X, "h": h, "lambda1": float(w[0]), "formula 1/4+pi^2/(4X^2)": 0.25 + np.pi ** 2 / (4 * X ** 2)})
OUT["logistic_lambda1_vs_formula"] = rows

# ---------------------------------------------------------------- (1)/(4) all profiles at X=45 (same X as the Riccati run)
tab = {}
for name in list(PROFILES):
    vals = []
    reg = PROFILES[name][:2] == ("R", "R")
    for h in ((1 / 400, 1 / 800) if reg else (0.05, 0.025)):
        w, _, _ = lam_min(name, 45.0, h)
        vals.append(float(w[0]))
    # X-dependence: lambda_1(X) for X=30,45,60 (attained cases converge fast, edge cases like 1/X^2)
    byX = {}
    for X in (30.0, 45.0, 60.0):
        w, _, _ = lam_min(name, X, 1 / 400 if reg else 0.05)
        byX[str(X)] = float(w[0])
    tab[name] = {"lambda1_X45_h0.05_h0.025": vals, "lambda1_by_X(h=0.05)": byX}
OUT["lambda1_profiles"] = tab
for nm, rec in tab.items():
    assert all(v > 0 for v in rec['lambda1_X45_h0.05_h0.025']), ('negative Rayleigh eigenvalue => round-off failure', nm, rec)

# ---------------------------------------------------------------- (3) Gaussian score: spectrum n+1 and eigenfunction
w, xs, vecs = lam_min("gauss", 14.0, 0.02, k=6)
OUT["gauss_first6_eigenvalues(X=14 in logit units)"] = [float(t) for t in w]
# eigenfunction of the lowest mode expressed in z=Phi^-1(p): compare with exp(-z^2/2)
p = expit(xs)
z = ndtri(p)
f0 = np.abs(vecs[:, 0])
f0 = f0 / f0.max()
ref = np.exp(-z ** 2 / 2)
OUT["gauss_ground_state_max_abs_diff_to_exp(-z^2/2)"] = float(np.max(np.abs(f0 - ref)))

# ---------------------------------------------------------------- (5) truncated ground state of the logistic profile
# psi = sqrt(pq); f = psi * chi_L with chi_L(x)=cos(pi x /(2L)) on |x|<L (a Dirichlet-admissible cutoff); energy quotient
def rayleigh_trunc(L):
    x = np.linspace(-L, L, 400001)
    pq = expit(x) * expit(-x)
    f = np.sqrt(pq) * np.cos(np.pi * x / (2 * L))
    fx = np.gradient(f, x)
    num = np.trapezoid(fx ** 2 / pq, x)
    den = np.trapezoid(f ** 2 / pq, x)          # kappa=1
    return num / den
OUT["logistic_truncated_ground_state_rayleigh(L)"] = {str(L): float(rayleigh_trunc(L)) for L in (5, 10, 20, 40, 80)}
OUT["logistic_truncated_prediction 1/4+pi^2/(4L^2)"] = {str(L): 0.25 + np.pi ** 2 / (4 * L ** 2) for L in (5, 10, 20, 40, 80)}

with open(os.path.join(here, "results", "06_adv1_fem_variational.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print(json.dumps(OUT, indent=1, default=str))
