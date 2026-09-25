"""
Self-check of the estimators used in rd5 on SIMULATED data from the exactly linear system (no curvature), so that
a failure on real data cannot be blamed on a coding error.  Regimes: tau^2 = (1,1.3), (2.2,0.6), (0.5,2.0);
true (b,c) = (0.5,-0.3).  Also checks the S=2 estimator returns the true values from the exact population covariances
and that the weak-identification case (proportional variance changes) breaks down as theory says.
Output: results/rd0_estimator_selfcheck.json
"""
import json, os
import numpy as np
from rd_common import rigobon_eig2, rigobon_ls, moments_from_stats, mean_map_pq, OUT_DIR

b, c = 0.5, -0.3
A = np.array([[1, -b], [-c, 1]])
Ai = np.linalg.inv(A)
def popcov(su, sv): return Ai @ np.diag([su, sv]) @ Ai.T
out = {"true_bc": [b, c]}
regs = [(1.0, 1.3), (2.2, 0.6), (0.5, 2.0)]
covs = [popcov(*r) for r in regs]
out["population_S2_eig_(regimes0,1)"] = rigobon_eig2(covs[0], covs[1])
out["population_S2_eig_(regimes1,2)"] = rigobon_eig2(covs[1], covs[2])
out["population_S3_LS"] = rigobon_ls(covs)
# simulation: N per regime, sampling
rng = np.random.default_rng(1)
N = 300_000
sims = []
for s, (su, sv) in enumerate(regs):
    eta_r = rng.normal(0, np.sqrt(su), N); eta_f = rng.normal(0, np.sqrt(sv), N)
    yv = (eta_r + b * eta_f) / (1 - b * c); xv = (c * eta_r + eta_f) / (1 - b * c)
    sims.append(np.cov(yv, xv))
out["simulated_S2_eig_(0,1)_N=300k"] = rigobon_eig2(sims[0], sims[1])
out["simulated_S3_LS_N=300k"] = rigobon_ls(sims)
# weak identification: both variances scale by the same factor -> generalised eigenvalues coincide
for k in (2.0,):
    cw = [popcov(1.0, 1.0), popcov(k, k)]
    w = np.linalg.eigvals(np.linalg.solve(cw[0], cw[1]))
    out["proportional_variances_generalised_eigenvalues"] = [float(v) for v in np.real(w)]
# weak identification in finite samples: nearly proportional change (ratio 2.0 vs 2.0*(1+eps))
res = []
for eps in (0.0, 0.05, 0.2):
    bb = []
    for rep in range(200):
        cvs = []
        for (su, sv) in [(1.0, 1.0), (2.0, 2.0 * (1 + eps))]:
            eta_r = rng.normal(0, np.sqrt(su), 100_000); eta_f = rng.normal(0, np.sqrt(sv), 100_000)
            yv = (eta_r + b * eta_f) / (1 - b * c); xv = (c * eta_r + eta_f) / (1 - b * c)
            cvs.append(np.cov(yv, xv))
        e = rigobon_eig2(cvs[0], cvs[1])
        bb.append(np.nan if e is None else e["b"])
    bb = np.array(bb)
    res.append({"eps_flow_variance_ratio_excess": eps, "share_no_stable_solution": float(np.isnan(bb).mean()),
                "b_hat_quantiles_2.5_50_97.5": [float(v) for v in np.nanpercentile(bb, [2.5, 50, 97.5])]})
out["weak_identification_montecarlo_N=100k_per_regime_200_reps_(true_b=0.5)"] = res
# mean_map_pq self-check: population quadratic-free case gives p=q=0 from zero mean differences
m = np.zeros((2, 2))
out["mean_map_pq_with_zero_mean_differences"] = mean_map_pq(b, c, m, np.array(covs[:2]))
print(json.dumps(out, indent=1))
with open(os.path.join(OUT_DIR, "rd0_estimator_selfcheck.json"), "w") as fh:
    json.dump(out, fh, indent=2)
