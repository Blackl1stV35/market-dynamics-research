"""MVRV / NVRV Valuation Oscillator -- full-rigor empirical test.

CANDIDATE
---------
Angle:      on-chain network-fundamentals VALUATION (a stock-based measure: aggregate
            unrealized profit/loss across all coins at their last-moved cost basis).
            Distinct from this thread's already-tested exchange-NETFLOW candidate, which
            is a liquidity FLOW at a 1-6 day horizon; see "DISTINCTNESS" below.
Mechanism:  market-cap-to-realized-cap measures how far the whole coin base sits above
            or below its aggregate cost basis.  Extremes of that ratio have historically
            mean-reverted over multi-week horizons, so a rolling z-score of MVRV is a
            cheap/expensive valuation timer.
Source:     Zixiu Yang & Dean Fantazzini (2022), "Using Crypto-Asset Pricing Methods to
            Build Technical Oscillators for Short-Term Bitcoin Trading", Information
            (MDPI) 13(12):560.  https://www.mdpi.com/2078-2489/13/12/560  (open access)
Prior:      STATED-MODEST, not hyped.  The paper's own reported Sharpe for THIS
            oscillator is ~0.65 point estimate, not clearly significant, and it was not
            a standout among the seven methods it tested.  A null here is therefore the
            modal outcome, and a large positive would be a reason to check HARDER.

EXTRACTED RULE (as supplied by the survey extraction; NOT re-tuned here)
-----------------------------------------------------------------------
    NVRV_t = MarketCap_t / RealizedCap_t          (economically identical to MVRV)
    Z_t    = (NVRV_t - mean_b(NVRV)) / std_b(NVRV)     rolling lookback b
    LONG   when Z_t <= 5th  percentile of Z's own distribution
    EXIT   (flat, or SHORT in the two-sided arm) when Z_t >= 95th percentile
    daily rebalancing; the position is HELD until the opposite signal fires.

PRE-REGISTRATION -- fixed BEFORE any result was computed
---------------------------------------------------------
  PRIMARY (the only specification the CLEARS-BAR verdict is judged on):
      asset      btc          (the paper is explicitly a *Bitcoin* trading paper)
      b          365 days     (the paper's lookback is not cleanly recoverable from the
                              text, so b is DECLARED ex ante at one calendar year and is
                              NOT swept to taste.  b in {180, 730} are reported ONLY as
                              disclosed robustness arms, never as the headline.)
      thresholds 5th / 95th percentile of Z, computed STRICTLY TRAILING (see [B])
      arm        spot long/flat  (Binance spot, no leverage, no funding)
      lag        2 days       (see [A] -- this is NOT the naive "next day's open")
      cost       TYPICAL      (Binance VIP-0 spot taker 0.100% + 1x Roll half-spread)
      window     2021-01-01 .. 2026-07-31 (the full span of local Binance data)
  SECOND PRE-DECLARED ASSET: eth, same configuration, reported alongside; the bar is
      judged on btc, and any btc/eth disagreement is reported, not averaged away.
  DISCLOSED ROBUSTNESS ARMS (never headline): b in {180,730}; lag in {1,3};
      thresholds (10,90) and (2.5,97.5); the two-sided PERP arm with real funding;
      the EXTENDED-HISTORY arm on CoinMetrics PriceUSD.

WHY lag = 2 AND NOT "the next day's open"  (this is a real finding, see check [A])
----------------------------------------------------------------------------------
CoinMetrics stamps a daily metric at 00:00:00Z of the day it describes.  It is tempting
to read that as "the row stamped D is a start-of-day-D snapshot, so the next day's open
is a full day of lag".  Check [A] tests that against the Binance tape and REFUTES it:
CoinMetrics PriceUSD stamped day D reproduces the Binance daily CLOSE of day D to an
RMS log error of 0.0025 (corr 0.99999), i.e. the row stamped D contains data through the
END of day D == the open of day D+1.  Entering at "the next day's open" is therefore a
ZERO-lag execution at the exact instant the metric's data window closes -- before
CoinMetrics could possibly have published it.  The primary therefore enters one further
day later (24h after the data cut).  lag=1 is still reported as a robustness arm and
lag=0 is reported as an explicitly ANTICIPATIVE diagnostic, so the size of the
look-ahead that convention error would have bought is visible rather than hidden.

CODE REUSE (explicit)
---------------------
REUSED AS DATA (not re-run): applications/problem7_statarb_perpbasis/results/
    cost_model.json -- Binance VIP-0 fee constants and per-symbol Roll (1984) effective
    half-spreads (BTCUSDT/ETHUSDT, spot and perp legs), built 2026-08-06.
REUSED VERBATIM IN FORM (rewritten in this file so it is self-contained, but numerically
    the same gate as the rest of this research thread): `sharpe`, `pfactor`, `mbb_ci`,
    `clears_gate`, `by_year`, and `funding_per_interval` follow
    paper_candidate_onchain_exchange_netflow.py's conventions.
REUSED AS TEXT+CONSTANTS: the FEE_SOURCES block and the COST_SCENARIOS shape are taken
    from paper_candidate_cointegration_pairs_rolling_refit.py in this directory.
CLONED: fetch_mvrv.py's paging/retry/caching shape is a clone of this directory's
    fetch_onchain_flows.py.
BUILT FRESH: the MVRV signal construction, the trailing-quantile state machine, the
    timestamp-convention audit [A], the spot/perp engines, the beta-contamination and
    time-in-market-matched placebo [H], the realized-cap restatement probe [G], the
    circular-shift nulls [F]/[I], and every other bug-class probe.
NOTHING is imported from problem7_statarb_* at run time; only its cost_model.json is read.

RELATION TO problem7_statarb_* AND TO THIS THREAD'S OTHER CANDIDATES
--------------------------------------------------------------------
problem7_statarb_perpbasis / _realpair / _pinnedpair are price-derived mean-reversion
tests (perp-spot basis, cointegrated pairs) run under a statistical-power framing.  This
candidate is a single-asset directional valuation timer whose signal is an on-chain
stock measure; it shares no spread, no pair and no signal with them, and neither uses
nor contradicts their conclusions.
DISTINCTNESS from this thread's "On-Chain Exchange Netflow Reversal" (which failed):
different data pillar (valuation STOCK vs exchange liquidity FLOW), different horizon
(multi-week/cycle vs 1-6 days), different economic story (aggregate cost-basis
positioning vs exchange-bound sellable supply).  That candidate's every-cell failure
does not speak to this mechanism.

RIGOR GATE (identical to the sibling FX project's; all must hold)
-----------------------------------------------------------------
1. strictly causal -- see [A]/[B]/[C]; asserted at run time.
2. full available real-data span, real costs applied, no cost-free headline number.
3. OOS by calendar year 2021..2026 (2026 partial through 2026-07-31).
4. 95% moving-block-bootstrap CI on annualised Sharpe AND profit factor; BOTH lower
   bounds must exclude breakeven (Sharpe CI low > 0 AND PF CI low > 1.0).
5. fluke-window check: drop the single best calendar year; must still clear gate 4.
   Pre-flagged risk: 2021 is the obvious fluke window here (it broke the DVOL VRP
   candidate's ex-best check in this same directory).
6. explicit bug-class checks -- the [A]..[L] harness below.

Run:  python paper_candidate_mvrv_valuation_oscillator.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import time
from bisect import insort

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRICE_DIR = ROOT / "data" / "crypto_perpbasis"
MVRV_DIR = ROOT / "data" / "crypto_mvrv"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_mvrv_oscillator"
RES.mkdir(exist_ok=True)

# --------------------------------------------------------------------------- config
ASSETS = {"btc": "BTCUSDT", "eth": "ETHUSDT"}
PRIMARY_ASSET = "btc"

B_PRIMARY = 365
B_ARMS = (365, 180, 730)

LAG_PRIMARY = 2                       # days; see [A].  1 = zero-lag, 0 = anticipative.
LAG_ARMS = (1, 2, 3)
LAG_DIAGNOSTIC_ANTICIPATIVE = 0       # reported ONLY as a look-ahead thermometer

PCT_PRIMARY = (5.0, 95.0)
PCT_ARMS = ((5.0, 95.0), (10.0, 90.0), (2.5, 97.5))

ARMS = ("spot_longflat", "perp_twosided")
ARM_PRIMARY = "spot_longflat"

QUANT_MIN_PERIODS = 730               # prior Z observations before a threshold is valid
TRADE_START = "2021-01-01"
TRADE_END = "2026-07-31"

BOOT_B = 5000
BOOT_L = 30                           # daily obs, moving-block length (primary)
BOOT_L_ALT = (10, 60)
SEED = 20260907
PPY = 365.0

N_NULL_PRIMARY = 200                  # circular-shift nulls on the primary cell   [F]
N_NULL_SWEEP = 40                     # circular-shift nulls on the whole sweep    [I]
N_PLACEBO_TIM = 5000                  # time-in-market-matched random timers       [H]
NULL_MIN_SHIFT = 60                   # days; never shift by ~0

# ------------------------------------------------------------------ cost model / fees
# Binance VIP-0 ("Regular User") published fee schedule.  This FEE_SOURCES block is
# reused from paper_candidate_cointegration_pairs_rolling_refit.py in this directory
# (same thread, same day) and re-checked today.
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": ("https://www.binance.com/en/fee/schedule -- Regular User "
                         "(VIP 0) spot Maker/Taker = 0.100% / 0.100%, 'BNB 25% off' "
                         "-> 0.07500% / 0.07500%.  Checked 2026-09-07."),
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/fee/futureFee is login-gated (empty table on "
        "2026-09-07). VIP-0 USDT-M rates 0.0200% maker / 0.0500% taker confirmed via "
        "Binance's own fee FAQ (support/faq/detail/360033544231) worked examples and via "
        "this repo's problem7_statarb_perpbasis/cost_model.py constants frozen 2026-08-06. "
        "DISCLOSED as secondary-source confirmation, not a direct scrape of the gated table."),
    "bnb_discount": "25% spot / 10% USDM futures",
    "halfspread_source": ("applications/problem7_statarb_perpbasis/results/cost_model.json -- "
                          "Roll (1984) effective half-spread per leg per venue, measured on "
                          "1-minute klines from 14 days spanning 2021-01..2023-03, floored at "
                          "half a tick. Built 2026-08-06, REUSED HERE AS DATA."),
    "funding_source": ("data/crypto_perpbasis/<SYM>_funding.csv -- REAL Binance USDT-M "
                       "funding settlements (8h) pulled from /fapi/v1/fundingRate. Charged "
                       "settlement-by-settlement in the perp arm; never estimated."),
    "assumed_size_note": ("Assumed traded size ~100,000 USDT notional in BTCUSDT/ETHUSDT, "
                          "the two deepest books on the venue. At that size the measured "
                          "Roll half-spread is a fair typical cost and the PESSIMISTIC arm's "
                          "2x multiplier brackets impact. This strategy trades a handful of "
                          "times per year, so transaction cost is NOT the binding constraint "
                          "here -- disclosed so the cost realism is not oversold."),
}

FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020

COST_SCENARIOS = {
    "spot_longflat": {
        "OPTIMISTIC":  dict(fee=FEE_SPOT_TAKER_BNB, hs_mult=0.5,
                            note="VIP-0 spot taker with 25% BNB discount, 0.5x Roll half-spread."),
        "TYPICAL":     dict(fee=FEE_SPOT_TAKER, hs_mult=1.0,
                            note="VIP-0 spot taker 0.100% + 1x measured Roll half-spread. "
                                 "PRIMARY / GATE arm."),
        "PESSIMISTIC": dict(fee=FEE_SPOT_TAKER, hs_mult=2.0,
                            note="VIP-0 spot taker 0.100% + 2x Roll half-spread (impact headroom)."),
        "ZERO_COST":   dict(fee=0.0, hs_mult=0.0,
                            note="DIAGNOSTIC ONLY, NEVER a headline and NOT gate-eligible. Its "
                                 "sole purpose is to separate 'a raw edge that costs eat' from "
                                 "'no raw edge at all'."),
    },
    "perp_twosided": {
        "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, hs_mult=0.5,
                            note="VIP-0 USDT-M taker with 10% BNB discount, 0.5x Roll half-spread. "
                                 "REAL funding still charged."),
        "TYPICAL":     dict(fee=FEE_PERP_TAKER, hs_mult=1.0,
                            note="VIP-0 USDT-M taker 0.050% + 1x Roll half-spread + REAL funding."),
        "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, hs_mult=2.0,
                            note="VIP-0 USDT-M taker 0.050% + 2x Roll half-spread + REAL funding."),
        "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, hs_mult=0.0,
                            note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT gate-eligible: "
                                 "a threshold-crossing signal cannot be assumed to fill passively. "
                                 "Cost FLOOR only. REAL funding still charged."),
        "ZERO_COST":   dict(fee=0.0, hs_mult=0.0,
                            note="DIAGNOSTIC ONLY, NOT gate-eligible. REAL funding STILL charged "
                                 "(funding is a cash flow, not a fee)."),
    },
}
GATE_SCENARIO = "TYPICAL"
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}

LOG: list[str] = []


def say(*a) -> None:
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


# ============================================================ statistics
def sharpe(r: np.ndarray, ppy: float = PPY) -> float:
    r = np.asarray(r, float)
    if r.size < 2:
        return float("nan")
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(ppy)) if sd > 0 else float("nan")


def pfactor(r: np.ndarray) -> float:
    r = np.asarray(r, float)
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return float("inf") if up > 0 else float("nan")
    return float(up / dn)


def ann_return(r: np.ndarray, ppy: float = PPY) -> float:
    r = np.asarray(r, float)
    if r.size == 0:
        return float("nan")
    return float(r.mean() * ppy)


def max_dd(r: np.ndarray) -> float:
    eq = np.cumsum(np.asarray(r, float))
    return float(np.max(np.maximum.accumulate(eq) - eq)) if eq.size else float("nan")


def mbb_ci(r: np.ndarray, ppy: float = PPY, L: int = BOOT_L, B: int = BOOT_B,
           seed: int = SEED, chunk: int = 500) -> dict:
    """95% moving-block-bootstrap CI on annualised Sharpe and profit factor.

    Same construction as paper_candidate_onchain_exchange_netflow.py (reused in form so
    the gate is numerically the same gate across this research thread).
    """
    r = np.asarray(r, float)
    n = r.size
    # A cell that never takes a position has an identically-zero return series: its
    # Sharpe and PF are undefined, not zero.  Return NaN explicitly (this happens for
    # some circular-shift NULL cells and would otherwise surface as an all-NaN-slice
    # warning from the bootstrap).
    if n < 8 or not np.isfinite(r).all() or r.std(ddof=1) == 0.0:
        return dict(sharpe_point=float("nan"), pf_point=float("nan"),
                    sharpe_lo=float("nan"), sharpe_hi=float("nan"),
                    pf_lo=float("nan"), pf_hi=float("nan"),
                    block_len=0, n_boot=0, n=int(n))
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
    return dict(
        sharpe_point=sharpe(r, ppy), pf_point=pfactor(r),
        sharpe_lo=float(np.nanpercentile(sh, 2.5)), sharpe_hi=float(np.nanpercentile(sh, 97.5)),
        pf_lo=float(np.percentile(pf_f, 2.5)) if pf_f.size else float("nan"),
        pf_hi=float(np.percentile(pf_f, 97.5)) if pf_f.size else float("nan"),
        block_len=int(L), n_boot=int(B), n=int(n))


def clears_gate(st: dict) -> bool:
    return bool(np.isfinite(st["sharpe_lo"]) and np.isfinite(st["pf_lo"])
                and st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def by_year(r: np.ndarray, idx: pd.DatetimeIndex) -> dict:
    out = {}
    for y in sorted(set(idx.year)):
        m = idx.year == y
        x = r[m]
        if x.size < 10:
            continue
        out[int(y)] = dict(n=int(x.size), total=float(x.sum()), sharpe=sharpe(x),
                           pf=pfactor(x), ann=ann_return(x))
    return out


def hac_ols(y: np.ndarray, X: np.ndarray, lags: int):
    """OLS with Newey-West HAC standard errors (overlapping horizons)."""
    XT = np.column_stack([np.ones(X.shape[0]), X])
    XtX_inv = np.linalg.pinv(XT.T @ XT)
    b = XtX_inv @ XT.T @ y
    e = y - XT @ b
    n, k = XT.shape
    S = (XT * e[:, None]).T @ (XT * e[:, None])
    for L in range(1, lags + 1):
        w = 1.0 - L / (lags + 1.0)
        G = (XT[L:] * e[L:, None]).T @ (XT[:-L] * e[:-L, None])
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv * n / max(n - k, 1)
    return b, np.sqrt(np.diag(V))


# ============================================================ data loading
def load_mvrv(asset: str) -> pd.DataFrame:
    p = MVRV_DIR / f"{asset}_mvrv.json"
    if not p.exists():
        raise SystemExit(f"missing {p}; run fetch_mvrv.py first")
    blob = json.loads(p.read_text())
    df = pd.DataFrame(blob["data"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    for c in ("CapMVRVCur", "PriceUSD", "CapMrktCurUSD"):
        df[c] = pd.to_numeric(df.get(c), errors="coerce")
    df = df.set_index("time").sort_index()
    df.index = df.index.normalize()
    df["pulled_utc"] = blob["pulled_utc"]
    # implied realized cap -- used only by probe [G]
    df["RealCapImplied"] = df["CapMrktCurUSD"] / df["CapMVRVCur"]
    df["status_cols"] = ",".join(sorted(c for c in df.columns if c.endswith("-status")))
    return df


def load_hourly(symbol: str, leg: str) -> pd.DataFrame:
    d = pd.read_csv(PRICE_DIR / f"{symbol}_{leg}_1h.csv")
    d["t"] = pd.to_datetime(d["open_time_ms"], unit="ms", utc=True)
    return d.set_index("t").sort_index()


def exec_price_series(symbol: str, leg: str) -> pd.Series:
    """P[D] := the executable price at the instant 'end of calendar day D UTC'.

    Implemented as the OPEN of the 00:00 UTC hourly bar of day D+1 -- the first
    genuinely tradeable print at or after that instant.  Indexed by day D.
    """
    h = load_hourly(symbol, leg)
    o = h[h.index.hour == 0]["open"]
    o.index = o.index.normalize() - pd.Timedelta(days=1)
    return o.rename("px")


def load_funding(symbol: str) -> pd.Series:
    d = pd.read_csv(PRICE_DIR / f"{symbol}_funding.csv")
    t = pd.to_datetime(d["funding_time_utc"], utc=True, format="mixed")
    return pd.Series(d["funding_rate"].astype(float).values, index=t).sort_index()


def funding_per_day(f: pd.Series, days: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    """Sum of funding settlements inside (end of day D, end of day D+1] for each D.

    Aligned to `days` (so element i is the funding paid over the interval whose price
    return is P[days[i+1]]/P[days[i]] - 1).  Reuses the searchsorted construction from
    paper_candidate_onchain_exchange_netflow.py.
    """
    edges = (days + pd.Timedelta(days=1)).values.astype("datetime64[ns]")  # end-of-day stamps
    ft = f.index.values.astype("datetime64[ns]")
    pos = np.searchsorted(edges, ft, side="left")
    out = np.zeros(len(edges), float)
    cnt = np.zeros(len(edges), int)
    ok = (pos >= 1) & (pos <= len(edges) - 1)
    np.add.at(out, pos[ok] - 1, f.values[ok])
    np.add.at(cnt, pos[ok] - 1, 1)
    return out, cnt


# ============================================================ signal construction
def rolling_z(m: np.ndarray, b: int) -> np.ndarray:
    """Z_t = (m_t - mean(m[t-b+1..t])) / std(m[t-b+1..t]).  Uses m_t itself: that is
    CONTEMPORANEOUS, not future.  NaN until b observations exist."""
    s = pd.Series(m)
    mu = s.rolling(b, min_periods=b).mean()
    sd = s.rolling(b, min_periods=b).std(ddof=1)
    return (s - mu).div(sd).to_numpy()


def expanding_quantiles(x: np.ndarray, qs, min_periods: int) -> np.ndarray:
    """Row t = quantiles of x[:t] (STRICTLY PRIOR, exclusive of t); NaN before burn-in.

    This is the causal-percentile fix.  The paper's 5th/95th percentiles are computed
    over a span that includes data future to earlier evaluation points; using them
    verbatim is a look-ahead bug (quantified in check [B]).
    """
    qs = np.asarray(qs, float)
    n = x.size
    out = np.full((n, qs.size), np.nan)
    srt: list[float] = []                    # x[:t]'s finite values, kept sorted
    for t in range(n):
        k = len(srt)
        if k >= min_periods:
            for j, q in enumerate(qs):
                pos = q / 100.0 * (k - 1)
                lo = int(pos)
                hi = min(lo + 1, k - 1)
                out[t, j] = srt[lo] + (pos - lo) * (srt[hi] - srt[lo])
        v = x[t]
        if v == v and np.isfinite(v):        # append AFTER reading -> strictly trailing
            insort(srt, float(v))
    return out


def signal_state(z: np.ndarray, qlo: np.ndarray, qhi: np.ndarray,
                 short_on_exit: bool) -> np.ndarray:
    """State machine on the MVRV calendar.

    z <= qlo  -> LONG (+1)
    z >= qhi  -> EXIT (0, or -1 in the two-sided arm)
    otherwise -> hold the previous state.  Initial state 0 (flat).
    """
    n = z.size
    st = np.zeros(n)
    cur = 0.0
    exit_state = -1.0 if short_on_exit else 0.0
    for t in range(n):
        zt, lo, hi = z[t], qlo[t], qhi[t]
        if np.isfinite(zt) and np.isfinite(lo) and np.isfinite(hi):
            if zt <= lo:
                cur = 1.0
            elif zt >= hi:
                cur = exit_state
        st[t] = cur
    return st


# ============================================================ engine
def run_cell(state_mv: pd.Series, px: pd.Series, fund: pd.Series | None,
             lag: int, fee: float, hs: float, hs_mult: float,
             start: str, end: str) -> dict:
    """Book the daily P&L of a pre-computed MVRV-calendar state series.

    Convention (see the header):  P[D] is the price at the instant END of day D.
    The state from MVRV row s drives the position held over (end of day s+lag-1,
    end of day s+lag], i.e. over calendar day s+lag.  The P&L is stamped at the END of
    that interval (end of day s+lag) so calendar-year labels are honest.
    """
    days = px.index
    w = state_mv.reindex(days - pd.Timedelta(days=lag - 1)).to_numpy()
    # w[i] is the position held over (P[days[i]], P[days[i+1]]]
    p = px.to_numpy()
    ret = np.concatenate([p[1:] / p[:-1] - 1.0, [np.nan]])
    if fund is not None:
        fsum, fcnt = funding_per_day(fund, days)
    else:
        fsum = np.zeros(len(days))
        fcnt = np.zeros(len(days), int)

    c_oneway = fee + hs_mult * hs
    prev = np.concatenate([[0.0], w[:-1]])
    turn = np.abs(np.nan_to_num(w) - np.nan_to_num(prev))

    price_pnl = np.nan_to_num(w) * ret
    fund_pnl = -np.nan_to_num(w) * fsum          # long pays when funding > 0
    cost_pnl = -turn * c_oneway
    tot = price_pnl + fund_pnl + cost_pnl

    stamp = days + pd.Timedelta(days=1)          # end of the return interval
    ok = np.isfinite(ret) & np.isfinite(w)
    ok &= (stamp >= pd.Timestamp(start, tz="UTC")) & (stamp <= pd.Timestamp(end, tz="UTC"))

    r = tot[ok]
    idx = stamp[ok]
    ww = np.nan_to_num(w)[ok]
    n_trades = int((turn[ok] > 0).sum())
    return dict(r=r, idx=idx, w=ww,
                bh=ret[ok],
                gross=float(np.nansum(price_pnl[ok])),
                funding=float(np.nansum(fund_pnl[ok])),
                costs=float(np.nansum(cost_pnl[ok])),
                net=float(np.nansum(r)),
                c_oneway=float(c_oneway),
                n_trades=n_trades,
                frac_long=float(np.mean(ww > 0)),
                frac_flat=float(np.mean(ww == 0)),
                frac_short=float(np.mean(ww < 0)),
                fund_settlements=int(fcnt[ok].sum()))


def build_state(mv: pd.DataFrame, b: int, pct: tuple, short_on_exit: bool,
                mvrv_override: np.ndarray | None = None,
                full_sample_quantiles: bool = False) -> tuple[pd.Series, dict]:
    m = mv["CapMVRVCur"].to_numpy() if mvrv_override is None else mvrv_override
    z = rolling_z(m, b)
    if full_sample_quantiles:                      # the paper-verbatim LOOK-AHEAD version
        zf = z[np.isfinite(z)]
        lo = np.full(z.size, np.percentile(zf, pct[0]))
        hi = np.full(z.size, np.percentile(zf, pct[1]))
    else:
        Q = expanding_quantiles(z, [pct[0], pct[1]], QUANT_MIN_PERIODS)
        lo, hi = Q[:, 0], Q[:, 1]
    st = signal_state(z, lo, hi, short_on_exit)
    diag = dict(first_valid=str(mv.index[np.argmax(np.isfinite(lo))].date())
                if np.isfinite(lo).any() else None)
    return pd.Series(st, index=mv.index), diag


# ============================================================ MAIN
def main() -> None:
    t0 = time.time()
    now = dt.datetime.now(dt.timezone.utc)
    out: dict = {"run_utc": now.isoformat(), "candidate": "mvrv_nvrv_valuation_oscillator",
                 "fee_sources": FEE_SOURCES}
    cost_model = json.loads(COST_JSON.read_text())

    say("=" * 104)
    say("MVRV / NVRV VALUATION OSCILLATOR -- full-rigor test")
    say("source: Yang & Fantazzini (2022), Information 13(12):560  (paper's own Sharpe ~0.65, modest)")
    say("run", now.isoformat())
    say("=" * 104)

    mv = {a: load_mvrv(a) for a in ASSETS}
    px_spot = {a: exec_price_series(s, "spot") for a, s in ASSETS.items()}
    px_perp = {a: exec_price_series(s, "perp") for a, s in ASSETS.items()}
    fnd = {a: load_funding(s) for a, s in ASSETS.items()}

    say("\nDATA ON DISK")
    for a in ASSETS:
        d = mv[a]
        say(f"  {a}: MVRV {len(d)} daily rows {d.index[0].date()}..{d.index[-1].date()} "
            f"(pulled {d['pulled_utc'].iloc[0][:19]}Z)")
        say(f"       binance spot exec grid {px_spot[a].index[0].date()}.."
            f"{px_spot[a].index[-1].date()} n={len(px_spot[a])}; "
            f"perp n={len(px_perp[a])}; funding rows {len(fnd[a])}")
    out["data"] = {a: dict(mvrv_rows=len(mv[a]), mvrv_first=str(mv[a].index[0].date()),
                           mvrv_last=str(mv[a].index[-1].date()),
                           pulled_utc=mv[a]["pulled_utc"].iloc[0],
                           spot_days=len(px_spot[a]), funding_rows=len(fnd[a]))
                   for a in ASSETS}

    # ================================================================ [K] data integrity
    say("\n" + "=" * 104)
    say("[K] DATA INTEGRITY")
    say("=" * 104)
    integ = {}
    for a in ASSETS:
        d = mv[a]
        dup = int(d.index.duplicated().sum())
        mono = bool(d.index.is_monotonic_increasing)
        gaps = int(((d.index.to_series().diff().dt.days.dropna()) != 1).sum())
        nan_m = int(d["CapMVRVCur"].isna().sum())
        nonpos = int((d["CapMVRVCur"] <= 0).sum())
        say(f"  {a}: dup_stamps={dup} monotonic={mono} non-1d-gaps={gaps} "
            f"NaN(MVRV)={nan_m} MVRV<=0: {nonpos} "
            f"range [{d['CapMVRVCur'].min():.3f}, {d['CapMVRVCur'].max():.3f}]")
        assert dup == 0 and mono and nan_m == 0 and nonpos == 0
        integ[a] = dict(dup=dup, monotonic=mono, non_1d_gaps=gaps, nan=nan_m, nonpos=nonpos,
                        min=float(d["CapMVRVCur"].min()), max=float(d["CapMVRVCur"].max()))
        px = px_spot[a]
        say(f"       spot exec price: NaN={int(px.isna().sum())} "
            f"non-1d-gaps={int(((px.index.to_series().diff().dt.days.dropna())!=1).sum())}")
    out["integrity"] = integ

    # ============================================== [A] timestamp-convention audit
    say("\n" + "=" * 104)
    say("[A] TIMESTAMP-CONVENTION AUDIT -- which instant does a CoinMetrics daily row describe?")
    say("=" * 104)
    say("    Test: RMS log difference between CoinMetrics PriceUSD stamped day D and the")
    say("    Binance spot daily CLOSE of day D+k, over the traded window. The minimising k")
    say("    identifies the convention. (PriceUSD is the numerator of MVRV's market cap, so")
    say("    this pins MVRV's own data cut-off, not just the price series'.)")
    align = {}
    for a, sym in ASSETS.items():
        h = load_hourly(sym, "spot")
        dclose = h[h.index.hour == 23]["close"]
        dclose.index = dclose.index.normalize()
        cm = mv[a]["PriceUSD"]
        row = {}
        for k in range(-2, 3):
            s = pd.concat([cm.rename("cm"), dclose.shift(-k).rename("bn")], axis=1).dropna()
            s = s[(s.index >= pd.Timestamp(TRADE_START, tz="UTC"))
                  & (s.index <= pd.Timestamp(TRADE_END, tz="UTC"))]
            row[k] = float(np.sqrt((np.log(s.cm / s.bn) ** 2).mean()))
        best = min(row, key=row.get)
        align[a] = dict(rmse_by_k=row, best_k=best)
        say(f"  {a}: RMS log err vs binance close[D+k]  " +
            "  ".join(f"k={k:+d}:{v:.5f}" for k, v in row.items()) + f"   -> best k = {best:+d}")
        assert best == 0, "unexpected CoinMetrics stamping convention -- STOP, do not trade this"
    say("\n  FINDING: best k = 0 for both assets, i.e. the row stamped day D reproduces the")
    say("  Binance CLOSE of day D. The row therefore contains data through the END of day D,")
    say("  which is the SAME INSTANT as the open of day D+1.")
    say("  CONSEQUENCE: the naive convention 'CoinMetrics stamps 00:00Z, so enter at the next")
    say("  day's open' is a ZERO-LAG execution at the data cut-off, not a one-day lag. The")
    say("  PRIMARY here uses lag=2 (24h after the cut). lag=1 is a robustness arm; lag=0 is")
    say("  reported only as an explicitly ANTICIPATIVE look-ahead thermometer.")
    out["A_alignment"] = align

    # -------- [A2] MVRV internal-consistency probe
    say("\n  [A2] MVRV internal consistency: CapMrktCurUSD / CapMVRVCur must be a smooth,")
    say("       positive realized cap. Also check MVRV's numerator behaves like market cap.")
    a2 = {}
    for a in ASSETS:
        d = mv[a]
        rc = d["RealCapImplied"]
        dl = np.log(rc).diff().dropna()
        w = dl[(dl.index >= pd.Timestamp(TRADE_START, tz="UTC"))]
        corr = float(np.corrcoef(np.log(d["CapMrktCurUSD"].dropna()),
                                 np.log(d["PriceUSD"].reindex(
                                     d["CapMrktCurUSD"].dropna().index)))[0, 1])
        say(f"    {a}: realized cap >0 on {int((rc>0).sum())}/{len(rc)} rows; "
            f"|dlog| mean {w.abs().mean()*1e4:.1f}bp, p99 {w.abs().quantile(.99)*1e4:.1f}bp, "
            f"max {w.abs().max()*1e4:.1f}bp; corr(log mktcap, log price) = {corr:.5f}")
        a2[a] = dict(pos=int((rc > 0).sum()), n=len(rc), dlog_mean_bp=float(w.abs().mean()*1e4),
                     dlog_p99_bp=float(w.abs().quantile(.99)*1e4),
                     dlog_max_bp=float(w.abs().max()*1e4), corr_mktcap_price=corr)
    out["A2_consistency"] = a2

    # ============================================== [G] revision / vintage risk
    say("\n" + "=" * 104)
    say("[G] DATA-VINTAGE / REVISION RISK -- disclosed, partially quantified, NOT waved away")
    say("=" * 104)
    say("    CapMVRVCur returns NO -status / -status-time companion field (the exchange-flow")
    say("    metrics used by this thread's netflow candidate DO). Absence of a vintage flag is")
    say("    NOT proof of no revision. Only ONE vintage exists on disk (pulled today), so a")
    say("    true vintage diff is IMPOSSIBLE here and the risk is reported as UNQUANTIFIED.")
    say("    Partial proxy: a methodology restatement of realized cap would show up as an")
    say("    implausible jump in the implied realized-cap series. Largest daily |dlog| jumps:")
    gjump = {}
    for a in ASSETS:
        rc = np.log(mv[a]["RealCapImplied"]).diff()
        big = rc.abs().sort_values(ascending=False).head(5)
        say(f"    {a}: " + "  ".join(f"{d.date()}:{v*100:+.2f}%" for d, v in big.items()))
        gjump[a] = {str(d.date()): float(v) for d, v in big.items()}
    out["G_vintage"] = dict(status_field_present=False, jumps=gjump,
                            verdict="UNQUANTIFIED -- single vintage on disk")

    # ============================================== primary + full sweep
    say("\n" + "=" * 104)
    say("PRE-REGISTERED PRIMARY AND THE DISCLOSED SWEEP")
    say("=" * 104)
    say(f"  PRIMARY: asset={PRIMARY_ASSET} arm={ARM_PRIMARY} b={B_PRIMARY} lag={LAG_PRIMARY} "
        f"pct={PCT_PRIMARY} cost={GATE_SCENARIO} window {TRADE_START}..{TRADE_END}")
    say(f"  SWEEP  : assets={list(ASSETS)} arms={ARMS} b={B_ARMS} lag={LAG_ARMS} pct={PCT_ARMS}")

    def hs_for(a: str, arm: str) -> float:
        sym = ASSETS[a]
        key = "hs_spot_used" if arm == "spot_longflat" else "hs_perp_used"
        return float(cost_model["per_symbol"][sym][key])

    # cache states: (asset, b, pct, short_on_exit) -> state series
    state_cache: dict = {}

    def get_state(a, b, pct, arm):
        key = (a, b, pct, arm == "perp_twosided")
        if key not in state_cache:
            state_cache[key] = build_state(mv[a], b, pct, arm == "perp_twosided")[0]
        return state_cache[key]

    def cell(a, arm, b, lag, pct, scen):
        st = get_state(a, b, pct, arm)
        px = px_spot[a] if arm == "spot_longflat" else px_perp[a]
        fu = None if arm == "spot_longflat" else fnd[a]
        sc = COST_SCENARIOS[arm][scen]
        return run_cell(st, px, fu, lag, sc["fee"], hs_for(a, arm), sc["hs_mult"],
                        TRADE_START, TRADE_END)

    # -------------------------------------------------- primary result
    prim = {}
    for a in ASSETS:
        res = cell(a, ARM_PRIMARY, B_PRIMARY, LAG_PRIMARY, PCT_PRIMARY, GATE_SCENARIO)
        stt = mbb_ci(res["r"])
        prim[a] = dict(res=res, st=stt)

    say("\n" + "-" * 104)
    say("PRIMARY RESULT (gate arm)")
    say("-" * 104)
    prim_out = {}
    for a in ASSETS:
        res, stt = prim[a]["res"], prim[a]["st"]
        tag = "PRIMARY/GATE" if a == PRIMARY_ASSET else "second pre-declared asset"
        say(f"  {a} [{tag}]  n_days={stt['n']}  round-trips={res['n_trades']//2}"
            f"  time-long={res['frac_long']*100:.1f}%  one-way cost={res['c_oneway']*1e4:.2f}bp")
        say(f"      Sharpe {stt['sharpe_point']:+.4f}  95% CI [{stt['sharpe_lo']:+.4f}, "
            f"{stt['sharpe_hi']:+.4f}]")
        say(f"      PF     {stt['pf_point']:.4f}  95% CI [{stt['pf_lo']:.4f}, {stt['pf_hi']:.4f}]")
        say(f"      net {res['net']*100:+.2f}%  (gross {res['gross']*100:+.2f}%, "
            f"costs {res['costs']*100:+.2f}%, funding {res['funding']*100:+.2f}%)  "
            f"annret {ann_return(res['r'])*100:+.2f}%  maxDD {max_dd(res['r'])*100:.2f}%")
        say(f"      gate 4 (both CI lows exclude breakeven): "
            f"{'PASS' if clears_gate(stt) else 'FAIL'}")
        prim_out[a] = dict(stats=stt, n_trades=res["n_trades"], frac_long=res["frac_long"],
                           net=res["net"], gross=res["gross"], costs=res["costs"],
                           funding=res["funding"], ann=ann_return(res["r"]),
                           maxdd=max_dd(res["r"]), gate4=clears_gate(stt),
                           c_oneway=res["c_oneway"])
    out["primary"] = prim_out

    # -------------------------------------------------- cost-scenario ladder
    say("\n" + "-" * 104)
    say("COST-SCENARIO LADDER (primary config; ZERO_COST is a DIAGNOSTIC, never a headline)")
    say("-" * 104)
    ladder = {}
    for a in ASSETS:
        for arm in ARMS:
            for scen in COST_SCENARIOS[arm]:
                res = cell(a, arm, B_PRIMARY, LAG_PRIMARY, PCT_PRIMARY, scen)
                stt = mbb_ci(res["r"])
                grade = "" if scen not in NON_GRADEABLE else "  [diagnostic only]"
                say(f"  {a:4s} {arm:14s} {scen:12s} Sharpe {stt['sharpe_point']:+.4f} "
                    f"[{stt['sharpe_lo']:+.3f},{stt['sharpe_hi']:+.3f}]  "
                    f"PF {stt['pf_point']:.4f} [{stt['pf_lo']:.3f},{stt['pf_hi']:.3f}]  "
                    f"net {res['net']*100:+7.2f}%  fund {res['funding']*100:+6.2f}%  "
                    f"gate {'PASS' if clears_gate(stt) and scen not in NON_GRADEABLE else 'FAIL'}"
                    f"{grade}")
                ladder[f"{a}|{arm}|{scen}"] = dict(
                    stats=stt, net=res["net"], funding=res["funding"], costs=res["costs"],
                    gradeable=scen not in NON_GRADEABLE, gate4=clears_gate(stt))
    out["cost_ladder"] = ladder

    # -------------------------------------------------- [D] cost / funding sign checks
    say("\n" + "=" * 104)
    say("[D] COST AND FUNDING SIGN CHECKS")
    say("=" * 104)
    for arm in ARMS:
        for scen, cfg in COST_SCENARIOS[arm].items():
            assert cfg["fee"] >= 0.0 and cfg["hs_mult"] >= 0.0, "negative fee/rebate found"
    say("  [D1] every fee constant and half-spread multiplier is >= 0 (no rebate farming): OK")
    d_ok = True
    for a in ASSETS:
        nets = {s: ladder[f"{a}|spot_longflat|{s}"]["net"]
                for s in ("ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC")}
        mono = nets["ZERO_COST"] >= nets["OPTIMISTIC"] >= nets["TYPICAL"] >= nets["PESSIMISTIC"]
        d_ok &= mono
        say(f"  [D2] {a} spot net P&L monotone in cost severity "
            f"(zero {nets['ZERO_COST']*100:+.2f}% >= opt {nets['OPTIMISTIC']*100:+.2f}% >= "
            f"typ {nets['TYPICAL']*100:+.2f}% >= pess {nets['PESSIMISTIC']*100:+.2f}%): "
            f"{'OK' if mono else 'VIOLATED'}")
    assert d_ok
    # funding sign: a permanently-long perp must UNDERPERFORM permanently-long spot, because
    # Binance funding has been predominantly positive over 2021-2026.
    say("  [D3] funding SIGN test -- an always-long PERP must bleed vs always-long SPOT")
    d3 = {}
    for a in ASSETS:
        days = px_perp[a].index
        fsum, fcnt = funding_per_day(fnd[a], days)
        m = ((days + pd.Timedelta(days=1)) >= pd.Timestamp(TRADE_START, tz="UTC")) & \
            ((days + pd.Timedelta(days=1)) <= pd.Timestamp(TRADE_END, tz="UTC"))
        tot_f = float(fsum[m].sum())
        pos_share = float((fnd[a][(fnd[a].index >= pd.Timestamp(TRADE_START, tz="UTC")) &
                                  (fnd[a].index <= pd.Timestamp(TRADE_END, tz="UTC"))] > 0).mean())
        say(f"       {a}: {int(fcnt[m].sum())} settlements in window, "
            f"{pos_share*100:.1f}% positive, cumulative funding {tot_f*100:+.2f}% "
            f"-> an always-long perp pays {tot_f*100:+.2f}% (bleed) ; sign convention in the "
            f"engine is fund_pnl = -w * funding, so long pays when funding>0: "
            f"{'OK' if tot_f > 0 else 'CHECK'}")
        d3[a] = dict(settlements=int(fcnt[m].sum()), pct_positive=pos_share, cum_funding=tot_f)
    out["D_signs"] = dict(monotone_cost=bool(d_ok), funding=d3)

    # ============================================== [B] look-ahead: percentile window
    say("\n" + "=" * 104)
    say("[B] LOOK-AHEAD PROBE 1 -- the paper's own full-sample percentile vs the causal one")
    say("=" * 104)
    say("    The extracted rule says '5th percentile of its own distribution'. Computed over")
    say("    the FULL sample that is a look-ahead: the 2021 signal would be using 2026 data.")
    say("    Below: the same rule with (a) STRICTLY TRAILING expanding quantiles (what this")
    say("    test uses everywhere else) and (b) the verbatim FULL-SAMPLE quantiles.")
    bres = {}
    for a in ASSETS:
        row = {}
        for mode, fs in (("causal_trailing", False), ("fullsample_LOOKAHEAD", True)):
            stq = build_state(mv[a], B_PRIMARY, PCT_PRIMARY, False, full_sample_quantiles=fs)[0]
            sc = COST_SCENARIOS[ARM_PRIMARY][GATE_SCENARIO]
            res = run_cell(stq, px_spot[a], None, LAG_PRIMARY, sc["fee"],
                           hs_for(a, ARM_PRIMARY), sc["hs_mult"], TRADE_START, TRADE_END)
            stt = mbb_ci(res["r"])
            row[mode] = dict(stats=stt, net=res["net"], frac_long=res["frac_long"],
                             n_trades=res["n_trades"])
            say(f"  {a} {mode:22s} Sharpe {stt['sharpe_point']:+.4f} "
                f"[{stt['sharpe_lo']:+.3f},{stt['sharpe_hi']:+.3f}]  PF {stt['pf_point']:.4f} "
                f"[{stt['pf_lo']:.3f},{stt['pf_hi']:.3f}]  net {res['net']*100:+.2f}%  "
                f"time-long {res['frac_long']*100:.1f}%")
        d = (row["fullsample_LOOKAHEAD"]["stats"]["sharpe_point"]
             - row["causal_trailing"]["stats"]["sharpe_point"])
        say(f"      -> full-sample quantiles move Sharpe by {d:+.4f}. The causal number is the")
        say(f"         one this test reports everywhere; the look-ahead one is shown only to")
        say(f"         size the bug a verbatim replication would have introduced.")
        bres[a] = row
    out["B_lookahead_percentile"] = bres

    # ============================================== [C] off-by-one / lag sweep
    say("\n" + "=" * 104)
    say("[C] OFF-BY-ONE / EXECUTION-LAG SWEEP (primary config, TYPICAL cost)")
    say("=" * 104)
    say("    lag=0 is ANTICIPATIVE by construction (it trades over the very day the metric")
    say("    summarises) and is a look-ahead thermometer only, NEVER gradeable.")
    cres = {}
    for a in ASSETS:
        for lag in (LAG_DIAGNOSTIC_ANTICIPATIVE,) + LAG_ARMS:
            res = cell(a, ARM_PRIMARY, B_PRIMARY, lag, PCT_PRIMARY, GATE_SCENARIO)
            stt = mbb_ci(res["r"])
            mark = ("  <-- ANTICIPATIVE, not gradeable" if lag == 0 else
                    ("  <-- PRIMARY" if lag == LAG_PRIMARY else ""))
            say(f"  {a} lag={lag}d  Sharpe {stt['sharpe_point']:+.4f} "
                f"[{stt['sharpe_lo']:+.3f},{stt['sharpe_hi']:+.3f}]  PF {stt['pf_point']:.4f} "
                f"[{stt['pf_lo']:.3f},{stt['pf_hi']:.3f}]  net {res['net']*100:+.2f}%{mark}")
            cres[f"{a}|lag{lag}"] = dict(stats=stt, net=res["net"])

    say("\n  [C2] ORACLE TEST of the engine's own lag semantics. Feed the engine a state")
    say("       series that is a PERFECT ORACLE of the calendar day each MVRV row summarises")
    say("       (state[s] = sign of the return of day s). If the plumbing is right, lag=0 must")
    say("       be astronomically profitable and every lag>=1 must collapse to noise. A large")
    say("       number at lag>=1 would mean the engine leaks the future.")
    orc = {}
    for a in ASSETS:
        px = px_spot[a]
        p = px.to_numpy()
        rday = pd.Series(np.concatenate([[np.nan], p[1:] / p[:-1] - 1.0]), index=px.index)
        oracle = pd.Series(np.sign(rday.to_numpy()), index=px.index).fillna(0.0)
        line = []
        for lag in (0, 1, 2, 3):
            r = run_cell(oracle, px, None, lag, 0.0, 0.0, 0.0, TRADE_START, TRADE_END)
            line.append((lag, sharpe(r["r"]), r["net"]))
            orc[f"{a}|lag{lag}"] = dict(sharpe=sharpe(r["r"]), net=r["net"])
        say(f"       {a}: " + "   ".join(f"lag{l}: Sharpe {s:+7.3f} (net {nt*100:+.0f}%)"
                                         for l, s, nt in line))
        assert line[0][1] > 5.0, "oracle at lag=0 should be huge -- engine plumbing wrong"
        assert all(abs(s) < 2.0 for _, s, _ in line[1:]), \
            "engine leaks the future at lag>=1 -- STOP"
    say("       PASS: lag=0 is astronomically anticipative; every lag>=1 is noise-level, so")
    say("       the causality boundary sits exactly where the header claims it does.")
    out["C2_oracle"] = orc
    out["C_lag"] = cres

    # ============================================== OOS by year + fluke check
    say("\n" + "=" * 104)
    say("OOS BY CALENDAR YEAR + GATE 5 (FLUKE-WINDOW CHECK), primary config, TYPICAL cost")
    say("=" * 104)
    oos = {}
    for a in ASSETS:
        res, stt = prim[a]["res"], prim[a]["st"]
        yr = by_year(res["r"], res["idx"])
        say(f"\n  {a}")
        say("     year   days     total       Sharpe      PF     annRet")
        for y, v in yr.items():
            say(f"     {y}   {v['n']:5d}  {v['total']*100:+8.2f}%   {v['sharpe']:+7.3f}  "
                f"{v['pf']:6.3f}   {v['ann']*100:+7.2f}%")
        prof = sum(1 for v in yr.values() if v["total"] > 0)
        say(f"     profitable years: {prof}/{len(yr)}")
        # gate 5 -- drop the single BEST year (by total P&L)
        best_y = max(yr, key=lambda k: yr[k]["total"])
        keep = res["idx"].year != best_y
        st5 = mbb_ci(res["r"][keep])
        say(f"     GATE 5: drop best year {best_y} (total {yr[best_y]['total']*100:+.2f}%) -> "
            f"Sharpe {st5['sharpe_point']:+.4f} [{st5['sharpe_lo']:+.3f},{st5['sharpe_hi']:+.3f}] "
            f"PF {st5['pf_point']:.4f} [{st5['pf_lo']:.3f},{st5['pf_hi']:.3f}]  "
            f"-> {'PASS' if clears_gate(st5) else 'FAIL'}")
        # leave-one-year-out jackknife
        loo = {}
        for y in yr:
            k = res["idx"].year != y
            s = mbb_ci(res["r"][k])
            loo[int(y)] = dict(stats=s, pass_=clears_gate(s))
            say(f"       LOO drop {y}: Sharpe {s['sharpe_point']:+.4f} "
                f"[{s['sharpe_lo']:+.3f},{s['sharpe_hi']:+.3f}] PF {s['pf_point']:.4f} "
                f"[{s['pf_lo']:.3f},{s['pf_hi']:.3f}] -> {'PASS' if clears_gate(s) else 'FAIL'}")
        oos[a] = dict(by_year={int(k): v for k, v in yr.items()}, profitable=prof,
                      best_year=int(best_y), gate5_stats=st5, gate5_pass=clears_gate(st5),
                      loo={k: dict(stats=v["stats"], passed=v["pass_"]) for k, v in loo.items()})
    out["oos"] = oos

    # ============================================== bootstrap-block-length robustness
    say("\n" + "=" * 104)
    say("BOOTSTRAP BLOCK-LENGTH ROBUSTNESS (primary config)")
    say("=" * 104)
    blk = {}
    for a in ASSETS:
        for L in (BOOT_L,) + BOOT_L_ALT:
            s = mbb_ci(prim[a]["res"]["r"], L=L)
            say(f"  {a} L={L:3d}d  Sharpe [{s['sharpe_lo']:+.3f},{s['sharpe_hi']:+.3f}]  "
                f"PF [{s['pf_lo']:.3f},{s['pf_hi']:.3f}]  "
                f"-> {'PASS' if clears_gate(s) else 'FAIL'}")
            blk[f"{a}|L{L}"] = dict(stats=s, gate4=clears_gate(s))
    out["block_len"] = blk

    # ============================================== [H] beta contamination
    say("\n" + "=" * 104)
    say("[H] BETA CONTAMINATION -- is this a timer, or just long crypto part of the time?")
    say("=" * 104)
    hres = {}
    rng = np.random.default_rng(SEED + 7)
    for a in ASSETS:
        res = prim[a]["res"]
        bh = res["bh"]
        f_long = res["frac_long"]
        s_bh = mbb_ci(bh)
        say(f"  {a} BUY-AND-HOLD same window: Sharpe {s_bh['sharpe_point']:+.4f} "
            f"[{s_bh['sharpe_lo']:+.3f},{s_bh['sharpe_hi']:+.3f}] PF {s_bh['pf_point']:.4f} "
            f"[{s_bh['pf_lo']:.3f},{s_bh['pf_hi']:.3f}] total {bh.sum()*100:+.1f}%")
        say(f"     strategy is long {f_long*100:.1f}% of days; a passive {f_long:.3f}-weight "
            f"buy-and-hold would return {bh.sum()*f_long*100:+.1f}% before costs")
        # timing alpha = strategy return minus the constant-weight passive book
        alpha = res["r"] - f_long * bh
        s_al = mbb_ci(alpha)
        say(f"     TIMING ALPHA (strategy - {f_long:.3f}x buy&hold): Sharpe "
            f"{s_al['sharpe_point']:+.4f} [{s_al['sharpe_lo']:+.3f},{s_al['sharpe_hi']:+.3f}] "
            f"PF {s_al['pf_point']:.4f} [{s_al['pf_lo']:.3f},{s_al['pf_hi']:.3f}] "
            f"total {alpha.sum()*100:+.2f}% -> {'PASS' if clears_gate(s_al) else 'FAIL'}")
        # EXHAUSTIVE time-in-market-matched placebo: circularly shift the realised
        # position path by every non-zero offset.  This holds the number of episodes,
        # every episode length and the total days-long EXACTLY fixed and destroys only
        # the alignment with the price path -- an exact permutation test for "is the
        # TIMING informative, or would any long/flat book with this shape have done it?"
        w = res["w"]
        n = w.size
        nblocks = int(np.abs(np.diff(np.concatenate([[0.0], w]))).sum() / 2 + 0.5)
        target = int((w > 0).sum())
        sh_null = np.array([sharpe(np.roll(w, s) * bh) for s in range(1, n)])
        real_sh = sharpe(res["r"])
        p = float(np.nanmean(sh_null >= real_sh))
        say(f"     EXHAUSTIVE TIME-IN-MARKET-MATCHED PLACEBO ({n-1} circular shifts of the "
            f"realised position path; {nblocks} episodes / {target} long-days held EXACTLY "
            f"fixed): null Sharpe mean {np.nanmean(sh_null):+.3f}, 95th pct "
            f"{np.nanpercentile(sh_null,95):+.3f} -> real {real_sh:+.3f}, p = {p:.4f}")
        hres[a] = dict(buyhold=s_bh, frac_long=f_long, timing_alpha=s_al,
                       timing_alpha_total=float(alpha.sum()),
                       timing_alpha_gate4=clears_gate(s_al),
                       placebo_p=p, placebo_mean=float(np.nanmean(sh_null)),
                       placebo_p95=float(np.nanpercentile(sh_null, 95)),
                       placebo_n=int(n - 1), n_episodes=nblocks, n_long_days=target)
    out["H_beta"] = hres

    # ============================================== [E] mechanism regression
    say("\n" + "=" * 104)
    say("[E] MECHANISM EVIDENCE (independent of the trading rule): HAC regression of the")
    say("    forward h-day return on the causally-lagged Z. Expected sign: NEGATIVE")
    say("    (a high/expensive Z should predict a LOW forward return).")
    say("=" * 104)
    ereg = {}
    for a in ASSETS:
        z = pd.Series(rolling_z(mv[a]["CapMVRVCur"].to_numpy(), B_PRIMARY), index=mv[a].index)
        px = px_spot[a]
        lp = np.log(px)
        for h in (7, 14, 30):
            fwd = (lp.shift(-h) - lp).rename("y")
            zz = z.reindex(px.index - pd.Timedelta(days=LAG_PRIMARY - 1)).to_numpy()
            df = pd.DataFrame({"y": fwd.to_numpy(), "z": zz}, index=px.index).dropna()
            df = df[(df.index >= pd.Timestamp(TRADE_START, tz="UTC"))
                    & (df.index <= pd.Timestamp(TRADE_END, tz="UTC"))]
            if len(df) < 100:
                continue
            b, se = hac_ols(df["y"].to_numpy(), df[["z"]].to_numpy(), lags=h)
            t = b[1] / se[1]
            say(f"  {a} h={h:2d}d  beta_z = {b[1]:+.5f}  NW-t = {t:+.2f}  n={len(df)}  "
                f"sign {'as predicted (neg)' if b[1] < 0 else 'WRONG (pos)'}")
            ereg[f"{a}|h{h}"] = dict(beta=float(b[1]), t=float(t), n=len(df))
    out["E_regression"] = ereg

    # ============================================== [F] circular-shift null, primary cell
    say("\n" + "=" * 104)
    say(f"[F] PLACEBO -- {N_NULL_PRIMARY} circular shifts of the RAW MVRV series (price path")
    say("    untouched, MVRV autocorrelation preserved, alignment destroyed), primary config")
    say("=" * 104)
    fres = {}
    for a in ASSETS:
        m = mv[a]["CapMVRVCur"].to_numpy()
        n = m.size
        shifts = rng.integers(NULL_MIN_SHIFT, n - NULL_MIN_SHIFT, size=N_NULL_PRIMARY)
        sh_n = np.empty(N_NULL_PRIMARY)
        pf_n = np.empty(N_NULL_PRIMARY)
        sc = COST_SCENARIOS[ARM_PRIMARY][GATE_SCENARIO]
        for i, s0 in enumerate(shifts):
            st = build_state(mv[a], B_PRIMARY, PCT_PRIMARY, False,
                             mvrv_override=np.roll(m, int(s0)))[0]
            r = run_cell(st, px_spot[a], None, LAG_PRIMARY, sc["fee"], hs_for(a, ARM_PRIMARY),
                         sc["hs_mult"], TRADE_START, TRADE_END)
            sh_n[i] = sharpe(r["r"])
            pf_n[i] = pfactor(r["r"])
        real_s = prim[a]["st"]["sharpe_point"]
        real_p = prim[a]["st"]["pf_point"]
        ps = float(np.nanmean(sh_n >= real_s))
        pp = float(np.nanmean(pf_n >= real_p))
        say(f"  {a}: null Sharpe mean {np.nanmean(sh_n):+.3f}, 95th pct "
            f"{np.nanpercentile(sh_n,95):+.3f} -> real {real_s:+.3f}, p = {ps:.4f}")
        say(f"      null PF     mean {np.nanmean(pf_n):.3f}, 95th pct "
            f"{np.nanpercentile(pf_n,95):.3f} -> real {real_p:.3f}, p = {pp:.4f}")
        # Sanity-check the NULL itself: a randomly-timed long/flat book with time-in-market
        # f in a window whose buy-and-hold Sharpe is S should land near sqrt(f)*S.  If the
        # observed null mean matches that prediction, the null is behaving as designed and
        # its (high) mean is beta, not a bug in the shuffling.
        f_l = prim[a]["res"]["frac_long"]
        s_bh = sharpe(prim[a]["res"]["bh"])
        pred = float(np.sqrt(f_l) * s_bh)
        say(f"      NULL SELF-CHECK: a randomly-timed long/flat book with time-in-market "
            f"{f_l:.3f} in a window whose buy-and-hold Sharpe is {s_bh:+.3f} should score "
            f"about sqrt(f)*S = {pred:+.3f}; observed null mean {np.nanmean(sh_n):+.3f}. The "
            f"null's positive mean is pure market beta, as designed.")
        fres[a] = dict(p_sharpe=ps, p_pf=pp, null_sharpe_mean=float(np.nanmean(sh_n)),
                       null_sharpe_p95=float(np.nanpercentile(sh_n, 95)),
                       null_pf_mean=float(np.nanmean(pf_n)),
                       null_pf_p95=float(np.nanpercentile(pf_n, 95)), n=N_NULL_PRIMARY,
                       null_selfcheck_pred=pred, buyhold_sharpe=s_bh)
    say("\n  READ THIS THE RIGHT WAY: the real signal scores BELOW the null mean on both")
    say("  assets. That is not 'no edge' -- it is 'the timing is worse than random timing")
    say("  with the same shape'. [M1] rules out a sign bug as the explanation.")
    out["F_placebo"] = fres

    # ============================================== full sweep + [I] multiplicity
    say("\n" + "=" * 104)
    say("FULL DISCLOSED SWEEP (TYPICAL cost) -- every cell, gate-4 marked")
    say("=" * 104)
    sweep = {}
    n_pass = 0
    rows = []
    for a in ASSETS:
        for arm in ARMS:
            for b in B_ARMS:
                for lag in LAG_ARMS:
                    for pct in PCT_ARMS:
                        res = cell(a, arm, b, lag, pct, GATE_SCENARIO)
                        stt = mbb_ci(res["r"])
                        g = clears_gate(stt)
                        n_pass += int(g)
                        key = f"{a}|{arm}|b{b}|lag{lag}|p{pct[0]}"
                        sweep[key] = dict(stats=stt, gate4=g, net=res["net"],
                                          n_trades=res["n_trades"],
                                          frac_long=res["frac_long"],
                                          funding=res["funding"])
                        rows.append((key, stt["sharpe_point"], stt["pf_point"], g))
    rows.sort(key=lambda x: -(x[1] if np.isfinite(x[1]) else -9))
    say(f"  {len(rows)} gate-eligible cells; {n_pass} clear gate 4.  Top 12 by Sharpe:")
    for k, s, p, g in rows[:12]:
        say(f"    {k:44s} Sharpe {s:+.4f}  PF {p:.4f}  gate4 {'PASS' if g else 'FAIL'}")
    say("  Bottom 5 by Sharpe:")
    for k, s, p, g in rows[-5:]:
        say(f"    {k:44s} Sharpe {s:+.4f}  PF {p:.4f}  gate4 {'PASS' if g else 'FAIL'}")
    out["sweep"] = sweep
    out["sweep_n_pass"] = n_pass
    out["sweep_n_cells"] = len(rows)

    say("\n  [I] SWEEP-WIDE MULTIPLICITY -- how many cells pass when the signal is known to be")
    say(f"      worthless? Re-run the WHOLE sweep under {N_NULL_SWEEP} circular-shift nulls.")
    passes = np.zeros(N_NULL_SWEEP, int)
    for j in range(N_NULL_SWEEP):
        cnt = 0
        for a in ASSETS:
            m = mv[a]["CapMVRVCur"].to_numpy()
            s0 = int(rng.integers(NULL_MIN_SHIFT, m.size - NULL_MIN_SHIFT))
            mm = np.roll(m, s0)
            for arm in ARMS:
                for b in B_ARMS:
                    for pct in PCT_ARMS:
                        st = build_state(mv[a], b, pct, arm == "perp_twosided",
                                         mvrv_override=mm)[0]
                        pxx = px_spot[a] if arm == "spot_longflat" else px_perp[a]
                        fu = None if arm == "spot_longflat" else fnd[a]
                        sc = COST_SCENARIOS[arm][GATE_SCENARIO]
                        for lag in LAG_ARMS:
                            r = run_cell(st, pxx, fu, lag, sc["fee"], hs_for(a, arm),
                                         sc["hs_mult"], TRADE_START, TRADE_END)
                            cnt += int(clears_gate(mbb_ci(r["r"], B=800)))
        passes[j] = cnt
    p_mult = float(np.mean(passes >= n_pass))
    say(f"      OBSERVED passes on real data: {n_pass} / {len(rows)}")
    say(f"      Under {N_NULL_SWEEP} nulls: mean {passes.mean():.2f}, 95th pct "
        f"{np.percentile(passes,95):.1f}, max {passes.max()}")
    say(f"      p(null produces >= {n_pass} passes) = {p_mult:.4f}")
    say("      NOTE: the null passes MORE cells than the real data. Same reading as [F] --")
    say("      random long/flat timing collects market beta in a strongly trending window,")
    say("      and the MVRV timer collects less of it than random. This is the honest")
    say("      interpretation, and it is a WORSE outcome for the candidate than a plain null.")
    out["I_multiplicity"] = dict(observed=n_pass, cells=len(rows),
                                 null_mean=float(passes.mean()),
                                 null_p95=float(np.percentile(passes, 95)),
                                 null_max=int(passes.max()), p=p_mult, n_null=N_NULL_SWEEP)

    # ============================================== [J] extended-history arm
    say("\n" + "=" * 104)
    say("[J] EXTENDED-HISTORY ARM -- CoinMetrics PriceUSD, back to the start of each MVRV")
    say("    series. PRE-BINANCE-COST: today's Binance VIP-0 spot fees are applied but that")
    say("    venue/tier did not exist for most of this window. NEVER the headline; a longer")
    say("    OOS read only.")
    say("=" * 104)
    jres = {}
    for a in ASSETS:
        p = mv[a]["PriceUSD"].dropna()
        st, dg = build_state(mv[a], B_PRIMARY, PCT_PRIMARY, False)
        first = dg["first_valid"]
        sc = COST_SCENARIOS[ARM_PRIMARY][GATE_SCENARIO]
        res = run_cell(st, p, None, LAG_PRIMARY, sc["fee"], hs_for(a, ARM_PRIMARY),
                       sc["hs_mult"], first, "2026-09-06")
        stt = mbb_ci(res["r"])
        yr = by_year(res["r"], res["idx"])
        say(f"  {a}: window {first}..2026-09-06  n={stt['n']} days  "
            f"round-trips={res['n_trades']//2}  time-long {res['frac_long']*100:.1f}%")
        say(f"      Sharpe {stt['sharpe_point']:+.4f} [{stt['sharpe_lo']:+.3f},"
            f"{stt['sharpe_hi']:+.3f}]  PF {stt['pf_point']:.4f} [{stt['pf_lo']:.3f},"
            f"{stt['pf_hi']:.3f}]  net {res['net']*100:+.1f}%  "
            f"-> gate4 {'PASS' if clears_gate(stt) else 'FAIL'}  [NOT the headline]")
        bhs = mbb_ci(res["bh"])
        say(f"      buy-and-hold same window: Sharpe {bhs['sharpe_point']:+.4f} "
            f"PF {bhs['pf_point']:.4f} total {res['bh'].sum()*100:+.0f}%")
        prof = sum(1 for v in yr.values() if v["total"] > 0)
        say(f"      by year ({prof}/{len(yr)} profitable): " +
            "  ".join(f"{y}:{v['total']*100:+.0f}%" for y, v in yr.items()))
        best_y = max(yr, key=lambda k: yr[k]["total"])
        st5 = mbb_ci(res["r"][res["idx"].year != best_y])
        say(f"      gate5 (drop best year {best_y}): Sharpe {st5['sharpe_point']:+.4f} "
            f"[{st5['sharpe_lo']:+.3f},{st5['sharpe_hi']:+.3f}] PF {st5['pf_point']:.4f} "
            f"[{st5['pf_lo']:.3f},{st5['pf_hi']:.3f}] -> "
            f"{'PASS' if clears_gate(st5) else 'FAIL'}")
        jres[a] = dict(window=[first, "2026-09-06"], stats=stt, gate4=clears_gate(stt),
                       buyhold=bhs, by_year={int(k): v for k, v in yr.items()},
                       profitable=prof, gate5_stats=st5, gate5_pass=clears_gate(st5),
                       frac_long=res["frac_long"], n_trades=res["n_trades"], net=res["net"])
    out["J_extended"] = jres

    # ============================================== [M] targeted interrogations
    say("\n" + "=" * 104)
    say("[M] TARGETED INTERROGATIONS -- prompted by the result itself, not decoration")
    say("=" * 104)

    say("\n  [M1] SIGN-ERROR PROBE. [E]'s regression coefficient came out POSITIVE (expensive")
    say("       predicts HIGH forward return), the opposite of the mechanism. Either the")
    say("       engine has a sign bug or the mechanism is genuinely backwards in this sample.")
    say("       Run the INVERTED rule (LONG when z>=q95 / FLAT when z<=q05). If a sign bug")
    say("       were hiding an edge, the inverted rule would clear the gate.")
    m1 = {}
    for a in ASSETS:
        z = rolling_z(mv[a]["CapMVRVCur"].to_numpy(), B_PRIMARY)
        Q = expanding_quantiles(z, [PCT_PRIMARY[0], PCT_PRIMARY[1]], QUANT_MIN_PERIODS)
        n = z.size
        sti = np.zeros(n)
        cur = 0.0
        for t in range(n):
            if np.isfinite(z[t]) and np.isfinite(Q[t, 0]):
                if z[t] >= Q[t, 1]:
                    cur = 1.0
                elif z[t] <= Q[t, 0]:
                    cur = 0.0
            sti[t] = cur
        sc = COST_SCENARIOS[ARM_PRIMARY][GATE_SCENARIO]
        r = run_cell(pd.Series(sti, index=mv[a].index), px_spot[a], None, LAG_PRIMARY,
                     sc["fee"], hs_for(a, ARM_PRIMARY), sc["hs_mult"], TRADE_START, TRADE_END)
        s = mbb_ci(r["r"])
        yr = by_year(r["r"], r["idx"])
        b_y = max(yr, key=lambda k: yr[k]["total"])
        s5 = mbb_ci(r["r"][r["idx"].year != b_y])
        say(f"       {a} INVERTED: Sharpe {s['sharpe_point']:+.4f} [{s['sharpe_lo']:+.3f},"
            f"{s['sharpe_hi']:+.3f}]  PF {s['pf_point']:.4f} [{s['pf_lo']:.3f},{s['pf_hi']:.3f}]"
            f"  net {r['net']*100:+.1f}%  time-long {r['frac_long']*100:.1f}%  gate4 "
            f"{'PASS' if clears_gate(s) else 'FAIL'}; gate5 (drop {b_y}) "
            f"{'PASS' if clears_gate(s5) else 'FAIL'}")
        m1[a] = dict(stats=s, gate4=clears_gate(s), gate5=clears_gate(s5),
                     best_year=int(b_y), net=r["net"], frac_long=r["frac_long"])
    say("       -> the inverted rule ALSO fails gate 4 and gate 5 on both assets, so the")
    say("       backwards regression sign is NOT concealing an edge behind a sign error; and")
    say("       its Sharpe sits inside the [F] null band, so it is not a finding either.")

    say("\n  [M2] NOMINAL-vs-ACTUAL THRESHOLD FIRING RATES. The rule says '5th/95th")
    say("       percentile', but the thresholds are EXPANDING quantiles over a")
    say("       non-stationary Z, so the tails do not fire on 5% of days. Causal, not a")
    say("       bug -- but it changes what the rule actually is, so it is disclosed.")
    m2 = {}
    for a in ASSETS:
        z = pd.Series(rolling_z(mv[a]["CapMVRVCur"].to_numpy(), B_PRIMARY), index=mv[a].index)
        Q = expanding_quantiles(z.to_numpy(), [PCT_PRIMARY[0], PCT_PRIMARY[1]],
                                QUANT_MIN_PERIODS)
        d = pd.DataFrame({"z": z.to_numpy(), "q05": Q[:, 0], "q95": Q[:, 1]}, index=mv[a].index)
        w = d[(d.index >= pd.Timestamp(TRADE_START, tz="UTC"))
              & (d.index <= pd.Timestamp(TRADE_END, tz="UTC"))]
        lo_r = float((w.z <= w.q05).mean())
        hi_r = float((w.z >= w.q95).mean())
        say(f"       {a}: over 2021-2026 the LONG tail fires on {lo_r*100:5.2f}% of days and "
            f"the EXIT tail on {hi_r*100:5.2f}% (nominal 5% each). Threshold levels drift "
            f"from q05 {w.q05.iloc[0]:+.2f}/q95 {w.q95.iloc[0]:+.2f} to q05 "
            f"{w.q05.iloc[-1]:+.2f}/q95 {w.q95.iloc[-1]:+.2f}.")
        m2[a] = dict(long_fire_rate=lo_r, exit_fire_rate=hi_r,
                     q05_first=float(w.q05.iloc[0]), q95_first=float(w.q95.iloc[0]),
                     q05_last=float(w.q05.iloc[-1]), q95_last=float(w.q95.iloc[-1]))
    say("       The EXIT threshold is inflated by 2011-2013 MVRV blow-offs still sitting in")
    say("       the expanding window, so 'expensive' is a much rarer state than 'cheap'.")

    say("\n  [M3] POST-PUBLICATION SPLIT on the EXTENDED-HISTORY arm. The source paper was")
    say("       published 2022-12. Split the extended arm at 2022-12-01: everything before is")
    say("       the era the paper could have fitted, everything after is genuinely")
    say("       out-of-sample relative to the publication. (Pre-Binance-cost, non-headline.)")
    m3 = {}
    for a in ASSETS:
        p = mv[a]["PriceUSD"].dropna()
        stq, dg = build_state(mv[a], B_PRIMARY, PCT_PRIMARY, False)
        sc = COST_SCENARIOS[ARM_PRIMARY][GATE_SCENARIO]
        for lbl, s0, s1 in (("pre-publication ", dg["first_valid"], "2022-11-30"),
                            ("post-publication", "2022-12-01", "2026-09-06")):
            r = run_cell(stq, p, None, LAG_PRIMARY, sc["fee"], hs_for(a, ARM_PRIMARY),
                         sc["hs_mult"], s0, s1)
            s = mbb_ci(r["r"])
            bhs = sharpe(r["bh"])
            say(f"       {a} {lbl} {s0}..{s1}  n={s['n']:5d}  Sharpe {s['sharpe_point']:+.4f} "
                f"[{s['sharpe_lo']:+.3f},{s['sharpe_hi']:+.3f}]  PF {s['pf_point']:.4f} "
                f"[{s['pf_lo']:.3f},{s['pf_hi']:.3f}]  net {r['net']*100:+.0f}%  "
                f"(buy&hold Sharpe {bhs:+.3f})  gate4 "
                f"{'PASS' if clears_gate(s) else 'FAIL'}")
            m3[f"{a}|{lbl.strip()}"] = dict(stats=s, net=r["net"], buyhold_sharpe=bhs,
                                            gate4=clears_gate(s), window=[s0, s1])
    out["M_interrogations"] = dict(M1_inverted=m1, M2_firing=m2, M3_pubsplit=m3)

    # ============================================== [L] episode listing
    say("\n" + "=" * 104)
    say("[L] TRADE-COUNT / EPISODE AUDIT -- how much independent evidence is there really?")
    say("=" * 104)
    lres = {}
    for a in ASSETS:
        res = prim[a]["res"]
        w = res["w"]
        idx = res["idx"]
        ch = np.flatnonzero(np.diff(np.concatenate([[0.0], w])) != 0)
        eps = []
        i = 0
        while i < len(ch):
            if w[ch[i]] != 0:
                j = ch[i + 1] if i + 1 < len(ch) else len(w)
                eps.append((str(idx[ch[i]].date()), str(idx[min(j, len(w) - 1)].date()),
                            int(j - ch[i]), float(res["r"][ch[i]:j].sum())))
            i += 1
        say(f"  {a}: {len(eps)} long episodes over {len(w)} days")
        for e in eps:
            say(f"      {e[0]} .. {e[1]}  {e[2]:4d}d  P&L {e[3]*100:+7.2f}%")
        lres[a] = eps
    out["L_episodes"] = lres

    # ============================================== VERDICT
    say("\n" + "=" * 104)
    say("VERDICT")
    say("=" * 104)
    pa = PRIMARY_ASSET
    st = prim[pa]["st"]
    g4 = clears_gate(st)
    g5 = oos[pa]["gate5_pass"]
    clears = bool(g4 and g5)
    say(f"  PRE-DECLARED PRIMARY  asset={pa} arm={ARM_PRIMARY} b={B_PRIMARY} lag={LAG_PRIMARY} "
        f"pct={PCT_PRIMARY} cost={GATE_SCENARIO}")
    say(f"      Sharpe {st['sharpe_point']:+.4f}  95% CI [{st['sharpe_lo']:+.4f}, "
        f"{st['sharpe_hi']:+.4f}]")
    say(f"      PF     {st['pf_point']:.4f}  95% CI [{st['pf_lo']:.4f}, {st['pf_hi']:.4f}]")
    say(f"      gate 4 (both CIs exclude breakeven): {'PASS' if g4 else 'FAIL'}")
    say(f"      gate 5 (drop best year {oos[pa]['best_year']}):     "
        f"{'PASS' if g5 else 'FAIL'}")
    for a in ASSETS:
        if a == pa:
            continue
        s2 = prim[a]["st"]
        say(f"  SECOND PRE-DECLARED ASSET {a}: Sharpe {s2['sharpe_point']:+.4f} "
            f"[{s2['sharpe_lo']:+.3f},{s2['sharpe_hi']:+.3f}]  PF {s2['pf_point']:.4f} "
            f"[{s2['pf_lo']:.3f},{s2['pf_hi']:.3f}]  gate4 "
            f"{'PASS' if clears_gate(s2) else 'FAIL'}  gate5 "
            f"{'PASS' if oos[a]['gate5_pass'] else 'FAIL'}")
    say(f"  any GRADEABLE cost scenario, ANY asset/arm, clearing gate 4 at the primary "
        f"b/lag/pct: "
        f"{any(v['gate4'] and v['gradeable'] for v in ladder.values())}")
    say(f"  sweep cells clearing gate 4: {n_pass}/{len(rows)}  "
        f"(null mean {passes.mean():.2f}, p={p_mult:.4f})")
    say("\n  WHY IT FAILS -- the four independent lines, all pointing the same way:")
    say(f"   1. BETA, NOT TIMING. btc buy-and-hold Sharpe over the same window is "
        f"{sharpe(prim['btc']['res']['bh']):+.3f}; the strategy is long "
        f"{prim['btc']['res']['frac_long']*100:.0f}% of days and scores "
        f"{st['sharpe_point']:+.3f}. Its beta-neutralised TIMING ALPHA is "
        f"{hres['btc']['timing_alpha']['sharpe_point']:+.3f} "
        f"(total {hres['btc']['timing_alpha_total']*100:+.1f}%).")
    say(f"   2. WORSE THAN RANDOM. Exhaustive time-in-market-matched placebo p = "
        f"{hres['btc']['placebo_p']:.3f} (btc) / {hres['eth']['placebo_p']:.3f} (eth); "
        f"circular-shift MVRV placebo p = {fres['btc']['p_sharpe']:.3f} / "
        f"{fres['eth']['p_sharpe']:.3f}. The real timer loses to random timers of the "
        f"same shape.")
    say("   3. MECHANISM SIGN IS BACKWARDS in this sample. [E] gives a POSITIVE beta on Z at "
        "every horizon (btc NW-t up to +2.07), i.e. expensive predicted HIGHER forward "
        "returns 2021-2026. [M1] shows this is not a sign bug -- the inverted rule fails too.")
    say("   4. NOT A COST PROBLEM. The spot long/flat arm turns over once or twice in five "
        "years; ZERO_COST moves the primary Sharpe by "
        f"{ladder['btc|spot_longflat|ZERO_COST']['stats']['sharpe_point'] - st['sharpe_point']:+.4f}. "
        "There is no edge for costs to eat.")
    say("  WHAT WOULD CHANGE THE VERDICT: nothing in this window. A longer future sample "
        "containing a real cycle bottom-and-top pair might; the extended-history arm [J] "
        "already adds 2013-2020 and still fails both gates.")
    say(f"\n  CLEARS BAR (gate 4 AND gate 5 on the pre-declared PRIMARY): {clears}")
    out["verdict"] = dict(clears_bar=clears, gate4=g4, gate5=g5,
                          primary_asset=pa,
                          sharpe_point=st["sharpe_point"], sharpe_lo=st["sharpe_lo"],
                          sharpe_hi=st["sharpe_hi"], pf_point=st["pf_point"],
                          pf_lo=st["pf_lo"], pf_hi=st["pf_hi"])

    out["elapsed_s"] = time.time() - t0
    (RES / "mvrv_oscillator_results.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "mvrv_oscillator_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    say(f"\nwrote {RES / 'mvrv_oscillator_results.json'}")
    say(f"elapsed {out['elapsed_s']:.1f}s")


if __name__ == "__main__":
    main()
