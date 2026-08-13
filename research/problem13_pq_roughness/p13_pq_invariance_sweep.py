# Problem 13: main experiment. For a sweep of H and of Girsanov drift shifts
# theta (bounded constants and the classical Heston-style state-dependent
# market-price-of-volatility-risk theta_t = lambda*sqrt(V_t)/nu), simulate
# independent-path ENSEMBLES natively under P (theta=None) and natively under
# Q (drift-shifted SDE, fresh Q-Brownian noise -- i.e. genuinely sampling
# Law(V|Q), not reweighting a P-path), estimate the pathwise Hurst exponent
# per path via the validated structure-function estimator, and compare the
# two ensembles' distributions of Hhat.
#
# Also computes the empirical Radon-Nikodym normalization E_P[Z_T] for each
# theta spec, as a numerical Novikov/admissibility diagnostic (should be ~1
# for a genuine equivalent measure change).

import json
import time
import numpy as np
from scipy import stats
import p13_lib as L

RESULTS_PATH = "results/p13_pq_invariance_results.json"

N_STEPS = 4096
N_PATHS = 300
T = 1.0
J_LO, J_HI = 4, 10
H_GRID = [0.05, 0.10, 0.20, 0.30, 0.40]
KAPPA, B, NU, V0 = 2.0, 0.04, 0.30, 0.04
SEED = 20260813


def theta_specs():
    return {
        "P_native":        None,
        "Q_const_0.5":     lambda t, V: 0.5,
        "Q_const_-0.8":    lambda t, V: -0.8,
        "Q_const_2.0":     lambda t, V: 2.0,
        "Q_heston_0.5":    lambda t, V: 0.5 * np.sqrt(V) / NU,
        "Q_heston_1.5":    lambda t, V: 1.5 * np.sqrt(V) / NU,
        "Q_heston_-1.0":   lambda t, V: -1.0 * np.sqrt(V) / NU,
        "Q_sinusoid":      lambda t, V: 1.2 * np.sin(6.0 * t),
    }


def main():
    dt = T / N_STEPS
    rng = np.random.default_rng(SEED)
    specs = theta_specs()
    rows = []
    t_start = time.time()

    for H in H_GRID:
        # P ensemble computed once per H, reused as the baseline for every theta.
        _, V_P = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, N_STEPS, N_PATHS,
                                           rng, theta_fn=None)
        Hhat_P = L.estimate_hurst_ensemble(V_P, dt, j_lo=J_LO, j_hi=J_HI)

        for name, theta_fn in specs.items():
            if name == "P_native":
                continue
            _, V_Q = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, N_STEPS, N_PATHS,
                                               rng, theta_fn=theta_fn)
            Hhat_Q = L.estimate_hurst_ensemble(V_Q, dt, j_lo=J_LO, j_hi=J_HI)

            # Admissibility diagnostic: E_P[Z_T] along FRESH P-paths (same theta).
            _, _, Z_T = L.simulate_volterra_sqrt_with_z(H, KAPPA, B, NU, V0, T,
                                                         N_STEPS, N_PATHS, rng, theta_fn)

            tstat, pval = stats.ttest_ind(Hhat_P, Hhat_Q, equal_var=False)
            row = {
                "H_true": H, "theta_spec": name,
                "Hhat_P_mean": float(Hhat_P.mean()), "Hhat_P_std": float(Hhat_P.std()),
                "Hhat_Q_mean": float(Hhat_Q.mean()), "Hhat_Q_std": float(Hhat_Q.std()),
                "diff_mean": float(Hhat_Q.mean() - Hhat_P.mean()),
                "welch_t": float(tstat), "welch_p": float(pval),
                "EP_Z_T": float(Z_T.mean()), "std_Z_T": float(Z_T.std()),
                "V_Q_min": float(V_Q.min()), "V_Q_max": float(V_Q.max()),
                "n_paths": N_PATHS,
            }
            rows.append(row)
            print(f"H={H:.2f} {name:16s} Hhat_P={row['Hhat_P_mean']:.4f} "
                  f"Hhat_Q={row['Hhat_Q_mean']:.4f} diff={row['diff_mean']:+.4f} "
                  f"p={pval:.3f}  E[Z_T]={row['EP_Z_T']:.4f}")

    n_sig_05 = sum(1 for r in rows if r["welch_p"] < 0.05)
    out = {
        "description": "P vs Q ensemble Hurst-estimate comparison, sweep over "
                        "H and Girsanov drift specs (bounded const + Heston-style "
                        "state-dependent + sinusoidal).",
        "n_steps": N_STEPS, "n_paths": N_PATHS, "T": T, "j_lo": J_LO, "j_hi": J_HI,
        "kappa": KAPPA, "b": B, "nu": NU, "v0": V0, "seed": SEED,
        "H_grid": H_GRID, "theta_specs": list(specs.keys()),
        "n_trials": len(rows), "n_significant_at_0.05": n_sig_05,
        "rows": rows,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n{n_sig_05}/{len(rows)} trials significant at p<0.05 (expect ~{0.05*len(rows):.1f} by chance alone)")
    print("Wrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
