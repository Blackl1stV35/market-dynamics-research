"""
Problem 20 -- applied bridge, step 1: where do REAL financial assets sit relative to the
safe (nu comfortably > ~1.2-1.3) / dangerous (nu ~1.0-1.1) boundary found in attempt 1/2's
Theorem C/D work?

This is a pure empirical fact-finding script -- no new theory, no trading strategy, no
position sizing, no backtest. It reuses attempt 2's own exact Hill-pivot machinery verbatim
(`hill_alpha_lower_bound` from p20_attempt2_data_driven_envelope.py, imported not
reimplemented) to estimate tail indices, with the SAME exact finite-sample Gamma(k,1) pivotal
confidence bound Theorem D itself is built on -- extended here to a two-sided CI by taking
the same pivotal fact's upper quantile as well (mechanically: the proposition in attempt 2 S2.1
states k*alpha/alpha_hill ~ Gamma(k,1) EXACTLY; hill_alpha_lower_bound(..., beta1) already
implements the lower-bound half of this pivot for whatever beta1 is passed. The upper bound is
the same pivot's other tail: alpha_U = alpha_hill * Gamma(k,1).ppf(1-beta1)/k. This is not a
different estimator -- it is the same alpha_hill (returned by the imported function itself)
combined with the same Gamma(k,1) quantile function, just evaluated at the opposite tail. See
`hill_two_sided_ci()` below.

Data (real, already in these repos, no fetching):
  - D:\\xauusd_system\\bars_2020_2026.csv          (XAUUSD 1-min, 2020-01 to 2026-06)
  - D:\\xauusd_system\\bars_USDJPY_full.csv        (USDJPY 1-min, corrected 2026-09-22)
  - D:\\xauusd_system\\bars_GBPJPY_full.csv        (GBPJPY 1-min, corrected 2026-09-22)
  - D:\\market-dynamics-research\\data\\crypto_whalealert\\{BTC,ETH}USDT_spot_1h_full.csv
    (real Binance spot OHLCV, 2018-08 to 2026-09; the only already-fetched real BTC/ETH price
    series found in this repo -- research/problem19_mot_duality and
    applications/problem19_mot_bridge's own Deribit-era scripts/data were already deleted
    (only __pycache__ remains, confirmed via `git log` on those paths and `ls`), so this
    Binance spot series is the actual available real crypto data, not a re-fetch)

Frequencies: 1-min / hourly-aggregated / daily-aggregated for XAUUSD, USDJPY, GBPJPY;
hourly (native) / daily-aggregated for BTC, ETH. Plus a COVID-crisis sub-sample
(2020-02-20 to 2020-04-30, hourly-aggregated for all 5 assets -- chosen as the common
frequency so the crisis read is comparable across assets, and because that window is short
enough that native 1-min FX/gold and native-hourly crypto give badly mismatched sample sizes
for a same-window comparison) isolated from data already on hand for all five assets.

Returns are simple log(close_t/close_{t-1}) computed directly on the chronologically-sorted
raw close series -- NO explicit weekend/filler-bar filtering is applied, and this is a
deliberate, checked decision, not an oversight: this project's own memory (project note
"MT5 single-chart bug" era / sample-data-correction work) already flagged that MT5-sourced
1-min bars carry flat "filler" rows during market closure (confirmed directly here: 32.9% of
raw XAUUSD 1-min bars have tick_volume==1 and a flat price, concentrated almost entirely on
Sat/Sun, see the inline sanity check in this file's __main__ guard). Because filler rows are
flat (price unchanged), every return derived from two consecutive filler rows is EXACTLY
ZERO and therefore falls into neither the positive (right-tail/gains) nor the negative
(left-tail/losses) one-sided array this script feeds to the Hill estimator -- so no special
filtering is needed for the tail estimation itself (SCOPE NOTE 2026-09-25, referee round: this holds for
the one-sided Hill analysis in THIS file only -- verified bit-for-bit, the strictly positive/negative
arrays are identical with and without filler.  It does NOT extend to problem-20 attempts 3-4, which feed
the full array, zeros included, into DKW / Clopper-Pearson / CVaR / Ferro-Segers); the one non-zero return that spans a
weekend gap (last real Friday tick -> first real Sunday-evening/Monday tick) is a genuine,
economically real weekend-gap return and is correctly kept.

SCOPE NOTE 2 (REFEREE-2 2026-09-25, comment only, no behaviour change): the exact Gamma(k,1) confidence
intervals computed here are exact only for i.i.d. draws that are exactly Pareto beyond the threshold.  Real
return series are serially dependent, and attempt 4 (note A.1) measured that dependent windows inflate the
Hill estimate on a GARCH test law (split-1 mean about 1.8 versus 1.19 for independent draws, true 1.19), i.e.
the intervals are likely too optimistic on such data; the size of the effect on the real series was not
measured.  See the note's section 2 caveat.  Also: the BTC/ETH files end 2026-08-01 (not 2026-09-24).

Every number reported in the companion note is read from
`results/p20_applied_bridge_real_tail_indices.json`, emitted by this script; none is
hand-transcribed.
"""
import gc
import json
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p20_attempt2_data_driven_envelope import hill_alpha_lower_bound  # noqa: E402  (reused, not reimplemented)

XAUUSD_SYSTEM_DIR = r"D:\xauusd_system"
CRYPTO_DATA_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "crypto_whalealert"
)
RESULTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "results", "p20_applied_bridge_real_tail_indices.json")

BETA_TOTAL = 0.10          # matches problem 20's own standing convention (90% target)
BETA1_ONE_SIDE = BETA_TOTAL / 2.0   # 0.05 each side -> two-sided 90% CI via union bound

CRISIS_START = "2020-02-20"
CRISIS_END = "2020-04-30"


# ---------------------------------------------------------------------------
# Exact Hill pivot, extended to a two-sided CI (same pivot, both tails)
# ---------------------------------------------------------------------------

def hill_two_sided_ci(mags, k, beta1=BETA1_ONE_SIDE):
    """Two-sided (1-2*beta1) confidence interval on the true tail index alpha, built entirely
    from attempt 2's own exact Gamma(k,1) pivotal fact (Proposition, S2.1 of
    attempt2_data_driven_envelope.md): k*alpha/alpha_hill ~ Gamma(k,1) EXACTLY under the
    exact-Pareto-beyond-threshold hypothesis, for every finite k.

    alpha_L is computed by calling the imported hill_alpha_lower_bound() directly (the actual
    Hill-estimator computation, unmodified). alpha_U is the SAME pivot's upper quantile,
    applied to the SAME alpha_hill that function already computed and returns -- not a
    different or reimplemented estimator, just the mirror-image tail of the identical Gamma
    quantile function already in use for alpha_L.
    """
    alpha_L, T, alpha_hill = hill_alpha_lower_bound(mags, k, beta1)
    q_hi = stats.gamma.ppf(1.0 - beta1, k)   # same Gamma(k,1) pivot, upper quantile
    alpha_U = alpha_hill * q_hi / k
    return {
        "k": int(k), "n_side": int(len(mags)), "threshold_T": float(T),
        "alpha_hill": float(alpha_hill),
        "alpha_L_95": float(alpha_L), "alpha_U_95": float(alpha_U),
        "beta1_each_side": beta1, "ci_confidence": 1.0 - 2 * beta1,
    }


def classify(alpha_L, alpha_U):
    if alpha_L > 1.3:
        return "comfortably_safe"
    if alpha_U < 1.1 or (alpha_L <= 1.0 <= alpha_U):
        return "dangerous"
    return "borderline"


def k_grid_for(n_side, n_points=7, k_min=25, k_max_frac=0.15, k_max_cap=20000):
    k_max = max(k_min + 5, min(int(n_side * k_max_frac), k_max_cap, n_side // 3))
    if k_max <= k_min:
        return [max(5, n_side // 4)]
    grid = np.unique(np.round(np.geomspace(k_min, k_max, n_points)).astype(int))
    return [int(k) for k in grid if k >= 5 and k < n_side]


def select_plateau_k(k_grid, alpha_hills):
    """Automated Hill-plot 'plateau' finder: the classical bias-variance tradeoff (small k =
    high variance / low bias since only extreme obs used; large k = low variance / high bias
    since bulk, non-tail observations start contaminating the fit) is usually resolved by
    eyeballing a Hill plot (alpha_hat(k) vs k) for the widest visually flat stretch. This
    automates that: restrict to the middle 60% of the tested k-grid (excluding the smallest,
    highest-variance and the largest, most bulk-contaminated ends), then pick the k whose
    local two-sided relative slope of alpha_hat(k) is smallest (flattest plateau point)."""
    n = len(k_grid)
    if n <= 2:
        return k_grid[n // 2]
    lo = max(1, int(round(n * 0.2)))
    hi = min(n - 2, int(round(n * 0.8)))
    if lo > hi:
        lo = hi = n // 2
    best_i, best_score = None, np.inf
    for i in range(lo, hi + 1):
        d_prev = abs(alpha_hills[i] - alpha_hills[i - 1]) / max(alpha_hills[i - 1], 1e-9)
        d_next = abs(alpha_hills[i + 1] - alpha_hills[i]) / max(alpha_hills[i], 1e-9) if i + 1 < n else d_prev
        score = 0.5 * (d_prev + d_next)
        if score < best_score:
            best_score, best_i = score, i
    return k_grid[best_i]


def sqrt_n_k(n_side):
    return max(25, int(round(np.sqrt(n_side))))


def analyze_one_sided(mags, label):
    mags = np.asarray(mags, dtype=np.float64)
    mags = mags[mags > 0]
    n_side = len(mags)
    if n_side < 150:
        return {"label": label, "n_side": int(n_side), "skipped": "too few observations (<150)"}

    k_grid = k_grid_for(n_side)
    sensitivity = []
    alpha_hills = []
    for k in k_grid:
        res = hill_two_sided_ci(mags, k)
        sensitivity.append(res)
        alpha_hills.append(res["alpha_hill"])

    k_plateau = select_plateau_k(k_grid, alpha_hills)
    k_sqrtn = sqrt_n_k(n_side)
    # snap the sqrt(n) reference k onto the nearest tested grid point (report both, but avoid
    # a second, un-cross-checked Hill call outside the already-validated grid)
    k_sqrtn_snapped = min(k_grid, key=lambda kk: abs(kk - k_sqrtn))

    primary = next(r for r, k in zip(sensitivity, k_grid) if k == k_plateau)
    reference = next(r for r, k in zip(sensitivity, k_grid) if k == k_sqrtn_snapped)

    classification = classify(primary["alpha_L_95"], primary["alpha_U_95"])

    return {
        "label": label,
        "n_side": int(n_side),
        "k_grid_tested": k_grid,
        "k_selection_method": (
            "plateau (flattest local slope of alpha_hat(k) over the middle 60% of a "
            "log-spaced k-grid from ~25 to ~15% of n_side, capped at 20000) -- an automated "
            "proxy for eyeballing a Hill plot's stable stretch"
        ),
        "k_selected_plateau": int(k_plateau),
        "k_reference_sqrt_n": int(k_sqrtn),
        "k_reference_sqrt_n_snapped_to_grid": int(k_sqrtn_snapped),
        "sensitivity_grid": sensitivity,
        "primary_result_at_plateau_k": primary,
        "reference_result_at_sqrt_n_k": reference,
        "classification_at_plateau_k": classification,
    }


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_fx_gold(path):
    t0 = time.time()
    df = pd.read_csv(path, usecols=["datetime", "close"])
    df["datetime"] = pd.to_datetime(df["datetime"], format="%Y.%m.%d %H:%M")
    df = df.sort_values("datetime").reset_index(drop=True)
    print(f"  loaded {path} ({len(df)} rows) in {time.time()-t0:.1f}s")
    return df


def load_crypto(path):
    t0 = time.time()
    df = pd.read_csv(path, usecols=["open_time_ms", "close"])
    df["datetime"] = pd.to_datetime(df["open_time_ms"], unit="ms")
    df = df.sort_values("datetime").reset_index(drop=True)
    print(f"  loaded {path} ({len(df)} rows) in {time.time()-t0:.1f}s")
    return df[["datetime", "close"]]


def log_returns(close_series):
    c = close_series.values.astype(np.float64)
    c = c[c > 0]
    return np.diff(np.log(c))


def resample_last(df, rule):
    s = df.set_index("datetime")["close"].resample(rule).last().dropna()
    return s


def crisis_slice(df):
    mask = (df["datetime"] >= CRISIS_START) & (df["datetime"] <= CRISIS_END)
    return df.loc[mask].reset_index(drop=True)


# ---------------------------------------------------------------------------
# Per-asset driver
# ---------------------------------------------------------------------------

def analyze_asset_frequency(returns, asset, freq, subsample="full"):
    pos = returns[returns > 0]
    neg = -returns[returns < 0]
    pooled = np.abs(returns[returns != 0])  # what Theorem D's OWN construction actually pools

    out = {"asset": asset, "frequency": freq, "subsample": subsample,
           "n_total_nonzero_returns": int(len(returns[returns != 0]))}
    out["right_tail_gains"] = analyze_one_sided(pos, f"{asset}_{freq}_{subsample}_RIGHT_gains")
    out["left_tail_losses"] = analyze_one_sided(neg, f"{asset}_{freq}_{subsample}_LEFT_losses")
    out["pooled_both_tails_as_theoremD_uses"] = analyze_one_sided(
        pooled, f"{asset}_{freq}_{subsample}_POOLED")
    return out


def hand_verify_spot_check(mags, k, label):
    """Independent, from-scratch hand recomputation of ONE Hill estimator + CI call, matching
    this project's own established verification discipline (attempt1 Theorem C's true_W1 bug,
    attempt2's three bugs -- all caught by exactly this kind of by-hand re-derivation, not by
    trusting the machinery). Recomputes log-spacings and the Hill formula manually, without
    calling hill_alpha_lower_bound or hill_two_sided_ci, then compares."""
    x = np.sort(np.asarray(mags, dtype=np.float64))
    K1 = len(x)
    u = x[K1 - k - 1]          # (k+1)-th largest value = threshold
    top_k = x[K1 - k: K1]      # the k values strictly above the threshold
    log_ratios = np.log(top_k / u)
    H_manual = np.sum(log_ratios) / k
    alpha_hill_manual = 1.0 / H_manual
    w_beta1_manual = stats.gamma.ppf(BETA1_ONE_SIDE, k) / k
    alpha_L_manual = alpha_hill_manual * w_beta1_manual
    w_hi_manual = stats.gamma.ppf(1.0 - BETA1_ONE_SIDE, k) / k
    alpha_U_manual = alpha_hill_manual * w_hi_manual

    via_function = hill_two_sided_ci(mags, k)

    report = {
        "label": label, "k": int(k), "n_side": int(K1),
        "manual_threshold_T": float(u),
        "manual_alpha_hill": float(alpha_hill_manual),
        "manual_alpha_L_95": float(alpha_L_manual),
        "manual_alpha_U_95": float(alpha_U_manual),
        "function_threshold_T": via_function["threshold_T"],
        "function_alpha_hill": via_function["alpha_hill"],
        "function_alpha_L_95": via_function["alpha_L_95"],
        "function_alpha_U_95": via_function["alpha_U_95"],
        "max_abs_diff": float(max(
            abs(u - via_function["threshold_T"]),
            abs(alpha_hill_manual - via_function["alpha_hill"]),
            abs(alpha_L_manual - via_function["alpha_L_95"]),
            abs(alpha_U_manual - via_function["alpha_U_95"]),
        )),
    }
    assert report["max_abs_diff"] < 1e-9, f"Hand-verification MISMATCH: {report}"
    print(f"  [spot-check OK] {label}: manual alpha_hill={alpha_hill_manual:.6f} "
          f"vs function={via_function['alpha_hill']:.6f}, "
          f"max_abs_diff={report['max_abs_diff']:.2e}")
    return report


def sanity_check_weekend_filler():
    """Confirms the documented filler-row phenomenon before relying on the 'no explicit
    filtering needed' argument in this file's module docstring."""
    df = pd.read_csv(os.path.join(XAUUSD_SYSTEM_DIR, "bars_2020_2026.csv"),
                      usecols=["datetime", "close", "tick_volume"])
    df["datetime"] = pd.to_datetime(df["datetime"], format="%Y.%m.%d %H:%M")
    dow = df["datetime"].dt.dayofweek
    v1 = df["tick_volume"] == 1
    frac_v1 = v1.mean()
    frac_v1_weekend = v1[dow.isin([5, 6])].mean() if v1[dow.isin([5, 6])].size else float("nan")
    frac_weekend_that_is_v1 = (v1 & dow.isin([5, 6])).sum() / max(1, v1.sum())
    ret = np.diff(np.log(df["close"].values))
    frac_zero_ret = float(np.mean(ret == 0))
    out = {
        "frac_rows_tick_volume_eq_1": float(frac_v1),
        "frac_of_tick_volume_eq_1_rows_that_are_weekend": float(frac_weekend_that_is_v1),
        "frac_returns_exactly_zero": frac_zero_ret,
    }
    print("  weekend-filler sanity check:", out)
    del df
    gc.collect()
    return out


def main():
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    results = {"beta_total": BETA_TOTAL, "ci_confidence": 1 - BETA_TOTAL,
               "crisis_window": [CRISIS_START, CRISIS_END]}

    print("=== sanity check: weekend filler-bar phenomenon (XAUUSD 1-min) ===")
    results["weekend_filler_sanity_check"] = sanity_check_weekend_filler()

    per_asset_freq = []

    # ---------------- XAUUSD, USDJPY, GBPJPY ----------------
    fx_files = {
        "XAUUSD": os.path.join(XAUUSD_SYSTEM_DIR, "bars_2020_2026.csv"),
        "USDJPY": os.path.join(XAUUSD_SYSTEM_DIR, "bars_USDJPY_full.csv"),
        "GBPJPY": os.path.join(XAUUSD_SYSTEM_DIR, "bars_GBPJPY_full.csv"),
    }
    for asset, path in fx_files.items():
        print(f"=== {asset} ===")
        df = load_fx_gold(path)

        print(f"  {asset} 1-minute...")
        ret_1min = log_returns(df["close"])
        per_asset_freq.append(analyze_asset_frequency(ret_1min, asset, "1min"))

        print(f"  {asset} hourly-aggregated...")
        s_hour = resample_last(df, "1h")
        ret_hour = log_returns(s_hour)
        per_asset_freq.append(analyze_asset_frequency(ret_hour, asset, "hourly_agg"))

        print(f"  {asset} daily-aggregated...")
        s_day = resample_last(df, "1D")
        ret_day = log_returns(s_day)
        per_asset_freq.append(analyze_asset_frequency(ret_day, asset, "daily_agg"))

        print(f"  {asset} COVID crisis sub-sample (hourly-agg, {CRISIS_START}..{CRISIS_END})...")
        df_crisis = crisis_slice(df)
        s_crisis_hour = resample_last(df_crisis, "1h")
        ret_crisis_hour = log_returns(s_crisis_hour)
        per_asset_freq.append(analyze_asset_frequency(
            ret_crisis_hour, asset, "hourly_agg", subsample="covid_crisis_2020-02-20_to_04-30"))

        del df, ret_1min, s_hour, ret_hour, s_day, ret_day, df_crisis, s_crisis_hour, ret_crisis_hour
        gc.collect()

    # ---------------- BTC, ETH ----------------
    crypto_files = {
        "BTCUSDT": os.path.join(CRYPTO_DATA_DIR, "BTCUSDT_spot_1h_full.csv"),
        "ETHUSDT": os.path.join(CRYPTO_DATA_DIR, "ETHUSDT_spot_1h_full.csv"),
    }
    for asset, path in crypto_files.items():
        print(f"=== {asset} ===")
        df = load_crypto(path)

        print(f"  {asset} hourly (native)...")
        ret_hour = log_returns(df["close"])
        per_asset_freq.append(analyze_asset_frequency(ret_hour, asset, "hourly_native"))

        print(f"  {asset} daily-aggregated...")
        s_day = resample_last(df, "1D")
        ret_day = log_returns(s_day)
        per_asset_freq.append(analyze_asset_frequency(ret_day, asset, "daily_agg"))

        print(f"  {asset} COVID crisis sub-sample (hourly-native, {CRISIS_START}..{CRISIS_END})...")
        df_crisis = crisis_slice(df)
        ret_crisis_hour = log_returns(df_crisis["close"])
        per_asset_freq.append(analyze_asset_frequency(
            ret_crisis_hour, asset, "hourly_native", subsample="covid_crisis_2020-02-20_to_04-30"))

        del df, ret_hour, s_day, ret_day, df_crisis, ret_crisis_hour
        gc.collect()

    results["per_asset_frequency"] = per_asset_freq

    # ---------------- hand-verification spot check ----------------
    print("=== hand-verification spot check ===")
    # Re-derive one concrete case end-to-end: XAUUSD daily-aggregated, right tail (gains).
    df_xau = load_fx_gold(fx_files["XAUUSD"])
    s_day = resample_last(df_xau, "1D")
    ret_day = log_returns(s_day)
    pos_day = ret_day[ret_day > 0]
    # use the plateau k already selected above for this exact series, for an apples-to-apples check
    xau_daily_right = next(
        r for r in per_asset_freq
        if r["asset"] == "XAUUSD" and r["frequency"] == "daily_agg" and r["subsample"] == "full"
    )["right_tail_gains"]
    k_check = xau_daily_right["k_selected_plateau"]
    spot_check = hand_verify_spot_check(pos_day, k_check, "XAUUSD_daily_agg_RIGHT_gains")
    results["hand_verification_spot_check"] = spot_check
    del df_xau, s_day, ret_day, pos_day
    gc.collect()

    with open(RESULTS_PATH, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
