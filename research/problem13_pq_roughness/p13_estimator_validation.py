# Problem 13: validate the dyadic structure-function Hurst estimator against a
# KNOWN ground truth (Riemann-Liouville process X_t = int_0^t K_H(t-s) dW_s,
# same kernel as (RH), no sqrt/mean-reversion) before trusting it on the SDE.
#
# This also empirically documents the estimator's own finite-resolution bias
# at fixed (n_steps, dt) -- a real, honestly-reported limitation, not swept
# under the rug: naive quadratic-variation-type Hurst estimators are known to
# carry systematic bias at finite sampling resolution (this is exactly the
# phenomenon Fukasawa-Takabatake-Westphal, "Is volatility rough?" (arXiv
# 1905.04852), warn about for realized-vol-based Hhat -- our own estimator
# shows the same qualitative effect on a fully-controlled synthetic case).

import json
import time
import numpy as np
import p13_lib as L

RESULTS_PATH = "results/p13_estimator_validation_results.json"

N_STEPS = 4096
N_PATHS = 300
T = 1.0
J_LO, J_HI = 4, 10
H_GRID = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40]
SEED = 42


def main():
    rng = np.random.default_rng(SEED)
    dt = T / N_STEPS
    rows = []
    t_start = time.time()
    for H in H_GRID:
        times, X = L.simulate_rl_process(H, T, N_STEPS, N_PATHS, rng)
        Hs = L.estimate_hurst_ensemble(X, dt, j_lo=J_LO, j_hi=J_HI)
        row = {
            "H_true": H,
            "Hhat_mean": float(Hs.mean()),
            "Hhat_std": float(Hs.std()),
            "Hhat_se": float(Hs.std() / np.sqrt(len(Hs))),
            "bias": float(Hs.mean() - H),
            "n_paths": N_PATHS,
        }
        rows.append(row)
        print(f"H_true={H:.2f}  Hhat_mean={row['Hhat_mean']:.4f}  "
              f"Hhat_std={row['Hhat_std']:.4f}  bias={row['bias']:+.4f}")

    out = {
        "description": "Hurst-estimator calibration against known-H "
                        "Riemann-Liouville process (same kernel as (RH), no drift/sqrt).",
        "n_steps": N_STEPS, "n_paths": N_PATHS, "T": T,
        "j_lo": J_LO, "j_hi": J_HI, "seed": SEED,
        "rows": rows,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print("Wrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
