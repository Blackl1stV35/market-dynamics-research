"""Problem 28, referee-round checks (2026-09-25). Fresh code, independent of scripts 01-08 except that part E reuses the two-stage
integration idea of script 08 (own coordinates, u = e^{-s/2} V).

Recomputes the numbers behind the independent referee's findings [REFEREE 2026-09-25]:
 (A) sine profile G = sin(pi p)/pi, competitor V = (sin pi p)^s:  -G^2 V''/V = s(1-s) + s^2 sin^2(pi p); sup = s (at p = 1/2), inf = s(1-s).
     (the referee's parenthetical "0.09 at s=0.1, 0.16 at s=0.2" are s(1-s), the end value, not the sup)
 (B) Gaussian score, V = (1+z^2)^(-b/2):  -G^2 V''/V = b - b(b+2) z^2/(1+z^2)^2, sup = b at z = 0.
 (C) mixed profile w = 1/(p^2 q): V = sqrt(p) q^(1/4) is a strict supersolution at b = 1/4:  -V''/V - (1/4) w = 3/(16 q^2) > 0.
 (D) Gaussian score end integral E_0 = int_{-inf} p/G^2 dp = int Phi(z)/phi(z) dz  (log-divergent like ln|z|), NOT int dz/phi.
 (E) mixed profile, b = 0.2505 (> 1/4): the solution vanishing at p = 1 stays positive on the script-08 window (ln p >= -80) but has its first zero near ln p = -140 to -150.
Single process, mpmath 40-50 digits + one scipy integration. Run with OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=1.
"""
import json, os
import mpmath as mp
import numpy as np
from scipy.integrate import solve_ivp

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}
mp.mp.dps = 50
pi = mp.pi

# ---------------------------------------------------------------- (A) sine profile
def ratio_sine(s, p):
    p = mp.mpf(p)
    V = lambda x: mp.sin(pi * x) ** s
    G = mp.sin(pi * p) / pi
    return -G ** 2 * mp.diff(V, p, 2) / V(p)

A = []
maxres = mp.mpf(0)
for s in ("0.1", "0.2", "0.24", "0.3"):
    s = mp.mpf(s)
    pts = ["0.001", "0.05", "0.2", "0.35", "0.5", "0.8", "0.999"]
    vals = []
    for p in pts:
        r = ratio_sine(s, p)
        pred = s * (1 - s) + s ** 2 * mp.sin(pi * mp.mpf(p)) ** 2
        maxres = max(maxres, abs(r - pred) / pred)
        vals.append(float(r))
    # V vanishes at both ends, positive
    ends = [float(mp.sin(pi * mp.mpf("1e-30")) ** s)]          # V -> 0 at the ends (symmetric in p <-> 1-p)
    A.append({"s": float(s), "ratio_at_pts": dict(zip(pts, vals)), "sup_pred": float(s), "inf_pred_s(1-s)": float(s * (1 - s)),
              "ratio_at_p=0.5": float(ratio_sine(s, "0.5")), "V(1e-30)": ends[0], "below_1/4": bool(s < mp.mpf("0.25"))})
OUT["A_sine"] = {"rows": A, "max_rel_residual_vs_formula": float(maxres)}
print("A max rel residual vs s(1-s)+s^2 sin^2:", mp.nstr(maxres, 5), flush=True)
for r in A:
    print("  s=%.2f  ratio(p=0.5)=%.15f (sup=s)   ratio(0.001)=%.6f (~ s(1-s)=%.4f)" % (r["s"], r["ratio_at_p=0.5"], r["ratio_at_pts"]["0.001"], r["inf_pred_s(1-s)"]), flush=True)

# ---------------------------------------------------------------- (B) Gaussian score competitor, derivative in the p coordinate
def Phi(z): return mp.ncdf(z)
def Phiinv(p): return mp.sqrt(2) * mp.erfinv(2 * p - 1)
Bres = mp.mpf(0)
B = []
for b in ("0.5", "0.1", "0.01"):
    b = mp.mpf(b)
    Vp = lambda p: (1 + Phiinv(p) ** 2) ** (-b / 2)
    for z in ("-3", "-1", "0", "0.5", "2"):
        z = mp.mpf(z)
        p = Phi(z)
        G = mp.npdf(z)
        r = -G ** 2 * mp.diff(Vp, p, 2) / Vp(p)
        pred = b - b * (b + 2) * z ** 2 / (1 + z ** 2) ** 2
        Bres = max(Bres, abs(r - pred) / pred)
        B.append({"b": float(b), "z": float(z), "ratio": float(r), "pred": float(pred)})
OUT["B_gaussian"] = {"rows": B, "max_rel_residual_vs_formula": float(Bres)}
print("B max rel residual vs b - b(b+2)z^2/(1+z^2)^2:", mp.nstr(Bres, 5), " (sup = b at z = 0)", flush=True)

# ---------------------------------------------------------------- (C) supersolution for the mixed profile
C = []
Cres = mp.mpf(0)
for p in ("1e-9", "0.001", "0.1", "0.3", "0.5", "0.9", "0.99"):
    p = mp.mpf(p); q = 1 - p
    V = lambda x: mp.sqrt(x) * (1 - x) ** mp.mpf("0.25")
    lhs = -mp.diff(V, p, 2) / V(p) - mp.mpf("0.25") / (p ** 2 * q)          # -V''/V - b w, b = 1/4, w = 1/(p^2 q)
    pred = 3 / (16 * q ** 2)
    idw = abs(1 / (p ** 2 * q) - (1 / p ** 2 + 1 / (p * q)))                  # w = 1/p^2 + 1/(pq)
    Cres = max(Cres, abs(lhs - pred) / pred)
    C.append({"p": float(p), "-V''/V - w/4": float(lhs), "3/(16 q^2)": float(pred), "identity_w_residual": float(idw)})
OUT["C_mixed_supersolution"] = {"rows": C, "max_rel_residual": float(Cres)}
print("C max rel residual of -V''/V - w/4 = 3/(16 q^2):", mp.nstr(Cres, 5), flush=True)

# ---------------------------------------------------------------- (D) Gaussian end integral E_0
mp.mp.dps = 30
def mills(t):                       # Phi(-t)/phi(t), t > 0
    return mp.ncdf(-t) / mp.npdf(t)
D = []
BPS = [1, 2, 5, 10, 30, 100, 300, 1000, 3000, 10000]
for T in (10, 100, 1000, 10000):
    val = mp.quad(mills, [x for x in BPS if x <= T])
    D.append({"T": T, "int_1^T Phi(-t)/phi(t) dt": float(val), "minus ln T": float(val - mp.log(T))})
OUT["D_gaussian_E0"] = D
print("D int_1^T Mills(t) dt - ln T:", [round(r["minus ln T"], 5) for r in D], "(tends to a constant: log divergence)", flush=True)

# ---------------------------------------------------------------- (E) mixed profile, oscillation window
def first_zero(b, s_min=-400.0):
    r0 = 1e-9
    f1 = lambda p, u: [u[1], -b * u[0] / (p * p * (1 - p))]
    s1 = solve_ivp(f1, [1 - r0, 0.5], [r0, -1.0], method="LSODA", rtol=1e-12, atol=1e-30)
    V0, Vp0 = s1.y[0, -1], s1.y[1, -1]
    s0 = np.log(0.5)
    # V = e^{s/2} u :  u_ss = (1/4 - b/(1-e^s)) u   (k(s) = p^2 w = 1/(1-e^s))
    u0 = V0 * np.exp(-s0 / 2)
    us0 = (0.5 * Vp0 - 0.5 * V0) * np.exp(-s0 / 2)               # V_s = p V_p = 0.5 Vp0 at p = 1/2;  u_s = (V_s - V/2) e^{-s/2}
    f2 = lambda s, u: [u[1], (0.25 - b / (1 - np.exp(s))) * u[0]]
    s2 = solve_ivp(f2, [s0, s_min], [u0, us0], method="LSODA", rtol=1e-12, atol=1e-30, dense_output=True)
    ss = np.linspace(s0, s_min, 40001)
    uu = s2.sol(ss)[0]
    neg = np.where(uu <= 0)[0]
    return (float(ss[neg[0]]) if len(neg) else None), float(uu.min() / np.max(np.abs(uu)))
E = []
for b in (0.25, 0.2505, 0.26, 0.3):
    z, mn = first_zero(b)
    E.append({"b": b, "first_zero_at_ln_p": z, "min u / max|u| on grid": mn,
              "half_period_pi/sqrt(b-1/4)": (float(np.pi / np.sqrt(b - 0.25)) if b > 0.25 else None)})
    print("E b=%.4f first zero at ln p = %s ; half-period pi/sqrt(b-1/4) = %s" % (b, E[-1]["first_zero_at_ln_p"], E[-1]["half_period_pi/sqrt(b-1/4)"]), flush=True)
OUT["E_mixed_oscillation"] = E

with open(os.path.join(here, "results", "09_referee_round_checks.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("done")
