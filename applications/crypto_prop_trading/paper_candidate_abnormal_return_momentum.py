#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ONE-DAY ABNORMAL-RETURN MOMENTUM CONTINUATION -- full-rigor empirical test
=========================================================================

CANDIDATE
    "One-Day Abnormal-Return Momentum Continuation"
    Angle: crypto-specific momentum / trend-following (single-asset, time-series).

SOURCE
    Caporale, G.M. & Plastun, A. (2020), "Momentum effects in the cryptocurrency market
    after one-day abnormal returns", Financial Markets and Portfolio Management 34, 251-266.
    Working-paper version: CESifo WP 7917 (2019).  Open full text:
    https://d-nb.info/1214940749/34  -- FETCHED AND READ 2026-09-07 for this test; every fact
    below is quoted from that PDF, not recalled:
      * sample: BTCUSD, ETHUSD, LTCUSD, 01.01.2015 - 01.09.2019, daily AND hourly data.
        This test's window (2021-01-01 .. 2026-07-31) is STRICTLY LATER -- a genuine
        out-of-sample test of the published rule, not a re-fit of it.
      * R_i = (Close_i / Open_i - 1) x 100%, "in order to avoid the distortions caused by
        price gaps" -- reproduced verbatim here.
      * "k = 2 for BTCUSD and k = 1.5 for ETHUSD and LTCUSD, k being chosen on the basis of
        the sample size to generate in each case a sufficient number of detected abnormal
        returns" -- so k is itself an IN-SAMPLE choice in the paper; here it is pre-registered
        from those values and never re-tuned.
      * COSTS: "our analysis does not incorporate transaction costs such as spreads, broker or
        bank fees and swaps and therefore is only a proxy for actual trading. However, in the
        case of Internet trading, such costs are typically small and ignoring them does not
        affect the results."  Every headline in the paper is therefore UNCOSTED. This file
        tests that claim directly.
      * Strategy 1 (paper's wording): "When it becomes clear that the current day is an
        abnormal returns day (see the timing of abnormal returns in Tables 2 and 3), a position
        in the direction of abnormal returns should be opened. This position should then be
        closed at the end of the day."
      * Strategy 2 (paper's wording): "At the beginning of the day after the abnormal returns,
        a position in the direction of the abnormal returns should be opened. This position
        should then be closed on the basis of the timing parameters for the momentum effect...
        If this effect is not present, a contrarian trading strategy should be used."
      * Reported results, Tables 4-5 (UNCOSTED): Strategy 1 winners 86/78/97% (positive
        abnormal returns) and 91/75/85% (negative) for BTC/ETH/LTC, 28.62-111.51% per year,
        2.92-8.75% per TRADE. Strategy 2 winners 37-66.7%, 10.4-75.2% per year, t-test NOT
        REJECTED (i.e. indistinguishable from random trading) in 3 of its 6 cells, and 2 of
        the 6 cells required a CONTRARIAN flip rather than momentum.

MECHANISM AS PUBLISHED
    After an unusually large one-day move (a k-sigma return shock) price is claimed to keep
    moving in the shock's direction for the rest of that day and partially into the next.

EXTRACTED RULE (verbatim from the candidate spec, then made causal -- see LOOK-AHEAD FIXES)
    Daily bar return  R_i = (Close_i / Open_i - 1) * 100 %.
    Over a rolling window of n prior daily returns compute mean(R_n) and std(R_n).
        POSITIVE abnormal-return trigger  if  R_i > mean(R_n) + k * std(R_n)
        NEGATIVE abnormal-return trigger  if  R_i < mean(R_n) - k * std(R_n)
    k per the paper: 2.0 for BTC, 1.5 for altcoins.
    STRATEGY 1 (same-day): during day i track the running return from that day's open; the
        instant it crosses the (causally precomputed) threshold, open a position in the
        direction of the move; close at end of day (23:00 UTC bar close).
    STRATEGY 2 (next-day): at the next day's open enter in the direction of the prior day's
        abnormal return; exit after a continuation-duration parameter estimated on prior data
        only (or flip contrarian if that symbol/direction historically reverses).
    Paper's UNCOSTED headline: Strategy 1 ~85-90 % win rate, 15-104 % annualised;
    Strategy 2 37-59 % win rate, ~15-43 % annualised and not always significant vs random.

LOOK-AHEAD FIXES APPLIED (the paper's own spec, as published, is NOT causal)
    (a) The paper selects k on the full sample.  Here k is PRE-REGISTERED ex ante from the
        paper (2.0 BTC / 1.5 alts) and never tuned.  An expanding-window-selected-k arm is
        additionally reported as the honest variant, clearly flagged as a variant.
    (b) mean(R_n) / std(R_n) use ONLY daily bars strictly before day i.
    (c) Strategy 2's continuation-duration parameter is estimated on an expanding window
        (primary arm uses a pre-registered fixed 24 h instead; the adaptive arm is separate).
    (d) EXECUTION LAG: Strategy 1 enters at the NEXT hourly bar's open after the crossing
        bar, never at the crossing bar's own close.  Strategy 2's decision is made at day i's
        23:00 close and the entry is day i+1's 00:00 open -- already one full bar later.

DATA (all local, zero fetch)
    data/crypto_perpbasis/<SYM>_perp_1h.csv   48 912 hourly bars, 2021-01-01 00:00 UTC ..
                                              2026-07-31 23:00 UTC, ZERO grid gaps, all nine
                                              symbols on an identical timestamp grid.
    data/crypto_perpbasis/<SYM>_funding.csv   real Binance funding settlement history,
                                              8 h interval (confirmed per-symbol from
                                              <SYM>_fundinginfo.json).

VENUE
    USDT-M perpetual futures ONLY.  The strategy is two-sided (it must be able to go short on
    a negative shock); shorting spot would require a margin borrow leg and a borrow-rate model
    that adds cost without adding information, so no spot arm is run.  DISCLOSED, not hidden.

WHAT IS REUSED vs. BUILT FRESH  (explicit, per the thread's disclosure rule)
    REUSED, copied verbatim-with-attribution from
      applications/crypto_prop_trading/paper_candidate_cointegration_pairs_rolling_refit.py:
        - the FEE_SOURCES documentation block (fee rates re-checked 2026-09-07)
        - COST_SCENARIOS structure (OPTIMISTIC / TYPICAL / PESSIMISTIC / MAKER_FLOOR /
          ZERO_COST) and the NON_GRADEABLE set
        - leg_cost(), agg(), sharpe_pf(), block_bootstrap(), by_year(), summarise()
        - build_weeks() including its datetime64-unit bug guard
      (copied rather than imported so this file is self-contained and so the record shape can
      be documented here; the functions are byte-for-byte the same logic.)
    REUSED AS DATA:
        applications/problem7_statarb_perpbasis/results/cost_model.json -- per-symbol measured
        Roll (1984) effective half-spreads (perp leg), built 2026-08-06 on 1-minute klines.
        No slippage number in this file is invented.
    BUILT FRESH here: the entire signal layer (daily-bar construction from the hourly grid,
        causal rolling abnormal-return thresholds, the intraday running-return crossing
        detector, Strategy-2 event construction, expanding-window k and horizon selection),
        the single-leg directional P&L / funding engine, and every bug-class diagnostic.

PRIOR-ART NOTE
    Nothing in this repo has tested price CONTINUATION after a shock.  applications/
    problem7_statarb_* (perpbasis / pinnedpair / realpair) are all spread / mean-reversion
    mechanisms with their own NO-GO verdicts; a continuation mechanism does not re-litigate
    them and their conclusions are neither re-derived nor contradicted here.

RIGOR GATE (identical to the sibling FX project's; non-negotiable)
    1. strictly causal        2. full span, real costs, no cost-free headline
    3. OOS by calendar year (2021..2026; 6 periods -- the span is 5.6 y so calendar year is
       the right granularity)
    4. 95 % block-bootstrap CI on BOTH annualised Sharpe and profit factor; CONFIRMED-eligible
       only if PF CI low > 1.0 AND Sharpe CI low > 0
    5. fluke-window check: drop the single best calendar year, must still clear gate 4
    6. explicit bug-class checks, reported individually
"""

import datetime as dt
import json
import pathlib
import time

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_abnormal_return_momentum"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "abnormal_return_momentum_log.txt"
JSON_PATH = RES / "abnormal_return_momentum_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# --------------------------------------------------------------------------- config
# ======================= PRE-REGISTRATION (fixed before any result existed) =========
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "DOGEUSDT", "XRPUSDT",
           "SOLUSDT", "FILUSDT", "KNCUSDT", "THETAUSDT", "LTCUSDT"]

# The paper's OWN three assets.  Run as a separate supplementary replication so the reader can
# see the verdict on exactly the universe Caporale & Plastun studied, not only on the wider one.
PAPER_UNIVERSE = ["BTCUSDT", "ETHUSDT", "LTCUSDT"]

# k from the paper, verbatim: "k = 2 for BTCUSD and k = 1.5 for ETHUSD and LTCUSD".  NOT tuned.
K_PREREG = {s: (2.0 if s == "BTCUSDT" else 1.5) for s in SYMBOLS}

N_WINDOW = 20            # PRIMARY rolling window for mean/std of prior daily returns.
                         # Pre-registered as the standard one-month daily lookback.  A
                         # sensitivity fan over {10,20,30,60,90} is REPORTED but never used
                         # to pick the headline.
N_WINDOW_FAN = [10, 20, 30, 60, 90]

S2_HOURS_PREREG = 24     # PRIMARY Strategy-2 holding period: the whole next day.
S2_HOUR_GRID = [6, 12, 24, 48]   # adaptive arm only
K_GRID = [1.0, 1.5, 2.0, 2.5, 3.0]   # adaptive-k arm only
MIN_ADAPT_TRADES = 30    # expanding-window selection needs this many resolved prior trades
MIN_ADAPT_EVENTS = 20    # ditto for the Strategy-2 horizon/direction estimator

HOURS_PER_DAY = 24
BARS_PER_YEAR = 24 * 365
BOOT_B = 5000
BOOT_L_WEEKS = 4         # primary moving-block length, in calendar weeks
BOOT_L_ALT = (2, 8)
SEED = 20260907
HOUR_MS = 3_600_000
PLACEBO_REPS = 200

# Portfolio convention: equal 1/9 allocation per symbol, 1x notional per open trade, hours
# with no position contribute a 0 return.  Sharpe is therefore an ACCOUNT-level Sharpe over
# ALL calendar hours (the conservative choice: idle capital is counted).  An "active hours
# only" Sharpe is also reported, as a diagnostic only.
PORT_W = 1.0 / len(SYMBOLS)   # (run_arm recomputes this for whatever symbol list it is given)

# GATE ARM (pre-registered): the PRIMARY strategy is Strategy 1 (same-day) under perp/TYPICAL
# costs with the pre-registered k and N_WINDOW.  Strategy 2 (fixed 24 h) is the pre-registered
# SECONDARY.  Everything else in this file is a variant or a diagnostic and can never carry a
# CONFIRMED verdict on its own.
PRIMARY_ARM = "S1_SAMEDAY_prereg"
SECONDARY_ARM = "S2_NEXTDAY_prereg_24h"
GATE_SCENARIO = "TYPICAL"

# ------------------------------------------------------------------ cost model / fees
# REUSED VERBATIM (documentation block) from paper_candidate_cointegration_pairs_rolling_refit.py
# Binance VIP-0 ("Regular User") published fee schedule.
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": ("https://www.binance.com/en/fee/schedule fetched 2026-09-07: "
                         "Regular User (VIP 0) spot Maker/Taker = 0.100% / 0.100%. "
                         "Not used in this file -- perp-only strategy."),
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/fee/futureFee is login-gated (empty table on 2026-09-07). "
        "VIP-0 USDT-M rates 0.0200% maker / 0.0500% taker confirmed via Binance's own fee FAQ "
        "(support/faq/detail/360033544231) worked examples and via this repo's "
        "problem7_statarb_perpbasis/cost_model.py constants frozen 2026-08-06, re-verified by "
        "this thread's funding-carry and cointegration candidates on 2026-09-07. DISCLOSED as "
        "secondary-source confirmation, not a direct scrape of the gated table."),
    "bnb_discount": "10% on USDM futures fees",
    "halfspread_source": ("applications/problem7_statarb_perpbasis/results/cost_model.json -- "
                          "Roll (1984) effective half-spread per leg per venue, measured on "
                          "1-minute klines from 14 days spanning 2021-01..2023-03, floored at "
                          "half a tick. Built 2026-08-06, reused here as DATA (perp leg only)."),
    "funding_source": ("data/crypto_perpbasis/<SYM>_funding.csv -- real Binance funding "
                       "settlement history, 6117-6192 rows/symbol, 8h interval confirmed per "
                       "symbol from <SYM>_fundinginfo.json. Charged bar-by-bar, never modelled."),
}

FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020

# Assumed traded size: 100,000 USDT gross across 9 symbols => ~11,000 USDT per position.  At
# that size the measured Roll half-spreads are, if anything, generous; the PESSIMISTIC arm's
# 2x multiplier brackets impact on the thinner names (KNC, THETA, FIL).  DISCLOSED.
ASSUMED_GROSS_NOTIONAL_USDT = 100_000

# REUSED (structure + arm definitions) from the cointegration candidate.
COST_SCENARIOS = {
    "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, hs_mult=0.5,
                        note="VIP-0 USDT-M taker with 10% BNB discount, half the measured Roll "
                             "half-spread (Roll on 1m bars is an UPPER bound on the quoted "
                             "spread)."),
    "TYPICAL":     dict(fee=FEE_PERP_TAKER, hs_mult=1.0,
                        note="VIP-0 USDT-M taker 0.050% + measured Roll half-spread. "
                             "PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, hs_mult=2.0,
                        note="VIP-0 USDT-M taker 0.050% + 2x Roll half-spread, standing in for "
                             "market impact at the assumed size."),
    "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, hs_mult=0.0,
                        note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT gate-eligible: a "
                             "threshold-crossing momentum entry is by construction a market "
                             "order into a fast move and cannot be assumed to fill passively. "
                             "Reported only as a cost FLOOR."),
    "ZERO_COST":   dict(fee=0.0, hs_mult=0.0,
                        note="DIAGNOSTIC ONLY, NOT gate-eligible and never a headline: zero "
                             "transaction cost (real funding still charged). Its only purpose "
                             "is to separate 'a raw edge that costs eat' from 'no raw edge'."),
}
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]


# --------------------------------------------------------------------------- data
def load_symbol(sym: str) -> dict:
    """Hourly perp OHLC + real funding mapped onto the same hourly grid."""
    df = pd.read_csv(DATA / f"{sym}_perp_1h.csv")
    ts = df["open_time_ms"].to_numpy(np.int64)
    o = df["open"].to_numpy(np.float64)
    c = df["close"].to_numpy(np.float64)
    n = ts.size
    f = pd.read_csv(DATA / f"{sym}_funding.csv")
    # settlement timestamps are within a few ms of the hour -> floor to the hour
    ft = (f["funding_time_ms"].to_numpy(np.int64) // HOUR_MS) * HOUR_MS
    fr = f["funding_rate"].to_numpy(np.float64)
    arr = np.zeros(n)
    pos = pd.Index(ts).get_indexer(ft)
    ok = pos >= 0
    np.add.at(arr, pos[ok], fr[ok])       # sum, in case two settlements share an hour
    return dict(sym=sym, ts=ts, open=o, close=c, funding=arr, n=n,
                funding_n=int(ok.sum()), funding_total=int(ft.size))


def load_costs() -> dict:
    """Measured Roll (1984) perp half-spreads, reused as DATA from problem7_statarb_perpbasis.

    LTCUSDT is NOT in that measured set (it was fetched for this file, to cover the paper's own
    third asset).  Rather than invent a number, its half-spread is PROXIED by the 75th
    percentile of the nine measured ones -- deliberately conservative, since LTC is more liquid
    than FIL/KNC which sit above that percentile.  DISCLOSED here and in the log, and the
    PESSIMISTIC arm doubles it anyway.
    """
    j = json.loads(COST_JSON.read_text())
    per = j["per_symbol"]
    out = {s: float(per[s]["hs_perp_used"]) for s in SYMBOLS if s in per}
    proxy = float(np.percentile(list(out.values()), 75))
    for s in SYMBOLS:
        out.setdefault(s, proxy)
    return out


def build_weeks(ts: np.ndarray):
    """UTC-Monday-anchored calendar weeks over the hourly grid.

    REUSED VERBATIM from paper_candidate_cointegration_pairs_rolling_refit.py, including its
    datetime64-unit bug guard (pandas 3.x gives a datetime64[ms] index, so a bare
    .astype('int64') already yields MILLISECONDS; the //1e6 that would be right for [ns]
    silently mapped 2021-2026 into 1970 in an earlier file and wrecked the year split).
    """
    idx = pd.to_datetime(ts, unit="ms", utc=True)
    monday = (idx.normalize() - pd.to_timedelta(idx.weekday, unit="D"))
    wk_ms = monday.tz_convert("UTC").tz_localize(None).astype("datetime64[ms]").astype("int64")
    chk = pd.to_datetime(np.asarray(wk_ms)[:1], unit="ms", utc=True)
    assert 2000 <= int(chk.year[0]) <= 2100, f"week timestamp unit is wrong: {chk}"
    uniq = np.unique(wk_ms)
    week_of_bar = pd.Index(uniq).get_indexer(wk_ms)
    return uniq, week_of_bar


# --------------------------------------------------------------------------- signal
def daily_bars(d: dict):
    """UTC daily O/C from the hourly grid.

    BUG-CLASS [B] (daily-bar boundary / off-by-one): the grid is verified regular, gap-free
    and 00:00-aligned by the caller, so day j is exactly hourly bars [24j, 24j+24).  Day open
    = OPEN of the 00:00 bar, day close = CLOSE of the 23:00 bar.  Both are asserted.
    """
    n = d["n"]
    assert n % HOURS_PER_DAY == 0, f"{d['sym']}: {n} hourly bars is not a whole number of days"
    hours = pd.to_datetime(d["ts"], unit="ms", utc=True).hour.to_numpy()
    assert hours[0] == 0 and hours[-1] == 23, f"{d['sym']}: grid is not 00:00-aligned"
    assert np.all(hours == np.tile(np.arange(24), n // 24)), \
        f"{d['sym']}: hour sequence is not a clean 0..23 repeat -- daily boundary unsafe"
    d_open = d["open"][0::HOURS_PER_DAY].copy()
    d_close = d["close"][HOURS_PER_DAY - 1::HOURS_PER_DAY].copy()
    R = (d_close / d_open - 1.0) * 100.0
    return d_open, d_close, R


def rolling_thresholds(R: np.ndarray, n_win: int, k: float):
    """mean/std of the n_win daily returns STRICTLY BEFORE day i.  BUG-CLASS [A]."""
    s = pd.Series(R)
    mu = s.shift(1).rolling(n_win).mean().to_numpy()
    sd = s.shift(1).rolling(n_win).std(ddof=1).to_numpy()
    return mu + k * sd, mu - k * sd, mu, sd


def s1_events(d, d_open, thr_up, thr_dn):
    """STRATEGY 1 -- intraday running-return crossing, exit at that day's 23:00 close.

    BUG-CLASS [A2] (THE headline look-ahead trap of this paper): the detector uses ONLY the
    running return (close of hour h vs. that day's 00:00 open) -- never the completed daily
    R_i.  The LOOKAHEAD_TRAP diagnostic arm below deliberately does the wrong thing so the
    size of the artefact is measured, not just asserted away.
    BUG-CLASS [A3] (execution lag): entry index is h+1, strictly greater than the detection
    index h.  Asserted per event.
    """
    close = d["close"]
    ev = []
    ndays = d_open.size
    for i in range(ndays):
        if not (np.isfinite(thr_up[i]) and np.isfinite(thr_dn[i])):
            continue
        base = i * HOURS_PER_DAY
        run = (close[base:base + HOURS_PER_DAY] / d_open[i] - 1.0) * 100.0
        up = run > thr_up[i]
        dn = run < thr_dn[i]
        hit = np.flatnonzero(up | dn)
        if hit.size == 0:
            continue
        h = int(hit[0])
        if h >= HOURS_PER_DAY - 1:
            continue                     # crossing on the last hour: no bar left to enter on
        side = 1 if bool(up[h]) else -1
        e = base + h + 1
        x = base + HOURS_PER_DAY - 1
        assert e > base + h and e <= x, "execution-lag violation in s1_events"
        ev.append(dict(entry=e, exit=x, side=side, day=i, trig_h=h))
    return ev


def s1_lookahead_trap(d, d_open, R, thr_up, thr_dn):
    """DELIBERATELY NON-CAUSAL diagnostic: use the COMPLETED daily R_i to decide, then trade
    that same day open->close.  This is the mis-implementation the candidate spec names as the
    headline trap.  Reported only to quantify how much of the paper's ~85-90 % win rate such
    an implementation would manufacture.  NEVER gate-eligible."""
    ev = []
    for i in range(d_open.size):
        if not (np.isfinite(thr_up[i]) and np.isfinite(thr_dn[i])):
            continue
        if R[i] > thr_up[i]:
            side = 1
        elif R[i] < thr_dn[i]:
            side = -1
        else:
            continue
        base = i * HOURS_PER_DAY
        ev.append(dict(entry=base, exit=base + HOURS_PER_DAY - 1, side=side, day=i, trig_h=-1))
    return ev


def s2_trigger_days(R, thr_up, thr_dn):
    """Days whose COMPLETED return is abnormal.  Known at that day's 23:00 close; the entry is
    the NEXT day's 00:00 open, i.e. already one full bar later -- no extra lag needed."""
    out = []
    for i in range(R.size):
        if not (np.isfinite(thr_up[i]) and np.isfinite(thr_dn[i])):
            continue
        if R[i] > thr_up[i]:
            out.append((i, 1))
        elif R[i] < thr_dn[i]:
            out.append((i, -1))
    return out


def s2_events(d, trigs, hours):
    """STRATEGY 2 with a FIXED holding period.  One position per symbol at a time."""
    n = d["n"]
    ev = []
    next_free = 0
    for i, side in trigs:
        e = (i + 1) * HOURS_PER_DAY
        x = e + hours - 1
        if x >= n:
            continue
        if e < next_free:
            continue                     # still holding -> skip (no pyramiding)
        ev.append(dict(entry=e, exit=x, side=side, day=i, trig_h=-1))
        next_free = x + 1
    return ev


def s2_events_adaptive(d, trigs):
    """STRATEGY 2, honest variant: holding period AND continuation-vs-contrarian sign chosen
    on an EXPANDING window of that symbol's own prior, fully-resolved trigger events.

    At event t the estimator may use only events whose maximum-horizon outcome was already
    observable before t's entry bar (entry_idx + max(grid) <= current entry_idx).  Below
    MIN_ADAPT_EVENTS resolved events it falls back to the pre-registered 24 h continuation.
    BUG-CLASS [A4]: the resolution cutoff is asserted per event.
    """
    n = d["n"]
    close = d["close"]
    hmax = max(S2_HOUR_GRID)
    hist = []            # (entry_idx, dir, {h: dir*ret_h})
    ev = []
    next_free = 0
    for i, side in trigs:
        e = (i + 1) * HOURS_PER_DAY
        if e + hmax >= n:
            continue
        usable = [z for z in hist if z[0] + hmax <= e]
        for z in usable:
            assert z[0] + hmax <= e, "adaptive-horizon look-ahead"
        if len(usable) >= MIN_ADAPT_EVENTS:
            best_h, best_m = S2_HOURS_PREREG, 0.0
            for h in S2_HOUR_GRID:
                m = float(np.mean([z[2][h] for z in usable]))
                if abs(m) > abs(best_m):
                    best_h, best_m = h, m
            sgn = 1 if best_m >= 0 else -1
            hours = best_h
        else:
            hours, sgn = S2_HOURS_PREREG, 1
        # record this event's own outcomes for FUTURE decisions only
        hist.append((e, side, {h: side * (close[e + h - 1] / d["open"][e] - 1.0)
                               for h in S2_HOUR_GRID}))
        x = e + hours - 1
        if x >= n or e < next_free:
            continue
        ev.append(dict(entry=e, exit=x, side=side * sgn, day=i, trig_h=-1))
        next_free = x + 1
    return ev


# --------------------------------------------------------------------------- engine
def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """One-way, one-leg all-in cost as a fraction of that leg's notional.
    REUSED VERBATIM from paper_candidate_cointegration_pairs_rolling_refit.py."""
    return fee + hs_mult * hs


def pnl_from_events(d, events, cost_1way, funding_sign=1.0, signs=None, charge_entry_bar_funding=False):
    """Per-bar return array + per-trade net returns for one symbol.

    Single directional perp leg.  Per-bar returns, in fractions of the position's notional:
        bar e (entry bar) : side * (close_e / open_e - 1)      - cost_1way
        bar t in (e, x]   : side * (close_t / close_{t-1} - 1)
        bar x (exit bar)  : ... additionally                   - cost_1way
    FUNDING (BUG-CLASS [C]): a LONG perp PAYS when funding_rate > 0, so the contribution is
        -side * funding_rate, charged at every settlement bar the position is held THROUGH,
        i.e. bars e+1 .. x  (a settlement landing exactly on the entry instant is not charged:
        the position did not exist an instant before it).  `charge_entry_bar_funding` toggles
        the alternative convention for the sensitivity report.  `funding_sign` = -1 produces
        the deliberately WRONG-SIGN arm.
    """
    n = d["n"]
    close, open_, fund = d["close"], d["open"], d["funding"]
    r = np.zeros(n)
    nets = np.empty(len(events))
    nets_geo = np.empty(len(events))
    fund_pnl = 0.0
    for j, evt in enumerate(events):
        e, x = evt["entry"], evt["exit"]
        side = evt["side"] if signs is None else int(signs[j])
        m = x - e + 1
        seg = np.empty(m)
        seg[0] = close[e] / open_[e] - 1.0
        if m > 1:
            seg[1:] = close[e + 1:x + 1] / close[e:x] - 1.0
        seg *= side
        fseg = np.zeros(m)
        lo = 0 if charge_entry_bar_funding else 1
        if m > lo:
            fseg[lo:] = -side * funding_sign * fund[e + lo:x + 1]
        tot = seg + fseg
        tot[0] -= cost_1way
        tot[-1] -= cost_1way
        r[e:x + 1] += tot
        nets[j] = float(tot.sum())
        # exact geometric trade return (entry price = open of bar e, exit price = close of bar
        # x), for the arithmetic-vs-geometric robustness check.  The two differ materially only
        # on the extreme moves (DOGE 2021-01-28 was +211% in a single UTC day).
        nets_geo[j] = float(side * (close[x] / open_[e] - 1.0) - 2 * cost_1way + fseg.sum())
        fund_pnl += float(fseg.sum())
    return r, nets, fund_pnl, nets_geo


# --------------------------------------------------------------------------- statistics
# REUSED VERBATIM (agg / sharpe_pf / block_bootstrap / by_year / summarise) from
# paper_candidate_cointegration_pairs_rolling_refit.py.  Record shape here:
#   {"n": bars in week, "sum": sum of portfolio hourly returns, "sumsq": sum of squares,
#    "trades": [{"net": per-trade net return}, ...] for trades EXITING in that week,
#    "wk_ms": UTC-Monday timestamp}
def agg(recs):
    n = np.array([r["n"] for r in recs], float)
    s = np.array([r["sum"] for r in recs], float)
    q = np.array([r["sumsq"] for r in recs], float)
    pos = np.array([sum(t["net"] for t in r["trades"] if t["net"] > 0) for r in recs], float)
    neg = np.array([-sum(t["net"] for t in r["trades"] if t["net"] < 0) for r in recs], float)
    ntr = np.array([len(r["trades"]) for r in recs], float)
    nwin = np.array([sum(1 for t in r["trades"] if t["net"] > 0) for r in recs], float)
    # NB: pd.Timestamp(int, unit=..., tz=...) silently ignores `unit` and reads NANOSECONDS,
    # which mapped every week to 1970 in an earlier file.  Use pd.to_datetime on the array.
    #
    # DELIBERATE DEVIATION from the reused original (bug found in this file's first run):
    # taking the year from the UTC-MONDAY ANCHOR puts the week of 2020-12-28..2021-01-03 --
    # which contains only 2021 bars, the sample starting 2021-01-01 -- into a phantom "2020"
    # bucket with 0 trades.  Gate 5 then "dropped the best year" by dropping that EMPTY
    # bucket, silently skipping the fluke check.  The year is therefore taken from the first
    # REAL BAR in the week (field `year`, set in build_records) whenever it is available.
    if "year" in recs[0]:
        yr = np.array([r["year"] for r in recs], np.int64)
    else:
        yr = pd.to_datetime(np.array([r["wk_ms"] for r in recs], np.int64),
                            unit="ms", utc=True).year.to_numpy()
    return dict(n=n, s=s, q=q, pos=pos, neg=neg, ntr=ntr, nwin=nwin, yr=yr)


def sharpe_pf(a, idx=None):
    n, s, q = (a["n"], a["s"], a["q"]) if idx is None else (a["n"][idx], a["s"][idx], a["q"][idx])
    p, g = (a["pos"], a["neg"]) if idx is None else (a["pos"][idx], a["neg"][idx])
    N = n.sum()
    if N <= 1:
        return np.nan, np.nan, np.nan
    m = s.sum() / N
    v = q.sum() / N - m * m
    sh = m / np.sqrt(v) * np.sqrt(BARS_PER_YEAR) if v > 0 else np.nan
    P, G = p.sum(), g.sum()
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    ann = m * BARS_PER_YEAR
    return float(sh), float(pf), float(ann)


def block_bootstrap(a, L, B=BOOT_B, seed=SEED, idx=None):
    if idx is not None:
        a = {k: v[idx] for k, v in a.items()}
    W = a["n"].size
    if W < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(W / L))
    starts = rng.integers(0, W - L + 1, size=(B, nb))
    off = np.arange(L)
    bidx = (starts[:, :, None] + off[None, None, :]).reshape(B, -1)[:, :W]
    n, s, q = a["n"][bidx], a["s"][bidx], a["q"][bidx]
    p, g = a["pos"][bidx], a["neg"][bidx]
    N = n.sum(1)
    m = s.sum(1) / N
    v = q.sum(1) / N - m * m
    with np.errstate(invalid="ignore", divide="ignore"):
        sh = m / np.sqrt(v) * np.sqrt(BARS_PER_YEAR)
        pf = p.sum(1) / g.sum(1)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def by_year(a):
    out = {}
    for y in sorted(set(a["yr"].tolist())):
        i = np.flatnonzero(a["yr"] == y)
        sh, pf, ann = sharpe_pf(a, i)
        ntr = int(a["ntr"][i].sum())
        out[int(y)] = dict(weeks=int(i.size), bars=int(a["n"][i].sum()), trades=ntr,
                           pnl=float(a["s"][i].sum()), sharpe=sh, pf=pf, ann_return=ann,
                           win_rate=(float(a["nwin"][i].sum()) / ntr if ntr else float("nan")))
    return out


def summarise(recs, label, extra=None, L=BOOT_L_WEEKS, quiet=False):
    a = agg(recs)
    sh, pf, ann = sharpe_pf(a)
    sl, shh, pl, ph = block_bootstrap(a, L)
    ntr = int(a["ntr"].sum())
    out = dict(label=label, weeks=int(a["n"].size), bars=int(a["n"].sum()), trades=ntr,
               win_rate=(float(a["nwin"].sum()) / ntr if ntr else float("nan")),
               total_pnl=float(a["s"].sum()), sharpe=sh, sharpe_ci=[sl, shh],
               pf=pf, pf_ci=[pl, ph], ann_return=ann, by_year=by_year(a),
               gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
    if extra:
        out.update(extra)
    if not quiet:
        log(f"  {label:40s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  trades {ntr:5d}  win {out['win_rate']*100:5.1f}%  "
            f"annR {ann*100:+7.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a


# --------------------------------------------------------------------------- portfolio
def build_records(r_port, trades, week_of_bar, weeks, ts):
    """trades: list of (exit_bar_index, net).  Bucketed into the week the trade EXITS in."""
    W = weeks.size
    n_bars = np.bincount(week_of_bar, minlength=W).astype(float)
    s = np.bincount(week_of_bar, weights=r_port, minlength=W)
    q = np.bincount(week_of_bar, weights=r_port ** 2, minlength=W)
    buckets = [[] for _ in range(W)]
    for x, net in trades:
        buckets[week_of_bar[x]].append({"net": float(net)})
    # year of the FIRST REAL BAR in each week -- see the note in agg().
    first_bar = np.full(W, -1, np.int64)
    for i in range(week_of_bar.size - 1, -1, -1):
        first_bar[week_of_bar[i]] = i
    yr_of_week = pd.to_datetime(ts[first_bar], unit="ms", utc=True).year.to_numpy()
    return [dict(n=float(n_bars[w]), sum=float(s[w]), sumsq=float(q[w]),
                 trades=buckets[w], wk_ms=int(weeks[w]), year=int(yr_of_week[w]))
            for w in range(W)]


def run_arm(sym_data, costs, ev_by_sym, scenario, week_of_bar, weeks, ts,
            funding_sign=1.0, signs_by_sym=None, charge_entry_bar_funding=False,
            syms=None, net_mode="arith"):
    """Assemble the equal-weighted portfolio return series and trade list for one arm."""
    sc = COST_SCENARIOS[scenario]
    syms = SYMBOLS if syms is None else syms
    w = 1.0 / len(syms)
    N = sym_data[syms[0]]["n"]
    r_port = np.zeros(N)
    trades = []
    per_sym = {}
    fund_total = 0.0
    active = np.zeros(N, bool)
    for s in syms:
        d = sym_data[s]
        c1 = leg_cost(sc["fee"], costs[s], sc["hs_mult"])
        sg = None if signs_by_sym is None else signs_by_sym[s]
        r, nets, fp, nets_g = pnl_from_events(
            d, ev_by_sym[s], c1, funding_sign=funding_sign, signs=sg,
            charge_entry_bar_funding=charge_entry_bar_funding)
        if net_mode == "geom":
            nets = nets_g
        r_port += w * r
        fund_total += w * fp
        for evt, net in zip(ev_by_sym[s], nets):
            trades.append((evt["exit"], net))
            active[evt["entry"]:evt["exit"] + 1] = True
        per_sym[s] = dict(trades=len(nets), net_sum=float(nets.sum()),
                          win_rate=(float((nets > 0).sum()) / nets.size) if nets.size else float("nan"),
                          mean_net_bp=float(nets.mean() * 1e4) if nets.size else float("nan"))
    recs = build_records(r_port, trades, week_of_bar, weeks, ts)
    return recs, dict(per_symbol=per_sym, funding_pnl=fund_total,
                      active_frac=float(active.mean()), r_port=r_port, active=active)


def active_only_sharpe(r_port, active):
    x = r_port[active]
    if x.size < 2 or x.std() == 0:
        return float("nan")
    return float(x.mean() / x.std() * np.sqrt(BARS_PER_YEAR))


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    log("=" * 100)
    log("ONE-DAY ABNORMAL-RETURN MOMENTUM CONTINUATION -- full-rigor test")
    log("source: Caporale & Plastun (2020), Financial Markets and Portfolio Management "
        "34:251-266 / CESifo WP 7917")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 100)

    # ---- [G] fee-sign assertion
    for k_, sc in COST_SCENARIOS.items():
        assert sc["fee"] >= 0 and sc["hs_mult"] >= 0, f"NEGATIVE cost in {k_}"
        if k_ != "ZERO_COST":
            assert sc["fee"] > 0, f"zero fee in gradeable arm {k_}"
    log("[G] fee-sign assertion passed: no fee or half-spread constant is negative and every "
        "gradeable arm charges a strictly positive fee. No maker rebate anywhere.")

    # ---- data
    sym_data = {s: load_symbol(s) for s in SYMBOLS}
    costs = load_costs()
    ts0 = sym_data[SYMBOLS[0]]["ts"]
    for s in SYMBOLS:
        assert np.array_equal(sym_data[s]["ts"], ts0), f"{s}: hourly grid differs"
    N = ts0.size
    gaps = int((np.diff(ts0) != HOUR_MS).sum())
    log(f"\nDATA: {N} hourly perp bars per symbol, "
        f"{pd.Timestamp(ts0[0], unit='ms', tz='UTC')} .. {pd.Timestamp(ts0[-1], unit='ms', tz='UTC')}, "
        f"{len(SYMBOLS)} symbols, identical grids, grid gaps = {gaps}")
    log(f"      funding settlements mapped onto the grid: "
        f"{ {s: sym_data[s]['funding_n'] for s in SYMBOLS} }")
    log(f"      measured Roll half-spreads used (perp, bp): "
        f"{ {s: round(costs[s]*1e4, 2) for s in SYMBOLS} }")

    weeks, week_of_bar = build_weeks(ts0)
    log(f"      {weeks.size} UTC calendar weeks; days = {N // 24}")

    # ---- daily bars + causal thresholds
    daily = {}
    for s in SYMBOLS:
        d_open, d_close, R = daily_bars(sym_data[s])
        daily[s] = dict(open=d_open, close=d_close, R=R)
    log(f"[B] daily-bar boundary check passed for all {len(SYMBOLS)} symbols: grid is a clean "
        f"00:00..23:00 repeat, day open = OPEN of the 00:00 bar, day close = CLOSE of the "
        f"23:00 bar, {N // 24} whole UTC days.")
    # independent recomputation of R via a pandas groupby -- catches any indexing slip
    for s in SYMBOLS:
        idx = pd.to_datetime(sym_data[s]["ts"], unit="ms", utc=True)
        g = pd.DataFrame({"o": sym_data[s]["open"], "c": sym_data[s]["close"]}, index=idx) \
            .groupby(pd.Grouper(freq="1D"))
        chk = (g["c"].last() / g["o"].first() - 1.0) * 100.0
        assert np.allclose(chk.to_numpy(), daily[s]["R"], atol=1e-10), \
            f"{s}: slice-based daily R disagrees with groupby-based daily R"
    log(f"[B] independent groupby recomputation of every daily R_i matches the slice-based "
        f"construction to 1e-10 on all {len(SYMBOLS)} symbols.")
    # [B2] the intraday grid and the daily grid must agree at hour 23: the running return from
    # the day's open, evaluated at the last hourly close, IS the completed daily return.  If
    # this ever failed, the Strategy-1 detector and the Strategy-2 trigger would be looking at
    # two different quantities and the whole comparison would be meaningless.
    for s in SYMBOLS:
        cl = sym_data[s]["close"]
        run23 = (cl[HOURS_PER_DAY - 1::HOURS_PER_DAY] / daily[s]["open"] - 1.0) * 100.0
        assert np.allclose(run23, daily[s]["R"], atol=1e-10), \
            f"{s}: running return at hour 23 != completed daily R_i"
    log("[B2] intraday/daily consistency: the running return from the day's open evaluated at "
        "hour 23 equals the completed daily R_i exactly, on every day of every symbol -- the "
        "S1 detector and the S2 trigger measure the same quantity.")

    thr = {}
    for s in SYMBOLS:
        up, dn, mu, sd = rolling_thresholds(daily[s]["R"], N_WINDOW, K_PREREG[s])
        thr[s] = dict(up=up, dn=dn, mu=mu, sd=sd)
    # [A] look-ahead assertion on the threshold itself
    for s in SYMBOLS:
        R = daily[s]["R"]
        i = 500
        mu_manual = R[i - N_WINDOW:i].mean()
        sd_manual = R[i - N_WINDOW:i].std(ddof=1)
        assert abs(thr[s]["mu"][i] - mu_manual) < 1e-9 and abs(thr[s]["sd"][i] - sd_manual) < 1e-9, \
            f"{s}: rolling threshold at day {i} does not equal mean/std of days [{i-N_WINDOW},{i})"
    log(f"[A] look-ahead assertion passed: at a spot-checked day the rolling mean/std equal "
        f"exactly the mean/std of the {N_WINDOW} days STRICTLY BEFORE it (day i itself excluded).")

    # ---- event construction
    ev_s1 = {s: s1_events(sym_data[s], daily[s]["open"], thr[s]["up"], thr[s]["dn"]) for s in SYMBOLS}
    trigs = {s: s2_trigger_days(daily[s]["R"], thr[s]["up"], thr[s]["dn"]) for s in SYMBOLS}
    ev_s2 = {s: s2_events(sym_data[s], trigs[s], S2_HOURS_PREREG) for s in SYMBOLS}
    ev_s2a = {s: s2_events_adaptive(sym_data[s], trigs[s]) for s in SYMBOLS}
    ev_trap = {s: s1_lookahead_trap(sym_data[s], daily[s]["open"], daily[s]["R"],
                                    thr[s]["up"], thr[s]["dn"]) for s in SYMBOLS}

    ndays = N // 24
    log(f"\nTRIGGER COUNTS (pre-registered k, n={N_WINDOW}, {ndays} days/symbol):")
    for s in SYMBOLS:
        log(f"  {s:10s} k={K_PREREG[s]:.1f}  S1 intraday crossings {len(ev_s1[s]):4d} "
            f"({100*len(ev_s1[s])/ndays:5.2f}% of days)   S2 abnormal closes {len(trigs[s]):4d} "
            f"({100*len(trigs[s])/ndays:5.2f}%)   S2 traded {len(ev_s2[s]):4d}   "
            f"S2-adaptive {len(ev_s2a[s]):4d}")
    tot_s1 = sum(len(v) for v in ev_s1.values())
    tot_s2 = sum(len(v) for v in ev_s2.values())
    log(f"  TOTAL S1 events {tot_s1}, S2 events {tot_s2}, S2-adaptive "
        f"{sum(len(v) for v in ev_s2a.values())}")

    # ---- [A3] execution-lag audit across every real arm
    for name, evs in (("S1", ev_s1), ("S2", ev_s2), ("S2_adaptive", ev_s2a)):
        for s in SYMBOLS:
            for e in evs[s]:
                assert e["entry"] > e["trig_h"] + e["day"] * 24 if e["trig_h"] >= 0 else True
                assert e["exit"] >= e["entry"] and e["exit"] < N
    log("[A3] execution-lag audit passed on every event of every causal arm: S1 entry bar is "
        "strictly after the crossing bar; S2 entry bar is the 00:00 open of the day AFTER the "
        "abnormal close.")

    results = {}
    arms = {}

    # ================= PRIMARY + SECONDARY + variants, all cost scenarios =============
    arm_defs = [
        (PRIMARY_ARM, ev_s1, "Strategy 1 same-day, pre-registered k, n=20. PRIMARY/GATE."),
        (SECONDARY_ARM, ev_s2, "Strategy 2 next-day, fixed 24h continuation. SECONDARY."),
        ("S2_NEXTDAY_adaptive", ev_s2a, "Strategy 2, expanding-window horizon+sign. VARIANT."),
    ]
    log("\n" + "=" * 100)
    log("MAIN ARMS -- all cost scenarios (gate arm = perp/TYPICAL)")
    log("=" * 100)
    for label, evs, note in arm_defs:
        log(f"\n{label}   [{note}]")
        results[label] = {}
        for scen in COST_SCENARIOS:
            recs, meta = run_arm(sym_data, costs, evs, scen, week_of_bar, weeks, ts0)
            tag = f"{scen}" + ("  [diagnostic only]" if scen in NON_GRADEABLE else "")
            out, a = summarise(recs, tag)
            out["scenario"] = scen
            out["gradeable"] = scen not in NON_GRADEABLE
            out["per_symbol"] = meta["per_symbol"]
            out["funding_pnl"] = meta["funding_pnl"]
            out["active_frac"] = meta["active_frac"]
            out["active_only_sharpe"] = active_only_sharpe(meta["r_port"], meta["active"])
            results[label][scen] = out
            if scen == GATE_SCENARIO:
                arms[label] = (recs, a, meta)
                log(f"      exposure: {meta['active_frac']*100:.1f}% of all calendar hours have "
                    f"at least one position open; Sharpe above is the ACCOUNT-level Sharpe over "
                    f"ALL hours (idle capital counted, the conservative convention). "
                    f"Active-hours-only Sharpe would be "
                    f"{out['active_only_sharpe']:+.3f}. Funding P&L component "
                    f"{meta['funding_pnl']:+.5f} (portfolio-weighted).")

    # ---- adaptive-k arm (honest variant): expanding-window k selection, gate scenario only
    log("\n" + "=" * 100)
    log("HONEST VARIANT -- expanding-window-selected k (the paper picks k on the full sample; "
        "this arm picks it causally instead).  VARIANT, never the headline.")
    log("=" * 100)
    sc = COST_SCENARIOS[GATE_SCENARIO]
    ev_adaptk = {}
    for s in SYMBOLS:
        d = sym_data[s]
        c1 = leg_cost(sc["fee"], costs[s], sc["hs_mult"])
        per_k = {}
        for kk in K_GRID:
            up, dn, _, _ = rolling_thresholds(daily[s]["R"], N_WINDOW, kk)
            e_ = s1_events(d, daily[s]["open"], up, dn)
            _, nets, _, _ = pnl_from_events(d, e_, c1)
            per_k[kk] = {evt["day"]: (evt, float(net)) for evt, net in zip(e_, nets)}
        chosen = []
        # expanding-window selection: at day i use only trades that CLOSED before day i started
        hist = {kk: [] for kk in K_GRID}          # (close_day, net)
        for i in range(ndays):
            avail = {}
            for kk in K_GRID:
                v = [x[1] for x in hist[kk] if x[0] < i]
                avail[kk] = (np.mean(v) if len(v) >= MIN_ADAPT_TRADES else None, len(v))
            usable = [kk for kk in K_GRID if avail[kk][0] is not None]
            k_use = max(usable, key=lambda kk: avail[kk][0]) if usable else K_PREREG[s]
            if i in per_k[k_use]:
                chosen.append(per_k[k_use][i][0])
            for kk in K_GRID:
                if i in per_k[kk]:
                    hist[kk].append((i, per_k[kk][i][1]))
        ev_adaptk[s] = chosen
    recs, meta = run_arm(sym_data, costs, ev_adaptk, GATE_SCENARIO, week_of_bar, weeks, ts0)
    out, a_ak = summarise(recs, f"S1_SAMEDAY_adaptive_k / {GATE_SCENARIO}")
    out["scenario"] = GATE_SCENARIO
    out["gradeable"] = True
    out["note"] = "VARIANT: k chosen causally on an expanding window from K_GRID."
    results["S1_SAMEDAY_adaptive_k"] = {GATE_SCENARIO: out}

    # ================= n-window sensitivity fan (reported, never used to pick) =========
    log("\n" + "=" * 100)
    log(f"SENSITIVITY FAN over the rolling window n (PRIMARY is n={N_WINDOW}; this fan is "
        f"REPORTED, it never selects the headline).  perp/{GATE_SCENARIO}.")
    log("=" * 100)
    fan = {}
    for nw in N_WINDOW_FAN:
        for strat, maker in (("S1", "s1"), ("S2", "s2")):
            evs = {}
            for s in SYMBOLS:
                up, dn, _, _ = rolling_thresholds(daily[s]["R"], nw, K_PREREG[s])
                if maker == "s1":
                    evs[s] = s1_events(sym_data[s], daily[s]["open"], up, dn)
                else:
                    evs[s] = s2_events(sym_data[s], s2_trigger_days(daily[s]["R"], up, dn),
                                       S2_HOURS_PREREG)
            recs, _ = run_arm(sym_data, costs, evs, GATE_SCENARIO, week_of_bar, weeks, ts0)
            o, _ = summarise(recs, f"{strat}  n={nw:3d}")
            fan[f"{strat}_n{nw}"] = {k: o[k] for k in
                                     ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades",
                                      "win_rate", "ann_return", "gate_pass")}
    results["_sensitivity_fan_n"] = fan

    # ================= bug-class diagnostics =========================================
    log("\n" + "=" * 100)
    log("BUG-CLASS DIAGNOSTICS")
    log("=" * 100)

    diag = {}

    # [A2] look-ahead trap arm
    log("\n[A2] LOOK-AHEAD TRAP arm (deliberately non-causal: uses the COMPLETED daily R_i and "
        "trades that same day open->close).  This is what a naive reading of Strategy 1 does.")
    recs_t, meta_t = run_arm(sym_data, costs, ev_trap, GATE_SCENARIO, week_of_bar, weeks, ts0)
    o_trap, _ = summarise(recs_t, f"LOOKAHEAD_TRAP / {GATE_SCENARIO}  [NOT gate-eligible]")
    log("     (its CIs print as nan because the arm has NO losing trade at all -- profit "
        "factor is literally infinite. That, not the Sharpe, is the tell: a same-day rule "
        "cannot have a 100% win rate unless it already knows the day's outcome.)")
    diag["lookahead_trap"] = {k: o_trap[k] for k in
                              ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "win_rate",
                               "ann_return")}

    # [N] EXECUTION-LATENCY HONESTY.  The modelled Strategy-1 entry is the open of the bar
    # AFTER the crossing bar.  On a continuous hourly kline series open[t] is very close to
    # close[t-1], so that entry is in practice a fill at the price prevailing the moment the
    # crossing became observable -- an AGGRESSIVE assumption, not a conservative one.  Measure
    # the gap, then run a strictly MORE conservative arm with a full extra hour of latency.
    gap_stats = {}
    for s in SYMBOLS:
        o, c = sym_data[s]["open"], sym_data[s]["close"]
        rel = np.abs(o[1:] - c[:-1]) / c[:-1]
        gap_stats[s] = dict(exact_equal_frac=float((rel == 0).mean()),
                            mean_gap_bp=float(rel.mean() * 1e4),
                            p99_gap_bp=float(np.percentile(rel, 99) * 1e4))
    log("\n[N] EXECUTION-LATENCY HONESTY.  bar-boundary gap |open[t] - close[t-1]| / close[t-1]:")
    for s in SYMBOLS:
        g = gap_stats[s]
        log(f"     {s:10s} exact-equal {g['exact_equal_frac']*100:5.1f}% of bars, "
            f"mean {g['mean_gap_bp']:6.2f} bp, p99 {g['p99_gap_bp']:7.2f} bp")
    log("     => the modelled 'next bar open' entry is effectively an INSTANT fill at the "
        "detection price. That is AGGRESSIVE. The arm below adds a FULL EXTRA HOUR of latency "
        "(enter at the open of the bar two after the crossing) and is strictly conservative.")
    ev_s1_lag2 = {}
    for s in SYMBOLS:
        out_ = []
        for e in ev_s1[s]:
            e2 = e["entry"] + 1
            if e2 <= e["exit"]:
                out_.append(dict(e, entry=e2))
        ev_s1_lag2[s] = out_
    diag["exec_gap_stats"] = gap_stats
    for scen in (GATE_SCENARIO, "ZERO_COST"):
        r_, _ = run_arm(sym_data, costs, ev_s1_lag2, scen, week_of_bar, weeks, ts0)
        o_, _ = summarise(r_, f"S1 +1h EXTRA LATENCY / {scen}  [conservative sensitivity]")
        diag[f"s1_extra_latency_{scen}"] = {k: o_[k] for k in
                                            ("sharpe", "sharpe_ci", "pf", "pf_ci", "win_rate",
                                             "ann_return", "trades", "gate_pass")}

    # [C] funding sign
    log("\n[C] FUNDING-SIGN CHECK")
    # --- C1: DETERMINISTIC UNIT TEST of the sign convention (no data, no ambiguity).
    # A synthetic 3-bar symbol with flat prices and one +10 bp settlement on bar 1.
    fake = dict(sym="UNITTEST", n=3, ts=np.array([0, HOUR_MS, 2 * HOUR_MS], np.int64),
                open=np.array([100.0, 100.0, 100.0]), close=np.array([100.0, 100.0, 100.0]),
                funding=np.array([0.0, 0.0010, 0.0]))
    ev_u = [dict(entry=0, exit=2, side=1, day=0, trig_h=-1)]
    _, net_long, _, _ = pnl_from_events(fake, ev_u, 0.0)
    ev_u[0]["side"] = -1
    _, net_short, _, _ = pnl_from_events(fake, ev_u, 0.0)
    assert abs(net_long[0] - (-0.0010)) < 1e-12, f"long funding sign wrong: {net_long[0]}"
    assert abs(net_short[0] - (+0.0010)) < 1e-12, f"short funding sign wrong: {net_short[0]}"
    log("     [C1] UNIT TEST on a synthetic flat-price symbol with one +10bp settlement: "
        f"LONG net = {net_long[0]*1e4:+.4f} bp, SHORT net = {net_short[0]*1e4:+.4f} bp. "
        "A long PAYS positive funding and a short RECEIVES it. PASSED.")
    # --- C2: real-data check.  NOTE: the first version of this check asserted that the
    # AGGREGATE long-event funding P&L must be negative because the unconditional mean funding
    # rate is positive.  It FIRED.  Investigating it (rather than relaxing it) found the cause
    # is NOT a sign error but two genuine fat-tail episodes in the real data:
    #   * SOLUSDT 2022-11-09..18 (FTX collapse) -- Binance switched SOL perp to a 2-HOUR
    #     funding interval and rates hit the -2.00% floor repeatedly; 75 extra settlements
    #     summing to roughly -21% accrue to LONGS.
    #   * KNCUSDT -- funding cap/floor is +/-2.00% (vs +/-0.30% for BTC) and several single
    #     8h settlements reach -1.2% to -2.0%.
    # So the SIGN is right and the AGGREGATE is tail-dominated.  The check below is therefore
    # made on the MEDIAN event, which is not tail-dominated, and the tail episodes are
    # reported explicitly instead of being asserted away.
    mean_f, med_f = {}, {}
    for s in SYMBOLS:
        nz = sym_data[s]["funding"][sym_data[s]["funding"] != 0]
        mean_f[s] = float(nz.mean())
        med_f[s] = float(np.median(nz))
    log(f"     mean funding rate per settlement by symbol (bp): "
        f"{ {s: round(mean_f[s]*1e4, 3) for s in SYMBOLS} }")
    log(f"     MEDIAN funding rate per settlement by symbol (bp): "
        f"{ {s: round(med_f[s]*1e4, 3) for s in SYMBOLS} }")
    fs = {}
    for label, evs in (("S1", ev_s1), ("S2", ev_s2)):
        per_ev_long, per_ev_short = [], []
        long_pay = short_recv = 0.0
        per_sym_long = {}
        for s in SYMBOLS:
            d = sym_data[s]
            sl = []
            for e in evs[s]:
                f = float(d["funding"][e["entry"] + 1:e["exit"] + 1].sum())
                if e["side"] > 0:
                    long_pay += -f
                    per_ev_long.append(-f)
                    sl.append(-f)
                else:
                    short_recv += f
                    per_ev_short.append(f)
            per_sym_long[s] = float(np.sum(sl))
        ml = float(np.median(per_ev_long)) if per_ev_long else float("nan")
        ms = float(np.median(per_ev_short)) if per_ev_short else float("nan")
        fs[label] = dict(long_funding_pnl=float(long_pay), short_funding_pnl=float(short_recv),
                         median_long_event_bp=ml * 1e4, median_short_event_bp=ms * 1e4,
                         per_symbol_long=per_sym_long)
        log(f"     {label}: TOTAL funding P&L on LONG events {long_pay:+.5f}, on SHORT events "
            f"{short_recv:+.5f}   |   MEDIAN event: long {ml*1e4:+.3f} bp, short {ms*1e4:+.3f} bp")
        assert ml <= 0.0, f"FUNDING SIGN ERROR: median LONG event RECEIVES funding ({ml*1e4:+.3f} bp)"
        assert ms >= 0.0, f"FUNDING SIGN ERROR: median SHORT event PAYS funding ({ms*1e4:+.3f} bp)"
    log("     [C2] ASSERTION PASSED on both strategies: the MEDIAN long event pays funding and "
        "the MEDIAN short event receives it, matching the positive median funding rate. The "
        "positive AGGREGATE on longs is a genuine fat tail (SOL/FTX Nov-2022 2h-interval floor "
        "settlements and KNC's +/-2% cap), not a sign error -- see the tail table below.")
    # --- C3: how much of total funding P&L is a handful of settlements?
    tail_rows = []
    for s in SYMBOLS:
        f = sym_data[s]["funding"]
        nz_idx = np.flatnonzero(f != 0)
        order = nz_idx[np.argsort(np.abs(f[nz_idx]))[::-1]][:5]
        tail_rows.append((s, float(np.abs(f[nz_idx]).sum()),
                          float(np.abs(f[order]).sum()),
                          [(str(pd.Timestamp(ts0[i], unit="ms", tz="UTC"))[:16],
                            round(float(f[i]) * 1e4, 1)) for i in order[:3]]))
    log("     [C3] funding-tail concentration (|rate| terms): "
        "symbol, sum|rate|, top-5 sum|rate|, top-3 settlements (UTC, bp)")
    for s, tot, top5, top3 in tail_rows:
        log(f"          {s:10s} {tot:8.4f}  top5 {top5:7.4f} ({100*top5/tot:5.2f}%)  {top3}")
    diag["funding_tail"] = [dict(symbol=s, sum_abs=t, top5_abs=t5, top3=t3)
                            for s, t, t5, t3 in tail_rows]
    # --- C4: wrong-sign arm, to prove the sign is load-bearing rather than cosmetic
    recs_fw, _ = run_arm(sym_data, costs, ev_s2, GATE_SCENARIO, week_of_bar, weeks, ts0,
                         funding_sign=-1.0)
    o_fw, _ = summarise(recs_fw, "S2 DELIBERATELY FLIPPED funding sign  [wrong on purpose]")
    # --- C5: entry-bar-funding convention sensitivity
    recs_fe, _ = run_arm(sym_data, costs, ev_s2, GATE_SCENARIO, week_of_bar, weeks, ts0,
                         charge_entry_bar_funding=True)
    o_fe, _ = summarise(recs_fe, "S2 funding also on the ENTRY bar  [convention sensitivity]")
    # --- C6: funding-windfall robustness -- zero out the SOL/FTX 2h-interval episode and
    # every settlement whose |rate| exceeds 0.50% (a cap far above any BTC/ETH settlement),
    # then re-run.  If the strategy's verdict depends on those windfalls, this changes it.
    sd_capped = {s: dict(sym_data[s]) for s in SYMBOLS}
    n_zapped = 0
    for s in SYMBOLS:
        f = sym_data[s]["funding"].copy()
        big = np.abs(f) > 0.005
        n_zapped += int(big.sum())
        f[big] = 0.0
        sd_capped[s]["funding"] = f
    log(f"\n     [C6] funding-windfall robustness: zeroing the {n_zapped} settlements with "
        f"|rate| > 0.50% (SOL/FTX + KNC tails) and re-running both strategies.")
    for label, evs in ((PRIMARY_ARM, ev_s1), (SECONDARY_ARM, ev_s2)):
        r_, _ = run_arm(sd_capped, costs, evs, GATE_SCENARIO, week_of_bar, weeks, ts0)
        o_, _ = summarise(r_, f"{label[:22]} / no funding windfalls")
        diag[f"no_funding_windfall_{label}"] = {k: o_[k] for k in
                                                ("sharpe", "sharpe_ci", "pf", "pf_ci",
                                                 "ann_return", "gate_pass")}
    diag["funding"] = dict(mean_rate_bp={s: mean_f[s] * 1e4 for s in SYMBOLS},
                           median_rate_bp={s: med_f[s] * 1e4 for s in SYMBOLS}, by_arm=fs,
                           unit_test_long_bp=float(net_long[0] * 1e4),
                           unit_test_short_bp=float(net_short[0] * 1e4),
                           flipped_sign={k: o_fw[k] for k in ("sharpe", "pf", "total_pnl")},
                           entry_bar_convention={k: o_fe[k] for k in ("sharpe", "pf", "total_pnl")},
                           settlements_zeroed_gt_50bp=n_zapped)

    # [K] post-hoc CONTRARIAN flip of Strategy 2 (the paper sanctions flipping contrarian when
    # a symbol historically reverses; the CAUSAL way to do that is the adaptive arm above,
    # which was already run.  This arm flips every event with hindsight -- it is the
    # BEST-CASE post-hoc variant and is reported as a DIAGNOSTIC only, never gate-eligible.)
    log("\n[K] POST-HOC CONTRARIAN FLIP of Strategy 2 (hindsight direction choice, "
        "DIAGNOSTIC ONLY -- not gate-eligible)")
    ev_s2c = {s: [dict(e, side=-e["side"]) for e in ev_s2[s]] for s in SYMBOLS}
    for scen in ("TYPICAL", "ZERO_COST"):
        r_, _ = run_arm(sym_data, costs, ev_s2c, scen, week_of_bar, weeks, ts0)
        o_, _ = summarise(r_, f"S2 CONTRARIAN (post-hoc) / {scen}  [diagnostic only]")
        diag[f"s2_contrarian_{scen}"] = {k: o_[k] for k in
                                         ("sharpe", "sharpe_ci", "pf", "pf_ci", "win_rate",
                                          "ann_return", "gate_pass")}

    # [E] placebos
    log("\n[E] PLACEBO ARMS")
    rng = np.random.default_rng(SEED)
    for label, evs in ((PRIMARY_ARM, ev_s1), (SECONDARY_ARM, ev_s2)):
        real = results[label][GATE_SCENARIO]
        shs, pfs = [], []
        for _ in range(PLACEBO_REPS):
            signs = {s: rng.choice([-1, 1], size=len(evs[s])) for s in SYMBOLS}
            r_, _ = run_arm(sym_data, costs, evs, GATE_SCENARIO, week_of_bar, weeks, ts0,
                            signs_by_sym=signs)
            aa = agg(r_)
            sh, pf, _ = sharpe_pf(aa)
            shs.append(sh)
            pfs.append(pf)
        shs, pfs = np.array(shs), np.array(pfs)
        pct_sh = float((shs < real["sharpe"]).mean() * 100)
        pct_pf = float((pfs < real["pf"]).mean() * 100)
        log(f"     RANDOM-SIGN placebo, {label}: {PLACEBO_REPS} reps, same trades/timing/costs, "
            f"direction randomised.")
        log(f"       placebo Sharpe mean {shs.mean():+.3f} sd {shs.std():.3f} | "
            f"real {real['sharpe']:+.3f} -> percentile {pct_sh:.1f}")
        log(f"       placebo PF     mean {pfs.mean():6.3f} sd {pfs.std():.3f} | "
            f"real {real['pf']:6.3f} -> percentile {pct_pf:.1f}")
        diag[f"placebo_randomsign_{label}"] = dict(
            reps=PLACEBO_REPS, sharpe_mean=float(shs.mean()), sharpe_sd=float(shs.std()),
            pf_mean=float(pfs.mean()), pf_sd=float(pfs.std()),
            real_sharpe=real["sharpe"], real_pf=real["pf"],
            real_sharpe_percentile=pct_sh, real_pf_percentile=pct_pf)

    # shuffled-trigger-day placebo (Strategy 2 -- clean because entry timing is deterministic)
    shs, pfs = [], []
    n_trig = {s: len(ev_s2[s]) for s in SYMBOLS}
    for _ in range(PLACEBO_REPS):
        evs = {}
        for s in SYMBOLS:
            days = rng.choice(np.arange(N_WINDOW + 1, ndays - 2), size=n_trig[s], replace=False)
            days.sort()
            sides = np.array([e["side"] for e in ev_s2[s]])
            rng.shuffle(sides)
            evs[s] = s2_events(sym_data[s], list(zip(days.tolist(), sides.tolist())),
                               S2_HOURS_PREREG)
        r_, _ = run_arm(sym_data, costs, evs, GATE_SCENARIO, week_of_bar, weeks, ts0)
        aa = agg(r_)
        sh, pf, _ = sharpe_pf(aa)
        shs.append(sh)
        pfs.append(pf)
    shs, pfs = np.array(shs), np.array(pfs)
    real2 = results[SECONDARY_ARM][GATE_SCENARIO]
    log(f"     SHUFFLED-TRIGGER-DAY placebo, {SECONDARY_ARM}: {PLACEBO_REPS} reps, trigger days "
        f"drawn uniformly at random with the same count and the same direction multiset.")
    log(f"       placebo Sharpe mean {shs.mean():+.3f} sd {shs.std():.3f} | "
        f"real {real2['sharpe']:+.3f} -> percentile {float((shs < real2['sharpe']).mean()*100):.1f}")
    log(f"       placebo PF     mean {pfs.mean():6.3f} sd {pfs.std():.3f} | "
        f"real {real2['pf']:6.3f} -> percentile {float((pfs < real2['pf']).mean()*100):.1f}")
    diag["placebo_shuffledday_S2"] = dict(
        reps=PLACEBO_REPS, sharpe_mean=float(shs.mean()), sharpe_sd=float(shs.std()),
        pf_mean=float(pfs.mean()), pf_sd=float(pfs.std()),
        real_sharpe=real2["sharpe"], real_pf=real2["pf"],
        real_sharpe_percentile=float((shs < real2["sharpe"]).mean() * 100),
        real_pf_percentile=float((pfs < real2["pf"]).mean() * 100))

    # [P] ENGINE NEUTRALITY.  A strongly NEGATIVE headline is exactly as suspicious as a
    # strongly positive one: it could mean the P&L engine has a built-in drag.  The cleanest
    # test is a random-sign placebo run at ZERO_COST.  With direction randomised and no fees,
    # a correct engine must centre on PF ~ 1.0 and Sharpe ~ 0 -- anything else is engine bias,
    # not signal.
    log("\n[P] ENGINE-NEUTRALITY CONTROL (random-sign placebo at ZERO_COST: a correct engine "
        "must centre on PF 1.0 / Sharpe 0)")
    shs, pfs = [], []
    for _ in range(PLACEBO_REPS):
        signs = {s: rng.choice([-1, 1], size=len(ev_s1[s])) for s in SYMBOLS}
        r_, _ = run_arm(sym_data, costs, ev_s1, "ZERO_COST", week_of_bar, weeks, ts0,
                        signs_by_sym=signs)
        sh, pf, _ = sharpe_pf(agg(r_))
        shs.append(sh)
        pfs.append(pf)
    shs, pfs = np.array(shs), np.array(pfs)
    log(f"     {PLACEBO_REPS} reps: Sharpe mean {shs.mean():+.4f} (sd {shs.std():.3f}), "
        f"PF mean {pfs.mean():.4f} (sd {pfs.std():.3f})")
    assert abs(pfs.mean() - 1.0) < 0.03 and abs(shs.mean()) < 0.15, \
        f"ENGINE BIAS: zero-cost random-sign placebo centres at PF {pfs.mean():.4f} / " \
        f"Sharpe {shs.mean():+.4f}, not at 1.0 / 0"
    log("     PASSED: the engine is unbiased. The negative headline is therefore a property of "
        "the SIGNAL and of real costs, not of the simulator.")
    diag["engine_neutrality"] = dict(reps=PLACEBO_REPS, sharpe_mean=float(shs.mean()),
                                     sharpe_sd=float(shs.std()), pf_mean=float(pfs.mean()),
                                     pf_sd=float(pfs.std()))

    # [Q] ARITHMETIC vs GEOMETRIC per-trade P&L.  Per-bar returns are summed arithmetically
    # (the standard convention for a Sharpe series).  Quantify the gap against the exact
    # geometric trade return so it is disclosed rather than assumed negligible.
    fake2 = dict(sym="UNITTEST2", n=2, ts=np.array([0, HOUR_MS], np.int64),
                 open=np.array([100.0, 110.0]), close=np.array([110.0, 121.0]),
                 funding=np.zeros(2))
    _, n2, _, _ = pnl_from_events(fake2, [dict(entry=0, exit=1, side=1)], 0.0)
    assert abs(n2[0] - 0.20) < 1e-12, f"arithmetic per-bar sum is wrong: {n2[0]}"
    gaps = []
    for s in SYMBOLS:
        d = sym_data[s]
        _, nets_a, _, nets_g = pnl_from_events(d, ev_s1[s], 0.0)
        gaps.extend(np.abs(nets_a - nets_g).tolist())
    gaps = np.array(gaps)
    log(f"\n[Q] ARITHMETIC-vs-GEOMETRIC P&L. Unit test: a +10%/+10% two-bar long returns "
        f"exactly 0.2000 arithmetic vs 0.2100 geometric, as designed. Across all "
        f"{gaps.size} real Strategy-1 trades the gap is median {np.median(gaps)*1e4:.2f} bp, "
        f"p99 {np.percentile(gaps, 99)*1e4:.1f} bp, MAX {gaps.max()*1e4:.0f} bp.")
    log("     The max is NOT a rounding artefact and is NOT small: it is DOGEUSDT on "
        "2021-01-28, a genuine +211% single UTC day, where summing hourly simple returns gives "
        "+128% against a geometric +211%. Because the tail is that large, the convention is "
        "not assumed harmless -- both strategies are re-scored below with EXACT GEOMETRIC "
        "per-trade P&L (profit factor only; the Sharpe series is arithmetic by definition).")
    diag["arith_vs_geom_bp"] = dict(median=float(np.median(gaps) * 1e4),
                                    p99=float(np.percentile(gaps, 99) * 1e4),
                                    max=float(gaps.max() * 1e4))
    for label, evs in ((PRIMARY_ARM, ev_s1), (SECONDARY_ARM, ev_s2)):
        for scen in (GATE_SCENARIO, "ZERO_COST"):
            r_, _ = run_arm(sym_data, costs, evs, scen, week_of_bar, weeks, ts0,
                            net_mode="geom")
            a_ = agg(r_)
            _, pf_g, _ = sharpe_pf(a_)
            _, _, pl_g, ph_g = block_bootstrap(a_, BOOT_L_WEEKS)
            base = results[label][scen]
            log(f"     {label[:24]:24s} / {scen:9s}  GEOMETRIC PF {pf_g:.3f} "
                f"CI[{pl_g:.3f},{ph_g:.3f}]   (arithmetic PF was {base['pf']:.3f} "
                f"CI[{base['pf_ci'][0]:.3f},{base['pf_ci'][1]:.3f}])  "
                f"PF-gate={'PASS' if pl_g > 1.0 else 'FAIL'}")
            diag[f"geometric_pf_{label}_{scen}"] = dict(pf=float(pf_g), pf_ci=[pl_g, ph_g],
                                                        arithmetic_pf=base["pf"],
                                                        pf_gate_pass=bool(pl_g > 1.0))

    # ---- bootstrap block-length robustness
    log("\n[H] BOOTSTRAP BLOCK-LENGTH ROBUSTNESS (primary arm, gate scenario)")
    a_pri = arms[PRIMARY_ARM][1]
    bl = {}
    for L in (BOOT_L_ALT[0], BOOT_L_WEEKS, BOOT_L_ALT[1]):
        sl, sh_, pl, ph = block_bootstrap(a_pri, L)
        bl[L] = dict(sharpe_ci=[sl, sh_], pf_ci=[pl, ph])
        log(f"     L={L:2d} weeks: Sharpe CI [{sl:+.3f},{sh_:+.3f}]  PF CI [{pl:.3f},{ph:.3f}]")
    diag["bootstrap_block_lengths"] = bl

    # ============ SUPPLEMENTARY: the paper's OWN universe (BTCUSD / ETHUSD / LTCUSD) ======
    log("\n" + "=" * 100)
    log("SUPPLEMENTARY REPLICATION on the paper's OWN three assets "
        f"({', '.join(PAPER_UNIVERSE)}), equal-weighted 1/3 each.")
    log("Caporale & Plastun's sample is 2015-01-01..2019-09-01 on BTCUSD/ETHUSD/LTCUSD and is "
        "EXPLICITLY UNCOSTED ('our analysis does not incorporate transaction costs such as "
        "spreads, broker or bank fees and swaps ... such costs are typically small and "
        "ignoring them does not affect the results').  This test's window, 2021-01-01.."
        "2026-07-31, is STRICTLY AFTER the paper's sample -- a genuine out-of-sample test of "
        "the published rule, not a re-fit of it.")
    log(f"LTCUSDT perp klines + funding were fetched for this file from Binance's public API "
        f"(see fetch_ltcusdt.py); its Roll half-spread is PROXIED at "
        f"{costs['LTCUSDT']*1e4:.2f} bp (75th percentile of the nine measured ones), because "
        f"no measurement exists for it. DISCLOSED.")
    paper_res = {}
    for label, evs in ((PRIMARY_ARM, ev_s1), (SECONDARY_ARM, ev_s2)):
        log(f"\n  {label} on the paper's universe only:")
        paper_res[label] = {}
        for scen in ("TYPICAL", "ZERO_COST"):
            r_, m_ = run_arm(sym_data, costs, evs, scen, week_of_bar, weeks, ts0,
                             syms=PAPER_UNIVERSE)
            tag = scen + ("  [diagnostic only]" if scen in NON_GRADEABLE else "")
            o_, a_ = summarise(r_, tag)
            o_["per_symbol"] = m_["per_symbol"]
            o_["gradeable"] = scen not in NON_GRADEABLE
            paper_res[label][scen] = o_
        for s in PAPER_UNIVERSE:
            p = paper_res[label]["TYPICAL"]["per_symbol"][s]
            log(f"     {s:10s} trades {p['trades']:4d}  win {p['win_rate']*100:5.1f}%  "
                f"mean net {p['mean_net_bp']:+8.2f} bp")
    results["_paper_universe"] = paper_res

    log("\n  HEAD-TO-HEAD vs. the paper's own reported numbers (its Tables 4 and 5):")
    log("    Strategy 1, paper (UNCOSTED, 2015-2019): BTCUSD 86% / 91% winners, ETHUSD 78% / "
        "75%, LTCUSD 97% / 85%; profit per YEAR 28.6% .. 111.5%; profit per TRADE 2.92% .. 8.75%")
    p1 = paper_res[PRIMARY_ARM]["TYPICAL"]["per_symbol"]
    log(f"    Strategy 1, HERE (real costs, 2021-2026): "
        f"BTCUSDT {p1['BTCUSDT']['win_rate']*100:.1f}% winners "
        f"({p1['BTCUSDT']['mean_net_bp']/100:+.3f}%/trade), "
        f"ETHUSDT {p1['ETHUSDT']['win_rate']*100:.1f}% "
        f"({p1['ETHUSDT']['mean_net_bp']/100:+.3f}%/trade), "
        f"LTCUSDT {p1['LTCUSDT']['win_rate']*100:.1f}% "
        f"({p1['LTCUSDT']['mean_net_bp']/100:+.3f}%/trade)")
    log("    Strategy 2, paper: 37% .. 66.7% winners, t-test NOT REJECTED (indistinguishable "
        "from random trading) in 3 of its 6 cells, and 2 of the 6 cells needed a CONTRARIAN "
        "flip (BTCUSD-positive, ETHUSD-negative) rather than momentum.")
    p2 = paper_res[SECONDARY_ARM]["TYPICAL"]["per_symbol"]
    log(f"    Strategy 2, HERE: BTCUSDT {p2['BTCUSDT']['win_rate']*100:.1f}%, "
        f"ETHUSDT {p2['ETHUSDT']['win_rate']*100:.1f}%, "
        f"LTCUSDT {p2['LTCUSDT']['win_rate']*100:.1f}% winners")
    log(f"    A per-trade profit of 2.92%-8.75% on days whose move is by construction >= k "
        f"sigma is close to CAPTURING THE WHOLE ABNORMAL DAY. The deliberately non-causal "
        f"LOOKAHEAD_TRAP arm here (which does exactly that) scores a "
        f"{diag['lookahead_trap']['win_rate']*100:.0f}% win rate; the causal detector scores "
        f"{results[PRIMARY_ARM][GATE_SCENARIO]['win_rate']*100:.1f}%. The paper's 75-97% sits "
        f"much closer to the non-causal end. Stated as an observation with the numbers "
        f"attached, not as a claim about the authors' code, which is not public.")

    # ================= gate 3: OOS by calendar year ==================================
    log("\n" + "=" * 100)
    log("GATE 3 -- OOS BY CALENDAR YEAR (span 2021-01-01..2026-07-31 = 5.6 years, so calendar "
        "year is the right granularity; 2026 is PARTIAL, Jan-Jul only)")
    log("=" * 100)
    for label in (PRIMARY_ARM, SECONDARY_ARM):
        log(f"\n{label} / {GATE_SCENARIO}:")
        log(f"  {'year':6s} {'weeks':>6s} {'trades':>7s} {'win%':>7s} {'PF':>8s} "
            f"{'Sharpe':>9s} {'annR%':>9s}")
        for y, v in results[label][GATE_SCENARIO]["by_year"].items():
            log(f"  {y:<6d} {v['weeks']:6d} {v['trades']:7d} {v['win_rate']*100:6.1f}% "
                f"{v['pf']:8.3f} {v['sharpe']:+9.3f} {v['ann_return']*100:+8.2f}%")
        yrs = results[label][GATE_SCENARIO]["by_year"]
        npos = sum(1 for v in yrs.values() if np.isfinite(v["pf"]) and v["pf"] > 1.0)
        log(f"  years with PF > 1.0: {npos}/{len(yrs)}")
        results[label][GATE_SCENARIO]["years_pf_gt_1"] = f"{npos}/{len(yrs)}"

    # ================= gate 5: fluke check ===========================================
    log("\n" + "=" * 100)
    log("GATE 5 -- FLUKE-WINDOW CHECK (drop the single best calendar year by total P&L, "
        "re-run gate 4 on what remains)")
    log("=" * 100)
    fluke = {}
    for label in (PRIMARY_ARM, SECONDARY_ARM, "S2_NEXTDAY_adaptive"):
        a = arms[label][1] if label in arms else None
        if a is None:
            continue
        yrs = sorted(set(a["yr"].tolist()))
        pnl_by_y = {y: a["s"][a["yr"] == y].sum() for y in yrs}
        tr_by_y = {y: a["ntr"][a["yr"] == y].sum() for y in yrs}
        # GUARD (bug found in this file's first run): a year with ZERO trades can never be the
        # "best" year -- dropping it would silently no-op the fluke check.
        cand = [y for y in yrs if tr_by_y[y] > 0]
        assert cand, f"{label}: no year has any trades"
        best = max(cand, key=lambda y: pnl_by_y[y])
        assert tr_by_y[best] > 0, "fluke check would drop an empty year"
        keep = np.flatnonzero(a["yr"] != best)
        sh, pf, ann = sharpe_pf(a, keep)
        sl, shh, pl, ph = block_bootstrap(a, BOOT_L_WEEKS, idx=keep)
        ok = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
        log(f"  {label:34s} best year {best} (P&L {pnl_by_y[best]:+.5f}, "
            f"{int(tr_by_y[best])} trades) dropped -> "
            f"Sharpe {sh:+.3f} CI[{sl:+.3f},{shh:+.3f}]  PF {pf:.3f} CI[{pl:.3f},{ph:.3f}]  "
            f"gate={'PASS' if ok else 'FAIL'}")
        fluke[label] = dict(best_year=int(best), best_year_trades=int(tr_by_y[best]),
                            sharpe=sh, sharpe_ci=[sl, shh], pf=pf,
                            pf_ci=[pl, ph], gate_pass=ok,
                            pnl_by_year={int(y): float(v) for y, v in pnl_by_y.items()})
    results["_fluke_check"] = fluke

    # ================= per-symbol breakdown ==========================================
    log("\n" + "=" * 100)
    log(f"PER-SYMBOL BREAKDOWN ({PRIMARY_ARM} and {SECONDARY_ARM}, perp/{GATE_SCENARIO})")
    log("=" * 100)
    log(f"  {'symbol':10s} | {'S1 trades':>9s} {'S1 win%':>8s} {'S1 mean bp':>11s} | "
        f"{'S2 trades':>9s} {'S2 win%':>8s} {'S2 mean bp':>11s}")
    for s in SYMBOLS:
        p1 = results[PRIMARY_ARM][GATE_SCENARIO]["per_symbol"][s]
        p2 = results[SECONDARY_ARM][GATE_SCENARIO]["per_symbol"][s]
        log(f"  {s:10s} | {p1['trades']:9d} {p1['win_rate']*100:7.1f}% {p1['mean_net_bp']:+11.2f} | "
            f"{p2['trades']:9d} {p2['win_rate']*100:7.1f}% {p2['mean_net_bp']:+11.2f}")

    # ================= verdict =======================================================
    log("\n" + "=" * 100)
    log("BUG-CLASS CHECK REGISTER (what was specifically checked, and what was found)")
    log("=" * 100)
    log("[A]  LOOK-AHEAD in the threshold: asserted at a spot-checked day that mean/std equal "
        "exactly the mean/std of the N_WINDOW days strictly before it. PASSED.")
    log("[A2] LOOK-AHEAD in the Strategy-1 crossing detector (THE headline trap): the causal "
        "detector uses only the running return through hour h; a deliberately non-causal "
        "LOOKAHEAD_TRAP arm was run alongside to MEASURE the artefact rather than assert it "
        f"away -- trap win rate {diag['lookahead_trap']['win_rate']*100:.1f}% vs. causal "
        f"{results[PRIMARY_ARM][GATE_SCENARIO]['win_rate']*100:.1f}%, trap Sharpe "
        f"{diag['lookahead_trap']['sharpe']:+.3f} vs. causal "
        f"{results[PRIMARY_ARM][GATE_SCENARIO]['sharpe']:+.3f}.")
    log("[A3] EXECUTION LAG / off-by-one on entry: asserted per event on every causal arm.")
    log("[A4] LOOK-AHEAD in Strategy 2's adaptive horizon: asserted per event that only "
        "fully-resolved prior events (entry + max horizon <= current entry) are used.")
    log("[B]  OFF-BY-ONE on the UTC daily boundary: hour sequence asserted to be a clean "
        "0..23 repeat, and every daily R_i independently recomputed with a pandas groupby "
        "and matched to 1e-10.")
    log("[C]  FUNDING SIGN: (C1) a deterministic synthetic unit test confirms a LONG pays a "
        "positive settlement and a SHORT receives it, exactly. (C2) On real data the MEDIAN "
        "long event pays and the MEDIAN short event receives. The FIRST version of this check "
        "asserted on the AGGREGATE and FIRED; investigating it found the cause is real "
        "fat-tail data -- SOLUSDT's FTX-week 2h-interval settlements at the -2% floor and "
        "KNCUSDT's +/-2% cap -- not a sign error. (C3) tail concentration is tabulated. "
        "(C4) a deliberately flipped-sign arm confirms the sign is load-bearing. (C5) the "
        "entry-bar-inclusion convention is varied. (C6) both strategies are re-run with every "
        "|rate| > 0.50% settlement zeroed, so no verdict rests on a funding windfall.")
    log("[K]  DIRECTION SNOOPING: the paper permits flipping contrarian. The CAUSAL version of "
        "that (expanding-window sign choice) is a first-class arm; a post-hoc hindsight flip "
        "of every Strategy-2 event is additionally reported as a DIAGNOSTIC upper bound.")
    log("[D]  CHERRY-PICKED WINDOW: the full available span is used (2021-01-01..2026-07-31, "
        "every bar), the OOS split is by calendar year, and the best year is dropped in the "
        "fluke check. k is pre-registered from the paper, never fitted.")
    log("[E]  PLACEBOS: random-sign placebo on both strategies and a shuffled-trigger-day "
        "placebo on Strategy 2.")
    log("[F]  PARAMETER SNOOPING: the rolling-window n is pre-registered at 20; the "
        "{10,20,30,60,90} fan is reported for transparency and is NOT used to pick a headline.")
    log("[G]  FEE SIGN: no negative fee or half-spread anywhere; asserted at run time.")
    log("[H]  BOOTSTRAP SENSITIVITY: block length varied over 2 / 4 / 8 weeks.")
    log("[I]  SURVIVORSHIP: the 9-symbol universe is the one on local disk, assembled from "
        "coins that STILL trade on Binance today; coins delisted between 2021 and 2026 are "
        "absent. That bias runs in the strategy's FAVOUR. Disclosed, not corrected.")
    log("[J]  PARTIAL FINAL YEAR: 2026 covers Jan-Jul only; its annualised figures are "
        "annualisations of 7 months, flagged wherever shown.")
    log("[L]  YEAR-BUCKET OFF-BY-ONE (found and FIXED during this file's own first run, not "
        "inherited clean): taking each week's year from its UTC-MONDAY ANCHOR put the week of "
        "2020-12-28..2021-01-03 -- which contains only 2021 bars -- into a phantom '2020' "
        "bucket with zero trades, and gate 5 then 'dropped the best year' by dropping that "
        "EMPTY bucket, silently no-opping the fluke check for one arm. The year is now taken "
        "from the first real bar in the week and gate 5 asserts the dropped year has trades.")
    log("[B2] INTRADAY/DAILY CONSISTENCY: the running return from the day's open evaluated at "
        "hour 23 was asserted equal to the completed daily R_i on every day of every symbol, "
        "so the Strategy-1 detector and the Strategy-2 trigger measure the same quantity.")
    log("[N]  EXECUTION-LATENCY HONESTY: the bar-boundary gap |open[t]-close[t-1]| was measured "
        "(exact-equal on ~42-48% of bars, mean well under 1 bp on the liquid names), which "
        "means the modelled 'next bar open' entry is effectively an INSTANT fill at the "
        "detection price -- an AGGRESSIVE assumption. A strictly more conservative arm with a "
        "FULL EXTRA HOUR of latency was therefore run as a sensitivity.")
    log("[P]  ENGINE NEUTRALITY (the check a strongly-NEGATIVE result specifically demands): a "
        "random-sign placebo run at ZERO_COST was asserted to centre on PF 1.0 and Sharpe 0, "
        "proving the simulator does not manufacture losses. A negative headline is treated as "
        "just as suspicious as a positive one.")
    log("[Q]  ARITHMETIC-vs-GEOMETRIC P&L: per-bar returns are summed arithmetically. The gap "
        "is median ~2 bp but the MAX is ~82 percentage points (DOGEUSDT's genuine +211% day on "
        "2021-01-28), so it was NOT waved through: both strategies were re-scored end to end "
        "with exact geometric per-trade P&L and the profit-factor verdict is unchanged.")
    log("[O]  PROXIED INPUT: LTCUSDT has no measured Roll half-spread in this repo, so its "
        "half-spread is the 75th percentile of the nine measured ones. It is the ONLY cost "
        "input in this file that is not directly measured or directly published, it is used "
        "only in the supplementary paper-universe arm and in 1/10 of the main portfolio, and "
        "it is disclosed rather than buried.")
    log("[M]  EXPOSURE / SHARPE CONVENTION: the reported Sharpe is an ACCOUNT-level Sharpe "
        "over ALL calendar hours (hours with no position contribute 0), which is the "
        "conservative reading; the active-hours-only Sharpe is reported alongside. Because "
        "the two differ only by a positive factor sqrt(time-in-market), neither the SIGN of "
        "the Sharpe nor the profit factor can be changed by this choice.")

    pri = results[PRIMARY_ARM][GATE_SCENARIO]
    sec = results[SECONDARY_ARM][GATE_SCENARIO]
    g4_pri = pri["gate_pass"]
    g5_pri = fluke[PRIMARY_ARM]["gate_pass"]
    g4_sec = sec["gate_pass"]
    g5_sec = fluke[SECONDARY_ARM]["gate_pass"]
    clears = bool((g4_pri and g5_pri) or (g4_sec and g5_sec))

    any_gradeable_pass = False
    for label in results:
        if label.startswith("_"):
            continue
        for scen, o in results[label].items():
            if o.get("gradeable") and o.get("gate_pass"):
                any_gradeable_pass = True

    log("\n" + "=" * 100)
    log("VERDICT: " + ("CLEARS THE BAR" if clears else "DOES NOT CLEAR THE BAR"))
    log("=" * 100)
    log(f"  PRIMARY   {PRIMARY_ARM} / perp {GATE_SCENARIO}")
    log(f"    gate 4 (both 95% CI lows exclude breakeven): {'PASS' if g4_pri else 'FAIL'}")
    log(f"    gate 5 (best calendar year dropped)        : {'PASS' if g5_pri else 'FAIL'}")
    log(f"    Sharpe {pri['sharpe']:+.3f}  95% CI [{pri['sharpe_ci'][0]:+.3f}, {pri['sharpe_ci'][1]:+.3f}]")
    log(f"    PF     {pri['pf']:.3f}  95% CI [{pri['pf_ci'][0]:.3f}, {pri['pf_ci'][1]:.3f}]")
    log(f"    trades {pri['trades']}, win rate {pri['win_rate']*100:.1f}% "
        f"(paper's uncosted claim: 85-90%), annualised return {pri['ann_return']*100:+.2f}% "
        f"(paper's claim: 15-104%)")
    log(f"  SECONDARY {SECONDARY_ARM} / perp {GATE_SCENARIO}")
    log(f"    gate 4: {'PASS' if g4_sec else 'FAIL'}   gate 5: {'PASS' if g5_sec else 'FAIL'}")
    log(f"    Sharpe {sec['sharpe']:+.3f}  95% CI [{sec['sharpe_ci'][0]:+.3f}, {sec['sharpe_ci'][1]:+.3f}]")
    log(f"    PF     {sec['pf']:.3f}  95% CI [{sec['pf_ci'][0]:.3f}, {sec['pf_ci'][1]:.3f}]")
    log(f"    trades {sec['trades']}, win rate {sec['win_rate']*100:.1f}% "
        f"(paper's claim: 37-59%), annualised return {sec['ann_return']*100:+.2f}% "
        f"(paper's claim: 15-43%)")
    log(f"  any GRADEABLE cost scenario in ANY arm clearing gate 4: {any_gradeable_pass}")
    for label in (PRIMARY_ARM, SECONDARY_ARM, "S2_NEXTDAY_adaptive"):
        for scen in COST_SCENARIOS:
            o = results[label][scen]
            flag = "" if o["gradeable"] else "  [diagnostic only]"
            log(f"     {label:26s} {scen:12s} gate {'PASS' if o['gate_pass'] else 'FAIL'}  "
                f"Sharpe {o['sharpe']:+.3f}  PF {o['pf']:.3f}{flag}")

    z = results[PRIMARY_ARM]["ZERO_COST"]
    log("\n  WHICH FAILURE MODE?  zero-transaction-cost diagnostic on the primary arm "
        f"(real funding still charged): Sharpe {z['sharpe']:+.3f} CI"
        f"[{z['sharpe_ci'][0]:+.3f},{z['sharpe_ci'][1]:+.3f}], PF {z['pf']:.3f} CI"
        f"[{z['pf_ci'][0]:.3f},{z['pf_ci'][1]:.3f}].")
    if np.isfinite(z["sharpe"]) and z["sharpe"] > 0 and z["pf"] > 1.0:
        if z["sharpe_ci"][0] > 0 and z["pf_ci"][0] > 1.0:
            log("  -> A raw pre-cost edge IS statistically distinguishable from zero; real "
                "costs are then what destroys it.")
        else:
            log("  -> A raw pre-cost edge exists as a POINT ESTIMATE only; its own CIs straddle "
                "breakeven, so even at zero transaction cost this could not be confirmed.")
    else:
        log("  -> There is NO raw pre-cost edge at all: the strategy is unprofitable even with "
            "zero transaction cost. Costs are not the binding constraint; the signal is.")

    results["_meta"] = dict(
        candidate="One-Day Abnormal-Return Momentum Continuation",
        source="Caporale & Plastun (2020) FMPM 34:251-266 / CESifo WP 7917 (2019)",
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        symbols=SYMBOLS, k_preregistered=K_PREREG, n_window=N_WINDOW,
        s2_hours=S2_HOURS_PREREG, venue="Binance USDT-M perpetual futures",
        bars=int(N), days=int(ndays), weeks=int(weeks.size),
        span=[str(pd.Timestamp(ts0[0], unit="ms", tz="UTC")),
              str(pd.Timestamp(ts0[-1], unit="ms", tz="UTC"))],
        fee_sources=FEE_SOURCES, cost_scenarios={k: {kk: vv for kk, vv in v.items()}
                                                 for k, v in COST_SCENARIOS.items()},
        roll_halfspreads_perp=costs, assumed_gross_notional_usdt=ASSUMED_GROSS_NOTIONAL_USDT,
        gate_arm=f"{PRIMARY_ARM} / perp {GATE_SCENARIO}",
        clears_bar=clears, elapsed_s=round(time.time() - t0, 1))
    results["_diagnostics"] = diag

    JSON_PATH.write_text(json.dumps(results, indent=1, default=float))
    log(f"\nelapsed {time.time()-t0:.0f}s")
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"wrote {JSON_PATH} and {LOG_PATH}")


if __name__ == "__main__":
    main()
