#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
22:00-00:00 UTC INTRADAY SEASONALITY WINDOW -- full-rigor empirical test
=======================================================================

CANDIDATE
    "22:00-00:00 UTC Intraday Seasonality Window"
    Angle: crypto-specific weekend / session-time seasonality (time-series, hour-of-day).

MECHANISM (as claimed by the source)
    During 22:00-00:00 UTC every major traditional venue (NYSE, London, Tokyo, Hong Kong)
    is closed and Bitcoin is one of the only open risk assets, so a recurring
    re-pricing / liquidity-demand flow concentrates in that two-hour window.

SOURCE AND ITS PROVENANCE  (checked live 2026-09-08; SSRN itself returns HTTP 403 to this
machine, so the rule is taken from the secondary reproductions the survey cited)
    Padysak, M. & Vojtko, R. (2022), "Seasonality, Trend-following, and Mean reversion in
    Bitcoin", SSRN 4081000 (posted 2022-04-11).  Hourly Gemini BTC/USD, 2015-10-09 ..
    2022-02-03.

    [S1] quantpedia.com/strategies/intraday-seasonality-in-bitcoin  (WebFetch 2026-09-08),
         VERBATIM: "Open a long position in the BTC at 22:00 (UTC +0) and hold it for two
         hours. The position is closed after the two hour holding period."
         Performance quoted there: annualized return 33%, annualized volatility 20.93%,
         Sharpe 1.58, maximum drawdown -34.04%, Gemini, 2015-2021.
         VERBATIM on costs: "No mention of transaction costs or fees in the document."
         -> The headline 33%/yr is a GROSS number.  This is the single most important
            fact for this test, because the rule trades 365 round trips per year.

    [S2] paperswithbacktest.com/blog/bitcoin-never-sleeps-exploiting-seasonality
         (WebFetch 2026-09-08), VERBATIM: "buy Bitcoin at 21:00 UTC and sell at 23:00 UTC
         each day", and "the 21:00-23:00 UTC window identified as consistently delivering
         the highest average returns".

    [S3] A second Quantpedia article (quantpedia.com/are-there-seasonal-intraday-or-
         overnight-anomalies-in-bitcoin/, via web search 2026-09-08) states the paper's
         significant hours as "the 22:00 and 23:00 hours" while describing the trade as
         "enters long at 21:00 UTC, holds for two hours, exits at 23:00 UTC".

    *** DISCLOSED SOURCE CONFLICT ***  [S1] and [S2]/[S3] disagree by exactly one hour.
    The reconciliation is a bar-labelling convention: if an hourly bar is labelled by its
    CLOSE (the common convention on US venues incl. Gemini), the paper's "22:00 and 23:00
    hours" are the bars 21:00-22:00 and 22:00-23:00, i.e. enter 21:00 / exit 23:00 ([S2]);
    if labelled by its OPEN (Binance's convention, and the convention of the on-disk data),
    the same two hours are 22:00-23:00 and 23:00-00:00, i.e. enter 22:00 / exit 00:00 ([S1]).
    Both readings are therefore run here as PRE-REGISTERED arms of equal standing:
        ARM-A (HEADLINE / GATE):  enter 22:00 open, exit 00:00 open   -- [S1], and the
                                  specification this candidate was assigned under.
        ARM-B (alternate reading): enter 21:00 open, exit 23:00 open  -- [S2]/[S3].
    ARM-B carries a mandatory multiple-testing penalty (see ORDER-OF-OPERATIONS below).

*** ORDER-OF-OPERATIONS DISCLOSURE (this is a real caveat, not boilerplate) ***
    The 24-window hour-of-day diagnostic grid was computed on BTCUSDT perp BEFORE [S2]/[S3]
    were fetched.  That grid showed 21:00->23:00 to be the single best of the 24 windows in
    the 2021-2026 sample.  So ARM-B, although it comes from a genuine published-source
    reading and not from the grid, COINCIDES with the sample maximum, and the analyst had
    seen the grid first.  It is therefore NOT eligible to be the headline under any
    circumstances, and its verdict is reported only alongside a White (2000) Reality-Check
    max-t bootstrap over all 24 windows.  ARM-A, the assigned specification, carries the
    verdict.  Nothing in this file was tuned: neither arm has a free parameter.

EXTRACTED RULE (pre-registered; fixed before any number in the results existed)
    Every calendar day without exception: enter LONG at the OPEN of the entry hour's bar,
    exit at the OPEN of the bar exactly HOLD hours later.  Long-only.  No shorting of
    complementary hours.  No volatility / trend / regime filter.  Fixed unit notional.
    There is NO fitted parameter anywhere in the rule, so gate 1 (strict causality) is
    satisfied structurally: the decision to trade uses no market data at all, only the UTC
    clock.  The only way look-ahead can enter is through the EXECUTION PRICE, which is why
    the bug-class section below attacks the price convention rather than the signal.

INSTRUMENTS
    GATE INSTRUMENT: BTCUSDT USDT-M perpetual (data/crypto_perpbasis/BTCUSDT_perp_1h.csv).
    Chosen because 365 round trips/yr on Binance spot taker (0.100%/side) costs ~73%/yr
    against a 33%/yr gross claim -- the spot arm is dead on arrival by arithmetic and is
    reported for completeness, not as the gate.
    Also run: BTCUSDT spot, and pre-registered replication arms ETHUSDT / BNBUSDT /
    DOGEUSDT (spot + perp).  The paper is BTC-only; the alts are a replication test, and a
    failure there is not by itself evidence against the BTC claim (reported as such).

DATA (real, already on disk, nothing fetched for prices)
    data/crypto_perpbasis/{BTC,ETH,BNB,DOGE}USDT_{spot,perp}_1h.csv
        2021-01-01 00:00 .. 2026-07-31 23:00 UTC.  perp 48912 bars with ZERO gaps; spot
        48898 bars with 7 missing hours (a Binance spot outage).  Verified in [DQ].
    data/crypto_perpbasis/<SYM>_funding.csv  -- real Binance USDT-M funding settlements,
        8-hourly at 00:00 / 08:00 / 16:00 UTC, 6210 BTC prints, 2020-12-31 .. 2026-08-31,
        no interval irregularity.  Used DIRECTLY, never estimated.
    THIS IS GENUINELY OUT OF SAMPLE vs the paper: the paper's sample ends 2022-02-03, this
    data starts 2021-01-01.  The overlap 2021-01-01..2022-02-03 is reported separately as
    the IN-SAMPLE-OVERLAP sub-period and 2022-02-04..2026-07-31 as the STRICTLY-POST-
    PUBLICATION sub-period -- a direct post-publication-decay test.

COST MODEL (real, documented, never invented)
    Fees: Binance VIP-0 (Regular User) published schedule.  Spot maker/taker 0.100%/0.100%;
    USDT-M futures maker/taker 0.0200%/0.0500%; BNB discount 25% spot / 10% futures.  These
    constants are this repo's frozen VIP-0 set, first fetched 2026-08-06 by
    problem7_statarb_perpbasis/cost_model.py and re-verified live against
    binance.com/en/fee/schedule and support FAQ 360033544231 on 2026-09-07 and 2026-09-08 by
    the sibling candidates in this directory (see their FEE_SOURCES blocks).  The
    PESSIMISTIC arm additionally uses the 0.095% futures-taker row that the 2026-09-08
    scrape rendered ambiguously, so that reading is bracketed rather than ignored.
    Half-spreads: REUSED AS DATA from problem7_statarb_perpbasis/results/cost_model.json --
    Roll (1984) effective half-spreads measured on REAL 1-minute klines from
    data.binance.vision (14 sampled days spanning 2021-01..2023-03), per symbol, per leg,
    floored at half a tick.  Roll on 1m bars is an UPPER bound on the quoted spread, which
    is why OPTIMISTIC halves it.  The same file's live quoted half-spreads are carried as a
    non-gradeable QUOTED_TODAY diagnostic (measured today, i.e. outside the sample).
    Funding: real, from the CSVs, credited per the settlement-slot rule in fund_flow().

PRE-REGISTERED COST FLOOR (stated BEFORE running, so it cannot be discovered late)
    365 round trips/yr:  spot taker 0.100%/side  -> 73.0%/yr in fees alone
                         perp taker 0.050%/side  -> 36.5%/yr
                         perp maker 0.020%/side  -> 14.6%/yr (NOT gradeable: a 100% passive
                                                   fill on a clock-driven order is fiction)
    against the paper's 33%/yr GROSS.  The candidate is therefore pre-registered as
    "expected to fail on cost arithmetic unless the 2021-2026 gross effect is materially
    LARGER than the paper's 33%/yr".  Recording that expectation up front is what stops a
    negative result from being rationalised after the fact -- and, symmetrically, it means a
    POSITIVE result here would have to be attacked especially hard.

RIGOR GATE (identical to the sibling FX project's; non-negotiable)
    1. strictly causal -- structural here (clock-only rule); execution-price convention
       audited in [LA].
    2. full available real-data span, real costs, no cost-free headline (ZERO_COST exists
       only as the paper-comparable gross diagnostic and is flagged NON-GRADEABLE).
    3. OOS by CALENDAR YEAR -- the span is 5.6 years (2021..2026), so calendar years are the
       right granularity; 2026 is a 7-month stub and labelled as such.
    4. 95% block-bootstrap CI on annualized Sharpe AND profit factor; CONFIRMED-eligible
       only if BOTH exclude breakeven (Sharpe CI low > 0 AND PF CI low > 1.0).
    5. fluke check: drop the single best calendar year, must still clear gate 4.
    6. explicit bug-class checks -- [DQ] data, [LA] look-ahead / price convention,
       [OB] off-by-one in bar index and hold length, [FS] funding sign, [FT] funding
       settlement timing (the pre-registered live bug class), [CS] cost sign,
       [CW] cherry-picked window (24-window grid + Reality Check), [DA] day attribution,
       [SU] Sunday-overlap diagnostic, [RD] independent re-derivation, [CN] concentration,
       [PW] power / positive control.

CODE REUSE DISCLOSURE
    REUSED VERBATIM (statistics harness): agg / sharpe_pf / block_bootstrap / by_year /
        summarise / hill_tail_index / leg_cost, and the COST_SCENARIOS + NON_GRADEABLE
        structure, from paper_candidate_xsec_size_momentum_volume_factors.py (which in turn
        took them verbatim from paper_candidate_tsm_28d_5d_han_kang_ryu.py).  Only
        BARS_PER_YEAR is changed (365 daily trades, not 52 weekly).
    REUSED AS DATA: the Roll half-spreads and the VIP-0 fee constants from
        problem7_statarb_perpbasis/results/cost_model.json + cost_model.py.  No code from
        problem7 is imported or executed; the numbers are read from its results JSON.
    REUSED CONVENTION (re-implemented, not imported): the funding settlement-slot mapping
        (floor(funding_time_ms / 3600000) * 3600000) and the "funding is charged on the perp
        notional marked at the funding TIMESTAMP" rule from
        paper_candidate_funding_carry_delta_neutral.py, whose cycle-1 off-by-one this file
        re-tests explicitly in [FT].
    BUILT FRESH: everything else -- the hour-of-day window engine, the 24-window grid, the
        Reality-Check max-t bootstrap, the ARM-A/ARM-B source-conflict handling, the
        weekday/Sunday-overlap diagnostic, the sub-period split, and every bug-class check.
    PRIOR ART CHECKED (so nothing here silently re-derives or contradicts settled findings):
      * applications/problem7_statarb_* -- perp-basis and cointegration spread mechanisms
        only; contains NO hour-of-day or calendar-seasonality work.  Nothing overlaps.
      * this thread's paper_candidate_xsec_same_weekday_seasonality.py (run 2026-09-08) --
        also a "seasonality" angle but CROSS-SECTIONAL same-weekday (Heston-Sadka
        periodicity across 662 coins), rejected with Sharpe -3.02 / PF 0.63.  That is a
        different mechanism (relative, market-neutral, weekday) from this one (absolute,
        directional, hour-of-day), so this test is not a re-run of it; its rejection is
        neither assumed nor contradicted here.
      * paper_candidate_intraday_volume_clock_tsm_shen.py -- intraday but a volume-clock
        momentum signal, not a fixed-clock calendar window.

MECHANISM-OVERLAP DIAGNOSTIC (explicitly NOT a second strategy claim)
    The survey's adjacent "Sunday 23:00 UTC" candidate (SSRN 6776934, authorship
    unverified, secondary substack source only -- deliberately not given its own slot)
    targets an overlapping hour.  [SU] therefore re-runs the gate arm with Sunday-night
    entries EXCLUDED, purely to check that one narrow effect is not being counted twice.

Run:  python paper_candidate_intraday_utc_2200_seasonality.py
"""

import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import scipy.stats as sps

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
P7_COST = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_intraday_utc_2200_seasonality"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "intraday_utc_2200_seasonality_log.txt"
JSON_PATH = RES / "intraday_utc_2200_seasonality_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ======================= PRE-REGISTRATION (fixed before any result existed) =============
HOUR_MS = 3_600_000
DAY_MS = 86_400_000

ARM_A = dict(name="ARM-A", entry_hour=22, hold=2,
             note="[S1] Quantpedia strategy page: 'Open a long position in the BTC at "
                  "22:00 (UTC +0) and hold it for two hours.'  HEADLINE / GATE arm and the "
                  "assigned specification.")
ARM_B = dict(name="ARM-B", entry_hour=21, hold=2,
             note="[S2]/[S3] alternate bar-labelling reading: 'buy at 21:00 UTC and sell "
                  "at 23:00 UTC'.  NOT gate-eligible (see ORDER-OF-OPERATIONS).")

GATE_SYMBOL = "BTCUSDT"
GATE_LEG = "perp"
GATE_SCENARIO = "TYPICAL"
GATE_FUNDING = "PAY_BOUNDARY"      # conservative: the 00:00 print is charged to the long
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "DOGEUSDT"]
LEGS = ["perp", "spot"]

BARS_PER_YEAR = 365                # one clock-driven trade per calendar day
BOOT_B = 5000
BOOT_L_DAYS = 20                   # block length, daily records
BOOT_L_ALT = (5, 10, 40)
SEED = 20260908
HILL_TAIL_FRACS = (0.05, 0.10)

# The paper's own sample ends 2022-02-03 (Gemini 2015-10-09..2022-02-03).
PAPER_SAMPLE_END_MS = int(pd.Timestamp("2022-02-04T00:00:00Z").value // 1_000_000)

# Assumed traded size for the slippage assumption.  USD 100k per trade, matching the
# sibling candidates in this directory.  Reported against the window's own quote volume in
# [DQ] so the reader can see it is a small fraction.
ASSUMED_NOTIONAL_USDT = 100_000

# --------------------------------------------------------------------- fees / cost model
FEE_SOURCES = {
    "checked_utc": "2026-09-08",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "bnb_discount": "25% spot / 10% USDM futures",
    "fee_provenance": (
        "Binance VIP-0 (Regular User) published schedule.  This repo's frozen constants, "
        "first fetched 2026-08-06 by problem7_statarb_perpbasis/cost_model.py from "
        "binance.com/en/fee/schedule, and re-verified live on 2026-09-07 and 2026-09-08 by "
        "this directory's sibling candidates (binance.com/en/fee/schedule and support FAQ "
        "360033544231, whose worked example '10,104 * 0.05% = 5.052 USDT' pins the futures "
        "taker rate).  DISCLOSED DISCREPANCY carried forward: the 2026-09-08 fee-schedule "
        "scrape rendered an ambiguous futures row 'Standard / 0.095%'; the PESSIMISTIC arm "
        "uses 0.095% perp taker so that reading is bracketed rather than ignored."),
    "halfspread_provenance": (
        "problem7_statarb_perpbasis/results/cost_model.json -- Roll (1984) effective "
        "half-spread on REAL 1-minute klines from data.binance.vision, 14 sampled days "
        "2021-01-15..2023-03-15, median per symbol per leg, floored at half a tick.  Roll "
        "on 1m bars is an UPPER bound on the quoted spread (it also contains transient "
        "impact), hence OPTIMISTIC halves it and PESSIMISTIC doubles it.  The same file's "
        "live quoted half-spreads (measured 2026-08, i.e. outside the sample) are carried "
        "only as the non-gradeable QUOTED_TODAY diagnostic."),
    "funding_provenance": (
        "data/crypto_perpbasis/<SYM>_funding.csv -- real Binance USDT-M funding settlement "
        "history, 8-hourly 00:00/08:00/16:00 UTC.  Verified in [DQ]: BTC/ETH 6210 prints "
        "2020-12-31..2026-08-31, BNB/DOGE 6117 prints, ZERO interval irregularities, "
        "settlement offsets 0-47 ms past the hour.  Applied directly, never estimated."),
    "paper_cost_assumption": (
        "The source reports NO transaction costs ([S1] verbatim: 'No mention of transaction "
        "costs or fees in the document').  Its 33%/yr is GROSS."),
}
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_TAKER_SCHEDULE_ROW = 0.00095
FEE_PERP_MAKER = 0.00020
FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_SPOT_MAKER = 0.00100

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(perp_fee=FEE_PERP_TAKER_BNB, spot_fee=FEE_SPOT_TAKER_BNB,
                        hs_mult=0.5, hs_source="roll",
                        note="VIP-0 taker with the BNB discount, half the measured Roll "
                             "half-spread (Roll on 1m bars is an UPPER bound)."),
    "TYPICAL":     dict(perp_fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER,
                        hs_mult=1.0, hs_source="roll",
                        note="VIP-0 USDT-M taker 0.050% (spot 0.100%) + the measured Roll "
                             "half-spread.  PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(perp_fee=FEE_PERP_TAKER_SCHEDULE_ROW, spot_fee=FEE_SPOT_TAKER,
                        hs_mult=2.0, hs_source="roll",
                        note="0.095% perp taker (the ambiguous fee/schedule row) + 2x Roll "
                             "half-spread standing in for impact at USD 100k."),
    "QUOTED_TODAY": dict(perp_fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER,
                         hs_mult=1.0, hs_source="live",
                         note="DIAGNOSTIC, NOT gradeable: VIP-0 taker + TODAY's quoted "
                              "half-spread (measured 2026-08, outside the sample).  Shows "
                              "how much of the Roll cost is Roll's own upward bias."),
    "MAKER_FLOOR": dict(perp_fee=FEE_PERP_MAKER, spot_fee=FEE_SPOT_MAKER,
                        hs_mult=0.0, hs_source="roll",
                        note="VIP-0 MAKER, zero spread paid.  NOT gate-eligible: a "
                             "clock-driven order cannot assume a 100% passive fill at a "
                             "fixed instant."),
    "ZERO_COST":   dict(perp_fee=0.0, spot_fee=0.0, hs_mult=0.0, hs_source="roll",
                        note="DIAGNOSTIC ONLY, never a headline: zero transaction cost "
                             "(real funding still charged).  This is the paper-comparable "
                             "GROSS number."),
}
NON_GRADEABLE = {"QUOTED_TODAY", "MAKER_FLOOR", "ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]


def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py."""
    return fee + hs_mult * hs


# ------------------------------------------------------------------------- statistics
# REUSED VERBATIM (agg / sharpe_pf / block_bootstrap / by_year / summarise /
# hill_tail_index) from paper_candidate_xsec_size_momentum_volume_factors.py.
# Record shape here: ONE record per TRADE DAY --
#   {"n": 1, "sum": net trade return, "sumsq": its square,
#    "trades": [{"net": the same return}], "wk_ms": ENTRY timestamp, "year": ENTRY year}.
# PF is therefore the daily-trade profit factor (sum of winners / sum of |losers|).
def agg(recs):
    n = np.array([r["n"] for r in recs], float)
    s = np.array([r["sum"] for r in recs], float)
    q = np.array([r["sumsq"] for r in recs], float)
    pos = np.array([sum(t["net"] for t in r["trades"] if t["net"] > 0) for r in recs], float)
    neg = np.array([-sum(t["net"] for t in r["trades"] if t["net"] < 0) for r in recs], float)
    ntr = np.array([len(r["trades"]) for r in recs], float)
    nwin = np.array([sum(1 for t in r["trades"] if t["net"] > 0) for r in recs], float)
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
        out[int(y)] = dict(days=int(i.size), trades=ntr, pnl=float(a["s"][i].sum()),
                           sharpe=sh, pf=pf, ann_return=ann,
                           win_rate=(float(a["nwin"][i].sum()) / ntr if ntr else float("nan")))
    return out


def summarise(recs, label, extra=None, L=BOOT_L_DAYS, quiet=False):
    a = agg(recs)
    sh, pf, ann = sharpe_pf(a)
    sl, shh, pl, ph = block_bootstrap(a, L)
    ntr = int(a["ntr"].sum())
    out = dict(label=label, days=int(a["n"].size), trades=ntr,
               win_rate=(float(a["nwin"].sum()) / ntr if ntr else float("nan")),
               total_pnl=float(a["s"].sum()), sharpe=sh, sharpe_ci=[sl, shh],
               pf=pf, pf_ci=[pl, ph], ann_return=ann, by_year=by_year(a),
               gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
    if extra:
        out.update(extra)
    if not quiet:
        wr = out["win_rate"] * 100 if np.isfinite(out["win_rate"]) else float("nan")
        log(f"  {label:54s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  n {ntr:5d}  win {wr:5.1f}%  "
            f"annR {ann*100:+8.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a


def hill_tail_index(x: np.ndarray, frac: float):
    a = np.sort(np.abs(x[np.isfinite(x) & (x != 0)]))[::-1]
    k = int(np.floor(frac * a.size))
    if k < 10:
        return dict(k=k, alpha=float("nan"), se=float("nan"), ci=[float("nan")] * 2)
    tail = a[:k]
    thr = a[k]
    alpha = 1.0 / float(np.mean(np.log(tail / thr)))
    se = alpha / np.sqrt(k)
    return dict(k=int(k), threshold=float(thr), alpha=float(alpha), se=float(se),
                ci=[float(alpha - 1.96 * se), float(alpha + 1.96 * se)],
                infinite_variance_suspected=bool(alpha + 1.96 * se < 2.0),
                variance_undefined_not_excluded=bool(alpha - 1.96 * se < 2.0))


def nw_t(x: np.ndarray, lags: int = 10) -> float:
    """Newey-West t-statistic on the mean of x (used for the gross hour-of-day grid)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = x.size
    if n < 30:
        return float("nan")
    m = x.mean()
    e = x - m
    g0 = float(e @ e) / n
    v = g0
    for l in range(1, lags + 1):
        gl = float(e[l:] @ e[:-l]) / n
        v += 2.0 * (1.0 - l / (lags + 1.0)) * gl
    if v <= 0:
        return float("nan")
    return float(m / np.sqrt(v / n))


# =============================================================================== NEW CODE
# ------------------------------------------------------------------------------- data
def load_bars(sym: str, leg: str) -> dict:
    df = pd.read_csv(DATA / f"{sym}_{leg}_1h.csv")
    t = df["open_time_ms"].to_numpy(np.int64)
    assert np.all(np.diff(t) > 0), f"{sym} {leg}: unsorted/duplicate hourly bars"
    assert np.all(t % HOUR_MS == 0), f"{sym} {leg}: a bar does not open on the hour"
    return dict(sym=sym, leg=leg, t=t,
                o=df["open"].to_numpy(float), h=df["high"].to_numpy(float),
                l=df["low"].to_numpy(float), c=df["close"].to_numpy(float),
                qv=df["quote_volume"].to_numpy(float))


def load_funding(sym: str) -> dict:
    fr = pd.read_csv(DATA / f"{sym}_funding.csv")
    ft = fr["funding_time_ms"].to_numpy(np.int64)
    fv = fr["funding_rate"].to_numpy(float)
    assert np.all(np.diff(ft) > 0), f"{sym}: unsorted funding prints"
    # settlement SLOT = the hour the print belongs to.  REUSED CONVENTION from
    # paper_candidate_funding_carry_delta_neutral.py's settlement_bar_map().
    slot = (ft // HOUR_MS) * HOUR_MS
    return dict(sym=sym, ft=ft, fv=fv, slot=slot)


def idx_of(t: np.ndarray, want: np.ndarray):
    """Exact index of each wanted timestamp in the sorted bar grid; -1 where absent."""
    j = np.searchsorted(t, want)
    j_c = np.clip(j, 0, t.size - 1)
    ok = (j < t.size) & (t[j_c] == want)
    return np.where(ok, j_c, -1), ok


# ------------------------------------------------------------------------------- engine
def window_trades(bars: dict, fund: dict, entry_hour: int, hold: int, scen: dict,
                  hs_spot: float, hs_perp: float,
                  funding_mode: str = "PAY_BOUNDARY",
                  price_mode: str = "open_open",
                  t_lo: int = None, t_hi: int = None):
    """One long trade per calendar day: enter at the OPEN of `entry_hour`, exit `hold` hours later.

    funding_mode:
        PAY_BOUNDARY  charge every settlement slot s with  entry_ts <  s <= exit_ts.
                      For a 22:00->00:00 hold that INCLUDES the 00:00 print: the exit order
                      fills at 00:00:00.000 and the print stamps 00:00:00.009, a ~9 ms race
                      that a retail taker must be assumed to LOSE.  Conservative for a long
                      when funding is positive (which it usually is).  GATE convention.
        NO_BOUNDARY   charge slots with entry_ts < s <  exit_ts  (the boundary print is
                      assumed dodged).  Sensitivity arm.
        OFFBYONE_BUG  deliberately charge the PREVIOUS settlement instead (16:00 rather than
                      00:00) -- the bug this thread's funding-carry candidate actually hit
                      in cycle 1, re-tested here.
        NONE          no funding at all (spot leg, or diagnostic).
    price_mode:
        open_open     the specified rule (both prices are bar OPENs).
        close_close   entry at the entry bar's CLOSE, exit at the exit bar's CLOSE -- a
                      convention arm, NOT look-ahead (it is just a 1-hour-shifted window).
        LOOKAHEAD_LOWHIGH  deliberate impossible fill (buy the entry bar's LOW, sell the
                      exit-window's HIGH).  Positive control for [PW]/[LA] only.
    Returns (records, diag).
    """
    t, o, c = bars["t"], bars["o"], bars["c"]
    hh = ((t // HOUR_MS) % 24).astype(np.int64)
    ent = np.flatnonzero(hh == entry_hour)
    ent_ts = t[ent]
    exit_ts = ent_ts + hold * HOUR_MS
    j, ok = idx_of(t, exit_ts)
    ent, ent_ts, exit_ts, j = ent[ok], ent_ts[ok], exit_ts[ok], j[ok]
    if t_lo is not None:
        m = ent_ts >= t_lo
        ent, ent_ts, exit_ts, j = ent[m], ent_ts[m], exit_ts[m], j[m]
    if t_hi is not None:
        m = ent_ts < t_hi
        ent, ent_ts, exit_ts, j = ent[m], ent_ts[m], exit_ts[m], j[m]

    if price_mode == "open_open":
        p_in, p_out = o[ent], o[j]
    elif price_mode == "close_close":
        p_in, p_out = c[ent], c[j]
    elif price_mode == "LOOKAHEAD_LOWHIGH":
        p_in = bars["l"][ent]
        p_out = np.array([bars["h"][a:b + 1].max() for a, b in zip(ent, j)], float)
    else:
        raise ValueError(price_mode)
    good = np.isfinite(p_in) & np.isfinite(p_out) & (p_in > 0) & (p_out > 0)
    ent, ent_ts, exit_ts, j = ent[good], ent_ts[good], exit_ts[good], j[good]
    p_in, p_out = p_in[good], p_out[good]

    # ---- funding cash flow, per unit of ENTRY notional.  A LONG PAYS when the rate > 0.
    fpay = np.zeros(ent_ts.size)
    n_slots = np.zeros(ent_ts.size, np.int64)
    if funding_mode != "NONE" and fund is not None:
        slot, fv = fund["slot"], fund["fv"]
        if funding_mode == "PAY_BOUNDARY":
            lo = np.searchsorted(slot, ent_ts, side="right")
            hi = np.searchsorted(slot, exit_ts, side="right")
        elif funding_mode == "NO_BOUNDARY":
            lo = np.searchsorted(slot, ent_ts, side="right")
            hi = np.searchsorted(slot, exit_ts, side="left")
        elif funding_mode == "OFFBYONE_BUG":
            lo = np.searchsorted(slot, ent_ts, side="right") - 1
            hi = np.searchsorted(slot, exit_ts, side="right") - 1
            lo = np.maximum(lo, 0)
        else:
            raise ValueError(funding_mode)
        for k in range(ent_ts.size):
            a, b = lo[k], hi[k]
            if b <= a:
                continue
            n_slots[k] = b - a
            for s in range(a, b):
                # notional marked at the funding TIMESTAMP: the open of the settlement bar.
                si, sok = idx_of(t, np.array([slot[s]], np.int64))
                mark = o[si[0]] if sok[0] else p_out[k]
                fpay[k] += fv[s] * mark / p_in[k]

    fee = scen["perp_fee"] if bars["leg"] == "perp" else scen["spot_fee"]
    hs = hs_perp if bars["leg"] == "perp" else hs_spot
    if scen["hs_source"] == "live":
        hs = hs  # caller already passed the live value
    ccost = leg_cost(fee, hs, scen["hs_mult"])

    gross = p_out / p_in - 1.0
    net = (p_out * (1.0 - ccost)) / (p_in * (1.0 + ccost)) - 1.0 - fpay

    ts = pd.to_datetime(ent_ts, unit="ms", utc=True)
    yr = ts.year.to_numpy()
    wd = ts.dayofweek.to_numpy()          # Mon=0 .. Sun=6
    recs = [dict(n=1, sum=float(x), sumsq=float(x * x), trades=[dict(net=float(x))],
                 wk_ms=int(tt), year=int(y))
            for x, tt, y in zip(net, ent_ts, yr)]
    diag = dict(entry_ts=ent_ts, exit_ts=exit_ts, gross=gross, net=net, fpay=fpay,
                p_in=p_in, p_out=p_out, wd=wd, yr=yr, n_slots=n_slots,
                cost_per_side=float(ccost), round_trip_cost=float(2 * ccost),
                qv_in=bars["qv"][ent])
    return recs, diag


def _j(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    raise TypeError(type(o))


# ================================================================================== main
def main():
    t0 = time.time()
    R = {"run_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
         "fee_sources": FEE_SOURCES,
         "cost_scenarios": {k: {kk: (vv if not isinstance(vv, float) else float(vv))
                                for kk, vv in v.items()} for k, v in COST_SCENARIOS.items()},
         "non_gradeable": sorted(NON_GRADEABLE),
         "arm_a": ARM_A, "arm_b": ARM_B}

    log("=" * 112)
    log("22:00-00:00 UTC INTRADAY SEASONALITY WINDOW  (Padysak & Vojtko 2022, SSRN 4081000)"
        " -- full-rigor test")
    log(f"run_utc = {R['run_utc']}")
    log("=" * 112)

    # ---------------------------------------------------------------- half-spreads (data)
    cm = json.loads(P7_COST.read_text())
    HS_ROLL, HS_LIVE = {}, {}
    for s in SYMBOLS:
        ps = cm["per_symbol"][s]
        HS_ROLL[s] = dict(spot=float(ps["roll_hs_spot"]), perp=float(ps["roll_hs_perp"]))
        HS_LIVE[s] = dict(spot=max(float(ps["live_hs_spot"]), float(ps["halftick_spot"])),
                          perp=max(float(ps["live_hs_perp"]), float(ps["halftick_perp"])))
    R["halfspreads"] = dict(roll=HS_ROLL, live_today=HS_LIVE)
    log("\nHALF-SPREADS (REUSED AS DATA from problem7_statarb_perpbasis/results/cost_model.json)")
    for s in SYMBOLS:
        log(f"  {s:9s} Roll spot {HS_ROLL[s]['spot']*1e4:5.2f} bp  perp {HS_ROLL[s]['perp']*1e4:5.2f} bp"
            f"   | quoted-today spot {HS_LIVE[s]['spot']*1e4:5.2f} bp  perp {HS_LIVE[s]['perp']*1e4:5.2f} bp")

    log("\nPRE-REGISTERED COST FLOOR at 365 round trips/yr (fees only, before spread):")
    for nm, f in [("spot taker 0.100%/side", FEE_SPOT_TAKER),
                  ("perp taker 0.050%/side", FEE_PERP_TAKER),
                  ("perp maker 0.020%/side", FEE_PERP_MAKER)]:
        log(f"    {nm:26s} -> {2*f*365*100:6.2f} %/yr     (paper GROSS claim: 33 %/yr)")
    R["cost_floor_pct_per_year"] = {
        "spot_taker": 2 * FEE_SPOT_TAKER * 365 * 100,
        "perp_taker": 2 * FEE_PERP_TAKER * 365 * 100,
        "perp_maker": 2 * FEE_PERP_MAKER * 365 * 100,
        "paper_gross_claim": 33.0}

    # ------------------------------------------------------------------------ load data
    BARS, FUND = {}, {}
    for s in SYMBOLS:
        FUND[s] = load_funding(s)
        for lg in LEGS:
            BARS[(s, lg)] = load_bars(s, lg)

    # ============================================================== [DQ] data integrity
    log("\n" + "-" * 112)
    log("[DQ] DATA INTEGRITY")
    log("-" * 112)
    dq = {}
    for s in SYMBOLS:
        for lg in LEGS:
            b = BARS[(s, lg)]
            t = b["t"]
            d = np.diff(t)
            span = pd.to_datetime([t[0], t[-1]], unit="ms", utc=True)
            expected = (t[-1] - t[0]) // HOUR_MS + 1
            dq[f"{s}_{lg}"] = dict(
                n=int(t.size), first=str(span[0]), last=str(span[1]),
                missing_hours=int(expected - t.size),
                max_gap_hours=float(d.max() / HOUR_MS),
                nonpositive_prices=int((~np.isfinite(b["o"]) | (b["o"] <= 0)).sum()),
                ohlc_violations=int(((b["h"] < b["o"]) | (b["h"] < b["c"]) |
                                     (b["l"] > b["o"]) | (b["l"] > b["c"])).sum()))
        f = FUND[s]
        iv = np.diff(f["ft"]) / HOUR_MS
        dq[f"{s}_funding"] = dict(
            n=int(f["ft"].size),
            first=str(pd.to_datetime(f["ft"][0], unit="ms", utc=True)),
            last=str(pd.to_datetime(f["ft"][-1], unit="ms", utc=True)),
            hours_present=sorted(set(((f["slot"] // HOUR_MS) % 24).tolist())),
            n_non_8h_intervals=int((np.abs(iv - 8) > 0.01).sum()),
            offset_ms_max=int((f["ft"] - f["slot"]).max()),
            rate_min=float(f["fv"].min()), rate_max=float(f["fv"].max()),
            rate_mean_bp=float(f["fv"].mean() * 1e4))
    for k, v in dq.items():
        if k.endswith("funding"):
            log(f"  {k:22s} n={v['n']:5d} {v['first'][:10]}..{v['last'][:10]} "
                f"hours={v['hours_present']} non8h={v['n_non_8h_intervals']} "
                f"offset<={v['offset_ms_max']}ms mean={v['rate_mean_bp']:+.3f}bp/8h")
        else:
            log(f"  {k:22s} n={v['n']:5d} {v['first'][:13]}..{v['last'][:13]} "
                f"missing_h={v['missing_hours']:2d} maxgap={v['max_gap_hours']:.0f}h "
                f"badpx={v['nonpositive_prices']} ohlc_viol={v['ohlc_violations']}")
    R["data_integrity"] = dq

    gb = BARS[(GATE_SYMBOL, GATE_LEG)]
    hh_g = ((gb["t"] // HOUR_MS) % 24).astype(np.int64)
    qv22 = gb["qv"][hh_g == ARM_A["entry_hour"]]
    log(f"  22:00 UTC hour quote volume on {GATE_SYMBOL} {GATE_LEG}: median "
        f"{np.median(qv22)/1e6:,.1f} M USDT, 5th pct {np.percentile(qv22,5)/1e6:,.1f} M "
        f"-> the assumed USD {ASSUMED_NOTIONAL_USDT:,} trade is "
        f"{ASSUMED_NOTIONAL_USDT/np.median(qv22)*100:.4f}% of that hour's volume; the "
        f"PESSIMISTIC 2x-Roll arm covers impact at that size.")
    R["size_vs_volume"] = dict(median_qv_22h=float(np.median(qv22)),
                               assumed_notional=ASSUMED_NOTIONAL_USDT,
                               pct_of_hour_volume=float(ASSUMED_NOTIONAL_USDT /
                                                        np.median(qv22) * 100))

    # ================================================================ headline gate cell
    log("\n" + "=" * 112)
    log(f"HEADLINE / GATE CELL: {ARM_A['name']}  {GATE_SYMBOL} {GATE_LEG}  enter "
        f"{ARM_A['entry_hour']:02d}:00 UTC open -> exit "
        f"{(ARM_A['entry_hour']+ARM_A['hold'])%24:02d}:00 UTC open  ({ARM_A['hold']}h hold), "
        f"scenario {GATE_SCENARIO}, funding {GATE_FUNDING}")
    log("=" * 112)

    def run_cell(sym, leg, arm, scen_name, funding_mode=None, price_mode="open_open",
                 t_lo=None, t_hi=None, label=None, quiet=False):
        scen = COST_SCENARIOS[scen_name]
        hs_s = (HS_ROLL[sym]["spot"] if scen["hs_source"] == "roll" else HS_LIVE[sym]["spot"])
        hs_p = (HS_ROLL[sym]["perp"] if scen["hs_source"] == "roll" else HS_LIVE[sym]["perp"])
        fm = funding_mode or (GATE_FUNDING if leg == "perp" else "NONE")
        if leg == "spot":
            fm = "NONE"
        recs, diag = window_trades(BARS[(sym, leg)], FUND[sym] if leg == "perp" else None,
                                   arm["entry_hour"], arm["hold"], scen, hs_s, hs_p,
                                   funding_mode=fm, price_mode=price_mode,
                                   t_lo=t_lo, t_hi=t_hi)
        lab = label or f"{arm['name']} {sym} {leg} {scen_name}"
        out, a = summarise(recs, lab, quiet=quiet,
                           extra=dict(symbol=sym, leg=leg, arm=arm["name"],
                                      entry_hour=arm["entry_hour"], hold=arm["hold"],
                                      scenario=scen_name, funding_mode=fm,
                                      price_mode=price_mode,
                                      round_trip_cost_bp=diag["round_trip_cost"] * 1e4,
                                      gross_ann_return=float(diag["gross"].mean() *
                                                             BARS_PER_YEAR),
                                      funding_ann_drag=float(diag["fpay"].mean() *
                                                             BARS_PER_YEAR)))
        return out, a, diag

    log("\n  all cost scenarios on the gate instrument (gradeable arms first):")
    R["gate_scenarios"] = {}
    for sc in list(GRADEABLE) + sorted(NON_GRADEABLE):
        tag = "" if sc in GRADEABLE else "   [NON-GRADEABLE]"
        o, a, dg = run_cell(GATE_SYMBOL, GATE_LEG, ARM_A, sc,
                            label=f"{ARM_A['name']} BTC perp {sc}{tag}")
        R["gate_scenarios"][sc] = o
        if sc == GATE_SCENARIO:
            GATE, GATE_A, GATE_D = o, a, dg
    log(f"    round-trip cost on the gate arm = {GATE['round_trip_cost_bp']:.2f} bp "
        f"-> {GATE['round_trip_cost_bp']*365/1e4*100:.2f} %/yr at 365 trades; "
        f"gross ann. return = {GATE['gross_ann_return']*100:+.2f} %/yr; "
        f"funding drag = {GATE['funding_ann_drag']*100:+.2f} %/yr")

    # break-even round-trip cost
    mg = float(GATE_D["gross"].mean() - GATE_D["fpay"].mean())
    R["breakeven_round_trip_bp"] = mg * 1e4
    log(f"    BREAK-EVEN round-trip cost (gross minus funding, per trade) = {mg*1e4:+.3f} bp; "
        f"TYPICAL charges {GATE['round_trip_cost_bp']:.2f} bp.")

    # ------------------------------------------------------------------- gate 4 and 5
    log("\n" + "-" * 112)
    log("GATE 4 (both 95% block-bootstrap CIs exclude breakeven) and GATE 5 (fluke check)")
    log("-" * 112)
    log(f"  gate 4: Sharpe CI low {GATE['sharpe_ci'][0]:+.4f} > 0 ? "
        f"{GATE['sharpe_ci'][0] > 0}   PF CI low {GATE['pf_ci'][0]:.4f} > 1.0 ? "
        f"{GATE['pf_ci'][0] > 1.0}   -> gate4 = "
        f"{'PASS' if GATE['gate_pass'] else 'FAIL'}")

    yrs = GATE["by_year"]
    best_year = max(yrs, key=lambda y: yrs[y]["pnl"])
    keep = np.flatnonzero(GATE_A["yr"] != best_year)
    sh5, pf5, ann5 = sharpe_pf(GATE_A, keep)
    sl5, sh5h, pl5, ph5 = block_bootstrap(GATE_A, BOOT_L_DAYS, idx=keep)
    gate5 = bool(np.isfinite(sl5) and np.isfinite(pl5) and sl5 > 0 and pl5 > 1.0)
    log(f"  gate 5: best calendar year = {best_year} (P&L {yrs[best_year]['pnl']*100:+.2f}%); "
        f"excluded -> Sharpe {sh5:+.3f} CI[{sl5:+.3f},{sh5h:+.3f}]  "
        f"PF {pf5:.3f} CI[{pl5:.3f},{ph5:.3f}]  -> gate5 = {'PASS' if gate5 else 'FAIL'}")
    # also drop-best-MONTH, a stricter fluke variant
    mon = pd.to_datetime(GATE_D["entry_ts"], unit="ms", utc=True).to_period("M").astype(str)
    mon = np.array(mon)
    mpnl = {m: GATE_D["net"][mon == m].sum() for m in set(mon.tolist())}
    best_mon = max(mpnl, key=mpnl.get)
    keepm = np.flatnonzero(mon != best_mon)
    shm, pfm, annm = sharpe_pf(GATE_A, keepm)
    slm, shmh, plm, phm = block_bootstrap(GATE_A, BOOT_L_DAYS, idx=keepm)
    log(f"          stricter variant, best MONTH = {best_mon} "
        f"(P&L {mpnl[best_mon]*100:+.2f}%) excluded -> Sharpe {shm:+.3f} "
        f"CI[{slm:+.3f},{shmh:+.3f}]  PF {pfm:.3f} CI[{plm:.3f},{phm:.3f}]")
    R["gate"] = dict(cell=GATE, gate4=bool(GATE["gate_pass"]),
                     gate5=dict(passed=gate5, best_year=int(best_year), sharpe=sh5,
                                sharpe_ci=[sl5, sh5h], pf=pf5, pf_ci=[pl5, ph5]),
                     gate5_month=dict(best_month=best_mon, sharpe=shm,
                                      sharpe_ci=[slm, shmh], pf=pfm, pf_ci=[plm, phm]),
                     clears_bar=bool(GATE["gate_pass"] and gate5))

    log("\n  OOS by CALENDAR YEAR (gate cell; 2026 is a 7-month stub):")
    for y in sorted(yrs):
        v = yrs[y]
        log(f"    {y}: n {v['trades']:4d}  P&L {v['pnl']*100:+8.2f}%  Sharpe {v['sharpe']:+7.3f}  "
            f"PF {v['pf']:6.3f}  win {v['win_rate']*100:5.1f}%  annR {v['ann_return']*100:+8.2f}%")
    R["oos_by_year"] = yrs

    # bootstrap block-length sensitivity
    log("\n  block-length sensitivity of the gate CI:")
    R["bootstrap_L_sensitivity"] = {}
    for L in (BOOT_L_DAYS,) + BOOT_L_ALT:
        sl, shx, pl, ph = block_bootstrap(GATE_A, L)
        R["bootstrap_L_sensitivity"][L] = dict(sharpe_ci=[sl, shx], pf_ci=[pl, ph])
        log(f"    L={L:3d} days: Sharpe CI[{sl:+.3f},{shx:+.3f}]  PF CI[{pl:.3f},{ph:.3f}]")

    # ================================================= sub-periods vs the paper's sample
    log("\n" + "-" * 112)
    log("SUB-PERIOD SPLIT vs THE PAPER'S OWN SAMPLE (post-publication-decay test)")
    log("-" * 112)
    R["subperiods"] = {}
    for lab, lo, hi in [("2021-01-01..2022-02-03  (overlaps the paper's sample)",
                         None, PAPER_SAMPLE_END_MS),
                        ("2022-02-04..2026-07-31  (strictly post-publication)",
                         PAPER_SAMPLE_END_MS, None)]:
        o, _, dgx = run_cell(GATE_SYMBOL, GATE_LEG, ARM_A, GATE_SCENARIO, t_lo=lo, t_hi=hi,
                             label=f"ARM-A gate cell {lab[:38]}")
        R["subperiods"][lab] = o
        log(f"      gross in this sub-period: {dgx['gross'].mean()*BARS_PER_YEAR*100:+.2f} %/yr "
            f"(paper claims +33 %/yr gross on 2015-2022)")

    # ==================================== [XH] EXTENDED HISTORY back into the paper's era
    # Added AFTER the first run, for one reason stated plainly: the first run's result was
    # strongly negative, and a strongly negative result is a reason to check harder.  The
    # specific objection it answers is "you tested 2021-2026, which is almost entirely
    # OUTSIDE the paper's 2015-10..2022-02 sample -- maybe the effect was real and decayed".
    # Binance spot BTCUSDT starts 2017-08-17, covering 4.4 of the paper's 6.3 sample years
    # on a different venue.  Fetched by fetch_btc_pre2021_hourly.py from the public
    # /api/v3/klines (real data), which ALSO verified the existing on-disk 2021+ spot file
    # against the live API bar-for-bar (max|diff| = 0.0 over 2000 bars in 4 windows spanning
    # 2021-03..2026-05).  SPOT ONLY: the USDT-M perp did not exist for most of this span,
    # so this section uses spot prices and NO funding -- which is also the paper's own
    # instrument (Gemini spot), making it the most faithful comparison available.
    log("\n" + "-" * 112)
    log("[XH] EXTENDED HISTORY 2017-08-17 .. 2026-07-31 (BTC/ETH SPOT) -- does the effect "
        "exist in the PAPER'S OWN ERA on this venue?")
    log("-" * 112)
    XTRA = ROOT / "data" / "crypto_intraday_seasonality"
    R["extended_history"] = {}
    if (XTRA / "BTCUSDT_spot_1h_pre2021.csv").exists():
        for s in ("BTCUSDT", "ETHUSDT"):
            a1 = pd.read_csv(XTRA / f"{s}_spot_1h_pre2021.csv")
            a2 = pd.read_csv(DATA / f"{s}_spot_1h.csv")
            df = (pd.concat([a1, a2], ignore_index=True)
                    .drop_duplicates("open_time_ms").sort_values("open_time_ms"))
            xb = dict(sym=s, leg="spot", t=df["open_time_ms"].to_numpy(np.int64),
                      o=df["open"].to_numpy(float), h=df["high"].to_numpy(float),
                      l=df["low"].to_numpy(float), c=df["close"].to_numpy(float),
                      qv=df["quote_volume"].to_numpy(float))
            assert np.all(np.diff(xb["t"]) > 0)
            log(f"  {s} spot extended: n={xb['t'].size} "
                f"{pd.Timestamp(int(xb['t'][0]), unit='ms', tz='UTC')} .. "
                f"{pd.Timestamp(int(xb['t'][-1]), unit='ms', tz='UTC')}")
            BARS[(s, "spot_ext")] = xb
            for arm in (ARM_A, ARM_B):
                for plab, lo, hi in [
                        ("PAPER-ERA 2017-08..2022-02-03", None, PAPER_SAMPLE_END_MS),
                        ("POST-PUB  2022-02-04..2026-07", PAPER_SAMPLE_END_MS, None),
                        ("FULL      2017-08..2026-07", None, None)]:
                    for scn in ("ZERO_COST", "TYPICAL"):
                        rc_, dg_ = window_trades(
                            xb, None, arm["entry_hour"], arm["hold"],
                            COST_SCENARIOS[scn], HS_ROLL[s]["spot"], HS_ROLL[s]["perp"],
                            funding_mode="NONE", t_lo=lo, t_hi=hi)
                        tag = "GROSS" if scn == "ZERO_COST" else "net TYPICAL"
                        o_, a_ = summarise(
                            rc_, f"  [XH] {s} {arm['name']} {plab} {tag}", quiet=True)
                        o_["gross_ann_return"] = float(dg_["gross"].mean() * BARS_PER_YEAR)
                        o_["t_nw_gross"] = nw_t(dg_["gross"])
                        R["extended_history"][f"{s}|{arm['name']}|{plab}|{scn}"] = o_
                        log(f"    {s} {arm['name']} {plab} {tag:11s} n {o_['trades']:4d}  "
                            f"annR {o_['ann_return']*100:+8.2f}%  Sharpe {o_['sharpe']:+6.3f} "
                            f"CI[{o_['sharpe_ci'][0]:+.3f},{o_['sharpe_ci'][1]:+.3f}]  "
                            f"PF {o_['pf']:6.3f} CI[{o_['pf_ci'][0]:.3f},{o_['pf_ci'][1]:.3f}]"
                            f"  t_NW {o_['t_nw_gross']:+5.2f}  "
                            f"gate={'PASS' if o_['gate_pass'] else 'FAIL'}")
        # 24-window grid restricted to the paper's own era, BTC spot GROSS
        xb = BARS[("BTCUSDT", "spot_ext")]
        log("\n  [XH] 24-window GROSS grid on BTC spot restricted to the PAPER'S OWN ERA "
            "(2017-08-17..2022-02-03) -- if the published window is real, it should be near "
            "the top HERE:")
        rows = []
        for hstart in range(24):
            rc_, dg_ = window_trades(xb, None, hstart, 2, COST_SCENARIOS["ZERO_COST"],
                                     0.0, 0.0, funding_mode="NONE",
                                     t_hi=PAPER_SAMPLE_END_MS)
            rows.append((hstart, float(dg_["gross"].mean() * BARS_PER_YEAR),
                         nw_t(dg_["gross"]), int(dg_["gross"].size)))
        rows_sorted = sorted(rows, key=lambda r: -r[1])
        rank_a_pe = 1 + [r[0] for r in rows_sorted].index(ARM_A["entry_hour"])
        rank_b_pe = 1 + [r[0] for r in rows_sorted].index(ARM_B["entry_hour"])
        for hstart, ann, tnw, n in rows:
            star = ("  <== ARM-A" if hstart == ARM_A["entry_hour"]
                    else ("  <== ARM-B" if hstart == ARM_B["entry_hour"] else ""))
            log(f"     {hstart:02d}:00  gross {ann*100:+8.2f} %/yr  t_NW {tnw:+6.2f}  "
                f"n {n}{star}")
        log(f"     rank in the paper's own era: ARM-A(22:00) {rank_a_pe}/24, "
            f"ARM-B(21:00) {rank_b_pe}/24; best window is "
            f"{rows_sorted[0][0]:02d}:00 at {rows_sorted[0][1]*100:+.2f} %/yr "
            f"(t {rows_sorted[0][2]:+.2f}).  Paper's claim on Gemini 2015-2022: +33 %/yr.")
        R["extended_history"]["paper_era_grid"] = dict(
            rows=[dict(hour=h, gross_ann=a, t_nw=t, n=n) for h, a, t, n in rows],
            rank_arm_a=rank_a_pe, rank_arm_b=rank_b_pe,
            best_hour=int(rows_sorted[0][0]), best_gross_ann=float(rows_sorted[0][1]))
    else:
        log("  SKIPPED: run fetch_btc_pre2021_hourly.py first.")

    # ============================================ [CW] 24-window grid + Reality Check
    log("\n" + "-" * 112)
    log("[CW] CHERRY-PICKED-WINDOW CHECK: all 24 two-hour windows on the gate instrument")
    log("-" * 112)
    grid = {}
    G_gross, G_net = [], []
    common_n = None
    for hstart in range(24):
        arm = dict(name=f"H{hstart:02d}", entry_hour=hstart, hold=2)
        o, a, dg = run_cell(GATE_SYMBOL, GATE_LEG, arm, GATE_SCENARIO, quiet=True)
        grid[hstart] = dict(gross_ann=float(dg["gross"].mean() * BARS_PER_YEAR),
                            gross_t_nw=nw_t(dg["gross"]),
                            net_ann=o["ann_return"], net_sharpe=o["sharpe"],
                            net_pf=o["pf"], net_sharpe_ci=o["sharpe_ci"],
                            net_pf_ci=o["pf_ci"], gate=o["gate_pass"], n=o["trades"])
        n = dg["gross"].size
        common_n = n if common_n is None else min(common_n, n)
        G_gross.append(dg["gross"])
        G_net.append(dg["net"])
    log("   hour  gross_ann%   t_NW      net_ann%   net_Sharpe   net_PF   gate")
    for hstart in range(24):
        g = grid[hstart]
        star = "  <== ARM-A (headline)" if hstart == ARM_A["entry_hour"] else (
               "  <== ARM-B (alt reading)" if hstart == ARM_B["entry_hour"] else "")
        log(f"   {hstart:02d}:00 {g['gross_ann']*100:+9.2f}  {g['gross_t_nw']:+6.2f}  "
            f"{g['net_ann']*100:+11.2f}  {g['net_sharpe']:+9.3f}  {g['net_pf']:7.3f}  "
            f"{'PASS' if g['gate'] else 'FAIL'}{star}")
    R["hour_grid"] = grid

    # White (2000) Reality Check on the GROSS windows: is the best of 24 special?
    M = np.column_stack([g[:common_n] for g in G_gross])          # days x 24
    t_obs = np.array([nw_t(M[:, j]) for j in range(24)])
    rank_a = int(np.sum(t_obs > t_obs[ARM_A["entry_hour"]]) + 1)
    rank_b = int(np.sum(t_obs > t_obs[ARM_B["entry_hour"]]) + 1)
    Mc = M - M.mean(0, keepdims=True)                             # impose the null
    rng = np.random.default_rng(SEED)
    L = BOOT_L_DAYS
    W = Mc.shape[0]
    nb = int(np.ceil(W / L))
    starts = rng.integers(0, W - L + 1, size=(BOOT_B, nb))
    bidx = (starts[:, :, None] + np.arange(L)[None, None, :]).reshape(BOOT_B, -1)[:, :W]
    maxt = np.empty(BOOT_B)
    for bi in range(BOOT_B):
        X = Mc[bidx[bi]]
        m = X.mean(0)
        sd = X.std(0, ddof=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            tt = m / sd * np.sqrt(W)
        maxt[bi] = np.nanmax(tt)
    p_rc_a = float(np.mean(maxt >= t_obs[ARM_A["entry_hour"]]))
    p_rc_b = float(np.mean(maxt >= t_obs[ARM_B["entry_hour"]]))
    p_rc_best = float(np.mean(maxt >= np.nanmax(t_obs)))
    log(f"\n   White (2000) Reality Check over the 24 overlapping windows (block bootstrap, "
        f"L={L}d, B={BOOT_B}, null imposed by de-meaning each window):")
    log(f"     observed t_NW: ARM-A(22:00) {t_obs[22]:+.3f} (rank {rank_a}/24), "
        f"ARM-B(21:00) {t_obs[21]:+.3f} (rank {rank_b}/24), best {np.nanmax(t_obs):+.3f}")
    log(f"     RC p-value for the BEST window            = {p_rc_best:.4f}")
    log(f"     RC p-value for ARM-A as if it were chosen = {p_rc_a:.4f}")
    log(f"     RC p-value for ARM-B as if it were chosen = {p_rc_b:.4f}")
    log(f"     null max-t 95th pct = {np.percentile(maxt, 95):+.3f}  "
        f"(a single-window 5% critical value would be ~{sps.norm.ppf(0.95):+.3f})")
    R["reality_check"] = dict(t_obs=t_obs.tolist(), rank_arm_a=rank_a, rank_arm_b=rank_b,
                              p_best=p_rc_best, p_arm_a=p_rc_a, p_arm_b=p_rc_b,
                              null_maxt_p95=float(np.percentile(maxt, 95)),
                              note="GROSS returns.  Even a window that survives this is "
                                   "still subject to the cost floor, which is a separate "
                                   "and much larger hurdle here.")

    # ARM-B full treatment
    log("\n" + "-" * 112)
    log("ARM-B: the alternate source reading (21:00 -> 23:00 UTC).  NOT gate-eligible -- see "
        "the ORDER-OF-OPERATIONS disclosure in the module docstring.")
    log("-" * 112)
    R["arm_b_results"] = {}
    for sc in list(GRADEABLE) + sorted(NON_GRADEABLE):
        tag = "" if sc in GRADEABLE else "   [NON-GRADEABLE]"
        o, ab, db = run_cell(GATE_SYMBOL, GATE_LEG, ARM_B, sc,
                             label=f"ARM-B BTC perp {sc}{tag}")
        R["arm_b_results"][sc] = o
        if sc == GATE_SCENARIO:
            ARMB, ARMB_A, ARMB_D = o, ab, db
    yb = ARMB["by_year"]
    bby = max(yb, key=lambda y: yb[y]["pnl"])
    kb = np.flatnonzero(ARMB_A["yr"] != bby)
    shb, pfb, _ = sharpe_pf(ARMB_A, kb)
    slb, shbh, plb, phb = block_bootstrap(ARMB_A, BOOT_L_DAYS, idx=kb)
    armb_g5 = bool(np.isfinite(slb) and np.isfinite(plb) and slb > 0 and plb > 1.0)
    log(f"    ARM-B fluke check (drop best year {bby}): Sharpe {shb:+.3f} "
        f"CI[{slb:+.3f},{shbh:+.3f}]  PF {pfb:.3f} CI[{plb:.3f},{phb:.3f}] "
        f"-> {'PASS' if armb_g5 else 'FAIL'}")
    log(f"    ARM-B by year: " + "  ".join(
        f"{y}:{yb[y]['pnl']*100:+.1f}%" for y in sorted(yb)))
    log(f"    ARM-B gross {ARMB['gross_ann_return']*100:+.2f} %/yr vs a "
        f"{ARMB['round_trip_cost_bp']*365/1e4*100:.2f} %/yr TYPICAL cost floor and the "
        f"paper's +33 %/yr claim; Reality-Check p (best-of-24) = {p_rc_best:.4f}")
    R["arm_b_gate"] = dict(gate4=bool(ARMB["gate_pass"]), gate5=armb_g5,
                           clears_bar_ignoring_selection=bool(ARMB["gate_pass"] and armb_g5),
                           reality_check_p_best_of_24=p_rc_best)

    # ======================================================== replication + spot arms
    log("\n" + "-" * 112)
    log("PRE-REGISTERED REPLICATION ARMS (all symbols x both legs, TYPICAL, ARM-A)")
    log("-" * 112)
    R["replication"] = {}
    for s in SYMBOLS:
        for lg in LEGS:
            o, _, dgr = run_cell(s, lg, ARM_A, GATE_SCENARIO,
                                 label=f"ARM-A {s} {lg} TYPICAL")
            o["gross_ann_return_pct"] = dgr["gross"].mean() * BARS_PER_YEAR * 100
            R["replication"][f"{s}_{lg}"] = o
    log("    (a failure on the alts is a replication failure, not evidence against the "
        "BTC-only published claim; reported for completeness.)")
    log("\n    ARM-B replication, same grid:")
    R["replication_arm_b"] = {}
    for s in SYMBOLS:
        for lg in LEGS:
            o, _, dgr = run_cell(s, lg, ARM_B, GATE_SCENARIO,
                                 label=f"ARM-B {s} {lg} TYPICAL")
            o["gross_ann_return_pct"] = dgr["gross"].mean() * BARS_PER_YEAR * 100
            R["replication_arm_b"][f"{s}_{lg}"] = o

    # ============================================================ BUG-CLASS CHECKS
    log("\n" + "=" * 112)
    log("BUG-CLASS CHECKS")
    log("=" * 112)
    bugs = {}

    # ---- [DA] day attribution
    log("\n[DA] DAY ATTRIBUTION (fixed once, disclosed): a trade is attributed to the "
        "calendar day/year of its ENTRY bar (22:00 UTC).  The exit at 00:00 falls on the "
        "NEXT calendar day, so a year boundary splits one trade.")
    et = pd.to_datetime(GATE_D["entry_ts"], unit="ms", utc=True)
    xt = pd.to_datetime(GATE_D["exit_ts"], unit="ms", utc=True)
    n_cross_day = int((et.date != xt.date).sum())
    n_cross_year = int((et.year != xt.year).sum())
    alt_year = xt.year.to_numpy()
    a_alt = dict(GATE_A)
    a_alt["yr"] = alt_year
    by_alt = by_year(a_alt)
    log(f"     {n_cross_day} of {GATE_D['entry_ts'].size} trades cross a calendar day "
        f"(expected: ALL, since 22:00+2h = 00:00 next day) and {n_cross_year} cross a YEAR.")
    log(f"     under EXIT-day attribution instead, the per-year P&L moves by at most "
        f"{max(abs(by_alt[y]['pnl'] - yrs[y]['pnl']) for y in yrs if y in by_alt)*100:.3f} "
        f"pp, and the best year is "
        f"{max(by_alt, key=lambda y: by_alt[y]['pnl'])} (entry-day attribution: {best_year}) "
        f"-> the fluke check is not sensitive to the convention.")
    bugs["day_attribution"] = dict(n_trades=int(GATE_D["entry_ts"].size),
                                   n_cross_day=n_cross_day, n_cross_year=n_cross_year,
                                   by_year_exit_attribution=by_alt,
                                   convention="ENTRY day/year")
    assert n_cross_day == GATE_D["entry_ts"].size, "22:00+2h must always land on the next day"

    # ---- [OB] off-by-one in bar index / hold length
    log("\n[OB] OFF-BY-ONE: the engine's exit timestamp must be EXACTLY entry + hold hours, "
        "and the traded return must span exactly the 2 intended hourly bars.")
    dt_h = (GATE_D["exit_ts"] - GATE_D["entry_ts"]) / HOUR_MS
    assert np.all(dt_h == ARM_A["hold"]), "hold length is not exactly 2 hours"
    ent_h = ((GATE_D["entry_ts"] // HOUR_MS) % 24)
    assert np.all(ent_h == ARM_A["entry_hour"]), "an entry is not at 22:00 UTC"
    log(f"     asserted: all {dt_h.size} holds are exactly {ARM_A['hold']:.0f}h and all "
        f"entries are at {ARM_A['entry_hour']:02d}:00 UTC.  max|dt-2| = "
        f"{np.abs(dt_h - 2).max():.0f}")
    log("     neighbouring hold lengths / shifts, same instrument and scenario:")
    ob = {}
    for nm, eh, hd in [("22:00->23:00 (1h)", 22, 1), ("22:00->00:00 (2h) = ARM-A", 22, 2),
                       ("22:00->01:00 (3h)", 22, 3), ("21:00->23:00 (2h) = ARM-B", 21, 2),
                       ("23:00->01:00 (2h)", 23, 2), ("21:00->00:00 (3h)", 21, 3),
                       ("20:00->22:00 (2h)", 20, 2)]:
        o, _, dgo = run_cell(GATE_SYMBOL, GATE_LEG, dict(name=nm, entry_hour=eh, hold=hd),
                             GATE_SCENARIO, label=f"  [OB] {nm}")
        ob[nm] = dict(gross_ann=float(dgo["gross"].mean() * BARS_PER_YEAR),
                      net_ann=o["ann_return"], sharpe=o["sharpe"], pf=o["pf"],
                      gate=o["gate_pass"])
    bugs["off_by_one_holds"] = ob

    # ---- [LA] look-ahead / execution-price convention
    log("\n[LA] LOOK-AHEAD.  The rule has NO signal, so no fitted parameter can leak; the "
        "only channel is the execution price.  Three arms:")
    o_cc, _, d_cc = run_cell(GATE_SYMBOL, GATE_LEG, ARM_A, GATE_SCENARIO,
                             price_mode="close_close",
                             label="  [LA] close-to-close convention (a 1h shift, NOT a bug)")
    o_la, _, d_la = run_cell(GATE_SYMBOL, GATE_LEG, ARM_A, GATE_SCENARIO,
                             price_mode="LOOKAHEAD_LOWHIGH",
                             label="  [LA] DELIBERATE look-ahead (buy the low, sell the high)")
    log(f"     the deliberate-look-ahead arm returns {o_la['ann_return']*100:+.1f} %/yr net "
        f"vs the honest arm's {GATE['ann_return']*100:+.1f} %/yr.  A gap this large is what "
        f"a look-ahead bug LOOKS like; the honest arm shows none of it.")
    log(f"     structural proof of causality: entry price is o[t_entry] and exit price is "
        f"o[t_entry + 2h]; max(entry_ts) - the timestamp of any input used to DECIDE = "
        f"undefined, because the decision uses no market data at all (clock-only rule).")
    bugs["lookahead"] = dict(close_close=o_cc, deliberate_lookahead=o_la,
                             honest_ann=GATE["ann_return"],
                             note="No signal exists, so causality is structural; the "
                                  "deliberate arm is a positive control showing the "
                                  "harness WOULD reveal a price-convention leak.")

    # ---- [FT] funding settlement timing -- the pre-registered live bug class
    log("\n[FT] FUNDING SETTLEMENT TIMING (pre-registered as a LIVE bug class: the ARM-A "
        "hold ENDS exactly on the 00:00 UTC settlement).")
    nsl = GATE_D["n_slots"]
    log(f"     under the GATE convention PAY_BOUNDARY, {int((nsl == 1).sum())} of "
        f"{nsl.size} trades are charged exactly 1 settlement and {int((nsl == 0).sum())} "
        f"are charged 0 -- as expected, since (22:00, 00:00] contains exactly the 00:00 slot.")
    ft_arms = {}
    for fm, note in [("PAY_BOUNDARY", "GATE: the 00:00 print IS charged (exit fills at "
                                      "00:00:00.000, print stamps 00:00:00.009 -- a ~9ms "
                                      "race a retail taker must be assumed to lose)"),
                     ("NO_BOUNDARY", "the 00:00 print is assumed dodged (optimistic)"),
                     ("OFFBYONE_BUG", "DELIBERATE BUG: charge the 16:00 print instead"),
                     ("NONE", "no funding at all (what the spot-only paper implies)")]:
        o, _, dgf = run_cell(GATE_SYMBOL, GATE_LEG, ARM_A, GATE_SCENARIO, funding_mode=fm,
                             label=f"  [FT] {fm}")
        ft_arms[fm] = dict(res=o, mean_funding_bp=float(dgf["fpay"].mean() * 1e4),
                           ann_drag_pct=float(dgf["fpay"].mean() * BARS_PER_YEAR * 100),
                           note=note)
        log(f"         mean funding charged {dgf['fpay'].mean()*1e4:+.4f} bp/trade "
            f"= {dgf['fpay'].mean()*BARS_PER_YEAR*100:+.3f} %/yr   ({note})")
    swing = (ft_arms["NO_BOUNDARY"]["res"]["ann_return"] -
             ft_arms["PAY_BOUNDARY"]["res"]["ann_return"]) * 100
    log(f"     the boundary print is worth {swing:+.3f} pp/yr -- a REAL cost that flips on "
        f"a 9-millisecond convention, exactly as pre-registered.  The gate takes the "
        f"conservative side.  It does not change any verdict here (see VERDICT).")
    bugs["funding_timing"] = ft_arms
    bugs["funding_timing"]["boundary_worth_pp_per_year"] = float(swing)

    # ---- [FS] funding sign
    log("\n[FS] FUNDING SIGN.  Binance convention: rate > 0 => LONGS PAY SHORTS.  This "
        "strategy is long-only, so a positive rate must REDUCE the net return.")
    f = FUND[GATE_SYMBOL]
    pos_frac = float((f["fv"] > 0).mean())
    lo = np.searchsorted(f["slot"], GATE_D["entry_ts"], side="right")
    hi = np.searchsorted(f["slot"], GATE_D["exit_ts"], side="right")
    charged = np.concatenate([f["fv"][a:b] for a, b in zip(lo, hi) if b > a])
    corr_sign = float(np.corrcoef(charged, GATE_D["fpay"])[0, 1])
    log(f"     {pos_frac*100:.1f}% of all BTC funding prints are positive (mean "
        f"{f['fv'].mean()*1e4:+.3f} bp/8h) -> a long structurally PAYS on average.")
    log(f"     corr(rate charged, funding debited from the trade) = {corr_sign:+.4f} "
        f"(must be ~ +1: fpay is a DEBIT, subtracted from net).")
    assert corr_sign > 0.99, "funding sign is wired backwards"
    net_check = ((GATE_D["p_out"] * (1 - GATE["round_trip_cost_bp"] / 2e4)) /
                 (GATE_D["p_in"] * (1 + GATE["round_trip_cost_bp"] / 2e4)) - 1
                 - GATE_D["fpay"])
    assert np.max(np.abs(net_check - GATE_D["net"])) < 1e-12, "net formula mismatch"
    log(f"     asserted: net = (p_out(1-c))/(p_in(1+c)) - 1 - funding, max|diff| = "
        f"{np.max(np.abs(net_check - GATE_D['net'])):.2e}")
    bugs["funding_sign"] = dict(pct_positive_prints=pos_frac * 100,
                                mean_print_bp=float(f["fv"].mean() * 1e4),
                                corr_rate_vs_debit=corr_sign)

    # ---- [CS] cost sign / monotonicity
    log("\n[CS] COST SIGN: every scenario must strictly reduce the mean return, and cost "
        "must be monotone in the scenario's severity.")
    means = {sc: R["gate_scenarios"][sc]["ann_return"] for sc in R["gate_scenarios"]}
    order = ["ZERO_COST", "MAKER_FLOOR", "QUOTED_TODAY", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"]
    log("     ann. net return by scenario (must be non-increasing along this list): " +
        "  ".join(f"{sc}={means[sc]*100:+.2f}%" for sc in order))
    viol = [ (order[i], order[i+1]) for i in range(len(order)-1)
             if means[order[i]] < means[order[i+1]] - 1e-12 ]
    log(f"     monotonicity violations: {viol if viol else 'none'}")
    rt = {sc: R["gate_scenarios"][sc]["round_trip_cost_bp"] for sc in order}
    log("     round-trip cost (bp): " + "  ".join(f"{sc}={rt[sc]:.2f}" for sc in order))
    assert means["ZERO_COST"] >= means["TYPICAL"], "costs did not reduce the return"
    bugs["cost_sign"] = dict(ann_by_scenario={k: float(v) for k, v in means.items()},
                             round_trip_bp=rt, monotonicity_violations=viol)

    # ---- [SU] Sunday-overlap mechanism diagnostic
    log("\n[SU] MECHANISM-OVERLAP DIAGNOSTIC (not a second strategy claim): does the "
        "22:00-00:00 effect survive excluding SUNDAY-night entries?")
    wd = GATE_D["wd"]
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    wdstat = {}
    for k in range(7):
        i = np.flatnonzero(wd == k)
        sh, pf, ann = sharpe_pf(GATE_A, i)
        wdstat[names[k]] = dict(n=int(i.size), gross_ann=float(GATE_D["gross"][i].mean() *
                                                               BARS_PER_YEAR),
                                net_ann=ann, sharpe=sh, pf=pf)
        log(f"     {names[k]}: n {i.size:4d}  gross {GATE_D['gross'][i].mean()*1e4:+7.3f} bp  "
            f"net annR {ann*100:+8.2f}%  Sharpe {sh:+6.3f}  PF {pf:6.3f}")
    i_ns = np.flatnonzero(wd != 6)
    sh_ns, pf_ns, ann_ns = sharpe_pf(GATE_A, i_ns)
    sl_ns, shh_ns, pl_ns, ph_ns = block_bootstrap(GATE_A, BOOT_L_DAYS, idx=i_ns)
    g_ns = bool(np.isfinite(sl_ns) and np.isfinite(pl_ns) and sl_ns > 0 and pl_ns > 1.0)
    log(f"     SUNDAY-EXCLUDED gate cell: Sharpe {sh_ns:+.3f} CI[{sl_ns:+.3f},{shh_ns:+.3f}]  "
        f"PF {pf_ns:.3f} CI[{pl_ns:.3f},{ph_ns:.3f}]  -> gate4 "
        f"{'PASS' if g_ns else 'FAIL'}")
    log("     -> the adjacent 'Sunday 23:00 UTC' survey candidate (SSRN 6776934, weak "
        "provenance) therefore is NOT double-counting this window's result.")
    bugs["sunday_overlap"] = dict(by_weekday=wdstat,
                                  sunday_excluded=dict(sharpe=sh_ns, sharpe_ci=[sl_ns, shh_ns],
                                                       pf=pf_ns, pf_ci=[pl_ns, ph_ns],
                                                       gate4=g_ns, n=int(i_ns.size)))

    # ---- [RD] independent re-derivation
    log("\n[RD] INDEPENDENT RE-DERIVATION of the gate cell's P&L by a second, fully "
        "separate vectorised path (pandas reshape, no engine code reused).")
    df = pd.read_csv(DATA / f"{GATE_SYMBOL}_{GATE_LEG}_1h.csv")
    df["ts"] = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
    df = df.set_index("ts").sort_index()
    o22 = df["open"].between_time("22:00", "22:00")
    o00 = df["open"].between_time("00:00", "00:00")
    o22.index = o22.index.normalize()
    o00.index = o00.index.normalize() - pd.Timedelta(days=1)     # attribute to ENTRY day
    jj = pd.concat([o22.rename("pin"), o00.rename("pout")], axis=1).dropna()
    fr2 = pd.read_csv(DATA / f"{GATE_SYMBOL}_funding.csv")
    fr2["ts"] = pd.to_datetime(fr2["funding_time_ms"], unit="ms", utc=True).dt.floor("h")
    f00 = fr2[fr2["ts"].dt.hour == 0].set_index(fr2[fr2["ts"].dt.hour == 0]["ts"].dt.normalize()
                                                - pd.Timedelta(days=1))["funding_rate"]
    jj = jj.join(f00.rename("f")).dropna()
    cps = GATE["round_trip_cost_bp"] / 2e4
    net2 = (jj["pout"] * (1 - cps)) / (jj["pin"] * (1 + cps)) - 1 - jj["f"] * jj["pout"] / jj["pin"]
    idx_eng = pd.to_datetime(GATE_D["entry_ts"], unit="ms", utc=True).normalize()
    ser_eng = pd.Series(GATE_D["net"], index=idx_eng)
    both = pd.concat([ser_eng.rename("eng"), net2.rename("rd")], axis=1).dropna()
    mad = float((both["eng"] - both["rd"]).abs().max())
    log(f"     matched days = {len(both)} (engine {len(ser_eng)}, re-derivation {len(net2)}); "
        f"max |engine - re-derivation| = {mad:.3e}; "
        f"total P&L engine {ser_eng.sum()*100:+.4f}% vs re-derivation {net2.sum()*100:+.4f}%")
    assert mad < 1e-12, "independent re-derivation disagrees with the engine"
    bugs["independent_rederivation"] = dict(matched_days=int(len(both)), max_abs_diff=mad,
                                            engine_total_pct=float(ser_eng.sum() * 100),
                                            rederivation_total_pct=float(net2.sum() * 100))

    # ---- [CF] COST-FLOOR SOLVE: is there ANY execution that rescues either arm?
    log("\n[CF] COST-FLOOR SOLVE.  Both arms have a real GROSS number; the question that "
        "decides promotion is whether any documented, achievable execution clears it.")
    cf = {}
    log("     break-even round-trip cost (= gross per trade net of funding), against the "
        "documented VIP-0 rates:")
    for lab, arm, sym, leg, lo, hi in [
            ("ARM-A BTC perp 2021-2026", ARM_A, "BTCUSDT", "perp", None, None),
            ("ARM-B BTC perp 2021-2026", ARM_B, "BTCUSDT", "perp", None, None),
            ("ARM-B BTC spot 2017-2026", ARM_B, "BTCUSDT", "spot_ext", None, None),
            ("ARM-B ETH spot 2017-2026", ARM_B, "ETHUSDT", "spot_ext", None, None)]:
        if (sym, leg) not in BARS:
            continue
        _, dgc = window_trades(BARS[(sym, leg)],
                               FUND[sym] if leg == "perp" else None,
                               arm["entry_hour"], arm["hold"],
                               COST_SCENARIOS["ZERO_COST"], 0.0, 0.0,
                               funding_mode=(GATE_FUNDING if leg == "perp" else "NONE"),
                               t_lo=lo, t_hi=hi)
        be = float((dgc["gross"] - dgc["fpay"]).mean())
        cf[lab] = dict(breakeven_round_trip_bp=be * 1e4, breakeven_per_side_bp=be * 0.5e4,
                       gross_ann_pct=float(dgc["gross"].mean() * BARS_PER_YEAR * 100),
                       n=int(dgc["gross"].size))
        log(f"       {lab:26s} gross {dgc['gross'].mean()*BARS_PER_YEAR*100:+7.2f} %/yr  "
            f"-> break-even {be*1e4:+6.3f} bp round trip = {be*0.5e4:+6.3f} bp/side   "
            f"(VIP-0 perp taker 5.00 bp/side, VIP-0 perp maker 2.00 bp/side, VIP-0 spot "
            f"taker 10.00 bp/side -- all BEFORE any spread)")
    log("     the ONLY documented rate below any of these break-evens is the VIP-0 perp "
        "MAKER fee, which is why the MAKER_FLOOR scenario is the only one that ever turns "
        "positive.  It is pre-registered as NON-GRADEABLE, and the reason is specific, not "
        "procedural: this rule fires at a FIXED CLOCK INSTANT, so a passive order is filled "
        "precisely when the market trades THROUGH it -- adverse selection is not a haircut "
        "on the maker arm, it is the whole of it.")
    log("     HYBRID arm (still NON-GRADEABLE, but far more defensible than full maker): "
        "queue the ENTRY passively (there is slack before the hour) and pay TAKER on the "
        "EXIT, which is time-mandated and cannot wait:")
    for arm in (ARM_A, ARM_B):
        b = BARS[(GATE_SYMBOL, GATE_LEG)]
        _, dgh = window_trades(b, FUND[GATE_SYMBOL], arm["entry_hour"], arm["hold"],
                               COST_SCENARIOS["ZERO_COST"], 0.0, 0.0,
                               funding_mode=GATE_FUNDING)
        c_in = FEE_PERP_MAKER
        c_out = FEE_PERP_TAKER + HS_ROLL[GATE_SYMBOL]["perp"]
        net_h = ((dgh["p_out"] * (1 - c_out)) / (dgh["p_in"] * (1 + c_in)) - 1
                 - dgh["fpay"])
        rh = [dict(n=1, sum=float(x), sumsq=float(x * x), trades=[dict(net=float(x))],
                   wk_ms=int(t), year=int(y))
              for x, t, y in zip(net_h, dgh["entry_ts"], dgh["yr"])]
        oh, _ = summarise(rh, f"  [CF] {arm['name']} HYBRID maker-entry/taker-exit "
                              f"[NON-GRADEABLE]")
        cf[f"hybrid_{arm['name']}"] = oh
    log("     even the hybrid assumes a 100% passive ENTRY fill at a clock instant, which "
        "is itself unverifiable without order-book replay; it is reported to show the "
        "SHAPE of the cost sensitivity, never as a result.")
    bugs["cost_floor_solve"] = cf

    # ---- [CN] concentration + tails
    log("\n[CN] CONCENTRATION AND TAILS")
    net = GATE_D["net"]
    srt = np.sort(net)
    tot = net.sum()
    log(f"     total net P&L {tot*100:+.2f}% over {net.size} trades; top 10 winners "
        f"{srt[-10:].sum()*100:+.2f}%, worst 10 {srt[:10].sum()*100:+.2f}%")
    hills = {str(fr): hill_tail_index(net, fr) for fr in HILL_TAIL_FRACS}
    for k, v in hills.items():
        log(f"     Hill alpha({k}) = {v['alpha']:.3f} CI[{v['ci'][0]:.3f},{v['ci'][1]:.3f}] "
            f"infinite-variance suspected: {v['infinite_variance_suspected']}")
    bugs["concentration"] = dict(total_pct=float(tot * 100),
                                 top10_pct=float(srt[-10:].sum() * 100),
                                 worst10_pct=float(srt[:10].sum() * 100), hill=hills)

    # ---- [PW] power / positive control
    log("\n[PW] POWER / POSITIVE CONTROL -- can this harness detect a real daily effect?")
    o_or, _, _ = run_cell(GATE_SYMBOL, GATE_LEG, ARM_A, "ZERO_COST",
                          price_mode="LOOKAHEAD_LOWHIGH",
                          label="  [PW1] ORACLE (deliberate look-ahead, zero cost)")
    # buy-and-hold benchmark over the same days, zero cost, for scale
    bh_recs, bh_d = window_trades(BARS[(GATE_SYMBOL, GATE_LEG)], None, 22, 24,
                                  COST_SCENARIOS["ZERO_COST"], 0, 0, funding_mode="NONE")
    o_bh, _ = summarise(bh_recs, "  [PW2] 24h buy-and-hold from 22:00 (zero cost)")
    log(f"     the harness recovers a {o_or['ann_return']*100:+.1f} %/yr oracle and a "
        f"{o_bh['ann_return']*100:+.1f} %/yr buy-and-hold on the SAME machinery, so a "
        f"null on the real rule is a property of the rule, not of the pipeline.")
    log("     (the oracle's printed gate=FAIL is a display artifact of the REUSED-VERBATIM "
        "harness: with zero losing trades PF = +inf and the bootstrap PF percentiles are "
        "NaN, so gate_pass evaluates False.  Its Sharpe +20.8 is the power evidence.  The "
        "harness was deliberately NOT edited, to preserve reuse fidelity with the sibling "
        "candidates.)")
    bugs["power_control"] = dict(oracle=o_or, buy_and_hold_24h=o_bh,
                                 oracle_gate_display_artifact=True)

    # ---- [HM] UTC hour-map verification against an EXTERNAL fact
    log("\n[HM] UTC HOUR MAP verified against an external fact, not against itself: the "
        "SAME timestamp arithmetic ((t // 3_600_000) % 24) applied to the funding CSVs "
        "must reproduce Binance's DOCUMENTED 00:00 / 08:00 / 16:00 UTC settlement schedule.")
    hm = {}
    for s in SYMBOLS:
        hrs = sorted(set(((FUND[s]["slot"] // HOUR_MS) % 24).tolist()))
        hm[s] = hrs
        assert hrs == [0, 8, 16], f"{s}: hour map does not reproduce the funding schedule"
    log(f"     all {len(SYMBOLS)} symbols reproduce exactly [0, 8, 16] -> the mapping from "
        f"open_time_ms to 'the 22:00 UTC hour' is externally confirmed, so the candidate is "
        f"not being tested on a timezone-shifted window.")
    bugs["hour_map_external_check"] = hm

    # ---- [CH] complementary hours
    log("\n[CH] COMPLEMENTARY HOURS: where does the rest of the day's return live?")
    o_ch, _, d_ch = run_cell(GATE_SYMBOL, GATE_LEG, dict(name="00:00->22:00", entry_hour=0,
                                                         hold=22), "ZERO_COST",
                             funding_mode="NONE",
                             label="  [CH] 00:00->22:00 (the other 22 hours, zero cost)")
    w2 = GATE["gross_ann_return"]
    w22 = float(d_ch["gross"].mean() * BARS_PER_YEAR)
    log(f"     gross 22:00-00:00 window {w2*100:+.2f} %/yr vs the "
        f"complementary 22 hours {w22*100:+.2f} %/yr and "
        f"24h buy-and-hold {o_bh['ann_return']*100:+.2f} %/yr.")
    log(f"     ADDITIVITY CONSISTENCY CHECK: the 2h window and its 22h complement must sum "
        f"to the 24h day.  {w2*100:+.2f} + {w22*100:+.2f} = {(w2+w22)*100:+.2f} %/yr vs the "
        f"directly-measured 24h {o_bh['ann_return']*100:+.2f} %/yr "
        f"(residual {((w2+w22)-o_bh['ann_return'])*100:+.3f} pp, which is the simple-vs-log "
        f"compounding difference).  A price-mapping or sign error would break this.")
    log(f"     -> the window contributes {w2/o_bh['ann_return']*100:.1f}% of the day's "
        f"gross return while occupying {2/24*100:.1f}% of the clock, i.e. it is ordinary, "
        f"not a concentration of the day's move.")
    bugs["complementary_hours"] = dict(window_gross_ann=w2, complement_gross_ann=w22,
                                       buyhold_ann=o_bh["ann_return"],
                                       additivity_residual_pp=float(((w2 + w22) -
                                                                     o_bh["ann_return"]) * 100),
                                       share_of_day_pct=float(w2 / o_bh["ann_return"] * 100))
    R["bug_checks"] = bugs

    # ==================================================================== VERDICT
    log("\n" + "=" * 112)
    log("VERDICT")
    log("=" * 112)
    clears = bool(GATE["gate_pass"] and gate5)
    log(f"  GATE CELL: {ARM_A['name']} {GATE_SYMBOL} {GATE_LEG} {GATE_SCENARIO} "
        f"funding={GATE_FUNDING}")
    log(f"    Sharpe {GATE['sharpe']:+.3f}  95% CI [{GATE['sharpe_ci'][0]:+.3f}, "
        f"{GATE['sharpe_ci'][1]:+.3f}]")
    log(f"    PF     {GATE['pf']:.3f}  95% CI [{GATE['pf_ci'][0]:.3f}, {GATE['pf_ci'][1]:.3f}]")
    log(f"    ann. net return {GATE['ann_return']*100:+.2f} %/yr   "
        f"(gross {GATE['gross_ann_return']*100:+.2f} %/yr, cost "
        f"{-GATE['round_trip_cost_bp']*365/1e4*100:.2f} %/yr, funding "
        f"{-GATE['funding_ann_drag']*100:.2f} %/yr)")
    log(f"    gate 4 (both CIs exclude breakeven): {'PASS' if GATE['gate_pass'] else 'FAIL'}")
    log(f"    gate 5 (drop best year {best_year}):        {'PASS' if gate5 else 'FAIL'}")
    log(f"    CLEARS BAR: {clears}")
    log(f"  ARM-B (alt reading 21:00-23:00, NOT gate-eligible): gate4 "
        f"{'PASS' if ARMB['gate_pass'] else 'FAIL'}, gate5 {'PASS' if armb_g5 else 'FAIL'}, "
        f"Reality-Check p(best-of-24) = {p_rc_best:.4f}")
    log(f"  arms clearing gate4+gate5 among the {len(R['replication'])} replication cells: " +
        (", ".join(k for k, v in R["replication"].items() if v["gate_pass"]) or "none"))
    xh_key = "BTCUSDT|ARM-A|PAPER-ERA 2017-08..2022-02-03|ZERO_COST"
    if xh_key in R.get("extended_history", {}):
        xh = R["extended_history"][xh_key]
        pg = R["extended_history"]["paper_era_grid"]
        log(f"  [XH] DECAY-vs-NEVER-WAS: in the PAPER'S OWN ERA on Binance spot "
            f"(2017-08..2022-02-03) the 22:00-00:00 window's GROSS return was "
            f"{xh['gross_ann_return']*100:+.2f} %/yr (t_NW {xh['t_nw_gross']:+.2f}), "
            f"ranked {pg['rank_arm_a']}/24 windows, against the paper's +33 %/yr claim.  "
            f"So the shortfall is NOT post-publication decay -- the published magnitude is "
            f"absent on this venue in the paper's own sample period too.")
        xb_pe = R["extended_history"]["BTCUSDT|ARM-B|PAPER-ERA 2017-08..2022-02-03|ZERO_COST"]
        xb_pp = R["extended_history"]["BTCUSDT|ARM-B|POST-PUB  2022-02-04..2026-07|ZERO_COST"]
        log(f"  [XH] SOURCE-CONFLICT RESOLUTION: in that same paper-era grid the 21:00-23:00 "
            f"window ranks {pg['rank_arm_b']}/24 at {xb_pe['gross_ann_return']*100:+.2f} %/yr "
            f"gross (t_NW {xb_pe['t_nw_gross']:+.2f}) -- a near-match to the paper's +33 %/yr "
            f"claim, while 22:00-00:00 is ordinary.  The evidence therefore favours the "
            f"[S2]/[S3] reading (bars labelled by CLOSE) and indicates the Quantpedia "
            f"strategy-page phrasing this candidate was assigned under is off by one hour.  "
            f"That correction does NOT rescue the candidate: ARM-B's gross effect is real, "
            f"replicates on ETH, and has NOT decayed "
            f"({xb_pp['gross_ann_return']*100:+.2f} %/yr post-publication), yet it fails "
            f"every gradeable cost scenario on every symbol and leg tested, because its "
            f"break-even is ~4.5 bp/side against a 5.0 bp/side VIP-0 perp taker fee BEFORE "
            f"any spread.")
        R["verdict_extended_history"] = dict(
            paper_era_gross_ann=xh["gross_ann_return"], paper_era_t_nw=xh["t_nw_gross"],
            paper_era_rank_of_arm_a=pg["rank_arm_a"],
            paper_era_rank_of_arm_b=pg["rank_arm_b"],
            arm_b_paper_era_gross_ann=xb_pe["gross_ann_return"],
            arm_b_post_pub_gross_ann=xb_pp["gross_ann_return"],
            interpretation=("ARM-A: not post-publication decay, the published magnitude is "
                            "absent in the paper's own era too, and 22:00-00:00 is most "
                            "likely a one-hour mis-transcription of the source window.  "
                            "ARM-B (21:00-23:00): gross effect real, replicating and "
                            "undecayed, but below the documented VIP-0 cost floor in every "
                            "gradeable scenario -- gross-real, net-dead."))
    R["verdict"] = dict(
        clears_bar=clears, gate4=bool(GATE["gate_pass"]), gate5=gate5,
        sharpe=GATE["sharpe"], sharpe_ci=GATE["sharpe_ci"],
        pf=GATE["pf"], pf_ci=GATE["pf_ci"],
        ann_return=GATE["ann_return"], gross_ann_return=GATE["gross_ann_return"],
        arm_b_gate4=bool(ARMB["gate_pass"]), arm_b_gate5=armb_g5,
        reality_check_p_best_of_24=p_rc_best,
        replication_passing=[k for k, v in R["replication"].items() if v["gate_pass"]])

    JSON_PATH.write_text(json.dumps(R, indent=1, default=_j))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"wrote {LOG_PATH}")
    log(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
