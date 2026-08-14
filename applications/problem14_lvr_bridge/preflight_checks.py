"""
Problem 14 LVR capture-division bridge -- S8 mandatory blocking pre-flight validation.

Implements EXACTLY the four validations `preregistration.md` S8 requires, and no more:
  * V-EVENT (S8.1) -- does S3's frozen mechanical dislocation/reversion rule, run unmodified,
    recover the one real event stage 1 already found by hand (block 25,733,451, the 7-day window
    of `data_feasibility.md` S2.4/S5, blocks 25,699,375-25,749,775)?
  * V-RELAY (S8.2) -- does S5's N_proxy construction and S6's Paid_proposer construction, run
    against slot 14,970,645 with FRESHLY re-fetched relay data (not stage 1's cached JSON),
    reproduce stage 1's own recorded numbers (48-builder union, 1.1101 ETH bloXroute payment)
    within S8.2's own stated tolerance (N_proxy +/-5, Paid_proposer +/-10%)?
  * V-DECODE (S8.3) -- stage 1 S2.3 already cross-validated the swap decode to 0.097% against
    Binance on a real, independent sample; that pass is REUSED, not re-derived, here. This
    script only re-confirms the same decode still passes on one fresh block from the NEW
    2026-07-15..2026-08-14 window, as a cheap smoke test, per S8.3's own framing.
  * V-BOOT (S8.4) -- block-bootstrap coverage calibration of the CONFIRMING-null Resid(e)
    statistic, under a synthetic within-day-correlated-noise DGP, at candidate block lengths
    {1,2,3,5} calendar days, against the [0.85,0.95] coverage band S8.4 states.

This script computes ZERO V0_hat, N_proxy-for-the-real-panel, Paid_proposer-for-the-real-panel,
or Resid(e) values for the real 30-day comparison panel -- that is S9's job (`gap_test.py`,
explicitly out of scope here, not yet written). V-BOOT's synthetic DGP touches no real data at
all (S8.4's own text: "simulate a synthetic panel"); V-EVENT and V-RELAY touch real data only for
the two already-identified stage-1 fixtures (the 7-day case-study window, slot 14,970,645), never
the disjoint real 30-day primary panel (S2, S0's own peeking-discipline boundary).

Reused verbatim, not rewritten, per this project's own standing discipline and this task's hard
requirement not to touch the RPC/relay client logic:
  * `fetch_uniswap_pool.rpc_call`, `.fetch_swaps_chunked`, `.decode_swap_log`,
    `.fetch_binance_price_at`, `.POOL`, `.SWAP_TOPIC` -- the real RPC/decode/reference-price
    client. `cross_check_price_decode()` itself (the wrapper) is deliberately NOT called for
    V-DECODE below: it writes to the shared `results/price_decode_cross_check.json` path, which
    already holds stage 1's own committed 0.097% evidence (cited by both stage-1 documents);
    calling it again would silently overwrite that record with a different swap's number. This
    script instead composes the same three underlying functions itself (identical calls, same
    order) and writes to a new path, so both real, live numbers stay on the record.
  * `fetch_mev_data.RELAYS`, `._get` (the six-relay HTTP client) -- V-RELAY
    below composes these into S5/S6's own attribution rule (union-of-builders for N_proxy;
    real-block-hash-matched winning bid for Paid_proposer) directly, since S5/S6's construction
    itself has no existing standalone function yet (`build_n_proxy.py`/`build_paid_proposer.py`
    are still `[TO BE WRITTEN]` per preregistration.md S16) -- `tie_case_study_to_relays()`
    queries by `block_number` only and does not perform S5's own explicit real-block-hash
    cross-check via an independent `eth_getBlockByNumber` call, so it is not reused as-is here;
    its two underlying HTTP primitives (`RELAYS`, `_get`) are.

No number below is invented. Every PASS/FAIL is computed from a live network call (V-EVENT,
V-RELAY, V-DECODE) or a self-contained synthetic simulation with a disclosed, fixed DGP
(V-BOOT), and every pass criterion quoted in this file's output is copied verbatim from
preregistration.md S8.

Reproduction:
    py preflight_checks.py --check {vevent,vrelay,vdecode,vboot,all}
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
import fetch_mev_data as fmd  # noqa: E402
import fetch_uniswap_pool as fup  # noqa: E402

MASTER_SEED = 20260814  # today's date at time of writing, fixed once, not re-rolled

# ======================================================================================
# Frozen constants, copied from preregistration.md's own tables -- never tuned here.
# ======================================================================================

THETA_MOVE = 0.005      # preregistration.md S3, "frozen constants at a glance"
THETA_REVERT = 0.0015   # preregistration.md S3

CASE_STUDY_BLOCK = 25733451              # data_feasibility.md S5 / preregistration.md S0
CASE_STUDY_SLOT = "14970645"             # same
CASE_STUDY_WINDOW = (25699375, 25749775)  # data_feasibility.md S2.4/S5 7-day window, cited
                                           # verbatim by preregistration.md S8.1

STAGE1_N_PROXY_RECORDED = 48                        # results/case_study_relay_data.json
STAGE1_PAID_PROPOSER_RECORDED_WEI = 1110097248631350583  # bloXroute, same file
STAGE1_PAID_PROPOSER_RECORDED_ETH = STAGE1_PAID_PROPOSER_RECORDED_WEI / 1e18
N_PROXY_TOLERANCE_ABS = 5          # preregistration.md S8.2
PAID_PROPOSER_TOLERANCE_FRAC = 0.10  # preregistration.md S8.2

WINDOW_DAYS_PRIMARY = 30           # preregistration.md S2, the real 30-day comparison window
VBOOT_BLOCK_LENGTHS_DAYS = [1, 2, 3, 5]   # preregistration.md S8.4, frozen candidate grid
VBOOT_COVERAGE_BAND = (0.85, 0.95)        # preregistration.md S8.4, frozen PASS band
VBOOT_OUTER_REPS = 500
VBOOT_INNER_BOOTSTRAP_REPS = 2000
# S8.4's own text: noise is "dominated by real market/measurement noise, not formula error"
# (V0_hat's own <=1.27e-11 relative-error construction is many orders of magnitude too small to
# use as a noise scale at all -- using it literally would be nonsensical, which is exactly what
# S8.4's phrasing warns against). These two sd's are therefore a disclosed, round, order-of-
# magnitude judgment call for a share-like Resid(e) quantity, NOT fit to any real data (none
# exists yet, S14) -- matching this repo's own precedent for exactly this kind of unavoidable
# synthetic-calibration constant (e.g. problem13_pq_bridge/synthetic_validation.py's
# VIV_NOISE_STD). Set comparable in scale to S9.1's own 0.05 effect-size floor so the coverage
# calibration is genuinely stressed, not trivially easy.
VBOOT_SIGMA_DAY = 0.06   # within-day-shared (regime) component of Resid(e)'s synthetic noise
VBOOT_SIGMA_IDIO = 0.12  # idiosyncratic per-event component


def _jsonify(obj):
    """Recursively convert numpy scalars/arrays to native Python types for json.dumps."""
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


# ======================================================================================
# V-EVENT (S8.1)
# ======================================================================================


def load_case_study_week_swaps():
    """The real, decoded Swap-event log for exactly the 7-day window S8.1 cites
    (blocks 25,699,375-25,749,775). Reuses stage 1's already-committed-window cached compact
    dump if present (a real, live `eth_getLogs` fetch of this EXACT block range performed in
    stage 1 -- see `results/one_week_swap_count.json`'s own `block_range`, identical to
    `CASE_STUDY_WINDOW`); falls back to a fresh live fetch via `fetch_swaps_chunked` (reused
    verbatim) if the cache is absent. S8.1's own text does not require a FRESH re-fetch for
    V-EVENT (unlike S8.2's explicit "freshly re-fetched... not stage 1's cached JSON" for
    V-RELAY) -- reusing the already-real, already-live-fetched swap log for this identical,
    frozen, disjoint-from-the-real-30-day-panel window is squarely inside this project's own
    "reused, not re-derived" discipline.
    """
    compact_path = RESULTS_DIR / "one_week_swaps_compact.json"
    count_path = RESULTS_DIR / "one_week_swap_count.json"
    if compact_path.exists() and count_path.exists():
        recorded_range = json.loads(count_path.read_text())["block_range"]
        if tuple(recorded_range) == CASE_STUDY_WINDOW:
            decoded = json.loads(compact_path.read_text())
            return decoded, (
                f"REUSED stage-1 cached compact dump ({compact_path.name}), a real live "
                f"eth_getLogs fetch of this exact block range (recorded block_range="
                f"{recorded_range} in {count_path.name}, matching S8.1's cited window "
                f"{list(CASE_STUDY_WINDOW)}) -- not a fresh re-fetch, not required by S8.1."
            )
    logs = fup.fetch_swaps_chunked(*CASE_STUDY_WINDOW)
    decoded = [fup.decode_swap_log(l) for l in logs]
    return decoded, (
        "FRESHLY fetched live via fetch_uniswap_pool.fetch_swaps_chunked (verbatim reuse); "
        "stage-1 cache was absent or did not match S8.1's cited block range."
    )


def apply_event_rule(decoded: list[dict], theta_move: float = THETA_MOVE, theta_revert: float = THETA_REVERT) -> dict:
    """S3's frozen mechanical rule, implemented exactly as specified, unmodified:

    P(b) := marginal price implied by the LAST Swap event log in block b (by log_index).
    Skip-empty-blocks-back: P(prev) is the carried-forward P(b') of the most recent PRIOR block
      that had >=1 swap (blocks with zero Swap events are simply absent from this event log, so
      the immediately-preceding entry in the sorted block list already IS that skip-forward).
    Candidate: block b has >=2 Swap events AND |P(b_peak)-P(prev)|/P(prev) >= theta_move, where
      P(b_peak) is the most extreme price (by deviation from P(prev)) reached by ANY swap in b.
    Qualifying event: a candidate whose OWN end-of-block price P(b) (may differ from P(b_peak))
      has |P(b)-P(prev)|/P(prev) <= theta_revert.
    """
    by_block: dict[int, list[dict]] = defaultdict(list)
    for d in decoded:
        by_block[d["block_number"]].append(d)
    blocks_sorted = sorted(by_block)
    for b in blocks_sorted:
        by_block[b].sort(key=lambda d: d["log_index"])

    prev_price = None
    candidates: list[int] = []
    qualifying: list[int] = []
    detail: list[dict] = []
    for b in blocks_sorted:
        swaps = by_block[b]
        p_end = swaps[-1]["usd_per_eth"]
        if prev_price is not None and prev_price > 0:
            peak_swap = max(swaps, key=lambda d: abs(d["usd_per_eth"] - prev_price) / prev_price)
            move = abs(peak_swap["usd_per_eth"] - prev_price) / prev_price
            is_candidate = len(swaps) >= 2 and move >= theta_move
            if is_candidate:
                candidates.append(b)
                revert = abs(p_end - prev_price) / prev_price
                is_qualifying = revert <= theta_revert
                row = {
                    "block": b, "n_swaps": len(swaps),
                    "P_prev": prev_price, "P_peak": peak_swap["usd_per_eth"], "move_pct": move * 100.0,
                    "P_end": p_end, "revert_pct": revert * 100.0, "is_qualifying": is_qualifying,
                }
                detail.append(row)
                if is_qualifying:
                    qualifying.append(b)
        prev_price = p_end
    return {
        "n_blocks_with_swaps": len(blocks_sorted),
        "n_candidate_blocks": len(candidates),
        "n_qualifying_events": len(qualifying),
        "qualifying_blocks": qualifying,
        "candidate_blocks": candidates,
        "candidate_detail": detail,
    }


def run_vevent() -> dict:
    decoded, source = load_case_study_week_swaps()
    result = apply_event_rule(decoded)
    timestamps = [d["timestamp"] for d in decoded if d.get("timestamp")]
    window_days = (max(timestamps) - min(timestamps)) / 86400.0 if timestamps else None
    flagged = CASE_STUDY_BLOCK in result["qualifying_blocks"]
    pass_criterion = (
        "Pass: block 25,733,451 is flagged as a qualifying event by the frozen rule (S3), with "
        "no manual adjustment to theta_move/theta_revert after seeing this result. Fail: if the "
        "frozen thresholds do not recover this known real event, the thresholds are "
        "miscalibrated for this pool's real price-noise scale, and the entire primary test is "
        "NOT RUN (S10.4)."
    )
    out = {
        "check": "V-EVENT",
        "prereg_section": "8.1",
        "data_source": source,
        "block_window_checked": list(CASE_STUDY_WINDOW),
        "window_days": window_days,
        "n_swaps_in_window": len(decoded),
        "theta_move": THETA_MOVE,
        "theta_revert": THETA_REVERT,
        "case_study_block": CASE_STUDY_BLOCK,
        "case_study_block_flagged_as_qualifying": flagged,
        "pass_criterion_quoted_from_preregistration": pass_criterion,
        "verdict": "PASS" if flagged else "FAIL",
        **result,
    }
    _write("vevent_results.json", out)
    return out


# ======================================================================================
# V-RELAY (S8.2)
# ======================================================================================


def run_vrelay() -> dict:
    slot = CASE_STUDY_SLOT
    block_number = CASE_STUDY_BLOCK

    # --- S5: N_proxy -- union of distinct builder pubkeys across all 6 relays' FRESH
    # builder_blocks_received response for this slot. Reuses fmd.RELAYS / fmd._get verbatim.
    builder_union: set[str] = set()
    per_relay_builders = {}
    for name, base in fmd.RELAYS.items():
        status, body, raw = fmd._get(f"{base}/relay/v1/data/bidtraces/builder_blocks_received?slot={slot}")
        if isinstance(body, list):
            builders = sorted({b["builder_pubkey"] for b in body})
            builder_union |= set(builders)
            per_relay_builders[name] = {"http_status": status, "n_bid_records": len(body), "n_distinct_builders": len(builders)}
        else:
            per_relay_builders[name] = {"http_status": status, "n_bid_records": 0, "n_distinct_builders": 0, "raw": raw}
    n_proxy_fresh = len(builder_union)

    # --- Independent real block hash, via eth_getBlockByNumber (reuses fup.rpc_call verbatim).
    blk_body, rpc_endpoint_used = fup.rpc_call("eth_getBlockByNumber", [hex(block_number), False])
    real_block_hash = blk_body["result"]["hash"]

    # --- S5/S6: Paid_proposer -- only relays whose proposer_payload_delivered record for this
    # slot matches the REAL, independently-fetched block hash count toward Paid_proposer(e).
    per_relay_delivered = {}
    matched = {}
    for name, base in fmd.RELAYS.items():
        status, body, raw = fmd._get(f"{base}/relay/v1/data/bidtraces/proposer_payload_delivered?block_number={block_number}")
        if isinstance(body, list) and body:
            rec = body[0]
            hash_match = rec.get("block_hash") == real_block_hash
            per_relay_delivered[name] = {"http_status": status, "value_wei": rec.get("value"), "block_hash": rec.get("block_hash"), "hash_match": hash_match}
            if hash_match:
                matched[name] = int(rec["value"])
        else:
            per_relay_delivered[name] = {"http_status": status, "value_wei": None, "block_hash": None, "hash_match": False}

    if matched:
        distinct_values = set(matched.values())
        paid_proposer_fresh_wei = next(iter(matched.values()))
        paid_proposer_fresh_eth = paid_proposer_fresh_wei / 1e18
        relay_value_agreement = len(distinct_values) == 1
    else:
        paid_proposer_fresh_wei = None
        paid_proposer_fresh_eth = None
        relay_value_agreement = None

    n_proxy_diff = n_proxy_fresh - STAGE1_N_PROXY_RECORDED
    n_proxy_pass = abs(n_proxy_diff) <= N_PROXY_TOLERANCE_ABS

    if paid_proposer_fresh_eth is not None:
        paid_rel_diff = (paid_proposer_fresh_eth - STAGE1_PAID_PROPOSER_RECORDED_ETH) / STAGE1_PAID_PROPOSER_RECORDED_ETH
        paid_pass = abs(paid_rel_diff) <= PAID_PROPOSER_TOLERANCE_FRAC
    else:
        paid_rel_diff = None
        paid_pass = False

    overall_pass = bool(n_proxy_pass and paid_pass)
    pass_criterion = (
        "Pass: the freshly-computed N_proxy and Paid_proposer for this slot fall within a real, "
        "disclosed tolerance of stage 1's own recorded numbers (N_proxy within +/-5 of the "
        "recorded 48-builder union; Paid_proposer within +/-10% of the recorded 1.1101 ETH "
        "bloXroute value, allowing for relay data being a live, mutable log that can still "
        "append or reclassify entries for a slot this old). Fail: if the methodology cannot "
        "reproduce a number stage 1 already recorded by hand, the attribution logic itself (not "
        "just the thresholds) is broken, and the primary test is NOT RUN."
    )
    out = {
        "check": "V-RELAY",
        "prereg_section": "8.2",
        "slot": slot,
        "case_study_block": block_number,
        "real_block_hash_via_eth_getBlockByNumber": real_block_hash,
        "rpc_endpoint_used": rpc_endpoint_used,
        "n_proxy": {
            "stage1_recorded": STAGE1_N_PROXY_RECORDED,
            "freshly_refetched": n_proxy_fresh,
            "diff_abs": n_proxy_diff,
            "tolerance_abs": N_PROXY_TOLERANCE_ABS,
            "pass": n_proxy_pass,
            "per_relay": per_relay_builders,
        },
        "paid_proposer": {
            "stage1_recorded_eth": STAGE1_PAID_PROPOSER_RECORDED_ETH,
            "stage1_recorded_wei": STAGE1_PAID_PROPOSER_RECORDED_WEI,
            "freshly_refetched_eth": paid_proposer_fresh_eth,
            "freshly_refetched_wei": paid_proposer_fresh_wei,
            "rel_diff": paid_rel_diff,
            "tolerance_frac": PAID_PROPOSER_TOLERANCE_FRAC,
            "relay_value_agreement_across_matched_relays": relay_value_agreement,
            "pass": paid_pass,
            "per_relay_delivered": per_relay_delivered,
        },
        "pass_criterion_quoted_from_preregistration": pass_criterion,
        "verdict": "PASS" if overall_pass else "FAIL",
    }
    _write("vrelay_results.json", out)
    return out


# ======================================================================================
# V-DECODE (S8.3) -- reuse of stage 1's already-passed check, re-confirmed on ONE fresh block
# from the new window. NOT re-derived as a fresh gate; the underlying decode/cross-check
# machinery is stage 1's own already-verified logic, called here (not re-implemented) on new
# input, writing to a NEW path so stage 1's own committed 0.097% record is not overwritten.
# ======================================================================================


def run_vdecode() -> dict:
    latest = int(fup.rpc_call("eth_blockNumber", [])[0]["result"], 16)
    body, rpc_endpoint_used = fup.rpc_call(
        "eth_getLogs",
        [{"address": fup.POOL, "topics": [fup.SWAP_TOPIC], "fromBlock": hex(latest - 40), "toBlock": hex(latest)}],
    )
    logs = body["result"]
    if not logs:
        out = {
            "check": "V-DECODE", "prereg_section": "8.3", "verdict": "FAIL",
            "error": "no recent swaps found in the fresh probe window; cannot re-confirm decode",
        }
        _write("vdecode_results.json", out)
        return out
    decoded = fup.decode_swap_log(logs[-1])
    binance = fup.fetch_binance_price_at(decoded["timestamp"]) if decoded["timestamp"] else None
    rel_err = abs(decoded["usd_per_eth"] - binance["close"]) / binance["close"] if binance else None

    window_start_utc = "2026-07-15T00:00:00Z"
    window_end_utc = "2026-08-14T00:00:00Z"
    checked_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(decoded["timestamp"])) if decoded["timestamp"] else None
    in_new_window = decoded["timestamp"] is not None and (
        1752537600 <= decoded["timestamp"] <= 1786752000  # 2026-07-15T00:00:00Z .. 2026-08-14T00:00:00Z, epoch seconds
    )

    # S8.3's own text states no NEW numeric tolerance for this specific re-confirmation smoke
    # test (unlike S8.2's explicit +/-5 / +/-10%); it only says the ALREADY-PASSED check's
    # "pass/fail status is re-confirmed". Disclosed interpretation, stated explicitly rather
    # than silently assumed: re-confirm PASS if the relative error stays in the same order of
    # magnitude as stage 1's own 0.097% baseline, with generous margin -- 1% (10x stage 1's own
    # baseline, and 50x smaller than theta_move=0.5%, the smallest threshold this decode feeds).
    DISCLOSED_PASS_BOUND = 0.01
    passed = rel_err is not None and rel_err <= DISCLOSED_PASS_BOUND and in_new_window

    pass_criterion = (
        "Stage 1 S2.3 already cross-validated the swap decode to 0.097% against Binance on a "
        "real, independent sample; this is REUSED, not re-run as a fresh gate. S8.3's own text: "
        "'its pass/fail status is re-confirmed on one fresh block from the new 30-day window as "
        "a cheap smoke test before the full panel fetch.' S8.3 states no new explicit numeric "
        "tolerance for this specific re-confirmation; this script's disclosed interpretation "
        f"(stated here, not silently assumed) is PASS iff relative error <= {DISCLOSED_PASS_BOUND:.0%} "
        "(order-of-magnitude consistent with stage 1's own 0.097% baseline) AND the checked "
        "block's timestamp actually falls inside the new 2026-07-15..2026-08-14 window."
    )
    out = {
        "check": "V-DECODE",
        "prereg_section": "8.3",
        "stage1_baseline_relative_error": 0.00097,  # data_feasibility.md S2.3, cited not recomputed
        "fresh_block_checked": decoded["block_number"],
        "fresh_block_timestamp_utc": checked_utc,
        "fresh_block_in_new_window": in_new_window,
        "new_window_utc": [window_start_utc, window_end_utc],
        "decoded_usd_per_eth": decoded["usd_per_eth"],
        "binance_reference": binance,
        "relative_error_vs_binance": rel_err,
        "disclosed_pass_bound": DISCLOSED_PASS_BOUND,
        "rpc_endpoint_used": rpc_endpoint_used,
        "pass_criterion_quoted_from_preregistration": pass_criterion,
        "verdict": "PASS" if passed else "FAIL",
    }
    _write("vdecode_results.json", out)
    return out


# ======================================================================================
# V-BOOT (S8.4) -- block-bootstrap coverage calibration on a synthetic CONFIRMING-null panel.
# Touches ZERO real data (S8.4's own text: "simulate a synthetic panel"); the only real-data
# input used anywhere is V-EVENT's own empirically-observed qualifying-event rate (candidate
# events per real calendar day, from the 7-day case-study window), used only to pick a
# realistic, disclosed number of synthetic events per synthetic calendar day -- NOT to set
# Resid's noise level or mean (S8.4 fixes the mean at exactly 0 by construction).
# ======================================================================================


def _circular_block_bootstrap_ci_days(events_by_day: list[np.ndarray], block_len: int, n_boot: int, rng: np.random.Generator):
    """Circular block bootstrap over CALENDAR-DAY blocks (the S8.4-specified block unit), each
    day contributing a (possibly empty, possibly multi-event) slice of Resid(e) values. Mirrors
    this project's own precedent block-bootstrap design
    (problem13_pq_bridge/synthetic_validation.py's `_circular_block_bootstrap_ci`), generalized
    from one-scalar-per-unit to a variable number of events per calendar day."""
    n_days = len(events_by_day)
    n_blocks = int(np.ceil(n_days / block_len))
    starts = rng.integers(0, n_days, size=(n_boot, n_blocks))
    means = np.full(n_boot, np.nan)
    for i in range(n_boot):
        parts = [events_by_day[(s + off) % n_days] for s in starts[i] for off in range(block_len)]
        allv = np.concatenate(parts) if parts else np.array([])
        if len(allv):
            means[i] = allv.mean()
    means = means[~np.isnan(means)]
    if len(means) == 0:
        return None, None, 0
    lo, hi = np.percentile(means, [5, 95])
    return float(lo), float(hi), int(len(means))


def _simulate_resid_panel(lambda_per_day: float, n_days: int, rng: np.random.Generator) -> list[np.ndarray]:
    """One synthetic 30-calendar-day Resid(e) panel under the CONFIRMING null: mean exactly 0,
    a within-day random effect (shared by every event landing on the same UTC day -- the same
    day's volatility/relay-participation regime, S8.4's own framing) plus idiosyncratic
    per-event noise. Event COUNT per day is itself random (Poisson), consistent with a real
    mechanical-detection arrival process."""
    day_effect = rng.normal(0.0, VBOOT_SIGMA_DAY, size=n_days)
    panel = []
    for d in range(n_days):
        n_d = int(rng.poisson(lambda_per_day))
        if n_d == 0:
            panel.append(np.array([]))
            continue
        idio = rng.normal(0.0, VBOOT_SIGMA_IDIO, size=n_d)
        panel.append(day_effect[d] + idio)
    return panel


def run_vboot(lambda_per_day: float) -> dict:
    rng = np.random.default_rng(MASTER_SEED + 40)
    true_mean_target = 0.0  # exact, by construction: day_effect and idio both mean-0 iid draws

    coverage = {L: 0 for L in VBOOT_BLOCK_LENGTHS_DAYS}
    n_valid = {L: 0 for L in VBOOT_BLOCK_LENGTHS_DAYS}
    panel_sizes = []
    example_panel = None
    for rep in range(VBOOT_OUTER_REPS):
        panel = _simulate_resid_panel(lambda_per_day, WINDOW_DAYS_PRIMARY, rng)
        n_events = sum(len(a) for a in panel)
        panel_sizes.append(n_events)
        if example_panel is None:
            example_panel = [a.tolist() for a in panel]
        for L in VBOOT_BLOCK_LENGTHS_DAYS:
            lo, hi, n_used = _circular_block_bootstrap_ci_days(panel, L, VBOOT_INNER_BOOTSTRAP_REPS, rng)
            if lo is None:
                continue
            n_valid[L] += 1
            if lo <= true_mean_target <= hi:
                coverage[L] += 1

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

    overall_pass = any_pass
    pass_criterion = (
        "Calibration: simulate a synthetic panel under the CONFIRMING null (Resid(e) drawn with "
        "mean exactly 0, a within-day random effect plus idiosyncratic noise at a variance "
        "matched to a rough guess...), check the block bootstrap's nominal-90% CI achieves "
        "empirical coverage in [0.85, 0.95] across candidate block lengths {1, 2, 3, 5} calendar "
        "days... If V-BOOT fails at every candidate length..., the primary test is NOT RUN "
        "(S10.4) and a Newey-West HAC companion is reported instead, exactly as an amendment to "
        "this document, not silently substituted."
    )
    out = {
        "check": "V-BOOT",
        "prereg_section": "8.4",
        "dgp": {
            "true_mean_target": true_mean_target,
            "sigma_day_within_day_effect": VBOOT_SIGMA_DAY,
            "sigma_idio_per_event": VBOOT_SIGMA_IDIO,
            "lambda_per_day_events": lambda_per_day,
            "lambda_per_day_source": (
                "V-EVENT's own empirically-observed qualifying-event rate over the real 7-day "
                "case-study window (n_qualifying_events / window_days), extrapolated only for "
                "picking a realistic synthetic event-arrival rate -- NOT used for Resid's mean "
                "or noise scale, both fixed by construction/disclosed judgment call above."
            ),
            "n_calendar_days": WINDOW_DAYS_PRIMARY,
        },
        "outer_reps": VBOOT_OUTER_REPS,
        "inner_bootstrap_reps": VBOOT_INNER_BOOTSTRAP_REPS,
        "coverage_band": list(VBOOT_COVERAGE_BAND),
        "per_block_length": per_length,
        "any_block_length_passes": any_pass,
        "chosen_block_length_days": min((r["block_length_days"] for r in per_length if r["pass"]), default=None),
        "mean_synthetic_panel_size": float(np.mean(panel_sizes)),
        "min_synthetic_panel_size": int(np.min(panel_sizes)),
        "max_synthetic_panel_size": int(np.max(panel_sizes)),
        "admissibility_floor_note": (
            f"S10's admissibility floors (clean panel >=8, full panel >=15, NOT_RUN if <5 total "
            f"qualifying events) are a SEPARATE gate from V-BOOT's own coverage calibration. "
            f"If the real 30-day panel's qualifying-event rate resembles this calibration's "
            f"input rate ({lambda_per_day:.3f}/day, extrapolated to "
            f"~{lambda_per_day * WINDOW_DAYS_PRIMARY:.1f} events over 30 days), the real panel "
            f"may itself land near or under those floors independent of whether V-BOOT passes -- "
            f"a real, disclosed risk flagged here, not a V-BOOT verdict."
        ),
        "example_gap_panel_by_day": example_panel,
        "pass_criterion_quoted_from_preregistration": pass_criterion,
        "verdict": "PASS" if overall_pass else "FAIL",
    }
    _write("vboot_results.json", out)
    return out


# ======================================================================================
# Orchestration + combined results file
# ======================================================================================


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", default="all", choices=["vevent", "vrelay", "vdecode", "vboot", "all"])
    args = ap.parse_args()

    t0 = time.time()
    results = {}

    if args.check in ("vevent", "all", "vboot"):
        print("== V-EVENT (S8.1) ==")
        results["V-EVENT"] = run_vevent()
        print(f"  case_study_block_flagged_as_qualifying = {results['V-EVENT']['case_study_block_flagged_as_qualifying']}")
        print(f"  n_qualifying_events (7-day window) = {results['V-EVENT']['n_qualifying_events']}")
        print(f"  verdict = {results['V-EVENT']['verdict']}")

    if args.check in ("vrelay", "all"):
        print("== V-RELAY (S8.2) ==")
        results["V-RELAY"] = run_vrelay()
        r = results["V-RELAY"]
        print(f"  N_proxy fresh={r['n_proxy']['freshly_refetched']} recorded={r['n_proxy']['stage1_recorded']} pass={r['n_proxy']['pass']}")
        print(f"  Paid_proposer fresh={r['paid_proposer']['freshly_refetched_eth']} recorded={r['paid_proposer']['stage1_recorded_eth']} pass={r['paid_proposer']['pass']}")
        print(f"  verdict = {r['verdict']}")

    if args.check in ("vdecode", "all"):
        print("== V-DECODE (S8.3) ==")
        results["V-DECODE"] = run_vdecode()
        print(f"  relative_error_vs_binance = {results['V-DECODE']['relative_error_vs_binance']}")
        print(f"  verdict = {results['V-DECODE']['verdict']}")

    if args.check in ("vboot", "all"):
        print("== V-BOOT (S8.4) ==")
        vevent_r = results.get("V-EVENT") or run_vevent()
        lambda_per_day = (vevent_r["n_qualifying_events"] / vevent_r["window_days"]) if vevent_r["window_days"] else 0.0
        results["V-BOOT"] = run_vboot(lambda_per_day)
        for row in results["V-BOOT"]["per_block_length"]:
            print(f"  block_length={row['block_length_days']}d coverage={row['coverage']:.4f} pass={row['pass']}")
        print(f"  verdict = {results['V-BOOT']['verdict']}")

    if args.check == "all":
        blocking = ["V-EVENT", "V-RELAY", "V-BOOT"]  # S10.4's own literal enumeration (3, not 4)
        blocking_pass = all(results[k]["verdict"] == "PASS" for k in blocking)
        vdecode_pass = results["V-DECODE"]["verdict"] == "PASS"
        all_four_pass = blocking_pass and vdecode_pass

        summary = {
            "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "elapsed_seconds": time.time() - t0,
            "scope": (
                "S8's four mandatory blocking pre-flight validations for the LVR capture-"
                "division bridge (problem 14): V-EVENT (S8.1), V-RELAY (S8.2), V-DECODE (S8.3), "
                "V-BOOT (S8.4). Computes NO V0_hat, N_proxy, Paid_proposer, or Resid(e) number "
                "for the real 30-day comparison panel (S2) -- that is S9's separate, out-of-"
                "scope-here job (gap_test.py, not yet written)."
            ),
            "master_seed": MASTER_SEED,
            "individual_verdicts": {k: results[k]["verdict"] for k in ["V-EVENT", "V-RELAY", "V-DECODE", "V-BOOT"]},
            "note_on_S10_4s_literal_scope": (
                "preregistration.md S10.4's own literal enumeration of what blocks the primary "
                "test by name is 'V-EVENT, V-RELAY, or V-BOOT' -- THREE checks, not four. V-DECODE "
                "is listed under S8's 'mandatory pre-flight validation (blocking, NOT YET RUN)' "
                "section header alongside the other three, but S8.3's own text frames it "
                "explicitly as reuse of an ALREADY-PASSED stage-1 check ('not re-run as a fresh "
                "gate'), and S10.4 does not name it among the NOT_RUN triggers. This script "
                "reports V-DECODE's re-confirmation result honestly regardless, and surfaces "
                "this literal-text asymmetry here rather than silently picking one reading."
            ),
            "S10_4_blocking_checks_all_pass": blocking_pass,
            "V_DECODE_reconfirmation_pass": vdecode_pass,
            "all_four_checks_pass": all_four_pass,
            "primary_test_status_per_S10_4": (
                "Pre-flight CLEARED per S10.4's own literal three-check enumeration (V-EVENT, "
                "V-RELAY, V-BOOT all PASS) -- S9/S10's primary comparison MAY proceed as a "
                "separate, later step (gap_test.py, not run by this script)."
                if blocking_pass else
                "NOT_RUN per S10.4: 'The entire primary test is NOT RUN if V-EVENT, V-RELAY, or "
                "V-BOOT fails its stated criterion.' At least one of these three FAILED -- see "
                "individual_verdicts above. This is a complete, honestly-reported outcome, not a "
                "partial result; per this repo's own recent precedent (problem 13's V-BOOT "
                "failure and its subsequent dated amendment), the fix is a disclosed amendment "
                "to preregistration.md, not a silent retune of this script."
            ),
            "results": results,
        }
        _write("preflight_results.json", summary)
        print("\n" + "=" * 88)
        print(f"S10.4 blocking checks (V-EVENT, V-RELAY, V-BOOT) all pass: {blocking_pass}")
        print(f"V-DECODE re-confirmation pass: {vdecode_pass}")
        print(summary["primary_test_status_per_S10_4"])
        print(f"\nWrote {RESULTS_DIR / 'preflight_results.json'}")
    print(f"\nElapsed: {time.time()-t0:.1f}s")
    return results


if __name__ == "__main__":
    main()
