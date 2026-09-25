"""Problem 28, script 04: numerical test of the classification theorem T1 on several volatility profiles.

Method (independent of all closed forms): logit coordinate x, p=sigma(x).  With kappa(p)=(pq)^2/G^2 the ODE
G^2 V_pp + b V = 0 becomes  V_xx - (1-2p) V_x + b*kappa*V = 0, Riccati  y=V_x/V:  y' = -y^2 + (1-2p) y - b*kappa.
A solution stays positive on (-X,X) iff its Riccati y does not blow up.  Survivors going LEFT are y0 <= yL(b), going
RIGHT y0 >= yR(b).  A positive solution on (-X,X) exists iff yR <= yL; the positive cone is y0 in [yR,yL];
b*(X) = sup{b : yL(b) >= yR(b)}  (X finite => b*(X) >= b*, error small unless the endpoint is Hardy-critical).
Claims tested:  b* values; cone width yL-yR >0 for b<b* (2-dim cone) and ~0 at attained b*; every positive solution
vanishes at a Hardy end (Lemma 1a) while at a regular end only ONE solution does (Lemma 1b).
Part B integrates V itself in s=log p to test Lemma 1 directly.
Run through runpy.ps1 (about 3-6 minutes).
"""
import json, os, sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import ndtri, expit
from scipy.stats import norm

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}

XG = np.linspace(-60.0, 60.0, 120001)        # kappa is tabulated once (vectorised) and interpolated: scalar scipy calls were 20x slower

def kappa_table(name):
    x = XG
    p, q = expit(x), expit(-x)
    if name == "logistic": return np.ones_like(x)
    if name == "WF": return p * q
    if name == "abs_BM": return (p * q) ** 2
    if name == "gauss":
        z = ndtri(np.minimum(p, q))
        return (p * q) ** 2 / (np.exp(-z * z) / (2 * np.pi))
    if name == "sine":
        return (p * q) ** 2 * np.pi ** 2 / np.sin(np.pi * np.minimum(p, q)) ** 2
    if name == "mixed_edge": return q                      # w = 1/(p^2 q)
    if name == "mixed_attained": return q * q + 20 * p * q  # w = 1/p^2 + 20/(p q)
    if name == "nonsym_HH": return 1.0 / (1 + 0.5 * p) ** 2  # G = p q (1+0.5p)
    if name == "osc_HH": return 1.0 / (1.5 + 0.5 * np.sin(x)) ** 2  # G = p q (1.5+0.5 sin x)
    raise ValueError(name)

def kappa_fun(name):
    tab = kappa_table(name)
    return lambda x: float(np.interp(x, XG, tab))

BLOW = 1e6
def survive(kap, b, y0, direction, X):
    """integrate Riccati from x=0 towards +X (direction=+1) or -X (-1); True if no blow-up."""
    sgn = direction
    def rhs(t, y):                      # t runs 0..X, x = sgn*t
        x = sgn * t
        p = expit(x)
        return [sgn * (-y[0] ** 2 + (1 - 2 * p) * y[0] - b * kap(x))]
    def ev(t, y):
        return BLOW - abs(y[0])
    ev.terminal = True
    sol = solve_ivp(rhs, [0, X], [y0], method="LSODA", rtol=1e-10, atol=1e-12, events=ev)
    return sol.status == 0

def threshold(kap, b, direction, X):
    """left: sup of surviving y0 ; right: inf of surviving y0 ; returns None if no y0 in [-40,40] survives."""
    lo, hi = -40.0, 40.0
    if direction < 0:      # survivors are y0 <= yL
        if not survive(kap, b, lo, -1, X):
            return None
        for _ in range(46):
            mid = 0.5 * (lo + hi)
            if survive(kap, b, mid, -1, X): lo = mid
            else: hi = mid
        return lo
    else:                  # survivors are y0 >= yR
        if not survive(kap, b, hi, +1, X):
            return None
        for _ in range(46):
            mid = 0.5 * (lo + hi)
            if survive(kap, b, mid, +1, X): hi = mid
            else: lo = mid
        return hi

def cone(kap, b, X):
    yL = threshold(kap, b, -1, X)
    yR = threshold(kap, b, +1, X)
    if yL is None or yR is None:
        return None, None, -np.inf
    return yL, yR, yL - yR

def bstar(kap, X, blo=1e-4, bhi=12.0):
    lo, hi = blo, bhi
    for _ in range(21):
        mid = 0.5 * (lo + hi)
        _, _, f = cone(kap, mid, X)
        if f >= 0: lo = mid
        else: hi = mid
    return lo, hi

profiles = ["abs_BM", "WF", "logistic", "gauss", "sine", "mixed_edge", "mixed_attained", "nonsym_HH", "osc_HH"]
known = {"abs_BM": np.pi ** 2, "WF": 2.0, "logistic": 0.25, "gauss": 1.0, "sine": 0.25}
XS = {"abs_BM": 45, "WF": 45, "logistic": 45, "gauss": 45, "sine": 45, "mixed_edge": 45, "mixed_attained": 45, "nonsym_HH": 45, "osc_HH": 45}
rows = {}
for name in profiles:
    kap = kappa_fun(name)
    X = XS[name]
    blo, bhi = bstar(kap, X)
    bs = blo
    r = {"X": X, "beta_star_bracket": [blo, bhi], "known_or_expected": known.get(name)}
    widths = {}
    for frac in (0.5, 0.9, 0.99):
        yL, yR, f = cone(kap, frac * bs, X)
        widths[str(frac)] = {"yL": yL, "yR": yR, "width": f}
    r["cone_widths_at_fractions_of_bstar"] = widths
    rows[name] = r
    print(name, r["beta_star_bracket"], r["known_or_expected"], {k: (v["width"]) for k, v in widths.items()}, flush=True)
OUT["A_profiles"] = rows

# ---------------------------------------------------------------------------------- Part B: Lemma 1 (endpoint dichotomy)
# integrate V_ss = V_s - b (p^2 w) V  in s = log p  (p -> 0), w chosen with known integrability of p*w
def lemma1_case(name, pw2, b, s0=-2.0, s1=-400.0):
    """pw2(s) = p^2 w at p=e^s ; returns V at several s for two independent initial conditions, plus V_s/V."""
    def rhs(s, u):
        V, Vs = u
        return [Vs, Vs - b * pw2(s) * V]
    out = {}
    for lab, u0 in {"A(1,0)": [1.0, 0.0], "B(1,1)": [1.0, 1.0], "C(1,-0.3)": [1.0, -0.3]}.items():
        sol = solve_ivp(rhs, [s0, s1], u0, method="LSODA", rtol=1e-11, atol=1e-14, dense_output=True)
        pts = {}
        for s in (-5, -20, -60, -150, -400):
            if s >= s1:
                u = sol.sol(s)
                pts[str(s)] = (float(u[0]), float(u[1] / u[0]) if u[0] != 0 else None)
        # detect sign change (zero of V) before s1
        Vs = sol.sol(np.linspace(s0, sol.t[-1], 4000))[0]
        out[lab] = {"V_at_s(V, V_s/V)": pts, "has_zero_before_end": bool(np.any(Vs <= 0)), "last_s_reached": float(sol.t[-1])}
    return out

L = {}
# regular: w = p^-1.5  => p^2 w = p^0.5 = e^{s/2}; int p w dp = int p^-0.5 < inf  (E0 finite)
L["w=p^-1.5 (E0<inf, regular)"] = lemma1_case("reg", lambda s: np.exp(0.5 * s), b=1.0)
# regular but p^2 w -> 0 only logarithmically: w = 1/(p^2 log^2(1/p)) => p*w = 1/(p log^2) integrable  (E0<inf)
L["w=1/(p^2 ln^2(1/p)) (E0<inf, regular)"] = lemma1_case("reg2", lambda s: 1.0 / max(s, -1e9) ** 2, b=1.0)
# Hardy-type though p^2 w -> 0: w = 1/(2 p^2 ln(1/p))  =>  p*w = 1/(2p ln(1/p)) not integrable (E0=inf)  [Gaussian-like]
L["w=1/(2 p^2 ln(1/p)) (E0=inf, Hardy-type, p^2 w->0)"] = lemma1_case("hard0", lambda s: 1.0 / (2.0 * abs(s)), b=1.0)
L["same, b=0.5"] = lemma1_case("hard0b", lambda s: 1.0 / (2.0 * abs(s)), b=0.5)
# Hardy critical: w = c/p^2, c=0.2, b=1 (b c = 0.2 < 1/4): exponents (1 +- sqrt(1-0.8))/2 = 0.7236, 0.2764
L["w=0.2/p^2, b=1 (E0=inf)"] = lemma1_case("hardc", lambda s: 0.2 + 0 * s, b=1.0)
OUT["B_lemma1"] = L

with open(os.path.join(here, "results", "04_general_profiles.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("done")
