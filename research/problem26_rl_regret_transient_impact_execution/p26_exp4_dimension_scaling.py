"""Exp 4 -- does the SGD-R regret constant depend on the number of slices m?
Pre-registered P5: with a temporary-impact coefficient g0 = eps/tau (fixed T, sigma, eps) the constant
s^2/(2 mu) is bounded by ~ sigma^2 T^2/(12 eps), i.e. dimension-free; for pure OW (eps = 0, self impact
lam fixed) it grows with m."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)
T, sigma, rho, lam = 1.0, 1.0, 3.0, 0.5
res = []
for eps in (0.05, 0.0):
    for m in (8, 16, 32, 64, 128, 256):
        tau = T / m
        a = np.exp(-rho * tau)
        sig_tau = sigma * np.sqrt(tau)
        idx = np.arange(m)
        Gam = lam * a ** np.abs(np.subtract.outer(idx, idx)) + (eps / tau) * np.eye(m)
        xs = optimum(Gam)
        Jstar = 0.5 * xs @ Gam @ xs
        ex = exact_sgd_regret(Gam, sig_tau, np.ones(m) / m, 2)
        row = dict(eps=eps, m=m, tau=tau, a=float(a), mu_V=ex["mu"], Lam_V=ex["Lam"], kappa=ex["Lam"] / ex["mu"],
                   k0=ex["k0"], s2=ex["s2"], s2_over_2mu=ex["s2"] / (2 * ex["mu"]), c_asym=ex["c_asym"],
                   half_trHinvS=ex["half_trHinvS"], J_star=float(Jstar), R1_TWAP=ex["R1"],
                   c_asym_over_Jstar=ex["c_asym"] / float(Jstar))
        if eps > 0:
            row["sigma2T2_over_12eps"] = sigma ** 2 * T ** 2 / (12 * eps)
            row["c_asym_over_bound"] = ex["c_asym"] / row["sigma2T2_over_12eps"]
        res.append(row)
        print(eps, m, "kappa", round(row["kappa"], 1), "c_asym", round(row["c_asym"], 4), "s2/2mu", round(row["s2_over_2mu"], 4),
              "bound", row.get("sigma2T2_over_12eps"), "J*", round(Jstar, 4), "c_asym/J*", round(row["c_asym_over_Jstar"], 3), flush=True)

# one Monte-Carlo cross-check of the exact recursion at m=64 (eps>0)
m = 64; eps = 0.05; tau = T / m; a = np.exp(-rho * tau); sig_tau = sigma * np.sqrt(tau)
idx = np.arange(m)
G = lam * a ** np.arange(1, m); g0 = lam + eps / tau
Gam, L = build_kernel(g0, G)
ex = exact_sgd_regret(Gam, sig_tau, np.ones(m) / m, 3000)
rng = np.random.default_rng(4242)
per, cum, meta = simulate_sgd_R(rng, Gam, L, g0, sig_tau, 3000, 200, record=[10, 100, 1000, 3000])
mc = {str(k): dict(sim_cum=cum[k][0], se=cum[k][1], exact_cum=float(np.cumsum(ex["R"])[k - 1])) for k in cum}
print("MC check m=64", mc)
json.dump(dict(T=T, sigma=sigma, rho=rho, lam=lam, rows=res, mc_check_m64=mc),
          open(os.path.join(OUT, "p26_exp4_dimension_scaling.json"), "w"), indent=1)
