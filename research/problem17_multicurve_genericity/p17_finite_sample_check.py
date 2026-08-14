"""
Part 2 -- a lighter-weight version of p12's own Section 2.5 honest finite-sample
complication check, applied to the SPECIFIC named admissible counterexample pair
highlighted in the note (AR5_spread_out vs AR1_pure, both tenors, at the exact
chi12 values that clear the mu-fixed admissibility margin in
p17_admissibility_search.py): does the population-level Omega-flatness (Theorem 1,
reused unchanged from p12) survive at a realistic finite training span T, for
shapes that ALSO satisfy CFG admissibility (not run in p12, which never imposed
any admissibility constraint)?

Deliberately lighter than p12's own full Theta-sweep (a handful of T values, not
a full 5-point sweep at each of several thousand reps) -- this is a targeted
honesty check on the SPECIFIC pair used in the note's headline concrete example,
not a re-run of p12's own already-adversarially-verified Theorem 1 finite-sample
section, which this problem reuses by citation, not by re-deriving.
"""
import json
import numpy as np
import p17_lib as L

results = {}
sigma1, sigma2, sigma0 = 1.1, 0.9, 1.3
beta01, beta02 = 1.3, 1.6
chi01, chi02 = 0.30, 0.35
KAPPA1, KAPPA2 = 0.10, 0.14

P12_SHAPES = {
    "AR1_pure":         [0.90],
    "AR5_spread_out":   [0.30, 0.15, 0.15, 0.15, 0.15],
}
shapes1 = {n: L.retarget_shape(np.array(p), KAPPA1) for n, p in P12_SHAPES.items()}
shapes2 = {n: L.retarget_shape(np.array(p), KAPPA2) for n, p in P12_SHAPES.items()}

print("Finite-T Engle-Granger OLS Monte Carlo for the note's headline admissible")
print("counterexample pair (AR1_pure vs AR5_spread_out, both tenors), T=2000, 6000 reps:")
rng = np.random.default_rng(314159)
T, n_reps = 2000, 6000
mc_rows = []
for tenor_idx, (shapes, sigma_i, chi0i, beta0i, kappa) in enumerate(
        [(shapes1, sigma1, chi01, beta01, KAPPA1), (shapes2, sigma2, chi02, beta02, KAPPA2)], start=1):
    for name, phi in shapes.items():
        e = L.simulate_eg_ols(phi, beta0i, sigma_i, sigma0, chi0i, T, n_reps, rng)
        var_Tbeta = float(np.var(T * e, ddof=1))
        se_var = var_Tbeta * np.sqrt(2.0 / (n_reps - 1))
        cf = L.omega_delta_closed_form(phi, sigma_i, sigma0, chi0i)
        mc_rows.append(dict(tenor=tenor_idx, shape=name, kappa_eff=kappa, T=T, n_reps=n_reps,
                             var_T_beta_hat_minus_beta0=var_Tbeta, se=se_var,
                             Omega11_population=cf["Omega11"]))
        print(f"  tenor{tenor_idx} {name:16s} (kappa_eff={kappa}): "
              f"Var(T*(beta_hat-beta0)) = {var_Tbeta:8.2f} +- {se_var:5.2f}   "
              f"population Omega11 = {cf['Omega11']:8.2f}")
results["finite_sample_mc"] = mc_rows

for tenor_idx in [1, 2]:
    vv = [r["var_T_beta_hat_minus_beta0"] for r in mc_rows if r["tenor"] == tenor_idx]
    spread_pct = (max(vv) - min(vv)) / np.mean(vv) * 100
    noise_pct = np.mean([r["se"] for r in mc_rows if r["tenor"] == tenor_idx]) / np.mean(vv) * 100
    print(f"  tenor{tenor_idx}: spread across the 2 admissible shapes = {spread_pct:.1f}% of mean "
          f"(MC noise floor ~{noise_pct:.1f}%)")
    results[f"tenor{tenor_idx}_spread_pct"] = spread_pct
    results[f"tenor{tenor_idx}_mc_noise_pct"] = noise_pct

with open("results/p17_finite_sample_check_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p17_finite_sample_check_results.json")
