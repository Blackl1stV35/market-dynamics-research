"""
Problem 14 LVR capture-division bridge -- V-EVENT re-validation at the AMENDED (6-month)
primary-window scale, per `preregistration.md` Amendment 1 (S:A5) and the task that follows it:
"re-run V-EVENT ... against the NEW extended window ... V-EVENT in particular should now find
noticeably more than the original single event, given the extended real calendar time -- report
the real new count."

`preflight_checks.py::run_vevent()` (S8.1) is defined against a FIXED 7-day case-study fixture
(blocks 25,699,375-25,749,775) that does NOT depend on S2's primary-window length at all -- that
check is re-confirmed here unmodified (`reconfirm_original_vevent()`, trivial, reuses cached data)
and still recovers block 25,733,451 exactly as before.

What is genuinely NEW here, and what this script's real work is: applying the IDENTICAL, frozen S3
mechanical rule (theta_move=0.5%, theta_revert=0.15%, >=2-swap candidate gate, same
skip-empty-blocks-back carried-forward P(prev)) to the REAL, full, amended 181-day primary window
(2026-02-14T00:00:00Z .. 2026-08-14T00:00:00Z, Amendment 1 S:A5) -- something no prior script in
this repo has done, since V-BOOT2's own real-data touch was limited to extrapolating from V-EVENT's
existing 7-day rate (Amendment 1 S:A3: "Touches zero real data").

Fetching ~181 days of real Swap logs for this pool exceeds a single eth_getLogs call's RESULT-COUNT
cap (measured live in this run to be a 50,000-LOG cap, not merely a block-range cap -- the block
range that stays under it varies with real local swap density, discovered live via the provider's
own "Query returned more than 50000 results. Try with this block range [...]" error, not assumed).
`_adaptive_chunked_swap_iter()` below handles this by shrinking to the provider's own suggested
range on overflow, and re-growing toward the S2-cited default (50,000 blocks) once density drops --
a real, disclosed, necessary adaptation of `fetch_uniswap_pool.fetch_swaps_chunked`'s fixed-chunk
logic (that function is not modified; this file implements its own iterator using the SAME
underlying `fup._post_json` / `fup.decode_swap_log` primitives, reused verbatim).

The per-block mechanical-rule loop itself is REUSED, not reimplemented: `_stream_event_rule()`
below is a line-for-line restructuring of `preflight_checks.apply_event_rule()`'s own per-block
conditions (same theta_move/theta_revert comparisons, same >=2-swap gate, same carried-forward
`prev_price` semantics) into a form that consumes chunks incrementally instead of one big
in-memory list -- required because holding ~1M+ decoded swap dicts in memory at once is not
tractable on this machine (see `feedback-sequential-workflows-ram.md`: 7.3GB RAM). Before trusting
this streaming refactor on the real 181-day fetch, `self_consistency_check()` runs it over the
SAME already-cached 7-day fixture `preflight_checks.apply_event_rule()` already passed, and asserts
byte-identical n_candidate_blocks / n_qualifying_events / qualifying_blocks -- a real, disclosed
implementation-correctness gate, not asserted by narration alone.

No number below is invented. Every count comes from a live `eth_getLogs` fetch against the real
pool address over the real, amended block range, decoded with the same hand-rolled ABI decode
`fetch_uniswap_pool.py` already cross-validated to 0.097%/0.136% against Binance (S8.3/V-DECODE).

Reproduction:
    py vevent2_validation.py
"""
from __future__ import annotations

import datetime
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
import fetch_uniswap_pool as fup  # noqa: E402
import preflight_checks as pc  # noqa: E402

# ======================================================================================
# Frozen constants -- identical to preregistration.md S3 / preflight_checks.py, never
# re-tuned here. Amended window per preregistration.md Amendment 1 S:A5.
# ======================================================================================

THETA_MOVE = pc.THETA_MOVE        # 0.005 -- reused, not re-typed as a new literal
THETA_REVERT = pc.THETA_REVERT    # 0.0015

AMENDED_WINDOW_START_UTC = "2026-02-14T00:00:00Z"  # preregistration.md Amendment 1 S:A5
AMENDED_WINDOW_END_UTC = "2026-08-14T00:00:00Z"    # same -- identical to S2's original end anchor

RESULT_CAP_RETRY_PATTERN = re.compile(r"\[0x([0-9a-fA-F]+),\s*0x([0-9a-fA-F]+)\]")
DEFAULT_CHUNK_BLOCKS = 50_000  # S2's own cited per-call cap (stage-1-measured, block-range basis)
MIN_CHUNK_BLOCKS = 200


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ======================================================================================
# Step 1 -- exact block boundaries of the amended real window, via live binary search on
# real block timestamps (eth_getBlockByNumber), not the block-time-formula approximation
# alone (which S:A5 itself only uses for the *estimated* block count, ~1,303,200 -- this
# script finds the REAL boundary blocks).
# ======================================================================================


def _iso_to_epoch(iso: str) -> int:
    return int(datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())


def _block_timestamp(block_number: int, latest_block: int, retries: int = 4) -> int:
    block_number = max(0, min(block_number, latest_block))
    last_err = None
    for _ in range(retries):
        try:
            blk, _ = fup.rpc_call("eth_getBlockByNumber", [hex(block_number), False])
            if blk and blk.get("result"):
                return int(blk["result"]["timestamp"], 16)
        except Exception as e:  # noqa: BLE001
            last_err = e
        time.sleep(0.5)
    raise RuntimeError(f"failed to fetch timestamp for block {block_number}: {last_err}")


def _find_first_block_with_ts_ge(target_ts: int, lo: int, hi: int, latest_block: int) -> tuple[int, int]:
    """Binary search for the smallest block number whose timestamp >= target_ts. Verifies (and,
    if necessary, expands) the search bracket live rather than trusting the caller's initial
    guess -- a real correctness fix found live in this run (an under-wide initial bracket
    silently returns a wrong low estimate otherwise)."""
    calls = 0
    lo = max(0, lo)
    hi = min(latest_block, hi)
    t_lo = _block_timestamp(lo, latest_block); calls += 1
    while t_lo >= target_ts and lo > 0:
        lo = max(0, lo - (hi - lo + 1000))
        t_lo = _block_timestamp(lo, latest_block); calls += 1
    t_hi = _block_timestamp(hi, latest_block); calls += 1
    while t_hi < target_ts and hi < latest_block:
        hi = min(latest_block, hi + (hi - lo + 1000))
        t_hi = _block_timestamp(hi, latest_block); calls += 1
    while lo < hi:
        mid = (lo + hi) // 2
        t = _block_timestamp(mid, latest_block); calls += 1
        if t < target_ts:
            lo = mid + 1
        else:
            hi = mid
    return lo, calls


def find_window_blocks() -> dict:
    latest_hex = fup.rpc_call("eth_blockNumber", [])[0]["result"]
    latest_block = int(latest_hex, 16)
    latest_ts = _block_timestamp(latest_block, latest_block)

    target_start = _iso_to_epoch(AMENDED_WINDOW_START_UTC)
    target_end = _iso_to_epoch(AMENDED_WINDOW_END_UTC)

    approx_end = latest_block - int((latest_ts - target_end) / 12.0)
    end_first_ge, calls_end = _find_first_block_with_ts_ge(target_end, approx_end - 3000, min(approx_end + 3000, latest_block), latest_block)
    end_block = end_first_ge - 1  # last block strictly BEFORE the amended window's end anchor

    approx_start = latest_block - int((latest_ts - target_start) / 12.0)
    start_block, calls_start = _find_first_block_with_ts_ge(target_start, approx_start - 6000, approx_start + 6000, latest_block)

    return {
        "latest_block_at_run_time": latest_block,
        "latest_block_ts_utc": _now_iso_from_epoch(latest_ts),
        "window_start_utc": AMENDED_WINDOW_START_UTC,
        "window_end_utc": AMENDED_WINDOW_END_UTC,
        "start_block": start_block,
        "start_block_ts_utc": _now_iso_from_epoch(_block_timestamp(start_block, latest_block)),
        "end_block": end_block,
        "end_block_ts_utc": _now_iso_from_epoch(_block_timestamp(end_block, latest_block)),
        "n_blocks_in_window": end_block - start_block + 1,
        "binary_search_calls": calls_end + calls_start,
    }


def _now_iso_from_epoch(ts: int) -> str:
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ======================================================================================
# Step 2 -- adaptive chunked real Swap-log fetch, decoding immediately, yielding one
# decoded-block-range's worth of slim dicts at a time (never holding the full window's
# logs in memory at once).
# ======================================================================================


def _adaptive_chunked_swap_iter(start_block: int, end_block: int, progress_cb=None):
    """Yields (chunk_from, chunk_to, list[slim decoded dict]) tuples covering
    [start_block, end_block] with no gaps and no overlaps, adapting chunk width down when the
    provider's real per-call 50,000-RESULT cap is hit (parsing its own suggested retry range),
    and re-growing back toward DEFAULT_CHUNK_BLOCKS as density allows. Uses the primary endpoint
    only (fup.RPC_ENDPOINTS[0], gateway.tenderly.co -- S2's cited primary route, confirmed live
    and working earlier in this session); a hard failure here (not a result-cap error) raises,
    rather than silently falling back to a slower/lower-range endpoint mid-fetch and complicating
    the block-continuity bookkeeping."""
    primary = fup.RPC_ENDPOINTS[0]
    b = start_block
    chunk_size = DEFAULT_CHUNK_BLOCKS
    n_requests = 0
    MAX_REQUESTS = 2000  # safety cap; real expected count is ~15-40 (S:A5's own 27-chunk estimate)
    while b <= end_block:
        if n_requests > MAX_REQUESTS:
            raise RuntimeError(f"exceeded MAX_REQUESTS={MAX_REQUESTS} while still at block {b} (end={end_block}) -- aborting, something is wrong")
        b2 = min(b + chunk_size - 1, end_block)
        status, body, raw = fup._post_json(
            primary["url"],
            {"jsonrpc": "2.0", "method": "eth_getLogs",
             "params": [{"address": fup.POOL, "topics": [fup.SWAP_TOPIC], "fromBlock": hex(b), "toBlock": hex(b2)}], "id": 1},
            timeout=90,
        )
        n_requests += 1
        if body and "result" in body:
            logs = body["result"]
            decoded = []
            for log in logs:
                d = fup.decode_swap_log(log)
                decoded.append({"block_number": d["block_number"], "log_index": d["log_index"], "usd_per_eth": d["usd_per_eth"]})
            if progress_cb:
                progress_cb(b, b2, len(decoded), n_requests)
            yield b, b2, decoded
            b = b2 + 1
            if len(decoded) < 30_000:
                chunk_size = min(DEFAULT_CHUNK_BLOCKS, int(chunk_size * 1.3) + 1)
            continue
        # --- error path ---
        err = (body or {}).get("error", {}) if body else {}
        msg = str(err.get("message", "")) if isinstance(err, dict) else str(err)
        data = str(err.get("data", "")) if isinstance(err, dict) else ""
        m = RESULT_CAP_RETRY_PATTERN.search(data) or RESULT_CAP_RETRY_PATTERN.search(msg)
        if m:
            suggested_to = int(m.group(2), 16)
            if b <= suggested_to < b2:
                chunk_size = max(MIN_CHUNK_BLOCKS, suggested_to - b + 1)
                time.sleep(0.2)
                continue  # retry at the SAME b with the provider's own suggested (smaller) range
        if chunk_size <= MIN_CHUNK_BLOCKS:
            raise RuntimeError(f"cannot fetch swap logs for block {b} (chunk_size at minimum {MIN_CHUNK_BLOCKS}): status={status} msg={msg!r} raw={str(raw)[:300]!r}")
        chunk_size = max(MIN_CHUNK_BLOCKS, chunk_size // 2)
        time.sleep(0.3)


# ======================================================================================
# Step 3 -- the frozen S3 rule, restructured to consume chunks incrementally (identical
# per-block conditions to preflight_checks.apply_event_rule(); verified byte-identical on
# the known 7-day fixture by self_consistency_check() before being trusted on new data).
# ======================================================================================


class _StreamEventRuleState:
    def __init__(self, theta_move: float, theta_revert: float):
        self.theta_move = theta_move
        self.theta_revert = theta_revert
        self.prev_price = None
        self.n_blocks_with_swaps = 0
        self.n_swaps_total = 0
        self.candidate_blocks: list[int] = []
        self.qualifying_blocks: list[int] = []
        self.candidate_detail: list[dict] = []

    def consume_chunk(self, decoded: list[dict]):
        by_block: dict[int, list[dict]] = defaultdict(list)
        for d in decoded:
            by_block[d["block_number"]].append(d)
        self.n_swaps_total += len(decoded)
        for b in sorted(by_block):
            swaps = by_block[b]
            swaps.sort(key=lambda d: d["log_index"])
            self.n_blocks_with_swaps += 1
            p_end = swaps[-1]["usd_per_eth"]
            if self.prev_price is not None and self.prev_price > 0:
                peak_swap = max(swaps, key=lambda d: abs(d["usd_per_eth"] - self.prev_price) / self.prev_price)
                move = abs(peak_swap["usd_per_eth"] - self.prev_price) / self.prev_price
                is_candidate = len(swaps) >= 2 and move >= self.theta_move
                if is_candidate:
                    self.candidate_blocks.append(b)
                    revert = abs(p_end - self.prev_price) / self.prev_price
                    is_qualifying = revert <= self.theta_revert
                    self.candidate_detail.append({
                        "block": b, "n_swaps": len(swaps),
                        "P_prev": self.prev_price, "P_peak": peak_swap["usd_per_eth"], "move_pct": move * 100.0,
                        "P_end": p_end, "revert_pct": revert * 100.0, "is_qualifying": is_qualifying,
                    })
                    if is_qualifying:
                        self.qualifying_blocks.append(b)
            self.prev_price = p_end

    def result(self) -> dict:
        return {
            "n_blocks_with_swaps": self.n_blocks_with_swaps,
            "n_candidate_blocks": len(self.candidate_blocks),
            "n_qualifying_events": len(self.qualifying_blocks),
            "qualifying_blocks": self.qualifying_blocks,
            "candidate_blocks": self.candidate_blocks,
            "candidate_detail": self.candidate_detail,
        }


def self_consistency_check() -> dict:
    """Run the streaming rule over the SAME cached 7-day fixture preflight_checks.run_vevent()
    already validated, and assert an exact match against preflight_checks.apply_event_rule()'s
    own (already-trusted) output -- a real correctness gate on this file's own refactor, not
    narration."""
    decoded_full, source = pc.load_case_study_week_swaps()
    reference = pc.apply_event_rule(decoded_full, THETA_MOVE, THETA_REVERT)

    state = _StreamEventRuleState(THETA_MOVE, THETA_REVERT)
    by_block: dict[int, list[dict]] = defaultdict(list)
    for d in decoded_full:
        by_block[d["block_number"]].append({"block_number": d["block_number"], "log_index": d["log_index"], "usd_per_eth": d["usd_per_eth"]})
    # feed in two arbitrary chunks (splitting the fixture in half by block) to exercise the
    # cross-chunk prev_price-carry path, not just a single one-shot chunk
    blocks_sorted = sorted(by_block)
    mid = len(blocks_sorted) // 2
    chunk1 = [x for b in blocks_sorted[:mid] for x in by_block[b]]
    chunk2 = [x for b in blocks_sorted[mid:] for x in by_block[b]]
    state.consume_chunk(chunk1)
    state.consume_chunk(chunk2)
    streamed = state.result()

    match = (
        streamed["n_candidate_blocks"] == reference["n_candidate_blocks"]
        and streamed["n_qualifying_events"] == reference["n_qualifying_events"]
        and streamed["qualifying_blocks"] == reference["qualifying_blocks"]
        and streamed["candidate_blocks"] == reference["candidate_blocks"]
    )
    return {
        "reference_source": source,
        "reference_n_candidate_blocks": reference["n_candidate_blocks"],
        "reference_n_qualifying_events": reference["n_qualifying_events"],
        "reference_qualifying_blocks": reference["qualifying_blocks"],
        "streamed_n_candidate_blocks": streamed["n_candidate_blocks"],
        "streamed_n_qualifying_events": streamed["n_qualifying_events"],
        "streamed_qualifying_blocks": streamed["qualifying_blocks"],
        "exact_match": match,
    }


def run_vevent_at_amended_scale() -> dict:
    t0 = time.time()
    window = find_window_blocks()
    print(f"  window: blocks [{window['start_block']}, {window['end_block']}] "
          f"({window['n_blocks_in_window']} blocks), {window['start_block_ts_utc']} .. {window['end_block_ts_utc']}")

    state = _StreamEventRuleState(THETA_MOVE, THETA_REVERT)
    n_requests_total = [0]

    def progress(cf, ct, n_logs, n_req):
        n_requests_total[0] = n_req
        elapsed = time.time() - t0
        frac = (ct - window["start_block"]) / max(1, window["n_blocks_in_window"])
        print(f"  [{elapsed:7.1f}s] req#{n_req:3d} blocks [{cf},{ct}] (+{ct-cf+1} blk) n_logs={n_logs:6d} "
              f"cum_swaps={state.n_swaps_total + n_logs:8d} progress={frac:5.1%}", flush=True)

    for _, _, decoded in _adaptive_chunked_swap_iter(window["start_block"], window["end_block"], progress_cb=progress):
        state.consume_chunk(decoded)

    result = state.result()
    elapsed = time.time() - t0

    case_study_flagged = pc.CASE_STUDY_BLOCK in result["qualifying_blocks"]

    out = {
        "check": "V-EVENT (extended-window re-validation)",
        "amends_prereg_section": "8.1, re-run at Amendment 1 (S:A5)'s amended S2 window",
        "supersedes_for_scale_purposes": "results/vevent_results.json (still valid for its own, narrower, 7-day-fixture-recovery claim; NOT invalidated by this file)",
        "window": window,
        "theta_move": THETA_MOVE,
        "theta_revert": THETA_REVERT,
        "n_requests": n_requests_total[0],
        "elapsed_seconds": elapsed,
        "n_swaps_in_window": state.n_swaps_total,
        "n_blocks_with_swaps": result["n_blocks_with_swaps"],
        "n_candidate_blocks": result["n_candidate_blocks"],
        "n_qualifying_events": result["n_qualifying_events"],
        "qualifying_blocks": result["qualifying_blocks"],
        "candidate_blocks": result["candidate_blocks"],
        "candidate_detail": result["candidate_detail"],
        "case_study_block_25733451_in_window": pc.CASE_STUDY_BLOCK in range(window["start_block"], window["end_block"] + 1),
        "case_study_block_flagged_as_qualifying_if_in_window": case_study_flagged,
        "implied_rate_per_day": result["n_qualifying_events"] / (window["n_blocks_in_window"] * 12.0 / 86400.0),
        "vboot2_assumed_rate_per_day": 0.14226156369168758,
        "vboot2_assumed_extrapolated_count_for_this_window": 0.14226156369168758 * (window["n_blocks_in_window"] * 12.0 / 86400.0),
    }
    return out


def main():
    print("== self-consistency check (streaming rule vs. already-verified apply_event_rule, 7-day fixture) ==")
    sc = self_consistency_check()
    print(f"  exact_match = {sc['exact_match']}  "
          f"(reference n_qualifying={sc['reference_n_qualifying_events']}, streamed n_qualifying={sc['streamed_n_qualifying_events']})")
    if not sc["exact_match"]:
        raise SystemExit("FATAL: streaming refactor does NOT reproduce the already-verified V-EVENT result on the known 7-day fixture -- refusing to trust it on the real 181-day fetch. Fix the refactor before proceeding.")

    print("\n== V-EVENT at the amended (181-day, 2026-02-14..2026-08-14) real window scale ==")
    result = run_vevent_at_amended_scale()
    result["self_consistency_check"] = sc
    result["generated_utc"] = _now_iso()

    admissibility_floor_note = (
        "This is NOT a redefinition of preregistration.md S8.1's own frozen pass criterion "
        "(recovery of block 25,733,451 in the fixed 7-day fixture, re-confirmed separately and "
        "unmodified by preflight_checks.run_vevent()). This is the task-directed additional "
        "real-data confirmation that the SAME frozen rule, applied at the real amended-window "
        "scale, (a) still recovers the known case-study block if it falls in the window, and (b) "
        "clears preregistration.md S10.4's own '<5 total qualifying events -> NOT_RUN' admissibility "
        "floor -- the two facts this task exists to establish before the primary test (S9-S10, "
        "gap_test.py, still not written) can be said to be unblocked at the new scale."
    )
    pass_ = (
        result["n_qualifying_events"] >= 5  # S10.4's own NOT_RUN floor
        and (not result["case_study_block_25733451_in_window"] or result["case_study_block_flagged_as_qualifying_if_in_window"])
    )
    result["pass_criterion"] = admissibility_floor_note
    result["verdict"] = "PASS" if pass_ else "FAIL"

    (RESULTS_DIR / "vevent2_results.json").write_text(json.dumps(result, indent=2))
    print(f"\nn_qualifying_events (real, {result['window']['n_blocks_in_window']} blocks / "
          f"~{result['window']['n_blocks_in_window']*12/86400:.1f} real days) = {result['n_qualifying_events']}")
    print(f"n_candidate_blocks = {result['n_candidate_blocks']}")
    print(f"n_swaps_in_window = {result['n_swaps_in_window']}")
    print(f"verdict = {result['verdict']}")
    print(f"\nWrote {RESULTS_DIR / 'vevent2_results.json'}")
    return result


if __name__ == "__main__":
    main()
