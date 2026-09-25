"""
Real-data scoping, steps 2 (+ hygiene): build the 1-minute signed-flow proxy and log returns, exclude filler and gap
bars explicitly, and audit the data for the failure modes this project has been burnt by (calendar holes, filler
rows, duplicates, partial years, single-observation dominance).  No regimes, no estimation here.
Output: results/rd2_proxies_and_hygiene.json
"""
import json
import os

import numpy as np

from rd_common import build, OUT_DIR, MS_DAY, day_index, year_of, utc


def moments(a):
    m, s = a.mean(), a.std()
    z = (a - m) / s
    return {"mean": float(m), "sd": float(s), "skew": float((z**3).mean()), "excess_kurtosis": float((z**4).mean() - 3),
            "mean_over_sd": float(m / s), "median_abs": float(np.median(np.abs(a)))}


res = {}
for sym in ("BTCUSDT", "ETHUSDT"):
    B = build(sym)
    t, y, x, xu, v, cnt, valid, filler = B["t"], B["y"], B["x"], B["x_usd"], B["vol"], B["count"], B["valid"], B["filler"]
    n = len(t)
    r = {"accounting": B["acct"]}
    # ---- calendar
    days = day_index(t)
    d0, d1 = days.min(), days.max()
    rows_per_day = np.bincount(days - d0, minlength=d1 - d0 + 1)
    r["calendar"] = {"first_utc": utc(t[0]), "last_utc": utc(t[-1]), "n_calendar_days": int(d1 - d0 + 1),
                     "days_with_rows_ne_1440": int((rows_per_day != 1440).sum()),
                     "rows_per_day_min_max": [int(rows_per_day.min()), int(rows_per_day.max())],
                     "duplicate_timestamps": int(n - len(np.unique(t))),
                     "timestamps_strictly_increasing": bool(np.all(np.diff(t) > 0)),
                     "diff_values_ms_not_60000": int((np.diff(t) != 60_000).sum()),
                     "expected_rows_if_complete": int((d1 - d0 + 1) * 1440)}
    # ---- duplicates of whole bars (stale copies) with volume > 0
    raw = np.load(os.path.join(r"D:\market-dynamics-research\data\crypto_bookdepth", f"{sym}_perp_1m.npz"), allow_pickle=False)
    same = ((raw["open"][1:] == raw["open"][:-1]) & (raw["high"][1:] == raw["high"][:-1]) & (raw["low"][1:] == raw["low"][:-1]) &
            (raw["close"][1:] == raw["close"][:-1]) & (raw["volume"][1:] == raw["volume"][:-1]) &
            (raw["taker_buy"][1:] == raw["taker_buy"][:-1]) & (raw["count"][1:] == raw["count"][:-1]))
    r["duplicated_consecutive_bars_(identical_OHLC_volume_takerbuy_count)"] = {"all": int(same.sum()), "with_volume_gt0": int((same & (raw["volume"][1:] > 0)).sum())}
    del raw
    # ---- filler by year, weekend share, days
    yr = year_of(t)
    dow = ((t // MS_DAY) + 3) % 7                       # 1970-01-01 was Thursday -> Monday = 0
    wk = dow >= 5
    r["filler_by_year"] = {int(k): int(filler[yr == k].sum()) for k in np.unique(yr)}
    r["filler_rows_on_weekend_share"] = float(filler[wk].sum() / max(1, filler.sum()))
    r["weekend_share_of_all_rows"] = float(wk.mean())
    ud, uc = np.unique(days[filler], return_counts=True)
    r["filler_days_utc(count)"] = {utc(k * MS_DAY)[:10]: int(c) for k, c in zip(ud, uc)}
    # ---- valid sample by year (partial-year statement)
    r["valid_rows_by_year"] = {int(k): int(valid[yr == k].sum()) for k in np.unique(yr)}
    r["calendar_days_by_year"] = {int(k): int(len(np.unique(days[yr == k]))) for k in np.unique(yr)}
    r["partial_year_flag"] = {"2026_last_day": utc(t[-1]), "2026_days_present": int(len(np.unique(days[yr == 2026]))),
                              "2026_share_of_all_valid_rows": float(valid[yr == 2026].sum() / valid.sum())}
    # ---- distribution of the clean sample
    yc, xc, xuc = y[valid], x[valid], xu[valid]
    r["returns_valid"] = moments(yc)
    r["flow_base_valid"] = moments(xc)
    r["flow_usd_valid"] = moments(xuc)
    r["corr_flow_base_vs_return"] = float(np.corrcoef(xc, yc)[0, 1])
    r["corr_flow_usd_vs_return"] = float(np.corrcoef(xuc, yc)[0, 1])
    r["corr_flow_base_vs_flow_usd"] = float(np.corrcoef(xc, xuc)[0, 1])
    r["share_exact_zero_return_valid"] = float((yc == 0).mean())
    r["share_exact_zero_flow_valid"] = float((xc == 0).mean())
    by_year = {}
    for k in np.unique(yr):
        m = valid & (yr == k)
        by_year[int(k)] = {"n": int(m.sum()), "sd_return": float(y[m].std()), "sd_flow_base": float(x[m].std()),
                           "mean_flow_over_sd": float(x[m].mean() / x[m].std()), "mean_return_over_sd": float(y[m].mean() / y[m].std()),
                           "corr_flow_return": float(np.corrcoef(x[m], y[m])[0, 1]),
                           "median_price": float(np.median(B["close"][m])), "share_exact_zero_return": float((y[m] == 0).mean())}
    r["by_year"] = by_year
    # ---- persistence (violation of iid shocks; contemporaneous-only model)
    ok2 = valid & np.r_[False, valid[:-1]]                # both t and t-1 valid
    r["autocorr_on_pairs_of_consecutive_valid_bars"] = {
        "return_lag1": float(np.corrcoef(y[ok2], y[np.where(ok2)[0] - 1])[0, 1]),
        "flow_lag1": float(np.corrcoef(x[ok2], x[np.where(ok2)[0] - 1])[0, 1]),
        "corr_flow_t_return_t-1": float(np.corrcoef(x[ok2], y[np.where(ok2)[0] - 1])[0, 1]),
        "corr_return_t_flow_t-1": float(np.corrcoef(y[ok2], x[np.where(ok2)[0] - 1])[0, 1]),
        "abs_return_lag1": float(np.corrcoef(np.abs(y[ok2]), np.abs(y[np.where(ok2)[0] - 1]))[0, 1]),
        "abs_flow_lag1": float(np.corrcoef(np.abs(x[ok2]), np.abs(x[np.where(ok2)[0] - 1]))[0, 1]),
    }
    # flow lag-k autocorrelation on the contiguous valid stretch (k=1..5 approx, ignoring the few gaps)
    xs = np.where(valid, x, np.nan)
    def lagcorr(a, k):
        u, w = a[k:], a[:-k]
        m = np.isfinite(u) & np.isfinite(w)
        return float(np.corrcoef(u[m], w[m])[0, 1])
    r["flow_autocorr_lags_1_2_5_15_60"] = {str(k): lagcorr(xs, k) for k in (1, 2, 5, 15, 60)}
    ys = np.where(valid, y, np.nan)
    r["return_autocorr_lags_1_2_5_15_60"] = {str(k): lagcorr(ys, k) for k in (1, 2, 5, 15, 60)}
    # ---- single-observation dominance (whole sample)
    for name, a in (("y2", yc**2), ("x2", xc**2), ("xy", np.abs(xc * yc))):
        s = np.sort(a)[::-1]
        r[f"dominance_{name}"] = {"max_single_obs_share": float(s[0] / a.sum()), "top10_share": float(s[:10].sum() / a.sum()),
                                  "top100_share": float(s[:100].sum() / a.sum()), "n": int(len(a))}
    dv = days[valid]
    dsum = np.bincount(dv - d0, weights=yc**2, minlength=d1 - d0 + 1)
    top = np.argsort(-dsum)[:5]
    r["top_days_share_of_sum_y2"] = {utc((d0 + i) * MS_DAY)[:10]: float(dsum[i] / dsum.sum()) for i in top}
    dsumx = np.bincount(dv - d0, weights=xc**2, minlength=d1 - d0 + 1)
    topx = np.argsort(-dsumx)[:5]
    r["top_days_share_of_sum_x2"] = {utc((d0 + i) * MS_DAY)[:10]: float(dsumx[i] / dsumx.sum()) for i in topx}
    r["average_day_share_(1/n_days)"] = float(1.0 / (d1 - d0 + 1))
    ix = np.argsort(-(yc**2))[:3]
    tv = t[valid]
    r["three_largest_squared_returns_(utc_minute, return, flow)"] = [(utc(tv[i]), float(yc[i]), float(xc[i])) for i in ix]
    res[sym] = r
    print(sym, json.dumps(r, indent=1)[:5000], flush=True)

with open(os.path.join(OUT_DIR, "rd2_proxies_and_hygiene.json"), "w") as fh:
    json.dump(res, fh, indent=2)
