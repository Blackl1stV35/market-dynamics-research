"""Assembles the headline numbers from the three p20_theorem_*.py scripts into one verdict
JSON. Run only after all three have produced their results/*.json files."""
import json

FILES = {
    "theorem_a": "results/p20_theorem_a_winfty_blowup.json",
    "theorem_b": "results/p20_theorem_b_contamination.json",
    "theorem_c": "results/p20_theorem_c_envelope_radius.json",
}


def main():
    data = {k: json.load(open(v)) for k, v in FILES.items()}
    a, b, c = data["theorem_a"], data["theorem_b"], data["theorem_c"]

    verdict = {
        "theorem_a_winfty_blowup": {
            "claim": "W_infty(P_hat_K, P) = +infinity a.s. for any unbounded-support P",
            "normal_gap_at_p1e-300": a["normal_light_tailed_unbounded"]["gap_at_tightest_level"],
            "normal_gap_monotone_increasing": a["normal_light_tailed_unbounded"][
                "gap_monotone_increasing_as_u_to_1"],
            "pareto_gap_monotone_increasing": a["two_sided_pareto_heavy_tailed_unbounded"][
                "gap_monotone_increasing_as_u_to_1"],
        },
        "theorem_b_no_free_lunch": {
            "claim": "no a.s.-finite data-driven radius can certify a tail functional "
                     "uniformly over the unbounded-support class",
            "K_times_eps_union_bound": b["crux_tension"]["K_times_eps_union_bound"],
            "P_no_detect_mc": b["monte_carlo_cross_check"]["P_no_detect_mc"],
            "P_no_detect_exact": b["monte_carlo_cross_check"]["P_no_detect_exact_closed_form"],
            "tau_growth_factor_1e4_to_1e12": b["crux_tension"]["growth_factor_1e4_to_1e12"],
        },
        "theorem_c_conditional_construction": {
            "claim": "GIVEN a known deterministic tail envelope (not estimated), a finite-"
                     "sample-certified W_1 radius exists and is numerically valid",
            "required_c0_min": c["required_c0_min_for_validity_at_alpha0_eq_alpha_true"],
            "coverage_by_envelope_spec": [
                {"label": r["label"], "coverage": r["empirical_coverage"],
                 "target": r["target_coverage"]}
                for r in c["experiment_1_coverage_by_envelope_specification"]
            ],
            "shape_mismatch_coverage": [
                {"label": r["label"], "coverage": r["empirical_coverage"],
                 "margin_ratio": r["mean_radius_over_mean_true_W1"]}
                for r in c["experiment_3_shape_alpha0_misspecification"]
            ],
            "misspecification_sweep_alpha_data_vs_coverage": [
                {"alpha_data": r["alpha_data"], "coverage": r["empirical_coverage"],
                 "margin_ratio": r["mean_radius_over_mean_true_W1"]}
                for r in c["experiment_4_misspecification_sweep"]
            ],
            "optimal_T_rate_predicted": c["optimal_T_radius_rate"][
                "predicted_exponent_-(alpha0-1)/(2*alpha0)"],
            "optimal_T_rate_empirical": c["optimal_T_radius_rate"][
                "empirical_log_log_fit_exponent"],
        },
    }
    with open("results/p20_verdict.json", "w") as f:
        json.dump(verdict, f, indent=2)
    print(json.dumps(verdict, indent=2))


if __name__ == "__main__":
    main()
