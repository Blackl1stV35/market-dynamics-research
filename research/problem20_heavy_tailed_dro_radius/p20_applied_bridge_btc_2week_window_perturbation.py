"""
Problem 20 applied bridge -- FINAL correction check on the BTC 2-week crash-core "dangerous"
finding from p20_applied_bridge_crisis_window_robustness.py.

An independent, focused adversarial verification of that finding (BTCUSDT, 2020-03-09 to
2020-03-23, left tail/losses, k=49-58 crossing into "dangerous") reproduced the underlying
arithmetic exactly and confirmed the event is genuine (BTC's documented "Black Thursday"
crash -- single-hour moves of -20.1% and -19.0% are in the raw data, checked directly below)
and that the qualitative pattern (alpha_hill dropping from ~1.8-1.9 to ~1.2-1.5 past k~45) is
real and reproduces across nearby window choices. BUT the verification found the SPECIFIC
"dangerous" classification (CI crossing below 1.0) does not survive a discriminating check:
a window with MORE data covering the same event, at the SAME underlying k region, pulls the
CI lower bound back above 1.0 (reverting to "borderline") despite showing the same point-
estimate pattern -- the classic signature of Hill-estimator small-sample CI fragility at an
excessive k-fraction (k=49-58 is 29-35% of only n=168 one-sided observations, versus the
classical k~sqrt(n) starting-point heuristic's suggestion of k~13 here), not evidence that
BTC's true population tail index actually sits at or below 1.0.

This script reproduces that check independently (own implementation reusing the same
`hill_two_sided_ci` / plateau machinery, not copying externally-reported numbers) via two
things:
  1. A direct read of the raw hourly BTCUSDT bars around 2020-03-12 ("Black Thursday"),
     confirming the two largest single-hour moves are genuinely as extreme as claimed.
  2. A window-perturbation sweep: the original 2-week window (2020-03-09 to 2020-03-23) plus
     4 nearby shifted/narrower variants, plus 3 different ways of widening it to ~3 weeks
     (forward, backward, and centered) -- reporting the left-tail (losses) primary-k and
     dense-sweep result for every variant side by side.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p20_applied_bridge_crisis_window_robustness import window_slice, analyze_window  # noqa: E402
from p20_applied_bridge_real_tail_indices import load_crypto, log_returns, CRYPTO_DATA_DIR  # noqa: E402

RESULTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "results", "p20_applied_bridge_btc_2week_window_perturbation.json")

NEARBY_VARIANTS = {
    "orig_2week": ("2020-03-09", "2020-03-23"),
    "shift_back_1day": ("2020-03-08", "2020-03-22"),
    "shift_fwd_1day": ("2020-03-10", "2020-03-24"),
    "shift_back_3day": ("2020-03-06", "2020-03-20"),
    "shift_fwd_3day": ("2020-03-12", "2020-03-26"),
}
WIDENED_3WEEK_VARIANTS = {
    "3week_widen_forward": ("2020-03-09", "2020-03-30"),   # extend into the recovery period
    "3week_widen_centered": ("2020-03-06", "2020-03-27"),  # extend symmetrically
    "3week_widen_backward": ("2020-02-27", "2020-03-20"),  # extend into the pre-crash weeks
}


def check_black_thursday_moves(df):
    """Direct read of the raw hourly bars around 2020-03-12, confirming the two largest
    single-hour drops are genuinely as extreme as the independent verification reported."""
    import numpy as np
    mask = (df["datetime"] >= "2020-03-11") & (df["datetime"] <= "2020-03-13")
    dfw = df.loc[mask].reset_index(drop=True)
    closes = dfw["close"].values
    rets = closes[1:] / closes[:-1] - 1.0
    order = np.argsort(rets)
    worst2 = order[:2]
    out = []
    for i in worst2:
        out.append({
            "datetime_from": str(dfw["datetime"].iloc[i]),
            "datetime_to": str(dfw["datetime"].iloc[i + 1]),
            "pct_move": float(rets[i] * 100),
        })
    return sorted(out, key=lambda r: r["pct_move"])


def main():
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    df = load_crypto(os.path.join(CRYPTO_DATA_DIR, "BTCUSDT_spot_1h_full.csv"))

    black_thursday = check_black_thursday_moves(df)
    print("Black Thursday single-hour moves (2020-03-11 to 03-13):")
    for m in black_thursday:
        print(f"  {m['datetime_from']} -> {m['datetime_to']}: {m['pct_move']:.1f}%")

    results = {"black_thursday_single_hour_moves_pct": black_thursday, "variants": {}}

    all_variants = {**NEARBY_VARIANTS, **WIDENED_3WEEK_VARIANTS}
    for label, (start, end) in all_variants.items():
        dfw = window_slice(df, start, end)
        ret = log_returns(dfw["close"])
        r = analyze_window(ret, "BTCUSDT", label)
        left = r["left_tail_losses"]
        results["variants"][label] = {"window": [start, end], "left_tail_losses": left}
        if left.get("skipped"):
            print(f"{label}: SKIPPED")
            continue
        p = left["primary_result_at_plateau_k"]
        dn = left["dense_every_k_sweep"]
        r25 = dn["restricted_to_k_geq_25"]
        print(f"{label} ({start}..{end}): n={left['n_side']} primary_k={left['k_selected_plateau']} "
              f"alpha_hill={p['alpha_hill']:.3f} CI=[{p['alpha_L_95']:.3f},{p['alpha_U_95']:.3f}] "
              f"class={left['primary_classification']}  | k>=25: min_ciL={r25['ci_lower_bound_min']:.3f}"
              f"@k{r25['ci_lower_bound_min_at_k']} frac_dangerous={r25['frac_k_dangerous']:.2f}")

    with open(RESULTS_PATH, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
