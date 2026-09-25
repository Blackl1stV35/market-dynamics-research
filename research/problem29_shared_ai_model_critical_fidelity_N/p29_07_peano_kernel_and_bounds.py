"""p29_07: claims added AFTER the freeze (see note section 'post-freeze changes'):
  P1  exact Peano-kernel identity:  Delta_N - Delta_inf = rho(1-rho)/(2(N-1)) * [E_{nuH} phi_H'' - E_{nuL} phi_L'']  for phi in C^2
  P2  C6 bounds: sup_theta |Delta_N - Delta_inf| <= max_a ||B_N phi_a - phi_a||_inf * 2  and ||B_n f - f|| <= ||f''||/(8n)
  P3  un-normalised additive class (each rival adds a fixed externality): rho_c(N) = (1 + sqrt((2-r)/(r (N-1))))/2 exactly
  P4  Theorem D ingredients: |R_N| <= max|Pi|/(1-rho) uniform in N;  delta = E[R|M=H]-E[R|M=L] != 0 generically (noise floor)
Numerics use scipy quad and exact enumeration; single process."""
from p29_common import *
from p29_rc import *
import numpy as np
from scipy import integrate
from scipy.stats import binom

start("p29_07")
out = {}
rng = np.random.default_rng(29_07)

# ---------- P1: exact Peano-kernel identity ----------
beta, pH_, pL_, c = 1.0, 1.6, 1.0, 0.05
eH, eL = np.exp(-pH_), np.exp(-pL_)
KH, KL = pH_ * eH, pL_ * eL
den = lambda x: c + x * eH + (1 - x) * eL
phiH = lambda x: KH / den(x)
phiL = lambda x: KL / den(x)
d2H = lambda x: 2 * KH * (eL - eH)**2 / den(x)**3
d2L = lambda x: 2 * KL * (eL - eH)**2 / den(x)**3


def Kn(q, x, n):
    m = np.arange(n + 1)
    pm = binom.pmf(m, n, q)
    return float(np.dot(pm, np.maximum(m / n - x, 0.0)) - max(q - x, 0.0))


rows = []
for N in (3, 5, 9, 20, 60):
    n = N - 1
    for rho in (0.6, 0.75, 0.9):
        for th in (0.2, 0.5, 0.8):
            piH, piL = mf_pair(phiH, phiL, N)
            D0, a, b = abD(piH, piL, rho)
            wH, wL = post_weights(th, rho)
            dN = D0 + wH * a - wL * b
            D0i = phiH(1 - rho) - phiL(1 - rho)
            ai = phiH(rho) - phiH(1 - rho)
            bi = phiL(rho) - phiL(1 - rho)
            dinf = D0i + wH * ai - wL * bi
            # kernel integrals  int phi''(x) K_n(q,x) dx  (kernels have kinks at multiples of 1/n: give quad the breakpoints)
            pts = [m / n for m in range(1, n)]
            def I(f2, q):
                return integrate.quad(lambda x: f2(x) * Kn(q, x, n), 0, 1, points=pts if len(pts) < 60 else None, limit=400)[0]
            eHn = wH * I(d2H, rho) + (1 - wH) * I(d2H, 1 - rho)
            eLn = wL * I(d2L, rho) + (1 - wL) * I(d2L, 1 - rho)
            mass = integrate.quad(lambda x: Kn(rho, x, n), 0, 1, points=pts if len(pts) < 60 else None, limit=400)[0]
            rows.append({"N": N, "rho": rho, "theta": th, "Delta_N-Delta_inf": dN - dinf, "kernel_formula": eHn - eLn,
                         "abs_err": abs((dN - dinf) - (eHn - eLn)), "kernel_mass": mass, "mass_expected": rho * (1 - rho) / (2 * n)})
out["P1_peano"] = rows
print("P1: max |(Delta_N-Delta_inf) - kernel formula| =", max(x["abs_err"] for x in rows),
      "; max kernel-mass error =", max(abs(x["kernel_mass"] - x["mass_expected"]) for x in rows))

# ---------- P2: bounds ----------
xs = np.linspace(0, 1, 2001)
maxd2 = max(np.max(d2H(xs)), np.max(d2L(xs)))
rows = []
for N in (2, 3, 5, 10, 40, 160, 640):
    n = N - 1
    piH, piL = mf_pair(phiH, phiL, N)
    qs = np.linspace(0, 1, 401)
    eH_ = np.max(np.abs(bernv(piH, qs) - phiH(qs)))
    eL_ = np.max(np.abs(bernv(piL, qs) - phiL(qs)))
    # sup over a (theta,rho) grid of |Delta_N - Delta_inf|
    worst = 0.0
    for rho in np.linspace(0.51, 0.99, 25):
        D0, a, b = abD(piH, piL, rho)
        D0i = phiH(1 - rho) - phiL(1 - rho); ai = phiH(rho) - phiH(1 - rho); bi = phiL(rho) - phiL(1 - rho)
        for th in np.linspace(0.02, 0.98, 25):
            wH, wL = post_weights(th, rho)
            worst = max(worst, abs((D0 + wH * a - wL * b) - (D0i + wH * ai - wL * bi)))
    rows.append({"N": N, "max_e_H": float(eH_), "max_e_L": float(eL_), "sup_theta_rho_|Delta_N-Delta_inf|": worst,
                 "bound_2max_e": 2 * max(eH_, eL_), "bound_via_f''": 2 * maxd2 / (8 * n), "ok": worst <= 2 * max(eH_, eL_) + 1e-12 and max(eH_, eL_) <= maxd2 / (8 * n) + 1e-12})
out["P2_bounds"] = rows
for x in rows:
    print("P2: N=%4d  max e_H=%.2e e_L=%.2e  sup|Delta_N-Delta_inf|=%.2e  bounds %.2e / %.2e  ok=%s" %
          (x["N"], x["max_e_H"], x["max_e_L"], x["sup_theta_rho_|Delta_N-Delta_inf|"], x["bound_2max_e"], x["bound_via_f''"], x["ok"]))

# ---------- P3: un-normalised additive class ----------
r = 1.5
rows = []
for N in (2, 3, 4, 6, 11, 26, 101, 1001):
    n = N - 1
    piH = r + r * np.arange(n + 1)
    piL = 2 + r * np.arange(n + 1)
    rc = rho_c_first(piH, piL, lo=0.5 + 1e-7, ngrid=800)
    pred = 0.5 * (1 + np.sqrt((2 - r) / (r * n)))
    rows.append({"N": N, "rho_c_numeric": rc, "closed_form": pred, "abs_err": abs(rc - pred)})
out["P3_unnormalised_additive"] = rows
print("P3: un-normalised additive class rho_c(N) numeric vs (1+sqrt((2-r)/(r(N-1))))/2:",
      [(x["N"], round(x["rho_c_numeric"], 6), round(x["closed_form"], 6)) for x in rows], "max err", max(x["abs_err"] for x in rows))

# ---------- P4: score bound and noise floor ----------
viol = 0
zero_delta = 0
tot = 0
for it in range(4000):
    N = int(rng.integers(2, 15))
    n = N - 1
    piH = np.cumsum(rng.exponential(1.0, N) * rng.choice([0.0, 1.0], N, p=[0.2, 0.8]))
    piL = piH + rng.exponential(1.0, N) * 0.6 + 1e-3
    if np.any(np.diff(piL) < 0) or piH[-1] <= piL[0]:
        continue
    rho = float(rng.uniform(0.55, 0.98))
    th = float(rng.uniform(0.02, 0.98))
    pHm = th * rho + (1 - th) * (1 - rho)
    pLm = 1 - pHm
    k = np.arange(N + 1)
    RH = np.where(k >= 1, k * piH[np.clip(k - 1, 0, N - 1)] / pHm, 0.0)
    RL = np.where(k <= N - 1, (N - k) * piL[np.clip(k, 0, N - 1)] / pLm, 0.0)
    Rk = (RH - RL) / N
    bound = max(np.max(np.abs(piH)), np.max(np.abs(piL))) / (1 - rho)
    tot += 1
    if np.max(np.abs(Rk)) > bound + 1e-9:
        viol += 1
    delta = float(np.dot(binom.pmf(k, N, rho), Rk) - np.dot(binom.pmf(k, N, 1 - rho), Rk))
    if abs(delta) < 1e-9:
        zero_delta += 1
out["P4"] = {"arrays": tot, "score_bound_violations": viol, "delta_zero_cases": zero_delta}
print("P4: arrays", tot, "| violations of |R_N| <= max|Pi|/(1-rho):", viol, "| cases with delta ~ 0 (noise floor vanishes):", zero_delta)
save_json(out, os.path.join(RES, "07_peano_kernel_and_bounds.json"))
