#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: Closed-Form Leveraged LST Loop on Morpho Blue (wstETH/WETH primary, weETH/WETH
secondary, wstETH/USDC stable-loan arm reported separately).

Source
------
Baude, Danos & El Khalloufi, "Leveraged positions on decentralized lending platforms",
arXiv:2601.14005 (v1 20 Jan 2026, v2 24 Aug 2026, q-fin.MF).  Verified live on arxiv.org on
2026-09-09: convex formulation of "loopy" leveraged staking positions, closed-form optimal leverage
under linear / kinked / Morpho AdaptiveCurve rate curves; their own backtest on "the largest Morpho
wstETH/WETH markets" (Ethereum and Base), 1 Jan - 1 Apr 2025, reports up to 6.2% APY levered vs
3.1% unleveraged, "strongly dependent on position size and rebalancing frequency".

Mechanism (single Morpho Blue market, collateral = LST, loan = its underlying)
-----------------------------------------------------------------------------
  levered net yield  y(L) = L * y_stake  -  (L-1) * r_borrow(u + (L-1) E / S)      (ETH numeraire)
  where y_stake is the LST's redemption-rate accrual (wstETH.stEthPerToken growth -- NOT the market
  price ratio), r_borrow is the market's OWN deterministic AdaptiveCurveIRM curve evaluated at the
  POST-impact utilisation (the position's own borrow flow raises u), and L is bounded by the market's
  on-chain LLTV (0.945 / 0.86 / 0.965 -- read from CreateMarket events, not from memory).
  The value of the LEVERAGE DECISION is the excess over holding the same capital in unlevered LST:
  e(L) = (L-1) * (y_stake - r_borrow(post-impact)).  That excess is the graded series: an unlevered
  wstETH position accrues monotonically in ETH terms, so grading the absolute levered return would
  make ANY rule look CONFIRMED.  The headline is therefore "does levering add value over simply
  holding wstETH", which is precisely the paper's 6.2%-vs-3.1% claim.

Pre-registered rule (nothing tuned on the data; every parameter fixed before the first run)
----------------------------------------------------------------------------------------
  Daily at the 23:00 UTC block t, using only chain state as of t:
   (1) u_t, S_t, B_t, rateAtTarget_t of the market (exact integer accrual to the block, copied from the
       sibling Morpho script); r_borrow(X) for an extra borrow X is rateAtTarget * curve(err((B+X)/S)),
       and over the pre-registered horizon H_HOLD the position's own utilisation push also DRIFTS
       rateAtTarget at ADJUSTMENT_SPEED (50/yr) -- both are charged (path-average over H_HOLD).  The
       market's own future rateAtTarget path absent the position is taken as a martingale (current
       value) -- the sibling projection candidate showed the fixed-u drift projection adds nothing;
       the fixed-u drift variant is run as a sensitivity only.
   (2) y_hat_stake(t) = trailing K_ACC-day mean of ln(stEthPerToken_t / stEthPerToken_{t-1}) * 365
       (weETH: getRate()), observations <= t only.
   (3) L* = argmax_L (L-1) * (y_hat - r_bar(L)) on a 0.01 grid, 1 <= L <= 1/(1 - LLTV*SAFETY), and
       (L-1) E <= LIQ_FRAC * (S-B) (a borrow larger than free liquidity reverts).
   (4) Open at L* iff e(L*) * E * H_HOLD/365 > round-trip cost (lever gas + delever gas + DEX fee and
       impact both ways, all as of t).  (5) While holding: exit iff e(L_held) * E * H_HOLD/365 <
       -(exit cost); re-lever to L* iff |L* - L_held| >= DL_MIN and the H_HOLD-gain over the held
       leverage exceeds the adjustment cost.  H_HOLD is the pre-registered amortisation AND projection
       horizon (30 d, the confirmed rotation script's H_MIN_DAYS); DL_MIN = 0.5.
   (6) Forced deleverage: health = N * P_oracle * LLTV / D uses the market's OWN oracle price() as of
       t (it is Chainlink-linked, NOT the redemption rate -- verified: oracle/stEthPerToken ratio moves
       1.0046 -> 0.9994 -> 0.9996 across the sample), so an LST market discount is a real liquidation
       channel.  health < 1 -> Morpho liquidation with the contract's liquidation incentive factor
       LIF = min(1.15, 1/(0.3*LLTV + 0.7)); health < 1 + HF_BUF -> voluntary full delever at the day's
       DEX market price plus fee, impact and gas.
  Accounting is mark-to-MARKET (Uniswap v3 wstETH/WETH 0.01% pool slot0 at the daily block; the
  discount to redemption is therefore realised P&L) in the loan asset; debt compounds with the
  market's REALISED borrow-share index (totalBorrowAssets / totalBorrowShares between consecutive
  blocks, exact) scaled by the position's own deterministic rate multiplier.

Cost model (HFM_COST_SCENARIOS pattern; optimistic / typical / pessimistic all disclosed)
--------------------------------------------------------------------------------------
  * Gas units: REAL gasUsed of REAL Morpho lever / delever bundle transactions (receipts whose logs
    contain SupplyCollateral+Borrow, resp. Repay+WithdrawCollateral, on the tracked markets) measured
    fresh here from eth_getLogs + eth_getTransactionReceipt in the sibling's 10 scanned epochs.
  * Gas price: real baseFeePerGas at the 23:00 UTC block (data/morpho_blue/eth_basefee_daily_2300utc
    _morpho.csv, same blocks as the panel) + scenario tip; pessimistic uses the trailing-30d p90.
  * DEX: Uniswap v3 pool fee() read on-chain (wstETH/WETH 0.01%, weETH/WETH 0.05%) + QuoterV2 impact
    grid quoted live at run time for 1..2000 ETH (impact is today's liquidity; pessimistic doubles it).
    USDC arm: USDC->WETH hop reuses the sibling UIP script's live QuoterV2 grid (data/defi_uip_loop/
    quoter_grid.json), disclosed.
  * Self-impact: the contract's deterministic response (instantaneous curve step + rateAtTarget drift)
    in EVERY scenario; optimistic halves it (crowd-out by rate-sensitive borrowers), typical and
    pessimistic charge it in full.
  * Capital: 100 ETH in every scenario (~USD 250k, the sibling's typical size); a size sweep
    (10..1000 ETH) is reported separately because the paper itself flags size dependence.

Rigor gate (identical to the FX project's)
------------------------------------------
  1 strictly causal (decision at t uses block-t state; synthetic-injection + peek checks);
  2 full span Feb-2024..Sep-2026 (950 daily rows, 10x the paper's 90-day window), real costs;
  3 OOS by CALENDAR QUARTER (primary; the span covers only 3 partial calendar years) and by year;
  4 95% moving-block bootstrap CI (L=30, B=5000) on annualised Sharpe and PF of the graded excess
    series; CONFIRMED-eligible only if PF CI low > 1 and Sharpe CI low > 0;
  5 fluke: drop the best quarter (and, secondarily, the best year), gate 4 must still hold;
  6 explicit bug-class checks A-J logged at the end.

Reused vs built fresh (disclosed)
---------------------------------
  * COPIED with attribution (not imported: the sibling modules run top-level setup):
    RPC/batch helpers, exact Morpho/IRM integer math, float curve helpers, sharpe_pf /
    block_bootstrap / gate4 / summarise / by_period / fluke_check from
    paper_candidate_morpho_adaptive_curve_rate_projection.py (itself descending from
    paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py); the keccak-selector pattern
    from fetch_aave_v3_reserve_config.py; SwapModel shape from the UIP carry-loop script.
  * DATA reused: data/morpho_blue/daily_panel_raw.csv (cross-checked bit-for-bit against a fresh
    market() fetch here), create_market_events.json, irm_sourcify.json, basefee CSV, scanned-epoch
    ranges; data/defi_uip_loop/quoter_grid.json (USDC->WETH impact only).
  * BUILT FRESH: LST accrual series, borrow-share index, oracle price series, DEX price series,
    lever/delever gas receipts, the leverage engine, and every result below.
  * Nothing from applications/problem7_statarb_* applies.

RESULT (run 2026-09-09, 950 daily rows 2024-02-01..2026-09-07, 100 ETH capital) -- DOES NOT CLEAR BAR
--------------------------------------------------------------------------------------------------
  * Pre-registered headline (panel market wst94_a, typical costs): Sharpe -1.13 CI[-2.64,+0.04], PF 0.61
    CI[0.24,1.02]; 31 round trips, 129 days levered, -3.73 ETH.  Decomposition: accrual +3.77, discount
    +0.07, interest -2.27, costs -5.30 ETH -> a real but thin carry (~1.2%/yr spread in 2024H1) eaten by the
    rule's own churn.  The rule never levers after 2024Q3 on that market (borrow > staking; the market also
    drained from ~10k to 16 WETH).  Fluke: drop 2024Q2 -> PF 0.34 CI[0.16,0.51].  All 6 arms x 3 scenarios FAIL.
  * The paper's "largest wstETH/WETH markets" are wst965_b (~33k WETH, exchange-rate oracle) and wst94_b, NOT
    the panel market.  Their infinitesimal-position gross spread (y_stake - r_borrow observed) was +2.9%/+2.5%
    in 2024Q1, ~+2% in 2024Q2 and only 0-0.9%/yr since; the paper's 6.2%-vs-3.1% replicates as a GROSS,
    cost-free, size-free number on wst965_b over its own window (+5.45% at L_max) and nowhere else.
  * At OBSERVED rates (paper-style, no self-impact) a rebalanced constant-L loop earns +1 to +3 ETH/yr on
    100 ETH: wst94_b L=3 passes gate 4 (PF 1.196 CI[1.026,1.400], Sh 0.91 CI[0.13,1.83]) but FAILS the
    fluke check (drop 2024Q2 -> PF CI low 0.985); wst965_b L=3/7.6 PF 1.07-1.13 (CI low 0.91-0.97) FAIL.
    Charging the contract's own deterministic response to a 100 ETH borrow (u pushed onto the steep
    branch above the 0.9 target: +30% rate per 1% of u) removes the spread; the no-crowd-out limit of that
    model saturates the IRM for long holds (the -107 ETH always-on benchmarks are that artefact and are
    NOT a market outcome).  The truth lies between the two bounds; no configuration survives the gate at
    any self-impact fraction > 0, and the only post-hoc pass (wst94_b, monthly cadence, no self-impact)
    is a single-market buy-and-hold that assumes the position does not move a 7-12k WETH market.
  * Size: 10-100 ETH behave alike (-1.2 to -1.5%/yr); 300-1000 ETH cannot be exited on the DEX (QuoterV2:
    1000 wstETH -> 421 bp, 2000 -> pool exhausted) -- the Lido withdrawal queue is not modelled.
  * weETH/WETH (both markets) and wstETH/USDC: the rule never levers (borrow rate above staking on
    essentially every day); zero P&L.
  * Overlap note: not the UIP carry loop in different clothes (return source is PoS yield in ETH, no FX
    risk), but it fails for the same structural reason -- a sub-1%/yr carry cannot pay on-chain round-trip
    costs plus the position's own rate impact.

Usage:  python paper_candidate_morpho_leveraged_lst_loop.py [--refresh-onchain] [--refresh-units]
        [--refresh-quoter] [--quick]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from Crypto.Hash import keccak

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
MB = ROOT / "data" / "morpho_blue"
DATA = ROOT / "data" / "morpho_lst_loop"
DATA.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_morpho_leveraged_lst_loop"
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "morpho_leveraged_lst_loop_log.txt"
RES_PATH = OUT / "morpho_leveraged_lst_loop_results.json"

PANEL_CSV = MB / "daily_panel_raw.csv"
BASEFEE_CSV = MB / "eth_basefee_daily_2300utc_morpho.csv"
CREATE_JSON = MB / "create_market_events.json"
IRM_SRC_JSON = MB / "irm_sourcify.json"
UNITS_RANGES_JSON = MB / "gas_units_scanned_ranges_morpho_weth.json"
UIP_QUOTER_JSON = ROOT / "data" / "defi_uip_loop" / "quoter_grid.json"

ONCHAIN_CSV = DATA / "daily_onchain_lst_loop.csv"
QUOTER_JSON = DATA / "quoter_grid_lst.json"
UNITS_CSV = DATA / "gas_units_loop_receipts.csv"
UNITS_DONE_JSON = DATA / "gas_units_loop_scanned.json"

# --------------------------------------------------------------------------- chain constants
RPC = "https://rpc.mevblocker.io"          # free, keyless ARCHIVE eth_call + eth_getLogs (verified by the sibling 2026-09-08 and here)
MORPHO = "0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb".lower()
IRM = "0x870aC11D48B15DB9a138Cf899d20F13F79Ba00BC".lower()
WSTETH = "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0".lower()
WEETH = "0xCd5fE23C85820F7B72D0926FC9b05b43E359b7ee".lower()
WETH = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2".lower()
USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48".lower()
UNI_FACTORY = "0x1F98431c8aD98523631AE4a59f267346ea31F984".lower()
QUOTER_V2 = "0x61fFE014bA17989E743c5F6cB21bF9697530B21e".lower()
WAD = 10**18
SPY = 31_536_000
# AdaptiveCurveIrm constants as deployed (COPIED from the sibling; asserted against the Sourcify source in main)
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
SPEED_YR = 50.0
C_STEEP = 4.0
RAT_MIN_YR = 0.001
RAT_MAX_YR = 2.0
LIF_BETA = 0.3            # Morpho LIQUIDATION_CURSOR = 0.3e18
LIF_MAX = 1.15            # Morpho MAX_LIQUIDATION_INCENTIVE_FACTOR = 1.15e18

# Tracked markets (ids/oracles/lltv from data/morpho_blue/create_market_events.json -- asserted in main)
MARKETS = {
    "wst94_a":   dict(id="0xc54d7acf14de29e0e5527cabd7a576506870346a78a11a6762e2cca66322ec41", coll="wstETH", loan="WETH", lltv=0.945, label="wstETH/WETH lltv94.5 (panel, paper's market)"),
    "wst94_b":   dict(id="0xd0e50cdac92fe2172043f5e0c36532c6369d24947e40968f34a5e8819ca9ec5d", coll="wstETH", loan="WETH", lltv=0.945, label="wstETH/WETH lltv94.5 (b)"),
    "wst965_a":  dict(id="0x27dc2546042d49c948772a38432849a60fdb41f26af32fac42336f2278591296", coll="wstETH", loan="WETH", lltv=0.965, label="wstETH/WETH lltv96.5 (a)"),
    "wst965_b":  dict(id="0xb8fc70e82bc5bb53e773626fcc6a23f7eefa036918d7ef216ecfb1950a94a85e", coll="wstETH", loan="WETH", lltv=0.965, label="wstETH/WETH lltv96.5 (b)"),
    "wst94_c":   dict(id="0x04951431341b022886954b9d99310ac2f738eb69fe5b4408042f0b505c9ef302", coll="wstETH", loan="WETH", lltv=0.945, label="wstETH/WETH lltv94.5 (c, Oct-2025)"),
    "weeth86_a": dict(id="0x698fe98247a40c5771537b5786b2f3f9d78eb487b4ce4d75533cd0e94d88a115", coll="weETH", loan="WETH", lltv=0.86, label="weETH/WETH lltv86 (panel)"),
    "weeth86_b": dict(id="0x90f336c58b38a736508e12102b09b58edbb8fb3b149b380e441d45992d3c7b58", coll="weETH", loan="WETH", lltv=0.86, label="weETH/WETH lltv86 (b)"),
    "weeth945":  dict(id="0x37e7484d642d90f14451f1910ba4b7b8e4c3ccdd0ec28f8b2bdb35479e472ba7", coll="weETH", loan="WETH", lltv=0.945, label="weETH/WETH lltv94.5"),
    "wstusdc86": dict(id="0xb323495f7e4148be5643a4ea4a8221eef163e4bccfdedc2a6f4696baacbc86cc", coll="wstETH", loan="USDC", lltv=0.86, label="wstETH/USDC lltv86 (stable loan)"),
}
PANEL_KEY = {"wst94_a": "morpho_wstETH/WETH_lltv94", "weeth86_a": "morpho_weETH/WETH_lltv86", "wstusdc86": "morpho_wstETH/USDC_lltv86"}
DEC = {"WETH": 18, "USDC": 6, "wstETH": 18, "weETH": 18}
POOLS = {"wstETH": dict(tokens=(WSTETH, WETH), fee=100), "weETH": dict(tokens=(WEETH, WETH), fee=500)}

# --------------------------------------------------------------------------- PRE-REGISTRATION (fixed before the first run)
K_ACC = 7                  # trailing window (days) for the staking-accrual estimate
K_ACC_SENS = 30
H_HOLD = 30.0              # amortisation + projection horizon (days) -- confirmed rotation script's H_MIN_DAYS
SAFETY = 0.90              # max LTV = SAFETY * LLTV  ->  L_max = 1 / (1 - SAFETY*LLTV)
HF_BUF = 0.03              # voluntary delever if health < 1 + HF_BUF
DL_MIN = 0.5               # minimum leverage change that triggers a re-lever
LIQ_FRAC = 0.95            # at most this fraction of free liquidity (S-B) may be borrowed
L_STEP = 0.01
CAPITAL_ETH = 100.0        # equity (ETH) in every scenario
SIZE_SWEEP = (10.0, 30.0, 100.0, 300.0, 1000.0)
WARMUP_START = "2024-01-01"
PANEL_START = "2024-02-01"
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_SENS = (10, 60)
BOOT_CHUNK = 500
SEED = 20260909
UNITS_MIN_PER_YEAR = 5
UNITS_MAX_PER_EPOCH = 120
QUOTE_SIZES_ETH = [1, 5, 10, 25, 50, 100, 200, 300, 500, 750, 1000, 2000]
PAPER_WINDOW = ("2025-01-01", "2025-04-01")
DEX_SANITY = 0.05          # pool prices further than this from the redemption rate are uninitialised-pool artefacts
COST_SCENARIOS = {
    # units_q: quantile of measured lever/delever gasUsed; basefee: "day" | "p90_30d"; tip_gwei; impact_frac: DEX impact
    # multiplier (fees always full); self_frac: fraction of the contract's deterministic self-impact charged.
    "optimistic":  dict(units_q=0.25, basefee="day",     tip_gwei=0.0, impact_frac=0.5, self_frac=0.5),
    "typical":     dict(units_q=0.50, basefee="day",     tip_gwei=1.0, impact_frac=1.0, self_frac=1.0),
    "pessimistic": dict(units_q=0.75, basefee="p90_30d", tip_gwei=2.0, impact_frac=2.0, self_frac=1.0),
}
HEADLINE_SCENARIO = "typical"
HEADLINE_ARM = "wst94_a"

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# --------------------------------------------------------------------------- keccak selectors (computed, never from memory)
def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


assert k256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", "keccak-256 broken"


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


def topic(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()


SEL = {s: selector(s) for s in [
    "stEthPerToken()", "getStETHByWstETH(uint256)", "getRate()", "getEETHByWeETH(uint256)",
    "market(bytes32)", "rateAtTarget(bytes32)", "price()", "slot0()", "fee()", "token0()", "token1()", "liquidity()",
    "getPool(address,address,uint24)", "quoteExactInputSingle((address,address,uint256,uint24,uint160))",
]}
TOPIC_BORROW = topic("Borrow(bytes32,address,address,address,uint256,uint256)")
TOPIC_REPAY = topic("Repay(bytes32,address,address,uint256,uint256)")
TOPIC_SUPPLY_COLL = topic("SupplyCollateral(bytes32,address,address,uint256)")
TOPIC_WITHDRAW_COLL = topic("WithdrawCollateral(bytes32,address,address,address,uint256)")
assert SEL["market(bytes32)"] == "0x5c60e39a" and SEL["rateAtTarget(bytes32)"] == "0x01977b57", "selector mismatch vs sibling's verified values"


# --------------------------------------------------------------------------- RPC helpers (COPIED: sibling Morpho script; batch semantics adapted)
_sess = requests.Session()
_sess.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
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
            return r.json()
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
    """Batched JSON-RPC in order.  An item that the node answers with an *error* (e.g. execution
    reverted because the contract did not exist yet) is returned as None WITHOUT per-item retries;
    only items that received no answer at all are retried individually."""
    out = [None] * len(calls)
    answered = [False] * len(calls)
    for c0 in range(0, len(calls), chunk):
        sub = calls[c0:c0 + chunk]
        payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(sub)]
        for attempt in range(8):
            j = _post(payload, retries=3)
            if isinstance(j, list) and len(j) == len(sub):
                for item in j:
                    i = item.get("id")
                    if i is None:
                        continue
                    if "result" in item and item["result"] is not None:
                        out[c0 + i] = item["result"]
                        answered[c0 + i] = True
                    elif "error" in item:
                        answered[c0 + i] = True
                if all(answered[c0:c0 + len(sub)]):
                    break
            time.sleep(min(2.0 * (attempt + 1), 20))
        for i in range(len(sub)):
            if not answered[c0 + i]:
                try:
                    out[c0 + i] = rpc(sub[i][0], sub[i][1], retries=3)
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


def words(hexdata: str) -> list[int]:
    h = hexdata[2:] if hexdata.startswith("0x") else hexdata
    return [int(h[i:i + 64], 16) for i in range(0, len(h) - len(h) % 64, 64)]


def pad32(x) -> str:
    if isinstance(x, str):
        return x[2:].lower().rjust(64, "0")
    return format(int(x), "064x")


def call(to: str, data: str, block):
    return ("eth_call", [{"to": to, "data": data}, hex(block) if isinstance(block, int) else block])


# --------------------------------------------------------------------------- exact contract math (COPIED: sibling Morpho script, bit-for-bit verified there)
def tdiv(a: int, b: int) -> int:
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def w_exp(x: int) -> int:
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
    elapsed = ts - last_update
    if elapsed <= 0 or last_update == 0:
        return dict(S=S, Sh=Sh, B=B, Bsh=Bsh, rat=start_rat, borrow_rate=None, interest=0)
    br, end_rat = irm_borrow_rate(S, B, last_update, start_rat, ts)
    interest = (B * w_taylor_compounded(br, elapsed)) // WAD
    B2 = B + interest
    S2 = S + interest
    Sh2 = Sh
    if fee != 0:
        fee_amount = (interest * fee) // WAD
        fee_shares = (fee_amount * (Sh + VIRTUAL_SHARES)) // ((S2 - fee_amount) + VIRTUAL_ASSETS)
        Sh2 = Sh + fee_shares
    return dict(S=S2, Sh=Sh2, B=B2, Bsh=Bsh, rat=end_rat, borrow_rate=br, interest=interest)


def rat_to_apr(x) -> float:
    return float(x) * SPY / WAD


# --------------------------------------------------------------------------- float curve (COPIED: sibling) + loop projection (fresh)
def err_of_u(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return (u - 0.9) / 0.1 if u > 0.9 else (u - 0.9) / 0.9


def curve_mult(err: float) -> float:
    return (1.0 - 1.0 / C_STEEP) * err + 1.0 if err < 0 else (C_STEEP - 1.0) * err + 1.0


def path_avg_rat(rat0: float, k: float, T: float) -> float:
    """Path-average over [0,T] (years) of clip(rat0 * exp(k t), MIN, MAX); clamp applied inside."""
    rat0 = min(max(rat0, RAT_MIN_YR), RAT_MAX_YR)
    if abs(k) < 1e-12 or T <= 0:
        return rat0
    bnd = RAT_MAX_YR if k > 0 else RAT_MIN_YR
    t_star = max(0.0, math.log(bnd / rat0) / k)
    if t_star >= T:
        integ = rat0 / k * (math.exp(k * T) - 1.0)
    else:
        integ = rat0 / k * (math.exp(k * t_star) - 1.0) + bnd * (T - t_star)
    return integ / T


def proj_borrow_apr_vec(rat_eff: float, u_obs: float, Xs: np.ndarray, S: float, B: float, f: float, H_days: float, base_drift: bool) -> np.ndarray:
    """H-day path-average borrow APR a position borrowing X (loan units, vector) faces on a market with
    supply S, borrow B, observed utilisation u_obs and effective rateAtTarget rat_eff.  f = fraction of
    the contract's deterministic self-impact charged (instantaneous curve step AND rateAtTarget drift).
    base_drift=False: the market's own rateAtTarget path is a martingale (pre-registered);
    True: sibling-style fixed-u drift (sensitivity).  Vectorised twin of path_avg_rat (clamp inside)."""
    Xs = np.asarray(Xs, dtype=float)
    if S <= 0:
        return np.full(Xs.shape, np.nan)
    u_new = np.clip((B + Xs) / S, 0.0, 1.0)
    e0 = err_of_u(u_obs)
    e1 = np.where(u_new > 0.9, (u_new - 0.9) / 0.1, (u_new - 0.9) / 0.9)
    k = SPEED_YR * ((e0 if base_drift else 0.0) + f * (e1 - e0))
    m0 = curve_mult(e0)
    m1 = np.where(e1 < 0, (1.0 - 1.0 / C_STEEP) * e1 + 1.0, (C_STEEP - 1.0) * e1 + 1.0)
    mult = m0 + f * (m1 - m0)
    T = H_days / 365.0
    rat0 = min(max(rat_eff, RAT_MIN_YR), RAT_MAX_YR)
    small = np.abs(k) < 1e-12
    ks = np.where(small, 1.0, k)
    bnd = np.where(k > 0, RAT_MAX_YR, RAT_MIN_YR)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        t_star = np.maximum(0.0, np.log(bnd / rat0) / ks)
        full = rat0 / ks * (np.exp(ks * T) - 1.0)
        clipped = rat0 / ks * (np.exp(ks * np.minimum(t_star, T)) - 1.0) + bnd * np.maximum(T - t_star, 0.0)
        integ = np.where(t_star >= T, full, clipped)
    integ = np.where(small, rat0 * T, integ)
    return integ / T * mult


def proj_borrow_apr(rat_eff: float, u_obs: float, X: float, S: float, B: float, f: float, H_days: float, base_drift: bool) -> float:
    return float(proj_borrow_apr_vec(rat_eff, u_obs, np.array([X]), S, B, f, H_days, base_drift)[0])


# --------------------------------------------------------------------------- data: grid, panel, market meta
def load_grid() -> pd.DataFrame:
    g = pd.read_csv(BASEFEE_CSV)
    g["date"] = pd.to_datetime(g["date"], utc=True)
    g = g[(g["date"] >= pd.Timestamp(WARMUP_START, tz="UTC"))].set_index("date").sort_index()
    return g


def load_market_meta() -> dict:
    ev = json.loads(CREATE_JSON.read_text())
    by_id = {e["id"].lower(): e for e in ev}
    meta = {}
    for key, m in MARKETS.items():
        e = by_id[m["id"].lower()]
        lltv = int(e["lltv"]) / 1e18
        assert abs(lltv - m["lltv"]) < 1e-12, f"{key}: LLTV on chain {lltv} != {m['lltv']}"
        assert e["irm"].lower() == IRM, f"{key}: IRM is not AdaptiveCurveIrm"
        assert e["loanToken"].lower() == {"WETH": WETH, "USDC": USDC}[m["loan"]], key
        assert e["collateralToken"].lower() == {"wstETH": WSTETH, "weETH": WEETH}[m["coll"]], key
        meta[key] = dict(m, oracle=e["oracle"].lower(), create_block=int(e["block"]), lltv=lltv,
                         lif=min(LIF_MAX, 1.0 / (LIF_BETA * lltv + (1.0 - LIF_BETA))))
    return meta


# --------------------------------------------------------------------------- data: fresh daily on-chain fetch (resumable)
def fetch_daily_onchain(grid: pd.DataFrame, meta: dict, refresh: bool) -> pd.DataFrame:
    oracles = sorted({m["oracle"] for m in meta.values()})
    have = None
    if ONCHAIN_CSV.exists() and not refresh:
        have = pd.read_csv(ONCHAIN_CSV, dtype=str)
        have["date"] = pd.to_datetime(have["date"], utc=True)
    done = set(have["date"].dt.strftime("%Y-%m-%d")) if have is not None else set()
    todo = [d for d in grid.index if d.strftime("%Y-%m-%d") not in done]
    rows = [] if have is None else have.to_dict("records")
    if todo:
        # resolve pools on-chain from the factory (never from memory)
        pool_addr = {}
        for coll, p in POOLS.items():
            a = "0x" + rpc(*call(UNI_FACTORY, SEL["getPool(address,address,uint24)"] + pad32(p["tokens"][0]) + pad32(p["tokens"][1]) + pad32(p["fee"]), "latest"))[-40:]
            t0 = "0x" + rpc(*call(a, SEL["token0()"], "latest"))[-40:]
            fee = int(rpc(*call(a, SEL["fee()"], "latest")), 16)
            assert fee == p["fee"], (coll, fee)
            pool_addr[coll] = dict(address=a, token0=t0.lower(), fee=fee)
            log(f"  Uniswap v3 pool {coll}/WETH fee {fee}: {a} token0={t0}")
        (DATA / "pools.json").write_text(json.dumps(pool_addr, indent=1))
        log(f"  sampling {len(todo)} days x {2 + 2 * len(meta) + len(oracles) + 2} calls via batched archive eth_call ({RPC}) ...")
        t0_ = time.time()
        DAYS_PER_BATCH = 3
        for c0 in range(0, len(todo), DAYS_PER_BATCH):
            days = todo[c0:c0 + DAYS_PER_BATCH]
            calls, spans = [], []
            for d in days:
                blk = int(grid.loc[d, "block"])
                cs = [call(WSTETH, SEL["stEthPerToken()"], blk), call(WEETH, SEL["getRate()"], blk)]
                for key, m in meta.items():
                    cs.append(call(MORPHO, SEL["market(bytes32)"] + m["id"][2:], blk))
                    cs.append(call(IRM, SEL["rateAtTarget(bytes32)"] + m["id"][2:], blk))
                for o in oracles:
                    cs.append(call(o, SEL["price()"], blk))
                for coll in POOLS:
                    cs.append(call(pool_addr[coll]["address"], SEL["slot0()"], blk))
                spans.append((d, blk, int(grid.loc[d, "block_ts"]), len(calls), len(cs)))
                calls.extend(cs)
            res = rpc_batch(calls)
            for d, blk, ts, off, n in spans:
                r = res[off:off + n]
                row = dict(date=d.strftime("%Y-%m-%d"), block=blk, block_ts=ts,
                           spt=str(int(r[0], 16)) if r[0] else "", weeth_rate=str(int(r[1], 16)) if r[1] else "")
                p = 2
                for key in meta:
                    mk, rat = r[p], r[p + 1]
                    p += 2
                    if mk and len(mk) >= 2 + 64 * 6:
                        w = words(mk)
                        for nm, v in zip(("S", "Sh", "B", "Bsh", "lu", "fee"), w[:6]):
                            row[f"{key}_{nm}"] = str(v)
                    else:
                        for nm in ("S", "Sh", "B", "Bsh", "lu", "fee"):
                            row[f"{key}_{nm}"] = ""
                    if rat:
                        ri = int(rat, 16)
                        if ri >= 2**255:
                            ri -= 2**256
                        row[f"{key}_rat"] = str(ri)
                    else:
                        row[f"{key}_rat"] = ""
                for o in oracles:
                    v = r[p]
                    p += 1
                    row[f"orc_{o}"] = str(int(v, 16)) if v and len(v) >= 66 else ""
                for coll in POOLS:
                    v = r[p]
                    p += 1
                    row[f"slot0_{coll}"] = str(words(v)[0]) if v and len(v) >= 66 else ""
                rows.append(row)
            if (c0 // DAYS_PER_BATCH) % 20 == 0 or c0 + DAYS_PER_BATCH >= len(todo):
                pd.DataFrame(rows).to_csv(ONCHAIN_CSV, index=False)
                log(f"    {min(c0 + DAYS_PER_BATCH, len(todo))}/{len(todo)} days  {time.time() - t0_:.0f}s")
        pd.DataFrame(rows).to_csv(ONCHAIN_CSV, index=False)
    df = pd.read_csv(ONCHAIN_CSV, dtype=str)
    df["date"] = pd.to_datetime(df["date"], utc=True)
    return df.sort_values("date").reset_index(drop=True)


def fetch_quoter(refresh: bool) -> dict:
    if QUOTER_JSON.exists() and not refresh:
        return json.loads(QUOTER_JSON.read_text())
    head = int(rpc("eth_blockNumber", []), 16)
    hdr = rpc("eth_getBlockByNumber", [hex(head), False])
    ts = int(hdr["timestamp"], 16)
    pools = json.loads((DATA / "pools.json").read_text())
    q = dict(block=head, block_time_utc=pd.Timestamp(ts, unit="s", tz="UTC").isoformat(), sizes_eth=QUOTE_SIZES_ETH, routes={}, pools=pools)
    for coll, p in POOLS.items():
        tok = p["tokens"][0]
        for tin, tout, name in ((tok, WETH, f"{coll}->WETH"), (WETH, tok, f"WETH->{coll}")):
            calls = [call(QUOTER_V2, SEL["quoteExactInputSingle((address,address,uint256,uint24,uint160))"] + pad32(tin) + pad32(tout)
                          + pad32(int(s * 10**18)) + pad32(p["fee"]) + "0" * 64, head) for s in QUOTE_SIZES_ETH]
            res = rpc_batch(calls)
            px = [(int(r[2:66], 16) / 1e18 / s) if r and len(r) >= 66 else np.nan for s, r in zip(QUOTE_SIZES_ETH, res)]
            base = px[0]
            q["routes"][name] = dict(fee=p["fee"], fee_frac=p["fee"] / 1e6, px_per_unit=px,
                                     impact_bps=[float((1 - x / base) * 1e4) if np.isfinite(x) else None for x in px])
            log(f"  quoter {name}: fee {p['fee']}  impact bps at {QUOTE_SIZES_ETH}: "
                + ", ".join(f"{b:.1f}" if b is not None else "nan" for b in q["routes"][name]["impact_bps"]))
    QUOTER_JSON.write_text(json.dumps(q, indent=1))
    return q


def measure_loop_units(meta: dict, refresh: bool) -> pd.DataFrame:
    """REAL gasUsed of REAL Morpho lever/delever bundle transactions on the tracked markets.
    Borrow / Repay logs with topic1 in the tracked market ids (sibling's 10 scanned epochs) -> receipts;
    class: 'lever' (SupplyCollateral+Borrow in one tx), 'delever' (Repay+WithdrawCollateral), else simple."""
    ranges = json.loads(UNITS_RANGES_JSON.read_text())
    have = None
    scanned = []
    if UNITS_CSV.exists() and not refresh:
        have = pd.read_csv(UNITS_CSV)
        if UNITS_DONE_JSON.exists():
            scanned = json.loads(UNITS_DONE_JSON.read_text())
    rows = [] if have is None else have.to_dict("records")
    ids = [m["id"].lower() for m in meta.values()]
    id2key = {m["id"].lower(): k for k, m in meta.items()}
    for ed, b0, b1 in ranges:
        if ed in scanned:
            continue
        t0 = time.time()
        got = 0
        for tp, nm in ((TOPIC_BORROW, "borrow"), (TOPIC_REPAY, "repay")):
            logs_ = get_logs(MORPHO, b0, b1, [tp, ids])
            txs = list(dict.fromkeys(l["transactionHash"] for l in logs_))
            if len(txs) > UNITS_MAX_PER_EPOCH:      # evenly spaced sample across the window (no start-of-window bias)
                sel_idx = np.linspace(0, len(txs) - 1, UNITS_MAX_PER_EPOCH).round().astype(int)
                txs = [txs[i] for i in sel_idx]
            rc = rpc_batch([("eth_getTransactionReceipt", [h]) for h in txs]) if txs else []
            for h, r in zip(txs, rc):
                if not r:
                    continue
                evs = set()
                mids = set()
                for lg in r.get("logs", []):
                    if (lg.get("address") or "").lower() != MORPHO or not lg.get("topics"):
                        continue
                    t = lg["topics"][0].lower()
                    if t in (TOPIC_BORROW, TOPIC_REPAY, TOPIC_SUPPLY_COLL, TOPIC_WITHDRAW_COLL):
                        evs.add({TOPIC_BORROW: "B", TOPIC_REPAY: "R", TOPIC_SUPPLY_COLL: "SC", TOPIC_WITHDRAW_COLL: "WC"}[t])
                        if len(lg["topics"]) > 1:
                            mids.add(lg["topics"][1].lower())
                cls = "lever" if {"SC", "B"} <= evs else ("delever" if {"R", "WC"} <= evs else f"simple_{nm}")
                rows.append(dict(epoch=ed, block=int(r["blockNumber"], 16), tx=h, event=nm, cls=cls,
                                 markets=";".join(sorted(id2key.get(i, i[:10]) for i in mids)),
                                 to=(r.get("to") or "").lower(), direct=int((r.get("to") or "").lower() == MORPHO),
                                 gas_used=int(r["gasUsed"], 16), status=int(r["status"], 16),
                                 eff_gas_price_gwei=int(r["effectiveGasPrice"], 16) / 1e9))
                got += 1
            log(f"    {ed} {nm:6s}: {len(logs_):5d} logs, {len(txs):4d} receipts sampled")
        scanned.append(ed)
        pd.DataFrame(rows).to_csv(UNITS_CSV, index=False)
        UNITS_DONE_JSON.write_text(json.dumps(scanned))
        log(f"    epoch {ed}: blocks {b0}..{b1}, {got} receipts in {time.time() - t0:.0f}s")
    df = pd.DataFrame(rows)
    df.to_csv(UNITS_CSV, index=False)
    return df


def _q(g: pd.Series) -> dict:
    return dict(n=int(len(g)), p25=float(g.quantile(0.25)), p50=float(g.median()), p75=float(g.quantile(0.75)), mean=float(g.mean()))


def gas_unit_quantiles(units: pd.DataFrame) -> dict:
    u = units[units["status"] == 1].copy()
    u["year"] = u["epoch"].astype(str).str[:4].astype(int)
    out = {}
    for cls in ("lever", "delever", "simple_borrow", "simple_repay"):
        g = u[u["cls"] == cls]
        if len(g) == 0:
            continue
        d = _q(g["gas_used"])
        d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
        d["source"] = "MEASURED HERE: real Morpho receipts classified by the Morpho events they emit"
        out[cls] = d
    for cls, fb in (("lever", "simple_borrow"), ("delever", "simple_repay")):
        if cls not in out or out[cls]["n"] < 10:
            if fb not in out:
                raise RuntimeError(f"no measured receipts for {cls} nor {fb}")
            out[cls] = dict(out[fb], fallback=f"FALLBACK: {fb} receipts (too few {cls} bundles)")
    return out


_QN = {0.25: "p25", 0.5: "p50", 0.75: "p75"}


def units_for(uq: dict, key: str, q: float, year: int) -> float:
    by = uq[key].get("by_year", {})
    if year in by and by[year]["n"] >= UNITS_MIN_PER_YEAR:
        return by[year][_QN[q]]
    return uq[key][_QN[q]]


# --------------------------------------------------------------------------- assembly
def build_frames(onchain: pd.DataFrame, meta: dict, panel: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Per-market accrued daily frames (fresh fetch + exact accrual) and the shared series frame."""
    oc = onchain.set_index("date")
    idx = oc.index
    ts = oc["block_ts"].astype(int).values
    shared = pd.DataFrame(index=idx)
    shared["block"] = oc["block"].astype(int)
    shared["block_ts"] = ts
    shared["spt"] = pd.to_numeric(oc["spt"], errors="coerce") / 1e18
    shared["weeth_rate"] = pd.to_numeric(oc["weeth_rate"], errors="coerce") / 1e18
    for coll in POOLS:
        sq = pd.to_numeric(oc[f"slot0_{coll}"], errors="coerce")
        px = (sq / 2**96) ** 2      # token1 per token0
        pools = json.loads((DATA / "pools.json").read_text())
        tok0 = pools[coll]["token0"]
        # want WETH per LST
        shared[f"P_{coll}"] = px if tok0 == POOLS[coll]["tokens"][0] else 1.0 / px
    frames = {}
    for key, m in meta.items():
        rows = []
        for i, d in enumerate(idx):
            try:
                S, Sh, B, Bsh, lu, fee = (int(oc.loc[d, f"{key}_{nm}"]) for nm in ("S", "Sh", "B", "Bsh", "lu", "fee"))
                rat_s = int(oc.loc[d, f"{key}_rat"])
            except (ValueError, TypeError):
                rows.append(dict(date=d, exists=False))
                continue
            if lu == 0:
                rows.append(dict(date=d, exists=False))
                continue
            acc = morpho_accrue(S, Sh, B, Bsh, lu, fee, rat_s, int(ts[i]))
            dec = 10 ** DEC[m["loan"]]
            err = irm_err(acc["S"], acc["B"])
            br = irm_curve(acc["rat"], err)
            u = acc["B"] / acc["S"] if acc["S"] > 0 else 0.0
            orc = oc.loc[d, f"orc_{m['oracle']}"]
            po = (float(int(orc)) / 1e36 * 10 ** (DEC[m["coll"]] - DEC[m["loan"]])) if isinstance(orc, str) and orc else np.nan
            rows.append(dict(date=d, exists=True, S=acc["S"] / dec, B=acc["B"] / dec, u=u, rat_apr=rat_to_apr(acc["rat"]),
                             borrow_apr=rat_to_apr(br), avail=(acc["S"] - acc["B"]) / dec, fee=fee / WAD,
                             bidx=(acc["B"] / dec) / (Bsh / 1e6 / dec) if Bsh > 0 else np.nan,   # loan assets per (1e6-scaled) borrow share
                             stale_s=int(ts[i]) - lu, S_raw=S, B_raw=B, P_oracle=po))
        f = pd.DataFrame(rows).set_index("date")
        frames[key] = f
    # cross-check the sibling panel on the three markets it holds (bug check I): the panel's raw uint128
    # columns come back from CSV as float64 (they exceed int64), so compare the accrued token-unit
    # quantities and the exact-integer borrow APR at tight relative tolerance instead of int equality.
    for key, pk in PANEL_KEY.items():
        p = panel[panel["venue"] == pk].set_index("date")
        f = frames[key]
        j = f.join(p[["S_raw", "B_raw", "S", "B", "borrow_apr", "rat_apr", "u"]], rsuffix="_panel", how="inner")
        j = j[j["exists"]]
        rel_S = float(((j["S"] - j["S_panel"]).abs() / j["S_panel"].abs().clip(lower=1e-12)).max())
        rel_B = float(((j["B"] - j["B_panel"]).abs() / j["B_panel"].abs().clip(lower=1e-12)).max())
        rel_raw = float(((j["S_raw"].astype(float) - j["S_raw_panel"].astype(float)).abs() / j["S_raw_panel"].astype(float).abs().clip(lower=1.0)).max())
        d_apr = float((j["borrow_apr"] - j["borrow_apr_panel"]).abs().max())
        d_rat = float((j["rat_apr"] - j["rat_apr_panel"]).abs().max())
        log(f"  panel cross-check {pk:28s}: {len(j)} common days, max rel|dS| {rel_S:.2e}, max rel|dB| {rel_B:.2e}, max rel|dS_raw| {rel_raw:.2e}, "
            f"max|d borrow_apr| {d_apr:.2e}, max|d rateAtTarget| {d_rat:.2e}")
        assert len(j) >= 940 and rel_S < 1e-9 and rel_B < 1e-9 and rel_raw < 1e-12 and d_apr < 1e-9 and d_rat < 1e-9, f"panel mismatch on {pk}"
    return frames, shared


# --------------------------------------------------------------------------- swap model (shape COPIED from the UIP script; fresh grids)
class SwapModel:
    def __init__(self, q: dict, uip: dict | None, impact_frac: float):
        self.sizes = np.log(np.array(q["sizes_eth"], dtype=float))
        self.imp, self.fee = {}, {}
        for r, v in q["routes"].items():
            arr = np.array([x if x is not None else np.nan for x in v["impact_bps"]], dtype=float)
            self.imp[r] = np.nan_to_num(arr, nan=np.nanmax(arr))
            self.fee[r] = v["fee_frac"]
        self.uip = uip
        if uip is not None:
            self.uip_sizes = np.log(np.array(uip["quoter"]["sizes_usd"], dtype=float))
            for r in ("USDC->WETH", "WETH->USDC"):
                arr = np.array([x if x is not None else np.nan for x in uip["quoter"]["routes"][r]["impact_bps"]], dtype=float)
                self.imp[r] = np.nan_to_num(arr, nan=np.nanmax(arr))
                self.fee[r] = uip["dex"]["pools"]["USDC_WETH"]["fee_frac"]
        self.impact_frac = impact_frac

    def _interp(self, y, xs, x):
        if x >= xs[-1]:
            slope = (y[-1] - y[-2]) / (xs[-1] - xs[-2])
            v = y[-1] + slope * (x - xs[-1])
        else:
            v = float(np.interp(x, xs, y))
        return max(v, 0.0) * 1e-4 * self.impact_frac

    def cost(self, route: str, amount_eth: float, amount_usd: float | None = None) -> float:
        """Fractional cost (fee + scaled impact) for the route at the given size."""
        if route in ("USDC->WETH", "WETH->USDC"):
            return self.fee[route] + self._interp(self.imp[route], self.uip_sizes, math.log(max(amount_usd, 1000.0)))
        return self.fee[route] + self._interp(self.imp[route], self.sizes, math.log(max(amount_eth, 1.0)))


# --------------------------------------------------------------------------- engine
class ArmData:
    """Aligned daily arrays for one market arm (loan numeraire)."""

    def __init__(self, key: str, meta: dict, frames: dict, shared: pd.DataFrame, grid: pd.DataFrame, K: int):
        m = meta[key]
        self.key, self.meta = key, m
        f = frames[key].reindex(shared.index)
        self.idx = shared.index
        self.exists = f["exists"].fillna(False).values.astype(bool)
        self.S, self.B, self.u = f["S"].values, f["B"].values, f["u"].values
        self.rat, self.rb, self.avail, self.bidx = f["rat_apr"].values, f["borrow_apr"].values, f["avail"].values, f["bidx"].values
        self.P_oracle = f["P_oracle"].values
        coll = m["coll"]
        acc = shared["spt"] if coll == "wstETH" else shared["weeth_rate"]
        self.acc = acc.values
        dl = np.log(acc).diff()
        self.y_hat = (dl.rolling(K).mean() * PPY).values          # trailing K-day realised accrual, annualised (causal)
        P_lst_eth = shared[f"P_{coll}"].values                    # DEX market price, WETH per LST
        # fallback where the pool did not exist yet: the market's own oracle price (WETH-loan markets)
        if m["loan"] == "WETH":
            P_lst_eth = np.where(np.isfinite(P_lst_eth), P_lst_eth, self.P_oracle)
        self.P_lst_eth = P_lst_eth
        if m["loan"] == "WETH":
            self.P = P_lst_eth
            self.eth_usd = None
        else:
            # ETH/USD from the two Chainlink-linked oracles (wstETH/USDC over wstETH/WETH)
            po_weth = frames["wst94_a"].reindex(shared.index)["P_oracle"].values
            self.eth_usd = self.P_oracle / po_weth
            self.P = P_lst_eth * self.eth_usd
        self.basefee = grid["basefee_gwei"].reindex(shared.index).values
        self.basefee_p90 = grid["basefee_gwei"].rolling(30, min_periods=5).quantile(0.9).reindex(shared.index).values
        self.year = np.array([d.year for d in shared.index])
        self.dt_yr = np.append(np.diff(shared["block_ts"].values) / SPY, np.nan)


def _d64(ts) -> np.datetime64:
    """tz-aware pandas Timestamp -> UTC-naive numpy datetime64 (for searchsorted on a UTC index)."""
    ts = pd.Timestamp(ts)
    return np.datetime64(ts.tz_convert(None) if ts.tzinfo is not None else ts)


def lmax_of(m: dict) -> float:
    return 1.0 / (1.0 - SAFETY * m["lltv"])


def gas_eth(units: float, basefee_gwei: float, tip_gwei: float) -> float:
    return units * (basefee_gwei + tip_gwei) * 1e-9


def run_loop(a: ArmData, scen: dict, uq: dict, swap: SwapModel, capital: float, start: pd.Timestamp,
             base_drift: bool = False, always_L: float | None = None, peek: bool = False, verbose: bool = False,
             drift_mode: str = "reset", min_hold: int = 0, cadence: int = 1, self_frac: float | None = None) -> dict:
    """Daily pre-registered leverage loop on one market.  Returns daily excess-over-unlevered P&L (loan units),
    its decomposition, and diagnostics.  capital is in the LOAN asset (ETH, or USDC for the stable-loan arm).
      drift_mode: how the position's own rateAtTarget drift (rho) is carried -- "reset" (pre-registered: carried
                  while held, reset at exit = crowd-out restores the observed path between visits), "persist"
                  (never reset: pure no-crowd-out limit), "none" (instantaneous curve step only: pure crowd-out).
      min_hold:   voluntary exit / re-lever only after this many days in the spell (health-forced actions always).
      cadence:    decisions every `cadence` days (health checks daily).
      self_frac:  overrides the scenario's self-impact fraction (0 = the paper's observed-rate accounting)."""
    m = a.meta
    n = len(a.idx)
    i0 = int(np.searchsorted(a.idx.values, _d64(start)))
    f_self = scen["self_frac"] if self_frac is None else self_frac
    coll_route_buy = f"WETH->{m['coll']}"
    coll_route_sell = f"{m['coll']}->WETH"
    is_usdc = m["loan"] == "USDC"
    Lmax = lmax_of(m)
    excess = np.zeros(n)
    comp = dict(accrual=np.zeros(n), discount=np.zeros(n), interest=np.zeros(n), cost=np.zeros(n))
    lev = np.zeros(n)
    held_flag = np.zeros(n, dtype=bool)
    cost_gas = np.zeros(n)
    cost_swap = np.zeros(n)
    self_mult = np.ones(n)
    n_open = n_close = n_adj = n_liq = n_forced = n_blocked = 0
    N = D = 0.0
    N_b = None
    rho = 0.0
    held = False
    spells = []
    spell_start = None
    entry_i = None

    def swap_frac(route: str, amt_loan: float, P_eth_usd: float | None) -> float:
        if not is_usdc:
            return swap.cost(route, amt_loan)
        eth_amt = amt_loan / P_eth_usd
        if route == coll_route_buy:
            return swap.cost("USDC->WETH", eth_amt, amt_loan) + swap.cost(coll_route_buy, eth_amt)
        return swap.cost(coll_route_sell, eth_amt) + swap.cost("WETH->USDC", eth_amt, amt_loan)

    def gas_units(cls: str, i: int) -> float:
        return units_for(uq, cls, scen["units_q"], int(a.year[i]))

    def gas_loan(cls: str, i: int) -> float:
        bf = a.basefee[i] if scen["basefee"] == "day" else (a.basefee_p90[i] if np.isfinite(a.basefee_p90[i]) else a.basefee[i])
        g = gas_eth(gas_units(cls, i), bf, scen["tip_gwei"])
        return g * (a.eth_usd[i] if is_usdc else 1.0)

    n_gap = 0
    for i in range(i0, n - 1):
        valid = (a.exists[i] and a.exists[i + 1] and np.isfinite(a.P[i]) and np.isfinite(a.P[i + 1])
                 and np.isfinite(a.bidx[i]) and np.isfinite(a.bidx[i + 1]) and a.bidx[i] > 0)
        if not valid:
            n_gap += int(held)
            continue
        P = a.P[i]
        if N_b is None:
            N_b = capital / P
            N = N_b
        E_pre = N * P - D
        e_usd = a.eth_usd[i] if is_usdc else None
        rat_eff = min(max(a.rat[i] * math.exp(f_self * rho), RAT_MIN_YR), RAT_MAX_YR)
        decide = ((i - i0) % cadence == 0)
        mature = held and entry_i is not None and (i - entry_i) >= min_hold
        # (6) health check first, with the market's own oracle (daily, regardless of cadence)
        if held:
            hf = N * a.P_oracle[i] * m["lltv"] / D if D > 0 else np.inf
            if hf < 1.0:
                seized = D * m["lif"] / a.P_oracle[i]
                N -= min(seized, N)
                D = 0.0
                held = False
                n_liq += 1
                if drift_mode != "persist":
                    rho = 0.0
                spells.append((spell_start, a.idx[i], "liquidated"))
            elif hf < 1.0 + HF_BUF:
                c = swap_frac(coll_route_sell, D, e_usd)
                N -= D / (P * (1.0 - c))
                g = gas_loan("delever", i)
                N -= g / P
                cost_swap[i] += D * c
                cost_gas[i] += g
                D = 0.0
                held = False
                n_forced += 1
                if drift_mode != "persist":
                    rho = 0.0
                spells.append((spell_start, a.idx[i], "forced_delever"))
        E_now = N * P - D
        y_hat = a.y_hat[i + 1] if peek else a.y_hat[i]
        S_i, B_i, u_i = a.S[i], a.B[i], a.u[i]
        if peek:   # deliberately broken variant for bug check A: uses tomorrow's rateAtTarget / utilisation
            rat_eff, S_i, B_i, u_i = a.rat[i + 1], a.S[i + 1], a.B[i + 1], a.u[i + 1]
        Lcap = Lmax
        if np.isfinite(a.avail[i]) and E_now > 0:
            Lcap = min(Lmax, 1.0 + LIQ_FRAC * a.avail[i] / E_now)
        if always_L is not None:
            Ls = np.array([min(always_L, Lcap)])
        else:
            Ls = np.arange(1.0, Lcap + 1e-9, L_STEP)
        Xs = (Ls - 1.0) * E_now
        if np.isfinite(y_hat) and S_i > 0 and E_now > 0 and len(Ls) > 0:
            rbar = proj_borrow_apr_vec(rat_eff, u_i, Xs, S_i, B_i, f_self, H_HOLD, base_drift)
            e_of_L = (Ls - 1.0) * (y_hat - rbar)
            j = int(np.nanargmax(e_of_L))
            L_star, e_star, X_star = float(Ls[j]), float(e_of_L[j]), float(Xs[j])
        else:
            L_star, e_star, X_star = 1.0, 0.0, 0.0
        if always_L is not None:
            L_star = float(Ls[0])
            e_star = 1.0 if L_star > 1.0 else 0.0
            X_star = (L_star - 1.0) * E_now
        H_yr = H_HOLD / PPY
        if not held and decide:
            if L_star > 1.0 + 1e-9 and e_star > 0 and X_star > 0:
                c_in = swap_frac(coll_route_buy, X_star, e_usd)
                c_out = swap_frac(coll_route_sell, X_star, e_usd)
                rt = gas_loan("lever", i) + gas_loan("delever", i) + X_star * (c_in + c_out)
                if always_L is not None or e_star * E_now * H_yr > rt:
                    D = X_star
                    N += X_star * (1.0 - c_in) / P
                    g = gas_loan("lever", i)
                    N -= g / P
                    cost_swap[i] += X_star * c_in
                    cost_gas[i] += g
                    held = True
                    n_open += 1
                    spell_start = a.idx[i]
                    entry_i = i
                    if drift_mode != "persist":
                        rho = 0.0
                elif verbose:
                    n_blocked += 1
        elif held and decide and always_L is not None:
            # constant-leverage benchmark: rebalance back to the target whenever leverage has drifted by >= DL_MIN
            # (the paper's "rebalanced leveraged position"); no exit test, no cost test
            L_h = (N * P) / E_now if E_now > 0 else np.inf
            L_t = float(min(always_L, Lcap))
            if np.isfinite(L_h) and L_t > 1.0 + 1e-9 and abs(L_t - L_h) >= DL_MIN:
                dX = (L_t - L_h) * E_now
                if dX > 0:
                    c = swap_frac(coll_route_buy, dX, e_usd)
                    D += dX
                    N += dX * (1.0 - c) / P
                    g = gas_loan("lever", i)
                else:
                    dX = -dX
                    c = swap_frac(coll_route_sell, dX, e_usd)
                    D -= dX
                    N -= dX / (P * (1.0 - c))
                    g = gas_loan("delever", i)
                N -= g / P
                cost_swap[i] += dX * c
                cost_gas[i] += g
                n_adj += 1
        elif held and decide and mature and always_L is None:
            L_h = (N * P) / E_now if E_now > 0 else np.inf
            rb_h = proj_borrow_apr(rat_eff, u_i, D, S_i, B_i, f_self, H_HOLD, base_drift)
            e_h = (L_h - 1.0) * (y_hat - rb_h) if np.isfinite(y_hat) else -1.0
            c_out = swap_frac(coll_route_sell, D, e_usd)
            exit_cost = gas_loan("delever", i) + D * c_out
            do_exit = (e_h * E_now * H_yr < -exit_cost) or (not np.isfinite(E_now)) or (E_now <= 0)
            if do_exit:
                N -= D / (P * (1.0 - c_out))
                g = gas_loan("delever", i)
                N -= g / P
                cost_swap[i] += D * c_out
                cost_gas[i] += g
                D = 0.0
                held = False
                n_close += 1
                if drift_mode != "persist":
                    rho = 0.0
                spells.append((spell_start, a.idx[i], "exit"))
            elif abs(L_star - L_h) >= DL_MIN and np.isfinite(L_h) and L_star > 1.0 + 1e-9:
                dX = (L_star - L_h) * E_now
                if dX > 0:
                    c = swap_frac(coll_route_buy, dX, e_usd)
                    adj_cost = gas_loan("lever", i) + dX * c
                    if (e_star - e_h) * E_now * H_yr > adj_cost:
                        D += dX
                        N += dX * (1.0 - c) / P
                        g = gas_loan("lever", i)
                        N -= g / P
                        cost_swap[i] += dX * c
                        cost_gas[i] += g
                        n_adj += 1
                else:
                    dX = -dX
                    c = swap_frac(coll_route_sell, dX, e_usd)
                    adj_cost = gas_loan("delever", i) + dX * c
                    if (e_star - e_h) * E_now * H_yr > adj_cost:
                        D -= dX
                        N -= dX / (P * (1.0 - c))
                        g = gas_loan("delever", i)
                        N -= g / P
                        cost_swap[i] += dX * c
                        cost_gas[i] += g
                        n_adj += 1
        E_post = N * P - D
        excess[i] += E_post - E_pre          # action costs (swap, gas, liquidation loss) booked on the action day
        comp["cost"][i] += E_post - E_pre
        held_flag[i] = held
        lev[i] = (N * P) / E_post if held and E_post > 0 else 1.0
        # evolve to i+1
        g_idx = a.bidx[i + 1] / a.bidx[i]
        D_prev = D
        if held and D > 0:
            u_with = (a.B[i] + D) / a.S[i] if a.S[i] > 0 else 1.0
            e0, e1 = err_of_u(a.u[i]), err_of_u(u_with)
            mult_obs = curve_mult(e0)
            mult_with = mult_obs + f_self * (curve_mult(e1) - mult_obs)
            rat_w = min(max(a.rat[i] * math.exp(f_self * rho), RAT_MIN_YR), RAT_MAX_YR)
            mlt = (mult_with / mult_obs) * (rat_w / max(a.rat[i], 1e-12))
            self_mult[i] = mlt
            D = D * (g_idx ** mlt)
            if drift_mode != "none":
                dt = a.dt_yr[i] if np.isfinite(a.dt_yr[i]) else 1.0 / PPY
                rho += SPEED_YR * (e1 - e0) * dt
        P1 = a.P[i + 1]
        E1 = N * P1 - D
        excess[i + 1] += (E1 - E_post) - N_b * (P1 - P)
        # decomposition of the carry: (N - N_b) * dP splits into redemption-rate accrual and discount change; interest = -dD
        g_acc = a.acc[i + 1] / a.acc[i]
        comp["accrual"][i + 1] += (N - N_b) * P * (g_acc - 1.0)
        comp["discount"][i + 1] += (N - N_b) * (P1 - P * g_acc)
        comp["interest"][i + 1] += -(D - D_prev)
    if held:
        spells.append((spell_start, a.idx[n - 1], "open_at_end"))
    excess[np.abs(excess) < 1e-12 * capital] = 0.0         # strip float noise (a never-levered run must be exactly 0)
    tot = comp["accrual"] + comp["discount"] + comp["interest"] + comp["cost"]
    assert np.abs(tot - excess).max() < 1e-7 * max(capital, 1.0), "P&L decomposition does not add up"
    return dict(excess=excess, comp=comp, lev=lev, held=held_flag, cost_gas=cost_gas, cost_swap=cost_swap, self_mult=self_mult,
                n_open=n_open, n_close=n_close, n_adj=n_adj, n_liq=n_liq, n_forced=n_forced, spells=spells,
                days_held=int(held_flag.sum()), N_b=N_b, N_end=N, D_end=D, start_i=i0, n_gap_while_held=n_gap)


def run_largest(keys: list[str], arms: dict, scen: dict, uq: dict, swap: SwapModel, capital: float, start: pd.Timestamp) -> dict:
    """Pre-registered market-switching arm: when flat, evaluate the pre-registered rule on the market with the
    LARGEST total supply at the decision block among `keys`; while holding, stay on the held market.
    Implemented by running each market's loop on the days it is the largest-or-held (a masked schedule)."""
    base = arms[keys[0]]
    n = len(base.idx)
    S = np.vstack([np.where(arms[k].exists, np.nan_to_num(arms[k].S, nan=-1.0), -1.0) for k in keys])
    largest = np.array([keys[j] for j in S.argmax(0)])
    # sequential simulation: one position at a time, choosing the market at each (flat) decision day
    excess = np.zeros(n)
    held_key = None
    i = int(np.searchsorted(base.idx.values, _d64(start)))
    out = dict(excess=excess, n_open=0, n_close=0, n_adj=0, n_liq=0, n_forced=0, days_held=0, spells=[], chosen=[])
    # run every market's stand-alone loop restricted to windows: we emulate switching by re-running from each
    # flat day on the largest market until it exits, then continuing.  (Each sub-run starts flat at that day.)
    # Exactness: a flat-day decision depends only on that day's state, so a sub-run started at `cur` reproduces
    # the switching strategy until either (a) the largest market changes while still flat (restart there on the
    # new market) or (b) the spell it opened ends (restart the day after).  Each spell starts with the same
    # capital (non-compounding), matching how the stand-alone arms are graded (excess over the same capital).
    cur = i
    guard = 0
    while cur < n - 1 and guard < 10_000:
        guard += 1
        k = largest[cur]
        a = arms[k]
        if not a.exists[cur]:
            cur += 1
            continue
        nxt_change = cur + 1
        while nxt_change < n - 1 and largest[nxt_change] == k:
            nxt_change += 1
        r = run_loop(a, scen, uq, swap, capital, base.idx[cur])
        sp = [s for s in r["spells"] if s[0] is not None]
        if not sp:
            cur = nxt_change if nxt_change < n - 1 else n      # no entry while k stays largest -> jump to the next change
            continue
        s0, s1, how = sp[0]
        j0 = int(np.searchsorted(base.idx.values, _d64(s0)))
        j1 = int(np.searchsorted(base.idx.values, _d64(s1)))
        if nxt_change < j0:                                      # largest changed before the entry -> restart there
            cur = nxt_change
            continue
        seg = slice(cur, min(j1 + 1, n))
        excess[seg] += r["excess"][seg]
        out["chosen"].append((str(base.idx[j0].date()), str(base.idx[j1].date()), k, how))
        out["n_open"] += 1
        out["n_close"] += int(how == "exit")
        out["n_liq"] += int(how == "liquidated")
        out["n_forced"] += int(how == "forced_delever")
        out["days_held"] += max(j1 - j0, 0)
        cur = j1 + 1
    return out


# --------------------------------------------------------------------------- statistics (COPIED: sibling -> confirmed rotation script)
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


def summarise(r: np.ndarray, label: str, unit: str = "ETH", L: int = BOOT_L, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    out = dict(label=label, periods=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               ann_pnl=ann, total_pnl=float(r.sum()), unit=unit, block_len=L, gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:62s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  "
            f"ann {ann:+9.3f} {unit}  total {r.sum():+9.3f} {unit}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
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
        row = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl=float(r[i].sum()), ann_pnl=ann)
        if extra:
            for kx, v in extra.items():
                row[kx] = float(v[i].sum()) if v.dtype != bool else int(v[i].sum())
        out[k] = row
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, how: str, L: int = BOOT_L) -> dict:
    yb = by_period(idx, r, how)
    keys = period_keys(idx, how)
    best = max(yb, key=lambda y: (yb[y]["total_pnl"] if np.isfinite(yb[y]["total_pnl"]) else -9e9))
    keep = keys != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(dropped=best, how=how, days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
                gate4_after_drop=gate4(sl, pl))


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
        return o.isoformat()
    if isinstance(o, np.ndarray):
        return [clean(v) for v in o.tolist()]
    return o


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-onchain", action="store_true")
    ap.add_argument("--refresh-units", action="store_true")
    ap.add_argument("--refresh-quoter", action="store_true")
    ap.add_argument("--quick", action="store_true", help="B=500 bootstrap")
    args = ap.parse_args()
    global BOOT_B
    if args.quick:
        BOOT_B = 500
    t_start = time.time()
    log("=" * 118)
    log("Closed-Form Leveraged LST Loop on Morpho Blue -- Baude/Danos/El Khalloufi arXiv:2601.14005")
    log(f"run {pd.Timestamp.now(tz='UTC')}   pre-registered: K_ACC={K_ACC} H_HOLD={H_HOLD} SAFETY={SAFETY} HF_BUF={HF_BUF} DL_MIN={DL_MIN} "
        f"LIQ_FRAC={LIQ_FRAC} capital={CAPITAL_ETH} ETH  boot L={BOOT_L} B={BOOT_B} seed={SEED}  headline={HEADLINE_ARM}/{HEADLINE_SCENARIO}")
    log("=" * 118)

    # --- constants vs the verified IRM source (bug check F) -----------------------------------------
    src = json.loads(IRM_SRC_JSON.read_text())
    txt = json.dumps(src)
    for needle in ("CURVE_STEEPNESS = 4 ether;", "ADJUSTMENT_SPEED = 50 ether / int256(365 days);", "TARGET_UTILIZATION = 0.9 ether;",
                   "INITIAL_RATE_AT_TARGET = 0.04 ether / int256(365 days);", "MIN_RATE_AT_TARGET = 0.001 ether / int256(365 days);",
                   "MAX_RATE_AT_TARGET = 2.0 ether / int256(365 days);"):
        assert needle in txt, f"IRM constant not found in verified source: {needle}"
    # Morpho liquidation constants (ConstantsLib in the verified Morpho source on disk)
    mtxt = json.dumps(json.loads((MB / "morpho_sourcify.json").read_text()))
    for needle in ("LIQUIDATION_CURSOR = 0.3e18;", "MAX_LIQUIDATION_INCENTIVE_FACTOR = 1.15e18;", "ORACLE_PRICE_SCALE = 1e36;"):
        assert needle in mtxt, f"Morpho constant not found in verified source: {needle}"
    log("[F] IRM constants (steepness 4, speed 50/yr, target 0.9, initial 4%, min 0.1%, max 200%) and Morpho liquidation constants "
        "(cursor 0.3, max LIF 1.15, oracle scale 1e36) asserted against the Sourcify exact-match sources: OK")

    meta = load_market_meta()
    log("[markets] " + "; ".join(f"{k}: lltv {m['lltv']:.3f} LIF {m['lif']:.4f} L_max {lmax_of(m):.2f} oracle {m['oracle'][:10]} created blk {m['create_block']}" for k, m in meta.items()))
    grid = load_grid()
    panel = pd.read_csv(PANEL_CSV)
    panel["date"] = pd.to_datetime(panel["date"], utc=True)

    log("\n[1] fresh on-chain series (stEthPerToken, weETH getRate, market() incl. borrow shares, rateAtTarget, oracle price(), DEX slot0)")
    onchain = fetch_daily_onchain(grid, meta, args.refresh_onchain)
    quoter = fetch_quoter(args.refresh_quoter)
    # sibling UIP script's live QuoterV2 grid (USDC<->WETH impact, USD sizes) + its on-chain pool fee() read
    uip_dex_json = UIP_QUOTER_JSON.parent / "dex_constants.json"
    uip = (dict(quoter=json.loads(UIP_QUOTER_JSON.read_text()), dex=json.loads(uip_dex_json.read_text()))
           if UIP_QUOTER_JSON.exists() and uip_dex_json.exists() else None)
    log(f"  quoter grid @ block {quoter['block']} ({quoter['block_time_utc']}); UIP USDC->WETH grid "
        + (f"reused (block {uip['quoter']['block']}, fee {uip['dex']['pools']['USDC_WETH']['fee_frac']})" if uip else "MISSING"))
    log("\n[2] real lever/delever bundle receipts")
    units = measure_loop_units(meta, args.refresh_units)
    uq = gas_unit_quantiles(units)
    for k, v in uq.items():
        log(f"  {k:14s} n={v['n']:4d} p25 {v['p25']:9.0f} p50 {v['p50']:9.0f} p75 {v['p75']:9.0f}  {v.get('fallback', '')}")
    cls_counts = units[units["status"] == 1].groupby(["cls"]).size().to_dict()
    log(f"  receipt classes: {cls_counts}; direct-to-Morpho share among lever: "
        f"{units[(units['cls'] == 'lever') & (units['status'] == 1)]['direct'].mean():.2f}")

    log("\n[3] assembly + panel cross-check")
    frames, shared = build_frames(onchain, meta, panel)
    start = pd.Timestamp(PANEL_START, tz="UTC")
    # accrual sanity
    spt = shared["spt"]
    dl = np.log(spt).diff()
    log(f"  wstETH stEthPerToken: {spt.iloc[0]:.6f} -> {spt.iloc[-1]:.6f}; daily log-growth: mean {dl.mean() * PPY * 100:.3f}%/yr, "
        f"min {dl.min() * 1e4:.3f} bp, max {dl.max() * 1e4:.3f} bp, negative days {(dl < 0).sum()}, zero days {(dl == 0).sum()}")
    wr = shared["weeth_rate"]
    dw = np.log(wr).diff()
    log(f"  weETH getRate: {wr.iloc[0]:.6f} -> {wr.iloc[-1]:.6f}; daily log-growth mean {dw.mean() * PPY * 100:.3f}%/yr, negative days {(dw < 0).sum()}")
    oracle_diag = {}
    for coll in POOLS:
        acc = shared["spt"] if coll == "wstETH" else shared["weeth_rate"]
        disc = shared[f"P_{coll}"] / acc - 1.0
        # sanitise: a v3 pool with no in-range liquidity reports an arbitrary sqrtPrice; anything further than
        # DEX_SANITY from the redemption rate is treated as missing (the arm then falls back to the market's oracle)
        bad = disc.abs() > DEX_SANITY
        n_bad = int(bad.sum())
        shared.loc[bad, f"P_{coll}"] = np.nan
        disc = shared[f"P_{coll}"] / acc - 1.0
        log(f"  DEX {coll}/WETH pool price vs redemption rate: coverage {disc.notna().sum()}/{len(disc)} days ({n_bad} days beyond +/-{DEX_SANITY * 100:.0f}% dropped as "
            f"uninitialised-pool prices), discount mean {disc.mean() * 1e4:+.2f} bp, p1 {disc.quantile(0.01) * 1e4:+.2f} bp, min {disc.min() * 1e4:+.2f} bp, max {disc.max() * 1e4:+.2f} bp")
        oracle_diag[f"dex_{coll}"] = dict(coverage=int(disc.notna().sum()), dropped=n_bad, mean_bp=float(disc.mean() * 1e4), p1_bp=float(disc.quantile(0.01) * 1e4),
                                          min_bp=float(disc.min() * 1e4), max_bp=float(disc.max() * 1e4))
    for key in meta:
        f = frames[key]
        if not f["exists"].any() or not f["P_oracle"].notna().any():
            continue
        acc = shared["spt"] if meta[key]["coll"] == "wstETH" else shared["weeth_rate"]
        ratio = (f["P_oracle"] / acc).dropna()
        if meta[key]["loan"] != "WETH":
            ratio = ratio / ratio.median()
        exact = int((ratio.sub(1.0).abs() < 1e-9).sum())
        kind = ("EXCHANGE-RATE oracle (== redemption rate every day: an LST discount cannot liquidate)" if exact == len(ratio)
                else ("market-linked oracle (Chainlink-type: discount CAN liquidate)" if ratio.std() < 0.05 else "different quote/scale (unused market)"))
        oracle_diag[key] = dict(n=int(len(ratio)), mean=float(ratio.mean()), sd=float(ratio.std()), min=float(ratio.min()), max=float(ratio.max()), days_exactly_1=exact, kind=kind)
        log(f"  [G] oracle {key:10s} {meta[key]['oracle'][:10]}: price()/redemption-rate ratio mean {ratio.mean():.6f} sd {ratio.std():.6f} min {ratio.min():.5f} max {ratio.max():.5f} "
            f"exactly-1 on {exact}/{len(ratio)} days -> {kind}" + ("" if meta[key]["loan"] == "WETH" else " [USDC oracle: normalised by median, shows ETH/USD variation]"))

    arms = {k: ArmData(k, meta, frames, shared, grid, K_ACC) for k in meta}
    arms_k30 = {k: ArmData(k, meta, frames, shared, grid, K_ACC_SENS) for k in ("wst94_a", "weeth86_a")}
    # market-size / rate summary and the paper-window replication
    log("\n[4] market summary and paper-window (2025-01-01..2025-04-01) replication")
    pw0, pw1 = (pd.Timestamp(PAPER_WINDOW[0], tz="UTC"), pd.Timestamp(PAPER_WINDOW[1], tz="UTC"))
    paper_rep = {}
    for k, a in arms.items():
        ex = a.exists & (a.idx >= start)
        if ex.sum() == 0:
            continue
        w = (a.idx >= pw0) & (a.idx < pw1) & a.exists
        S_med = np.nanmedian(a.S[ex])
        rb_m = np.nanmean(a.rb[ex])
        yb = np.nanmean(np.log(a.acc[1:] / a.acc[:-1])[ex[1:]] * PPY)
        line = f"  {k:10s} {meta[k]['label']:44s} live days {int(ex.sum()):4d} S median {S_med:12,.1f} last {a.S[a.exists][-1] if a.exists.any() else np.nan:10,.2f}  borrow APR mean {rb_m * 100:5.2f}%  accrual mean {yb * 100:5.2f}%"
        if w.sum() > 10:
            y_w = float(np.log(a.acc[np.where(w)[0][-1]] / a.acc[np.where(w)[0][0]]) / ((w.sum() - 1) / PPY))
            rb_w = float(np.nanmean(a.rb[w]))
            Lm = lmax_of(meta[k])
            lev_w = Lm * y_w - (Lm - 1) * rb_w
            paper_rep[k] = dict(days=int(w.sum()), staking_apy=y_w, borrow_apr_mean=rb_w, L_max=Lm, levered_gross_apy_at_Lmax=lev_w, S_mean=float(np.nanmean(a.S[w])))
            line += f" | paper window: staking {y_w * 100:.2f}% borrow {rb_w * 100:.2f}% -> L_max {Lm:.1f} gross levered {lev_w * 100:+.2f}% (paper: 3.1% -> 6.2%)"
        log(line)

    # [4b] the paper's own quantity for an INFINITESIMAL position: realised accrual minus the OBSERVED borrow rate
    # (no self-impact, no costs), by quarter -- is there a gross spread to lever at all, and when?
    log("\n[4b] infinitesimal-position gross spread y_stake - r_borrow(observed), by quarter (%, and share of days > 0)")
    spread_tab = {}
    qkeys = period_keys(idx_all := shared.index, "quarter")
    for k in ("wst94_a", "wst965_b", "wst94_b", "weeth945", "weeth86_a"):
        a = arms[k]
        y_real = np.append(np.log(a.acc[1:] / a.acc[:-1]) * PPY, np.nan)
        sp = y_real - a.rb
        ok = a.exists & np.isfinite(sp) & (a.idx >= start)
        row = {}
        cells = []
        for q in sorted(set(qkeys[ok].tolist())):
            m_ = ok & (qkeys == q)
            row[q] = dict(spread=float(np.nanmean(sp[m_])), pos=float((sp[m_] > 0).mean()), y=float(np.nanmean(y_real[m_])), rb=float(np.nanmean(a.rb[m_])))
            cells.append(f"{q[2:]}:{row[q]['spread'] * 100:+.2f}({row[q]['pos']:.2f})")
        spread_tab[k] = row
        log(f"  {k:10s} " + " ".join(cells))
    results_spread = spread_tab

    results = dict(candidate="Closed-Form Leveraged LST Loop on Morpho Blue (wstETH/WETH, weETH/WETH; wstETH/USDC separately)",
                   source="Baude, Danos & El Khalloufi, arXiv:2601.14005 v1 2026-01-20 / v2 2026-08-24 (verified live 2026-09-09)",
                   run_utc=str(pd.Timestamp.now(tz="UTC")),
                   preregistered=dict(K_ACC=K_ACC, K_ACC_SENS=K_ACC_SENS, H_HOLD=H_HOLD, SAFETY=SAFETY, HF_BUF=HF_BUF, DL_MIN=DL_MIN, LIQ_FRAC=LIQ_FRAC,
                                      L_STEP=L_STEP, CAPITAL_ETH=CAPITAL_ETH, SIZE_SWEEP=list(SIZE_SWEEP), COST_SCENARIOS=COST_SCENARIOS,
                                      HEADLINE_SCENARIO=HEADLINE_SCENARIO, HEADLINE_ARM=HEADLINE_ARM, BOOT_L=BOOT_L, BOOT_B=BOOT_B, SEED=SEED,
                                      oos="calendar quarter (primary; span is 3 partial years) + year (secondary)",
                                      graded_series="daily excess P&L (loan asset) of the levered loop over holding the same capital in unlevered LST; flat days = 0"),
                   markets={k: dict(label=m["label"], id=m["id"], lltv=m["lltv"], lif=m["lif"], L_max=lmax_of(m), oracle=m["oracle"], create_block=m["create_block"]) for k, m in meta.items()},
                   gas_units=uq, quoter=dict(block=quoter["block"], block_time_utc=quoter["block_time_utc"], sizes_eth=quoter["sizes_eth"],
                                             routes={r: dict(fee=v["fee"], impact_bps=v["impact_bps"]) for r, v in quoter["routes"].items()}),
                   paper_window_replication=paper_rep, infinitesimal_spread_by_quarter=results_spread,
                   arms={}, benchmarks={}, sensitivity={}, size_sweep={}, bug_checks={})

    def decomp(r: dict, mask: np.ndarray) -> dict:
        return {c: float(v[mask].sum()) for c, v in r["comp"].items()}

    def decomp_str(d: dict, unit: str) -> str:
        return f"accrual {d['accrual']:+.3f} discount {d['discount']:+.3f} interest {d['interest']:+.3f} costs {d['cost']:+.3f} {unit}"

    idx = shared.index
    in_sample = idx >= start
    sidx = idx[in_sample]

    # --- main arms x scenarios --------------------------------------------------------------------
    log("\n[5] pre-registered loop, all scenarios (capital 100 ETH; USDC arm: 100 ETH-equivalent in USDC at day-1 price)")
    # HEADLINE_ARM (the spec's primary = the panel market) plus the paper's actual "largest wstETH/WETH markets"
    # (wst965_b ~33k WETH, wst94_b ~7-12k WETH, both exchange-rate-oracle markets), the largest weETH market,
    # the spec's secondary weETH market, and the stable-loan arm.  Every one is run in all three scenarios.
    arm_list = ["wst94_a", "wst965_b", "wst94_b", "weeth945", "weeth86_a", "wstusdc86"]
    runs = {}
    for scen_name, scen in COST_SCENARIOS.items():
        swap = SwapModel(quoter, uip, scen["impact_frac"])
        log(f"\n  --- scenario {scen_name}: {scen}")
        for k in arm_list:
            a = arms[k]
            cap = CAPITAL_ETH
            if meta[k]["loan"] == "USDC":
                i0 = int(np.searchsorted(a.idx.values, _d64(start)))
                cap = CAPITAL_ETH * float(a.eth_usd[i0])
            r = run_loop(a, scen, uq, swap, cap, start)
            unit = meta[k]["loan"]
            ex = r["excess"][in_sample]
            lab = f"{k} [{scen_name}] cap {cap:,.0f} {unit}"
            s = summarise(ex, lab, unit=unit)
            s.update(n_open=r["n_open"], n_close=r["n_close"], n_adj=r["n_adj"], n_liq=r["n_liq"], n_forced=r["n_forced"], days_held=r["days_held"],
                     gas_total=float(r["cost_gas"].sum()), swap_total=float(r["cost_swap"].sum()),
                     mean_lev_when_held=float(r["lev"][r["held"]].mean()) if r["held"].any() else None,
                     mean_self_mult_when_held=float(r["self_mult"][r["held"]].mean()) if r["held"].any() else None,
                     spells=[(str(s0.date()) if s0 is not None else None, str(s1.date()), how) for s0, s1, how in r["spells"]],
                     capital=cap)
            log(f"      opens {r['n_open']} closes {r['n_close']} adjusts {r['n_adj']} liquidations {r['n_liq']} forced {r['n_forced']} days held {r['days_held']}/{int(in_sample.sum())} "
                f"gas {r['cost_gas'].sum():.4f} {unit} swap {r['cost_swap'].sum():.4f} {unit} mean L held {s['mean_lev_when_held']} self-mult {s['mean_self_mult_when_held']}")
            s["decomposition"] = decomp(r, in_sample)
            log(f"      P&L decomposition: {decomp_str(s['decomposition'], unit)}")
            if r["spells"]:
                log("      spells: " + "; ".join(f"{str(s0.date()) if s0 is not None else '?'}->{str(s1.date())} {how}" for s0, s1, how in r["spells"][:12]) + (" ..." if len(r["spells"]) > 12 else ""))
            if r["days_held"] > 0:
                s["by_quarter"] = by_period(sidx, ex, "quarter", extra=dict(held=r["held"][in_sample]))
                s["by_year"] = by_period(sidx, ex, "year", extra=dict(held=r["held"][in_sample]))
                s["fluke_quarter"] = fluke_check(sidx, ex, "quarter")
                s["fluke_year"] = fluke_check(sidx, ex, "year")
                s["boot_sens"] = {str(L): summarise(ex, lab + f" L={L}", unit=unit, L=L, quiet=True) for L in BOOT_L_SENS}
            runs[(k, scen_name)] = (r, s)
            results["arms"][f"{k}|{scen_name}"] = s

    # headline detail
    rh, sh_ = runs[(HEADLINE_ARM, HEADLINE_SCENARIO)]
    log(f"\n[6] HEADLINE  {HEADLINE_ARM} / {HEADLINE_SCENARIO}")
    if rh["days_held"] > 0:
        log("  by quarter:")
        for q, v in sh_["by_quarter"].items():
            log(f"    {q}: days {v['days']:3d} held {v['held']:3d}  total {v['total_pnl']:+8.4f} ETH  Sh {v['sharpe']:+6.2f}  PF {v['pf']:6.3f}")
        log("  by year:")
        for q, v in sh_["by_year"].items():
            log(f"    {q}: days {v['days']:3d} held {v['held']:3d}  total {v['total_pnl']:+8.4f} ETH  Sh {v['sharpe']:+6.2f}  PF {v['pf']:6.3f}")
        log("  decomposition by quarter (accrual / discount / interest / costs, ETH):")
        qk = period_keys(sidx, "quarter")
        for q in sorted(set(qk.tolist())):
            d = decomp(rh, in_sample & np.isin(period_keys(idx, "quarter"), [q]))
            if any(abs(v) > 1e-9 for v in d.values()):
                log(f"    {q}: {decomp_str(d, 'ETH')}")
        fq, fy = sh_["fluke_quarter"], sh_["fluke_year"]
        log(f"  fluke (drop best quarter {fq['dropped']}): Sh {fq['sharpe']:+.3f} CI[{fq['sharpe_ci'][0]:+.3f},{fq['sharpe_ci'][1]:+.3f}] PF {fq['pf']:.3f} CI[{fq['pf_ci'][0]:.3f},{fq['pf_ci'][1]:.3f}] gate4={'PASS' if fq['gate4_after_drop'] else 'FAIL'}")
        log(f"  fluke (drop best year {fy['dropped']}): Sh {fy['sharpe']:+.3f} CI[{fy['sharpe_ci'][0]:+.3f},{fy['sharpe_ci'][1]:+.3f}] PF {fy['pf']:.3f} CI[{fy['pf_ci'][0]:.3f},{fy['pf_ci'][1]:.3f}] gate4={'PASS' if fy['gate4_after_drop'] else 'FAIL'}")
    else:
        log("  the rule never levered on the headline arm -> no graded P&L, gate 4 not evaluable (FAIL by construction)")
    # absolute context: what the unlevered wstETH benchmark itself earned over the graded span (ETH numeraire)
    ah = arms[HEADLINE_ARM]
    i0h = rh["start_i"]
    bench_gain = rh["N_b"] * (ah.P[-1] - ah.P[i0h]) if rh["N_b"] else np.nan
    yrs = (ah.idx[-1] - ah.idx[i0h]).days / 365.0
    log(f"  context: unlevered wstETH benchmark on {CAPITAL_ETH:.0f} ETH earned {bench_gain:+.3f} ETH over {yrs:.2f} yr "
        f"({bench_gain / CAPITAL_ETH / yrs * 100:+.2f}%/yr, mark-to-market); strategy absolute = benchmark + graded excess "
        f"{rh['excess'][in_sample].sum():+.3f} ETH -> {(bench_gain + rh['excess'][in_sample].sum()) / CAPITAL_ETH / yrs * 100:+.2f}%/yr")
    results["headline_context"] = dict(benchmark_gain_eth=float(bench_gain), years=float(yrs), excess_eth=float(rh["excess"][in_sample].sum()))

    # --- benchmarks (typical scenario) -------------------------------------------------------------
    log("\n[7] benchmarks (typical scenario): always-on constant leverage (no timing) and equal-weight pooling")
    swap_t = SwapModel(quoter, uip, COST_SCENARIOS["typical"]["impact_frac"])
    for k in ("wst94_a", "wst965_b", "wst94_b", "weeth945", "weeth86_a"):
        a = arms[k]
        for L in (3.0, lmax_of(meta[k])):
            for sf, tag in ((None, "pre-registered self-impact"), (0.0, "OBSERVED rates, no self-impact (paper-style)")):
                r = run_loop(a, COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start, always_L=L, self_frac=sf)
                ex = r["excess"][in_sample]
                s = summarise(ex, f"{k} always L={L:.2f} rebalanced (no timing) [{tag}]", unit="ETH")
                s.update(n_liq=r["n_liq"], n_forced=r["n_forced"], n_adj=r["n_adj"], days_held=r["days_held"], decomposition=decomp(r, in_sample),
                         mean_lev_when_held=float(r["lev"][r["held"]].mean()) if r["held"].any() else None)
                line = f"      liq {r['n_liq']} forced {r['n_forced']} rebal {r['n_adj']} held {r['days_held']} mean L {s['mean_lev_when_held']}  {decomp_str(s['decomposition'], 'ETH')}"
                if r["days_held"] > 0:
                    s["fluke_quarter"] = fluke_check(sidx, ex, "quarter")
                    s["fluke_year"] = fluke_check(sidx, ex, "year")
                    s["by_quarter"] = by_period(sidx, ex, "quarter")
                    fq, fy = s["fluke_quarter"], s["fluke_year"]
                    line += (f" | fluke drop {fq['dropped']}: PF {fq['pf']:.3f} CI[{fq['pf_ci'][0]:.3f},{fq['pf_ci'][1]:.3f}] Sh CI[{fq['sharpe_ci'][0]:+.3f},{fq['sharpe_ci'][1]:+.3f}] "
                             f"{'PASS' if fq['gate4_after_drop'] else 'FAIL'}; drop {fy['dropped']}: PF CI[{fy['pf_ci'][0]:.3f},{fy['pf_ci'][1]:.3f}] {'PASS' if fy['gate4_after_drop'] else 'FAIL'}")
                log(line)
                results["benchmarks"][f"{k}|always_L{L:.2f}|{'self' if sf is None else 'obs'}"] = s
    ew = 0.5 * (runs[("wst94_a", "typical")][0]["excess"][in_sample] + runs[("weeth86_a", "typical")][0]["excess"][in_sample])
    results["benchmarks"]["ew_wst94a_weeth86a|typical"] = summarise(ew, "equal-weight wst94_a + weeth86_a [typical] (diagnostic)", unit="ETH")

    # --- sensitivity: largest-market switching, K=30, fixed-u drift projection ---------------------
    log("\n[8] sensitivity (typical scenario)")
    wst_keys = [k for k in meta if meta[k]["coll"] == "wstETH" and meta[k]["loan"] == "WETH"]
    rl = run_largest(wst_keys, arms, COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start)
    s = summarise(rl["excess"][in_sample], "wstETH/WETH LARGEST-market-at-decision (switching) [typical]", unit="ETH")
    s.update(n_open=rl["n_open"], n_close=rl["n_close"], n_liq=rl["n_liq"], n_forced=rl["n_forced"], days_held=rl["days_held"], chosen=rl["chosen"][:40])
    if rl["days_held"] > 0:
        s["by_quarter"] = by_period(sidx, rl["excess"][in_sample], "quarter")
        s["fluke_quarter"] = fluke_check(sidx, rl["excess"][in_sample], "quarter")
    log("      chosen spells: " + "; ".join(f"{c[0]}->{c[1]} {c[2]} {c[3]}" for c in rl["chosen"][:15]))
    results["sensitivity"]["wst_largest_switching|typical"] = s
    we_keys = [k for k in meta if meta[k]["coll"] == "weETH"]
    rl2 = run_largest(we_keys, arms, COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start)
    s = summarise(rl2["excess"][in_sample], "weETH/WETH LARGEST-market-at-decision (switching) [typical]", unit="ETH")
    s.update(n_open=rl2["n_open"], days_held=rl2["days_held"], chosen=rl2["chosen"][:40])
    results["sensitivity"]["weeth_largest_switching|typical"] = s
    for k in ("wst94_a", "weeth86_a"):
        r = run_loop(arms_k30[k], COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start)
        s = summarise(r["excess"][in_sample], f"{k} K_ACC=30 [typical]", unit="ETH")
        s.update(n_open=r["n_open"], days_held=r["days_held"])
        results["sensitivity"][f"{k}|K30|typical"] = s
        r = run_loop(arms[k], COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start, base_drift=True)
        s = summarise(r["excess"][in_sample], f"{k} fixed-u drift projection [typical]", unit="ETH")
        s.update(n_open=r["n_open"], days_held=r["days_held"])
        results["sensitivity"][f"{k}|fixed_u_drift|typical"] = s
    # self-impact-drift model variants, minimum-hold and cadence variants (the paper flags rebalancing frequency;
    # the pre-registered rule's churn is driven by the rho reset -- these isolate that)
    log("  --- self-impact / holding-period variants (typical costs):")
    variants = [
        ("drift=persist (no crowd-out ever)", dict(drift_mode="persist")),
        ("drift=none (instantaneous step only)", dict(drift_mode="none")),
        ("self_frac=0 (observed rates, paper-style)", dict(self_frac=0.0)),
        ("min_hold=30d", dict(min_hold=int(H_HOLD))),
        ("cadence=7d", dict(cadence=7)),
        ("min_hold=30d + drift=none", dict(min_hold=int(H_HOLD), drift_mode="none")),
        ("min_hold=30d + self_frac=0", dict(min_hold=int(H_HOLD), self_frac=0.0)),
        ("cadence=30d + self_frac=0", dict(cadence=30, self_frac=0.0)),
    ]
    for k in (HEADLINE_ARM, "wst965_b", "wst94_b", "weeth945"):
        for lab, kw in variants:
            r = run_loop(arms[k], COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start, **kw)
            ex = r["excess"][in_sample]
            s = summarise(ex, f"{k} {lab}", unit="ETH")
            s.update(n_open=r["n_open"], n_close=r["n_close"], n_adj=r["n_adj"], n_liq=r["n_liq"], n_forced=r["n_forced"], days_held=r["days_held"],
                     decomposition=decomp(r, in_sample), variant=kw)
            log(f"      opens {r['n_open']} adj {r['n_adj']} liq {r['n_liq']} forced {r['n_forced']} held {r['days_held']}  {decomp_str(s['decomposition'], 'ETH')}")
            if r["days_held"] > 0:
                s["fluke_quarter"] = fluke_check(sidx, ex, "quarter")
                s["by_quarter"] = by_period(sidx, ex, "quarter", extra=dict(held=r["held"][in_sample]))
            results["sensitivity"][f"{k}|{lab}|typical"] = s
    # every other wstETH/WETH market stand-alone (typical), for completeness
    for k in wst_keys + ["weeth945"]:
        if k in arm_list:
            continue
        r = run_loop(arms[k], COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start)
        s = summarise(r["excess"][in_sample], f"{k} stand-alone [typical]", unit="ETH")
        s.update(n_open=r["n_open"], n_close=r["n_close"], n_liq=r["n_liq"], n_forced=r["n_forced"], days_held=r["days_held"],
                 spells=[(str(s0.date()) if s0 is not None else None, str(s1.date()), how) for s0, s1, how in r["spells"][:20]])
        results["sensitivity"][f"{k}|standalone|typical"] = s

    # --- size sweep --------------------------------------------------------------------------------
    log("\n[9] size sweep (typical scenario, headline arm) -- the paper flags strong size dependence")
    for cap in SIZE_SWEEP:
        r = run_loop(arms[HEADLINE_ARM], COST_SCENARIOS["typical"], uq, swap_t, cap, start)
        ex = r["excess"][in_sample] / cap
        s = summarise(ex, f"{HEADLINE_ARM} capital {cap:,.0f} ETH (returns as fraction of capital)", unit="frac")
        s.update(n_open=r["n_open"], days_held=r["days_held"], n_liq=r["n_liq"], mean_lev=float(r["lev"][r["held"]].mean()) if r["held"].any() else None,
                 mean_self_mult=float(r["self_mult"][r["held"]].mean()) if r["held"].any() else None)
        results["size_sweep"][f"{cap:.0f}"] = s

    # --- bug checks -------------------------------------------------------------------------------
    log("\n[10] bug-class checks")
    bc = {}
    a = arms[HEADLINE_ARM]
    # A. look-ahead: (i) synthetic injection -- perturb tomorrow's state, decisions today must not change;
    #    (ii) a deliberately peeking variant must differ from the causal run.
    r_base = runs[(HEADLINE_ARM, "typical")][0]
    a_pert = ArmData(HEADLINE_ARM, meta, frames, shared, grid, K_ACC)
    j = int(np.searchsorted(a_pert.idx.values, _d64(pd.Timestamp("2024-03-15", tz="UTC"))))
    a_pert.rat = a_pert.rat.copy(); a_pert.u = a_pert.u.copy(); a_pert.B = a_pert.B.copy(); a_pert.y_hat = a_pert.y_hat.copy()
    a_pert.rat[j + 1:] *= 3.0
    a_pert.y_hat[j + 1:] *= 0.1
    r_pert = run_loop(a_pert, COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start)
    same_before = bool(np.allclose(r_pert["lev"][:j + 1], r_base["lev"][:j + 1]) and np.allclose(r_pert["excess"][:j], r_base["excess"][:j]))
    r_peek = run_loop(a, COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start, peek=True)
    peek_diff = float(np.abs(r_peek["excess"] - r_base["excess"]).sum())
    bc["A_lookahead"] = dict(injection_decisions_unchanged_before_injection=same_before, peek_variant_abs_diff_eth=peek_diff,
                             peek_total=float(r_peek["excess"][in_sample].sum()), causal_total=float(r_base["excess"][in_sample].sum()))
    log(f"  (A) look-ahead: decisions/P&L up to the injection day unchanged after perturbing later state: {same_before}; "
        f"peeking variant differs from causal run by {peek_diff:.4f} ETH (peek total {r_peek['excess'][in_sample].sum():+.4f} vs causal {r_base['excess'][in_sample].sum():+.4f})")
    # B. off-by-one / realised-vs-instantaneous borrow cost
    rows = {}
    for k in ("wst94_a", "weeth86_a", "wstusdc86"):
        ak = arms[k]
        ex = ak.exists & (ak.idx >= start)
        g = np.log(ak.bidx[1:] / ak.bidx[:-1]) / (np.diff(ak.idx.values).astype("timedelta64[s]").astype(float) / SPY)
        m_ = ex[:-1] & ex[1:] & np.isfinite(g)
        real = float(np.nanmean(g[m_]))
        inst = float(np.nanmean(ak.rb[:-1][m_]))
        corr = float(np.corrcoef(g[m_], ak.rb[:-1][m_])[0, 1])
        rows[k] = dict(realised_borrow_apr=real, instantaneous_start_of_day=inst, corr=corr, min_daily_index_growth=float(np.nanmin(ak.bidx[1:][m_] / ak.bidx[:-1][m_])))
        log(f"  (B) {k}: realised borrow-index APR {real * 100:.3f}% vs start-of-day instantaneous {inst * 100:.3f}% (corr {corr:.3f}); min daily index growth {rows[k]['min_daily_index_growth']:.8f}")
    bc["B_borrow_index"] = rows
    # C. sign checks
    dl_ = np.log(shared["spt"]).diff().dropna()
    bidx_mono = all(bool(np.nanmin(np.diff(arms[k].bidx[arms[k].exists])) >= -1e-12) for k in ("wst94_a", "weeth86_a", "wstusdc86"))
    never = run_loop(arms[HEADLINE_ARM], COST_SCENARIOS["typical"], uq, swap_t, CAPITAL_ETH, start, always_L=1.0)
    bc["C_signs"] = dict(spt_nonneg_days=int((dl_ >= 0).sum()), spt_neg_days=int((dl_ < 0).sum()), borrow_index_monotone=bidx_mono,
                         never_lever_excess_abs_sum=float(np.abs(never["excess"]).sum()), costs_nonneg=bool((r_base["cost_gas"] >= 0).all() and (r_base["cost_swap"] >= 0).all()))
    log(f"  (C) signs: stEthPerToken daily growth >= 0 on {bc['C_signs']['spt_nonneg_days']} days (<0 on {bc['C_signs']['spt_neg_days']}); borrow index monotone {bidx_mono}; "
        f"never-lever run excess |sum| {bc['C_signs']['never_lever_excess_abs_sum']:.2e} ETH (must be ~0); costs non-negative {bc['C_signs']['costs_nonneg']}")
    # D. cherry-pick guard
    bc["D_cherry_pick"] = ("headline market = the spec's primary (the sibling's supply-ranked selection at 2024-06-01, fixed before this run); "
                           f"all 3 scenarios x {len(arm_list)} arms reported incl. the paper's actual largest markets, every other wstETH/weETH-WETH "
                           "market reported stand-alone, size sweep reported, K/H/SAFETY/DL_MIN fixed in the pre-registration block; the only chosen "
                           "quantity (L*) is chosen by the rule itself each day; post-hoc variants are labelled as such and never used for the verdict")
    log(f"  (D) {bc['D_cherry_pick']}")
    # E. float curve vs exact integer implementation
    d = []
    for k in ("wst94_a", "weeth86_a", "wstusdc86"):
        ak = arms[k]
        ex = ak.exists
        d.append(float(np.nanmax(np.abs(ak.rat[ex] * np.array([curve_mult(err_of_u(x)) for x in ak.u[ex]]) - ak.rb[ex]))))
    bc["E_float_vs_exact_max_abs_apr"] = max(d)
    log(f"  (E) float curve_mult(err(u))*rateAtTarget vs exact integer borrow rate: max |diff| {max(d):.2e} APR")
    # G. oracle semantics (per market, computed in [3]): which markets can be liquidated by an LST discount at all
    bc["G_oracle"] = oracle_diag
    # H. self-impact magnitude at entry days
    if r_base["held"].any():
        bc["H_self_impact"] = dict(mean_mult_when_held=float(r_base["self_mult"][r_base["held"]].mean()), max_mult=float(r_base["self_mult"].max()))
        log(f"  (H) self-impact multiplier on the realised borrow index while held: mean {bc['H_self_impact']['mean_mult_when_held']:.4f}, max {bc['H_self_impact']['max_mult']:.4f}")
    # I. panel cross-check already asserted in build_frames
    bc["I_panel_crosscheck"] = "raw totalSupplyAssets/totalBorrowAssets and accrued borrow APR identical to the sibling panel on all common days (asserted)"
    # J. closed-form check of the grid optimiser on the instantaneous (H->0) quadratic branch
    ak = arms["wst94_a"]
    i_ = int(np.searchsorted(ak.idx.values, _d64(start))) + 10
    E_ = CAPITAL_ETH
    Ls = np.arange(1.0, lmax_of(meta["wst94_a"]) + 1e-9, L_STEP)
    ys = 0.035
    rb0 = np.array([proj_borrow_apr(ak.rat[i_], ak.u[i_], (L - 1) * E_, ak.S[i_], ak.B[i_], 1.0, 1e-6, False) for L in Ls])
    e_grid = (Ls - 1) * (ys - rb0)
    Lg = float(Ls[int(np.argmax(e_grid))])
    # closed form on the err>=0 branch: r(x) = rat*(1 + 30(u0 + xE/S - 0.9)) ; x* = (ys - r(0)) / (2*rat*30*E/S)
    rat_, u0, S_ = ak.rat[i_], ak.u[i_], ak.S[i_]
    if u0 >= 0.9:
        r0 = rat_ * (1 + 30 * (u0 - 0.9))
        x_cf = (ys - r0) / (2 * rat_ * 30 * E_ / S_)
        L_cf = float(min(max(1 + x_cf, 1.0), Ls[-1]))
    else:
        # below target the slope is 0.75/0.9 per unit u until u hits 0.9, then 30: evaluate both vertices and the kink
        r0 = rat_ * (1 + (0.75 / 0.9) * (u0 - 0.9))
        x1 = (ys - r0) / (2 * rat_ * (0.75 / 0.9) * E_ / S_)
        x_k = (0.9 - u0) * S_ / E_
        cands = [min(max(x1, 0.0), x_k)]
        rk = rat_
        x2 = x_k + (ys - rk) / (2 * rat_ * 30 * E_ / S_)
        cands.append(min(max(x2, x_k), Ls[-1] - 1))
        vals = [x * (ys - proj_borrow_apr(rat_, u0, x * E_, S_, ak.B[i_], 1.0, 1e-6, False)) for x in cands]
        L_cf = float(min(1 + cands[int(np.argmax(vals))], Ls[-1]))
    bc["J_closed_form"] = dict(L_grid=Lg, L_closed_form=L_cf, u0=float(u0), S=float(S_), rat=float(rat_), y_assumed=ys)
    log(f"  (J) grid optimiser vs closed form at H->0 (u0={u0:.3f}, S={S_:,.0f}, rAT={rat_ * 100:.2f}%, y=3.5%): L_grid {Lg:.2f} vs L_closed_form {L_cf:.2f}")
    results["bug_checks"] = bc

    # --- verdict --------------------------------------------------------------------------------
    gate = bool(sh_["gate4"]) if rh["days_held"] > 0 else False
    fl_ok = bool(sh_.get("fluke_quarter", {}).get("gate4_after_drop", False)) if rh["days_held"] > 0 else False
    results["verdict"] = dict(headline=f"{HEADLINE_ARM}|{HEADLINE_SCENARIO}", gate4=gate, fluke_pass=fl_ok, clears_bar=bool(gate and fl_ok),
                              sharpe=sh_["sharpe"], sharpe_ci=sh_["sharpe_ci"], pf=sh_["pf"], pf_ci=sh_["pf_ci"], days_held=rh["days_held"])
    log("\n" + "=" * 118)
    log(f"VERDICT  headline {HEADLINE_ARM}/{HEADLINE_SCENARIO}: gate4 {'PASS' if gate else 'FAIL'}, fluke {'PASS' if fl_ok else 'FAIL'} -> "
        f"{'CLEARS BAR' if gate and fl_ok else 'DOES NOT CLEAR BAR'}   Sh {sh_['sharpe']} CI {sh_['sharpe_ci']}  PF {sh_['pf']} CI {sh_['pf_ci']}  days held {rh['days_held']}")
    log(f"elapsed {time.time() - t_start:.0f}s")
    RES_PATH.write_text(json.dumps(clean(results), indent=1))
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"wrote {RES_PATH}\nwrote {LOG_PATH}")


if __name__ == "__main__":
    main()
