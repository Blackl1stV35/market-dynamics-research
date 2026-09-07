#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TIME-SERIES MOMENTUM (L = 28 d lookback / H = 5 d hold) -- full-rigor empirical test
===================================================================================

CANDIDATE
    "Time-Series Momentum (28-day lookback / 5-day hold) under realistic frictions"
    Angle: crypto-specific momentum / trend-following (own-asset time series, NOT
    cross-sectional, no funding input, no event trigger).

SOURCE
    Han, Kang & Ryu (2023), "Time-Series and Cross-Sectional Momentum in the
    Cryptocurrency Market: A Comprehensive Analysis under Realistic Assumptions",
    SSRN working paper 4675565 (posted December 2023).
    Headline as given to this test: L = 28 d / H = 5 d, Sharpe 1.51 vs 0.84 buy-and-hold,
    15 bp/trade transaction-cost assumption.
    The paper's OWN central methodological warning -- that choosing (L, H) by best
    in-sample performance is itself a form of look-ahead bias -- is adopted here as a
    BINDING PRE-REGISTRATION CONSTRAINT (see "(L,H) IS FROZEN" below), not as a caveat.

    Diagnostic amendment: Grobys & Shahzad (2026), International Journal of Finance &
    Economics 31(2):2180-2193 -- crypto trend-strategy return series can have a tail
    index low enough that the variance (hence the Sharpe ratio) is not well defined.
    Implemented here as a MANDATORY Hill tail-index diagnostic on the realised strategy
    return series.  It is a rigor amendment, NOT a strategy, and is not tested as one.

    Subsumed candidate, folded in as a SECONDARY alternative-trend-definition arm rather
    than given its own slot: Detzel, Liu, Strauss, Zhou & Zhu (2021), Financial Management
    50(1):107-137 -- the P_t / MA_k(t) moving-average trend ratio.  Its one genuinely
    separate contribution -- the falsifiable claim that the effect DECAYS as the market
    matures -- is implemented as a required STRUCTURAL-BREAK TEST, since this test's
    2021-2026 window lies entirely after Detzel et al.'s pre-2021 sample.

MECHANISM
    Own-asset trend persistence: the SIGN of an asset's own trailing 28-day return
    predicts the SIGN of its next 5-day return, harvested by a very-low-turnover
    long/short position in that same asset.

EXTRACTED RULE (exactly as pre-registered; every element fixed before any result existed)
    BARS      Daily, UTC, built by resampling the on-disk 1 h closes to 1D-last.
              Verified: 2038 daily bars, 2021-01-01 .. 2026-07-31 (5.58 y).
    SIGNAL    At the close of day t:  r_L(t) = P_t / P_{t-28} - 1.
              Target position for the next holding block = sign(r_L(t)), +1 / -1 only,
              equal USD notional per symbol, no scaling by signal magnitude in the
              primary arm.  sign(0) -> hold the previous position (never fires in
              practice; asserted and counted).
    EXECUTION 1-bar lag.  The signal computed from the close of day t is EXECUTED at the
              close of day t+1.  The first return that position can earn is therefore the
              close(t+1) -> close(t+2) return, i.e. pos[j] = sign(r_L(j-2)).
              A runtime assertion enforces that no position at day j uses any price at a
              day index > j (in fact the realised bound is <= j-2; both are asserted).
    HOLD /    H = 5 days.  PRE-REGISTERED PRIMARY = the NON-OVERLAPPING construction:
    REBALANCE re-form only every 5th day; between re-formations the position is held
              unchanged and NO cost is charged unless the position actually changes.
              Formation days = {t : t >= L, (t - L) mod H == 0}; the block formed on day
              t occupies days t+2 .. t+H+1.  PRIMARY PHASE = the earliest eligible
              formation day (t = L); the other 4 phases are reported as a fan.
              The Jegadeesh-Titman OVERLAPPING construction (5 sub-portfolios of 1/5
              capital, offset one day each) is reported as a SECONDARY arm only.

(L,H) IS FROZEN AT (28, 5) -- the paper's own headline pair.  The primary arm may NOT
    sweep L or H, and no full-sample best-(L,H) scan is run even as a diagnostic headline
    (that is the exact bias the source paper warns about).  A WALK-FORWARD arm --
    re-select L in 1..56 and H in 1..10 at the start of each calendar year using ONLY data
    strictly before that year -- is run as an explicitly-labelled SECONDARY arm.

VENUE
    PRIMARY   Binance USDT-M perpetual futures.  A short leg is natively available, and
              funding is charged/credited on the held position at every real settlement
              (8 h for most symbols; SOLUSDT's history contains 4 h-interval stretches,
              which the date-bucketing handles automatically -- see load_symbol).
    SECONDARY Spot, long-only-plus-cash (a spot short needs a margin borrow).  A spot
              long/short arm IS run, charging the Binance cross-margin VIP-0 daily borrow
              rate sourced by this thread's funding-carry candidate on 2026-09-07.

COSTS -- charged ONLY on position CHANGES
    OPTIMISTIC / TYPICAL / PESSIMISTIC arms from this repo's existing measured cost model,
    plus a MAKER_FLOOR and a ZERO_COST arm reported SEPARATELY and never as a headline.
    GATE arm = perp / TYPICAL.

GATES (identical to the sibling FX project's; non-negotiable)
    1. strictly causal -- every fitted quantity uses only data available at decision time
    2. full available real-data span, real costs applied, no cost-free headline number
    3. OOS by calendar year 2021, 2022, 2023, 2024, 2025, 2026 (partial, through 07-31)
    4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor; eligible only
       if PF CI low > 1.0 AND Sharpe CI low > 0
    5. fluke check: drop the single best calendar year, must still clear gate 4
    6. explicit bug-class checks, each reported individually

WHAT IS REUSED vs. BUILT FRESH  (this thread's disclosure rule)
    REUSED AS DATA (not refetched, not re-derived):
      * applications/problem7_statarb_perpbasis/results/cost_model.json -- per-symbol
        measured Roll (1984) effective half-spreads (perp and spot legs), built
        2026-08-06 on 1-minute klines, re-verified against Binance's live published
        schedule on 2026-09-07 by this thread's funding-carry and cointegration runs.
      * data/crypto_perpbasis/<SYM>_funding.csv -- real Binance funding settlement
        history (row-exact verified 1086/1086 against Binance /fapi/v1/fundingRate by
        this thread's funding-carry candidate).
      * BORROW_DAILY_VIP0 -- Binance cross-margin VIP-0 dailyInterestRate table pulled
        2026-09-07 from the public unauthenticated margin VIP-spec endpoint by
        paper_candidate_funding_carry_delta_neutral.py.  Copied verbatim.
    REUSED, COPIED VERBATIM-WITH-ATTRIBUTION (logic byte-for-byte, copied rather than
    imported so this file is self-contained and its record shape is documented here) from
    applications/crypto_prop_trading/paper_candidate_abnormal_return_momentum.py:
      * the FEE_SOURCES documentation block and COST_SCENARIOS structure
      * leg_cost(), build_weeks() (including its datetime64-unit bug guard), agg(),
        sharpe_pf(), block_bootstrap(), by_year(), summarise(), build_records()
      * the "year of the first REAL bar in the week" fix in agg()/build_records(), which
        exists because taking the year from the UTC-Monday anchor created a phantom
        empty 2020 bucket that silently defeated the fluke check in an earlier file.
    REUSED as a funding CONVENTION (re-implemented on the daily grid, not copied):
      the funding sign convention and settlement -> bar mapping QC'd in
      paper_candidate_funding_carry_delta_neutral.py: a LONG perp PAYS when the funding
      rate is positive, so the return contribution is -pos * funding_rate.
    BUILT FRESH here: the entire daily-bar signal layer (1 h -> 1D-last resampling, the
      28-day trend sign, the non-overlapping / overlapping / walk-forward / MA-ratio
      position builders and their phase handling), the position-path P&L engine with
      change-only cost accounting and trade extraction from position runs, the Hill
      tail-index diagnostic, the structural-break test, the beta decomposition against
      buy-and-hold, and every bug-class diagnostic below.

PRIOR-ART / NON-RE-TREAD NOTE (checked, not assumed)
    * applications/problem7_statarb_{perpbasis,pinnedpair,realpair} contain NO momentum or
      trend-following work at all (grepped 2026-09-07: zero hits for momentum / trend).
      They are spread / mean-reversion mechanisms with their own NO-GO verdicts; nothing
      here re-derives or contradicts them.
    * The two momentum candidates already tested in THIS thread both died on TURNOVER,
      not on the absence of a trend:
        - "One-Day Abnormal-Return Momentum Continuation": 4 240 trades over this same
          span; primary arm Sharpe -0.294 CI[-1.089, +0.443], PF 0.926 CI[0.767, 1.125].
        - "Cross-Sectional Funding-Rate Momentum": 43.3 % mean turnover per 8 h interval,
          cost 3.84 M USDT vs funding 0.95 M USDT on its own results JSON.
      This candidate's cost geometry is ~2 orders of magnitude lighter (~14 round trips
      per symbol per YEAR), it is a different horizon (28 d signal / 5 d hold vs a 1-day
      event with a 24 h hold) and a different construction (own-asset time series vs
      cross-sectional rank).  That cost-geometry difference is the entire reason this is
      not a re-test of those two.
"""

import datetime as dt
import json
import pathlib
import time

import numpy as np
import pandas as pd
from scipy import stats as sps

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_tsm_28d_5d"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "tsm_28d_5d_log.txt"
JSON_PATH = RES / "tsm_28d_5d_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ================= PRE-REGISTRATION (fixed before any result existed) =================
# The candidate spec's Asset(s) line names exactly these nine.  LTCUSDT has perp + funding
# on disk but NO spot_1h, and is NOT in the measured cost model; it is therefore run only
# as a labelled 10-symbol ROBUSTNESS arm, never as the gate universe.
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "DOGEUSDT", "XRPUSDT",
           "SOLUSDT", "FILUSDT", "KNCUSDT", "THETAUSDT"]
SYMBOLS_PLUS_LTC = SYMBOLS + ["LTCUSDT"]

L_PREREG = 28            # lookback, days -- FROZEN, the paper's headline
H_PREREG = 5             # holding period, days -- FROZEN, the paper's headline
EXEC_LAG = 1             # signal at close(t) executes at close(t+1); first return is day t+2
PRIMARY_PHASE = 0        # earliest eligible formation day; the other 4 are a reported fan
N_PHASES = H_PREREG

# walk-forward SECONDARY arm grid (never touches the primary)
WF_L_GRID = list(range(1, 57))
WF_H_GRID = list(range(1, 11))
WF_FIRST_YEAR = 2022     # 2021 has no strictly-prior data, so it cannot be walk-forwarded

# MA-ratio SECONDARY arm (Detzel et al. 2021), P_t / MA_k(t) - 1
MA_K_PREREG = 28         # pre-registered to match L=28 for a like-for-like comparison
MA_K_FAN = [5, 10, 20, 28, 50, 100]   # sensitivity fan, REPORTED, never a headline

DAYS_PER_YEAR = 365      # crypto trades every calendar day
BARS_PER_YEAR = DAYS_PER_YEAR
BOOT_B = 5000
BOOT_L_WEEKS = 4         # primary moving-block length, in calendar weeks (28 daily bars)
BOOT_L_ALT = (2, 8, 13)
SEED = 20260907
PLACEBO_REPS = 500
HILL_TAIL_FRACS = (0.05, 0.10)

PRIMARY_ARM = "TSM_L28_H5_nonoverlap_phase0"
SECONDARY_ARM = "TSM_L28_H5_overlap_JT5"
GATE_SCENARIO = "TYPICAL"
GATE_VENUE = "perp"

# ------------------------------------------------------------------ cost model / fees
# REUSED VERBATIM (documentation block) from paper_candidate_abnormal_return_momentum.py,
# which in turn took it from paper_candidate_cointegration_pairs_rolling_refit.py.
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": ("https://www.binance.com/en/fee/schedule fetched 2026-09-07 by this "
                         "thread's funding-carry candidate: Regular User (VIP 0) spot "
                         "Maker/Taker = 0.100% / 0.100%, 'BNB 25% off' -> 0.075%/0.075%. "
                         "Used ONLY in the SECONDARY spot arms."),
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/fee/futureFee is login-gated (empty table on 2026-09-07). "
        "VIP-0 USDT-M rates 0.0200% maker / 0.0500% taker confirmed via Binance's own fee FAQ "
        "(support/faq/detail/360033544231) worked examples and via this repo's "
        "problem7_statarb_perpbasis/cost_model.py constants frozen 2026-08-06, re-verified by "
        "this thread's funding-carry and cointegration candidates on 2026-09-07. DISCLOSED as "
        "secondary-source confirmation, not a direct scrape of the gated table."),
    "bnb_discount": "25% spot / 10% USDM futures",
    "halfspread_source": ("applications/problem7_statarb_perpbasis/results/cost_model.json -- "
                          "Roll (1984) effective half-spread per leg per venue, measured on "
                          "1-minute klines from 14 days spanning 2021-01..2023-03, floored at "
                          "half a tick. Built 2026-08-06, reused here as DATA."),
    "funding_source": ("data/crypto_perpbasis/<SYM>_funding.csv -- real Binance funding "
                       "settlement history, 6117-6236 rows/symbol, charged bar-by-bar from "
                       "the actual settlement timestamps, never modelled or annualised."),
    "borrow_source": ("https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/list-all "
                      "(public, unauthenticated), pulled 2026-09-07 by "
                      "paper_candidate_funding_carry_delta_neutral.py, vipLevel '0' "
                      "dailyInterestRate. Charged on the SHORT SPOT leg only."),
    "paper_assumption_for_contrast": ("Han, Kang & Ryu (2023) assume a flat 15 bp per trade. "
                                      "This file's TYPICAL perp round trip is ~12-17 bp "
                                      "depending on symbol, i.e. broadly comparable, but it is "
                                      "charged on REAL measured per-symbol spreads and REAL "
                                      "funding rather than on a flat assumption."),
}

FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020
FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_SPOT_MAKER = 0.00100

# Assumed traded size: 100 000 USDT gross across 9 symbols => ~11 000 USDT per position.
# At that size the measured Roll half-spreads are, if anything, generous; the PESSIMISTIC
# arm's 2x multiplier brackets market impact on the thinner names (KNC, THETA, FIL).
ASSUMED_GROSS_NOTIONAL_USDT = 100_000

# REUSED (structure + arm definitions) from paper_candidate_abnormal_return_momentum.py.
COST_SCENARIOS = {
    "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, spot_fee=FEE_SPOT_TAKER_BNB, hs_mult=0.5,
                        note="VIP-0 taker with the BNB discount, half the measured Roll "
                             "half-spread (Roll on 1m bars is an UPPER bound on the quoted "
                             "spread)."),
    "TYPICAL":     dict(fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER, hs_mult=1.0,
                        note="VIP-0 USDT-M taker 0.050% (spot 0.100%) + the measured Roll "
                             "half-spread. PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER, hs_mult=2.0,
                        note="VIP-0 taker + 2x Roll half-spread, standing in for market "
                             "impact at the assumed size."),
    "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, spot_fee=FEE_SPOT_MAKER, hs_mult=0.0,
                        note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT gate-eligible. "
                             "Unlike a threshold-crossing entry, a scheduled 5-day rebalance "
                             "COULD in principle be worked passively, so this floor is less "
                             "unreasonable here than in the abnormal-return candidate -- but "
                             "it still assumes a 100% passive fill rate with no adverse "
                             "selection, which is not achievable, so it stays a FLOOR only."),
    "ZERO_COST":   dict(fee=0.0, spot_fee=0.0, hs_mult=0.0,
                        note="DIAGNOSTIC ONLY, NOT gate-eligible and never a headline: zero "
                             "transaction cost (real funding still charged). Its only purpose "
                             "is to separate 'a raw edge that costs eat' from 'no raw edge'."),
}
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]

# REUSED VERBATIM AS DATA from paper_candidate_funding_carry_delta_neutral.py.
BORROW_DAILY_VIP0 = {          # base asset -> daily interest rate (fraction)
    "BTC": 0.00001202,         # 0.44 %/yr
    "ETH": 0.00006048,         # 2.21 %/yr
    "DOGE": 0.00009321,        # 3.40 %/yr
    "XRP": 0.00009678,         # 3.53 %/yr
    "FIL": 0.00005258,         # 1.92 %/yr
    "THETA": 0.00009224,       # 3.37 %/yr
    "KNC": 0.00193157,         # 70.50 %/yr  <-- alone kills any short-KNC-spot construction
    "SOL": 0.00015181,         # 5.54 %/yr
    "BNB": 0.00008032,         # 2.93 %/yr
}

HOUR_MS = 3_600_000
DAY_MS = 86_400_000


# --------------------------------------------------------------------------- data
def load_symbol(sym: str, want_spot: bool = True) -> dict:
    """Daily UTC panel for one symbol, built from the on-disk hourly bars.

    Perp: the hourly grid is verified regular (3 600 000 ms everywhere), gap-free and
    00:00-aligned, so day j is exactly hourly bars [24j, 24j+24) and the daily close is the
    CLOSE of the 23:00 bar -- i.e. 1D-last, as the candidate spec requires.  All three
    facts are asserted, not assumed (BUG-CLASS [B]).

    Spot: the spot hourly series has real gaps (Binance spot maintenance windows), so it is
    resampled by UTC DATE with a last-observation close, and the per-day observation count
    is returned for inspection.

    Funding: every real settlement is bucketed by its UTC DATE and summed.  This is
    deliberately generic rather than assuming an 8 h grid: SOLUSDT's history contains
    4 h-interval stretches (settlement hours 0,2,4,...,18 appear in its CSV), and hard-coding
    3 settlements/day would silently drop half of them.  Day j's funding is the sum of every
    settlement timestamped inside UTC day j, which is exactly the set of settlements that
    occur in the window (close of day j-1, close of day j] -- the window over which the
    position pos[j] is held.  Sign convention (REUSED, QC'd in the funding-carry candidate):
    a LONG perp PAYS when the rate is positive, so the return contribution is
    -pos * funding_rate.
    """
    p = pd.read_csv(DATA / f"{sym}_perp_1h.csv")
    ts = p["open_time_ms"].to_numpy(np.int64)
    n_h = ts.size
    assert np.all(np.diff(ts) == HOUR_MS), f"{sym}: perp hourly grid has gaps/dupes"
    idx_h = pd.to_datetime(ts, unit="ms", utc=True)
    assert idx_h.hour[0] == 0 and idx_h.hour[-1] == 23, f"{sym}: perp grid not 00:00-aligned"
    assert n_h % 24 == 0, f"{sym}: {n_h} hourly bars is not a whole number of days"
    n_d = n_h // 24
    assert np.all(idx_h.hour.to_numpy() == np.tile(np.arange(24), n_d)), \
        f"{sym}: hour sequence is not a clean 0..23 repeat -- daily boundary unsafe"

    perp_close = p["close"].to_numpy(np.float64)[23::24].copy()
    day_ms = (ts[0::24]).copy()                       # 00:00 of each UTC day
    dates = pd.to_datetime(day_ms, unit="ms", utc=True).normalize()

    # ---- real funding, bucketed by UTC date
    f = pd.read_csv(DATA / f"{sym}_funding.csv")
    ft = f["funding_time_ms"].to_numpy(np.int64)
    fr = f["funding_rate"].to_numpy(np.float64)
    fday = (ft // DAY_MS) * DAY_MS
    fund = np.zeros(n_d)
    pos_i = pd.Index(day_ms).get_indexer(fday)
    ok = pos_i >= 0
    np.add.at(fund, pos_i[ok], fr[ok])
    n_settle_in_window = int(ok.sum())

    out = dict(sym=sym, day_ms=day_ms, dates=dates, close=perp_close, fund=fund, n=n_d,
               funding_settlements_used=n_settle_in_window,
               funding_settlements_total=int(ft.size))

    if want_spot:
        sp_path = DATA / f"{sym}_spot_1h.csv"
        if sp_path.exists():
            s = pd.read_csv(sp_path)
            sts = s["open_time_ms"].to_numpy(np.int64)
            sday = (sts // DAY_MS) * DAY_MS
            df = pd.DataFrame({"d": sday, "c": s["close"].to_numpy(np.float64),
                               "t": sts})
            df = df.sort_values("t")
            last = df.groupby("d")["c"].last()
            cnt = df.groupby("d")["c"].size()
            spot_close = np.full(n_d, np.nan)
            ii = pd.Index(day_ms).get_indexer(last.index.to_numpy())
            good = ii >= 0
            spot_close[ii[good]] = last.to_numpy()[good]
            out["spot_close"] = spot_close
            out["spot_days_missing"] = int(np.isnan(spot_close).sum())
            out["spot_min_bars_in_a_day"] = int(cnt.min())
        else:
            out["spot_close"] = None
    return out


def load_costs() -> dict:
    """Measured Roll (1984) half-spreads, reused AS DATA from problem7_statarb_perpbasis.

    LTCUSDT is not in that measured set (it is only used in the labelled 10-symbol
    robustness arm).  Rather than invent a number, its perp half-spread is PROXIED by the
    75th percentile of the nine measured ones -- deliberately conservative, since LTC is
    more liquid than FIL/KNC which sit above that percentile.  DISCLOSED here and in the log.
    """
    j = json.loads(COST_JSON.read_text())
    per = j["per_symbol"]
    hs_perp = {s: float(per[s]["hs_perp_used"]) for s in SYMBOLS if s in per}
    hs_spot = {s: float(per[s]["hs_spot_used"]) for s in SYMBOLS if s in per}
    proxy_p = float(np.percentile(list(hs_perp.values()), 75))
    proxy_s = float(np.percentile(list(hs_spot.values()), 75))
    for s in SYMBOLS_PLUS_LTC:
        hs_perp.setdefault(s, proxy_p)
        hs_spot.setdefault(s, proxy_s)
    return dict(perp=hs_perp, spot=hs_spot)


def build_weeks(day_ms: np.ndarray):
    """UTC-Monday-anchored calendar weeks over the DAILY grid.

    REUSED VERBATIM from paper_candidate_abnormal_return_momentum.py, including its
    datetime64-unit bug guard (pandas 3.x gives a datetime64[ms] index, so a bare
    .astype('int64') already yields MILLISECONDS; the //1e6 that would be right for [ns]
    silently mapped 2021-2026 into 1970 in an earlier file and wrecked the year split).
    """
    idx = pd.to_datetime(day_ms, unit="ms", utc=True)
    monday = (idx.normalize() - pd.to_timedelta(idx.weekday, unit="D"))
    wk_ms = monday.tz_convert("UTC").tz_localize(None).astype("datetime64[ms]").astype("int64")
    chk = pd.to_datetime(np.asarray(wk_ms)[:1], unit="ms", utc=True)
    assert 2000 <= int(chk.year[0]) <= 2100, f"week timestamp unit is wrong: {chk}"
    uniq = np.unique(wk_ms)
    week_of_bar = pd.Index(uniq).get_indexer(wk_ms)
    return uniq, week_of_bar


# --------------------------------------------------------------------------- signal
def trend_sign_tsm(close: np.ndarray, L: int) -> np.ndarray:
    """sign(P_t / P_{t-L} - 1), NaN before day L.  Uses only closes at t and t-L."""
    n = close.size
    s = np.full(n, np.nan)
    s[L:] = np.sign(close[L:] / close[:n - L] - 1.0)
    return s


def trend_sign_ma(close: np.ndarray, k: int) -> np.ndarray:
    """Detzel et al. (2021) alternative trend definition: sign(P_t / MA_k(t) - 1).

    MA_k(t) is the mean of the k closes ENDING AT AND INCLUDING day t, so the signal at the
    close of day t uses only prices up to day t -- same causality as trend_sign_tsm.
    """
    n = close.size
    ma = pd.Series(close).rolling(k).mean().to_numpy()
    s = np.full(n, np.nan)
    ok = ~np.isnan(ma)
    s[ok] = np.sign(close[ok] / ma[ok] - 1.0)
    return s


def build_positions(sig: np.ndarray, warmup: int, H: int, phase: int, lag: int = EXEC_LAG):
    """Non-overlapping H-day position path from a daily trend sign.

    Formation days: t >= warmup with (t - warmup - phase) mod H == 0.
    The block formed at the close of day t is EXECUTED at the close of day t+lag, so it
    occupies days t+lag+1 .. t+lag+H (its first earnable return is close(t+lag) ->
    close(t+lag+1)).

    Returns (pos, src) where src[j] is the LARGEST day index whose price was used to decide
    pos[j] (-1 where flat).  The caller asserts src[j] <= j - (lag+1) < j, which is the
    runtime no-look-ahead guarantee the spec demands.
    """
    n = sig.size
    pos = np.zeros(n)
    src = np.full(n, -1, np.int64)
    zero_sig = 0
    last = 0.0
    for t in range(warmup + phase, n, H):
        s = sig[t]
        if not np.isfinite(s):
            continue
        if s == 0.0:                 # sign(0): hold the previous position, never re-enter
            zero_sig += 1
            s = last
            if s == 0.0:
                continue
        a = t + lag + 1
        b = min(t + lag + H, n - 1)
        if a > n - 1:
            break
        pos[a:b + 1] = s
        src[a:b + 1] = t
        last = s
    return pos, src, zero_sig


def build_positions_overlap(sig: np.ndarray, warmup: int, H: int, lag: int = EXEC_LAG):
    """Jegadeesh-Titman overlapping construction: H sub-portfolios of 1/H capital, offset
    one day each.  Returned as a LIST of (pos, src) sub-books so that each sub-book keeps
    its own honest round-trip costs and its own trade list (the conservative, literal JT
    reading -- a real desk would net turnover ACROSS sub-books, which can only make costs
    lower; the netting saving is reported separately as a diagnostic)."""
    return [build_positions(sig, warmup, H, p, lag) for p in range(H)]


# --------------------------------------------------------------------------- engine
def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """One-way, one-leg all-in cost as a fraction of that leg's notional.
    REUSED VERBATIM from paper_candidate_abnormal_return_momentum.py."""
    return fee + hs_mult * hs


def run_position_path(pos: np.ndarray, ret: np.ndarray, fund: np.ndarray, c1: float,
                      funding_sign: float = 1.0, carry_rate: np.ndarray = None,
                      weight: float = 1.0):
    """Daily net return series + per-trade net returns for ONE symbol on ONE position path.

    Per-day net return (fraction of that symbol's notional):
        r[j] = pos[j] * ret[j]                       mark-to-market
             - pos[j] * funding_sign * fund[j]       funding: a LONG perp PAYS when >0
             - |pos[j] - pos[j-1]| * c1              cost, charged ONLY on a CHANGE
             - carry[j]                              optional borrow on a short spot leg
    plus a final liquidation cost |pos[n-1]| * c1 on the last day.

    TRADES are maximal runs of a constant non-zero position.  Each trade carries a full
    round trip: its opening leg (charged at bar a) and its closing leg (charged at bar b+1,
    or at the sample end).  Total cost over trades therefore equals total cost over bars
    exactly -- asserted by the caller.
    """
    n = pos.size
    prev = np.empty(n)
    prev[0] = 0.0
    prev[1:] = pos[:-1]
    turn = np.abs(pos - prev)
    cost = turn * c1
    cost[-1] += abs(pos[-1]) * c1                    # final liquidation
    fpay = pos * funding_sign * fund
    r = pos * ret - fpay - cost
    if carry_rate is not None:
        r = r - carry_rate
    r = r * weight

    # ---- trade extraction from position runs
    trades = []
    j = 0
    while j < n:
        if pos[j] == 0.0:
            j += 1
            continue
        a = j
        while j + 1 < n and pos[j + 1] == pos[a]:
            j += 1
        b = j
        s = pos[a]
        gross = float(np.sum(s * ret[a:b + 1] - s * funding_sign * fund[a:b + 1]))
        if carry_rate is not None:
            gross -= float(np.sum(carry_rate[a:b + 1]))
        net = gross - 2.0 * abs(s) * c1
        trades.append(dict(a=int(a), b=int(b), side=float(s), days=int(b - a + 1),
                           net=float(net * weight)))
        j += 1
    return r, trades, float(cost.sum() * weight), float(fpay.sum() * weight)


# --------------------------------------------------------------------------- statistics
# REUSED VERBATIM (agg / sharpe_pf / block_bootstrap / by_year / summarise / build_records)
# from paper_candidate_abnormal_return_momentum.py.  Record shape here:
#   {"n": daily bars in the week, "sum": sum of portfolio daily returns, "sumsq": sum of
#    squares, "trades": [{"net": per-trade net return}, ...] for trades EXITING in that
#    week, "wk_ms": UTC-Monday timestamp, "year": year of the first REAL bar in the week}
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
        wr = out["win_rate"] * 100 if np.isfinite(out["win_rate"]) else float("nan")
        log(f"  {label:44s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  trades {ntr:5d}  win {wr:5.1f}%  "
            f"annR {ann*100:+7.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a


def build_records(r_port, trades, week_of_bar, weeks, day_ms):
    """trades: list of (exit_bar_index, net).  Bucketed into the week the trade EXITS in.
    REUSED VERBATIM from paper_candidate_abnormal_return_momentum.py."""
    W = weeks.size
    n_bars = np.bincount(week_of_bar, minlength=W).astype(float)
    s = np.bincount(week_of_bar, weights=r_port, minlength=W)
    q = np.bincount(week_of_bar, weights=r_port ** 2, minlength=W)
    buckets = [[] for _ in range(W)]
    for x, net in trades:
        buckets[week_of_bar[x]].append({"net": float(net)})
    first_bar = np.full(W, -1, np.int64)
    for i in range(week_of_bar.size - 1, -1, -1):
        first_bar[week_of_bar[i]] = i
    yr_of_week = pd.to_datetime(day_ms[first_bar], unit="ms", utc=True).year.to_numpy()
    return [dict(n=float(n_bars[w]), sum=float(s[w]), sumsq=float(q[w]),
                 trades=buckets[w], wk_ms=int(weeks[w]), year=int(yr_of_week[w]))
            for w in range(W)]


# ------------------------------------------------------------------ portfolio assembly
def run_arm(panel, costs, pos_by_sym, scenario, week_of_bar, weeks, day_ms,
            syms, venue="perp", funding_sign=1.0, charge_funding=True, charge_borrow=False):
    """Equal-weighted portfolio over `syms`.  pos_by_sym[s] is either a single (pos, src)
    tuple or a LIST of such tuples (the JT sub-books), each of which gets 1/len(list) of
    that symbol's capital and keeps its own round-trip costs."""
    sc = COST_SCENARIOS[scenario]
    w = 1.0 / len(syms)
    n = panel[syms[0]]["n"]
    r_port = np.zeros(n)
    trades = []
    per_sym = {}
    cost_total = 0.0
    fund_total = 0.0
    gross_exp = np.zeros(n)
    net_exp = np.zeros(n)
    for s in syms:
        d = panel[s]
        if venue == "perp":
            px = d["close"]
            hs = costs["perp"][s]
            fee = sc["fee"]
            fund = d["fund"] if charge_funding else np.zeros(n)
        else:
            px = d["spot_close"]
            hs = costs["spot"][s]
            fee = sc["spot_fee"]
            fund = np.zeros(n)
        c1 = leg_cost(fee, hs, sc["hs_mult"])
        ret = np.zeros(n)
        ret[1:] = px[1:] / px[:-1] - 1.0
        books = pos_by_sym[s]
        if not isinstance(books, list):
            books = [books]
        sub_w = 1.0 / len(books)
        r_sym = np.zeros(n)
        c_sym = 0.0
        f_sym = 0.0
        tr_sym = []
        for (pos, _src, _z) in books:
            carry = None
            if charge_borrow:
                base = s[:-4]
                carry = np.where(pos < 0, BORROW_DAILY_VIP0[base] * np.abs(pos), 0.0)
            r, tr, c, fp = run_position_path(pos, ret, fund, c1, funding_sign=funding_sign,
                                             carry_rate=carry, weight=sub_w)
            r_sym += r
            c_sym += c
            f_sym += fp
            tr_sym.extend(tr)
            gross_exp += w * sub_w * np.abs(pos)
            net_exp += w * sub_w * pos
        # consistency: sum of per-trade nets must equal sum of daily nets (both include the
        # same total cost) -- asserted here every single arm, BUG-CLASS [F]
        lhs = float(r_sym.sum())
        rhs = float(sum(t["net"] for t in tr_sym))
        assert abs(lhs - rhs) < 1e-9 * max(1.0, abs(lhs)), \
            f"{s}/{scenario}: bar-sum {lhs} != trade-sum {rhs}"
        r_port += w * r_sym
        cost_total += w * c_sym
        fund_total += w * f_sym
        nets = np.array([t["net"] for t in tr_sym], float)
        for t in tr_sym:
            trades.append((t["b"], t["net"]))
        per_sym[s] = dict(trades=len(tr_sym),
                          net_sum=float(nets.sum()) if nets.size else 0.0,
                          win_rate=float((nets > 0).mean()) if nets.size else float("nan"),
                          mean_net_bp=float(nets.mean() * 1e4) if nets.size else float("nan"),
                          mean_hold_days=float(np.mean([t["days"] for t in tr_sym])) if tr_sym else float("nan"),
                          cost_frac_of_notional=float(c_sym),
                          long_day_frac=float(np.mean([np.mean(p > 0) for (p, _s, _z) in books])))
    recs = build_records(r_port, trades, week_of_bar, weeks, day_ms)
    return recs, dict(per_symbol=per_sym, r_port=r_port, cost_total=float(cost_total),
                      funding_total=float(fund_total), gross_exp=gross_exp, net_exp=net_exp)


# --------------------------------------------------------------------------- diagnostics
def hill_tail_index(x: np.ndarray, frac: float):
    """Hill (1975) estimator of the tail index alpha on |x|.

    alpha_hat = 1 / mean_{i<=k} log( X_(i) / X_(k+1) ), X_(1) >= X_(2) >= ... order stats.
    Asymptotic SE = alpha / sqrt(k).  alpha <= 2 => infinite variance => the Sharpe ratio is
    not a well-defined population quantity and the PF / bootstrap distribution must carry
    the verdict (Grobys & Shahzad 2026).
    """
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


def structural_break(by_year_dict, key):
    """Detzel et al. (2021)'s falsifiable decay claim: regress the per-year statistic on the
    calendar year and report the slope.  6 points, so this is a weak test by construction --
    reported with its p-value and never used to carry a verdict on its own."""
    ys = sorted(by_year_dict)
    v = [by_year_dict[y][key] for y in ys]
    ok = [(y, x) for y, x in zip(ys, v) if np.isfinite(x)]
    if len(ok) < 3:
        return dict(n=len(ok), slope=float("nan"), p=float("nan"))
    yy = np.array([o[0] for o in ok], float)
    xx = np.array([o[1] for o in ok], float)
    lr = sps.linregress(yy, xx)
    return dict(n=len(ok), years=[int(y) for y in yy], values=[float(x) for x in xx],
                slope_per_year=float(lr.slope), intercept=float(lr.intercept),
                r=float(lr.rvalue), p=float(lr.pvalue),
                decaying=bool(lr.slope < 0))


def main():
    t0 = time.time()
    R = {}
    log("=" * 104)
    log("TIME-SERIES MOMENTUM  L=28d / H=5d  (Han, Kang & Ryu 2023, SSRN 4675565)"
        " -- full-rigor test")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 104)

    # ---------------------------------------------------------------- [G] fee sanity
    assert FEE_PERP_TAKER > FEE_PERP_MAKER > 0 and FEE_SPOT_TAKER > 0
    assert abs(FEE_PERP_TAKER_BNB - FEE_PERP_TAKER * 0.9) < 1e-12
    assert abs(FEE_SPOT_TAKER_BNB - FEE_SPOT_TAKER * 0.75) < 1e-12
    assert COST_SCENARIOS["PESSIMISTIC"]["hs_mult"] > COST_SCENARIOS["TYPICAL"]["hs_mult"] \
        > COST_SCENARIOS["OPTIMISTIC"]["hs_mult"] > COST_SCENARIOS["ZERO_COST"]["hs_mult"] - 1e-12
    log("\n[fees] VIP-0 USDT-M 0.0200% maker / 0.0500% taker; spot 0.100%/0.100%; "
        "BNB 10% (perp) / 25% (spot).  Source block:")
    for k, v in FEE_SOURCES.items():
        log(f"   {k}: {v}")

    # ---------------------------------------------------------------- data
    log("\n[data] loading daily panels from the on-disk hourly bars ...")
    costs = load_costs()
    panel = {s: load_symbol(s, want_spot=(s != "LTCUSDT")) for s in SYMBOLS_PLUS_LTC}
    n = panel[SYMBOLS[0]]["n"]
    day_ms = panel[SYMBOLS[0]]["day_ms"]
    dates = panel[SYMBOLS[0]]["dates"]
    for s in SYMBOLS_PLUS_LTC:
        assert panel[s]["n"] == n and np.array_equal(panel[s]["day_ms"], day_ms), \
            f"{s}: daily grid differs from {SYMBOLS[0]}"
    weeks, week_of_bar = build_weeks(day_ms)
    log(f"   daily bars      : {n}  ({dates[0].date()} .. {dates[-1].date()}, "
        f"{n/365.25:.2f} y)")
    log(f"   calendar weeks  : {weeks.size}")
    log(f"   symbols (gate)  : {SYMBOLS}")
    log(f"   symbols (robust): +LTCUSDT (perp only, proxied half-spread)")
    for s in SYMBOLS_PLUS_LTC:
        d = panel[s]
        sp = ("spot_missing_days=%d min_bars_in_day=%d" %
              (d.get("spot_days_missing", -1), d.get("spot_min_bars_in_a_day", -1))
              ) if d.get("spot_close") is not None else "spot: N/A"
        log(f"   {s:10s} funding settlements used {d['funding_settlements_used']:5d}"
            f" / {d['funding_settlements_total']:5d} in file   {sp}")
    R["_data"] = dict(
        days=int(n), weeks=int(weeks.size),
        span=[str(dates[0]), str(dates[-1])],
        symbols_gate=SYMBOLS, symbols_robust=SYMBOLS_PLUS_LTC,
        funding_settlements={s: [panel[s]["funding_settlements_used"],
                                 panel[s]["funding_settlements_total"]]
                             for s in SYMBOLS_PLUS_LTC},
        halfspread_perp={s: costs["perp"][s] for s in SYMBOLS_PLUS_LTC},
        halfspread_spot={s: costs["spot"][s] for s in SYMBOLS})

    # per-symbol round-trip cost in bp, for the record
    rt_bp = {sc: {s: 2 * leg_cost(COST_SCENARIOS[sc]["fee"], costs["perp"][s],
                                  COST_SCENARIOS[sc]["hs_mult"]) * 1e4
                  for s in SYMBOLS} for sc in COST_SCENARIOS}
    log("\n[costs] perp ROUND-TRIP cost in bp of notional, per symbol:")
    for sc in ["OPTIMISTIC", "TYPICAL", "PESSIMISTIC", "MAKER_FLOOR"]:
        v = rt_bp[sc]
        log(f"   {sc:12s} min {min(v.values()):5.2f}  mean {np.mean(list(v.values())):5.2f}"
            f"  max {max(v.values()):5.2f} bp   " +
            " ".join(f"{s[:-4]}={v[s]:.2f}" for s in SYMBOLS))
    R["_roundtrip_bp"] = rt_bp

    # ---------------------------------------------------------------- signals
    log("\n[signal] building the FROZEN (L=28, H=5) trend sign, all phases ...")
    sig_tsm = {s: trend_sign_tsm(panel[s]["close"], L_PREREG) for s in SYMBOLS_PLUS_LTC}
    sig_ma = {s: trend_sign_ma(panel[s]["close"], MA_K_PREREG) for s in SYMBOLS_PLUS_LTC}

    pos_phase = {}
    for ph in range(N_PHASES):
        pos_phase[ph] = {s: build_positions(sig_tsm[s], L_PREREG, H_PREREG, ph)
                         for s in SYMBOLS_PLUS_LTC}

    # ------------------------------------------------- BUG-CLASS [A]: no look-ahead
    log("\n[bug-check A] runtime no-look-ahead assertion on every position path ...")
    a_viol = 0
    a_minslack = 10 ** 9
    for ph in range(N_PHASES):
        for s in SYMBOLS_PLUS_LTC:
            pos, src, _z = pos_phase[ph][s]
            live = pos != 0
            j = np.flatnonzero(live)
            # the price index actually used is src[j] (P_t) and src[j]-L (P_{t-L});
            # src[j] is the later of the two, so it is the binding constraint.
            assert np.all(src[j] < j), "LOOK-AHEAD: a position uses a price at a later day"
            slack = int(np.min(j - src[j]))
            a_minslack = min(a_minslack, slack)
            a_viol += int(np.sum(src[j] >= j))
    log(f"   violations (src_day >= position_day) : {a_viol}")
    log(f"   minimum realised lag (position_day - signal_day) : {a_minslack} days "
        f"(spec requires >= {EXEC_LAG+1})")
    assert a_minslack >= EXEC_LAG + 1
    R["_bug_A_lookahead"] = dict(violations=a_viol, min_lag_days=int(a_minslack),
                                 required_min_lag_days=EXEC_LAG + 1, passed=True)

    # ------------------------------------------------- BUG-CLASS [B]: off-by-one / engine
    log("\n[bug-check B] engine off-by-one + accounting on an ANALYTIC synthetic series ...")
    nB = 200
    g = 0.001
    px = np.exp(g * np.arange(nB))                      # strictly rising: sign is always +1
    retB = np.zeros(nB); retB[1:] = px[1:] / px[:-1] - 1.0
    fundB = np.zeros(nB)
    sB = trend_sign_tsm(px, L_PREREG)
    posB, srcB, _ = build_positions(sB, L_PREREG, H_PREREG, 0)
    c1B = 0.0005
    rB, trB, costB, _fB = run_position_path(posB, retB, fundB, c1B)
    first_live = int(np.flatnonzero(posB != 0)[0])
    exp_first = L_PREREG + EXEC_LAG + 1
    exp_gross = float(np.sum(retB[first_live:]))
    exp_cost = 2 * c1B * 1                              # one uninterrupted long: 1 round trip
    log(f"   first live day       : {first_live}  (expected {exp_first})")
    log(f"   trades               : {len(trB)}  (expected 1 -- sign never flips)")
    log(f"   gross sum(ret)       : {exp_gross:.10f}   engine gross: "
        f"{float(rB.sum()) + costB:.10f}")
    log(f"   cost charged         : {costB:.10f}  (expected {exp_cost:.10f})")
    assert first_live == exp_first, "off-by-one in the execution lag"
    assert len(trB) == 1
    assert abs(costB - exp_cost) < 1e-12, "cost is not exactly one round trip"
    assert abs((float(rB.sum()) + costB) - exp_gross) < 1e-12, "mark-to-market off-by-one"
    # flip test: an alternating synthetic sign must cost exactly 2 legs per flip
    posF = np.zeros(nB); posF[10:20] = 1.0; posF[20:30] = -1.0; posF[30:40] = 1.0
    _rF, trF, costF, _ = run_position_path(posF, np.zeros(nB), fundB, c1B)
    log(f"   flip test            : {len(trF)} trades, cost {costF:.10f} "
        f"(expected 3 trades, {6*c1B:.10f})")
    assert len(trF) == 3 and abs(costF - 6 * c1B) < 1e-12
    R["_bug_B_offbyone"] = dict(first_live_day=first_live, expected=exp_first,
                                trades=len(trB), cost=costB, expected_cost=exp_cost,
                                flip_trades=len(trF), flip_cost=costF, passed=True)

    # ------------------------------------------------- BUG-CLASS [C]: funding sign
    log("\n[bug-check C] funding sign convention ...")
    fmean = {s: float(panel[s]["fund"].sum() / (n / DAYS_PER_YEAR)) for s in SYMBOLS}
    log("   realised funding paid by a PERMANENT 1x LONG perp, annualised, per symbol:")
    for s in SYMBOLS:
        log(f"     {s:10s} {fmean[s]*100:+7.2f} %/yr  (positive = the long PAYS)")
    assert np.mean(list(fmean.values())) > 0, \
        "sanity: on 2021-2026 crypto perps the average funding rate is positive"
    R["_bug_C_funding"] = dict(annualised_funding_paid_by_long_pct={s: fmean[s] * 100
                                                                   for s in SYMBOLS},
                               convention="long perp PAYS when funding_rate > 0 -> "
                                          "return contribution is -pos * rate",
                               passed=True)

    # ---------------------------------------------------------------- PRIMARY ARM
    log("\n" + "=" * 104)
    log(f"PRIMARY ARM  {PRIMARY_ARM}   venue=perp   universe={len(SYMBOLS)} symbols   "
        f"gate scenario = {GATE_SCENARIO}")
    log("=" * 104)
    prim = {}
    prim_aux = {}
    prim_agg = {}
    for sc in COST_SCENARIOS:
        pos_by = {s: pos_phase[PRIMARY_PHASE][s] for s in SYMBOLS}
        recs, aux = run_arm(panel, costs, pos_by, sc, week_of_bar, weeks, day_ms, SYMBOLS)
        out, a = summarise(recs, f"perp/{sc}")
        out["cost_drag_ann_pct"] = aux["cost_total"] / (n / DAYS_PER_YEAR) * 100
        out["funding_drag_ann_pct"] = aux["funding_total"] / (n / DAYS_PER_YEAR) * 100
        out["mean_gross_exposure"] = float(aux["gross_exp"].mean())
        out["mean_net_exposure"] = float(aux["net_exp"].mean())
        out["per_symbol"] = aux["per_symbol"]
        prim[sc] = out
        prim_aux[sc] = aux
        prim_agg[sc] = a
    R[PRIMARY_ARM] = prim

    g_out = prim[GATE_SCENARIO]
    g_aux = prim_aux[GATE_SCENARIO]
    g_a = prim_agg[GATE_SCENARIO]
    log(f"\n   cost drag  (TYPICAL): {g_out['cost_drag_ann_pct']:+.3f} %/yr of gross notional")
    log(f"   funding drag(TYPICAL): {g_out['funding_drag_ann_pct']:+.3f} %/yr "
        f"(positive = the book PAID funding)")
    log(f"   mean gross exposure  : {g_out['mean_gross_exposure']:.4f}   "
        f"mean NET exposure: {g_out['mean_net_exposure']:+.4f}")
    log("\n   per-symbol (TYPICAL):")
    log(f"   {'symbol':10s} {'trades':>7s} {'rt/yr':>7s} {'win%':>6s} {'meanNet_bp':>11s} "
        f"{'holdD':>6s} {'longDayFrac':>12s} {'netSum%':>9s}")
    for s in SYMBOLS:
        p = g_out["per_symbol"][s]
        log(f"   {s:10s} {p['trades']:7d} {p['trades']/(n/365):7.1f} "
            f"{p['win_rate']*100:6.1f} {p['mean_net_bp']:11.1f} {p['mean_hold_days']:6.1f} "
            f"{p['long_day_frac']:12.3f} {p['net_sum']*100:+9.2f}")

    # ---------------------------------------------------------------- gate 3: OOS by year
    log("\n[gate 3] OOS by calendar year -- PRIMARY / perp / TYPICAL")
    log(f"   {'year':6s} {'weeks':>6s} {'days':>6s} {'trades':>7s} {'PnL%':>9s} "
        f"{'Sharpe':>8s} {'PF':>7s} {'annR%':>8s} {'win%':>6s}")
    for y, v in g_out["by_year"].items():
        log(f"   {y:<6d} {v['weeks']:6d} {v['bars']:6d} {v['trades']:7d} "
            f"{v['pnl']*100:+9.2f} {v['sharpe']:+8.3f} {v['pf']:7.3f} "
            f"{v['ann_return']*100:+8.2f} {v['win_rate']*100:6.1f}")
    yr_pos = sum(1 for v in g_out["by_year"].values() if np.isfinite(v["pf"]) and v["pf"] > 1.0)
    log(f"   years with PF > 1.0 : {yr_pos} / {len(g_out['by_year'])}")

    # ---------------------------------------------------------------- gate 5: fluke check
    log("\n[gate 5] fluke-window check -- drop the single BEST calendar year and re-clear")
    yrs = list(g_out["by_year"])
    best_y = max(yrs, key=lambda y: (g_out["by_year"][y]["pnl"]))
    keep = np.flatnonzero(g_a["yr"] != best_y)
    sh_f, pf_f, ann_f = sharpe_pf(g_a, keep)
    sl_f, sh_hi_f, pl_f, ph_f = block_bootstrap(g_a, BOOT_L_WEEKS, idx=keep)
    fluke_pass = bool(np.isfinite(sl_f) and np.isfinite(pl_f) and sl_f > 0 and pl_f > 1.0)
    log(f"   best year by PnL     : {best_y} (PnL {g_out['by_year'][best_y]['pnl']*100:+.2f}%)")
    log(f"   ex-{best_y}            : Sharpe {sh_f:+.3f} CI[{sl_f:+.3f},{sh_hi_f:+.3f}]  "
        f"PF {pf_f:.3f} CI[{pl_f:.3f},{ph_f:.3f}]  gate={'PASS' if fluke_pass else 'FAIL'}")
    # also drop the best year by SHARPE, in case they differ
    best_y_sh = max((y for y in yrs if np.isfinite(g_out["by_year"][y]["sharpe"])),
                    key=lambda y: g_out["by_year"][y]["sharpe"])
    keep2 = np.flatnonzero(g_a["yr"] != best_y_sh)
    sh_f2, pf_f2, _ = sharpe_pf(g_a, keep2)
    sl_f2, _, pl_f2, _ = block_bootstrap(g_a, BOOT_L_WEEKS, idx=keep2)
    log(f"   best year by Sharpe  : {best_y_sh} -> ex-{best_y_sh}: Sharpe {sh_f2:+.3f} "
        f"(CIlo {sl_f2:+.3f})  PF {pf_f2:.3f} (CIlo {pl_f2:.3f})")
    R["_fluke_check"] = dict(best_year_by_pnl=int(best_y), sharpe=sh_f,
                             sharpe_ci=[sl_f, sh_hi_f], pf=pf_f, pf_ci=[pl_f, ph_f],
                             ann_return=ann_f, passed=fluke_pass,
                             best_year_by_sharpe=int(best_y_sh),
                             ex_best_sharpe_year=dict(sharpe=sh_f2, sharpe_ci_low=sl_f2,
                                                      pf=pf_f2, pf_ci_low=pl_f2))

    # ------------------------------------- BUG-CLASS [D2]: concentration beyond the year gate
    # The calendar-year fluke gate is coarse.  A result can also be one WEEK or five TRADES.
    log("\n[bug-check D2] concentration -- is the whole result a handful of observations?")
    yr_pnl = {y: v["pnl"] for y, v in g_out["by_year"].items()}
    tot = sum(yr_pnl.values())
    log("   share of total P&L by year: " +
        "  ".join(f"{y}:{v/tot*100:+.1f}%" for y, v in yr_pnl.items()) +
        f"   (total {tot*100:+.1f}%)")
    flat_nets = []
    for s in SYMBOLS:
        d = panel[s]
        ret_s = np.zeros(n); ret_s[1:] = d["close"][1:] / d["close"][:-1] - 1.0
        c1 = leg_cost(COST_SCENARIOS[GATE_SCENARIO]["fee"], costs["perp"][s],
                      COST_SCENARIOS[GATE_SCENARIO]["hs_mult"])
        _r, tr, _c, _f = run_position_path(pos_phase[PRIMARY_PHASE][s][0], ret_s, d["fund"], c1)
        for t in tr:
            flat_nets.append((t["net"], s, int(t["b"])))
    flat_nets.sort(key=lambda z: -z[0])
    nets_arr = np.array([z[0] for z in flat_nets])
    gross_pos = nets_arr[nets_arr > 0].sum()
    for k in (1, 3, 5, 10, 20):
        log(f"   top {k:2d} trades = {nets_arr[:k].sum()/nets_arr.sum()*100:6.1f}% of NET P&L,"
            f" {nets_arr[:k].sum()/gross_pos*100:6.1f}% of GROSS winnings")
    log("   the 5 single largest trades: " + ", ".join(
        f"{z[1][:-4]} {z[0]*100:+.0f}% (exit {str(dates[z[2]].date())})" for z in flat_nets[:5]))
    # 12-month rolling Sharpe of the portfolio daily series
    rp_g = g_aux["r_port"]
    roll = pd.Series(rp_g).rolling(365)
    rs = (roll.mean() / roll.std() * np.sqrt(DAYS_PER_YEAR)).to_numpy()
    fin = np.isfinite(rs)
    log(f"   rolling 12-month Sharpe: min {np.nanmin(rs):+.2f}  median "
        f"{np.nanmedian(rs):+.2f}  max {np.nanmax(rs):+.2f}   "
        f"fraction of days with rolling Sharpe > 0: {np.mean(rs[fin] > 0)*100:.1f}%")
    R["_concentration"] = dict(
        pnl_share_by_year={str(y): float(v / tot) for y, v in yr_pnl.items()},
        top_trade_share_of_net={str(k): float(nets_arr[:k].sum() / nets_arr.sum())
                                for k in (1, 3, 5, 10, 20)},
        largest_trades=[dict(symbol=z[1], net_pct=float(z[0] * 100),
                             exit_date=str(dates[z[2]].date())) for z in flat_nets[:5]],
        rolling_12m_sharpe=dict(min=float(np.nanmin(rs)), median=float(np.nanmedian(rs)),
                                max=float(np.nanmax(rs)),
                                frac_days_positive=float(np.mean(rs[fin] > 0))))

    # ------------------------------------- BUG-CLASS [F2]: PF definition cross-check
    # The gate PF is TRADE-level, with trades bucketed into the week they EXIT.  A trade that
    # straddles a year boundary therefore lands wholly in the exit year's PF while its daily
    # returns split across both years -- which is why 2023 can show PnL > 0 with PF < 1.  The
    # FULL-SAMPLE PF is unaffected (only the two boundary trades of the whole sample matter,
    # and the opening one starts flat).  A DAILY-level PF is reported alongside as an
    # independent cross-check that the sign of the edge is not an artifact of bucketing.
    log("\n[bug-check F2] profit-factor definition cross-check")
    pf_daily = float(rp_g[rp_g > 0].sum() / -rp_g[rp_g < 0].sum())
    log(f"   trade-level PF (GATE definition) : {g_out['pf']:.4f}")
    log(f"   daily-bar-level PF (cross-check) : {pf_daily:.4f}")
    yr_days = dates.year.to_numpy()
    log("   by-year daily-level PF (immune to the exit-week bucketing artifact):")
    pf_daily_yr = {}
    for y in sorted(set(yr_days.tolist())):
        m2 = yr_days == y
        x = rp_g[m2]
        v = float(x[x > 0].sum() / -x[x < 0].sum()) if (x < 0).any() else float("inf")
        pf_daily_yr[int(y)] = v
        log(f"     {y}: daily PF {v:6.3f}   (trade-level PF was "
            f"{g_out['by_year'][y]['pf']:6.3f})")
    R["_pf_definition_crosscheck"] = dict(trade_level_pf=g_out["pf"], daily_level_pf=pf_daily,
                                          daily_pf_by_year=pf_daily_yr,
                                          note="trade-level PF buckets a trade wholly into its "
                                               "EXIT week, so year-level trade PF and year-level "
                                               "daily P&L can disagree at year boundaries; the "
                                               "full-sample PF is unaffected.")

    # ------------------------------------- funding decomposition (long vs short side)
    log("\n[economics] funding decomposition -- which side of the carry is the trend on?")
    f_long = f_short = 0.0
    d_long = d_short = 0
    for s in SYMBOLS:
        p = pos_phase[PRIMARY_PHASE][s][0]
        fu = panel[s]["fund"]
        f_long += float(np.sum(np.where(p > 0, p * fu, 0.0))) / len(SYMBOLS)
        f_short += float(np.sum(np.where(p < 0, p * fu, 0.0))) / len(SYMBOLS)
        d_long += int(np.sum(p > 0)); d_short += int(np.sum(p < 0))
    yrs_span = n / DAYS_PER_YEAR
    log(f"   long  days {d_long:6d} ({d_long/(d_long+d_short)*100:.1f}%): funding PAID "
        f"{f_long/yrs_span*100:+.2f} %/yr of book notional")
    log(f"   short days {d_short:6d} ({d_short/(d_long+d_short)*100:.1f}%): funding PAID "
        f"{f_short/yrs_span*100:+.2f} %/yr of book notional")
    log(f"   total funding drag {(f_long+f_short)/yrs_span*100:+.2f} %/yr vs transaction-cost "
        f"drag {g_out['cost_drag_ann_pct']:+.2f} %/yr -- funding, not commission, is this "
        f"strategy's dominant friction.")
    R["_funding_decomposition"] = dict(
        long_days=d_long, short_days=d_short,
        funding_paid_when_long_ann_pct=float(f_long / yrs_span * 100),
        funding_paid_when_short_ann_pct=float(f_short / yrs_span * 100),
        total_funding_drag_ann_pct=float((f_long + f_short) / yrs_span * 100),
        transaction_cost_drag_ann_pct=g_out["cost_drag_ann_pct"])

    # ------------------------------------- the honest post-fluke headline arm
    log(f"\n[post-fluke arm] the FROZEN rule re-run with the fluke year {best_y} removed, "
        f"all cost scenarios -- this is the honest 'would it have worked since then' number")
    exfl = {}
    for sc in COST_SCENARIOS:
        _o = prim[sc]
        _a = prim_agg[sc]
        kk = np.flatnonzero(_a["yr"] != best_y)
        s_, p_, an_ = sharpe_pf(_a, kk)
        sl_, sh_, pl_, ph_ = block_bootstrap(_a, BOOT_L_WEEKS, idx=kk)
        exfl[sc] = dict(sharpe=s_, sharpe_ci=[sl_, sh_], pf=p_, pf_ci=[pl_, ph_],
                        ann_return=an_,
                        gate_pass=bool(np.isfinite(sl_) and np.isfinite(pl_)
                                       and sl_ > 0 and pl_ > 1.0))
        log(f"   ex-{best_y} perp/{sc:12s} Sharpe {s_:+7.3f} CI[{sl_:+.3f},{sh_:+.3f}]  "
            f"PF {p_:6.3f} CI[{pl_:.3f},{ph_:.3f}]  annR {an_*100:+7.2f}%  "
            f"gate={'PASS' if exfl[sc]['gate_pass'] else 'FAIL'}")
    R["_post_fluke_arm"] = exfl

    # ---------------------------------------------------------------- block sensitivity
    log("\n[gate 4b] moving-block length sensitivity (primary / TYPICAL)")
    blk = {}
    for L in (BOOT_L_WEEKS,) + BOOT_L_ALT:
        sl, sh_hi, pl, ph = block_bootstrap(g_a, L)
        blk[f"L{L}w"] = dict(sharpe_ci=[sl, sh_hi], pf_ci=[pl, ph],
                             pass_=bool(np.isfinite(sl) and sl > 0 and np.isfinite(pl) and pl > 1))
        log(f"   block {L:2d} w  Sharpe CI[{sl:+.3f},{sh_hi:+.3f}]  PF CI[{pl:.3f},{ph:.3f}]"
            f"  {'PASS' if blk[f'L{L}w']['pass_'] else 'FAIL'}")
    R["_block_sensitivity"] = blk

    # ---------------------------------------------------------------- MANDATORY Hill
    log("\n[MANDATORY DIAGNOSTIC -- Grobys & Shahzad 2026] Hill tail index on the realised "
        "strategy return series")
    hill = {}
    rp = g_aux["r_port"]
    for fr in HILL_TAIL_FRACS:
        h = hill_tail_index(rp, fr)
        hill[f"portfolio_daily_top{int(fr*100)}pct"] = h
        log(f"   portfolio daily net, top {int(fr*100)}% tail: k={h['k']:4d}  "
            f"alpha={h['alpha']:.3f} +/- {h['se']:.3f}  CI[{h['ci'][0]:.3f},{h['ci'][1]:.3f}]"
            f"   variance-undefined NOT excluded: {h['variance_undefined_not_excluded']}")
    # per-symbol trend return series (the object the paper's Sharpe is computed on)
    for s in SYMBOLS:
        ret_s = np.zeros(n); ret_s[1:] = panel[s]["close"][1:] / panel[s]["close"][:-1] - 1.0
        pos_s = pos_phase[PRIMARY_PHASE][s][0]
        h = hill_tail_index(pos_s * ret_s, 0.05)
        hill[f"{s}_daily_top5pct"] = h
    log("   per-symbol trend-return alpha (top 5% tail): " +
        "  ".join(f"{s[:-4]}={hill[f'{s}_daily_top5pct']['alpha']:.2f}" for s in SYMBOLS))
    port_inf = any(hill[f"portfolio_daily_top{int(fr*100)}pct"]["variance_undefined_not_excluded"]
                   for fr in HILL_TAIL_FRACS)
    sym_inf = [s for s in SYMBOLS
               if hill[f"{s}_daily_top5pct"]["variance_undefined_not_excluded"]]
    _hill_msg = (
        ("PORTFOLIO series: alpha CI EXCLUDES 2 in both tail fractions, so the variance -- "
         "hence the Sharpe ratio -- IS a well-defined population quantity for the series the "
         "gate is computed on."
         if not port_inf else
         "PORTFOLIO series: alpha CI does NOT exclude 2 -- the Sharpe point estimate must be "
         "treated as UNRELIABLE; lean on the PF CI and the bootstrap distribution.") +
        f"  Per-SYMBOL series that cannot exclude infinite variance: {sym_inf}. "
        "Diversification across 9 symbols is what lifts the portfolio tail index above 2; the "
        "single-name Sharpes in this file are therefore the unreliable ones, not the "
        "portfolio Sharpe.")
    log(f"   => portfolio variance-undefined not excluded: {port_inf}")
    log(f"   => per-symbol series that cannot exclude infinite variance: {sym_inf}")
    log(f"   => {_hill_msg}")
    R["_hill_verdict"] = dict(portfolio_variance_undefined_not_excluded=bool(port_inf),
                              symbols_variance_undefined_not_excluded=sym_inf,
                              note=_hill_msg)
    R["_hill_tail_index"] = hill

    # ---------------------------------------------------------------- benchmark + beta
    log("\n[benchmark] equal-weighted LONG-ONLY buy-and-hold on the same 9 perps "
        "(real funding paid, one round trip, TYPICAL costs)")
    pos_bh = {}
    for s in SYMBOLS:
        p = np.ones(n); p[0] = 0.0
        pos_bh[s] = (p, np.full(n, -1, np.int64), 0)
    recs_bh, aux_bh = run_arm(panel, costs, pos_bh, "TYPICAL", week_of_bar, weeks, day_ms,
                              SYMBOLS)
    bh_out, bh_a = summarise(recs_bh, "BUY&HOLD perp/TYPICAL")
    R["_benchmark_buy_and_hold"] = bh_out
    # beta decomposition: is the strategy just levered beta?
    rb = aux_bh["r_port"]
    m = np.isfinite(rp) & np.isfinite(rb)
    lr = sps.linregress(rb[m], rp[m])
    alpha_ann = lr.intercept * DAYS_PER_YEAR
    log(f"   OLS  strat_daily = alpha + beta * bh_daily :  beta {lr.slope:+.4f}   "
        f"alpha {alpha_ann*100:+.2f} %/yr (t={lr.intercept/lr.intercept_stderr:+.2f})   "
        f"R2 {lr.rvalue**2:.3f}")
    # BUG FIX (found in this file's first run): rp - (intercept + beta*rb) has mean ZERO by
    # OLS construction, so its "Sharpe" is identically 0 and says nothing.  The beta-NEUTRAL
    # return series is rp - beta*rb -- the alpha must be KEPT, only the market leg removed.
    resid = rp - lr.slope * rb
    sh_resid = float(resid.mean() / resid.std() * np.sqrt(DAYS_PER_YEAR))
    log(f"   beta-neutralised (rp - beta*rb) Sharpe: {sh_resid:+.3f}")
    R["_beta_decomposition"] = dict(beta=float(lr.slope), alpha_ann_pct=float(alpha_ann * 100),
                                    alpha_t=float(lr.intercept / lr.intercept_stderr),
                                    r2=float(lr.rvalue ** 2), residual_sharpe=sh_resid,
                                    mean_net_exposure=g_out["mean_net_exposure"])

    # ---------------------------------------------------------------- structural break
    log("\n[structural break -- Detzel et al. 2021 decay claim] per-year statistic vs year")
    sb = dict(sharpe=structural_break(g_out["by_year"], "sharpe"),
              pf=structural_break(g_out["by_year"], "pf"),
              ann_return=structural_break(g_out["by_year"], "ann_return"))
    for k, v in sb.items():
        log(f"   {k:11s} slope/yr {v['slope_per_year']:+.4f}  r={v['r']:+.3f}  "
            f"p={v['p']:.3f}  decaying={v['decaying']}")
    # halves
    half_yr = 2024
    ih1 = np.flatnonzero(g_a["yr"] < half_yr)
    ih2 = np.flatnonzero(g_a["yr"] >= half_yr)
    for nm, ii in (("2021-2023", ih1), (f"{half_yr}-2026", ih2)):
        sh_h, pf_h, ann_h = sharpe_pf(g_a, ii)
        sl_h, _, pl_h, _ = block_bootstrap(g_a, BOOT_L_WEEKS, idx=ii)
        log(f"   half {nm:10s} Sharpe {sh_h:+.3f} (CIlo {sl_h:+.3f})  PF {pf_h:.3f} "
            f"(CIlo {pl_h:.3f})  annR {ann_h*100:+.2f}%")
        sb[f"half_{nm}"] = dict(sharpe=sh_h, sharpe_ci_low=sl_h, pf=pf_h, pf_ci_low=pl_h,
                                ann_return=ann_h)
    R["_structural_break"] = sb

    # ---------------------------------------------------------------- SECONDARY: phases
    log("\n[secondary] phase fan -- the 5 non-overlapping formation offsets (perp/TYPICAL)")
    phase_res = {}
    for ph in range(N_PHASES):
        pos_by = {s: pos_phase[ph][s] for s in SYMBOLS}
        recs, aux = run_arm(panel, costs, pos_by, "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS)
        o, a_ph = summarise(recs, f"phase {ph}" + (" (PRIMARY)" if ph == PRIMARY_PHASE else ""))
        # gate 5 must be applied to ANY arm that passes gate 4 -- otherwise a phase that clears
        # gate 4 on 2021 alone could be mis-read as a lead.
        by = max(o["by_year"], key=lambda y: o["by_year"][y]["pnl"])
        kk = np.flatnonzero(a_ph["yr"] != by)
        s5, p5, _ = sharpe_pf(a_ph, kk)
        sl5, sh5, pl5, ph5 = block_bootstrap(a_ph, BOOT_L_WEEKS, idx=kk)
        f5 = bool(np.isfinite(sl5) and np.isfinite(pl5) and sl5 > 0 and pl5 > 1.0)
        o["fluke_check"] = dict(best_year=int(by), sharpe=s5, sharpe_ci=[sl5, sh5],
                                pf=p5, pf_ci=[pl5, ph5], passed=f5)
        o["clears_both_gates"] = bool(o["gate_pass"] and f5)
        log(f"        -> gate5 ex-{by}: Sharpe {s5:+.3f} CI[{sl5:+.3f},{sh5:+.3f}]  "
            f"PF {p5:.3f} CI[{pl5:.3f},{ph5:.3f}]  gate5={'PASS' if f5 else 'FAIL'}  "
            f"BOTH GATES={'PASS' if o['clears_both_gates'] else 'FAIL'}")
        phase_res[ph] = o
    sh_all = [phase_res[p]["sharpe"] for p in phase_res]
    pf_all = [phase_res[p]["pf"] for p in phase_res]
    n_g4 = sum(1 for p in phase_res if phase_res[p]["gate_pass"])
    n_both = sum(1 for p in phase_res if phase_res[p]["clears_both_gates"])
    log(f"   phase dispersion: Sharpe {min(sh_all):+.3f}..{max(sh_all):+.3f} "
        f"(mean {np.mean(sh_all):+.3f})   PF {min(pf_all):.3f}..{max(pf_all):.3f} "
        f"(mean {np.mean(pf_all):.3f})")
    log(f"   phases passing gate 4 only: {n_g4}/{N_PHASES};  passing gate 4 AND gate 5: "
        f"{n_both}/{N_PHASES}")
    log("   READ THIS CAREFULLY: the formation PHASE is a pure nuisance parameter -- it "
        "carries no economic content, only which of 5 equivalent day-offsets the 5-day grid "
        f"starts on.  The gate-4 outcome nevertheless FLIPS across it ({n_g4}/{N_PHASES} pass, "
        "and the pre-registered phase 0 is the WORST of the five).  A Sharpe spread of "
        f"{max(sh_all)-min(sh_all):.3f} from a parameter with no economic content is LARGER "
        "than the distance from the gate boundary, which is itself decisive evidence that the "
        "gate-4 result here is noise-dominated, whichever side of the line it lands on.")
    R["_phase_fan"] = {str(k): v for k, v in phase_res.items()}
    R["_phase_fan_summary"] = dict(
        sharpe_min=float(min(sh_all)), sharpe_max=float(max(sh_all)),
        sharpe_mean=float(np.mean(sh_all)), pf_min=float(min(pf_all)),
        pf_max=float(max(pf_all)), pf_mean=float(np.mean(pf_all)),
        phases_passing_gate4=n_g4, phases_passing_both_gates=n_both,
        primary_phase_is_worst=bool(phase_res[PRIMARY_PHASE]["sharpe"] == min(sh_all)),
        note="nuisance-parameter dispersion exceeds the distance to the gate boundary")

    # ---------------------------------------------------------------- SECONDARY: JT overlap
    log("\n[secondary] Jegadeesh-Titman OVERLAPPING construction (5 sub-books of 1/5 capital)")
    ov_res = {}
    for sc in GRADEABLE + ["ZERO_COST"]:
        pos_by = {s: [pos_phase[ph][s] for ph in range(N_PHASES)] for s in SYMBOLS}
        recs, aux = run_arm(panel, costs, pos_by, sc, week_of_bar, weeks, day_ms, SYMBOLS)
        o, a_ov = summarise(recs, f"JT-overlap perp/{sc}")
        o["cost_drag_ann_pct"] = aux["cost_total"] / (n / DAYS_PER_YEAR) * 100
        o["mean_gross_exposure"] = float(aux["gross_exp"].mean())
        # gate 5 on every JT arm that passes gate 4 (this arm is the pre-registered SECONDARY,
        # so it gets the full two-gate treatment, not just the CI)
        by = max(o["by_year"], key=lambda y: o["by_year"][y]["pnl"])
        kk = np.flatnonzero(a_ov["yr"] != by)
        s5, p5, _ = sharpe_pf(a_ov, kk)
        sl5, sh5, pl5, ph5 = block_bootstrap(a_ov, BOOT_L_WEEKS, idx=kk)
        f5 = bool(np.isfinite(sl5) and np.isfinite(pl5) and sl5 > 0 and pl5 > 1.0)
        o["fluke_check"] = dict(best_year=int(by), sharpe=s5, sharpe_ci=[sl5, sh5],
                                pf=p5, pf_ci=[pl5, ph5], passed=f5)
        o["clears_both_gates"] = bool(o["gate_pass"] and f5)
        log(f"        -> gate5 ex-{by}: Sharpe {s5:+.3f} CI[{sl5:+.3f},{sh5:+.3f}]  "
            f"PF {p5:.3f} CI[{pl5:.3f},{ph5:.3f}]  gate5={'PASS' if f5 else 'FAIL'}  "
            f"BOTH GATES={'PASS' if o['clears_both_gates'] else 'FAIL'}")
        ov_res[sc] = o
        if sc == "TYPICAL":
            # netting diagnostic: what a real desk would pay trading the AGGREGATE position
            net_cost = 0.0
            for s in SYMBOLS:
                agg_pos = np.mean([pos_phase[ph][s][0] for ph in range(N_PHASES)], axis=0)
                prev = np.empty(n); prev[0] = 0.0; prev[1:] = agg_pos[:-1]
                c1 = leg_cost(COST_SCENARIOS[sc]["fee"], costs["perp"][s],
                              COST_SCENARIOS[sc]["hs_mult"])
                net_cost += (np.abs(agg_pos - prev).sum() + abs(agg_pos[-1])) * c1 / len(SYMBOLS)
            log(f"   cost drag: non-netted {o['cost_drag_ann_pct']:+.3f} %/yr vs netted "
                f"{net_cost/(n/DAYS_PER_YEAR)*100:+.3f} %/yr (the reported arm is the "
                f"conservative non-netted one)")
            ov_res["_netted_cost_drag_ann_pct"] = float(net_cost / (n / DAYS_PER_YEAR) * 100)
    R[SECONDARY_ARM] = ov_res

    # ---------------------------------------------------------------- SECONDARY: 10 symbols
    log("\n[secondary] 10-symbol universe (+LTCUSDT, perp only, PROXIED half-spread)")
    pos_by = {s: pos_phase[PRIMARY_PHASE][s] for s in SYMBOLS_PLUS_LTC}
    recs10, _ = run_arm(panel, costs, pos_by, "TYPICAL", week_of_bar, weeks, day_ms,
                        SYMBOLS_PLUS_LTC)
    o10, _ = summarise(recs10, "10-symbol perp/TYPICAL")
    R["_universe_10sym"] = o10

    # ---------------------------------------------------------------- SECONDARY: spot
    log("\n[secondary] SPOT venue")
    spot_res = {}
    pos_long_only = {}
    for s in SYMBOLS:
        p, sr, z = pos_phase[PRIMARY_PHASE][s]
        pos_long_only[s] = (np.maximum(p, 0.0), sr, z)
    recs_sp, aux_sp = run_arm(panel, costs, pos_long_only, "TYPICAL", week_of_bar, weeks,
                              day_ms, SYMBOLS, venue="spot", charge_funding=False)
    o_sp, _ = summarise(recs_sp, "spot LONG-ONLY+cash /TYPICAL")
    spot_res["long_only"] = o_sp
    recs_sl, aux_sl = run_arm(panel, costs, {s: pos_phase[PRIMARY_PHASE][s] for s in SYMBOLS},
                              "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS, venue="spot",
                              charge_funding=False, charge_borrow=True)
    o_sl, _ = summarise(recs_sl, "spot LONG/SHORT (VIP-0 borrow) /TYPICAL")
    spot_res["long_short_with_borrow"] = o_sl
    R["_spot_arms"] = spot_res

    # ---------------------------------------------------------------- SECONDARY: MA trend
    log("\n[secondary] alternative trend definition -- Detzel et al. (2021) P_t / MA_k(t), "
        f"pre-registered k={MA_K_PREREG}")
    pos_ma = {s: build_positions(sig_ma[s], MA_K_PREREG, H_PREREG, PRIMARY_PHASE)
              for s in SYMBOLS}
    for _s in SYMBOLS:
        pp, ss, _ = pos_ma[_s]
        jj = np.flatnonzero(pp != 0)
        assert np.all(ss[jj] <= jj - (EXEC_LAG + 1)), "MA arm violates the execution lag"
    recs_ma, _ = run_arm(panel, costs, pos_ma, "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS)
    o_ma, a_ma = summarise(recs_ma, f"MA-ratio k={MA_K_PREREG} perp/TYPICAL")
    ma_fan = {}
    for k in MA_K_FAN:
        pm = {s: build_positions(trend_sign_ma(panel[s]["close"], k), k, H_PREREG,
                                 PRIMARY_PHASE) for s in SYMBOLS}
        rm, _ = run_arm(panel, costs, pm, "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS)
        om, _ = summarise(rm, f"  MA k={k:3d} (sensitivity, never a headline)")
        ma_fan[k] = om
    # The MA arm is the ONLY arm in this file that passes gate 4, so it gets the same gate-5
    # fluke treatment -- otherwise a 2021-driven secondary arm could be mis-read as a lead.
    ma_best = max(o_ma["by_year"], key=lambda y: o_ma["by_year"][y]["pnl"])
    ma_keep = np.flatnonzero(a_ma["yr"] != ma_best)
    ma_sh, ma_pf, _ = sharpe_pf(a_ma, ma_keep)
    ma_sl, ma_shh, ma_pl, ma_ph = block_bootstrap(a_ma, BOOT_L_WEEKS, idx=ma_keep)
    ma_fluke_pass = bool(np.isfinite(ma_sl) and np.isfinite(ma_pl) and ma_sl > 0 and ma_pl > 1)
    log(f"   MA arm gate-5 fluke check: best year {ma_best} "
        f"(PnL {o_ma['by_year'][ma_best]['pnl']*100:+.1f}%) -> ex-{ma_best} Sharpe "
        f"{ma_sh:+.3f} CI[{ma_sl:+.3f},{ma_shh:+.3f}]  PF {ma_pf:.3f} "
        f"CI[{ma_pl:.3f},{ma_ph:.3f}]  gate={'PASS' if ma_fluke_pass else 'FAIL'}")
    _fan_sh = {k: v["sharpe"] for k, v in ma_fan.items()}
    log(f"   NOTE: the pre-registered k={MA_K_PREREG} is also the ARGMAX of the k fan "
        f"{_fan_sh} -- a pre-registered value landing on the fan maximum is exactly the "
        f"pattern a selection-luck 'PASS' produces, so this arm's gate-4 PASS is NOT treated "
        f"as evidence of an edge.")
    R["_ma_trend_arm"] = dict(prereg_k=o_ma, fan={str(k): v for k, v in ma_fan.items()},
                              fluke_check=dict(best_year=int(ma_best), sharpe=ma_sh,
                                               sharpe_ci=[ma_sl, ma_shh], pf=ma_pf,
                                               pf_ci=[ma_pl, ma_ph], passed=ma_fluke_pass),
                              prereg_k_is_fan_argmax=bool(
                                  MA_K_PREREG == max(_fan_sh, key=_fan_sh.get)))
    R["_ma_structural_break"] = structural_break(o_ma["by_year"], "sharpe")

    # ---------------------------------------------------------------- SECONDARY: walk-forward
    log("\n[secondary] WALK-FORWARD (L,H) -- re-selected each Jan 1 on STRICTLY PRIOR data "
        f"only, L in 1..{max(WF_L_GRID)}, H in 1..{max(WF_H_GRID)}")
    warm_max = max(WF_L_GRID) + EXEC_LAG + 1
    yr_of_day = dates.year.to_numpy()
    # pre-compute every (L,H) net daily portfolio series ONCE (TYPICAL costs)
    c1_by = {s: leg_cost(COST_SCENARIOS["TYPICAL"]["fee"], costs["perp"][s],
                         COST_SCENARIOS["TYPICAL"]["hs_mult"]) for s in SYMBOLS}
    ret_by = {}
    for s in SYMBOLS:
        rr = np.zeros(n); rr[1:] = panel[s]["close"][1:] / panel[s]["close"][:-1] - 1.0
        ret_by[s] = rr
    grid_series = {}
    grid_pos = {}
    for L in WF_L_GRID:
        sg = {s: trend_sign_tsm(panel[s]["close"], L) for s in SYMBOLS}
        for H in WF_H_GRID:
            rtot = np.zeros(n)
            pos_store = {}
            for s in SYMBOLS:
                pos, _sr, _z = build_positions(sg[s], L, H, 0)
                pos_store[s] = pos
                prev = np.empty(n); prev[0] = 0.0; prev[1:] = pos[:-1]
                rr = (pos * ret_by[s] - pos * panel[s]["fund"]
                      - np.abs(pos - prev) * c1_by[s]) / len(SYMBOLS)
                rtot += rr
            grid_series[(L, H)] = rtot
            grid_pos[(L, H)] = pos_store
    log(f"   grid built: {len(grid_series)} (L,H) combinations")
    wf_pos = {s: np.zeros(n) for s in SYMBOLS}
    wf_src = {s: np.full(n, -1, np.int64) for s in SYMBOLS}
    wf_choice = {}
    for Y in range(WF_FIRST_YEAR, int(yr_of_day[-1]) + 1):
        prior = np.flatnonzero((yr_of_day < Y) & (np.arange(n) >= warm_max))
        if prior.size < 180:
            continue
        best, bs = None, -np.inf
        for key, ser in grid_series.items():
            x = ser[prior]
            sd = x.std()
            if sd <= 0:
                continue
            sh = x.mean() / sd * np.sqrt(DAYS_PER_YEAR)
            if sh > bs:
                bs, best = sh, key
        wf_choice[Y] = dict(L=best[0], H=best[1], insample_sharpe=float(bs),
                            prior_days=int(prior.size))
        cur = np.flatnonzero(yr_of_day == Y)
        for s in SYMBOLS:
            wf_pos[s][cur] = grid_pos[best][s][cur]
        log(f"   {Y}: selected L={best[0]:2d} H={best[1]:2d} "
            f"(prior-only Sharpe {bs:+.3f} on {prior.size} days)")
    wf_by = {s: (wf_pos[s], wf_src[s], 0) for s in SYMBOLS}
    wf_days = np.flatnonzero(yr_of_day >= WF_FIRST_YEAR)
    recs_wf, aux_wf = run_arm(panel, costs, wf_by, "TYPICAL", week_of_bar, weeks, day_ms,
                              SYMBOLS)
    # restrict to the walk-forward era only
    wf_weeks = np.unique(week_of_bar[wf_days])
    recs_wf_era = [recs_wf[w] for w in wf_weeks]
    o_wf, _ = summarise(recs_wf_era, f"WALK-FWD (L,H) perp/TYPICAL {WF_FIRST_YEAR}+")
    # like-for-like: the FROZEN arm over the same era
    recs_prim_full, _aux2 = run_arm(panel, costs,
                                    {s: pos_phase[PRIMARY_PHASE][s] for s in SYMBOLS},
                                    "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS)
    o_prim_era, _ = summarise([recs_prim_full[w] for w in wf_weeks],
                              f"FROZEN (28,5) same era {WF_FIRST_YEAR}+ (like-for-like)")
    R["_walk_forward"] = dict(choices={str(k): v for k, v in wf_choice.items()},
                              arm=o_wf, frozen_same_era=o_prim_era)

    # ---------------------------------------------------------------- negative controls
    log("\n[negative control] placebo: random +/-1 signs on the SAME formation schedule "
        f"({PLACEBO_REPS} reps, so turnover geometry is held fixed)")
    rng = np.random.default_rng(SEED + 1)
    form_days = {}
    for s in SYMBOLS:
        pos, src, _ = pos_phase[PRIMARY_PHASE][s]
        form_days[s] = np.unique(src[src >= 0])
    pl_sh, pl_pf, pl_sh_x, pl_pf_x = [], [], [], []
    keep_x21 = np.flatnonzero(g_a["yr"] != best_y)      # same "drop the best year" mask
    for _ in range(PLACEBO_REPS):
        pb = {}
        for s in SYMBOLS:
            sg = np.full(n, np.nan)
            fd = form_days[s]
            sg[fd] = rng.choice([-1.0, 1.0], size=fd.size)
            pb[s] = build_positions(sg, L_PREREG, H_PREREG, PRIMARY_PHASE)
        rr, _aux = run_arm(panel, costs, pb, "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS)
        aa = agg(rr)
        sh_p, pf_p, _ = sharpe_pf(aa)
        if np.isfinite(sh_p):
            pl_sh.append(sh_p)
        if np.isfinite(pf_p):
            pl_pf.append(pf_p)
        sh_x, pf_x, _ = sharpe_pf(aa, keep_x21)
        if np.isfinite(sh_x):
            pl_sh_x.append(sh_x)
        if np.isfinite(pf_x):
            pl_pf_x.append(pf_x)
    pct_sh = float((np.array(pl_sh) < g_out["sharpe"]).mean() * 100)
    pct_pf = float((np.array(pl_pf) < g_out["pf"]).mean() * 100)
    pct_sh_x = float((np.array(pl_sh_x) < sh_f).mean() * 100)
    pct_pf_x = float((np.array(pl_pf_x) < pf_f).mean() * 100)
    log(f"   placebo Sharpe: mean {np.mean(pl_sh):+.3f}  p5 {np.percentile(pl_sh,5):+.3f}  "
        f"p95 {np.percentile(pl_sh,95):+.3f}   REAL {g_out['sharpe']:+.3f} "
        f"= {pct_sh:.1f}th pctile")
    log(f"   placebo PF    : mean {np.mean(pl_pf):.3f}   p5 {np.percentile(pl_pf,5):.3f}  "
        f"p95 {np.percentile(pl_pf,95):.3f}    REAL {g_out['pf']:.3f} "
        f"= {pct_pf:.1f}th pctile")
    log(f"   -- and the SAME placebo test with the fluke year {best_y} REMOVED (this is the "
        f"question the fluke check actually poses):")
    log(f"   placebo Sharpe ex-{best_y}: mean {np.mean(pl_sh_x):+.3f}  "
        f"p5 {np.percentile(pl_sh_x,5):+.3f}  p95 {np.percentile(pl_sh_x,95):+.3f}   "
        f"REAL {sh_f:+.3f} = {pct_sh_x:.1f}th pctile")
    log(f"   placebo PF     ex-{best_y}: mean {np.mean(pl_pf_x):.3f}   "
        f"p5 {np.percentile(pl_pf_x,5):.3f}  p95 {np.percentile(pl_pf_x,95):.3f}    "
        f"REAL {pf_f:.3f} = {pct_pf_x:.1f}th pctile")
    R["_placebo"] = dict(reps=PLACEBO_REPS, sharpe_mean=float(np.mean(pl_sh)),
                         sharpe_p5=float(np.percentile(pl_sh, 5)),
                         sharpe_p95=float(np.percentile(pl_sh, 95)),
                         pf_mean=float(np.mean(pl_pf)),
                         pf_p5=float(np.percentile(pl_pf, 5)),
                         pf_p95=float(np.percentile(pl_pf, 95)),
                         real_sharpe_percentile=pct_sh, real_pf_percentile=pct_pf,
                         ex_best_year=dict(
                             year=int(best_y),
                             sharpe_mean=float(np.mean(pl_sh_x)),
                             sharpe_p95=float(np.percentile(pl_sh_x, 95)),
                             pf_mean=float(np.mean(pl_pf_x)),
                             pf_p95=float(np.percentile(pl_pf_x, 95)),
                             real_sharpe=float(sh_f), real_pf=float(pf_f),
                             real_sharpe_percentile=pct_sh_x,
                             real_pf_percentile=pct_pf_x))

    log("\n[negative control] deliberate LOOK-AHEAD TRAP: the same rule but the position for "
        "day j uses sign(r_L(j)) itself (knows day j's own close).")
    trap = {}
    for s in SYMBOLS:
        sg = sig_tsm[s]
        p = np.zeros(n); sr = np.full(n, -1, np.int64)
        for t in range(L_PREREG, n, H_PREREG):
            if not np.isfinite(sg[t]):
                continue
            b = min(t + H_PREREG - 1, n - 1)
            p[t:b + 1] = sg[t]
            sr[t:b + 1] = t
        trap[s] = (p, sr, 0)
    recs_tr, _ = run_arm(panel, costs, trap, "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS)
    o_tr, _ = summarise(recs_tr, "LOOK-AHEAD TRAP (cheating, must be far better)")
    trap_ok = bool(o_tr["sharpe"] > g_out["sharpe"] + 0.10)
    log(f"   trap beats the causal arm by {o_tr['sharpe']-g_out['sharpe']:+.3f} Sharpe. "
        f"{'As expected -- the causal pipeline is NOT leaking.' if trap_ok else 'WARNING: the causal arm is suspiciously close to the cheating arm.'}")
    R["_lookahead_trap"] = dict(arm=o_tr, causal_sharpe=g_out["sharpe"],
                                trap_minus_causal=o_tr["sharpe"] - g_out["sharpe"],
                                separation_ok=trap_ok)

    log("\n[negative control] wrong-sign funding arm (funding_sign = -1) -- must move the "
        "P&L in the opposite direction by ~2x the funding drag")
    recs_wf2, aux_wf2 = run_arm(panel, costs,
                                {s: pos_phase[PRIMARY_PHASE][s] for s in SYMBOLS},
                                "TYPICAL", week_of_bar, weeks, day_ms, SYMBOLS,
                                funding_sign=-1.0)
    o_wsf, _ = summarise(recs_wf2, "WRONG-SIGN funding (diagnostic)")
    delta = o_wsf["total_pnl"] - g_out["total_pnl"]
    log(f"   PnL delta {delta*100:+.2f}%  vs 2x funding drag "
        f"{2*g_out['funding_drag_ann_pct']*(n/DAYS_PER_YEAR):+.2f}%  "
        f"(these must match; they are the same quantity computed two ways)")
    R["_wrong_sign_funding"] = dict(arm=o_wsf, pnl_delta_pct=float(delta * 100),
                                    expected_pct=float(2 * g_out["funding_drag_ann_pct"]
                                                       * (n / DAYS_PER_YEAR)))
    assert abs(delta * 100 - 2 * g_out["funding_drag_ann_pct"] * (n / DAYS_PER_YEAR)) < 1e-6

    log("\n[negative control] cost monotonicity across scenarios (must be strictly "
        "decreasing in cost)")
    order = ["ZERO_COST", "MAKER_FLOOR", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"]
    pnls = [prim[o]["total_pnl"] for o in order]
    for o, p in zip(order, pnls):
        log(f"   {o:12s} total PnL {p*100:+8.2f}%   Sharpe {prim[o]['sharpe']:+.3f}   "
            f"PF {prim[o]['pf']:.3f}")
    mono = all(pnls[i] > pnls[i + 1] for i in range(len(pnls) - 1))
    log(f"   strictly monotone decreasing in cost: {mono}")
    assert mono, "cost sign error: more cost did not reduce P&L"
    R["_cost_monotonicity"] = dict(order=order, total_pnl=[float(p) for p in pnls],
                                   monotone=mono)

    # ------------------------------------- BUG-CLASS [E]: universe / survivorship
    log("\n[bug-check E] universe construction and survivorship -- DISCLOSED, not cured")
    log("   The 9 gate symbols were fixed by the candidate spec, and every one of them was "
        "already listed on Binance USDT-M before 2021-01-01 (all have a complete 2038-day "
        "history from the first day of the sample), so there is no in-sample selection on "
        "returns and no backfill.  BUT the list is a 2026 SURVIVOR set: perps that were "
        "listed in 2021 and later delisted are absent from this desktop entirely.  For a "
        "LONG/SHORT trend rule the sign of that bias is not obvious a priori -- a delisted "
        "coin usually trends DOWN hard, which a short-side trend rule would have PROFITED "
        "from -- so survivorship here plausibly makes the reported result CONSERVATIVE "
        "rather than flattering.  It is disclosed either way; it cannot be fixed without a "
        "delisted-symbol archive that does not exist locally.")
    log("   Ex-ante-ness of (L,H): FROZEN at the source paper's published (28,5) before any "
        "number in this file existed.  No full-sample (L,H) scan was run; the only (L,H) "
        "search is the walk-forward arm, which uses strictly prior data and is labelled "
        "SECONDARY.")
    R["_bug_E_universe"] = dict(
        symbols_fixed_by_spec=True, all_listed_before_sample_start=True,
        survivorship="2026 survivor set; delisted 2021-era perps absent. Direction of bias "
                     "for a LONG/SHORT trend rule is plausibly conservative (delistings trend "
                     "down and the short side would have profited). Disclosed, not cured.",
        LH_frozen_ex_ante=True, full_sample_LH_scan_run=False)

    # ---------------------------------------------------------------- verdict
    gate4 = g_out["gate_pass"]
    gate5 = fluke_pass
    clears = bool(gate4 and gate5)
    log("\n" + "=" * 104)
    log("VERDICT")
    log("=" * 104)
    log(f"  GATE ARM        : {PRIMARY_ARM} / perp / {GATE_SCENARIO} / {len(SYMBOLS)} symbols")
    log(f"  Sharpe          : {g_out['sharpe']:+.4f}  95% CI [{g_out['sharpe_ci'][0]:+.4f}, "
        f"{g_out['sharpe_ci'][1]:+.4f}]")
    log(f"  Profit factor   : {g_out['pf']:.4f}  95% CI [{g_out['pf_ci'][0]:.4f}, "
        f"{g_out['pf_ci'][1]:.4f}]")
    log(f"  Annualised ret  : {g_out['ann_return']*100:+.2f} %/yr   trades {g_out['trades']}"
        f"  ({g_out['trades']/len(SYMBOLS)/(n/365):.1f} round trips / symbol / yr)")
    log(f"  gate 4 (both CI exclude breakeven) : {'PASS' if gate4 else 'FAIL'}   "
        f"[Sharpe CI low {g_out['sharpe_ci'][0]:+.4f} must be > 0; "
        f"PF CI low {g_out['pf_ci'][0]:.4f} must be > 1]")
    log(f"  gate 5 (fluke: drop best year)     : {'PASS' if gate5 else 'FAIL'}   "
        f"[ex-{best_y}: Sharpe {sh_f:+.3f} CI low {sl_f:+.3f}; PF {pf_f:.3f} CI low {pl_f:.3f}]")
    log(f"  CLEARS BAR      : {clears}")
    log("")
    log("  WHY IT FAILS, in one line: the cost geometry argument was CORRECT -- transaction "
        f"cost is only {g_out['cost_drag_ann_pct']:.2f} %/yr and ZERO_COST barely improves the "
        f"Sharpe ({prim['ZERO_COST']['sharpe']:+.3f} vs {g_out['sharpe']:+.3f}) -- so unlike "
        "this thread's two earlier momentum candidates this one did NOT die on turnover. It "
        f"dies because {best_y} contributes "
        f"{g_out['by_year'][best_y]['pnl']/tot*100:.0f}% of the entire P&L and the remaining "
        f"{len(g_out['by_year'])-1} years are indistinguishable from zero "
        f"(ex-{best_y} Sharpe {sh_f:+.3f}, PF {pf_f:.3f}, both CIs straddling breakeven).")

    # ---- the two-gate scoreboard over EVERY arm that was given a fluke check
    log("\n  TWO-GATE SCOREBOARD (an arm counts only if it clears gate 4 AND gate 5):")
    board = [("PRIMARY " + PRIMARY_ARM + " perp/TYPICAL", gate4, gate5)]
    for ph, o in phase_res.items():
        board.append((f"phase {ph} (nuisance offset)", o["gate_pass"], o["fluke_check"]["passed"]))
    for sc in GRADEABLE:
        o = ov_res[sc]
        board.append((f"SECONDARY JT-overlap perp/{sc}", o["gate_pass"],
                      o["fluke_check"]["passed"]))
    board.append(("SECONDARY MA-ratio k=28 perp/TYPICAL", o_ma["gate_pass"], ma_fluke_pass))
    for nm, g4_, g5_ in board:
        log(f"    {nm:48s} gate4={'PASS' if g4_ else 'FAIL'}  "
            f"gate5={'PASS' if g5_ else 'FAIL'}  ->  "
            f"{'CLEARS' if (g4_ and g5_) else 'does NOT clear'}")
    n_clear = sum(1 for _, a_, b_ in board if a_ and b_)
    log(f"    arms clearing BOTH gates: {n_clear} / {len(board)}   "
        f"(gate 4 alone: {sum(1 for _, a_, _b in board if a_)} / {len(board)})")
    log("    Every arm that clears gate 4 fails gate 5 on the SAME year, 2021. The gate-4 "
        "passes are not independent evidence -- they are the same 2021 P&L re-sliced.")
    R["_two_gate_scoreboard"] = dict(
        arms=[dict(arm=nm, gate4=bool(a_), gate5=bool(b_), clears=bool(a_ and b_))
              for nm, a_, b_ in board],
        n_clearing_both=n_clear, n_arms=len(board),
        n_clearing_gate4_only=sum(1 for _, a_, _b in board if a_))
    R["_verdict"] = dict(gate_arm=f"{PRIMARY_ARM}/perp/{GATE_SCENARIO}",
                         sharpe=g_out["sharpe"], sharpe_ci=g_out["sharpe_ci"],
                         pf=g_out["pf"], pf_ci=g_out["pf_ci"],
                         ann_return_pct=g_out["ann_return"] * 100,
                         trades=g_out["trades"],
                         round_trips_per_symbol_per_year=g_out["trades"] / len(SYMBOLS) / (n / 365),
                         gate4_ci=gate4, gate5_fluke=gate5, clears_bar=clears)

    R["_meta"] = dict(
        candidate="Time-Series Momentum (28-day lookback / 5-day hold) under realistic frictions",
        angle="Crypto-specific momentum/trend-following",
        source="Han, Kang & Ryu (2023), SSRN 4675565",
        diagnostic_amendment="Grobys & Shahzad (2026) IJFE 31(2):2180-2193 (Hill tail index)",
        subsumed_secondary="Detzel, Liu, Strauss, Zhou & Zhu (2021) FM 50(1):107-137 "
                           "(P_t/MA_k trend definition + market-maturity decay claim)",
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        fee_sources=FEE_SOURCES,
        cost_scenarios={k: {kk: vv for kk, vv in v.items()} for k, v in COST_SCENARIOS.items()},
        preregistration=dict(L=L_PREREG, H=H_PREREG, exec_lag=EXEC_LAG,
                             primary_phase=PRIMARY_PHASE, construction="non-overlapping",
                             gate_scenario=GATE_SCENARIO, gate_venue=GATE_VENUE,
                             symbols=SYMBOLS, boot_B=BOOT_B, boot_L_weeks=BOOT_L_WEEKS,
                             seed=SEED),
        assumed_gross_notional_usdt=ASSUMED_GROSS_NOTIONAL_USDT,
        elapsed_s=round(time.time() - t0, 1))

    JSON_PATH.write_text(json.dumps(R, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"wrote {LOG_PATH}")
    log(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
