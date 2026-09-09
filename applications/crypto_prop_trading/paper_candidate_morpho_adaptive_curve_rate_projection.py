#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: Forward-Projected Adaptive-Curve Lending-Rate Allocation
(Morpho Blue AdaptiveCurveIRM vs Aave v3 vs Compound v3, Ethereum mainnet, USDC book + WETH book).

Source
------
* Boneh (2024), "Adaptive Money Market Interest Rate Strategy Utilizing Control Theory",
  arXiv:2407.10426 -- the PID / path-dependent rate-design lineage.
* The implementable closed form is Morpho's deployed AdaptiveCurveIrm
  (0x870aC11D48B15DB9a138Cf899d20F13F79Ba00BC).  Its constants and update law are NOT taken from
  memory: the script loads the Sourcify exact-match verified source (data/morpho_blue/irm_sourcify.json,
  fetched keylessly from sourcify.dev) and asserts every constant it uses against that source text,
  and independently re-derives the constants from real on-chain BorrowRateUpdate events (bug check E).

Mechanism (from the verified source)
------------------------------------
  u        = totalBorrowAssets / totalSupplyAssets
  err(u)   = (u - 0.9) / 0.1   if u > 0.9   else  (u - 0.9) / 0.9         (in [-1, 1])
  rateAtTarget(t+dt) = clamp( rateAtTarget(t) * exp(ADJUSTMENT_SPEED * err * dt), MIN, MAX )
  borrowRate = rateAtTarget * ((C-1)*err + 1)   for err >= 0,   rateAtTarget * ((1-1/C)*err + 1)  for err < 0
  lender's supply rate = borrowRate * u * (1 - fee)      (fee shares are minted to the fee recipient)
  with C = CURVE_STEEPNESS = 4, ADJUSTMENT_SPEED = 50/yr, TARGET = 0.9, INITIAL = 4%/yr,
  MIN = 0.1%/yr, MAX = 200%/yr (all stored as per-second WAD integers on chain).
  The IRM state (rateAtTarget) and the Morpho market state are only written on interactions, so
  market()/rateAtTarget() at a block return the state AS OF market.lastUpdate.  This script accrues
  both forward to the queried block's timestamp with an exact integer re-implementation of
  Morpho._accrueInterest + AdaptiveCurveIrm._borrowRate + ExpLib.wExp (2nd-order, as deployed), and
  proves the re-implementation reproduces real BorrowRateUpdate events bit-for-bit (bug check B).

Pre-registered trading rule (nothing tuned on the data)
-------------------------------------------------------
  Once per day at the 23:00 UTC block, using ONLY chain state as of that block, for each venue v in
  the fixed venue set compute the H-day-ahead PATH-AVERAGE projected supply APY holding utilization
  fixed:  (1/H) * int_0^H curve(clamp(rAT * exp(speed*err*t)), err) * u * (1-fee) dt   for Morpho
  markets (closed form, clamp applied INSIDE the projection), and the current instantaneous supply
  APR for Aave / Compound (no path dependence there).  Hold the whole book in one venue; move to
  venue Y iff proj_Y - proj_current > rotation gas (USD, day-t information) / C * 365 / H * 100 pp.
  H in {3, 5, 7, 14}; the HEADLINE uses H chosen WALK-FORWARD: on day d, H_d = argmax over H of the
  cumulative net P&L of the fixed-H strategy through day d-1 (expanding window; H=7 until 60 days of
  history exist).  Fixed-H results are reported as sensitivity, never as the headline.
  Two independent books (USDC-denominated venues; WETH-denominated venues); headline series =
  equal-weight of the two books' daily excess (each book also gated on its own).

Mandatory benchmarks (the graded series is the EXCESS over benchmark ii)
------------------------------------------------------------------------
  (i)   always park in the single ex-post best static venue (diagnostic only, chosen with hindsight)
  (ii)  the already-CONFIRMED reactive rule: trailing-7-day mean of the instantaneous supply APY,
        rotate when best - current > gas / C * 365 / 30 * 100 pp  (K=7, H_MIN=30 exactly as in
        paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py), generalised from 2 venues
        to the same N-venue set, same costs, same decision timing.
  (iii) Morpho buy-and-hold: the largest Morpho market at the selection date, held throughout.
  GRADED SERIES (headline):  C * (net return of projection-WF rule - net return of rule ii), daily.
  CONFIRMED-eligible only if this excess-over-(ii) series clears gate 4 AND the fluke check.

Venue selection (cherry-pick guard)
-----------------------------------
  All Morpho markets are enumerated from CreateMarket logs.  At the selection date (the first
  month-start on/after 2024-02-01 at which >= N_USDC AdaptiveCurve USDC markets hold >= 1M USDC and
  >= N_WETH WETH markets hold >= 300 WETH, checked with archive market() calls) the top N_USDC USDC
  and top N_WETH WETH markets BY SUPPLY AT THAT DATE are fixed for the whole sample; plus Aave v3
  USDC/WETH and Compound v3 USDC/WETH.  Nothing about the END of the sample enters the selection.

Cost model (HFM_COST_SCENARIOS pattern: optimistic / typical / pessimistic, all disclosed)
-----------------------------------------------------------------------------------------
  * Gas units: REAL gasUsed from REAL receipts of REAL direct calls.  Morpho supply()/withdraw()
    units are measured FRESH here (Supply/Withdraw logs -> tx.to == Morpho and selector match ->
    receipt.gasUsed), as are Aave WETH and Comet-WETH units; Aave USDC / Comet USDC / USDC approve
    units are REUSED from the confirmed rotation script's measured-receipt CSV
    (data/defi_lending/gas_units_measured_receipts.csv).
  * Gas price: real baseFeePerGas at the ~23:00 UTC block each day (cache seeded from the confirmed
    script's data/defi_lending/eth_basefee_daily_2300utc.csv, re-sampled where that cache holds a
    chain-head placeholder) plus a scenario tip.  ETH price: real Binance ETHUSDT 23:00 UTC open.
  * Protocol fees: none on deposit/withdraw at any of the three protocols.  Morpho market fee and
    the Aave/Compound reserve factors are already netted inside the SUPPLY-side accrual used here
    (share-price / index growth), so no protocol margin is charged again (fee sign check D).
  * Self-impact: a deposit of C into a Morpho market of supply S moves u to B/(S+C); the first-order
    instantaneous haircut [curve(rAT,err(u'))u'] / [curve(rAT,err(u))u] is applied to the held Morpho
    market's realised return AND every candidate's projection/trailing signal, in ALL scenarios (it is
    the contract's deterministic response, not a pessimism knob; it also neutralises the two selected
    markets that shrink to a few tokens of supply late in the sample).  Aave / Compound get the
    confirmed script's (L/(L+C))^gamma haircut in the pessimistic arm only.
  * A venue can only be LEFT when its available liquidity (S - B) at the decision block >= C
    (Morpho withdrawals revert otherwise) -- applied to every strategy identically.

Realised accrual (the crux -- exact, flow-independent)
------------------------------------------------------
  Daily realised lender return = growth of the venue's supply share price between consecutive
  23:00 UTC blocks: Morpho (totalSupplyAssets+1)/(totalSupplyShares+1e6) after exact accrual to the
  block; Aave getReserveNormalizedIncome (already accrued to the block); Compound baseSupplyIndex
  accrued forward with Comet's own linear accrual.  No APY-snapshot proxy is used for grading.

Rigor gate (identical to the FX project's)
------------------------------------------
  1 strictly causal (state at the period-start block; synthetic-injection + peek/lag checks);
  2 full span, real costs; 3 OOS by CALENDAR QUARTER (span Feb-2024..Sep-2026 = ~31 months = 3
  partial/complete calendar years -- quarters give ~11 OOS buckets, years only 3; both reported);
  4 95% moving-block bootstrap CI on annualised Sharpe and PF of the graded series, CONFIRMED-eligible
  only if PF CI low > 1 and Sharpe CI low > 0;  5 fluke: drop the best QUARTER (and, secondarily,
  the best YEAR), gate 4 must still hold;  6 explicit bug-class checks A-I at the end of the log.

Reused vs built fresh
---------------------
  * COPIED (with attribution, not imported -- that module runs exchange-specific top-level setup and
    points at a non-archive RPC): block_at/header/set_head, sample_basefees, eth_price_2300utc,
    sharpe_pf / block_bootstrap / gate4 / summarise / fluke scaffolding from
    paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py; the by-period logic is
    generalised to quarters.  Its measured Aave/Comet/approve USDC gas-unit CSV is reused as data.
  * Nothing from applications/problem7_statarb_* applies (Binance fee machinery / token-price pairs).
  * Everything Morpho-specific (event enumeration, exact accrual, projection, cross-checks, gas
    measurement, N-venue engine, walk-forward H) is built fresh here.

Usage:  python paper_candidate_morpho_adaptive_curve_rate_projection.py [--refresh-panel]
        [--refresh-units] [--refresh-basefee] [--quick]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "morpho_blue"
DEFI = ROOT / "data" / "defi_lending"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_morpho_adaptive_curve_projection"
DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "morpho_adaptive_curve_projection_log.txt"
RES_PATH = OUT / "morpho_adaptive_curve_projection_results.json"

CREATE_JSON = DATA / "create_market_events.json"
IRM_SRC_JSON = DATA / "irm_sourcify.json"
MORPHO_SRC_JSON = DATA / "morpho_sourcify.json"
UNIVERSE_JSON = DATA / "universe_selection.json"
PANEL_CSV = DATA / "daily_panel_raw.csv"
BASEFEE_CSV = DATA / "eth_basefee_daily_2300utc_morpho.csv"
SIBLING_BASEFEE_CSV = DEFI / "eth_basefee_daily_2300utc.csv"
SIBLING_UNITS_CSV = DEFI / "gas_units_measured_receipts.csv"
UNITS_CSV = DATA / "gas_units_measured_receipts_morpho_weth.csv"
UNITS_RANGES_JSON = DATA / "gas_units_scanned_ranges_morpho_weth.json"
XCHECK_JSON = DATA / "event_replication_crosscheck.json"
ETH_1H = ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_spot_1h.csv"
ETH_GAP = DEFI / "ETHUSDT_spot_1d_gap_2026-07-25_to_2026-09-07.csv"

# --------------------------------------------------------------------------- chain constants
RPC = "https://rpc.mevblocker.io"          # free, keyless ARCHIVE eth_call + eth_getLogs (verified 2026-09-08)
MORPHO = "0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb".lower()
IRM = "0x870aC11D48B15DB9a138Cf899d20F13F79Ba00BC".lower()
AAVE_POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2".lower()
COMET = {"USDC": "0xc3d688B66703497DAA19211EEdff47f25384cdc3".lower(),
         "WETH": "0xA17581A9E3356d9A858b789D68B4d866e593aE94".lower()}
TOKEN = {"USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48".lower(),
         "WETH": "0xC02aaa39b223FE8D0A0e5C4F27eAD9083C756Cc2".lower()}
DECIMALS = {"USDC": 6, "WETH": 18}
MORPHO_DEPLOY_BLOCK = 18883124
WAD = 10**18
RAY = 10**27
SPY = 31_536_000                              # seconds per year (365 days) -- used by the contract constants
# contract constants as deployed (per-second WAD integers); asserted against the verified source in main()
CURVE_STEEPNESS = 4 * WAD
ADJUSTMENT_SPEED = (50 * WAD) // SPY
TARGET_UTILIZATION = 9 * 10**17
INITIAL_RATE_AT_TARGET = (4 * 10**16) // SPY
MIN_RATE_AT_TARGET = (10**15) // SPY
MAX_RATE_AT_TARGET = (2 * WAD) // SPY
LN_2_INT = 693147180559945309
LN_WEI_INT = -41446531673892822312
WEXP_UPPER_BOUND = 93859467695000404319
WEXP_UPPER_VALUE = 57716089161558943949701069502944508345128422502756744429568
VIRTUAL_SHARES = 10**6
VIRTUAL_ASSETS = 1
COMET_BASE_INDEX_SCALE = 10**15

TOPIC_BORROW_RATE_UPDATE = "0x7120161a7b3d31251e01294ab351ef15a41b91659a36032e4641bb89b121e321"
TOPIC_CREATE_MARKET = "0xac4b2400f169220b0c0afdde7a0b32e775ba727ea1cb30b35f935cdaab8683ac"
TOPIC_MORPHO_SUPPLY = "0xedf8870433c83823eb071d3df1caa8d008f12f6440918c20d75a3602cda30fe0"
TOPIC_MORPHO_WITHDRAW = "0xa56fc0ad5702ec05ce63666221f796fb62437c32db1aa1aa075fc6484cf58fbf"
SEL = {  # keccak256(signature)[:4] -- computed with pycryptodome in the probe step, verified live
    "market": "0x5c60e39a", "idToMarketParams": "0x2c3c9157", "rateAtTarget": "0x01977b57",
    "totalsBasic": "0xb9f0baf7", "getUtilization": "0x7eb71131", "getSupplyRate": "0xd955759d",
    "getReserveData": "0x35ea6a75", "getReserveNormalizedIncome": "0xd15e0053",
    "totalSupply": "0x18160ddd",
    "morpho_supply": "0xa99aad89", "morpho_withdraw": "0x5c2bea49",
    "aave_supply": "0x617ba037", "aave_withdraw": "0x69328dec",
    "comet_supply": "0xf2b9fdb8", "comet_withdraw": "0xf3fef3a3",
}

# --------------------------------------------------------------------------- PRE-REGISTRATION
N_USDC = 3                  # Morpho USDC markets kept (top-N by supply at the selection date)
N_WETH = 2                  # Morpho WETH markets kept
MIN_SUPPLY_SEL = {"USDC": 1_000_000.0, "WETH": 300.0}   # existence threshold for the selection date
H_SET = (3, 5, 7, 14)       # projection horizons (days), walk-forward chosen; H=7 until WF_MIN_DAYS
WF_MIN_DAYS = 60
H_DEFAULT = 7
K_MEAN = 7                  # benchmark (ii): trailing-mean window (confirmed candidate's K_MEAN)
H_MIN_DAYS_REACTIVE = 30    # benchmark (ii): gas amortisation horizon (confirmed candidate's H_MIN_DAYS)
DECISION_LAG = 0            # decide for period d with state at the block that STARTS period d
GAS_SAMPLE_HOUR_UTC = 23
PANEL_START = "2024-02-01"  # first sampled day (IRM events begin Feb-2024; markets created Jan-2024)
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_SENS = (10, 60)
BOOT_CHUNK = 500
SEED = 20260908
UNITS_MIN_PER_YEAR = 5
UNITS_MAX_PER_KEY = 100
UNITS_SCAN_RANGES = tuple((d, 10_000) for d in ("2024-06-15", "2024-09-15", "2024-12-15", "2025-03-15", "2025-06-15",
                                                 "2025-09-15", "2025-12-15", "2026-03-15", "2026-06-15", "2026-09-06"))
XCHECK_N_EVENTS = 60        # real events replicated bit-for-bit per tracked market (bug check B)

COST_SCENARIOS = {
    # units_q: quantile of measured gasUsed; basefee: "day" | "p90_30d"; tip_gwei; capital (USD);
    # morpho_impact: mechanistic u -> B/(S+C) haircut -- ON in EVERY scenario: it is the contract's own
    #   deterministic response to a deposit, not a pessimism assumption (and two selected markets shrink
    #   to a few tokens of supply during the sample, where a no-impact model would book an 800% APR on a
    #   $3 market); gamma: Aave/Compound (L/(L+C))^gamma haircut (pessimistic only, as in the confirmed script)
    "optimistic":  dict(units_q=0.25, basefee="day",     tip_gwei=0.0, capital=1_000_000.0, morpho_impact=True, gamma=0.0),
    "typical":     dict(units_q=0.50, basefee="day",     tip_gwei=1.0, capital=250_000.0,   morpho_impact=True, gamma=0.0),
    "pessimistic": dict(units_q=0.75, basefee="p90_30d", tip_gwei=2.0, capital=50_000.0,    morpho_impact=True, gamma=2.0),
}
HEADLINE_SCENARIO = "typical"

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# --------------------------------------------------------------------------- RPC helpers (mevblocker)
_sess = requests.Session()
_lock = threading.Lock()
_last = [0.0]
RPC_MAX_RPS = 6.0


def _throttle():
    with _lock:
        now = time.time()
        w = _last[0] + 1.0 / RPC_MAX_RPS - now
        if w > 0:
            time.sleep(w)
        _last[0] = time.time()


def _post(payload, retries: int = 10):
    last = None
    for i in range(retries):
        _throttle()
        try:
            r = _sess.post(RPC, json=payload, timeout=180)
            j = r.json()
            return j
        except Exception as e:  # noqa: BLE001
            last = repr(e)
        time.sleep(min(2.0 * (i + 1), 20))
    raise RuntimeError(f"rpc post failed: {last}")


def rpc(method: str, params: list, retries: int = 10):
    last = None
    for i in range(retries):
        j = _post({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, retries=3)
        if isinstance(j, dict) and "result" in j and j["result"] is not None:
            return j["result"]
        last = j.get("error", j) if isinstance(j, dict) else j
        time.sleep(min(2.0 * (i + 1), 20))
    raise RuntimeError(f"rpc {method} {str(params)[:120]} failed: {last}")


def rpc_batch(calls: list[tuple[str, list]], chunk: int = 100) -> list:
    """Batched JSON-RPC; returns results in order (None for an individual failure after retries)."""
    out = [None] * len(calls)
    for c0 in range(0, len(calls), chunk):
        sub = calls[c0:c0 + chunk]
        payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(sub)]
        for attempt in range(8):
            j = _post(payload, retries=3)
            if isinstance(j, list) and len(j) == len(sub):
                ok = True
                for item in j:
                    i = item.get("id")
                    if i is None or "result" not in item or item["result"] is None:
                        ok = False
                        continue
                    out[c0 + i] = item["result"]
                if ok:
                    break
            time.sleep(min(2.0 * (attempt + 1), 20))
        # per-item fallback for anything still missing
        for i in range(len(sub)):
            if out[c0 + i] is None:
                try:
                    out[c0 + i] = rpc(sub[i][0], sub[i][1], retries=4)
                except Exception:  # noqa: BLE001
                    out[c0 + i] = None
    return out


def get_logs(address: str, fb: int, tb: int, topics: list, chunk: int = 10_000) -> list:
    res = []
    b = fb
    while b <= tb:
        e = min(b + chunk - 1, tb)
        r = None
        for attempt in range(8):
            j = _post({"jsonrpc": "2.0", "id": 1, "method": "eth_getLogs",
                       "params": [{"address": address, "fromBlock": hex(b), "toBlock": hex(e), "topics": topics}]}, retries=3)
            if isinstance(j, dict) and isinstance(j.get("result"), list):
                r = j["result"]
                break
            time.sleep(min(2.0 * (attempt + 1), 20))
        if r is None:
            raise RuntimeError(f"getLogs {address} {b}-{e} failed")
        res.extend(r)
        b = e + 1
    return res


def header(bn: int) -> tuple[int, int, float]:
    r = rpc("eth_getBlockByNumber", [hex(bn), False])
    return bn, int(r["timestamp"], 16), int(r["baseFeePerGas"], 16) / 1e9


_HEAD = [None]


def set_head():
    latest = int(rpc("eth_blockNumber", []), 16)
    h = header(latest)
    _HEAD[0] = (h[0], h[1])
    return (h[0], h[1])


def block_at(ts_target: int, anchor: tuple[int, int], max_iter: int = 8) -> tuple[int, int, float]:
    """COPIED (attribution: paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.block_at).
    First block within ~2 min of ts_target by iterative correction from an anchor."""
    b0, t0 = anchor
    head_b, head_t = _HEAD[0] if _HEAD[0] else (None, None)
    if head_t is not None and ts_target >= head_t - 12:
        return header(head_b)
    b = max(b0 + int((ts_target - t0) / 12.05), 1)
    if head_b is not None:
        b = min(b, head_b)
    bn, ts, fee = header(b)
    for _ in range(max_iter):
        diff = ts_target - ts
        if -60 <= diff < 120:
            break
        step = int(round(diff / 12.0)) or (1 if diff > 0 else -1)
        b = max(bn + step, 1)
        if head_b is not None:
            b = min(b, head_b)
        if b == bn:
            break
        bn, ts, fee = header(b)
    return bn, ts, fee


# --------------------------------------------------------------------------- ABI helpers
def words(hexdata: str) -> list[int]:
    h = hexdata[2:] if hexdata.startswith("0x") else hexdata
    return [int(h[i:i + 64], 16) for i in range(0, len(h) - len(h) % 64, 64)]


def pad32(x) -> str:
    if isinstance(x, str):
        return x[2:].lower().rjust(64, "0")
    return format(int(x), "064x")


def call(to: str, data: str, block: int | str):
    return ("eth_call", [{"to": to, "data": data}, hex(block) if isinstance(block, int) else block])


# --------------------------------------------------------------------------- exact contract math
def tdiv(a: int, b: int) -> int:
    """Solidity int256 division: truncation toward zero."""
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def w_exp(x: int) -> int:
    """ExpLib.wExp exactly as deployed (2nd-order Taylor on the remainder, base-2 decomposition)."""
    if x < LN_WEI_INT:
        return 0
    if x >= WEXP_UPPER_BOUND:
        return WEXP_UPPER_VALUE
    adj = -(LN_2_INT // 2) if x < 0 else (LN_2_INT // 2)
    q = tdiv(x + adj, LN_2_INT)
    r = x - q * LN_2_INT
    exp_r = WAD + r + tdiv(tdiv(r * r, WAD), 2)
    return exp_r << q if q >= 0 else exp_r >> (-q)


def bound(x: int, lo: int, hi: int) -> int:
    return max(min(x, hi), lo)


def irm_err(total_supply: int, total_borrow: int) -> int:
    util = (total_borrow * WAD) // total_supply if total_supply > 0 else 0
    norm = WAD - TARGET_UTILIZATION if util > TARGET_UTILIZATION else TARGET_UTILIZATION
    return tdiv((util - TARGET_UTILIZATION) * WAD, norm)


def irm_curve(rate_at_target: int, err: int) -> int:
    coeff = (WAD - tdiv(WAD * WAD, CURVE_STEEPNESS)) if err < 0 else (CURVE_STEEPNESS - WAD)
    return tdiv((tdiv(coeff * err, WAD) + WAD) * rate_at_target, WAD)


def irm_new_rate_at_target(start: int, linear_adaptation: int) -> int:
    return bound(tdiv(start * w_exp(linear_adaptation), WAD), MIN_RATE_AT_TARGET, MAX_RATE_AT_TARGET)


def irm_borrow_rate(total_supply: int, total_borrow: int, last_update: int, start_rat: int, ts: int) -> tuple[int, int]:
    """AdaptiveCurveIrm._borrowRate: returns (avgBorrowRate per-second WAD, endRateAtTarget)."""
    err = irm_err(total_supply, total_borrow)
    if start_rat == 0:
        avg = end = INITIAL_RATE_AT_TARGET
    else:
        speed = tdiv(ADJUSTMENT_SPEED * err, WAD)
        elapsed = ts - last_update
        lin = speed * elapsed
        if lin == 0:
            avg = end = start_rat
        else:
            end = irm_new_rate_at_target(start_rat, lin)
            mid = irm_new_rate_at_target(start_rat, tdiv(lin, 2))
            avg = (start_rat + end + 2 * mid) // 4
    return irm_curve(avg, err), end


def w_taylor_compounded(x: int, n: int) -> int:
    first = x * n
    second = (first * first) // (2 * WAD)
    third = (second * first) // (3 * WAD)
    return first + second + third


def morpho_accrue(S: int, Sh: int, B: int, Bsh: int, last_update: int, fee: int, start_rat: int, ts: int) -> dict:
    """Morpho._accrueInterest + IRM update, exactly, from stored state to timestamp ts."""
    elapsed = ts - last_update
    if elapsed <= 0 or last_update == 0:
        return dict(S=S, Sh=Sh, B=B, Bsh=Bsh, rat=start_rat, borrow_rate=None, interest=0, fee_shares=0)
    br, end_rat = irm_borrow_rate(S, B, last_update, start_rat, ts)
    interest = (B * w_taylor_compounded(br, elapsed)) // WAD
    B2 = B + interest
    S2 = S + interest
    fee_shares = 0
    Sh2 = Sh
    if fee != 0:
        fee_amount = (interest * fee) // WAD
        fee_shares = (fee_amount * (Sh + VIRTUAL_SHARES)) // ((S2 - fee_amount) + VIRTUAL_ASSETS)
        Sh2 = Sh + fee_shares
    return dict(S=S2, Sh=Sh2, B=B2, Bsh=Bsh, rat=end_rat, borrow_rate=br, interest=interest, fee_shares=fee_shares)


def rat_to_apr(x: int | float) -> float:
    """per-second WAD -> APR fraction (bug check A: the x31536000 scaling is done in exactly ONE place)."""
    return float(x) * SPY / WAD


# --------------------------------------------------------------------------- forward projection
SPEED_YR = 50.0
C_STEEP = 4.0
RAT_MIN_YR = 0.001
RAT_MAX_YR = 2.0


def err_of_u(u: float) -> float:
    return (u - 0.9) / 0.1 if u > 0.9 else (u - 0.9) / 0.9


def curve_mult(err: float) -> float:
    return (1.0 - 1.0 / C_STEEP) * err + 1.0 if err < 0 else (C_STEEP - 1.0) * err + 1.0


def projected_mean_supply_apr(rat_yr: float, u: float, fee: float, H_days: float) -> float:
    """Path-average over the next H days of curve(clamp(rat*exp(speed*err*t)), err) * u * (1-fee),
    holding utilisation fixed.  The clamp is applied INSIDE the path (piecewise closed form):
    rat(t) = rat0 * exp(k t) until it hits the bound at t*, constant afterwards."""
    if not np.isfinite(rat_yr) or not np.isfinite(u) or H_days <= 0:
        return np.nan
    rat0 = min(max(rat_yr, RAT_MIN_YR), RAT_MAX_YR)
    err = err_of_u(u)
    k = SPEED_YR * err                      # per year
    T = H_days / 365.0
    if abs(k) < 1e-12:
        mean_rat = rat0
    else:
        bnd = RAT_MAX_YR if k > 0 else RAT_MIN_YR
        t_star = math.log(bnd / rat0) / k   # >= 0 when rat0 within bounds
        t_star = max(0.0, t_star)
        if t_star >= T:
            integ = rat0 / k * (math.exp(k * T) - 1.0)
        else:
            integ = rat0 / k * (math.exp(k * t_star) - 1.0) + bnd * (T - t_star)
        mean_rat = integ / T
    return mean_rat * curve_mult(err) * u * (1.0 - fee)


def projected_mean_supply_apr_bruteforce(rat_yr: float, u: float, fee: float, H_days: float, dt_s: int = 60) -> float:
    """Brute-force check of the closed form: step the exact update law with the clamp at each step."""
    err = err_of_u(u)
    rat = min(max(rat_yr, RAT_MIN_YR), RAT_MAX_YR)
    n = int(H_days * 86400 // dt_s)
    acc = 0.0
    k = SPEED_YR * err / SPY
    for _ in range(n):
        acc += rat
        rat = min(max(rat * math.exp(k * dt_s), RAT_MIN_YR), RAT_MAX_YR)
    return acc / n * curve_mult(err) * u * (1.0 - fee)


# --------------------------------------------------------------------------- data: markets
def enumerate_markets() -> list[dict]:
    if CREATE_JSON.exists():
        return json.loads(CREATE_JSON.read_text())
    head = int(rpc("eth_blockNumber", []), 16)
    log(f"  enumerating CreateMarket logs {MORPHO_DEPLOY_BLOCK}..{head} via {RPC} ...")
    rows = []
    for L in get_logs(MORPHO, MORPHO_DEPLOY_BLOCK, head, [TOPIC_CREATE_MARKET], chunk=10_000):
        w = words(L["data"])
        rows.append(dict(id=L["topics"][1], block=int(L["blockNumber"], 16), ts=int(L.get("blockTimestamp", "0x0"), 16),
                         loanToken="0x" + format(w[0], "040x"), collateralToken="0x" + format(w[1], "040x"),
                         oracle="0x" + format(w[2], "040x"), irm="0x" + format(w[3], "040x"), lltv=w[4]))
    CREATE_JSON.write_text(json.dumps(rows))
    return rows


def token_symbol_cache() -> dict:
    p = DATA / "token_symbols.json"
    return json.loads(p.read_text()) if p.exists() else {}


def token_symbol(addr: str, cache: dict) -> str:
    a = addr.lower()
    if a in cache:
        return cache[a]
    try:
        r = rpc("eth_call", [{"to": a, "data": "0x95d89b41"}, "latest"])  # symbol()
        w = words(r)
        if len(w) >= 2:
            n = w[1]
            raw = bytes.fromhex(r[2 + 128:2 + 128 + 2 * n])
            sym = raw.decode("utf-8", "ignore")
        else:  # bytes32 symbol (MKR-style)
            sym = bytes.fromhex(r[2:66]).rstrip(b"\x00").decode("utf-8", "ignore")
    except Exception:  # noqa: BLE001
        sym = a[:10]
    cache[a] = sym
    (DATA / "token_symbols.json").write_text(json.dumps(cache))
    return sym


def select_universe(markets: list[dict], grid: pd.DataFrame) -> dict:
    """Fixed venue set chosen at the selection date (start of sample), by supply at that date."""
    if UNIVERSE_JSON.exists():
        return json.loads(UNIVERSE_JSON.read_text())
    cand = [m for m in markets if m["irm"] == IRM and m["loanToken"] in (TOKEN["USDC"], TOKEN["WETH"])]
    month_starts = [d for d in grid.index if d.day == 1 and d >= pd.Timestamp(PANEL_START, tz="UTC")]
    syms = token_symbol_cache()
    chosen = None
    for d in month_starts:
        blk = int(grid.loc[d, "block"])
        alive = [m for m in cand if m["block"] <= blk]
        res = rpc_batch([call(MORPHO, SEL["market"] + m["id"][2:], blk) for m in alive])
        rows = []
        for m, r in zip(alive, res):
            if r is None:
                continue
            w = words(r)
            tok = "USDC" if m["loanToken"] == TOKEN["USDC"] else "WETH"
            rows.append(dict(m, token=tok, supply=w[0] / 10 ** DECIMALS[tok], borrow=w[2] / 10 ** DECIMALS[tok],
                             fee=w[5] / WAD, last_update=w[4]))
        ok_u = sorted([r for r in rows if r["token"] == "USDC" and r["supply"] >= MIN_SUPPLY_SEL["USDC"]],
                      key=lambda r: -r["supply"])
        ok_w = sorted([r for r in rows if r["token"] == "WETH" and r["supply"] >= MIN_SUPPLY_SEL["WETH"]],
                      key=lambda r: -r["supply"])
        log(f"  selection scan {d.date()} block {blk}: {len(alive)} candidate markets alive, "
            f"USDC >= {MIN_SUPPLY_SEL['USDC']:,.0f}: {len(ok_u)}, WETH >= {MIN_SUPPLY_SEL['WETH']:,.0f}: {len(ok_w)}")
        if len(ok_u) >= N_USDC and len(ok_w) >= N_WETH:
            chosen = dict(selection_date=str(d.date()), selection_block=blk,
                          usdc=ok_u[:N_USDC], weth=ok_w[:N_WETH],
                          all_usdc_at_selection=ok_u, all_weth_at_selection=ok_w)
            break
    assert chosen is not None, "no selection date satisfied the pre-registered existence rule"
    for book in ("usdc", "weth"):
        for m in chosen[book] + chosen[f"all_{book}_at_selection"]:
            m["collateral_symbol"] = token_symbol(m["collateralToken"], syms)
            m["label"] = f"morpho_{m['collateral_symbol']}/{m['token']}_lltv{m['lltv'] / 1e16:.0f}"
    UNIVERSE_JSON.write_text(json.dumps(chosen, indent=1))
    return chosen


# --------------------------------------------------------------------------- data: daily grid + base fee
def daily_grid(refresh: bool) -> pd.DataFrame:
    """Daily ~23:00 UTC blocks from PANEL_START to the last complete day.  Seeded from the confirmed
    script's base-fee cache (block, ts, fee per day); rows whose block is not within 120 s of 23:00
    UTC (the sibling's run-day chain-head placeholder) are re-resolved; missing days sampled."""
    have = None
    if BASEFEE_CSV.exists() and not refresh:
        have = pd.read_csv(BASEFEE_CSV)
    elif SIBLING_BASEFEE_CSV.exists():
        have = pd.read_csv(SIBLING_BASEFEE_CSV)
    if have is not None:
        have["date"] = pd.to_datetime(have["date"], utc=True)
        have = have[have["lag_s"].abs() <= 120].drop_duplicates("date").set_index("date").sort_index()
    now = pd.Timestamp.now("UTC")
    last_day = (now - pd.Timedelta(hours=GAS_SAMPLE_HOUR_UTC)).normalize() - pd.Timedelta(days=0)
    # last complete 23:00 UTC block: if now < 23:00 today, yesterday's 23:00 is the latest
    if now.hour < GAS_SAMPLE_HOUR_UTC:
        last_day = now.normalize() - pd.Timedelta(days=1)
    else:
        last_day = now.normalize()
    dates = pd.date_range(pd.Timestamp(PANEL_START, tz="UTC"), last_day, freq="D", tz="UTC")
    missing = [d for d in dates if have is None or d not in have.index]
    if missing:
        log(f"  resolving {len(missing)} missing 23:00 UTC blocks (base fee sampled at each) ...")
        anchor = set_head()
        rows = []
        prev = anchor
        for d in missing:
            tgt = int(d.timestamp()) + GAS_SAMPLE_HOUR_UTC * 3600
            b0, ts0, f0 = block_at(tgt, prev)
            _, _, f1 = header(min(b0 + 25, _HEAD[0][0]))
            rows.append(dict(date=d, block=b0, block_ts=ts0, lag_s=ts0 - tgt, basefee_gwei=float(np.median([f0, f1])),
                             fee0=f0, fee1=f1))
            prev = (b0, ts0)
        part = pd.DataFrame(rows).set_index("date")
        have = pd.concat([have, part]) if have is not None else part
        have = have[~have.index.duplicated(keep="last")].sort_index()
    have.to_csv(BASEFEE_CSV)
    g = have.reindex(dates)
    assert g["block"].notna().all(), "daily block grid has gaps"
    g["block"] = g["block"].astype(int)
    g["block_ts"] = g["block_ts"].astype(int)
    return g


def eth_price_2300utc(dates: pd.DatetimeIndex) -> pd.Series:
    """COPIED (attribution: confirmed rotation script).  Binance ETHUSDT 23:00 UTC open (1h on disk),
    daily close for the gap after the 1h file ends."""
    h = pd.read_csv(ETH_1H, usecols=["open_time_ms", "open", "close"])
    h["t"] = pd.to_datetime(h["open_time_ms"], unit="ms", utc=True)
    h = h.set_index("t")
    bar = h[h.index.hour == GAS_SAMPLE_HOUR_UTC]["open"].astype(float)
    bar.index = bar.index.normalize()
    px = bar.reindex(dates)
    if px.isna().any() and ETH_GAP.exists():
        g = pd.read_csv(ETH_GAP)
        g["t"] = pd.to_datetime(g["open_time_ms"], unit="ms", utc=True).dt.normalize()
        gap = g.set_index("t")["close"].astype(float)
        px = px.fillna(gap.reindex(dates))
    px = px.ffill(limit=3)
    assert px.notna().all(), f"ETH price missing on {px[px.isna()].index[:5]}"
    return px


# --------------------------------------------------------------------------- data: daily panel
def aave_token_addresses(asset: str) -> tuple[str, str]:
    r = rpc("eth_call", [{"to": AAVE_POOL, "data": SEL["getReserveData"] + pad32(asset)}, "latest"])
    w = words(r)
    return "0x" + format(w[8], "040x"), "0x" + format(w[10], "040x")   # aToken, variableDebtToken


def venue_calls(venues: list[dict], blk: int) -> list:
    calls = []
    for v in venues:
        if v["kind"] == "morpho":
            calls.append(call(MORPHO, SEL["market"] + v["id"][2:], blk))
            calls.append(call(IRM, SEL["rateAtTarget"] + v["id"][2:], blk))
        elif v["kind"] == "aave":
            calls.append(call(AAVE_POOL, SEL["getReserveData"] + pad32(v["asset"]), blk))
            calls.append(call(AAVE_POOL, SEL["getReserveNormalizedIncome"] + pad32(v["asset"]), blk))
            calls.append(call(v["atoken"], SEL["totalSupply"], blk))
            calls.append(call(v["debt"], SEL["totalSupply"], blk))
        elif v["kind"] == "comet":
            calls.append(call(v["comet"], SEL["totalsBasic"], blk))
            calls.append(call(v["comet"], SEL["getUtilization"], blk))
    return calls


def decode_venue(v: dict, res: list, blk: int, ts: int) -> dict:
    """Decode one venue's raw calls into an accrued, as-of-block state row."""
    row = dict(venue=v["key"], block=blk, block_ts=ts)
    dec = 10 ** DECIMALS[v["token"]]
    if v["kind"] == "morpho":
        mk, rat = res
        if mk is None or rat is None:
            return dict(row, ok=False)
        w = words(mk)
        S, Sh, B, Bsh, lu, fee = w
        rat_i = int(rat, 16)
        if rat_i >= 2**255:
            rat_i -= 2**256
        row.update(ok=bool(lu > 0), S_raw=S, Sh_raw=Sh, B_raw=B, last_update=lu, fee=fee / WAD, rat_stored=rat_i)
        if lu == 0:
            return dict(row, ok=False)
        acc = morpho_accrue(S, Sh, B, Bsh, lu, fee, rat_i, ts)
        row.update(S=acc["S"] / dec, B=acc["B"] / dec, Sh=acc["Sh"], rat=acc["rat"], stale_s=ts - lu,
                   share_price=(acc["S"] + VIRTUAL_ASSETS) / (acc["Sh"] + VIRTUAL_SHARES))
        u = acc["B"] / acc["S"] if acc["S"] > 0 else 0.0
        err = irm_err(acc["S"], acc["B"])
        br = irm_curve(acc["rat"], err)                      # instantaneous borrow rate as of block
        row.update(u=u, err=err / WAD, borrow_apr=rat_to_apr(br), rat_apr=rat_to_apr(acc["rat"]),
                   supply_apr=rat_to_apr(br) * u * (1.0 - fee / WAD), avail=(acc["S"] - acc["B"]) / dec)
    elif v["kind"] == "aave":
        rd, ni, at, dt = res
        if rd is None or ni is None:
            return dict(row, ok=False)
        w = words(rd)
        liq_rate = w[2] / RAY
        row.update(ok=bool(w[1] > 0), supply_apr=liq_rate, share_price=int(ni, 16) / RAY, last_update=w[6],
                   stale_s=ts - w[6], S=(int(at, 16) / dec) if at else np.nan, B=(int(dt, 16) / dec) if dt else np.nan)
        row["avail"] = row["S"] - row["B"] if np.isfinite(row["S"]) else np.nan
        row["u"] = row["B"] / row["S"] if np.isfinite(row["S"]) and row["S"] > 0 else np.nan
    elif v["kind"] == "comet":
        tb, ut = res
        if tb is None or ut is None:
            return dict(row, ok=False)
        w = words(tb)
        bsi, bbi, _, _, tsb, tbb, lat, _ = w
        util = int(ut, 16)
        row.update(ok=bool(lat > 0), util_raw=util, bsi_raw=bsi, last_update=lat, stale_s=ts - lat,
                   S=tsb * bsi / COMET_BASE_INDEX_SCALE / dec, B=tbb * bbi / COMET_BASE_INDEX_SCALE / dec)
        row["avail"] = row["S"] - row["B"]
        row["u"] = util / WAD
    return row


def build_panel(venues: list[dict], grid: pd.DataFrame, refresh: bool) -> pd.DataFrame:
    """Resumable daily panel: one row per (date, venue) with accrued as-of-block state."""
    have = None
    if PANEL_CSV.exists() and not refresh:
        have = pd.read_csv(PANEL_CSV)
        have["date"] = pd.to_datetime(have["date"], utc=True)
    done = set()
    if have is not None:
        done = set(have["date"].dt.strftime("%Y-%m-%d"))
    todo = [d for d in grid.index if d.strftime("%Y-%m-%d") not in done]
    rows = [] if have is None else have.to_dict("records")
    if todo:
        log(f"  sampling {len(todo)} days x {len(venues)} venues via batched archive eth_call ({RPC}) ...")
        t0 = time.time()
        # Compound supply rate needs a 2nd round-trip (getSupplyRate(util)); do it per day-batch
        DAYS_PER_BATCH = 4
        for c0 in range(0, len(todo), DAYS_PER_BATCH):
            days = todo[c0:c0 + DAYS_PER_BATCH]
            calls, spans = [], []
            for d in days:
                blk = int(grid.loc[d, "block"])
                cs = venue_calls(venues, blk)
                spans.append((d, blk, int(grid.loc[d, "block_ts"]), len(calls), len(cs)))
                calls.extend(cs)
            res = rpc_batch(calls)
            # second round: comet supply rates
            calls2, idx2 = [], []
            for d, blk, ts, off, n in spans:
                p = off
                for v in venues:
                    if v["kind"] == "morpho":
                        p += 2
                    elif v["kind"] == "aave":
                        p += 4
                    elif v["kind"] == "comet":
                        ut = res[p + 1]
                        if ut is not None:
                            calls2.append(call(v["comet"], SEL["getSupplyRate"] + pad32(int(ut, 16)), blk))
                            idx2.append((d, v["key"]))
                        p += 2
            res2 = rpc_batch(calls2) if calls2 else []
            comet_rate = {k: (int(r, 16) / WAD * SPY if r else np.nan) for k, r in zip(idx2, res2)}
            for d, blk, ts, off, n in spans:
                p = off
                for v in venues:
                    k = {"morpho": 2, "aave": 4, "comet": 2}[v["kind"]]
                    row = decode_venue(v, res[p:p + k], blk, ts)
                    if v["kind"] == "comet" and row.get("ok"):
                        sr = comet_rate.get((d, v["key"]), np.nan)
                        row["supply_apr"] = sr
                        # Comet accrual: baseSupplyIndex += mulFactor(baseSupplyIndex, supplyRate*elapsed)
                        rate_ps = int(round(sr / SPY * WAD)) if np.isfinite(sr) else 0
                        bsi = row["bsi_raw"] + (row["bsi_raw"] * rate_ps * row["stale_s"]) // WAD
                        row["share_price"] = bsi / COMET_BASE_INDEX_SCALE
                    row["date"] = d
                    rows.append(row)
                    p += k
            if (c0 // DAYS_PER_BATCH) % 10 == 0 or c0 + DAYS_PER_BATCH >= len(todo):
                pd.DataFrame(rows).to_csv(PANEL_CSV, index=False)
                log(f"    {min(c0 + DAYS_PER_BATCH, len(todo))}/{len(todo)} days  {time.time() - t0:.0f}s")
        pd.DataFrame(rows).to_csv(PANEL_CSV, index=False)
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"], utc=True)
    return df


# --------------------------------------------------------------------------- data: gas units
def measure_units(venues: list[dict], refresh: bool) -> pd.DataFrame:
    """Fresh gasUsed from real receipts of real DIRECT calls: Morpho supply/withdraw (any loan token,
    token recorded), Aave Pool supply/withdraw with asset == WETH, Comet-WETH supply/withdraw.
    Path: protocol Supply/Withdraw logs in the window -> eth_getTransactionByHash (to + selector
    filter) -> eth_getTransactionReceipt.gasUsed.  Resumable per scanned range."""
    have = None
    scanned = []
    if UNITS_CSV.exists() and not refresh:
        have = pd.read_csv(UNITS_CSV)
        if UNITS_RANGES_JSON.exists():
            scanned = json.loads(UNITS_RANGES_JSON.read_text())
    rows = [] if have is None else have.to_dict("records")
    from Crypto.Hash import keccak

    def kh(s):
        return "0x" + keccak.new(digest_bits=256, data=s.encode()).hexdigest()

    padw = "0x" + pad32(TOKEN["WETH"])
    specs = [  # (address, topics, key, selector, asset-decoder)
        (MORPHO, [TOPIC_MORPHO_SUPPLY], "morpho_supply", SEL["morpho_supply"], "morpho"),
        (MORPHO, [TOPIC_MORPHO_WITHDRAW], "morpho_withdraw", SEL["morpho_withdraw"], "morpho"),
        (AAVE_POOL, [kh("Supply(address,address,address,uint256,uint16)"), padw], "aave_supply_weth", SEL["aave_supply"], "aave"),
        (AAVE_POOL, [kh("Withdraw(address,address,address,uint256)"), padw], "aave_withdraw_weth", SEL["aave_withdraw"], "aave"),
        (COMET["WETH"], [kh("Supply(address,address,uint256)")], "comet_supply_weth", SEL["comet_supply"], "comet"),
        (COMET["WETH"], [kh("Withdraw(address,address,uint256)")], "comet_withdraw_weth", SEL["comet_withdraw"], "comet"),
    ]
    anchor = None
    for ed, width in UNITS_SCAN_RANGES:
        if any(s[0] == ed for s in scanned):
            continue
        if anchor is None:
            anchor = set_head()
            log("  measuring REAL gasUsed from real direct-call receipts (Morpho / Aave-WETH / Comet-WETH) ...")
        ts = int(pd.Timestamp(ed, tz="UTC").timestamp()) + 12 * 3600
        b0, _, _ = block_at(ts, anchor)
        b1 = b0 + width - 1
        t0 = time.time()
        got_total = 0
        for addr, topics, key, selector, kind in specs:
            w_ = width if kind != "comet" else width * 4   # Comet-WETH direct calls are sparse
            logs_ = get_logs(addr, b0, b0 + w_ - 1, topics)
            txs = list(dict.fromkeys(l["transactionHash"] for l in logs_))
            keep = []
            for c0 in range(0, len(txs), 150):
                if len(keep) >= UNITS_MAX_PER_KEY:
                    break
                sub = txs[c0:c0 + 150]
                res = rpc_batch([("eth_getTransactionByHash", [h]) for h in sub])
                for h, t in zip(sub, res):
                    if not t or (t.get("to") or "").lower() != addr or (t.get("input") or "")[:10].lower() != selector:
                        continue
                    inp = t["input"]
                    if kind == "morpho":
                        asset = "0x" + inp[10 + 24:10 + 64].lower()      # MarketParams.loanToken
                    elif kind == "aave":
                        asset = "0x" + inp[10 + 24:10 + 64].lower()
                    else:
                        asset = TOKEN["WETH"]
                    keep.append(dict(epoch=ed, block=int(t["blockNumber"], 16), tx=h, key=key, asset=asset))
            keep = keep[:UNITS_MAX_PER_KEY]
            rc = rpc_batch([("eth_getTransactionReceipt", [k["tx"]]) for k in keep]) if keep else []
            for k, r in zip(keep, rc):
                if r is None:
                    continue
                rows.append(dict(k, gas_used=int(r["gasUsed"], 16), status=int(r["status"], 16),
                                 eff_gas_price_gwei=int(r["effectiveGasPrice"], 16) / 1e9))
            got_total += len(keep)
            log(f"    {ed} {key:20s}: {len(logs_):5d} logs, {len(txs):5d} txs, {len(keep):3d} direct-call receipts")
        scanned.append([ed, b0, b1])
        pd.DataFrame(rows).to_csv(UNITS_CSV, index=False)
        UNITS_RANGES_JSON.write_text(json.dumps(scanned))
        log(f"    range {ed}: blocks {b0}..{b1}, {got_total} receipts in {time.time() - t0:.0f}s")
    df = pd.DataFrame(rows)
    df.to_csv(UNITS_CSV, index=False)
    return df


def _q(g: pd.Series) -> dict:
    return dict(n=int(len(g)), p25=float(g.quantile(0.25)), p50=float(g.median()), p75=float(g.quantile(0.75)),
                mean=float(g.mean()))


def gas_unit_quantiles(fresh: pd.DataFrame, sibling: pd.DataFrame) -> dict:
    """Pooled and per-year quantiles of measured gasUsed (successful txs only) per (key)."""
    out = {}
    fr = fresh[fresh["status"] == 1].copy()
    fr["year"] = fr["epoch"].str[:4].astype(int)
    # Morpho: per loan token where attainable, else pooled
    for key in ("morpho_supply", "morpho_withdraw"):
        g = fr[fr["key"] == key]
        for tok in ("USDC", "WETH"):
            gt = g[g["asset"] == TOKEN[tok]]
            src = gt if len(gt) >= 10 else g
            d = _q(src["gas_used"])
            d["by_year"] = {int(y): _q(src[src["year"] == y]["gas_used"]) for y in sorted(src["year"].unique())}
            d["token_specific"] = bool(len(gt) >= 10)
            out[f"{key}_{tok}"] = d
    for key in ("aave_supply_weth", "aave_withdraw_weth", "comet_supply_weth", "comet_withdraw_weth"):
        g = fr[fr["key"] == key]
        if len(g):
            d = _q(g["gas_used"])
            d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
            out[key] = d
    sb = sibling[sibling["status"] == 1].copy()
    sb["year"] = sb["epoch"].str[:4].astype(int)
    for key in ("aave_supply", "aave_withdraw", "comet_supply", "comet_withdraw", "usdc_approve"):
        g = sb[sb["key"] == key]
        d = _q(g["gas_used"])
        d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
        d["source"] = "REUSED from confirmed rotation script (USDC direct-call receipts)"
        out[f"{key}_USDC" if key != "usdc_approve" else "approve"] = d
    # fallbacks: Comet-WETH -> Comet-USDC numbers if too few fresh samples (flagged)
    for side in ("supply", "withdraw"):
        k = f"comet_{side}_weth"
        if k not in out or out[k]["n"] < 10:
            out[k] = dict(out[f"comet_{side}_USDC"], fallback="FALLBACK: Comet-USDC direct-call sample (WETH Comet direct calls too sparse)")
        k = f"aave_{side}_weth"
        if k not in out or out[k]["n"] < 10:
            out[k] = dict(out[f"aave_{side}_USDC"], fallback="FALLBACK: Aave-USDC direct-call sample")
    return out


_QN = {0.25: "p25", 0.5: "p50", 0.75: "p75"}


def units_for(uq: dict, key: str, q: float, year: int) -> float:
    by = uq[key].get("by_year", {})
    if year in by and by[year]["n"] >= UNITS_MIN_PER_YEAR:
        return by[year][_QN[q]]
    return uq[key][_QN[q]]


def venue_gas_keys(v: dict) -> tuple[str, str]:
    """(withdraw-units key, supply-units key) for a venue."""
    tok = v["token"]
    if v["kind"] == "morpho":
        return f"morpho_withdraw_{tok}", f"morpho_supply_{tok}"
    if v["kind"] == "aave":
        return (f"aave_withdraw_{'USDC' if tok == 'USDC' else 'weth'}", f"aave_supply_{'USDC' if tok == 'USDC' else 'weth'}")
    return (f"comet_withdraw_{'USDC' if tok == 'USDC' else 'weth'}", f"comet_supply_{'USDC' if tok == 'USDC' else 'weth'}")


# --------------------------------------------------------------------------- book construction
class Book:
    """One loan-token book: aligned daily arrays over its venues."""

    def __init__(self, token: str, venues: list[dict], panel: pd.DataFrame, grid: pd.DataFrame, eth: pd.Series):
        self.token = token
        self.venues = venues
        self.keys = [v["key"] for v in venues]
        self.dates = grid.index
        n, m = len(self.dates), len(venues)
        P = panel.set_index(["date", "venue"]).sort_index()
        self.price = np.full((n, m), np.nan)
        self.apr = np.full((n, m), np.nan)      # instantaneous supply APR (fraction)
        self.rat = np.full((n, m), np.nan)      # Morpho rateAtTarget APR (fraction)
        self.u = np.full((n, m), np.nan)
        self.fee = np.zeros((n, m))
        self.S = np.full((n, m), np.nan)
        self.B = np.full((n, m), np.nan)
        self.avail = np.full((n, m), np.nan)
        self.stale = np.full((n, m), np.nan)
        self.exists = np.zeros((n, m), dtype=bool)
        for j, v in enumerate(venues):
            sub = P.xs(v["key"], level="venue").reindex(self.dates)
            ok = sub["ok"].fillna(False).astype(bool).to_numpy()
            self.exists[:, j] = ok
            self.price[:, j] = sub["share_price"].astype(float).to_numpy()
            self.apr[:, j] = sub["supply_apr"].astype(float).to_numpy()
            if v["kind"] == "morpho":
                self.rat[:, j] = sub["rat_apr"].astype(float).to_numpy()
                self.fee[:, j] = sub["fee"].astype(float).fillna(0).to_numpy()
            self.u[:, j] = sub["u"].astype(float).to_numpy()
            self.S[:, j] = sub["S"].astype(float).to_numpy()
            self.B[:, j] = sub["B"].astype(float).to_numpy()
            self.avail[:, j] = sub["avail"].astype(float).to_numpy()
            self.stale[:, j] = sub["stale_s"].astype(float).to_numpy()
        # realised daily return of period d = [block_d, block_{d+1})
        self.ret = np.full((n, m), np.nan)
        self.ret[:-1] = self.price[1:] / self.price[:-1] - 1.0
        bad = ~(np.r_[self.exists[1:], np.zeros((1, m), dtype=bool)] & self.exists)
        self.ret[bad] = np.nan
        self.eth = eth.reindex(self.dates).to_numpy()
        self.n, self.m = n, m
        self.is_morpho = np.array([v["kind"] == "morpho" for v in venues])


def haircut_matrix(bk: Book, sc: dict) -> np.ndarray:
    """Multiplicative self-impact factor on a venue's rate if the book's capital were deposited.
    Morpho: mechanistic first-order (u -> B/(S+C)); Aave/Compound: (L/(L+C))^gamma, L = available."""
    C_tok = capital_in_token(bk, sc)
    h = np.ones((bk.n, bk.m))
    for j, v in enumerate(bk.venues):
        if v["kind"] == "morpho":
            if not sc["morpho_impact"]:
                continue
            S, B, rat = bk.S[:, j], bk.B[:, j], bk.rat[:, j]
            with np.errstate(invalid="ignore", divide="ignore"):
                u0 = np.where(S > 0, B / S, 0.0)
                u1 = np.where(S + C_tok > 0, B / (S + C_tok), 0.0)
                f0 = np.array([curve_mult(err_of_u(x)) for x in u0]) * u0
                f1 = np.array([curve_mult(err_of_u(x)) for x in u1]) * u1
                hh = np.where(f0 > 0, f1 / f0, 1.0)
            h[:, j] = np.where(np.isfinite(hh), hh, 1.0)
        else:
            g = sc["gamma"]
            if g > 0:
                L = bk.avail[:, j]
                with np.errstate(invalid="ignore", divide="ignore"):
                    hh = (L / (L + C_tok)) ** g
                h[:, j] = np.where(np.isfinite(hh) & (L > 0), hh, 1.0)
    return h


def capital_in_token(bk: Book, sc: dict) -> float:
    """Book capital in loan-token units: USD for USDC; USD / ETH price at the book's first live day for WETH."""
    if bk.token == "USDC":
        return sc["capital"]
    return sc["capital"] / float(bk.eth_ref)


def signals(bk: Book, h: np.ndarray, H: float | None, reactive: bool) -> np.ndarray:
    """Per-day per-venue signal in APR fraction: projection (H-day path mean) or reactive trailing mean."""
    sig = np.full((bk.n, bk.m), np.nan)
    if reactive:
        apr = bk.apr * h
        df = pd.DataFrame(apr)
        sig = df.rolling(K_MEAN, min_periods=K_MEAN).mean().to_numpy().copy()
        sig[~bk.exists] = np.nan
        return sig
    for j, v in enumerate(bk.venues):
        if v["kind"] == "morpho":
            for i in range(bk.n):
                if not bk.exists[i, j] or not np.isfinite(bk.rat[i, j]):
                    continue
                # projection with the utilisation the allocator would face (h encodes the u shift
                # only to first order; recompute u' exactly for the projection)
                sig[i, j] = projected_mean_supply_apr(bk.rat[i, j], bk.u_eff[i, j], bk.fee[i, j], H)
        else:
            sig[:, j] = np.where(bk.exists[:, j], bk.apr[:, j] * h[:, j], np.nan)
    return sig


def set_effective_u(bk: Book, sc: dict):
    C_tok = capital_in_token(bk, sc)
    with np.errstate(invalid="ignore", divide="ignore"):
        if sc["morpho_impact"]:
            bk.u_eff = np.where(bk.S + C_tok > 0, bk.B / (bk.S + C_tok), np.nan)
        else:
            bk.u_eff = np.where(bk.S > 0, bk.B / bk.S, np.nan)


def gas_usd_matrix(bk: Book, grid: pd.DataFrame, uq: dict, sc: dict, gas_mult: float = 1.0) -> dict:
    """Rotation gas cost in USD for every (from, to) pair per day, plus approve cost per venue."""
    fee_day = grid["basefee_gwei"].astype(float)
    if sc["basefee"] == "day":
        fee = fee_day
    else:
        fee = fee_day.rolling(30, min_periods=5).quantile(0.90).fillna(fee_day)
    gwei = (fee + sc["tip_gwei"]).to_numpy()
    usd_per_gas = gwei * 1e-9 * bk.eth * gas_mult
    yrs = grid.index.year.to_numpy()
    q = sc["units_q"]
    wd = np.zeros((bk.n, bk.m))
    sp = np.zeros((bk.n, bk.m))
    for j, v in enumerate(bk.venues):
        kw, ks = venue_gas_keys(v)
        wd[:, j] = np.array([units_for(uq, kw, q, int(y)) for y in yrs]) * usd_per_gas
        sp[:, j] = np.array([units_for(uq, ks, q, int(y)) for y in yrs]) * usd_per_gas
    ap = np.array([units_for(uq, "approve", q, int(y)) for y in yrs]) * usd_per_gas
    return dict(withdraw=wd, supply=sp, approve=ap, usd_per_gas=usd_per_gas)


def evolve_rat(rat_yr: float, u: float, days: float) -> float:
    """rateAtTarget after `days` at fixed utilisation u (clamped), APR fraction."""
    k = SPEED_YR * err_of_u(u)
    return min(max(rat_yr * math.exp(k * days / 365.0), RAT_MIN_YR), RAT_MAX_YR)


def run_book(bk: Book, sc: dict, gas: dict, sig: np.ndarray | None, tau_days: float, h: np.ndarray,
             decision_lag: int = DECISION_LAG, gas_on: bool = True, fixed_venue: int | None = None,
             wf: dict | None = None, rule: str = "proj", H: float | None = None,
             naive_reactive: bool = False, harsh_block: bool = False) -> dict:
    """Daily loop.  pos[d] = venue index held during period d = [block_d, block_{d+1}).  The decision
    for period d uses state at index j = d - decision_lag.

    COUNTERFACTUAL ACCOUNTING (the crux for isolated markets): while a Morpho market is held, the
    book's own capital C is part of that market, so its state is NOT the observed one.  With C
    included and everyone else unchanged, u' = B_obs/(S_obs + C) and rateAtTarget_cf drifts
    differently from the observed one (SPEED * (err(u') - err(u)) per year).  The realised return of
    day d = OBSERVED share-price growth (keeps the real intraday utilisation surprises) x the ratio of
    the counterfactual to the observed instantaneous supply rate at block_d.  Conservative (no
    borrower / other-lender response to the lower rate).  A pure closed-form counterfactual (return =
    1-day projection from the start-of-day state) was tried first and REJECTED: it makes the day's
    return a deterministic function of the decision state, so the projection rule foresees it by
    construction (peek check failed, oracle capture 99.7%, 1-day lag killed the edge).  Aave and
    Compound (2-3 orders of magnitude larger) use observed index growth times the gamma haircut.

    Signals: candidates (not held) use the pre-computed matrices `sig` (projection from observed
    rateAtTarget with u'; reactive = trailing-K mean of observed APY level-adjusted to u'); the HELD
    venue's signal is recomputed from its counterfactual state (projection from rateAtTarget_cf;
    reactive from the trailing-K mean of the APY actually experienced).
    tau_days = amortisation horizon of the gas hurdle.  wf: dict(sigs={H: sig}, choice=H per day).
    naive_reactive: reactive signal without any self-impact awareness (variant).
    harsh_block: forbid leaving a venue whose OBSERVED free liquidity < C (double-counting variant)."""
    C_usd = sc["capital"]
    C_tok = capital_in_token(bk, sc)
    n, m = bk.n, bk.m
    pos = np.full(n, -1, dtype=int)
    gas_usd = np.zeros(n)
    rot = np.zeros(n, dtype=bool)
    blocked = np.zeros(n, dtype=bool)
    thin = np.zeros(n, dtype=bool)
    approved = np.zeros(m, dtype=bool)
    cur = -1
    start = None
    hsel = np.full(n, np.nan)
    r_held = np.zeros(n)
    exp_apr = (bk.apr * (1.0 if naive_reactive else h)).copy()   # APY a lender would experience (level effect)
    cf_rat = np.full(n, np.nan)          # counterfactual rateAtTarget of the held Morpho venue at block_d
    with np.errstate(invalid="ignore", divide="ignore"):
        u_p = np.where(bk.S + C_tok > 0, bk.B / (bk.S + C_tok), np.nan)   # utilisation WITH our capital
    is_m = bk.is_morpho
    for d in range(n - 1):            # last grid day has no realised period
        j = d - decision_lag
        if 0 <= j < n:
            if fixed_venue is not None:
                if bk.exists[j, fixed_venue]:
                    if cur < 0:
                        start = d
                        cur = fixed_venue
                        approved[cur] = True
                        if is_m[cur]:
                            cf_rat[d] = bk.rat[d, cur]
            else:
                if wf is not None:
                    Hd = float(wf["choice"][d])
                    s = wf["sigs"][Hd][j].copy() if Hd in wf["sigs"] else wf["sigs"][int(Hd)][j].copy()
                    tau_d = Hd
                    hsel[d] = Hd
                else:
                    s = sig[j].copy()
                    tau_d = tau_days
                # held venue: signal from its counterfactual state (rule "none" = synthetic/diagnostic signal, untouched)
                if cur >= 0 and rule == "proj" and is_m[cur] and np.isfinite(cf_rat[d]):
                    hh = tau_d if wf is not None else H
                    # state at index j: for lag>=1 use the cf state recorded at j; for the peek (lag<0) evolve one day
                    rj = cf_rat[j] if 0 <= j <= d and np.isfinite(cf_rat[j]) else evolve_rat(cf_rat[d], u_p[d, cur], 1.0)
                    uj = u_p[j, cur] if np.isfinite(u_p[j, cur]) else u_p[d, cur]
                    s[cur] = projected_mean_supply_apr(rj, uj, bk.fee[j, cur], hh)
                elif cur >= 0 and rule == "react":
                    lo = max(0, j - K_MEAN + 1)
                    win = exp_apr[lo:j + 1, cur]
                    s[cur] = float(np.nanmean(win)) if np.isfinite(win).any() else np.nan
                s = np.where(bk.exists[j] & np.isfinite(s), s, np.nan)   # eligibility: decision-time existence only
                if np.isfinite(s).any():
                    if cur < 0:
                        cur = int(np.nanargmax(s))
                        approved[cur] = True
                        start = d
                        if is_m[cur]:
                            cf_rat[d] = bk.rat[d, cur]
                    else:
                        best = int(np.nanargmax(s))
                        move = False
                        if best != cur and np.isfinite(s[cur]):
                            g_usd = gas["withdraw"][j, cur] + gas["supply"][j, best] + (0.0 if approved[best] else gas["approve"][j])
                            hurdle = g_usd / C_usd * (PPY / tau_d)              # APR-fraction equivalent
                            move = (s[best] - s[cur]) > hurdle
                        elif best != cur:
                            move = True                                         # held venue has no signal: forced
                        if move and harsh_block and np.isfinite(bk.avail[j, cur]) and bk.avail[j, cur] < C_tok:
                            blocked[d] = True
                            move = False
                        if move:
                            rot[d] = True
                            gas_usd[d] = gas["withdraw"][d, cur] + gas["supply"][d, best] + (0.0 if approved[best] else gas["approve"][d])
                            approved[best] = True
                            cur = best
                            if is_m[cur]:
                                cf_rat[d] = bk.rat[d, cur]                      # entry: observed state at block_d
        if cur < 0:
            continue
        pos[d] = cur
        # ---- realised return of period d for the held venue
        if is_m[cur]:
            # HYBRID COUNTERFACTUAL: keep the OBSERVED realised return (it carries the intraday
            # utilisation surprises no start-of-day state can know) and scale it by the ratio of the
            # counterfactual instantaneous supply rate (our C in the market: u' and rateAtTarget_cf)
            # to the observed one at block_d.  rateAtTarget_cf follows the OBSERVED rateAtTarget path
            # (which embeds the real intraday err path) times the drift offset our deposit induces,
            # exp(SPEED * (err(u') - err(u)) * dt), clamped -- so the rule cannot foresee the day.
            ro = bk.rat[d, cur]
            if not np.isfinite(cf_rat[d]):
                cf_rat[d] = ro if np.isfinite(ro) else cf_rat[d - 1]
            u0, u1 = bk.u[d, cur], u_p[d, cur]
            if np.isfinite(u0) and np.isfinite(u1) and np.isfinite(ro) and ro > 0 and np.isfinite(cf_rat[d]):
                f0 = curve_mult(err_of_u(u0)) * u0 * ro
                f1 = curve_mult(err_of_u(u1)) * u1 * cf_rat[d]
                level = f1 / f0 if f0 > 0 else 0.0
                rr = bk.ret[d, cur]
                r_held[d] = rr * level if np.isfinite(rr) else 0.0
                exp_apr[d, cur] = bk.apr[d, cur] * level
                drift = math.exp(SPEED_YR * (err_of_u(u1) - err_of_u(u0)) / PPY)
                rn = bk.rat[d + 1, cur]
                if np.isfinite(rn) and rn > 0:
                    cf_rat[d + 1] = min(max(cf_rat[d] * (rn / ro) * drift, RAT_MIN_YR), RAT_MAX_YR)
                else:
                    cf_rat[d + 1] = evolve_rat(cf_rat[d], u1, 1.0)
            else:
                r_held[d] = 0.0
                cf_rat[d + 1] = cf_rat[d]
        else:
            rr = bk.ret[d, cur] * h[d, cur]
            r_held[d] = rr if np.isfinite(rr) else 0.0
        if np.isfinite(bk.avail[d, cur]) and bk.avail[d, cur] < C_tok:
            thin[d] = True
    if not gas_on:
        gas_usd[:] = 0.0
    live = pos >= 0
    # equal-weight of existing venues (level-adjusted observed returns) as the "venue not held" analogue
    rh = bk.ret * h
    ew = np.nanmean(np.where(np.isfinite(rh), rh, np.nan), axis=1)
    ew = np.where(np.isfinite(ew), ew, 0.0)
    gross_usd = C_usd * r_held
    net_usd = gross_usd - gas_usd
    return dict(pos=pos, live=live, rot=rot, blocked=blocked, thin=thin, gas=gas_usd, gross=gross_usd, net=net_usd,
                ret_frac=net_usd / C_usd, ew_excess=C_usd * (r_held - ew) - gas_usd, start=start, hsel=hsel, cf_rat=cf_rat)


# --------------------------------------------------------------------------- statistics
# COPIED pattern (attribution: confirmed rotation script -> funding_rate_momentum_xsec); daily USD series.
def sharpe_pf(r: np.ndarray):
    if r.size < 2:
        return np.nan, np.nan, np.nan
    m, sd = float(r.mean()), float(r.std(ddof=0))
    sh = m / sd * np.sqrt(PPY) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, m * PPY


def block_bootstrap(r: np.ndarray, L: int, B: int = BOOT_B, seed: int = SEED):
    N = r.size
    if N < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(N / L))
    off = np.arange(L)
    rp = np.maximum(r, 0.0)
    rn = np.maximum(-r, 0.0)
    sh_all, pf_all = [], []
    done = 0
    while done < B:
        b = min(BOOT_CHUNK, B - done)
        st = rng.integers(0, N - L + 1, size=(b, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(b, -1)[:, :N]
        x = r[idx]
        m = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = np.where(sd > 0, m / sd * np.sqrt(PPY), np.nan)
            pf = rp[idx].sum(1) / rn[idx].sum(1)
        sh_all.append(sh)
        pf_all.append(pf)
        done += b
    sh = np.concatenate(sh_all)
    pf = np.concatenate(pf_all)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def gate4(sl, pl) -> bool:
    return bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)


def summarise(r: np.ndarray, label: str, L: int = BOOT_L, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    out = dict(label=label, periods=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               ann_pnl_usd=ann, total_pnl_usd=float(r.sum()), block_len=L, gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:58s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  "
            f"ann ${ann:+9.0f}  total ${r.sum():+9.0f}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def period_keys(idx: pd.DatetimeIndex, how: str) -> np.ndarray:
    if how == "quarter":
        return np.array([f"{d.year}Q{(d.month - 1) // 3 + 1}" for d in idx])
    return np.array([str(d.year) for d in idx])


def by_period(idx: pd.DatetimeIndex, r: np.ndarray, how: str, extra: dict | None = None) -> dict:
    keys = period_keys(idx, how)
    out = {}
    for k in sorted(set(keys.tolist())):
        i = keys == k
        sh, pf, ann = sharpe_pf(r[i])
        row = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()), ann_pnl_usd=ann)
        if extra:
            for kx, v in extra.items():
                row[kx] = float(v[i].sum()) if v.dtype != bool else int(v[i].sum())
        out[k] = row
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, how: str, L: int = BOOT_L) -> dict:
    yb = by_period(idx, r, how)
    keys = period_keys(idx, how)
    best = max(yb, key=lambda y: (yb[y]["total_pnl_usd"] if np.isfinite(yb[y]["total_pnl_usd"]) else -9e9))
    keep = keys != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(dropped=best, how=how, days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
                gate4_after_drop=gate4(sl, pl))


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-panel", action="store_true")
    ap.add_argument("--refresh-units", action="store_true")
    ap.add_argument("--refresh-basefee", action="store_true")
    ap.add_argument("--quick", action="store_true", help="skip the slow bootstrap sensitivities")
    args = ap.parse_args()
    T0 = time.time()
    log("=" * 110)
    log("Forward-Projected Adaptive-Curve Lending-Rate Allocation -- Morpho Blue AdaptiveCurveIRM vs Aave v3 vs Compound v3")
    log(f"run started {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M:%S} UTC   argv={sys.argv[1:]}")
    log(f"PRE-REGISTERED: N_USDC={N_USDC} N_WETH={N_WETH} H_SET={H_SET} (walk-forward, expanding, min {WF_MIN_DAYS}d, default {H_DEFAULT})  "
        f"benchmark(ii) K={K_MEAN} H_MIN={H_MIN_DAYS_REACTIVE}  decision lag={DECISION_LAG} (period-start block)  "
        f"BOOT_L={BOOT_L} B={BOOT_B} SEED={SEED}  headline={HEADLINE_SCENARIO}  OOS=calendar QUARTER")
    log("=" * 110)

    # ---------------- [0] constants from the verified source, not memory
    log("\n[0] IRM constants: asserted against the Sourcify exact-match verified source of the deployed contract")
    src = json.loads(IRM_SRC_JSON.read_text())
    assert src.get("match") == "exact_match" and src.get("address", "").lower() == IRM, src.get("match")
    txt = json.dumps(src["sources"])
    consts = {k: re.findall(r"constant " + k + r" = ([^;]+);", txt)[0] for k in
              ["CURVE_STEEPNESS", "ADJUSTMENT_SPEED", "TARGET_UTILIZATION", "INITIAL_RATE_AT_TARGET",
               "MIN_RATE_AT_TARGET", "MAX_RATE_AT_TARGET", "LN_2_INT", "LN_WEI_INT", "WEXP_UPPER_BOUND"]}
    assert consts["CURVE_STEEPNESS"] == "4 ether" and consts["ADJUSTMENT_SPEED"] == "50 ether / int256(365 days)"
    assert consts["TARGET_UTILIZATION"] == "0.9 ether" and consts["INITIAL_RATE_AT_TARGET"] == "0.04 ether / int256(365 days)"
    assert consts["MIN_RATE_AT_TARGET"] == "0.001 ether / int256(365 days)" and consts["MAX_RATE_AT_TARGET"] == "2.0 ether / int256(365 days)"
    assert consts["LN_2_INT"] == "0.693147180559945309 ether"
    assert "int256 expR = WAD_INT + r + (r * r) / WAD_INT / 2;" in txt, "wExp is not the 2nd-order form this script mirrors"
    for k, v in consts.items():
        log(f"  {k:24s} = {v}")
    log(f"  per-second WAD integers used: ADJUSTMENT_SPEED={ADJUSTMENT_SPEED} INITIAL={INITIAL_RATE_AT_TARGET} "
        f"MIN={MIN_RATE_AT_TARGET} MAX={MAX_RATE_AT_TARGET}  (x{SPY}/1e18 -> {rat_to_apr(INITIAL_RATE_AT_TARGET) * 100:.2f}% / "
        f"{rat_to_apr(MIN_RATE_AT_TARGET) * 100:.2f}% / {rat_to_apr(MAX_RATE_AT_TARGET) * 100:.0f}% APR)")
    msrc = json.loads(MORPHO_SRC_JSON.read_text())
    mtxt = json.dumps(msrc["sources"])
    assert "VIRTUAL_SHARES = 1e6" in mtxt and "VIRTUAL_ASSETS = 1" in mtxt
    assert "feeAmount.toSharesDown(market[id].totalSupplyAssets - feeAmount, market[id].totalSupplyShares)" in mtxt

    # ---------------- [1] grid, ETH, markets, universe
    log("\n[1] Daily 23:00 UTC block grid + base fee (seeded from the confirmed script's cache, re-resolved where stale)")
    grid = daily_grid(args.refresh_basefee)
    log(f"  {len(grid)} days {grid.index[0].date()} .. {grid.index[-1].date()}; blocks {grid['block'].iloc[0]} .. {grid['block'].iloc[-1]}; "
        f"|lag to 23:00| max {grid['lag_s'].abs().max():.0f}s; base fee gwei p10/p50/p90 = "
        f"{grid['basefee_gwei'].quantile(.1):.2f}/{grid['basefee_gwei'].quantile(.5):.2f}/{grid['basefee_gwei'].quantile(.9):.2f}")
    eth = eth_price_2300utc(grid.index)
    log(f"  ETH 23:00 UTC: first ${eth.iloc[0]:.0f} last ${eth.iloc[-1]:.0f} min ${eth.min():.0f} max ${eth.max():.0f}")

    log("\n[2] Morpho markets (CreateMarket logs) and the pre-registered start-of-sample selection")
    markets = enumerate_markets()
    log(f"  {len(markets)} markets created since block {MORPHO_DEPLOY_BLOCK}; AdaptiveCurve IRM: "
        f"{sum(1 for m in markets if m['irm'] == IRM)}; USDC-loan: {sum(1 for m in markets if m['loanToken'] == TOKEN['USDC'] and m['irm'] == IRM)}; "
        f"WETH-loan: {sum(1 for m in markets if m['loanToken'] == TOKEN['WETH'] and m['irm'] == IRM)}")
    uni = select_universe(markets, grid)
    log(f"  SELECTION DATE {uni['selection_date']} (block {uni['selection_block']}) -- fixed for the whole sample:")
    for book in ("usdc", "weth"):
        for m in uni[book]:
            log(f"    {m['label']:40s} supply {m['supply']:>14,.2f} {m['token']}  borrow {m['borrow']:>14,.2f}  u {m['borrow'] / m['supply']:.3f}  fee {m['fee']:.3f}  id {m['id'][:14]}")
        others = [x for x in uni[f"all_{book}_at_selection"] if x["id"] not in {y["id"] for y in uni[book]}]
        if others:
            log(f"    (not selected, {book}: " + ", ".join(f"{x['label']} {x['supply']:,.0f}" for x in others[:6]) + ")")
    a_usdc, d_usdc = aave_token_addresses(TOKEN["USDC"])
    a_weth, d_weth = aave_token_addresses(TOKEN["WETH"])
    venues = []
    for m in uni["usdc"]:
        venues.append(dict(key=m["label"], kind="morpho", token="USDC", id=m["id"]))
    venues.append(dict(key="aave_v3_USDC", kind="aave", token="USDC", asset=TOKEN["USDC"], atoken=a_usdc, debt=d_usdc))
    venues.append(dict(key="compound_v3_USDC", kind="comet", token="USDC", comet=COMET["USDC"]))
    for m in uni["weth"]:
        venues.append(dict(key=m["label"], kind="morpho", token="WETH", id=m["id"]))
    venues.append(dict(key="aave_v3_WETH", kind="aave", token="WETH", asset=TOKEN["WETH"], atoken=a_weth, debt=d_weth))
    venues.append(dict(key="compound_v3_WETH", kind="comet", token="WETH", comet=COMET["WETH"]))
    log(f"  venue set ({len(venues)}): " + ", ".join(v["key"] for v in venues))

    # ---------------- [3] panel
    log("\n[3] Daily as-of-block state (archive eth_call, exact accrual to the block timestamp)")
    panel = build_panel(venues, grid, args.refresh_panel)
    panel = panel[panel["date"].isin(grid.index)]
    for v in venues:
        sub = panel[(panel["venue"] == v["key"]) & (panel["ok"] == True)]  # noqa: E712
        if len(sub) == 0:
            log(f"  {v['key']:40s} NO DATA")
            continue
        log(f"  {v['key']:40s} {len(sub):4d} live days from {sub['date'].min().date()}; supply APR mean {sub['supply_apr'].mean() * 100:6.2f}% "
            f"max {sub['supply_apr'].max() * 100:6.2f}%; u mean {sub['u'].mean():.3f}; stale (block - lastUpdate) median {sub['stale_s'].median():7.0f}s "
            f"p90 {sub['stale_s'].quantile(.9):8.0f}s; S last {sub['S'].iloc[-1]:,.0f} {v['token']}"
            + (f"; fee {sub['fee'].max():.3f}; rAT mean {sub['rat_apr'].mean() * 100:.2f}%" if v["kind"] == "morpho" else ""))

    # ---------------- [4] gas units
    log("\n[4] Gas units: fresh direct-call receipts (Morpho, Aave-WETH, Comet-WETH) + reused USDC receipts")
    fresh = measure_units(venues, args.refresh_units)
    sibling = pd.read_csv(SIBLING_UNITS_CSV)
    uq = gas_unit_quantiles(fresh, sibling)
    for k, v in uq.items():
        note = v.get("fallback") or v.get("source") or ("token-specific" if v.get("token_specific") else "")
        log(f"  {k:24s} n={v['n']:4d}  p25 {v['p25']:8.0f}  p50 {v['p50']:8.0f}  p75 {v['p75']:8.0f}  |  by year (n,p50): "
            + ", ".join(f"{y}=({d['n']},{d['p50']:.0f}){'*' if d['n'] >= UNITS_MIN_PER_YEAR else ''}" for y, d in v["by_year"].items())
            + (f"  [{note}]" if note else ""))
    for need in ("morpho_supply_USDC", "morpho_withdraw_USDC"):
        assert uq[need]["n"] >= 10, f"too few fresh Morpho receipts for {need}"

    # ---------------- [5] books
    log("\n[5] Books, cost scenarios, strategies")
    books = {}
    for tok in ("USDC", "WETH"):
        vs = [v for v in venues if v["token"] == tok]
        bk = Book(tok, vs, panel, grid, eth)
        # ETH reference for the WETH book's capital: price on the selection date
        bk.eth_ref = float(eth.loc[pd.Timestamp(uni["selection_date"], tz="UTC")])
        books[tok] = bk
        log(f"  {tok} book: {bk.m} venues, {bk.n} days; realised daily return coverage per venue: "
            + ", ".join(f"{k}={int(np.isfinite(bk.ret[:, j]).sum())}" for j, k in enumerate(bk.keys)))
        ann = np.nanmean(bk.ret, axis=0) * PPY * 100
        log(f"    mean realised supply APR (share-price growth x365): " + ", ".join(f"{k}={a:.2f}%" for k, a in zip(bk.keys, ann)))
    sel_ts = pd.Timestamp(uni["selection_date"], tz="UTC")
    live_from = int(np.searchsorted(grid.index.values, np.datetime64(sel_ts)))

    def run_all(tok: str, scen: str, gas_mult: float = 1.0, decision_lag: int = DECISION_LAG, gas_on: bool = True,
                naive_reactive: bool = False, harsh_block: bool = False) -> dict:
        bk = books[tok]
        sc = dict(COST_SCENARIOS[scen])
        set_effective_u(bk, sc)
        h = haircut_matrix(bk, sc)
        gas = gas_usd_matrix(bk, grid, uq, sc, gas_mult=gas_mult)
        # mask everything before the selection date so all strategies start together
        mask = np.zeros(bk.n, dtype=bool)
        mask[live_from:] = True
        sig_react = signals(bk, np.ones_like(h) if naive_reactive else h, None, reactive=True)
        sig_react[~mask] = np.nan
        sigs = {}
        for H in H_SET:
            s = signals(bk, h, H, reactive=False)
            s[~mask] = np.nan
            sigs[float(H)] = s
        kw = dict(decision_lag=decision_lag, gas_on=gas_on, harsh_block=harsh_block)
        fixed = {H: run_book(bk, sc, gas, sigs[float(H)], float(H), h, rule="proj", H=float(H), **kw) for H in H_SET}
        # walk-forward H: expanding-window cumulative net P&L of the fixed-H strategies through d-1
        choice = np.full(bk.n, H_DEFAULT, dtype=int)
        cum = {H: np.cumsum(fixed[H]["net"]) for H in H_SET}
        first_live = min(f["start"] for f in fixed.values() if f["start"] is not None)
        for d in range(bk.n):
            if d - first_live >= WF_MIN_DAYS:
                vals = [cum[H][d - 1] for H in H_SET]
                choice[d] = H_SET[int(np.argmax(vals))]
        wfr = run_book(bk, sc, gas, None, 0.0, h, rule="proj", wf=dict(sigs=sigs, choice=choice), **kw)
        react = run_book(bk, sc, gas, sig_react, float(H_MIN_DAYS_REACTIVE), h, rule="react",
                         naive_reactive=naive_reactive, **kw)
        statics = {j: run_book(bk, sc, gas, None, 0.0, h, fixed_venue=j, gas_on=gas_on) for j in range(bk.m)}
        # Morpho buy-and-hold = largest Morpho market at selection = first Morpho venue of the book
        j_bh = 0
        return dict(bk=bk, sc=sc, h=h, gas=gas, sigs=sigs, sig_react=sig_react, fixed=fixed, wf=wfr, choice=choice,
                    react=react, statics=statics, j_bh=j_bh, mask=mask)

    stats = {}
    runs = {}
    for scen in COST_SCENARIOS:
        sc = COST_SCENARIOS[scen]
        R = {tok: run_all(tok, scen) for tok in ("USDC", "WETH")}
        runs[scen] = R
        log(f"\n  --- {scen}: C=${sc['capital']:,.0f}  units q={sc['units_q']}  basefee={sc['basefee']} +{sc['tip_gwei']}gwei  "
            f"morpho self-impact={sc['morpho_impact']}  gamma={sc['gamma']}")
        S = {}
        comb_excess = None
        comb_live = None
        for tok, R_ in R.items():
            bk = R_["bk"]
            wfr, react = R_["wf"], R_["react"]
            live = wfr["live"] & react["live"]
            idx = bk.dates[live]
            ex = (wfr["net"] - react["net"])[live]
            n_rot_wf, n_rot_re = int(wfr["rot"].sum()), int(react["rot"].sum())
            st_tot = {bk.keys[j]: float(R_["statics"][j]["net"][live].sum()) for j in range(bk.m)}
            j_best = max(st_tot, key=st_tot.get)
            best_static = R_["statics"][bk.keys.index(j_best)]
            bh = R_["statics"][R_["j_bh"]]
            yrs = live.sum() / PPY
            C = sc["capital"]
            log(f"  [{tok}] {live.sum()} live days from {idx[0].date()}; projection-WF: {n_rot_wf} rotations, gas ${wfr['gas'].sum():,.0f}, "
                f"thin-liquidity days held (observed free liquidity < C) {int(wfr['thin'].sum())}; reactive(ii): {n_rot_re} rotations, "
                f"gas ${react['gas'].sum():,.0f}, thin days {int(react['thin'].sum())}; "
                f"H chosen: " + ", ".join(f"H{H}={int((R_['choice'][live] == H).sum())}d" for H in H_SET))
            log(f"       time in venue (WF): " + ", ".join(f"{k}={(wfr['pos'][live] == j).mean() * 100:.0f}%" for j, k in enumerate(bk.keys)))
            log(f"       annualised NET return on C: projection-WF {wfr['net'][live].sum() / yrs / C * 100:+.3f}%  reactive(ii) {react['net'][live].sum() / yrs / C * 100:+.3f}%  "
                f"best-static(i, ex post = {j_best}) {best_static['net'][live].sum() / yrs / C * 100:+.3f}%  Morpho-B&H(iii) {bh['net'][live].sum() / yrs / C * 100:+.3f}%  "
                f"fixed-H: " + ", ".join(f"H{H}={R_['fixed'][H]['net'][live].sum() / yrs / C * 100:+.3f}%" for H in H_SET))
            S[tok] = dict(
                excess_vs_reactive=summarise(ex, f"{scen} [{tok}] projection-WF MINUS reactive(ii)  (GRADED)"),
                excess_vs_best_static=summarise((wfr["net"] - best_static["net"])[live], f"{scen} [{tok}] projection-WF MINUS best-static(i)"),
                excess_vs_bh=summarise((wfr["net"] - bh["net"])[live], f"{scen} [{tok}] projection-WF MINUS Morpho-B&H(iii)"),
                wf_ew_excess=summarise(wfr["ew_excess"][live], f"{scen} [{tok}] projection-WF excess over EW venues (timing)"),
                react_ew_excess=summarise(react["ew_excess"][live], f"{scen} [{tok}] reactive(ii) excess over EW venues (timing)"),
                react_vs_best_static=summarise((react["net"] - best_static["net"])[live], f"{scen} [{tok}] reactive(ii) MINUS best-static(i)"),
                fixed_H_vs_reactive={H: summarise((R_["fixed"][H]["net"] - react["net"])[live], f"{scen} [{tok}] fixed H={H} MINUS reactive(ii)", quiet=True) for H in H_SET},
                n_rot_wf=n_rot_wf, n_rot_react=n_rot_re, gas_wf=float(wfr["gas"].sum()), gas_react=float(react["gas"].sum()),
                thin_days_wf=int(wfr["thin"].sum()), thin_days_react=int(react["thin"].sum()), best_static=j_best,
                ann_net_pct=dict(wf=wfr["net"][live].sum() / yrs / C * 100, react=react["net"][live].sum() / yrs / C * 100,
                                 best_static=best_static["net"][live].sum() / yrs / C * 100, bh=bh["net"][live].sum() / yrs / C * 100,
                                 **{f"H{H}": R_["fixed"][H]["net"][live].sum() / yrs / C * 100 for H in H_SET}),
                time_in_venue={k: float((wfr["pos"][live] == j).mean()) for j, k in enumerate(bk.keys)},
                h_choice_days={int(H): int((R_["choice"][live] == H).sum()) for H in H_SET},
                live_days=int(live.sum()), first_live=str(idx[0].date()),
                by_quarter=by_period(idx, ex, "quarter", extra=dict(rot_wf=wfr["rot"][live], rot_re=react["rot"][live])),
                by_year=by_period(idx, ex, "year"),
                fluke_quarter=fluke_check(idx, ex, "quarter"), fluke_year=fluke_check(idx, ex, "year"),
            )
            log("       fixed-H MINUS reactive: " + "  ".join(f"H{H}: Sh {S[tok]['fixed_H_vs_reactive'][H]['sharpe']:+.2f} PF {S[tok]['fixed_H_vs_reactive'][H]['pf']:.2f}" for H in H_SET))
            fq, fy = S[tok]["fluke_quarter"], S[tok]["fluke_year"]
            log(f"       fluke: drop best quarter {fq['dropped']}: Sh {fq['sharpe']:+.3f} CI[{fq['sharpe_ci'][0]:+.3f},{fq['sharpe_ci'][1]:+.3f}] PF {fq['pf']:.3f} "
                f"CI[{fq['pf_ci'][0]:.3f},{fq['pf_ci'][1]:.3f}] -> {'PASS' if fq['gate4_after_drop'] else 'FAIL'};  drop best year {fy['dropped']}: "
                f"Sh {fy['sharpe']:+.3f} CI[{fy['sharpe_ci'][0]:+.3f},{fy['sharpe_ci'][1]:+.3f}] PF {fy['pf']:.3f} CI[{fy['pf_ci'][0]:.3f},{fy['pf_ci'][1]:.3f}] -> "
                f"{'PASS' if fy['gate4_after_drop'] else 'FAIL'}")
            # combined
            full = pd.Series((wfr["net"] - react["net"]), index=bk.dates).where(pd.Series(live, index=bk.dates))
            comb_excess = full if comb_excess is None else pd.concat([comb_excess, full], axis=1)
        # equal-weight 2-book combined (each book on capital C -> per-book USD excess / 2)
        ce = comb_excess.dropna(how="any")
        comb = 0.5 * ce.sum(axis=1).to_numpy()
        cidx = ce.index
        S["combined"] = dict(
            excess_vs_reactive=summarise(comb, f"{scen} [COMBINED 50/50 books] projection-WF MINUS reactive(ii)  (HEADLINE)"),
            by_quarter=by_period(cidx, comb, "quarter"), by_year=by_period(cidx, comb, "year"),
            fluke_quarter=fluke_check(cidx, comb, "quarter"), fluke_year=fluke_check(cidx, comb, "year"),
            live_days=int(len(comb)), first_live=str(cidx[0].date()), last_live=str(cidx[-1].date()))
        log("       OOS by calendar quarter (combined excess over reactive):")
        for k, row in S["combined"]["by_quarter"].items():
            log(f"         {k}: days {row['days']:3d}  Sh {row['sharpe']:+7.3f}  PF {row['pf']:6.3f}  total ${row['total_pnl_usd']:+9.2f}")
        log("       OOS by calendar year: " + "; ".join(f"{k}: Sh {row['sharpe']:+.2f} PF {row['pf']:.2f} ${row['total_pnl_usd']:+.0f}" for k, row in S["combined"]["by_year"].items()))
        fq, fy = S["combined"]["fluke_quarter"], S["combined"]["fluke_year"]
        log(f"       fluke (combined): drop best quarter {fq['dropped']}: Sh {fq['sharpe']:+.3f} CI[{fq['sharpe_ci'][0]:+.3f},{fq['sharpe_ci'][1]:+.3f}] "
            f"PF {fq['pf']:.3f} CI[{fq['pf_ci'][0]:.3f},{fq['pf_ci'][1]:.3f}] -> {'PASS' if fq['gate4_after_drop'] else 'FAIL'};  "
            f"drop best year {fy['dropped']}: Sh {fy['sharpe']:+.3f} CI[{fy['sharpe_ci'][0]:+.3f},{fy['sharpe_ci'][1]:+.3f}] "
            f"PF {fy['pf']:.3f} CI[{fy['pf_ci'][0]:.3f},{fy['pf_ci'][1]:.3f}] -> {'PASS' if fy['gate4_after_drop'] else 'FAIL'}")
        if not args.quick:
            S["combined"]["boot_L_sens"] = {}
            for L in BOOT_L_SENS:
                sl, shh, pl, ph = block_bootstrap(comb, L)
                S["combined"]["boot_L_sens"][L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph], gate4=gate4(sl, pl))
                log(f"       bootstrap L={L:2d}: Sh CI[{sl:+.3f},{shh:+.3f}]  PF CI[{pl:.3f},{ph:.3f}]  gate4={'PASS' if gate4(sl, pl) else 'FAIL'}")
        stats[scen] = S

    # ---------------- [6] diagnostics on the headline scenario
    log("\n[6] Diagnostics (typical scenario)")
    diag = {}
    R = runs[HEADLINE_SCENARIO]
    for tok in ("USDC", "WETH"):
        bk = R[tok]["bk"]
        wfr, react = R[tok]["wf"], R[tok]["react"]
        live = wfr["live"] & react["live"]
        C = COST_SCENARIOS[HEADLINE_SCENARIO]["capital"]
        # perfect-foresight oracle: hold the best realised venue every day, pay gas on switches
        rh = bk.ret * R[tok]["h"]
        rh = np.where(np.isfinite(rh), rh, -np.inf)
        opos = np.argmax(rh, axis=1)
        oswitch = np.r_[False, opos[1:] != opos[:-1]] & live
        og = np.array([R[tok]["gas"]["withdraw"][d, opos[d - 1]] + R[tok]["gas"]["supply"][d, opos[d]] if oswitch[d] else 0.0 for d in range(bk.n)])
        oracle = np.where(live, C * np.max(np.where(np.isfinite(bk.ret * R[tok]["h"]), bk.ret * R[tok]["h"], 0), axis=1), 0.0) - og
        cap_wf = wfr["net"][live].sum() / max(oracle[live].sum(), 1e-9)
        cap_re = react["net"][live].sum() / max(oracle[live].sum(), 1e-9)
        # placebo: random rotation schedules with the WF rotation count, run through the SAME engine
        # (same counterfactual accounting and gas) via a synthetic signal that forces the schedule
        rng = np.random.default_rng(SEED)
        n_rot = int(wfr["rot"].sum())
        live_idx = np.where(live)[0]
        plc = []
        sc_h = COST_SCENARIOS[HEADLINE_SCENARIO]
        for _ in range(200):
            days = np.sort(rng.choice(live_idx[1:], size=min(n_rot, len(live_idx) - 2), replace=False))
            sched = np.full(bk.n, -1)
            cur = wfr["pos"][live_idx[0]]
            last = live_idx[0]
            for dd in list(days) + [bk.n]:
                sched[last:dd] = cur
                cand = [j for j in range(bk.m) if j != cur and bk.exists[min(dd, bk.n - 1), j]]
                cur = int(rng.choice(cand)) if cand else cur
                last = dd
            ssig = np.full((bk.n, bk.m), np.nan)
            for d in range(live_idx[0], bk.n):
                ssig[d, :] = 0.0
                ssig[d, sched[d]] = 1.0            # 100% APR gap: always exceeds the gas hurdle
            pr = run_book(bk, sc_h, R[tok]["gas"], ssig, 7.0, R[tok]["h"], rule="none")
            plc.append(sharpe_pf((pr["net"] - react["net"])[live])[0])
        plc = np.array(plc)
        sh_wf = sharpe_pf((wfr["net"] - react["net"])[live])[0]
        pct = float((plc < sh_wf).mean() * 100)
        # signal quality: does the projected mean APR forecast the realised H-day mean better than the trailing mean?
        fc = {}
        sc0 = dict(COST_SCENARIOS[HEADLINE_SCENARIO], morpho_impact=False, gamma=0.0)   # forecast check on RAW rates
        set_effective_u(bk, sc0)
        h0 = np.ones((bk.n, bk.m))
        sig_react0 = signals(bk, h0, None, reactive=True)
        for H in H_SET:
            s = signals(bk, h0, H, reactive=False)
            # realised mean supply APR over the next H periods starting at block_d = mean(ret[d..d+H-1])
            fut = pd.DataFrame(bk.ret).rolling(H).mean().shift(-(H - 1)).to_numpy() * PPY
            e_proj, e_react, e_naive = [], [], []
            for j in range(bk.m):
                ok = np.isfinite(s[:, j]) & np.isfinite(fut[:, j]) & np.isfinite(sig_react0[:, j]) & live
                if ok.sum() > 30:
                    e_proj.append(np.abs(s[ok, j] - fut[ok, j]))
                    e_react.append(np.abs(sig_react0[ok, j] - fut[ok, j]))
                    e_naive.append(np.abs(bk.apr[ok, j] - fut[ok, j]))
            if e_proj:
                fc[H] = dict(mae_proj_pp=float(np.concatenate(e_proj).mean() * 100), mae_react_pp=float(np.concatenate(e_react).mean() * 100),
                             mae_current_apr_pp=float(np.concatenate(e_naive).mean() * 100))
        set_effective_u(bk, COST_SCENARIOS[HEADLINE_SCENARIO])
        log(f"  [{tok}] oracle (perfect foresight, gas paid): ${oracle[live].sum():,.0f}; projection-WF captures {cap_wf * 100:.1f}%, reactive {cap_re * 100:.1f}%")
        log(f"  [{tok}] placebo (200 random rotation schedules, {n_rot} rotations, same engine, minus reactive): Sharpe median {np.median(plc):+.3f} "
            f"p95 {np.percentile(plc, 95):+.3f}; projection-WF minus reactive {sh_wf:+.3f} at percentile {pct:.1f}")
        log(f"  [{tok}] forecast MAE of next-H-day realised supply APR (pp), projection vs trailing-7d vs current-APR: "
            + "; ".join(f"H{H}: {v['mae_proj_pp']:.2f} vs {v['mae_react_pp']:.2f} vs {v['mae_current_apr_pp']:.2f}" for H, v in fc.items()))
        diag[tok] = dict(oracle_total=float(oracle[live].sum()), capture_wf=float(cap_wf), capture_react=float(cap_re),
                         placebo_median=float(np.median(plc)), placebo_p95=float(np.percentile(plc, 95)), wf_pct=pct,
                         forecast_mae=fc)
    # robustness variants
    log("  robustness variants (combined excess over reactive):")
    variants = {}

    def variant(label, scen, **kw):
        parts = []
        for tok in ("USDC", "WETH"):
            R_ = run_all(tok, scen, **kw)
            live = R_["wf"]["live"] & R_["react"]["live"]
            parts.append(pd.Series(R_["wf"]["net"] - R_["react"]["net"], index=R_["bk"].dates).where(pd.Series(live, index=R_["bk"].dates)))
        ce = pd.concat(parts, axis=1).dropna(how="any")
        comb = 0.5 * ce.sum(axis=1).to_numpy()
        s = summarise(comb, label, quiet=True)
        variants[label] = s
        log(f"    {label:48s} Sh {s['sharpe']:+.3f} CI[{s['sharpe_ci'][0]:+.3f},{s['sharpe_ci'][1]:+.3f}]  PF {s['pf']:.3f} CI[{s['pf_ci'][0]:.3f},{s['pf_ci'][1]:.3f}]  "
            f"total ${s['total_pnl_usd']:+,.0f}  gate4={'PASS' if s['gate4'] else 'FAIL'}")
        return s

    variant("typical, gas x3", "typical", gas_mult=3.0)
    variant("typical, gas x10", "typical", gas_mult=10.0)
    variant("typical, decision lag 1 day (both rules)", "typical", decision_lag=1)
    variant("typical, no gas at all (both rules, diag)", "typical", gas_on=False)
    variant("typical, NAIVE reactive (no self-impact awareness)", "typical", naive_reactive=True)
    variant("typical, harsh liquidity block (double-count, diag)", "typical", harsh_block=True)
    variant("optimistic $1M, NAIVE reactive", "optimistic", naive_reactive=True)

    # ---------------- [7] BUG-CLASS CHECKS
    log("\n[7] BUG-CLASS CHECKS")
    bugs = {}
    # (A) rate units: per-second WAD -> APR in exactly one function; verify on the real event from the triage
    ev = get_logs(IRM, 24500002, 24500002, [TOPIC_BORROW_RATE_UPDATE])
    ev_vals = [(int(e["data"][2:66], 16), int(e["data"][66:130], 16)) for e in ev]
    a_ok = any(v[1] == 1339907534 and abs(rat_to_apr(v[1]) - 0.042255) < 1e-4 for v in ev_vals)
    pan_ok = panel[panel["ok"] == True]  # noqa: E712
    sc_ok = bool((pan_ok["supply_apr"] >= 0).all() and (pan_ok["supply_apr"] <= 8.0).all())
    # daily share-price growth can only exceed the instantaneous cap (800%/365 = 2.19%/day) on a STALE
    # dead market, where the contract's Simpson-averaged accrual over a growing untouched window
    # (rateAtTarget ratcheting to the 200% cap inside the window) is what the contract itself credits
    cap_day = math.exp(8.0 / PPY) - 1.0
    fresh_max = 0.0
    stale_max = 0.0
    for t, bk_ in books.items():
        st_ = bk_.stale[:-1] < 2 * 86400
        r_ = bk_.ret[:-1]
        fresh_max = max(fresh_max, float(np.nanmax(np.where(st_, r_, np.nan))))
        stale_max = max(stale_max, float(np.nanmax(np.where(~st_, r_, np.nan))) if (~st_).any() else 0.0)
    ret_ok = bool(fresh_max <= cap_day * 1.001 and np.nanmin([np.nanmin(books[t].ret) for t in books]) >= -1e-9)
    bugs["A_rate_units"] = dict(event_block_24500002=ev_vals, rateAtTarget_1339907534_is_4p2255pct=a_ok,
                                all_supply_apr_in_0_to_800pct=sc_ok, daily_realised_within_cap_when_fresh=ret_ok,
                                max_daily_ret_fresh=fresh_max, max_daily_ret_stale_gt2d=stale_max, cap_per_day=cap_day,
                                min_daily_ret=float(np.nanmin([np.nanmin(books[t].ret) for t in books])))
    log(f"  (A) rate units: real event @24500002 rateAtTarget={ev_vals[0][1] if ev_vals else None} -> {rat_to_apr(ev_vals[0][1]) * 100 if ev_vals else float('nan'):.4f}% APR "
        f"(expected 4.2255%) {'OK' if a_ok else 'FAIL'}; all instantaneous supply APRs in [0, 800%]: {sc_ok}; realised daily share-price growth "
        f"<= cap {cap_day * 100:.3f}%/day on fresh (<2d stale) days: {ret_ok} (max fresh {fresh_max * 100:.4f}%/day; max on stale dead markets "
        f"{stale_max * 100:.3f}%/day = the contract's own growing-window Simpson accrual, never held by any strategy)")
    # (B) exact replication of real BorrowRateUpdate events from state at block E-1 (staleness + accrual + law)
    xc = event_replication_crosscheck(venues)
    bugs["B_event_replication"] = xc
    log(f"  (B) event replication: {xc['n_events']} real BorrowRateUpdate events across {xc['n_markets']} tracked markets; "
        f"from state at block E-1 accrued to ts(E): rateAtTarget exact integer matches {xc['rat_exact']}/{xc['n_events']}, "
        f"avgBorrowRate exact {xc['avg_exact']}/{xc['n_events']} (max rel err {xc['avg_max_rel_err']:.2e})")
    log(f"      path (a) events vs path (b) market(): utilisation implied by successive rateAtTarget via the update law vs market() at E-1: "
        f"median |du| {xc['util_implied_median_abs_diff']:.2e}, max {xc['util_implied_max_abs_diff']:.2e} over {xc['n_util_pairs']} pairs;  "
        f"OFF-BY-ONE detector (same comparison against the POST-event block E): median |du| {xc['offby1_post_state_median_abs_diff']:.2e}, "
        f"{xc['offby1_post_state_frac_gt_1e4'] * 100:.0f}% of pairs disagree by >1e-4 ({xc['offby1_events_where_tx_moved_balances']} events' txs moved the balances);  "
        f"ADJUSTMENT_SPEED re-derived by regression from events: {xc['speed_fit_per_yr']:.3f}/yr (contract: 50, n={xc['n_fit']})")
    # (C) clamp inside projection: closed form vs brute-force per-minute stepping with the clamp at each step
    cases = [(0.04, 0.99, 0.0, 14), (1.9, 0.995, 0.0, 7), (0.0011, 0.05, 0.0, 14), (0.10, 0.90, 0.1, 5), (0.5, 0.97, 0.0, 3)]
    cc = []
    for rat, u, fee, H in cases:
        a = projected_mean_supply_apr(rat, u, fee, H)
        b = projected_mean_supply_apr_bruteforce(rat, u, fee, H)
        cc.append(dict(rat=rat, u=u, fee=fee, H=H, closed=a, brute=b, rel=abs(a - b) / max(abs(b), 1e-12)))
    c_ok = all(x["rel"] < 2e-3 for x in cc)
    bugs["C_clamp_inside_projection"] = dict(cases=cc, ok=c_ok)
    log(f"  (C) clamp inside projection: closed form vs per-minute stepping, max rel diff {max(x['rel'] for x in cc):.2e} over {len(cc)} cases "
        f"(incl. MAX-bound hit from 190%/u=0.995 and MIN-bound hit from 0.11%/u=0.05) -> {'OK' if c_ok else 'FAIL'}; "
        f"e.g. rAT 4%, u 0.99, H14 -> path-mean supply APR {cc[0]['closed'] * 100:.2f}% vs endpoint-only "
        f"{min(0.04 * math.exp(50 * 0.9 * 14 / 365), 2.0) * curve_mult(0.9) * 0.99 * 100:.2f}%")
    # (D) fee sign: supply accrual (share price) must equal borrow-rate integral x u x (1-fee); test on fee>0 markets
    fee_rows = pan_ok[(pan_ok["venue"].str.startswith("morpho")) & (pan_ok["fee"] > 0)]
    d_info = dict(fee_markets=sorted(fee_rows["venue"].unique().tolist()), n_days_fee_gt0=int(len(fee_rows)))
    for tok, bk in books.items():
        for j, v in enumerate(bk.venues):
            if v["kind"] != "morpho":
                continue
            ok = np.isfinite(bk.ret[:, j]) & np.isfinite(bk.apr[:, j])
            if ok.sum() < 30:
                continue
            # implied daily supply return from the instantaneous rate at period start (lower bound when rate rising)
            impl = bk.apr[ok, j] / PPY
            real = bk.ret[ok, j]
            d_info[v["key"]] = dict(mean_real_pp=float(real.mean() * PPY * 100), mean_impl_pp=float(impl.mean() * PPY * 100),
                                    corr=float(np.corrcoef(impl, real)[0, 1]))
    bugs["D_fee_sign"] = d_info
    log(f"  (D) fee sign: fee>0 on {d_info['n_days_fee_gt0']} market-days ({d_info['fee_markets']}); realised share-price APR vs "
        f"start-of-day instantaneous supply APR (=borrow*u*(1-fee)): "
        + "; ".join(f"{k}: real {v['mean_real_pp']:.2f}% vs impl {v['mean_impl_pp']:.2f}% (corr {v['corr']:.3f})" for k, v in d_info.items() if isinstance(v, dict)))
    # (E) look-ahead: synthetic injection + peek comparator
    bk = books["USDC"]
    sc = dict(COST_SCENARIOS[HEADLINE_SCENARIO])
    set_effective_u(bk, sc)
    h1 = np.ones((bk.n, bk.m))
    gas0 = gas_usd_matrix(bk, grid, uq, sc)
    syn = np.zeros((bk.n, bk.m))
    syn[:, :] = 0.05
    Dd = live_from + 200
    syn[Dd:Dd + 20, 1] = 0.30                      # venue 1 projected APR jumps on day Dd
    syn[~bk.exists] = np.nan
    rs = run_book(bk, sc, gas0, syn, 7.0, h1, rule="none")
    first1 = int(np.argmax(rs["pos"] == 1)) if (rs["pos"] == 1).any() else -1
    inj_ok = bool(first1 == Dd and rs["pos"][Dd - 1] != 1)
    bugs["E_lookahead_injection"] = dict(inject_day=int(Dd), first_day_in_venue1=first1, ok=inj_ok)
    log(f"  (E) look-ahead injection: venue-1 signal +25pp from day {Dd}: first day held = {first1} (expected {Dd}, i.e. the period "
        f"STARTING at the block where the signal appears; day {Dd - 1} not in venue 1: {rs['pos'][Dd - 1] != 1}) -> {'OK' if inj_ok else 'FAIL'}")
    lagres = {}
    for lag in (-1, 0, 1):
        parts = []
        for tok in ("USDC", "WETH"):
            R_ = run_all(tok, HEADLINE_SCENARIO, decision_lag=lag)
            live = R_["wf"]["live"] & R_["react"]["live"]
            parts.append(pd.Series(R_["wf"]["net"], index=R_["bk"].dates).where(pd.Series(live, index=R_["bk"].dates)))
        ce = pd.concat(parts, axis=1).dropna(how="any")
        comb = 0.5 * ce.sum(axis=1).to_numpy()
        sh, pf, ann = sharpe_pf(comb)
        lagres[lag] = dict(sharpe=sh, pf=pf, total=float(comb.sum()))
        log(f"  (E) projection-WF NET, decision lag {lag:+d}: Sh {sh:+.3f} PF {pf:.3f} total ${comb.sum():+,.0f}"
            + ("   <- PEEK (uses the period-END block state; bug-check only)" if lag == -1 else ""))
    bugs["E_lag_comparison"] = lagres
    bugs["E_peek_is_better"] = bool(lagres[-1]["total"] > lagres[0]["total"])
    log(f"      peek > causal: {bugs['E_peek_is_better']} (a peek that is NOT better would make the causal timing suspect)")
    # (F) cost sign
    R_ = runs[HEADLINE_SCENARIO]["USDC"]
    wfr = R_["wf"]
    bugs["F_cost_sign"] = dict(gas_min=float(wfr["gas"].min()), gas_only_on_rotations=bool((wfr["gas"][~wfr["rot"]] == 0).all()),
                               gas_positive_on_rotations=bool((wfr["gas"][wfr["rot"]] > 0).all()),
                               net_le_gross=bool(np.all(wfr["net"] <= wfr["gross"] + 1e-12)),
                               mean_gas_per_rotation=float(wfr["gas"][wfr["rot"]].mean()) if wfr["rot"].any() else 0.0)
    log(f"  (F) cost sign (USDC, typical): gas min {bugs['F_cost_sign']['gas_min']:.4f}; only on rotation days {bugs['F_cost_sign']['gas_only_on_rotations']}; "
        f">0 on every rotation {bugs['F_cost_sign']['gas_positive_on_rotations']}; net<=gross every day {bugs['F_cost_sign']['net_le_gross']}; "
        f"mean gas/rotation ${bugs['F_cost_sign']['mean_gas_per_rotation']:.2f}")
    # (G) staleness
    st = pan_ok.groupby("venue")["stale_s"].describe()[["50%", "max"]]
    bugs["G_staleness_s"] = {k: dict(median=float(v["50%"]), max=float(v["max"])) for k, v in st.iterrows()}
    log("  (G) lastUpdate staleness at the sampled blocks (s): " + "; ".join(f"{k}: med {v['median']:.0f} max {v['max']:.0f}" for k, v in bugs["G_staleness_s"].items()))
    # (H) cherry-pick guards
    bugs["H_window_and_selection"] = dict(panel_first=str(grid.index[0].date()), panel_last=str(grid.index[-1].date()),
                                          selection_date=uni["selection_date"], selection_rule="top-N by supply at selection date, fixed",
                                          H_walk_forward=True, headline_is_combined_books=True)
    log(f"  (H) full window {grid.index[0].date()}..{grid.index[-1].date()}; venue set fixed at {uni['selection_date']} by supply then; "
        f"H walk-forward (no fixed-H headline); both books mandatory in the headline")
    # (I) DeFiLlama cross-check of the on-chain Aave/Compound USDC rates (scale/side)
    try:
        la = {d["timestamp"][:10]: d["apyBase"] for d in json.loads((DEFI / "defillama_aave_v3_usdc_eth_aa70268e.json").read_text())["data"]}
        lc = {d["timestamp"][:10]: d["apyBase"] for d in json.loads((DEFI / "defillama_compound_v3_usdc_eth_7da72d09.json").read_text())["data"]}
        sub = pan_ok[pan_ok["venue"].isin(["aave_v3_USDC", "compound_v3_USDC"])].copy()
        sub["key"] = sub["date"].dt.strftime("%Y-%m-%d")
        sub["llama"] = [la.get(k, np.nan) if v == "aave_v3_USDC" else lc.get(k, np.nan) for k, v in zip(sub["key"], sub["venue"])]
        ok = sub["llama"].notna()
        cor = sub[ok].groupby("venue").apply(lambda g: np.corrcoef(g["supply_apr"] * 100, g["llama"])[0, 1])
        mad = sub[ok].groupby("venue").apply(lambda g: (g["supply_apr"] * 100 - g["llama"]).abs().median())
        bugs["I_defillama_xcheck"] = {k: dict(corr=float(cor[k]), median_abs_diff_pp=float(mad[k])) for k in cor.index}
        log("  (I) on-chain instantaneous supply APR vs DeFiLlama apyBase (same day): " + "; ".join(f"{k}: corr {v['corr']:.3f}, med |diff| {v['median_abs_diff_pp']:.3f}pp" for k, v in bugs["I_defillama_xcheck"].items()))
    except Exception as e:  # noqa: BLE001
        bugs["I_defillama_xcheck"] = dict(error=repr(e))
        log(f"  (I) DeFiLlama cross-check unavailable: {e!r}")

    # ---------------- [8] verdict
    Hd = stats[HEADLINE_SCENARIO]["combined"]
    Hs = Hd["excess_vs_reactive"]
    Fq = Hd["fluke_quarter"]
    clears = bool(Hs["gate4"] and Fq["gate4_after_drop"])
    log("\n[8] VERDICT")
    log(f"  HEADLINE ({HEADLINE_SCENARIO}, combined books, projection-WF MINUS reactive(ii)): Sharpe {Hs['sharpe']:+.3f} CI[{Hs['sharpe_ci'][0]:+.3f},{Hs['sharpe_ci'][1]:+.3f}]  "
        f"PF {Hs['pf']:.3f} CI[{Hs['pf_ci'][0]:.3f},{Hs['pf_ci'][1]:.3f}]  gate4={'PASS' if Hs['gate4'] else 'FAIL'}  fluke(quarter)={'PASS' if Fq['gate4_after_drop'] else 'FAIL'}  "
        f"fluke(year)={'PASS' if Hd['fluke_year']['gate4_after_drop'] else 'FAIL'}")
    for tok in ("USDC", "WETH"):
        s = stats[HEADLINE_SCENARIO][tok]["excess_vs_reactive"]
        f = stats[HEADLINE_SCENARIO][tok]["fluke_quarter"]
        log(f"  [{tok}] excess over reactive: Sh {s['sharpe']:+.3f} CI[{s['sharpe_ci'][0]:+.3f},{s['sharpe_ci'][1]:+.3f}] PF {s['pf']:.3f} CI[{s['pf_ci'][0]:.3f},{s['pf_ci'][1]:.3f}] "
            f"gate4={'PASS' if s['gate4'] else 'FAIL'} fluke={'PASS' if f['gate4_after_drop'] else 'FAIL'}; ann net: WF {stats[HEADLINE_SCENARIO][tok]['ann_net_pct']['wf']:+.3f}% "
            f"react {stats[HEADLINE_SCENARIO][tok]['ann_net_pct']['react']:+.3f}% best-static {stats[HEADLINE_SCENARIO][tok]['ann_net_pct']['best_static']:+.3f}% "
            f"B&H {stats[HEADLINE_SCENARIO][tok]['ann_net_pct']['bh']:+.3f}%")
    for scen in ("optimistic", "pessimistic"):
        s = stats[scen]["combined"]["excess_vs_reactive"]
        f = stats[scen]["combined"]["fluke_quarter"]
        log(f"  {scen:12s} combined: Sh {s['sharpe']:+.3f} CI[{s['sharpe_ci'][0]:+.3f},{s['sharpe_ci'][1]:+.3f}] PF {s['pf']:.3f} CI[{s['pf_ci'][0]:.3f},{s['pf_ci'][1]:.3f}] "
            f"gate4={'PASS' if s['gate4'] else 'FAIL'} fluke={'PASS' if f['gate4_after_drop'] else 'FAIL'}")
    log(f"  CLEARS BAR (gate 4 AND fluke on the pre-registered graded series = EXCESS over benchmark ii, headline scenario): {clears}")
    log(f"\nrun finished in {time.time() - T0:.0f}s")

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (pd.Timestamp,)):
            return str(o)
        if isinstance(o, np.ndarray):
            return clean(o.tolist())
        return o

    res = dict(candidate="Forward-Projected Adaptive-Curve Lending Rate (Morpho Blue AdaptiveCurveIRM) vs reactive trailing-7d rotation",
               run_utc=str(pd.Timestamp.now("UTC")),
               preregistered=dict(N_USDC=N_USDC, N_WETH=N_WETH, H_SET=list(H_SET), WF_MIN_DAYS=WF_MIN_DAYS, H_DEFAULT=H_DEFAULT,
                                  K_MEAN=K_MEAN, H_MIN_DAYS_REACTIVE=H_MIN_DAYS_REACTIVE, DECISION_LAG=DECISION_LAG, BOOT_L=BOOT_L,
                                  BOOT_B=BOOT_B, SEED=SEED, headline=HEADLINE_SCENARIO, oos="calendar quarter (secondary: year)"),
               universe=uni, venues=venues, irm_constants_from_verified_source=consts, cost_scenarios=COST_SCENARIOS,
               gas_units=uq, stats=stats, diagnostics=diag, variants=variants, bug_checks=bugs, clears_bar=clears)
    RES_PATH.write_text(json.dumps(clean(res), indent=1))
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"results -> {RES_PATH}\nlog -> {LOG_PATH}")


# --------------------------------------------------------------------------- bug check B helper
def event_replication_crosscheck(venues: list[dict]) -> dict:
    """For each tracked Morpho market, take XCHECK_N_EVENTS real BorrowRateUpdate events spread over the
    span, read market()+rateAtTarget() at block E-1, accrue to ts(E) with this script's exact
    re-implementation, and compare with the event's (avgBorrowRate, rateAtTarget).  Also derive the
    utilisation implied by successive events via the update law and compare with market()."""
    if XCHECK_JSON.exists():
        return json.loads(XCHECK_JSON.read_text())
    ids = [v["id"] for v in venues if v["kind"] == "morpho"]
    head = int(rpc("eth_blockNumber", []), 16)
    span = np.linspace(19_100_000, head - 20_000, 12).astype(int)
    evs = []
    for id_ in ids:
        got = []
        for b in span:
            L = get_logs(IRM, int(b), int(b) + 9_999, [TOPIC_BORROW_RATE_UPDATE, id_])
            got.extend(L[:max(1, XCHECK_N_EVENTS // len(span))])
        for i, e in enumerate(got):
            got[i] = dict(id=id_, block=int(e["blockNumber"], 16), ts=int(e["blockTimestamp"], 16),
                          avg=int(e["data"][2:66], 16), rat=int(e["data"][66:130], 16), logIndex=int(e["logIndex"], 16))
        # keep the first event per block only (only the first accrual in a block calls the IRM)
        seen = set()
        for e in got:
            if (e["id"], e["block"]) not in seen:
                seen.add((e["id"], e["block"]))
                evs.append(e)
    calls = []
    for e in evs:
        calls.append(call(MORPHO, SEL["market"] + e["id"][2:], e["block"] - 1))
        calls.append(call(IRM, SEL["rateAtTarget"] + e["id"][2:], e["block"] - 1))
        calls.append(call(MORPHO, SEL["market"] + e["id"][2:], e["block"]))
        calls.append(call(IRM, SEL["rateAtTarget"] + e["id"][2:], e["block"]))
    res = rpc_batch(calls)
    n = len(evs)
    rat_exact = avg_exact = 0
    max_rel = 0.0
    util_diffs_pre, util_diffs_post = [], []
    n_post_moved = 0
    fit_x, fit_y = [], []
    rows = []
    for i, e in enumerate(evs):
        m0, r0, m1, r1 = res[4 * i: 4 * i + 4]
        if m0 is None or r0 is None:
            continue
        w = words(m0)
        rat0 = int(r0, 16)
        acc = morpho_accrue(w[0], w[1], w[2], w[3], w[4], w[5], rat0, e["ts"])
        ok_r = acc["rat"] == e["rat"]
        ok_a = acc["borrow_rate"] == e["avg"]
        rat_exact += ok_r
        avg_exact += ok_a
        if acc["borrow_rate"]:
            max_rel = max(max_rel, abs(acc["borrow_rate"] - e["avg"]) / max(e["avg"], 1))
        # path (a) vs path (b): utilisation implied by the successive-rateAtTarget ratio via the update
        # law must match market() at block E-1 (pre-event state, what the IRM actually saw) ...
        elapsed = e["ts"] - w[4]
        if rat0 > 0 and elapsed > 0 and MIN_RATE_AT_TARGET < e["rat"] < MAX_RATE_AT_TARGET:
            err_impl = math.log(e["rat"] / rat0) / (rat_to_apr(ADJUSTMENT_SPEED) * elapsed / SPY)
            u_impl = 0.9 + err_impl * (0.1 if err_impl > 0 else 0.9)
            u_pre = w[2] / w[0] if w[0] > 0 else 0.0
            util_diffs_pre.append(abs(u_impl - u_pre))
            # ... and the OFF-BY-ONE detector: at block E (post-event, post-tx) the balances have moved
            # whenever the tx was a supply/borrow/repay/withdraw, so the same comparison must FAIL there
            if m1 is not None:
                w1 = words(m1)
                u_post = w1[2] / w1[0] if w1[0] > 0 else 0.0
                util_diffs_post.append(abs(u_impl - u_post))
                n_post_moved += (abs(u_post - u_pre) > 1e-6)
            err_true = irm_err(w[0], w[2]) / WAD
            if abs(err_true) > 0.02:
                fit_x.append(err_true * elapsed / SPY)
                fit_y.append(math.log(e["rat"] / rat0))
        rows.append(dict(id=e["id"][:10], block=e["block"], ok_rat=bool(ok_r), ok_avg=bool(ok_a)))
    speed_fit = float(np.dot(fit_x, fit_y) / np.dot(fit_x, fit_x)) if fit_x else float("nan")
    pre = np.array(util_diffs_pre) if util_diffs_pre else np.array([np.nan])
    post = np.array(util_diffs_post) if util_diffs_post else np.array([np.nan])
    out = dict(n_events=n, n_markets=len(ids), rat_exact=int(rat_exact), avg_exact=int(avg_exact), avg_max_rel_err=float(max_rel),
               util_implied_max_abs_diff=float(np.nanmax(pre)), util_implied_median_abs_diff=float(np.nanmedian(pre)),
               n_util_pairs=len(util_diffs_pre),
               offby1_post_state_median_abs_diff=float(np.nanmedian(post)), offby1_post_state_frac_gt_1e4=float(np.nanmean(post > 1e-4)),
               offby1_events_where_tx_moved_balances=int(n_post_moved),
               speed_fit_per_yr=speed_fit, n_fit=len(fit_x), sample=rows[:20])
    XCHECK_JSON.write_text(json.dumps(out))
    return out


if __name__ == "__main__":
    main()
