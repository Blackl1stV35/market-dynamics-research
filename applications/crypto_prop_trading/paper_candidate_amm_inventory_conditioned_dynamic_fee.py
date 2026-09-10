#!/usr/bin/env python
r"""
Inventory/Oracle-Conditioned Dynamic AMM Fee  (LVR-aware LP pricing)
====================================================================
Angle: Uniswap v4 hooks / dynamic-fee AMM mechanics.

PAPER / SOURCE OF THE RULE
--------------------------
Baggiani, Herdegen, Sanchez-Betancourt, "Optimal Dynamic Fees in Automated Market Makers",
arXiv:2506.02869 (v1 Jun 2025, v3 Jul 2026).  We implement the paper's OWN stated practical
approximation to its Thm 5.2 quadratic expansion -- "dynamic fees that are linear in inventory and
sensitive to changes in the external price are a good approximation of the optimal fee structure".
Backstop parameterisation for the discretised arm: the fixed 45bp/15bp "Oracle-Based" schedule of
Lebedeva et al., arXiv:2506.03001 (used only as the sanity range for f_min / f_max).

THE RULE, EXACTLY AS PRE-REGISTERED (strictly causal at every step)
-------------------------------------------------------------------
Per Uniswap v3 Swap event i in pool P (block b_i, timestamp t_i):
 (1) POOL PRICE.  P_pool(t_i) = 10^(d1-d0) / sqrtp_{i-1}^2, i.e. from the PREVIOUS swap's
     sqrtPriceX96/2^96.  The v3 Swap event's sqrtPriceX96 is the price AFTER the swap -- using
     sqrtp_i here would be a one-swap look-ahead.  Mandatory off-by-one guard #1, verified
     empirically in bug_harness() on 200k real swaps.
     EXTERNAL PRICE.  P_ext(t_i) = Binance 1-minute close of the last bar that CLOSED at or before
     t_i (never the bar containing t_i).  Mandatory off-by-one guard #2.
     m_i = (P_pool - P_ext)/P_ext  -- signed mispricing; in a CPMM this is a strictly monotone
     function of the paper's (y - y0) inventory deviation, so it is the observable stand-in.
 (2) DRIFT.  dP_i = (P_ext(t_i) - P_ext(t_i - tau)) / P_ext(t_i - tau), tau pre-registered = 60 s.
 (3) FEE SCHEDULE.  The direction that would push the pool price TOWARD P_ext (the arbitrage /
     toxic side) is charged   f_arb   = clip(f0 + a|m_i| + b|dP_i|, f_min, f_max);
     the opposite (noise) side is charged f_noise = clip(f0 - a|m_i| - b|dP_i|, f_min, f_max).
     f_min = 1 bp, f_max = 100 bp, pre-registered.
 (4) FIT.  (f0, a, b) maximise realised LP markout on an EXPANDING window that ends strictly before
     the current calendar month, refit on the first UTC day of each month.  No parameter ever sees
     its own evaluation month.
 (5) COUNTERFACTUAL FLOW IS ENDOGENISED, NOT REPLAYED.
     A historical swap whose direction is the arbitrage side is re-solved as an arbitrageur's
     optimal-stopping problem against the counterfactual pool state: with pool fee f and external
     round-trip cost c the no-arbitrage band in sqrt-price is
            [ s_ext*sqrt((1-f)/(1+c)) ,  s_ext*sqrt((1+c)/(1-f)) ]
     (DERIVED below from the exact first-order condition of the arbitrageur's CPMM profit, and
     re-checked numerically by brute force in bug_harness()); the arb trades exactly to the near
     boundary and executes only if the resulting profit exceeds the fixed gas cost of the
     transaction.  Size is capped at KCAP x the historical swap size.  A swap classified as noise is
     replayed at its historical size (times the scenario noise haircut / elasticity factor).
 (6) P&L.  A $250,000 LP position: at each UTC midnight the LP is normalised to hold liquidity
     L_own = C * s_real * 10^d0 / (2 * u0) -- exactly $250k of full-range-equivalent liquidity
     valued at the REAL pool state, identical in both arms, so the sizing can never favour one arm.
     Fee share of swap i is L_own/(L_own + L_i) with L_i the real active liquidity.  Marked to P_ext:
        V(s) = u0 * L_own * ( 1/(s*10^d0) + s*P_ext/10^d1 )
        dPnL_day = (V_end - V_start) + LP share of counterfactual fee income
     The midnight normalisation is a NOTIONAL constant-capital convention, not a transaction: no
     mint/burn gas is charged for it, and it is identical in both arms.
     HEADLINE = dynamic-fee daily P&L  MINUS  static-fee daily P&L, on the SAME endogenised
     machinery (benchmark = the pool's own real static fee tier).

WHY THE DIFFERENCE SERIES AND NOT THE LEVEL
-------------------------------------------
The passive concentrated-liquidity LP in these same pools was tested and REJECTED in cycle 5
(results_concentrated_liquidity_lp/results.json: Sharpe -1.18 [-2.03,-0.65], PF 0.014).  The
fixed-fee baseline is known-negative, so "less negative" is not a result: the dynamic fee must clear
the gate on the DIFFERENCE series.

REAL COSTS (no invented numbers)
--------------------------------
 * Binance spot fee schedule, VIP-0 / Regular User, FETCHED FROM binance.com/en/fee/schedule ON
   2026-09-10: maker/taker 0.100% / 0.100%; with the BNB 25% discount 0.07500% / 0.07500%.
   Used for the CEX leg of the endogenised arbitrageur.  The marginal CEX-DEX arbitrageur is NOT a
   VIP-0 retail account, so the published 0.100% is the PESSIMISTIC scenario, TYPICAL uses 0.030%
   and OPTIMISTIC 0.000% (fully internalised flow) -- disclosed as an assumption, not a quote.
   problem7_statarb_perpbasis/cost_model.py is the project's reference for exactly this leg (same
   published schedule, FEE_SPOT_TAKER = 0.00100); it is explicitly NOT used for the LP's own gas.
 * Gas: measured on-chain gas UNITS, data/uniswap_v3_lp/gas_units_measured.json (pool_swap_tx
   min/median/p75) x real eth_feeHistory base+priority samples, data/uniswap_v3_lp/fee_history_6h.json
   x the real ETH/USD price at that instant.  Applied as a FIXED USD cost per arbitrage transaction
   (the economically correct form: it kills small arbs instead of scaling with size).
 * The dynamic-fee hook costs gas: +HOOK_GAS_UNITS on every arbitrage transaction, and a scenario
   noise-flow haircut (0% / 5% / 15%), both in the DYNAMIC arm only -- an asymmetric cost borne
   only by the candidate.
 * The LP itself never trades, so there is no LP-side swap cost or rebalancing gas in either arm.
   This is stated rather than hidden, and is why the cost axis acts on the arbitrageur and on the
   hook overhead instead.

RIGOR GATE (project standard) + BRUTAL MODE
--------------------------------------------
 1 strictly causal  2 full real span + real costs  3 OOS by calendar year
 4 95% moving-block bootstrap CI on annualised Sharpe AND profit factor, both excluding breakeven
 5 fluke check: drop the best calendar year, must still clear 4
 6 explicit bug-class checks (bug_harness + the run log)
 7 BRUTAL margin: Sharpe CI low > 0.5 AND PF CI low > 1.5
 8 BRUTAL placebo.  This construction HAS a one-sided property: for a CPMM marked at the external
   price, V(s) = u0*L*(1/(s*10^d0) + s*P_ext/10^d1) is MINIMISED at s = s_ext (dV/ds = 0 there,
   d2V/ds2 > 0), so ANY pool that is arbitraged less has a weakly higher marked inventory value.
   A schedule that merely charges more on both sides therefore looks good by construction whenever
   the replayed noise flow is inelastic.  Controls, all run BEFORE any clears_bar claim:
       (A) SIDE placebo   -- randomise which side is called the arbitrage side (fee LEVELS
           untouched, only the targeting destroyed), refit on the placebo signal.
       (B) TIME placebo   -- circularly shift the mispricing signal used for the fee.
       (C) ELASTICITY control -- constant-elasticity noise demand q ~ (f/f_static)^(-eps); at eps=1
           noise fee revenue is invariant to the fee level, removing the inelastic-noise artefact.
       (D) ELEVATED-STATIC control -- a FLAT fee equal to the dynamic arm's own realised average
           fee, which isolates the fee LEVEL from the fee DYNAMICS.
       (E) the pre-registered NAIVE arm (replay historical flow at the new fee, no endogenisation).
 9 capital-deployable: the position is LP capital in a pool.  Disclosed limit: setting the fee
   requires being the pool / hook operator, and a newly deployed v4 pool would not inherit the
   historical flow this backtest replays.
10 capacity: $250,000; the LP's share of active liquidity is reported per pool.

REUSE
-----
IMPORTED (not rebuilt) from paper_candidate_concentrated_liquidity_optimal_range_lp.py:
    load_fee_history, _gas_tables, GAS_EPOCHS, sharpe, pf, _pct, block_bootstrap, gate, fmt_gate,
    by_year, fmt_years, fluke, excess_vs, swap_impact, tick_sqrt/unit_amounts (bug harness).
BUILT FRESH here: the endogenised counterfactual pool simulator, the arbitrageur optimal-stopping
    solution, the dynamic fee schedule + monthly expanding-window fit, external-reference alignment,
    and every placebo / elasticity / naive / elevated-static control.
NOT used: problem7_statarb_* engines (different framing); only its Binance fee schedule is the
    reference for the arbitrageur's CEX leg.
Raw per-swap columns (ts/sqrtp/liq/amount0/amount1) are read DIRECTLY from
data/uniswap_v3_lp/<POOL>/*.npy, so no --table build is needed for USDT_WETH_005/030.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import paper_candidate_concentrated_liquidity_optimal_range_lp as clc   # noqa: E402  (REUSE)

DATA = ROOT / "data" / "uniswap_v3_lp"
RES = HERE / "results_amm_inventory_dynamic_fee"
RES.mkdir(exist_ok=True)
_log: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log.append(s)


# ===========================================================================================
#                                       CONFIG
# ===========================================================================================
DAY = 86_400
CAPITAL = 250_000.0
TAU = 60
F_MIN, F_MAX = 1e-4, 1e-2
KCAP = 3.0
HOOK_GAS_UNITS = 40_000
BASE_SWAP_GAS = 155_261          # measured median pool_swap_tx, gas_units_measured.json 2023-06
MIN_TRAIN_DAYS = 90
BOOT_B, BOOT_L, SEED = 5000, 30, 20260910
GATE_SCENARIO = "TYPICAL"
FIT_MAX_SWAPS = 2_000_000
MAX_STALE = 900

GRID_F0_BP = [None, 5.0, 10.0, 20.0, 30.0]     # None -> the pool's own static tier
GRID_A = [0.0, 0.25, 0.5, 1.0, 2.0]
GRID_B = [0.0, 0.5, 1.0, 2.0]

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(arb_cex=0.0000, gas_pct="min",    prio=None, noise_haircut=0.00),
    "TYPICAL":     dict(arb_cex=0.0003, gas_pct="median", prio=50,   noise_haircut=0.05),
    "PESSIMISTIC": dict(arb_cex=0.0010, gas_pct="p75",    prio=75,   noise_haircut=0.15),
    "ZERO_COST":   dict(arb_cex=0.0000, gas_pct=None,     prio=None, noise_haircut=0.00),
}
NON_GRADEABLE = {"ZERO_COST", "OPTIMISTIC"}
BINANCE_FEE_NOTE = ("Binance spot VIP-0 / Regular User, fetched from binance.com/en/fee/schedule on "
                    "2026-09-10: maker 0.100% / taker 0.100%; with BNB 25% discount 0.07500%/0.07500%.")

POOLS = {
    "USDC_WETH_005": dict(fee_ppm=500, spacing=10, d0=6, d1=18, t0="USDC", t1="WETH",
                          ext_u0="ONE", ext_p="ETH", role="PRIMARY"),
    "USDC_WETH_030": dict(fee_ppm=3000, spacing=60, d0=6, d1=18, t0="USDC", t1="WETH",
                          ext_u0="ONE", ext_p="ETH", role="fee-tier robustness (same pair)"),
    "WBTC_WETH_030": dict(fee_ppm=3000, spacing=60, d0=8, d1=18, t0="WBTC", t1="WETH",
                          ext_u0="BTC", ext_p="ETH_OVER_BTC", role="second underlying"),
    "WBTC_USDC_030": dict(fee_ppm=3000, spacing=60, d0=8, d1=6, t0="WBTC", t1="USDC",
                          ext_u0="BTC", ext_p="INV_BTC", role="second underlying"),
    "USDT_WETH_005": dict(fee_ppm=500, spacing=10, d0=18, d1=6, t0="WETH", t1="USDT",
                          ext_u0="ETH", ext_p="INV_ETH", role="quote-token robustness"),
    "USDT_WETH_030": dict(fee_ppm=3000, spacing=60, d0=18, d1=6, t0="WETH", t1="USDT",
                          ext_u0="ETH", ext_p="INV_ETH", role="quote-token robustness"),
    "USDC_USDT_001": dict(fee_ppm=100, spacing=1, d0=6, d1=6, t0="USDC", t1="USDT",
                          ext_u0="ONE", ext_p="USDC_PER_USDT",
                          role="PRE-REGISTERED NEGATIVE CONTROL (pegged pair)"),
}
PRIMARY = "USDC_WETH_005"
NEG_CONTROL = "USDC_USDT_001"


# ===========================================================================================
#                              EXTERNAL REFERENCE (real Binance 1m)
# ===========================================================================================
_EXT: dict[str, tuple] = {}


def load_ext(sym: str):
    """(close_time_seconds, close).  close_time = open_ms/1000 + 60 = the instant the bar CLOSED."""
    if sym not in _EXT:
        z = np.load(DATA / f"binance_1m_full_{sym}.npz")
        t = (np.asarray(z["open_ms"], dtype=np.int64) // 1000) + 60
        c = np.asarray(z["close"], dtype=np.float64)
        m = np.isfinite(c) & (c > 0)
        _EXT[sym] = (np.ascontiguousarray(t[m]), np.ascontiguousarray(c[m]))
    return _EXT[sym]


def ext_at(sym: str, ts: np.ndarray):
    T, C = load_ext(sym)
    k = np.searchsorted(T, ts, side="right") - 1
    bad = k < 0
    k = np.clip(k, 0, len(T) - 1)
    px = C[k].astype(np.float64).copy()
    stale = (ts - T[k]).astype(np.float64)
    px[bad] = np.nan
    stale[bad] = 1e9
    return px, stale


def ext_pair(pool: dict, ts: np.ndarray):
    """(u0 = USD per token0, p_ext = token0 per token1, staleness_seconds)."""
    e = pool["ext_p"]
    eth, s_e = ext_at("ETHUSDT", ts)
    if pool["ext_u0"] == "ONE":
        u0 = np.ones(len(ts)); st_u = np.zeros(len(ts))
    elif pool["ext_u0"] == "BTC":
        u0, st_u = ext_at("BTCUSDT", ts)
    else:
        u0, st_u = eth, s_e
    if e == "ETH":
        p, st_p = eth, s_e
    elif e == "INV_ETH":
        p, st_p = 1.0 / eth, s_e
    elif e == "INV_BTC":
        btc, sb = ext_at("BTCUSDT", ts)
        p, st_p = 1.0 / btc, sb
    elif e == "ETH_OVER_BTC":
        btc, sb = ext_at("BTCUSDT", ts)
        p, st_p = eth / btc, np.maximum(s_e, sb)
    elif e == "USDC_PER_USDT":
        q, sq = ext_at("USDCUSDT", ts)
        # Binance quotes USDT per USDC; the pool's convention is USDC per USDT.  Where Binance had no
        # USDCUSDT market (Oct-2022..Feb-2023 BUSD conversion) fall back to the hard peg 1.0.
        good = np.isfinite(q) & (q > 0.5) & (q < 2.0) & (sq < 3600)
        p = np.where(good, 1.0 / np.where(good, q, 1.0), 1.0)
        st_p = np.where(good, sq, 0.0)
    else:
        raise ValueError(e)
    return u0, p, np.maximum(st_u, st_p)


# ===========================================================================================
#                                    PER-POOL PREPARATION
# ===========================================================================================
RAWCOLS = ["ts", "sqrtp", "liq", "amount0", "amount1"]
PREPCOLS = ["ts", "s_pre", "L", "a0", "a1", "pext", "u0", "dpx", "gas", "ok", "day", "mon"]
PREP_DT = {"ts": np.int64, "s_pre": np.float64, "L": np.float64, "a0": np.float64, "a1": np.float64,
           "pext": np.float64, "u0": np.float64, "dpx": np.float64, "gas": np.float64,
           "ok": np.int8, "day": np.int32, "mon": np.int32}
_MONTAB = None


def month_index(ts: np.ndarray) -> np.ndarray:
    global _MONTAB
    if _MONTAB is None:
        b, i = [], []
        for y in range(2020, 2032):
            for m in range(1, 13):
                b.append(int(dt.datetime(y, m, 1, tzinfo=dt.timezone.utc).timestamp()))
                i.append(y * 12 + (m - 1))
        _MONTAB = (np.array(b, np.int64), np.array(i, np.int32))
    b, i = _MONTAB
    k = np.clip(np.searchsorted(b, ts, side="right") - 1, 0, len(b) - 1)
    return i[k]


def _epoch_units(ts: np.ndarray, pct: str) -> np.ndarray:
    """Measured pool_swap_tx gas units, nearest measurement epoch (vectorised twin of clc.epoch_for)."""
    G = clc._gas_tables()["gas_units"]
    ep_ts = {k: int(v.timestamp()) for k, v in clc.GAS_EPOCHS.items()}
    keys = sorted(ep_ts, key=lambda k: ep_ts[k])
    tvals = np.array([ep_ts[k] for k in keys], np.int64)
    mids = (tvals[:-1] + tvals[1:]) / 2.0
    k = np.searchsorted(mids, ts.astype(np.float64), side="right")
    vals = np.array([G[key]["pool_swap_tx"][pct] for key in keys], float)
    return vals[k]


def _gasprice_gwei(F: dict, ts: np.ndarray, prio) -> np.ndarray:
    k = np.clip(np.searchsorted(F["ts"], ts, side="right") - 1, 0, len(F["ts"]) - 1)
    base = F["base"][k]
    if prio == 50:
        r = F["r50"][k]
    elif prio == 75:
        r = F["r75"][k]
    elif prio == 25:
        r = F["r25"][k]
    else:
        r = np.where(base > 0, 0.0, F["r25"][k])       # pre-London has no base fee -> real p25 gasPrice
    return base + r


def prep_pool(key: str, sc_name: str, force: bool = False) -> dict:
    """Per-swap decision inputs for one pool under one cost scenario.  Everything at-or-before t_i."""
    p = POOLS[key]
    sc = COST_SCENARIOS[sc_name]
    cdir = DATA / key / f"dynfee_prep_{sc_name}"
    meta_p = cdir / "meta.json"
    if meta_p.exists() and not force:
        out = {c: np.load(cdir / f"{c}.npy", mmap_mode="r") for c in PREPCOLS}
        out["meta"] = json.loads(meta_p.read_text()); out["pool"] = p; out["key"] = key
        return out
    cdir.mkdir(parents=True, exist_ok=True)
    src = {c: np.load(DATA / key / f"{c}.npy", mmap_mode="r") for c in RAWCOLS}
    N = len(src["ts"])
    out = {c: np.lib.format.open_memmap(cdir / f"{c}.npy", mode="w+", dtype=PREP_DT[c], shape=(N,)) for c in PREPCOLS}
    F = clc.load_fee_history(6)
    n_stale = 0
    B = 1_000_000
    for i in range(0, N, B):
        sl = slice(i, min(i + B, N))
        ts = np.asarray(src["ts"][sl], dtype=np.int64)
        sp = np.asarray(src["sqrtp"][sl], dtype=np.float64)
        s_pre = np.empty_like(sp)
        s_pre[1:] = sp[:-1]
        s_pre[0] = float(src["sqrtp"][i - 1]) if i > 0 else float(sp[0])
        u0, pext, stale = ext_pair(p, ts)
        _, pb, _ = ext_pair(p, ts - TAU)
        with np.errstate(invalid="ignore", divide="ignore"):
            dpx = pext / pb - 1.0
        dpx = np.where(np.isfinite(dpx), dpx, 0.0)
        ok = (np.isfinite(pext) & (pext > 0) & np.isfinite(u0) & (u0 > 0) & (stale <= MAX_STALE)
              & np.isfinite(s_pre) & (s_pre > 0) & np.isfinite(sp) & (sp > 0)).astype(np.int8)
        n_stale += int((stale > MAX_STALE).sum())
        if sc["gas_pct"] is None:
            gas = np.zeros(len(ts))
        else:
            units = _epoch_units(ts, sc["gas_pct"])
            gwei = _gasprice_gwei(F, ts, sc["prio"])
            ethusd, _ = ext_at("ETHUSDT", ts)
            gas = units * gwei * 1e-9 * np.nan_to_num(ethusd, nan=0.0)
        out["ts"][sl] = ts
        out["s_pre"][sl] = s_pre
        out["L"][sl] = np.asarray(src["liq"][sl], dtype=np.float64)
        out["a0"][sl] = np.asarray(src["amount0"][sl], dtype=np.float64)
        out["a1"][sl] = np.asarray(src["amount1"][sl], dtype=np.float64)
        out["pext"][sl] = np.nan_to_num(pext, nan=0.0)
        out["u0"][sl] = np.nan_to_num(u0, nan=0.0)
        out["dpx"][sl] = dpx
        out["gas"][sl] = np.nan_to_num(gas, nan=0.0)
        out["ok"][sl] = ok
        out["day"][sl] = (ts // DAY).astype(np.int32)
        out["mon"][sl] = month_index(ts)
    for c in PREPCOLS:
        out[c].flush()
    meta = dict(n=int(N), scenario=sc_name, first_ts=int(out["ts"][0]), last_ts=int(out["ts"][N - 1]),
                n_stale=int(n_stale), max_stale_s=MAX_STALE, tau=TAU,
                built_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    meta_p.write_text(json.dumps(meta, indent=1))
    log(f"[prep {key}/{sc_name}] {N:,} swaps, {n_stale:,} stale-reference ({100*n_stale/max(N,1):.3f}%)  "
        f"{dt.datetime.fromtimestamp(meta['first_ts'], dt.timezone.utc):%Y-%m-%d} .. "
        f"{dt.datetime.fromtimestamp(meta['last_ts'], dt.timezone.utc):%Y-%m-%d}")
    res = {c: np.load(cdir / f"{c}.npy", mmap_mode="r") for c in PREPCOLS}
    res["meta"] = meta; res["pool"] = p; res["key"] = key
    return res


# ===========================================================================================
#            THE ARBITRAGEUR'S OPTIMAL STOP  (derived here, checked numerically below)
# ===========================================================================================
# CPMM within a tick: x0 = L/s, x1 = L*s, P(token0 per token1) = 10^(d1-d0)/s^2, so
# P_pool > P_ext  <=>  s < s_ext.  Selling token1 into the pool raises s.
#   pool price ABOVE external, arb sells token1:
#     profit(s1) = L(1/s0 - 1/s1)/10^d0 * u0 - L(s1-s0)/(1-f)/10^d1 * P_ext * u0 * (1+c) - gas
#     d/ds1 = 0  =>  s1^2 = 10^(d1-d0)(1-f)/(P_ext(1+c)) = s_ext^2 (1-f)/(1+c)
#   pool price BELOW external, arb buys token1:  s1^2 = s_ext^2 (1+c)/(1-f)
# => no-arbitrage band  [ s_ext*sqrt((1-f)/(1+c)) , s_ext*sqrt((1+c)/(1-f)) ].
def arb_band(s_ext: float, f: float, c: float) -> tuple[float, float]:
    return s_ext * math.sqrt((1 - f) / (1 + c)), s_ext * math.sqrt((1 + c) / (1 - f))


def _arb_bruteforce(s0, s_ext, L, f, c, d0, d1, u0, pext, n=400_001):
    lo, hi = (s0, s_ext * 1.5) if s0 < s_ext else (s_ext * 0.5, s0)
    g = np.linspace(lo, hi, n)
    if s0 < s_ext:
        prof = L * (1.0 / s0 - 1.0 / g) / 10 ** d0 * u0 - L * (g - s0) / (1 - f) / 10 ** d1 * pext * u0 * (1 + c)
    else:
        prof = L * (s0 - g) / 10 ** d1 * pext * u0 - L * (1.0 / g - 1.0 / s0) / (1 - f) / 10 ** d0 * u0 * (1 + c)
    j = int(np.argmax(prof))
    return float(g[j]), float(prof[j])


# ===========================================================================================
#                     VECTORISED ONE-STEP SURROGATE  (used ONLY for the fit)
# ===========================================================================================
def surrogate_obj(A: dict, idx: np.ndarray, f0: float, a: float, b: float, sc: dict, tier: float,
                  flip: np.ndarray | None = None, eps: float = 0.0, dyn: bool = True) -> np.ndarray:
    """LP markout per $1 of pool notional for each swap, evaluated at the REAL pre-swap price.

    One-step: it does not propagate the counterfactual path (simulate() does that exactly).  It is a
    causal, cheap proxy used EXCLUSIVELY to choose (f0,a,b) on the training window.
    """
    p = A["pool"]; d0, d1 = p["d0"], p["d1"]
    K = 10.0 ** (d1 - d0); P0d = 10.0 ** d0; P1d = 10.0 ** d1
    s0 = A["s_pre"][idx].astype(np.float64); L = A["L"][idx].astype(np.float64)
    pe = A["pext"][idx].astype(np.float64); u0 = A["u0"][idx].astype(np.float64)
    a0 = A["a0"][idx].astype(np.float64); a1 = A["a1"][idx].astype(np.float64)
    dpx = A["dpx"][idx].astype(np.float64); gas = A["gas"][idx].astype(np.float64)
    ok = A["ok"][idx].astype(bool)
    pe_s = np.maximum(pe, 1e-300)
    se = np.sqrt(K / pe_s)
    m = K / (s0 * s0) / pe_s - 1.0
    if dyn:
        w = a * np.abs(m) + b * np.abs(dpx)
        fa = np.clip(f0 + w, F_MIN, F_MAX)
        fn = np.clip(f0 - w, F_MIN, F_MAX)
    else:
        fa = np.full_like(m, f0); fn = fa
    tok0_in = a0 > 0
    arb_tok0 = (m < 0)
    if flip is not None:
        arb_tok0 = np.where(flip, ~arb_tok0, arb_tok0)
    is_arb = (tok0_in == arb_tok0)
    f = np.where(is_arb, fa, fn)
    c = sc["arb_cex"]
    hair = sc["noise_haircut"] if dyn else 0.0
    gas_i = gas * (1.0 + (HOOK_GAS_UNITS / BASE_SWAP_GAS if dyn else 0.0))
    blo = se * np.sqrt((1 - f) / (1 + c)); bhi = se * np.sqrt((1 + c) / (1 - f))
    up = s0 < blo
    dn = s0 > bhi
    gin_up = np.where(up, L * (blo - s0) / (1 - f), 0.0)
    gin_dn = np.where(dn, L * (1.0 / bhi - 1.0 / s0) / (1 - f), 0.0)
    gin_up = np.minimum(gin_up, KCAP * np.abs(a1) * P1d)
    gin_dn = np.minimum(gin_dn, KCAP * np.abs(a0) * P0d)
    s1_up = s0 + gin_up * (1 - f) / L
    s1_dn = 1.0 / (1.0 / s0 + gin_dn * (1 - f) / L)
    prof_up = L * (1.0 / s0 - 1.0 / np.maximum(s1_up, 1e-300)) / P0d * u0 - gin_up / P1d * pe * u0 * (1 + c) - gas_i
    prof_dn = L * (s0 - s1_dn) / P1d * pe * u0 - gin_dn / P0d * u0 * (1 + c) - gas_i
    ex_up = up & (prof_up > 0); ex_dn = dn & (prof_dn > 0)
    s1_arb = np.where(ex_up, s1_up, np.where(ex_dn, s1_dn, s0))
    fee_arb = np.where(ex_up, gin_up * f / P1d * pe * u0, np.where(ex_dn, gin_dn * f / P0d * u0, 0.0))
    elast = (np.maximum(f, 1e-9) / tier) ** (-eps) if eps > 0 else 1.0
    scale = (1.0 - hair) * elast
    gin0 = np.where(tok0_in, np.abs(a0) * P0d, 0.0) * scale
    gin1 = np.where(tok0_in, 0.0, np.abs(a1) * P1d) * scale
    s1_noi = np.where(tok0_in, s0 / (1.0 + gin0 * (1 - f) * s0 / L), s0 + gin1 * (1 - f) / L)
    fee_noi = np.where(tok0_in, gin0 * f / P0d * u0, gin1 * f / P1d * pe * u0)
    s1 = np.where(is_arb, s1_arb, s1_noi)
    fee = np.where(is_arb, fee_arb, fee_noi)
    v0 = u0 * L * (1.0 / (s0 * P0d) + s0 * pe / P1d)
    v1 = u0 * L * (1.0 / (np.maximum(s1, 1e-300) * P0d) + s1 * pe / P1d)
    obj = (v1 - v0 + fee) / np.maximum(v0, 1e-9)
    return np.where(ok & np.isfinite(obj), obj, 0.0)


def fit_monthly(A: dict, sc: dict, tier: float, pin_f0: bool = False, flip_full: np.ndarray | None = None,
                eps: float = 0.0, tag: str = "") -> dict:
    """Expanding-window monthly refit: the objective for evaluation month M sums the surrogate markout
    over every (subsampled) swap in months STRICTLY BEFORE M.  Nothing from month M or later enters."""
    N = len(A["ts"])
    stride = max(1, int(math.ceil(N / FIT_MAX_SWAPS)))
    idx = np.arange(0, N, stride, dtype=np.int64)
    grid = ([(tier, a, b) for a in GRID_A for b in GRID_B] if pin_f0 else
            [(tier if g is None else g / 1e4, a, b) for g in GRID_F0_BP for a in GRID_A for b in GRID_B])
    mon = A["mon"][idx].astype(np.int64)
    day = A["day"][idx].astype(np.int64)
    mlist = np.unique(mon)
    mpos = {int(m): i for i, m in enumerate(mlist)}
    k = np.array([mpos[int(m)] for m in mon], np.int64)
    fl = None if flip_full is None else flip_full[idx]
    sums = np.zeros((len(grid), len(mlist)))
    t0 = time.time()
    for gi, (f0, a, b) in enumerate(grid):
        o = surrogate_obj(A, idx, f0, a, b, sc, tier, flip=fl, eps=eps)
        sums[gi] = np.bincount(k, weights=o, minlength=len(mlist))
    day_lo = np.array([day[mon == m].min() for m in mlist])
    day_hi = np.array([day[mon == m].max() for m in mlist])
    cum = np.cumsum(sums, axis=1)
    chosen, diag = {}, []
    for mi, m in enumerate(mlist):
        if mi == 0:
            chosen[int(m)] = None; continue
        train_days = int(day_hi[mi - 1] - day_lo[0] + 1)
        if train_days < MIN_TRAIN_DAYS:
            chosen[int(m)] = None; continue
        gi = int(np.argmax(cum[:, mi - 1]))
        chosen[int(m)] = grid[gi]
        diag.append(dict(month=int(m), f0_bp=round(grid[gi][0] * 1e4, 3), a=grid[gi][1], b=grid[gi][2],
                         train_days=train_days, train_obj=float(cum[gi, mi - 1])))
    log(f"    [fit{tag}] grid={len(grid)} stride={stride} ({len(idx):,} swaps) "
        f"{len(diag)} evaluated months, {time.time()-t0:.0f}s")
    return dict(chosen=chosen, grid=grid, diag=diag, stride=stride, n_grid=len(grid))


# ===========================================================================================
#                     EXACT SEQUENTIAL ENDOGENISED COUNTERFACTUAL SIMULATOR
# ===========================================================================================
def simulate(A: dict, sc: dict, tier: float, params: dict | None, mode: str, eps: float = 0.0,
             flip: np.ndarray | None = None, kcap: float = KCAP, fmin: float = F_MIN,
             fmax: float = F_MAX, endogenise: bool = True, tau_mult: float = 1.0,
             eps_arb: float = 0.0, no_trade: bool = False,
             mag_am: np.ndarray | None = None, mag_ad: np.ndarray | None = None) -> dict:
    """Roll the counterfactual pool forward swap-by-swap.

    mode 'static'  : flat fee = tier both sides, no haircut, no hook gas  (BENCHMARK)
    mode 'dynamic' : monthly (f0,a,b) from `params`, hook costs on
    mode 'flat'    : flat fee = params['flat'] both sides, hook costs on  (elevated-static control)
    endogenise=False -> pre-registered NAIVE arm (replay historical size at the new fee).
    """
    p = A["pool"]; d0, d1 = p["d0"], p["d1"]
    K = 10.0 ** (d1 - d0); P0d = 10.0 ** d0; P1d = 10.0 ** d1
    c = sc["arb_cex"]
    dyn_costs = mode in ("dynamic", "flat")
    hair = sc["noise_haircut"] if dyn_costs else 0.0
    ghook = (HOOK_GAS_UNITS / BASE_SWAP_GAS) if dyn_costs else 0.0
    N = len(A["ts"])
    d_first = int(A["ts"][0]) // DAY
    d_last = int(A["ts"][N - 1]) // DAY
    nb = d_last - d_first + 2
    bts = (np.arange(nb, dtype=np.int64) + d_first) * DAY
    u0_b, pe_b, st_b = ext_pair(p, bts)
    s_at_b = np.full(nb, np.nan); s_real_b = np.full(nb, np.nan)
    fees_d = np.zeros(nb)
    nswap = np.zeros(nb, np.int64); narb = np.zeros(nb, np.int64); nexec = np.zeros(nb, np.int64)
    vol_arb = np.zeros(nb); vol_noi = np.zeros(nb)
    fsum_arb = np.zeros(nb); fn_arb = np.zeros(nb); fsum_noi = np.zeros(nb); fn_noi = np.zeros(nb)
    absm_sum = np.zeros(nb); absm_n = np.zeros(nb)
    ok_d = np.zeros(nb, np.int64); tot_d = np.zeros(nb, np.int64)
    n_reanchor = 0
    s = float(A["s_pre"][0])
    L_own = CAPITAL * s * P0d / 2.0
    cur_b = 0
    CH = 250_000
    sqrt = math.sqrt
    chosen = params["chosen"] if (params and "chosen" in params) else None
    flat_f = params["flat"] if (params and "flat" in params) else tier
    for i0 in range(0, N, CH):
        i1 = min(i0 + CH, N)
        ts = A["ts"][i0:i1].tolist(); spre = A["s_pre"][i0:i1].tolist()
        Lc = A["L"][i0:i1].tolist(); a0c = A["a0"][i0:i1].tolist(); a1c = A["a1"][i0:i1].tolist()
        pec = A["pext"][i0:i1].tolist(); u0c = A["u0"][i0:i1].tolist()
        dpc = A["dpx"][i0:i1].tolist(); gsc = A["gas"][i0:i1].tolist()
        okc = A["ok"][i0:i1].tolist(); mnc = A["mon"][i0:i1].tolist()
        flc = flip[i0:i1].tolist() if flip is not None else None
        mamc = mag_am[i0:i1].tolist() if mag_am is not None else None
        madc = mag_ad[i0:i1].tolist() if mag_ad is not None else None
        for j in range(i1 - i0):
            b = ts[j] // DAY - d_first
            if cur_b <= b:
                while cur_b <= b:
                    s_at_b[cur_b] = s
                    s_real_b[cur_b] = spre[j]
                    cur_b += 1
                uu = u0_b[b]
                L_own = CAPITAL * spre[j] * P0d / (2.0 * (uu if uu > 0 else 1.0))
            tot_d[b] += 1
            L = Lc[j]
            if L <= 0.0:
                # real data condition (a handful of USDC/USDT swaps): the pool has no active
                # liquidity, so no CPMM update is defined.  Skip, and do not count the day against
                # the validity ratio either way.
                ok_d[b] += 1
                continue
            if no_trade:
                # reference arm: the pool never trades, so the LP is a static 50/50 basket.  This is
                # the limit the "raise the toxic-side fee" lever moves toward, and it is the honest
                # yardstick for how much of the edge is simply LVR-avoidance-by-not-being-an-AMM.
                ok_d[b] += 1
                continue
            if not okc[j]:
                if a0c[j] > 0:
                    net = a0c[j] * P0d * (1 - tier)
                    s = s / (1.0 + net * s / L)
                else:
                    net = a1c[j] * P1d * (1 - tier)
                    s = s + net / L
                continue
            ok_d[b] += 1
            pe = pec[j]; u0 = u0c[j]
            se = sqrt(K / pe)
            m = K / (s * s) / pe - 1.0
            am = m if m >= 0 else -m
            absm_sum[b] += am; absm_n[b] += 1
            if mode == "static":
                fa = tier; fn = tier
            elif mode == "flat":
                fa = flat_f; fn = flat_f
            else:
                pr = chosen.get(mnc[j]) if chosen else None
                if pr is None:
                    fa = tier; fn = tier
                else:
                    f0, aa, bb = pr
                    d_ = dpc[j] * tau_mult
                    ad = d_ if d_ >= 0 else -d_
                    # TIME placebo: the fee MAGNITUDE is driven by a decorrelated swap's signal while
                    # the arbitrage economics stay real.  Side call and fee levels are untouched.
                    am_f = mamc[j] if mamc is not None else am
                    if madc is not None:
                        ad = madc[j] if madc[j] >= 0 else -madc[j]
                    w = aa * am_f + bb * ad
                    fa = f0 + w; fn = f0 - w
                    fa = fmin if fa < fmin else (fmax if fa > fmax else fa)
                    fn = fmin if fn < fmin else (fmax if fn > fmax else fn)
            tok0_in = a0c[j] > 0
            arb_tok0 = (m < 0)
            if flc is not None and flc[j]:
                arb_tok0 = not arb_tok0
            is_arb = (tok0_in == arb_tok0)
            f = fa if is_arb else fn
            fee_usd = 0.0
            if is_arb and endogenise:
                narb[b] += 1
                gas_i = gsc[j] * (1.0 + ghook)
                # eps_arb: the arbitrageur's OUTSIDE OPTION.  The pre-registered model assumes the
                # toxic flow is captive (it either trades here or not at all).  eps_arb > 0 lets a
                # constant-elasticity share of it route to a competing venue when this pool's fee
                # rises above the tier; at eps_arb = 1 the arb-side fee REVENUE is invariant to the
                # fee level, which is the sharpest test of where the edge really comes from.
                sarb = ((f if f > 1e-9 else 1e-9) / tier) ** (-eps_arb) if (eps_arb > 0.0 and dyn_costs) else 1.0
                blo = se * sqrt((1 - f) / (1 + c))
                if s < blo:
                    gin = L * (blo - s) / (1 - f) * sarb
                    cap = kcap * (a1c[j] if a1c[j] > 0 else -a1c[j]) * P1d
                    if gin > cap:
                        gin = cap
                    s1 = s + gin * (1 - f) / L
                    if L * (1.0 / s - 1.0 / s1) / P0d * u0 - gin / P1d * pe * u0 * (1 + c) - gas_i > 0.0:
                        fee_usd = gin * f / P1d * pe * u0
                        vol_arb[b] += gin / P1d * pe * u0
                        fsum_arb[b] += f; fn_arb[b] += 1; nexec[b] += 1
                        s = s1
                else:
                    bhi = se * sqrt((1 + c) / (1 - f))
                    if s > bhi:
                        gin = L * (1.0 / bhi - 1.0 / s) / (1 - f) * sarb
                        cap = kcap * (a0c[j] if a0c[j] > 0 else -a0c[j]) * P0d
                        if gin > cap:
                            gin = cap
                        s1 = 1.0 / (1.0 / s + gin * (1 - f) / L)
                        if L * (s - s1) / P1d * pe * u0 - gin / P0d * u0 * (1 + c) - gas_i > 0.0:
                            fee_usd = gin * f / P0d * u0
                            vol_arb[b] += gin / P0d * u0
                            fsum_arb[b] += f; fn_arb[b] += 1; nexec[b] += 1
                            s = s1
            else:
                scale = (1.0 - hair)
                if eps > 0.0 and dyn_costs:
                    scale *= ((f if f > 1e-9 else 1e-9) / tier) ** (-eps)
                if tok0_in:
                    gin = a0c[j] * P0d * scale
                    s = s / (1.0 + gin * (1 - f) * s / L)
                    fee_usd = gin * f / P0d * u0
                    vol_noi[b] += gin / P0d * u0
                else:
                    gin = a1c[j] * P1d * scale
                    s = s + gin * (1 - f) / L
                    fee_usd = gin * f / P1d * pe * u0
                    vol_noi[b] += gin / P1d * pe * u0
                fsum_noi[b] += f; fn_noi[b] += 1
            nswap[b] += 1
            if fee_usd > 0.0:
                fees_d[b] += fee_usd * L_own / (L_own + L)
            r = s / se
            if r > 3.0 or r < 0.33333333:
                s = se
                n_reanchor += 1
    while cur_b < nb:
        s_at_b[cur_b] = s
        s_real_b[cur_b] = float(A["s_pre"][N - 1])
        cur_b += 1
    return dict(d_first=d_first, nb=nb, bts=bts, u0_b=u0_b, pe_b=pe_b, st_b=st_b, s_at_b=s_at_b,
                s_real_b=s_real_b, fees=fees_d, nswap=nswap, narb=narb, nexec=nexec, vol_arb=vol_arb,
                vol_noise=vol_noi, fsum_arb=fsum_arb, fn_arb=fn_arb, fsum_noi=fsum_noi, fn_noi=fn_noi,
                absm_sum=absm_sum, absm_n=absm_n, ok=ok_d, tot=tot_d, n_reanchor=n_reanchor, mode=mode)


def assemble(sim: dict, A: dict) -> dict:
    """Daily P&L of the $250k LP position from the simulator's midnight state."""
    p = A["pool"]; P0d = 10.0 ** p["d0"]; P1d = 10.0 ** p["d1"]
    nb = sim["nb"]
    u0b, peb, sb, srb, sab = sim["u0_b"], sim["pe_b"], sim["st_b"], sim["s_real_b"], sim["s_at_b"]
    L_own = CAPITAL * srb * P0d / (2.0 * np.where(u0b > 0, u0b, 1.0))
    V = lambda k, Lo: u0b[k] * Lo * (1.0 / (sab[k] * P0d) + sab[k] * peb[k] / P1d)     # noqa: E731
    k = np.arange(nb - 1)
    Vs = u0b[k] * L_own[k] * (1.0 / (sab[k] * P0d) + sab[k] * peb[k] / P1d)
    Ve = u0b[k + 1] * L_own[k] * (1.0 / (sab[k + 1] * P0d) + sab[k + 1] * peb[k + 1] / P1d)
    pnl = (Ve - Vs) + sim["fees"][k]
    okfrac = np.where(sim["tot"][k] > 0, sim["ok"][k] / np.maximum(sim["tot"][k], 1), 1.0)
    valid = (np.isfinite(pnl) & np.isfinite(Vs) & (Vs > 0) & (okfrac > 0.99)
             & (sb[k] <= MAX_STALE) & (sb[k + 1] <= MAX_STALE) & np.isfinite(sab[k]) & np.isfinite(sab[k + 1]))
    return dict(days=sim["bts"][k], pnl=pnl, fees=sim["fees"][k], inv=(Ve - Vs), Vs=Vs, valid=valid,
                L_own=L_own[k], nswap=sim["nswap"][k], nexec=sim["nexec"][k], narb=sim["narb"][k],
                vol_arb=sim["vol_arb"][k], vol_noise=sim["vol_noise"][k],
                fee_arb_mean=np.where(sim["fn_arb"][k] > 0, sim["fsum_arb"][k] / np.maximum(sim["fn_arb"][k], 1), np.nan),
                fee_noi_mean=np.where(sim["fn_noi"][k] > 0, sim["fsum_noi"][k] / np.maximum(sim["fn_noi"][k], 1), np.nan),
                absm=np.where(sim["absm_n"][k] > 0, sim["absm_sum"][k] / np.maximum(sim["absm_n"][k], 1), np.nan),
                s_at_b=sab, s_real_b=srb)


def diff_series(dyn: dict, sta: dict, A: dict, first_eval_day: int) -> dict:
    """HEADLINE series: dynamic minus static, on the same days, both valid."""
    m = dyn["valid"] & sta["valid"] & (dyn["days"] >= first_eval_day)
    d = dyn["pnl"][m] - sta["pnl"][m]
    return dict(days=dyn["days"][m], pnl=d, ret=d / CAPITAL,
                fee_diff=dyn["fees"][m] - sta["fees"][m], inv_diff=dyn["inv"][m] - sta["inv"][m],
                dyn_pnl=dyn["pnl"][m], sta_pnl=sta["pnl"][m], mask=m,
                fee_arb_mean=np.nanmean(dyn["fee_arb_mean"][m]), fee_noi_mean=np.nanmean(dyn["fee_noi_mean"][m]),
                sta_fee_mean=float(np.nanmean(sta["fee_arb_mean"][m])),
                n=int(m.sum()))


# ===========================================================================================
#                                       STATISTICS  (REUSED)
# ===========================================================================================
sharpe, pf, block_bootstrap, fmt_gate, fmt_years = clc.sharpe, clc.pf, clc.block_bootstrap, clc.fmt_gate, clc.fmt_years


def gate(r, x, L=BOOT_L):
    g = clc.block_bootstrap(r, x, L=L, B=BOOT_B, seed=SEED)
    g["gate_sharpe"] = bool(g["sharpe_lo"] > 0)
    g["gate_pf"] = bool(g["pf_lo"] > 1.0)
    g["clears"] = bool(g["gate_sharpe"] and g["gate_pf"])
    g["brutal_sharpe"] = bool(g["sharpe_lo"] > 0.5)
    g["brutal_pf"] = bool(g["pf_lo"] > 1.5)
    g["clears_brutal_margin"] = bool(g["brutal_sharpe"] and g["brutal_pf"])
    return g


def by_year(res: dict) -> dict:
    out = {}
    yrs = np.array([clc.yr_of(t) for t in res["days"]])
    for y in sorted(set(yrs.tolist())):
        m = yrs == y
        r, x = res["ret"][m], res["pnl"][m]
        out[y] = dict(n_days=int(m.sum()), net=float(x.sum()), ret_pct=float(x.sum() / CAPITAL * 100),
                      sharpe=sharpe(r), pf=pf(x),
                      fee_diff=float(res["fee_diff"][m].sum()), inv_diff=float(res["inv_diff"][m].sum()))
    return out


def fluke(res: dict) -> dict:
    by = by_year(res)
    best = max(by, key=lambda y: by[y]["net"])
    yrs = np.array([clc.yr_of(t) for t in res["days"]])
    m = yrs != best
    if m.sum() < 30:
        return dict(clears=False, excluded_year=int(best), note="fewer than 30 days remain")
    g = gate(res["ret"][m], res["pnl"][m])
    g["excluded_year"] = int(best)
    return g


def fmt_years_diff(by: dict) -> str:
    return "\n".join(
        f"    {y}: n={v['n_days']:3d} net {v['net']:>+10,.1f} ({v['ret_pct']:+6.3f}% of $250k) "
        f"Sharpe {v['sharpe']:+6.2f} PF {v['pf']:6.3f}  [fee {v['fee_diff']:>+9,.1f} | inv {v['inv_diff']:>+10,.1f}]"
        for y, v in by.items())


# ===========================================================================================
#                                       BUG HARNESS
# ===========================================================================================
def bug_harness() -> dict:
    out = {}
    # (1) OFF-BY-ONE #1: the v3 Swap event's sqrtPriceX96 is the price AFTER the swap.  Verified on
    #     200k real swaps: token0-in must LOWER sqrtp, and the exact single-tick CPMM update using
    #     sqrtp_{i-1} must reproduce sqrtp_i.
    d = DATA / PRIMARY
    a0 = np.asarray(np.load(d / "amount0.npy", mmap_mode="r")[5_000_000:5_200_000], float)
    a1 = np.asarray(np.load(d / "amount1.npy", mmap_mode="r")[5_000_000:5_200_000], float)
    sp = np.asarray(np.load(d / "sqrtp.npy", mmap_mode="r")[4_999_999:5_200_000], float)
    lq = np.asarray(np.load(d / "liq.npy", mmap_mode="r")[5_000_000:5_200_000], float)
    s0, s1 = sp[:-1], sp[1:]
    m0 = a0 > 0
    out["postswap_convention_token0in_lowers_sqrtp"] = float(np.mean(s1[m0] < s0[m0]))
    out["postswap_convention_token1in_raises_sqrtp"] = float(np.mean(s1[~m0] > s0[~m0]))
    fee = 500 / 1e6
    pred = np.where(m0, s0 / (1 + a0 * (1 - fee) * 1e6 * s0 / lq), s0 + a1 * (1 - fee) * 1e18 / lq)
    rel = np.abs(pred - s1) / s1
    out["cpmm_update_relerr_median"] = float(np.median(rel))
    out["cpmm_update_relerr_p99"] = float(np.percentile(rel, 99))
    out["cpmm_update_relerr_max"] = float(rel.max())
    # (2) OFF-BY-ONE #2: the external bar used must have CLOSED at or before t.
    T, C = load_ext("ETHUSDT")
    probe = np.array([T[1000] - 1, T[1000], T[1000] + 1, T[1000] + 59], np.int64)
    px, st = ext_at("ETHUSDT", probe)
    out["ext_bar_is_last_closed"] = dict(
        one_second_before_close=float(px[0] == C[999]), exactly_at_close=float(px[1] == C[1000]),
        one_second_after=float(px[2] == C[1000]), staleness_s=[float(x) for x in st])
    # (3) the arbitrage band closed form vs brute-force profit maximisation
    chk = []
    for f, c in [(0.0005, 0.0003), (0.003, 0.001), (0.01, 0.0)]:
        for direction in (0.995, 1.006):
            s_ext = 23090.0; s0_ = s_ext * direction
            blo, bhi = arb_band(s_ext, f, c)
            tgt = blo if s0_ < blo else (bhi if s0_ > bhi else s0_)
            bf, prof = _arb_bruteforce(s0_, s_ext, 2.4e19, f, c, 6, 18, 1.0, 1e12 / s_ext ** 2)
            chk.append(dict(f=f, c=c, s0_over_sext=direction, closed_form=tgt, bruteforce=bf,
                            rel_diff=abs(tgt - bf) / bf, bruteforce_profit_usd=prof))
    out["arb_band_vs_bruteforce"] = chk
    out["arb_band_max_rel_diff"] = float(max(x["rel_diff"] for x in chk))
    # (4) COST/FUNDING SIGN: raising the arb's cost must WIDEN the band; raising the pool fee too.
    b0 = arb_band(1.0, 0.0005, 0.0); b1 = arb_band(1.0, 0.0005, 0.001); b2 = arb_band(1.0, 0.003, 0.0)
    out["band_widens_with_cex_cost"] = bool((b1[0] < b0[0]) and (b1[1] > b0[1]))
    out["band_widens_with_pool_fee"] = bool((b2[0] < b0[0]) and (b2[1] > b0[1]))
    # (5) the one-sided property that motivates the placebo: V(s) has its MINIMUM at s = s_ext
    Lo, u0, d0, d1 = 1e18, 1.0, 6, 18
    s_ext = 23090.0; pe = 10.0 ** (d1 - d0) / s_ext ** 2
    Vf = lambda s: u0 * Lo * (1 / (s * 10 ** d0) + s * pe / 10 ** d1)                   # noqa: E731
    out["V_minimised_at_s_ext"] = dict(at_ext=Vf(s_ext), minus1pct=Vf(s_ext * 0.99), plus1pct=Vf(s_ext * 1.01),
                                       is_min=bool(Vf(s_ext) < Vf(s_ext * 0.99) and Vf(s_ext) < Vf(s_ext * 1.01)))
    # (6) fee-share denominator (own liquidity must be in the denominator)
    out["fee_share"] = dict(correct=1e15 / (1e15 + 2.4e19), wrong_active_only=1e15 / 2.4e19)
    # (7) the LP normalisation really is $250k at the real pool state
    s_ = 23090.0; Lown = CAPITAL * s_ * 10 ** 6 / 2.0
    out["L_own_marks_to_capital"] = float(2 * Lown / (s_ * 10 ** 6))
    return out


# ===========================================================================================
#      REAL FEE-ELASTICITY OF FLOW, MEASURED IN-SAMPLE (the assumption the model omits)
# ===========================================================================================
def real_fee_elasticity() -> dict:
    """Uniswap runs the controlled experiment for us: the SAME pair is quoted at two fee tiers, in
    the same window, on the same chain.  Compare the realised USD volume of the 5bp and 30bp pools.

    The pre-registered endogenisation assumes arbitrage flow is CAPTIVE (elasticity 0) and charges
    uninformed flow only a 5% haircut.  This measures what the elasticity actually is.
    """
    lo = int(dt.datetime(2021, 9, 1, tzinfo=dt.timezone.utc).timestamp())
    hi = int(dt.datetime(2026, 9, 8, tzinfo=dt.timezone.utc).timestamp())
    out = {}
    for k in ("USDC_WETH_005", "USDC_WETH_030", "USDT_WETH_005", "USDT_WETH_030"):
        p = POOLS[k]
        stable_is_t0 = p["d0"] == 6
        ts = np.load(DATA / k / "ts.npy", mmap_mode="r")
        amt = np.load(DATA / k / ("amount0.npy" if stable_is_t0 else "amount1.npy"), mmap_mode="r")
        N = len(ts); vol = 0.0; n = 0
        for i in range(0, N, 2_000_000):
            sl = slice(i, min(i + 2_000_000, N))
            t = np.asarray(ts[sl], np.int64)
            m = (t >= lo) & (t <= hi)
            if not m.any():
                continue
            vol += float(np.abs(np.asarray(amt[sl], float)[m]).sum()); n += int(m.sum())
        out[k] = dict(n_swaps=n, usd_volume=vol, fee_bp=p["fee_ppm"] / 100.0,
                      pool_fee_income_usd=vol * p["fee_ppm"] / 1e6)
    for pair, (a, b) in {"USDC/WETH": ("USDC_WETH_005", "USDC_WETH_030"),
                         "USDT/WETH": ("USDT_WETH_005", "USDT_WETH_030")}.items():
        va, vb = out[a]["usd_volume"], out[b]["usd_volume"]
        out[pair] = dict(volume_ratio_5bp_over_30bp=va / vb, fee_ratio=6.0,
                         implied_constant_elasticity=math.log(va / vb) / math.log(6.0),
                         fee_income_ratio_5bp_over_30bp=out[a]["pool_fee_income_usd"] / out[b]["pool_fee_income_usd"])
        log(f"    {pair}: 5bp ${va/1e9:7.1f}B / {out[a]['n_swaps']:>10,} swaps   vs   30bp ${vb/1e9:6.1f}B / {out[b]['n_swaps']:>9,} swaps")
        log(f"        volume ratio {va/vb:5.2f}x for a 6x fee difference on the IDENTICAL pair "
            f"-> implied elasticity eps = {out[pair]['implied_constant_elasticity']:.2f}")
        log(f"        realised POOL FEE INCOME: 5bp ${out[a]['pool_fee_income_usd']/1e6:7.1f}M vs 30bp "
            f"${out[b]['pool_fee_income_usd']/1e6:6.1f}M  (ratio {out[pair]['fee_income_ratio_5bp_over_30bp']:.2f}x)")
    return out


# ===========================================================================================
#                                          RUN
# ===========================================================================================
def run_pool(key: str, sc_name: str, full_controls: bool, sens: bool = False) -> dict:
    p = POOLS[key]
    tier = p["fee_ppm"] / 1e6
    sc = COST_SCENARIOS[sc_name]
    A = prep_pool(key, sc_name)
    N = len(A["ts"])
    log(f"\n{'='*118}\n[{key}] {p['role']}  tier={p['fee_ppm']}ppm  {N:,} swaps  scenario={sc_name} "
        f"(arb CEX {sc['arb_cex']*1e4:.0f}bp, gas {sc['gas_pct']}/{sc['prio']}, noise haircut {sc['noise_haircut']*100:.0f}%)")
    out = {"pool": key, "scenario": sc_name, "n_swaps": int(N), "tier_bp": tier * 1e4}

    # ---- fit (causal, expanding window, monthly) --------------------------------------------
    F = fit_monthly(A, sc, tier, tag=" dyn")
    first_eval_mon = min([m for m, v in F["chosen"].items() if v is not None], default=None)
    if first_eval_mon is None:
        log("    no month has enough training history -- skipped")
        return out
    fe_day = int(dt.datetime(first_eval_mon // 12, first_eval_mon % 12 + 1, 1, tzinfo=dt.timezone.utc).timestamp())
    out["first_eval_month"] = f"{first_eval_mon//12}-{first_eval_mon%12+1:02d}"
    ch = [v for v in F["chosen"].values() if v is not None]
    out["fit_params"] = dict(n_months=len(ch),
                             f0_bp=dict(min=min(x[0] for x in ch) * 1e4, med=float(np.median([x[0] for x in ch])) * 1e4,
                                        max=max(x[0] for x in ch) * 1e4),
                             a=dict(min=min(x[1] for x in ch), med=float(np.median([x[1] for x in ch])), max=max(x[1] for x in ch)),
                             b=dict(min=min(x[2] for x in ch), med=float(np.median([x[2] for x in ch])), max=max(x[2] for x in ch)),
                             modal=str(max(set(ch), key=ch.count)))
    log(f"    fitted f0 bp med {out['fit_params']['f0_bp']['med']:.1f} "
        f"[{out['fit_params']['f0_bp']['min']:.0f},{out['fit_params']['f0_bp']['max']:.0f}]  "
        f"a med {out['fit_params']['a']['med']}  b med {out['fit_params']['b']['med']}  modal {out['fit_params']['modal']}")

    # ---- the two headline arms ---------------------------------------------------------------
    t0 = time.time()
    S_sta = simulate(A, sc, tier, None, "static")
    S_dyn = simulate(A, sc, tier, F, "dynamic")
    R_sta, R_dyn = assemble(S_sta, A), assemble(S_dyn, A)
    D = diff_series(R_dyn, R_sta, A, fe_day)
    log(f"    sim {time.time()-t0:.0f}s   eval days {D['n']}  reanchors static/dyn "
        f"{S_sta['n_reanchor']}/{S_dyn['n_reanchor']}")
    if D["n"] < 60:
        log("    too few valid days")
        return out

    # ---- LEVEL diagnostics + calibration of the endogenised flow against the REAL flow --------
    # The REAL-FLOW arm replays every historical swap at the pool's real tier with NO arbitrage
    # re-solve: its fee income is, by construction, the pool's TRUE historical LP fee income.  If the
    # endogenised STATIC arm does not reproduce it, the counterfactual over- or under-arbs and every
    # downstream number is suspect.  This is a calibration check, not an arm.
    S_real = simulate(A, sc, tier, None, "static", endogenise=False)
    R_real = assemble(S_real, A)
    mm = R_sta["valid"] & (R_sta["days"] >= fe_day)
    lev = {}
    for nm, RR in (("REAL-FLOW(historical)", R_real), ("STATIC(endogenised)", R_sta), ("DYNAMIC", R_dyn)):
        lev[nm] = dict(lp_fee_usd=float(RR["fees"][mm].sum()), arb_vol_usd=float(RR["vol_arb"][mm].sum()),
                       noise_vol_usd=float(RR["vol_noise"][mm].sum()), n_arbside=int(RR["narb"][mm].sum()),
                       n_arb_exec=int(RR["nexec"][mm].sum()), n_swaps_exec=int(RR["nswap"][mm].sum()),
                       mean_abs_m_bp=float(np.nanmean(RR["absm"][mm]) * 1e4),
                       lp_pnl_usd=float(RR["pnl"][mm].sum()))
    out["levels"] = lev
    log("    LEVEL diagnostics over the evaluation window (LP = $250k):")
    for nm, v_ in lev.items():
        log(f"      {nm:24s} LP fee ${v_['lp_fee_usd']:>10,.0f}  LP P&L ${v_['lp_pnl_usd']:>12,.0f}  "
            f"arbvol ${v_['arb_vol_usd']/1e9:>7.2f}B  noisevol ${v_['noise_vol_usd']/1e9:>7.2f}B  "
            f"arb exec {v_['n_arb_exec']:>9,}/{v_['n_arbside']:>9,}  |m| {v_['mean_abs_m_bp']:>7.1f}bp")
    out["endogenised_static_fee_over_real_fee"] = (lev["STATIC(endogenised)"]["lp_fee_usd"]
                                                   / max(lev["REAL-FLOW(historical)"]["lp_fee_usd"], 1e-9))
    log(f"      calibration: endogenised-static LP fee / real historical LP fee = "
        f"{out['endogenised_static_fee_over_real_fee']:.3f}  (1.000 = perfectly calibrated)")

    # ---- static-arm validation against the REAL observed pool path ---------------------------
    v = np.isfinite(S_sta["s_at_b"]) & np.isfinite(S_sta["s_real_b"]) & (S_sta["s_real_b"] > 0)
    lr = np.log(S_sta["s_at_b"][v] / S_sta["s_real_b"][v])
    out["static_arm_vs_real_path"] = dict(n=int(v.sum()), median_abs_log_gap=float(np.median(np.abs(lr))),
                                          p95_abs_log_gap=float(np.percentile(np.abs(lr), 95)),
                                          corr_daily_logret=float(np.corrcoef(np.diff(np.log(S_sta["s_at_b"][v])),
                                                                              np.diff(np.log(S_sta["s_real_b"][v])))[0, 1]))
    log(f"    static-arm counterfactual vs REAL pool path: median |log gap| "
        f"{out['static_arm_vs_real_path']['median_abs_log_gap']:.2e}, "
        f"daily-logret corr {out['static_arm_vs_real_path']['corr_daily_logret']:.4f}")

    g = gate(D["ret"], D["pnl"])
    out["gate"] = g
    out["by_year"] = by_year(D)
    out["fluke"] = fluke(D)
    Lmed = float(np.median(np.asarray(A["L"][::max(1, N // 200_000)], float)))
    Lown_med = float(np.nanmedian(R_dyn["L_own"][R_dyn["valid"]]))
    lp_share = Lown_med / (Lown_med + Lmed)
    out["lp_share_of_active_liquidity_median"] = lp_share
    out["ann_pnl_usd"] = float(D["pnl"].sum() / max(D["n"], 1) * 365)
    out["ann_return_pct_on_250k"] = out["ann_pnl_usd"] / CAPITAL * 100
    out["fee_diff_total"] = float(D["fee_diff"].sum()); out["inv_diff_total"] = float(D["inv_diff"].sum())
    out["mean_fee_arb_bp"] = float(D["fee_arb_mean"] * 1e4); out["mean_fee_noise_bp"] = float(D["fee_noi_mean"] * 1e4)
    # Degeneracy disclosure: if the difference series has (almost) no losing days the profit factor
    # is not a meaningful statistic -- it is the signature of a near-deterministic construction.
    out["n_losing_days"] = int((D["pnl"] < 0).sum())
    out["frac_losing_days"] = float((D["pnl"] < 0).mean())
    out["min_daily_pnl"] = float(D["pnl"].min())
    out["pf_is_degenerate"] = bool(out["n_losing_days"] == 0)
    log(fmt_gate(g, f"  HEADLINE dyn-static [{sc_name}]"))
    log(f"    BRUTAL margin (Sharpe lo>0.5 & PF lo>1.5): {'PASS' if g['clears_brutal_margin'] else 'FAIL'}")
    log(f"    losing days {out['n_losing_days']}/{D['n']} ({out['frac_losing_days']*100:.2f}%)  "
        f"worst day ${out['min_daily_pnl']:+,.2f}"
        + ("   <-- PF DEGENERATE (no losing day): the series is near-deterministic, PF is meaningless"
           if out["pf_is_degenerate"] else ""))
    log(f"    net ${D['pnl'].sum():+,.0f} over {D['n']} days = {out['ann_return_pct_on_250k']:+.3f}%/yr on $250k "
        f"(fee {D['fee_diff'].sum():+,.0f}, inventory {D['inv_diff'].sum():+,.0f})")
    log(f"    mean realised fee: arb side {out['mean_fee_arb_bp']:.1f}bp, noise side {out['mean_fee_noise_bp']:.1f}bp "
        f"(static {tier*1e4:.0f}bp)  |  LP share of active liquidity {lp_share:.3e}")
    log(fmt_years_diff(out["by_year"]))
    log(fmt_gate(out["fluke"], f"  fluke (drop {out['fluke'].get('excluded_year')})") if "sharpe_point" in out["fluke"] else f"    fluke: {out['fluke']}")
    out["clears_bar"] = bool(g["clears"] and out["fluke"].get("clears", False))

    if not full_controls:
        return out

    # =======================================================================================
    #                       MANDATORY CONTROLS (BRUTAL gate 8)
    # =======================================================================================
    rng = np.random.default_rng(SEED)
    ctl = {}
    head = float(D["pnl"].sum())

    def arm(name, sim_kwargs, params=None, refit=None, note=""):
        Sd = simulate(A, sc, tier, params if params is not None else F, "dynamic", **sim_kwargs)
        Rd = assemble(Sd, A)
        Dd = diff_series(Rd, R_sta, A, fe_day)
        gg = gate(Dd["ret"], Dd["pnl"])
        frac = float(Dd["pnl"].sum() / head) if head != 0 else float("nan")
        ctl[name] = dict(net=float(Dd["pnl"].sum()), frac_of_headline=frac, n=Dd["n"],
                         sharpe=gg["sharpe_point"], sharpe_lo=gg["sharpe_lo"], pf=gg["pf_point"],
                         pf_lo=gg["pf_lo"], clears=gg["clears"], brutal=gg["clears_brutal_margin"],
                         fee_diff=float(Dd["fee_diff"].sum()), inv_diff=float(Dd["inv_diff"].sum()), note=note)
        log(fmt_gate(gg, f"  {name}"))
        log(f"      net ${Dd['pnl'].sum():+,.0f} = {frac*100:+.1f}% of the headline edge   {note}")
        return Dd

    # (A) SIDE placebo -- randomise which side is called the arbitrage side, refit on the placebo.
    flip = rng.random(N) < 0.5
    Fp = fit_monthly(A, sc, tier, flip_full=flip, tag=" placeboA")
    arm("PLACEBO-A side-shuffled", dict(flip=flip), params=Fp,
        note="fee LEVELS identical, targeting destroyed")
    # (B) TIME placebo -- the fee MAGNITUDE is set from a circularly shifted copy of the real
    #     mispricing / drift signal (same marginal distribution, zero contemporaneous information).
    #     The side call, the fee levels and the arbitrage economics are all left real, so this
    #     isolates "does conditioning the fee on the CURRENT state matter?".  Schedule held at the
    #     dynamic arm's own fitted parameters.
    K_ = 10.0 ** (p["d1"] - p["d0"])
    sp_ = np.asarray(A["s_pre"], float); pe_ = np.asarray(A["pext"], float)
    with np.errstate(divide="ignore", invalid="ignore"):
        absm_real = np.abs(K_ / (sp_ * sp_) / np.where(pe_ > 0, pe_, np.nan) - 1.0)
    absm_real = np.nan_to_num(absm_real, nan=0.0, posinf=0.0)
    shift = int(N // 3)
    arm("PLACEBO-B time-shifted magnitude",
        dict(mag_am=np.roll(absm_real, shift), mag_ad=np.roll(np.asarray(A["dpx"], float), shift)),
        note="fee magnitude driven by a decorrelated swap's signal")
    # (C) ELASTICITY control -- noise demand q ~ (f/f_static)^(-eps)
    for e in (0.5, 1.0, 2.0):
        arm(f"ELASTIC eps={e}", dict(eps=e), note="noise flow responds to the fee it is charged")
    # (D) ELEVATED-STATIC control -- flat fee = the dynamic arm's own realised average fee
    navg = float(np.nansum(S_dyn["fsum_arb"] + S_dyn["fsum_noi"]) / max(np.nansum(S_dyn["fn_arb"] + S_dyn["fn_noi"]), 1))
    S_fl = simulate(A, sc, tier, {"flat": navg}, "flat")
    R_fl = assemble(S_fl, A)
    D_fl = diff_series(R_fl, R_sta, A, fe_day)
    g_fl = gate(D_fl["ret"], D_fl["pnl"])
    ctl["ELEVATED-STATIC"] = dict(flat_fee_bp=navg * 1e4, net=float(D_fl["pnl"].sum()),
                                  frac_of_headline=float(D_fl["pnl"].sum() / head) if head else float("nan"),
                                  sharpe=g_fl["sharpe_point"], sharpe_lo=g_fl["sharpe_lo"], pf=g_fl["pf_point"],
                                  pf_lo=g_fl["pf_lo"], clears=g_fl["clears"], n=D_fl["n"],
                                  note="flat fee at the dynamic arm's own average -- isolates LEVEL from DYNAMICS")
    log(fmt_gate(g_fl, f"  ELEVATED-STATIC flat {navg*1e4:.1f}bp"))
    log(f"      net ${D_fl['pnl'].sum():+,.0f} = {ctl['ELEVATED-STATIC']['frac_of_headline']*100:+.1f}% of headline")
    # (E) NAIVE arm -- replay historical flow at the new fee (the invariant-flow trap)
    S_nv = simulate(A, sc, tier, F, "dynamic", endogenise=False)
    S_nvs = simulate(A, sc, tier, None, "static", endogenise=False)
    D_nv = diff_series(assemble(S_nv, A), assemble(S_nvs, A), A, fe_day)
    g_nv = gate(D_nv["ret"], D_nv["pnl"])
    ctl["NAIVE-replay"] = dict(net=float(D_nv["pnl"].sum()), ratio_naive_over_endogenised=
                               float(D_nv["pnl"].sum() / head) if head else float("nan"),
                               sharpe=g_nv["sharpe_point"], sharpe_lo=g_nv["sharpe_lo"], pf=g_nv["pf_point"],
                               pf_lo=g_nv["pf_lo"], clears=g_nv["clears"], n=D_nv["n"],
                               note="historical flow replayed at the new fee; by-construction biased, NOT quotable")
    log(fmt_gate(g_nv, "  NAIVE-replay (not quotable)"))
    log(f"      net ${D_nv['pnl'].sum():+,.0f} = {ctl['NAIVE-replay']['ratio_naive_over_endogenised']*100:+.1f}% of endogenised")
    # (F) f0 pinned at the pool's own tier -- pure asymmetry, no fee-level lever
    Fpin = fit_monthly(A, sc, tier, pin_f0=True, tag=" pinned")
    arm("F0-PINNED (pure asymmetry)", dict(), params=Fpin, note="f0 == static tier; only a,b fitted")
    # (G) BOTH sides elastic -- the arbitrageur has an outside venue too
    for e in (0.5, 1.0):
        arm(f"ELASTIC-BOTH eps={e}", dict(eps=e, eps_arb=e),
            note="toxic flow can route to a competing venue when this pool's fee rises")
    # (H) NO-TRADE reference: the pool never trades, so the LP is a static 50/50 basket.  This is the
    #     limit the "raise the toxic-side fee" lever moves toward.
    S_nt = simulate(A, sc, tier, None, "static", no_trade=True)
    D_nt = diff_series(assemble(S_nt, A), R_sta, A, fe_day)
    g_nt = gate(D_nt["ret"], D_nt["pnl"])
    ctl["NO-TRADE 50/50 hold"] = dict(net=float(D_nt["pnl"].sum()),
                                      frac_of_headline=float(D_nt["pnl"].sum() / head) if head else float("nan"),
                                      sharpe=g_nt["sharpe_point"], sharpe_lo=g_nt["sharpe_lo"],
                                      pf=g_nt["pf_point"], pf_lo=g_nt["pf_lo"], clears=g_nt["clears"], n=D_nt["n"],
                                      note="pool never trades; pure LVR-avoidance-by-not-being-an-AMM yardstick")
    log(fmt_gate(g_nt, "  NO-TRADE 50/50 hold (yardstick)"))
    log(f"      net ${D_nt['pnl'].sum():+,.0f} = {ctl['NO-TRADE 50/50 hold']['frac_of_headline']*100:+.1f}% of headline")
    # (I) FLAT-FEE SWEEP -- the decisive artefact demonstration.  If the difference-vs-static P&L is
    #     monotone increasing in a FLAT fee, the mechanism is "charge more", not "charge the toxic
    #     side more", and the fitted schedule's corner solution is just that monotonicity.
    swp = {}
    for fbp in (5.0, 10.0, 20.0, 30.0, 50.0, 100.0):
        Sf = simulate(A, sc, tier, {"flat": fbp / 1e4}, "flat")
        Df = diff_series(assemble(Sf, A), R_sta, A, fe_day)
        gf = gate(Df["ret"], Df["pnl"])
        swp[f"{fbp:.0f}bp"] = dict(net=float(Df["pnl"].sum()), frac_of_headline=float(Df["pnl"].sum() / head) if head else float("nan"),
                                   sharpe=gf["sharpe_point"], sharpe_lo=gf["sharpe_lo"], pf=gf["pf_point"],
                                   pf_lo=gf["pf_lo"], clears=gf["clears"], brutal=gf["clears_brutal_margin"],
                                   fee_diff=float(Df["fee_diff"].sum()), inv_diff=float(Df["inv_diff"].sum()))
        log(fmt_gate(gf, f"  FLAT-SWEEP {fbp:.0f}bp"))
        log(f"      net ${Df['pnl'].sum():+,.0f} = {swp[f'{fbp:.0f}bp']['frac_of_headline']*100:+.1f}% of headline "
            f"(fee {Df['fee_diff'].sum():+,.0f}, inv {Df['inv_diff'].sum():+,.0f})")
    ctl["FLAT-FEE-SWEEP"] = swp
    out["controls"] = ctl

    # ---- sensitivities ---------------------------------------------------------------------
    if sens:
        sen = {}
        for nm, kw in [("fmin=0.1bp,fmax=300bp", dict(fmin=1e-5, fmax=3e-2)),
                       ("fmin=2bp,fmax=50bp", dict(fmin=2e-4, fmax=5e-3)),
                       ("tau x5 (300s proxy)", dict(tau_mult=5.0)),
                       ("tau x0.5", dict(tau_mult=0.5)),
                       ("KCAP=1", dict(kcap=1.0)),
                       ("KCAP=10", dict(kcap=10.0))]:
            Sd = simulate(A, sc, tier, F, "dynamic", **kw)
            Dd = diff_series(assemble(Sd, A), R_sta, A, fe_day)
            gg = gate(Dd["ret"], Dd["pnl"])
            sen[nm] = dict(net=float(Dd["pnl"].sum()), sharpe=gg["sharpe_point"], sharpe_lo=gg["sharpe_lo"],
                           pf=gg["pf_point"], pf_lo=gg["pf_lo"], clears=gg["clears"], brutal=gg["clears_brutal_margin"])
            log(fmt_gate(gg, f"  SENS {nm}"))
        out["sensitivities"] = sen
    return out


def main():
    global CAPITAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--pools", default="")
    ap.add_argument("--scenarios", default="TYPICAL")
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--sens", action="store_true")
    ap.add_argument("--prep-only", action="store_true")
    ap.add_argument("--capital", type=float, default=CAPITAL,
                    help="capital tier (BRUTAL gate 10).  NOTE: the difference series is very nearly "
                         "scale-invariant because the LP never trades and bears no fixed cost, so a "
                         "capital sweep here is a check that gate 10 CANNOT fail, not a real test.")
    ap.add_argument("--out", default="results.json")
    a = ap.parse_args()
    CAPITAL = float(a.capital)
    keys = [k.strip() for k in a.pools.split(",") if k.strip()] or list(POOLS)
    scs = [s.strip() for s in a.scenarios.split(",") if s.strip()]
    t_start = time.time()
    log(f"run_utc={dt.datetime.now(dt.timezone.utc).isoformat()}")
    log(f"CAPITAL=${CAPITAL:,.0f}  tau={TAU}s  f_min/f_max={F_MIN*1e4:.0f}/{F_MAX*1e4:.0f}bp  KCAP={KCAP}  "
        f"boot B={BOOT_B} L={BOOT_L} seed={SEED}")
    log(BINANCE_FEE_NOTE)
    R = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), capital=CAPITAL, tau=TAU,
             f_min=F_MIN, f_max=F_MAX, kcap=KCAP, boot=dict(B=BOOT_B, L=BOOT_L, seed=SEED),
             binance_fee_note=BINANCE_FEE_NOTE, cost_scenarios=COST_SCENARIOS,
             gate_scenario=GATE_SCENARIO, grid=dict(f0_bp=GRID_F0_BP, a=GRID_A, b=GRID_B),
             pools={}, prior_result_cycle5_passive_lp=dict(
                 sharpe=-1.177, sharpe_ci=[-2.028, -0.652], pf=0.0143,
                 source="results_concentrated_liquidity_lp/results.json"))
    if a.prep_only:
        for k in keys:
            for s in scs:
                prep_pool(k, s)
        return 0
    log("\n" + "=" * 118 + "\nBUG HARNESS\n" + "=" * 118)
    bh = bug_harness()
    R["bug_harness"] = bh
    log(json.dumps({k: v for k, v in bh.items() if k != "arb_band_vs_bruteforce"}, indent=1, default=str))
    log(f"arb band closed-form vs brute force: max rel diff {bh['arb_band_max_rel_diff']:.3e}")
    log("\nREAL FEE-ELASTICITY OF FLOW (same pair, two fee tiers, same window -- the assumption the\n"
        "pre-registered endogenisation omits):")
    R["real_fee_elasticity"] = real_fee_elasticity()
    for k in keys:
        R["pools"].setdefault(k, {})
        for s in scs:
            R["pools"][k][s] = run_pool(k, s, full_controls=(a.controls and k in (PRIMARY, NEG_CONTROL) and s == GATE_SCENARIO),
                                        sens=(a.sens and k == PRIMARY and s == GATE_SCENARIO))
            (RES / a.out).write_text(json.dumps(R, indent=1, default=str))
    (RES / a.out).write_text(json.dumps(R, indent=1, default=str))
    (RES / a.out.replace(".json", ".log")).write_text("\n".join(_log), encoding="utf-8")
    log(f"\ntotal {time.time()-t_start:.0f}s -> {RES / a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
