#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Asymmetric Weekend-Crypto -> Monday-Equity Spillover -- full-rigor empirical test
=================================================================================

Candidate  : Asymmetric Weekend-Crypto to Monday-Equity Spillover
Angle      : crypto-vs-traditional-market lead-lag (crypto leads equities; the weekend as a
             natural experiment -- crypto trades 24/7 and prices weekend news that the closed
             equity market cannot).
Source     : Mourey, Shahrour & Soiman (2025), "A crypto-stock weekend effect: Predicting Monday
             stock returns using weekend cryptocurrency returns", Finance Research Letters 86,
             108661.  Claim: NEGATIVE weekend crypto returns (20 largest coins) predict Monday
             DECLINES in Nasdaq / Russell 2000; positive weekend returns do NOT predict anything
             (loss-aversion-driven asymmetric transmission); the link strengthens after the
             May-2022 Terra/LUNA break.

EXTRACTED RULE (pre-registered, unchanged after seeing any result)
------------------------------------------------------------------
  W  = log return of a BTC+ETH market-cap-weighted basket from the LAST regular-session close
       (normally Friday 16:00 ET; 13:00 ET on NYSE early-close days) to 16:00 ET on the calendar
       day BEFORE the next regular session (normally Sunday 16:00 ET).
  W < 0   : SHORT the equity leg at that session's regular OPEN (09:30 ET), cover at its CLOSE
            (16:00 ET, or 13:00 ET on an early-close day).  One trade, no overnight carry.
  W >= 0  : NO position.  The long arm is run only as a declared PLACEBO (the asymmetry IS the
            paper's central claim: if the long arm earns as much, the mechanism is refuted).
  Holiday : if the Monday is an NYSE holiday the trade happens in the next regular session and the
            window extends to 16:00 ET of the day before it (Friday close -> Monday 16:00 ET).
            A Friday holiday (Good Friday) makes the window Thursday close -> Sunday 16:00 ET.
  Basket  : BTC+ETH market-cap-weighted (DISCLOSED SUBSTITUTE for the paper's 20-coin basket,
            which is not reconstructable from the data here).  Weights use CoinMetrics daily
            market caps dated at least TWO days before the window start (strictly causal).

PRE-REGISTERED GATE CELL
------------------------
  Equity leg QQQ (Nasdaq-100, the paper's headline index), scenario TYPICAL, negative-weekend
  SHORT arm, on the ALL-WEEKS series (one observation per weekend-following session, 0 when flat).
  IWM (Russell 2000) is a CO-PRIMARY replicate: the paper claims both indices, so the candidate
  CLEARS THE BAR only if BOTH QQQ and IWM pass gates 4 AND 5 at TYPICAL.  Reporting only the
  better of the two after the fact would be ex-post asset selection (refused in this thread before,
  see the DVOL variance-premium precedent).
  ^NDX / ^RUT are cost-free INDEX cross-checks of the ETF open/close data, never a gate.

  gate 4 : 95% block-bootstrap CI on annualised Sharpe excludes 0 AND on PF excludes 1.0
  gate 5 : the best single calendar year excluded, gate 4 must still pass (stricter best-MONTH
           variant also reported).

DATA (all real, all on disk or fetched from keyless public endpoints, all cached)
-----
  crypto signal leg (hourly Binance spot closes, one bar = [T-1h, T), close = last trade before T):
    data/crypto_intraday_seasonality/{BTC,ETH}USDT_spot_1h_pre2021.csv   2017-08-17 .. 2020-12-31
        (fetched earlier today by fetch_btc_pre2021_hourly.py from /api/v3/klines -- REUSED AS DATA)
    data/crypto_perpbasis/{BTC,ETH}USDT_spot_1h.csv                       2021-01-01 .. 2026-07-31
    data/crypto_weekend_spillover/{SYM}_spot_1h_gapfill_2026-07-31_onward.csv  .. 2026-09-07
        (fetched 2026-09-08 from /api/v3/klines; 24 overlap bars vs the on-disk file: max |diff| 0)
    -> ~473 weekend windows instead of the ~290 the 2021+ file alone would give (the brief asked
       for the 2017 extension BEFORE the CI is computed; done).
  basket weights: data/crypto_weekend_spillover/coinmetrics_btc_eth_supply_mcap_daily.csv --
    CoinMetrics community API (keyless) CapMrktCurUSD / SplyCur / PriceUSD daily, 2017-08-01 ..
    2026-09-06, pulled 2026-09-08.
  equity leg: Yahoo Finance v8 chart API (keyless; needs a browser User-Agent, a bare curl gets
    HTTP 429).  QQQ, IWM, ^NDX, ^RUT daily bars with real open AND close, regular session only,
    cached as data/crypto_weekend_spillover/<T>_1d_raw.json.  Bars are stamped at the 09:30 ET
    session open (13:30 UTC in EDT, 14:30 UTC in EST) -- asserted.
  spread measurement: Yahoo 1-minute bars (last 7 days) for QQQ and IWM -> Roll (1984) effective
    half-spread per day, cached as <T>_1m_last7d_raw.json.

CODE REUSE (explicit)
----------------------
  * applications/problem7_statarb_pinnedpair/fetch_equities.py : UA and BASE (the Yahoo v8 client's
    headers and endpoint) are IMPORTED.  Its fetch() pins END_TS=2026-08-01 and has no open
    column in its .npz output, so the request/parse is re-written here (period2 = now, open kept).
  * paper_candidate_xsec_size_momentum_volume_factors.py : the OPTIMISTIC/TYPICAL/PESSIMISTIC
    scenario STRUCTURE and the agg()/sharpe_pf()/block_bootstrap()/by_year()/summarise()
    statistics block are reproduced verbatim (structure) -- NOT its Binance fee constants, which
    do not apply to the traded leg.
  * fetch_vision_xsec.py::roll_one_day : the Roll half-spread estimator is re-implemented on the
    Yahoo 1-minute bars (same formula).
  Nothing is imported from problem7_statarb_perpbasis / realpair: those threads' findings concern
  crypto pairs / perp-basis stat-arb, not a crypto->equity lead-lag, so there is no prior verdict
  here to build on or contradict.

COSTS (traded leg only -- crypto is NEVER traded here, so the signal side has ZERO trading cost
by construction; that is a feature of the rule, not an omission)
--------------------------------------------------------------------------------------------
  Commission: USD 0.  Fidelity "commissions & margin rates" page fetched 2026-09-08 (WebFetch):
    "$0 commissions for online US stock, ETF, and option trades."  (Schwab's pricing page and
    IBKR's commissions page returned an authorisation error / HTTP 403 to the fetcher today --
    both are also $0 / $0 (Lite) publicly, but only Fidelity is cited as live-verified.)
  Regulatory pass-throughs on the SELL side (the short's ENTRY):
    SEC Section 31 fee -- the SEC advisories page could not be fetched today (404); a FLAT
    USD 27.80 per USD 1M of sells (the highest rate in force during the sample, FY2025) is charged
    on EVERY trade for the whole sample as a conservative simplification (rates in the sample ran
    ~USD 8-28 per million and were set to USD 0 per million from mid-May 2025).
    FINRA TAF -- USD 0.000166 per share sold, capped at USD 8.30 per trade (2024+ schedule, used
    flat for the whole sample; FINRA's Schedule A page returned 404 to the fetcher today).
  Spread / slippage:
    quoted spread: USD 0.01 (one tick) for both QQQ and IWM -- the two most liquid US ETFs are
    penny-wide essentially always; as a FRACTION of price this is larger early in the sample
    (QQQ ~USD 140 in 2017 -> 0.36 bp half-spread) than today (~USD 718 -> 0.07 bp).
    auction / impact allowance: the Roll half-spread measured on 1-minute Yahoo bars over the
    last week (QQQ ~0.6 bp, IWM ~0.9 bp; Roll on 1-minute bars is an UPPER bound on the quoted
    spread and stands in for open-auction fill uncertainty).
  Borrow: an intraday short that is flat at the close is never on the overnight stock-loan
    ledger, so 0 in OPTIMISTIC/TYPICAL; PESSIMISTIC charges one day at 0.50 %/yr anyway.
  Size: USD 100,000 notional per trade.  QQQ trades ~USD 20-30 B/day and IWM ~USD 4-6 B/day; the
    open auction alone prints far more than this size -- impact at this size is not the binding
    cost, the auction fill uncertainty is, hence the Roll allowance.
  Scenarios (per side, in fraction of notional):
    OPTIMISTIC  : MOO + MOC auction fills, charged 0.5 x quoted half-spread per side (auction
                  fills pay no spread; a small charge is kept so no arm is cost-free) + SEC + TAF.
    TYPICAL     : quoted half-spread + 1 x Roll half-spread per side + SEC + TAF.   <- GATE
    PESSIMISTIC : full quoted spread + 3 x Roll half-spread per side + SEC + TAF + 1 day borrow
                  (= several multiples of the quoted spread, as the brief asked).
    ZERO_COST   : DIAGNOSTIC ONLY, never a headline (paper-comparable gross number).

BUG CLASSES CHECKED EXPLICITLY (each is printed under [BUG-x] in the log)
-------------------------------------------------------------------------
  [A] DST: 16:00 ET is 20:00 UTC in EDT and 21:00 UTC in EST.  Instants are built by localising
      the WALL-CLOCK string in America/New_York (midnight + 16 h would be one hour wrong on the two
      DST-transition Sundays every year -- both are asserted).  Sample EDT and EST weeks are printed
      with the exact UTC bar timestamps used.
  [B] Sunday-close boundary: the window end is asserted to fall on a UTC calendar day strictly
      BEFORE the session date, and its UTC hour is asserted to be 20 or 21 (no Monday Asian hours).
  [C] Short-side sign: net_short = -(close/open - 1) - cost; a hand-computed example is printed
      and short + long gross are asserted to sum to 0 row by row.
  [D] Holidays / early closes: every non-Friday->Monday window is listed; early-close dates are
      rule-derived (day after Thanksgiving, 24 Dec, 3 Jul) and cross-checked against Yahoo volume.
  [E] The May-2022 break is reported as a pre/post SPLIT only; it selects nothing.
  [F] Sample size is reported (weekends, signal weeks) and the CI width is what it is.
  [G] Cost sign: net <= gross is asserted for every trade in every priced scenario.
  [H] Weight look-ahead: the market-cap row used is asserted to be dated >= 2 days before the
      window start.
  [I] Data integrity: hourly gaps, positive prices, 09:30-ET bar stamps, ETF-vs-index open-to-close
      return correlation (> 0.98 expected -- guards against a bad Yahoo ETF open series).
  [J] Session off-by-one: the previous session is the immediately preceding Yahoo bar; the traded
      session is the first bar after a weekend; nothing is skipped in between.
  [K] Reg SHO / extreme days: in-position sessions with |open->close| > 5 % are counted with their
      P&L share (a short-sale-restriction trigger on a -10 % open is NOT modelled).

Run:  python applications/crypto_prop_trading/paper_candidate_weekend_crypto_monday_equity_spillover.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data" / "crypto_weekend_spillover"
DATA.mkdir(parents=True, exist_ok=True)
RES = HERE / "results_weekend_crypto_monday_spillover"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "weekend_crypto_monday_spillover_log.txt"
JSON_PATH = RES / "weekend_crypto_monday_spillover_results.json"
TRADES_CSV = RES / "weekend_crypto_monday_spillover_weeks.csv"

sys.path.insert(0, str(ROOT / "applications" / "problem7_statarb_pinnedpair"))
from fetch_equities import UA, BASE  # noqa: E402  REUSED: Yahoo v8 client headers + endpoint

NY = "America/New_York"
H_MS = 3_600_000
BARS_PER_YEAR = 52            # one observation per weekend-following session
BOOT_B = 5000
BOOT_L_WEEKS = 4
BOOT_L_ALT = (2, 8, 13)
SEED = 20260908
NOTIONAL_USD = 100_000.0
SPLIT_DATE = pd.Timestamp("2022-05-16")   # first Monday after the Terra/LUNA collapse week
EQUITIES = ["QQQ", "IWM"]
INDICES = ["^NDX", "^RUT"]
INDEX_OF = {"QQQ": "^NDX", "IWM": "^RUT"}
# Independent ETF on the same index, used to validate the traded ETF's OPEN series.  A broad index's
# own "open" is STALE (computed while most constituents have not printed yet; severe for the Russell
# 2000, mild for the Nasdaq-100), so index open->close is not a valid cross-check for IWM.
ALT_ETF = {"QQQ": "QQQM", "IWM": "VTWO"}     # QQQM lists 2020-10-13, VTWO 2010-09
FORCE_REFETCH = "--refetch" in sys.argv

_log_lines: list[str] = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _log_lines.append(s)


# =============================================================================== COSTS
FEE_SOURCES = {
    "checked_utc": "2026-09-08",
    "commission": ("USD 0 -- https://www.fidelity.com/trading/commissions-margin-rates fetched "
                   "2026-09-08 (WebFetch): '$0 commissions for online US stock, ETF, and option "
                   "trades.'  Schwab (/pricing) returned an authorisation error and IBKR "
                   "(/pricing/commissions-stocks.php) HTTP 403 to the fetcher -- not cited."),
    "sec_section31": ("USD 27.80 per USD 1M sold, FLAT for the whole sample (highest rate in "
                      "force during 2017-2026; the SEC fee-rate-advisory page returned 404 to the "
                      "fetcher on 2026-09-08, so the historical schedule is not cited line by line; "
                      "using the maximum everywhere is conservative)."),
    "finra_taf": ("USD 0.000166 per share sold, max USD 8.30 per trade (2024+ schedule applied "
                  "flat; FINRA Schedule A returned 404 to the fetcher on 2026-09-08)."),
    "quoted_spread": "USD 0.01 (one tick) for QQQ and IWM, price-relative; see docstring.",
    "roll_halfspread": ("Roll (1984) effective half-spread on Yahoo 1-minute bars, 2026-09-01.."
                        "2026-09-04, median of the 4 daily estimates; measured by this script from "
                        "data/crypto_weekend_spillover/<T>_1m_last7d_raw.json."),
    "borrow": "0 intraday (never on the overnight stock-loan ledger); PESSIMISTIC 0.50 %/yr x 1 day.",
    "crypto_leg": "NEVER TRADED -> zero trading cost by construction (signal only).",
}
SEC_FEE_PER_M = 27.80
TAF_PER_SHARE = 0.000166
TAF_CAP = 8.30
TICK = 0.01
BORROW_ANNUAL_PESS = 0.005

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(qhs_mult=0.5, roll_mult=0.0, borrow=False,
                        note="MOO/MOC auction fills: 0.5x quoted half-spread per side + SEC + TAF."),
    "TYPICAL":     dict(qhs_mult=1.0, roll_mult=1.0, borrow=False,
                        note="quoted half-spread + 1x Roll half-spread per side + SEC + TAF. GATE."),
    "PESSIMISTIC": dict(qhs_mult=2.0, roll_mult=3.0, borrow=True,
                        note="full quoted spread + 3x Roll half-spread per side + SEC + TAF + "
                             "1-day borrow."),
    "ZERO_COST":   dict(qhs_mult=0.0, roll_mult=0.0, borrow=False, zero=True,
                        note="DIAGNOSTIC ONLY, never a headline."),
}
NON_GRADEABLE = {"ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]
GATE_SCENARIO = "TYPICAL"


def round_trip_cost(scn: str, px_in: float, px_out: float, roll_hs: float, side: int) -> float:
    """Fraction of notional lost to costs for one open->close round trip.

    side = -1 short (sell at open, buy at close), +1 long (buy at open, sell at close).
    SEC + TAF are charged on the SELL leg only (that is how they are levied)."""
    sc = COST_SCENARIOS[scn]
    if sc.get("zero"):
        return 0.0
    qhs_in, qhs_out = 0.5 * TICK / px_in, 0.5 * TICK / px_out
    c = sc["qhs_mult"] * (qhs_in + qhs_out) + sc["roll_mult"] * 2.0 * roll_hs
    sell_px = px_in if side < 0 else px_out
    shares = NOTIONAL_USD / px_in
    sec = SEC_FEE_PER_M / 1e6                                   # fraction of sell notional
    taf = min(TAF_PER_SHARE * shares, TAF_CAP) / NOTIONAL_USD
    c += sec * (sell_px * shares) / NOTIONAL_USD + taf
    if sc["borrow"] and side < 0:
        c += BORROW_ANNUAL_PESS / 360.0
    return float(c)


# =============================================================================== STATISTICS
# REUSED VERBATIM (structure) from paper_candidate_xsec_size_momentum_volume_factors.py (itself
# from paper_candidate_tsm_28d_5d_han_kang_ryu.py).  Record = one weekend-following session:
# {"n":1, "sum": net return, "sumsq": its square, "trades": [{"net":..}] or [] when flat,
#  "wk_ms": session-open ms, "year": session year}.
def agg(recs):
    n = np.array([r["n"] for r in recs], float)
    s = np.array([r["sum"] for r in recs], float)
    q = np.array([r["sumsq"] for r in recs], float)
    pos = np.array([sum(t["net"] for t in r["trades"] if t["net"] > 0) for r in recs], float)
    neg = np.array([-sum(t["net"] for t in r["trades"] if t["net"] < 0) for r in recs], float)
    ntr = np.array([len(r["trades"]) for r in recs], float)
    nwin = np.array([sum(1 for t in r["trades"] if t["net"] > 0) for r in recs], float)
    yr = np.array([r["year"] for r in recs], np.int64)
    ym = np.array([r["ym"] for r in recs], np.int64)
    return dict(n=n, s=s, q=q, pos=pos, neg=neg, ntr=ntr, nwin=nwin, yr=yr, ym=ym)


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
        out[int(y)] = dict(weeks=int(i.size), trades=ntr, pnl=float(a["s"][i].sum()), sharpe=sh,
                           pf=pf, ann_return=ann,
                           win_rate=(float(a["nwin"][i].sum()) / ntr if ntr else float("nan")))
    return out


def summarise(recs, label, extra=None, L=BOOT_L_WEEKS, quiet=False):
    a = agg(recs)
    sh, pf, ann = sharpe_pf(a)
    sl, shh, pl, ph = block_bootstrap(a, L)
    ntr = int(a["ntr"].sum())
    # signal-weeks-only Sharpe (diagnostic): per-trade mean/std scaled by trades per year
    tr = np.array([t["net"] for r in recs for t in r["trades"]], float)
    yrs = max((a["n"].size) / BARS_PER_YEAR, 1e-9)
    sh_sig = (tr.mean() / tr.std(ddof=1) * np.sqrt(tr.size / yrs)) if tr.size > 2 and tr.std(ddof=1) > 0 else float("nan")
    tstat = (tr.mean() / (tr.std(ddof=1) / np.sqrt(tr.size))) if tr.size > 2 and tr.std(ddof=1) > 0 else float("nan")
    out = dict(label=label, weeks=int(a["n"].size), trades=ntr,
               win_rate=(float(a["nwin"].sum()) / ntr if ntr else float("nan")),
               total_pnl=float(a["s"].sum()), mean_per_trade_bp=(float(tr.mean()) * 1e4 if tr.size else float("nan")),
               t_per_trade=float(tstat), sharpe=sh, sharpe_ci=[sl, shh], sharpe_signal_weeks_only=float(sh_sig),
               pf=pf, pf_ci=[pl, ph], ann_return=ann, by_year=by_year(a),
               gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
    if extra:
        out.update(extra)
    if not quiet:
        wr = out["win_rate"] * 100 if np.isfinite(out["win_rate"]) else float("nan")
        log(f"  {label:58s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  n {ntr:4d}  win {wr:5.1f}%  "
            f"mean {out['mean_per_trade_bp']:+7.1f}bp t {tstat:+5.2f}  "
            f"annR {ann*100:+6.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a


# =============================================================================== DATA: CRYPTO
CRYPTO_PARTS = {
    "pre2021": ROOT / "data" / "crypto_intraday_seasonality" / "{sym}_spot_1h_pre2021.csv",
    "main":    ROOT / "data" / "crypto_perpbasis" / "{sym}_spot_1h.csv",
    "gapfill": DATA / "{sym}_spot_1h_gapfill_2026-07-31_onward.csv",
}


def fetch_binance_1h(sym: str, start_iso: str, end_iso: str, path: pathlib.Path):
    """Keyless Binance /api/v3/klines pull (same loop as fetch_btc_pre2021_hourly.py)."""
    import requests
    S = requests.Session()
    S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
    start = int(pd.Timestamp(start_iso).value // 1_000_000)
    end = int(pd.Timestamp(end_iso).value // 1_000_000)
    cols = ["open_time_ms", "open", "high", "low", "close", "volume", "close_time_ms",
            "quote_volume", "n_trades"]
    rows, t = [], start
    while t < end:
        r = S.get("https://api.binance.com/api/v3/klines",
                  params=dict(symbol=sym, interval="1h", startTime=t, endTime=end, limit=1000),
                  timeout=60)
        r.raise_for_status()
        k = r.json()
        if not k:
            break
        rows += k
        t = int(k[-1][0]) + H_MS
        time.sleep(0.15)
    df = pd.DataFrame(rows).iloc[:, :9]
    df.columns = cols
    for c in cols:
        df[c] = pd.to_numeric(df[c])
    df = df[df.open_time_ms < end].drop_duplicates("open_time_ms").sort_values("open_time_ms")
    df.to_csv(path, index=False)
    return df


def load_crypto_hourly(sym: str) -> pd.DataFrame:
    parts = []
    for tag, tmpl in CRYPTO_PARTS.items():
        p = pathlib.Path(str(tmpl).format(sym=sym))
        if not p.exists():
            if tag == "gapfill":
                log(f"  [{sym}] gap-fill file missing -> fetching 2026-07-31 .. now from Binance")
                fetch_binance_1h(sym, "2026-07-31T00:00:00Z",
                                 dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT00:00:00Z"), p)
            else:
                raise FileNotFoundError(p)
        d = pd.read_csv(p, usecols=["open_time_ms", "open", "close"])
        d["src"] = tag
        parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    df = df.drop_duplicates("open_time_ms", keep="first").sort_values("open_time_ms").reset_index(drop=True)
    ts = df["open_time_ms"].to_numpy(np.int64)
    assert np.all(ts % H_MS == 0), f"{sym}: an hourly bar does not open on the hour"
    assert np.all(np.diff(ts) > 0), f"{sym}: unsorted / duplicate hourly bars"
    assert np.all(df["close"].to_numpy(float) > 0) and np.all(df["open"].to_numpy(float) > 0)
    gaps = np.diff(ts) // H_MS
    df.attrs["missing_hours"] = int((gaps - 1).sum())
    df.attrs["max_gap_h"] = int(gaps.max())
    df.attrs["n_gaps_gt_1h"] = int((gaps > 1).sum())
    return df


class HourlyPx:
    """Last traded price strictly before an instant T: the close of the bar [T-1h, T)."""

    def __init__(self, df: pd.DataFrame):
        self.end_ms = df["open_time_ms"].to_numpy(np.int64) + H_MS
        self.close = df["close"].to_numpy(float)

    def at(self, t_utc: pd.Timestamp):
        t_ms = int(t_utc.value // 1_000_000)
        i = int(np.searchsorted(self.end_ms, t_ms, side="right")) - 1
        if i < 0:
            return np.nan, np.nan, None
        stale_h = (t_ms - self.end_ms[i]) / H_MS
        return float(self.close[i]), float(stale_h), int(self.end_ms[i] - H_MS)


def load_coinmetrics() -> pd.DataFrame:
    p = DATA / "coinmetrics_btc_eth_supply_mcap_daily.csv"
    if not p.exists() or FORCE_REFETCH:
        import requests
        S = requests.Session()
        S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
        url = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
        r = S.get(url, params=dict(assets="btc,eth", metrics="SplyCur,CapMrktCurUSD,PriceUSD",
                                   frequency="1d", start_time="2017-08-01",
                                   end_time=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
                                   page_size=10000), timeout=90)
        r.raise_for_status()
        j = r.json()
        rows = list(j["data"])
        nxt = j.get("next_page_url")
        while nxt:
            j2 = S.get(nxt, timeout=90).json()
            rows += j2["data"]
            nxt = j2.get("next_page_url")
            time.sleep(0.5)
        pd.DataFrame(rows).to_csv(p, index=False)
    df = pd.read_csv(p)
    df["date"] = pd.to_datetime(df["time"], utc=True).dt.tz_localize(None).dt.normalize()
    mc = df.pivot(index="date", columns="asset", values="CapMrktCurUSD").astype(float).sort_index()
    return mc


# =============================================================================== DATA: EQUITIES
def yahoo_fetch(ticker: str, interval: str, period1: int, period2: int, tries=5):
    url = (f"{BASE}{urllib.parse.quote(ticker)}?period1={period1}&period2={period2}"
           f"&interval={interval}&includeAdjustedClose=true&events=div%7Csplit&includePrePost=false")
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)
        except Exception as e:                                       # noqa: BLE001
            last = e
            time.sleep(2.0 * (k + 1))
    raise RuntimeError(f"{ticker}: {last}")


def yahoo_daily(ticker: str) -> pd.DataFrame:
    raw = DATA / f"{ticker.replace('^', 'IDX_')}_1d_raw.json"
    if raw.exists() and not FORCE_REFETCH:
        d = json.loads(raw.read_text())
    else:
        d = yahoo_fetch(ticker, "1d", 1483228800, int(time.time()))     # 2017-01-01 .. now
        raw.write_text(json.dumps(d))
        time.sleep(1.2)
    res = d["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    df = pd.DataFrame(dict(ts=np.asarray(res["timestamp"], np.int64),
                           open=[np.nan if x is None else x for x in q["open"]],
                           high=[np.nan if x is None else x for x in q["high"]],
                           low=[np.nan if x is None else x for x in q["low"]],
                           close=[np.nan if x is None else x for x in q["close"]],
                           volume=[np.nan if x is None else x for x in q["volume"]]))
    t = pd.to_datetime(df["ts"], unit="s", utc=True).dt.tz_convert(NY)
    df["date"] = t.dt.tz_localize(None).dt.normalize()
    df["stamp_et"] = t.dt.strftime("%H:%M")
    df["tz_meta"] = res["meta"].get("exchangeTimezoneName")
    df = df.dropna(subset=["open", "close"]).reset_index(drop=True)
    assert df["date"].is_monotonic_increasing and df["date"].is_unique, ticker
    assert np.all(df["open"] > 0) and np.all(df["close"] > 0), ticker
    df["prev_close"] = df["close"].shift(1)
    return df


def roll_halfspread_from_1m(ticker: str) -> tuple[float, dict]:
    raw = DATA / f"{ticker}_1m_last7d_raw.json"
    if not raw.exists() or FORCE_REFETCH:
        now = int(time.time())
        d = yahoo_fetch(ticker, "1m", now - 7 * 86400, now)
        raw.write_text(json.dumps(d))
    d = json.loads(raw.read_text())
    res = d["chart"]["result"][0]
    ts = np.asarray(res["timestamp"], np.int64)
    cl = np.array([np.nan if x is None else x for x in res["indicators"]["quote"][0]["close"]], float)
    days: dict[str, list] = {}
    for t_, c in zip(ts, cl):
        days.setdefault(time.strftime("%Y-%m-%d", time.gmtime(int(t_))), []).append(c)
    per_day = {}
    for dday, arr in days.items():
        a = np.array(arr)
        a = a[np.isfinite(a) & (a > 0)]
        if a.size < 100:
            continue
        r_ = np.diff(np.log(a))
        cv = float(np.mean((r_[1:] - r_.mean()) * (r_[:-1] - r_.mean())))
        per_day[dday] = dict(n=int(a.size), px=float(a.mean()), roll_hs=(float(np.sqrt(-cv)) if cv < 0 else None))
    vals = [v["roll_hs"] for v in per_day.values() if v["roll_hs"] is not None]
    hs = float(np.median(vals)) if vals else 1e-4
    return hs, per_day


# =============================================================================== NYSE CALENDAR
def nyse_early_close_dates(y0: int, y1: int) -> set:
    """Rule-derived 13:00 ET closes: the day after Thanksgiving (4th Thu of Nov); 24 Dec when it
    is Mon-Thu and 25 Dec is a weekday holiday session-eve; 3 Jul when it is Mon-Thu and 4 Jul is
    a weekday (NYSE practice 2017-2026, verified against volume in [BUG-D])."""
    out = set()
    for y in range(y0, y1 + 1):
        nov = pd.Timestamp(year=y, month=11, day=1)
        first_thu = nov + pd.Timedelta(days=(3 - nov.weekday()) % 7)
        thanks = first_thu + pd.Timedelta(weeks=3)
        out.add((thanks + pd.Timedelta(days=1)).normalize())
        d24 = pd.Timestamp(year=y, month=12, day=24)
        if d24.weekday() <= 3:
            out.add(d24)
        j3 = pd.Timestamp(year=y, month=7, day=3)
        j4 = pd.Timestamp(year=y, month=7, day=4)
        if j3.weekday() <= 3 and j4.weekday() <= 4:
            out.add(j3)
    return out


def et_instant(date: pd.Timestamp, hour: int) -> pd.Timestamp:
    """WALL-CLOCK localisation (DST-safe).  NOT midnight + hours."""
    return pd.Timestamp(f"{date.strftime('%Y-%m-%d')} {hour:02d}:00").tz_localize(NY)


# =============================================================================== BUILD WEEKS
def build_weeks(sessions: pd.DataFrame, early: set, px: dict, mc: pd.DataFrame,
                first_ok: pd.Timestamp) -> pd.DataFrame:
    rows = []
    dates = sessions["date"].tolist()
    for i in range(1, len(dates)):
        p, s = dates[i - 1], dates[i]
        between = [p + pd.Timedelta(days=k) for k in range(1, (s - p).days)]
        if not any(d.weekday() >= 5 for d in between):
            continue                                   # not a weekend-following session
        start_hour = 13 if p in early else 16
        t0 = et_instant(p, start_hour)
        t1 = et_instant(s - pd.Timedelta(days=1), 16)
        if t0.tz_convert("UTC") < first_ok:
            continue
        # basket weights: CoinMetrics row dated >= 2 days before the window start (causal)
        wdate = (p - pd.Timedelta(days=2))
        j = mc.index.searchsorted(wdate, side="right") - 1
        if j < 0:
            continue
        mrow = mc.iloc[j]
        w_btc = float(mrow["btc"] / (mrow["btc"] + mrow["eth"]))
        b0, st0b, bar0b = px["BTCUSDT"].at(t0.tz_convert("UTC"))
        b1, st1b, bar1b = px["BTCUSDT"].at(t1.tz_convert("UTC"))
        e0, st0e, _ = px["ETHUSDT"].at(t0.tz_convert("UTC"))
        e1, st1e, _ = px["ETHUSDT"].at(t1.tz_convert("UTC"))
        if not all(np.isfinite([b0, b1, e0, e1])):
            continue
        r_btc, r_eth = b1 / b0 - 1.0, e1 / e0 - 1.0
        W = float(np.log1p(w_btc * r_btc + (1 - w_btc) * r_eth))
        kind = f"{p.strftime('%a').upper()}_{s.strftime('%a').upper()}"
        rows.append(dict(session=s, prev_session=p, kind=kind, gap_days=(s - p).days,
                         start_et=t0, end_et=t1, start_utc=t0.tz_convert("UTC"), end_utc=t1.tz_convert("UTC"),
                         start_hour_et=start_hour, prev_early_close=(p in early), session_early_close=(s in early),
                         w_btc=w_btc, mc_date=mc.index[j], btc0=b0, btc1=b1, eth0=e0, eth1=e1,
                         stale_h_max=max(st0b, st1b, st0e, st1e), bar0_open_ms=bar0b, bar1_open_ms=bar1b,
                         r_btc=r_btc, r_eth=r_eth, W=W,
                         W_btc=float(np.log1p(r_btc)), W_eth=float(np.log1p(r_eth)),
                         W_ew=float(np.log1p(0.5 * r_btc + 0.5 * r_eth))))
    return pd.DataFrame(rows)


def attach_equity(weeks: pd.DataFrame, eq: pd.DataFrame, tag: str) -> pd.DataFrame:
    e = eq.set_index("date")
    w = weeks.copy()
    w[f"{tag}_open"] = e.loc[w["session"], "open"].to_numpy()
    w[f"{tag}_close"] = e.loc[w["session"], "close"].to_numpy()
    w[f"{tag}_prev_close"] = e.loc[w["prev_session"], "close"].to_numpy()
    w[f"{tag}_r_oc"] = w[f"{tag}_close"] / w[f"{tag}_open"] - 1.0          # tradeable leg
    w[f"{tag}_r_gap"] = w[f"{tag}_open"] / w[f"{tag}_prev_close"] - 1.0    # NOT tradeable after W is known
    w[f"{tag}_r_cc"] = w[f"{tag}_close"] / w[f"{tag}_prev_close"] - 1.0    # paper-style Monday return
    return w


# =============================================================================== ARMS
def arm_records(w: pd.DataFrame, tag: str, scn: str, roll_hs: float, mode: str,
                threshold: float = 0.0):
    """mode: NEG_SHORT (rule) | POS_LONG (placebo) | NEG_LONG (mirror control) |
             SYM (short W<0, long W>=0) | UNCOND_SHORT | UNCOND_LONG."""
    recs, gross_l, net_l = [], [], []
    for r in w.itertuples(index=False):
        Wv = getattr(r, "W")
        if mode == "NEG_SHORT":
            side = -1 if Wv < threshold else 0
        elif mode == "POS_LONG":
            side = +1 if Wv >= 0 else 0
        elif mode == "NEG_LONG":
            side = +1 if Wv < threshold else 0
        elif mode == "SYM":
            side = -1 if Wv < 0 else +1
        elif mode == "UNCOND_SHORT":
            side = -1
        elif mode == "UNCOND_LONG":
            side = +1
        else:
            raise ValueError(mode)
        roc = getattr(r, f"{tag}_r_oc")
        po, pc = getattr(r, f"{tag}_open"), getattr(r, f"{tag}_close")
        if side == 0:
            net = 0.0
            trades = []
            gross = 0.0
        else:
            gross = side * roc
            cost = round_trip_cost(scn, po, pc, roll_hs, side)
            net = gross - cost
            trades = [dict(net=net, gross=gross, cost=cost, side=side)]
        recs.append(dict(n=1, sum=net, sumsq=net * net, trades=trades,
                         wk_ms=int(pd.Timestamp(r.session).value // 1_000_000),
                         year=int(r.session.year), ym=int(r.session.year * 100 + r.session.month)))
        gross_l.append(gross)
        net_l.append(net)
    return recs, np.array(gross_l), np.array(net_l)


def gate_block(recs, label):
    """Gate 4 + gate 5 (best year excluded; stricter best month excluded) on one record set."""
    out, a = summarise(recs, label)
    yrs = out["by_year"]
    best_y = max(yrs, key=lambda y: yrs[y]["pnl"])
    i = np.flatnonzero(a["yr"] != best_y)
    sh5, pf5, _ = sharpe_pf(a, i)
    sl5, sh5h, pl5, ph5 = block_bootstrap(a, BOOT_L_WEEKS, idx=i)
    g5 = bool(np.isfinite(sl5) and np.isfinite(pl5) and sl5 > 0 and pl5 > 1.0)
    # stricter: best calendar month excluded
    ym_pnl = {}
    for ym, sv in zip(a["ym"], a["s"]):
        ym_pnl[int(ym)] = ym_pnl.get(int(ym), 0.0) + float(sv)
    best_m = max(ym_pnl, key=ym_pnl.get)
    im = np.flatnonzero(a["ym"] != best_m)
    shm, pfm, _ = sharpe_pf(a, im)
    slm, shmh, plm, phm = block_bootstrap(a, BOOT_L_WEEKS, idx=im)
    g5m = bool(np.isfinite(slm) and np.isfinite(plm) and slm > 0 and plm > 1.0)
    out["gate4"] = out["gate_pass"]
    out["gate5"] = dict(best_year=int(best_y), best_year_pnl=float(yrs[best_y]["pnl"]), sharpe=sh5,
                        sharpe_ci=[sl5, sh5h], pf=pf5, pf_ci=[pl5, ph5], passed=g5,
                        best_month=int(best_m), best_month_pnl=float(ym_pnl[best_m]),
                        month_excl_sharpe=shm, month_excl_sharpe_ci=[slm, shmh], month_excl_pf=pfm,
                        month_excl_pf_ci=[plm, phm], month_excl_passed=g5m)
    out["alt_block_lengths"] = {int(L): list(block_bootstrap(a, L)) for L in BOOT_L_ALT}
    log(f"     gate 4: Sharpe CI low {out['sharpe_ci'][0]:+.3f} > 0 ? {out['sharpe_ci'][0] > 0}   "
        f"PF CI low {out['pf_ci'][0]:.3f} > 1 ? {out['pf_ci'][0] > 1.0}   -> gate4 = {'PASS' if out['gate4'] else 'FAIL'}")
    log(f"     gate 5: best year {best_y} (P&L {yrs[best_y]['pnl']*100:+.2f}%) excluded -> Sharpe {sh5:+.3f} "
        f"CI[{sl5:+.3f},{sh5h:+.3f}]  PF {pf5:.3f} CI[{pl5:.3f},{ph5:.3f}] -> gate5 = {'PASS' if g5 else 'FAIL'}")
    log(f"             stricter: best month {best_m} (P&L {ym_pnl[best_m]*100:+.2f}%) excluded -> Sharpe {shm:+.3f} "
        f"CI[{slm:+.3f},{shmh:+.3f}]  PF {pfm:.3f} CI[{plm:.3f},{phm:.3f}] -> {'PASS' if g5m else 'FAIL'}")
    log("     block-length sensitivity (Sharpe lo,hi / PF lo,hi): " +
        "  ".join(f"L={L}: [{v[0]:+.2f},{v[1]:+.2f}] / [{v[2]:.2f},{v[3]:.2f}]" for L, v in out["alt_block_lengths"].items()))
    return out, a


def cond_means(x: np.ndarray, label: str):
    x = x[np.isfinite(x)]
    if x.size < 3:
        return dict(n=int(x.size))
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(x.size)
    log(f"     {label:44s} n {x.size:4d}  mean {m*1e4:+7.1f} bp  t {m/se:+5.2f}  hit(<0) {np.mean(x < 0)*100:5.1f}%")
    return dict(n=int(x.size), mean_bp=float(m * 1e4), t=float(m / se), frac_neg=float(np.mean(x < 0)))


def regressions(w: pd.DataFrame, tag: str, label: str):
    import statsmodels.api as sm
    out = {}
    Wn = np.minimum(w["W"].to_numpy(), 0.0) * 100
    Wp = np.maximum(w["W"].to_numpy(), 0.0) * 100
    Wa = w["W"].to_numpy() * 100
    for dep in ("r_oc", "r_gap", "r_cc"):
        y = w[f"{tag}_{dep}"].to_numpy() * 100
        X1 = sm.add_constant(Wa)
        f1 = sm.OLS(y, X1).fit(cov_type="HC1")
        X2 = sm.add_constant(np.column_stack([Wn, Wp]))
        f2 = sm.OLS(y, X2).fit(cov_type="HC1")
        out[dep] = dict(n=int(y.size), beta_W=float(f1.params[1]), t_W=float(f1.tvalues[1]),
                        beta_Wneg=float(f2.params[1]), t_Wneg=float(f2.tvalues[1]),
                        beta_Wpos=float(f2.params[2]), t_Wpos=float(f2.tvalues[2]), r2_asym=float(f2.rsquared))
        log(f"     {label} {dep:5s}: y=a+b*W  b={f1.params[1]:+.4f} (t {f1.tvalues[1]:+.2f}) | "
            f"asymmetric: b_neg={f2.params[1]:+.4f} (t {f2.tvalues[1]:+.2f})  b_pos={f2.params[2]:+.4f} "
            f"(t {f2.tvalues[2]:+.2f})  R2 {f2.rsquared:.4f}   [% on %; HC1]")
    return out


# =============================================================================== MAIN
def main():
    t_start = time.time()
    log("=" * 112)
    log("ASYMMETRIC WEEKEND-CRYPTO -> MONDAY-EQUITY SPILLOVER  (Mourey, Shahrour & Soiman 2025, FRL 86, 108661)")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 112)
    log("RULE: W = log ret of BTC+ETH mcap-weighted basket, last regular close (Fri 16:00 ET / 13:00 ET early close)")
    log("      -> 16:00 ET the day before the next session.  W<0: SHORT equity open->close that session.  W>=0: flat.")
    log("GATE CELL: QQQ / TYPICAL / NEG_SHORT / all-weeks series; IWM co-primary (both must pass gates 4+5).")
    log("CRYPTO IS NEVER TRADED -> signal leg has zero trading cost by construction.")

    # ------------------------------------------------------------------ crypto
    log("\n" + "-" * 112 + "\n[DQ] CRYPTO HOURLY (Binance spot, spliced pre2021 + perpbasis + 2026 gap-fill)\n" + "-" * 112)
    px, cr = {}, {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = load_crypto_hourly(sym)
        cr[sym] = d
        px[sym] = HourlyPx(d)
        t0 = pd.Timestamp(int(d.open_time_ms.iloc[0]), unit="ms", tz="UTC")
        t1 = pd.Timestamp(int(d.open_time_ms.iloc[-1]), unit="ms", tz="UTC")
        src = d.groupby("src")["open_time_ms"].agg(["min", "max", "count"])
        log(f"  {sym}: n={len(d)}  {t0:%Y-%m-%d %H:%M} .. {t1:%Y-%m-%d %H:%M} UTC  missing_h={d.attrs['missing_hours']}  "
            f"gaps>1h={d.attrs['n_gaps_gt_1h']}  max_gap={d.attrs['max_gap_h']}h")
        for tag, r in src.iterrows():
            log(f"      {tag:8s} {pd.Timestamp(int(r['min']), unit='ms', tz='UTC'):%Y-%m-%d %H:%M} .. "
                f"{pd.Timestamp(int(r['max']), unit='ms', tz='UTC'):%Y-%m-%d %H:%M}  n={int(r['count'])}")
    # splice continuity: the bar after each source boundary must be exactly +1h
    for sym, d in cr.items():
        b = d["src"].ne(d["src"].shift()).to_numpy().copy()
        b[0] = False
        for i in np.flatnonzero(b):
            gap = (d.open_time_ms.iloc[i] - d.open_time_ms.iloc[i - 1]) // H_MS
            log(f"  [{sym}] splice {d.src.iloc[i-1]}->{d.src.iloc[i]} at "
                f"{pd.Timestamp(int(d.open_time_ms.iloc[i]), unit='ms', tz='UTC'):%Y-%m-%d %H:%M}: gap {gap}h "
                f"{'OK' if gap == 1 else '** NOT CONTIGUOUS **'}")
    first_ok = pd.Timestamp(int(max(d.open_time_ms.iloc[0] for d in cr.values())), unit="ms", tz="UTC") + pd.Timedelta(hours=1)

    mc = load_coinmetrics()
    log(f"  CoinMetrics market caps: {mc.index[0]:%Y-%m-%d} .. {mc.index[-1]:%Y-%m-%d}  n={len(mc)}  "
        f"BTC share of BTC+ETH: first {mc.iloc[0]['btc']/(mc.iloc[0]['btc']+mc.iloc[0]['eth']):.3f}  "
        f"min {(mc['btc']/(mc['btc']+mc['eth'])).min():.3f}  max {(mc['btc']/(mc['btc']+mc['eth'])).max():.3f}  "
        f"last {mc.iloc[-1]['btc']/(mc.iloc[-1]['btc']+mc.iloc[-1]['eth']):.3f}")

    # ------------------------------------------------------------------ equities
    log("\n" + "-" * 112 + "\n[DQ] EQUITY LEG (Yahoo v8 chart API, keyless, browser UA; regular session daily bars with open AND close)\n" + "-" * 112)
    eq = {}
    for t in EQUITIES + INDICES + list(ALT_ETF.values()):
        e = yahoo_daily(t)
        e = e[e["date"] >= pd.Timestamp("2017-08-01")].reset_index(drop=True)
        e["prev_close"] = e["close"].shift(1)
        eq[t] = e
        stamps = e["stamp_et"].value_counts().to_dict()
        log(f"  {t:5s}: n={len(e)}  {e.date.iloc[0]:%Y-%m-%d} .. {e.date.iloc[-1]:%Y-%m-%d}  tz={e.tz_meta.iloc[0]}  "
            f"bar stamps (ET) = {stamps}  weekdays={sorted(set(e.date.dt.weekday))}")
        assert set(stamps) == {"09:30"}, f"{t}: a daily bar is not stamped at the 09:30 ET open"
        assert e.date.dt.weekday.max() <= 4
    # identical session calendars across the four tickers
    cal = set(eq["QQQ"]["date"])
    for t in EQUITIES + INDICES + list(ALT_ETF.values()):
        diff = cal ^ set(eq[t]["date"])
        log(f"  session calendar {t} vs QQQ: {len(diff)} differing dates {sorted(diff)[:3] if diff else ''}"
            f"{' (later listing -- validation-only ticker, does not restrict the sample)' if t in ALT_ETF.values() and diff else ''}")
    common = sorted(set.intersection(*[set(eq[t]["date"]) for t in EQUITIES + INDICES]))
    sessions = eq["QQQ"][eq["QQQ"]["date"].isin(common)].reset_index(drop=True)
    early = nyse_early_close_dates(2017, 2026)
    # holidays implied by the session calendar (weekdays with no bar)
    all_wd = pd.bdate_range(sessions.date.iloc[0], sessions.date.iloc[-1])
    holidays = sorted(set(all_wd) - set(sessions.date))
    log(f"  NYSE weekday closures implied by the bar calendar: {len(holidays)} "
        f"(Mondays: {sum(h.weekday()==0 for h in holidays)}, Fridays: {sum(h.weekday()==4 for h in holidays)})")
    log("  " + ", ".join(h.strftime("%Y-%m-%d(%a)") for h in holidays))

    # spreads
    log("\n" + "-" * 112 + "\n[COST] EQUITY-LEG COST MODEL (retail US, dated 2026-09-08; crypto leg untraded)\n" + "-" * 112)
    roll = {}
    for t in EQUITIES:
        hs, per_day = roll_halfspread_from_1m(t)
        roll[t] = hs
        log(f"  {t}: Roll half-spread on 1-min bars: " +
            "  ".join(f"{d}: {v['roll_hs']*1e4:.2f}bp@{v['px']:.0f}" if v['roll_hs'] else f"{d}: n/a" for d, v in per_day.items()) +
            f"  -> median {hs*1e4:.2f} bp")
    for k, v in FEE_SOURCES.items():
        log(f"  {k}: {v}")
    for scn in COST_SCENARIOS:
        ex = {t: round_trip_cost(scn, eq[t].open.iloc[-1], eq[t].close.iloc[-1], roll[t], -1) * 1e4 for t in EQUITIES}
        ex17 = {t: round_trip_cost(scn, eq[t].open.iloc[0], eq[t].close.iloc[0], roll[t], -1) * 1e4 for t in EQUITIES}
        log(f"  {scn:11s} round-trip SHORT cost today: " + "  ".join(f"{t} {v:.2f} bp" for t, v in ex.items()) +
            "   | at 2017-08 prices: " + "  ".join(f"{t} {v:.2f} bp" for t, v in ex17.items()) + f"   -- {COST_SCENARIOS[scn]['note']}")

    # ------------------------------------------------------------------ weeks
    weeks = build_weeks(sessions, early, px, mc, first_ok)
    for t in EQUITIES + INDICES:
        weeks = attach_equity(weeks, eq[t], t.replace("^", "IDX_"))
    # validation-only ETFs (may list later than the sample start -> NaN before listing)
    for t, alt in ALT_ETF.items():
        e = eq[alt].set_index("date")
        weeks[f"{alt}_open"] = e["open"].reindex(weeks["session"]).to_numpy()
        weeks[f"{alt}_close"] = e["close"].reindex(weeks["session"]).to_numpy()
        weeks[f"{alt}_r_oc"] = weeks[f"{alt}_close"] / weeks[f"{alt}_open"] - 1.0
    log("\n" + "-" * 112 + "\n[SAMPLE] WEEKEND WINDOWS\n" + "-" * 112)
    log(f"  weekend-following sessions: {len(weeks)}  {weeks.session.iloc[0]:%Y-%m-%d} .. {weeks.session.iloc[-1]:%Y-%m-%d}  "
        f"({(weeks.session.iloc[-1]-weeks.session.iloc[0]).days/365.25:.2f} yrs)")
    log(f"  window kinds: {weeks.kind.value_counts().to_dict()}")
    log(f"  W<0 (signal) weeks: {(weeks.W<0).sum()}  W>=0: {(weeks.W>=0).sum()}  "
        f"W mean {weeks.W.mean()*100:+.3f}%  sd {weeks.W.std()*100:.3f}%  min {weeks.W.min()*100:+.2f}%  max {weeks.W.max()*100:+.2f}%")
    log(f"  by year: " + "  ".join(f"{y}:{n}" for y, n in weeks.groupby(weeks.session.dt.year).size().items()))
    log(f"  stale crypto bar at a window endpoint (>0h): {(weeks.stale_h_max>0).sum()} windows, max {weeks.stale_h_max.max():.0f}h")
    if (weeks.stale_h_max > 0).any():
        for r in weeks[weeks.stale_h_max > 0].itertuples():
            log(f"      {r.session:%Y-%m-%d}: stale {r.stale_h_max:.0f}h (Binance outage; the price used is OLDER, i.e. still causal)")

    # ------------------------------------------------------------------ bug checks (structural)
    log("\n" + "-" * 112 + "\n[BUG-A] DST / [BUG-B] SUNDAY-CLOSE BOUNDARY / [BUG-H] WEIGHT LOOK-AHEAD / [BUG-J] SESSION OFF-BY-ONE\n" + "-" * 112)
    end_utc_hours = weeks.end_utc.apply(lambda x: x.hour)
    start_utc_hours = weeks.start_utc.apply(lambda x: x.hour)
    log(f"  window END UTC hours present: {sorted(set(end_utc_hours))}  (20 = EDT, 21 = EST; nothing else allowed)")
    log(f"  window START UTC hours present: {sorted(set(start_utc_hours))}  (20/21 normal close, 17/18 = 13:00 ET early close)")
    assert set(end_utc_hours) <= {20, 21}
    assert set(start_utc_hours) <= {17, 18, 20, 21}
    assert all(r.end_utc.date() < r.session.date() for r in weeks.itertuples()), "window end on/after the session's UTC date"
    assert all((r.session - pd.Timedelta(days=1)).date() == r.end_et.date() for r in weeks.itertuples())
    assert all(r.end_et.hour == 16 for r in weeks.itertuples())
    assert all(r.end_utc > r.start_utc for r in weeks.itertuples())
    # DST transition Sundays: the hour after localisation must be right on both sides
    for y in range(2018, 2026):
        mar = pd.date_range(f"{y}-03-08", f"{y}-03-14")
        nov = pd.date_range(f"{y}-11-01", f"{y}-11-07")
        s_mar = [d for d in mar if d.weekday() == 6][0]
        s_nov = [d for d in nov if d.weekday() == 6][0]
        a, b = et_instant(s_mar, 16).tz_convert("UTC"), et_instant(s_nov, 16).tz_convert("UTC")
        assert a.hour == 20 and b.hour == 21, (s_mar, a, s_nov, b)
        bad_a = (pd.Timestamp(s_mar).tz_localize(NY) + pd.Timedelta(hours=16)).tz_convert("UTC")
        if y == 2024:
            log(f"  DST-transition Sundays {y}: {s_mar:%Y-%m-%d} 16:00 ET -> {a:%H:%M} UTC (EDT ok), "
                f"{s_nov:%Y-%m-%d} 16:00 ET -> {b:%H:%M} UTC (EST ok); "
                f"the WRONG construction (midnight+16h) would give {bad_a:%H:%M} UTC on {s_mar:%m-%d} -- not used.")
    samp = []
    for want_hour in (20, 21):
        r = weeks[end_utc_hours == want_hour].iloc[len(weeks[end_utc_hours == want_hour]) // 2]
        samp.append(r)
        log(f"  sample {'EDT' if want_hour==20 else 'EST'} week: session {r.session:%Y-%m-%d %a} | window {r.start_et:%Y-%m-%d %H:%M %Z} -> "
            f"{r.end_et:%Y-%m-%d %H:%M %Z} = {r.start_utc:%Y-%m-%d %H:%M} -> {r.end_utc:%Y-%m-%d %H:%M} UTC | "
            f"BTC bars used open at {pd.Timestamp(r.bar0_open_ms, unit='ms', tz='UTC'):%Y-%m-%d %H:%M} and "
            f"{pd.Timestamp(r.bar1_open_ms, unit='ms', tz='UTC'):%Y-%m-%d %H:%M} UTC (each = [T-1h,T) close) | "
            f"W={r.W*100:+.2f}% (w_btc {r.w_btc:.3f}, mcap row {r.mc_date:%Y-%m-%d})")
    assert all(r.bar1_open_ms + H_MS <= int(r.end_utc.value // 1_000_000) for r in weeks.itertuples())
    assert all(r.mc_date <= r.prev_session - pd.Timedelta(days=2) for r in weeks.itertuples()), "weight look-ahead"
    log(f"  [BUG-H] every market-cap row is dated >= 2 days before its window start: OK (max lag "
        f"{max((r.prev_session - r.mc_date).days for r in weeks.itertuples())} d)")
    sess_idx = {d: i for i, d in enumerate(sessions.date)}
    assert all(sess_idx[r.session] - sess_idx[r.prev_session] == 1 for r in weeks.itertuples()), "a session was skipped"
    assert all(r.session.weekday() in (0, 1, 2) for r in weeks.itertuples())
    log(f"  [BUG-J] prev_session is always the immediately preceding bar; traded-session weekdays: "
        f"{weeks.session.dt.weekday.value_counts().to_dict()} (0=Mon)")

    log("\n" + "-" * 112 + "\n[BUG-D] HOLIDAYS / EARLY CLOSES\n" + "-" * 112)
    odd = weeks[weeks.kind != "FRI_MON"]
    log(f"  non Friday->Monday windows: {len(odd)}")
    for r in odd.itertuples():
        log(f"      {r.prev_session:%Y-%m-%d %a} {r.start_hour_et:02d}:00 ET -> {r.end_et:%Y-%m-%d %a} 16:00 ET, traded {r.session:%Y-%m-%d %a}  W={r.W*100:+.2f}%")
    q = eq["QQQ"].set_index("date")
    vol_med = q["volume"].rolling(20, min_periods=10).median().shift(1)
    log("  rule-derived early-close dates in sample and their QQQ volume vs trailing-20d median (an early close should be well below 1):")
    for d in sorted(early):
        if d in q.index:
            role = "window START (13:00 ET used)" if d in set(weeks.prev_session) else ("TRADED session (exit at the 13:00 close)" if d in set(weeks.session) else "not a window boundary")
            log(f"      {d:%Y-%m-%d %a}: vol ratio {q.loc[d,'volume']/vol_med.loc[d]:.2f}  -- {role}")
    # any window-start session with unusually low volume NOT in the early list (a missed early close?)
    sus = [p for p in set(weeks.prev_session) if p not in early and p in vol_med.index and np.isfinite(vol_med.loc[p]) and q.loc[p, "volume"] / vol_med.loc[p] < 0.45]
    log(f"  window-start sessions with volume < 45% of trailing median and NOT in the early-close list: {[d.strftime('%Y-%m-%d') for d in sorted(sus)]}")

    log("\n" + "-" * 112 + "\n[BUG-I] TRADED-ETF OPEN/CLOSE SERIES VALIDATION (guards against a bad Yahoo ETF open series)\n" + "-" * 112)
    log("  NOTE: a broad index's published OPEN is stale (constituents not yet printed), so index open->close is NOT a valid")
    log("        check for IWM/^RUT (first run of this script tripped on exactly that: corr 0.82, worst day 2020-11-09 vaccine gap).")
    log("        The valid checks are close->close vs the index AND open->close vs an INDEPENDENT ETF on the same index.")
    dq_etf = {}
    for t in EQUITIES:
        ix = INDEX_OF[t].replace("^", "IDX_")
        c = np.corrcoef(weeks[f"{t}_r_oc"], weeks[f"{ix}_r_oc"])[0, 1]
        c2 = np.corrcoef(weeks[f"{t}_r_cc"], weeks[f"{ix}_r_cc"])[0, 1]
        d = (weeks[f"{t}_r_oc"] - weeks[f"{ix}_r_oc"]).abs()
        alt = ALT_ETF[t]
        ok = np.isfinite(weeks[f"{alt}_r_oc"])
        c3 = np.corrcoef(weeks.loc[ok, f"{t}_r_oc"], weeks.loc[ok, f"{alt}_r_oc"])[0, 1]
        d3 = (weeks.loc[ok, f"{t}_r_oc"] - weeks.loc[ok, f"{alt}_r_oc"]).abs()
        log(f"  {t} vs {INDEX_OF[t]}: corr(open->close) {c:.4f} [index open stale]  corr(close->close) {c2:.4f}  "
            f"max |ETF-index o->c| {d.max()*100:.2f}% on {weeks.session.iloc[int(d.idxmax())]:%Y-%m-%d}")
        log(f"  {t} vs {alt:5s}: corr(open->close) {c3:.4f} on {int(ok.sum())} common sessions, "
            f"max |diff| {d3.max()*100:.2f}% on {weeks.session[ok].iloc[int(np.argmax(d3.to_numpy()))]:%Y-%m-%d}, "
            f"mean |diff| {d3.mean()*1e4:.1f} bp")
        assert c2 > 0.99, f"{t}: close series disagrees with its index"
        assert c3 > 0.98, f"{t}: open->close disagrees with the independent ETF {alt}"
        dq_etf[t] = dict(idx_oc_corr=float(c), idx_cc_corr=float(c2), alt=alt, alt_oc_corr=float(c3), alt_n=int(ok.sum()),
                         alt_mean_absdiff_bp=float(d3.mean() * 1e4))

    # ------------------------------------------------------------------ paper-style existence checks
    log("\n" + "-" * 112 + "\n[EXISTENCE] does the paper's effect appear in this sample at all?  (conditional means, cost-free, all four tickers)\n" + "-" * 112)
    log("  (^RUT open->close and gap rows are contaminated by the stale index open -- read only its close->close row.)")
    exist = {}
    neg, posm = weeks.W < 0, weeks.W >= 0
    for t in EQUITIES + INDICES:
        tg = t.replace("^", "IDX_")
        exist[t] = {}
        for dep, desc in (("r_oc", "open->close (TRADEABLE)"), ("r_gap", "Fri close->Mon open (gap, NOT tradeable)"), ("r_cc", "close->close (paper-style)")):
            log(f"  {t} {desc}")
            exist[t][dep] = dict(all=cond_means(weeks[f"{tg}_{dep}"].to_numpy(), "unconditional"),
                                 neg=cond_means(weeks.loc[neg, f"{tg}_{dep}"].to_numpy(), "W<0"),
                                 pos=cond_means(weeks.loc[posm, f"{tg}_{dep}"].to_numpy(), "W>=0"))
            dm = exist[t][dep]["neg"]["mean_bp"] - exist[t][dep]["pos"]["mean_bp"]
            xa, xb = weeks.loc[neg, f"{tg}_{dep}"].to_numpy(), weeks.loc[posm, f"{tg}_{dep}"].to_numpy()
            se = np.sqrt(xa.var(ddof=1) / xa.size + xb.var(ddof=1) / xb.size)
            exist[t][dep]["diff_bp"] = float(dm)
            exist[t][dep]["diff_t"] = float(dm / 1e4 / se)
            log(f"     {'difference (W<0) - (W>=0)':44s} {dm:+7.1f} bp  t {dm/1e4/se:+5.2f}")
    log("  regressions (HC1), Monday return (%) on weekend basket return W (%):")
    regs = {t: regressions(weeks, t.replace("^", "IDX_"), t) for t in EQUITIES + INDICES}

    # ------------------------------------------------------------------ GATE
    results = dict(candidate="Asymmetric Weekend-Crypto to Monday-Equity Spillover",
                   source="Mourey, Shahrour & Soiman (2025), FRL 86, 108661",
                   run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), rule=__doc__.split("PRE-REGISTERED")[0][-1200:],
                   sample=dict(weeks=int(len(weeks)), first=str(weeks.session.iloc[0].date()), last=str(weeks.session.iloc[-1].date()),
                               signal_weeks=int(neg.sum()), kinds=weeks.kind.value_counts().to_dict(),
                               by_year=weeks.groupby(weeks.session.dt.year).size().to_dict()),
                   costs=dict(sources=FEE_SOURCES, scenarios={k: {kk: vv for kk, vv in v.items()} for k, v in COST_SCENARIOS.items()},
                              roll_halfspread=roll, notional_usd=NOTIONAL_USD, gate_scenario=GATE_SCENARIO),
                   existence=exist, regressions=regs, etf_open_validation=dq_etf, arms={}, gate={})
    log("\n" + "=" * 112 + "\nHEADLINE / GATE CELLS: NEG_SHORT arm (W<0 -> short open->close), all-weeks series, scenario TYPICAL\n" + "=" * 112)
    gate_out = {}
    arm_store = {}
    for t in EQUITIES:
        log(f"\n  --- {t} ---")
        for scn in COST_SCENARIOS:
            recs, g, n = arm_records(weeks, t, scn, roll[t], "NEG_SHORT")
            for rr in recs:
                for tr in rr["trades"]:
                    assert tr["net"] <= tr["gross"] + 1e-15, "cost sign"
            arm_store[(t, scn, "NEG_SHORT")] = (recs, g, n)
            if scn == GATE_SCENARIO:
                o, a = gate_block(recs, f"{t} NEG_SHORT {scn}  [GATE]")
                gate_out[t] = o
            else:
                o, a = summarise(recs, f"{t} NEG_SHORT {scn}{'  [NON-GRADEABLE]' if scn in NON_GRADEABLE else ''}")
            results["arms"][f"{t}/NEG_SHORT/{scn}"] = o
        # cost accounting on the gate arm
        recs, g, n = arm_store[(t, GATE_SCENARIO, "NEG_SHORT")]
        trs = [tr for rr in recs for tr in rr["trades"]]
        cost_bp = np.mean([tr["cost"] for tr in trs]) * 1e4
        gross_bp = np.mean([tr["gross"] for tr in trs]) * 1e4
        log(f"     gate arm cost accounting: mean gross {gross_bp:+.2f} bp/trade, mean cost {cost_bp:.2f} bp/trade, "
            f"break-even round-trip cost = {gross_bp:+.2f} bp; TYPICAL charges {cost_bp:.2f} bp")
        results["arms"][f"{t}/NEG_SHORT/{GATE_SCENARIO}"]["mean_cost_bp"] = float(cost_bp)
        results["arms"][f"{t}/NEG_SHORT/{GATE_SCENARIO}"]["mean_gross_bp"] = float(gross_bp)

    log("\n  [BUG-C] short-side sign, hand-computed on the first signal week of the QQQ gate arm:")
    r0 = weeks[weeks.W < 0].iloc[0]
    c0 = round_trip_cost(GATE_SCENARIO, r0.QQQ_open, r0.QQQ_close, roll["QQQ"], -1)
    log(f"     {r0.session:%Y-%m-%d}: W={r0.W*100:+.3f}% -> SHORT QQQ at open {r0.QQQ_open:.2f}, cover at close {r0.QQQ_close:.2f}: "
        f"gross = -(close/open-1) = {-(r0.QQQ_close/r0.QQQ_open-1)*1e4:+.1f} bp, cost {c0*1e4:.2f} bp, net {(-(r0.QQQ_close/r0.QQQ_open-1)-c0)*1e4:+.1f} bp "
        f"(a Monday DECLINE is a short GAIN: {'consistent' if (r0.QQQ_close < r0.QQQ_open) == ((-(r0.QQQ_close/r0.QQQ_open-1)) > 0) else 'INCONSISTENT'})")
    _, gs, _ = arm_records(weeks, "QQQ", "ZERO_COST", roll["QQQ"], "NEG_SHORT")
    _, gl, _ = arm_records(weeks, "QQQ", "ZERO_COST", roll["QQQ"], "NEG_LONG")
    assert np.allclose(gs + gl, 0.0), "short and long gross do not mirror"
    log("     NEG_SHORT gross + NEG_LONG gross == 0 row by row: OK")

    # ------------------------------------------------------------------ placebo / controls
    log("\n" + "-" * 112 + "\nPLACEBO AND CONTROLS (TYPICAL costs; ZERO_COST where marked)\n" + "-" * 112)
    log("  POS_LONG = long on W>=0 (the paper says this arm should earn NOTHING; if it earns as much as NEG_SHORT the asymmetry is refuted)")
    log("  NEG_LONG = mirror of the rule (negative control) | SYM = short W<0 & long W>=0 | UNCOND_* = every weekend-following session")
    for t in EQUITIES:
        for mode in ("POS_LONG", "NEG_LONG", "SYM", "UNCOND_SHORT", "UNCOND_LONG"):
            recs, g, n = arm_records(weeks, t, GATE_SCENARIO, roll[t], mode)
            o, _ = summarise(recs, f"{t} {mode} {GATE_SCENARIO}")
            results["arms"][f"{t}/{mode}/{GATE_SCENARIO}"] = o
        recs, g, n = arm_records(weeks, t, "ZERO_COST", roll[t], "POS_LONG")
        o, _ = summarise(recs, f"{t} POS_LONG ZERO_COST  [NON-GRADEABLE]")
        results["arms"][f"{t}/POS_LONG/ZERO_COST"] = o
    log("  cross-checks: NEG_SHORT on ^NDX open->close (cost-free, NOT tradeable) and on the independent same-index ETFs (TYPICAL)")
    recs, g, n = arm_records(weeks, "IDX_NDX", "ZERO_COST", 0.0, "NEG_SHORT")
    o, _ = summarise(recs, "^NDX NEG_SHORT ZERO_COST  [INDEX CROSS-CHECK]")
    results["arms"]["^NDX/NEG_SHORT/ZERO_COST"] = o
    log("  (^RUT open->close skipped as a cross-check: stale index open, see [BUG-I])")
    for t, alt in ALT_ETF.items():
        wa = weeks[np.isfinite(weeks[f"{alt}_r_oc"])]
        recs, g, n = arm_records(wa, alt, GATE_SCENARIO, roll[t], "NEG_SHORT")
        o, _ = summarise(recs, f"{alt} NEG_SHORT TYPICAL  [ALT-ETF CROSS-CHECK for {t}, {len(wa)} wks]")
        results["arms"][f"{alt}/NEG_SHORT/{GATE_SCENARIO}"] = o
    # placebo verdict
    for t in EQUITIES:
        a_neg = results["arms"][f"{t}/NEG_SHORT/{GATE_SCENARIO}"]
        a_pos = results["arms"][f"{t}/POS_LONG/{GATE_SCENARIO}"]
        log(f"  asymmetry check {t}: NEG_SHORT mean {a_neg['mean_per_trade_bp']:+.1f} bp (t {a_neg['t_per_trade']:+.2f}) vs "
            f"POS_LONG placebo mean {a_pos['mean_per_trade_bp']:+.1f} bp (t {a_pos['t_per_trade']:+.2f})")

    # ------------------------------------------------------------------ OOS by year + pre/post split
    log("\n" + "-" * 112 + "\nOOS BY CALENDAR YEAR (gate arms; 2017 = Aug-Dec stub, 2026 = Jan-Aug stub)\n" + "-" * 112)
    for t in EQUITIES:
        log(f"  {t} NEG_SHORT TYPICAL:")
        for y, v in gate_out[t]["by_year"].items():
            log(f"    {y}: weeks {v['weeks']:3d} trades {v['trades']:3d}  P&L {v['pnl']*100:+7.2f}%  Sharpe {v['sharpe']:+7.3f}  "
                f"PF {v['pf']:6.3f}  win {v['win_rate']*100:5.1f}%")
        ny_pos = sum(1 for v in gate_out[t]["by_year"].values() if v["pnl"] > 0)
        log(f"    years with positive P&L: {ny_pos}/{len(gate_out[t]['by_year'])}")
    log("\n  [BUG-E] pre/post May-2022 Terra/LUNA break -- REPORTED AS A SPLIT ONLY (split date 2022-05-16, first Monday after the collapse week)")
    split = {}
    for t in EQUITIES:
        recs, _, _ = arm_store[(t, GATE_SCENARIO, "NEG_SHORT")]
        pre = [r for r in recs if pd.Timestamp(r["wk_ms"], unit="ms") < SPLIT_DATE]
        post = [r for r in recs if pd.Timestamp(r["wk_ms"], unit="ms") >= SPLIT_DATE]
        o1, _ = summarise(pre, f"{t} NEG_SHORT TYPICAL  PRE  2022-05-16")
        o2, _ = summarise(post, f"{t} NEG_SHORT TYPICAL  POST 2022-05-16")
        split[t] = dict(pre=o1, post=o2)
        wp = weeks[weeks.session < SPLIT_DATE]
        wq = weeks[weeks.session >= SPLIT_DATE]
        tg = t
        log(f"     {t} cost-free conditional means, open->close:  PRE  W<0 {wp.loc[wp.W<0, f'{tg}_r_oc'].mean()*1e4:+.1f} bp  W>=0 {wp.loc[wp.W>=0, f'{tg}_r_oc'].mean()*1e4:+.1f} bp   |   "
            f"POST W<0 {wq.loc[wq.W<0, f'{tg}_r_oc'].mean()*1e4:+.1f} bp  W>=0 {wq.loc[wq.W>=0, f'{tg}_r_oc'].mean()*1e4:+.1f} bp")
    results["split_2022_05_16"] = split

    # ------------------------------------------------------------------ robustness: basket, thresholds, window kinds, extreme days
    log("\n" + "-" * 112 + "\nROBUSTNESS (diagnostic, none of these is a gate; thresholds are NOT pre-registered)\n" + "-" * 112)
    rob = {}
    for col, lab in (("W_btc", "BTC-only"), ("W_eth", "ETH-only"), ("W_ew", "equal-weight")):
        agree = float(np.mean((weeks[col] < 0) == (weeks.W < 0)))
        w2 = weeks.copy()
        w2["W"] = w2[col]
        recs, _, _ = arm_records(w2, "QQQ", GATE_SCENARIO, roll["QQQ"], "NEG_SHORT")
        o, _ = summarise(recs, f"QQQ NEG_SHORT TYPICAL  basket={lab} (sign agrees w/ mcap {agree*100:.1f}%)")
        rob[f"basket_{lab}"] = dict(sign_agreement=agree, **{k: o[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_per_trade_bp", "t_per_trade")})
    for thr in (-0.005, -0.01, -0.02, -0.03, -0.05):
        recs, _, _ = arm_records(weeks, "QQQ", GATE_SCENARIO, roll["QQQ"], "NEG_SHORT", threshold=thr)
        o, _ = summarise(recs, f"QQQ NEG_SHORT TYPICAL  W < {thr*100:+.1f}%  [exploratory]")
        rob[f"thr_{thr}"] = {k: o[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_per_trade_bp", "t_per_trade")}
    wf = weeks[weeks.kind == "FRI_MON"]
    recs, _, _ = arm_records(wf, "QQQ", GATE_SCENARIO, roll["QQQ"], "NEG_SHORT")
    o, _ = summarise(recs, "QQQ NEG_SHORT TYPICAL  plain Fri->Mon weekends only")
    rob["fri_mon_only"] = {k: o[k] for k in ("sharpe", "sharpe_ci", "pf", "pf_ci", "trades", "mean_per_trade_bp", "t_per_trade")}
    # [BUG-K] extreme days
    for t in EQUITIES:
        recs, g, n = arm_store[(t, GATE_SCENARIO, "NEG_SHORT")]
        roc = weeks[f"{t}_r_oc"].to_numpy()
        inpos = weeks.W.to_numpy() < 0
        ext = inpos & (np.abs(roc) > 0.05)
        tot = n.sum()
        share = n[ext].sum() / tot if tot != 0 else float("nan")
        log(f"  [BUG-K] {t}: in-position sessions with |open->close| > 5%: {ext.sum()} "
            f"({', '.join(f'{d:%Y-%m-%d}:{v*100:+.1f}%' for d, v in zip(weeks.session[ext], roc[ext]))}); their net P&L "
            f"{n[ext].sum()*100:+.2f}% vs total {tot*100:+.2f}% (share {share*100:+.0f}%). Reg SHO uptick restriction on a -10% open is NOT modelled.")
        # top-10 concentration
        srt = np.sort(n[inpos])[::-1]
        log(f"          top-10 trades = {srt[:10].sum()*100:+.2f}% of {tot*100:+.2f}% total; worst-10 = {np.sort(n[inpos])[:10].sum()*100:+.2f}%")
        rob[f"extreme_{t}"] = dict(n_ext=int(ext.sum()), ext_pnl=float(n[ext].sum()), total=float(tot))
    results["robustness"] = rob

    # ------------------------------------------------------------------ verdict
    log("\n" + "=" * 112 + "\nVERDICT\n" + "=" * 112)
    q4 = gate_out["QQQ"]["gate4"]; q5 = gate_out["QQQ"]["gate5"]["passed"]
    i4 = gate_out["IWM"]["gate4"]; i5 = gate_out["IWM"]["gate5"]["passed"]
    clears = bool(q4 and q5 and i4 and i5)
    log(f"  QQQ: gate4 {'PASS' if q4 else 'FAIL'}  gate5 {'PASS' if q5 else 'FAIL'}   |   IWM: gate4 {'PASS' if i4 else 'FAIL'}  gate5 {'PASS' if i5 else 'FAIL'}")
    log(f"  CLEARS BAR (pre-registered: BOTH legs pass 4 AND 5 at TYPICAL): {clears}")
    qg = gate_out["QQQ"]
    log(f"  headline (QQQ/TYPICAL/NEG_SHORT): Sharpe {qg['sharpe']:+.3f} CI[{qg['sharpe_ci'][0]:+.3f},{qg['sharpe_ci'][1]:+.3f}]  "
        f"PF {qg['pf']:.3f} CI[{qg['pf_ci'][0]:.3f},{qg['pf_ci'][1]:.3f}]  trades {qg['trades']}  weeks {qg['weeks']}")
    results["gate"] = dict(QQQ=dict(gate4=q4, gate5=q5), IWM=dict(gate4=i4, gate5=i5), clears_bar=clears,
                           headline=dict(sharpe=qg["sharpe"], sharpe_ci=qg["sharpe_ci"], pf=qg["pf"], pf_ci=qg["pf_ci"],
                                         trades=qg["trades"], weeks=qg["weeks"]))
    # persist
    cols = ["session", "prev_session", "kind", "start_utc", "end_utc", "w_btc", "mc_date", "btc0", "btc1", "eth0", "eth1", "stale_h_max",
            "W", "W_btc", "W_eth", "W_ew"] + [c for c in weeks.columns if any(c.startswith(p) for p in ("QQQ_", "IWM_", "IDX_"))]
    wk_out = weeks[cols].copy()
    for t in EQUITIES:
        _, g, n = arm_store[(t, GATE_SCENARIO, "NEG_SHORT")]
        wk_out[f"{t}_neg_short_gross"] = g
        wk_out[f"{t}_neg_short_net_typical"] = n
    wk_out.to_csv(TRADES_CSV, index=False)

    def _j(o):
        if isinstance(o, dict):
            return {str(k): _j(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [_j(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (pd.Timestamp, dt.datetime)):
            return o.isoformat()
        return o
    JSON_PATH.write_text(json.dumps(_j(results), indent=1))
    log(f"\nwrote {JSON_PATH}\nwrote {TRADES_CSV}\nelapsed {time.time()-t_start:.1f}s")
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"wrote {LOG_PATH}")


if __name__ == "__main__":
    main()
