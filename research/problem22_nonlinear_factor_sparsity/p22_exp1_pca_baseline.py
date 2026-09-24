"""
Experiment 1 (baseline / sanity check): replicate Uematsu-Yamagata's Proposition 3.2 on
synthetic data -- confirm PCA's rotation matrix Q is (near-)upper-triangular, i.e. the
strong-into-weak contamination entry Q_21 shrinks at rate ~ N^{alpha2-alpha1} = N^{-zeta}
as N grows, while Q_12 (weak-into-strong) stays O(1). Also directly checks the sparsity
-preservation diagnostic: median |lambda_tilde_{i2}| on stocks that are on the strong
support but off the weak support should shrink with N.

This must hold BEFORE the autoencoder comparison (Experiment 2) is trusted -- if this
baseline doesn't replicate, the DGP/estimator code has a bug and nothing downstream is
meaningful.
"""
import json
import numpy as np
from p22_common import simulate_dgp, pca_estimate, rotation_Q, align_and_orient, contamination_stat

ALPHA1, ALPHA2 = 0.9, 0.6
ZETA = ALPHA1 - ALPHA2
SIGMA_E = 0.4
T = 2000
N_GRID = [200, 500, 1000, 2000, 4000]
N_SEEDS = 8

results = {"alpha1": ALPHA1, "alpha2": ALPHA2, "zeta": ZETA, "sigma_e": SIGMA_E, "T": T,
           "n_seeds": N_SEEDS, "by_N": {}}

for N in N_GRID:
    Q21_list, Q12_list, Q11_list, Q22_list = [], [], [], []
    contam_median_list = []
    for seed in range(N_SEEDS):
        dgp = simulate_dgp(N, T, ALPHA1, ALPHA2, SIGMA_E, seed=1000 * N + seed)
        Ftilde, Lambda_tilde, eigvals = pca_estimate(dgp["X"], r=2)
        perm, signs, corr = align_and_orient(Ftilde, dgp["F0"])
        Ftilde_o = Ftilde[:, perm] * signs[None, :]
        Lambda_tilde_o = Lambda_tilde[:, perm] * signs[None, :]

        Q = rotation_Q(Ftilde_o, dgp["F0"])  # (2,2), row=est factor, col=true factor
        Q11_list.append(Q[0, 0]); Q12_list.append(Q[0, 1])
        Q21_list.append(Q[1, 0]); Q22_list.append(Q[1, 1])

        strong_only = np.setdiff1d(dgp["supp1"], dgp["supp2"])
        stat = contamination_stat(Lambda_tilde_o[:, 1], set(dgp["supp2"].tolist()),
                                   strong_only, dgp["Lambda0"][:, 0])
        contam_median_list.append(stat["median"])

    results["by_N"][str(N)] = dict(
        Q21_mean=float(np.mean(Q21_list)), Q21_median=float(np.median(np.abs(Q21_list))),
        Q21_all=[float(x) for x in Q21_list],
        Q12_mean=float(np.mean(Q12_list)), Q12_median=float(np.median(np.abs(Q12_list))),
        Q11_mean=float(np.mean(Q11_list)), Q22_mean=float(np.mean(Q22_list)),
        contam_median_of_medians=float(np.median(contam_median_list)),
        contam_medians_all=[float(x) for x in contam_median_list],
    )
    print(f"N={N:5d}  |Q21| median={results['by_N'][str(N)]['Q21_median']:.4f}  "
          f"|Q12| median={results['by_N'][str(N)]['Q12_median']:.4f}  "
          f"contam(lam_tilde_i2 on strong-only) median={results['by_N'][str(N)]['contam_median_of_medians']:.4f}")

# Fit log|Q21_median| ~ a + (-zeta_hat) * log(N) across the N grid to check the predicted rate
logN = np.log(np.array(N_GRID, dtype=float))
logQ21 = np.log(np.array([results["by_N"][str(N)]["Q21_median"] for N in N_GRID]))
slope, intercept = np.polyfit(logN, logQ21, 1)
results["fitted_Q21_decay_exponent"] = float(slope)
results["theoretical_exponent"] = float(-ZETA)
print(f"\nFitted decay exponent of |Q21| vs N: {slope:.3f}  (theory predicts {-ZETA:.3f})")

# Same fit for the direct sparsity-preservation diagnostic
logC = np.log(np.array([max(results["by_N"][str(N)]["contam_median_of_medians"], 1e-12) for N in N_GRID]))
slope_c, intercept_c = np.polyfit(logN, logC, 1)
results["fitted_contamination_decay_exponent"] = float(slope_c)
print(f"Fitted decay exponent of contam(lambda_tilde_i2) vs N: {slope_c:.3f}")

with open("results/p22_exp1_pca_baseline.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nWrote results/p22_exp1_pca_baseline.json")
