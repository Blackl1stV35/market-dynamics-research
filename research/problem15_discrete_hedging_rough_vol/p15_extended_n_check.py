# Problem 15 -- supplementary diagnostic (task step 7 of attempt1.md's own self-critique):
# does the measured log-log slope of Var[epsilon_n] move CLOSER to the asymptotic n^{1-4H}
# prediction as n grows past the headline sweep's n<=32, consistent with attempt1.md sec 5.3's
# diagnosis that a subdominant classical O(1/n) term (present at every H, from the ordinary
# Gamma-hedging error) contaminates the fit at small n whenever 4H is close to 2?
#
# Extends the fine grid to n_max=128 (n in {8,16,32,64,128}) at H in {0.3, 0.5} (the two cells
# with the largest n<=32 overshoot in the headline sweep) and refits the slope on the TOP FOUR
# n-values only (16,32,64,128 -- dropping the noisiest small-n point), comparing against the
# same fit restricted to the original n<=32 range.

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import p15_hedging_sweep as hs  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

hs.N_MAX = 128
hs.N_VALUES = [8, 16, 32, 64, 128]
hs.N_OUTER = 200
hs.INNER_REPS = 1800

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
    out = {"params": {"n_max": hs.N_MAX, "n_values": hs.N_VALUES, "n_outer": hs.N_OUTER,
                       "inner_reps": hs.INNER_REPS, "rho": RHO}, "rows": []}
    for i, H in enumerate(H_CHECK):
        print(f"=== extended-n check H={H} ===")
        seed = SEED_BASE + i
        per_n = hs.run_one_H(H, RHO, seed, n_outer=hs.N_OUTER, verbose=True)

        slope_small, var_small = slope_on_subset(per_n, [8, 16, 32])
        slope_large, var_large = slope_on_subset(per_n, [32, 64, 128])
        slope_full, var_full = slope_on_subset(per_n, [8, 16, 32, 64, 128])

        boot = hs.bootstrap_slope(per_n, [32, 64, 128], n_boot=500,
                                   rng=np.random.default_rng(900 + i))
        predicted = 1 - 4 * H
        print(f"  H={H}: slope[8,16,32]={slope_small:.3f}  slope[32,64,128]={slope_large:.3f} "
              f"(CI {boot['bootstrap_ci_95']})  slope[full 5pt]={slope_full:.3f}  "
              f"predicted={predicted:.3f}")
        out["rows"].append({
            "H": H, "seed": seed, "predicted_slope_1_minus_4H": predicted,
            "var_by_n": {str(n): float(per_n[n].var(ddof=1)) for n in hs.N_VALUES},
            "slope_n_8_16_32": slope_small,
            "slope_n_32_64_128": slope_large,
            "slope_n_32_64_128_bootstrap_ci95": boot["bootstrap_ci_95"],
            "slope_full_5pt": slope_full,
        })
        with open(os.path.join(RESULTS_DIR, "p15_extended_n_check_results.json"), "w") as f:
            json.dump(out, f, indent=2)
    print("Saved results/p15_extended_n_check_results.json")
