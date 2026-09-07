#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CROSS-SECTIONAL CRYPTO SIZE / MOMENTUM / VOLUME FACTOR PREMIA -- full-rigor empirical test
=========================================================================================

CANDIDATE
    "Cross-Sectional Crypto Size / Momentum / Volume Factor Premia"
    Angle: cross-sectional crypto factor strategies (relative-ranking premia harvested
    market-neutral, NOT the single-asset time-series momentum already tested and rejected
    in this thread).

SOURCE
    Liu, Tsyvinski & Wu (2022), "Common Risk Factors in Cryptocurrency Returns",
    Journal of Finance 77(2); NBER WP 25882.  Their weekly cross-section (CoinMarketCap,
    2014-2018, coins with market cap > USD 1M) finds size (price / max price / market cap),
    1-4 week momentum and (negatively) dollar-volume characteristics priced, and 8-100 week
    momentum NOT priced; a 3-factor model CMKT / CSMB / CMOM spans the rest.

MECHANISM
    Relative-ranking premia across a broad coin cross-section: small / low-priced coins,
    recent (1-4 week) winners and low-dollar-volume coins earn higher SUBSEQUENT weekly
    returns than their opposites.  Harvested as Q5-minus-Q1 long/short quintile spreads.

EXTRACTED RULE (pre-registered; every element below was fixed before any number existed)
    UNIVERSE   All Binance USDT spot pairs from data.binance.vision MONTHLY 1d-kline archives,
               INCLUDING DELISTED SYMBOLS (survivorship-bias-free).  Stablecoin / fiat bases
               and leveraged tokens excluded (see fetch_vision_xsec.py).  A symbol enters the
               panel at its first archived bar and leaves at its last -- no listing-date
               look-ahead: at week w only bars with open_time <= the close of week w exist.
    WEEKS      Sunday 00:00 UTC boundaries on Binance's own UTC daily bars.  Ranking week w =
               the 7 daily bars Sun..Sat; its close is Saturday's close (= Sunday 00:00).
    ELIGIBLE   at week w: >= 4 completed prior weeks (weeks w-4..w-1 all 7 bars, week w all
               7 bars) AND trailing-4-week (28-day) MEDIAN daily quote volume >= USD 1M.
               DISCLOSED SUBSTITUTION: the paper's USD 1M MARKET-CAP floor is replaced by a
               USD 1M/day tradeable-liquidity floor (circulating-supply history is not
               obtainable without a paid key).  Rising floors 5M / 25M are reported.
               Every non-return characteristic is winsorised cross-sectionally at the
               1st / 99th percentile each week.
    EXECUTE    at the OPEN of the first daily bar after the ranking week closes (Sunday
               00:00 UTC, one-bar lag), hold exactly one week, exit at the open of the first
               bar of the following week.  A skip-one-day arm (Monday open -> Monday open)
               is run as a bid-ask-bounce robustness check.
    SORTS      each week, eligible coins -> 5 quintiles per characteristic; L/S = Q5 - Q1
               with the paper's sign:
                 SIZE   (long LOW,  short HIGH): PRC = week-end close; MAXPRC = max daily close
                 MOM    (long HIGH, short LOW):  1-, 2-, 3-, 4-week trailing cumulative return
                 VOLUME (long LOW,  short HIGH): weekly dollar volume; trailing-4-week std of
                                                 weekly dollar volume
    WEIGHTS    PRIMARY dollar-volume-weighted (winsorised ranking-week quote volume);
               equal-weighted robustness arm.  Market-cap-weighted: NOT RUN (no cap data).
    FACTORS    CMKT = dollar-volume-weighted return of every eligible coin (rf = 0);
               CSMB = PRC 5-1 (low minus high price); CMOM = MOM1 5-1.  3-factor spanning
               regressions with Newey-West (4-lag) t-stats.
    NEG.CTRL   8-, 16-, 50-, 100-week momentum sorts (the paper: INSIGNIFICANT).  If they show
               the same magnitude of "edge" as the 1-4 week sorts the pipeline is manufacturing
               the result and the candidate FAILS regardless of headline.
    SHORT LEG  a coin is shortable at week w only if a Binance USDT-M PERPETUAL on it existed
               for the whole holding week (Vision futures/um archive first / last day).  The
               short leg is then run on the perp with REAL funding credited/charged from the
               Vision fundingRate archive.  Variants: long-only; unrestricted short (DIAGNOSTIC
               ONLY -- not tradeable); cross-margin borrow at today's VIP-0 daily rates
               (anachronistic, disclosed).
    GATE ARMS  pre-registered as the paper's two factor legs, each on its own:
                 [GATE-CMOM] MOM1 5-1, DV-weighted, perp-restricted short, TYPICAL, USD 1M
                 [GATE-CSMB] PRC  5-1, DV-weighted, perp-restricted short, TYPICAL, USD 1M
               The candidate CLEARS only if at least one gate arm clears gate 4 AND gate 5
               AND the negative control does not reproduce the magnitude.  All other
               characteristic x weighting x short-mode x cost cells are a reported scoreboard.

GATES (identical to the sibling FX project's; non-negotiable)
    1. strictly causal (asserted at runtime: no characteristic at week w touches a bar after
       the close of week w; every portfolio member has >= 28 days of history before ranking)
    2. full available real-data span (2017-08 .. 2026-08), real costs, no cost-free headline
    3. OOS by CALENDAR YEAR (span ~9 years; year = year of the holding week's entry day)
    4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor of the WEEKLY net
       L/S return series; eligible only if PF CI low > 1.0 AND Sharpe CI low > 0
    5. fluke check: drop the single best calendar year, must still clear gate 4
    6. explicit bug-class checks, each reported individually (see BUG-CLASS sections)

WHAT IS REUSED vs. BUILT FRESH (this thread's disclosure rule)
    REUSED, COPIED VERBATIM-WITH-ATTRIBUTION from paper_candidate_tsm_28d_5d_han_kang_ryu.py
    (itself from paper_candidate_abnormal_return_momentum.py): FEE_SOURCES documentation
    block + COST_SCENARIOS structure, leg_cost(), agg(), sharpe_pf(), block_bootstrap(),
    by_year(), summarise(), hill_tail_index().  Only BARS_PER_YEAR is changed (52 weekly
    bars, not 365 daily) because the unit of observation here is one holding week.
    REUSED AS DATA: BORROW VIP-0 table, re-pulled 2026-09-08 from the same public endpoint
    the funding-carry candidate sourced on 2026-09-07 (470 assets; KNC 0.201 %/day).
    REUSED PATTERN (re-implemented): Roll(1984)-on-1m-klines half-spread estimator and its
    "<SYM>|<day>" cache layout from the stablecoin-depeg candidate, now per SYMBOL-YEAR.
    NEW CODE: fetch_vision_xsec.py (S3 listing + monthly-zip archive fetcher, spot / perp
    metadata / funding / Roll stages), and EVERYTHING in this file below the statistics
    block: the weekly Sunday-anchored panel, characteristics, quintile sorts, DV / EW
    weighting, drift-aware turnover costing, perp-feasibility short leg with funding,
    spanning regressions, negative control, liquidity-floor decay and all bug-class checks.
    PRIOR ART CHECKED: applications/problem7_statarb_* contain no cross-sectional sort or
    factor work (spread / mean-reversion mechanisms only); this thread's two earlier
    momentum candidates were single-asset time-series (rejected) and cross-sectional
    FUNDING-RATE momentum (rejected on turnover) -- neither is a size / price-momentum /
    volume characteristic sort, so nothing here re-derives or contradicts them.
"""

import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_xsec_vision"
SPOT_DIR = DATA / "spot_1d"
FUND_DIR = DATA / "um_funding"
SPOT_MANIFEST = DATA / "spot_manifest.json"
UM_META = DATA / "um_meta.json"
ROLL_CACHE = DATA / "roll_halfspread_cache.json"
BORROW_JSON = DATA / "borrow_vip0_2026-09-08.json"
OLD_FUND = ROOT / "data" / "crypto_perpbasis"
RES = HERE / "results_xsec_factors"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "xsec_factors_log.txt"
JSON_PATH = RES / "xsec_factors_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ================= PRE-REGISTRATION (fixed before any result existed) =================
FLOOR_PRIMARY = 1_000_000.0
FLOORS = (1_000_000.0, 5_000_000.0, 25_000_000.0)
MIN_PRIOR_WEEKS = 4
MIN_CROSS_SECTION = 10          # >= 2 coins per quintile, else the week is not formed
N_QUANTILES = 5
WINSOR = (1.0, 99.0)
CHARS = {                        # name -> (long_high?, family)
    "PRC": (False, "size"), "MAXPRC": (False, "size"),
    "MOM1": (True, "mom"), "MOM2": (True, "mom"), "MOM3": (True, "mom"), "MOM4": (True, "mom"),
    "VOL": (False, "volume"), "VOLSTD": (False, "volume"),
    "MOM8": (True, "negctrl"), "MOM16": (True, "negctrl"), "MOM50": (True, "negctrl"),
    "MOM100": (True, "negctrl"),
}
PAPER_CHARS = ["PRC", "MAXPRC", "MOM1", "MOM2", "MOM3", "MOM4", "VOL", "VOLSTD"]
NEG_CTRL = ["MOM8", "MOM16", "MOM50", "MOM100"]
GATE_ARMS = {"GATE-CMOM": "MOM1", "GATE-CSMB": "PRC"}
GATE_WEIGHTING = "DV"
GATE_SHORT_MODE = "perp"
GATE_SCENARIO = "TYPICAL"
BARS_PER_YEAR = 52               # weekly observations (changed from the daily harness's 365)
BOOT_B = 5000
BOOT_L_WEEKS = 4
BOOT_L_ALT = (2, 8, 13)
SEED = 20260908
HILL_TAIL_FRACS = (0.05, 0.10)
DAY_MS = 86_400_000

# ------------------------------------------------------------------ cost model / fees
# REUSED VERBATIM (structure) from paper_candidate_tsm_28d_5d_han_kang_ryu.py; every source
# re-checked live today and re-dated.
FEE_SOURCES = {
    "checked_utc": "2026-09-08",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": ("https://www.binance.com/en/fee/schedule fetched 2026-09-08 (WebFetch): "
                         "Regular User (VIP 0) Spot Maker/Taker = 0.100% / 0.100%; BNB 25% off "
                         "-> 0.07500% / 0.07500%.  Charged on the LONG (spot) leg and on the "
                         "margin-borrow short variant."),
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/support/faq/detail/360033544231 fetched 2026-09-08 "
        "(WebFetch): 'Maker fee 0.02%, Taker fee 0.05%' with the worked example "
        "'10,104 * 0.05% = 5.052 USDT' (taker) and '11,104 * 0.02% = 2.2208 USDT' (maker); "
        "BNB pays 10% off.  Consistent with this repo's frozen constants of 2026-08-06 and the "
        "2026-09-07 re-verification.  DISCLOSED DISCREPANCY: the fee/schedule page's futures "
        "block rendered an ambiguous row 'Standard / 0.095%' (and 0.07125% with BNB) whose "
        "product could not be identified from the scrape; the PESSIMISTIC arm therefore uses "
        "a 0.095% perp taker fee so that reading is bracketed rather than ignored."),
    "bnb_discount": "25% spot / 10% USDM futures",
    "halfspread_source": ("data/crypto_xsec_vision/roll_halfspread_cache.json -- Roll (1984) "
                          "effective half-spread on real 1-minute spot klines from "
                          "data.binance.vision, 3 days sampled per SYMBOL-YEAR, median per "
                          "symbol-year, fallback symbol-all-years median, then the global 75th "
                          "percentile; floored at 1 bp.  Measured 2026-09-08 by "
                          "fetch_vision_xsec.py stage 'roll'.  The perp leg uses the SPOT Roll "
                          "half-spread as a (conservative) proxy -- perps on the same coin are "
                          "typically tighter."),
    "funding_source": ("data/crypto_xsec_vision/um_funding/<SYM>.csv -- real Binance USDT-M "
                       "funding settlement history from the Vision futures/um/monthly/"
                       "fundingRate archive (every perp incl. delisted), credited per holding "
                       "week from the actual settlement timestamps (a SHORT RECEIVES when the "
                       "rate is positive).  Cross-checked row-exact against the thread's "
                       "earlier /fapi/v1/fundingRate pull for BTCUSDT."),
    "borrow_source": ("https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/list-all "
                      "(public, unauthenticated), pulled 2026-09-08, vipLevel '0' "
                      "dailyInterestRate for 470 assets.  TODAY's floating rates applied to a "
                      "2018-2026 backtest -- anachronistic, disclosed, used ONLY in the "
                      "margin-borrow short variant, never in a gate arm."),
    "paper_assumption_for_contrast": ("Liu, Tsyvinski & Wu (2022) report GROSS returns with no "
                                      "transaction cost, on CoinMarketCap prices (not a single "
                                      "venue), value-weighted by market cap."),
}
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_TAKER_SCHEDULE_ROW = 0.00095        # the ambiguous fee/schedule row, PESSIMISTIC only
FEE_PERP_MAKER = 0.00020
FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_SPOT_MAKER = 0.00100
HS_FLOOR = 0.0001

# Assumed traded size: USD 100k per leg.  At a USD 1M/day floor that is 10% of the THINNEST
# eligible coin's daily volume -- the PESSIMISTIC 2x half-spread stands in for impact there.
ASSUMED_NOTIONAL_PER_LEG_USDT = 100_000

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, spot_fee=FEE_SPOT_TAKER_BNB, hs_mult=0.5,
                        note="VIP-0 taker with the BNB discount, half the measured Roll "
                             "half-spread (Roll on 1m bars is an UPPER bound on the quoted "
                             "spread)."),
    "TYPICAL":     dict(fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER, hs_mult=1.0,
                        note="VIP-0 USDT-M taker 0.050% (spot 0.100%) + the measured Roll "
                             "half-spread. PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER_SCHEDULE_ROW, spot_fee=FEE_SPOT_TAKER, hs_mult=2.0,
                        note="0.095% perp taker (the ambiguous fee/schedule row) + 2x Roll "
                             "half-spread standing in for market impact at the assumed size."),
    "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, spot_fee=FEE_SPOT_MAKER, hs_mult=0.0,
                        note="VIP-0 MAKER, zero spread paid. NOT gate-eligible: assumes a 100% "
                             "passive fill of a weekly rebalance in thin alts."),
    "ZERO_COST":   dict(fee=0.0, spot_fee=0.0, hs_mult=0.0,
                        note="DIAGNOSTIC ONLY, never a headline: zero transaction cost (real "
                             "funding still credited).  Separates 'raw edge that costs eat' "
                             "from 'no raw edge', and is the paper-comparable GROSS number."),
}
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]


def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py."""
    return fee + hs_mult * hs


# --------------------------------------------------------------------------- statistics
# REUSED VERBATIM (agg / sharpe_pf / block_bootstrap / by_year / summarise / hill_tail_index)
# from paper_candidate_tsm_28d_5d_han_kang_ryu.py.  Record shape here: ONE record per formed
# holding week: {"n": 1, "sum": weekly net L/S return, "sumsq": its square, "trades":
# [{"net": the same weekly return}], "wk_ms": entry-day timestamp, "year": entry-day year}.
# PF is therefore the weekly-return profit factor (sum of positive weeks / sum of |negative|).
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
        log(f"  {label:56s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  wks {ntr:4d}  win {wr:5.1f}%  "
            f"annR {ann*100:+7.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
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


# =============================================================================== NEW CODE
# --------------------------------------------------------------------------- panel
def load_panel():
    """Daily UTC panel on a Sunday-aligned grid: D days x N symbols, NaN where absent.

    D is a multiple of 7 and row 0 is a Sunday, so calendar week w is EXACTLY rows
    [7w, 7w+7) and every weekly quantity is a reshape -- the Sunday-00:00-UTC boundary is
    therefore structural, not computed per bar (BUG-CLASS [C] asserts it anyway).
    """
    man = json.loads(SPOT_MANIFEST.read_text())
    syms = sorted(s for s, m in man.items() if not s.startswith("_") and m.get("n_rows", 0) > 0
                  and (SPOT_DIR / f"{s}.csv").exists())
    frames = {}
    first_ms = np.inf
    last_ms = -np.inf
    for s in syms:
        df = pd.read_csv(SPOT_DIR / f"{s}.csv")
        ts = df["open_time_ms"].to_numpy(np.int64)
        assert np.all(ts % DAY_MS == 0), f"{s}: a daily bar does not open at 00:00 UTC"
        assert np.all(np.diff(ts) > 0), f"{s}: unsorted / duplicate daily bars"
        frames[s] = df
        first_ms = min(first_ms, ts[0])
        last_ms = max(last_ms, ts[-1])
    d0 = pd.Timestamp(int(first_ms), unit="ms", tz="UTC")
    d1 = pd.Timestamp(int(last_ms), unit="ms", tz="UTC")
    # snap to Sunday on/before d0 and Saturday on/after d1  (pandas weekday: Mon=0 .. Sun=6)
    d0 = d0 - pd.Timedelta(days=(d0.weekday() + 1) % 7)
    d1 = d1 + pd.Timedelta(days=(5 - d1.weekday()) % 7)
    assert d0.weekday() == 6 and d1.weekday() == 5
    grid0 = int(d0.value // 1_000_000)
    D = int((d1 - d0).days) + 1
    assert D % 7 == 0
    N = len(syms)
    O = np.full((D, N), np.nan)
    C = np.full((D, N), np.nan)
    H = np.full((D, N), np.nan)
    QV = np.full((D, N), np.nan)
    first_idx = np.zeros(N, np.int64)
    last_idx = np.zeros(N, np.int64)
    for j, s in enumerate(syms):
        df = frames[s]
        ii = ((df["open_time_ms"].to_numpy(np.int64) - grid0) // DAY_MS).astype(np.int64)
        good = (df["close"].to_numpy(float) > 0) & (df["open"].to_numpy(float) > 0)
        ii, df = ii[good], df[good]
        O[ii, j] = df["open"].to_numpy(float)
        C[ii, j] = df["close"].to_numpy(float)
        H[ii, j] = df["high"].to_numpy(float)
        QV[ii, j] = df["quote_volume"].to_numpy(float)
        first_idx[j] = ii[0]
        last_idx[j] = ii[-1]
    day_ms = grid0 + DAY_MS * np.arange(D)
    dates = pd.to_datetime(day_ms, unit="ms", utc=True)
    return dict(syms=syms, O=O, C=C, H=H, QV=QV, first_idx=first_idx, last_idx=last_idx,
                day_ms=day_ms, dates=dates, D=D, N=N, W=D // 7, grid0=grid0,
                excluded=man.get("_excluded", {}))


def weekly_from_daily(P):
    """All weekly quantities by reshape.  Everything indexed [w, j] uses ONLY bars inside
    weeks <= w (causal by construction)."""
    W, N = P["W"], P["N"]
    C = P["C"].reshape(W, 7, N)
    O = P["O"].reshape(W, 7, N)
    QV = P["QV"].reshape(W, 7, N)
    fin = np.isfinite(C)
    nbars = fin.sum(1)
    # last finite close in the week
    rev_first = np.argmax(fin[:, ::-1, :], axis=1)           # position from the end
    last_pos = 6 - rev_first
    close_w = np.take_along_axis(C, last_pos[:, None, :], axis=1)[:, 0, :]
    close_w[nbars == 0] = np.nan
    # first / second finite open in the week
    finO = np.isfinite(O)
    first_pos = np.argmax(finO, axis=1)
    open_first = np.take_along_axis(O, first_pos[:, None, :], axis=1)[:, 0, :]
    open_first[finO.sum(1) == 0] = np.nan
    finO2 = finO.copy()
    np.put_along_axis(finO2, first_pos[:, None, :], False, axis=1)
    second_pos = np.argmax(finO2, axis=1)
    open_second = np.take_along_axis(O, second_pos[:, None, :], axis=1)[:, 0, :]
    open_second[finO2.sum(1) == 0] = np.nan
    with np.errstate(invalid="ignore"):
        maxc = np.nanmax(np.where(fin, C, -np.inf), axis=1)
    maxc[nbars == 0] = np.nan
    dv = np.nansum(np.where(np.isfinite(QV), QV, 0.0), axis=1)
    dv[nbars == 0] = np.nan
    # trailing-4-week median DAILY quote volume (28 days ending with the ranking week)
    med4 = np.full((W, N), np.nan)
    QVd = P["QV"]
    with _nowarn():
        for w in range(3, W):
            blk = QVd[7 * (w - 3): 7 * (w + 1)]
            cnt = np.isfinite(blk).sum(0)
            m = np.nanmedian(blk, axis=0)
            m[cnt < 28] = np.nan
            med4[w] = m
    return dict(nbars=nbars, close_w=close_w, open_first=open_first, open_second=open_second,
                maxc=maxc, dv=dv, med4=med4)


class _nowarn:
    def __enter__(self):
        import warnings
        self._c = warnings.catch_warnings()
        self._c.__enter__()
        warnings.simplefilter("ignore")
        return self

    def __exit__(self, *a):
        self._c.__exit__(*a)


def characteristics(Wk):
    """Ranking characteristics at week w from weekly quantities of weeks <= w only."""
    close_w, dv, nbars = Wk["close_w"], Wk["dv"], Wk["nbars"]
    W, N = close_w.shape
    ch = {"PRC": close_w.copy(), "MAXPRC": Wk["maxc"].copy(), "VOL": dv.copy()}
    for k in (1, 2, 3, 4, 8, 16, 50, 100):
        m = np.full((W, N), np.nan)
        m[k:] = close_w[k:] / close_w[:-k] - 1.0
        ch[f"MOM{k}"] = m
    vs = np.full((W, N), np.nan)
    for w in range(3, W):
        blk = dv[w - 3: w + 1]
        ok = np.isfinite(blk).all(0)
        vs[w, ok] = blk[:, ok].std(0, ddof=1)
    ch["VOLSTD"] = vs
    return ch


def eligibility(Wk, floor):
    """[w, j] True if the coin may be ranked at week w: ranking week and the 4 prior weeks all
    have 7 bars, and the trailing-28-day median daily quote volume >= floor."""
    nbars, med4, close_w = Wk["nbars"], Wk["med4"], Wk["close_w"]
    W, N = nbars.shape
    full = nbars == 7
    ok = np.zeros((W, N), bool)
    for w in range(MIN_PRIOR_WEEKS, W):
        ok[w] = full[w - MIN_PRIOR_WEEKS: w + 1].all(0) & (med4[w] >= floor) & np.isfinite(close_w[w])
    return ok


def holding_returns(P, Wk, lag):
    """Return earned by a position formed at the close of ranking week w and held through
    holding week h = w+1.  Indexed by HOLDING week h.
        lag 0: entry = first open of week h,   exit = first open of week h+1
        lag 1: entry = second open of week h,  exit = second open of week h+1
    If the exit bar does not exist the position is closed at the LAST finite close inside
    week h (terminal / delisting return -- never dropped, counted).  NaN only if the coin has
    no enterable bar in week h at all (counted as 'unenterable', earns 0 and costs 0).
    """
    W, N = Wk["nbars"].shape
    ent = Wk["open_first"] if lag == 0 else Wk["open_second"]
    ex = np.full((W, N), np.nan)
    ex[:-1] = ent[1:]
    terminal = np.isfinite(ent) & ~np.isfinite(ex)
    # last finite close inside week h
    C = P["C"].reshape(W, 7, N)
    fin = np.isfinite(C)
    last_pos = 6 - np.argmax(fin[:, ::-1, :], axis=1)
    last_close = np.take_along_axis(C, last_pos[:, None, :], axis=1)[:, 0, :]
    ex = np.where(terminal, last_close, ex)
    r = ex / ent - 1.0
    # classify terminal exits: true delisting (no later bar ever) vs a data gap
    last_idx = P["last_idx"]
    week_end_idx = 7 * np.arange(W)[:, None] + 6
    delisted = terminal & (last_idx[None, :] <= week_end_idx)
    gap = terminal & ~delisted
    return dict(r=r, terminal=terminal, delisted=delisted, gap=gap, entry=ent, exit=ex)


# --------------------------------------------------------------------------- perps / funding
def load_perp_meta(P):
    """Per spot symbol: perp first/last day index on the daily grid (or None)."""
    meta = json.loads(UM_META.read_text())
    syms = P["syms"]
    sset = set(syms)
    grid0 = P["grid0"]
    perp_of = {}
    for ps, m in meta.items():
        if ps.startswith("_") or "first_day_ms" not in m or "last_day_ms" not in m:
            continue
        target = None
        if ps in sset:
            target = ps
        else:
            base = ps[:-4]
            for pre in ("1000000", "1000", "1M"):
                if base.startswith(pre) and (base[len(pre):] + "USDT") in sset:
                    target = base[len(pre):] + "USDT"
                    break
        if target is None:
            continue
        f = int((m["first_day_ms"] - grid0) // DAY_MS)
        l = int((m["last_day_ms"] - grid0) // DAY_MS)
        if target in perp_of:                     # keep the earliest-listed perp
            if f >= perp_of[target][0]:
                continue
        perp_of[target] = (f, l, ps)
    return perp_of, meta


def perp_feasible(P, perp_of):
    """[h, j] True if a perp on coin j existed for the WHOLE holding week h."""
    W, N = P["W"], P["N"]
    ok = np.zeros((W, N), bool)
    fund_sym = {}
    for j, s in enumerate(P["syms"]):
        if s not in perp_of:
            continue
        f, l, ps = perp_of[s]
        h0 = int(np.ceil(f / 7))                 # first week whose Sunday >= perp first day
        h1 = (l - 6) // 7                        # last week whose Saturday <= perp last day
        if h1 >= h0:
            ok[h0: h1 + 1, j] = True
            fund_sym[j] = ps
    return ok, fund_sym


def load_funding(P, fund_sym):
    """Daily funding matrix Fd[d, j] = sum of settlement rates with calc_time in
    (00:00 of day d, 24:00 of day d]  -- i.e. the 00:00 settlement belongs to the PREVIOUS
    day, so a position entered at Sunday 00:00 open does NOT collect that instant's
    settlement but DOES collect the following Sunday's 00:00 settlement at exit.
    Holding-week funding = sum of Fd over the 7 days of week h."""
    D, N = P["D"], P["N"]
    Fd = np.zeros((D, N))
    grid0 = P["grid0"]
    n_rows = 0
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
    W = P["W"]
    Fw = Fd.reshape(W, 7, N).sum(1)
    return Fw, n_rows


def load_borrow(P):
    b = json.loads(BORROW_JSON.read_text())
    rate = np.full(P["N"], np.nan)
    for j, s in enumerate(P["syms"]):
        base = s[:-4]
        if base in b:
            rate[j] = float(b[base]["daily"])
    return rate


# --------------------------------------------------------------------------- half-spreads
def load_halfspreads(P):
    """hs[y][j] per symbol-year from the Roll cache (see FEE_SOURCES['halfspread_source'])."""
    cache = json.loads(ROLL_CACHE.read_text())
    per = {}
    for k, v in cache.items():
        s, d = k.split("|")
        per.setdefault(s, {}).setdefault(int(d[:4]), []).append(v)
    allvals = [v for v in cache.values() if v is not None]
    p75 = float(np.percentile(allvals, 75))
    years = sorted({int(k.split("|")[1][:4]) for k in cache})
    hs = {}
    n_sy = n_sy_direct = n_sym_fallback = n_global = 0
    for y in range(min(years), max(years) + 1):
        arr = np.full(P["N"], p75)
        for j, s in enumerate(P["syms"]):
            d = per.get(s, {})
            vals = [v for v in d.get(y, []) if v is not None]
            if vals:
                arr[j] = float(np.median(vals))
                n_sy_direct += 1
            else:
                allv = [v for yy in d.values() for v in yy if v is not None]
                if allv:
                    arr[j] = float(np.median(allv))
                    n_sym_fallback += 1
                else:
                    n_global += 1
            n_sy += 1
        hs[y] = np.maximum(arr, HS_FLOOR)
    return hs, dict(n_symbol_years=n_sy, direct=n_sy_direct, symbol_fallback=n_sym_fallback,
                    global_p75_fallback=n_global, global_p75_bp=p75 * 1e4,
                    n_valid_days=len(allvals), n_days=len(cache),
                    median_bp=float(np.median(allvals)) * 1e4)


# --------------------------------------------------------------------------- portfolio engine
def winsorize(x, lo=WINSOR[0], hi=WINSOR[1]):
    a, b = np.nanpercentile(x, [lo, hi])
    return np.clip(x, a, b)


def form_weights(vals, elig_idx, long_high, weighting, dvw):
    """Quintile sort on `vals` over eligible indices; returns (long_idx, long_w, short_idx,
    short_w) with weights summing to 1 inside each leg."""
    n = elig_idx.size
    order = np.argsort(vals, kind="stable")             # ascending
    ranks = np.empty(n, np.int64)
    ranks[order] = np.arange(n)
    q = (ranks * N_QUANTILES) // n                       # 0 .. 4, equal-count bins
    top = elig_idx[q == N_QUANTILES - 1]
    bot = elig_idx[q == 0]
    long_idx, short_idx = (top, bot) if long_high else (bot, top)

    def wts(idx):
        if weighting == "DV":
            w = dvw[idx].astype(float)
            w = np.where(np.isfinite(w) & (w > 0), w, 0.0)
            if w.sum() <= 0:
                w = np.ones(idx.size)
        else:
            w = np.ones(idx.size)
        return w / w.sum()
    return long_idx, wts(long_idx), short_idx, wts(short_idx)


def drift(prev_idx, prev_w, r_prev):
    """Previous target weights drifted by the realised holding returns (renormalised)."""
    if prev_idx is None or prev_idx.size == 0:
        return None, None
    g = prev_w * (1.0 + r_prev)
    tot = g.sum()
    if tot <= 0:
        return None, None
    return prev_idx, g / tot


def turnover_terms(new_idx, new_w, old_idx, old_w, hs_vec):
    """Sum |dw| and sum |dw|*hs over the union of old and new members."""
    if old_idx is None:
        T = float(new_w.sum())
        Hs = float((new_w * hs_vec[new_idx]).sum())
        return T, Hs
    keys = np.union1d(new_idx, old_idx)
    wn = np.zeros(keys.size)
    wo = np.zeros(keys.size)
    wn[np.searchsorted(keys, new_idx)] = new_w
    wo[np.searchsorted(keys, old_idx)] = old_w
    dw = np.abs(wn - wo)
    return float(dw.sum()), float((dw * hs_vec[keys]).sum())


def run_sort(P, Wk, ch, elig, HR, perp_ok, Fw, borrow_rate, hs_by_year, char, weighting,
             short_mode, lag_label):
    """One characteristic x weighting x short-mode cell.  Returns per-holding-week arrays
    (gross legs, funding, turnover terms) -- cost scenarios are applied afterwards."""
    long_high = CHARS[char][0]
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
        # a week that cannot be formed (or the sample end) closes whatever is still held; the
        # exit cost is charged into the LAST formed week's turnover terms (BUG-CLASS: costs
        # are charged both ways, never only on entry)
        if prev[0] is not None and out["h"]:
            hs_l = hs_by_year.get(int(yrs[7 * out["h"][-1]]), hs_by_year[max(hs_by_year)])
            out[Tk][-1] += float(prev[1].sum())
            out[Hk][-1] += float((prev[1] * hs_l[prev[0]]).sum())

    # last holding week is h = W-2, whose exit is the Sunday open of grid week W-1 (the final,
    # padded grid week never has a complete exit bar for anyone)
    for w in range(W - 2):
        h = w + 1
        e = np.flatnonzero(elig[w] & np.isfinite(vals_all[w]))
        if e.size < MIN_CROSS_SECTION:
            liquidate_into_last(prevL, "TL", "HL")
            liquidate_into_last(prevS, "TS", "HS")
            prevL = prevS = (None, None)
            continue
        vals = vals_all[w, e]
        dvw = np.full(N, np.nan)
        dvw[e] = winsorize(dv_all[w, e])
        if char in ("PRC", "MAXPRC", "VOL", "VOLSTD"):
            vals = winsorize(vals)
        li, lw, si, sw = form_weights(vals, e, long_high, weighting, dvw)
        hs_vec = hs_by_year.get(int(yrs[7 * h]), hs_by_year[max(hs_by_year)])

        # ---- long leg (spot)
        rl = r[h, li]
        unl = ~np.isfinite(rl)
        rl = np.where(unl, 0.0, rl)
        # unenterable coins earn 0 and are not traded: drop them from the weight vector
        li2, lw2 = li[~unl], lw[~unl]
        if lw2.sum() > 0:
            lw2 = lw2 / lw2.sum()
        TL, HL = turnover_terms(li2, lw2, prevL[0], prevL[1], hs_vec)
        rL = float((lw2 * rl[~unl]).sum()) if lw2.size else 0.0
        dl = HR["delisted"][h, li2]
        # drifted weights carried to the next rebalance.  A coin delisted during the week is
        # DELIBERATELY kept here with its terminal drifted weight: it is no longer eligible, so
        # its new weight is 0 and |0 - w_drift| * cost charges the forced liquidation, while
        # the cash it returned is redeployed (and that buy is charged too).
        prevL = drift(li2, lw2, rl[~unl])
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
        TS, HS = turnover_terms(si3, sw3, prevS[0], prevS[1], hs_vec) if (si3.size or prevS[0] is not None) else (0.0, 0.0)
        rS = float((sw3 * rs[~uns]).sum()) if sw3.size else 0.0
        fS = float((sw3 * Fw[h, si3]).sum()) if (sw3.size and short_mode == "perp") else 0.0
        bS = float((sw3 * borrow_rate[si3]).sum() * 7.0) if (sw3.size and short_mode == "margin") else 0.0
        ds = HR["delisted"][h, si3]
        prevS = drift(si3, sw3, rs[~uns])         # same delisting treatment as the long leg
        # ---- market (all eligible, DV-weighted, gross)
        re_ = r[h, e]
        okm = np.isfinite(re_)
        mw = dvw[e][okm]
        cm = float((mw * re_[okm]).sum() / mw.sum()) if mw.sum() > 0 else 0.0

        out["h"].append(h); out["year"].append(int(yrs[7 * h]))
        out["n_elig"].append(int(e.size)); out["n_long"].append(int(li2.size))
        out["n_short"].append(int(si3.size)); out["n_short_feas"].append(n_feas)
        out["rL"].append(rL); out["rS"].append(rS); out["fundS"].append(fS); out["borrowS"].append(bS)
        out["TL"].append(TL); out["HL"].append(HL); out["TS"].append(TS); out["HS"].append(HS)
        out["delist_L"].append(int(dl.sum())); out["delist_S"].append(int(ds.sum()))
        out["unent_L"].append(int(unl.sum())); out["unent_S"].append(int(uns.sum()))
        out["cmkt"].append(cm)
        out["delist_ret_L"].extend(rl[~unl][dl].tolist())
        out["delist_ret_S"].extend(rs[~uns][ds].tolist())
    # final liquidation of whatever is still held at the sample end (costs charged both ways)
    liquidate_into_last(prevL, "TL", "HL")
    liquidate_into_last(prevS, "TS", "HS")
    o = {k: (np.array(v) if k not in ("delist_ret_L", "delist_ret_S") else v) for k, v in out.items()}
    o["char"] = char; o["weighting"] = weighting; o["short_mode"] = short_mode; o["lag"] = lag_label
    return o


def net_series(o, scenario, short_on=True, long_on=True, charge_funding=True):
    """Weekly net L/S return for one cost scenario.  Long leg per USD 1 long notional, short
    leg per USD 1 short notional; L/S = long_net + short_net (the 5-1 spread convention)."""
    sc = COST_SCENARIOS[scenario]
    costL = sc["spot_fee"] * o["TL"] + sc["hs_mult"] * o["HL"]
    if o["short_mode"] == "margin":
        costS = sc["spot_fee"] * o["TS"] + sc["hs_mult"] * o["HS"]
    else:
        costS = sc["fee"] * o["TS"] + sc["hs_mult"] * o["HS"]
    long_net = o["rL"] - costL
    short_net = -o["rS"] + (o["fundS"] if charge_funding else 0.0) - costS - o["borrowS"]
    r = (long_net if long_on else 0.0) + (short_net if short_on else 0.0)
    return r, dict(costL=costL, costS=costS, long_net=long_net, short_net=short_net)


def records_from(o, r):
    return [dict(n=1.0, sum=float(x), sumsq=float(x * x), trades=[{"net": float(x)}],
                 wk_ms=int(h), year=int(y)) for x, h, y in zip(r, o["h"], o["year"])]


def fluke_check(recs, label):
    a = agg(recs)
    yrs = sorted(set(a["yr"].tolist()))
    pnl = {y: float(a["s"][a["yr"] == y].sum()) for y in yrs}
    best = max(pnl, key=pnl.get)
    idx = np.flatnonzero(a["yr"] != best)
    sh, pf, ann = sharpe_pf(a, idx)
    sl, shh, pl, ph = block_bootstrap(a, BOOT_L_WEEKS, idx=idx)
    passed = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
    tot = sum(pnl.values())
    log(f"  fluke[{label}]: drop best year {best} ({pnl[best]*100:+.1f}% of {tot*100:+.1f}% total "
        f"P&L) -> Sharpe {sh:+.3f} CI[{sl:+.3f},{shh:+.3f}]  PF {pf:.3f} CI[{pl:.3f},{ph:.3f}]  "
        f"{'PASS' if passed else 'FAIL'}")
    return dict(best_year=int(best), best_year_pnl=pnl[best], total_pnl=tot,
                share_of_total=(pnl[best] / tot if tot else float("nan")),
                sharpe_ex=sh, sharpe_ci_ex=[sl, shh], pf_ex=pf, pf_ci_ex=[pl, ph], passed=passed)


def nw_tstat(y, X=None, lags=4):
    y = np.asarray(y, float)
    if X is None:
        X = np.ones((y.size, 1))
    else:
        X = sm.add_constant(np.asarray(X, float), has_constant="add")
    m = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return m


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    R = {}
    log("=" * 108)
    log("CROSS-SECTIONAL CRYPTO SIZE / MOMENTUM / VOLUME FACTOR PREMIA "
        "(Liu, Tsyvinski & Wu 2022 JF) -- full-rigor test")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 108)

    # ---------------------------------------------------------------- fees
    assert FEE_PERP_TAKER > FEE_PERP_MAKER > 0 and FEE_SPOT_TAKER > 0
    assert abs(FEE_PERP_TAKER_BNB - FEE_PERP_TAKER * 0.9) < 1e-12
    assert abs(FEE_SPOT_TAKER_BNB - FEE_SPOT_TAKER * 0.75) < 1e-12
    log("\n[fees] spot VIP-0 0.100%/0.100%; USDT-M VIP-0 0.0200% maker / 0.0500% taker "
        "(PESSIMISTIC brackets the ambiguous 0.095% schedule row).  Source block:")
    for k, v in FEE_SOURCES.items():
        log(f"   {k}: {v}")

    # ---------------------------------------------------------------- data
    log("\n[data] loading the survivorship-bias-free Vision panel ...")
    P = load_panel()
    N, D, W = P["N"], P["D"], P["W"]
    log(f"   symbols {N}  (excluded at fetch: {len(P['excluded'])} stablecoin/fiat/leveraged)  "
        f"days {D}  ({P['dates'][0].date()} .. {P['dates'][-1].date()})  weeks {W}")
    n_delisted = int((P["last_idx"] < D - 7).sum())
    log(f"   symbols whose archive ENDS before the last week (delisted / suspended): {n_delisted}")
    Wk = weekly_from_daily(P)
    ch = characteristics(Wk)
    perp_of, um_meta = load_perp_meta(P)
    perp_ok, fund_sym = perp_feasible(P, perp_of)
    Fw, n_fund_rows = load_funding(P, fund_sym)
    borrow_rate = load_borrow(P)
    hs_by_year, hs_info = load_halfspreads(P)
    log(f"   perps mapped to spot symbols: {len(perp_of)} ; funding settlements loaded: {n_fund_rows}")
    log(f"   borrow rates (today's VIP-0) available for {int(np.isfinite(borrow_rate).sum())} bases")
    log(f"   Roll half-spreads: {hs_info}")
    xc = um_meta.get("_onboard_crosscheck", {})
    log(f"   perp first-day vs live onboardDate cross-check: {xc}")
    R["_data"] = dict(n_symbols=N, n_days=D, n_weeks=W, first_day=str(P["dates"][0].date()),
                      last_day=str(P["dates"][-1].date()), n_delisted=n_delisted,
                      n_perps_mapped=len(perp_of), funding_rows=n_fund_rows, halfspread=hs_info,
                      onboard_crosscheck=xc, excluded_at_fetch=len(P["excluded"]))

    elig = {f: eligibility(Wk, f) for f in FLOORS}
    HR0 = holding_returns(P, Wk, lag=0)
    HR1 = holding_returns(P, Wk, lag=1)
    ne = elig[FLOOR_PRIMARY].sum(1)
    yrs_w = P["dates"].year.to_numpy()[::7]
    log("\n[universe] eligible coins per week at the USD 1M floor, by year (mean / min / max):")
    for y in sorted(set(yrs_w.tolist())):
        v = ne[yrs_w == y]
        log(f"   {y}: {v.mean():6.1f} / {v.min():4d} / {v.max():4d}   weeks formed "
            f"(>= {MIN_CROSS_SECTION}): {(v >= MIN_CROSS_SECTION).sum()}/{v.size}")
    R["_universe_by_year"] = {int(y): dict(mean=float(ne[yrs_w == y].mean()),
                                            min=int(ne[yrs_w == y].min()),
                                            max=int(ne[yrs_w == y].max()))
                              for y in sorted(set(yrs_w.tolist()))}

    # ------------------------------------------------- BUG-CLASS [A]: survivorship
    log("\n[BUG-CLASS A] survivorship: a KNOWN-DELISTED symbol must be in the panel and ranked")
    syms = P["syms"]
    assert "BCCUSDT" in syms, "BCCUSDT (delisted 2018-11) missing from the panel"
    jb = syms.index("BCCUSDT")
    wks_bcc = np.flatnonzero(elig[FLOOR_PRIMARY][:, jb])
    yrs_bcc = sorted(set(yrs_w[wks_bcc].tolist()))
    log(f"   BCCUSDT: bars {P['first_idx'][jb]}..{P['last_idx'][jb]} "
        f"({P['dates'][P['first_idx'][jb]].date()} .. {P['dates'][P['last_idx'][jb]].date()}), "
        f"eligible in {wks_bcc.size} weeks, years {yrs_bcc}")
    assert wks_bcc.size > 0 and 2018 in yrs_bcc, "BCCUSDT never eligible in 2018"
    for s in ("VENUSDT", "WAVESUSDT", "LUNAUSDT", "FTTUSDT"):
        if s in syms:
            j = syms.index(s)
            log(f"   {s}: {P['dates'][P['first_idx'][j]].date()} .. "
                f"{P['dates'][P['last_idx'][j]].date()}  eligible weeks "
                f"{int(elig[FLOOR_PRIMARY][:, j].sum())}")
    R["_bug_A_survivorship"] = dict(BCCUSDT_eligible_weeks=int(wks_bcc.size),
                                    BCCUSDT_years=yrs_bcc, n_delisted_in_panel=n_delisted)

    # ------------------------------------------------- BUG-CLASS [B]: listing-date look-ahead
    log("\n[BUG-CLASS B] listing-date look-ahead / causality")
    # every eligible (w, j) must have first bar <= Sunday of week w-4  (>= 28 d of history)
    wk_first_day = 7 * np.arange(W)
    viol = 0
    for w in range(W):
        e = np.flatnonzero(elig[FLOOR_PRIMARY][w])
        if e.size:
            viol += int((P["first_idx"][e] > wk_first_day[w] - 7 * MIN_PRIOR_WEEKS).sum())
    log(f"   eligible symbol-weeks whose first archived bar is < 28 days before the ranking "
        f"week's Sunday: {viol}  (must be 0)")
    assert viol == 0
    # characteristics at w depend only on rows <= 7w+6: perturb the future and re-derive
    P2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in P.items()}
    wt = W - 30
    P2["C"][7 * (wt + 1):] *= 3.0
    P2["QV"][7 * (wt + 1):] *= 3.0
    ch2 = characteristics(weekly_from_daily(P2))
    max_diff = max(float(np.nanmax(np.abs(ch2[c][: wt + 1] - ch[c][: wt + 1]))) for c in ch)
    log(f"   max |characteristic(w<=T) change| after tripling every price/volume AFTER week T: "
        f"{max_diff:.3e}  (must be 0)")
    assert max_diff == 0.0
    # the holding return of week h uses only bars in weeks h and h+1
    HRt = holding_returns(P2, weekly_from_daily(P2), 0)
    d2 = float(np.nanmax(np.abs(HRt["r"][: wt - 1] - HR0["r"][: wt - 1])))
    log(f"   max |holding return(h<T-1) change| under the same perturbation: {d2:.3e} (must be 0)")
    assert d2 == 0.0
    R["_bug_B_lookahead"] = dict(history_violations=viol, char_future_leak=max_diff,
                                 holding_future_leak=d2)

    # ------------------------------------------------- BUG-CLASS [C]: weekly boundary alignment
    log("\n[BUG-CLASS C] Sunday-00:00-UTC weekly boundaries on Binance's UTC daily bars")
    wd = P["dates"].weekday.to_numpy()
    assert np.all(wd[0::7] == 6) and np.all(wd[6::7] == 5), "week rows are not Sun..Sat"
    assert np.all(P["day_ms"] % DAY_MS == 0)
    assert np.all(P["dates"].hour.to_numpy() == 0)
    # ranking close = Saturday close; entry = Sunday open of the NEXT row; assert on BTCUSDT
    jb_ = syms.index("BTCUSDT")
    C7 = P["C"].reshape(W, 7, N)[:, 6, jb_]
    O7 = P["O"].reshape(W, 7, N)[:, 0, jb_]
    ok = np.isfinite(C7[:-1]) & np.isfinite(O7[1:])
    gap = np.abs(O7[1:][ok] / C7[:-1][ok] - 1.0)
    log(f"   every week = rows Sun..Sat (asserted); BTCUSDT |Sunday open / Saturday close - 1|: "
        f"median {np.median(gap)*1e4:.2f} bp, max {gap.max()*1e4:.1f} bp over {ok.sum()} weeks")
    R["_bug_C_boundaries"] = dict(rows_sun_to_sat=True, btc_open_close_gap_median_bp=float(np.median(gap) * 1e4),
                                  btc_open_close_gap_max_bp=float(gap.max() * 1e4))

    # ------------------------------------------------- BUG-CLASS [D]: rebalance-day double count
    log("\n[BUG-CLASS D] rebalance-day return double counting")
    # consecutive holding returns must CHAIN: prod(1+r_h) over a coin's continuous span equals
    # exit/entry of the whole span (exit of week h == entry of week h+1, one price, used once)
    worst = 0.0
    n_chk = 0
    for j in range(N):
        rr = HR0["r"][:, j]
        en = HR0["entry"][:, j]
        fin = np.isfinite(rr) & np.isfinite(en)
        if fin.sum() < 20:
            continue
        hs = np.flatnonzero(fin)
        a, b = hs[0], hs[-1]
        if not fin[a:b + 1].all():
            continue
        chain = float(np.prod(1.0 + rr[a:b + 1]))
        direct = float(HR0["exit"][b, j] / en[a])
        worst = max(worst, abs(chain / direct - 1.0))
        n_chk += 1
    log(f"   {n_chk} coins with a continuous span: max |chained / direct - 1| = {worst:.2e} (must be ~0)")
    assert worst < 1e-9
    R["_bug_D_double_count"] = dict(coins_checked=n_chk, max_rel_err=worst)

    # ------------------------------------------------- BUG-CLASS [E]: delisting returns
    log("\n[BUG-CLASS E] delisting / terminal return handling")
    # the final grid week has no exit bar for ANY symbol (sample end), so it is excluded from
    # the count -- portfolios are never formed for it either (run_sort stops at h = W-2)
    dmask = HR0["delisted"][: W - 1]
    nd = int(dmask.sum()); ng = int(HR0["gap"][: W - 1].sum())
    dl_r = HR0["r"][: W - 1][dmask]
    log(f"   terminal exits at the last available close: delisting {nd}, data-gap {ng}; "
        f"mean terminal-week return {dl_r.mean()*100:+.1f}% (median {np.median(dl_r)*100:+.1f}%), "
        f"none dropped (asserted below per portfolio)")
    R["_bug_E_delisting"] = dict(n_delisting_terminal=nd, n_gap_terminal=ng,
                                 mean_terminal_ret=float(dl_r.mean()),
                                 median_terminal_ret=float(np.median(dl_r)))

    # ------------------------------------------------- BUG-CLASS [F]: funding sign + source
    log("\n[BUG-CLASS F] funding sign convention and cross-source check")
    old = OLD_FUND / "BTCUSDT_funding.csv"
    if old.exists():
        o_ = pd.read_csv(old)
        v_ = pd.read_csv(FUND_DIR / "BTCUSDT.csv")
        m = o_.merge(v_, left_on="funding_time_ms", right_on="calc_time", how="inner")
        mx = float(np.abs(m["funding_rate"] - m["last_funding_rate"]).max()) if len(m) else float("nan")
        log(f"   BTCUSDT: {len(m)} settlements common to the /fapi pull and the Vision archive, "
            f"max |rate diff| = {mx:.2e}")
        R["_bug_F_funding"] = dict(btc_common=len(m), max_abs_diff=mx)
    jb_ = syms.index("BTCUSDT")
    q1 = np.asarray((P["dates"].year == 2021) & (P["dates"].month <= 4))
    wq = q1[::7]
    f21 = float(Fw[wq, jb_].sum())
    log(f"   BTCUSDT funding Jan-Apr 2021 (known strongly positive): sum = {f21*100:+.2f}%  -> a "
        f"SHORT held then is CREDITED (+fundS); asserted > 0")
    assert f21 > 0
    R["_bug_F_funding"] = dict(R.get("_bug_F_funding", {}), btc_2021_jan_apr_sum=f21,
                               convention="short receives when rate > 0; 00:00 settlement at "
                                          "entry excluded, at exit included")

    # ================================================================ RUN THE CELLS
    log("\n" + "=" * 108)
    log("PAPER-COMPARABLE GROSS SPREADS (ZERO_COST, unrestricted short, DV-weighted, USD 1M floor)")
    log("  mean weekly Q5-Q1 return with Newey-West(4) t-stat; the paper's own sign convention")
    log("=" * 108)
    cells = {}
    gross_tbl = {}
    for c in PAPER_CHARS + NEG_CTRL:
        o = run_sort(P, Wk, ch, elig[FLOOR_PRIMARY], HR0, perp_ok, Fw, borrow_rate, hs_by_year,
                     c, "DV", "unrestricted", "lag0")
        cells[(c, "DV", "unrestricted", 1e6, 0)] = o
        r, _ = net_series(o, "ZERO_COST", charge_funding=False)
        m = nw_tstat(r)
        gross_tbl[c] = dict(mean_weekly=float(r.mean()), t_nw=float(m.tvalues[0]),
                            weeks=int(r.size), mean_n_elig=float(o["n_elig"].mean()),
                            family=CHARS[c][1])
        log(f"   {c:7s} [{CHARS[c][1]:7s}] mean {r.mean()*100:+6.2f}%/wk  t_NW {m.tvalues[0]:+6.2f}  "
            f"weeks {r.size}  mean cross-section {o['n_elig'].mean():.0f}")
    R["gross_spreads_paper_comparable"] = gross_tbl
    log("  ... and EQUAL-weighted (the paper's 'all coins' flavour; the DV table above is the "
        "value-weighted analogue):")
    gross_ew = {}
    for c in PAPER_CHARS + NEG_CTRL:
        o = run_sort(P, Wk, ch, elig[FLOOR_PRIMARY], HR0, perp_ok, Fw, borrow_rate, hs_by_year,
                     c, "EW", "unrestricted", "lag0")
        cells[(c, "EW", "unrestricted", 1e6, 0)] = o
        r, _ = net_series(o, "ZERO_COST", charge_funding=False)
        m = nw_tstat(r)
        gross_ew[c] = dict(mean_weekly=float(r.mean()), t_nw=float(m.tvalues[0]))
        log(f"   {c:7s} EW mean {r.mean()*100:+6.2f}%/wk  t_NW {m.tvalues[0]:+6.2f}")
    R["gross_spreads_equal_weighted"] = gross_ew

    # ---- negative control verdict on the GROSS numbers (the pipeline test)
    sig_paper = [c for c in PAPER_CHARS if abs(gross_tbl[c]["t_nw"]) >= 1.96]
    sig_ctrl = [c for c in NEG_CTRL if abs(gross_tbl[c]["t_nw"]) >= 1.96]
    mag_paper = max(abs(gross_tbl[c]["t_nw"]) for c in ["MOM1", "MOM2", "MOM3", "MOM4"])
    mag_ctrl = max(abs(gross_tbl[c]["t_nw"]) for c in NEG_CTRL)
    log(f"\n   NEGATIVE CONTROL (gross): 1-4wk momentum max |t| = {mag_paper:.2f}; "
        f"8-100wk momentum max |t| = {mag_ctrl:.2f}; significant paper chars {sig_paper}; "
        f"significant controls {sig_ctrl}")

    # ---- spanning regressions (gross, DV, unrestricted): CMKT / CSMB / CMOM
    log("\n[factor model] 3-factor spanning regressions (gross weekly returns, NW-4 t-stats)")
    base = cells[("PRC", "DV", "unrestricted", 1e6, 0)]
    h_idx = base["h"]
    cmkt = base["cmkt"]
    csmb, _ = net_series(base, "ZERO_COST", charge_funding=False)
    cmom, _ = net_series(cells[("MOM1", "DV", "unrestricted", 1e6, 0)], "ZERO_COST", charge_funding=False)
    assert np.array_equal(cells[("MOM1", "DV", "unrestricted", 1e6, 0)]["h"], h_idx)
    mk = nw_tstat(cmkt)
    log(f"   CMKT: mean {cmkt.mean()*100:+.2f}%/wk t {mk.tvalues[0]:+.2f}   CSMB: mean "
        f"{csmb.mean()*100:+.2f}%/wk   CMOM: mean {cmom.mean()*100:+.2f}%/wk   "
        f"corr(CSMB,CMOM) {np.corrcoef(csmb, cmom)[0,1]:+.2f}")
    span = {}
    for c in PAPER_CHARS + NEG_CTRL:
        o = cells[(c, "DV", "unrestricted", 1e6, 0)]
        y, _ = net_series(o, "ZERO_COST", charge_funding=False)
        # long-lookback controls have fewer formed weeks: align factors on the holding-week id
        pos = np.searchsorted(h_idx, o["h"])
        assert np.array_equal(h_idx[pos], o["h"]), f"{c}: holding weeks not a subset of the factor weeks"
        X = [cmkt[pos]]
        names = ["CMKT"]
        if c != "PRC":
            X.append(csmb[pos]); names.append("CSMB")
        if c != "MOM1":
            X.append(cmom[pos]); names.append("CMOM")
        m = nw_tstat(y, np.column_stack(X))
        span[c] = dict(alpha_weekly=float(m.params[0]), t_alpha=float(m.tvalues[0]),
                       betas={n: float(b) for n, b in zip(names, m.params[1:])},
                       t_betas={n: float(t) for n, t in zip(names, m.tvalues[1:])},
                       r2=float(m.rsquared), regressors=names)
        bs = "  ".join(f"b_{n}={b:+.2f}({t:+.1f})" for n, b, t in zip(names, m.params[1:], m.tvalues[1:]))
        log(f"   {c:7s} alpha {m.params[0]*100:+6.2f}%/wk (t {m.tvalues[0]:+5.2f})  {bs}  R2 {m.rsquared:.2f}")
    R["spanning_regressions"] = span
    R["factors"] = dict(cmkt_mean_weekly=float(cmkt.mean()), cmkt_t=float(mk.tvalues[0]),
                        csmb_mean_weekly=float(csmb.mean()), cmom_mean_weekly=float(cmom.mean()))

    # ================================================================ NET, TRADEABLE CELLS
    log("\n" + "=" * 108)
    log("NET SCOREBOARD -- every characteristic x weighting x short-mode, USD 1M floor, all cost "
        "scenarios (weekly L/S net return series)")
    log("=" * 108)
    board = {}
    gate_out = {}
    for c in PAPER_CHARS + NEG_CTRL:
        for wgt in ("DV", "EW"):
            for sm_ in ("perp", "none", "margin", "unrestricted"):
                key = (c, wgt, sm_, 1e6, 0)
                if key not in cells:
                    cells[key] = run_sort(P, Wk, ch, elig[FLOOR_PRIMARY], HR0, perp_ok, Fw,
                                          borrow_rate, hs_by_year, c, wgt, sm_, "lag0")
                o = cells[key]
                for sc in COST_SCENARIOS:
                    r, parts = net_series(o, sc)
                    recs = records_from(o, r)
                    lbl = f"{c}/{wgt}/{sm_}/{sc}"
                    quiet = not (sc == "TYPICAL" and wgt == "DV" and sm_ in ("perp", "none"))
                    out, a = summarise(recs, lbl, quiet=quiet)
                    out["mean_weekly_net"] = float(r.mean())
                    out["cost_drag_weekly"] = float((parts["costL"] + parts["costS"]).mean())
                    out["turnover_L_weekly"] = float(o["TL"].mean())
                    out["turnover_S_weekly"] = float(o["TS"].mean())
                    out["funding_weekly"] = float(o["fundS"].mean())
                    out["weeks_with_short"] = float(np.mean(o["n_short"] > 0))
                    out["long_net_mean"] = float(parts["long_net"].mean())
                    out["short_net_mean"] = float(parts["short_net"].mean())
                    board[lbl] = out
    R["scoreboard"] = board

    # ---- gate arms
    log("\n" + "=" * 108)
    log("GATE ARMS (pre-registered): DV-weighted, perp-restricted short, TYPICAL, USD 1M floor")
    log("=" * 108)
    for gname, c in GATE_ARMS.items():
        o = cells[(c, "DV", "perp", 1e6, 0)]
        r, parts = net_series(o, GATE_SCENARIO)
        recs = records_from(o, r)
        out, a = summarise(recs, f"{gname} = {c}/DV/perp/TYPICAL")
        fl = fluke_check(recs, gname)
        # alt block lengths
        alt = {}
        for L in BOOT_L_ALT:
            sl, shh, pl, ph = block_bootstrap(a, L)
            alt[L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph])
        log("  by year: " + "  ".join(f"{y}:{v['pnl']*100:+.1f}%/{v['weeks']}w" for y, v in out["by_year"].items()))
        log(f"  mean weekly: long-leg net {parts['long_net'].mean()*100:+.3f}%  short-leg net "
            f"{parts['short_net'].mean()*100:+.3f}%  (funding {o['fundS'].mean()*100:+.3f}%, "
            f"cost L {parts['costL'].mean()*100:.3f}% S {parts['costS'].mean()*100:.3f}%)  "
            f"turnover L {o['TL'].mean():.2f} S {o['TS'].mean():.2f}  weeks with a feasible "
            f"short {np.mean(o['n_short']>0)*100:.0f}%  short names {o['n_short'].mean():.1f} of "
            f"{o['n_short_feas'].mean():.1f} feasible of quintile")
        log(f"  delisted-during-hold: long {int(o['delist_L'].sum())} short {int(o['delist_S'].sum())}; "
            f"unenterable: long {int(o['unent_L'].sum())} short {int(o['unent_S'].sum())}")
        hill = {f"top{int(f*100)}pct": hill_tail_index(r, f) for f in HILL_TAIL_FRACS}
        log(f"  Hill tail index (5%/10%): alpha {hill['top5pct']['alpha']:.2f} / {hill['top10pct']['alpha']:.2f}")
        # cost-scenario fan + zero-cost + long-only + unrestricted
        fan = {}
        for sc in COST_SCENARIOS:
            r2, _ = net_series(o, sc)
            o2, _ = summarise(records_from(o, r2), f"   {gname} {sc}")
            fan[sc] = dict(sharpe=o2["sharpe"], sharpe_ci=o2["sharpe_ci"], pf=o2["pf"], pf_ci=o2["pf_ci"],
                           gate_pass=o2["gate_pass"], ann_return=o2["ann_return"])
        rlo, _ = net_series(o, GATE_SCENARIO, short_on=False)
        olo, _ = summarise(records_from(o, rlo), f"   {gname} LONG-ONLY leg (spot, TYPICAL)")
        rso, _ = net_series(o, GATE_SCENARIO, long_on=False)
        oso, _ = summarise(records_from(o, rso), f"   {gname} SHORT-ONLY leg (perp, TYPICAL)")
        ou = cells[(c, "DV", "unrestricted", 1e6, 0)]
        ru, _ = net_series(ou, GATE_SCENARIO)
        ouu, _ = summarise(records_from(ou, ru), f"   {gname} UNRESTRICTED short (diagnostic)")
        om = cells[(c, "DV", "margin", 1e6, 0)]
        rm, _ = net_series(om, GATE_SCENARIO)
        omm, _ = summarise(records_from(om, rm), f"   {gname} MARGIN-BORROW short (today's rates)")
        oe = cells[(c, "EW", "perp", 1e6, 0)]
        re_, _ = net_series(oe, GATE_SCENARIO)
        oee, _ = summarise(records_from(oe, re_), f"   {gname} EQUAL-WEIGHTED robustness")
        # skip-one-day arm
        o1 = run_sort(P, Wk, ch, elig[FLOOR_PRIMARY], HR1, perp_ok, Fw, borrow_rate, hs_by_year,
                      c, "DV", "perp", "lag1")
        r1, _ = net_series(o1, GATE_SCENARIO)
        o11, _ = summarise(records_from(o1, r1), f"   {gname} SKIP-1-DAY (Mon open -> Mon open)")
        r1g, _ = net_series(o1, "ZERO_COST", charge_funding=False)
        r0g, _ = net_series(ou, "ZERO_COST", charge_funding=False)
        log(f"   gross mean weekly: lag0 {r0g.mean()*100:+.2f}%  skip-1-day {r1g.mean()*100:+.2f}% "
            f"(a collapse here = bid-ask bounce / stale-price artefact, not a premium)")
        # liquidity floors
        floors = {}
        for f in FLOORS:
            kf = (c, "DV", "perp", f, 0)
            if kf not in cells:
                cells[kf] = run_sort(P, Wk, ch, elig[f], HR0, perp_ok, Fw, borrow_rate,
                                     hs_by_year, c, "DV", "perp", "lag0")
            of = cells[kf]
            rf, _ = net_series(of, GATE_SCENARIO)
            off, _ = summarise(records_from(of, rf), f"   {gname} floor USD {f/1e6:.0f}M/day")
            rfg, _ = net_series(of, "ZERO_COST", charge_funding=False)
            floors[f"{f/1e6:.0f}M"] = dict(sharpe=off["sharpe"], sharpe_ci=off["sharpe_ci"],
                                           pf=off["pf"], pf_ci=off["pf_ci"], gate_pass=off["gate_pass"],
                                           weeks=off["weeks"], mean_n_elig=float(of["n_elig"].mean()),
                                           gross_mean_weekly=float(rfg.mean()),
                                           net_mean_weekly=float(rf.mean()))
        gate_out[gname] = dict(char=c, summary=out, fluke=fl, alt_block_ci=alt, cost_fan=fan,
                               long_only=olo, short_only=oso, unrestricted=ouu, margin=omm,
                               equal_weighted=oee, skip_one_day=o11,
                               gross_lag0=float(r0g.mean()), gross_skip1=float(r1g.mean()),
                               floors=floors, hill=hill,
                               short_leg_share_of_headline=(float(parts["short_net"].sum() / r.sum())
                                                            if r.sum() != 0 else float("nan")),
                               mean_short_names=float(o["n_short"].mean()),
                               weeks_with_feasible_short=float(np.mean(o["n_short"] > 0)),
                               delisted_L=int(o["delist_L"].sum()), delisted_S=int(o["delist_S"].sum()),
                               unenterable_L=int(o["unent_L"].sum()), unenterable_S=int(o["unent_S"].sum()),
                               clears=bool(out["gate_pass"] and fl["passed"]),
                               weekly_series=dict(h=o["h"].tolist(),
                                                  entry_date=[str(P["dates"][7 * int(x)].date()) for x in o["h"]],
                                                  year=o["year"].tolist(), r_net=r.tolist(),
                                                  rL_gross=o["rL"].tolist(), rS_basket_gross=o["rS"].tolist(),
                                                  fundS=o["fundS"].tolist(),
                                                  costL=parts["costL"].tolist(), costS=parts["costS"].tolist(),
                                                  n_elig=o["n_elig"].tolist(), n_long=o["n_long"].tolist(),
                                                  n_short=o["n_short"].tolist()))
    R["gate_arms"] = gate_out

    # ---- negative control at the NET / gate configuration too
    log("\n[negative control, net gate configuration] 8/16/50/100-week momentum, DV/perp/TYPICAL")
    ctrl = {}
    for c in NEG_CTRL:
        o = cells[(c, "DV", "perp", 1e6, 0)]
        r, _ = net_series(o, GATE_SCENARIO)
        oc, _ = summarise(records_from(o, r), f"   CONTROL {c}")
        ctrl[c] = dict(sharpe=oc["sharpe"], sharpe_ci=oc["sharpe_ci"], pf=oc["pf"], pf_ci=oc["pf_ci"],
                       gate_pass=oc["gate_pass"], gross_t=gross_tbl[c]["t_nw"])
    ctrl_max_abs_sharpe = max(abs(v["sharpe"]) for v in ctrl.values())
    mom14_net = {c: board[f"{c}/DV/perp/TYPICAL"]["sharpe"] for c in ["MOM1", "MOM2", "MOM3", "MOM4"]}
    # The control "reproduces" a gate arm's edge if the 8-100 week sorts -- which the paper says
    # carry nothing -- show >= 80% of that arm's net |Sharpe| (or of its gross |t|).  Evaluated
    # PER gate arm because the flag only matters for an arm that would otherwise clear.
    control_matches = {}
    for g, go in gate_out.items():
        gs = go["summary"]["sharpe"]
        gt = abs(gross_tbl[go["char"]]["t_nw"])
        control_matches[g] = bool((gs > 0 and ctrl_max_abs_sharpe >= 0.8 * gs) or
                                  (gt > 0 and mag_ctrl >= 0.8 * gt))
    log(f"   control max net |Sharpe| {ctrl_max_abs_sharpe:.3f} vs 1-4wk momentum net Sharpes "
        f"{ {k: round(v,3) for k,v in mom14_net.items()} }; gross |t| control {mag_ctrl:.2f} vs "
        f"1-4wk {mag_paper:.2f}  -> per-gate-arm pipeline-artifact flags: {control_matches}")
    R["negative_control"] = dict(net=ctrl, gross_t_paper_1to4=mag_paper, gross_t_control=mag_ctrl,
                                 net_max_control_abs_sharpe=ctrl_max_abs_sharpe,
                                 mom14_net_sharpe=mom14_net, control_matches_gate_arm=control_matches)

    # ---- two-gate scoreboard over the whole grid (multiple-comparison disclosure)
    log("\n[two-gate scoreboard] gate 4 AND gate 5 over every net cell (this is 12 chars x 2 "
        "weightings x 4 short modes x 3 gradeable scenarios = 288 cells; anything that clears "
        "here OUTSIDE the two pre-registered gate arms is a post-hoc find, reported not promoted)")
    clearing = []
    n_cells = 0
    for lbl, out in board.items():
        c, wgt, sm_, sc = lbl.split("/")
        if sc in NON_GRADEABLE:
            continue
        n_cells += 1
        if out["gate_pass"]:
            o = cells[(c, wgt, sm_, 1e6, 0)]
            r, _ = net_series(o, sc)
            fl = fluke_check(records_from(o, r), lbl)
            if fl["passed"]:
                clearing.append(dict(cell=lbl, sharpe=out["sharpe"], sharpe_ci=out["sharpe_ci"],
                                     pf=out["pf"], pf_ci=out["pf_ci"], best_year=fl["best_year"],
                                     tradeable=(sm_ in ("perp", "none")), family=CHARS[c][1]))
    log(f"   cells clearing BOTH gates: {len(clearing)} / {n_cells}")
    for x in clearing:
        log(f"     {x['cell']:40s} Sharpe {x['sharpe']:+.3f} CI[{x['sharpe_ci'][0]:+.3f},{x['sharpe_ci'][1]:+.3f}] "
            f"PF {x['pf']:.3f} CI[{x['pf_ci'][0]:.3f},{x['pf_ci'][1]:.3f}]  tradeable={x['tradeable']}")
    R["two_gate_scoreboard"] = dict(n_cells=n_cells, clearing=clearing)

    # ---------------------------------------------------------------- verdict
    any_gate = [g for g in gate_out if gate_out[g]["clears"] and not control_matches[g]]
    control_reproduces = any(control_matches[g] for g in gate_out if gate_out[g]["clears"])
    clears = bool(any_gate)
    hd = gate_out["GATE-CMOM"]
    if any_gate:
        hd = gate_out[any_gate[0]]
    s_ = hd["summary"]
    log("\n" + "=" * 108)
    log("VERDICT")
    log("=" * 108)
    for g, go in gate_out.items():
        s = go["summary"]
        log(f"  {g} ({go['char']}): Sharpe {s['sharpe']:+.3f} CI[{s['sharpe_ci'][0]:+.3f},"
            f"{s['sharpe_ci'][1]:+.3f}]  PF {s['pf']:.3f} CI[{s['pf_ci'][0]:.3f},{s['pf_ci'][1]:.3f}]  "
            f"gate4={'PASS' if s['gate_pass'] else 'FAIL'}  gate5={'PASS' if go['fluke']['passed'] else 'FAIL'}"
            f"  -> {'CLEARS' if go['clears'] else 'does NOT clear'}")
    log(f"  negative-control pipeline-artifact flag: {control_reproduces}")
    log(f"  CLEARS BAR      : {clears}   (headline arm: {hd['char']})")
    R["_verdict"] = dict(clears_bar=clears, headline_arm=hd["char"],
                         sharpe=s_["sharpe"], sharpe_ci=s_["sharpe_ci"], pf=s_["pf"], pf_ci=s_["pf_ci"],
                         gate_arms_clearing=any_gate, control_flag=control_reproduces,
                         fluke=hd["fluke"])
    R["_meta"] = dict(candidate="Cross-Sectional Crypto Size / Momentum / Volume Factor Premia",
                      angle="Cross-sectional crypto factor strategies",
                      source="Liu, Tsyvinski & Wu (2022) JF 77(2); NBER WP 25882",
                      run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                      fee_sources=FEE_SOURCES,
                      cost_scenarios={k: dict(v) for k, v in COST_SCENARIOS.items()},
                      preregistration=dict(floor=FLOOR_PRIMARY, floors=list(FLOORS),
                                           min_prior_weeks=MIN_PRIOR_WEEKS,
                                           min_cross_section=MIN_CROSS_SECTION,
                                           gate_arms=GATE_ARMS, gate_weighting=GATE_WEIGHTING,
                                           gate_short_mode=GATE_SHORT_MODE, gate_scenario=GATE_SCENARIO,
                                           boot_B=BOOT_B, boot_L_weeks=BOOT_L_WEEKS, seed=SEED),
                      deviations=["USD 1M/day trailing-median quote-volume floor substitutes for the "
                                  "paper's USD 1M market-cap floor (no cap history without a paid key)",
                                  "dollar-volume weighting substitutes for market-cap value weighting; "
                                  "market-cap-weighted arm NOT RUN (no market-cap data)",
                                  "single-venue (Binance) prices instead of CoinMarketCap composites",
                                  "short leg uses spot holding returns as the perp return proxy, with "
                                  "real perp funding credited (basis drift over one week ignored)",
                                  "Roll half-spread is a per-symbol-YEAR median (same calendar year "
                                  "as the trade -- a cost-model, not a signal, simplification)"],
                      assumed_notional_per_leg_usdt=ASSUMED_NOTIONAL_PER_LEG_USDT,
                      elapsed_s=round(time.time() - t0, 1))
    JSON_PATH.write_text(json.dumps(R, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"wrote {LOG_PATH}")
    log(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
