"""
Problem 20 -- independent-referee round (2026-09-25), finding 3 (MATERIAL) and finding 4's
real-data half.

WHAT THIS SCRIPT CHECKS
  A referee reported that the real XAUUSD numbers in attempts 3 and 4 (radius, theta-hat, CVaR
  sizing, DRO-Kelly) were computed on hourly/daily/1-min log-returns that still contain the
  MT5 24/7 flat "filler" rows (about 32% of hourly log returns are exactly zero), because
  `resample_last(...).dropna()` does NOT remove filler (filler rows are real rows with a flat
  price, so no hour is empty). The applied-bridge note's argument that filler is harmless
  applies only to the Hill estimator, which reads strictly-positive/strictly-negative one-sided
  arrays; attempts 3-4 feed the FULL return array into the DKW term, the empirical tail
  integrals, the Clopper-Pearson exceedance rates, the empirical CVaR and the Ferro-Segers
  estimator, all of which see the zeros.

  This script (i) re-derives the filler flag from the raw 1-minute file, (ii) reproduces the
  ORIGINAL (filler-included) attempt-3 table 5.4 XAUUSD rows and the attempt-4 XAUUSD row as a
  fidelity check, (iii) recomputes both with filler removed, (iv) runs the calendar-continuity /
  duplicate / partial-window / single-observation-dominance hygiene checks that this thread's
  standing discipline requires for any real-data section (lesson of problem 24), for XAUUSD and
  for BTCUSDT, and (v) for every real series records log E[exp(X)] versus the Theorem-D radius
  r, the quantity that decides finding 4 (see p20_referee_round_dro_kelly_and_minor.py).

FILLER DEFINITION (checked against the raw file): a 1-minute bar is filler iff
  tick_volume == 1 AND open == high == low == close AND close == previous bar's close.
  (Single-tick bars that moved the price are genuine and are kept.)
  An hour (or day) is "real" iff it contains at least one non-filler minute bar. Filler-free
  hourly/daily returns are the original log-returns restricted to real hours/days: a filler
  hour holds the price flat at the last real tick, so the first real hour after a closure still
  carries the whole (genuine) gap return.

Every number quoted in the note's referee-round section comes from
`results/p20_referee_round_real_data_filler.json`; none is hand-transcribed.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import ctypes
try:  # BELOW_NORMAL_PRIORITY_CLASS
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass

import json
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from p20_attempt2_data_driven_envelope import data_driven_radius  # noqa: E402
from p20_attempt3_robust_sizing_rule import apply_sizing_rules_to_real_series  # noqa: E402
from p20_attempt4_dependent_data_extension import (  # noqa: E402
    real_data_case, estimate_theta_and_lag,
)

XAUUSD_CSV = os.path.join(os.environ.get("P20_XAUUSD_DIR", r"D:\xauusd_system"), "bars_2020_2026.csv")
BTC_CSV = os.environ.get(
    "P20_BTC_CSV",
    os.path.join(HERE, "..", "..", "data", "crypto_whalealert", "BTCUSDT_spot_1h_full.csv"))
RESULTS_PATH = os.path.join(HERE, "results", "p20_referee_round_real_data_filler.json")
BETA = 0.10
CRISIS_START, CRISIS_END = "2020-02-20", "2020-04-30"


def logret(close):
    c = np.asarray(close, dtype=np.float64)
    return np.diff(np.log(c))


def load_xauusd():
    df = pd.read_csv(XAUUSD_CSV, dtype={"open": "float64", "high": "float64", "low": "float64",
                                        "close": "float64", "tick_volume": "int64"})
    df["datetime"] = pd.to_datetime(df["datetime"], format="%Y.%m.%d %H:%M")
    df = df.sort_values("datetime").reset_index(drop=True)
    flat = (df.open == df.close) & (df.high == df.low) & (df.open == df.high)
    df["filler"] = (df.tick_volume == 1) & flat & (df.close == df.close.shift(1))
    df["filler"] = df["filler"].fillna(False)
    return df


def build_series(df):
    """Returns dict name -> dict(r_old, r_new, ix_old, ix_new): log-returns with filler
    included (the published pipeline) and filler-free, plus the timestamp of each return."""
    out = {}
    real_bar = ~df["filler"].values
    dts = df["datetime"].values[1:]
    # ---- 1-minute (native rows) ----
    r_old = logret(df["close"].values)
    m = real_bar[1:]
    out["XAUUSD_1min_full"] = dict(r_old=r_old, r_new=r_old[m], ix_old=pd.DatetimeIndex(dts),
                                   ix_new=pd.DatetimeIndex(dts[m]))

    idx = df.set_index("datetime")
    def agg(d, rule, flo):
        close = d["close"].resample(rule).last().dropna()
        realh = d.loc[~d["filler"], :].index.floor(flo).unique()
        is_real = close.index.isin(realh)
        r = logret(close.values)
        return dict(r_old=r, r_new=r[is_real[1:]], ix_old=close.index[1:], ix_new=close.index[1:][is_real[1:]])
    out["XAUUSD_hourly_full"] = agg(idx, "1h", "h")
    out["XAUUSD_daily_full"] = agg(idx, "1D", "D")
    # crisis: original code slices with df["datetime"] >= "2020-02-20" & <= "2020-04-30" (=midnight)
    sub = df[(df["datetime"] >= CRISIS_START) & (df["datetime"] <= CRISIS_END)].reset_index(drop=True)
    out["XAUUSD_hourly_covid_crisis"] = agg(sub.set_index("datetime"), "1h", "h")
    return out


def zero_frac(x):
    return float(np.mean(np.asarray(x) == 0.0))


def hygiene_xau(df):
    h = {}
    h["n_rows_1min"] = int(len(df))
    h["first"], h["last"] = str(df.datetime.min()), str(df.datetime.max())
    h["duplicate_timestamps"] = int(df.datetime.duplicated().sum())
    h["monotone_increasing"] = bool(df.datetime.is_monotonic_increasing)
    dts = df.datetime.diff().dropna()
    h["n_gaps_gt_1min"] = int((dts > pd.Timedelta("1min")).sum())
    h["max_gap"] = str(dts.max())
    h["filler_fraction_of_1min_rows"] = float(df["filler"].mean())
    dow = df.datetime.dt.dayofweek
    h["filler_fraction_by_dayofweek_Mon0"] = {int(k): round(float(v), 4) for k, v in df["filler"].groupby(dow).mean().items()}
    h["single_tick_nonfiller_bars"] = int(((df.tick_volume == 1) & ~df["filler"]).sum())
    hrs = df.set_index("datetime")["close"].resample("1h").last().dropna()
    realh = df.loc[~df["filler"], "datetime"].dt.floor("h").unique()
    h["n_hourly_rows"] = int(len(hrs))
    h["n_real_hours"] = int(hrs.index.isin(realh).sum())
    h["frac_hours_without_real_tick"] = float(1 - h["n_real_hours"] / h["n_hourly_rows"])
    # calendar continuity of the real-hour series: gaps between consecutive real hours
    rh = pd.DatetimeIndex(sorted(realh))
    gaps = pd.Series(rh[1:] - rh[:-1])
    hg = (gaps / pd.Timedelta("1h")).astype(int)
    # REFEREE-2 2026-09-25 (comment only, behaviour unchanged): the .head(12) below TRUNCATES this histogram after its 12th
    # distinct gap length and silently dropped the 52, 53 and 54 hour gaps (4 + 3 + 4 = 11 gaps).  The untruncated histogram
    # (349 gaps over 6 h) is in results/p20_referee_round2_minor_checks.json; the stored JSON of THIS script is left as published.
    h["real_hour_gap_hist_hours"] = {str(k): int(v) for k, v in hg.value_counts().sort_index().head(12).items()}
    h["real_hour_gaps_gt_60h"] = [{"after": str(rh[i]), "gap_h": int(hg.iloc[i])} for i in np.where(hg.values > 60)[0]]
    h["real_hour_max_gap_h"] = int(hg.max())
    return h


def window_stats(x, label, dates=None):
    x = np.asarray(x)
    s2 = x ** 2
    o = {"label": label, "n": int(len(x)), "mean": float(x.mean()), "std": float(x.std()),
         "zero_fraction": zero_frac(x),
         "top1_share_of_sum_squares": float(s2.max() / s2.sum()),
         "top3_share_of_sum_squares": float(np.sort(s2)[-3:].sum() / s2.sum()),
         "log_mean_exp_X": float(np.log(np.mean(np.exp(x))))}
    if dates is not None and len(dates) == len(x):
        o["window_first"], o["window_last"] = str(dates[0]), str(dates[-1])
        yrs = pd.Series(dates.year).value_counts().sort_index()
        o["obs_by_calendar_year"] = {int(k): int(v) for k, v in yrs.items()}
    return o


def dominance_check(x, k=100):
    """Drop the single largest |return| in the window and recompute the naive Theorem-D radius
    and CVaR-DRO sizing: does one observation drive the headline?"""
    x = np.asarray(x)
    j = int(np.argmax(np.abs(x)))
    x_drop = np.delete(x, j)
    a = real_data_case(x, "full")
    b = real_data_case(x_drop, "drop_top1")
    return {"dropped_index": j, "dropped_value": float(x[j]),
            "r_naive_full": a["r_naive"], "r_naive_drop": b["r_naive"],
            "f2pct_naive_full": a["f_star_naive"]["0.02"], "f2pct_naive_drop": b["f_star_naive"]["0.02"]}


def row_fmt(res):
    if res.get("vacuous"):
        return {"vacuous": True}
    cv = res["cvar_sizing_alpha=0.05"]
    return {"n_total": res["n_total"], "K1": res["K1"], "K2": res["K2"], "k": res["k"],
            "radius": res["radius"], "alpha_hill": res["alpha_hill"], "alpha_L": res["alpha_L"],
            "plain_kelly_f": res["plain_kelly_f_star"],
            "dro_kelly_f": res["dro_kelly_f_star"],
            "dro_kelly_growth_at_own_f": res["dro_kelly_guaranteed_growth_at_f_star"],
            "dro_kelly_growth_at_plain_f": res["dro_kelly_guaranteed_growth_at_plain_kelly_f"],
            "cvar_f_1pct": cv["budget_0.01"]["f_star"], "cvar_f_2pct": cv["budget_0.02"]["f_star"],
            "cvar_f_5pct": cv["budget_0.05"]["f_star"], "kappa_2pct": cv["budget_0.02"]["kappa"]}


def run_attempt3_style(x, label):
    K = min(len(x), 8000)
    K1 = K2 = K // 2
    k_real = max(30, min(300, K2 // 15))
    res = apply_sizing_rules_to_real_series(x, label, K1, K2, k_real, BETA, cvar_level=0.05,
                                            risk_budgets=[0.01, 0.02, 0.05])
    return row_fmt(res)


def trace_r_vs_edge(x, r):
    """Finding-4 diagnostic. Translating every sample point down by r is a feasible W1 move
    (cost exactly r). Because phi_f(x)=log(1+f(e^x-1)) is increasing and concave in f with
    phi_0=0, DRO-Kelly certifies NOTHING (f*=0) whenever E_Phat[e^{X-r}] <= 1, i.e. r >= log E_Phat[e^X]."""
    x = np.asarray(x)
    lm = float(np.log(np.mean(np.exp(x))))
    return {"r": float(r), "log_mean_exp_X": lm, "mean_X": float(x.mean()),
            "ratio_r_over_logmeanexp": float(r / lm) if lm > 0 else None,
            "shift_argument_forces_f_star_zero": bool(r >= lm),
            "E_exp_X_minus_r_minus_1": float(np.mean(np.exp(x - r)) - 1.0)}


def main():
    t0 = time.time()
    out = {"beta": BETA}
    print("loading XAUUSD 1-min ...")
    df = load_xauusd()
    out["hygiene_xauusd"] = hygiene_xau(df)
    print(json.dumps(out["hygiene_xauusd"], indent=1)[:1800])
    series = build_series(df)

    # ---- applied-bridge check: the strictly-positive / strictly-negative one-sided arrays that the Hill analysis reads
    #      are IDENTICAL with and without filler (filler rows are exact zeros), so the applied bridge's tail-index
    #      results are not affected by this finding; only attempts 3-4, which feed the full array (zeros included)
    #      into DKW / Clopper-Pearson / CVaR / Ferro-Segers, are. ----
    out["applied_bridge_one_sided_arrays_identical"] = {}
    for name, sr in series.items():
        ro, rn = sr["r_old"], sr["r_new"]
        out["applied_bridge_one_sided_arrays_identical"][name] = {
            "positive_arrays_equal": bool(np.array_equal(ro[ro > 0], rn[rn > 0])),
            "negative_arrays_equal": bool(np.array_equal(ro[ro < 0], rn[rn < 0])),
            "n_positive": int((ro > 0).sum()), "n_negative": int((ro < 0).sum()),
            "n_exact_zero_old": int((ro == 0).sum()), "n_exact_zero_filler_free": int((rn == 0).sum())}
    print(json.dumps(out["applied_bridge_one_sided_arrays_identical"]))

    # ---- attempt 3 table 5.4, XAUUSD rows: original (filler included) vs filler-free ----
    out["attempt3_table54_xauusd"] = {}
    for name, sr in series.items():
        r_old, r_new = sr["r_old"], sr["r_new"]
        row = {"n_old": int(len(r_old)), "n_filler_free": int(len(r_new)),
               "zero_fraction_old": zero_frac(r_old), "zero_fraction_filler_free": zero_frac(r_new),
               "old_with_filler": run_attempt3_style(r_old, name + "_old"),
               "filler_free": run_attempt3_style(r_new, name + "_nofiller")}
        for tag, arr, ixx in (("old", r_old, sr["ix_old"]), ("new", r_new, sr["ix_new"])):
            k_win = min(len(arr), 8000)
            xw = arr[-k_win:]
            rr = row["old_with_filler" if tag == "old" else "filler_free"].get("radius")
            row["trace_" + tag] = trace_r_vs_edge(xw, rr) if rr else None
            row["window_used_" + tag] = {"n": int(k_win), "first": str(ixx[-k_win]), "last": str(ixx[-1])}
        out["attempt3_table54_xauusd"][name] = row
        print(name, "old radius", row["old_with_filler"].get("radius"), "new radius", row["filler_free"].get("radius"))

    # ---- attempt 4 XAUUSD row: three variants ----
    r_old, r_new, ix = (series["XAUUSD_hourly_full"][k] for k in ("r_old", "r_new", "ix_old"))
    att4 = {}
    # (a) as in the note: last 4000 calendar hours, filler included
    xa = r_old[-4000:]
    # (b) same calendar window, filler removed (fewer than 4000 returns)
    # real-hour flag for each hourly return, rebuilt from the same rule as build_series
    idx = df.set_index("datetime")
    close = idx["close"].resample("1h").last().dropna()
    realh = idx.loc[~idx["filler"], :].index.floor("h").unique()
    is_real = close.index.isin(realh)[1:]
    xb = r_old[-4000:][is_real[-4000:]]
    # (c) last 4000 REAL hourly returns (same sample sizes / K1,K2,k as the note)
    xc = r_new[-4000:]
    ixc = ix[is_real][-4000:]
    for tag, x, dates in (("a_note_as_published_filler_included", xa, ix[-4000:]),
                          ("b_same_calendar_window_filler_removed", xb, ix[-4000:][is_real[-4000:]]),
                          ("c_last_4000_real_hourly_returns", xc, ixc)):
        row = real_data_case(x, tag)
        th_full, l_full, _, _, thb_full = estimate_theta_and_lag(x, 100)
        K1 = len(x) - len(x) // 2
        th_k1, l_k1, _, _, thb_k1 = estimate_theta_and_lag(x[:K1], 100)
        th_k2, l_k2, _, _, _ = estimate_theta_and_lag(x[K1:], 100)
        att4[tag] = {
            "window": window_stats(x, tag, dates),
            "r_naive": row["r_naive"], "r_corrected": row["r_corrected"],
            "ratio": row["ratio_corrected_over_naive"],
            "theta_hat_split1_as_in_note": row["diag_corrected"].get("theta_hat_ferro_segers"),
            "theta_hat_blocks_split1": row["diag_corrected"].get("theta_hat_blocks_method"),
            "lag_used": row["diag_corrected"].get("lag_used"),
            "theta_hat_full_window": th_full, "lag_full_window": l_full,
            "theta_hat_first_half": th_k1, "theta_hat_second_half": th_k2,
            "f2pct_naive": row["f_star_naive"]["0.02"],
            "f2pct_corrected": (row["f_star_corrected"] or {}).get("0.02"),
            "f_star_naive_all_budgets": row["f_star_naive"],
            "f_star_corrected_all_budgets": row["f_star_corrected"],
            "kappa_naive": row["kappa_naive"], "kappa_corrected": row["kappa_corrected"],
            "n_total": row["n_total"], "K1": row["K1"], "K2": row["K2"],
        }
        print(tag, "n", len(x), "r_naive", row["r_naive"], "r_corr", row["r_corrected"],
              "f2 naive", row["f_star_naive"]["0.02"], "f2 corr", (row["f_star_corrected"] or {}).get("0.02"))
    att4["dominance_check_c"] = dominance_check(xc)
    att4["dominance_check_a"] = dominance_check(xa)
    out["attempt4_xauusd_variants"] = att4

    # hygiene on the last-4000 real hourly window: which dates/years
    del df, idx, series
    # ---- BTC ----
    print("BTC hygiene ...")
    b = pd.read_csv(BTC_CSV, usecols=["open_time_ms", "close"]).sort_values("open_time_ms").reset_index(drop=True)
    d = np.diff(b.open_time_ms.values)
    btc = {"n_rows": int(len(b)), "first": str(pd.to_datetime(b.open_time_ms.iloc[0], unit="ms")),
           "last": str(pd.to_datetime(b.open_time_ms.iloc[-1], unit="ms")),
           "duplicate_timestamps": int(b.open_time_ms.duplicated().sum()),
           "n_gaps_not_exactly_1h": int((d != 3600000).sum()),
           "max_gap_hours": float(d.max() / 3600000.0),
           "missing_hours_total": int(((d[d != 3600000] // 3600000) - 1).sum()),
           "expected_rows_if_complete": int((b.open_time_ms.iloc[-1] - b.open_time_ms.iloc[0]) // 3600000 + 1)}
    rb = logret(b["close"].values)
    xb_ = rb[-4000:]
    dts = pd.to_datetime(b.open_time_ms.values[1:], unit="ms")
    btc["window_all"] = window_stats(rb, "BTC_all", dts)
    btc["window_last4000"] = window_stats(xb_, "BTC_last4000", dts[-4000:])
    btc["zero_fraction_all"] = zero_frac(rb)
    row = real_data_case(xb_, "BTC_last4000")
    btc["attempt4_row_reproduced"] = {"r_naive": row["r_naive"], "r_corrected": row["r_corrected"],
                                      "theta": row["diag_corrected"].get("theta_hat_ferro_segers"),
                                      "f2_naive": row["f_star_naive"]["0.02"],
                                      "f2_corr": (row["f_star_corrected"] or {}).get("0.02")}
    btc["dominance_check_last4000"] = dominance_check(xb_)
    btc["attempt3_table54_btc_full"] = run_attempt3_style(rb, "BTC_full")
    r_btc = btc["attempt3_table54_btc_full"].get("radius")
    btc["trace_full"] = trace_r_vs_edge(rb[-min(len(rb), 8000):], r_btc) if r_btc else None
    out["btcusdt"] = btc

    out["runtime_seconds"] = time.time() - t0
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2, default=lambda o: str(o))
    print(f"wrote {RESULTS_PATH} ({out['runtime_seconds']:.0f}s)")


if __name__ == "__main__":
    main()
