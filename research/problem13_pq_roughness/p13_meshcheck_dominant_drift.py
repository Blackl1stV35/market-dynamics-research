# Problem 13: due-diligence follow-up. p13_pq_invariance_sweep.py's main sweep
# found MORE significant P-vs-Q Hhat differences than chance predicts (10/35 at
# p<0.05, vs ~1.8 expected), concentrated at LARGE-magnitude bounded drift
# specs (Q_const_2.0 significant at 4/5 H values, always Hhat_Q > Hhat_P).
#
# Mechanistic hypothesis (see attempt1.md Sec 5.1): drift terms I/II in the
# V_t-V_s expansion scale as h^{H+1/2} (SMOOTHER, hence asymptotically
# negligible next to the h^H martingale terms as h->0) -- but at a LARGE
# drift coefficient and FIXED finite mesh dt, this smoother term need not be
# negligible over the estimator's actual finite fit window, and would bias
# the apparent slope UPWARD (toward H+1/2), i.e. Hhat_Q > Hhat_P -- exactly
# the observed sign, every time. If this is right, the bias should SHRINK
# under mesh refinement (n_steps up, dt down), consistent with the continuum
# invariance theorem; if it does NOT shrink, that would be a serious problem
# for Theorem 1 itself (or a bug) and must be reported as such.
#
# This script re-runs the worst offender (H=0.20, theta=Q_const_2.0, the
# cleanly significant p=0.000 case) at THREE mesh resolutions and reports
# whether |diff_mean| / pooled-SE shrinks as n_steps grows.

import json
import time
import numpy as np
from scipy import stats
import p13_lib as L

RESULTS_PATH = "results/p13_meshcheck_results.json"

T = 1.0
H = 0.20
KAPPA, B, NU, V0 = 2.0, 0.04, 0.30, 0.04
N_PATHS = 300
SEED = 555

# (n_steps, j_lo, j_hi) -- j-window scaled to keep the SAME physical lag
# range [16 dt, 1024 dt]-ish fraction of T as N_STEPS=4096's (j_lo=4,j_hi=10)
CONFIGS = [
    (2048, 3, 9),
    (4096, 4, 10),
    (8192, 5, 11),
]


def theta_const_2(t, V):
    return 2.0


def main():
    rng = np.random.default_rng(SEED)
    rows = []
    t_start = time.time()
    for n_steps, j_lo, j_hi in CONFIGS:
        dt = T / n_steps
        _, V_P = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, n_steps, N_PATHS,
                                           rng, theta_fn=None)
        Hhat_P = L.estimate_hurst_ensemble(V_P, dt, j_lo=j_lo, j_hi=j_hi)
        _, V_Q = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, n_steps, N_PATHS,
                                           rng, theta_fn=theta_const_2)
        Hhat_Q = L.estimate_hurst_ensemble(V_Q, dt, j_lo=j_lo, j_hi=j_hi)
        tstat, pval = stats.ttest_ind(Hhat_P, Hhat_Q, equal_var=False)
        pooled_se = np.sqrt(Hhat_P.var(ddof=1) / len(Hhat_P) + Hhat_Q.var(ddof=1) / len(Hhat_Q))
        row = {
            "n_steps": n_steps, "dt": dt, "j_lo": j_lo, "j_hi": j_hi,
            "Hhat_P_mean": float(Hhat_P.mean()), "Hhat_Q_mean": float(Hhat_Q.mean()),
            "diff_mean": float(Hhat_Q.mean() - Hhat_P.mean()),
            "pooled_se": float(pooled_se),
            "diff_over_se": float((Hhat_Q.mean() - Hhat_P.mean()) / pooled_se),
            "welch_t": float(tstat), "welch_p": float(pval),
        }
        rows.append(row)
        print(f"n_steps={n_steps:5d} dt={dt:.6f}  Hhat_P={row['Hhat_P_mean']:.4f} "
              f"Hhat_Q={row['Hhat_Q_mean']:.4f}  diff={row['diff_mean']:+.4f}  "
              f"diff/SE={row['diff_over_se']:+.2f}  p={pval:.4f}")

    out = {
        "description": "Mesh-refinement check on the worst-offending main-sweep "
                        "case (H=0.20, theta=const 2.0): does the P/Q Hhat "
                        "difference shrink as dt->0, as the discretization-artifact "
                        "hypothesis predicts?",
        "H": H, "kappa": KAPPA, "b": B, "nu": NU, "v0": V0, "n_paths": N_PATHS,
        "seed": SEED, "rows": rows,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print("\nWrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
