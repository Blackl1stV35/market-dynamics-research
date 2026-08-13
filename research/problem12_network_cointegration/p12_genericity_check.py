"""
Part 1 (Theorem 1, no-free-lunch) -- the headline check.

At FIXED kappa_eff = 1 - sum(phi_j) (hence, per p12_formula_check.py,
IDENTICAL Omega, Delta, hence -- per the classical Phillips (1991) formula
-- an IDENTICAL asymptotic law for the Engle-Granger cointegrating-vector
error T(beta_hat - beta0)), vary the SHAPE of the short-run AR(k) dynamics
(the survey's "Gamma") and show:

  (1) the DY generalized-FEVD total spillover index (both the standard
      "returns" convention and the "levels" convention that lines up
      exactly with Phillips' Omega/Delta) varies substantially across
      shapes, at every horizon H tested;
  (2) a genuine finite-sample check: simulate the ACTUAL triangular system
      at finite T for every shape and run Engle-Granger OLS thousands of
      times -- the EMPIRICAL Var(beta_hat) is flat across shape (matching
      the population Omega/Delta claim), while the GFEVD computed from the
      exact same {phi} shapes is not.
"""
import json
import numpy as np
from p12_lib import (ar_to_psi, kappa_eff, ar_is_stable, omega_delta_closed_form,
                      triangular_Psi_matrices, gfevd, make_sigma, simulate_eg_ols)

results = {}
sigma1, sigma2, chi = 1.3, 0.9, 0.4
beta0 = 1.7
Sigma = make_sigma(sigma1, sigma2, chi)

shapes = {
    "AR1_pure":         [0.90],
    "AR2_split_even":   [0.45, 0.45],
    "AR2_front_loaded": [0.85, 0.05],
    "AR3_oscillating":  [1.20, -0.50, 0.20],
    "AR5_spread_out":   [0.30, 0.15, 0.15, 0.15, 0.15],
    "AR4_negative_lag": [1.10, -0.30, 0.10, 0.00],
}
for name, phi in shapes.items():
    assert ar_is_stable(phi) and abs(kappa_eff(phi) - 0.10) < 1e-9, name

Hs = [1, 5, 10, 40]
rows = []
print("Total DY spillover index S(H), by shape and horizon, at fixed kappa_eff=0.10, chi=0.4")
print(f"{'shape':20s}" + "".join(f"  S_ret(H={H:<3d})" for H in Hs) + "".join(f"  S_lvl(H={H:<3d})" for H in Hs))
for name, phi in shapes.items():
    Hmax = max(Hs)
    Psi_ret = triangular_Psi_matrices(phi, beta0, Hmax, convention="returns")
    Psi_lvl = triangular_Psi_matrices(phi, beta0, Hmax, convention="levels")
    s_ret, s_lvl = {}, {}
    for H in Hs:
        _, _, s_ret[H] = gfevd(Psi_ret[:H], Sigma, H)
        _, _, s_lvl[H] = gfevd(Psi_lvl[:H], Sigma, H)
    cf = omega_delta_closed_form(phi, sigma1, sigma2, chi)
    row = dict(name=name, phi=phi, kappa_eff=kappa_eff(phi),
               Omega11=cf["Omega11"], Delta21=cf["Delta21"],
               S_returns=s_ret, S_levels=s_lvl)
    rows.append(row)
    print(f"{name:20s}" + "".join(f"  {s_ret[H]:10.3f}" for H in Hs) +
          "".join(f"  {s_lvl[H]:10.3f}" for H in Hs))

results["theorem1_gfevd_by_shape"] = rows
for H in Hs:
    vals_ret = [r["S_returns"][H] for r in rows]
    vals_lvl = [r["S_levels"][H] for r in rows]
    print(f"  H={H:<3d}  S_returns range: [{min(vals_ret):.3f}, {max(vals_ret):.3f}]  "
          f"S_levels range: [{min(vals_lvl):.3f}, {max(vals_lvl):.3f}]")
results["theorem1_spillover_ranges"] = {
    str(H): dict(S_returns_min=min(r["S_returns"][H] for r in rows),
                 S_returns_max=max(r["S_returns"][H] for r in rows),
                 S_levels_min=min(r["S_levels"][H] for r in rows),
                 S_levels_max=max(r["S_levels"][H] for r in rows))
    for H in Hs
}

# --- finite-sample EG-OLS Monte Carlo: is Var(beta_hat) really flat? -----
print("\nFinite-T (T=2000) Engle-Granger OLS Monte Carlo, 4000 reps per shape:")
rng = np.random.default_rng(90210)
T = 2000
n_reps = 4000
mc_rows = []
for name, phi in shapes.items():
    e = simulate_eg_ols(phi, beta0, sigma1, sigma2, chi, T, n_reps, rng)
    var_Tbeta = np.var(T * e, ddof=1)
    se_var = var_Tbeta * np.sqrt(2.0 / (n_reps - 1))  # approx SE of a sample variance
    cf = omega_delta_closed_form(phi, sigma1, sigma2, chi)
    mc_rows.append(dict(name=name, T=T, n_reps=n_reps,
                         var_T_beta_hat_minus_beta0=var_Tbeta, se=se_var,
                         mean_T_beta_hat_minus_beta0=float(np.mean(T * e)),
                         Omega11=cf["Omega11"]))
    print(f"  {name:20s} Var(T*(beta_hat-beta0)) = {var_Tbeta:9.2f} +- {se_var:6.2f}   "
          f"mean={np.mean(T*e):+.3f}")
results["theorem1_finite_sample_mc"] = mc_rows

vv = [r["var_T_beta_hat_minus_beta0"] for r in mc_rows]
print(f"\n  Var(T*e) across 6 shapes: min={min(vv):.2f} max={max(vv):.2f} "
      f"spread={(max(vv)-min(vv))/np.mean(vv)*100:.1f}% of mean "
      f"(cf. within-shape MC noise ~{np.mean([r['se'] for r in mc_rows])/np.mean(vv)*100:.1f}%)")
results["theorem1_finite_sample_spread_pct"] = (max(vv) - min(vv)) / np.mean(vv) * 100
results["theorem1_finite_sample_mc_noise_pct"] = float(np.mean([r["se"] for r in mc_rows]) / np.mean(vv) * 100)

# --- does the finite-sample shape-spread shrink toward 0 as Theta grows? -
# (population Omega/Delta are exactly shape-invariant per Part C; is the
# ACTUAL finite-T sampling variance of beta_hat shape-invariant too, or does
# it carry a real, un-derived finite-sample correction at realistic spans?)
print("\nDoes the finite-sample shape-spread shrink as Theta=kappa_eff*T grows?")
rng2 = np.random.default_rng(4242)
theta_rows = []
for T_raw, n_reps2 in [(1000, 8000), (2000, 8000), (4000, 8000), (8000, 6000), (32000, 3000)]:
    vv, ses = [], []
    for name, phi in shapes.items():
        e = simulate_eg_ols(phi, beta0, sigma1, sigma2, chi, T_raw, n_reps2, rng2, burn_in=2000)
        v = np.var(T_raw * e, ddof=1)
        vv.append(v)
        ses.append(v * np.sqrt(2.0 / (n_reps2 - 1)))
    Theta = T_raw * 0.10  # kappa_eff = 0.10 for every shape in `shapes`
    spread_pct = (max(vv) - min(vv)) / np.mean(vv) * 100
    noise_pct = np.mean(ses) / np.mean(vv) * 100
    theta_rows.append(dict(T=T_raw, Theta=Theta, n_reps=n_reps2,
                            var_min=min(vv), var_max=max(vv),
                            spread_pct=spread_pct, mc_noise_pct=noise_pct))
    print(f"  Theta={Theta:6.0f} (T={T_raw:6d}, n_reps={n_reps2})  "
          f"spread={spread_pct:5.1f}%   MC noise floor~{noise_pct:.1f}%")
results["theorem1_finite_sample_theta_sweep"] = theta_rows

with open("results/p12_genericity_check_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p12_genericity_check_results.json")
