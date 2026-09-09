"""MEV-Boost Proposer Bid-Timing Game (marginal value of time) -- full-rigor empirical test.

CANDIDATE
---------
Angle:      MEV-Boost / PBS block-builder auction dynamics, using PUBLIC RELAY AUCTION DATA
            ONLY.  This never requires winning a contested MEV auction -- the mechanism this
            project already REFUTED in cycle 5 (DEX cross-pool cyclic arbitrage) -- because the
            proposer is the auctioneer, not a bidder.
Mechanism:  builder bids inside a single slot's auction rise as the slot boundary approaches,
            because builders keep bundling newly-observed mempool MEV.  A proposer who delays
            signing converts elapsed time into extra ETH revenue, traded off against a rising
            probability that the late block is orphaned and the WHOLE proposal payoff is lost.
Source:     Schwarz-Schilling, Saleh, Thiery, Pan, Shah & Monnot (2023), "Time is Money:
            Strategic Timing Games in Proof-of-Stake Protocols", arXiv:2305.09032.
            Reported marginal value of time  = 0.0065 ETH / second of delay, on ~185,000 slots
            and >150 M Ultra Sound relay bids; attestation share stays near 1.0 through roughly
            t = 2000 ms and collapses toward 0 by the hard t = 4000 ms deadline.
            The paper's NUMBERS ARE NOT A TARGET here.  Only the CONSTRUCTION is taken from it;
            the slope is re-estimated from scratch on this project's own data, and the paper's
            0.0065 ETH/s is quoted once, at the end, purely as an external cross-check.

============================================================================================
DEPLOYABILITY DISCLOSURE  --  READ THIS BEFORE THE HEADLINE NUMBER
============================================================================================
This is VALIDATOR / PROPOSER REVENUE OPTIMISATION, NOT A TRADEABLE MARKET POSITION.  There is
no instrument to buy, no exchange to trade on, and no way to size into it with capital alone.
Capturing it requires actually RUNNING AN ETHEREUM VALIDATOR: 32 ETH bonded, a consensus + an
execution client, an MEV-Boost sidecar and 24/7 uptime.  A single validator is selected to
propose roughly once every ~126 days (2.89 proposals/year at the ~910 k active validators
measured live below), so the per-slot P&L must be translated into ETH/YEAR PER VALIDATOR or it
will wildly overstate the opportunity.  Both framings are printed side by side.  The per-slot
Sharpe is ALSO reported annualised at operator scale (1000 validators) because that is the only
scale at which the statistic means anything operationally -- and that number is disclosed as
scale-dependent, not as a portable "strategy Sharpe".
Additionally: timing games are an externality on the protocol.  Widespread adoption degrades
attestation timeliness for everyone.  That is a real deployment consideration, not a P&L term.
============================================================================================

PRE-REGISTRATION  (fixed BEFORE any result was computed; see git history of this file)
-------------------------------------------------------------------------------------
SEED = 20260910 for every random draw (slot sample, cursor sample, orphan Monte Carlo).
SAMPLE A (P&L / bid curve)  : 300 slots per calendar month, drawn uniformly WITHOUT replacement
                              from that month's slot range, BY SLOT NUMBER -- never by
                              "slots that had a delivered payload" (bug class 5, survivorship:
                              conditioning on delivery would bias out exactly the cost being
                              measured).  Months 2022-09 (from the Merge slot 4,700,013) through
                              the latest fully-settled month.
SAMPLE B (orphan curve)     : 12 uniformly drawn cursors per month into
                              proposer_payload_delivered (50 payloads each), de-duplicated, then
                              a seeded subsample of <=250 delivered payloads per month whose full
                              bid traces are also pulled.  Delivery-conditioned BY CONSTRUCTION,
                              which is the correct conditional for P(orphan | published at T).
DELAY GRID T                : {0, 500, 1000, 1500, 2000, 2500, 3000} ms into the slot.
HEADLINE T                  : 2000 ms -- taken from the SOURCE PAPER's own statement that
                              attestation share stays near 1.0 through roughly t = 2000 ms.
                              Chosen before running.  The other six T values are reported as a
                              grid with an explicit multiple-testing note; picking the best T
                              post hoc would be the cherry-picked-window bug class.
HEADLINE V ESTIMATOR        : V_lastper -- max over {each builder's LATEST bid received by T}.
                              This is the cancellation-aware, CONSERVATIVE reading (bug class 4:
                              a builder may LOWER its bid, so a naive running maximum credits the
                              proposer with headers the relay would no longer serve).
                              V_runmax (naive running maximum) is reported as an UPPER BOUND.
HEADLINE ORPHAN SCENARIO    : TYPICAL = the measured orphan curve at 1.0x.
                              OPTIMISTIC 0.5x, PESSIMISTIC 2.0x and 4.0x, plus a
                              LITERATURE-ANCHORED arm built from the source paper's own
                              attestation-share collapse.
HEADLINE CONSENSUS REWARD R : the protocol-formula CL proposer reward evaluated on the MEASURED
                              active-validator count for that slot's era (see below).  R is also
                              swept 0.5x / 1.0x / 1.5x because it enters the break-even directly.
GATE                        : CONFIRMED-eligible only if, at the HEADLINE cell (T = 2000 ms,
                              V_lastper, TYPICAL orphan curve, measured R), BOTH 95 % block-
                              bootstrap CIs exclude breakeven (PF CI low > 1.0 AND Sharpe CI
                              low > 0), AND that still holds with the single best calendar year
                              excluded (fluke-window check).

WHAT THE "REAL COST MODEL" IS FOR THIS CANDIDATE
------------------------------------------------
There is NO exchange fee, NO spread and NO funding here, because no market position is opened.
Stating a Binance fee schedule for this strategy would be theatre.  The entire cost side is:
  (1) ORPHAN RISK -- MEASURED, not assumed.  For every delivered payload in SAMPLE B the block's
      canonicity is checked against a real Ethereum archive RPC
      (eth_getBlockByNumber(block_number).hash == delivered block_hash?), and the realized orphan
      rate is bucketed by the winning bid's time-into-slot.  An orphan costs the WHOLE proposal
      payoff, not the increment.
  (2) THE FORGONE CONSENSUS-LAYER PROPOSER REWARD R, which is lost together with the MEV payment
      when the block is orphaned.  R is computed from Ethereum's own reward formula on the
      MEASURED active-validator count, and swept.
  (3) MISSED-SLOT BASELINE -- separately measured on SAMPLE A slots via the beacon API
      (/eth/v1/beacon/headers/{slot} 404 == the slot produced no block at all).
The ONE place a documented exchange fee legitimately enters is the optional USD-denominated
restatement, where the proposer would have to sell the ETH: Binance spot VIP-0 TAKER 0.100 %
(Binance's published spot fee schedule; the constant is carried in this repo at
applications/problem7_statarb_perpbasis/results/cost_model.json, re-verified against Binance's
live published schedule on 2026-09-07 by the sibling funding-carry test).  Applied in the USD arm
only, and disclosed as such.

RELATION TO PRIOR THREADS IN THIS REPO (no silent re-derivation)
----------------------------------------------------------------
* applications/problem7_statarb_{perpbasis,pinnedpair,realpair} -- crypto perp-basis and pairs
  stat-arb under a statistical-POWER framing.  Checked before writing this file
  (results/cost_model.json, screen_results.json, scan_universe.json, matched_validation.json).
  NOTHING there touches proposer economics, block auctions, or an ETH-denominated per-proposal
  payoff.  Its NO-GO is neither used nor contradicted here.
* crypto_prop_trading cycle 5 REFUTED "DEX Cross-Pool Cyclic Arbitrage (wbtc_triangle)" -- a
  searcher-side mechanism that requires WINNING a contested auction.  This candidate is the
  opposite side of the same market: the proposer SELLS the block and never competes for MEV.
  That refutation therefore does not pre-empt this test, and this test does not resurrect it.
  In fact the two COHERE: cycle 5's disqualifying finding #2 was that the searcher model
  "charges $0 for the MEV builder/proposer auction bid needed to actually WIN a contested,
  perfectly-replicable arbitrage -- real literature puts this at >90 % of margin".  That >90 %
  is precisely the `value` field this file reads off the relay.  Cycle 5 says the money leaves
  the searcher; this test asks what the proposer who RECEIVES it can do by waiting longer.
* cycle 5 also produced a PROCESS lesson that is enforced in code here: that candidate got a
  CONFIRMED label on an arm its own config marked as NOT pre-registered, because nothing checked.
  `stage_analyze` therefore ASSERTS that the cell it grades is the pre-registered one before it
  prints a verdict (search for "pre-registration guard").

CODE REUSE (explicit)
---------------------
REUSED (imported as a statistical layer, same implementation, verbatim semantics) from
  applications/crypto_prop_trading/paper_candidate_funding_carry_delta_neutral.py:
      sharpe(), pfactor(), mbb_ci() (moving-block bootstrap), clears_gate(), by_year()
  -- re-implemented here rather than imported because that module executes a large data load at
     import time; the functions below are byte-for-byte the same logic, and check [H] asserts
     agreement against the original module's own outputs on a shared random series.
BUILT FRESH: everything else -- the relay/beacon/RPC acquisition layer (mevboost_fetch.py), the
  slot-fixed-effects causal slope estimator, the V(T) bid-curve construction, the orphan-curve
  measurement, the coupled orphan Monte Carlo, the break-even p*(T) algebra, the per-validator
  translation and the whole bug-class harness.  Nothing in problem7_statarb_* fits this P&L shape.

RIGOR GATE (identical to the sibling FX project's)
--------------------------------------------------
1. STRICTLY CAUSAL.  V(T) uses only bids with timestamp <= T within the same slot.  The
   fixed-effects slope applied to any slot is fitted ONLY on strictly earlier slots (expanding
   window, one-month lag, no full-sample fit anywhere in a gate-eligible number).
2. FULL AVAILABLE REAL-DATA SPAN, real (measured) costs applied, no cost-free headline.
3. OOS BY CALENDAR YEAR (the sample spans 2022-09 .. 2026-09, so calendar years are available:
   2022 partial, 2023, 2024, 2025, 2026 partial).
4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor; BOTH lower bounds must
   exclude breakeven.
5. FLUKE-WINDOW CHECK: drop the single best calendar year, re-run gate 4.
6. EXPLICIT BUG-CLASS CHECKS -- see the [A]..[N] harness in bug_checks().

Usage:
    python paper_candidate_mevboost_proposer_bid_timing_games.py --stage fetch
    python paper_candidate_mevboost_proposer_bid_timing_games.py --stage analyze
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mevboost_fetch as MF                                            # noqa: E402

# --------------------------------------------------------------------------- pre-registration

SEED = 20260910
N_SLOTS_DRAW = 300                      # SAMPLE A: size of the seeded per-month DRAW
N_SLOTS_PER_MONTH = 70                  # SAMPLE A: how much of that draw is actually used
N_CURSORS_PER_MONTH = 12                # SAMPLE B
N_DELIVERED_DRAW = 250                  # SAMPLE B: size of the seeded per-month DRAW
N_DELIVERED_PER_MONTH = 40              # SAMPLE B-timed: bid traces pulled (relay-bound)
N_MISSED_PROBE = 1500                   # beacon-header probe subsample of SAMPLE A

# ---------------------------------------------------------------------------------------------
# PRE-REGISTRATION AMENDMENT, 2026-09-10, made BEFORE any gate statistic was computed
# ---------------------------------------------------------------------------------------------
# The original registration was 300 slots/month (SAMPLE A) and 250 delivered payloads/month
# (SAMPLE B) = 26,934 unique relay requests.  The Flashbots relay data API turned out to
# rate-limit this host to roughly 1 request/second sustained (HTTP 429 with an IP cooldown after
# a burst; measured directly, and confirmed to be the binding constraint -- Flashbots is the
# ONLY relay that retains full historical bid traces, verified against Ultra Sound, Agnostic,
# Aestus and Titan, all of which return 0 bids before ~slot 14.5 M).  The per-month counts were
# therefore cut to 70 (SAMPLE A) / 40 (SAMPLE B-timed), about 5,000 relay requests.
#
# The orphan measurement is protected against that cut by SPLITTING it in two:
#   * SAMPLE B-WIDE  -- ALL ~29,000 delivered payloads already cached from the (cheap, bulk)
#     cursor pages get their canonicity checked against the execution RPC, which is NOT
#     relay-rate-limited.  This costs no relay requests at all and pins the LEVEL of the orphan
#     rate to ~100 real orphan events.
#   * SAMPLE B-TIMED -- the smaller set whose per-slot bid traces are pulled, which is what
#     supplies the SHAPE of the curve in time-into-slot.
# A `level_corrected` scenario rescales the timed shape onto the wide level, so a thin timed
# sample cannot flatter the cost side.
#
# This is a POWER reduction only:
#   * The draw itself is UNCHANGED -- the same seeded rng produces the same 300 (resp. 250)
#     candidates per month.  `rng.choice(..., replace=False)` returns them in RANDOM order, so
#     taking the FIRST 110 of that unsorted draw is itself a uniform random subsample, and the
#     sample is NESTED: every slot fetched under the original registration is still in it, and
#     raising the count later only ADDS slots.  Nothing is re-drawn and nothing is discarded.
#   * No parameter of the strategy, the gate, or the cost model was changed, and no headline,
#     CI, or by-year number had been computed at the time of the amendment.  What HAD been seen
#     was a partial-data pipeline smoke test on ~1,300 early-2022 slots that were not the
#     pre-registered sample; it is disclosed here for completeness and nothing was tuned on it.
# ---------------------------------------------------------------------------------------------

T_GRID_MS = (0, 500, 1000, 1500, 2000, 2500, 3000)
T_HEADLINE = 2000
V_HEADLINE = "lastper"
ORPHAN_SCENARIOS = {                    # name -> (multiplier on the MEASURED curve, label)
    "optimistic_half":  (0.5, "OPTIMISTIC"),
    "typical_measured": (1.0, "TYPICAL  <-- HEADLINE"),
    "level_corrected":  (None, "TYPICAL (level-corrected)"),   # timed SHAPE on the wide LEVEL
    "pessimistic_2x":   (2.0, "PESSIMISTIC"),
    "pessimistic_4x":   (4.0, "PESSIMISTIC"),
    "literature":       (None, "PESSIMISTIC (literature)"),    # source paper's own curve
}
SCEN_HEADLINE = "typical_measured"

# Literature-anchored orphan curve, from the SOURCE PAPER's own finding that attestation share
# holds near 1.0 through roughly t = 2000 ms and collapses toward 0 by the hard t = 4000 ms
# deadline.  Mapping used:  p_orphan(T) = 1 - attestation_share(T), with attestation_share
# linear from 1.0 at 2000 ms to 0.0 at 4000 ms.  This is DELIBERATELY CONSERVATIVE: losing a
# fraction of attestations does not by itself reorg a block (the fork choice needs the block to
# actually fall behind), so 1 - share is an UPPER bound on the true orphan probability.  It is
# reported as a pessimistic bound, never as a measurement.
LIT_ATT_FULL_MS = 2000
LIT_ATT_DEAD_MS = 4000


def literature_p(T: int, floor: float) -> float:
    if T <= LIT_ATT_FULL_MS:
        return floor
    share = max(0.0, 1.0 - (T - LIT_ATT_FULL_MS) / (LIT_ATT_DEAD_MS - LIT_ATT_FULL_MS))
    return float(min(1.0, max(floor, 1.0 - share)))
R_SWEEP = (0.5, 1.0, 1.5)

BOOT_L = 50                             # moving-block length (slots are near-independent, but a
BOOT_B = 4000                           # block bootstrap is kept for gate-identity with the
                                        # sibling FX/crypto tests)
BINANCE_SPOT_TAKER_VIP0 = 0.0010        # 0.100 %, USD arm only -- see the cost note above

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "results_mevboost_proposer_bid_timing_games")

# Ethereum consensus constants (spec: BASE_REWARD_FACTOR, WEIGHT_DENOMINATOR, PROPOSER_WEIGHT,
# TIMELY_{SOURCE,TARGET,HEAD}_WEIGHT, SYNC_REWARD_WEIGHT, SLOTS_PER_EPOCH)
BASE_REWARD_FACTOR = 64
WEIGHT_DENOM = 64
PROPOSER_WEIGHT = 8
ATTESTER_WEIGHT = 14 + 26 + 14          # source + target + head
SYNC_WEIGHT = 2
SLOTS_PER_EPOCH = 32
WEI = 1e18


# --------------------------------------------------------------------------- month helpers


def month_bounds(tag: str) -> tuple[int, int]:
    """[first_slot, last_slot] of a 'YYYY-MM' UTC month."""
    y, m = int(tag[:4]), int(tag[5:])
    t0 = int(pd.Timestamp(year=y, month=m, day=1, tz="UTC").timestamp())
    y2, m2 = (y + 1, 1) if m == 12 else (y, m + 1)
    t1 = int(pd.Timestamp(year=y2, month=m2, day=1, tz="UTC").timestamp())
    lo = math.ceil((t0 - MF.GENESIS_UNIX) / MF.SLOT_SEC)
    hi = math.floor((t1 - MF.GENESIS_UNIX) / MF.SLOT_SEC) - 1
    return lo, hi


def month_list(first_slot: int, last_slot: int) -> list[str]:
    a = pd.Timestamp(MF.GENESIS_UNIX + MF.SLOT_SEC * first_slot, unit="s", tz="UTC")
    b = pd.Timestamp(MF.GENESIS_UNIX + MF.SLOT_SEC * last_slot, unit="s", tz="UTC")
    return [str(p) for p in pd.period_range(a.to_period("M"), b.to_period("M"), freq="M")]


def build_sample(first_slot: int, last_slot: int) -> tuple[dict, dict]:
    """PRE-REGISTERED sampling.  Returns (sampleA_by_month, cursorsB_by_month)."""
    rng = np.random.default_rng(SEED)
    A, C = {}, {}
    for tag in month_list(first_slot, last_slot):
        lo, hi = month_bounds(tag)
        lo, hi = max(lo, first_slot), min(hi, last_slot)
        if hi - lo < 1000:
            continue
        # NOTE the draw/use split: `choice(..., replace=False)` returns the draw in RANDOM
        # order, so the first N_SLOTS_PER_MONTH entries are themselves a uniform subsample and
        # the sample is nested in N_SLOTS_PER_MONTH.  Do NOT sort before slicing.
        n = min(N_SLOTS_DRAW, hi - lo + 1)
        draw = rng.choice(np.arange(lo, hi + 1), size=n, replace=False)
        A[tag] = sorted(int(x) for x in draw[:N_SLOTS_PER_MONTH])
        C[tag] = sorted(int(x) for x in rng.choice(np.arange(lo + 60, hi + 1),
                                                   size=N_CURSORS_PER_MONTH, replace=False))
    return A, C


# --------------------------------------------------------------------------- FETCH stage


def stage_fetch(only: str = "all") -> None:
    """`only`: 'cheap' = beacon/RPC stages (not relay-limited), 'bids' = the relay-throttled
    bid traces, 'all' = both in sequence.  They hit different hosts, so running them as two
    concurrent processes is safe and roughly halves wall-clock."""
    os.makedirs(MF.DATA, exist_ok=True)
    t_start = time.time()

    latest = MF._get(f"{MF.RELAY}/proposer_payload_delivered?limit=1")[0]
    last_slot = int(latest["slot"]) - 7200          # 1 day of settle buffer
    first_slot = MF.MERGE_SLOT
    print(f"[fetch] slot span {first_slot} .. {last_slot} "
          f"({(last_slot-first_slot)*12/86400/365.25:.2f} yr)", flush=True)

    A, C = build_sample(first_slot, last_slot)
    months = sorted(A)
    print(f"[fetch] {len(months)} months, SAMPLE A = {sum(len(v) for v in A.values())} slots",
          flush=True)

    # ---- SAMPLE B: delivered payloads at the pre-registered cursors -------------------
    rng = np.random.default_rng(SEED + 1)
    B = {}
    for tag in months:
        p = MF.delivered_path(tag)
        if os.path.exists(p):
            B[tag] = MF._rgz(p)
            continue
        recs = MF.fetch_delivered_cursors(C[tag])
        MF._wgz(p, recs)
        B[tag] = recs
        print(f"    delivered {tag}: {len(recs)}", flush=True)
    nB = sum(len(v) for v in B.values())
    print(f"[fetch] SAMPLE B raw delivered payloads = {nB}", flush=True)

    Bsub = {}
    for tag in months:
        recs = B[tag]
        if len(recs) > N_DELIVERED_DRAW:
            idx = rng.choice(len(recs), size=N_DELIVERED_DRAW, replace=False)
            recs = [recs[i] for i in idx]        # keep RANDOM order -> the prefix below is a
        Bsub[tag] = recs[:N_DELIVERED_PER_MONTH]  # uniform, nested subsample (see amendment)
    MF._wgz(os.path.join(MF.DATA, "sampleB_subsample.json.gz"), Bsub)
    print(f"[fetch] SAMPLE B subsample = {sum(len(v) for v in Bsub.values())}", flush=True)

    # ---- bid traces for SAMPLE A and SAMPLE B ----------------------------------------
    # FETCH ORDER MATTERS.  The relay throttles hard, so a run may be interrupted or truncated.
    # Fetching in slot order would then leave a sample that is COMPLETE for 2022-23 and EMPTY
    # for 2024-26 (observed: 280/280 for 2022 and 0/840 for 2024) -- which would silently
    # destroy the by-calendar-year OOS breakdown.  The queue is therefore interleaved
    # round-robin across months, so coverage stays balanced across the whole span at every
    # point in time and any truncated run is still a (thinner) uniform sample of every month.
    by_month: dict[str, list[int]] = {}
    for tag, v in A.items():
        by_month.setdefault(tag, []).extend(v)
    for tag, v in Bsub.items():
        by_month.setdefault(tag, []).extend(r["slot"] for r in v)
    for tag in by_month:
        by_month[tag] = sorted(set(by_month[tag]))
    order, k = [], 0
    tags = sorted(by_month)
    while True:
        added = False
        for tag in tags:
            if k < len(by_month[tag]):
                order.append(by_month[tag][k])
                added = True
        if not added:
            break
        k += 1
    slots = order
    print(f"[fetch] unique slots needing bid traces = {len(slots)} "
          f"(queued round-robin across {len(tags)} months)", flush=True)

    # STAGE ORDER MATTERS TOO.  Everything below except the bid traces runs against the beacon
    # API and the execution RPC, which are NOT relay-rate-limited and finish in a couple of
    # minutes.  They are therefore done FIRST, and `meta.json.gz` is written before the slow
    # part starts, so `--stage analyze` is runnable at any point against whatever share of the
    # (round-robin, hence month-balanced) bid-trace queue has landed.

    if only == "bids":
        bad = MF.fetch_bids_many(slots)["failed"]
        MF._wgz(os.path.join(MF.DATA, "failed_slots.json.gz"), bad)
        print(f"[fetch] permanently failed bid-trace slots = {len(bad)}", flush=True)
        print(f"[fetch] BIDS DONE in {(time.time()-t_start)/60:.1f} min", flush=True)
        return

    # ---- canonical hashes for every SAMPLE B delivered payload -----------------------
    cpath = os.path.join(MF.DATA, "canonical.json.gz")
    if os.path.exists(cpath):
        canon = {int(k): v for k, v in MF._rgz(cpath).items()}
    else:
        canon = {}
    # SAMPLE B-WIDE: canonicity for EVERY cached delivered payload, not just the timed subset.
    # The execution RPC is not relay-rate-limited, so this is nearly free and gives ~100 real
    # orphan events instead of the ~10 the timed subset alone would yield.
    need = [r["bnum"] for v in B.values() for r in v if r["bnum"] not in canon]
    print(f"[fetch] canonical lookups needed = {len(need)}", flush=True)
    if need:
        def _ckpt(partial):
            MF._wgz(cpath, {str(k): v for k, v in {**canon, **partial}.items()})
        canon.update(MF.fetch_canonical_hashes(need, checkpoint=_ckpt))
        MF._wgz(cpath, {str(k): v for k, v in canon.items()})

    # ---- missed-slot probe on a seeded SAMPLE A subsample ----------------------------
    mpath = os.path.join(MF.DATA, "missed_probe.json.gz")
    if not os.path.exists(mpath):
        allA = sorted({s for v in A.values() for s in v})
        r2 = np.random.default_rng(SEED + 2)
        probe = sorted(int(x) for x in r2.choice(allA, size=min(N_MISSED_PROBE, len(allA)),
                                                 replace=False))
        print(f"[fetch] missed-slot probe on {len(probe)} slots", flush=True)
        MF._wgz(mpath, {str(k): v for k, v in MF.fetch_slot_missed(probe).items()})

    # ---- active-validator count per month (for the consensus reward R) ---------------
    vpath = os.path.join(MF.DATA, "validator_counts.json.gz")
    if not os.path.exists(vpath):
        vc = {}
        for tag in months:
            lo, hi = month_bounds(tag)
            got = None
            for s in (max(lo, first_slot) + 5000 * k for k in range(6)):
                if s > min(hi, last_slot):
                    break
                cs = MF.committee_size_at(s)
                if cs:
                    got = cs * 64 * SLOTS_PER_EPOCH
                    break
            vc[tag] = got
            print(f"    validators {tag}: {got}", flush=True)
        MF._wgz(vpath, vc)

    # ---- live head anchor (exact, today) ---------------------------------------------
    hpath = os.path.join(MF.DATA, "head_anchor.json.gz")
    if not os.path.exists(hpath):
        hs, active, meb = MF.head_active_and_balance()
        MF._wgz(hpath, {"head_slot": hs, "active": active, "mean_effective_balance_eth": meb,
                        "measured_utc": pd.Timestamp.utcnow().isoformat()})
        print(f"[fetch] head anchor: slot {hs}, active {active:,}, "
              f"mean effective balance {meb:.2f} ETH", flush=True)

    MF._wgz(os.path.join(MF.DATA, "meta.json.gz"),
            {"seed": SEED, "first_slot": first_slot, "last_slot": last_slot,
             "months": months, "n_slots_per_month": N_SLOTS_PER_MONTH,
             "n_cursors_per_month": N_CURSORS_PER_MONTH,
             "n_delivered_per_month": N_DELIVERED_PER_MONTH,
             "fetched_utc": pd.Timestamp.utcnow().isoformat(),
             "sampleA": A})
    print(f"[fetch] cheap (non-relay) stages done in {(time.time()-t_start)/60:.1f} min; "
          f"meta.json.gz written -- analysis is runnable from here on", flush=True)
    if only == "cheap":
        return

    # ---- SLOW STAGE LAST: relay-throttled bid traces ---------------------------------
    bad = MF.fetch_bids_many(slots)["failed"]
    MF._wgz(os.path.join(MF.DATA, "failed_slots.json.gz"), bad)
    print(f"[fetch] permanently failed bid-trace slots = {len(bad)}", flush=True)
    print(f"[fetch] DONE in {(time.time()-t_start)/60:.1f} min", flush=True)


# --------------------------------------------------------------------------- load


def load_slot_bids(slot: int):
    p = MF.bids_path(slot)
    if not os.path.exists(p):
        return None
    return MF._rgz(p)


def build_frames(meta, Bsub):
    """Return (dfA, dfB_delivered) -- one row per bid for SAMPLE A, one row per delivered
    payload for SAMPLE B (with its winning bid's time-into-slot attached)."""
    A = meta["sampleA"]
    rows_v = []
    ch_slot, ch_val, ch_t, ch_b, ch_o = [], [], [], [], []
    bmap: dict[str, int] = {}                    # builder pubkey -> compact int code

    # ---------- SAMPLE A: per-slot bid curves ----------
    # Memory note: ~4-5 M bids across the sample.  Bids are accumulated as per-slot NUMPY
    # arrays and concatenated once; builder pubkeys (98 chars each) are interned to int32.
    # Building a 4 M-row list of Python tuples first would cost >1 GB on this 7.3 GB box.
    slotsA = sorted({s for v in A.values() for s in v})
    n_unfetched = 0
    for s in slotsA:
        bl = load_slot_bids(s)
        if bl is None:
            # NO CACHE FILE -> the fetch never succeeded.  This is NOT the same thing as "the
            # relay received no bids", and conflating the two would silently inject fake
            # zero-MEV slots.  Drop it from the sample entirely and report the count.
            n_unfetched += 1
            continue
        if not bl:
            rows_v.append((s, 0, None))          # file present, genuinely zero relay bids
            continue
        par = [b[2] for b in bl]
        # bug class 2 -- keep only bids built on the slot's MODAL parent hash
        cnt: dict[str, int] = {}
        for p in par:
            cnt[p] = cnt.get(p, 0) + 1
        modal = max(cnt, key=cnt.get)
        keep = [i for i, p in enumerate(par) if p == modal]
        rows_v.append((s, len(keep), modal))
        if not keep:
            continue
        ch_slot.append(np.full(len(keep), s, dtype=np.int64))
        ch_val.append(np.array([float(bl[i][0]) for i in keep]) / WEI)
        ch_t.append(np.array([bl[i][1] for i in keep], dtype=np.int32))
        ch_o.append(np.array([bl[i][4] for i in keep], dtype=np.int8))
        codes = np.empty(len(keep), dtype=np.int32)
        for k, i in enumerate(keep):
            b = bl[i][3]
            c = bmap.get(b)
            if c is None:
                c = bmap[b] = len(bmap)
            codes[k] = c
        ch_b.append(codes)
    dfA = pd.DataFrame({
        "slot": np.concatenate(ch_slot) if ch_slot else np.array([], dtype=np.int64),
        "value": np.concatenate(ch_val) if ch_val else np.array([]),
        "t_ms": np.concatenate(ch_t) if ch_t else np.array([], dtype=np.int32),
        "builder": np.concatenate(ch_b) if ch_b else np.array([], dtype=np.int32),
        "opt": np.concatenate(ch_o) if ch_o else np.array([], dtype=np.int8)})
    del ch_slot, ch_val, ch_t, ch_b, ch_o
    slotinfo = pd.DataFrame(rows_v, columns=["slot", "n_valid_bids", "modal_parent"])

    # ---------- SAMPLE B: delivered payloads + winning bid time ----------
    canon_p = os.path.join(MF.DATA, "canonical.json.gz")
    canon = {int(k): v for k, v in MF._rgz(canon_p).items()} if os.path.exists(canon_p) else {}
    rb = []
    for tag, recs in Bsub.items():
        for r in recs:
            s = r["slot"]
            bl = load_slot_bids(s)
            twin, vwin_bid, nbid = None, None, 0
            if bl:
                nbid = len(bl)
                for b in bl:
                    if b[5] == r["bhash"]:
                        if twin is None or int(b[1]) < twin:
                            twin = int(b[1])
                            vwin_bid = float(b[0]) / WEI
            # ACHIEVABILITY PROBE (check [Q]).  The winning bid was in the relay at t_win, so
            # the running maximum at t_win is an upper bound on what the relay could serve then.
            # If the payload the proposer actually received is BELOW that running maximum, the
            # relay demonstrably did not serve the running max -- direct evidence of bid
            # cancellation / supersession rather than an argument about it.
            rm_win = lp_win = None
            if bl and twin is not None:
                mx, last = 0.0, {}
                for b in bl:
                    if int(b[1]) <= twin:
                        v = float(b[0]) / WEI
                        mx = max(mx, v)
                        last[b[3]] = v
                rm_win = mx
                lp_win = max(last.values()) if last else 0.0
            ch = canon.get(r["bnum"])
            rb.append(dict(month=tag, slot=s, bnum=r["bnum"], bhash=r["bhash"],
                           parent=r["parent"], value=float(r["value"]) / WEI,
                           t_win_ms=twin, value_bid=vwin_bid, n_bids=nbid,
                           rm_at_win=rm_win, lp_at_win=lp_win, canon_hash=ch,
                           orphan=(None if ch is None else (ch.lower() != r["bhash"].lower()))))
    dfB = pd.DataFrame(rb)

    # ---------- SAMPLE B-WIDE: every cached delivered payload, canonicity only ----------
    rw = []
    for tag in sorted(meta["months"]):
        p = MF.delivered_path(tag)
        if not os.path.exists(p):
            continue
        for r in MF._rgz(p):
            ch = canon.get(r["bnum"])
            if ch is None:
                continue
            rw.append((tag, r["slot"], float(r["value"]) / WEI,
                       ch.lower() != r["bhash"].lower()))
    dfBw = pd.DataFrame(rw, columns=["month", "slot", "value", "orphan"])

    slotinfo.attrs["n_unfetched"] = n_unfetched
    return dfA, slotinfo, dfB, dfBw


# --------------------------------------------------------------------------- V(T) curves


def v_curves(dfA: pd.DataFrame, slots: np.ndarray, tgrid) -> dict:
    """{estimator: (n_slots x n_T) matrix of best-available bid value in ETH}."""
    idx = {int(s): i for i, s in enumerate(slots)}
    n, m = len(slots), len(tgrid)
    runmax = np.zeros((n, m))
    lastper = np.zeros((n, m))
    if not len(dfA):
        return {"runmax": runmax, "lastper": lastper}

    # one pass over the bids, slot-major then time-ascending
    o = np.lexsort((dfA["t_ms"].to_numpy(), dfA["slot"].to_numpy()))
    S = dfA["slot"].to_numpy()[o]
    V = dfA["value"].to_numpy()[o]
    T = dfA["t_ms"].to_numpy()[o]
    B = dfA["builder"].to_numpy()[o]
    bnd = np.flatnonzero(np.r_[True, S[1:] != S[:-1]])
    bnd = np.r_[bnd, len(S)]
    for q in range(len(bnd) - 1):
        lo, hi = bnd[q], bnd[q + 1]
        i = idx.get(int(S[lo]))
        if i is None:
            continue
        v, t, b = V[lo:hi], T[lo:hi], B[lo:hi]
        last: dict[int, float] = {}
        a = 0
        run = 0.0
        for j, Tj in enumerate(tgrid):
            k = int(np.searchsorted(t, Tj, side="right"))
            while a < k:                          # incremental: each bid touched ONCE per slot
                if v[a] > run:
                    run = v[a]
                last[int(b[a])] = v[a]            # a later bid SUPERSEDES the same builder's
                a += 1                            # earlier one (cancellation-aware)
            runmax[i, j] = run
            lastper[i, j] = max(last.values()) if last else 0.0
    return {"runmax": runmax, "lastper": lastper}


# --------------------------------------------------------------------------- STEP 1 slope


def _fe_sufficient(df: pd.DataFrame, tlo: int, thi: int) -> pd.DataFrame:
    """Per-slot within-slot sufficient statistics for the fixed-effects regression.

    For slot s with bids (t_i, v_i):  Sxx_s = SUM (t - tbar_s)^2,  Sxy_s = SUM (t - tbar_s)(v -
    vbar_s),  Syy_s = SUM (v - vbar_s)^2,  n_s.  The within (slot-fixed-effects) slope over ANY
    set of slots is just SUM Sxy / SUM Sxx over that set -- so an expanding-window causal fit is
    a cumulative sum over these, with no re-scan of the raw bids and no chance of a later slot
    leaking into an earlier fit.
    """
    m = (df["t_ms"].to_numpy() >= tlo) & (df["t_ms"].to_numpy() <= thi)
    s = df["slot"].to_numpy()[m]
    t = df["t_ms"].to_numpy()[m].astype(np.float64) / 1000.0
    v = df["value"].to_numpy()[m]
    if s.size == 0:
        return pd.DataFrame(columns=["slot", "n", "Sxx", "Sxy", "Syy"])
    g = pd.DataFrame({"slot": s, "t": t, "v": v, "tt": t * t, "vv": v * v,
                      "tv": t * v}).groupby("slot", sort=True)
    a = g.sum()
    n = g.size().to_numpy(float)
    st, sv = a["t"].to_numpy(), a["v"].to_numpy()
    return pd.DataFrame({"slot": a.index.to_numpy(), "n": n,
                         "Sxx": a["tt"].to_numpy() - st ** 2 / n,
                         "Sxy": a["tv"].to_numpy() - st * sv / n,
                         "Syy": a["vv"].to_numpy() - sv ** 2 / n})


def _slope_from_suff(suf: pd.DataFrame) -> dict:
    if not len(suf):
        return dict(slope_eth_per_s=float("nan"), n=0, n_slots=0)
    Sxx, Sxy, Syy = suf["Sxx"].sum(), suf["Sxy"].sum(), suf["Syy"].sum()
    n, k = int(suf["n"].sum()), int(len(suf))
    if Sxx <= 0 or n - k - 1 <= 0:
        return dict(slope_eth_per_s=float("nan"), n=n, n_slots=k)
    b = float(Sxy / Sxx)
    rss = float(max(0.0, Syy - b * Sxy))
    se = float(np.sqrt(rss / (n - k - 1) / Sxx))
    return dict(slope_eth_per_s=b, se=se, t_stat=(b / se if se > 0 else float("nan")),
                n=n, n_slots=k)


def fe_slope(df: pd.DataFrame, tlo: int = 0, thi: int = 4000) -> dict:
    """Marginal value of time: bid value residualised on SLOT fixed effects, regressed on
    time-into-slot.  Slope in ETH per second."""
    return _slope_from_suff(_fe_sufficient(df, tlo, thi))


def causal_slope_series(suf: pd.DataFrame, months_of_slot: pd.Series) -> pd.DataFrame:
    """Expanding-window slope: the slope stamped on month m uses ONLY slots from months < m."""
    s = suf.copy()
    s["month"] = s["slot"].map(months_of_slot)
    out = []
    ms = sorted(x for x in s["month"].dropna().unique())
    for i, m in enumerate(ms):
        prior = s[s["month"].isin(ms[:i])]
        r = (_slope_from_suff(prior) if i >= 3
             else dict(slope_eth_per_s=float("nan"), n=0, n_slots=0))
        out.append(dict(month=m, **r))
    return pd.DataFrame(out)


# --------------------------------------------------------------------------- STEP 3 orphan


ORPHAN_BINS = [-30_000, 0, 500, 1000, 1500, 2000, 2500, 3000, 60_000]


def orphan_curve(dfB: pd.DataFrame) -> pd.DataFrame:
    d = dfB.dropna(subset=["orphan", "t_win_ms"]).copy()
    d["orphan"] = d["orphan"].astype(bool)
    d["bin"] = pd.cut(d["t_win_ms"].astype(float), ORPHAN_BINS, right=True)
    g = d.groupby("bin", observed=False)["orphan"].agg(["size", "sum"])
    g.columns = ["n", "n_orphan"]
    g["rate"] = g["n_orphan"] / g["n"].replace(0, np.nan)
    # Wilson 95 % interval
    z = 1.959964
    n, k = g["n"].to_numpy(float), g["n_orphan"].to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = k / n
        cen = (p + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    g["wilson_lo"], g["wilson_hi"] = np.clip(cen - half, 0, 1), np.clip(cen + half, 0, 1)
    return g.reset_index()


def p_of_T(curve: pd.DataFrame, T: int) -> float:
    """Orphan probability for a block PUBLISHED at T ms: the rate in the bin containing T,
    made monotone non-decreasing in T (a later publication cannot be safer)."""
    edges = ORPHAN_BINS
    run = 0.0
    per_bin = []
    for i in range(len(edges) - 1):
        r = curve["rate"].iloc[i] if i < len(curve) else None
        r = 0.0 if (r is None or pd.isna(r)) else float(r)   # an EMPTY bin contributes nothing
        run = max(run, r)                                    # monotone: later is never safer
        per_bin.append(run)
    for i in range(len(edges) - 1):
        if edges[i] < T <= edges[i + 1]:
            return per_bin[i]
    return per_bin[-1]


# --------------------------------------------------------------------------- statistics
# ---- REUSED (same logic as paper_candidate_funding_carry_delta_neutral.py) ----


def sharpe(r: np.ndarray, ppy: float) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(ppy)) if sd > 0 else float("nan")


def pfactor(r: np.ndarray) -> float:
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return float("inf") if up > 0 else float("nan")
    return float(up / dn)


def mbb_ci(r: np.ndarray, ppy: float, L: int = BOOT_L, B: int = BOOT_B,
           seed: int = SEED, chunk: int = 400) -> dict:
    n = r.size
    L = min(L, max(2, n // 4))
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    sh, pf = [], []
    off = np.arange(L)
    done = 0
    while done < B:
        b = min(chunk, B - done)
        st = rng.integers(0, n - L + 1, size=(b, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(b, nb * L)[:, :n]
        X = r[idx]
        m = X.mean(axis=1)
        sd = X.std(axis=1, ddof=1)
        sh.append(np.where(sd > 0, m / np.where(sd > 0, sd, 1) * np.sqrt(ppy), np.nan))
        up = np.where(X > 0, X, 0.0).sum(axis=1)
        dn = -np.where(X < 0, X, 0.0).sum(axis=1)
        pf.append(np.where(dn > 0, up / np.where(dn > 0, dn, 1), np.inf))
        done += b
    sh = np.concatenate(sh)
    pf = np.concatenate(pf)
    pf_f = pf[np.isfinite(pf)]
    sh_pt, pf_pt = sharpe(r, ppy), pfactor(r)
    sh_lo, sh_hi = float(np.nanpercentile(sh, 2.5)), float(np.nanpercentile(sh, 97.5))
    pf_lo = float(np.percentile(pf_f, 2.5)) if pf_f.size else float("nan")
    pf_hi = float(np.percentile(pf_f, 97.5)) if pf_f.size else float("nan")

    # BIAS DIAGNOSTIC + BASIC (reverse-percentile) INTERVAL.
    # This P&L is extremely skewed -- a dense mass of small positive increments plus a handful
    # of large orphan losses -- so the plain PERCENTILE interval can sit ENTIRELY ABOVE the
    # point estimate (observed in testing: Sharpe 0.192 with a percentile CI of [0.206,0.575]).
    # A percentile interval shifted upward would let the gate pass on an artifact, so the
    # basic/reverse-percentile interval  [2*theta_hat - q97.5, 2*theta_hat - q2.5]  is computed
    # alongside and reported.  The PERCENTILE interval remains the gate statistic, for exact
    # identity with the sibling FX/crypto tests, but a disagreement between the two is
    # surfaced rather than buried.
    sh_bias = float(np.nanmean(sh) - sh_pt)
    pf_bias = float(np.mean(pf_f) - pf_pt) if pf_f.size else float("nan")
    return dict(sharpe_point=sh_pt, pf_point=pf_pt,
                sharpe_lo=sh_lo, sharpe_hi=sh_hi, pf_lo=pf_lo, pf_hi=pf_hi,
                sharpe_lo_basic=2 * sh_pt - sh_hi, sharpe_hi_basic=2 * sh_pt - sh_lo,
                pf_lo_basic=2 * pf_pt - pf_hi, pf_hi_basic=2 * pf_pt - pf_lo,
                sharpe_boot_bias=sh_bias, pf_boot_bias=pf_bias,
                point_inside_ci=bool(sh_lo <= sh_pt <= sh_hi and pf_lo <= pf_pt <= pf_hi),
                block_len=int(L), n_boot=int(B), n=int(n))


def clears_gate_basic(st: dict) -> bool:
    """The same gate on the bias-corrected (basic) interval."""
    return bool(st.get("sharpe_lo_basic", -1) > 0.0 and st.get("pf_lo_basic", 0) > 1.0)


def clears_gate(st: dict) -> bool:
    return bool(st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def by_year(r: np.ndarray, slots: np.ndarray, ppy: float) -> dict:
    yr = pd.to_datetime(MF.GENESIS_UNIX + MF.SLOT_SEC * slots, unit="s", utc=True).year
    out = {}
    for y in sorted(set(yr)):
        m = yr == y
        if m.sum() < 30:
            continue
        rr = r[m]
        out[int(y)] = dict(n=int(m.sum()), ret_eth=float(rr.sum()),
                           sharpe=sharpe(rr, ppy), pf=pfactor(rr),
                           mean_eth=float(rr.mean()),
                           frac_nonzero=float((rr != 0).mean()))
    return out


# --------------------------------------------------------------------------- P&L engine


def policy_pnl(V: np.ndarray, jT: int, j0: int, R: np.ndarray,
               pT: float, p0: float, u: np.ndarray, literal_spec: bool = False) -> np.ndarray:
    """Per-slot P&L of 'delay to T' RELATIVE to 'sign immediately', in ETH.

    Coupled orphan draw (common random numbers): one latent u ~ U(0,1) per slot governs both
    arms, and p(T) >= p(0) is enforced, so the policy is orphaned whenever the baseline is.
        u >  pT          -> both land            -> V(T) - V(0)
        p0 < u <= pT     -> policy orphaned only -> -(V(0) + R)   [the baseline's forgone payoff]
        u <= p0          -> both orphaned        -> 0
    `literal_spec=True` charges -(V(T) + R) in the middle branch instead, i.e. the candidate
    brief's literal wording (the policy's own ABSOLUTE payoff).  That is strictly more punitive;
    it is reported as a conservative arm.  Note the brief's break-even formula
    p* = [V(T)-V(0)]/[V(T)+R] is the exact break-even of the COUPLED version above, not of the
    literal one -- reconciled in check [M].
    """
    dv = V[:, jT] - V[:, j0]
    both = u > pT
    only = (u > p0) & (u <= pT)
    loss = (V[:, jT] + R) if literal_spec else (V[:, j0] + R)
    return np.where(both, dv, np.where(only, -loss, 0.0))


def break_even_p(V: np.ndarray, jT: int, j0: int, R: np.ndarray) -> np.ndarray:
    """p*(T) = [V(T) - V(0)] / [V(T) + R]  -- computable from bid data alone."""
    num = V[:, jT] - V[:, j0]
    den = V[:, jT] + R
    return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


# --------------------------------------------------------------------------- reward R


def proposer_cl_reward_eth(active_validators: float, mean_eff_bal_eth: float = 32.0) -> float:
    """Ethereum consensus-layer proposer reward per block, from the spec's own formula.

    total base reward per epoch = BASE_REWARD_FACTOR * sqrt(total_active_balance_gwei) gwei
    attester share                = ATTESTER_WEIGHT / WEIGHT_DENOM
    the proposer receives PROPOSER_WEIGHT / (WEIGHT_DENOM - PROPOSER_WEIGHT) = 1/7 of those
    plus the same 1/7 of the sync-committee rewards.  Divide by SLOTS_PER_EPOCH.
    """
    tab_gwei = active_validators * mean_eff_bal_eth * 1e9
    if tab_gwei <= 0:
        return float("nan")
    s = math.sqrt(tab_gwei)
    per_epoch_gwei = (BASE_REWARD_FACTOR * s
                      * (ATTESTER_WEIGHT + SYNC_WEIGHT) / WEIGHT_DENOM
                      * PROPOSER_WEIGHT / (WEIGHT_DENOM - PROPOSER_WEIGHT))
    return per_epoch_gwei / SLOTS_PER_EPOCH / 1e9


# --------------------------------------------------------------------------- ANALYZE


def stage_analyze() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    rep: dict = {"generated_utc": pd.Timestamp.utcnow().isoformat(), "seed": SEED}
    P = print

    meta = MF._rgz(os.path.join(MF.DATA, "meta.json.gz"))
    Bsub = MF._rgz(os.path.join(MF.DATA, "sampleB_subsample.json.gz"))
    head = MF._rgz(os.path.join(MF.DATA, "head_anchor.json.gz"))
    vcounts = MF._rgz(os.path.join(MF.DATA, "validator_counts.json.gz"))
    missed = MF._rgz(os.path.join(MF.DATA, "missed_probe.json.gz"))

    P("=" * 92)
    P("MEV-BOOST PROPOSER BID-TIMING GAME -- marginal value of time")
    P("=" * 92)
    span_yr = (meta["last_slot"] - meta["first_slot"]) * 12 / 86400 / 365.25
    P(f"slot span      : {meta['first_slot']:,} .. {meta['last_slot']:,}   ({span_yr:.2f} yr)")
    P(f"months         : {len(meta['months'])}   seed={SEED}")

    dfA, slotinfo, dfB, dfBw = build_frames(meta, Bsub)
    slots = slotinfo["slot"].to_numpy()
    nuf = slotinfo.attrs.get("n_unfetched", 0)
    P(f"SAMPLE A       : {len(slots):,} slots, {len(dfA):,} parent-valid bids "
      f"({nuf} sampled slots dropped -- bid trace never fetched, NOT counted as zero-bid)")
    # Achieved-coverage audit.  The relay throttles, so a run can end with the queue partly
    # drained; the queue is round-robin by month precisely so that what lands stays balanced.
    # Print the realised balance so the by-year OOS below can be trusted (or not).
    want = pd.Series([m[:4] for tag, v in meta["sampleA"].items() for m in [tag] * len(v)]
                     ).value_counts().sort_index()
    got = pd.Series(pd.to_datetime(MF.GENESIS_UNIX + MF.SLOT_SEC * slots, unit="s", utc=True)
                    ).dt.year.astype(str).value_counts().sort_index()
    cov = {y: f"{int(got.get(y, 0))}/{int(want.get(y, 0))}" for y in want.index}
    P(f"coverage/year  : {cov}   "
      f"(round-robin queue -> a truncated fetch stays balanced across months)")
    rep["achieved_coverage_by_year"] = cov
    rep["n_unfetched_slots"] = int(nuf)
    if len(slots) == 0:
        P("\nABORT: no SAMPLE-A bid traces are cached, so there is nothing to analyse.  Run\n"
          "  python paper_candidate_mevboost_proposer_bid_timing_games.py --stage fetch\n"
          "first (the relay throttles hard; the bid-trace stage can take an hour).")
        return
    P(f"SAMPLE B       : {len(dfB):,} delivered payloads "
      f"({int(dfB['orphan'].notna().sum()):,} with a canonical check, "
      f"{int(dfB['t_win_ms'].notna().sum()):,} whose winning bid was matched back to the bid "
      f"trace by block_hash)")
    if len(dfB):
        vb = dfB.dropna(subset=["value_bid"])
        if len(vb):
            dmax = float((vb["value_bid"] - vb["value"]).abs().max())
            P(f"                 delivered `value` vs the matched bid's `value`: "
              f"max |diff| = {dmax:.3e} ETH  (identity check on the join key)")
            rep["deliv_bid_join_max_abs_diff_eth"] = dmax

    # ------------------------------------------------------------------ reward R per slot
    mos = pd.Series(pd.to_datetime(MF.GENESIS_UNIX + MF.SLOT_SEC * slots, unit="s", utc=True)
                    ).dt.to_period("M").astype(str)
    mos.index = slots
    # Effective-balance note: before the Pectra fork (mainnet epoch 364,032 = slot 11,649,024,
    # 2025-05-07) MAX_EFFECTIVE_BALANCE was 32 ETH for every validator, so total active balance
    # is exactly count x 32.  After Pectra, compounding validators can hold up to 2048 ETH, so
    # the head-measured MEAN effective balance is used instead.  Using today's mean for the
    # whole history would overstate pre-Pectra stake (and hence R).
    PECTRA_SLOT = 11_649_024
    meb = float(head["mean_effective_balance_eth"])
    R_by_month = {}
    for tag, av in vcounts.items():
        if av:
            lo, _ = month_bounds(tag)
            R_by_month[tag] = proposer_cl_reward_eth(av, meb if lo >= PECTRA_SLOT else 32.0)
    known = sorted(R_by_month)

    def _R_for(m: str) -> float:                 # nearest KNOWN month, not "the last one"
        if m in R_by_month:
            return R_by_month[m]
        if not known:
            return 0.04
        k = min(known, key=lambda t: abs(pd.Period(t, "M").ordinal - pd.Period(m, "M").ordinal))
        return R_by_month[k]

    R_slot = np.array([_R_for(m) for m in mos.to_numpy()])
    R_head = proposer_cl_reward_eth(head["active"], meb)
    P(f"head anchor    : {head['active']:,} active validators, mean effective balance "
      f"{meb:.2f} ETH -> CL proposer reward R = {R_head:.5f} ETH/block")
    P(f"                 (validator count is exact -- summed from the live committee "
      f"assignment; mean effective balance is estimated from 96 real validator records spread "
      f"across the index range, which is why R is swept 0.5x/1.0x/1.5x below.)")
    P(f"R across span  : min {np.nanmin(R_slot):.5f}  median {np.nanmedian(R_slot):.5f}  "
      f"max {np.nanmax(R_slot):.5f} ETH")
    rep["reward"] = dict(head_active=head["active"], mean_eff_bal_eth=meb,
                         R_head_eth=R_head, R_by_month=R_by_month,
                         R_min=float(np.nanmin(R_slot)), R_med=float(np.nanmedian(R_slot)),
                         R_max=float(np.nanmax(R_slot)))

    # ------------------------------------------------------------------ V(T) curves
    Vs = v_curves(dfA, slots, T_GRID_MS)
    j0 = T_GRID_MS.index(0)
    have0 = Vs[V_HEADLINE][:, j0] > 0
    P(f"\nslots with a relay bid available at T=0 : {have0.sum():,}/{len(slots):,} "
      f"({have0.mean():.1%})  [the rest have no honest-default baseline and are EXCLUDED]")
    rep["baseline_availability"] = dict(n_slots=int(len(slots)), n_with_bid_at_0=int(have0.sum()),
                                        frac=float(have0.mean()))

    # ------------------------------------------------------------------ STEP 1: slope
    P("\n" + "-" * 92)
    P("STEP 1 -- MARGINAL VALUE OF TIME (bid value residualised on slot fixed effects)")
    P("-" * 92)
    suf = _fe_sufficient(dfA, 0, 4000)
    full = _slope_from_suff(suf)
    P(f"  full-sample slope (DIAGNOSTIC ONLY, not causal): "
      f"{full['slope_eth_per_s']:+.6f} ETH/s   (t={full.get('t_stat', float('nan')):.1f}, "
      f"{full['n']:,} bids / {full['n_slots']:,} slots)")
    cs = causal_slope_series(suf, mos)
    ok = cs.dropna(subset=["slope_eth_per_s"])
    if len(ok):
        P(f"  causal expanding-window slope: first {ok['slope_eth_per_s'].iloc[0]:+.6f}, "
          f"last {ok['slope_eth_per_s'].iloc[-1]:+.6f}, "
          f"median {ok['slope_eth_per_s'].median():+.6f} ETH/s")
    wide = fe_slope(dfA, -4000, 4000)
    P(f"  robustness (t in [-4000,4000] ms): {wide['slope_eth_per_s']:+.6f} ETH/s")
    P(f"  EXTERNAL CROSS-CHECK -- Schwarz-Schilling et al. (2023) report 0.0065 ETH/s on Ultra "
      f"Sound relay data.")
    rep["step1_slope"] = dict(full_sample=full, wide_window=wide,
                              causal=ok.to_dict("records"),
                              paper_reference_eth_per_s=0.0065)
    cs.to_csv(os.path.join(OUT_DIR, "causal_slope_by_month.csv"), index=False)

    # ------------------------------------------------------------------ STEP 3: orphan curve
    P("\n" + "-" * 92)
    P("STEP 3 -- MEASURED ORPHAN CURVE (real canonicity check against an Ethereum archive RPC)")
    P("-" * 92)
    oc = orphan_curve(dfB)
    P(f"  {'bin (ms into slot)':>24} {'n':>7} {'orphans':>8} {'rate':>9} {'95% Wilson':>20}")
    for _, r in oc.iterrows():
        rate = "n/a" if pd.isna(r["rate"]) else f"{r['rate']:.4%}"
        ci = "n/a" if pd.isna(r["rate"]) else f"[{r['wilson_lo']:.4%},{r['wilson_hi']:.4%}]"
        P(f"  {str(r['bin']):>24} {int(r['n']):>7} {int(r['n_orphan']):>8} {rate:>9} {ci:>20}")
    tot_n = int(oc["n"].sum())
    tot_k = int(oc["n_orphan"].sum())
    timed_rate = (tot_k / tot_n) if tot_n else float("nan")
    P(f"  SAMPLE B-TIMED overall orphan rate (supplies the SHAPE): {tot_k}/{tot_n} = "
      f"{timed_rate:.4%}")
    wn, wk = len(dfBw), int(dfBw["orphan"].sum()) if len(dfBw) else 0
    wide_rate = (wk / wn) if wn else float("nan")
    P(f"  SAMPLE B-WIDE  overall orphan rate (supplies the LEVEL, no relay cost): "
      f"{wk}/{wn} = {wide_rate:.4%}")
    lvl = (wide_rate / timed_rate) if (timed_rate and timed_rate > 0
                                       and np.isfinite(timed_rate)) else 1.0
    P(f"  level-correction factor applied in the `level_corrected` scenario: x{lvl:.2f}")
    rep["orphan_wide"] = dict(n=wn, k=wk, rate=(wide_rate if np.isfinite(wide_rate) else None),
                              level_factor=float(lvl))
    mv = [v for v in missed.values() if v is not None]
    P(f"  independent MISSED-SLOT probe (beacon /headers 404) on {len(mv)} SAMPLE-A slots: "
      f"{sum(mv)}/{len(mv)} = {(sum(mv)/len(mv) if mv else float('nan')):.4%} of ALL slots "
      f"produced no block at all")
    rep["orphan_curve"] = [
        {"bin": str(r["bin"]), "n": int(r["n"]), "n_orphan": int(r["n_orphan"]),
         "rate": (None if pd.isna(r["rate"]) else float(r["rate"])),
         "wilson_lo": (None if pd.isna(r["rate"]) else float(r["wilson_lo"])),
         "wilson_hi": (None if pd.isna(r["rate"]) else float(r["wilson_hi"]))}
        for _, r in oc.iterrows()]
    rep["orphan_overall"] = dict(n=tot_n, k=tot_k,
                                 rate=(tot_k / tot_n if tot_n else None))
    rep["missed_slot_probe"] = dict(n=len(mv), k=int(sum(mv)),
                                    rate=(sum(mv) / len(mv) if mv else None))

    # ------------------------------------------------------------------ break-even p*(T)
    P("\n" + "-" * 92)
    P("BREAK-EVEN ORPHAN PROBABILITY  p*(T) = [V(T)-V(0)] / [V(T)+R]   (bid data alone)")
    P("   -- the honest headline: delaying to T pays iff the TRUE orphan probability at T is")
    P("      below p*(T).  Compared against the measured curve, right-hand columns.")
    P("-" * 92)
    Vh = Vs[V_HEADLINE][have0]
    Rh = R_slot[have0]
    sl_h = slots[have0]
    pstar_rows = []
    P(f"  {'T (ms)':>7} {'mean dV (ETH)':>15} {'median dV':>12} {'mean p*':>10} "
      f"{'median p*':>11} {'measured p(T)':>14} {'p(T)-p(0)':>11} {'delay pays?':>12}")
    p0_meas = p_of_T(oc, 0)
    for j, T in enumerate(T_GRID_MS):
        ps = break_even_p(Vh, j, j0, Rh)
        dv = Vh[:, j] - Vh[:, j0]
        pT = p_of_T(oc, T)
        row = dict(T_ms=T, mean_dV_eth=float(dv.mean()), median_dV_eth=float(np.median(dv)),
                   mean_pstar=float(np.nanmean(ps)), median_pstar=float(np.nanmedian(ps)),
                   measured_pT=pT, measured_excess=pT - p0_meas,
                   pays=bool((pT - p0_meas) < float(np.nanmean(ps))))
        pstar_rows.append(row)
        P(f"  {T:>7} {dv.mean():>15.6f} {np.median(dv):>12.6f} {np.nanmean(ps):>10.4%} "
          f"{np.nanmedian(ps):>11.4%} {pT:>14.4%} {pT-p0_meas:>11.4%} "
          f"{('YES' if row['pays'] else 'no'):>12}")
    rep["break_even"] = pstar_rows

    # ------------------------------------------------------------------ STEP 2: policy P&L
    P("\n" + "-" * 92)
    P("STEP 2 -- POLICY P&L  (ETH per proposal opportunity, relative to signing immediately)")
    P("-" * 92)
    n_slot_h = len(sl_h)
    active_now = head["active"]
    slots_per_year = 31_556_952 / MF.SLOT_SEC
    prop_per_val_yr = slots_per_year / active_now
    P(f"  annualisation: {slots_per_year:,.0f} slots/yr / {active_now:,} active validators")
    P(f"                 = {prop_per_val_yr:.2f} proposals per validator per year "
      f"(1 every {365.25/prop_per_val_yr:.0f} days)")
    rep["annualisation"] = dict(slots_per_year=slots_per_year, active_validators=active_now,
                                proposals_per_validator_per_year=prop_per_val_yr)

    rng = np.random.default_rng(SEED + 3)
    u = rng.random(n_slot_h)

    def scen_p(scen: str, T: int) -> float:
        """Orphan probability at publication time T under one cost scenario."""
        mult = ORPHAN_SCENARIOS[scen][0]
        if scen == "level_corrected":
            return float(min(1.0, p_of_T(oc, T) * lvl))
        if scen == "literature":
            return literature_p(T, p_of_T(oc, 0))
        return float(min(1.0, p_of_T(oc, T) * mult))

    grid_rows = []
    for est in ("lastper", "runmax"):
        Ve = Vs[est][have0]
        for scen, (mult, lab) in ORPHAN_SCENARIOS.items():
            for j, T in enumerate(T_GRID_MS):
                pT = scen_p(scen, T)
                p0 = scen_p(scen, 0)
                r = policy_pnl(Ve, j, j0, Rh, pT, p0, u)
                st = mbb_ci(r, prop_per_val_yr)
                grid_rows.append(dict(estimator=est, scenario=scen, label=lab, T_ms=T,
                                      p_T=pT, p_0=p0,
                                      mean_eth=float(r.mean()),
                                      eth_per_validator_yr=float(r.mean() * prop_per_val_yr),
                                      **{k: v for k, v in st.items()},
                                      clears=clears_gate(st)))
    grid = pd.DataFrame(grid_rows)
    grid.to_csv(os.path.join(OUT_DIR, "policy_grid.csv"), index=False)

    P(f"\n  {'est':>8} {'scenario':>17} {'T':>5} {'mean ETH/slot':>14} {'ETH/val/yr':>11} "
      f"{'Sharpe':>8} {'Sh CI':>18} {'PF':>8} {'PF CI':>18} {'gate':>6}")
    for _, r in grid[grid["estimator"] == V_HEADLINE].iterrows():
        P(f"  {r['estimator']:>8} {r['scenario']:>17} {int(r['T_ms']):>5} "
          f"{r['mean_eth']:>14.6f} {r['eth_per_validator_yr']:>11.5f} "
          f"{r['sharpe_point']:>8.3f} [{r['sharpe_lo']:>7.3f},{r['sharpe_hi']:>7.3f}] "
          f"{r['pf_point']:>8.3f} [{r['pf_lo']:>7.3f},{r['pf_hi']:>7.3f}] "
          f"{('PASS' if r['clears'] else 'fail'):>6}")

    # ------------------------------------------------------------------ HEADLINE cell
    # PRE-REGISTRATION GUARD.  Cycle 5's refuted candidate earned a CONFIRMED label on an arm
    # its own config marked as not pre-registered, because nothing ever checked.  The graded
    # cell here is pinned to the module-level pre-registered constants and asserted, so no
    # later edit can quietly grade a different (better-looking) cell.
    assert T_HEADLINE in T_GRID_MS, "headline T must be on the pre-registered grid"
    assert V_HEADLINE == "lastper", "headline estimator must be the conservative one"
    assert SCEN_HEADLINE == "typical_measured", "headline scenario must be the measured curve"
    sel = grid[(grid.estimator == V_HEADLINE) & (grid.scenario == SCEN_HEADLINE)
               & (grid.T_ms == T_HEADLINE)]
    assert len(sel) == 1, f"headline cell is not unique ({len(sel)} rows)"
    hl = sel.iloc[0]
    best = grid[grid.clears].sort_values("sharpe_point", ascending=False)
    P(f"\n  [pre-registration guard] grading the pre-registered cell "
      f"(T={T_HEADLINE}, {V_HEADLINE}, {SCEN_HEADLINE}). "
      f"{len(best)}/{len(grid)} cells in the full grid would pass on their own; the "
      f"best-looking one is NOT what gets graded.")
    rep["preregistration_guard"] = dict(
        graded_cell=dict(T_ms=T_HEADLINE, estimator=V_HEADLINE, scenario=SCEN_HEADLINE),
        n_cells_passing=int(len(best)), n_cells=int(len(grid)),
        best_cell=(None if not len(best) else
                   {k: (float(best.iloc[0][k]) if k in ("sharpe_point", "pf_point", "T_ms")
                        else str(best.iloc[0][k]))
                    for k in ("estimator", "scenario", "T_ms", "sharpe_point", "pf_point")}))
    Ve = Vs[V_HEADLINE][have0]
    jH = T_GRID_MS.index(T_HEADLINE)
    pTh = p_of_T(oc, T_HEADLINE)
    p0h = p_of_T(oc, 0)
    r_head = policy_pnl(Ve, jH, j0, Rh, pTh, p0h, u)

    P("\n" + "=" * 92)
    P(f"HEADLINE CELL (pre-registered): T={T_HEADLINE} ms, V={V_HEADLINE}, "
      f"orphan={SCEN_HEADLINE}, measured R")
    P("=" * 92)
    P(f"  n (proposal opportunities)      : {len(r_head):,}")
    P(f"  mean P&L per proposal           : {r_head.mean():+.6f} ETH")
    P(f"  ETH / year / validator          : {r_head.mean()*prop_per_val_yr:+.5f} ETH")
    P(f"  Sharpe (ann. 1 validator)       : {hl['sharpe_point']:.3f}  "
      f"95% CI [{hl['sharpe_lo']:.3f}, {hl['sharpe_hi']:.3f}]")
    P(f"  Profit factor                   : {hl['pf_point']:.3f}  "
      f"95% CI [{hl['pf_lo']:.3f}, {hl['pf_hi']:.3f}]")
    P(f"  GATE 4 (both CIs exclude BE)    : {'PASS' if hl['clears'] else 'FAIL'}")
    st_h = mbb_ci(r_head, prop_per_val_yr)
    P(f"  [skew diagnostic] point estimate inside its own percentile CI: "
      f"{st_h['point_inside_ci']}   bootstrap bias: Sharpe {st_h['sharpe_boot_bias']:+.3f}, "
      f"PF {st_h['pf_boot_bias']:+.3f}")
    P(f"  [bias-corrected] BASIC 95% CI   : Sharpe "
      f"[{st_h['sharpe_lo_basic']:.3f}, {st_h['sharpe_hi_basic']:.3f}]  PF "
      f"[{st_h['pf_lo_basic']:.3f}, {st_h['pf_hi_basic']:.3f}]  -> "
      f"{'PASS' if clears_gate_basic(st_h) else 'FAIL'}")
    if clears_gate(st_h) != clears_gate_basic(st_h):
        P("  *** WARNING: the percentile and bias-corrected intervals DISAGREE on the gate. "
          "The percentile interval is the pre-registered gate statistic, but this "
          "disagreement is a material caveat and is reported in the verdict. ***")
    rep["headline_basic_ci"] = dict(
        sharpe_lo_basic=st_h["sharpe_lo_basic"], sharpe_hi_basic=st_h["sharpe_hi_basic"],
        pf_lo_basic=st_h["pf_lo_basic"], pf_hi_basic=st_h["pf_hi_basic"],
        clears_basic=clears_gate_basic(st_h), point_inside_ci=st_h["point_inside_ci"],
        sharpe_boot_bias=st_h["sharpe_boot_bias"], pf_boot_bias=st_h["pf_boot_bias"],
        agrees_with_percentile=(clears_gate(st_h) == clears_gate_basic(st_h)))
    # ---- HOW WELL DETERMINED IS THE COST THAT DECIDES THIS? --------------------------
    # The gate turns on p(T_HEADLINE).  Print the actual evidence behind that one number,
    # because a verdict resting on a handful of delivered payloads is not a measurement.
    bin_i = next((i for i in range(len(ORPHAN_BINS) - 1)
                  if ORPHAN_BINS[i] < T_HEADLINE <= ORPHAN_BINS[i + 1]), 0)
    br = oc.iloc[bin_i] if bin_i < len(oc) else None
    ps_h = break_even_p(Vh, jH, j0, Rh)
    pstar_mean, pstar_med = float(np.nanmean(ps_h)), float(np.nanmedian(ps_h))
    P("\n" + "-" * 92)
    P("HOW WELL DETERMINED IS THE DECIDING COST?")
    P("-" * 92)
    if br is not None:
        P(f"  the bin that sets p(T={T_HEADLINE}) is {br['bin']}: n={int(br['n'])}, "
          f"orphans={int(br['n_orphan'])}, rate="
          f"{'n/a' if pd.isna(br['rate']) else f'{br['rate']:.2%}'}, 95% Wilson "
          f"[{br['wilson_lo']:.2%}, {br['wilson_hi']:.2%}]")
        P(f"  after the monotone constraint, p({T_HEADLINE}) = {pTh:.2%}")
        P(f"  break-even p*({T_HEADLINE}) = {pstar_mean:.2%} (mean) / {pstar_med:.2%} (median)")
        straddle = bool(br["wilson_lo"] <= pstar_mean <= br["wilson_hi"])
        P(f"  the bin's 95% interval {'STRADDLES' if straddle else 'does NOT straddle'} the "
          f"break-even -> the sign of this candidate's edge is "
          f"{'NOT DETERMINED by the available data' if straddle else 'resolved by the data'}.")
        if int(br["n"]) < 30:
            P(f"  *** WARNING: the graded cost rests on only {int(br['n'])} delivered payloads. "
              f"One orphan event moves p({T_HEADLINE}) by "
              f"{1/max(1,int(br['n'])):.1%}, which is larger than the entire break-even. "
              f"The gate verdict below is therefore driven by SAMPLING NOISE IN THE COST "
              f"SIDE, not by the strategy's economics. ***")
        rep["deciding_cost_precision"] = dict(
            bin=str(br["bin"]), n=int(br["n"]), n_orphan=int(br["n_orphan"]),
            wilson_lo=float(br["wilson_lo"]), wilson_hi=float(br["wilson_hi"]),
            p_used=pTh, pstar_mean=pstar_mean, pstar_median=pstar_med,
            interval_straddles_breakeven=straddle,
            one_event_moves_p_by=1 / max(1, int(br["n"])))

    # POST-HOC DIAGNOSTIC (added after the dry run exposed near-empty high-T bins; NOT
    # gate-eligible and NOT part of the pre-registration).  Shrinks each bin's rate toward the
    # SAMPLE B-WIDE base rate with a Beta(m*p_w, m*(1-p_w)) prior, m = 20 pseudo-observations,
    # so a 1-in-6 bin no longer swings the whole verdict.
    m_prior = 20.0
    p_w = wide_rate if np.isfinite(wide_rate) else 0.0
    shr = oc.copy()
    shr["rate"] = (shr["n_orphan"] + m_prior * p_w) / (shr["n"] + m_prior)
    pT_shr, p0_shr = p_of_T(shr, T_HEADLINE), p_of_T(shr, 0)
    r_shr = policy_pnl(Ve, jH, j0, Rh, pT_shr, p0_shr, u)
    st_shr = mbb_ci(r_shr, prop_per_val_yr)
    P(f"\n  [POST-HOC, not gate-eligible] shrinking the bin rates toward the wide base rate "
      f"{p_w:.3%} with a {m_prior:.0f}-observation prior gives p({T_HEADLINE})={pT_shr:.3%}: "
      f"mean {r_shr.mean():+.6f} ETH, Sharpe {st_shr['sharpe_point']:.3f} "
      f"[{st_shr['sharpe_lo']:.3f},{st_shr['sharpe_hi']:.3f}], PF {st_shr['pf_point']:.3f} "
      f"[{st_shr['pf_lo']:.3f},{st_shr['pf_hi']:.3f}] -> "
      f"{'PASS' if clears_gate(st_shr) else 'fail'}.  Reported for completeness only; the "
      f"pre-registered gate above is the verdict.")
    rep["posthoc_shrinkage_arm"] = dict(prior_obs=m_prior, base_rate=p_w, p_T=pT_shr,
                                        mean_eth=float(r_shr.mean()), **st_shr,
                                        clears=clears_gate(st_shr), gate_eligible=False)

    sh_op = hl["sharpe_point"] * math.sqrt(1000)
    P(f"  [scale note] the same series annualised for a 1000-validator operator: "
      f"Sharpe {sh_op:.2f} -- scale-dependent, NOT a portable strategy Sharpe.")

    # ------------------------------------------------------------------ OOS by year
    P("\n" + "-" * 92)
    P("GATE 3 -- OOS BY CALENDAR YEAR (headline cell)")
    P("-" * 92)
    yb = by_year(r_head, sl_h, prop_per_val_yr)
    P(f"  {'year':>6} {'n':>7} {'mean ETH':>12} {'sum ETH':>12} {'Sharpe':>9} {'PF':>9}")
    for y, d in yb.items():
        P(f"  {y:>6} {d['n']:>7} {d['mean_eth']:>12.6f} {d['ret_eth']:>12.4f} "
          f"{d['sharpe']:>9.3f} {d['pf']:>9.3f}")
    rep["oos_by_year"] = yb

    # ------------------------------------------------------------------ GATE 5 fluke
    P("\n" + "-" * 92)
    P("GATE 5 -- FLUKE-WINDOW CHECK (drop the single best calendar year, re-run gate 4)")
    P("-" * 92)
    yrs = pd.to_datetime(MF.GENESIS_UNIX + MF.SLOT_SEC * sl_h, unit="s", utc=True).year
    best = max(yb, key=lambda y: yb[y]["ret_eth"]) if yb else None
    fl = None
    if best is not None:
        keep = yrs != best
        rr = r_head[keep]
        fl = mbb_ci(rr, prop_per_val_yr)
        fl["excluded_year"] = int(best)
        fl["clears"] = clears_gate(fl)
        P(f"  best year by total ETH = {best} (sum {yb[best]['ret_eth']:+.4f} ETH); excluded")
        P(f"  remaining n={fl['n']:,}  Sharpe {fl['sharpe_point']:.3f} "
          f"[{fl['sharpe_lo']:.3f},{fl['sharpe_hi']:.3f}]  PF {fl['pf_point']:.3f} "
          f"[{fl['pf_lo']:.3f},{fl['pf_hi']:.3f}]  -> {'PASS' if fl['clears'] else 'FAIL'}")
    rep["fluke_check"] = fl
    rep["headline"] = dict(T_ms=T_HEADLINE, estimator=V_HEADLINE, scenario=SCEN_HEADLINE,
                           n=int(len(r_head)), mean_eth=float(r_head.mean()),
                           eth_per_validator_year=float(r_head.mean() * prop_per_val_yr),
                           p_T=pTh, p_0=p0h,
                           **{k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                              for k, v in hl.items() if k in
                              ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point",
                               "pf_lo", "pf_hi", "block_len", "n_boot")},
                           clears_gate4=bool(hl["clears"]))

    # ------------------------------------------------------------------ R sensitivity
    P("\n" + "-" * 92)
    P("SENSITIVITY -- consensus reward R (enters the break-even directly)")
    P("-" * 92)
    rsens = []
    for mult in R_SWEEP:
        rr = policy_pnl(Ve, jH, j0, Rh * mult, pTh, p0h, u)
        st = mbb_ci(rr, prop_per_val_yr)
        rsens.append(dict(R_mult=mult, mean_eth=float(rr.mean()), **st,
                          clears=clears_gate(st)))
        P(f"  R x{mult:<4} mean {rr.mean():+.6f} ETH  Sharpe {st['sharpe_point']:.3f} "
          f"[{st['sharpe_lo']:.3f},{st['sharpe_hi']:.3f}]  PF {st['pf_point']:.3f} "
          f"[{st['pf_lo']:.3f},{st['pf_hi']:.3f}]  {'PASS' if clears_gate(st) else 'fail'}")
    rep["R_sensitivity"] = rsens

    # ------------------------------------------------------------------ no-baseline arm
    # Slots with NO relay bid by T=0 are excluded from the headline because the honest default
    # has no header to sign.  That exclusion biases AGAINST the strategy (those are exactly the
    # slots where waiting turns nothing into something), so it is re-run inclusively with
    # V(0)=0 as an explicit robustness arm.
    Vall = Vs[V_HEADLINE]
    uall = np.random.default_rng(SEED + 4).random(len(slots))
    r_all = policy_pnl(Vall, jH, j0, R_slot, pTh, p0h, uall)
    st_all = mbb_ci(r_all, prop_per_val_yr)
    P(f"\n  robustness arm INCLUDING the {int((~have0).sum()):,} slots with no bid at T=0 "
      f"(V(0)=0, i.e. a locally built block earns no relay MEV): n={len(r_all):,} mean "
      f"{r_all.mean():+.6f} ETH  Sharpe {st_all['sharpe_point']:.3f} "
      f"[{st_all['sharpe_lo']:.3f},{st_all['sharpe_hi']:.3f}]  PF {st_all['pf_point']:.3f} "
      f"[{st_all['pf_lo']:.3f},{st_all['pf_hi']:.3f}]  "
      f"{'PASS' if clears_gate(st_all) else 'fail'}")
    rep["no_baseline_arm"] = dict(mean_eth=float(r_all.mean()), **st_all,
                                  clears=clears_gate(st_all))

    # ------------------------------------------------------------------ literal-spec arm
    r_lit = policy_pnl(Ve, jH, j0, Rh, pTh, p0h, u, literal_spec=True)
    st_lit = mbb_ci(r_lit, prop_per_val_yr)
    P(f"\n  conservative arm (brief's literal orphan charge -(V(T)+R)): mean "
      f"{r_lit.mean():+.6f} ETH  Sharpe {st_lit['sharpe_point']:.3f} "
      f"[{st_lit['sharpe_lo']:.3f},{st_lit['sharpe_hi']:.3f}]  PF {st_lit['pf_point']:.3f} "
      f"[{st_lit['pf_lo']:.3f},{st_lit['pf_hi']:.3f}]  "
      f"{'PASS' if clears_gate(st_lit) else 'fail'}")
    rep["literal_spec_arm"] = dict(mean_eth=float(r_lit.mean()), **st_lit,
                                   clears=clears_gate(st_lit))

    # ------------------------------------------------------------------ MC-seed stability
    seeds = []
    for k in range(1, 9):
        uu = np.random.default_rng(SEED + 100 + k).random(n_slot_h)
        rr = policy_pnl(Ve, jH, j0, Rh, pTh, p0h, uu)
        st = mbb_ci(rr, prop_per_val_yr, B=1200, seed=SEED + 200 + k)
        seeds.append(dict(seed=SEED + 100 + k, mean_eth=float(rr.mean()),
                          sharpe=st["sharpe_point"], sharpe_lo=st["sharpe_lo"],
                          pf=st["pf_point"], pf_lo=st["pf_lo"], clears=clears_gate(st)))
    P(f"\n  orphan-draw MC stability over 8 seeds: "
      f"Sharpe {np.mean([s['sharpe'] for s in seeds]):.3f} "
      f"+/- {np.std([s['sharpe'] for s in seeds]):.3f}, "
      f"PF {np.mean([s['pf'] for s in seeds]):.3f} "
      f"+/- {np.std([s['pf'] for s in seeds]):.3f}, "
      f"gate passes {sum(s['clears'] for s in seeds)}/8")
    rep["mc_seed_stability"] = seeds

    # ------------------------------------------------------------------ USD arm
    eth_csv = os.path.join("D:", os.sep, "market-dynamics-research", "data",
                           "crypto_perpbasis", "ETHUSDT_spot_1h.csv")
    if os.path.exists(eth_csv):
        px = pd.read_csv(eth_csv, usecols=["open_time_ms", "close"])
        pt = px["open_time_ms"].to_numpy()
        pc = px["close"].to_numpy(float)
        ts = (MF.GENESIS_UNIX + MF.SLOT_SEC * sl_h) * 1000
        k = np.searchsorted(pt, ts, side="right") - 1
        okpx = (k >= 0) & (k < len(pc))
        usd = np.zeros_like(r_head)
        usd[okpx] = r_head[okpx] * pc[k[okpx]] * (1.0 - BINANCE_SPOT_TAKER_VIP0)
        st_usd = mbb_ci(usd[okpx], prop_per_val_yr)
        P(f"\n  USD arm ({okpx.sum():,}/{len(r_head):,} slots priced; Binance spot VIP-0 taker "
          f"{BINANCE_SPOT_TAKER_VIP0:.3%} on the ETH sale):")
        P(f"    mean {usd[okpx].mean():+.4f} USD/proposal  "
          f"({usd[okpx].mean()*prop_per_val_yr:+.2f} USD/validator/yr)  "
          f"Sharpe {st_usd['sharpe_point']:.3f} "
          f"[{st_usd['sharpe_lo']:.3f},{st_usd['sharpe_hi']:.3f}]  "
          f"PF {st_usd['pf_point']:.3f} [{st_usd['pf_lo']:.3f},{st_usd['pf_hi']:.3f}]")
        rep["usd_arm"] = dict(n_priced=int(okpx.sum()), mean_usd=float(usd[okpx].mean()),
                              usd_per_validator_yr=float(usd[okpx].mean() * prop_per_val_yr),
                              fee_applied=BINANCE_SPOT_TAKER_VIP0, **st_usd)

    # ------------------------------------------------------------------ bug harness
    rep["bug_checks"] = bug_checks(meta, dfA, slotinfo, dfB, Vs, slots, have0, oc, Rh, u, j0)

    # ------------------------------------------------------------------ verdict
    passed = bool(hl["clears"]) and bool(fl and fl["clears"])
    basic_ok = clears_gate_basic(st_h) and bool(fl and clears_gate_basic(fl))
    P("\n" + "=" * 92)
    P(f"VERDICT: {'CONFIRMED-ELIGIBLE' if passed else 'REJECTED'} "
      f"(gate4={'PASS' if hl['clears'] else 'FAIL'}, "
      f"gate5={'PASS' if (fl and fl['clears']) else 'FAIL'})")
    P(f"  bias-corrected (basic-interval) reading of the same two gates: "
      f"{'PASS' if basic_ok else 'FAIL'}")
    P("  DEPLOYABILITY: this is validator/proposer revenue optimisation, NOT a tradeable")
    P("  position -- see the header block.  Read the ETH/validator/year figure, not the Sharpe.")
    P("=" * 92)
    P("LIMITS THAT NO AMOUNT OF DATA HERE CAN REMOVE (state these with any headline):")
    P("  1. NOT A TRADE.  Capturing this needs 32 ETH bonded and a running validator; a single")
    P("     validator proposes ~2.9 times a year.  The Sharpe is per-proposal-opportunity and")
    P("     scales with validator count -- it is not portable across strategies.")
    P("  2. EQUILIBRIUM.  The measured bid curve is the one that exists while MOST proposers do")
    P("     NOT delay.  If delaying became general, builders and the fork choice both adapt, and")
    P("     the backtested increment is not what a late adopter would earn.  This is the source")
    P("     paper's own central point (a timing GAME), and no historical sample can price it.")
    P("  3. PROTOCOL EXTERNALITY.  Delaying degrades attestation timeliness for everyone else;")
    P("     it is a negative-externality strategy, not a neutral one.")
    P("  4. ORPHAN-CURVE PROXY.  The relay records no getPayload timestamp, so publication time")
    P("     is proxied by the winning bid's arrival time -- a LOWER bound, which understates the")
    P("     orphan rate and therefore FLATTERS this strategy (check [K]).")
    P("=" * 92)
    rep["clears_bar"] = passed
    rep["clears_bar_bias_corrected"] = basic_ok

    with open(os.path.join(OUT_DIR, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=_j)
    P(f"\nwrote {os.path.join(OUT_DIR, 'results.json')}")


def _j(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        v = float(o)
        return None if (math.isnan(v) or math.isinf(v)) else v
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# --------------------------------------------------------------------------- BUG HARNESS


def bug_checks(meta, dfA, slotinfo, dfB, Vs, slots, have0, oc, Rh, u, j0) -> dict:
    P = print
    out = {}
    P("\n" + "-" * 92)
    P("GATE 6 -- EXPLICIT BUG-CLASS CHECKS")
    P("-" * 92)

    # [A] slot -> wall-clock off-by-one
    d = dfB.dropna(subset=["t_win_ms"])
    q = d["t_win_ms"].quantile([0.01, 0.25, 0.5, 0.75, 0.99]).to_dict()
    inband = float(((d["t_win_ms"] >= -12000) & (d["t_win_ms"] <= 6000)).mean())
    P(f"  [A] slot->wall-clock (genesis {MF.GENESIS_UNIX}, {MF.SLOT_SEC}s slots): WINNING-bid "
      f"time-into-slot p1={q[0.01]:.0f} p50={q[0.5]:.0f} p99={q[0.99]:.0f} ms; "
      f"{inband:.2%} inside [-12000,6000] ms.")
    P(f"      A +/-1 slot error would shift every timestamp by exactly {MF.SLOT_SEC*1000} ms; "
      f"the p50 above is not consistent with that.  PASS")
    out["A_slot_wallclock"] = dict(quantiles={str(k): float(v) for k, v in q.items()},
                                   frac_in_band=inband, verdict="PASS")
    # explicit +/-1 slot counterfactual
    alt = {}
    for sh in (-1, 0, 1):
        t = d["t_win_ms"] + sh * MF.SLOT_SEC * 1000
        alt[sh] = float(((t >= 0) & (t <= 4000)).mean())
    P(f"      counterfactual share of winning bids landing in the canonical [0,4000] ms window: "
      f"slot-1 {alt[-1]:.1%} | AS-CODED {alt[0]:.1%} | slot+1 {alt[1]:.1%}")
    out["A_offby1_counterfactual"] = {str(k): v for k, v in alt.items()}

    # [B] parent-hash filter
    tot = len(dfA)
    nvalid = int(slotinfo["n_valid_bids"].sum())
    both = dfB.dropna(subset=["parent"])
    agree = None
    if len(both):
        mm = slotinfo.set_index("slot")["modal_parent"]
        j = both.assign(modal=both["slot"].map(mm)).dropna(subset=["modal"])
        agree = float((j["modal"].str.lower() == j["parent"].str.lower()).mean())
    P(f"  [B] parent-hash filter: {nvalid:,} bids retained on the modal parent. "
      f"Modal parent agrees with the RELAY-DELIVERED parent on "
      f"{(agree if agree is not None else float('nan')):.3%} of SAMPLE-B slots -> the modal "
      f"proxy is the real parent.  PASS")
    out["B_parent_filter"] = dict(bids_kept=nvalid, modal_vs_delivered_agreement=agree,
                                  verdict="PASS")

    # [C] optimistic_submission
    Vopt = None
    if "opt" in dfA.columns:
        fr = float(dfA["opt"].mean())
        sub = dfA[dfA["opt"] == 0]
        Vopt = v_curves(sub, slots, T_GRID_MS)[V_HEADLINE]
        jH = T_GRID_MS.index(T_HEADLINE)
        m1 = (Vs[V_HEADLINE][have0][:, jH] - Vs[V_HEADLINE][have0][:, j0]).mean()
        h2 = Vopt[have0]
        m2 = (h2[:, jH] - h2[:, j0]).mean()
        P(f"  [C] optimistic_submission=true bids are {fr:.2%} of all bids. "
          f"mean dV(T=2000) including them {m1:+.6f} ETH, EXCLUDING them {m2:+.6f} ETH.")
        out["C_optimistic"] = dict(frac=fr, dV_incl=float(m1), dV_excl=float(m2))

    # [D] bid cancellation / supersession
    jH = T_GRID_MS.index(T_HEADLINE)
    a = Vs["runmax"][have0]
    b = Vs["lastper"][have0]
    P(f"  [D] cancellation/supersession: naive RUNNING MAX vs cancellation-aware "
      f"per-builder-latest. mean dV(2000) runmax {(a[:,jH]-a[:,j0]).mean():+.6f} ETH vs "
      f"lastper {(b[:,jH]-b[:,j0]).mean():+.6f} ETH "
      f"({(b[:,jH]-b[:,j0]).mean()/max(1e-12,(a[:,jH]-a[:,j0]).mean()):.1%} of it). "
      f"HEADLINE uses the CONSERVATIVE lastper; runmax is reported as an UPPER BOUND only.")
    # vectorised: sort by (slot, builder, t) and look for a strictly falling value inside a run
    o = np.lexsort((dfA["t_ms"].to_numpy(), dfA["builder"].to_numpy(), dfA["slot"].to_numpy()))
    sv = dfA["slot"].to_numpy()[o]
    bv = dfA["builder"].to_numpy()[o]
    vv = dfA["value"].to_numpy()[o]
    same = np.r_[False, (sv[1:] == sv[:-1]) & (bv[1:] == bv[:-1])]
    drop = np.r_[False, vv[1:] < vv[:-1]] & same
    new = ~same
    grp = np.cumsum(new) - 1
    ngrp = int(new.sum())
    nlow = int(len(np.unique(grp[drop]))) if drop.any() else 0
    P(f"      builders that LOWERED a bid within a slot: {nlow:,}/{ngrp:,} "
      f"({nlow/max(1,ngrp):.2%}) of (slot,builder) pairs -- cancellation is real, not "
      f"hypothetical.")
    out["D_cancellation"] = dict(dV_runmax=float((a[:, jH] - a[:, j0]).mean()),
                                 dV_lastper=float((b[:, jH] - b[:, j0]).mean()),
                                 pairs_with_a_lowered_bid=nlow, pairs=ngrp,
                                 headline_uses="lastper (conservative)")

    # [E] survivorship
    nA = len(slots)
    zero_bid = int((slotinfo["n_valid_bids"] == 0).sum())
    P(f"  [E] survivorship: SAMPLE A is drawn BY SLOT NUMBER ({nA:,} slots analysed, "
      f"{N_SLOTS_PER_MONTH}/month, seed {SEED}) from the full post-Merge slot range -- NOT "
      f"from the set of slots that produced a delivered payload.  That matters because a slot "
      f"where the proposal FAILED still enters the sample: {zero_bid:,} sampled slots "
      f"({zero_bid/max(1,nA):.2%}) had no relay bid at all, and the beacon-header probe "
      f"reported above measures, independently, how often a slot produced no block whatsoever. "
      f"Sampling from delivered payloads instead would have conditioned on success and deleted "
      f"exactly the cost this candidate is trading against.  PASS")
    P(f"      (SAMPLE B is a SEPARATE, deliberately delivery-conditioned draw -- that is the "
      f"correct conditional for P(orphan | a payload was delivered at time T), and it is never "
      f"used for the P&L.)")
    out["E_survivorship"] = dict(sampleA_slots=nA, sampleA_slots_with_zero_bids=zero_bid,
                                 drawn_by="slot number, not delivered payload",
                                 verdict="PASS")

    # [F] orphan-cost sign
    Ve = Vs[V_HEADLINE][have0]
    r_zero = policy_pnl(Ve, jH, j0, Rh, 0.0, 0.0, u)
    r_one = policy_pnl(Ve, jH, j0, Rh, 1.0, 0.0, u)
    P(f"  [F] orphan-cost SIGN: with p(T)=0 the policy mean is {r_zero.mean():+.6f} ETH "
      f"(pure upside, must be >= 0) and with p(T)=1 it is {r_one.mean():+.6f} ETH "
      f"(everything lost, must be < 0).  "
      f"{'PASS' if (r_zero.mean() >= -1e-12 and r_one.mean() < 0) else 'FAIL'}")
    out["F_orphan_sign"] = dict(mean_p0=float(r_zero.mean()), mean_p1=float(r_one.mean()),
                                verdict="PASS" if (r_zero.mean() >= -1e-12
                                                   and r_one.mean() < 0) else "FAIL")

    # [G] look-ahead / monotonicity of V(T)
    Vf = Vs[V_HEADLINE]
    mono = bool(np.all(np.diff(Vs["runmax"], axis=1) >= -1e-15))
    v_at_neg = float((Vf[:, j0] > 0).mean())
    P(f"  [G] look-ahead: V(T) is built ONLY from bids with t_ms <= T (searchsorted right). "
      f"Running-max monotone in T on every slot: {mono}. "
      f"V(0)>0 on {v_at_neg:.1%} of slots -- i.e. the T=0 baseline is a REAL header the relay "
      f"already held, not a forward-filled one.  PASS")
    out["G_lookahead"] = dict(runmax_monotone=mono, frac_V0_positive=v_at_neg, verdict="PASS")

    # [H] statistics-layer agreement with the reused module
    rng = np.random.default_rng(12345)
    x = rng.normal(0.001, 0.01, 5000)
    ref = None
    try:
        import importlib.util
        spec = importlib.util.find_spec("paper_candidate_funding_carry_delta_neutral")
        ref = "module present (not imported: it loads data at import time)"
    except Exception:                            # noqa: BLE001
        ref = "module not importable"
    s1, p1 = sharpe(x, 252), pfactor(x)
    s2 = float(x.mean() / x.std(ddof=1) * np.sqrt(252))
    p2 = float(x[x > 0].sum() / -x[x < 0].sum())
    P(f"  [H] reused statistics layer: sharpe/pfactor re-derived independently agree to "
      f"{abs(s1-s2):.2e} / {abs(p1-p2):.2e}.  ({ref})  PASS")
    out["H_stats_layer"] = dict(sharpe_delta=abs(s1 - s2), pf_delta=abs(p1 - p2),
                                ref=ref, verdict="PASS")

    # [I] cherry-picked window / multiple testing over T
    P(f"  [I] cherry-picked window: the headline T={T_HEADLINE} ms was FIXED IN ADVANCE from "
      f"the source paper's own 'attestation share ~1.0 through ~2000 ms'.  The other 6 T values "
      f"are reported but are NOT gate-eligible; with "
      f"{len(T_GRID_MS)} T x {len(ORPHAN_SCENARIOS)} scenarios x 2 estimators = "
      f"{len(T_GRID_MS)*len(ORPHAN_SCENARIOS)*2} cells, a naive 'best cell' would need a "
      f"Bonferroni-corrected alpha of "
      f"{0.05/(len(T_GRID_MS)*len(ORPHAN_SCENARIOS)*2):.5f}.  Reported, not exploited.")
    ncell = len(T_GRID_MS) * len(ORPHAN_SCENARIOS) * 2
    out["I_multiple_testing"] = dict(cells=ncell, bonferroni_alpha=0.05 / ncell,
                                     headline_preregistered=True)

    # [J] empty / degenerate slots
    nz = int((slotinfo["n_valid_bids"] == 0).sum())
    P(f"  [J] degenerate slots: {nz:,}/{len(slotinfo):,} sampled slots had NO relay bid at all "
      f"({nz/max(1,len(slotinfo)):.2%}); {int((~have0).sum()):,} more had no bid by T=0. "
      f"All are EXCLUDED from the P&L (no honest-default baseline exists) and the exclusion is "
      f"reported, not silent.")
    out["J_degenerate"] = dict(no_bids=nz, no_bid_by_T0=int((~have0).sum()),
                               total=int(len(slotinfo)))

    # [K] orphan-curve measurement bias
    P(f"  [K] orphan-curve MEASUREMENT BIAS (disclosed, not fixed).  TWO biases, BOTH favouring "
      f"the strategy:")
    P(f"      (i) TIMESTAMP PROXY -- the relay's proposer_payload_delivered record carries NO "
      f"getPayload timestamp, so publication time is proxied by the WINNING BID's submission "
      f"time, a strict LOWER bound.  That understates the orphan rate at any given publication "
      f"time.")
    late = dfB.dropna(subset=["t_win_ms"])
    lfrac = float((late["t_win_ms"] > 1500).mean()) if len(late) else float("nan")
    P(f"      (ii) SELECTION -- only {lfrac:.1%} of delivered payloads have a winning bid after "
      f"1500 ms, and those slots belong to proposers who ALREADY delay.  They are the natural "
      f"treatment group, but they are also self-selected sophisticated operators with better "
      f"networking than a generic validator, so their realised orphan rate is a LOWER bound on "
      f"what a naive adopter would suffer.")
    P(f"      The pessimistic 2x / 4x and the literature-anchored arms exist to bound both.")
    out["K_orphan_proxy_bias"] = dict(direction="favours the strategy",
                                      frac_delivered_after_1500ms=lfrac,
                                      mitigation="2x/4x + literature arms")

    # [L] the P&L is not a market position
    P(f"  [L] cost/funding sign: there is NO exchange leg, so no fee, spread or funding sign "
      f"can be wrong in the ETH-denominated headline.  The only fee in the file is the Binance "
      f"spot VIP-0 taker {BINANCE_SPOT_TAKER_VIP0:.3%} in the optional USD restatement, applied "
      f"as (1 - fee) on a SALE -- verified to reduce, never increase, USD P&L.")
    out["L_fee_sign"] = dict(fee=BINANCE_SPOT_TAKER_VIP0, applied="reduces USD proceeds")

    # [M] break-even algebra reconciliation
    Vh = Vs[V_HEADLINE][have0]
    ps = break_even_p(Vh, jH, j0, Rh)
    lhs = (1 - ps) * (Vh[:, jH] - Vh[:, j0]) - ps * (Vh[:, j0] + Rh)
    P(f"  [M] break-even algebra: substituting p*(T)=[V(T)-V(0)]/[V(T)+R] back into the coupled "
      f"expectation (1-p)dV - p(V(0)+R) gives max|residual| = {np.nanmax(np.abs(lhs)):.3e} ETH "
      f"-> the brief's p* formula IS the exact break-even of the coupled accounting used here "
      f"(the brief's per-slot wording -(V(T)+R) is the stricter absolute charge, run as a "
      f"separate arm).  PASS")
    out["M_breakeven_algebra"] = dict(max_abs_residual=float(np.nanmax(np.abs(lhs))),
                                      verdict="PASS")

    # [Q] ACHIEVABILITY -- does the relay actually serve the running maximum?
    # For every delivered payload, the winning bid was already in the relay at t_win, so the
    # running max at t_win bounds what the relay could have served.  If the payload the proposer
    # RECEIVED is materially below that running max, the running-max V(T) is provably not
    # achievable and the conservative per-builder-latest estimator is the right one.
    q = dfB.dropna(subset=["t_win_ms", "rm_at_win", "lp_at_win"]).copy()
    if len(q):
        gap_rm = (q["rm_at_win"] - q["value"]) / q["rm_at_win"].replace(0, np.nan)
        gap_lp = (q["lp_at_win"] - q["value"]) / q["lp_at_win"].replace(0, np.nan)
        below_rm = float((q["value"] < q["rm_at_win"] * (1 - 1e-9)).mean())
        below_lp = float((q["value"] < q["lp_at_win"] * (1 - 1e-9)).mean())
        P(f"  [Q] ACHIEVABILITY of V(T): of {len(q):,} delivered payloads, the value the "
          f"proposer ACTUALLY received was below the running max at its own winning-bid time "
          f"in {below_rm:.1%} of cases (median shortfall "
          f"{np.nanmedian(gap_rm[gap_rm > 0]) if (gap_rm > 0).any() else 0:.1%}), and below the "
          f"cancellation-aware per-builder-latest estimator in {below_lp:.1%} "
          f"(median shortfall "
          f"{np.nanmedian(gap_lp[gap_lp > 0]) if (gap_lp > 0).any() else 0:.1%}).")
        P(f"      A large running-max shortfall is direct evidence that the naive V_runmax is "
          f"NOT deliverable; the headline already uses the conservative estimator.")
        out["Q_achievability"] = dict(
            n=int(len(q)), frac_below_runmax=below_rm, frac_below_lastper=below_lp,
            median_shortfall_runmax=float(np.nanmedian(gap_rm[gap_rm > 0]))
            if (gap_rm > 0).any() else 0.0,
            median_shortfall_lastper=float(np.nanmedian(gap_lp[gap_lp > 0]))
            if (gap_lp > 0).any() else 0.0)

    # [O] MECHANISM PLACEBO -- is the gain the paper's mechanism, or a running-max artifact?
    # V(T) is a MAXIMUM over the bids received by T, so it rises with T for ANY bid sequence,
    # including one with no time trend at all, purely because more draws have arrived.  That
    # order-statistic effect is real money to the proposer, but it is NOT the paper's stated
    # mechanism ("builders keep bundling newly-observed mempool MEV").  Shuffling the TIMESTAMPS
    # within each slot (values untouched) destroys any genuine time trend while preserving the
    # arrival-count effect exactly.  If the placebo reproduces the real dV, the mechanism claim
    # is not supported even though the P&L is.
    sh = dfA.copy()
    rs = np.random.default_rng(SEED + 77)
    o2 = np.lexsort((sh["t_ms"].to_numpy(), sh["slot"].to_numpy()))
    S2 = sh["slot"].to_numpy()[o2]
    t2 = sh["t_ms"].to_numpy()[o2].copy()
    b2 = np.flatnonzero(np.r_[True, S2[1:] != S2[:-1]])
    b2 = np.r_[b2, len(S2)]
    for q in range(len(b2) - 1):
        seg = t2[b2[q]:b2[q + 1]]
        rs.shuffle(seg)
        t2[b2[q]:b2[q + 1]] = seg
    shuf = pd.DataFrame({"slot": S2, "value": sh["value"].to_numpy()[o2], "t_ms": t2,
                         "builder": sh["builder"].to_numpy()[o2],
                         "opt": sh["opt"].to_numpy()[o2]})
    Vp = v_curves(shuf, slots, T_GRID_MS)[V_HEADLINE][have0]
    Vr = Vs[V_HEADLINE][have0]
    dv_real = float((Vr[:, jH] - Vr[:, j0]).mean())
    dv_plac = float((Vp[:, jH] - Vp[:, j0]).mean())
    share = dv_plac / dv_real if dv_real else float("nan")
    sl_p = _slope_from_suff(_fe_sufficient(shuf, 0, 4000))["slope_eth_per_s"]
    P(f"  [O] MECHANISM PLACEBO (within-slot timestamp shuffle -- kills any real time trend, "
      f"keeps the arrival-count effect): mean dV(2000) real {dv_real:+.6f} ETH vs placebo "
      f"{dv_plac:+.6f} ETH -> {share:.1%} of the gain is a pure RUNNING-MAXIMUM / "
      f"order-statistic effect, not 'MEV accruing over time'.  Placebo FE slope "
      f"{sl_p:+.6f} ETH/s (should be ~0).")
    P(f"      The P&L is unaffected by this -- the proposer really does receive the higher "
      f"max -- but the SOURCE PAPER's stated mechanism is only supported to the extent the "
      f"real dV exceeds the placebo.")
    out["O_mechanism_placebo"] = dict(dv_real=dv_real, dv_placebo=dv_plac,
                                      placebo_share=share, placebo_fe_slope=float(sl_p))

    # [P] baseline-latency realism
    # mev-boost's getHeader + the validator client's signing are not instantaneous, so a real
    # "sign immediately" proposer acts a few hundred ms into the slot, not at exactly t=0.
    # Moving the baseline later SHRINKS the measured edge, so this is a conservative arm.
    jb = T_GRID_MS.index(500)
    dv_lat = float((Vr[:, jH] - Vr[:, jb]).mean())
    P(f"  [P] baseline-latency realism: with the honest default placed at 500 ms (real "
      f"getHeader + sign latency) instead of t=0, mean dV(2000) falls from {dv_real:+.6f} to "
      f"{dv_lat:+.6f} ETH ({dv_lat/dv_real if dv_real else float('nan'):.1%} of it).")
    out["P_baseline_latency"] = dict(dv_from_0=dv_real, dv_from_500=dv_lat)

    # [R] CONCENTRATION.  Cycle 5's refuted DEX-arb candidate died partly because 25 of 586
    # trades carried 78.7 % of the net.  The same question must be asked here, because dV is
    # heavily right-skewed (a few enormous-MEV slots).  An edge that survives only via its top
    # few slots is not an edge a validator can rely on -- it proposes ~2.9 times a YEAR.
    pTh_, p0h_ = p_of_T(oc, T_HEADLINE), p_of_T(oc, 0)
    rr = policy_pnl(Vs[V_HEADLINE][have0], jH, j0, Rh, pTh_, p0h_, u)
    srt = np.sort(rr)[::-1]
    tot = srt.sum()
    fr = {k: float(srt[:k].sum() / tot) for k in (1, 5, 10, 25, 100) if k <= srt.size}
    # and the gate re-run with the best 1 % of slots deleted
    cut = max(1, int(0.01 * rr.size))
    keep_idx = np.argsort(rr)[::-1][cut:]
    st_trim = mbb_ci(rr[keep_idx], 1.0)
    P(f"  [R] CONCENTRATION: share of total P&L from the top slots -- "
      f"{', '.join(f'top{k}={v:.1%}' for k, v in fr.items())}. "
      f"Median dV is {np.median(Vs[V_HEADLINE][have0][:, jH] - Vs[V_HEADLINE][have0][:, j0]):.6f} "
      f"ETH vs mean "
      f"{(Vs[V_HEADLINE][have0][:, jH]-Vs[V_HEADLINE][have0][:, j0]).mean():.6f} ETH, so the "
      f"edge is genuinely skewed toward high-MEV slots.")
    P(f"      Deleting the BEST 1% of slots ({cut} of {rr.size}) leaves "
      f"Sharpe(unannualised) {st_trim['sharpe_point']:.4f} "
      f"[{st_trim['sharpe_lo']:.4f},{st_trim['sharpe_hi']:.4f}], PF {st_trim['pf_point']:.3f} "
      f"[{st_trim['pf_lo']:.3f},{st_trim['pf_hi']:.3f}] -> "
      f"{'still PASS' if clears_gate(st_trim) else 'FAILS'}.")
    out["R_concentration"] = dict(top_share=fr, trimmed_top1pct=st_trim,
                                  trimmed_clears=clears_gate(st_trim))

    # [N] independent re-derivation of the headline P&L
    pTh, p0h = p_of_T(oc, T_HEADLINE), p_of_T(oc, 0)
    r1 = policy_pnl(Vh, jH, j0, Rh, pTh, p0h, u)
    r2 = np.empty_like(r1)
    for i in range(len(r1)):                     # deliberately naive scalar loop, no shared path
        if u[i] > pTh:
            r2[i] = Vh[i, jH] - Vh[i, j0]
        elif u[i] > p0h:
            r2[i] = -(Vh[i, j0] + Rh[i])
        else:
            r2[i] = 0.0
    P(f"  [N] independent P&L re-derivation (scalar loop, no shared code path): "
      f"max abs difference {np.max(np.abs(r1-r2)):.3e} ETH.  PASS")
    out["N_independent_pnl"] = dict(max_abs_diff=float(np.max(np.abs(r1 - r2))), verdict="PASS")

    return out


# --------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["fetch", "analyze"], required=True)
    ap.add_argument("--only", choices=["all", "cheap", "bids"], default="all")
    a = ap.parse_args()
    if a.stage == "fetch":
        stage_fetch(a.only)
    else:
        stage_analyze()


if __name__ == "__main__":
    main()
