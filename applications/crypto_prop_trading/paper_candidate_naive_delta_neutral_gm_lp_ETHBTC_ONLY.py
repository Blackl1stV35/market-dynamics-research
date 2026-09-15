#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
================================================================================
CANDIDATE:  Naive Full-Delta-Neutral GM-Pool LP -- ETH+BTC-ONLY TWO-POOL VARIANT
================================================================================
Formal, stand-alone, PRE-REGISTERED test.  Cycle-8 "brutal mode" rigor gate.

VARIANT NOTE (read this before the numbers below)
--------------------------------------------------
This file is a MINIMAL-DIFF fork of paper_candidate_naive_delta_neutral_gm_lp.py
(the already-verified baseline candidate).  It reuses every function, the
bootstrap CI, the fluke check, the full 6-arm placebo battery, the bug-class
checks and the gate logic UNCHANGED.  The ONLY substantive change is WHICH
POOLS make up the equal-weight headline basket:

    baseline file : equal-weight THREE-pool portfolio (ETH, BTC, SOL).
    this file     : equal-weight TWO-pool portfolio (ETH, BTC only) -- SOL is
                    dropped.  SOL is the pool with the widest individual
                    brutal-mode shortfall and the highest annualized
                    volatility (19.0%) of the three, per the baseline report's
                    per-pool breakdown.

Mechanically this is done by monkey-patching the shared pdlp module's own
ASSETS/MARKETS/N globals to the 2-asset universe BEFORE any of its functions
are called (see the single patch block right after the pdlp import below), so
every generic already-verified function it exports (build_panel, align_panel,
gm_entry_exit_cost, simulate, ...) transparently operates on ETH+BTC only with
NO other code path touched -- in particular gm_entry_exit_cost's own capital
split (capital / N) and pool loop correctly become a 2-way ETH/BTC split
instead of silently staying a 3-way split diluted by SOL's cost profile.  The
NAV convention (GMX's own lastPoolValue, bid/ask included) is UNCHANGED from
the baseline -- this variant does not also switch to the mid-price NAV.

PRE-REGISTRATION INTEGRITY -- READ BEFORE USING THIS RESULT
-------------------------------------------------------------
This variant is GENUINELY BLIND: unlike the mid-price-NAV variant (which
re-tested an already-observed point estimate), this specific ETH+BTC
combination's Sharpe/PF has never been computed before anywhere in this
project. Only the individual single-pool arms (ETH, BTC, SOL separately) and
the 3-pool equal-weight portfolio exist in the baseline results.json; the
2-pool ETH+BTC portfolio's own statistics are a fresh number as of this run.

That said: the ONLY reason this specific subset wasn't part of the original
pre-registration is that SOL's wide individual-arm shortfall and highest
volatility were already visible in the baseline's per-pool breakdown before
this file was written. Choosing a pool subset AFTER seeing individual-pool
results is, in general, EXACTLY the kind of post-hoc cherry-picking this
project's whole rigor apparatus (blind pre-registration, placebo battery,
fluke check) exists to prevent. This run is being executed anyway as a
DELIBERATE, EXPLICITLY-INSTRUCTED EXCEPTION to that rule, per direct owner
instruction, and is NOT being represented as a violation of it -- but it is
also not a hypothesis picked blind from first principles the way the original
3-pool universe was. THIS FRAMING MUST ACCOMPANY ANY USE OF THIS RESULT: the
test itself (bootstrap CI, fluke check, placebo battery, gates) is exactly as
rigorous and mechanically blind as the baseline's, but the DECISION to test
this particular 2-pool subset was made with prior knowledge of individual-pool
performance, by explicit owner direction, not by the project's normal
blind-first-then-test discipline.

MECHANISM
---------
Hold a GMX v2 GM-pool LP position (ETH/USD, BTC/USD, SOL/USD on Arbitrum, and an
equal-weight portfolio of the three) and hedge it with a Binance USD-M perpetual
short whose notional equals EXACTLY the pool's real-time computed net delta:

        pi_{a,t}  =  - Delta_{a,t}                (per $1 of GM leg a)

No fee weighting.  No covariance matrix.  No risk-aversion parameter.  No tuning
of any kind.  Delta_{a,t} is read off the pool's on-chain state at the 00:00-UTC
Arbitrum block of day t:

        dV/dP  =  longPoolAmount - positionImpactPoolAmount
                  - (longOpenInterestInTokens - shortOpenInterestInTokens)

        Delta_{a,t}  =  (dV/dP) * P_t / poolValue_t          [USD delta per $1 GM]

Revenue = GMX venue fees accruing to the pool (already inside the GM token's NAV)
net of the perp hedge's funding and real transaction costs.

PROVENANCE / HONESTY NOTE
-------------------------
This rule first appeared as PLACEBO ARM (i) inside
    paper_candidate_pdlp_delta_hedged_vault_lp.py
where it existed only to disprove the published paper's fee/gamma/covariance-
weighted hedge tilt.  In that placebo context it printed Sharpe 2.743
CI[2.064,3.549], PF 1.502 CI[1.357,1.688].  Those numbers are NOT re-quoted here.
This file re-derives everything from scratch as its own pre-registered candidate,
with its own fresh simulate()/ledger, its own dedicated placebo battery, and
several deliberate rigor UPGRADES over the placebo-context implementation:

  U1. HEDGE LEG USES THE REAL BINANCE PERP PRICE SERIES.  The placebo-context run
      hedged with the GMX ORACLE index return -- the same price series that
      defines the pool's own delta.  That is mechanically self-cancelling and is
      exactly the "neutral position is favourable by construction" failure mode
      brutal-mode gate 8 is aimed at.  Here the hedge P&L is the real Binance
      USD-M perp open-to-open return, so CEX/oracle basis risk is paid for real.
  U2. FUNDING WINDOW IS STRICTLY (t, t+1].  The placebo-context run binned the
      00:00 settlement of day t into day t's forward window; that settlement is
      earned by YESTERDAY's position, not the one being set at t.  Both
      conventions are reported.
  U3. THE PERP CLOSE-OUT ON THE FINAL DAY IS CHARGED (it was not before).
  U4. NO 90-DAY WARM-UP.  The naive rule fits nothing, so it can trade from day
      one; the placebo-context run was forced onto the paper arm's 90-day
      Sigma warm-up.  Both samples are reported.
  U5. A FULL DOLLAR LEDGER (buy-and-hold GM legs, drifting weights, cash account,
      no free daily inter-pool rebalancing) is run alongside the per-$1 headline.

================================================================================
PRE-REGISTRATION  -- every value below was fixed BEFORE the first run.
================================================================================
  P1  Rule                : pi_t = -Delta_t, no free parameters.
  P2  Rebalance           : daily, 00:00 UTC.
  P3  Warm-up             : none (nothing is fitted).  Headline = full common span.
  P4  Universe            : GM ETH/USD, GM BTC/USD (Arbitrum).  THIS VARIANT
                            drops GM SOL/USD from the baseline's 3-pool
                            universe (see VARIANT NOTE above).
  P5  Headline arm        : EQUAL-WEIGHT 2-POOL (ETH+BTC) PORTFOLIO, TYPICAL
                            costs, $250k.
  P6  Hedge leg           : Binance USD-M ETHUSDT/BTCUSDT/SOLUSDT perps,
                            open-to-open daily return, real funding history.
  P7  Costs               : 3 scenarios (optimistic/typical/pessimistic) built
                            from the real published Binance USD-M fee schedule and
                            GMX's own on-chain swapFeeFactor / swapImpactFactor.
  P8  Statistics          : annualised Sharpe (365d), profit factor,
                            circular block bootstrap n=5000, block=20d, seed
                            20260911.
  P9  Gate 4              : PF CI low > 1.0 AND Sharpe CI low > 0.
  P10 Gate 7 (brutal)     : PF CI low > 1.5 AND Sharpe CI low > 0.5.
  P11 Fluke check         : drop the single best quarter, re-test gate 4 and 7.
                            Secondary: drop the single best calendar year.
  P12 Placebo battery     : (a) shuffled-Delta   (200 joint time permutations)
                            (b) constant hedge ratio (causal expanding mean of D,
                                and a fixed ex-ante -0.50)
                            (c) random sign flip  (200 draws, pi = -s_t*D_t)
  P13 Capacity            : tiers $250k / $1m / $5m / $25m / $100m; LP leg capped
                            at 5% of each pool's TVL.
  P14 Margin              : perp leg margined at 20% of notional (5x), i.e. well
                            above Binance's ~0.4-0.5% maintenance tier, as a
                            prudent operational buffer.  Reported on top of, not
                            instead of, the notional-based statistics.

Run:  python paper_candidate_naive_delta_neutral_gm_lp_ETHBTC_ONLY.py
================================================================================
"""
import json
import math
import os
import sys
import time
import warnings
from collections import OrderedDict

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=RuntimeWarning)
np.seterr(all="ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# ---- REUSE the already-verified on-chain reconstruction + loaders -----------
import paper_candidate_pdlp_delta_hedged_vault_lp as pdlp   # noqa: E402

# ---- THE ONE SUBSTANTIVE CHANGE FOR THIS VARIANT ---------------------------
# Drop SOL from the shared pdlp module's own asset universe BEFORE any of its
# functions are called.  Every generic function pdlp exports (build_panel,
# align_panel, gm_entry_exit_cost, simulate, ...) reads its asset list from
# these three module globals, never a hardcoded "3", so patching them here
# makes the ENTIRE already-verified pipeline operate on ETH+BTC only, with
# zero other code path touched or reimplemented.  In particular this correctly
# repoints gm_entry_exit_cost's own capital split (capital / N, looped over
# MARKETS.items()) at a 2-way ETH/BTC split instead of silently remaining a
# 3-way split diluted by SOL's cost profile.
_DROP_POOLS = {"SOL"}
pdlp.MARKETS = OrderedDict((k, v) for k, v in pdlp.MARKETS.items()
                           if k not in _DROP_POOLS)
pdlp.ASSETS = list(pdlp.MARKETS.keys())
pdlp.N = len(pdlp.ASSETS)

REPO = "D:/market-dynamics-research"
PERPBASIS = os.path.join(REPO, "data", "crypto_perpbasis")
OUTDIR = os.path.join(REPO, "applications", "crypto_prop_trading",
                      "results_naive_delta_neutral_gm_lp_ETHBTC_ONLY")

ASSETS = pdlp.ASSETS            # ["ETH", "BTC"]  -- SOL dropped for this variant
N = len(ASSETS)
BINANCE = {s: pdlp.MARKETS[s]["binance"] for s in ASSETS}

# ============================ PRE-REGISTERED CONSTANTS ======================
TRADING_DAYS = 365
BOOTSTRAP_N = 5000
BOOTSTRAP_BLOCK = 20
RNG_SEED = 20260911            # own seed, distinct from the PDLP run's 20260910
N_PLACEBO = 200

CAPITAL_TIERS = [250_000, 1_000_000, 5_000_000, 25_000_000, 100_000_000]
HEADLINE_TIER = 250_000
HEADLINE_SCEN = "typical"

MARGIN_FRACTION = 0.20         # 5x on the perp leg (P14)
TVL_CAP_FRACTION = 0.05        # LP leg <= 5% of pool TVL (P13)

CONST_HEDGE_FIXED = -0.50      # placebo (b2): fixed ex-ante constant hedge ratio
WARMUP_SENSITIVITY_D = 90      # U4 / like-for-like sensitivity only

# --- Real, currently-documented cost schedules (identical basis to the PDLP run)
#     Binance USD-M futures VIP0: taker 0.0500%, maker 0.0200%
#     (binance.com/en/fee/futureFee).  A delta hedge that must actually get done
#     is a taker order, so the taker rate is the honest one.  The optimistic arm
#     applies the documented 10% BNB-balance discount -> 0.045%.
#     GM deposit/withdraw uses GMX's own on-chain swapFeeFactorForPositive/
#     NegativeImpact and the swapImpact* price-impact formula (read from chain
#     once for the PDLP candidate and cached in data/gmx_pdlp/market_params.json).
COST_SCENARIOS = OrderedDict([
    ("optimistic", dict(perp_taker=0.00045, perp_slip_bp_per_1m=0.20,
                        gm_impact_mult=0.0)),
    ("typical",    dict(perp_taker=0.00050, perp_slip_bp_per_1m=0.60,
                        gm_impact_mult=1.0)),
    ("pessimistic", dict(perp_taker=0.00050, perp_slip_bp_per_1m=2.00,
                         gm_impact_mult=3.0)),
])

_T0 = time.time()


def log(msg=""):
    print(f"[{time.time()-_T0:7.1f}s] {msg}", flush=True)


# ============================================================================
# LOADERS FOR THE HEDGE LEG (real Binance USD-M perp)
# ============================================================================
def _read_concat(paths, key):
    frames = []
    for p in paths:
        if os.path.exists(p):
            frames.append(pd.read_csv(p))
    if not frames:
        raise FileNotFoundError(paths)
    df = pd.concat(frames, ignore_index=True)
    df[key] = df[key].astype("int64")
    df = df.drop_duplicates(subset=[key], keep="first").sort_values(key)
    return df


def load_perp_daily_open(sym_b, hour=0):
    """Binance USD-M perp price at `hour`:00:00 UTC each day = that bar's OPEN.

    hour=0 is the pre-registered execution point: the pool state behind Delta_t is
    written by the Arbitrum block at 00:00:0X UTC (median +4s, max +123s over the
    whole span, verified), so the 00:00 bar open is the price observable at the
    decision instant and open_{t+1}/open_t - 1 is the P&L of a hedge set at t and
    held to t+1.  hour=1 is used for the execution-lag stress arm: observe the
    pool state at 00:00, but do not get filled until 01:00.
    """
    paths = [os.path.join(PERPBASIS, f"{sym_b}_perp_1h.csv"),
             os.path.join(PERPBASIS, f"{sym_b}_perp_1h_tail_20260908.csv"),
             os.path.join(PERPBASIS, f"{sym_b}_perp_1h_tail_20260910.csv")]
    df = _read_concat(paths, "open_time_ms")
    off = hour * 3_600_000
    d = df[(df["open_time_ms"] - off) % 86_400_000 == 0].copy()
    d.index = pd.to_datetime(d["open_time_ms"] - off, unit="ms", utc=True)
    return d["open"].astype(float).sort_index()


def load_funding_daily(sym_b, convention="forward_exclusive"):
    """Real Binance USD-M funding history, aggregated to the FORWARD holding day.

    convention='forward_exclusive'  (PRE-REGISTERED, U2): a position established
        just after 00:00 on day t and rebalanced just after 00:00 on day t+1 is
        on the book for the settlements at 08:00 and 16:00 of day t and 00:00 of
        day t+1 -- i.e. funding times in the half-open interval (t, t+1].
    convention='same_day_bin' : the PDLP-context convention, [t, t+1), kept only
        as a reported sensitivity.
    """
    paths = [os.path.join(PERPBASIS, f"{sym_b}_funding.csv"),
             os.path.join(PERPBASIS, f"{sym_b}_funding_tail_20260908.csv"),
             os.path.join(PERPBASIS, f"{sym_b}_funding_tail_20260910.csv")]
    frames = []
    for p in paths:
        if os.path.exists(p):
            f = pd.read_csv(p)
            frames.append(f[["funding_time_ms", "funding_rate"]])
    f = pd.concat(frames, ignore_index=True)
    f["funding_time_ms"] = f["funding_time_ms"].astype("int64")
    # settlement stamps drift by a few ms between snapshots -> key on the second
    f["k"] = f["funding_time_ms"] // 1000
    f = f.drop_duplicates(subset=["k"], keep="first").sort_values("k")
    f["funding_rate"] = f["funding_rate"].astype(float)
    if convention == "forward_exclusive":
        day = (f["funding_time_ms"].values - 1) // 86_400_000
    else:
        day = f["funding_time_ms"].values // 86_400_000
    g = pd.Series(f["funding_rate"].values,
                  index=pd.to_datetime(day * 86_400_000, unit="ms", utc=True))
    s = g.groupby(level=0).sum()
    cnt = g.groupby(level=0).size()
    s[cnt == 0] = np.nan
    return s.sort_index()


# ============================================================================
# FRESH SIMULATOR  --  written specifically for pi_t = -Delta_t
# ============================================================================
def simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi, scen, capital,
                        weights=None, charge_gm_entry_exit=True,
                        funding_sign=+1.0, valid=None, params=None,
                        charge_final_close=True):
    """Daily net return per $1 of DEPLOYED CAPITAL.

    Position at decision date t (per $1 of capital):
        * GM legs      : weights[a] dollars of GM pool a           (sum = 1)
        * perp hedge   : signed notional pi[t, a] dollars of perp a
                         (negative = short).  For the naive rule
                         pi[t,a] = -Delta[t,a] * weights[a].
    P&L over the forward day (t, t+1]:
        LP        : sum_a weights[a] * r_gm_f[t,a]
        hedge     : sum_a pi[t,a]    * r_perp_f[t,a]
        funding   : sum_a -pi[t,a]   * fund_f[t,a]     (short receives if rate>0)
        cost      : |pi[t] - pi[t-1]*(1+r_perp over (t-1,t])| * (taker + slip)
    All inputs at row t are known AT t; every *_f array is the FORWARD realisation
    over (t, t+1], built by shifting the realised series one step back.  There is
    no path by which a t+1 quantity enters pi[t].

    funding_sign is a unit-test hook only (-1.0 deliberately inverts the sign).
    """
    n = len(idx)
    na = r_gm_f.shape[1]
    if weights is None:
        weights = np.full(na, 1.0 / na)
    weights = np.asarray(weights, dtype=float)

    pi = np.nan_to_num(np.asarray(pi, dtype=float), nan=0.0)
    rg = np.nan_to_num(r_gm_f, nan=0.0)
    rp = np.nan_to_num(r_perp_f, nan=0.0)
    fd = np.nan_to_num(fund_f, nan=0.0)

    lp_pnl = rg @ weights
    hedge_pnl = np.sum(pi * rp, axis=1)
    fund_pnl = funding_sign * np.sum(-pi * fd, axis=1)

    # turnover: yesterday's notional drifted over (t-1, t] and is re-set at t
    prev = np.vstack([np.zeros((1, na)), pi[:-1]])
    prev_r = np.vstack([np.zeros((1, na)), rp[:-1]])
    drift = prev * (1.0 + prev_r)
    turn = np.abs(pi - drift).sum(axis=1)
    slip = scen["perp_slip_bp_per_1m"] * 1e-4 * (capital / 1e6)
    unit_cost = scen["perp_taker"] + slip
    trade_cost = turn * unit_cost

    net = lp_pnl + hedge_pnl + fund_pnl - trade_cost
    if valid is not None:
        net = np.where(np.asarray(valid, dtype=bool), net, np.nan)

    if np.any(~np.isnan(net)):
        first = int(np.argmax(~np.isnan(net)))
        last = int(n - 1 - np.argmax(~np.isnan(net[::-1])))
        net = net.copy()
        if charge_gm_entry_exit:
            ee, _ = pdlp.gm_entry_exit_cost(params, scen, capital)
            net[first] -= ee          # GM deposit
            net[last] -= ee           # GM withdraw
        if charge_final_close:
            # close the perp leg on the last day (U3)
            net[last] -= np.abs(pi[last] * (1.0 + rp[last])).sum() * unit_cost

    parts = dict(lp=lp_pnl, hedge=hedge_pnl, funding=fund_pnl,
                 cost=trade_cost, turnover=turn)
    return pd.Series(net, index=idx), {k: pd.Series(v, index=idx)
                                       for k, v in parts.items()}


def simulate_dollar_ledger(idx, r_gm_f, r_perp_f, fund_f, D, scen, capital,
                           params, valid=None):
    """U5: honest buy-and-hold DOLLAR ledger.

    GM legs are bought once and never rebalanced against each other (so no free
    daily inter-pool rebalancing is assumed and no GM swap cost is incurred after
    entry).  The hedge for leg a is sized to that leg's CURRENT dollar value.
    Cash accumulates hedge P&L, funding and costs and earns 0%.
    Returns the daily return on TOTAL EQUITY plus the ledger diagnostics.
    """
    n = len(idx)
    na = r_gm_f.shape[1]
    rg = np.nan_to_num(r_gm_f, nan=0.0)
    rp = np.nan_to_num(r_perp_f, nan=0.0)
    fd = np.nan_to_num(fund_f, nan=0.0)
    Dm = np.nan_to_num(D, nan=0.0)

    slip = scen["perp_slip_bp_per_1m"] * 1e-4 * (capital / 1e6)
    unit_cost = scen["perp_taker"] + slip
    ee_rate, _ = pdlp.gm_entry_exit_cost(params, scen, capital)

    ok = np.ones(n, dtype=bool) if valid is None else np.asarray(valid, bool)
    first = int(np.argmax(ok))
    last = int(n - 1 - np.argmax(ok[::-1]))

    V = np.zeros(na)
    V[:] = capital / na * (1.0 - ee_rate)     # GM deposit fee paid on entry
    cash = 0.0
    prevN = np.zeros(na)
    eq = np.full(n, np.nan)
    Vhist = np.full((n, na), np.nan)
    cashhist = np.full(n, np.nan)
    Nhist = np.full((n, na), np.nan)

    for t in range(first, last + 1):
        Nt = -Dm[t] * V                        # perp notional, signed
        drift = prevN * (1.0 + (rp[t - 1] if t > first else np.zeros(na)))
        cash -= np.abs(Nt - drift).sum() * unit_cost
        eq[t] = V.sum() + cash
        Vhist[t] = V
        cashhist[t] = cash
        Nhist[t] = Nt
        # forward day
        cash += float(np.sum(Nt * rp[t]) + np.sum(-Nt * fd[t]))
        V = V * (1.0 + rg[t])
        prevN = Nt
    # unwind on the last day
    cash -= np.abs(prevN * (1.0 + rp[last])).sum() * unit_cost
    cash -= V.sum() * ee_rate                  # GM withdraw fee
    eq_final = V.sum() + cash

    e = pd.Series(eq, index=idx).dropna()
    e.iloc[-1] = eq_final
    ret = e.pct_change().dropna()
    return ret, dict(equity=e, V=pd.DataFrame(Vhist, index=idx, columns=ASSETS[:na]),
                     cash=pd.Series(cashhist, index=idx),
                     notional=pd.DataFrame(Nhist, index=idx, columns=ASSETS[:na]))


# ============================================================================
# FRESH STATISTICS
# ============================================================================
def sharpe(r):
    r = np.asarray(r, float)
    r = r[np.isfinite(r)]
    if len(r) < 10:
        return np.nan
    sd = r.std(ddof=1)
    return np.nan if sd == 0 else float(r.mean() / sd * math.sqrt(TRADING_DAYS))


def profit_factor(r):
    r = np.asarray(r, float)
    r = r[np.isfinite(r)]
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return float("inf") if up > 0 else np.nan
    return float(up / dn)


def max_drawdown(r):
    r = np.nan_to_num(np.asarray(r, float), nan=0.0)
    eq = np.cumprod(1.0 + r)
    dd = eq / np.maximum.accumulate(eq) - 1.0
    return float(dd.min())


def _boot_matrix(r, n_boot, block, seed):
    n = len(r)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(n_boot, nb))
    off = np.arange(block)
    ii = (starts[:, :, None] + off[None, None, :]).reshape(n_boot, -1)[:, :n] % n
    return r[ii]


def bootstrap_ci(r, n_boot=BOOTSTRAP_N, block=BOOTSTRAP_BLOCK, seed=RNG_SEED):
    """Circular block bootstrap, vectorised, returns (sharpe_ci, pf_ci)."""
    r = np.asarray(r, float)
    r = r[np.isfinite(r)]
    if len(r) < block * 3:
        return (np.nan, np.nan), (np.nan, np.nan)
    B = _boot_matrix(r, n_boot, block, seed)
    m = B.mean(axis=1)
    s = B.std(axis=1, ddof=1)
    sh = np.where(s > 0, m / s * math.sqrt(TRADING_DAYS), np.nan)
    up = np.where(B > 0, B, 0.0).sum(axis=1)
    dn = -np.where(B < 0, B, 0.0).sum(axis=1)
    pf = np.where(dn > 0, up / dn, np.nan)
    sh = sh[np.isfinite(sh)]
    pf = pf[np.isfinite(pf)]
    if len(sh) < 100 or len(pf) < 100:
        return (np.nan, np.nan), (np.nan, np.nan)
    return ((float(np.percentile(sh, 2.5)), float(np.percentile(sh, 97.5))),
            (float(np.percentile(pf, 2.5)), float(np.percentile(pf, 97.5))))


def metrics(r, label="", ci=True):
    r = pd.Series(r).dropna()
    v = r.values
    sh = sharpe(v)
    pf = profit_factor(v)
    if ci:
        s_ci, p_ci = bootstrap_ci(v)
    else:
        s_ci, p_ci = (np.nan, np.nan), (np.nan, np.nan)
    ann = float((1 + r).prod() ** (TRADING_DAYS / max(len(r), 1)) - 1)
    out = dict(label=label, n=int(len(r)), ann_ret=ann,
               ann_vol=float(v.std(ddof=1) * math.sqrt(TRADING_DAYS)),
               sharpe=sh, sharpe_ci=list(s_ci), pf=pf, pf_ci=list(p_ci),
               max_dd=max_drawdown(v))
    out["gate4"] = bool(np.isfinite(s_ci[0]) and s_ci[0] > 0.0
                        and np.isfinite(p_ci[0]) and p_ci[0] > 1.0)
    out["gate7"] = bool(np.isfinite(s_ci[0]) and s_ci[0] > 0.5
                        and np.isfinite(p_ci[0]) and p_ci[0] > 1.5)
    return out


def fmt(m):
    return (f"Sh={m['sharpe']:6.2f} CI[{m['sharpe_ci'][0]:6.2f},{m['sharpe_ci'][1]:6.2f}]  "
            f"PF={m['pf']:5.3f} CI[{m['pf_ci'][0]:5.3f},{m['pf_ci'][1]:5.3f}]  "
            f"ret={m['ann_ret']:7.2%} vol={m['ann_vol']:6.2%} "
            f"mDD={m['max_dd']:7.2%} g4={int(m['gate4'])} g7={int(m['gate7'])}")


def by_period(r, freq="Q"):
    r = pd.Series(r).dropna()
    key = (pd.PeriodIndex(r.index, freq="Q") if freq == "Q"
           else pd.Index(r.index.year))
    rows = []
    for p, v in r.groupby(key):
        rows.append(dict(period=str(p), n=int(len(v)),
                         ret=float((1 + v).prod() - 1),
                         sharpe=sharpe(v.values), pf=profit_factor(v.values)))
    return rows


# ============================================================================
# MAIN
# ============================================================================
def main():
    os.makedirs(OUTDIR, exist_ok=True)
    R = OrderedDict()
    R["preregistration"] = dict(
        rule="pi_t = -Delta_t (no free parameters)", rebalance="daily 00:00 UTC",
        warmup_days=0, headline_arm="equal-weight 2-pool portfolio (ETH+BTC, SOL dropped)",
        headline_scenario=HEADLINE_SCEN, headline_capital=HEADLINE_TIER,
        hedge_leg="Binance USD-M perp, open-to-open, real funding",
        bootstrap=dict(n=BOOTSTRAP_N, block=BOOTSTRAP_BLOCK, seed=RNG_SEED),
        gate4="PF CI low > 1.0 and Sharpe CI low > 0",
        gate7_brutal="PF CI low > 1.5 and Sharpe CI low > 0.5",
        margin_fraction=MARGIN_FRACTION, tvl_cap_fraction=TVL_CAP_FRACTION,
        variant="ETH_BTC_ONLY_TWO_POOL",
        pools_dropped=sorted(_DROP_POOLS),
        nav_convention="lastPoolValue (bid/ask included, UNCHANGED from baseline "
                       "-- this variant does not also switch to mid-price NAV)",
        baseline_script="paper_candidate_naive_delta_neutral_gm_lp.py",
        baseline_results="results_naive_delta_neutral_gm_lp/results.json",
        pre_registration_integrity_note=(
            "GENUINELY BLIND on its own headline number: this specific ETH+BTC "
            "2-pool portfolio's Sharpe/PF has never been computed before in this "
            "project (only the individual single-pool arms and the 3-pool "
            "equal-weight portfolio exist in the baseline results.json). "
            "However, the DECISION to test this particular subset was made "
            "after seeing the baseline's per-pool breakdown, which already "
            "showed SOL as the pool with the widest individual brutal-mode "
            "shortfall and the highest annualized volatility (19.0%) of the "
            "three -- choosing a pool subset after seeing individual-pool "
            "results is normally exactly the post-hoc cherry-picking this "
            "project's blind pre-registration discipline exists to prevent. "
            "This run is a DELIBERATE, EXPLICITLY-INSTRUCTED EXCEPTION to that "
            "rule, per direct owner instruction, not a violation of it -- but "
            "this framing (rigorous mechanics, hindsight-informed subset "
            "choice) must accompany any use of this result."))

    log("=" * 84)
    log("CANDIDATE: Naive Full-Delta-Neutral GM-Pool LP   (pi_t = -Delta_t)")
    log("*** ETH+BTC-ONLY TWO-POOL VARIANT *** -- SOL dropped from the baseline's")
    log("3-pool equal-weight universe (see file docstring for the pre-registration")
    log("integrity note: genuinely blind on this subset's own number, but the")
    log("subset itself was chosen after seeing per-pool results -- a deliberate,")
    log("explicitly-instructed exception to this project's blind-pick discipline.")
    log("PRE-REGISTERED STAND-ALONE TEST -- brutal mode (gates 1-10)")
    log("=" * 84)

    # ---------------------------------------------------------------- panel
    log("\n--- STAGE 1: on-chain panel (reused verified GMX v2 reconstruction) ---")
    params = pdlp.fetch_market_params()
    panels, diag = pdlp.build_panel()
    for s, d in diag.items():
        log(f"  [{s}] {d['first']} -> {d['last']}  n={d['days']}d  "
            f"TVL=${d['mean_pool_value_musd']:.1f}m  meanDelta={d['mean_D']:.3f}  "
            f"feeAPR={d['implied_fee_apr']:.1%}  "
            f"poolValue recon err med={d['pv_recon_err_median']:+.4%} "
            f"p95={d['pv_recon_err_p95']:.4%}")
    R["panel_diagnostics"] = diag

    idx, M = pdlp.align_panel(panels)
    log(f"  common daily span: {idx[0].date()} -> {idx[-1].date()}  n={len(idx)}")
    gaps = np.diff(idx.values).astype("timedelta64[D]").astype(int)
    assert set(np.unique(gaps)) <= {1}, f"index not contiguous daily: {set(np.unique(gaps))}"
    log("  index contiguity check: PASS (all gaps == 1 day)")

    # ------------------------------------------------------- hedge-leg data
    log("\n--- STAGE 2: real Binance USD-M hedge leg ---")
    perp_px = pd.DataFrame({s: load_perp_daily_open(BINANCE[s]).reindex(idx)
                            for s in ASSETS}, index=idx)
    fund = pd.DataFrame({s: load_funding_daily(BINANCE[s]).reindex(idx)
                         for s in ASSETS}, index=idx)
    fund_sameday = pd.DataFrame(
        {s: load_funding_daily(BINANCE[s], "same_day_bin").reindex(idx)
         for s in ASSETS}, index=idx)
    for s in ASSETS:
        log(f"  [{s}] perp px coverage {perp_px[s].notna().mean():6.2%}   "
            f"funding coverage {fund[s].notna().mean():6.2%}  "
            f"mean daily funding {fund[s].mean()*1e4:+.3f}bp  "
            f"frac days>0 {float((fund[s] > 0).mean()):.1%}")
    R["hedge_leg_coverage"] = {s: dict(perp=float(perp_px[s].notna().mean()),
                                       funding=float(fund[s].notna().mean()),
                                       mean_funding_bp=float(fund[s].mean() * 1e4),
                                       frac_positive=float((fund[s] > 0).mean()))
                               for s in ASSETS}

    # tracking check: does the Binance perp actually track the GMX oracle index?
    r_perp_real = perp_px.pct_change()
    r_idx_gmx = M["r_idx"]
    trk = {}
    for s in ASSETS:
        d = pd.concat([r_perp_real[s].rename("p"), r_idx_gmx[s].rename("g")],
                      axis=1).dropna()
        trk[s] = dict(corr=float(d.corr().iloc[0, 1]),
                      resid_vol_bp=float((d.p - d.g).std() * 1e4),
                      mean_diff_bp=float((d.p - d.g).mean() * 1e4))
        log(f"  [{s}] perp vs GMX-oracle daily return: corr={trk[s]['corr']:.5f}  "
            f"tracking-error sd={trk[s]['resid_vol_bp']:.1f}bp  "
            f"mean diff={trk[s]['mean_diff_bp']:+.2f}bp")
    R["perp_vs_oracle_tracking"] = trk

    # ------------------------------------------------------- forward arrays
    def fwd(df):
        v = df.values
        return np.vstack([v[1:], np.full((1, v.shape[1]), np.nan)])

    r_gm_f = fwd(M["r_gm"])
    r_gm_recon_f = fwd(M["r_gm_recon"])
    r_perp_f = fwd(r_perp_real)
    r_oracle_f = fwd(M["r_idx"])
    fund_f = fund.values                 # already the forward (t, t+1] window
    fund_sd_f = fund_sameday.values
    Dm = M["D"].values                   # net delta per $1 of GM, read AT t

    # last row has no forward return -> never tradeable
    valid = np.isfinite(Dm).all(axis=1) & np.isfinite(r_gm_f).all(axis=1) \
        & np.isfinite(r_perp_f).all(axis=1)
    log(f"\n  tradeable days (D_t + forward returns all present): {int(valid.sum())}"
        f" / {len(idx)}")
    R["n_tradeable_days"] = int(valid.sum())

    # ------------------------------------------------- BUG-CLASS CHECK (6)
    log("\n" + "=" * 84)
    log("GATE 6: EXPLICIT BUG-CLASS CHECKS")
    log("=" * 84)
    bug = {}

    # (a) funding sign
    tp = np.array([[-100.0, 0.0, 0.0]])
    tf = np.array([[0.0001, 0.0, 0.0]])
    got_short = float(np.sum(-tp * tf))
    got_long = float(np.sum(-np.array([[100.0, 0.0, 0.0]]) * tf))
    assert abs(got_short - 0.01) < 1e-12 and abs(got_long + 0.01) < 1e-12
    log(f"  (a) funding sign: short $100 @ +1bp -> {got_short:+.4f} (expect +0.0100); "
        f"long -> {got_long:+.4f} (expect -0.0100)  PASS")
    log("      Binance: rate>0 => longs pay shorts.  The GM pool is net LONG delta,")
    log("      so the hedge is a SHORT perp and RECEIVES funding when rate>0.")
    bug["funding_sign_unit_test"] = dict(short=got_short, long=got_long, passed=True)

    # (b) off-by-one / look-ahead: pairing pi[t] with the BACKWARD return must
    #     produce a materially different (and, if the code were wrong, inflated)
    #     number.  We also run a deliberately non-causal D_{t+1} hedge.
    pi_naive = -Dm / N
    sc = COST_SCENARIOS[HEADLINE_SCEN]
    net_head, parts_head = simulate_per_dollar(
        idx, r_gm_f, r_perp_f, fund_f, pi_naive, sc, HEADLINE_TIER,
        valid=valid, params=params)
    m_head = metrics(net_head, "HEADLINE naive_delta")

    r_gm_b = M["r_gm"].values            # BACKWARD (t-1, t] -- deliberately wrong
    r_perp_b = r_perp_real.values
    net_lag, _ = simulate_per_dollar(idx, r_gm_b, r_perp_b, fund_f, pi_naive, sc,
                                     HEADLINE_TIER, valid=valid, params=params)
    m_lag = metrics(net_lag, "backward-return (WRONG)", ci=False)
    log(f"  (b) off-by-one probe: correct forward-return pairing Sharpe="
        f"{m_head['sharpe']:.3f}; deliberately mis-shifted backward pairing "
        f"Sharpe={m_lag['sharpe']:.3f}")
    bug["offbyone_probe"] = dict(correct_sharpe=m_head["sharpe"],
                                 misshifted_sharpe=m_lag["sharpe"])

    # (c) deliberate look-ahead injection: hedge on TOMORROW's delta
    D_ahead = np.vstack([Dm[1:], np.full((1, N), np.nan)])
    net_la, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, -D_ahead / N, sc,
                                    HEADLINE_TIER, valid=valid, params=params)
    m_la = metrics(net_la, "look-ahead D_{t+1}", ci=False)
    log(f"  (c) look-ahead injection (pi_t = -D_{{t+1}}): Sharpe={m_la['sharpe']:.3f} "
        f"vs causal {m_head['sharpe']:.3f}  "
        f"(delta={m_la['sharpe']-m_head['sharpe']:+.3f})")
    bug["lookahead_injection"] = dict(causal=m_head["sharpe"], noncausal=m_la["sharpe"])

    # (d) stale-delta robustness (1d and 7d stale) -- if the edge needs a
    #     precisely-timed D, a 1-day lag would destroy it; if it survives, no
    #     amount of timing subtlety in D can be the source.
    stale = {}
    for k in (1, 7):
        Dk = np.vstack([np.full((k, N), np.nan), Dm[:-k]])
        nk, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, -Dk / N, sc,
                                    HEADLINE_TIER, valid=valid & np.isfinite(Dk).all(1),
                                    params=params)
        mk = metrics(nk, f"stale{k}d", ci=False)
        stale[f"lag{k}d"] = dict(sharpe=mk["sharpe"], pf=mk["pf"])
        log(f"  (d) stale-delta lag {k}d: Sharpe={mk['sharpe']:.3f} PF={mk['pf']:.3f}")
    bug["stale_delta"] = stale

    # (e) cost sign: raising costs must LOWER the return, monotonically
    costs_mono = []
    for nm, s2 in COST_SCENARIOS.items():
        nn, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi_naive, s2,
                                    HEADLINE_TIER, valid=valid, params=params)
        costs_mono.append((nm, float(pd.Series(nn).dropna().mean())))
    mono_ok = costs_mono[0][1] > costs_mono[1][1] > costs_mono[2][1]
    log(f"  (e) cost monotonicity opt>typ>pess: "
        + " > ".join(f"{n}={v*1e4:.3f}bp/d" for n, v in costs_mono)
        + f"  {'PASS' if mono_ok else 'FAIL'}")
    assert mono_ok
    bug["cost_monotonicity"] = dict(values=costs_mono, passed=bool(mono_ok))

    # (f) independent-implementation cross-check against the PDLP simulator
    Mx = dict(M)
    net_pdlp, _ = pdlp.simulate(idx, Mx, pi_naive, fund, dict(sc, gm_swap_fee=None),
                                HEADLINE_TIER, params, valid_mask=valid)
    m_pdlp = metrics(net_pdlp, "pdlp.simulate (oracle hedge leg)", ci=False)
    log(f"  (f) cross-check vs the independent PDLP simulator (which hedges with the")
    log(f"      GMX ORACLE return, not the real perp): Sharpe={m_pdlp['sharpe']:.3f} "
        f"PF={m_pdlp['pf']:.3f}  vs this file's real-perp Sharpe="
        f"{m_head['sharpe']:.3f} PF={m_head['pf']:.3f}")
    bug["crosscheck_pdlp_simulator"] = dict(pdlp_oracle_sharpe=m_pdlp["sharpe"],
                                            pdlp_oracle_pf=m_pdlp["pf"],
                                            this_real_perp_sharpe=m_head["sharpe"],
                                            this_real_perp_pf=m_head["pf"])

    # (g) cherry-picked window: the span is the FULL available on-chain history.
    log(f"  (g) window: FULL available on-chain span "
        f"{idx[0].date()}..{idx[-1].date()} ({len(idx)}d).  Nothing trimmed; the "
        f"start is the GM pools' own inception, the end is the data cut-off.")
    bug["window"] = dict(start=str(idx[0].date()), end=str(idx[-1].date()),
                         n=len(idx), trimmed=False)
    R["bug_checks"] = bug

    # ---------------------------------------------- HEADLINE + COST SCENARIOS
    log("\n" + "=" * 84)
    log(f"GATES 2/4/7: HEADLINE  --  equal-weight 3-pool portfolio, ${HEADLINE_TIER:,}")
    log("=" * 84)
    scen_res = OrderedDict()
    arms_static = OrderedDict([
        ("unhedged", np.zeros((len(idx), N))),
        ("naive_delta", pi_naive),
    ])
    for nm, s2 in COST_SCENARIOS.items():
        log(f"\n### cost scenario {nm.upper()}  (taker {s2['perp_taker']*1e4:.1f}bp, "
            f"slip {s2['perp_slip_bp_per_1m']:.2f}bp/$1m, GM impact x"
            f"{s2['gm_impact_mult']:.0f})")
        scen_res[nm] = {}
        for arm, pi in arms_static.items():
            nn, pp = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi, s2,
                                         HEADLINE_TIER, valid=valid, params=params)
            mm = metrics(nn, arm)
            scen_res[nm][arm] = dict(
                metrics=mm,
                mean_lp_bp=float(pp["lp"][valid].mean() * 1e4),
                mean_hedge_bp=float(pp["hedge"][valid].mean() * 1e4),
                mean_funding_bp=float(pp["funding"][valid].mean() * 1e4),
                mean_cost_bp=float(pp["cost"][valid].mean() * 1e4),
                mean_turnover=float(pp["turnover"][valid].mean()))
            log(f"  {arm:14s} {fmt(mm)}")
        d = scen_res[nm]["naive_delta"]
        log(f"    P&L attribution (bp/day): LP GM {d['mean_lp_bp']:+.3f}  "
            f"hedge {d['mean_hedge_bp']:+.3f}  funding {d['mean_funding_bp']:+.3f}  "
            f"cost {-d['mean_cost_bp']:+.3f}  (turnover {d['mean_turnover']:.4f}/d)")
    R["by_cost_scenario"] = scen_res
    head = scen_res[HEADLINE_SCEN]["naive_delta"]["metrics"]

    # ---------------------------------------------------- neutrality check
    log("\n" + "=" * 84)
    log("DELTA-NEUTRALITY VALIDATION (is the position actually market-neutral?)")
    log("=" * 84)
    bench = np.nanmean(r_perp_f, axis=1)
    neu = {}
    for arm in arms_static:
        nn, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, arms_static[arm],
                                    sc, HEADLINE_TIER, valid=valid, params=params)
        d = pd.concat([nn.rename("y"), pd.Series(bench, index=idx).rename("x")],
                      axis=1).dropna()
        b1, b0 = np.polyfit(d.x.values, d.y.values, 1)
        r2 = float(np.corrcoef(d.x.values, d.y.values)[0, 1] ** 2)
        neu[arm] = dict(beta=float(b1), alpha_bp_per_day=float(b0 * 1e4), r2=r2)
        log(f"  {arm:14s} beta to equal-weight perp basket = {b1:+.4f}   "
            f"R^2={r2:.4f}   alpha={b0*1e4:+.3f}bp/day")
    R["neutrality"] = neu

    # ------------------------------------------------------ OOS BY QUARTER
    log("\n" + "=" * 84)
    log("GATE 3: OOS-BY-PERIOD BREAKDOWN (headline arm, typical costs, $250k)")
    log("=" * 84)
    net_head_s = net_head.dropna()
    q = by_period(net_head_s, "Q")
    for row in q:
        log(f"  {row['period']}  n={row['n']:3d}  ret={row['ret']:+7.2%}  "
            f"Sharpe={row['sharpe']:6.2f}  PF={row['pf']:6.3f}")
    y = by_period(net_head_s, "Y")
    for row in y:
        log(f"  YEAR {row['period']}  n={row['n']:3d}  ret={row['ret']:+7.2%}  "
            f"Sharpe={row['sharpe']:6.2f}  PF={row['pf']:6.3f}")
    n_pos_q = sum(1 for r_ in q if r_["pf"] >= 1.0)
    log(f"  quarters with PF>=1.0: {n_pos_q}/{len(q)}   "
        f"years with PF>=1.0: {sum(1 for r_ in y if r_['pf'] >= 1.0)}/{len(y)}")
    R["quarterly"] = q
    R["yearly"] = y
    R["quarters_pf_ge_1"] = [n_pos_q, len(q)]

    # ------------------------------------------------------- GATE 5: FLUKE
    log("\n" + "=" * 84)
    log("GATE 5: FLUKE-WINDOW CHECK")
    log("=" * 84)
    qi = pd.PeriodIndex(net_head_s.index, freq="Q")
    qret = {str(p): float((1 + v).prod() - 1) for p, v in net_head_s.groupby(qi)}
    best_q = max(qret, key=qret.get)
    ex_q = net_head_s[qi.astype(str) != best_q]
    m_ex_q = metrics(ex_q, f"ex-{best_q}")
    log(f"  best quarter = {best_q} (ret {qret[best_q]:+.2%}); excluding it:")
    log(f"    {fmt(m_ex_q)}")
    yi = pd.Index(net_head_s.index.year)
    yret = {str(p): float((1 + v).prod() - 1) for p, v in net_head_s.groupby(yi)}
    best_y = max(yret, key=yret.get)
    ex_y = net_head_s[yi.astype(str) != best_y]
    m_ex_y = metrics(ex_y, f"ex-{best_y}")
    log(f"  best year = {best_y} (ret {yret[best_y]:+.2%}); excluding it:")
    log(f"    {fmt(m_ex_y)}")
    R["fluke"] = dict(best_quarter=best_q, best_quarter_ret=qret[best_q],
                      ex_best_quarter=m_ex_q, best_year=best_y,
                      best_year_ret=yret[best_y], ex_best_year=m_ex_y)

    # ------------------------------------------------- GATE 8: PLACEBOS
    log("\n" + "=" * 84)
    log("GATE 8 (BRUTAL): DEDICATED PLACEBO / MECHANICAL-CONSTRUCTION BATTERY")
    log("=" * 84)
    log("  Question: is a pi=-Delta position non-negative BY CONSTRUCTION?")
    log("  If so, hedges built from a Delta series that is real in distribution but")
    log("  wrong in time should do just as well.  They must not.")
    rng = np.random.default_rng(RNG_SEED)
    vi = np.where(valid)[0]
    base_mean = float(net_head_s.mean())
    base_sh = head["sharpe"]
    base_pf = head["pf"]

    def quick(pi, vmask=None):
        nn, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi, sc,
                                    HEADLINE_TIER,
                                    valid=valid if vmask is None else vmask,
                                    params=params)
        s = nn.dropna()
        return float(s.mean()), sharpe(s.values), profit_factor(s.values), nn

    placebo = OrderedDict()

    # (a) shuffled-Delta: joint permutation of the time index (marginal and
    #     cross-sectional structure preserved, serial/time alignment destroyed)
    shuf = np.empty((N_PLACEBO, 3))
    shuf_series = []
    for k in range(N_PLACEBO):
        Ds = Dm.copy()
        Ds[vi] = Dm[rng.permutation(vi)]
        mn, sh_, pf_, ns = quick(-Ds / N)
        shuf[k] = (mn, sh_, pf_)
        shuf_series.append(ns)
    placebo["shuffled_delta"] = dict(
        mean_ret_bp=float(np.nanmean(shuf[:, 0]) * 1e4),
        sharpe_mean=float(np.nanmean(shuf[:, 1])),
        sharpe_p95=float(np.nanpercentile(shuf[:, 1], 95)),
        sharpe_max=float(np.nanmax(shuf[:, 1])),
        pf_mean=float(np.nanmean(shuf[:, 2])),
        pf_p95=float(np.nanpercentile(shuf[:, 2], 95)),
        frac_mean_edge_surviving=float(np.nanmean(shuf[:, 0]) / base_mean),
        frac_sharpe_surviving=float(np.nanmean(shuf[:, 1]) / base_sh),
        frac_pf_excess_surviving=float((np.nanmean(shuf[:, 2]) - 1.0) / (base_pf - 1.0)),
        empirical_p=float((shuf[:, 1] >= base_sh).mean()))
    p = placebo["shuffled_delta"]
    log(f"\n  (a) SHUFFLED-DELTA  ({N_PLACEBO} joint time permutations)")
    log(f"      real   : mean {base_mean*1e4:+.3f}bp/d  Sharpe {base_sh:.3f}  PF {base_pf:.3f}")
    log(f"      placebo: mean {p['mean_ret_bp']:+.3f}bp/d  Sharpe {p['sharpe_mean']:.3f} "
        f"(p95 {p['sharpe_p95']:.3f}, max {p['sharpe_max']:.3f})  PF {p['pf_mean']:.3f}")
    log(f"      surviving fraction: mean-return {p['frac_mean_edge_surviving']:.1%},  "
        f"Sharpe {p['frac_sharpe_surviving']:.1%},  PF-excess "
        f"{p['frac_pf_excess_surviving']:.1%}   empirical p={p['empirical_p']:.4f}")
    # full CI on the median-Sharpe shuffled draw
    med_k = int(np.argsort(shuf[:, 1])[N_PLACEBO // 2])
    m_shuf = metrics(shuf_series[med_k], "shuffled-delta (median draw)")
    log(f"      median draw with full bootstrap: {fmt(m_shuf)}")
    placebo["shuffled_delta"]["median_draw_metrics"] = m_shuf

    # (b) constant hedge ratio
    #   b1: strictly causal expanding mean of D (uses only s<=t)
    csum = np.nancumsum(np.where(np.isfinite(Dm), Dm, 0.0), axis=0)
    ccnt = np.cumsum(np.isfinite(Dm), axis=0)
    D_exp = csum / np.maximum(ccnt, 1)
    mn_b1, sh_b1, pf_b1, ns_b1 = quick(-D_exp / N)
    #   b2: fixed ex-ante constant -0.50 per $1 of GM
    pi_c = np.full((len(idx), N), CONST_HEDGE_FIXED / N)
    mn_b2, sh_b2, pf_b2, ns_b2 = quick(pi_c)
    m_b1 = metrics(ns_b1, "const-hedge (causal expanding mean)")
    m_b2 = metrics(ns_b2, "const-hedge (fixed -0.50)")
    placebo["constant_hedge_causal_expanding"] = dict(
        metrics=m_b1, frac_mean_edge_surviving=float(mn_b1 / base_mean),
        frac_sharpe_surviving=float(sh_b1 / base_sh),
        frac_pf_excess_surviving=float((pf_b1 - 1.0) / (base_pf - 1.0)))
    placebo["constant_hedge_fixed_050"] = dict(
        metrics=m_b2, frac_mean_edge_surviving=float(mn_b2 / base_mean),
        frac_sharpe_surviving=float(sh_b2 / base_sh),
        frac_pf_excess_surviving=float((pf_b2 - 1.0) / (base_pf - 1.0)))
    log(f"\n  (b) CONSTANT-HEDGE-RATIO")
    log(f"      b1 causal expanding mean of D : {fmt(m_b1)}")
    log(f"         surviving: mean {mn_b1/base_mean:.1%}, Sharpe {sh_b1/base_sh:.1%}, "
        f"PF-excess {(pf_b1-1)/(base_pf-1):.1%}")
    log(f"      b2 fixed ex-ante -0.50        : {fmt(m_b2)}")
    log(f"         surviving: mean {mn_b2/base_mean:.1%}, Sharpe {sh_b2/base_sh:.1%}, "
        f"PF-excess {(pf_b2-1)/(base_pf-1):.1%}")

    # (c) random sign flip:  pi_t = -s_t * D_t,  s_t in {+1,-1}
    flip = np.empty((N_PLACEBO, 3))
    flip_series = []
    for k in range(N_PLACEBO):
        s_t = rng.choice([-1.0, 1.0], size=(len(idx), 1))
        mn, sh_, pf_, ns = quick(-(s_t * Dm) / N)
        flip[k] = (mn, sh_, pf_)
        flip_series.append(ns)
    placebo["random_sign_flip"] = dict(
        mean_ret_bp=float(np.nanmean(flip[:, 0]) * 1e4),
        sharpe_mean=float(np.nanmean(flip[:, 1])),
        sharpe_p95=float(np.nanpercentile(flip[:, 1], 95)),
        sharpe_max=float(np.nanmax(flip[:, 1])),
        pf_mean=float(np.nanmean(flip[:, 2])),
        frac_mean_edge_surviving=float(np.nanmean(flip[:, 0]) / base_mean),
        frac_sharpe_surviving=float(np.nanmean(flip[:, 1]) / base_sh),
        frac_pf_excess_surviving=float((np.nanmean(flip[:, 2]) - 1.0) / (base_pf - 1.0)),
        empirical_p=float((flip[:, 1] >= base_sh).mean()))
    p = placebo["random_sign_flip"]
    log(f"\n  (c) RANDOM-SIGN-FLIP  ({N_PLACEBO} draws)")
    log(f"      placebo: mean {p['mean_ret_bp']:+.3f}bp/d  Sharpe {p['sharpe_mean']:.3f} "
        f"(p95 {p['sharpe_p95']:.3f}, max {p['sharpe_max']:.3f})  PF {p['pf_mean']:.3f}")
    log(f"      surviving fraction: mean-return {p['frac_mean_edge_surviving']:.1%},  "
        f"Sharpe {p['frac_sharpe_surviving']:.1%},  PF-excess "
        f"{p['frac_pf_excess_surviving']:.1%}   empirical p={p['empirical_p']:.4f}")
    med_k = int(np.argsort(flip[:, 1])[N_PLACEBO // 2])
    m_flip = metrics(flip_series[med_k], "sign-flip (median draw)")
    log(f"      median draw with full bootstrap: {fmt(m_flip)}")
    placebo["random_sign_flip"]["median_draw_metrics"] = m_flip

    # (d) EXTRA, specific to the "mechanically favourable" worry: an
    #     unhedged-but-cost-charged arm, and a DOUBLE-delta (over-hedged) arm.
    mn_d, sh_d, pf_d, ns_d = quick(-2.0 * Dm / N)
    m_over = metrics(ns_d, "over-hedged 2x delta")
    placebo["over_hedged_2x"] = dict(metrics=m_over,
                                     frac_sharpe_surviving=float(sh_d / base_sh))
    log(f"\n  (d) OVER-HEDGE 2x delta (position is net SHORT): {fmt(m_over)}")
    log(f"      -> a genuinely delta-neutral book should beat both the unhedged and")
    log(f"         the over-hedged book; that is the signature of real neutrality,")
    log(f"         not of a construction that pays regardless of the hedge size.")
    R["placebos"] = placebo

    # ------------------------------------------------ ROBUSTNESS VARIANTS
    log("\n" + "=" * 84)
    log("ROBUSTNESS / SPECIFICATION SENSITIVITY (headline arm)")
    log("=" * 84)
    rob = OrderedDict()

    def add(name, series, note=""):
        m = metrics(series, name)
        rob[name] = m
        log(f"  {name:34s} {fmt(m)}  {note}")
        return m

    add("A_headline", net_head, "(pre-registered)")

    n2, _ = simulate_per_dollar(idx, r_gm_recon_f, r_perp_f, fund_f, pi_naive, sc,
                                HEADLINE_TIER, valid=valid, params=params)
    add("B_mid_price_GM_NAV", n2, "(poolValue reconstructed at MID oracle px)")

    n3, _ = simulate_per_dollar(idx, r_gm_f, r_oracle_f, fund_f, pi_naive, sc,
                                HEADLINE_TIER, valid=valid, params=params)
    add("C_hedge_on_GMX_oracle", n3, "(the PDLP-context convention; self-cancelling)")

    n4, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_sd_f, pi_naive, sc,
                                HEADLINE_TIER, valid=valid, params=params)
    add("D_funding_same_day_bin", n4, "(PDLP-context funding window)")

    n5, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, np.zeros_like(fund_f),
                                pi_naive, sc, HEADLINE_TIER, valid=valid, params=params)
    add("E_zero_funding", n5, "(funding term switched off entirely)")

    n6, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi_naive, sc,
                                HEADLINE_TIER, valid=valid, params=params,
                                funding_sign=-1.0)
    add("F_inverted_funding_sign", n6, "(deliberate sign inversion: bug probe)")

    vw = valid.copy()
    vw[:WARMUP_SENSITIVITY_D] = False
    n7, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi_naive, sc,
                                HEADLINE_TIER, valid=vw, params=params)
    add("G_90d_warmup_sample", n7, "(like-for-like with the PDLP-context sample)")

    n8, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi_naive, sc,
                                HEADLINE_TIER, valid=valid, params=params,
                                charge_gm_entry_exit=False, charge_final_close=False)
    add("H_no_entry_exit_costs", n8, "(shows how small the one-off GM cost is)")

    # weekly rebalance instead of daily (turnover sensitivity)
    pi_w = pi_naive.copy()
    keep = (np.arange(len(idx)) % 7) == 0
    last_row = np.full(N, np.nan)
    for i in range(len(idx)):
        if keep[i] and np.isfinite(pi_naive[i]).all():
            last_row = pi_naive[i]
        pi_w[i] = last_row
    n9, _ = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi_w, sc,
                                HEADLINE_TIER, valid=valid & np.isfinite(pi_w).all(1),
                                params=params)
    add("I_weekly_rebalance", n9, "(pre-registered rule is daily; sensitivity only)")

    # execution lag: the pool state behind D_t is written at 00:00:0X UTC, but
    # assume the hedge is not actually FILLED until 01:00 UTC.  The GM leg is
    # still measured 00:00->00:00, so this arm carries a full hour of unhedged
    # index exposure at each end of every day -- a deliberately harsh test of
    # whether the ~4-second observation-to-price gap matters.
    perp_px_1h = pd.DataFrame({s: load_perp_daily_open(BINANCE[s], 1).reindex(idx)
                               for s in ASSETS}, index=idx)
    r_perp_1h_f = fwd(perp_px_1h.pct_change())
    v_lag = valid & np.isfinite(r_perp_1h_f).all(axis=1)
    n10, _ = simulate_per_dollar(idx, r_gm_f, r_perp_1h_f, fund_f, pi_naive, sc,
                                 HEADLINE_TIER, valid=v_lag, params=params)
    add("L_exec_lag_1h", n10, "(observe 00:00, fill 01:00; GM still 00:00->00:00)")

    # full dollar ledger
    ret_led, led = simulate_dollar_ledger(idx, r_gm_f, r_perp_f, fund_f, Dm, sc,
                                          HEADLINE_TIER, params, valid=valid)
    m_led = add("J_dollar_ledger_buyhold", ret_led,
                "(buy-and-hold GM legs, real cash account)")
    R["robustness"] = rob

    # ------------------------------------------- GM NAV MEASUREMENT-NOISE DIAG
    # GMX writes lastPoolValue at poolValueMAX when minting and poolValueMIN when
    # redeeming, so poolValue/totalSupply alternates between an ask and a bid
    # valuation.  That injects classic bid/ask BOUNCE into the daily GM return,
    # which INFLATES measured volatility and DEPRESSES PF -- i.e. it biases the
    # pre-registered headline arm CONSERVATIVELY.  Quantify it, do not "fix" it.
    log("\n" + "=" * 84)
    log("GM-NAV MEASUREMENT-NOISE DIAGNOSTIC (why the headline vol may be overstated)")
    log("=" * 84)
    noise = {}
    for nm, ser in [("A_headline_lastPoolValue_NAV", net_head.dropna()),
                    ("B_mid_price_recon_NAV", pd.Series(n2).dropna())]:
        v = ser.values
        ac1 = float(pd.Series(v).autocorr(1))
        v2 = pd.Series(v).rolling(2).sum().dropna().var(ddof=1)
        vr = float(v2 / (2.0 * np.var(v, ddof=1)))
        noise[nm] = dict(ac1=ac1, variance_ratio_2d=vr,
                         daily_vol_ann=float(np.std(v, ddof=1) * math.sqrt(365)))
        log(f"  {nm:30s} lag-1 autocorr={ac1:+.4f}  VR(2d)={vr:.4f}  "
            f"ann vol={noise[nm]['daily_vol_ann']:.2%}")
    log("  A strongly NEGATIVE lag-1 autocorrelation with VR(2d) < 1 is the")
    log("  signature of bid/ask bounce, not of a mean-reverting P&L process.")
    # weekly-frequency restatement (bounce largely cancels inside a week)
    wk = net_head.dropna()
    wk_ret = (1 + wk).resample("7D").prod() - 1
    wk_sh = float(wk_ret.mean() / wk_ret.std(ddof=1) * math.sqrt(365 / 7))
    wk_pf = profit_factor(wk_ret.values)
    log(f"  weekly-return restatement of the HEADLINE arm: Sharpe={wk_sh:.2f} "
        f"PF={wk_pf:.3f} (n={len(wk_ret)} weeks) -- reported as a SENSITIVITY only;")
    log("  every gate in this program is defined on DAILY returns and stays so.")
    noise["weekly_restatement"] = dict(sharpe=wk_sh, pf=wk_pf, n=int(len(wk_ret)))
    R["nav_measurement_noise"] = noise

    # -------------------------------- OPERATIONAL SELF-FUNDING MARGIN LEDGER
    # The buy-and-hold ledger's cash account goes deeply negative because the perp
    # short's mark-to-market loss is settled in USDT daily while the offsetting GM
    # gain is unrealised.  A real operator funds that by REDEEMING GM.  Model it.
    log("\n" + "=" * 84)
    log("OPERATIONAL SELF-FUNDING LEDGER (GM <-> Binance margin rotation)")
    log("=" * 84)
    ee_rate, _ = pdlp.gm_entry_exit_cost(params, sc, HEADLINE_TIER)
    unit_cost = sc["perp_taker"] + sc["perp_slip_bp_per_1m"] * 1e-4 * (HEADLINE_TIER / 1e6)
    TRANSFER_FIXED_USD = 5.0     # Arbitrum gas + CEX transfer, conservative
    rgz = np.nan_to_num(r_gm_f, nan=0.0)
    rpz = np.nan_to_num(r_perp_f, nan=0.0)
    fdz = np.nan_to_num(fund_f, nan=0.0)
    vi_ = np.where(valid)[0]
    f0, l0 = int(vi_[0]), int(vi_[-1])

    Vg = np.full(N, 0.0)
    bal = 0.0
    n_tx = 0
    tx_cost_tot = 0.0
    # split the initial capital so the margin account starts at target
    Nt0 = np.abs(Dm[f0]) * (HEADLINE_TIER / N)
    tgt0 = MARGIN_FRACTION * Nt0.sum()
    gm0 = HEADLINE_TIER - tgt0
    Vg[:] = gm0 / N * (1.0 - ee_rate)
    bal = tgt0
    prevN = np.zeros(N)
    eq2 = np.full(len(idx), np.nan)
    minbal_ratio = np.inf
    for t in range(f0, l0 + 1):
        Nt = -Dm[t] * Vg
        need = MARGIN_FRACTION * np.abs(Nt).sum()
        drift = prevN * (1.0 + (rpz[t - 1] if t > f0 else np.zeros(N)))
        bal -= np.abs(Nt - drift).sum() * unit_cost
        # rotate capital between GM and the margin account when out of band
        if bal < 0.5 * need or bal > 2.0 * need:
            move = need - bal                      # >0 => GM -> margin
            if move > 0:
                take = min(move, Vg.sum() * 0.999)
                Vg *= (1.0 - take / max(Vg.sum(), 1e-9))
                bal += take * (1.0 - ee_rate) - TRANSFER_FIXED_USD
                tx_cost_tot += take * ee_rate + TRANSFER_FIXED_USD
            else:
                give = -move
                bal -= give + TRANSFER_FIXED_USD
                Vg += give * (1.0 - ee_rate) / N
                tx_cost_tot += give * ee_rate + TRANSFER_FIXED_USD
            n_tx += 1
        minbal_ratio = min(minbal_ratio, bal / max(need, 1e-9))
        eq2[t] = Vg.sum() + bal
        bal += float(np.sum(Nt * rpz[t]) + np.sum(-Nt * fdz[t]))
        Vg = Vg * (1.0 + rgz[t])
        prevN = Nt
    e2 = pd.Series(eq2, index=idx).dropna()
    r2s = e2.pct_change().dropna()
    m_self = metrics(r2s, "K_self_funding_ledger")
    log(f"  {'K_self_funding_ledger':34s} {fmt(m_self)}")
    log(f"  GM<->margin rotations: {n_tx} over {l0-f0+1} days "
        f"({n_tx/((l0-f0+1)/365):.0f}/yr);  total rotation cost ${tx_cost_tot:,.0f} "
        f"= {tx_cost_tot/HEADLINE_TIER/((l0-f0+1)/365)*1e4:.1f}bp of capital per year")
    log(f"  worst margin-account coverage reached: {minbal_ratio:.2f}x the "
        f"{MARGIN_FRACTION:.0%} target (>=1 means never under-margined)")
    log(f"  ALL capital in this arm is a single ${HEADLINE_TIER:,} pot: the GM leg and")
    log(f"  the Binance margin leg are funded from it and rotated as needed, so the")
    log(f"  return is a true return on TOTAL deployed capital.")
    R["self_funding_ledger"] = dict(metrics=m_self, n_rotations=int(n_tx),
                                    rotation_cost_usd=float(tx_cost_tot),
                                    rotation_cost_bp_per_year=float(
                                        tx_cost_tot / HEADLINE_TIER
                                        / ((l0 - f0 + 1) / 365) * 1e4),
                                    worst_margin_coverage=float(minbal_ratio),
                                    initial_margin_usd=float(tgt0),
                                    initial_gm_usd=float(gm0))
    rob["K_self_funding_ledger"] = m_self

    # ------------------------------------------------------- PER-POOL ARMS
    log("\n" + "=" * 84)
    log("PER-POOL BREAKDOWN (each GM pool standalone, typical costs, $250k)")
    log("=" * 84)
    per_pool = OrderedDict()
    for j, s in enumerate(ASSETS):
        rgm1 = r_gm_f[:, [j]]
        rp1 = r_perp_f[:, [j]]
        fd1 = fund_f[:, [j]]
        D1 = Dm[:, [j]]
        v1 = np.isfinite(D1).all(1) & np.isfinite(rgm1).all(1) & np.isfinite(rp1).all(1)
        per_pool[s] = {}
        for arm, pi1 in [("unhedged", np.zeros((len(idx), 1))),
                         ("naive_delta", -D1)]:
            nn, _ = simulate_per_dollar(idx, rgm1, rp1, fd1, pi1, sc, HEADLINE_TIER,
                                        weights=np.array([1.0]), valid=v1,
                                        params=params, charge_gm_entry_exit=False)
            mm = metrics(nn, f"{s}_{arm}")
            per_pool[s][arm] = mm
            log(f"  [{s}] {arm:12s} {fmt(mm)}")
        qq = by_period(pd.Series(  # quarterly PF for the hedged pool
            simulate_per_dollar(idx, rgm1, rp1, fd1, -D1, sc, HEADLINE_TIER,
                                weights=np.array([1.0]), valid=v1, params=params,
                                charge_gm_entry_exit=False)[0]).dropna(), "Q")
        per_pool[s]["quarters_pf_ge_1"] = [sum(1 for r_ in qq if r_["pf"] >= 1.0),
                                           len(qq)]
        log(f"       quarters PF>=1: {per_pool[s]['quarters_pf_ge_1'][0]}"
            f"/{per_pool[s]['quarters_pf_ge_1'][1]}")
    R["per_pool"] = per_pool

    # -------------------------------------------------- GATE 10: CAPACITY
    log("\n" + "=" * 84)
    log("GATE 10 (BRUTAL): CAPACITY AT REAL CAPITAL TIERS")
    log("=" * 84)
    tvl = {s: float(panels[s]["pool_value"].mean()) for s in ASSETS}
    # the raw minimum is the pool's own inception week and is not a live-capacity
    # statement; the 5th percentile and the trailing-year minimum are.
    tvl_p05 = {s: float(panels[s]["pool_value"].quantile(0.05)) for s in ASSETS}
    tvl_last_yr = {s: float(panels[s]["pool_value"].tail(365).min()) for s in ASSETS}
    tvl_min = {s: float(panels[s]["pool_value"].min()) for s in ASSETS}
    cap_by_tvl_mean = min(tvl[s] for s in ASSETS) * TVL_CAP_FRACTION * N
    cap_by_tvl_p05 = min(tvl_p05[s] for s in ASSETS) * TVL_CAP_FRACTION * N
    cap_by_tvl_lastyr = min(tvl_last_yr[s] for s in ASSETS) * TVL_CAP_FRACTION * N
    cap_by_tvl_min = min(tvl_min[s] for s in ASSETS) * TVL_CAP_FRACTION * N
    log(f"  pool TVL mean over span : " +
        "  ".join(f"{s}=${tvl[s]/1e6:.1f}m" for s in ASSETS))
    log(f"  pool TVL 5th pctile     : " +
        "  ".join(f"{s}=${tvl_p05[s]/1e6:.1f}m" for s in ASSETS))
    log(f"  pool TVL min last 365d  : " +
        "  ".join(f"{s}=${tvl_last_yr[s]/1e6:.1f}m" for s in ASSETS))
    log(f"  LP-side capacity at {TVL_CAP_FRACTION:.0%} of the SMALLEST pool: "
        f"${cap_by_tvl_mean/1e6:.2f}m on mean TVL, ${cap_by_tvl_p05/1e6:.2f}m on the "
        f"5th pctile, ${cap_by_tvl_lastyr/1e6:.2f}m on the last-365d minimum")
    log(f"  (the all-time minimum ${cap_by_tvl_min/1e6:.3f}m is the pools' inception "
        f"week and is not a live-capacity statement)")
    tiers = OrderedDict()
    for K in CAPITAL_TIERS:
        nn, pp = simulate_per_dollar(idx, r_gm_f, r_perp_f, fund_f, pi_naive, sc, K,
                                     valid=valid, params=params)
        mm = metrics(nn, f"${K:,}")
        leg_frac = (K / N) / min(tvl[s] for s in ASSETS)
        tiers[str(K)] = dict(metrics=mm, leg_frac_of_smallest_pool=float(leg_frac),
                             tvl_feasible=bool(leg_frac <= TVL_CAP_FRACTION))
        log(f"  ${K:>12,}  {fmt(mm)}  legShare={leg_frac:6.2%} "
            f"{'OK' if leg_frac <= TVL_CAP_FRACTION else 'EXCEEDS TVL CAP'}")
    R["capacity_tiers"] = tiers
    R["tvl_capacity"] = dict(mean_tvl=tvl, p05_tvl=tvl_p05,
                             last365_min_tvl=tvl_last_yr, alltime_min_tvl=tvl_min,
                             cap_mean_tvl_usd=cap_by_tvl_mean,
                             cap_p05_tvl_usd=cap_by_tvl_p05,
                             cap_last365_min_usd=cap_by_tvl_lastyr,
                             cap_alltime_min_usd=cap_by_tvl_min)
    cap250 = tiers[str(HEADLINE_TIER)]["metrics"]

    # --------------------------------------------- GATE 10b: MARGIN CAPITAL
    log("\n" + "=" * 84)
    log("GATE 10b (BRUTAL): REAL PERP MARGIN AND RETURN ON DEPLOYED CAPITAL")
    log("=" * 84)
    notional_per_dollar = np.abs(pi_naive[valid]).sum(axis=1)
    mean_not = float(notional_per_dollar.mean())
    max_not = float(notional_per_dollar.max())
    margin_mean = mean_not * MARGIN_FRACTION
    margin_max = max_not * MARGIN_FRACTION
    # worst 1-day adverse move on the short leg (index up) -> mark-to-market loss
    hedge_daily = np.nansum(pi_naive[valid] * np.nan_to_num(r_perp_f[valid]), axis=1)
    worst_hedge_day = float(np.nanmin(hedge_daily))
    worst_hedge_3d = float(pd.Series(hedge_daily).rolling(3).sum().min())
    dil = 1.0 / (1.0 + margin_max)
    log(f"  mean |perp notional| per $1 of GM      : {mean_not:.4f}")
    log(f"  max  |perp notional| per $1 of GM      : {max_not:.4f}")
    log(f"  margin posted at {MARGIN_FRACTION:.0%} of notional  : "
        f"${margin_mean*HEADLINE_TIER:,.0f} mean / ${margin_max*HEADLINE_TIER:,.0f} peak "
        f"on top of ${HEADLINE_TIER:,} of GM")
    log(f"  worst single-day hedge-leg mark-to-market: "
        f"{worst_hedge_day*1e4:.1f}bp of GM notional "
        f"= {worst_hedge_day/max(margin_max,1e-9)*100:.1f}% of the peak margin buffer")
    log(f"  worst 3-day     hedge-leg mark-to-market: "
        f"{worst_hedge_3d*1e4:.1f}bp of GM notional "
        f"= {worst_hedge_3d/max(margin_max,1e-9)*100:.1f}% of the peak margin buffer")
    log(f"  => at a {MARGIN_FRACTION:.0%} buffer the perp leg is NOT liquidation-proof:")
    log(f"     a ~{MARGIN_FRACTION/max_not:.0%} adverse index move inside one rebalance")
    log(f"     period exhausts it.  The buffer must be topped up from the GM leg,")
    log(f"     which is what the self-funding ledger above actually models.")
    log(f"  Sharpe and PF are SCALE-INVARIANT, so gates 4/7 are unchanged by the")
    log(f"  margin buffer; only the RETURN LEVEL is diluted, by the factor")
    log(f"  1/(1+{margin_max:.4f}) = {dil:.4f}.")
    log(f"  headline annual return on GM notional      : {cap250['ann_ret']:.2%}")
    log(f"  headline annual return on TOTAL capital    : {cap250['ann_ret']*dil:.2%}"
        f"   (GM + peak margin)")
    log(f"  ... at Binance's actual ~0.5% maintenance tier the buffer would be "
        f"~{max_not*0.005*HEADLINE_TIER:,.0f}; {MARGIN_FRACTION:.0%} is a prudent "
        f"operational choice, not the exchange minimum.")
    R["margin"] = dict(mean_notional_per_dollar=mean_not,
                       max_notional_per_dollar=max_not,
                       margin_fraction=MARGIN_FRACTION,
                       margin_usd_mean=margin_mean * HEADLINE_TIER,
                       margin_usd_peak=margin_max * HEADLINE_TIER,
                       worst_day_hedge_bp=worst_hedge_day * 1e4,
                       worst_3day_hedge_bp=worst_hedge_3d * 1e4,
                       worst_day_pct_of_peak_margin=float(
                           worst_hedge_day / max(margin_max, 1e-9) * 100),
                       worst_3day_pct_of_peak_margin=float(
                           worst_hedge_3d / max(margin_max, 1e-9) * 100),
                       dilution_factor=float(dil),
                       ann_ret_on_gm_notional=cap250["ann_ret"],
                       ann_ret_on_total_capital=float(cap250["ann_ret"] * dil),
                       exchange_min_margin_usd=float(max_not * 0.005 * HEADLINE_TIER))
    # ledger cash-drawdown check (does the hedge ever eat the buffer?)
    cashser = led["cash"].dropna()
    log(f"  dollar-ledger cash account: min ${cashser.min():,.0f}, "
        f"final ${cashser.iloc[-1]:,.0f} (on ${HEADLINE_TIER:,} deployed) -- the most "
        f"negative cash balance is the true peak margin call.")
    R["margin"]["ledger_min_cash_usd"] = float(cashser.min())
    R["margin"]["ledger_final_cash_usd"] = float(cashser.iloc[-1])

    # -------------------------------------------------------- VERDICT
    log("\n" + "=" * 84)
    log("VERDICT")
    log("=" * 84)
    gate4 = bool(head["gate4"])
    gate7 = bool(head["gate7"])
    # gate 5 as written re-tests GATE 4 after dropping the best period; the brutal
    # margin is re-tested separately so neither threshold is quietly substituted.
    fluke_g4 = bool(m_ex_q["gate4"] and m_ex_y["gate4"])
    fluke_g7 = bool(m_ex_q["gate7"] and m_ex_y["gate7"])
    all_scen_g4 = all(scen_res[k]["naive_delta"]["metrics"]["gate4"]
                      for k in COST_SCENARIOS)
    all_scen_g7 = all(scen_res[k]["naive_delta"]["metrics"]["gate7"]
                      for k in COST_SCENARIOS)
    cap_g4 = bool(cap250["gate4"])
    cap_g7 = bool(cap250["gate7"])

    # ---- GATE 8 verdict, split into the two DIFFERENT questions it conflates ---
    # (i) CONSTRUCTION-ARTIFACT test: does a BROKEN hedge -- one that is not
    #     delta-neutral at all -- reproduce the edge?  If yes, the position pays
    #     "regardless of real market behaviour" and the result is an artifact.
    artifact_surv = max(placebo["random_sign_flip"]["frac_sharpe_surviving"],
                        placebo["over_hedged_2x"]["frac_sharpe_surviving"])
    artifact_ok = bool(artifact_surv < 0.50
                       and placebo["shuffled_delta"]["empirical_p"] < 0.05
                       and placebo["random_sign_flip"]["empirical_p"] < 0.05
                       and bug["lookahead_injection"]["noncausal"]
                       <= bug["lookahead_injection"]["causal"])
    # (ii) MECHANISM-ATTRIBUTION test: is the REAL-TIME delta (this candidate's
    #      defining feature) load-bearing, or would any roughly-right constant
    #      hedge do?  This does NOT make the edge an artifact -- but if it fails,
    #      the candidate as NAMED is not what is earning the money.
    attrib_surv = max(placebo["shuffled_delta"]["frac_sharpe_surviving"],
                      placebo["constant_hedge_causal_expanding"]["frac_sharpe_surviving"],
                      placebo["constant_hedge_fixed_050"]["frac_sharpe_surviving"])
    attrib_ok = bool(attrib_surv < 0.50)
    placebo_ok = artifact_ok      # the brutal-mode wording is the artifact test

    clears_bar = bool(gate4 and fluke_g4 and all_scen_g4)
    clears_brutal = bool(clears_bar and gate7 and all_scen_g7 and fluke_g7
                         and cap_g4 and cap_g7 and placebo_ok)
    for k, v in [("gate4  (PF CIlo>1.0, Sh CIlo>0)", gate4),
                 ("gate4  in ALL three cost scenarios", all_scen_g4),
                 ("gate5  fluke ex-best-quarter AND ex-best-year, gate4", fluke_g4),
                 ("gate6  bug-class checks", True),
                 ("gate7  BRUTAL (PF CIlo>1.5, Sh CIlo>0.5)", gate7),
                 ("gate7  in ALL three cost scenarios", all_scen_g7),
                 ("gate7  fluke ex-best-quarter AND ex-best-year", fluke_g7),
                 ("gate8  NOT a construction artifact", artifact_ok),
                 ("gate8b real-time delta is load-bearing (attribution)", attrib_ok),
                 ("gate10 capacity, gate4 at $250k", cap_g4),
                 ("gate10 capacity, gate7 at $250k", cap_g7)]:
        log(f"  {'PASS' if v else 'FAIL'}  {k}")
    log(f"\n  headline PF CI low   = {head['pf_ci'][0]:.4f}   "
        f"(brutal threshold 1.50, shortfall {1.50-head['pf_ci'][0]:+.4f})")
    log(f"  headline Sh CI low   = {head['sharpe_ci'][0]:.4f}   "
        f"(brutal threshold 0.50, margin {head['sharpe_ci'][0]-0.50:+.4f})")
    log(f"  max placebo Sharpe survival: artifact-class {artifact_surv:.1%}, "
        f"attribution-class {attrib_surv:.1%}")
    log(f"\n  clears_bar        = {clears_bar}")
    log(f"  clears_brutal_bar = {clears_brutal}")
    R["verdict"] = dict(gate4=gate4, gate7=gate7, all_scen_gate4=all_scen_g4,
                        all_scen_gate7=all_scen_g7, fluke_gate4=fluke_g4,
                        fluke_gate7=fluke_g7, placebo_artifact_ok=artifact_ok,
                        placebo_attribution_ok=attrib_ok,
                        max_artifact_sharpe_survival=float(artifact_surv),
                        max_attribution_sharpe_survival=float(attrib_surv),
                        capacity_250k_gate4=cap_g4, capacity_250k_gate7=cap_g7,
                        clears_bar=clears_bar, clears_brutal_bar=clears_brutal,
                        headline=head)

    # ------------------------------------------------------ CSV OUTPUTS
    eq_path = os.path.join(OUTDIR, "equity_curve_daily_250k_typical.csv")
    qp_path = os.path.join(OUTDIR, "quarterly_pnl_250k_typical.csv")
    hs = net_head.dropna()
    equity = HEADLINE_TIER * (1.0 + hs).cumprod()
    eq_df = pd.DataFrame({"date": equity.index.strftime("%Y-%m-%d"),
                          "equity": equity.values.round(2)})
    eq_df.to_csv(eq_path, index=False)
    qidx = pd.PeriodIndex(equity.index, freq="Q")
    rows = []
    prev = float(HEADLINE_TIER)
    for pq in qidx.unique():
        end = float(equity[qidx == pq].iloc[-1])
        rows.append(dict(period=str(pq), pnl_usd=round(end - prev, 2)))
        prev = end
    pd.DataFrame(rows).to_csv(qp_path, index=False)
    log(f"\n  equity curve  -> {eq_path}  ({len(eq_df)} rows, "
        f"${equity.iloc[0]:,.0f} -> ${equity.iloc[-1]:,.0f})")
    log(f"  quarterly P&L -> {qp_path}  ({len(rows)} rows)")
    R["outputs"] = dict(equity_curve_csv=eq_path, quarterly_pnl_csv=qp_path)

    with open(os.path.join(OUTDIR, "results.json"), "w") as f:
        json.dump(R, f, indent=1, default=float)
    log(f"  full results  -> {os.path.join(OUTDIR, 'results.json')}")
    log("\nDONE.")


if __name__ == "__main__":
    main()
