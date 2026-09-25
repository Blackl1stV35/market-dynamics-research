"""
Problem 20 -- SECOND independent-referee round (2026-09-25; verdict MINOR_ISSUES), recomputation of
the three numerical statements the round-2 referee disputed, before they are written into the notes.

WHAT THIS SCRIPT CHECKS  (every number quoted in section A.9 of attempt4_dependent_data_extension.md
comes from `results/p20_referee_round2_minor_checks.json`; none is hand-transcribed)

  (1) Round-2 finding 7 (calendar continuity list incomplete).  The round-1 script stored the real-hour
      gap histogram through `.head(12)`, which silently dropped the 13th to 15th distinct gap lengths
      (52, 53, 54 hours).  Here the histogram is computed WITHOUT truncation, under BOTH the round-1
      filler definition (tick_volume == 1 and O = H = L = C and close == previous close) and the
      round-2 referee's looser one (tick_volume <= 1 and close == previous close), and every gap of
      52 to 54 hours is listed with its start and end weekday.
  (2) Round-2 finding 3 (Sharpe figures).  (a) real trading hours per year; (b) the hourly standard
      deviations of the windows involved (full history incl./excl. filler, and the three real-data
      windows of attempt 4 section 5.1 plus the last 8000 real hours of attempt 3 table 5.4); (c) the
      annualised-Sharpe equivalents of the power-test drifts and of the certification threshold
      (drift ~ r) on BOTH annualisation bases, sqrt(8760) (calendar hours, what round 1 used) and
      sqrt(real hours per year).
  (3) Round-2 finding 6 (BTC/ETH data end date).  First and last row of both crypto CSVs, converted
      from milliseconds to UTC.

Inputs read (read-only): D:\\xauusd_system\\bars_2020_2026.csv; the two crypto CSVs; and the round-1
JSONs `results/p20_referee_round_real_data_filler.json` and `results/p20_referee_round_dro_kelly_and_minor.json`
(for the radii r, so that no radius is retyped).  Nothing is regenerated in those files.

Run: strictly one python process at a time; OMP/MKL/OPENBLAS threads = 1; BelowNormal priority.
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
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
XAUUSD_CSV = os.path.join(os.environ.get("P20_XAUUSD_DIR", r"D:\xauusd_system"), "bars_2020_2026.csv")
BTC_CSV = os.environ.get(
    "P20_BTC_CSV", os.path.join(HERE, "..", "..", "data", "crypto_whalealert", "BTCUSDT_spot_1h_full.csv"))
ETH_CSV = os.environ.get("P20_ETH_CSV", os.path.join(os.path.dirname(BTC_CSV), "ETHUSDT_spot_1h_full.csv"))
R1_FILLER = os.path.join(HERE, "results", "p20_referee_round_real_data_filler.json")
R1_KELLY = os.path.join(HERE, "results", "p20_referee_round_dro_kelly_and_minor.json")
OUT = os.path.join(HERE, "results", "p20_referee_round2_minor_checks.json")


def load_xauusd():
    df = pd.read_csv(XAUUSD_CSV, usecols=["datetime", "open", "high", "low", "close", "tick_volume"],
                     dtype={"open": "float64", "high": "float64", "low": "float64", "close": "float64",
                            "tick_volume": "int64"})
    df["datetime"] = pd.to_datetime(df["datetime"], format="%Y.%m.%d %H:%M")
    return df.sort_values("datetime").reset_index(drop=True)


def gap_analysis(df, fill):
    realh = pd.DatetimeIndex(sorted(df.loc[~fill, "datetime"].dt.floor("h").unique()))
    gaps = pd.Series((realh[1:] - realh[:-1]) / pd.Timedelta("1h")).astype(int)
    big = gaps[gaps > 6]
    hist = {int(k): int(v) for k, v in big.value_counts().sort_index().items()}
    return realh, gaps, hist


def btc_like(path):
    d = pd.read_csv(path, usecols=["open_time_ms", "close"])
    ts = pd.to_datetime(d["open_time_ms"], unit="ms", utc=True)
    return {"rows": int(len(d)), "first_open_time_ms": int(d["open_time_ms"].iloc[0]),
            "first_open_time_utc": str(ts.iloc[0]), "last_open_time_ms": int(d["open_time_ms"].iloc[-1]),
            "last_open_time_utc": str(ts.iloc[-1]), "duplicate_open_times": int(d["open_time_ms"].duplicated().sum())}


def main():
    t0 = time.time()
    out = {}
    df = load_xauusd()
    prev = df["close"].shift(1)
    flat = (df.open == df.close) & (df.high == df.low) & (df.open == df.high)
    fill_r1 = (df.tick_volume == 1) & flat & (df.close == prev)
    fill_r2 = (df.tick_volume <= 1) & (df.close == prev)
    out["filler_fraction_round1_definition"] = float(fill_r1.mean())
    out["filler_fraction_round2_referee_definition"] = float(fill_r2.mean())

    # ---- (1) calendar continuity, untruncated ----
    gaps_out = {}
    for name, fill in [("round1_definition", fill_r1), ("round2_referee_definition", fill_r2)]:
        realh, gaps, hist = gap_analysis(df, fill)
        gaps_out[name] = {"n_real_hours": int(len(realh)), "gaps_gt_6h_histogram": hist,
                          "n_gaps_gt_6h": int(sum(hist.values()))}
        if name == "round1_definition":
            idx = np.where((gaps.values >= 52) & (gaps.values <= 54))[0]
            gaps_out["gaps_52_to_54_h"] = [
                {"last_real_hour_before": str(realh[i]), "first_real_hour_after": str(realh[i + 1]),
                 "gap_h": int(gaps.iloc[i]), "start_weekday": realh[i].day_name(),
                 "end_weekday": realh[i + 1].day_name()} for i in idx]
            big = np.where(gaps.values > 6)[0]
            gaps_out["start_weekday_of_every_gap_gt_6h"] = {
                k: int(v) for k, v in pd.Series([realh[i].day_name() for i in big]).value_counts().items()}
            span_years = (realh[-1] - realh[0]) / pd.Timedelta("365.25D")
            out["real_hours_per_year"] = {"n_real_hours": int(len(realh)), "span_years": float(span_years),
                                          "per_year": float(len(realh) / span_years),
                                          "first": str(realh[0]), "last": str(realh[-1])}
            real_index = realh
    out["real_hour_gaps"] = gaps_out

    # ---- (2) hourly sd of the windows involved, and Sharpe conversions ----
    h = df.set_index("datetime")["close"].resample("1h").last().dropna()
    r_all = np.diff(np.log(h.values))
    is_real = h.index.isin(real_index)[1:]
    r_real = r_all[is_real]
    idx_all, idx_real = h.index[1:], h.index[1:][is_real]
    sd = lambda x: float(np.std(x, ddof=0))
    windows = {
        "full_history_incl_filler": (r_all, idx_all[0], idx_all[-1]),
        "full_history_real_hours_only": (r_real, idx_real[0], idx_real[-1]),
        "attempt3_table54_hourly_last_8000_real": (r_real[-8000:], idx_real[-8000], idx_real[-1]),
        "attempt4_a_last_4000_calendar_hours_incl_filler": (r_all[-4000:], idx_all[-4000], idx_all[-1]),
        "attempt4_b_same_calendar_window_real_only": (r_all[-4000:][is_real[-4000:]], idx_all[-4000], idx_all[-1]),
        "attempt4_c_last_4000_real_hours": (r_real[-4000:], idx_real[-4000], idx_real[-1]),
    }
    out["hourly_sd_by_window"] = {k: {"n": int(len(v[0])), "sd": sd(v[0]), "first": str(v[1]), "last": str(v[2])}
                                  for k, v in windows.items()}

    r1 = json.load(open(R1_FILLER))
    r1k = json.load(open(R1_KELLY))
    per_year = out["real_hours_per_year"]["per_year"]
    s_cal, s_real = float(np.sqrt(8760.0)), float(np.sqrt(per_year))
    out["annualisation_factors"] = {"sqrt_8760": s_cal, "sqrt_real_hours_per_year": s_real}

    sigma_pt = r1k["power_test_hourly_scale"]["sigma_per_hour"]  # the power test's sigma (2.33e-3)
    out["power_test_sigma_vs_full_history_real_hour_sd"] = {
        "sigma_used_in_power_test": sigma_pt, "full_history_real_hour_sd": out["hourly_sd_by_window"]["full_history_real_hours_only"]["sd"]}
    rows = []
    for row in r1k["power_test_hourly_scale"]["rows"]:
        mu = row["mu_per_hour"]
        rows.append({"mu_per_hour": mu, "sharpe_sqrt8760": mu / sigma_pt * s_cal,
                     "sharpe_sqrt_real_hours": mu / sigma_pt * s_real,
                     "mu_over_median_radius": row["mu_over_median_radius"],
                     "frac_reps_certified": row["frac_reps_with_certified_positive_bet"]})
    out["power_test_sharpe_table"] = rows
    r_pt = float(np.mean([row["median_theorem_D_radius"] for row in r1k["power_test_hourly_scale"]["rows"][:4]]))
    out["power_test_threshold_drift_equals_r"] = {
        "r_mean_of_medians_first4_rows": r_pt, "sharpe_sqrt8760": r_pt / sigma_pt * s_cal,
        "sharpe_sqrt_real_hours": r_pt / sigma_pt * s_real}

    a4 = r1["attempt4_xauusd_variants"]
    r_by_window = {
        "attempt4_a_last_4000_calendar_hours_incl_filler": a4["a_note_as_published_filler_included"]["r_naive"],
        "attempt4_b_same_calendar_window_real_only": a4["b_same_calendar_window_filler_removed"]["r_naive"],
        "attempt4_c_last_4000_real_hours": a4["c_last_4000_real_hourly_returns"]["r_naive"],
        "attempt3_table54_hourly_last_8000_real":
            r1["attempt3_table54_xauusd"]["XAUUSD_hourly_full"]["filler_free"]["radius"],
    }
    thr = {}
    for k, rr in r_by_window.items():
        ratio = rr / out["hourly_sd_by_window"][k]["sd"]
        thr[k] = {"r": rr, "sd_same_window": out["hourly_sd_by_window"][k]["sd"], "r_over_sd": ratio,
                  "sharpe_sqrt8760": ratio * s_cal, "sharpe_sqrt_real_hours": ratio * s_real,
                  "published_pairing_r_over_full_history_sd_x_sqrt8760":
                      rr / sigma_pt * s_cal}
    out["certification_threshold_on_real_windows"] = thr
    # consistency of my windows with the round-1 JSON
    out["consistency_with_round1_json"] = {
        "n_b_window": [len(windows["attempt4_b_same_calendar_window_real_only"][0]),
                       a4["b_same_calendar_window_filler_removed"]["window"]["n"]],
        "sd_c": [sd(windows["attempt4_c_last_4000_real_hours"][0]), a4["c_last_4000_real_hourly_returns"]["window"]["std"]],
        "sd_b": [sd(windows["attempt4_b_same_calendar_window_real_only"][0]),
                 a4["b_same_calendar_window_filler_removed"]["window"]["std"]],
        "sd_a": [sd(windows["attempt4_a_last_4000_calendar_hours_incl_filler"][0]),
                 a4["a_note_as_published_filler_included"]["window"]["std"]],
        "first_of_c": [str(windows["attempt4_c_last_4000_real_hours"][1]),
                       a4["c_last_4000_real_hourly_returns"]["window"]["window_first"]],
    }

    # ---- (3) crypto file spans ----
    out["crypto_files"] = {"BTCUSDT": btc_like(BTC_CSV), "ETHUSDT": btc_like(ETH_CSV)}
    out["runtime_seconds"] = time.time() - t0
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: out[k] for k in ("filler_fraction_round1_definition", "filler_fraction_round2_referee_definition",
                                          "real_hours_per_year", "real_hour_gaps", "annualisation_factors",
                                          "power_test_threshold_drift_equals_r", "certification_threshold_on_real_windows",
                                          "consistency_with_round1_json", "crypto_files")}, indent=1))
    print("power-test Sharpe rows:")
    for r in rows:
        print(f"  mu={r['mu_per_hour']:.0e}  sharpe(8760)={r['sharpe_sqrt8760']:.1f}  sharpe(real hrs)={r['sharpe_sqrt_real_hours']:.1f}"
              f"  mu/r={r['mu_over_median_radius']:.2f}  certified={r['frac_reps_certified']}")
    print("sd by window:", {k: f"{v['sd']:.4e} (n={v['n']})" for k, v in out["hourly_sd_by_window"].items()})


if __name__ == "__main__":
    main()
