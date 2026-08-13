"""
Problem 11: assemble the verdict table from the four result files already
written by p11_mixing_feasibility.py, p11_cluster_moments.py,
p11_multivariate_mean.py, and p11_cluster_level_exceedance.py. Run those first.
This script does no new computation -- it just pulls the headline numbers into
one place so the note can cite a single, small, checked-in JSON.
"""
import json

RESULTS_DIR = "results"


def load(name):
    with open(f"{RESULTS_DIR}/{name}") as f:
        return json.load(f)


def main():
    mix = load("p11_mixing_feasibility.json")
    clu = load("p11_cluster_moments.json")
    mv = load("p11_multivariate_mean.json")
    ce = load("p11_cluster_level_exceedance.json")

    verdict = {
        "part1_mixing_rate_condition": {
            "boly_cheysson_nguyen_theorem": "alpha_N(tau)=O(tau^-gamma), any gamma<beta, beta = kernel finite-moment order",
            "hsing_drees_rate_condition_needs": "gamma > 1 (big-block/small-block condition k_n*beta(r_n)->0 feasible iff gamma>1)",
            "equivalent_kernel_condition": "beta > 1, i.e. finite moment of the reproduction kernel of order strictly greater than 2",
            "this_repos_problem2_kernel_family_status": mix["kernel_moment_ceiling"]["this_repos_problem2_kernel_family"],
            "numeric_feasibility_table": mix["feasibility_threshold_table"],
        },
        "part2_extremal_index_light_offspring_regime": {
            "formula": "theta(m) = 1 - m,  kappa(m) = 1/theta(m) = 1/(1-m)  [Poisson-offspring / finite-variance cluster-size regime]",
            "horst_xu_crosscheck_max_rel_err": max(
                r["rel_err_mean_rate"] for r in clu["step1_horstxu_crosscheck"]["full_point_process_crosscheck"]
            ),
            "cluster_moment_crosscheck_max_rel_err": max(r["rel_err_var"] for r in clu["step1_horstxu_crosscheck"]["per_m"]),
            "dispersion_index_crosscheck_max_rel_err": max(r["rel_err"] for r in clu["step3_dispersion_index"]),
        },
        "part2_breakdown_heavy_offspring": {
            "condition": "Blanchet et al. Assumption 2 only requires alpha* in (1,infinity); Var(cluster size) requires alpha*>2",
            "cv_across_seeds_alpha_2.1": next(r["coefficient_of_variation_across_seeds_at_max_n"]
                                               for r in clu["step4_heavy_offspring_breakdown"] if r["alpha_star"] == 2.1),
            "cv_across_seeds_alpha_5.0": next(r["coefficient_of_variation_across_seeds_at_max_n"]
                                               for r in clu["step4_heavy_offspring_breakdown"] if r["alpha_star"] == 5.0),
            "cv_across_seeds_alpha_1.3": next(r["coefficient_of_variation_across_seeds_at_max_n"]
                                               for r in clu["step4_heavy_offspring_breakdown"] if r["alpha_star"] == 1.3),
        },
        "part2_multivariate_mean_extension": {
            "formula": "T=(I-Bbar)^-1, T[j,i]=E[# type-j descendants | root type i]",
            "max_rel_err_across_all_cases": max(
                v for row in mv["cases"] for pr in row["per_root_type"] for v in pr["rel_err_vs_closed_form"]
            ),
            "scalar_identity_max_rel_err": max(
                v for row in mv["cases"] for v in row["scalar_total_identity_check"]["rel_err"]
            ),
        },
        "part2_iid_mark_asymptotic_theta_is_1_not_1_minus_m": {
            "iid_control_C_at_most_extreme_quantile_tested": [
                {"m": r["m"], "C_at_q=0.99997": r["by_quantile"][-1]["C_mean_exceedances_given_ge1"]}
                for r in ce["iid_control"]
            ],
        },
        "part2_size_linked_finite_threshold_correction": {
            "deep_dive_case": "m=0.95, alpha_J=1.3",
            "C_by_quantile": [(r["quantile"], r["C_mean_exceedances_given_ge1"])
                               for r in ce["deep_dive_m=0.95_alphaJ=1.3"]["by_quantile"]],
            "power_law_decay_exponent_fit": ce["deep_dive_m=0.95_alphaJ=1.3"]["power_law_decay_exponent_fit"],
        },
    }
    with open(f"{RESULTS_DIR}/p11_verdict.json", "w") as f:
        json.dump(verdict, f, indent=2)
    print(json.dumps(verdict, indent=2))


if __name__ == "__main__":
    main()
