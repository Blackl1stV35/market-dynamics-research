#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
=======================================================================================
CANDIDATE: Intraday Time-Series Momentum on a Volume Clock
=======================================================================================
Angle      : Crypto-specific momentum / trend-following (INTRADAY strand -- a separate
             literature strand from the multi-day trend candidate already run in this
             thread, paper_candidate_tsm_28d_5d_han_kang_ryu.py).
Source     : Shen, Urquhart & Wang (2022), "Bitcoin Intraday Time Series Momentum",
             Financial Review 57(2):319-344.  After Gao, Han, Li & Zhou (2018),
             "Market intraday momentum", JFE 129(2):394-414.
Mechanism  : A 24/7 market has no session open or close.  Substituting a VOLUME CLOCK
             for calendar time is claimed to recover an intraday session structure in
             which the return over the day's FIRST equal-volume interval predicts the
             return over its LAST equal-volume interval -- attributed to liquidity-
             provision dynamics (late-day inventory unwinding by liquidity providers)
             rather than to informed trading.

RULE AS IMPLEMENTED (pre-registered before any P&L in this file was computed)
---------------------------------------------------------------------------
  VOLUME CLOCK  Partition each UTC day into 48 equal-volume intervals.  Interval j spans
                the minutes over which cumulative traded volume crosses (j-1)/48 to
                j/48 of the day's volume.
  SIGNAL        r_first = return across interval 1 of day t.
                r_first > 0 -> LONG ; r_first < 0 -> SHORT ; r_first == 0 -> no trade.
  EXECUTION     Enter at the START of the FINAL interval of day t; close at day end
                (00:00 UTC).  Exactly one round trip per symbol per day, no overnight
                carry.  Funding is charged whenever an 8h settlement stamp falls inside
                the holding window -- it CAN, and this file asserts and handles it
                rather than assuming zero (see FUNDING AUDIT in the output).

=======================================================================================
THE CAUSALITY FIX -- resolved BEFORE any P&L was computed
=======================================================================================
A day's TOTAL volume is not known until the day ends, so bucket boundaries defined from
it are LOOK-AHEAD: on the paper's literal construction you cannot know, in real time,
that the bucket you are entering is the 48th and last one.  Three variants are therefore
built, and only the two CAUSAL ones are gate-eligible:

  CAUSAL-A  "flat trailing quantum"                     *** PRE-REGISTERED PRIMARY ***
      Q_t = (trailing 20-day MEDIAN of daily volume) / 48, computed from days t-20..t-1
      and therefore known at 00:00 UTC of day t.  Interval j ends at the first minute
      whose cumulative same-day volume reaches j*Q_t.  The final interval is entered
      when cumulative volume reaches 47*Q_t.  If that never happens by 23:59 the day is
      simply NOT TRADED -- that is the honest consequence of not knowing the day's
      volume in advance, not a filter.
      DISCLOSED PATHOLOGY (measured, reported, not hidden): because a flat quantum
      triggers only on days running ABOVE the trailing median, this variant trades
      roughly half the days and, on those days, crosses 47*Q hours before the day ends.
      It therefore does NOT preserve the paper's "last interval of the day" semantics on
      most days.  That is why CAUSAL-B exists.

  CAUSAL-B  "intraday volume-profile clock"             (second causal variant, gate-eligible)
      The standard causal VWAP-execution device: let phi_m = the trailing 20-day mean of
      the fraction of a day's volume completed by minute-of-day m (days t-20..t-1 only).
      In real time the day's total is forecast as Vhat_m = cum_m / phi_m, and interval j
      ends when cum_m >= (j/48)*Vhat_m  <=>  phi_m >= j/48.  Every boundary uses only
      information available at that minute.  This keeps ~98% of days AND preserves the
      paper's structure (median entry 23:19 UTC, ~40 min hold), so it is the fair test of
      the published mechanism.

  REFERENCE "same-day total"                            *** NOT GATE-ELIGIBLE ***
      The paper's literal construction, Q_t = (day t's OWN total volume)/48.  Reported
      only as a labelled upper-bound reference number.  It is look-ahead by construction
      and can NEVER be a headline here.

=======================================================================================
COST GEOMETRY -- the number to read first
=======================================================================================
This candidate was ranked THIRD in triage on cost geometry alone, and the ranking is
reported before any Sharpe: the median absolute return over the final 1/48 volume bucket
on BTC is ~14.5 bp.  Against a ~12.5 bp VIP-0 taker round trip the rule must capture
~86% of a typical final-interval move just to break even.  The output therefore leads
with GROSS bp per round trip vs the round-trip cost -- the same cost-to-edge headline the
already-run Order-Book Depth Imbalance candidate reported (its own: 1.52 bp gross vs
12.51 bp TYPICAL cost, 8.2x too expensive).

=======================================================================================
WHAT IS REUSED vs BUILT FRESH  (disclosure required by this thread's README)
=======================================================================================
REUSED, as DATA:
  * applications/problem7_statarb_perpbasis/results/cost_model.json -- the Roll (1984)
    effective half-spreads for BTCUSDT / ETHUSDT (built 2026-08-06, consumed here, NOT
    re-estimated).  Same numbers the orderbook-imbalance and cointegration candidates use.
  * data/crypto_perpbasis/<SYM>_funding.csv -- real Binance funding settlement history.
  * data/crypto_perpbasis/<SYM>_fundinginfo.json -- real 8h settlement interval + caps.
REUSED, as CODE PATTERN (re-implemented here, same algebra, day-unit instead of bar-unit):
  * block_bootstrap / by_year / drop_best_year / summarise / the COST_SCENARIOS +
    cost-to-edge reporting layout from paper_candidate_orderbook_depth_imbalance.py,
    which is the closest structural match in this directory (intraday, per-round-trip
    cost accounting, maker-floor arm).
  * the Roll (1984) half-spread estimator from problem7_statarb_perpbasis/cost_model.py
    -- the SAME estimator, but run on LOCAL 1m closes for the five low-cap symbols that
    cost_model.json has no entry for (disclosed as freshly measured, not frozen).
BUILT FRESH (nothing analogous exists anywhere in this repo):
  * the volume-clock partition and all three of its boundary variants;
  * the causal quantum / causal intraday volume profile;
  * the one-round-trip-per-day trade builder with its off-by-one guards;
  * the honest maker-fill arm (resting limit at the bid/ask, filled only on a touch);
  * the entire self-test suite below.
NOT reused, deliberately: problem7_statarb_*'s pb_engine / screen / matched_validation.
Those answer a different question (cointegration / perp-basis statistical power).  This
candidate is a single-leg directional intraday rule and shares no signal logic with them,
so nothing there is contradicted or silently re-derived.

=======================================================================================
RIGOR GATE (identical to the sibling FX project's; non-negotiable)
=======================================================================================
 1. Strictly causal.  Every fitted quantity (the quantum, the volume profile, the
    half-spreads) uses only data available at decision time -- enforced and TESTED, not
    asserted (self-tests T2a/T2b/T2c below actively try to break it).
 2. Full available real-data span, real costs, no cost-free headline.
 3. OOS by CALENDAR YEAR (2023, 2024, 2025, 2026-partial) -- the 3.67y BTC/ETH span
    supports years.  The five low-cap symbols span only 2024-08..2026-07 (2.0y) and are
    reported by year over their own shorter span, clearly marked.
 4. 95% moving-block bootstrap CI on annualised Sharpe AND profit factor.  CONFIRMED-
    eligible only if BOTH CIs exclude breakeven (PF low > 1.0 AND Sharpe low > 0).
 5. Fluke-window check: drop the single best calendar year, must still clear gate 4.
 6. Explicit bug-class checks (see BUG-CLASS AUDIT in the output).

Usage:  python paper_candidate_intraday_volume_clock_tsm_shen.py [--selftest-only]
                                                                 [--refresh-ticks]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA_BD = ROOT / "data" / "crypto_bookdepth"
DATA_LC = ROOT / "data" / "crypto_lowcap"
DATA_PB = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_volume_clock_tsm"
RES.mkdir(parents=True, exist_ok=True)
LOG_PATH = RES / "volume_clock_tsm_log.txt"

_LOG: list[str] = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# =====================================================================================
#                              PRE-REGISTRATION CONSTANTS
# =====================================================================================
N_BUCKETS = 48                  # the paper's partition; PRIMARY
N_BUCKETS_ROBUST = (24, 96)     # two disclosed robustness arms, nothing else swept
TRAIL_DAYS = 20                 # trailing window for the causal quantum / profile
MIN_TRAIL = TRAIL_DAYS          # first tradeable day index
MINS_PER_DAY = 1440
DAYS_PER_YEAR = 365
BOOT_B = 5000
BOOT_L_DAYS = 5                 # moving-block length in CALENDAR DAYS (primary)
BOOT_L_ALT = (2, 10)
SEED = 20260907
FUNDING_HOURS = 8               # asserted against <SYM>_fundinginfo.json at run time

PRIMARY_VARIANT = "CAUSAL_A"
GATE_SCENARIO = "TYPICAL"
GATE_ELIGIBLE_VARIANTS = ("CAUSAL_A", "CAUSAL_B")
NON_GRADEABLE_VARIANTS = ("REFERENCE",)
NON_GRADEABLE_SCENARIOS = ("MAKER_FLOOR", "ZERO_COST", "TAKER_TICK_FLOOR")

SYM_PRIMARY = ["BTCUSDT", "ETHUSDT"]                       # bookdepth perp 1m, full OHLC, 3.67y
SYM_LOWCAP = ["LINKUSDT", "NEARUSDT", "ARBUSDT", "XMRUSDT", "1000PEPEUSDT"]  # close-only, 2.0y

# =====================================================================================
#                                   COST MODEL
# =====================================================================================
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "usdm_futures_vip0_maker_taker": "0.0200% maker / 0.0500% taker",
    "usdm_futures_vip0_source": (
        "PRIMARY SOURCE CHECK RE-RUN TODAY (2026-09-07): https://www.binance.com/en/fee/futureFee "
        "was fetched and is STILL login-gated -- it renders 'No records found' plus 'Log in and "
        "see a full overview of your fee and transaction history', so the official table cannot "
        "be scraped anonymously. The VIP-0 USDT-M rates 0.0200% maker / 0.0500% taker are "
        "therefore taken from (a) this repo's problem7_statarb_perpbasis/cost_model.py constants, "
        "frozen 2026-08-06 against Binance's published schedule, and (b) re-confirmed today by "
        "independent secondary sources describing the current Binance USD-M schedule as maker "
        "starting at 0.0200% (falling to 0.0000% at VIP 9) and taker starting at 0.0500% "
        "(falling to 0.0170% at VIP 9). DISCLOSED as secondary-source confirmation of a frozen "
        "constant, NOT a direct scrape of the gated table."),
    "bnb_discount": "10% off USD-M futures fees when paying in BNB (same secondary check, 2026-09-07)",
    "halfspread_source_btc_eth": (
        "applications/problem7_statarb_perpbasis/results/cost_model.json -- Roll (1984) effective "
        "half-spread per leg per venue, measured on 1-minute klines from 14 days spanning "
        "2021-01..2023-03, floored at half a tick. Built 2026-08-06. CONSUMED HERE AS DATA, not "
        "re-estimated. BTCUSDT hs_perp = 12.54 bp, ETHUSDT hs_perp = 23.39 bp."),
    "halfspread_source_lowcap": (
        "cost_model.json has NO entry for LINK/NEAR/ARB/XMR/1000PEPE, so their half-spreads are "
        "measured FRESH in this file with the SAME Roll (1984) estimator "
        "(halfspread = sqrt(-cov(r_t, r_{t-1})) on 1m log returns), run on the LOCAL "
        "data/crypto_lowcap 1m closes over a pre-registered day grid (the 15th of every month in "
        "each symbol's own span), median across days, floored at half a tick / median price. Tick "
        "sizes fetched live from https://fapi.binance.com/fapi/v1/exchangeInfo on 2026-09-07."),
    "funding_source": (
        "data/crypto_perpbasis/<SYM>_funding.csv -- REAL Binance USD-M funding settlement history "
        "(every 8h stamp, actual realised rate). Used directly, never estimated. Settlement "
        "interval and rate caps asserted at run time against <SYM>_fundinginfo.json."),
    "note_single_leg": (
        "This candidate trades ONE leg (the USDT-M perp) directionally. No spot leg, no borrow. "
        "The position is intraday but CAN straddle a settlement stamp, so funding is charged "
        "whenever a stamp falls inside the holding window (audited in the output)."),
}
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020
FEE_PERP_MAKER_BNB = 0.00018

ASSUMED_NOTIONAL_USDT = 100_000

# entry_fee, entry_hs_mult (SIGNED: +1 = pay half-spread, -1 = earn it on a passive fill),
# exit_fee, exit_hs_mult, maker_fill (does the entry require a resting limit to be touched?)
COST_SCENARIOS = {
    "OPTIMISTIC": dict(fee_in=FEE_PERP_TAKER_BNB, hs_in=+0.5, fee_out=FEE_PERP_TAKER_BNB,
                       hs_out=+0.5, maker_fill=False,
                       note="VIP-0 USD-M taker with the 10% BNB discount (0.045%) on BOTH legs, "
                            "and HALF the measured Roll half-spread -- Roll on 1m bars is an "
                            "UPPER bound on the quoted spread, so 0.5x brackets its overstatement."),
    "TYPICAL": dict(fee_in=FEE_PERP_TAKER, hs_in=+1.0, fee_out=FEE_PERP_TAKER,
                    hs_out=+1.0, maker_fill=False,
                    note="VIP-0 USD-M taker 0.050% on both legs + the full measured Roll "
                         "half-spread on both legs. PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee_in=FEE_PERP_TAKER, hs_in=+2.0, fee_out=FEE_PERP_TAKER,
                        hs_out=+2.0, maker_fill=False,
                        note="VIP-0 USD-M taker 0.050% + 2x Roll half-spread on both legs, "
                             "standing in for market impact at 100k USDT per side."),
    "MAKER_FILL": dict(fee_in=FEE_PERP_MAKER, hs_in=-1.0, fee_out=FEE_PERP_TAKER,
                       hs_out=+1.0, maker_fill=True,
                       note="PRE-REGISTERED MAKER-FILL ARM. Entry is a resting limit at the "
                            "bid (long) / ask (short), i.e. one half-spread BETTER than the "
                            "interval-start price, and it is filled ONLY if a later bar's "
                            "low/high inside the same day actually touches it -- otherwise the "
                            "day is not traded at all. That fill rule carries the arm's own "
                            "adverse selection: you only get the longs where price first dipped. "
                            "Exit must still be a taker market order (you have to be flat at "
                            "00:00 UTC). REMAINING OPTIMISM, DISCLOSED: a last-trade print at "
                            "your limit price does not guarantee a fill -- queue priority is "
                            "assumed. Requires high/low, so BTC/ETH only."),
    "TAKER_TICK_FLOOR": dict(fee_in=FEE_PERP_TAKER_BNB, hs_in=+1.0, fee_out=FEE_PERP_TAKER_BNB,
                             hs_out=+1.0, maker_fill=False, use_tick_hs=True,
                             note="ADVERSARIAL COST CHECK, added after the first real run to "
                                  "answer the obvious objection 'you killed it with an inflated "
                                  "spread'. The frozen Roll half-spread for BTCUSDT is 12.54 bp, "
                                  "but BTC perp's tick is 0.1 on a ~78k price -- a ONE-TICK "
                                  "quoted spread is ~0.013 bp, three orders of magnitude smaller. "
                                  "Roll on 1m bars is an upper bound contaminated by transient "
                                  "impact, and it is measurably inconsistent here (it makes BTC/ETH "
                                  "look 4-10x WIDER than freshly-measured LINK/NEAR/ARB/XMR/PEPE, "
                                  "which is backwards). This arm therefore replaces the Roll "
                                  "half-spread with the HALF-TICK floor, leaving essentially only "
                                  "the BNB-discounted taker fee (~9 bp round trip). If the rule "
                                  "still fails here, the verdict does not depend on the spread "
                                  "assumption at all."),
    "MAKER_FLOOR": dict(fee_in=FEE_PERP_MAKER_BNB, hs_in=0.0, fee_out=FEE_PERP_MAKER_BNB,
                        hs_out=0.0, maker_fill=False,
                        note="NOT GATE-ELIGIBLE. Maker fee with BNB discount on BOTH legs and "
                             "zero spread paid, with the taker arm's fills. Physically "
                             "impossible (the exit is time-forced) -- reported ONLY as an "
                             "absolute cost FLOOR to bound how much of the loss is cost."),
    "ZERO_COST": dict(fee_in=0.0, hs_in=0.0, fee_out=0.0, hs_out=0.0, maker_fill=False,
                      note="DIAGNOSTIC ONLY, NEVER a headline: zero transaction cost (real "
                           "funding is still charged). Its only purpose is to separate 'there "
                           "is a raw edge that costs eat' from 'there is no raw edge at all'."),
}

# Binance USD-M PRICE_FILTER tickSize, fetched live 2026-09-07 from fapi/v1/exchangeInfo.
TICK_PERP = {"BTCUSDT": 0.1, "ETHUSDT": 0.01, "LINKUSDT": 0.001, "XMRUSDT": 0.01,
             "NEARUSDT": 0.001, "ARBUSDT": 1e-05, "1000PEPEUSDT": 1e-07}
TICK_FETCH_UTC = "2026-09-07"


# =====================================================================================
#                                    DATA LOADING
# =====================================================================================
def load_symbol(sym: str) -> dict:
    """Load 1m bars, reshaped to (D, 1440) UTC days.

    The bookdepth perp files (BTC/ETH) carry full OHLC + taker_buy + count over
    2023-01-01..2026-08-31.  The low-cap files carry close/volume/taker_buy only, over
    2024-08-01..2026-07-31 -- so for them open/high/low are the close (a CLOSE-ONLY
    PROXY, disclosed, and it disables the MAKER_FILL arm for those symbols).
    """
    p = DATA_BD / f"{sym}_perp_1m.npz"
    full_ohlc = p.exists()
    if not full_ohlc:
        p = DATA_LC / f"{sym}_1m.npz"
    z = np.load(p)
    d = {k: z[k].astype(np.float64) if k != "open_ms" else z[k].astype(np.int64)
         for k in z.keys()}
    if not full_ohlc:
        d["open"] = d["close"].copy()
        d["high"] = d["close"].copy()
        d["low"] = d["close"].copy()

    om = d["open_ms"]
    # --- BUG-CLASS: UTC DAY BOUNDARY.  Verified, not assumed.
    step = np.unique(np.diff(om))
    assert step.size == 1 and step[0] == 60_000, f"{sym}: 1m grid has gaps {step[:5]}"
    assert om[0] % 86_400_000 == 0, f"{sym}: series does not start at 00:00 UTC"
    assert om.size % MINS_PER_DAY == 0, f"{sym}: {om.size} minutes is not a whole number of days"
    D = om.size // MINS_PER_DAY

    out = {"sym": sym, "D": D, "full_ohlc": full_ohlc, "src": str(p.relative_to(ROOT))}
    for k in ("open_ms", "open", "high", "low", "close", "volume", "taker_buy"):
        if k in d:
            out[k.upper() if k != "open_ms" else "OM"] = d[k].reshape(D, MINS_PER_DAY)
    out["OM"] = om.reshape(D, MINS_PER_DAY)
    assert np.all(out["OM"][:, 0] % 86_400_000 == 0)
    assert np.all(out["OM"][:, -1] % 86_400_000 == (MINS_PER_DAY - 1) * 60_000)
    out["day_ms"] = out["OM"][:, 0]
    ts = pd.to_datetime(out["day_ms"], unit="ms", utc=True)
    out["year"] = ts.year.to_numpy()
    out["date"] = ts.strftime("%Y-%m-%d").to_numpy()
    return out


def load_funding(sym: str) -> tuple[np.ndarray, np.ndarray, dict]:
    """Real settlement stamps + realised rates.  Returns (ms, rate, info)."""
    f = DATA_PB / f"{sym}_funding.csv"
    if not f.exists():
        return np.zeros(0, np.int64), np.zeros(0), {"missing": True}
    df = pd.read_csv(f)
    info_p = DATA_PB / f"{sym}_fundinginfo.json"
    info = json.loads(info_p.read_text()) if info_p.exists() else {}
    if info.get("fundingIntervalHours"):
        assert int(info["fundingIntervalHours"]) == FUNDING_HOURS, \
            f"{sym}: settlement interval is {info['fundingIntervalHours']}h, not {FUNDING_HOURS}h"
    ms = df["funding_time_ms"].to_numpy(np.int64)
    rt = df["funding_rate"].to_numpy(np.float64)
    # BUG FOUND ON THE FIRST REAL RUN, FIXED HERE: Binance stamps settlements a few
    # MILLISECONDS after the nominal instant (00:00:00.009, 16:00:00.001, ...), and some
    # older rows land exactly on it.  The first version compared those raw stamps against
    # an exit time of exactly 00:00:00.000, so the disclosed worst-case arm (which is
    # supposed to charge the closing stamp) silently caught only 861 of 1318 closing
    # stamps -- i.e. it was NOT the upper bound it claimed to be, purely because of
    # millisecond jitter.  Settlements are nominally on the round minute, so stamps are
    # floored to the minute here.  This makes [entry, exit) exclude EVERY closing stamp
    # and (entry, exit] include EVERY one of them, which is what both arms mean.
    ms = (ms // 60_000) * 60_000
    o = np.argsort(ms)
    return ms[o], rt[o], info


def roll_halfspread_local(close_day: np.ndarray) -> float:
    """Roll (1984) on ONE day of 1m closes.  Same estimator as
    problem7_statarb_perpbasis/cost_model.py::roll_halfspread, re-run on local data."""
    cl = close_day[np.isfinite(close_day) & (close_day > 0)]
    if cl.size < 100:
        return np.nan
    r = np.diff(np.log(cl))
    cv = float(np.mean((r[1:] - r.mean()) * (r[:-1] - r.mean())))
    return float(np.sqrt(-cv)) if cv < 0 else np.nan


def halfspread_for(sym: str, d: dict, frozen: dict) -> tuple[float, str]:
    per = frozen.get("per_symbol", {})
    if sym in per and np.isfinite(per[sym].get("hs_perp_used", np.nan)):
        return float(per[sym]["hs_perp_used"]), "FROZEN cost_model.json (2026-08-06), consumed as data"
    # PRE-REGISTERED day grid: the 15th of every month inside the symbol's own span.
    dates = d["date"]
    idx = [i for i, s in enumerate(dates) if s.endswith("-15")]
    vals = [roll_halfspread_local(d["CLOSE"][i]) for i in idx]
    vals = [v for v in vals if np.isfinite(v)]
    med_price = float(np.median(d["CLOSE"]))
    floor = 0.5 * TICK_PERP[sym] / med_price
    hs = float(np.nanmax([np.median(vals) if vals else np.nan, floor]))
    return hs, (f"FRESH Roll(1984) on local 1m closes, {len(vals)} month-15 days, "
                f"median {np.median(vals)*1e4:.2f}bp, half-tick floor {floor*1e4:.2f}bp")


# =====================================================================================
#                              THE VOLUME CLOCK
# =====================================================================================
def _first_ge(cum: np.ndarray, thr) -> np.ndarray:
    """First column index m with cum[d, m] >= thr[d]; -1 where it never happens.

    cum is the WITHIN-DAY cumulative volume through the END of minute m, so index m is
    only knowable once minute m has closed -- that is the whole basis of the causality
    argument below.
    """
    hit = cum >= (thr[:, None] if np.ndim(thr) else thr)
    any_ = hit.any(1)
    return np.where(any_, hit.argmax(1), -1)


def volume_clock(d: dict, variant: str, nb: int = N_BUCKETS,
                 notional: bool = False) -> dict:
    """Bucket-1-end and final-interval-start minute indices, per day.

    Returns e1 (last minute of interval 1) and kE (last minute BEFORE the final
    interval, i.e. the minute at whose CLOSE the (nb-1)/nb threshold is first observed
    to be crossed).  Entry is therefore at the OPEN of minute kE+1 -- which is the price
    at the exact instant the crossing becomes observable, not a bar later and not a bar
    earlier.
    """
    VOL = d["VOLUME"] * (d["CLOSE"] if notional else 1.0)
    D = d["D"]
    cum = np.cumsum(VOL, axis=1)
    tot = cum[:, -1]

    if variant == "REFERENCE":
        # LOOK-AHEAD BY CONSTRUCTION -- the day's own total.
        q = tot / nb
        e1 = _first_ge(cum, q * 1.0)
        kE = _first_ge(cum, q * (nb - 1.0))
        eligible = np.ones(D, bool)
    elif variant == "CAUSAL_A":
        # trailing-20-day MEDIAN of daily total volume, shifted by one day.
        med = pd.Series(tot).rolling(TRAIL_DAYS).median().shift(1).to_numpy()
        q = med / nb
        eligible = np.isfinite(q)
        qq = np.where(eligible, q, np.inf)
        e1 = _first_ge(cum, qq * 1.0)
        kE = _first_ge(cum, qq * (nb - 1.0))
    elif variant == "CAUSAL_B":
        # trailing-20-day MEAN intraday volume profile, shifted by one day.
        frac = cum / np.maximum(tot[:, None], 1e-300)
        prof = pd.DataFrame(frac).rolling(TRAIL_DAYS).mean().shift(1).to_numpy()
        eligible = np.isfinite(prof[:, -1])
        prof = np.where(np.isfinite(prof), prof, -np.inf)  # ineligible days never cross
        e1 = _first_ge(prof, np.full(D, 1.0 / nb))
        kE = _first_ge(prof, np.full(D, (nb - 1.0) / nb))
    else:
        raise ValueError(variant)
    return dict(e1=e1, kE=kE, eligible=eligible, tot=tot, cum=cum, variant=variant, nb=nb)


def build_trades(d: dict, vc: dict) -> dict:
    """One round trip per day.  All off-by-one guards live here.

    signal window  : [ open of minute 0        ..  close of minute e1  ]
    holding window : [ open of minute kE+1     ..  close of minute 1439]
    The two are DISJOINT iff e1 <= kE, which is enforced (not assumed) below; a day where
    the 1/nb and (nb-1)/nb thresholds fall in the SAME minute is dropped, because there
    the signal would not be observable before the entry.
    """
    D = d["D"]
    e1, kE = vc["e1"], vc["kE"]
    ar = np.arange(D)

    ok = vc["eligible"] & (e1 >= 0) & (kE >= 0)
    ok &= (e1 <= kE)                       # signal must complete no later than the trigger
    ok &= (kE + 1 <= MINS_PER_DAY - 1)     # need >= 1 minute of holding inside the day
    # index-safe views
    e1c = np.clip(e1, 0, MINS_PER_DAY - 1)
    kEc = np.clip(kE, 0, MINS_PER_DAY - 2)

    p_day_open = d["OPEN"][:, 0]                       # price at 00:00:00 UTC
    p_e1 = d["CLOSE"][ar, e1c]                         # price at the end of interval 1
    r_first = p_e1 / p_day_open - 1.0

    entry_idx = kEc + 1
    p_in = d["OPEN"][ar, entry_idx]                    # price the instant the trigger is seen
    p_out = d["CLOSE"][:, -1]                          # price at 24:00:00 UTC
    r_hold = p_out / p_in - 1.0

    side = np.sign(r_first)
    ok &= np.isfinite(r_first) & np.isfinite(r_hold) & (side != 0)
    ok &= np.isfinite(p_in) & (p_in > 0) & np.isfinite(p_out) & (p_out > 0)

    # STRICT DISJOINTNESS ASSERTION on the accepted set (bug-class: double counting the
    # final partial minute in both the signal and the holding window).
    assert np.all(e1[ok] <= kE[ok])
    assert np.all(entry_idx[ok] > e1[ok])

    t_entry_ms = d["OM"][ar, entry_idx]
    t_exit_ms = d["OM"][:, -1] + 60_000                # 00:00:00 UTC of day t+1

    return dict(ok=ok, side=side, r_first=r_first, r_hold=r_hold, p_in=p_in, p_out=p_out,
                entry_idx=entry_idx, e1=e1, kE=kE, t_entry_ms=t_entry_ms,
                t_exit_ms=t_exit_ms, hold_min=(MINS_PER_DAY - entry_idx))


def funding_charge(tr: dict, fms: np.ndarray, frt: np.ndarray,
                   include_closing_stamp: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Total funding RATE accrued over each day's holding window, and the stamp count.

    Convention: a POSITIVE funding rate means LONGS PAY SHORTS.  The P&L cost of holding
    side s across a stamp of rate f is therefore  + s * f  (subtracted from gross).
    Window is [t_entry, t_exit) by default -- the exit at exactly 00:00 UTC is treated as
    flat AT the stamp.  include_closing_stamp=True switches to (t_entry, t_exit] i.e. the
    worst case where the close is deemed to sit on the wrong side of the settlement.
    """
    n = tr["ok"].size
    tot = np.zeros(n)
    cnt = np.zeros(n, np.int64)
    if fms.size == 0:
        return tot, cnt
    cs = np.concatenate([[0.0], np.cumsum(frt)])
    if include_closing_stamp:
        lo = np.searchsorted(fms, tr["t_entry_ms"], side="right")
        hi = np.searchsorted(fms, tr["t_exit_ms"], side="right")
    else:
        lo = np.searchsorted(fms, tr["t_entry_ms"], side="left")
        hi = np.searchsorted(fms, tr["t_exit_ms"], side="left")
    hi = np.maximum(hi, lo)
    tot = cs[hi] - cs[lo]
    cnt = (hi - lo).astype(np.int64)
    return tot, cnt


# =====================================================================================
#                                    P&L ENGINE
# =====================================================================================
def run_arm(d: dict, tr: dict, hs: float, scenario: str, fund_rate: np.ndarray,
            reverse: bool = False, hs_tick: float | None = None) -> dict:
    """Net per-day return for one cost scenario.

    net_t = side * (p_out/p_fill - 1)
            - (fee_in + hs_in*hs) - (fee_out + hs_out*hs)
            - side * (sum of funding rates over the holding window)

    hs_in is SIGNED: +1 pays the half-spread (taker lift), -1 EARNS it (a passive fill at
    the bid).  The maker arm additionally requires the resting limit to be touched.
    """
    sc = COST_SCENARIOS[scenario]
    if sc.get("use_tick_hs"):
        hs = hs_tick if hs_tick is not None else 0.0
    side = tr["side"] * (-1.0 if reverse else 1.0)
    ok = tr["ok"].copy()

    p_fill = tr["p_in"].copy()
    if sc["maker_fill"]:
        if not d["full_ohlc"]:
            return None                      # no high/low -> arm is not runnable, disclosed
        # Resting limit one half-spread BETTER than the interval-start price.
        limit = tr["p_in"] * (1.0 - side * hs)
        D, ar = d["D"], np.arange(d["D"])
        m = np.arange(MINS_PER_DAY)[None, :]
        window = m >= tr["entry_idx"][:, None]          # from the entry minute to day end
        touch_long = (d["LOW"] <= limit[:, None]) & window
        touch_short = (d["HIGH"] >= limit[:, None]) & window
        touched = np.where(side[:, None] > 0, touch_long, touch_short)
        # need at least one minute of holding AFTER the fill minute -> fill minute <= 1438
        first = np.where(touched.any(1), touched.argmax(1), MINS_PER_DAY)
        ok = ok & (first <= MINS_PER_DAY - 2)
        p_fill = np.where(ok, limit, tr["p_in"])
        filled = ok.copy()
    else:
        filled = ok.copy()

    k_in = sc["fee_in"] + sc["hs_in"] * hs
    k_out = sc["fee_out"] + sc["hs_out"] * hs
    gross = np.where(ok, side * (tr["p_out"] / np.where(p_fill > 0, p_fill, 1.0) - 1.0), 0.0)
    fcost = np.where(ok, side * fund_rate, 0.0)
    tcost = np.where(ok, k_in + k_out, 0.0)
    net = gross - tcost - fcost
    return dict(net=net, gross=gross, tcost=tcost, fcost=fcost, ok=ok, filled=filled,
                k_rt=k_in + k_out, side=side, p_fill=p_fill)


def aggregate(d: dict, res: dict) -> dict:
    """One row per CALENDAR DAY over the symbol's whole span.

    Flat days are kept as zero-return days: capital is committed every day, so the
    annualised Sharpe must be computed on the full calendar, not only on trade days.
    That is the conservative choice (it scales Sharpe by ~sqrt(trade-day fraction)) and
    it is stated rather than buried.
    """
    net = res["net"]
    n = np.ones_like(net)
    s = net
    q = net * net
    trn = res["ok"].astype(float)
    pos = np.where(res["ok"] & (net > 0), net, 0.0)
    neg = np.where(res["ok"] & (net < 0), -net, 0.0)
    return dict(n=n, s=s, q=q, pos=pos, neg=neg, ntr=trn, yr=d["year"].copy(),
                ud=d["day_ms"].copy())


def sharpe_pf(a, idx=None):
    sel = (lambda v: v if idx is None else v[idx])
    n, s, q = sel(a["n"]), sel(a["s"]), sel(a["q"])
    p, g = sel(a["pos"]), sel(a["neg"])
    N = n.sum()
    if N <= 1:
        return np.nan, np.nan, np.nan
    m = s.sum() / N
    v = q.sum() / N - m * m
    sh = m / np.sqrt(v) * np.sqrt(DAYS_PER_YEAR) if v > 0 else np.nan
    P, G = p.sum(), g.sum()
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return float(sh), float(pf), float(m * DAYS_PER_YEAR)


def block_bootstrap(a, L=BOOT_L_DAYS, B=BOOT_B, seed=SEED):
    """Moving-block bootstrap over CALENDAR DAYS.  Same algebra as the orderbook
    candidate's block_bootstrap, with the bar unit replaced by the day unit."""
    W = a["n"].size
    if W < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(W / L))
    out_sh = np.empty(B)
    out_pf = np.empty(B)
    off = np.arange(L)
    CH = 250
    for i0 in range(0, B, CH):
        b = min(CH, B - i0)
        starts = rng.integers(0, W - L + 1, size=(b, nb))
        idx = (starts[:, :, None] + off[None, None, :]).reshape(b, -1)[:, :W]
        n, s, q = a["n"][idx], a["s"][idx], a["q"][idx]
        p, g = a["pos"][idx], a["neg"][idx]
        N = n.sum(1)
        m = s.sum(1) / N
        v = q.sum(1) / N - m * m
        with np.errstate(invalid="ignore", divide="ignore"):
            out_sh[i0:i0 + b] = m / np.sqrt(v) * np.sqrt(DAYS_PER_YEAR)
            out_pf[i0:i0 + b] = p.sum(1) / g.sum(1)
    sh = out_sh[np.isfinite(out_sh)]
    pf = out_pf[np.isfinite(out_pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def by_year(a):
    out = {}
    for y in sorted(set(a["yr"].tolist())):
        i = np.flatnonzero(a["yr"] == y)
        sh, pf, ann = sharpe_pf(a, i)
        out[int(y)] = dict(days=int(i.size), trades=int(a["ntr"][i].sum()),
                           pnl=float(a["s"][i].sum()), sharpe=sh, pf=pf, ann_return=ann)
    return out


def summarise(a, label, L=BOOT_L_DAYS, quiet=False, extra=None, gradeable=True):
    sh, pf, ann = sharpe_pf(a)
    sl, shh, pl, ph = block_bootstrap(a, L)
    gp = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
    out = dict(label=label, days=int(a["n"].size), trades=int(a["ntr"].sum()),
               total_pnl=float(a["s"].sum()), sharpe=sh, sharpe_ci=[sl, shh],
               pf=pf, pf_ci=[pl, ph], ann_return=ann, by_year=by_year(a),
               gate_pass=gp, gradeable=bool(gradeable))
    if extra:
        out.update(extra)
    if not quiet:
        tag = "PASS" if gp else "FAIL"
        if not gradeable:
            tag += "*"
        log(f"  {label:56s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  "
            f"PF {pf:6.4f} CI[{pl:6.4f},{ph:6.4f}]  trades {int(a['ntr'].sum()):5d}  "
            f"annR {ann*100:+8.2f}%  gate={tag}")
    return out


def drop_best_year(a):
    yrs = sorted(set(a["yr"].tolist()))
    best, bestpnl = None, -np.inf
    for y in yrs:
        i = a["yr"] == y
        v = a["s"][i].sum()
        if v > bestpnl:
            best, bestpnl = y, v
    keep = np.flatnonzero(a["yr"] != best)
    b = {k: (v[keep] if isinstance(v, np.ndarray) and v.size == a["n"].size else v)
         for k, v in a.items()}
    return int(best), float(bestpnl), b


# =====================================================================================
#                             SELF-TEST / BUG-CLASS SUITE
# =====================================================================================
def _synth_day_grid(D=200, seed=0, drift=0.0, vol=0.0008, vol_shape="flat"):
    """Synthetic (D,1440) OHLC + volume with a known structure, for known-answer tests."""
    rng = np.random.default_rng(seed)
    n = D * MINS_PER_DAY
    r = rng.normal(drift, vol, n)
    px = 100.0 * np.exp(np.cumsum(r))
    close = px.reshape(D, MINS_PER_DAY)
    op = np.concatenate([[100.0], px[:-1]]).reshape(D, MINS_PER_DAY)
    hi = np.maximum(op, close) * 1.0002
    lo = np.minimum(op, close) * 0.9998
    if vol_shape == "flat":
        v = np.ones((D, MINS_PER_DAY))
    else:                                   # U-shape, like a real intraday profile
        m = np.arange(MINS_PER_DAY)
        prof = 1.0 + 1.5 * np.exp(-m / 120.0) + 1.5 * np.exp(-(MINS_PER_DAY - m) / 120.0)
        v = np.tile(prof, (D, 1))
    v = v * rng.uniform(0.7, 1.4, (D, 1))
    om = (np.arange(n, dtype=np.int64) * 60_000 + 1_672_531_200_000).reshape(D, MINS_PER_DAY)
    d = dict(sym="SYNTH", D=D, full_ohlc=True, src="synthetic",
             OM=om, OPEN=op, HIGH=hi, LOW=lo, CLOSE=close, VOLUME=v,
             TAKER_BUY=v * 0.5, day_ms=om[:, 0])
    ts = pd.to_datetime(om[:, 0], unit="ms", utc=True)
    d["year"] = ts.year.to_numpy()
    d["date"] = ts.strftime("%Y-%m-%d").to_numpy()
    return d


def selftest() -> list[str]:
    out = []

    def chk(name, cond, detail=""):
        s = f"    [{'OK ' if cond else 'FAIL'}] {name}" + (f"  {detail}" if detail else "")
        log(s)
        out.append(s)
        assert cond, name

    log("\n" + "=" * 100)
    log("SELF-TEST / BUG-CLASS SUITE  (runs before any real P&L)")
    log("=" * 100)

    # ---------------------------------------------------------------- T1 partition
    d = _synth_day_grid(D=60, seed=1, vol_shape="flat")
    vc = volume_clock(d, "REFERENCE")
    # flat volume -> interval j ends at minute ceil(j*1440/48)-1 = 30j-1
    chk("T1a REFERENCE flat-volume partition puts bucket 1 at minute 29",
        int(np.median(vc["e1"])) == 29, f"median e1 = {int(np.median(vc['e1']))}")
    chk("T1b REFERENCE flat-volume partition puts the 47/48 crossing at minute 1409",
        int(np.median(vc["kE"])) == 1409, f"median kE = {int(np.median(vc['kE']))}")
    tr = build_trades(d, vc)
    chk("T1c entry is the minute AFTER the observed crossing (no same-minute clairvoyance)",
        bool(np.all(tr["entry_idx"][tr["ok"]] == vc["kE"][tr["ok"]] + 1)))

    # ------------------------------------------------- T2 LOOK-AHEAD (active attacks)
    #
    # NOTE ON TEST DESIGN (a real bug found in the FIRST draft of this suite, kept as a
    # comment because it is instructive): the first version of attack 1 scrambled the
    # tail of EVERY day at once and asserted that NO day's boundaries moved.  That test
    # is WRONG and it correctly failed -- changing day t's tail changes day t's TOTAL
    # volume, which legitimately feeds the trailing-20-day quantum of days t+1..t+20.
    # That is causal dependence on the PAST, which is exactly what the variant is
    # supposed to have.  The attack below is therefore scoped properly: perturb ONE day
    # and assert only that day's own boundaries -- and every EARLIER day's -- are frozen.
    d2 = _synth_day_grid(D=60, seed=1, vol_shape="U")
    for var in ("CAUSAL_A", "CAUSAL_B", "REFERENCE"):
        vc0 = volume_clock(d2, var)
        # first day past the trailing warm-up whose trigger actually fires (CAUSAL_A does
        # not fire on every day -- that is its disclosed pathology, not a test failure)
        cand = np.flatnonzero(vc0["eligible"] & (vc0["kE"] >= 0)
                              & (vc0["kE"] < MINS_PER_DAY - 2)
                              & (np.arange(d2["D"]) >= 30))
        assert cand.size, f"{var}: no usable attack day"
        J0 = int(cand[0])
        dd = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in d2.items()}
        j = int(vc0["kE"][J0])
        assert 0 <= j < MINS_PER_DAY - 2
        dd["VOLUME"][J0, j + 1:] *= 7.3          # ONLY day J0, ONLY after its own trigger
        vc1 = volume_clock(dd, var)
        same_own = bool(vc0["e1"][J0] == vc1["e1"][J0] and vc0["kE"][J0] == vc1["kE"][J0])
        same_past = bool(np.array_equal(vc0["e1"][:J0], vc1["e1"][:J0])
                         and np.array_equal(vc0["kE"][:J0], vc1["kE"][:J0]))
        if var == "REFERENCE":
            chk("T2a POSITIVE CONTROL: the look-ahead REFERENCE variant IS broken by volume "
                "arriving AFTER its own trigger (proves the attack has power)", not same_own)
        else:
            chk(f"T2a {var} own-day boundaries unchanged when that day's LATER volume is "
                f"scrambled", same_own)
            chk(f"T2a {var} earlier days unaffected too", same_past)
    # ATTACK 2: scramble everything from day 30 on; days 0..29 must be bit-identical.
    dd = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in d2.items()}
    for k in ("VOLUME", "OPEN", "HIGH", "LOW", "CLOSE"):
        dd[k][30:] *= 11.0
    z = np.zeros(d2["D"])
    for var in ("CAUSAL_A", "CAUSAL_B"):
        a0, a1 = volume_clock(d2, var), volume_clock(dd, var)
        chk(f"T2b {var} day-<=29 boundaries unaffected by scrambling days 30+",
            bool(np.array_equal(a0["e1"][:30], a1["e1"][:30])
                 and np.array_equal(a0["kE"][:30], a1["kE"][:30])))
        n0 = run_arm(d2, build_trades(d2, a0), 1e-4, "TYPICAL", z)["net"][:30]
        n1 = run_arm(dd, build_trades(dd, a1), 1e-4, "TYPICAL", z)["net"][:30]
        chk(f"T2b {var} day-<=29 NET P&L unaffected by scrambling days 30+ "
            f"(no future-day leakage into today's P&L)", bool(np.allclose(n0, n1)))
    # ATTACK 3: prices strictly INSIDE the holding window must not move a close-to-close
    # taker P&L (endpoints only), but MUST be able to move the maker arm (which reads the
    # path).  Both directions are asserted, so the test cannot pass vacuously.
    vcA = volume_clock(d2, "CAUSAL_B")
    trA = build_trades(d2, vcA)
    r0 = run_arm(d2, trA, 1e-4, "TYPICAL", z)["net"].copy()
    dd = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in d2.items()}
    for i in range(d2["D"]):
        e = int(trA["entry_idx"][i])
        if e + 1 <= MINS_PER_DAY - 2:
            dd["LOW"][i, e + 1:-1] *= 0.97       # path only; endpoints untouched
            dd["HIGH"][i, e + 1:-1] *= 1.03
    r1 = run_arm(dd, build_trades(dd, volume_clock(dd, "CAUSAL_B")), 1e-4, "TYPICAL", z)["net"]
    chk("T2c taker P&L depends only on the entry and exit prices, not the path between",
        bool(np.allclose(r0, r1)))

    # ---------------------------------------------------------------- T3 off-by-one
    chk("T3a signal window and holding window are strictly disjoint (e1 < entry_idx)",
        bool(np.all(trA["e1"][trA["ok"]] < trA["entry_idx"][trA["ok"]])))
    chk("T3b holding window always has >=1 minute inside the same UTC day",
        bool(np.all(trA["entry_idx"][trA["ok"]] <= MINS_PER_DAY - 1)))
    chk("T3c exit stamp is exactly 00:00 UTC of day t+1",
        bool(np.all(trA["t_exit_ms"] % 86_400_000 == 0)))

    # ---------------------------------------------------------------- T4 funding sign
    J = int(np.flatnonzero(trA["ok"])[0])                    # a genuinely TRADED day
    fms = np.array([trA["t_entry_ms"][J] + 1], np.int64)     # a stamp inside its window
    frt = np.array([0.01])                                   # +1% : longs PAY shorts
    fr, cn = funding_charge(trA, fms, frt)
    chk("T4a funding stamp inside the window is detected", cn[J] == 1 and cn.sum() == 1)
    a_long = run_arm(d2, {**trA, "side": np.ones(d2["D"])}, 0.0, "ZERO_COST", fr)
    a_short = run_arm(d2, {**trA, "side": -np.ones(d2["D"])}, 0.0, "ZERO_COST", fr)
    chk("T4b positive funding COSTS a long and PAYS a short",
        a_long["fcost"][J] > 0 and a_short["fcost"][J] < 0,
        f"long {a_long['fcost'][J]:+.4f} short {a_short['fcost'][J]:+.4f}")
    chk("T4b2 funding enters net with a MINUS sign (a charged long nets less than no funding)",
        a_long["net"][J] < run_arm(d2, {**trA, "side": np.ones(d2["D"])}, 0.0, "ZERO_COST",
                                   np.zeros(d2["D"]))["net"][J])
    _, cn2 = funding_charge(trA, np.array([trA["t_exit_ms"][J]], np.int64), np.array([0.01]))
    _, cn3 = funding_charge(trA, np.array([trA["t_exit_ms"][J]], np.int64), np.array([0.01]),
                            include_closing_stamp=True)
    chk("T4c the closing 00:00 stamp is excluded by default and included in the worst-case arm",
        cn2[J] == 0 and cn3[J] == 1)

    # ---------------------------------------------------------------- T5 cost sign
    nets = {}
    for sc in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"):
        nets[sc] = run_arm(d2, trA, 2e-4, sc, z)["net"].sum()
    chk("T5a net P&L is monotonically DECREASING in the cost scenario",
        nets["ZERO_COST"] > nets["OPTIMISTIC"] > nets["TYPICAL"] > nets["PESSIMISTIC"],
        " > ".join(f"{k}:{v:+.4f}" for k, v in nets.items()))
    r_t = run_arm(d2, trA, 2e-4, "TYPICAL", z)
    chk("T5b TYPICAL round-trip cost equals 2*(taker fee + Roll half-spread)",
        abs(r_t["k_rt"] - 2 * (FEE_PERP_TAKER + 2e-4)) < 1e-15,
        f"k_rt = {r_t['k_rt']*1e4:.3f} bp")

    # ---------------------------------------------------------------- T6 P&L partition
    agg = aggregate(d2, r_t)
    chk("T6a daily aggregate reproduces the arm's total net exactly",
        abs(agg["s"].sum() - r_t["net"].sum()) < 1e-12)
    chk("T6b PF numerator/denominator partition the traded days exactly",
        abs((agg["pos"].sum() - agg["neg"].sum()) - r_t["net"][r_t["ok"]].sum()) < 1e-12)

    # ---------------------------------------------------------------- T7 known answer
    # Inject a day structure where r_first PERFECTLY predicts the final-interval move by
    # a known +50 bp; the harness must recover ~+50 bp gross per round trip.
    dk = _synth_day_grid(D=300, seed=7, vol_shape="U", vol=1e-6)
    vck = volume_clock(dk, "CAUSAL_B")
    trk = build_trades(dk, vck)
    rng = np.random.default_rng(3)
    sgn = rng.choice([-1.0, 1.0], dk["D"])
    for i in range(dk["D"]):
        e, k = int(vck["e1"][i]), int(vck["kE"][i])
        if not (0 <= e <= k < MINS_PER_DAY - 1):
            continue
        dk["CLOSE"][i, e:] *= (1.0 + sgn[i] * 0.002)      # make r_first the right sign
        dk["OPEN"][i, e + 1:] *= (1.0 + sgn[i] * 0.002)
        dk["CLOSE"][i, k + 1:] *= (1.0 + sgn[i] * 0.005)  # +50bp in the SAME direction
    trk = build_trades(dk, volume_clock(dk, "CAUSAL_B"))
    rk = run_arm(dk, trk, 0.0, "ZERO_COST", np.zeros(dk["D"]))
    g = rk["gross"][rk["ok"]].mean() * 1e4
    chk("T7 known-answer: an injected +50 bp aligned final move is recovered as ~+50 bp gross",
        45.0 < g < 55.0, f"recovered {g:+.2f} bp")

    # ---------------------------------------------------------------- T8 placebo
    dp = _synth_day_grid(D=800, seed=11, vol_shape="U")
    vcp = volume_clock(dp, "CAUSAL_B")
    trp = build_trades(dp, vcp)
    rp = run_arm(dp, trp, 0.0, "ZERO_COST", np.zeros(dp["D"]))
    ap = aggregate(dp, rp)
    sl, shh, pl, ph = block_bootstrap(ap, BOOT_L_DAYS, 2000)
    chk("T8 placebo: on pure random-walk prices the harness's Sharpe CI straddles 0 "
        "(it does not manufacture edge)", sl < 0 < shh, f"Sharpe CI[{sl:+.3f},{shh:+.3f}]")

    # ---------------------------------------------------------------- T9 maker fill
    rm = run_arm(dp, trp, 5e-4, "MAKER_FILL", np.zeros(dp["D"]))
    ff = rm["ok"].sum() / max(trp["ok"].sum(), 1)
    chk("T9a maker arm fills only a SUBSET of taker days (its adverse selection is real)",
        0.0 < ff < 1.0, f"fill rate {ff:.1%}")
    chk("T9b maker fill price is one half-spread better than the interval-start price",
        bool(np.all(np.isclose(rm["p_fill"][rm["ok"]],
                               (trp["p_in"] * (1 - trp["side"] * 5e-4))[rm["ok"]]))))

    # ---------------------------------------------------------------- T10 reversal
    rr = run_arm(dp, trp, 0.0, "ZERO_COST", np.zeros(dp["D"]), reverse=True)
    chk("T10 sign-reversed rule is the exact negative of the primary at zero cost",
        bool(np.allclose(rr["gross"], -rp["gross"])))

    log("  ALL SELF-TESTS PASSED")
    return out


# =====================================================================================
#                                       MAIN
# =====================================================================================
def refresh_ticks():
    try:
        import requests
        s = requests.Session()
        s.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
        j = s.get("https://fapi.binance.com/fapi/v1/exchangeInfo", timeout=30).json()
        got = {}
        for sy in j["symbols"]:
            if sy["symbol"] in TICK_PERP:
                got[sy["symbol"]] = next(float(f["tickSize"]) for f in sy["filters"]
                                         if f["filterType"] == "PRICE_FILTER")
        log(f"  tick refresh: {got}")
        for k, v in got.items():
            if abs(v - TICK_PERP[k]) > 1e-12:
                log(f"  !! tick size for {k} changed {TICK_PERP[k]} -> {v}; using live value")
                TICK_PERP[k] = v
    except Exception as e:
        log(f"  tick refresh FAILED ({type(e).__name__}: {e}); using values frozen {TICK_FETCH_UTC}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest-only", action="store_true")
    ap.add_argument("--refresh-ticks", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    log("=" * 100)
    log("CANDIDATE: Intraday Time-Series Momentum on a Volume Clock")
    log("  Shen, Urquhart & Wang (2022), 'Bitcoin Intraday Time Series Momentum',")
    log("  Financial Review 57(2):319-344   [after Gao, Han, Li & Zhou (2018) JFE 129(2)]")
    log(f"  run {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 100)

    st = selftest()
    if args.selftest_only:
        LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
        return

    if args.refresh_ticks:
        refresh_ticks()

    frozen = json.loads(COST_JSON.read_text())
    OUT = {"run_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
           "candidate": "intraday_volume_clock_tsm_shen_urquhart_wang_2022",
           "fee_sources": FEE_SOURCES,
           "cost_scenarios": {k: {kk: (vv if not isinstance(vv, float) else vv)
                                  for kk, vv in v.items()} for k, v in COST_SCENARIOS.items()},
           "params": dict(n_buckets=N_BUCKETS, n_buckets_robust=list(N_BUCKETS_ROBUST),
                          trail_days=TRAIL_DAYS, boot_B=BOOT_B, boot_L_days=BOOT_L_DAYS,
                          boot_L_alt=list(BOOT_L_ALT), seed=SEED,
                          primary_variant=PRIMARY_VARIANT, gate_scenario=GATE_SCENARIO,
                          assumed_notional_usdt=ASSUMED_NOTIONAL_USDT),
           "selftests": st, "symbols": {}}

    scoreboard = []
    POOL: dict[str, list] = {}
    all_syms = SYM_PRIMARY + SYM_LOWCAP

    for sym in all_syms:
        d = load_symbol(sym)
        fms, frt, finfo = load_funding(sym)
        hs, hs_src = halfspread_for(sym, d, frozen)
        tier = "PRIMARY (bookdepth perp 1m, full OHLC)" if sym in SYM_PRIMARY else \
               "SECONDARY out-of-paper generalisation (lowcap 1m, CLOSE-ONLY)"

        log("\n" + "=" * 100)
        log(f"{sym}   [{tier}]")
        log("=" * 100)
        log(f"  source {d['src']}   days {d['D']}   {d['date'][0]} .. {d['date'][-1]}"
            f"   full_ohlc={d['full_ohlc']}")
        log(f"  half-spread {hs*1e4:.3f} bp   [{hs_src}]")
        log(f"  funding rows {fms.size}"
            + (f"   {pd.to_datetime(fms[0],unit='ms',utc=True).date()} .. "
               f"{pd.to_datetime(fms[-1],unit='ms',utc=True).date()}"
               f"   interval {finfo.get('fundingIntervalHours','?')}h"
               f"   cap +/-{finfo.get('adjustedFundingRateCap','?')}" if fms.size else "  !! MISSING"))
        S = {"tier": tier, "src": d["src"], "days": d["D"],
             "span": [d["date"][0], d["date"][-1]], "full_ohlc": bool(d["full_ohlc"]),
             "halfspread": hs, "halfspread_source": hs_src,
             "funding_rows": int(fms.size), "variants": {}}

        # cost table for this symbol
        hs_tick = 0.5 * TICK_PERP[sym] / float(np.median(d["CLOSE"]))
        log(f"  half-tick floor {hs_tick*1e4:.4f} bp (tick {TICK_PERP[sym]:g}, median price "
            f"{np.median(d['CLOSE']):.6g})  -- used by the TAKER_TICK_FLOOR adversarial arm")
        S["halfspread_halftick"] = hs_tick
        log("  ROUND-TRIP COST BY SCENARIO (return units, both legs):")
        krt = {}
        for scn, sc in COST_SCENARIOS.items():
            h = hs_tick if sc.get("use_tick_hs") else hs
            k = (sc["fee_in"] + sc["hs_in"] * h) + (sc["fee_out"] + sc["hs_out"] * h)
            krt[scn] = k
            log(f"      {scn:16s} {k*1e4:7.3f} bp   {sc['note'][:92]}")
        S["round_trip_cost_bp"] = {k: v * 1e4 for k, v in krt.items()}

        for variant in ("CAUSAL_A", "CAUSAL_B", "REFERENCE"):
            gradeable = variant in GATE_ELIGIBLE_VARIANTS
            vc = volume_clock(d, variant)
            tr = build_trades(d, vc)
            fr, cn = funding_charge(tr, fms, frt)
            fr_w, cn_w = funding_charge(tr, fms, frt, include_closing_stamp=True)
            ok = tr["ok"]
            nt = int(ok.sum())
            if nt < 60:
                log(f"\n  -- {variant}: only {nt} tradeable days, skipped")
                continue

            lab = ("*** PRE-REGISTERED PRIMARY ***" if variant == PRIMARY_VARIANT else
                   ("second causal variant" if gradeable else
                    "*** LOOK-AHEAD REFERENCE -- NOT GATE-ELIGIBLE ***"))
            log(f"\n  ---- VARIANT {variant}   {lab}")
            ent = tr["entry_idx"][ok]
            log(f"       tradeable days {nt}/{d['D']} ({nt/d['D']:.1%})   "
                f"bucket-1 end minute p50 {np.median(tr['e1'][ok]):.0f}   "
                f"entry minute p50 {np.median(ent):.0f} "
                f"(= {int(np.median(ent))//60:02d}:{int(np.median(ent))%60:02d} UTC)   "
                f"hold minutes p50 {np.median(tr['hold_min'][ok]):.0f}")
            log(f"       FUNDING AUDIT: {int(cn[ok].sum())} settlement stamps fall inside a "
                f"holding window ({cn[ok].mean():.3f} per trade); worst-case arm (closing "
                f"00:00 stamp charged too) would be {int(cn_w[ok].sum())}. "
                f"NOT assumed zero.")
            rf, rh = tr["r_first"][ok], tr["r_hold"][ok]
            cc = float(np.corrcoef(rf, rh)[0, 1])
            n_ = rf.size
            tstat_c = cc * np.sqrt((n_ - 2) / max(1e-12, 1 - cc * cc))
            log(f"       PAPER'S CORE CLAIM: corr(r_first, r_last) = {cc:+.4f} "
                f"(t = {tstat_c:+.2f}, n = {n_})   "
                f"median |final-interval move| {np.median(np.abs(rh))*1e4:.2f} bp")

            # ---- COST-TO-EDGE HEADLINE, printed before any Sharpe (as instructed)
            r0 = run_arm(d, tr, hs, "ZERO_COST", fr)
            gbp = float(r0["gross"][ok].mean() * 1e4)
            gse = float(r0["gross"][ok].std(ddof=1) / np.sqrt(n_) * 1e4)
            ratio = (krt["TYPICAL"] * 1e4 / gbp) if gbp > 0 else float("inf")
            ratio_f = (krt["MAKER_FLOOR"] * 1e4 / gbp) if gbp > 0 else float("inf")
            tg = gbp / max(gse, 1e-12)
            if gbp <= 0:
                tail = "  ->  the RAW edge is already NEGATIVE, cost is not the binding problem"
            elif ratio > 1.0:
                tail = (f"  ->  {ratio:.1f}x too expensive; vs MAKER FLOOR "
                        f"{krt['MAKER_FLOOR']*1e4:.2f} bp -> {ratio_f:.1f}x")
            else:
                tail = (f"  ->  cost is {ratio:.2f}x the raw edge, i.e. the POINT estimate "
                        f"exceeds cost -- but t = {tg:+.2f}, so it is not distinguishable "
                        f"from zero and the CI test below is what decides")
            log(f"       >>> COST-TO-EDGE HEADLINE: GROSS {gbp:+.3f} bp per round trip "
                f"(se {gse:.3f}, t {tg:+.2f}, median hold "
                f"{np.median(tr['hold_min'][ok]):.0f} min)  vs  TYPICAL cost "
                f"{krt['TYPICAL']*1e4:.2f} bp" + tail)
            if np.median(tr["hold_min"][ok]) > 120:
                log("           NOTE: this variant's median hold is HOURS, not the paper's "
                    "~40-minute final interval, so its gross bp is NOT comparable "
                    "like-for-like with the paper's cost geometry -- a longer hold "
                    "mechanically produces a bigger |move| for the same (absent) edge.")

            POOL.setdefault(variant, []).append(
                dict(sym=sym, tier=("PRIMARY" if sym in SYM_PRIMARY else "SECONDARY"),
                     r_first=rf.copy(), r_hold=rh.copy(), gross=r0["gross"][ok].copy(),
                     day_ms=d["day_ms"][ok].copy(), corr=cc, n=int(n_)))
            V = dict(tradeable_days=nt, frac_days=float(nt / d["D"]),
                     e1_p50=float(np.median(tr["e1"][ok])), entry_p50=float(np.median(ent)),
                     hold_min_p50=float(np.median(tr["hold_min"][ok])),
                     funding_stamps_in_window=int(cn[ok].sum()),
                     funding_stamps_worst_case=int(cn_w[ok].sum()),
                     corr_first_last=cc, corr_t=float(tstat_c),
                     median_abs_final_move_bp=float(np.median(np.abs(rh)) * 1e4),
                     gross_bp_per_round_trip=gbp, gross_bp_se=gse,
                     cost_to_edge_typical=float(ratio), cost_to_edge_maker_floor=float(ratio_f),
                     gradeable=gradeable, arms={})

            for scn in COST_SCENARIOS:
                r = run_arm(d, tr, hs, scn, fr, hs_tick=hs_tick)
                if r is None:
                    log(f"      {scn:12s} NOT RUNNABLE (needs high/low; this symbol is close-only)")
                    V["arms"][scn] = {"skipped": "close-only data, maker-fill arm needs high/low"}
                    continue
                a = aggregate(d, r)
                grade = gradeable and scn not in NON_GRADEABLE_SCENARIOS
                ex = {"round_trip_cost_bp": krt[scn] * 1e4,
                      "trades": int(r["ok"].sum())}
                if scn == "MAKER_FILL":
                    ex["fill_rate_vs_taker"] = float(r["ok"].sum() / max(ok.sum(), 1))
                s = summarise(a, f"{variant}/{scn}", extra=ex, gradeable=grade)
                V["arms"][scn] = s
                if scn == GATE_SCENARIO or (scn == "MAKER_FILL" and grade):
                    by, bp_, ab = drop_best_year(a)
                    s5 = summarise(ab, f"{variant}/{scn} ex-{by} (FLUKE CHECK)",
                                   quiet=True, gradeable=grade)
                    s["fluke"] = {"dropped_year": by, "dropped_pnl": bp_, **s5}
                    log(f"      {'':56s} fluke ex-{by}: Sh {s5['sharpe']:+.3f} "
                        f"CI[{s5['sharpe_ci'][0]:+.3f},{s5['sharpe_ci'][1]:+.3f}]  "
                        f"PF {s5['pf']:.4f} CI[{s5['pf_ci'][0]:.4f},{s5['pf_ci'][1]:.4f}]  "
                        f"gate5={'PASS' if s5['gate_pass'] else 'FAIL'}")
                    scoreboard.append((sym, f"{variant}/{scn}", grade,
                                       s["gate_pass"], s5["gate_pass"]))
                elif grade:
                    scoreboard.append((sym, f"{variant}/{scn}", grade, s["gate_pass"], None))

                if scn == GATE_SCENARIO:
                    log("        by calendar year (OOS breakdown):")
                    for y, r_ in s["by_year"].items():
                        log(f"          {y}: days {r_['days']:4d} trades {r_['trades']:4d} "
                            f"pnl {r_['pnl']*100:+8.3f}%  Sh {r_['sharpe']:+7.3f}  "
                            f"PF {r_['pf']:6.4f}  annR {r_['ann_return']*100:+8.2f}%")

            # worst-case funding robustness on the gate arm
            r_w = run_arm(d, tr, hs, GATE_SCENARIO, fr_w)
            V["funding_worstcase"] = summarise(aggregate(d, r_w),
                                               f"{variant}/{GATE_SCENARIO} funding worst-case",
                                               quiet=True, gradeable=gradeable)
            log(f"      {'ROBUSTNESS funding worst-case (closing stamp charged)':56s} "
                f"Sh {V['funding_worstcase']['sharpe']:+7.3f}  "
                f"PF {V['funding_worstcase']['pf']:6.4f}")

            # post-hoc, non-gradeable: reversed sign
            r_rev = run_arm(d, tr, hs, GATE_SCENARIO, fr, reverse=True)
            V["reversed_posthoc"] = summarise(aggregate(d, r_rev),
                                              f"{variant}/{GATE_SCENARIO} REVERSED [POST-HOC]",
                                              quiet=True, gradeable=False)
            r_rev0 = run_arm(d, tr, hs, "ZERO_COST", fr, reverse=True)
            V["reversed_posthoc_zero"] = summarise(aggregate(d, r_rev0),
                                                   f"{variant}/ZERO REVERSED [POST-HOC]",
                                                   quiet=True, gradeable=False)
            log(f"      {'POST-HOC DIAGNOSTIC reversed sign (NOT a candidate)':56s} "
                f"Sh {V['reversed_posthoc']['sharpe']:+7.3f} @TYPICAL, "
                f"{V['reversed_posthoc_zero']['sharpe']:+7.3f} @ZERO_COST")

            # bootstrap block-length robustness on the gate arm
            aG = aggregate(d, run_arm(d, tr, hs, GATE_SCENARIO, fr))
            V["boot_L_alt"] = {}
            for L in BOOT_L_ALT:
                sl, sh_, pl, ph = block_bootstrap(aG, L)
                V["boot_L_alt"][L] = dict(sharpe_ci=[sl, sh_], pf_ci=[pl, ph])
                log(f"      bootstrap block L={L}d: Sharpe CI[{sl:+.3f},{sh_:+.3f}] "
                    f"PF CI[{pl:.4f},{ph:.4f}]")

            # --------- TOXICITY OVERLAY (conditioning diagnostic, never a standalone rule)
            if "TAKER_BUY" in d:
                tb = d["TAKER_BUY"]
                m = np.arange(MINS_PER_DAY)[None, :]
                win = (m >= tr["entry_idx"][:, None])
                vsum = (d["VOLUME"] * win).sum(1)
                bsum = (tb * win).sum(1)
                tox = np.where(vsum > 0, np.abs(2.0 * bsum / np.maximum(vsum, 1e-300) - 1.0), np.nan)
                good = ok & np.isfinite(tox)
                if good.sum() > 100:
                    qs = np.quantile(tox[good], [0.25, 0.5, 0.75])
                    tox_bin = np.digitize(tox, qs)
                    rows = []
                    for b in range(4):
                        i = good & (tox_bin == b)
                        if i.sum() < 20:
                            continue
                        rows.append(dict(bin=b, n=int(i.sum()),
                                         gross_bp=float(r0["gross"][i].mean() * 1e4),
                                         net_typical_bp=float(
                                             run_arm(d, tr, hs, "TYPICAL", fr)["net"][i].mean() * 1e4)))
                    V["toxicity_overlay"] = dict(
                        metric="|2*taker_buy/volume - 1| over the holding window "
                               "(REAL executed flow, not the normal-CDF bulk-volume "
                               "approximation VPIN uses)",
                        quartiles=[float(x) for x in qs], rows=rows)
                    log("      TOXICITY OVERLAY (executed-flow imbalance over the holding "
                        "window, quartile bins; conditioning diagnostic only):")
                    for r_ in rows:
                        log(f"          Q{r_['bin']+1}: n {r_['n']:5d}  gross {r_['gross_bp']:+7.3f} bp  "
                            f"net@TYPICAL {r_['net_typical_bp']:+8.3f} bp")

            S["variants"][variant] = V

        # ---- disclosed robustness: bucket count and notional clock, PRIMARY variant only
        S["robustness"] = {}
        for nb in N_BUCKETS_ROBUST:
            vc = volume_clock(d, PRIMARY_VARIANT, nb=nb)
            tr = build_trades(d, vc)
            if tr["ok"].sum() < 60:
                continue
            fr, _ = funding_charge(tr, fms, frt)
            a = aggregate(d, run_arm(d, tr, hs, GATE_SCENARIO, fr))
            g0 = run_arm(d, tr, hs, "ZERO_COST", fr)
            S["robustness"][f"nb{nb}"] = summarise(
                a, f"ROBUST {PRIMARY_VARIANT}/nb={nb}/{GATE_SCENARIO}",
                extra={"gross_bp": float(g0["gross"][tr["ok"]].mean() * 1e4)}, gradeable=True)
            scoreboard.append((sym, f"ROBUST nb={nb}", True,
                               S["robustness"][f"nb{nb}"]["gate_pass"], None))
        vc = volume_clock(d, PRIMARY_VARIANT, notional=True)
        tr = build_trades(d, vc)
        if tr["ok"].sum() >= 60:
            fr, _ = funding_charge(tr, fms, frt)
            a = aggregate(d, run_arm(d, tr, hs, GATE_SCENARIO, fr))
            g0 = run_arm(d, tr, hs, "ZERO_COST", fr)
            S["robustness"]["notional_clock"] = summarise(
                a, f"ROBUST {PRIMARY_VARIANT}/NOTIONAL clock/{GATE_SCENARIO}",
                extra={"gross_bp": float(g0["gross"][tr["ok"]].mean() * 1e4)}, gradeable=True)
            scoreboard.append((sym, "ROBUST notional clock", True,
                               S["robustness"]["notional_clock"]["gate_pass"], None))

        OUT["symbols"][sym] = S

    # =================================================================================
    #  POOLED TEST OF THE PUBLISHED HYPOTHESIS + EQUAL-WEIGHT PORTFOLIO
    #  DISCLOSED AS ADDED AFTER the per-symbol results were seen.  The per-symbol tests
    #  above are the pre-registered ones; these two are here because they are the
    #  highest-power version of the paper's own claim (pooling all symbols) and the
    #  obvious "does diversification rescue it?" question.  Neither can be cherry-picked:
    #  they are reported whatever they say.
    # =================================================================================
    log("\n" + "=" * 100)
    log("POOLED TEST OF THE PUBLISHED HYPOTHESIS  [added after the per-symbol run, disclosed]")
    log("=" * 100)
    log("  Shen/Urquhart/Wang's claim is that corr(r_first, r_last) > 0. Pooling every symbol")
    log("  is the highest-power test of it available here, so it is reported even though the")
    log("  per-symbol tests are the pre-registered ones.")
    OUT["pooled"] = {}
    for variant, rows in POOL.items():
        for tier in ("PRIMARY", "ALL"):
            rs = [r for r in rows if tier == "ALL" or r["tier"] == "PRIMARY"]
            if not rs:
                continue
            rf = np.concatenate([r["r_first"] for r in rs])
            rh = np.concatenate([r["r_hold"] for r in rs])
            gr = np.concatenate([r["gross"] for r in rs])
            n = rf.size
            cc = float(np.corrcoef(rf, rh)[0, 1])
            tc = cc * np.sqrt((n - 2) / max(1e-12, 1 - cc * cc))
            # Fisher-z combination of the per-symbol correlations (independent symbols)
            zs = np.array([0.5 * np.log((1 + r["corr"]) / (1 - r["corr"])) for r in rs])
            ws = np.array([max(r["n"] - 3, 1) for r in rs], float)
            zcomb = float(np.sum(zs * ws) / np.sqrt(np.sum(ws)))
            g = float(gr.mean() * 1e4)
            gse = float(gr.std(ddof=1) / np.sqrt(n) * 1e4)
            log(f"  {variant:10s} {tier:8s} n {n:6d} ({len(rs)} symbols)  "
                f"corr(r_first,r_last) {cc:+.4f} (t {tc:+.2f})   "
                f"Fisher-z combined {zcomb:+.2f} (~N(0,1))   "
                f"pooled GROSS {g:+.3f} bp/rt (se {gse:.3f}, t {g/max(gse,1e-12):+.2f})")
            OUT["pooled"][f"{variant}_{tier}"] = dict(
                n=int(n), symbols=[r["sym"] for r in rs], corr=cc, corr_t=float(tc),
                fisher_z=zcomb, gross_bp=g, gross_se=gse, gross_t=float(g / max(gse, 1e-12)))

    log("\n  EQUAL-WEIGHT PORTFOLIO (1/N across symbols on their overlapping days), "
        "CAUSAL_B / TYPICAL")
    log("  [also added after the per-symbol run -- the obvious 'does diversification rescue "
        "it' question]")
    for tier, syms in (("PRIMARY(BTC,ETH)", SYM_PRIMARY), ("ALL7", all_syms)):
        series = {}
        for sym in syms:
            S = OUT["symbols"].get(sym)
            if not S or "CAUSAL_B" not in S["variants"]:
                continue
            d = load_symbol(sym)
            fms, frt, _ = load_funding(sym)
            hs, _ = halfspread_for(sym, d, frozen)
            vc = volume_clock(d, "CAUSAL_B")
            tr = build_trades(d, vc)
            fr, _ = funding_charge(tr, fms, frt)
            r = run_arm(d, tr, hs, GATE_SCENARIO, fr)
            series[sym] = pd.Series(r["net"], index=d["day_ms"])
        if len(series) < 2:
            continue
        df = pd.DataFrame(series).dropna(how="all")
        port = df.mean(axis=1, skipna=True).to_numpy()
        ud = df.index.to_numpy()
        yr = pd.to_datetime(ud, unit="ms", utc=True).year.to_numpy()
        a = dict(n=np.ones_like(port), s=port, q=port * port,
                 pos=np.maximum(port, 0.0), neg=np.maximum(-port, 0.0),
                 ntr=np.ones_like(port), yr=yr, ud=ud)
        s = summarise(a, f"PORTFOLIO {tier} CAUSAL_B/{GATE_SCENARIO} [POST-HOC]",
                      gradeable=False)
        OUT.setdefault("portfolio", {})[tier] = s

    log("\n" + "=" * 100)
    log("BUG-CLASS AUDIT -- what was specifically checked (not a clean bill of health)")
    log("=" * 100)
    audit = [
        ("[A] day-total LOOK-AHEAD in the bucket boundaries -- THE headline risk",
         "RESOLVED and ACTIVELY TESTED. Two causal variants were pre-registered before any P&L: "
         "CAUSAL_A (quantum = trailing-20d median daily volume / 48, known at 00:00 UTC) and "
         "CAUSAL_B (trailing-20d intraday volume profile). Self-test T2a scrambles each day's "
         "volume strictly AFTER its own trigger minute and asserts the boundaries do not move; "
         "T2b scrambles all later DAYS and asserts earlier days' boundaries do not move. The "
         "SAME attack is run against the paper-literal REFERENCE variant as a POSITIVE CONTROL "
         "and it DOES break it -- proving the test has power rather than being vacuous. The "
         "REFERENCE variant is retained only as a labelled non-gate-eligible upper bound."),
        ("[B] off-by-one at the first/last bucket edges",
         "The crossing at minute m is only observable at that minute's CLOSE, so entry is at the "
         "OPEN of minute m+1 (T1c asserts entry_idx == kE+1 exactly). The signal window "
         "[open of minute 0 .. close of minute e1] and the holding window [open of minute kE+1 "
         ".. close of minute 1439] are asserted STRICTLY DISJOINT for every accepted day "
         "(T3a); days where the 1/48 and 47/48 thresholds land in the same minute are DROPPED, "
         "since there the signal would not be knowable before the entry. On flat synthetic "
         "volume the partition lands exactly where arithmetic says it must (minute 29 and "
         "minute 1409, T1a/T1b)."),
        ("[C] UTC day boundary",
         "Asserted at load, not assumed: the 1m grid has a single 60000 ms step with zero gaps, "
         "open_ms[0] % 86400000 == 0, the minute count is an exact multiple of 1440, and after "
         "reshaping every row starts at 00:00:00 and ends at 23:59:00 UTC. Exit stamps are "
         "asserted to be exactly 00:00 UTC (T3c)."),
        ("[D] double-counting the final partial minute",
         "Structurally impossible given [B]: the signal's last price is CLOSE[e1] and the "
         "holding return's first price is OPEN[kE+1] with e1 < kE+1, so no minute's return "
         "enters both. Asserted inside build_trades() on live data, not only in the self-test."),
        ("[E] cost / funding SIGN error",
         "T4b holds a synthetic long and a synthetic short across a +1% stamp and asserts the "
         "long is charged and the short is paid. T4c asserts the closing 00:00 stamp is EXCLUDED "
         "by the default [entry, exit) convention and INCLUDED by the disclosed worst-case arm, "
         "which is run and reported for every variant. T5a asserts net P&L is strictly "
         "monotone decreasing across ZERO < OPTIMISTIC < TYPICAL < PESSIMISTIC; T5b asserts the "
         "TYPICAL round trip equals exactly 2*(taker fee + Roll half-spread). Funding stamps "
         "actually falling inside holding windows are COUNTED and printed per variant -- not "
         "assumed to be zero."),
        ("[F] cherry-picked window / multiple testing",
         "The full available span is used for every symbol (BTC/ETH 2023-01-01..2026-08-31, "
         "3.67y; low-caps 2024-08-01..2026-07-31, 2.0y) with no sub-period selection. OOS is "
         "reported by calendar year and the drop-best-year fluke check is run on every gate arm. "
         "The parameter grid is pre-registered and tiny: 48 buckets primary with 24/96 as the "
         "paper's own disclosed robustness, one trailing window (20d), no threshold, no "
         "stop-loss, nothing tuned. Every arm run is listed in the scoreboard below, including "
         "the ones that fail, so the arm count is visible rather than hidden."),
        ("[G] harness manufacturing edge",
         "T8 runs the entire pipeline on 800 days of pure random-walk prices with a realistic "
         "U-shaped volume profile and asserts the Sharpe CI straddles zero. T7 is the "
         "complementary known-answer test: an injected +50 bp final-interval move aligned with "
         "the signal is recovered as ~+50 bp gross. T10 asserts the reversed rule is the exact "
         "negative of the primary at zero cost."),
        ("[H] survivorship / instrument selection",
         "DISCLOSED, not cured. All seven symbols are 2026 survivors listed on Binance USD-M "
         "before their sample starts, so there is no in-sample selection on returns and no "
         "backfill; but perps listed and later delisted are absent from this desktop. For a "
         "signal-conditional LONG/SHORT intraday rule the bias direction is not obvious, and it "
         "is irrelevant to the verdict here because the raw pre-cost edge is already "
         "indistinguishable from zero on the survivors."),
        ("[I] maker-arm optimism",
         "DISCLOSED. The MAKER_FILL arm rests a limit one half-spread better than the interval-"
         "start price and requires a later bar's low/high inside the same day to touch it, "
         "otherwise the day is not traded -- so its adverse selection (you only get the longs "
         "where price first dipped) is real and measured (T9a asserts the fill rate is strictly "
         "between 0 and 1). Its remaining optimism is queue priority: a last-trade print at "
         "your limit does not guarantee a fill. The exit is still charged as a taker market "
         "order because the 00:00 UTC close is time-forced."),
        ("[K] BUG ACTUALLY FOUND AND FIXED ON THE FIRST REAL RUN -- funding-stamp jitter",
         "The disclosed worst-case funding arm is supposed to charge the closing 00:00 UTC "
         "settlement. On the first real run it charged only 861 of BTC's 1318 closing stamps, "
         "because Binance timestamps settlements a few MILLISECONDS after the nominal instant "
         "(00:00:00.009, 16:00:00.001) while the exit time is exactly 00:00:00.000 -- so the "
         "'upper bound' arm was quietly not an upper bound. Fixed by flooring every funding "
         "stamp to its nominal settlement minute at load, which makes [entry, exit) exclude "
         "EVERY closing stamp and (entry, exit] include EVERY one of them. This is reported "
         "because a silent 35% miss in a robustness arm is exactly the class of error the audit "
         "exists to catch; it does not change any verdict (the effect is ~1e-4 on a P&L that "
         "loses 12 bp a day to fees)."),
        ("[L] 'you killed it with an inflated spread' -- tested, not asserted",
         "The frozen Roll (1984) half-spread for BTCUSDT is 12.54 bp, which dominates the "
         "TYPICAL cost. That number is suspect in BOTH directions and is checked rather than "
         "trusted: BTC perp's tick is 0.1 on a ~78k price, so a one-tick quoted spread is "
         "~0.013 bp, and the freshly-measured Roll half-spreads for the far less liquid "
         "LINK/NEAR/ARB/XMR/PEPE come out at 1.9-3.3 bp, i.e. 4-10x TIGHTER than BTC/ETH -- "
         "backwards from what liquidity implies, and a clear sign Roll on 1m bars is inflated by "
         "transient impact. The TAKER_TICK_FLOOR arm therefore re-runs everything with the "
         "half-tick floor instead of Roll (~9 bp round trip, essentially fee-only). The verdict "
         "is unchanged, so it does not rest on the spread assumption."),
        ("[M] CAUSAL_A's structural pathology",
         "FOUND AND REPORTED, not hidden. A flat causal quantum triggers only on days running "
         "above the trailing-20d median, so it trades ~half the days and, on those, crosses "
         "47/48 of the FORECAST volume hours before the day ends -- so it is not really trading "
         "'the last interval' at all. That is a property of the causal fix, not a coding bug, "
         "and it is exactly why CAUSAL_B (the standard causal intraday volume-profile clock, "
         "which keeps ~98% of days and preserves the paper's ~23:19 UTC entry and ~40 min hold) "
         "is run alongside it as a second gate-eligible variant."),
    ]
    for h, b in audit:
        log(f"\n  {h}\n     {b}")
    OUT["bug_class_audit"] = [{"class": h, "finding": b} for h, b in audit]

    log("\n" + "=" * 100)
    log("TWO-GATE SCOREBOARD  (an arm counts ONLY if it clears gate 4 AND gate 5)")
    log("=" * 100)
    npass = 0
    for sym, arm, grade, g4, g5 in scoreboard:
        if not grade:
            continue
        ok_both = bool(g4) and (g5 is None or bool(g5))
        npass += int(ok_both and g5 is not None)
        log(f"  {sym:13s} {arm:34s} gate4={'PASS' if g4 else 'FAIL'}  "
            f"gate5={'n/a ' if g5 is None else ('PASS' if g5 else 'FAIL')}  ->  "
            f"{'CLEARS' if (ok_both and g5 is not None) else 'does NOT clear'}")
    log(f"  gate-eligible arms clearing BOTH gates: {npass} / "
        f"{sum(1 for x in scoreboard if x[2])}")
    OUT["scoreboard"] = [dict(symbol=s, arm=a, gradeable=g, gate4=g4, gate5=g5)
                         for s, a, g, g4, g5 in scoreboard]

    log("\n" + "=" * 100)
    log("RIGOR-GATE VERDICT")
    log("=" * 100)
    clears_any = False
    verdict = {}
    for sym, S in OUT["symbols"].items():
        V = S["variants"].get(PRIMARY_VARIANT)
        if V is None:
            continue
        arm = V["arms"].get(GATE_SCENARIO, {})
        fl = arm.get("fluke", {})
        g4 = bool(arm.get("gate_pass"))
        g5 = bool(fl.get("gate_pass"))
        cb = g4 and g5
        clears_any = clears_any or cb
        B = S["variants"].get("CAUSAL_B", {})
        Barm = B.get("arms", {}).get(GATE_SCENARIO, {}) if B else {}
        verdict[sym] = dict(primary_variant=PRIMARY_VARIANT, gate4=g4, gate5=g5, clears_bar=cb,
                            sharpe=arm.get("sharpe"), sharpe_ci=arm.get("sharpe_ci"),
                            pf=arm.get("pf"), pf_ci=arm.get("pf_ci"),
                            gross_bp=V["gross_bp_per_round_trip"],
                            cost_bp=S["round_trip_cost_bp"]["TYPICAL"],
                            cost_to_edge=V["cost_to_edge_typical"],
                            causal_b_sharpe=Barm.get("sharpe"),
                            causal_b_pf=Barm.get("pf"))
        log(f"\n  {sym}  [{S['tier'].split('(')[0].strip()}]")
        log(f"    PRIMARY {PRIMARY_VARIANT}/{GATE_SCENARIO}: "
            f"Sharpe {arm.get('sharpe'):+.4f} CI[{arm.get('sharpe_ci',[np.nan,np.nan])[0]:+.4f},"
            f"{arm.get('sharpe_ci',[np.nan,np.nan])[1]:+.4f}]   "
            f"PF {arm.get('pf'):.4f} CI[{arm.get('pf_ci',[np.nan,np.nan])[0]:.4f},"
            f"{arm.get('pf_ci',[np.nan,np.nan])[1]:.4f}]")
        log(f"    gate 4 (both CI exclude breakeven) = {g4};  "
            f"gate 5 (drop best year {fl.get('dropped_year')}) = {g5};  CLEARS BAR = {cb}")
        log(f"    COST-TO-EDGE: raw {V['gross_bp_per_round_trip']:+.3f} bp/round trip "
            f"(se {V['gross_bp_se']:.3f}) vs TYPICAL cost "
            f"{S['round_trip_cost_bp']['TYPICAL']:.2f} bp"
            + (f"  ->  {V['cost_to_edge_typical']:.1f}x too expensive"
               if V["gross_bp_per_round_trip"] > 0 else
               "  ->  raw edge is NEGATIVE before any cost"))
        if Barm:
            log(f"    CAUSAL_B (second causal variant, preserves the paper's structure): "
                f"Sharpe {Barm.get('sharpe'):+.4f} "
                f"CI[{Barm.get('sharpe_ci',[np.nan,np.nan])[0]:+.4f},"
                f"{Barm.get('sharpe_ci',[np.nan,np.nan])[1]:+.4f}]  "
                f"PF {Barm.get('pf'):.4f}  raw {B['gross_bp_per_round_trip']:+.3f} bp/rt")
        R = S["variants"].get("REFERENCE", {})
        if R:
            log(f"    REFERENCE (LOOK-AHEAD, NOT GATE-ELIGIBLE, upper bound only): "
                f"raw {R['gross_bp_per_round_trip']:+.3f} bp/rt "
                f"(t {R['gross_bp_per_round_trip']/max(R['gross_bp_se'],1e-12):+.2f}), "
                f"corr(r_first,r_last) {R['corr_first_last']:+.4f}")

    OUT["verdict"] = verdict
    OUT["clears_bar_any"] = bool(clears_any)
    log(f"\n  CLEARS BAR (any symbol, PRIMARY variant, gate 4 AND gate 5): {clears_any}")

    jp = RES / "volume_clock_tsm_results.json"
    jp.write_text(json.dumps(OUT, indent=1, default=float), encoding="utf-8")
    log(f"\nwrote {jp}")
    log(f"elapsed {time.time()-t0:.0f}s")
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
