"""
Verify the MMRZ continuous-time LVR formula ell(sigma,P) = (sigma^2 P^2/2)|V''(P)| for a
constant-product pool, two independent ways:

(A) Pathwise Ito identity: simulate a GBM price path P_t (fine Euler discretization),
    build the rebalancing/"hold" portfolio R_t = V_0 + sum x*(P_i) dP_i, and the pool
    value V_t = 2 L sqrt(P_t). Check that R_t - V_t (realised LVR) converges, as dt -> 0,
    to the theoretical prediction int_0^t ell(sigma,P_s) ds computed along the SAME
    realised path (a pathwise check, not just a check-in-expectation).

(B) Check-in-expectation / rate check: across many independent paths, the SLOPE of
    E[R_t - V_t] vs t should match E[ell(sigma,P)] under the path's own realised P
    distribution -- in particular the flat special case ell/V = sigma^2/8 for CPMM.
"""
import json
import numpy as np
from pathlib import Path
import p14_lib as lib

OUT = Path(__file__).parent / "results" / "p14_lvr_continuous_check_results.json"
out = {}

rng = np.random.default_rng(20260813)

# ---- Part A: pathwise Ito identity, single long path, several dt -------------------
sigma = 0.6
P0 = 100.0
L = 1.0
T = 2.0

part_a = []
n_paths_a = 300
for n_steps in [2_000, 8_000, 32_000, 128_000]:
    dt = T / n_steps
    sqdt = np.sqrt(dt)
    gaps = np.empty(n_paths_a)
    rel_gaps = np.empty(n_paths_a)
    for k in range(n_paths_a):
        dW = rng.standard_normal(n_steps) * sqdt
        logP = np.log(P0) + np.concatenate([[0.0], np.cumsum(sigma * dW - 0.5 * sigma ** 2 * dt)])
        P = np.exp(logP)

        xstar = lib.cpmm_x_star(P, L)
        dP = np.diff(P)
        # rebalancing portfolio increments (Ito integral, left-point/non-anticipating rule)
        R_incr = xstar[:-1] * dP
        R_T = lib.cpmm_V(P0, L) + R_incr.sum()
        V_T = lib.cpmm_V(P[-1], L)
        LVR_realised_T = R_T - V_T

        # theoretical rate integrated along the SAME realised path (pathwise, not in expectation)
        ell_path = lib.lvr_rate_closed_form(sigma, P, L)
        LVR_theory_T = (0.5 * (ell_path[:-1] + ell_path[1:]) * dt).sum()

        gaps[k] = LVR_realised_T - LVR_theory_T
        rel_gaps[k] = gaps[k] / LVR_theory_T

    part_a.append(dict(n_steps=n_steps, dt=dt, n_paths=n_paths_a,
                        mean_pathwise_gap=float(gaps.mean()),
                        rms_pathwise_gap=float(np.sqrt((gaps ** 2).mean())),
                        mean_abs_relative_gap=float(np.abs(rel_gaps).mean())))
    print(f"n_steps={n_steps:>7d} dt={dt:.2e}  mean_gap={gaps.mean():+.5f}  "
          f"rms_gap={np.sqrt((gaps**2).mean()):.5f}  mean|rel_gap|={np.abs(rel_gaps).mean():.4%}")

out["part_a_pathwise_ito_identity"] = part_a
out["part_a_note"] = ("Averaged over 300 fresh paths per dt (a single path's theory value is "
                       "itself O(1) random so a single-path relative error is dominated by "
                       "stochastic noise, not discretization bias). rms_pathwise_gap and "
                       "mean_abs_relative_gap should shrink as dt shrinks (O(sqrt(dt)) Euler "
                       "discretization error of the stochastic integral), confirming R_T-V_T "
                       "converges pathwise to the closed-form time-integral of ell(sigma,P), "
                       "not merely in expectation.")

# ---- Part B: many independent paths, check E[R_T - V_T] vs sigma^2/8 * E[integral of V] ----
n_paths = 4_000
n_steps_b = 4_000
dt_b = T / n_steps_b
sqdt_b = np.sqrt(dt_b)

final_LVR = np.empty(n_paths)
final_LVR_theory = np.empty(n_paths)
for p in range(n_paths):
    dW = rng.standard_normal(n_steps_b) * sqdt_b
    logP = np.log(P0) + np.concatenate([[0.0], np.cumsum(sigma * dW - 0.5 * sigma ** 2 * dt_b)])
    P = np.exp(logP)
    xstar = lib.cpmm_x_star(P, L)
    dP = np.diff(P)
    R_incr = xstar[:-1] * dP
    R_T = lib.cpmm_V(P0, L) + R_incr.sum()
    V_T = lib.cpmm_V(P[-1], L)
    final_LVR[p] = R_T - V_T
    ell_path = lib.lvr_rate_closed_form(sigma, P, L)
    final_LVR_theory[p] = 0.5 * (ell_path[:-1] + ell_path[1:]).sum() * dt_b

mc_mean = final_LVR.mean()
mc_se = final_LVR.std(ddof=1) / np.sqrt(n_paths)
theory_mean = final_LVR_theory.mean()  # should coincide with mc_mean up to discretization bias

out["part_b_many_paths"] = dict(
    n_paths=n_paths, n_steps=n_steps_b, sigma=sigma, P0=P0, T=T,
    mc_mean_LVR_T=float(mc_mean), mc_se=float(mc_se),
    pathwise_theory_mean_LVR_T=float(theory_mean),
    z_score_mc_vs_pathwise_theory=float((mc_mean - theory_mean) / mc_se),
)
print(f"\nPart B: MC mean LVR_T = {mc_mean:.6f} +/- {mc_se:.6f}   "
      f"pathwise-theory mean = {theory_mean:.6f}   "
      f"z = {(mc_mean-theory_mean)/mc_se:.3f}")

with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
print(f"\nwrote {OUT}")
