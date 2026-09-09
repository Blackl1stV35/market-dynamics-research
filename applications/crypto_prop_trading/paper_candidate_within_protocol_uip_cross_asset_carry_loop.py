#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: Within-Protocol Cross-Asset UIP Carry Loop (Aave v3 Ethereum, borrow side;
SparkLend and Fluid as independent second/third-venue replications).

Source
------
* Gudgeon, Werner, Perez & Knottenbelt (2020), "DeFi Protocols for Loanable Funds: Interest Rates,
  Liquidity and Market Efficiency", ACM AFT '20 / arXiv:2006.13922, Section 6 (UIP test, eq. 18,
  Appendix A2-A3): strict-form (alpha=0, beta=1) and weak-form (beta=1) uncovered interest parity
  rejected at the 1% level for all 20 Compound token pairs at daily frequency.  (Different section
  from the Section-7 VECM result used by the confirmed cross-protocol rotation candidate.)
* Viswanath-Natraj et al. (Warwick 2023): per-asset kinked-curve parameters are governance-set and
  structurally heterogeneous -- calibration support only (why a cross-asset gap can persist).

Extracted rule (pre-registered; nothing below was tuned on the data)
--------------------------------------------------------------------
Universe: Aave v3 Ethereum {USDC, USDT, DAI, WETH} -> 12 ordered pairs (i = borrowed leg, j =
supplied/collateral leg).  Decision once per day at the 23:00 UTC block b_t of day t using ONLY
state readable at or before b_t:
  (1) carry_ij(t) = [r_supply_j(t) - r_borrow_i(t)] / 365, both read from the on-chain panel at
      b_t (currentLiquidityRate / currentVariableBorrowRate), after the reserve's OWN kinked curve
      is applied to the loop's own size (utilisation self-impact, deterministic contract logic).
  (2) drift d_ij(t) = trailing-W-day mean (W = 30 pre-registered; 60 / 90 declared robustness
      variants) of  ln P_i(k) - ln P_i(k-1) - [ln P_j(k) - ln P_j(k-1)],  k = t-W+1 .. t, i.e. the
      realised appreciation of the BORROWED leg relative to the collateral leg -- the paper's
      s_(t+1) - s_t term.  Only prices <= b_t are used; never t+1.
      SIGN CONVENTION (bug-class (c) of the brief): the brief writes d as dln P_j - dln P_i and then
      Signal = carry - d.  Its own P&L identity (5), L*dlnP_j - (L-1)*dlnP_i, makes appreciation of
      the borrowed leg i a COST, so the internally consistent form is
          Signal = carry - E[dln P_i - dln P_j] - tau.
      That is what is implemented (d := mean of dln P_i - dln P_j).  The literal-sign variant is run
      as a diagnostic only, to show what the sign error would have produced.
  (3) tau(t) = [round-trip DEX swap cost (fee + size-dependent impact) on the loop notional
      + round-trip gas at t's real base fee] / H  +  liquidation-buffer haircut,
      H = 30 days (the pre-registered intended holding horizon; the same H_MIN_DAYS the confirmed
      rotation candidate uses).  Haircut = liq_bonus_j x P(breach within H) / H with
      P(breach) = 2 (1 - Phi(ln(HF_0) / (sigma sqrt(H)))) (reflection principle, driftless),
      sigma = trailing-90d (min 30) daily std of dln(P_i/P_j) -- causal.
  (4) Signal(t) = carry_ij(t) - d_ij(t) - tau(t).  Hold the loop on the single pair with the
      largest Signal(t) > 0 (one pair at a time, no ensembling); unwind when the HELD pair's
      Signal(t) <= 0, then re-select.
  Leverage L = min(L_vol, L_ltv, L_rounds, L_CAP):
      L_vol   : largest L whose liquidation distance ln(L LT_j / (L-1)) >= Z_BUF sigma sqrt(H_BUF)
                (Z_BUF = 2.5, H_BUF = 30 -- fixed before any run);
      L_ltv   = 1 / (1 - SAFETY x LTV_j), SAFETY = 0.9 (borrow 90% of the protocol maximum);
      L_rounds: the loop is built by K_MAX = 6 iterative borrow -> swap -> supply rounds at
                SAFETY x LTV_j per round (no flash loan assumed), L_K = (1 - f^(K+1)) / (1 - f);
      L_CAP   = 5.
      LTV / liquidation threshold / liquidation bonus / borrow & supply caps are READ FROM CHAIN
      EVERY DAY (Pool.getConfiguration bitmap at b_t), never assumed.  LTV_j = 0 (asset not usable
      as collateral, e.g. DAI and USDT on SparkLend) makes the pair infeasible that day.
  (5) Realised daily loop P&L (the HEADLINE series, in USD) = change in the loop's equity
          Z(t) = X_j(t) P_j(t) - D_i(t) P_i(t),
      X_j = loop collateral units accrued with the venue's OWN supply index
      (getReserveNormalizedIncome, reserve factor already netted inside -> NOT charged again),
      D_i = debt units accrued with the venue's OWN variable-debt index
      (getReserveNormalizedVariableDebt), both between the 23:00 UTC blocks of t and t+1, minus gas
      actually paid that day.  Swap fee + impact are inside Z (they reduce the collateral bought at
      entry and the proceeds at exit).  Z is exactly the levered position's P&L MINUS the P&L of the
      same capital supplied unlevered in j: it isolates the paper's UIP claim (is r_j - r_i eaten by
      the exchange-rate move?) from the base yield that any supplier of j earns anyway.
  (6) Unwind when Signal(t) <= 0.  FORCED DELEVERAGE: the health factor is recomputed at every HOUR
      of the holding period with the price Aave's own oracle returned at that block
      (AaveOracle.getAssetPrice, sampled hourly, 2023-02..2026-09 -- this is the price the protocol
      actually liquidates on, and it contains the March-2023 USDC depeg hour by hour).  At the first
      hour with HF < 1: Aave v3 close factor (100% of debt if HF < 0.95 else 50%), liquidation bonus
      from the day's on-chain config, then the remainder is unwound at THAT hour's prices with swap
      cost + gas.  Realised at cost, never assumed away.

Cost model (HFM_COST_SCENARIOS pattern; optimistic / typical / pessimistic, all disclosed)
------------------------------------------------------------------------------------------
  * Swap fee: read ON-CHAIN from the Uniswap v3 pool contracts' fee() (USDC/USDT 0.01%, USDC/WETH
    0.05%; both re-read and dated at fetch time).  DAI legs route through the Maker/Sky PSM
    (MCD_PSM_USDC_A, then LitePSM) whose tin/tout are read on-chain at yearly blocks (0 throughout);
    USDT<->WETH and DAI<->WETH route via USDC (two hops; the direct v3 pools are thin today).
  * Swap impact: Uniswap QuoterV2.quoteExactInputSingle at the fetch block for a size grid
    ($1k .. $5M) per route -> impact in bps vs the $1k quote, interpolated at the loop's notional.
    optimistic = 25% of the single-pool quote, typical = 50% (aggregator split across pools,
    disclosed assumption), pessimistic = 100%.  Today's liquidity only (historical v3 liquidity
    was deeper in 2023-24, so this is conservative for the past).
  * Gas units: REAL gasUsed from REAL direct-call receipts.  aave_supply / aave_withdraw / approve
    REUSED from data/defi_lending/gas_units_measured_receipts.csv (confirmed rotation script);
    univ3_stable_swap REUSED from data/defi_nvenue/gas_units_measured_receipts_swap.csv;
    aave_borrow / aave_repay (and spark_*) MEASURED FRESH here from Pool Borrow/Repay event logs
    at the same epochs, keeping only direct Pool calls with the borrow()/repay() selectors.
    Gas price: real baseFeePerGas at the ~23:00 UTC block each day (data/defi_nvenue grid) + tip.
  * Capital per scenario mirrors the confirmed rotation candidate ($1M / $250k / $50k); a
    fixed-capital cost-only sweep is reported as a diagnostic.
  * Reserve factor: NOT charged separately (inside the supply index) -- the confirmed script's
    Castro-Iragorri precedent.  Aave e-mode is NOT used (conservative; disclosed).

Rigor gate (identical to the FX project's)
------------------------------------------
  1 strictly causal (decision at b_t uses only <= b_t; lag-1 execution variant; peek test);
  2 full span 2023-02-06..2026-09-07 (warm-up 30 d), real costs, no cost-free headline;
  3 OOS by calendar YEAR (4 buckets: 2023, 2024, 2025, 2026-partial);
  4 95% moving-block bootstrap (L=30, B=5000) CI on annualised Sharpe and PF -- CONFIRMED-eligible
    only if PF CI low > 1 and Sharpe CI low > 0;
  5 fluke: drop the best year, gate 4 must still hold;
  6 explicit bug-class checks A-K at the end of the log.
  HEADLINE (fixed before any result was seen): venue = Aave v3, W = 30, scenario = typical.

Reused vs built fresh
---------------------
  COPIED with attribution (not imported -- those modules run top-level setup): rpc/_post/rpc_batch
  from paper_candidate_n_venue_lending_allocation_self_impact.py; sharpe_pf / block_bootstrap /
  gate4 / summarise / by_period / fluke_check from
  paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py; the Aave bitmap decoding from
  fetch_aave_v3_reserve_config.py; the kinked-curve evaluation from the n-venue script.  The daily
  panel (data/defi_nvenue/daily_panel_onchain.csv) and the 23:00 UTC block grid are REUSED as data.
  Nothing from problem7_statarb_* (CEX taker-fee model, wrong cost basis for on-chain legs).
  Everything else (config/vdebt/oracle/gas fetchers, loop engine, liquidation model, UIP
  regression, bug checks) is built fresh.

Usage:  python paper_candidate_within_protocol_uip_cross_asset_carry_loop.py [--stage fetch|run|all]
        [--quick]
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
from scipy.stats import norm

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "defi_uip_loop"
NV = ROOT / "data" / "defi_nvenue"
DL = ROOT / "data" / "defi_lending"
PB = ROOT / "data" / "crypto_perpbasis"
ST = ROOT / "data" / "crypto_stablecoin"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_within_protocol_uip_carry_loop"
DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "within_protocol_uip_carry_loop_log.txt"
RES_PATH = OUT / "within_protocol_uip_carry_loop_results.json"

PANEL_CSV = NV / "daily_panel_onchain.csv"
GRID_CSV = NV / "eth_daily_2300utc_grid.csv"
SIBLING_UNITS_CSV = DL / "gas_units_measured_receipts.csv"
SWAP_UNITS_CSV = NV / "gas_units_measured_receipts_swap.csv"
ETH_1H = PB / "ETHUSDT_spot_1h.csv"
ETH_TAIL_1H = PB / "ETHUSDT_perp_1h_tail_20260908.csv"
USDC_1H = ST / "USDCUSDT_spot_1h.csv"
CG_PRICES = NV / "token_prices_daily_usd.csv"

CFG_CSV = DATA / "reserve_config_daily.csv"
VDEBT_CSV = DATA / "vdebt_index_daily.csv"
ORACLE_CSV = DATA / "aave_oracle_hourly.csv"
SPARK_ORACLE_CSV = DATA / "spark_oracle_daily.csv"
BR_UNITS_CSV = DATA / "gas_units_measured_receipts_borrow_repay.csv"
QUOTER_JSON = DATA / "quoter_grid.json"
DEX_JSON = DATA / "dex_constants.json"

# --------------------------------------------------------------------------- chain constants
RPC = "https://rpc.mevblocker.io"   # free, keyless ARCHIVE eth_call / eth_getLogs
RAY = 10**27
TOKEN = {"USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
         "DAI": "0x6B175474E89094C44Da98b954EedeAC495271d0F", "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"}
DECIMALS = {"USDC": 6, "USDT": 6, "DAI": 18, "WETH": 18}
AAVE_POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
AAVE_AP = "0x2f39d218133AFaB8F2B819B1066c7E434Ad94E9e"
SPARK_POOL = "0xC13e21B648A5Ee794902342038FF3aDAB66BE987"
SPARK_AP = "0x02C3eA4e34C0cBd694D2adFa2c690EECbC1793eE"
QUOTER_V2 = "0x61fFE014bA17989E743c5F6cB21bF9697530B21e"
UNI_POOLS = {"USDC_USDT": "0x3416cF6C708Da44DB2624D63ea0AAef7113527C6", "USDC_WETH": "0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640"}
PSM = {"MCD_PSM_USDC_A": "0x89B78CfA322F6C5dE0aBcEecab66Aee45393cC5A", "LitePSM": "0xf6e72Db5454dd049d0788e411b06CfAF16853042"}

VENUES = {
    "aave_v3": dict(kind="aave", pool=AAVE_POOL, ap=AAVE_AP, tokens=["USDC", "USDT", "DAI", "WETH"], prefix="aave_v3_"),
    "sparklend": dict(kind="aave", pool=SPARK_POOL, ap=SPARK_AP, tokens=["DAI", "USDT", "WETH"], prefix="sparklend_"),
    "fluid": dict(kind="fluid", tokens=["USDC", "USDT"], prefix="fluid_"),
}
HEADLINE_VENUE = "aave_v3"

# --------------------------------------------------------------------------- pre-registered constants
W_DRIFT = 30
W_DRIFT_VARIANTS = (60, 90)
SIG_WIN = 90
SIG_MIN = 30
H_HOLD = 30.0
Z_BUF = 2.5
H_BUF = 30.0
SAFETY = 0.9
K_MAX = 6
L_CAP = 5.0
L_MIN = 1.05
WARMUP = W_DRIFT              # first decision day index (needs W_DRIFT diffs = W_DRIFT+1 prices)
CLOSE_FACTOR_HF = 0.95        # Aave v3 LiquidationLogic: CLOSE_FACTOR_HF_THRESHOLD
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_SENS = (10, 60)
BOOT_CHUNK = 500
SEED = 20260909
UNITS_MIN_PER_YEAR = 5
COST_SCENARIOS = {
    "optimistic":  dict(units_q=0.25, basefee="day",     tip_gwei=0.0, capital=1_000_000.0, impact_frac=0.25),
    "typical":     dict(units_q=0.50, basefee="day",     tip_gwei=1.0, capital=250_000.0,   impact_frac=0.50),
    "pessimistic": dict(units_q=0.75, basefee="p90_30d", tip_gwei=2.0, capital=50_000.0,    impact_frac=1.00),
}
HEADLINE_SCENARIO = "typical"
QUOTE_SIZES = [1_000, 10_000, 25_000, 50_000, 100_000, 250_000, 500_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000]
GAS_EPOCHS = ["2023-06-15", "2023-12-15", "2024-06-15", "2024-12-15", "2025-06-15", "2025-12-15", "2026-06-15", "2026-09-05"]
GAS_SCAN_BLOCKS = 1200
GAS_MAX_PER_KEY = 40

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg, flush=True)
    _log_lines.append(msg)


# --------------------------------------------------------------------------- keccak / selectors
def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


assert k256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


def topic(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()


SEL = {s: selector(s) for s in [
    "getConfiguration(address)", "getReserveNormalizedVariableDebt(address)", "getReserveNormalizedIncome(address)",
    "getPriceOracle()", "getAssetPrice(address)", "fee()", "tin()", "tout()",
    "quoteExactInputSingle((address,address,uint256,uint24,uint160))",
    "borrow(address,uint256,uint256,uint16,address)", "repay(address,uint256,uint256,address)",
    "supply(address,uint256,address,uint16)", "withdraw(address,uint256,address)"]}
TOPIC_BORROW = topic("Borrow(address,address,address,uint256,uint8,uint256,uint16)")
TOPIC_REPAY = topic("Repay(address,address,address,uint256,bool)")


def pad32(x) -> str:
    if isinstance(x, str):
        return x[2:].lower().rjust(64, "0")
    return hex(int(x))[2:].rjust(64, "0")


def call(to: str, data: str, block) -> tuple[str, list]:
    return ("eth_call", [{"to": to, "data": data}, hex(block) if isinstance(block, int) else block])


# --------------------------------------------------------------------------- RPC helpers
# COPIED (attribution: paper_candidate_n_venue_lending_allocation_self_impact.py) -- mevblocker batched JSON-RPC.
_sess = requests.Session()
_lock = threading.Lock()
_last = [0.0]
RPC_MAX_RPS = 4.0
RPC_CHUNK = 180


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
        if isinstance(last, dict) and last.get("code") == 3:
            return None
        time.sleep(min(2.0 * (i + 1), 20))
    raise RuntimeError(f"rpc {method} {str(params)[:120]} failed: {last}")


def rpc_batch(calls: list[tuple[str, list]], chunk: int = RPC_CHUNK) -> list:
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
                        got.add(i)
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


def bits(x: int, lo: int, n: int) -> int:
    return (x >> lo) & ((1 << n) - 1)


# --------------------------------------------------------------------------- grid / panel
def load_grid() -> pd.DataFrame:
    g = pd.read_csv(GRID_CSV)
    g["date"] = pd.to_datetime(g["date"], utc=True)
    g = g.drop_duplicates("date").set_index("date").sort_index()
    g["block"] = g["block"].astype(int)
    return g


def load_panel(grid: pd.DataFrame) -> dict:
    p = pd.read_csv(PANEL_CSV, low_memory=False)
    p["date"] = pd.to_datetime(p["date"], utc=True)
    out = {}
    for vname, v in VENUES.items():
        for tok in v["tokens"]:
            q = p[p["venue"] == v["prefix"] + tok].set_index("date").reindex(grid.index)
            d = pd.DataFrame(index=grid.index)
            d["ok"] = q["ok"].astype(str).str.lower().eq("true").to_numpy()
            for c in ("r_obs", "r_borrow", "index", "S", "B", "avail", "rf"):
                d[c] = pd.to_numeric(q[c], errors="coerce").to_numpy()
            d["curve_raw"] = q["curve_raw"].astype(object).where(q["curve_raw"].notna(), None).to_numpy()
            d["strat_version"] = q["strat_version"].astype(str).to_numpy()
            d["frozen_panel"] = q["frozen"].astype(str).str.lower().eq("true").to_numpy()
            d["active_panel"] = q["active"].astype(str).str.lower().eq("true").to_numpy()
            out[(vname, tok)] = d
    return out


# --------------------------------------------------------------------------- fetch stage
def fetch_reserve_config(grid: pd.DataFrame) -> pd.DataFrame:
    """Pool.getConfiguration(asset) bitmap at every daily block (Aave v3 + SparkLend).  Cached, resumable."""
    have = pd.read_csv(CFG_CSV) if CFG_CSV.exists() else pd.DataFrame()
    done = set(zip(have["venue"], have["token"], have["block"])) if len(have) else set()
    todo = []
    for vname, v in VENUES.items():
        if v["kind"] != "aave":
            continue
        for tok in v["tokens"]:
            for d, b in zip(grid.index, grid["block"]):
                if (vname, tok, int(b)) not in done:
                    todo.append((vname, tok, d, int(b)))
    if todo:
        log(f"  reserve config: {len(todo)} (venue, token, day) bitmaps to read ...")
        rows = have.to_dict("records") if len(have) else []
        for c0 in range(0, len(todo), 2000):
            part = todo[c0:c0 + 2000]
            res = rpc_batch([call(VENUES[v]["pool"], SEL["getConfiguration(address)"] + pad32(TOKEN[t]), b) for v, t, _, b in part])
            for (v, t, d, b), r in zip(part, res):
                if r is None or len(r) < 66:
                    rows.append(dict(venue=v, token=t, date=d.strftime("%Y-%m-%d"), block=b, ok=False))
                    continue
                x = int(r, 16)
                rows.append(dict(venue=v, token=t, date=d.strftime("%Y-%m-%d"), block=b, ok=True,
                                 ltv=bits(x, 0, 16) / 1e4, lt=bits(x, 16, 16) / 1e4, bonus=bits(x, 32, 16) / 1e4 - 1.0,
                                 decimals=bits(x, 48, 8), active=bool(bits(x, 56, 1)), frozen=bool(bits(x, 57, 1)),
                                 borrowing=bool(bits(x, 58, 1)), paused=bool(bits(x, 60, 1)), rf=bits(x, 64, 16) / 1e4,
                                 borrow_cap=bits(x, 80, 36), supply_cap=bits(x, 116, 36), emode=bits(x, 168, 8), raw=r))
            pd.DataFrame(rows).to_csv(CFG_CSV, index=False)
            log(f"    {min(c0 + 2000, len(todo))}/{len(todo)}")
        have = pd.DataFrame(rows)
    return have


def fetch_vdebt(grid: pd.DataFrame) -> pd.DataFrame:
    have = pd.read_csv(VDEBT_CSV) if VDEBT_CSV.exists() else pd.DataFrame()
    done = set(zip(have["venue"], have["token"], have["block"])) if len(have) else set()
    todo = []
    for vname, v in VENUES.items():
        if v["kind"] != "aave":
            continue
        for tok in v["tokens"]:
            for d, b in zip(grid.index, grid["block"]):
                if (vname, tok, int(b)) not in done:
                    todo.append((vname, tok, d, int(b)))
    if todo:
        log(f"  variable-debt index: {len(todo)} reads ...")
        rows = have.to_dict("records") if len(have) else []
        for c0 in range(0, len(todo), 2000):
            part = todo[c0:c0 + 2000]
            res = rpc_batch([call(VENUES[v]["pool"], SEL["getReserveNormalizedVariableDebt(address)"] + pad32(TOKEN[t]), b) for v, t, _, b in part])
            for (v, t, d, b), r in zip(part, res):
                rows.append(dict(venue=v, token=t, date=d.strftime("%Y-%m-%d"), block=b,
                                 vdebt=(int(r, 16) / RAY if r and len(r) >= 66 else np.nan)))
            pd.DataFrame(rows).to_csv(VDEBT_CSV, index=False)
            log(f"    {min(c0 + 2000, len(todo))}/{len(todo)}")
        have = pd.DataFrame(rows)
    return have


def fetch_oracle_hourly(grid: pd.DataFrame) -> pd.DataFrame:
    """AaveOracle.getAssetPrice for the 4 tokens at 24 hourly blocks per grid day (h=0 is the 23:00 UTC
    block itself; interior hours interpolate linearly between consecutive grid blocks).  The oracle
    address is resolved from the PoolAddressesProvider at every day's block.  Cached, resumable."""
    blocks = grid["block"].to_numpy()
    dates = grid.index
    have = pd.read_csv(ORACLE_CSV) if ORACLE_CSV.exists() else pd.DataFrame()
    done = set(have["date"].astype(str)) if len(have) else set()
    todo_days = [k for k in range(len(dates)) if dates[k].strftime("%Y-%m-%d") not in done]
    if not todo_days:
        return have
    log(f"  Aave oracle hourly prices: {len(todo_days)} days x 24 h x 4 tokens ...")
    # oracle address per day
    ores = rpc_batch([call(AAVE_AP, SEL["getPriceOracle()"], int(blocks[k])) for k in todo_days])
    oracle = {}
    for k, r in zip(todo_days, ores):
        oracle[k] = "0x" + r[-40:] if r and len(r) >= 42 else None
    rows = have.to_dict("records") if len(have) else []
    CH = 20
    for c0 in range(0, len(todo_days), CH):
        part = todo_days[c0:c0 + CH]
        calls, tags = [], []
        for k in part:
            if oracle[k] is None:
                continue
            b0 = int(blocks[k])
            b1 = int(blocks[k + 1]) if k + 1 < len(blocks) else b0 + 7128
            for h in range(24):
                bb = b0 + int(round((b1 - b0) * h / 24.0))
                for t in TOKEN:
                    calls.append(call(oracle[k], SEL["getAssetPrice(address)"] + pad32(TOKEN[t]), bb))
                    tags.append((k, h, bb, t))
        res = rpc_batch(calls)
        tmp = {}
        for (k, h, bb, t), r in zip(tags, res):
            key = (k, h)
            if key not in tmp:
                tmp[key] = dict(date=dates[k].strftime("%Y-%m-%d"), hour=h, block=bb, oracle=oracle[k])
            tmp[key][t] = int(r, 16) / 1e8 if r and len(r) >= 66 else np.nan
        rows.extend(tmp.values())
        pd.DataFrame(rows).to_csv(ORACLE_CSV, index=False)
        log(f"    {min(c0 + CH, len(todo_days))}/{len(todo_days)} days")
    return pd.DataFrame(rows)


def fetch_spark_oracle(grid: pd.DataFrame) -> pd.DataFrame:
    if SPARK_ORACLE_CSV.exists():
        have = pd.read_csv(SPARK_ORACLE_CSV)
        if len(have) == len(grid):
            return have
    log("  Spark oracle daily prices ...")
    blocks = grid["block"].to_numpy()
    ores = rpc_batch([call(SPARK_AP, SEL["getPriceOracle()"], int(b)) for b in blocks])
    calls, tags = [], []
    for k, r in enumerate(ores):
        if r and len(r) >= 42 and int(r, 16) != 0:
            o = "0x" + r[-40:]
            for t in ("USDC", "USDT", "DAI", "WETH"):
                calls.append(call(o, SEL["getAssetPrice(address)"] + pad32(TOKEN[t]), int(blocks[k])))
                tags.append((k, t))
    res = rpc_batch(calls)
    rows = {k: dict(date=grid.index[k].strftime("%Y-%m-%d"), block=int(blocks[k])) for k in range(len(blocks))}
    for (k, t), r in zip(tags, res):
        rows[k][t] = int(r, 16) / 1e8 if r and len(r) >= 66 else np.nan
    df = pd.DataFrame(list(rows.values()))
    df.to_csv(SPARK_ORACLE_CSV, index=False)
    return df


def fetch_borrow_repay_units(grid: pd.DataFrame) -> pd.DataFrame:
    """REAL gasUsed of REAL direct Pool.borrow / Pool.repay calls (Aave v3 and SparkLend), found via the
    Pool's Borrow/Repay event logs in a 1200-block window at each epoch, keeping only txs whose `to` is the
    Pool and whose selector is borrow()/repay() (so gasUsed is the bare call, not a bundle)."""
    if BR_UNITS_CSV.exists():
        have = pd.read_csv(BR_UNITS_CSV)
        if set(have["epoch"].astype(str)) >= set(GAS_EPOCHS):
            return have
    log("  measuring REAL gasUsed of direct Pool.borrow / Pool.repay calls from event logs ...")
    rows = []
    for ed in GAS_EPOCHS:
        d = pd.Timestamp(ed, tz="UTC")
        if d not in grid.index:
            continue
        b_end = int(grid.loc[d, "block"]) - 3300            # ~12:00 UTC of the epoch day
        b_start = b_end - GAS_SCAN_BLOCKS
        for vname, pool in (("aave", AAVE_POOL), ("spark", SPARK_POOL)):
            logs = rpc("eth_getLogs", [{"fromBlock": hex(b_start), "toBlock": hex(b_end), "address": pool,
                                         "topics": [[TOPIC_BORROW, TOPIC_REPAY]]}], retries=4) or []
            hashes = list(dict.fromkeys(lg["transactionHash"] for lg in logs))
            txs = rpc_batch([("eth_getTransactionByHash", [h]) for h in hashes])
            keep = []
            per = {}
            for h, tx in zip(hashes, txs):
                if not tx:
                    continue
                to = (tx.get("to") or "").lower()
                inp = (tx.get("input") or "").lower()
                if to != pool.lower():
                    continue
                key = None
                if inp[:10] == SEL["borrow(address,uint256,uint256,uint16,address)"]:
                    key = f"{vname}_borrow"
                elif inp[:10] == SEL["repay(address,uint256,uint256,address)"]:
                    key = f"{vname}_repay"
                if key is None:
                    continue
                asset = "0x" + inp[34:74] if len(inp) >= 74 else None
                per[key] = per.get(key, 0) + 1
                if per[key] <= GAS_MAX_PER_KEY:
                    keep.append(dict(epoch=ed, block=int(tx["blockNumber"], 16), tx=h, key=key, asset=asset))
            rcs = rpc_batch([("eth_getTransactionReceipt", [c["tx"]]) for c in keep])
            for c, r in zip(keep, rcs):
                if not r:
                    continue
                rows.append(dict(c, gas_used=int(r["gasUsed"], 16), status=int(r["status"], 16),
                                 eff_gas_price_gwei=int(r["effectiveGasPrice"], 16) / 1e9))
            log(f"    {ed} {vname}: {len(logs)} logs, {len(hashes)} txs, direct {per}")
    df = pd.DataFrame(rows)
    df.to_csv(BR_UNITS_CSV, index=False)
    return df


def fetch_dex_constants(grid: pd.DataFrame) -> dict:
    if DEX_JSON.exists() and QUOTER_JSON.exists():
        return dict(dex=json.loads(DEX_JSON.read_text()), quoter=json.loads(QUOTER_JSON.read_text()))
    log("  DEX constants: Uniswap v3 pool fee(), PSM tin()/tout(), QuoterV2 impact grid ...")
    head = int(rpc("eth_blockNumber", []), 16)
    hdr = rpc("eth_getBlockByNumber", [hex(head), False])
    ts = int(hdr["timestamp"], 16)
    dex = dict(block=head, block_time_utc=pd.Timestamp(ts, unit="s", tz="UTC").isoformat(), pools={}, psm={})
    for name, addr in UNI_POOLS.items():
        r = rpc(*call(addr, SEL["fee()"], head))
        dex["pools"][name] = dict(address=addr, fee_hundredths_bp=int(r, 16), fee_frac=int(r, 16) / 1e6)
    yearly = [int(grid.loc[grid.index[grid.index.year == y][0], "block"]) for y in sorted(set(grid.index.year))] + [head]
    for name, addr in PSM.items():
        dex["psm"][name] = {}
        for b in yearly:
            ti = rpc(*call(addr, SEL["tin()"], b))
            to = rpc(*call(addr, SEL["tout()"], b))
            f = lambda x: (int(x, 16) / 1e18 if x and x != "0x" else None)  # noqa: E731
            dex["psm"][name][str(b)] = dict(tin=f(ti), tout=f(to))
    DEX_JSON.write_text(json.dumps(dex, indent=1))
    # quoter grid
    routes = [("USDC", "USDT", 100), ("USDT", "USDC", 100), ("USDC", "WETH", 500), ("WETH", "USDC", 500)]
    eth_px = None
    r = rpc(*call("0x" + rpc(*call(AAVE_AP, SEL["getPriceOracle()"], head))[-40:], SEL["getAssetPrice(address)"] + pad32(TOKEN["WETH"]), head))
    eth_px = int(r, 16) / 1e8
    q = dict(block=head, block_time_utc=dex["block_time_utc"], eth_usd=eth_px, sizes_usd=QUOTE_SIZES, routes={})
    for tin, tout, fee in routes:
        calls = []
        for usd in QUOTE_SIZES:
            amt = int(usd / eth_px * 10**18) if tin == "WETH" else int(usd * 10**DECIMALS[tin])
            data = (SEL["quoteExactInputSingle((address,address,uint256,uint24,uint160))"] + pad32(TOKEN[tin]) + pad32(TOKEN[tout])
                    + pad32(amt) + pad32(fee) + "0" * 64)
            calls.append(call(QUOTER_V2, data, head))
        res = rpc_batch(calls)
        px = []
        for usd, r in zip(QUOTE_SIZES, res):
            if r is None or len(r) < 66:
                px.append(np.nan)
                continue
            out = int(r[2:66], 16) / 10**DECIMALS[tout]
            amt_in = (usd / eth_px) if tin == "WETH" else usd
            px.append(out / amt_in)
        base = px[0]
        q["routes"][f"{tin}->{tout}"] = dict(fee=fee, impact_bps=[float((1 - p / base) * 1e4) if np.isfinite(p) else None for p in px])
    QUOTER_JSON.write_text(json.dumps(q, indent=1))
    return dict(dex=dex, quoter=q)


# --------------------------------------------------------------------------- gas units
def _q(g: pd.Series) -> dict:
    return dict(n=int(len(g)), p25=float(g.quantile(0.25)), p50=float(g.median()), p75=float(g.quantile(0.75)), mean=float(g.mean()))


def gas_unit_quantiles(br: pd.DataFrame) -> dict:
    out = {}
    sb = pd.read_csv(SIBLING_UNITS_CSV)
    sb = sb[sb["status"] == 1].copy()
    sb["year"] = sb["epoch"].str[:4].astype(int)
    for key in ("aave_supply", "aave_withdraw", "usdc_approve"):
        g = sb[sb["key"] == key]
        d = _q(g["gas_used"])
        d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
        d["source"] = "REUSED: confirmed rotation script's measured USDC direct-call receipts"
        out[key] = d
    sw = pd.read_csv(SWAP_UNITS_CSV)
    sw = sw[sw["status"] == 1].copy()
    sw["year"] = sw["epoch"].str[:4].astype(int)
    d = _q(sw["gas_used"])
    d["by_year"] = {int(y): _q(sw[sw["year"] == y]["gas_used"]) for y in sorted(sw["year"].unique())}
    d["source"] = "REUSED: data/defi_nvenue univ3_stable_swap measured receipts"
    out["swap"] = d
    br = br[br["status"] == 1].copy()
    br["year"] = br["epoch"].astype(str).str[:4].astype(int)
    for key in ("aave_borrow", "aave_repay", "spark_borrow", "spark_repay"):
        g = br[br["key"] == key]
        if len(g) >= 10:
            d = _q(g["gas_used"])
            d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
            d["source"] = "MEASURED HERE: direct Pool.borrow/repay receipts via Borrow/Repay event logs"
            out[key] = d
    for k in ("spark_borrow", "spark_repay"):
        if k not in out:
            out[k] = dict(out["aave_" + k.split("_")[1]], fallback="FALLBACK: Aave receipts (SparkLend is a byte-level fork)")
    out["approve"] = out.pop("usdc_approve")
    return out


_QN = {0.25: "p25", 0.5: "p50", 0.75: "p75"}


def units_for(uq: dict, key: str, q: float, year: int) -> float:
    by = uq[key].get("by_year", {})
    if year in by and by[year]["n"] >= UNITS_MIN_PER_YEAR:
        return by[year][_QN[q]]
    return uq[key][_QN[q]]


# --------------------------------------------------------------------------- curves (COPIED pattern from the n-venue script)
def aave_borrow_rate(u: float, c: list) -> float:
    opt, base, s1, s2 = c
    if u <= opt:
        return base + s1 * u / opt
    return base + s1 + s2 * (u - opt) / (1.0 - opt)


def parse_curve(raw, version: str):
    if raw is None or (isinstance(raw, float) and np.isnan(raw)):
        return None
    try:
        c = json.loads(raw)
    except Exception:  # noqa: BLE001
        return None
    if version in ("V1", "V2") and isinstance(c, list) and len(c) == 4 and not isinstance(c[0], list):
        return [float(x) for x in c]
    return None


# --------------------------------------------------------------------------- swap routing
ROUTES = {  # (from, to) -> list of hops (pool route key, direction key for the quoter grid)
    ("USDC", "USDT"): [("USDC->USDT",)], ("USDT", "USDC"): [("USDT->USDC",)],
    ("USDC", "DAI"): [("PSM",)], ("DAI", "USDC"): [("PSM",)],
    ("DAI", "USDT"): [("PSM",), ("USDC->USDT",)], ("USDT", "DAI"): [("USDT->USDC",), ("PSM",)],
    ("USDC", "WETH"): [("USDC->WETH",)], ("WETH", "USDC"): [("WETH->USDC",)],
    ("USDT", "WETH"): [("USDT->USDC",), ("USDC->WETH",)], ("WETH", "USDT"): [("WETH->USDC",), ("USDC->USDT",)],
    ("DAI", "WETH"): [("PSM",), ("USDC->WETH",)], ("WETH", "DAI"): [("WETH->USDC",), ("PSM",)],
}


class SwapModel:
    def __init__(self, dexq: dict, impact_frac: float):
        self.fee = {}
        pools = dexq["dex"]["pools"]
        self.fee["USDC->USDT"] = self.fee["USDT->USDC"] = pools["USDC_USDT"]["fee_frac"]
        self.fee["USDC->WETH"] = self.fee["WETH->USDC"] = pools["USDC_WETH"]["fee_frac"]
        psm_max = 0.0
        for name, d in dexq["dex"]["psm"].items():
            for b, v in d.items():
                for k in ("tin", "tout"):
                    if v.get(k) is not None:
                        psm_max = max(psm_max, float(v[k]))
        self.fee["PSM"] = psm_max
        self.sizes = np.log(np.array(dexq["quoter"]["sizes_usd"], dtype=float))
        self.imp = {}
        for r, v in dexq["quoter"]["routes"].items():
            arr = np.array([x if x is not None else np.nan for x in v["impact_bps"]], dtype=float)
            self.imp[r] = np.nan_to_num(arr, nan=np.nanmax(arr))
        self.impact_frac = impact_frac

    def impact(self, route: str, usd: float) -> float:
        if route == "PSM":
            return 0.0
        y = self.imp[route]
        x = math.log(max(usd, 1000.0))
        if x >= self.sizes[-1]:      # linear extrapolation beyond the grid (rare)
            slope = (y[-1] - y[-2]) / (self.sizes[-1] - self.sizes[-2])
            v = y[-1] + slope * (x - self.sizes[-1])
        else:
            v = float(np.interp(x, self.sizes, y))
        return max(v, 0.0) * 1e-4 * self.impact_frac

    def cost(self, frm: str, to: str, usd: float) -> tuple[float, int]:
        """(fractional round cost fee+impact, number of hops)"""
        hops = ROUTES[(frm, to)]
        c = 0.0
        for (r,) in hops:
            c += self.fee[r] + self.impact(r, usd)
        return c, len(hops)


# --------------------------------------------------------------------------- market data assembly
class Market:
    """Everything the engine needs, aligned on the daily grid (index k = grid day)."""

    def __init__(self, grid, panel, cfg, vd, orc, sorc, dexq, uq):
        self.grid = grid
        self.dates = grid.index
        self.n = len(grid)
        self.panel = panel
        self.uq = uq
        self.dexq = dexq
        # oracle hourly -> arrays P[t][k, h], h=0..23 ; P0[t][k] = h0
        orc = orc.copy()
        orc["date"] = pd.to_datetime(orc["date"], utc=True)
        self.PH = {}
        for t in TOKEN:
            piv = orc.pivot(index="date", columns="hour", values=t).reindex(self.dates)
            arr = np.array(piv.to_numpy(dtype=float), dtype=float, copy=True)
            # forward-fill isolated missing hours from the previous hour
            for k in range(arr.shape[0]):
                for h in range(24):
                    if not np.isfinite(arr[k, h]):
                        arr[k, h] = arr[k, h - 1] if h > 0 and np.isfinite(arr[k, h - 1]) else (arr[k - 1, 23] if k > 0 else np.nan)
            self.PH[t] = arr
        self.P = {t: self.PH[t][:, 0] for t in TOKEN}
        # Spark oracle daily
        sorc = sorc.copy()
        sorc["date"] = pd.to_datetime(sorc["date"], utc=True)
        sorc = sorc.set_index("date").reindex(self.dates)
        self.spark_P = {t: sorc[t].to_numpy(dtype=float) if t in sorc else np.full(self.n, np.nan) for t in TOKEN}
        # config daily
        cfg = cfg.copy()
        cfg["date"] = pd.to_datetime(cfg["date"], utc=True)
        self.cfg = {}
        for (v, t), g in cfg.groupby(["venue", "token"]):
            g = g.set_index("date").reindex(self.dates)
            self.cfg[(v, t)] = dict(
                ltv=g["ltv"].to_numpy(dtype=float), lt=g["lt"].to_numpy(dtype=float), bonus=g["bonus"].to_numpy(dtype=float),
                active=g["active"].astype(str).str.lower().eq("true").to_numpy(), frozen=g["frozen"].astype(str).str.lower().eq("true").to_numpy(),
                borrowing=g["borrowing"].astype(str).str.lower().eq("true").to_numpy(), paused=g["paused"].astype(str).str.lower().eq("true").to_numpy(),
                borrow_cap=g["borrow_cap"].to_numpy(dtype=float), supply_cap=g["supply_cap"].to_numpy(dtype=float),
                ok=g["ok"].astype(str).str.lower().eq("true").to_numpy())
        # Fluid: no on-chain collateral config in our data -> Aave USDC config ASSUMED (disclosed)
        for t in VENUES["fluid"]["tokens"]:
            self.cfg[("fluid", t)] = self.cfg[("aave_v3", "USDC")]
        # vdebt daily
        vd = vd.copy()
        vd["date"] = pd.to_datetime(vd["date"], utc=True)
        self.vdebt = {}
        for (v, t), g in vd.groupby(["venue", "token"]):
            self.vdebt[(v, t)] = g.set_index("date").reindex(self.dates)["vdebt"].to_numpy(dtype=float)
        # Fluid borrow accrual: rate-based (no borrow exchange price in the panel) -- disclosed
        for t in VENUES["fluid"]["tokens"]:
            rb = panel[("fluid", t)]["r_borrow"].to_numpy(dtype=float)
            idx = np.ones(self.n)
            for k in range(1, self.n):
                r = rb[k - 1] if np.isfinite(rb[k - 1]) else 0.0
                idx[k] = idx[k - 1] * (1.0 + r / PPY)
            self.vdebt[("fluid", t)] = idx
        # supply index per (venue, token)
        self.sidx = {key: panel[key]["index"].to_numpy(dtype=float) for key in panel}
        # panel columns as plain arrays (engine speed) + pre-parsed curves
        self.pn = {}
        self.curve = {}
        for key, d in panel.items():
            self.pn[key] = dict(ok=d["ok"].to_numpy(dtype=bool), r_obs=d["r_obs"].to_numpy(dtype=float), r_borrow=d["r_borrow"].to_numpy(dtype=float),
                                S=d["S"].to_numpy(dtype=float), B=d["B"].to_numpy(dtype=float), avail=d["avail"].to_numpy(dtype=float))
            self.curve[key] = [parse_curve(r, v) for r, v in zip(d["curve_raw"].tolist(), d["strat_version"].tolist())]
        # gas price series
        self.basefee = grid["basefee_gwei"].astype(float)
        self.eth = pd.Series(self.P["WETH"], index=self.dates)
        # daily log price diffs of each token (for drift / sigma)
        self.dl = {t: np.diff(np.log(self.P[t]), prepend=np.nan) for t in TOKEN}
        self.years = self.dates.year.to_numpy()

    def gas_usd_per_unit(self, scen: str, gas_mult: float = 1.0) -> np.ndarray:
        sc = COST_SCENARIOS[scen]
        fee_day = self.basefee
        fee = fee_day if sc["basefee"] == "day" else fee_day.rolling(30, min_periods=5).quantile(0.90).fillna(fee_day)
        return ((fee + sc["tip_gwei"]) * 1e-9 * self.eth * gas_mult).to_numpy()

    def price_for_hf(self, venue: str, t: str, k: int, h: int) -> float:
        """Price the VENUE's own oracle would use at (day k, hour h).  Spark: WETH = the same Chainlink ETH/USD feed
        as Aave; stables were market-fed until 2024-01-28 and are hard-pegged at exactly 1.0 since 2024-01-29
        (read daily from Spark's own oracle, bug check G) -> use 1.0 on pegged days, Aave's hourly otherwise."""
        if venue == "sparklend" and t != "WETH":
            sp = self.spark_P[t][k]
            if np.isfinite(sp) and sp == 1.0:
                return 1.0
        return self.PH[t][k, h] if h < 24 else (self.PH[t][k + 1, 0] if k + 1 < self.n else self.PH[t][k, 23])

    def price(self, t: str, k: int, h: int = 0) -> float:
        """Market (Aave oracle) USD price used for P&L marks."""
        if h == 0:
            return self.P[t][k]
        return self.price_for_hf("aave_v3", t, k, h)


# --------------------------------------------------------------------------- engine
class Decision:
    __slots__ = ("feasible", "why", "signal", "carry", "drift", "tau", "L", "k", "N", "D_tok", "X_tok", "c_in", "c_out",
                 "hops_in", "hops_out", "gas_entry", "gas_exit", "haircut", "sigma", "mb", "ms", "f")

    def __init__(self):
        self.feasible = False
        self.why = ""
        self.signal = -np.inf


def feasible_flags(m: Market, venue: str, i: str, j: str, k: int, held: bool = False) -> tuple[bool, str]:
    """held=True: the pair is already on -- only data availability matters (a frozen / capped reserve does not
    force an existing position out; only Signal <= 0 or a health-factor breach does)."""
    pi, pj = m.pn[(venue, i)], m.pn[(venue, j)]
    if not (pi["ok"][k] and pj["ok"][k]):
        return False, "panel_not_ok"
    ci, cj = m.cfg[(venue, i)], m.cfg[(venue, j)]
    if venue != "fluid":
        if not (ci["ok"][k] and cj["ok"][k]):
            return False, "cfg_missing"
        if not held:
            if not (ci["active"][k] and cj["active"][k]) or ci["paused"][k] or cj["paused"][k]:
                return False, "inactive_or_paused"
            if ci["frozen"][k] or cj["frozen"][k]:
                return False, "frozen"
            if not ci["borrowing"][k]:
                return False, "borrowing_disabled"
    if not held and not (np.isfinite(cj["ltv"][k]) and cj["ltv"][k] > 0 and cj["lt"][k] > 0):
        return False, "ltv_zero"
    for key in ((venue, i), (venue, j)):
        if not (np.isfinite(m.P[key[1]][k]) and m.P[key[1]][k] > 0):
            return False, "price_missing"
    if not (np.isfinite(pi["r_borrow"][k]) and np.isfinite(pj["r_obs"][k])):
        return False, "rate_missing"
    return True, ""


def sigma_drift(m: Market, i: str, j: str, k: int, W: int) -> tuple[float, float]:
    """Trailing sigma (90d, min 30) and W-day mean of dln P_i - dln P_j using diffs at days k-W+1..k only."""
    x = m.dl[i] - m.dl[j]
    lo = max(1, k - SIG_WIN + 1)
    seg = x[lo:k + 1]
    seg = seg[np.isfinite(seg)]
    sig = float(seg.std(ddof=0)) if seg.size >= SIG_MIN else np.nan
    segw = x[max(1, k - W + 1):k + 1]
    segw = segw[np.isfinite(segw)]
    drift = float(segw.mean()) if segw.size >= W else np.nan
    return sig, drift


def decide(m: Market, swap: SwapModel, venue: str, i: str, j: str, k: int, scen: str, W: int, gas_pu: np.ndarray,
           L_fixed: float | None = None, self_impact: bool = True, drift_sign: float = 1.0, gas_mult: float = 1.0,
           held: bool = False) -> Decision:
    d = Decision()
    ok, why = feasible_flags(m, venue, i, j, k, held=held)
    if not ok:
        d.why = why
        return d
    sc = COST_SCENARIOS[scen]
    C = sc["capital"]
    cj = m.cfg[(venue, j)]
    ci = m.cfg[(venue, i)]
    LTV, LT, bonus = float(cj["ltv"][k]), float(cj["lt"][k]), float(cj["bonus"][k])
    sig, drift = sigma_drift(m, i, j, k, W)
    if not (np.isfinite(sig) and np.isfinite(drift)):
        d.why = "warmup"
        return d
    sig = max(sig, 1e-6)
    # leverage
    f = SAFETY * LTV
    if L_fixed is None:
        A = math.exp(Z_BUF * sig * math.sqrt(H_BUF))
        L_vol = A / (A - LT) if A > LT else np.inf
        L_ltv = 1.0 / (1.0 - f)
        L_K = (1.0 - f ** (K_MAX + 1)) / (1.0 - f)
        L = min(L_vol, L_ltv, L_K, L_CAP)
    else:
        L = L_fixed
    if L < L_MIN:
        d.why = "leverage_too_low"
        return d
    kr = 1
    while kr < K_MAX and f < 1.0 and (1.0 - f ** (kr + 1)) / (1.0 - f) < L - 1e-9:
        kr += 1
    N = (L - 1.0) * C
    Pi, Pj = m.P[i][k], m.P[j][k]
    D_tok = N / Pi
    X_tok = N / Pj
    pi, pj = m.pn[(venue, i)], m.pn[(venue, j)]
    # capacity: available liquidity, borrow cap, supply cap (new borrows only)
    if not held:
        avail_i = pi["avail"][k]
        if np.isfinite(avail_i) and D_tok > 0.5 * avail_i:
            d.why = "insufficient_liquidity"
            return d
        if venue != "fluid":
            bc = ci["borrow_cap"][k]
            if np.isfinite(bc) and bc > 0 and pi["B"][k] + D_tok > bc:
                d.why = "borrow_cap"
                return d
            scap = cj["supply_cap"][k]
            if np.isfinite(scap) and scap > 0 and pj["S"][k] + L * C / Pj > scap:
                d.why = "supply_cap"
                return d
    # self-impact multipliers (deterministic curve)
    mb = ms = 1.0
    if self_impact:
        ci_curve = m.curve[(venue, i)][k]
        if ci_curve is not None and pi["S"][k] > 0:
            u0 = pi["B"][k] / pi["S"][k]
            u1 = (pi["B"][k] + D_tok) / pi["S"][k]
            if u1 >= 1.0 and not held:
                d.why = "insufficient_liquidity"
                return d
            u1 = min(u1, 0.999)
            r0, r1 = aave_borrow_rate(u0, ci_curve), aave_borrow_rate(u1, ci_curve)
            mb = r1 / r0 if r0 > 0 else 1.0
        cj_curve = m.curve[(venue, j)][k]
        if cj_curve is not None and pj["S"][k] > 0:
            u0 = pj["B"][k] / pj["S"][k]
            u1 = pj["B"][k] / (pj["S"][k] + L * C / Pj)
            s0, s1 = u0 * aave_borrow_rate(u0, cj_curve), u1 * aave_borrow_rate(u1, cj_curve)
            ms = s1 / s0 if s0 > 0 else 1.0
    r_b = float(pi["r_borrow"][k]) * mb
    r_s = float(pj["r_obs"][k]) * ms
    carry = (r_s - r_b) / PPY
    # costs
    c_in, hops_in = swap.cost(i, j, N)
    c_out, hops_out = swap.cost(j, i, N)
    yr = int(m.years[k])
    q = sc["units_q"]
    u = lambda key: units_for(m.uq, key, q, yr)  # noqa: E731
    pre = "spark" if venue == "sparklend" else "aave"
    g_entry = kr * (u(f"{pre}_borrow") + hops_in * u("swap") + u("aave_supply")) + 2 * u("approve")
    g_exit = kr * (u("aave_withdraw") + hops_out * u("swap") + u(f"{pre}_repay")) + 2 * u("approve")
    gpu = gas_pu[k] * gas_mult
    gas_entry, gas_exit = g_entry * gpu, g_exit * gpu
    HF0 = L * LT / (L - 1.0)
    p_breach = 2.0 * (1.0 - norm.cdf(math.log(HF0) / (sig * math.sqrt(H_HOLD))))
    haircut = bonus * p_breach / H_HOLD
    tau = (c_in + c_out) / H_HOLD + (gas_entry + gas_exit) / N / H_HOLD + haircut
    d.feasible = True
    d.signal = carry - drift_sign * drift - tau
    d.carry, d.drift, d.tau, d.L, d.k, d.N = carry, drift, tau, L, kr, N
    d.D_tok, d.X_tok, d.c_in, d.c_out, d.hops_in, d.hops_out = D_tok, X_tok, c_in, c_out, hops_in, hops_out
    d.gas_entry, d.gas_exit, d.haircut, d.sigma, d.mb, d.ms, d.f = gas_entry, gas_exit, haircut, sig, mb, ms, f
    return d


class Position:
    __slots__ = ("venue", "i", "j", "k0", "L", "kr", "C", "X", "D", "Z_prev", "N", "hops_out", "base_units", "days", "cum")

    def __init__(self, venue, i, j, k0, dec: Decision, C: float, Pj: float):
        self.venue, self.i, self.j, self.k0, self.L, self.kr, self.C = venue, i, j, k0, dec.L, dec.k, C
        self.N = dec.N
        self.base_units = C / Pj                        # base capital already in j (counterfactual: supplied unlevered)
        self.X = dec.N * (1.0 - dec.c_in) / Pj           # loop collateral units bought with the borrowed leg
        self.D = dec.D_tok                               # debt units of i
        self.Z_prev = 0.0
        self.hops_out = dec.hops_out
        self.days = 0
        self.cum = 0.0                                   # cumulative loop P&L of this trade incl. all costs (reporting)


class Run:
    __slots__ = ("pnl", "gas", "swapcost", "liq", "entries", "exits", "forced", "pair_days", "trades", "in_pos", "sig_best", "Lhist",
                 "total_pnl", "base_pnl")

    def __init__(self, n):
        self.pnl = np.zeros(n)
        self.gas = np.zeros(n)
        self.swapcost = np.zeros(n)
        self.liq = np.zeros(n)
        self.entries = 0
        self.exits = 0
        self.forced = 0
        self.pair_days = {}
        self.trades = []
        self.in_pos = np.zeros(n, dtype=bool)
        self.sig_best = np.full(n, np.nan)
        self.Lhist = []
        self.total_pnl = np.zeros(n)
        self.base_pnl = np.zeros(n)


def hf_at(m: Market, pos: Position, k: int, h: int, gj: float, gi: float, LT: float) -> tuple[float, float, float]:
    """Health factor at (day k, hour h in 1..24) with linear intra-day accrual; returns (HF, Pj_h, Pi_h) in the venue oracle."""
    aj = 1.0 + (gj - 1.0) * h / 24.0
    ai = 1.0 + (gi - 1.0) * h / 24.0
    Pj_h = m.price_for_hf(pos.venue, pos.j, k, h)
    Pi_h = m.price_for_hf(pos.venue, pos.i, k, h)
    coll = (pos.base_units + pos.X) * aj * Pj_h
    debt = pos.D * ai * Pi_h
    return (coll * LT / debt if debt > 0 else np.inf), Pj_h, Pi_h


def run_strategy(m: Market, venue: str, scen: str, W: int = W_DRIFT, lag: int = 0, self_impact: bool = True,
                 drift_sign: float = 1.0, gas_mult: float = 1.0, pairs: list | None = None, ignore_drift: bool = False,
                 exit_rule: str = "signal", gas_on: bool = True, swap_on: bool = True, liq_on: bool = True,
                 impact_frac: float | None = None) -> Run:
    sc = COST_SCENARIOS[scen]
    C = sc["capital"]
    swap = SwapModel(m.dexq, sc["impact_frac"] if impact_frac is None else impact_frac)
    if not swap_on:
        swap.fee = {k: 0.0 for k in swap.fee}
        swap.impact_frac = 0.0
    gas_pu = m.gas_usd_per_unit(scen) * (1.0 if gas_on else 0.0)
    toks = VENUES[venue]["tokens"]
    if pairs is None:
        pairs = [(i, j) for i in toks for j in toks if i != j]
    n = m.n
    run = Run(n)
    pos: Position | None = None
    pending = None          # (decision, i, j) waiting for lag-1 execution
    pending_exit = False
    for k in range(WARMUP, n - 1):
        gas_today = 0.0
        # ---- 1. carry the open position over (k-1 -> k) was done at the end of the previous iteration ----
        # ---- 2. decisions at block b_k ----
        if pos is not None:
            dd = decide(m, swap, venue, pos.i, pos.j, k, scen, W, gas_pu, L_fixed=pos.L, self_impact=self_impact,
                        drift_sign=drift_sign, gas_mult=gas_mult, held=True)
            if not dd.feasible:
                want_exit = False                      # data gap: hold (the position does not vanish because a row is missing)
            elif exit_rule == "signal":
                want_exit = (dd.signal <= 0.0) if not ignore_drift else (dd.carry - dd.tau <= 0.0)
            else:   # "carry": exit when carry - drift <= 0 (sunk-cost aware, diagnostic)
                want_exit = (dd.carry - drift_sign * dd.drift <= 0.0)
            if lag == 1 and want_exit and not pending_exit:
                pending_exit = True
                want_exit = False
            elif lag == 1 and pending_exit:
                want_exit = True
                pending_exit = False
            if want_exit:
                # unwind at b_k prices: sell collateral to repay D
                Pj, Pi = m.P[pos.j][k], m.P[pos.i][k]
                c_out, _ = swap.cost(pos.j, pos.i, pos.D * Pi)
                sold = pos.D * Pi / (Pj * (1.0 - c_out))
                sold = min(sold, pos.X + pos.base_units)
                run.swapcost[k] += c_out * sold * Pj
                yr = int(m.years[k])
                q = sc["units_q"]
                pre = "spark" if venue == "sparklend" else "aave"
                g_exit = pos.kr * (units_for(m.uq, "aave_withdraw", q, yr) + pos.hops_out * units_for(m.uq, "swap", q, yr)
                                   + units_for(m.uq, f"{pre}_repay", q, yr)) + 2 * units_for(m.uq, "approve", q, yr)
                g_usd = g_exit * gas_pu[k] * gas_mult
                gas_today += g_usd
                Z_now = (pos.X - sold) * Pj                       # residual loop units (can be negative: base capital shortfall)
                run.pnl[k] += Z_now - pos.Z_prev
                pos.cum += Z_now - pos.Z_prev - g_usd
                run.trades.append(dict(venue=venue, i=pos.i, j=pos.j, k0=pos.k0, k1=k, days=k - pos.k0, L=pos.L,
                                       pnl=float(pos.cum), forced=False, exit="signal"))
                run.exits += 1
                pos = None
        if pos is None:
            best = None
            for (i, j) in pairs:
                dd = decide(m, swap, venue, i, j, k, scen, W, gas_pu, self_impact=self_impact, drift_sign=drift_sign, gas_mult=gas_mult)
                if not dd.feasible:
                    continue
                s = dd.signal if not ignore_drift else dd.carry - dd.tau
                if s > 0 and (best is None or s > best[0]):
                    best = (s, i, j, dd)
            run.sig_best[k] = best[0] if best else np.nan
            if lag == 1:
                if pending is not None:
                    # execute yesterday's decision at today's block with today's state (re-derive sizes at today's prices)
                    _, i, j, _ = pending
                    dd = decide(m, swap, venue, i, j, k, scen, W, gas_pu, self_impact=self_impact, drift_sign=drift_sign, gas_mult=gas_mult)
                    pending = None
                    if dd.feasible:
                        best = (dd.signal, i, j, dd)
                    else:
                        best = None
                else:
                    pending = best
                    best = None
            if best is not None:
                s, i, j, dd = best
                pos = Position(venue, i, j, k, dd, C, m.P[j][k])
                run.swapcost[k] += dd.c_in * dd.N
                gas_today += dd.gas_entry
                run.entries += 1
                run.Lhist.append(dd.L)
                Z_now = pos.X * m.P[j][k] - pos.D * m.P[i][k]        # = -c_in * N
                run.pnl[k] += Z_now - 0.0
                pos.Z_prev = Z_now
                pos.cum = Z_now - dd.gas_entry
        run.gas[k] += gas_today
        run.pnl[k] -= gas_today
        # ---- 3. carry the position over (k -> k+1): accrual, hourly HF, marks at b_{k+1} ----
        if pos is not None:
            run.in_pos[k] = True
            run.pair_days[(pos.i, pos.j)] = run.pair_days.get((pos.i, pos.j), 0) + 1
            key_j, key_i = (venue, pos.j), (venue, pos.i)
            sj0, sj1 = m.sidx[key_j][k], m.sidx[key_j][k + 1]
            vi0, vi1 = m.vdebt[key_i][k], m.vdebt[key_i][k + 1]
            gj = sj1 / sj0 if np.isfinite(sj0) and np.isfinite(sj1) and sj0 > 0 else 1.0
            gi = vi1 / vi0 if np.isfinite(vi0) and np.isfinite(vi1) and vi0 > 0 else 1.0
            # self-impact grading with the day's curve/state
            if self_impact:
                pi, pj = m.pn[key_i], m.pn[key_j]
                ci_curve = m.curve[key_i][k]
                cj_curve = m.curve[key_j][k]
                if ci_curve is not None and pi["S"][k] > 0:
                    u0 = pi["B"][k] / pi["S"][k]
                    u1 = min((pi["B"][k] + pos.D) / pi["S"][k], 0.999)
                    r0, r1 = aave_borrow_rate(u0, ci_curve), aave_borrow_rate(u1, ci_curve)
                    if r0 > 0:
                        gi = 1.0 + (gi - 1.0) * r1 / r0
                if cj_curve is not None and pj["S"][k] > 0:
                    u0 = pj["B"][k] / pj["S"][k]
                    u1 = pj["B"][k] / (pj["S"][k] + pos.X + pos.base_units)
                    s0, s1 = u0 * aave_borrow_rate(u0, cj_curve), u1 * aave_borrow_rate(u1, cj_curve)
                    if s0 > 0:
                        gj = 1.0 + (gj - 1.0) * s1 / s0
            LT = float(m.cfg[(pos.venue, pos.j)]["lt"][k])
            bonus = float(m.cfg[(pos.venue, pos.j)]["bonus"][k])
            breached = False
            if liq_on:
                for h in range(1, 25):
                    HF, Pj_h, Pi_h = hf_at(m, pos, k, h, gj, gi, LT)
                    if HF < 1.0:
                        breached = True
                        cf = 1.0 if HF < CLOSE_FACTOR_HF else 0.5
                        aj = 1.0 + (gj - 1.0) * h / 24.0
                        ai = 1.0 + (gi - 1.0) * h / 24.0
                        Pj_m = m.price(pos.j, k, h)     # market marks (Aave oracle) for P&L
                        Pi_m = m.price(pos.i, k, h)
                        D_h = pos.D * ai
                        X_h = pos.X * aj
                        base_h = pos.base_units * aj
                        repaid = cf * D_h
                        seized = repaid * Pi_h * (1.0 + bonus) / Pj_h        # collateral taken, in the venue oracle's prices
                        liq_loss = repaid * Pi_h * bonus
                        run.liq[k + 1] += liq_loss * (Pj_m / Pj_h)
                        D_rem = D_h - repaid
                        coll_rem = X_h + base_h - seized
                        c_out, _ = swap.cost(pos.j, pos.i, D_rem * Pi_m) if D_rem > 0 else (0.0, 0)
                        sold = D_rem * Pi_m / (Pj_m * (1.0 - c_out)) if D_rem > 0 else 0.0
                        sold = min(sold, max(coll_rem, 0.0))
                        run.swapcost[k + 1] += c_out * sold * Pj_m
                        coll_left = max(coll_rem - sold, 0.0)          # non-recourse: the borrower cannot lose more than all collateral
                        # residual loop units relative to the base counterfactual, accrued to the 23:00 mark
                        rest = (1.0 + (gj - 1.0)) / aj
                        Z_now = (coll_left - base_h) * rest * m.P[pos.j][k + 1]
                        yr = int(m.years[k])
                        q = sc["units_q"]
                        pre = "spark" if venue == "sparklend" else "aave"
                        g_exit = pos.kr * (units_for(m.uq, "aave_withdraw", q, yr) + pos.hops_out * units_for(m.uq, "swap", q, yr)
                                           + units_for(m.uq, f"{pre}_repay", q, yr)) + 2 * units_for(m.uq, "approve", q, yr)
                        g_usd = g_exit * gas_pu[k] * gas_mult
                        run.gas[k + 1] += g_usd
                        run.pnl[k + 1] += Z_now - pos.Z_prev - g_usd
                        run.base_pnl[k + 1] += pos.base_units * (gj * m.P[pos.j][k + 1] - m.P[pos.j][k])
                        pos.cum += Z_now - pos.Z_prev - g_usd
                        run.trades.append(dict(venue=venue, i=pos.i, j=pos.j, k0=pos.k0, k1=k + 1, days=k + 1 - pos.k0, L=pos.L,
                                               pnl=float(pos.cum), forced=True, exit=f"liquidation_h{h}_HF{HF:.3f}_cf{cf}"))
                        run.forced += 1
                        run.exits += 1
                        pos = None
                        break
            if not breached and pos is not None:
                run.base_pnl[k + 1] += pos.base_units * (gj * m.P[pos.j][k + 1] - m.P[pos.j][k])
                pos.X *= gj
                pos.D *= gi
                pos.base_units *= gj
                Z_now = pos.X * m.P[pos.j][k + 1] - pos.D * m.P[pos.i][k + 1]
                run.pnl[k + 1] += Z_now - pos.Z_prev
                pos.cum += Z_now - pos.Z_prev
                pos.Z_prev = Z_now
                pos.days += 1
    # open position at the end: mark-to-market only (no forced close; disclosed)
    run.total_pnl = run.pnl + run.base_pnl
    return run


# --------------------------------------------------------------------------- statistics (COPIED: confirmed rotation script)
def sharpe_pf(r: np.ndarray):
    if r.size < 2:
        return np.nan, np.nan, np.nan
    mm, sd = float(r.mean()), float(r.std(ddof=0))
    sh = mm / sd * np.sqrt(PPY) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, mm * PPY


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
        log(f"  {label:58s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  "
            f"ann ${ann:+10.0f}  total ${r.sum():+10.0f}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def by_year(idx: pd.DatetimeIndex, r: np.ndarray, extra: dict | None = None) -> dict:
    yr = idx.year.to_numpy()
    out = {}
    for y in sorted(set(yr.tolist())):
        i = yr == y
        sh, pf, ann = sharpe_pf(r[i])
        row = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()))
        if extra:
            for kx, v in extra.items():
                row[kx] = float(v[i].sum()) if v.dtype != bool else int(v[i].sum())
        out[int(y)] = row
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, L: int = BOOT_L) -> dict:
    yb = by_year(idx, r)
    yr = idx.year.to_numpy()
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = yr != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(best_year=int(best), days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
                gate4_after_drop=gate4(sl, pl))


def full_stats(idx: pd.DatetimeIndex, r: np.ndarray, label: str, run: Run | None = None, quiet: bool = False) -> dict:
    S = summarise(r, label, quiet=quiet)
    extra = dict(gas=run.gas[WARMUP:], swap=run.swapcost[WARMUP:], liq=run.liq[WARMUP:], in_pos=run.in_pos[WARMUP:]) if run is not None else None
    S["by_year"] = by_year(idx, r, extra)
    S["fluke"] = fluke_check(idx, r)
    S["boot_L_sens"] = {}
    for L in BOOT_L_SENS:
        sl, shh, pl, ph = block_bootstrap(r, L)
        S["boot_L_sens"][L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph], gate4=gate4(sl, pl))
    S["clears"] = bool(S["gate4"] and S["fluke"]["gate4_after_drop"])
    if run is not None:
        S["entries"], S["exits"], S["forced"] = run.entries, run.exits, run.forced
        S["days_in_position"] = int(run.in_pos.sum())
        S["total_gas_usd"], S["total_swap_usd"], S["total_liq_penalty_usd"] = float(run.gas.sum()), float(run.swapcost.sum()), float(run.liq.sum())
        S["pair_days"] = {f"borrow_{i}/supply_{j}": int(v) for (i, j), v in sorted(run.pair_days.items(), key=lambda x: -x[1])}
        S["mean_L"] = float(np.mean(run.Lhist)) if run.Lhist else np.nan
        S["trades"] = run.trades
    if not quiet:
        f = S["fluke"]
        log("    OOS by year: " + "; ".join(f"{y}: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f} ${v['total_pnl_usd']:+,.0f}"
                                            + (f" (pos {v['in_pos']}d, gas ${v['gas']:.0f}, swap ${v['swap']:.0f}, liq ${v['liq']:.0f})" if 'in_pos' in v else "")
                                            for y, v in S["by_year"].items()))
        log(f"    fluke (drop best year {f['best_year']}): Sh {f['sharpe']:+.3f} CI[{f['sharpe_ci'][0]:+.3f},{f['sharpe_ci'][1]:+.3f}]  "
            f"PF {f['pf']:.3f} CI[{f['pf_ci'][0]:.3f},{f['pf_ci'][1]:.3f}] -> {'PASS' if f['gate4_after_drop'] else 'FAIL'};  "
            + "  ".join(f"L={L}: {'PASS' if v['gate4'] else 'FAIL'}" for L, v in S["boot_L_sens"].items()))
        if run is not None:
            log(f"    entries {run.entries}  exits {run.exits}  forced-deleverage {run.forced}  days in position {int(run.in_pos.sum())}"
                f"  mean L {S['mean_L']:.2f}  gas ${run.gas.sum():,.0f}  swap ${run.swapcost.sum():,.0f}  liq penalty ${run.liq.sum():,.0f}")
            top = list(S["pair_days"].items())[:6]
            log("    pair-days: " + ", ".join(f"{k}={v}" for k, v in top))
    return S


# --------------------------------------------------------------------------- UIP regression (paper eq. 18 replication)
def uip_regressions(m: Market, venue: str) -> dict:
    import statsmodels.api as sm
    toks = VENUES[venue]["tokens"]
    out = {}
    for i in toks:
        for j in toks:
            if i == j:
                continue
            pi, pj = m.panel[(venue, i)], m.panel[(venue, j)]
            x = ((pj["r_obs"].to_numpy(dtype=float) - pi["r_borrow"].to_numpy(dtype=float)) / PPY)[:-1]
            y = (np.log(m.P[i][1:] / m.P[i][:-1]) - np.log(m.P[j][1:] / m.P[j][:-1]))
            ok = np.isfinite(x) & np.isfinite(y) & pi["ok"].to_numpy()[:-1] & pj["ok"].to_numpy()[:-1]
            if ok.sum() < 100:
                continue
            X = sm.add_constant(x[ok])
            res = sm.OLS(y[ok], X).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
            a, b = res.params
            sa, sb = res.bse
            # weak form: beta = 1 ; strict: alpha = 0 & beta = 1 (Wald)
            t_b1 = (b - 1.0) / sb
            wald = res.wald_test((np.array([[1.0, 0.0], [0.0, 1.0]]), np.array([0.0, 1.0])), scalar=True)
            out[f"borrow_{i}/supply_{j}"] = dict(n=int(ok.sum()), alpha=float(a), beta=float(b), se_alpha=float(sa), se_beta=float(sb),
                                                 t_beta_eq_1=float(t_b1), p_beta_eq_1=float(2 * (1 - norm.cdf(abs(t_b1)))),
                                                 wald_strict_p=float(wald.pvalue), mean_carry_pa=float(np.nanmean(x[ok]) * PPY),
                                                 mean_dlog_pa=float(np.nanmean(y[ok]) * PPY))
    return out


# --------------------------------------------------------------------------- main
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
    return o


def main(args):
    global BOOT_B
    if args.quick:
        BOOT_B = 500
    t_start = time.time()
    log("=" * 100)
    log("Within-Protocol Cross-Asset UIP Carry Loop -- Aave v3 Ethereum (borrow side), Spark / Fluid replications")
    log(f"run started {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M:%S} UTC   argv={sys.argv[1:]}")
    log(f"PRE-REGISTERED: W_DRIFT={W_DRIFT} (variants {W_DRIFT_VARIANTS})  SIG_WIN={SIG_WIN}/min{SIG_MIN}  H_HOLD={H_HOLD:.0f}  Z_BUF={Z_BUF}  H_BUF={H_BUF:.0f}"
        f"  SAFETY={SAFETY}  K_MAX={K_MAX}  L_CAP={L_CAP}  WARMUP={WARMUP}d  BOOT_L={BOOT_L}  BOOT_B={BOOT_B}  SEED={SEED}"
        f"  headline = venue {HEADLINE_VENUE} / W {W_DRIFT} / scenario {HEADLINE_SCENARIO}  decision at the 23:00 UTC block, execute same block (lag-1 variant reported)")
    log("=" * 100)
    grid = load_grid()
    log(f"\n[1] Grid: {len(grid)} days {grid.index[0]:%Y-%m-%d} .. {grid.index[-1]:%Y-%m-%d}; blocks {grid['block'].iloc[0]} .. {grid['block'].iloc[-1]}")
    panel = load_panel(grid)
    for key, d in panel.items():
        log(f"  panel {key[0]:10s} {key[1]:5s}: ok days {int(d['ok'].sum())}  r_borrow>0 {int((d['r_borrow'] > 0).sum())}  "
            f"mean r_supply {np.nanmean(d['r_obs'][d['ok']]) * 100:.2f}%  mean r_borrow {np.nanmean(d['r_borrow'][d['ok']]) * 100:.2f}%")

    log("\n[2] Fetch stage (all cached under data/defi_uip_loop; on-chain via mevblocker archive)")
    if args.stage in ("fetch", "all"):
        cfg = fetch_reserve_config(grid)
        vd = fetch_vdebt(grid)
        sorc = fetch_spark_oracle(grid)
        br = fetch_borrow_repay_units(grid)
        dexq = fetch_dex_constants(grid)
        orc = fetch_oracle_hourly(grid)
    else:
        cfg = pd.read_csv(CFG_CSV)
        vd = pd.read_csv(VDEBT_CSV)
        sorc = pd.read_csv(SPARK_ORACLE_CSV)
        br = pd.read_csv(BR_UNITS_CSV)
        dexq = dict(dex=json.loads(DEX_JSON.read_text()), quoter=json.loads(QUOTER_JSON.read_text()))
        orc = pd.read_csv(ORACLE_CSV)
    if args.stage == "fetch":
        log("fetch stage complete")
        LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
        return
    uq = gas_unit_quantiles(br)
    log("  gas units (successful receipts only):")
    for key, d in uq.items():
        by = d.get("by_year", {})
        log(f"    {key:14s} pooled n={d['n']:4d} p25 {d['p25']:8.0f} p50 {d['p50']:8.0f} p75 {d['p75']:8.0f} | by year (n,p50): "
            + ", ".join(f"{y}=({v['n']},{v['p50']:.0f})" for y, v in by.items()) + f"  [{d.get('source', '')}{' ' + d['fallback'] if 'fallback' in d else ''}]")
    log(f"  DEX: fee() read at block {dexq['dex']['block']} ({dexq['dex']['block_time_utc']}): "
        + ", ".join(f"{k}={v['fee_frac'] * 1e4:.1f}bp" for k, v in dexq["dex"]["pools"].items())
        + "; PSM tin/tout by block: " + json.dumps(dexq["dex"]["psm"]))
    log(f"  QuoterV2 single-pool impact (bps vs $1k) at block {dexq['quoter']['block']} (ETH ${dexq['quoter']['eth_usd']:.0f}): sizes {QUOTE_SIZES}")
    for r, v in dexq["quoter"]["routes"].items():
        log(f"    {r:12s} " + " ".join(f"{x:7.2f}" if x is not None else "    nan" for x in v["impact_bps"]))
    m = Market(grid, panel, cfg, vd, orc, sorc, dexq, uq)

    log("\n[3] Reserve configuration read from chain every day (LTV / LT / bonus / caps)")
    for key, c in m.cfg.items():
        if key[0] == "fluid":
            continue
        ok = c["ok"]
        ltv = c["ltv"][ok]
        log(f"  {key[0]:10s} {key[1]:5s}: ok {int(ok.sum())}d  LTV range [{np.nanmin(ltv):.3f},{np.nanmax(ltv):.3f}]  LT range [{np.nanmin(c['lt'][ok]):.3f},{np.nanmax(c['lt'][ok]):.3f}]"
            f"  bonus [{np.nanmin(c['bonus'][ok]):.3f},{np.nanmax(c['bonus'][ok]):.3f}]  days LTV=0: {int((ltv == 0).sum())}  frozen days {int(c['frozen'][ok].sum())}  borrowing-disabled days {int((~c['borrowing'][ok]).sum())}")
    log("  Fluid: NO on-chain collateral config in our data -> Aave USDC LTV/LT/bonus ASSUMED for the Fluid replication (disclosed)")

    log("\n[4] Prices: Aave oracle hourly (the protocol's own liquidation price), 4 tokens")
    for t in TOKEN:
        p = m.P[t]
        log(f"  {t:5s}: h0 series n={int(np.isfinite(p).sum())}  first {p[0]:.4f} last {p[-1]:.4f} min {np.nanmin(p):.4f} max {np.nanmax(p):.4f}"
            f"  hourly min {np.nanmin(m.PH[t]):.4f} (day {m.dates[int(np.nanargmin(np.nanmin(m.PH[t], axis=1)))]:%Y-%m-%d})")
    # cross-checks against Binance (bug check G)
    eth = pd.read_csv(ETH_1H, usecols=["open_time_ms", "open"])
    eth["t"] = pd.to_datetime(eth["open_time_ms"], unit="ms", utc=True)
    eth = eth.set_index("t")["open"].astype(float)
    eb = eth[eth.index.hour == 23]
    eb.index = eb.index.normalize()
    eb = eb.reindex(m.dates)
    okb = np.isfinite(eb.to_numpy()) & np.isfinite(m.P["WETH"])
    rel = (m.P["WETH"][okb] / eb.to_numpy()[okb] - 1) * 1e4
    log(f"  cross-check WETH oracle vs Binance ETHUSDT 23:00 open: n={int(okb.sum())}  median diff {np.median(rel):+.1f}bp  p95 |diff| {np.percentile(np.abs(rel), 95):.1f}bp"
        f"  corr of daily log returns {np.corrcoef(np.diff(np.log(m.P['WETH'][okb])), np.diff(np.log(eb.to_numpy()[okb])))[0, 1]:.4f}")
    us = pd.read_csv(USDC_1H, usecols=["open_time_ms", "open"])
    us["t"] = pd.to_datetime(us["open_time_ms"], unit="ms", utc=True)
    us = us.set_index("t")["open"].astype(float)
    ub = us[us.index.hour == 23]
    ub.index = ub.index.normalize()
    ub = ub.reindex(m.dates).to_numpy()
    oku = np.isfinite(ub) & np.isfinite(m.P["USDC"]) & np.isfinite(m.P["USDT"])
    relu = (m.P["USDC"][oku] / m.P["USDT"][oku] / ub[oku] - 1) * 1e4
    log(f"  cross-check oracle USDC/USDT vs Binance USDCUSDT 23:00 open: n={int(oku.sum())} (Binance series has a hole 2022-09-26..2023-03-11)  median diff {np.median(relu):+.2f}bp  p95 |diff| {np.percentile(np.abs(relu), 95):.2f}bp")
    sp_ok = np.isfinite(m.spark_P["WETH"]) & np.isfinite(m.P["WETH"])
    log(f"  Spark oracle: stables fixed at 1.0 on {int(np.sum((m.spark_P['USDT'] == 1.0) & (m.spark_P['DAI'] == 1.0)))} days; WETH vs Aave oracle median |diff| "
        f"{np.median(np.abs(m.spark_P['WETH'][sp_ok] / m.P['WETH'][sp_ok] - 1)) * 1e4:.2f}bp")

    log("\n[5] Realised accrual indices vs quoted rates (bug check B: alignment / off-by-one)")
    for key in [("aave_v3", t) for t in VENUES["aave_v3"]["tokens"]]:
        si = m.sidx[key]
        vi = m.vdebt[key]
        r_s = m.panel[key]["r_obs"].to_numpy(dtype=float)
        r_b = m.panel[key]["r_borrow"].to_numpy(dtype=float)
        gs = si[1:] / si[:-1] - 1
        gb = vi[1:] / vi[:-1] - 1
        okk = np.isfinite(gs) & np.isfinite(gb) & (si[:-1] > 0) & (vi[:-1] > 0) & np.isfinite(r_s[:-1]) & (r_s[:-1] > 0)
        # forward alignment: r(k) vs idx(k+1)/idx(k); backward (wrong) alignment: r(k) vs idx(k)/idx(k-1)
        c_fwd = np.corrcoef(r_s[:-1][okk] / PPY, gs[okk])[0, 1]
        c_bwd = np.corrcoef(r_s[1:][okk], gs[okk])[0, 1]
        log(f"  {key[1]:5s}: supply idx growth vs r_obs/365 -> corr fwd {c_fwd:.3f} / bwd {c_bwd:.3f}, mean ratio {np.mean(gs[okk]) / np.mean(r_s[:-1][okk] / PPY):.3f};"
            f"  borrow: corr fwd {np.corrcoef(r_b[:-1][okk] / PPY, gb[okk])[0, 1]:.3f}, mean ratio {np.mean(gb[okk]) / np.mean(r_b[:-1][okk] / PPY):.3f};"
            f"  idx monotone: supply {bool(np.all(np.diff(si[np.isfinite(si) & (si > 0)]) >= -1e-12))} debt {bool(np.all(np.diff(vi[np.isfinite(vi) & (vi > 0)]) >= -1e-12))}")

    log("\n[6] Raw pair economics (Aave v3, full span, unlevered spread; the honest prior)")
    for i in VENUES["aave_v3"]["tokens"]:
        for j in VENUES["aave_v3"]["tokens"]:
            if i == j:
                continue
            pi, pj = m.panel[("aave_v3", i)], m.panel[("aave_v3", j)]
            okp = pi["ok"].to_numpy() & pj["ok"].to_numpy()
            sp = (pj["r_obs"].to_numpy(dtype=float) - pi["r_borrow"].to_numpy(dtype=float))[okp]
            dl = (m.dl[i] - m.dl[j])[okp]
            log(f"  borrow {i:4s} / supply {j:4s}: days {int(okp.sum())}  spread mean {np.nanmean(sp) * 100:+.2f}% pa  pos {np.mean(sp > 0) * 100:5.1f}%  max {np.nanmax(sp) * 100:+.1f}%"
                f"  | realised dln(Pi/Pj) mean {np.nanmean(dl) * PPY * 100:+.1f}% pa  sd {np.nanstd(dl) * 100:.3f}%/d")

    log("\n[7] Paper eq. 18 UIP regressions on this panel (HAC lags 5): y = dln(P_i/P_j)(t->t+1), x = (r_j - r_i)/365 at t")
    uip = uip_regressions(m, "aave_v3")
    for pr, v in uip.items():
        log(f"  {pr:24s} n={v['n']:4d}  alpha {v['alpha'] * PPY * 100:+.2f}%pa  beta {v['beta']:+8.2f} (se {v['se_beta']:.2f})  p(beta=1) {v['p_beta_eq_1']:.3f}  Wald strict p {v['wald_strict_p']:.3f}"
            f"  mean carry {v['mean_carry_pa'] * 100:+.2f}%pa  mean dlog {v['mean_dlog_pa'] * 100:+.1f}%pa")

    idx = m.dates[WARMUP:]
    results = dict(pre_registered=dict(W_DRIFT=W_DRIFT, SIG_WIN=SIG_WIN, SIG_MIN=SIG_MIN, H_HOLD=H_HOLD, Z_BUF=Z_BUF, H_BUF=H_BUF, SAFETY=SAFETY,
                                       K_MAX=K_MAX, L_CAP=L_CAP, WARMUP=WARMUP, headline_venue=HEADLINE_VENUE, headline_scenario=HEADLINE_SCENARIO,
                                       cost_scenarios=COST_SCENARIOS, boot=dict(B=BOOT_B, L=BOOT_L, seed=SEED)),
                   gas_units=uq, dex=dexq["dex"], quoter=dexq["quoter"], uip_regressions=uip, runs={})

    log("\n[8] HEADLINE ARM: Aave v3, 12 ordered pairs, W=30 -- three cost scenarios (loop increment over unlevered supply of j, USD/day)")
    runs = {}
    for scen in ("optimistic", "typical", "pessimistic"):
        run = run_strategy(m, "aave_v3", scen)
        runs[scen] = run
        r = run.pnl[WARMUP:]
        S = full_stats(idx, r, f"aave_v3 W=30 {scen} (C=${COST_SCENARIOS[scen]['capital']:,.0f})", run)
        results["runs"][f"aave_v3_W30_{scen}"] = S
    head = results["runs"][f"aave_v3_W30_{HEADLINE_SCENARIO}"]
    log("  diagnostic: TOTAL position of a USD investor (loop increment + base capital's own yield and price exposure in j; no base conversion cost):")
    results["runs"]["aave_v3_W30_typical_TOTAL_position_diag"] = summarise(runs["typical"].total_pnl[WARMUP:], "typical TOTAL position (diag, incl. base ETH beta when j=WETH)")
    log(f"\n  >>> HEADLINE (aave_v3, W=30, {HEADLINE_SCENARIO}): Sharpe {head['sharpe']:+.3f} CI[{head['sharpe_ci'][0]:+.3f},{head['sharpe_ci'][1]:+.3f}]"
        f"  PF {head['pf']:.3f} CI[{head['pf_ci'][0]:.3f},{head['pf_ci'][1]:.3f}]  gate4 {'PASS' if head['gate4'] else 'FAIL'}  fluke {'PASS' if head['fluke']['gate4_after_drop'] else 'FAIL'}"
        f"  -> clears_bar = {head['clears']}")
    # trade list of the headline
    tr = runs[HEADLINE_SCENARIO].trades
    log(f"  headline trades ({len(tr)}):")
    for t in tr[:60]:
        log(f"    {m.dates[t['k0']]:%Y-%m-%d} -> {m.dates[t['k1']]:%Y-%m-%d} ({t['days']:3d}d) borrow {t['i']:4s}/supply {t['j']:4s} L={t['L']:.2f}  pnl ${t['pnl']:+9.0f}  {t['exit']}")
    if len(tr) > 60:
        log(f"    ... {len(tr) - 60} more")

    log("\n[9] Pre-declared robustness variants (typical scenario unless stated)")

    def variant(label, key, **kw):
        venue = kw.pop("venue", "aave_v3")
        scen = kw.pop("scen", "typical")
        run = run_strategy(m, venue, scen, **kw)
        S = full_stats(idx, run.pnl[WARMUP:], label, run)
        results["runs"][key] = S
        return run, S

    variant("W=60 drift window", "aave_v3_W60_typical", W=60)
    variant("W=90 drift window", "aave_v3_W90_typical", W=90)
    variant("lag-1 execution (decide at t, execute at t+1)", "aave_v3_W30_typical_lag1", lag=1)
    variant("gas x3", "aave_v3_W30_typical_gas3", gas_mult=3.0)
    variant("no utilisation self-impact", "aave_v3_W30_typical_noselfimpact", self_impact=False)
    variant("fixed capital $250k, optimistic costs", "aave_v3_W30_typical_optcost", impact_frac=0.25)
    log("  sub-universes (diagnostic; NOT the pre-registered arm):")
    stables = ["USDC", "USDT", "DAI"]
    variant("stable-stable pairs only", "aave_v3_W30_typical_stables", pairs=[(i, j) for i in stables for j in stables if i != j])
    variant("WETH pairs only (borrow WETH or supply WETH)", "aave_v3_W30_typical_weth", pairs=[(i, j) for i in TOKEN for j in TOKEN if i != j and "WETH" in (i, j)])
    variant("borrow-WETH pairs only (levered short ETH)", "aave_v3_W30_typical_borrow_weth", pairs=[("WETH", j) for j in stables])
    variant("supply-WETH pairs only (levered long ETH)", "aave_v3_W30_typical_supply_weth", pairs=[(i, "WETH") for i in stables])
    log("  mechanism diagnostics:")
    variant("carry-only signal (drift term ignored)", "aave_v3_W30_typical_ignore_drift", ignore_drift=True)
    variant("LITERAL brief sign (Signal = carry + drift_i_minus_j - tau; sign-error diagnostic)", "aave_v3_W30_typical_literal_sign", drift_sign=-1.0)
    variant("exit rule: carry - drift <= 0 (sunk-cost aware)", "aave_v3_W30_typical_exit_carry", exit_rule="carry")
    variant("no liquidation model (assumed away; diagnostic of bug-class (d))", "aave_v3_W30_typical_noliq", liq_on=False)
    variant("cost-free (diagnostic only, never a headline)", "aave_v3_W30_typical_costfree", gas_on=False, swap_on=False)

    log("\n[10] Independent venue replications (same rule, same costs)")
    for scen in ("typical",):
        variant(f"SparkLend (DAI, USDT, WETH; only WETH is collateral on-chain) {scen}", f"sparklend_W30_{scen}", venue="sparklend", scen=scen)
        variant(f"Fluid (USDC, USDT; Aave-USDC collateral params ASSUMED) {scen}", f"fluid_W30_{scen}", venue="fluid", scen=scen)

    log("\n[11] Signal / feasibility diagnostics (typical)")
    sb = runs["typical"].sig_best[WARMUP:]
    log(f"  days with any Signal>0: {int(np.isfinite(sb).sum())} / {sb.size}; median best signal when >0: {np.nanmedian(sb) * PPY * 100 if np.isfinite(sb).any() else float('nan'):+.2f}% pa")
    # per-pair signal component summary at typical
    swap = SwapModel(m.dexq, COST_SCENARIOS["typical"]["impact_frac"])
    gpu = m.gas_usd_per_unit("typical")
    comp = {}
    why = {}
    for i in TOKEN:
        for j in TOKEN:
            if i == j:
                continue
            cs, ds, ts, Ls, ss = [], [], [], [], []
            for k in range(WARMUP, m.n - 1):
                dd = decide(m, swap, "aave_v3", i, j, k, "typical", W_DRIFT, gpu)
                if dd.feasible:
                    cs.append(dd.carry); ds.append(dd.drift); ts.append(dd.tau); Ls.append(dd.L); ss.append(dd.signal)
                else:
                    why[(i, j, dd.why)] = why.get((i, j, dd.why), 0) + 1
            if cs:
                cs, ds, ts, ss = map(np.array, (cs, ds, ts, ss))
                comp[f"borrow_{i}/supply_{j}"] = dict(feasible_days=len(cs), carry_pa=float(cs.mean() * PPY), drift_pa=float(ds.mean() * PPY), tau_pa=float(ts.mean() * PPY),
                                                     signal_pos_days=int((ss > 0).sum()), mean_L=float(np.mean(Ls)))
                log(f"  borrow {i:4s}/supply {j:4s}: feasible {len(cs):4d}d  mean carry {cs.mean() * PPY * 100:+.2f}%  mean drift(i-j) {ds.mean() * PPY * 100:+.1f}%  mean tau {ts.mean() * PPY * 100:.2f}%"
                    f"  signal>0 on {int((ss > 0).sum()):4d}d  mean L {np.mean(Ls):.2f}")
    results["signal_components_typical"] = comp
    results["infeasible_reasons_typical"] = {f"{i}/{j}:{w}": n for (i, j, w), n in why.items()}
    log("  infeasible-day reasons (top): " + ", ".join(f"{i}/{j}:{w}={n}" for (i, j, w), n in sorted(why.items(), key=lambda x: -x[1])[:10]))

    log("\n[12] Bug-class checks")
    # A. look-ahead / peek: shift ALL prices forward by one day (so the drift at t contains t+1) and confirm the result changes;
    #    synthetic injection: multiply P_WETH on day k+1 by 1.5 and confirm every decision at <= k is unchanged.
    run0 = runs["typical"]
    P_save = {t: m.P[t].copy() for t in TOKEN}
    dl_save = {t: m.dl[t].copy() for t in TOKEN}
    kinj = WARMUP + 400
    m.P["WETH"] = P_save["WETH"].copy()
    m.P["WETH"][kinj + 1:] *= 1.5
    m.dl["WETH"] = np.diff(np.log(m.P["WETH"]), prepend=np.nan)
    sw = SwapModel(m.dexq, 0.5)
    same = True
    for k in range(WARMUP, kinj + 1):
        for (i, j) in [("WETH", "USDC"), ("USDC", "WETH"), ("USDT", "USDC")]:
            a = decide(m, sw, "aave_v3", i, j, k, "typical", W_DRIFT, gpu)
            m.P["WETH"], m.dl["WETH"] = P_save["WETH"], dl_save["WETH"]
            b = decide(m, sw, "aave_v3", i, j, k, "typical", W_DRIFT, gpu)
            m.P["WETH"] = P_save["WETH"].copy(); m.P["WETH"][kinj + 1:] *= 1.5; m.dl["WETH"] = np.diff(np.log(m.P["WETH"]), prepend=np.nan)
            if a.feasible != b.feasible or (a.feasible and abs(a.signal - b.signal) > 1e-15):
                same = False
    m.P, m.dl = P_save, dl_save
    log(f"  A. synthetic +50% ETH shock injected at day {kinj + 1}: all decisions at days <= {kinj} unchanged -> {'PASS' if same else 'FAIL'}")
    m.dl = {t: np.roll(dl_save[t], -1) for t in TOKEN}
    for t in TOKEN:
        m.dl[t][-1] = np.nan
    run_peek = run_strategy(m, "aave_v3", "typical")
    m.dl = dl_save
    log(f"  A. peek variant (drift window shifted one day INTO the future): total ${run_peek.pnl[WARMUP:].sum():+,.0f} vs causal ${run0.pnl[WARMUP:].sum():+,.0f}"
        f"  (different -> {'yes, the causal run does not already contain the peek' if abs(run_peek.pnl.sum() - run0.pnl.sum()) > 1e-6 else 'IDENTICAL -- suspicious'})")
    results["bug_checks"] = dict(A_injection_pass=same, A_peek_total=float(run_peek.pnl[WARMUP:].sum()), A_causal_total=float(run0.pnl[WARMUP:].sum()))
    # B. off-by-one: reported in [5] (forward alignment corr > backward)
    # C. cost signs
    cf = results["runs"]["aave_v3_W30_typical_costfree"]["total_pnl_usd"]
    ty = head["total_pnl_usd"]
    log(f"  C. cost sign: cost-free total ${cf:+,.0f} >= with-cost total ${ty:+,.0f} -> {'PASS' if cf >= ty - 1e-6 else 'FAIL'};"
        f"  gas {np.all(run0.gas >= 0)} swap {np.all(run0.swapcost >= 0)} liq {np.all(run0.liq >= 0)} all charged as >= 0 amounts")
    # C'. drift sign convention: realised loop P&L per day should be POSITIVELY related to (carry - drift_i_minus_j); check on the
    #     headline run's in-position days using the day-ahead realised dln(P_i/P_j) (no decision uses it)
    # C'. drift sign convention, checked mechanically: a position borrow=WETH / supply=USDC must LOSE when ETH rises.
    k_chk = WARMUP + 200
    swp = SwapModel(m.dexq, 0.5)
    dchk = decide(m, swp, "aave_v3", "WETH", "USDC", k_chk, "typical", W_DRIFT, gpu, L_fixed=2.0)
    if dchk.feasible:
        pchk = Position("aave_v3", "WETH", "USDC", k_chk, dchk, 250_000.0, m.P["USDC"][k_chk])
        z0 = pchk.X * m.P["USDC"][k_chk] - pchk.D * m.P["WETH"][k_chk]
        z_up = pchk.X * m.P["USDC"][k_chk] - pchk.D * m.P["WETH"][k_chk] * 1.10
        log(f"  C'. sign: borrow-WETH/supply-USDC loop, ETH +10% -> loop equity {z0:+,.0f} -> {z_up:+,.0f} ({'LOSS, correct' if z_up < z0 else 'GAIN -- WRONG'});"
            f" drift term for that pair at day {k_chk} = mean dln(P_WETH) - dln(P_USDC) = {dchk.drift * PPY * 100:+.1f}% pa, entered as a COST in Signal")
    log(f"  C'. literal-brief-sign variant total ${results['runs']['aave_v3_W30_typical_literal_sign']['total_pnl_usd']:+,.0f} vs consistent-sign ${ty:+,.0f}")
    # D. liquidation realism
    forced = [t for t in run0.trades if t["forced"]]
    log(f"  D. forced deleverages in headline: {len(forced)}; liquidation penalties charged ${run0.liq.sum():,.0f};"
        f" no-liquidation-model total ${results['runs']['aave_v3_W30_typical_noliq']['total_pnl_usd']:+,.0f} vs with ${ty:+,.0f}")
    for t in forced[:10]:
        log(f"     {m.dates[t['k0']]:%Y-%m-%d}->{m.dates[t['k1']]:%Y-%m-%d} borrow {t['i']}/supply {t['j']} L={t['L']:.2f} pnl ${t['pnl']:+,.0f} {t['exit']}")
    # depeg inside window?
    dep = m.dates.get_indexer([pd.Timestamp("2023-03-11", tz="UTC")])[0]
    log(f"  D. March-2023 USDC depeg: hourly oracle min on 2023-03-10/11 window USDC {np.nanmin(m.PH['USDC'][dep - 1:dep + 1]):.4f} DAI {np.nanmin(m.PH['DAI'][dep - 1:dep + 1]):.4f};"
        f" headline in position on those days: {bool(run0.in_pos[dep - 1] or run0.in_pos[dep])}")
    # E. double charge
    log("  E. reserve factor: supply accrual = on-chain liquidity index growth (RF already netted); no separate RF subtraction anywhere in the engine -> PASS by construction")
    # F. entry HF > 1 always
    hf0 = [t["L"] for t in run0.trades]
    log(f"  F. leverage in headline trades: min {min(hf0) if hf0 else float('nan'):.2f} max {max(hf0) if hf0 else float('nan'):.2f}; HF_0 = L*LT/(L-1) > 1 requires L < 1/(1-LT): checked in decide() via SAFETY*LTV < LT")
    # G. data integrity summarised in [4], [5]
    # H. cherry-pick: full span, 4 OOS years, fluke, W variants all reported above
    # I. capital-tier / cost-tier separation
    log("  I. capital and cost tiers vary together in the scenario table (sibling convention); the fixed-capital cost-only sweep is 'fixed capital $250k, optimistic costs' above")
    # J. bootstrap block-length sensitivity reported per run
    # K. reproducibility: fixed seed

    log("\n[13] Verdict")
    log(f"  headline clears_bar = {head['clears']}  (gate4 {head['gate4']}, fluke {head['fluke']['gate4_after_drop']})")
    passing = [k for k, v in results["runs"].items() if v.get("clears")]
    log(f"  runs clearing gate4+fluke: {passing if passing else 'none'}")
    results["headline"] = dict(key=f"aave_v3_W30_{HEADLINE_SCENARIO}", clears_bar=head["clears"], sharpe=head["sharpe"], sharpe_ci=head["sharpe_ci"],
                               pf=head["pf"], pf_ci=head["pf_ci"], fluke=head["fluke"])
    log(f"\nrun finished in {(time.time() - t_start) / 60:.1f} min")
    RES_PATH.write_text(json.dumps(clean(results), indent=1), encoding="utf-8")
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"results -> {RES_PATH}\nlog -> {LOG_PATH}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all", choices=["fetch", "run", "all"])
    ap.add_argument("--quick", action="store_true")
    main(ap.parse_args())
