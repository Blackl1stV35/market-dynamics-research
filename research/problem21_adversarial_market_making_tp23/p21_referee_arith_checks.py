"""
Deterministic arithmetic / sanity checks recomputed in the 2026-09-25 referee-correction round.
No randomness. Prints and dumps to results/p21_referee_arith_checks.json:

  * kappa_ETP(T) for T=80000 and 1e6 and the fraction of the horizon;
  * J*(0.5) for Beta(2,2) and Beta(20,20); 5000*J*(0.5) (the "always-explore regret" sanity value);
  * the exact burn-in floors kappa*J* for constant M_t (ETP, CR-ETP small burn-in);
  * the always-explore sanity: realized_sum_J for B=0,A=1 is exactly 0, so regret = T*J*(mu_hat);
  * Jensen check: a per-round-tracking oracle has static regret <= 0 (exactly 0 only for
    constant M), recomputed on the note's linear ramp at T=80000;
  * the section-6 construction mu_i = 2 c_i: range, share of epochs violating M_t in [0,1],
    and the grand mean mu_hat_T.
(The original note claimed an oracle / always-explore sanity check but no script for it had
been committed; this file makes the arithmetic reproducible.)
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p21_common import make_F, m_ramp, m_constant, m_fast_oscillation, true_optimum_J, realized_sum_J, regret

out = {}
for T in (80000, 10 ** 6):
    k = int(np.ceil(np.log(3 * T) ** (1 / 3) * T ** (2 / 3)))
    out[f"kappa_ETP_T{T}"] = {"kappa": k, "fraction_of_horizon": k / T}

cdfs = {name: make_F(name)[0] for name in ("beta22", "beta2020")}
for name, cdf in cdfs.items():
    b, a, J = true_optimum_J(cdf, 0.5)
    out[f"Jstar_0.5_{name}"] = J
    T = 80000
    k_etp = int(np.ceil(np.log(3 * T) ** (1 / 3) * T ** (2 / 3)))
    k_cr = int(np.ceil(np.sqrt(T)))
    out[f"constantM_floor_T80000_{name}"] = {
        "ETP_burnin_floor_kappa_Jstar": k_etp * J,
        "CR_ETP_burnin_floor_ceil_sqrtT_Jstar": k_cr * J,
        "kappa_ETP": k_etp, "kappa0_CR": k_cr,
    }

# always-explore sanity (B=0, A=1 every round): realized reward is exactly 0, regret = T*J*(mu_hat)
cdf22 = cdfs["beta22"]
T = 5000
M = m_constant(T, 0.5)
B = np.zeros(T)
A = np.ones(T)
out["always_explore_T5000_beta22"] = {
    "realized_sum_J": realized_sum_J(cdf22, B, A, M),
    "regret": regret(cdf22, B, A, M),
    "T_times_Jstar": T * true_optimum_J(cdf22, 0.5)[2],
}

# Jensen: tracking oracle has static regret <= 0
mus = np.linspace(0, 1, 401)
for name, cdf in cdfs.items():
    Js = np.array([true_optimum_J(cdf, m)[2] for m in mus])
    for mname, M in (("ramp", m_ramp(80000)), ("fast_osc", m_fast_oscillation(80000)), ("constant", m_constant(80000, 0.5))):
        bench = len(M) * true_optimum_J(cdf, float(np.mean(M)))[2]
        track = float(np.interp(M, mus, Js).sum())
        out[f"tracking_oracle_static_regret_{name}_{mname}_T80000"] = {
            "static_benchmark": bench, "tracking_oracle_total": track, "oracle_static_regret": bench - track}

# section-6 construction
for K in (10, 20, 100):
    c = (np.arange(1, K + 1) - 0.5) / K
    mu = 2 * c
    out[f"sec6_construction_K{K}"] = {
        "mu_min": float(mu.min()), "mu_max": float(mu.max()),
        "share_epochs_mu_gt_1": float(np.mean(mu > 1)),
        "grand_mean_mu_hat_T": float(mu.mean()),
    }

for k, v in out.items():
    print(k, v)
with open(os.path.join(os.path.dirname(__file__), "results", "p21_referee_arith_checks.json"), "w") as f:
    json.dump(out, f, indent=1)
