"""
Problem 7 applied test — VALIDATION ROUND 2, forced by the V2 gate FAILURE.

Round 1 (`synthetic_validation.py`) found the circular-block bootstrap (block = 24 anchors)
covers the truth only 0.725-0.775 against a nominal 0.90 -- outside the pre-set [0.85, 0.95]
gate. (The naive i.i.d.-over-anchors bootstrap was far worse, 0.26-0.63, which is the
anti-conservativeness this repo has been bitten by before.) Per the protocol, the interval
construction is fixed and re-validated here BEFORE any real-data number is computed.

V2b  coverage of several interval constructions:
       - percentile circular-block bootstrap, block in {12, 24, 48, 72, 96}
       - BATCH-MEANS t-interval: split the anchors into nb non-overlapping batches of
         length `block`, take the batch means, use mean +/- t_{0.95, nb-1} * se.
         This charges for the fact that the variance itself is estimated from ~7 batches,
         which a percentile bootstrap does not.
V4b  power of P4's PRIMARY read-out (the ordering Delta_mu > Delta_s) under true OU,
       which round 1 did not measure -- round 1 only showed that `share_s` itself is
       unidentified at this sample size (5-95% range -0.84 to +0.21).
"""
import json
import os
import sys

import numpy as np
from scipy.stats import t as student_t

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import block_bootstrap_idx, fit_ou, run_grid
from synthetic_validation import (KAPPA, NTEST, S, T_GRID, TAU, anchors_for, band,
                                  backtest, ou_path)

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = [12, 24, 48, 72, 96]


def truth_curve(ctilde, rng, reps=4000):
    out = {}
    for T in T_GRID:
        r = np.empty(reps)
        for i in range(reps):
            p = ou_path(T + TAU, rng)
            _, mh, sh, _ = fit_ou(p[:T])
            lo, hi, _ = band(sh, mh, ctilde)
            r[i] = backtest(p[T:], lo, hi, ctilde)[0] / TAU
        out[T] = float(r.mean())
    return out


def batch_t_interval(R, block, alpha=0.10):
    """Non-overlapping batch means + Student-t. R: (n_anchors, n_T)."""
    n = R.shape[0]
    nb = n // block
    if nb < 2:
        return None
    bm = R[:nb * block].reshape(nb, block, R.shape[1]).mean(axis=1)
    m = bm.mean(axis=0)
    se = bm.std(axis=0, ddof=1) / np.sqrt(nb)
    q = student_t.ppf(1 - alpha / 2, nb - 1)
    return m - q * se, m + q * se, nb


def main():
    rng = np.random.default_rng(20260806)
    ctilde = 0.12 * S
    truth = truth_curve(ctilde, rng)
    print("truth", {k: round(v, 5) for k, v in truth.items()}, flush=True)
    tv = np.array([truth[T] for T in T_GRID])

    n_paths = 200
    cov_pct = {b: np.zeros(len(T_GRID)) for b in BLOCKS}
    cov_bt = {b: np.zeros(len(T_GRID)) for b in BLOCKS}
    nbs = {}
    for _ in range(n_paths):
        x = ou_path(NTEST, rng)
        anc = anchors_for(NTEST)
        R = run_grid(x, anc, T_GRID, TAU, ctilde, variants=("full",))["full"]
        na = R.shape[0]
        for b in BLOCKS:
            idx = block_bootstrap_idx(na, b, 600, rng)
            bs = R[idx].mean(axis=1)
            lo, hi = np.quantile(bs, 0.05, axis=0), np.quantile(bs, 0.95, axis=0)
            cov_pct[b] += (lo <= tv) & (tv <= hi)
            bi = batch_t_interval(R, b)
            if bi is not None:
                cov_bt[b] += (bi[0] <= tv) & (tv <= bi[1])
                nbs[b] = bi[2]
    res = dict(nominal=0.90, n_paths=n_paths, truth={str(k): v for k, v in truth.items()},
               n_anchors=len(anchors_for(NTEST)),
               coverage_percentile_block={str(b): (cov_pct[b] / n_paths).tolist() for b in BLOCKS},
               coverage_batch_means_t={str(b): (cov_bt[b] / n_paths).tolist() for b in BLOCKS},
               n_batches={str(b): nbs.get(b) for b in BLOCKS})
    for b in BLOCKS:
        print(f"block {b:3d}  percentile {np.round(cov_pct[b]/n_paths,3)}", flush=True)
        print(f"           batch-t(nb={nbs.get(b)}) {np.round(cov_bt[b]/n_paths,3)}", flush=True)

    # V4b: power of the ordering test Delta_mu > Delta_s
    wins, dmu, dsl = [], [], []
    for _ in range(300):
        x = ou_path(NTEST, rng)
        anc = anchors_for(NTEST)
        G = run_grid(x, anc, T_GRID, TAU, ctilde)
        ref = G["full"][:, -1].mean()
        j = T_GRID.index(100)
        a = ref - G["mu"].mean(axis=0)[j]
        b_ = ref - G["s"].mean(axis=0)[j]
        wins.append(a > b_); dmu.append(a); dsl.append(b_)
    res["V4b"] = dict(frac_delta_mu_gt_delta_s=float(np.mean(wins)), n_paths=300,
                      delta_mu_q=[float(np.quantile(dmu, q)) for q in (.05, .5, .95)],
                      delta_s_q=[float(np.quantile(dsl, q)) for q in (.05, .5, .95)])
    print("V4b", res["V4b"], flush=True)
    with open(os.path.join(HERE, "synthetic_validation2_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)


if __name__ == "__main__":
    main()
