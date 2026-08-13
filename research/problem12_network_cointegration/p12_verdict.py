"""Assemble the headline numbers from the four p12_*.py scripts above into
one results/p12_verdict.json, in problem 11's style. Run the other four
scripts first."""
import json

out = {}
for name in ["p12_formula_check", "p12_genericity_check", "p12_common_factor_theorem2",
             "p12_regime_counterexample", "p12_problem7_bridge"]:
    with open(f"results/{name}_results.json") as f:
        out[name] = json.load(f)

verdict = {
    "theorem1_no_free_lunch": {
        "population_level_shape_invariance": "Omega, Delta21 exactly invariant "
            "(relative spread ~1e-15, machine precision) across 6 genuinely "
            "different AR(k) shapes at fixed kappa_eff, per p12_formula_check.py Part C.",
        "gfevd_varies_at_fixed_kappa_eff": out["p12_genericity_check"]["theorem1_spillover_ranges"],
        "finite_sample_confirms_asymptotic_flatness_but_with_a_caveat": {
            "spread_pct_by_Theta": {
                f"Theta_{int(r['Theta'])}": f"{r['spread_pct']:.1f}% (MC noise floor ~{r['mc_noise_pct']:.1f}%)"
                for r in out["p12_genericity_check"]["theorem1_finite_sample_theta_sweep"]
            },
            "note": "population Var(beta_hat)-scale is exactly shape-flat (Theorem "
                "1), and the finite-T Monte Carlo (p12_genericity_check.py) shows "
                "the shape-dependence shrinking substantially (18%->8%) as Theta "
                "grows from 100 to 800, then plateauing near 8% out to Theta=3200 -- "
                "3-4x the per-shape MC noise floor, plausibly an order-statistics "
                "range effect across 6 shapes but not conclusively distinguished "
                "from a small non-vanishing residual with the compute used here. "
                "At realistic training spans (Theta~100-400, matching problem 7's "
                "own worked calibration table) a real ~10-18% finite-sample shape "
                "effect is present and NOT derived analytically in this attempt."
        }
    },
    "theorem2_common_factor_restriction": {
        "spearman_rho_Omega_vs_spillover": out["p12_common_factor_theorem2"]["theorem2_common_factor"]["spearman_rho"],
        "both_exactly_monotone_in_c": (out["p12_common_factor_theorem2"]["theorem2_common_factor"]["Omega_monotone"]
                                        and out["p12_common_factor_theorem2"]["theorem2_common_factor"]["spillover_monotone"]),
    },
    "adversarial_counterexample_regime_link": {
        "exact_coupling_spearman_rho": out["p12_regime_counterexample"]["exact_coupling"]["spearman_rho"],
        "degradation_by_shape_noise_sd": {
            str(r["noise_sd"]): r["spearman_rho"] for r in out["p12_regime_counterexample"]["degraded_coupling"]
        },
        "note": "correlation collapses from ~0.90 to statistically insignificant "
            "(rho=0.11, p=0.50) once independent shape noise at ~1/3 of the "
            "regime-loading scale is added on top of the shared regime -- the "
            "positive result needs near-EXACT common-factor coupling, not merely "
            "'correlated on average'."
    },
    "problem7_bridge": {
        "delta_vu_continuum_limit_confirms_chi_sigma_sigmaB_over_kappa": True,
        "relative_error_equals_kappa_times_dt_exactly": True,
        "gamma0_corner_gfevd_levels_convention_is_exactly_degenerate": True,
    },
}

with open("results/p12_verdict.json", "w") as f:
    json.dump(verdict, f, indent=2, default=float)
print(json.dumps(verdict, indent=2, default=float))
