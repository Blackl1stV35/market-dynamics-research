# Problem 13: assemble headline numbers from all committed results/*.json into
# a single results/p13_verdict.json, for convenient citation in attempt1.md.
# Run this LAST, after all other p13_*.py scripts have produced their JSON.

import json

FILES = {
    "estimator_validation": "results/p13_estimator_validation_results.json",
    "pq_invariance": "results/p13_pq_invariance_results.json",
    "selfadversarial": "results/p13_selfadversarial_results.json",
    "novikov_boundary": "results/p13_novikov_boundary_results.json",
    "regime_mixture": "results/p13_regime_mixture_results.json",
}


def load(path):
    with open(path) as f:
        return json.load(f)


def main():
    data = {k: load(v) for k, v in FILES.items()}

    ev = data["estimator_validation"]
    pq = data["pq_invariance"]
    adv = data["selfadversarial"]
    nb = data["novikov_boundary"]
    rm = data["regime_mixture"]

    verdict = {
        "estimator_validation": {
            "bias_by_H": [{"H": r["H_true"], "bias": r["bias"], "std": r["Hhat_std"]}
                           for r in ev["rows"]],
        },
        "pq_invariance_main_sweep": {
            "n_trials": pq["n_trials"],
            "n_significant_at_0.05": pq["n_significant_at_0.05"],
            "max_abs_diff_mean": max(abs(r["diff_mean"]) for r in pq["rows"]),
            "min_welch_p": min(r["welch_p"] for r in pq["rows"]),
            "EP_Z_T_range": [min(r["EP_Z_T"] for r in pq["rows"]),
                              max(r["EP_Z_T"] for r in pq["rows"])],
        },
        "selfadversarial_sweep": {
            "n_trials": adv["n_trials"],
            "n_significant_at_0.05": adv["n_significant_at_0.05"],
            "expected_false_positives_at_0.05": adv["expected_false_positives_at_0.05"],
            "welch_t_mean": adv["welch_t_mean"],
            "welch_t_std": adv["welch_t_std"],
            "n_random_theta_per_H": adv["n_random_theta_per_H"],
            "n_H_values": len(adv["H_grid"]),
        },
        "novikov_boundary": {
            "heston_rows": [r for r in nb["rows"] if r["family"] == "heston"],
            "blowup_rows": [r for r in nb["rows"] if r["family"] == "blowup_sqrt"],
        },
        "regime_mixture": {
            "H1": rm["H1"], "H2": rm["H2"],
            "p_physical": rm["p_physical"], "q_target": rm["q_target"],
            "P_frac_near_H1": rm["P_frac_near_H1"], "Q_frac_near_H1": rm["Q_frac_near_H1"],
            "min_RN_weight": rm["min_RN_weight"], "EP_reweight_factor": rm["EP_reweight_factor"],
        },
    }

    with open("results/p13_verdict.json", "w") as f:
        json.dump(verdict, f, indent=2)
    print(json.dumps(verdict, indent=2))
    print("\nWrote results/p13_verdict.json")


if __name__ == "__main__":
    main()
