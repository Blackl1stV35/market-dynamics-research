"""Assemble headline numbers from all p14_* result JSONs into one verdict file."""
import json
from pathlib import Path

RESULTS = Path(__file__).parent / "results"
out = {}

files = {
    "lvr_continuous": "p14_lvr_continuous_check_results.json",
    "fee_arb_profit": "p14_fee_arb_profit_check_results.json",
    "auction_spsb": "p14_auction_spsb_check_results.json",
    "auction_english": "p14_auction_english_check_results.json",
    "nonmonotonicity": "p14_nonmonotonicity_check_results.json",
    "composed_pipeline": "p14_composed_pipeline_results.json",
}

for key, fname in files.items():
    path = RESULTS / fname
    with open(path) as f:
        out[key] = json.load(f)

headline = dict(
    lvr_pathwise_finest_dt_rms_gap=out["lvr_continuous"]["part_a_pathwise_ito_identity"][-1]["rms_pathwise_gap"],
    lvr_expectation_z_score=out["lvr_continuous"]["part_b_many_paths"]["z_score_mc_vs_pathwise_theory"],
    fee_arb_profit_max_rel_err=out["fee_arb_profit"]["part_a_max_rel_err_where_trade_occurs"],
    p_trade_n_cells_gt3sigma=out["fee_arb_profit"]["part_b_n_cells_z_gt_3"],
    p_trade_n_cells=out["fee_arb_profit"]["part_b_n_cells"],
    spsb_mc_n_bad=out["auction_spsb"]["part_a_n_bad_zgt3p5"],
    spsb_mc_n_cells=out["auction_spsb"]["part_a_n_cells"],
    spsb_best_response_worst_z=out["auction_spsb"]["part_b_worst_paired_z_any_deviation_beats_truth"],
    posterior_mean_max_rel_err=out["auction_english"]["part_a_max_rel_err"],
    english_vs_spsb_max_abs_diff=out["auction_english"]["part_b_max_over_all_cells_of_max_abs_diff"],
    monotonicity_sweep_n_grid_points=out["nonmonotonicity"]["part_a_monotonicity_sweep"]["n_grid_points"],
    monotonicity_sweep_violations=(
        out["nonmonotonicity"]["part_a_monotonicity_sweep"]["n_negative_dP_dN"]
        + out["nonmonotonicity"]["part_a_monotonicity_sweep"]["n_positive_dP_dalpha"]
        + out["nonmonotonicity"]["part_a_monotonicity_sweep"]["violations_of_bounds_N_1_over_N_1_lt_p_lt_N_over_N_1"]
    ),
    lognormal_copula_nonmonotonicity_reproduced={
        str(k): v["is_interior_peak"] for k, v in out["nonmonotonicity"]["part_b_nonmonotonicity_by_N"].items()
    },
    baseline_ARB_bar=out["composed_pipeline"]["baseline_ARB_bar"],
    baseline_p_trade_empirical=out["composed_pipeline"]["baseline_p_trade_empirical"],
    baseline_p_trade_theory=out["composed_pipeline"]["baseline_p_trade_theory"],
    size_dependent_N_relative_shift=abs(
        out["composed_pipeline"]["size_dependent_N_illustration"]["aggregate_proposer_share_size_dependent"]
        - out["composed_pipeline"]["size_dependent_N_illustration"]["aggregate_proposer_share_if_flat_N_used"]
    ) / out["composed_pipeline"]["size_dependent_N_illustration"]["aggregate_proposer_share_if_flat_N_used"],
)

out["headline"] = headline

with open(RESULTS / "p14_verdict.json", "w") as f:
    json.dump(out, f, indent=2)

print(json.dumps(headline, indent=2))
print(f"\nwrote {RESULTS / 'p14_verdict.json'}")
