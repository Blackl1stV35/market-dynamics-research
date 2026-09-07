#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
Order-Book Depth Imbalance Directional Signal -- full-rigor empirical test
=========================================================================

Angle 8: order-book-depth / short-horizon microstructure.  ENTIRELY untested in this
repo before today (verified: `grep -i "queue imbalance|bookDepth|order-book"` over
ROADMAP.md and SYNTHESIS.md returns zero hits; applications/horizon_orderflow and
applications/crypto_adverse_selection contain only stale __pycache__, no source).

LITERATURE
----------
[1] Martin D. Gould & Julius Bonart (2016), "Queue Imbalance as a One-Tick-Ahead Price
    Predictor in a Limit Order Book", Quantitative Finance.  arXiv:1512.03492.
    -> PREDICTIVE CLAIM.  I_gb = (n_b - n_a) / (n_b + n_a) in [-1, 1], the normalised
       difference between resting size at the best bid and the best ask.  They fit
       logit( P[next mid-price move is up] ) = f(I), report it is monotone increasing
       in I and near-symmetric about 0, and score it out-of-sample against a null.
       CRITICAL, DISCLOSED UP FRONT: their own headline finding is that the effect is
       STRONG for LARGE-tick instruments and MUCH WEAKER for small-tick ones.  BTCUSDT
       and ETHUSDT perps are effectively small-tick (BTC tick 0.10 on a ~1e5 price =
       1e-6 relative).  The source paper therefore PREDICTS A WEAK EFFECT HERE.  This
       test is a real test of a real published rule, not a replication of a setting the
       paper says should work.

[2] Byrd, Palaparthi, Hybinette & Balch (2020), "The Importance of Low Latency to Order
    Book Imbalance Trading Strategies".  arXiv:2006.08682.
    -> MECHANICAL ENTRY/EXIT PARAMETERISATION.  On the [0, 1] scale
       I = near-spread bid volume / total near-spread volume (I = 0.5 is a balanced
       book): ENTER LONG when I > 0.5 + H, ENTER SHORT when I < 0.5 - H, with H = 0.17;
       EXIT via a TRAILING STOP APPLIED TO THE INDICATOR I ITSELF (not to price) at
       distance D = 0.085.  DISCLOSED: H and D come from a pure ABIDES agent-based
       SIMULATION, not from real data, and that paper's actual central claim -- that
       profit depends on latency RANK among competing HFT agents -- is NOT testable from
       this desktop and is NOT represented here as replicated.  Only the I/H/D rule is
       carried over.

[3] Cont, Kukanov & Stoikov (2014), "The Price Impact of Order Book Events",
    J. Financial Econometrics 12(1):47-88.  arXiv:1011.6402.
    -> COMPARATOR / BENCHMARK.  OFI_k = sum over book events in bin k of
       e_n = 1{P^B_n >= P^B_{n-1}} q^B_n - 1{P^B_n <= P^B_{n-1}} q^B_{n-1}
           - 1{P^A_n <= P^A_{n-1}} q^A_n + 1{P^A_n >= P^A_{n-1}} q^A_{n-1},
       fitted as dP_k = beta * OFI_k + eps, beta ~ 1/AD.  Their reported R^2 is ~65% on
       10-second bins for US equities.

DATA (all real, all Binance's own public archive / public REST -- nothing simulated)
-----------------------------------------------------------------------------------
PRIMARY, fetched by this file:
  https://data.binance.vision/data/futures/um/daily/bookDepth/<SYM>/<SYM>-bookDepth-<D>.zip
  Verified live 2026-09-07: HTTP 200 continuously from 2023-01-01 through 2026-09-06.
  There is NO monthly rollup (2024-06 monthly 404s), so it is ~1340 daily zips/symbol at
  ~0.46-0.60 MB each.  Schema (downloaded and opened 2024-06-03 before writing a line of
  this file): columns timestamp,percentage,depth,notional; 28800 rows/day = 2880
  snapshots at ~30-second spacing x 10 bands; percentage in {-5,-4,-3,-2,-1,1,2,3,4,5};
  depth/notional are CUMULATIVE within the band (verified |-1| < |-2| < ... in the file).

  *** CRITICAL, DISCLOSED COARSENING ***  The tightest available band is +/-1%, NOT the
  touch, and the archive carries NO best-bid/best-ask queue sizes at all.  So the traded
  signal is necessarily
        I_t = bid_notional(-1%) / ( bid_notional(-1%) + ask_notional(+1%) )
  which is a MATERIALLY COARSER object than Gould-Bonart's n_b / n_a: on BTCUSDT a 1%
  band is ~1000 bp wide against a ~0.01 bp tick.  PRE-REGISTERED: +/-1% is PRIMARY,
  +/-2% is a SINGLE disclosed robustness arm, the other three bands are NOT swept.
  The size of this coarsening is MEASURED, not asserted -- see the bookTicker fidelity
  stage below.

FIDELITY CROSS-CHECK, fetched by this file (validation instrument, NOT the backtest):
  .../futures/um/daily/bookTicker/BTCUSDT/BTCUSDT-bookTicker-<D>.zip gives TRUE
  best_bid/ask price+qty at every top-of-book update.  Probed live 2026-09-07: 200 for
  2023-06-15 and 2023-12-01, 404 for 2024-05-01 / 2025-06-01 / 2026-06-01, so the window
  is under a year and is FAR too short for the rigor gate's own OOS breakdown.  It is
  used ONLY to (a) measure how well the coarsened +/-1% I tracks the TRUE top-of-book I,
  (b) run Gould-Bonart's logit on the TRUE touch imbalance, and (c) compute Cont et al.'s
  exact event-level OFI.  It never contributes a P&L number.

RETURN SERIES, fetched by this file:
  .../futures/um/monthly/klines/<SYM>/1m/<SYM>-1m-<YYYY-MM>.zip (~1.8 MB/month, verified
  200 for 2023-01 .. 2026-08, 404 for 2026-09).  The on-disk 1h bars in
  data/crypto_perpbasis are far too coarse for this horizon and are NOT used.

ZERO-FETCH TRADE-FLOW COMPARATOR, already on disk:
  data/crypto_lowcap/<SYM>_1m.npz carries open_ms, close, volume, taker_buy for BTCUSDT
  and ETHUSDT at 1-minute resolution, 2024-08-01 .. 2026-07-31 (1,051,200 rows, verified).
  taker_buy/volume - 0.5 is a genuine signed TRADE-flow imbalance = Cont et al.'s trade
  imbalance comparator, at zero download cost.

COSTS -- STATED UP FRONT AS THE CENTRAL RISK
--------------------------------------------
At problem7_statarb_perpbasis/results/cost_model.json's MEASURED rates the BTCUSDT perp
leg is ~6.25 bp one-way (5.0 bp VIP-0 taker + 1.25 bp Roll half-spread), so a round trip
costs ~12.5 bp.  A signal whose holding period is seconds-to-minutes must clear 12.5 bp
PER ROUND TRIP.  That is exactly the cost-per-reversal arithmetic that produced
problem7's pre-registered NO-GO on basis reversals, and it is reported here BEFORE any
headline P&L (see the "COST ARITHMETIC" block in the output).

RIGOR GATE (identical to the sibling FX project's, non-negotiable)
------------------------------------------------------------------
 1. Strictly causal.  Every fitted parameter uses only data available at decision time.
 2. Full real-data span, real costs, no cost-free headline number.
 3. OOS by CALENDAR YEAR (2023 / 2024 / 2025 / 2026) -- the bookDepth span is 3.7 years,
    so calendar years are available and are used (not quarters).
 4. 95% block-bootstrap CI on annualised Sharpe AND profit factor.  CONFIRMED-eligible
    only if BOTH CI lower bounds exclude breakeven: PF_lo > 1.0 AND Sharpe_lo > 0.
 5. Fluke-window check: drop the single best calendar year, must still clear gate 4.
 6. Explicit bug-class checks -- see BUG-CLASS CHECKS in the output.

REUSE DISCLOSURE
----------------
REUSED (adapted, same numerical semantics) from
  applications/crypto_prop_trading/paper_candidate_cointegration_pairs_rolling_refit.py:
    FEE_SOURCES / COST_SCENARIOS / leg_cost / block_bootstrap / by_year / summarise.
REUSED (pattern) from applications/problem7_statarb_perpbasis/cost_model.py:
    the data.binance.vision zip-fetch-and-parse loop (_zipcsv), and its MEASURED Roll
    half-spreads, consumed as data from results/cost_model.json.
BUILT FRESH: the entire bookDepth pipeline (there was no bookDepth puller anywhere in
    this repo), the bookTicker puller and event-level OFI, the Gould-Bonart logit
    scorer, the Byrd I-trailing-stop state machine, and every backtest engine below.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import io
import json
import math
import os
import pathlib
import sys
import time
import zipfile

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA_BD = ROOT / "data" / "crypto_bookdepth"
DATA_LC = ROOT / "data" / "crypto_lowcap"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_orderbook_imbalance"
RES.mkdir(parents=True, exist_ok=True)
DATA_BD.mkdir(parents=True, exist_ok=True)
LOG_PATH = RES / "orderbook_imbalance_log.txt"

_LOG: list[str] = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ------------------------------------------------------------------ pre-registration
SYMBOLS = ["BTCUSDT", "ETHUSDT"]
BD_START = "2023-01-01"          # first day the archive serves (2022-12-31 404s)
BD_END = "2026-08-31"            # last day covered by a monthly 1m kline file (2026-09 404s)
BAND_PRIMARY = 1                 # +/-1 %  PRE-REGISTERED PRIMARY
BAND_ROBUST = 2                  # +/-2 %  single disclosed robustness arm; 3/4/5 NOT swept
H_BYRD = 0.17                    # Byrd et al. entry threshold on the [0,1] scale
D_BYRD = 0.085                   # Byrd et al. trailing-stop distance, applied to I
EXEC_LAG_BARS = 1                # signal known at bar close t -> P&L is r_{t+1}
MIN_BARS_YEAR = 5000
BARS_PER_YEAR = 365 * 24 * 60    # 1-minute bars
BOOT_B = 5000
BOOT_L_DAYS = 5                  # moving-block length in TRADING DAYS (primary)
BOOT_L_ALT = (2, 10)
SEED = 20260907
BT_DAYS = {"BTCUSDT": ["2023-06-15", "2023-12-01"],
           "ETHUSDT": ["2023-06-15", "2023-12-01"]}

# ------------------------------------------------------------------ cost model / fees
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": (
        "https://www.binance.com/en/fee/futureFee is login-gated (empty table). VIP-0 "
        "USDT-M rates 0.0200% maker / 0.0500% taker are carried from this repo's "
        "problem7_statarb_perpbasis/cost_model.py constants (frozen 2026-08-06 against "
        "Binance's published schedule) and re-verified by this thread's funding-carry and "
        "cointegration candidates on 2026-09-07. DISCLOSED as secondary-source "
        "confirmation, not a direct scrape of the gated table."),
    "bnb_discount": "10% on USDM futures",
    "halfspread_source": (
        "applications/problem7_statarb_perpbasis/results/cost_model.json -- Roll (1984) "
        "effective half-spread per leg per venue, measured on 1-minute klines from 14 days "
        "spanning 2021-01..2023-03, floored at half a tick. Built 2026-08-06, consumed "
        "here as DATA, not re-estimated."),
    "note_single_leg": ("This candidate trades ONE leg (the USDT-M perp) directionally. "
                        "There is no spot leg and no borrow cost. Funding IS charged "
                        "whenever a position is open across a settlement stamp, from the "
                        "real settlement history in data/crypto_perpbasis/<SYM>_funding.csv."),
}
FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020

ASSUMED_NOTIONAL_USDT = 100_000   # per-side notional assumed; see PESSIMISTIC arm

COST_SCENARIOS = {
    "OPTIMISTIC": dict(fee=FEE_PERP_TAKER_BNB, hs_mult=0.5,
                       note="VIP-0 USDT-M taker with 10% BNB discount (0.045%), half the "
                            "measured Roll half-spread (Roll on 1m bars is an UPPER bound "
                            "on the quoted spread)."),
    "TYPICAL": dict(fee=FEE_PERP_TAKER, hs_mult=1.0,
                    note="VIP-0 USDT-M taker 0.050% + the measured Roll half-spread. "
                         "PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, hs_mult=2.0,
                        note="VIP-0 USDT-M taker 0.050% + 2x Roll half-spread, standing in "
                             "for market impact at 100k USDT per side."),
    "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, hs_mult=0.0,
                        note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT GATE-"
                             "ELIGIBLE: this is a threshold-crossing TAKER-entry signal and "
                             "a taker-entry signal cannot honestly claim maker fills. "
                             "Reported only as an absolute cost FLOOR."),
    "ZERO_COST": dict(fee=0.0, hs_mult=0.0,
                      note="DIAGNOSTIC ONLY, NEVER a headline: zero transaction cost (real "
                           "funding still charged). Its only purpose is to separate 'there "
                           "is a raw edge that costs eat' from 'there is no raw edge'."),
}
GATE_SCENARIO = "TYPICAL"
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}

VISION = "https://data.binance.vision/data"
_S = None


def sess():
    global _S
    if _S is None:
        import requests
        _S = requests.Session()
        _S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
    return _S


def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """One-way all-in cost of one unit of notional. REUSED from the cointegration file."""
    return fee + hs_mult * hs


# =====================================================================================
#                                    FETCH STAGE
# =====================================================================================
def _get(url: str, tries: int = 6):
    """GET with explicit 429/5xx backoff.

    NOTE (real incident, 2026-09-07): the first full bookDepth pull silently lost 24 days
    in one 200-day chunk because data.binance.vision started throttling at 12 workers and
    the original 4-try/short-sleep loop gave up and recorded them as "missing".  Missing
    days are a data-integrity problem, not a cosmetic one, so the backoff was lengthened
    AND a repair pass (repair_bookdepth) re-fetches anything still missing at low
    concurrency before the backtest is allowed to run.
    """
    s = sess()
    for k in range(tries):
        try:
            r = s.get(url, timeout=180)
            if r.status_code == 200:
                return r.content
            if r.status_code == 404:
                return None
            if r.status_code in (429, 418) or r.status_code >= 500:
                time.sleep(5.0 * (k + 1))
                continue
        except Exception:
            pass
        time.sleep(2.0 + 3.0 * k)
    return None


PCT_ORDER = np.array([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5], dtype=np.int64)


def _parse_bookdepth_day(blob: bytes):
    """-> (ts_ms[n], notional[n,10], depth[n,10]) with columns in PCT_ORDER order."""
    z = zipfile.ZipFile(io.BytesIO(blob))
    raw = z.read(z.namelist()[0])
    df = pd.read_csv(io.BytesIO(raw))
    if df.shape[0] == 0:
        return None
    pct = df["percentage"].to_numpy(np.int64)
    # BUG-CLASS GUARD (not an assumption): verify the file really is a clean 10-row tile
    # per snapshot in the canonical band order before using the fast reshape.
    if df.shape[0] % 10 == 0:
        P = pct.reshape(-1, 10)
        if np.array_equal(P, np.tile(PCT_ORDER, (P.shape[0], 1))):
            tsv = df["timestamp"].to_numpy()[::10]
            ts = pd.DatetimeIndex(pd.to_datetime(tsv, utc=True, format="mixed"))
            # UNIT BUG GUARD (the cointegration file was bitten by exactly this): force the
            # datetime unit explicitly instead of assuming ns and dividing by 1e6.
            ts_ms = np.asarray(ts.tz_convert("UTC").tz_localize(None)
                               .astype("datetime64[ms]").astype("int64"))
            no = df["notional"].to_numpy(np.float64).reshape(-1, 10)
            de = df["depth"].to_numpy(np.float64).reshape(-1, 10)
            return ts_ms, no, de
    # generic (slow) fallback: real pivot
    ts = pd.DatetimeIndex(pd.to_datetime(df["timestamp"], utc=True, format="mixed"))
    df = df.assign(_t=np.asarray(ts.tz_convert("UTC").tz_localize(None)
                                 .astype("datetime64[ms]").astype("int64")))
    pv_n = df.pivot_table(index="_t", columns="percentage", values="notional", aggfunc="last")
    pv_d = df.pivot_table(index="_t", columns="percentage", values="depth", aggfunc="last")
    pv_n = pv_n.reindex(columns=PCT_ORDER)
    pv_d = pv_d.reindex(columns=PCT_ORDER)
    ok = pv_n.notna().all(axis=1).to_numpy() & pv_d.notna().all(axis=1).to_numpy()
    return (pv_n.index.to_numpy(np.int64)[ok], pv_n.to_numpy(np.float64)[ok],
            pv_d.to_numpy(np.float64)[ok])


def fetch_bookdepth(sym: str, start: str, end: str, workers: int = 12, force: bool = False):
    out = DATA_BD / f"{sym}_bookdepth.npz"
    if out.exists() and not force:
        log(f"  [cache] {out.name} exists, skipping fetch")
        return out
    days = pd.date_range(start, end, freq="D").strftime("%Y-%m-%d").tolist()
    log(f"  fetching bookDepth {sym}: {len(days)} daily zips {start}..{end} "
        f"({workers} workers)")
    base = f"{VISION}/futures/um/daily/bookDepth/{sym}"
    res: dict[str, tuple] = {}
    miss: list[str] = []
    t0 = time.time()
    done = 0

    def work(d):
        b = _get(f"{base}/{sym}-bookDepth-{d}.zip")
        if b is None:
            return d, None
        try:
            return d, _parse_bookdepth_day(b)
        except Exception as e:
            return d, {"ERR": repr(e)}

    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        for d, r in ex.map(work, days):
            done += 1
            if r is None or isinstance(r, dict):
                miss.append(d)
            else:
                res[d] = r
            if done % 200 == 0:
                log(f"    .. {done}/{len(days)} days, {len(miss)} missing, "
                    f"{time.time()-t0:.0f}s")
    keys = sorted(res)
    ts = np.concatenate([res[k][0] for k in keys])
    no = np.concatenate([res[k][1] for k in keys])
    de = np.concatenate([res[k][2] for k in keys])
    o = np.argsort(ts, kind="stable")
    ts, no, de = ts[o], no[o], de[o]
    u, iu = np.unique(ts, return_index=True)
    ts, no, de = ts[iu], no[iu], de[iu]
    np.savez_compressed(
        out, ts_ms=ts,
        bid1=no[:, 4], ask1=no[:, 5], bid2=no[:, 3], ask2=no[:, 6],
        bid1_qty=de[:, 4], ask1_qty=de[:, 5],
        missing_days=np.array(miss, dtype=object), n_days=len(keys))
    log(f"  saved {out.name}: {ts.size} snapshots, {len(keys)} days, "
        f"{len(miss)} missing days, {time.time()-t0:.0f}s")
    return out


def repair_bookdepth(sym: str, workers: int = 3, rounds: int = 3):
    """Re-fetch any day the main pull recorded as missing, at low concurrency, and merge."""
    out = DATA_BD / f"{sym}_bookdepth.npz"
    if not out.exists():
        return
    for rd in range(rounds):
        z = np.load(out, allow_pickle=True)
        miss = [str(x) for x in z["missing_days"]]
        # a 404 is a genuine archive gap, not a throttle -- separate them so we do not
        # retry forever on days Binance simply never published
        miss = [m for m in miss if not m.startswith("!")]
        if not miss:
            log(f"  repair {sym}: no missing days")
            return
        log(f"  repair {sym} round {rd+1}: retrying {len(miss)} missing days "
            f"({workers} workers)")
        base = f"{VISION}/futures/um/daily/bookDepth/{sym}"
        got, still = {}, []

        def work(d):
            b = _get(f"{base}/{sym}-bookDepth-{d}.zip")
            if b is None:
                # distinguish a real 404 from a throttle by one clean HEAD
                try:
                    code = sess().head(f"{base}/{sym}-bookDepth-{d}.zip", timeout=60).status_code
                except Exception:
                    code = 0
                return d, ("404" if code == 404 else None)
            try:
                return d, _parse_bookdepth_day(b)
            except Exception:
                return d, None

        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            for d, r in ex.map(work, miss):
                if isinstance(r, tuple) and len(r) == 3:
                    got[d] = r
                elif r == "404":
                    still.append("!" + d)          # permanent archive gap
                else:
                    still.append(d)
        if got:
            ts = np.concatenate([z["ts_ms"]] + [got[k][0] for k in sorted(got)])
            b1 = np.concatenate([z["bid1"]] + [got[k][1][:, 4] for k in sorted(got)])
            a1 = np.concatenate([z["ask1"]] + [got[k][1][:, 5] for k in sorted(got)])
            b2 = np.concatenate([z["bid2"]] + [got[k][1][:, 3] for k in sorted(got)])
            a2 = np.concatenate([z["ask2"]] + [got[k][1][:, 6] for k in sorted(got)])
            bq = np.concatenate([z["bid1_qty"]] + [got[k][2][:, 4] for k in sorted(got)])
            aq = np.concatenate([z["ask1_qty"]] + [got[k][2][:, 5] for k in sorted(got)])
            o = np.argsort(ts, kind="stable")
            ts = ts[o]
            _, iu = np.unique(ts, return_index=True)
            sel = o[iu]
            np.savez_compressed(
                out, ts_ms=ts[iu], bid1=b1[sel], ask1=a1[sel], bid2=b2[sel], ask2=a2[sel],
                bid1_qty=bq[sel], ask1_qty=aq[sel],
                missing_days=np.array(still, dtype=object),
                n_days=int(z["n_days"]) + len(got))
            log(f"    repaired {len(got)} days, {len(still)} still missing "
                f"({sum(1 for s in still if s.startswith('!'))} are genuine 404s)")
        else:
            log(f"    repaired 0 days, {len(still)} still missing")
            if all(s.startswith("!") for s in still):
                return
        time.sleep(5)


KL_COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time",
           "quote_volume", "count", "taker_buy_volume", "taker_buy_quote_volume", "ignore"]


def _parse_klines(blob: bytes):
    z = zipfile.ZipFile(io.BytesIO(blob))
    raw = z.read(z.namelist()[0])
    head = raw[:64].decode("utf8", "ignore")
    hdr = 0 if head[:1].isdigit() else "infer"
    df = pd.read_csv(io.BytesIO(raw), header=hdr, names=(KL_COLS if hdr == 0 else None))
    df.columns = [str(c).strip() for c in df.columns]
    return df


def fetch_klines(sym: str, start: str, end: str, force: bool = False):
    out = DATA_BD / f"{sym}_perp_1m.npz"
    if out.exists() and not force:
        log(f"  [cache] {out.name} exists, skipping fetch")
        return out
    months = pd.date_range(start, end, freq="MS").strftime("%Y-%m").tolist()
    log(f"  fetching 1m futures klines {sym}: {len(months)} monthly zips")
    base = f"{VISION}/futures/um/monthly/klines/{sym}/1m"

    def work(m):
        b = _get(f"{base}/{sym}-1m-{m}.zip")
        return m, (None if b is None else _parse_klines(b))

    frames = {}
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for m, df in ex.map(work, months):
            if df is None:
                log(f"    MISSING month {m}")
            else:
                frames[m] = df
    df = pd.concat([frames[m] for m in sorted(frames)], ignore_index=True)
    ot = df["open_time"].to_numpy(np.int64)
    # Binance switched some futures kline files to MICROSECOND open_time. Detect, do not assume.
    if ot.max() > 3e15:
        ot = ot // 1000
    o = np.argsort(ot, kind="stable")
    ot = ot[o]
    keep = np.concatenate([[True], np.diff(ot) > 0])
    np.savez_compressed(
        out, open_ms=ot[keep],
        open=df["open"].to_numpy(np.float64)[o][keep],
        high=df["high"].to_numpy(np.float64)[o][keep],
        low=df["low"].to_numpy(np.float64)[o][keep],
        close=df["close"].to_numpy(np.float64)[o][keep],
        volume=df["volume"].to_numpy(np.float64)[o][keep],
        taker_buy=df["taker_buy_volume"].to_numpy(np.float64)[o][keep],
        count=df["count"].to_numpy(np.float64)[o][keep])
    log(f"  saved {out.name}: {int(keep.sum())} 1m bars")
    return out


def fetch_bookticker_day(sym: str, day: str) -> pathlib.Path | None:
    """Reduce ONE bookTicker day to the aggregates the fidelity stage needs.

    Kept deliberately small: the raw file is ~200 MB zipped / ~1 GB raw, so it is parsed
    once, reduced, and thrown away.  Saves: (a) true touch imbalance sampled to a 1s grid,
    (b) event-level Cont OFI + mid price binned to 1s.
    """
    out = DATA_BD / f"{sym}_bookticker_{day}.npz"
    if out.exists():
        return out
    url = f"{VISION}/futures/um/daily/bookTicker/{sym}/{sym}-bookTicker-{day}.zip"
    log(f"  fetching bookTicker {sym} {day} (large, ~200 MB)")
    b = _get(url)
    if b is None:
        log(f"    404/failed: {url}")
        return None
    z = zipfile.ZipFile(io.BytesIO(b))
    nm = z.namelist()[0]
    with z.open(nm) as fh:                      # peek only; never decompress the whole file
        head = fh.readline().decode("utf8", "ignore")
    has_hdr = not head.split(",")[0].strip().lstrip("-").isdigit()
    names = ["update_id", "best_bid_price", "best_bid_qty", "best_ask_price",
             "best_ask_qty", "transaction_time", "event_time"]
    hdr_names = [c.strip() for c in head.strip().split(",")] if has_hdr else names
    log(f"    bookTicker columns: {hdr_names}")
    tcol = "transaction_time" if "transaction_time" in hdr_names else "event_time"
    use = ["best_bid_price", "best_bid_qty", "best_ask_price", "best_ask_qty", tcol]
    assert all(c in hdr_names for c in use), f"unexpected bookTicker schema: {hdr_names}"
    # STREAM from the zip member (a ~1 GB raw CSV on a 7 GB laptop; z.read() would hold the
    # whole thing plus a BytesIO copy plus the frame).
    with z.open(nm) as fh:
        df = pd.read_csv(fh, header=(0 if has_hdr else None),
                         names=(None if has_hdr else names), usecols=use,
                         dtype={c: np.float64 for c in use[:4]})
    del b, z
    df.columns = [str(c).strip() for c in df.columns]
    t = df[tcol].to_numpy(np.int64)
    if t.max() > 3e15:
        t = t // 1000
    pb = df["best_bid_price"].to_numpy(np.float64)
    qb = df["best_bid_qty"].to_numpy(np.float64)
    pa = df["best_ask_price"].to_numpy(np.float64)
    qa = df["best_ask_qty"].to_numpy(np.float64)
    del df
    o = np.argsort(t, kind="stable")
    t, pb, qb, pa, qa = t[o], pb[o], qb[o], pa[o], qa[o]
    ok = np.isfinite(pb) & np.isfinite(pa) & (pb > 0) & (pa > pb)
    t, pb, qb, pa, qa = t[ok], pb[ok], qb[ok], pa[ok], qa[ok]
    mid = 0.5 * (pb + pa)
    # ---- Cont, Kukanov & Stoikov (2014) event-level OFI, exactly as in eq. for e_n
    e = (np.where(pb[1:] >= pb[:-1], qb[1:], 0.0)
         - np.where(pb[1:] <= pb[:-1], qb[:-1], 0.0)
         - np.where(pa[1:] <= pa[:-1], qa[1:], 0.0)
         + np.where(pa[1:] >= pa[:-1], qa[:-1], 0.0))
    # ---- 1-second grid: last observation in each second (as-of BACKWARD by construction)
    sec = t // 1000
    last = np.concatenate([np.diff(sec) > 0, [True]])
    g_sec = sec[last]
    g_qb, g_qa, g_mid = qb[last], qa[last], mid[last]
    # OFI summed into the same 1s buckets (e[i] belongs to the second of event i+1)
    sec_e = sec[1:]
    uu, inv = np.unique(sec_e, return_inverse=True)
    ofi = np.zeros(uu.size)
    np.add.at(ofi, inv, e)
    cnt = np.zeros(uu.size)
    np.add.at(cnt, inv, 1.0)
    np.savez_compressed(out, sec=g_sec, qb=g_qb, qa=g_qa, mid=g_mid,
                        ofi_sec=uu, ofi=ofi, ofi_n=cnt,
                        avg_depth=float(np.mean(0.5 * (qb + qa))), n_events=int(t.size))
    log(f"    saved {out.name}: {t.size} events -> {g_sec.size} 1s grid points")
    return out


def fetch_funding_extension(sym: str):
    """Top up data/crypto_perpbasis/<SYM>_funding.csv past its last stamp.

    The on-disk real settlement history ends 2026-07-31 but the bookDepth span runs to
    2026-08-31.  Rather than silently dropping a month (or, worse, assuming zero funding),
    pull the missing settlements from Binance's own public /fapi/v1/fundingRate.
    """
    p = ROOT / "data" / "crypto_perpbasis" / f"{sym}_funding.csv"
    df = pd.read_csv(p)
    last = int(df["funding_time_ms"].max())
    end_ms = int(pd.Timestamp(BD_END, tz="UTC").value // 1_000_000) + 86_400_000
    if last >= end_ms - 8 * 3_600_000:
        return 0
    rows = []
    cur = last + 1
    s = sess()
    while cur < end_ms:
        r = s.get("https://fapi.binance.com/fapi/v1/fundingRate",
                  params={"symbol": sym, "startTime": cur, "endTime": end_ms, "limit": 1000},
                  timeout=60)
        j = r.json()
        if not isinstance(j, list) or not j:
            break
        for x in j:
            rows.append((int(x["fundingTime"]), float(x["fundingRate"])))
        cur = int(j[-1]["fundingTime"]) + 1
        time.sleep(0.2)
    if not rows:
        return 0
    add = pd.DataFrame(rows, columns=["funding_time_ms", "funding_rate"])
    add["funding_time_utc"] = pd.to_datetime(add["funding_time_ms"], unit="ms", utc=True
                                             ).astype(str)
    out = pd.concat([df, add[df.columns]], ignore_index=True).drop_duplicates(
        "funding_time_ms").sort_values("funding_time_ms")
    out.to_csv(p, index=False)
    log(f"  funding {sym}: appended {len(rows)} real settlements, now ends "
        f"{pd.Timestamp(int(out['funding_time_ms'].max()), unit='ms', tz='UTC')}")
    return len(rows)


def stage_fetch(force: bool = False):
    log("=" * 100)
    log("FETCH STAGE -- real Binance public archive (data.binance.vision)")
    log("=" * 100)
    for s in SYMBOLS:
        try:
            fetch_funding_extension(s)
        except Exception as e:
            log(f"  funding extension {s} FAILED: {e!r}")
    for s in SYMBOLS:
        fetch_klines(s, BD_START, BD_END, force=force)
    for s in SYMBOLS:
        fetch_bookdepth(s, BD_START, BD_END, force=force)
        repair_bookdepth(s)
    for s in SYMBOLS:
        for d in BT_DAYS[s]:
            try:
                fetch_bookticker_day(s, d)
            except Exception as e:
                log(f"    bookTicker {s} {d} FAILED: {e!r}")
    log("FETCH STAGE done")


# =====================================================================================
#                              LOAD + ALIGN (strictly causal)
# =====================================================================================
MAX_STALE_MS = 120_000     # a bar whose newest depth snapshot is >2 min old is UNUSABLE
MIN_ms = 60_000


def load_symbol(sym: str) -> dict:
    bd = np.load(DATA_BD / f"{sym}_bookdepth.npz", allow_pickle=True)
    kl = np.load(DATA_BD / f"{sym}_perp_1m.npz")
    ot = kl["open_ms"].astype(np.int64)
    close = kl["close"].astype(np.float64)
    lo, hi = (int(pd.Timestamp(BD_START, tz="UTC").value // 1_000_000),
              int(pd.Timestamp(BD_END, tz="UTC").value // 1_000_000) + 86_400_000)
    m = (ot >= lo) & (ot < hi)
    ot, close = ot[m], close[m]
    bar_close_ms = ot + MIN_ms

    snap_ts = bd["ts_ms"].astype(np.int64)
    b1, a1 = bd["bid1"].astype(np.float64), bd["ask1"].astype(np.float64)
    b2, a2 = bd["bid2"].astype(np.float64), bd["ask2"].astype(np.float64)

    # -------- AS-OF BACKWARD JOIN.  searchsorted(..., "right") - 1 takes the newest
    # snapshot at or BEFORE the bar close.  A nearest-neighbour join would grab the
    # 00:01:02 snapshot for the 00:01:00 bar close and leak 2 seconds of the future --
    # this is the single most dangerous look-ahead in this design and is why the join is
    # written this way and asserted below.
    j = np.searchsorted(snap_ts, bar_close_ms, side="right") - 1
    good = j >= 0
    jj = np.where(good, j, 0)
    stale = bar_close_ms - snap_ts[jj]
    assert stale[good].min() >= 0, "AS-OF JOIN LEAK: a snapshot later than the bar close"
    valid = good & (stale <= MAX_STALE_MS)

    with np.errstate(invalid="ignore", divide="ignore"):
        I1 = b1[jj] / (b1[jj] + a1[jj])
        I2 = b2[jj] / (b2[jj] + a2[jj])
    valid &= np.isfinite(I1) & np.isfinite(I2)

    # returns: r[t] = close[t+1]/close[t] - 1, only where bars are adjacent minutes
    r_next = np.full(ot.size, np.nan)
    adj = np.diff(ot) == MIN_ms
    r_next[:-1] = np.where(adj, close[1:] / close[:-1] - 1.0, np.nan)
    # one further bar of adjacency is needed for the EXTRA-LAG robustness arm
    r_next2 = np.full(ot.size, np.nan)
    r_next2[:-2] = np.where(adj[:-1] & adj[1:], close[2:] / close[1:-1] - 1.0, np.nan)

    # real funding settlements -> the bar whose [open, close) interval contains the stamp
    f = pd.read_csv(ROOT / "data" / "crypto_perpbasis" / f"{sym}_funding.csv")
    ft = f["funding_time_ms"].to_numpy(np.int64)
    fr = f["funding_rate"].to_numpy(np.float64)
    fund = np.zeros(ot.size)
    k = np.searchsorted(ot, ft, side="right") - 1
    okf = (k >= 0) & (k < ot.size) & (ft >= ot[np.clip(k, 0, ot.size - 1)]) & \
          (ft < ot[np.clip(k, 0, ot.size - 1)] + MIN_ms)
    np.add.at(fund, k[okf], fr[okf])
    # OFF-BY-ONE FIX (bug-class [OFF-BY-ONE], found by re-deriving the holding interval, not
    # by inspection of results): pos[t] is decided at close_t and HELD over
    # (close_t, close_{t+1}] = (ot[t]+60s, ot[t+1]+60s].  A settlement stamped inside bar
    # k (i.e. ot[k] <= F < ot[k]+60s) therefore falls in the holding interval of pos[k-1],
    # NOT pos[k].  Charging fund[t] against pos[t] would bill the WRONG minute's position.
    fund_hold = np.concatenate([fund[1:], [0.0]])

    day = (bar_close_ms // 86_400_000).astype(np.int64)
    year = pd.to_datetime(bar_close_ms, unit="ms", utc=True).year.to_numpy()

    return dict(sym=sym, ot=ot, close=close, bar_close_ms=bar_close_ms,
                I1=I1, I2=I2, valid=valid, stale=stale, r_next=r_next, r_next2=r_next2,
                fund=fund_hold, fund_raw=fund, day=day, year=year, n_snap=int(snap_ts.size),
                n_funding=int(okf.sum()), snap_ts=snap_ts,
                snap_I1=b1 / (b1 + a1), snap_I2=b2 / (b2 + a2),
                missing_days=list(bd["missing_days"]) if "missing_days" in bd else [])


def load_costs() -> dict:
    j = json.loads(COST_JSON.read_text())
    return {s: float(j["per_symbol"][s]["hs_perp_used"]) for s in SYMBOLS}


# =====================================================================================
#                       BYRD et al. STATE MACHINE  (trailing stop on I)
# =====================================================================================
def byrd_positions(I: np.ndarray, valid: np.ndarray, tradable: np.ndarray,
                   H: float = H_BYRD, D: float = D_BYRD):
    """Position path from Byrd et al.'s rule.

    ENTER LONG  when I > 0.5 + H ; ENTER SHORT when I < 0.5 - H.
    EXIT via a TRAILING STOP ON THE INDICATOR I ITSELF (NOT on price): while long, track
    the running MAX of I since entry and exit when I falls D below it; while short, track
    the running MIN and exit when I rises D above it.

    BUG-CLASS NOTE 1: mis-implementing this as a PRICE stop is the obvious trap; there is
    no price variable anywhere in this function -- it sees only I.  Self-test [T2] fires a
    -50% price bar at it and asserts the position survives.

    BUG-CLASS NOTE 2 (found by self-test [T1]/[T5], not by eyeballing output): the first
    draft allowed a stop-out and a fresh entry ON THE SAME BAR.  Because a trailing stop
    typically fires while I is still on the far side of 0.5+H, that silently re-entered
    immediately, made the trailing stop a no-op reference reset, and minted phantom
    zero-turnover "trades" that were nevertheless each charged a 2*k1 round trip in the
    trade-level books -- breaking the bar/trade P&L partition.  A stop-out now takes the
    position FLAT for that bar; the earliest re-entry is the NEXT bar.  As a side effect
    there are no same-bar flips, so every trade is exactly one open + one close.
    """
    n = I.size
    pos = np.zeros(n, np.int8)
    trades = []          # (entry_idx, exit_idx_inclusive, side)
    cur = 0
    ref = 0.0
    ent = -1
    lo, hi = 0.5 - H, 0.5 + H
    for t in range(n):
        if not tradable[t]:
            if cur != 0:
                trades.append((ent, t - 1, cur))
                cur = 0
            pos[t] = 0
            continue
        if not valid[t]:
            pos[t] = cur                      # hold; the indicator simply did not update
            continue
        x = I[t]
        stopped = False
        if cur == 1:
            if x > ref:
                ref = x
            if x < ref - D:
                trades.append((ent, t - 1, cur))
                cur, stopped = 0, True
        elif cur == -1:
            if x < ref:
                ref = x
            if x > ref + D:
                trades.append((ent, t - 1, cur))
                cur, stopped = 0, True
        if cur == 0 and not stopped:
            if x > hi:
                cur, ref, ent = 1, x, t
            elif x < lo:
                cur, ref, ent = -1, x, t
        pos[t] = cur
    if cur != 0:
        trades.append((ent, n - 1, cur))
    return pos, trades


# =====================================================================================
#                                   P&L ENGINE
# =====================================================================================
def run_arm(d: dict, pos: np.ndarray, trades, hs: float, scenario: str,
            use_lag2: bool = False):
    """Apply one cost scenario to a fixed position path.

    net_t = pos_t * r_{t+1}  -  |pos_t - pos_{t-1}| * k1  -  pos_t * funding_t
    Funding sign: a POSITIVE funding rate means LONGS PAY SHORTS, hence -pos*f.
    """
    sc = COST_SCENARIOS[scenario]
    k1 = leg_cost(sc["fee"], hs, sc["hs_mult"])
    # EXTRA-LAG ARM: same decision at close_t, but the fill happens one bar later, so the
    # P&L is r_next2[t] = close_{t+2}/close_{t+1} - 1.  The POSITION IS NOT ALSO SHIFTED --
    # doing both (an easy mistake, and one this file made in its first draft) would be a
    # two-bar lag masquerading as a one-bar one.
    r = d["r_next2"] if use_lag2 else d["r_next"]
    p = pos.astype(np.float64)
    ok = np.isfinite(r)
    p = np.where(ok, p, 0.0)
    dpos = np.abs(np.diff(np.concatenate([[0.0], p])))
    gross = p * np.where(ok, r, 0.0)
    fcost = p * d["fund"]
    tcost = dpos * k1
    net = gross - tcost - fcost
    return dict(net=net, gross=gross, tcost=tcost, fcost=fcost, k1=k1,
                pos=p, turnover=dpos, net_ex_cost=gross - fcost)


def trade_pnl(res: dict, trades, d: dict):
    """Per-trade net P&L, entry-day-stamped.

    EXACT PARTITION of the bar-level net series.  For a run [s, e] holding side p:
        trade_net = sum_{t=s..e}(gross_t - funding_t)  -  k1 (opening)  -  k1 (closing)
    The two k1 legs are the OPEN half of the turnover at bar s and the CLOSE half of the
    turnover at bar e+1.  byrd_positions() cannot produce a same-bar flip, so every trade
    is exactly one open + one close and sum(trade_net) == sum(bar net) to within the single
    unclosed final leg -- asserted at run time and in self-test [T5].
    """
    cs = np.concatenate([[0.0], np.cumsum(res["net_ex_cost"])])
    k1 = res["k1"]
    out = []
    for (s, e, side) in trades:
        if e < s:
            continue
        out.append((s, e, side, float(cs[e + 1] - cs[s] - 2.0 * k1), e - s + 1))
    return out


def aggregate(d: dict, res: dict, tpnl):
    """Per-UTC-day aggregates sufficient for Sharpe and PF under block resampling."""
    day = d["day"]
    ok = np.isfinite(d["r_next"])
    ud, inv = np.unique(day[ok], return_inverse=True)
    net = res["net"][ok]
    n = np.zeros(ud.size)
    s = np.zeros(ud.size)
    q = np.zeros(ud.size)
    np.add.at(n, inv, 1.0)
    np.add.at(s, inv, net)
    np.add.at(q, inv, net * net)
    pos_ = np.zeros(ud.size)
    neg_ = np.zeros(ud.size)
    ntr = np.zeros(ud.size)
    if tpnl:
        tday = np.array([day[t[0]] for t in tpnl])
        tval = np.array([t[3] for t in tpnl])
        idx = pd.Index(ud).get_indexer(tday)
        keep = idx >= 0
        np.add.at(pos_, idx[keep], np.maximum(tval[keep], 0.0))
        np.add.at(neg_, idx[keep], -np.minimum(tval[keep], 0.0))
        np.add.at(ntr, idx[keep], 1.0)
    yr = pd.to_datetime(ud * 86_400_000, unit="ms", utc=True).year.to_numpy()
    return dict(ud=ud, n=n, s=s, q=q, pos=pos_, neg=neg_, ntr=ntr, yr=yr)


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
    return float(sh), float(pf), float(m * BARS_PER_YEAR)


def block_bootstrap(a, L=BOOT_L_DAYS, B=BOOT_B, seed=SEED):
    """Moving-block bootstrap over CALENDAR DAYS. REUSED (weeks->days) from the
    cointegration candidate's block_bootstrap."""
    W = a["n"].size
    if W < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(W / L))
    out_sh = np.empty(B)
    out_pf = np.empty(B)
    off = np.arange(L)
    CH = 250
    for i0 in range(0, B, CH):
        b = min(CH, B - i0)
        starts = rng.integers(0, W - L + 1, size=(b, nb))
        idx = (starts[:, :, None] + off[None, None, :]).reshape(b, -1)[:, :W]
        n, s, q = a["n"][idx], a["s"][idx], a["q"][idx]
        p, g = a["pos"][idx], a["neg"][idx]
        N = n.sum(1)
        m = s.sum(1) / N
        v = q.sum(1) / N - m * m
        with np.errstate(invalid="ignore", divide="ignore"):
            out_sh[i0:i0 + b] = m / np.sqrt(v) * np.sqrt(BARS_PER_YEAR)
            out_pf[i0:i0 + b] = p.sum(1) / g.sum(1)
    sh = out_sh[np.isfinite(out_sh)]
    pf = out_pf[np.isfinite(out_pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def by_year(a):
    out = {}
    for y in sorted(set(a["yr"].tolist())):
        i = np.flatnonzero(a["yr"] == y)
        sh, pf, ann = sharpe_pf(a, i)
        out[int(y)] = dict(days=int(i.size), bars=int(a["n"][i].sum()),
                           trades=int(a["ntr"][i].sum()), pnl=float(a["s"][i].sum()),
                           sharpe=sh, pf=pf, ann_return=ann)
    return out


def summarise(a, label, L=BOOT_L_DAYS, quiet=False, extra=None):
    sh, pf, ann = sharpe_pf(a)
    sl, shh, pl, ph = block_bootstrap(a, L)
    out = dict(label=label, days=int(a["n"].size), bars=int(a["n"].sum()),
               trades=int(a["ntr"].sum()), total_pnl=float(a["s"].sum()),
               sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               ann_return=ann, by_year=by_year(a),
               gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
    if extra:
        out.update(extra)
    if not quiet:
        log(f"  {label:52s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  "
            f"PF {pf:6.4f} CI[{pl:.4f},{ph:.4f}]  trades {int(a['ntr'].sum()):7d}  "
            f"annR {ann*100:+8.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out


def drop_best_year(a):
    yrs = sorted(set(a["yr"].tolist()))
    best, bestpnl = None, -np.inf
    for y in yrs:
        i = a["yr"] == y
        v = a["s"][i].sum()
        if v > bestpnl:
            best, bestpnl = y, v
    keep = np.flatnonzero(a["yr"] != best)
    b = {k: (v[keep] if isinstance(v, np.ndarray) and v.size == a["n"].size else v)
         for k, v in a.items()}
    return int(best), float(bestpnl), b


# =====================================================================================
#                 GOULD & BONART (2016) logit scorer -- causal, OOS
# =====================================================================================
def fit_logit(X: np.ndarray, y: np.ndarray, iters: int = 60):
    """Newton-IRLS logistic regression on [1, X...]. Small, fast, no statsmodels dep."""
    A = np.column_stack([np.ones(X.shape[0]), X])
    b = np.zeros(A.shape[1])
    for _ in range(iters):
        z = A @ b
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        w = np.maximum(p * (1 - p), 1e-9)
        g = A.T @ (y - p)
        Hm = (A * w[:, None]).T @ A
        try:
            step = np.linalg.solve(Hm + 1e-10 * np.eye(A.shape[1]), g)
        except np.linalg.LinAlgError:
            break
        b = b + step
        if np.max(np.abs(step)) < 1e-10:
            break
    return b


def logit_p(b, X):
    A = np.column_stack([np.ones(X.shape[0]), X])
    return 1.0 / (1.0 + np.exp(-np.clip(A @ b, -30, 30)))


def auc(y, s):
    """Mann-Whitney AUC with average ranks for ties.

    BUG-CLASS NOTE (caught by self-test [T8], which was written only AFTER an independent
    check against sklearn showed the first version returning 0.4988 for a PERFECT
    predictor): the first implementation did `y = y[o]` -- reordering the labels into
    score order -- and then indexed a rank vector that had been scattered back into the
    ORIGINAL order with that reordered label mask.  The two orders silently disagreed and
    every AUC came out at ~0.5, which would have been reported as "no predictive power"
    for a signal that in fact has some.  y is now never reordered.
    """
    from scipy.stats import rankdata
    y = np.asarray(y, float)
    n1 = float(y.sum())
    n0 = float(y.size - n1)
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rankdata(np.asarray(s, float), method="average")      # ORIGINAL order
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def lead_lag_profile(d: dict, key: str = "I1", K: int = 10):
    """corr( I_t , r_{t+k} ) for k = -K..K.  r_{t+k} = close_{t+k+1}/close_{t+k} - 1.

    THE LEAK DETECTOR.  k = 0 is the one-step-ahead FORECAST the strategy trades; k < 0 is
    the PAST (depth reacting to price, which is expected and large); k > 0 is further into
    the future.  A genuine microstructure effect gives a large negative-k reaction plus a
    small positive k = 0 that DECAYS smoothly.  A look-ahead join instead produces an
    anomalous spike at k = 0 or a positive-k plateau that does not decay -- neither of
    which any real predictor produces.
    """
    I = d[key]
    r = d["r_next"]
    base = d["valid"] & np.isfinite(I)
    x = np.where(base, I, np.nan)
    out = {}
    for k in range(-K, K + 1):
        rk = np.roll(r, -k)
        if k > 0:
            rk[-k:] = np.nan
        elif k < 0:
            rk[:(-k)] = np.nan
        m = np.isfinite(x) & np.isfinite(rk)
        if m.sum() < 1000:
            continue
        out[k] = float(np.corrcoef(x[m], rk[m])[0, 1])
    return out


def gould_bonart(d: dict, key: str = "I1"):
    """logit( P[next mid move is UP] ) = a + b*I_gb,  I_gb = 2I-1 in [-1,1].

    STRICTLY CAUSAL, EXPANDING WINDOW: the model scored on calendar year Y is fitted only
    on data strictly before year Y.  Scored against a null (the training-window base rate)
    by out-of-sample log-loss, plus AUC and the nonparametric decile curve that
    Gould & Bonart's monotonicity claim is about.
    """
    r = d["r_next"]
    ok = d["valid"] & np.isfinite(r) & (r != 0.0)
    I = d[key][ok]
    y = (r[ok] > 0).astype(float)
    yr = d["year"][ok]
    Igb = 2.0 * I - 1.0
    res = {"n": int(ok.sum()), "base_rate_up": float(y.mean()), "years": {}}
    years = sorted(set(yr.tolist()))
    for Y in years[1:]:
        tr = yr < Y
        te = yr == Y
        if tr.sum() < 50_000 or te.sum() < 10_000:
            continue
        b = fit_logit(Igb[tr][:, None], y[tr])
        p = logit_p(b, Igb[te][:, None])
        p0 = float(y[tr].mean())
        eps = 1e-12
        ll = float(-np.mean(y[te] * np.log(p + eps) + (1 - y[te]) * np.log(1 - p + eps)))
        ll0 = float(-np.mean(y[te] * np.log(p0 + eps) + (1 - y[te]) * np.log(1 - p0 + eps)))
        res["years"][int(Y)] = dict(
            n_train=int(tr.sum()), n_test=int(te.sum()), coef_intercept=float(b[0]),
            coef_I=float(b[1]), logloss=ll, logloss_null=ll0,
            mcfadden_r2_oos=float(1 - ll / ll0), auc_oos=auc(y[te], p),
            pred_range=[float(p.min()), float(p.max())])
    # nonparametric decile curve (full sample, descriptive only)
    qs = np.quantile(I, np.linspace(0, 1, 11))
    qs[0] -= 1e-9
    qs[-1] += 1e-9
    bin_ = np.clip(np.digitize(I, qs[1:-1]), 0, 9)
    cur = []
    for k in range(10):
        m = bin_ == k
        cur.append(dict(bin=k, n=int(m.sum()), I_mean=float(I[m].mean()) if m.any() else np.nan,
                        p_up=float(y[m].mean()) if m.any() else np.nan))
    res["decile_curve"] = cur
    # per-year top-minus-bottom-decile spread: does the SIGN of the effect hold every year,
    # or is a pooled positive number hiding a year in which it inverts?
    per_year = {}
    for Y in years:
        mY = yr == Y
        if mY.sum() < 10_000:
            continue
        qy = np.quantile(I[mY], [0.1, 0.9])
        bot = y[mY][I[mY] <= qy[0]]
        top = y[mY][I[mY] >= qy[1]]
        per_year[int(Y)] = dict(n=int(mY.sum()), p_up_bottom=float(bot.mean()),
                                p_up_top=float(top.mean()),
                                spread=float(top.mean() - bot.mean()))
    res["per_year_decile_spread"] = per_year
    mono = all(cur[k]["p_up"] <= cur[k + 1]["p_up"] + 1e-12 for k in range(9))
    res["monotone_increasing"] = bool(mono)
    res["spread_p_up_top_minus_bottom"] = float(cur[-1]["p_up"] - cur[0]["p_up"])
    return res


# =====================================================================================
#         CONT-KUKANOV-STOIKOV comparator + bookTicker fidelity cross-check
# =====================================================================================
def bookticker_fidelity(sym: str, d: dict, hs_perp: float = 0.0):
    out = {"days": {}}
    files = []
    for day in BT_DAYS[sym]:
        p = DATA_BD / f"{sym}_bookticker_{day}.npz"
        if p.exists():
            files.append((day, np.load(p, allow_pickle=True)))
    if not files:
        out["status"] = "NOT AVAILABLE (bookTicker fetch failed or archive gap)"
        return out
    pool = []
    for day, z in files:
        sec = z["sec"].astype(np.int64)
        qb, qa, mid = z["qb"], z["qa"], z["mid"]
        Itouch = qb / (qb + qa)
        # coarse +/-1% I, as-of BACKWARD onto the same 1-second stamps
        ts = d["snap_ts"]
        jj = np.searchsorted(ts, sec * 1000, side="right") - 1
        g = jj >= 0
        Ic = np.where(g, d["snap_I1"][np.clip(jj, 0, ts.size - 1)], np.nan)
        stale = sec * 1000 - ts[np.clip(jj, 0, ts.size - 1)]
        m = g & np.isfinite(Ic) & np.isfinite(Itouch) & (stale <= MAX_STALE_MS)
        if m.sum() < 1000:
            out["days"][day] = {"status": "insufficient overlap", "n": int(m.sum())}
            continue
        a, bcoef = np.polyfit(Ic[m], Itouch[m], 1)
        rho = float(np.corrcoef(Ic[m], Itouch[m])[0, 1])
        srho = float(pd.Series(Ic[m]).corr(pd.Series(Itouch[m]), method="spearman"))
        # --- Cont, Kukanov & Stoikov: dP_k = beta * OFI_k + eps on 10-second bins
        osec, ofi = z["ofi_sec"].astype(np.int64), z["ofi"]
        b10 = osec // 10
        ub, inv = np.unique(b10, return_inverse=True)
        O = np.zeros(ub.size)
        np.add.at(O, inv, ofi)
        mj = np.searchsorted(sec, ub * 10 + 9, side="right") - 1
        gm = mj >= 0
        M = np.where(gm, mid[np.clip(mj, 0, sec.size - 1)], np.nan)
        dP = np.full(ub.size, np.nan)
        dP[1:] = M[1:] - M[:-1]
        contig = np.concatenate([[False], np.diff(ub) == 1])
        mm = contig & np.isfinite(dP) & np.isfinite(O)
        beta = float(np.sum(O[mm] * dP[mm]) / np.sum(O[mm] ** 2)) if mm.sum() > 10 else np.nan
        r2 = float(np.corrcoef(O[mm], dP[mm])[0, 1] ** 2) if mm.sum() > 10 else np.nan
        # --- Gould-Bonart at the TRUE TOUCH, 1-second horizon
        dm = np.full(sec.size, np.nan)
        dm[:-1] = np.where(np.diff(sec) == 1, mid[1:] - mid[:-1], np.nan)
        gm2 = np.isfinite(dm) & (dm != 0)
        # --- THE SIZE OF WHAT A ONE-TICK-AHEAD PREDICTOR CAN WIN.  Gould & Bonart predict
        # the direction of the NEXT MID MOVE, which is a tick-scale event.  Measured here
        # in bp so it can be put next to the round-trip cost, rather than asserted.
        move_bp = float(np.mean(np.abs(dm[gm2]) / mid[gm2]) * 1e4)
        p95_bp = float(np.percentile(np.abs(dm[gm2]) / mid[gm2], 95) * 1e4)
        # isolate BAND COARSENING from STALENESS: compare the two series only at the
        # instants a depth snapshot actually exists (staleness ~0 there)
        fresh = m & (stale <= 1500)
        rho_fresh = (float(np.corrcoef(Ic[fresh], Itouch[fresh])[0, 1])
                     if fresh.sum() > 1000 else np.nan)
        # AND a third, timescale-matched version: average the 1-second touch imbalance over
        # the whole 30-second window ENDING at each depth snapshot, then correlate.  If the
        # near-zero correlations above were merely a sampling-frequency artefact (a 30s-
        # stepped series against a 1s one), this one would recover the relationship.
        lo_ms = int(pd.Timestamp(day, tz="UTC").value // 1_000_000)
        kk = np.flatnonzero((ts >= lo_ms) & (ts < lo_ms + 86_400_000))
        rho_30s = np.nan
        n_30s = 0
        if kk.size > 100:
            tsd = ts[kk]
            edg = np.searchsorted(sec * 1000, tsd, side="right")
            avg = np.full(kk.size, np.nan)
            for i in range(1, kk.size):
                if edg[i] > edg[i - 1]:
                    avg[i] = Itouch[edg[i - 1]:edg[i]].mean()
            Icd = d["snap_I1"][kk]
            ok30 = np.isfinite(avg) & np.isfinite(Icd)
            n_30s = int(ok30.sum())
            if n_30s > 100:
                rho_30s = float(np.corrcoef(avg[ok30], Icd[ok30])[0, 1])
        cvalid = g & np.isfinite(Ic) & (stale <= MAX_STALE_MS)   # same staleness rule as
        pool.append((day, Itouch[gm2], (dm[gm2] > 0).astype(float),   # the backtest uses
                     np.nan_to_num(Ic, nan=0.5)[gm2], cvalid[gm2]))
        out["days"][day] = dict(
            n_1s=int(m.sum()), n_events=int(z["n_events"]),
            corr_coarse_vs_touch=rho, spearman_coarse_vs_touch=srho,
            corr_coarse_vs_touch_fresh_only=rho_fresh, n_fresh=int(fresh.sum()),
            corr_coarse_vs_30s_avg_touch=rho_30s, n_30s=n_30s,
            mean_abs_1s_mid_move_bp=move_bp, p95_abs_1s_mid_move_bp=p95_bp,
            ols_slope=float(a), ols_intercept=float(bcoef),
            sd_touch=float(np.std(Itouch[m])), sd_coarse=float(np.std(Ic[m])),
            # Byrd's H = 0.17 was written for a NEAR-SPREAD imbalance. On the true touch
            # (sd ~0.33) it is a ~0.5-sigma trigger; on the +/-1% band (sd ~0.09) it is a
            # ~1.9-sigma one. The coarsening therefore silently changes what the published
            # threshold MEANS. Quantified here rather than left implicit.
            frac_trigger_touch=float(np.mean(np.abs(Itouch[m] - 0.5) > H_BYRD)),
            frac_trigger_coarse=float(np.mean(np.abs(Ic[m] - 0.5) > H_BYRD)),
            cont_ofi_beta_10s=beta, cont_ofi_R2_10s=r2, cont_ofi_bins=int(mm.sum()),
            avg_depth=float(z["avg_depth"]),
            cont_beta_times_avgdepth=float(beta * z["avg_depth"]) if np.isfinite(beta) else np.nan)
    # ---------------------------------------------------------------- touch lead-lag AUC
    # MANDATORY CONTEXT for the true-touch AUC below.  A high one-step-ahead AUC means
    # nothing on its own: the question is whether the relationship is a FORECAST or a
    # restatement of a move already in progress.  This measures the AUC of the SAME
    # predictor against the move j seconds away, j<0 being the PAST.
    for day, z in files:
        sec = z["sec"].astype(np.int64)
        mid, qb, qa = z["mid"], z["qb"], z["qa"]
        It = qb / (qb + qa)
        adj = np.concatenate([np.diff(sec) == 1, [False]])
        n = sec.size
        prof = {}
        for j in range(-3, 5):
            tgt = np.arange(n) + j
            ok = (tgt >= 0) & (tgt + 1 < n)
            ok &= adj[np.clip(tgt, 0, n - 1)]
            dd = np.full(n, np.nan)
            tc = np.clip(tgt, 0, n - 2)
            dd[ok] = (mid[tc + 1] - mid[tc])[ok]
            s = ok & np.isfinite(dd) & (dd != 0)
            if s.sum() > 500:
                prof[j] = auc((dd[s] > 0).astype(float), It[s])
        out["days"][day]["touch_leadlag_auc"] = prof

        # ------------------------------------------------ 2-DAY COST PROBE ON THE TOUCH
        # NOT GATE-ELIGIBLE (2 days; the bookTicker archive window is under a year, far too
        # short for the rigor gate's own OOS breakdown).  It exists to answer one question
        # the strong touch AUC forces: does the touch signal survive REAL costs at the
        # 1-second decision frequency it lives at?
        okm = np.concatenate([np.diff(sec) == 1, [False]])
        r1 = np.full(n, np.nan)
        r1[:-1] = np.where(np.diff(sec) == 1, mid[1:] / mid[:-1] - 1.0, np.nan)
        dprobe = dict(r_next=r1, r_next2=np.full(n, np.nan), fund=np.zeros(n),
                      day=(sec // 86400).astype(np.int64),
                      year=np.full(n, 2023))
        pos, trs = byrd_positions(It, np.isfinite(It), np.isfinite(r1))
        probe = {}
        for scen in ("TYPICAL", "MAKER_FLOOR", "ZERO_COST"):
            rr = run_arm(dprobe, pos, trs, hs_perp, scen)
            tot = float(np.nansum(rr["net"]))
            gross = float(np.nansum(rr["gross"]))
            probe[scen] = dict(
                total_pnl_frac=tot, gross_pnl_frac=gross, trades=len(trs),
                gross_bp_per_roundtrip=float(gross / max(len(trs), 1) * 1e4),
                cost_bp_per_roundtrip=float(2 * rr["k1"] * 1e4),
                median_hold_seconds=float(np.median([e - s + 1 for (s, e, _) in trs]))
                if trs else np.nan)
        out["days"][day]["touch_cost_probe_2day"] = probe

    if len(pool) >= 2:
        # true Gould-Bonart replication: fit on the EARLIER day, score the LATER day
        (d1, X1, y1, C1, k1m), (d2, X2, y2, C2, k2m) = pool[0], pool[1]

        def _score(Xtr, ytr, Xte, yte):
            b = fit_logit(2 * Xtr[:, None] - 1, ytr)
            p = logit_p(b, 2 * Xte[:, None] - 1)
            p0 = float(ytr.mean())
            eps = 1e-12
            ll = float(-np.mean(yte * np.log(p + eps) + (1 - yte) * np.log(1 - p + eps)))
            ll0 = float(-np.mean(yte * np.log(p0 + eps) + (1 - yte) * np.log(1 - p0 + eps)))
            return dict(n_train=int(ytr.size), n_test=int(yte.size), coef_I=float(b[1]),
                        logloss=ll, logloss_null=ll0, mcfadden_r2_oos=float(1 - ll / ll0),
                        auc_oos=auc(yte, p))
        out["gould_bonart_true_touch"] = dict(
            train_day=d1, test_day=d2, **_score(X1, y1, X2, y2),
            note=("1-second mid-move direction conditioned on the TRUE best-bid/ask queue "
                  "imbalance -- this is Gould & Bonart's own setting, not the coarsened one."))
        # THE RESOLUTION-DOWNGRADE MEASUREMENT: the identical 1-second experiment run on
        # the coarsened +/-1% band signal the backtest is actually forced to trade.
        if k1m.sum() > 10_000 and k2m.sum() > 10_000:
            out["gould_bonart_coarse_band"] = dict(
                train_day=d1, test_day=d2,
                **_score(C1[k1m], y1[k1m], C2[k2m], y2[k2m]),
                note=("SAME 1-second experiment on the +/-1% depth-band signal. The gap "
                      "between this and gould_bonart_true_touch IS the cost of the archive's "
                      "resolution downgrade -- measured, not asserted."))
    return out


def trade_flow_comparator(sym: str, hs: float):
    """ZERO-FETCH comparator, Cont et al.'s TRADE imbalance, from data already on disk.

    data/crypto_lowcap/<SYM>_1m.npz: taker_buy / volume - 0.5 is a signed trade-flow
    imbalance at 1-minute resolution over 2024-08-01..2026-07-31.  Run through the SAME
    Byrd state machine and the SAME cost model so it is a like-for-like comparator.
    """
    p = DATA_LC / f"{sym}_1m.npz"
    if not p.exists():
        return {"status": "not on disk"}
    z = np.load(p)
    ot = z["open_ms"].astype(np.int64)
    cl = z["close"].astype(np.float64)
    vol = z["volume"].astype(np.float64)
    tb = z["taker_buy"].astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        I = np.where(vol > 0, tb / vol, np.nan)
    r_next = np.full(ot.size, np.nan)
    adj = np.diff(ot) == MIN_ms
    r_next[:-1] = np.where(adj, cl[1:] / cl[:-1] - 1.0, np.nan)
    ok = np.isfinite(I) & np.isfinite(r_next)
    # contemporaneous (Cont-style impact) and predictive R^2, both reported
    x = I[ok] - 0.5
    r2_pred = float(np.corrcoef(x, r_next[ok])[0, 1] ** 2)
    r_same = np.full(ot.size, np.nan)
    r_same[1:] = np.where(adj, cl[1:] / cl[:-1] - 1.0, np.nan)
    ok2 = np.isfinite(I) & np.isfinite(r_same)
    r2_contemp = float(np.corrcoef(I[ok2] - 0.5, r_same[ok2])[0, 1] ** 2)
    # same Byrd machine, same costs
    d = dict(ot=ot, close=cl, bar_close_ms=ot + MIN_ms, r_next=r_next,
             r_next2=np.full(ot.size, np.nan), fund=np.zeros(ot.size),
             day=((ot + MIN_ms) // 86_400_000).astype(np.int64),
             year=pd.to_datetime(ot + MIN_ms, unit="ms", utc=True).year.to_numpy(),
             valid=np.isfinite(I), I1=np.nan_to_num(I, nan=0.5))
    tradable = np.isfinite(r_next)
    pos, trades = byrd_positions(d["I1"], d["valid"], tradable)
    res = run_arm(d, pos, trades, hs, GATE_SCENARIO)
    a = aggregate(d, res, trade_pnl(res, trades, d))
    s = summarise(a, f"[comparator] {sym} TRADE-imbalance Byrd {GATE_SCENARIO}", quiet=True)
    return dict(r2_predictive_next_bar=r2_pred, r2_contemporaneous_same_bar=r2_contemp,
                n=int(ok.sum()), strategy=s,
                span=[str(pd.Timestamp(int(ot[0]), unit="ms", tz="UTC")),
                      str(pd.Timestamp(int(ot[-1]), unit="ms", tz="UTC"))])


# =====================================================================================
#          SELF-TEST: synthetic ground truth for every sign and timing convention
# =====================================================================================
def _synth(n, I, seed=1, r=None):
    rng = np.random.default_rng(seed)
    ot = np.arange(n, dtype=np.int64) * MIN_ms + 1_672_531_200_000
    if r is None:
        r = rng.normal(0, 5e-4, n)
    close = 100 * np.exp(np.cumsum(r))
    rn = np.full(n, np.nan)
    rn[:-1] = close[1:] / close[:-1] - 1.0
    rn2 = np.full(n, np.nan)
    rn2[:-2] = close[2:] / close[1:-1] - 1.0
    return dict(ot=ot, close=close, bar_close_ms=ot + MIN_ms, I1=I, I2=I,
                valid=np.isfinite(I), r_next=rn, r_next2=rn2, fund=np.zeros(n),
                day=((ot + MIN_ms) // 86_400_000).astype(np.int64),
                year=pd.to_datetime(ot + MIN_ms, unit="ms", utc=True).year.to_numpy())


def selftest():
    log("=" * 100)
    log("ENGINE SELF-TEST -- synthetic ground truth (run before touching real data)")
    log("=" * 100)
    fails = []

    # ---- [T1] TRAILING STOP IS ON I, NOT ON PRICE ------------------------------------
    # I climbs to 0.90 then falls.  Byrd: exit when I < max_I - D = 0.90 - 0.085 = 0.815.
    n = 40
    I = np.full(n, 0.5)
    I[5:10] = [0.70, 0.80, 0.90, 0.86, 0.80]      # entry at idx 5 (0.5+0.17=0.67), exit idx 9
    d = _synth(n, I)
    pos, tr = byrd_positions(I, d["valid"], np.isfinite(d["r_next"]))
    ok = (pos[4] == 0 and pos[5] == 1 and pos[8] == 1 and pos[9] == 0)
    log(f"  [T1] trailing stop fires on I (entry idx5, hold idx8 at I=0.86 > 0.815, "
        f"exit idx9 at I=0.80 < 0.815): {'PASS' if ok else 'FAIL'}  pos[4:11]={pos[4:11]}")
    fails += [] if ok else ["T1"]

    # ---- [T2] A PRICE CRASH MUST NOT STOP US OUT (it is NOT a price stop) -------------
    r = np.zeros(n)
    r[7] = -0.50                                   # -50 % in one bar
    I2 = np.full(n, 0.5)
    I2[5:15] = 0.90                                # indicator pinned; no I-stop possible
    d2 = _synth(n, I2, r=r)
    pos2, _ = byrd_positions(I2, d2["valid"], np.isfinite(d2["r_next"]))
    ok = bool(np.all(pos2[5:15] == 1))
    log(f"  [T2] a -50% price bar does NOT trigger the I-trailing stop: "
        f"{'PASS' if ok else 'FAIL'}")
    fails += [] if ok else ["T2"]

    # ---- [T3] SIGN CONVENTION: an oracle signal must MAKE money -----------------------
    n = 20_000
    rng = np.random.default_rng(7)
    r = rng.normal(0, 1e-3, n)
    Io = np.where(r > 0, 0.95, 0.05)               # I at bar t reveals r_next[t]
    d3 = _synth(n, Io, r=np.concatenate([[0.0], r[:-1]]))
    # rebuild so that r_next[t] == r[t] exactly
    close = 100 * np.exp(np.cumsum(np.concatenate([[0.0], r])))[:n]
    d3["close"] = close
    d3["r_next"][:-1] = close[1:] / close[:-1] - 1.0
    d3["r_next"][-1] = np.nan
    Io = np.where(np.nan_to_num(d3["r_next"]) > 0, 0.95, 0.05)
    d3["I1"] = Io
    d3["valid"] = np.isfinite(Io)
    pos3, tr3 = byrd_positions(Io, d3["valid"], np.isfinite(d3["r_next"]))
    res3 = run_arm(d3, pos3, tr3, 0.0, "ZERO_COST")
    tot = float(np.nansum(res3["net"]))
    ok = tot > 0.5 * np.nansum(np.abs(d3["r_next"]))
    log(f"  [T3] ORACLE signal (I reveals r_next) is PROFITABLE, i.e. no sign inversion: "
        f"{'PASS' if ok else 'FAIL'}  total {tot*100:.1f}% vs |r| sum "
        f"{np.nansum(np.abs(d3['r_next']))*100:.1f}%")
    fails += [] if ok else ["T3"]

    # ---- [T4] SAME ORACLE, ONE EXTRA BAR OF LAG, MUST COLLAPSE TO NOISE ---------------
    res4 = run_arm(d3, pos3, tr3, 0.0, "ZERO_COST", use_lag2=True)
    tot4 = float(np.nansum(res4["net"]))
    ok = abs(tot4) < 0.15 * abs(tot)
    log(f"  [T4] the SAME oracle with 1 extra bar of execution lag collapses "
        f"({tot4*100:+.1f}% vs {tot*100:+.1f}%): {'PASS' if ok else 'FAIL'} "
        f"-- proves the lag arm really moves the fill, and that the base arm is NOT "
        f"already reading the future twice")
    fails += [] if ok else ["T4"]

    # ---- [T5] PURE-NOISE SIGNAL LOSES EXACTLY THE TRANSACTION COST --------------------
    n = 200_000
    rng = np.random.default_rng(11)
    In = np.clip(0.5 + rng.normal(0, 0.12, n), 0.01, 0.99)
    d5 = _synth(n, In, seed=3)
    pos5, tr5 = byrd_positions(In, d5["valid"], np.isfinite(d5["r_next"]))
    r5 = run_arm(d5, pos5, tr5, 0.0001254, "TYPICAL")
    tp5 = trade_pnl(r5, tr5, d5)
    resid = float(np.nansum(r5["net"]) - sum(t[3] for t in tp5))
    exp_cost = -float(np.nansum(r5["tcost"]))
    got = float(np.nansum(r5["net"]))
    ok1 = abs(resid) < 5 * r5["k1"]
    ok2 = abs(got - exp_cost) < 6 * np.nanstd(r5["net"]) * np.sqrt(np.isfinite(d5["r_next"]).sum())
    log(f"  [T5] trade-level and bar-level P&L partition agree (residual {resid:.3e} "
        f"< {5*r5['k1']:.3e}): {'PASS' if ok1 else 'FAIL'}")
    log(f"  [T5b] a NOISE signal's net P&L {got*100:+.2f}% sits at its cost drag "
        f"{exp_cost*100:+.2f}% within MC error: {'PASS' if ok2 else 'FAIL'}")
    fails += ([] if ok1 else ["T5"]) + ([] if ok2 else ["T5b"])

    # ---- [T6] FUNDING SIGN: a long paying positive funding must LOSE ------------------
    n = 100
    I6 = np.full(n, 0.9)
    d6 = _synth(n, I6, r=np.zeros(n))
    d6["fund"][50] = 0.0001
    pos6, tr6 = byrd_positions(I6, d6["valid"], np.isfinite(d6["r_next"]))
    r6 = run_arm(d6, pos6, tr6, 0.0, "ZERO_COST")
    ok = abs(float(np.nansum(r6["net"])) + 0.0001) < 1e-12 and pos6[50] == 1
    log(f"  [T6] a LONG pays a POSITIVE funding rate (net = {np.nansum(r6['net']):+.6f} "
        f"for f=+0.0001): {'PASS' if ok else 'FAIL'}")
    fails += [] if ok else ["T6"]

    # ---- [T7] AS-OF JOIN DIRECTION (the look-ahead that would matter most) ------------
    snap = np.array([0, 30_000, 62_000, 91_000], np.int64)
    barc = np.array([60_000, 120_000], np.int64)
    j = np.searchsorted(snap, barc, side="right") - 1
    ok = (j[0] == 1) and (j[1] == 3)   # 60s bar close -> the 30.0s snapshot, NOT the 62s one
    log(f"  [T7] as-of join is BACKWARD ({barc[0]}ms close -> snapshot idx {j[0]} at "
        f"{snap[j[0]]}ms, NOT idx 2 at 62000ms): {'PASS' if ok else 'FAIL'}")
    fails += [] if ok else ["T7"]

    # ---- [T8] AUC AND LOGIT MUST RECOVER A KNOWN EFFECT --------------------------------
    rng = np.random.default_rng(5)
    x = rng.normal(size=50_000)
    yb = (x > 0).astype(float)
    a_perf, a_inv, a_rand = auc(yb, x), auc(yb, -x), auc(yb, rng.normal(size=50_000))
    ok = a_perf > 0.999 and a_inv < 0.001 and abs(a_rand - 0.5) < 0.02
    log(f"  [T8] AUC recovers a perfect predictor ({a_perf:.4f}), an inverted one "
        f"({a_inv:.4f}) and noise ({a_rand:.4f}): {'PASS' if ok else 'FAIL'}")
    fails += [] if ok else ["T8"]
    b = fit_logit(x[:, None], yb)
    ok = b[1] > 5 and abs(b[0]) < 1.0
    log(f"  [T8b] logit recovers a strong positive coefficient (b1={b[1]:.2f}, "
        f"b0={b[0]:+.3f}): {'PASS' if ok else 'FAIL'}")
    fails += [] if ok else ["T8b"]

    log(f"  SELF-TEST: {'ALL PASS' if not fails else 'FAILURES ' + str(fails)}")
    assert not fails, f"engine self-test failures: {fails}"
    return True


# =====================================================================================
#                                       MAIN
# =====================================================================================
def main():
    t0 = time.time()
    log("=" * 100)
    log("ORDER-BOOK DEPTH IMBALANCE DIRECTIONAL SIGNAL -- full-rigor test")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 100)

    # ---- bug-class [COST-SIGN]: no negative fee anywhere, every gradeable arm > 0
    for k, s in COST_SCENARIOS.items():
        assert s["fee"] >= 0 and s["hs_mult"] >= 0, f"NEGATIVE cost in {k}"
        if k != "ZERO_COST":
            assert s["fee"] > 0, f"zero fee in gradeable arm {k}"
    log("[cost-sign] assertion passed: no fee or half-spread constant is negative and every "
        "gradeable arm charges a strictly positive fee. No maker rebate anywhere.")

    hsd = load_costs()
    out = {"run_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
           "fee_sources": FEE_SOURCES, "cost_scenarios": {k: dict(v) for k, v in
                                                          COST_SCENARIOS.items()},
           "params": dict(H=H_BYRD, D=D_BYRD, band_primary=BAND_PRIMARY,
                          band_robust=BAND_ROBUST, exec_lag_bars=EXEC_LAG_BARS,
                          boot_B=BOOT_B, boot_L_days=BOOT_L_DAYS, seed=SEED,
                          span=[BD_START, BD_END], max_stale_ms=MAX_STALE_MS),
           "symbols": {}}

    data = {}
    log("\nDATA")
    for sym in SYMBOLS:
        d = load_symbol(sym)
        data[sym] = d
        log(f"  {sym}: {d['ot'].size} 1m bars "
            f"{pd.Timestamp(int(d['ot'][0]), unit='ms', tz='UTC')} .. "
            f"{pd.Timestamp(int(d['ot'][-1]), unit='ms', tz='UTC')}; "
            f"{d['n_snap']} depth snapshots; valid-signal bars {int(d['valid'].sum())} "
            f"({100*d['valid'].mean():.2f}%); funding stamps mapped {d['n_funding']}; "
            f"missing depth days {len(d['missing_days'])}")
        log(f"        median snapshot staleness at bar close: "
            f"{np.median(d['stale'][d['valid']])/1000:.1f}s  "
            f"(p99 {np.percentile(d['stale'][d['valid']],99)/1000:.1f}s) -- "
            f"as-of BACKWARD, so this is pure LAG, never look-ahead")
        log(f"        Roll half-spread (perp, measured, problem7 cost_model.json): "
            f"{hsd[sym]*1e4:.3f} bp")
        # DATA-INTEGRITY GATE: a year whose depth coverage collapsed would make its OOS
        # row meaningless, so coverage is reported per year and asserted, not assumed.
        cov = {}
        for y in sorted(set(d["year"].tolist())):
            m = d["year"] == y
            cov[int(y)] = dict(bars=int(m.sum()), valid=int(d["valid"][m].sum()),
                               frac=float(d["valid"][m].mean()))
        log("        depth coverage by year: " +
            "  ".join(f"{y}:{v['frac']*100:.1f}% ({v['valid']:,}/{v['bars']:,})"
                      for y, v in cov.items()))
        if d["missing_days"]:
            log(f"        missing depth days ({len(d['missing_days'])}): "
                f"{[str(x) for x in d['missing_days']][:20]}")
        assert min(v["frac"] for v in cov.values()) > 0.80, \
            f"{sym}: a calendar year has <80% depth coverage -- its OOS row would be junk"
        out["symbols"].setdefault(sym, {})["coverage_by_year"] = cov
        out["symbols"][sym]["missing_depth_days"] = [str(x) for x in d["missing_days"]]

    # -------------------------------------------------- COST ARITHMETIC, BEFORE ANY P&L
    log("\n" + "=" * 100)
    log("COST ARITHMETIC AND REALISED HOLDING PERIODS -- reported BEFORE any headline P&L")
    log("=" * 100)
    paths = {}
    for sym in SYMBOLS:
        d = data[sym]
        tradable = np.isfinite(d["r_next"])
        for band, key in ((BAND_PRIMARY, "I1"), (BAND_ROBUST, "I2")):
            pos, trades = byrd_positions(d[key], d["valid"], tradable)
            paths[(sym, band)] = (pos, trades)
            hold = np.array([e - s + 1 for (s, e, _) in trades], float)
            k1 = leg_cost(COST_SCENARIOS[GATE_SCENARIO]["fee"], hsd[sym],
                          COST_SCENARIOS[GATE_SCENARIO]["hs_mult"])
            yrs = (d["ot"][-1] - d["ot"][0]) / (365.25 * 86_400_000)
            log(f"  {sym} band +/-{band}%:  trades {len(trades):7d} "
                f"({len(trades)/max(yrs,1e-9):,.0f}/yr)  "
                f"hold(min) med {np.median(hold):.0f} mean {hold.mean():.1f} "
                f"p90 {np.percentile(hold,90):.0f}  "
                f"time-in-market {100*np.mean(pos!=0):.1f}%")
            log(f"        round-trip cost @ {GATE_SCENARIO} = 2*k1 = {2*k1*1e4:.2f} bp;"
                f"  ALL-IN cost drag = {len(trades)*2*k1/max(yrs,1e-9)*100:+.1f}% of "
                f"notional PER YEAR. The strategy must beat that gross.")
            if band == BAND_PRIMARY:
                out["symbols"].setdefault(sym, {})["cost_arithmetic"] = dict(
                    trades=len(trades), trades_per_year=float(len(trades)/max(yrs, 1e-9)),
                    hold_min_median=float(np.median(hold)), hold_min_mean=float(hold.mean()),
                    hold_min_p90=float(np.percentile(hold, 90)),
                    time_in_market=float(np.mean(pos != 0)),
                    roundtrip_bp_typical=float(2 * k1 * 1e4),
                    annual_cost_drag_frac=float(len(trades) * 2 * k1 / max(yrs, 1e-9)))

    # -------------------------------------------------- GOULD-BONART PREDICTIVE SCORE
    log("\n" + "=" * 100)
    log("GOULD & BONART (2016) PREDICTIVE SCORE -- causal expanding-window OOS logit")
    log("=" * 100)
    for sym in SYMBOLS:
        gb = gould_bonart(data[sym], "I1")
        out["symbols"][sym]["gould_bonart"] = gb
        log(f"  {sym}: n={gb['n']:,} base P[up]={gb['base_rate_up']:.4f}  "
            f"decile curve monotone increasing = {gb['monotone_increasing']}  "
            f"P[up] top-decile minus bottom-decile = {gb['spread_p_up_top_minus_bottom']:+.5f}")
        for Y, r in gb["years"].items():
            log(f"     OOS {Y}: coef_I {r['coef_I']:+.4f}  "
                f"McFadden R2_oos {r['mcfadden_r2_oos']:+.6f}  AUC {r['auc_oos']:.4f}  "
                f"(n_test {r['n_test']:,})")
        log("     decile P[up]: " + " ".join(f"{c['p_up']:.4f}" for c in gb["decile_curve"]))
        log("     per-year top-minus-bottom-decile P[up] spread (sign stability): " +
            "  ".join(f"{y}:{v['spread']:+.5f}" for y, v in
                      gb["per_year_decile_spread"].items()))
        ll = lead_lag_profile(data[sym], "I1")
        out["symbols"][sym]["lead_lag_profile"] = ll
        log("     LEAK DETECTOR corr(I_t, r_{t+k}), k=-10..+10 (k=0 is the traded "
            "one-step-ahead forecast; k<0 is the PAST):")
        log("        k<0 (past): " + " ".join(f"{k:+d}:{ll[k]:+.4f}"
                                              for k in range(-10, 0) if k in ll))
        log("        k>=0 (fut): " + " ".join(f"{k:+d}:{ll[k]:+.4f}"
                                              for k in range(0, 11) if k in ll))

    # -------------------------------------------------- MAIN BACKTEST
    log("\n" + "=" * 100)
    log("BACKTEST -- Byrd et al. I-trailing-stop rule, real costs, all scenarios")
    log(f"  gate arm = {GATE_SCENARIO}; NON-GRADEABLE (never a headline): "
        f"{sorted(NON_GRADEABLE)}")
    log("=" * 100)
    for sym in SYMBOLS:
        d = data[sym]
        log(f"\n{sym}  ---- PRIMARY band +/-{BAND_PRIMARY}% (pre-registered)")
        pos, trades = paths[(sym, BAND_PRIMARY)]
        arms = {}
        for scen in ["OPTIMISTIC", "TYPICAL", "PESSIMISTIC", "MAKER_FLOOR", "ZERO_COST"]:
            res = run_arm(d, pos, trades, hsd[sym], scen)
            tp = trade_pnl(res, trades, d)
            # [PARTITION] bar-level net and trade-level net must agree to within the one
            # unclosed final leg -- this is what catches a double-counted flip.
            resid = float(np.nansum(res["net"]) - sum(t[3] for t in tp))
            assert abs(resid) < 5 * res["k1"] + 1e-9, \
                f"trade/bar P&L partition mismatch {resid:.3e} in {sym}/{scen}"
            a = aggregate(d, res, tp)
            tag = "" if scen not in NON_GRADEABLE else "  [NON-GRADEABLE]"
            s = summarise(a, f"{sym} band1 {scen}{tag}")
            s["gradeable"] = scen not in NON_GRADEABLE
            s["k1_bp"] = float(res["k1"] * 1e4)
            s["gross_pnl"] = float(np.nansum(res["gross"]))
            s["cost_pnl"] = float(np.nansum(res["tcost"]))
            s["funding_pnl"] = float(np.nansum(res["fcost"]))
            s["gross_bp_per_roundtrip"] = float(s["gross_pnl"] / max(len(trades), 1) * 1e4)
            # the number that actually has to pay the transaction bill is gross MINUS the
            # real funding already charged, not gross alone
            s["edge_bp_per_roundtrip_after_funding"] = float(
                (s["gross_pnl"] - s["funding_pnl"]) / max(len(trades), 1) * 1e4)
            s["cost_bp_per_roundtrip"] = float(2 * res["k1"] * 1e4)
            arms[scen] = s
            if scen == "ZERO_COST":
                # THE decisive number: what the raw signal earns GROSS per round trip,
                # against what a round trip costs.  Everything else is commentary.
                g = s["edge_bp_per_roundtrip_after_funding"]
                log(f"      >>> RAW EDGE (gross of fees/spread, NET of real funding) = "
                    f"{g:.3f} bp per round trip "
                    f"[gross alone {s['gross_bp_per_roundtrip']:.3f} bp]. "
                    f"TYPICAL round trip costs "
                    f"{2*leg_cost(FEE_PERP_TAKER, hsd[sym], 1.0)*1e4:.2f} bp, MAKER_FLOOR "
                    f"{2*FEE_PERP_MAKER*1e4:.2f} bp. Break-even needs an ALL-IN round-trip "
                    f"cost below {g:.3f} bp, i.e. {g/2:.3f} bp PER SIDE.")
                for y in sorted(s["by_year"]):
                    v = s["by_year"][y]
                    log(f"      ZERO-COST OOS {y}: trades {v['trades']:7d} "
                        f"Sharpe {v['sharpe']:+7.3f} PF {v['pf']:6.4f} "
                        f"annR {v['ann_return']*100:+8.2f}%")
            if scen == GATE_SCENARIO:
                by = s["by_year"]
                for y in sorted(by):
                    v = by[y]
                    log(f"      OOS {y}: days {v['days']:4d} trades {v['trades']:7d} "
                        f"Sharpe {v['sharpe']:+7.3f} PF {v['pf']:6.4f} "
                        f"annR {v['ann_return']*100:+8.2f}% pnl {v['pnl']*100:+7.3f}%")
                # ---- FLUKE CHECK (gate 5)
                best, bpnl, a2 = drop_best_year(a)
                s2 = summarise(a2, f"{sym} band1 {GATE_SCENARIO} EX-{best} (fluke check)")
                arms["FLUKE_CHECK"] = s2 | {"dropped_year": best, "dropped_pnl": bpnl}
        out["symbols"][sym]["primary"] = arms

        # ---- robustness arm: band +/-2 %
        log(f"  ---- ROBUSTNESS band +/-{BAND_ROBUST}% (single disclosed arm)")
        pos2, trades2 = paths[(sym, BAND_ROBUST)]
        res = run_arm(d, pos2, trades2, hsd[sym], GATE_SCENARIO)
        a = aggregate(d, res, trade_pnl(res, trades2, d))
        out["symbols"][sym]["band2"] = summarise(a, f"{sym} band2 {GATE_SCENARIO}")
        res = run_arm(d, pos2, trades2, hsd[sym], "ZERO_COST")
        a = aggregate(d, res, trade_pnl(res, trades2, d))
        out["symbols"][sym]["band2_zero"] = summarise(
            a, f"{sym} band2 ZERO_COST  [NON-GRADEABLE]")

        # ---- robustness arm: one extra minute of execution lag
        log("  ---- ROBUSTNESS extra 1-minute execution lag (trade at close_{t+1})")
        for scen in (GATE_SCENARIO, "ZERO_COST"):
            res = run_arm(d, pos, trades, hsd[sym], scen, use_lag2=True)
            a = aggregate(d, res, trade_pnl(res, trades, d))
            tag = "" if scen not in NON_GRADEABLE else "  [NON-GRADEABLE]"
            out["symbols"][sym][f"extralag_{scen}"] = summarise(
                a, f"{sym} band1 {scen} EXTRA-LAG{tag}")

        # ---- placebo (bug-class [PLACEBO])
        log("  ---- PLACEBO: circular time-shift of the depth signal (kills the link to "
            "returns, preserves autocorrelation and therefore turnover)")
        rng = np.random.default_rng(SEED)
        pl = []
        for _ in range(5):
            sh = int(rng.integers(20 * 1440, d["I1"].size - 20 * 1440))
            Ish = np.roll(d["I1"], sh)
            vsh = np.roll(d["valid"], sh)
            p3, t3 = byrd_positions(Ish, vsh, np.isfinite(d["r_next"]))
            r3 = run_arm(d, p3, t3, hsd[sym], GATE_SCENARIO)
            a3 = aggregate(d, r3, trade_pnl(r3, t3, d))
            sh_, pf_, ann_ = sharpe_pf(a3)
            pl.append(dict(shift_bars=sh, sharpe=sh_, pf=pf_, ann_return=ann_,
                           trades=int(a3["ntr"].sum())))
            log(f"      shift {sh:8d} bars: Sharpe {sh_:+7.3f} PF {pf_:6.4f} "
                f"annR {ann_*100:+8.2f}% trades {int(a3['ntr'].sum()):7d}")
        out["symbols"][sym]["placebo_circular_shift"] = pl

        # ---- diagnostic-only H sweep at ZERO_COST (failure-mode attribution, NOT a headline)
        log("  ---- DIAGNOSTIC ONLY (non-gradeable, never a headline): H sweep at ZERO_COST, "
            "to separate 'no raw edge' from 'raw edge eaten by costs'")
        sweep = []
        for H in (0.05, 0.10, 0.17, 0.25, 0.35):
            p4, t4 = byrd_positions(d["I1"], d["valid"], np.isfinite(d["r_next"]), H=H)
            r4 = run_arm(d, p4, t4, hsd[sym], "ZERO_COST")
            a4 = aggregate(d, r4, trade_pnl(r4, t4, d))
            sh_, pf_, ann_ = sharpe_pf(a4)
            gbp = float(np.nansum(r4["net"]) / max(len(t4), 1) * 1e4)   # ZERO_COST -> net
            #                                              of real funding, gross of fees
            # ALSO run the SAME H at real TYPICAL cost. Without this a reader can seize on
            # a wide-H cell whose gross bp/round-trip happens to exceed the cost on a
            # hundred-odd trades and mistake it for an edge; showing what it actually pays
            # after costs, with its CI, forecloses that misreading.
            rT = run_arm(d, p4, t4, hsd[sym], GATE_SCENARIO)
            aT = aggregate(d, rT, trade_pnl(rT, t4, d))
            sT = summarise(aT, "", quiet=True)
            sweep.append(dict(H=H, sharpe=sh_, pf=pf_, ann_return=ann_,
                              trades=int(a4["ntr"].sum()), gross_bp_per_roundtrip=gbp,
                              typical_sharpe=sT["sharpe"], typical_sharpe_ci=sT["sharpe_ci"],
                              typical_pf=sT["pf"], typical_pf_ci=sT["pf_ci"],
                              typical_ann_return=sT["ann_return"],
                              typical_gate_pass=sT["gate_pass"]))
            log(f"      H={H:.2f}: ZERO-COST Sharpe {sh_:+7.3f} PF {pf_:6.4f} "
                f"annR {ann_*100:+8.2f}% trades {int(a4['ntr'].sum()):7d}  "
                f"GROSS {gbp:6.3f} bp/round-trip  (needs > "
                f"{2*leg_cost(FEE_PERP_TAKER, hsd[sym], 1.0)*1e4:.2f} bp)")
            log(f"              same H at real {GATE_SCENARIO} cost: Sharpe "
                f"{sT['sharpe']:+7.3f} CI[{sT['sharpe_ci'][0]:+.3f},"
                f"{sT['sharpe_ci'][1]:+.3f}]  PF {sT['pf']:6.4f} "
                f"CI[{sT['pf_ci'][0]:.4f},{sT['pf_ci'][1]:.4f}]  "
                f"annR {sT['ann_return']*100:+7.3f}%  "
                f"gate={'PASS' if sT['gate_pass'] else 'FAIL'}")
        out["symbols"][sym]["H_sweep_zero_cost_diagnostic"] = sweep

        # ---- POST-HOC DIAGNOSTIC (non-gradeable): sign-reversed rule.  If the published
        # rule loses even before costs, the question "is the signal uninformative, or
        # informative WITH THE OPPOSITE SIGN?" has to be asked -- but the answer can only
        # ever be a diagnostic here, never a candidate: reversing a rule after seeing its
        # result is textbook post-hoc selection and would need its own pre-registered OOS
        # test on data this run has already consumed.
        log("  ---- POST-HOC DIAGNOSTIC (non-gradeable, NOT a candidate): sign-reversed rule")
        Irev = 1.0 - d["I1"]
        p5, t5 = byrd_positions(Irev, d["valid"], np.isfinite(d["r_next"]))
        rev = {}
        for scen in (GATE_SCENARIO, "ZERO_COST"):
            r5 = run_arm(d, p5, t5, hsd[sym], scen)
            a5 = aggregate(d, r5, trade_pnl(r5, t5, d))
            rev[scen] = summarise(a5, f"{sym} band1 REVERSED {scen}  [POST-HOC DIAGNOSTIC]")
        out["symbols"][sym]["reversed_posthoc_diagnostic"] = rev

        # ---- bootstrap block-length sensitivity
        pos, trades = paths[(sym, BAND_PRIMARY)]
        res = run_arm(d, pos, trades, hsd[sym], GATE_SCENARIO)
        a = aggregate(d, res, trade_pnl(res, trades, d))
        bl = {}
        for L in BOOT_L_ALT:
            sl, shh, pl_, ph = block_bootstrap(a, L)
            bl[L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl_, ph])
            log(f"  ---- bootstrap block L={L}d: Sharpe CI[{sl:+.3f},{shh:+.3f}] "
                f"PF CI[{pl_:.4f},{ph:.4f}]")
        out["symbols"][sym]["bootstrap_block_sensitivity"] = bl

    # -------------------------------------------------- FIDELITY + COMPARATORS
    log("\n" + "=" * 100)
    log("FIDELITY CROSS-CHECK (bookTicker, TRUE top-of-book) -- validation instrument only")
    log("=" * 100)
    for sym in SYMBOLS:
        fd = bookticker_fidelity(sym, data[sym], hsd[sym])
        out["symbols"][sym]["bookticker_fidelity"] = fd
        if "status" in fd:
            log(f"  {sym}: {fd['status']}")
        for day, v in fd.get("days", {}).items():
            if "status" in v:
                log(f"  {sym} {day}: {v['status']}")
                continue
            log(f"  {sym} {day}: n_1s {v['n_1s']:,} events {v['n_events']:,}  "
                f"corr(coarse +/-1% I, TRUE touch I) = {v['corr_coarse_vs_touch']:+.4f} "
                f"(spearman {v['spearman_coarse_vs_touch']:+.4f}; "
                f"fresh-snapshot-only {v['corr_coarse_vs_touch_fresh_only']:+.4f}; "
                f"timescale-matched 30s-averaged touch "
                f"{v['corr_coarse_vs_30s_avg_touch']:+.4f} on n={v['n_30s']})  "
                f"sd_touch {v['sd_touch']:.4f} vs sd_coarse {v['sd_coarse']:.4f}")
            log(f"      Byrd H=0.17 fires on {v['frac_trigger_touch']*100:.1f}% of seconds "
                f"at the TRUE touch but only {v['frac_trigger_coarse']*100:.1f}% on the "
                f"+/-1% band -- the coarsening silently changes what the published "
                f"threshold means")
            if "touch_leadlag_auc" in v:
                pr = v["touch_leadlag_auc"]
                log("      TOUCH LEAD-LAG AUC (same predictor vs the move j seconds away; "
                    "j<0 = PAST, j=0 = the next second): " +
                    " ".join(f"{j:+d}:{pr[j]:.4f}" for j in sorted(pr)))
            if "touch_cost_probe_2day" in v:
                pb = v["touch_cost_probe_2day"]
                z0 = pb["ZERO_COST"]
                log(f"      2-DAY COST PROBE ON THE TOUCH SIGNAL [NOT GATE-ELIGIBLE, 2 days]"
                    f": {z0['trades']:,} trades, median hold "
                    f"{z0['median_hold_seconds']:.0f}s, GROSS "
                    f"{z0['gross_bp_per_roundtrip']:.4f} bp/round-trip vs a "
                    f"{pb['TYPICAL']['cost_bp_per_roundtrip']:.2f} bp TYPICAL / "
                    f"{pb['MAKER_FLOOR']['cost_bp_per_roundtrip']:.2f} bp MAKER-FLOOR round "
                    f"trip; net P&L TYPICAL {pb['TYPICAL']['total_pnl_frac']*100:+,.0f}% "
                    f"MAKER_FLOOR {pb['MAKER_FLOOR']['total_pnl_frac']*100:+,.0f}% "
                    f"ZERO_COST {z0['total_pnl_frac']*100:+,.0f}%")
            log(f"      Cont et al. OFI on 10s bins: beta {v['cont_ofi_beta_10s']:.3e}  "
                f"R2 {v['cont_ofi_R2_10s']:.4f} (their US-equity figure ~0.65)  "
                f"beta*AD {v['cont_beta_times_avgdepth']:.4f} (their theory: ~1)")
        for kk, lbl in (("gould_bonart_true_touch", "AT THE TRUE TOUCH (n_b/n_a)"),
                        ("gould_bonart_coarse_band", "ON THE COARSE +/-1% BAND")):
            g = fd.get(kk)
            if g:
                if kk == "gould_bonart_true_touch":
                    log("  *** READ THE LEAD-LAG LINE ABOVE BEFORE THE NEXT NUMBER: the "
                        "touch AUC is nearly as large for the second that JUST ENDED as "
                        "for the next one, so it is chiefly a CONTEMPORANEOUS state "
                        "variable of a move already in progress, not a clean forecast. ***")
                log(f"  {sym} GOULD-BONART {lbl} (fit {g['train_day']} -> score "
                    f"{g['test_day']}, 1-second horizon): coef_I {g['coef_I']:+.4f}  "
                    f"McFadden R2_oos {g['mcfadden_r2_oos']:+.6f}  AUC {g['auc_oos']:.4f}  "
                    f"n_test {g['n_test']:,}")
        gt, gc = fd.get("gould_bonart_true_touch"), fd.get("gould_bonart_coarse_band")
        if gt and gc:
            log(f"  {sym} RESOLUTION DOWNGRADE, MEASURED: AUC-0.5 falls from "
                f"{gt['auc_oos']-0.5:+.4f} at the true touch to {gc['auc_oos']-0.5:+.4f} on "
                f"the +/-1% band the backtest is forced to trade "
                f"({(gc['auc_oos']-0.5)/(gt['auc_oos']-0.5)*100:.0f}% of it retained).")
            mv = np.mean([v["mean_abs_1s_mid_move_bp"] for v in fd["days"].values()
                          if "mean_abs_1s_mid_move_bp" in v])
            ctyp = 2 * leg_cost(FEE_PERP_TAKER, hsd[sym], 1.0) * 1e4
            log(f"  {sym} AND WHY THE STRONG TOUCH RESULT IS STILL NOT A STRATEGY: the "
                f"event it predicts is a ONE-TICK-AHEAD mid move worth {mv:.4f} bp on "
                f"average. A PERFECT one-second-ahead predictor therefore wins at most "
                f"~{mv:.4f} bp per decision, against a {ctyp:.2f} bp round trip -- about "
                f"{ctyp/mv:,.0f}x short. Gould & Bonart's own framing ('one-tick-ahead') "
                f"is exactly this: a directional forecast, not an economic edge.")

    log("\n" + "=" * 100)
    log("ZERO-FETCH COMPARATOR: Cont et al. TRADE-flow imbalance (taker_buy/volume), "
        "same machine, same costs")
    log("=" * 100)
    for sym in SYMBOLS:
        c = trade_flow_comparator(sym, hsd[sym])
        out["symbols"][sym]["trade_flow_comparator"] = c
        if "status" in c:
            log(f"  {sym}: {c['status']}")
            continue
        s = c["strategy"]
        log(f"  {sym} {c['span'][0]} .. {c['span'][1]}  n={c['n']:,}")
        log(f"      R2 contemporaneous (Cont-style IMPACT, NOT tradeable) "
            f"{c['r2_contemporaneous_same_bar']:.5f};  R2 predictive next-bar "
            f"{c['r2_predictive_next_bar']:.6f}")
        log(f"      same Byrd machine @ {GATE_SCENARIO}: Sharpe {s['sharpe']:+.3f} "
            f"CI[{s['sharpe_ci'][0]:+.3f},{s['sharpe_ci'][1]:+.3f}] PF {s['pf']:.4f} "
            f"CI[{s['pf_ci'][0]:.4f},{s['pf_ci'][1]:.4f}] trades {s['trades']:,}")

    # -------------------------------------------------- VERDICT
    log("\n" + "=" * 100)
    log("RIGOR-GATE VERDICT")
    log("=" * 100)
    verdict = {}
    for sym in SYMBOLS:
        p = out["symbols"][sym]["primary"][GATE_SCENARIO]
        f = out["symbols"][sym]["primary"]["FLUKE_CHECK"]
        z = out["symbols"][sym]["primary"]["ZERO_COST"]
        g4 = p["gate_pass"]
        g5 = f["gate_pass"]
        be = z["edge_bp_per_roundtrip_after_funding"]
        verdict[sym] = dict(gate4_both_CIs_exclude_breakeven=g4,
                            gate5_fluke_check=g5, clears_bar=bool(g4 and g5),
                            sharpe=p["sharpe"], sharpe_ci=p["sharpe_ci"],
                            pf=p["pf"], pf_ci=p["pf_ci"],
                            fluke_dropped_year=f.get("dropped_year"),
                            raw_gross_bp_per_roundtrip=be,
                            typical_cost_bp_per_roundtrip=p["cost_bp_per_roundtrip"],
                            maker_floor_bp_per_roundtrip=float(2 * FEE_PERP_MAKER * 1e4),
                            cost_to_edge_ratio_typical=float(
                                p["cost_bp_per_roundtrip"] / be) if be > 0 else None,
                            zero_cost_gate_pass=z["gate_pass"])
        log(f"  {sym}: gate4 (PF_lo>1.0 AND Sharpe_lo>0) = {g4};  "
            f"gate5 (drop best year {f.get('dropped_year')}) = {g5};  "
            f"CLEARS BAR = {bool(g4 and g5)}")
        log(f"        {GATE_SCENARIO}: Sharpe {p['sharpe']:+.4f} "
            f"CI[{p['sharpe_ci'][0]:+.4f},{p['sharpe_ci'][1]:+.4f}]  "
            f"PF {p['pf']:.4f} CI[{p['pf_ci'][0]:.4f},{p['pf_ci'][1]:.4f}]")
        rt = (f"{p['cost_bp_per_roundtrip']/be:.1f}x too expensive" if be > 0 else
              "the raw edge is NEGATIVE, so no cost level whatsoever makes it tradeable")
        rm = (f"{2*FEE_PERP_MAKER*1e4/be:.1f}x too expensive" if be > 0 else "n/a")
        log(f"        WHY: raw edge {be:.3f} bp/round-trip vs TYPICAL cost "
            f"{p['cost_bp_per_roundtrip']:.2f} bp ({rt}) and vs the MAKER FLOOR "
            f"{2*FEE_PERP_MAKER*1e4:.2f} bp ({rm}). The pre-cost signal itself "
            f"{'DOES' if z['gate_pass'] else 'does NOT'} clear the CI test "
            f"(ZERO_COST Sharpe {z['sharpe']:+.3f} CI[{z['sharpe_ci'][0]:+.3f},"
            f"{z['sharpe_ci'][1]:+.3f}], PF {z['pf']:.4f} CI[{z['pf_ci'][0]:.4f},"
            f"{z['pf_ci'][1]:.4f}]) -- but ZERO_COST is NON-GRADEABLE and can never be a "
            f"headline.")
    out["verdict"] = verdict
    out["clears_bar_any"] = any(v["clears_bar"] for v in verdict.values())

    (RES / "orderbook_imbalance_results.json").write_text(
        json.dumps(out, indent=1, default=float), encoding="utf8")
    log(f"\nwrote {RES/'orderbook_imbalance_results.json'}")
    log(f"elapsed {time.time()-t0:.0f}s")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all",
                    choices=["fetch", "repair", "selftest", "backtest", "all"])
    ap.add_argument("--force-fetch", action="store_true")
    a = ap.parse_args()
    if a.stage == "repair":
        for s in SYMBOLS:
            repair_bookdepth(s, rounds=5)
        for s in SYMBOLS:
            for dd in BT_DAYS[s]:
                try:
                    fetch_bookticker_day(s, dd)
                except Exception as e:
                    log(f"  bookTicker {s} {dd} FAILED: {e!r}")
    if a.stage in ("fetch", "all"):
        stage_fetch(force=a.force_fetch)
    if a.stage in ("selftest", "backtest", "all"):
        selftest()
    if a.stage in ("backtest", "all"):
        main()
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf8")
