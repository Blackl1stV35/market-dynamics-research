"""
Problem 14 LVR capture-division bridge -- S3's frozen mechanical dislocation/reversion rule,
run as the PRODUCTION events-panel builder (`preregistration.md` S16's own reproduction table,
`detect_events.py ... [TO BE WRITTEN]`), over the REAL, amended primary window
(`preregistration.md` Amendment 1 S:A5: 2026-02-14T00:00:00Z .. 2026-08-14T00:00:00Z, 181 real
calendar days) -- the window that superseded S2's original 30-day window after V-BOOT's
panel-size FAIL (`results/vboot_results.json`) and V-BOOT2's PASS at the amended scale
(`results/vboot2_results.json`).

**S3's rule itself is UNCHANGED here -- only the window changed**, per this task's own explicit
instruction and per Amendment 1 S:A2's own hard scope limit ("S3's mechanical event-detection
rule is not touched in any way ... this amendment changes how much real calendar time the frozen
rule is given to find events in, never what counts as an event"): theta_move=0.5%,
theta_revert=0.15%, the >=2-swap candidate gate, and the skip-empty-blocks-back carried-forward
P(prev) are all reused verbatim from `preflight_checks.apply_event_rule` / `preflight_checks.py`
S8.1's own already-verified constants -- nothing here re-derives or re-tunes them.

**Reused, not re-derived (this project's own standing discipline, invoked explicitly by
`preregistration.md` throughout):** `preregistration.md` Amendment 2 S:B2 already performed the
real, live, adaptive-chunked `eth_getLogs` fetch of this EXACT amended window (1,298,248 real
blocks, 992,442 real decoded Swap logs, 33 live requests, 272.7s elapsed,
`vevent2_validation.py` / `results/vevent2_results.json`) and applied THIS SAME frozen rule to
it (self-consistency-checked byte-identical against `preflight_checks.apply_event_rule` on the
known 7-day fixture before being trusted on the new data) -- finding 440 real candidate blocks
and 168 real qualifying events. Re-running that ~5-minute, 33-request live fetch here would only
reproduce the identical answer, since Ethereum swap-event logs for already-finalized blocks are
immutable historical data (unlike relay bid data, S:B3's own disclosed caveat, which genuinely
can mutate). This script therefore REUSES `results/vevent2_results.json`'s already-real,
already-verified `candidate_detail` as its detection input when that file's own recorded window
matches the amended window exactly (mirroring `preflight_checks.load_case_study_week_swaps`'s
own identical reuse-cached-real-fetch-with-live-fallback pattern) -- and falls back to a fresh
live re-run of `vevent2_validation.run_vevent_at_amended_scale()` (itself unmodified) if that
cache is absent or its window does not match, so this script is independently reproducible from
zero, not merely a reader of one committed file.

**A real, disclosed engineering finding this script's own construction surfaces, not previously
acted on**: `preregistration.md` S3's own frozen 100-event cap ("if the mechanical rule finds
more than 100 qualifying events... keep every ceil(n/100)-th event by ascending block number")
was assessed in Amendment 1 S:A6 using only the EXTRAPOLATED 7-day-derived rate (~25.75 events
over 181 days -- "well under the 100 cap; the cap does not bind"). Amendment 2 S:B2's own real
count for the amended window is 168, not ~25.75 -- ABOVE the 100 cap. No prior script in this
repo has applied the cap to this real number. This script is the first to do so: since S16's
event cap is stated as part of S3 itself (frozen constants table, "Event cap" row) and this
script's whole purpose is to build the real events panel S9 (V0_hat, N_proxy, etc.) will consume,
applying it here -- not silently leaving it unapplied because an earlier, extrapolation-based
assessment happened to say it wouldn't bind -- is required by the pre-registration's own text,
not a new judgment call. `ceil(168/100) = 2`; every 2nd qualifying event by ascending block
number is kept (a deterministic, non-cherry-picked downsampling rule, fixed by S3, not tuned
here), yielding 84 events in the panel this script writes.

No number below is invented. Every field in the written panel traces to Amendment 2's own real,
live-fetched, self-consistency-checked `candidate_detail` (or, on cache-miss, a fresh live
re-run of the identical, unmodified rule).

Writes: `results/events_panel.json` (events array + full attrition detail; V0_hat/N_proxy/
Paid_proposer are NOT computed here -- V0_hat is `build_v0_hat.py`'s separate job, run next;
N_proxy/Paid_proposer per S5/S6 remain out of scope for both scripts this task covers).

Reproduction:
    py detect_events.py
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
import preflight_checks as pc  # noqa: E402 -- THETA_MOVE/THETA_REVERT reused, not re-typed

# ======================================================================================
# Frozen constants -- identical to preregistration.md S2 (Amendment 1 S:A5)/S3, never
# re-tuned here.
# ======================================================================================

THETA_MOVE = pc.THETA_MOVE        # 0.005 -- S3, reused verbatim
THETA_REVERT = pc.THETA_REVERT    # 0.0015 -- S3, reused verbatim

AMENDED_WINDOW_START_UTC = "2026-02-14T00:00:00Z"  # preregistration.md Amendment 1 S:A5
AMENDED_WINDOW_END_UTC = "2026-08-14T00:00:00Z"    # same -- identical to S2's original end anchor
AMENDED_WINDOW_DAYS = 181

EVENT_CAP = 100  # preregistration.md S3, "Event cap" row of the frozen-constants table

VEVENT2_RESULTS_PATH = RESULTS_DIR / "vevent2_results.json"


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ======================================================================================
# Step 1 -- obtain the real, frozen-rule-applied candidate_detail for the amended window:
# reuse Amendment 2's already-real cache if it matches, else fall back to a fresh live run
# of the identical, unmodified rule (vevent2_validation.py, not re-implemented here).
# ======================================================================================


def _load_detection_input() -> tuple[dict, str]:
    if VEVENT2_RESULTS_PATH.exists():
        cached = json.loads(VEVENT2_RESULTS_PATH.read_text())
        w = cached.get("window", {})
        if (
            w.get("window_start_utc") == AMENDED_WINDOW_START_UTC
            and w.get("window_end_utc") == AMENDED_WINDOW_END_UTC
            and cached.get("theta_move") == THETA_MOVE
            and cached.get("theta_revert") == THETA_REVERT
        ):
            source = (
                f"REUSED preregistration.md Amendment 2 S:B2's already-real, already-"
                f"live-fetched, self-consistency-checked detection result "
                f"({VEVENT2_RESULTS_PATH.name}, generated {cached.get('generated_utc')}, "
                f"blocks [{w.get('start_block')}, {w.get('end_block')}], "
                f"{cached.get('n_swaps_in_window')} real decoded swaps, "
                f"{cached.get('n_requests')} live eth_getLogs requests) -- NOT a fresh "
                f"re-fetch; identical historical block data would only reproduce this "
                f"exact answer (see module docstring)."
            )
            return cached, source
    # Fallback: no matching cache -- perform a fresh, live, unmodified re-run.
    import vevent2_validation as vv  # noqa: E402 -- imported lazily; network-heavy module
    print("  [no matching cached vevent2_results.json found -- running a fresh live fetch "
          "via vevent2_validation.py, identical rule, unmodified]")
    sc = vv.self_consistency_check()
    if not sc["exact_match"]:
        raise SystemExit(
            "FATAL: vevent2_validation's streaming rule does not reproduce "
            "preflight_checks.apply_event_rule's already-verified output on the known "
            "7-day fixture -- refusing to trust a fresh fetch built on it."
        )
    fresh = vv.run_vevent_at_amended_scale()
    fresh["self_consistency_check"] = sc
    fresh["generated_utc"] = _now_iso()
    VEVENT2_RESULTS_PATH.write_text(json.dumps(fresh, indent=2))
    return fresh, "FRESH live re-run via vevent2_validation.run_vevent_at_amended_scale() (unmodified)."


# ======================================================================================
# Step 2 -- build the qualifying-events panel from candidate_detail, apply S3's frozen
# 100-event cap (real engineering finding: it DOES bind at the real 168-event count --
# see module docstring).
# ======================================================================================


def build_events_panel() -> dict:
    detection, source = _load_detection_input()
    candidate_detail = detection["candidate_detail"]
    n_candidate_blocks = detection["n_candidate_blocks"]

    qualifying_raw = [row for row in candidate_detail if row["is_qualifying"]]
    qualifying_raw.sort(key=lambda r: r["block"])  # ascending block number, per S3's cap rule
    n_qualifying_raw = len(qualifying_raw)

    cap_binds = n_qualifying_raw > EVENT_CAP
    if cap_binds:
        k = math.ceil(n_qualifying_raw / EVENT_CAP)
        kept = qualifying_raw[::k]  # "keep every k-th event by ascending block number",
                                     # 0-indexed convention: positions 0, k, 2k, ... (keeps
                                     # the FIRST of every k-block group -- a deterministic,
                                     # disclosed indexing choice, S3 does not specify which
                                     # phase, only that it is non-cherry-picked)
    else:
        k = 1
        kept = qualifying_raw

    events = []
    for row in kept:
        peak_direction = "up" if row["P_peak"] >= row["P_prev"] else "down"
        events.append({
            "block": row["block"],
            "n_swaps": row["n_swaps"],
            "P_prev": row["P_prev"],
            "P_peak": row["P_peak"],
            "P_end": row["P_end"],
            "move_pct": row["move_pct"],
            "revert_pct": row["revert_pct"],
            "peak_direction_vs_prev": peak_direction,
            # V0_hat, N_proxy, Paid_proposer, gas_frac: NOT computed by this script.
            # V0_hat is added in-place by build_v0_hat.py next; N_proxy/Paid_proposer/
            # gas_frac (S5/S6) remain out of scope for this task.
        })

    window_days_actual = detection["window"]["n_blocks_in_window"] * 12.0 / 86400.0 if "window" in detection else AMENDED_WINDOW_DAYS
    implied_rate_per_day = n_qualifying_raw / window_days_actual

    attrition = {
        "n_blocks_with_swaps": detection.get("n_blocks_with_swaps"),
        "n_candidate_dislocation_blocks": n_candidate_blocks,
        "n_candidate_blocks_failing_reversion_filter": n_candidate_blocks - n_qualifying_raw,
        "n_qualifying_events_before_cap": n_qualifying_raw,
        "event_cap": EVENT_CAP,
        "event_cap_binds": cap_binds,
        "event_cap_binding_note": (
            f"REAL count ({n_qualifying_raw}) EXCEEDS the frozen {EVENT_CAP}-event cap -- "
            f"a real engineering finding not previously acted on (Amendment 1 S:A6 assessed "
            f"only the extrapolated ~25.75 estimate, which did not bind; this script is the "
            f"first to apply S3's cap to the real, live-measured 168-event count). "
            f"k=ceil({n_qualifying_raw}/{EVENT_CAP})={k}; kept every {k}-th qualifying event "
            f"by ascending block number (0-indexed positions 0,{k},2*{k},...)."
            if cap_binds else
            f"REAL count ({n_qualifying_raw}) does not exceed the {EVENT_CAP}-event cap; "
            f"no downsampling applied."
        ),
        "n_events_in_final_panel": len(events),
        "downstream_filters_not_yet_applied": (
            "relay-match attrition (S5) and gas_frac>=0.10 clean-panel filter (S6) are NOT "
            "applied by this script -- out of scope for detect_events.py/build_v0_hat.py "
            "(this task); the full S10.5 attrition table (relay match, gas_frac) is a later "
            "step's (build_n_proxy.py/build_paid_proposer.py/gap_test.py, still not written) "
            "responsibility."
        ),
    }

    out = {
        "script": "detect_events.py",
        "prereg_section": "3 (rule, UNCHANGED), amended window per Amendment 1 S:A5",
        "generated_utc": _now_iso(),
        "detection_input_source": source,
        "window_start_utc": AMENDED_WINDOW_START_UTC,
        "window_end_utc": AMENDED_WINDOW_END_UTC,
        "window_days": AMENDED_WINDOW_DAYS,
        "theta_move": THETA_MOVE,
        "theta_revert": THETA_REVERT,
        "implied_rate_per_day_before_cap": implied_rate_per_day,
        "attrition": attrition,
        "events": events,
        "v0_hat_computed": False,
        "note": (
            "V0_hat (preregistration.md S4) is NOT computed by this script -- see "
            "build_v0_hat.py, which reads this exact file, adds V0_hat (and the real "
            "P_ext/L inputs it required), and writes the augmented panel back to this same "
            "path."
        ),
    }
    return out


def main():
    t0 = time.time()
    print("== detect_events.py: S3's frozen rule, amended (181-day) real window ==")
    out = build_events_panel()
    (RESULTS_DIR / "events_panel.json").write_text(json.dumps(out, indent=2))
    print(f"  detection_input_source: {out['detection_input_source']}")
    print(f"  n_candidate_dislocation_blocks = {out['attrition']['n_candidate_dislocation_blocks']}")
    print(f"  n_qualifying_events_before_cap = {out['attrition']['n_qualifying_events_before_cap']}")
    print(f"  event_cap_binds = {out['attrition']['event_cap_binds']}")
    print(f"  n_events_in_final_panel = {out['attrition']['n_events_in_final_panel']}")
    print(f"\nWrote {RESULTS_DIR / 'events_panel.json'}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
    return out


if __name__ == "__main__":
    main()
