"""
Pre-registered empirical test (see attempt1.md Part B for the full pre-registration,
written and committed BEFORE this script was run).

Primary hypothesis H1 (derived from Part A's "funding = crowding/inventory-risk cost,
not Kyle-Back informational adverse selection" conclusion):
    R_t^h = a + b*fund_t + c*mom7_t + eps_t
    H0: b = 0.   Theory-specific alternative: b < 0 (elevated funding predicts
    REVERSAL beyond momentum -- the inventory/crowding-cost-consistent prediction).
    Competing (Kyle-Back informational) prediction: b >= 0 (continuation).
    Pre-registered success criterion for "H1 supported": one-sided p<0.05 (circular-
    shift null) in a MAJORITY (>=5/8) of the (asset x horizon) primary cells, AND
    sign(b_hat)<0 in >=6/8 cells.

Secondary H1b (funding acceleration, exploratory, two-sided, no pass/fail gate):
    R_t^h = a + b*fund_t + b2*fund_accel_t + c*mom7_t + eps_t, test b2.

Secondary/exploratory H2 (adapted OHLCV-only order-flow proxy vs funding):
    R_t^h = a + b*fund_t + d*of7_t + c*mom7_t + eps_t, test d, compare sign(d) to sign(b).

All three use the circular-shift null (nulltest.py), validated in size_check.py.
Naive OLS (Newey-West HAC, lags=h) p-values are also reported for CONTRAST ONLY --
size_check.py shows naive inference is badly anti-conservative here at h>1; the
circular-shift p-value is the one that counts.

Output -> results/test_results.json, results/test_results.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from nulltest import circular_shift_test

HERE = Path(__file__).resolve().parent
RES = HERE / "results"

HORIZONS = [1, 3, 7, 14]
ASSETS = ["btc", "eth"]
N_REPS = 2000
BUFFER = 30
SEED_BASE = 20260802


def load_panel(sym):
    df = pd.read_csv(RES / f"panel_{sym}.csv", parse_dates=False)
    return df


def hac_pvalue(y, X, lags):
    Xc = sm.add_constant(X)
    model = sm.OLS(y, Xc).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(model.pvalues[-1]), float(model.params[-1])


def run_one(df, h, seed_offset):
    cols = ["fund", "fund_accel", "mom7", "of7", f"fwd_ret_{h}"]
    sub = df.dropna(subset=cols).reset_index(drop=True)
    y = sub[f"fwd_ret_{h}"].to_numpy()
    fund = sub["fund"].to_numpy()
    accel = sub["fund_accel"].to_numpy()
    mom7 = sub["mom7"].to_numpy()
    of7 = sub["of7"].to_numpy()

    out = {"n": len(sub)}

    # H1: funding level, control mom7, one-sided (b<0)
    r = circular_shift_test(y, fund, mom7.reshape(-1, 1), n_reps=N_REPS, buffer=BUFFER,
                             seed=SEED_BASE + seed_offset, alternative="less")
    p_hac, b_hac = hac_pvalue(y, np.column_stack([mom7, fund]), lags=h)
    out["H1_funding_level"] = {**r, "hac_pvalue_twosided": p_hac, "hac_beta": b_hac}

    # H1b: funding acceleration, control mom7+fund, two-sided, exploratory
    r2 = circular_shift_test(y, accel, np.column_stack([mom7, fund]), n_reps=N_REPS,
                              buffer=BUFFER, seed=SEED_BASE + seed_offset + 1000,
                              alternative="two-sided")
    p_hac2, b_hac2 = hac_pvalue(y, np.column_stack([mom7, fund, accel]), lags=h)
    out["H1b_funding_accel"] = {**r2, "hac_pvalue_twosided": p_hac2, "hac_beta": b_hac2}

    # H2: OHLCV-only order-flow proxy, control mom7+fund, two-sided, exploratory
    r3 = circular_shift_test(y, of7, np.column_stack([mom7, fund]), n_reps=N_REPS,
                              buffer=BUFFER, seed=SEED_BASE + seed_offset + 2000,
                              alternative="two-sided")
    p_hac3, b_hac3 = hac_pvalue(y, np.column_stack([mom7, fund, of7]), lags=h)
    out["H2_orderflow_proxy"] = {**r3, "hac_pvalue_twosided": p_hac3, "hac_beta": b_hac3}

    return out


def main():
    all_results = {}
    seed_offset = 0
    for sym in ASSETS:
        df = load_panel(sym)
        all_results[sym] = {}
        for h in HORIZONS:
            print(f"running {sym} h={h} ...", flush=True)
            all_results[sym][str(h)] = run_one(df, h, seed_offset)
            seed_offset += 1

    with (RES / "test_results.json").open("w") as fp:
        json.dump(all_results, fp, indent=2)

    # --- H1 primary scoring against the pre-registered success criterion ---
    cells = []
    for sym in ASSETS:
        for h in HORIZONS:
            c = all_results[sym][str(h)]["H1_funding_level"]
            cells.append((sym, h, c["beta_hat"], c["p_value"]))
    n_neg_sig = sum(1 for _, _, b, p in cells if b < 0 and p < 0.05)
    n_neg = sum(1 for _, _, b, p in cells if b < 0)
    n_total = len(cells)
    verdict = {
        "n_cells": n_total,
        "n_negative_significant_p05": n_neg_sig,
        "n_negative_sign": n_neg,
        "criterion": ">=5/8 significant AND >=6/8 negative-signed for 'H1 supported'",
        "H1_supported": bool(n_neg_sig >= 5 and n_neg >= 6),
    }
    with (RES / "h1_verdict.json").open("w") as fp:
        json.dump(verdict, fp, indent=2)

    # --- markdown summary table ---
    lines = ["# Test results summary\n",
             "## H1 -- funding level -> forward return, one-sided (b<0 = reversal-consistent)\n",
             "| asset | h | n | beta_hat | p (circ-shift, one-sided) | p (naive HAC, two-sided) |",
             "|---|---|---|---|---|---|"]
    for sym in ASSETS:
        for h in HORIZONS:
            c = all_results[sym][str(h)]["H1_funding_level"]
            lines.append(f"| {sym} | {h} | {c['n']} | {c['beta_hat']:.4f} | {c['p_value']:.4f} | {c['hac_pvalue_twosided']:.4f} |")
    lines.append("\n## H1b -- funding acceleration (exploratory, two-sided)\n")
    lines.append("| asset | h | beta_hat | p (circ-shift) | p (naive HAC) |")
    lines.append("|---|---|---|---|---|")
    for sym in ASSETS:
        for h in HORIZONS:
            c = all_results[sym][str(h)]["H1b_funding_accel"]
            lines.append(f"| {sym} | {h} | {c['beta_hat']:.4f} | {c['p_value']:.4f} | {c['hac_pvalue_twosided']:.4f} |")
    lines.append("\n## H2 -- OHLCV order-flow proxy (exploratory, two-sided)\n")
    lines.append("| asset | h | beta_hat | p (circ-shift) | p (naive HAC) | sign vs H1 beta |")
    lines.append("|---|---|---|---|---|---|")
    for sym in ASSETS:
        for h in HORIZONS:
            c = all_results[sym][str(h)]["H2_orderflow_proxy"]
            b1 = all_results[sym][str(h)]["H1_funding_level"]["beta_hat"]
            same = "same sign as funding" if np.sign(c["beta_hat"]) == np.sign(b1) else "OPPOSITE sign from funding"
            lines.append(f"| {sym} | {h} | {c['beta_hat']:.4f} | {c['p_value']:.4f} | {c['hac_pvalue_twosided']:.4f} | {same} |")

    lines.append("\n## H1 pre-registered verdict\n")
    lines.append(f"```json\n{json.dumps(verdict, indent=2)}\n```")

    (RES / "test_results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
