"""
Experiment 4b -- gap-artefact diagnostic and corrected real-data run (correction of note section 7,
written 2026-09-25 after an independent referee found a material problem with Experiment 4).

WHAT WAS WRONG WITH EXPERIMENT 4.  Its panel was built as "inner join of dates over 169 symbols".
Five of those symbols (FTTUSDT, CVCUSDT, LUNAUSDT, STRAXUSDT, QUICKUSDT) have trading-history holes,
so the inner join silently deleted 334 calendar days: the 1370 retained rows span 1703 calendar days
(gaps of 18, 311 and 8 days).  np.log(P[1:]/P[:-1]) then turned each hole into ONE "daily" return
(a 311-day return in one case).  After standardisation that row is a gigantic outlier and it dominates
the second singular direction of the whole-sample SVD, so every 182-row window containing it reads the
same second-factor strength.  This script (i) reproduces the referee's diagnosis with fresh code, and
(ii) re-runs the pipeline on two corrected panels:

  V0  original panel, original (gap-blind) pipeline           -- reproduced exactly, for reference
  V0b V0 but with ONLY the one 311-day row left out of the window sums (Qhat held fixed)
  V1  original 169 symbols, the 3 gap-spanning returns dropped, standardisation + Qhat re-estimated,
      calendar-date windows (window = 182 calendar days, skipped if fewer than 146 returns)
  V2  complete-calendar panel: drop the 5 symbols that have holes -> every remaining symbol has every
      calendar day 2022-01-01..2026-08-31, so there is no gap by construction (d=164, T=1703)

No fresh code path is shared with p24_common.py / p24_exp4 (own loader, own SVD, own estimator).
Descriptive only: no ground truth exists, so nothing here tests Theorem L1.
"""
import glob
import json
import os
import time

import numpy as np
import pandas as pd

DATA_DIR = r"D:\market-dynamics-research\data\crypto_xsec_vision\spot_1d"
OUT = "results/p24_exp4b_gap_artefact_diagnostic.json"
ORIG_JSON = "results/p24_exp4_real_data_crypto_xsec.json"
R = 4
WIN = 182            # window width: rows (V0, V0b) or calendar days (V1, V2)
STEP = 30
MIN_ROWS = int(0.8 * WIN)   # V1: skip a window with fewer than this many returns (pre-specified)


def load_selected():
    raw = {}
    for f in sorted(glob.glob(os.path.join(DATA_DIR, "*.csv"))):
        sym = os.path.basename(f)[:-4]
        try:
            df = pd.read_csv(f, usecols=["open_time_ms", "close"])
        except Exception:
            continue
        if len(df) < 100:
            continue
        raw[sym] = df.drop_duplicates("open_time_ms").set_index("open_time_ms")["close"]
    gmax = max(s.index.max() for s in raw.values())
    cut = pd.Timestamp("2022-01-01").value // 10**6
    sel = {k: s for k, s in raw.items() if s.index.min() <= cut and s.index.max() >= gmax - 5 * 86400000}
    panel = pd.DataFrame(sel)
    panel = panel[panel.index >= cut]
    return panel


def std_returns(P):
    """P: DataFrame (rows = price dates, ms index).  Returns standardised log-returns Z (T x d),
    dates of the return (the later price date) and calendar-day span of each return."""
    dts = pd.to_datetime(P.index, unit="ms")
    span = np.diff(dts.values).astype("timedelta64[D]").astype(int)
    ret = np.log(P.values[1:] / P.values[:-1])
    return ret, dts[1:], span


def zscore(ret):
    return (ret - ret.mean(0, keepdims=True)) / ret.std(0, keepdims=True)


def top_dirs(Z, r=R):
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    return Vt[:r].T, S[:r]


def alpha_from_rows(Y, rows, d):
    s = (Y[rows] ** 2).mean(0)
    return np.log(s) / np.log(d)


def rowwindows_v0(T):
    """Exactly the windows of p24_exp4: 182 consecutive rows [t-91, t+90], t = 92, 122, ..., < T-92."""
    out = []
    for t in range(92, T - 92, STEP):
        out.append((t, np.arange(t - 91, t + 91)))
    return out


def calwindows(dates, first_centre_offset=WIN // 2):
    """Calendar windows: centres every STEP days from first date + 91; window = [c-91, c+90] days."""
    d0 = dates[0]
    dn = dates[-1]
    c = d0 + pd.Timedelta(days=first_centre_offset)
    out = []
    while c + pd.Timedelta(days=WIN // 2 - 1) <= dn:
        lo = c - pd.Timedelta(days=WIN // 2)
        hi = c + pd.Timedelta(days=WIN // 2 - 1)
        rows = np.where((dates >= lo) & (dates <= hi))[0]
        out.append((c, rows))
        c = c + pd.Timedelta(days=STEP)
    return out


def summarize_windows(name, Y, d, windows, dates, label_from_row=False):
    rows_out = []
    for key, rows in windows:
        if len(rows) < (MIN_ROWS if not label_from_row else 1):
            rows_out.append({"skipped": True, "T_eff": int(len(rows)),
                             "date": str(dates[key].date()) if label_from_row else str(key.date())})
            continue
        a = alpha_from_rows(Y, rows, d)
        sq = Y[rows] ** 2
        share = (sq.max(0) / sq.sum(0))          # largest single-day share of each direction's window SS
        rows_out.append({
            "date": str(dates[key].date()) if label_from_row else str(key.date()),
            "T_eff": int(len(rows)),
            "alpha_by_direction": a.tolist(),
            "alpha_sorted_desc": sorted(a.tolist(), reverse=True),
            "max_single_day_share_by_direction": share.tolist(),
        })
    return rows_out


def run():
    t_start = time.time()
    P0 = load_selected()
    syms_all = list(P0.columns)
    n_missing = P0.isna().sum(axis=0)
    holed = sorted(n_missing[n_missing > 0].index.tolist())
    print("selected symbols:", len(syms_all), "| calendar dates in union:", len(P0),
          "| symbols with holes:", {s: int(n_missing[s]) for s in holed})

    # ---------------- V0: reproduce the original pipeline exactly ----------------
    P_in = P0.dropna(axis=0, how="any")
    ret0, dts0, span0 = std_returns(P_in)
    T0, d0 = ret0.shape
    gap_rows = np.where(span0 > 1)[0]
    gap_info = [{"return_row_index": int(k), "return_date": str(dts0[k].date()),
                 "calendar_days_spanned": int(span0[k])} for k in gap_rows]
    print("V0 shape", (T0, d0), "| return rows spanning >1 calendar day:", gap_info)
    print("   calendar span of the price rows:",
          (pd.to_datetime(P_in.index[-1], unit="ms") - pd.to_datetime(P_in.index[0], unit="ms")).days, "days")
    Z0 = zscore(ret0)
    V0, S0 = top_dirs(Z0)
    Y0 = Z0 @ V0
    g_alpha0 = (np.log((Y0 ** 2).mean(0)) / np.log(d0)).tolist()
    w0 = rowwindows_v0(T0)
    v0_rows = summarize_windows("V0", Y0, d0, w0, dts0, label_from_row=True)

    # cross-check against the stored Experiment 4 output
    orig = json.load(open(ORIG_JSON))
    diffs = []
    for a, b in zip(v0_rows, orig["rolling_local"]):
        diffs.append(np.max(np.abs(np.array(a["alpha_sorted_desc"]) - np.array(b["alpha_est_sorted_desc"]))))
    print("V0 reproduction: n windows", len(v0_rows), "vs stored", len(orig["rolling_local"]),
          "| max |diff| vs stored exp4 =", float(np.max(diffs)),
          "| global alpha max |diff| =", float(np.max(np.abs(np.array(g_alpha0) - np.array(orig["global_alpha_top_r"])))))

    # ---------------- diagnosis of the gap row ----------------
    ss = (Z0 ** 2).sum(1)
    k311 = int(gap_rows[np.argmax(span0[gap_rows])])
    y_gap = Y0[k311] ** 2
    ftt_col = syms_all.index("FTTUSDT") if "FTTUSDT" in syms_all else None
    diag = {
        "gap_row_index": k311, "gap_row_date": str(dts0[k311].date()),
        "gap_row_sumsq_standardised": float(ss[k311]),
        "median_row_sumsq": float(np.median(ss)),
        "gap_row_sumsq_share_from_FTT_column": (float(Z0[k311, ftt_col] ** 2 / ss[k311]) if ftt_col is not None else None),
        "gap_row_squared_projection_by_direction": y_gap.tolist(),
        "share_of_whole_sample_direction_SS_from_gap_row": (y_gap / (Y0 ** 2).sum(0)).tolist(),
        "sumsq_of_the_other_two_gap_rows": [float(ss[k]) for k in gap_rows if k != k311],
        "all_gap_rows_share_of_whole_sample_direction_SS": [
            {"return_row_index": int(k), "calendar_days_spanned": int(span0[k]), "return_date": str(dts0[k].date()),
             "sumsq": float(ss[k]), "share_by_direction": (Y0[k] ** 2 / (Y0 ** 2).sum(0)).tolist()} for k in gap_rows],
        "windows_containing_each_gap_row_max_single_day_share_direction3": {
            str(int(k)): [
                {"centre": str(dts0[t].date()),
                 "share": float((Y0[rows, 2] ** 2).max() / (Y0[rows, 2] ** 2).sum()),
                 "argmax_day_is_this_gap_row": bool(rows[int(np.argmax(Y0[rows, 2] ** 2))] == k)}
                for (t, rows) in w0 if k in rows] for k in gap_rows},
        "top5_abs_loadings_direction2": [
            [syms_all[i], float(V0[i, 1])] for i in np.argsort(-np.abs(V0[:, 1]))[:5]],
        "singular_values_top4": S0.tolist(),
    }
    print("diagnosis:", json.dumps({k: v for k, v in diag.items() if k != "top5_abs_loadings_direction2"}, indent=None))
    print("   top-5 |loadings| on direction 2:", diag["top5_abs_loadings_direction2"])

    # windows containing the gap row: sorted-desc values, count, identical second value
    contains = [(t, rows) for (t, rows) in w0 if k311 in rows]
    print("V0 windows (of %d) containing the 311-day row: %d" % (len(w0), len(contains)))

    # ---------------- V0b: leave the 311-day row out of window sums (Qhat fixed, contaminated) ----------------
    v0b_rows = []
    for (t, rows) in w0:
        if k311 in rows:
            rows_wo = rows[rows != k311]
            a_with = alpha_from_rows(Y0, rows, d0)
            a_wo = alpha_from_rows(Y0, rows_wo, d0)
            v0b_rows.append({"date": str(dts0[t].date()), "T_eff_without": int(len(rows_wo)),
                             "alpha_with_row_sorted_desc": sorted(a_with.tolist(), reverse=True),
                             "alpha_without_row_sorted_desc": sorted(a_wo.tolist(), reverse=True),
                             "alpha_direction2_with": float(a_with[1]), "alpha_direction2_without": float(a_wo[1])})
    first_free = next((r for (t, rows), r in zip(w0, v0_rows) if k311 not in rows and t > contains[-1][0]), None)

    # ---------------- V1: drop gap-spanning returns, re-standardise, re-estimate Qhat, calendar windows ----------------
    keep = span0 == 1
    ret1, dts1 = ret0[keep], dts0[keep]
    Z1 = zscore(ret1)
    V1, S1 = top_dirs(Z1)
    Y1 = Z1 @ V1
    T1, d1 = Z1.shape
    g_alpha1 = (np.log((Y1 ** 2).mean(0)) / np.log(d1)).tolist()
    v1_rows = summarize_windows("V1", Y1, d1, calwindows(dts1), dts1)
    print("V1 shape", (T1, d1), "global alpha", [round(a, 3) for a in g_alpha1],
          "| windows:", len(v1_rows), "skipped:", sum(1 for r in v1_rows if r.get("skipped")))

    # ---------------- V2: complete calendar panel (drop the symbols with holes) ----------------
    P2 = P0[[s for s in syms_all if s not in holed]]
    assert not P2.isna().any().any()
    dts_p2 = pd.to_datetime(P2.index, unit="ms")
    assert (np.diff(dts_p2.values).astype("timedelta64[D]").astype(int) == 1).all(), "V2 panel is not gap-free"
    ret2, dts2, span2 = std_returns(P2)
    Z2 = zscore(ret2)
    V2, S2 = top_dirs(Z2)
    Y2 = Z2 @ V2
    T2, d2 = Z2.shape
    g_alpha2 = (np.log((Y2 ** 2).mean(0)) / np.log(d2)).tolist()
    v2_rows = summarize_windows("V2", Y2, d2, calwindows(dts2), dts2)
    print("V2 shape", (T2, d2), "global alpha", [round(a, 3) for a in g_alpha2],
          "| windows:", len(v2_rows), "| dropped symbols:", holed)
    ss2 = (Z2 ** 2).sum(1)
    print("V2 largest row sumsq / median:", float(ss2.max() / np.median(ss2)),
          "| V1:", float(((Z1 ** 2).sum(1).max()) / np.median((Z1 ** 2).sum(1))),
          "| V0:", float(ss.max() / np.median(ss)))

    # single-day dominance that REMAINS in the corrected complete-calendar panel V2 (real, market-wide drops; not data gaps)
    top_rows = np.argsort(-ss2)[:6]
    dom = {
        "top6_row_sumsq_days_V2": [{"date": str(dts2[i].date()), "sumsq": float(ss2[i]),
                                    "mean_standardised_return": float(Z2[i].mean())} for i in top_rows],
        "median_row_sumsq_V2": float(np.median(ss2)),
        "top_day_by_direction_V2": [{"direction": j + 1, "date": str(dts2[int(np.argmax(Y2[:, j] ** 2))].date()),
                                     "share_of_whole_sample_SS": float((Y2[:, j] ** 2).max() / (Y2[:, j] ** 2).sum())}
                                    for j in range(R)],
    }
    print("V2 remaining single-day dominance:", json.dumps(dom))

    out = {
        "note": "correction to note section 7 (gap artefact in Experiment 4); see module docstring",
        "V2_single_day_dominance": dom,
        "symbols_with_holes": {s: int(n_missing[s]) for s in holed},
        "V0_gap_rows": gap_info,
        "V0_calendar_span_days": int((pd.to_datetime(P_in.index[-1], unit="ms") - pd.to_datetime(P_in.index[0], unit="ms")).days),
        "V0_shape": [T0, d0],
        "diagnosis": diag,
        "V0_reproduction_max_abs_diff_vs_exp4_windows": float(np.max(diffs)),
        "V0_global_alpha": g_alpha0,
        "V0_rows": v0_rows,
        "V0_windows_containing_311day_row": len(contains),
        "V0b_leave_row_out_fixed_Qhat": v0b_rows,
        "V0_first_window_free_of_311day_row": first_free,
        "V1_shape": [T1, d1], "V1_global_alpha": g_alpha1, "V1_rows": v1_rows,
        "V2_shape": [T2, d2], "V2_global_alpha": g_alpha2, "V2_rows": v2_rows,
        "V2_dropped_symbols": holed,
        "row_sumsq_max_over_median": {"V0": float(ss.max() / np.median(ss)),
                                      "V1": float(((Z1 ** 2).sum(1).max()) / np.median((Z1 ** 2).sum(1))),
                                      "V2": float(ss2.max() / np.median(ss2))},
        "elapsed_s": time.time() - t_start,
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", OUT, "| elapsed", round(time.time() - t_start, 1), "s")


if __name__ == "__main__":
    run()
