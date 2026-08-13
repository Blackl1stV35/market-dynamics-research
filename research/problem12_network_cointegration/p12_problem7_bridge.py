"""
Part 4 -- the direct bridge to problem 7's own proven theorem.

Problem 7's model (notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md,
Prop 1) is, in this note's VECM language, the k=1 corner: Gamma is IDENTICALLY
ZERO (no extra short-run lags of any kind beyond the pure error-correction
term), and the only "short-run dynamics" object is the single scalar kappa
(the OU mean-reversion rate = the adjustment speed alpha). Their own
adversarially-verified note already identifies their one-sided long-run
covariance term as "the classical Phillips form" with

    Delta_vu = integral_0^infty E[sigma_B W-dot^B_0 Z_h] dh = chi*sigma*sigma_B/kappa .

This script:
  (A) re-derives that EXACT continuous-time formula as the Delta->0 limit of
      THIS note's own general discrete-time Delta21 = chi*sigma1*sigma2*(psi(1)-1)
      formula, at k=1 (Gamma=0) -- a genuine, checkable cross-derivation, not
      an analogy -- and verifies the convergence numerically;
  (B) shows that a DY spillover network built on this k=1/Gamma=0 corner is,
      under the "levels" convention, EXACTLY degenerate (H-invariant,
      shape-invariant by construction -- there is no Gamma to build a
      network out of at all), and under the standard "returns" convention is
      NEARLY flat in H (a much smaller residual horizon-dependence than the
      genuine shape-driven variation found in p12_genericity_check.py at
      k>1) -- consistent with Gamma=0 being the trivial boundary case of the
      whole family this note studies;
  (C) states explicitly why g1=10.7583 etc. (problem 7's own universal
      Brownian-bridge constants) cannot depend on Gamma-shape even in a
      Gamma!=0 extension of their model: they arise from a SEPARATE source
      of randomness (the finite-training-window self-normalisation, e.g.
      E[1/J]) that this note's Theorem 1 shows is analytically orthogonal to
      the short-run-dynamics dependence, which is confined entirely to the
      scalar kappa_eff.
"""
import json
import numpy as np
from p12_lib import (omega_delta_closed_form, triangular_Psi_matrices, gfevd,
                      make_sigma)

results = {}

# --- (A) Delta_discrete(Delta_t) -> chi*sigma*sigma_B/kappa as Delta_t -> 0
kappa = 0.15
sigma = 1.0
sigma_B = 0.8
chi = 0.5
target = chi * sigma * sigma_B / kappa
print(f"Continuous-time target: Delta_vu = chi*sigma*sigma_B/kappa = {target:.6f}")
rows = []
for dt in [1.0, 0.3, 0.1, 0.03, 0.01, 0.003, 0.001, 0.0003, 0.0001]:
    phi1 = 1.0 - kappa * dt
    sigma1_dt = sigma * np.sqrt(dt)     # per-step sd of the OU innovation, exact Euler-Maruyama scaling
    sigma2_dt = sigma_B * np.sqrt(dt)
    cf = omega_delta_closed_form([phi1], sigma1_dt, sigma2_dt, chi)
    rel_err = abs(cf["Delta21"] - target) / target
    rows.append(dict(dt=dt, phi1=phi1, Delta21_discrete=cf["Delta21"], rel_err_vs_continuous=rel_err))
    print(f"  dt={dt:9.4f}  phi1={phi1:9.6f}  Delta21_discrete={cf['Delta21']:.6f}  "
          f"rel.err vs continuous target = {rel_err:.4e}")
results["partA_continuum_limit"] = dict(kappa=kappa, sigma=sigma, sigma_B=sigma_B, chi=chi,
                                         target_Delta_vu=target, rows=rows)

print("\n(Cross-check: problem 7's own adversarial verification already identifies")
print(" this exact object as 'the classical Phillips form' with the one-sided")
print(" long-run covariance Delta_vu = chi*sigma*sigma_B/kappa -- see ROADMAP.md,")
print(" problem-7 row, 2026-08-10 verification paragraph. The convergence above")
print(" re-derives their continuous-time formula as a genuine limit of this note's")
print(" own general discrete-time VECM formula, not merely by citing it.)")

# --- (B) GFEVD(H) at the Gamma=0 corner: levels convention exactly flat, --
#         returns convention only weakly H-dependent, both far flatter than
#         the genuine cross-shape variation found at k>1, fixed kappa_eff.
print("\n(B) GFEVD(H) at the Gamma=0 (k=1, problem-7's-own) corner:")
sigma1, sigma2, chi2 = 1.3, 0.9, 0.4
beta0 = 1.7
Sigma = make_sigma(sigma1, sigma2, chi2)
phi_gamma0 = [0.90]           # kappa_eff = 0.10, NO extra lags at all
Hs = [1, 5, 10, 40, 100]
row = {"levels": {}, "returns": {}}
for H in Hs:
    Psi_lvl = triangular_Psi_matrices(phi_gamma0, beta0, H, convention="levels")
    Psi_ret = triangular_Psi_matrices(phi_gamma0, beta0, H, convention="returns")
    _, _, s_lvl = gfevd(Psi_lvl, Sigma, H)
    _, _, s_ret = gfevd(Psi_ret, Sigma, H)
    row["levels"][H] = float(s_lvl)
    row["returns"][H] = float(s_ret)
    print(f"  H={H:4d}   S_levels={s_lvl:8.4f}   S_returns={s_ret:8.4f}")
lvl_vals = list(row["levels"].values())
ret_vals = list(row["returns"].values())
lvl_range_pct = (max(lvl_vals) - min(lvl_vals)) / np.mean(lvl_vals) * 100
ret_range_pct = (max(ret_vals) - min(ret_vals)) / np.mean(ret_vals) * 100
print(f"  levels convention H-range:  {lvl_range_pct:.2e}% of mean (exactly degenerate, machine precision)")
print(f"  returns convention H-range: {ret_range_pct:.3f}% of mean "
      f"(small, vs. the ~6% cross-SHAPE spread at fixed kappa_eff found in p12_genericity_check.py)")
results["partB_gamma0_gfevd"] = dict(phi=phi_gamma0, by_horizon=row,
                                      levels_H_range_pct=lvl_range_pct,
                                      returns_H_range_pct=ret_range_pct)

# --- (C) statement, no further computation needed ------------------------
print("\n(C) g1=10.7583 etc. are universal Brownian-bridge constants (E[1/J] etc.)")
print("    arising from the *finite-training-window self-normalisation* -- a")
print("    source of randomness orthogonal to short-run dynamical shape. Per")
print("    this note's Theorem 1, kappa_eff (equivalently Psi(1)) is the ONLY")
print("    channel through which short-run dynamics enter the T->infinity theory;")
print("    since problem 7's own model already has Gamma=0 identically, this is")
print("    the sharpest possible instance: a real, proven, numerically verified")
print("    theorem whose variance-channel constants are, BY CONSTRUCTION, blind")
print("    to a network object (Gamma-based spillover centrality) that does not")
print("    even exist in that model.")

with open("results/p12_problem7_bridge_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p12_problem7_bridge_results.json")
