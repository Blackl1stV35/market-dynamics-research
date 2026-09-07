#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CROSS-SECTIONAL LOW-VOLATILITY ANOMALY IN CRYPTO (long low-RVOL / short high-RVOL)
=================================================================================
full-rigor empirical test -- same non-negotiable gate as the sibling FX project's

CANDIDATE
    "Cross-Sectional Low-Volatility Anomaly (long low-RVOL / short high-RVOL)"
    Angle: cross-sectional crypto factor strategies -- realized-volatility / low-risk
    characteristic sort.

MECHANISM
    If crypto inherits the equity low-risk anomaly (leverage constraints + lottery demand
    bidding up high-volatility names), the LOWEST trailing-realized-volatility quintile
    should out-earn the HIGHEST on a risk-adjusted basis.

SOURCE (both verified live 2026-09-08 by WebSearch; see CITATIONS below)
    [NULL]     Burggraf, T. & Rudolf, M. (2021), "Cryptocurrencies and the low volatility
               anomaly", Finance Research Letters 40, 101683, DOI 10.1016/j.frl.2020.101683.
               Long/short portfolios over ~1,000 coins, 2013-04-28 .. 2019-11-01: NO
               significant low-volatility premium.
    [POSITIVE] Pyo, S. & Jang, H. (2026), "Revisiting the low-volatility anomaly in
               cryptocurrency markets", Finance Research Letters 97, 109851,
               DOI 10.1016/j.frl.2026.109851.  Volatility-sorted portfolios from daily
               realized volatility across multiple formation/holding horizons + Fama-MacBeth
               cross-sectional regressions; the premium is "weak and unstable in earlier
               subperiods but becomes significantly stronger in later periods" (post-2017),
               which is essentially the whole local sample.
    CITATION NOTE (the survey flagged this and asked the implementer to verify): the survey
               could not confirm the 2026 paper's author list beyond the lead author.  I
               verified it independently on 2026-09-08: the co-author is Huisu Jang (Sujin
               Pyo = original draft / methodology / data curation; Huisu Jang = review &
               editing / supervision / funding, NRF Korea).  I ALSO correct the survey's
               bibliographic detail: the article is NOT "in press / March 2026" -- it is
               Finance Research Letters vol. 97 (May 2026), article 109851.  ScienceDirect
               and ResearchGate both return HTTP 403 to an unauthenticated fetch, so the
               abstract text quoted above is from the search-engine snippet of the
               ScienceDirect record, not from the article PDF: I have NOT read the full
               paper and do not claim to have replicated its exact portfolio construction.
    The two papers DISAGREE about exactly this sample window, so the test is falsifiable in
    both directions -- a null here corroborates Burggraf & Rudolf out of sample, a positive
    corroborates Pyo & Jang.

EXTRACTED RULE (pre-registered -- every element below fixed before any number existed)
    (1) RVOL_i,w = sample std-dev (ddof=1) of coin i's DAILY close-to-close SIMPLE returns
        over the trailing 28 calendar days ending on the LAST day of week w.  Strictly the
        data available at the decision timestamp: no bar from the holding week enters it.
    (2) ELIGIBILITY = the existing harness filter, UNCHANGED: ranking week and the 4 prior
        weeks each have 7 complete daily bars; trailing-28-day MEDIAN daily quote volume
        >= USD 1M; >= 10 eligible names that week (else the week is not formed).
    (3) Winsorize RVOL cross-sectionally at the 1st/99th percentile, rank, cut to quintiles.
    (4) LONG the LOWEST-RVOL quintile, SHORT the HIGHEST-RVOL quintile.  Dollar-volume
        weighting = PRIMARY arm; equal weighting = secondary.
    (5) Hold exactly one week, exit at the next Sunday boundary, re-form.
    (6) Short leg = USDT-M PERP, every real funding settlement crossed during the holding
        week charged at the validated sign convention (a SHORT RECEIVES when the rate > 0).
        Spot-short at VIP-0 borrow = secondary construction.
    PRE-REGISTERED SECONDARY ARMS (family-level multiplicity control, NOT free parameters):
        formation window F in {14, 28, 56} days  x  holding period K in {1, 2, 4} weeks.
        The (F=28, K=1) cell is THE gate arm; the other 8 are a disclosed family.
    VALIDATION ARM (the 2026 paper's own second test): weekly Fama-MacBeth cross-sectional
        regression of the ONE-WEEK-AHEAD return on lagged RVOL with log(price) [the size
        proxy], MOM1 and log(dollar volume) as controls; Newey-West(4) t on the time series
        of slopes.  The characteristic must be PRICED IN THE PANEL, not only in the sort.

GATES (identical to the sibling FX project's; non-negotiable)
    1. strictly causal -- asserted at runtime by future-perturbation (BUG-CLASS B, I)
    2. full available real-data span (2017-08-13 .. 2026-09-05), real costs, no cost-free
       headline number
    3. OOS by CALENDAR YEAR (span is ~9 years, so year -- not quarter/month -- is the
       natural period; the year of the holding period's entry day labels the observation)
    4. 95% moving-block-bootstrap CI on annualised Sharpe AND profit factor of the NET
       weekly (or K-week) L/S return series; eligible ONLY if PF CI low > 1.0 AND
       Sharpe CI low > 0
    5. fluke-window check: drop the single best calendar year, must still clear gate 4
    6. explicit bug-class checks, each reported individually (BUG-CLASS A..K below)

WHAT IS REUSED vs. BUILT FRESH (this thread's disclosure rule)
    REUSED BY DIRECT IMPORT (not copied) from
    applications/crypto_prop_trading/paper_candidate_xsec_size_momentum_volume_factors.py
    -- i.e. the SAME objects, so this test cannot silently diverge from the sibling's
    pipeline: FEE_SOURCES, COST_SCENARIOS, leg_cost, load_panel, weekly_from_daily,
    characteristics, eligibility, holding_returns, load_perp_meta, perp_feasible,
    load_funding, load_borrow, load_halfspreads, winsorize, form_weights, drift,
    turnover_terms, net_series, records_from, agg, sharpe_pf, block_bootstrap, by_year,
    summarise, hill_tail_index, nw_tstat, and the constants FLOOR_PRIMARY / FLOORS /
    MIN_PRIOR_WEEKS / MIN_CROSS_SECTION / N_QUANTILES / WINSOR / CHARS / BOOT_B / SEED.
    That module's FEE_SOURCES block (Binance VIP-0 spot 0.100%/0.100%, USDT-M 0.0200%
    maker / 0.0500% taker, re-verified 2026-09-08, incl. the disclosed ambiguous 0.095%
    fee/schedule row carried ONLY into PESSIMISTIC) is reused VERBATIM WITH ATTRIBUTION --
    no fee rate is re-invented here.
    REUSED AS DATA: data/crypto_xsec_vision/ (663-symbol survivorship-bias-free Binance
    daily spot panel incl. 191 delisted names; um_funding real settlement archive;
    roll_halfspread_cache.json; borrow_vip0_2026-09-08.json).  Zero new fetches.
    COPIED-WITH-A-CHANGE (both changes disclosed, both verified against the original at
    runtime): run_sort -> run_sort_k (adds a K-week non-overlapping holding period with a
    phase offset, and adds "RVOL" to the winsorised-characteristic tuple); fluke_check ->
    fluke_check_L (takes the block length as an argument).  BUG-CLASS J asserts run_sort_k
    at K=1, phase 0 reproduces the sibling's run_sort bit-for-bit, and BUG-CLASS K asserts
    the recomputed MOM1 gate series matches the sibling's SAVED results JSON exactly.
    NEW CODE: rvol_weekly() (the trailing-F-day return-vol weekly aggregate -- the one real
    code addition the survey identified), parkinson_weekly(), amihud_weekly(), load_lows(),
    holding_returns_k(), the K-week funding aggregation, the Fama-MacBeth validation arm,
    the RVOL-vs-prior-characteristic overlap diagnostics, the label-permutation placebo,
    and every bug-class check from G onward.
    NOT USED: applications/problem7_statarb_* .  I checked those directories (perpbasis /
    pinnedpair / realpair): they are a DIFFERENT framing (statistical POWER of pair
    cointegration / perp-basis spreads) with no cross-sectional characteristic sort, no
    quintile machinery and no factor work, so nothing there is applicable to a
    cross-sectional volatility sort and nothing here re-derives or contradicts them.

PRIOR-ART CONSTRAINT HONORED (the survey verified this and required it be honored)
    The sibling factor script's VOL and VOLSTD are DOLLAR-VOLUME level and dollar-volume
    dispersion -- NOT return volatility.  Realized RETURN volatility has never been sorted
    on in this project.  RVOL is therefore genuinely new.  Because two adjacent
    characteristic sorts have ALREADY FAILED here (the size/momentum/volume factor script:
    CLEARS BAR False, and the Amihud x momentum double sort: CLEARS BAR False), MANDATORY
    overlap diagnostics are run and reported whatever the headline says:
      (a) spanning regression of the RVOL long-short series on the already-tested PRC /
          MOM1..MOM4 / VOL / VOLSTD legs, and
      (b) cross-sectional Spearman between RVOL and the Amihud illiquidity characteristic
          (the double-sort harness's own definition: rolling mean of |r_d| / quote-volume;
          its own _overlap_spearman diagnostic against 1/dollar-volume was mean 0.937).
    If RVOL is spanned by, or near-collinear with, characteristics already rejected, THAT
    IS THE FINDING and it is reported as such.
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

import paper_candidate_xsec_size_momentum_volume_factors as X   # noqa: E402  (reuse, see header)

ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_xsec_vision"
SPOT_DIR = DATA / "spot_1d"
SIBLING_RESULTS = HERE / "results_xsec_factors" / "xsec_factors_results.json"
RES = HERE / "results_xsec_low_volatility"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "xsec_low_volatility_log.txt"
JSON_PATH = RES / "xsec_low_volatility_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


X._LOG = _LOG          # route the reused module's own logging into this run's log file


# ================= PRE-REGISTRATION (fixed before any result existed) =================
CHAR = "RVOL"
X.CHARS[CHAR] = (False, "risk")            # long LOW volatility  (the anomaly's own sign)
X.CHARS["RVOLP"] = (False, "risk")         # Parkinson-vol robustness twin, same sign
PAPER_CHARS_PRIOR = ["PRC", "MAXPRC", "MOM1", "MOM2", "MOM3", "MOM4", "VOL", "VOLSTD"]
SPANNING_LEGS = ["PRC", "MOM1", "MOM2", "MOM3", "MOM4", "VOL", "VOLSTD"]
NEG_CTRL = ["MOM8", "MOM16", "MOM50", "MOM100"]

F_PRIMARY = 28                              # formation window, calendar days
K_PRIMARY = 1                               # holding period, weeks
F_ARMS = (14, 28, 56)
K_ARMS = (1, 2, 4)
GATE_WEIGHTING = "DV"
GATE_SHORT_MODE = "perp"
GATE_SCENARIO = "TYPICAL"
GATE_FLOOR = X.FLOOR_PRIMARY                # USD 1M/day trailing-28d median quote volume
PHASE_PRIMARY = 0
AMIHUD_WINDOWS = (14, 28)                   # 14 = the double-sort harness's own T_ILLIQ
BOOT_L_DAYS = 28                            # block length in CALENDAR days -> /(7K) periods
BOOT_L_ALT_DAYS = (14, 56, 91)
PLACEBO_DRAWS = 200
FM_LAGS = 4
SEED = X.SEED


def boot_L(K):
    return max(1, int(round(BOOT_L_DAYS / (7.0 * K))))


class bars_per_year:
    """The reused statistics block annualises with the module-level X.BARS_PER_YEAR; a
    K-week holding period has 52/K observations per year."""

    def __init__(self, v):
        self.v = float(v)

    def __enter__(self):
        self.old = X.BARS_PER_YEAR
        X.BARS_PER_YEAR = self.v
        return self

    def __exit__(self, *a):
        X.BARS_PER_YEAR = self.old


# =============================================================================== NEW CODE
def load_lows(P):
    """The reused load_panel() keeps O/C/H/QV but not L; the Parkinson robustness twin needs
    lows.  Same grid, same indexing, same 'positive prices only' filter."""
    L = np.full((P["D"], P["N"]), np.nan)
    for j, s in enumerate(P["syms"]):
        df = pd.read_csv(SPOT_DIR / f"{s}.csv")
        ii = ((df["open_time_ms"].to_numpy(np.int64) - P["grid0"]) // X.DAY_MS).astype(np.int64)
        good = (df["close"].to_numpy(float) > 0) & (df["open"].to_numpy(float) > 0)
        L[ii[good], j] = df["low"].to_numpy(float)[good]
    return L


def daily_simple_returns(P):
    C = P["C"]
    R = np.full_like(C, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[1:] = C[1:] / C[:-1] - 1.0
    return R


def rvol_weekly(P, F, R=None):
    """THE one real code addition: a trailing-F-CALENDAR-DAY return-volatility aggregate on
    the weekly panel, with the same strict week-boundary discipline the harness enforces.

    RVOL[w, j] = std(ddof=1) of the F daily close-to-close SIMPLE returns whose LAST return
    is that of week w's final day (daily grid row 7w+6).  Window = rows [7w+7-F, 7w+7), so
    the newest bar used is week w's Saturday close and the oldest price touched is the close
    of day 7w+6-F -- nothing from the holding week w+1 can enter.  NaN unless all F returns
    are finite (strict; no min-observations relaxation).
    """
    if R is None:
        R = daily_simple_returns(P)
    W, N = P["W"], P["N"]
    out = np.full((W, N), np.nan)
    for w in range(W):
        e = 7 * w + 7
        s = e - F
        if s < 0:
            continue
        blk = R[s:e]
        ok = np.isfinite(blk).all(0)
        if ok.any():
            out[w, ok] = blk[:, ok].std(0, ddof=1)
    return out


def parkinson_weekly(P, Lo, F):
    """Robustness twin: Parkinson (1980) high-low range volatility over the same F-day
    window, expressed as a daily-return sigma.  Bid-ask bounce enters a close-to-close
    std-dev directly; it enters a high-low range differently, so a premium that survives
    close-to-close but dies here (or vice-versa) is a microstructure artefact, not risk."""
    H, C = P["H"], P["C"]
    with np.errstate(invalid="ignore", divide="ignore"):
        u = np.where(np.isfinite(H) & np.isfinite(Lo) & (Lo > 0) & (H > 0),
                     np.log(np.where(H > 0, H, np.nan) / np.where(Lo > 0, Lo, np.nan)), np.nan)
    u2 = u * u
    W, N = P["W"], P["N"]
    out = np.full((W, N), np.nan)
    k = 1.0 / (4.0 * np.log(2.0))
    for w in range(W):
        e = 7 * w + 7
        s = e - F
        if s < 0:
            continue
        blk = u2[s:e]
        ok = np.isfinite(blk).all(0) & np.isfinite(C[e - 1])
        if ok.any():
            out[w, ok] = np.sqrt(k * blk[:, ok].mean(0))
    return out


def amihud_weekly(P, T, R=None):
    """The Amihud illiquidity characteristic EXACTLY as the already-run double-sort harness
    defines it (paper_candidate_momentum_liquidity_double_sort.py, daily_quantities):
    rolling MEAN over T days of |r_d| / quote_volume_d, days with QV <= 0 dropped.  Evaluated
    here at week w's last day so it is directly comparable, week by week, with RVOL."""
    if R is None:
        R = daily_simple_returns(P)
    QV = P["QV"]
    with np.errstate(invalid="ignore", divide="ignore"):
        A = np.where(np.isfinite(R) & np.isfinite(QV) & (QV > 0),
                     np.abs(R) / np.where(QV > 0, QV, np.nan), np.nan)
    W, N = P["W"], P["N"]
    out = np.full((W, N), np.nan)
    for w in range(W):
        e = 7 * w + 7
        s = e - T
        if s < 0:
            continue
        blk = A[s:e]
        ok = np.isfinite(blk).all(0)
        if ok.any():
            out[w, ok] = blk[:, ok].mean(0)
    return out


def holding_returns_k(P, Wk, K, lag=0):
    """Generalisation of the reused holding_returns() to a K-week hold.  Position formed at
    the close of ranking week w is entered at the first open of holding week h = w+1 and
    exited at the first open of week h+K (lag 1 = second open, the skip-a-day arm).  If the
    exit bar does not exist the position closes at the LAST finite close inside weeks
    [h, h+K) -- terminal / delisting return, NEVER dropped.  At K=1 this is asserted
    identical to the sibling's holding_returns() (BUG-CLASS J)."""
    W, N = Wk["nbars"].shape
    ent = Wk["open_first"] if lag == 0 else Wk["open_second"]
    ex = np.full((W, N), np.nan)
    if K < W:
        ex[: W - K] = ent[K:]
    terminal = np.isfinite(ent) & ~np.isfinite(ex)
    C = P["C"]
    last_close = np.full((W, N), np.nan)
    ar = np.arange(N)
    for h in range(W):
        blk = C[7 * h: min(7 * (h + K), P["D"])]
        if blk.shape[0] == 0:
            continue
        fin = np.isfinite(blk)
        any_ = fin.any(0)
        idx = blk.shape[0] - 1 - np.argmax(fin[::-1], axis=0)
        lc = blk[idx, ar]
        lc[~any_] = np.nan
        last_close[h] = lc
    ex = np.where(terminal, last_close, ex)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = ex / ent - 1.0
    week_end_idx = (7 * (np.arange(W) + K) - 1)[:, None]
    delisted = terminal & (P["last_idx"][None, :] <= week_end_idx)
    gap = terminal & ~delisted
    return dict(r=r, terminal=terminal, delisted=delisted, gap=gap, entry=ent, exit=ex)


WINSOR_CHARS = ("PRC", "MAXPRC", "VOL", "VOLSTD", "RVOL", "RVOLP")   # <- the one added tuple


def run_sort_k(P, Wk, ch, elig, HR, perp_ok, Fk, borrow_rate, hs_by_year, char, weighting,
               short_mode, lag_label, K=1, phase=0):
    """COPIED from paper_candidate_xsec_size_momentum_volume_factors.run_sort with exactly
    two disclosed changes: (i) a K-week non-overlapping holding period with a phase offset,
    (ii) WINSOR_CHARS instead of the hard-coded 4-tuple, so RVOL is winsorised as the rule
    requires.  Everything else -- eligibility, quintile sort, DV/EW weighting, drift-aware
    turnover, unenterable/delisting handling, the market leg -- is unchanged.
    Fk[h] must already be the funding summed over holding weeks h .. h+K-1."""
    long_high = X.CHARS[char][0]
    vals_all = ch[char]
    dv_all = Wk["dv"]
    W, N = vals_all.shape
    yrs = P["dates"].year.to_numpy()
    out = dict(h=[], year=[], n_elig=[], n_long=[], n_short=[], n_short_feas=[],
               rL=[], rS=[], fundS=[], borrowS=[], TL=[], HL=[], TS=[], HS=[],
               delist_L=[], delist_S=[], unent_L=[], unent_S=[], cmkt=[],
               delist_ret_L=[], delist_ret_S=[])
    prevL = (None, None)
    prevS = (None, None)
    r = HR["r"]

    def liquidate_into_last(prev, Tk, Hk):
        if prev[0] is not None and out["h"]:
            hs_l = hs_by_year.get(int(yrs[7 * out["h"][-1]]), hs_by_year[max(hs_by_year)])
            out[Tk][-1] += float(prev[1].sum())
            out[Hk][-1] += float((prev[1] * hs_l[prev[0]]).sum())

    for w in range(phase, W - 1 - K, K):
        h = w + 1
        e = np.flatnonzero(elig[w] & np.isfinite(vals_all[w]))
        if e.size < X.MIN_CROSS_SECTION:
            liquidate_into_last(prevL, "TL", "HL")
            liquidate_into_last(prevS, "TS", "HS")
            prevL = prevS = (None, None)
            continue
        vals = vals_all[w, e]
        dvw = np.full(N, np.nan)
        dvw[e] = X.winsorize(dv_all[w, e])
        if char in WINSOR_CHARS:
            vals = X.winsorize(vals)
        li, lw, si, sw = X.form_weights(vals, e, long_high, weighting, dvw)
        hs_vec = hs_by_year.get(int(yrs[7 * h]), hs_by_year[max(hs_by_year)])

        # ---- long leg (spot)
        rl = r[h, li]
        unl = ~np.isfinite(rl)
        rl = np.where(unl, 0.0, rl)
        li2, lw2 = li[~unl], lw[~unl]
        if lw2.sum() > 0:
            lw2 = lw2 / lw2.sum()
        TL, HL = X.turnover_terms(li2, lw2, prevL[0], prevL[1], hs_vec)
        rL = float((lw2 * rl[~unl]).sum()) if lw2.size else 0.0
        dl = HR["delisted"][h, li2]
        prevL = X.drift(li2, lw2, rl[~unl])
        # ---- short leg
        if short_mode == "none":
            si2, sw2 = np.array([], np.int64), np.array([])
            n_feas = 0
        else:
            feas = np.ones(si.size, bool)
            if short_mode == "perp":
                # a perp must exist for EVERY week of the K-week hold
                feas = perp_ok[h: h + K, :][:, si].all(0)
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
        fS = float((sw3 * Fk[h, si3]).sum()) if (sw3.size and short_mode == "perp") else 0.0
        bS = (float((sw3 * borrow_rate[si3]).sum() * 7.0 * K)
              if (sw3.size and short_mode == "margin") else 0.0)
        ds = HR["delisted"][h, si3]
        prevS = X.drift(si3, sw3, rs[~uns])
        # ---- market (all eligible, DV-weighted, gross)
        re_ = r[h, e]
        okm = np.isfinite(re_)
        mw = dvw[e][okm]
        cm = float((mw * re_[okm]).sum() / mw.sum()) if mw.sum() > 0 else 0.0

        out["h"].append(h); out["year"].append(int(yrs[7 * h]))
        out["n_elig"].append(int(e.size)); out["n_long"].append(int(li2.size))
        out["n_short"].append(int(si3.size)); out["n_short_feas"].append(n_feas)
        out["rL"].append(rL); out["rS"].append(rS); out["fundS"].append(fS)
        out["borrowS"].append(bS)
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
    o["lag"] = lag_label; o["K"] = K; o["phase"] = phase
    return o


def block_bootstrap_alpha(a, L, alpha, B=X.BOOT_B, seed=SEED, idx=None):
    """COPIED from the sibling's block_bootstrap with one change: the CI level is an argument,
    so a FAMILY of pre-registered arms can be graded at a Bonferroni-adjusted level instead of
    at a nominal 5% that 9 cells would blow through by chance."""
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
        sh = m / np.sqrt(v) * np.sqrt(X.BARS_PER_YEAR)
        pf = p.sum(1) / g.sum(1)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    lo, hi = 100.0 * alpha / 2.0, 100.0 * (1.0 - alpha / 2.0)
    return (float(np.percentile(sh, lo)), float(np.percentile(sh, hi)),
            float(np.percentile(pf, lo)), float(np.percentile(pf, hi)))


def fluke_check_L(recs, label, L, quiet=False):
    """COPIED from the sibling's fluke_check with one change: the block length is an
    argument (a K-week period series needs 28/(7K) periods, not a hard-coded 4)."""
    a = X.agg(recs)
    yrs = sorted(set(a["yr"].tolist()))
    pnl = {y: float(a["s"][a["yr"] == y].sum()) for y in yrs}
    best = max(pnl, key=pnl.get)
    idx = np.flatnonzero(a["yr"] != best)
    sh, pf, ann = X.sharpe_pf(a, idx)
    sl, shh, pl, ph = X.block_bootstrap(a, L, idx=idx)
    passed = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
    tot = sum(pnl.values())
    if not quiet:
        log(f"  fluke[{label}]: drop best year {best} ({pnl[best]*100:+.1f}% of {tot*100:+.1f}% "
            f"total P&L) -> Sharpe {sh:+.3f} CI[{sl:+.3f},{shh:+.3f}]  PF {pf:.3f} "
            f"CI[{pl:.3f},{ph:.3f}]  {'PASS' if passed else 'FAIL'}")
    return dict(best_year=int(best), best_year_pnl=pnl[best], total_pnl=tot,
                share_of_total=(pnl[best] / tot if tot else float("nan")),
                sharpe_ex=sh, sharpe_ci_ex=[sl, shh], pf_ex=pf, pf_ci_ex=[pl, ph],
                passed=passed)


def arm(o, scenario=GATE_SCENARIO, label="", K=1, quiet=False, **kw):
    """net series -> records -> summarise, with the right annualisation and block length."""
    r, parts = X.net_series(o, scenario, **kw)
    recs = X.records_from(o, r)
    with bars_per_year(52.0 / K):
        out, a = X.summarise(recs, label, L=boot_L(K), quiet=quiet)
    return r, parts, recs, out, a


def permute_char(vals, elig, rng):
    out = np.full_like(vals, np.nan)
    for w in range(vals.shape[0]):
        e = np.flatnonzero(elig[w] & np.isfinite(vals[w]))
        if e.size:
            out[w, e] = vals[w, e][rng.permutation(e.size)]
    return out


def fama_macbeth(ch_rv, ch_prior, Wk, elig, HR, P, winsor_y=False, standardise=False):
    """Weekly cross-sectional regression of the ONE-WEEK-AHEAD return on lagged RVOL plus
    log(price), MOM1 and log(dollar volume); NW(4) t on the time series of slopes."""
    W = ch_rv.shape[0]
    rows = []
    names = ["RVOL", "logPRC", "MOM1", "logDV"]
    for w in range(W - 2):
        h = w + 1
        e = np.flatnonzero(elig[w] & np.isfinite(ch_rv[w]) & np.isfinite(ch_prior["MOM1"][w])
                           & np.isfinite(Wk["close_w"][w]) & np.isfinite(Wk["dv"][w])
                           & (Wk["dv"][w] > 0) & np.isfinite(HR["r"][h]))
        if e.size < X.MIN_CROSS_SECTION:
            continue
        y = HR["r"][h, e]
        if winsor_y:
            y = X.winsorize(y)
        cols = [ch_rv[w, e], np.log(Wk["close_w"][w, e]), ch_prior["MOM1"][w, e],
                np.log(Wk["dv"][w, e])]
        cols = [X.winsorize(c) for c in cols]
        if standardise:
            cols = [(c - c.mean()) / c.std(ddof=1) if c.std(ddof=1) > 0 else c * 0.0
                    for c in cols]
        Z = np.column_stack(cols)
        Z = sm.add_constant(Z, has_constant="add")
        try:
            b = np.linalg.lstsq(Z, y, rcond=None)[0]
        except np.linalg.LinAlgError:
            continue
        rows.append(dict(w=w, year=int(P["dates"].year.to_numpy()[7 * h]), n=int(e.size),
                         b=b))
    B = np.array([r["b"] for r in rows])
    out = dict(n_weeks=len(rows), mean_n=float(np.mean([r["n"] for r in rows])) if rows else 0.0,
               regressors=names, winsor_y=winsor_y, standardised=standardise)
    for i, nm in enumerate(["const"] + names):
        m = X.nw_tstat(B[:, i], lags=FM_LAGS)
        out[nm] = dict(mean_slope=float(B[:, i].mean()), t_nw=float(m.tvalues[0]),
                       se_nw=float(m.bse[0]))
    return out, B, rows


def fama_macbeth_uni(ch_rv, Wk, elig, HR, P, standardise=False):
    W = ch_rv.shape[0]
    sl, yrs = [], []
    for w in range(W - 2):
        h = w + 1
        e = np.flatnonzero(elig[w] & np.isfinite(ch_rv[w]) & np.isfinite(HR["r"][h]))
        if e.size < X.MIN_CROSS_SECTION:
            continue
        y = HR["r"][h, e]
        c = X.winsorize(ch_rv[w, e])
        if standardise and c.std(ddof=1) > 0:
            c = (c - c.mean()) / c.std(ddof=1)
        Z = sm.add_constant(c.reshape(-1, 1), has_constant="add")
        b = np.linalg.lstsq(Z, y, rcond=None)[0]
        sl.append(b[1]); yrs.append(int(P["dates"].year.to_numpy()[7 * h]))
    sl = np.array(sl)
    m = X.nw_tstat(sl, lags=FM_LAGS)
    return dict(n_weeks=int(sl.size), mean_slope=float(sl.mean()), t_nw=float(m.tvalues[0]),
                standardised=standardise,
                by_year={int(y): float(sl[np.array(yrs) == y].mean())
                         for y in sorted(set(yrs))})


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    R = {}
    log("=" * 112)
    log("CROSS-SECTIONAL LOW-VOLATILITY ANOMALY IN CRYPTO (long low-RVOL / short high-RVOL)")
    log("  Burggraf & Rudolf (2021) FRL 40:101683 = NULL 2013-2019  vs  Pyo & Jang (2026) "
        "FRL 97:109851 = POSITIVE post-2017")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 112)
    log("\n[citation check -- the survey asked the implementer to verify the 2026 paper's "
        "authors before citing it]")
    log("   VERIFIED 2026-09-08 by web search: authors are Sujin Pyo AND Huisu Jang.  The "
        "survey's bibliographic")
    log("   detail is CORRECTED: the article is Finance Research Letters vol. 97 (May 2026), "
        "art. 109851, DOI")
    log("   10.1016/j.frl.2026.109851 -- not 'in press / March 2026'.  ScienceDirect and "
        "ResearchGate both return")
    log("   HTTP 403 unauthenticated, so I have NOT read the full text: the extracted rule "
        "below is the survey's")
    log("   reading plus the public abstract, and is pre-registered as such.")
    R["_citations"] = dict(
        null_paper=("Burggraf, T. & Rudolf, M. (2021), 'Cryptocurrencies and the low "
                    "volatility anomaly', Finance Research Letters 40, 101683, DOI "
                    "10.1016/j.frl.2020.101683.  Sample 2013-04-28..2019-11-01, ~1,000 "
                    "coins, NO significant low-volatility premium.  Verified 2026-09-08."),
        positive_paper=("Pyo, S. & Jang, H. (2026), 'Revisiting the low-volatility anomaly "
                        "in cryptocurrency markets', Finance Research Letters 97, 109851, "
                        "DOI 10.1016/j.frl.2026.109851.  Author list independently VERIFIED "
                        "2026-09-08 (survey had only the lead author); bibliographic detail "
                        "CORRECTED from 'in press / March 2026' to vol. 97, May 2026."),
        full_text_read=False,
        full_text_note=("ScienceDirect + ResearchGate return HTTP 403 to an unauthenticated "
                        "fetch; abstract obtained via search-engine snippet of the "
                        "ScienceDirect record.  No claim of exact construction replication."))

    # ---------------------------------------------------------------- fees (reused verbatim)
    log("\n[fees] REUSED VERBATIM WITH ATTRIBUTION from "
        "paper_candidate_xsec_size_momentum_volume_factors.FEE_SOURCES (no rate re-invented):")
    for k, v in X.FEE_SOURCES.items():
        log(f"   {k}: {v}")
    log("   cost scenarios:")
    for k, v in X.COST_SCENARIOS.items():
        tag = "DIAGNOSTIC-ONLY" if k in X.NON_GRADEABLE else "GRADEABLE"
        log(f"     {k:12s} [{tag:15s}] fee={v['fee']*100:.4f}% spot_fee={v['spot_fee']*100:.4f}% "
            f"hs_mult={v['hs_mult']}  {v['note']}")
    R["_fees"] = dict(fee_sources=X.FEE_SOURCES,
                      cost_scenarios={k: dict(v) for k, v in X.COST_SCENARIOS.items()},
                      gradeable=list(X.GRADEABLE), non_gradeable=sorted(X.NON_GRADEABLE))

    # ---------------------------------------------------------------- data
    log("\n[data] loading the survivorship-bias-free Vision panel (reused loader, zero new fetches)")
    P = X.load_panel()
    N, D, W = P["N"], P["D"], P["W"]
    n_delisted = int((P["last_idx"] < D - 7).sum())
    log(f"   symbols {N}  days {D}  ({P['dates'][0].date()} .. {P['dates'][-1].date()})  "
        f"weeks {W}  delisted/suspended in panel {n_delisted}")
    Wk = X.weekly_from_daily(P)
    ch_prior = X.characteristics(Wk)
    Lo = load_lows(P)
    Rd = daily_simple_returns(P)
    perp_of, um_meta = X.load_perp_meta(P)
    perp_ok, fund_sym = X.perp_feasible(P, perp_of)
    Fw, n_fund_rows = X.load_funding(P, fund_sym)
    borrow_rate = X.load_borrow(P)
    hs_by_year, hs_info = X.load_halfspreads(P)
    log(f"   perps mapped {len(perp_of)}; funding settlements {n_fund_rows}; borrow rates "
        f"{int(np.isfinite(borrow_rate).sum())}; Roll half-spread median "
        f"{hs_info['median_bp']:.1f} bp")
    R["_data"] = dict(n_symbols=N, n_days=D, n_weeks=W, first_day=str(P["dates"][0].date()),
                      last_day=str(P["dates"][-1].date()), n_delisted=n_delisted,
                      n_perps_mapped=len(perp_of), funding_rows=n_fund_rows,
                      halfspread=hs_info, excluded_at_fetch=len(P["excluded"]))

    # ---- the characteristic
    ch = dict(ch_prior)
    RV = {F: rvol_weekly(P, F, Rd) for F in F_ARMS}
    ch["RVOL"] = RV[F_PRIMARY]
    ch["RVOLP"] = parkinson_weekly(P, Lo, F_PRIMARY)
    AMI = {T: amihud_weekly(P, T, Rd) for T in AMIHUD_WINDOWS}
    elig = {f: X.eligibility(Wk, f) for f in X.FLOORS}
    E = elig[GATE_FLOOR]
    HRk = {K: holding_returns_k(P, Wk, K, 0) for K in K_ARMS}
    HR1lag = holding_returns_k(P, Wk, K_PRIMARY, 1)
    Fk = {K: np.array([Fw[h: h + K].sum(0) if h + K <= W else np.full(N, np.nan)
                       for h in range(W)]) for K in K_ARMS}

    ne = E.sum(1)
    yrs_w = P["dates"].year.to_numpy()[::7]
    log("\n[universe] eligible coins per ranking week at the USD 1M floor "
        "(mean/min/max, weeks formed):")
    for y in sorted(set(yrs_w.tolist())):
        v = ne[yrs_w == y]
        log(f"   {y}: {v.mean():6.1f} / {v.min():4d} / {v.max():4d}   formed "
            f"{(v >= X.MIN_CROSS_SECTION).sum()}/{v.size}")
    cov = {}
    for F in F_ARMS:
        both = E & np.isfinite(RV[F])
        cov[F] = dict(elig_symbol_weeks=int(E.sum()), with_rvol=int(both.sum()),
                      coverage=float(both.sum() / max(E.sum(), 1)))
        log(f"   RVOL{F:2d} defined for {both.sum()}/{E.sum()} eligible symbol-weeks "
            f"({both.sum()/max(E.sum(),1)*100:.2f}%)")
    R["_universe"] = dict(by_year={int(y): dict(mean=float(ne[yrs_w == y].mean()),
                                                min=int(ne[yrs_w == y].min()),
                                                max=int(ne[yrs_w == y].max()))
                                   for y in sorted(set(yrs_w.tolist()))},
                          rvol_coverage=cov)

    # ============================================================ BUG-CLASS CHECKS
    log("\n" + "=" * 112)
    log("BUG-CLASS CHECKS (each reported individually; a strong result is a reason to check "
        "HARDER, not to stop)")
    log("=" * 112)

    # [A] survivorship
    syms = P["syms"]
    jb = syms.index("BCCUSDT")
    wks_bcc = np.flatnonzero(E[:, jb] & np.isfinite(ch["RVOL"][:, jb]))
    log(f"[A] survivorship: BCCUSDT (delisted 2018-11) is in the panel, RANKED with a defined "
        f"RVOL in {wks_bcc.size} weeks; {n_delisted} delisted names retained overall")
    assert wks_bcc.size > 0
    R["_bug_A"] = dict(BCCUSDT_ranked_weeks=int(wks_bcc.size), n_delisted=n_delisted)

    # [B] listing-date look-ahead
    viol = 0
    for w in range(W):
        e = np.flatnonzero(E[w])
        if e.size:
            viol += int((P["first_idx"][e] > 7 * w - 7 * X.MIN_PRIOR_WEEKS).sum())
    log(f"[B] listing-date look-ahead: eligible symbol-weeks with < 28 d of prior history: "
        f"{viol} (must be 0)")
    assert viol == 0
    R["_bug_B"] = dict(history_violations=viol)

    # [I] RVOL causality: perturb the FUTURE, RVOL(w<=T) must not move
    P2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in P.items()}
    wt = W - 30
    P2["C"][7 * (wt + 1):] *= 3.0
    P2["QV"][7 * (wt + 1):] *= 3.0
    R2 = daily_simple_returns(P2)
    leak = max(float(np.nanmax(np.abs(rvol_weekly(P2, F, R2)[: wt + 1] - RV[F][: wt + 1])))
               for F in F_ARMS)
    ami_leak = max(float(np.nanmax(np.abs(amihud_weekly(P2, T, R2)[: wt + 1] - AMI[T][: wt + 1])))
                   for T in AMIHUD_WINDOWS)
    log(f"[I] RVOL causality: tripled every price/volume AFTER week T={wt}; max |RVOL(w<=T) "
        f"change| = {leak:.3e}, max |Amihud(w<=T) change| = {ami_leak:.3e} (both must be 0)")
    assert leak == 0.0 and ami_leak == 0.0
    # off-by-one: RVOL at week w must NOT change if week w+1's bars are perturbed only
    P3 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in P.items()}
    P3["C"][7 * (wt + 1): 7 * (wt + 2)] *= 1.5
    leak1 = float(np.nanmax(np.abs(rvol_weekly(P3, F_PRIMARY, daily_simple_returns(P3))[: wt + 1]
                                   - RV[F_PRIMARY][: wt + 1])))
    # ... and it MUST change if week w's own last bar is perturbed (the window really ends there)
    P4 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in P.items()}
    P4["C"][7 * wt + 6, :] *= 1.5
    d4 = rvol_weekly(P4, F_PRIMARY, daily_simple_returns(P4))[wt] - RV[F_PRIMARY][wt]
    n_moved = int(np.count_nonzero(np.abs(np.nan_to_num(d4, nan=0.0)) > 0))
    log(f"    off-by-one: perturbing ONLY holding-week w+1 moves RVOL(w<=T) by {leak1:.3e} "
        f"(must be 0); perturbing ranking week w's OWN Saturday close moves RVOL(w) for "
        f"{n_moved} symbols (must be > 0 -- the window really ends on the ranking week's "
        f"last day, it is not lagged an extra week)")
    assert leak1 == 0.0 and n_moved > 0
    R["_bug_I"] = dict(rvol_future_leak=leak, amihud_future_leak=ami_leak,
                       next_week_leak=leak1, own_last_bar_moves=n_moved)

    # [H] RVOL engine vs a naive per-symbol recomputation
    rng0 = np.random.default_rng(SEED)
    worst = 0.0
    n_chk = 0
    cand = np.argwhere(E & np.isfinite(ch["RVOL"]))
    pick = cand[rng0.choice(cand.shape[0], size=min(400, cand.shape[0]), replace=False)]
    for w, j in pick:
        c = P["C"][7 * w + 6 - F_PRIMARY: 7 * w + 7, j]
        if not np.isfinite(c).all():
            continue
        naive = float(pd.Series(c).pct_change().dropna().std(ddof=1))
        worst = max(worst, abs(naive / ch["RVOL"][w, j] - 1.0))
        n_chk += 1
    log(f"[H] RVOL engine: {n_chk} random eligible (week, symbol) cells recomputed naively "
        f"with pandas pct_change().std(ddof=1): max relative error {worst:.3e} (must be ~0)")
    assert worst < 1e-9 and n_chk > 100
    R["_bug_H"] = dict(cells_checked=n_chk, max_rel_err=worst)

    # [J] run_sort_k(K=1, phase=0) == the sibling's run_sort, bit for bit
    HRs = X.holding_returns(P, Wk, lag=0)
    for key in ("r", "entry", "exit"):
        a_, b_ = HRs[key], HRk[1][key]
        assert np.array_equal(np.isnan(a_), np.isnan(b_))
        assert np.allclose(a_[~np.isnan(a_)], b_[~np.isnan(b_)], rtol=0, atol=0)
    assert np.array_equal(HRs["delisted"], HRk[1]["delisted"])
    o_ref = X.run_sort(P, Wk, ch, E, HRs, perp_ok, Fw, borrow_rate, hs_by_year,
                       "MOM1", "DV", "perp", "lag0")
    o_new = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                       "MOM1", "DV", "perp", "lag0", K=1, phase=0)
    same = all(np.array_equal(np.asarray(o_ref[k]), np.asarray(o_new[k]))
               for k in ("h", "year", "n_elig", "n_long", "n_short", "rL", "rS", "fundS",
                         "TL", "HL", "TS", "HS", "delist_L", "delist_S"))
    log(f"[J] copied engine: run_sort_k(K=1, phase=0) reproduces the sibling's run_sort on "
        f"MOM1/DV/perp bit-for-bit: {same}")
    assert same
    # and the added winsorisation of RVOL must be rank-neutral (quintiles unchanged)
    o_wz = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                      "RVOL", "DV", "perp", "lag0", K=1, phase=0)
    _sv = WINSOR_CHARS
    globals()["WINSOR_CHARS"] = ("PRC", "MAXPRC", "VOL", "VOLSTD")     # sibling's original tuple
    o_nw = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                      "RVOL", "DV", "perp", "lag0", K=1, phase=0)
    globals()["WINSOR_CHARS"] = _sv
    wz_same = np.allclose(o_wz["rL"], o_nw["rL"]) and np.allclose(o_wz["rS"], o_nw["rS"])
    log(f"    the added 1/99 winsorisation of RVOL is rank-neutral (quintile membership "
        f"identical): {wz_same} -- so it cannot be the source of any result either way")
    R["_bug_J"] = dict(engine_identical=bool(same), winsor_rank_neutral=bool(wz_same))

    # [K] recomputed prior legs vs the sibling's SAVED results JSON
    kj = {}
    if SIBLING_RESULTS.exists():
        sj = json.loads(SIBLING_RESULTS.read_text())
        for g, c in (("GATE-CMOM", "MOM1"), ("GATE-CSMB", "PRC")):
            ws = sj["gate_arms"][g]["weekly_series"]
            oc = (o_new if c == "MOM1" else
                  run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                             c, "DV", "perp", "lag0", K=1, phase=0))
            rr, _ = X.net_series(oc, "TYPICAL")
            d = float(np.max(np.abs(np.array(ws["r_net"]) - rr)))
            kj[g] = dict(char=c, weeks=len(rr), max_abs_diff=d)
            log(f"[K] cross-run reproducibility: recomputed {c}/DV/perp/TYPICAL vs the SAVED "
                f"{g} series in results_xsec_factors/: {len(rr)} weeks, max |diff| = {d:.2e}")
            assert d < 1e-12
    R["_bug_K"] = kj

    # [C] weekly boundaries / [D] chaining / [E] delisting / [F] funding sign
    wd = P["dates"].weekday.to_numpy()
    assert np.all(wd[0::7] == 6) and np.all(wd[6::7] == 5)
    log("[C] week boundaries: every panel row block is Sunday..Saturday UTC (asserted)")
    worstD = 0.0
    nD = 0
    for j in range(N):
        rr = HRk[1]["r"][:, j]
        en = HRk[1]["entry"][:, j]
        fin = np.isfinite(rr) & np.isfinite(en)
        if fin.sum() < 20:
            continue
        hs_ = np.flatnonzero(fin)
        a_, b_ = hs_[0], hs_[-1]
        if not fin[a_:b_ + 1].all():
            continue
        worstD = max(worstD, abs(float(np.prod(1.0 + rr[a_:b_ + 1]))
                                 / float(HRk[1]["exit"][b_, j] / en[a_]) - 1.0))
        nD += 1
    log(f"[D] rebalance-day double count: {nD} coins chained, max |chained/direct - 1| = "
        f"{worstD:.2e} (must be ~0)")
    assert worstD < 1e-9
    dmask = HRk[1]["delisted"][: W - 1]
    dl_r = HRk[1]["r"][: W - 1][dmask]
    log(f"[E] delisting: {int(dmask.sum())} terminal delisting exits at the last available "
        f"close, mean terminal-week return {dl_r.mean()*100:+.1f}% -- none dropped")
    jbtc = syms.index("BTCUSDT")
    q1 = np.asarray((P["dates"].year == 2021) & (P["dates"].month <= 4))[::7]
    f21 = float(Fw[q1, jbtc].sum())
    assert f21 > 0
    log(f"[F] funding sign: BTCUSDT Jan-Apr 2021 funding sum {f21*100:+.2f}% (known strongly "
        f"positive) -> a SHORT is CREDITED; sign asserted > 0")
    # cost sign: more cost must never help
    ocost = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                       "RVOL", "DV", "perp", "lag0", K=1, phase=0)
    means = {sc: float(X.net_series(ocost, sc)[0].mean()) for sc in X.COST_SCENARIOS}
    mono = (means["ZERO_COST"] >= means["OPTIMISTIC"] >= means["TYPICAL"]
            >= means["PESSIMISTIC"])
    log(f"[F2] cost sign/monotonicity on the gate cell: ZERO {means['ZERO_COST']*100:+.4f}% "
        f">= OPTIMISTIC {means['OPTIMISTIC']*100:+.4f}% >= TYPICAL {means['TYPICAL']*100:+.4f}% "
        f">= PESSIMISTIC {means['PESSIMISTIC']*100:+.4f}% per week: {mono}")
    assert mono
    # funding sign: flipping it must move the short leg the other way
    rr_on, _ = X.net_series(ocost, "TYPICAL", charge_funding=True)
    rr_off, _ = X.net_series(ocost, "TYPICAL", charge_funding=False)
    log(f"     funding contribution to the gate cell: {np.mean(rr_on - rr_off)*100:+.4f}%/week "
        f"(= mean weekly funding received by the short leg {ocost['fundS'].mean()*100:+.4f}%)")
    assert abs(np.mean(rr_on - rr_off) - ocost["fundS"].mean()) < 1e-12
    R["_bug_CDEF"] = dict(coins_chained=nD, max_chain_err=worstD,
                          n_delist_terminal=int(dmask.sum()),
                          mean_terminal_ret=float(dl_r.mean()), btc_2021_funding=f21,
                          cost_monotone=bool(mono), scenario_means=means,
                          funding_per_week=float(ocost["fundS"].mean()))

    # ============================================================ CHARACTERISTIC DESCRIPTIVES
    log("\n" + "=" * 112)
    log("THE CHARACTERISTIC: what low-RVOL and high-RVOL quintiles actually contain")
    log("=" * 112)
    desc = []
    for w in range(W - 2):
        e = np.flatnonzero(E[w] & np.isfinite(ch["RVOL"][w]))
        if e.size < X.MIN_CROSS_SECTION:
            continue
        v = ch["RVOL"][w, e]
        order = np.argsort(v, kind="stable")
        q = np.empty(e.size, np.int64)
        q[order] = (np.arange(e.size) * 5) // e.size
        desc.append(dict(w=w, lo=float(np.median(v[q == 0])), hi=float(np.median(v[q == 4])),
                         lo_dv=float(np.median(Wk["dv"][w, e][q == 0])),
                         hi_dv=float(np.median(Wk["dv"][w, e][q == 4])),
                         lo_prc=float(np.median(Wk["close_w"][w, e][q == 0])),
                         hi_prc=float(np.median(Wk["close_w"][w, e][q == 4]))))
    dlo = np.array([d["lo"] for d in desc]); dhi = np.array([d["hi"] for d in desc])
    log(f"   median daily RVOL: LOW quintile {dlo.mean()*100:.2f}%/day, HIGH quintile "
        f"{dhi.mean()*100:.2f}%/day  (spread {dhi.mean()/dlo.mean():.1f}x)")
    log(f"   median weekly dollar volume: LOW quintile USD "
        f"{np.mean([d['lo_dv'] for d in desc])/1e6:.1f}M, HIGH quintile USD "
        f"{np.mean([d['hi_dv'] for d in desc])/1e6:.1f}M")
    log(f"   median coin price: LOW quintile USD {np.median([d['lo_prc'] for d in desc]):.3f}, "
        f"HIGH quintile USD {np.median([d['hi_prc'] for d in desc]):.3f}")
    R["_characteristic"] = dict(low_q_rvol=float(dlo.mean()), high_q_rvol=float(dhi.mean()),
                                low_q_dv=float(np.mean([d["lo_dv"] for d in desc])),
                                high_q_dv=float(np.mean([d["hi_dv"] for d in desc])),
                                weeks=len(desc))

    # ============================================================ OVERLAP DIAGNOSTICS (MANDATORY)
    log("\n" + "=" * 112)
    log("MANDATORY OVERLAP DIAGNOSTICS -- two adjacent characteristic sorts already FAILED "
        "in this thread")
    log("=" * 112)
    ov = {}
    others = dict(AMIHUD14=AMI[14], AMIHUD28=AMI[28],
                  INV_DV=np.where(Wk["dv"] > 0, 1.0 / np.where(Wk["dv"] > 0, Wk["dv"], np.nan),
                                  np.nan),
                  VOLSTD=ch_prior["VOLSTD"], PRC=ch_prior["PRC"],
                  ABS_MOM1=np.abs(ch_prior["MOM1"]), MOM1=ch_prior["MOM1"],
                  RVOL_PARKINSON=ch["RVOLP"])
    for nm, arr in others.items():
        rho = []
        for w in range(W - 2):
            e = np.flatnonzero(E[w] & np.isfinite(ch["RVOL"][w]) & np.isfinite(arr[w]))
            if e.size < X.MIN_CROSS_SECTION:
                continue
            rho.append(float(sps.spearmanr(ch["RVOL"][w, e], arr[w, e])[0]))
        rho = np.array(rho)
        ov[nm] = dict(mean=float(rho.mean()), median=float(np.median(rho)),
                      p10=float(np.percentile(rho, 10)), p90=float(np.percentile(rho, 90)),
                      weeks=int(rho.size))
        log(f"   cross-sectional Spearman(RVOL28, {nm:14s}) within the eligible set: mean "
            f"{rho.mean():+.3f}  median {np.median(rho):+.3f}  [p10 {np.percentile(rho,10):+.3f}, "
            f"p90 {np.percentile(rho,90):+.3f}]  over {rho.size} weeks")
    log(f"   (the double-sort harness's own reference number: Spearman(Amihud, 1/dollar-volume) "
        f"mean +0.937, min +0.861)")
    R["overlap_spearman"] = ov

    # ============================================================ GROSS, PAPER-COMPARABLE
    log("\n" + "=" * 112)
    log("PAPER-COMPARABLE GROSS SPREAD (ZERO_COST, unrestricted short, no funding) -- "
        "Q_low - Q_high, NW(4) t")
    log("=" * 112)
    gross = {}
    cells = {}
    for F in F_ARMS:
        ch[f"RVOL{F}"] = RV[F]
        X.CHARS[f"RVOL{F}"] = (False, "risk")
        globals()["WINSOR_CHARS"] = tuple(list(WINSOR_CHARS) + [f"RVOL{F}"])
    for F in F_ARMS:
        for K in K_ARMS:
            o = run_sort_k(P, Wk, ch, E, HRk[K], perp_ok, Fk[K], borrow_rate, hs_by_year,
                           f"RVOL{F}", "DV", "unrestricted", "lag0", K=K, phase=PHASE_PRIMARY)
            cells[(F, K, "DV", "unrestricted")] = o
            r, _ = X.net_series(o, "ZERO_COST", charge_funding=False)
            m = X.nw_tstat(r, lags=FM_LAGS)
            gross[f"F{F}_K{K}"] = dict(mean_per_period=float(r.mean()), t_nw=float(m.tvalues[0]),
                                       periods=int(r.size),
                                       mean_per_week=float(r.mean() / K),
                                       mean_n_elig=float(o["n_elig"].mean()))
            log(f"   F={F:2d}d K={K}wk  mean {r.mean()*100:+6.3f}% per {K}-week period "
                f"({r.mean()/K*100:+6.3f}%/wk)  t_NW {m.tvalues[0]:+6.2f}  periods {r.size}  "
                f"mean cross-section {o['n_elig'].mean():.0f}")
    # equal-weighted gross twin of the primary
    oew = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                     "RVOL", "EW", "unrestricted", "lag0", K=1, phase=0)
    cells[(F_PRIMARY, 1, "EW", "unrestricted")] = oew
    rew, _ = X.net_series(oew, "ZERO_COST", charge_funding=False)
    mew = X.nw_tstat(rew, lags=FM_LAGS)
    log(f"   F=28 K=1 EQUAL-weighted gross: mean {rew.mean()*100:+6.3f}%/wk  t_NW "
        f"{mew.tvalues[0]:+6.2f}")
    gross["F28_K1_EW"] = dict(mean_per_period=float(rew.mean()), t_nw=float(mew.tvalues[0]))
    R["gross_paper_comparable"] = gross

    # ============================================================ FAMA-MACBETH VALIDATION ARM
    log("\n" + "=" * 112)
    log("VALIDATION ARM (Pyo & Jang's own second test): weekly Fama-MacBeth cross-sectional "
        "regressions, NW(4)")
    log("=" * 112)
    fm = {}
    for tag, (wy, std) in dict(primary=(False, False), standardised=(False, True),
                               winsorised_y=(True, False)).items():
        out, B, rows = fama_macbeth(ch["RVOL"], ch_prior, Wk, E, HRk[1], P,
                                    winsor_y=wy, standardise=std)
        fm[tag] = out
        log(f"   [{tag:13s}] {out['n_weeks']} weekly cross-sections, mean N "
            f"{out['mean_n']:.0f}:")
        for nm in ["RVOL", "logPRC", "MOM1", "logDV"]:
            log(f"      {nm:8s} mean slope {out[nm]['mean_slope']:+.5f}  t_NW "
                f"{out[nm]['t_nw']:+6.2f}")
    uni = fama_macbeth_uni(ch["RVOL"], Wk, E, HRk[1], P, standardise=False)
    uni_s = fama_macbeth_uni(ch["RVOL"], Wk, E, HRk[1], P, standardise=True)
    log(f"   [univariate  ] RVOL alone: mean slope {uni['mean_slope']:+.5f}  t_NW "
        f"{uni['t_nw']:+6.2f}  ({uni['n_weeks']} weeks)")
    log(f"   [univar. z   ] RVOL z-scored: mean slope {uni_s['mean_slope']*100:+.4f}%/wk per "
        f"1 sd  t_NW {uni_s['t_nw']:+6.2f}")
    log("   sign reading: the anomaly predicts a NEGATIVE slope on RVOL (low vol -> higher "
        "subsequent return).")
    fm["univariate"] = uni
    fm["univariate_standardised"] = uni_s
    R["fama_macbeth"] = fm

    # ============================================================ NET SCOREBOARD / GATE ARM
    log("\n" + "=" * 112)
    log("NET, TRADEABLE ARMS -- real costs, real funding.  PRE-REGISTERED GATE ARM = "
        "RVOL28 / K=1wk / DV / perp short / TYPICAL / USD 1M floor")
    log("=" * 112)
    board = {}
    family = {}
    for F in F_ARMS:
        for K in K_ARMS:
            key = (F, K, "DV", "perp")
            o = run_sort_k(P, Wk, ch, E, HRk[K], perp_ok, Fk[K], borrow_rate, hs_by_year,
                           f"RVOL{F}", "DV", "perp", "lag0", K=K, phase=PHASE_PRIMARY)
            cells[key] = o
            lbl = f"RVOL{F}/K{K}/DV/perp/TYPICAL"
            r, parts, recs, out, a = arm(o, "TYPICAL", lbl, K=K)
            fl = fluke_check_L(recs, lbl, boot_L(K), quiet=True)
            out["fluke"] = fl
            out["clears"] = bool(out["gate_pass"] and fl["passed"])
            # FAMILY-LEVEL MULTIPLICITY CONTROL: 9 pre-registered cells -> Bonferroni alpha
            with bars_per_year(52.0 / K):
                bsl, bshh, bpl, bph = block_bootstrap_alpha(a, boot_L(K), 0.05 / 9.0)
                fidx = np.flatnonzero(a["yr"] != fl["best_year"])
                fsl, _, fpl, _ = block_bootstrap_alpha(a, boot_L(K), 0.05 / 9.0, idx=fidx)
            out["bonferroni_ci"] = dict(alpha=0.05 / 9.0, sharpe_ci=[bsl, bshh],
                                        pf_ci=[bpl, bph],
                                        gate4=bool(np.isfinite(bsl) and np.isfinite(bpl)
                                                   and bsl > 0 and bpl > 1.0),
                                        gate5=bool(np.isfinite(fsl) and np.isfinite(fpl)
                                                   and fsl > 0 and fpl > 1.0))
            out["clears_bonferroni"] = bool(out["bonferroni_ci"]["gate4"]
                                            and out["bonferroni_ci"]["gate5"])
            family[f"F{F}_K{K}"] = out
            board[lbl] = out
            log(f"      -> gate5(fluke, drop {fl['best_year']}) "
                f"{'PASS' if fl['passed'] else 'FAIL'};  Bonferroni(alpha=0.05/9) "
                f"Sharpe CI[{bsl:+.3f},{bshh:+.3f}] PF CI[{bpl:.3f},{bph:.3f}] -> "
                f"{'CLEARS' if out['clears_bonferroni'] else 'does not clear'}")
    log("   pre-registered secondary-arm family (3 formation x 3 holding = 9 cells; the "
        "(28d, 1wk) cell is THE gate arm):")
    n_family_clear = sum(1 for v in family.values() if v["clears"])
    n_family_bonf = sum(1 for v in family.values() if v["clears_bonferroni"])
    log(f"   cells clearing gate4 AND gate5 at the NOMINAL 5% level: {n_family_clear}/9")
    log(f"   cells clearing gate4 AND gate5 at the BONFERRONI 5%/9 level: {n_family_bonf}/9")
    log("   (a family of 9 at a nominal 5% two-sided rate would produce ~0.45 spurious "
        "clears by chance, so a single nominally-clearing cell is NOT evidence; the "
        "candidate's own verdict is decided by the PRE-REGISTERED (28d, 1wk) cell.)")
    R["arm_family"] = family
    R["arm_family_n_clearing"] = n_family_clear
    R["arm_family_n_clearing_bonferroni"] = n_family_bonf

    # ---- the gate arm, in full
    log("\n" + "-" * 112)
    log("GATE ARM IN FULL")
    log("-" * 112)
    og = cells[(F_PRIMARY, K_PRIMARY, "DV", "perp")]
    rg, partsg, recsg, outg, ag = arm(og, GATE_SCENARIO, "GATE = RVOL28/K1/DV/perp/TYPICAL",
                                      K=K_PRIMARY)
    flg = fluke_check_L(recsg, "GATE", boot_L(K_PRIMARY))
    log("  by year: " + "  ".join(f"{y}:{v['pnl']*100:+.1f}%/{v['weeks']}w"
                                  for y, v in outg["by_year"].items()))
    log(f"  mean weekly: long-leg net {partsg['long_net'].mean()*100:+.3f}%  short-leg net "
        f"{partsg['short_net'].mean()*100:+.3f}%  (funding {og['fundS'].mean()*100:+.3f}%, "
        f"cost L {partsg['costL'].mean()*100:.3f}% S {partsg['costS'].mean()*100:.3f}%)  "
        f"turnover L {og['TL'].mean():.2f} S {og['TS'].mean():.2f}")
    log(f"  breadth: mean eligible {og['n_elig'].mean():.1f}, long names "
        f"{og['n_long'].mean():.1f}, short names {og['n_short'].mean():.1f} of "
        f"{og['n_short_feas'].mean():.1f} perp-feasible; weeks with a feasible short "
        f"{np.mean(og['n_short']>0)*100:.0f}%")
    log(f"  delisted-during-hold: long {int(og['delist_L'].sum())} short "
        f"{int(og['delist_S'].sum())}; unenterable: long {int(og['unent_L'].sum())} short "
        f"{int(og['unent_S'].sum())}")
    hill = {f"top{int(f*100)}pct": X.hill_tail_index(rg, f) for f in X.HILL_TAIL_FRACS}
    log(f"  Hill tail index (5%/10%): alpha {hill['top5pct']['alpha']:.2f} / "
        f"{hill['top10pct']['alpha']:.2f}")
    altci = {}
    with bars_per_year(52.0):
        for Ld in BOOT_L_ALT_DAYS:
            L = max(1, int(round(Ld / 7.0)))
            sl, shh, pl, ph = X.block_bootstrap(ag, L)
            altci[f"{Ld}d"] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph])
    log("  alt block lengths: " + "  ".join(
        f"{k}: Sh[{v['sharpe_ci'][0]:+.2f},{v['sharpe_ci'][1]:+.2f}] "
        f"PF[{v['pf_ci'][0]:.2f},{v['pf_ci'][1]:.2f}]" for k, v in altci.items()))

    fan = {}
    for sc in X.COST_SCENARIOS:
        _, _, _, o2, _ = arm(og, sc, f"   GATE {sc:12s}", K=K_PRIMARY)
        fan[sc] = dict(sharpe=o2["sharpe"], sharpe_ci=o2["sharpe_ci"], pf=o2["pf"],
                       pf_ci=o2["pf_ci"], gate_pass=o2["gate_pass"],
                       ann_return=o2["ann_return"], gradeable=sc not in X.NON_GRADEABLE)

    variants = {}
    _, _, _, v_lo, _ = arm(og, GATE_SCENARIO, "   GATE LONG-ONLY (low-vol spot basket)",
                           K=K_PRIMARY, short_on=False)
    _, _, _, v_so, _ = arm(og, GATE_SCENARIO, "   GATE SHORT-ONLY (high-vol perp basket)",
                           K=K_PRIMARY, long_on=False)
    variants["long_only"] = v_lo
    variants["short_only"] = v_so
    ou = cells[(F_PRIMARY, K_PRIMARY, "DV", "unrestricted")]
    _, _, _, v_un, _ = arm(ou, GATE_SCENARIO, "   GATE UNRESTRICTED short (DIAGNOSTIC, not "
                                              "tradeable)", K=K_PRIMARY)
    variants["unrestricted"] = v_un
    om = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                    "RVOL", "DV", "margin", "lag0", K=1, phase=0)
    _, _, _, v_mg, _ = arm(om, GATE_SCENARIO, "   GATE SPOT-SHORT at VIP-0 borrow (secondary "
                                              "construction)", K=K_PRIMARY)
    variants["spot_short_borrow"] = v_mg
    oe = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                    "RVOL", "EW", "perp", "lag0", K=1, phase=0)
    cells[(F_PRIMARY, 1, "EW", "perp")] = oe
    _, _, recs_e, v_ew, _ = arm(oe, GATE_SCENARIO, "   GATE EQUAL-weighted (secondary)",
                                K=K_PRIMARY)
    v_ew["fluke"] = fluke_check_L(recs_e, "EW", boot_L(1), quiet=True)
    variants["equal_weighted"] = v_ew
    o1 = run_sort_k(P, Wk, ch, E, HR1lag, perp_ok, Fk[1], borrow_rate, hs_by_year,
                    "RVOL", "DV", "perp", "lag1", K=1, phase=0)
    r1, _, _, v_s1, _ = arm(o1, GATE_SCENARIO, "   GATE SKIP-1-DAY (Mon open -> Mon open)",
                            K=K_PRIMARY)
    variants["skip_one_day"] = v_s1
    r1g, _ = X.net_series(o1, "ZERO_COST", charge_funding=False)
    r0g, _ = X.net_series(ou, "ZERO_COST", charge_funding=False)
    log(f"   gross mean weekly: lag0 {r0g.mean()*100:+.3f}%  skip-1-day {r1g.mean()*100:+.3f}% "
        f"-- a collapse here would mean bid-ask bounce / stale prices, not a risk premium")
    op = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                    "RVOLP", "DV", "perp", "lag0", K=1, phase=0)
    _, _, _, v_pk, _ = arm(op, GATE_SCENARIO, "   GATE PARKINSON high-low vol (bounce-robust "
                                              "twin of the characteristic)", K=K_PRIMARY)
    variants["parkinson"] = v_pk
    # ---- INHERITED-LOOK-AHEAD CHECK.  The reused perp_feasible() marks a coin shortable at
    # holding week h only if a perp existed for the WHOLE of week h -- at the Sunday decision
    # timestamp you know the perp exists TODAY, not that it will survive the week.  Re-grade
    # with a strictly causal filter (perp alive on the ranking week's last day) to bound it.
    perp_ok_causal = np.zeros_like(perp_ok)
    for j, s_ in enumerate(syms):
        if s_ not in perp_of:
            continue
        f_, l_, _ps = perp_of[s_]
        for h in range(1, W):
            d_ = 7 * h - 1                       # ranking week's last day = decision timestamp
            if f_ <= d_ <= l_:
                perp_ok_causal[h, j] = True
    n_diff = int((perp_ok_causal[1:] != perp_ok[1:]).sum())
    oc_ = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok_causal, Fk[1], borrow_rate, hs_by_year,
                     "RVOL", "DV", "perp", "lag0", K=1, phase=0)
    _, _, _, oc_o, _ = arm(oc_, GATE_SCENARIO,
                           "   GATE strictly-causal perp filter (alive at decision, may die "
                           "mid-week)", K=K_PRIMARY)
    log(f"     inherited-filter delta: {n_diff} symbol-weeks differ from the whole-week filter "
        f"({n_diff/max(perp_ok[1:].size,1)*100:.3f}% of the grid); mean short names "
        f"{oc_['n_short'].mean():.1f} vs {og['n_short'].mean():.1f}")
    variants["causal_perp_filter"] = dict(sharpe=oc_o["sharpe"], sharpe_ci=oc_o["sharpe_ci"],
                                          pf=oc_o["pf"], pf_ci=oc_o["pf_ci"],
                                          gate_pass=oc_o["gate_pass"],
                                          symbol_weeks_differing=n_diff)

    # ---- delisting-capture sensitivity.  The short leg is a PERP but the panel's terminal
    # return comes from the SPOT archive ending, so a "delisting" windfall on a short could be
    # a modelling artefact.  Re-grade with terminal returns neutralised, and with the
    # deliberately WRONG treatments, to bound how much of the headline they carry.
    dl_sens = {}
    for nm, fill in (("terminal set to 0 (delisting P&L NOT capturable)", 0.0),
                     ("terminal set to -100% (position cannot be exited at all)", -1.0)):
        HRd = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in HRk[1].items()}
        HRd["r"] = np.where(HRk[1]["terminal"], fill, HRk[1]["r"])
        od = run_sort_k(P, Wk, ch, E, HRd, perp_ok, Fk[1], borrow_rate, hs_by_year,
                        "RVOL", "DV", "perp", "lag0", K=1, phase=0)
        _, _, _, od_o, _ = arm(od, GATE_SCENARIO, f"   GATE {nm}", K=K_PRIMARY)
        dl_sens[nm] = dict(sharpe=od_o["sharpe"], sharpe_ci=od_o["sharpe_ci"],
                           pf=od_o["pf"], pf_ci=od_o["pf_ci"], gate_pass=od_o["gate_pass"],
                           ann_return=od_o["ann_return"])
    dret_S = np.array(og["delist_ret_S"], float)
    dret_L = np.array(og["delist_ret_L"], float)
    log(f"     terminal returns actually realised: long leg n={dret_L.size} mean "
        f"{np.mean(dret_L)*100 if dret_L.size else float('nan'):+.1f}%; short leg "
        f"n={dret_S.size} mean {np.mean(dret_S)*100 if dret_S.size else float('nan'):+.1f}% "
        f"(a SHORT profits from a negative terminal return, so this is the windfall channel)")
    dl_sens["realised_terminal_returns"] = dict(
        n_long=int(dret_L.size), mean_long=float(np.mean(dret_L)) if dret_L.size else None,
        n_short=int(dret_S.size), mean_short=float(np.mean(dret_S)) if dret_S.size else None)
    variants["delisting_sensitivity"] = dl_sens

    # ---- concentration: which names actually carry the legs, and how big is the top weight
    hold_L, hold_S = {}, {}
    maxw_L, maxw_S = [], []
    for w in range(W - 2):
        e = np.flatnonzero(E[w] & np.isfinite(ch["RVOL"][w]))
        if e.size < X.MIN_CROSS_SECTION:
            continue
        dvw = np.full(N, np.nan)
        dvw[e] = X.winsorize(Wk["dv"][w, e])
        li, lw, si, sw = X.form_weights(X.winsorize(ch["RVOL"][w, e]), e, False, "DV", dvw)
        feas = perp_ok[w + 1, si]
        si2, sw2 = si[feas], sw[feas]
        if sw2.sum() > 0:
            sw2 = sw2 / sw2.sum()
        for j, wt_ in zip(li, lw):
            hold_L[syms[j]] = hold_L.get(syms[j], 0.0) + float(wt_)
        for j, wt_ in zip(si2, sw2):
            hold_S[syms[j]] = hold_S.get(syms[j], 0.0) + float(wt_)
        maxw_L.append(float(lw.max())); maxw_S.append(float(sw2.max()) if sw2.size else np.nan)
    tot_w = sum(hold_L.values())
    topL = sorted(hold_L.items(), key=lambda kv: -kv[1])[:10]
    topS = sorted(hold_S.items(), key=lambda kv: -kv[1])[:10]
    log("\n   [concentration] top LONG (low-RVOL) names by summed weight: " +
        ", ".join(f"{k} {v/tot_w*100:.1f}%" for k, v in topL))
    log("   [concentration] top SHORT (high-RVOL) names by summed weight: " +
        ", ".join(f"{k} {v/sum(hold_S.values())*100:.1f}%" for k, v in topS))
    log(f"   mean largest single weight: long {np.mean(maxw_L)*100:.1f}%, short "
        f"{np.nanmean(maxw_S)*100:.1f}%  (DV weighting with 1/99 winsorised dollar volume)")
    R["concentration"] = dict(top_long=[(k, v / tot_w) for k, v in topL],
                              top_short=[(k, v / sum(hold_S.values())) for k, v in topS],
                              mean_max_weight_long=float(np.mean(maxw_L)),
                              mean_max_weight_short=float(np.nanmean(maxw_S)))

    # ---- is this a CROSS-SECTIONAL premium, or a two-name bet?  The DV-weighted long leg is
    # dominated by BTC/ETH.  Re-grade with those two names removed from the universe entirely.
    E_nomega = E.copy()
    for s_ in ("BTCUSDT", "ETHUSDT"):
        E_nomega[:, syms.index(s_)] = False
    onm = run_sort_k(P, Wk, ch, E_nomega, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                     "RVOL", "DV", "perp", "lag0", K=1, phase=0)
    _, _, _, onm_o, _ = arm(onm, GATE_SCENARIO,
                            "   GATE with BTCUSDT+ETHUSDT REMOVED from the universe",
                            K=K_PRIMARY)
    rnm_g, _ = X.net_series(run_sort_k(P, Wk, ch, E_nomega, HRk[1], perp_ok, Fk[1],
                                       borrow_rate, hs_by_year, "RVOL", "DV", "unrestricted",
                                       "lag0", K=1, phase=0), "ZERO_COST", charge_funding=False)
    log(f"     gross mean weekly without BTC/ETH: {rnm_g.mean()*100:+.3f}% (with them: "
        f"{r0g.mean()*100:+.3f}%)")
    variants["no_btc_eth"] = dict(sharpe=onm_o["sharpe"], sharpe_ci=onm_o["sharpe_ci"],
                                  pf=onm_o["pf"], pf_ci=onm_o["pf_ci"],
                                  gate_pass=onm_o["gate_pass"],
                                  gross_mean_weekly=float(rnm_g.mean()))

    floors = {}
    for f in X.FLOORS:
        of = run_sort_k(P, Wk, ch, elig[f], HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                        "RVOL", "DV", "perp", "lag0", K=1, phase=0)
        rf, _, _, off, _ = arm(of, GATE_SCENARIO, f"   GATE floor USD {f/1e6:.0f}M/day",
                               K=K_PRIMARY)
        floors[f"{f/1e6:.0f}M"] = dict(sharpe=off["sharpe"], sharpe_ci=off["sharpe_ci"],
                                       pf=off["pf"], pf_ci=off["pf_ci"],
                                       gate_pass=off["gate_pass"], weeks=off["weeks"],
                                       mean_n_elig=float(of["n_elig"].mean()))
    R["gate_arm"] = dict(char="RVOL", formation_days=F_PRIMARY, holding_weeks=K_PRIMARY,
                         weighting=GATE_WEIGHTING, short_mode=GATE_SHORT_MODE,
                         scenario=GATE_SCENARIO, floor=GATE_FLOOR,
                         summary=outg, fluke=flg, alt_block_ci=altci, cost_fan=fan,
                         variants=variants, floors=floors, hill=hill,
                         gross_lag0=float(r0g.mean()), gross_skip1=float(r1g.mean()),
                         clears=bool(outg["gate_pass"] and flg["passed"]),
                         weekly_series=dict(
                             h=og["h"].tolist(),
                             entry_date=[str(P["dates"][7 * int(x)].date()) for x in og["h"]],
                             year=og["year"].tolist(), r_net=rg.tolist(),
                             rL_gross=og["rL"].tolist(), rS_basket_gross=og["rS"].tolist(),
                             fundS=og["fundS"].tolist(), costL=partsg["costL"].tolist(),
                             costS=partsg["costS"].tolist(), n_elig=og["n_elig"].tolist(),
                             n_long=og["n_long"].tolist(), n_short=og["n_short"].tolist()))

    # ============================================================ SPANNING (MANDATORY)
    log("\n" + "=" * 112)
    log("MANDATORY SPANNING TEST -- is the RVOL leg anything the ALREADY-REJECTED "
        "characteristics did not already give us?")
    log("=" * 112)
    prior_legs = {}
    for c in SPANNING_LEGS:
        oc = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                        c, "DV", "unrestricted", "lag0", K=1, phase=0)
        y, _ = X.net_series(oc, "ZERO_COST", charge_funding=False)
        assert np.array_equal(oc["h"], ou["h"]), f"{c}: holding weeks misaligned"
        prior_legs[c] = y
    cmkt = ou["cmkt"]
    yv = r0g                                          # RVOL28 L/S, gross, DV, unrestricted
    span = {}
    for nm, Xs in [("CMKT only", [("CMKT", cmkt)]),
                   ("CMKT+CSMB+CMOM", [("CMKT", cmkt), ("CSMB", prior_legs["PRC"]),
                                       ("CMOM", prior_legs["MOM1"])]),
                   ("all 7 prior legs + CMKT",
                    [("CMKT", cmkt)] + [(c, prior_legs[c]) for c in SPANNING_LEGS])]:
        names = [a for a, _ in Xs]
        m = X.nw_tstat(yv, np.column_stack([b for _, b in Xs]), lags=FM_LAGS)
        span[nm] = dict(alpha_weekly=float(m.params[0]), t_alpha=float(m.tvalues[0]),
                        betas={n: float(b) for n, b in zip(names, m.params[1:])},
                        t_betas={n: float(t) for n, t in zip(names, m.tvalues[1:])},
                        r2=float(m.rsquared), regressors=names)
        bs = "  ".join(f"b_{n}={b:+.2f}({t:+.1f})"
                       for n, b, t in zip(names, m.params[1:], m.tvalues[1:]))
        log(f"   RVOL28 gross L/S on [{nm:24s}]: alpha {m.params[0]*100:+6.3f}%/wk "
            f"(t {m.tvalues[0]:+5.2f})  R2 {m.rsquared:.3f}   {bs}")
    corr = {c: float(np.corrcoef(yv, prior_legs[c])[0, 1]) for c in SPANNING_LEGS}
    corr["CMKT"] = float(np.corrcoef(yv, cmkt)[0, 1])
    log("   correlation of the RVOL leg with each prior leg: " +
        "  ".join(f"{k} {v:+.2f}" for k, v in corr.items()))
    # net/tradeable spanning too
    rn_prior = {}
    for c in SPANNING_LEGS:
        oc = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                        c, "DV", "perp", "lag0", K=1, phase=0)
        rn_prior[c] = X.net_series(oc, "TYPICAL")[0]
    mnet = X.nw_tstat(rg, np.column_stack([cmkt] + [rn_prior[c] for c in SPANNING_LEGS]),
                      lags=FM_LAGS)
    log(f"   NET (TYPICAL, perp) RVOL leg on CMKT + the 7 net prior legs: alpha "
        f"{mnet.params[0]*100:+.3f}%/wk (t {mnet.tvalues[0]:+.2f})  R2 {mnet.rsquared:.3f}")
    span["net_all_prior"] = dict(alpha_weekly=float(mnet.params[0]),
                                 t_alpha=float(mnet.tvalues[0]), r2=float(mnet.rsquared))
    R["spanning"] = dict(regressions=span, correlations=corr)

    # ============================================================ NEGATIVE CONTROL + PLACEBO
    log("\n" + "=" * 112)
    log("NEGATIVE CONTROL AND LABEL-PERMUTATION PLACEBO")
    log("=" * 112)
    ctrl = {}
    for c in NEG_CTRL:
        oc = run_sort_k(P, Wk, ch, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                        c, "DV", "perp", "lag0", K=1, phase=0)
        _, _, _, occ, _ = arm(oc, GATE_SCENARIO, f"   CONTROL {c} (paper says NOT priced)",
                              K=1)
        ctrl[c] = dict(sharpe=occ["sharpe"], sharpe_ci=occ["sharpe_ci"], pf=occ["pf"],
                       pf_ci=occ["pf_ci"], gate_pass=occ["gate_pass"])
    ctrl_max = max(abs(v["sharpe"]) for v in ctrl.values())
    rngp = np.random.default_rng(SEED + 7)
    ph_sh, ph_pf, ph_gross = [], [], []
    for b in range(PLACEBO_DRAWS):
        chp = dict(ch)
        chp["RVOL"] = permute_char(ch["RVOL"], E, rngp)
        op_ = run_sort_k(P, Wk, chp, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                         "RVOL", "DV", "perp", "lag0", K=1, phase=0)
        rp, _ = X.net_series(op_, GATE_SCENARIO)
        with bars_per_year(52.0):
            s_, p_, _ = X.sharpe_pf(X.agg(X.records_from(op_, rp)))
        ph_sh.append(s_); ph_pf.append(p_)
        opu = run_sort_k(P, Wk, chp, E, HRk[1], perp_ok, Fk[1], borrow_rate, hs_by_year,
                         "RVOL", "DV", "unrestricted", "lag0", K=1, phase=0)
        ph_gross.append(float(X.net_series(opu, "ZERO_COST", charge_funding=False)[0].mean()))
    ph_sh = np.array(ph_sh); ph_pf = np.array(ph_pf); ph_gross = np.array(ph_gross)
    pct_sh = float((ph_sh < outg["sharpe"]).mean() * 100)
    pct_gr = float((ph_gross < r0g.mean()).mean() * 100)
    log(f"   placebo ({PLACEBO_DRAWS} draws, RVOL labels permuted across the eligible set each "
        f"week -- same breadth, same costs, same funding):")
    log(f"     net gate Sharpe : actual {outg['sharpe']:+.3f}; null mean {ph_sh.mean():+.3f} "
        f"5th/95th [{np.percentile(ph_sh,5):+.3f},{np.percentile(ph_sh,95):+.3f}]; actual at "
        f"percentile {pct_sh:.0f}")
    log(f"     gross mean/week : actual {r0g.mean()*100:+.3f}%; null mean "
        f"{ph_gross.mean()*100:+.3f}% 5th/95th [{np.percentile(ph_gross,5)*100:+.3f}%,"
        f"{np.percentile(ph_gross,95)*100:+.3f}%]; actual at percentile {pct_gr:.0f}")
    R["negative_control"] = dict(controls=ctrl, control_max_abs_sharpe=ctrl_max,
                                 placebo=dict(draws=PLACEBO_DRAWS,
                                              actual_sharpe=outg["sharpe"],
                                              null_sharpe_mean=float(ph_sh.mean()),
                                              null_sharpe_p5=float(np.percentile(ph_sh, 5)),
                                              null_sharpe_p95=float(np.percentile(ph_sh, 95)),
                                              actual_percentile=pct_sh,
                                              actual_gross=float(r0g.mean()),
                                              null_gross_mean=float(ph_gross.mean()),
                                              null_gross_p5=float(np.percentile(ph_gross, 5)),
                                              null_gross_p95=float(np.percentile(ph_gross, 95)),
                                              actual_gross_percentile=pct_gr))

    # ============================================================ [G] cherry-picked window
    log("\n" + "=" * 112)
    log("[BUG-CLASS G] cherry-picked window: rebalance-phase sweep (K>1), sub-period splits, "
        "and the two papers' own windows")
    log("=" * 112)
    phases = {}
    for K in (2, 4):
        ps = []
        for p in range(K):
            op_ = run_sort_k(P, Wk, ch, E, HRk[K], perp_ok, Fk[K], borrow_rate, hs_by_year,
                             "RVOL", "DV", "perp", "lag0", K=K, phase=p)
            _, _, _, oo, _ = arm(op_, GATE_SCENARIO, "", K=K, quiet=True)
            ps.append(dict(phase=p, periods=oo["weeks"], sharpe=oo["sharpe"], pf=oo["pf"],
                           gate_pass=oo["gate_pass"]))
            log(f"   K={K} phase {p}: {oo['weeks']:3d} periods  Sharpe {oo['sharpe']:+.3f}  "
                f"PF {oo['pf']:.3f}  gate4={'PASS' if oo['gate_pass'] else 'FAIL'}")
        phases[K] = ps
    # sub-period splits, incl. each paper's own window
    dates_h = pd.DatetimeIndex([P["dates"][7 * int(x)] for x in og["h"]])
    cut = pd.Timestamp("2019-11-01", tz="UTC")
    splits = {"Burggraf-Rudolf window (..2019-11-01)": np.asarray(dates_h < cut),
              "post-2019-11-01 (Pyo-Jang 'later period')": np.asarray(dates_h >= cut),
              "first half of the local sample": np.arange(len(dates_h)) < len(dates_h) // 2,
              "second half of the local sample": np.arange(len(dates_h)) >= len(dates_h) // 2}
    subp = {}
    with bars_per_year(52.0):
        for nm, msk in splits.items():
            idx = np.flatnonzero(msk)
            if idx.size < 20:
                subp[nm] = dict(n=int(idx.size), note="too few periods to grade")
                log(f"   {nm:45s}: only {idx.size} periods -- not gradeable")
                continue
            s_, p_, an = X.sharpe_pf(ag, idx)
            sl, shh, pl, ph = X.block_bootstrap(ag, boot_L(1), idx=idx)
            subp[nm] = dict(n=int(idx.size), sharpe=s_, sharpe_ci=[sl, shh], pf=p_,
                            pf_ci=[pl, ph], ann_return=an,
                            gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0
                                           and pl > 1.0))
            log(f"   {nm:45s}: {idx.size:3d} wks  Sharpe {s_:+.3f} CI[{sl:+.3f},{shh:+.3f}]  "
                f"PF {p_:.3f} CI[{pl:.3f},{ph:.3f}]  "
                f"gate4={'PASS' if subp[nm]['gate_pass'] else 'FAIL'}")
    R["_bug_G"] = dict(phase_sweep=phases, subperiods=subp)

    # ============================================================ VERDICT
    log("\n" + "=" * 112)
    log("VERDICT")
    log("=" * 112)
    s = outg
    clears = bool(s["gate_pass"] and flg["passed"])
    log(f"  GATE ARM  RVOL{F_PRIMARY} / K={K_PRIMARY}wk / DV / perp short / TYPICAL / USD 1M "
        f"floor / {s['weeks']} weeks {min(og['year'])}-{max(og['year'])}")
    log(f"    Sharpe {s['sharpe']:+.4f}  95% CI [{s['sharpe_ci'][0]:+.4f}, "
        f"{s['sharpe_ci'][1]:+.4f}]   -> gate4 Sharpe leg "
        f"{'PASS' if s['sharpe_ci'][0] > 0 else 'FAIL'}")
    log(f"    PF     {s['pf']:.4f}  95% CI [{s['pf_ci'][0]:.4f}, {s['pf_ci'][1]:.4f}]        "
        f"-> gate4 PF leg     {'PASS' if s['pf_ci'][0] > 1.0 else 'FAIL'}")
    log(f"    gate 4 (BOTH CIs exclude breakeven): {'PASS' if s['gate_pass'] else 'FAIL'}")
    log(f"    gate 5 (drop best year {flg['best_year']}):      "
        f"{'PASS' if flg['passed'] else 'FAIL'}")
    log(f"    CLEARS BAR: {clears}")
    log("  OOS by calendar year (net, gate arm): " +
        "  ".join(f"{y}:PF {v['pf']:.2f}/{v['weeks']}w" for y, v in s["by_year"].items()))
    pos_yrs = sum(1 for v in s["by_year"].values() if v["pnl"] > 0)
    log(f"    positive years {pos_yrs}/{len(s['by_year'])}")
    log(f"  secondary-arm family: {n_family_clear}/9 (F,K) cells clear both gates at the "
        f"nominal 5%; {n_family_bonf}/9 survive the Bonferroni 5%/9 family correction")
    log("  delisting-capture sensitivity: " + "; ".join(
        f"{k} -> Sharpe {v['sharpe']:+.3f} PF {v['pf']:.3f} "
        f"gate4={'PASS' if v['gate_pass'] else 'FAIL'}"
        for k, v in variants["delisting_sensitivity"].items()
        if k != "realised_terminal_returns"))
    log(f"  Fama-MacBeth validation arm: RVOL slope t_NW "
        f"{fm['primary']['RVOL']['t_nw']:+.2f} (multivariate), "
        f"{uni['t_nw']:+.2f} (univariate) -- the anomaly needs a NEGATIVE, significant slope")
    log(f"  spanning: alpha of the RVOL leg vs all 7 prior legs + CMKT = "
        f"{span['all 7 prior legs + CMKT']['alpha_weekly']*100:+.3f}%/wk "
        f"(t {span['all 7 prior legs + CMKT']['t_alpha']:+.2f}), R2 "
        f"{span['all 7 prior legs + CMKT']['r2']:.3f}")
    log(f"  weighting split (the decisive cross-sectional test): DV-weighted gross "
        f"{r0g.mean()*100:+.3f}%/wk (t {X.nw_tstat(r0g, lags=FM_LAGS).tvalues[0]:+.2f}) vs "
        f"EQUAL-weighted gross {gross['F28_K1_EW']['mean_per_period']*100:+.3f}%/wk "
        f"(t {gross['F28_K1_EW']['t_nw']:+.2f}); without BTC/ETH "
        f"{variants['no_btc_eth']['gross_mean_weekly']*100:+.3f}%/wk")
    log(f"  strictly-causal perp filter: Sharpe "
        f"{variants['causal_perp_filter']['sharpe']:+.3f} PF "
        f"{variants['causal_perp_filter']['pf']:.3f} "
        f"gate4={'PASS' if variants['causal_perp_filter']['gate_pass'] else 'FAIL'} "
        f"({variants['causal_perp_filter']['symbol_weeks_differing']} symbol-weeks differ)")
    log(f"  overlap: Spearman(RVOL, Amihud14) mean {ov['AMIHUD14']['mean']:+.3f}; "
        f"vs 1/dollar-volume {ov['INV_DV']['mean']:+.3f}; vs VOLSTD "
        f"{ov['VOLSTD']['mean']:+.3f}")
    log(f"  placebo: actual net Sharpe at percentile {pct_sh:.0f} of the permuted-label null")
    R["_verdict"] = dict(clears_bar=clears, char="RVOL", formation_days=F_PRIMARY,
                         holding_weeks=K_PRIMARY, weeks=s["weeks"],
                         sharpe=s["sharpe"], sharpe_ci=s["sharpe_ci"],
                         pf=s["pf"], pf_ci=s["pf_ci"], ann_return=s["ann_return"],
                         gate4=s["gate_pass"], gate5=flg["passed"], fluke=flg,
                         by_year=s["by_year"], positive_years=pos_yrs,
                         family_clearing=n_family_clear,
                         family_clearing_bonferroni=n_family_bonf,
                         delisting_sensitivity=variants["delisting_sensitivity"],
                         fm_t_multivariate=fm["primary"]["RVOL"]["t_nw"],
                         fm_t_univariate=uni["t_nw"],
                         spanning_alpha_t=span["all 7 prior legs + CMKT"]["t_alpha"],
                         placebo_percentile=pct_sh)
    R["_meta"] = dict(candidate="Cross-Sectional Low-Volatility Anomaly (long low-RVOL / "
                                "short high-RVOL)",
                      angle="Cross-sectional crypto factor strategies -- realized-volatility "
                            "/ low-risk characteristic sort",
                      run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                      preregistration=dict(formation_days=F_PRIMARY, holding_weeks=K_PRIMARY,
                                           F_arms=list(F_ARMS), K_arms=list(K_ARMS),
                                           weighting=GATE_WEIGHTING,
                                           short_mode=GATE_SHORT_MODE,
                                           scenario=GATE_SCENARIO, floor=GATE_FLOOR,
                                           floors=list(X.FLOORS),
                                           quantiles=X.N_QUANTILES, winsor=list(X.WINSOR),
                                           min_cross_section=X.MIN_CROSS_SECTION,
                                           min_prior_weeks=X.MIN_PRIOR_WEEKS,
                                           boot_B=X.BOOT_B, boot_L_days=BOOT_L_DAYS,
                                           seed=SEED, placebo_draws=PLACEBO_DRAWS),
                      deviations=[
                          "USD 1M/day trailing-28d median quote-volume liquidity floor "
                          "substitutes for a market-cap floor (no cap history without a paid "
                          "key) -- inherited unchanged from the sibling harness",
                          "dollar-volume weighting substitutes for market-cap value weighting",
                          "single-venue (Binance) prices, not a multi-venue composite; "
                          "USDT-quoted",
                          "short leg uses spot holding returns as the perp return proxy with "
                          "REAL perp funding credited (one-week basis drift ignored)",
                          "Roll(1984) half-spread is a per-symbol-YEAR median",
                          "the 2026 paper's exact portfolio construction is not replicated "
                          "(full text not accessible); the rule is the survey's extraction"],
                      elapsed_s=round(time.time() - t0, 1))
    JSON_PATH.write_text(json.dumps(R, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"wrote {LOG_PATH}")
    log(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
