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

def kappa(name, x):
    p, q = expit(x), expit(-x)
    if name == "logistic": return np.ones_like(x)
    if name == "WF": return p * q
    if name == "abs_BM": return (p * q) ** 2
    if name == "gauss":
        m = np.minimum(p, q)
        return (p * q) ** 2 / norm.pdf(ndtri(m)) ** 2
    if name == "sine":
        m = np.minimum(p, q)
        return (p * q) ** 2 * np.pi ** 2 / np.sin(np.pi * m) ** 2
    if name == "mixed_edge": return q
    if name == "mixed_attained": return q * q + 20 * p * q
    if name == "nonsym_HH": return 1.0 / (1 + 0.5 * p) ** 2
    if name == "osc_HH": return 1.0 / (1.5 + 0.5 * np.sin(x)) ** 2
    raise ValueError(name)

def lam_min(name, X, h, k=1):
    x = np.arange(-X, X + h / 2, h)
    n = len(x)
    xm = 0.5 * (x[:-1] + x[1:])                       # element midpoints
    c = 1.0 / (expit(xm) * expit(-xm))               # stiffness coefficient 1/(pq)
    # interior nodes 1..n-2 (Dirichlet ends)
    diag_K = (c[:-1] + c[1:]) / h
    off_K = -c[1:-1] / h
    Mw = kappa(name, x) / (expit(x) * expit(-x))     # lumped mass weight kappa/(pq)
    D = Mw[1:-1] * h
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
for name in ["abs_BM", "WF", "logistic", "gauss", "sine", "mixed_edge", "mixed_attained", "nonsym_HH", "osc_HH"]:
    vals = []
    for h in (0.05, 0.025):
        w, _, _ = lam_min(name, 45.0, h)
        vals.append(float(w[0]))
    # X-dependence: lambda_1(X) for X=30,45,60 (attained cases converge fast, edge cases like 1/X^2)
    byX = {}
    for X in (30.0, 45.0, 60.0):
        w, _, _ = lam_min(name, X, 0.05)
        byX[str(X)] = float(w[0])
    tab[name] = {"lambda1_X45_h0.05_h0.025": vals, "lambda1_by_X(h=0.05)": byX}
OUT["lambda1_profiles"] = tab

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
