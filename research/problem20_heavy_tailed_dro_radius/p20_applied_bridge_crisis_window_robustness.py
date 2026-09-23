"""
Problem 20 applied bridge, step 1 -- ADDENDUM: crisis-window and k-selection robustness check
for crypto (BTC/ETH), responding to independent adversarial verification of
`p20_applied_bridge_real_tail_indices.py`.

WHAT THE VERIFICATION FOUND (arithmetic confirmed correct throughout -- this is a framing/
robustness correction, not a bug fix):

  1. The original script's k-selection (7-point log-spaced grid + a "flattest local slope"
     heuristic) is a simple, non-standard proxy, not a recognized EVT method (e.g.
     Drees-Kaufmann's plateau test or Hall's bootstrap-based asymptotic-MSE-optimal k). For
     BTCUSDT's COVID-crisis left tail, a DENSE (every-k, not 7-point) scan shows the true
     Hill curve is genuinely noisy across the whole small-sample k-range (n~800), not a real
     plateau -- the original script's selected k=42 happened to sit on a locally-flat 3-point
     stretch on the high (safer-looking) side of that noise, 15-30 points away from a
     k=60-100 region where alpha_hill drops to ~1.5-1.6.

  2. The original script tested exactly ONE crisis-window definition (2020-02-20 to
     2020-04-30, 70 days). Independent reruns of the IDENTICAL k-grid+plateau algorithm on a
     narrower 1-month window (2020-03-01 to 03-31) and a 2-week crash-core window (2020-03-09
     to 03-23) found several combinations flip to "borderline" AT THE PRIMARY (plateau-
     selected) k for the narrower windows -- not only at a worst-case k the way the original
     note's own S3.2 footnote framed it.

Nothing in either check crossed into the "dangerous" classification (CI upper bound <1.1, or
CI including 1.0) at ANY k or window tested -- that qualitative floor survives. What does NOT
survive is describing the crypto-crisis reading as "safe with a comfortable margin, only an
unlucky-k footnote" -- the correct description is "never dangerous, but genuinely sensitive to
both window-boundary and k choice, including at the primary selected k for some windows."

This script:
  (a) Reruns BTC/ETH tail-index estimation across THREE crisis-window definitions (the
      original 70-day window, a 1-month crash window, and a 2-week crash-core window), each
      via the SAME reused Hill machinery (`hill_two_sided_ci`, itself built on
      `hill_alpha_lower_bound` from p20_attempt2_data_driven_envelope.py) and the SAME 7-point
      plateau-selection algorithm as the original script, for direct comparability.
  (b) Adds a DENSE (every integer k, not 7 log-spaced points) sweep for each
      asset x window x side, reporting the full min/mean/max of alpha_hill and of the CI lower
      bound across that dense range, plus the fraction of tested k that would classify
      "borderline" or worse -- a genuine k-sensitivity BAND rather than one selected point.

FX/gold (XAUUSD/USDJPY/GBPJPY) are deliberately NOT rerun here: the original 70-day-window
sweep already showed zero k-sensitivity for those three assets (CI lower bounds 1.99-3.43
throughout every tested k in every frequency), so a narrower-window recheck would not be
informative in the same way a crypto recheck is -- this is a stated, reasoned scope
restriction, not an oversight.
"""
import gc
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p20_attempt2_data_driven_envelope import hill_alpha_lower_bound  # noqa: E402
from p20_applied_bridge_real_tail_indices import (  # noqa: E402
    hill_two_sided_ci, k_grid_for, select_plateau_k, classify, CRYPTO_DATA_DIR, load_crypto,
    log_returns, BETA1_ONE_SIDE,
)

RESULTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "results", "p20_applied_bridge_crisis_window_robustness.json")

WINDOWS = {
    "COVID_70day_original": ("2020-02-20", "2020-04-30"),
    "COVID_1month_crash": ("2020-03-01", "2020-03-31"),
    "COVID_2week_crash_core": ("2020-03-09", "2020-03-23"),
}


def window_slice(df, start, end):
    mask = (df["datetime"] >= start) & (df["datetime"] <= end)
    return df.loc[mask].reset_index(drop=True)


def dense_k_sweep(mags, k_min=15, k_max_frac=0.35, k_max_cap=150, step=1):
    """Every-integer-k sweep (not 7 log-spaced points) to characterize the TRUE shape of the
    small-sample Hill curve -- this is what the adversarial verification used to show the
    original 7-point grid could land on a locally-flat-by-chance point."""
    mags = np.asarray(mags, dtype=np.float64)
    mags = mags[mags > 0]
    n_side = len(mags)
    k_max = min(int(n_side * k_max_frac), k_max_cap, n_side - 5)
    if k_max <= k_min:
        return None
    ks = list(range(k_min, k_max + 1, step))
    alpha_hills, alpha_Ls, alpha_Us = [], [], []
    for k in ks:
        r = hill_two_sided_ci(mags, k)
        alpha_hills.append(r["alpha_hill"])
        alpha_Ls.append(r["alpha_L_95"])
        alpha_Us.append(r["alpha_U_95"])
    alpha_hills = np.array(alpha_hills)
    alpha_Ls = np.array(alpha_Ls)
    alpha_Us = np.array(alpha_Us)
    classifications = [classify(aL, aU) for aL, aU in zip(alpha_Ls, alpha_Us)]
    n_borderline_or_worse = sum(c != "comfortably_safe" for c in classifications)
    n_dangerous = sum(c == "dangerous" for c in classifications)

    # Separately: restrict to k>=25 (the original script's own floor, and a more conventional
    # "not absurdly small" Hill-estimator k) -- k=15-24 carries the estimator's own most
    # extreme small-sample variance (as few as 15-24 order statistics feeding the whole fit),
    # so lumping it in with k=25-150 would overstate how bad "reasonable" choices look.
    # Reported separately, not silently excluded.
    mask25 = np.array(ks) >= 25
    if mask25.sum() > 0:
        cls25 = [c for c, m in zip(classifications, mask25) if m]
        n_bw25 = sum(c != "comfortably_safe" for c in cls25)
        n_dg25 = sum(c == "dangerous" for c in cls25)
        reasonable_k_summary = {
            "k_range": [int(np.array(ks)[mask25].min()), int(np.array(ks)[mask25].max())],
            "n_k_tested": int(mask25.sum()),
            "ci_lower_bound_min": float(alpha_Ls[mask25].min()),
            "ci_lower_bound_min_at_k": int(np.array(ks)[mask25][int(np.argmin(alpha_Ls[mask25]))]),
            "frac_k_borderline_or_worse": n_bw25 / mask25.sum(),
            "frac_k_dangerous": n_dg25 / mask25.sum(),
        }
    else:
        reasonable_k_summary = None

    return {
        "n_side": int(n_side),
        "k_range_tested": [ks[0], ks[-1]],
        "n_k_tested": len(ks),
        "alpha_hill_min": float(alpha_hills.min()),
        "alpha_hill_max": float(alpha_hills.max()),
        "alpha_hill_mean": float(alpha_hills.mean()),
        "alpha_hill_range_note": "genuine noise band across every tested k, not a plateau, if wide",
        "ci_lower_bound_min": float(alpha_Ls.min()),
        "ci_lower_bound_min_at_k": int(ks[int(np.argmin(alpha_Ls))]),
        "ci_upper_bound_min": float(alpha_Us.min()),
        "frac_k_borderline_or_worse": n_borderline_or_worse / len(ks),
        "frac_k_dangerous": n_dangerous / len(ks),
        "worst_classification_over_dense_grid": (
            "dangerous" if n_dangerous > 0 else
            ("borderline" if n_borderline_or_worse > 0 else "comfortably_safe")
        ),
        "restricted_to_k_geq_25": reasonable_k_summary,
        "full_table": [
            {"k": int(k), "alpha_hill": float(ah), "alpha_L_95": float(al), "alpha_U_95": float(au),
             "classification": c}
            for k, ah, al, au, c in zip(ks, alpha_hills, alpha_Ls, alpha_Us, classifications)
        ],
    }


def analyze_window(returns, asset, window_label):
    pos = returns[returns > 0]
    neg = -returns[returns < 0]
    pooled = np.abs(returns[returns != 0])
    out = {"asset": asset, "window": window_label, "n_total_nonzero_returns": int(len(returns[returns != 0]))}
    for side_label, arr in [("right_tail_gains", pos), ("left_tail_losses", neg),
                             ("pooled_both_tails", pooled)]:
        n_side = len(arr[arr > 0])
        if n_side < 100:
            out[side_label] = {"skipped": "too few observations (<100)", "n_side": int(n_side)}
            continue
        k_grid = k_grid_for(n_side, n_points=7, k_min=15, k_max_frac=0.35, k_max_cap=150)
        sensitivity = [hill_two_sided_ci(arr[arr > 0], k) for k in k_grid]
        alpha_hills = [r["alpha_hill"] for r in sensitivity]
        k_plateau = select_plateau_k(k_grid, alpha_hills)
        primary = next(r for r, k in zip(sensitivity, k_grid) if k == k_plateau)
        primary_class = classify(primary["alpha_L_95"], primary["alpha_U_95"])
        dense = dense_k_sweep(arr[arr > 0])
        out[side_label] = {
            "n_side": int(n_side),
            "k_grid_tested_7pt": k_grid,
            "k_selected_plateau": int(k_plateau),
            "primary_result_at_plateau_k": primary,
            "primary_classification": primary_class,
            "dense_every_k_sweep": dense,
        }
    return out


def main():
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    results = {"windows_tested": WINDOWS, "note": (
        "Addendum to p20_applied_bridge_real_tail_indices.json, responding to adversarial "
        "verification that found the original single-70-day-window + 7-point-grid framing "
        "overstated robustness for BTC/ETH COVID-crisis tail-index classification."
    )}
    per_window = []

    for asset, fname in [("BTCUSDT", "BTCUSDT_spot_1h_full.csv"), ("ETHUSDT", "ETHUSDT_spot_1h_full.csv")]:
        print(f"=== {asset} ===")
        df = load_crypto(os.path.join(CRYPTO_DATA_DIR, fname))
        for window_label, (start, end) in WINDOWS.items():
            print(f"  window {window_label} ({start}..{end})...")
            df_w = window_slice(df, start, end)
            ret = log_returns(df_w["close"])
            per_window.append(analyze_window(ret, asset, window_label))
        del df
        gc.collect()

    results["per_asset_window"] = per_window

    with open(RESULTS_PATH, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
