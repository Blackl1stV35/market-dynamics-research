"""
Real-data scoping, step 3: for each regime design compute
  (a) regime variances of returns and flow and the Rigobon rank-condition diagnostics
      (reduced-form variance ratios; the two generalised eigenvalues of Sigma_1^{-1} Sigma_2, which ARE the
       structural variance ratios of the price shock and the flow shock across the two regimes; the rank condition
       sigma2_r,s sigma2_f,s' - sigma2_r,s' sigma2_f,s != 0  is  lambda_price != lambda_flow),
  (b) regime MEANS of flow and returns (mean / regime sd) and the standardised regime-mean differences
      d_x = (mean_x,j - mean_x,i)/sqrt((Var_i+Var_j)/2), likewise d_y  (Proposition D's drift-sensitive quantities),
  (c) single-observation / single-day dominance within each regime,
each with a block bootstrap (non-overlapping blocks of 3 UTC days, B = 1000) for the pooled sample and for each
calendar year (2026 = January to August only, a partial year).
Output: results/rd3_regime_variances_and_means.json
"""
import json
import os
import time

import numpy as np

from rd_common import build, moments_from_stats, OUT_DIR
from rd_designs import (DESIGN_NAMES, make_labels, year_days, stats_for, block_sums, boot_stats, standardise)

B_BOOT = 1000
BLOCK_DAYS = 3
STRATA = ("pooled", 2023, 2024, 2025, 2026)


def eig2_batch(cov1, cov2):
    """generalised eigenvalues of cov1^{-1} cov2 for arrays (...,2,2); returns (lam_lo, lam_hi, is_real)"""
    M = np.linalg.solve(cov1, cov2)
    tr = M[..., 0, 0] + M[..., 1, 1]
    det = M[..., 0, 0] * M[..., 1, 1] - M[..., 0, 1] * M[..., 1, 0]
    disc = tr * tr - 4 * det
    real = disc >= 0
    sq = np.sqrt(np.where(real, disc, 0.0))
    return (tr - sq) / 2, (tr + sq) / 2, real


def q(a, qs=(2.5, 50, 97.5)):
    a = a[np.isfinite(a)]
    return [float(v) for v in np.percentile(a, qs)] if len(a) else [None, None, None]


def analyse(daily, dmask, sy, sx, R, rng):
    tot = daily[dmask].sum(0)                                   # (R, 6)
    n_reg = tot[:, 0]
    rec = {"n_per_regime": [int(v) for v in n_reg]}
    if np.any(n_reg < 2000):
        rec["skipped"] = "a regime has fewer than 2000 valid bars"
        return rec
    Tt = standardise(tot, sy, sx)
    _, mean, cov = moments_from_stats(Tt)                        # standardised coordinates (overall sd = 1)
    blocks = block_sums(daily, dmask, BLOCK_DAYS)
    Sb = boot_stats(blocks, B_BOOT, rng)
    _, mean_b, cov_b = moments_from_stats(standardise(Sb, sy, sx))
    rec["n_blocks"] = int(blocks.shape[0])
    regs = []
    for r in range(R):
        vy, vx = cov[r][0, 0], cov[r][1, 1]
        day_yy = daily[dmask][:, r, 3]
        day_xx = daily[dmask][:, r, 5]
        regs.append({
            "sd_return_raw": float(np.sqrt(vy) * sy), "sd_flow_raw": float(np.sqrt(vx) * sx),
            "var_return_std_units": float(vy), "var_flow_std_units": float(vx),
            "corr_flow_return": float(cov[r][0, 1] / np.sqrt(vy * vx)),
            "mean_return_over_regime_sd": float(mean[r][0] / np.sqrt(vy)), "mean_flow_over_regime_sd": float(mean[r][1] / np.sqrt(vx)),
            "mean_flow_over_regime_sd_boot_CI95": q(mean_b[:, r, 1] / np.sqrt(cov_b[:, r, 1, 1])),
            "mean_return_over_regime_sd_boot_CI95": q(mean_b[:, r, 0] / np.sqrt(cov_b[:, r, 0, 0])),
            "max_single_day_share_of_sum_return_sq": float(day_yy.max() / day_yy.sum()),
            "max_single_day_share_of_sum_flow_sq": float(day_xx.max() / day_xx.sum()),
        })
    rec["regimes"] = regs
    pairs = [(i, j) for i in range(R) for j in range(i + 1, R)]
    prs = {}
    for i, j in pairs:
        vy = lambda c, k: c[..., k, 0, 0]
        vx = lambda c, k: c[..., k, 1, 1]
        pool_y = np.sqrt((vy(cov, i) + vy(cov, j)) / 2)
        pool_x = np.sqrt((vx(cov, i) + vx(cov, j)) / 2)
        dy = (mean[j][0] - mean[i][0]) / pool_y
        dx = (mean[j][1] - mean[i][1]) / pool_x
        pool_yb = np.sqrt((vy(cov_b, i) + vy(cov_b, j)) / 2)
        pool_xb = np.sqrt((vx(cov_b, i) + vx(cov_b, j)) / 2)
        dyb = (mean_b[:, j, 0] - mean_b[:, i, 0]) / pool_yb
        dxb = (mean_b[:, j, 1] - mean_b[:, i, 1]) / pool_xb
        lam_lo, lam_hi, real0 = eig2_batch(cov[i][None], cov[j][None])
        lb_lo, lb_hi, realb = eig2_batch(cov_b[:, i], cov_b[:, j])
        gap = np.log(lam_hi[0]) - np.log(lam_lo[0]) if lam_lo[0] > 0 else np.nan
        gap_b = np.where(realb & (lb_lo > 0), np.log(np.where(lb_hi > 0, lb_hi, np.nan)) - np.log(np.where(lb_lo > 0, lb_lo, np.nan)), np.nan)
        ratio_y = cov[j][0, 0] / cov[i][0, 0]
        ratio_x = cov[j][1, 1] / cov[i][1, 1]
        ratio_yb = cov_b[:, j, 0, 0] / cov_b[:, i, 0, 0]
        ratio_xb = cov_b[:, j, 1, 1] / cov_b[:, i, 1, 1]
        prs[f"{i}-{j}"] = {
            "var_ratio_return": float(ratio_y), "var_ratio_return_CI95": q(ratio_yb),
            "var_ratio_flow": float(ratio_x), "var_ratio_flow_CI95": q(ratio_xb),
            "log_ratio_of_ratios_flow_over_return": float(np.log(ratio_x) - np.log(ratio_y)),
            "log_ratio_of_ratios_CI95": q(np.log(ratio_xb) - np.log(ratio_yb)),
            "generalised_eigenvalues_lo_hi": [float(lam_lo[0]), float(lam_hi[0])] if bool(real0[0]) else None,
            "eigenvalue_lo_boot_CI95": q(np.where(realb, lb_lo, np.nan)), "eigenvalue_hi_boot_CI95": q(np.where(realb, lb_hi, np.nan)),
            "log_eigenvalue_gap": float(gap) if np.isfinite(gap) else None,
            "log_eigenvalue_gap_boot_(2.5,50,97.5)": q(gap_b),
            "share_boot_draws_with_complex_or_nonpositive_eigenvalues": float(1 - np.mean(realb & (lb_lo > 0))),
            "d_flow_mean_diff_over_sd": float(dx), "d_flow_boot_CI95": q(dxb), "d_flow_boot_sd": float(np.std(dxb)),
            "d_return_mean_diff_over_sd": float(dy), "d_return_boot_CI95": q(dyb), "d_return_boot_sd": float(np.std(dyb)),
            # standardised variance differences (overall sd = 1) used by the tolerance formula
            "delta_var_return_std_units": float(cov[j][0, 0] - cov[i][0, 0]),
            "delta_var_flow_std_units": float(cov[j][1, 1] - cov[i][1, 1]),
            "delta_mean_return_std_units": float(mean[j][0] - mean[i][0]), "delta_mean_flow_std_units": float(mean[j][1] - mean[i][1]),
        }
    rec["pairs"] = prs
    return rec


def main():
    t0 = time.time()
    res = {"settings": {"B_boot": B_BOOT, "block_days": BLOCK_DAYS, "strata": [str(s) for s in STRATA],
                        "note": "2026 = 2026-01-01..2026-08-31 (partial year); standardised coordinates: x/sd_x, y/sd_y with sd over the stratum's valid bars"}}
    for sym in ("BTCUSDT", "ETHUSDT"):
        Bd = build(sym)
        t, y, x, valid = Bd["t"], Bd["y"], Bd["x"], Bd["valid"]
        L, meta = make_labels(t, y, valid)
        day, nd, yr_day = year_days(t)
        yr_row = yr_day[day]
        res[sym] = {"label_meta": meta, "designs": {}}
        for k, name in enumerate(DESIGN_NAMES):
            lab, R = L[name]
            daily = stats_for(lab, R, day, nd, valid, y, x)
            res[sym]["designs"][name] = {"n_regimes": R}
            for s_i, st in enumerate(STRATA):
                dmask = np.ones(nd, bool) if st == "pooled" else (yr_day == st)
                rows = valid & (yr_row == st) if st != "pooled" else valid
                sy, sx = float(y[rows].std()), float(x[rows].std())
                rng = np.random.default_rng(np.random.SeedSequence([20260926, 3, k, s_i, 0 if sym == "BTCUSDT" else 1]))
                res[sym]["designs"][name][str(st)] = analyse(daily, dmask, sy, sx, R, rng)
            print(sym, name, f"{time.time() - t0:.0f}s", flush=True)
        del Bd, y, x, t, valid, L
    with open(os.path.join(OUT_DIR, "rd3_regime_variances_and_means.json"), "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
