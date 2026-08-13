"""
Problem 13 P/Q roughness bridge -- V-BOOT2, the replacement for V-BOOT's block-bootstrap
coverage calibration, per the dated amendment appended to `preregistration.md` S5.4/S6/S9.4
(amendment "2026-08-13a"). V-BOOT found 0.41-0.53 coverage against a [0.85, 0.95] target band at
EVERY candidate block length {1,2,3,4,6} months (`results/synthetic_validation_results.json`,
`V_BOOT` block) -- the amendment's diagnosis is structural, not a tuning failure: the physical
side's 750-day (~25-month) trailing window overlaps so heavily across the 64-month panel that
there are at most ~64/25 ~= 2-3 effectively-independent blocks, far too few for ANY
block-bootstrap design to calibrate correctly at ANY block length.

This script implements and calibrates the amendment's replacement: a Newey-West (1987)
Bartlett-kernel HAC (heteroskedasticity-and-autocorrelation-consistent) long-run-variance
estimator for the gap statistic's mean, with the lag-truncation bandwidth FIXED (not estimated)
to the panel's own known, mechanical window-overlap length -- Hansen & Hodrick's (1980) own logic
for exactly this problem shape (overlapping-horizon return regressions), ported from "overlap in
a return horizon" to "overlap in a trailing-Hurst-estimation window." This is a closed-form
variance formula, not a resampling scheme, so its asymptotic justification is a CLT/mixing
argument, not a "how many independent blocks does a 64-point panel actually contain" argument --
the exact failure mode that sank V-BOOT at every block length.

Reused verbatim, not re-derived, from `synthetic_validation.py` (same directory, same commit
family):
  * `_vboot_physical_side`, `_vboot_implied_side` -- the IDENTICAL single-H0 physical (real,
    genuinely-overlapping trailing-750-day gjr_hurst windows) and implied (64 monthly V-IV-style
    draws with a persistent 6-month-moving-average "regime" factor) synthetic generators V-BOOT
    itself used to build its 64-month gap panel. Reusing them means V-BOOT2 is calibrated on
    EXACTLY the same overlap/persistence structure V-BOOT failed on -- an apples-to-apples
    replacement of the CI-construction method only, not a different (and quietly easier) DGP.
  * `VBOOT_H0`, `VBOOT_N_MONTHS`, `VBOOT_TRAIL_DAYS`, `VBOOT_DAYS_PER_MONTH`,
    `VBOOT_COVERAGE_BAND` -- the frozen constants, unmodified, including the identical
    [0.85, 0.95] PASS band V-BOOT used (the amendment requires this specific replacement land in
    the SAME band, not a relaxed one).

What changes, precisely: V-BOOT resampled the 64-point gap panel in contiguous blocks and read
off the 5th/95th percentile of the bootstrap distribution of the block-resampled mean. V-BOOT2
instead computes a closed-form Newey-West long-run-variance estimate of the SAME sample mean and
forms a Gaussian-approximation nominal-90% CI directly from it (mean +/- 1.645*SE, matching
V-BOOT's own nominal-90% target for direct comparability). No resampling, no "how many
independent blocks" question enters the CI construction at all -- only how many autocovariance
lags to include, which is fixed by the known overlap structure, not estimated from a
too-short panel.

Honesty discipline (matching the whole document's own standing rule): this script reports
whatever coverage number it actually measures. If the primary (overlap-tied) bandwidth does not
land in [0.85, 0.95], that is reported as a FAIL, exactly like every other gate in this repo --
not silently retuned until it passes.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
from synthetic_validation import (  # noqa: E402
    _vboot_physical_side,
    _vboot_implied_side,
    VBOOT_H0,
    VBOOT_N_MONTHS,
    VBOOT_TRAIL_DAYS,
    VBOOT_DAYS_PER_MONTH,
    VBOOT_COVERAGE_BAND,
)

MASTER_SEED = 20260813  # same date-derived seed as synthetic_validation.py; offsets below (+40,
                         # +41) are disjoint from that script's own (+1, +10, +20, +30, +31) so
                         # the two scripts' RNG streams never collide if ever run in one process

# ======================================================================================
# 1. Bandwidth rule -- FIXED here, before any coverage number of any kind exists, exactly the
#    discipline the rest of this repo's pre-registrations use for every gate.
# ======================================================================================

# Hansen & Hodrick (1980): with q-period-overlapping observations sampled every period, the
# induced error series is exactly MA(q-1) -- two observations >= q periods apart share NO
# underlying data, so their errors are uncorrelated by construction; HH truncate their variance
# estimator's lag sum at exactly q-1 for this reason, not by a generic growth-rate rule.
#
# Here the "overlap horizon" is the physical-roughness estimator's own frozen 750-calendar-day
# trailing window (preregistration.md S4.3), and the "period" is the panel's monthly sampling
# (S2.4, ~30.44 days/month average). q := ceil(750 / 30.44) = 25 months of shared underlying RV
# data between the two most-overlapping adjacent as-of dates; two monthly Hhat_P(t) observations
# >= 25 months apart share zero raw data. Porting HH's own logic directly: truncate at q-1.
NW_PRIMARY_LAGS = int(np.ceil(VBOOT_TRAIL_DAYS / VBOOT_DAYS_PER_MONTH)) - 1  # = 24

assert NW_PRIMARY_LAGS == 24, (
    f"expected 24 months (fixed by ceil(750/30.44)-1), got {NW_PRIMARY_LAGS} -- "
    "VBOOT_TRAIL_DAYS or VBOOT_DAYS_PER_MONTH changed upstream; re-derive before proceeding"
)


def newey_west_longrun_var(e: np.ndarray, lags: int) -> float:
    """Newey & West (1987, Econometrica 55(3), eqs. 2.4-2.5) Bartlett-kernel long-run variance
    of a demeaned scalar series `e`: S = gamma_0 + 2*sum_{j=1}^{lags} w_j*gamma_j,
    w_j = 1 - j/(lags+1) (the linear/Bartlett taper). This taper -- absent from the raw
    Hansen-Hodrick (1980) rectangular-kernel estimator -- is precisely what Newey & West (1987)
    introduce to GUARANTEE S >= 0 for any finite sample (their own motivation, section 2). That
    guarantee matters specifically here: lags=24 is 24/64 = 37.5% of the panel length, deep in
    the regime where an untapered (HH) estimator is most exposed to a
    non-positive-semi-definite variance estimate."""
    n = len(e)
    gamma0 = float(np.mean(e * e))
    s = gamma0
    for j in range(1, lags + 1):
        if j >= n:
            break
        gj = float(np.mean(e[j:] * e[:-j]))
        w = 1.0 - j / (lags + 1)
        s += 2.0 * w * gj
    return s


def nw_ci_for_mean(x: np.ndarray, lags: int, z: float = 1.645):
    """Nominal-90% (two-sided, z=1.645 -- matching V-BOOT's own nominal-90% target for direct,
    apples-to-apples comparability) Gaussian-approximation CI for the sample mean of `x`, built
    from the Newey-West long-run variance of the demeaned series: Var(sample mean) = S/n."""
    n = len(x)
    xbar = float(np.mean(x))
    e = x - xbar
    s = newey_west_longrun_var(e, lags)
    se = float(np.sqrt(max(s, 0.0) / n))
    return xbar - z * se, xbar + z * se, se, s


# ======================================================================================
# 2. Secondary, non-primary cross-check: Andrews (1991) AR(1) plug-in automatic bandwidth
#    (restated for the scalar case in Newey & West 1994, "Automatic Lag Selection in Covariance
#    Matrix Estimation," Review of Economic Studies 61(4) -- the standard "data-driven rule
#    applied mechanically" alternative). Reported alongside the fixed overlap-tied rule; CANNOT
#    upgrade or override it, matching this whole document's own primary/secondary convention
#    (preregistration.md S6.2, S11: exactly one primary statistic, everything else reported for
#    honesty and attribution only).
# ======================================================================================


def andrews_bartlett_bandwidth(e: np.ndarray) -> int:
    """Andrews (1991) AR(1) plug-in bandwidth for a Bartlett-kernel HAC estimator, scalar case
    (Newey & West 1994's own restatement): fit e_t = rho*e_{t-1} + u_t by OLS (no intercept, `e`
    already demeaned); alpha(1) = 4*rho^2 / [(1-rho)^2 * (1+rho)^2]; S_T = 1.1447*(alpha(1)*T)^(1/3).
    Purely mechanical -- no numbers here are chosen by inspection of any result."""
    n = len(e)
    if n < 4:
        return 1
    num = float(np.sum(e[1:] * e[:-1]))
    den = float(np.sum(e[:-1] * e[:-1]))
    rho = num / den if den > 0 else 0.0
    rho = float(np.clip(rho, -0.97, 0.97))
    denom = ((1 - rho) ** 2) * ((1 + rho) ** 2)
    alpha1 = (4.0 * rho ** 2) / denom if denom > 1e-8 else 0.0
    s_t = 1.1447 * (alpha1 * n) ** (1.0 / 3.0)
    lags = int(round(s_t))
    return int(np.clip(lags, 1, n - 2))


# ======================================================================================
# 3. V-BOOT2 coverage calibration -- identical DGP, identical nominal-90% target, identical
#    [0.85, 0.95] PASS band to V-BOOT (preregistration.md S5.4), replacing the block-length grid
#    with the fixed overlap-tied NW bandwidth (PRIMARY) and the Andrews plug-in bandwidth
#    (SECONDARY, reported, non-gating).
# ======================================================================================

OUTER_REPS = 1500  # 3x V-BOOT's own 500: V-BOOT2 needs no inner-bootstrap loop (closed-form
                    # variance per replicate, not a resampling distribution), so the same
                    # wall-clock budget buys a tighter estimate of the coverage rate itself
                    # (binomial SE ~= 0.013 at a true coverage near 0.5, vs V-BOOT's own ~0.022
                    # at 500 reps) without requiring a multi-hour run
N_CALIB = 300       # matches V-BOOT's own true-mean-gap calibration rep count exactly


def run_vboot2():
    # Same discipline as V-BOOT: the single-H0 world's E[Gap_raw] is bias_Q(H0)-bias_P(H0), not
    # necessarily exactly 0 -- measure it directly from a large number of fresh panels rather
    # than assuming 0.
    calib_rng = np.random.default_rng(MASTER_SEED + 41)
    calib_means = np.empty(N_CALIB)
    for i in range(N_CALIB):
        Hp = _vboot_physical_side(calib_rng)
        Hq = _vboot_implied_side(calib_rng)
        calib_means[i] = (Hq - Hp).mean()
    true_mean_gap = float(calib_means.mean())

    rng = np.random.default_rng(MASTER_SEED + 40)
    n_cover_primary = 0
    n_cover_andrews = 0
    andrews_lags_used = []
    ci_widths_primary = []
    example_panel = None
    for rep in range(OUTER_REPS):
        Hp = _vboot_physical_side(rng)
        Hq = _vboot_implied_side(rng)
        gap = Hq - Hp
        if example_panel is None:
            example_panel = gap.tolist()

        lo, hi, se, s = nw_ci_for_mean(gap, NW_PRIMARY_LAGS)
        ci_widths_primary.append(hi - lo)
        if lo <= true_mean_gap <= hi:
            n_cover_primary += 1

        xbar = float(np.mean(gap))
        e = gap - xbar
        a_lags = andrews_bartlett_bandwidth(e)
        andrews_lags_used.append(a_lags)
        lo2, hi2, se2, s2 = nw_ci_for_mean(gap, a_lags)
        if lo2 <= true_mean_gap <= hi2:
            n_cover_andrews += 1

    cov_primary = n_cover_primary / OUTER_REPS
    cov_andrews = n_cover_andrews / OUTER_REPS
    band = VBOOT_COVERAGE_BAND
    pass_primary = band[0] <= cov_primary <= band[1]
    pass_andrews = band[0] <= cov_andrews <= band[1]

    return {
        "H0": VBOOT_H0,
        "n_months": VBOOT_N_MONTHS,
        "trail_days": VBOOT_TRAIL_DAYS,
        "true_mean_gap_this_DGP": true_mean_gap,
        "outer_reps": OUTER_REPS,
        "n_calib_reps": N_CALIB,
        "coverage_band": list(band),
        "primary_method": {
            "name": (
                "Newey-West (1987) Bartlett-kernel HAC long-run variance, "
                "Hansen-Hodrick (1980)-style overlap-tied FIXED bandwidth"
            ),
            "lags": NW_PRIMARY_LAGS,
            "bandwidth_rule": (
                "L = ceil(750 / 30.44) - 1 = 24 months, fixed BEFORE any coverage number was "
                "computed -- tied to the known, mechanical window-overlap length of the "
                "physical-roughness estimator's 750-day trailing window at monthly sampling "
                "(Hansen & Hodrick 1980's own logic for q-period-overlap return errors, ported "
                "to this overlapping-Hurst-window series: two observations >=25 months apart "
                "share zero raw underlying RV data by construction)."
            ),
            "coverage": cov_primary,
            "pass": pass_primary,
            "mean_ci_width": float(np.mean(ci_widths_primary)),
        },
        "secondary_andrews_plugin": {
            "name": (
                "Newey-West Bartlett HAC, Andrews (1991) AR(1) plug-in automatic bandwidth "
                "(Newey & West 1994's scalar restatement) -- data-driven, computed mechanically "
                "per replicate from that replicate's own gap panel, never from real data at this "
                "synthetic-calibration stage"
            ),
            "coverage": cov_andrews,
            "pass": pass_andrews,
            "mean_lags_used": float(np.mean(andrews_lags_used)),
            "min_lags_used": int(np.min(andrews_lags_used)),
            "max_lags_used": int(np.max(andrews_lags_used)),
            "note": (
                "SECONDARY / diagnostic only -- cannot upgrade or override the primary "
                "overlap-tied-bandwidth verdict, matching this document's own primary/secondary "
                "convention (preregistration.md S6.2, S11)."
            ),
        },
        "example_gap_panel": example_panel,
        "overall_pass": pass_primary,
    }


def main():
    t0 = time.time()
    print(f"V-BOOT2: Newey-West HAC coverage calibration, primary bandwidth L={NW_PRIMARY_LAGS} months")
    print(
        f"Running {OUTER_REPS} outer reps (identical DGP to V-BOOT: H0={VBOOT_H0}, "
        f"{VBOOT_N_MONTHS} months, {VBOOT_TRAIL_DAYS}-day trailing physical window)..."
    )
    result = run_vboot2()
    print(f"  true_mean_gap_this_DGP = {result['true_mean_gap_this_DGP']:.6f}")
    print(
        f"  PRIMARY (NW, L={NW_PRIMARY_LAGS}): coverage={result['primary_method']['coverage']:.4f} "
        f"pass={result['primary_method']['pass']} band={result['coverage_band']} "
        f"mean_CI_width={result['primary_method']['mean_ci_width']:.4f}"
    )
    print(
        f"  SECONDARY (Andrews plug-in): coverage={result['secondary_andrews_plugin']['coverage']:.4f} "
        f"pass={result['secondary_andrews_plugin']['pass']} "
        f"mean_lags={result['secondary_andrews_plugin']['mean_lags_used']:.1f} "
        f"(range {result['secondary_andrews_plugin']['min_lags_used']}-"
        f"{result['secondary_andrews_plugin']['max_lags_used']})"
    )

    out = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_seconds": time.time() - t0,
        "scope": (
            "V-BOOT2 -- amendment (dated 2026-08-13, appended to preregistration.md per its own "
            "amendment process) replacement for V-BOOT's block-bootstrap coverage calibration "
            "(preregistration.md S5.4), which FAILED at every candidate block length "
            "(0.41-0.53 coverage vs [0.85,0.95] target band, "
            "results/synthetic_validation_results.json). Calibrates a Newey-West Bartlett-kernel "
            "HAC long-run-variance CI for the mean gap statistic, bandwidth fixed by the known "
            "~25-month physical-window overlap (Hansen-Hodrick 1980 logic), on synthetic data "
            "with the SAME overlap structure as the real panel (750-day trailing physical "
            "window, 64-month panel, matched persistence) -- V-BOOT's own DGP "
            "(`_vboot_physical_side`, `_vboot_implied_side` in synthetic_validation.py), reused "
            "verbatim, not re-derived."
        ),
        "master_seed": MASTER_SEED,
        **result,
    }
    out_path = RESULTS_DIR / "vboot2_results.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nWrote {out_path}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
    return out


if __name__ == "__main__":
    main()
