# Problem 13: second due-diligence follow-up (see p13_meshcheck_dominant_drift.py
# first). Mesh refinement alone did NOT cleanly shrink the worst-offending
# main-sweep bias (H=0.20, theta=const 2.0) -- it went 0.049 -> 0.017 -> 0.035
# across n_steps=2048/4096/8192, not monotone.
#
# Revised mechanistic hypothesis: a LARGE constant theta does not just add a
# small local perturbation -- it shifts V's own equilibrium level substantially
# (solving b-kappa*V+nu*theta*sqrt(V)=0 at theta=2 here gives V*~0.127 vs the
# shared initial condition v0=0.04, a >3x jump), so V's path under Q carries a
# genuine, GLOBAL, near-deterministic TRANSIENT from v0 toward the new
# equilibrium, concentrated in early time. A naive full-path [0,T] dyadic
# structure-function estimate mixes this (transient, non-stationary, ODE-like)
# component in with the genuine local H-scaling -- a finite-sample estimation
# artifact, not a violation of the pathwise a.s. theorem (which concerns local,
# asymptotic-in-lag behavior, not a whole finite-horizon record dominated by a
# large mean-shift transient). Prediction: if this is the mechanism, estimating
# Hhat on the SECOND HALF of the path only (letting the transient largely decay
# first) should sharply shrink the P/Q gap, at FIXED mesh (n_steps=4096).

import json
import time
import numpy as np
from scipy import stats
import p13_lib as L

RESULTS_PATH = "results/p13_burnin_check_results.json"

N_STEPS = 4096
N_PATHS = 300
T = 1.0
J_LO, J_HI = 4, 10
H = 0.20
KAPPA, B, NU, V0 = 2.0, 0.04, 0.30, 0.04
SEED = 909


def theta_const_2(t, V):
    return 2.0


def main():
    dt = T / N_STEPS
    rng = np.random.default_rng(SEED)
    t_start = time.time()

    _, V_P = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, N_STEPS, N_PATHS,
                                       rng, theta_fn=None)
    _, V_Q = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, N_STEPS, N_PATHS,
                                       rng, theta_fn=theta_const_2)

    print(f"mean V_P(T)={V_P[-1].mean():.4f}  mean V_Q(T)={V_Q[-1].mean():.4f}  "
          f"(v0={V0}, predicted Q-equilibrium ~0.127)")

    rows = []
    for label, sl in [("full_path_[0,T]", slice(0, N_STEPS + 1)),
                       ("second_half_[T/2,T]", slice(N_STEPS // 2, N_STEPS + 1)),
                       ("last_quarter_[3T/4,T]", slice(3 * N_STEPS // 4, N_STEPS + 1))]:
        Hhat_P = L.estimate_hurst_ensemble(V_P[sl], dt, j_lo=J_LO, j_hi=J_HI)
        Hhat_Q = L.estimate_hurst_ensemble(V_Q[sl], dt, j_lo=J_LO, j_hi=J_HI)
        tstat, pval = stats.ttest_ind(Hhat_P, Hhat_Q, equal_var=False)
        row = {
            "segment": label, "n_obs": sl.stop - sl.start,
            "Hhat_P_mean": float(Hhat_P.mean()), "Hhat_Q_mean": float(Hhat_Q.mean()),
            "diff_mean": float(Hhat_Q.mean() - Hhat_P.mean()),
            "welch_t": float(tstat), "welch_p": float(pval),
        }
        rows.append(row)
        print(f"{label:24s} Hhat_P={row['Hhat_P_mean']:.4f} Hhat_Q={row['Hhat_Q_mean']:.4f} "
              f"diff={row['diff_mean']:+.4f}  p={pval:.4f}")

    out = {
        "description": "Burn-in check: does restricting the structure-function "
                        "estimator to the second half / last quarter of the path "
                        "(letting a large-theta equilibrium-shift transient decay) "
                        "shrink the P/Q Hhat gap at FIXED mesh (n_steps=4096)?",
        "H": H, "kappa": KAPPA, "b": B, "nu": NU, "v0": V0, "n_paths": N_PATHS,
        "n_steps": N_STEPS, "seed": SEED,
        "mean_V_P_terminal": float(V_P[-1].mean()), "mean_V_Q_terminal": float(V_Q[-1].mean()),
        "rows": rows,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print("\nWrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
