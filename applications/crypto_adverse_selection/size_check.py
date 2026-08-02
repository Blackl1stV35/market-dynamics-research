"""
Lesson-1 discipline (per task brief / applications/crypto_regime/round2_corrections.md
Task 1): verify the circular-shift null's empirical size against synthetic data with a
TRUE null (no relationship) and realistic own-autocorrelation in BOTH series, before
trusting any real result.

DGP (true null by construction):
  F*  -- synthetic funding-like series: AR(1), phi=0.92 (calibrated to be AT LEAST as
         persistent as real funding's measured lag-7 autocorrelation of ~0.53-0.54;
         see attempt1.md Part B for the measurement), independent noise draws.
  r*  -- synthetic return-like series: GARCH(1,1)-t5, (omega,alpha,beta)=(0.05,0.10,0.88),
         the SAME calibration as applications/crypto_regime/size_check.py (reused for
         consistency with this repo's established practice), driftless.
  F* and r* are generated from independent RNG streams -- by construction there is no
  relationship between them. mom7* is derived from r* (a real predictor exactly as in
  the actual test); fwd_ret_h* is the true forward label built from r*.

For each of N_SIM independent synthetic panels, run the exact same circular-shift test
used in run_tests.py (alternative="less", i.e. testing whether funding predicts
subsequent reversal) at h in {1,7,14}. Empirical size = fraction of the N_SIM p-values
below the nominal 5% threshold; should be close to 0.05 if the null is well-calibrated.
A naive (non-robust) OLS t-test is run alongside for contrast.

Output -> results/size_check.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import stats

from nulltest import circular_shift_test, garch_t5_returns, ar1_series

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
RES.mkdir(exist_ok=True)

T = 2500            # ~ matches real panel length
N_SIM = 200
N_REPS_NULL = 400   # shift-reps per simulated panel (coarser than the real analysis' 2000)
HORIZONS = [1, 7, 14]
BUFFER = 30
SEED0 = 20260802 + 11


def build_synthetic_panel(rng):
    r = garch_t5_returns(T, rng)
    logc = np.cumsum(r)
    F = ar1_series(T, rng, phi=0.92, sigma=0.0006)
    mom7 = np.concatenate([np.full(7, np.nan), logc[7:] - logc[:-7]])
    fwd = {}
    for h in HORIZONS:
        f = np.full(T, np.nan)
        f[: T - h] = logc[h:] - logc[:T - h]
        fwd[h] = f
    return F, mom7, fwd


def naive_ols_pvalue_less(y, x_test, x_fixed):
    X = np.column_stack([np.ones_like(y), x_fixed, x_test])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    dof = n - k
    sigma2 = resid @ resid / dof
    XtX_inv = np.linalg.inv(X.T @ X)
    se = np.sqrt(sigma2 * XtX_inv[-1, -1])
    tstat = beta[-1] / se
    p_less = stats.t.cdf(tstat, dof)
    return float(p_less)


def main():
    rng_master = np.random.default_rng(SEED0)
    results = {h: {"circ_reject": [], "naive_reject": []} for h in HORIZONS}

    for sim in range(N_SIM):
        rng = np.random.default_rng(rng_master.integers(0, 2**63 - 1))
        F, mom7, fwd = build_synthetic_panel(rng)
        for h in HORIZONS:
            valid = ~(np.isnan(mom7) | np.isnan(fwd[h]) | np.isnan(F))
            y = fwd[h][valid]
            x_test = F[valid]
            x_fixed = mom7[valid].reshape(-1, 1)
            out = circular_shift_test(y, x_test, x_fixed, n_reps=N_REPS_NULL,
                                       buffer=BUFFER, seed=int(rng.integers(0, 2**31 - 1)),
                                       alternative="less")
            results[h]["circ_reject"].append(out["p_value"] < 0.05)
            p_naive = naive_ols_pvalue_less(y, x_test, x_fixed)
            results[h]["naive_reject"].append(p_naive < 0.05)
        if (sim + 1) % 25 == 0:
            msg = ", ".join(
                f"h={h} circ={np.mean(results[h]['circ_reject']):.3f} "
                f"naive={np.mean(results[h]['naive_reject']):.3f}"
                for h in HORIZONS
            )
            print(f"sim {sim+1}/{N_SIM}: {msg}", flush=True)

    se = float(np.sqrt(0.05 * 0.95 / N_SIM))
    out = {
        "T": T, "n_sim": N_SIM, "n_reps_null": N_REPS_NULL, "buffer": BUFFER,
        "garch_calibration": [0.05, 0.10, 0.88], "innovations": "t5 (scaled)",
        "funding_ar1_phi": 0.92,
        "size_mc_se": round(se, 4),
        "by_horizon": {
            str(h): {
                "empirical_size_circular_shift": round(float(np.mean(results[h]["circ_reject"])), 4),
                "empirical_size_naive_ols": round(float(np.mean(results[h]["naive_reject"])), 4),
            }
            for h in HORIZONS
        },
    }
    with (RES / "size_check.json").open("w") as fp:
        json.dump(out, fp, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
