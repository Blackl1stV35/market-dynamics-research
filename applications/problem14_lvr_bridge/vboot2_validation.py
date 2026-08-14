"""
Problem 14 LVR capture-division bridge -- V-BOOT2, the amended pre-flight coverage calibration
that supports `preregistration.md`'s dated Amendment 1 (section 2's frozen 30-day window).

WHY THIS SCRIPT EXISTS (full context in the amendment itself, not repeated at length here):
`V-BOOT` (`preflight_checks.py::run_vboot`, `results/vboot_results.json`) found empirical
coverage 0.637-0.657 against the frozen [0.85,0.95] target band at EVERY candidate block length
{1,2,3,5} calendar days, using the REAL, empirically-measured qualifying-event rate from V-EVENT's
7-day probe (`results/vevent_results.json`: 1 qualifying event / 7.029305555555555 days =
0.14226156369168758/day). At that real rate, the frozen 30-day window yields a mean synthetic
panel of only ~4.3 events -- too few for any block-bootstrap to calibrate, regardless of block
length (`vboot_results.json`'s own `mean_synthetic_panel_size: 4.0`).

This script asks a narrower, disclosed question: holding the REAL measured event rate fixed
(untouched, per the amendment's own hard scope limit -- section 3's theta_move/theta_revert and
the event-qualification logic are NOT touched anywhere in this script or the amendment it
supports), how long would the real calendar window need to be for the SAME calibration procedure
to plausibly clear the SAME [0.85,0.95] band?

METHODOLOGY REUSE (exact, not re-implemented): this script imports and calls, UNMODIFIED,
`preflight_checks._simulate_resid_panel` (the synthetic CONFIRMING-null Resid(e) DGP: mean
exactly 0, within-day random effect + idiosyncratic noise, Poisson event arrivals at the supplied
`lambda_per_day`) and `preflight_checks._circular_block_bootstrap_ci_days` (the circular
block-bootstrap CI over calendar-day blocks). Same DGP noise scales (`VBOOT_SIGMA_DAY=0.06`,
`VBOOT_SIGMA_IDIO=0.12`), same coverage band ([0.85,0.95]), same candidate block-length grid
({1,2,3,5} calendar days -- NOT re-swept, NOT widened, matching the amendment's scope limit),
same `MASTER_SEED` base (20260814) offset distinctly per candidate window so runs are
reproducible and mutually independent. The ONLY things this script varies relative to V-BOOT are
(a) `n_calendar_days` (the quantity under test) and (b) `INNER_BOOTSTRAP_REPS`, reduced from
V-BOOT's 2000 to 1000 for compute-time tractability at the much larger day-counts a multi-month
window requires (disclosed in `INNER_BOOTSTRAP_REPS_NOTE` below, not silently changed) --
`OUTER_REPS` is kept at V-BOOT's own 500 for comparable Monte-Carlo precision on the coverage
estimate itself.

Real calendar dates: every candidate window's END is fixed at 2026-08-14 (the same "most recent
complete window" anchor `preregistration.md` section 2 already used), extending only the START
backward by whole calendar months -- a pure extension, never a shift, per the amendment's own
stated constraint.

Reproduction:
    python vboot2_validation.py
"""
from __future__ import annotations

import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
import preflight_checks as pc  # noqa: E402  -- reused verbatim: _simulate_resid_panel,
                                 # _circular_block_bootstrap_ci_days, VBOOT_SIGMA_DAY,
                                 # VBOOT_SIGMA_IDIO, VBOOT_COVERAGE_BAND, VBOOT_BLOCK_LENGTHS_DAYS

MASTER_SEED = 20260814  # same convention as preflight_checks.py -- not re-rolled

# ======================================================================================
# Frozen-for-this-calibration constants -- copied from preflight_checks.py, never redefined
# with different values (the whole point is a like-for-like comparison against V-BOOT).
# ======================================================================================
VBOOT_BLOCK_LENGTHS_DAYS = pc.VBOOT_BLOCK_LENGTHS_DAYS          # {1,2,3,5} calendar days, frozen
VBOOT_COVERAGE_BAND = pc.VBOOT_COVERAGE_BAND                    # [0.85, 0.95], frozen
VBOOT_SIGMA_DAY = pc.VBOOT_SIGMA_DAY                             # 0.06, frozen
VBOOT_SIGMA_IDIO = pc.VBOOT_SIGMA_IDIO                           # 0.12, frozen

OUTER_REPS = 500              # matches V-BOOT's own value exactly (preflight_checks.VBOOT_OUTER_REPS)
INNER_BOOTSTRAP_REPS = 1000   # DISCLOSED reduction from V-BOOT's 2000 -- see module docstring and
                               # INNER_BOOTSTRAP_REPS_NOTE below. Not a methodology change: the same
                               # circular-block-bootstrap CI function is called, just with fewer
                               # resampling draws per CI, purely for wall-clock tractability at the
                               # much larger day-counts a multi-month window requires.
INNER_BOOTSTRAP_REPS_NOTE = (
    "V-BOOT (preflight_checks.py, S8.4) used INNER_BOOTSTRAP_REPS=2000 at a 30-day (n_days=30) "
    "synthetic panel. Benchmarked directly on this machine before this run: at n_days=730 (the "
    "24-month candidate below), one full outer replicate across all four block lengths at "
    "INNER_BOOTSTRAP_REPS=2000 costs ~4.4s; at 500 outer reps that is ~37 minutes for the 24-month "
    "candidate ALONE, before the 6- and 12-month candidates. Halving to 1000 inner reps cuts this "
    "to a tractable ~11 minutes total across all three candidates (measured), a reduction in "
    "Monte-Carlo precision on the WIDTH of each individual bootstrap CI, not a change to the "
    "circular-block-bootstrap algorithm itself (preflight_checks._circular_block_bootstrap_ci_days "
    "is called completely unmodified). OUTER_REPS (the number of independent synthetic panels used "
    "to estimate the coverage RATE itself, which is what is compared to the [0.85,0.95] band) is "
    "kept at V-BOOT's own 500, unchanged, so the coverage-rate estimate's own Monte-Carlo precision "
    "(binomial SE) matches V-BOOT's directly."
)

WINDOW_END_DATE = date(2026, 8, 14)  # SAME real "most recent complete window" anchor as
                                       # preregistration.md S2's original 2026-08-14T00:00:00Z end


def _months_back(end: date, n_months: int) -> date:
    """Exact calendar-month subtraction, same day-of-month (14th has no overflow risk in any
    month, so no end-of-month clamping logic is needed here)."""
    total = end.year * 12 + (end.month - 1) - n_months
    y, m = divmod(total, 12)
    return date(y, m + 1, end.day)


CANDIDATE_WINDOW_MONTHS = [6, 12, 24]  # per the task's own explicit examples; a first pass


def _jsonify(obj):
    if isinstance(obj, dict):
        return {k: _jsonify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonify(v) for v in obj]
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj


def _write(name: str, obj: dict) -> dict:
    (RESULTS_DIR / name).write_text(json.dumps(_jsonify(obj), indent=2))
    return obj


def load_real_lambda_per_day() -> tuple[float, dict]:
    """The REAL, already-measured qualifying-event rate from V-EVENT's own 7-day probe
    (results/vevent_results.json) -- read directly, not assumed, not re-derived, and identical to
    the rate V-BOOT itself already used (vboot_results.json's own
    dgp.lambda_per_day_events == 0.14226156369168758, which this function reproduces exactly from
    the same source numbers)."""
    p = RESULTS_DIR / "vevent_results.json"
    d = json.loads(p.read_text())
    n_events = d["n_qualifying_events"]
    window_days = d["window_days"]
    lam = n_events / window_days
    return lam, {
        "source_file": "results/vevent_results.json",
        "n_qualifying_events": n_events,
        "window_days": window_days,
        "lambda_per_day": lam,
    }


def run_one_candidate(n_months: int, lambda_per_day: float, seed_offset: int) -> dict:
    start_date = _months_back(WINDOW_END_DATE, n_months)
    n_days = (WINDOW_END_DATE - start_date).days

    rng = np.random.default_rng(MASTER_SEED + seed_offset)
    true_mean_target = 0.0  # identical construction to V-BOOT: day_effect and idio both mean-0

    coverage = {L: 0 for L in VBOOT_BLOCK_LENGTHS_DAYS}
    n_valid = {L: 0 for L in VBOOT_BLOCK_LENGTHS_DAYS}
    panel_sizes = []
    t0 = time.time()
    for rep in range(OUTER_REPS):
        panel = pc._simulate_resid_panel(lambda_per_day, n_days, rng)
        n_events_this_panel = sum(len(a) for a in panel)
        panel_sizes.append(n_events_this_panel)
        for L in VBOOT_BLOCK_LENGTHS_DAYS:
            lo, hi, n_used = pc._circular_block_bootstrap_ci_days(panel, L, INNER_BOOTSTRAP_REPS, rng)
            if lo is None:
                continue
            n_valid[L] += 1
            if lo <= true_mean_target <= hi:
                coverage[L] += 1
    elapsed = time.time() - t0

    per_length = []
    any_pass = False
    for L in VBOOT_BLOCK_LENGTHS_DAYS:
        denom = n_valid[L] if n_valid[L] else 1
        cov = coverage[L] / denom
        ok = VBOOT_COVERAGE_BAND[0] <= cov <= VBOOT_COVERAGE_BAND[1]
        any_pass = any_pass or ok
        per_length.append({
            "block_length_days": L, "coverage": cov, "n_valid_outer_reps": n_valid[L],
            "pass": ok,
        })

    lam_x_days = lambda_per_day * n_days
    return {
        "n_months": n_months,
        "window_start_utc": f"{start_date.isoformat()}T00:00:00Z",
        "window_end_utc": f"{WINDOW_END_DATE.isoformat()}T00:00:00Z",
        "n_calendar_days": n_days,
        "extrapolated_real_event_count": lam_x_days,
        "event_cap_would_bind": lam_x_days > 100,
        "event_cap_downsample_every_kth": (int(np.ceil(lam_x_days / 100)) if lam_x_days > 100 else 1),
        "per_block_length": per_length,
        "any_block_length_passes": any_pass,
        "chosen_block_length_days": min((r["block_length_days"] for r in per_length if r["pass"]), default=None),
        "mean_synthetic_panel_size": float(np.mean(panel_sizes)),
        "min_synthetic_panel_size": int(np.min(panel_sizes)),
        "max_synthetic_panel_size": int(np.max(panel_sizes)),
        "elapsed_seconds": elapsed,
    }


def main():
    t0 = time.time()
    lam, lam_source = load_real_lambda_per_day()
    print(f"Real lambda_per_day (V-EVENT, results/vevent_results.json) = {lam!r}")

    candidates = []
    for i, n_months in enumerate(CANDIDATE_WINDOW_MONTHS):
        print(f"\n== Candidate: {n_months} months ==")
        r = run_one_candidate(n_months, lam, seed_offset=100 + i)
        candidates.append(r)
        print(f"  window: {r['window_start_utc']} .. {r['window_end_utc']} ({r['n_calendar_days']} days)")
        print(f"  extrapolated real event count ~= {r['extrapolated_real_event_count']:.2f} "
              f"(cap binds: {r['event_cap_would_bind']})")
        for row in r["per_block_length"]:
            print(f"    block_length={row['block_length_days']}d coverage={row['coverage']:.4f} pass={row['pass']}")
        print(f"  any_block_length_passes = {r['any_block_length_passes']}  "
              f"(elapsed {r['elapsed_seconds']:.1f}s)")

    passing = [c for c in candidates if c["any_block_length_passes"]]
    chosen = min(passing, key=lambda c: c["n_months"]) if passing else None

    out = {
        "check": "V-BOOT2",
        "amends_prereg_section": "2 (window length), calibrated per the same S8.4 discipline",
        "supersedes": "V-BOOT (results/vboot_results.json), which FAILED at the frozen 30-day window",
        "real_lambda_per_day_source": lam_source,
        "candidate_window_months_tested": CANDIDATE_WINDOW_MONTHS,
        "coverage_band": list(VBOOT_COVERAGE_BAND),
        "block_length_grid_days": list(VBOOT_BLOCK_LENGTHS_DAYS),
        "outer_reps": OUTER_REPS,
        "inner_bootstrap_reps": INNER_BOOTSTRAP_REPS,
        "inner_bootstrap_reps_note": INNER_BOOTSTRAP_REPS_NOTE,
        "dgp_sigma_day": VBOOT_SIGMA_DAY,
        "dgp_sigma_idio": VBOOT_SIGMA_IDIO,
        "master_seed": MASTER_SEED,
        "candidates": candidates,
        "any_candidate_passes": bool(passing),
        "chosen_window_months": (chosen["n_months"] if chosen else None),
        "chosen_window_start_utc": (chosen["window_start_utc"] if chosen else None),
        "chosen_window_end_utc": (chosen["window_end_utc"] if chosen else None),
        "verdict": "PASS" if passing else "FAIL",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_elapsed_seconds": time.time() - t0,
    }
    _write("vboot2_results.json", out)
    print("\n" + "=" * 88)
    print(f"any_candidate_passes = {out['any_candidate_passes']}")
    if chosen:
        print(f"Shortest passing window: {chosen['n_months']} months "
              f"({chosen['window_start_utc']} .. {chosen['window_end_utc']})")
    else:
        print("NO candidate window cleared the [0.85,0.95] band at any tested block length.")
    print(f"Wrote {RESULTS_DIR / 'vboot2_results.json'}")
    print(f"\nTotal elapsed: {out['total_elapsed_seconds']:.1f}s")
    return out


if __name__ == "__main__":
    main()
