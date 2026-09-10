#!/usr/bin/env python3
r"""
Just-In-Time Concentrated-Liquidity Provision on Uniswap v3 (single-swap LP position)
====================================================================================

CANDIDATE
    Mint a tight concentrated-liquidity position immediately before a specific large swap and burn
    it immediately after (mint / victim-swap / burn inside one Flashbots bundle), so the LP captures
    a diluted share of that swap's fee PLUS the swap's price impact -- acquiring inventory at a pool
    price displaced away from the CEX reference -- with no holding-period market risk.

SOURCE
    Llacer Trotti, Tang, El-Azouzi, Fanti & Sadoc Menasche,
    "Strategic Analysis of Just-In-Time Liquidity Provision in Concentrated Liquidity Market Makers",
    arXiv:2509.16157 (AFT 2025).

WHAT IS REUSED vs BUILT FRESH  (explicit, per the brief)
    REUSED (imported, not re-derived):
      * paper_candidate_concentrated_liquidity_optimal_range_lp.py  (alias `clc`)
          - _gas_tables()          real measured mint/burn/swap gas units, 6 epochs, on-chain measured
          - load_fee_history(6)    real eth_feeHistory base + reward p25/p50/p75, 7,809 samples
          - tick_sqrt / unit_amounts / snap_range   v3 position closed form, half-open tick convention
          - sharpe / pf / block_bootstrap / gate / fmt_gate   the project's standard statistics
      * paper_candidate_amm_inventory_conditioned_dynamic_fee.py    (alias `dyn`)
          - POOLS                  the 7 verified pool descriptors (decimals, tier, spacing, ext map)
          - load_ext / ext_at / ext_pair   real Binance 1m external reference matching
          - _gasprice_gwei         base+priority gwei at a timestamp
          - month_index
      * data/uniswap_v3_lp/<POOL>/dynfee_prep_TYPICAL/   the precomputed per-swap PRE-swap sqrtP
          (`s_pre`), matched Binance reference (`pext`,`u0`), and `ok` mask (built 2026-09-10 for the
          closed dynamic-fee work).  Only the *inputs* are reused; every P&L line below is new.
      * data/mevboost_bidtraces/bids/                    real per-slot MEV-Boost bid traces (cycle 7)
      * data/crypto_bookdepth/ETHUSDT_bookdepth.npz      real Binance order-book depth
    BUILT FRESH (all of it new to this script):
      - the JIT single-block position model (range selection, own-liquidity dilution, counterfactual
        post-swap price WITH own liquidity, LP token-flow accounting, CEX unwind leg)
      - the causal ex-ante decision rule and the separate realised (forward-marked) P&L
      - the bundle-tip / win-probability competition model and its MEV-Boost calibration
      - the gate-8 placebo arms (matched-count, label-shuffle, blind-JIT)
      - the whole bug harness and diagnostic battery
    NOT reused: applications/problem7_statarb_* (perp-basis / pairs stat-arb, a different framing and
      a different instrument).  Checked; nothing there bears on JIT LP, and nothing here contradicts it.

RIGOR GATE (project standard, non-negotiable)
    1  strictly causal            every decision input is observable before the block is built
    2  full real-data span        2021-05-05 .. 2026-09-08, real costs, no cost-free headline
    3  OOS by calendar year       6 buckets (2021 partial .. 2026 partial)
    4  95% block-bootstrap CI     on annualised Sharpe and profit factor, both must exclude breakeven
    5  fluke-window check         best calendar year excluded, must still clear gate 4
    6  explicit bug-class checks  look-ahead, off-by-one, cost/funding sign, cherry-picked window
BRUTAL MODE (this cycle)
    7  Sharpe CI low > 0.5 AND PF CI low > 1.5
    8  mandatory placebo BEFORE any clears_bar claim (this P&L is one-sided by construction)
    9  genuine capital-deployable position
    10 must clear at a real $250k tier

USAGE
    python paper_candidate_jit_liquidity_clmm_uniswap_v3.py            # full run
    python paper_candidate_jit_liquidity_clmm_uniswap_v3.py --quick    # primary pool only, smaller boot

VERIFIER ADDENDUM  (2026-09-10, adversarial pass over this script's own output)
    The gate cell REJECTS (Sharpe -0.07 [-9.16,+0.68], PF 0.908 [0.122,2.631]).  Four further checks
    were run because two things in the output above were bug signals, not results.  All four are
    reject-direction; all four make the REJECT stronger.  Companion scripts:
        jit_liquidity_clmm_negcontrol_and_cleanmark_diagnostics.py
        jit_liquidity_clmm_negcontrol_bugfix_verify.py
        jit_liquidity_clmm_capture_bound_audit.py
        jit_liquidity_clmm_model_error_selection_bias.py

    V1  THE PRE-REGISTERED NEGATIVE CONTROL PASSED HARDER THAN THE PRIMARY (+$158M, PF 157).
        Root cause 1, FIXED in this file: the USDC_PER_USDT branch of _pair_from() substituted a
        HARD-CODED pe = 1.0 whenever the Binance USDCUSDT quote was missing/out of range -- on 18.34%
        of that pool's rows.  A constant is not a reference price, so the engine "captured" a
        pool-vs-constant basis that does not exist.  Now NaN (row dropped).  The primary pool is
        bit-identical before and after (that branch never fires for an ETH-quoted pool), verified.
        Root cause 2, NOT fixable from the data on disk: see V4 -- the stable pool is where the
        single-active-range approximation is worst, and the control's residual +$149M is that.
        => THE NEGATIVE CONTROL IS NOT VALID AS A CONTROL.  Every PASSING arm in this study is
        therefore suspect; only the FAILING gate is safe, because both defects bias P&L UPWARD.

    V2  THE GATE MARK IS NOT NOISE-INDEPENDENT.  The decision uses close[k] (last closed 1m bar
        before the block); the pre-registered gate mark INTERP is a blend of close[k] and close[k+1]
        and so retains ~50% of the very noise `net_ex > 0` conditioned on.  On marks that share NO
        noise with the decision (+60s, +300s) the ONLY arm that ever cleared -- kappa=0, the
        monopolist JIT bot the paper models -- collapses from Sharpe +0.83 / PF 7.14 (PASS, BRUTAL-
        PASS, fluke PASS) to Sharpe +0.35 [-4.30,+0.92] / PF 1.789 [0.320,5.139] (FAIL, fluke FAIL).
        At the gate kappa=0.5 the clean mark gives net -$18,960,021 (vs -$1,348,785).

    V3  CAPITAL SIZING IS SOUND (the one thing that checked out clean).  payout <= deposit <= rho
        with ZERO violations in 395,133 primary and 1,974 control positions; no position settles more
        than its budget inside a block.  So gate 10 is well-posed and the $250k tier is real.

    V4  SELECTION ON MODEL ERROR -- the deepest problem, and the one the brief asked to quantify
        rather than assume small.  The swap log carries only ACTIVE-RANGE liquidity, so the post-swap
        price is predicted as s_hat = s0 + X(1-f)/L_active.  That is worst for large multi-tick swaps
        -- exactly the ones the rule selects, because a bigger predicted impact looks like a bigger
        profit.  Measured on the primary pool: the selected swaps' approximation error is ~5x the
        candidate population's at p90, and
            22.26% of selected positions (error > 1e-6) carry 68.81% of the net P&L
             3.62% (error > 1e-4)                       carry 32.45%
             0.54% (error > 1e-3)                       carry 12.96%
        Restricting to swaps the model actually prices correctly monotonically destroys the kappa=0
        arm: PF 7.14 -> 6.25 (tol 1e-3) -> 5.25 (1e-4, fluke now FAILS) -> 3.51 with Sharpe CI low
        -2.25 (1e-6, outright FAIL).  The apparent JIT edge is substantially an artifact of the
        approximation overstating price impact, and no cost tuning recovers it.

    NET: the candidate REJECTS at the gate, and the two attacks above independently kill the single
    arm that cleared.  The reject is not a knife-edge; it is over-determined.
"""
from __future__ import annotations

import datetime as dt
import gzip
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / "data" / "uniswap_v3_lp"
MEV = ROOT / "data" / "mevboost_bidtraces"
BOOK = ROOT / "data" / "crypto_bookdepth"
RES = HERE / "results_jit_liquidity_clmm"
RES.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
import paper_candidate_concentrated_liquidity_optimal_range_lp as clc      # noqa: E402
import paper_candidate_amm_inventory_conditioned_dynamic_fee as dyn        # noqa: E402

_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# ===========================================================================================
#                                        CONFIG
# ===========================================================================================
DAY = 86_400
LN_TICK = math.log(1.0001)

POOLS = dyn.POOLS                      # reused verbatim (7 pools, verified live on-chain 2026-09-08)
PRIMARY = "USDC_WETH_005"
NEG_CONTROL = "USDC_USDT_001"
POOL_ORDER = ["USDC_WETH_005", "USDC_WETH_030", "USDT_WETH_005", "USDT_WETH_030",
              "WBTC_WETH_030", "WBTC_USDC_030", "USDC_USDT_001"]

# which leg has to be flattened on the CEX to get back to the USD anchor (token0's USD unit `u0`)
UNWIND_LEGS = {                        # (unwind token0 leg?, unwind token1 leg?)
    "USDC_WETH_005": (False, True),    # USDC anchor, WETH risky
    "USDC_WETH_030": (False, True),
    "USDT_WETH_005": (True, False),    # token0 = WETH risky, token1 = USDT ~ anchor
    "USDT_WETH_030": (True, False),
    "WBTC_WETH_030": (True, True),     # both risky
    "WBTC_USDC_030": (True, False),    # token0 = WBTC risky
    "USDC_USDT_001": (False, True),    # USDT leg still needs a real CEX conversion
}
# which Binance book is used for the unwind slippage of each risky leg
UNWIND_BOOK = {"USDC_WETH_005": "ETHUSDT", "USDC_WETH_030": "ETHUSDT", "USDT_WETH_005": "ETHUSDT",
               "USDT_WETH_030": "ETHUSDT", "WBTC_WETH_030": "BTCUSDT", "WBTC_USDC_030": "BTCUSDT",
               "USDC_USDT_001": "ETHUSDT"}

CAPITALS = [50_000.0, 250_000.0, 1_000_000.0]
GATE_CAPITAL = 250_000.0               # brutal-mode gate 10
GATE_SCENARIO = "TYPICAL"
MIN_SWAP_USD = 25_000.0                # pre-filter; validated below (nothing smaller is ever profitable)
PADS = [0, 1, 2, 4]                    # tick-range padding enumeration (in tickSpacing units)
LOWN_FRACS = [0.25, 0.5, 0.75, 1.0]    # capital-budget grid for the "is the optimum interior?" check
UNWIND_LAG = "INTERP"                  # PRE-REGISTERED gate mark: linear-interpolated 1m close at the block ts
MARK_LAGS = [0, "INTERP", 60, 300]     # 0 = the stale pre-block reference (the paper's own mark)
BOOT_B, BOOT_L, SEED = 5000, 30, 20260910
W_GRID = [1.0, 0.5, 0.2]               # bundle-auction win probability
KAPPA_GRID = [0.0, 0.25, 0.5, 0.9, 0.998]

# ------------------------------------------------------------------ real, cited cost inputs
BINANCE_FEE_NOTE = (
    "Binance SPOT fee schedule, Regular User / VIP 0, read from binance.com/en/fee/schedule on "
    "2026-09-10: maker 0.1000%, taker 0.1000%; with the 25% BNB discount 0.0750%/0.0750%. "
    "(Identical to the rate recorded by the sibling dynamic-fee script on the same date.)")
GAS_NOTE = (
    "Gas UNITS: data/uniswap_v3_lp/gas_units_measured.json -- real on-chain measurement of 6 epochs "
    "(2021-10, 2022-06, 2023-06, 2024-06, 2025-06, 2026-09), 1500-block windows via "
    "gateway.tenderly.co/public/mainnet, percentiles of mint_new_position and burn_collect. "
    "Gas PRICE: data/uniswap_v3_lp/fee_history_6h.json -- real eth_feeHistory (baseFeePerGas + reward "
    "p25/p50/p75) every 6h, 7,809 samples covering the whole span. ETH/USD for the gas bill is the "
    "real Binance 1m close at the block.")

COST_SCENARIOS = {
    # gas_pct  : which measured gasUsed percentile for BOTH the mint and the burn leg
    # gas_mult : 1.0 = NonfungiblePositionManager gas as measured; 0.45 = hand-rolled searcher contract
    #            that calls pool.mint()/pool.burn()+collect() directly (OPTIMISTIC only, disclosed)
    # prio     : eth_feeHistory reward percentile (None -> zero priority fee, pre-London falls back to p25)
    # taker    : Binance SPOT taker fee on the unwind leg
    # slip_mult: multiplier on the measured-book-depth linear slippage model
    # kappa    : share of the ex-ante expected profit paid away as the Flashbots bundle tip
    "ZERO_COST":   dict(gas_pct=None,     gas_mult=0.0,  prio=None, taker=0.0,     slip_mult=0.0, kappa=0.0),
    "OPTIMISTIC":  dict(gas_pct="min",    gas_mult=0.45, prio=None, taker=0.00075, slip_mult=0.5, kappa=0.0),
    "TYPICAL":     dict(gas_pct="median", gas_mult=1.0,  prio=50,   taker=0.00100, slip_mult=1.0, kappa=0.5),
    "PESSIMISTIC": dict(gas_pct="p75",    gas_mult=1.0,  prio=75,   taker=0.00100, slip_mult=2.0, kappa=0.998),
}
NON_GRADEABLE = {"ZERO_COST", "OPTIMISTIC"}


# ===========================================================================================
#                          CALIBRATION 1 -- Flashbots bundle tip (real MEV-Boost traces)
# ===========================================================================================
def calibrate_bundle_tip(max_files_per_month: int = 25) -> dict:
    """How hard is on-chain block-space actually competed for?

    The per-slot MEV-Boost bid traces on disk give EVERY builder bid for a slot.  The gap between the
    winning bid and the runner-up is a direct, observable measure of how much of a block's value the
    winner gets to keep.  We extrapolate that competitive intensity one layer down, to the
    searcher->builder bundle auction that a JIT bot must win: kappa = 1 - median(1 - bid2/bid1).

    This is an EXTRAPOLATION ACROSS AUCTION LAYERS and is labelled as such -- it is used only as the
    PESSIMISTIC kappa.  The gate uses a deliberately generous kappa = 0.5.
    """
    root = MEV / "bids"
    if not root.exists():
        return dict(available=False)
    monthly = {}
    for mon in sorted(os.listdir(root)):
        p = root / mon
        gaps = []
        for f in sorted(os.listdir(p))[:max_files_per_month]:
            try:
                d = json.loads(gzip.open(p / f).read())
            except Exception:                                    # noqa: BLE001
                continue
            v = sorted({float(x[0]) for x in d}, reverse=True)
            if len(v) >= 2 and v[0] > 0:
                gaps.append(1.0 - v[1] / v[0])
        if gaps:
            monthly[mon] = dict(n_slots=len(gaps), median_gap=float(np.median(gaps)))
    g = np.array([v["median_gap"] for v in monthly.values()])
    out = dict(available=True, n_months=len(monthly), median_gap=float(np.median(g)),
               p10_gap=float(np.percentile(g, 10)), p90_gap=float(np.percentile(g, 90)),
               kappa_implied=float(1.0 - np.median(g)), monthly={k: v for k, v in monthly.items()})
    # delivered block value, for scale
    dv = []
    ddir = MEV / "delivered"
    if ddir.exists():
        for f in sorted(os.listdir(ddir))[::6]:
            try:
                rows = json.loads(gzip.open(ddir / f).read())
            except Exception:                                    # noqa: BLE001
                continue
            dv += [float(r["value"]) / 1e18 for r in rows]
    if dv:
        out["delivered_block_value_eth_median"] = float(np.median(dv))
        out["delivered_block_value_eth_p90"] = float(np.percentile(dv, 90))
    return out


# ===========================================================================================
#                          CALIBRATION 2 -- CEX unwind slippage (real Binance book depth)
# ===========================================================================================
_DEPTH: dict[str, dict] = {}


def depth_table(sym: str) -> dict:
    """Median USD notional resting within the first depth band (+/-1%) of the Binance book, by year.

    data/crypto_bookdepth/<SYM>_bookdepth.npz is a real Binance bookDepth series.  For an unwind of
    N USD we charge a LINEAR walk of that band:  slip_frac = slip_mult * 0.01 * N / depth1.
    """
    if sym in _DEPTH:
        return _DEPTH[sym]
    z = np.load(BOOK / f"{sym}_bookdepth.npz", allow_pickle=True)
    ts = np.asarray(z["ts_ms"], dtype=np.int64) // 1000
    d1 = (np.asarray(z["bid1"], float) + np.asarray(z["ask1"], float)) / 2.0
    m = np.isfinite(d1) & (d1 > 0)
    ts, d1 = ts[m], d1[m]
    yrs = np.array([dt.datetime.fromtimestamp(int(t), dt.timezone.utc).year for t in ts[::997]])
    d1s = d1[::997]
    by = {}
    for y in sorted(set(yrs.tolist())):
        by[int(y)] = float(np.median(d1s[yrs == y]))
    _DEPTH[sym] = dict(by_year=by, overall=float(np.median(d1s)), n=int(len(ts)),
                       first=int(ts[0]), last=int(ts[-1]))
    return _DEPTH[sym]


def depth_for(sym: str, years: np.ndarray) -> np.ndarray:
    T = depth_table(sym)
    ks = sorted(T["by_year"])
    lut = {}
    for y in np.unique(years):
        yy = min(ks, key=lambda k: abs(k - int(y)))          # years before the depth series -> nearest
        lut[int(y)] = T["by_year"][yy]
    uy, inv = np.unique(years, return_inverse=True)
    return np.array([lut[int(y)] for y in uy], float)[inv]


# ===========================================================================================
#                                  GAS  (units x gwei x ETHUSD)
# ===========================================================================================
_GT = None
_FH = None


def _fee_hist():
    global _FH
    if _FH is None:
        _FH = clc.load_fee_history(6)
    return _FH


def gas_units_at(ts: np.ndarray, leg: str, pct: str) -> np.ndarray:
    """Measured gasUsed for `leg` at percentile `pct`, nearest measurement epoch (vectorised)."""
    global _GT
    if _GT is None:
        _GT = clc._gas_tables()["gas_units"]
    ep_ts = {k: int(v.timestamp()) for k, v in clc.GAS_EPOCHS.items()}
    keys = sorted(ep_ts, key=lambda k: ep_ts[k])
    tv = np.array([ep_ts[k] for k in keys], np.int64)
    mids = (tv[:-1] + tv[1:]) / 2.0
    k = np.searchsorted(mids, ts.astype(np.float64), side="right")
    vals = np.array([_GT[key][leg][pct] for key in keys], float)
    return vals[k]


def jit_gas_usd(ts: np.ndarray, sc: dict) -> np.ndarray:
    """Mint + burn gas for one JIT bundle, in USD, at the real block's real gas price."""
    if sc["gas_pct"] is None or sc["gas_mult"] == 0.0:
        return np.zeros(len(ts))
    units = (gas_units_at(ts, "mint_new_position", sc["gas_pct"])
             + gas_units_at(ts, "burn_collect", sc["gas_pct"])) * sc["gas_mult"]
    gwei = dyn._gasprice_gwei(_fee_hist(), ts, sc["prio"])
    ethusd, _ = dyn.ext_at("ETHUSDT", ts)
    return units * gwei * 1e-9 * np.nan_to_num(ethusd, nan=0.0)


# ===========================================================================================
#                     DATA:  pre-filtered candidate swaps for one pool
# ===========================================================================================
FCOLS = ["ts", "block", "s_pre", "s_post", "L", "r0", "r1", "pext", "u0", "size_usd"]


def load_pool_candidates(key: str, chunk: int = 1_000_000, floor: float | None = None,
                         band_hi: float | None = None, stride: int = 1) -> dict:
    """One streaming pass over every real swap of the pool.

    Returns (a) the pre-filtered candidate set (size >= MIN_SWAP_USD and a usable external reference)
    held in memory, and (b) whole-population diagnostics computed over ALL swaps.
    """
    p = POOLS[key]
    d0, d1 = p["d0"], p["d1"]
    f = p["fee_ppm"] / 1e6
    pdir = DATA / key
    prep = pdir / "dynfee_prep_TYPICAL"
    A = {c: np.load(prep / f"{c}.npy", mmap_mode="r") for c in ["ts", "s_pre", "L", "a0", "a1", "pext", "u0", "ok"]}
    sq = np.load(pdir / "sqrtp.npy", mmap_mode="r")
    bl = np.load(pdir / "block.npy", mmap_mode="r")
    N = len(A["ts"])
    keep = {c: [] for c in FCOLS}
    n_ok = 0
    n_bad_sign = 0
    err_acc, err_big, sz_acc = [], [], []
    leff_acc = []
    t0 = time.time()
    for i in range(0, N, chunk):
        sl = slice(i, min(i + chunk, N))
        ok = np.asarray(A["ok"][sl]).astype(bool)
        ts = np.asarray(A["ts"][sl], dtype=np.int64)
        s0 = np.asarray(A["s_pre"][sl], float)
        s1 = np.asarray(sq[sl], float)
        L = np.asarray(A["L"][sl], float)
        a0 = np.asarray(A["a0"][sl], float)
        a1 = np.asarray(A["a1"][sl], float)
        pe = np.asarray(A["pext"][sl], float)
        u0 = np.asarray(A["u0"][sl], float)
        r0 = a0 * 10.0 ** d0
        r1 = a1 * 10.0 ** d1
        in1 = r1 > 0
        n_bad_sign += int(((r0 > 0) & (r1 > 0)).sum() + ((r0 <= 0) & (r1 <= 0)).sum())
        good = ok & (L > 0) & (s0 > 0) & (s1 > 0) & np.isfinite(s0) & np.isfinite(s1)
        # BUGFIX 2026-09-10 (verifier pass): the DECISION-time reference in dynfee_prep was built with
        # the same USDC_PER_USDT mapping and therefore carries the same hard-coded pe = 1.0 sentinel on
        # rows with no usable Binance USDCUSDT quote.  Those rows have no external reference at all, so
        # they cannot be traded against one -- drop them instead of marking against a constant.
        if p["ext_p"] == "USDC_PER_USDT":
            good = good & ~(pe == 1.0)
        n_ok += int(good.sum())
        # ---- whole-population diagnostic: single-active-range post-price error, and implied L_eff
        X = np.where(in1, r1, r0)
        Xn = np.abs(X) * (1.0 - f)
        with np.errstate(divide="ignore", invalid="ignore"):
            s1h = np.where(in1, s0 + Xn / L, 1.0 / (1.0 / s0 + Xn / L))
            rel = np.abs(s1h / s1 - 1.0)
            ds = np.where(in1, s1 - s0, 1.0 / s1 - 1.0 / s0)
            leff = Xn / np.where(np.abs(ds) > 0, ds, np.nan)
        sz = np.abs(a0) * u0
        gg = good & np.isfinite(rel)
        step = max(1, int(gg.sum()) // 200_000)
        err_acc.append(rel[gg][::step].copy())
        sz_acc.append(sz[gg][::step].copy())
        lr = (leff / L)[gg & np.isfinite(leff) & (leff > 0)]
        leff_acc.append(lr[::max(1, len(lr) // 100_000)].copy())
        big = good & (sz >= MIN_SWAP_USD)
        if big.any():
            err_big.append(rel[big & np.isfinite(rel)].copy())
        # ---- keep the candidate rows
        flo = MIN_SWAP_USD if floor is None else floor
        m = good & (sz >= flo)
        if band_hi is not None:
            m = m & (sz < band_hi)
        if stride > 1 and m.any():
            w = np.where(m)[0]
            m = np.zeros_like(m)
            m[w[(i + w) % stride == 0]] = True         # deterministic, block-position-independent
        if m.any():
            keep["ts"].append(ts[m]); keep["block"].append(np.asarray(bl[sl], float)[m].astype(np.int64))
            keep["s_pre"].append(s0[m]); keep["s_post"].append(s1[m]); keep["L"].append(L[m])
            keep["r0"].append(r0[m]); keep["r1"].append(r1[m]); keep["pext"].append(pe[m])
            keep["u0"].append(u0[m]); keep["size_usd"].append(sz[m])
    C = {c: (np.concatenate(keep[c]) if keep[c] else np.zeros(0)) for c in FCOLS}
    err = np.concatenate(err_acc) if err_acc else np.zeros(0)
    szs = np.concatenate(sz_acc) if sz_acc else np.zeros(0)
    eb = np.concatenate(err_big) if err_big else np.zeros(0)
    lf = np.concatenate(leff_acc) if leff_acc else np.zeros(0)
    diag = dict(
        n_swaps_total=int(N), n_usable=int(n_ok), n_candidates=int(len(C["ts"])),
        cand_frac=float(len(C["ts"]) / max(N, 1)), n_bad_sign=int(n_bad_sign),
        singletick_relerr_all_p50_p90_p99=[float(np.percentile(err, q)) if err.size else float("nan") for q in (50, 90, 99)],
        singletick_relerr_ge25k_p50_p90_p99_max=[float(np.percentile(eb, q)) if eb.size else float("nan") for q in (50, 90, 99)]
        + [float(eb.max()) if eb.size else float("nan")],
        frac_ge25k_multitick_gt_1e4=float((eb > 1e-4).mean()) if eb.size else float("nan"),
        Leff_over_Lact_p1_p50_p99=[float(np.percentile(lf, q)) if lf.size else float("nan") for q in (1, 50, 99)],
        load_seconds=round(time.time() - t0, 1),
        first_ts=int(A["ts"][0]), last_ts=int(A["ts"][N - 1]),
    )
    if szs.size:
        diag["swap_usd_p50_p90_p99"] = [float(np.percentile(szs, q)) for q in (50, 90, 99)]
    return dict(key=key, pool=p, C=C, diag=diag)


# ===========================================================================================
#                                THE JIT POSITION  (all fresh)
# ===========================================================================================
def jit_position(C: dict, p: dict, rho: float, pad: int, lown_frac: float = 1.0) -> dict:
    """Size and account one single-block JIT position per swap.  Pure function of the inputs.

    Range:      the tightest tickSpacing-snapped range that strictly contains the whole no-JIT swap
                path, widened by `pad` spacings on each side.
    Liquidity:  L_own = lown_frac * rho / (USD value of one unit of liquidity over that range at the
                PRE-swap price)  -- i.e. the entire capital budget as liquidity (the paper's optimum).
    Dilution:   phi = L_own / (L_active + L_own).  The JIT LP receives phi of the swap's fee AND phi
                of the swap's input, and pays out its own share of the output at the (now shallower)
                realised path price.
    """
    d0, d1 = p["d0"], p["d1"]
    f = p["fee_ppm"] / 1e6
    sp = p["spacing"]
    P0, P1 = 10.0 ** d0, 10.0 ** d1
    s0 = C["s_pre"]; L = C["L"]; r0 = C["r0"]; r1 = C["r1"]; pe = C["pext"]; u0 = C["u0"]
    in1 = r1 > 0
    Xn = np.where(in1, r1, r0) * (1.0 - f)                    # net input that actually moves the price
    with np.errstate(divide="ignore", invalid="ignore"):
        s1_hat = np.where(in1, s0 + Xn / L, 1.0 / (1.0 / s0 + Xn / L))    # causal, no own liquidity
    # ---- range (half-open [lo, hi), strictly containing s0 and the whole path)
    t0 = np.log(s0 * s0) / LN_TICK
    t1 = np.log(s1_hat * s1_hat) / LN_TICK
    tlo = np.minimum(t0, t1); thi = np.maximum(t0, t1)
    lo = (np.floor(tlo / sp) - pad) * sp
    hi = (np.floor(thi / sp) + 1 + pad) * sp
    sl_ = 1.0001 ** (lo / 2.0)
    sh_ = 1.0001 ** (hi / 2.0)
    # ---- capital -> liquidity
    valL = ((1.0 / s0 - 1.0 / sh_) / P0) * u0 + ((s0 - sl_) / P1) * pe * u0     # USD per unit of L
    ok = np.isfinite(valL) & (valL > 0)
    Lown = np.where(ok, lown_frac * rho / np.where(ok, valL, 1.0), 0.0)
    Ltot = L + Lown
    phi = Lown / Ltot
    # ---- realised path WITH the JIT liquidity in place
    with np.errstate(divide="ignore", invalid="ignore"):
        s1p = np.where(in1, s0 + Xn / Ltot, 1.0 / (1.0 / s0 + Xn / Ltot))
    # ---- LP token flows (raw units, signed: + into the LP)
    dr0 = np.where(in1, -Lown * (1.0 / s0 - 1.0 / s1p), phi * r0)
    dr1 = np.where(in1, phi * r1, -Lown * (s0 - s1p))
    leg0_h = dr0 / P0          # human token0 delta
    leg1_h = dr1 / P1          # human token1 delta
    away = np.abs(10.0 ** (d1 - d0) / s1_hat ** 2 - pe) > np.abs(10.0 ** (d1 - d0) / s0 ** 2 - pe)
    return dict(in1=in1, s1_hat=s1_hat, s1p=s1p, Lown=Lown, phi=phi, leg0=leg0_h, leg1=leg1_h,
                away=away, lo=lo, hi=hi, ok=ok)


def mark_value(Q: dict, P: np.ndarray, U: np.ndarray) -> np.ndarray:
    """USD value of the LP's token delta marked at external price P (token0/token1) and unit U (USD/token0)."""
    return Q["leg0"] * U + Q["leg1"] * P * U


def unwind_cost(Q: dict, key: str, P: np.ndarray, U: np.ndarray, sc: dict, years: np.ndarray) -> np.ndarray:
    """Real Binance taker fee + measured-book linear slippage on the legs that must actually be traded."""
    u_t0, u_t1 = UNWIND_LEGS[key]
    N = np.zeros(len(P))
    if u_t0:
        N = N + np.abs(Q["leg0"] * U)
    if u_t1:
        N = N + np.abs(Q["leg1"] * P * U)
    if sc["slip_mult"] == 0.0 and sc["taker"] == 0.0:
        return np.zeros(len(P))
    dep = depth_for(UNWIND_BOOK[key], years)
    slip = sc["slip_mult"] * 0.01 * N / np.maximum(dep, 1.0)
    return N * (sc["taker"] + slip)


# ===========================================================================================
#                       ENGINE:  causal selection -> realised daily P&L
# ===========================================================================================
_YB = None


def _years_of(ts: np.ndarray) -> np.ndarray:
    """Vectorised UTC calendar year of a unix-second array (searchsorted on year boundaries)."""
    global _YB
    if _YB is None:
        ys = np.arange(2015, 2040)
        _YB = (np.array([int(dt.datetime(int(y), 1, 1, tzinfo=dt.timezone.utc).timestamp()) for y in ys], np.int64), ys)
    b, ys = _YB
    return ys[np.clip(np.searchsorted(b, ts, side="right") - 1, 0, len(ys) - 1)]


def _ext_interp(sym: str, ts: np.ndarray) -> np.ndarray:
    """LINEAR interpolation of the real Binance 1m close series at the exact instant `ts`.

    Only 1m closes exist, so the true CEX price at a block timestamp is unobserved; it lies between
    the close before and the close after.  The step function used for the DECISION (dyn.ext_at) is
    the close BEFORE, so marking the unwind at that same series is mechanically self-confirming.
    Interpolating brings in the close AFTER, which the decision never saw.
    """
    T, C = dyn.load_ext(sym)
    k = np.clip(np.searchsorted(T, ts, side="right") - 1, 0, len(T) - 2)
    t0 = T[k].astype(np.float64); t1 = T[k + 1].astype(np.float64)
    w = np.clip((ts.astype(np.float64) - t0) / np.maximum(t1 - t0, 1.0), 0.0, 1.0)
    px = C[k] * (1.0 - w) + C[k + 1] * w
    bad = (np.searchsorted(T, ts, side="right") - 1 < 0) | ~np.isfinite(px) | (px <= 0)
    return np.where(bad, np.nan, px)


def _pair_from(getter, p: dict, ts: np.ndarray):
    """Same token mapping as dyn.ext_pair, but with a pluggable price getter (step or interpolated)."""
    e = p["ext_p"]
    eth = getter("ETHUSDT", ts)
    if p["ext_u0"] == "ONE":
        u0 = np.ones(len(ts))
    elif p["ext_u0"] == "BTC":
        u0 = getter("BTCUSDT", ts)
    else:
        u0 = eth
    if e == "ETH":
        pe = eth
    elif e == "INV_ETH":
        pe = 1.0 / eth
    elif e == "INV_BTC":
        pe = 1.0 / getter("BTCUSDT", ts)
    elif e == "ETH_OVER_BTC":
        pe = eth / getter("BTCUSDT", ts)
    elif e == "USDC_PER_USDT":
        q = getter("USDCUSDT", ts)
        good = np.isfinite(q) & (q > 0.5) & (q < 2.0)
        # BUGFIX 2026-09-10 (verifier pass): this branch used to fall back to a HARD-CODED pe = 1.0
        # whenever the Binance USDCUSDT quote was missing or out of range.  That is not a reference
        # price, it is a constant, and the pool price wanders around it -- so the strategy "captured"
        # a pool-vs-constant basis that is pure fiction.  18.34% of the USDC/USDT pool's rows hit that
        # sentinel, and it was the main reason the PRE-REGISTERED NEGATIVE CONTROL printed +$158M.
        # A missing reference must be NaN (-> row dropped by the `bad` mask), never an invented 1.0.
        pe = np.where(good, 1.0 / np.where(good, q, 1.0), np.nan)
    else:
        raise ValueError(e)
    return u0, pe


def _fwd_ref(p: dict, ts: np.ndarray, lag):
    """Reference used to mark the CEX unwind.

      lag = 0        the stale pre-block close -- the SAME series the decision used (self-confirming)
      lag = "INTERP" linear interpolation of the 1m closes at the exact block timestamp (best estimate
                     of the price at the block; only half its noise was seen by the decision)
      lag = 60       the close of the 1m bar CONTAINING the block: shares NO noise with the decision
                     mark, but carries up to 60s of genuine post-block drift
      lag = 300      +5 minutes, a slow-hedger stress case
    """
    if lag == "INTERP":
        u0, pe = _pair_from(_ext_interp, p, ts)
    else:
        u0, pe = _pair_from(lambda s, t: dyn.ext_at(s, t)[0], p, ts + int(lag))
    bad = ~(np.isfinite(pe) & (pe > 0) & np.isfinite(u0) & (u0 > 0))
    return np.nan_to_num(u0, nan=0.0), np.nan_to_num(pe, nan=0.0), bad


def evaluate_pool(P: dict, rho: float, sc_name: str, *, pad: int = 0, lown_frac: float = 1.0,
                  mark_lag=UNWIND_LAG, kappa: float | None = None) -> dict:
    """Per-swap ex-ante decision variables and realised P&L for every candidate swap of one pool."""
    key = P["key"]; p = P["pool"]; C = P["C"]
    sc = dict(COST_SCENARIOS[sc_name])
    if kappa is not None:
        sc["kappa"] = kappa
    Q = jit_position(C, p, rho, pad, lown_frac)
    ts = C["ts"]
    if "_years" not in P:
        P["_years"] = _years_of(ts)
    years = P["_years"]
    # ---- ex-ante (decision time): everything marked at the last CLOSED Binance bar before the block
    v_ex = mark_value(Q, C["pext"], C["u0"])
    uw_ex = unwind_cost(Q, key, C["pext"], C["u0"], sc, years)
    ck = f"_gas_{sc_name}"
    if ck not in P:
        P[ck] = jit_gas_usd(ts, sc)
    gas = P[ck]
    net_ex = v_ex - gas - uw_ex
    # ---- realised: marked at the forward reference the hedge can actually be printed against
    mk = f"_mark_{mark_lag}"
    if mk not in P:
        P[mk] = _fwd_ref(p, ts, mark_lag)
    u0f, pef, badf = P[mk]
    v_re = mark_value(Q, pef, u0f)
    uw_re = unwind_cost(Q, key, pef, u0f, sc, years)
    tip = sc["kappa"] * np.maximum(net_ex, 0.0)
    net_re = v_re - gas - uw_re - tip
    net_re = np.where(badf, net_ex - tip, net_re)              # no forward bar -> fall back to the ex-ante mark
    return dict(key=key, pool=p, rho=rho, sc_name=sc_name, sc=sc, Q=Q, ts=ts, years=years,
                block=C["block"], size=C["size_usd"], gas=gas, tip=tip,
                net_ex=net_ex, net_re=net_re, gross_ex=v_ex, gross_re=v_re, uw_ex=uw_ex, uw_re=uw_re,
                n_badfwd=int(badf.sum()))


def one_per_block(sel: np.ndarray, score: np.ndarray, block: np.ndarray) -> np.ndarray:
    """Keep only the single best-scoring selected opportunity per block (a JIT bundle occupies the slot)."""
    idx = np.where(sel)[0]
    if idx.size == 0:
        return sel
    order = np.lexsort((-score[idx], block[idx]))
    idx = idx[order]
    first = np.ones(idx.size, bool)
    first[1:] = block[idx][1:] != block[idx][:-1]
    out = np.zeros(len(sel), bool)
    out[idx[first]] = True
    return out


def daily_series(E: dict, sel: np.ndarray, w: float = 1.0, seed: int = SEED,
                 t_lo: int | None = None, t_hi: int | None = None) -> dict:
    """Aggregate the selected opportunities into a full daily P&L / return series."""
    ts = E["ts"]
    idx = np.where(sel)[0]
    if w < 1.0:
        rng = np.random.default_rng(seed)
        idx = idx[rng.random(idx.size) < w]
    lo = (int(t_lo if t_lo is not None else ts[0]) // DAY)
    hi = (int(t_hi if t_hi is not None else ts[-1]) // DAY)
    days = np.arange(lo, hi + 1, dtype=np.int64)
    pnl = np.zeros(days.size)
    cnt = np.zeros(days.size)
    if idx.size:
        b = (ts[idx] // DAY - lo).astype(np.int64)
        pnl = np.bincount(b, weights=E["net_re"][idx], minlength=days.size)[:days.size]
        cnt = np.bincount(b, minlength=days.size)[:days.size].astype(float)
    return dict(days=days * DAY, pnl=pnl, ret=pnl / E["rho"], n=cnt, n_trades=int(idx.size),
                net=float(pnl.sum()), sel_idx=idx)


# ===========================================================================================
#                                       STATISTICS  (reused)
# ===========================================================================================
def gate_of(S: dict, B: int = BOOT_B) -> dict:
    g = clc.block_bootstrap(S["ret"], S["pnl"], L=BOOT_L, B=B, seed=SEED)
    g["gate_sharpe"] = bool(g["sharpe_lo"] > 0)
    g["gate_pf"] = bool(g["pf_lo"] > 1.0)
    g["clears"] = bool(g["gate_sharpe"] and g["gate_pf"])
    g["brutal_sharpe"] = bool(g["sharpe_lo"] > 0.5)
    g["brutal_pf"] = bool(g["pf_lo"] > 1.5)
    g["clears_brutal"] = bool(g["brutal_sharpe"] and g["brutal_pf"])
    return g


def fmt_g(g: dict, label: str) -> str:
    tag = "PASS" if g["clears"] else "FAIL"
    bt = "BRUTAL-PASS" if g.get("clears_brutal") else "brutal-fail"
    return (f"{label:52s} n={g['n']:5d}  Sharpe {g['sharpe_point']:+7.2f} [{g['sharpe_lo']:+7.2f},{g['sharpe_hi']:+7.2f}]  "
            f"PF {g['pf_point']:8.3f} [{g['pf_lo']:7.3f},{g['pf_hi']:8.3f}]  {tag}  {bt}")


def by_year(S: dict) -> dict:
    yrs = np.array([dt.datetime.fromtimestamp(int(t), dt.timezone.utc).year for t in S["days"]])
    out = {}
    for y in sorted(set(yrs.tolist())):
        m = yrs == y
        out[int(y)] = dict(n_days=int(m.sum()), n_trades=int(S["n"][m].sum()), net=float(S["pnl"][m].sum()),
                           sharpe=clc.sharpe(S["ret"][m]), pf=clc.pf(S["pnl"][m]))
    return out


def fmt_years(by: dict, rho: float) -> str:
    L = []
    for y, v in by.items():
        L.append(f"      {y}: days={v['n_days']:3d} trades={v['n_trades']:7d} net {v['net']:>+13,.0f} "
                 f"({100*v['net']/rho:+8.1f}% of capital) Sharpe {v['sharpe']:+7.2f} PF {v['pf']:8.3f}")
    return "\n".join(L)


def fluke_check(S: dict, B: int = BOOT_B) -> dict:
    by = by_year(S)
    if not by:
        return dict(clears=False, note="no data")
    best = max(by, key=lambda y: by[y]["net"])
    yrs = np.array([dt.datetime.fromtimestamp(int(t), dt.timezone.utc).year for t in S["days"]])
    m = yrs != best
    if m.sum() < 30:
        return dict(clears=False, excluded_year=int(best), note="<30 days remain")
    g = gate_of(dict(ret=S["ret"][m], pnl=S["pnl"][m]), B=B)
    g["excluded_year"] = int(best)
    g["excluded_year_net"] = by[best]["net"]
    return g


# ===========================================================================================
#                                    BUG HARNESS
# ===========================================================================================
def bug_harness() -> dict:
    out = {}
    # (1) half-open in-range convention
    lo, hi = 100, 200
    tk = np.array([99, 100, 150, 199, 200, 201])
    inr = (tk >= lo) & (tk < hi)
    out["halfopen_lower_in"] = bool(inr[1]); out["halfopen_upper_out"] = bool(not inr[4])
    # (2) fee-share denominator must dilute
    Lo, La, fee = 1e18, 4e18, 100.0
    out["fee_share_diluted"] = Lo / (La + Lo) * fee
    out["fee_share_if_undiluted_bug"] = Lo / La * fee
    out["fee_share_overstatement_pct_if_bug"] = (out["fee_share_if_undiluted_bug"] / out["fee_share_diluted"] - 1) * 100
    # (3) v3 closed form: full-range value == 2 L sqrtP
    s, Lq = 2.0e4, 1e18
    a0, a1 = clc.unit_amounts(clc.MIN_TICK, clc.MAX_TICK, s)
    out["fullrange_value_over_2LsqrtP"] = float((Lq * a0 * s * s + Lq * a1) / (2 * Lq * s))
    # (4) JIT limits on a synthetic pool: L_own -> 0 gives zero P&L; L_own -> inf captures the whole swap
    p = dict(d0=6, d1=18, fee_ppm=500, spacing=10)
    f = 0.0005
    s0 = 16307.0
    Lact = 1.75e19
    r1 = 300.0 * 1e18                                     # 300 WETH sold into the pool
    pe = 10.0 ** 12 / s0 ** 2                             # external == pool mid
    C = dict(s_pre=np.array([s0]), L=np.array([Lact]), r0=np.array([-1.0]), r1=np.array([r1]),
             pext=np.array([pe]), u0=np.array([1.0]))
    tiny = jit_position(C, p, 1e-9, 0)
    huge = jit_position(C, p, 1e15, 0)
    out["Lown_to_zero_pnl"] = float(mark_value(tiny, C["pext"], C["u0"])[0])
    out["Lown_to_inf_phi"] = float(huge["phi"][0])
    # with phi -> 1 and external == pre-swap mid, the LP must capture (fee + half the impact) of the swap
    v_h = float(mark_value(huge, C["pext"], C["u0"])[0])
    notional = 300.0 * pe
    out["Lown_to_inf_capture_bp_of_notional"] = v_h / notional * 1e4
    out["Lown_to_inf_capture_ge_fee_bp"] = bool(v_h / notional * 1e4 >= f * 1e4 * 0.99)
    # (5) sign conventions on the same synthetic swap at a realistic budget
    mid = jit_position(C, p, 250_000.0, 0)
    out["token1_in_LP_receives_token1"] = bool(mid["leg1"][0] > 0)
    out["token1_in_LP_pays_token0"] = bool(mid["leg0"][0] < 0)
    out["token1_in_price_rises"] = bool(mid["s1p"][0] > s0)
    out["own_liquidity_reduces_impact"] = bool(mid["s1p"][0] < mid["s1_hat"][0])
    # (6) cost monotonicity
    ts = np.array([1717200000], np.int64)
    g_lo = float(jit_gas_usd(ts, COST_SCENARIOS["OPTIMISTIC"])[0])
    g_md = float(jit_gas_usd(ts, COST_SCENARIOS["TYPICAL"])[0])
    g_hi = float(jit_gas_usd(ts, COST_SCENARIOS["PESSIMISTIC"])[0])
    out["gas_usd_optimistic_typical_pessimistic"] = [round(g_lo, 2), round(g_md, 2), round(g_hi, 2)]
    out["gas_monotone"] = bool(g_lo < g_md < g_hi)
    # (7) look-ahead / staleness of the decision reference must be >= 0 and <= 60s
    tt = np.array([1717200000, 1717200030, 1717200059], np.int64)
    _, st = dyn.ext_at("ETHUSDT", tt)
    out["ref_staleness_seconds"] = [float(x) for x in st]
    out["ref_never_from_the_future"] = bool((st >= 0).all())
    # (8) forward mark must be strictly later than the decision mark
    pp = POOLS[PRIMARY]
    _, p_ex, _ = _fwd_ref(pp, np.array([1717200030], np.int64), 0)
    _, p_fw, _ = _fwd_ref(pp, np.array([1717200030], np.int64), 60)
    _, p_ip, _ = _fwd_ref(pp, np.array([1717200030], np.int64), "INTERP")
    out["interp_mark_between_prev_and_next"] = bool(min(p_ex[0], p_fw[0]) <= p_ip[0] <= max(p_ex[0], p_fw[0]))
    out["decision_mark_vs_forward_mark"] = [float(p_ex[0]), float(p_fw[0])]
    out["forward_mark_differs"] = bool(p_ex[0] != p_fw[0])
    return out


def independent_pnl_check(P: dict, rho: float, n_sample: int = 200_000, seed: int = 7) -> dict:
    """FULLY INDEPENDENT re-derivation of the LP capture on real rows, from a different starting point.

    The engine computes the LP's token deltas from the v3 closed form and marks both legs.
    This check instead prices the LP's OWN EXECUTION: the JIT LP sells token0 into the swap at raw
    average price s0*s1p, so its P&L in the input token is
        (token_in received incl. fee share)  -  (token_out paid) x P_ext_raw
    Agreement to float precision means the capture is not double-counted or inflated.

    Also enforces an economic upper bound: capture <= own fee share + own share of the swap's impact.
    And reports the paper's own profitability split (price pushed AWAY from vs TOWARD the reference).
    """
    C = P["C"]; p = P["pool"]
    d0, d1 = p["d0"], p["d1"]; f = p["fee_ppm"] / 1e6
    Q = jit_position(C, p, rho, 0)
    n = len(C["ts"])
    rng = np.random.default_rng(seed)
    k = rng.choice(n, min(n_sample, n), replace=False)
    s0 = C["s_pre"][k]; r0 = C["r0"][k]; r1 = C["r1"][k]; pe = C["pext"][k]; u0 = C["u0"][k]
    Lown = Q["Lown"][k]; phi = Q["phi"][k]; s1p = Q["s1p"][k]; in1 = Q["in1"][k]
    v_script = mark_value({c: Q[c][k] for c in ("leg0", "leg1")}, pe, u0)
    Praw = (1.0 / pe) * 10.0 ** (d1 - d0)                  # external RAW price, token1 per token0
    Xin = np.where(in1, r1, r0)
    Xn = Xin * (1.0 - f)
    v_ind = np.empty(len(k))
    m = in1
    v_ind[m] = ((phi[m] * Xn[m] + phi[m] * Xin[m] * f) - Lown[m] * (1.0 / s0[m] - 1.0 / s1p[m]) * Praw[m]) \
        / 10.0 ** d1 * pe[m] * u0[m]
    m = ~in1
    v_ind[m] = ((phi[m] * Xn[m] + phi[m] * Xin[m] * f) - Lown[m] * (s0[m] - s1p[m]) / Praw[m]) \
        / 10.0 ** d0 * u0[m]
    dif = v_ind - v_script
    rel = np.abs(dif) / np.maximum(np.abs(v_script), 1.0)
    notional = np.where(in1, np.abs(r1) / 10.0 ** d1 * pe * u0, np.abs(r0) / 10.0 ** d0 * u0)
    bound = phi * notional * f + np.abs(notional) * np.abs(1.0 - (s0 * s1p) / Praw)
    aw = Q["away"][k]
    return dict(n=int(len(k)), max_abs_diff_usd=float(np.nanmax(np.abs(dif))),
                max_rel_diff=float(np.nanmax(rel)),
                mean_script=float(np.nanmean(v_script)), mean_independent=float(np.nanmean(v_ind)),
                n_exceeding_economic_bound=int((v_script > bound + 1e-6).sum()),
                away_mean_capture=float(np.nanmean(v_script[aw])), away_frac_pos=float((v_script[aw] > 0).mean()),
                toward_mean_capture=float(np.nanmean(v_script[~aw])), toward_frac_pos=float((v_script[~aw] > 0).mean()))


def data_bug_checks(P: dict) -> dict:
    """Bug checks that need the real arrays: fee convention, off-by-one on s_pre, sign sanity."""
    key = P["key"]; p = P["pool"]; C = P["C"]
    d0, d1 = p["d0"], p["d1"]; f = p["fee_ppm"] / 1e6
    n = len(C["ts"])
    k = np.arange(0, n, max(1, n // 300_000))
    s0 = C["s_pre"][k]; s1 = C["s_post"][k]; L = C["L"][k]
    r0 = C["r0"][k]; r1 = C["r1"][k]
    in1 = r1 > 0
    X = np.where(in1, r1, r0)
    with np.errstate(divide="ignore", invalid="ignore"):
        pred_fee = np.where(in1, s0 + X * (1 - f) / L, 1.0 / (1.0 / s0 + X * (1 - f) / L))
        pred_nofee = np.where(in1, s0 + X / L, 1.0 / (1.0 / s0 + X / L))
        e_fee = np.abs(pred_fee / s1 - 1.0)
        e_nofee = np.abs(pred_nofee / s1 - 1.0)
    ok = np.isfinite(e_fee) & np.isfinite(e_nofee)
    return dict(
        pool=key, n_checked=int(ok.sum()),
        relerr_median_fee_REMOVED=float(np.median(e_fee[ok])),
        relerr_median_fee_NOT_removed=float(np.median(e_nofee[ok])),
        fee_convention_correct=bool(np.median(e_fee[ok]) <= np.median(e_nofee[ok])),
        # off-by-one: s_pre[i] must equal the previous swap's post-price, i.e. predicting s_post from
        # s_pre must work; predicting s_pre from s_post (a one-step shift) must NOT.
        relerr_median_if_shifted_by_one=float(np.median(np.abs(pred_fee[1:] / s1[:-1] - 1.0)[np.isfinite(pred_fee[1:] / s1[:-1])])),
    )


# ===========================================================================================
#                                        REPORTING
# ===========================================================================================
def size_bucket(sz: np.ndarray, years: np.ndarray, nq: int = 10) -> np.ndarray:
    """(year, size-decile) bucket id, deciles computed within each year."""
    out = np.zeros(len(sz), np.int64)
    for i, y in enumerate(sorted(set(years.tolist()))):
        m = years == y
        if m.sum() < nq:
            out[m] = i * nq
            continue
        q = np.quantile(sz[m], np.linspace(0, 1, nq + 1)[1:-1])
        out[m] = i * nq + np.searchsorted(q, sz[m], side="right")
    return out


def placebo_matched(E: dict, sel_main: np.ndarray, seed: int) -> np.ndarray:
    """GATE-8 arm A: same number of positions, same (year x size-decile) composition, but the SWAPS
    ARE CHOSEN AT RANDOM inside each bucket -- the ex-post-knowledge conditioning is destroyed while
    the size/period exposure is preserved exactly."""
    b = size_bucket(E["size"], E["years"])
    rng = np.random.default_rng(seed)
    out = np.zeros(len(sel_main), bool)
    for bid in np.unique(b[sel_main]):
        pool_idx = np.where(b == bid)[0]
        k = int((b[sel_main] == bid).sum())
        if k <= 0 or pool_idx.size == 0:
            continue
        pick = rng.choice(pool_idx, size=min(k, pool_idx.size), replace=False)
        out[pick] = True
    return out


def placebo_label(E: dict, thresh: float, seed: int) -> np.ndarray:
    """GATE-8 arm A': the literal instruction -- permute the 'overpriced' label inside (year x size-
    decile) buckets, then apply the SAME profitability filter."""
    b = size_bucket(E["size"], E["years"])
    rng = np.random.default_rng(seed)
    away = E["Q"]["away"].copy()
    shuf = away.copy()
    for bid in np.unique(b):
        m = np.where(b == bid)[0]
        shuf[m] = away[rng.permutation(m)]
    return shuf & (E["net_ex"] > thresh) & E["Q"]["ok"]


def run_pool_full(P: dict, rho: float, sc_name: str, *, B: int = BOOT_B, w: float = 1.0,
                  kappa: float | None = None, mark_lag=UNWIND_LAG, quiet: bool = False) -> dict:
    E = evaluate_pool(P, rho, sc_name, mark_lag=mark_lag, kappa=kappa)
    sel = (E["net_ex"] > 0.0) & E["Q"]["away"] & E["Q"]["ok"]
    sel = one_per_block(sel, E["net_ex"], E["block"])
    S = daily_series(E, sel, w=w)
    g = gate_of(S, B=B)
    return dict(E=E, sel=sel, S=S, g=g)


def floor_probe(lo: float = 5_000.0, stride: int = 4, B: int = 2000) -> None:
    """Is the REJECT an artifact of the $25k pre-filter?

    Re-loads the primary pool over the band [lo, MIN_SWAP_USD) -- i.e. exactly the swaps the main run
    throws away -- 1-in-`stride` subsampled to fit in memory, and prices their INCREMENTAL contribution
    at the gate cell and at the paper (kappa=0) cell.  Daily P&L is scaled by `stride` so the sum is an
    unbiased estimate of the whole band's contribution.
    """
    log("=" * 118)
    log(f"FLOOR PROBE -- the [${lo:,.0f}, ${MIN_SWAP_USD:,.0f}) band that the main run pre-filters away")
    log(f"  1-in-{stride} deterministic subsample, daily P&L scaled by {stride}x (unbiased for the band total)")
    log("=" * 118)
    Pb = load_pool_candidates(PRIMARY, floor=lo, band_hi=MIN_SWAP_USD, stride=stride)
    log(f"  band candidates kept: {Pb['diag']['n_candidates']:,} (of {Pb['diag']['n_swaps_total']:,} pool swaps)")
    out = {}
    for kp in (0.0, 0.5):
        E = evaluate_pool(Pb, GATE_CAPITAL, GATE_SCENARIO, kappa=kp)
        sel = one_per_block((E["net_ex"] > 0) & E["Q"]["away"] & E["Q"]["ok"], E["net_ex"], E["block"])
        S = daily_series(E, sel)
        S = dict(S, pnl=S["pnl"] * stride, ret=S["ret"] * stride, net=S["net"] * stride)
        g = gate_of(S, B=B)
        k = np.where(sel)[0]
        out[f"kappa={kp}"] = dict(net_band_estimate=float(S["net"]), n_sub=int(S["n_trades"]),
                                  mean_per_trade=float(E["net_re"][k].mean()) if k.size else 0.0,
                                  **{c: g[c] for c in ("sharpe_point", "sharpe_lo", "pf_point", "pf_lo", "clears")})
        log(fmt_g(g, f"  band-only kappa={kp} (scaled) trades~{stride*S['n_trades']:,}"))
        log(f"        estimated band net ${S['net']:>14,.0f}   mean realised per position "
            f"${(E['net_re'][k].mean() if k.size else 0):+.2f}")
        del E, S
    log("  -> read against the main run's own >=$25k numbers: a NEGATIVE band contribution means the $25k")
    log("     floor was, if anything, FLATTERING the strategy, and the reject is not a floor artifact.")
    (RES / "jit_floor_probe.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "jit_floor_probe.log").write_text("\n".join(_log_lines), encoding="utf-8")


def main() -> None:
    if "--floorprobe" in sys.argv:
        floor_probe()
        return
    quick = "--quick" in sys.argv
    B = 1500 if quick else BOOT_B
    t_start = time.time()
    log("=" * 118)
    log("CANDIDATE: Just-In-Time Concentrated-Liquidity Provision (single-swap LP position), Uniswap v3 Ethereum mainnet")
    log("SOURCE   : Llacer Trotti, Tang, El-Azouzi, Fanti & Sadoc Menasche, arXiv:2509.16157 (AFT 2025)")
    log(f"RUN      : {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC   quick={quick}")
    log("=" * 118)

    # ---------------------------------------------------------------- cost provenance
    log("\n[COSTS] real, dated, cited -- no invented numbers")
    log("  " + BINANCE_FEE_NOTE)
    log("  " + GAS_NOTE)
    dep_eth = depth_table("ETHUSDT"); dep_btc = depth_table("BTCUSDT")
    log(f"  Binance book depth (real, data/crypto_bookdepth): ETHUSDT median +/-1%-band notional "
        f"${dep_eth['overall']:,.0f} ({dep_eth['n']:,} snapshots, "
        f"{dt.datetime.fromtimestamp(dep_eth['first'],dt.timezone.utc):%Y-%m-%d}..{dt.datetime.fromtimestamp(dep_eth['last'],dt.timezone.utc):%Y-%m-%d}); "
        f"BTCUSDT ${dep_btc['overall']:,.0f}.  Unwind slippage = slip_mult * 1% * N / depth1.")
    log(f"      depth by year ETHUSDT: " + ", ".join(f"{y}:${v/1e6:,.1f}M" for y, v in sorted(dep_eth["by_year"].items())))
    log("      (the depth series starts 2023-01; 2021-2022 unwinds are charged at the nearest available year -- disclosed)")
    tipcal = calibrate_bundle_tip()
    if tipcal.get("available"):
        log(f"  MEV-Boost bid traces (real, data/mevboost_bidtraces/bids, {tipcal['n_months']} months): "
            f"median winner-vs-runner-up gap = {tipcal['median_gap']*100:.3f}% of block value "
            f"(p10 {tipcal['p10_gap']*100:.3f}%, p90 {tipcal['p90_gap']*100:.3f}%)")
        log(f"      -> implied competitive give-up kappa = {tipcal['kappa_implied']:.4f}.  Used as the PESSIMISTIC "
            f"bundle tip.  This is an EXTRAPOLATION from the builder->proposer auction to the searcher->builder")
        log(f"      auction (one layer down) and is labelled as such.  The GATE deliberately uses a generous kappa=0.5.")
        if "delivered_block_value_eth_median" in tipcal:
            log(f"      delivered block value: median {tipcal['delivered_block_value_eth_median']:.4f} ETH, "
                f"p90 {tipcal['delivered_block_value_eth_p90']:.4f} ETH")
    log("  COST SCENARIOS (OPTIMISTIC and ZERO_COST are NON-GRADEABLE; the gate is TYPICAL):")
    for k, v in COST_SCENARIOS.items():
        log(f"      {k:12s} gas_pct={str(v['gas_pct']):7s} gas_mult={v['gas_mult']:.2f} prio={str(v['prio']):5s} "
            f"taker={v['taker']*100:.4f}% slip_mult={v['slip_mult']:.1f} kappa={v['kappa']:.3f}")

    # ---------------------------------------------------------------- bug harness (unit level)
    log("\n[BUG HARNESS] unit-level, independent of the data")
    bh = bug_harness()
    for k, v in bh.items():
        log(f"      {k:42s} {v}")
    assert bh["halfopen_lower_in"] and bh["halfopen_upper_out"], "half-open tick convention broken"
    assert abs(bh["Lown_to_zero_pnl"]) < 1e-6, "L_own -> 0 must give zero P&L"
    assert bh["Lown_to_inf_phi"] > 0.999, "L_own -> inf must give phi -> 1"
    assert bh["own_liquidity_reduces_impact"], "adding own liquidity must reduce the swap's price impact"
    assert bh["gas_monotone"], "cost scenarios must be monotone in gas"
    assert bh["ref_never_from_the_future"], "external reference must never come from the future"
    log("      -> all unit assertions PASS")

    # ---------------------------------------------------------------- load pools
    pools = [PRIMARY] if quick else POOL_ORDER
    log(f"\n[DATA] streaming every real Swap event of {len(pools)} pool(s); pre-filter = usable external "
        f"reference AND swap notional >= ${MIN_SWAP_USD:,.0f}")
    PD = {}
    pool_diag = {}

    def _describe(key: str) -> None:
        d = PD[key]["diag"]
        pool_diag[key] = d
        log(f"  {key:15s} {d['n_swaps_total']:>10,} swaps  usable {d['n_usable']:>10,}  candidates {d['n_candidates']:>9,} "
            f"({100*d['cand_frac']:5.2f}%)  {dt.datetime.fromtimestamp(d['first_ts'],dt.timezone.utc):%Y-%m-%d}"
            f"..{dt.datetime.fromtimestamp(d['last_ts'],dt.timezone.utc):%Y-%m-%d}  [{d['load_seconds']}s]")
        log(f"      single-active-range approximation error |s_hat/s_actual-1|: all swaps "
            f"p50={d['singletick_relerr_all_p50_p90_p99'][0]:.2e} p90={d['singletick_relerr_all_p50_p90_p99'][1]:.2e} "
            f"p99={d['singletick_relerr_all_p50_p90_p99'][2]:.2e}")
        log(f"      ... restricted to the >= ${MIN_SWAP_USD/1e3:.0f}k swaps that actually matter: "
            f"p50={d['singletick_relerr_ge25k_p50_p90_p99_max'][0]:.2e} p90={d['singletick_relerr_ge25k_p50_p90_p99_max'][1]:.2e} "
            f"p99={d['singletick_relerr_ge25k_p50_p90_p99_max'][2]:.2e} max={d['singletick_relerr_ge25k_p50_p90_p99_max'][3]:.2e}; "
            f"frac with err>1e-4 = {d['frac_ge25k_multitick_gt_1e4']:.4f}")
        log(f"      implied L_eff / L_active (realised path vs active-range liquidity) p1/p50/p99: "
            f"{d['Leff_over_Lact_p1_p50_p99'][0]:.4f} / {d['Leff_over_Lact_p1_p50_p99'][1]:.4f} / {d['Leff_over_Lact_p1_p50_p99'][2]:.4f}")
        if d["n_bad_sign"]:
            log(f"      WARNING {d['n_bad_sign']:,} swaps with a non-standard amount0/amount1 sign pair")
        c = data_bug_checks(PD[key])
        log(f"      BUG CHECK n={c['n_checked']:>8,}  |s_hat/s_actual-1| median, fee REMOVED "
            f"{c['relerr_median_fee_REMOVED']:.3e}  vs fee NOT removed {c['relerr_median_fee_NOT_removed']:.3e}  "
            f"-> fee convention {'OK' if c['fee_convention_correct'] else 'WRONG'}; "
            f"deliberately-shifted-by-one control {c['relerr_median_if_shifted_by_one']:.3e}")

    PD[PRIMARY] = load_pool_candidates(PRIMARY)
    _describe(PRIMARY)

    # ---------------------------------------------------------------- independent re-derivation
    log("\n[INDEPENDENT RE-DERIVATION] the LP capture recomputed from a different starting point")
    log("  (own average EXECUTION price s0*s1p vs the engine's closed-form token deltas)")
    ic = independent_pnl_check(PD[PRIMARY], GATE_CAPITAL)
    log(f"      n={ic['n']:,}  max |abs diff| = ${ic['max_abs_diff_usd']:.3e}   max rel diff = {ic['max_rel_diff']:.3e}")
    log(f"      mean capture: engine ${ic['mean_script']:+.4f}  vs independent ${ic['mean_independent']:+.4f}")
    log(f"      rows exceeding the economic upper bound (own fee + own impact): {ic['n_exceeding_economic_bound']:,}")
    log(f"      paper's profitability split, stale mark: price pushed AWAY from the reference -> mean "
        f"${ic['away_mean_capture']:+.2f} (frac>0 {ic['away_frac_pos']:.4f}); pushed TOWARD it -> mean "
        f"${ic['toward_mean_capture']:+.2f} (frac>0 {ic['toward_frac_pos']:.4f})")
    assert ic["max_rel_diff"] < 1e-6, "independent re-derivation disagrees with the engine"
    assert ic["n_exceeding_economic_bound"] == 0, "capture exceeds its economic upper bound somewhere"

    # ---------------------------------------------------------------- pre-filter validation
    log("\n[PRE-FILTER VALIDATION] is the $25k notional floor safe?")
    Pv = PD[PRIMARY]
    Ev = evaluate_pool(Pv, max(CAPITALS), "OPTIMISTIC")           # most generous costs, biggest budget
    small = Ev["size"] < 50_000
    log(f"  Under the MOST generous gradeable setting (OPTIMISTIC costs, rho=${max(CAPITALS):,.0f}), of the "
        f"{int(small.sum()):,} candidate swaps in [$25k,$50k) only {int((Ev['net_ex'][small] > 0).sum()):,} "
        f"have positive ex-ante net; best ex-ante net in that band = ${float(Ev['net_ex'][small].max() if small.any() else 0):,.2f}.")
    _fp = float((Ev["net_ex"][small] > 0).mean()) if small.any() else 0.0
    log(f"  -> {100*_fp:.3f}% of the [$25k,$50k) band is ex-ante profitable even under the most generous gradeable "
        f"costs. The floor is {'SAFE (the band is essentially all unprofitable, so the unobserved <$25k tail is too)' if _fp < 0.01 else 'NOT obviously safe -- disclosed as a live limitation, the sub-$25k tail is untested'}.")

    # ---------------------------------------------------------------- range / budget optimum (paper's claim)
    log("\n[RANGE + BUDGET OPTIMUM] the paper predicts the optimum is the tightest range and the FULL budget")
    net_by_pad = {}
    for pad in PADS:
        Ep = evaluate_pool(Pv, GATE_CAPITAL, GATE_SCENARIO, pad=pad)
        net_by_pad[pad] = Ep["net_ex"]
    stackp = np.vstack([net_by_pad[p] for p in PADS])
    argp = np.argmax(stackp, axis=0)
    m_any = stackp.max(axis=0) > 0
    log(f"  tick-range padding argmax over the {int(m_any.sum()):,} swaps with any positive ex-ante net: " +
        ", ".join(f"pad={PADS[i]}:{100*float((argp[m_any]==i).mean()):.2f}%" for i in range(len(PADS))))
    net_by_lf = {}
    for lf in LOWN_FRACS:
        El = evaluate_pool(Pv, GATE_CAPITAL, GATE_SCENARIO, lown_frac=lf)
        net_by_lf[lf] = El["net_ex"]
    stackl = np.vstack([net_by_lf[l] for l in LOWN_FRACS])
    argl = np.argmax(stackl, axis=0)
    m_any2 = stackl.max(axis=0) > 0
    log(f"  capital-budget argmax (interior vs full budget) over {int(m_any2.sum()):,} such swaps: " +
        ", ".join(f"{int(LOWN_FRACS[i]*100)}%:{100*float((argl[m_any2]==i).mean()):.2f}%" for i in range(len(LOWN_FRACS))))
    log("  -> pre-registered prediction was pad=0 (tightest range) and 100% of budget; the two lines above are the "
        "measured argmax shares on real data.  Everything downstream is run at the PRE-REGISTERED pad=0, 100%.")
    del net_by_pad, net_by_lf, stackp, stackl, Ep, El

    # ---------------------------------------------------------------- MARK SENSITIVITY (the decisive check)
    log("\n[MARK SENSITIVITY] the decision is made against a STALE reference (last closed Binance 1m bar before")
    log("  the block).  A hedge can only actually be printed AFTER the block lands.  If the 'edge' is really")
    log("  stale-reference noise it will evaporate when the unwind is marked forward.")
    log("  (run at kappa=0 so that the ONLY thing changing across the rows is the mark)")
    mark_net = {}
    for lag in MARK_LAGS:
        R = run_pool_full(Pv, GATE_CAPITAL, GATE_SCENARIO, B=max(400, B // 5), mark_lag=lag, kappa=0.0)
        kk = np.where(R["sel"])[0]
        mark_net[str(lag)] = dict(net=float(R["S"]["net"]), n=int(R["S"]["n_trades"]),
                                  mean_ex=float(R["E"]["net_ex"][kk].mean()) if kk.size else 0.0,
                                  mean_re=float(R["E"]["net_re"][kk].mean()) if kk.size else 0.0,
                                  hit=float((R["E"]["net_re"][kk] > 0).mean()) if kk.size else 0.0,
                                  sharpe=R["g"]["sharpe_point"], pf=R["g"]["pf_point"])
        tag = ({0: "stale pre-block close -- SAME series as the decision",
                "INTERP": "interpolated 1m close AT the block ts (GATE MARK)"}
               .get(lag, f"forward mark: bar close at block ts + {lag}s"))
        log(f"  mark={str(lag):>7s}  {tag:56s} trades={R['S']['n_trades']:>7,} net ${R['S']['net']:>14,.0f}  "
            f"Sharpe {R['g']['sharpe_point']:+7.2f}  PF {R['g']['pf_point']:8.3f}  "
            f"mean/trade ex-ante ${mark_net[str(lag)]['mean_ex']:+8.2f} realised ${mark_net[str(lag)]['mean_re']:+8.2f}  "
            f"hit {mark_net[str(lag)]['hit']:.4f}")
        del R
    a_stale = mark_net["0"]["net"]; a_gate = mark_net[str(UNWIND_LAG)]["net"]
    surv = (a_gate / a_stale) if a_stale > 0 else float("nan")
    art = (1.0 - surv) if np.isfinite(surv) else float("nan")
    log(f"  -> hit rate AT THE STALE MARK = {mark_net['0']['hit']:.4f} (selection is `net_ex > 0` evaluated at that")
    log(f"     very price, so any value materially below 1.0 would itself be a bug; a value of 1.0 is a mechanical")
    log(f"     non-negativity, not a signal).  Hit rate at the honest mark = {mark_net[str(UNWIND_LAG)]['hit']:.4f}.")
    if np.isfinite(surv):
        log(f"     Honest mark keeps {100*surv:.2f}% of the stale-marked headline "
            f"(${a_gate:,.0f} of ${a_stale:,.0f}) -> {100*art:.2f}% of the paper-style marked edge is a marking artifact.")
    else:
        log(f"     Stale-marked headline is ${a_stale:,.0f} (not positive), so a surviving-fraction ratio is not "
            f"meaningful; honest-marked net is ${a_gate:,.0f}.")

    # ---------------------------------------------------------------- P&L decomposition
    log("")
    log("[DECOMPOSITION] where does the money come from / go?  gate setting, honest mark")
    Ed = evaluate_pool(Pv, GATE_CAPITAL, GATE_SCENARIO)
    seld = one_per_block((Ed["net_ex"] > 0) & Ed["Q"]["away"] & Ed["Q"]["ok"], Ed["net_ex"], Ed["block"])
    kd = np.where(seld)[0]
    pp = POOLS[PRIMARY]; ftier = pp["fee_ppm"] / 1e6
    fee_usd = (Ed["Q"]["phi"][kd] * np.where(Ed["Q"]["in1"][kd],
               np.abs(PD[PRIMARY]["C"]["r1"][kd]) / 10.0 ** pp["d1"] * PD[PRIMARY]["C"]["pext"][kd],
               np.abs(PD[PRIMARY]["C"]["r0"][kd]) / 10.0 ** pp["d0"]) * PD[PRIMARY]["C"]["u0"][kd] * ftier)
    n = max(kd.size, 1)
    log(f"      per selected position, mean USD:  pool-fee share (phi x tier x size) {fee_usd.mean():+10.2f}")
    log(f"                                        markout vs the honest CEX mark    {(Ed['gross_re'][kd].mean() - fee_usd.mean()):+10.2f}")
    log(f"                                        = gross realised                  {Ed['gross_re'][kd].mean():+10.2f}")
    log(f"                                        - gas (mint+burn)                 {-Ed['gas'][kd].mean():+10.2f}")
    log(f"                                        - CEX unwind (taker+slippage)     {-Ed['uw_re'][kd].mean():+10.2f}")
    log(f"                                        - bundle tip (kappa=0.5)          {-Ed['tip'][kd].mean():+10.2f}")
    log(f"                                        = NET realised                    {Ed['net_re'][kd].mean():+10.2f}")
    log(f"      (for comparison, gross marked at the STALE decision price: {Ed['gross_ex'][kd].mean():+10.2f})")
    decomp = dict(fee=float(fee_usd.mean()), markout=float(Ed["gross_re"][kd].mean() - fee_usd.mean()),
                  gross_re=float(Ed["gross_re"][kd].mean()), gross_ex=float(Ed["gross_ex"][kd].mean()),
                  gas=float(Ed["gas"][kd].mean()), unwind=float(Ed["uw_re"][kd].mean()),
                  tip=float(Ed["tip"][kd].mean()), net=float(Ed["net_re"][kd].mean()), n=int(kd.size))

    # ---------------------------------------------------------------- selectivity sweep (IN-SAMPLE, disclosed)
    log("")
    log("[SELECTIVITY SWEEP] does taking only the very best ex-ante opportunities rescue it?")
    log("  (this is an IN-SAMPLE search over a free parameter and is reported as a diagnostic, NOT as a result)")
    sweep = {}
    for thr in [0.0, 100.0, 500.0, 2000.0, 10000.0]:
        st = one_per_block((Ed["net_ex"] > thr) & Ed["Q"]["away"] & Ed["Q"]["ok"], Ed["net_ex"], Ed["block"])
        Ss = daily_series(Ed, st)
        gs = gate_of(Ss, B=max(300, B // 10))
        sweep[thr] = dict(net=float(Ss["net"]), n=int(Ss["n_trades"]), sharpe=gs["sharpe_point"],
                          sharpe_lo=gs["sharpe_lo"], pf=gs["pf_point"], pf_lo=gs["pf_lo"], clears=gs["clears"])
        log(f"      min ex-ante edge > ${thr:>9,.0f}: trades={Ss['n_trades']:>7,} net ${Ss['net']:>13,.0f}  "
            f"Sharpe {gs['sharpe_point']:+6.2f} [{gs['sharpe_lo']:+6.2f},{gs['sharpe_hi']:+6.2f}]  "
            f"PF {gs['pf_point']:6.3f} [{gs['pf_lo']:6.3f},{gs['pf_hi']:6.3f}]  {'PASS' if gs['clears'] else 'FAIL'}")
    del Ed

    # ---------------------------------------------------------------- MAIN GRID
    log("\n" + "=" * 118)
    log("MAIN RESULT -- primary pool USDC/WETH 0.05%, realised P&L marked at the forward (post-block) reference")
    log("=" * 118)
    grid = {}
    for sc_name in ["ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"]:
        for rho in CAPITALS:
            R = run_pool_full(Pv, rho, sc_name, B=B)
            grid[(sc_name, rho)] = R
            note = "  (NON-GRADEABLE)" if sc_name in NON_GRADEABLE else ""
            log(fmt_g(R["g"], f"{sc_name:12s} rho=${rho:>10,.0f} trades={R['S']['n_trades']:>7,}") + note)
            log(f"      net ${R['S']['net']:>15,.0f}   = {100*R['S']['net']/rho:>10,.1f}% of capital over the full span "
                f"({R['S']['ret'].size} days, {365*R['S']['net']/rho/max(R['S']['ret'].size,1)*100:,.1f}%/yr simple)")
    GATE = grid[(GATE_SCENARIO, GATE_CAPITAL)]

    # ---------------------------------------------------------------- GATE 3: OOS by year
    log("\n[GATE 3 -- OOS BY CALENDAR YEAR]  gate setting = TYPICAL costs, rho=$250,000, kappa=0.5, w=1.0")
    byy = by_year(GATE["S"])
    log(fmt_years(byy, GATE_CAPITAL))
    n_pos = sum(1 for v in byy.values() if v["net"] > 0)
    log(f"      positive years: {n_pos}/{len(byy)}")

    # ---------------------------------------------------------------- GATE 5: fluke
    log("\n[GATE 5 -- FLUKE-WINDOW CHECK]  best calendar year excluded")
    fl = fluke_check(GATE["S"], B=B)
    if "sharpe_point" in fl:
        log(fmt_g(fl, f"  excl {fl['excluded_year']} (net ${fl['excluded_year_net']:,.0f})"))
    else:
        log(f"  {fl}")

    # ------------------------------------------------- PAPER SETTING (kappa=0): does it work absent competition?
    log("\n[PAPER SETTING -- NON-GRADEABLE]  TYPICAL gas / taker / slippage, honest mark, but kappa=0 and w=1.0,")
    log("  i.e. the monopolist JIT bot the paper models: nobody else bids for the slot.  Reported because the")
    log("  whole question is WHERE the candidate dies, and this row localises it.")
    Rp = run_pool_full(Pv, GATE_CAPITAL, GATE_SCENARIO, B=B, kappa=0.0)
    log(fmt_g(Rp["g"], f"  kappa=0 monopolist, $250k, trades={Rp['S']['n_trades']:,}"))
    log(fmt_years(by_year(Rp["S"]), GATE_CAPITAL))
    flp = fluke_check(Rp["S"], B=B)
    if "sharpe_point" in flp:
        log(fmt_g(flp, f"  kappa=0, excl {flp['excluded_year']}"))
    paper_setting = dict(net=float(Rp["S"]["net"]), n=int(Rp["S"]["n_trades"]),
                         **{k: Rp["g"][k] for k in ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point",
                                                    "pf_lo", "pf_hi", "clears", "clears_brutal")},
                         fluke_clears=bool(flp.get("clears", False)),
                         years={k: v["net"] for k, v in by_year(Rp["S"]).items()})

    # -------- regime-decay cut: does the edge still exist in the RECENT half, absent competition?
    # This is a REJECT-direction check (it can only make a positive full-sample number look worse),
    # so it carries no cherry-picking risk; it is the one cut that is completely independent of kappa.
    log("\n  [REGIME DECAY] same paper setting (kappa=0), split into the early and the recent regime.")
    log("  The full-span number is dominated by 2021-2023; this asks whether anything is left after that.")
    regime = {}
    cut = int(dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc).timestamp())
    Ep2 = Rp["E"]; selp2 = Rp["sel"]
    for name, msk in (("2021-05..2023-12", Ep2["ts"] < cut), ("2024-01..2026-09", Ep2["ts"] >= cut)):
        sub = selp2 & msk
        Ss = daily_series(Ep2, sub, t_lo=int(Ep2["ts"][msk][0]), t_hi=int(Ep2["ts"][msk][-1]))
        gs = gate_of(Ss, B=B)
        fs = fluke_check(Ss, B=max(500, B // 4))
        regime[name] = dict(net=float(Ss["net"]), n=int(Ss["n_trades"]),
                            **{c: gs[c] for c in ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point",
                                                  "pf_lo", "pf_hi", "clears", "clears_brutal")},
                            fluke_clears=bool(fs.get("clears", False)))
        log("  " + fmt_g(gs, f"kappa=0 {name} trades={Ss['n_trades']:,}"))
        log(f"        net ${Ss['net']:>13,.0f}   fluke(drop best year) {'PASS' if fs.get('clears') else 'FAIL'}")
    paper_setting["regime"] = regime
    del Rp

    # ---------------------------------------------------------------- GATE 8: PLACEBO  (run BEFORE any claim)
    log("\n" + "=" * 118)
    log("GATE 8 -- MANDATORY PLACEBO / MECHANICAL-CONSTRUCTION CHECK (run BEFORE any clears_bar claim)")
    log("  This P&L is one-sided BY CONSTRUCTION: the bot only ever mints when it already knows a swap that")
    log("  it has computed to be profitable is arriving.  Three arms, all on the identical cost model.")
    log("=" * 118)
    log("  All arms use kappa=0 (no bundle tip) so the denominator -- the strategy's own GROSS edge before")
    log("  competition -- is positive and the surviving fractions are interpretable.")
    E0 = evaluate_pool(Pv, GATE_CAPITAL, GATE_SCENARIO, kappa=0.0)
    sel0 = one_per_block((E0["net_ex"] > 0) & E0["Q"]["away"] & E0["Q"]["ok"], E0["net_ex"], E0["block"])
    S0 = daily_series(E0, sel0)
    head_net = float(S0["net"])
    log(f"  BASELINE (real selection, honest mark, kappa=0): trades={S0['n_trades']:,} net ${head_net:,.0f}")
    plac = {}
    # arm 0 -- the mark itself (the dominant construction artifact, from the section above)
    plac["mark_artifact"] = dict(stale_net=a_stale, honest_net=a_gate, frac_surviving=float(surv))
    log(f"  ARM 0  self-confirming mark: marking the unwind at the SAME stale price the position was")
    log(f"         selected on gives ${a_stale:,.0f} at a hit rate of {mark_net['0']['hit']:.4f}.")
    log(f"         Marking at a price the decision never saw gives ${a_gate:,.0f}"
        + (f" = {100*surv:.2f}% of that." if np.isfinite(surv) else " (ratio not meaningful)."))
    # arm A -- matched-count, matched (year x size-decile), random selection
    survivors = []
    for s in range(5):
        selp = placebo_matched(E0, sel0, seed=SEED + 101 + s)
        selp = one_per_block(selp, E0["net_ex"], E0["block"])
        survivors.append(daily_series(E0, selp)["net"])
    a_med = float(np.median(survivors))
    plac["A_matched_count"] = dict(net=a_med, frac=a_med / head_net if head_net else float("nan"),
                                   runs=[float(x) for x in survivors])
    log(f"  ARM A  matched-count / matched-size RANDOM selection (5 seeds): median net ${a_med:>15,.0f}  "
        f"= {100*a_med/head_net:>9.2f}% of the ${head_net:,.0f} baseline")
    # arm A' -- literal label shuffle
    sel_lab = one_per_block(placebo_label(E0, 0.0, seed=SEED + 202), E0["net_ex"], E0["block"])
    Sl = daily_series(E0, sel_lab)
    plac["A2_label_shuffle"] = dict(net=float(Sl["net"]), n=int(Sl["n_trades"]),
                                    frac=float(Sl["net"] / head_net) if head_net else float("nan"))
    log(f"  ARM A' literal 'overpriced'-label shuffle inside (year x size-decile), same profit filter: "
        f"trades={Sl['n_trades']:>8,} net ${Sl['net']:>15,.0f} = {100*Sl['net']/head_net:>9.2f}%")
    # arm B -- blind JIT
    plac["B_blind"] = {}
    for thr in [100_000.0, 250_000.0, 500_000.0, 1_000_000.0]:
        selb = one_per_block((E0["size"] > thr) & E0["Q"]["ok"], E0["size"], E0["block"])
        Sb = daily_series(E0, selb)
        gb = gate_of(Sb, B=max(300, B // 10))
        plac["B_blind"][int(thr)] = dict(net=float(Sb["net"]), n=int(Sb["n_trades"]),
                                         frac=float(Sb["net"] / head_net) if head_net else float("nan"),
                                         sharpe=gb["sharpe_point"], pf=gb["pf_point"])
        log(f"  ARM B  blind JIT, mint on EVERY swap > ${thr/1e3:,.0f}k, no classifier at all: "
            f"trades={Sb['n_trades']:>8,} net ${Sb['net']:>15,.0f} = {100*Sb['net']/head_net:>9.2f}%  "
            f"Sharpe {gb['sharpe_point']:+6.2f} PF {gb['pf_point']:6.3f}")
    arm_fracs = dict(A_matched=plac["A_matched_count"]["frac"], A2_label=plac["A2_label_shuffle"]["frac"],
                     **{f"B_blind_{int(t/1e3)}k": v["frac"] for t, v in plac["B_blind"].items()})
    best_surv = max(arm_fracs.values())
    best_arm = max(arm_fracs, key=lambda k: arm_fracs[k])
    n_neg = sum(1 for v in arm_fracs.values() if v <= 0)
    log(f"  -> placebo survival by arm: " + ", ".join(f"{k}={100*v:+.2f}%" for k, v in arm_fracs.items()))
    log(f"  -> LARGEST surviving fraction across the signal-destroying arms: {100*best_surv:+.2f}% ({best_arm}); "
        f"{n_neg}/{len(arm_fracs)} arms are outright loss-making.")
    if best_surv > 0.15:
        log(f"     >15% of the headline survives destroying the signal -- by gate 8 that fraction of the edge is a "
            f"MECHANICAL CONSTRUCTION ARTIFACT and weighs against promotion.")
    else:
        log(f"     <=15% survives, so the ex-ante conditioning (not the construction) is carrying the arms A/A'/B "
            f"comparison; ARM 0 is then the binding artifact channel.")
    if np.isfinite(surv):
        log(f"  -> ARM 0 (mark): {100*(1-surv):.1f}% of the paper-style stale-marked headline is the mark itself.")
    log(f"  -> Reading: whatever survives is ex-ante conditioning on a swap the bot has already seen in the mempool.")
    log(f"     That conditioning is legitimately available at decision time, so it is NOT look-ahead; it IS however")
    log(f"     exactly the one-sided construction gate 8 targets, and it is what the bundle auction prices away.")
    del E0, S0

    # ---------------------------------------------------------------- GATE 8b: COMPETITION ARM
    log("\n" + "=" * 118)
    log("COMPETITION ARM -- the paper's own evidence is that real JIT bots capture <2% of pool fees and")
    log("  underperform the optimal policy by up to 69%, i.e. the binding constraint is the intra-block race.")
    log("  kappa = share of the ex-ante expected profit paid away as the Flashbots bundle tip.")
    log("  w     = probability of winning the bundle auction (a lost bundle is simply not included: no gas).")
    log("=" * 118)
    comp = {}
    log(f"  {'kappa':>7s} | " + " | ".join(f"{'w=%.1f' % w:>52s}" for w in W_GRID))
    for kp in KAPPA_GRID:
        cells = []
        for w in W_GRID:
            R = run_pool_full(Pv, GATE_CAPITAL, GATE_SCENARIO, B=max(400, B // 5), kappa=kp, w=w)
            comp[(kp, w)] = dict(net=float(R["S"]["net"]), sharpe=R["g"]["sharpe_point"], sharpe_lo=R["g"]["sharpe_lo"],
                                 pf=R["g"]["pf_point"], pf_lo=R["g"]["pf_lo"], clears=R["g"]["clears"],
                                 brutal=R["g"]["clears_brutal"], n=R["S"]["n_trades"])
            c = comp[(kp, w)]
            cells.append(f"${c['net']:>11,.0f} Sh{c['sharpe']:+6.2f}(lo{c['sharpe_lo']:+6.2f}) PF{c['pf']:6.2f}(lo{c['pf_lo']:5.2f})")
            del R
        log(f"  {kp:7.3f} | " + " | ".join(f"{x:>52s}" for x in cells))
    log("  (the gate cell is kappa=0.500, w=1.0 -- deliberately generous on BOTH the tip and the race)")

    # ---------------------------------------------------------------- other pools
    other = {}
    if not quick:
        log("\n" + "=" * 118)
        log("OTHER POOLS -- gate setting (TYPICAL, rho=$250,000, kappa=0.5, w=1.0)")
        log("=" * 118)
        for key in POOL_ORDER:
            if key not in PD:
                PD[key] = load_pool_candidates(key)
                _describe(key)
            R = run_pool_full(PD[key], GATE_CAPITAL, GATE_SCENARIO, B=max(500, B // 4))
            role = POOLS[key].get("role", "")
            other[key] = dict(net=float(R["S"]["net"]), n=int(R["S"]["n_trades"]), g=R["g"],
                              years={k: v["net"] for k, v in by_year(R["S"]).items()})
            log(fmt_g(R["g"], f"{key:15s} trades={R['S']['n_trades']:>7,} net ${R['S']['net']:>13,.0f}"))
            log(f"      role: {role}")
            if key != PRIMARY:
                del R
                del PD[key]

    # ---------------------------------------------------------------- diagnostics on the selected set
    log("\n[SELECTED-SET DIAGNOSTICS] gate setting")
    sel = GATE["sel"]; Eg = GATE["E"]
    k = np.where(sel)[0]
    if k.size:
        log(f"  selected {k.size:,} of {len(sel):,} candidate swaps ({100*k.size/len(sel):.3f}%), "
            f"{k.size/max(GATE['S']['ret'].size,1):.2f} per day")
        log(f"  swap notional of the selected set  p10/p50/p90: "
            f"${np.percentile(Eg['size'][k],10):,.0f} / ${np.percentile(Eg['size'][k],50):,.0f} / ${np.percentile(Eg['size'][k],90):,.0f}")
        log(f"  own-liquidity share phi            p10/p50/p90: "
            f"{np.percentile(Eg['Q']['phi'][k],10):.4f} / {np.percentile(Eg['Q']['phi'][k],50):.4f} / {np.percentile(Eg['Q']['phi'][k],90):.4f}")
        log(f"  gas per bundle (USD)               p10/p50/p90: "
            f"${np.percentile(Eg['gas'][k],10):,.2f} / ${np.percentile(Eg['gas'][k],50):,.2f} / ${np.percentile(Eg['gas'][k],90):,.2f}")
        log(f"  ex-ante expected net (USD)         p10/p50/p90: "
            f"${np.percentile(Eg['net_ex'][k],10):,.2f} / ${np.percentile(Eg['net_ex'][k],50):,.2f} / ${np.percentile(Eg['net_ex'][k],90):,.2f}")
        log(f"  REALISED net (USD)                 p10/p50/p90: "
            f"${np.percentile(Eg['net_re'][k],10):,.2f} / ${np.percentile(Eg['net_re'][k],50):,.2f} / ${np.percentile(Eg['net_re'][k],90):,.2f}")
        log(f"  hit rate (realised net > 0): {float((Eg['net_re'][k] > 0).mean()):.4f}   "
            f"mean realised ${float(Eg['net_re'][k].mean()):,.2f} vs mean ex-ante ${float(Eg['net_ex'][k].mean()):,.2f}")
        top = np.sort(Eg["net_re"][k])[::-1]
        gp = float(Eg["net_re"][k][Eg["net_re"][k] > 0].sum())
        log(f"  concentration (share of GROSS PROFIT, i.e. of the winning trades only): top-10 = "
            f"{100*top[:10].sum()/max(gp,1e-9):.2f}%; top-1% = {100*top[:max(1,k.size//100)].sum()/max(gp,1e-9):.2f}%")
        # one-per-block contention
        raw = (Eg["net_ex"] > 0) & Eg["Q"]["away"] & Eg["Q"]["ok"]
        log(f"  one-JIT-per-block cap dropped {int(raw.sum()-sel.sum()):,} of {int(raw.sum()):,} "
            f"ex-ante-profitable opportunities ({100*(raw.sum()-sel.sum())/max(raw.sum(),1):.2f}%)")
        # single-active-range approximation error ON THE SELECTED SET (the numbers that actually matter)
        rel_sel = np.abs(Eg["Q"]["s1_hat"][k] / PD[PRIMARY]["C"]["s_post"][k] - 1.0)
        log(f"  single-active-range approximation error on the SELECTED swaps p50/p90/p99/max: "
            f"{np.percentile(rel_sel,50):.2e} / {np.percentile(rel_sel,90):.2e} / "
            f"{np.percentile(rel_sel,99):.2e} / {rel_sel.max():.2e}")

    # ---------------------------------------------------------------- verdict
    g = GATE["g"]
    clears_bar = bool(g["clears"] and (fl.get("clears", False)))
    brutal_margin = bool(g["clears_brutal"])
    log("\n" + "=" * 118)
    log("VERDICT")
    log("=" * 118)
    log(fmt_g(g, "GATE (TYPICAL, $250k, kappa=0.5, w=1.0)"))
    log(f"  gate 4 (Sharpe CI low > 0 AND PF CI low > 1.0) : {g['clears']}")
    log(f"  gate 5 (fluke window)                          : {fl.get('clears', False)}")
    log(f"  gate 7 (Sharpe CI low > 0.5 AND PF CI low >1.5): {brutal_margin}")
    log(f"  gate 8 (placebo)                               : largest survival {100*best_surv:.2f}% of headline")
    log(f"  gate 10 ($250k tier)                           : {grid[(GATE_SCENARIO, 250_000.0)]['g']['clears']}")
    log(f"  clears_bar (gates 4+5) = {clears_bar}")
    log("")
    log("  WHERE IT DIES (the point of the competition grid): the candidate's own gross capture is real and")
    log("  survives an honest forward mark, but it is a payment for winning a block-space race, and the")
    log("  pre-registered gate charges only HALF of it away as the bundle tip (kappa=0.5) -- a deliberately")
    log("  generous number next to the ~0.998 that this repo's own MEV-Boost bid traces imply.")
    log(f"    kappa=0.00 (monopolist, paper setting) : clears={paper_setting['clears']}  "
        f"brutal={paper_setting['clears_brutal']}  fluke={paper_setting['fluke_clears']}")
    for _n, _v in paper_setting.get("regime", {}).items():
        log(f"    kappa=0.00 {_n:20s}         : clears={_v['clears']}  brutal={_v['clears_brutal']}  "
            f"fluke={_v['fluke_clears']}  net ${_v['net']:,.0f}  Sharpe {_v['sharpe_point']:+.2f} "
            f"[{_v['sharpe_lo']:+.2f}] PF {_v['pf_point']:.2f} [{_v['pf_lo']:.2f}]")
    log(f"    kappa=0.25                            : clears={comp[(0.25,1.0)]['clears']}")
    log(f"    kappa=0.50 (GATE)                     : clears={comp[(0.5,1.0)]['clears']}")

    out = dict(
        candidate="Just-In-Time Concentrated-Liquidity Provision (single-swap LP position)",
        source="arXiv:2509.16157 (AFT 2025)",
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        gate_setting=dict(scenario=GATE_SCENARIO, capital=GATE_CAPITAL, kappa=0.5, w=1.0, mark_lag=UNWIND_LAG),
        gate=g, fluke=fl, by_year=byy, placebo=plac,
        competition={f"kappa={k[0]},w={k[1]}": v for k, v in comp.items()},
        grid={f"{k[0]}|{k[1]:.0f}": dict(net=v["S"]["net"], n=v["S"]["n_trades"], **{kk: v["g"][kk] for kk in
              ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point", "pf_lo", "pf_hi", "clears", "clears_brutal")})
              for k, v in grid.items()},
        other_pools={k: dict(net=v["net"], n=v["n"], sharpe=v["g"]["sharpe_point"], sharpe_lo=v["g"]["sharpe_lo"],
                             pf=v["g"]["pf_point"], pf_lo=v["g"]["pf_lo"], clears=v["g"]["clears"],
                             clears_brutal=v["g"]["clears_brutal"], years=v["years"]) for k, v in other.items()},
        diagnostics=pool_diag,
        bug_harness=bh, independent_check=ic, tip_calibration={k: v for k, v in tipcal.items() if k != "monthly"},
        cost_notes=dict(binance=BINANCE_FEE_NOTE, gas=GAS_NOTE),
        mark_sensitivity=mark_net, mark_artifact_fraction=float(art), decomposition=decomp,
        paper_setting=paper_setting,
        selectivity_sweep={str(k): v for k, v in sweep.items()},
        clears_bar=clears_bar, brutal_margin_passed=brutal_margin,
        placebo_max_survival=float(best_surv),
    )
    (RES / "jit_liquidity_results.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "jit_liquidity_run.log").write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"\n[done] {time.time()-t_start:,.0f}s   results -> {RES}")


if __name__ == "__main__":
    main()
