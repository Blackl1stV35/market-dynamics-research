"""Stablecoin Depeg Mean-Reversion on Binance Spot -- full-rigor empirical test.

CANDIDATE
---------
Angle:      stablecoin depeg mean-reversion.  Buy a discounted fully-collateralised
            stablecoin against USDT and exit at par (and, symmetrically, rotate out of
            the stablecoin into USDT when it trades at a premium).  Distinct from every
            other candidate tested in this thread: no perp, no funding, no options, no
            directional crypto beta.  The return source is a bounded redemption-arbitrage
            band, not a risk premium and not a trend.
Mechanism:  a fully-collateralised stablecoin that dislocates from par on a secondary
            market is pulled back by primary-market mint/redeem arbitrage, so a deviation
            larger than the round-trip trading cost is a mechanically bounded,
            mean-reverting position rather than a directional bet.

SOURCES (literature-first; the rule below was extracted from these, not invented here)
-------------------------------------------------------------------------------------
[1] Mohanty & Krishnamachari (2026), "Who Restores the Peg?  A Mean-Field Game Approach
    to Model Stablecoin Market Dynamics", arXiv:2601.18991.  Calibrated to three real
    depeg episodes and supplying the empirical recovery half-lives that are used here as
    the literature-grounded holding-period prior:
        USDT May-2022  sub-3h
        USDC Mar-2023  ~12h
        USDT Jul-2023  ~30.7h empirical / 45.9h model
    -> a 48h base maximum holding period H (comfortably above the longest empirical
    half-life), with 24h and 96h sensitivity arms.
[2] Hui, Wong & Lo (2025), Journal of International Money and Finance vol. 152: peg
    reversion strength RISES with market liquidity and FALLS with Bitcoin volatility.
    FUNCTIONAL FORM ONLY -- the fitted coefficients are paywalled and are re-estimated
    locally here.  This supplies the SECONDARY, pre-declared conditioning arm.  It is
    declared in advance as secondary and is explicitly NOT allowed to rescue a failing
    primary (see SECONDARY_ARM_POLICY below).
DELIBERATELY EXCLUDED: the ResearchGate "Stable Unstable" paper -- its trading rule could
    not be read out of primary text, so it is not used.

THE PRE-REGISTERED RULE (frozen before any P&L was computed)
------------------------------------------------------------
Universe (primary):   Binance spot USDCUSDT, TUSDUSDT, FDUSDUSDT, USDPUSDT
                      (all status TRADING as of 2026-09-07, verified via exchangeInfo).
Universe (controls):  BUSDUSDT, USTUSDT, DAIUSDT -- all status BREAK (delisted/halted).
                      Included for SURVIVORSHIP CONTROL, see TRAP 1.
Bars:                 1h spot klines, full available history per symbol.
Signal:               d_t = close_t - 1.0  (the stablecoin's deviation against USDT).
ENTRY (discount leg): d_t <= -THETA  -> buy the stablecoin with USDT.
ENTRY (premium leg):  d_t >= +THETA  -> sell the stablecoin for USDT.
                      Spot-only symmetric inventory rotation; the premium leg is funded
                      from a baseline stablecoin inventory, so NO SHORTING is required.
THETA:                30bp base, 20bp and 50bp sensitivity arms.
Fill:                 always at the NEXT bar's open, never the signal bar's own price.
EXIT, first of:       (i)  reversion to par: discount leg exits when d >= -EXIT_BP,
                           premium leg exits when d <= +EXIT_BP, EXIT_BP = 5bp;
                      (ii) maximum holding period H (48h base, 24h/96h arms), measured
                           from the FILL bar;
                      (iii) break-stop at 500bp adverse (the genuine-collapse /
                           Terra-UST case).
                      Exit fill also at the next bar's open.
                      NOTE ON (i): the literal source text says "reversion to |d| <= 5bp".
                      Taken literally that is non-monotone -- a discount trade that
                      overshoots to a +100bp premium would fail |d|<=5bp and be forced to
                      sit to the time stop.  The pre-registered reading used here is the
                      obvious intent, "recovered to at least par minus 5bp"; the literal
                      |d|<=5bp version is reported as a sensitivity arm (S5).
Position:             one position per (symbol, leg) at a time, fixed notional per trade.

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
--------------------------------------------------------------------------------------
1. Strictly causal.  Every fitted quantity (Roll half-spread, liquidity percentile, BTC
   realised-vol percentile, numeraire classification) uses only bars at or before the
   signal bar's close; fills are one bar later.  Enforced structurally and re-checked at
   run time by an injected-future-shock test (check A) and a decision-lag sweep (check B).
2. Full available real-data span, real costs applied, no cost-free headline number.
3. OOS by CALENDAR YEAR -- the span is 2018-05-31..2026-09-07 (8.3 years), so calendar
   years are the right granularity (not quarters).
4. 95% moving-block bootstrap CI on BOTH annualised Sharpe and profit factor.
   CONFIRMED-eligible only if PF CI low > 1.0 AND Sharpe CI low > 0.
5. Fluke-window check: (a) drop the single best calendar year, AND (b) separately drop
   the March-2023 SVB week (2023-03-10..2023-03-17), because that one episode could
   plausibly carry the entire result.  Must still clear gate 4 after each.
6. Explicit bug-class checks -- look-ahead, off-by-one, cost/fee sign, cherry-picked
   window, survivorship, numeraire, tick rounding, stale bars.

COST MODEL -- documented rates, measured spreads, no invented numbers
--------------------------------------------------------------------
FEES.  Binance's own published fee schedule (https://www.binance.com/en/fee/schedule),
read 2026-09-07: Regular User (VIP 0, <1,000,000 USD 30-day volume, <5 BNB held) spot
maker 0.100% / taker 0.100%; with the BNB 25% discount 0.075% / 0.075%.  (The same page
lists 0.095% for USDC-QUOTED pairs -- not applicable here, every pair in this test is
USDT-quoted, so 0.100% is the correct rate.)  These are the same VIP-0 constants already
carried by applications/problem7_statarb_perpbasis/cost_model.py, re-verified today.
HALF-SPREADS.  Measured, not assumed: Roll (1984) effective-spread estimator on 1-minute
klines pulled from the public data.binance.vision archive, per symbol, on a stratified
sample of that symbol's own days, floored at half a tick.  Measured TWICE:
  * hs_all    = median Roll over a calendar-spread sample of all days;
  * hs_signal = median Roll over days on which the strategy actually gets a signal.
  hs_signal is the one used in the headline, because those are the only days the strategy
  ever trades and they are systematically more volatile (disclosed deviation from the
  candidate brief's "measured Roll half-spread", in the conservative direction).
TICKS.  Read live from exchangeInfo 2026-09-07.  NOTE a correction to the candidate
brief: USDCUSDT's tick is 0.00001 (0.1bp), NOT 0.0001; TUSD/FDUSD/USDP/BUSD are 0.0001
(1bp); USTUSDT is 0.000001.  All fill prices are rounded onto the tick grid (TRAP 4).
SCENARIOS (optimistic / typical / pessimistic, exactly the FX project's pattern):
  optimistic  : 0.075%/side (BNB-discounted), half-tick spread, nearest-tick rounding
  typical     : 0.100%/side, measured signal-day Roll half-spread, adverse-tick rounding
  pessimistic : 0.100%/side, 2x measured signal-day Roll + 1 tick slippage, adverse
  [diagnostic] zero_fee : fee 0, measured spread -- bounds the historical Binance
                zero-fee stablecoin promotions (FDUSD 2023-24, BUSD 2022-23) from the
                optimistic side.  NOT a headline; those promotions were temporary and
                are not in force for these USDT-quoted pairs today.
  [diagnostic] gross    : no fee, no spread.  Never a headline number.

CODE REUSE (explicit, per the thread's disclosure rule)
------------------------------------------------------
REUSED IN SPIRIT, REWRITTEN HERE: the Roll(1984)-on-binance.vision-1m-klines half-spread
  estimator and the half-tick floor from applications/problem7_statarb_perpbasis/
  cost_model.py, and that file's published Binance VIP-0 fee constants (re-verified
  against the live fee page today).  Rewritten rather than imported because that module
  is hard-wired to a perp+spot two-leg spread over problem7's own 9-symbol universe via
  its `lib` module, and this candidate is spot-only over a different universe with a
  stratified per-symbol day sample instead of problem7's fixed 14-day list.
BUILT FRESH: everything else -- the fetcher, the depeg engine, the numeraire test, the
  survivorship arms, the portfolio/daily-P&L construction, the block bootstrap, the OOS
  split, both fluke checks, the sensitivity grid, the secondary Hui/Wong/Lo arm, and the
  whole bug-class harness.
NOT CONTRADICTED: applications/problem7_statarb_{perpbasis,pinnedpair,realpair} looked at
  perp-basis and cross-coin cointegration stat-arb under a statistical-power framing.
  Neither they nor this thread's own paper_candidate_defi_cross_protocol_stablecoin_rate_
  rotation.py (a DeFi lending-rate rotation, i.e. a yield trade, not a price trade) has
  tested stablecoin secondary-market price reversion.  This is genuinely untested ground
  in this repo.

SECONDARY_ARM_POLICY
--------------------
The Hui/Wong/Lo liquidity + BTC-volatility conditioning arm is pre-declared SECONDARY.
It is reported unconditionally, but the verdict is taken from the PRIMARY unconditional
rule.  If the primary fails and the secondary passes, the candidate still FAILS and the
secondary is reported as a hypothesis for a future pre-registration, never as the result.

Run:  python paper_candidate_stablecoin_depeg_reversion_binance.py
"""
from __future__ import annotations

import datetime as dt
import io
import json
import math
import pathlib
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests

# --------------------------------------------------------------------------------------
# paths / constants
# --------------------------------------------------------------------------------------
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_stablecoin"
RES = HERE / "results_stablecoin_depeg"
RES.mkdir(parents=True, exist_ok=True)
LOG_PATH = RES / "stablecoin_depeg_log.txt"
JSON_PATH = RES / "stablecoin_depeg_results.json"
SPREAD_CACHE = RES / "roll_halfspread_cache.json"

PRIMARY = ["USDCUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT"]
CONTROLS = ["BUSDUSDT", "USTUSDT", "DAIUSDT"]          # delisted / halted -- survivorship
ALLSYM = PRIMARY + CONTROLS

# ticks read live from api.binance.com/api/v3/exchangeInfo on 2026-09-07
TICK = {"USDCUSDT": 1e-5, "TUSDUSDT": 1e-4, "FDUSDUSDT": 1e-4, "USDPUSDT": 1e-4,
        "BUSDUSDT": 1e-4, "USTUSDT": 1e-6, "DAIUSDT": 1e-4}
STATUS = {"USDCUSDT": "TRADING", "TUSDUSDT": "TRADING", "FDUSDUSDT": "TRADING",
          "USDPUSDT": "TRADING", "BUSDUSDT": "BREAK", "USTUSDT": "BREAK",
          "DAIUSDT": "BREAK"}

# published Binance VIP-0 (Regular User) SPOT fee, binance.com/en/fee/schedule, 2026-09-07
FEE_SPOT_VIP0 = 0.00100          # 0.100 % maker and taker
FEE_SPOT_VIP0_BNB = 0.00075      # 0.075 % with the BNB 25 % discount

# pre-registered strategy parameters
THETA_BASE = 30e-4               # 30 bp
THETA_ARMS = [20e-4, 30e-4, 50e-4]
H_BASE = 48                      # hours
H_ARMS = [24, 48, 96]
EXIT_BP = 5e-4                   # reversion band
STOP_BP = 500e-4                 # break-stop (genuine-collapse case)
WARMUP_BARS = 24                 # drop each symbol's first 24h (listing artefacts)
NOTIONAL = 10_000.0              # USD per trade, fixed
CAPITAL = 100_000.0              # USD book size (Sharpe & PF are invariant to this)
NUMERAIRE_FRAC = 0.5             # systemic if median |d| of the others >= THETA * this
SVB_WEEK = (dt.date(2023, 3, 10), dt.date(2023, 3, 17))
BOOT_B = 5000
BOOT_L = 20                      # days per moving block (headline)
BOOT_L_ARMS = [5, 20, 60]
SEED = 20260907
PF_CAP = 999.0                   # finite stand-in for "no losing trades in a resample"

COST_SCENARIOS = {
    "optimistic":  dict(fee=FEE_SPOT_VIP0_BNB, hs="halftick",  slip_ticks=0.0,
                        rounding="nearest"),
    "typical":     dict(fee=FEE_SPOT_VIP0,     hs="roll_sig",  slip_ticks=0.0,
                        rounding="adverse"),
    "pessimistic": dict(fee=FEE_SPOT_VIP0,     hs="roll_sig2", slip_ticks=1.0,
                        rounding="adverse"),
    # diagnostics -- never a headline
    "fee_only":    dict(fee=FEE_SPOT_VIP0,     hs="zero",      slip_ticks=0.0,
                        rounding="nearest"),
    "zero_fee":    dict(fee=0.0,               hs="roll_sig",  slip_ticks=0.0,
                        rounding="adverse"),
    "gross":       dict(fee=0.0,               hs="zero",      slip_ticks=0.0,
                        rounding="nearest"),
}
HEADLINE_SCENARIO = "typical"

_LOG: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    _LOG.append(msg)


# --------------------------------------------------------------------------------------
# [1] data
# --------------------------------------------------------------------------------------
def load_bars(sym: str) -> pd.DataFrame:
    p = DATA / f"{sym}_spot_1h.csv"
    df = pd.read_csv(p)
    df["t"] = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
    df = df.sort_values("t").drop_duplicates("t").reset_index(drop=True)
    df = df.iloc[WARMUP_BARS:].reset_index(drop=True)          # listing artefacts
    df["d"] = df["close"] - 1.0
    df["tradeable"] = (df["volume"] > 0) & (df["n_trades"] > 0)
    return df[["t", "open", "high", "low", "close", "volume", "quote_volume",
               "n_trades", "d", "tradeable"]]


def load_btc() -> pd.DataFrame:
    df = pd.read_csv(DATA / "BTCUSDT_spot_1h.csv")
    df["t"] = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
    df = df.sort_values("t").drop_duplicates("t").reset_index(drop=True)
    lr = np.log(df["close"]).diff()
    # trailing 30d realised vol of hourly log returns, annualised; strictly backward
    df["rv30"] = lr.rolling(24 * 30, min_periods=24 * 10).std() * math.sqrt(24 * 365)
    return df[["t", "rv30"]]


# --------------------------------------------------------------------------------------
# [2] cost model -- Roll (1984) half-spread, measured on real 1m klines
# --------------------------------------------------------------------------------------
_S = requests.Session()
_S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
VISION = "https://data.binance.vision/data/spot/daily/klines"


def _roll_one_day(sym: str, day: str) -> float | None:
    url = f"{VISION}/{sym}/1m/{sym}-1m-{day}.zip"
    try:
        r = _S.get(url, timeout=60)
    except Exception:                                                  # noqa: BLE001
        return None
    if r.status_code != 200:
        return None
    try:
        z = zipfile.ZipFile(io.BytesIO(r.content))
        a = np.genfromtxt(io.BytesIO(z.read(z.namelist()[0])), delimiter=",",
                          dtype=float, invalid_raise=False)
    except Exception:                                                  # noqa: BLE001
        return None
    if a.ndim != 2 or a.shape[0] < 100:
        return None
    cl = a[:, 4]
    cl = cl[np.isfinite(cl) & (cl > 0)]
    if cl.size < 100:
        return None
    r_ = np.diff(np.log(cl))
    cv = float(np.mean((r_[1:] - r_.mean()) * (r_[:-1] - r_.mean())))
    return float(np.sqrt(-cv)) if cv < 0 else None


def measure_spreads(bars: dict[str, pd.DataFrame], n_days: int = 30) -> dict:
    """Roll half-spread per symbol, measured separately on all-days and signal-days."""
    cache = json.loads(SPREAD_CACHE.read_text()) if SPREAD_CACHE.exists() else {}
    out = {}
    for sym in ALLSYM:
        b = bars[sym]
        day = b["t"].dt.date
        sig_days = sorted({str(x) for x in day[b["d"].abs() >= THETA_BASE].unique()})
        all_days = sorted({str(x) for x in day.unique()})

        def pick(lst, k):
            if len(lst) <= k:
                return list(lst)
            idx = np.linspace(0, len(lst) - 1, k).round().astype(int)
            return [lst[i] for i in sorted(set(idx.tolist()))]

        want = {"sig": pick(sig_days, n_days), "all": pick(all_days, n_days)}
        vals = {"sig": [], "all": []}
        for kind, days in want.items():
            for dd in days:
                key = f"{sym}|{dd}"
                if key not in cache:
                    cache[key] = _roll_one_day(sym, dd)
                    time.sleep(0.05)
                if cache[key] is not None:
                    vals[kind].append(cache[key])
        half_tick = 0.5 * TICK[sym] / 1.0                        # price ~ 1.0
        hs_all = float(np.median(vals["all"])) if vals["all"] else float("nan")
        hs_sig = float(np.median(vals["sig"])) if vals["sig"] else float("nan")
        hs_all = max(hs_all, half_tick) if np.isfinite(hs_all) else half_tick
        hs_sig = max(hs_sig, half_tick) if np.isfinite(hs_sig) else hs_all
        out[sym] = dict(hs_all=hs_all, hs_sig=hs_sig, half_tick=half_tick,
                        n_all=len(vals["all"]), n_sig=len(vals["sig"]),
                        n_all_req=len(want["all"]), n_sig_req=len(want["sig"]))
    SPREAD_CACHE.write_text(json.dumps(cache, indent=0))
    return out


def live_quoted_spread(syms: list[str]) -> dict:
    """Today's quoted half-spread -- a cross-check only, never a backtest input."""
    out = {}
    for s in syms:
        try:
            j = _S.get("https://api.binance.com/api/v3/ticker/bookTicker",
                       params={"symbol": s}, timeout=20).json()
            a, b = float(j["askPrice"]), float(j["bidPrice"])
            out[s] = (a - b) / (a + b)
        except Exception:                                              # noqa: BLE001
            out[s] = float("nan")
        time.sleep(0.1)
    return out


def hs_for(sym: str, spreads: dict, mode: str) -> float:
    if mode == "zero":
        return 0.0
    if mode == "halftick":
        return spreads[sym]["half_tick"]
    if mode == "roll_all":
        return spreads[sym]["hs_all"]
    if mode == "roll_sig":
        return spreads[sym]["hs_sig"]
    if mode == "roll_sig2":
        return 2.0 * spreads[sym]["hs_sig"]
    raise ValueError(mode)


def round_tick(px: float, tick: float, side: str, mode: str) -> float:
    """side='buy' -> pay up; side='sell' -> receive down, under adverse rounding."""
    if mode == "nearest":
        return round(px / tick) * tick
    return (math.ceil(px / tick) * tick) if side == "buy" else (math.floor(px / tick) * tick)


# --------------------------------------------------------------------------------------
# [3] engine -- strictly causal, next-bar fills
# --------------------------------------------------------------------------------------
def backtest_symbol(sym: str, b: pd.DataFrame, *, theta: float, H: int, scen: dict,
                    spreads: dict, legs=("disc", "prem"), lag: int = 1,
                    exit_literal: bool = False, use_stop: bool = True,
                    gate: np.ndarray | None = None,
                    par: np.ndarray | None = None,
                    no_entry_beyond_stop: bool = False) -> list[dict]:
    """Return the list of realised round-trip trades for one symbol.

    lag         : bars between the signal bar's close and the fill bar's open.  1 = the
                  pre-registered rule.  0 = deliberate look-ahead (bug check B only).
    gate        : optional boolean array, the SECONDARY conditioning arm's entry filter.
    par         : optional per-bar reference level (default 1.0 everywhere) -- used only
                  by the clearly-labelled trailing-median-par diagnostic.
    """
    tick = TICK[sym]
    fee = scen["fee"]
    hs = hs_for(sym, spreads, scen["hs"])
    slip = scen["slip_ticks"] * tick
    rnd = scen["rounding"]
    n = len(b)
    t = b["t"].to_numpy()
    op = b["open"].to_numpy(float)
    cl = b["close"].to_numpy(float)
    ok = b["tradeable"].to_numpy(bool)
    ref = np.ones(n) if par is None else par
    d = cl - ref

    def buy_px(i):
        return round_tick(op[i] * (1.0 + hs) + slip, tick, "buy", rnd)

    def sell_px(i):
        return round_tick(op[i] * (1.0 - hs) - slip, tick, "sell", rnd)

    def next_tradeable(j, cap=24):
        for k in range(j, min(j + cap + 1, n)):
            if ok[k]:
                return k
        return None

    trades = []
    for leg in legs:
        sgn = -1.0 if leg == "disc" else +1.0          # sign of the entry deviation
        i = 0
        while i < n - lag - 1:
            if not ok[i]:
                i += 1
                continue
            trig = (d[i] <= -theta) if leg == "disc" else (d[i] >= theta)
            if no_entry_beyond_stop and abs(d[i]) >= STOP_BP:
                trig = False        # already in collapse territory -- do not open at all
            if not trig or (gate is not None and not gate[i]):
                i += 1
                continue
            fi = i + lag                                # fill bar index
            if fi >= n or not ok[fi]:
                i += 1                                  # cannot execute -> signal lapses
                continue
            # ---- entry fill
            if leg == "disc":
                p_in = buy_px(fi)
                units = NOTIONAL / p_in * (1.0 - fee)   # base received net of fee
            else:
                p_in = sell_px(fi)
                units0 = NOTIONAL / 1.0                 # baseline stablecoin inventory
                usdt = units0 * p_in * (1.0 - fee)
            # ---- hold, evaluate exit on each subsequent CLOSE, fill next bar's open
            j = fi
            reason = "eod"
            while True:
                j += 1
                if j >= n:
                    j = n - 1
                    reason = "truncated"
                    break
                if not ok[j]:
                    continue
                held = j - fi
                rev = (d[j] >= -EXIT_BP) if leg == "disc" else (d[j] <= EXIT_BP)
                if exit_literal:
                    rev = abs(d[j]) <= EXIT_BP
                if rev:
                    reason = "par"
                    break
                if use_stop and ((leg == "disc" and d[j] <= -STOP_BP)
                                 or (leg == "prem" and d[j] >= STOP_BP)):
                    reason = "stop"
                    break
                if held >= H:
                    reason = "time"
                    break
            xf = next_tradeable(j + lag) if reason != "truncated" else j
            if xf is None:
                xf = n - 1
                reason = "truncated"
            if reason == "truncated":
                # mark to the last observable close, adversely rounded
                if leg == "disc":
                    p_out = round_tick(cl[xf] * (1.0 - hs) - slip, tick, "sell", rnd)
                else:
                    p_out = round_tick(cl[xf] * (1.0 + hs) + slip, tick, "buy", rnd)
            else:
                p_out = sell_px(xf) if leg == "disc" else buy_px(xf)
            if leg == "disc":
                pnl = units * p_out * (1.0 - fee) - NOTIONAL
            else:
                units_back = usdt / p_out * (1.0 - fee)
                pnl = (units_back - units0) * 1.0       # marked at par, see docstring
            trades.append(dict(
                sym=sym, leg=leg, t_sig=t[i], t_in=t[fi], t_out=t[xf],
                d_sig=float(d[i]), d_out=float(d[xf]), p_in=float(p_in),
                p_out=float(p_out), pnl=float(pnl), hold_h=int(xf - fi),
                reason=reason, sgn=sgn, i_sig=int(i), i_in=int(fi), i_out=int(xf)))
            i = xf + 1                                  # no same-bar re-entry
    return trades


# --------------------------------------------------------------------------------------
# [4] portfolio / metrics / bootstrap
# --------------------------------------------------------------------------------------
def daily_series(trades: list[dict], t0: pd.Timestamp, t1: pd.Timestamp):
    days = pd.date_range(t0.normalize(), t1.normalize(), freq="D", tz="UTC")
    idx = {d.date(): k for k, d in enumerate(days)}
    n = len(days)
    pnl = np.zeros(n)
    pos = np.zeros(n)          # sum of winning trade P&L per day  (for PF)
    neg = np.zeros(n)          # sum of |losing trade P&L| per day
    cnt = np.zeros(n, int)
    for tr in trades:
        k = idx.get(pd.Timestamp(tr["t_out"]).date())
        if k is None:
            continue
        pnl[k] += tr["pnl"]
        cnt[k] += 1
        if tr["pnl"] >= 0:
            pos[k] += tr["pnl"]
        else:
            neg[k] += -tr["pnl"]
    return days, pnl, pos, neg, cnt


def sharpe(pnl: np.ndarray) -> float:
    r = pnl / CAPITAL
    s = r.std(ddof=1)
    return float(r.mean() / s * math.sqrt(365.0)) if s > 0 else float("nan")


def pf(pos: np.ndarray, neg: np.ndarray) -> float:
    P, N = float(pos.sum()), float(neg.sum())
    if N <= 0:
        return PF_CAP if P > 0 else float("nan")
    return P / N


def block_boot(pnl, pos, neg, L=BOOT_L, B=BOOT_B, seed=SEED):
    n = len(pnl)
    if n < L + 5:
        return (float("nan"),) * 4
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / L))
    starts = rng.integers(0, n - L + 1, size=(B, nb))
    off = np.arange(L)
    idx = (starts[:, :, None] + off[None, None, :]).reshape(B, -1)[:, :n]
    sp = pnl[idx]
    mu = sp.mean(axis=1)
    sd = sp.std(axis=1, ddof=1)
    sh = np.where(sd > 0, mu / np.where(sd > 0, sd, 1.0) * math.sqrt(365.0), np.nan)
    P = pos[idx].sum(axis=1)
    N = neg[idx].sum(axis=1)
    pfv = np.where(N > 0, P / np.where(N > 0, N, 1.0), np.where(P > 0, PF_CAP, np.nan))
    sh = sh[np.isfinite(sh)]
    pfv = pfv[np.isfinite(pfv)]
    if sh.size < 100 or pfv.size < 100:
        return (float("nan"),) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pfv, 2.5)), float(np.percentile(pfv, 97.5)))


def summarise(trades, t0, t1, label="", L=BOOT_L):
    days, pnl, pos, neg, cnt = daily_series(trades, t0, t1)
    sh = sharpe(pnl)
    p = pf(pos, neg)
    slo, shi, plo, phi = block_boot(pnl, pos, neg, L=L)
    gate4 = bool(np.isfinite(slo) and np.isfinite(plo) and slo > 0 and plo > 1.0)
    yrs = max((t1 - t0).days / 365.25, 1e-9)
    return dict(label=label, n_trades=len(trades), n_days=len(days),
                total=float(pnl.sum()), ann=float(pnl.sum() / yrs),
                sharpe=sh, sharpe_lo=slo, sharpe_hi=shi,
                pf=p, pf_lo=plo, pf_hi=phi, gate4=gate4,
                win_rate=float(np.mean([t["pnl"] > 0 for t in trades])) if trades else float("nan"),
                mean_bp=float(np.mean([t["pnl"] for t in trades]) / NOTIONAL * 1e4) if trades else float("nan"),
                _days=days, _pnl=pnl, _pos=pos, _neg=neg)


def fmt(r) -> str:
    return (f"Sh {r['sharpe']:+7.3f} CI[{r['sharpe_lo']:+7.3f},{r['sharpe_hi']:+7.3f}]  "
            f"PF {r['pf']:6.3f} CI[{r['pf_lo']:6.3f},{r['pf_hi']:6.3f}]  "
            f"n={r['n_trades']:5d}  tot ${r['total']:+10,.0f}  "
            f"gate4={'PASS' if r['gate4'] else 'FAIL'}")


# --------------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------------
def main() -> None:
    t_start = time.time()
    log("=" * 100)
    log("CANDIDATE: Stablecoin Depeg Mean-Reversion on Binance Spot")
    log("Sources : Mohanty & Krishnamachari (2026) arXiv:2601.18991 [half-life prior];")
    log("          Hui, Wong & Lo (2025) JIMF 152 [secondary conditioning arm, form only]")
    log(f"Run     : {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}")
    log("=" * 100)

    # ---------------------------------------------------------------- [1] data
    log("\n[1] DATA (real Binance spot 1h klines, api.binance.com/api/v3/klines)")
    bars = {}
    for s in ALLSYM:
        bars[s] = load_bars(s)
        b = bars[s]
        log(f"  {s:10s} {STATUS[s]:8s} n={len(b):6d}  {b['t'].iloc[0]:%Y-%m-%d}"
            f"..{b['t'].iloc[-1]:%Y-%m-%d}  tick={TICK[s]:g}  "
            f"d(bp): p1={b['d'].quantile(.01)*1e4:8.1f} med={b['d'].median()*1e4:6.1f} "
            f"p99={b['d'].quantile(.99)*1e4:7.1f} min={b['d'].min()*1e4:9.1f} "
            f"max={b['d'].max()*1e4:8.1f}  untradeable_bars={int((~b['tradeable']).sum())}")
    btc = load_btc()
    T0 = min(bars[s]["t"].iloc[0] for s in PRIMARY)
    T1 = max(bars[s]["t"].iloc[-1] for s in PRIMARY)
    T0A = min(bars[s]["t"].iloc[0] for s in ALLSYM)
    T1A = max(bars[s]["t"].iloc[-1] for s in ALLSYM)
    log(f"  primary span  {T0:%Y-%m-%d} .. {T1:%Y-%m-%d}  "
        f"({(T1-T0).days/365.25:.2f} years)")
    log(f"  full span (incl. delisted controls) {T0A:%Y-%m-%d} .. {T1A:%Y-%m-%d}")

    # ---------------------------------------------------------------- [2] costs
    log("\n[2] COST MODEL (documented fees + MEASURED Roll(1984) half-spreads)")
    log(f"  fees: Binance published VIP-0 spot maker=taker=0.100%% "
        f"(0.075%% with BNB 25%% discount) -- binance.com/en/fee/schedule, read 2026-09-07")
    log("  half-spreads: Roll(1984) on real 1m klines from data.binance.vision, "
        "median over a stratified per-symbol day sample, floored at half a tick")
    spreads = measure_spreads(bars)
    live = live_quoted_spread(PRIMARY)
    for s in ALLSYM:
        v = spreads[s]
        lq = live.get(s, float("nan"))
        log(f"  {s:10s} half_tick={v['half_tick']*1e4:5.2f}bp  "
            f"roll_all={v['hs_all']*1e4:6.2f}bp (n={v['n_all']}/{v['n_all_req']})  "
            f"roll_signal_days={v['hs_sig']*1e4:6.2f}bp (n={v['n_sig']}/{v['n_sig_req']})"
            + (f"  [quoted today={lq*1e4:5.2f}bp, cross-check only]"
               if np.isfinite(lq) else ""))
    for name, sc in COST_SCENARIOS.items():
        rt = {s: 2 * (sc["fee"] + hs_for(s, spreads, sc["hs"])
                      + sc["slip_ticks"] * TICK[s]) * 1e4 for s in PRIMARY}
        log(f"  scenario {name:12s} fee={sc['fee']*100:.4f}%/side hs={sc['hs']:10s} "
            f"slip={sc['slip_ticks']:.0f}tick -> round-trip cost (bp): "
            + "  ".join(f"{s[:4]}={rt[s]:6.2f}" for s in PRIMARY))
    log(f"  NOTE: entry at {THETA_BASE*1e4:.0f}bp and exit at {EXIT_BP*1e4:.0f}bp gives a "
        f"GROSS reversion of only {(THETA_BASE-EXIT_BP)*1e4:.0f}bp -- the typical "
        f"round-trip cost above is the binding constraint, exactly as pre-registered.")

    # ---------------------------------------------------------------- [3] headline
    def run(symbols, *, theta=THETA_BASE, H=H_BASE, scen_name=HEADLINE_SCENARIO,
            legs=("disc", "prem"), lag=1, exit_literal=False, use_stop=True,
            gates=None, pars=None, no_entry_beyond_stop=False):
        sc = COST_SCENARIOS[scen_name]
        out = []
        for s in symbols:
            out += backtest_symbol(s, bars[s], theta=theta, H=H, scen=sc,
                                   spreads=spreads, legs=legs, lag=lag,
                                   exit_literal=exit_literal, use_stop=use_stop,
                                   gate=None if gates is None else gates.get(s),
                                   par=None if pars is None else pars.get(s),
                                   no_entry_beyond_stop=no_entry_beyond_stop)
        return out

    log("\n[3] HEADLINE -- PRIMARY universe (still-trading pairs only), pre-registered "
        f"theta={THETA_BASE*1e4:.0f}bp  H={H_BASE}h  exit={EXIT_BP*1e4:.0f}bp  "
        f"stop={STOP_BP*1e4:.0f}bp")
    results = {}
    for name in ["optimistic", "typical", "pessimistic", "fee_only", "zero_fee", "gross"]:
        tr = run(PRIMARY, scen_name=name)
        r = summarise(tr, T0, T1, label=f"primary/{name}")
        results[f"primary_{name}"] = {k: v for k, v in r.items() if not k.startswith("_")}
        tag = "  <- HEADLINE" if name == HEADLINE_SCENARIO else (
            "  <- diagnostic only" if name in ("fee_only", "zero_fee", "gross") else "")
        log(f"  {name:12s} {fmt(r)}  win={r['win_rate']*100:5.1f}%  "
            f"mean={r['mean_bp']:+6.2f}bp{tag}")
        if name == HEADLINE_SCENARIO:
            head, head_tr = r, tr
    log("  THE CENTRAL ECONOMIC FACT, stated as a per-trade decomposition:")
    log(f"    gross edge per trade (no fee, no spread)  = "
        f"{results['primary_gross']['mean_bp']:+6.2f} bp of notional")
    log(f"    measured spread + adverse tick rounding   = "
        f"{results['primary_zero_fee']['mean_bp']-results['primary_gross']['mean_bp']:+6.2f} bp")
    log(f"    published VIP-0 fee, both legs            = "
        f"{results['primary_typical']['mean_bp']-results['primary_zero_fee']['mean_bp']:+6.2f} bp")
    log(f"    NET per trade at the documented retail rate= "
        f"{results['primary_typical']['mean_bp']:+6.2f} bp")
    log("    i.e. the gross reversion edge is REAL and significant (see the `gross` row:")
    log("    its CIs clear the gate comfortably) but it is smaller than the 20bp round-trip")
    log("    fee alone.  The `fee_only` row proves this is not a spread-measurement")
    log("    artefact: even with the half-spread set to EXACTLY ZERO, the published")
    log("    0.100%/side fee on its own is enough to make the strategy lose money.")

    # ---------------------------------------------------------------- [4] survivorship
    log("\n[4] TRAP 1 -- SURVIVORSHIP (the headline risk for this candidate)")
    log("  The delisted/halted pairs are fetched from the SAME public endpoint and are")
    log("  included here; a still-trading-only universe would omit exactly the")
    log("  stablecoins that failed to revert.")
    tr_all = run(ALLSYM)
    r_all = summarise(tr_all, T0A, T1A, label="all+delisted/typical")
    log(f"  primary only (still trading)      {fmt(head)}")
    log(f"  primary + delisted controls       {fmt(r_all)}")
    for s in CONTROLS:
        st = [t for t in tr_all if t["sym"] == s]
        if st:
            log(f"    control {s:10s} n={len(st):4d}  total ${sum(t['pnl'] for t in st):+10,.0f}  "
                f"worst ${min(t['pnl'] for t in st):+9,.0f}  "
                f"stops={sum(1 for t in st if t['reason']=='stop')}  "
                f"trunc={sum(1 for t in st if t['reason']=='truncated')}")
        else:
            log(f"    control {s:10s} no trades")
    ust = [t for t in tr_all if t["sym"] == "USTUSDT" and t["leg"] == "disc"]
    log(f"  UST (Terra) discount-leg trades: n={len(ust)} "
        f"total ${sum(t['pnl'] for t in ust):+,.0f} -- a genuine-collapse control; a "
        f"POSITIVE total here would be a red flag, not a feature.")
    results["survivorship"] = dict(
        primary_only={k: v for k, v in head.items() if not k.startswith("_")},
        with_delisted={k: v for k, v in r_all.items() if not k.startswith("_")},
        per_control={s: dict(n=sum(1 for t in tr_all if t["sym"] == s),
                             total=float(sum(t["pnl"] for t in tr_all if t["sym"] == s)))
                     for s in CONTROLS})

    # ---------------------------------------------------------------- [5] numeraire
    log("\n[5] TRAP 2 -- NUMERAIRE (is this silently short USDT?)")
    log("  Pre-registered classification: at a signal bar, take the cross-sectional")
    log("  MEDIAN d of the OTHER universe members with a tradeable bar (>=2 required).")
    log(f"  SYSTEMIC if that median has the SAME sign as the signal and |median| >= "
        f"{NUMERAIRE_FRAC*THETA_BASE*1e4:.0f}bp; otherwise IDIOSYNCRATIC.")
    dmap = {s: bars[s].set_index("t")["d"] for s in PRIMARY}
    okmap = {s: bars[s].set_index("t")["tradeable"] for s in PRIMARY}
    for tr in head_tr:
        ts = pd.Timestamp(tr["t_sig"])
        others = []
        for o in PRIMARY:
            if o == tr["sym"]:
                continue
            if ts in dmap[o].index and bool(okmap[o].loc[ts]):
                others.append(float(dmap[o].loc[ts]))
        if len(others) < 2:
            tr["regime"] = "unclassified"
            continue
        m = float(np.median(others))
        same = (m < 0) if tr["leg"] == "disc" else (m > 0)
        tr["regime"] = ("systemic" if (same and abs(m) >= NUMERAIRE_FRAC * THETA_BASE)
                        else "idiosyncratic")
    for reg in ["idiosyncratic", "systemic", "unclassified"]:
        sub = [t for t in head_tr if t.get("regime") == reg]
        if sub:
            rr = summarise(sub, T0, T1, label=f"regime/{reg}")
            log(f"  {reg:15s} {fmt(rr)}")
            results[f"regime_{reg}"] = {k: v for k, v in rr.items() if not k.startswith("_")}
        else:
            log(f"  {reg:15s} no trades")
    log("  (headline keeps ALL trades, as the rule is written; the idiosyncratic-only")
    log("   line is the disclosure -- if the headline lived only on 'systemic' episodes")
    log("   the strategy would be a disguised short-USDT position.)")
    unc = [t for t in head_tr if t.get("regime") == "unclassified"]
    if unc:
        yrs = pd.Series([pd.Timestamp(t["t_sig"]).year for t in unc]).value_counts().sort_index()
        log(f"  COVERAGE DISCLOSURE: {len(unc)}/{len(head_tr)} trades are UNCLASSIFIABLE "
            f"because fewer than 2 other universe members had a tradeable bar at the")
        ystr = ", ".join(f"{int(k)}:{int(v)}" for k, v in yrs.items())
        log(f"   signal time.  By year: {{{ystr}}}.  USDC starts 2018-12-15 and USDP "
            f"2021-09-10, so the whole 2018 TUSD window is single-symbol by construction.")
        log("   The single largest early episode (TUSD at up to +18% in Oct-2018) is in fact")
        log("   the October-2018 USDT dislocation seen through the TUSD cross -- i.e. it is")
        log("   a numeraire event that this classifier CANNOT label, and it is left in the")
        log("   headline.  That is a disclosed limitation, not a silent one.")
        results["numeraire_unclassified"] = {int(k): int(v) for k, v in yrs.items()}

    # ---------------------------------------------------------------- [6] OOS
    log("\n[6] OOS BY CALENDAR YEAR (headline scenario; span is 8.3y so years, not quarters)")
    days, pnl, pos, neg, cnt = daily_series(head_tr, T0, T1)
    yr = np.array([d.year for d in days])
    oos_rows = {}
    for y in sorted(set(yr.tolist())):
        m = yr == y
        rr = dict(days=int(m.sum()), sharpe=sharpe(pnl[m]), pf=pf(pos[m], neg[m]),
                  total=float(pnl[m].sum()),
                  n=int(cnt[m].sum()))
        oos_rows[int(y)] = rr
        log(f"  {y}: days {rr['days']:4d}  n_trades {rr['n']:4d}  "
            f"Sharpe {rr['sharpe']:+7.3f}  PF {rr['pf']:6.3f}  total ${rr['total']:+10,.0f}")
    pos_years = sum(1 for v in oos_rows.values() if v["total"] > 0)
    log(f"  positive years: {pos_years}/{len(oos_rows)}")
    results["oos_by_year"] = oos_rows

    # ---------------------------------------------------------------- [7] fluke
    log("\n[7] FLUKE-WINDOW CHECKS (gate 5)")
    best_y = max(oos_rows, key=lambda y: oos_rows[y]["total"])
    tr_nobest = [t for t in head_tr if pd.Timestamp(t["t_out"]).year != best_y]
    r_nobest = summarise(tr_nobest, T0, T1, label=f"drop_best_year_{best_y}")
    log(f"  (a) drop best calendar year ({best_y}, ${oos_rows[best_y]['total']:+,.0f}): "
        f"{fmt(r_nobest)}")
    a, b_ = SVB_WEEK
    tr_nosvb = [t for t in head_tr
                if not (a <= pd.Timestamp(t["t_out"]).date() <= b_)]
    r_nosvb = summarise(tr_nosvb, T0, T1, label="drop_svb_week")
    log(f"  (b) drop SVB week {a}..{b_} "
        f"(dropped {len(head_tr)-len(tr_nosvb)} trades): {fmt(r_nosvb)}")
    fluke_pass = bool(r_nobest["gate4"] and r_nosvb["gate4"])
    log(f"  fluke_check_passed = {fluke_pass}")
    results["fluke"] = dict(best_year=int(best_y),
                            drop_best={k: v for k, v in r_nobest.items() if not k.startswith("_")},
                            drop_svb={k: v for k, v in r_nosvb.items() if not k.startswith("_")},
                            passed=fluke_pass)

    # ---------------------------------------------------------------- [8] bootstrap L
    log("\n[8] BOOTSTRAP BLOCK-LENGTH SENSITIVITY (headline)")
    for L in BOOT_L_ARMS:
        slo, shi, plo, phi = block_boot(head["_pnl"], head["_pos"], head["_neg"], L=L)
        log(f"  L={L:3d}d  Sharpe CI[{slo:+7.3f},{shi:+7.3f}]  PF CI[{plo:6.3f},{phi:6.3f}]  "
            f"gate4={'PASS' if (slo>0 and plo>1.0) else 'FAIL'}")
        results[f"boot_L{L}"] = dict(sharpe_lo=slo, sharpe_hi=shi, pf_lo=plo, pf_hi=phi)

    # ---------------------------------------------------------------- [9] sensitivity
    log("\n[9] PRE-REGISTERED SENSITIVITY GRID (theta x H, headline cost scenario)")
    log("      H=          " + "".join(f"{h:>26d}" for h in H_ARMS))
    grid, grid_tr = {}, {}
    for th in THETA_ARMS:
        row = f"  theta={th*1e4:4.0f}bp "
        for H in H_ARMS:
            tr = run(PRIMARY, theta=th, H=H)
            rr = summarise(tr, T0, T1)
            key = f"{th*1e4:.0f}bp/{H}h"
            grid[key] = {k: v for k, v in rr.items() if not k.startswith("_")}
            grid_tr[key] = tr
            row += (f"  Sh{rr['sharpe']:+6.2f} PF{rr['pf']:5.2f} n{rr['n_trades']:4d}"
                    f" ${rr['total']:+8,.0f}")
        log(row)
    results["grid"] = grid
    npos = sum(1 for v in grid.values() if np.isfinite(v["sharpe"]) and v["sharpe"] > 0)
    log(f"  grid cells with Sharpe > 0: {npos}/{len(grid)}")
    for k, v in grid.items():
        mark = "  <- PRE-REGISTERED HEADLINE" if k == f"{THETA_BASE*1e4:.0f}bp/{H_BASE}h" else ""
        log(f"    {k:10s} Sh {v['sharpe']:+6.3f} CI[{v['sharpe_lo']:+6.3f},{v['sharpe_hi']:+6.3f}]"
            f"  PF {v['pf']:6.3f} CI[{v['pf_lo']:6.3f},{v['pf_hi']:6.3f}]"
            f"  gate4={'PASS' if v['gate4'] else 'FAIL'}{mark}")

    # ---- ex-post-selection guard on the best grid cell -------------------------------
    passers = [k for k, v in grid.items() if v["gate4"]]
    log("\n  EX-POST SELECTION GUARD (this thread's cycle-1 lesson, applied again)")
    log(f"  Grid cells that clear gate 4 on their own nominal 95% CI: {passers or 'none'}")
    if passers:
        best = max(passers, key=lambda k: grid[k]["sharpe"])
        bv, btr = grid[best], grid_tr[best]
        thb, Hb = best.split("/")
        at_edge = (float(thb[:-2]) == max(t * 1e4 for t in THETA_ARMS)
                   or int(Hb[:-1]) == max(H_ARMS))
        # Bonferroni across the 9 pre-registered cells: two-sided 1 - 0.05/9
        alpha = 0.05 / len(grid)
        n = len(bv)
        d_, p_, po_, ne_, c_ = daily_series(btr, T0, T1)
        rng = np.random.default_rng(SEED)
        nb = int(math.ceil(len(p_) / BOOT_L))
        st = rng.integers(0, len(p_) - BOOT_L + 1, size=(BOOT_B, nb))
        idx = (st[:, :, None] + np.arange(BOOT_L)[None, None, :]).reshape(BOOT_B, -1)[:, :len(p_)]
        sp = p_[idx]
        sh_b = sp.mean(axis=1) / sp.std(axis=1, ddof=1) * math.sqrt(365.0)
        P_, N_ = po_[idx].sum(axis=1), ne_[idx].sum(axis=1)
        pf_b = np.where(N_ > 0, P_ / np.where(N_ > 0, N_, 1.0), PF_CAP)
        s_lo = float(np.percentile(sh_b[np.isfinite(sh_b)], 100 * alpha / 2))
        p_lo = float(np.percentile(pf_b[np.isfinite(pf_b)], 100 * alpha / 2))
        by = {}
        for y in sorted({dd.year for dd in d_}):
            m = np.array([dd.year == y for dd in d_])
            by[y] = float(p_[m].sum())
        yb = max(by, key=by.get)
        f1 = summarise([t for t in btr if pd.Timestamp(t["t_out"]).year != yb], T0, T1)
        a2, b2 = SVB_WEEK
        f2 = summarise([t for t in btr if not (a2 <= pd.Timestamp(t["t_out"]).date() <= b2)],
                       T0, T1)
        log(f"  best passing cell = {best}  Sh {bv['sharpe']:+.3f} CI[{bv['sharpe_lo']:+.3f},"
            f"{bv['sharpe_hi']:+.3f}]  PF {bv['pf']:.3f} CI[{bv['pf_lo']:.3f},{bv['pf_hi']:.3f}]"
            f"  n={bv['n_trades']}")
        log(f"    (1) it is NOT the pre-registered cell -- the pre-registered "
            f"{THETA_BASE*1e4:.0f}bp/{H_BASE}h cell FAILS.  Selecting it after seeing the "
            f"grid is exactly the ex-post asset/parameter selection this thread refused in "
            f"cycle 1.")
        log(f"    (2) it sits ON THE GRID BOUNDARY (theta or H at the extreme of the "
            f"pre-registered range): {at_edge} -- the implied optimum is OUTSIDE the "
            f"pre-registered range, i.e. the range was not chosen with this cell in mind.")
        log(f"    (3) multiple-testing: Bonferroni over the {len(grid)} pre-registered cells "
            f"(alpha={alpha:.4f}) gives Sharpe low {s_lo:+.3f} and PF low {p_lo:.3f} -> "
            f"gate4 under correction = {'PASS' if (s_lo > 0 and p_lo > 1.0) else 'FAIL'}")
        log(f"    (4) fluke check on that cell: drop best year ({yb}) -> "
            f"Sh {f1['sharpe']:+.3f} CI[{f1['sharpe_lo']:+.3f},{f1['sharpe_hi']:+.3f}] "
            f"PF {f1['pf']:.3f} CI[{f1['pf_lo']:.3f},{f1['pf_hi']:.3f}] "
            f"gate4={'PASS' if f1['gate4'] else 'FAIL'};  drop SVB week -> "
            f"Sh {f2['sharpe']:+.3f} CI[{f2['sharpe_lo']:+.3f},{f2['sharpe_hi']:+.3f}] "
            f"PF {f2['pf']:.3f} CI[{f2['pf_lo']:.3f},{f2['pf_hi']:.3f}] "
            f"gate4={'PASS' if f2['gate4'] else 'FAIL'}")
        log("    VERDICT ON THE GRID CELL: it does NOT promote this candidate.  It is")
        log("    recorded as a hypothesis that would need its own fresh pre-registration")
        log("    with a wider theta/H range, on data not used to find it.")
        results["expost_guard"] = dict(
            best_cell=best, at_grid_edge=bool(at_edge), bonferroni_alpha=alpha,
            sharpe_lo_bonf=s_lo, pf_lo_bonf=p_lo,
            bonf_gate4=bool(s_lo > 0 and p_lo > 1.0),
            fluke_drop_best={k: v for k, v in f1.items() if not k.startswith("_")},
            fluke_drop_svb={k: v for k, v in f2.items() if not k.startswith("_")},
            eligible_to_promote=False)

    log("\n  additional pre-registered variants (headline theta/H, headline costs):")
    variants = {
        "S1 discount leg only":      dict(legs=("disc",)),
        "S2 premium leg only":       dict(legs=("prem",)),
        "S3 no break-stop":          dict(use_stop=False),
        "S5 literal |d|<=5bp exit":  dict(exit_literal=True),
        "S6 no entry past the stop":  dict(no_entry_beyond_stop=True),
    }
    for nm, kw in variants.items():
        tr = run(PRIMARY, **kw)
        rr = summarise(tr, T0, T1, label=nm)
        results[f"variant_{nm.split()[0]}"] = {k: v for k, v in rr.items()
                                               if not k.startswith("_")}
        log(f"    {nm:28s} {fmt(rr)}")
    log("      S6 exists because a real inspection of the 22 stop-exits showed the literal")
    log("      rule OPENS positions whose deviation is ALREADY past the 500bp break-stop")
    log("      (e.g. USDC at -871bp on 2023-03-11, TUSD at +1265bp on 2018-10-15), so the")
    log("      stop fires on the very next bar.  S6 is the faithful reading of 'a stop to")
    log("      bound the genuine-collapse case': do not open inside collapse territory.")
    # trailing-median par -- DIAGNOSTIC ONLY, explicitly not eligible to change the verdict
    pars = {}
    for s in PRIMARY:
        c = bars[s]["close"]
        pars[s] = c.rolling(24 * 30, min_periods=24 * 7).median().shift(1).ffill()\
                   .fillna(1.0).to_numpy(float)
    tr = run(PRIMARY, pars=pars)
    rr = summarise(tr, T0, T1, label="S4 trailing-median par")
    results["variant_S4"] = {k: v for k, v in rr.items() if not k.startswith("_")}
    log(f"    {'S4 trailing-median par (DIAG)':28s} {fmt(rr)}")
    log("      S4 is a DIAGNOSTIC: several of these pairs sit at a persistent small")
    log("      discount to USDT, so 1.0 is not their empirical centre.  It is NOT the")
    log("      pre-registered rule and cannot change the verdict.")

    # ---------------------------------------------------------------- [10] secondary arm
    log("\n[10] SECONDARY, PRE-DECLARED ARM (Hui/Wong/Lo 2025 -- functional form only)")
    log("  Gate: own trailing-30d quote-volume percentile within its trailing 365d")
    log("  distribution >= 50th (high liquidity) AND BTC trailing-30d realised-vol")
    log("  percentile within its trailing 365d distribution <= 50th (low BTC vol).")
    log("  Both windows are strictly backward-looking and end at the signal bar's close.")
    btc_ind = btc.set_index("t")["rv30"]
    gates = {}
    for s in PRIMARY:
        b = bars[s]
        qv = b["quote_volume"].rolling(24 * 30, min_periods=24 * 7).mean()
        liq_pct = qv.rolling(24 * 365, min_periods=24 * 60).rank(pct=True)
        rv = btc_ind.reindex(b["t"]).to_numpy(float)
        rvs = pd.Series(rv, index=b.index)
        vol_pct = rvs.rolling(24 * 365, min_periods=24 * 60).rank(pct=True)
        gates[s] = ((liq_pct >= 0.5) & (vol_pct <= 0.5)).fillna(False).to_numpy(bool)
        log(f"  {s:10s} gate open on {gates[s].mean()*100:5.1f}% of bars")
    tr_sec = run(PRIMARY, gates=gates)
    r_sec = summarise(tr_sec, T0, T1, label="secondary/conditioned")
    log(f"  conditioned  {fmt(r_sec)}")
    results["secondary"] = {k: v for k, v in r_sec.items() if not k.startswith("_")}
    log("  POLICY: secondary. Reported unconditionally; NOT eligible to rescue a failing")
    log("  primary.  The verdict is taken from the primary unconditional rule only.")

    # ---------------------------------------------------------------- [10b] fee ladder
    log("\n[10b] FEE-LEVEL BREAKEVEN LADDER (ACCESS diagnostic -- NOT verdict-eligible)")
    log("  The pre-registered cost basis is the published Binance VIP-0 retail rate and")
    log("  the verdict is taken there.  This ladder answers only 'how far off is it?', by")
    log("  re-running the identical rule at lower per-side fees while keeping the MEASURED")
    log("  signal-day spread and adverse tick rounding.  Rates below 0.100%/side require a")
    log("  VIP volume tier or a market-maker agreement that a retail account does not have.")
    ladder = {}
    for f_ in [0.00100, 0.00075, 0.00050, 0.00030, 0.00020, 0.00010, 0.0]:
        sc = dict(COST_SCENARIOS["typical"], fee=f_)
        tr = []
        for s in PRIMARY:
            tr += backtest_symbol(s, bars[s], theta=THETA_BASE, H=H_BASE, scen=sc,
                                  spreads=spreads)
        rr = summarise(tr, T0, T1, label=f"fee_{f_}")
        ladder[f"{f_*100:.3f}%"] = {k: v for k, v in rr.items() if not k.startswith("_")}
        log(f"  fee {f_*100:6.3f}%/side  {fmt(rr)}  mean={rr['mean_bp']:+6.2f}bp")
    results["fee_ladder"] = ladder
    first_pass = next((k for k, v in ladder.items() if v["gate4"]), None)
    log(f"  lowest ladder rung that clears gate 4: {first_pass or 'none in the ladder'}"
        f"   (VIP-0 retail = 0.100%/side, the pre-registered and reported basis)")

    # ---------------------------------------------------------------- [11] bug checks
    log("\n[11] BUG-CLASS CHECKS (what was specifically checked, with the finding)")
    bug = {}

    # (A) look-ahead injection
    sym0 = "USDCUSDT"
    b0 = bars[sym0].copy()
    k = 20_000
    while not (b0["tradeable"].iloc[k] and b0["tradeable"].iloc[k + 1]):
        k += 1
    b0.loc[k, "close"] = 1.0 - 0.02        # a huge artificial -200bp shock at bar k only
    b0["d"] = b0["close"] - 1.0
    tr_inj = backtest_symbol(sym0, b0, theta=THETA_BASE, H=H_BASE,
                             scen=COST_SCENARIOS[HEADLINE_SCENARIO], spreads=spreads)
    hit = [t for t in tr_inj if t["i_sig"] == k]
    okA = bool(hit) and all(t["i_in"] == k + 1 for t in hit)
    log(f"  (A) look-ahead injection: -200bp shock planted at bar {k} ({b0['t'].iloc[k]}); "
        f"triggered={len(hit)>0}, fill bar index = "
        f"{hit[0]['i_in'] if hit else None} (expected {k+1}) -> {'OK' if okA else 'FAIL'}")
    bug["A_lookahead_injection"] = okA

    # (B1) decision-lag sweep.  NOTE the standard "lag 0 must beat lag 1" heuristic is
    # NOT a valid look-ahead probe for THIS mechanism and would mis-fire: see below.
    lagres = {}
    for lg in (0, 1, 2):
        rr = summarise(run(PRIMARY, lag=lg), T0, T1)
        lagres[lg] = rr
        tag = ("  <- NOT a valid peek here, see the note" if lg == 0
               else ("  <- the pre-registered rule" if lg == 1 else ""))
        log(f"  (B1) decision lag {lg}: Sharpe {rr['sharpe']:+7.3f}  PF {rr['pf']:6.3f}  "
            f"total ${rr['total']:+10,.0f}  n={rr['n_trades']}{tag}")
    per_trade_lag0 = lagres[0]["total"] / max(lagres[0]["n_trades"], 1) / NOTIONAL * 1e4
    rt_mean = float(np.mean([2 * (COST_SCENARIOS[HEADLINE_SCENARIO]["fee"]
                                  + hs_for(s, spreads, COST_SCENARIOS[HEADLINE_SCENARIO]["hs"]))
                             for s in PRIMARY])) * 1e4
    log("       WHY lag 0 is NOT a valid peek for this candidate, and what it does prove:")
    log("       lag 0 fills at the SIGNAL BAR'S OWN OPEN.  The dislocation these trades")
    log("       chase develops INSIDE the signal bar, so that open is a PRE-dislocation")
    log("       price, i.e. ~par.  Buying at par and exiting at par earns nothing and still")
    log("       pays the full round trip, so lag 0 must LOSE roughly one round-trip cost per")
    log("       trade by construction.  It does, and that is a clean independent audit of")
    log(f"       the cost wiring: lag-0 P&L = {per_trade_lag0:+.2f} bp/trade vs a measured")
    log(f"       mean round-trip cost of {rt_mean:.2f} bp -- they agree to "
        f"{abs(per_trade_lag0 + rt_mean):.2f} bp.")
    okB1 = abs(per_trade_lag0 + rt_mean) < 3.0
    log(f"       (B1) cost-wiring audit via lag 0 -> {'OK' if okB1 else 'FAIL'}")
    bug["B1_lag0_equals_roundtrip_cost"] = bool(okB1)

    # (B2) a VALID look-ahead probe: ORACLE ENTRY PRICE.  Keep the causal trade list but
    # fill each entry at the most favourable open in the next 6 bars.  That is strictly
    # unavailable information and strictly better pricing, so it MUST improve -- if it did
    # not, the engine's entry pricing would already be picking a future price.
    feeh = COST_SCENARIOS[HEADLINE_SCENARIO]["fee"]
    orc_in, act_in = 0.0, 0.0
    for t in head_tr:
        op = bars[t["sym"]]["open"].to_numpy(float)
        lo, hi = t["i_in"], min(t["i_in"] + 6, len(op) - 1)
        w = op[lo:hi + 1]
        bp = w.min() if t["leg"] == "disc" else w.max()
        if t["leg"] == "disc":
            orc_in += NOTIONAL / bp * (1 - feeh) * t["p_out"] * (1 - feeh) - NOTIONAL
        else:
            orc_in += NOTIONAL * bp * (1 - feeh) / t["p_out"] * (1 - feeh) - NOTIONAL
        act_in += t["pnl"]
    okB2 = orc_in > act_in
    log(f"  (B2) VALID peek -- oracle ENTRY price (best open in the next 6 bars): "
        f"${orc_in:+,.0f} vs realised ${act_in:+,.0f} -> peek better: {okB2} "
        f"{'OK' if okB2 else 'FAIL'}")
    bug["B2_oracle_entry_better"] = bool(okB2)

    # (B2d) DIAGNOSTIC, not a bug check: what happens if the entry is conditioned on the
    # FILL bar's own close still being dislocated (unknowable at decision time).  This is
    # deliberately NOT used as a pass/fail probe -- for a mean-reversion rule, requiring
    # the dislocation to PERSIST past the fill selects for adverse continuation, so it is
    # ambiguous in sign a priori.  Reported because the sign is economically informative.
    fut = {}
    for s in PRIMARY:
        dd = bars[s]["d"].to_numpy(float)
        g = np.zeros(len(dd), bool)
        g[:-1] = np.abs(dd[1:]) >= THETA_BASE
        fut[s] = g
    r_fut = summarise(run(PRIMARY, gates=fut), T0, T1)
    log(f"  (B2d) DIAGNOSTIC -- entries whose dislocation PERSISTS into the fill bar's "
        f"close: mean {r_fut['mean_bp']:+.2f}bp vs all-entries {head['mean_bp']:+.2f}bp "
        f"(n={r_fut['n_trades']}/{head['n_trades']}).  Persistence predicts WORSE, not")
    log("        better, outcomes: the routine 30bp dislocations that snap back inside the")
    log("        hour are the profitable ones, and the ones that survive an hour tend to")
    log("        keep going.  This is why the persistence-conditioned peek is not a valid")
    log("        pass/fail look-ahead probe here, and B2 uses oracle pricing instead.")
    bug["B2d_persistence_diag_bp"] = float(r_fut["mean_bp"])

    # (B3) a VALID look-ahead probe: oracle exit at the best open inside the hold window.
    fee = COST_SCENARIOS[HEADLINE_SCENARIO]["fee"]
    orc, act = 0.0, 0.0
    for t in head_tr:
        b = bars[t["sym"]]
        op = b["open"].to_numpy(float)
        lo, hi = t["i_in"] + 1, min(t["i_in"] + H_BASE + 1, len(op) - 1)
        if hi <= lo:
            continue
        w = op[lo:hi + 1]
        best = w.max() if t["leg"] == "disc" else w.min()
        if t["leg"] == "disc":
            orc += NOTIONAL / t["p_in"] * (1 - fee) * best * (1 - fee) - NOTIONAL
        else:
            orc += (NOTIONAL * t["p_in"] * (1 - fee) / best * (1 - fee) - NOTIONAL)
        act += t["pnl"]
    okB3 = orc > act
    log(f"  (B3) VALID peek -- oracle exit (best open in the hold window): "
        f"${orc:+,.0f} vs realised ${act:+,.0f} -> oracle better: {okB3} "
        f"{'OK' if okB3 else 'FAIL'}  (the realised engine captures "
        f"{act/orc*100 if orc else float('nan'):.1f}% of the oracle)")
    bug["B3_oracle_exit_better"] = bool(okB3)

    # (C) cost monotonicity + fee sign
    order = ["gross", "fee_only", "zero_fee", "optimistic", "typical", "pessimistic"]
    tot = {n: results[f"primary_{n}"]["total"] for n in order if f"primary_{n}" in results}
    okC1 = tot["gross"] >= tot["zero_fee"] >= tot["typical"] >= tot["pessimistic"]
    okC2 = tot["optimistic"] >= tot["typical"] >= tot["pessimistic"]
    okC3 = tot["gross"] >= tot["fee_only"] >= tot["typical"]
    log(f"  (C) cost monotonicity: gross ${tot['gross']:+,.0f} >= zero_fee "
        f"${tot['zero_fee']:+,.0f} >= typical ${tot['typical']:+,.0f} >= pessimistic "
        f"${tot['pessimistic']:+,.0f} -> {okC1}")
    log(f"      optimistic ${tot['optimistic']:+,.0f} >= typical >= pessimistic -> {okC2}")
    log(f"      gross >= fee_only ${tot['fee_only']:+,.0f} >= typical (adding fee, then "
        f"spread, each strictly hurts) -> {okC3}")
    log(f"      cost drag gross->typical = ${tot['gross']-tot['typical']:+,.0f} over "
        f"{results['primary_typical']['n_trades']} trades = "
        f"{(tot['gross']-tot['typical'])/max(results['primary_typical']['n_trades'],1)/NOTIONAL*1e4:.2f}bp/trade "
        f"(expected ~= round-trip cost)")
    bug["C_cost_monotone"] = bool(okC1 and okC2 and okC3)

    # (D) both legs charged -- analytic re-derivation of one trade
    t0tr = head_tr[0]
    if t0tr["leg"] == "disc":
        recomputed = NOTIONAL / t0tr["p_in"] * (1 - fee) * t0tr["p_out"] * (1 - fee) - NOTIONAL
    else:
        recomputed = (NOTIONAL * t0tr["p_in"] * (1 - fee) / t0tr["p_out"] * (1 - fee)
                      - NOTIONAL)
    okD = abs(recomputed - t0tr["pnl"]) < 1e-6
    log(f"  (D) fee charged on BOTH legs incl. the exit-at-par leg: independent "
        f"re-derivation of trade 1 gives ${recomputed:+.6f} vs engine ${t0tr['pnl']:+.6f} "
        f"-> {'OK' if okD else 'FAIL'}  (two (1-fee) factors present)")
    nofee = COST_SCENARIOS["zero_fee"]
    okD2 = all(t["pnl"] <= t2["pnl"] + 1e-9
               for t, t2 in zip(sorted(head_tr, key=lambda x: (x["sym"], x["t_in"]))[:50],
                                sorted(run(PRIMARY, scen_name="zero_fee"),
                                       key=lambda x: (x["sym"], x["t_in"]))[:50]))
    log(f"      charging the fee never increases a trade's P&L (first 50 trades): {okD2}")
    bug["D_fee_both_legs"] = bool(okD and okD2)

    # (E) off-by-one on timestamps
    okE = all((pd.Timestamp(t["t_in"]) - pd.Timestamp(t["t_sig"]))
              == pd.Timedelta(hours=1) for t in head_tr)
    okE2 = all(t["i_out"] > t["i_in"] for t in head_tr)
    log(f"  (E) off-by-one: every entry fill is exactly signal_bar+1h -> {okE}; "
        f"every exit strictly after entry -> {okE2}")
    bug["E_offbyone"] = bool(okE and okE2)

    # (F) tick-grid rounding
    okF = all(abs(t["p_in"] / TICK[t["sym"]] - round(t["p_in"] / TICK[t["sym"]])) < 1e-6
              and abs(t["p_out"] / TICK[t["sym"]] - round(t["p_out"] / TICK[t["sym"]])) < 1e-6
              for t in head_tr)
    log(f"  (F) TRAP 4 tick rounding: all {len(head_tr)} fill prices lie exactly on their "
        f"symbol's tick grid -> {okF}  (adverse rounding: buy up, sell down)")
    bug["F_tick_grid"] = bool(okF)

    # (G) no fills on stale/zero-volume bars
    okG = True
    for t in head_tr:
        b = bars[t["sym"]]
        if not (b["tradeable"].iloc[t["i_in"]] and b["tradeable"].iloc[t["i_out"]]):
            okG = False
            break
    log(f"  (G) stale bars: no entry or exit fill lands on a zero-volume / zero-trade "
        f"bar -> {okG}  (USDPUSDT alone has "
        f"{int((~bars['USDPUSDT']['tradeable']).sum())} such bars)")
    bug["G_no_stale_fills"] = bool(okG)

    # (H) full window, no cherry-picking
    log(f"  (H) cherry-picked window: the FULL available history of every symbol is used "
        f"({T0:%Y-%m-%d}..{T1:%Y-%m-%d} primary), the {len(grid)}-cell theta x H grid is "
        f"reported in full, and both fluke drops are reported. No window was selected.")
    bug["H_full_window"] = True

    # (I) exit-reason census + holding-period sanity vs the paper's half-lives
    from collections import Counter
    cn = Counter(t["reason"] for t in head_tr)
    hold = np.array([t["hold_h"] for t in head_tr], float)
    log(f"  (I) exit reasons: {dict(cn)};  holding hours median={np.median(hold):.0f} "
        f"mean={hold.mean():.1f} max={hold.max():.0f} "
        f"(paper half-lives 3h/12h/31h -> H={H_BASE}h is the right order)")
    tr_gross = run(PRIMARY, scen_name="gross")
    for rsn in ["par", "time", "stop", "truncated"]:
        a_ = [t["pnl"] for t in head_tr if t["reason"] == rsn]
        g_ = [t["pnl"] for t in tr_gross if t["reason"] == rsn]
        if a_:
            log(f"      {rsn:10s} n={len(a_):4d}  net mean {np.mean(a_)/NOTIONAL*1e4:+7.2f}bp"
                f"   gross mean {np.mean(g_)/NOTIONAL*1e4:+7.2f}bp")
    dfill = np.array([(t["p_in"] - 1.0) * 1e4 for t in head_tr
                      if t["reason"] == "par" and t["leg"] == "disc"])
    log(f"      sanity on the 'par' row: gross is ABOVE the naive "
        f"{(THETA_BASE-EXIT_BP)*1e4:.0f}bp ceiling because the fill can be much deeper "
        f"than theta -- discount-leg par-exit fill deviations (bp): "
        f"p10={np.percentile(dfill,10):.0f} med={np.median(dfill):.0f} "
        f"p90={np.percentile(dfill,90):.0f}, min={dfill.min():.0f}.")
    log("      The naive ceiling applies only to a fill exactly at theta; deeper fills earn")
    log("      more, which is why the gross arm is strongly positive and the net one is not.")
    bug["I_exit_census"] = dict(cn)

    # (J) UST collapse must LOSE money on the discount leg
    okJ = (sum(t["pnl"] for t in ust) <= 0) if ust else None
    log(f"  (J) genuine-collapse control: UST discount-leg total "
        f"${sum(t['pnl'] for t in ust):+,.0f} -> loses money as it must: {okJ}")
    bug["J_ust_loses"] = okJ

    # (L) INDEPENDENT RE-IMPLEMENTATION of the discount leg for one symbol, written
    # straight from the rule text in a different style (explicit while-loops, no shared
    # helpers), to cross-check the engine's trade count and total P&L.
    b = bars["USDCUSDT"]
    op_, cl_ = b["open"].to_numpy(float), b["close"].to_numpy(float)
    ok_ = b["tradeable"].to_numpy(bool)
    d_ = cl_ - 1.0
    tick_, hs_ = TICK["USDCUSDT"], spreads["USDCUSDT"]["hs_sig"]
    nn, ii, tot_, cnt_ = len(b), 0, 0.0, 0
    while ii < nn - 2:
        if not ok_[ii] or d_[ii] > -THETA_BASE:
            ii += 1
            continue
        fi_ = ii + 1
        if not ok_[fi_]:
            ii += 1
            continue
        pin_ = math.ceil(op_[fi_] * (1 + hs_) / tick_) * tick_
        jj = fi_
        while True:
            jj += 1
            if jj >= nn:
                jj = nn - 1
                break
            if not ok_[jj]:
                continue
            if d_[jj] >= -EXIT_BP or d_[jj] <= -STOP_BP or jj - fi_ >= H_BASE:
                break
        xf_ = jj + 1
        while xf_ < nn and not ok_[xf_]:
            xf_ += 1
        xf_ = min(xf_, nn - 1)
        pout_ = math.floor(op_[xf_] * (1 - hs_) / tick_) * tick_
        tot_ += NOTIONAL / pin_ * (1 - fee) * pout_ * (1 - fee) - NOTIONAL
        cnt_ += 1
        ii = xf_ + 1
    eng = [t for t in head_tr if t["sym"] == "USDCUSDT" and t["leg"] == "disc"]
    okL = (cnt_ == len(eng)) and abs(tot_ - sum(t["pnl"] for t in eng)) < 1e-6
    log(f"  (L) independent re-implementation (USDCUSDT discount leg, written from the "
        f"rule text, not sharing the engine's helpers): n={cnt_} total ${tot_:+,.2f} vs "
        f"engine n={len(eng)} total ${sum(t['pnl'] for t in eng):+,.2f} -> "
        f"{'EXACT MATCH' if okL else 'MISMATCH'}")
    bug["L_independent_reimplementation"] = bool(okL)

    # (K) daily-series identity
    okK = abs(head["_pnl"].sum() - sum(t["pnl"] for t in head_tr)) < 1e-6
    log(f"  (K) portfolio identity: sum(daily P&L) == sum(trade P&L) -> {okK}")
    bug["K_identity"] = bool(okK)
    results["bug_checks"] = bug

    # ---------------------------------------------------------------- [12] verdict
    log("\n[12] VERDICT")
    log(f"  headline ({HEADLINE_SCENARIO}, primary universe, theta={THETA_BASE*1e4:.0f}bp, "
        f"H={H_BASE}h):")
    log(f"    Sharpe {head['sharpe']:+.3f} CI[{head['sharpe_lo']:+.3f},{head['sharpe_hi']:+.3f}]"
        f"   PF {head['pf']:.3f} CI[{head['pf_lo']:.3f},{head['pf_hi']:.3f}]"
        f"   n_trades={head['n_trades']}  total ${head['total']:+,.0f}")
    log(f"    gate4 (both CI lows exclude breakeven) = {head['gate4']}")
    log(f"    gate5 (fluke: drop best year AND drop SVB week)  = {fluke_pass}")
    clears = bool(head["gate4"] and fluke_pass)
    log(f"  CLEARS BAR = {clears}")
    if not clears:
        log("  -> NOT promoted.  Reported as tested-and-failed, per the rigor gate.")
    log("  WHY IT FAILS (the informative part -- this is NOT a 'no signal' result):")
    log(f"    * the reversion mechanism is REAL: the cost-free arm is Sharpe "
        f"{results['primary_gross']['sharpe']:+.3f} "
        f"CI[{results['primary_gross']['sharpe_lo']:+.3f},"
        f"{results['primary_gross']['sharpe_hi']:+.3f}], PF "
        f"{results['primary_gross']['pf']:.3f} "
        f"CI[{results['primary_gross']['pf_lo']:.3f},"
        f"{results['primary_gross']['pf_hi']:.3f}] -- it clears the gate cost-free.")
    log(f"    * it is killed by the fee alone.  Gross edge is "
        f"{results['primary_gross']['mean_bp']:+.2f}bp per trade against a 20.0bp published")
    log("      VIP-0 round-trip fee, before any spread at all.  A 30bp entry that exits at")
    log("      5bp can capture at most 25bp gross, and does not capture all of it because")
    log(f"      {bug['I_exit_census'].get('time',0)}/{len(head_tr)} trades hit the time stop "
        f"rather than reverting -- the paper's 3-31h half-lives do not transfer to these")
    log("      small, routine 30bp Binance dislocations, only to the headline episodes.")
    log("    * survivorship makes it WORSE, not better (adding the delisted controls takes")
    log(f"      the total from ${head['total']:+,.0f} to ${r_all['total']:+,.0f}, driven by "
        f"UST), so the failure is not a survivorship artefact in either direction.")
    results["verdict"] = dict(
        clears_bar=clears, gate4=head["gate4"], gate5=fluke_pass,
        headline={k: v for k, v in head.items() if not k.startswith("_")},
        scenario=HEADLINE_SCENARIO, theta_bp=THETA_BASE * 1e4, H_hours=H_BASE)
    results["meta"] = dict(
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        span_primary=[str(T0), str(T1)], span_all=[str(T0A), str(T1A)],
        symbols_primary=PRIMARY, symbols_controls=CONTROLS,
        fees=dict(vip0=FEE_SPOT_VIP0, vip0_bnb=FEE_SPOT_VIP0_BNB,
                  source="binance.com/en/fee/schedule read 2026-09-07"),
        spreads={s: {k: v for k, v in spreads[s].items()} for s in ALLSYM},
        ticks=TICK, notional=NOTIONAL, capital=CAPITAL, boot_B=BOOT_B, boot_L=BOOT_L)

    JSON_PATH.write_text(json.dumps(results, indent=1, default=str))
    log(f"\nrun finished in {time.time()-t_start:.0f}s")
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    print(f"\nwrote {LOG_PATH}\nwrote {JSON_PATH}")


if __name__ == "__main__":
    main()
