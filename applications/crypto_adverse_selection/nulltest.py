"""
Shared inference utility: circular block-shift permutation null for a single
regression coefficient, robust to persistence/serial-dependence in both the
tested predictor and the response (see attempt1.md Part B, "Null / significance
method").

Rationale: funding is highly autocorrelated and forward returns at horizon h are
overlapping (MA(h-1)-type serial correlation). Naive OLS t-stats (and even
Newey-West HAC SEs, whose asymptotics assume the regressor itself is not
near-unit-root-persistent) can be anti-conservative in this setting -- the
predictive-regression / spurious-regression literature's standard concern.
The fix used here: hold the response y and all control regressors at their true,
jointly-observed alignment; circularly shift ONLY the tested predictor by a
random offset (with a minimum buffer to avoid trivial near-identity shifts or
overlap with the forward-return window); refit; repeat. This preserves the
tested predictor's own full autocorrelation/persistence structure and the
response's own volatility-clustering/serial-dependence structure exactly (same
realized series, just misaligned in time) while destroying only the
cross-series temporal alignment under test -- exactly what "no true predictive
relationship between predictor and forward response" means as a null.

`size_check.py` validates this procedure's nominal-5% empirical size on
synthetic data with a true null before any real result is trusted (repo
discipline: see applications/crypto_regime/round2_corrections.md Task 1).
"""
from __future__ import annotations

import numpy as np


def _ols_last_coef(X: np.ndarray, y: np.ndarray) -> float:
    # Normal-equations solve (fast, X has only a handful of columns here);
    # falls back to lstsq (SVD, robust to near-singularity) if needed.
    XtX = X.T @ X
    Xty = X.T @ y
    try:
        beta = np.linalg.solve(XtX, Xty)
    except np.linalg.LinAlgError:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return float(beta[-1])


def circular_shift_test(y: np.ndarray, x_test: np.ndarray, X_fixed: np.ndarray | None = None,
                         n_reps: int = 2000, buffer: int = 30, seed: int = 0,
                         alternative: str = "two-sided") -> dict:
    """Test the coefficient on x_test in OLS y ~ 1 + X_fixed + x_test.

    alternative: "less" (beta < 0), "greater" (beta > 0), or "two-sided".
    Returns beta_hat, p_value, and null-distribution summary stats.
    """
    y = np.asarray(y, dtype=float)
    x_test = np.asarray(x_test, dtype=float)
    n = len(y)
    if X_fixed is None or np.asarray(X_fixed).size == 0:
        Xf = np.empty((n, 0))
    else:
        Xf = np.asarray(X_fixed, dtype=float)
        if Xf.ndim == 1:
            Xf = Xf.reshape(-1, 1)
    ones = np.ones((n, 1))

    X_true = np.column_stack([ones, Xf, x_test])
    beta_hat = _ols_last_coef(X_true, y)

    if n < 2 * buffer + 10:
        raise ValueError(f"sample too small ({n}) for buffer={buffer}")

    rng = np.random.default_rng(seed)
    null_betas = np.empty(n_reps)
    lo, hi = buffer, n - buffer
    for i in range(n_reps):
        s = int(rng.integers(lo, hi))
        x_shift = np.roll(x_test, s)
        X_i = np.column_stack([ones, Xf, x_shift])
        null_betas[i] = _ols_last_coef(X_i, y)

    if alternative == "less":
        p = (1 + np.sum(null_betas <= beta_hat)) / (n_reps + 1)
    elif alternative == "greater":
        p = (1 + np.sum(null_betas >= beta_hat)) / (n_reps + 1)
    else:
        p = (1 + np.sum(np.abs(null_betas) >= abs(beta_hat))) / (n_reps + 1)

    return {
        "beta_hat": beta_hat,
        "p_value": float(p),
        "alternative": alternative,
        "null_mean": float(null_betas.mean()),
        "null_std": float(null_betas.std()),
        "n": n,
        "n_reps": n_reps,
        "buffer": buffer,
    }


def garch_t5_returns(T: int, rng: np.random.Generator,
                      omega: float = 0.05, alpha: float = 0.10, beta: float = 0.88) -> np.ndarray:
    """Same GARCH(1,1)-t5 calibration as applications/crypto_regime/size_check.py,
    reused here for consistency with this repo's established synthetic-null-check
    methodology. Returns a length-T array of daily log returns (driftless)."""
    h = omega / (1 - alpha - beta)
    r = np.empty(T)
    for t in range(T):
        z = rng.standard_t(5) / np.sqrt(5 / 3)
        r[t] = np.sqrt(h) * z
        h = omega + alpha * r[t] ** 2 + beta * h
    return r


def ar1_series(T: int, rng: np.random.Generator, phi: float, sigma: float, mean: float = 0.0) -> np.ndarray:
    """Persistent AR(1) synthetic funding-like series, independent of any return series."""
    x = np.empty(T)
    x[0] = mean
    innov_sd = sigma * np.sqrt(1 - phi ** 2) if abs(phi) < 1 else sigma
    for t in range(1, T):
        x[t] = mean + phi * (x[t - 1] - mean) + rng.normal(0, innov_sd)
    return x
