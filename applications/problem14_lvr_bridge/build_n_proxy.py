"""
Problem 14 LVR bridge -- S5's frozen 6-relay builder-union N_proxy construction, run over the
real, mechanically-detected event list at the amended (181-day) S2 window scale.

--------------------------------------------------------------------------------------------
Event list source (disclosed up front, per this project's own peeking discipline, S0)
--------------------------------------------------------------------------------------------
This repo has no standalone `detect_events.py` (preregistration.md S16 lists it
`[TO BE WRITTEN]`). Amendment 2's own B2 step already implemented S3's frozen mechanical rule
as a streaming refactor directly inside `vevent2_validation.py` -- self-consistency-checked to
reproduce `preflight_checks.apply_event_rule`'s own already-verified output EXACTLY on the known
7-day fixture (`exact_match: true`) before being trusted on the real 181-day window -- and ran it
LIVE against the real, full amended window, recording its real output in
`results/vevent2_results.json`: 440 candidate blocks, **168 real qualifying events**,
`implied_rate_per_day = 0.9317`. This script reuses that already-real, already-committed event
list directly (`qualifying_blocks`), rather than re-running or reproducing S3's scan a second
time -- exactly the "reused, not re-derived" discipline this project applies throughout
(`preflight_checks.py`'s own module docstring; S0's peeking-discipline boundary). No new
price/event detection happens anywhere in this file.

--------------------------------------------------------------------------------------------
A real methodological finding this script must apply, not merely note (disclosed prominently)
--------------------------------------------------------------------------------------------
S3's frozen event cap: "if the mechanical rule finds more than 100 qualifying events ... keep
every ceil(n/100)-th event by ascending block number ... bounding the number of six-relay
bid-trace queries the panel requires." Amendment 1 S:A6 pre-emptively checked this cap's
arithmetic using the EXTRAPOLATED rate then available (0.1423/day x 181 days ~= 25.75) and
concluded "the cap does not bind" -- correct given the information available at that time, but
Amendment 2's B2 step later found the REAL count is 168, not ~25.75 (a 6.5x gap, discussed and
disclosed in Amendment 2 B2 itself). **168 > 100, so S3's frozen cap rule DOES bind on the real
panel** -- this is not a new decision made here; it is the correct, mechanical execution of an
already-frozen rule (ceil(n/100), applied to the real n) that simply was not re-checked against
the real (rather than extrapolated) count in either amendment. This script applies it:
`k = ceil(168/100) = 2`, keep every 2nd qualifying event by ascending block number (indices
0, 2, 4, ... in the sorted list) -> 84 events kept, 84 dropped. Applying the cap BEFORE any relay
query (not after) matches S3's own stated purpose ("bounding the number of six-relay bid-trace
queries the panel requires").

**Disclosed consequence, not smoothed over**: the case-study block (25,733,451) is the LAST
element of the real, sorted 168-block list (index 167, 0-based) -- an ODD index, hence dropped by
the step-2 keep-every-2nd-from-index-0 rule. The one event a human already looked at by eye (S0,
S8.1's own recovery fixture) is therefore NOT part of the capped comparison panel this script and
`build_paid_proposer.py` build below. This does not invalidate V-EVENT's own pass (S8.1's pass
criterion is recovery by the DETECTION rule on the 7-day fixture, a separate question from
membership in the capped 181-day comparison panel) -- it is a real, disclosed fact about this
specific deterministic downsampling applied to this specific real, final event count.

--------------------------------------------------------------------------------------------
What this script computes, per kept event (block b)
--------------------------------------------------------------------------------------------
  1. `eth_getBlockByNumber(b)` (`fup.rpc_call`, reused verbatim) -> the block's real timestamp,
     real block hash, and real total block `gasUsed` (all needed downstream; `block_hash` and
     `block_gas_used` are reused, not re-fetched, by `build_paid_proposer.py`).
  2. `slot(e) := floor((timestamp - 1606824023) / 12)` -- S2's frozen beacon-chain slot-mapping
     formula, applied to event e's block, exactly as S5 specifies ("slot(e)").
  3. `N_proxy(e) := ` count of distinct builder pubkeys in the union, across all six relays
     (S5's frozen list: Flashbots, Ultra Sound, bloXroute max-profit, Agnostic, Aestus, Titan),
     of `builder_blocks_received` responses for slot(e). This is `preflight_checks.run_vrelay()`'s
     own already-verified single-slot N_proxy logic, generalized here to the full real 84-event
     capped panel -- re-composed directly from the same two HTTP primitives
     (`fmd.RELAYS` / `fmd._get`) that file itself documents reusing, since `run_vrelay()` bundles
     S6's Paid_proposer construction (with its own case-study-specific +/-10% tolerance check)
     in the same function and is not reused wholesale here.
  4. Per S5's own text: "`builder_blocks_received` counts toward N_proxy(e) regardless of which
     relay ultimately won" -- no block-hash matching is needed or performed for N_proxy (that is
     S6's job, for Paid_proposer only, in `build_paid_proposer.py`). An event whose slot returns
     ZERO bid records from every one of the six relays is real (a block not built via MEV-Boost
     at all, per S5's own disclosed possibility) -- flagged `no_relay_data: true` here and
     recorded, not silently dropped (S5, S10.5's attrition-table requirement); `N_proxy(e)` is
     still recorded as 0 for these, not omitted.

Every N_proxy(e) below is a LIVE HTTP fetch against each relay's real, current API response (not
a cached/replayed number, not an estimate) -- matching `run_vrelay()`'s own "FRESHLY re-fetched"
requirement (S8.2), generalized here from the one case-study slot to the full real 84-event panel.

Writes: `results/n_proxy_results.json` (per-event N_proxy + full per-relay diagnostics + the
event-cap application + attrition counts). Consumed by `build_paid_proposer.py`, which reuses
this file's own `block_hash` / `block_gas_used` / `slot` / `block_timestamp` per event rather than
re-fetching `eth_getBlockByNumber` a second time.

Reproduction:
    py build_n_proxy.py [--workers N]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
import fetch_mev_data as fmd  # noqa: E402
import fetch_uniswap_pool as fup  # noqa: E402

# ==================================================================================================
# Frozen constants, copied from preregistration.md's own tables/text -- never tuned here.
# ==================================================================================================
GENESIS_TS = 1606824023   # preregistration.md S2's own beacon-chain slot-mapping formula
SLOT_SECONDS = 12
EVENT_CAP_THRESHOLD = 100     # S3's frozen cap trigger
RELAY_NAMES = list(fmd.RELAYS.keys())  # S5's frozen 6-relay list, order taken from fetch_mev_data.py

DEFAULT_WORKERS = 10
RETRY_ATTEMPTS = 2
RETRY_SLEEP_S = 1.5


def _jsonify(obj):
    if isinstance(obj, dict):
        return {k: _jsonify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonify(v) for v in obj]
    return obj


def _write(name: str, obj: dict) -> dict:
    (RESULTS_DIR / name).write_text(json.dumps(_jsonify(obj), indent=2))
    return obj


def _retry(fn, *args, **kwargs):
    last_exc = None
    for attempt in range(RETRY_ATTEMPTS):
        try:
            return fn(*args, **kwargs)
        except Exception as e:  # noqa: BLE001 -- real network flakiness, retried then disclosed
            last_exc = e
            if attempt < RETRY_ATTEMPTS - 1:
                time.sleep(RETRY_SLEEP_S)
    raise last_exc


# ==================================================================================================
# S3's frozen event list + frozen cap, applied here (see module docstring's disclosure above)
# ==================================================================================================

def load_capped_event_list() -> dict:
    vevent2 = json.loads((RESULTS_DIR / "vevent2_results.json").read_text())
    qb_all = sorted(vevent2["qualifying_blocks"])
    n = len(qb_all)
    k = math.ceil(n / EVENT_CAP_THRESHOLD) if n > EVENT_CAP_THRESHOLD else 1
    kept = qb_all[::k]
    dropped = [b for b in qb_all if b not in set(kept)]
    detail_by_block = {c["block"]: c for c in vevent2["candidate_detail"] if c["is_qualifying"]}
    case_study_block = 25733451
    return {
        "source_file": "results/vevent2_results.json",
        "source_field": "qualifying_blocks",
        "n_qualifying_events_real": n,
        "implied_rate_per_day_real": vevent2.get("implied_rate_per_day"),
        "cap_threshold": EVENT_CAP_THRESHOLD,
        "cap_triggered": n > EVENT_CAP_THRESHOLD,
        "cap_step_k": k,
        "cap_rule": (
            "preregistration.md S3: 'if the mechanical rule finds more than 100 qualifying "
            "events ... keep every ceil(n/100)-th event by ascending block number.' Applied "
            "here to the REAL n=168 (Amendment 2 B2), which Amendment 1 S:A6 did not "
            "re-check against (it only checked the extrapolated ~25.75 and a synthetic "
            "24-month stress case) -- see this module's own docstring for the full disclosure."
        ),
        "n_events_kept_after_cap": len(kept),
        "n_events_dropped_by_cap": len(dropped),
        "case_study_block_25733451_in_kept_panel": case_study_block in kept,
        "case_study_block_index_in_sorted_list_0based": qb_all.index(case_study_block) if case_study_block in qb_all else None,
        "kept_blocks": kept,
        "dropped_blocks_by_cap": dropped,
        "detail_by_block": {str(b): detail_by_block.get(b) for b in kept},
    }


# ==================================================================================================
# Per-event N_proxy construction (S5)
# ==================================================================================================

def _fetch_block_info(block: int) -> dict:
    body, rpc_used = _retry(fup.rpc_call, "eth_getBlockByNumber", [hex(block), False])
    r = body["result"]
    if r is None:
        raise RuntimeError(f"eth_getBlockByNumber returned null result for block {block}")
    ts = int(r["timestamp"], 16)
    return {
        "block": block,
        "block_hash": r["hash"],
        "block_timestamp_epoch": ts,
        "block_timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts)),
        "block_gas_used": int(r["gasUsed"], 16),
        "block_gas_limit": int(r["gasLimit"], 16),
        "rpc_endpoint_used": rpc_used,
        "slot": (ts - GENESIS_TS) // SLOT_SECONDS,
    }


def _fetch_n_proxy_for_slot(slot: int) -> dict:
    builder_union: set[str] = set()
    per_relay = {}
    for name in RELAY_NAMES:
        base = fmd.RELAYS[name]
        try:
            status, body, raw = _retry(
                fmd._get, f"{base}/relay/v1/data/bidtraces/builder_blocks_received?slot={slot}"
            )
        except Exception as e:  # noqa: BLE001
            per_relay[name] = {"http_status": None, "n_bid_records": 0, "n_distinct_builders": 0, "error": str(e)}
            continue
        if isinstance(body, list):
            builders = sorted({b["builder_pubkey"] for b in body})
            builder_union |= set(builders)
            per_relay[name] = {"http_status": status, "n_bid_records": len(body), "n_distinct_builders": len(builders)}
        else:
            per_relay[name] = {"http_status": status, "n_bid_records": 0, "n_distinct_builders": 0, "raw": raw}
    return {"n_proxy": len(builder_union), "per_relay_builder_counts": per_relay}


def process_event(block: int, detail: dict | None) -> dict:
    try:
        binfo = _fetch_block_info(block)
    except Exception as e:  # noqa: BLE001
        return {"block": block, "error": f"block-info fetch failed: {e}", "n_proxy": None, "no_relay_data": None, "event_detection_detail": detail}
    nproxy = _fetch_n_proxy_for_slot(binfo["slot"])
    out = {**binfo, **nproxy}
    out["no_relay_data"] = out["n_proxy"] == 0
    out["event_detection_detail"] = detail
    return out


def build(workers: int = DEFAULT_WORKERS) -> dict:
    t0 = time.time()
    cap_info = load_capped_event_list()
    kept = cap_info["kept_blocks"]
    detail_by_block = cap_info["detail_by_block"]

    events = [None] * len(kept)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {
            ex.submit(process_event, b, detail_by_block.get(str(b))): i
            for i, b in enumerate(kept)
        }
        n_done = 0
        for fut in as_completed(futs):
            i = futs[fut]
            events[i] = fut.result()
            n_done += 1
            if n_done % 10 == 0 or n_done == len(kept):
                print(f"  [{n_done}/{len(kept)}] events processed ({time.time()-t0:.1f}s elapsed)")

    ok_events = [e for e in events if e.get("n_proxy") is not None]
    failed_events = [e for e in events if e.get("n_proxy") is None]
    with_relay_data = [e for e in ok_events if not e["no_relay_data"]]
    no_relay_data = [e for e in ok_events if e["no_relay_data"]]
    n_proxy_values = [e["n_proxy"] for e in with_relay_data]

    n_proxy_distribution = None
    if n_proxy_values:
        sv = sorted(n_proxy_values)
        m = len(sv)
        median = sv[m // 2] if m % 2 else (sv[m // 2 - 1] + sv[m // 2]) / 2
        n_proxy_distribution = {
            "n": m,
            "min": sv[0],
            "max": sv[-1],
            "mean": sum(sv) / m,
            "median": median,
            "values_sorted": sv,
        }

    out = {
        "check": "N_PROXY_BUILD",
        "prereg_section": "5",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_seconds": time.time() - t0,
        "workers": workers,
        "relay_names": RELAY_NAMES,
        "genesis_ts": GENESIS_TS,
        "slot_seconds": SLOT_SECONDS,
        "event_cap": {k: v for k, v in cap_info.items() if k not in ("detail_by_block",)},
        "attrition": {
            "n_kept_after_cap": len(kept),
            "n_block_info_fetch_failed": len(failed_events),
            "n_with_at_least_one_relay_match": len(with_relay_data),
            "n_no_relay_data_at_all": len(no_relay_data),
        },
        "n_proxy_distribution_over_events_with_relay_data": n_proxy_distribution,
        "events": events,
    }
    _write("n_proxy_results.json", out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = ap.parse_args()
    print("== build_n_proxy (S5) ==")
    out = build(workers=args.workers)
    print(f"kept after cap: {out['event_cap']['n_events_kept_after_cap']} / {out['event_cap']['n_qualifying_events_real']}")
    print(f"with >=1 relay match: {out['attrition']['n_with_at_least_one_relay_match']}")
    print(f"no relay data at all: {out['attrition']['n_no_relay_data_at_all']}")
    if out["n_proxy_distribution_over_events_with_relay_data"]:
        d = out["n_proxy_distribution_over_events_with_relay_data"]
        print(f"N_proxy distribution: n={d['n']} min={d['min']} median={d['median']} mean={d['mean']:.2f} max={d['max']}")
    print(f"Wrote {RESULTS_DIR / 'n_proxy_results.json'}")
    print(f"Elapsed: {out['elapsed_seconds']:.1f}s")


if __name__ == "__main__":
    main()
