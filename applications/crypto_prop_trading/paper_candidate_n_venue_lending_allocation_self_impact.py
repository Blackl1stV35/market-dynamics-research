#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: n-Venue Optimal Lending Allocation with Own-Deposit Self-Impact
(Aave v3 / Compound v3 / SparkLend [+ Euler v2, Fluid as a short-span variant], Ethereum mainnet;
USDC, USDT, DAI, WETH books).

Source
------
* Baude, Danos & El Khalloufi (2026), "Capital Allocation on Decentralized Lending Platforms",
  arXiv:2608.24206.  Lender-side problem
      x* = argmax  x0*r + sum_i x_i * s_i( B_i / (S_i + x_i) )   s.t.  sum_i x_i = xi, bounds,
  s_i = u * b_i(u) * (1 - fee_i); for a borrow curve linear in u the FOC is the depressed cubic
  y^3 + p y + q = 0 in y = S_i + x_i (kappa = its unique positive real root, Cardano), the market
  allocation is clamp(kappa - S_i, x_min, x_max) and the multiplier is set on the budget (Brent /
  bisection); for the KINKED curve the paper enumerates the pre-/post-kink regimes and keeps the
  feasible allocation with the highest objective (its Corollary 1: an allocation that lands a
  market exactly on the kink is never optimal on the lender side).  The paper's own empirics are
  Morpho-only (Jan-Apr 2026); this script tests the mechanism on the Aave/Compound/Spark universe
  over 3.5 years, which the paper does not do.
* Chaudhary, Kozhan & Viswanath-Natraj (2022), "Interest Rate Rules in Decentralized Finance:
  Evidence from Compound" -- calibration support only (per-asset slope/kink heterogeneity is real
  and material, so every venue gets ITS OWN on-chain curve).  Contributes no signal.

Pre-registered rule (nothing tuned on the data)
-----------------------------------------------
  Once per day, with ONLY the state observable at the 23:00 UTC block of day d-1 (one full day of
  lag, identical to the confirmed rotation candidate), for each asset book solve the paper's
  problem over that book's live venues with each venue's OWN on-chain curve (constants read at
  that block), the venue's on-chain B_i / S_i, its supply cap (x_max) and the observed supply rate
  as the anchor:  rate_i(x) = r_obs_i * s_i(B_i/(S_i+x)) / s_i(B_i/S_i).
  Rebalance to x* only if the projected H_GAIN_DAYS-day gain over the current allocation exceeds
  the summed gas of the legs required (one withdraw per venue reduced, one supply per venue
  increased, one-time approve per venue).  r (outside option) = 0.  H_GAIN_DAYS = 30 (= the
  confirmed candidate's H_MIN_DAYS).  Closed form (Cardano + bisection) is verified against a
  brute-force optimiser on >= 200 randomly sampled (book, tier, day) triples; the engine uses the
  better of {closed form, multi-start SLSQP} every day (both are just ways of computing the
  argmax that defines the rule).

Capital tiers (the pre-registered claim)
----------------------------------------
  xi in {50k, 250k, 1M, 5M, 25M} USD PER BOOK.  Claim: the n-venue self-impact-aware split beats
  the confirmed binary rotation MORE at large xi.  A flat or inverted capital curve refutes the
  mechanism even if a headline passes.  HEADLINE tier = $1M (fixed before any result was seen);
  cost scenarios (gas units quantile / base fee / tip) are a separate axis, typical = headline.

Mandatory benchmarks (same lag, same costs, same self-impact grading)
---------------------------------------------------------------------
  (i)   best static single venue (ex post, diagnostic only)
  (ii)  the confirmed binary rotation generalised to n venues at the SAME xi, verbatim signal
        (trailing-7d mean of the raw rate, tau = gas / xi * 365 / 30) -- "naive" -- plus a
        self-impact-aware variant of the same rotation ("aware", signal uses the rate at full xi)
  (iii) equal weight across all live venues, rebalanced only when the live set changes (the real
        hurdle: if naive equal-weighting captures the same dispersion the closed form adds nothing)
  GRADED SERIES: G_ii = strategy NET minus benchmark (ii-naive) NET, and G_iii = strategy NET minus
  benchmark (iii) NET, daily USD, summed over the four books at the headline tier.
  clears_bar = gate 4 AND fluke on BOTH G_ii and G_iii at (typical, $1M).  Everything else is
  reported, never used to pick the headline.

Realised accrual (headline) and self-impact grading
---------------------------------------------------
  Realised lender return of period d = growth of the venue's own supply index between the 23:00
  UTC blocks of d and d+1 (Aave/Spark getReserveNormalizedIncome, Comet baseSupplyIndex accrued
  with Comet's linear accrual, Fluid supplyExchangePrice, Euler convertToAssets) -- no APY-snapshot
  proxy (the snapshot proxy is reported as a robustness variant).  A position x_i in venue i is
  graded at realised_i * s_i(B_i/(S_i+x_i)) / s_i(B_i/S_i) with the START-of-period state: the
  self-impact part is necessarily a model (we never actually deposited), it is the contract's own
  deterministic curve, and its fit is measured by inverting the curve on the observed rate
  (implied u vs on-chain B/S) -- and the result is re-graded under perturbed / alternative
  self-impact models (bug check K) because the optimiser and the grader share the curve.

Cost model (HFM_COST_SCENARIOS pattern; optimistic / typical / pessimistic, all disclosed)
------------------------------------------------------------------------------------------
  * Gas units: REAL gasUsed from REAL direct-call receipts, REUSED as data from the two sibling
    measurement CSVs (data/defi_lending/gas_units_measured_receipts.csv: Aave USDC supply/withdraw,
    Comet USDC supply/withdraw, USDC approve; data/morpho_blue/gas_units_measured_receipts_morpho_weth.csv:
    Aave WETH and Comet WETH supply/withdraw).  Substitutions, disclosed: SparkLend is a byte-level
    Aave v3 fork -> Aave units; USDT/DAI legs -> the USDC receipt distribution of the same protocol;
    Comet-WETH supply (3 receipts) -> Comet-USDC; Fluid / Euler (ERC-4626 deposit/withdraw) ->
    Comet-USDC units (same order of magnitude; short-span variant only).
  * Gas price: real baseFeePerGas at the ~23:00 UTC block each day (sibling cache, stale rows
    re-resolved) + scenario tip; ETH at 23:00 UTC (Binance ETHUSDT 1h; daily close for the gap).
  * No deposit/withdraw fee at any of the five protocols; reserve factors / fees are already inside
    the supply-side index used for grading (never charged twice).
  * Interest paid in the book's token is converted to USD at the token's real daily market price
    (DeFiLlama coins API, CoinGecko-sourced; USDC cross-checked vs Binance USDCUSDT); the principal's
    own price exposure is common to every strategy in a book and cancels in the graded excess.

Rigor gate (identical to the FX project's)
------------------------------------------
  1 strictly causal (decision at d uses the block of d-1; synthetic injection + peek/lag checks);
  2 full span, real costs, no cost-free headline;  3 OOS by calendar YEAR for the 2023-02..2026-09
  core (4 buckets; quarters also reported), by calendar QUARTER for the Euler/Fluid variant;
  4 95% moving-block bootstrap CI on annualised Sharpe and PF, CONFIRMED-eligible only if PF CI
  low > 1 and Sharpe CI low > 0;  5 fluke: drop the best year (core) / quarter (variant), gate 4
  must still hold;  6 explicit bug-class checks A-L at the end of the log.

Reused vs built fresh
---------------------
  * COPIED with attribution (not imported -- those modules run top-level setup against other RPCs):
    rpc/_post/rpc_batch/header/block_at/set_head/daily_grid/eth_price_2300utc from
    paper_candidate_morpho_adaptive_curve_rate_projection.py (itself derived from the confirmed
    rotation script); sharpe_pf / block_bootstrap / gate4 / summarise / by-period / fluke
    scaffolding from paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py; the Comet
    index accrual line from the Morpho script.  The confirmed rotation rule is re-implemented here
    as benchmark (ii) with its exact K_MEAN=7 / H_MIN_DAYS=30 / tau construction.
  * The Aave bitmap decoding follows fetch_aave_v3_reserve_config.py (repointed to mevblocker, as
    instructed, because publicnode rejects historical eth_call); the DataProvider cross-check of
    the totals is kept as bug check B.
  * DeFiLlama charts (13 pools, cached in data/defi_lending) are used ONLY as the independent
    cross-check of the on-chain rates and for the reward-contamination audit (apy vs apyBase).
  * Everything else (curve reader for 5 protocols, closed-form + brute-force optimiser, n-venue
    engine, capital-curve analysis, bug checks) is built fresh.  Nothing from problem7_statarb_*.

Usage:  python paper_candidate_n_venue_lending_allocation_self_impact.py [--stage panel|all]
        [--refresh-grid] [--refresh-panel] [--quick]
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

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "defi_nvenue"
DEFI = ROOT / "data" / "defi_lending"
MORPHO_DATA = ROOT / "data" / "morpho_blue"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_n_venue_lending_allocation"
DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "n_venue_lending_allocation_log.txt"
RES_PATH = OUT / "n_venue_lending_allocation_results.json"
GRID_CSV = DATA / "eth_daily_2300utc_grid.csv"
SIBLING_BASEFEE_CSV = DEFI / "eth_basefee_daily_2300utc.csv"
PANEL_CSV = DATA / "daily_panel_onchain.csv"
STRAT_JSON = DATA / "strategy_constants_cache.json"
PRICES_CSV = DATA / "token_prices_daily_usd.csv"
SIBLING_UNITS_CSV = DEFI / "gas_units_measured_receipts.csv"
MORPHO_UNITS_CSV = MORPHO_DATA / "gas_units_measured_receipts_morpho_weth.csv"
ETH_1H = ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_spot_1h.csv"
ETH_GAP = DEFI / "ETHUSDT_spot_1d_gap_2026-07-25_to_2026-09-07.csv"
USDCUSDT_1H = ROOT / "data" / "crypto_stablecoin" / "USDCUSDT_spot_1h.csv"

# --------------------------------------------------------------------------- chain constants
RPC = "https://rpc.mevblocker.io"   # free, keyless ARCHIVE eth_call (publicnode rejects historical eth_call)
WAD = 10**18
RAY = 10**27
SPY = 31_536_000
TWO32 = 2**32
COMET_BASE_INDEX_SCALE = 10**15

TOKEN = {"USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
         "DAI": "0x6B175474E89094C44Da98b954EedeAC495271d0F", "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"}
DECIMALS = {"USDC": 6, "USDT": 6, "DAI": 18, "WETH": 18}
AAVE_POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
AAVE_AP = "0x2f39d218133AFaB8F2B819B1066c7E434Ad94E9e"
SPARK_POOL = "0xC13e21B648A5Ee794902342038FF3aDAB66BE987"
SPARK_AP = "0x02C3eA4e34C0cBd694D2adFa2c690EECbC1793eE"
COMET = {"USDC": "0xc3d688B66703497DAA19211EEdff47f25384cdc3", "USDT": "0x3Afdc9BCA9213A35503b077a6072F3D0d5AB0840",
         "WETH": "0xA17581A9E3356d9A858b789D68B4d866e593aE94"}
FLUID_LIQ_RESOLVER_V1 = "0x741c2Cd25f053a55fd94afF1afAEf146523E1249"   # serves historical blocks (verified 2026-09-08)
EULER_USDC70 = "0x9bd52f2805c6af014132874124686e7b248c2cbb"           # EVK vault symbol eUSDC-70 (Llama poolMeta)

# venue universe.  book = asset.  span_group "core" = 3.5-year set; "short" = Euler/Fluid variant.
VENUES = [
    dict(key="aave_v3_USDC", kind="aave", token="USDC", pool=AAVE_POOL, ap=AAVE_AP, group="core", llama="defillama_aave_v3_usdc_eth_aa70268e.json"),
    dict(key="aave_v3_USDT", kind="aave", token="USDT", pool=AAVE_POOL, ap=AAVE_AP, group="core", llama="defillama_aave_v3_usdt_eth_f981a304.json"),
    dict(key="aave_v3_DAI", kind="aave", token="DAI", pool=AAVE_POOL, ap=AAVE_AP, group="core", llama="defillama_aave_v3_dai_eth_3665ee7e.json"),
    dict(key="aave_v3_WETH", kind="aave", token="WETH", pool=AAVE_POOL, ap=AAVE_AP, group="core", llama="defillama_aave_v3_weth_eth_e880e828.json"),
    dict(key="sparklend_DAI", kind="aave", token="DAI", pool=SPARK_POOL, ap=SPARK_AP, group="core", llama="defillama_sparklend_dai_eth_e26ce7d9.json"),
    dict(key="sparklend_USDT", kind="aave", token="USDT", pool=SPARK_POOL, ap=SPARK_AP, group="core", llama="defillama_sparklend_usdt_eth_8fbe28b8.json"),
    dict(key="sparklend_WETH", kind="aave", token="WETH", pool=SPARK_POOL, ap=SPARK_AP, group="core", llama="defillama_sparklend_weth_eth_24195b31.json"),
    dict(key="compound_v3_USDC", kind="comet", token="USDC", comet=COMET["USDC"], group="core", llama="defillama_compound_v3_usdc_eth_7da72d09.json"),
    dict(key="compound_v3_USDT", kind="comet", token="USDT", comet=COMET["USDT"], group="core", llama="defillama_compound_v3_usdt_eth_f4d5b566.json"),
    dict(key="compound_v3_WETH", kind="comet", token="WETH", comet=COMET["WETH"], group="core", llama="defillama_compound_v3_weth_eth_072f6554.json"),
    dict(key="fluid_USDC", kind="fluid", token="USDC", resolver=FLUID_LIQ_RESOLVER_V1, group="short", llama="defillama_fluid_lending_usdc_eth_4438dabc.json"),
    dict(key="fluid_USDT", kind="fluid", token="USDT", resolver=FLUID_LIQ_RESOLVER_V1, group="short", llama="defillama_fluid_lending_usdt_eth_4e8cc592.json"),
    dict(key="euler_v2_USDC", kind="euler", token="USDC", vault=EULER_USDC70, group="short", llama="defillama_euler_v2_usdc_eth_31a0cd94.json"),
]
BOOKS = ["USDC", "USDT", "DAI", "WETH"]

# --------------------------------------------------------------------------- PRE-REGISTRATION
PANEL_START = "2023-02-06"          # first Aave v3 Ethereum DeFiLlama snapshot (= the confirmed candidate's start)
DECISION_LAG = 1                    # decide for period d with the block of d-1 (confirmed candidate's convention)
H_GAIN_DAYS = 30                    # rebalance iff projected H-day gain > gas of the legs
K_MEAN = 7                          # benchmark (ii): confirmed candidate's trailing-mean window
H_MIN_DAYS = 30                     # benchmark (ii): confirmed candidate's tau horizon
TIERS = [50_000.0, 250_000.0, 1_000_000.0, 5_000_000.0, 25_000_000.0]
HEADLINE_TIER = 1_000_000.0
HEADLINE_SCENARIO = "typical"
DUST_FRAC = 1e-3                    # legs smaller than 0.1% of xi are not executed
LEG_MIN_USD = 1.0
GAS_SAMPLE_HOUR_UTC = 23
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_SENS = (10, 60)
BOOT_CHUNK = 500
SEED = 20260908
UNITS_MIN_PER_YEAR = 5
N_VERIFY = 240                      # closed-form vs brute-force verification triples (>= 200 required)
COST_SCENARIOS = {
    "optimistic":  dict(units_q=0.25, basefee="day",     tip_gwei=0.0),
    "typical":     dict(units_q=0.50, basefee="day",     tip_gwei=1.0),
    "pessimistic": dict(units_q=0.75, basefee="p90_30d", tip_gwei=2.0),
}

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# --------------------------------------------------------------------------- keccak selectors (computed, verified)
from Crypto.Hash import keccak  # noqa: E402  (pycryptodome)


def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


assert k256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", "keccak-256 broken"


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


SIGS = ["getReserveData(address)", "getReserveNormalizedIncome(address)", "getPoolDataProvider()",
        "getInterestRateData(address)", "OPTIMAL_USAGE_RATIO()", "getBaseVariableBorrowRate()",
        "getVariableRateSlope1()", "getVariableRateSlope2()", "getBaseRate()",
        "totalsBasic()", "totalSupply()", "totalBorrow()", "getUtilization()", "getSupplyRate(uint256)",
        "supplyKink()", "supplyPerSecondInterestRateSlopeLow()", "supplyPerSecondInterestRateSlopeHigh()",
        "supplyPerSecondInterestRateBase()", "getOverallTokenData(address)",
        "totalAssets()", "totalBorrows()", "interestRate()", "interestFee()", "interestRateModel()",
        "convertToAssets(uint256)", "baseRate()", "slope1()", "slope2()", "kink()", "symbol()"]
SEL = {s: selector(s) for s in SIGS}
# spot-check against selectors independently verified live on 2026-09-08
assert SEL["getReserveData(address)"] == "0x35ea6a75" and SEL["totalsBasic()"] == "0xb9f0baf7"
assert SEL["getSupplyRate(uint256)"] == "0xd955759d" and SEL["getOverallTokenData(address)"] == "0x29e04fbf"

# --------------------------------------------------------------------------- RPC helpers
# COPIED (attribution: paper_candidate_morpho_adaptive_curve_rate_projection.py) -- mevblocker batched JSON-RPC.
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
        if isinstance(last, dict) and last.get("code") == 3:   # execution reverted: deterministic, do not retry
            return None
        time.sleep(min(2.0 * (i + 1), 20))
    raise RuntimeError(f"rpc {method} {str(params)[:120]} failed: {last}")


def rpc_batch(calls: list[tuple[str, list]], chunk: int = 100) -> list:
    """Batched JSON-RPC; results in order; None for a reverted / failed item."""
    out = [None] * len(calls)
    for c0 in range(0, len(calls), chunk):
        sub = calls[c0:c0 + chunk]
        payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(sub)]
        got = set()
        for attempt in range(6):
            j = _post(payload, retries=3)
            if isinstance(j, list):
                for item in j:
                    i = item.get("id")
                    if i is None:
                        continue
                    if "result" in item and item["result"] is not None:
                        out[c0 + i] = item["result"]
                        got.add(i)
                    elif isinstance(item.get("error"), dict) and item["error"].get("code") == 3:
                        got.add(i)          # reverted: deterministic None
                if len(got) == len(sub):
                    break
            time.sleep(min(2.0 * (attempt + 1), 20))
        for i in range(len(sub)):
            if i not in got:
                try:
                    out[c0 + i] = rpc(sub[i][0], sub[i][1], retries=4)
                except Exception:  # noqa: BLE001
                    out[c0 + i] = None
    return out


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
    """COPIED (attribution: confirmed rotation script)."""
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


def words(hexdata: str) -> list[int]:
    h = hexdata[2:] if hexdata.startswith("0x") else hexdata
    return [int(h[i:i + 64], 16) for i in range(0, len(h) - len(h) % 64, 64)]


def pad32(x) -> str:
    if isinstance(x, str):
        return x[2:].lower().rjust(64, "0")
    return format(int(x), "064x")


def call(to: str, data: str, block):
    return ("eth_call", [{"to": to, "data": data}, hex(block) if isinstance(block, int) else block])


def addr_of(w: int) -> str:
    return "0x" + format(w, "040x")


# --------------------------------------------------------------------------- daily grid, ETH price, token prices
def daily_grid(refresh: bool) -> pd.DataFrame:
    """COPIED (attribution: Morpho script's daily_grid).  Daily ~23:00 UTC blocks + base fee, seeded from
    the confirmed script's cache; rows not within 120 s of 23:00 UTC are re-resolved; last complete day."""
    have = None
    if GRID_CSV.exists() and not refresh:
        have = pd.read_csv(GRID_CSV)
    elif SIBLING_BASEFEE_CSV.exists():
        have = pd.read_csv(SIBLING_BASEFEE_CSV)
    if have is not None:
        have["date"] = pd.to_datetime(have["date"], utc=True)
        have = have[have["lag_s"].abs() <= 120].drop_duplicates("date").set_index("date").sort_index()
    now = pd.Timestamp.now("UTC")
    last_day = now.normalize() - pd.Timedelta(days=1) if now.hour < GAS_SAMPLE_HOUR_UTC else now.normalize()
    dates = pd.date_range(pd.Timestamp(PANEL_START, tz="UTC"), last_day, freq="D", tz="UTC")
    missing = [d for d in dates if have is None or d not in have.index]
    if missing:
        log(f"  resolving {len(missing)} missing/stale 23:00 UTC blocks via {RPC} ...")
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
    have.to_csv(GRID_CSV)
    g = have.reindex(dates)
    assert g["block"].notna().all(), "daily block grid has gaps"
    g["block"] = g["block"].astype(int)
    g["block_ts"] = g["block_ts"].astype(int)
    return g


def eth_price_2300utc(dates: pd.DatetimeIndex) -> pd.Series:
    """COPIED (attribution: confirmed rotation script)."""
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


def token_prices_usd(dates: pd.DatetimeIndex, eth: pd.Series) -> pd.DataFrame:
    """Daily USD prices of USDC / USDT / DAI (DeFiLlama coins API, CoinGecko-sourced, free, keyless) and
    WETH (= ETH 23:00 UTC).  Cached; USDC cross-checked against Binance USDCUSDT in the bug checks."""
    if PRICES_CSV.exists():
        p = pd.read_csv(PRICES_CSV)
        p["date"] = pd.to_datetime(p["date"], utc=True)
        p = p.set_index("date")
        if p.index.min() <= dates[0] and p.index.max() >= dates[-1]:
            out = p.reindex(dates).ffill(limit=5)
            out["WETH"] = eth.reindex(dates).to_numpy()
            return out
    ids = {"USDC": "coingecko:usd-coin", "USDT": "coingecko:tether", "DAI": "coingecko:dai"}
    cols = {}
    CH = 400                                   # the endpoint rejects long spans; chunk it
    for tok, cid in ids.items():
        pts = []
        start = int(dates[0].timestamp()) - 86400
        end = int(dates[-1].timestamp()) + 86400
        while start < end:
            span = min(CH, (end - start) // 86400 + 2)
            r = requests.get(f"https://coins.llama.fi/chart/{cid}?start={start}&span={span}&period=1d", timeout=120)
            r.raise_for_status()
            pts += r.json()["coins"][cid]["prices"]
            start += span * 86400
            time.sleep(0.4)
        s = pd.Series({pd.Timestamp(x["timestamp"], unit="s", tz="UTC").normalize(): float(x["price"]) for x in pts})
        cols[tok] = s[~s.index.duplicated(keep="last")].sort_index()
    p = pd.DataFrame(cols).reindex(dates).ffill(limit=5)
    p.index.name = "date"
    p.to_csv(PRICES_CSV)
    p["WETH"] = eth.reindex(dates).to_numpy()
    return p


# --------------------------------------------------------------------------- curve representation
# A curve is a list of segments (u_lo, u_hi, a, b): rate(u) = a + b*u on [u_lo, u_hi], APR fractions.
# ctype "A": supply(u) = u * borrow(u) * (1 - fee)  (Aave/Spark/Fluid/Euler) ; ctype "B": supply(u) = curve(u) (Comet).
def kinked(base: float, s1: float, s2: float, kink: float) -> list:
    """Aave-style: borrow(u) = base + s1*u/kink (u<=kink); base + s1 + s2*(u-kink)/(1-kink) above."""
    if kink <= 0 or kink >= 1:
        return [(0.0, 1.0, base, s1)]
    b1 = s1 / kink
    b2 = s2 / (1.0 - kink)
    a2 = base + s1 - b2 * kink
    return [(0.0, kink, base, b1), (kink, 1.0, a2, b2)]


def piecewise_points(pts: list[tuple[float, float]]) -> list:
    """Piecewise-linear through (u_k, r_k) points, u ascending from 0 to 1."""
    segs = []
    for (u0, r0), (u1, r1) in zip(pts[:-1], pts[1:]):
        if u1 <= u0:
            continue
        b = (r1 - r0) / (u1 - u0)
        segs.append((u0, u1, r0 - b * u0, b))
    return segs


def curve_eval(segs: list, u: np.ndarray) -> np.ndarray:
    u = np.asarray(u, dtype=float)
    out = np.full(u.shape, np.nan)
    for (lo, hi, a, b) in segs:
        m = (u >= lo - 1e-12) & (u <= hi + 1e-12) & ~np.isfinite(out)
        out[m] = a + b * u[m]
    m = ~np.isfinite(out)
    if m.any():   # extrapolate the end segments
        lo, hi, a, b = segs[0]
        out[m & (u < lo)] = a + b * u[m & (u < lo)]
        lo, hi, a, b = segs[-1]
        out[m & (u > hi)] = a + b * u[m & (u > hi)]
    return out


def supply_eval(ctype: str, segs: list, fee: float, u: np.ndarray) -> np.ndarray:
    u = np.asarray(u, dtype=float)
    if ctype == "A":
        return u * curve_eval(segs, u) * (1.0 - fee)
    return curve_eval(segs, u)


# --------------------------------------------------------------------------- on-chain panel
def bits(x: int, lo: int, n: int) -> int:
    return (x >> lo) & ((1 << n) - 1)


class StrategyCache:
    """Aave-style interest-rate strategy constants.  V1 (DefaultReserveInterestRateStrategy, immutable
    constructor constants -> read once per address); V2 (DefaultReserveInterestRateStrategyV2, per-reserve
    mutable -> read per day); 'special' (e.g. SparkLend's 2023 DAI DSR strategy: only getBaseRate() exists
    -> flat borrow curve at the observed variable rate, disclosed fallback)."""

    def __init__(self):
        self.d = json.loads(STRAT_JSON.read_text()) if STRAT_JSON.exists() else {}

    def save(self):
        STRAT_JSON.write_text(json.dumps(self.d, indent=1))

    def classify(self, strat: str, asset: str, blk: int) -> dict:
        key = strat.lower()
        if key in self.d:
            return self.d[key]
        res = rpc_batch([call(strat, SEL["OPTIMAL_USAGE_RATIO()"], blk), call(strat, SEL["getBaseVariableBorrowRate()"], blk),
                         call(strat, SEL["getVariableRateSlope1()"], blk), call(strat, SEL["getVariableRateSlope2()"], blk),
                         call(strat, SEL["getInterestRateData(address)"] + pad32(asset), blk),
                         call(strat, SEL["getBaseRate()"], blk)])
        if all(r is not None and len(r) >= 66 for r in res[:4]):
            v = [int(r, 16) / RAY for r in res[:4]]
            info = dict(version="V1", optimal=v[0], base=v[1], slope1=v[2], slope2=v[3])
        elif res[4] is not None and len(res[4]) >= 2 + 64 * 4:
            info = dict(version="V2")
        elif res[5] is not None and len(res[5]) >= 66:
            info = dict(version="special_dsr", note="getBaseRate() only (SparkLend DaiInterestRateStrategy)")
        else:
            info = dict(version="unknown")
        self.d[key] = info
        self.save()
        return info


def venue_round1(v: dict, blk: int) -> list:
    if v["kind"] == "aave":
        a = TOKEN[v["token"]]
        return [call(v["pool"], SEL["getReserveData(address)"] + pad32(a), blk),
                call(v["pool"], SEL["getReserveNormalizedIncome(address)"] + pad32(a), blk),
                call(v["ap"], SEL["getPoolDataProvider()"], blk)]
    if v["kind"] == "comet":
        c = v["comet"]
        return [call(c, SEL["totalsBasic()"], blk), call(c, SEL["totalSupply()"], blk), call(c, SEL["totalBorrow()"], blk),
                call(c, SEL["getUtilization()"], blk), call(c, SEL["supplyKink()"], blk),
                call(c, SEL["supplyPerSecondInterestRateSlopeLow()"], blk), call(c, SEL["supplyPerSecondInterestRateSlopeHigh()"], blk),
                call(c, SEL["supplyPerSecondInterestRateBase()"], blk)]
    if v["kind"] == "fluid":
        return [call(v["resolver"], SEL["getOverallTokenData(address)"] + pad32(TOKEN[v["token"]]), blk)]
    if v["kind"] == "euler":
        e = v["vault"]
        return [call(e, SEL["totalAssets()"], blk), call(e, SEL["totalBorrows()"], blk), call(e, SEL["interestRate()"], blk),
                call(e, SEL["interestFee()"], blk), call(e, SEL["interestRateModel()"], blk),
                call(e, SEL["convertToAssets(uint256)"] + pad32(10**18), blk)]
    raise ValueError(v["kind"])


N_R1 = {"aave": 3, "comet": 8, "fluid": 1, "euler": 6}


def decode_round1(v: dict, res: list, blk: int, ts: int, strat_cache: StrategyCache, irm_cache: dict) -> tuple[dict, list]:
    """Returns (partial row, round-2 calls).  Round 2: Aave DataProvider totals (+V2 strategy data);
    Comet getSupplyRate(util); Euler IRM constants (once per IRM address)."""
    row = dict(venue=v["key"], kind=v["kind"], token=v["token"], block=blk, block_ts=ts, ok=False)
    dec = 10 ** DECIMALS[v["token"]]
    r2 = []
    if v["kind"] == "aave":
        rd, ni, pdp = res
        if rd is None or len(rd) < 2 + 64 * 12 or ni is None or pdp is None:
            return row, r2
        w = words(rd)
        cfg = w[0]
        row.update(liq_index_stored=w[1] / RAY, r_obs=w[2] / RAY, r_borrow=w[4] / RAY, r_stable=w[5] / RAY,
                   last_update=w[6], stale_s=ts - w[6], atoken=addr_of(w[8]), strategy=addr_of(w[11]),
                   index=int(ni, 16) / RAY, rf=bits(cfg, 64, 16) / 1e4, cap=float(bits(cfg, 116, 36)),
                   active=bool(bits(cfg, 56, 1)), frozen=bool(bits(cfg, 57, 1)), paused=bool(bits(cfg, 60, 1)),
                   pdp=addr_of(int(pdp, 16)))
        a = TOKEN[v["token"]]
        r2.append(call(row["pdp"], SEL["getReserveData(address)"] + pad32(a), blk))
        info = strat_cache.classify(row["strategy"], a, blk)
        row["strat_version"] = info["version"]
        if info["version"] == "V2":
            r2.append(call(row["strategy"], SEL["getInterestRateData(address)"] + pad32(a), blk))
        elif info["version"] == "V1":
            row["curve_raw"] = json.dumps([info["optimal"], info["base"], info["slope1"], info["slope2"]])
        return row, r2
    if v["kind"] == "comet":
        tb, tsup, tbor, ut, kink, slo, shi, base = res
        if any(r is None or len(r) < 66 for r in (tsup, tbor, ut, kink, slo, shi, base)) or tb is None or len(tb) < 2 + 64 * 8:
            return row, r2
        w = words(tb)
        bsi, bbi, _, _, tsb, tbb, lat, _ = w[:8]
        S = int(tsup, 16) / dec
        B = int(tbor, 16) / dec
        row.update(S=S, B=B, u=int(ut, 16) / WAD, util_raw=int(ut, 16), bsi_raw=bsi, last_update=lat, stale_s=ts - lat,
                   avail=S - B, kink=int(kink, 16) / WAD, s_lo=int(slo, 16) / WAD * SPY, s_hi=int(shi, 16) / WAD * SPY,
                   s_base=int(base, 16) / WAD * SPY, rf=0.0, cap=0.0, frozen=False)
        r2.append(call(v["comet"], SEL["getSupplyRate(uint256)"] + pad32(int(ut, 16)), blk))
        return row, r2
    if v["kind"] == "fluid":
        (od,) = res
        if od is None or len(od) < 2 + 64 * 28:
            return row, r2
        w = words(od)
        S = w[12] / dec
        B = w[13] / dec
        ver = w[15]
        row.update(r_borrow=w[0] / 1e4, r_obs=w[1] / 1e4, rf=w[2] / 1e4, u_stored=w[3] / 1e4, last_update=w[5],
                   stale_s=ts - w[5], index=w[6] / 1e12, S=S, B=B, avail=S - B, u=(B / S if S > 0 else 0.0),
                   cap=0.0, frozen=False, fluid_version=ver)
        if ver == 1:
            kk, r0, rk, rm = w[17] / 1e4, w[18] / 1e4, w[19] / 1e4, w[20] / 1e4
            row["curve_raw"] = json.dumps([[0.0, r0], [kk, rk], [1.0, rm]])
        elif ver == 2:
            k1, k2, r0, r1, r2_, rm = w[22] / 1e4, w[23] / 1e4, w[24] / 1e4, w[25] / 1e4, w[26] / 1e4, w[27] / 1e4
            row["curve_raw"] = json.dumps([[0.0, r0], [k1, r1], [k2, r2_], [1.0, rm]])
        row["ok"] = S > 0 and "curve_raw" in row
        return row, r2
    if v["kind"] == "euler":
        ta, tbo, ir, fee, irm, cta = res
        if any(r is None or len(r) < 66 for r in (ta, tbo, ir, irm, cta)):
            return row, r2
        S = int(ta, 16) / dec
        B = int(tbo, 16) / dec
        irm_addr = addr_of(int(irm, 16))
        row.update(S=S, B=B, u=(B / S if S > 0 else 0.0), avail=S - B, r_borrow=int(ir, 16) / RAY * SPY,
                   rf=(int(fee, 16) / 1e4 if fee else 0.0), index=int(cta, 16) / 1e18, irm=irm_addr, cap=0.0, frozen=False)
        row["r_obs"] = row["r_borrow"] * row["u"] * (1.0 - row["rf"])
        if irm_addr.lower() not in irm_cache:
            r2 += [call(irm_addr, SEL["baseRate()"], blk), call(irm_addr, SEL["slope1()"], blk),
                   call(irm_addr, SEL["slope2()"], blk), call(irm_addr, SEL["kink()"], blk)]
        return row, r2
    return row, r2


def decode_round2(v: dict, row: dict, res: list, irm_cache: dict) -> dict:
    dec = 10 ** DECIMALS[v["token"]]
    if v["kind"] == "aave":
        if "strategy" not in row or not res or res[0] is None or len(res[0]) < 2 + 64 * 12:
            return row
        w = words(res[0])
        tot_a, st_debt, var_debt = w[2] / dec, w[3] / dec, w[4] / dec
        row.update(S=tot_a, B=st_debt + var_debt, B_stable=st_debt, avail=tot_a - st_debt - var_debt,
                   pdp_liq_rate=w[5] / RAY, pdp_liq_index=w[9] / RAY)
        row["u"] = row["B"] / row["S"] if row["S"] > 0 else 0.0
        if row.get("strat_version") == "V2":
            if len(res) > 1 and res[1] is not None and len(res[1]) >= 2 + 64 * 4:
                ww = words(res[1])
                row["curve_raw"] = json.dumps([ww[0] / RAY, ww[1] / RAY, ww[2] / RAY, ww[3] / RAY])
        row["ok"] = bool(row.get("active", False)) and row["S"] > 0 and row.get("last_update", 0) > 0
        return row
    if v["kind"] == "comet":
        if "bsi_raw" not in row or not res or res[0] is None or len(res[0]) < 66:
            return row
        row["r_obs"] = int(res[0], 16) / WAD * SPY
        rate_ps = int(res[0], 16)
        bsi = row["bsi_raw"] + (row["bsi_raw"] * rate_ps * max(row["stale_s"], 0)) // WAD   # Comet linear accrual (Morpho script)
        row["index"] = bsi / COMET_BASE_INDEX_SCALE
        row["ok"] = row["S"] > 0 and row.get("last_update", 0) > 0
        return row
    if v["kind"] == "euler":
        if "irm" not in row:
            return row
        key = row["irm"].lower()
        if key not in irm_cache and len(res) >= 4 and all(r is not None for r in res[:4]):
            base, s1, s2, kk = [int(r, 16) for r in res[:4]]
            irm_cache[key] = dict(base=base / RAY * SPY, slope1=s1 * TWO32 / RAY * SPY, slope2=s2 * TWO32 / RAY * SPY,
                                  kink=kk / TWO32)
            (DATA / "euler_irm_cache.json").write_text(json.dumps(irm_cache, indent=1))
        if key in irm_cache:
            c = irm_cache[key]
            row["curve_raw"] = json.dumps([c["base"], c["slope1"], c["slope2"], c["kink"]])
            row["ok"] = row["S"] > 0
        return row
    return row


def build_panel(venues: list[dict], grid: pd.DataFrame, refresh: bool) -> pd.DataFrame:
    """Resumable daily panel: one row per (date, venue) with the accrued as-of-block state and the
    venue's curve constants at that block."""
    have = None
    if PANEL_CSV.exists() and not refresh:
        have = pd.read_csv(PANEL_CSV, low_memory=False)
        have["date"] = pd.to_datetime(have["date"], utc=True)
    done = set()
    if have is not None:
        done = set(zip(have["date"].dt.strftime("%Y-%m-%d"), have["venue"]))
    todo = [(d, v) for d in grid.index for v in venues if (d.strftime("%Y-%m-%d"), v["key"]) not in done]
    rows = [] if have is None else have.to_dict("records")
    strat_cache = StrategyCache()
    irm_cache = json.loads((DATA / "euler_irm_cache.json").read_text()) if (DATA / "euler_irm_cache.json").exists() else {}
    if todo:
        log(f"  sampling {len(todo)} (day, venue) states via batched archive eth_call ({RPC}) ...")
        t0 = time.time()
        # group by day to keep batches coherent
        by_day: dict = {}
        for d, v in todo:
            by_day.setdefault(d, []).append(v)
        days = sorted(by_day)
        DAYS_PER_BATCH = 6
        n_done = 0
        for c0 in range(0, len(days), DAYS_PER_BATCH):
            chunk = days[c0:c0 + DAYS_PER_BATCH]
            calls, spans = [], []
            for d in chunk:
                blk = int(grid.loc[d, "block"])
                ts = int(grid.loc[d, "block_ts"])
                for v in by_day[d]:
                    cs = venue_round1(v, blk)
                    spans.append((d, v, blk, ts, len(calls), len(cs)))
                    calls.extend(cs)
            res = rpc_batch(calls)
            calls2, spans2, partial = [], [], []
            for d, v, blk, ts, off, n in spans:
                row, r2 = decode_round1(v, res[off:off + n], blk, ts, strat_cache, irm_cache)
                spans2.append((d, v, row, len(calls2), len(r2)))
                calls2.extend(r2)
            res2 = rpc_batch(calls2) if calls2 else []
            for d, v, row, off, n in spans2:
                row = decode_round2(v, row, res2[off:off + n], irm_cache)
                row["date"] = d
                rows.append(row)
            n_done += len(chunk)
            if (c0 // DAYS_PER_BATCH) % 10 == 0 or c0 + DAYS_PER_BATCH >= len(days):
                pd.DataFrame(rows).to_csv(PANEL_CSV, index=False)
                log(f"    {n_done}/{len(days)} days  {time.time() - t0:.0f}s")
        pd.DataFrame(rows).to_csv(PANEL_CSV, index=False)
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"], utc=True)
    return df


def row_curve(row: dict) -> tuple[str, list, str]:
    """(ctype, segments, source) for a panel row; fallback flat-borrow curve where the constants are unreadable."""
    kind = row["kind"]
    raw = row.get("curve_raw")
    if isinstance(raw, str) and raw and raw != "nan":
        c = json.loads(raw)
        if kind == "aave":
            opt, base, s1, s2 = c
            return "A", kinked(base, s1, s2, opt), f"aave_{row.get('strat_version')}"
        if kind == "comet":
            pass
        if kind == "fluid":
            return "A", piecewise_points([tuple(p) for p in c]), f"fluid_v{int(row.get('fluid_version', 0))}"
        if kind == "euler":
            base, s1, s2, kk = c
            segs = [(0.0, kk, base, s1), (kk, 1.0, base + (s1 - s2) * kk, s2)] if 0 < kk < 1 else [(0.0, 1.0, base, s1)]
            return "A", segs, "euler_linear_kink"
    if kind == "comet":
        kk, slo, shi, base = row["kink"], row["s_lo"], row["s_hi"], row["s_base"]
        segs = [(0.0, kk, base, slo), (kk, 1.0, base + (slo - shi) * kk, shi)] if 0 < kk < 1 else [(0.0, 1.0, base, slo)]
        return "B", segs, "comet_supply_curve"
    # fallback: flat borrow curve at the observed variable rate (SparkLend 2023 DSR strategy; disclosed)
    rb = float(row.get("r_borrow", np.nan))
    if np.isfinite(rb):
        return "A", [(0.0, 1.0, rb, 0.0)], "fallback_flat_observed_borrow"
    return "A", [(0.0, 1.0, 0.0, 0.0)], "none"



# =========================================================================== ENGINE
from scipy.optimize import minimize  # noqa: E402


# --------------------------------------------------------------------------- venue state & rate model
class VState:
    """One venue on one decision day: everything the optimiser / grader needs."""
    __slots__ = ("S", "B", "fee", "ctype", "segs", "anchor", "xmax", "s0", "r_obs", "key", "j")

    def __init__(self, S, B, fee, ctype, segs, r_obs, xmax, key, j):
        self.S, self.B, self.fee, self.ctype, self.segs = float(S), float(B), float(fee), ctype, segs
        self.r_obs, self.xmax, self.key, self.j = float(r_obs), float(xmax), key, j
        u0 = self.B / self.S if self.S > 0 else 0.0
        s0 = float(supply_eval(ctype, segs, self.fee, np.array([u0]))[0])
        self.s0 = s0
        # anchor: observed rate / curve rate at the current utilisation (1.0 if the curve is exact)
        self.anchor = (self.r_obs / s0) if (s0 > 1e-12 and np.isfinite(self.r_obs)) else 1.0

    def rate(self, x):
        """Supply APR (fraction) the lender earns after depositing x (vectorised)."""
        x = np.asarray(x, dtype=float)
        if self.S <= 0 or self.B <= 0 or self.s0 <= 1e-12:
            return np.full(x.shape, max(self.r_obs, 0.0) if self.B <= 0 and self.S > 0 else 0.0)
        u = self.B / (self.S + x)
        return self.anchor * supply_eval(self.ctype, self.segs, self.fee, u)

    def haircut(self, x):
        """rate(x)/rate(0) -- the multiplicative self-impact applied to a realised return."""
        if self.S <= 0 or self.B <= 0 or self.s0 <= 1e-12:
            return np.ones(np.shape(np.asarray(x, dtype=float)))
        u = self.B / (self.S + np.asarray(x, dtype=float))
        return supply_eval(self.ctype, self.segs, self.fee, u) / self.s0

    def f(self, x):
        x = np.asarray(x, dtype=float)
        return x * self.rate(x)


# --------------------------------------------------------------------------- closed form (Cardano) per segment
def cubic_positive_root(p: float, q: float) -> tuple[float, str]:
    """Unique positive real root of y^3 + p y + q = 0 with q < 0 (the lender FOC; roots sum to 0 and
    multiply to -q > 0, hence EXACTLY one positive root).  Cardano when the discriminant is negative
    (one real root), trigonometric form when three real roots exist -- root SELECTION is the bug the
    candidate flags; cross-checked against numpy.roots in bug check D."""
    disc = -(4.0 * p ** 3 + 27.0 * q ** 2)
    if disc < 0:
        inner = math.sqrt(q * q / 4.0 + p ** 3 / 27.0)
        y = np.cbrt(-q / 2.0 + inner) + np.cbrt(-q / 2.0 - inner)
        return float(y), "cardano_1real"
    # three real roots: pick the positive one
    r = math.sqrt(-p / 3.0)
    arg = max(-1.0, min(1.0, (3.0 * q) / (2.0 * p) * math.sqrt(-3.0 / p)))
    phi = math.acos(arg) / 3.0
    roots = [2.0 * r * math.cos(phi - 2.0 * math.pi * k / 3.0) for k in range(3)]
    pos = [y for y in roots if y > 0]
    return (max(pos) if pos else float("nan")), "trig_3real"


def segment_stationary(st: VState, seg: tuple, lam: float) -> float:
    """x solving f'(x) = lam on one linear segment (a + b u) of the venue's curve; +inf if f' > lam always."""
    lo, hi, a, b = seg
    S, B = st.S, st.B
    if st.ctype == "A":
        c = (1.0 - st.fee) * st.anchor
        if b == 0.0:
            if a <= 0.0 or c <= 0:
                return -np.inf
            y = math.sqrt(c * a * B * S / lam)
            return y - S
        p = c * B * (b * B - a * S) / lam
        q = -2.0 * c * b * B * B * S / lam
        y, _ = cubic_positive_root(p, q)
        return y - S if np.isfinite(y) else -np.inf
    # type B: supply(u) = a + b u ; f'(x) = anchor*(a + b B S / y^2)
    c = st.anchor
    if b == 0.0:
        return np.inf if c * a > lam else -np.inf
    if lam <= c * a:
        return np.inf
    y = math.sqrt(c * b * B * S / (lam - c * a))
    return y - S


def best_response(st: VState, lam: float, xmin: float, xmax: float) -> float:
    """argmax_x f(x) - lam x over [xmin, xmax] via the paper's regime enumeration: per segment the
    clamped stationary point (plus the segment ends), best value across segments."""
    if xmax <= xmin + 1e-12:
        return xmin
    if st.S <= 0 or st.B <= 0:
        return xmin if st.rate(0.0) <= lam else xmax
    u0 = st.B / st.S
    cands = [xmin, xmax]
    for seg in st.segs:
        lo, hi, a, b = seg
        # u in [lo, hi] <=> x in [B/hi - S, B/lo - S]
        x_lo = st.B / hi - st.S if hi > 0 else np.inf
        x_hi = st.B / lo - st.S if lo > 0 else np.inf
        x_lo, x_hi = max(x_lo, xmin), min(x_hi, xmax)
        if x_hi < x_lo:
            continue
        xs = segment_stationary(st, seg, lam)
        cands.append(min(max(xs, x_lo), x_hi))
        cands.extend([x_lo, x_hi])
    xs = np.array(cands, dtype=float)
    xs = xs[np.isfinite(xs)]
    xs = np.clip(xs, xmin, xmax)
    vals = st.f(xs) - lam * xs
    return float(xs[int(np.argmax(vals))])


def closed_form_lagrangian(states: list[VState], xi: float, xmins: np.ndarray, xmaxs: np.ndarray) -> np.ndarray:
    """NAIVE Lagrangian solution (audit only): bisection on lambda for sum_i x_i(lambda) = xi with each venue's
    unrestricted best response.  With a KINK the best response jumps in lambda, so this can stall short of
    the optimum -- exactly what the regime enumeration below (the paper's algorithm) fixes."""
    m = len(states)
    if m == 0:
        return np.zeros(0)
    xmaxs = np.minimum(xmaxs, xi)
    lam_lo = 1e-12
    x_lo = np.array([best_response(s, lam_lo, xmins[j], xmaxs[j]) for j, s in enumerate(states)])
    if x_lo.sum() <= xi * (1 + 1e-9):
        return x_lo                                     # budget not binding (caps): remainder idle
    lam_hi = max(float(s.rate(0.0)) for s in states) * 1.05 + 1e-9
    x_hi = np.array([best_response(s, lam_hi, xmins[j], xmaxs[j]) for j, s in enumerate(states)])
    for _ in range(80):
        lam = 0.5 * (lam_lo + lam_hi)
        x = np.array([best_response(s, lam, xmins[j], xmaxs[j]) for j, s in enumerate(states)])
        if x.sum() > xi:
            lam_lo, x_lo = lam, x
        else:
            lam_hi, x_hi = lam, x
    x = x_hi.copy()
    resid = xi - x.sum()
    # residual (bisection tolerance or a kink-induced jump): to the best marginal venue with room, greedily
    for _ in range(3 * m):
        if resid <= 1e-9 * xi:
            break
        room = xmaxs - x
        marg = np.array([float(s.f(x[j] + 1e-6 * xi) - s.f(x[j])) / (1e-6 * xi) if room[j] > 0 else -np.inf
                         for j, s in enumerate(states)])
        j = int(np.argmax(marg))
        if not np.isfinite(marg[j]):
            break
        add = min(resid, room[j])
        x[j] += add
        resid -= add
    return x


def venue_regimes(st: VState, xmin: float, xmax: float) -> list:
    """Per venue: the curve segments (regimes) reachable with x in [xmin, xmax], as (x_lo, x_hi, seg)."""
    if st.S <= 0 or st.B <= 0:
        return [(xmin, xmin, None)]
    out = []
    for seg in st.segs:
        lo, hi, a, b = seg
        x_lo = st.B / hi - st.S if hi > 0 else np.inf
        x_hi = st.B / lo - st.S if lo > 0 else np.inf
        x_lo, x_hi = max(x_lo, xmin), min(x_hi, xmax)
        if x_hi >= x_lo:
            out.append((x_lo, x_hi, seg))
    return out or [(xmin, xmin, None)]


def closed_form_allocation(states: list[VState], xi: float, xmins: np.ndarray, xmaxs: np.ndarray) -> np.ndarray:
    """The paper's algorithm for the kinked curve: enumerate the regime (segment) of every venue, solve each
    regime combination by bisection on lambda with the per-segment closed form (Cardano / sqrt), keep the
    feasible allocation with the highest objective.  Within a fixed regime every venue's f is concave on its
    segment, so the response to lambda is continuous and the budget equation has an exact solution."""
    import itertools
    m = len(states)
    if m == 0:
        return np.zeros(0)
    xmaxs = np.minimum(xmaxs, xi)
    regimes = [venue_regimes(s, xmins[j], xmaxs[j]) for j, s in enumerate(states)]
    lam_max = max(float(s.rate(0.0)) for s in states) * 1.05 + 1e-9
    best_x, best_v = None, -np.inf

    def resp(combo, lam):
        x = np.zeros(m)
        for j, (x_lo, x_hi, seg) in enumerate(combo):
            if seg is None:
                x[j] = x_lo
            else:
                xs = segment_stationary(states[j], seg, lam)
                x[j] = min(max(xs, x_lo), x_hi)
        return x

    for combo in itertools.product(*regimes):
        lo = sum(c[0] for c in combo)
        if lo > xi * (1 + 1e-9):
            continue
        x0 = resp(combo, 1e-12)                                # unconstrained (lambda -> 0+) per-segment maximisers
        if x0.sum() <= xi * (1 + 1e-9):
            x = x0                                             # budget not binding: x.rate(x) is hump-shaped, idle the rest
        else:
            lam_lo, lam_hi = 1e-12, lam_max
            x_hi = resp(combo, lam_hi)
            for _ in range(80):
                lam = 0.5 * (lam_lo + lam_hi)
                x = resp(combo, lam)
                if x.sum() > xi:
                    lam_lo = lam
                else:
                    lam_hi, x_hi = lam, x
            x = x_hi.copy()
            resid = xi - x.sum()
            for j, (x_lo, x_hi_j, seg) in enumerate(combo):     # bisection tolerance only (response is continuous)
                if resid <= 1e-12 * xi:
                    break
                add = min(resid, x_hi_j - x[j])
                if add > 0:
                    x[j] += add
                    resid -= add
        v = objective(states, x)
        if v > best_v:
            best_x, best_v = x, v
    return best_x if best_x is not None else np.zeros(m)


def objective(states: list[VState], x: np.ndarray) -> float:
    return float(sum(s.f(x[j]) for j, s in enumerate(states)))


def numeric_allocation(states: list[VState], xi: float, xmaxs: np.ndarray, starts: list[np.ndarray]) -> np.ndarray:
    m = len(states)
    xmaxs = np.minimum(xmaxs, xi)
    best_x, best_v = None, -np.inf
    cons = [{"type": "ineq", "fun": lambda x: xi - x.sum()}]
    for x0 in starts:
        x0 = np.clip(np.asarray(x0, dtype=float), 0, xmaxs)
        try:
            r = minimize(lambda x: -objective(states, x), x0, method="SLSQP", bounds=[(0.0, xmaxs[j]) for j in range(m)],
                         constraints=cons, options=dict(maxiter=200, ftol=1e-12))
            xr = np.clip(r.x, 0, xmaxs)
            if xr.sum() > xi:
                xr *= xi / xr.sum()
            v = objective(states, xr)
        except Exception:  # noqa: BLE001
            continue
        if v > best_v:
            best_x, best_v = xr, v
    return best_x if best_x is not None else starts[0]


def solve_allocation(states: list[VState], xi: float, xmaxs: np.ndarray, extra_starts: list | None = None) -> tuple[np.ndarray, float, float]:
    """The pre-registered argmax: closed form, then multi-start SLSQP polish; the better objective wins.
    Returns (x, objective, closed-form objective)."""
    m = len(states)
    xmins = np.zeros(m)
    x_cf = closed_form_allocation(states, xi, xmins, xmaxs)
    v_cf = objective(states, x_cf)
    caps = np.minimum(xmaxs, xi)
    starts = [x_cf, np.minimum(np.full(m, xi / m), caps), np.minimum(np.full(m, 0.01 * xi / m), caps)]
    if m > 1:
        j = int(np.argmax([s.rate(0.0) for s in states]))
        e = np.zeros(m)
        e[j] = min(xi, caps[j])
        starts.append(e)
    if extra_starts:
        starts += list(extra_starts)
    x_num = numeric_allocation(states, xi, xmaxs, starts)
    v_num = objective(states, x_num)
    if v_num > v_cf * (1 + 1e-10) + 1e-12:
        return x_num, v_num, v_cf
    return x_cf, v_cf, v_cf


def grid_bruteforce(states: list[VState], xi: float, xmaxs: np.ndarray, n: int | None = None) -> tuple[np.ndarray, float]:
    """Dense simplex grid (verification only)."""
    m = len(states)
    caps = np.minimum(xmaxs, xi)
    if m == 1:
        xs = np.linspace(0, caps[0], 4001)
        v = states[0].f(xs)
        return np.array([xs[int(np.argmax(v))]]), float(v.max())
    n = n or {2: 4001, 3: 301, 4: 71}.get(m, 41)
    axes = [np.linspace(0, caps[j], n) for j in range(m - 1)]
    mesh = np.meshgrid(*axes, indexing="ij")
    X = [g.ravel() for g in mesh]
    last = xi - sum(X)
    ok = last >= -1e-9
    last = np.clip(last, 0, caps[m - 1])
    X.append(last)
    tot = sum(states[j].f(X[j]) for j in range(m))
    tot = np.where(ok, tot, -np.inf)
    i = int(np.argmax(tot))
    return np.array([X[j][i] for j in range(m)]), float(tot[i])


# --------------------------------------------------------------------------- book construction
class Book:
    def __init__(self, token: str, venues: list[dict], panel: pd.DataFrame, grid: pd.DataFrame, prices: pd.DataFrame,
                 llama: dict):
        self.token = token
        self.venues = venues
        self.keys = [v["key"] for v in venues]
        self.dates = grid.index
        n, m = len(self.dates), len(venues)
        self.n, self.m = n, m
        P = panel.set_index(["date", "venue"]).sort_index()
        f = lambda: np.full((n, m), np.nan)  # noqa: E731
        self.exists = np.zeros((n, m), dtype=bool)
        self.r_obs, self.r_borrow, self.S, self.B, self.avail, self.index, self.fee, self.cap, self.stale = (f() for _ in range(9))
        self.frozen = np.zeros((n, m), dtype=bool)
        self.ctype = np.empty((n, m), dtype=object)
        self.segs = np.empty((n, m), dtype=object)
        self.csrc = np.empty((n, m), dtype=object)
        self.llama_base, self.llama_reward = f(), f()
        for j, v in enumerate(venues):
            sub = P.xs(v["key"], level="venue").reindex(self.dates)
            ok = sub["ok"].fillna(False).astype(bool).to_numpy()
            self.exists[:, j] = ok
            for col, arr in (("r_obs", self.r_obs), ("r_borrow", self.r_borrow), ("S", self.S), ("B", self.B),
                             ("avail", self.avail), ("index", self.index), ("rf", self.fee), ("cap", self.cap), ("stale_s", self.stale)):
                if col in sub:
                    arr[:, j] = pd.to_numeric(sub[col], errors="coerce").to_numpy()
            if "frozen" in sub:
                self.frozen[:, j] = sub["frozen"].fillna(False).astype(bool).to_numpy()
            recs = sub.to_dict("records")
            for d, rec in enumerate(recs):
                if ok[d]:
                    rec["kind"] = v["kind"]
                    ct, sg, src = row_curve(rec)
                    self.ctype[d, j], self.segs[d, j], self.csrc[d, j] = ct, sg, src
            ll = llama.get(v["key"])
            if ll is not None:
                self.llama_base[:, j] = ll["apyBase"].reindex(self.dates).to_numpy() / 100.0
                self.llama_reward[:, j] = ll["apyReward"].reindex(self.dates).fillna(0).to_numpy() / 100.0
        self.exists &= np.isfinite(self.r_obs) & np.isfinite(self.S) & (self.S > 0)
        self.fee = np.nan_to_num(self.fee, nan=0.0)
        # realised period return: index growth block_d -> block_{d+1}
        self.ret = np.full((n, m), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.ret[:-1] = self.index[1:] / self.index[:-1] - 1.0
        both = self.exists & np.r_[self.exists[1:], np.zeros((1, m), dtype=bool)]
        self.ret[~both] = np.nan
        self.price = prices[token].reindex(self.dates).to_numpy()
        self.gas_units_keys = [venue_gas_keys(v) for v in venues]

    def state(self, d: int, j: int, holding: float = 0.0) -> VState:
        cap = self.cap[d, j]
        if self.frozen[d, j]:
            xmax = holding
        elif np.isfinite(cap) and cap > 0:
            xmax = max(0.0, cap - self.S[d, j])
            xmax = max(xmax, holding)          # existing holdings are not evicted by a cap
        else:
            xmax = np.inf
        return VState(self.S[d, j], self.B[d, j], self.fee[d, j], self.ctype[d, j], self.segs[d, j], self.r_obs[d, j], xmax,
                      self.keys[j], j)

    def live(self, d: int) -> np.ndarray:
        return self.exists[d]


# --------------------------------------------------------------------------- gas
def venue_gas_keys(v: dict) -> tuple[str, str]:
    """(withdraw-units key, supply-units key) -- see the cost-model docstring for the substitutions."""
    tok = v["token"]
    if v["kind"] == "aave":
        return ("aave_withdraw_weth", "aave_supply_weth") if tok == "WETH" else ("aave_withdraw", "aave_supply")
    if v["kind"] == "comet":
        return ("comet_withdraw_weth", "comet_supply_weth") if tok == "WETH" else ("comet_withdraw", "comet_supply")
    return ("comet_withdraw", "comet_supply")      # fluid / euler (ERC-4626): Comet-USDC direct-call units, disclosed


def _q(g: pd.Series) -> dict:
    return dict(n=int(len(g)), p25=float(g.quantile(0.25)), p50=float(g.median()), p75=float(g.quantile(0.75)), mean=float(g.mean()))


def gas_unit_quantiles() -> dict:
    sb = pd.read_csv(SIBLING_UNITS_CSV)
    sb = sb[sb["status"] == 1].copy()
    sb["year"] = sb["epoch"].str[:4].astype(int)
    out = {}
    for key in ("aave_supply", "aave_withdraw", "comet_supply", "comet_withdraw", "usdc_approve"):
        g = sb[sb["key"] == key]
        d = _q(g["gas_used"])
        d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
        d["source"] = "REUSED: confirmed rotation script's measured USDC direct-call receipts"
        out[key] = d
    if MORPHO_UNITS_CSV.exists():
        mo = pd.read_csv(MORPHO_UNITS_CSV)
        mo = mo[mo["status"] == 1].copy()
        mo["year"] = mo["epoch"].str[:4].astype(int)
        for key in ("aave_supply_weth", "aave_withdraw_weth", "comet_supply_weth", "comet_withdraw_weth"):
            g = mo[mo["key"] == key]
            if len(g) >= 10:
                d = _q(g["gas_used"])
                d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
                d["source"] = "REUSED: Morpho script's measured WETH direct-call receipts"
                out[key] = d
    for side in ("supply", "withdraw"):
        for proto in ("aave", "comet"):
            k = f"{proto}_{side}_weth"
            if k not in out:
                out[k] = dict(out[f"{proto}_{side}"], fallback=f"FALLBACK: {proto} USDC receipts (WETH direct calls too sparse)")
    out["approve"] = out.pop("usdc_approve")
    return out


_QN = {0.25: "p25", 0.5: "p50", 0.75: "p75"}


def units_for(uq: dict, key: str, q: float, year: int) -> float:
    by = uq[key].get("by_year", {})
    if year in by and by[year]["n"] >= UNITS_MIN_PER_YEAR:
        return by[year][_QN[q]]
    return uq[key][_QN[q]]


def gas_table(grid: pd.DataFrame, eth: pd.Series, uq: dict, scen: str, gas_mult: float = 1.0) -> dict:
    """USD gas per (day, units key) for a scenario."""
    sc = COST_SCENARIOS[scen]
    fee_day = grid["basefee_gwei"].astype(float)
    fee = fee_day if sc["basefee"] == "day" else fee_day.rolling(30, min_periods=5).quantile(0.90).fillna(fee_day)
    usd_per_gas = (fee + sc["tip_gwei"]) * 1e-9 * eth.reindex(grid.index) * gas_mult
    yrs = grid.index.year
    out = {}
    for key in uq:
        u = np.array([units_for(uq, key, sc["units_q"], int(y)) for y in yrs])
        out[key] = (u * usd_per_gas.to_numpy())
    out["_usd_per_gas"] = usd_per_gas.to_numpy()
    return out


# --------------------------------------------------------------------------- engine
_XSTAR_CACHE: dict = {}      # x*(state, xi) is a pure function of the decision-day state: shared across cost scenarios


class Run:
    __slots__ = ("pnl", "gas", "reb", "pos", "gross", "obj", "nlegs", "first", "idle")


def run_book(bk: Book, xi_usd: float, gas: dict, policy: str, lag: int = DECISION_LAG, grade: str = "index",
             impact_grade: str = "curve", impact_scale: float = 1.0, gamma: float = 0.0, rewards: bool = False,
             inject: tuple | None = None, gas_on: bool = True, h_gain: float = H_GAIN_DAYS) -> Run:
    """Daily loop for one book.  policy: optimal | naive_rot | aware_rot | equal | static:<key> | oracle.
    Decisions for period d use the block of day d-lag; execution at block_d priced with day-d gas; the
    position earns period d = [block_d, block_{d+1}) graded with day-d state."""
    n, m = bk.n, bk.m
    R = Run()
    R.pnl, R.gas, R.gross, R.obj, R.idle = (np.zeros(n) for _ in range(5))
    R.reb = np.zeros(n, dtype=bool)
    R.pos = np.zeros((n, m))
    R.nlegs = 0
    R.first = -1
    approved = np.zeros(m, dtype=bool)
    x_cur = np.zeros(m)
    xi_tok = None
    cur_venue = -1
    dust_abs = None
    r_sig = bk.r_obs.copy()
    if inject is not None:                      # synthetic look-ahead injection (bug check F)
        j_inj, d_inj, add = inject
        r_sig[d_inj:, j_inj] = r_sig[d_inj:, j_inj] + add

    def st_at(d, j, hold=0.0):
        s = bk.state(d, j, hold)
        if inject is not None and j == inject[0] and d >= inject[1]:
            s.r_obs = float(r_sig[d, j])
            s.anchor = s.r_obs / s.s0 if s.s0 > 1e-12 else 1.0
        if impact_scale != 1.0:                 # curve-slope misspecification variant (bug check K)
            s.segs = [(lo, hi, a + b * (1 - impact_scale) * (s.B / s.S if s.S > 0 else 0), b * impact_scale) for (lo, hi, a, b) in s.segs]
            u0 = s.B / s.S if s.S > 0 else 0.0
            s.s0 = float(supply_eval(s.ctype, s.segs, s.fee, np.array([u0]))[0])
            s.anchor = s.r_obs / s.s0 if s.s0 > 1e-12 else 1.0
        return s

    def leg_gas(d, j, side):
        wk, sk = bk.gas_units_keys[j]
        return float(gas[wk if side == "w" else sk][d])

    for d in range(n):
        dd = d - lag
        if dd < 0 or dd >= n:
            R.pos[d] = x_cur
            continue
        live = bk.live(dd)
        if xi_tok is None:
            if not live.any() or not np.isfinite(bk.price[dd]):
                continue
            xi_tok = xi_usd / float(bk.price[dd])
            dust_abs = DUST_FRAC * xi_tok
            R.first = d
        px_dec = float(bk.price[dd]) if np.isfinite(bk.price[dd]) else float(bk.price[d])
        # ---------------- target allocation under the policy
        target = None
        legs_extra = 0.0
        if policy in ("optimal", "oracle"):
            ds = d if policy == "oracle" else dd
            lv = bk.live(ds)
            idx = np.where(lv)[0]
            if len(idx):
                states = [st_at(ds, j, x_cur[j]) for j in idx]
                xmaxs = np.array([s.xmax for s in states])
                ck = (id(bk), ds, round(xi_tok, 6), tuple(np.round(xmaxs, 6).tolist()), impact_scale, inject)
                hit = _XSTAR_CACHE.get(ck)
                if hit is None:
                    x_star, v_star, _ = solve_allocation(states, xi_tok, xmaxs)
                    _XSTAR_CACHE[ck] = (x_star, v_star)
                else:
                    x_star, v_star = hit
                v_cur = objective(states, x_cur[idx])
                gain_usd = (v_star - v_cur) * h_gain / PPY * px_dec
                cand = np.zeros(m)
                cand[idx] = x_star
                # sub-dust legs are not executed
                diff = cand - x_cur
                cand = np.where(np.abs(diff) < dust_abs, x_cur, cand)
                legs = [(j, "w" if cand[j] < x_cur[j] else "s") for j in range(m) if abs(cand[j] - x_cur[j]) >= dust_abs]
                g_est = sum(leg_gas(dd, j, s) for j, s in legs) + sum(gas["approve"][dd] for j, s in legs if s == "s" and not approved[j])
                feasible = all(x_cur[j] - cand[j] <= bk.avail[ds, j] + 1e-9 for j, s in legs if s == "w")
                if legs and feasible and (gain_usd > g_est or x_cur.sum() == 0):
                    target = cand
                R.obj[d] = v_star * px_dec
        elif policy in ("naive_rot", "aware_rot"):
            # trailing K_MEAN-day mean of the (raw | self-impacted) rate, days dd-K+1..dd, live on all K days
            lo = dd - K_MEAN + 1
            if lo >= 0:
                sig = np.full(m, -np.inf)
                for j in range(m):
                    if bk.exists[lo:dd + 1, j].all():
                        if policy == "naive_rot":
                            sig[j] = np.mean(r_sig[lo:dd + 1, j])
                        else:
                            sig[j] = np.mean([float(st_at(t, j).rate(xi_tok)) for t in range(lo, dd + 1)])
                if np.isfinite(sig).any():
                    b = int(np.argmax(sig))
                    if cur_venue < 0:
                        target = np.zeros(m)
                        target[b] = xi_tok
                    elif b != cur_venue and sig[b] > sig[cur_venue] and x_cur[cur_venue] <= bk.avail[dd, cur_venue] + 1e-9:
                        g_est = leg_gas(dd, cur_venue, "w") + leg_gas(dd, b, "s") + (0.0 if approved[b] else gas["approve"][dd])
                        tau = g_est / (xi_tok * px_dec) * PPY / H_MIN_DAYS
                        if sig[b] - sig[cur_venue] > tau:
                            target = np.zeros(m)
                            target[b] = xi_tok
        elif policy == "equal":
            idx = np.where(live)[0]
            held = set(np.where(x_cur > 0)[0].tolist())
            if len(idx) and set(idx.tolist()) != held:
                cand = np.zeros(m)
                cand[idx] = xi_tok / len(idx)
                feasible = all(x_cur[j] - cand[j] <= bk.avail[dd, j] + 1e-9 for j in range(m) if cand[j] < x_cur[j])
                if feasible:
                    target = cand
        elif policy.startswith("static:"):
            j = bk.keys.index(policy.split(":", 1)[1])
            if live[j] and x_cur[j] == 0:
                target = np.zeros(m)
                target[j] = xi_tok
        # ---------------- execute
        if target is not None:
            legs = [(j, "w" if target[j] < x_cur[j] else "s") for j in range(m) if abs(target[j] - x_cur[j]) >= (dust_abs if policy in ("optimal", "oracle") else 1e-12)]
            g = 0.0
            for j, s in legs:
                g += leg_gas(d, j, s)
                if s == "s" and not approved[j]:
                    g += float(gas["approve"][d])
                    approved[j] = True
            if legs:
                R.gas[d] = g if gas_on else 0.0
                R.reb[d] = True
                R.nlegs += len(legs)
                x_cur = target.copy()
                if policy in ("naive_rot", "aware_rot"):
                    cur_venue = int(np.argmax(x_cur))
        R.pos[d] = x_cur
        R.idle[d] = max(0.0, xi_tok - x_cur.sum())
        # ---------------- grade period d with day-d state
        held = np.where(x_cur > 0)[0]
        tok_pnl = 0.0
        for j in held:
            if not bk.exists[d, j]:
                continue
            base = bk.ret[d, j] if (grade == "index" and np.isfinite(bk.ret[d, j])) else (bk.r_obs[d, j] / PPY)
            if not np.isfinite(base):
                continue
            if rewards and np.isfinite(bk.llama_reward[d, j]):
                base = base + bk.llama_reward[d, j] / PPY * (bk.S[d, j] / (bk.S[d, j] + x_cur[j]))
            if impact_grade == "curve":
                hc = float(st_at(d, j, x_cur[j]).haircut(x_cur[j]))
            elif impact_grade == "gamma":
                L = bk.avail[d, j]
                hc = float((L / (L + x_cur[j])) ** gamma) if (np.isfinite(L) and L > 0) else 1.0
            else:
                hc = 1.0
            tok_pnl += x_cur[j] * base * hc
        px = float(bk.price[d]) if np.isfinite(bk.price[d]) else px_dec
        R.gross[d] = tok_pnl * px
        R.pnl[d] = R.gross[d] - R.gas[d]
    return R


# --------------------------------------------------------------------------- statistics (PATTERN copied from the confirmed script)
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
        mm = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = np.where(sd > 0, mm / sd * np.sqrt(PPY), np.nan)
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
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)), float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def gate4(sl, pl) -> bool:
    return bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)


def summarise(r: np.ndarray, label: str, L: int = BOOT_L, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    out = dict(label=label, periods=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], ann_pnl_usd=ann,
               total_pnl_usd=float(r.sum()), block_len=L, gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:60s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  "
            f"ann ${ann:+10.0f}  total ${r.sum():+10.0f}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def period_labels(idx: pd.DatetimeIndex, kind: str) -> np.ndarray:
    if kind == "year":
        return idx.year.to_numpy().astype(str)
    return np.array([f"{d.year}Q{(d.month - 1) // 3 + 1}" for d in idx])


def by_period(idx: pd.DatetimeIndex, r: np.ndarray, kind: str) -> dict:
    lab = period_labels(idx, kind)
    out = {}
    for y in sorted(set(lab.tolist())):
        i = lab == y
        sh, pf, ann = sharpe_pf(r[i])
        out[y] = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()))
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, kind: str, L: int = BOOT_L) -> dict:
    yb = by_period(idx, r, kind)
    lab = period_labels(idx, kind)
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = lab != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(best_period=str(best), days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
                gate4_after_drop=gate4(sl, pl))


def full_stats(idx: pd.DatetimeIndex, r: np.ndarray, label: str, kind: str, quiet: bool = False) -> dict:
    S = summarise(r, label, quiet=quiet)
    S["by_period"] = by_period(idx, r, kind)
    S["fluke"] = fluke_check(idx, r, kind)
    S["boot_L_sens"] = {}
    for L in BOOT_L_SENS:
        sl, shh, pl, ph = block_bootstrap(r, L)
        S["boot_L_sens"][L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph], gate4=gate4(sl, pl))
    S["clears"] = bool(S["gate4"] and S["fluke"]["gate4_after_drop"])
    if not quiet:
        f = S["fluke"]
        log(f"    OOS by {kind}: " + "; ".join(f"{y}: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f} ${v['total_pnl_usd']:+,.0f}" for y, v in S["by_period"].items()))
        log(f"    fluke (drop best {kind} {f['best_period']}): Sh {f['sharpe']:+.3f} CI[{f['sharpe_ci'][0]:+.3f},{f['sharpe_ci'][1]:+.3f}]  "
            f"PF {f['pf']:.3f} CI[{f['pf_ci'][0]:.3f},{f['pf_ci'][1]:.3f}] -> {'PASS' if f['gate4_after_drop'] else 'FAIL'};  "
            + "  ".join(f"L={L}: {'PASS' if v['gate4'] else 'FAIL'}" for L, v in S["boot_L_sens"].items()))
    return S


# --------------------------------------------------------------------------- helpers for main
def load_llama() -> dict:
    out = {}
    for v in VENUES:
        p = DEFI / v["llama"]
        if not p.exists():
            continue
        j = json.loads(p.read_text())
        df = pd.DataFrame(j["data"])
        df["date"] = pd.to_datetime(df["timestamp"], utc=True).dt.normalize()
        df = df.drop_duplicates("date").set_index("date").sort_index()
        df["apyBase"] = pd.to_numeric(df["apyBase"], errors="coerce")
        df["apyReward"] = pd.to_numeric(df["apyReward"], errors="coerce")
        df["apy"] = pd.to_numeric(df["apy"], errors="coerce")
        out[v["key"]] = df
    return out


def combine(runs: dict, books: dict, start: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Sum daily USD P&L across books; returns (pnl, live-mask)."""
    n = next(iter(books.values())).n
    tot = np.zeros(n)
    live = np.zeros(n, dtype=bool)
    for tok, R in runs.items():
        tot += R.pnl
        if R.first >= 0:
            live[R.first:] = True
    if start is not None:
        live[:start] = False
    live[-1] = False     # the last period has no realised index growth
    return tot, live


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


# =========================================================================== MAIN
def main(args):
    T0 = time.time()
    log("=" * 110)
    log("n-Venue Optimal Lending Allocation with Own-Deposit Self-Impact -- Aave v3 / Compound v3 / SparkLend (+Euler v2, Fluid)")
    log(f"run started {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M:%S} UTC   argv={sys.argv[1:]}")
    log(f"PRE-REGISTERED: lag={DECISION_LAG}d  H_GAIN_DAYS={H_GAIN_DAYS}  tiers={[int(t) for t in TIERS]}  headline tier=${HEADLINE_TIER:,.0f} "
        f"scenario={HEADLINE_SCENARIO}  benchmark(ii) K={K_MEAN} H_MIN={H_MIN_DAYS}  BOOT_L={BOOT_L} B={BOOT_B} SEED={SEED}  "
        f"OOS=calendar YEAR (core) / QUARTER (Euler-Fluid variant)  graded = strategy NET minus benchmark NET (ii-naive AND iii)")
    log("=" * 110)

    # ---------------- data
    log("\n[1] Daily 23:00 UTC block grid + base fee")
    grid = daily_grid(args.refresh_grid)
    log(f"  {len(grid)} days {grid.index[0].date()} .. {grid.index[-1].date()}; |lag to 23:00| max {grid['lag_s'].abs().max():.0f}s; "
        f"base fee gwei p10/p50/p90 = {grid['basefee_gwei'].quantile(.1):.2f}/{grid['basefee_gwei'].median():.2f}/{grid['basefee_gwei'].quantile(.9):.2f}")
    eth = eth_price_2300utc(grid.index)
    prices = token_prices_usd(grid.index, eth)
    log(f"  ETH 23:00 UTC: first ${eth.iloc[0]:.0f} last ${eth.iloc[-1]:.0f}; stablecoin USD price min/max: "
        + ", ".join(f"{t} {prices[t].min():.4f}/{prices[t].max():.4f}" for t in ("USDC", "USDT", "DAI")))

    log("\n[2] On-chain daily panel (archive eth_call: state + curve constants at every 23:00 UTC block)")
    panel = build_panel(VENUES, grid, args.refresh_panel)
    llama = load_llama()
    for v in VENUES:
        sub = panel[(panel["venue"] == v["key"]) & (panel["ok"] == True)]  # noqa: E712
        if not len(sub):
            log(f"  {v['key']:18s} NO live days")
            continue
        src = pd.Series([row_curve(dict(r, kind=v["kind"]))[2] for r in sub.to_dict('records')]).value_counts().to_dict()
        log(f"  {v['key']:18s} {len(sub):4d} live days {sub['date'].min().date()}..{sub['date'].max().date()}  supply APR mean {sub['r_obs'].mean() * 100:5.2f}% max {sub['r_obs'].max() * 100:6.2f}%  "
            f"u mean {sub['u'].mean():.3f}  S last {sub['S'].iloc[-1]:,.0f} {v['token']}  fee/RF last {sub['rf'].iloc[-1]:.2f}  cap last {sub['cap'].iloc[-1]:,.0f}  curves {src}")

    log("\n[3] Gas units (REAL receipts, reused) and cost scenarios")
    uq = gas_unit_quantiles()
    for k_, v in uq.items():
        log(f"  {k_:20s} n={v['n']:4d} p25 {v['p25']:8.0f} p50 {v['p50']:8.0f} p75 {v['p75']:8.0f}  [{v.get('fallback', v.get('source', ''))}]")
    gas = {sc: gas_table(grid, eth, uq, sc) for sc in COST_SCENARIOS}
    for sc in COST_SCENARIOS:
        g = gas[sc]
        log(f"  {sc:12s} {COST_SCENARIOS[sc]}  one Aave withdraw+supply leg pair USD: median ${np.median(g['aave_withdraw'] + g['aave_supply']):.2f}  "
            f"p90 ${np.quantile(g['aave_withdraw'] + g['aave_supply'], .9):.2f}  max ${np.max(g['aave_withdraw'] + g['aave_supply']):.2f}")

    # ---------------- books
    core_venues = [v for v in VENUES if v["group"] == "core"]
    books = {tok: Book(tok, [v for v in core_venues if v["token"] == tok], panel, grid, prices, llama) for tok in BOOKS}
    short_venues = [v for v in VENUES if v["token"] in ("USDC", "USDT")]
    books_short = {tok: Book(tok, [v for v in short_venues if v["token"] == tok], panel, grid, prices, llama) for tok in ("USDC", "USDT")}
    idx = grid.index
    log("\n[4] Books (core, 3.5-year span): " + "; ".join(f"{t}: {bk.keys}" for t, bk in books.items()))
    log("    short-span variant (Euler/Fluid, reported separately): " + "; ".join(f"{t}: {bk.keys}" for t, bk in books_short.items()))
    for t, bk in books.items():
        ex = bk.exists.sum(0)
        log(f"    {t}: live days per venue {dict(zip(bk.keys, ex.tolist()))}; days with >=2 live venues {(bk.exists.sum(1) >= 2).sum()}")

    # ---------------- closed form vs brute force (bug check D) BEFORE any strategy run
    log("\n[5] Closed form (Cardano + bisection) vs brute-force grid on random (book, tier, day) triples")
    rng = np.random.default_rng(SEED)
    ver_rows = []
    root_kinds = {}
    n_mismatch = 0
    triples = []
    while len(triples) < N_VERIFY:
        tok = BOOKS[int(rng.integers(len(BOOKS)))]
        bk = books[tok]
        d = int(rng.integers(bk.n))
        if bk.exists[d].sum() >= 1:
            triples.append((tok, d, float(TIERS[int(rng.integers(len(TIERS)))])))
    for tok, d, tier in triples:
        bk = books[tok]
        lv = np.where(bk.exists[d])[0]
        states = [bk.state(d, j) for j in lv]
        xi_tok = tier / float(bk.price[d])
        xmaxs = np.array([s.xmax for s in states])
        x_lg = closed_form_lagrangian(states, xi_tok, np.zeros(len(states)), xmaxs)
        v_lg = objective(states, x_lg)
        x_cf = closed_form_allocation(states, xi_tok, np.zeros(len(states)), xmaxs)
        v_cf = objective(states, x_cf)
        x_eng, v_eng, _ = solve_allocation(states, xi_tok, xmaxs)
        x_gr, v_gr = grid_bruteforce(states, xi_tok, xmaxs)
        rel = (v_gr - v_cf) / max(abs(v_gr), 1e-12)
        ver_rows.append(dict(book=tok, day=str(idx[d].date()), tier=tier, m=len(states), v_lagrangian=v_lg, v_cf=v_cf, v_eng=v_eng, v_grid=v_gr,
                             rel_gap_lagrangian=(v_gr - v_lg) / max(abs(v_gr), 1e-12),
                             rel_gap_cf=rel, rel_gap_eng=(v_gr - v_eng) / max(abs(v_gr), 1e-12),
                             x_cf=(x_cf / xi_tok).round(4).tolist(), x_grid=(x_gr / xi_tok).round(4).tolist(),
                             interior=bool(((x_cf > 1e-6 * xi_tok) & (x_cf < xi_tok * (1 - 1e-6))).sum() >= 2)))
        if rel > 2e-3:
            n_mismatch += 1
        # root-selection audit on every type-A segment: Cardano/trig root == numpy.roots positive root
        for s in states:
            if s.ctype != "A" or s.B <= 0:
                continue
            c = (1 - s.fee) * s.anchor
            for (lo, hi, a, b) in s.segs:
                if b == 0:
                    continue
                lam = max(float(s.rate(0.0)) * 0.5, 1e-9)
                p = c * s.B * (b * s.B - a * s.S) / lam
                q = -2.0 * c * b * s.B ** 2 * s.S / lam
                y, kind = cubic_positive_root(p, q)
                rts = np.roots([1.0, 0.0, p, q])
                pos = [float(r.real) for r in rts if abs(r.imag) < 1e-6 * max(1.0, abs(r.real)) and r.real > 0]
                ok = len(pos) == 1 and abs(pos[0] - y) <= 1e-6 * max(1.0, abs(y))
                root_kinds.setdefault(kind, [0, 0])
                root_kinds[kind][0] += 1
                root_kinds[kind][1] += int(not ok)
    vr = pd.DataFrame(ver_rows)
    log(f"  {len(vr)} triples (m=1: {(vr['m'] == 1).sum()}, m=2: {(vr['m'] == 2).sum()}, m=3: {(vr['m'] == 3).sum()}); interior (>=2 venues funded) in {vr['interior'].sum()}")
    log(f"  NAIVE Lagrangian (single bisection, unrestricted best response) vs grid: max rel gap {vr['rel_gap_lagrangian'].max():.2e}, "
        f"cases >0.2%: {int((vr['rel_gap_lagrangian'] > 2e-3).sum())}  <- the kink makes the best response jump in lambda")
    log(f"  REGIME-ENUMERATED closed form (paper's algorithm) vs grid: rel gap (grid - closed)/grid  median {vr['rel_gap_cf'].median():.2e}  max {vr['rel_gap_cf'].max():.2e}  "
        f"(>0.2% = closed-form worse than grid) count {n_mismatch};  engine (closed + SLSQP polish) vs grid max {vr['rel_gap_eng'].max():.2e}")
    log(f"  Cardano root-selection audit (per type-A segment, positive root vs numpy.roots): {root_kinds}  [kind: (n, mismatches)]")
    big = vr[vr["rel_gap_cf"] > 2e-3]
    for _, r in big.head(6).iterrows():
        log(f"    MISMATCH {r['book']} {r['day']} ${r['tier']:,.0f} m={r['m']} closed {r['v_cf']:.4f} grid {r['v_grid']:.4f} x_cf {r['x_cf']} x_grid {r['x_grid']}")

    # ---------------- runs: tiers x scenarios x books x policies
    log("\n[6] Strategy runs.  Policies: OPT = n-venue self-impact-aware optimum; NAIVE = confirmed rotation verbatim (n venues);"
        " AWARE = rotation with self-impacted signal; EQ = equal weight over live venues; STATIC = best ex-post single venue")
    results = {}
    runs_all = {}
    pol_list = ["optimal", "naive_rot", "aware_rot", "equal"]
    t_run = time.time()
    for scen in COST_SCENARIOS:
        for tier in TIERS:
            key = (scen, tier)
            R = {}
            for tok, bk in books.items():
                R[tok] = {p: run_book(bk, tier, gas[scen], p) for p in pol_list}
                R[tok]["static"] = {k: run_book(bk, tier, gas[scen], f"static:{k}") for k in bk.keys}
            runs_all[key] = R
            # combined series
            comb = {}
            for p in pol_list:
                comb[p], live = combine({t: R[t][p] for t in BOOKS}, books)
            stat_best = {}
            for tok in BOOKS:
                st = {k: R[tok]["static"][k].pnl for k in books[tok].keys}
                bestk = max(st, key=lambda k: st[k][live].sum())
                stat_best[tok] = (bestk, st[bestk])
            comb["static_best"] = sum(v[1] for v in stat_best.values())
            g_ii = (comb["optimal"] - comb["naive_rot"])[live]
            g_iii = (comb["optimal"] - comb["equal"])[live]
            g_iib = (comb["optimal"] - comb["aware_rot"])[live]
            g_static = (comb["optimal"] - comb["static_best"])[live]
            yrs = live.sum() / PPY
            ann = {p: comb[p][live].sum() / yrs / (tier * len(BOOKS)) * 100 for p in comb}
            reb = {p: int(sum(R[t][p].reb.sum() for t in BOOKS)) for p in pol_list}
            gsum = {p: float(sum(R[t][p].gas.sum() for t in BOOKS)) for p in pol_list}
            quiet = not (scen == HEADLINE_SCENARIO)
            if not quiet:
                log(f"\n  --- {scen} tier ${tier:,.0f} per book: {live.sum()} live days; ann net return on capital: "
                    + "  ".join(f"{p} {ann[p]:+.3f}%" for p in ("optimal", "naive_rot", "aware_rot", "equal", "static_best"))
                    + f";  rebalances/rotations {reb};  total gas {({p: round(v) for p, v in gsum.items()})}")
                log(f"      best static venue per book: {({t: v[0] for t, v in stat_best.items()})}")
            S = dict(
                G_ii=full_stats(idx[live], g_ii, f"{scen} ${tier / 1e6:g}M: OPT minus NAIVE rotation (G_ii, graded)", "year", quiet=quiet),
                G_iii=full_stats(idx[live], g_iii, f"{scen} ${tier / 1e6:g}M: OPT minus EQUAL weight (G_iii, graded)", "year", quiet=quiet),
                G_iib=full_stats(idx[live], g_iib, f"{scen} ${tier / 1e6:g}M: OPT minus AWARE rotation (diag)", "year", quiet=True),
                G_static=full_stats(idx[live], g_static, f"{scen} ${tier / 1e6:g}M: OPT minus best-static (diag, ex post)", "year", quiet=True),
                ann_pct=ann, rebalances=reb, total_gas=gsum, live_days=int(live.sum()),
                per_book={t: {p: float(R[t][p].pnl[live].sum()) for p in pol_list} | {"static_best": stat_best[t][0]} for t in BOOKS},
            )
            if not quiet:
                v = S["G_iib"]
                log(f"    OPT minus AWARE rotation (diag): Sh {v['sharpe']:+.3f} CI[{v['sharpe_ci'][0]:+.3f},{v['sharpe_ci'][1]:+.3f}] PF {v['pf']:.3f} CI[{v['pf_ci'][0]:.3f},{v['pf_ci'][1]:.3f}];  "
                    f"OPT minus best-static: Sh {S['G_static']['sharpe']:+.3f} PF {S['G_static']['pf']:.3f}")
                log("    per-book net P&L USD: " + "; ".join(f"{t}: " + " ".join(f"{p}={S['per_book'][t][p]:+,.0f}" for p in pol_list) for t in BOOKS))
            results[f"{scen}|{int(tier)}"] = S
        log(f"  [{scen} done in {time.time() - t_run:.0f}s]")

    # ---------------- capital curve (the pre-registered refutation criterion)
    log("\n[7] CAPITAL CURVE (typical): edge of OPT over each benchmark by tier -- claim: the edge over the confirmed rotation GROWS with xi")
    log("  tier         | OPT ann%  NAIVE ann%  AWARE ann%  EQ ann%  STATIC ann% | G_ii Sh   PF   clears | G_iii Sh   PF   clears | G_ii ann$  G_iii ann$")
    cc = {}
    for tier in TIERS:
        S = results[f"{HEADLINE_SCENARIO}|{int(tier)}"]
        a = S["ann_pct"]
        g2, g3 = S["G_ii"], S["G_iii"]
        cc[int(tier)] = dict(ann=a, g_ii_sharpe=g2["sharpe"], g_ii_pf=g2["pf"], g_ii_clears=g2["clears"], g_ii_ann=g2["ann_pnl_usd"],
                             g_iii_sharpe=g3["sharpe"], g_iii_pf=g3["pf"], g_iii_clears=g3["clears"], g_iii_ann=g3["ann_pnl_usd"],
                             edge_ii_pct=a["optimal"] - a["naive_rot"], edge_iii_pct=a["optimal"] - a["equal"])
        log(f"  ${tier / 1e6:5.2f}M      | {a['optimal']:+7.3f}  {a['naive_rot']:+9.3f}  {a['aware_rot']:+9.3f}  {a['equal']:+7.3f}  {a['static_best']:+9.3f}   | "
            f"{g2['sharpe']:+6.2f} {g2['pf']:5.2f} {'PASS' if g2['clears'] else 'FAIL':6s} | {g3['sharpe']:+6.2f} {g3['pf']:5.2f} {'PASS' if g3['clears'] else 'FAIL':6s} | "
            f"{g2['ann_pnl_usd']:+10.0f} {g3['ann_pnl_usd']:+10.0f}")
    edges = [cc[int(t)]["edge_ii_pct"] for t in TIERS]
    mono_ii = all(edges[i + 1] >= edges[i] - 1e-9 for i in range(len(edges) - 1))
    edges3 = [cc[int(t)]["edge_iii_pct"] for t in TIERS]
    log(f"  edge over NAIVE rotation (pct-points p.a.) by tier: {[round(e, 3) for e in edges]} -> monotone non-decreasing: {mono_ii}")
    log(f"  edge over EQUAL weight (pct-points p.a.) by tier:   {[round(e, 3) for e in edges3]}")

    # ---------------- headline
    H = results[f"{HEADLINE_SCENARIO}|{int(HEADLINE_TIER)}"]
    clears = bool(H["G_ii"]["clears"] and H["G_iii"]["clears"])

    # ---------------- short-span variant (Euler / Fluid), quarterly OOS, separate
    log("\n[8] SHORT-SPAN VARIANT: USDC/USDT books with Euler v2 + Fluid added (never spliced into the core series)")
    var = {}
    try:
        first_short = min(int(np.argmax(bk.exists[:, [i for i, v in enumerate(bk.venues) if v['group'] == 'short']].any(1))) for bk in books_short.values())
        for tier in (HEADLINE_TIER, TIERS[-1]):
            Rs = {tok: {p: run_book(bk, tier, gas[HEADLINE_SCENARIO], p) for p in pol_list} for tok, bk in books_short.items()}
            comb = {}
            for p in pol_list:
                comb[p], live_s = combine({t: Rs[t][p] for t in books_short}, books_short, start=first_short)
            yrs = live_s.sum() / PPY
            ann = {p: comb[p][live_s].sum() / yrs / (tier * 2) * 100 for p in pol_list}
            log(f"  tier ${tier:,.0f}: {live_s.sum()} live days from {idx[first_short].date()}; ann net: " + "  ".join(f"{p} {ann[p]:+.3f}%" for p in pol_list))
            var[int(tier)] = dict(
                ann=ann, live_days=int(live_s.sum()), start=str(idx[first_short].date()),
                G_ii=full_stats(idx[live_s], (comb["optimal"] - comb["naive_rot"])[live_s], f"  variant ${tier / 1e6:g}M: OPT minus NAIVE (quarterly OOS)", "quarter"),
                G_iii=full_stats(idx[live_s], (comb["optimal"] - comb["equal"])[live_s], f"  variant ${tier / 1e6:g}M: OPT minus EQUAL (quarterly OOS)", "quarter"),
            )
    except Exception as e:  # noqa: BLE001
        log(f"  variant failed: {e!r}")
        var["error"] = repr(e)

    # ---------------- diagnostics on the headline configuration
    log(f"\n[9] Diagnostics (typical, ${HEADLINE_TIER:,.0f})")
    RH = runs_all[(HEADLINE_SCENARIO, HEADLINE_TIER)]
    diag = {}
    # oracle upper bound
    orc = {t: run_book(books[t], HEADLINE_TIER, gas[HEADLINE_SCENARIO], "oracle") for t in BOOKS}
    o_c, live = combine(orc, books)
    n_c, _ = combine({t: RH[t]["naive_rot"] for t in BOOKS}, books)
    op_c, _ = combine({t: RH[t]["optimal"] for t in BOOKS}, books)
    eq_c, _ = combine({t: RH[t]["equal"] for t in BOOKS}, books)
    diag["oracle"] = dict(oracle_minus_naive=float((o_c - n_c)[live].sum()), opt_minus_naive=float((op_c - n_c)[live].sum()),
                          capture=float((op_c - n_c)[live].sum() / max((o_c - n_c)[live].sum(), 1e-9)))
    log(f"  oracle (day-d state, peek) minus NAIVE: ${diag['oracle']['oracle_minus_naive']:+,.0f}; OPT minus NAIVE ${diag['oracle']['opt_minus_naive']:+,.0f} "
        f"= {diag['oracle']['capture'] * 100:.1f}% of the oracle's")
    # allocation structure
    for t in BOOKS:
        R = RH[t]["optimal"]
        bk = books[t]
        lv = R.pos.sum(1) > 0
        if not lv.any():
            continue
        w = R.pos[lv] / R.pos[lv].sum(1, keepdims=True)
        nfund = (w > 1e-3).sum(1)
        log(f"  {t}: mean weights {dict(zip(bk.keys, w.mean(0).round(3).tolist()))}; days with >=2 venues funded {(nfund >= 2).sum()}/{lv.sum()}; "
            f"rebalances {int(R.reb.sum())} legs {R.nlegs}; gas ${R.gas.sum():,.0f}; idle mean {R.idle[lv].mean() / (HEADLINE_TIER / np.nanmean(bk.price)) * 100:.2f}%")
        diag[f"weights_{t}"] = dict(zip(bk.keys, w.mean(0).tolist()))
        diag[f"multi_funded_days_{t}"] = int((nfund >= 2).sum())
    # variants (graded G_ii and G_iii, typical, headline tier)
    log("  robustness variants (typical, headline tier) -- G_ii = OPT minus NAIVE | G_iii = OPT minus EQUAL:")
    variants = {}

    def variant(label, **kw):
        Rv = {t: {p: run_book(books[t], HEADLINE_TIER, kw.pop("gas_", gas[HEADLINE_SCENARIO]) if "gas_" in kw else gas[HEADLINE_SCENARIO], p, **kw)
                  for p in ("optimal", "naive_rot", "equal")} for t in BOOKS}
        c = {p: combine({t: Rv[t][p] for t in BOOKS}, books)[0] for p in ("optimal", "naive_rot", "equal")}
        _, lv = combine({t: Rv[t]["optimal"] for t in BOOKS}, books)
        g2 = summarise((c["optimal"] - c["naive_rot"])[lv], label, quiet=True)
        g3 = summarise((c["optimal"] - c["equal"])[lv], label, quiet=True)
        f2, f3 = fluke_check(idx[lv], (c["optimal"] - c["naive_rot"])[lv], "year"), fluke_check(idx[lv], (c["optimal"] - c["equal"])[lv], "year")
        variants[label] = dict(G_ii=g2, G_iii=g3, fluke_ii=f2["gate4_after_drop"], fluke_iii=f3["gate4_after_drop"])
        log(f"    {label:48s} G_ii Sh {g2['sharpe']:+.2f} CI[{g2['sharpe_ci'][0]:+.2f},{g2['sharpe_ci'][1]:+.2f}] PF {g2['pf']:.2f} CI[{g2['pf_ci'][0]:.2f},{g2['pf_ci'][1]:.2f}] "
            f"{'PASS' if g2['gate4'] and f2['gate4_after_drop'] else 'FAIL'} | G_iii Sh {g3['sharpe']:+.2f} CI[{g3['sharpe_ci'][0]:+.2f},{g3['sharpe_ci'][1]:+.2f}] "
            f"PF {g3['pf']:.2f} CI[{g3['pf_ci'][0]:.2f},{g3['pf_ci'][1]:.2f}] {'PASS' if g3['gate4'] and f3['gate4_after_drop'] else 'FAIL'}")
        return Rv

    variant("snapshot-rate accrual proxy (confirmed script's)", grade="snapshot")
    variant("decision lag 0 (state at the period-start block)", lag=0)
    variant("gas x3", gas_=gas_table(grid, eth, uq, HEADLINE_SCENARIO, gas_mult=3.0))
    variant("gas x10", gas_=gas_table(grid, eth, uq, HEADLINE_SCENARIO, gas_mult=10.0))
    variant("H_GAIN 7 days", h_gain=7.0)
    variant("H_GAIN 90 days", h_gain=90.0)
    variant("rewards credited on ALL venues (COMP/Fluid, diluted)", rewards=True)
    log("  self-impact model robustness (bug check K): optimiser keeps the on-chain curve, GRADING model varies:")
    variant("grade: curve slopes x0.5 (impact under-stated)", impact_scale=0.5)
    variant("grade: curve slopes x2 (impact over-stated)", impact_scale=2.0)
    variant("grade: confirmed script's (L/(L+C))^2 heuristic", impact_grade="gamma", gamma=2.0)
    variant("grade: NO self-impact at all", impact_grade="none")
    diag["variants"] = variants

    # ---------------- BUG CHECKS
    log("\n[10] BUG-CLASS CHECKS")
    bugs = {}
    # (A) units / data-source: on-chain rate vs DeFiLlama apyBase per venue
    ab = {}
    for t, bk in {**books, **{f"short_{k}": v for k, v in books_short.items()}}.items():
        for j, k in enumerate(bk.keys):
            if k in ab:
                continue
            a, b = bk.r_obs[:, j], bk.llama_base[:, j]
            ok = np.isfinite(a) & np.isfinite(b) & bk.exists[:, j]
            if ok.sum() > 30:
                ab[k] = dict(n=int(ok.sum()), corr=float(np.corrcoef(a[ok], b[ok])[0, 1]), med_abs_diff_pp=float(np.median(np.abs(a[ok] - b[ok])) * 100),
                             max_abs_diff_pp=float(np.max(np.abs(a[ok] - b[ok])) * 100))
    bugs["A_onchain_vs_llama"] = ab
    log("  (A) on-chain supply APR (ray/1e27, wad-per-s x SPY, 1e2, ray-per-s x 2^32) vs DeFiLlama apyBase, same day: "
        + "; ".join(f"{k}: corr {v['corr']:.3f} med|d| {v['med_abs_diff_pp']:.3f}pp" for k, v in ab.items()))
    # (B) independent totals cross-check: DataProvider totals vs aToken.totalSupply on sampled days
    try:
        rng = np.random.default_rng(SEED + 1)
        sel_days = sorted(rng.choice(np.arange(len(grid)), size=24, replace=False).tolist())
        calls, meta = [], []
        for d in sel_days:
            blk = int(grid["block"].iloc[d])
            for v in core_venues:
                if v["kind"] != "aave":
                    continue
                sub = panel[(panel["venue"] == v["key"]) & (panel["date"] == grid.index[d])]
                if not len(sub) or not bool(sub["ok"].iloc[0]):
                    continue
                at = sub["atoken"].iloc[0]
                calls.append(call(at, SEL["totalSupply()"], blk))
                meta.append((v["key"], d, float(sub["S"].iloc[0]), 10 ** DECIMALS[v["token"]]))
        res = rpc_batch(calls)
        diffs = []
        for (k, d, S, dec), r in zip(meta, res):
            if r and len(r) >= 66:
                diffs.append(abs(int(r, 16) / dec - S) / max(S, 1e-9))
        bugs["B_totals_crosscheck"] = dict(n=len(diffs), max_rel_diff=float(max(diffs)) if diffs else None)
        log(f"  (B) DataProvider.totalAToken vs aToken.totalSupply on {len(diffs)} sampled (day, venue): max rel diff {max(diffs) if diffs else float('nan'):.2e}")
    except Exception as e:  # noqa: BLE001
        bugs["B_totals_crosscheck"] = dict(error=repr(e))
        log(f"  (B) totals cross-check unavailable: {e!r}")
    # (C) curve fit: implied utilisation from the observed rate vs on-chain B/S; anchor statistics
    cf = {}
    for t, bk in {**books, **{f"short_{k}": v for k, v in books_short.items()}}.items():
        for j, k in enumerate(bk.keys):
            if k in cf:
                continue
            anc, du = [], []
            for d in range(bk.n):
                if not bk.exists[d, j] or bk.B[d, j] <= 0:
                    continue
                s = bk.state(d, j)
                if s.s0 <= 1e-12:
                    continue
                anc.append(s.anchor)
                us = np.linspace(0.0005, 0.9995, 2000)
                sv = supply_eval(s.ctype, s.segs, s.fee, us)
                du.append(abs(us[int(np.argmin(np.abs(sv - s.r_obs)))] - bk.B[d, j] / bk.S[d, j]))
            if anc:
                anc, du = np.array(anc), np.array(du)
                cf[k] = dict(n=len(anc), anchor_median=float(np.median(anc)), anchor_p10=float(np.quantile(anc, .1)), anchor_p90=float(np.quantile(anc, .9)),
                             implied_u_med_abs_diff=float(np.median(du)), implied_u_p90_abs_diff=float(np.quantile(du, .9)))
    bugs["C_curve_fit"] = cf
    log("  (C) curve consistency (invert own curve on observed rate -> implied u vs on-chain B/S; anchor = observed/curve rate): "
        + "; ".join(f"{k}: |du| med {v['implied_u_med_abs_diff']:.4f} p90 {v['implied_u_p90_abs_diff']:.4f}, anchor med {v['anchor_median']:.3f} [{v['anchor_p10']:.3f},{v['anchor_p90']:.3f}]" for k, v in cf.items()))
    # (D) closed form vs brute force (computed in [5])
    bugs["D_closed_form_vs_grid"] = dict(n=int(len(vr)), max_rel_gap_closed=float(vr["rel_gap_cf"].max()), median_rel_gap_closed=float(vr["rel_gap_cf"].median()),
                                         n_gap_gt_0p2pct=int(n_mismatch), max_rel_gap_engine=float(vr["rel_gap_eng"].max()), root_audit=root_kinds,
                                         interior_cases=int(vr["interior"].sum()), naive_lagrangian_max_rel_gap=float(vr["rel_gap_lagrangian"].max()),
                                         naive_lagrangian_cases_gt_0p2pct=int((vr["rel_gap_lagrangian"] > 2e-3).sum()))
    log(f"  (D) closed form vs brute-force grid: {len(vr)} triples, closed-form objective below grid by >0.2% in {n_mismatch} cases; engine max gap {vr['rel_gap_eng'].max():.2e}; root audit {root_kinds}")
    # (E) Corollary 1: optimum never exactly at a kink
    kink_hits, n_dec = 0, 0
    for t in BOOKS:
        bk = books[t]
        R = RH[t]["optimal"]
        for d in range(bk.n):
            if R.pos[d].sum() <= 0:
                continue
            for j in range(bk.m):
                x = R.pos[d, j]
                if x <= 0 or not bk.exists[d, j] or bk.ctype[d, j] is None:
                    continue
                n_dec += 1
                u = bk.B[d, j] / (bk.S[d, j] + x)
                for (lo, hi, a, b) in bk.segs[d, j]:
                    if 0 < lo < 1 and abs(u - lo) < 1e-6:
                        kink_hits += 1
    bugs["E_kink_hits"] = dict(positions=n_dec, exactly_at_kink=kink_hits)
    log(f"  (E) Corollary 1: funded (day, venue) positions {n_dec}, landing within 1e-6 of a kink utilisation: {kink_hits}")
    # (F) look-ahead injection: +25pp on Compound USDC from day D; the strategy may move on D+lag, not before
    D = 500
    bkU = books["USDC"]
    jC = bkU.keys.index("compound_v3_USDC")
    Rinj = run_book(bkU, HEADLINE_TIER, gas[HEADLINE_SCENARIO], "optimal", inject=(jC, D, 0.25))
    Rbase = RH["USDC"]["optimal"]
    w_inj = Rinj.pos[:, jC] / np.maximum(Rinj.pos.sum(1), 1e-9)
    w_base = Rbase.pos[:, jC] / np.maximum(Rbase.pos.sum(1), 1e-9)
    first_diff = int(np.argmax(np.abs(w_inj - w_base) > 1e-6)) if (np.abs(w_inj - w_base) > 1e-6).any() else -1
    bugs["F_lookahead"] = dict(inject_day=D, first_day_positions_differ=first_diff, expected_ge=D + DECISION_LAG,
                               ok=bool(first_diff < 0 or first_diff >= D + DECISION_LAG), comp_weight_after=float(w_inj[D + DECISION_LAG + 2]))
    log(f"  (F) look-ahead injection (+25pp on compound_v3_USDC from day {D}): positions first differ on day {first_diff} (must be >= {D + DECISION_LAG}); "
        f"Compound weight two days after: {bugs['F_lookahead']['comp_weight_after']:.3f} -> {'OK' if bugs['F_lookahead']['ok'] else 'FAIL'}")
    # (G) peek comparator on the strategy's own NET series
    pk = {}
    for lg in (-1, 0, 1, 2):
        Rl = {t: run_book(books[t], HEADLINE_TIER, gas[HEADLINE_SCENARIO], "optimal", lag=lg) for t in BOOKS}
        c, lv = combine(Rl, books)
        sh, pf, ann = sharpe_pf(c[lv])
        pk[lg] = dict(sharpe=sh, pf=pf, total=float(c[lv].sum()))
        log(f"  (G) OPT net, decision lag {lg:+d}: total ${c[lv].sum():+,.0f}  Sh {sh:+.3f}{'   <- PEEK (uses the period-END block; bug-check only)' if lg == -1 else ''}")
    bugs["G_lag"] = pk
    bugs["G_peek_better"] = bool(pk[-1]["total"] > pk[1]["total"])
    log(f"      peek > causal: {bugs['G_peek_better']} (a peek that is NOT better would make the timing suspect)")
    # (H) cost sign
    allg = np.concatenate([RH[t]["optimal"].gas for t in BOOKS])
    allr = np.concatenate([RH[t]["optimal"].reb for t in BOOKS])
    Rnog = {t: run_book(books[t], HEADLINE_TIER, gas[HEADLINE_SCENARIO], "optimal", gas_on=False) for t in BOOKS}
    bugs["H_cost_sign"] = dict(gas_min=float(allg.min()), gas_only_on_rebalance_days=bool((allg[~allr] == 0).all()),
                               gas_positive_on_all_rebalances=bool((allg[allr] > 0).all()),
                               net_le_gross_all_days=bool(all(np.all(RH[t]["optimal"].pnl <= RH[t]["optimal"].gross + 1e-9) for t in BOOKS)),
                               costfree_total=float(sum(Rnog[t].pnl.sum() for t in BOOKS)), costed_total=float(sum(RH[t]["optimal"].pnl.sum() for t in BOOKS)))
    log(f"  (H) cost sign: gas min {allg.min():.4f}; only on rebalance days {bugs['H_cost_sign']['gas_only_on_rebalance_days']}; >0 on every rebalance "
        f"{bugs['H_cost_sign']['gas_positive_on_all_rebalances']}; net<=gross every day {bugs['H_cost_sign']['net_le_gross_all_days']}; "
        f"cost-free total ${bugs['H_cost_sign']['costfree_total']:+,.0f} vs costed ${bugs['H_cost_sign']['costed_total']:+,.0f}")
    # (I) reward contamination audit (DeFiLlama apy vs apyBase)
    rw = {}
    for k, df in llama.items():
        rw[k] = dict(days_apy_ne_base=int(((df["apy"] - df["apyBase"]).abs() > 1e-9).sum()), reward_mean_pp=float(df["apyReward"].fillna(0).mean()),
                     reward_max_pp=float(df["apyReward"].fillna(0).max()))
    bugs["I_rewards"] = rw
    log("  (I) reward contamination (apy != apyBase days, mean reward pp): " + "; ".join(f"{k}: {v['days_apy_ne_base']}d {v['reward_mean_pp']:.2f}pp" for k, v in rw.items() if v["days_apy_ne_base"] > 0)
        + "  -> base-only on ALL venues in the headline; 'rewards credited on ALL venues' variant above")
    # (J) stablecoin depeg: P&L at market price vs at 1.00; USDC price vs Binance USDCUSDT
    try:
        u1 = pd.read_csv(USDCUSDT_1H, usecols=["open_time_ms", "close"])
        u1["t"] = pd.to_datetime(u1["open_time_ms"], unit="ms", utc=True)
        u1 = u1.set_index("t")["close"].astype(float)
        u1 = u1[u1.index.hour == 23]
        u1.index = u1.index.normalize()
        u1 = u1.reindex(grid.index)
        ok = u1.notna() & prices["USDC"].notna()
        rel = (prices["USDC"][ok] / prices["USDT"][ok]) / u1[ok]
        bugs["J_depeg"] = dict(usdc_min=float(prices["USDC"].min()), dai_min=float(prices["DAI"].min()), usdt_min=float(prices["USDT"].min()),
                               llama_vs_binance_usdcusdt_med_abs_dev=float((rel - 1).abs().median()), max_abs_dev=float((rel - 1).abs().max()))
        log(f"  (J) depeg: USDC min {prices['USDC'].min():.4f}, DAI min {prices['DAI'].min():.4f}, USDT min {prices['USDT'].min():.4f}; "
            f"Llama USDC/USDT vs Binance USDCUSDT 23:00: median |dev| {bugs['J_depeg']['llama_vs_binance_usdcusdt_med_abs_dev']:.5f}, max {bugs['J_depeg']['max_abs_dev']:.4f}; "
            f"interest converted at market price every day (principal exposure common to all strategies)")
    except Exception as e:  # noqa: BLE001
        bugs["J_depeg"] = dict(error=repr(e))
    # (K) recorded in variants; (L) full window + capital curve
    bugs["L_full_window"] = dict(first=str(idx[0].date()), last=str(idx[-1].date()), days=int(len(idx)), capital_curve_monotone_vs_naive=mono_ii)
    log(f"  (L) full window {idx[0].date()}..{idx[-1].date()} ({len(idx)} days); capital-curve monotone (edge over NAIVE non-decreasing in xi): {mono_ii}")
    # (M) independent recompute of the headline OPT P&L straight from the panel CSV (dict lookups, no Book arrays)
    try:
        Pd = panel.set_index(["venue", "date"])
        recomputed = 0.0
        for t in BOOKS:
            bk, R = books[t], RH[t]["optimal"]
            for d in range(bk.n - 1):
                for j, k in enumerate(bk.keys):
                    x = R.pos[d, j]
                    if x <= 0:
                        continue
                    try:
                        r0, r1 = Pd.loc[(k, idx[d])], Pd.loc[(k, idx[d + 1])]
                    except KeyError:
                        continue
                    if not (bool(r0["ok"]) and bool(r1["ok"])):
                        continue
                    growth = float(r1["index"]) / float(r0["index"]) - 1.0
                    rec = dict(r0)
                    rec["kind"] = bk.venues[j]["kind"]
                    ct, sg, _ = row_curve(rec)
                    S_, B_, fee_ = float(r0["S"]), float(r0["B"]), float(r0["rf"]) if np.isfinite(r0["rf"]) else 0.0
                    s0 = float(supply_eval(ct, sg, fee_, np.array([B_ / S_]))[0]) if S_ > 0 else 0.0
                    s1 = float(supply_eval(ct, sg, fee_, np.array([B_ / (S_ + x)]))[0]) if S_ > 0 else 0.0
                    hc = s1 / s0 if (s0 > 1e-12 and B_ > 0) else 1.0
                    recomputed += x * growth * hc * float(prices[t].iloc[d])
                recomputed -= 0.0
            recomputed -= R.gas.sum()
        engine_total = float(sum(RH[t]["optimal"].pnl.sum() for t in BOOKS))
        bugs["M_independent_recompute"] = dict(engine=engine_total, recomputed=float(recomputed), rel_diff=abs(engine_total - recomputed) / max(abs(engine_total), 1e-9))
        log(f"  (M) independent P&L recompute from the raw panel: engine ${engine_total:+,.2f} vs recomputed ${recomputed:+,.2f} "
            f"(rel diff {bugs['M_independent_recompute']['rel_diff']:.2e}; snapshot-fallback days explain any residual)")
    except Exception as e:  # noqa: BLE001
        bugs["M_independent_recompute"] = dict(error=repr(e))
        log(f"  (M) recompute unavailable: {e!r}")

    # ---------------- verdict
    log("\n[11] VERDICT")
    g2, g3 = H["G_ii"], H["G_iii"]
    log(f"  HEADLINE (typical, ${HEADLINE_TIER:,.0f} per book, 4 books): G_ii OPT minus NAIVE rotation: Sharpe {g2['sharpe']:+.3f} CI[{g2['sharpe_ci'][0]:+.3f},{g2['sharpe_ci'][1]:+.3f}]  "
        f"PF {g2['pf']:.3f} CI[{g2['pf_ci'][0]:.3f},{g2['pf_ci'][1]:.3f}]  gate4={'PASS' if g2['gate4'] else 'FAIL'} fluke={'PASS' if g2['fluke']['gate4_after_drop'] else 'FAIL'}")
    log(f"           G_iii OPT minus EQUAL weight: Sharpe {g3['sharpe']:+.3f} CI[{g3['sharpe_ci'][0]:+.3f},{g3['sharpe_ci'][1]:+.3f}]  "
        f"PF {g3['pf']:.3f} CI[{g3['pf_ci'][0]:.3f},{g3['pf_ci'][1]:.3f}]  gate4={'PASS' if g3['gate4'] else 'FAIL'} fluke={'PASS' if g3['fluke']['gate4_after_drop'] else 'FAIL'}")
    a = H["ann_pct"]
    log(f"  ECONOMICS (headline): OPT {a['optimal']:+.3f}% p.a. vs NAIVE {a['naive_rot']:+.3f}% vs AWARE {a['aware_rot']:+.3f}% vs EQUAL {a['equal']:+.3f}% vs best-static {a['static_best']:+.3f}%")
    for sc in ("optimistic", "pessimistic"):
        S = results[f"{sc}|{int(HEADLINE_TIER)}"]
        log(f"  {sc:12s}: G_ii Sh {S['G_ii']['sharpe']:+.3f} CI[{S['G_ii']['sharpe_ci'][0]:+.3f},{S['G_ii']['sharpe_ci'][1]:+.3f}] PF {S['G_ii']['pf']:.3f} "
            f"{'PASS' if S['G_ii']['clears'] else 'FAIL'} | G_iii Sh {S['G_iii']['sharpe']:+.3f} PF {S['G_iii']['pf']:.3f} {'PASS' if S['G_iii']['clears'] else 'FAIL'}")
    log(f"  CAPITAL CURVE: edge over NAIVE by tier {[round(e, 3) for e in edges]} pct p.a. (monotone: {mono_ii}); edge over EQUAL {[round(e, 3) for e in edges3]}")
    log(f"  CLEARS BAR (gate 4 AND fluke on BOTH G_ii and G_iii, typical, ${HEADLINE_TIER:,.0f}): {clears}")
    log(f"\nrun finished in {time.time() - T0:.0f}s")

    res = dict(candidate="n-Venue Optimal Lending Allocation with Own-Deposit Self-Impact (Aave v3 / Compound v3 / SparkLend; Euler v2 + Fluid variant)",
               run_utc=str(pd.Timestamp.now("UTC")),
               preregistered=dict(DECISION_LAG=DECISION_LAG, H_GAIN_DAYS=H_GAIN_DAYS, TIERS=TIERS, HEADLINE_TIER=HEADLINE_TIER, HEADLINE_SCENARIO=HEADLINE_SCENARIO,
                                  K_MEAN=K_MEAN, H_MIN_DAYS=H_MIN_DAYS, BOOT_L=BOOT_L, BOOT_B=BOOT_B, SEED=SEED, cost_scenarios=COST_SCENARIOS),
               venues=[{k: v for k, v in x.items()} for x in VENUES], gas_units=uq,
               results=results, capital_curve=cc, capital_curve_monotone=mono_ii, short_variant=var, diagnostics=diag,
               verification=vr.to_dict("records"), bug_checks=bugs, headline=dict(G_ii=g2, G_iii=g3), clears_bar=clears)
    RES_PATH.write_text(json.dumps(clean(res), indent=1))
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"results -> {RES_PATH}\nlog -> {LOG_PATH}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all")
    ap.add_argument("--refresh-grid", action="store_true")
    ap.add_argument("--refresh-panel", action="store_true")
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    if args.stage == "panel":
        grid = daily_grid(args.refresh_grid)
        build_panel(VENUES, grid, args.refresh_panel)
    else:
        main(args)
