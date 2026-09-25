"""
CORRECTION NOTICE (2026-09-25).  The output of THIS script is gap-contaminated and its headline reading
(second-factor strength ~0.8 in mid-2022..late-2023) is RETRACTED.  `panel.dropna(how="any")` below silently
deletes 334 calendar days (five symbols -- FTT, CVC, LUNA, STRAX, QUICK -- have trading-history holes), so the
1370 retained rows span 1703 calendar days and np.log(P[1:]/P[:-1]) turns the holes into multi-day "daily"
returns (18, 311 and 8 days).  The 311-day row dominates the second singular direction (87% of its whole-sample
sum of squares) and every window containing it reads ~0.80.  This script's CODE is left UNCHANGED so its stored JSON
stays reproducible (p24_exp4b_gap_artefact_diagnostic.py reproduces it to 1e-11 and then corrects it); the
"half_window" wording in the config below is also wrong: the window is 182 ROWS wide (half-width ~91 rows).
See the "Corrections" section of the note.
SECOND-PASS ADDENDUM (2026-09-25): only this DOCSTRING was edited (aim (iii) below is struck) and the stored
results/p24_exp4_real_data_crypto_xsec.json now carries a top-level "STATUS" key saying RETRACTED; no computed value changed.

Experiment 4 -- applied bridge (descriptive only, no ground truth available; per this
project's standing instruction, this does NOT validate or invalidate Theorem L1's rate --
real alpha_j(t) paths are never known, so there is nothing to check the rate AGAINST. What
this experiment CAN honestly show: (i) whether a real, large-N crypto panel exists in this
project's data at all (D:\\market-dynamics-research\\data\\crypto_xsec_vision has 663 Binance
USDT spot pairs, daily bars; 251 symbols have >=1500 overlapping days) -- yes; (ii) whether
the local estimator, run on real (non-simulated) returns, produces stable, sensibly-ordered,
non-degenerate output rather than nonsense; (iii) [STRUCK 2026-09-25: this aim produced the RETRACTED
"regime pattern"; the ~0.8 plateau was a data-gap artefact] whether estimated factor strength for the
2nd/3rd factor visibly moves across well-known crypto market regimes (2021 bull -> 2022
crash/contagion -> 2023-24 recovery) [struck: "which is the kind of qualitative pattern that
motivated this whole problem" -- the corrected panels support no such pattern], without claiming
this constitutes a formal test of anything.
"""
import json
import time
import numpy as np
import pandas as pd
import glob
import os

from p24_common import estimate_Q_global, project, alpha_hat_local, alpha_hat_global

DATA_DIR = r"D:\market-dynamics-research\data\crypto_xsec_vision\spot_1d"
OUT = "results/p24_exp4_real_data_crypto_xsec.json"


def load_panel(start_cutoff="2022-01-01", end_slack_days=5):
    """Select symbols that (a) started trading by start_cutoff and (b) are still listed
    near the panel's global last date (within end_slack_days) -- avoids the naive
    "min_rows>=X" filter silently admitting symbols with 1500+ rows from a totally
    different, non-overlapping historical window (delisted-and-relisted tokens, etc.),
    which is what produced a near-empty 227-day inner join on a first pass of this script
    (recorded here rather than silently fixed, per this project's convention). Then take
    the inner join of dates among exactly those symbols."""
    files = sorted(glob.glob(os.path.join(DATA_DIR, "*.csv")))
    raw = {}
    for f in files:
        sym = os.path.basename(f).replace(".csv", "")
        try:
            df = pd.read_csv(f, usecols=["open_time_ms", "close"])
        except Exception:
            continue
        if len(df) < 100:
            continue
        raw[sym] = df.drop_duplicates(subset="open_time_ms").set_index("open_time_ms")["close"]

    global_max = max(s.index.max() for s in raw.values())
    cutoff_ms = pd.Timestamp(start_cutoff).value // 10**6
    selected = {sym: s for sym, s in raw.items()
                if s.index.min() <= cutoff_ms and s.index.max() >= global_max - end_slack_days * 86400000}
    panel = pd.DataFrame(selected)
    panel = panel[panel.index >= cutoff_ms]
    panel = panel.dropna(axis=0, how="any")
    return panel


def run():
    panel = load_panel(start_cutoff="2022-01-01")
    print("panel shape (dates x symbols):", panel.shape)
    dates = pd.to_datetime(panel.index, unit="ms")
    rets = np.log(panel.values[1:, :] / panel.values[:-1, :])
    dates = dates[1:]
    T, d = rets.shape
    print("returns shape:", rets.shape, "date range:", dates[0], "to", dates[-1])

    # standardize each column (cross-sectionally comparable scale; a standard step before
    # any PCA-type factor extraction on assets with wildly different volatility)
    rets_std = (rets - rets.mean(axis=0, keepdims=True)) / (rets.std(axis=0, keepdims=True) + 1e-12)

    r = 4  # look at the top 4 components; factor 1 is almost always "crypto beta"
    Qhat = estimate_Q_global(rets_std, r=r)
    Y = project(rets_std, Qhat)

    alpha_global = alpha_hat_global(Y, d).tolist()
    print("GLOBAL (whole-sample) factor strengths, top", r, ":", alpha_global)

    u_grid = (np.arange(1, T + 1) - 0.5) / T
    # rolling local windows: ~6-month half-width, stepped every ~1 month, staying interior
    h = 0.5 * (182.0 / T)  # ~6 months half-width, expressed as a fraction of the sample
    step_days = 30
    u0s = []
    t0 = int(round(h * T)) + 1
    t1 = T - int(round(h * T)) - 1
    for t in range(t0, t1, step_days):
        u0s.append(t / T)

    rows = []
    for u0 in u0s:
        ahat, T_eff = alpha_hat_local(Y, u_grid, u0, h, d)
        if ahat is None:
            continue
        idx = int(round(u0 * T))
        idx = min(max(idx, 0), T - 1)
        rows.append({
            "u0": u0, "date": str(dates[idx].date()), "T_eff": T_eff,
            "alpha_est_sorted_desc": sorted(ahat.tolist(), reverse=True),
        })

    for row in rows[::3]:
        print(row["date"], row["T_eff"], [round(a, 3) for a in row["alpha_est_sorted_desc"]])

    out = {
        "config": {"start_cutoff": "2022-01-01", "N_symbols": d, "T_days": T, "r": r,
                   "h_fraction": h, "h_days_approx": h * T * 2,
                   "date_start": str(dates[0].date()), "date_end": str(dates[-1].date())},
        "symbols": list(panel.columns),
        "global_alpha_top_r": alpha_global,
        "rolling_local": rows,
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    t0 = time.time()
    run()
    print("elapsed", time.time() - t0)
