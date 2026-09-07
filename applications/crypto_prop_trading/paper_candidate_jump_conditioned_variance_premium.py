"""Jump-Share-Conditioned Short Variance Premium (BTC/ETH DVOL) -- full-rigor empirical test.

CANDIDATE (cycle 2 -- the pre-planned FAIR REPLICATION CHECK of cycle 1's DVOL VRP)
------------------------------------------------------------------------------------
Angle:      BTC-specific volatility risk premium, conditioned on realised jump activity.
HONEST FRAMING: this is NOT a new economic mechanism.  The harvested return source is
            the same DVOL-vs-realised-variance wedge that cycle 1
            (paper_candidate_dvol_variance_risk_premium.py) already tested and rejected
            (portfolio cleared gate 4, failed gate 5: drop-2021 Sharpe 0.431 CI[-0.349,
            1.126], PF 1.468 CI[0.760, 2.925]).  What is new is a CAUSAL, literature-
            specified conditioning/sizing variable replacing cycle 1's flat sizing --
            and cycle 1's ex-post "it was all 2021" diagnosis becomes a pre-registered
            test: does a legitimate ex-ante conditioner concentrate exposure in the right
            windows, or does it merely re-select 2021 wearing a new hat?
Mechanism:  the variance risk premium is time-varying, and investors' willingness to pay
            for jump protection rises immediately after realised jump activity, so a
            short-variance seller sized on trailing realised jump share should be large
            exactly when the premium is genuinely elevated.
Sources:    Todorov (2010), "Variance Risk-Premium Dynamics: The Role of Jumps", RFS
            23(1):345-383 -- the Barndorff-Nielsen/Shephard (BNS) realised-variance vs
            bipower-variation split and the finding that the jump component of the
            premium is predictable from trailing jump activity.
            Raj & Selvaraju (2026), Economic Modelling 160 -- Bitcoin jump intensity is
            real, time-varying and autoregressive (BTC-specific corroboration).
            Chen & Yang (2024), Financial Innovation 10(1):132 -- realised jump variation
            tracks the jump risk priced into Bitcoin OPTIONS (bridges the signal to the
            DVOL side of the wedge rather than only the spot side).
            NOTE: no headline P&L from any source is used, targeted or compared against.

EXTRACTED RULE (pre-registered, implemented verbatim)
-----------------------------------------------------
On hourly log returns r_i within the trailing window W = 30 calendar days, using ONLY
bars whose close is at or before the DVOL read at t (00:00 UTC):
    RV_t = sum r_i^2
    BV_t = (pi/2) * (n/(n-1)) * sum |r_i| |r_{i-1}|          (BNS bipower variation)
    JV_t = max(RV_t - BV_t, 0)
    JS_t = JV_t / RV_t                                          (jump share, in [0,1))
The TRADED POSITION IS UNCHANGED from cycle 1: the same non-overlapping 30-day short
variance-swap replication against DVOL, same phase-0 entry dates, same three real cost
arms, same idealised payoff N*(K_var - RV_fwd^2) - costs, same 50/50 BTC+ETH headline.
The SINGLE new element is the entry size:
    w_t = causal ECDF percentile of JS_t among {JS_s : s <= t}, clipped to [0,1],
replacing cycle 1's w_t = 1.

PRE-REGISTERED PARAMETERS (all fixed before any P&L was computed; nothing tuned):
  * W = 30 days of hourly returns (720 bars).  Hourly because the only local spot data
    that covers the full 2021-2026 DVOL span is hourly.
  * PRIMARY percentile map: EXPANDING causal ECDF including the current value, emitted
    only once >= 30 daily JS observations exist.  JS history starts 2021-01-31 (first
    date with a full 30-day trailing hourly window), so 53 observations exist at the
    first DVOL entry (2021-03-24) and the burn-in NEVER binds: all 65 cycle-1 entries
    stay active, which is what makes the comparison like-for-like.
  * PRE-DECLARED VARIANT (reported, not selected from): 365-day ROLLING ECDF, falling
    back to the expanding ECDF while fewer than 365 observations exist.
  * No burn-in-driven skipping, no thresholds, no leverage above 1.

SAMPLING-CHOICE DISCLOSURE (required)
-------------------------------------
Todorov (2010) runs the BNS split on 5-MINUTE returns.  The 1-minute data in
data/crypto_lowcap/ spans only 2024-08-01 .. 2026-07-31 and carries close/volume only,
so it cannot cover 2021-2024.  Bipower variation is therefore run on HOURLY returns over
the full span.  Hourly sampling is a legitimate BNS input (less microstructure-noise
bias) but has materially LOWER JUMP-DETECTION POWER than 5-minute sampling: with 720
returns per window instead of 8,640, a jump must be larger relative to the hourly
diffusive move to register, and JS is noisier.  Parity with Todorov's estimator is NOT
claimed.  The 1-minute data, subsampled to 5-minute returns, is used ONLY as a
2024-08 .. 2026-07 robustness sub-sample (section [R]).  Seven 2-5 hour Binance
maintenance gaps in the hourly file (identical for BTC and ETH) are forward-filled on a
complete hourly grid, so each gap's move lands on the first bar after it.

WHAT WOULD COUNT, STATED UP FRONT
---------------------------------
CONFIRMED-eligible ONLY if the pre-declared 50/50 BTC+ETH PORTFOLIO under the TYPICAL
cost arm clears gate 4 (Sharpe CI low > 0 AND PF CI low > 1) AND gate 5 (drop the best
calendar year -- which was 2021 in cycle 1 -- AND drop 2021 explicitly, and still clear
gate 4).  BTC-alone passing is explicitly NOT a pass: selecting BTC after seeing ETH fail
was precisely cycle 1's identified trap.
MANDATORY DIAGNOSTIC (reported whatever the outcome): the correlation between JS_t (and
w_t) and calendar-2021 membership, and the share of total P&L the overlay draws from
2021.  If the overlay "passes" mainly by up-weighting 2021, that is the re-selection trap
in a new hat and is declared as such.
The asymmetric value: a CLEAN FAILURE closes the VRP angle properly and retires the open
"maybe conditioning would have helped" question -- a real result, not a wasted cycle.

CODE REUSE (explicit)
---------------------
IMPORTED and used UNMODIFIED from paper_candidate_dvol_variance_risk_premium.py (the
module is imported, not copied, so these are the literal same code objects cycle 1 ran):
  * the verbatim STANDARD (non-VIP) Deribit fee table + its August-2026 source citation
    (via its own verbatim import of applications/problem19_mot_bridge/p19g_costs.py),
  * the three cost arms (OPTIMISTIC maker / TYPICAL half-spread taker <-- HEADLINE /
    PESSIMISTIC full-spread 2x-taker with the constant-maturity roll) and ZERO-COST,
  * load_dvol / load_spot / load_funding / load_chain, smile calibration
    (calibrate_lambda), static_cost, the option delivery-fee path, the netted futures
    hedge, run_trades (both the idealised and the ARM-2 full-replication engines),
  * build_panel (the daily panel with the causal carry and the forward RV),
  * mbb_ci (moving-block bootstrap, same seed), sharpe, pfactor, clears_gate, by_year,
    nw_t, fmt_stat.
The ONLY change to the trade engine is the sizer: size_jumpshare is registered into the
module's own SIZERS hook dict alongside size_flat / size_strikenorm / size_spread.
BUILT FRESH here: the hourly loader on a complete grid, the BNS realised/bipower/jump
  share estimator (generic over bar frequency so the 5-minute robustness check uses the
  identical code path), the causal ECDF percentile maps (expanding, rolling, and a
  deliberately NON-causal full-sample rank kept only for the bug check), the mandatory
  2021-concentration diagnostic, the within-year / between-year attribution, the
  permutation and reversed-sizer placebos, the sizer-specific bug checks, and the
  regression check that the flat sizer reproduces cycle 1's stored numbers exactly.
NOT USED: applications/problem7_statarb_* (cointegration / perp-basis stat-arb under a
  statistical-power framing; nothing there bears on a variance premium).

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
---------------------------------------------------------------------------------------
1. strictly causal: DVOL read at 00:00 UTC (the OPEN of the 00:00-stamped 12h candle);
   the sizer uses only hourly bars closing at or before that instant; the percentile map
   is expanding/rolling, never full-sample ranked; forward RV uses only closes strictly
   after.  All three asserted at run time ([B1], [B2], [B3]).
2. full available real-data span (2021-03-24 .. 2026-07-31), real costs, no cost-free
   headline (the zero-cost arm is printed as a diagnostic only).
3. OOS by calendar year (2021 partial from 03-24, 2022-2025 full, 2026 partial) -- the
   span is 5.3 years so calendar year is the right granularity.
4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor, BOTH lower
   bounds must exclude breakeven.
5. fluke-window check: drop the best calendar year AND drop 2021, must still clear 4.
6. explicit bug-class checks, by name: DVOL-timestamp look-ahead re-run under the new
   sizer [B1]; sizer window strictly before the read, with the off-by-one contaminated
   version priced [B2]; percentile map causal, with the full-sample-ranked version priced
   [B3]; cost/funding sign and N in [0,1] [B4]; overlay == w * flat trade-by-trade [B5];
   cycle-1 regression [B6]; roll-phase cherry-pick [B7]; block-length sensitivity [B8];
   reversed-sizer and permutation placebos [B9]; selection disclosure [B10].

Run:  python paper_candidate_jump_conditioned_variance_premium.py
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_dvol_variance_risk_premium as C1  # noqa: E402  (imported, not copied)

ROOT = C1.ROOT
PERP_DIR = C1.PERP_DIR
LOWCAP_DIR = C1.LOWCAP_DIR
RES = HERE / "results_jump_conditioned_vrp"
RES.mkdir(exist_ok=True)
C1_RESULTS = C1.RES / "dvol_vrp_results.json"

TAU_D, ANN, CCYS, SPOT_SYM = C1.TAU_D, C1.ANN, C1.CCYS, C1.SPOT_SYM
PPY = C1.PPY_MONTHLY
HEADLINE_ARM, ZERO_ARM = C1.HEADLINE_ARM, C1.ZERO_ARM
N_VAR_USD, CAP_MULT = C1.N_VAR_USD, C1.CAP_MULT
RUN_DATE = "2026-09-08"

# ----------------------------------------------------------------- pre-registered sizer
W_D = 30                               # trailing window, calendar days
PCT_MIN_HIST = 30                      # expanding ECDF burn-in (never binds -- see docstring)
ROLL_D = 365                           # pre-declared rolling variant
N_PERM = 5000                          # permutation placebo draws
SEED_PERM = C1.SEED + 1
SUB_5M_START = pd.Timestamp("2024-08-01", tz="UTC")

FEE_SOURCE = (C1.FEE_SOURCE.replace("Re-affirmed as the cost basis for this run on 2026-09-07 (today)",
                                    f"Re-affirmed as the cost basis for this run on {RUN_DATE} (today)"))

LOG: list[str] = []


def log(s: str = "") -> None:
    print(s)
    LOG.append(s)


# ============================================================ hourly data + BNS estimator
def _ns(idx: pd.DatetimeIndex) -> np.ndarray:
    """Integer NANOSECOND clock, explicitly.  pandas >= 3 keeps `unit='ms'` timestamps at
    millisecond resolution, so a bare .asi8 would silently be in ms and any hard-coded
    ns offset would be off by 1e6."""
    return np.asarray(idx.as_unit("ns").asi8, dtype=np.int64)


def load_hourly_close(ccy: str) -> tuple[pd.Series, int]:
    """Real Binance spot 1h CLOSE on a COMPLETE hourly grid.  Bar k is stamped at its
    OPEN; its close is the last trade before open+1h.  Missing hours (7 real Binance
    maintenance gaps of 2-5h, identical for BTC and ETH) are forward-filled so the gap's
    move lands on the first bar after the gap rather than being dropped."""
    df = pd.read_csv(PERP_DIR / f"{SPOT_SYM[ccy]}_spot_1h.csv")
    t = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
    s = pd.Series(df["close"].to_numpy(float), index=t).sort_index()
    full = pd.date_range(s.index[0], s.index[-1], freq="1h", tz="UTC")
    n_missing = int(len(full) - len(s))
    return s.reindex(full).ffill(), n_missing


def bns_from_returns(r: np.ndarray, end_ns: np.ndarray, dates: pd.DatetimeIndex,
                     win_days: int = W_D, shift_bars: int = 0) -> pd.DataFrame:
    """Generic BNS split on ANY bar frequency.

    r[k]      : log return of bar k;  end_ns[k] : the bar's CLOSE instant (ns since epoch,
                sorted).  The window for decision date D contains every bar with
                D - win_days < end <= D, i.e. bars that have CLOSED by the read instant.
    shift_bars: 0 for the causal estimator.  +1 builds the deliberately CONTAMINATED
                off-by-one version (window slid one bar forward so it includes the bar
                that closes one bar-length AFTER the read) for bug check [B2].
    Returns RV, BV, JV, JS, n (finite returns in the window) indexed by D."""
    ar = np.abs(r)
    x = np.concatenate([[np.nan], ar[1:] * ar[:-1]])          # x[k] = |r_k| |r_{k-1}|
    fin = np.isfinite(r).astype(float)
    cs2 = np.concatenate([[0.0], np.nancumsum(r ** 2)])
    csx = np.concatenate([[0.0], np.nancumsum(x)])
    csn = np.concatenate([[0.0], np.cumsum(fin)])
    assert end_ns.dtype == np.int64 and np.all(np.diff(end_ns) > 0), "end_ns must be sorted int64 ns"
    d_ns = _ns(dates)
    lo0 = np.searchsorted(end_ns, d_ns - win_days * 86_400_000_000_000, side="right")
    hi0 = np.searchsorted(end_ns, d_ns, side="right")          # count of bars with end <= D
    lo, hi = lo0 + shift_bars, hi0 + shift_bars
    ok = (lo >= 1) & (hi <= len(r)) & (hi - lo >= 10)
    rv = np.full(len(dates), np.nan)
    bv = np.full(len(dates), np.nan)
    n = np.full(len(dates), np.nan)
    rv[ok] = cs2[hi[ok]] - cs2[lo[ok]]
    n[ok] = csn[hi[ok]] - csn[lo[ok]]
    # bipower uses the n-1 ADJACENT products strictly inside the window: x[lo+1 .. hi-1]
    bv[ok] = (math.pi / 2.0) * (n[ok] / (n[ok] - 1.0)) * (csx[hi[ok]] - csx[lo[ok] + 1])
    jv = np.where(np.isfinite(rv), np.maximum(rv - bv, 0.0), np.nan)
    js = np.where(rv > 0, jv / np.where(rv > 0, rv, 1.0), np.nan)
    out = pd.DataFrame({"rv": rv, "bv": bv, "jv": jv, "js": js, "n": n,
                        "k_lo": lo, "k_hi": hi}, index=dates)
    return out[np.isfinite(out["js"])]


def bns_hourly(ccy: str, shift_bars: int = 0) -> tuple[pd.DataFrame, dict]:
    close, n_missing = load_hourly_close(ccy)
    lc = np.log(close.to_numpy(float))
    r = np.concatenate([[np.nan], np.diff(lc)])
    end = _ns(close.index + pd.Timedelta(hours=1))
    # candidate decision dates: every 00:00 UTC in the file
    dates = pd.DatetimeIndex(close.index[close.index.hour == 0])
    out = bns_from_returns(r, end, dates, W_D, shift_bars)
    meta = dict(n_bars=int(len(close)), n_missing_filled=n_missing,
                first=str(close.index[0]), last=str(close.index[-1]),
                end_ns=end, r=r)
    return out, meta


def bns_5min(ccy: str) -> pd.DataFrame:
    """Todorov's own 5-minute sampling, on the real local 1-minute closes (2024-08-01+).
    The 5-minute close is the close of the 1m bar whose open minute is 4 mod 5, i.e. the
    price at the END of each 5-minute block."""
    z = np.load(LOWCAP_DIR / f"{SPOT_SYM[ccy]}_1m.npz")
    tm = pd.to_datetime(z["open_ms"].astype("int64"), unit="ms", utc=True)
    m = (tm.minute % 5) == 4
    c5 = pd.Series(z["close"][m].astype(float), index=tm[m])
    end = _ns(c5.index + pd.Timedelta(minutes=1))                    # block end instants
    r = np.concatenate([[np.nan], np.diff(np.log(c5.to_numpy()))])
    dates = pd.DatetimeIndex(c5.index[(c5.index.hour == 0) & (c5.index.minute == 4)]).normalize()
    return bns_from_returns(r, end, dates, W_D, 0)


# ============================================================ causal percentile maps
def ecdf_expanding(js: np.ndarray, min_hist: int = PCT_MIN_HIST) -> np.ndarray:
    """w_t = #{s <= t : JS_s <= JS_t} / #{s <= t}.  Uses ONLY data up to and including t."""
    n = len(js)
    w = np.full(n, np.nan)
    for t in range(n):
        if not np.isfinite(js[t]):
            continue
        h = js[:t + 1]
        h = h[np.isfinite(h)]
        if len(h) < min_hist:
            continue
        w[t] = float(np.mean(h <= js[t]))
    return w


def ecdf_rolling(js: np.ndarray, window: int = ROLL_D, min_hist: int = PCT_MIN_HIST) -> np.ndarray:
    """Same, over the most recent min(window, all) observations -- expanding fallback
    while fewer than `window` observations exist (pre-declared)."""
    n = len(js)
    w = np.full(n, np.nan)
    for t in range(n):
        if not np.isfinite(js[t]):
            continue
        h = js[max(0, t - window + 1):t + 1]
        h = h[np.isfinite(h)]
        if len(h) < min_hist:
            continue
        w[t] = float(np.mean(h <= js[t]))
    return w


def ecdf_fullsample_WRONG(js: np.ndarray) -> np.ndarray:
    """DELIBERATELY NON-CAUSAL: rank against the WHOLE sample.  Exists only so bug check
    [B3] can price what that look-ahead would have been worth.  Never traded."""
    h = js[np.isfinite(js)]
    return np.array([float(np.mean(h <= v)) if np.isfinite(v) else np.nan for v in js])


# ============================================================ the new sizer (the ONLY engine change)
def _make_sizer(field: str):
    def sizer(P: dict, i: int, hist: dict) -> float:
        w = P[field][i]
        return float(np.clip(w, 0.0, 1.0)) if np.isfinite(w) else 0.0
    sizer.__name__ = f"size_{field}"
    return sizer


size_jumpshare = _make_sizer("w_js")                  # PRIMARY
for _f in ("w_js", "w_js_roll", "w_js_full", "w_js_shift1", "w_js_rev",
           "w_js_within", "w_js_between", "w_js_5m"):
    C1.SIZERS[_f] = _make_sizer(_f)                   # registered alongside flat/strikenorm/spread


def attach_jumpshare(P: dict, bns: pd.DataFrame, bns_shift1: pd.DataFrame) -> None:
    """Attach the daily JS series and every sizer field to the cycle-1 panel, aligned on
    the panel's own dates.  The percentile maps are computed on the FULL JS history
    (from 2021-01-31, before DVOL starts), which is what makes the burn-in never bind."""
    js = bns["js"]
    w_exp = pd.Series(ecdf_expanding(js.to_numpy()), index=js.index)
    w_roll = pd.Series(ecdf_rolling(js.to_numpy()), index=js.index)
    w_full = pd.Series(ecdf_fullsample_WRONG(js.to_numpy()), index=js.index)
    js1 = bns_shift1["js"]
    w_sh1 = pd.Series(ecdf_expanding(js1.to_numpy()), index=js1.index)
    idx = P["idx"]
    P["js"] = js.reindex(idx).to_numpy(float)
    P["jv"] = bns["jv"].reindex(idx).to_numpy(float)
    P["rv_tr_h"] = bns["rv"].reindex(idx).to_numpy(float)
    P["bv_tr_h"] = bns["bv"].reindex(idx).to_numpy(float)
    P["js_nbars"] = bns["n"].reindex(idx).to_numpy(float)
    P["w_js"] = w_exp.reindex(idx).to_numpy(float)
    P["w_js_roll"] = w_roll.reindex(idx).to_numpy(float)
    P["w_js_full"] = w_full.reindex(idx).to_numpy(float)
    P["w_js_shift1"] = w_sh1.reindex(idx).to_numpy(float)
    P["w_js_rev"] = 1.0 - P["w_js"]
    P["js_hist_at_first"] = int(np.isfinite(js.loc[:idx[0]].to_numpy()).sum())


# ============================================================ helpers
def entries_phase(P: dict, phase: int = 0) -> np.ndarray:
    return np.arange(phase, P["n"] - TAU_D, TAU_D)


def corr(a: np.ndarray, b: np.ndarray) -> float:
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3 or a[m].std() == 0 or b[m].std() == 0:
        return float("nan")
    return float(np.corrcoef(a[m], b[m])[0, 1])


def share_from_year(r: np.ndarray, yr: np.ndarray, y: int) -> dict:
    tot = r.sum()
    pos = r[r > 0].sum()
    return dict(total_share=float(r[yr == y].sum() / tot) if tot != 0 else float("nan"),
                positive_share=float(r[(yr == y) & (r > 0)].sum() / pos) if pos > 0 else float("nan"),
                year_total=float(r[yr == y].sum()), all_total=float(tot))


def gate_block(tag: str, r: np.ndarray, yr: np.ndarray, oos: dict, B: int = C1.BOOT_B) -> dict:
    st = C1.mbb_ci(r, PPY, B=B)
    log(f"  {tag}  FULL SAMPLE")
    log(C1.fmt_stat("gate 4", st, 1.0))
    best = max(oos, key=lambda y: oos[y]["total"]) if oos else None
    sub = {}
    for lab, drop in ((f"drop BEST year ({best})", best), ("drop 2021", 2021)):
        st2 = C1.mbb_ci(r[yr != drop], PPY, B=B)
        log(C1.fmt_stat(f"gate 5: {lab}", st2, 1.0))
        sub[lab] = st2
    return dict(full=st, best_year=int(best) if best is not None else None, fluke=sub,
                clears_gate4=C1.clears_gate(st),
                clears_gate5=all(C1.clears_gate(v) for v in sub.values()))


def print_oos(tag: str, by: dict) -> None:
    log(f"  {tag}:")
    log(f"      {'year':>6} {'n':>4} {'total%':>9} {'mean%':>8} {'Sharpe':>8} {'PF':>8} {'win%':>7}")
    for y, v in by.items():
        log(f"      {y:>6} {v['n']:>4} {100*v['total']:>9.2f} {100*v['mean']:>8.2f} "
            f"{v['sharpe']:>8.2f} {v['pf']:>8.3f} {100*v['winrate']:>7.1f}")


# ============================================================ main
def main() -> None:
    OUT: dict = {"fee_source": FEE_SOURCE, "run_date": RUN_DATE,
                 "preregistered": dict(W_D=W_D, pct_min_hist=PCT_MIN_HIST, roll_d=ROLL_D,
                                       primary_map="expanding ECDF incl. current",
                                       variant_map="365d rolling ECDF, expanding fallback",
                                       clip=[0.0, 1.0], sampling="hourly (full span)",
                                       robustness_sampling="5-minute (2024-08-01+ only)")}
    log("=" * 100)
    log("JUMP-SHARE-CONDITIONED SHORT VARIANCE PREMIUM (BTC/ETH DVOL) -- full-rigor empirical test")
    log("=" * 100)
    log("HONEST FRAMING: same return source as cycle 1's rejected DVOL VRP (same trades, same")
    log("costs, same entries).  The ONLY new element is a causal Todorov-style jump-share")
    log("sizer w_t in [0,1].  Pre-declared headline = 50/50 BTC+ETH portfolio, TYPICAL costs;")
    log("BTC-alone passing is NOT a pass.  Gate 5 = drop best year AND drop 2021.")
    log("SAMPLING: BNS split on HOURLY returns (the only local data covering 2021-2026);")
    log("lower jump-detection power than Todorov's 5-minute sampling -- parity NOT claimed.")
    log("")
    log(f"COST BASIS: {FEE_SOURCE}")
    log("")

    # ---------------------------------------------------------------- setup (cycle 1, unmodified)
    log("-" * 100)
    log("[S] SETUP -- cycle-1 chains, smile calibration and panels, imported unmodified")
    log("-" * 100)
    for c in CCYS:
        C1._CH[c] = C1.load_chain(c)
    PAN = {c: C1.build_panel(c) for c in CCYS}
    CAP = {c: CAP_MULT * N_VAR_USD * float(np.nanmean((PAN[c]["dvol"] / 100.0) ** 2)) for c in CCYS}

    def to_ret(res, c):
        return res["net"] * N_VAR_USD / CAP[c]

    for c in CCYS:
        P = PAN[c]
        log(f"  {c}: {P['n']} aligned daily obs {P['idx'][0].date()} .. {P['idx'][-1].date()}; "
            f"{len(entries_phase(P))} phase-0 entries; capital base ${CAP[c]:,.0f} "
            f"(identical to cycle 1)")

    # ---------------------------------------------------------------- jump share
    log("")
    log("-" * 100)
    log("[J] JUMP SHARE -- BNS realised / bipower split on hourly returns, trailing 30d")
    log("-" * 100)
    BNS, BNS1, META = {}, {}, {}
    jinfo = {}
    for c in CCYS:
        BNS[c], META[c] = bns_hourly(c, 0)
        BNS1[c], _ = bns_hourly(c, +1)
        attach_jumpshare(PAN[c], BNS[c], BNS1[c])
        P = PAN[c]
        b = BNS[c]
        js_all = b["js"].to_numpy()
        yr_all = b.index.year.to_numpy()
        ac1 = float(pd.Series(js_all).autocorr(1))
        ac30 = float(pd.Series(js_all).autocorr(30))
        log(f"  {c}: hourly grid {META[c]['n_bars']} bars ({META[c]['n_missing_filled']} "
            f"maintenance-gap hours forward-filled); JS available {b.index[0].date()} .. "
            f"{b.index[-1].date()} ({len(b)} days), {P['js_hist_at_first']} obs already in "
            f"history at the first DVOL entry -> burn-in ({PCT_MIN_HIST}) never binds")
        log(f"      bars per window: min {int(b['n'].min())} max {int(b['n'].max())}; "
            f"JS mean {js_all.mean():.3f} sd {js_all.std(ddof=1):.3f} median {np.median(js_all):.3f} "
            f"p10 {np.percentile(js_all,10):.3f} p90 {np.percentile(js_all,90):.3f}; "
            f"JS==0 on {100*np.mean(js_all==0):.1f} % of days; "
            f"autocorr lag1 {ac1:.3f} lag30 {ac30:.3f} (Raj & Selvaraju: autoregressive)")
        per = {}
        for y in sorted(set(yr_all.tolist())):
            m = yr_all == y
            per[int(y)] = dict(n=int(m.sum()), js_mean=float(js_all[m].mean()))
        log("      JS by year: " + "  ".join(f"{y}={v['js_mean']:.3f}" for y, v in per.items()))
        wj = P["w_js"]
        log(f"      sizer w (expanding ECDF) on the panel: mean {np.nanmean(wj):.3f}, "
            f"finite on {int(np.isfinite(wj).sum())}/{P['n']} days; "
            f"on the 65 entries: mean {np.nanmean(wj[entries_phase(P)]):.3f}, "
            f"min {np.nanmin(wj[entries_phase(P)]):.3f}, max {np.nanmax(wj[entries_phase(P)]):.3f}")
        jinfo[c] = dict(n_days=int(len(b)), js_mean=float(js_all.mean()), js_sd=float(js_all.std(ddof=1)),
                        js_zero_frac=float(np.mean(js_all == 0)), ac1=ac1, ac30=ac30, by_year=per,
                        w_mean_panel=float(np.nanmean(wj)),
                        w_mean_entries=float(np.nanmean(wj[entries_phase(P)])),
                        n_missing_filled=META[c]["n_missing_filled"])
    OUT["jump_share"] = jinfo

    # does trailing JS predict the FORWARD wedge at all?  (the mechanism's own claim)
    log("")
    log("  Does trailing JS_t predict the subsequent 30d variance wedge (K_var - RV_fwd^2)?")
    log("  Non-overlapping phase-0 entries (independent obs) -- Spearman; daily overlapping")
    log("  panel -- Pearson with a Newey-West t (lag 60) on the slope, as a secondary view:")
    pred = {}
    for c in CCYS:
        P = PAN[c]
        ent = entries_phase(P)
        wedge = (P["dvol"] / 100.0) ** 2 - P["rv2_fwd"]
        ok = np.isfinite(wedge) & np.isfinite(P["js"])
        rs, ps = spearmanr(P["js"][ent], wedge[ent])
        # daily overlapping: slope of wedge on JS, NW t on the orthogonalised product
        jsd, wd = P["js"][ok], wedge[ok]
        xj = jsd - jsd.mean()
        beta = float((xj * (wd - wd.mean())).sum() / (xj ** 2).sum())
        # NW t on the mean of the cross-product xj*(wd - mean) tests cov = 0, i.e. beta = 0
        t_nw = C1.nw_t(xj * (wd - wd.mean()), 2 * TAU_D)
        log(f"      {c}: entries n={len(ent)} Spearman(JS_t, wedge) = {rs:+.3f} (p={ps:.3f});  "
            f"daily n={ok.sum()} Pearson {corr(jsd, wd):+.3f}, slope {beta:+.4f} var-units per unit JS, "
            f"NW t = {t_nw:+.2f}")
        pred[c] = dict(spearman_entries=float(rs), p_entries=float(ps), pearson_daily=corr(jsd, wd),
                       slope_daily=beta, nw_t_daily=t_nw)
    OUT["js_predicts_wedge"] = pred

    # what is JS actually loading on?  (needed to interpret ANY sizer built on a ratio)
    log("")
    log("  What is JS actually loading on?  JS = JV/RV is a RATIO, while the traded payoff is")
    log("  in VARIANCE units (scales with vol^2).  If JS is anti-correlated with the vol level,")
    log("  a JS-proportional sizer shifts variance notional into calm regimes where the absolute")
    log("  wedge is small, whatever the jump premium itself does.  Measured, not assumed:")
    lvl = {}
    for c in CCYS:
        P = PAN[c]
        ent = entries_phase(P)
        rv_tr_vol = 100.0 * np.sqrt(P["rv_tr_h"] * ANN / W_D)          # trailing hourly RV, vol pts
        k_var = (P["dvol"] / 100.0) ** 2
        wedge_var = k_var - P["rv2_fwd"]
        wedge_vol = P["dvol"] - 100.0 * np.sqrt(P["rv2_fwd"])
        wedge_rel = wedge_var / k_var
        d = dict(corr_js_dvol_daily=corr(P["js"], P["dvol"]),
                 corr_js_trailrv_daily=corr(P["js"], rv_tr_vol),
                 sp_js_dvol_entries=float(spearmanr(P["js"][ent], P["dvol"][ent])[0]),
                 sp_js_wedge_var_entries=float(spearmanr(P["js"][ent], wedge_var[ent])[0]),
                 sp_js_wedge_vol_entries=float(spearmanr(P["js"][ent], wedge_vol[ent])[0]),
                 sp_js_wedge_rel_entries=float(spearmanr(P["js"][ent], wedge_rel[ent])[0]),
                 sp_w_kvar_entries=float(spearmanr(P["w_js"][ent], k_var[ent])[0]))
        log(f"      {c}: corr(JS, DVOL) daily {d['corr_js_dvol_daily']:+.3f}, corr(JS, trailing RV) daily "
            f"{d['corr_js_trailrv_daily']:+.3f};  on entries Spearman(JS, DVOL) {d['sp_js_dvol_entries']:+.3f}, "
            f"Spearman(w, K_var) {d['sp_w_kvar_entries']:+.3f}")
        log(f"          Spearman(JS, wedge) on entries: in VARIANCE units {d['sp_js_wedge_var_entries']:+.3f}, "
            f"in VOL points {d['sp_js_wedge_vol_entries']:+.3f}, RELATIVE (wedge/K_var) "
            f"{d['sp_js_wedge_rel_entries']:+.3f}")
        lvl[c] = d
    OUT["js_level_loading"] = lvl

    # ---------------------------------------------------------------- PRIMARY
    log("")
    log("=" * 100)
    log("[1] PRIMARY -- like-for-like: cycle-1 FLAT sizer vs the JUMP-SHARE sizer, same 65")
    log("    non-overlapping phase-0 entries, idealised payoff, all three real cost arms.")
    log("=" * 100)
    prim = {}
    for arm in ("optimistic", "typical", "pessimistic", ZERO_ARM):
        lbl = C1.COST_ARMS[arm]["label"] if arm in C1.COST_ARMS else "ZERO-COST (diagnostic, NOT gate-eligible)"
        log(f"  cost arm: {lbl}")
        for sz, sl in (("flat", "flat (cycle 1)"), ("w_js", "JUMP-SHARE (primary)")):
            rr = {}
            for c in CCYS:
                P = PAN[c]
                res = C1.run_trades(P, entries_phase(P), arm, sz, "ideal")
                r = to_ret(res, c)
                st = C1.mbb_ci(r, PPY)
                log(C1.fmt_stat(f"{c} {sl}", st, 1.0))
                prim[(arm, sz, c)] = (res, r, st)
                rr[c] = r
            m = min(len(rr["BTC"]), len(rr["ETH"]))
            rp = 0.5 * (rr["BTC"][:m] + rr["ETH"][:m])
            stp = C1.mbb_ci(rp, PPY)
            log(C1.fmt_stat(f"PORT {sl}", stp, 1.0))
            prim[(arm, sz, "PORT")] = (None, rp, stp)
        log("")
    OUT["primary"] = {f"{a}|{s}|{c}": prim[(a, s, c)][2] for (a, s, c) in prim}

    # ---------------------------------------------------------------- OOS by year
    log("=" * 100)
    log("[3] OOS BY CALENDAR YEAR -- headline arm, jump-share sizer (flat alongside for reference)")
    log("=" * 100)
    oos = {}
    YR = {c: prim[(HEADLINE_ARM, "flat", c)][0]["year"] for c in CCYS}
    YR["PORT"] = YR["BTC"][:len(prim[(HEADLINE_ARM, "flat", "PORT")][1])]
    for c in ("BTC", "ETH", "PORT"):
        for sz in ("w_js", "flat"):
            r = prim[(HEADLINE_ARM, sz, c)][1]
            by = C1.by_year(r, YR[c], PPY)
            print_oos(f"{c} {'JUMP-SHARE' if sz == 'w_js' else 'flat'}", by)
            oos[f"{sz}|{c}"] = by
    OUT["oos_by_year"] = oos

    # ---------------------------------------------------------------- gates
    log("")
    log("=" * 100)
    log("[4/5] RIGOR GATE 4 (both CIs exclude breakeven) and GATE 5 (fluke window) -- jump-share sizer")
    log("=" * 100)
    gate = {}
    for c in ("BTC", "ETH", "PORT"):
        gate[c] = gate_block(c, prim[(HEADLINE_ARM, "w_js", c)][1], YR[c], oos[f"w_js|{c}"])
    OUT["gate"] = gate
    log("  cycle-1 flat sizer, same gates, for the like-for-like reference:")
    gate_flat = {}
    for c in ("BTC", "ETH", "PORT"):
        gate_flat[c] = gate_block(f"{c} flat", prim[(HEADLINE_ARM, "flat", c)][1], YR[c], oos[f"flat|{c}"])
    OUT["gate_flat"] = gate_flat

    # ---------------------------------------------------------------- MANDATORY DIAGNOSTIC
    log("")
    log("=" * 100)
    log("[M] MANDATORY DIAGNOSTIC -- is the overlay just re-selecting 2021?")
    log("=" * 100)
    diag = {}
    for c in CCYS:
        P = PAN[c]
        ent = entries_phase(P)
        is21_d = (P["idx"].year.to_numpy() == 2021).astype(float)
        is21_e = (YR[c] == 2021).astype(float)
        d = dict(corr_js_2021_daily=corr(P["js"], is21_d),
                 corr_w_2021_daily=corr(P["w_js"], is21_d),
                 corr_js_2021_entries=corr(P["js"][ent], is21_e),
                 corr_w_2021_entries=corr(P["w_js"][ent], is21_e))
        wy = {}
        for y in sorted(set(YR[c].tolist())):
            m = YR[c] == y
            wy[int(y)] = float(np.nanmean(P["w_js"][ent][m]))
        d["w_mean_by_year_entries"] = wy
        d["w_2021_over_all"] = float(wy[2021] / np.nanmean(P["w_js"][ent]))
        log(f"  {c}: corr(JS_t, 1{{2021}}) daily {d['corr_js_2021_daily']:+.3f} / entries "
            f"{d['corr_js_2021_entries']:+.3f};   corr(w_t, 1{{2021}}) daily {d['corr_w_2021_daily']:+.3f} "
            f"/ entries {d['corr_w_2021_entries']:+.3f}")
        log(f"      mean sizer weight w by entry year: " + "  ".join(f"{y}={v:.3f}" for y, v in wy.items())
            + f"   -> 2021 weight / overall weight = {d['w_2021_over_all']:.2f}x")
        diag[c] = d
    log("")
    log("  Share of P&L drawn from 2021, headline arm (PORT and legs):")
    for c in ("BTC", "ETH", "PORT"):
        row = {}
        for sz in ("flat", "w_js"):
            r = prim[(HEADLINE_ARM, sz, c)][1]
            s = share_from_year(r, YR[c], 2021)
            row[sz] = s
            log(f"      {c:<4} {'flat      ' if sz == 'flat' else 'JUMP-SHARE'}: 2021 total "
                f"{100*s['year_total']:+7.2f} % of {100*s['all_total']:+7.2f} % all-sample "
                f"= {100*s['total_share']:6.1f} % of net P&L; {100*s['positive_share']:5.1f} % of all winning P&L")
        diag[f"pnl_share_2021|{c}"] = row
    # within-year vs between-year attribution (NON-CAUSAL DIAGNOSTIC DECOMPOSITION ONLY)
    log("")
    log("  Attribution (NON-CAUSAL diagnostic decomposition, NOT a strategy): split w_t into")
    log("  its year-mean (BETWEEN-year allocation) and w_t / year-mean (WITHIN-year timing).")
    log("  If the overlay's improvement over flat lives in the BETWEEN part, it is 2021")
    log("  re-selection; if in the WITHIN part, JS is timing the wedge inside years.")
    for c in CCYS:
        P = PAN[c]
        ent = entries_phase(P)
        w = P["w_js"]
        wb = np.full(P["n"], np.nan)
        ww = np.full(P["n"], np.nan)
        yrs_panel = P["idx"].year.to_numpy()
        for y in sorted(set(YR[c].tolist())):
            m_e = ent[YR[c] == y]
            mu = float(np.nanmean(w[m_e]))
            mp = yrs_panel == y
            wb[mp] = mu
            ww[mp] = w[mp] / mu if mu > 0 else 0.0
        P["w_js_between"] = wb
        P["w_js_within"] = ww
    attr = {}
    for sz, lab in (("flat", "flat"), ("w_js", "jump-share (causal, the candidate)"),
                    ("w_js_between", "BETWEEN-year part only (non-causal)"),
                    ("w_js_within", "WITHIN-year part only (non-causal)")):
        rr = {}
        for c in CCYS:
            P = PAN[c]
            rr[c] = to_ret(C1.run_trades(P, entries_phase(P), HEADLINE_ARM, sz, "ideal"), c)
        m = min(len(rr["BTC"]), len(rr["ETH"]))
        rp = 0.5 * (rr["BTC"][:m] + rr["ETH"][:m])
        st = C1.mbb_ci(rp, PPY)
        st5 = C1.mbb_ci(rp[YR["PORT"] != 2021], PPY)
        log(C1.fmt_stat(f"PORT {lab}", st, 1.0))
        log(C1.fmt_stat(f"     ... drop 2021", st5, 1.0))
        attr[sz] = dict(full=st, drop2021=st5)
    diag["attribution_port"] = attr
    OUT["mandatory_diagnostic"] = diag

    # ---------------------------------------------------------------- variants
    log("")
    log("=" * 100)
    log("[6] PRE-DECLARED VARIANTS (headline arm) -- reported, not selected from; any gate-4")
    log("    pass is immediately put through gate 5 as well")
    log("=" * 100)
    var = {}
    for sz, lab in (("w_js_roll", "365d ROLLING ECDF sizer"),):
        rr = {}
        for c in CCYS:
            P = PAN[c]
            res = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, sz, "ideal")
            r = to_ret(res, c)
            st = C1.mbb_ci(r, PPY)
            nz = int(np.sum(res["net"] != 0))
            log(C1.fmt_stat(f"{c} {lab} (active {nz}/{len(r)})", st, 1.0))
            var[f"{sz}|{c}"] = st
            rr[c] = r
        m = min(len(rr["BTC"]), len(rr["ETH"]))
        rp = 0.5 * (rr["BTC"][:m] + rr["ETH"][:m])
        st = C1.mbb_ci(rp, PPY)
        log(C1.fmt_stat(f"PORT {lab}", st, 1.0))
        var[f"{sz}|PORT"] = st
        by = C1.by_year(rp, YR["PORT"], PPY)
        bst = max(by, key=lambda y: by[y]["total"])
        for tag, drop in ((f"drop best year ({bst})", bst), ("drop 2021", 2021)):
            st2 = C1.mbb_ci(rp[YR["PORT"] != drop], PPY)
            log(C1.fmt_stat(f"    gate 5: {tag}", st2, 1.0))
            var[f"{sz}|PORT|{tag}"] = st2
    log("")
    log("  ARM 2: FULL REPLICATED P&L (real discrete ladder, netted daily futures hedge) with")
    log("  the jump-share sizer -- truncation, discretisation and the discrete-Ito term inside:")
    rr = {}
    for c in CCYS:
        P = PAN[c]
        res = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js", "replic")
        r = to_ret(res, c)
        st = C1.mbb_ci(r, PPY)
        log(C1.fmt_stat(f"{c} ARM 2 replicated, jump-share", st, 1.0))
        var[f"replic|{c}"] = st
        rr[c] = r
    m = min(len(rr["BTC"]), len(rr["ETH"]))
    rp = 0.5 * (rr["BTC"][:m] + rr["ETH"][:m])
    st = C1.mbb_ci(rp, PPY)
    st5 = C1.mbb_ci(rp[YR["PORT"] != 2021], PPY)
    log(C1.fmt_stat("PORT ARM 2 replicated, jump-share", st, 1.0))
    log(C1.fmt_stat("    ... drop 2021", st5, 1.0))
    var["replic|PORT"] = dict(full=st, drop2021=st5)
    OUT["variants"] = var

    # ---------------------------------------------------------------- 5-minute robustness
    log("")
    log("=" * 100)
    log("[R] ROBUSTNESS SUB-SAMPLE -- Todorov's 5-MINUTE sampling on the real 1m data, 2024-08+")
    log("=" * 100)
    log("    JS from 5-minute returns exists only from 2024-08-31 (30d after the 1m data")
    log("    starts).  Percentile map: expanding ECDF within this sub-sample (>= 30 obs), so")
    log("    the first sized entry is ~2024-09-30.  Too few independent rolls for a gate; this")
    log("    is a consistency check on the hourly estimator, reported and not selected from.")
    rob = {}
    rr = {}
    for c in CCYS:
        P = PAN[c]
        b5 = bns_5min(c)
        js5 = b5["js"]
        w5 = pd.Series(ecdf_expanding(js5.to_numpy()), index=js5.index)
        P["w_js_5m"] = w5.reindex(P["idx"]).to_numpy(float)
        P["js_5m"] = js5.reindex(P["idx"]).to_numpy(float)
        both = np.isfinite(P["js_5m"]) & np.isfinite(P["js"])
        rs, _ = spearmanr(P["js"][both], P["js_5m"][both])
        log(f"  {c}: 5m JS {b5.index[0].date()} .. {b5.index[-1].date()} ({len(b5)} days), "
            f"bars/window {int(b5['n'].min())}..{int(b5['n'].max())}; 5m JS mean "
            f"{js5.mean():.3f} vs hourly JS mean on the same days {np.nanmean(P['js'][both]):.3f}; "
            f"Pearson {corr(P['js'][both], P['js_5m'][both]):+.3f}, Spearman {rs:+.3f}")
        ent = entries_phase(P)
        sub = ent[np.isfinite(P["w_js_5m"][ent])]
        res5 = C1.run_trades(P, sub, HEADLINE_ARM, "w_js_5m", "ideal")
        resh = C1.run_trades(P, sub, HEADLINE_ARM, "w_js", "ideal")
        resf = C1.run_trades(P, sub, HEADLINE_ARM, "flat", "ideal")
        r5, rh, rf = to_ret(res5, c), to_ret(resh, c), to_ret(resf, c)
        log(f"      {len(sub)} non-overlapping entries {res5['trades'][0]['date']} .. {res5['trades'][-1]['date']}:  "
            f"flat Sharpe {C1.sharpe(rf, PPY):+.2f} PF {C1.pfactor(rf):.3f}  |  hourly-JS sizer "
            f"{C1.sharpe(rh, PPY):+.2f} / {C1.pfactor(rh):.3f}  |  5-minute-JS sizer "
            f"{C1.sharpe(r5, PPY):+.2f} / {C1.pfactor(r5):.3f}   (weight corr hourly-vs-5m on these entries "
            f"{corr(P['w_js'][sub], P['w_js_5m'][sub]):+.3f})")
        rob[c] = dict(n_days=int(len(b5)), js5_mean=float(js5.mean()),
                      js_hourly_mean_same_days=float(np.nanmean(P["js"][both])),
                      pearson=corr(P["js"][both], P["js_5m"][both]), spearman=float(rs),
                      n_entries=int(len(sub)),
                      sharpe_flat=C1.sharpe(rf, PPY), pf_flat=C1.pfactor(rf),
                      sharpe_hourly=C1.sharpe(rh, PPY), pf_hourly=C1.pfactor(rh),
                      sharpe_5m=C1.sharpe(r5, PPY), pf_5m=C1.pfactor(r5),
                      weight_corr=corr(P["w_js"][sub], P["w_js_5m"][sub]))
        rr[c] = (r5, rh, rf)
    m = min(len(rr["BTC"][0]), len(rr["ETH"][0]))
    for k, lab in ((2, "flat"), (1, "hourly-JS"), (0, "5-minute-JS")):
        rp = 0.5 * (rr["BTC"][k][:m] + rr["ETH"][k][:m])
        st = C1.mbb_ci(rp, PPY)
        log(C1.fmt_stat(f"PORT 2024-09+ sub-sample, {lab}", st, 1.0))
        rob[f"PORT|{lab}"] = st
    OUT["robustness_5m"] = rob

    # ---------------------------------------------------------------- bug checks
    log("")
    log("=" * 100)
    log("[B] BUG-CLASS CHECKS -- what was specifically checked, and what it found")
    log("=" * 100)
    bug = {}

    # B1 -- DVOL timestamp look-ahead, re-run under the NEW sizer
    log("  [B1] LOOK-AHEAD via the DVOL timestamp, RE-RUN UNDER THE JUMP-SHARE SIZER.  Reading")
    log("       the 00:00-stamped candle's CLOSE is the 12:00 level -- a 12h look-ahead vs an RV")
    log("       window that starts at 00:00.  Primary uses the candle OPEN (= the 00:00 level).")
    b1 = {}
    for c in CCYS:
        P = PAN[c]
        a = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js", "ideal", dvol_field="dvol")
        b = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js", "ideal", dvol_field="dvol12")
        sa, sb = C1.mbb_ci(to_ret(a, c), PPY), C1.mbb_ci(to_ret(b, c), PPY)
        log(f"       {c}: causal (00:00 open) Sharpe {sa['sharpe_point']:+.2f} PF {sa['pf_point']:.3f}"
            f"   |   contaminated (12:00 close) Sharpe {sb['sharpe_point']:+.2f} PF {sb['pf_point']:.3f}"
            f"   (inflation {sb['sharpe_point']-sa['sharpe_point']:+.2f} Sharpe)")
        b1[c] = dict(causal=sa, contaminated=sb)
    bug["B1_lookahead_dvol_timestamp"] = b1

    # B2 -- sizer window strictly before the read, off-by-one priced
    log("  [B2] SIZER WINDOW STRICTLY BEFORE THE DVOL READ.  For a sample date, list the actual")
    log("       timestamps of the LAST hourly bar inside the window and the FIRST bar outside it,")
    log("       and assert every bar in the window CLOSES at or before 00:00 of the decision day.")
    log("       Then price the off-by-one: slide the window one bar forward so it includes the")
    log("       00:00-01:00 bar of the decision day (which closes an hour AFTER the read).")
    b2 = {}
    for c in CCYS:
        P = PAN[c]
        b = BNS[c]
        end_ns = META[c]["end_ns"]
        chk = []
        rng = np.random.default_rng(SEED_PERM)
        for d in [P["idx"][0], P["idx"][500], P["idx"][int(rng.integers(0, P["n"]))]]:
            row = b.loc[d]
            lo, hi = int(row["k_lo"]), int(row["k_hi"])
            last_in = pd.Timestamp(int(end_ns[hi - 1]), unit="ns", tz="UTC")
            first_out = pd.Timestamp(int(end_ns[hi]), unit="ns", tz="UTC")
            first_in = pd.Timestamp(int(end_ns[lo]), unit="ns", tz="UTC")
            assert last_in <= d, f"{c} {d}: window bar closes AFTER the read ({last_in})"
            assert first_out > d, f"{c} {d}: first excluded bar should close after the read"
            assert hi - lo == W_D * 24, f"{c} {d}: window holds {hi-lo} bars, expected {W_D*24}"
            chk.append(dict(date=str(d.date()), first_bar_close=str(first_in),
                            last_bar_close=str(last_in), first_excluded_close=str(first_out),
                            n_bars=hi - lo))
        log(f"       {c}: decision {chk[1]['date']} 00:00 -> window bars close "
            f"{chk[1]['first_bar_close'][:16]} .. {chk[1]['last_bar_close'][:16]} "
            f"({chk[1]['n_bars']} bars), first EXCLUDED bar closes {chk[1]['first_excluded_close'][:16]}  "
            f"-> PASS on {len(chk)} sampled dates (assertions)")
        # recompute JS by brute force at one date from raw hourly closes, no cumsums
        d = P["idx"][500]
        close, _ = load_hourly_close(c)
        seg = close[(close.index + pd.Timedelta(hours=1) > d - pd.Timedelta(days=W_D))
                    & (close.index + pd.Timedelta(hours=1) <= d)]
        prev = close[close.index < seg.index[0]].iloc[-1]
        rr_ = np.diff(np.log(np.concatenate([[prev], seg.to_numpy()])))
        rv_b = float((rr_ ** 2).sum())
        bv_b = (math.pi / 2) * (len(rr_) / (len(rr_) - 1)) * float((np.abs(rr_[1:]) * np.abs(rr_[:-1])).sum())
        js_b = max(rv_b - bv_b, 0.0) / rv_b
        assert abs(js_b - P["js"][500]) < 1e-12, f"{c}: brute-force JS {js_b} != vectorised {P['js'][500]}"
        log(f"           brute-force JS({d.date()}) from raw closes = {js_b:.6f} vs vectorised "
            f"{P['js'][500]:.6f} -> PASS (1e-12)")
        # the off-by-one, priced
        a = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js", "ideal")
        s = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js_shift1", "ideal")
        sa, ss = C1.mbb_ci(to_ret(a, c), PPY), C1.mbb_ci(to_ret(s, c), PPY)
        wc = corr(P["w_js"][entries_phase(P)], P["w_js_shift1"][entries_phase(P)])
        log(f"           off-by-one (window slid +1 bar, includes the 00:00-01:00 bar of day D): "
            f"Sharpe {ss['sharpe_point']:+.2f} PF {ss['pf_point']:.3f} vs causal "
            f"{sa['sharpe_point']:+.2f} / {sa['pf_point']:.3f} (weight corr {wc:.4f}) -- "
            f"one hourly bar in 720 moves almost nothing, as expected; documented, not relied on")
        b2[c] = dict(samples=chk, brute_js=js_b, vec_js=float(P["js"][500]),
                     causal=sa, shift1=ss, weight_corr=wc)
    bug["B2_sizer_window_causal"] = b2

    # B3 -- percentile map causal
    log("  [B3] PERCENTILE MAP CAUSAL.  (i) Recompute w_t at random t from the series TRUNCATED")
    log("       at t (nothing after t exists in memory) and assert equality; (ii) price the")
    log("       deliberately WRONG full-sample-ranked map so the look-ahead's value is visible.")
    b3 = {}
    for c in CCYS:
        P = PAN[c]
        js_all = BNS[c]["js"]
        rng = np.random.default_rng(SEED_PERM + 7)
        pos = {d: k for k, d in enumerate(js_all.index)}
        worst = 0.0
        for d in [P["idx"][int(k)] for k in rng.integers(0, P["n"], size=25)]:
            k = pos[d]
            trunc = js_all.to_numpy()[:k + 1].copy()          # truncated series -- no future
            w_t = ecdf_expanding(trunc)[-1]
            pos_d = int(np.where(P["idx"] == d)[0][0])
            worst = max(worst, abs(w_t - P["w_js"][pos_d]))
        assert worst < 1e-15, f"{c}: expanding ECDF is not causal (max diff {worst})"
        a = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js", "ideal")
        f = C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js_full", "ideal")
        sa, sf = C1.mbb_ci(to_ret(a, c), PPY), C1.mbb_ci(to_ret(f, c), PPY)
        wc = corr(P["w_js"][entries_phase(P)], P["w_js_full"][entries_phase(P)])
        log(f"       {c}: truncated-series recomputation on 25 random dates: max |diff| {worst:.1e} -> PASS."
            f"   causal Sharpe {sa['sharpe_point']:+.2f} PF {sa['pf_point']:.3f}  |  "
            f"WRONG full-sample-ranked Sharpe {sf['sharpe_point']:+.2f} PF {sf['pf_point']:.3f}  "
            f"(weight corr {wc:.3f}; inflation {sf['sharpe_point']-sa['sharpe_point']:+.2f} Sharpe)")
        b3[c] = dict(max_diff=worst, causal=sa, fullsample_wrong=sf, weight_corr=wc)
    bug["B3_percentile_causal"] = b3

    # B4 -- cost sign, N range
    log("  [B4] COST / FUNDING SIGN and SIZER RANGE.  Every cost component >= 0, net <= gross on")
    log("       every trade, and N in [0,1] on every trade (no leverage above cycle 1's flat N).")
    b4 = {}
    for c in CCYS:
        res = prim[(HEADLINE_ARM, "w_js", c)][0]
        t = res["trades"]
        comps = {k: np.array([x[k] for x in t if not x["skipped"]]) for k in
                 ("c_fee", "c_slip", "c_dlv", "c_hedge", "cost")}
        neg = {k: int((v < -1e-15).sum()) for k, v in comps.items()}
        assert all(v == 0 for v in neg.values()), f"negative cost component: {neg}"
        assert np.all(res["net"] <= res["gross"] + 1e-12), "net exceeds gross"
        Ns = np.array([x["N"] for x in t])
        assert Ns.min() >= 0.0 and Ns.max() <= 1.0 + 1e-12, f"N out of [0,1]: {Ns.min()}..{Ns.max()}"
        z = to_ret(C1.run_trades(PAN[c], entries_phase(PAN[c]), ZERO_ARM, "w_js", "ideal"), c)
        h = prim[(HEADLINE_ARM, "w_js", c)][1]
        log(f"       {c}: PASS -- all components >= 0, net <= gross, N in [{Ns.min():.3f},{Ns.max():.3f}] "
            f"on {len(t)}/{len(t)} trades.  Zero-cost Sharpe {C1.sharpe(z, PPY):+.2f} -> costed "
            f"{C1.sharpe(h, PPY):+.2f} (costs remove {C1.sharpe(z, PPY)-C1.sharpe(h, PPY):.2f} Sharpe)")
        b4[c] = dict(ok=True, N_min=float(Ns.min()), N_max=float(Ns.max()),
                     zero_cost_sharpe=C1.sharpe(z, PPY), costed_sharpe=C1.sharpe(h, PPY))
    bug["B4_cost_sign_N_range"] = b4

    # B5 -- overlay == w * flat trade by trade
    log("  [B5] ENGINE UNMODIFIED: the overlay's net P&L must equal w_t x the flat trade's net")
    log("       P&L trade-by-trade (net = N*(gross - cost) is linear in N), which proves the")
    log("       cost machinery was not touched and that the sizer is the ONLY difference.")
    b5 = {}
    for c in CCYS:
        P = PAN[c]
        rf = prim[(HEADLINE_ARM, "flat", c)][0]["net"]
        rj = prim[(HEADLINE_ARM, "w_js", c)][0]["net"]
        w = np.nan_to_num(P["w_js"][entries_phase(P)][:len(rf)])
        err = float(np.max(np.abs(rj - w * rf)))
        assert err < 1e-10, f"{c}: overlay != w*flat (max err {err})"
        log(f"       {c}: max |net_overlay - w * net_flat| = {err:.1e} over {len(rf)} trades -> PASS")
        b5[c] = err
    bug["B5_overlay_equals_w_times_flat"] = b5

    # B6 -- regression against cycle 1's stored numbers
    log("  [B6] REGRESSION AGAINST CYCLE 1.  The flat-sizer run here must reproduce cycle 1's")
    log("       stored headline numbers exactly (same code objects, same seed):")
    b6 = {}
    if C1_RESULTS.exists():
        c1 = json.loads(C1_RESULTS.read_text())
        for key in ("typical|BTC", "typical|ETH", "typical|PORT"):
            old = c1["primary"][key]
            arm, c = key.split("|")
            new = prim[(arm, "flat", c)][2]
            dd = max(abs(old["sharpe_point"] - new["sharpe_point"]), abs(old["pf_point"] - new["pf_point"]),
                     abs(old["sharpe_lo"] - new["sharpe_lo"]), abs(old["pf_lo"] - new["pf_lo"]))
            log(f"       {key:<13}: cycle-1 Sharpe {old['sharpe_point']:+.3f} [{old['sharpe_lo']:+.3f}] PF "
                f"{old['pf_point']:.3f} [{old['pf_lo']:.3f}]  |  here {new['sharpe_point']:+.3f} "
                f"[{new['sharpe_lo']:+.3f}] / {new['pf_point']:.3f} [{new['pf_lo']:.3f}]  max|diff| {dd:.1e} "
                f"{'PASS' if dd < 1e-9 else 'MISMATCH'}")
            b6[key] = dict(max_diff=dd, ok=bool(dd < 1e-9))
    else:
        log("       cycle-1 results file not found -- regression check skipped")
    bug["B6_cycle1_regression"] = b6

    # B7 -- roll-phase cherry-pick
    log("  [B7] CHERRY-PICKED ROLL PHASE.  Primary is phase 0 (pre-declared).  All 30 phases,")
    log("       jump-share sizer, headline arm; gate 4 alone and gate 4 AND gate 5 (drop 2021):")
    b7 = {}
    for c in ("BTC", "ETH", "PORT"):
        sh, pf, g4, g45 = [], [], 0, 0
        for ph in range(TAU_D):
            rr = {}
            for cc in CCYS:
                P = PAN[cc]
                res = C1.run_trades(P, entries_phase(P, ph), HEADLINE_ARM, "w_js", "ideal")
                rr[cc] = (to_ret(res, cc), res["year"])
            if c == "PORT":
                m = min(len(rr["BTC"][0]), len(rr["ETH"][0]))
                r, yr = 0.5 * (rr["BTC"][0][:m] + rr["ETH"][0][:m]), rr["BTC"][1][:m]
            else:
                r, yr = rr[c]
            st = C1.mbb_ci(r, PPY, B=4000)
            sh.append(st["sharpe_point"])
            pf.append(st["pf_point"])
            if C1.clears_gate(st):
                g4 += 1
                if C1.clears_gate(C1.mbb_ci(r[yr != 2021], PPY, B=4000)):
                    g45 += 1
        sh, pf = np.array(sh), np.array(pf)
        log(f"       {c}: Sharpe across 30 phases min {sh.min():+.2f} med {np.median(sh):+.2f} max "
            f"{sh.max():+.2f} | PF min {pf.min():.3f} med {np.median(pf):.3f} max {pf.max():.3f} | "
            f"gate 4: {g4}/30, gate 4 AND 5: {g45}/30 (phase 0 = {sh[0]:+.2f} / {pf[0]:.3f})")
        b7[c] = dict(sharpe=sh.tolist(), pf=pf.tolist(), n_gate4=g4, n_gate45=g45)
    bug["B7_phase"] = b7

    # B8 -- block length
    log("  [B8] BOOTSTRAP BLOCK-LENGTH SENSITIVITY, jump-share sizer, headline arm:")
    b8 = {}
    for c in ("BTC", "ETH", "PORT"):
        r = prim[(HEADLINE_ARM, "w_js", c)][1]
        row = []
        for L in (C1.BOOT_L,) + C1.BOOT_L_ALT:
            st = C1.mbb_ci(r, PPY, L=L)
            row.append(f"L={L}: Sh[{st['sharpe_lo']:+.2f},{st['sharpe_hi']:+.2f}] "
                       f"PF[{st['pf_lo']:.2f},{st['pf_hi']:.2f}] {'P' if C1.clears_gate(st) else 'F'}")
            b8[f"{c}|L{L}"] = st
        log(f"       {c}: " + "   ".join(row))
    bug["B8_block_len"] = b8

    # B9 -- placebos: reversed sizer, permutation null
    log("  [B9] PLACEBOS.  (i) REVERSED sizer 1 - w_t: if JS carries the claimed information the")
    log("       reversed book must do WORSE than flat.  (ii) PERMUTATION NULL: the same 65")
    log(f"       weights assigned to random entry dates ({N_PERM} draws, same permutation on both")
    log("       legs): where does the real overlay's portfolio Sharpe / PF sit in that null?")
    b9 = {}
    rr = {}
    for c in CCYS:
        P = PAN[c]
        rr[c] = to_ret(C1.run_trades(P, entries_phase(P), HEADLINE_ARM, "w_js_rev", "ideal"), c)
        st = C1.mbb_ci(rr[c], PPY)
        log(C1.fmt_stat(f"{c} REVERSED sizer (1 - w)", st, 1.0))
        b9[f"rev|{c}"] = st
    m = min(len(rr["BTC"]), len(rr["ETH"]))
    rp_rev = 0.5 * (rr["BTC"][:m] + rr["ETH"][:m])
    st = C1.mbb_ci(rp_rev, PPY)
    st5 = C1.mbb_ci(rp_rev[YR["PORT"] != 2021], PPY)
    log(C1.fmt_stat("PORT REVERSED sizer (1 - w)", st, 1.0))
    log(C1.fmt_stat("    ... drop 2021", st5, 1.0))
    b9["rev|PORT"] = dict(full=st, drop2021=st5)
    log("       NOTE: the reversed sizer is an EX-POST SIGN FLIP made after seeing the primary fail --")
    log("       it is NOT a candidate and NOT eligible for confirmation.  It is priced only to")
    log("       characterise what JS loads on.  Companion DIAGNOSTIC sizer: the expanding causal")
    log("       ECDF of DVOL_t itself (pure vol-LEVEL sizing, no jump content).  If reversed-JS and")
    log("       DVOL-level sizing look alike, the reversed result is a vol-level loading, not jump")
    log("       information with the opposite sign:")
    rr = {}
    wc_all = []
    for c in CCYS:
        P = PAN[c]
        P["w_dvol"] = ecdf_expanding(P["dvol"], PCT_MIN_HIST)
        C1.SIZERS["w_dvol"] = _make_sizer("w_dvol")
        ent = entries_phase(P)
        wc = corr(P["w_js_rev"][ent], P["w_dvol"][ent])
        wc_all.append(wc)
        rr[c] = to_ret(C1.run_trades(P, ent, HEADLINE_ARM, "w_dvol", "ideal"), c)
        st = C1.mbb_ci(rr[c], PPY)
        log(C1.fmt_stat(f"{c} DVOL-level ECDF sizer (diagnostic)", st, 1.0))
        log(f"           corr(1 - w_js, w_dvol) on entries = {wc:+.3f}")
        b9[f"dvol_level|{c}"] = dict(full=st, corr_rev_vs_dvol=wc)
    m = min(len(rr["BTC"]), len(rr["ETH"]))
    rp_dv = 0.5 * (rr["BTC"][:m] + rr["ETH"][:m])
    st = C1.mbb_ci(rp_dv, PPY)
    st5 = C1.mbb_ci(rp_dv[YR["PORT"] != 2021], PPY)
    log(C1.fmt_stat("PORT DVOL-level ECDF sizer (diagnostic)", st, 1.0))
    log(C1.fmt_stat("    ... drop 2021", st5, 1.0))
    b9["dvol_level|PORT"] = dict(full=st, drop2021=st5,
                                 corr_port_rev_vs_dvol=corr(rp_rev[:m], rp_dv))
    log(f"           corr(reversed-JS portfolio returns, DVOL-level portfolio returns) = "
        f"{corr(rp_rev[:m], rp_dv):+.3f}")
    # A strongly positive number is a reason to check harder, even for a diagnostic.  Show
    # WHERE the DVOL-level sizer's P&L and weight sit, so the number cannot be over-read.
    log("       DVOL-level sizer, characterised (POST-HOC, NOT pre-registered, NOT a candidate):")
    by_dv = C1.by_year(rp_dv, YR["PORT"][:m], PPY)
    wdv = {}
    for y in sorted(set(YR["PORT"].tolist())):
        me = YR["PORT"] == y
        wdv[int(y)] = float(np.nanmean(0.5 * (np.nan_to_num(PAN["BTC"]["w_dvol"][entries_phase(PAN["BTC"])][me])
                                             + np.nan_to_num(PAN["ETH"]["w_dvol"][entries_phase(PAN["ETH"])][me]))))
    log("           mean weight by year: " + "  ".join(f"{y}={v:.2f}" for y, v in wdv.items()))
    log("           P&L by year (% of capital): " + "  ".join(f"{y}={100*v['total']:+.1f}" for y, v in by_dv.items()))
    best_dv = max(by_dv, key=lambda y: by_dv[y]["total"])
    st_b = C1.mbb_ci(rp_dv[YR["PORT"][:m] != best_dv], PPY)
    st_bb = C1.mbb_ci(rp_dv[(YR["PORT"][:m] != 2021) & (YR["PORT"][:m] != 2022)], PPY)
    st_h = C1.mbb_ci(rp_dv[YR["PORT"][:m] >= 2024], PPY)
    log(C1.fmt_stat(f"    drop best year ({best_dv})", st_b, 1.0))
    log(C1.fmt_stat("    drop BOTH 2021 and 2022", st_bb, 1.0))
    log(C1.fmt_stat("    2024-2026 half only", st_h, 1.0))
    s21 = share_from_year(rp_dv, YR["PORT"][:m], 2021)
    s22 = share_from_year(rp_dv, YR["PORT"][:m], 2022)
    log(f"           share of net P&L from 2021: {100*s21['total_share']:.1f} %, from 2022: "
        f"{100*s22['total_share']:.1f} %  -> 2021+2022 = {100*(s21['total_share']+s22['total_share']):.1f} %")
    log("           If anything is to be made of this, it must be a FRESH, pre-registered cycle-3")
    log("           candidate with its own literature basis (vol-level-conditioned VRP), tested")
    log("           on new terms -- not promoted from a diagnostic in a failed candidate's file.")
    b9["dvol_level|PORT"].update(dict(w_by_year=wdv, by_year=by_dv, drop_best=st_b, drop_2021_2022=st_bb,
                                      half_2024_2026=st_h, share_2021=s21["total_share"],
                                      share_2022=s22["total_share"]))
    # permutation null on the portfolio (uses B5's identity: overlay = w * flat)
    rf = {c: prim[(HEADLINE_ARM, "flat", c)][0]["net"] for c in CCYS}
    wv = {c: np.nan_to_num(PAN[c]["w_js"][entries_phase(PAN[c])][:len(rf[c])]) for c in CCYS}
    n = min(len(rf["BTC"]), len(rf["ETH"]))
    scale = {c: N_VAR_USD / CAP[c] for c in CCYS}
    real = 0.5 * (wv["BTC"][:n] * rf["BTC"][:n] * scale["BTC"] + wv["ETH"][:n] * rf["ETH"][:n] * scale["ETH"])
    yrp = YR["PORT"][:n]
    rng = np.random.default_rng(SEED_PERM)
    null_sh, null_pf, null_sh5, null_pf5 = [], [], [], []
    for _ in range(N_PERM):
        p = rng.permutation(n)
        rp = 0.5 * (wv["BTC"][:n][p] * rf["BTC"][:n] * scale["BTC"] + wv["ETH"][:n][p] * rf["ETH"][:n] * scale["ETH"])
        null_sh.append(C1.sharpe(rp, PPY))
        null_pf.append(C1.pfactor(rp))
        null_sh5.append(C1.sharpe(rp[yrp != 2021], PPY))
        null_pf5.append(C1.pfactor(rp[yrp != 2021]))
    null_sh, null_pf, null_sh5, null_pf5 = map(np.array, (null_sh, null_pf, null_sh5, null_pf5))
    real_sh, real_pf = C1.sharpe(real, PPY), C1.pfactor(real)
    real_sh5, real_pf5 = C1.sharpe(real[yrp != 2021], PPY), C1.pfactor(real[yrp != 2021])
    p_sh = float(np.mean(null_sh >= real_sh))
    p_pf = float(np.mean(null_pf >= real_pf))
    p_sh5 = float(np.mean(null_sh5 >= real_sh5))
    p_pf5 = float(np.mean(null_pf5 >= real_pf5))
    log(f"       PORT permutation null (full sample): real Sharpe {real_sh:+.3f} vs null median "
        f"{np.median(null_sh):+.3f} [5%,95%: {np.percentile(null_sh,5):+.3f},{np.percentile(null_sh,95):+.3f}], "
        f"one-sided p = {p_sh:.3f};  real PF {real_pf:.3f} vs null median {np.median(null_pf):.3f}, p = {p_pf:.3f}")
    log(f"       PORT permutation null (drop 2021):  real Sharpe {real_sh5:+.3f} vs null median "
        f"{np.median(null_sh5):+.3f} [{np.percentile(null_sh5,5):+.3f},{np.percentile(null_sh5,95):+.3f}], "
        f"p = {p_sh5:.3f};  real PF {real_pf5:.3f} vs null median {np.median(null_pf5):.3f}, p = {p_pf5:.3f}")
    log("       (p is the fraction of random weight assignments that do at least as well; a value")
    log("        near 0.5 means the jump-share TIMING adds nothing beyond its weight distribution.)")
    b9["perm"] = dict(n_perm=N_PERM, real_sharpe=real_sh, real_pf=real_pf, p_sharpe=p_sh, p_pf=p_pf,
                      null_sharpe_median=float(np.median(null_sh)), null_pf_median=float(np.median(null_pf)),
                      real_sharpe_drop2021=real_sh5, real_pf_drop2021=real_pf5,
                      p_sharpe_drop2021=p_sh5, p_pf_drop2021=p_pf5,
                      null_sharpe_median_drop2021=float(np.median(null_sh5)))
    bug["B9_placebos"] = b9

    # B10 -- selection disclosure
    log("  [B10] SELECTION / IN-SAMPLE-DISCOVERY DISCLOSURE.  W = 30d, hourly sampling, the")
    log("        expanding ECDF with a 30-obs burn-in, the [0,1] clip and the 365d rolling variant")
    log("        were all fixed in this file's docstring before any P&L was computed, and were")
    log("        chosen to match cycle 1's own conventions (its spread sizer also uses an")
    log("        expanding causal normaliser).  Nothing was tuned; no alternative window, map or")
    log("        threshold was run and discarded.  Cycle 1's failure mode (2021 concentration)")
    log("        WAS known before this test -- which is exactly why gate 5 and [M] are here.")
    bug["B10_selection"] = dict(disclosed=True)
    OUT["bug_checks"] = bug

    # ---------------------------------------------------------------- verdict
    log("")
    log("=" * 100)
    log("[V] VERDICT")
    log("=" * 100)
    hl = gate["PORT"]
    st = hl["full"]
    fl = gate_flat["PORT"]
    log("  HEADLINE (pre-declared): 50/50 BTC+ETH portfolio, non-overlapping 30-day rolls,")
    log("  phase 0, idealised variance-swap payoff, TYPICAL cost arm, JUMP-SHARE sizer")
    log(f"  (expanding causal ECDF of hourly-BNS jump share), {st['n']} trades 2021-03-24 .. 2026-07-01.")
    log(f"      Sharpe {st['sharpe_point']:+.3f}  95 % CI [{st['sharpe_lo']:+.3f}, {st['sharpe_hi']:+.3f}]"
        f"      (cycle-1 flat: {fl['full']['sharpe_point']:+.3f} [{fl['full']['sharpe_lo']:+.3f}, {fl['full']['sharpe_hi']:+.3f}])")
    log(f"      PF     {st['pf_point']:.3f}  95 % CI [{st['pf_lo']:.3f}, {st['pf_hi']:.3f}]"
        f"      (cycle-1 flat: {fl['full']['pf_point']:.3f} [{fl['full']['pf_lo']:.3f}, {fl['full']['pf_hi']:.3f}])")
    log(f"      GATE 4 (both CI lower bounds exclude breakeven): {'PASS' if hl['clears_gate4'] else 'FAIL'}")
    d21 = hl["fluke"]["drop 2021"]
    log(f"      GATE 5 (drop best year {hl['best_year']}, and drop 2021): {'PASS' if hl['clears_gate5'] else 'FAIL'}"
        f"   drop-2021 Sharpe {d21['sharpe_point']:+.3f} [{d21['sharpe_lo']:+.3f},{d21['sharpe_hi']:+.3f}] "
        f"PF {d21['pf_point']:.3f} [{d21['pf_lo']:.3f},{d21['pf_hi']:.3f}]")
    verdict = bool(hl["clears_gate4"] and hl["clears_gate5"])
    log(f"      => CLEARS BAR: {verdict}")
    pm = diag["pnl_share_2021|PORT"]
    log("")
    log("  MANDATORY DIAGNOSTIC SUMMARY:")
    log(f"      corr(w_t, 1{{2021}}) on entries: BTC {diag['BTC']['corr_w_2021_entries']:+.3f}, "
        f"ETH {diag['ETH']['corr_w_2021_entries']:+.3f};  2021 weight / overall: "
        f"BTC {diag['BTC']['w_2021_over_all']:.2f}x, ETH {diag['ETH']['w_2021_over_all']:.2f}x")
    log(f"      share of portfolio net P&L from 2021: flat {100*pm['flat']['total_share']:.1f} % -> "
        f"jump-share {100*pm['w_js']['total_share']:.1f} %")
    log(f"      permutation-null p (timing beyond the weight distribution): full {b9['perm']['p_sharpe']:.3f}, "
        f"drop-2021 {b9['perm']['p_sharpe_drop2021']:.3f}")
    OUT["verdict"] = dict(clears_bar=verdict, headline=st, gate=hl, n_trades=int(st["n"]))

    (RES / "jump_conditioned_vrp_results.json").write_text(json.dumps(OUT, indent=1, default=float))
    # per-trade table for the verifier
    rows = []
    for c in CCYS:
        P = PAN[c]
        rf_ = prim[(HEADLINE_ARM, "flat", c)][0]["trades"]
        rj_ = prim[(HEADLINE_ARM, "w_js", c)][0]["trades"]
        for a, b in zip(rf_, rj_):
            rows.append(dict(ccy=c, date=a["date"], dvol=a["dvol"], rv=a["rv"], js=float(P["js"][a["i"]]),
                             w=b["N"], net_flat=a["net"], net_js=b["net"], gross_flat=a["gross"], cost_flat=a["cost"]))
    pd.DataFrame(rows).to_csv(RES / "jump_conditioned_vrp_trades.csv", index=False)
    (RES / "jump_conditioned_vrp_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    log("")
    log(f"  results -> {RES / 'jump_conditioned_vrp_results.json'}")
    log(f"  trades  -> {RES / 'jump_conditioned_vrp_trades.csv'}")
    log(f"  log     -> {RES / 'jump_conditioned_vrp_log.txt'}")


if __name__ == "__main__":
    main()
