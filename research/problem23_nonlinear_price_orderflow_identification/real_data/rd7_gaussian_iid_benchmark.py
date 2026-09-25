"""
Real-data scoping, benchmark: how wide would the 95% interval for b~ be if the shocks were i.i.d. Gaussian with the
SAME sample sizes and the SAME estimated structural variance ratios (generalised eigenvalues) as each observed two-regime
design?  Compared with the block-bootstrap widths of rd5, the ratio measures how much of the weak identification comes
from the small variance contrast (which iid Gaussian noise would also show) and how much from heavy tails and
dependence (which it would not).  True (b~, c~) = (0.45, 0.20) is an arbitrary reference in the range rd5 reports.
Sample covariances are drawn from the exact Wishart law (no simulation of individual bars).
Output: results/rd7_gaussian_iid_benchmark.json
"""
import json
import os

import numpy as np
from scipy.stats import wishart

from rd_common import rigobon_eig2, OUT_DIR

r3 = json.load(open(os.path.join(OUT_DIR, "rd3_regime_variances_and_means.json")))
r5 = json.load(open(os.path.join(OUT_DIR, "rd5_linear_slopes_block_bootstrap.json")))
b0, c0 = 0.45, 0.20
A = np.array([[1, -b0], [-c0, 1]])
Ai = np.linalg.inv(A)
rng = np.random.default_rng(np.random.SeedSequence([20260926, 7]))
REPS = 400
out = {"true_b_c": [b0, c0], "reps": REPS, "rows": []}
for sym in ("BTCUSDT", "ETHUSDT"):
    for dn in ("asia_vs_us2", "weekend2", "trailvol_extremes2", "topofhour2", "funding2"):
        e3 = r3[sym]["designs"][dn]["pooled"]
        p = e3["pairs"]["0-1"]
        lo, hi = p["generalised_eigenvalues_lo_hi"]
        n0, n1 = e3["n_per_regime"]
        e5 = r5[sym]["designs"][dn]["pooled"]
        real_w = e5["boot_b"]["CI95"][1] - e5["boot_b"]["CI95"][0]
        rec = {"sym": sym, "design": dn, "eigenvalues_lo_hi": [lo, hi], "n": [n0, n1], "real_bootstrap_width_b": real_w}
        for lab, (lam_r, lam_f) in (("price_shock_ratio=lo,flow_shock_ratio=hi", (lo, hi)), ("price_shock_ratio=hi,flow_shock_ratio=lo", (hi, lo))):
            S1 = Ai @ np.diag([1.0, 1.0]) @ Ai.T
            S2 = Ai @ np.diag([lam_r, lam_f]) @ Ai.T
            bh = []
            for _ in range(REPS):
                c1 = wishart.rvs(df=n0 - 1, scale=S1 / (n0 - 1), random_state=rng)
                c2 = wishart.rvs(df=n1 - 1, scale=S2 / (n1 - 1), random_state=rng)
                r = rigobon_eig2(c1, c2)
                bh.append(np.nan if r is None else r["b"])
            bh = np.array(bh)
            q = np.nanpercentile(bh, [2.5, 50, 97.5])
            rec[lab] = {"b_hat_2.5_50_97.5": [float(v) for v in q], "width": float(q[2] - q[0]), "share_no_stable_solution": float(np.isnan(bh).mean())}
        rec["real_width_over_gaussian_width_(labelling 1)"] = real_w / rec["price_shock_ratio=lo,flow_shock_ratio=hi"]["width"]
        out["rows"].append(rec)
        print(sym, dn, [round(lo, 3), round(hi, 3)], round(real_w, 2), round(rec["price_shock_ratio=lo,flow_shock_ratio=hi"]["width"], 3), flush=True)
with open(os.path.join(OUT_DIR, "rd7_gaussian_iid_benchmark.json"), "w") as fh:
    json.dump(out, fh, indent=1)
