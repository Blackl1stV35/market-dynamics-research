# Problem 15 -- rho sensitivity check (task step 2 / attempt1.md sec 3.4): confirm that the
# log-log slope of Var[epsilon_n] vs n does NOT depend on rho's sign or magnitude (as derived
# in attempt1.md sec 3: the leading Gamma_VV-driven term's order is independent of rho; rho
# only rescales the subdominant Gamma_SV cross-term and shifts the overall prefactor/level).
# rho=-0.3 is already covered by the main H sweep (p15_hedging_sweep.py); this script adds
# rho in {-0.7, 0.0} at two representative H values (one below, one above the 1/4 threshold),
# reusing the identical simulation machinery and grid design.
#
# REPAIR ROUND (attempt2): uses the CORRECTED (driftless) hedge and fresh-per-n discretization,
# via p15_hedging_sweep.run_one_H (see that module's own header for the fix -- attempt2 sec 2/3).

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import p15_hedging_sweep as hs  # noqa: E402
from p15_hedging_sweep import (run_one_H, bootstrap_slope, N_VALUES, N_INNER_STEPS, KAPPA,
                                THETA, B, NU, S0, K_STRIKE, T_HORIZON)  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

# N_OUTER/INNER_REPS reduced from p15_hedging_sweep's 300/2500 to keep this secondary,
# 4-combination (2 H x 2 rho) spot-check affordable under the fresh-per-n design (item 3) --
# see p15_extended_n_check.py's identical rationale. The note's own headline Conjecture-4
# evidence does not depend on this script.
N_OUTER = 100
INNER_REPS = 800
hs.N_OUTER = N_OUTER
hs.INNER_REPS = INNER_REPS

H_CHECK = [0.15, 0.40]     # one below, one above the conjectured 1/4 threshold
RHO_CHECK = [-0.7, 0.0]    # rho=-0.3 already covered by the main sweep
SEED_BASE = 30260814

if __name__ == "__main__":
    out = {"params": {"n_values": N_VALUES, "n_outer": N_OUTER,
                       "inner_reps": INNER_REPS, "n_inner_steps": N_INNER_STEPS,
                       "H_check": H_CHECK, "rho_check": RHO_CHECK,
                       "design": "fresh independent discretization at every n; corrected "
                                 "(driftless) hedge",
                       "note": "rho=-0.3 at these same H values is in "
                               "p15_hedging_sweep_results.json"},
           "rows": []}
    i = 0
    for H in H_CHECK:
        for rho in RHO_CHECK:
            print(f"=== H={H} rho={rho} ===")
            seed = SEED_BASE + i
            i += 1
            # n_outer passed explicitly: run_one_H's own default is bound to
            # p15_hedging_sweep.N_OUTER at THAT module's def-time (300), not affected by the
            # hs.N_OUTER re-assignment above (Python binds default args once, at def time).
            per_n_old, per_n_new = run_one_H(H, rho, seed, n_outer=N_OUTER)
            slope_res = bootstrap_slope(per_n_new, N_VALUES, rng=np.random.default_rng(700 + i))
            predicted = 1 - 4 * H
            print(f"  --> slope={slope_res['point_slope']:.3f} "
                  f"CI={slope_res['bootstrap_ci_95']} predicted={predicted:.3f}")
            out["rows"].append({
                "H": H, "rho": rho, "seed": seed,
                "predicted_slope_1_minus_4H": predicted,
                "var_new_by_n": {str(n): float(per_n_new[n].var(ddof=1)) for n in N_VALUES},
                "mean_new_by_n": {str(n): float(per_n_new[n].mean()) for n in N_VALUES},
                "var_old_by_n": {str(n): float(per_n_old[n].var(ddof=1)) for n in N_VALUES},
                "mean_old_by_n": {str(n): float(per_n_old[n].mean()) for n in N_VALUES},
                "slope_fit": slope_res,
            })
            with open(os.path.join(RESULTS_DIR, "p15_rho_check_results.json"), "w") as f:
                json.dump(out, f, indent=2)
    print("Saved results/p15_rho_check_results.json")
