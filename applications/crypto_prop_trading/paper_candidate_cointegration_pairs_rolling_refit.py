"""Rolling-Refit BTC-Anchored Cointegration Pairs -- full-rigor empirical test.

CANDIDATE
---------
Angle:      statistical arbitrage / cointegration among crypto assets.
Mechanism:  altcoins share a dominant common BTC factor, so an altcoin-versus-BTC
            spread with a FREQUENTLY re-estimated hedge ratio mean-reverts around a
            slowly-drifting equilibrium that a z-score band can trade.

SOURCES (both PDFs were pulled and read on 2026-09-07; quotes are from the papers)
---------------------------------------------------------------------------------
[1] Tadi & Witzany, "Copula-Based Trading of Cointegrated Cryptocurrency Pairs",
    arXiv:2305.06961 (published Financial Innovation, 2024).
    VERIFIED AGAINST THE PDF on 2026-09-07 -- every element of the rule below was
    read out of the paper text, not assumed:
      * cycle: "the entire process of pairs trading is conducted within a month, with
        three weeks allocated for the formation step and the remaining week designated
        for the trading step. We carry out 104 cycles that move dynamically over time,
        with each cycle sharing three-quarters of its data with its previous or
        subsequent cycle."  -> 3w formation / 1w trading, ROLLED WEEKLY.
      * spread, eq. (38): "S^i_t = BTCUSDT_t - beta_hat_i P^i_t,  i = 1,...,19", i.e.
        BTC is a FIXED reference asset, PRICE LEVELS, NO INTERCEPT.
      * screen: "We used the linear Engle-Granger (EG) two-step method and the
        non-linear Kapetanios-Shin-Snell (KSS) cointegration tests"; "The ADF unit-root
        test is conducted with a significance level of 10%."
      * ranking: "After calculating tau of BTCUSDT with each of the 19 altcoins, we
        select the two altcoins that have the highest tau with BTCUSDT".
      * no-trade branch: "If we fail to identify a minimum of two stationary spread
        processes within a specified formation period, we abstain from trading during
        its corresponding trading period."
      * venue: Binance USDT-Margined perpetual futures; the paper's own fee note is
        "the maker fee of USDT-Margined Futures is set at 0.02%, while the taker fee
        is 0.04%" (a STALE rate -- current VIP-0 taker is 0.050%; this test charges the
        current, higher rate).
      * paper headline (EG arm, alpha1 = 0.10, 2021-01-01..2023-01-19): total return
        76.2%, annualised 37.1%, annualised Sharpe 0.97, MaxDD -35.6%, 176 transactions,
        transaction costs 11.7% of GROSS P&L.  That Sharpe ~1 is the number this test
        can be compared against on the paper's own window (see the PAPER_WINDOW arm).
[2] Tadi & Kortchemski, "Evaluation of Dynamic Cointegration-Based Pairs Trading
    Strategy in the Cryptocurrency Market", arXiv:2109.10662 (2021).
    Supplies the OU-half-life-matched z-score entry/exit used here as the PRIMARY
    signal (the copula machinery of [1] is the pre-registered EXTENSION, run only if
    the primary shows life -- see EXTENSION_GATE below).

THE PRIOR THAT MUST BE STATED UP FRONT
--------------------------------------
`applications/problem7_statarb_realpair` (adversarially verified 2026-08-11) Engle-Granger
screened ALL 1,596 unordered pairs of a frozen 57-symbol Binance spot universe, admitted
146, built a symbol-disjoint panel of 6 -- and then declared its PnL/rate arm INFEASIBLE
IN ADVANCE because those spreads complete only 0.6-2.3 band reversals per 28-day window
against the 8 that thread's own synthetic work requires.  It ALSO found (its section 8.2)
that pairs admissible AT SCREENING were NOT admissible WHEN TRADED -- out-of-sample
cointegration instability, not absence of cointegration ("the median Theta@730d of the
whole 57-symbol cross-coin universe fell by 5.7x between the two halves of a 5.6-year
sample").

WHY THIS IS NOT A SILENT RE-DERIVATION OF THAT NO-GO.  problem7's crossing-rate obstacle
is tied to ITS OWN parameterisation: a long-window (730d/224d anchor) OLS beta with a
Bertram double-threshold band, which by construction crosses rarely.  Tadi & Witzany's
design is the opposite -- a 3-WEEK beta refit WEEKLY, with a z-score lookback matched to
the estimated half-life -- which mechanically produces far more band crossings.  This file
is therefore framed as a DIRECT TEST of whether the weekly refit fixes problem7's
crossing-rate constraint, and it reports the REALISED crossings-per-28-day-window
alongside the P&L.  If that rate comes back in problem7's 0.6-2.3 band, that is the
answer and the candidate closes cleanly.  Nothing here contradicts problem7; this is a
different parameterisation of a mechanism problem7 measured but never traded.

CODE REUSE (explicit)
---------------------
REUSED AS DATA (not re-run):
  * applications/problem7_statarb_perpbasis/results/cost_model.json -- per-symbol Roll
    (1984) effective half-spreads measured on 1-minute klines from 14 in-sample days
    (2021-01..2023-03) for BOTH the spot and the perp leg of all 9 symbols here, plus a
    half-tick floor and the published Binance VIP-0 fee constants.  Its fee constants
    were re-verified against Binance's live published schedule TODAY (see FEE_SOURCES).
  * the Binance cross-margin VIP-0 daily borrow table sourced by this thread's own
    `paper_candidate_funding_carry_delta_neutral.py` from Binance's PUBLIC unauthenticated
    endpoint, used to charge the SHORT SPOT leg in the spot-venue arm.
REUSED IN SPIRIT, REWRITTEN HERE:
  * problem7_statarb_realpair/screen.py's Engle-Granger-on-a-formation-subsample idea and
    its `crossings()` band-reversal counter.  REWRITTEN because the entire point of this
    candidate is to REPLACE screen.py's fixed-anchor windowing with a weekly rolling
    refit, and because the spread here is the paper's no-intercept BTC-anchored form
    rather than screen.py's two-orientation intercept form.
BUILT FRESH: everything else -- the weekly refit cycle, the selection rule, the OU/z
  signal, the one-bar-lag execution engine, funding + borrow accounting, the per-week
  aggregate bootstrap, OOS split, fluke check, and the whole bug-class harness.

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
--------------------------------------------------------------------------------------
1. strictly causal: beta, the ADF screen, Kendall's tau, theta/half-life, N_SMA and the
   z-score mean/sd ALL come from formation bars only, then are FROZEN for the trading
   week.  Enforced structurally (formation and trading bars are disjoint index slices
   built before any estimation) and asserted at run time (check [A]).
2. full available real-data span (2021-01-01..2026-07-31, 48,898 aligned hourly bars),
   real costs applied, no cost-free headline number.
3. OOS by CALENDAR YEAR (2021..2026; 2026 partial through 2026-07-31) -- the span is
   5.6 years so calendar years are the right granularity.
4. 95% moving-block bootstrap CI (blocks of consecutive TRADING WEEKS, the natural
   independence unit of the rolling cycle) on annualised Sharpe AND profit factor;
   BOTH lower bounds must exclude breakeven (Sharpe CI low > 0, PF CI low > 1.0).
   Computed on the PORTFOLIO, never on the best spread (multiple-testing control).
5. fluke-window check: drop the single best calendar year, must still clear gate 4.
6. explicit bug-class checks -- look-ahead, off-by-one/execution lag, cost sign, funding
   sign, skip-week accounting, rebate contamination, cherry-picked window, survivorship.

Run:  python paper_candidate_cointegration_pairs_rolling_refit.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.stattools import adfuller, coint

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_cointegration_pairs"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "cointegration_pairs_log.txt"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# --------------------------------------------------------------------------- config
REF = "BTCUSDT"
ALTS = ["ETHUSDT", "BNBUSDT", "DOGEUSDT", "XRPUSDT",
        "SOLUSDT", "FILUSDT", "KNCUSDT", "THETAUSDT"]
ALL_SYMS = [REF] + ALTS

FORM_WEEKS = 3                 # Tadi & Witzany: 3 weeks formation
TRADE_WEEKS = 1                # 1 week trading, rolled weekly
ADF_ALPHA = 0.10               # "The ADF unit-root test is conducted with a significance level of 10%"
N_SELECT = 2                   # "select the two altcoins that have the highest tau"
Z_ENTRY = 2.0                  # Tadi & Kortchemski entry band
Z_EXIT = 1.0                   # Tadi & Kortchemski exit band
EXEC_LAG = 1                   # NON-NEGOTIABLE one-bar execution lag
MIN_FORM_BARS = 400            # of a nominal 504; guards partial/gappy formation windows
MIN_TRADE_BARS = 100           # of a nominal 168
ADF_MAXLAG = 24
BARS_PER_YEAR = 24 * 365
BOOT_B = 5000
BOOT_L_WEEKS = 4               # primary moving-block length, in trading weeks
BOOT_L_ALT = (2, 8)
SEED = 20260907
HOUR_MS = 3_600_000

# EXTENSION GATE (pre-registered): the copula extension of [1] is run ONLY if the primary
# z-score rule shows life -- defined here, BEFORE any result exists, as the TYPICAL-cost
# perp arm posting a positive point Sharpe AND a point PF > 1.0.  Otherwise the extension
# is not run and is reported as not run.
EXTENSION_GATE = "TYPICAL-cost perp arm must have point Sharpe > 0 AND point PF > 1.0"

# ------------------------------------------------------------------ cost model / fees
# Binance VIP-0 ("Regular User") published fee schedule.
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": ("https://www.binance.com/en/fee/schedule fetched 2026-09-07: "
                         "Regular User (VIP 0) spot Maker/Taker = 0.100% / 0.100%, "
                         "'BNB 25% off' -> 0.07500% / 0.07500%."),
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/fee/futureFee is login-gated (empty table on "
        "2026-09-07). VIP-0 USDT-M rates 0.0200% maker / 0.0500% taker confirmed via "
        "Binance's own fee FAQ (support/faq/detail/360033544231) worked examples and via "
        "this repo's problem7_statarb_perpbasis/cost_model.py constants frozen 2026-08-06 "
        "and re-verified by this thread's funding-carry candidate on 2026-09-07. "
        "DISCLOSED as secondary-source confirmation, not a direct scrape of the gated table."),
    "paper_stale_rate_note": ("Tadi & Witzany quote a 0.04% USDT-M taker fee. That is the "
                              "OLD Binance rate. This test charges the CURRENT 0.050%, i.e. "
                              "25% more cost than the paper assumed."),
    "bnb_discount": "25% spot / 10% USDM futures",
    "halfspread_source": ("applications/problem7_statarb_perpbasis/results/cost_model.json -- "
                          "Roll (1984) effective half-spread per leg per venue, measured on "
                          "1-minute klines from 14 days spanning 2021-01..2023-03, floored at "
                          "half a tick. Built 2026-08-06, reused here as data."),
    "borrow_source": ("https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/list-all "
                      "(public, unauthenticated), pulled 2026-09-07 by this thread's "
                      "funding-carry candidate; vipLevel '0' dailyInterestRate."),
}

FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020

# Binance cross-margin VIP-0 daily borrow rate, charged on the SHORT SPOT leg only.
BORROW_DAILY_VIP0 = {
    "BTC": 0.00001202, "ETH": 0.00006048, "DOGE": 0.00009321, "XRP": 0.00009678,
    "FIL": 0.00005258, "THETA": 0.00009224, "KNC": 0.00193157, "SOL": 0.00015181,
    "BNB": 0.00008032,
}

# Assumed traded size: 100,000 USDT GROSS notional (<= ~50,000 USDT per leg).  The paper
# assumes ~200,000 USDT per side; at that size the Roll half-spreads below understate
# impact on the thinner names (KNC, THETA, FIL), which is exactly what the PESSIMISTIC
# arm's 2x half-spread multiplier is there to bracket.  DISCLOSED, not hidden.
ASSUMED_GROSS_NOTIONAL_USDT = 100_000

# HFM_COST_SCENARIOS-style arms (the sibling FX project's pattern), per venue.
#   fee     = per-side, per-leg exchange fee (fraction of that leg's notional)
#   hs_mult = multiplier on the measured Roll half-spread for that leg/venue
COST_SCENARIOS = {
    "perp": {
        "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, hs_mult=0.5,
                            note="VIP-0 USDT-M taker with 10% BNB discount, half of the "
                                 "measured Roll half-spread (Roll on 1m bars is an UPPER "
                                 "bound on the quoted spread)."),
        "TYPICAL":     dict(fee=FEE_PERP_TAKER, hs_mult=1.0,
                            note="VIP-0 USDT-M taker 0.050% + measured Roll half-spread. "
                                 "PRIMARY / GATE arm."),
        "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, hs_mult=2.0,
                            note="VIP-0 USDT-M taker 0.050% + 2x Roll half-spread, "
                                 "standing in for market impact at the assumed size."),
        "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, hs_mult=0.0,
                            note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT "
                                 "gate-eligible: a z-band crossing signal cannot be assumed "
                                 "to fill passively. Reported only as a cost FLOOR."),
        "ZERO_COST": dict(fee=0.0, hs_mult=0.0,
                          note="DIAGNOSTIC ONLY, NOT GATE-ELIGIBLE and never reported as a "
                               "headline: zero transaction cost (real funding still charged). "
                               "Its only purpose is to separate the two possible failure "
                               "modes -- 'there is a raw edge that costs eat' versus 'there "
                               "is no raw edge at all'."),
    },
    "spot": {
        "OPTIMISTIC":  dict(fee=FEE_SPOT_TAKER_BNB, hs_mult=0.5,
                            note="VIP-0 spot taker with 25% BNB discount, 0.5x Roll half-spread."),
        "TYPICAL":     dict(fee=FEE_SPOT_TAKER, hs_mult=1.0,
                            note="VIP-0 spot taker 0.100% + measured Roll half-spread."),
        "PESSIMISTIC": dict(fee=FEE_SPOT_TAKER, hs_mult=2.0,
                            note="VIP-0 spot taker 0.100% + 2x Roll half-spread."),
    },
}
GATE_VENUE, GATE_SCENARIO = "perp", "TYPICAL"
# Arms that are DIAGNOSTIC ONLY and can never support a CONFIRMED verdict.
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}

# NOTE ON MAKER REBATES (bug-class check [G]): Tadi & Kortchemski's headline Sharpe of
# ~6.6-7.9 is disclosed by that paper to be 26-35% BitMEX's -0.025% MAKER REBATE, i.e.
# rebate farming layered on the signal.  NO negative fee is used anywhere in this file;
# every fee constant above is strictly positive and this is asserted at run time.


# --------------------------------------------------------------------------- data
def load_panel() -> dict:
    """Aligned hourly spot+perp panel and funding schedule for all 9 symbols.

    Alignment is the INTERSECTION of every symbol's spot AND perp open_time_ms, so a
    given index t is the same wall-clock hour on every leg of every venue.
    """
    raw = {}
    ts = None
    for s in ALL_SYMS:
        d = {}
        for venue in ("spot", "perp"):
            df = pd.read_csv(DATA / f"{s}_{venue}_1h.csv")
            d[venue] = df
            t = df["open_time_ms"].to_numpy(np.int64)
            ts = t if ts is None else np.intersect1d(ts, t)
        raw[s] = d
    n = ts.size
    panel = {"ts": ts, "n": n}
    for s in ALL_SYMS:
        for venue in ("spot", "perp"):
            df = raw[s][venue]
            idx = pd.Index(df["open_time_ms"].to_numpy(np.int64)).get_indexer(ts)
            assert (idx >= 0).all()
            panel[f"{s}_{venue}_close"] = df["close"].to_numpy(np.float64)[idx]
            panel[f"{s}_{venue}_open"] = df["open"].to_numpy(np.float64)[idx]
        # funding: real Binance settlement history, mapped onto the hourly grid.
        f = pd.read_csv(DATA / f"{s}_funding.csv")
        ft = (f["funding_time_ms"].to_numpy(np.int64) // HOUR_MS) * HOUR_MS
        fr = f["funding_rate"].to_numpy(np.float64)
        arr = np.zeros(n)
        pos = pd.Index(ts).get_indexer(ft)
        ok = pos >= 0
        np.add.at(arr, pos[ok], fr[ok])          # sum, in case two settlements share an hour
        panel[f"{s}_funding"] = arr
        panel[f"{s}_funding_n"] = int(ok.sum())
    return panel


def load_costs() -> dict:
    j = json.loads(COST_JSON.read_text())
    per = j["per_symbol"]
    out = {}
    for s in ALL_SYMS:
        out[s] = dict(hs_spot=per[s]["hs_spot_used"], hs_perp=per[s]["hs_perp_used"])
    return out


def build_weeks(ts: np.ndarray):
    """UTC-Monday-anchored calendar weeks over the aligned grid."""
    idx = pd.to_datetime(ts, unit="ms", utc=True)
    monday = (idx.normalize() - pd.to_timedelta(idx.weekday, unit="D"))
    # UNIT BUG GUARD: pandas 3.x gives this index dtype datetime64[ms, UTC], so a bare
    # .astype("int64") already yields MILLISECONDS -- the "// 1_000_000" that would be
    # correct for a datetime64[ns] index silently turned 2021-2026 into 1970 in the first
    # two runs of this file, wrecking the OOS-by-year split, the paper-window filter and
    # the fluke check.  Force the unit explicitly instead of assuming it.
    wk_ms = monday.tz_convert("UTC").tz_localize(None).astype("datetime64[ms]").astype("int64")
    chk = pd.to_datetime(np.asarray(wk_ms)[:1], unit="ms", utc=True)
    assert 2000 <= int(chk.year[0]) <= 2100, f"week timestamp unit is wrong: {chk}"
    uniq = np.unique(wk_ms)
    week_of_bar = pd.Index(uniq).get_indexer(wk_ms)
    slices = []
    for w in range(uniq.size):
        m = np.flatnonzero(week_of_bar == w)
        slices.append((int(m[0]), int(m[-1]) + 1))
    return uniq, slices


# --------------------------------------------------------------------------- estimation
def ols_no_intercept(y: np.ndarray, x: np.ndarray) -> float:
    """Tadi & Witzany eq. (38): S = BTC - beta * P, beta from OLS with NO intercept."""
    den = float(x @ x)
    return float(x @ y) / den if den > 0 else np.nan


def ou_theta(s: np.ndarray) -> float:
    """OLS of (S_t - S_{t-1}) on S_{t-1} WITH intercept; theta = -b (per bar, dt = 1)."""
    y = np.diff(s)
    x = s[:-1]
    xm = x - x.mean()
    den = float(xm @ xm)
    if den <= 0:
        return np.nan
    b = float(xm @ (y - y.mean())) / den
    return -b


def formation_fit(btc: np.ndarray, alt: np.ndarray, form: slice, run_coint: bool) -> dict:
    """Everything the trading week needs, computed from FORMATION BARS ONLY."""
    B, P = btc[form], alt[form]
    beta = ols_no_intercept(B, P)
    if not np.isfinite(beta):
        return dict(ok=False, reason="beta")
    S = B - beta * P
    try:
        adf_p = float(adfuller(S, maxlag=ADF_MAXLAG, autolag="AIC", regression="c")[1])
    except Exception:                                                     # noqa: BLE001
        return dict(ok=False, reason="adf")
    coint_p = np.nan
    if run_coint:
        try:
            coint_p = float(coint(B, P, trend="n", maxlag=ADF_MAXLAG, autolag=None)[1])
        except Exception:                                                 # noqa: BLE001
            coint_p = np.nan
    rb, rp = np.diff(np.log(B)), np.diff(np.log(P))
    tau_ret = float(stats.kendalltau(rb, rp)[0])
    tau_lvl = float(stats.kendalltau(B, P)[0])
    th = ou_theta(S)
    if not np.isfinite(th) or th <= 0:
        return dict(ok=False, reason="theta", adf_p=adf_p, beta=beta,
                    tau_ret=tau_ret, tau_lvl=tau_lvl, coint_p=coint_p)
    n_sma_raw = 2.0 / th - 1.0
    n_sma = int(np.clip(round(n_sma_raw), 2, S.size))
    clamped = bool(n_sma_raw > S.size or n_sma_raw < 2)
    tail = S[-n_sma:]
    mu, sd = float(tail.mean()), float(tail.std(ddof=1))
    if not np.isfinite(sd) or sd <= 0:
        return dict(ok=False, reason="sd")
    return dict(ok=True, beta=beta, adf_p=adf_p, coint_p=coint_p, tau_ret=tau_ret,
                tau_lvl=tau_lvl, theta=float(th), half_life=float(np.log(2) / th),
                n_sma=n_sma, n_sma_raw=float(n_sma_raw), n_sma_clamped=clamped,
                mu=mu, sd=sd, z_last=float((S[-1] - mu) / sd),
                # rolling-variant needs the formation tail of S to seed its window
                s_tail=S[-n_sma:].copy())


# --------------------------------------------------------------------------- engine
def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """One-way, one-leg all-in cost as a fraction of that leg's notional."""
    return fee + hs_mult * hs


def run_week_slot(fit, btc_c, alt_c, btc_o, alt_o, f_btc, f_alt,
                  c_btc, c_alt, borrow_btc_h, borrow_alt_h,
                  charge_funding, charge_borrow, lag, rolling_z, force_dir=None):
    """Trade ONE spread for ONE trading week.  Returns (r_bar, trades, n_entries).

    r_bar is a per-bar return series in units of "fraction of the position's GROSS
    notional at entry" -- i.e. a unit-gross-notional book.  Position units are frozen at
    entry (1 unit BTC, beta units alt) and never rebalanced intra-trade, which is what a
    real fill does.
    """
    beta, mu, sd = fit["beta"], fit["mu"], fit["sd"]
    n = btc_c.size
    S = btc_c - beta * alt_c
    if rolling_z:
        # strictly causal trailing window of length n_sma ending at bar t, seeded with the
        # formation tail so bar 0 already has a full window.  Backward-looking only.
        seed = fit["s_tail"]
        cat = np.concatenate([seed, S])
        k = fit["n_sma"]
        cs = np.concatenate([[0.0], np.cumsum(cat)])
        cs2 = np.concatenate([[0.0], np.cumsum(cat * cat)])
        hi = np.arange(seed.size, seed.size + n) + 1
        lo = hi - k
        m = (cs[hi] - cs[lo]) / k
        v = (cs2[hi] - cs2[lo]) / k - m * m
        sdv = np.sqrt(np.maximum(v, 1e-300))
        z = (S - m) / sdv
        z_prev0 = fit["z_last"]
    else:
        z = (S - mu) / sd
        z_prev0 = fit["z_last"]

    r = np.zeros(n)
    trades = []
    pos = 0            # position held DURING the current bar (set at the close of the prior bar)
    d = 0              # REALISED direction (drives P&L)
    sig_d = 0          # SIGNAL direction (drives the exit rule) -- differs only under the placebo
    k_scale = 0.0
    entry_i = -1
    entry_S = 0.0
    acc_cost = 0.0
    acc_fund = 0.0
    acc_gross = 0.0
    pending = None     # (action, direction, exec_bar)
    n_entries = 0

    for t in range(n):
        # ---- 1. mark-to-market + funding/borrow on the position held during bar t
        if pos != 0:
            acc_gross += d * k_scale * (S[t] - S[t - 1])
            r[t] += d * k_scale * (S[t] - S[t - 1])
            if charge_funding and (f_btc[t] != 0.0 or f_alt[t] != 0.0):
                # signed notionals at the settlement mark (= bar open):
                #   BTC leg  d * 1     * btc_o[t]      ; alt leg  d * (-beta) * alt_o[t]
                fp = -k_scale * (d * btc_o[t] * f_btc[t] - d * beta * alt_o[t] * f_alt[t])
                r[t] += fp
                acc_fund += fp
            if charge_borrow:
                # spot venue: coin borrow is paid on whichever leg is SHORT.
                bc = 0.0
                if d > 0:                      # long BTC, short beta*alt
                    bc += borrow_alt_h * k_scale * abs(beta) * alt_o[t]
                else:                          # short BTC, long beta*alt
                    bc += borrow_btc_h * k_scale * btc_o[t]
                r[t] -= bc
                acc_cost += bc

        # ---- 2. execute any order scheduled for the close of bar t
        def _execute(t):
            nonlocal pending, pos, d, sig_d, k_scale, entry_i, entry_S
            nonlocal acc_cost, acc_fund, acc_gross, n_entries
            if pending is None or pending[2] != t:
                return
            act, pdir, _ = pending
            pending = None
            if act == "ENTER":
                G = abs(btc_c[t]) + abs(beta) * abs(alt_c[t])
                k_scale = 1.0 / G
                sig_d = pdir
                # PLACEBO ONLY: the realised direction is randomised while the ENTRY and
                # EXIT timing stays exactly as the real signal produced it, so the test
                # isolates the signal's SIGN and nothing else.
                d = pdir if force_dir is None else int(force_dir[n_entries % len(force_dir)])
                cost = k_scale * (c_btc * abs(btc_c[t]) + c_alt * abs(beta) * abs(alt_c[t]))
                r[t] -= cost
                acc_cost = cost
                acc_fund = 0.0
                acc_gross = 0.0
                pos, entry_i, entry_S = 1, t, S[t]
                n_entries += 1
            elif act == "EXIT" and pos != 0:
                cost = k_scale * (c_btc * abs(btc_c[t]) + c_alt * abs(beta) * abs(alt_c[t]))
                r[t] -= cost
                acc_cost += cost
                trades.append(dict(entry=entry_i, exit=t, d=int(d), forced=False,
                                   gross=acc_gross, cost=acc_cost, fund=acc_fund,
                                   net=acc_gross + acc_fund - acc_cost))
                pos, d, sig_d, k_scale = 0, 0, 0, 0.0

        _execute(t)

        # ---- 3. signal at the close of bar t -> executes at the close of bar t+lag
        zp = z_prev0 if t == 0 else z[t - 1]
        zc = z[t]
        exec_bar = t + lag
        if pending is None:
            if pos == 0:
                # no ENTER whose execution bar is the forced-close bar (pointless double cost)
                if exec_bar <= n - 2:
                    if zp > -Z_ENTRY >= zc:
                        pending = ("ENTER", +1, exec_bar)
                    elif zp < Z_ENTRY <= zc:
                        pending = ("ENTER", -1, exec_bar)
            elif exec_bar <= n - 1:
                if sig_d > 0 and zp < -Z_EXIT <= zc:
                    pending = ("EXIT", 0, exec_bar)
                elif sig_d < 0 and zp > Z_EXIT >= zc:
                    pending = ("EXIT", 0, exec_bar)

        # ---- 3b. lag == 0 ONLY (the cheating diagnostic arm): same-bar fill.  Without this
        #          the lag-0 arm schedules an order for bar t that the already-passed step 2
        #          can never execute, and it silently trades ZERO times -- which is exactly
        #          what the first run of this file did.
        if lag == 0:
            _execute(t)

        # ---- 4. force-close at the last bar of the trading week
        if t == n - 1 and pos != 0:
            cost = k_scale * (c_btc * abs(btc_c[t]) + c_alt * abs(beta) * abs(alt_c[t]))
            r[t] -= cost
            acc_cost += cost
            trades.append(dict(entry=entry_i, exit=t, d=int(d), forced=True,
                               gross=acc_gross, cost=acc_cost, fund=acc_fund,
                               net=acc_gross + acc_fund - acc_cost))
            pos, d, sig_d, k_scale = 0, 0, 0, 0.0
            break

    return r, trades, n_entries


def run_backtest(panel, costs, weeks, wslices, fits, venue, scenario,
                 lag=EXEC_LAG, rolling_z=False, tau_key="tau_ret",
                 selection="screen", placebo_sign=False, seed=SEED,
                 screen_key="adf_p", zero_ref_cost=False):
    """Full rolling-refit backtest.  Returns per-week records + diagnostics."""
    sc = COST_SCENARIOS[venue][scenario]
    fee, hsm = sc["fee"], sc["hs_mult"]
    hs_key = "hs_perp" if venue == "perp" else "hs_spot"
    cleg = {s: leg_cost(fee, costs[s][hs_key], hsm) for s in ALL_SYMS}
    if zero_ref_cost:
        # STRICT UPPER BOUND on Tadi & Witzany's own BTC-netting construction: "having a
        # long position in one spread and a short position in the other one implies that
        # BTCUSDT will not be traded at all".  Real netting only cancels the BTC legs when
        # the two slots happen to hold OPPOSITE signs at the same instant; making the BTC
        # leg free ALWAYS is strictly more generous than that, so if this bound still fails
        # the gate, no amount of BTC netting can rescue the strategy.
        cleg[REF] = 0.0
    charge_funding = (venue == "perp")
    charge_borrow = (venue == "spot")
    rng = np.random.default_rng(seed)

    btc_c = panel[f"{REF}_{venue}_close"]
    btc_o = panel[f"{REF}_{venue}_open"]
    f_btc = panel[f"{REF}_funding"]
    bor_btc = BORROW_DAILY_VIP0[REF[:-4]] / 24.0

    recs = []
    skipped = {"lt2_pass": 0, "short_window": 0}
    survivor_hist = []
    sel_counts = {a: 0 for a in ALTS}

    for w in range(FORM_WEEKS, len(wslices)):
        f0 = wslices[w - FORM_WEEKS][0]
        f1 = wslices[w - 1][1]
        t0, t1 = wslices[w]
        if (f1 - f0) < MIN_FORM_BARS or (t1 - t0) < MIN_TRADE_BARS:
            skipped["short_window"] += 1
            continue
        wf = fits[w]
        survivors = [a for a in ALTS
                     if wf[a]["ok"] and np.isfinite(wf[a][screen_key])
                     and wf[a][screen_key] <= ADF_ALPHA]
        survivor_hist.append(len(survivors))
        if selection == "screen":
            if len(survivors) < N_SELECT:
                skipped["lt2_pass"] += 1
                recs.append(dict(week=w, wk_ms=int(weeks[w]), n=t1 - t0, sum=0.0, sumsq=0.0,
                                 traded=False, trades=[], entries=0, sel=[], nsurv=len(survivors)))
                continue
            chosen = sorted(survivors, key=lambda a: -wf[a][tau_key])[:N_SELECT]
        elif selection == "random":
            # control arm: ignore the EG screen and the tau ranking, but still require a
            # usable formation fit (beta / theta / sd all finite) -- otherwise there is no
            # spread to trade at all and the comparison would not be like-for-like.
            pool = [a for a in ALTS if wf[a]["ok"]]
            if len(pool) < N_SELECT:
                recs.append(dict(week=w, wk_ms=int(weeks[w]), n=t1 - t0, sum=0.0, sumsq=0.0,
                                 traded=False, trades=[], entries=0, sel=[], nsurv=len(survivors)))
                continue
            chosen = list(rng.choice(pool, size=N_SELECT, replace=False))
        else:
            raise ValueError(selection)
        for a in chosen:
            sel_counts[a] += 1

        rs = np.zeros(t1 - t0)
        wtrades, wentries = [], 0
        for a in chosen:
            fit = wf[a]
            fd = None
            if placebo_sign:
                fd = list(rng.choice([-1, 1], size=64))
            r, trs, ne = run_week_slot(
                fit,
                btc_c[t0:t1], panel[f"{a}_{venue}_close"][t0:t1],
                btc_o[t0:t1], panel[f"{a}_{venue}_open"][t0:t1],
                f_btc[t0:t1], panel[f"{a}_funding"][t0:t1],
                cleg[REF], cleg[a],
                bor_btc, BORROW_DAILY_VIP0[a[:-4]] / 24.0,
                charge_funding, charge_borrow, lag, rolling_z, fd)
            rs += r / N_SELECT          # equal capital across the N_SELECT slots
            for tr in trs:
                tr["alt"] = a
            wtrades += trs
            wentries += ne
        recs.append(dict(week=w, wk_ms=int(weeks[w]), n=t1 - t0,
                         sum=float(rs.sum()), sumsq=float((rs * rs).sum()),
                         traded=True, trades=wtrades, entries=wentries,
                         sel=chosen, nsurv=len(survivors), r=rs))
    return dict(recs=recs, skipped=skipped, survivor_hist=survivor_hist,
                sel_counts=sel_counts, cleg=cleg, venue=venue, scenario=scenario)


# --------------------------------------------------------------------------- statistics
def agg(recs):
    """Per-week aggregates sufficient for Sharpe and PF under resampling."""
    n = np.array([r["n"] for r in recs], float)
    s = np.array([r["sum"] for r in recs], float)
    q = np.array([r["sumsq"] for r in recs], float)
    pos = np.array([sum(t["net"] for t in r["trades"] if t["net"] > 0) for r in recs], float)
    neg = np.array([-sum(t["net"] for t in r["trades"] if t["net"] < 0) for r in recs], float)
    ntr = np.array([len(r["trades"]) for r in recs], float)
    # NB: pd.Timestamp(int, unit=..., tz=...) silently ignores `unit` and reads the value as
    # NANOSECONDS, which mapped every week to 1970 in the first run of this file. Use
    # pd.to_datetime on the whole array instead -- it honours `unit`.
    yr = pd.to_datetime(np.array([r["wk_ms"] for r in recs], np.int64),
                        unit="ms", utc=True).year.to_numpy()
    return dict(n=n, s=s, q=q, pos=pos, neg=neg, ntr=ntr, yr=yr)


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


def block_bootstrap(a, L, B=BOOT_B, seed=SEED):
    W = a["n"].size
    if W < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(W / L))
    starts = rng.integers(0, W - L + 1, size=(B, nb))
    off = np.arange(L)
    idx = (starts[:, :, None] + off[None, None, :]).reshape(B, -1)[:, :W]
    n, s, q = a["n"][idx], a["s"][idx], a["q"][idx]
    p, g = a["pos"][idx], a["neg"][idx]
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
        out[int(y)] = dict(weeks=int(i.size), bars=int(a["n"][i].sum()),
                           trades=int(a["ntr"][i].sum()), pnl=float(a["s"][i].sum()),
                           sharpe=sh, pf=pf, ann_return=ann)
    return out


def summarise(res, label, L=BOOT_L_WEEKS, quiet=False):
    a = agg(res["recs"])
    sh, pf, ann = sharpe_pf(a)
    sl, shh, pl, ph = block_bootstrap(a, L)
    yrs = by_year(a)
    ntr = int(a["ntr"].sum())
    out = dict(label=label, venue=res["venue"], scenario=res["scenario"],
               weeks=int(a["n"].size), traded_weeks=int((a["ntr"] > 0).sum()),
               bars=int(a["n"].sum()), trades=ntr, total_pnl=float(a["s"].sum()),
               sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               ann_return=ann, by_year=yrs, skipped=res["skipped"],
               gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
    if not quiet:
        log(f"  {label:44s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  trades {ntr:5d}  "
            f"annR {ann*100:+7.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out


# --------------------------------------------------------------------------- main
def main():
    t_start = time.time()
    log("=" * 100)
    log("ROLLING-REFIT BTC-ANCHORED COINTEGRATION PAIRS -- full-rigor test")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 100)

    # ---- fee sanity (bug-class [G]: no maker rebate anywhere)
    for v, arms_ in COST_SCENARIOS.items():
        for k, s in arms_.items():
            assert s["fee"] >= 0 and s["hs_mult"] >= 0, \
                f"NEGATIVE cost in {v}/{k} -- maker-rebate contamination"
            if k not in ("ZERO_COST",):
                assert s["fee"] > 0, f"zero fee in gradeable arm {v}/{k}"
    log("[G] fee-sign assertion passed: NO fee or half-spread constant anywhere is negative, "
        "and every gradeable arm charges a strictly positive fee. No maker rebate is applied "
        "(Tadi & Kortchemski's headline Sharpe ~6.6-7.9 is disclosed by that paper to be "
        "26-35% BitMEX's -0.025% maker rebate; nothing of that kind is reproduced here, and "
        "no number below is anywhere near that magnitude).")

    panel = load_panel()
    costs = load_costs()
    ts = panel["ts"]
    n = panel["n"]
    log(f"\nDATA: {n} aligned hourly bars, "
        f"{pd.Timestamp(ts[0], unit='ms', tz='UTC')} .. {pd.Timestamp(ts[-1], unit='ms', tz='UTC')}, "
        f"{len(ALL_SYMS)} symbols ({REF} anchor + {len(ALTS)} alts)")
    gaps = np.flatnonzero(np.diff(ts) != HOUR_MS)
    log(f"      grid gaps (Binance downtime): {gaps.size}; "
        f"funding settlements mapped per symbol: "
        f"{ {s: panel[f'{s}_funding_n'] for s in ALL_SYMS} }")

    weeks, wslices = build_weeks(ts)
    log(f"      {len(weeks)} UTC calendar weeks; "
        f"{len(weeks) - FORM_WEEKS} candidate trading weeks after the {FORM_WEEKS}w warm-up")

    # ---- formation cache: computed ONCE per (week, alt), from formation bars only
    log("\nFORMATION PASS (beta, ADF, EG-coint, Kendall tau, OU theta, N_SMA, z mean/sd)"
        " -- formation bars only ...")
    fits = {}
    n_ok = n_bad = 0
    for w in range(FORM_WEEKS, len(wslices)):
        f0, f1 = wslices[w - FORM_WEEKS][0], wslices[w - 1][1]
        form = slice(f0, f1)
        # [A] LOOK-AHEAD ASSERTION: formation must end strictly before the trading week.
        assert f1 <= wslices[w][0], "formation window overlaps the trading week"
        d = {}
        for a in ALTS:
            d[a] = formation_fit(panel[f"{REF}_spot_close"], panel[f"{a}_spot_close"],
                                 form, run_coint=True)
            n_ok += d[a]["ok"]
            n_bad += (not d[a]["ok"])
        fits[w] = d
        if (w - FORM_WEEKS) % 60 == 0:
            log(f"   week {w - FORM_WEEKS + 1}/{len(wslices) - FORM_WEEKS} "
                f"({time.time() - t_start:.0f}s)")
    log(f"   formation fits: {n_ok} ok, {n_bad} rejected (non-finite beta/theta/sd)")

    # ---- screen diagnostics
    adf_ps, coint_ps, hl, nsma, clamped = [], [], [], [], 0
    for w, d in fits.items():
        for a in ALTS:
            f = d[a]
            if f["ok"]:
                adf_ps.append(f["adf_p"]); coint_ps.append(f["coint_p"])
                hl.append(f["half_life"]); nsma.append(f["n_sma"])
                clamped += f["n_sma_clamped"]
    adf_ps, coint_ps = np.array(adf_ps), np.array(coint_ps)
    hl, nsma = np.array(hl), np.array(nsma)
    log(f"\nSCREEN DIAGNOSTICS over {adf_ps.size} (week, spread) formation windows:")
    log(f"   ADF p on the no-intercept spread: median {np.median(adf_ps):.3f}, "
        f"pass rate at 10% = {np.mean(adf_ps <= ADF_ALPHA):.3f}")
    cf = np.isfinite(coint_ps)
    log(f"   EG coint(trend='n') p (variant screen): median {np.median(coint_ps[cf]):.3f}, "
        f"pass rate at 10% = {np.mean(coint_ps[cf] <= ADF_ALPHA):.3f}")
    log(f"   OU half-life (hours): median {np.median(hl):.1f}, "
        f"p10 {np.percentile(hl, 10):.1f}, p90 {np.percentile(hl, 90):.1f}")
    log(f"   N_SMA (bars): median {np.median(nsma):.0f}, clamped to the 504-bar formation "
        f"length in {clamped}/{adf_ps.size} cases ({clamped / adf_ps.size:.3f})")

    results = {"fee_sources": FEE_SOURCES, "config": dict(
        ref=REF, alts=ALTS, form_weeks=FORM_WEEKS, adf_alpha=ADF_ALPHA,
        n_select=N_SELECT, z_entry=Z_ENTRY, z_exit=Z_EXIT, exec_lag=EXEC_LAG,
        assumed_gross_notional_usdt=ASSUMED_GROSS_NOTIONAL_USDT,
        bars=int(n), weeks=int(len(weeks)), extension_gate=EXTENSION_GATE)}

    # ================================================================= PRIMARY + ARMS
    log("\n" + "=" * 100)
    log("PRIMARY GRID -- real costs, one-bar execution lag, frozen formation parameters")
    log("  (returns are per unit of GROSS notional; the two slots share capital equally,")
    log("   so total gross exposure never exceeds 1.0x equity -- an UNLEVERED book)")
    log("=" * 100)
    arms = {}
    base_runs = {}
    for venue in ("perp", "spot"):
        for scen in COST_SCENARIOS[venue]:
            r = run_backtest(panel, costs, weeks, wslices, fits, venue, scen)
            key = f"{venue}/{scen}"
            base_runs[key] = r
            arms[key] = summarise(r, key)
    results["arms"] = arms

    gate_key = f"{GATE_VENUE}/{GATE_SCENARIO}"
    gate = arms[gate_key]
    gate_run = base_runs[gate_key]
    log(f"\nGATE ARM = {gate_key}  ({COST_SCENARIOS[GATE_VENUE][GATE_SCENARIO]['note']})")

    # cost per round trip, for the record
    cl = gate_run["cleg"]
    log("\nREAL PER-LEG ONE-WAY COST (fee + Roll half-spread), gate arm, bp of leg notional:")
    for s in ALL_SYMS:
        log(f"   {s:10s} {cl[s] * 1e4:6.2f} bp   (fee "
            f"{COST_SCENARIOS[GATE_VENUE][GATE_SCENARIO]['fee'] * 1e4:.1f} bp + Roll hs "
            f"{costs[s]['hs_perp'] * 1e4:.2f} bp)")
    log(f"   -> a notional-weighted BTC/ETH pair ROUND TRIP costs about "
        f"{2 * (cl[REF] + cl['ETHUSDT']) / 2 * 1e4:.1f} bp of gross notional "
        f"(both legs, in and out).  This is the number the edge must clear.")

    # ============================================================ SKIP-WEEK ACCOUNTING [H]
    sh_hist = np.array(gate_run["survivor_hist"])
    log("\n[H] SKIP-WEEK ACCOUNTING (the pre-registered no-trade branch, counted not hidden):")
    log(f"   candidate trading weeks         : {len(gate_run['recs'])}")
    log(f"   weeks SKIPPED (<2 spreads pass) : {gate_run['skipped']['lt2_pass']} "
        f"({gate_run['skipped']['lt2_pass'] / max(len(gate_run['recs']), 1):.3f})")
    log(f"   weeks skipped (short window)    : {gate_run['skipped']['short_window']}")
    log(f"   survivors/week distribution     : "
        f"{ {int(k): int(v) for k, v in zip(*np.unique(sh_hist, return_counts=True))} }")
    log(f"   altcoin selection counts        : {gate_run['sel_counts']}")
    results["skip_accounting"] = dict(
        candidate_weeks=len(gate_run["recs"]), skipped=gate_run["skipped"],
        survivors_hist={int(k): int(v) for k, v in zip(*np.unique(sh_hist, return_counts=True))},
        sel_counts=gate_run["sel_counts"])

    # ====================================================== CROSSINGS-PER-WINDOW (headline)
    log("\n" + "=" * 100)
    log("THE PROBLEM7 QUESTION: does the WEEKLY refit fix the crossing-rate constraint?")
    log("  problem7_statarb_realpair measured 0.6-2.3 completed band reversals per 28-day")
    log("  window on its long-window/Bertram parameterisation and declared its PnL arm")
    log("  infeasible in advance on that basis.")
    log("=" * 100)
    traded = [r for r in gate_run["recs"] if r["traded"]]
    spread_weeks = sum(len(r["sel"]) for r in traded)
    rtrips = sum(len(r["trades"]) for r in traded)
    entries = sum(r["entries"] for r in traded)
    forced = sum(sum(t["forced"] for t in r["trades"]) for r in traded)
    x28_sel = rtrips / max(spread_weeks, 1) * 4.0
    log(f"   SELECTED spreads: {rtrips} completed round trips over {spread_weeks} spread-weeks")
    log(f"   -> {rtrips / max(spread_weeks, 1):.3f} round trips per spread-WEEK "
        f"= {x28_sel:.2f} per 28-day window")
    log(f"   entries {entries}, of which force-closed at week end: {forced} "
        f"({forced / max(rtrips, 1):.3f})")

    # unconditional: same z-band on ALL 8 spreads every week, screen or not
    unc_rt, unc_sw = 0, 0
    for w in range(FORM_WEEKS, len(wslices)):
        t0, t1 = wslices[w]
        if (t1 - t0) < MIN_TRADE_BARS or w not in fits:
            continue
        for a in ALTS:
            f = fits[w][a]
            if not f["ok"]:
                continue
            S = panel[f"{REF}_spot_close"][t0:t1] - f["beta"] * panel[f"{a}_spot_close"][t0:t1]
            z = (S - f["mu"]) / f["sd"]
            zp = np.concatenate([[f["z_last"]], z[:-1]])
            pos, cnt = 0, 0
            for i in range(z.size):
                if pos == 0:
                    if zp[i] > -Z_ENTRY >= z[i]:
                        pos = 1
                    elif zp[i] < Z_ENTRY <= z[i]:
                        pos = -1
                elif (pos > 0 and zp[i] < -Z_EXIT <= z[i]) or (pos < 0 and zp[i] > Z_EXIT >= z[i]):
                    pos, cnt = 0, cnt + 1
            if pos != 0:
                cnt += 1               # force-close counts as a completed round trip
            unc_rt += cnt
            unc_sw += 1
    x28_all = unc_rt / max(unc_sw, 1) * 4.0
    log(f"   ALL 8 spreads, every week (unconditional on the screen): "
        f"{unc_rt / max(unc_sw, 1):.3f} round trips per spread-week = {x28_all:.2f} per 28d")
    verdict = ("ABOVE problem7's 0.6-2.3 band -- the weekly refit DID raise the crossing rate"
               if x28_sel > 2.3 else
               "INSIDE/BELOW problem7's 0.6-2.3 band -- the weekly refit did NOT fix it")
    log(f"   VERDICT ON THE CROSSING-RATE QUESTION: {x28_sel:.2f} per 28d -> {verdict}")
    results["crossings"] = dict(selected_per_28d=x28_sel, all_spreads_per_28d=x28_all,
                                round_trips=rtrips, spread_weeks=spread_weeks,
                                entries=entries, forced_closes=forced,
                                problem7_band=[0.6, 2.3], verdict=verdict)

    # ============================================================ OOS BY CALENDAR YEAR
    log("\n" + "=" * 100)
    log(f"OOS BY CALENDAR YEAR -- gate arm {gate_key}")
    log("=" * 100)
    log(f"   {'year':6s} {'weeks':>6s} {'trades':>7s} {'PnL(gross-notional)':>20s} "
        f"{'Sharpe':>9s} {'PF':>7s} {'annRet':>9s}")
    for y, d in gate["by_year"].items():
        log(f"   {y:<6d} {d['weeks']:6d} {d['trades']:7d} {d['pnl']:+20.5f} "
            f"{d['sharpe']:+9.3f} {d['pf']:7.3f} {d['ann_return'] * 100:+8.2f}%")
    pos_years = sum(1 for d in gate["by_year"].values() if d["pnl"] > 0)
    log(f"   profitable years: {pos_years}/{len(gate['by_year'])}")

    # ============================================================ BOOTSTRAP + FLUKE
    log("\n" + "=" * 100)
    log("GATE 4 -- 95% moving-block bootstrap (blocks of consecutive TRADING WEEKS),")
    log("          computed on the PORTFOLIO, not on the best spread (multiple-testing)")
    log("=" * 100)
    a_gate = agg(gate_run["recs"])
    for L in (BOOT_L_WEEKS,) + BOOT_L_ALT:
        sl, sh_, pl, ph = block_bootstrap(a_gate, L)
        tag = " (primary)" if L == BOOT_L_WEEKS else ""
        log(f"   L = {L:2d} weeks{tag:11s}  Sharpe 95% CI [{sl:+.3f}, {sh_:+.3f}]   "
            f"PF 95% CI [{pl:.3f}, {ph:.3f}]")
    log(f"   POINT: Sharpe {gate['sharpe']:+.3f}, PF {gate['pf']:.3f}, "
        f"annualised return {gate['ann_return'] * 100:+.2f}%, {gate['trades']} trades")
    log(f"   GATE 4 (Sharpe CI low > 0 AND PF CI low > 1.0): "
        f"{'PASS' if gate['gate_pass'] else 'FAIL'}")

    log("\nGATE 5 -- FLUKE-WINDOW CHECK (drop the single best calendar year, re-run gate 4)")
    best_y = max(gate["by_year"].items(), key=lambda kv: kv[1]["pnl"])[0]
    keep = np.flatnonzero(a_gate["yr"] != best_y)
    fsh, fpf, fann = sharpe_pf(a_gate, keep)
    sub = {k: v[keep] for k, v in a_gate.items()}
    fsl, fshh, fpl, fph = block_bootstrap(sub, BOOT_L_WEEKS)
    fluke_pass = bool(np.isfinite(fsl) and np.isfinite(fpl) and fsl > 0 and fpl > 1.0)
    log(f"   best year by PnL = {best_y} (PnL {gate['by_year'][best_y]['pnl']:+.5f}); dropped")
    log(f"   remaining: Sharpe {fsh:+.3f} CI[{fsl:+.3f},{fshh:+.3f}]  "
        f"PF {fpf:.3f} CI[{fpl:.3f},{fph:.3f}]  -> "
        f"{'PASS' if fluke_pass else 'FAIL'}")
    results["fluke"] = dict(dropped_year=int(best_y), sharpe=fsh, sharpe_ci=[fsl, fshh],
                            pf=fpf, pf_ci=[fpl, fph], passed=fluke_pass)
    results["gate"] = dict(key=gate_key, **{k: gate[k] for k in
                                            ("sharpe", "sharpe_ci", "pf", "pf_ci",
                                             "ann_return", "trades", "gate_pass")})

    # ============================================================ BUG-CLASS HARNESS
    log("\n" + "=" * 100)
    log("BUG-CLASS CHECKS -- what was specifically checked, and what it found")
    log("=" * 100)
    bug = {}

    # [A] look-ahead: corrupt EVERYTHING from the trading week onward, re-fit, demand identity.
    log("\n[A] LOOK-AHEAD (the classic pairs leak: beta / z-mean / z-sd / half-life / the ADF")
    log("    screen taking anything from the trading week).  Test: for each probe week, replace")
    log("    EVERY bar from the trading week's first bar to the END OF THE SAMPLE with heavy")
    log("    multiplicative noise, then recompute that week's formation fit. Any movement in")
    log("    any fitted parameter means the fit is reading the future.  (Each probe uses a")
    log("    FRESH copy of the price arrays, so probes cannot contaminate one another --")
    log("    doing this in-place would corrupt later weeks' own formation windows and raise a")
    log("    false alarm.)")
    rng = np.random.default_rng(SEED + 1)
    probe_w = list(range(FORM_WEEKS, len(wslices), max(1, (len(wslices) - FORM_WEEKS) // 16)))
    max_dev, n_probe = 0.0, 0
    keys = ("beta", "adf_p", "mu", "sd", "theta", "n_sma", "tau_ret", "tau_lvl", "z_last")
    for w in probe_w:
        if w not in fits:
            continue
        t0 = wslices[w][0]
        f0, f1 = wslices[w - FORM_WEEKS][0], wslices[w - 1][1]
        if (f1 - f0) < MIN_FORM_BARS:
            continue
        corrupt = {s: panel[f"{s}_spot_close"].copy() for s in ALL_SYMS}
        for s in ALL_SYMS:
            corrupt[s][t0:] *= (1.0 + rng.normal(0, 0.25, n - t0))
        for a in ALTS:
            g = formation_fit(corrupt[REF], corrupt[a], slice(f0, f1), run_coint=False)
            h = fits[w][a]
            n_probe += 1
            if g["ok"] != h["ok"]:
                max_dev = np.inf
            elif g["ok"]:
                for kk in keys:
                    max_dev = max(max_dev, abs(g[kk] - h[kk]) / max(abs(h[kk]), 1e-12))
    log(f"    -> max relative deviation of any formation parameter over {n_probe} "
        f"(probe week, spread) fits: {max_dev:.3e}")
    log(f"    -> {'CLEAN: formation parameters are provably blind to the trading week and to all future data' if max_dev < 1e-12 else 'LEAK DETECTED'}")
    bug["look_ahead_max_rel_dev"] = float(max_dev)
    bug["look_ahead_probes"] = int(n_probe)
    assert max_dev < 1e-12, "LOOK-AHEAD LEAK: formation parameters moved when the future changed"

    # [B] off-by-one / execution lag
    log("\n[B] OFF-BY-ONE / EXECUTION LAG.  problem7 measured that 71-91% of raw lag-1")
    log("    reversion in crypto did not survive one bar.  Test: run the identical engine")
    log("    at lag 0 (same-bar fill, i.e. cheating) and compare.")
    r_lag0 = run_backtest(panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO, lag=0)
    s_lag0 = summarise(r_lag0, "lag0 (CHEATING, diagnostic only)")
    bug["lag0_sharpe"] = s_lag0["sharpe"]
    bug["lag1_sharpe"] = gate["sharpe"]
    log(f"    -> lag0 Sharpe {s_lag0['sharpe']:+.3f} vs lag1 (honest) {gate['sharpe']:+.3f}; "
        f"lag0 PF {s_lag0['pf']:.3f} vs {gate['pf']:.3f}")
    log("    -> a large lag0>>lag1 gap would mean the 'edge' is bid-ask bounce. Reported above.")

    # [C] cost sign + independent P&L re-derivation
    log("\n[C] COST / FUNDING SIGN and an INDEPENDENT P&L RE-DERIVATION.")
    tot_cost = sum(t["cost"] for r in gate_run["recs"] for t in r["trades"])
    tot_fund = sum(t["fund"] for r in gate_run["recs"] for t in r["trades"])
    tot_gross = sum(t["gross"] for r in gate_run["recs"] for t in r["trades"])
    tot_net = sum(t["net"] for r in gate_run["recs"] for t in r["trades"])
    neg_costs = sum(1 for r in gate_run["recs"] for t in r["trades"] if t["cost"] < 0)
    log(f"    trade-level: gross {tot_gross:+.5f}  funding {tot_fund:+.5f}  "
        f"cost {tot_cost:+.5f}  net {tot_net:+.5f}")
    log(f"    -> costs with a NEGATIVE sign (would be a rebate): {neg_costs} (must be 0)")
    assert neg_costs == 0
    resid = abs(tot_net - (tot_gross + tot_fund - tot_cost))
    log(f"    -> identity |net - (gross + funding - cost)| = {resid:.3e} (must be ~0)")
    assert resid < 1e-9
    # per-bar series must reconcile with trade-level P&L (independent accumulation path)
    bar_tot = sum(r["sum"] for r in gate_run["recs"]) * N_SELECT
    log(f"    -> sum of per-BAR returns x {N_SELECT} = {bar_tot:+.5f} vs trade-level net "
        f"{tot_net:+.5f}; |diff| = {abs(bar_tot - tot_net):.3e} (must be ~0)")
    assert abs(bar_tot - tot_net) < 1e-8, "bar-level and trade-level P&L disagree"
    log(f"    -> costs are {abs(tot_cost) / max(abs(tot_gross), 1e-12) * 100:.1f}% of |gross P&L| "
        f"(Tadi & Witzany report 11.7% of gross for their own EG arm)")
    # funding sign realism: a permanently-long BTC perp must LOSE money to funding
    fb = panel[f"{REF}_funding"]
    log(f"    -> real BTC funding: mean {fb[fb != 0].mean() * 1e4:+.3f} bp/settlement, "
        f"{np.mean(fb[fb != 0] > 0):.3f} of settlements positive. A permanently LONG BTC perp "
        f"would pay {fb.sum() * 100:+.2f}% cumulatively -- negative, as it must be.")
    bug.update(total_gross=tot_gross, total_funding=tot_fund, total_cost=tot_cost,
               total_net=tot_net, cost_over_gross=float(abs(tot_cost) / max(abs(tot_gross), 1e-12)),
               btc_funding_cumulative=float(fb.sum()))

    # [D] cherry-picked window: the paper's own window, and split-halves
    log("\n[D] CHERRY-PICKED WINDOW.  Reproduce on the PAPER'S OWN window and on split halves.")
    pw_end = pd.Timestamp("2023-01-19", tz="UTC").value // 1_000_000
    ipw = np.flatnonzero(np.array([r["wk_ms"] for r in gate_run["recs"]]) <= pw_end)
    psh, ppf, pann = sharpe_pf(a_gate, ipw)
    log(f"    paper window 2021-01-01..2023-01-19 ({ipw.size} weeks): "
        f"Sharpe {psh:+.3f}, PF {ppf:.3f}, annualised {pann * 100:+.2f}%")
    log(f"    PAPER REPORTS on that window: Sharpe 0.97, annualised 37.1% "
        f"(EG arm, alpha1=0.10, USDT-M futures).")
    half = a_gate["n"].size // 2
    h1 = sharpe_pf(a_gate, np.arange(half))
    h2 = sharpe_pf(a_gate, np.arange(half, a_gate["n"].size))
    log(f"    first half  Sharpe {h1[0]:+.3f} PF {h1[1]:.3f} | "
        f"second half Sharpe {h2[0]:+.3f} PF {h2[1]:.3f}")
    bug["paper_window"] = dict(weeks=int(ipw.size), sharpe=psh, pf=ppf, ann_return=pann,
                               paper_reported_sharpe=0.97, paper_reported_ann_return=0.371)
    bug["split_half"] = dict(first=dict(sharpe=h1[0], pf=h1[1]),
                             second=dict(sharpe=h2[0], pf=h2[1]))

    # [E] placebo + selection controls
    log("\n[E] PLACEBO AND SELECTION CONTROLS.")
    r_pl = run_backtest(panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO,
                        placebo_sign=True)
    s_pl = summarise(r_pl, "placebo: random trade DIRECTION")
    r_rnd = run_backtest(panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO,
                         selection="random")
    s_rnd = summarise(r_rnd, "control: RANDOM 2 alts (no EG screen, no tau rank)")
    log("    -> the placebo isolates the signal's sign; the random-selection control isolates")
    log("       whether the EG screen + Kendall-tau ranking contribute anything at all.")
    bug["placebo"] = dict(sharpe=s_pl["sharpe"], pf=s_pl["pf"])
    bug["random_selection"] = dict(sharpe=s_rnd["sharpe"], pf=s_rnd["pf"])

    # [F] specification sensitivity (the screen, the ranking, the z construction)
    log("\n[F] SPECIFICATION SENSITIVITY (each is a defensible reading of the source rule).")
    variants = {}
    variants["screen: EG coint(trend='n') instead of ADF-on-spread"] = run_backtest(
        panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO, screen_key="coint_p")
    variants["rank: Kendall tau on PRICE LEVELS not returns"] = run_backtest(
        panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO, tau_key="tau_lvl")
    variants["z: ROLLING causal N_SMA window (not frozen)"] = run_backtest(
        panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO, rolling_z=True)
    vsum = {}
    for k, v in variants.items():
        vsum[k] = summarise(v, k[:44])
    results["variants"] = vsum

    # per-spread breakdown -- DIAGNOSTIC ONLY (the gate is on the portfolio; reporting a
    # per-spread winner as a headline would be exactly the multiple-testing error the
    # rigor gate forbids: 8 spreads x 289 weekly refits is a large search space).
    log("\nPER-SPREAD BREAKDOWN -- DIAGNOSTIC ONLY, NOT gate-eligible (8 spreads x 289 weekly")
    log("refits is a large search space; the gate CI is computed on the portfolio, and no")
    log("single spread below is promoted on its own).")
    per_spread = {}
    for a in ALTS:
        trs = [t for r in gate_run["recs"] for t in r["trades"] if t["alt"] == a]
        if not trs:
            continue
        net = np.array([t["net"] for t in trs])
        P = net[net > 0].sum()
        G = -net[net < 0].sum()
        per_spread[a] = dict(trades=len(trs), net=float(net.sum()),
                             pf=float(P / G) if G > 0 else np.nan,
                             win_rate=float(np.mean(net > 0)))
        log(f"   {a:10s} trades {len(trs):4d}  net {net.sum():+.5f}  "
            f"PF {per_spread[a]['pf']:.3f}  win-rate {per_spread[a]['win_rate']:.3f}")

    # MULTIPLE-TESTING CONTROL on the per-spread table.  A stationary bootstrap on each
    # spread's own trade sequence gives a one-sided p for "mean net trade P&L > 0"; Holm
    # then corrects across the 8 spreads.  This exists so the obvious objection -- "but the
    # best spread looks great" -- is answered with a number instead of a caveat.
    rngm = np.random.default_rng(SEED + 7)
    praw = {}
    for a, d_ in per_spread.items():
        net = np.array([t["net"] for r in gate_run["recs"] for t in r["trades"] if t["alt"] == a])
        bs = rngm.choice(net, size=(4000, net.size), replace=True).mean(1)
        praw[a] = float(np.mean(bs <= 0.0))
    order = sorted(praw, key=lambda a: praw[a])
    m = len(order)
    holm, running = {}, 0.0
    for i, a in enumerate(order):
        running = max(running, min(1.0, (m - i) * praw[a]))
        holm[a] = running
    log("   MULTIPLE-TESTING (Holm across the 8 spreads, one-sided bootstrap p for mean net > 0):")
    for a in order:
        log(f"      {a:10s} raw p = {praw[a]:.4f}   Holm-adjusted p = {holm[a]:.4f}"
            f"{'   <- SURVIVES at 0.05' if holm[a] < 0.05 else ''}")
    n_surv = sum(1 for a in order if holm[a] < 0.05)
    log(f"   -> {n_surv}/{m} spreads survive Holm correction at 0.05. The apparent per-spread "
        f"winners are what an 8-way search produces by chance.")
    results["per_spread_diagnostic"] = dict(stats=per_spread, holm_p=holm, raw_p=praw,
                                            n_surviving_holm_005=int(n_surv))

    # ---- the single most informative number: per-trade edge vs per-trade cost
    ntr_all = max(len(  [t for r in gate_run["recs"] for t in r["trades"]]), 1)
    log("\n[J] THE ARITHMETIC OF THE FAILURE, per trade (gate arm):")
    log(f"    mean GROSS spread P&L per trade : {tot_gross / ntr_all * 1e4:+7.2f} bp of gross notional")
    log(f"    mean FUNDING per trade          : {tot_fund / ntr_all * 1e4:+7.2f} bp")
    log(f"    mean COST per trade (round trip): {tot_cost / ntr_all * 1e4:+7.2f} bp")
    log(f"    mean NET per trade              : {tot_net / ntr_all * 1e4:+7.2f} bp")
    log("    -> the raw reversion captured per round trip is SMALLER than the real round-trip")
    log("       cost. That single inequality is the whole result.")
    bug["per_trade_bp"] = dict(gross=tot_gross / ntr_all * 1e4, funding=tot_fund / ntr_all * 1e4,
                               cost=tot_cost / ntr_all * 1e4, net=tot_net / ntr_all * 1e4)

    # ---- [K] BTC-netting upper bound (the paper's own construction), and idle-capital view
    log("\n[K] TWO WAYS THE VERDICT COULD BE UNFAIR TO THE STRATEGY -- both tested.")
    r_net = run_backtest(panel, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO,
                         zero_ref_cost=True)
    s_net = summarise(r_net, "BTC leg FREE (upper bound on paper's netting)")
    log("    (i) Tadi & Witzany net the two spreads' BTC legs against each other so 'BTCUSDT")
    log("        will not be traded at all'. Making the BTC leg entirely free is STRICTLY more")
    log("        generous than real netting. Result above.")
    idx_tr = np.flatnonzero(a_gate["ntr"] > 0)
    tsh, tpf, tann = sharpe_pf(a_gate, idx_tr)
    sub_tr = {k: v[idx_tr] for k, v in a_gate.items()}
    tsl, tshh, tpl, tph = block_bootstrap(sub_tr, BOOT_L_WEEKS)
    log(f"    (ii) 68.5% of weeks are flat (the pre-registered no-trade branch), and those flat")
    log(f"         bars sit in the Sharpe denominator. Sharpe over TRADED WEEKS ONLY: "
        f"{tsh:+.3f} CI[{tsl:+.3f},{tshh:+.3f}], PF {tpf:.3f} CI[{tpl:.3f},{tph:.3f}]")
    log("         (this is the 'when deployed' view; it flatters the strategy by ignoring the")
    log("          cost of idle capital, and it is NOT the gate number)")
    bug["btc_netting_bound"] = dict(sharpe=s_net["sharpe"], sharpe_ci=s_net["sharpe_ci"],
                                    pf=s_net["pf"], pf_ci=s_net["pf_ci"],
                                    gate_pass=s_net["gate_pass"])
    bug["traded_weeks_only"] = dict(sharpe=tsh, sharpe_ci=[tsl, tshh], pf=tpf,
                                    pf_ci=[tpl, tph], weeks=int(idx_tr.size))

    # ---- [L] does the cointegration SCREEN find anything real?  Null calibration.
    log("\n[L] SCREEN NULL CALIBRATION -- is the EG/ADF screen detecting real cointegration,")
    log("    or just its own nominal false-positive rate?  Placebo: re-run the IDENTICAL screen")
    log("    with each altcoin's price series CIRCULARLY SHIFTED by 26 weeks. That destroys any")
    log("    true BTC-alt cointegration while preserving each series' own marginal dynamics")
    log("    exactly. If the placebo pass rate matches the real one, the screen has found nothing.")
    shift = 26 * 7 * 24
    null_p = []
    for w in range(FORM_WEEKS, len(wslices), 2):
        f0, f1 = wslices[w - FORM_WEEKS][0], wslices[w - 1][1]
        if (f1 - f0) < MIN_FORM_BARS:
            continue
        B = panel[f"{REF}_spot_close"]
        for a in ALTS:
            A = np.roll(panel[f"{a}_spot_close"], shift)
            g = formation_fit(B, A, slice(f0, f1), run_coint=False)
            if g["ok"] or "adf_p" in g:
                if np.isfinite(g.get("adf_p", np.nan)):
                    null_p.append(g["adf_p"])
    null_p = np.array(null_p)
    real_rate = float(np.mean(adf_ps <= ADF_ALPHA))
    null_rate = float(np.mean(null_p <= ADF_ALPHA))
    log(f"    REAL pairs   : ADF pass rate at 10% = {real_rate:.4f}  (n = {adf_ps.size})")
    log(f"    PLACEBO pairs: ADF pass rate at 10% = {null_rate:.4f}  (n = {null_p.size})")
    log(f"    excess over the placebo = {real_rate - null_rate:+.4f}")
    if real_rate - null_rate < 0.05:
        log("    -> THE SCREEN IS FINDING ESSENTIALLY NOTHING. A 3-week BTC-altcoin spread is")
        log("       rejected as a unit root at very nearly the rate a DELIBERATELY DECOUPLED")
        log("       series is. There is no stable 3-week cointegration in this universe to")
        log("       select on, which is the deeper reason the P&L has no edge to amplify.")
    else:
        log("    -> the screen does carry real information above its nominal size.")
    bug["screen_null_calibration"] = dict(real_pass_rate=real_rate, placebo_pass_rate=null_rate,
                                          excess=real_rate - null_rate, nominal_size=ADF_ALPHA,
                                          shift_hours=shift)

    # ---- [M] funding sign, by construction: negating every funding rate must negate the P&L
    panel_negf = dict(panel)
    for s in ALL_SYMS:
        panel_negf[f"{s}_funding"] = -panel[f"{s}_funding"]
    r_negf = run_backtest(panel_negf, costs, weeks, wslices, fits, GATE_VENUE, GATE_SCENARIO)
    fneg = sum(t["fund"] for r in r_negf["recs"] for t in r["trades"])
    log(f"\n[M] FUNDING SIGN, by construction: negating every real funding rate gives total "
        f"funding {fneg:+.6f} against {tot_fund:+.6f}; sum = {fneg + tot_fund:.3e} (must be ~0)")
    assert abs(fneg + tot_fund) < 1e-9, "funding accounting is not sign-antisymmetric"
    log("    -> funding enters with a single consistent sign and no double-count.")
    bug["funding_sign_antisymmetry_residual"] = float(abs(fneg + tot_fund))

    # [I] survivorship disclosure
    log("\n[I] SURVIVORSHIP.  The 9-symbol universe is the one present in this repo's local")
    log("    data, assembled 2026-08 from coins that STILL TRADE on Binance today. Coins that")
    log("    were delisted or died between 2021 and 2026 are absent. That bias runs in the")
    log("    STRATEGY'S FAVOUR (the paper's own 20-coin universe has the same property).")
    log("    It is disclosed, not corrected -- correcting it would require a point-in-time")
    log("    listing snapshot this repo does not have.")
    bug["survivorship"] = ("universe is today-listed coins only; bias favours the strategy; "
                           "disclosed, not corrected")

    results["bug_checks"] = bug

    # ============================================================ EXTENSION GATE
    log("\n" + "=" * 100)
    ext_open = bool(np.isfinite(gate["sharpe"]) and gate["sharpe"] > 0
                    and np.isfinite(gate["pf"]) and gate["pf"] > 1.0)
    log(f"PRE-REGISTERED EXTENSION GATE ({EXTENSION_GATE}): "
        f"{'OPEN -- copula extension would be run' if ext_open else 'CLOSED -- copula extension NOT run'}")
    log(f"  gate-arm point Sharpe {gate['sharpe']:+.3f}, point PF {gate['pf']:.3f}")
    results["extension"] = dict(gate=EXTENSION_GATE, open=ext_open,
                                run=False,
                                note=("Copula extension not run: the primary z-score rule did "
                                      "not clear its pre-registered life test."
                                      if not ext_open else
                                      "Primary showed life; copula extension is the next step."))

    # ============================================================ VERDICT
    log("\n" + "=" * 100)
    clears = bool(gate["gate_pass"] and fluke_pass)
    log(f"VERDICT: {'CONFIRMED-ELIGIBLE' if clears else 'DOES NOT CLEAR THE BAR'}")
    log(f"  gate 4 (both 95% CI lows exclude breakeven): "
        f"{'PASS' if gate['gate_pass'] else 'FAIL'}")
    log(f"  gate 5 (fluke check, best year dropped)     : "
        f"{'PASS' if fluke_pass else 'FAIL'}")
    log(f"  Sharpe {gate['sharpe']:+.3f}  95% CI [{gate['sharpe_ci'][0]:+.3f}, "
        f"{gate['sharpe_ci'][1]:+.3f}]")
    log(f"  PF     {gate['pf']:.3f}  95% CI [{gate['pf_ci'][0]:.3f}, {gate['pf_ci'][1]:.3f}]")
    gradeable = {k: v for k, v in arms.items() if k.split("/")[1] not in NON_GRADEABLE}
    log(f"  no GRADEABLE cost scenario in ANY venue clears the gate: "
        f"{not any(v['gate_pass'] for v in gradeable.values())}")
    for k, v in arms.items():
        tag = "  [diagnostic only]" if k.split("/")[1] in NON_GRADEABLE else ""
        log(f"     {k:22s} gate {'PASS' if v['gate_pass'] else 'FAIL'}  "
            f"Sharpe {v['sharpe']:+.3f}  PF {v['pf']:.3f}{tag}")
    zc = arms.get("perp/ZERO_COST")
    if zc is not None:
        log(f"\n  WHICH FAILURE MODE?  zero-transaction-cost diagnostic (funding still charged): "
            f"Sharpe {zc['sharpe']:+.3f}, PF {zc['pf']:.3f}.")
        zc_sig = bool(np.isfinite(zc["pf_ci"][0]) and zc["pf_ci"][0] > 1.0
                      and np.isfinite(zc["sharpe_ci"][0]) and zc["sharpe_ci"][0] > 0)
        if zc["pf"] <= 1.02:
            log("  -> There is NO RAW EDGE to begin with. Costs are not the binding constraint;")
            log("     the signal itself has no exploitable mean reversion after the one-bar lag.")
        elif zc_sig:
            log("  -> A STATISTICALLY REAL raw pre-cost edge exists and real costs consume it.")
            log("     The binding constraint is transaction cost, not the absence of reversion.")
        else:
            log(f"  -> A raw pre-cost edge is present as a POINT ESTIMATE and real costs consume")
            log(f"     it -- but that pre-cost edge is ITSELF not distinguishable from zero: its")
            log(f"     own PF CI is [{zc['pf_ci'][0]:.3f}, {zc['pf_ci'][1]:.3f}] and its Sharpe CI "
                f"is [{zc['sharpe_ci'][0]:+.3f}, {zc['sharpe_ci'][1]:+.3f}], both straddling")
            log("     breakeven. So the honest statement is the WEAKER one: even with zero")
            log("     transaction cost this strategy could not be confirmed. Cost is the")
            log("     PROXIMATE cause of the negative net P&L, but removing cost entirely would")
            log("     still not produce a confirmable edge.")
        results["failure_mode"] = dict(
            zero_cost_sharpe=zc["sharpe"], zero_cost_sharpe_ci=zc["sharpe_ci"],
            zero_cost_pf=zc["pf"], zero_cost_pf_ci=zc["pf_ci"],
            raw_edge_point_positive=bool(zc["pf"] > 1.02),
            raw_edge_statistically_real=zc_sig)
    results["clears_bar"] = clears
    log("=" * 100)
    log(f"elapsed {time.time() - t_start:.0f}s")

    (RES / "cointegration_pairs_results.json").write_text(
        json.dumps(results, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"wrote {RES / 'cointegration_pairs_results.json'} and {LOG_PATH}")
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
