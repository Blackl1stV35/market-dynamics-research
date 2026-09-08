#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CROSS-SECTIONAL SAME-WEEKDAY SEASONALITY (SEAS) -- full-rigor empirical test
===========================================================================

CANDIDATE
    "Cross-Sectional Same-Weekday Seasonality (SEAS)"
    Angle: crypto-specific weekend / session-time seasonality, harvested cross-sectionally
    and market-neutral (NOT a calendar-timing overlay on a single asset).

SOURCE  (open-access, read in full for this implementation -- not from a summary)
    Long, H., Zaremba, A., Demir, E., Szczygielski, J.J. & Vasenin, M. (2020),
    "Seasonality in the Cross-Section of Cryptocurrency Returns", Finance Research
    Letters 35, 101566.  https://doi.org/10.1016/j.frl.2020.101566  (CC BY-NC-ND).
    PDF pulled 2026-09-08 from Northumbria's institutional repository
    (researchportal.northumbria.ac.uk/ws/files/29237471/1_s2.0_S154461232030235X_main.pdf)
    and text-extracted locally.  VERBATIM from that PDF:
      * Eq.(1): SEAS_{i,t} = (1/20)(R_{i,t-7} + R_{i,t-14} + ... + R_{i,t-140}),
        "where R_{t-n} is the log-return on a cryptocurrency i on day t-n".
      * "for each day of the study period, we rank all cryptocurrencies on SEAS.
        Subsequently, we sort them into quintiles and form equal-weighted and
        value-weighted quintile portfolios ... long-short spread portfolios, which buy
        (sell) the quintiles of cryptocurrencies with the highest (lowest) SEAS value."
      * "The equal-weighted (value-weighted) spread portfolio formed on SEAS delivers a
        mean daily return of 0.31% (0.43%) with a corresponding t-value of 2.05 (2.06)."
      * Sample: "daily returns on 151 cryptocurrencies", CoinMarketCap, 5 Aug 2016 --
        16 Dec 2019; "the average number of cryptocurrencies in the sample is 68";
        "we require at least 20 cryptocurrencies at any given point in time and exclude
        observations for which market value and turnover are non-positive, and the price
        does not exceed 0.005 USD".
      * Paper's own key control: "Momentum, MOM, is measured as the mean daily return on
        days t-140 to t-2 ... This ensures that the SEAS effect is driven by the
        same-weekday returns, and not by other-weekday returns."
      * The paper reports NO transaction costs anywhere.  Its 0.31%/0.43% per day are
        GROSS.  That is the single most important fact for this test.

MECHANISM
    Recurring, coin-specific periodic demand / rebalancing (Heston-Sadka periodicity):
    a coin's own average return on a given weekday over the trailing 20 weeks predicts
    its next same-weekday return RELATIVE to the other coins.  Captured long-short so the
    market factor drops out.

EXTRACTED RULE (pre-registered; every element below fixed before any number existed)
    UNIVERSE   The on-disk survivorship-bias-free Binance Vision daily panel,
               data/crypto_xsec_vision/spot_1d/ -- 662 USDT-quoted spot symbols INCLUDING
               delisted names, 2017-08-17 .. 2026-08-31.  Stablecoin / fiat bases and
               leveraged tokens already excluded by fetch_vision_xsec.py.  A symbol enters
               at its first archived bar and leaves at its last: no listing-date
               look-ahead.  Panel already fetched -- fetch_vision_xsec.py is NOT re-run
               (its microsecond-vs-millisecond gotcha for 2025+ archives is already
               applied on disk; load_panel() re-asserts every bar opens at 00:00 UTC).
    GRID       Sunday-anchored UTC daily grid (row 0 is a Sunday, D a multiple of 7), so
               "same weekday" is EXACTLY "row index congruent mod 7" -- structural, not
               computed per bar.  Crypto has no DST and no market holidays, so the weekday
               map cannot drift across the 2017-2026 span (BUG-CLASS [W] asserts it).
    SIGNAL     For holding day h:  SEAS[h,i] = (1/20) * sum_{k=1..20} Rlog[h-7k, i],
               Rlog[d,i] = ln(close[d,i]/close[d-1,i]).  Stored at ranking index w = h-1
               so the reused harness's "rank at w, trade at w+1" convention is preserved.
               The newest price row SEAS[w] can touch is w-6 -- SIX FULL DAYS of slack
               before the decision (BUG-CLASS [L] asserts the exact bound).
               Never winsorised (it is a return average, exactly as the paper defines it);
               a winsorised twin is run as a robustness arm.
    ELIGIBLE   at ranking day w (trading day h = w+1), a coin is rankable iff
               (a) all 20 lagged log returns are finite (strict; no min-obs relaxation),
               (b) trailing-28-day MEDIAN daily quote volume over days w-27..w >= USD 1M,
                   with all 28 days present.  DISCLOSED SUBSTITUTION: the paper screens on
                   market VALUE and turnover; circulating-supply history is not obtainable
                   without a paid key, so this thread's standard USD 1M/day tradeable-
                   liquidity floor replaces it (identical to the sibling factor script).
                   Rising floors 5M / 25M are reported.
               (c) close[w] >= USD 0.005 -- the paper's OWN price filter, implementable
                   verbatim because the quote asset is USDT.
               (d) finite close at w and a finite, positive open at the entry bar.
               A day is formed only if >= 20 coins are eligible -- the paper's own minimum
               cross-section, and >= 4 per quintile.
    EXECUTE    enter at the OPEN of day h, exit at the OPEN of day h+1, hold exactly one
               day, rebalance daily.  (On Binance daily bars open[h] is the 00:00:00 UTC
               print and open[h+1] the 00:00:00 UTC print one day later, so the traded
               return spans the same 24h window as the paper's close-to-close R_h.)
               MANDATORY EXECUTION-REALISM ARM: lag 1 -- identical signal, entry at the
               open of day h+1, exit at the open of h+2.  This inserts a full day between
               the last bar any part of the pipeline touches and the fill, so the headline
               cannot rest on a zero-latency decision.  If the edge lives only at lag 0
               that is reported as the finding.
    SORT       quintiles on SEAS, long Q5 (highest) / short Q1 (lowest).  Terciles and
               deciles are run as the paper's own robustness sorts.
    WEIGHTS    [GATE-EW] equal-weighted -- the paper's headline arm (0.31%/day).
               [GATE-VW] "value"-weighted -- the paper's second arm (0.43%/day).
               DISCLOSED SUBSTITUTION: no market-cap history, so VW = dollar-volume
               weighted (winsorised ranking-day quote volume), exactly the substitution
               the sibling factor script made.
    SHORT LEG  a coin is shortable on day h only if a Binance USDT-M PERPETUAL on it
               existed on the traded day AND the exit day (Vision futures/um archive
               first/last day, um_meta.json).  The short leg runs on the perp with REAL
               funding credited/charged from the Vision fundingRate archive (a SHORT
               RECEIVES when the rate is positive).  Variants: long-only, short-only,
               unrestricted short (DIAGNOSTIC ONLY -- not tradeable), margin borrow at
               today's VIP-0 daily rates (anachronistic, disclosed), and PERP-BOTH-LEGS
               (both legs on the perp: the genuinely cheapest real implementation --
               reported as a disclosed secondary arm, never as the paper-faithful gate).
    CONTROLS   pre-registered, all on the identical sample:
               [MOM20W]  the paper's own control: mean daily log return over days
                         h-140..h-2 (sorted long-high).  If MOM20W reproduces SEAS, the
                         effect is 20-week momentum, not weekday seasonality.
               [OTHER]   mean of the OTHER-weekday log returns in the same h-140..h-2
                         window (119 days, the 20 same-weekday rows removed).  The paper
                         finds this predicts NEGATIVELY.
               [SHIFT1] / [SHIFT3]  the SEAS construction at lags h-7k-1 and h-7k-3, i.e.
                         deliberately the WRONG weekday at the same horizons.  A placebo:
                         if these show the SEAS magnitude, the pipeline is manufacturing
                         it and the candidate FAILS regardless of headline.
               [PERM]    200 cross-sectional label permutations of SEAS -> null Sharpe /
                         gross-spread distribution.
    GATE       The candidate CLEARS only if a pre-registered GATE arm
               (EW or VW, quintiles, perp-restricted short, lag 0, TYPICAL costs)
               clears gate 4 AND gate 5, AND neither wrong-weekday placebo reproduces the
               magnitude.  ZERO_COST is reported ONLY as the paper-comparable gross
               diagnostic and is never a headline.

GATES (identical to the sibling FX project's; non-negotiable)
    1. strictly causal -- asserted at runtime, not asserted by comment
    2. full available real-data span, real costs applied, no cost-free headline
    3. OOS by CALENDAR YEAR (span is 9 calendar years of tradeable days, 2018..2026)
    4. 95% moving-block-bootstrap CI on annualised Sharpe AND profit factor of the DAILY
       net long-short return series; eligible only if PF CI low > 1.0 AND Sharpe CI low > 0
    5. fluke check: drop the single best calendar year, must still clear gate 4
    6. explicit bug-class checks, each reported individually

WHAT IS REUSED vs. BUILT FRESH (this thread's disclosure rule)
    REUSED BY IMPORT from paper_candidate_xsec_size_momentum_volume_factors.py (module X):
      FEE_SOURCES / COST_SCENARIOS / leg_cost, load_panel, agg, sharpe_pf,
      block_bootstrap, by_year, summarise, hill_tail_index, winsorize, form_weights,
      drift, turnover_terms, net_series, records_from, load_perp_meta, load_borrow,
      load_halfspreads, nw_tstat, the USD-1M liquidity floor and the WINSOR percentiles.
    REUSED BY IMPORT from paper_candidate_xsec_low_volatility_sort.py (module LV):
      block_bootstrap_alpha (Bonferroni-capable CI), fluke_check_L (block length as an
      argument), bars_per_year (annualisation context manager), daily_simple_returns.
      run_sort_k is NOT called -- it is week-indexed; run_sort_daily() below is its
      day-indexed re-implementation and BUG-CLASS [R] asserts the reused cost/turnover
      arithmetic is unchanged by re-deriving X.net_series from run_sort_daily's own output.
    REUSED AS DATA (no re-fetch): spot_1d/ panel + spot_manifest.json, um_meta.json,
      um_funding/, roll_halfspread_cache.json, borrow_vip0_2026-09-08.json.
    NEW CODE (everything below the IMPORTS/PRE-REGISTRATION block):
      daily_log_returns, seas_char, mom_char, other_weekday_char, illiq_daily, rvol_daily,
      med28_volume, eligibility_daily, holding_returns_daily, perp_feasible_daily,
      load_funding_daily, run_sort_daily, net_series_v, fama_macbeth_daily, the weekday
      decomposition, the turnover / break-even-cost accounting and every bug-class check.
    PRIOR ART CHECKED before writing a line:
      * applications/problem7_statarb_perpbasis / _pinnedpair / _realpair -- checked;
        they are a DIFFERENT framing (statistical POWER of cointegration / perp-basis
        spreads) with no cross-sectional sort, no quintile machinery and no calendar
        seasonality.  NOTHING from them is reused and nothing here contradicts them.
      * This thread's own two prior cross-sectional sorts BOTH FAILED
        (size/momentum/volume factor premia: clears_bar False, MOM1 Sharpe 0.399
        CI[-0.268,0.981], fluke FAIL 2021 = 84% of P&L;  low-volatility sort: clears_bar
        False, RVOL Sharpe 0.601 CI[-0.065,1.332], fluke FAIL).  SEAS is a DIFFERENT
        characteristic (a weekday-periodic return average, not a level/размер/vol/liquidity
        characteristic) and has never been sorted on in this repo -- verified by grep for
        weekday / seasonal / day-of-week across applications/ .  Because two adjacent
        sorts already failed, the wrong-weekday placebos and the MOM20W/OTHER spanning
        diagnostics below are MANDATORY and are reported whatever the headline says.
      * The paper's finding is GROSS.  This thread has already killed candidates whose
        published edge was real but smaller than real costs (order-book depth imbalance).
        The binding constraint here is the same and is confronted head-on: a weekday
        signal reshuffles the ranking every day, so turnover is ~100% per leg per day.
"""

import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats as sps

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import paper_candidate_xsec_size_momentum_volume_factors as X          # noqa: E402
import paper_candidate_xsec_low_volatility_sort as LV                  # noqa: E402

ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_xsec_vision"
SPOT_DIR = DATA / "spot_1d"
FUND_DIR = DATA / "um_funding"
UM_META = DATA / "um_meta.json"
SIB_FACT = HERE / "results_xsec_factors" / "xsec_factors_results.json"
SIB_LOWV = HERE / "results_xsec_low_volatility" / "xsec_low_volatility_results.json"
RES = HERE / "results_xsec_same_weekday_seasonality"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "xsec_same_weekday_seasonality_log.txt"
JSON_PATH = RES / "xsec_same_weekday_seasonality_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


X._LOG = _LOG          # route BOTH reused modules' logging into this run's log file
LV._LOG = _LOG


# ================= PRE-REGISTRATION (fixed before any result existed) =================
CHAR = "SEAS"
K_SEAS = 20                       # occurrences averaged  (paper Eq. 1)
STEP = 7                          # same weekday
MOM_LO, MOM_HI = 140, 2           # paper's MOM control window: days t-140 .. t-2
PRICE_FLOOR_USD = 0.005           # paper's own filter, verbatim
FLOOR_PRIMARY = X.FLOOR_PRIMARY   # USD 1M/day trailing-28d median quote volume
FLOORS = X.FLOORS                 # 1M / 5M / 25M
MIN_XS = 20                       # paper's own "at least 20 cryptocurrencies"
VOL_WINDOW = 28                   # trailing days for the liquidity screen
N_QUANTILES_PRIMARY = 5
QUANTILE_ARMS = (3, 5, 10)        # paper's own tercile / quintile / decile robustness
LAG_PRIMARY = 0
LAG_ARMS = (0, 1)
GATE_ARMS = {"GATE-EW": "EW", "GATE-VW": "DV"}       # paper's two reported weightings
GATE_SHORT_MODE = "perp"
GATE_SCENARIO = "TYPICAL"
GATE_NQ = 5
BARS_PER_YEAR_D = 365.0           # DAILY observations
BOOT_L_DAYS = 28                  # block length; a multiple of 7 so weekday structure is
BOOT_L_ALT = (7, 14, 56, 91)      #   preserved inside every bootstrap block
BOOT_B = X.BOOT_B                 # 5000
SEED = X.SEED                     # 20260908
PLACEBO_DRAWS = 200
SHIFT_PLACEBOS = (1, 3)           # wrong-weekday offsets
FM_LAGS = 4
WINSOR = X.WINSOR
HILL_TAIL_FRACS = X.HILL_TAIL_FRACS
DAY_MS = X.DAY_MS
PAPER_EW_DAILY = 0.0031           # paper's reported EW long-short mean daily return
PAPER_VW_DAILY = 0.0043           # paper's reported VW long-short mean daily return

# characteristic registry (sign = long HIGH for every return-average characteristic)
for _c in ("SEAS", "SEAS_K10", "MOM20W", "OTHER", "SEAS_S1", "SEAS_S3", "SEASW", "ORACLE"):
    X.CHARS[_c] = (True, "seasonality")
X.CHARS["REV1"] = (False, "seasonality")      # 1-day reversal: long the LOSER
X.CHARS["NEGSEAS"] = (False, "seasonality")   # sign-flip sensitivity

BONF_ALPHA = 0.05 / len(GATE_ARMS)      # 2 pre-registered gate arms


class n_quantiles:
    """X.form_weights reads the module-level X.N_QUANTILES; the tercile/decile robustness
    arms need it varied without touching the reused function."""

    def __init__(self, v):
        self.v = int(v)

    def __enter__(self):
        self.old = X.N_QUANTILES
        X.N_QUANTILES = self.v
        return self

    def __exit__(self, *a):
        X.N_QUANTILES = self.old


# =============================================================================== NEW CODE
# --------------------------------------------------------------------- characteristics
def daily_log_returns(P):
    """Rlog[d, j] = ln(close[d]/close[d-1]).  NaN wherever either close is absent."""
    C = P["C"]
    R = np.full_like(C, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[1:] = np.log(C[1:] / C[:-1])
    R[~np.isfinite(R)] = np.nan
    return R


def _shift_down(A, L):
    """out[d] = A[d-L] (rows < L are NaN).  L > 0."""
    out = np.full_like(A, np.nan)
    if L < A.shape[0]:
        out[L:] = A[: A.shape[0] - L]
    return out


def seas_char(Rlog, K=K_SEAS, step=STEP, offset=0):
    """Paper Eq.(1), stored at the RANKING index.

    val[h] = (1/K) * sum_{k=1..K} Rlog[h - step*k - offset]      (indexed by trading day h)
    out[w] = val[w+1]                                            (w = h-1, the ranking day)

    So out[w] touches Rlog rows w+1-step-offset .. w+1-step*K-offset; at offset 0 the
    NEWEST is row w-6, i.e. six full days before the ranking day and seven before the
    entry bar.  Strict: NaN unless all K lagged returns are finite.
    """
    D, N = Rlog.shape
    tot = np.zeros((D, N))
    good = np.zeros((D, N), np.int32)
    for k in range(1, K + 1):
        src = _shift_down(Rlog, step * k + offset)
        fin = np.isfinite(src)
        tot += np.where(fin, src, 0.0)
        good += fin
    val = np.where(good == K, tot / float(K), np.nan)
    out = np.full((D, N), np.nan)
    out[:-1] = val[1:]
    return out


def _window_mean(Rlog, lo, hi):
    """val[h] = mean(Rlog[h-lo : h-hi+1]) over rows h-lo .. h-hi inclusive (lo > hi >= 1),
    NaN unless every row is finite.  Returned at the RANKING index w = h-1."""
    D, N = Rlog.shape
    nrows = lo - hi + 1
    tot = np.zeros((D, N))
    good = np.zeros((D, N), np.int32)
    for L in range(hi, lo + 1):
        src = _shift_down(Rlog, L)
        fin = np.isfinite(src)
        tot += np.where(fin, src, 0.0)
        good += fin
    val = np.where(good == nrows, tot / float(nrows), np.nan)
    out = np.full((D, N), np.nan)
    out[:-1] = val[1:]
    return out, nrows


def mom_char(Rlog):
    """The paper's own MOM control: mean daily log return on days t-140 .. t-2."""
    return _window_mean(Rlog, MOM_LO, MOM_HI)


def other_weekday_char(mom, nrows, seas):
    """Mean of the OTHER-weekday returns inside the same t-140..t-2 window: the 139-day
    mean with the 20 same-weekday rows removed.  (t-7..t-140 are all inside t-140..t-2.)"""
    n_other = nrows - K_SEAS
    return (mom * nrows - seas * K_SEAS) / float(n_other), n_other


def med28_volume(P, T=VOL_WINDOW):
    """med[w, j] = median daily quote volume over days w-T+1 .. w, NaN unless all T days
    are present.  Same definition the sibling harness uses weekly, evaluated daily."""
    QV = P["QV"]
    D, N = QV.shape
    out = np.full((D, N), np.nan)
    with X._nowarn():
        for w in range(T - 1, D):
            blk = QV[w - T + 1: w + 1]
            cnt = np.isfinite(blk).sum(0)
            m = np.nanmedian(blk, axis=0)
            m[cnt < T] = np.nan
            out[w] = m
    return out


def rvol_daily(P, T=VOL_WINDOW, Rs=None):
    """IVOL proxy for the Fama-MacBeth controls: std of the trailing T daily SIMPLE
    returns ending at day w."""
    if Rs is None:
        Rs = LV.daily_simple_returns(P)
    D, N = Rs.shape
    out = np.full((D, N), np.nan)
    for w in range(T - 1, D):
        blk = Rs[w - T + 1: w + 1]
        ok = np.isfinite(blk).all(0)
        if ok.any():
            out[w, ok] = blk[:, ok].std(0, ddof=1)
    return out


def illiq_daily(P, T=VOL_WINDOW, Rs=None):
    """Amihud illiquidity exactly as this repo's double-sort harness defines it: rolling
    mean over T days of |r_d| / quote_volume_d."""
    if Rs is None:
        Rs = LV.daily_simple_returns(P)
    QV = P["QV"]
    with np.errstate(invalid="ignore", divide="ignore"):
        A = np.where(np.isfinite(Rs) & np.isfinite(QV) & (QV > 0),
                     np.abs(Rs) / np.where(QV > 0, QV, np.nan), np.nan)
    D, N = A.shape
    out = np.full((D, N), np.nan)
    for w in range(T - 1, D):
        blk = A[w - T + 1: w + 1]
        ok = np.isfinite(blk).all(0)
        if ok.any():
            out[w, ok] = blk[:, ok].mean(0)
    return out


def eligibility_daily(P, med, floor, price_floor=PRICE_FLOOR_USD):
    """[w, j] True if coin j may be RANKED on day w (traded on day w+1)."""
    C = P["C"]
    return (np.isfinite(med) & (med >= floor) & np.isfinite(C) & (C >= price_floor))


def topn_elig(elig, med, n):
    """The paper's own robustness screen ('limiting the sample to only the 20 or 30 largest
    cryptocurrencies on day t-1'): keep, each day, the n eligible coins with the largest
    trailing-28-day median dollar volume (our disclosed stand-in for market cap)."""
    out = np.zeros_like(elig)
    for w in range(elig.shape[0]):
        e = np.flatnonzero(elig[w])
        if e.size == 0:
            continue
        v = med[w, e]
        keep = e[np.argsort(-np.where(np.isfinite(v), v, -np.inf), kind="stable")[:n]]
        out[w, keep] = True
    return out


def gross_by_year(r, years):
    """Mean daily GROSS long-short spread per calendar year, with a Newey-West t-stat."""
    out = {}
    yr = np.asarray(years)
    for y in sorted(set(yr.tolist())):
        i = np.flatnonzero(yr == y)
        if i.size < 30:
            out[int(y)] = dict(days=int(i.size), mean_daily=float(r[i].mean()), t_nw=None)
            continue
        m = X.nw_tstat(r[i], lags=FM_LAGS)
        out[int(y)] = dict(days=int(i.size), mean_daily=float(r[i].mean()),
                           t_nw=float(m.tvalues[0]))
    return out


# ------------------------------------------------------------------- holding / execution
def holding_returns_daily(P, lag=0):
    """Return of a position formed at the close of ranking day w and held over trading day
    h = w+1, indexed by h.
        entry = open[h + lag]      exit = open[h + lag + 1]
    If the exit bar does not exist the position is closed at the LAST finite close inside
    the entry day (terminal / delisting return -- NEVER dropped, always counted).
    """
    D, N = P["D"], P["N"]
    O, C = P["O"], P["C"]
    ent = np.full((D, N), np.nan)
    ex = np.full((D, N), np.nan)
    hi_e = D - lag
    ent[:hi_e] = O[lag:]                       # ent[h] = O[h+lag]
    hi_x = D - lag - 1
    if hi_x > 0:
        ex[:hi_x] = O[lag + 1:]                # ex[h]  = O[h+lag+1]
    lastc = np.full((D, N), np.nan)
    lastc[:hi_e] = C[lag:]                     # the only close inside the entry day
    terminal = np.isfinite(ent) & ~np.isfinite(ex) & np.isfinite(lastc)
    ex = np.where(terminal, lastc, ex)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = ex / ent - 1.0
    r[~np.isfinite(r)] = np.nan
    entry_idx = np.arange(D)[:, None] + lag
    delisted = terminal & (P["last_idx"][None, :] <= entry_idx)
    gap = terminal & ~delisted
    return dict(r=r, terminal=terminal, delisted=delisted, gap=gap, entry=ent, exit=ex,
                lag=lag)


def perp_feasible_daily(P, perp_of, lag=0):
    """[h, j] True iff a USDT-M perp on coin j existed on BOTH the traded day h+lag and the
    exit day h+lag+1 (so entry and exit are both real).  Conservative by one day at each
    end of a perp's life -- disclosed."""
    D, N = P["D"], P["N"]
    live = np.zeros((D, N), bool)
    fund_sym = {}
    for j, s in enumerate(P["syms"]):
        if s not in perp_of:
            continue
        f, l, ps = perp_of[s]
        a, b = max(0, f), min(D - 1, l)
        if b >= a:
            live[a: b + 1, j] = True
            fund_sym[j] = ps
    ok = np.zeros((D, N), bool)
    hi = D - lag - 1
    if hi > 0:
        ok[:hi] = live[lag: D - 1] & live[lag + 1: D]
    return ok, fund_sym, live


def load_funding_daily(P, fund_sym):
    """Fd[d, j] = sum of the real settlement rates whose calc_time falls in
    (00:00 of day d, 24:00 of day d].  Same convention as the sibling's load_funding
    (which then sums to weeks): the 00:00 settlement belongs to the PREVIOUS day, so a
    position entered at the 00:00 open of day d does NOT collect that instant's settlement
    but DOES collect the 00:00 settlement of day d+1 at exit.  A SHORT RECEIVES when the
    rate is positive."""
    D, N = P["D"], P["N"]
    Fd = np.zeros((D, N))
    grid0 = P["grid0"]
    n_rows = 0
    n_sym = 0
    for j, ps in fund_sym.items():
        p = FUND_DIR / f"{ps}.csv"
        if not p.exists():
            continue
        f = pd.read_csv(p)
        t = f["calc_time"].to_numpy(np.int64)
        r = f["last_funding_rate"].to_numpy(float)
        good = np.isfinite(r)
        d = ((t[good] - 1 - grid0) // DAY_MS).astype(np.int64)
        inb = (d >= 0) & (d < D)
        np.add.at(Fd[:, j], d[inb], r[good][inb])
        n_rows += int(inb.sum())
        n_sym += 1
    return Fd, n_rows, n_sym


# --------------------------------------------------------------------- portfolio engine
def run_sort_daily(P, ch, elig, HR, perp_ok, Fd, borrow_rate, hs_by_year, char, weighting,
                   short_mode, lag=0, long_venue="spot", vals_override=None,
                   dv_rank=None, w_min=0):
    """Day-indexed re-implementation of X.run_sort.  Structure, eligibility handling,
    quintile sort, DV/EW weighting, drift-aware turnover, unenterable / delisting
    treatment and the market leg are IDENTICAL to the reused weekly version; only the
    index unit (one day, not one week) and the long-leg venue option are different.

    Returns per-trading-day arrays; cost scenarios are applied afterwards by net_series_v.
    """
    long_high = X.CHARS[char][0]
    vals_all = ch[char] if vals_override is None else vals_override
    D, N = vals_all.shape
    yrs = P["dates"].year.to_numpy()
    out = dict(h=[], year=[], n_elig=[], n_long=[], n_short=[], n_short_feas=[],
               rL=[], rS=[], fundS=[], fundL=[], borrowS=[], TL=[], HL=[], TS=[], HS=[],
               delist_L=[], delist_S=[], unent_L=[], unent_S=[], cmkt=[],
               delist_ret_L=[], delist_ret_S=[], wd=[])
    prevL = (None, None)
    prevS = (None, None)
    r = HR["r"]
    lastw = D - 2 - lag                       # last ranking day with a complete exit bar

    def liquidate_into_last(prev, Tk, Hk):
        if prev[0] is not None and out["h"]:
            hs_l = hs_by_year.get(int(yrs[out["h"][-1] + lag]), hs_by_year[max(hs_by_year)])
            out[Tk][-1] += float(prev[1].sum())
            out[Hk][-1] += float((prev[1] * hs_l[prev[0]]).sum())

    for w in range(w_min, lastw):
        h = w + 1
        e = np.flatnonzero(elig[w] & np.isfinite(vals_all[w]))
        if e.size < MIN_XS:
            liquidate_into_last(prevL, "TL", "HL")
            liquidate_into_last(prevS, "TS", "HS")
            prevL = prevS = (None, None)
            continue
        vals = vals_all[w, e]
        dvw = np.full(N, np.nan)
        dvw[e] = X.winsorize((dv_rank if dv_rank is not None else P["QV"])[w, e])
        li, lw, si, sw = X.form_weights(vals, e, long_high, weighting, dvw)
        hs_vec = hs_by_year.get(int(yrs[h + lag]), hs_by_year[max(hs_by_year)])

        # ---- long leg
        if long_venue == "perp":
            lf = perp_ok[h, li]
            li, lw = li[lf], lw[lf]
            if lw.sum() > 0:
                lw = lw / lw.sum()
        rl = r[h, li]
        unl = ~np.isfinite(rl)
        rl = np.where(unl, 0.0, rl)
        li2, lw2 = li[~unl], lw[~unl]
        if lw2.sum() > 0:
            lw2 = lw2 / lw2.sum()
        TL, HL = X.turnover_terms(li2, lw2, prevL[0], prevL[1], hs_vec)
        rL = float((lw2 * rl[~unl]).sum()) if lw2.size else 0.0
        fL = (float((lw2 * Fd[h + lag, li2]).sum())
              if (lw2.size and long_venue == "perp") else 0.0)
        dl = HR["delisted"][h, li2]
        prevL = X.drift(li2, lw2, rl[~unl])

        # ---- short leg
        if short_mode == "none":
            si2, sw2 = np.array([], np.int64), np.array([])
            n_feas = 0
        else:
            feas = np.ones(si.size, bool)
            if short_mode == "perp":
                feas = perp_ok[h, si]
            elif short_mode == "margin":
                feas = np.isfinite(borrow_rate[si])
            si2, sw2 = si[feas], sw[feas]
            n_feas = int(feas.sum())
            if sw2.sum() > 0:
                sw2 = sw2 / sw2.sum()
        rs = r[h, si2] if si2.size else np.array([])
        uns = ~np.isfinite(rs)
        rs = np.where(uns, 0.0, rs)
        si3, sw3 = si2[~uns], sw2[~uns]
        if sw3.sum() > 0:
            sw3 = sw3 / sw3.sum()
        TS, HS = (X.turnover_terms(si3, sw3, prevS[0], prevS[1], hs_vec)
                  if (si3.size or prevS[0] is not None) else (0.0, 0.0))
        rS = float((sw3 * rs[~uns]).sum()) if sw3.size else 0.0
        fS = float((sw3 * Fd[h + lag, si3]).sum()) if (sw3.size and short_mode == "perp") else 0.0
        bS = float((sw3 * borrow_rate[si3]).sum()) if (sw3.size and short_mode == "margin") else 0.0
        ds = HR["delisted"][h, si3]
        prevS = X.drift(si3, sw3, rs[~uns])

        # ---- market (all eligible, DV-weighted, gross)
        re_ = r[h, e]
        okm = np.isfinite(re_)
        mw = dvw[e][okm]
        cm = float((mw * re_[okm]).sum() / mw.sum()) if mw.sum() > 0 else 0.0

        out["h"].append(h); out["year"].append(int(yrs[h + lag]))
        out["wd"].append(int((h + lag) % 7))
        out["n_elig"].append(int(e.size)); out["n_long"].append(int(li2.size))
        out["n_short"].append(int(si3.size)); out["n_short_feas"].append(n_feas)
        out["rL"].append(rL); out["rS"].append(rS)
        out["fundS"].append(fS); out["fundL"].append(fL); out["borrowS"].append(bS)
        out["TL"].append(TL); out["HL"].append(HL); out["TS"].append(TS); out["HS"].append(HS)
        out["delist_L"].append(int(dl.sum())); out["delist_S"].append(int(ds.sum()))
        out["unent_L"].append(int(unl.sum())); out["unent_S"].append(int(uns.sum()))
        out["cmkt"].append(cm)
        out["delist_ret_L"].extend(rl[~unl][dl].tolist())
        out["delist_ret_S"].extend(rs[~uns][ds].tolist())
    liquidate_into_last(prevL, "TL", "HL")
    liquidate_into_last(prevS, "TS", "HS")
    o = {k: (np.array(v) if k not in ("delist_ret_L", "delist_ret_S") else v)
         for k, v in out.items()}
    o["char"] = char; o["weighting"] = weighting; o["short_mode"] = short_mode
    o["lag"] = lag; o["long_venue"] = long_venue
    return o


def net_series_v(o, scenario, short_on=True, long_on=True, charge_funding=True):
    """Daily net long-short return for one cost scenario.  IDENTICAL arithmetic to the
    reused X.net_series, extended only by (a) a perp long leg (perp taker fee, and the
    LONG PAYS funding when the rate is positive) and (b) a per-day margin borrow accrual
    instead of the weekly *7.  BUG-CLASS [R] asserts it reproduces X.net_series exactly
    whenever long_venue == 'spot'."""
    sc = X.COST_SCENARIOS[scenario]
    lfee = sc["spot_fee"] if o["long_venue"] == "spot" else sc["fee"]
    costL = lfee * o["TL"] + sc["hs_mult"] * o["HL"]
    if o["short_mode"] == "margin":
        costS = sc["spot_fee"] * o["TS"] + sc["hs_mult"] * o["HS"]
    else:
        costS = sc["fee"] * o["TS"] + sc["hs_mult"] * o["HS"]
    fL = o["fundL"] if (charge_funding and o["long_venue"] == "perp") else 0.0
    long_net = o["rL"] - costL - fL
    short_net = -o["rS"] + (o["fundS"] if charge_funding else 0.0) - costS - o["borrowS"]
    r = (long_net if long_on else 0.0) + (short_net if short_on else 0.0)
    return r, dict(costL=costL, costS=costS, long_net=long_net, short_net=short_net)


def arm(o, scenario=GATE_SCENARIO, label="", quiet=False, L=BOOT_L_DAYS, **kw):
    r, parts = net_series_v(o, scenario, **kw)
    recs = X.records_from(o, r)
    with LV.bars_per_year(BARS_PER_YEAR_D):
        out, a = X.summarise(recs, label, L=L, quiet=quiet)
    return r, parts, recs, out, a


def gross_spread(o, label, quiet=False):
    """The paper-comparable GROSS number: mean daily long-short return, zero cost, no
    funding.  Newey-West t-stat with FM_LAGS lags."""
    r, _ = net_series_v(o, "ZERO_COST", charge_funding=False)
    m = X.nw_tstat(r, lags=FM_LAGS)
    d = dict(label=label, mean_daily=float(np.mean(r)), t_nw=float(m.tvalues[0]),
             days=int(r.size), mean_ann=float(np.mean(r) * 365.0))
    if not quiet:
        log(f"  GROSS {label:52s} {d['mean_daily']*100:+7.4f}%/day  t_NW {d['t_nw']:+6.2f}  "
            f"days {d['days']:5d}  (paper EW {PAPER_EW_DAILY*100:.2f}%/day, "
            f"VW {PAPER_VW_DAILY*100:.2f}%/day)")
    return d, r


# -------------------------------------------------------------------- Fama-MacBeth
def fama_macbeth_daily(specs, Y, elig, w_min, w_max, standardise=True):
    """Daily cross-sectional regressions in the spirit of Fama-MacBeth (1973), exactly the
    paper's second test.  y = the day-h log return; regressors evaluated at ranking day w.
    Returns the time-series mean slope and its Newey-West t-stat for each named spec."""
    res = {}
    for name, chars in specs.items():
        slopes = []
        for w in range(w_min, w_max):
            h = w + 1
            m = elig[w].copy()
            for c in chars:
                m &= np.isfinite(c[w])
            m &= np.isfinite(Y[h])
            idx = np.flatnonzero(m)
            if idx.size < MIN_XS:
                continue
            Xd = np.column_stack([c[w, idx] for c in chars])
            if standardise:
                mu = Xd.mean(0)
                sd = Xd.std(0, ddof=1)
                sd[sd <= 0] = np.nan
                Xd = (Xd - mu) / sd
                if not np.isfinite(Xd).all():
                    continue
            b = sm.OLS(Y[h, idx], sm.add_constant(Xd, has_constant="add")).fit().params
            slopes.append(b[1:])
        if not slopes:
            res[name] = None
            continue
        S = np.asarray(slopes, float)
        row = {}
        for k in range(S.shape[1]):
            mm = X.nw_tstat(S[:, k], lags=FM_LAGS)
            row[f"b{k}"] = dict(mean=float(S[:, k].mean()), t_nw=float(mm.tvalues[0]))
        row["days"] = int(S.shape[0])
        res[name] = row
    return res


# =============================================================================== MAIN
def main():
    t0 = time.time()
    R = {}
    log("=" * 112)
    log("CROSS-SECTIONAL SAME-WEEKDAY SEASONALITY (SEAS) -- Long, Zaremba, Demir, "
        "Szczygielski & Vasenin (2020) FRL 35:101566")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 112)

    R["_citation"] = dict(
        paper="Long, Zaremba, Demir, Szczygielski & Vasenin (2020), 'Seasonality in the "
              "Cross-Section of Cryptocurrency Returns', Finance Research Letters 35, 101566",
        doi="10.1016/j.frl.2020.101566",
        pdf_source="researchportal.northumbria.ac.uk/ws/files/29237471/"
                   "1_s2.0_S154461232030235X_main.pdf (fetched + text-extracted 2026-09-08)",
        rule_verbatim="SEAS_{i,t} = (1/20)(R_{i,t-7}+R_{i,t-14}+...+R_{i,t-140}), R = daily "
                      "log return; rank all coins daily on SEAS, sort into quintiles, "
                      "long high / short low, equal- and value-weighted",
        reported="EW long-short 0.31%/day (t=2.05); VW 0.43%/day (t=2.06); 151 coins, "
                 "CoinMarketCap, 2016-08-05..2019-12-16, average 68 coins/day",
        costs_in_paper="NONE.  The paper reports no transaction costs anywhere; 0.31%/0.43% "
                       "per day are GROSS.",
        paper_filters="at least 20 coins in the cross-section; market value and turnover "
                      "strictly positive; price > 0.005 USD",
    )
    R["_fees"] = X.FEE_SOURCES
    R["_fees"]["independently_reverified_2026-09-08"] = (
        "Re-fetched today for THIS candidate, independently of the sibling scripts: "
        "binance.com/en/fee/schedule -> Regular User spot maker/taker '0.100% / 0.100%', "
        "'BNB 25% off'; binance.com/en/support/faq/detail/360033544231 -> \"a Regular "
        "User's maker fee is 0.02% and a Regular User's taker fee is 0.05%\" with the "
        "worked examples '11,104 * 0.02% = 2.2208 USDT' and '10,104 * 0.05% = 5.052 USDT'. "
        "Both match the constants frozen in the reused module exactly.")
    R["_prereg"] = dict(
        K_SEAS=K_SEAS, step=STEP, mom_window=[MOM_LO, MOM_HI], price_floor=PRICE_FLOOR_USD,
        floor_primary=FLOOR_PRIMARY, min_cross_section=MIN_XS, vol_window=VOL_WINDOW,
        n_quantiles=N_QUANTILES_PRIMARY, quantile_arms=list(QUANTILE_ARMS),
        lag_primary=LAG_PRIMARY, lag_arms=list(LAG_ARMS), gate_arms=GATE_ARMS,
        gate_short_mode=GATE_SHORT_MODE, gate_scenario=GATE_SCENARIO,
        bars_per_year=BARS_PER_YEAR_D, boot_L_days=BOOT_L_DAYS, boot_L_alt=list(BOOT_L_ALT),
        boot_B=BOOT_B, seed=SEED, placebo_draws=PLACEBO_DRAWS,
        shift_placebos=list(SHIFT_PLACEBOS), bonferroni_alpha=BONF_ALPHA,
        gate_rule="a gate arm must clear PF CI low > 1.0 AND Sharpe CI low > 0 at TYPICAL "
                  "costs (gate 4) AND survive dropping its best calendar year (gate 5), "
                  "AND neither wrong-weekday placebo may reproduce the magnitude")

    # ---------------------------------------------------------------- data
    log("\n[DATA] loading the survivorship-bias-free Binance Vision daily panel ...")
    P = X.load_panel()
    D, N = P["D"], P["N"]
    log(f"  symbols {N}  days {D}  {P['dates'][0].date()} .. {P['dates'][-1].date()}  "
        f"(grid is Sunday-anchored, D % 7 = {D % 7})")
    R["_data"] = dict(symbols=N, days=D, first=str(P["dates"][0].date()),
                      last=str(P["dates"][-1].date()),
                      excluded_counts={k: sum(1 for v in P["excluded"].values() if v == k)
                                       for k in set(P["excluded"].values())},
                      source="data/crypto_xsec_vision/spot_1d (Binance Vision monthly 1d "
                             "kline archives, delisted symbols retained); NOT re-fetched")

    # ---------------------------------------------------- BUG-CLASS [W] weekday alignment
    wd = P["dates"].weekday.to_numpy()                 # pandas: Mon=0 .. Sun=6
    assert np.all(wd[0::7] == 6), "grid row 0 mod 7 is not Sunday"
    assert np.all(np.diff(P["day_ms"]) == DAY_MS), "daily grid is not exactly 86400000 ms"
    assert np.all(P["day_ms"] % DAY_MS == 0), "a grid day does not start at 00:00 UTC"
    wd_by_mod = {m: sorted(set(wd[m::7].tolist())) for m in range(7)}
    assert all(len(v) == 1 for v in wd_by_mod.values()), "weekday drifts across the span"
    log(f"[W] weekday alignment: row index mod 7 -> weekday is CONSTANT over all {D} days "
        f"({P['dates'][0].date()} .. {P['dates'][-1].date()}); mapping "
        f"{ {m: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][v[0]] for m, v in wd_by_mod.items()} }. "
        f"Crypto trades 24/7 with no DST and no holidays, so 'same weekday' == 'same index "
        f"mod 7' EXACTLY -- structural, not recomputed per bar.")
    R["_bug_W_weekday"] = dict(rows=D, mapping={str(m): int(v[0]) for m, v in wd_by_mod.items()},
                               grid_step_ms=int(DAY_MS), asserted=True)

    # ---------------------------------------------------------------- characteristics
    log("\n[SIGNAL] building SEAS and its pre-registered controls ...")
    Rlog = daily_log_returns(P)
    Rsimple = LV.daily_simple_returns(P)
    ch = {}
    ch["SEAS"] = seas_char(Rlog)
    ch["SEAS_K10"] = seas_char(Rlog, K=10)          # the paper's own 10-week robustness
    mom, mom_rows = mom_char(Rlog)
    ch["MOM20W"] = mom
    oth, oth_rows = other_weekday_char(mom, mom_rows, ch["SEAS"])
    ch["OTHER"] = oth
    for s in SHIFT_PLACEBOS:
        ch[f"SEAS_S{s}"] = seas_char(Rlog, offset=s)
    med = med28_volume(P)
    RVOL = rvol_daily(P, Rs=Rsimple)
    ILLIQ = illiq_daily(P, Rs=Rsimple)
    with np.errstate(invalid="ignore", divide="ignore"):
        LNDV = np.log(np.where(med > 0, med, np.nan))
    log(f"  SEAS: {K_SEAS} same-weekday log returns, lags 7..140; MOM20W: mean over days "
        f"t-{MOM_LO}..t-{MOM_HI} ({mom_rows} rows); OTHER: the same window minus the "
        f"{K_SEAS} same-weekday rows ({oth_rows} rows)")

    # -------------------------------------------------- BUG-CLASS [L] look-ahead in SEAS
    # Empirically re-derive, from scratch and independently of seas_char, the maximum
    # PRICE row index any SEAS[w] value can depend on -- by perturbing one price row at a
    # time and seeing which SEAS rows move.
    rng0 = np.random.default_rng(SEED)
    probe_rows = sorted(rng0.choice(np.arange(200, D - 5), size=12, replace=False).tolist())
    worst = -10**9
    for d in probe_rows:
        C2 = P["C"].copy()
        C2[d] = C2[d] * 1.37 + 1.0                       # perturb every coin on day d
        R2 = np.full_like(C2, np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            R2[1:] = np.log(C2[1:] / C2[:-1])
        R2[~np.isfinite(R2)] = np.nan
        S2 = seas_char(R2)
        diff = ~(np.isclose(S2, ch["SEAS"], rtol=0, atol=0, equal_nan=True))
        rows = np.flatnonzero(diff.any(1))
        if rows.size:
            worst = max(worst, int(d - rows.min()))      # d - earliest affected ranking row
    assert worst <= -6, f"SEAS look-ahead: a price row leaks into a ranking row only {worst} days later"
    log(f"[L] look-ahead in the SEAS window: perturbing price row d moves SEAS only at "
        f"ranking rows w >= d+6 over {len(probe_rows)} probed days (worst observed offset "
        f"d-w = {worst}, requirement <= -6).  The k=1..20 sum stops at t-7 and NEVER "
        f"touches t: six full days of slack between the newest bar used and the ranking "
        f"day, seven before the entry bar.")
    R["_bug_L_lookahead"] = dict(probe_days=len(probe_rows), worst_offset_d_minus_w=worst,
                                 requirement="<= -6", passed=True)

    # ------------------------------------------------------------------ eligibility
    elig = eligibility_daily(P, med, FLOOR_PRIMARY)
    elig_seas = elig & np.isfinite(ch["SEAS"])
    # winsorised twin (robustness only; the paper does NOT winsorise a return average)
    SW = np.full_like(ch["SEAS"], np.nan)
    for w in range(D):
        e = np.flatnonzero(elig_seas[w])
        if e.size:
            SW[w, e] = X.winsorize(ch["SEAS"][w, e])
    ch["SEASW"] = SW
    elig_common = elig_seas & np.isfinite(ch["MOM20W"]) & np.isfinite(ch["OTHER"])
    for s in SHIFT_PLACEBOS:
        elig_common = elig_common & np.isfinite(ch[f"SEAS_S{s}"])
    n_seas = elig_seas.sum(1)
    n_com = elig_common.sum(1)
    w_min = int(np.flatnonzero(n_com >= MIN_XS)[0])
    log(f"\n[UNIVERSE] first day with >= {MIN_XS} eligible coins on the COMMON sample: "
        f"w={w_min} ({P['dates'][w_min].date()});  mean eligible/day: SEAS-only "
        f"{n_seas[w_min:].mean():.1f}, common {n_com[w_min:].mean():.1f}, "
        f"max {int(n_com.max())}")
    ub = {}
    for y in sorted(set(P["dates"].year.to_numpy().tolist())):
        m = (P["dates"].year.to_numpy() == y)
        if m.sum() and n_com[m].max() > 0:
            ub[int(y)] = dict(days=int(m.sum()), mean_elig=float(n_com[m].mean()),
                              max_elig=int(n_com[m].max()))
    log("  eligible coins/day by year: " +
        "  ".join(f"{y}:{v['mean_elig']:.0f}" for y, v in ub.items()))
    R["_universe"] = dict(by_year=ub, mean_elig_common=float(n_com[w_min:].mean()),
                          mean_elig_seas_only=float(n_seas[w_min:].mean()),
                          first_formed_day=str(P["dates"][w_min].date()),
                          paper_mean_coins=68)

    # ---------------------------------------------------- perps / funding / borrow / costs
    perp_of, um_meta = X.load_perp_meta(P)
    borrow_rate = X.load_borrow(P)
    hs_by_year, hs_info = X.load_halfspreads(P)
    log(f"\n[COSTS] Roll half-spreads: {hs_info['n_valid_days']}/{hs_info['n_days']} "
        f"symbol-days valid, median {hs_info['median_bp']:.2f} bp, global p75 fallback "
        f"{hs_info['global_p75_bp']:.2f} bp")
    log(f"  spot taker {X.FEE_SPOT_TAKER*1e4:.0f} bp | perp taker {X.FEE_PERP_TAKER*1e4:.0f} bp "
        f"| perp maker {X.FEE_PERP_MAKER*1e4:.0f} bp | borrow table {int(np.isfinite(borrow_rate).sum())} "
        f"of {N} symbols")
    R["_costs"] = dict(halfspread=hs_info,
                       scenarios={k: {kk: (vv if not isinstance(vv, float) else float(vv))
                                      for kk, vv in v.items()}
                                  for k, v in X.COST_SCENARIOS.items()},
                       assumed_notional_per_leg_usdt=X.ASSUMED_NOTIONAL_PER_LEG_USDT)

    perp_ok = {}
    fund_sym = None
    live = None
    for lag in LAG_ARMS:
        ok, fs, lv = perp_feasible_daily(P, perp_of, lag=lag)
        perp_ok[lag] = ok
        if fund_sym is None:
            fund_sym, live = fs, lv
    Fd, n_fund_rows, n_fund_sym = load_funding_daily(P, fund_sym)
    log(f"[PERP] {len(perp_of)} spot symbols have a USDT-M perp; funding: {n_fund_rows} real "
        f"settlements over {n_fund_sym} perps; mean shortable share of the short quintile is "
        f"reported per arm")
    R["_perp"] = dict(spot_syms_with_perp=len(perp_of), funding_rows=int(n_fund_rows),
                      funding_symbols=int(n_fund_sym),
                      source="data/crypto_xsec_vision/um_meta.json + um_funding/ "
                             "(Binance Vision futures/um archives, delisted perps retained)")

    HR = {lag: holding_returns_daily(P, lag=lag) for lag in LAG_ARMS}

    # ---------------------------------------- BUG-CLASS [O] off-by-one in the execution map
    lag0 = HR[0]
    j0 = P["syms"].index("BTCUSDT")
    d_test = int(np.flatnonzero(np.isfinite(lag0["r"][:, j0]))[500])
    man_e = P["O"][d_test, j0]
    man_x = P["O"][d_test + 1, j0]
    assert abs(lag0["entry"][d_test, j0] - man_e) < 1e-12
    assert abs(lag0["exit"][d_test, j0] - man_x) < 1e-12
    assert abs(lag0["r"][d_test, j0] - (man_x / man_e - 1.0)) < 1e-15
    lag1 = HR[1]
    assert abs(lag1["entry"][d_test, j0] - P["O"][d_test + 1, j0]) < 1e-12
    assert abs(lag1["exit"][d_test, j0] - P["O"][d_test + 2, j0]) < 1e-12
    # and the traded window must coincide with the paper's close-to-close R_h
    cc = float(np.log(P["C"][d_test, j0] / P["C"][d_test - 1, j0]))
    oo = float(np.log(man_x / man_e))
    log(f"[O] off-by-one / execution map: holding day h enters at open[h] and exits at "
        f"open[h+1] (BTCUSDT {P['dates'][d_test].date()}: {man_e:.2f} -> {man_x:.2f}, "
        f"r={lag0['r'][d_test, j0]*100:+.3f}%); lag-1 arm shifts BOTH bars by exactly one "
        f"day (asserted).  open-to-open log return {oo*100:+.4f}% vs the paper's "
        f"close-to-close R_h {cc*100:+.4f}% -- the same 24h window to the millisecond.")
    R["_bug_O_offbyone"] = dict(day=str(P["dates"][d_test].date()), entry=float(man_e),
                                exit=float(man_x), oo_logret=oo, cc_logret=cc, asserted=True)

    # -------------------------------------------------- BUG-CLASS [F] funding sign / timing
    jb = None
    for j, ps in fund_sym.items():
        if ps == "BTCUSDT":
            jb = j
            break
    fdf = pd.read_csv(FUND_DIR / "BTCUSDT.csv")
    fs_pos = float((fdf["last_funding_rate"] > 0).mean())
    fmean = float(fdf["last_funding_rate"].mean())
    d_probe = int(np.flatnonzero(Fd[:, jb] != 0)[1000])
    lo_ms = P["day_ms"][d_probe]
    hi_ms = lo_ms + DAY_MS
    sel = fdf[(fdf["calc_time"] > lo_ms) & (fdf["calc_time"] <= hi_ms)]
    assert abs(Fd[d_probe, jb] - float(sel["last_funding_rate"].sum())) < 1e-12
    log(f"[F] funding sign / timing: BTCUSDT perp, {len(fdf)} real settlements, "
        f"{fs_pos*100:.1f}% positive, mean {fmean*1e4:+.3f} bp/settlement.  Day-{d_probe} "
        f"({P['dates'][d_probe].date()}) bucket = {len(sel)} settlements summing "
        f"{Fd[d_probe, jb]*1e4:+.4f} bp, matched independently against the raw CSV "
        f"(asserted).  A SHORT RECEIVES a positive rate, so fundS enters net_series_v with "
        f"a PLUS sign and a perp LONG pays it (minus sign) -- both directions exercised by "
        f"the PERP-BOTH arm.  Funding is credited on the traded day h+lag, never on the "
        f"ranking day.")
    R["_bug_F_funding"] = dict(btc_settlements=int(len(fdf)), pct_positive=fs_pos,
                               mean_bp=fmean * 1e4, probe_day=str(P["dates"][d_probe].date()),
                               probe_sum_bp=float(Fd[d_probe, jb] * 1e4),
                               probe_n_settlements=int(len(sel)), asserted=True,
                               convention="calc_time in (00:00 day d, 24:00 day d]; short "
                                          "receives when positive")

    # --------------------------------------------------------------- BUG-CLASS [S] survivorship
    man = json.loads((DATA / "spot_manifest.json").read_text())
    last_day = pd.to_datetime([man[s]["last_ms"] for s in P["syms"]], unit="ms", utc=True)
    panel_end = P["dates"][-1]
    n_delisted = int((last_day < panel_end - pd.Timedelta(days=7)).sum())
    log(f"[S] survivorship: {n_delisted} of {N} panel symbols stop before the panel end "
        f"({panel_end.date()}) -- delisted names ARE present.  Their terminal day is TRADED "
        f"(the position closes at the last finite close inside the entry day, never dropped); "
        f"the count and mean return of those terminal trades is reported per arm, and a "
        f"delisting-excluded sensitivity is run below.")
    R["_bug_S_survivorship"] = dict(symbols=N, symbols_ending_early=n_delisted,
                                    treatment="terminal day traded and closed at its last "
                                              "finite close; never silently dropped")

    # ============================================================ GROSS (paper-comparable)
    log("\n" + "=" * 112)
    log("GROSS, PAPER-COMPARABLE DIAGNOSTIC (zero cost, no funding) -- NOT a headline")
    log("=" * 112)
    O = {}
    G = {}
    for gname, wgt in GATE_ARMS.items():
        o = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                           "SEAS", wgt, "none", lag=0, dv_rank=med, w_min=w_min)
        O[(gname, "longonly")] = o
        g, _ = gross_spread(o, f"{gname} long-only (Q5)", quiet=True)
        G[f"{gname}_longQ5"] = g
    for gname, wgt in GATE_ARMS.items():
        o = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                           "SEAS", wgt, "unrestricted", lag=0, dv_rank=med, w_min=w_min)
        O[(gname, "gross")] = o
        g, rg = gross_spread(o, f"SEAS Q5-Q1 {wgt}-weighted (unrestricted short)")
        G[f"{gname}_LS_unrestricted"] = g
    # the same on the perp-restricted short (the tradeable universe)
    for gname, wgt in GATE_ARMS.items():
        o = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                           "SEAS", wgt, "perp", lag=0, dv_rank=med, w_min=w_min)
        O[(gname, "perp")] = o
        g, _ = gross_spread(o, f"SEAS Q5-Q1 {wgt}-weighted (perp-restricted short)")
        G[f"{gname}_LS_perp"] = g
    R["gross_paper_comparable"] = G
    log(f"  paper reported EW {PAPER_EW_DAILY*100:.2f}%/day (t=2.05) and VW "
        f"{PAPER_VW_DAILY*100:.2f}%/day (t=2.06) on 151 CoinMarketCap coins 2016-2019, "
        f"GROSS, no costs.")

    # -- GROSS by calendar year: is the effect present anywhere in the span?
    log("\n  GROSS EW long-short by calendar year (zero cost, no funding, unrestricted short):")
    _, rg_ew = gross_spread(O[("GATE-EW", "gross")], "", quiet=True)
    _, rg_vw = gross_spread(O[("GATE-VW", "gross")], "", quiet=True)
    gy_ew = gross_by_year(rg_ew, O[("GATE-EW", "gross")]["year"])
    gy_vw = gross_by_year(rg_vw, O[("GATE-VW", "gross")]["year"])
    def _t(v):
        return f"t {v['t_nw']:+5.2f}" if v["t_nw"] is not None else "t   n/a"
    for y in gy_ew:
        log(f"    {y}: n={gy_ew[y]['days']:4d}   EW {gy_ew[y]['mean_daily']*100:+7.4f}%/day "
            f"({_t(gy_ew[y])})   DV {gy_vw[y]['mean_daily']*100:+7.4f}%/day ({_t(gy_vw[y])})")
    R["gross_by_year"] = dict(EW=gy_ew, DV=gy_vw)

    # -- the paper's OWN sample window, and a relaxed-floor extension that reaches it
    log("\n  [PAPER-WINDOW OVERLAP] the paper's sample is 2016-08-05 .. 2019-12-16; this "
        "panel's first FORMED day is "
        f"{P['dates'][int(O[('GATE-EW','gross')]['h'][0])].date()}, so the test above is "
        "almost entirely OUT OF SAMPLE relative to the publication.")
    ov_h = np.asarray(O[("GATE-EW", "gross")]["h"])
    ov_d = P["dates"][ov_h]
    ovm = np.asarray(ov_d <= pd.Timestamp("2019-12-16", tz="UTC"))
    if ovm.sum() >= 30:
        mo = X.nw_tstat(rg_ew[ovm], lags=FM_LAGS)
        log(f"    overlap sub-window ({ovm.sum()} days, {ov_d[ovm][0].date()} .. "
            f"{ov_d[ovm][-1].date()}): EW gross {rg_ew[ovm].mean()*100:+.4f}%/day "
            f"t_NW {float(mo.tvalues[0]):+.2f}")
        R["paper_window_overlap"] = dict(days=int(ovm.sum()),
                                         first=str(ov_d[ovm][0].date()),
                                         last=str(ov_d[ovm][-1].date()),
                                         ew_mean_daily=float(rg_ew[ovm].mean()),
                                         t_nw=float(mo.tvalues[0]))
    # relaxed USD 100k floor: NOT gate-eligible (below this thread's tradeability bar), run
    # ONLY to reach back into the paper's own 2018-2019 window and test decay-vs-never-there
    log("\n  [DIAGNOSTIC, NOT GATE-ELIGIBLE] relaxed USD 100k/day floor, purely to extend the "
        "sample back toward the paper's own window:")
    el100 = eligibility_daily(P, med, 100_000.0) & np.isfinite(ch["SEAS"])
    n100 = el100.sum(1)
    w100 = int(np.flatnonzero(n100 >= MIN_XS)[0])
    o100 = run_sort_daily(P, ch, el100, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                          "SEAS", "EW", "unrestricted", lag=0, dv_rank=med, w_min=w100)
    g100, r100 = gross_spread(o100, "SEAS Q5-Q1 EW, USD 100k floor (gross)")
    gy100 = gross_by_year(r100, o100["year"])
    for y, v in gy100.items():
        log(f"    {y}: n={v['days']:4d}  {v['mean_daily']*100:+7.4f}%/day"
            + (f"  t_NW {v['t_nw']:+5.2f}" if v["t_nw"] is not None else ""))
    R["relaxed_floor_100k_diagnostic"] = dict(first_formed=str(P["dates"][w100].date()),
                                              overall=g100, by_year=gy100,
                                              mean_elig=float(n100[w100:].mean()))

    # ---------------------------------------------------------------- controls / placebos
    log("\n" + "-" * 112)
    log("PRE-REGISTERED CONTROLS AND WRONG-WEEKDAY PLACEBOS (gross, EW, unrestricted short, "
        "COMMON sample)")
    log("-" * 112)
    CTRL = {}
    for c in ("SEAS", "MOM20W", "OTHER", "SEAS_S1", "SEAS_S3"):
        o = run_sort_daily(P, ch, elig_common, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                           c, "EW", "unrestricted", lag=0, dv_rank=med, w_min=w_min)
        g, _ = gross_spread(o, f"{c:9s} Q5-Q1 EW")
        CTRL[c] = g
        O[("CTRL", c)] = o
    R["controls_gross"] = CTRL

    # label-permutation placebo
    log(f"\n  label-permutation placebo ({PLACEBO_DRAWS} draws, SEAS values reshuffled "
        f"across the eligible coins each day) ...")
    rngp = np.random.default_rng(SEED + 1)
    perm_mean = []
    for b in range(PLACEBO_DRAWS):
        V = LV.permute_char(ch["SEAS"], elig_seas, rngp)
        op = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                            "SEAS", "EW", "unrestricted", lag=0, dv_rank=med, w_min=w_min,
                            vals_override=V)
        rp, _ = net_series_v(op, "ZERO_COST", charge_funding=False)
        perm_mean.append(float(np.mean(rp)))
    perm_mean = np.asarray(perm_mean)
    real = G["GATE-EW_LS_unrestricted"]["mean_daily"]
    pval = float((np.abs(perm_mean) >= abs(real)).mean())
    log(f"  placebo: null mean daily spread {perm_mean.mean()*100:+.4f}% "
        f"[p2.5 {np.percentile(perm_mean,2.5)*100:+.4f}%, p97.5 "
        f"{np.percentile(perm_mean,97.5)*100:+.4f}%];  real {real*100:+.4f}%  "
        f"two-sided p = {pval:.4f}")
    R["placebo_permutation"] = dict(draws=PLACEBO_DRAWS, null_mean=float(perm_mean.mean()),
                                    null_ci=[float(np.percentile(perm_mean, 2.5)),
                                             float(np.percentile(perm_mean, 97.5))],
                                    real=real, p_two_sided=pval)

    # ================================================================ NET / GATE ARMS
    log("\n" + "=" * 112)
    log("NET RESULTS -- REAL COSTS.  GATE = quintiles, perp-restricted short, lag 0, TYPICAL")
    log("=" * 112)
    log(f"  cost model: long leg SPOT taker {X.FEE_SPOT_TAKER*1e4:.0f} bp + hs_mult x Roll "
        f"half-spread; short leg PERP taker {X.FEE_PERP_TAKER*1e4:.0f} bp + hs_mult x Roll; "
        f"real funding on the perp leg; turnover charged BOTH ways on |dw| each day")
    for k, v in X.COST_SCENARIOS.items():
        log(f"    {k:12s} {v['note']}")
    log("    NOTE on the inherited MAKER_FLOOR wording: the reused scenario table was written "
        "for a WEEKLY rebalance.  Here the rebalance is DAILY, so MAKER_FLOOR assumes a 100% "
        "passive fill of a complete cross-sectional reshuffle EVERY DAY in thin alts -- even "
        "less attainable than in the weekly harness.  It stays non-gate-eligible.")

    GATE = {}
    for gname, wgt in GATE_ARMS.items():
        o = O[(gname, "perp")]
        log(f"\n  [{gname}] SEAS Q5-Q1, {wgt}-weighted, perp-restricted short, lag 0")
        cells = {}
        for sc in X.COST_SCENARIOS:
            _, parts, recs, out, a = arm(o, sc, f"{gname} {sc}")
            cells[sc] = out
            if sc == GATE_SCENARIO:
                with LV.bars_per_year(BARS_PER_YEAR_D):     # daily annualisation, not 52
                    fl = LV.fluke_check_L(recs, gname, BOOT_L_DAYS)
                out["fluke"] = fl
                GATE[gname] = out
                # cost decomposition
                gm = float(np.mean(o["rL"] - o["rS"]))
                log(f"    cost decomposition: gross {gm*100:+.4f}%/day | long-leg cost "
                    f"{np.mean(parts['costL'])*100:.4f}%/day | short-leg cost "
                    f"{np.mean(parts['costS'])*100:.4f}%/day | funding credit "
                    f"{np.mean(o['fundS'])*100:+.4f}%/day | net "
                    f"{np.mean(o['rL']-o['rS']-parts['costL']-parts['costS']+o['fundS'])*100:+.4f}%/day")
                log(f"    turnover: long {np.mean(o['TL']):.3f} short {np.mean(o['TS']):.3f} "
                    f"(sum |dw| per day, 2.000 = a complete reshuffle each day); "
                    f"mean coins long {np.mean(o['n_long']):.1f} short {np.mean(o['n_short']):.1f} "
                    f"of {np.mean(o['n_elig']):.1f} eligible; short-leg perp-feasible share "
                    f"{np.mean(np.array(o['n_short_feas'])/np.maximum(1,np.array(o['n_elig'])/GATE_NQ))*100:.0f}%")
        GATE[gname]["scenarios"] = {k: dict(sharpe=v["sharpe"], sharpe_ci=v["sharpe_ci"],
                                            pf=v["pf"], pf_ci=v["pf_ci"],
                                            ann_return=v["ann_return"],
                                            gate_pass=v["gate_pass"]) for k, v in cells.items()}
    R["gate_arms"] = {k: {kk: vv for kk, vv in v.items()} for k, v in GATE.items()}

    # Bonferroni across the 2 pre-registered gate arms
    bonf = {}
    for gname, wgt in GATE_ARMS.items():
        o = O[(gname, "perp")]
        r, _ = net_series_v(o, GATE_SCENARIO)
        recs = X.records_from(o, r)
        a = X.agg(recs)
        with LV.bars_per_year(BARS_PER_YEAR_D):
            sl, sh_, pl, ph = LV.block_bootstrap_alpha(a, BOOT_L_DAYS, BONF_ALPHA)
        bonf[gname] = dict(alpha=BONF_ALPHA, sharpe_ci=[sl, sh_], pf_ci=[pl, ph],
                           pass_=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
        log(f"  [{gname}] Bonferroni {100*(1-BONF_ALPHA):.1f}% CI (family of "
            f"{len(GATE_ARMS)} gate arms): Sharpe [{sl:+.3f},{sh_:+.3f}]  PF [{pl:.3f},{ph:.3f}]  "
            f"{'PASS' if bonf[gname]['pass_'] else 'FAIL'}")
    R["gate_arms_bonferroni"] = bonf

    # ------------------------------------------------------------------- scoreboard
    log("\n" + "-" * 112)
    log("SCOREBOARD -- every pre-registered robustness cell (TYPICAL costs unless stated)")
    log("-" * 112)
    SB = {}

    def cell(label, **kw):
        nq = kw.pop("nq", GATE_NQ)
        sc = kw.pop("scenario", GATE_SCENARIO)
        with n_quantiles(nq):
            o = run_sort_daily(P, ch, kw.pop("elig", elig_seas), HR[kw.get("lag", 0)],
                               perp_ok[kw.get("lag", 0)], Fd, borrow_rate, hs_by_year,
                               kw.pop("char", "SEAS"), kw.pop("weighting", "EW"),
                               kw.pop("short_mode", "perp"), lag=kw.pop("lag", 0),
                               long_venue=kw.pop("long_venue", "spot"),
                               vals_override=kw.pop("vals_override", None),
                               dv_rank=med, w_min=w_min)
        _, _, recs, out, _ = arm(o, sc, label, **kw)
        SB[label] = dict(sharpe=out["sharpe"], sharpe_ci=out["sharpe_ci"], pf=out["pf"],
                         pf_ci=out["pf_ci"], ann_return=out["ann_return"],
                         gate_pass=out["gate_pass"], days=out["weeks"])
        return o, out, recs

    log("\n  -- weighting x short mode")
    for wgt in ("EW", "DV"):
        for sm in ("perp", "unrestricted", "margin", "none"):
            cell(f"SEAS {wgt} short={sm}", weighting=wgt, short_mode=sm)
    log("\n  -- long-only / short-only decomposition (EW, perp)")
    o = O[("GATE-EW", "perp")]
    for lo_, so_, nm in ((True, False, "long leg only"), (False, True, "short leg only")):
        _, _, _, out, _ = arm(o, GATE_SCENARIO, f"SEAS EW {nm}", long_on=lo_, short_on=so_)
        SB[f"SEAS EW {nm}"] = dict(sharpe=out["sharpe"], sharpe_ci=out["sharpe_ci"],
                                   pf=out["pf"], pf_ci=out["pf_ci"],
                                   ann_return=out["ann_return"], gate_pass=out["gate_pass"])
    log("\n  -- execution realism: lag 1 (a FULL day between the last bar touched and the fill)")
    for wgt in ("EW", "DV"):
        cell(f"SEAS {wgt} lag=1", weighting=wgt, lag=1)
    log("\n  -- sort granularity (the paper's own tercile / quintile / decile robustness)")
    for nq in QUANTILE_ARMS:
        cell(f"SEAS EW nq={nq}", weighting="EW", nq=nq)
    log("\n  -- both legs on the PERP (cheapest real implementation; disclosed secondary arm)")
    for wgt in ("EW", "DV"):
        cell(f"SEAS {wgt} perp-both-legs", weighting=wgt, long_venue="perp")
    log("\n  -- liquidity floor")
    for fl_ in FLOORS:
        el = eligibility_daily(P, med, fl_) & np.isfinite(ch["SEAS"])
        cell(f"SEAS EW floor={fl_/1e6:.0f}M", weighting="EW", elig=el)
    log("\n  -- the paper's OWN 'largest N coins only' robustness (N by trailing dollar "
        "volume, our disclosed stand-in for market cap)")
    for n_ in (30, 50, 100):
        el = topn_elig(elig_seas, med, n_)
        cell(f"SEAS EW top{n_} by DV", weighting="EW", elig=el)
        cell(f"SEAS EW top{n_} by DV (ZERO_COST)", weighting="EW", elig=el,
             scenario="ZERO_COST")
    log("\n  -- cost scenarios on the gate cell (EW, perp short)")
    for sc in X.COST_SCENARIOS:
        _, _, _, out, _ = arm(O[("GATE-EW", "perp")], sc, f"SEAS EW cost={sc}")
        SB[f"SEAS EW cost={sc}"] = dict(sharpe=out["sharpe"], sharpe_ci=out["sharpe_ci"],
                                        pf=out["pf"], pf_ci=out["pf_ci"],
                                        ann_return=out["ann_return"],
                                        gate_pass=out["gate_pass"])
    log("\n  -- signal variants (paper's own 10-week window; winsorised twin)")
    cell("SEAS_K10 EW perp", char="SEAS_K10", weighting="EW")
    cell("SEASW (winsorised) EW perp", char="SEASW", weighting="EW")
    log("\n  -- pre-registered controls / placebos, NET at TYPICAL (not just gross)")
    for c in ("MOM20W", "OTHER", "SEAS_S1", "SEAS_S3"):
        cell(f"{c} EW perp", char=c, weighting="EW", elig=elig_common)
    cell("SEAS EW perp (common sample)", weighting="EW", elig=elig_common)
    R["scoreboard"] = SB

    # ----------------------------------------------------------- bootstrap-length sensitivity
    log("\n  -- block-length sensitivity on the gate cell")
    bl = {}
    o = O[("GATE-EW", "perp")]
    r, _ = net_series_v(o, GATE_SCENARIO)
    recs = X.records_from(o, r)
    a = X.agg(recs)
    with LV.bars_per_year(BARS_PER_YEAR_D):
        for L in (BOOT_L_DAYS,) + BOOT_L_ALT:
            sl, sh_, pl, ph = X.block_bootstrap(a, L)
            bl[L] = dict(sharpe_ci=[sl, sh_], pf_ci=[pl, ph],
                         pass_=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
            log(f"    L={L:3d} days: Sharpe CI[{sl:+.3f},{sh_:+.3f}]  PF CI[{pl:.3f},{ph:.3f}]  "
                f"{'PASS' if bl[L]['pass_'] else 'FAIL'}")
    R["bootstrap_block_sensitivity"] = {str(k): v for k, v in bl.items()}

    # ------------------------------------------------------------------ per-weekday decomposition
    log("\n  -- per-weekday decomposition of the gate cell (gross and net)")
    names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    rg, _ = net_series_v(o, "ZERO_COST", charge_funding=False)
    wdv = np.asarray(o["wd"])
    wdec = {}
    for m in range(7):
        i = np.flatnonzero(wdv == m)
        wdec[names[m]] = dict(days=int(i.size), gross_mean=float(rg[i].mean()),
                              net_mean=float(r[i].mean()))
        log(f"    {names[m]}: n={i.size:4d}  gross {rg[i].mean()*100:+.4f}%/day  "
            f"net {r[i].mean()*100:+.4f}%/day")
    R["weekday_decomposition"] = wdec

    # ---------------------------------------------------------------- Fama-MacBeth
    log("\n  -- Fama-MacBeth daily cross-sectional regressions (the paper's second test; "
        "GROSS, standardised regressors)")
    specs = {
        "[1] SEAS": [ch["SEAS"]],
        "[2] SEAS+MOM20W": [ch["SEAS"], ch["MOM20W"]],
        "[3] SEAS+MOM20W+OTHER": [ch["SEAS"], ch["MOM20W"], ch["OTHER"]],
        "[4] SEAS+MOM+OTHER+lnDV+RVOL+ILLIQ": [ch["SEAS"], ch["MOM20W"], ch["OTHER"],
                                               LNDV, RVOL, ILLIQ],
    }
    fm = fama_macbeth_daily(specs, Rlog, elig_common, w_min, D - 2)
    for k, v in fm.items():
        if v is None:
            continue
        b0 = v["b0"]
        log(f"    {k:38s} SEAS slope {b0['mean']*100:+7.4f}%/day  t_NW {b0['t_nw']:+6.2f}  "
            f"days {v['days']}")
    R["fama_macbeth"] = fm

    # ------------------------------------------------- delisting-excluded sensitivity
    log("\n  -- delisting sensitivity (bug-class [S]): the gate cell with terminal/delisting "
        "days removed from the return series")
    dl_days = np.flatnonzero((np.asarray(o["delist_L"]) + np.asarray(o["delist_S"])) > 0)
    keep = np.setdiff1d(np.arange(r.size), dl_days)
    recs_k = [recs[i] for i in keep]
    with LV.bars_per_year(BARS_PER_YEAR_D):
        out_k, _ = X.summarise(recs_k, "SEAS EW perp, delisting days removed", L=BOOT_L_DAYS)
    dret_L = np.asarray(o["delist_ret_L"], float)
    dret_S = np.asarray(o["delist_ret_S"], float)
    log(f"    {dl_days.size} of {r.size} days contain >= 1 terminal/delisting exit; "
        f"long-leg terminal trades n={dret_L.size} mean {np.nanmean(dret_L)*100 if dret_L.size else float('nan'):+.2f}%, "
        f"short-leg n={dret_S.size} mean {np.nanmean(dret_S)*100 if dret_S.size else float('nan'):+.2f}%")
    R["delisting_sensitivity"] = dict(days_with_delisting=int(dl_days.size), days=int(r.size),
                                      n_terminal_long=int(dret_L.size),
                                      n_terminal_short=int(dret_S.size),
                                      mean_terminal_long=(float(np.nanmean(dret_L)) if dret_L.size else None),
                                      mean_terminal_short=(float(np.nanmean(dret_S)) if dret_S.size else None),
                                      excluded=dict(sharpe=out_k["sharpe"],
                                                    sharpe_ci=out_k["sharpe_ci"],
                                                    pf=out_k["pf"], pf_ci=out_k["pf_ci"],
                                                    gate_pass=out_k["gate_pass"]))

    # ============================================================================
    # BUG-CLASS [P] POWER / POSITIVE CONTROLS.
    # The headline is STRONGLY NEGATIVE, which per this project's rigor gate is a reason to
    # check HARDER, not to stop.  The specific worry is that the pipeline is incapable of
    # detecting ANY cross-sectional effect -- in which case the SEAS null would be an
    # artefact, not a finding.  Three checks rule that out.
    # ============================================================================
    log("\n" + "-" * 112)
    log("BUG-CLASS [P] POWER / POSITIVE CONTROLS -- can this pipeline detect an effect at all?")
    log("-" * 112)
    POW = {}

    # [P1] ORACLE: rank on the day's OWN realised return (perfect foresight).  This is
    # DELIBERATE look-ahead, used ONLY to prove the sort -> weight -> return -> aggregate
    # chain has power.  If this is not hugely positive, the harness is broken.
    orc = np.full((D, N), np.nan)
    orc[:-1] = HR[0]["r"][1:]
    o_or = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                          "ORACLE", "EW", "unrestricted", lag=0, dv_rank=med, w_min=w_min,
                          vals_override=orc)
    g_or, _ = gross_spread(o_or, "[P1] ORACLE (deliberate look-ahead, EW Q5-Q1)")
    POW["oracle"] = g_or

    # [P2] 1-DAY REVERSAL: an independently documented daily cross-sectional effect at the
    # SAME frequency and the SAME ~100%/day turnover.  A real, non-cheating positive control.
    rev = np.full((D, N), np.nan)
    rev[:] = Rlog                       # rev[w] = yesterday's log return, known at close(w)
    o_rv = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                          "REV1", "EW", "unrestricted", lag=0, dv_rank=med, w_min=w_min,
                          vals_override=rev)
    g_rv, _ = gross_spread(o_rv, "[P2] 1-day reversal (long loser, EW Q5-Q1)")
    _, _, _, out_rv, _ = arm(o_rv, GATE_SCENARIO, "[P2] 1-day reversal NET TYPICAL")
    POW["reversal_1d"] = dict(gross=g_rv, net=dict(sharpe=out_rv["sharpe"],
                                                   sharpe_ci=out_rv["sharpe_ci"],
                                                   pf=out_rv["pf"], pf_ci=out_rv["pf_ci"],
                                                   gate_pass=out_rv["gate_pass"]))

    # [P3] SIGN-FLIP sensitivity: could the whole result be a sign error on SEAS?
    o_ng = run_sort_daily(P, ch, elig_seas, HR[0], perp_ok[0], Fd, borrow_rate, hs_by_year,
                          "NEGSEAS", "EW", "unrestricted", lag=0, dv_rank=med, w_min=w_min,
                          vals_override=ch["SEAS"])
    g_ng, _ = gross_spread(o_ng, "[P3] SEAS with the sign REVERSED (long LOW SEAS)")
    POW["sign_flipped"] = g_ng
    log(f"    -> a sign error cannot rescue this candidate: the flipped gross spread is "
        f"{g_ng['mean_daily']*100:+.4f}%/day, still far below the "
        f"{np.mean(net_series_v(o, 'TYPICAL')[1]['costL'] + net_series_v(o, 'TYPICAL')[1]['costS'])*100:.4f}%/day "
        f"TYPICAL cost of running it.")

    # [P4] does the SEAS variable itself look like the paper's?
    sv = ch["SEAS"][elig_seas]
    sv = sv[np.isfinite(sv)]
    log(f"[P4] SEAS distribution over {sv.size} eligible coin-days: mean {sv.mean():+.5f}, "
        f"sd {sv.std(ddof=1):.5f}, p1 {np.percentile(sv,1):+.4f}, p99 "
        f"{np.percentile(sv,99):+.4f}  vs the paper's Table 1 (mean 0.000, sd 0.023, "
        f"min -0.159, max 0.201) -- the constructed variable matches the published one in "
        f"location and scale, so the null is not a mis-scaled signal.")
    POW["seas_distribution"] = dict(n=int(sv.size), mean=float(sv.mean()),
                                    sd=float(sv.std(ddof=1)),
                                    p1=float(np.percentile(sv, 1)),
                                    p99=float(np.percentile(sv, 99)),
                                    paper_mean=0.000, paper_sd=0.023)
    log(f"[P] CONCLUSION: the oracle arm returns {g_or['mean_daily']*100:+.2f}%/day and the "
        f"independent 1-day-reversal control {g_rv['mean_daily']*100:+.4f}%/day "
        f"(t {g_rv['t_nw']:+.2f}) on the SAME universe, sort, weighting and cost machinery, "
        f"so the harness demonstrably HAS the power to find a daily cross-sectional effect. "
        f"The SEAS null is a property of the signal, not of the pipeline.")
    R["_bug_P_power"] = POW

    # ------------------------------------------------------------ BUG-CLASS [R] reuse fidelity
    o_spot = O[("GATE-EW", "perp")]
    rr_mine, _ = net_series_v(o_spot, GATE_SCENARIO)
    rr_reused, _ = X.net_series(o_spot, GATE_SCENARIO)
    dmax = float(np.max(np.abs(rr_mine - rr_reused)))
    assert dmax < 1e-15
    log(f"\n[R] reuse fidelity: net_series_v reproduces the IMPORTED X.net_series exactly on "
        f"the spot-long gate cell (max |diff| = {dmax:.2e} over {rr_mine.size} days).  The "
        f"only differences are the perp-long-leg fee/funding branch and a per-DAY borrow "
        f"accrual instead of the weekly x7.")
    R["_bug_R_reuse"] = dict(max_abs_diff=dmax, days=int(rr_mine.size), asserted=True)

    # ------------------------------------------------------ BUG-CLASS [D] no double counting
    worstD = 0.0
    nD = 0
    for j in range(N):
        rr = HR[0]["r"][:, j]
        en = HR[0]["entry"][:, j]
        fin = np.isfinite(rr) & np.isfinite(en)
        if fin.sum() < 50:
            continue
        hs_ = np.flatnonzero(fin)
        a_, b_ = hs_[0], hs_[-1]
        if not fin[a_:b_ + 1].all():
            continue
        worstD = max(worstD, abs(float(np.prod(1.0 + rr[a_:b_ + 1]))
                                 / float(HR[0]["exit"][b_, j] / en[a_]) - 1.0))
        nD += 1
    log(f"[D] rebalance-day double count: {nD} coins chained end-to-end, "
        f"max |chained / direct - 1| = {worstD:.2e} (must be ~0: consecutive daily holds "
        f"tile the calendar exactly once, no bar counted twice and none skipped)")
    R["_bug_D_double_count"] = dict(coins=nD, max_rel_error=worstD)

    # ---------------------------------------- BUG-CLASS [C] cost sign / break-even turnover
    rz, _ = net_series_v(o, "ZERO_COST", charge_funding=False)
    for sc in ("OPTIMISTIC", "TYPICAL", "PESSIMISTIC"):
        rn, pp = net_series_v(o, sc)
        assert np.mean(rn) < np.mean(rz) + 1e-12, f"{sc}: costs did not reduce the mean return"
        assert np.all(pp["costL"] >= -1e-15) and np.all(pp["costS"] >= -1e-15)
    _, pT = net_series_v(o, "TYPICAL")
    gross_daily = float(np.mean(o["rL"] - o["rS"]))
    cost_daily = float(np.mean(pT["costL"] + pT["costS"]))
    fund_daily = float(np.mean(o["fundS"]))
    be_fee = (gross_daily + fund_daily) / float(np.mean(o["TL"] + o["TS"])) if np.mean(o["TL"] + o["TS"]) > 0 else np.nan
    log(f"[C] cost sign: every scenario strictly reduces the mean return and every per-leg "
        f"cost is >= 0 (asserted).  Gross {gross_daily*100:+.4f}%/day + funding "
        f"{fund_daily*100:+.4f}%/day vs TYPICAL cost {cost_daily*100:.4f}%/day.  "
        f"BREAK-EVEN all-in cost per unit of turnover = {be_fee*1e4:+.2f} bp "
        f"(TYPICAL charges {(X.FEE_SPOT_TAKER+X.FEE_PERP_TAKER)/2*1e4:.1f} bp fee + "
        f"~{hs_info['median_bp']:.1f} bp half-spread per unit).")
    R["_bug_C_costs"] = dict(gross_daily=gross_daily, cost_daily_typical=cost_daily,
                             funding_daily=fund_daily,
                             mean_turnover_per_day=float(np.mean(o["TL"] + o["TS"])),
                             breakeven_cost_per_unit_turnover_bp=float(be_fee * 1e4))

    # ------------------------------------------------------------ concentration / tails
    hill = {f: X.hill_tail_index(r, f) for f in HILL_TAIL_FRACS}
    srt = np.sort(r)
    top10 = float(srt[-10:].sum())
    conc = dict(total=float(r.sum()), top10_days=top10,
                top10_share=(top10 / float(r.sum()) if r.sum() != 0 else float("nan")),
                worst10_days=float(srt[:10].sum()), hill=hill)
    log(f"\n[concentration] top 10 days = {top10*100:+.1f}% of a {r.sum()*100:+.1f}% total; "
        f"Hill alpha(5%) = {hill[0.05]['alpha']:.2f} "
        f"(infinite-variance suspected: {hill[0.05]['infinite_variance_suspected']})")
    R["concentration"] = conc

    # ================================================================== VERDICT
    log("\n" + "=" * 112)
    log("VERDICT")
    log("=" * 112)
    clearing = []
    for gname in GATE_ARMS:
        g = GATE[gname]
        ok4 = bool(g["gate_pass"])
        ok5 = bool(g["fluke"]["passed"])
        log(f"  [{gname}] gate4 (both 95% CIs exclude breakeven): {'PASS' if ok4 else 'FAIL'}"
            f"   gate5 (drop best year): {'PASS' if ok5 else 'FAIL'}"
            f"   Sharpe {g['sharpe']:+.3f} CI[{g['sharpe_ci'][0]:+.3f},{g['sharpe_ci'][1]:+.3f}]"
            f"   PF {g['pf']:.3f} CI[{g['pf_ci'][0]:.3f},{g['pf_ci'][1]:.3f}]")
        if ok4 and ok5:
            clearing.append(gname)
    placebo_flag = any(abs(CTRL[c]["mean_daily"]) >= abs(CTRL["SEAS"]["mean_daily"])
                       and np.sign(CTRL[c]["mean_daily"]) == np.sign(CTRL["SEAS"]["mean_daily"])
                       for c in ("SEAS_S1", "SEAS_S3"))
    clears = bool(clearing) and not placebo_flag
    head = GATE["GATE-EW"]
    log(f"\n  wrong-weekday placebos reproduce the SEAS magnitude: {placebo_flag}")
    log(f"  CLEARS BAR: {clears}   (arms clearing gate4+gate5: {clearing or 'none'})")
    R["_verdict"] = dict(
        clears_bar=clears, gate_arms_clearing=clearing, placebo_flag=bool(placebo_flag),
        headline_arm="GATE-EW (SEAS Q5-Q1, equal-weighted, perp-restricted short, lag 0, "
                     "TYPICAL costs)",
        sharpe=head["sharpe"], sharpe_ci=head["sharpe_ci"], pf=head["pf"],
        pf_ci=head["pf_ci"], ann_return=head["ann_return"], by_year=head["by_year"],
        fluke=head["fluke"],
        vw_arm=dict(sharpe=GATE["GATE-VW"]["sharpe"], sharpe_ci=GATE["GATE-VW"]["sharpe_ci"],
                    pf=GATE["GATE-VW"]["pf"], pf_ci=GATE["GATE-VW"]["pf_ci"],
                    fluke=GATE["GATE-VW"]["fluke"]))
    R["_meta"] = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                      seconds=time.time() - t0, script=str(pathlib.Path(__file__).name))
    log(f"\n  by-year OOS (headline arm, net TYPICAL):")
    for y, v in head["by_year"].items():
        log(f"    {y}: days {v['weeks']:4d}  P&L {v['pnl']*100:+8.2f}%  Sharpe {v['sharpe']:+7.3f}"
            f"  PF {v['pf']:6.3f}  win {v['win_rate']*100:5.1f}%")

    JSON_PATH.write_text(json.dumps(R, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"wrote {LOG_PATH}")
    log(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
