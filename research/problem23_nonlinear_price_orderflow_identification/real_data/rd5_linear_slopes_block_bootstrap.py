"""
Real-data scoping, step 5: estimate the LINEAR structural slopes of Theorem A
        y = b x + eta_r  (return responds to flow),   x = c y + eta_f  (flow responds to return)
by Rigobon heteroskedasticity identification under each regime design, with a block bootstrap
(non-overlapping blocks of 3 UTC days; B = 1000 for S = 2 designs, 500 for S = 3 designs), pooled and by calendar year.

Coordinates: x/sd_x and y/sd_y (sd over the stratum's valid bars), so b~, c~ are dimensionless and b~ c~ = b c.
S = 2: closed-form generalised-eigenvector solution of Sigma_1^{-1} Sigma_2 with the stability condition |bc| < 1
       choosing between the two labellings of the eigenvectors (the other labelling gives 1/(bc)).
S = 3: least squares on the 3S covariance elements (over-identified: 9 equations, 8 unknowns); the three pairwise
       S = 2 solutions (0-1, 0-2, 1-2) are also reported as a stability-across-regime-pairs diagnostic.
Also reported, as DIAGNOSTICS ONLY (not as curvature estimates):
   * the OLS slopes of y on x and x on y in the same coordinates (simultaneity-biased reference),
   * the Proposition D mean-channel output (p~, q~) obtained from regime-mean differences (regimes first and last),
   * the structural-shock mean differences  E[eta_f]_last - E[eta_f]_first  in units of the pooled structural sd.
Sensitivities (pooled sample): USD-weighted flow, 7-day blocks, exact-zero-return bars removed, winsorised at the
99.9th percentile of |x| and |y|.
Output: results/rd5_linear_slopes_block_bootstrap.json
"""
import json
import os
import time

import numpy as np

from rd_common import build, moments_from_stats, rigobon_eig2, rigobon_ls, mean_map_pq, OUT_DIR
from rd_designs import (DESIGN_NAMES, make_labels, year_days, stats_for, block_sums, boot_stats, standardise)

STRATA = ("pooled", 2023, 2024, 2025, 2026)


def est_one(cov, mean, R):
    if R == 2:
        e = rigobon_eig2(cov[0], cov[1])
    else:
        e = rigobon_ls([cov[i] for i in range(R)])
    if e is None:
        return None
    b, c = e["b"], e["c"]
    A = np.array([[1.0, -b], [-c, 1.0]])
    tr2 = np.array([np.diag(A @ cov[s] @ A.T) for s in range(R)])     # structural variances (price shock, flow shock)
    out = {"b": b, "c": c, "bc": b * c}
    try:
        p, q = mean_map_pq(b, c, mean, cov)
    except np.linalg.LinAlgError:
        p, q = np.nan, np.nan
    out["p_diag"], out["q_diag"] = p, q
    dEy, dEx = mean[-1][0] - mean[0][0], mean[-1][1] - mean[0][1]
    dmf, dmr = dEx - c * dEy, dEy - b * dEx
    tau_f = np.sqrt(0.5 * (tr2[0][1] + tr2[-1][1])) if np.all(tr2[[0, -1]][:, 1] > 0) else np.nan
    tau_r = np.sqrt(0.5 * (tr2[0][0] + tr2[-1][0])) if np.all(tr2[[0, -1]][:, 0] > 0) else np.nan
    out["dm_flow_shock_over_sd"] = dmf / tau_f
    out["dm_return_shock_over_sd"] = dmr / tau_r
    out["tau_r_ratio_last_over_first"] = float(np.sqrt(tr2[-1][0] / tr2[0][0])) if tr2[0][0] > 0 and tr2[-1][0] > 0 else np.nan
    out["tau_f_ratio_last_over_first"] = float(np.sqrt(tr2[-1][1] / tr2[0][1])) if tr2[0][1] > 0 and tr2[-1][1] > 0 else np.nan
    if R == 3:
        out["resid_rms"] = e["resid_rms"]
    return out


def summarise(draws, key):
    a = np.array([d[key] for d in draws if d is not None and np.isfinite(d[key])])
    if len(a) < 20:
        return None
    return {"median": float(np.median(a)), "CI95": [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))],
            "sd": float(a.std()), "n_draws": int(len(a))}


def run_case(daily, dmask, sy, sx, R, rng, B, block_days, with_pairs=True):
    tot = daily[dmask].sum(0)
    if np.any(tot[:, 0] < 2000):
        return {"skipped": "regime with < 2000 bars", "n_per_regime": [int(v) for v in tot[:, 0]]}
    _, mean, cov = moments_from_stats(standardise(tot, sy, sx))
    point = est_one(cov, mean, R)
    blocks = block_sums(daily, dmask, block_days)
    Sb = boot_stats(blocks, B, rng)
    _, mean_b, cov_b = moments_from_stats(standardise(Sb, sy, sx))
    draws = [est_one(cov_b[i], mean_b[i], R) for i in range(B)]
    rec = {"n_per_regime": [int(v) for v in tot[:, 0]], "n_blocks": int(blocks.shape[0]), "B": B,
           "point": point, "share_boot_draws_with_stable_solution": float(np.mean([d is not None for d in draws]))}
    for k in ("b", "c", "bc", "p_diag", "q_diag", "dm_flow_shock_over_sd", "dm_return_shock_over_sd",
              "tau_r_ratio_last_over_first", "tau_f_ratio_last_over_first"):
        rec[f"boot_{k}"] = summarise(draws, k)
    # OLS reference in the same coordinates (pooled over the design's regimes, no regime demeaning beyond overall)
    rec["ols_reference_(y_on_x, x_on_y)"] = None
    if with_pairs and R == 3:
        rec["pairs"] = {}
        for i, j in ((0, 1), (0, 2), (1, 2)):
            sub = lambda c_, m_: (c_[[i, j]], m_[[i, j]])
            cp, mp = sub(cov, mean)
            pp = est_one(cp, mp, 2)
            dr = []
            for bi in range(B):
                cb, mb = sub(cov_b[bi], mean_b[bi])
                dr.append(est_one(cb, mb, 2))
            rec["pairs"][f"{i}-{j}"] = {"point": None if pp is None else {"b": pp["b"], "c": pp["c"], "bc": pp["bc"]},
                                        "boot_b": summarise(dr, "b"), "boot_c": summarise(dr, "c"),
                                        "share_boot_draws_with_stable_solution": float(np.mean([d is not None for d in dr]))}
    return rec


def main():
    t0 = time.time()
    res = {"settings": {"block_days": 3, "B_S2": 1000, "B_S3": 500, "strata": [str(s) for s in STRATA]}}
    for si, sym in enumerate(("BTCUSDT", "ETHUSDT")):
        Bd = build(sym)
        t, y, x, xu, valid = Bd["t"], Bd["y"], Bd["x"], Bd["x_usd"], Bd["valid"]
        L, _meta = make_labels(t, y, valid)
        day, nd, yr_day = year_days(t)
        yr_row = yr_day[day]
        res[sym] = {"designs": {}, "sensitivity_pooled": {}}
        for k, name in enumerate(DESIGN_NAMES):
            lab, R = L[name]
            daily = stats_for(lab, R, day, nd, valid, y, x)
            res[sym]["designs"][name] = {"n_regimes": R}
            for s_i, st in enumerate(STRATA):
                dmask = np.ones(nd, bool) if st == "pooled" else (yr_day == st)
                rows = valid if st == "pooled" else (valid & (yr_row == st))
                sy, sx = float(y[rows].std()), float(x[rows].std())
                rng = np.random.default_rng(np.random.SeedSequence([20260926, 5, k, s_i, si]))
                B = 1000 if R == 2 else 500
                r = run_case(daily, dmask, sy, sx, R, rng, B, 3)
                r["scales_sd_return_sd_flow"] = [sy, sx]
                # OLS reference on the stratum's valid bars in the design's regimes
                m = rows & (lab >= 0)
                ys, xs = y[m] / sy, x[m] / sx
                r["ols_reference_(y_on_x, x_on_y)"] = [float(np.cov(ys, xs)[0, 1] / xs.var(ddof=1)), float(np.cov(ys, xs)[0, 1] / ys.var(ddof=1))]
                res[sym]["designs"][name][str(st)] = r
            print(sym, name, f"{time.time() - t0:.0f}s", flush=True)
        # ---- sensitivities, pooled sample, four designs
        sens_designs = ("sessions3", "asia_vs_us2", "weekend2", "trailvol_extremes2")
        q999_y, q999_x = np.quantile(np.abs(y[valid]), 0.999), np.quantile(np.abs(x[valid]), 0.999)
        variants = {
            "usd_weighted_flow": dict(x=xu, valid=valid, y=y, blocks=3),
            "blocks_7_days": dict(x=x, valid=valid, y=y, blocks=7),
            "exact_zero_return_bars_removed": dict(x=x, valid=valid & (y != 0), y=y, blocks=3),
            "winsorised_99.9pct": dict(x=np.clip(x, -q999_x, q999_x), valid=valid, y=np.clip(y, -q999_y, q999_y), blocks=3),
        }
        for vname, v in variants.items():
            res[sym]["sensitivity_pooled"][vname] = {}
            for name in sens_designs:
                lab, R = L[name]
                daily = stats_for(lab, R, day, nd, v["valid"], v["y"], v["x"])
                rows = v["valid"]
                sy, sx = float(v["y"][rows].std()), float(v["x"][rows].std())
                rng = np.random.default_rng(np.random.SeedSequence([20260926, 55, DESIGN_NAMES.index(name), len(vname), si]))
                B = 1000 if R == 2 else 500
                r = run_case(daily, np.ones(nd, bool), sy, sx, R, rng, B, v["blocks"], with_pairs=False)
                res[sym]["sensitivity_pooled"][vname][name] = r
            print(sym, "sens", vname, f"{time.time() - t0:.0f}s", flush=True)
        del Bd, y, x, xu, t, valid, L
    with open(os.path.join(OUT_DIR, "rd5_linear_slopes_block_bootstrap.json"), "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
