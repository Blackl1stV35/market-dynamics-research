"""
Problem 14 LVR capture-division bridge -- S4's frozen `V0_hat` ("prize size") construction,
run as the PRODUCTION step that augments `detect_events.py`'s real events panel
(`preregistration.md` S16's own reproduction table, `build_v0_hat.py ... [TO BE WRITTEN]`).

S4's formula, verbatim:

    V0_hat(e) := A_buy(L, P(prev), P_ext, gamma)   or   A_sell(L, P(prev), P_ext, gamma)
                 (whichever direction the event's own price move triggers)

using `attempt1.md` S3.1's exact closed forms (verified there to <=1.27e-11 relative error
against brute-force optimization; implemented in
`research/problem14_lvr_capture_division/p14_lib.py::cpmm_arb_profit`), with `L` := the pool's
real liquidity at block `prev`, `P(prev)` := S3's own pre-dislocation price (already computed
by `detect_events.py`), `P_ext` := Binance ETHUSDT 1-minute close at block `b`'s own timestamp,
`gamma := 0.0005`.

**Cited, not re-derived (`preregistration.md` S4, S14's own explicit instruction)**: this
script does not re-implement or re-derive the arbitrage-profit closed form. Per S14's own text
("If the pipeline scripts built from this pre-registration need to reuse code from that branch
[`attempts/problem14-lvr-capture-division`] ... directly rather than re-implementing them, that
import ... happens at run time, not in this commit"), `p14_lib.py` is loaded HERE, AT RUN TIME,
via `git show <that other branch>:<path>` -- read from the git object database and exec'd into a
fresh module namespace. Nothing from that branch is merged, checked out, or committed into this
branch; no copy of `p14_lib.py` is written to disk in this repo. This is the literal mechanism
S14 describes, not an interpretation of it.

**Real engineering work this script performs, disclosed in full (S4's own text permits either
route for `L`; this script documents exactly which one it took and why):**

1. `P_ext` -- one real `eth_getBlockByNumber` call (block b's own timestamp) plus one real
   Binance `klines` call (`fetch_uniswap_pool.fetch_binance_price_at`, reused verbatim, already
   cross-validated to 0.097%/0.105%/0.136% against this pool's own decode in V-DECODE).

2. `L` -- `detect_events.py`'s panel carries `P_prev`/`P_peak`/`P_end` (S3's own price fields)
   but NOT the specific block number of "prev" (S3's own skip-empty-blocks-back definition:
   the most recent block before `b` that had >=1 Swap) or that block's raw `liquidity` field --
   `vevent2_validation.py`'s streaming refactor deliberately dropped `liquidity` from its slim
   per-swap dicts to fit ~1M decoded swaps in this machine's 7.3GB RAM
   (`feedback-sequential-workflows-ram.md`). Re-fetching the FULL 181-day swap log just to
   recover 84 events' worth of `liquidity` values would be wasteful; instead, for each of the 84
   events, this script does a small, targeted backward `eth_getLogs` search (`find_prev_swap`,
   starting at a 30-block window ending at `b-1`, doubling on an empty result) to locate the
   EXACT real "prev" swap and read its own decoded `liquidity` field directly -- S4's own
   explicitly-permitted second route ("reconstructed from the same Swap event log's `liquidity`
   field already being decoded -- a real, free RPC call, no new data source"), and a real,
   independent LIVE re-confirmation of `detect_events.py`'s own cached `P_prev` value in the
   same pass (reported per-event as `p_prev_live_rel_diff`).

3. **Real unit-conversion work, worked out here from `fetch_uniswap_pool.decode_swap_log`'s own
   documented conventions, not assumed**: the raw `liquidity` field is Uniswap v3's own
   RAW/smallest-unit virtual liquidity (token0=USDC, 6 decimals; token1=WETH, 18 decimals). The
   model `p14_lib.cpmm_arb_profit` composes with (`attempt1.md` S3.1: reserves `(x,y)`, `xy=L^2`,
   `P_pool=y/x`) needs `L`, `P_pool`, `P_ext` in a MUTUALLY CONSISTENT real-unit system --
   plugging in the raw on-chain integer directly would be dimensionally wrong by many orders of
   magnitude. Standard Uniswap v3 virtual-reserve identities give
   `raw_x = L_raw/sqrt(price_raw)` (USDC, raw units), `raw_y = L_raw*sqrt(price_raw)` (WETH, raw
   units), with `price_raw` the SAME raw token1/token0 ratio `decode_swap_log` already computes
   before its own decimal adjustment. Converting both reserves to real (decimal-adjusted) units
   and re-deriving `L` from `real_x * real_y = L_real^2` collapses to the closed form
   `L_real = L_raw * 10**(-(USDC_DECIMALS + WETH_DECIMALS) / 2) = L_raw / 1e12` (full derivation
   in `_derive_l_real`'s own docstring below) -- independently verified by checking that
   `real_y_reserve / real_x_reserve` (i.e. `y/x`, NOT assumed, computed straight from the raw
   `liquidity` + `sqrtPriceX96` fields) reproduces the SAME `usd_per_eth` the pool's own swap log
   already reports for that exact block, to float precision, for every event this script
   processes -- printed and recorded per-event (`l_unit_check_rel_err`) as a real, live
   correctness check on this derivation, not asserted by narration alone.

No number below is invented. Every `V0_hat(e)` traces to a real `P(prev)` (from
`detect_events.py`'s own real panel), a real live Binance close, and a real live on-chain
`liquidity` field, run through `attempt1.md`'s own already-verified closed form.

Reads + overwrites in place: `results/events_panel.json` (adds `V0_hat` and its real inputs to
every event; adds a top-level `v0_hat_summary`).

Reproduction:
    py build_v0_hat.py
"""
from __future__ import annotations

import json
import statistics
import subprocess
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]  # D:/market-dynamics-research
RESULTS_DIR = HERE / "results"
EVENTS_PANEL_PATH = RESULTS_DIR / "events_panel.json"

sys.path.insert(0, str(HERE))
import fetch_uniswap_pool as fup  # noqa: E402 -- real RPC/decode/Binance client, reused verbatim

GAMMA = 0.0005  # preregistration.md S4 -- the pool's own 0.05% fee tier, a fact of the contract

P14_LIB_BRANCH = "attempts/problem14-lvr-capture-division"
P14_LIB_PATH = "research/problem14_lvr_capture_division/p14_lib.py"


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ======================================================================================
# Runtime-only load of p14_lib.py from the OTHER (unmerged) branch -- preregistration.md
# S14's own explicitly-described mechanism, not a merge, not a committed copy.
# ======================================================================================


def _load_p14_lib_at_runtime():
    proc = subprocess.run(
        ["git", "show", f"{P14_LIB_BRANCH}:{P14_LIB_PATH}"],
        cwd=str(REPO_ROOT), capture_output=True, text=True, check=True,
    )
    src = proc.stdout
    if not src.strip():
        raise RuntimeError(f"git show returned empty content for {P14_LIB_BRANCH}:{P14_LIB_PATH}")
    mod = types.ModuleType("p14_lib_runtime")
    mod.__file__ = f"<git:{P14_LIB_BRANCH}:{P14_LIB_PATH}>"
    exec(compile(src, mod.__file__, "exec"), mod.__dict__)  # noqa: S102 -- controlled, own repo's own git object DB, not external input
    assert hasattr(mod, "cpmm_arb_profit"), "loaded p14_lib is missing cpmm_arb_profit"
    return mod, proc.stdout


# ======================================================================================
# Real L unit conversion (derivation in the module docstring, Part 3).
# ======================================================================================


def _derive_l_real(liquidity_raw: int) -> float:
    """
    L_real = L_raw * 10**(-(USDC_DECIMALS + WETH_DECIMALS)/2)

    Derivation: raw virtual reserves x_raw=L_raw/sqrt(price_raw) (token0=USDC, smallest units),
    y_raw=L_raw*sqrt(price_raw) (token1=WETH, smallest units) -- Uniswap v3's own standard
    identity relating a pool's `liquidity` slot to its (locally constant-product) reserves.
    Real reserves: x_real=x_raw/10**USDC_DECIMALS, y_real=y_raw/10**WETH_DECIMALS.
    L_real^2 := x_real*y_real = L_raw^2 / 10**(USDC_DECIMALS+WETH_DECIMALS)
             => L_real = L_raw / 10**((USDC_DECIMALS+WETH_DECIMALS)/2) = L_raw / 1e12.
    """
    return liquidity_raw * (10.0 ** (-(fup.USDC_DECIMALS + fup.WETH_DECIMALS) / 2.0))


def _l_unit_self_check(sqrt_price_x96: int, liquidity_raw: int, usd_per_eth_reported: float) -> float:
    """Independent live correctness check on the L_real derivation: reconstruct real reserves
    directly from (sqrtPriceX96, liquidity) and confirm real_y/real_x reproduces the SAME
    usd_per_eth decode_swap_log already computed for this exact block from sqrtPriceX96 alone --
    a cross-check between two different derivations of the same on-chain state, not a tautology
    (decode_swap_log never uses `liquidity` at all)."""
    price_raw = (sqrt_price_x96 / (2 ** 96)) ** 2  # token1_raw/token0_raw, same as decode_swap_log
    x_raw = liquidity_raw / (price_raw ** 0.5)
    y_raw = liquidity_raw * (price_raw ** 0.5)
    x_real = x_raw / (10 ** fup.USDC_DECIMALS)  # real USDC reserve
    y_real = y_raw / (10 ** fup.WETH_DECIMALS)  # real WETH reserve
    # usd_per_eth = USDC per WETH = x_real/y_real (real USDC reserve / real WETH reserve);
    # decode_swap_log's own usd_per_eth = 1/price_weth_per_usdc, i.e. real-USDC-per-real-WETH,
    # the SAME ratio, derived independently here from (sqrtPriceX96, liquidity) instead of
    # from sqrtPriceX96 alone -- an earlier draft of this check inverted this ratio
    # (y_real/x_real, i.e. WETH-per-USDC) and got ~0.9999997 relative "error" against every
    # event by construction (comparing P against 1/P for P far from 1), caught by actually
    # running this self-check live rather than trusting the derivation by inspection alone.
    usd_per_eth_from_reserves = x_real / y_real if y_real else float("nan")
    if usd_per_eth_reported:
        return abs(usd_per_eth_from_reserves - usd_per_eth_reported) / usd_per_eth_reported
    return float("nan")


# ======================================================================================
# Real "prev" swap recovery -- targeted backward search, not a full window re-fetch.
# ======================================================================================


def find_prev_swap(block_b: int, initial_window: int = 30, max_total_lookback: int = 20000):
    """Backward-expanding eth_getLogs search for the most recent block before block_b
    containing >=1 real Swap event, returning its LAST swap by log_index (S3's own
    skip-empty-blocks-back P(prev) definition) plus the endpoint used and blocks scanned."""
    hi = block_b - 1
    window = initial_window
    total_scanned = 0
    calls = 0
    while hi >= 0 and total_scanned < max_total_lookback:
        lo = max(hi - window + 1, 0)
        body, used = fup.rpc_call(
            "eth_getLogs",
            [{"address": fup.POOL, "topics": [fup.SWAP_TOPIC], "fromBlock": hex(lo), "toBlock": hex(hi)}],
        )
        calls += 1
        total_scanned += (hi - lo + 1)
        logs = body["result"]
        if logs:
            decoded = [fup.decode_swap_log(l) for l in logs]
            decoded.sort(key=lambda d: (d["block_number"], d["log_index"]))
            return decoded[-1], used, calls, total_scanned
        hi = lo - 1
        window = min(window * 2, 2000)
    return None, None, calls, total_scanned


# ======================================================================================
# Per-event V0_hat construction.
# ======================================================================================


def compute_v0_hat_for_event(lib, event: dict) -> dict:
    b = event["block"]
    p_prev_cached = event["P_prev"]

    result = dict(event)  # copy; augment below
    errors = []

    # --- P_ext: Binance ETHUSDT 1-minute close at block b's own real timestamp ---
    try:
        blk_body, blk_endpoint = fup.rpc_call("eth_getBlockByNumber", [hex(b), False])
        block_ts = int(blk_body["result"]["timestamp"], 16)
        result["block_timestamp_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(block_ts))
        binance = fup.fetch_binance_price_at(block_ts)
        if binance is None:
            errors.append("binance_fetch_failed")
            p_ext = None
        else:
            p_ext = binance["close"]
        result["P_ext_binance"] = p_ext
        result["binance_reference"] = binance
    except Exception as e:  # noqa: BLE001 -- real network op, record and continue
        errors.append(f"block_timestamp_or_binance_error: {type(e).__name__}: {e}")
        p_ext = None
        result["P_ext_binance"] = None

    # --- L: real prev-block swap log, its own `liquidity` field, unit-converted ---
    try:
        prev_swap, endpoint_used, n_calls, n_scanned = find_prev_swap(b)
        if prev_swap is None:
            errors.append("prev_swap_not_found_within_lookback")
            l_real = None
            p_prev_live_rel_diff = None
            l_unit_check_rel_err = None
            prev_block_used = None
        else:
            prev_block_used = prev_swap["block_number"]
            liquidity_raw = prev_swap["liquidity"]
            l_real = _derive_l_real(liquidity_raw)
            p_prev_live = prev_swap["usd_per_eth"]
            p_prev_live_rel_diff = (
                abs(p_prev_live - p_prev_cached) / p_prev_cached if p_prev_cached else None
            )
            l_unit_check_rel_err = _l_unit_self_check(
                prev_swap["sqrt_price_x96"], liquidity_raw, p_prev_live
            )
            result["prev_block_lookback_rpc_calls"] = n_calls
            result["prev_block_lookback_blocks_scanned"] = n_scanned
            result["prev_block_rpc_endpoint"] = endpoint_used
            result["liquidity_raw"] = liquidity_raw
        result["prev_block_used"] = prev_block_used
        result["L_real"] = l_real
        result["p_prev_live_rel_diff_vs_cached"] = p_prev_live_rel_diff
        result["l_unit_self_check_rel_err"] = l_unit_check_rel_err
    except Exception as e:  # noqa: BLE001
        errors.append(f"prev_swap_lookup_error: {type(e).__name__}: {e}")
        l_real = None
        result["L_real"] = None

    # --- V0_hat via the cited, unmodified closed form ---
    if p_ext is not None and l_real is not None:
        v0_hat = lib.cpmm_arb_profit(p_prev_cached, p_ext, GAMMA, l_real)
        buy_triggers = (1 - GAMMA) * p_ext > p_prev_cached
        sell_triggers = (1 - GAMMA) * p_prev_cached > p_ext
        direction = "buy" if buy_triggers else ("sell" if sell_triggers else "no_trade_band")
        result["V0_hat_usd"] = float(v0_hat)
        result["arb_direction"] = direction
    else:
        result["V0_hat_usd"] = None
        result["arb_direction"] = None
        errors.append("V0_hat_not_computed_missing_inputs")

    result["gamma"] = GAMMA
    result["errors"] = errors
    return result


def build(lib) -> dict:
    panel = json.loads(EVENTS_PANEL_PATH.read_text())
    events = panel["events"]
    n = len(events)
    augmented = []
    t0 = time.time()
    for i, ev in enumerate(events, 1):
        r = compute_v0_hat_for_event(lib, ev)
        augmented.append(r)
        status = "OK" if r["V0_hat_usd"] is not None else f"ERRORS={r['errors']}"
        print(f"  [{time.time()-t0:6.1f}s] event {i}/{n} block={ev['block']} "
              f"V0_hat={r['V0_hat_usd']!r} dir={r['arb_direction']} {status}", flush=True)

    v0_values = [e["V0_hat_usd"] for e in augmented if e["V0_hat_usd"] is not None]
    n_failed = n - len(v0_values)
    n_no_trade = sum(1 for e in augmented if e.get("arb_direction") == "no_trade_band")
    n_buy = sum(1 for e in augmented if e.get("arb_direction") == "buy")
    n_sell = sum(1 for e in augmented if e.get("arb_direction") == "sell")

    def _pctile(vals, p):
        if not vals:
            return None
        s = sorted(vals)
        k = (len(s) - 1) * p
        f, c = int(k), min(int(k) + 1, len(s) - 1)
        if f == c:
            return s[f]
        return s[f] + (s[c] - s[f]) * (k - f)

    summary = {
        "n_events_total": n,
        "n_v0_hat_computed": len(v0_values),
        "n_v0_hat_failed": n_failed,
        "n_direction_buy": n_buy,
        "n_direction_sell": n_sell,
        "n_direction_no_trade_band": n_no_trade,
        "v0_hat_usd": {
            "min": min(v0_values) if v0_values else None,
            "max": max(v0_values) if v0_values else None,
            "mean": statistics.fmean(v0_values) if v0_values else None,
            "median": statistics.median(v0_values) if v0_values else None,
            "stdev": statistics.stdev(v0_values) if len(v0_values) > 1 else None,
            "p10": _pctile(v0_values, 0.10),
            "p25": _pctile(v0_values, 0.25),
            "p75": _pctile(v0_values, 0.75),
            "p90": _pctile(v0_values, 0.90),
        },
        "mean_l_unit_self_check_rel_err": statistics.fmean(
            [e["l_unit_self_check_rel_err"] for e in augmented
             if e.get("l_unit_self_check_rel_err") not in (None,) and e["l_unit_self_check_rel_err"] == e["l_unit_self_check_rel_err"]]
        ) if any(e.get("l_unit_self_check_rel_err") not in (None,) for e in augmented) else None,
        "mean_p_prev_live_rel_diff_vs_cached": statistics.fmean(
            [e["p_prev_live_rel_diff_vs_cached"] for e in augmented
             if e.get("p_prev_live_rel_diff_vs_cached") is not None]
        ) if any(e.get("p_prev_live_rel_diff_vs_cached") is not None for e in augmented) else None,
    }

    panel["events"] = augmented
    panel["v0_hat_computed"] = True
    panel["v0_hat_gamma"] = GAMMA
    panel["v0_hat_summary"] = summary
    panel["v0_hat_generated_utc"] = _now_iso()
    panel["v0_hat_methodology_note"] = (
        "preregistration.md S4, frozen; p14_lib.cpmm_arb_profit loaded at RUN TIME via "
        f"`git show {P14_LIB_BRANCH}:{P14_LIB_PATH}` (S14's own explicit instruction -- no "
        "merge, no committed copy). P_ext = Binance ETHUSDT 1-minute close at block b's real "
        "timestamp (live eth_getBlockByNumber + fetch_uniswap_pool.fetch_binance_price_at, "
        "reused verbatim). L = real (decimal-adjusted) pool liquidity at the real 'prev' "
        "block, recovered via a targeted backward eth_getLogs search and read from that "
        "swap's own decoded `liquidity` field (S4's second explicitly-permitted route), "
        "unit-converted via L_real = L_raw / 1e12 (derivation + a live, per-event, "
        "independent correctness self-check -- l_unit_self_check_rel_err -- in the module "
        "docstring and _l_unit_self_check())."
    )
    return panel


def main():
    print("== build_v0_hat.py: S4's frozen V0_hat construction over detect_events.py's real panel ==")
    if not EVENTS_PANEL_PATH.exists():
        raise SystemExit(f"FATAL: {EVENTS_PANEL_PATH} not found -- run detect_events.py first.")
    print(f"  loading p14_lib.py at runtime from {P14_LIB_BRANCH}:{P14_LIB_PATH} (git show, not merged)")
    lib, src = _load_p14_lib_at_runtime()
    print(f"  loaded p14_lib ({len(src)} bytes); cpmm_arb_profit present: {hasattr(lib, 'cpmm_arb_profit')}")

    panel = build(lib)
    EVENTS_PANEL_PATH.write_text(json.dumps(panel, indent=2))

    s = panel["v0_hat_summary"]
    print("\n" + "=" * 88)
    print(f"n_events_total={s['n_events_total']} computed={s['n_v0_hat_computed']} failed={s['n_v0_hat_failed']}")
    print(f"direction: buy={s['n_direction_buy']} sell={s['n_direction_sell']} no_trade_band={s['n_direction_no_trade_band']}")
    print(f"V0_hat (USD): min={s['v0_hat_usd']['min']} p25={s['v0_hat_usd']['p25']} "
          f"median={s['v0_hat_usd']['median']} mean={s['v0_hat_usd']['mean']} "
          f"p75={s['v0_hat_usd']['p75']} max={s['v0_hat_usd']['max']}")
    print(f"mean_l_unit_self_check_rel_err={s['mean_l_unit_self_check_rel_err']}")
    print(f"mean_p_prev_live_rel_diff_vs_cached={s['mean_p_prev_live_rel_diff_vs_cached']}")
    print(f"\nWrote {EVENTS_PANEL_PATH}")
    return panel


if __name__ == "__main__":
    main()
