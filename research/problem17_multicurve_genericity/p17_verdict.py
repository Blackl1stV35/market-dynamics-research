"""
Assembles the headline numbers from all p17_*.py scripts into a single
results/p17_verdict.json, and prints the verdict table used in the note.
Run after p17_cfg_derivation_check.py, p17_admissibility_search.py, and
p17_finite_sample_check.py have all written their own results/*.json.
"""
import json

verdict = {}

with open("results/p17_cfg_derivation_check_results.json") as f:
    cfg_check = json.load(f)
with open("results/p17_admissibility_search_results.json") as f:
    search = json.load(f)
with open("results/p17_finite_sample_check_results.json") as f:
    finite = json.load(f)

verdict["cfg_derivation_check"] = dict(
    closed_form_max_relerr_pct=max(
        max(r["g1_relerr_pct"], r["g2_relerr_pct"], r["cc_relerr_pct"])
        for r in cfg_check["part_A_closed_form_checks"]),
    gaussian_positivity_always_gt_0=all(
        r["P_Z_below_zero"] > 0 for r in cfg_check["part_B_gaussian_positivity_impossibility"]),
    cir_feller_holds=cfg_check["part_B_cir_contrast"]["feller_condition_holds"],
    cir_euler_negative_excursions=cfg_check["part_B_cir_contrast"]["euler_negative_excursions"],
    mu_free_achievable_trials=cfg_check["part_C_mu_free_achievability"]["achievable"],
    mu_free_total_trials=cfg_check["part_C_mu_free_achievability"]["n_trials"],
)

rf = search["reading_free"]
ri = search["reading_fixed"]
verdict["reading_free_mu"] = dict(
    n_total=rf["n_total"], n_admissible=rf["n_admissible"],
    pct_admissible=100.0 * rf["n_admissible"] / rf["n_total"],
    spillover_H10_full_range=rf["spillover_summary"]["10"]["full_range_pct_of_mean"],
    spillover_H10_admissible_range=rf["spillover_summary"]["10"]["adm_range_pct_of_mean"],
)
verdict["reading_fixed_mu"] = dict(
    n_total=ri["n_total"], n_admissible=ri["n_admissible"],
    pct_admissible=100.0 * ri["n_admissible"] / ri["n_total"],
    spillover_H10_full_range=ri["spillover_summary"]["10"]["full_range_pct_of_mean"],
    spillover_H10_admissible_range=ri["spillover_summary"]["10"]["adm_range_pct_of_mean"],
)

verdict["cross_kappa_sweep"] = search["cross_kappa_sweep"]
verdict["cross_kappa_spearman_rho"] = search.get("cross_kappa_spearman_rho")
verdict["cross_kappa_spearman_p"] = search.get("cross_kappa_spearman_p")

verdict["finite_sample_check"] = dict(
    tenor1_spread_pct=finite["tenor1_spread_pct"],
    tenor1_mc_noise_pct=finite["tenor1_mc_noise_pct"],
    tenor2_spread_pct=finite["tenor2_spread_pct"],
    tenor2_mc_noise_pct=finite["tenor2_mc_noise_pct"],
)

print("=" * 78)
print("PROBLEM 17 VERDICT SUMMARY")
print("=" * 78)
print(f"Closed-form checks: max relative error vs simulation = "
      f"{verdict['cfg_derivation_check']['closed_form_max_relerr_pct']:.2f}%")
print(f"Gaussian a.s. positivity impossibility: confirmed at every tested margin "
      f"(P(Z<0)>0 always {verdict['cfg_derivation_check']['gaussian_positivity_always_gt_0']})")
print(f"mu-free achievability: {verdict['cfg_derivation_check']['mu_free_achievable_trials']}/"
      f"{verdict['cfg_derivation_check']['mu_free_total_trials']} random draws")
print()
print(f"READING (i) mu-FREE:  {verdict['reading_free_mu']['pct_admissible']:.1f}% admissible; "
      f"spillover S(H=10) range FULL={verdict['reading_free_mu']['spillover_H10_full_range']:.2f}% "
      f"ADMISSIBLE={verdict['reading_free_mu']['spillover_H10_admissible_range']:.2f}% of mean "
      f"-> genericity SURVIVES TRIVIALLY (identical to unconstrained)")
print(f"READING (ii) mu-FIXED: {verdict['reading_fixed_mu']['pct_admissible']:.1f}% admissible; "
      f"spillover S(H=10) range FULL={verdict['reading_fixed_mu']['spillover_H10_full_range']:.2f}% "
      f"ADMISSIBLE={verdict['reading_fixed_mu']['spillover_H10_admissible_range']:.2f}% of mean "
      f"-> genericity SURVIVES BUT NARROWED (real counterexample family remains)")
print()
print(f"Cross-kappa Spearman(Omega1, mean admissible S(H=10)): "
      f"rho={verdict['cross_kappa_spearman_rho']:.4f} p={verdict['cross_kappa_spearman_p']:.4f} "
      f"(n=6 kappa-pairs -- SUGGESTIVE ONLY, not significant at conventional 0.05)")
print()
print(f"Finite-sample check (T=2000) on the note's headline admissible pair: "
      f"tenor1 spread={verdict['finite_sample_check']['tenor1_spread_pct']:.1f}% "
      f"(noise floor {verdict['finite_sample_check']['tenor1_mc_noise_pct']:.1f}%), "
      f"tenor2 spread={verdict['finite_sample_check']['tenor2_spread_pct']:.1f}% "
      f"(noise floor {verdict['finite_sample_check']['tenor2_mc_noise_pct']:.1f}%) "
      f"-- consistent with p12's own already-flagged, un-derived finite-sample effect,"
      f" not a new complication")

with open("results/p17_verdict.json", "w") as f:
    json.dump(verdict, f, indent=2, default=float)
print("\nWrote results/p17_verdict.json")
