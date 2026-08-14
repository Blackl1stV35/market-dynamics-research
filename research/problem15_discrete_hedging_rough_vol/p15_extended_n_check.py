# Problem 15 -- supplementary diagnostic (task step 7 of attempt1.md's own self-critique):
# does the measured log-log slope of Var[epsilon_n] move CLOSER to the asymptotic n^{1-4H}
# prediction as n grows past the headline sweep's n<=32, consistent with attempt1.md sec 5.3's
# diagnosis that a subdominant classical O(1/n) term (present at every H, from the ordinary
# Gamma-hedging error) contaminates the fit at small n whenever 4H is close to 2?
#
# REPAIR ROUND (attempt2): uses the CORRECTED hedge (p15_hedging_sweep.run_one_n, which now
# hedges the driftless M rather than the full dV increment -- attempt2 sec 2) and FRESH,
# independent discretization at every n (item 3 -- no more shared-fine-grid subsampling; the
# old N_MAX/subsample design is gone from p15_hedging_sweep.py entirely). Extends to n in
# {8,16,32,64,128} at H in {0.30, 0.50} (the two cells with the largest n<=32 overshoot in the
# original headline sweep), refitting the slope on the SMALL (8,16,32) vs LARGE (32,64,128)
# n-subwindows, for BOTH the corrected and (for reference) the old hedge.

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import p15_hedging_sweep as hs  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

# N_OUTER/INNER_REPS reduced from attempt1's 200/1800 to keep this secondary spot-check
# affordable under the fresh-per-n design (item 3): fresh-per-n does 8+16+32+64+128=248
# independent nested-MC pricing passes per H, vs the old shared-grid design's 128 -- the note's
# own headline evidence for Conjecture 4's reconciliation comes from p15_bias_reconciliation.py
# (n up to 512, zero-MC-noise test function), not this nested-MC-primary-convention spot-check,
# so a noisier-but-affordable run here is an accepted, disclosed tradeoff (attempt1.md's own
# precedent: "a smaller pilot run", sec 5.3.1).
N_VALUES = [8, 16, 32, 64, 128]
N_OUTER = 80
INNER_REPS = 800

H_CHECK = [0.30, 0.50]
RHO = -0.3
SEED_BASE = 40260814


def slope_on_subset(per_n, n_subset):
    log_n = np.log(np.array(n_subset, dtype=float))
    var_hat = np.array([per_n[n].var(ddof=1) for n in n_subset])
    A = np.vstack([log_n, np.ones_like(log_n)]).T
    slope, intercept = np.linalg.lstsq(A, np.log(var_hat), rcond=None)[0]
    return float(slope), var_hat.tolist()


if __name__ == "__main__":
    hs.N_VALUES = N_VALUES
    hs.INNER_REPS = INNER_REPS
    out = {"params": {"n_values": N_VALUES, "n_outer": N_OUTER, "inner_reps": INNER_REPS,
                       "rho": RHO, "design": "fresh independent discretization at every n; "
                                             "corrected (driftless) hedge"},
           "rows": []}
    for i, H in enumerate(H_CHECK):
        print(f"=== extended-n check H={H} ===")
        seed = SEED_BASE + i
        per_n_old, per_n_new = hs.run_one_H(H, RHO, seed, n_outer=N_OUTER, verbose=True)

        slope_small, var_small = slope_on_subset(per_n_new, [8, 16, 32])
        slope_large, var_large = slope_on_subset(per_n_new, [32, 64, 128])
        slope_full, var_full = slope_on_subset(per_n_new, N_VALUES)
        slope_small_old, _ = slope_on_subset(per_n_old, [8, 16, 32])
        slope_large_old, _ = slope_on_subset(per_n_old, [32, 64, 128])

        boot = hs.bootstrap_slope(per_n_new, [32, 64, 128], n_boot=500,
                                   rng=np.random.default_rng(900 + i))
        predicted = 1 - 4 * H
        print(f"  H={H}: [NEW hedge] slope[8,16,32]={slope_small:.3f}  "
              f"slope[32,64,128]={slope_large:.3f} (CI {boot['bootstrap_ci_95']})  "
              f"slope[full 5pt]={slope_full:.3f}  predicted={predicted:.3f}   "
              f"[OLD hedge, reference: slope[8,16,32]={slope_small_old:.3f} "
              f"slope[32,64,128]={slope_large_old:.3f}]")
        out["rows"].append({
            "H": H, "seed": seed, "predicted_slope_1_minus_4H": predicted,
            "var_new_by_n": {str(n): float(per_n_new[n].var(ddof=1)) for n in N_VALUES},
            "mean_new_by_n": {str(n): float(per_n_new[n].mean()) for n in N_VALUES},
            "var_old_by_n": {str(n): float(per_n_old[n].var(ddof=1)) for n in N_VALUES},
            "mean_old_by_n": {str(n): float(per_n_old[n].mean()) for n in N_VALUES},
            "slope_n_8_16_32_new": slope_small,
            "slope_n_32_64_128_new": slope_large,
            "slope_n_32_64_128_new_bootstrap_ci95": boot["bootstrap_ci_95"],
            "slope_full_5pt_new": slope_full,
            "slope_n_8_16_32_old_reference": slope_small_old,
            "slope_n_32_64_128_old_reference": slope_large_old,
        })
        with open(os.path.join(RESULTS_DIR, "p15_extended_n_check_results.json"), "w") as f:
            json.dump(out, f, indent=2)
    print("Saved results/p15_extended_n_check_results.json")
