"""
Problem 14 LVR capture-division bridge -- assembles the AUTHORITATIVE combined pre-flight summary
for the AMENDED (6-month, 2026-02-14..2026-08-14) primary window, per preregistration.md
Amendment 1 (S:A5) and the task that re-validates V-EVENT/V-RELAY/V-DECODE at that scale.

Reads the three individual, already-written, already-real result files this task produced:
  * results/vevent2_results.json   (vevent2_validation.py -- real 181-day mechanical-rule scan)
  * results/vrelay_results.json    (preflight_checks.run_vrelay(), re-run fresh this session --
                                     no window dependency, S8.2's own case-study slot is fixed)
  * results/vdecode2_results.json  (vdecode2_validation.py -- fresh block vs. amended window bounds)

Combines them with V-BOOT2 (results/vboot2_results.json, already computed by Amendment 1, cited
not re-run) into one authoritative statement of where the FOUR-CHECK pre-flight gate (V-EVENT,
V-RELAY, V-DECODE, V-BOOT/V-BOOT2) stands at the amended window scale.

This file, results/preflight_results_v2.json, SUPERSEDES results/preflight_results.json for the
amended window's own purposes; results/preflight_results.json is NOT deleted or edited -- it
remains the accurate historical record of the original 30-day window's own V-BOOT FAIL, exactly as
preregistration.md's own Amendment 1 treats results/vboot_results.json.

Reproduction:
    py build_preflight_results_v2.py
"""
from __future__ import annotations

import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"


def _load(name: str) -> dict:
    return json.loads((RESULTS_DIR / name).read_text())


def main():
    vevent2 = _load("vevent2_results.json")
    vrelay = _load("vrelay_results.json")
    vdecode2 = _load("vdecode2_results.json")
    vboot2 = _load("vboot2_results.json")

    blocking = {
        "V-EVENT": vevent2["verdict"],
        "V-RELAY": vrelay["verdict"],
        "V-BOOT2": vboot2["verdict"],
    }
    blocking_pass = all(v == "PASS" for v in blocking.values())
    vdecode_pass = vdecode2["verdict"] == "PASS"
    all_four_pass = blocking_pass and vdecode_pass

    summary = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "scope": (
            "AUTHORITATIVE re-validation, at preregistration.md Amendment 1's amended S2 window "
            "(2026-02-14T00:00:00Z .. 2026-08-14T00:00:00Z, 181 real calendar days), of the four "
            "mandatory S8 pre-flight checks: V-EVENT (S8.1, re-run at the real amended scale via "
            "vevent2_validation.py -- NOT merely the original 7-day fixture recovery, which is "
            "also re-confirmed as a sub-check), V-RELAY (S8.2, re-run fresh -- no window "
            "dependency), V-DECODE (S8.3, re-run against the amended window bounds), and V-BOOT2 "
            "(S8.4, superseding V-BOOT per Amendment 1 -- cited from results/vboot2_results.json, "
            "not re-run here). Computes NO V0_hat, N_proxy-for-the-real-panel, "
            "Paid_proposer-for-the-real-panel, or Resid(e) value for the real comparison panel -- "
            "that remains S9's separate, out-of-scope-here job (gap_test.py, still not written)."
        ),
        "supersedes_for_the_amended_window": "results/preflight_results.json (still the accurate historical record of the ORIGINAL 30-day window's V-BOOT FAIL that motivated Amendment 1; not edited or deleted)",
        "individual_verdicts": {
            "V-EVENT": vevent2["verdict"],
            "V-RELAY": vrelay["verdict"],
            "V-DECODE": vdecode2["verdict"],
            "V-BOOT2": vboot2["verdict"],
        },
        "S10_4_blocking_checks_all_pass": blocking_pass,
        "V_DECODE_reconfirmation_pass": vdecode_pass,
        "all_four_checks_pass": all_four_pass,
        "real_qualifying_event_count_at_amended_scale": vevent2["n_qualifying_events"],
        "real_qualifying_event_count_source": "results/vevent2_results.json (live eth_getLogs scan, real 181-day window, frozen S3 rule unmodified)",
        "real_vs_vboot2_assumed_rate": {
            "vboot2_assumed_extrapolated_count": vevent2["vboot2_assumed_extrapolated_count_for_this_window"],
            "real_measured_count": vevent2["n_qualifying_events"],
            "vboot2_assumed_rate_per_day": vevent2["vboot2_assumed_rate_per_day"],
            "real_implied_rate_per_day": vevent2["implied_rate_per_day"],
        },
        "primary_test_status_per_S10_4": (
            "Pre-flight CLEARED at the amended window scale per S10.4's own literal three-check "
            "enumeration (V-EVENT, V-RELAY, V-BOOT/V-BOOT2 all PASS) -- S9/S10's primary comparison "
            "MAY proceed as a separate, later step (gap_test.py, not run by this script)."
            if blocking_pass else
            "NOT_RUN per S10.4 even at the amended window scale: at least one of V-EVENT, V-RELAY, "
            "V-BOOT2 FAILED -- see individual_verdicts above."
        ),
        "results": {
            "V-EVENT": vevent2,
            "V-RELAY": vrelay,
            "V-DECODE": vdecode2,
            "V-BOOT2": vboot2,
        },
    }
    (RESULTS_DIR / "preflight_results_v2.json").write_text(json.dumps(summary, indent=2))
    print(f"individual_verdicts: {summary['individual_verdicts']}")
    print(f"real_qualifying_event_count_at_amended_scale: {summary['real_qualifying_event_count_at_amended_scale']}")
    print(f"all_four_checks_pass: {all_four_pass}")
    print(f"\nWrote {RESULTS_DIR / 'preflight_results_v2.json'}")
    return summary


if __name__ == "__main__":
    main()
