"""Adversarial 1c: property test of the PER-EPISODE (PAC-type) bound
      E R_k  <=  R_1 (t_1/t_k)^2 + e s^2 / (2 mu0 t_k),   t_k = k + k0, t_1 = k0 + 1,
on 300 random environments (same generator as adv1 part B)."""
import json, os, sys
import numpy as np
from scipy.linalg import toeplitz
sys.path.insert(0, os.path.dirname(__file__))
import p26_common as C
rng = np.random.default_rng(777001)
viol = []; worst = 0.0; ratios = []
for case in range(300):
    m = int(rng.integers(3, 41)); nfreq = 48
    w = np.linspace(0, np.pi, nfreq); dens = rng.uniform(0.02, 2.0, size=nfreq)
    row = np.array([np.sum(dens * np.cos(l * w)) for l in range(m)]) / nfreq
    Gam = toeplitz(row); sig = 10 ** rng.uniform(-2, 1)
    U = C.basis_V(m); hv = np.linalg.eigvalsh(U.T @ Gam @ U); mu_V, Lam_V = hv.min(), hv.max()
    mu0 = mu_V * rng.uniform(0.3, 1.0); k0 = int(np.ceil(2 * Lam_V / mu0)) - 1
    x1 = rng.standard_normal(m); x1 = 0.5 * (x1 + np.flip(x1)); x1 = x1 - x1.mean() + 1.0 / m
    K = int(10 ** rng.uniform(2, 4.3))
    ex = C.exact_sgd_regret(Gam, sig, x1, K, mu0=mu0, k0=k0)
    k = np.arange(1, K + 1); tk = k + k0; t1 = k0 + 1
    bound = ex["R1"] * (t1 / tk) ** 2 + np.e * ex["s2"] / (2 * mu0 * tk)
    r = ex["R"] / bound
    ratios.append(r.max())
    if (ex["R"] > bound * (1 + 1e-9)).any():
        viol.append(dict(m=m, sig=sig, K=K, worst_ratio=float(r.max())))
print(dict(n_cases=300, n_violations=len(viol), max_ratio_actual_over_bound=float(max(ratios)), median_max_ratio=float(np.median(ratios))))
json.dump(dict(n_cases=300, n_violations=len(viol), violations=viol[:5], max_ratio=float(max(ratios)), median_max_ratio=float(np.median(ratios))),
          open(os.path.join(os.path.dirname(__file__), "results", "p26_adv1c_per_episode_bound.json"), "w"), indent=1)
