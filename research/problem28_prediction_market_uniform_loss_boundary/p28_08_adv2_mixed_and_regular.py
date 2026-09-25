"""Problem 28, adversarial round 2, extra script: direct tests of Theorem 1 in the MIXED regime and of the regular-regular uniqueness (fresh code).

(a) mixed profile w = 1/(p^2 q)  (Hardy at 0 with c_0 = 1, regular at 1):  for b in (0, 1/4] the solution vanishing at p = 1 (V ~ q) must be positive on (0,1),
    vanish at 0 like p^{s_-}, s_- = (1 - sqrt(1-4b))/2 (b = 1/4: sqrt(p) * const... times log), with V'(0+) = +inf.  For b slightly above 1/4 it must have a zero (no positive solution).
(b) Wright-Fisher (regular-regular): scan b in (0, 14): the solution y_0 ~ p has an interior zero or V(1) != 0 except at b = 2, 6, 12 (Jacobi), and is positive
    on (0,1) only for b = 2.
Independent of scripts 01-07 (own integrator, own coordinates).
"""
import json, os
import numpy as np
from scipy.integrate import solve_ivp

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}

# ------------------------------------------------------------------ (a) mixed profile, integrate from p = 1 down to p = e^-80
def solve_from_regular_end(b, t_min=-80.0):
    # near p = 1: (1-p) small.  Equation p^2 q V'' + b V = 0.  Put r = 1 - p:  V_rr = -b V /((1-r)^2 r).  V = r + c r^2 ln r ...; start at r0 = 1e-9 with V = r0, V' (in p) = -1.
    r0 = 1e-9
    def rhs_p(p, u):                       # integrate in p decreasing from 1-r0 to 1/2
        V, Vp = u
        return [Vp, -b * V / (p * p * (1 - p))]
    s1 = solve_ivp(rhs_p, [1 - r0, 0.5], [r0, -1.0], method="LSODA", rtol=1e-12, atol=1e-30, dense_output=True)
    V0, Vp0 = s1.y[0, -1], s1.y[1, -1]
    # then in t = ln p from ln(1/2) to t_min:  V_t = p V_p ;  V_tt = p V_p + p^2 V_pp = V_t - b V/(1-p)   (since p^2 V_pp = -b V/(1-p))
    def rhs_t(t, u):
        V, Vt = u
        p = np.exp(t)
        return [Vt, Vt - b * V / (-np.expm1(t))]
    s2 = solve_ivp(rhs_t, [np.log(0.5), t_min], [V0, 0.5 * Vp0], method="LSODA", rtol=1e-12, atol=1e-300, dense_output=True)
    return s1, s2

rows = []
for b in (0.05, 0.1, 0.2, 0.24, 0.25, 0.2505, 0.26, 0.3):
    s1, s2 = solve_from_regular_end(b)
    ts = np.linspace(np.log(0.5), s2.t[-1], 4000)
    Vt = s2.sol(ts)[0]
    minV = float(np.min(Vt)); sign_change = bool(np.any(Vt <= 0))
    first_zero_t = float(ts[np.argmax(Vt <= 0)]) if sign_change else None
    rec = {"b": b, "min_V_on_(p=e^-80,1/2)": minV, "has_zero": sign_change, "first_zero_at_ln_p": first_zero_t}
    if not sign_change:
        pts = {}
        for t in (-10.0, -30.0, -60.0, -80.0):
            V, Vt_ = s2.sol(t)
            pts[str(t)] = {"V": float(V), "dlnV/dlnp": float(Vt_ / V), "V_p=V_t/p": float(Vt_ / V * V / np.exp(t))}
        rec["local"] = pts
        rec["s_minus_theory"] = (1 - np.sqrt(1 - 4 * b)) / 2 if b <= 0.25 else None
    rows.append(rec)
    print(rec, flush=True)
OUT["a_mixed_w=1/(p^2 q)"] = rows

# ------------------------------------------------------------------ (b) Wright-Fisher scan
def wf_first_solution(b):
    # p q V'' + b V = 0, V ~ p near 0: start at p0 = 1e-8 with V = p0, V' = 1 - b p0 ln(1/p0)... use plain V=p0, V'=1 (error O(p0 ln))
    p0 = 1e-8
    sol = solve_ivp(lambda p, u: [u[1], -b * u[0] / (p * (1 - p))], [p0, 1 - 1e-9], [p0, 1.0], method="LSODA", rtol=1e-12, atol=1e-30, dense_output=True)
    ps = np.linspace(p0, 1 - 1e-9, 200000)
    V = sol.sol(ps)[0]
    zeros = int(np.sum(np.diff(np.sign(V)) != 0))
    return float(V[-1]), zeros, float(np.min(V))
wf = []
for b in np.concatenate([np.linspace(0.5, 13.5, 27), [1.999, 2.0, 2.001, 5.99, 6.0, 12.0]]):
    v1, z, mn = wf_first_solution(float(b))
    wf.append({"b": float(b), "V(1-)": v1, "n_interior_zeros": z, "min V": mn})
OUT["b_wf_scan"] = wf
# summary: values of b with |V(1-)| < 1e-4 (Dirichlet eigenvalues) and whether the eigenfunction is positive
eig = [r for r in wf if abs(r["V(1-)"]) < 1e-4]
OUT["b_wf_eigenvalues_seen"] = [{"b": r["b"], "zeros": r["n_interior_zeros"]} for r in eig]

with open(os.path.join(here, "results", "08_adv2_mixed_and_regular.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("done")
