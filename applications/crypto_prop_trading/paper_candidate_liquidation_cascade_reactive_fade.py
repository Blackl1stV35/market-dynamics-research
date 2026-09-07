#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
REACTIVE LIQUIDATION-CASCADE FADE -- full-rigor empirical test
==============================================================

CANDIDATE
    "Reactive Liquidation-Cascade Fade (post-forced-flow liquidity-provision premium)"
    Angle: DeFi / perpetual liquidation-cascade timing -- the REACTIVE, explicitly
    NON-predictive variant.

SOURCE
    Ramon Marc Garcia Seuma, "Measuring the engine of a liquidation cascade: subcritical
    branching inside a first-order transition", arXiv:2608.03616 (submitted 2026-08-04).
    Abstract page FETCHED AND READ 2026-09-07 for this test (https://arxiv.org/abs/2608.03616):
      * seven major crypto-perpetual liquidation cascades, 2022-2025, incl. Oct 2025
      * branching ratio lambda-hat ~ 0.1-0.2 by three independent estimators: SUBCRITICAL
      * "88% of all post-onset forced selling landed within thirty minutes"
        (the candidate spec quotes 87.8%)
      * "63% of it was absorbed off-book by the venue's backstop" (spec: 62.6%)
      * HEADLINE IS NEGATIVE FOR PREDICTION: "both of its falsifiable predictions fail at
        simulated power >= 0.96, on proxied and on directly measured regressors alike" --
        no pre-cascade scalar (leverage stock, book fragility, or their product) grades
        eventual severity.
    Consequently ONLY the reactive, already-realised-drawdown variant is tested here.  Any
    early-warning framing is OFF THE TABLE and is pre-registered as such.  The paper proposes
    NO trading rule; the rule below is the candidate spec's own extraction of "supply
    liquidity after the forced flow is exhausted", and a null result falsifies that
    extraction, not the paper.

MECHANISM AS PUBLISHED
    Forced perpetual liquidations produce a short, self-limiting (subcritical) burst of
    price-insensitive selling that clears mostly within ~30 minutes.  A trader who supplies
    liquidity AFTER the forced flow is largely exhausted should earn the reversal premium.

EXTRACTED RULE (pre-registered; fixed before any result existed)
    Hourly perp panel, per symbol.  TRIGGER at the close of bar t when BOTH
      (i)  r_t = close_t / close_{t-1} - 1  <  Q_0.005( r_s : s < t )        [expanding window,
           STRICTLY-BEFORE-t bars only, minimum 2,000 bars of history]
      (ii) quote_volume_t > Q_0.99( qv_s : s < t )  AND  n_trades_t > Q_0.99( nt_s : s < t )
           -- the available corroboration that the move was FLOW-driven (forced-selling
           proxy), not a quiet drift.
    ENTRY at the OPEN of bar t+1 (never the triggering bar's own close).
    PRIMARY ARM = FADE: LONG the perp, fixed hold H = 4 hours, exit at the open of bar
    t+1+H (== close of bar t+H on a continuous kline series), no stops, no re-entry while a
    position is open (one position per symbol).  Equal-weight across symbols; ACCOUNT-level
    Sharpe over ALL calendar hours (flat hours contribute zero), active-hours Sharpe alongside.

    PRE-REGISTERED SECONDARY ARMS (one family, Bonferroni-controlled, K = 11):
      H in {1, 2, 8, 24} h fade                                              (4 arms)
      mirrored CONTINUATION (short, same triggers, H = 4)                    (1 arm)
      symmetric UPSIDE trigger (r_t > Q_0.995, same corroboration; fade = SHORT, H = 4)
                                                                             (1 arm)
      15-minute arm on the symbols with 15m bars, H in {30, 60, 120} min     (3 arms)
      1-minute MECHANISM arm on the crypto_lowcap symbols, H in {30, 60} min, additionally
        requiring the trigger bar's taker-flow imbalance (taker_buy/volume - 0.5) to sit in
        its own expanding-window bottom 1 %                                   (2 arms)
    NESTED CONTROL ARM (REQUIRED): the identical fade triggered on the return quantile ALONE
    (no volume / trade-count / taker corroboration).  The cascade-conditioned arm must BEAT
    this control; if it does not, the honest conclusion is "plain large-move fade", and
    nothing about cascades is being captured.
    Supplementary (outside the family, single symbol, diagnostic only): DOGEUSDT 5-minute.

WARM-UP AT OTHER RESOLUTIONS (decided before any result): the spec's 2,000-bar minimum is
    stated for the HOURLY panel (~83 calendar days).  The same CALENDAR warm-up is applied at
    each resolution: 8,000 bars at 15m, 24,000 at 5m, 120,000 at 1m.

REAL COSTS -- EVENT-CONDITIONAL SLIPPAGE (built fresh; this is the hard part)
    The existing harness charges a CONSTANT Roll (1984) half-spread measured on calm 1-minute
    bars.  That is invalid precisely at cascade bars: liquidity is worst exactly when this
    strategy trades (the source paper's central empirical point).  Pre-registered:
        ENTRY-side slippage = 1x / 3x / 10x the measured Roll half-spread for
        OPTIMISTIC / TYPICAL / PESSIMISTIC; EXIT-side (H bars later, calmer) = 1x / 1x / 2x;
        stacked on the VIP-0 USDT-M TAKER fee on both legs; REAL funding from the settlement
        history whenever a settlement falls inside the hold.
    Gate scenario = TYPICAL.  ZERO_COST is a diagnostic only (funding still charged).

DATA (all local; ONE gap-filling fetch, disclosed)
    data/crypto_perpbasis/<SYM>_perp_1h.csv     10 symbols x 48,912 gapless hourly bars,
                                                2021-01-01 .. 2026-07-31, with quote_volume
                                                and n_trades; <SYM>_funding.csv real funding.
    data/crypto_perpbasis/<SYM>_perp_15m.csv    BNB/DOGE/FIL/KNC/THETA, 195,648 gapless bars.
    data/crypto_perpbasis/DOGEUSDT_perp_5m.csv  586,945 gapless bars (supplementary).
    data/crypto_lowcap/<SYM>_1m.npz             7 symbols x 1,051,200 gapless 1m bars,
                                                2024-08-01 .. 2026-07-31; fields open_ms,
                                                close, volume, taker_buy -- NO open, NO
                                                quote_volume, NO n_trades (disclosed below).
    data/crypto_lowcap/<SYM>_funding.csv        LINK/NEAR/ARB/1000PEPE/XMR: FETCHED for this
                                                file on 2026-09-07 by fetch_lowcap_funding.py
                                                from Binance's public /fapi/v1/fundingRate
                                                (2,198 settlements each, 8h interval
                                                asserted).  BTC/ETH funding from perpbasis.

WHAT IS REUSED vs. BUILT FRESH (explicit, per the thread's disclosure rule)
    REUSED, copied with attribution from paper_candidate_abnormal_return_momentum.py
    (itself from paper_candidate_cointegration_pairs_rolling_refit.py):
        load_symbol() pattern, load_costs() (LTC proxied at the 75th percentile, disclosed),
        build_weeks() incl. its datetime64-unit guard, agg()/sharpe_pf()/block_bootstrap()/
        by_period()/summarise() (generalised: bars-per-year and CI level are now arguments;
        by_year -> by_period supports calendar quarters for the 2-year 1m panel),
        build_records() incl. its year-of-first-real-bar fix, the FEE_SOURCES block,
        pnl_from_events() incl. its funding-settlement timing convention (settlement on the
        entry instant NOT charged, bars e+1..x charged; this project already caught and fixed
        an off-by-one here and it is NOT re-broken -- the C1 unit test below re-asserts it).
        DELIBERATE CHANGE to pnl_from_events: entry and exit costs are now SEPARATE arguments
        (the event-conditional slippage needs an asymmetric cost), plus an optional explicit
        entry-price override used ONLY by the low-fill trap diagnostic.
    REUSED from paper_candidate_orderbook_depth_imbalance.py: the DATA_LC npz loader pattern
        and taker_buy/volume - 0.5 as the signed trade-flow proxy.  There it was a DIRECTION
        signal (tested and REJECTED); here it is ONLY a cascade-STATE filter, never direction.
    REUSED AS DATA: applications/problem7_statarb_perpbasis/results/cost_model.json -- the
        measured Roll (1984) perp half-spreads (BTC 1.25 bp ... KNC 3.71 bp).
    REUSED AS METHOD from applications/problem7_statarb_perpbasis/cost_model.py:
        roll_halfspread() -- halfspread = sqrt(-cov(r_t, r_{t-1})) on 1m log returns, median
        over days, floored at half a tick -- re-implemented on the LOCAL 1m closes to measure
        half-spreads for LINK/NEAR/ARB/1000PEPE/XMR, which have none.  Calibrated by running
        the same estimator on BTC/ETH 1m closes and comparing with the 2021-23 measurements.
    BUILT FRESH: the whole signal layer (expanding-window causal quantiles, the corroboration
        gate, event construction with the no-re-entry rule), the EVENT-CONDITIONAL slippage
        scenarios, EPISODE clustering across symbols (chain-link triggers within 24 h) with an
        episode-cluster bootstrap on top of the weekly block bootstrap, the ICC-based
        effective-N, the nested-control trigger-level comparison with a cluster-bootstrap CI
        on the difference, the Bonferroni family control, the random-trigger-hour placebo,
        the non-causal-threshold trap, the low-fill trap, and every other diagnostic.

ADVERSE IN-PROJECT PRIORS (pre-registered and disclosed, not discovered afterwards)
    * paper_candidate_abnormal_return_momentum.py tested large-move CONTINUATION on this same
      10-symbol panel and FAILED at every cost scenario (S1 TYPICAL Sharpe -0.294
      CI[-1.089,+0.443], PF 0.926; ZERO-COST Sharpe +0.093 CI[-0.660,+0.823]).  By rough
      symmetry the naive fade's gross prior is ~ -0.09 Sharpe BEFORE costs.  The cascade
      conditioning must earn its keep against the nested control or the candidate fails.
    * paper_candidate_orderbook_depth_imbalance.py tested a plain taker-flow DIRECTIONAL
      signal and rejected it.  Here taker flow is only a cascade-state filter.
    * paper_candidate_defi_liquidation_barrier_probability.py's Aave-barrier signal is a
      separate, already-rejected (predictive) mechanism and is NOT re-derived here.
    * applications/problem7_statarb_* explored crypto perp-basis / pairs stat-arb under a
      statistical-power framing (NO-GO / NOT RUN verdicts); a single-leg fade neither
      re-derives nor contradicts them.

RIGOR GATE (identical to the sibling FX project's; non-negotiable)
    1. strictly causal        2. full span, real costs, no cost-free headline
    3. OOS by calendar year (2021..2026) on the 1h/15m panels; by calendar QUARTER on the
       2-year 1m panel (stated, with the reason)
    4. 95 % CI on BOTH annualised Sharpe and profit factor from the weekly block bootstrap
       (L = 4 weeks) AND from the episode-cluster bootstrap; CONFIRMED-eligible only if
       PF CI low > 1.0 AND Sharpe CI low > 0 under BOTH
    5. fluke-window check: drop the single best calendar year (quarter for 1m), gate 4 again
    6. explicit bug-class checks, reported individually
    + MECHANISM requirement: the cascade arm must beat the nested control (cluster-bootstrap
      CI of the trigger-level outcome difference > 0 AND arm-level Sharpe higher).

ADDED AFTER THE FIRST RUN (disclosed; none of these alters the pre-registered gate arm)
    [K2] ICC/N_eff moved from 24h-episode clusters to same-trigger-bar clusters after the first
         run printed ICC 0.00 while same-hour cross-symbol trades were measured at corr 0.6.
    [D2] gate 4 on 2024-2026 alone and 2021-2023 alone (decay check).
    [N2] PESSIMISTIC costs + 1h latency (worst-case execution).
    [W]  gross P&L by hold hour.
    [X]  diagnosis of the vacuous 1m taker arm + a POST-HOC relaxed variant (diagnostic only).
"""

import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
DATA_LC = ROOT / "data" / "crypto_lowcap"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_liquidation_cascade_reactive_fade"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "liquidation_cascade_reactive_fade_log.txt"
JSON_PATH = RES / "liquidation_cascade_reactive_fade_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ======================= PRE-REGISTRATION (fixed before any result existed) =============
SYMBOLS_1H = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "DOGEUSDT", "XRPUSDT",
              "SOLUSDT", "FILUSDT", "KNCUSDT", "THETAUSDT", "LTCUSDT"]
SYMBOLS_15M = ["BNBUSDT", "DOGEUSDT", "FILUSDT", "KNCUSDT", "THETAUSDT"]
SYMBOLS_1M = ["BTCUSDT", "ETHUSDT", "LINKUSDT", "NEARUSDT", "ARBUSDT", "1000PEPEUSDT", "XMRUSDT"]
TICK_1M = {"BTCUSDT": 0.1, "ETHUSDT": 0.01, "LINKUSDT": 0.001, "NEARUSDT": 0.001,
           "ARBUSDT": 0.00001, "1000PEPEUSDT": 0.0000001, "XMRUSDT": 0.01}
# (tick sizes from https://fapi.binance.com/fapi/v1/exchangeInfo, fetched 2026-09-07)

Q_RET = 0.005            # 0.5th percentile of the bar return (downside trigger)
Q_RET_UP = 0.995         # symmetric upside trigger
Q_CORR = 0.99            # 99th percentile for quote volume AND trade count
Q_TAKER = 0.01           # bottom 1 % of taker-flow imbalance (1m mechanism arm only)
MIN_BARS = {"1h": 2000, "15m": 8000, "5m": 24000, "1m": 120000}   # same ~83-day warm-up
H_PRIMARY = 4
H_SECONDARY = [1, 2, 8, 24]
H_15M = [2, 4, 8]        # bars = 30 / 60 / 120 minutes
H_5M = [6, 12, 24]       # bars = 30 / 60 / 120 minutes (supplementary, single symbol)
H_1M = [30, 60]          # bars = 30 / 60 minutes
FAMILY_K = len(H_SECONDARY) + 1 + 1 + len(H_15M) + len(H_1M)      # = 11
ALPHA = 0.05
ALPHA_FAMILY = ALPHA / FAMILY_K

BOOT_B = 5000
BOOT_L_WEEKS = 4
BOOT_L_ALT = (2, 8)
SEED = 20260907
PLACEBO_REPS = 200
GATE_SCENARIO = "TYPICAL"
PRIMARY_ARM = "FADE_H4_cascade"
CONTROL_ARM = "FADE_H4_control_ret_only"

# sensitivity fans -- REPORTED, never used to pick a headline
Q_RET_FAN = [0.0025, 0.005, 0.01]
Q_CORR_FAN = [0.95, 0.99]

# episode linkage: two triggers (any symbols) closer than this are the same episode.
# 24 h at each resolution, and never shorter than the hold so episodes cannot share a bar.
LINK_HOURS = 24
LINK_ALT_HOURS = (72, 168)

# ------------------------------------------------------------------ cost model / fees
# REUSED (documentation block) from paper_candidate_abnormal_return_momentum.py; the FAQ
# source was re-fetched and re-read on 2026-09-07 for THIS file (see usdm_futures_vip0_source).
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/support/faq/detail/360033544231 FETCHED 2026-09-07 for "
        "this file: 'a Regular User's maker fee is 0.02% and a Regular User's taker fee is "
        "0.05%' for USDS-M Futures; 'Users will receive a 10% discount on standard trading "
        "fees when they use BNB to pay for trading fees ... for USDS-M Futures'. The fee table "
        "page https://www.binance.com/en/fee/futureFee was ALSO fetched 2026-09-07 and is "
        "login-gated ('No records found' / 'Log In') -- disclosed. Numbers agree with this "
        "repo's problem7_statarb_perpbasis/cost_model.py constants frozen 2026-08-06."),
    "bnb_discount": "10% on USDS-M futures fees (OPTIMISTIC scenario only)",
    "halfspread_source": (
        "applications/problem7_statarb_perpbasis/results/cost_model.json -- Roll (1984) "
        "effective half-spread per leg, measured on 1-minute klines from 14 days spanning "
        "2021-01..2023-03, floored at half a tick. Built 2026-08-06, reused as DATA (perp leg). "
        "LTCUSDT proxied at the 75th percentile of the nine measured (disclosed). For "
        "LINK/NEAR/ARB/1000PEPE/XMR (1m arm) the SAME estimator is run on the local 1m closes."),
    "event_conditional_slippage": (
        "PRE-REGISTERED: entry-side slippage = 1x / 3x / 10x the Roll half-spread for "
        "OPTIMISTIC / TYPICAL / PESSIMISTIC (liquidity is worst exactly when the fade enters); "
        "exit-side = 1x / 1x / 2x (H bars later, calmer). Constant-Roll (the old harness) is "
        "therefore the OPTIMISTIC case here, not the typical one."),
    "funding_source": (
        "data/crypto_perpbasis/<SYM>_funding.csv (10 symbols) and data/crypto_lowcap/"
        "<SYM>_funding.csv (5 symbols fetched 2026-09-07 by fetch_lowcap_funding.py) -- real "
        "Binance settlement history, 8h interval asserted per symbol. Charged bar-by-bar, "
        "never modelled."),
}
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
ASSUMED_GROSS_NOTIONAL_USDT = 100_000   # ~10k USDT per position; disclosed

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, m_entry=1.0, m_exit=1.0,
                        note="VIP-0 taker with 10% BNB discount; 1x Roll half-spread both legs "
                             "(= the old constant-Roll assumption)."),
    "TYPICAL":     dict(fee=FEE_PERP_TAKER, m_entry=3.0, m_exit=1.0,
                        note="VIP-0 taker 0.050%; 3x Roll half-spread on the cascade-bar entry, "
                             "1x on the calm exit. PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, m_entry=10.0, m_exit=2.0,
                        note="VIP-0 taker 0.050%; 10x Roll half-spread on entry, 2x on exit."),
    "ZERO_COST":   dict(fee=0.0, m_entry=0.0, m_exit=0.0,
                        note="DIAGNOSTIC ONLY, never a headline: zero transaction cost, REAL "
                             "funding still charged. Separates 'raw edge eaten by costs' from "
                             "'no raw edge'."),
}
NON_GRADEABLE = {"ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]

BPY = {"1h": 24 * 365, "15m": 4 * 24 * 365, "5m": 12 * 24 * 365, "1m": 60 * 24 * 365}
BAR_MS = {"1h": 3_600_000, "15m": 900_000, "5m": 300_000, "1m": 60_000}
HOUR_MS = 3_600_000


# --------------------------------------------------------------------------- data
def _map_funding(ts, bar_ms, fpath):
    """Real settlements floored to the bar grid and summed per bar (REUSED pattern)."""
    f = pd.read_csv(fpath)
    ft = (f["funding_time_ms"].to_numpy(np.int64) // bar_ms) * bar_ms
    fr = f["funding_rate"].to_numpy(np.float64)
    arr = np.zeros(ts.size)
    pos = pd.Index(ts).get_indexer(ft)
    ok = pos >= 0
    np.add.at(arr, pos[ok], fr[ok])
    return arr, int(ok.sum()), int(ft.size)


def load_symbol_csv(sym: str, res: str) -> dict:
    """1h / 15m / 5m perp klines with quote_volume and n_trades + real funding on the grid."""
    df = pd.read_csv(DATA / f"{sym}_perp_{res}.csv")
    ts = df["open_time_ms"].to_numpy(np.int64)
    d = dict(sym=sym, res=res, ts=ts, n=ts.size,
             open=df["open"].to_numpy(np.float64), high=df["high"].to_numpy(np.float64),
             low=df["low"].to_numpy(np.float64), close=df["close"].to_numpy(np.float64),
             qv=df["quote_volume"].to_numpy(np.float64),
             nt=df["n_trades"].to_numpy(np.float64))
    d["funding"], d["funding_n"], d["funding_total"] = _map_funding(ts, BAR_MS[res],
                                                                    DATA / f"{sym}_funding.csv")
    assert np.all(np.isfinite(d["close"])) and np.all(d["close"] > 0), f"{sym} {res}: bad close"
    return d


def load_symbol_1m(sym: str) -> dict:
    """crypto_lowcap 1m npz.  NO open field: open[t] := close[t-1] (the last price observable
    at the decision instant; on a continuous kline series open[t] == close[t-1] on ~45 % of
    bars and differs by well under 1 bp on the liquid names -- measured in the abnormal-return
    file's [N] check).  DISCLOSED; the extra-latency arm brackets it."""
    z = np.load(DATA_LC / f"{sym}_1m.npz")
    ts = z["open_ms"].astype(np.int64)
    cl = z["close"].astype(np.float64)
    vol = z["volume"].astype(np.float64)
    tb = z["taker_buy"].astype(np.float64)
    op = np.empty_like(cl)
    op[0] = cl[0]
    op[1:] = cl[:-1]
    with np.errstate(invalid="ignore", divide="ignore"):
        imb = np.where(vol > 0, tb / vol - 0.5, np.nan)
    fpath = (DATA / f"{sym}_funding.csv") if sym in ("BTCUSDT", "ETHUSDT") \
        else (DATA_LC / f"{sym}_funding.csv")
    d = dict(sym=sym, res="1m", ts=ts, n=ts.size, open=op, close=cl, qv=vol, nt=None, imb=imb)
    d["funding"], d["funding_n"], d["funding_total"] = _map_funding(ts, BAR_MS["1m"], fpath)
    d["funding_src"] = str(fpath.relative_to(ROOT))
    assert np.all(np.isfinite(cl)) and np.all(cl > 0), f"{sym} 1m: bad close"
    return d


def load_costs() -> dict:
    """REUSED from paper_candidate_abnormal_return_momentum.py (LTC proxy disclosed)."""
    j = json.loads(COST_JSON.read_text())
    per = j["per_symbol"]
    out = {s: float(per[s]["hs_perp_used"]) for s in SYMBOLS_1H if s in per}
    proxy = float(np.percentile(list(out.values()), 75))
    for s in SYMBOLS_1H:
        out.setdefault(s, proxy)
    return out


def roll_halfspread_local(close: np.ndarray, ts: np.ndarray, tick: float):
    """REUSED AS METHOD from problem7_statarb_perpbasis/cost_model.py::roll_halfspread:
    per UTC day, r = diff(log close); hs = sqrt(-cov(r_t, r_{t-1})) when the autocovariance
    is negative; median over days; floored at half a tick over the median price."""
    day = ts // 86_400_000
    vals = []
    starts = np.flatnonzero(np.r_[True, np.diff(day) != 0])
    ends = np.r_[starts[1:], day.size]
    for a, b in zip(starts, ends):
        cl = close[a:b]
        if cl.size < 100:
            continue
        r = np.diff(np.log(cl))
        m = r.mean()
        cv = float(np.mean((r[1:] - m) * (r[:-1] - m)))
        if cv < 0:
            vals.append(np.sqrt(-cv))
    hs = float(np.median(vals)) if vals else float("nan")
    floor = 0.5 * tick / float(np.median(close))
    return max(hs, floor), len(vals), float(len(vals)) / max(1, starts.size)


def build_weeks(ts: np.ndarray):
    """REUSED VERBATIM (incl. the datetime64-unit guard)."""
    idx = pd.to_datetime(ts, unit="ms", utc=True)
    monday = (idx.normalize() - pd.to_timedelta(idx.weekday, unit="D"))
    wk_ms = monday.tz_convert("UTC").tz_localize(None).astype("datetime64[ms]").astype("int64")
    chk = pd.to_datetime(np.asarray(wk_ms)[:1], unit="ms", utc=True)
    assert 2000 <= int(chk.year[0]) <= 2100, f"week timestamp unit is wrong: {chk}"
    uniq = np.unique(wk_ms)
    week_of_bar = pd.Index(uniq).get_indexer(wk_ms)
    return uniq, week_of_bar


def make_grid(ts: np.ndarray, res: str, period_mode: str) -> dict:
    weeks, wob = build_weeks(ts)
    idx = pd.to_datetime(ts, unit="ms", utc=True)
    yr = idx.year.to_numpy()
    qtr = ((idx.month.to_numpy() - 1) // 3 + 1)
    per_of_bar = yr if period_mode == "year" else yr * 10 + qtr
    return dict(res=res, ts=ts, N=ts.size, bar_ms=BAR_MS[res], bpy=BPY[res],
                weeks=weeks, week_of_bar=wob, period_mode=period_mode,
                period_of_bar=per_of_bar, link_bars=LINK_HOURS * HOUR_MS // BAR_MS[res],
                min_bars=MIN_BARS[res])


def fmt_period(p, mode):
    return str(int(p)) if mode == "year" else f"{int(p)//10}Q{int(p)%10}"


# --------------------------------------------------------------------------- signal
def expanding_q(x: np.ndarray, q: float, min_periods: int) -> np.ndarray:
    """Quantile q of x[0..t-1] (STRICTLY before t), NaN until min_periods bars exist.
    BUG-CLASS [A]: the .shift(1) is what excludes bar t itself; asserted in main()."""
    return pd.Series(x).expanding(min_periods=min_periods).quantile(q).shift(1).to_numpy()


def bar_returns(close: np.ndarray) -> np.ndarray:
    r = np.full(close.size, np.nan)
    r[1:] = close[1:] / close[:-1] - 1.0
    return r


def build_thresholds(d: dict, min_bars: int, q_ret=Q_RET, q_corr=Q_CORR):
    r = bar_returns(d["close"])
    thr = dict(r=r,
               r_dn=expanding_q(r, q_ret, min_bars),
               r_up=expanding_q(r, 1.0 - q_ret, min_bars),
               qv=expanding_q(d["qv"], q_corr, min_bars))
    thr["nt"] = expanding_q(d["nt"], q_corr, min_bars) if d.get("nt") is not None else None
    if d.get("imb") is not None:
        thr["imb"] = expanding_q(d["imb"], Q_TAKER, min_bars)
        # POST-HOC diagnostic threshold only (see [X] in main): 10th percentile
        thr["imb_relaxed"] = expanding_q(d["imb"], 0.10, min_bars)
    return thr


def triggers(d: dict, thr: dict, side: str = "down", corroborate: bool = True,
             taker: bool = False, taker_key: str = "imb") -> np.ndarray:
    """Boolean trigger array; a True at t means the signal is known at the CLOSE of bar t."""
    r = thr["r"]
    with np.errstate(invalid="ignore"):
        if side == "down":
            cond = r < thr["r_dn"]
        else:
            cond = r > thr["r_up"]
        if corroborate:
            cond &= d["qv"] > thr["qv"]
            if thr.get("nt") is not None:
                cond &= d["nt"] > thr["nt"]
        if taker:
            cond &= d["imb"] < thr[taker_key]
    cond &= np.isfinite(r) & np.isfinite(thr["r_dn"])
    return cond


def events_from_triggers(trig: np.ndarray, H: int, n: int, side: int, lag: int = 1):
    """entry = t+lag (open of that bar), exit = t+lag+H-1 (close of that bar == open of the
    next).  One position per symbol: a trigger while a position is open is skipped.
    BUG-CLASS [A3]/[B]: entry > trigger and hold == H bars, asserted per event in main()."""
    ev = []
    next_free = 0
    for t in np.flatnonzero(trig):
        e = int(t) + lag
        x = e + H - 1
        if x >= n:
            continue
        if e < next_free:
            continue
        ev.append(dict(entry=e, exit=x, side=side, trig=int(t)))
        next_free = x + 1
    return ev


# --------------------------------------------------------------------------- engine
def pnl_from_events(d, events, c_entry, c_exit, funding_sign=1.0, signs=None,
                    charge_entry_bar_funding=False, entry_price=None):
    """REUSED from paper_candidate_abnormal_return_momentum.py with TWO deliberate changes:
    (1) separate entry / exit costs (event-conditional slippage), (2) optional explicit
    entry-price override (used only by the low-fill trap diagnostic).
    Per-bar returns, fractions of notional:
        bar e (entry) : side * (close_e / open_e - 1)          - c_entry
        bar t in (e,x]: side * (close_t / close_{t-1} - 1)
        bar x (exit)  : ...                                    - c_exit
    FUNDING (BUG-CLASS [C]): a LONG PAYS when funding_rate > 0 -> contribution is
        -side * rate at every settlement in bars e+1 .. x (a settlement on the entry instant
        is not charged; the position did not exist an instant before it)."""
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
        p0 = open_[e] if entry_price is None else float(entry_price[j])
        seg = np.empty(m)
        seg[0] = close[e] / p0 - 1.0
        if m > 1:
            seg[1:] = close[e + 1:x + 1] / close[e:x] - 1.0
        seg *= side
        fseg = np.zeros(m)
        lo = 0 if charge_entry_bar_funding else 1
        if m > lo:
            fseg[lo:] = -side * funding_sign * fund[e + lo:x + 1]
        tot = seg + fseg
        tot[0] -= c_entry
        tot[-1] -= c_exit
        r[e:x + 1] += tot
        nets[j] = float(tot.sum())
        nets_geo[j] = float(side * (close[x] / p0 - 1.0) - c_entry - c_exit + fseg.sum())
        fund_pnl += float(fseg.sum())
    return r, nets, fund_pnl, nets_geo


def leg_costs(scenario: str, hs: float):
    sc = COST_SCENARIOS[scenario]
    return sc["fee"] + sc["m_entry"] * hs, sc["fee"] + sc["m_exit"] * hs


# --------------------------------------------------------------------------- statistics
def agg(recs):
    """REUSED (record shape unchanged; `period` replaces `year`)."""
    n = np.array([r["n"] for r in recs], float)
    s = np.array([r["sum"] for r in recs], float)
    q = np.array([r["sumsq"] for r in recs], float)
    pos = np.array([sum(t["net"] for t in r["trades"] if t["net"] > 0) for r in recs], float)
    neg = np.array([-sum(t["net"] for t in r["trades"] if t["net"] < 0) for r in recs], float)
    ntr = np.array([len(r["trades"]) for r in recs], float)
    nwin = np.array([sum(1 for t in r["trades"] if t["net"] > 0) for r in recs], float)
    per = np.array([r["period"] for r in recs], np.int64)
    return dict(n=n, s=s, q=q, pos=pos, neg=neg, ntr=ntr, nwin=nwin, yr=per)


def sharpe_pf(a, bpy, idx=None):
    n, s, q = (a["n"], a["s"], a["q"]) if idx is None else (a["n"][idx], a["s"][idx], a["q"][idx])
    p, g = (a["pos"], a["neg"]) if idx is None else (a["pos"][idx], a["neg"][idx])
    N = n.sum()
    if N <= 1:
        return np.nan, np.nan, np.nan
    m = s.sum() / N
    v = q.sum() / N - m * m
    sh = m / np.sqrt(v) * np.sqrt(bpy) if v > 0 else np.nan
    P, G = p.sum(), g.sum()
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return float(sh), float(pf), float(m * bpy)


def block_bootstrap(a, L, bpy, B=BOOT_B, seed=SEED, idx=None, alpha=ALPHA):
    """REUSED; `alpha` added for the Bonferroni family CIs."""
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
        sh = m / np.sqrt(v) * np.sqrt(bpy)
        pf = p.sum(1) / g.sum(1)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    lo, hi = 100 * alpha / 2, 100 * (1 - alpha / 2)
    return (float(np.percentile(sh, lo)), float(np.percentile(sh, hi)),
            float(np.percentile(pf, lo)), float(np.percentile(pf, hi)))


def by_period(a, bpy, mode):
    out = {}
    for y in sorted(set(a["yr"].tolist())):
        i = np.flatnonzero(a["yr"] == y)
        sh, pf, ann = sharpe_pf(a, bpy, i)
        ntr = int(a["ntr"][i].sum())
        out[fmt_period(y, mode)] = dict(
            weeks=int(i.size), bars=int(a["n"][i].sum()), trades=ntr, pnl=float(a["s"][i].sum()),
            sharpe=sh, pf=pf, ann_return=ann,
            win_rate=(float(a["nwin"][i].sum()) / ntr if ntr else float("nan")))
    return out


def build_records(r_port, trades, grid):
    """REUSED incl. the year-of-first-real-bar fix; trades bucketed by EXIT week."""
    W = grid["weeks"].size
    wob = grid["week_of_bar"]
    n_bars = np.bincount(wob, minlength=W).astype(float)
    s = np.bincount(wob, weights=r_port, minlength=W)
    q = np.bincount(wob, weights=r_port ** 2, minlength=W)
    buckets = [[] for _ in range(W)]
    for t in trades:
        buckets[wob[t["exit"]]].append({"net": float(t["net"])})
    # first REAL bar of each week (vectorised: week_of_bar is non-decreasing in time)
    first_bar = np.full(W, -1, np.int64)
    uniq_w, first_idx = np.unique(wob, return_index=True)
    first_bar[uniq_w] = first_idx
    assert (first_bar >= 0).all(), "a week bucket has no bars"
    per = grid["period_of_bar"][first_bar]
    return [dict(n=float(n_bars[w]), sum=float(s[w]), sumsq=float(q[w]), trades=buckets[w],
                 wk_ms=int(grid["weeks"][w]), period=int(per[w])) for w in range(W)]


def run_arm(sym_data, costs, ev_by_sym, scenario, grid, funding_sign=1.0, signs_by_sym=None,
            charge_entry_bar_funding=False, syms=None, net_mode="arith", entry_price_by_sym=None):
    syms = list(ev_by_sym) if syms is None else syms
    w = 1.0 / len(syms)
    N = grid["N"]
    r_port = np.zeros(N)
    active = np.zeros(N, bool)
    trades = []
    per_sym = {}
    fund_total = 0.0
    for s in syms:
        d = sym_data[s]
        ce, cx = leg_costs(scenario, costs[s])
        sg = None if signs_by_sym is None else signs_by_sym[s]
        ep = None if entry_price_by_sym is None else entry_price_by_sym[s]
        r, nets, fp, nets_g = pnl_from_events(d, ev_by_sym[s], ce, cx, funding_sign=funding_sign,
                                              signs=sg, charge_entry_bar_funding=charge_entry_bar_funding,
                                              entry_price=ep)
        if net_mode == "geom":
            nets = nets_g
        r_port += w * r
        fund_total += w * fp
        for evt, net in zip(ev_by_sym[s], nets):
            trades.append(dict(sym=s, entry=evt["entry"], exit=evt["exit"], trig=evt["trig"],
                               net=float(net), wnet=float(w * net)))
            active[evt["entry"]:evt["exit"] + 1] = True
        per_sym[s] = dict(trades=len(nets), net_sum=float(nets.sum()),
                          win_rate=(float((nets > 0).sum()) / nets.size) if nets.size else float("nan"),
                          mean_net_bp=float(nets.mean() * 1e4) if nets.size else float("nan"),
                          median_net_bp=float(np.median(nets) * 1e4) if nets.size else float("nan"))
    recs = build_records(r_port, trades, grid)
    return recs, dict(per_symbol=per_sym, funding_pnl=fund_total, active_frac=float(active.mean()),
                      r_port=r_port, active=active, trades=trades)


def active_only_sharpe(r_port, active, bpy):
    x = r_port[active]
    if x.size < 2 or x.std() == 0:
        return float("nan")
    return float(x.mean() / x.std() * np.sqrt(bpy))


# --------------------------------------------------------------------------- episodes
def assign_episodes(trades, link_bars):
    """Chain-link triggers ACROSS symbols: consecutive triggers (sorted by trigger bar)
    closer than link_bars belong to the same episode.  Returns episode id per trade (in the
    order of `trades`) and the number of episodes."""
    if not trades:
        return np.zeros(0, np.int64), 0
    trig = np.array([t["trig"] for t in trades])
    order = np.argsort(trig, kind="stable")
    ep = np.zeros(trig.size, np.int64)
    cur, last = 0, trig[order[0]]
    for k in order:
        if trig[k] - last > link_bars:
            cur += 1
        ep[k] = cur
        last = max(last, trig[k])
    return ep, cur + 1


def episode_bootstrap(meta, ep, N_total, bpy, keep=None, B=BOOT_B, seed=SEED + 1, alpha=ALPHA):
    """Cluster bootstrap with EPISODES as the resampling unit.  Each episode owns the hours its
    trades occupy (episodes cannot share a bar because link_bars >= H, asserted); the flat
    hours are fixed at N_total - sum(hours in episodes).  Sharpe/PF are the same aggregate
    formulas as the block bootstrap, so the two CIs are directly comparable."""
    trades = meta["trades"]
    r_port = meta["r_port"]
    if ep.size == 0:
        return (np.nan,) * 4
    nE = int(ep.max()) + 1
    S = np.zeros(nE)
    Q = np.zeros(nE)
    P = np.zeros(nE)
    G = np.zeros(nE)
    seen = np.zeros(r_port.size, bool)
    for t, e in zip(trades, ep):
        if keep is not None and not keep[e]:
            continue
        a, b = t["entry"], t["exit"] + 1
        if not seen[a:b].all():
            newmask = ~seen[a:b]
            S[e] += r_port[a:b][newmask].sum()
            Q[e] += (r_port[a:b][newmask] ** 2).sum()
            seen[a:b] = True
        if t["net"] > 0:
            P[e] += t["net"]
        else:
            G[e] -= t["net"]
    keep_ids = np.arange(nE) if keep is None else np.flatnonzero(keep)
    if keep_ids.size < 2:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    draw = rng.choice(keep_ids, size=(B, keep_ids.size), replace=True)
    s = S[draw].sum(1)
    q = Q[draw].sum(1)
    p = P[draw].sum(1)
    g = G[draw].sum(1)
    m = s / N_total
    v = q / N_total - m * m
    with np.errstate(invalid="ignore", divide="ignore"):
        sh = m / np.sqrt(v) * np.sqrt(bpy)
        pf = p / g
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    lo, hi = 100 * alpha / 2, 100 * (1 - alpha / 2)
    return (float(np.percentile(sh, lo)), float(np.percentile(sh, hi)),
            float(np.percentile(pf, lo)), float(np.percentile(pf, hi)))


def icc_neff(nets, ep):
    """One-way ANOVA intra-class correlation of trade nets within episodes and the design-
    effect effective N = n / (1 + (m_bar - 1) * ICC)."""
    n = nets.size
    if n < 3:
        return float("nan"), float("nan")
    ids, inv, cnt = np.unique(ep, return_inverse=True, return_counts=True)
    k = ids.size
    if k < 2 or k == n:
        return (0.0, float(n)) if k == n else (float("nan"), float("nan"))
    gm = nets.mean()
    means = np.bincount(inv, weights=nets) / cnt
    ssb = float((cnt * (means - gm) ** 2).sum())
    ssw = float(((nets - means[inv]) ** 2).sum())
    msb = ssb / (k - 1)
    msw = ssw / (n - k)
    n0 = (n - (cnt ** 2).sum() / n) / (k - 1)
    icc = (msb - msw) / (msb + (n0 - 1) * msw) if (msb + (n0 - 1) * msw) > 0 else 0.0
    icc = float(min(max(icc, 0.0), 1.0))
    mbar = n / k
    return icc, float(n / (1 + (mbar - 1) * icc))


# --------------------------------------------------------------------------- reporting
def summarise(recs, meta, grid, label, L=BOOT_L_WEEKS, alpha=ALPHA, quiet=False, extra=None):
    a = agg(recs)
    bpy = grid["bpy"]
    sh, pf, ann = sharpe_pf(a, bpy)
    sl, shh, pl, ph = block_bootstrap(a, L, bpy, alpha=alpha)
    ep, nE = assign_episodes(meta["trades"], grid["link_bars"])
    esl, esh, epl, eph = episode_bootstrap(meta, ep, grid["N"], bpy, alpha=alpha)
    ntr = int(a["ntr"].sum())
    nets = np.array([t["net"] for t in meta["trades"]])
    # [K2] ICC / design-effect N_eff on SAME-TRIGGER-BAR clusters (link 0).  The first version
    # computed the ICC on 24h episodes and got ~0 because trades at DIFFERENT hours inside an
    # episode are nearly uncorrelated, which diluted the strong same-hour cross-symbol
    # correlation (measured pairwise at 0.6 on the primary arm).  The episode bootstrap never
    # depended on this number; only the reported N_eff did.
    ep_h, nH = assign_episodes(meta["trades"], 0)
    icc, neff = icc_neff(nets, ep_h) if ntr else (float("nan"), float("nan"))
    gate_block = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
    gate_ep = bool(np.isfinite(esl) and np.isfinite(epl) and esl > 0 and epl > 1.0)
    out = dict(label=label, weeks=int(a["n"].size), bars=int(a["n"].sum()), trades=ntr,
               episodes=int(nE), trigger_bars=int(nH), icc_same_bar=icc, n_eff=neff,
               win_rate=(float(a["nwin"].sum()) / ntr if ntr else float("nan")),
               total_pnl=float(a["s"].sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               sharpe_ci_episode=[esl, esh], pf_ci_episode=[epl, eph], ann_return=ann,
               ci_level=1 - alpha, by_period=by_period(a, bpy, grid["period_mode"]),
               active_frac=meta["active_frac"], funding_pnl=meta["funding_pnl"],
               active_only_sharpe=active_only_sharpe(meta["r_port"], meta["active"], bpy),
               mean_net_bp=float(nets.mean() * 1e4) if ntr else float("nan"),
               gate_pass_block=gate_block, gate_pass_episode=gate_ep,
               gate_pass=bool(gate_block and gate_ep))
    if extra:
        out.update(extra)
    if not quiet:
        log(f"  {label:38s} Sharpe {sh:+7.3f} blk[{sl:+.3f},{shh:+.3f}] ep[{esl:+.3f},{esh:+.3f}]  "
            f"PF {pf:6.3f} blk[{pl:.3f},{ph:.3f}] ep[{epl:.3f},{eph:.3f}]  n={ntr:4d} "
            f"ep={nE:3d} hrs={nH:3d} Neff={neff:6.1f}  win {out['win_rate']*100:5.1f}%  "
            f"mean {out['mean_net_bp']:+7.1f}bp  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a, ep


def subsample_gate(a, meta, ep, grid, keep_periods, alpha=ALPHA):
    """Gate 4 (both bootstraps) on a subset of periods.  The episode bootstrap keeps only
    episodes whose triggers all lie in kept periods and fixes the flat-bar count to the bars
    of the kept periods."""
    bpy = grid["bpy"]
    keep_periods = set(int(p) for p in keep_periods)
    keep_w = np.flatnonzero(np.isin(a["yr"], list(keep_periods)))
    sh, pf, ann = sharpe_pf(a, bpy, keep_w)
    sl, shh, pl, ph = block_bootstrap(a, BOOT_L_WEEKS, bpy, idx=keep_w, alpha=alpha)
    trig_per = np.array([grid["period_of_bar"][t["trig"]] for t in meta["trades"]])
    nE = int(ep.max()) + 1 if ep.size else 0
    keep_ep = np.array([bool(np.all(np.isin(trig_per[ep == e], list(keep_periods)))) for e in range(nE)], bool)
    N_keep = int(np.isin(grid["period_of_bar"], list(keep_periods)).sum())
    esl, esh, epl, eph = episode_bootstrap(meta, ep, N_keep, bpy, keep=keep_ep, alpha=alpha)
    okb = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
    oke = bool(np.isfinite(esl) and np.isfinite(epl) and esl > 0 and epl > 1.0)
    return dict(sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
                sharpe_ci_episode=[esl, esh], pf_ci_episode=[epl, eph], trades=int(a["ntr"][keep_w].sum()),
                gate_pass_block=okb, gate_pass_episode=oke, gate_pass=bool(okb and oke))


def window_check(a, meta, ep, grid, label, lo, hi):
    """[D2] gate 4 restricted to periods lo..hi (inclusive)."""
    pers = sorted(set(a["yr"].tolist()))
    keep = [p for p in pers if lo <= p <= hi]
    o = subsample_gate(a, meta, ep, grid, keep)
    log(f"  {label:38s} periods {fmt_period(lo, grid['period_mode'])}..{fmt_period(hi, grid['period_mode'])} "
        f"-> Sharpe {o['sharpe']:+.3f} blk[{o['sharpe_ci'][0]:+.3f},{o['sharpe_ci'][1]:+.3f}] "
        f"ep[{o['sharpe_ci_episode'][0]:+.3f},{o['sharpe_ci_episode'][1]:+.3f}]  PF {o['pf']:.3f} "
        f"blk[{o['pf_ci'][0]:.3f},{o['pf_ci'][1]:.3f}] ep[{o['pf_ci_episode'][0]:.3f},{o['pf_ci_episode'][1]:.3f}]  "
        f"trades {o['trades']}  gate={'PASS' if o['gate_pass'] else 'FAIL'}")
    return o


def fluke_check(a, meta, ep, grid, label, alpha=ALPHA):
    """Drop the single best period by total P&L (must have trades), re-run gate 4 with BOTH
    bootstraps.  The episode bootstrap keeps only episodes whose first trigger lies in a kept
    period and fixes the flat-hour count to the bars of the kept periods."""
    bpy = grid["bpy"]
    pers = sorted(set(a["yr"].tolist()))
    pnl_by = {y: float(a["s"][a["yr"] == y].sum()) for y in pers}
    tr_by = {y: int(a["ntr"][a["yr"] == y].sum()) for y in pers}
    cand = [y for y in pers if tr_by[y] > 0]
    if not cand:
        return dict(gate_pass=False, note="no period has trades")
    best = max(cand, key=lambda y: pnl_by[y])
    o = subsample_gate(a, meta, ep, grid, [y for y in pers if y != best], alpha=alpha)
    log(f"  {label:38s} best {fmt_period(best, grid['period_mode'])} (P&L {pnl_by[best]:+.5f}, "
        f"{tr_by[best]} trades) dropped -> Sharpe {o['sharpe']:+.3f} blk[{o['sharpe_ci'][0]:+.3f},"
        f"{o['sharpe_ci'][1]:+.3f}] ep[{o['sharpe_ci_episode'][0]:+.3f},{o['sharpe_ci_episode'][1]:+.3f}]  "
        f"PF {o['pf']:.3f} blk[{o['pf_ci'][0]:.3f},{o['pf_ci'][1]:.3f}] ep[{o['pf_ci_episode'][0]:.3f},"
        f"{o['pf_ci_episode'][1]:.3f}]  gate={'PASS' if o['gate_pass'] else 'FAIL'}")
    o.update(best_period=fmt_period(best, grid["period_mode"]), best_period_trades=tr_by[best],
             pnl_by_period={fmt_period(y, grid["period_mode"]): v for y, v in pnl_by.items()})
    return o


def period_table(o, grid, label):
    log(f"\n{label}:")
    log(f"  {'period':8s} {'weeks':>6s} {'trades':>7s} {'win%':>7s} {'PF':>8s} {'Sharpe':>9s} "
        f"{'annR%':>9s} {'P&L':>10s}")
    npos = 0
    for y, v in o["by_period"].items():
        log(f"  {y:8s} {v['weeks']:6d} {v['trades']:7d} {v['win_rate']*100:6.1f}% {v['pf']:8.3f} "
            f"{v['sharpe']:+9.3f} {v['ann_return']*100:+8.2f}% {v['pnl']:+10.5f}")
        npos += int(np.isfinite(v["pf"]) and v["pf"] > 1.0)
    log(f"  periods with PF > 1.0: {npos}/{len(o['by_period'])}")
    return f"{npos}/{len(o['by_period'])}"


# --------------------------------------------------------------------------- control
def trigger_level_outcomes(sym_data, costs, thr, trig_ret, trig_casc, H, grid, scenario):
    """For EVERY return-quantile trigger (the control's trigger set), the H-bar fade outcome
    net of `scenario` costs + real funding, labelled cascade / not.  Returns a pooled table.
    This is the clean nested comparison: the cascade set is a SUBSET of the control set at
    the trigger level (the no-re-entry rule would otherwise make the two traded sets differ)."""
    rows = []
    for s, d in sym_data.items():
        ce, cx = leg_costs(scenario, costs[s])
        idx = np.flatnonzero(trig_ret[s])
        idx = idx[idx + H < d["n"]]
        evs = [dict(entry=int(t) + 1, exit=int(t) + H, side=1, trig=int(t)) for t in idx]
        _, nets, _, _ = pnl_from_events(d, evs, ce, cx)
        for t, net in zip(idx, nets):
            rows.append(dict(sym=s, trig=int(t), net=float(net), cascade=bool(trig_casc[s][t])))
    return rows


def cluster_diff_bootstrap(rows, link_bars, B=BOOT_B, seed=SEED + 2):
    trig = np.array([r["trig"] for r in rows])
    net = np.array([r["net"] for r in rows])
    lab = np.array([r["cascade"] for r in rows])
    ep, nE = assign_episodes([dict(trig=int(t)) for t in trig], link_bars)
    # per-episode sums and counts for each label
    s1 = np.bincount(ep, weights=net * lab, minlength=nE)
    c1 = np.bincount(ep, weights=lab.astype(float), minlength=nE)
    s0 = np.bincount(ep, weights=net * (~lab), minlength=nE)
    c0 = np.bincount(ep, weights=(~lab).astype(float), minlength=nE)
    rng = np.random.default_rng(seed)
    draw = rng.integers(0, nE, size=(B, nE))
    with np.errstate(invalid="ignore", divide="ignore"):
        m1 = s1[draw].sum(1) / c1[draw].sum(1)
        m0 = s0[draw].sum(1) / c0[draw].sum(1)
    diff = (m1 - m0)
    diff = diff[np.isfinite(diff)]
    point = float(net[lab].mean() - net[~lab].mean()) if lab.any() and (~lab).any() else float("nan")
    # naive Welch t for reference only (ignores clustering -> anti-conservative)
    a, b = net[lab], net[~lab]
    tw = float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)) \
        if a.size > 1 and b.size > 1 else float("nan")
    return dict(n_cascade=int(lab.sum()), n_other=int((~lab).sum()), episodes=int(nE),
                mean_cascade_bp=float(a.mean() * 1e4) if a.size else float("nan"),
                mean_other_bp=float(b.mean() * 1e4) if b.size else float("nan"),
                diff_bp=point * 1e4,
                diff_ci_bp=[float(np.percentile(diff, 2.5) * 1e4), float(np.percentile(diff, 97.5) * 1e4)],
                p_diff_le_0=float((diff <= 0).mean()), welch_t_naive=tw)


# --------------------------------------------------------------------------- panels
def run_panel(name, sym_data, costs, grid, H_list, H_primary, log_prefix, do_upside=True,
              do_taker=False, results=None, family=None):
    """Run the cascade fade, the nested control, and the secondary arms for one resolution."""
    syms = list(sym_data)
    thr = {s: build_thresholds(sym_data[s], grid["min_bars"]) for s in syms}
    trig_c = {s: triggers(sym_data[s], thr[s], "down", True, do_taker) for s in syms}
    trig_r = {s: triggers(sym_data[s], thr[s], "down", False, False) for s in syms}
    trig_u = {s: triggers(sym_data[s], thr[s], "up", True, do_taker) for s in syms}
    trig_v = {s: triggers(sym_data[s], thr[s], "down", True, False) for s in syms} if do_taker else None
    N = grid["N"]

    log(f"\n{log_prefix} TRIGGER COUNTS (warm-up {grid['min_bars']} bars, {N} bars/symbol):")
    log(f"  {'symbol':13s} {'ret-only':>9s} {'cascade':>8s} {'pass%':>6s} {'upside':>7s} "
        f"{'med trig ret%':>14s} {'med qv/med':>11s}" + ("  ret+vol(no taker)" if do_taker else ""))
    counts = {}
    for s in syms:
        d = sym_data[s]
        nr, nc, nu = int(trig_r[s].sum()), int(trig_c[s].sum()), int(trig_u[s].sum())
        mret = float(np.median(thr[s]["r"][trig_c[s]]) * 100) if nc else float("nan")
        # trigger-bar quote volume relative to the trailing (causal) median volume proxy: the
        # expanding 99th-percentile threshold itself is the causal reference, so report the
        # ratio qv / threshold instead of a non-causal full-sample median
        mqv = float(np.median(d["qv"][trig_c[s]] / thr[s]["qv"][trig_c[s]])) if nc else float("nan")
        counts[s] = dict(ret_only=nr, cascade=nc, upside=nu,
                         pass_rate=(nc / nr if nr else float("nan")),
                         median_trigger_ret_pct=mret, median_qv_over_threshold=mqv)
        extra = f"  {int(trig_v[s].sum()):6d}" if do_taker else ""
        log(f"  {s:13s} {nr:9d} {nc:8d} {100*nc/max(nr,1):5.1f}% {nu:7d} {mret:14.2f} {mqv:11.2f}{extra}")
    # per-period pass rate (the corroboration thresholds trend with volume; show it)
    per = grid["period_of_bar"]
    pp = {}
    for y in sorted(set(per.tolist())):
        m = per == y
        nr = sum(int((trig_r[s] & m).sum()) for s in syms)
        nc = sum(int((trig_c[s] & m).sum()) for s in syms)
        pp[fmt_period(y, grid["period_mode"])] = dict(ret_only=nr, cascade=nc,
                                                       pass_rate=(nc / nr if nr else float("nan")))
    log("  per-period (all symbols): " + ", ".join(
        f"{k}: {v['cascade']}/{v['ret_only']} ({v['pass_rate']*100:.0f}%)" for k, v in pp.items()))

    # events
    ev = {}
    for H in H_list:
        ev[("casc", H)] = {s: events_from_triggers(trig_c[s], H, N, +1) for s in syms}
        ev[("ctrl", H)] = {s: events_from_triggers(trig_r[s], H, N, +1) for s in syms}
    ev[("cont", H_primary)] = {s: events_from_triggers(trig_c[s], H_primary, N, -1) for s in syms}
    if do_upside:
        ev[("up", H_primary)] = {s: events_from_triggers(trig_u[s], H_primary, N, -1) for s in syms}
    if do_taker:
        ev[("vol_only", H_primary)] = {s: events_from_triggers(trig_v[s], H_primary, N, +1) for s in syms}

    # [A3]/[B]/[V] per-event audit: entry strictly after trigger, hold exactly H, no overlap
    for key, evs in ev.items():
        H = key[1]
        for s in syms:
            prev_x = -1
            for e in evs[s]:
                assert e["entry"] == e["trig"] + 1, "execution-lag violation"
                assert e["exit"] - e["entry"] + 1 == H, "hold length != H"
                assert e["entry"] > prev_x, "overlapping positions in one symbol"
                assert e["exit"] < N
                prev_x = e["exit"]
    assert grid["link_bars"] >= max(H_list), "episode link shorter than the hold"
    log(f"  [A3][B][V] per-event audit passed on every arm: entry == trigger+1, hold == H bars, "
        f"no overlapping position within a symbol, exit < N; episode link "
        f"{grid['link_bars']} bars >= max H.")

    out = {} if results is None else results
    arms = {}
    return dict(thr=thr, trig_c=trig_c, trig_r=trig_r, trig_u=trig_u, trig_v=trig_v, ev=ev,
                counts=counts, per_period_pass=pp, out=out, arms=arms)


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    log("=" * 110)
    log("REACTIVE LIQUIDATION-CASCADE FADE -- full-rigor test")
    log("source: Garcia Seuma (2026), arXiv:2608.03616 (abstract fetched 2026-09-07)")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 110)
    log(f"PRE-REGISTERED: Q_RET={Q_RET}, Q_CORR={Q_CORR}, Q_TAKER={Q_TAKER}, MIN_BARS={MIN_BARS}, "
        f"H_PRIMARY={H_PRIMARY}, H_SECONDARY={H_SECONDARY}, H_15M={H_15M} bars, H_1M={H_1M} bars, "
        f"family K={FAMILY_K} (Bonferroni alpha={ALPHA_FAMILY:.4f}), gate scenario={GATE_SCENARIO}, "
        f"episode link={LINK_HOURS}h, block L={BOOT_L_WEEKS} weeks, B={BOOT_B}")

    # ---- [G] fee-sign / slippage-ordering assertions
    for k_, sc in COST_SCENARIOS.items():
        assert sc["fee"] >= 0 and sc["m_entry"] >= 0 and sc["m_exit"] >= 0, f"negative cost in {k_}"
        assert sc["m_entry"] >= sc["m_exit"], f"{k_}: entry slippage must be >= exit slippage"
        if k_ not in NON_GRADEABLE:
            assert sc["fee"] > 0 and sc["m_entry"] >= 1.0, f"{k_}: gradeable arm under-costed"
    log("[G] fee-sign assertion passed: no negative fee or slippage multiplier; every gradeable "
        "arm charges a strictly positive taker fee and >= 1x Roll on entry; entry multiplier >= "
        "exit multiplier in every scenario (liquidity is worst at entry by construction).")

    results = {"_meta": {}, "_diagnostics": {}}
    diag = results["_diagnostics"]

    # =====================================================================================
    # 1h PANEL
    # =====================================================================================
    sym_data = {s: load_symbol_csv(s, "1h") for s in SYMBOLS_1H}
    costs = load_costs()
    ts0 = sym_data[SYMBOLS_1H[0]]["ts"]
    for s in SYMBOLS_1H:
        assert np.array_equal(sym_data[s]["ts"], ts0), f"{s}: grid differs"
    N = ts0.size
    assert int((np.diff(ts0) != HOUR_MS).sum()) == 0, "hourly grid has gaps"
    grid = make_grid(ts0, "1h", "year")
    log(f"\nDATA 1h: {N} bars/symbol, {pd.Timestamp(ts0[0], unit='ms', tz='UTC')} .. "
        f"{pd.Timestamp(ts0[-1], unit='ms', tz='UTC')}, {len(SYMBOLS_1H)} symbols, identical "
        f"gapless grids, {grid['weeks'].size} UTC weeks")
    log(f"  funding settlements on grid: { {s: sym_data[s]['funding_n'] for s in SYMBOLS_1H} }")
    log(f"  Roll half-spreads (perp, bp): { {s: round(costs[s]*1e4, 2) for s in SYMBOLS_1H} }  "
        f"(LTCUSDT proxied at the 75th percentile of the nine measured -- DISCLOSED)")
    log(f"  cost per round trip at TYPICAL (bp): "
        f"{ {s: round(sum(leg_costs('TYPICAL', costs[s]))*1e4, 1) for s in SYMBOLS_1H} }")

    # ---- [A] causal-quantile assertions
    s_ = "ETHUSDT"
    thr_chk = build_thresholds(sym_data[s_], MIN_BARS["1h"])
    r_ = thr_chk["r"]
    for t in (2001, 5000, 20000, 40000):
        assert abs(thr_chk["r_dn"][t] - np.nanpercentile(r_[:t], 100 * Q_RET)) < 1e-12, t
        assert abs(thr_chk["qv"][t] - np.percentile(sym_data[s_]["qv"][:t], 100 * Q_CORR)) < 1e-6, t
    # Bar 0 has no return, so the RETURN threshold needs 2000 FINITE returns strictly before t and
    # first becomes finite at t = 2001 (one bar MORE conservative than the spec's minimum); the
    # volume/trade-count thresholds (no NaN) become finite at t = 2000.  A trigger needs all three,
    # so nothing can fire before bar 2001.  (This assertion was first written for t = 2000 and
    # FIRED on that off-by-one in the check itself; the thresholds were never wrong.)
    m_ = MIN_BARS["1h"]
    assert np.isnan(thr_chk["r_dn"][m_]) and np.isfinite(thr_chk["r_dn"][m_ + 1])
    assert np.isnan(thr_chk["qv"][m_ - 1]) and np.isfinite(thr_chk["qv"][m_])
    assert int(np.sum(np.isfinite(r_[:m_ + 1]))) == m_
    # perturbation test: changing the FUTURE must not change any threshold up to t
    d_pert = dict(sym_data[s_])
    d_pert["close"] = sym_data[s_]["close"].copy()
    d_pert["qv"] = sym_data[s_]["qv"].copy()
    d_pert["nt"] = sym_data[s_]["nt"].copy()
    d_pert["close"][30001:] *= 0.5
    d_pert["qv"][30001:] *= 100
    d_pert["nt"][30001:] *= 100
    thr_p = build_thresholds(d_pert, MIN_BARS["1h"])
    for k in ("r_dn", "r_up", "qv", "nt"):
        assert np.array_equal(np.nan_to_num(thr_p[k][:30001]), np.nan_to_num(thr_chk[k][:30001])), k
    log("[A] look-ahead assertions passed: at 4 spot-checked bars the expanding thresholds equal "
        "np.percentile of bars [0, t) EXACTLY (bar t excluded); the first finite RETURN threshold "
        f"sits at bar {MIN_BARS['1h'] + 1} (2000 finite returns strictly before it; bar 0 has no "
        f"return) and the first finite volume threshold at bar {MIN_BARS['1h']}; and halving every "
        "close / 100x-ing every volume AFTER bar 30000 leaves every threshold up to bar 30000 "
        "bit-identical.")

    P = run_panel("1h", sym_data, costs, grid, [H_PRIMARY] + H_SECONDARY, H_PRIMARY, "[1h]",
                  do_upside=True, do_taker=False)
    results["_trigger_counts_1h"] = P["counts"]
    results["_per_year_pass_1h"] = P["per_period_pass"]

    # ---- episodes: which events did the trigger actually find?
    ev_c4 = P["ev"][("casc", H_PRIMARY)]
    all_tr = [dict(sym=s, trig=e["trig"]) for s in SYMBOLS_1H for e in ev_c4[s]]
    ep_all, nE = assign_episodes(all_tr, grid["link_bars"])
    n_trig_hours = len(set(t["trig"] for t in all_tr))
    ep_alt = {h: assign_episodes(all_tr, h * HOUR_MS // BAR_MS["1h"])[1] for h in LINK_ALT_HOURS}
    log(f"\n[1h] EPISODE STRUCTURE of the primary arm: {len(all_tr)} trades, {n_trig_hours} distinct "
        f"trigger hours, {nE} episodes at {LINK_HOURS}h linkage, "
        + ", ".join(f"{v} at {k}h" for k, v in ep_alt.items()))
    size = np.bincount(ep_all)
    top = np.argsort(size)[::-1][:12]
    log("  largest episodes (trades, first trigger UTC, symbols):")
    for e in top:
        members = [all_tr[i] for i in np.flatnonzero(ep_all == e)]
        t0_ = min(m["trig"] for m in members)
        syms_ = sorted(set(m["sym"].replace("USDT", "") for m in members))
        log(f"    {size[e]:3d}  {str(pd.Timestamp(ts0[t0_], unit='ms', tz='UTC'))[:16]}  {','.join(syms_)}")
    results["_episodes_1h"] = dict(trades=len(all_tr), trigger_hours=n_trig_hours, episodes_24h=int(nE),
                                   episodes_alt={f"{k}h": int(v) for k, v in ep_alt.items()},
                                   largest=[dict(trades=int(size[e]),
                                                 first_trigger=str(pd.Timestamp(ts0[min(all_tr[i]["trig"] for i in np.flatnonzero(ep_all == e))], unit="ms", tz="UTC"))[:16])
                                            for e in top])

    # ================= PRIMARY + CONTROL, all cost scenarios ==========================
    log("\n" + "=" * 110)
    log("1h MAIN ARMS -- all cost scenarios (gate = TYPICAL; CIs: blk = weekly block bootstrap "
        "L=4, ep = episode-cluster bootstrap; gate needs BOTH)")
    log("=" * 110)
    arms = {}
    for label, key, note in ((PRIMARY_ARM, ("casc", H_PRIMARY), "cascade-conditioned fade, H=4. PRIMARY."),
                             (CONTROL_ARM, ("ctrl", H_PRIMARY), "return-quantile-only fade, H=4. NESTED CONTROL.")):
        log(f"\n{label}   [{note}]")
        results[label] = {}
        for scen in COST_SCENARIOS:
            recs, meta = run_arm(sym_data, costs, P["ev"][key], scen, grid)
            tag = scen + ("  [diagnostic only]" if scen in NON_GRADEABLE else "")
            o, a, ep = summarise(recs, meta, grid, tag)
            o.update(scenario=scen, gradeable=scen not in NON_GRADEABLE, per_symbol=meta["per_symbol"])
            results[label][scen] = o
            if scen == GATE_SCENARIO:
                arms[label] = (recs, a, meta, ep)
                log(f"      exposure {meta['active_frac']*100:.2f}% of calendar hours; ACCOUNT-level "
                    f"Sharpe above (idle capital counted); active-hours-only Sharpe "
                    f"{o['active_only_sharpe']:+.3f}; funding P&L {meta['funding_pnl']:+.5f} "
                    f"(portfolio-weighted); same-hour cross-symbol ICC {o['icc_same_bar']:.3f}, "
                    f"design-effect N_eff {o['n_eff']:.1f} on {o['trigger_bars']} trigger hours")

    # ================= SECONDARY FAMILY (Bonferroni) ==================================
    log("\n" + "=" * 110)
    log(f"1h SECONDARY ARMS -- family of {FAMILY_K} (with the 15m and 1m arms below); each shown "
        f"with nominal 95% CIs AND Bonferroni {100*(1-ALPHA_FAMILY):.2f}% CIs; TYPICAL costs")
    log("=" * 110)
    family = {}
    sec_defs = [(f"FADE_H{H}_cascade", ("casc", H)) for H in H_SECONDARY]
    sec_defs += [("CONTINUATION_H4_cascade", ("cont", H_PRIMARY)),
                 ("UPSIDE_FADE_short_H4_cascade", ("up", H_PRIMARY))]
    for label, key in sec_defs:
        recs, meta = run_arm(sym_data, costs, P["ev"][key], GATE_SCENARIO, grid)
        o, a, ep = summarise(recs, meta, grid, label + "  (95%)")
        of, _, _ = summarise(recs, meta, grid, label + f"  ({100*(1-ALPHA_FAMILY):.2f}%)", alpha=ALPHA_FAMILY, quiet=True)
        o["family_ci"] = dict(level=1 - ALPHA_FAMILY, sharpe_ci=of["sharpe_ci"], pf_ci=of["pf_ci"],
                              sharpe_ci_episode=of["sharpe_ci_episode"], pf_ci_episode=of["pf_ci_episode"],
                              gate_pass=of["gate_pass"])
        log(f"      family-adjusted: Sharpe blk[{of['sharpe_ci'][0]:+.3f},{of['sharpe_ci'][1]:+.3f}] "
            f"PF blk[{of['pf_ci'][0]:.3f},{of['pf_ci'][1]:.3f}]  family-gate="
            f"{'PASS' if of['gate_pass'] else 'FAIL'}")
        o["scenario"] = GATE_SCENARIO
        o["per_symbol"] = meta["per_symbol"]
        family[label] = o
        # the matching ret-only control for each horizon (informational)
        if key[0] == "casc":
            rc, mc = run_arm(sym_data, costs, P["ev"][("ctrl", key[1])], GATE_SCENARIO, grid)
            oc, _, _ = summarise(rc, mc, grid, f"   control ret-only H{key[1]}")
            o["control"] = {k: oc[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")}
    results["_family_1h"] = family

    # ================= NESTED CONTROL: trigger-level comparison ======================
    log("\n" + "=" * 110)
    log("NESTED-CONTROL TEST (trigger level, H=4, TYPICAL costs): outcome of EVERY return-quantile "
        "trigger, split by whether the corroboration (volume AND trade count) also fired")
    log("=" * 110)
    rows = trigger_level_outcomes(sym_data, costs, P["thr"], P["trig_r"], P["trig_c"], H_PRIMARY, grid, GATE_SCENARIO)
    cmp_ = cluster_diff_bootstrap(rows, grid["link_bars"])
    log(f"  cascade-corroborated triggers: {cmp_['n_cascade']}  mean {cmp_['mean_cascade_bp']:+.1f} bp")
    log(f"  NOT corroborated triggers    : {cmp_['n_other']}  mean {cmp_['mean_other_bp']:+.1f} bp")
    log(f"  difference (cascade - other) : {cmp_['diff_bp']:+.1f} bp, episode-cluster 95% CI "
        f"[{cmp_['diff_ci_bp'][0]:+.1f}, {cmp_['diff_ci_bp'][1]:+.1f}] bp over {cmp_['episodes']} "
        f"episodes; P(diff <= 0) = {cmp_['p_diff_le_0']:.3f}; naive Welch t = {cmp_['welch_t_naive']:+.2f} "
        f"(ignores clustering, reference only)")
    rows0 = trigger_level_outcomes(sym_data, costs, P["thr"], P["trig_r"], P["trig_c"], H_PRIMARY, grid, "ZERO_COST")
    cmp0 = cluster_diff_bootstrap(rows0, grid["link_bars"])
    log(f"  same at ZERO_COST: cascade {cmp0['mean_cascade_bp']:+.1f} bp vs other "
        f"{cmp0['mean_other_bp']:+.1f} bp, diff {cmp0['diff_bp']:+.1f} CI [{cmp0['diff_ci_bp'][0]:+.1f},"
        f"{cmp0['diff_ci_bp'][1]:+.1f}] bp")
    pri = results[PRIMARY_ARM][GATE_SCENARIO]
    ctl = results[CONTROL_ARM][GATE_SCENARIO]
    beats = bool(cmp_["diff_ci_bp"][0] > 0 and np.isfinite(pri["sharpe"]) and pri["sharpe"] > ctl["sharpe"])
    log(f"  arm level: cascade Sharpe {pri['sharpe']:+.3f} / PF {pri['pf']:.3f} vs control Sharpe "
        f"{ctl['sharpe']:+.3f} / PF {ctl['pf']:.3f}")
    log(f"  => cascade arm BEATS the nested control: {beats}")
    results["_nested_control"] = dict(typical=cmp_, zero_cost=cmp0, beats_control=beats)

    # =====================================================================================
    # BUG-CLASS DIAGNOSTICS (1h)
    # =====================================================================================
    log("\n" + "=" * 110)
    log("BUG-CLASS DIAGNOSTICS (1h panel)")
    log("=" * 110)
    evp = P["ev"][("casc", H_PRIMARY)]

    # [A2] deliberately NON-causal thresholds (full-sample quantiles) -- measure the artefact
    ev_nc = {}
    for s in SYMBOLS_1H:
        d = sym_data[s]
        r = P["thr"][s]["r"]
        with np.errstate(invalid="ignore"):
            c = (r < np.nanpercentile(r, 100 * Q_RET)) & (d["qv"] > np.percentile(d["qv"], 100 * Q_CORR)) \
                & (d["nt"] > np.percentile(d["nt"], 100 * Q_CORR))
        c &= np.isfinite(r)
        c[:MIN_BARS["1h"]] = False
        ev_nc[s] = events_from_triggers(c, H_PRIMARY, N, +1)
    r_, m_ = run_arm(sym_data, costs, ev_nc, GATE_SCENARIO, grid)
    o_nc, _, _ = summarise(r_, m_, grid, "[A2] NON-CAUSAL full-sample thresholds")
    diag["noncausal_thresholds"] = {k: o_nc[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")}

    # [S] LOW-FILL TRAP: fill the fade at the trigger bar's LOW (a classic backtest bug)
    ep_low = {s: np.array([sym_data[s]["low"][e["trig"]] for e in evp[s]]) for s in SYMBOLS_1H}
    r_, m_ = run_arm(sym_data, costs, evp, GATE_SCENARIO, grid, entry_price_by_sym=ep_low)
    o_low, _, _ = summarise(r_, m_, grid, "[S] LOW-FILL TRAP (entry at trigger-bar low)")
    diag["low_fill_trap"] = {k: o_low[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")}
    log("     (that is what filling at the trigger bar's low would manufacture; the real arm fills at "
        "the NEXT bar's open)")

    # [N] execution-latency honesty: bar-boundary gap + a full extra hour of latency
    gap = {}
    for s in SYMBOLS_1H:
        o, c = sym_data[s]["open"], sym_data[s]["close"]
        rel = np.abs(o[1:] - c[:-1]) / c[:-1]
        trig_idx = np.array([e["trig"] for e in evp[s]])
        rel_t = rel[trig_idx] if trig_idx.size else np.array([np.nan])
        gap[s] = dict(exact_equal_frac=float((rel == 0).mean()), mean_bp=float(rel.mean() * 1e4),
                      mean_bp_at_triggers=float(np.nanmean(rel_t) * 1e4),
                      p90_bp_at_triggers=float(np.nanpercentile(rel_t, 90) * 1e4))
    log("\n[N] EXECUTION LATENCY: |open[t+1]-close[t]|/close[t] -- all bars vs. at trigger bars (bp):")
    for s in SYMBOLS_1H:
        g = gap[s]
        log(f"     {s:10s} all-bars mean {g['mean_bp']:5.2f}  at-trigger mean {g['mean_bp_at_triggers']:6.2f} "
            f"p90 {g['p90_bp_at_triggers']:6.2f}")
    log("     => 'next bar open' is effectively an instant fill at the detection price. The arm below "
        "adds a FULL EXTRA HOUR (enter at open of t+2, same H) -- strictly conservative.")
    ev_lag2 = {s: [dict(e, entry=e["entry"] + 1, exit=e["exit"] + 1) for e in evp[s] if e["exit"] + 1 < N]
               for s in SYMBOLS_1H}
    for s in SYMBOLS_1H:      # re-apply no-overlap after shifting
        keep, prev = [], -1
        for e in ev_lag2[s]:
            if e["entry"] > prev:
                keep.append(e)
                prev = e["exit"]
        ev_lag2[s] = keep
    diag["exec_gap"] = gap
    for scen in (GATE_SCENARIO, "PESSIMISTIC", "ZERO_COST"):
        r_, m_ = run_arm(sym_data, costs, ev_lag2, scen, grid)
        o_, _, _ = summarise(r_, m_, grid, f"[N] +1h EXTRA LATENCY / {scen}")
        diag[f"extra_latency_{scen}"] = {k: o_[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "sharpe_ci_episode", "pf_ci_episode", "trades", "mean_net_bp", "gate_pass")}
    log("     [N2] the PESSIMISTIC + 1h-latency line above is the WORST-CASE execution combination "
        "(10x Roll on entry, 2x on exit, a full hour late).")

    # [W] where in the hold does the P&L come from?  Gross (no cost) mean return by hold hour.
    byh = np.zeros(H_PRIMARY)
    cnt = 0
    for s in SYMBOLS_1H:
        d = sym_data[s]
        for e in evp[s]:
            seg = [d["close"][e["entry"]] / d["open"][e["entry"]] - 1.0] + \
                  [d["close"][k] / d["close"][k - 1] - 1.0 for k in range(e["entry"] + 1, e["exit"] + 1)]
            byh += np.array(seg)
            cnt += 1
    byh = byh / max(cnt, 1)
    log(f"\n[W] P&L BY HOLD HOUR (gross, mean bp per trade, hours 1..{H_PRIMARY} after entry): "
        f"{np.round(byh*1e4, 1).tolist()}  (sum {byh.sum()*1e4:+.1f} bp; TYPICAL round trip ~19 bp)")
    diag["pnl_by_hold_hour_bp"] = (byh * 1e4).tolist()

    # [C] funding sign
    log("\n[C] FUNDING-SIGN CHECKS")
    fake = dict(sym="UNIT", n=3, ts=np.array([0, HOUR_MS, 2 * HOUR_MS]), open=np.array([100.0] * 3),
                close=np.array([100.0] * 3), funding=np.array([0.0, 0.0010, 0.0]))
    _, nl, _, _ = pnl_from_events(fake, [dict(entry=0, exit=2, side=1, trig=-1)], 0.0, 0.0)
    _, ns, _, _ = pnl_from_events(fake, [dict(entry=0, exit=2, side=-1, trig=-1)], 0.0, 0.0)
    assert abs(nl[0] + 0.0010) < 1e-12 and abs(ns[0] - 0.0010) < 1e-12, "funding sign unit test failed"
    # entry-instant settlement must NOT be charged; settlement on the exit bar's open MUST be
    fake2 = dict(fake, funding=np.array([0.0010, 0.0, 0.0010]))
    _, n2, _, _ = pnl_from_events(fake2, [dict(entry=0, exit=2, side=1, trig=-1)], 0.0, 0.0)
    assert abs(n2[0] + 0.0010) < 1e-12, "entry-instant settlement wrongly charged / exit-bar settlement missed"
    # asymmetric cost unit test
    _, n3, _, _ = pnl_from_events(fake, [dict(entry=0, exit=2, side=1, trig=-1)], 0.0030, 0.0010)
    assert abs(n3[0] - (-0.0010 - 0.0030 - 0.0010)) < 1e-12, "asymmetric cost application wrong"
    log("     [C1] unit tests PASSED: flat-price 3-bar symbol, +10bp settlement on bar 1: LONG net "
        f"{nl[0]*1e4:+.2f} bp, SHORT {ns[0]*1e4:+.2f} bp; a settlement on the ENTRY instant is not "
        "charged while one on the exit bar's open is (-10 bp, not -20); entry cost 30 bp + exit cost "
        "10 bp are applied once each.")
    med_f = {s: float(np.median(sym_data[s]["funding"][sym_data[s]["funding"] != 0])) for s in SYMBOLS_1H}
    log(f"     median settlement rate (bp): { {s: round(med_f[s]*1e4, 3) for s in SYMBOLS_1H} }")
    fl = [float(sym_data[s]["funding"][e["entry"] + 1:e["exit"] + 1].sum()) for s in SYMBOLS_1H for e in evp[s]]
    fl = np.array(fl)
    log(f"     primary-arm events: funding summed over the hold, median {np.median(fl)*1e4:+.3f} bp, mean "
        f"{fl.mean()*1e4:+.3f} bp, fraction of events crossing >=1 settlement {(fl != 0).mean()*100:.1f}% "
        f"(H=4 over an 8h cycle -> ~37.5% expected: 3 chargeable bars / 8)")
    # NOTE: after a crash, funding is often NEGATIVE (shorts crowded) -> a LONG fade RECEIVES.
    # That is a real, sign-correct feature of the data, not an error; reported, not asserted away.
    log(f"     fraction of settlement-crossing events where the LONG RECEIVES (negative rate): "
        f"{(fl[fl != 0] < 0).mean()*100:.1f}% -- post-crash funding is often negative; sign-correct.")
    r_, m_ = run_arm(sym_data, costs, evp, GATE_SCENARIO, grid, funding_sign=-1.0)
    o_fw, _, _ = summarise(r_, m_, grid, "[C4] DELIBERATELY FLIPPED funding sign")
    r_, m_ = run_arm(sym_data, costs, evp, GATE_SCENARIO, grid, charge_entry_bar_funding=True)
    o_fe, _, _ = summarise(r_, m_, grid, "[C5] funding also on the ENTRY bar")
    sd_cap = {s: dict(sym_data[s]) for s in SYMBOLS_1H}
    nz = 0
    for s in SYMBOLS_1H:
        f = sym_data[s]["funding"].copy()
        big = np.abs(f) > 0.005
        nz += int(big.sum())
        f[big] = 0.0
        sd_cap[s]["funding"] = f
    r_, m_ = run_arm(sd_cap, costs, evp, GATE_SCENARIO, grid)
    o_c6, _, _ = summarise(r_, m_, grid, f"[C6] {nz} settlements |rate|>0.5% zeroed")
    diag["funding"] = dict(median_rate_bp={s: med_f[s] * 1e4 for s in SYMBOLS_1H},
                           event_funding_median_bp=float(np.median(fl) * 1e4),
                           event_funding_mean_bp=float(fl.mean() * 1e4),
                           frac_crossing=float((fl != 0).mean()),
                           flipped={k: o_fw[k] for k in ("sharpe", "pf", "total_pnl")},
                           entry_bar_convention={k: o_fe[k] for k in ("sharpe", "pf", "total_pnl")},
                           windfalls_zeroed={k: o_c6[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "gate_pass")},
                           n_zeroed=nz)

    # [E] placebos
    log("\n[E] PLACEBOS (TYPICAL costs)")
    rng = np.random.default_rng(SEED)
    real = results[PRIMARY_ARM][GATE_SCENARIO]
    shs, pfs = [], []
    for _ in range(PLACEBO_REPS):
        signs = {s: rng.choice([-1, 1], size=len(evp[s])) for s in SYMBOLS_1H}
        r_, m_ = run_arm(sym_data, costs, evp, GATE_SCENARIO, grid, signs_by_sym=signs)
        sh, pf, _ = sharpe_pf(agg(r_), grid["bpy"])
        shs.append(sh)
        pfs.append(pf)
    shs, pfs = np.array(shs), np.array(pfs)
    log(f"     [E1] RANDOM-SIGN placebo ({PLACEBO_REPS} reps, same trades/timing/costs): Sharpe mean "
        f"{np.nanmean(shs):+.3f} sd {np.nanstd(shs):.3f}, PF mean {np.nanmean(pfs):.3f}; real Sharpe "
        f"{real['sharpe']:+.3f} -> percentile {float((shs < real['sharpe']).mean()*100):.1f}, real PF "
        f"{real['pf']:.3f} -> percentile {float((pfs < real['pf']).mean()*100):.1f}")
    diag["placebo_random_sign"] = dict(sharpe_mean=float(np.nanmean(shs)), sharpe_sd=float(np.nanstd(shs)),
                                       pf_mean=float(np.nanmean(pfs)), real_sharpe=real["sharpe"], real_pf=real["pf"],
                                       sharpe_pct=float((shs < real["sharpe"]).mean() * 100),
                                       pf_pct=float((pfs < real["pf"]).mean() * 100))
    # [E2] random-trigger-HOUR placebo: same number of triggers per symbol at random hours,
    # same H, same no-re-entry rule, same costs -> the unconditional "long for 4h" baseline
    n_trig = {s: int(P["trig_c"][s].sum()) for s in SYMBOLS_1H}
    shs, pfs, mns = [], [], []
    for _ in range(PLACEBO_REPS):
        evs = {}
        for s in SYMBOLS_1H:
            tr = np.zeros(N, bool)
            tr[rng.choice(np.arange(MIN_BARS["1h"], N - H_PRIMARY - 1), size=n_trig[s], replace=False)] = True
            evs[s] = events_from_triggers(tr, H_PRIMARY, N, +1)
        r_, m_ = run_arm(sym_data, costs, evs, GATE_SCENARIO, grid)
        sh, pf, _ = sharpe_pf(agg(r_), grid["bpy"])
        shs.append(sh)
        pfs.append(pf)
        mns.append(np.mean([t["net"] for t in m_["trades"]]))
    shs, pfs, mns = np.array(shs), np.array(pfs), np.array(mns)
    log(f"     [E2] RANDOM-TRIGGER-HOUR placebo ({PLACEBO_REPS} reps, same trigger count per symbol, "
        f"same H/costs/no-re-entry): Sharpe mean {np.nanmean(shs):+.3f} sd {np.nanstd(shs):.3f}, PF mean "
        f"{np.nanmean(pfs):.3f}, mean net {np.nanmean(mns)*1e4:+.1f} bp/trade; real Sharpe {real['sharpe']:+.3f} "
        f"-> percentile {float((shs < real['sharpe']).mean()*100):.1f}, real mean net {real['mean_net_bp']:+.1f} bp "
        f"-> percentile {float((mns*1e4 < real['mean_net_bp']).mean()*100):.1f}")
    diag["placebo_random_hour"] = dict(sharpe_mean=float(np.nanmean(shs)), sharpe_sd=float(np.nanstd(shs)),
                                       pf_mean=float(np.nanmean(pfs)), mean_net_bp=float(np.nanmean(mns) * 1e4),
                                       real_sharpe_pct=float((shs < real["sharpe"]).mean() * 100),
                                       real_mean_net_pct=float((mns * 1e4 < real["mean_net_bp"]).mean() * 100))

    # [P] engine neutrality: random-sign at ZERO_COST must centre on PF 1 / Sharpe 0
    shs, pfs = [], []
    for _ in range(PLACEBO_REPS):
        signs = {s: rng.choice([-1, 1], size=len(evp[s])) for s in SYMBOLS_1H}
        r_, m_ = run_arm(sym_data, costs, evp, "ZERO_COST", grid, signs_by_sym=signs)
        sh, pf, _ = sharpe_pf(agg(r_), grid["bpy"])
        shs.append(sh)
        pfs.append(pf)
    shs, pfs = np.array(shs), np.array(pfs)
    log(f"\n[P] ENGINE NEUTRALITY (random-sign placebo at ZERO_COST): Sharpe mean {np.nanmean(shs):+.4f} "
        f"(sd {np.nanstd(shs):.3f}), PF mean {np.nanmean(pfs):.4f} (sd {np.nanstd(pfs):.3f})")
    # NB: funding is still charged at ZERO_COST and is not sign-symmetric across random signs
    # (post-crash funding is negative on average for these events), so the centre is allowed a
    # small offset; the tolerance is the same one the abnormal-return file used.
    assert abs(np.nanmean(pfs) - 1.0) < 0.05 and abs(np.nanmean(shs)) < 0.15, \
        f"ENGINE BIAS: PF {np.nanmean(pfs):.4f} / Sharpe {np.nanmean(shs):+.4f}"
    log("     PASSED: the simulator neither manufactures profit nor loss.")
    diag["engine_neutrality"] = dict(sharpe_mean=float(np.nanmean(shs)), pf_mean=float(np.nanmean(pfs)))

    # [Q] arithmetic vs geometric
    gaps = []
    for s in SYMBOLS_1H:
        _, na, _, ng = pnl_from_events(sym_data[s], evp[s], 0.0, 0.0)
        gaps.extend(np.abs(na - ng).tolist())
    gaps = np.array(gaps) if gaps else np.array([0.0])
    r_, m_ = run_arm(sym_data, costs, evp, GATE_SCENARIO, grid, net_mode="geom")
    a_g = agg(r_)
    _, pf_g, _ = sharpe_pf(a_g, grid["bpy"])
    _, _, pl_g, ph_g = block_bootstrap(a_g, BOOT_L_WEEKS, grid["bpy"])
    log(f"\n[Q] ARITHMETIC vs GEOMETRIC per-trade P&L: gap median {np.median(gaps)*1e4:.2f} bp, p99 "
        f"{np.percentile(gaps, 99)*1e4:.1f} bp, max {gaps.max()*1e4:.0f} bp. GEOMETRIC PF {pf_g:.3f} "
        f"CI[{pl_g:.3f},{ph_g:.3f}] vs arithmetic {real['pf']:.3f} CI[{real['pf_ci'][0]:.3f},{real['pf_ci'][1]:.3f}]")
    diag["arith_vs_geom"] = dict(median_bp=float(np.median(gaps) * 1e4), max_bp=float(gaps.max() * 1e4),
                                 geometric_pf=float(pf_g), geometric_pf_ci=[pl_g, ph_g])

    # [H] bootstrap block-length and episode-link sensitivity
    log("\n[H] BOOTSTRAP SENSITIVITY (primary arm, TYPICAL)")
    a_p, m_p, ep_p = arms[PRIMARY_ARM][1], arms[PRIMARY_ARM][2], arms[PRIMARY_ARM][3]
    bl = {}
    for L in (BOOT_L_ALT[0], BOOT_L_WEEKS, BOOT_L_ALT[1]):
        sl, sh_, pl, ph = block_bootstrap(a_p, L, grid["bpy"])
        bl[f"L{L}w"] = dict(sharpe_ci=[sl, sh_], pf_ci=[pl, ph])
        log(f"     block L={L:2d} weeks: Sharpe CI [{sl:+.3f},{sh_:+.3f}]  PF CI [{pl:.3f},{ph:.3f}]")
    for h in (LINK_HOURS,) + LINK_ALT_HOURS:
        ep_h, nE_h = assign_episodes(m_p["trades"], h * HOUR_MS // BAR_MS["1h"])
        esl, esh, epl, eph = episode_bootstrap(m_p, ep_h, N, grid["bpy"])
        bl[f"episode_{h}h"] = dict(episodes=int(nE_h), sharpe_ci=[esl, esh], pf_ci=[epl, eph])
        log(f"     episode link {h:3d}h ({nE_h:3d} episodes): Sharpe CI [{esl:+.3f},{esh:+.3f}]  PF CI [{epl:.3f},{eph:.3f}]")
    diag["bootstrap_sensitivity"] = bl

    # [T] parameter fan (reported, never selected)
    log("\n[T] PARAMETER FAN (reported only; PRIMARY is q_ret=0.005, q_corr=0.99): TYPICAL, H=4")
    fan = {}
    for qr in Q_RET_FAN:
        for qc in Q_CORR_FAN:
            evs = {}
            for s in SYMBOLS_1H:
                th = build_thresholds(sym_data[s], MIN_BARS["1h"], q_ret=qr, q_corr=qc)
                evs[s] = events_from_triggers(triggers(sym_data[s], th, "down", True), H_PRIMARY, N, +1)
            r_, m_ = run_arm(sym_data, costs, evs, GATE_SCENARIO, grid)
            o_, _, _ = summarise(r_, m_, grid, f"   q_ret={qr} q_corr={qc}")
            fan[f"qret{qr}_qcorr{qc}"] = {k: o_[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp", "gate_pass")}
    diag["parameter_fan"] = fan

    # ================= gate 3 + gate 5 on the 1h panel ================================
    log("\n" + "=" * 110)
    log("GATE 3 -- OOS BY CALENDAR YEAR (1h panel, 2021-01-01..2026-07-31 = 5.6 y; 2026 is Jan-Jul only)")
    log("=" * 110)
    results[PRIMARY_ARM][GATE_SCENARIO]["years_pf_gt_1"] = period_table(pri, grid, f"{PRIMARY_ARM} / {GATE_SCENARIO}")
    results[CONTROL_ARM][GATE_SCENARIO]["years_pf_gt_1"] = period_table(ctl, grid, f"{CONTROL_ARM} / {GATE_SCENARIO}")
    z = results[PRIMARY_ARM]["ZERO_COST"]
    period_table(z, grid, f"{PRIMARY_ARM} / ZERO_COST [diagnostic]")

    log("\n" + "=" * 110)
    log("GATE 5 -- FLUKE-WINDOW CHECK (drop the best calendar year, re-run gate 4 with BOTH bootstraps)")
    log("=" * 110)
    fluke = {}
    for label in (PRIMARY_ARM, CONTROL_ARM):
        recs, a, meta, ep = arms[label]
        fluke[label] = fluke_check(a, meta, ep, grid, label)
    results["_fluke_1h"] = fluke

    # [D2] DECAY / RECENT-WINDOW check.  Not a pre-registered gate, but a strongly positive
    # headline demands it: does the MOST RECENT half of the sample clear gate 4 on its own?
    log("\n[D2] RECENT-WINDOW / DECAY CHECK (not a pre-registered gate; reported because the "
        "headline is strongly positive): gate 4 on 2024-2026 alone and on 2021-2023 alone")
    win = {}
    for label in (PRIMARY_ARM, CONTROL_ARM):
        recs, a, meta, ep = arms[label]
        win[label] = dict(recent_2024_2026=window_check(a, meta, ep, grid, label, 2024, 2026),
                          early_2021_2023=window_check(a, meta, ep, grid, label, 2021, 2023))
    yr_mean = {y: v["pnl"] / v["trades"] * 1e4 if v["trades"] else float("nan")
               for y, v in pri["by_period"].items()}
    log("     primary arm mean portfolio P&L per trade by year (bp, weighted 1/10): "
        + ", ".join(f"{y}: {m:+.1f}" for y, m in yr_mean.items()))
    results["_window_1h"] = win

    log("\nPER-SYMBOL (TYPICAL, H=4): cascade arm | control arm")
    log(f"  {'symbol':10s} | {'n':>4s} {'win%':>6s} {'mean bp':>8s} {'med bp':>8s} | {'n':>4s} {'win%':>6s} {'mean bp':>8s}")
    for s in SYMBOLS_1H:
        p1, p2 = pri["per_symbol"][s], ctl["per_symbol"][s]
        log(f"  {s:10s} | {p1['trades']:4d} {p1['win_rate']*100:5.1f}% {p1['mean_net_bp']:+8.1f} {p1['median_net_bp']:+8.1f} | "
            f"{p2['trades']:4d} {p2['win_rate']*100:5.1f}% {p2['mean_net_bp']:+8.1f}")

    # =====================================================================================
    # 15m ARM
    # =====================================================================================
    log("\n" + "=" * 110)
    log("15-MINUTE ARM (BNB/DOGE/FIL/KNC/THETA; H = 30/60/120 min; the resolution that straddles the "
        "paper's 30-minute clearing window). Family-controlled secondary arms; TYPICAL costs.")
    log("=" * 110)
    sd15 = {s: load_symbol_csv(s, "15m") for s in SYMBOLS_15M}
    ts15 = sd15[SYMBOLS_15M[0]]["ts"]
    for s in SYMBOLS_15M:
        assert np.array_equal(sd15[s]["ts"], ts15)
    assert int((np.diff(ts15) != BAR_MS["15m"]).sum()) == 0
    g15 = make_grid(ts15, "15m", "year")
    log(f"DATA 15m: {ts15.size} bars/symbol, {g15['weeks'].size} weeks, funding on grid "
        f"{ {s: sd15[s]['funding_n'] for s in SYMBOLS_15M} }")
    P15 = run_panel("15m", sd15, costs, g15, H_15M, H_15M[1], "[15m]", do_upside=False, do_taker=False)
    results["_trigger_counts_15m"] = P15["counts"]
    fam15 = {}
    arms15 = {}
    for H in H_15M:
        label = f"FADE_15m_H{H*15}min_cascade"
        recs, meta = run_arm(sd15, costs, P15["ev"][("casc", H)], GATE_SCENARIO, g15)
        o, a, ep = summarise(recs, meta, g15, label + "  (95%)")
        of, _, _ = summarise(recs, meta, g15, label, alpha=ALPHA_FAMILY, quiet=True)
        o["family_ci"] = dict(level=1 - ALPHA_FAMILY, sharpe_ci=of["sharpe_ci"], pf_ci=of["pf_ci"], gate_pass=of["gate_pass"])
        log(f"      family-adjusted: Sharpe blk[{of['sharpe_ci'][0]:+.3f},{of['sharpe_ci'][1]:+.3f}] "
            f"PF blk[{of['pf_ci'][0]:.3f},{of['pf_ci'][1]:.3f}]  family-gate={'PASS' if of['gate_pass'] else 'FAIL'}")
        rc, mc = run_arm(sd15, costs, P15["ev"][("ctrl", H)], GATE_SCENARIO, g15)
        oc, _, _ = summarise(rc, mc, g15, f"   control ret-only 15m H{H*15}min")
        o["control"] = {k: oc[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")}
        o["per_symbol"] = meta["per_symbol"]
        fam15[label] = o
        arms15[label] = (a, meta, ep)
    rows15 = trigger_level_outcomes(sd15, costs, P15["thr"], P15["trig_r"], P15["trig_c"], H_15M[1], g15, GATE_SCENARIO)
    cmp15 = cluster_diff_bootstrap(rows15, g15["link_bars"])
    log(f"  nested control, trigger level, H=60min: cascade {cmp15['mean_cascade_bp']:+.1f} bp (n={cmp15['n_cascade']}) vs "
        f"other {cmp15['mean_other_bp']:+.1f} bp (n={cmp15['n_other']}); diff {cmp15['diff_bp']:+.1f} "
        f"CI [{cmp15['diff_ci_bp'][0]:+.1f},{cmp15['diff_ci_bp'][1]:+.1f}] bp")
    z15, _ = run_arm(sd15, costs, P15["ev"][("casc", H_15M[1])], "ZERO_COST", g15)
    oz15, _, _ = summarise(z15, _, g15, "   15m H60min ZERO_COST [diagnostic]")
    results["_family_15m"] = fam15
    results["_nested_control_15m"] = cmp15
    results["_zero_cost_15m_H60"] = {k: oz15[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")}
    log("\n  15m by-year (H=60min cascade):")
    period_table(fam15[f"FADE_15m_H{H_15M[1]*15}min_cascade"], g15, "FADE_15m_H60min_cascade / TYPICAL")
    log("\n  15m fluke check:")
    fl15 = {}
    for label, (a, meta, ep) in arms15.items():
        fl15[label] = fluke_check(a, meta, ep, g15, label)
    results["_fluke_15m"] = fl15

    # 5m DOGE supplementary (single symbol, outside the family, diagnostic)
    log("\n[supplementary] DOGEUSDT 5-minute (single symbol, OUTSIDE the family, diagnostic only)")
    sd5 = {"DOGEUSDT": load_symbol_csv("DOGEUSDT", "5m")}
    ts5 = sd5["DOGEUSDT"]["ts"]
    assert int((np.diff(ts5) != BAR_MS["5m"]).sum()) == 0
    g5 = make_grid(ts5, "5m", "year")
    P5 = run_panel("5m", sd5, costs, g5, H_5M, H_5M[1], "[5m]", do_upside=False, do_taker=False)
    sup5 = {}
    for H in H_5M:
        recs, meta = run_arm(sd5, costs, P5["ev"][("casc", H)], GATE_SCENARIO, g5)
        o, _, _ = summarise(recs, meta, g5, f"   DOGE 5m H{H*5}min cascade")
        rc, mc = run_arm(sd5, costs, P5["ev"][("ctrl", H)], GATE_SCENARIO, g5)
        oc, _, _ = summarise(rc, mc, g5, f"   DOGE 5m H{H*5}min control")
        sup5[f"H{H*5}min"] = dict(cascade={k: o[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")},
                                  control={k: oc[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")})
    results["_supplementary_doge_5m"] = sup5

    # =====================================================================================
    # 1m MECHANISM ARM
    # =====================================================================================
    log("\n" + "=" * 110)
    log("1-MINUTE MECHANISM ARM (BTC/ETH/LINK/NEAR/ARB/1000PEPE/XMR, 2024-08-01..2026-07-31): trigger = "
        "return < expanding 0.5th pct AND base volume > expanding 99th pct AND taker imbalance "
        "(taker_buy/volume - 0.5) < its expanding 1st pct. H = 30 / 60 min. Graded by QUARTER (2-year "
        "span). Mechanism check, never the headline.")
    log("  DISCLOSED: the npz has no open (open[t] := close[t-1]), no quote_volume (base volume used) "
        "and no n_trades (that half of the corroboration is unavailable at 1m).")
    log("=" * 110)
    sd1 = {s: load_symbol_1m(s) for s in SYMBOLS_1M}
    ts1 = sd1[SYMBOLS_1M[0]]["ts"]
    for s in SYMBOLS_1M:
        assert np.array_equal(sd1[s]["ts"], ts1)
    assert int((np.diff(ts1) != BAR_MS["1m"]).sum()) == 0
    g1 = make_grid(ts1, "1m", "quarter")
    # half-spreads: measured for BTC/ETH, Roll-on-local-1m for the rest; calibrate on BTC/ETH
    costs1 = {}
    roll_rep = {}
    for s in SYMBOLS_1M:
        hs_f, nd, frac = roll_halfspread_local(sd1[s]["close"], ts1, TICK_1M[s])
        roll_rep[s] = dict(roll_local_bp=hs_f * 1e4, days_used=nd, frac_days_negative_autocov=frac)
        if s in costs:
            costs1[s] = costs[s]
            roll_rep[s]["measured_2021_23_bp"] = costs[s] * 1e4
        else:
            costs1[s] = hs_f
    log(f"DATA 1m: {ts1.size} bars/symbol, {g1['weeks'].size} weeks; funding on grid "
        f"{ {s: sd1[s]['funding_n'] for s in SYMBOLS_1M} } (sources: "
        f"{ {s: sd1[s]['funding_src'] for s in SYMBOLS_1M} })")
    log("  half-spreads (bp): " + ", ".join(
        f"{s} {costs1[s]*1e4:.2f}" + (f" [measured; local Roll gives {roll_rep[s]['roll_local_bp']:.2f}]"
                                       if s in costs else f" [local Roll, {roll_rep[s]['days_used']} days]")
        for s in SYMBOLS_1M))
    results["_costs_1m"] = dict(used_bp={s: costs1[s] * 1e4 for s in SYMBOLS_1M}, roll_report=roll_rep)
    P1 = run_panel("1m", sd1, costs1, g1, H_1M, H_1M[0], "[1m]", do_upside=False, do_taker=True)
    results["_trigger_counts_1m"] = P1["counts"]
    fam1 = {}
    arms1 = {}
    for H in H_1M:
        label = f"FADE_1m_H{H}min_cascade_taker"
        recs, meta = run_arm(sd1, costs1, P1["ev"][("casc", H)], GATE_SCENARIO, g1)
        o, a, ep = summarise(recs, meta, g1, label + "  (95%)")
        of, _, _ = summarise(recs, meta, g1, label, alpha=ALPHA_FAMILY, quiet=True)
        o["family_ci"] = dict(level=1 - ALPHA_FAMILY, sharpe_ci=of["sharpe_ci"], pf_ci=of["pf_ci"], gate_pass=of["gate_pass"])
        log(f"      family-adjusted: Sharpe blk[{of['sharpe_ci'][0]:+.3f},{of['sharpe_ci'][1]:+.3f}] "
            f"PF blk[{of['pf_ci'][0]:.3f},{of['pf_ci'][1]:.3f}]  family-gate={'PASS' if of['gate_pass'] else 'FAIL'}")
        rc, mc = run_arm(sd1, costs1, P1["ev"][("ctrl", H)], GATE_SCENARIO, g1)
        oc, _, _ = summarise(rc, mc, g1, f"   control ret-only 1m H{H}min")
        o["control"] = {k: oc[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")}
        o["per_symbol"] = meta["per_symbol"]
        fam1[label] = o
        arms1[label] = (a, meta, ep)
    rv, mv = run_arm(sd1, costs1, P1["ev"][("vol_only", H_1M[0])], GATE_SCENARIO, g1)
    ov, _, _ = summarise(rv, mv, g1, f"   ret+volume WITHOUT taker filter, H{H_1M[0]}min")
    # [X] WHY is the pre-registered taker arm nearly empty?  Diagnose, do not hide.
    log("\n  [X] TAKER-FILTER DIAGNOSIS: taker imbalance of the ret+volume trigger bars vs the "
        "pre-registered bottom-1% threshold (expanding, at those same bars)")
    xd = {}
    for s in SYMBOLS_1M:
        d = sd1[s]
        tv = P1["trig_v"][s]
        if tv.sum() == 0:
            continue
        imb_t = d["imb"][tv]
        th1 = P1["thr"][s]["imb"][tv]
        th10 = P1["thr"][s]["imb_relaxed"][tv]
        xd[s] = dict(n=int(tv.sum()), imb_median=float(np.nanmedian(imb_t)), imb_p10=float(np.nanpercentile(imb_t, 10)),
                     thr1pct_median=float(np.nanmedian(th1)), thr10pct_median=float(np.nanmedian(th10)),
                     frac_below_1pct=float(np.nanmean(imb_t < th1)), frac_below_10pct=float(np.nanmean(imb_t < th10)))
        log(f"     {s:13s} n={xd[s]['n']:5d}  trigger-bar imb median {xd[s]['imb_median']:+.3f} p10 "
            f"{xd[s]['imb_p10']:+.3f} | bottom-1% thr {xd[s]['thr1pct_median']:+.3f} (pass "
            f"{xd[s]['frac_below_1pct']*100:.1f}%) | bottom-10% thr {xd[s]['thr10pct_median']:+.3f} "
            f"(pass {xd[s]['frac_below_10pct']*100:.1f}%)")
    log("     => the bottom-1% imbalance population is a DIFFERENT set of bars (thin, near-empty "
        "minutes with almost no taker buys), not the high-volume crash bars; a crash minute has "
        "taker-sell share ~60-70%, not ~90%. The pre-registered filter is therefore mis-specified "
        "and the arm is VACUOUS -- a design failure of the filter, NOT a finding about the mechanism.")
    # POST-HOC diagnostic (never gate-eligible, disclosed as post-hoc): relax to the bottom 10%
    evx = {s: events_from_triggers(triggers(sd1[s], P1["thr"][s], "down", True, True, "imb_relaxed"),
                                   H_1M[0], g1["N"], +1) for s in SYMBOLS_1M}
    rx, mx = run_arm(sd1, costs1, evx, GATE_SCENARIO, g1)
    ox, _, _ = summarise(rx, mx, g1, f"   [X] POST-HOC taker bottom-10%, H{H_1M[0]}min")
    rx0, mx0 = run_arm(sd1, costs1, evx, "ZERO_COST", g1)
    ox0, _, _ = summarise(rx0, mx0, g1, f"   [X] POST-HOC taker bottom-10%, H{H_1M[0]}min ZERO_COST")
    results["_1m_taker_diagnosis"] = dict(per_symbol=xd,
                                          posthoc_relaxed={k: ox[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")},
                                          posthoc_relaxed_zero_cost={k: ox0[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")})
    rz, mz = run_arm(sd1, costs1, P1["ev"][("casc", H_1M[0])], "ZERO_COST", g1)
    oz1, _, _ = summarise(rz, mz, g1, f"   H{H_1M[0]}min cascade+taker ZERO_COST [diagnostic]")
    rows1 = trigger_level_outcomes(sd1, costs1, P1["thr"], P1["trig_r"], P1["trig_c"], H_1M[0], g1, GATE_SCENARIO)
    cmp1 = cluster_diff_bootstrap(rows1, g1["link_bars"])
    log(f"  nested control, trigger level, H=30min: cascade+taker {cmp1['mean_cascade_bp']:+.1f} bp (n={cmp1['n_cascade']}) "
        f"vs other {cmp1['mean_other_bp']:+.1f} bp (n={cmp1['n_other']}); diff {cmp1['diff_bp']:+.1f} "
        f"CI [{cmp1['diff_ci_bp'][0]:+.1f},{cmp1['diff_ci_bp'][1]:+.1f}] bp over {cmp1['episodes']} episodes")
    # extra-latency arm at 1m (enter one bar later)
    evl = {s: events_from_triggers(P1["trig_c"][s], H_1M[0], g1["N"], +1, lag=2) for s in SYMBOLS_1M}
    rl, ml = run_arm(sd1, costs1, evl, GATE_SCENARIO, g1)
    ol, _, _ = summarise(rl, ml, g1, f"   [N] +1min EXTRA LATENCY H{H_1M[0]}min cascade+taker")
    results["_family_1m"] = fam1
    results["_nested_control_1m"] = cmp1
    results["_1m_extras"] = dict(vol_only_no_taker={k: ov[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")},
                                 zero_cost={k: oz1[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")},
                                 extra_latency={k: ol[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_net_bp")})
    log("\n  1m by-quarter (H=30min cascade+taker):")
    period_table(fam1[f"FADE_1m_H{H_1M[0]}min_cascade_taker"], g1, "FADE_1m_H30min_cascade_taker / TYPICAL")
    log("\n  1m fluke check (drop best QUARTER):")
    fl1 = {}
    for label, (a, meta, ep) in arms1.items():
        fl1[label] = fluke_check(a, meta, ep, g1, label)
    results["_fluke_1m"] = fl1

    # =====================================================================================
    # VERDICT
    # =====================================================================================
    log("\n" + "=" * 110)
    log("BUG-CLASS CHECK REGISTER (what was specifically checked, and what was found)")
    log("=" * 110)
    log("[A]  LOOK-AHEAD in the expanding thresholds: asserted equal to np.percentile of bars [0,t) at "
        "4 spot bars, first finite threshold at the warm-up bar, and a future-perturbation test left "
        "every threshold up to the perturbation bar bit-identical. PASSED.")
    log(f"[A2] NON-CAUSAL TRAP measured, not assumed: full-sample thresholds give Sharpe "
        f"{diag['noncausal_thresholds']['sharpe']:+.3f} / PF {diag['noncausal_thresholds']['pf']:.3f} "
        f"({diag['noncausal_thresholds']['trades']} trades) vs causal {pri['sharpe']:+.3f} / {pri['pf']:.3f}.")
    log("[A3] EXECUTION LAG: asserted per event on every arm that entry == trigger + 1.")
    log("[B]  OFF-BY-ONE on the hold: asserted per event that exit - entry + 1 == H; exit is the close "
        "of bar t+H, i.e. the open of bar t+1+H on a continuous series.")
    log("[V]  NO-RE-ENTRY: asserted per symbol that no two positions overlap.")
    log(f"[S]  LOW-FILL TRAP measured: filling at the trigger bar's LOW would give Sharpe "
        f"{diag['low_fill_trap']['sharpe']:+.3f} / PF {diag['low_fill_trap']['pf']:.3f} / mean "
        f"{diag['low_fill_trap']['mean_net_bp']:+.1f} bp vs the honest {pri['mean_net_bp']:+.1f} bp.")
    log("[C]  FUNDING SIGN: (C1) three deterministic unit tests -- long pays / short receives a positive "
        "settlement; the entry-instant settlement is not charged while the exit-bar one is; entry and "
        "exit costs applied once each. (C4) flipped-sign arm, (C5) entry-bar convention, (C6) windfall "
        "settlements zeroed -- all reported. Post-crash funding is often NEGATIVE so the long fade "
        "frequently RECEIVES; that is sign-correct and disclosed, not asserted away.")
    log("[G]  FEE / SLIPPAGE SIGN: asserted no negative constant; entry multiplier >= exit multiplier.")
    log("[D]  CHERRY-PICKED WINDOW: full span used, by-year OOS, best year dropped; every parameter "
        "pre-registered; the q_ret x q_corr fan is reported and not used to select.")
    log("[E]  PLACEBOS: random-sign and random-trigger-hour, both at TYPICAL costs.")
    log("[P]  ENGINE NEUTRALITY: random-sign placebo at ZERO_COST asserted to centre on PF 1 / Sharpe 0.")
    log("[N]  EXECUTION LATENCY: bar-boundary gap measured at trigger bars; a strictly more conservative "
        "+1-bar-latency arm run at 1h and 1m.")
    log("[H]  BOOTSTRAP: block length 2/4/8 weeks; episode linkage 24/72/168 h; both bootstraps must agree.")
    log("[K]  CLUSTERING: trades chain-linked into cross-symbol episodes; ICC and design-effect N_eff reported; "
        "the episode-cluster bootstrap is a gate requirement, not a footnote.")
    log("[M]  MULTIPLICITY: 11 secondary arms in one Bonferroni family; nominal CIs shown alongside.")
    log("[Q]  ARITHMETIC vs GEOMETRIC: gap measured; geometric PF re-scored.")
    log("[I]  SURVIVORSHIP: the universe is coins still trading on Binance today; delisted coins are "
        "absent. That bias runs in the strategy's favour. Disclosed, not corrected.")
    log("[J]  PARTIAL FINAL YEAR: 2026 is Jan-Jul; flagged.")
    log("[O]  PROXIED INPUTS: LTCUSDT half-spread (75th pct of nine measured); LINK/NEAR/ARB/1000PEPE/XMR "
        "half-spreads from the same Roll estimator run on local 1m closes, calibrated on BTC/ETH; "
        "1m open := previous close. All disclosed.")
    log("[R]  REGIME / VOLUME TREND: the corroboration thresholds are expanding-window, so the pass rate "
        "drifts with secular volume; the per-year pass rate is tabulated above so the reader can see "
        "how the trigger's selectivity moved.")
    log("[K2] ICC BUG FOUND AND FIXED in this file's own first run: the ICC was first computed on 24h "
        "episodes and printed 0.00 / N_eff == n, while a direct pairwise check of SAME-HOUR cross-symbol "
        "trades gave corr 0.6. Different hours inside an episode are ~uncorrelated and diluted it. N_eff "
        "is now the design effect on same-trigger-bar clusters; the episode bootstrap never used the ICC.")
    log("[D2] DECAY / RECENT WINDOW: gate 4 re-run on 2024-2026 alone and 2021-2023 alone (not a "
        "pre-registered gate; added because the headline is strongly positive).")
    log("[N2] WORST-CASE EXECUTION: PESSIMISTIC costs AND +1h latency combined.")
    log("[W]  HOLD DECOMPOSITION: gross P&L by hold hour, to see whether the edge is a first-hour bounce.")
    log("[X]  VACUOUS-ARM DIAGNOSIS: the 1m taker filter's near-empty trigger set was traced to a "
        "population mismatch (bottom-1% imbalance bars are thin minutes, not crash minutes); a relaxed "
        "variant is reported as POST-HOC, never gate-eligible.")

    g4 = bool(pri["gate_pass"])
    g5 = bool(fluke[PRIMARY_ARM]["gate_pass"])
    clears = bool(g4 and g5)
    any_secondary_family = [k for k, v in {**family, **fam15, **fam1}.items() if v["family_ci"]["gate_pass"]]
    log("\n" + "=" * 110)
    log("VERDICT: " + ("CLEARS THE BAR" if clears else "DOES NOT CLEAR THE BAR"))
    log("=" * 110)
    log(f"  PRIMARY {PRIMARY_ARM} / {GATE_SCENARIO} (10 symbols, 1h, H=4)")
    log(f"    gate 4 (both 95% CI lows exclude breakeven, block AND episode): {'PASS' if g4 else 'FAIL'}  "
        f"[block {'PASS' if pri['gate_pass_block'] else 'FAIL'}, episode {'PASS' if pri['gate_pass_episode'] else 'FAIL'}]")
    log(f"    gate 5 (best calendar year dropped): {'PASS' if g5 else 'FAIL'}")
    log(f"    Sharpe {pri['sharpe']:+.3f}  95% CI block [{pri['sharpe_ci'][0]:+.3f}, {pri['sharpe_ci'][1]:+.3f}]  "
        f"episode [{pri['sharpe_ci_episode'][0]:+.3f}, {pri['sharpe_ci_episode'][1]:+.3f}]")
    log(f"    PF     {pri['pf']:.3f}  95% CI block [{pri['pf_ci'][0]:.3f}, {pri['pf_ci'][1]:.3f}]  "
        f"episode [{pri['pf_ci_episode'][0]:.3f}, {pri['pf_ci_episode'][1]:.3f}]")
    log(f"    trades {pri['trades']}, episodes {pri['episodes']}, N_eff {pri['n_eff']:.1f}, win {pri['win_rate']*100:.1f}%, "
        f"mean net {pri['mean_net_bp']:+.1f} bp, active {pri['active_frac']*100:.2f}% of hours, "
        f"active-only Sharpe {pri['active_only_sharpe']:+.3f}")
    log(f"  NESTED CONTROL {CONTROL_ARM}: Sharpe {ctl['sharpe']:+.3f} CI[{ctl['sharpe_ci'][0]:+.3f},{ctl['sharpe_ci'][1]:+.3f}], "
        f"PF {ctl['pf']:.3f} CI[{ctl['pf_ci'][0]:.3f},{ctl['pf_ci'][1]:.3f}], trades {ctl['trades']}, mean net {ctl['mean_net_bp']:+.1f} bp")
    log(f"  cascade beats control (trigger-level diff CI > 0 AND higher Sharpe): {beats}")
    for scen in COST_SCENARIOS:
        o = results[PRIMARY_ARM][scen]
        log(f"     {PRIMARY_ARM:26s} {scen:12s} gate {'PASS' if o['gate_pass'] else 'FAIL'}  Sharpe {o['sharpe']:+.3f} "
            f"PF {o['pf']:.3f} mean {o['mean_net_bp']:+.1f} bp" + ("  [diagnostic only]" if scen in NON_GRADEABLE else ""))
    log(f"  secondary arms passing the Bonferroni family gate: {any_secondary_family if any_secondary_family else 'none'}")
    rw = win[PRIMARY_ARM]["recent_2024_2026"]
    lat_p = diag["extra_latency_PESSIMISTIC"]
    lat_t = diag["extra_latency_TYPICAL"]
    log("\n  CAVEATS THAT DO NOT CHANGE THE PRE-REGISTERED VERDICT BUT MUST TRAVEL WITH IT:")
    log(f"    (1) MECHANISM: cascade arm beats the nested return-only control = {beats}. If False, the "
        f"pre-registered reading is 'plain extreme-hourly-move fade; nothing cascade-specific is "
        f"demonstrated' (trigger-level diff {cmp_['diff_bp']:+.1f} bp, CI [{cmp_['diff_ci_bp'][0]:+.1f},"
        f"{cmp_['diff_ci_bp'][1]:+.1f}]). The control itself: gate 4 {'PASS' if ctl['gate_pass'] else 'FAIL'}, "
        f"gate 5 {'PASS' if fluke[CONTROL_ARM]['gate_pass'] else 'FAIL'}.")
    log(f"    (2) DECAY: 2024-2026 alone -> gate 4 {'PASS' if rw['gate_pass'] else 'FAIL'} (Sharpe {rw['sharpe']:+.3f} "
        f"CI[{rw['sharpe_ci'][0]:+.3f},{rw['sharpe_ci'][1]:+.3f}], PF {rw['pf']:.3f} CI[{rw['pf_ci'][0]:.3f},"
        f"{rw['pf_ci'][1]:.3f}], {rw['trades']} trades); per-trade mean by year: "
        + ", ".join(f"{y}: {m:+.0f}" for y, m in yr_mean.items()) + " bp (portfolio-weighted).")
    log(f"    (3) EXECUTION: +1h latency at TYPICAL -> gate {'PASS' if lat_t['gate_pass'] else 'FAIL'} "
        f"(episode PF CI low {lat_t['pf_ci_episode'][0]:.3f}); +1h latency at PESSIMISTIC (worst case) -> "
        f"gate {'PASS' if lat_p['gate_pass'] else 'FAIL'} (Sharpe {lat_p['sharpe']:+.3f} CI[{lat_p['sharpe_ci'][0]:+.3f},"
        f"{lat_p['sharpe_ci'][1]:+.3f}], PF {lat_p['pf']:.3f} CI[{lat_p['pf_ci'][0]:.3f},{lat_p['pf_ci'][1]:.3f}]).")
    log(f"    (4) RESOLUTION: every 15m arm fails (costs eat a real-looking zero-cost edge); the 1m "
        f"mechanism arm is VACUOUS (mis-specified taker filter, {fam1[f'FADE_1m_H{H_1M[0]}min_cascade_taker']['trades']} "
        f"trades) and its return-only control is deeply negative at 1m.")
    log(f"    (5) CLUSTERING: {pri['trades']} trades = {pri['trigger_bars']} trigger hours = {pri['episodes']} "
        f"24h-episodes; same-hour cross-symbol ICC {pri['icc_same_bar']:.2f}, design-effect N_eff {pri['n_eff']:.0f}.")
    log(f"\n  WHICH FAILURE MODE? ZERO_COST diagnostic (funding still charged): Sharpe {z['sharpe']:+.3f} "
        f"CI[{z['sharpe_ci'][0]:+.3f},{z['sharpe_ci'][1]:+.3f}], PF {z['pf']:.3f} CI[{z['pf_ci'][0]:.3f},{z['pf_ci'][1]:.3f}], "
        f"mean {z['mean_net_bp']:+.1f} bp/trade; TYPICAL round-trip cost is ~{np.mean([sum(leg_costs('TYPICAL', costs[s])) for s in SYMBOLS_1H])*1e4:.1f} bp.")
    if np.isfinite(z["sharpe"]) and z["sharpe"] > 0 and z["pf"] > 1.0:
        if z["sharpe_ci"][0] > 0 and z["pf_ci"][0] > 1.0:
            if g4:
                log("  -> a raw pre-cost edge IS distinguishable from zero, and it SURVIVES the gate-scenario "
                    f"costs (mean {z['mean_net_bp']:+.1f} -> {pri['mean_net_bp']:+.1f} bp/trade after TYPICAL costs).")
            else:
                log("  -> a raw pre-cost edge IS distinguishable from zero; real costs are what destroys it.")
        else:
            log("  -> a raw pre-cost edge exists as a POINT ESTIMATE only; its own CIs straddle breakeven.")
    else:
        log("  -> NO raw pre-cost edge: unprofitable even at zero transaction cost.")

    results["_meta"] = dict(
        candidate="Reactive Liquidation-Cascade Fade (post-forced-flow liquidity-provision premium)",
        source="Garcia Seuma (2026), arXiv:2608.03616",
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        symbols_1h=SYMBOLS_1H, symbols_15m=SYMBOLS_15M, symbols_1m=SYMBOLS_1M,
        prereg=dict(q_ret=Q_RET, q_corr=Q_CORR, q_taker=Q_TAKER, min_bars=MIN_BARS, H_primary=H_PRIMARY,
                    H_secondary=H_SECONDARY, H_15m_bars=H_15M, H_1m_bars=H_1M, family_K=FAMILY_K,
                    alpha_family=ALPHA_FAMILY, link_hours=LINK_HOURS, boot_L_weeks=BOOT_L_WEEKS, boot_B=BOOT_B),
        fee_sources=FEE_SOURCES, cost_scenarios=COST_SCENARIOS, roll_halfspreads_1h=costs,
        assumed_gross_notional_usdt=ASSUMED_GROSS_NOTIONAL_USDT,
        gate_arm=f"{PRIMARY_ARM} / {GATE_SCENARIO}", gate4=g4, gate5=g5, beats_control=beats,
        recent_window_gate=bool(rw["gate_pass"]), worst_case_execution_gate=bool(lat_p["gate_pass"]),
        clears_bar=clears, elapsed_s=round(time.time() - t0, 1))
    JSON_PATH.write_text(json.dumps(results, indent=1, default=float))
    log(f"\nelapsed {time.time()-t0:.0f}s")
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"wrote {JSON_PATH} and {LOG_PATH}")


if __name__ == "__main__":
    main()
