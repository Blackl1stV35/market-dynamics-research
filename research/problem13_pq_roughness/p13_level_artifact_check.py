# Problem 13: THIRD due-diligence follow-up (decisive test).
#
# p13_meshcheck (mesh refinement) and p13_burnin_check (restricting to the
# path's second half) both FAILED to explain away the worst-offending
# main-sweep case (H=0.20, theta=const 2.0): the P/Q Hhat gap did not shrink
# under either intervention.
#
# New hypothesis: theta=2 does not just shift the drift, it substantially
# raises V's operating level/equilibrium (b/kappa: 0.02 under P, and V_Q's
# realized mean ~4x higher, per p13_burnin_check's printed terminal means).
# The FULL-TRUNCATION Euler discretization (clipping V at 0 before every use)
# is a known source of scheme bias that is worst when paths spend a lot of
# time NEAR the zero floor -- i.e. the bias could be a function of the
# process's OPERATING LEVEL, not of theta/the measure change per se.
#
# Decisive test: compare TWO runs, BOTH under P (theta=None, NO Girsanov
# shift at all -- same measure, so Theorem 1 makes no prediction about them
# differing beyond estimator noise), one with the original low-b parameters
# (equilibrium b/kappa=0.02, spends more time near 0) and one with a raised
# b chosen so the equilibrium matches Q's realized operating level (~0.089).
# If the "high-b, still-P" run ALSO shows an elevated Hhat relative to the
# "low-b" run, by a similar margin to the original P-vs-Q_const_2.0 gap, this
# proves the effect is a LEVEL-dependent discretization artifact of the
# estimator/scheme -- unrelated to Girsanov/measure-equivalence, and NOT a
# counterexample to Theorem 1 (which was never about two DIFFERENT physical
# models, only about equivalent measures on the SAME model).

import json
import time
import numpy as np
from scipy import stats
import p13_lib as L

RESULTS_PATH = "results/p13_level_artifact_results.json"

N_STEPS = 4096
N_PATHS = 300
T = 1.0
J_LO, J_HI = 4, 10
H = 0.20
KAPPA, NU, V0_LOW = 2.0, 0.30, 0.04
B_LOW = 0.04       # equilibrium b/kappa = 0.02 (matches original P)
# b chosen so that the deterministic mean-reversion ODE dV/dt=b-kappa*V from
# V(0)=v0=0.04 reaches V(1)=0.089 at T=1 (Q_const_2.0's realized terminal
# mean, see p13_burnin_check_results.json): V(1)=b/k+(v0-b/k)e^{-k}, k=2.
B_HIGH = 0.1934    # equilibrium b/kappa = 0.0967, V(1) ~ 0.089 matching Q_const_2.0
SEED = 24680


def main():
    dt = T / N_STEPS
    rng = np.random.default_rng(SEED)
    t_start = time.time()

    _, V_low = L.simulate_volterra_sqrt(H, KAPPA, B_LOW, NU, V0_LOW, T, N_STEPS, N_PATHS,
                                         rng, theta_fn=None)
    _, V_high = L.simulate_volterra_sqrt(H, KAPPA, B_HIGH, NU, V0_LOW, T, N_STEPS, N_PATHS,
                                          rng, theta_fn=None)  # STILL theta=None -- pure P, no Girsanov at all

    Hhat_low = L.estimate_hurst_ensemble(V_low, dt, j_lo=J_LO, j_hi=J_HI)
    Hhat_high = L.estimate_hurst_ensemble(V_high, dt, j_lo=J_LO, j_hi=J_HI)
    tstat, pval = stats.ttest_ind(Hhat_low, Hhat_high, equal_var=False)

    out = {
        "description": "Decisive test: two P-only (theta=None, no Girsanov, "
                        "same measure) runs at different b (hence different "
                        "equilibrium operating level), otherwise identical. "
                        "A level-dependent gap here, with NO measure change "
                        "involved at all, proves the main-sweep's Q_const_2.0 "
                        "anomaly is a level-dependent discretization artifact, "
                        "not evidence against Theorem 1.",
        "H": H, "kappa": KAPPA, "nu": NU, "v0": V0_LOW,
        "b_low": B_LOW, "equilibrium_low": B_LOW / KAPPA,
        "b_high": B_HIGH, "equilibrium_high": B_HIGH / KAPPA,
        "n_steps": N_STEPS, "n_paths": N_PATHS, "seed": SEED,
        "mean_V_low_terminal": float(V_low[-1].mean()),
        "mean_V_high_terminal": float(V_high[-1].mean()),
        "Hhat_low_mean": float(Hhat_low.mean()), "Hhat_low_std": float(Hhat_low.std()),
        "Hhat_high_mean": float(Hhat_high.mean()), "Hhat_high_std": float(Hhat_high.std()),
        "diff_mean": float(Hhat_high.mean() - Hhat_low.mean()),
        "welch_t": float(tstat), "welch_p": float(pval),
        "runtime_sec": time.time() - t_start,
    }
    print(f"low-b  (equilibrium={out['equilibrium_low']:.3f}, terminal mean="
          f"{out['mean_V_low_terminal']:.4f}):  Hhat={out['Hhat_low_mean']:.4f}")
    print(f"high-b (equilibrium={out['equilibrium_high']:.3f}, terminal mean="
          f"{out['mean_V_high_terminal']:.4f}):  Hhat={out['Hhat_high_mean']:.4f}")
    print(f"diff={out['diff_mean']:+.4f}  p={pval:.4f}  "
          f"(compare to the original P-vs-Q_const_2.0 diff of +0.0392 at this H)")
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print("\nWrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
