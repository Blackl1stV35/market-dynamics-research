#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AMIHUD-ILLIQUIDITY x MOMENTUM DOUBLE SORT (liquid winners / illiquid losers) -- full-rigor test
===============================================================================================

CANDIDATE
    "Amihud-Illiquidity x Momentum Double Sort (Liquid Winners / Illiquid Losers)"
    Angle: cross-sectional crypto factor strategies.

SOURCE
    Begusic & Kostanjcar (2019), "Momentum and liquidity in cryptocurrencies", arXiv:1904.00890
    (7 pp., v1 2019-04-01).  Text re-extracted from the arXiv PDF on 2026-09-08 for this run.
    Their data: coinmarketcap.com daily cap/price/volume, Jan-2015..Jan-2019, 711 coins that ever
    met the inclusion rule; stablecoins removed.  Table 1 (mean DAILY return, %):
        Losers   liquid 0.31  neutral 0.56  illiquid 1.07   IML +0.52*
        Neutral         0.37          0.68           0.66   IML +0.16
        Winners         0.71          0.42           0.53   IML -0.07
        UMD            +0.26*        -0.06          -0.33
    (* = two-tailed t-test significant at 5 %).  Long-only 'illiquid losers' 1.07 %/day IR 2.49,
    'liquid winners' 0.71 %/day IR 1.59 vs the cap-weighted market; flat 0/10/50/100 bp costs.
    NO market impact, NO bid-ask, NO delisting treatment in the paper.

MECHANISM UNDER TEST
    A CONDITIONAL structure, not an unconditional premium: (a) an illiquidity premium (IML) that
    exists only among prior losers; (b) a momentum effect (UMD) that exists only among the most
    liquid coins (investor-herding channel).  All six conditional legs are reported.

EXTRACTED RULE (pre-registered; every element fixed before any number existed)
    PANEL     the survivorship-bias-free Binance USDT spot cross-section of the sibling candidate
              (data/crypto_xsec_vision, 663 symbols incl. 191 delisted, 2017-08-13..2026-09-05,
              stablecoin/fiat/leveraged tokens excluded at fetch).  REUSED, not rebuilt.
    REBALANCE every 14 days on the panel's daily UTC grid: decision at the close of day t
              (row t), execution at the OPEN of row t+1, exit at the OPEN of row t+15 (= the next
              rebalance's execution bar).  Phase 0 anchors t to grid row 0 (a Sunday); the other
              13 phases are a cherry-picked-window check.
    INCLUDE   at t: (i) >= 26 weeks (182 d) of history; (ii) the coin never fell below the
              liquidity floor at ANY point of the 26-week lookback.  DISCLOSED SUBSTITUTION: the
              paper's USD 1M MARKET-CAP floor is replaced by a USD 1M DAILY-USD-VOLUME floor
              applied to the rolling-7-day MEDIAN quote volume, which must be >= USD 1M on every
              day of [t-181, t] (7-day median: a raw daily-volume 'never' rule would eject every
              coin on a quiet Sunday; a single 26-week median would not be 'never').  Looser
              (26-week median >= 1M) and stricter (never < 5M) variants are reported.
              Also required: finite closes on all of rows t-14..t and >= 10 of the 14 Amihud days
              with positive volume.
    MOMENTUM  C_i(t) = C[t] / C[t-14] - 1  (14-day cumulative return, the paper's eq. 1).
    ILLIQ     I_i(t) = mean over rows t-13..t of |R_i(d)| / QV_i(d), R = close-to-close daily
              return, QV = daily quote (USD) volume  (Amihud; the paper's eq. 2 with its 14-day
              window read as 14 daily observations).  Days with QV = 0 are dropped from the mean.
    SORT      INDEPENDENT terciles on C and on I over the eligible set (rank < 30 % = loser /
              liquid; rank >= 70 % = winner / illiquid; middle 40 % neutral) -> 3 x 3 = 9
              EQUAL-WEIGHTED cells held for the 14-day period.
    GUARD     every one of the 9 cells must hold >= 5 names, else the rebalance is DROPPED (all
              positions liquidated, cash for that period, exit costs charged); coverage reported.
    LEGS      UMD = winners - losers within each liquidity tercile (3 legs); IML = illiquid -
              liquid within each momentum tercile (3 legs).  Reported GROSS (paper-comparable,
              NW t-stats) and NET with a perp-restricted short leg carrying REAL funding, as a
              scoreboard -- they are analytic decompositions, NOT the gate.
    HEADLINE  long-only 'liquid winners' (LW) = (winner, liquid) cell and 'illiquid losers' (IL)
              = (loser, illiquid) cell.  Benchmark = dollar-volume-weighted portfolio of the same
              eligible universe on the same dates (weights = winsorised trailing-14-day quote
              volume), rebalanced every 14 days, charged its own costs.
    GATE ARMS pre-registered: [LW-active] and [IL-active] = arm NET return minus benchmark NET
              return per 14-day period, TYPICAL costs, USD 1M 'never' floor, phase 0.
              Rationale: a long-only crypto series over 2020-2026 clears PF > 1 from beta alone;
              the paper's claim (Table 2, information ratio) is the ACTIVE component.  The
              absolute (beta-inclusive) series is reported alongside, never as the headline.
              The candidate CLEARS if at least one gate arm clears gate 4 AND gate 5 AND the
              permutation placebo does not reproduce its gross leg.

GATES (identical to the sibling FX project's; non-negotiable)
    1. strictly causal (asserted at runtime by future-perturbation; formation window [t-14, t]
       and holding window [t+1, t+15] asserted disjoint)
    2. full available real-data span, real costs, no cost-free headline
    3. OOS by CALENDAR YEAR (year of the entry day; formed periods start 2020 because the
       breadth guard needs >= 45 eligible names)
    4. 95 % moving-block-bootstrap CI (B = 5000, block = 2 periods = 28 d) on annualised Sharpe
       AND profit factor of the 14-day-period series; eligible only if PF CI low > 1.0 AND
       Sharpe CI low > 0
    5. fluke check: drop the single best calendar year, must still clear gate 4
    6. explicit bug-class checks, each reported individually (see [BUG-CLASS] sections)

WHAT IS REUSED vs. BUILT FRESH (this thread's disclosure rule)
    REUSED BY IMPORT from paper_candidate_xsec_size_momentum_volume_factors.py (sibling, same
    round): load_panel() (the Vision daily panel), load_halfspreads() (per-symbol-year Roll
    half-spread cache), load_perp_meta() (perp first/last day), COST_SCENARIOS / FEE_SOURCES
    (re-verified live today, see FEE_RECHECK) and the fee constants.
    COPIED VERBATIM-WITH-ATTRIBUTION (they bind a module-level 52-bars/year constant that is
    wrong here): agg(), sharpe_pf(), block_bootstrap(), by_year(), summarise(), fluke_check(),
    hill_tail_index(), nw_tstat(), winsorize(), drift(), turnover_terms().  BARS_PER_YEAR is
    365.25/14 because the unit of observation is one 14-day holding period.
    REUSED AS DATA: um_funding/<SYM>.csv (real Vision funding archive) via a daily-grid loader
    written here (the sibling's returns a weekly matrix).
    NEW CODE: everything else -- the 14-day rebalance grid, the 'never below floor' inclusion,
    Amihud construction and its explosion diagnostics, independent tercile double sort, breadth
    guard, 9-cell engine with drift-aware turnover costs, participation cap, DV benchmark, active
    series, daily value path, delisting variants, 14-phase sweep, permutation placebo.
    PRIOR ART CHECKED: applications/problem7_statarb_* contain no Amihud / illiquidity / double-
    sort work (grep 'amihud|illiquid|Begusic' over applications/: no hits).  The sibling's
    2-week momentum quintile sort (MOM2) was gross +1.25 %/wk (t 2.50, DV) / +1.34 %/wk (t 1.52,
    EW) and FAILED the net gate (2020-21 concentrated) -- so the UMD legs here are expected to be
    weak, and the genuinely new claims are IML and the conditioning.  That is disclosed, not
    re-reported as new.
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
sys.path.insert(0, str(HERE))
import paper_candidate_xsec_size_momentum_volume_factors as X  # noqa: E402  (REUSED, see docstring)

RES = HERE / "results_momentum_liquidity_double_sort"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "momentum_liquidity_double_sort_log.txt"
JSON_PATH = RES / "momentum_liquidity_double_sort_results.json"
DAY_MS = 86_400_000
_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ================= PRE-REGISTRATION (fixed before any result existed) =================
REBAL_DAYS = 14
T_MOM = 14
T_ILLIQ = 14
HIST_DAYS = 182                      # 26 weeks
MED_WIN = 7                          # rolling median window for the 'never below floor' rule
FLOOR_PRIMARY = 1_000_000.0
FLOOR_MODE_PRIMARY = "never7"        # rolling-7d median QV >= floor on EVERY day of the lookback
FLOOR_VARIANTS = (("never7", 1_000_000.0), ("median182", 1_000_000.0), ("never7", 5_000_000.0))
TERCILE_LO, TERCILE_HI = 0.30, 0.70
MIN_CELL = 5
MIN_AMIHUD_DAYS = 10
NEAR_ZERO_QV = 10_000.0              # an Amihud day below USD 10k volume is 'near zero' (flagged)
AMIHUD_DROP_QV = 100_000.0           # robustness: recompute Amihud dropping days below USD 100k
PHASE_PRIMARY = 0
N_PHASES = REBAL_DAYS
BARS_PER_YEAR = 365.25 / REBAL_DAYS  # 26.09 holding periods per year
BOOT_B = 5000
BOOT_L = 2                           # periods (28 days)
BOOT_L_ALT = (1, 4, 7)
SEED = 20260908
WINSOR = (1.0, 99.0)
GATE_SCENARIO = "TYPICAL"
ASSUMED_NOTIONAL = 100_000.0         # USD per long-only arm (same size as the sibling's leg)
NOTIONALS = (10_000.0, 100_000.0, 1_000_000.0)
PARTICIPATION_CAP = 0.01             # a position may not exceed 1 % of the coin's trailing ADV
PAPER_FLAT_BPS = (0, 10, 50, 100)    # the paper's own comparator, SANITY ONLY
PLACEBO_DRAWS = 200
HILL_TAIL_FRACS = (0.05, 0.10)

# ------------------------------------------------------------------ cost model (REUSED)
COST_SCENARIOS = X.COST_SCENARIOS
NON_GRADEABLE = X.NON_GRADEABLE
GRADEABLE = X.GRADEABLE
FEE_SOURCES = dict(X.FEE_SOURCES)
FEE_RECHECK = {
    "rechecked_utc": "2026-09-08",
    "spot": ("https://www.binance.com/en/fee/schedule fetched 2026-09-08 (WebFetch, this run): "
             "Regular User Spot Maker/Taker '0.100% / 0.100%', with BNB '0.07500% / 0.07500%' "
             "('BNB 25% off').  Identical to the sibling's same-day reading."),
    "usdm": ("https://www.binance.com/en/support/faq/detail/360033544231 fetched 2026-09-08 "
             "(WebFetch, this run): worked example 'Taker fee is paid: 10,104 * 0.05% = 5.052 "
             "USDT' / 'Maker fee is paid: 11,104 * 0.02% = 2.2208 USDT'; 'Users will receive a "
             "10% discount ... when they use BNB'.  Perp fees touch ONLY the analytic short "
             "legs, never a gate arm (the headline arms are long-only spot)."),
    "paper_comparator": "flat 0 / 10 / 50 / 100 bp per unit turnover, zero impact -- SANITY ONLY",
}


# --------------------------------------------------------------------------- statistics
# COPIED VERBATIM-WITH-ATTRIBUTION from paper_candidate_xsec_size_momentum_volume_factors.py
# (itself from paper_candidate_tsm_28d_5d_han_kang_ryu.py); only BARS_PER_YEAR / BOOT_L differ.
# Record shape: ONE record per formed 14-day holding period.  PF = period-return profit factor.
def agg(recs):
    n = np.array([r["n"] for r in recs], float)
    s = np.array([r["sum"] for r in recs], float)
    q = np.array([r["sumsq"] for r in recs], float)
    pos = np.array([sum(t["net"] for t in r["trades"] if t["net"] > 0) for r in recs], float)
    neg = np.array([-sum(t["net"] for t in r["trades"] if t["net"] < 0) for r in recs], float)
    ntr = np.array([len(r["trades"]) for r in recs], float)
    nwin = np.array([sum(1 for t in r["trades"] if t["net"] > 0) for r in recs], float)
    yr = np.array([r["year"] for r in recs], np.int64)
    return dict(n=n, s=s, q=q, pos=pos, neg=neg, ntr=ntr, nwin=nwin, yr=yr)


def sharpe_pf(a, idx=None, bpy=None):
    bpy = BARS_PER_YEAR if bpy is None else bpy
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


def block_bootstrap(a, L, B=BOOT_B, seed=SEED, idx=None, bpy=None):
    bpy = BARS_PER_YEAR if bpy is None else bpy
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
    return (float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5)),
            float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5)))


def by_year(a, bpy=None):
    out = {}
    for y in sorted(set(a["yr"].tolist())):
        i = np.flatnonzero(a["yr"] == y)
        sh, pf, ann = sharpe_pf(a, i, bpy)
        ntr = int(a["ntr"][i].sum())
        out[int(y)] = dict(periods=int(i.size), pnl=float(a["s"][i].sum()), sharpe=sh, pf=pf,
                           ann_return=ann,
                           win_rate=(float(a["nwin"][i].sum()) / ntr if ntr else float("nan")))
    return out


def summarise(recs, label, L=BOOT_L, quiet=False, bpy=None):
    a = agg(recs)
    sh, pf, ann = sharpe_pf(a, bpy=bpy)
    sl, shh, pl, ph = block_bootstrap(a, L, bpy=bpy)
    ntr = int(a["ntr"].sum())
    out = dict(label=label, periods=int(a["n"].size), win_rate=(float(a["nwin"].sum()) / ntr if ntr else float("nan")),
               total_pnl=float(a["s"].sum()), mean_per_period=float(a["s"].sum() / max(ntr, 1)),
               sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph], ann_return=ann,
               by_year=by_year(a, bpy),
               gate_pass=bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0))
    if not quiet:
        wr = out["win_rate"] * 100 if np.isfinite(out["win_rate"]) else float("nan")
        log(f"  {label:60s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  PF {pf:6.3f} "
            f"CI[{pl:.3f},{ph:.3f}]  n {ntr:4d}  win {wr:5.1f}%  annR {ann*100:+7.2f}%  "
            f"gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a


def fluke_check(recs, label, quiet=False):
    a = agg(recs)
    yrs = sorted(set(a["yr"].tolist()))
    pnl = {y: float(a["s"][a["yr"] == y].sum()) for y in yrs}
    best = max(pnl, key=pnl.get)
    idx = np.flatnonzero(a["yr"] != best)
    sh, pf, ann = sharpe_pf(a, idx)
    sl, shh, pl, ph = block_bootstrap(a, BOOT_L, idx=idx)
    passed = bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)
    tot = sum(pnl.values())
    if not quiet:
        log(f"  fluke[{label}]: drop best year {best} ({pnl[best]*100:+.1f}% of {tot*100:+.1f}% total "
            f"P&L) -> Sharpe {sh:+.3f} CI[{sl:+.3f},{shh:+.3f}]  PF {pf:.3f} CI[{pl:.3f},{ph:.3f}]  "
            f"{'PASS' if passed else 'FAIL'}")
    return dict(best_year=int(best), best_year_pnl=pnl[best], total_pnl=tot,
                share_of_total=(pnl[best] / tot if tot else float("nan")),
                sharpe_ex=sh, sharpe_ci_ex=[sl, shh], pf_ex=pf, pf_ci_ex=[pl, ph], passed=passed)


def hill_tail_index(x, frac):
    a = np.sort(np.abs(x[np.isfinite(x) & (x != 0)]))[::-1]
    k = int(np.floor(frac * a.size))
    if k < 10:
        return dict(k=k, alpha=float("nan"), se=float("nan"))
    tail = a[:k]
    thr = a[k]
    alpha = 1.0 / float(np.mean(np.log(tail / thr)))
    return dict(k=int(k), alpha=float(alpha), se=float(alpha / np.sqrt(k)))


def nw_tstat(y, X_=None, lags=2):
    y = np.asarray(y, float)
    Xm = np.ones((y.size, 1)) if X_ is None else sm.add_constant(np.asarray(X_, float), has_constant="add")
    return sm.OLS(y, Xm).fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def winsorize(x, lo=WINSOR[0], hi=WINSOR[1]):
    a, b = np.nanpercentile(x, [lo, hi])
    return np.clip(x, a, b)


def drift(prev_idx, prev_w, r_prev):
    if prev_idx is None or prev_idx.size == 0:
        return None, None
    g = prev_w * (1.0 + r_prev)
    tot = g.sum()
    if tot <= 0:
        return None, None
    return prev_idx, g / tot


def turnover_terms(new_idx, new_w, old_idx, old_w, hs_vec):
    if old_idx is None:
        return float(new_w.sum()), float((new_w * hs_vec[new_idx]).sum())
    keys = np.union1d(new_idx, old_idx)
    wn = np.zeros(keys.size)
    wo = np.zeros(keys.size)
    wn[np.searchsorted(keys, new_idx)] = new_w
    wo[np.searchsorted(keys, old_idx)] = old_w
    dw = np.abs(wn - wo)
    return float(dw.sum()), float((dw * hs_vec[keys]).sum())


def records_from(r, entry_idx, years):
    return [dict(n=1.0, sum=float(x), sumsq=float(x * x), trades=[{"net": float(x)}],
                 t=int(t), year=int(y)) for x, t, y in zip(r, entry_idx, years)]


# =============================================================================== NEW CODE
# --------------------------------------------------------------------------- daily quantities
def _roll(a, win, fn, minp=None):
    df = pd.DataFrame(a)
    r = df.rolling(win, min_periods=win if minp is None else minp)
    return getattr(r, fn)().to_numpy()


def daily_quantities(P):
    """Everything indexed [d, j] here uses ONLY rows <= d (rolling windows end at d)."""
    C, QV = P["C"], P["QV"]
    D, N = C.shape
    R = np.full((D, N), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[1:] = C[1:] / C[:-1] - 1.0
        A = np.where(np.isfinite(R) & np.isfinite(QV) & (QV > 0),
                     np.abs(R) / np.where(QV > 0, QV, np.nan), np.nan)
        A_drop = np.where(np.isfinite(QV) & (QV >= AMIHUD_DROP_QV), A, np.nan)
        mom = np.full((D, N), np.nan)
        mom[T_MOM:] = C[T_MOM:] / C[:-T_MOM] - 1.0
    ami = _roll(A, T_ILLIQ, "mean", MIN_AMIHUD_DAYS)
    ami_drop = _roll(A_drop, T_ILLIQ, "mean", MIN_AMIHUD_DAYS)
    n_valid = _roll(np.where(np.isfinite(A), 1.0, np.nan), T_ILLIQ, "count", 1)
    near0 = np.where(np.isfinite(QV) & (QV < NEAR_ZERO_QV), 1.0, 0.0)
    n_near0 = _roll(near0, T_ILLIQ, "sum", 1)
    c_count15 = _roll(np.where(np.isfinite(C), 1.0, np.nan), T_MOM + 1, "count", 1)
    med7 = _roll(QV, MED_WIN, "median")
    floor_never7 = _roll(med7, HIST_DAYS, "min")          # NaN unless all 182 medians exist
    floor_median182 = _roll(QV, HIST_DAYS, "median")
    dv14 = _roll(QV, T_ILLIQ, "sum")
    adv14 = _roll(QV, T_ILLIQ, "median")
    C_ffill = pd.DataFrame(C).ffill().to_numpy()
    O_ffill = pd.DataFrame(P["O"]).ffill().to_numpy()
    return dict(R=R, A=A, mom=mom, ami=ami, ami_drop=ami_drop, n_valid=n_valid, n_near0=n_near0,
                c_count15=c_count15, floor_never7=floor_never7, floor_median182=floor_median182,
                dv14=dv14, adv14=adv14, C_ffill=C_ffill, O_ffill=O_ffill)


def eligibility_row(Q, t, floor_mode, floor, ami_key="ami"):
    f = Q["floor_never7"][t] if floor_mode == "never7" else Q["floor_median182"][t]
    ok = (np.isfinite(f) & (f >= floor) & np.isfinite(Q["mom"][t]) & np.isfinite(Q[ami_key][t])
          & (Q["c_count15"][t] == T_MOM + 1) & (Q["n_valid"][t] >= MIN_AMIHUD_DAYS))
    return ok


def rebalance_dates(P, phase, lag):
    D = P["D"]
    t0 = HIST_DAYS + MED_WIN + 1
    ts = phase + REBAL_DAYS * np.arange(0, D // REBAL_DAYS + 1)
    ts = ts[(ts >= t0) & (ts + lag + REBAL_DAYS <= D - 1)]
    return ts.astype(np.int64)


def period_returns(P, Q, ts, lag):
    """r[k, j]: return of coin j from the OPEN of row ts[k]+lag to the OPEN of row ts[k]+lag+14.
    If the exit bar is missing the position closes at the LAST finite close on/before row
    ts[k]+lag+13 (terminal return, never dropped).  NaN only if the entry bar is missing."""
    O = P["O"]
    ent = O[ts + lag]
    ex = O[ts + lag + REBAL_DAYS]
    terminal = np.isfinite(ent) & ~np.isfinite(ex)
    last_close = Q["C_ffill"][ts + lag + REBAL_DAYS - 1]
    ex = np.where(terminal, last_close, ex)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = ex / ent - 1.0
    delisted = terminal & (P["last_idx"][None, :] <= (ts + lag + REBAL_DAYS - 1)[:, None])
    return dict(r=r, terminal=terminal, delisted=delisted, gap=terminal & ~delisted, entry=ent, exit=ex)


# --------------------------------------------------------------------------- perps / funding
def perp_feasible_daily(P, perp_of, ts, lag):
    """[k, j] True if a perp on coin j existed for the WHOLE holding window [t+lag, t+lag+14]."""
    K, N = ts.size, P["N"]
    ok = np.zeros((K, N), bool)
    fund_sym = {}
    for j, s in enumerate(P["syms"]):
        if s not in perp_of:
            continue
        f, l, ps = perp_of[s]
        ok[:, j] = (f <= ts + lag) & (l >= ts + lag + REBAL_DAYS)
        fund_sym[j] = ps
    return ok, fund_sym


def load_funding_daily(P, fund_sym):
    """Fd[d, j] = sum of settlement rates with calc_time in (00:00 of day d, 24:00 of day d]
    (same convention as the sibling: the 00:00 settlement belongs to the PREVIOUS day, so a
    position entered at the 00:00 open of row t+1 collects settlements in (t+1 00:00, t+15 00:00]
    = rows t+1 .. t+14).  Returns the cumulative sum so a window is one subtraction."""
    D, N = P["D"], P["N"]
    Fd = np.zeros((D, N))
    grid0 = P["grid0"]
    n_rows = 0
    for j, ps in fund_sym.items():
        p = X.FUND_DIR / f"{ps}.csv"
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
    Fcum = np.vstack([np.zeros((1, N)), np.cumsum(Fd, axis=0)])   # Fcum[d+1] = sum rows 0..d
    return Fd, Fcum, n_rows


def period_funding(Fcum, ts, lag):
    """sum of Fd over rows t+lag .. t+lag+13  (settlements in (entry open, exit open])."""
    return Fcum[ts + lag + REBAL_DAYS] - Fcum[ts + lag]


# --------------------------------------------------------------------------- formation
def form_cells(P, Q, ts, floor_mode, floor, ami_key="ami", rng=None):
    """Independent tercile double sort at every rebalance date.  Returns per-k member index
    arrays for the 9 cells (None when the breadth guard fails), the eligible set and the
    DV benchmark weights.  If rng is given the two characteristics are independently
    permuted across the eligible coins (PLACEBO)."""
    K = ts.size
    cells = {(m, l): [None] * K for m in range(3) for l in range(3)}
    elig_idx, bench_w = [None] * K, [None] * K
    n_elig, formed = np.zeros(K, np.int64), np.zeros(K, bool)
    cell_n = np.zeros((K, 3, 3), np.int64)
    mom_lab = [None] * K
    liq_lab = [None] * K
    for k, t in enumerate(ts):
        ok = eligibility_row(Q, t, floor_mode, floor, ami_key)
        e = np.flatnonzero(ok)
        n = e.size
        n_elig[k] = n
        elig_idx[k] = e
        if n == 0:
            continue
        dv = winsorize(Q["dv14"][t, e])
        dv = np.where(np.isfinite(dv) & (dv > 0), dv, 0.0)
        bench_w[k] = dv / dv.sum() if dv.sum() > 0 else np.ones(n) / n
        cm = Q["mom"][t, e]
        ci = Q[ami_key][t, e]
        if rng is not None:
            cm = cm[rng.permutation(n)]
            ci = ci[rng.permutation(n)]
        if n < 9 * MIN_CELL:
            continue

        def lab(v):
            order = np.argsort(v, kind="stable")
            rk = np.empty(n, np.int64)
            rk[order] = np.arange(n)
            q = rk / n
            return np.where(q < TERCILE_LO, 0, np.where(q >= TERCILE_HI, 2, 1))
        ml = lab(cm)            # 0 loser, 1 neutral, 2 winner
        ll = lab(ci)            # 0 liquid (low Amihud), 1 neutral, 2 illiquid
        mom_lab[k], liq_lab[k] = ml, ll
        counts = np.zeros((3, 3), np.int64)
        for m in range(3):
            for l in range(3):
                counts[m, l] = int(((ml == m) & (ll == l)).sum())
        cell_n[k] = counts
        if counts.min() < MIN_CELL:
            continue
        formed[k] = True
        for m in range(3):
            for l in range(3):
                cells[(m, l)][k] = e[(ml == m) & (ll == l)]
    return dict(ts=ts, cells=cells, elig_idx=elig_idx, bench_w=bench_w, n_elig=n_elig,
                formed=formed, cell_n=cell_n, mom_lab=mom_lab, liq_lab=liq_lab)


def ew(idx_list):
    return [None if i is None else np.ones(i.size) / i.size for i in idx_list]


def masked(idx_list, formed):
    return [i if formed[k] else None for k, i in enumerate(idx_list)]


# --------------------------------------------------------------------------- portfolio engine
def run_portfolio(members, weights, ts, HR, hs_by_year, yrs_day, mode="spot", perp_ok=None,
                  Fper=None, cap_w=None):
    """One portfolio through every rebalance date.  members[k] / weights[k] = target index array
    and weights (sum 1) or None (not formed -> liquidate, hold cash).  Costs are charged on
    |target - drifted previous| BOTH ways (entry and exit, incl. forced liquidation of a coin
    delisted during the hold at its terminal drifted weight).  cap_w[k][j]: optional maximum
    weight per coin (participation cap; the residual is cash earning 0).  mode 'perp': members
    restricted to perp_ok[k], funding Fper[k, j] accumulated (a SHORT receives +fund)."""
    K = ts.size
    r_all = HR["r"]
    out = dict(active=np.zeros(K, bool), r=np.zeros(K), T=np.zeros(K), H=np.zeros(K),
               fund=np.zeros(K), n=np.zeros(K, np.int64), n_unent=np.zeros(K, np.int64),
               n_delist=np.zeros(K, np.int64), n_feas=np.zeros(K, np.int64), delist_ret=[],
               cash_w=np.zeros(K), n_capped=np.zeros(K, np.int64), invested=np.zeros(K))
    state = {"prev": (None, None), "last": -1}

    def liquidate_into(k_last):
        prev = state["prev"]
        if prev[0] is not None and k_last >= 0:
            hs = hs_by_year.get(int(yrs_day[ts[k_last]]), hs_by_year[max(hs_by_year)])
            out["T"][k_last] += float(prev[1].sum())
            out["H"][k_last] += float((prev[1] * hs[prev[0]]).sum())

    for k in range(K):
        idx = members[k]
        if idx is None or idx.size == 0:
            liquidate_into(state["last"])
            state["prev"] = (None, None)
            continue
        w = weights[k]
        if mode == "perp":
            feas = perp_ok[k, idx]
            out["n_feas"][k] = int(feas.sum())
            idx, w = idx[feas], w[feas]
            if w.sum() > 0:
                w = w / w.sum()
        rr = r_all[k, idx]
        un = ~np.isfinite(rr)
        idx, w, rr = idx[~un], w[~un], rr[~un]
        out["n_unent"][k] = int(un.sum())
        if w.size == 0 or w.sum() <= 0:
            liquidate_into(state["last"])
            state["prev"] = (None, None)
            continue
        w = w / w.sum()
        if cap_w is not None:
            cw = cap_w[k][idx]
            capped = w > cw
            out["n_capped"][k] = int(capped.sum())
            w = np.minimum(w, cw)
        out["invested"][k] = float(w.sum())
        out["cash_w"][k] = 1.0 - float(w.sum())
        hs = hs_by_year.get(int(yrs_day[ts[k]]), hs_by_year[max(hs_by_year)])
        T, H = turnover_terms(idx, w, state["prev"][0], state["prev"][1], hs)
        out["active"][k] = True
        out["r"][k] = float((w * rr).sum())                # per USD 1 of portfolio (cash earns 0)
        out["T"][k], out["H"][k] = T, H
        out["n"][k] = int(idx.size)
        dl = HR["delisted"][k, idx]
        out["n_delist"][k] = int(dl.sum())
        out["delist_ret"].extend(rr[dl].tolist())
        if mode == "perp" and Fper is not None:
            out["fund"][k] = float((w * Fper[k, idx]).sum())
        state["prev"] = drift(idx, w, rr)
        state["last"] = k
    liquidate_into(state["last"])
    return out


def net_of(o, scenario, mode="spot", charge_funding=True):
    sc = COST_SCENARIOS[scenario]
    fee = sc["spot_fee"] if mode == "spot" else sc["fee"]
    cost = fee * o["T"] + sc["hs_mult"] * o["H"]
    if mode == "spot":
        return o["r"] - cost, cost
    return -o["r"] + (o["fund"] if charge_funding else 0.0) - cost, cost


def flat_cost_net(o, bps):
    return o["r"] - (bps / 1e4) * o["T"]


def daily_value_path(P, Q, members, weights, ts, lag, HR):
    """Buy-and-hold DAILY portfolio return series inside each formed period (paper-comparable
    daily unit).  Value on row d in [t+lag, t+lag+14] = sum_j w_j * O_ffill[d, j] / O[t+lag, j];
    a coin whose bars stop is frozen at its terminal close via the forward-filled open."""
    O = P["O"]
    Of = Q["O_ffill"]
    days, rets, k_of = [], [], []
    for k, t in enumerate(ts):
        idx = members[k]
        if idx is None or idx.size == 0:
            continue
        w = weights[k]
        ent = O[t + lag, idx]
        fin = np.isfinite(ent)
        idx, w, ent = idx[fin], w[fin], ent[fin]
        if w.sum() <= 0:
            continue
        w = w / w.sum()
        rows = np.arange(t + lag, t + lag + REBAL_DAYS + 1)
        path = Of[rows][:, idx] / ent[None, :]
        # the exact exit price (which may be a terminal CLOSE, not the forward-filled open)
        path[-1] = HR["exit"][k, idx] / ent
        V = path @ w
        rets.extend((V[1:] / V[:-1] - 1.0).tolist())
        days.extend(rows[1:].tolist())
        k_of.extend([k] * REBAL_DAYS)
    return np.array(rets), np.array(days, np.int64), np.array(k_of, np.int64)



# --------------------------------------------------------------------------- helpers for main
CELL_NAME = {0: "loser", 1: "neutral", 2: "winner"}
LIQ_NAME = {0: "liquid", 1: "neutral", 2: "illiquid"}
LW, IL = (2, 0), (0, 2)


def gross_cell(F, HR, cell):
    """EW gross period return of a cell (no costs, unenterable coins excluded) -- used by the
    paper-comparable table, the phase sweep and the placebo."""
    K = F["ts"].size
    r = np.full(K, np.nan)
    for k in range(K):
        idx = F["cells"][cell][k]
        if idx is None:
            continue
        rr = HR["r"][k, idx]
        rr = rr[np.isfinite(rr)]
        if rr.size:
            r[k] = rr.mean()
    return r


def gross_bench(F, HR):
    K = F["ts"].size
    r = np.full(K, np.nan)
    for k in range(K):
        if not F["formed"][k]:
            continue
        idx, w = F["elig_idx"][k], F["bench_w"][k]
        rr = HR["r"][k, idx]
        fin = np.isfinite(rr)
        if w[fin].sum() > 0:
            r[k] = float((w[fin] * rr[fin]).sum() / w[fin].sum())
    return r


def leg_stats(r, name, quiet=False):
    r = r[np.isfinite(r)]
    m = nw_tstat(r)
    out = dict(name=name, mean_period=float(r.mean()), mean_daily=float(r.mean() / REBAL_DAYS),
               t_nw=float(m.tvalues[0]), n=int(r.size), std_period=float(r.std(ddof=1)))
    if not quiet:
        log(f"   {name:34s} mean {r.mean()*100:+6.2f}%/period = {r.mean()/REBAL_DAYS*100:+6.3f}%/day  "
            f"t_NW {m.tvalues[0]:+5.2f}  n {r.size}")
    return out


def recs(r, mask, ts, yrs_day):
    i = np.flatnonzero(mask & np.isfinite(r))
    return records_from(r[i], ts[i], yrs_day[ts[i]])


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    R = {}
    log("=" * 108)
    log("AMIHUD-ILLIQUIDITY x MOMENTUM DOUBLE SORT (Begusic & Kostanjcar 2019, arXiv:1904.00890) "
        "-- full-rigor test")
    log(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    log("=" * 108)
    log("\n[fees] spot VIP-0 0.100%/0.100% (BNB 0.075%) on the long-only headline arms; USDT-M "
        "0.02%/0.05% touches only the analytic short legs.  Re-checked live today:")
    for k, v in FEE_RECHECK.items():
        log(f"   {k}: {v}")
    log("   (sibling FEE_SOURCES block reused for the Roll half-spread / funding / borrow provenance)")
    for sc in COST_SCENARIOS:
        log(f"   scenario {sc:11s} spot_fee {COST_SCENARIOS[sc]['spot_fee']*1e4:5.1f} bp  "
            f"perp_fee {COST_SCENARIOS[sc]['fee']*1e4:5.1f} bp  hs_mult {COST_SCENARIOS[sc]['hs_mult']}")

    # ---------------------------------------------------------------- data
    log("\n[data] REUSING the sibling's survivorship-bias-free Vision panel (import) ...")
    P = X.load_panel()
    N, D = P["N"], P["D"]
    yrs_day = P["dates"].year.to_numpy()
    log(f"   symbols {N}  days {D}  ({P['dates'][0].date()} .. {P['dates'][-1].date()})  "
        f"delisted/suspended archives {(P['last_idx'] < D - 7).sum()}")
    Q = daily_quantities(P)
    Q["ami_med"] = _roll(Q["A"], T_ILLIQ, "median", MIN_AMIHUD_DAYS)
    hs_by_year, hs_info = X.load_halfspreads(P)
    perp_of, _ = X.load_perp_meta(P)
    lag = 1
    ts = rebalance_dates(P, PHASE_PRIMARY, lag)
    assert np.all(np.diff(ts) == REBAL_DAYS)
    HR = period_returns(P, Q, ts, lag)
    perp_ok, fund_sym = perp_feasible_daily(P, perp_of, ts, lag)
    Fd, Fcum, n_fund = load_funding_daily(P, fund_sym)
    Fper = period_funding(Fcum, ts, lag)
    log(f"   rebalance dates (phase 0, lag 1): {ts.size}  first decision {P['dates'][ts[0]].date()} "
        f"(entry {P['dates'][ts[0]+1].date()})  last decision {P['dates'][ts[-1]].date()} "
        f"(exit {P['dates'][ts[-1]+1+REBAL_DAYS].date()})")
    log(f"   Roll half-spreads: {hs_info}")
    log(f"   perps mapped {len(perp_of)}; funding settlements loaded {n_fund}")
    R["_data"] = dict(n_symbols=N, n_days=D, n_rebalances=int(ts.size), halfspread=hs_info,
                      first_decision=str(P["dates"][ts[0]].date()), last_exit=str(P["dates"][ts[-1] + 1 + REBAL_DAYS].date()))

    # ---------------------------------------------------------------- universe / coverage
    F = form_cells(P, Q, ts, FLOOR_MODE_PRIMARY, FLOOR_PRIMARY)
    log(f"\n[universe] eligible names per rebalance and BREADTH-GUARD coverage (all 9 cells >= {MIN_CELL}), "
        f"floor '{FLOOR_MODE_PRIMARY}' USD {FLOOR_PRIMARY/1e6:.0f}M, by year:")
    cov = {}
    for y in sorted(set(yrs_day[ts].tolist())):
        m = yrs_day[ts] == y
        ne, fo, cn = F["n_elig"][m], F["formed"][m], F["cell_n"][m]
        mn = cn.min(axis=(1, 2))
        log(f"   {y}: rebalances {m.sum():3d}  eligible mean {ne.mean():6.1f} min {ne.min():4d} max {ne.max():4d}  "
            f"formed {fo.sum():3d}  smallest-cell median {int(np.median(mn))}")
        cov[int(y)] = dict(rebalances=int(m.sum()), formed=int(fo.sum()), elig_mean=float(ne.mean()),
                           elig_min=int(ne.min()), elig_max=int(ne.max()), smallest_cell_median=int(np.median(mn)))
    kf = np.flatnonzero(F["formed"])
    log(f"   coverage: {kf.size}/{ts.size} rebalances formed = {kf.size/ts.size*100:.1f}% overall; "
        f"first formed {P['dates'][ts[kf[0]]].date()}; {kf.size/(np.flatnonzero(ts >= ts[kf[0]]).size)*100:.1f}% "
        f"of rebalances since then.  Mean cell size over formed periods: "
        f"{F['cell_n'][kf].mean():.1f} (corner cells LW {F['cell_n'][kf][:, 2, 0].mean():.1f}, "
        f"IL {F['cell_n'][kf][:, 0, 2].mean():.1f})")
    R["_coverage"] = dict(by_year=cov, formed=int(kf.size), rebalances=int(ts.size),
                          first_formed=str(P["dates"][ts[kf[0]]].date()),
                          mean_cell=float(F["cell_n"][kf].mean()),
                          mean_LW=float(F["cell_n"][kf][:, 2, 0].mean()), mean_IL=float(F["cell_n"][kf][:, 0, 2].mean()))
    FV = {}
    for fm, fl in FLOOR_VARIANTS:
        FV[(fm, fl)] = F if (fm, fl) == (FLOOR_MODE_PRIMARY, FLOOR_PRIMARY) else form_cells(P, Q, ts, fm, fl)
        log(f"   floor variant {fm:9s} USD {fl/1e6:.0f}M: formed {int(FV[(fm, fl)]['formed'].sum())}/{ts.size}, "
            f"mean eligible {FV[(fm, fl)]['n_elig'].mean():.1f}")

    # ---------------------------------------------------------------- BUG-CLASS [A] survivorship
    log("\n[BUG-CLASS A] survivorship: delisted symbols must be in the panel and reach the cells")
    syms = P["syms"]
    assert "BCCUSDT" in syms
    delisted_syms = {j for j in range(N) if P["last_idx"][j] < D - 7}
    in_cells = {c: set() for c in F["cells"]}
    for c in F["cells"]:
        for k in kf:
            in_cells[c].update(int(j) for j in F["cells"][c][k] if j in delisted_syms)
    log(f"   delisted/suspended symbols in panel: {len(delisted_syms)}; distinct delisted names that "
        f"entered LW: {len(in_cells[LW])}, IL: {len(in_cells[IL])}, any cell: "
        f"{len(set().union(*in_cells.values()))}")
    ex = sorted(in_cells[IL])[:8]
    log(f"   e.g. delisted names in IL: {[syms[j] for j in ex]}")
    R["_bug_A"] = dict(n_delisted_panel=len(delisted_syms), in_LW=len(in_cells[LW]), in_IL=len(in_cells[IL]))

    # ---------------------------------------------------------------- BUG-CLASS [B] look-ahead
    log("\n[BUG-CLASS B] look-ahead / causality by future perturbation")
    kT = kf[len(kf) // 2]
    T = int(ts[kT])
    P2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in P.items()}
    for key in ("C", "O", "H", "QV"):
        P2[key][T + 1:] *= 3.0
    Q2 = daily_quantities(P2)
    Q2["ami_med"] = _roll(Q2["A"], T_ILLIQ, "median", MIN_AMIHUD_DAYS)
    dmax = 0.0
    for key in ("mom", "ami", "ami_med", "floor_never7", "floor_median182", "dv14", "adv14"):
        a, b = Q[key][: T + 1], Q2[key][: T + 1]
        fin = np.isfinite(a) | np.isfinite(b)
        dmax = max(dmax, float(np.nanmax(np.abs(np.where(fin, a, 0) - np.where(fin, b, 0)))))
        assert np.array_equal(np.isfinite(a), np.isfinite(b))
    F2 = form_cells(P2, Q2, ts, FLOOR_MODE_PRIMARY, FLOOR_PRIMARY)
    same = all(np.array_equal(F["cells"][c][k], F2["cells"][c][k]) if F["cells"][c][k] is not None
               else F2["cells"][c][k] is None for c in F["cells"] for k in range(kT + 1))
    HR2 = period_returns(P2, Q2, ts, lag)
    kx = np.flatnonzero(ts + lag + REBAL_DAYS <= T)
    dr = float(np.nanmax(np.abs(HR2["r"][kx] - HR["r"][kx])))
    log(f"   tripling every price/volume AFTER decision row T={T} ({P['dates'][T].date()}): max |char(<=T) "
        f"change| {dmax:.2e} (must be 0); cell memberships at every rebalance <= T identical: {same}; "
        f"max |period return change| for periods exiting <= T: {dr:.2e} (must be 0)")
    assert dmax == 0.0 and same and dr == 0.0
    assert np.all(ts - T_MOM >= 0) and np.all(ts + lag > ts), "formation/holding windows overlap"
    log(f"   formation window [t-14, t] and holding window [t+{lag}, t+{lag+REBAL_DAYS}] asserted disjoint at every rebalance")
    R["_bug_B"] = dict(perturb_row=T, char_change=dmax, memberships_identical=same, return_change=dr)

    # ---------------------------------------------------------------- BUG-CLASS [C] off-by-one / timing
    log("\n[BUG-CLASS C] off-by-one / execution timing")
    jb = syms.index("BTCUSDT")
    gap = np.abs(P["O"][ts + 1, jb] / P["C"][ts, jb] - 1.0)
    log(f"   entry = OPEN of row t+1 vs decision CLOSE of row t; BTCUSDT |O[t+1]/C[t]-1|: median "
        f"{np.nanmedian(gap)*1e4:.2f} bp, max {np.nanmax(gap)*1e4:.1f} bp over {np.isfinite(gap).sum()} rebalances "
        f"(continuous market: the open of the next UTC bar IS the post-decision price; a skip-1-day arm follows)")
    # direct recomputation of momentum / Amihud for one coin-date from the raw CSV
    t_chk = int(ts[kT]); j_chk = int(F["cells"][IL][kT][0])
    raw = pd.read_csv(X.SPOT_DIR / f"{syms[j_chk]}.csv")
    raw["d"] = ((raw["open_time_ms"] - P["grid0"]) // DAY_MS).astype(int)
    raw = raw.set_index("d")
    c_t, c_t14 = raw.loc[t_chk, "close"], raw.loc[t_chk - T_MOM, "close"]
    mom_raw = c_t / c_t14 - 1.0
    rows = np.arange(t_chk - T_ILLIQ + 1, t_chk + 1)
    rr_ = raw.loc[rows, "close"].to_numpy() / raw.loc[rows - 1, "close"].to_numpy() - 1.0
    qv_ = raw.loc[rows, "quote_volume"].to_numpy()
    ami_raw = np.mean(np.abs(rr_[qv_ > 0]) / qv_[qv_ > 0])
    log(f"   raw-CSV recomputation for {syms[j_chk]} at row {t_chk}: momentum engine {Q['mom'][t_chk, j_chk]:+.6f} "
        f"raw {mom_raw:+.6f}; Amihud engine {Q['ami'][t_chk, j_chk]:.3e} raw {ami_raw:.3e}")
    assert abs(mom_raw - Q["mom"][t_chk, j_chk]) < 1e-12 and abs(ami_raw / Q["ami"][t_chk, j_chk] - 1) < 1e-9
    R["_bug_C"] = dict(btc_gap_median_bp=float(np.nanmedian(gap) * 1e4), btc_gap_max_bp=float(np.nanmax(gap) * 1e4),
                       raw_recompute_symbol=syms[j_chk], raw_recompute_ok=True)

    # ---------------------------------------------------------------- BUG-CLASS [D] chaining / overlap accounting
    log("\n[BUG-CLASS D] 14-day return accounting: non-overlapping periods chain; daily path = period return")
    worst = 0.0; nchk = 0
    for j in range(N):
        rr = HR["r"][:, j]; en = HR["entry"][:, j]
        fin = np.isfinite(rr) & np.isfinite(en)
        if fin.sum() < 10:
            continue
        hs_ = np.flatnonzero(fin); a, b = hs_[0], hs_[-1]
        if not fin[a:b + 1].all():
            continue
        worst = max(worst, abs(float(np.prod(1.0 + rr[a:b + 1])) / float(HR["exit"][b, j] / en[a]) - 1.0)); nchk += 1
    log(f"   {nchk} coins with a contiguous span: max |prod(1+r_k) / (exit/entry) - 1| = {worst:.2e} (must be ~0)")
    assert worst < 1e-9
    memb = masked(F["cells"][IL], F["formed"])
    dr_, dd_, dk_ = daily_value_path(P, Q, memb, ew(memb), ts, lag, HR)
    o_il_g = run_portfolio(memb, ew(memb), ts, HR, hs_by_year, yrs_day)
    wd = 0.0
    for k in np.unique(dk_):
        chain = float(np.prod(1.0 + dr_[dk_ == k]))
        wd = max(wd, abs(chain - (1.0 + o_il_g["r"][k])))
    log(f"   IL cell: |prod(1+daily) - (1+period)| max over {np.unique(dk_).size} formed periods = {wd:.2e} (must be ~0); "
        f"daily obs {dr_.size} = {np.unique(dk_).size} x {REBAL_DAYS}")
    assert wd < 1e-9 and dr_.size == np.unique(dk_).size * REBAL_DAYS
    R["_bug_D"] = dict(coins_checked=nchk, max_chain_err=worst, daily_vs_period_err=wd)

    # ---------------------------------------------------------------- BUG-CLASS [E] delisting
    log("\n[BUG-CLASS E] delisting / terminal-return handling")
    dl = HR["delisted"]; dl_r = HR["r"][dl]
    log(f"   coin-periods with a terminal exit: delisting {int(dl.sum())} (mean terminal return "
        f"{dl_r.mean()*100:+.1f}%, median {np.median(dl_r)*100:+.1f}%), data-gap {int(HR['gap'].sum())}; none dropped "
        f"(each is closed at its last available close and the forced liquidation is COSTED)")
    R["_bug_E"] = dict(n_delisting=int(dl.sum()), n_gap=int(HR["gap"].sum()), mean_terminal=float(dl_r.mean()),
                       median_terminal=float(np.median(dl_r)))

    # ---------------------------------------------------------------- BUG-CLASS [F] cost / funding sign
    log("\n[BUG-CLASS F] cost and funding sign conventions")
    q1 = (P["dates"].year == 2021) & (P["dates"].month <= 4)
    f21 = float(Fd[np.asarray(q1), jb].sum())
    log(f"   BTCUSDT funding Jan-Apr 2021 (known strongly positive): {f21*100:+.2f}% -> a SHORT is CREDITED (+fund); asserted > 0")
    assert f21 > 0
    # direct recomputation of one coin-period funding from the raw CSV
    kk = int(kf[0]); jj = next(j for j in F["cells"][LW][kk] if perp_ok[kk, j])
    fcsv = pd.read_csv(X.FUND_DIR / f"{fund_sym[jj]}.csv")
    ct = fcsv["calc_time"].to_numpy(np.int64)
    ent_ms = P["day_ms"][ts[kk] + lag]; ex_ms = P["day_ms"][ts[kk] + lag + REBAL_DAYS]
    f_direct = float(fcsv.loc[(ct > ent_ms) & (ct <= ex_ms), "last_funding_rate"].sum())
    log(f"   {fund_sym[jj]} period {P['dates'][ts[kk]+lag].date()}->{P['dates'][ts[kk]+lag+REBAL_DAYS].date()}: "
        f"engine funding {Fper[kk, jj]:+.6f} vs raw settlements in (entry, exit] {f_direct:+.6f}")
    assert abs(f_direct - Fper[kk, jj]) < 1e-12
    for sc in GRADEABLE:
        _, cst = net_of(o_il_g, sc)
        assert np.all(cst >= 0) and np.all(net_of(o_il_g, sc)[0] <= o_il_g["r"] + 1e-15)
    log("   every gradeable scenario: cost >= 0 and net <= gross in every period (asserted); costs charged on "
        "|target - drifted previous| at BOTH entry and exit")
    R["_bug_F"] = dict(btc_2021_funding=f21, funding_recompute_ok=True)

    # ---------------------------------------------------------------- BUG-CLASS [H] Amihud explosion
    log("\n[BUG-CLASS H] Amihud ratio exploding on near-zero-volume days")
    nz = np.concatenate([Q["n_near0"][ts[k], F["elig_idx"][k]] for k in kf])
    nv = np.concatenate([Q["n_valid"][ts[k], F["elig_idx"][k]] for k in kf])
    conc = []
    for k in kf:
        t = ts[k]
        A_win = Q["A"][t - T_ILLIQ + 1: t + 1][:, F["elig_idx"][k]]
        with np.errstate(invalid="ignore"):
            conc.append(np.nanmax(A_win, axis=0) / np.nansum(A_win, axis=0))
    conc = np.concatenate(conc)
    log(f"   eligible coin-rebalance observations {nz.size}: with >= 1 day below USD {NEAR_ZERO_QV/1e3:.0f}k volume: "
        f"{int((nz > 0).sum())}; with < 14 valid days: {int((nv < 14).sum())}  (the USD 1M 'never' floor removes "
        f"them by construction -- so the live risk is single-day DOMINANCE, tested next)")
    log(f"   share of a coin's 14-day Amihud sum from its single largest day: median {np.median(conc)*100:.0f}%, "
        f"90th pct {np.percentile(conc, 90)*100:.0f}%, > 50% in {(conc > 0.5).mean()*100:.1f}% of observations")
    Fl = FV[("median182", 1e6)]
    kl = np.flatnonzero(Fl["formed"])
    nzl = np.concatenate([Q["n_near0"][ts[k], Fl["elig_idx"][k]] for k in kl])
    log(f"   looser floor (26-week median): {int((nzl > 0).sum())} of {nzl.size} eligible observations have a "
        f"near-zero day")
    R["_bug_H"] = dict(n_obs=int(nz.size), n_near_zero=int((nz > 0).sum()), n_short_window=int((nv < 14).sum()),
                       conc_median=float(np.median(conc)), conc_p90=float(np.percentile(conc, 90)),
                       conc_gt50_share=float((conc > 0.5).mean()), looser_floor_near_zero=int((nzl > 0).sum()))

    # ---------------------------------------------------------------- BUG-CLASS [J] Amihud vs 1/dollar-volume
    rho = []
    for k in kf:
        e = F["elig_idx"][k]
        a = Q["ami"][ts[k], e]; v = Q["dv14"][ts[k], e]
        rho.append(float(pd.Series(a).corr(pd.Series(1.0 / v), method="spearman")))
    log(f"\n[overlap] Spearman(Amihud, 1/dollar-volume) within the eligible set: mean {np.mean(rho):+.3f} "
        f"(min {np.min(rho):+.3f}) -> the liquidity sort is {'largely' if np.mean(rho) > 0.8 else 'partly'} the "
        f"sibling's low-volume (VOL) characteristic; the NEW content is the conditioning on momentum")
    R["_overlap_spearman"] = dict(mean=float(np.mean(rho)), min=float(np.min(rho)))

    # ================================================================ GROSS 3x3 (paper-comparable)
    log("\n" + "=" * 108)
    log("PAPER-COMPARABLE GROSS TABLE (ZERO cost, EW cells, formed rebalances only) -- mean return per 14-day "
        "period and per day, NW(2) t-stats on the six conditional legs")
    log("=" * 108)
    G = {c: gross_cell(F, HR, c) for c in F["cells"]}
    Gb = gross_bench(F, HR)
    fm = F["formed"]
    log(f"   {'':10s}{'liquid':>12s}{'neutral':>12s}{'illiquid':>12s}   {'IML (illiq - liq)':>26s}")
    legs = {}
    for m in range(3):
        row = "   " + f"{CELL_NAME[m]:10s}"
        for l in range(3):
            row += f"{np.nanmean(G[(m, l)][fm])/REBAL_DAYS*100:+11.3f}%"
        iml = G[(m, 2)] - G[(m, 0)]
        st = leg_stats(iml[fm], f"IML|{CELL_NAME[m]}", quiet=True)
        legs[f"IML|{CELL_NAME[m]}"] = st
        row += f"   {st['mean_daily']*100:+8.3f}%/day t {st['t_nw']:+5.2f}"
        log(row)
    row = "   " + f"{'UMD (win-los)':10s}"
    for l in range(3):
        umd = G[(2, l)] - G[(0, l)]
        st = leg_stats(umd[fm], f"UMD|{LIQ_NAME[l]}", quiet=True)
        legs[f"UMD|{LIQ_NAME[l]}"] = st
        row += f"{st['mean_daily']*100:+8.3f}%/t{st['t_nw']:+4.1f}"
    log(row)
    log(f"   benchmark (DV-weighted eligible universe): {np.nanmean(Gb[fm])/REBAL_DAYS*100:+.3f}%/day; "
        f"paper: LW 0.71 IL 1.07 %/day, UMD|liquid +0.26*, IML|losers +0.52*")
    log("   six conditional legs, gross:")
    for name, st in legs.items():
        log(f"     {name:14s} {st['mean_daily']*100:+7.3f}%/day  ({st['mean_period']*100:+6.2f}%/period)  "
            f"t_NW {st['t_nw']:+5.2f}  n {st['n']}")
    # conditioning-structure tests: is UMD really stronger in liquid names, IML in losers?
    d_umd = (G[LW] - G[(0, 0)]) - (G[(2, 2)] - G[IL])
    d_iml = (G[IL] - G[(0, 0)]) - (G[(2, 2)] - G[LW])
    m1 = nw_tstat(d_umd[fm]); m2 = nw_tstat(d_iml[fm])
    log(f"   conditioning tests: UMD|liquid - UMD|illiquid = {d_umd[fm].mean()/REBAL_DAYS*100:+.3f}%/day (t {m1.tvalues[0]:+.2f}); "
        f"IML|losers - IML|winners = {d_iml[fm].mean()/REBAL_DAYS*100:+.3f}%/day (t {m2.tvalues[0]:+.2f})")
    R["gross_table"] = dict(cells={f"{CELL_NAME[m]}/{LIQ_NAME[l]}": float(np.nanmean(G[(m, l)][fm]) / REBAL_DAYS)
                                   for m in range(3) for l in range(3)},
                            legs=legs, bench_daily=float(np.nanmean(Gb[fm]) / REBAL_DAYS),
                            cond_umd=dict(diff_daily=float(d_umd[fm].mean() / REBAL_DAYS), t=float(m1.tvalues[0])),
                            cond_iml=dict(diff_daily=float(d_iml[fm].mean() / REBAL_DAYS), t=float(m2.tvalues[0])))

    # Amihud-construction variants of the IML|losers leg and the IL cell (explosion robustness)
    log("\n   Amihud variants (IML|losers gross; IL cell gross vs benchmark):")
    var_out = {}
    for key, lbl in (("ami", "mean of 14 daily ratios (primary)"), ("ami_drop", "days < USD 100k dropped"),
                     ("ami_med", "MEDIAN of 14 daily ratios")):
        Fv = F if key == "ami" else form_cells(P, Q, ts, FLOOR_MODE_PRIMARY, FLOOR_PRIMARY, ami_key=key)
        fv = Fv["formed"]
        Gv0, Gv2 = gross_cell(Fv, HR, (0, 0)), gross_cell(Fv, HR, IL)
        st = leg_stats((Gv2 - Gv0)[fv], f"IML|losers [{lbl}]", quiet=True)
        gb = gross_bench(Fv, HR)
        act = (Gv2 - gb)[fv]
        log(f"     {lbl:38s} IML|losers {st['mean_daily']*100:+.3f}%/day t {st['t_nw']:+.2f}  |  IL - bench "
            f"{np.nanmean(act)/REBAL_DAYS*100:+.3f}%/day  formed {int(fv.sum())}")
        var_out[key] = dict(iml_losers=st, il_active_daily=float(np.nanmean(act) / REBAL_DAYS), formed=int(fv.sum()))
    R["amihud_variants"] = var_out

    # ================================================================ NET LEGS (scoreboard, not gate)
    log("\n" + "=" * 108)
    log("NET CONDITIONAL LEGS (long cell: spot; short cell: perp-restricted with REAL funding; TYPICAL) -- scoreboard only")
    log("=" * 108)
    cell_o = {}
    for c in F["cells"]:
        mb = masked(F["cells"][c], fm)
        cell_o[(c, "spot")] = run_portfolio(mb, ew(mb), ts, HR, hs_by_year, yrs_day)
        cell_o[(c, "perp")] = run_portfolio(mb, ew(mb), ts, HR, hs_by_year, yrs_day, mode="perp",
                                            perp_ok=perp_ok, Fper=Fper)
    net_legs = {}
    for name, (lc, sc_) in {**{f"IML|{CELL_NAME[m]}": ((m, 2), (m, 0)) for m in range(3)},
                            **{f"UMD|{LIQ_NAME[l]}": ((2, l), (0, l)) for l in range(3)}}.items():
        ln, _ = net_of(cell_o[(lc, "spot")], GATE_SCENARIO)
        sn, _ = net_of(cell_o[(sc_, "perp")], GATE_SCENARIO, mode="perp")
        r = ln + sn
        os_ = cell_o[(sc_, "perp")]
        out, _ = summarise(recs(r, fm, ts, yrs_day), f"{name} L/S net (perp short, TYPICAL)")
        out["short_feasible_share"] = float(np.mean(os_["n"][fm] / np.maximum(1, F["cell_n"][fm][:, sc_[0], sc_[1]])))
        out["funding_mean"] = float(os_["fund"][fm].mean())
        net_legs[name] = out
    log(f"   (short-cell perp feasibility: mean share of the short cell that had a perp for the whole period = "
        f"{np.mean([v['short_feasible_share'] for v in net_legs.values()]):.2f})")
    R["net_legs"] = net_legs


    # ================================================================ HEADLINE LONG-ONLY ARMS
    log("\n" + "=" * 108)
    log("HEADLINE LONG-ONLY ARMS: 'liquid winners' (LW) and 'illiquid losers' (IL) vs the DV-weighted benchmark "
        "on the same dates.  GATE = ACTIVE (arm net - benchmark net), TYPICAL, 14-day-period unit")
    log("=" * 108)
    bench_m = masked(F["elig_idx"], fm)
    bench_w = [F["bench_w"][k] if fm[k] else None for k in range(ts.size)]
    o_bench = run_portfolio(bench_m, bench_w, ts, HR, hs_by_year, yrs_day)
    o_bench_ew = run_portfolio(bench_m, ew(bench_m), ts, HR, hs_by_year, yrs_day)
    bench_net = {sc: net_of(o_bench, sc)[0] for sc in COST_SCENARIOS}
    log(f"   benchmark DV: gross {o_bench['r'][fm].mean()*100:+.3f}%/period, TYPICAL net "
        f"{bench_net['TYPICAL'][fm].mean()*100:+.3f}%/period, turnover {o_bench['T'][fm].mean():.2f}/period; "
        f"EW benchmark gross {o_bench_ew['r'][fm].mean()*100:+.3f}%/period")
    ob, _ = summarise(recs(bench_net["TYPICAL"], fm, ts, yrs_day), "BENCHMARK DV net TYPICAL (absolute, beta)")
    R["benchmark"] = dict(dv_net_typical=ob, gross_mean=float(o_bench["r"][fm].mean()),
                          ew_gross_mean=float(o_bench_ew["r"][fm].mean()))

    arms = {"LW": LW, "IL": IL}
    gate_out = {}
    for an, cell in arms.items():
        o = cell_o[(cell, "spot")]
        log(f"\n--- {an} = {CELL_NAME[cell[0]]}/{LIQ_NAME[cell[1]]} cell, EW, {int(fm.sum())} formed periods, "
            f"mean names {o['n'][fm].mean():.1f}, turnover {o['T'][fm].mean():.2f}/period, "
            f"delisted-during-hold {int(o['n_delist'].sum())}, unenterable {int(o['n_unent'].sum())}")
        fan = {}
        for sc in COST_SCENARIOS:
            rn, cst = net_of(o, sc)
            act = rn - bench_net[sc]
            oa, _ = summarise(recs(act, fm, ts, yrs_day), f"{an}-active {sc}", quiet=(sc not in GRADEABLE))
            ob_, _ = summarise(recs(rn, fm, ts, yrs_day), f"{an}-absolute {sc}", quiet=True)
            fan[sc] = dict(active=oa, absolute=ob_, cost_mean=float(cst[fm].mean()))
        rn, cst = net_of(o, GATE_SCENARIO)
        act = rn - bench_net[GATE_SCENARIO]
        rc = recs(act, fm, ts, yrs_day)
        out, a = summarise(rc, f"[GATE] {an}-active TYPICAL", quiet=True)
        fl = fluke_check(rc, f"{an}-active")
        alt = {}
        for L in BOOT_L_ALT:
            sl, shh, pl, ph = block_bootstrap(a, L)
            alt[L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph])
        log("  by year (active): " + "  ".join(f"{y}:{v['pnl']*100:+.1f}%/{v['periods']}p" for y, v in out["by_year"].items()))
        log(f"  alt block lengths (periods): " + "  ".join(f"L={L}: Sh[{v['sharpe_ci'][0]:+.2f},{v['sharpe_ci'][1]:+.2f}] "
                                                          f"PF[{v['pf_ci'][0]:.2f},{v['pf_ci'][1]:.2f}]" for L, v in alt.items()))
        oabs, _ = summarise(recs(rn, fm, ts, yrs_day), f"  {an}-absolute TYPICAL (beta-inclusive, NOT the claim)")
        ogr, _ = summarise(recs(o["r"] - o_bench["r"], fm, ts, yrs_day), f"  {an}-active ZERO_COST (gross, paper-comparable)")
        hill = {f"top{int(f*100)}": hill_tail_index(act[fm], f) for f in HILL_TAIL_FRACS}
        log(f"  Hill tail index of the active series (5%/10%): {hill['top5']['alpha']:.2f} / {hill['top10']['alpha']:.2f}")
        # paper's flat-bp comparator (SANITY ONLY): mean daily, std, IR vs gross benchmark
        comp = {}
        for bps in PAPER_FLAT_BPS:
            rf = flat_cost_net(o, bps)[fm]; rb = o_bench["r"][fm]
            ex_ = rf - rb
            ir = ex_.mean() / ex_.std(ddof=1) * np.sqrt(BARS_PER_YEAR) if ex_.std(ddof=1) > 0 else np.nan
            comp[bps] = dict(mean_daily=float(rf.mean() / REBAL_DAYS), std_daily_proxy=float(rf.std(ddof=1) / np.sqrt(REBAL_DAYS)), ir=float(ir))
        log("  paper-style flat-cost comparator (SANITY ONLY, never the gate): " +
            "  ".join(f"{b}bp: {v['mean_daily']*100:+.3f}%/day IR {v['ir']:+.2f}" for b, v in comp.items()) +
            f"   [paper: {'0.71%/day IR 1.59' if an == 'LW' else '1.07%/day IR 2.49'} at 0 bp]")
        # participation cap
        cap = {}
        for S in NOTIONALS:
            cap_w = [None if not fm[k] else PARTICIPATION_CAP * Q["adv14"][ts[k]] / S for k in range(ts.size)]
            mb = masked(F["cells"][cell], fm)
            oc = run_portfolio(mb, ew(mb), ts, HR, hs_by_year, yrs_day, cap_w=cap_w)
            rcn, _ = net_of(oc, GATE_SCENARIO)
            occ, _ = summarise(recs(rcn - bench_net[GATE_SCENARIO], fm, ts, yrs_day),
                               f"  {an}-active TYPICAL, USD {S/1e3:.0f}k, 1% ADV participation cap")
            log(f"     capped names/period {oc['n_capped'][fm].mean():.1f} of {oc['n'][fm].mean():.1f}; mean cash "
                f"residual {oc['cash_w'][fm].mean()*100:.1f}%; active mean/period uncapped {act[fm].mean()*100:+.3f}% "
                f"-> capped {(rcn - bench_net[GATE_SCENARIO])[fm].mean()*100:+.3f}%  "
                f"(cap moves the active mean by {((rcn - bench_net[GATE_SCENARIO])[fm].mean() - act[fm].mean())*100:+.3f}%/period; "
                f"with a NEGATIVE uncapped edge the cap can only push toward zero via the cash residual)")
            cap[f"{S/1e3:.0f}k"] = dict(summary=occ, n_capped_mean=float(oc["n_capped"][fm].mean()),
                                        cash_mean=float(oc["cash_w"][fm].mean()),
                                        active_mean_capped=float((rcn - bench_net[GATE_SCENARIO])[fm].mean()),
                                        active_mean_uncapped=float(act[fm].mean()))
        # delisting variants
        dvar = {}
        for lbl, fill in (("terminal at last close (primary)", None), ("terminal set to 0 (the HIDING error)", 0.0),
                          ("terminal set to -100% (cannot exit)", -1.0)):
            HRv = HR if fill is None else dict(HR, r=np.where(HR["delisted"], fill, HR["r"]))
            mb = masked(F["cells"][cell], fm)
            ov = run_portfolio(mb, ew(mb), ts, HRv, hs_by_year, yrs_day)
            obv = run_portfolio(bench_m, bench_w, ts, HRv, hs_by_year, yrs_day)
            rv = net_of(ov, GATE_SCENARIO)[0] - net_of(obv, GATE_SCENARIO)[0]
            odv, _ = summarise(recs(rv, fm, ts, yrs_day), f"  {an}-active TYPICAL, {lbl}")
            dvar[lbl] = odv
        # daily-unit secondary gate (paper's unit), block = 28 days
        mb = masked(F["cells"][cell], fm)
        d_arm, dd, dk = daily_value_path(P, Q, mb, ew(mb), ts, lag, HR)
        d_b, ddb, dkb = daily_value_path(P, Q, bench_m, bench_w, ts, lag, HR)
        assert np.array_equal(dd, ddb)
        # charge each period's cost on its first day (arm and benchmark)
        cost_arm = net_of(o, GATE_SCENARIO)[1]; cost_b = net_of(o_bench, GATE_SCENARIO)[1]
        first = np.r_[True, dk[1:] != dk[:-1]]
        d_act = (d_arm - np.where(first, cost_arm[dk], 0.0)) - (d_b - np.where(first, cost_b[dkb], 0.0))
        drec = records_from(d_act, dd, yrs_day[dd])
        od, _ = summarise(drec, f"  {an}-active TYPICAL, DAILY unit (block 28 d)", L=28, bpy=365.25)
        # skip-1-day arm (entry open of t+2, exit open of t+16)
        ts2 = rebalance_dates(P, PHASE_PRIMARY, 2)
        HR_2 = period_returns(P, Q, ts2, 2)
        F_2 = form_cells(P, Q, ts2, FLOOR_MODE_PRIMARY, FLOOR_PRIMARY)
        f2 = F_2["formed"]
        mb2 = masked(F_2["cells"][cell], f2)
        o2 = run_portfolio(mb2, ew(mb2), ts2, HR_2, hs_by_year, yrs_day)
        b2m = masked(F_2["elig_idx"], f2); b2w = [F_2["bench_w"][k] if f2[k] else None for k in range(ts2.size)]
        ob2 = run_portfolio(b2m, b2w, ts2, HR_2, hs_by_year, yrs_day)
        r2 = net_of(o2, GATE_SCENARIO)[0] - net_of(ob2, GATE_SCENARIO)[0]
        os1, _ = summarise(recs(r2, f2, ts2, yrs_day), f"  {an}-active TYPICAL, SKIP-1-DAY (t+2 -> t+16)")
        # floor variants
        flo = {}
        for (fmode, fl_) in FLOOR_VARIANTS:
            Fv = FV[(fmode, fl_)]; fv = Fv["formed"]
            if fv.sum() < 10:
                log(f"  {an}-active TYPICAL, floor {fmode} USD {fl_/1e6:.0f}M: only {int(fv.sum())} formed periods -- not gradeable")
                flo[f"{fmode}/{fl_/1e6:.0f}M"] = dict(formed=int(fv.sum()))
                continue
            mbv = masked(Fv["cells"][cell], fv)
            ov = run_portfolio(mbv, ew(mbv), ts, HR, hs_by_year, yrs_day)
            bvm = masked(Fv["elig_idx"], fv); bvw = [Fv["bench_w"][k] if fv[k] else None for k in range(ts.size)]
            obv = run_portfolio(bvm, bvw, ts, HR, hs_by_year, yrs_day)
            rv = net_of(ov, GATE_SCENARIO)[0] - net_of(obv, GATE_SCENARIO)[0]
            ofv, _ = summarise(recs(rv, fv, ts, yrs_day), f"  {an}-active TYPICAL, floor {fmode} USD {fl_/1e6:.0f}M")
            flo[f"{fmode}/{fl_/1e6:.0f}M"] = dict(summary=ofv, formed=int(fv.sum()))
        gate_out[an] = dict(cell=f"{CELL_NAME[cell[0]]}/{LIQ_NAME[cell[1]]}", summary=out, fluke=fl, alt_block_ci=alt,
                            cost_fan=fan, absolute=oabs, gross_active=ogr, hill=hill, paper_comparator=comp,
                            participation=cap, delisting_variants=dvar, daily_unit=od, skip_one_day=os1,
                            floors=flo, mean_names=float(o["n"][fm].mean()), turnover=float(o["T"][fm].mean()),
                            delisted=int(o["n_delist"].sum()), unenterable=int(o["n_unent"].sum()),
                            clears=bool(out["gate_pass"] and fl["passed"]),
                            series=dict(t=ts[fm].tolist(), entry_date=[str(P["dates"][t + 1].date()) for t in ts[fm]],
                                        active_net=act[fm].tolist(), arm_net=rn[fm].tolist(),
                                        bench_net=bench_net[GATE_SCENARIO][fm].tolist(), arm_gross=o["r"][fm].tolist(),
                                        n_names=o["n"][fm].tolist()))
    R["gate_arms"] = gate_out

    # ---- POST-HOC diagnostic (added after the first run, NOT a gate): every EW cell is gross-negative while
    # the DV benchmark is flat, so the active result could be an equal-weight-vs-volume-weight effect
    # rather than cell selection.  Isolate it by benchmarking against the EQUAL-weighted eligible universe.
    log("\n[post-hoc] arms vs the EQUAL-weighted eligible universe (isolates cell selection from the "
        "weighting scheme; added after the first run, reported not promoted)")
    be_net = {sc: net_of(o_bench_ew, sc)[0] for sc in COST_SCENARIOS}
    yrs_f = sorted(set(yrs_day[ts[fm]].tolist()))
    log("   EW benchmark by year (gross): " + "  ".join(
        f"{y}:{o_bench_ew['r'][fm & (yrs_day[ts] == y)].sum()*100:+.1f}%" for y in yrs_f)
        + "   |  DV benchmark: " + "  ".join(
        f"{y}:{o_bench['r'][fm & (yrs_day[ts] == y)].sum()*100:+.1f}%" for y in yrs_f))
    jb_w = [F["bench_w"][k][list(F["elig_idx"][k]).index(jb)] for k in kf if jb in F["elig_idx"][k]]
    log(f"   mean BTCUSDT weight in the DV benchmark {np.mean(jb_w):.3f} (winsorised DV weights clip BTC/ETH; a true "
        f"cap-weighted index would be BTC-heavier, i.e. the DV benchmark is the EASIER one to beat)")
    ewb = {}
    for an, cell in arms.items():
        o = cell_o[(cell, "spot")]
        for sc in ("ZERO_COST", GATE_SCENARIO):
            r_ = net_of(o, sc)[0] - be_net[sc]
            rc_ = recs(r_, fm, ts, yrs_day)
            oe, _ = summarise(rc_, f"  {an} vs EW-benchmark {sc}")
            fe = fluke_check(rc_, f"{an} vs EW-bench {sc}")
            ewb[f"{an}/{sc}"] = dict(summary=oe, fluke=fe)
    R["posthoc_ew_benchmark"] = ewb

    # ================================================================ PHASE SWEEP (cherry-picked window)
    log("\n" + "=" * 108)
    log("[BUG-CLASS G] cherry-picked window: all 14 rebalance phases (phase 0 = pre-registered)")
    log("=" * 108)
    ph = {}
    for phase in range(N_PHASES):
        tsp = rebalance_dates(P, phase, lag)
        Fp = form_cells(P, Q, tsp, FLOOR_MODE_PRIMARY, FLOOR_PRIMARY)
        fp = Fp["formed"]
        if fp.sum() < 10:
            continue
        HRp = period_returns(P, Q, tsp, lag)
        Gp = {c: gross_cell(Fp, HRp, c) for c in (LW, IL, (0, 0), (2, 2))}
        gbp = gross_bench(Fp, HRp)
        iml = leg_stats((Gp[IL] - Gp[(0, 0)])[fp], "", quiet=True)
        umd = leg_stats((Gp[LW] - Gp[(0, 0)])[fp], "", quiet=True)
        row = dict(formed=int(fp.sum()), iml_losers_daily=iml["mean_daily"], iml_losers_t=iml["t_nw"],
                   umd_liquid_daily=umd["mean_daily"], umd_liquid_t=umd["t_nw"])
        bm = masked(Fp["elig_idx"], fp); bw = [Fp["bench_w"][k] if fp[k] else None for k in range(tsp.size)]
        obp = run_portfolio(bm, bw, tsp, HRp, hs_by_year, yrs_day)
        for an, cell in arms.items():
            mb = masked(Fp["cells"][cell], fp)
            op = run_portfolio(mb, ew(mb), tsp, HRp, hs_by_year, yrs_day)
            rp = net_of(op, GATE_SCENARIO)[0] - net_of(obp, GATE_SCENARIO)[0]
            sp, _ = summarise(recs(rp, fp, tsp, yrs_day), "", quiet=True)
            row[f"{an}_active_sharpe"] = sp["sharpe"]; row[f"{an}_active_pf"] = sp["pf"]; row[f"{an}_gate"] = sp["gate_pass"]
        ph[phase] = row
        log(f"   phase {phase:2d}: formed {row['formed']:3d}  IML|losers {row['iml_losers_daily']*100:+.3f}%/d (t {row['iml_losers_t']:+.2f})  "
            f"UMD|liquid {row['umd_liquid_daily']*100:+.3f}%/d (t {row['umd_liquid_t']:+.2f})  LW-active Sh {row['LW_active_sharpe']:+.2f} "
            f"PF {row['LW_active_pf']:.2f}  IL-active Sh {row['IL_active_sharpe']:+.2f} PF {row['IL_active_pf']:.2f}")
    sh_lw = [v["LW_active_sharpe"] for v in ph.values()]; sh_il = [v["IL_active_sharpe"] for v in ph.values()]
    log(f"   across phases: LW-active Sharpe median {np.median(sh_lw):+.2f} range [{min(sh_lw):+.2f},{max(sh_lw):+.2f}]; "
        f"IL-active Sharpe median {np.median(sh_il):+.2f} range [{min(sh_il):+.2f},{max(sh_il):+.2f}]; phases clearing gate 4: "
        f"LW {sum(v['LW_gate'] for v in ph.values())}, IL {sum(v['IL_gate'] for v in ph.values())} of {len(ph)}")
    R["phase_sweep"] = ph

    # ================================================================ PLACEBO (permutation)
    log(f"\n[placebo] {PLACEBO_DRAWS} draws: momentum and Amihud labels independently permuted across the eligible "
        f"set at every rebalance (same breadth guard); null distribution of the gross legs and gross active arms")
    rng = np.random.default_rng(SEED)
    null = dict(iml_losers=[], umd_liquid=[], LW_active_sharpe=[], IL_active_sharpe=[])
    for _ in range(PLACEBO_DRAWS):
        Fp = form_cells(P, Q, ts, FLOOR_MODE_PRIMARY, FLOOR_PRIMARY, rng=rng)
        fp = Fp["formed"]
        Gp = {c: gross_cell(Fp, HR, c) for c in (LW, IL, (0, 0))}
        gbp = gross_bench(Fp, HR)
        null["iml_losers"].append(float(np.nanmean((Gp[IL] - Gp[(0, 0)])[fp]) / REBAL_DAYS))
        null["umd_liquid"].append(float(np.nanmean((Gp[LW] - Gp[(0, 0)])[fp]) / REBAL_DAYS))
        for an, cell in arms.items():
            x = (Gp[cell] - gbp)[fp]; x = x[np.isfinite(x)]
            null[f"{an}_active_sharpe"].append(float(x.mean() / x.std(ddof=1) * np.sqrt(BARS_PER_YEAR)))
    actual = dict(iml_losers=legs["IML|loser"]["mean_daily"], umd_liquid=legs["UMD|liquid"]["mean_daily"],
                  LW_active_sharpe=gate_out["LW"]["gross_active"]["sharpe"],
                  IL_active_sharpe=gate_out["IL"]["gross_active"]["sharpe"])
    plc = {}
    for k_, v in null.items():
        v = np.array(v); pct = float((v < actual[k_]).mean())
        plc[k_] = dict(actual=actual[k_], null_mean=float(v.mean()), null_p95=float(np.percentile(v, 95)),
                       null_p05=float(np.percentile(v, 5)), percentile=pct)
        unit = "%/day" if k_ in ("iml_losers", "umd_liquid") else "Sharpe"
        sc_ = 100 if unit == "%/day" else 1
        log(f"   {k_:17s} actual {actual[k_]*sc_:+.3f} {unit}; null mean {v.mean()*sc_:+.3f} 5th/95th "
            f"[{np.percentile(v,5)*sc_:+.3f},{np.percentile(v,95)*sc_:+.3f}]; actual at percentile {pct*100:.0f}")
    R["placebo"] = plc

    # ================================================================ VERDICT
    log("\n" + "=" * 108)
    log("VERDICT")
    log("=" * 108)
    placebo_ok = {"LW": plc["LW_active_sharpe"]["percentile"] > 0.95, "IL": plc["IL_active_sharpe"]["percentile"] > 0.95}
    clearing = [an for an in arms if gate_out[an]["clears"] and placebo_ok[an]]
    for an in arms:
        s = gate_out[an]["summary"]; f_ = gate_out[an]["fluke"]
        log(f"  {an}-active TYPICAL: Sharpe {s['sharpe']:+.3f} CI[{s['sharpe_ci'][0]:+.3f},{s['sharpe_ci'][1]:+.3f}]  "
            f"PF {s['pf']:.3f} CI[{s['pf_ci'][0]:.3f},{s['pf_ci'][1]:.3f}]  gate4={'PASS' if s['gate_pass'] else 'FAIL'}  "
            f"gate5={'PASS' if f_['passed'] else 'FAIL'}  placebo-beaten={placebo_ok[an]}  -> "
            f"{'CLEARS' if an in clearing else 'does NOT clear'}")
    hd = clearing[0] if clearing else ("IL" if abs(gate_out["IL"]["summary"]["sharpe"]) >= abs(gate_out["LW"]["summary"]["sharpe"]) else "LW")
    s_ = gate_out[hd]["summary"]
    log(f"  six conditional legs (gross, %/day, t): " + "; ".join(f"{k} {v['mean_daily']*100:+.3f} (t {v['t_nw']:+.2f})" for k, v in legs.items()))
    log(f"  CLEARS BAR      : {bool(clearing)}   (headline arm reported: {hd}-active)")
    R["_verdict"] = dict(clears_bar=bool(clearing), headline_arm=hd, arms_clearing=clearing, sharpe=s_["sharpe"],
                         sharpe_ci=s_["sharpe_ci"], pf=s_["pf"], pf_ci=s_["pf_ci"], fluke=gate_out[hd]["fluke"],
                         placebo_ok=placebo_ok)
    R["_meta"] = dict(candidate="Amihud-Illiquidity x Momentum Double Sort (Liquid Winners / Illiquid Losers)",
                      angle="Cross-sectional crypto factor strategies",
                      source="Begusic & Kostanjcar (2019) arXiv:1904.00890",
                      run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), fee_recheck=FEE_RECHECK,
                      fee_sources_reused=FEE_SOURCES, cost_scenarios={k: dict(v) for k, v in COST_SCENARIOS.items()},
                      preregistration=dict(rebal_days=REBAL_DAYS, t_mom=T_MOM, t_illiq=T_ILLIQ, hist_days=HIST_DAYS,
                                           floor=FLOOR_PRIMARY, floor_mode=FLOOR_MODE_PRIMARY, terciles=[TERCILE_LO, TERCILE_HI],
                                           min_cell=MIN_CELL, phase=PHASE_PRIMARY, gate_scenario=GATE_SCENARIO,
                                           bars_per_year=BARS_PER_YEAR, boot_B=BOOT_B, boot_L=BOOT_L, seed=SEED,
                                           notional=ASSUMED_NOTIONAL, participation_cap=PARTICIPATION_CAP),
                      deviations=["USD 1M daily-volume floor (rolling-7d median never below, 26 weeks) substitutes for "
                                  "the paper's USD 1M market-cap floor never breached (no cap history)",
                                  "dollar-volume-weighted benchmark substitutes for the cap-weighted market",
                                  "single-venue Binance USDT spot prices instead of CoinMarketCap composites",
                                  "the paper's 15-term/14 Amihud sum is read as the mean of 14 daily observations",
                                  "unit of observation = one 14-day holding period (formed periods only; dropped "
                                  "rebalances are cash and excluded from the series)",
                                  "Roll half-spread per symbol-YEAR (cost model, not a signal)"],
                      elapsed_s=round(time.time() - t0, 1))
    JSON_PATH.write_text(json.dumps(R, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nwrote {JSON_PATH}")
    log(f"wrote {LOG_PATH}")
    log(f"elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
