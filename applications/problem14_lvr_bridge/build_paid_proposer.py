"""
Problem 14 LVR bridge -- S6's frozen relay-matched winning-bid + gas_frac construction, run over
the same real, capped, amended-window (181-day) event panel `build_n_proxy.py` already built.

--------------------------------------------------------------------------------------------
Event list source (identical to build_n_proxy.py -- reused, not re-derived a second time)
--------------------------------------------------------------------------------------------
This file requires `results/n_proxy_results.json` to already exist (`build_n_proxy.py`, run
first). It does NOT re-load `results/vevent2_results.json` or re-apply S3's event cap itself --
both are reused verbatim from `n_proxy_results.json["event_cap"]["kept_blocks"]`, the exact same
84-event capped panel (out of the real 168 qualifying events; S3's cap triggers because
168 > 100 -- see `build_n_proxy.py`'s own module docstring for the full disclosure of why this
binds and which real event, 25,733,451, it drops). This script also reuses, per event, the
`block_hash` and `block_gas_used` `build_n_proxy.py` already fetched via `eth_getBlockByNumber` --
NOT re-fetched here, avoiding a second redundant RPC call per event for data already real and on
hand.

--------------------------------------------------------------------------------------------
What this script computes, per event (block b, already capped/kept by build_n_proxy.py)
--------------------------------------------------------------------------------------------
1. `Paid_proposer(e) := ` the real winning-bid `value` field (wei), from whichever of the six
   relays' `proposer_payload_delivered` record for `block_number=b` has a `block_hash` matching
   the REAL block hash `build_n_proxy.py` already fetched independently via `eth_getBlockByNumber`
   -- S5's own attribution rule ("only relays whose proposer_payload_delivered record for slot(e)
   matches the real block hash ... count toward Paid_proposer(e)"), S6's own construction. This is
   `preflight_checks.run_vrelay()`'s own already-verified single-slot Paid_proposer logic,
   generalized here to the full real 84-event capped panel. If more than one relay's record
   matches the real hash, their `value` fields are checked for agreement (as
   `run_vrelay()`'s own `relay_value_agreement_across_matched_relays` does) and the first matched
   value is used -- disclosed, not silently assumed, per event below. If NO relay's record
   matches (a real possibility -- not every block is built via MEV-Boost, S5's own text, or the
   winning relay's own record for this specific block may simply not be in this relay's history
   at query time), `Paid_proposer(e)` is `null` and the event is excluded from both the full and
   clean panels (S5, S10.5's attrition-table requirement) -- not silently dropped, recorded.

2. `gas_frac(e) := ` (sum of real `gasUsed`, from `eth_getTransactionReceipt`, over the DISTINCT
   transaction hashes that emitted this block's own `Swap` logs -- i.e. exactly the swaps S3's
   mechanical rule scanned when it flagged this block as a qualifying dislocation-and-reversion
   event) / (block b's own real total `gasUsed`, reused from `build_n_proxy.py`'s already-fetched
   `eth_getBlockByNumber` result, S6's own "total gas used in block b"). This requires re-fetching
   this ONE block's own `Swap` logs (`eth_getLogs`, `fromBlock=toBlock=b` -- NOT stored by
   `vevent2_validation.py`, which kept only aggregate per-block stats in
   `results/vevent2_results.json`'s `candidate_detail`, not raw per-swap logs, for RAM reasons,
   `feedback-sequential-workflows-ram.md`) plus each distinct transaction's real `gasUsed` via
   `eth_getTransactionReceipt` (`fup.rpc_call`, reused verbatim for both calls).

   **Disclosed interpretation, stated explicitly, not silently assumed**: S6's own text defines
   the numerator as "the identified event's own transactions." The mechanical rule (S3) identifies
   an event at the BLOCK level (>=2 Swap events triggering the move/revert thresholds), not by
   naming a specific subset of that block's swaps -- there is no narrower, already-specified
   definition of "the event's own transactions" than "every transaction that emitted one of this
   block's own Swap logs against this pool," which is exactly the swap set S3's rule itself
   scanned to produce `P_peak`/`P_end`/`move_pct`/`revert_pct` for this block. This is the
   construction used below.

3. The **full panel** = events with both a real `N_proxy` (`build_n_proxy.py`, `no_relay_data:
   false`) and a real `Paid_proposer` match. The **clean panel** = full panel additionally
   filtered to `gas_frac(e) >= 0.10` (S6's frozen threshold). Both panels, and the full attrition
   chain between them, are reported (S10.5's mandatory-in-every-branch attrition-table
   requirement).

**Explicitly out of scope for this file** (per this task's own scope, matching
preregistration.md S16's separate `[TO BE WRITTEN]` listing): `V0_hat` (S4, `build_v0_hat.py`,
not written by this task), `observed_share(e) := Paid_proposer(e)/V0_hat(e)`, `Resid(e)`, `T`,
`T_all`, or any S9/S10 decision-rule verdict. This file computes and reports ONLY `N_proxy`
(reused from `build_n_proxy.py`), `Paid_proposer`, and `gas_frac` -- the two frozen constructions
this task names, S5 and S6, nothing further downstream.

Writes: `results/paid_proposer_results.json` (per-event Paid_proposer + gas_frac + full
diagnostics), then MERGES with `results/n_proxy_results.json` to write the final combined
deliverable `results/mev_panel.json` (one row per capped event, N_proxy + Paid_proposer + gas_frac
+ full/clean panel membership + the complete attrition table).

Reproduction:
    py build_n_proxy.py             # must run first
    py build_paid_proposer.py [--workers N]
"""
from __future__ import annotations

import argparse
import json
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

RELAY_NAMES = list(fmd.RELAYS.keys())  # S5's frozen 6-relay list, same order as build_n_proxy.py
GAS_FRAC_CLEAN_THRESHOLD = 0.10  # S6's frozen threshold, "frozen constants at a glance"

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
# S6: Paid_proposer(e) -- real-block-hash-matched winning bid
# ==================================================================================================

def _fetch_paid_proposer(block: int, real_block_hash: str) -> dict:
    per_relay = {}
    matched: dict[str, int] = {}
    for name in RELAY_NAMES:
        base = fmd.RELAYS[name]
        try:
            status, body, raw = _retry(
                fmd._get, f"{base}/relay/v1/data/bidtraces/proposer_payload_delivered?block_number={block}"
            )
        except Exception as e:  # noqa: BLE001
            per_relay[name] = {"http_status": None, "value_wei": None, "block_hash": None, "hash_match": False, "error": str(e)}
            continue
        if isinstance(body, list) and body:
            rec = body[0]
            hash_match = rec.get("block_hash") == real_block_hash
            per_relay[name] = {
                "http_status": status,
                "value_wei": rec.get("value"),
                "block_hash": rec.get("block_hash"),
                "num_tx": rec.get("num_tx"),
                "hash_match": hash_match,
            }
            if hash_match and rec.get("value") is not None:
                matched[name] = int(rec["value"])
        else:
            per_relay[name] = {"http_status": status, "value_wei": None, "block_hash": None, "hash_match": False}

    if matched:
        distinct_values = set(matched.values())
        paid_wei = next(iter(matched.values()))
        agreement = len(distinct_values) == 1
    else:
        paid_wei = None
        agreement = None

    return {
        "paid_proposer_wei": paid_wei,
        "paid_proposer_eth": (paid_wei / 1e18) if paid_wei is not None else None,
        "matched_relays": sorted(matched.keys()),
        "relay_value_agreement_across_matched_relays": agreement,
        "per_relay_delivered": per_relay,
    }


# ==================================================================================================
# S6: gas_frac(e) -- event's own tx cluster's gas / block's total gas used
# ==================================================================================================

def _fetch_gas_frac(block: int, block_gas_used: int) -> dict:
    body, rpc_used = _retry(
        fup.rpc_call,
        "eth_getLogs",
        [{"address": fup.POOL, "topics": [fup.SWAP_TOPIC], "fromBlock": hex(block), "toBlock": hex(block)}],
    )
    logs = body["result"]
    decoded = [fup.decode_swap_log(l) for l in logs]
    tx_hashes = sorted({d["tx_hash"] for d in decoded})

    per_tx_gas = {}
    total_event_gas = 0
    for txh in tx_hashes:
        rbody, _ = _retry(fup.rpc_call, "eth_getTransactionReceipt", [txh])
        r = rbody["result"]
        if r is None:
            per_tx_gas[txh] = None
            continue
        g = int(r["gasUsed"], 16)
        per_tx_gas[txh] = g
        total_event_gas += g

    gas_frac = (total_event_gas / block_gas_used) if block_gas_used else None
    return {
        "n_swap_logs_in_block": len(logs),
        "n_distinct_event_txs": len(tx_hashes),
        "event_tx_hashes": tx_hashes,
        "per_tx_gas_used": per_tx_gas,
        "event_gas_used_sum": total_event_gas,
        "block_gas_used": block_gas_used,
        "gas_frac": gas_frac,
        "rpc_endpoint_used": rpc_used,
    }


def process_event(nproxy_event: dict) -> dict:
    block = nproxy_event["block"]
    block_hash = nproxy_event.get("block_hash")
    block_gas_used = nproxy_event.get("block_gas_used")
    out = {"block": block, "slot": nproxy_event.get("slot")}
    if block_hash is None or block_gas_used is None:
        out["error"] = "no block_hash/block_gas_used available from build_n_proxy.py (block-info fetch had failed there)"
        out["paid_proposer_wei"] = None
        out["gas_frac"] = None
        return out
    try:
        pp = _fetch_paid_proposer(block, block_hash)
    except Exception as e:  # noqa: BLE001
        pp = {"paid_proposer_wei": None, "error": f"paid_proposer fetch failed: {e}"}
    try:
        gf = _fetch_gas_frac(block, block_gas_used)
    except Exception as e:  # noqa: BLE001
        gf = {"gas_frac": None, "error": f"gas_frac fetch failed: {e}"}
    out.update(pp)
    out.update(gf)
    return out


def build(workers: int = DEFAULT_WORKERS) -> dict:
    t0 = time.time()
    nproxy_path = RESULTS_DIR / "n_proxy_results.json"
    if not nproxy_path.exists():
        raise RuntimeError(f"{nproxy_path} not found -- run build_n_proxy.py first (this script reuses its per-event block_hash/block_gas_used).")
    nproxy_out = json.loads(nproxy_path.read_text())
    nproxy_events = nproxy_out["events"]

    events = [None] * len(nproxy_events)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(process_event, e): i for i, e in enumerate(nproxy_events)}
        n_done = 0
        for fut in as_completed(futs):
            i = futs[fut]
            events[i] = fut.result()
            n_done += 1
            if n_done % 10 == 0 or n_done == len(nproxy_events):
                print(f"  [{n_done}/{len(nproxy_events)}] events processed ({time.time()-t0:.1f}s elapsed)")

    out = {
        "check": "PAID_PROPOSER_AND_GAS_FRAC_BUILD",
        "prereg_section": "6",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_seconds": time.time() - t0,
        "workers": workers,
        "relay_names": RELAY_NAMES,
        "gas_frac_clean_threshold": GAS_FRAC_CLEAN_THRESHOLD,
        "n_proxy_source_file": "results/n_proxy_results.json",
        "events": events,
    }
    _write("paid_proposer_results.json", out)
    return out, nproxy_out


# ==================================================================================================
# Merge N_proxy + Paid_proposer/gas_frac into the final combined panel deliverable
# ==================================================================================================

def combine(paid_out: dict, nproxy_out: dict) -> dict:
    nproxy_by_block = {e["block"]: e for e in nproxy_out["events"]}
    paid_by_block = {e["block"]: e for e in paid_out["events"]}

    rows = []
    for block in sorted(nproxy_by_block):
        np_e = nproxy_by_block[block]
        pp_e = paid_by_block.get(block, {})

        n_proxy = np_e.get("n_proxy")
        has_n_proxy = n_proxy is not None and not np_e.get("no_relay_data", True)
        paid_wei = pp_e.get("paid_proposer_wei")
        has_paid_proposer = paid_wei is not None
        gas_frac = pp_e.get("gas_frac")

        in_full_panel = bool(has_n_proxy and has_paid_proposer)
        in_clean_panel = bool(in_full_panel and gas_frac is not None and gas_frac >= GAS_FRAC_CLEAN_THRESHOLD)

        rows.append({
            "block": block,
            "slot": np_e.get("slot"),
            "block_timestamp_utc": np_e.get("block_timestamp_utc"),
            "block_hash": np_e.get("block_hash"),
            "block_gas_used": np_e.get("block_gas_used"),
            "n_proxy": n_proxy,
            "no_relay_data": np_e.get("no_relay_data"),
            "paid_proposer_wei": paid_wei,
            "paid_proposer_eth": pp_e.get("paid_proposer_eth"),
            "matched_relays": pp_e.get("matched_relays"),
            "relay_value_agreement_across_matched_relays": pp_e.get("relay_value_agreement_across_matched_relays"),
            "n_distinct_event_txs": pp_e.get("n_distinct_event_txs"),
            "event_gas_used_sum": pp_e.get("event_gas_used_sum"),
            "gas_frac": gas_frac,
            "has_n_proxy": has_n_proxy,
            "has_paid_proposer": has_paid_proposer,
            "in_full_panel": in_full_panel,
            "in_clean_panel": in_clean_panel,
            "event_detection_detail": np_e.get("event_detection_detail"),
        })

    n_kept_after_cap = len(rows)
    n_has_n_proxy = sum(r["has_n_proxy"] for r in rows)
    n_has_paid_proposer = sum(r["has_paid_proposer"] for r in rows)
    n_full_panel = sum(r["in_full_panel"] for r in rows)
    n_clean_panel = sum(r["in_clean_panel"] for r in rows)
    n_full_but_not_clean = sum(r["in_full_panel"] and not r["in_clean_panel"] for r in rows)

    def _dist(vals):
        if not vals:
            return None
        sv = sorted(vals)
        m = len(sv)
        median = sv[m // 2] if m % 2 else (sv[m // 2 - 1] + sv[m // 2]) / 2
        return {"n": m, "min": sv[0], "max": sv[-1], "mean": sum(sv) / m, "median": median, "values_sorted": sv}

    n_proxy_dist_full_panel = _dist([r["n_proxy"] for r in rows if r["in_full_panel"]])
    n_proxy_dist_clean_panel = _dist([r["n_proxy"] for r in rows if r["in_clean_panel"]])
    n_proxy_dist_all_kept = _dist([r["n_proxy"] for r in rows if r["has_n_proxy"]])
    gas_frac_dist_full_panel = _dist([r["gas_frac"] for r in rows if r["in_full_panel"] and r["gas_frac"] is not None])

    admissibility = {
        "clean_panel_floor": 8,     # S10.1(3) / frozen-constants table
        "full_panel_floor": 15,     # S10.1(3)
        "not_run_floor_total_qualifying_events": 5,  # S10.4
        "clean_panel_clears_floor": n_clean_panel >= 8,
        "full_panel_clears_floor": n_full_panel >= 15,
        "note": (
            "These floors are S10's ADMISSIBILITY gate for S9's primary comparison (Resid/T/"
            "T_all), which this file does not compute (no V0_hat -- out of scope, see module "
            "docstring). Reported here descriptively only, since this file already has the "
            "real panel-size counts on hand; NOT a verdict on S10's CONFIRMING/REFUTING/"
            "AMBIGUOUS/NOT_RUN decision rule, which additionally requires Resid(e) values this "
            "file does not construct."
        ),
    }

    out = {
        "check": "MEV_PANEL (N_proxy x Paid_proposer x gas_frac, S5+S6)",
        "prereg_sections": ["5", "6"],
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "scope": (
            "Combines build_n_proxy.py's real S5 N_proxy construction with "
            "build_paid_proposer.py's real S6 Paid_proposer + gas_frac construction, over the "
            "SAME real, capped (S3), amended-181-day-window (Amendment 1 S:A5) event list "
            "(84 of the real 168 qualifying events, S3's cap triggered because 168 > 100 -- "
            "see build_n_proxy.py's module docstring). Computes NO V0_hat, observed_share, "
            "Resid(e), T, or T_all -- those are S4/S9's separate, out-of-scope-here jobs "
            "(build_v0_hat.py, gap_test.py, neither written by this task)."
        ),
        "gas_frac_clean_threshold": GAS_FRAC_CLEAN_THRESHOLD,
        "event_cap": nproxy_out["event_cap"],
        "attrition": {
            "n_qualifying_events_real_pre_cap": nproxy_out["event_cap"]["n_qualifying_events_real"],
            "n_kept_after_cap": n_kept_after_cap,
            "n_with_real_n_proxy": n_has_n_proxy,
            "n_with_real_paid_proposer": n_has_paid_proposer,
            "n_in_full_panel_both_n_proxy_and_paid_proposer": n_full_panel,
            "n_in_clean_panel_full_panel_and_gas_frac_ge_0_10": n_clean_panel,
            "n_full_panel_dropped_by_gas_frac_filter": n_full_but_not_clean,
        },
        "admissibility_floors_context_only": admissibility,
        "n_proxy_distribution": {
            "over_all_kept_events_with_a_real_n_proxy": n_proxy_dist_all_kept,
            "over_full_panel": n_proxy_dist_full_panel,
            "over_clean_panel": n_proxy_dist_clean_panel,
        },
        "gas_frac_distribution_over_full_panel": gas_frac_dist_full_panel,
        "events": rows,
    }
    _write("mev_panel.json", out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = ap.parse_args()
    print("== build_paid_proposer (S6) ==")
    paid_out, nproxy_out = build(workers=args.workers)
    print("== combine -> results/mev_panel.json ==")
    panel = combine(paid_out, nproxy_out)
    a = panel["attrition"]
    print(f"kept after cap: {a['n_kept_after_cap']} / {a['n_qualifying_events_real_pre_cap']}")
    print(f"with real N_proxy: {a['n_with_real_n_proxy']}   with real Paid_proposer: {a['n_with_real_paid_proposer']}")
    print(f"full panel: {a['n_in_full_panel_both_n_proxy_and_paid_proposer']}")
    print(f"clean panel (gas_frac>=0.10): {a['n_in_clean_panel_full_panel_and_gas_frac_ge_0_10']}")
    d = panel["n_proxy_distribution"]["over_clean_panel"]
    if d:
        print(f"N_proxy distribution (clean panel): n={d['n']} min={d['min']} median={d['median']} mean={d['mean']:.2f} max={d['max']}")
    print(f"Wrote {RESULTS_DIR / 'paid_proposer_results.json'} and {RESULTS_DIR / 'mev_panel.json'}")


if __name__ == "__main__":
    main()
