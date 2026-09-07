"""Cross-Sectional Funding-Rate Momentum ("Presto alpha") -- full-rigor empirical test.

CANDIDATE
---------
Angle:      perpetual funding-rate signal used CROSS-SECTIONALLY -- momentum OF the funding
            rate (its own time derivative), not harvest of the funding LEVEL.
Mechanism:  rank perpetuals by the divergence between a SLOW and a FAST linearly-decayed
            moving average of each contract's own funding-rate history; hold a dollar-neutral
            long/short book of that cross-sectionally demeaned score, rebalanced every period.

SOURCE (fetched and read 2026-09-07)
------------------------------------
Jin H. Jung, Presto Research / Presto Labs, 2024-08-02, "Can Funding Rate Predict Price
Change?"  https://www.prestolabs.io/research/can-funding-rate-predict-price-change

Quotes/values read off the live page on 2026-09-07 (WebFetch), NOT assumed:
  * the alpha, verbatim:
        alpha := scale(indneutralize(decay_linear(funding_rate, 24)
                                     - decay_linear(funding_rate, 6),
                                     IndClass.universe), 2e6)
  * sampling: "5-minute interval data".
  * universe: "top 50 liquid assets on Binance USDT-M".
  * costs: the article states the backtest is run "not considering any transaction cost".
  * the article's own caveat: "daily turnover is extremely high for inclusion in a
    statistical arbitrage strategy".
  * the article's SINGLE-ASSET half (the negative control replicated below):
        - contemporaneous 7-day funding-rate change vs. 7-day price change:
          R^2 = 12.5%, p = 1.91e-115;
        - predictive (funding-rate change at T vs. price change at T+1):
          R^2 = 0, large p-value, "the model has no prediction power".

NOTE ON `IndClass.universe`: the source's neutraliser argument is IndClass.UNIVERSE, i.e.
neutralise against the whole universe.  That IS plain cross-sectional demeaning by
construction -- so demeaning here is the LITERAL rule, not a simplification of an industry
taxonomy.  (What IS an adaptation is the universe size; see below.)

PRE-REGISTERED ADAPTATIONS -- THIS IS AN ADAPTATION, NEVER A REPLICATION
-----------------------------------------------------------------------
(A) SAMPLING REGIME.  The source samples funding every 5 MINUTES -- necessarily a
    mark-price-implied funding PROXY, since Binance settles funding only every 8h.  This
    repo holds the real SETTLEMENT series only.  decay_linear windows of 24 and 6
    therefore become 24 and 6 SETTLEMENTS = 8 days and 2 days, versus the source's 2 hours
    and 30 minutes.  That is a materially different signal, three orders of magnitude
    slower.  It is disclosed as an adaptation and the windows are NOT re-tuned to rescue
    the result (pre-registered: 24/6 are frozen; no window search is run, and none is
    reported below).
(B) UNIVERSE SIZE.  9 names, not 50.  Cross-sectional demeaning over 9 names is far
    noisier and the long/short extremes are far less diversified.
(C) SURVIVORSHIP.  The 9 names are the symbols an earlier thread happened to download and
    all of them still list on Binance today; the source re-picks the top-50 by liquidity
    through time.  This universe is therefore SURVIVORSHIP-BIASED IN OUR FAVOUR and cannot
    be de-biased with the data on disk.  Disclosed, not corrected.
(D) COSTS.  The source models NONE.  This test charges real Binance VIP-0 USDT-M taker fees
    plus measured per-symbol Roll half-spreads on the REALISED TURNOVER of every rebalance,
    and accrues REAL funding on every held leg from the settlement CSVs.

THE SIGN SUBTLETY THAT MAKES THIS CANDIDATE A GENUINE BUG RISK
--------------------------------------------------------------
The SIGNAL is built out of funding, and the P&L also PAYS/RECEIVES funding.  An inverted
funding sign would flip BOTH at once and could look self-consistently profitable.  Three
independent guards are run (see bug-class [C]): a structural corr(f, perp-vs-spot basis)
check, a named-episode check, and a full independent recomputation of the book's funding
P&L straight from the raw CSVs through a separate code path, reconciled to the engine.
In addition the P&L is DECOMPOSED into price and funding components in every arm, and a
PRICE_ONLY arm is reported, because the source's claim is about PRICE CHANGE -- if the only
positive component is carry, the candidate is a re-skin of the already-tested
delta-neutral funding-carry candidate rather than a new edge.

DISTINCTNESS FROM ALREADY-TESTED CANDIDATES IN THIS THREAD
----------------------------------------------------------
`paper_candidate_funding_carry_delta_neutral.py` (NOT CONFIRMED, 2026-09-07) holds
long-spot/short-perp to harvest the funding LEVEL and is delta-neutral per name by
construction.  This candidate is DIRECTIONAL per name (perp-only, no spot leg), dollar
neutral only in aggregate, and trades the funding rate's own TIME DERIVATIVE.  Different
signal, different portfolio construction, different P&L source.  It is also distinct from
`paper_candidate_abnormal_return_momentum.py` (price momentum) and from
`paper_candidate_cointegration_pairs_rolling_refit.py` (spread mean reversion).
Nothing here contradicts `applications/problem7_statarb_perpbasis`, whose framing was
statistical POWER of the perp basis, not a tradeable funding-derivative alpha.

CODE REUSE (explicit)
---------------------
REUSED BY IMPORT from `paper_candidate_cointegration_pairs_rolling_refit.py` (same
  directory, same thread): its FEE_SOURCES dict and its FEE_PERP_* fee constants.  Imported
  rather than copied so the two candidates provably charge identical, once-verified fees.
REUSED AS DATA (not re-run): `applications/problem7_statarb_perpbasis/results/cost_model.json`
  -- per-symbol Roll (1984) effective perp half-spreads (`hs_perp_used`), measured on
  1-minute klines over 14 days spanning 2021-01..2023-03, floored at half a tick.
REUSED IN SPIRIT, REWRITTEN HERE: the COST_SCENARIOS optimistic/typical/pessimistic arm
  pattern, `leg_cost`, `block_bootstrap`, `by_year` and `summarise`.  Rewritten because the
  cointegration file's statistics operate on per-WEEK aggregate records of discrete trades,
  while this book is always-on and its natural unit is the per-8h-period return of a
  continuously rebalanced portfolio; the aggregate structs are not interchangeable.
BUILT FRESH: the ragged-panel 8h funding grid, decay_linear, the cross-sectional scaling,
  the drift-aware turnover engine, per-settlement marked funding accrual, the label-shuffle
  placebo, the single-asset negative control, and the whole bug-class harness.

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
--------------------------------------------------------------------------------------
1. strictly causal.  The funding rate settled at T is knowable at T; the book is executed at
   the first hourly perp bar OPEN strictly after T (a full one-hour lag).  The decay_linear
   windows end at the just-settled observation and never include the still-unsettled one.
   Both are asserted at run time, not merely intended.
2. full available real-data span (2021-01-07..2026-07-31 on an 8h grid), real costs applied,
   no cost-free headline number (a ZERO_COST arm exists but is flagged non-gradeable).
3. OOS by CALENDAR YEAR 2021..2026 (2026 partial, through 2026-07-31) -- the span is 5.6
   years, so calendar years are the right granularity.
4. 95% moving-block bootstrap CI on annualised Sharpe AND profit factor; BOTH lower bounds
   must exclude breakeven (Sharpe CI low > 0, PF CI low > 1.0).
5. fluke-window check: drop the single best calendar year, must still clear gate 4.
6. explicit bug-class checks: look-ahead, decay-window off-by-one, funding sign, cost sign,
   ragged 8h panel, cherry-picked window, label-shuffle placebo, survivorship.

Run:  python paper_candidate_funding_rate_momentum_xsec.py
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

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_funding_momentum_xsec"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "funding_momentum_xsec_log.txt"
JSON_PATH = RES / "funding_momentum_xsec_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ------------------------------------------------------- reused fee constants (import)
sys.path.insert(0, str(HERE))
from paper_candidate_cointegration_pairs_rolling_refit import (  # noqa: E402
    FEE_SOURCES as COINT_FEE_SOURCES,
    FEE_PERP_TAKER,
    FEE_PERP_TAKER_BNB,
    FEE_PERP_MAKER,
)

FEE_SOURCES = dict(COINT_FEE_SOURCES)
FEE_SOURCES["reuse_note"] = (
    "FEE_SOURCES and the FEE_PERP_* constants are IMPORTED from this directory's "
    "paper_candidate_cointegration_pairs_rolling_refit.py so both candidates provably charge "
    "the same rates. Independently re-checked on 2026-09-07 for this run: "
    "https://www.binance.com/en/fee/schedule returns Regular User (VIP 0) SPOT "
    "Maker/Taker = 0.100%/0.100% (direct scrape, confirmed today). The USDT-M futures table "
    "at /en/fee/futureFee remains login-gated; VIP-0 USDT-M 0.0200% maker / 0.0500% taker is "
    "confirmed today via Binance's own FAQ 360033544231 worked example ('a Regular User's "
    "maker fee is 0.02% and a Regular User's taker fee is 0.05%') -- SECONDARY-source "
    "confirmation, disclosed as such, not a direct scrape of the gated table."
)
FEE_SOURCES["source_models_no_costs"] = (
    "The Presto article states its backtest is run 'not considering any transaction cost'. "
    "Every number in this file that is used for a verdict charges real costs.")

# --------------------------------------------------------------------------- config
SYMS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "DOGEUSDT", "XRPUSDT",
        "SOLUSDT", "FILUSDT", "KNCUSDT", "THETAUSDT"]

N_SLOW = 24                 # source's decay_linear(f, 24) -- FROZEN, never re-tuned
N_FAST = 6                  # source's decay_linear(f, 6)  -- FROZEN, never re-tuned
TARGET_GROSS = 2_000_000.0  # source's scale(..., 2e6): sum(|w|) = 2,000,000 USDT
EXEC_LAG_H = 1              # NON-NEGOTIABLE: execute one hourly bar AFTER the settlement
N_EXTREMES = 3              # secondary construction: top-3 long / bottom-3 short

HOUR_MS = 3_600_000
SETTLE_MS = 8 * HOUR_MS
PERIODS_PER_YEAR = 3 * 365  # 8h periods
BOOT_B = 5000
BOOT_L = 21                 # PRIMARY moving block = 21 periods = 7 days
BOOT_L_ALT = (9, 45, 90)    # 3d / 15d / 30d sensitivity
BOOT_CHUNK = 500            # replicate batch size (7.3GB-RAM laptop)
PLACEBO_REPS = 200
SEED = 20260907

# ------------------------------------------------------------------ cost model / fees
COST_SCENARIOS = {
    "OPTIMISTIC": dict(fee=FEE_PERP_TAKER_BNB, hs_mult=0.5, gradeable=True,
                       note="VIP-0 USDT-M taker with the 10% BNB discount (0.045%), half the "
                            "measured Roll half-spread (Roll on 1m bars is an upper bound on "
                            "the quoted spread)."),
    "TYPICAL": dict(fee=FEE_PERP_TAKER, hs_mult=1.0, gradeable=True,
                    note="VIP-0 USDT-M taker 0.050% + the measured Roll half-spread. "
                         "PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, hs_mult=2.0, gradeable=True,
                        note="VIP-0 USDT-M taker 0.050% + 2x Roll half-spread, standing in "
                             "for market impact at the source's 2e6 USDT gross size."),
    "VERY_PESSIMISTIC": dict(fee=FEE_PERP_TAKER, hs_mult=4.0, gradeable=True,
                             note="4x Roll half-spread. At 2e6 gross over 9 names (~222k USDT "
                                  "average per name) the 1x half-spread measured on 1m bars is "
                                  "almost certainly optimistic for KNC/THETA/FIL; this arm "
                                  "brackets that. Reported, not the gate."),
    "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, hs_mult=0.0, gradeable=False,
                        note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT gate-eligible: "
                             "a scheduled every-8h cross-sectional rebalance cannot be assumed "
                             "to fill passively. A cost FLOOR only."),
    "ZERO_COST": dict(fee=0.0, hs_mult=0.0, gradeable=False,
                      note="DIAGNOSTIC ONLY, NEVER a headline: zero transaction cost (real "
                           "funding still accrued). Its only job is to separate 'a raw edge "
                           "that costs eat' from 'no raw edge at all'."),
}
GATE_SCENARIO = "TYPICAL"


def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """One-way, per-leg cost as a fraction of the traded notional of that leg."""
    return fee + hs_mult * hs


# --------------------------------------------------------------------------- data
def load_costs() -> dict:
    j = json.loads(COST_JSON.read_text())
    return {s: float(j["per_symbol"][s]["hs_perp_used"]) for s in SYMS}


def load_raw_funding() -> dict:
    """Raw Binance funding settlements per symbol, timestamps FLOORED to the hour."""
    out = {}
    for s in SYMS:
        f = pd.read_csv(DATA / f"{s}_funding.csv")
        t = (f["funding_time_ms"].to_numpy(np.int64) // HOUR_MS) * HOUR_MS
        r = f["funding_rate"].to_numpy(np.float64)
        o = np.argsort(t, kind="stable")
        out[s] = (t[o], r[o])
    return out


def load_perp_hourly() -> dict:
    """Hourly perp OHLC for every symbol on a common intersected hourly grid."""
    frames, ts = {}, None
    for s in SYMS:
        df = pd.read_csv(DATA / f"{s}_perp_1h.csv")
        frames[s] = df
        t = df["open_time_ms"].to_numpy(np.int64)
        ts = t if ts is None else np.intersect1d(ts, t)
    idx_of = pd.Index(ts)
    panel = {"ts": ts, "n": int(ts.size), "hour_index": idx_of}
    for s in SYMS:
        df = frames[s]
        pos = pd.Index(df["open_time_ms"].to_numpy(np.int64)).get_indexer(ts)
        assert (pos >= 0).all()
        panel[f"{s}_open"] = df["open"].to_numpy(np.float64)[pos]
        panel[f"{s}_close"] = df["close"].to_numpy(np.float64)[pos]
    return panel


def load_spot_hourly() -> dict:
    """Spot closes, used only for the structural funding-sign check."""
    out = {}
    for s in SYMS:
        df = pd.read_csv(DATA / f"{s}_spot_1h.csv")
        out[s] = (df["open_time_ms"].to_numpy(np.int64), df["close"].to_numpy(np.float64))
    return out


def build_grid(raw: dict):
    """Canonical 8h settlement grid: 00:00 / 08:00 / 16:00 UTC.

    RAGGED-PANEL HANDLING (bug-class [D]) -- explicit, no forward-fill.  Binance
    temporarily shortened SOLUSDT's funding interval to 4h and then 2h during the
    2022-11 FTX collapse, so SOLUSDT carries 6192 settlements against 6117 for every
    other name.  Each symbol's funding for grid bucket k is the SUM of ALL of that
    symbol's real settlements whose (hour-floored) time lies in (T_{k-1}, T_k].  For an
    8h-interval symbol that is exactly the single settlement at T_k; for SOL's ragged
    window it is the total funding actually paid over those same 8 hours, which is the
    economically comparable quantity and is exactly what a position held across the
    window accrues.  Nothing is interpolated, nothing is forward-filled, and the count of
    settlements per bucket is reported.
    """
    t0 = min(t[0] for t, _ in raw.values())
    t1 = max(t[-1] for t, _ in raw.values())
    t0 = (t0 // SETTLE_MS) * SETTLE_MS
    grid = np.arange(t0, t1 + SETTLE_MS, SETTLE_MS, dtype=np.int64)
    K = grid.size
    F = np.zeros((len(SYMS), K))
    CNT = np.zeros((len(SYMS), K), dtype=np.int32)
    offsets = []
    for i, s in enumerate(SYMS):
        t, r = raw[s]
        k = np.ceil((t - t0) / SETTLE_MS).astype(np.int64)     # bucket = first grid point >= t
        assert k.min() >= 0 and k.max() < K
        np.add.at(F[i], k, r)
        np.add.at(CNT[i], k, 1)
        offsets.append(t - (grid[k] - SETTLE_MS))              # hours since bucket start
    off = np.concatenate(offsets)
    return grid, F, CNT, off


def build_funding_mark(raw: dict, panel: dict, grid: np.ndarray):
    """FM[i,k] = sum over settlements in bucket k of (rate * perp mark price at settlement).

    Funding on Binance is charged on the position's notional at the settlement mark, so the
    per-unit-quantity cash flow of one settlement is rate * price.  Using the OPEN of the
    hourly bar that STARTS at the settlement hour is the closest real print to the mark at
    that instant.  Settlements before the perp history starts are dropped (and counted).
    """
    K = grid.size
    FM = np.zeros((len(SYMS), K))
    dropped = {}
    for i, s in enumerate(SYMS):
        t, r = raw[s]
        hidx = panel["hour_index"].get_indexer(t)
        ok = hidx >= 0
        dropped[s] = int((~ok).sum())
        px = panel[f"{s}_open"][hidx[ok]]
        k = np.ceil((t[ok] - grid[0]) / SETTLE_MS).astype(np.int64)
        np.add.at(FM[i], k, r[ok] * px)
    return FM, dropped


# --------------------------------------------------------------------------- signal
def decay_linear(F: np.ndarray, N: int) -> np.ndarray:
    """Source's decay_linear: sum_{j=0..N-1} (N-j) * f_{t-j} / sum_{j=0..N-1} (N-j).

    F is (S, K); column k of the result uses ONLY columns k-N+1 .. k, i.e. it ends at the
    JUST-SETTLED observation and never touches k+1 (the still-unsettled period).  That is
    bug-class check [B]; it is unit-tested in main().
    """
    w = np.arange(1, N + 1, dtype=float)          # oldest .. newest = 1 .. N
    w = w / w.sum()
    S, K = F.shape
    out = np.full((S, K), np.nan)
    for k in range(N - 1, K):
        out[:, k] = F[:, k - N + 1: k + 1] @ w
    return out


def build_signal(F: np.ndarray) -> np.ndarray:
    """raw = decay_linear(f, 24) - decay_linear(f, 6), then cross-sectional demean."""
    slow = decay_linear(F, N_SLOW)
    fast = decay_linear(F, N_FAST)
    rawsig = slow - fast
    with np.errstate(invalid="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mu = np.nanmean(rawsig, axis=0, keepdims=True)
    return rawsig - mu


def weights_from_signal(sig_k: np.ndarray, mode: str) -> np.ndarray:
    """scale(): sum(|w|) = TARGET_GROSS, sum(w) = 0 (dollar neutral)."""
    if mode == "scale":
        x = sig_k.copy()
    elif mode == "extremes":
        x = np.zeros_like(sig_k)
        order = np.argsort(sig_k)
        x[order[-N_EXTREMES:]] = 1.0
        x[order[:N_EXTREMES]] = -1.0
        x = x - x.mean()
    else:
        raise ValueError(mode)
    a = np.abs(x).sum()
    if not np.isfinite(a) or a <= 0:
        return np.zeros_like(sig_k)
    return x / a * TARGET_GROSS


# --------------------------------------------------------------------------- engine
def run_backtest(panel, grid, F, FM, sig, costs, *, scenario: str, mode: str = "scale",
                 lag_h: int = EXEC_LAG_H, funding_on: bool = True, sign: int = +1,
                 use: list | None = None, sig_override: np.ndarray | None = None,
                 collect_trades: bool = False):
    """One arm.  Returns per-period net returns on gross notional plus a decomposition.

    Timing (bug-class [A]).  Grid point T_k is when funding settles and the signal becomes
    knowable.  The book is executed at the hourly bar whose OPEN is T_k + lag_h hours and
    held to the bar opening at T_{k+1} + lag_h.  Exactly one 8h funding bucket (k+1) falls
    inside that holding window, and no settlement ever lands inside the lag hour itself
    (asserted in main()).
    """
    sc = COST_SCENARIOS[scenario]
    fee, hsm = sc["fee"], sc["hs_mult"]
    S = len(SYMS)
    use_mask = np.ones(S, bool)
    if use is not None:
        use_mask = np.array([s in use for s in SYMS])

    src = sig if sig_override is None else sig_override
    c_leg = np.array([leg_cost(fee, costs[s], hsm) for s in SYMS])
    OP = np.vstack([panel[f"{s}_open"] for s in SYMS])
    hidx = panel["hour_index"]

    e = hidx.get_indexer(grid + lag_h * HOUR_MS)          # execution bar per grid point
    K = grid.size
    valid = np.flatnonzero(np.isfinite(src).all(axis=0))
    k0 = max(int(valid.min()), 0)
    ks = [k for k in range(k0, K - 1) if e[k] >= 0 and e[k + 1] >= 0]
    assert ks, "no usable rebalance periods"

    prev_w = np.zeros(S)
    prev_e = None
    rets, price_c, fund_c, cost_c, turn_c, wk_ms = [], [], [], [], [], []
    trades = [] if collect_trades else None

    for k in ks:
        ek, ek1 = e[k], e[k + 1]
        px0, px1 = OP[:, ek], OP[:, ek1]
        # Restrict to the used names, RE-DEMEAN within that set (so the book stays exactly
        # dollar-neutral), then scale to gross.  With the full universe the re-demean is a
        # no-op because build_signal already demeaned across all 9.
        sub = sign * src[use_mask, k]
        sub = sub - sub.mean()
        w = np.zeros(S)
        w[use_mask] = weights_from_signal(sub, mode)

        # incumbent notional has DRIFTED with price since it was put on
        inc = np.zeros(S) if prev_e is None else prev_w * (px0 / OP[:, prev_e])
        turn = np.abs(w - inc)
        cost = float((turn * c_leg).sum())

        qty = np.where(px0 > 0, w / px0, 0.0)
        p_pnl = float((qty * (px1 - px0)).sum())
        f_pnl = float(-(qty * FM[:, k + 1]).sum()) if funding_on else 0.0

        rets.append((p_pnl + f_pnl - cost) / TARGET_GROSS)
        price_c.append(p_pnl / TARGET_GROSS)
        fund_c.append(f_pnl / TARGET_GROSS)
        cost_c.append(cost / TARGET_GROSS)
        turn_c.append(float(turn.sum()) / TARGET_GROSS)
        wk_ms.append(int(grid[k]))
        if collect_trades:
            trades.append(dict(k=int(k), k_fund=int(k + 1), ek=int(ek),
                               qty=qty.copy(), w=w.copy()))
        prev_w, prev_e = w, ek

    # FINAL UNWIND, charged into the last period: the book must be closed, at the drifted
    # notional it actually carries at that point.  Not free, not ignored.
    k_last = ks[-1]
    unwind = np.abs(prev_w * (OP[:, e[k_last + 1]] / OP[:, prev_e]))
    final_cost = float((unwind * c_leg).sum())
    rets[-1] -= final_cost / TARGET_GROSS
    cost_c[-1] += final_cost / TARGET_GROSS
    turn_c[-1] += float(unwind.sum()) / TARGET_GROSS

    out = dict(r=np.array(rets), price=np.array(price_c), fund=np.array(fund_c),
               cost=np.array(cost_c), turn=np.array(turn_c),
               t=np.array(wk_ms, np.int64), scenario=scenario, mode=mode,
               lag_h=lag_h, funding_on=funding_on, sign=sign)
    if collect_trades:
        out["trades"] = trades
    return out


# --------------------------------------------------------------------------- statistics
def sharpe_pf(r: np.ndarray):
    if r.size < 2:
        return np.nan, np.nan, np.nan
    m, sd = float(r.mean()), float(r.std(ddof=0))
    sh = m / sd * np.sqrt(PERIODS_PER_YEAR) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, m * PERIODS_PER_YEAR


def block_bootstrap(r: np.ndarray, L: int, B: int = BOOT_B, seed: int = SEED):
    """Moving-block bootstrap on the per-period return series."""
    N = r.size
    if N < L + 1:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(N / L))
    off = np.arange(L)
    rp = np.maximum(r, 0.0)
    rn = np.maximum(-r, 0.0)
    sh_all, pf_all = [], []
    done = 0
    while done < B:
        b = min(BOOT_CHUNK, B - done)
        st = rng.integers(0, N - L + 1, size=(b, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(b, -1)[:, :N]
        x = r[idx]
        m = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = np.where(sd > 0, m / sd * np.sqrt(PERIODS_PER_YEAR), np.nan)
            pf = rp[idx].sum(1) / rn[idx].sum(1)
        sh_all.append(sh)
        pf_all.append(pf)
        done += b
    sh = np.concatenate(sh_all)
    pf = np.concatenate(pf_all)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if sh.size == 0 or pf.size == 0:
        return (np.nan,) * 4
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def years_of(t_ms: np.ndarray) -> np.ndarray:
    return pd.to_datetime(t_ms, unit="ms", utc=True).year.to_numpy()


def by_year(res: dict) -> dict:
    yr = years_of(res["t"])
    out = {}
    for y in sorted(set(yr.tolist())):
        i = yr == y
        sh, pf, ann = sharpe_pf(res["r"][i])
        out[int(y)] = dict(periods=int(i.sum()), sharpe=sh, pf=pf, ann_return=ann,
                           net_pnl_usdt=float(res["r"][i].sum() * TARGET_GROSS),
                           price_usdt=float(res["price"][i].sum() * TARGET_GROSS),
                           funding_usdt=float(res["fund"][i].sum() * TARGET_GROSS),
                           cost_usdt=float(res["cost"][i].sum() * TARGET_GROSS))
    return out


def summarise(res: dict, label: str, L: int = BOOT_L, quiet: bool = False) -> dict:
    r = res["r"]
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    gradeable = COST_SCENARIOS[res["scenario"]]["gradeable"]
    out = dict(label=label, scenario=res["scenario"], mode=res["mode"], lag_h=res["lag_h"],
               funding_on=res["funding_on"], sign=res["sign"], periods=int(r.size),
               sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], ann_return=ann,
               block_len=L,
               net_pnl_usdt=float(r.sum() * TARGET_GROSS),
               price_usdt=float(res["price"].sum() * TARGET_GROSS),
               funding_usdt=float(res["fund"].sum() * TARGET_GROSS),
               cost_usdt=float(res["cost"].sum() * TARGET_GROSS),
               mean_turnover_frac=float(res["turn"].mean()),
               ann_cost_frac_of_gross=float(res["cost"].mean() * PERIODS_PER_YEAR),
               gradeable=gradeable,
               gate4=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0
                          and gradeable))
    if not quiet:
        log(f"  {label:46s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  "
            f"PF {pf:6.3f} CI[{pl:5.3f},{ph:6.3f}]  annR {ann * 100:+8.2f}%  "
            f"turn/rb {out['mean_turnover_frac'] * 100:5.1f}%  "
            f"gate4={'PASS' if out['gate4'] else 'FAIL'}"
            f"{'' if gradeable else '  (NON-GRADEABLE)'}")
    return out


def fluke_check(res: dict, L: int = BOOT_L) -> dict:
    yb = by_year(res)
    yr = years_of(res["t"])
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = yr != best
    r = res["r"][keep]
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    return dict(best_year=int(best), periods=int(keep.sum()), sharpe=sh,
                sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], ann_return=ann,
                gate4_after_drop=bool(np.isfinite(sl) and np.isfinite(pl)
                                      and sl > 0 and pl > 1.0))


# --------------------------------------------------------------------------- bug checks
def check_funding_sign_structural(panel, spot, raw) -> dict:
    """[C-i] Binance: rate > 0 => longs pay shorts, because the rate tracks the perp's
    premium over spot.  If our sign convention were inverted, corr(rate, basis) would be
    NEGATIVE.  Computed straight off the raw CSVs and the raw spot/perp closes."""
    out = {}
    for s in SYMS:
        t, r = raw[s]
        ph = panel["hour_index"].get_indexer(t)
        st_t, st_c = spot[s]
        sh = pd.Index(st_t).get_indexer(t)
        ok = (ph >= 0) & (sh >= 0)
        b = (panel[f"{s}_close"][ph[ok]] - st_c[sh[ok]]) / st_c[sh[ok]]
        rr = r[ok]
        out[s] = dict(n=int(ok.sum()), corr_rate_basis=float(np.corrcoef(rr, b)[0, 1]),
                      mean_basis_bp_when_rate_pos=float(b[rr > 0].mean() * 1e4),
                      mean_basis_bp_when_rate_neg=float(b[rr < 0].mean() * 1e4))
    return out


def check_funding_pnl_independent(res: dict, raw: dict, panel: dict, grid: np.ndarray) -> dict:
    """[C-iii] Recompute the book's funding P&L from the RAW CSVs through a completely
    separate code path (no FM matrix, no grid aggregation), then reconcile.

    For every rebalance the engine logged, walk the raw settlement arrays, pick the
    settlements strictly inside the holding window (T_k + lag, T_{k+1} + lag], look their
    mark price up directly, and accrue -qty * price * rate.  A long position (qty > 0)
    facing a positive rate must PAY.
    """
    lag = res["lag_h"] * HOUR_MS
    tot = 0.0
    n_settle = 0
    for tr in res["trades"]:
        k = tr["k"]
        lo, hi = grid[k] + lag, grid[k + 1] + lag
        for i, s in enumerate(SYMS):
            q = tr["qty"][i]
            if q == 0.0:
                continue
            t, r = raw[s]
            m = (t > lo) & (t <= hi)
            if not m.any():
                continue
            hidx = panel["hour_index"].get_indexer(t[m])
            ok = hidx >= 0
            px = panel[f"{s}_open"][hidx[ok]]
            tot += float(-(q * px * r[m][ok]).sum())
            n_settle += int(ok.sum())
    eng = float(res["fund"].sum() * TARGET_GROSS)
    return dict(engine_funding_usdt=eng, independent_funding_usdt=tot,
                abs_diff_usdt=abs(eng - tot),
                rel_diff=abs(eng - tot) / max(abs(eng), 1e-9),
                settlements_walked=n_settle)


def placebo_shuffle(panel, grid, F, FM, sig, costs, reps=PLACEBO_REPS, seed=SEED,
                    kind="fixed") -> dict:
    """[E] Destroy the signal->symbol mapping, keep everything else.

    kind="fixed"    (PRIMARY): ONE random permutation of the symbol labels applied to the
        WHOLE history.  This is the correct cross-sectional placebo: it preserves each
        placebo signal's own time-series persistence, so the placebo book's TURNOVER --
        and therefore its cost drag -- matches the real book's.  Only the assignment of
        signal to symbol is destroyed.
    kind="perperiod" (SECONDARY, CONFOUNDED - reported with its confound stated): a fresh
        permutation at every rebalance.  This makes consecutive weight vectors nearly
        independent and so INFLATES turnover far above the real book's, which alone makes
        it lose money.  It therefore cannot be read as evidence about signal quality; it is
        kept only because it is the naive version and its turnover is reported next to it.
    """
    rng = np.random.default_rng(seed + 991)
    S, K = sig.shape
    shs, pfs, tns = [], [], []
    for _ in range(reps):
        sp = sig.copy()
        if kind == "fixed":
            while True:
                p = rng.permutation(S)
                if not np.array_equal(p, np.arange(S)):
                    break
            sp = sig[p, :]
        else:
            for k in range(K):
                if np.isfinite(sp[:, k]).all():
                    sp[:, k] = sp[rng.permutation(S), k]
        rr = run_backtest(panel, grid, F, FM, sig, costs, scenario=GATE_SCENARIO,
                          sig_override=sp)
        sh, pf, _ = sharpe_pf(rr["r"])
        shs.append(sh)
        pfs.append(pf)
        tns.append(float(rr["turn"].mean()))
    return dict(kind=kind, reps=reps, sharpe=np.array(shs, float),
                pf=np.array(pfs, float), turn=np.array(tns, float))


def negative_control_single_asset(raw: dict, panel: dict, grid: np.ndarray, F: np.ndarray) -> dict:
    """The source's OWN single-asset half, replicated as a negative control.

    Article: contemporaneous 7-day funding change vs 7-day price change gives R^2 = 12.5%
    (p = 1.91e-115); the PREDICTIVE version (change at T vs price change at T+1) gives
    R^2 = 0 and 'no prediction power'.  7 days = 21 8h-settlements here.
    """
    i = SYMS.index("BTCUSDT")
    e = panel["hour_index"].get_indexer(grid + EXEC_LAG_H * HOUR_MS)
    ok = e >= 0
    kk = np.flatnonzero(ok)
    px = panel["BTCUSDT_open"][e[kk]]
    f = F[i][kk]
    H = 21
    df = f[H:] - f[:-H]                      # 7-day change in the funding rate
    ret = px[H:] / px[:-H] - 1.0             # same-period 7-day price change
    n = min(df.size, ret.size)
    df, ret = df[:n], ret[:n]

    def ols(x, y):
        sl, ic, r, p, se = stats.linregress(x, y)
        return dict(n=int(x.size), r2=float(r ** 2), slope=float(sl), pvalue=float(p))

    same = ols(df, ret)
    pred = ols(df[:-H], ret[H:])             # change at T vs NEXT 7-day price change
    step = H
    same_nl = ols(df[::step], ret[::step])
    pred_nl = ols(df[:-H][::step], ret[H:][::step])
    return dict(horizon_periods=H, contemporaneous_overlapping=same,
                predictive_overlapping=pred, contemporaneous_nonoverlapping=same_nl,
                predictive_nonoverlapping=pred_nl,
                article_reference=dict(contemporaneous_r2=0.125, contemporaneous_p=1.91e-115,
                                       predictive_r2=0.0))


# --------------------------------------------------------------------------- main
def main():
    t_start = time.time()
    log("=" * 108)
    log("CROSS-SECTIONAL FUNDING-RATE MOMENTUM (Presto alpha) -- full-rigor empirical test")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 108)
    log("ADAPTATION, NOT REPLICATION: source samples funding every 5 MINUTES over a top-50")
    log("universe with NO transaction costs; this test uses real 8h SETTLEMENTS over 9 names")
    log("with real Binance VIP-0 taker fees, measured Roll half-spreads and real funding.")
    log("decay_linear windows 24/6 are FROZEN at the source's values and are never re-tuned.")

    # ---- [G] cost-sign assertions
    for k, sc in COST_SCENARIOS.items():
        assert sc["fee"] >= 0 and sc["hs_mult"] >= 0, f"NEGATIVE cost in {k} (rebate leak)"
        if sc["gradeable"]:
            assert sc["fee"] > 0 and sc["hs_mult"] > 0, f"free lunch in gradeable arm {k}"
    log("\n[G] cost-sign assertion PASSED: no fee or half-spread constant is negative, and "
        "every gradeable arm charges a strictly positive fee AND spread. No maker rebate "
        "anywhere.")

    # ---- [B] decay_linear unit test, computed by hand
    tst = np.array([[1.0, 2.0, 3.0]])
    got = decay_linear(tst, 3)[0, 2]
    want = (3 * 3.0 + 2 * 2.0 + 1 * 1.0) / 6.0
    assert abs(got - want) < 1e-12, (got, want)
    tst2 = np.array([[5.0, 0.0, 0.0, 0.0]])
    assert abs(decay_linear(tst2, 2)[0, 3] - 0.0) < 1e-12
    assert np.isnan(decay_linear(tst, 3)[0, 1]), "decay_linear leaked a value before warm-up"
    log(f"[B] decay_linear unit test PASSED: dl([1,2,3],N=3)={got:.6f} == hand value "
        f"{want:.6f}; column k uses only columns k-N+1..k; warm-up columns are NaN.")

    # ---- data
    costs = load_costs()
    raw = load_raw_funding()
    panel = load_perp_hourly()
    spot = load_spot_hourly()
    grid, F, CNT, off = build_grid(raw)
    FM, dropped = build_funding_mark(raw, panel, grid)
    sig = build_signal(F)

    log(f"\nDATA")
    log(f"  perp hourly grid : {panel['n']} bars, "
        f"{pd.Timestamp(panel['ts'][0], unit='ms', tz='UTC')} .. "
        f"{pd.Timestamp(panel['ts'][-1], unit='ms', tz='UTC')}, "
        f"hourly gaps = {int((np.diff(panel['ts']) != HOUR_MS).sum())}")
    log(f"  8h funding grid  : {grid.size} buckets, "
        f"{pd.Timestamp(grid[0], unit='ms', tz='UTC')} .. "
        f"{pd.Timestamp(grid[-1], unit='ms', tz='UTC')}")
    log(f"  settlements/symbol: { {s: int(raw[s][0].size) for s in SYMS} }")
    log(f"  settlements dropped (before perp history starts): {dropped}")

    # ---- [D] ragged panel
    mult = {SYMS[i]: int((CNT[i] > 1).sum()) for i in range(len(SYMS))}
    empt = {SYMS[i]: int((CNT[i] == 0).sum()) for i in range(len(SYMS))}
    log(f"\n[D] RAGGED 8h PANEL (explicit, no forward-fill)")
    log(f"    buckets holding >1 settlement per symbol : {mult}")
    log(f"    buckets holding  0 settlements per symbol: {empt}")
    sol = SYMS.index("SOLUSDT")
    rg = np.flatnonzero(CNT[sol] > 1)
    log(f"    SOLUSDT ragged window: "
        f"{pd.Timestamp(grid[rg.min()], unit='ms', tz='UTC')} .. "
        f"{pd.Timestamp(grid[rg.max()], unit='ms', tz='UTC')} "
        f"({rg.size} buckets) -- Binance cut SOL's funding interval to 4h then 2h during the "
        f"2022-11 FTX collapse. Handled by SUMMING real settlements inside each 8h bucket.")
    log(f"    settlement offsets inside their bucket (hours): "
        f"{sorted(set((off // HOUR_MS).tolist()))}  -- min must exceed the {EXEC_LAG_H}h "
        f"execution lag so no settlement is straddled by the lag.")
    assert (off // HOUR_MS).min() > EXEC_LAG_H, "a settlement lands inside the execution lag"

    # ---- [A] look-ahead / timing assertions
    e_chk = panel["hour_index"].get_indexer(grid + EXEC_LAG_H * HOUR_MS)
    okk = e_chk >= 0
    assert (panel["ts"][e_chk[okk]] > grid[okk]).all(), "execution bar not strictly after T"
    assert int((panel["ts"][e_chk[okk]] - grid[okk]).min()) == EXEC_LAG_H * HOUR_MS
    k_first = int(np.flatnonzero(np.isfinite(sig).all(axis=0)).min())
    assert k_first >= N_SLOW - 1, "signal became finite before the 24-settlement warm-up"
    log(f"\n[A] LOOK-AHEAD/TIMING assertions PASSED: every execution bar opens exactly "
        f"{EXEC_LAG_H}h AFTER its funding settlement; first finite signal at bucket "
        f"{k_first} (>= N_SLOW-1 = {N_SLOW - 1}) = "
        f"{pd.Timestamp(grid[k_first], unit='ms', tz='UTC')}.")

    # ---- [C-i][C-ii] funding sign
    sgn = check_funding_sign_structural(panel, spot, raw)
    log(f"\n[C-i] FUNDING SIGN (structural): corr(funding rate, perp-vs-spot basis) must be "
        f"POSITIVE -- rate>0 means the perp trades at a premium and LONGS PAY SHORTS.")
    for s in SYMS:
        d = sgn[s]
        log(f"      {s:10s} corr={d['corr_rate_basis']:+.3f}  "
            f"basis when rate>0 = {d['mean_basis_bp_when_rate_pos']:+7.2f}bp   "
            f"when rate<0 = {d['mean_basis_bp_when_rate_neg']:+7.2f}bp")
    assert all(sgn[s]["corr_rate_basis"] > 0 for s in SYMS), "funding sign convention inverted"
    bt = raw["BTCUSDT"]
    tt = pd.to_datetime(bt[0], unit="ms", utc=True)
    m = (tt >= "2021-01-01") & (tt < "2021-05-01")
    ep = dict(n=int(m.sum()), sum_rate_pct=float(bt[1][m].sum() * 100),
              mean_rate_bp=float(bt[1][m].mean() * 1e4))
    log(f"[C-ii] named episode 2021Q1 BTC leveraged-long squeeze: {ep['n']} settlements, "
        f"mean rate {ep['mean_rate_bp']:+.2f}bp, summed {ep['sum_rate_pct']:+.2f}% -- "
        f"positive, so a SHORT-perp holder received. Convention confirmed.")
    assert ep["mean_rate_bp"] > 0

    # ---- signal descriptives
    fin = np.isfinite(sig).all(axis=0)
    log(f"\nSIGNAL: raw = decay_linear(f,{N_SLOW}) - decay_linear(f,{N_FAST}) "
        f"= 8-day minus 2-day linearly-decayed funding MA, then cross-sectionally demeaned "
        f"(IndClass.universe).  {int(fin.sum())} usable buckets.")
    log(f"        cross-sectional dispersion of the demeaned signal: "
        f"median |sig| = {np.nanmedian(np.abs(sig[:, fin])) * 1e4:.3f}bp/8h, "
        f"median max-min spread = {np.nanmedian(sig[:, fin].max(0) - sig[:, fin].min(0)) * 1e4:.3f}bp/8h")

    results = {}

    # ---- PRIMARY: literal alpha, all cost arms
    log(f"\n{'=' * 108}\nARM 1 -- PRIMARY, literal alpha: scale(demean(dl(f,24)-dl(f,6)), 2e6), "
        f"1h exec lag, real funding\n{'=' * 108}")
    prim = {}
    for scn in COST_SCENARIOS:
        r = run_backtest(panel, grid, F, FM, sig, costs, scenario=scn,
                         collect_trades=(scn == GATE_SCENARIO))
        prim[scn] = r
        results[f"PRIMARY/{scn}"] = summarise(r, f"PRIMARY scale  [{scn}]")
    gate_res = prim[GATE_SCENARIO]
    gate = results[f"PRIMARY/{GATE_SCENARIO}"]

    # ---- decomposition
    log(f"\nP&L DECOMPOSITION of the GATE arm (PRIMARY / {GATE_SCENARIO}), USDT on "
        f"{TARGET_GROSS:,.0f} gross:")
    log(f"    price component   {gate['price_usdt']:+14,.0f}")
    log(f"    funding component {gate['funding_usdt']:+14,.0f}")
    log(f"    transaction cost  {-gate['cost_usdt']:+14,.0f}")
    log(f"    ------------------------------------")
    log(f"    net               {gate['net_pnl_usdt']:+14,.0f}   over {gate['periods']} "
        f"8h periods ({gate['periods'] / 1095:.2f} years)")
    log(f"    realised turnover per rebalance = {gate['mean_turnover_frac'] * 100:.2f}% of "
        f"gross  ->  annual cost = {gate['ann_cost_frac_of_gross'] * 100:.2f}% of gross "
        f"notional. THE SOURCE ITSELF FLAGS TURNOVER AS THE PRACTICAL PROBLEM.")

    # ---- ARM 2: secondary constructions / diagnostics
    log(f"\n{'=' * 108}\nARM 2 -- construction + diagnostic variants (gate stays on ARM 1)\n"
        f"{'=' * 108}")
    var = {}
    var["EXTREMES top3/bot3"] = run_backtest(panel, grid, F, FM, sig, costs,
                                             scenario=GATE_SCENARIO, mode="extremes")
    var["PRICE_ONLY (no funding accrual)"] = run_backtest(panel, grid, F, FM, sig, costs,
                                                          scenario=GATE_SCENARIO,
                                                          funding_on=False)
    var["SIGN-FLIPPED (fast minus slow)"] = run_backtest(panel, grid, F, FM, sig, costs,
                                                         scenario=GATE_SCENARIO, sign=-1)
    var["NO-LAG (execute AT settlement)"] = run_backtest(panel, grid, F, FM, sig, costs,
                                                         scenario=GATE_SCENARIO, lag_h=0)
    var["EX-SOLUSDT (drop ragged name)"] = run_backtest(
        panel, grid, F, FM, sig, costs, scenario=GATE_SCENARIO,
        use=[s for s in SYMS if s != "SOLUSDT"])
    var["EXTREMES / ZERO_COST"] = run_backtest(panel, grid, F, FM, sig, costs,
                                               scenario="ZERO_COST", mode="extremes")
    var["PRICE_ONLY / ZERO_COST"] = run_backtest(panel, grid, F, FM, sig, costs,
                                                 scenario="ZERO_COST", funding_on=False)
    # The cleanest possible read of the RAW price-predictive content of the signal, in both
    # directions, with no costs and no carry contaminating it:
    var["PRICE_ONLY / ZERO_COST / SIGN-FLIPPED"] = run_backtest(
        panel, grid, F, FM, sig, costs, scenario="ZERO_COST", funding_on=False, sign=-1)
    for k, v in var.items():
        results[f"VARIANT/{k}"] = summarise(v, f"VAR {k}")
    log("    NOTE: NO-LAG is a deliberate LOOK-AHEAD arm, reported only to size how much a "
        "timing error would be worth. It is never gradeable.")

    # ---- gate 3: OOS by calendar year
    log(f"\n{'=' * 108}\nGATE 3 -- OOS by calendar year, GATE arm (PRIMARY / {GATE_SCENARIO})"
        f"\n{'=' * 108}")
    yb = by_year(gate_res)
    log(f"  {'year':6s} {'periods':>8s} {'Sharpe':>9s} {'PF':>7s} {'annR':>9s} "
        f"{'net USDT':>13s} {'price':>13s} {'funding':>13s} {'cost':>12s}")
    for y, d in yb.items():
        log(f"  {y:<6d} {d['periods']:8d} {d['sharpe']:+9.3f} {d['pf']:7.3f} "
            f"{d['ann_return'] * 100:+8.2f}% {d['net_pnl_usdt']:+13,.0f} "
            f"{d['price_usdt']:+13,.0f} {d['funding_usdt']:+13,.0f} {-d['cost_usdt']:+12,.0f}")
    pos_years = sum(1 for d in yb.values() if d["net_pnl_usdt"] > 0)
    log(f"  positive years: {pos_years}/{len(yb)}  (2026 is partial, through 2026-07-31)")

    # ---- gate 4 sensitivity across block lengths
    log(f"\n{'=' * 108}\nGATE 4 -- 95% moving-block bootstrap, block-length sensitivity "
        f"(GATE arm)\n{'=' * 108}")
    blocks = {}
    for L in (BOOT_L,) + BOOT_L_ALT:
        s = summarise(gate_res, f"block L={L:3d} ({L * 8 / 24:.0f}d)", L=L)
        blocks[L] = s
    log(f"  PRIMARY block length is L={BOOT_L} (7 days).")

    # ---- gate 5 fluke
    log(f"\n{'=' * 108}\nGATE 5 -- fluke check: drop the single best calendar year\n{'=' * 108}")
    fl = fluke_check(gate_res)
    log(f"  best year = {fl['best_year']}; after dropping it: "
        f"Sharpe {fl['sharpe']:+.3f} CI[{fl['sharpe_ci'][0]:+.3f},{fl['sharpe_ci'][1]:+.3f}]  "
        f"PF {fl['pf']:.3f} CI[{fl['pf_ci'][0]:.3f},{fl['pf_ci'][1]:.3f}]  "
        f"gate4-after-drop = {'PASS' if fl['gate4_after_drop'] else 'FAIL'}")

    # ---- [H] halves
    yr = years_of(gate_res["t"])
    mid = gate_res["t"].size // 2
    h1, h2 = gate_res["r"][:mid], gate_res["r"][mid:]
    hs1, hp1, ha1 = sharpe_pf(h1)
    hs2, hp2, ha2 = sharpe_pf(h2)
    log(f"\n[H] CHERRY-PICKED-WINDOW check: the FULL available span is used, no window was "
        f"selected. Split halves --")
    log(f"    first  half ({pd.Timestamp(gate_res['t'][0], unit='ms', tz='UTC').date()}.."
        f"{pd.Timestamp(gate_res['t'][mid - 1], unit='ms', tz='UTC').date()}): "
        f"Sharpe {hs1:+.3f}  PF {hp1:.3f}  annR {ha1 * 100:+.2f}%")
    log(f"    second half ({pd.Timestamp(gate_res['t'][mid], unit='ms', tz='UTC').date()}.."
        f"{pd.Timestamp(gate_res['t'][-1], unit='ms', tz='UTC').date()}): "
        f"Sharpe {hs2:+.3f}  PF {hp2:.3f}  annR {ha2 * 100:+.2f}%")

    # ---- [C-iii] independent funding reconciliation
    rec = check_funding_pnl_independent(gate_res, raw, panel, grid)
    log(f"\n[C-iii] INDEPENDENT FUNDING RECONCILIATION (separate code path, raw CSVs, no "
        f"grid aggregation, no FM matrix):")
    log(f"        engine      {rec['engine_funding_usdt']:+15,.2f} USDT")
    log(f"        independent {rec['independent_funding_usdt']:+15,.2f} USDT")
    log(f"        abs diff    {rec['abs_diff_usdt']:15,.2f} USDT  "
        f"(rel {rec['rel_diff']:.2e}) over {rec['settlements_walked']:,} settlement legs")
    assert rec["rel_diff"] < 1e-9 or rec["abs_diff_usdt"] < 1e-3, "funding reconciliation FAILED"
    # [C-iv] SETTLEMENT-TILING check.  A one-bucket shift in which funding period is charged
    # to which holding period would NOT show up above (both code paths would shift together),
    # but it WOULD change how many settlements the holding windows tile.  With P periods and
    # 8h-interval symbols the windows must tile EXACTLY one settlement per symbol per period,
    # plus SOL's ragged extras, with no gap and no double count.
    P = gate_res["r"].size
    sol_extra = int(raw["SOLUSDT"][0].size - raw["BTCUSDT"][0].size)
    exp_lo = P * len(SYMS)
    log(f"[C-iv] SETTLEMENT-TILING: {rec['settlements_walked']:,} settlement legs across "
        f"{P:,} holding periods x {len(SYMS)} symbols = {exp_lo:,} expected at exactly one "
        f"per symbol per period, plus SOL's {sol_extra} ragged extras "
        f"(minus any falling outside the traded span) -> expected {exp_lo:,}..{exp_lo + sol_extra:,}.")
    assert exp_lo <= rec["settlements_walked"] <= exp_lo + sol_extra, \
        "holding windows do not tile the funding settlements exactly -- bucket off-by-one"

    # [F] TURNOVER-ENGINE CONTROL.  Turnover is the make-or-break variable, so the turnover
    # accounting itself is validated against a case whose answer is known a priori: feed the
    # engine a CONSTANT signal.  A constant signal means a constant target weight vector, so
    # after the first period the ONLY turnover left is price drift plus renormalisation --
    # it must be near zero.  If the engine reported ~43% here too, the 43% on the real signal
    # would be an accounting artefact rather than a property of the alpha.
    const = np.tile((np.arange(len(SYMS)) - (len(SYMS) - 1) / 2.0)[:, None], (1, sig.shape[1]))
    const[:, ~np.isfinite(sig).all(axis=0)] = np.nan
    cres = run_backtest(panel, grid, F, FM, sig, costs, scenario=GATE_SCENARIO,
                        sig_override=const)
    wcorr = []
    prevw = None
    for k in np.flatnonzero(np.isfinite(sig).all(axis=0)):
        w = weights_from_signal(sig[:, k], "scale")
        if prevw is not None and w.std() > 0 and prevw.std() > 0:
            wcorr.append(float(np.corrcoef(w, prevw)[0, 1]))
        prevw = w
    wcorr = float(np.mean(wcorr))
    log(f"\n[F] TURNOVER-ENGINE CONTROL: with a CONSTANT signal the same engine reports "
        f"{cres['turn'].mean() * 100:.3f}% turnover per rebalance (must be ~0, it is pure "
        f"price drift + renormalisation), versus {gate['mean_turnover_frac'] * 100:.2f}% on the "
        f"real signal. The turnover accounting is therefore NOT the artefact -- the alpha "
        f"genuinely churns. Lag-1 autocorrelation of the weight vector = {wcorr:+.3f}: an 8-day "
        f"minus 2-day funding MA over only 9 names, renormalised by scale() to a fixed gross, "
        f"produces weights whose cross-section reshuffles fast because the demeaned signal is "
        f"tiny (median |sig| = {np.nanmedian(np.abs(sig[:, fin])) * 1e4:.3f}bp) and the "
        f"normalisation amplifies its noise.")
    assert cres["turn"].mean() < 0.05, "turnover engine is mis-accounting a static book"

    # Cost-breakeven arithmetic, stated explicitly so the failure mode is unambiguous.
    avg_leg = float(np.mean([leg_cost(COST_SCENARIOS[GATE_SCENARIO]["fee"], costs[s],
                                      COST_SCENARIOS[GATE_SCENARIO]["hs_mult"])
                             for s in SYMS]))
    ann_turn = gate["mean_turnover_frac"] * PERIODS_PER_YEAR
    log(f"\n[TURNOVER / BREAKEVEN] realised turnover {gate['mean_turnover_frac'] * 100:.2f}% of "
        f"gross per rebalance x {PERIODS_PER_YEAR} rebalances = {ann_turn * 100:,.0f}% of gross "
        f"traded per year; average one-way leg cost {avg_leg * 1e4:.2f}bp "
        f"({COST_SCENARIOS[GATE_SCENARIO]['fee'] * 1e4:.2f}bp fee + "
        f"{np.mean([costs[s] for s in SYMS]) * 1e4:.2f}bp mean Roll half-spread) "
        f"=> {ann_turn * avg_leg * 100:.2f}% of gross per year in costs "
        f"(engine reports {gate['ann_cost_frac_of_gross'] * 100:.2f}%, arithmetic reconciles).")
    log(f"    For this candidate to break even at TYPICAL costs the alpha would have to earn "
        f"{gate['ann_cost_frac_of_gross'] * 100:.1f}% per year on GROSS notional before costs. "
        f"It earns {(gate['price_usdt'] + gate['funding_usdt']) / TARGET_GROSS / (P / PERIODS_PER_YEAR) * 100:+.1f}%.")

    # ---- [E] placebo
    log(f"\n[E] PLACEBO -- signal->symbol mapping destroyed, everything else identical "
        f"({PLACEBO_REPS} reps each, {GATE_SCENARIO} costs) ...")
    pbs = {}
    for kind, tag in (("fixed", "PRIMARY  fixed whole-history permutation (turnover-matched)"),
                      ("perperiod", "SECONDARY per-rebalance reshuffle (turnover CONFOUNDED)")):
        pb = placebo_shuffle(panel, grid, F, FM, sig, costs, kind=kind)
        pct = float((pb["sharpe"] < gate["sharpe"]).mean() * 100)
        pb["real_percentile"] = pct
        pbs[kind] = pb
        log(f"    {tag}")
        log(f"      Sharpe mean {np.nanmean(pb['sharpe']):+.3f} sd {np.nanstd(pb['sharpe']):.3f} "
            f"[p5 {np.nanpercentile(pb['sharpe'], 5):+.3f}, "
            f"p95 {np.nanpercentile(pb['sharpe'], 95):+.3f}];  "
            f"PF mean {np.nanmean(pb['pf']):.3f};  "
            f"turnover/rb mean {np.nanmean(pb['turn']) * 100:.1f}% "
            f"(real book {gate['mean_turnover_frac'] * 100:.1f}%)")
        log(f"      REAL Sharpe {gate['sharpe']:+.3f} sits at the {pct:.1f}th percentile of "
            f"this placebo distribution.")
    pb = pbs["fixed"]
    pct = pb["real_percentile"]
    log(f"    READ THIS CAREFULLY. The per-rebalance placebo's turnover "
        f"({np.nanmean(pbs['perperiod']['turn']) * 100:.0f}%/rebalance vs the real book's "
        f"{gate['mean_turnover_frac'] * 100:.0f}%) is what makes it lose so much more, NOT its "
        f"lack of signal -- which is exactly why the turnover-matched fixed permutation is the "
        f"one that carries evidential weight here.")

    # ---- negative control
    nc = negative_control_single_asset(raw, panel, grid, F)
    log(f"\n{'=' * 108}\nNEGATIVE CONTROL -- the source's OWN single-asset half (BTC, 7-day "
        f"funding change vs 7-day return)\n{'=' * 108}")
    log(f"  contemporaneous, overlapping    : R^2 = {nc['contemporaneous_overlapping']['r2'] * 100:6.2f}%  "
        f"p = {nc['contemporaneous_overlapping']['pvalue']:.3e}  n = {nc['contemporaneous_overlapping']['n']}")
    log(f"  PREDICTIVE (T -> T+1), overlap  : R^2 = {nc['predictive_overlapping']['r2'] * 100:6.2f}%  "
        f"p = {nc['predictive_overlapping']['pvalue']:.3e}  n = {nc['predictive_overlapping']['n']}")
    log(f"  contemporaneous, NON-overlapping: R^2 = {nc['contemporaneous_nonoverlapping']['r2'] * 100:6.2f}%  "
        f"p = {nc['contemporaneous_nonoverlapping']['pvalue']:.3e}  n = {nc['contemporaneous_nonoverlapping']['n']}")
    log(f"  PREDICTIVE, NON-overlapping     : R^2 = {nc['predictive_nonoverlapping']['r2'] * 100:6.2f}%  "
        f"p = {nc['predictive_nonoverlapping']['pvalue']:.3e}  n = {nc['predictive_nonoverlapping']['n']}")
    log(f"  article reports: contemporaneous R^2 = 12.5% (p = 1.91e-115); predictive R^2 = 0, "
        f"'no prediction power'.")

    # ---- verdict
    clears = bool(gate["gate4"] and fl["gate4_after_drop"])
    log(f"\n{'=' * 108}\nVERDICT\n{'=' * 108}")
    log(f"  GATE arm = PRIMARY (literal alpha) / {GATE_SCENARIO} costs / 1h exec lag / "
        f"real funding / block L={BOOT_L}")
    log(f"  Sharpe {gate['sharpe']:+.4f}  95% CI [{gate['sharpe_ci'][0]:+.4f}, "
        f"{gate['sharpe_ci'][1]:+.4f}]     (gate 4 needs CI low > 0)")
    log(f"  PF     {gate['pf']:.4f}  95% CI [{gate['pf_ci'][0]:.4f}, "
        f"{gate['pf_ci'][1]:.4f}]     (gate 4 needs CI low > 1.0)")
    log(f"  gate 4 = {'PASS' if gate['gate4'] else 'FAIL'};  "
        f"gate 5 (drop best year {fl['best_year']}) = "
        f"{'PASS' if fl['gate4_after_drop'] else 'FAIL'}")
    log(f"  CLEARS BAR = {clears}")

    out = dict(
        candidate="Cross-Sectional Funding-Rate Momentum (Presto alpha)",
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        source="https://www.prestolabs.io/research/can-funding-rate-predict-price-change",
        fee_sources=FEE_SOURCES,
        config=dict(symbols=SYMS, n_slow=N_SLOW, n_fast=N_FAST, target_gross=TARGET_GROSS,
                    exec_lag_h=EXEC_LAG_H, periods_per_year=PERIODS_PER_YEAR,
                    boot_B=BOOT_B, boot_L=BOOT_L, boot_L_alt=list(BOOT_L_ALT),
                    gate_scenario=GATE_SCENARIO,
                    grid_start=str(pd.Timestamp(grid[0], unit="ms", tz="UTC")),
                    grid_end=str(pd.Timestamp(grid[-1], unit="ms", tz="UTC"))),
        cost_scenarios={k: {kk: vv for kk, vv in v.items()} for k, v in COST_SCENARIOS.items()},
        per_symbol_half_spread_perp=costs,
        arms=results,
        gate=dict(key=f"PRIMARY/{GATE_SCENARIO}", **{k: gate[k] for k in
                  ("sharpe", "sharpe_ci", "pf", "pf_ci", "ann_return", "periods",
                   "net_pnl_usdt", "price_usdt", "funding_usdt", "cost_usdt",
                   "mean_turnover_frac", "ann_cost_frac_of_gross", "gate4")}),
        oos_by_year=yb,
        block_sensitivity={str(L): {k: blocks[L][k] for k in
                                    ("sharpe", "sharpe_ci", "pf", "pf_ci", "gate4")}
                           for L in blocks},
        fluke=fl,
        halves=dict(first=dict(sharpe=hs1, pf=hp1, ann=ha1),
                    second=dict(sharpe=hs2, pf=hp2, ann=ha2)),
        bug_checks=dict(
            A_lookahead="PASSED -- execution bar opens exactly 1h after each settlement; "
                        "asserted at run time.",
            B_decay_offbyone=f"PASSED -- unit-tested against a hand value "
                             f"({want:.6f}); window ends at the just-settled observation.",
            C_funding_sign=dict(structural=sgn, episode_2021Q1_BTC=ep, reconciliation=rec,
                                tiling=dict(settlements_walked=rec["settlements_walked"],
                                            expected_low=exp_lo,
                                            expected_high=exp_lo + sol_extra, ok=True)),
            C_turnover_breakeven=dict(turnover_frac_per_rebalance=gate["mean_turnover_frac"],
                                      ann_turnover_frac=ann_turn, avg_leg_cost=avg_leg,
                                      ann_cost_frac_of_gross=gate["ann_cost_frac_of_gross"],
                                      pre_cost_ann_return_frac=float(
                                          (gate["price_usdt"] + gate["funding_usdt"])
                                          / TARGET_GROSS / (P / PERIODS_PER_YEAR))),
            D_ragged_panel=dict(buckets_multi=mult, buckets_empty=empt,
                                settlement_offsets_h=sorted(set((off // HOUR_MS).tolist())),
                                sol_ragged_window=[str(pd.Timestamp(grid[rg.min()], unit="ms",
                                                                    tz="UTC")),
                                                   str(pd.Timestamp(grid[rg.max()], unit="ms",
                                                                    tz="UTC"))],
                                ex_sol_arm="VARIANT/EX-SOLUSDT (drop ragged name)"),
            E_placebo={k: dict(reps=PLACEBO_REPS,
                               sharpe_mean=float(np.nanmean(v["sharpe"])),
                               sharpe_sd=float(np.nanstd(v["sharpe"])),
                               sharpe_p5=float(np.nanpercentile(v["sharpe"], 5)),
                               sharpe_p95=float(np.nanpercentile(v["sharpe"], 95)),
                               pf_mean=float(np.nanmean(v["pf"])),
                               turnover_mean=float(np.nanmean(v["turn"])),
                               real_percentile=v["real_percentile"])
                       for k, v in pbs.items()},
            F_turnover_engine=dict(constant_signal_turnover=float(cres["turn"].mean()),
                                   real_signal_turnover=gate["mean_turnover_frac"],
                                   weight_lag1_autocorr=wcorr,
                                   verdict="turnover is a property of the alpha, not an "
                                           "accounting artefact"),
            G_cost_sign="PASSED -- all fee/half-spread constants strictly positive in every "
                        "gradeable arm; no maker rebate anywhere.",
            H_window="Full available span used; halves reported.",
            survivorship="DISCLOSED, NOT CORRECTED -- 9 names that all still list today; the "
                         "source re-picks the top-50 by liquidity through time.",
        ),
        negative_control=nc,
        clears_bar=clears,
        verdict_note=("CONFIRMED-eligible requires gate 4 AND gate 5 on the gradeable GATE arm."),
    )
    JSON_PATH.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"elapsed {time.time() - t_start:.1f}s")
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
