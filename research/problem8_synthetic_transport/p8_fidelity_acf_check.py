"""Design §7.4(b) re-measured apples-to-apples.

`cmd_dev` reports two numbers side by side under the fidelity gate:

    acf_absret_sim   ACF of the |per-minute increment| WITHIN each simulated
                     60-step path, demeaned inside that 60-sample window,
                     averaged over paths.
    acf_absret_real  ACF of |diff(log close)| over the ENTIRE dev-region minute
                     series (1,051,200 bars, no windowing, no per-window
                     demeaning).

Those are not the same estimator applied to two series; they are two different
estimators, and the difference between them is much larger than any plausible
generator defect.  A 60-sample demeaned ACF carries an E[r_k] ~ -1/60 bias at
every lag, and per-window demeaning removes exactly the slow volatility-level
variation that produces most of the full-series 0.44.

This script recomputes the real series the *simulator's own way* so the
comparison is meaningful, and prints the iid floor of the same estimator so the
"goes negative by lag 3" observation can be read against what zero clustering
actually looks like under this estimator.

Read-only; touches nothing but the primary instrument's kline archive.
Run:  python p8_fidelity_acf_check.py
"""
from __future__ import annotations

import numpy as np

import p8_data as D

# the sim ACF as reported in results/gate_dev.json (RunPod dev run, 2026-08-09)
SIM = np.array([0.1341735853324065, 0.015339538404926386, -0.005683602764647286,
                -0.009172907554239402, -0.01529879467278801, -0.018802755139036908,
                -0.021960529317132785, -0.02009887427044027, -0.019075024552535687,
                -0.022540686777484047])


def acf_full(x, lags=10):
    x = np.asarray(x, float) - np.asarray(x, float).mean()
    v = float((x * x).mean())
    return np.array([float((x[l:] * x[:-l]).mean() / max(v, 1e-300))
                     for l in range(1, lags + 1)])


def acf_windowed(w, lags=10):
    """`w` is (n_windows, 60).  Demean inside each window, ACF, average -- this is
    exactly what cmd_dev's `acf(absim[k], 10)` loop does to the simulated paths."""
    m = w - w.mean(1, keepdims=True)
    v = np.maximum((m * m).mean(1), 1e-300)
    return np.array([float(((m[:, l:] * m[:, :-l]).mean(1) / v).mean())
                     for l in range(1, lags + 1)])


def main():
    bars = D.load_bars(hi=D.DEV_BLOCKS * D.H)
    a = np.abs(np.diff(np.log(bars["close"].astype(np.float64))))
    del bars

    full = acf_full(a, 10)
    nb = a.size // D.H
    blk = a[:nb * D.H].reshape(nb, D.H)[::7]
    within = acf_windowed(blk, 10)

    rng = np.random.default_rng(0)
    floor = acf_windowed(np.abs(rng.standard_normal((20000, D.H))), 10)

    np.set_printoptions(precision=4, suppress=True)
    print(f"bars={a.size + 1}  windows={blk.shape[0]}")
    print("real, FULL-SERIES estimator (what gate_dev reports):", full)
    print("real, WINDOWED estimator   (what the sim is measured with):", within)
    print("iid |N(0,1)| under the windowed estimator (zero true clustering):", floor)
    print("sim   excess over the iid floor:", SIM - floor)
    print("real  excess over the iid floor:", within - floor)
    print(f"lag-1 excess ratio sim/real = {(SIM[0] - floor[0]) / (within[0] - floor[0]):.3f}")


if __name__ == "__main__":
    main()
