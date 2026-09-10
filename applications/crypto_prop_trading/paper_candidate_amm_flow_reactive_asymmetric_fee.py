#!/usr/bin/env python
r"""
Oracle-Free Flow-Reactive Asymmetric AMM Fee  (Deal-Adaptive / Block-Adaptive)
==============================================================================
Angle: Uniswap v4 hooks / dynamic-fee AMM mechanics.

PAPER / SOURCE OF THE RULE
--------------------------
Lebedeva, Umnov, Yanovich, Melnikov, Ovchinnikov, "Dynamic Fee for Reducing Impermanent Loss in
Decentralized Exchanges", arXiv:2506.03001 (Jun 2025).  The paper defines a Deal-Adaptive and a
Block-Adaptive directional-fee scheme and an Oracle-Based upper-bound benchmark, and backtests them
on a real Uniswap V2 ETH-SHIB pool across four 2024 regimes (Deal-Adaptive +2.3% LP profit in the
low-volatility regime; Block-Adaptive improved markout in the high-volatility regime).

WHY THIS IS A DIFFERENT CANDIDATE FROM THE INVENTORY/ORACLE ONE (stated up front)
--------------------------------------------------------------------------------
paper_candidate_amm_inventory_conditioned_dynamic_fee.py (Baggiani-Herdegen-Sanchez-Betancourt)
conditions the fee on a KNOWN external mispricing -- it is an oracle-information strategy.  This
candidate uses NO external price anywhere in the SIGNAL: the fee moves only on the serial
correlation of realised order flow.  Different information set, different economic premise.
Running both cross-identifies the driver: if the flow-reactive arm works and the oracle arm does
not, toxic-flow CLUSTERING is the mechanism rather than oracle latency.
The external (Binance) price is used here ONLY for (i) the markout reference at which the LP's
inventory is valued, (ii) the endogenised arbitrageur's own no-arbitrage condition, and (iii) the
reference-only Arm C.  None of those touch the Deal/Block-Adaptive fee state.

THE PRIOR RESULT THIS CANDIDATE IS BUILT TO ANSWER
--------------------------------------------------
The inventory/oracle candidate mechanically cleared gates 4/5/7 and was still REJECTED, because its
gate-8 controls showed ~98% of the headline edge was a fee-LEVEL artefact: with counterfactual flow
that is nearly inelastic, ANY schedule that raises the average fee looks good, and a flat 50bp fee
beat the fitted schedule (results_amm_inventory_dynamic_fee/VERDICT.json).  This candidate carries
the paper's own structural answer to that: a hard volume-weighted-average-fee BUDGET, so the policy
can only REDISTRIBUTE fee across directions and can never charge more on average than the static
baseline.  If the budget is enforced and the edge survives, it cannot be the level artefact.

THE RULE, EXACTLY AS PRE-REGISTERED (strictly causal at every step)
-------------------------------------------------------------------
Two directional fee states, both initialised at the pool's own real static tier F:
    f_01 = fee charged when token0 is the INPUT (token0 -> token1)
    f_10 = fee charged when token1 is the INPUT (token1 -> token0)

ARM A -- DEAL-ADAPTIVE (the paper's exact rule, the GRADED arm)
    The fee applied to swap i is the state IN FORCE BEFORE swap i.  Immediately AFTER swap i
    executes in direction d:
        f_d  <- clip(f_d  + F_STEP, F/3, 3F)
        f_~d <- clip(f_~d - F_STEP, F/3, 3F)
    F_STEP = 1 bp, the paper's own step.  The state at swap i therefore depends only on swaps
    1..i-1: mandatory off-by-one guard, verified by the LOOK-AHEAD placebo in the bug harness.

ARM B -- BLOCK-ADAPTIVE (the paper's variant)
    Identical +-F_STEP update, but applied ONCE PER BLOCK and keyed on the SIGN OF THE POOL'S OWN
    NET PRICE MOVE OVER THE PREVIOUS BLOCK (not on the last individual swap).  A block in which the
    pool price fell is a net token0-in block, so f_01 rises and f_10 falls, and vice versa.  The
    move is read from the counterfactual pool's own state at the two preceding block boundaries, so
    it is again strictly in the past.

BUDGET CONSTRAINT (the paper's own, and this project's anti-tautology device)
    The trailing-window volume-weighted average fee must be <= F.  Enforced causally: before the
    fee is applied to swap i, the realised VWAP fee over the trailing BUDGET_WINDOW_H hours of
    EXECUTED volume (swaps 1..i-1 only) is computed and, if it exceeds F, both fee states are
    rescaled by g = F / VWAP for the purposes of this swap.
        f_applied = clip(f_state, F/3, 3F) * min(1, F / VWAP_trailing)
    Variants also run: "hard" (additionally caps every applied fee at F while the budget is in
    deficit) and "none" (budget switched off -- DIAGNOSTIC ONLY, to show how much of any edge is
    the level lever the previous candidate died on).  Realised VWAP is asserted <= F per calendar
    year for the graded arm (bug-class check c).

ARM C -- ORACLE-BASED (the paper's upper-bound benchmark, REFERENCE ONLY, NOT GRADED)
    1.5F on the direction an informed trader would exploit versus Binance, 0.5F on the other (the
    paper's 45bp/15bp on a 30bp pool, scaled to each pool's own tier).  It needs the external feed,
    so it is not oracle-free and is reported only as the headroom yardstick.

FLOW IS ENDOGENISED, NOT REPLAYED
    A historical swap on the arbitrage side is re-solved as the arbitrageur's optimal stop against
    the COUNTERFACTUAL pool state: with pool fee f and external round-trip cost c the no-arbitrage
    band in sqrt-price is [ s_ext*sqrt((1-f)/(1+c)) , s_ext*sqrt((1+c)/(1-f)) ]; the arbitrageur
    trades exactly to the near boundary, is capped at KCAP x the historical size, and executes only
    if the profit exceeds the real measured gas cost.  A noise swap is replayed at its historical
    size times the scenario noise haircut (and, in the elasticity controls, times (f/F)^-eps).

P&L (identical construction to the inventory/oracle candidate, so the two are comparable)
    A $250,000 LP position.  At each UTC midnight L_own = C * s_real * 10^d0 / (2*u0) -- exactly
    $250k of full-range-equivalent liquidity valued at the REAL pool state, IDENTICAL in both arms,
    so the sizing can never favour one arm.  Fee share of swap i is L_own/(L_own+L_i).  Marked to
    the external price:  V(s) = u0*L_own*( 1/(s*10^d0) + s*P_ext/10^d1 ),
    dPnL_day = (V_end - V_start) + LP share of counterfactual fee income.
    HEADLINE = Deal-Adaptive daily P&L MINUS static-tier-F daily P&L on the SAME endogenised flow.

REAL COSTS (no invented numbers)
--------------------------------
 * Binance spot fee schedule, VIP-0 / Regular User, from binance.com/en/fee/schedule as recorded by
   this project on 2026-09-10: maker/taker 0.100%/0.100%, 0.07500% with the BNB 25% discount.  The
   project's own reference for exactly this leg is problem7_statarb_perpbasis/cost_model.py
   (FEE_SPOT_TAKER = 0.00100), which is REUSED AS THE RATE REFERENCE ONLY -- its engine is not
   used.  The marginal CEX-DEX arbitrageur is not a VIP-0 retail account, so 0.100% is the
   PESSIMISTIC leg, TYPICAL uses 0.030% and OPTIMISTIC 0.000% (fully internalised flow); that
   split is disclosed as an assumption, not a quote.
 * Gas: measured on-chain gas UNITS (data/uniswap_v3_lp/gas_units_measured.json, pool_swap_tx
   min/median/p75) x real eth_feeHistory base+priority samples (fee_history_6h.json) x the real
   ETH/USD price at that instant, charged as a FIXED USD cost per arbitrage transaction.
 * The dynamic-fee hook costs gas: +HOOK_GAS_UNITS on every arbitrage transaction in the dynamic
   arms only, plus the scenario noise-flow haircut -- asymmetric costs borne only by the candidate.
 * The LP itself never trades, so there is no LP-side swap cost or rebalancing gas in either arm.
   Stated, not hidden; it is why the cost axis acts on the arbitrageur and the hook overhead.

RIGOR GATE (project standard) + BRUTAL MODE
-------------------------------------------
 1 strictly causal   2 full real span (2021-05..2026-09) + real costs   3 OOS by calendar year
 4 95% moving-block bootstrap CI on annualised Sharpe AND profit factor, both excluding breakeven
 5 fluke check: drop the best calendar year, must still clear 4
 6 explicit bug-class checks (a)-(f), reported individually below
 7 BRUTAL margin: Sharpe CI low > 0.5 AND PF CI low > 1.5
 8 BRUTAL placebo, run BEFORE any clears_bar claim.  The construction HAS a one-sided property --
   V(s) is MINIMISED at s = s_ext, so a pool that is arbitraged less has a weakly higher marked
   inventory value, and any policy that deters trade looks good.  Controls:
       (P1) DIRECTION-SHUFFLE placebo: the fee state is driven by a random permutation of the real
            direction sequence (marginal direction mix preserved exactly), while the fee applied to
            each swap is still keyed to that swap's REAL direction.  This destroys the serial
            correlation the paper's premise rests on and preserves everything else.
       (P2) SIGN-FLIP arm: raise the fee on the side that did NOT just trade.
       (P3) RANDOM-WALK fee: +-F_STEP with a fair coin, same marginals, zero information.
       (P4) FLAT-FEE SWEEP + budget-off arm: isolates fee LEVEL from fee DYNAMICS.
       (P5) LOOK-AHEAD placebo: apply the POST-swap state (this is the off-by-one bug, deliberately
            introduced); it must be materially BETTER than the causal arm.
 9 capital-deployable: LP capital in a pool.  Disclosed limit: setting the fee requires being the
   pool / v4 hook operator, and a newly deployed pool would not inherit the replayed flow.
10 capacity: graded at $250,000, with a $10k / $250k / $5M / $50M sweep.

REUSE (explicit)
----------------
IMPORTED, NOT REBUILT, from paper_candidate_amm_inventory_conditioned_dynamic_fee.py (candidate 1
of this same thread -- the two share ~80% of the engine by design):
    POOLS, COST_SCENARIOS / NON_GRADEABLE, prep_pool (per-swap causal decision inputs incl. real
    measured gas), ext_pair / load_ext / ext_at (Binance 1m external reference), month_index,
    arb_band + _arb_bruteforce (the arbitrageur's optimal stop), real_fee_elasticity, and the parts
    of its bug_harness that re-assert the shared data conventions.
IMPORTED from paper_candidate_concentrated_liquidity_optimal_range_lp.py (via candidate 1):
    sharpe, pf, block_bootstrap, fmt_gate, yr_of, load_fee_history, _gas_tables, GAS_EPOCHS.
REUSED AS A RATE REFERENCE ONLY: problem7_statarb_perpbasis/cost_model.py's published Binance spot
    taker fee for the arbitrageur's CEX leg.  Its engine is NOT used (different framing).
BUILT FRESH HERE: the Deal-Adaptive / Block-Adaptive / Oracle fee state machines, the trailing
    volume-weighted budget controller (hourly ring buffer), the pluggable fee-policy simulator, the
    flow-autocorrelation premise measurement, and every placebo / control arm listed under gate 8.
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
import paper_candidate_amm_inventory_conditioned_dynamic_fee as c1      # noqa: E402  (REUSE)
import paper_candidate_concentrated_liquidity_optimal_range_lp as clc   # noqa: E402  (REUSE)

DATA = ROOT / "data" / "uniswap_v3_lp"
RES = HERE / "results_amm_flow_reactive_fee"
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
F_STEP = 1e-4                     # the paper's 1 bp step
CLIP_LO_MULT = 1.0 / 3.0          # the paper's [F/3, 3F] clip
CLIP_HI_MULT = 3.0
BUDGET_WINDOW_H = 24 * 7          # trailing 7 days of executed volume
ORACLE_HI_MULT, ORACLE_LO_MULT = 1.5, 0.5     # the paper's 45/15 on a 30bp pool
KCAP = c1.KCAP
HOOK_GAS_UNITS = c1.HOOK_GAS_UNITS
BASE_SWAP_GAS = c1.BASE_SWAP_GAS
MAX_STALE = c1.MAX_STALE
BOOT_B, BOOT_L, SEED = 5000, 30, 20260910
GATE_SCENARIO = "TYPICAL"

COST_SCENARIOS = c1.COST_SCENARIOS                 # REUSE (identical, so the two candidates compare)
NON_GRADEABLE = c1.NON_GRADEABLE
POOLS = c1.POOLS                                   # REUSE
BINANCE_FEE_NOTE = c1.BINANCE_FEE_NOTE

PRIMARY = "USDC_WETH_030"      # the paper's own 30bp fee level: +-1bp step and <=30bp budget
                               # transfer without any rescaling of the paper's constants
NEG_CONTROL = "USDC_USDT_001"  # pre-registered negative control (pegged pair)

prep_pool = c1.prep_pool
ext_pair = c1.ext_pair
ext_at = c1.ext_at
arb_band = c1.arb_band
sharpe, pf, block_bootstrap, fmt_gate, yr_of = clc.sharpe, clc.pf, clc.block_bootstrap, clc.fmt_gate, clc.yr_of


# ===========================================================================================
#                    THE FEE POLICY  (pluggable; the ONLY thing that differs between arms)
# ===========================================================================================
# Encoded as small integers so the hot loop stays a plain Python loop over lists (the simulator
# runs 11.6M swaps on the largest pool).  The economics live entirely in `advance_state` below.
POL_STATIC, POL_DEAL, POL_BLOCK, POL_ORACLE, POL_FLAT, POL_RW = 0, 1, 2, 3, 4, 5
POLICY_NAMES = {POL_STATIC: "static", POL_DEAL: "deal", POL_BLOCK: "block",
                POL_ORACLE: "oracle", POL_FLAT: "flat", POL_RW: "randomwalk"}
POLICY_CODES = {v: k for k, v in POLICY_NAMES.items()}

BUD_RESCALE, BUD_HARD, BUD_NONE = 0, 1, 2
BUDGET_CODES = {"rescale": BUD_RESCALE, "hard": BUD_HARD, "none": BUD_NONE}


# ===========================================================================================
#                     ENDOGENISED COUNTERFACTUAL SIMULATOR  (fee policy is pluggable)
# ===========================================================================================
def simulate(A: dict, sc: dict, tier: float, policy: str = "static", *,
             budget: str = "rescale", step: float = F_STEP,
             clip_lo_mult: float = CLIP_LO_MULT, clip_hi_mult: float = CLIP_HI_MULT,
             window_h: int = BUDGET_WINDOW_H, sign_flip: bool = False, lookahead: bool = False,
             dir_perm: np.ndarray | None = None, flat_fee: float | None = None,
             endogenise: bool = True, eps: float = 0.0, eps_arb: float = 0.0,
             kcap: float = KCAP, capital: float = None, seed: int = SEED,
             blocks: np.ndarray | None = None, dyn_costs: bool = True) -> dict:
    """Roll the counterfactual pool forward swap-by-swap under one fee policy.

    policy 'static' : flat fee = the pool's own tier on both sides   (BENCHMARK, no hook costs)
    policy 'deal'   : ARM A, Deal-Adaptive
    policy 'block'  : ARM B, Block-Adaptive (needs `blocks`)
    policy 'oracle' : ARM C, 1.5F/0.5F vs the external price          (REFERENCE ONLY)
    policy 'flat'   : flat fee = `flat_fee` both sides, hook costs on (fee-LEVEL control)
    policy 'randomwalk' : +-step with a fair coin                     (zero-information placebo)

    sign_flip   : raise the fee on the side that did NOT just trade (bug-class check b)
    lookahead   : apply the POST-swap state instead of the pre-swap state (bug-class check a --
                  this is the off-by-one bug, run deliberately as the look-ahead placebo)
    dir_perm    : per-swap direction sequence used to DRIVE the fee state, replacing the real one
                  (gate-8 placebo P1).  The fee APPLIED to a swap is still keyed to its real
                  direction, and the marginal direction mix of dir_perm is the real one permuted.
    """
    cap = CAPITAL if capital is None else capital
    p = A["pool"]; d0, d1 = p["d0"], p["d1"]
    K = 10.0 ** (d1 - d0); P0d = 10.0 ** d0; P1d = 10.0 ** d1
    c = sc["arb_cex"]
    pol = POLICY_CODES[policy]
    bud = BUDGET_CODES[budget]
    # the candidate arms carry the hook's own asymmetric costs (extra gas + noise-flow haircut).
    # dyn_costs=False switches them off -- a DIAGNOSTIC that separates the mechanism's own P&L from
    # the cost of running the hook; never the graded arm.
    dyn = (pol != POL_STATIC) and dyn_costs
    hair = sc["noise_haircut"] if dyn else 0.0
    ghook = (HOOK_GAS_UNITS / BASE_SWAP_GAS) if dyn else 0.0
    f_lo = tier * clip_lo_mult
    f_hi = tier * clip_hi_mult
    o_hi = tier * ORACLE_HI_MULT
    o_lo = tier * ORACLE_LO_MULT
    flat = tier if flat_fee is None else flat_fee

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
    volfee_d = np.zeros(nb); vol_d = np.zeros(nb)      # for the realised VWAP-fee audit
    absm_sum = np.zeros(nb); absm_n = np.zeros(nb)
    ok_d = np.zeros(nb, np.int64); tot_d = np.zeros(nb, np.int64)
    n_budget_bind = 0; n_clip_hi = 0; n_clip_lo = 0; n_reanchor = 0

    # Trailing volume-weighted fee budget: hourly ring buffer, O(1), no per-swap history kept.
    # THREE accumulators are needed, and getting this wrong is a real trap that the first run of
    # this script fell into.  Rescaling by tier/VWAP_APPLIED is a proportional controller whose
    # fixed point is sqrt(mean(f_raw)*tier), NOT tier -- it silently leaves the realised average
    # fee ~40% above the budget (measured: 41.9bp against a 30bp budget on WBTC/WETH).  The
    # governor must instead rescale against the trailing VWAP of the RAW SCHEDULE:
    #     g = min(1, tier * sum(v) / sum(v * f_raw))
    # whose fixed point is exactly tier.  sum(v*f_applied) is tracked separately, purely as the
    # audit quantity that bug-class check (c) asserts against.
    NB = int(window_h)
    bk_v = [0.0] * NB
    bk_vfr = [0.0] * NB       # volume x RAW schedule fee  -> drives the governor
    bk_vfa = [0.0] * NB       # volume x APPLIED fee       -> the audited realised VWAP
    tot_v = 0.0; tot_vfr = 0.0; tot_vfa = 0.0
    cur_h = int(A["ts"][0]) // 3600

    f01 = tier; f10 = tier              # fee charged when token0 / token1 is the INPUT
    s = float(A["s_pre"][0])
    L_own = cap * s * P0d / 2.0
    cur_b = 0
    rng = np.random.default_rng(seed + 7717)
    coin = (rng.random(N) < 0.5) if pol == POL_RW else None
    prev_blk = -1; blk_s1 = s                 # Block-Adaptive: pool price at the last block start
    CH = 250_000
    sqrt = math.sqrt

    for i0 in range(0, N, CH):
        i1 = min(i0 + CH, N)
        ts = A["ts"][i0:i1].tolist(); spre = A["s_pre"][i0:i1].tolist()
        Lc = A["L"][i0:i1].tolist(); a0c = A["a0"][i0:i1].tolist(); a1c = A["a1"][i0:i1].tolist()
        pec = A["pext"][i0:i1].tolist(); u0c = A["u0"][i0:i1].tolist()
        gsc = A["gas"][i0:i1].tolist(); okc = A["ok"][i0:i1].tolist()
        blc = blocks[i0:i1].tolist() if blocks is not None else None
        dpc = dir_perm[i0:i1].tolist() if dir_perm is not None else None
        cnc = coin[i0:i1].tolist() if coin is not None else None
        for j in range(i1 - i0):
            t = ts[j]
            b = t // DAY - d_first
            if cur_b <= b:
                while cur_b <= b:
                    s_at_b[cur_b] = s
                    s_real_b[cur_b] = spre[j]
                    cur_b += 1
                uu = u0_b[b]
                L_own = cap * spre[j] * P0d / (2.0 * (uu if uu > 0 else 1.0))
            tot_d[b] += 1
            L = Lc[j]
            if L <= 0.0:
                ok_d[b] += 1
                continue
            if not okc[j]:
                # no usable external reference at this instant: roll the pool forward at the static
                # tier (identical in every arm) and take no decision.
                if a0c[j] > 0:
                    s = s / (1.0 + a0c[j] * P0d * (1 - tier) * s / L)
                else:
                    s = s + a1c[j] * P1d * (1 - tier) / L
                continue
            ok_d[b] += 1
            pe = pec[j]; u0 = u0c[j]
            se = sqrt(K / pe)
            m = K / (s * s) / pe - 1.0
            am = m if m >= 0 else -m
            absm_sum[b] += am; absm_n[b] += 1

            # ---- trailing budget window advance (strictly past volume only) -------------------
            h = t // 3600
            if h != cur_h:
                gap = h - cur_h
                if gap >= NB:
                    for k in range(NB):
                        bk_v[k] = 0.0; bk_vfr[k] = 0.0; bk_vfa[k] = 0.0
                    tot_v = 0.0; tot_vfr = 0.0; tot_vfa = 0.0
                else:
                    for _ in range(gap):
                        cur_h += 1
                        k = cur_h % NB
                        tot_v -= bk_v[k]; tot_vfr -= bk_vfr[k]; tot_vfa -= bk_vfa[k]
                        bk_v[k] = 0.0; bk_vfr[k] = 0.0; bk_vfa[k] = 0.0
                cur_h = h

            # ---- BLOCK-ADAPTIVE state advance: once per block, on the PREVIOUS block's move ----
            if pol == POL_BLOCK and blc is not None:
                blk = blc[j]
                if blk != prev_blk:
                    if prev_blk >= 0:
                        # net move over the block that just CLOSED: blk_s1 -> s
                        mv = s - blk_s1
                        if mv != 0.0:
                            up = mv > 0.0          # s rose  <=> token1 was the net input
                            if sign_flip:
                                up = not up
                            if up:
                                f10 = f10 + step; f01 = f01 - step
                            else:
                                f01 = f01 + step; f10 = f10 - step
                            if f01 > f_hi:
                                f01 = f_hi; n_clip_hi += 1
                            elif f01 < f_lo:
                                f01 = f_lo; n_clip_lo += 1
                            if f10 > f_hi:
                                f10 = f_hi; n_clip_hi += 1
                            elif f10 < f_lo:
                                f10 = f_lo; n_clip_lo += 1
                    blk_s1 = s
                    prev_blk = blk

            # ---- BUDGET GOVERNOR from realised trailing volume (swaps 1..i-1 only) ------------
            # g rescales the whole schedule so that its VOLUME-WEIGHTED AVERAGE equals the tier.
            # in_deficit is the audited condition -- realised APPLIED VWAP already above budget.
            g_bud = 1.0
            in_deficit = False
            if bud != BUD_NONE and tot_v > 0.0:
                vwap_raw = tot_vfr / tot_v
                if vwap_raw > tier:
                    g_bud = tier / vwap_raw
                    n_budget_bind += 1
                in_deficit = (tot_vfa / tot_v) > tier

            # ---- fee applied to THIS swap = the PRE-swap state (unless `lookahead`) -----------
            tok0_in = a0c[j] > 0
            arb_tok0 = (m < 0)                     # pool below external -> buying token1 is the arb
            is_arb = (tok0_in == arb_tok0)

            if pol == POL_STATIC:
                f_raw = f = tier
            elif pol == POL_FLAT:
                # the fee-LEVEL control is deliberately NOT budget-constrained: its whole job is to
                # show what a raised AVERAGE fee alone buys.
                f_raw = f = flat
            elif pol == POL_ORACLE:
                f_raw = o_hi if is_arb else o_lo
                f = f_raw * g_bud
            elif lookahead and (pol == POL_DEAL or pol == POL_RW):
                # DELIBERATE off-by-one (bug-class check a): peek at the state that will only exist
                # AFTER this swap's update.  Must come out materially BETTER than the causal arm.
                if pol == POL_RW:
                    d_up = cnc[j]
                elif dpc is not None:
                    d_up = bool(dpc[j])
                else:
                    d_up = tok0_in
                if sign_flip:
                    d_up = not d_up
                ff = (f01 + step) if d_up else (f01 - step)
                fg = (f10 - step) if d_up else (f10 + step)
                ff = f_lo if ff < f_lo else (f_hi if ff > f_hi else ff)
                fg = f_lo if fg < f_lo else (f_hi if fg > f_hi else fg)
                f_raw = ff if tok0_in else fg
                f = f_raw * g_bud
            else:
                f_raw = f01 if tok0_in else f10
                f = f_raw * g_bud
            if bud == BUD_HARD and in_deficit and f > tier:
                f = tier

            # ---- execute the swap against the counterfactual pool -----------------------------
            fee_usd = 0.0; vol_usd = 0.0
            if is_arb and endogenise:
                narb[b] += 1
                gas_i = gsc[j] * (1.0 + ghook)
                sarb = ((f if f > 1e-9 else 1e-9) / tier) ** (-eps_arb) if (eps_arb > 0.0 and dyn) else 1.0
                blo = se * sqrt((1 - f) / (1 + c))
                if s < blo:
                    gin = L * (blo - s) / (1 - f) * sarb
                    capq = kcap * (a1c[j] if a1c[j] > 0 else -a1c[j]) * P1d
                    if gin > capq:
                        gin = capq
                    s1 = s + gin * (1 - f) / L
                    if L * (1.0 / s - 1.0 / s1) / P0d * u0 - gin / P1d * pe * u0 * (1 + c) - gas_i > 0.0:
                        vol_usd = gin / P1d * pe * u0
                        fee_usd = vol_usd * f
                        vol_arb[b] += vol_usd
                        fsum_arb[b] += f; fn_arb[b] += 1; nexec[b] += 1
                        s = s1
                else:
                    bhi = se * sqrt((1 + c) / (1 - f))
                    if s > bhi:
                        gin = L * (1.0 / bhi - 1.0 / s) / (1 - f) * sarb
                        capq = kcap * (a0c[j] if a0c[j] > 0 else -a0c[j]) * P0d
                        if gin > capq:
                            gin = capq
                        s1 = 1.0 / (1.0 / s + gin * (1 - f) / L)
                        if L * (s - s1) / P1d * pe * u0 - gin / P0d * u0 * (1 + c) - gas_i > 0.0:
                            vol_usd = gin / P0d * u0
                            fee_usd = vol_usd * f
                            vol_arb[b] += vol_usd
                            fsum_arb[b] += f; fn_arb[b] += 1; nexec[b] += 1
                            s = s1
            else:
                scale = (1.0 - hair)
                if eps > 0.0 and dyn:
                    scale *= ((f if f > 1e-9 else 1e-9) / tier) ** (-eps)
                if tok0_in:
                    gin = a0c[j] * P0d * scale
                    s = s / (1.0 + gin * (1 - f) * s / L)
                    vol_usd = gin / P0d * u0
                else:
                    gin = a1c[j] * P1d * scale
                    s = s + gin * (1 - f) / L
                    vol_usd = gin / P1d * pe * u0
                fee_usd = vol_usd * f
                vol_noi[b] += vol_usd
                fsum_noi[b] += f; fn_noi[b] += 1
            nswap[b] += 1
            if fee_usd > 0.0:
                fees_d[b] += fee_usd * L_own / (L_own + L)
            if vol_usd > 0.0:
                k = h % NB
                bk_v[k] += vol_usd; bk_vfr[k] += vol_usd * f_raw; bk_vfa[k] += vol_usd * f
                tot_v += vol_usd; tot_vfr += vol_usd * f_raw; tot_vfa += vol_usd * f
                volfee_d[b] += vol_usd * f; vol_d[b] += vol_usd

            # ---- DEAL-ADAPTIVE / RANDOM-WALK state advance: strictly AFTER the swap -----------
            if pol == POL_DEAL or pol == POL_RW:
                if pol == POL_RW:
                    d_up = cnc[j]
                elif dpc is not None:
                    d_up = bool(dpc[j])
                else:
                    d_up = tok0_in
                if sign_flip:
                    d_up = not d_up
                if d_up:
                    f01 = f01 + step; f10 = f10 - step
                else:
                    f10 = f10 + step; f01 = f01 - step
                if f01 > f_hi:
                    f01 = f_hi; n_clip_hi += 1
                elif f01 < f_lo:
                    f01 = f_lo; n_clip_lo += 1
                if f10 > f_hi:
                    f10 = f_hi; n_clip_hi += 1
                elif f10 < f_lo:
                    f10 = f_lo; n_clip_lo += 1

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
                volfee=volfee_d, vol=vol_d, absm_sum=absm_sum, absm_n=absm_n, ok=ok_d, tot=tot_d,
                n_reanchor=n_reanchor, n_budget_bind=n_budget_bind, n_clip_hi=n_clip_hi,
                n_clip_lo=n_clip_lo, policy=policy, budget=budget, capital=cap)


def assemble(sim: dict, A: dict, capital: float = None) -> dict:
    """Daily P&L of the LP position from the simulator's midnight state."""
    cap = CAPITAL if capital is None else capital
    p = A["pool"]; P0d = 10.0 ** p["d0"]; P1d = 10.0 ** p["d1"]
    nb = sim["nb"]
    u0b, peb, sb, srb, sab = sim["u0_b"], sim["pe_b"], sim["st_b"], sim["s_real_b"], sim["s_at_b"]
    L_own = cap * srb * P0d / (2.0 * np.where(u0b > 0, u0b, 1.0))
    k = np.arange(nb - 1)
    Vs = u0b[k] * L_own[k] * (1.0 / (sab[k] * P0d) + sab[k] * peb[k] / P1d)
    Ve = u0b[k + 1] * L_own[k] * (1.0 / (sab[k + 1] * P0d) + sab[k + 1] * peb[k + 1] / P1d)
    pnl = (Ve - Vs) + sim["fees"][k]
    okfrac = np.where(sim["tot"][k] > 0, sim["ok"][k] / np.maximum(sim["tot"][k], 1), 1.0)
    valid = (np.isfinite(pnl) & np.isfinite(Vs) & (Vs > 0) & (okfrac > 0.99)
             & (sb[k] <= MAX_STALE) & (sb[k + 1] <= MAX_STALE)
             & np.isfinite(sab[k]) & np.isfinite(sab[k + 1]))
    return dict(days=sim["bts"][k], pnl=pnl, fees=sim["fees"][k], inv=(Ve - Vs), Vs=Vs, valid=valid,
                L_own=L_own[k], nswap=sim["nswap"][k], nexec=sim["nexec"][k], narb=sim["narb"][k],
                vol_arb=sim["vol_arb"][k], vol_noise=sim["vol_noise"][k],
                volfee=sim["volfee"][k], vol=sim["vol"][k],
                fee_arb_mean=np.where(sim["fn_arb"][k] > 0, sim["fsum_arb"][k] / np.maximum(sim["fn_arb"][k], 1), np.nan),
                fee_noi_mean=np.where(sim["fn_noi"][k] > 0, sim["fsum_noi"][k] / np.maximum(sim["fn_noi"][k], 1), np.nan),
                absm=np.where(sim["absm_n"][k] > 0, sim["absm_sum"][k] / np.maximum(sim["absm_n"][k], 1), np.nan),
                s_at_b=sab, s_real_b=srb, capital=cap)


def _nanmean(a) -> float:
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    return float(a.mean()) if a.size else float("nan")


def diff_series(dyn: dict, sta: dict, capital: float = None) -> dict:
    """HEADLINE series: candidate minus static, on the same days, both valid."""
    cap = CAPITAL if capital is None else capital
    m = dyn["valid"] & sta["valid"]
    d = dyn["pnl"][m] - sta["pnl"][m]
    return dict(days=dyn["days"][m], pnl=d, ret=d / cap,
                fee_diff=dyn["fees"][m] - sta["fees"][m], inv_diff=dyn["inv"][m] - sta["inv"][m],
                dyn_pnl=dyn["pnl"][m], sta_pnl=sta["pnl"][m], mask=m,
                fee_arb_mean=_nanmean(dyn["fee_arb_mean"][m]), fee_noi_mean=_nanmean(dyn["fee_noi_mean"][m]),
                vwap_fee=float(dyn["volfee"][m].sum() / max(dyn["vol"][m].sum(), 1e-9)),
                sta_vwap_fee=float(sta["volfee"][m].sum() / max(sta["vol"][m].sum(), 1e-9)),
                vol_total=float(dyn["vol"][m].sum()), sta_vol_total=float(sta["vol"][m].sum()),
                dyn_fee_total=float(dyn["fees"][m].sum()), sta_fee_total=float(sta["fees"][m].sum()),
                n=int(m.sum()), capital=cap)


# ===========================================================================================
#                                       STATISTICS
# ===========================================================================================
def gate(r, x, L=BOOT_L):
    g = block_bootstrap(r, x, L=L, B=BOOT_B, seed=SEED)
    g["gate_sharpe"] = bool(g["sharpe_lo"] > 0)
    g["gate_pf"] = bool(g["pf_lo"] > 1.0)
    g["clears"] = bool(g["gate_sharpe"] and g["gate_pf"])
    g["brutal_sharpe"] = bool(g["sharpe_lo"] > 0.5)
    g["brutal_pf"] = bool(g["pf_lo"] > 1.5)
    g["clears_brutal_margin"] = bool(g["brutal_sharpe"] and g["brutal_pf"])
    return g


def by_year(res: dict) -> dict:
    out = {}
    cap = res["capital"]
    yrs = np.array([yr_of(t) for t in res["days"]])
    for y in sorted(set(yrs.tolist())):
        m = yrs == y
        r, x = res["ret"][m], res["pnl"][m]
        out[int(y)] = dict(n_days=int(m.sum()), net=float(x.sum()), ret_pct=float(x.sum() / cap * 100),
                           sharpe=sharpe(r), pf=pf(x), n_up=int((x > 0).sum()), n_dn=int((x < 0).sum()),
                           fee_diff=float(res["fee_diff"][m].sum()), inv_diff=float(res["inv_diff"][m].sum()))
    return out


def fluke(res: dict) -> dict:
    by = by_year(res)
    best = max(by, key=lambda y: by[y]["net"])
    yrs = np.array([yr_of(t) for t in res["days"]])
    m = yrs != best
    if m.sum() < 30:
        return dict(clears=False, excluded_year=int(best), note="fewer than 30 days remain")
    g = gate(res["ret"][m], res["pnl"][m])
    g["excluded_year"] = int(best)
    return g


def fmt_years(by: dict) -> str:
    return "\n".join(
        f"    {y}: n={v['n_days']:3d} ({v['n_up']:3d}up/{v['n_dn']:3d}dn) net {v['net']:>+11,.1f} "
        f"({v['ret_pct']:+7.4f}% of cap) Sharpe {v['sharpe']:+6.2f} PF {v['pf']:7.3f}  "
        f"[fee {v['fee_diff']:>+10,.1f} | inv {v['inv_diff']:>+11,.1f}]"
        for y, v in by.items())


# ===========================================================================================
#          PREMISE CHECK: is executed order flow actually direction-autocorrelated?
# ===========================================================================================
def flow_autocorr(key: str, max_lag: int = 10) -> dict:
    """The paper's economic premise, measured directly on the real swap tape.

    d_i = +1 if token0 was the input, -1 otherwise.  If E[d_i d_{i-k}] <= 0 there is nothing for a
    flow-reactive fee to exploit and the candidate is dead on arrival regardless of the P&L.
    """
    a0 = np.load(DATA / key / "amount0.npy", mmap_mode="r")
    raw = np.where(np.asarray(a0, float) > 0, 1.0, -1.0)      # every swap, no stride
    N = len(raw)
    d = raw - raw.mean()
    v = float(np.dot(d, d) / N)
    ac = {}
    for k in range(1, max_lag + 1):
        ac[k] = float(np.dot(d[k:], d[:-k]) / (N - k) / v) if v > 0 else float("nan")
    rep = float(np.mean(raw[1:] == raw[:-1]))                 # runs test
    blk = np.asarray(np.load(DATA / key / "block.npy", mmap_mode="r"), np.int64)
    same = blk[1:] == blk[:-1]
    return dict(n=int(N), mean_dir=float(raw.mean()), repeat_rate=rep, autocorr=ac,
                repeat_rate_same_block=float(np.mean(raw[1:][same] == raw[:-1][same])) if same.any() else float("nan"),
                repeat_rate_cross_block=float(np.mean(raw[1:][~same] == raw[:-1][~same])) if (~same).any() else float("nan"),
                same_block_frac=float(same.mean()),
                lag1_z=float(ac[1] * math.sqrt(N)) if v > 0 else float("nan"))


# ===========================================================================================
#                                       BUG HARNESS
# ===========================================================================================
def bug_harness() -> dict:
    """Shared data-convention checks (d) re-asserted from candidate 1, plus this candidate's own
    fee-state-machine checks.  The arm-level checks (a) off-by-one, (b) sign flip, (c) budget and
    (f) placebo are run inside run_pool as full simulations, not here."""
    out = c1.bug_harness()                       # REUSE: post-swap sqrtp convention, CPMM update,
    #                                              external-bar alignment, arb-band vs brute force,
    #                                              band widens with cost/fee, V minimised at s_ext,
    #                                              fee-share denominator, L_own marks to capital.
    # --- this candidate's own state-machine checks -----------------------------------------
    F = 0.003
    lo, hi = F * CLIP_LO_MULT, F * CLIP_HI_MULT
    f01 = f10 = F
    for _ in range(1000):                        # 1000 consecutive token0-in swaps
        f01 = min(f01 + F_STEP, hi); f10 = max(f10 - F_STEP, lo)
    out["state_saturates_to_clip"] = dict(f01_bp=f01 * 1e4, f10_bp=f10 * 1e4,
                                          hi_bp=hi * 1e4, lo_bp=lo * 1e4,
                                          ok=bool(abs(f01 - hi) < 1e-12 and abs(f10 - lo) < 1e-12))
    # symmetric alternating flow must return the state to F (no drift by construction)
    f01 = f10 = F
    for k in range(1000):
        if k % 2 == 0:
            f01 = min(f01 + F_STEP, hi); f10 = max(f10 - F_STEP, lo)
        else:
            f10 = min(f10 + F_STEP, hi); f01 = max(f01 - F_STEP, lo)
    out["alternating_flow_returns_to_tier"] = dict(f01_bp=f01 * 1e4, f10_bp=f10 * 1e4,
                                                   ok=bool(abs(f01 - F) < 1e-12 and abs(f10 - F) < 1e-12))
    # budget governor arithmetic
    out["budget_governor"] = dict(
        vwap_below_tier_no_action=float(min(1.0, F / (F * 0.8))),
        vwap_above_tier_scales_down=float(min(1.0, F / (F * 1.4))),
        ok=bool(min(1.0, F / (F * 0.8)) == 1.0 and abs(min(1.0, F / (F * 1.4)) - 1 / 1.4) < 1e-12))
    # gas sign: a costlier scenario must give a weakly larger per-swap USD gas cost
    gm = {}
    for scn in ("OPTIMISTIC", "TYPICAL", "PESSIMISTIC"):
        A = prep_pool(PRIMARY, scn)
        gm[scn] = float(np.mean(np.asarray(A["gas"][::97], float)))
    out["gas_monotone_in_scenario"] = dict(**{k: v for k, v in gm.items()},
                                           ok=bool(gm["OPTIMISTIC"] <= gm["TYPICAL"] <= gm["PESSIMISTIC"]))
    return out


# ===========================================================================================
#                                          RUN
# ===========================================================================================
def _load_blocks(key: str) -> np.ndarray:
    """Per-swap block number, index-aligned with the prep table (both are built in raw tape order)."""
    return np.load(DATA / key / "block.npy", mmap_mode="r")


def run_pool(key: str, sc_name: str, full_controls: bool, capital: float = None,
             sens: bool = False) -> dict:
    cap = CAPITAL if capital is None else capital
    p = POOLS[key]
    tier = p["fee_ppm"] / 1e6
    sc = COST_SCENARIOS[sc_name]
    A = prep_pool(key, sc_name)
    N = len(A["ts"])
    log(f"\n{'='*120}\n[{key}] {p['role']}  tier={p['fee_ppm']}ppm ({tier*1e4:.0f}bp)  {N:,} swaps  "
        f"scenario={sc_name} (arb CEX {sc['arb_cex']*1e4:.0f}bp, gas {sc['gas_pct']}/{sc['prio']}, "
        f"noise haircut {sc['noise_haircut']*100:.0f}%)  capital=${cap:,.0f}")
    log(f"    fee band [{tier*CLIP_LO_MULT*1e4:.2f}, {tier*CLIP_HI_MULT*1e4:.1f}]bp   step "
        f"{F_STEP*1e4:.1f}bp   budget window {BUDGET_WINDOW_H}h")
    out = {"pool": key, "scenario": sc_name, "n_swaps": int(N), "tier_bp": tier * 1e4, "capital": cap}

    # ---- premise ---------------------------------------------------------------------------
    ac = flow_autocorr(key)
    out["flow_autocorr"] = ac
    log(f"    PREMISE  direction repeat-rate {ac['repeat_rate']*100:.2f}% (same-block "
        f"{ac['repeat_rate_same_block']*100:.2f}%, cross-block {ac['repeat_rate_cross_block']*100:.2f}%)  "
        f"lag1 rho {ac['autocorr'][1]:+.4f} (z={ac['lag1_z']:+.1f})  lags2-5 "
        + " ".join(f"{ac['autocorr'][k]:+.4f}" for k in (2, 3, 4, 5)))

    blocks = _load_blocks(key)
    if len(blocks) != N:
        raise RuntimeError(f"block.npy length {len(blocks)} != prep length {N} for {key}")

    t0 = time.time()
    S_sta = simulate(A, sc, tier, "static", capital=cap)
    S_deal = simulate(A, sc, tier, "deal", capital=cap)
    R_sta, R_deal = assemble(S_sta, A, cap), assemble(S_deal, A, cap)
    D = diff_series(R_deal, R_sta, cap)
    log(f"    sim {time.time()-t0:.0f}s   eval days {D['n']}   reanchors sta/deal "
        f"{S_sta['n_reanchor']}/{S_deal['n_reanchor']}   budget bound on {S_deal['n_budget_bind']:,} "
        f"swaps ({100*S_deal['n_budget_bind']/max(N,1):.1f}%)  clips hi/lo "
        f"{S_deal['n_clip_hi']:,}/{S_deal['n_clip_lo']:,}")
    if D["n"] < 60:
        log("    too few valid days")
        return out

    # ---- calibration of the endogenised counterfactual against the REAL pool -----------------
    S_real = simulate(A, sc, tier, "static", endogenise=False, capital=cap)
    R_real = assemble(S_real, A, cap)
    mm = R_sta["valid"]
    lev = {}
    for nm, RR in (("REAL-FLOW(historical)", R_real), ("STATIC(endogenised)", R_sta),
                   ("DEAL-ADAPTIVE", R_deal)):
        lev[nm] = dict(lp_fee_usd=float(RR["fees"][mm].sum()), arb_vol_usd=float(RR["vol_arb"][mm].sum()),
                       noise_vol_usd=float(RR["vol_noise"][mm].sum()), n_arbside=int(RR["narb"][mm].sum()),
                       n_arb_exec=int(RR["nexec"][mm].sum()), n_swaps_exec=int(RR["nswap"][mm].sum()),
                       mean_abs_m_bp=float(np.nanmean(RR["absm"][mm]) * 1e4),
                       vwap_fee_bp=float(RR["volfee"][mm].sum() / max(RR["vol"][mm].sum(), 1e-9) * 1e4),
                       lp_pnl_usd=float(RR["pnl"][mm].sum()))
    out["levels"] = lev
    log("    LEVEL diagnostics over the evaluation window:")
    for nm, v_ in lev.items():
        log(f"      {nm:24s} LP fee ${v_['lp_fee_usd']:>10,.0f}  LP P&L ${v_['lp_pnl_usd']:>12,.0f}  "
            f"arbvol ${v_['arb_vol_usd']/1e9:>7.2f}B  noisevol ${v_['noise_vol_usd']/1e9:>7.2f}B  "
            f"arbexec {v_['n_arb_exec']:>9,}/{v_['n_arbside']:>9,}  VWAPfee {v_['vwap_fee_bp']:6.2f}bp")
    out["endogenised_static_fee_over_real_fee"] = (lev["STATIC(endogenised)"]["lp_fee_usd"]
                                                   / max(lev["REAL-FLOW(historical)"]["lp_fee_usd"], 1e-9))
    log(f"      calibration: endogenised-static LP fee / real historical LP fee = "
        f"{out['endogenised_static_fee_over_real_fee']:.3f}  (1.000 = perfectly calibrated)")
    v = np.isfinite(S_sta["s_at_b"]) & np.isfinite(S_sta["s_real_b"]) & (S_sta["s_real_b"] > 0)
    lr = np.log(S_sta["s_at_b"][v] / S_sta["s_real_b"][v])
    out["static_arm_vs_real_path"] = dict(
        n=int(v.sum()), median_abs_log_gap=float(np.median(np.abs(lr))),
        p95_abs_log_gap=float(np.percentile(np.abs(lr), 95)),
        corr_daily_logret=float(np.corrcoef(np.diff(np.log(S_sta["s_at_b"][v])),
                                            np.diff(np.log(S_sta["s_real_b"][v])))[0, 1]))
    log(f"    static-arm counterfactual vs REAL pool path: median |log gap| "
        f"{out['static_arm_vs_real_path']['median_abs_log_gap']:.2e}, daily-logret corr "
        f"{out['static_arm_vs_real_path']['corr_daily_logret']:.4f}")

    # ---- BUG-CLASS CHECK (c): realised VWAP fee <= F, per calendar year ----------------------
    yrs = np.array([yr_of(t) for t in R_deal["days"]])
    vwy = {}
    for y in sorted(set(yrs[mm].tolist())):
        k = (yrs == y) & mm
        vwy[int(y)] = dict(deal_vwap_bp=float(R_deal["volfee"][k].sum() / max(R_deal["vol"][k].sum(), 1e-9) * 1e4),
                           static_vwap_bp=float(R_sta["volfee"][k].sum() / max(R_sta["vol"][k].sum(), 1e-9) * 1e4))
    worst = max(vwy.values(), key=lambda d_: d_["deal_vwap_bp"] / max(d_["static_vwap_bp"], 1e-9))
    mr = float(worst["deal_vwap_bp"] / max(worst["static_vwap_bp"], 1e-9))
    # TOL: the governor is a per-swap discretisation of a continuous constraint, so a residual of a
    # fraction of a percent is expected and is reported, not hidden.  Anything above TOL means the
    # policy is quietly charging MORE on average and the whole comparison is void.
    TOL = 1.005
    out["budget_audit"] = dict(per_year=vwy, max_ratio=mr, tolerance=TOL, holds=bool(mr <= TOL),
                               holds_exactly=bool(mr <= 1.0))
    log(f"    BUDGET AUDIT (check c) realised VWAP fee per year, deal vs static (bp): " +
        "  ".join(f"{y}:{d_['deal_vwap_bp']:.2f}/{d_['static_vwap_bp']:.2f}" for y, d_ in vwy.items()))
    log(f"      budget holds to within {TOL:.3f}: {out['budget_audit']['holds']}   max deal/static "
        f"ratio {mr:.5f}   (exact <=1.0 in every year: {out['budget_audit']['holds_exactly']})")

    # ---- headline gate ----------------------------------------------------------------------
    g = gate(D["ret"], D["pnl"])
    out["gate"] = g
    out["by_year"] = by_year(D)
    out["fluke"] = fluke(D)
    Lmed = float(np.median(np.asarray(A["L"][::max(1, N // 200_000)], float)))
    Lown_med = float(np.nanmedian(R_deal["L_own"][R_deal["valid"]]))
    out["lp_share_of_active_liquidity_median"] = Lown_med / (Lown_med + Lmed)
    out["ann_pnl_usd"] = float(D["pnl"].sum() / max(D["n"], 1) * 365)
    out["ann_return_pct_on_capital"] = out["ann_pnl_usd"] / cap * 100
    out["fee_diff_total"] = float(D["fee_diff"].sum()); out["inv_diff_total"] = float(D["inv_diff"].sum())
    out["mean_fee_arb_bp"] = float(D["fee_arb_mean"] * 1e4)
    out["mean_fee_noise_bp"] = float(D["fee_noi_mean"] * 1e4)
    out["deal_vwap_fee_bp"] = float(D["vwap_fee"] * 1e4)
    out["static_vwap_fee_bp"] = float(D["sta_vwap_fee"] * 1e4)
    out["n_losing_days"] = int((D["pnl"] < 0).sum())
    out["frac_losing_days"] = float((D["pnl"] < 0).mean())
    out["min_daily_pnl"] = float(D["pnl"].min())
    out["pf_is_degenerate"] = bool(out["n_losing_days"] == 0)
    log(fmt_gate(g, f"  HEADLINE deal-static [{sc_name}]"))
    log(f"    BRUTAL margin (Sharpe lo>0.5 & PF lo>1.5): {'PASS' if g['clears_brutal_margin'] else 'FAIL'}")
    log(f"    losing days {out['n_losing_days']}/{D['n']} ({out['frac_losing_days']*100:.2f}%)  "
        f"worst day ${out['min_daily_pnl']:+,.2f}"
        + ("   <-- PF DEGENERATE (no losing day): near-deterministic series, PF is meaningless"
           if out["pf_is_degenerate"] else ""))
    log(f"    net ${D['pnl'].sum():+,.0f} over {D['n']} days = {out['ann_return_pct_on_capital']:+.4f}%/yr on "
        f"${cap:,.0f} (fee {D['fee_diff'].sum():+,.1f}, inventory {D['inv_diff'].sum():+,.1f})")
    log(f"    realised VWAP fee: deal {out['deal_vwap_fee_bp']:.3f}bp vs static "
        f"{out['static_vwap_fee_bp']:.3f}bp  |  mean arb-side {out['mean_fee_arb_bp']:.2f}bp, "
        f"noise-side {out['mean_fee_noise_bp']:.2f}bp  |  LP share of active liq "
        f"{out['lp_share_of_active_liquidity_median']:.3e}")
    log(fmt_years(out["by_year"]))
    log(fmt_gate(out["fluke"], f"  fluke (drop {out['fluke'].get('excluded_year')})")
        if "sharpe_point" in out["fluke"] else f"    fluke: {out['fluke']}")
    out["clears_bar"] = bool(g["clears"] and out["fluke"].get("clears", False))

    # ---- ARM B (Block-Adaptive) and ARM C (Oracle reference) --------------------------------
    arms = {}
    head = float(D["pnl"].sum())

    def arm(name, note="", **kw):
        Sx = simulate(A, sc, tier, capital=cap, **kw)
        Rx = assemble(Sx, A, cap)
        Dx = diff_series(Rx, R_sta, cap)
        gx = gate(Dx["ret"], Dx["pnl"])
        frac = float(Dx["pnl"].sum() / head) if head != 0 else float("nan")
        arms[name] = dict(net=float(Dx["pnl"].sum()), frac_of_headline=frac, n=Dx["n"],
                          sharpe=gx["sharpe_point"], sharpe_lo=gx["sharpe_lo"], sharpe_hi=gx["sharpe_hi"],
                          pf=gx["pf_point"], pf_lo=gx["pf_lo"], clears=gx["clears"],
                          brutal=gx["clears_brutal_margin"],
                          vwap_fee_bp=float(Dx["vwap_fee"] * 1e4), vol_total=Dx["vol_total"],
                          vol_vs_static=float(Dx["vol_total"] / max(Dx["sta_vol_total"], 1e-9)),
                          fee_diff=float(Dx["fee_diff"].sum()), inv_diff=float(Dx["inv_diff"].sum()),
                          n_losing=int((Dx["pnl"] < 0).sum()), note=note)
        log(fmt_gate(gx, f"  {name}"))
        log(f"      net ${Dx['pnl'].sum():+,.1f} = {frac*100:+.1f}% of headline   VWAPfee "
            f"{Dx['vwap_fee']*1e4:.3f}bp   vol {Dx['vol_total']/max(Dx['sta_vol_total'],1e-9):.4f}x static   {note}")
        return Dx

    arm("ARM-B Block-Adaptive", policy="block", blocks=blocks,
        note="paper's block-keyed variant (also oracle-free)")
    arm("ARM-C Oracle-Based (REFERENCE, not oracle-free)", policy="oracle",
        note="paper's upper-bound benchmark: 1.5F toxic / 0.5F benign, NEEDS an external feed")
    # cost decomposition: the same Deal-Adaptive mechanism with the hook's OWN asymmetric costs
    # switched off.  The gap to the headline is exactly what running the hook costs; the remainder
    # is the mechanism itself.  Diagnostic, never graded.
    arm("ARM-A0 mechanism only (hook costs off)", policy="deal", dyn_costs=False,
        note="DIAGNOSTIC: no hook gas, no noise haircut -- isolates the redistribution itself")
    out["arms"] = arms
    out["hook_cost_usd"] = float(arms["ARM-A0 mechanism only (hook costs off)"]["net"] - head)

    if not full_controls:
        return out

    # =======================================================================================
    #                    MANDATORY CONTROLS  (BRUTAL gate 8 + bug-class a/b/f)
    # =======================================================================================
    log("\n    " + "-" * 110 + "\n    GATE-8 CONTROLS (run BEFORE any clears_bar claim)\n    " + "-" * 110)
    rng = np.random.default_rng(SEED)
    ctl = {}

    def ctl_arm(name, note="", **kw):
        Sx = simulate(A, sc, tier, capital=cap, **kw)
        Rx = assemble(Sx, A, cap)
        Dx = diff_series(Rx, R_sta, cap)
        gx = gate(Dx["ret"], Dx["pnl"])
        frac = float(Dx["pnl"].sum() / head) if head != 0 else float("nan")
        ctl[name] = dict(net=float(Dx["pnl"].sum()), frac_of_headline=frac, n=Dx["n"],
                         sharpe=gx["sharpe_point"], sharpe_lo=gx["sharpe_lo"], pf=gx["pf_point"],
                         pf_lo=gx["pf_lo"], clears=gx["clears"], brutal=gx["clears_brutal_margin"],
                         vwap_fee_bp=float(Dx["vwap_fee"] * 1e4), vol_total=Dx["vol_total"],
                         vol_vs_static=float(Dx["vol_total"] / max(Dx["sta_vol_total"], 1e-9)),
                         fee_diff=float(Dx["fee_diff"].sum()), inv_diff=float(Dx["inv_diff"].sum()),
                         note=note)
        log(fmt_gate(gx, f"  {name}"))
        log(f"      net ${Dx['pnl'].sum():+,.1f} = {frac*100:+.1f}% of headline   VWAPfee "
            f"{Dx['vwap_fee']*1e4:.3f}bp   vol {Dx['vol_total']/max(Dx['sta_vol_total'],1e-9):.4f}x static   {note}")
        return Dx

    # (P1) DIRECTION-SHUFFLE placebo -- the gate-8 headline control.
    #      The fee state is driven by a random permutation of the real direction sequence, so the
    #      MARGINAL direction mix (and hence the fee-state marginal distribution) is preserved
    #      exactly while every trace of serial correlation is destroyed.  The fee APPLIED to a swap
    #      is still selected by that swap's REAL direction.
    real_dir = np.asarray(np.load(DATA / key / "amount0.npy", mmap_mode="r"), dtype=np.float64) > 0
    for rep in range(3):
        perm = rng.permutation(N)
        ctl_arm(f"P1 DIRECTION-SHUFFLE #{rep+1}", policy="deal", dir_perm=real_dir[perm],
                note="marginal direction mix preserved, serial correlation destroyed")
    fr = [ctl[f"P1 DIRECTION-SHUFFLE #{r+1}"]["frac_of_headline"] for r in range(3)]
    ctl["P1 SUMMARY"] = dict(mean_frac_of_headline=float(np.mean(fr)), fracs=fr,
                             note="fraction of the headline edge that survives with NO real flow signal")
    log(f"      P1 SUMMARY: shuffled-signal placebo retains {np.mean(fr)*100:+.1f}% of the headline "
        f"edge on average (individual: {', '.join(f'{x*100:+.1f}%' for x in fr)})")

    # (P2) SIGN-FLIP  (bug-class check b)
    ctl_arm("P2 SIGN-FLIPPED update", policy="deal", sign_flip=True,
            note="raise the fee on the side that did NOT just trade; if equally good the result is noise")
    # (P3) RANDOM-WALK fee -- same marginals, zero information
    ctl_arm("P3 RANDOM-WALK fee", policy="randomwalk",
            note="+-step on a fair coin: pure fee-variance, no signal at all")
    # (P5) LOOK-AHEAD placebo (bug-class check a).  It must be MATERIALLY DIFFERENT from the causal
    #      arm -- that is what proves the graded arm really uses only the pre-swap state.  Whether
    #      it is BETTER depends on the sign of the signal's realised value: look-ahead amplifies
    #      whatever the conditioning does, so it is run in BOTH sign conventions.
    ctl_arm("P5a LOOK-AHEAD (post-swap state)", policy="deal", lookahead=True,
            note="DELIBERATE off-by-one: charges the state that only exists AFTER the swap")
    ctl_arm("P5b LOOK-AHEAD + SIGN-FLIP", policy="deal", lookahead=True, sign_flip=True,
            note="look-ahead in the sign convention that is actually profitable here; must beat P2")
    # (P4) fee-LEVEL controls: budget off, and a flat-fee sweep
    ctl_arm("P4a BUDGET OFF (diagnostic)", policy="deal", budget="none",
            note="the level lever the previous candidate died on; NOT the graded arm")
    ctl_arm("P4b BUDGET HARD-CAPPED", policy="deal", budget="hard",
            note="every applied fee also capped at F while the budget is in deficit")
    swp = {}
    for mult in (0.5, 1.5, 3.0):
        Dx = ctl_arm(f"P4c FLAT {mult:.1f}xF", policy="flat", flat_fee=tier * mult,
                     note="flat fee at a multiple of the tier -- isolates LEVEL from DYNAMICS")
        swp[f"{mult:.1f}xF"] = ctl[f"P4c FLAT {mult:.1f}xF"]
    ctl["P4c FLAT-SWEEP"] = swp
    # (G) elasticity controls -- the assumption candidate 1 died on.  Each is ALSO run with the
    #     shuffled signal, because a control arm that turns positive is only interesting if the
    #     REAL signal beats its own placebo inside that same control.
    perm_e = rng.permutation(N)
    for e in (0.5, 1.0):
        ctl_arm(f"E1 NOISE-ELASTIC eps={e}", policy="deal", eps=e,
                note="uninformed flow responds to the fee it is charged")
    ctl_arm("E1p NOISE-ELASTIC eps=1.0 + SHUFFLE", policy="deal", eps=1.0, dir_perm=real_dir[perm_e],
            note="PLACEBO inside the elasticity control -- is E1's gain signal or artefact?")
    for e in (0.5, 1.0):
        ctl_arm(f"E2 BOTH-ELASTIC eps={e}", policy="deal", eps=e, eps_arb=e,
                note="toxic flow can route to a competing venue when this pool's fee rises")
    # KCAP=1 is the one pre-registered sensitivity that flipped the sign in the first run, so its
    # placebo is run too rather than being quoted as a robustness pass.
    ctl_arm("K1 KCAP=1", policy="deal", kcap=1.0, note="arb size capped at 1x the historical swap")
    ctl_arm("K1p KCAP=1 + SHUFFLE", policy="deal", kcap=1.0, dir_perm=real_dir[perm_e],
            note="PLACEBO inside KCAP=1 -- is the KCAP=1 pass signal or artefact?")
    # (H) NAIVE replay (no endogenisation) -- the invariant-flow trap, not quotable
    S_nv = simulate(A, sc, tier, "deal", endogenise=False, capital=cap)
    S_nvs = simulate(A, sc, tier, "static", endogenise=False, capital=cap)
    D_nv = diff_series(assemble(S_nv, A, cap), assemble(S_nvs, A, cap), cap)
    g_nv = gate(D_nv["ret"], D_nv["pnl"])
    ctl["H NAIVE-replay (not quotable)"] = dict(
        net=float(D_nv["pnl"].sum()), frac_of_headline=float(D_nv["pnl"].sum() / head) if head else float("nan"),
        sharpe=g_nv["sharpe_point"], sharpe_lo=g_nv["sharpe_lo"], pf=g_nv["pf_point"], pf_lo=g_nv["pf_lo"],
        clears=g_nv["clears"], n=D_nv["n"], note="historical flow replayed at the new fee; biased by construction")
    log(fmt_gate(g_nv, "  H NAIVE-replay (not quotable)"))
    out["controls"] = ctl

    # ---- GATE-8 VERDICT, computed from the controls rather than asserted --------------------
    pl = float(np.mean(fr_net := [ctl[f"P1 DIRECTION-SHUFFLE #{r+1}"]["net"] for r in range(3)]))
    best_noinfo = max(pl, ctl["P2 SIGN-FLIPPED update"]["net"], ctl["P3 RANDOM-WALK fee"]["net"])
    out["gate8"] = dict(
        headline_net=head, placebo_shuffle_mean_net=pl, placebo_shuffle_nets=fr_net,
        signflip_net=ctl["P2 SIGN-FLIPPED update"]["net"],
        randomwalk_net=ctl["P3 RANDOM-WALK fee"]["net"],
        best_no_information_arm_net=best_noinfo,
        signal_value_usd=float(head - pl),
        frac_of_headline_that_is_artefact=(float(pl / head) if head > 0 else None),
        verdict=("the real flow signal is WORSE than its own no-information placebo: every positive "
                 "number this construction can produce is a mechanical fee-dispersion artefact"
                 if head <= pl else
                 f"{pl/head*100:.1f}% of the headline edge survives with the signal destroyed"))
    log(f"\n    GATE-8 VERDICT: headline ${head:+,.1f}   shuffle-placebo mean ${pl:+,.1f}   "
        f"sign-flip ${ctl['P2 SIGN-FLIPPED update']['net']:+,.1f}   random-walk "
        f"${ctl['P3 RANDOM-WALK fee']['net']:+,.1f}")
    log(f"      -> value added by the REAL flow signal over its own placebo: ${head - pl:+,.1f}")
    log(f"      -> {out['gate8']['verdict']}")

    if sens:
        sen = {}
        for nm, kw in [("step=0.5bp", dict(step=0.5e-4)), ("step=2bp", dict(step=2e-4)),
                       ("clip [F/2,2F]", dict(clip_lo_mult=0.5, clip_hi_mult=2.0)),
                       ("clip [F/5,5F]", dict(clip_lo_mult=0.2, clip_hi_mult=5.0)),
                       ("budget window 24h", dict(window_h=24)),
                       ("budget window 720h", dict(window_h=720)),
                       ("KCAP=1", dict(kcap=1.0)), ("KCAP=10", dict(kcap=10.0))]:
            Sx = simulate(A, sc, tier, "deal", capital=cap, **kw)
            Dx = diff_series(assemble(Sx, A, cap), R_sta, cap)
            gx = gate(Dx["ret"], Dx["pnl"])
            sen[nm] = dict(net=float(Dx["pnl"].sum()), sharpe=gx["sharpe_point"], sharpe_lo=gx["sharpe_lo"],
                           pf=gx["pf_point"], pf_lo=gx["pf_lo"], clears=gx["clears"],
                           brutal=gx["clears_brutal_margin"], vwap_fee_bp=float(Dx["vwap_fee"] * 1e4))
            log(fmt_gate(gx, f"  SENS {nm}"))
        out["sensitivities"] = sen
    return out


def main():
    global CAPITAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--pools", default="")
    ap.add_argument("--scenarios", default="TYPICAL")
    ap.add_argument("--controls", action="store_true")
    ap.add_argument("--controls-any-scenario", action="store_true",
                    help="also run the gate-8 controls under the NON-GRADEABLE scenarios, so that a "
                         "pass there can be checked against its own placebo rather than quoted")
    ap.add_argument("--sens", action="store_true")
    ap.add_argument("--no-bug-harness", action="store_true")
    ap.add_argument("--capital", type=float, default=CAPITAL)
    ap.add_argument("--out", default="results.json")
    a = ap.parse_args()
    CAPITAL = float(a.capital)
    keys = [k.strip() for k in a.pools.split(",") if k.strip()] or list(POOLS)
    scs = [s.strip() for s in a.scenarios.split(",") if s.strip()]
    t_start = time.time()
    log(f"run_utc={dt.datetime.now(dt.timezone.utc).isoformat()}")
    log(f"CAPITAL=${CAPITAL:,.0f}  step={F_STEP*1e4:.1f}bp  clip=[F/{1/CLIP_LO_MULT:.0f},{CLIP_HI_MULT:.0f}F]  "
        f"budget window={BUDGET_WINDOW_H}h  KCAP={KCAP}  boot B={BOOT_B} L={BOOT_L} seed={SEED}")
    log(BINANCE_FEE_NOTE)
    log(f"gate scenario={GATE_SCENARIO}; non-gradeable={sorted(NON_GRADEABLE)}")
    R = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), capital=CAPITAL,
             f_step=F_STEP, clip=[CLIP_LO_MULT, CLIP_HI_MULT], budget_window_h=BUDGET_WINDOW_H,
             kcap=KCAP, boot=dict(B=BOOT_B, L=BOOT_L, seed=SEED), binance_fee_note=BINANCE_FEE_NOTE,
             cost_scenarios=COST_SCENARIOS, gate_scenario=GATE_SCENARIO,
             non_gradeable=sorted(NON_GRADEABLE), primary=PRIMARY, neg_control=NEG_CONTROL,
             pools={},
             prior_result_candidate1=dict(
                 verdict="REJECTED: ~98% of the headline edge was a fee-LEVEL construction artefact",
                 source="results_amm_inventory_dynamic_fee/VERDICT.json"),
             prior_result_cycle5_passive_lp=dict(
                 sharpe=-1.177, sharpe_ci=[-2.028, -0.652], pf=0.0143,
                 source="results_concentrated_liquidity_lp/results.json"))
    if not a.no_bug_harness:
        log("\n" + "=" * 120 + "\nBUG HARNESS (shared data conventions + fee-state machine)\n" + "=" * 120)
        bh = bug_harness()
        R["bug_harness"] = bh
        log(json.dumps({k: v for k, v in bh.items() if k != "arb_band_vs_bruteforce"}, indent=1, default=str))
    for k in keys:
        R["pools"].setdefault(k, {})
        for s in scs:
            R["pools"][k][s] = run_pool(
                k, s, full_controls=(a.controls and k in (PRIMARY, NEG_CONTROL)
                                     and (s == GATE_SCENARIO or a.controls_any_scenario)),
                capital=CAPITAL, sens=(a.sens and k == PRIMARY and s == GATE_SCENARIO))
            (RES / a.out).write_text(json.dumps(R, indent=1, default=str))
    (RES / a.out).write_text(json.dumps(R, indent=1, default=str))
    (RES / a.out.replace(".json", ".log")).write_text("\n".join(_log), encoding="utf-8")
    log(f"\ntotal {time.time()-t_start:.0f}s -> {RES / a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
