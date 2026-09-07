#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DeFi LIQUIDATION-BARRIER PROBABILITY as a FORCED-SELLING DOWNSIDE SIGNAL
=======================================================================
Full-rigor empirical test.  Angle: DeFi liquidation-cascade / cascade-timing.

CANDIDATE
    An elevated model-implied probability that a representative leveraged DeFi
    collateral position breaches its protocol liquidation threshold within horizon t
    proxies impending protocol-forced collateral selling, and should therefore precede
    NEGATIVE returns in the collateral asset.  Traded as a short of the collateral
    asset's USDT-M perpetual.

SOURCE
    Belenko & Vosorov (2025), "DeFi Liquidation Risk Modeling Using Geometric Brownian
    Motion", arXiv:2505.08100.  The barrier probability implemented in step 3 below is
    that paper's zero-drift reflection-principle expression.

    *** PROVENANCE CAVEAT -- STATED UP FRONT, NOT BURIED ***
    The source paper is a RISK-MODELLING paper.  It is validated only against its own
    Monte Carlo simulation, NOT against real observed liquidation events, and it
    proposes NO trading rule of any kind.  The directional-short overlay tested here is
    the survey's own extension, not the paper's claim.  A null result therefore falsifies
    the OVERLAY, and closes the DeFi-liquidation angle for this project (the other three
    papers in that angle are hard-blocked on archive-node event logs and private-relay
    execution, neither of which is reachable here); it does not falsify the paper.

PROTOCOL CONSTANTS -- REAL, ON-CHAIN, CITED
    Pulled by this directory's fetch_aave_v3_reserve_config.py from Aave v3 Ethereum
    mainnet through the free keyless publicnode JSON-RPC endpoint, at chain head block
    25927363 (block time 2026-09-07T18:47:23Z, script run 2026-09-07/08):
        WETH  Pool.getConfiguration bitmap -> LTV_max = 80.50 %, LT = 83.00 %, bonus 5 %
        WBTC  Pool.getConfiguration bitmap -> LTV_max = 73.00 %, LT = 78.00 %, bonus 5 %
    Each number is CROSS-CHECKED through a second, independent contract path
    (AaveProtocolDataProvider.getReserveConfigurationData, whose address is itself
    resolved from the PoolAddressesProvider rather than hard-coded); the two agreed
    exactly or the fetch would have aborted.  Function selectors were computed with
    keccak-256, which was itself verified against the standard empty-string test vector
    before use -- no selector is hard-coded from memory.

    HONEST CAVEAT, DISCLOSED NOT HIDDEN: Aave's LTV/LT parameters have CHANGED over the
    2021-2026 sample (they are governance-set and only the CURRENT values are publicly
    queryable without an archive node).  Current constants are therefore applied to the
    whole history.  This is exactly why the pre-registered LT SENSITIVITY BAND
    {0.75, 0.80, 0.825} is mandatory rather than optional, and why it is reported as a
    band and not as a single number.

EXTRACTED RULE (pre-registered; fixed before any result existed)
    For each collateral asset A in {ETH, BTC(WBTC)}, at each daily decision time T
    (23:00 UTC close of the last COMPLETED hourly bar; every input uses only bars closing
    <= T):

    1. COHORT   Rolling cohort of representative borrowers, one opened on each of the
                trailing K = 90 days.  A borrower opened on day d borrows at the protocol
                max LTV, so its liquidation barrier is
                    S_liq(d) = S_d * (LTV_max(A) / LT(A)).
    2. VOL      sigma_T = annualised realised vol from the trailing 30 calendar days of
                HOURLY log returns of A (720 hourly returns), scaled by sqrt(24*365),
                using only bars closing <= T.
    3. BARRIER  P(d) = 2 * Phi( ln(S_liq(d) / S_T) / (sigma_T * sqrt(t)) ),
                P(d) = 1 when S_T <= S_liq(d); clipped to [0, 1].
                Primary horizon t = 7/365; secondary t = 14/365 and 30/365.
    4. AGG      Pbar_T = equal-weighted mean of P(d) over the 90-day cohort.
    5. ENTRY    If Pbar_T > q_T: SHORT A's USDT-M perp, hold exactly t, flatten,
                re-evaluate.  Otherwise flat.  q_T = 80th percentile of the Pbar history
                on an EXPANDING window using only values <= T.  Second pre-registered
                variant: fixed q = 0.10.
    6. EXEC     Enter at the OPEN of the bar AFTER T (one-bar lag).  Real Binance funding
                charged bar-by-bar from actual settlement timestamps; a SHORT perp
                RECEIVES positive funding.

    ADDED PRE-REGISTERED CHOICE (the spec leaves it open; stated so it is not a silent
    degree of freedom): the expanding quantile needs a minimum history before it means
    anything.  MIN_Q_HIST = 365 Pbar observations (one full year) is the PRIMARY; the
    fan {90, 180, 252} is reported as a disclosed sensitivity and is never a headline.

MANDATORY CONTROL ARMS (the candidate is not gradeable without them)
    (a) SIGN-FLIPPED   long on the same trigger.
    (b) DEGENERACY     Pbar_T replaced by sigma_T alone, identical machinery.  P is
                       monotone in sigma_T at a fixed drawdown state, so this arm tests
                       whether the barrier construction adds ANY information over plain
                       realised volatility.  If it matches or beats the real signal, the
                       candidate is a plain vol-timing rule and is reported as such.
    (c) PLACEBO        random timing matched on trade count AND holding duration, 500 reps.
    (d) LT BAND        LT in {0.75, 0.80, 0.825} re-run identically.

RIGOR GATE (identical to the sibling FX project's; non-negotiable)
    1. Strictly causal.  2. Full real-data span, real costs, no cost-free headline.
    3. OOS by calendar year.  4. 95 % block-bootstrap CI on BOTH annualised Sharpe and
    profit factor; CONFIRMED-eligible only if PF CI low > 1.0 AND Sharpe CI low > 0.
    5. Fluke-window check: best single calendar year excluded, must still clear gate 4.
    6. Explicit named bug-class checks (see BUG-CLASS list below).

BUG-CLASS CHECKS EXPLICITLY IMPLEMENTED AND REPORTED
    [A] funding sign on a SHORT leg (a short RECEIVES positive funding)
    [B] one-bar execution lag actually applied (runtime assertion on decision indices)
    [C] expanding-quantile leakage (q_T recomputed from scratch and asserted)
    [D] sigma window built only from CLOSED bars (<= T), gap-spanning returns dropped
    [E] overlapping holding periods (non-overlapping primary, overlapping secondary)
    [F] degeneracy of the signal against plain realised vol (control arm b)
    [G] cost / trade accounting identity (bar-sum == trade-sum, asserted every arm)
    [H] cherry-picked window (full span; fluke check; per-year breakdown)
    [I] daily-grid integrity (hourly grid regular, 00:00-aligned, whole days)
    [J] funding settlement bucketing at the entry-bar boundary (sensitivity arm)

REUSE DISCLOSURE (explicit, per instruction)
    REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py (same directory):
        the FEE_SOURCES documentation block, COST_SCENARIOS (incl. the gradeable /
        non-gradeable split), leg_cost(), run_position_path(), sharpe_pf(),
        block_bootstrap(), by_year(), summarise(), build_records(), agg(),
        build_weeks(), hill_tail_index(), and the perp-grid assertions inside the
        daily loader.
    REUSED AS DATA: applications/problem7_statarb_perpbasis/results/cost_model.json --
        Roll (1984) measured per-symbol effective half-spreads (BTCUSDT and ETHUSDT are
        both in the measured set; nothing is proxied here).
    REUSED PATTERN (not code): the keyless publicnode JSON-RPC access shape from
        paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py, used by this
        candidate's separate Aave-constant fetch script.
    BUILT FRESH for this candidate: the whole signal side -- hourly realised-vol
        estimator, the cohort barrier construction, the reflection-principle barrier
        probability, the causal expanding-quantile threshold, the open-to-open execution
        grid, the non-overlapping / overlapping position builders, the matched random
        placebo, the LT band, the degeneracy arm, and every diagnostic below.
    NOT REUSED / NOT CONTRADICTED: applications/problem7_statarb_* is a different
        (statistical-power) framing of perp-basis and pairs stat-arb.  This candidate is
        neither a basis nor a pairs trade; it shares only the measured cost model, and
        contradicts none of that thread's conclusions.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib

import numpy as np
import pandas as pd
from scipy import stats as sps

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
AAVE_JSON = ROOT / "data" / "aave_v3_params" / "aave_v3_ethereum_reserve_config.json"
RES = HERE / "results_defi_liquidation_barrier"
RES.mkdir(exist_ok=True)
LOG_PATH = RES / "defi_liquidation_barrier_log.txt"
JSON_PATH = RES / "defi_liquidation_barrier_results.json"

_LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    _LOG.append(s)


# ================= PRE-REGISTRATION (frozen before any result existed) =================
SYMBOLS = ["BTCUSDT", "ETHUSDT"]
SYM_TO_AAVE = {"BTCUSDT": "WBTC", "ETHUSDT": "WETH"}

K_COHORT = 90              # borrowers, one opened per trailing day
VOL_DAYS = 30              # calendar days of hourly returns
VOL_BARS = VOL_DAYS * 24   # 720 hourly log returns
T_PRIMARY = 7.0 / 365.0
T_SECONDARY = (14.0 / 365.0, 30.0 / 365.0)
T_ALL = (T_PRIMARY,) + T_SECONDARY
Q_PCT = 0.80               # expanding-quantile level
Q_FIXED = 0.10             # second pre-registered variant
MIN_Q_HIST = 365           # PRIMARY minimum expanding history (days)
MIN_Q_HIST_FAN = (90, 180, 252)
EXEC_LAG = 1               # decision at close(T) -> enter at open of day T+1
LT_BAND = (0.75, 0.80, 0.825)

DAYS_PER_YEAR = 365
BARS_PER_YEAR = DAYS_PER_YEAR
BOOT_B = 5000
BOOT_L_WEEKS = 4
BOOT_L_ALT = (2, 8, 13)
SEED = 20260908
PLACEBO_REPS = 500
HILL_TAIL_FRACS = (0.05, 0.10)

PRIMARY_ARM = "BARRIER_short_t7_expq80_nonoverlap"
GATE_SCENARIO = "TYPICAL"

HOUR_MS = 3_600_000
DAY_MS = 86_400_000

# ------------------------------------------------------------------ cost model / fees
# REUSED VERBATIM (documentation block) from paper_candidate_tsm_28d_5d_han_kang_ryu.py.
FEE_SOURCES = {
    "checked_utc": "2026-09-07",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": ("https://www.binance.com/en/fee/schedule fetched 2026-09-07 by this "
                         "thread's funding-carry candidate: Regular User (VIP 0) spot "
                         "Maker/Taker = 0.100% / 0.100%, 'BNB 25% off' -> 0.075%/0.075%. "
                         "NOT USED in this candidate -- execution is perp-only; spot is "
                         "the SIGNAL source only and is never traded."),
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
                          "half a tick. Built 2026-08-06, reused here as DATA. BTCUSDT and "
                          "ETHUSDT are both in the measured set: perp half-spreads "
                          "1.254 bp and 2.339 bp respectively. Nothing is proxied."),
    "funding_source": ("data/crypto_perpbasis/<SYM>_funding.csv -- real Binance funding "
                       "settlement history, 6210 rows/symbol, charged bar-by-bar from the "
                       "actual settlement timestamps, never modelled or annualised."),
    "aave_params_source": ("data/aave_v3_params/aave_v3_ethereum_reserve_config.json -- real "
                           "on-chain Aave v3 Ethereum Pool.getConfiguration bitmap at block "
                           "25927363 (2026-09-07T18:47:23Z), cross-checked against "
                           "AaveProtocolDataProvider.getReserveConfigurationData."),
    "size_assumption": ("Assumed traded size 100 000 USDT gross across 2 symbols => 50 000 USDT "
                        "per position, single-venue perp. At that size on BTC/ETH USDT-M perps "
                        "(the two deepest crypto perp books in existence) the measured Roll "
                        "half-spreads are conservative; the PESSIMISTIC arm's 2x multiplier "
                        "brackets any residual impact."),
}

FEE_PERP_TAKER = 0.00050
FEE_PERP_TAKER_BNB = 0.00045
FEE_PERP_MAKER = 0.00020
FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_SPOT_MAKER = 0.00100

ASSUMED_GROSS_NOTIONAL_USDT = 100_000

# REUSED VERBATIM (structure + arm definitions) from paper_candidate_tsm_28d_5d_han_kang_ryu.py.
COST_SCENARIOS = {
    "OPTIMISTIC":  dict(fee=FEE_PERP_TAKER_BNB, spot_fee=FEE_SPOT_TAKER_BNB, hs_mult=0.5,
                        note="VIP-0 taker with the BNB discount, half the measured Roll "
                             "half-spread (Roll on 1m bars is an UPPER bound on the quoted "
                             "spread)."),
    "TYPICAL":     dict(fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER, hs_mult=1.0,
                        note="VIP-0 USDT-M taker 0.050% + the measured Roll half-spread. "
                             "PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(fee=FEE_PERP_TAKER, spot_fee=FEE_SPOT_TAKER, hs_mult=2.0,
                        note="VIP-0 taker + 2x Roll half-spread, standing in for market "
                             "impact at the assumed size."),
    "MAKER_FLOOR": dict(fee=FEE_PERP_MAKER, spot_fee=FEE_SPOT_MAKER, hs_mult=0.0,
                        note="VIP-0 USDT-M MAKER 0.020%, zero spread paid. NOT gate-eligible. "
                             "A threshold-crossing entry cannot reliably be worked passively "
                             "(the trigger is a risk-off state), so this is a FLOOR only."),
    "ZERO_COST":   dict(fee=0.0, spot_fee=0.0, hs_mult=0.0,
                        note="DIAGNOSTIC ONLY, NOT gate-eligible and never a headline: zero "
                             "transaction cost (real funding still charged). Its only purpose "
                             "is to separate 'a raw edge that costs eat' from 'no raw edge'."),
}
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}
GRADEABLE = [k for k in COST_SCENARIOS if k not in NON_GRADEABLE]


# ============================================================================ data
def load_symbol_daily(sym: str) -> dict:
    """Daily UTC panel: perp OPEN (execution), spot CLOSE (signal), hourly spot (vol), funding.

    BUG-CLASS [I]: the perp hourly grid is asserted regular (3 600 000 ms), 00:00-aligned
    and a whole number of days, exactly as the reused TSM loader does -- so day j is
    hourly bars [24j, 24j+24), the daily OPEN is the open of the 00:00 bar and the daily
    CLOSE is the close of the 23:00 bar.  Nothing about the grid is assumed.

    The SPOT hourly series has real Binance maintenance gaps, so it is NOT indexed
    positionally; it is bucketed by UTC date (last close in the day) and its hourly log
    returns are filtered to consecutive-hour pairs only (BUG-CLASS [D]).

    Funding: every real settlement is bucketed by its UTC DATE and summed.  A position
    held over execution interval j spans [00:00 day j, 00:00 day j+1), which is exactly
    the set of settlements timestamped inside UTC day j.  Sign convention (BUG-CLASS
    [A], reused from the TSM/funding-carry candidates): a LONG perp PAYS when the rate is
    positive, so the return contribution is  -pos * funding_rate; with pos = -1 (short)
    and a positive rate that is a CREDIT.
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

    perp_open = p["open"].to_numpy(np.float64)[0::24].copy()    # execution price at 00:00
    perp_close = p["close"].to_numpy(np.float64)[23::24].copy()
    day_ms = ts[0::24].copy()

    # ---- spot (SIGNAL ONLY, never traded)
    s = pd.read_csv(DATA / f"{sym}_spot_1h.csv")
    sts = s["open_time_ms"].to_numpy(np.int64)
    sclose = s["close"].to_numpy(np.float64)
    order = np.argsort(sts, kind="stable")
    sts, sclose = sts[order], sclose[order]
    assert np.all(np.diff(sts) > 0), f"{sym}: duplicate spot timestamps"
    sday = (sts // DAY_MS) * DAY_MS
    df = pd.DataFrame({"d": sday, "c": sclose})
    last = df.groupby("d")["c"].last()
    spot_close = np.full(n_d, np.nan)
    ii = pd.Index(day_ms).get_indexer(last.index.to_numpy())
    good = ii >= 0
    spot_close[ii[good]] = last.to_numpy()[good]
    n_missing_days = int(np.isnan(spot_close).sum())

    # hourly spot log returns, consecutive-hour pairs ONLY  (BUG-CLASS [D])
    lr = np.diff(np.log(sclose))
    ok = np.diff(sts) == HOUR_MS
    lr_valid = lr[ok]
    lr_end_ts = sts[1:][ok]          # OPEN time of the bar that ENDS each valid return
    n_dropped = int((~ok).sum())

    # ---- funding
    f = pd.read_csv(DATA / f"{sym}_funding.csv")
    ft = f["funding_time_ms"].to_numpy(np.int64)
    fr = f["funding_rate"].to_numpy(np.float64)
    fday = (ft // DAY_MS) * DAY_MS
    fund = np.zeros(n_d)
    pos_i = pd.Index(day_ms).get_indexer(fday)
    okf = pos_i >= 0
    np.add.at(fund, pos_i[okf], fr[okf])
    # entry-boundary sensitivity (BUG-CLASS [J]): funding EXCLUDING the 00:00 settlement
    is_midnight = (ft % DAY_MS) < HOUR_MS
    fund_ex_mid = np.zeros(n_d)
    sel = okf & (~is_midnight)
    np.add.at(fund_ex_mid, pos_i[sel], fr[sel])

    return dict(sym=sym, n=n_d, day_ms=day_ms,
                dates=pd.to_datetime(day_ms, unit="ms", utc=True),
                perp_open=perp_open, perp_close=perp_close,
                spot_close=spot_close, spot_days_missing=n_missing_days,
                lr_valid=lr_valid, lr_end_ts=lr_end_ts, lr_dropped=n_dropped,
                fund=fund, fund_ex_midnight=fund_ex_mid,
                funding_settlements_used=int(okf.sum()),
                funding_settlements_total=int(ft.size))


def load_costs() -> dict:
    """Measured Roll (1984) half-spreads, REUSED AS DATA from problem7_statarb_perpbasis.
    BTCUSDT and ETHUSDT are both in the measured set -- no proxying anywhere here."""
    j = json.loads(COST_JSON.read_text())
    per = j["per_symbol"]
    for s in SYMBOLS:
        assert s in per, f"{s} missing from the measured cost model -- refusing to invent one"
    return dict(perp={s: float(per[s]["hs_perp_used"]) for s in SYMBOLS},
                spot={s: float(per[s]["hs_spot_used"]) for s in SYMBOLS})


def load_aave() -> dict:
    j = json.loads(AAVE_JSON.read_text())
    return j


def build_weeks(day_ms: np.ndarray):
    """UTC-Monday-anchored calendar weeks over the DAILY grid.
    REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py, including its
    datetime64-unit bug guard."""
    idx = pd.to_datetime(day_ms, unit="ms", utc=True)
    monday = (idx.normalize() - pd.to_timedelta(idx.weekday, unit="D"))
    wk_ms = monday.tz_convert("UTC").tz_localize(None).astype("datetime64[ms]").astype("int64")
    chk = pd.to_datetime(np.asarray(wk_ms)[:1], unit="ms", utc=True)
    assert 2000 <= int(chk.year[0]) <= 2100, f"week timestamp unit is wrong: {chk}"
    uniq = np.unique(wk_ms)
    week_of_bar = pd.Index(uniq).get_indexer(wk_ms)
    return uniq, week_of_bar


# ============================================================================ signal
def realised_vol(d: dict) -> np.ndarray:
    """sigma_T for every day index, annualised, from the last VOL_BARS valid hourly spot
    log returns whose ending bar CLOSES at or before 23:59:59 of day T.  BUG-CLASS [D]:
    the cut is made on the ending bar's OPEN time < 00:00 of day T+1, i.e. only bars that
    have CLOSED by T are used; gap-spanning returns were already dropped in the loader."""
    n = d["n"]
    lr, ets = d["lr_valid"], d["lr_end_ts"]
    sigma = np.full(n, np.nan)
    # number of valid returns whose ending bar opens strictly before 00:00 of day j+1
    cut = np.searchsorted(ets, d["day_ms"] + DAY_MS, side="left")
    for j in range(n):
        e = cut[j]
        if e < VOL_BARS:
            continue
        w = lr[e - VOL_BARS:e]
        sigma[j] = w.std(ddof=1) * np.sqrt(24.0 * DAYS_PER_YEAR)
    return sigma


def barrier_prob_series(spot_close: np.ndarray, sigma: np.ndarray, ratio: float,
                        t_years: float, K: int = K_COHORT) -> np.ndarray:
    """Pbar_T for every day index.

    Cohort = borrowers opened on days T-K+1 .. T (the K most recent COMPLETED daily
    closes, T itself included).  Barrier S_liq(d) = S_d * ratio, ratio = LTV_max / LT.
    P(d) = 2*Phi( ln(S_liq(d)/S_T) / (sigma_T*sqrt(t)) ), = 1 if S_T <= S_liq(d),
    clipped to [0,1].  Everything uses prices at or before day T only.
    """
    n = spot_close.size
    out = np.full(n, np.nan)
    den_all = sigma * np.sqrt(t_years)
    for T in range(K - 1, n):
        st = spot_close[T]
        den = den_all[T]
        if not (np.isfinite(st) and np.isfinite(den)) or den <= 0:
            continue
        sl = spot_close[T - K + 1:T + 1] * ratio
        if not np.all(np.isfinite(sl)):
            continue
        z = np.log(sl / st) / den
        p = 2.0 * sps.norm.cdf(z)
        p = np.where(st <= sl, 1.0, p)          # explicit branch from the spec
        out[T] = float(np.clip(p, 0.0, 1.0).mean())
    return out


def expanding_quantile(x: np.ndarray, q: float, min_hist: int) -> np.ndarray:
    """q_T = quantile(x[first_valid .. T], q), STRICTLY causal (T included, nothing after).
    NaN until at least `min_hist` valid observations exist.  BUG-CLASS [C]."""
    n = x.size
    out = np.full(n, np.nan)
    hist = []
    for T in range(n):
        if np.isfinite(x[T]):
            hist.append(x[T])
        if len(hist) >= min_hist:
            out[T] = float(np.quantile(np.asarray(hist), q))
    return out


def rolling_quantile(x: np.ndarray, q: float, win: int) -> np.ndarray:
    """q_T = quantile of the last `win` VALID observations up to and including T.
    Also strictly causal.  Used only for the FAIR degeneracy comparison (see [9b]):
    an EXPANDING quantile is badly biased against any input with a secular trend, which
    realised vol has over 2021-2026 and Pbar does not, so the expanding-window degeneracy
    arm is not a like-for-like control on its own."""
    n = x.size
    out = np.full(n, np.nan)
    hist = []
    for T in range(n):
        if np.isfinite(x[T]):
            hist.append(x[T])
        if len(hist) >= win:
            out[T] = float(np.quantile(np.asarray(hist[-win:]), q))
    return out


# ============================================================================ positions
def build_positions_nonoverlap(trigger: np.ndarray, side: float, hold: int, n: int,
                               lag: int = EXEC_LAG, contiguous: bool = False):
    """Non-overlapping: at each day T, if FLAT and trigger[T], enter at the open of day
    T+lag and hold exactly `hold` execution intervals, i.e. pos[T+lag .. T+lag+hold-1].
    The position is flat again at day T+lag+hold, where it may re-trigger.

    Execution interval j spans [open(j), open(j+1)); interval n-1 has no next open, so no
    position may occupy it.  src[j] = the decision day whose data set the position
    (-1 if flat); the caller asserts src[j] <= j - lag  (BUG-CLASS [B])."""
    pos = np.zeros(n)
    src = np.full(n, -1, np.int64)
    T = 0
    n_trig = 0
    while T < n:
        if not (np.isfinite(trigger[T]) and trigger[T]):
            T += 1
            continue
        n_trig += 1
        a = T + lag
        b = min(a + hold - 1, n - 2)            # never occupy the last interval
        if a > n - 2:
            break
        pos[a:b + 1] = side
        src[a:b + 1] = T
        # PRIMARY (contiguous=False): re-evaluate at the first decision time at which the
        # book is already flat -> one flat day between consecutive trades.  SENSITIVITY
        # (contiguous=True): re-evaluate at the close of the LAST held day, so a new block
        # can start the instant the old one flattens, with no gap.  Both are strictly
        # causal; the second is the tighter reading of "hold exactly t, then re-evaluate".
        T = (a + hold) if not contiguous else (T + hold)
    return pos, src, n_trig


def build_positions_overlap(trigger: np.ndarray, side: float, hold: int, n: int,
                            lag: int = EXEC_LAG):
    """SECONDARY (BUG-CLASS [E]): the literal every-day reading -- `hold` sub-books of
    1/hold capital each, sub-book p evaluating only on days T with T mod hold == p.  Each
    keeps its own honest round-trip costs (a real desk would net turnover across
    sub-books, which can only reduce cost)."""
    books = []
    for p in range(hold):
        pos = np.zeros(n)
        src = np.full(n, -1, np.int64)
        for T in range(p, n, hold):
            if not (np.isfinite(trigger[T]) and trigger[T]):
                continue
            a = T + lag
            b = min(a + hold - 1, n - 2)
            if a > n - 2:
                break
            pos[a:b + 1] = side
            src[a:b + 1] = T
        books.append((pos, src, 0))
    return books


# ============================================================================ engine
def leg_cost(fee: float, hs: float, hs_mult: float) -> float:
    """One-way, one-leg all-in cost as a fraction of that leg's notional.
    REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py."""
    return fee + hs_mult * hs


def run_position_path(pos: np.ndarray, ret: np.ndarray, fund: np.ndarray, c1: float,
                      funding_sign: float = 1.0, carry_rate: np.ndarray = None,
                      weight: float = 1.0):
    """Daily net return series + per-trade net returns for ONE symbol on ONE position path.
    REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py.

        r[j] = pos[j]*ret[j] - pos[j]*funding_sign*fund[j] - |pos[j]-pos[j-1]|*c1
    plus a final liquidation cost |pos[n-1]|*c1.  A LONG perp PAYS positive funding, so a
    SHORT (pos<0) RECEIVES it -- BUG-CLASS [A]."""
    n = pos.size
    prev = np.empty(n)
    prev[0] = 0.0
    prev[1:] = pos[:-1]
    turn = np.abs(pos - prev)
    cost = turn * c1
    cost[-1] += abs(pos[-1]) * c1
    fpay = pos * funding_sign * fund
    r = pos * ret - fpay - cost
    if carry_rate is not None:
        r = r - carry_rate
    r = r * weight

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


# ============================================================================ statistics
# REUSED VERBATIM (agg / sharpe_pf / block_bootstrap / by_year / summarise /
# build_records / hill_tail_index) from paper_candidate_tsm_28d_5d_han_kang_ryu.py.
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
        log(f"  {label:46s} Sharpe {sh:+7.3f} CI[{sl:+.3f},{shh:+.3f}]  "
            f"PF {pf:6.3f} CI[{pl:.3f},{ph:.3f}]  trades {ntr:5d}  win {wr:5.1f}%  "
            f"annR {ann*100:+7.2f}%  gate={'PASS' if out['gate_pass'] else 'FAIL'}")
    return out, a


def build_records(r_port, trades, week_of_bar, weeks, day_ms):
    """trades: list of (exit_bar_index, net), bucketed into the week the trade EXITS in.
    REUSED VERBATIM from paper_candidate_tsm_28d_5d_han_kang_ryu.py."""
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


def hill_tail_index(x: np.ndarray, frac: float):
    """Hill (1975) tail index on |x|.  alpha <= 2 => infinite variance => the Sharpe ratio
    is not a well-defined population quantity.  REUSED VERBATIM."""
    v = np.sort(np.abs(x[np.isfinite(x) & (x != 0)]))[::-1]
    k = int(max(10, np.floor(frac * v.size)))
    if v.size < k + 2 or v[k] <= 0:
        return dict(alpha=float("nan"), se=float("nan"), k=0, n=int(v.size))
    a = 1.0 / float(np.mean(np.log(v[:k] / v[k])))
    return dict(alpha=float(a), se=float(a / np.sqrt(k)), k=int(k), n=int(v.size))


# ============================================================================ portfolio
def run_arm(panel, costs, pos_by_sym, scenario, week_of_bar, weeks, day_ms, syms,
            charge_funding=True, fund_key="fund"):
    """Equal-weighted portfolio over `syms`, perp venue only.  pos_by_sym[s] is a single
    (pos, src, _) tuple or a LIST of such (the overlapping sub-books)."""
    sc = COST_SCENARIOS[scenario]
    w = 1.0 / len(syms)
    n = panel[syms[0]]["n"]
    r_port = np.zeros(n)
    trades = []
    per_sym = {}
    cost_total = 0.0
    fund_total = 0.0
    gross_exp = np.zeros(n)
    for s in syms:
        d = panel[s]
        c1 = leg_cost(sc["fee"], costs["perp"][s], sc["hs_mult"])
        ret = d["ret_exec"]
        fund = d[fund_key] if charge_funding else np.zeros(n)
        books = pos_by_sym[s]
        if not isinstance(books, list):
            books = [books]
        sub_w = 1.0 / len(books)
        r_sym = np.zeros(n)
        c_sym = f_sym = 0.0
        tr_sym = []
        for (pos, _src, _z) in books:
            r, tr, c, fp = run_position_path(pos, ret, fund, c1, funding_sign=1.0,
                                             weight=sub_w)
            r_sym += r
            c_sym += c
            f_sym += fp
            tr_sym.extend(tr)
            gross_exp += w * sub_w * np.abs(pos)
        # BUG-CLASS [G]: bar-sum must equal trade-sum exactly, asserted EVERY arm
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
                          funding_pnl=float(-f_sym),
                          time_in_market=float(np.mean([np.mean(p != 0) for (p, _s, _z) in books])))
    recs = build_records(r_port, trades, week_of_bar, weeks, day_ms)
    return recs, dict(per_symbol=per_sym, r_port=r_port, cost_total=float(cost_total),
                      funding_total=float(fund_total), gross_exp=gross_exp)


# ============================================================================ main
def main():
    t_start = dt.datetime.now(dt.timezone.utc)
    log("=" * 100)
    log("DeFi LIQUIDATION-BARRIER PROBABILITY as a FORCED-SELLING DOWNSIDE SIGNAL")
    log("Belenko & Vosorov (2025), arXiv:2505.08100 -- directional-short OVERLAY (survey's")
    log("extension; the paper itself proposes no trading rule and is validated only against")
    log("its own Monte Carlo, NOT against real liquidation data).")
    log(f"run started {t_start.isoformat()}")
    log("=" * 100)

    # ------------------------------------------------------------------ inputs
    aave = load_aave()
    log("\n[1] PROTOCOL CONSTANTS -- real, on-chain, cross-checked")
    log(f"  source {AAVE_JSON.relative_to(ROOT)}")
    log(f"  RPC {aave['rpc']}  block {aave['block_number']} @ {aave['block_time_utc']}")
    log(f"  Pool {aave['pool']}  PoolDataProvider {aave['pool_data_provider']} "
        f"(resolved from AddressesProvider, not hard-coded)")
    ratios = {}
    for sym in SYMBOLS:
        nm = SYM_TO_AAVE[sym]
        a = aave["assets"][nm]
        ratios[sym] = a["ltv"] / a["liq_threshold"]
        log(f"  {sym:9s} <- Aave {nm:5s} LTV_max {a['ltv']:.4f}  LT {a['liq_threshold']:.4f}  "
            f"bonus {a['liq_bonus']:.3f}  -> barrier ratio LTV/LT = {ratios[sym]:.6f} "
            f"(barrier sits {100*(1-ratios[sym]):.2f}% below the open price)")
        log(f"            bitmap {a['config_bitmap_hex']}  cross-check: {a['cross_check']}")
    log("  CAVEAT (disclosed, not hidden): Aave LTV/LT are governance-set and have CHANGED")
    log("  over 2021-2026; only CURRENT values are publicly queryable without an archive")
    log("  node, so current constants are applied to the whole history.  This is exactly why")
    log("  the LT sensitivity band {0.75, 0.80, 0.825} below is mandatory.")

    costs = load_costs()
    log("\n[2] COSTS -- real published schedules + measured spreads, no invented numbers")
    for k, v in FEE_SOURCES.items():
        log(f"  {k}: {v}")
    for s in SYMBOLS:
        for k in GRADEABLE:
            c1 = leg_cost(COST_SCENARIOS[k]["fee"], costs["perp"][s], COST_SCENARIOS[k]["hs_mult"])
            log(f"  {s} {k:12s} one-way {c1*1e4:6.3f} bp -> round trip {2*c1*1e4:6.3f} bp "
                f"(hs {costs['perp'][s]*1e4:.3f} bp x {COST_SCENARIOS[k]['hs_mult']})")

    log("\n[3] DATA")
    panel = {}
    for s in SYMBOLS:
        d = load_symbol_daily(s)
        n = d["n"]
        ret = np.zeros(n)
        ret[:n - 1] = d["perp_open"][1:] / d["perp_open"][:n - 1] - 1.0   # open-to-open
        ret[n - 1] = 0.0            # no next open; interval n-1 is never occupied
        d["ret_exec"] = ret
        panel[s] = d
        log(f"  {s}: {n} daily bars {d['dates'][0].date()} .. {d['dates'][-1].date()} "
            f"({n/365.25:.2f} y); spot days missing {d['spot_days_missing']}; "
            f"hourly spot returns valid {d['lr_valid'].size} (dropped {d['lr_dropped']} "
            f"gap-spanning); funding settlements {d['funding_settlements_used']}/"
            f"{d['funding_settlements_total']} inside the kline span")
        log(f"        mean funding/settlement {d['fund'].sum()/max(1,d['funding_settlements_used'])*1e4:+.4f} bp; "
            f"mean daily funding {d['fund'].mean()*1e4:+.4f} bp "
            f"(positive => a SHORT is PAID)")
    n = panel[SYMBOLS[0]]["n"]
    day_ms = panel[SYMBOLS[0]]["day_ms"]
    for s in SYMBOLS:
        assert panel[s]["n"] == n and np.array_equal(panel[s]["day_ms"], day_ms), \
            "symbol day grids differ"
    weeks, week_of_bar = build_weeks(day_ms)
    dates = panel[SYMBOLS[0]]["dates"]
    log(f"  common daily grid: {n} bars, {weeks.size} calendar weeks")

    log("\n[4] SIGNAL CONSTRUCTION (strictly causal)")
    sig = {}
    for s in SYMBOLS:
        d = panel[s]
        sigma = realised_vol(d)
        d["sigma"] = sigma
        first_sig = int(np.flatnonzero(np.isfinite(sigma))[0])
        pb = {}
        for t in T_ALL:
            pb[t] = barrier_prob_series(d["spot_close"], sigma, ratios[s], t)
        d["pbar"] = pb
        sig[s] = pb
        fv = int(np.flatnonzero(np.isfinite(pb[T_PRIMARY]))[0])
        p = pb[T_PRIMARY][np.isfinite(pb[T_PRIMARY])]
        log(f"  {s}: sigma valid from bar {first_sig} ({dates[first_sig].date()}), "
            f"median {np.nanmedian(sigma)*100:.1f}% ann, range "
            f"[{np.nanmin(sigma)*100:.1f}%, {np.nanmax(sigma)*100:.1f}%]")
        log(f"       Pbar(t=7d) valid from bar {fv} ({dates[fv].date()}), n={p.size}, "
            f"mean {p.mean():.4f} median {np.median(p):.4f} "
            f"p80 {np.quantile(p,0.8):.4f} max {p.max():.4f}; "
            f"days at Pbar>0.10: {(p>0.10).sum()}")

    # ----------------------------------------------------- BUG-CLASS [C] leakage check
    log("\n[5] BUG-CLASS CHECKS on the signal machinery")
    rng = np.random.default_rng(SEED)
    bug = {}
    leak_bad = 0
    for s in SYMBOLS:
        x = panel[s]["pbar"][T_PRIMARY]
        qe = expanding_quantile(x, Q_PCT, MIN_Q_HIST)
        panel[s]["qexp"] = qe
        idxs = np.flatnonzero(np.isfinite(qe))
        for T in rng.choice(idxs, size=min(40, idxs.size), replace=False):
            h = x[:T + 1]
            h = h[np.isfinite(h)]
            ref = float(np.quantile(h, Q_PCT))
            if abs(ref - qe[T]) > 1e-12:
                leak_bad += 1
            # a quantile that used ANY future value would generally differ from this one
        # positive control: deliberately compute a FULL-SAMPLE quantile and show it differs
        full_q = float(np.quantile(x[np.isfinite(x)], Q_PCT))
        n_diff = int(np.sum(np.abs(qe[idxs] - full_q) > 1e-9))
        log(f"  [C] {s}: expanding q80 recomputed from scratch on 40 random days -- "
            f"{'OK, 0 mismatches' if leak_bad == 0 else f'{leak_bad} MISMATCHES'}; "
            f"differs from the (illegal) full-sample q80={full_q:.4f} on "
            f"{n_diff}/{idxs.size} days -> the expanding series is genuinely not the "
            f"full-sample one")
        bug[f"expanding_quantile_recheck_{s}"] = dict(mismatches=int(leak_bad),
                                                      full_sample_q80=full_q,
                                                      days_differing=n_diff,
                                                      first_tradeable=str(dates[idxs[0]].date()))
    # sigma causality: recompute one day by brute force from raw CSV timestamps
    for s in SYMBOLS:
        d = panel[s]
        T = 1000
        cut_ts = d["day_ms"][T] + DAY_MS
        m = d["lr_end_ts"] < cut_ts
        w = d["lr_valid"][m][-VOL_BARS:]
        ref = w.std(ddof=1) * np.sqrt(24.0 * DAYS_PER_YEAR)
        assert abs(ref - d["sigma"][T]) < 1e-12, f"{s}: sigma window mismatch"
        last_used = pd.to_datetime(d["lr_end_ts"][m][-1], unit="ms", utc=True)
        log(f"  [D] {s}: sigma[T={T}] ({dates[T].date()}) uses {w.size} hourly returns, last "
            f"ending bar opens {last_used} (< 00:00 of day T+1) -- closed bars only, OK")
        bug[f"sigma_window_{s}"] = dict(bars=int(w.size), last_bar_open=str(last_used),
                                        decision_day=str(dates[T].date()))

    # ----------------------------------------------------- position builders + [B]
    def triggers(s, t_years, mode, min_hist=MIN_Q_HIST, fixed=None, lt_override=None,
                 ratio_override=None, roll_win=None, force=None):
        """Boolean trigger array for symbol s.  mode: 'barrier' | 'sigma' | 'raw'."""
        d = panel[s]
        if mode == "barrier":
            if ratio_override is not None:
                x = barrier_prob_series(d["spot_close"], d["sigma"], ratio_override, t_years)
            else:
                x = d["pbar"][t_years] if t_years in d["pbar"] else \
                    barrier_prob_series(d["spot_close"], d["sigma"], ratios[s], t_years)
        elif mode == "sigma":
            x = d["sigma"].copy()
        elif mode == "raw":
            x = force.astype(float)
        else:
            raise ValueError(mode)
        if mode == "raw":
            return force.astype(bool), x, np.zeros(x.size)
        if fixed is not None:
            thr = np.full(x.size, fixed)
            valid = np.isfinite(x)
        elif roll_win is not None:
            thr = rolling_quantile(x, Q_PCT, roll_win)
            valid = np.isfinite(x) & np.isfinite(thr)
        else:
            thr = expanding_quantile(x, Q_PCT, min_hist)
            valid = np.isfinite(x) & np.isfinite(thr)
        trig = np.zeros(x.size, bool)
        trig[valid] = x[valid] > thr[valid]
        return trig, x, thr

    def make_positions(t_years, side, mode="barrier", min_hist=MIN_Q_HIST, fixed=None,
                       overlap=False, ratio_override=None, roll_win=None, force=None,
                       contiguous=False):
        hold = int(round(t_years * DAYS_PER_YEAR))
        out = {}
        meta = {}
        for s in SYMBOLS:
            trig, x, thr = triggers(s, t_years, mode, min_hist, fixed,
                                    ratio_override=(ratio_override.get(s) if isinstance(ratio_override, dict) else ratio_override),
                                    roll_win=roll_win,
                                    force=(force.get(s) if isinstance(force, dict) else force))
            if overlap:
                books = build_positions_overlap(trig, side, hold, n)
                out[s] = books
                # [B] every sub-book
                for (pos, src, _z) in books:
                    occ = pos != 0
                    assert np.all(src[occ] <= np.flatnonzero(occ) - EXEC_LAG), \
                        f"{s}: look-ahead in overlapping book"
                meta[s] = dict(n_trigger_days=int(trig.sum()), hold=hold)
            else:
                pos, src, ntrig = build_positions_nonoverlap(trig, side, hold, n,
                                                             contiguous=contiguous)
                occ = pos != 0
                assert np.all(src[occ] <= np.flatnonzero(occ) - EXEC_LAG), \
                    f"{s}: look-ahead -- a position uses a decision day not >= lag earlier"
                assert np.all(pos[n - 1] == 0), f"{s}: position occupies the unusable last interval"
                out[s] = (pos, src, 0)
                meta[s] = dict(n_entries=int(ntrig), n_trigger_days=int(trig.sum()),
                               hold=hold, time_in_market=float(occ.mean()))
        return out, meta

    pos_primary, meta_primary = make_positions(T_PRIMARY, -1.0)
    log("\n  [B] one-bar execution lag -- runtime assertion src[j] <= j - 1 passed for every")
    log("      occupied interval in every arm built below (an occupied interval j is entered")
    log("      at open(j) using only data through the close of day j-1).")
    for s in SYMBOLS:
        pos, src, _ = pos_primary[s]
        occ = np.flatnonzero(pos != 0)
        gaps = occ - src[occ]
        log(f"      {s}: {occ.size} occupied intervals, decision->execution gap "
            f"min {gaps.min()} max {gaps.max()} days (min must be >= 1)")
        bug[f"exec_lag_{s}"] = dict(min_gap=int(gaps.min()), max_gap=int(gaps.max()),
                                    occupied=int(occ.size))
        assert gaps.min() >= EXEC_LAG

    # ----------------------------------------------------- [A] funding sign
    log("\n  [A] FUNDING SIGN on a SHORT leg -- the single most dangerous sign error here.")
    fund_check = {}
    for s in SYMBOLS:
        d = panel[s]
        pos, _s, _z = pos_primary[s]
        held = pos != 0
        f_held = d["fund"][held]
        # engine's own funding P&L for this path, zero costs, zero price return
        r, _tr, _c, fp = run_position_path(pos, np.zeros(n), d["fund"], 0.0)
        pnl_fund = float(-fp)
        log(f"      {s}: mean funding on HELD days {f_held.mean()*1e4:+.4f} bp/day "
            f"({held.sum()} days, {(f_held>0).sum()} positive); engine funding P&L for the "
            f"SHORT book {pnl_fund*100:+.4f}% of notional -> a positive mean rate must give a "
            f"POSITIVE (credit) P&L for a short: {'OK' if np.sign(pnl_fund) == np.sign(f_held.mean()) else 'SIGN ERROR'}")
        # independent hand calculation on the first trade
        a = int(np.flatnonzero(held)[0])
        b = a
        while b + 1 < n and pos[b + 1] == pos[a]:
            b += 1
        hand = float(-pos[a] * d["fund"][a:b + 1].sum())
        eng = float(-(pos[a:b + 1] * d["fund"][a:b + 1]).sum())
        assert abs(hand - eng) < 1e-15
        log(f"           hand-check trade 1 ({dates[a].date()}..{dates[b].date()}): "
            f"short receives {hand*1e4:+.3f} bp, engine {eng*1e4:+.3f} bp -- identical")
        fund_check[s] = dict(mean_funding_held_bp=float(f_held.mean() * 1e4),
                             short_funding_pnl_pct=pnl_fund * 100,
                             sign_ok=bool(np.sign(pnl_fund) == np.sign(f_held.mean())))
    bug["funding_sign"] = fund_check

    # ------------------------------------------- [5b] POSITIVE CONTROL / ENGINE VALIDATION
    # A near-exactly-zero headline is as suspicious as a spectacular one.  Before any null
    # is believed, the whole pipeline (trigger -> positions -> open-to-open returns ->
    # funding -> costs -> weekly records -> bootstrap -> gate) must be shown capable of
    # REGISTERING a real edge and of returning gate_pass=True when one exists.  If it
    # cannot, the null below would be an artefact of the harness, not a fact about markets.
    log("\n[5b] POSITIVE CONTROL -- can this harness detect an edge at all?")
    log("     (deliberately NON-CAUSAL oracle; labelled, never gradeable, never a headline)")
    posctl = {}
    h7 = int(round(T_PRIMARY * DAYS_PER_YEAR))
    oracle = {}
    for s in SYMBOLS:
        d = panel[s]
        f = np.zeros(n, bool)
        for T in range(n):
            a, b = T + EXEC_LAG, T + EXEC_LAG + h7
            if b <= n - 1:
                f[T] = (d["perp_open"][b] / d["perp_open"][a] - 1.0) < 0.0
        oracle[s] = f
    pos_or, _m = make_positions(T_PRIMARY, -1.0, mode="raw", force=oracle)
    recs, _d = run_arm(panel, costs, pos_or, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
    posctl["oracle_short_lookahead"], _ = summarise(
        recs, "[POS-CTL] ORACLE short (LOOK-AHEAD ON PURPOSE) TYPICAL")
    assert posctl["oracle_short_lookahead"]["gate_pass"], \
        "POSITIVE CONTROL FAILED: the harness cannot register even a perfect-foresight edge"
    log("      -> the harness DOES return gate_pass=True on a genuine edge, so a FAIL below")
    log("         is a statement about the signal, not about the machinery.")
    # always-on arms, cross-checked against the independently computed buy-and-hold
    for side, nm in [(-1.0, "always-SHORT"), (+1.0, "always-LONG")]:
        allon = {s: np.ones(n, bool) for s in SYMBOLS}
        pa, _m = make_positions(T_PRIMARY, side, mode="raw", force=allon)
        recs, det = run_arm(panel, costs, pa, "ZERO_COST", week_of_bar, weeks, day_ms, SYMBOLS)
        posctl[f"{nm}_zerocost"], _ = summarise(recs, f"[POS-CTL] {nm} ZERO_COST [diag]")
    posctl["note"] = ("always-LONG at ZERO_COST should track buy-and-hold minus the funding "
                      "a long pays; always-SHORT should be its mirror. Both reported for "
                      "independent cross-checking of the return/funding wiring.")
    bug["positive_control_gate_pass"] = bool(posctl["oracle_short_lookahead"]["gate_pass"])
    bug["positive_control_oracle_sharpe"] = float(posctl["oracle_short_lookahead"]["sharpe"])

    # ----------------------------------------------------- raw predictive content
    log("\n[6] RAW PREDICTIVE CONTENT (cost-free diagnostic, never a headline)")
    predict = {}
    for s in SYMBOLS:
        d = panel[s]
        x = d["pbar"][T_PRIMARY]
        h = int(round(T_PRIMARY * DAYS_PER_YEAR))
        # forward h-day OPEN-to-OPEN return actually earnable from the decision at T
        fwd = np.full(n, np.nan)
        for T in range(n):
            a, b = T + EXEC_LAG, T + EXEC_LAG + h
            if b <= n - 1:
                fwd[T] = d["perp_open"][b] / d["perp_open"][a] - 1.0
        m = np.isfinite(x) & np.isfinite(fwd)
        rho, pv = sps.spearmanr(x[m], fwd[m])
        dec = pd.qcut(pd.Series(x[m]), 10, labels=False, duplicates="drop")
        tab = pd.DataFrame({"d": dec, "f": fwd[m]}).groupby("d")["f"].agg(["mean", "count"])
        sg, pvs = sps.spearmanr(d["sigma"][m], fwd[m])
        log(f"  {s}: Spearman(Pbar_T, fwd {h}d return) = {rho:+.4f} (p={pv:.3f}, n={m.sum()}) "
            f"-- for the SHORT thesis this must be NEGATIVE")
        log(f"        Spearman(sigma_T, fwd {h}d return) = {sg:+.4f} (p={pvs:.3f})")
        log(f"        top-decile Pbar mean fwd {h}d return {tab['mean'].iloc[-1]*100:+.3f}% "
            f"(n={int(tab['count'].iloc[-1])}) vs bottom decile "
            f"{tab['mean'].iloc[0]*100:+.3f}% (n={int(tab['count'].iloc[0])}); "
            f"unconditional {np.nanmean(fwd[m])*100:+.3f}%")
        predict[s] = dict(spearman_pbar=float(rho), p_pbar=float(pv),
                          spearman_sigma=float(sg), p_sigma=float(pvs), n=int(m.sum()),
                          top_decile_fwd=float(tab["mean"].iloc[-1]),
                          bottom_decile_fwd=float(tab["mean"].iloc[0]),
                          uncond_fwd=float(np.nanmean(fwd[m])),
                          decile_means=[float(v) for v in tab["mean"].tolist()])

    # ------------------------------------- [6b] MECHANISM TEST, independent of the wrapper
    # The trading rule is only one way to read the mechanism.  This tests the MECHANISM
    # itself -- "high Pbar precedes negative collateral returns" -- directly, at many
    # horizons, with Newey-West standard errors that account for the overlap induced by
    # using every day's forward window.  Purely diagnostic: NOTHING here can promote the
    # candidate, and no horizon found significant here would be adopted as a new headline
    # (that would be exactly the cherry-picking bug class [H]).  Its job is to make sure a
    # real effect was not missed because 7 days is the wrong horizon.
    log("\n[6b] MECHANISM TEST (Newey-West, overlapping windows; DIAGNOSTIC ONLY)")
    log("     H0: forward return does not depend on Pbar.  A real forced-selling effect")
    log("     should show a NEGATIVE slope / NEGATIVE trigger-state mean at some horizon.")
    import statsmodels.api as sm
    mech = {}
    for s in SYMBOLS:
        d = panel[s]
        x = d["pbar"][T_PRIMARY]
        trig, _x, _thr = triggers(s, T_PRIMARY, "barrier")
        rows = []
        for hh in (1, 2, 3, 5, 7, 10, 14, 21, 30):
            fwd = np.full(n, np.nan)
            for T in range(n):
                a, b = T + EXEC_LAG, T + EXEC_LAG + hh
                if b <= n - 1:
                    fwd[T] = d["perp_open"][b] / d["perp_open"][a] - 1.0
            m = np.isfinite(x) & np.isfinite(fwd)
            xr = pd.Series(x[m]).rank(pct=True).to_numpy()      # rank -> scale-free slope
            X = sm.add_constant(xr)
            fit = sm.OLS(fwd[m], X).fit(cov_type="HAC", cov_kwds={"maxlags": max(1, hh - 1)})
            # trigger-state contrast
            mt = m & trig
            mn = m & (~trig) & np.isfinite(d["qexp"])
            if mt.sum() > 5 and mn.sum() > 5:
                dm = fwd[mt].mean() - fwd[mn].mean()
                z = np.concatenate([fwd[mt], fwd[mn]])
                g = np.concatenate([np.ones(mt.sum()), np.zeros(mn.sum())])
                f2 = sm.OLS(z, sm.add_constant(g)).fit(cov_type="HAC",
                                                       cov_kwds={"maxlags": max(1, hh - 1)})
                dm_t = float(f2.tvalues[1])
            else:
                dm, dm_t = float("nan"), float("nan")
            rows.append(dict(h=hh, slope=float(fit.params[1]), t=float(fit.tvalues[1]),
                             p=float(fit.pvalues[1]), n=int(m.sum()),
                             trig_minus_flat=float(dm), trig_t=dm_t,
                             trig_mean=float(fwd[mt].mean()) if mt.sum() else float("nan"),
                             flat_mean=float(fwd[mn].mean()) if mn.sum() else float("nan")))
            log(f"  {s} h={hh:2d}d: rank slope {rows[-1]['slope']*100:+7.3f}% "
                f"(NW t={rows[-1]['t']:+5.2f}, p={rows[-1]['p']:.3f})   "
                f"trigger mean {rows[-1]['trig_mean']*100:+6.2f}% vs flat "
                f"{rows[-1]['flat_mean']*100:+6.2f}% -> diff {dm*100:+6.2f}% "
                f"(NW t={dm_t:+5.2f})")
        mech[s] = rows
    nsig = sum(1 for s in SYMBOLS for r in mech[s] if r["p"] < 0.05 and r["slope"] < 0)
    ntot = sum(len(mech[s]) for s in SYMBOLS)
    log(f"  -> negative AND p<0.05 in {nsig}/{ntot} (symbol, horizon) cells; "
        f"{int(0.025*ntot)}-ish would be expected by chance alone at a one-sided 2.5%.")

    # ----------------------------------------------------- PRIMARY + scenarios
    log("\n[7] PRIMARY ARM and COST SCENARIOS "
        f"({PRIMARY_ARM}; gate = {GATE_SCENARIO}, equal-weight 2-asset portfolio)")
    results = {}
    primary_a = None
    for sc in ["ZERO_COST", "MAKER_FLOOR", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"]:
        recs, det = run_arm(panel, costs, pos_primary, sc, week_of_bar, weeks, day_ms, SYMBOLS)
        tag = "" if sc in GRADEABLE else "  [NOT GATE-ELIGIBLE]"
        r, a = summarise(recs, f"PRIMARY short t=7d {sc}{tag}")
        r["per_symbol"] = det["per_symbol"]
        r["cost_total_frac"] = det["cost_total"]
        r["funding_pnl_frac"] = -det["funding_total"]
        results[f"primary_{sc}"] = r
        if sc == GATE_SCENARIO:
            primary_a = a
            primary_r = r
            primary_det = det

    log(f"\n  cost/funding decomposition at {GATE_SCENARIO}: total cost paid "
        f"{primary_r['cost_total_frac']*100:+.3f}% of notional, funding P&L "
        f"{primary_r['funding_pnl_frac']*100:+.3f}% (credit if positive), net total P&L "
        f"{primary_r['total_pnl']*100:+.3f}%")
    for s in SYMBOLS:
        ps = primary_r["per_symbol"][s]
        log(f"    {s}: {ps['trades']} trades, mean net {ps['mean_net_bp']:+.2f} bp, win "
            f"{ps['win_rate']*100:.1f}%, mean hold {ps['mean_hold_days']:.2f} d, time in "
            f"market {ps['time_in_market']*100:.1f}%, funding P&L {ps['funding_pnl']*100:+.3f}%")

    log("\n  OOS BY CALENDAR YEAR (gate scenario):")
    for y, v in primary_r["by_year"].items():
        log(f"    {y}: {v['bars']:4d} bars {v['trades']:4d} trades  PnL {v['pnl']*100:+8.3f}%  "
            f"Sharpe {v['sharpe']:+7.3f}  PF {v['pf']:6.3f}  win {v['win_rate']*100:5.1f}%")

    # ----------------------------------------------------- FLUKE CHECK
    log("\n[8] FLUKE-WINDOW CHECK (best single calendar year excluded)")
    yrs = sorted(primary_r["by_year"].keys())
    pnls = {y: primary_r["by_year"][y]["pnl"] for y in yrs}
    best = max(pnls, key=pnls.get)
    keep = np.flatnonzero(primary_a["yr"] != best)
    sh2, pf2, ann2 = sharpe_pf(primary_a, keep)
    sl2, sh2h, pl2, ph2 = block_bootstrap(primary_a, BOOT_L_WEEKS, idx=keep)
    fluke_pass = bool(np.isfinite(sl2) and np.isfinite(pl2) and sl2 > 0 and pl2 > 1.0)
    log(f"  best year by PnL = {best} ({pnls[best]*100:+.3f}%); excluding it: "
        f"Sharpe {sh2:+.3f} CI[{sl2:+.3f},{sh2h:+.3f}]  PF {pf2:.3f} CI[{pl2:.3f},{ph2:.3f}]  "
        f"-> fluke check {'PASS' if fluke_pass else 'FAIL'}")
    fluke = dict(best_year=int(best), best_year_pnl=float(pnls[best]),
                 sharpe=sh2, sharpe_ci=[sl2, sh2h], pf=pf2, pf_ci=[pl2, ph2],
                 pass_=fluke_pass,
                 all_year_pnl={int(k): float(v) for k, v in pnls.items()})
    # leave-one-year-out fan
    loo = {}
    for y in yrs:
        k = np.flatnonzero(primary_a["yr"] != y)
        s_, p_, _a_ = sharpe_pf(primary_a, k)
        a_, b_, c_, d_ = block_bootstrap(primary_a, BOOT_L_WEEKS, idx=k)
        loo[int(y)] = dict(sharpe=s_, sharpe_ci=[a_, b_], pf=p_, pf_ci=[c_, d_],
                           gate=bool(np.isfinite(a_) and np.isfinite(c_) and a_ > 0 and c_ > 1.0))
        log(f"    leave-out {y}: Sharpe {s_:+.3f} CI[{a_:+.3f},{b_:+.3f}] PF {p_:.3f} "
            f"CI[{c_:.3f},{d_:.3f}] gate={'PASS' if loo[int(y)]['gate'] else 'FAIL'}")
    fluke["leave_one_year_out"] = loo

    # ----------------------------------------------------- CONTROL ARMS
    log("\n[9] MANDATORY CONTROL ARMS")
    controls = {}

    log("  (a) SIGN-FLIPPED (long on the same trigger):")
    pos_long, _ = make_positions(T_PRIMARY, +1.0)
    recs, _d = run_arm(panel, costs, pos_long, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
    controls["a_sign_flipped_long"], _ = summarise(recs, "(a) LONG on the same trigger TYPICAL")
    recs, _d = run_arm(panel, costs, pos_long, "ZERO_COST", week_of_bar, weeks, day_ms, SYMBOLS)
    controls["a_sign_flipped_long_zerocost"], _ = summarise(
        recs, "(a) LONG on the same trigger ZERO_COST [diag]")

    log("  (b) DEGENERACY ARM -- sigma_T alone replaces Pbar_T (identical machinery):")
    pos_sig, meta_sig = make_positions(T_PRIMARY, -1.0, mode="sigma")
    recs, _d = run_arm(panel, costs, pos_sig, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
    controls["b_degeneracy_sigma_short"], deg_a = summarise(recs, "(b) SHORT on sigma_T q80 TYPICAL")
    recs, _d = run_arm(panel, costs, pos_sig, "ZERO_COST", week_of_bar, weeks, day_ms, SYMBOLS)
    controls["b_degeneracy_sigma_short_zerocost"], _ = summarise(
        recs, "(b) SHORT on sigma_T q80 ZERO_COST [diag]")
    # how much do the two triggers actually differ?
    ov = {}
    for s in SYMBOLS:
        tb, xb, _ = triggers(s, T_PRIMARY, "barrier")
        tsg, xs, _ = triggers(s, T_PRIMARY, "sigma")
        m = np.isfinite(panel[s]["pbar"][T_PRIMARY]) & np.isfinite(panel[s]["sigma"])
        rho, _ = sps.spearmanr(panel[s]["pbar"][T_PRIMARY][m], panel[s]["sigma"][m])
        both = int((tb & tsg).sum())
        ov[s] = dict(spearman_pbar_sigma=float(rho), trig_barrier=int(tb.sum()),
                     trig_sigma=int(tsg.sum()), trig_both=both,
                     jaccard=float(both / max(1, int((tb | tsg).sum()))))
        log(f"      {s}: Spearman(Pbar, sigma) = {rho:+.4f}; trigger days barrier "
            f"{int(tb.sum())} vs sigma {int(tsg.sum())}, overlap {both} "
            f"(Jaccard {ov[s]['jaccard']:.3f})")
    controls["b_trigger_overlap"] = ov
    log("      [9b] FAIR degeneracy re-run: an EXPANDING quantile is biased against an input")
    log("      with a secular trend, and realised vol HAS one over 2021-2026 while Pbar does")
    log("      not -- which is why the sigma arm above fired only 10 times.  Re-run BOTH")
    log("      signals against a causal ROLLING 365-day q80 so the machinery is identical:")
    fair = {}
    for mode, nm in [("barrier", "Pbar"), ("sigma", "sigma")]:
        pf_, mf_ = make_positions(T_PRIMARY, -1.0, mode=mode, roll_win=365)
        recs, _d = run_arm(panel, costs, pf_, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
        fair[nm], _ = summarise(recs, f"(b-fair) SHORT on {nm} ROLLING-365d q80 TYPICAL")
        fair[nm]["entries_per_symbol"] = {s: mf_[s]["n_entries"] for s in SYMBOLS}
    controls["b_fair_rolling365"] = fair
    log("      -> if the sigma arm matches or beats Pbar under identical machinery, the")
    log("         candidate is a plain vol-timing rule and must be reported as one.")

    log("  (c) RANDOM-TIMING PLACEBO (matched on trade count AND holding duration, "
        f"{PLACEBO_REPS} reps):")
    hold = int(round(T_PRIMARY * DAYS_PER_YEAR))
    target = {s: int((pos_primary[s][0] != 0).sum() // hold) for s in SYMBOLS}
    # eligible decision days = those where the real arm COULD have decided
    elig = {}
    for s in SYMBOLS:
        _t, x, thr = triggers(s, T_PRIMARY, "barrier")
        elig[s] = np.flatnonzero(np.isfinite(x) & np.isfinite(thr))
    prng = np.random.default_rng(SEED + 1)
    pl_sh, pl_pf, pl_pnl = [], [], []
    for rep in range(PLACEBO_REPS):
        pb = {}
        for s in SYMBOLS:
            pos = np.zeros(n)
            src = np.full(n, -1, np.int64)
            cand = prng.permutation(elig[s])
            taken = 0
            for T in cand:
                if taken >= target[s]:
                    break
                a, b = T + EXEC_LAG, min(T + EXEC_LAG + hold - 1, n - 2)
                if a > n - 2 or np.any(pos[a:b + 1] != 0):
                    continue
                pos[a:b + 1] = -1.0
                src[a:b + 1] = T
                taken += 1
            pb[s] = (pos, src, 0)
        recs, _d = run_arm(panel, costs, pb, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
        aa = agg(recs)
        s_, p_, _ = sharpe_pf(aa)
        pl_sh.append(s_)
        pl_pf.append(p_)
        pl_pnl.append(float(aa["s"].sum()))
    pl_sh = np.array(pl_sh, float)
    pl_pf = np.array(pl_pf, float)
    pl_pnl = np.array(pl_pnl, float)
    real_sh, real_pf = primary_r["sharpe"], primary_r["pf"]
    pct_sh = float((pl_sh < real_sh).mean() * 100)
    pct_pf = float((pl_pf < real_pf).mean() * 100)
    log(f"      matched trade counts per symbol: {target}")
    log(f"      placebo Sharpe: mean {np.nanmean(pl_sh):+.3f} sd {np.nanstd(pl_sh):.3f} "
        f"p5 {np.nanpercentile(pl_sh,5):+.3f} p95 {np.nanpercentile(pl_sh,95):+.3f}; "
        f"real {real_sh:+.3f} sits at the {pct_sh:.1f}th percentile")
    log(f"      placebo PF    : mean {np.nanmean(pl_pf):6.3f} sd {np.nanstd(pl_pf):.3f} "
        f"p5 {np.nanpercentile(pl_pf,5):.3f} p95 {np.nanpercentile(pl_pf,95):.3f}; "
        f"real {real_pf:.3f} sits at the {pct_pf:.1f}th percentile")
    controls["c_placebo"] = dict(reps=PLACEBO_REPS, matched_trades=target,
                                 sharpe_mean=float(np.nanmean(pl_sh)),
                                 sharpe_sd=float(np.nanstd(pl_sh)),
                                 sharpe_p5=float(np.nanpercentile(pl_sh, 5)),
                                 sharpe_p95=float(np.nanpercentile(pl_sh, 95)),
                                 pf_mean=float(np.nanmean(pl_pf)),
                                 pf_p5=float(np.nanpercentile(pl_pf, 5)),
                                 pf_p95=float(np.nanpercentile(pl_pf, 95)),
                                 real_sharpe=real_sh, real_pf=real_pf,
                                 real_sharpe_percentile=pct_sh, real_pf_percentile=pct_pf)

    log("  (d) LT SENSITIVITY BAND (LT in {0.75, 0.80, 0.825}, LTV_max held at Aave's real "
        "current value):")
    ltband = {}
    for lt in LT_BAND:
        ro = {s: (aave["assets"][SYM_TO_AAVE[s]]["ltv"] / lt) for s in SYMBOLS}
        pos_lt, _m = make_positions(T_PRIMARY, -1.0, ratio_override=ro)
        recs, _d = run_arm(panel, costs, pos_lt, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
        lab = f"(d) LT={lt:.3f} ratios " + "/".join(f"{ro[s]:.4f}" for s in SYMBOLS)
        ltband[f"LT_{lt}"], _ = summarise(recs, lab)
    ro_real = {s: ratios[s] for s in SYMBOLS}
    log(f"      (real on-chain LT values for reference: "
        + ", ".join(f"{SYM_TO_AAVE[s]} LT={aave['assets'][SYM_TO_AAVE[s]]['liq_threshold']:.3f} "
                    f"ratio={ro_real[s]:.4f}" for s in SYMBOLS) + ")")
    controls["d_lt_band"] = ltband

    # ----------------------------------------------------- pre-registered variants
    log("\n[10] PRE-REGISTERED SECONDARY VARIANTS (all reported, none is the headline)")
    variants = {}
    log("  horizons (t = 14d, 30d), same expanding-q80 rule:")
    for t in T_SECONDARY:
        pv, _m = make_positions(t, -1.0)
        recs, _d = run_arm(panel, costs, pv, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
        variants[f"t_{int(round(t*365))}d"], _ = summarise(
            recs, f"t = {int(round(t*365))}d short expanding-q80")

    log("  fixed threshold q = 0.10 (second pre-registered variant), all three horizons:")
    for t in T_ALL:
        pv, mv = make_positions(t, -1.0, fixed=Q_FIXED)
        nent = sum(mv[s]["n_entries"] for s in SYMBOLS)
        if nent == 0:
            log(f"    t = {int(round(t*365))}d fixed q=0.10: ZERO entries (Pbar never exceeds "
                f"0.10 at this horizon) -- not gradeable")
            variants[f"fixed_q10_t{int(round(t*365))}d"] = dict(label="no trades", trades=0)
            continue
        recs, _d = run_arm(panel, costs, pv, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
        variants[f"fixed_q10_t{int(round(t*365))}d"], _ = summarise(
            recs, f"t = {int(round(t*365))}d short FIXED q=0.10")

    log("  overlapping construction (SECONDARY, BUG-CLASS [E]):")
    pv = make_positions(T_PRIMARY, -1.0, overlap=True)[0]
    recs, _d = run_arm(panel, costs, pv, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
    variants["overlapping_t7d"], _ = summarise(recs, "t = 7d short OVERLAPPING sub-books")

    log(f"  MIN_Q_HIST fan (primary {MIN_Q_HIST}; disclosed sensitivity, never a headline):")
    for mh in MIN_Q_HIST_FAN:
        pv, _m = make_positions(T_PRIMARY, -1.0, min_hist=mh)
        recs, _d = run_arm(panel, costs, pv, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
        variants[f"min_q_hist_{mh}"], _ = summarise(recs, f"t = 7d short MIN_Q_HIST={mh}")

    log("  per-asset (SECONDARY -- reported to avoid hiding dispersion, NOT a selection menu):")
    for s in SYMBOLS:
        recs, _d = run_arm(panel, costs, {s: pos_primary[s]}, GATE_SCENARIO,
                           week_of_bar, weeks, day_ms, [s])
        variants[f"asset_{s}"], _ = summarise(recs, f"t = 7d short {s} ALONE")

    log("  re-entry-timing sensitivity (PRIMARY leaves one flat day between blocks; this")
    log("  variant re-evaluates at the close of the last held day, so blocks are contiguous):")
    pv, mv = make_positions(T_PRIMARY, -1.0, contiguous=True)
    recs, _d = run_arm(panel, costs, pv, GATE_SCENARIO, week_of_bar, weeks, day_ms, SYMBOLS)
    variants["contiguous_reentry"], _ = summarise(recs, "t = 7d short CONTIGUOUS re-entry")

    log("  [J] funding-boundary sensitivity (entry-bar 00:00 settlement excluded):")
    recs, _d = run_arm(panel, costs, pos_primary, GATE_SCENARIO, week_of_bar, weeks, day_ms,
                       SYMBOLS, fund_key="fund_ex_midnight")
    variants["funding_ex_midnight"], _ = summarise(
        recs, "t = 7d short, 00:00 settlements excluded")

    log("  bootstrap block-length sensitivity on the PRIMARY arm:")
    blk = {}
    for L in BOOT_L_ALT:
        a_, b_, c_, d_ = block_bootstrap(primary_a, L)
        blk[f"L{L}w"] = dict(sharpe_ci=[a_, b_], pf_ci=[c_, d_])
        log(f"    block L={L:2d} weeks: Sharpe CI[{a_:+.3f},{b_:+.3f}]  PF CI[{c_:.3f},{d_:.3f}]")

    # ----------------------------------------------------- tails + benchmarks
    log("\n[11] DIAGNOSTICS")
    ht = {}
    rp = primary_det["r_port"]
    for f in HILL_TAIL_FRACS:
        h = hill_tail_index(rp, f)
        ht[f"frac_{f}"] = h
        log(f"  Hill tail index (top {f*100:.0f}%): alpha {h['alpha']:.3f} +/- {h['se']:.3f} "
            f"(k={h['k']}, n={h['n']}) -- alpha<=2 would make the Sharpe ill-defined")
    bh = {}
    for s in SYMBOLS:
        d = panel[s]
        r = d["ret_exec"][:n - 1]
        bh[s] = dict(ann_return=float(r.mean() * DAYS_PER_YEAR),
                     sharpe=float(r.mean() / r.std(ddof=1) * np.sqrt(DAYS_PER_YEAR)))
        log(f"  buy-and-hold {s}: annualised {bh[s]['ann_return']*100:+.2f}%, "
            f"Sharpe {bh[s]['sharpe']:+.3f} (context only, not a benchmark the gate uses)")

    # ----------------------------------------------------- VERDICT
    log("\n" + "=" * 100)
    gate4 = bool(primary_r["gate_pass"])
    clears = bool(gate4 and fluke_pass)
    log("VERDICT")
    log(f"  PRIMARY ARM  {PRIMARY_ARM}  @ {GATE_SCENARIO} costs, equal-weight BTC+ETH")
    log(f"    Sharpe {primary_r['sharpe']:+.4f}  95% CI [{primary_r['sharpe_ci'][0]:+.4f}, "
        f"{primary_r['sharpe_ci'][1]:+.4f}]")
    log(f"    PF     {primary_r['pf']:.4f}  95% CI [{primary_r['pf_ci'][0]:.4f}, "
        f"{primary_r['pf_ci'][1]:.4f}]")
    log(f"    gate 4 (BOTH CI lows exclude breakeven): {'PASS' if gate4 else 'FAIL'}")
    log(f"    gate 5 (fluke: best year {best} excluded): {'PASS' if fluke_pass else 'FAIL'}")
    log(f"  CLEARS BAR: {clears}")
    log("=" * 100)

    out = dict(
        candidate="DeFi Liquidation-Barrier Probability as a Forced-Selling Downside Signal",
        angle="DeFi liquidation-cascade / cascade-timing",
        source="Belenko & Vosorov (2025), arXiv:2505.08100 (risk-modelling paper; the "
               "directional-short overlay is the survey's extension, not the paper's claim; "
               "the paper is validated only against its own Monte Carlo, not real "
               "liquidation data)",
        run_utc=t_start.isoformat(),
        finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        assets=SYMBOLS,
        data_span=[str(dates[0].date()), str(dates[-1].date())], daily_bars=int(n),
        aave_params=aave, barrier_ratios=ratios,
        prereg=dict(K_COHORT=K_COHORT, VOL_DAYS=VOL_DAYS, T_PRIMARY=T_PRIMARY,
                    T_SECONDARY=list(T_SECONDARY), Q_PCT=Q_PCT, Q_FIXED=Q_FIXED,
                    MIN_Q_HIST=MIN_Q_HIST, EXEC_LAG=EXEC_LAG, LT_BAND=list(LT_BAND),
                    primary_arm=PRIMARY_ARM, gate_scenario=GATE_SCENARIO,
                    boot_B=BOOT_B, boot_L_weeks=BOOT_L_WEEKS, seed=SEED),
        fee_sources=FEE_SOURCES, cost_scenarios={k: {kk: vv for kk, vv in v.items()}
                                                 for k, v in COST_SCENARIOS.items()},
        measured_halfspreads_perp=costs["perp"],
        results=results, fluke=fluke, controls=controls, variants=variants,
        positive_control=posctl, mechanism_test=mech,
        bootstrap_block_sensitivity=blk, predictive_diagnostics=predict,
        hill_tail=ht, buy_and_hold=bh, bug_checks=bug,
        gate4_pass=gate4, fluke_pass=fluke_pass, clears_bar=clears,
    )
    JSON_PATH.write_text(json.dumps(out, indent=1, default=float))
    LOG_PATH.write_text("\n".join(_LOG), encoding="utf-8")
    print(f"\nwrote {JSON_PATH}\nwrote {LOG_PATH}")


if __name__ == "__main__":
    main()
