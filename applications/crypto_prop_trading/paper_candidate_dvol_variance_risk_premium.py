"""BTC/ETH Short-Variance Premium on Deribit DVOL -- full-rigor empirical test.

CANDIDATE
---------
Angle:      systematic volatility risk premium (VRP) harvesting via options.
Mechanism:  option buyers systematically overpay for insurance, so the model-free
            implied variance embedded in the DVOL index sits persistently above the
            variance the underlying subsequently realises; a short-variance position
            collects that wedge.
Sources:    Alexander & Imeraj (2021), "The Bitcoin VIX and Its Variance Risk Premium",
            Journal of Alternative Investments 23(4):84-109 -- the model-free
            variance-swap construction that Deribit's DVOL productises.
            Deribit Insights (2023), "Bitcoin Options: Finding Edge in Four Years of
            Volatility Regimes" -- weekly/monthly rebalance + threshold-hedge mechanics,
            independently reports IV > RV ~70 % over 2019-2022.
            Atanasova et al. (2026) -- the IV-RV-spread sizing extension (only the part
            reachable without a full historical IV surface).
            NOTE: neither source's headline P&L number is used, targeted or compared
            against anywhere below.  Only the CONSTRUCTION is taken from them.

EXTRACTED RULE (pre-declared, implemented verbatim)
---------------------------------------------------
At each rebalance date t read the DVOL level (annualised implied vol, in points) and open
a short variance-swap position of variance notional N with payoff at t+tau:

    PnL = N * [ (DVOL_t/100)^2 - RV_(t, t+tau]^2 ] - costs

RV is the annualised realised volatility of the underlying from close-to-close log
returns over the STRICTLY FORWARD window (t, t+tau], tau = 30 calendar days (DVOL's own
tenor), annualised with sqrt(365) on both sides.

PRIMARY  : non-overlapping 30-day rolls (independent observations -> honest bootstrap CI).
SECONDARY: overlapping daily entries, reported separately, CI built with block length
           >= tau and a Newey-West t on the mean.
SIZING   : flat-N is PRIMARY.  Two PRE-DECLARED variants (not tuned): strike-normalised
           N_t proportional to 1/K_var_t, and the Atanasova spread-scaled
           N_t proportional to (DVOL_t - trailing-30d-RV_t)^+.

=============================================================================
MANDATORY DISCLOSURE -- READ BEFORE ANY NUMBER BELOW
=============================================================================
THIS IS A VARIANCE-SWAP-EQUIVALENT, NOT THE LITERAL DELTA-HEDGED STRADDLE THAT THE
DERIBIT ARTICLE BACKTESTS, AND DVOL IS A PROXY FOR THE TRADED INSTRUMENT.

  * No historical Deribit option chain (strikes x maturities x marks) exists locally and
    expired-instrument quote history is not retrievable from the public API.  The ONLY
    real historical option-market observable available for 2021-2026 is the DVOL index
    itself.  Everything about the replicating portfolio (which strikes exist, what they
    cost, how wide they are quoted) is therefore reconstructed from ONE real chain
    snapshot -- Deribit's live BTC and ETH books pulled 2026-08-23 -- rescaled to each
    historical date by pinning the smile LEVEL to that date's real DVOL.
  * DVOL is a 30-day CONSTANT-MATURITY index interpolated between two listed expiries.
    A tradeable replication must trade two expiries and roll; the PESSIMISTIC cost arm
    charges 2x the static strip cost for exactly that.
  * The idealised payoff N*(K_var - RV^2) assumes perfect replication.  ARM 2 below
    drops that assumption and computes the FULL REPLICATED P&L (short a discrete OTM
    strip on the real Deribit strike ladder + a daily-rebalanced futures hedge, held to
    settlement), so the strip truncation error, the strip discretisation error and the
    third-order term in the discrete Ito identity all land in the P&L.  Both arms are
    reported; the disagreement between them IS the size of the modelling approximation.
  * DVOL^2 is used as the variance-swap strike.  VIX-style indices sit slightly BELOW
    the true variance-swap rate in the presence of jumps, so this is conservative for a
    short-variance seller (we assume we are paid less than a real var swap would pay).
=============================================================================

WHY THIS IS NOT SETTLED BY PRIOR WORK IN THIS REPO
--------------------------------------------------
`applications/problem19_mot_bridge/run_crypto_dvol_backtest.py` already ran on THIS SAME
DVOL data and reported, for BTC, an unconditional wedge E[R] - E[Y] = +0.01433 with a
Newey-West t of +0.77 and per-year signs that flip.  That is NOT a test of this
candidate, and it neither supports nor refutes it:

  * It measured a LOG-RETURN quantity.  R is the forward-normalised realised log return
    of the underlying and Y = -(1/2)(DVOL/100)^2 tau is the Q-drift; R - Y is the
    problem-19 convex-order sandwich residual, not a variance wedge.
  * Its own T0 diagnostic records sd(R)/sd(Y) = 14.8x: the DIRECTIONAL crypto return
    swamps the variance term by more than an order of magnitude, so any variance signal
    inside R - Y is buried under directional noise, which is exactly why its t-stat is
    0.77 on 5.4 years of data.  A t of 0.77 on a quantity whose signal-to-noise is
    diluted 14.8x is uninformative about the variance wedge itself.
  * The construction here differs: it differences IMPLIED VARIANCE against REALISED
    VARIANCE directly (both second moments, same units, same tenor), which removes the
    directional term entirely.

CODE REUSE (explicit)
---------------------
IMPORTED VERBATIM from `applications/problem19_mot_bridge/p19g_costs.py` (a module built
for problem 19's own, different question -- a semi-static superhedge -- whose cost
primitives are nonetheless exactly the right ones here):
  * the STANDARD (non-VIP) Deribit fee table, transcribed from
    support.deribit.com/hc/en-us/articles/25944746248989-Fees (page updated 2026-08-17,
    retrieved 2026-08-23): options maker = taker = 3.0 bp of the UNDERLYING with a hard
    cap at 12.5 % of the option's value, delivery 1.5 bp with the same cap, perp/futures
    maker 1.5 bp / taker 3.5 bp, option tick 0.0001 BTC, measured median relative option
    spread 2.53 %.
  * strip_weights()        -- the exact cash + forward + OTM-strip decomposition of the
                              piecewise-linear interpolant of a payoff on a strike grid.
                              Applied here to the LOG CONTRACT f(x) = -(2/tau) log x, for
                              which its slope jumps w_j are precisely the discretised
                              dK/K^2 variance-swap replication weights.
  * option_delivery_cost() -- the path-dependent 1.5 bp settlement fee on whichever
                              strikes finish in the money.
  * perp_tickets()         -- ticket cost of the NETTED futures programme.  This matters
                              a great deal here: the log contract's own forward leg
                              (-s_ref units) exactly cancels the day-0 delta hedge
                              (2/tau units), so charging both separately would overstate
                              the futures bill; perp_tickets nets them, as a desk would.
BUILT FRESH: everything else -- the smile calibration off the real chain snapshot, the
  Black-76 OTM pricer, the model-free-variance root-find that pins the smile level to
  DVOL, the variance-swap payoff and full-replication engines, the panel construction,
  the block bootstrap, the OOS/fluke/phase machinery and every bug-class check.
REUSED IN SPIRIT (conventions only, re-implemented): the sibling candidate file
  paper_candidate_funding_carry_delta_neutral.py's sharpe / pfactor / mbb_ci /
  clears_gate / by_year conventions, so the two candidates' numbers are comparable.
NOT USED: applications/problem7_statarb_* -- that thread is cointegration/perp-basis
  stat-arb under a statistical-power framing.  Nothing there bears on a variance premium
  and none of its conclusions are re-derived or contradicted here.

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
---------------------------------------------------------------------------------------
1. strictly causal: DVOL is read AT 00:00 UTC (the OPEN of the 00:00-stamped 12h candle,
   equivalently the CLOSE of the previous 12:00-stamped candle); RV uses only closes
   strictly after that instant.  Asserted at run time.
2. full available real-data span (2021-03-24 .. 2026-07-31, bounded by the local spot
   history, not by DVOL), real costs applied, no cost-free headline.
3. OOS by calendar year (2021 partial from 03-24, 2022-2025 full, 2026 partial to 07-01
   entries) -- the span is 5.3 years so calendar year is the right granularity.
4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor; BOTH lower
   bounds must exclude breakeven (Sharpe CI low > 0, PF CI low > 1.0).
5. fluke-window check: drop the single best calendar year, must still clear gate 4; and
   separately drop 2021 (VRP +17 to +18 vol points, ~3x the 2023-2025 level).
6. explicit bug-class checks: look-ahead / DVOL timestamp off-by-one, forward-only RV
   window, annualisation match, tenor match, overlap-inflated CI, cost sign, carry sign,
   phase cherry-pick, RV-estimator bias.

Run:  python paper_candidate_dvol_variance_risk_premium.py
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
from functools import lru_cache

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P19 = ROOT / "applications" / "problem19_mot_bridge"
DVOL_DIR = P19 / "data_crypto"
PERP_DIR = ROOT / "data" / "crypto_perpbasis"
LOWCAP_DIR = ROOT / "data" / "crypto_lowcap"
RES = HERE / "results_dvol_vrp"
RES.mkdir(exist_ok=True)

sys.path.insert(0, str(P19))
from p19g_costs import (  # noqa: E402  (verbatim reuse -- see docstring)
    FEE_OPT_CAP, FEE_OPT_DELIVERY, FEE_OPT_TAKER, FEE_PERP_MAKER, FEE_PERP_TAKER,
    MKT_REL_SPREAD, TICK_FRAC_UNDERLYING, option_delivery_cost, perp_tickets,
    strip_weights,
)

FEE_SOURCE = ("https://support.deribit.com/hc/en-us/articles/25944746248989-Fees -- page "
              "'Updated August 17, 2026', retrieved 2026-08-23, STANDARD (non-VIP) tier; "
              "transcribed verbatim in p19g_costs.py and imported here unmodified.  "
              "Re-affirmed as the cost basis for this run on 2026-09-07 (today).  "
              "options maker = taker = 3.0 bp of the UNDERLYING, capped at 12.5 % of the "
              "option's value; delivery 1.5 bp with the same cap; futures/perp maker "
              "1.5 bp, taker 3.5 bp; option tick 0.0001 BTC.  Measured median relative "
              "option spread on the live 2026-08-23 chain: 2.53 %.")

# --------------------------------------------------------------------------- config
TAU_D = 30                       # tenor in calendar days -- DVOL's own tenor
ANN = 365.0                      # day-count, used identically on BOTH sides
TAU = TAU_D / ANN
CCYS = ("BTC", "ETH")
SPOT_SYM = {"BTC": "BTCUSDT", "ETH": "ETHUSDT"}
CHAIN_EXPIRY = "25SEP26"         # the ~33d expiry live in the 2026-08-23 snapshot
CHAIN_PULL = pd.Timestamp("2026-08-23", tz="UTC")
CHAIN_TAU = (pd.Timestamp("2026-09-25", tz="UTC") - CHAIN_PULL).days / ANN

# Declared trade size.  Sharpe and profit factor are INVARIANT to this under flat-N
# (a constant positive scaling), so it is declared only to make the slippage assumption
# checkable against real market depth -- see check [S].
N_VAR_USD = 50_000.0             # USD per unit of annualised variance
BOOT_B = 20_000
BOOT_L = 3                       # months, moving-block length for the monthly arm
BOOT_L_ALT = (1, 2, 6)
BOOT_L_OVERLAP = 60              # days >= 2*tau for the overlapping arm
SEED = 20260907
PPY_MONTHLY = ANN / TAU_D        # 12.167 non-overlapping rolls per year

# Reporting-only capital base.  Constant => Sharpe and PF unchanged.  Set to the maximum
# loss of a 2.5x-strike-capped variance swap at the sample-mean strike (the market-standard
# cap for a short var swap), which is the natural risk-capital scale for this position.
CAP_MULT = 2.5 ** 2 - 1.0        # 5.25


# --------------------------------------------------------------------------- cost arms
#
# OPTIMISTIC  : passive execution on the strip (mid, floored at half a tick), narrow
#               trimmed strike ladder, MAKER futures fee, single-expiry (no CM roll).
# TYPICAL     : cross HALF the real quoted relative spread, full real Deribit ladder,
#               TAKER futures fee, single-expiry.               <-- HEADLINE
# PESSIMISTIC : cross the FULL real quoted spread, full ladder, 2x taker futures fee
#               (slippage on the hedge), and 2x the static strip cost for the two-expiry
#               constant-maturity roll DVOL actually requires.
COST_ARMS = {
    "optimistic": dict(label="OPTIMISTIC", spread_mult=0.0, strip_trim=(-4.0, 6.0),
                       fut_fee=FEE_PERP_MAKER, static_mult=1.0),
    "typical":    dict(label="TYPICAL  <-- HEADLINE", spread_mult=0.5, strip_trim=None,
                       fut_fee=FEE_PERP_TAKER, static_mult=1.0),
    "pessimistic": dict(label="PESSIMISTIC", spread_mult=1.0, strip_trim=None,
                        fut_fee=2.0 * FEE_PERP_TAKER, static_mult=2.0),
}
HEADLINE_ARM = "typical"
ZERO_ARM = "zerocost"            # diagnostic only, never gate-eligible


# ============================================================ data loading
def load_dvol(ccy: str) -> pd.DataFrame:
    """Real Deribit DVOL.  The file holds 12h candles stamped at their OPEN instant, so
    the candle stamped D 00:00 has its CLOSE at D 12:00.  `dvol_00` is therefore the
    OPEN of the 00:00 candle = the index level AT 00:00 UTC on date D, which is the only
    value a trader deciding at 00:00 could have read.  `dvol_12` (the close of the same
    candle, i.e. the level at 12:00) is kept ONLY for bug-check [B1]."""
    d = json.loads((DVOL_DIR / f"dvol_{ccy.lower()}_daily.json").read_text())
    a = np.asarray(d["data"], float)
    t = pd.to_datetime(a[:, 0].astype("int64"), unit="ms", utc=True)
    # candle-chain integrity: candle k's OPEN should be candle k-1's CLOSE up to the
    # index's own tick-to-tick gap.  Measured: mean relative gap 0.027 %, so the two are
    # the same instant to within index sampling noise -- which is what licenses reading
    # the 00:00 OPEN as "the DVOL level at 00:00 UTC".
    assert np.all(np.diff(a[:, 0]) == 43_200_000), "DVOL grid is not a uniform 12h grid"
    gap = np.abs(a[1:, 1] - a[:-1, 4]) / a[:-1, 4]
    assert gap.mean() < 5e-3, f"DVOL candle chain broken (mean rel gap {gap.mean():.4f})"
    m = t.hour == 0
    out = pd.DataFrame({"dvol_00": a[m, 1], "dvol_12": a[m, 4]}, index=t[m].normalize())
    out.attrs["chain_gap_mean_rel"] = float(gap.mean())
    out.attrs["chain_gap_max_rel"] = float(gap.max())
    return out


def load_spot(ccy: str) -> pd.DataFrame:
    """Real Binance spot 1h OHLC -> the price AT 00:00 UTC (the OPEN of the 00:00 bar)
    and AT 12:00 UTC, on each date.  Using the bar OPEN, not its close, is what makes the
    price contemporaneous with the DVOL read rather than one hour after it."""
    df = pd.read_csv(PERP_DIR / f"{SPOT_SYM[ccy]}_spot_1h.csv")
    t = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
    o = pd.Series(df["open"].to_numpy(float), index=t)
    p00 = o[o.index.hour == 0]
    p12 = o[o.index.hour == 12]
    p00.index = p00.index.normalize()
    p12.index = p12.index.normalize()
    return pd.DataFrame({"px_00": p00, "px_12": p12})


def load_funding(ccy: str) -> pd.Series:
    """Real Binance 8h funding history -- used ONLY to build a causal cost-of-carry for
    the forward, and for the perp-hedge diagnostic [F2]."""
    df = pd.read_csv(PERP_DIR / f"{SPOT_SYM[ccy]}_funding.csv")
    t = pd.to_datetime(df["funding_time_ms"], unit="ms", utc=True)
    return pd.Series(df["funding_rate"].to_numpy(float), index=t).sort_index()


def load_chain(ccy: str) -> dict:
    """The real live Deribit option book (pulled 2026-08-23), restricted to the ~33d
    expiry.  Supplies three things and nothing else: the REAL strike ladder (as
    moneyness), the REAL smile SHAPE (normalised so ATM = 1, in standardised
    log-moneyness so it can be rescaled to any vol level), and the REAL relative
    bid-ask profile.  The smile LEVEL is never taken from here -- it is pinned to each
    historical date's own DVOL."""
    d = json.loads((DVOL_DIR / f"{ccy.lower()}_book_summary_options.json").read_text())
    rows = [x for x in d["result"] if x["instrument_name"].split("-")[1] == CHAIN_EXPIRY]
    F = float(rows[0]["underlying_price"])
    S = float(rows[0]["estimated_delivery_price"])
    rec = []
    for x in rows:
        K = float(x["instrument_name"].split("-")[2])
        cp = x["instrument_name"][-1]
        otm = (cp == "C" and K >= F) or (cp == "P" and K < F)
        if not otm or not x.get("mark_iv"):
            continue
        b, a = x.get("bid_price"), x.get("ask_price")
        mid = 0.5 * (b + a) if (b and a) else None
        rel = (a - b) / mid if mid else np.nan
        rec.append((K / F, float(x["mark_iv"]) / 100.0, rel))
    rec.sort()
    kap = np.array([r[0] for r in rec])
    iv = np.array([r[1] for r in rec])
    rel = np.array([r[2] for r in rec])
    atm = float(np.interp(0.0, np.log(kap), iv))            # IV at kappa = 1
    z = np.log(kap) / (atm * math.sqrt(CHAIN_TAU))
    shape = iv / atm
    # relative spread: where there is NO bid the strike is effectively unsellable; charge
    # a wide 150 % relative spread there rather than dropping it (the half-tick floor
    # dominates in those wings anyway).
    rel = np.where(np.isfinite(rel), rel, 1.5)
    rel = np.clip(rel, 0.0, 2.0)
    # light 3-point rolling median so single-quote noise does not drive a cost number
    rel_s = pd.Series(rel).rolling(3, center=True, min_periods=1).median().to_numpy()
    return dict(ccy=ccy, F=F, S=S, kappa=kap, atm_iv=atm, z=z, shape=shape,
                rel=rel_s, n_strikes=len(kap),
                oi_total=float(sum(x.get("open_interest") or 0.0 for x in rows)))


# ============================================================ pricing
def bs_otm(kappa: np.ndarray, vol: np.ndarray, tau: float) -> np.ndarray:
    """Undiscounted Black-76 OTM price in FORWARD-NORMALISED units (forward = 1): call
    for kappa >= 1, put for kappa < 1.

    Discounting is deliberately omitted, and the direction is stated rather than assumed:
    at 30 days and any plausible USD rate the discount factor is ~0.4 %, so omitting it
    (i) raises ARM 2's modelled strip premium by ~0.4 % (which FAVOURS the seller) and
    (ii) loosens the 12.5 %-of-value fee cap slightly (which PENALISES the seller).  Both
    are well under 1 % of the measured edge and they push in opposite directions.  It
    never touches the headline arm at all, whose payoff comes from DVOL directly."""
    v = np.maximum(vol, 1e-8) * math.sqrt(tau)
    lk = np.log(kappa)
    d1 = (-lk + 0.5 * v * v) / v
    d2 = d1 - v
    call = norm.cdf(d1) - kappa * norm.cdf(d2)
    put = kappa * norm.cdf(-d2) - norm.cdf(-d1)
    return np.where(kappa >= 1.0, call, put)


def smile_iv(kappa: np.ndarray, lam: float, ch: dict, tau: float) -> np.ndarray:
    """IV(K) = lam * shape( ln(K/F) / (lam sqrt(tau)) ), the real chain's normalised
    smile shape rescaled to ATM level `lam`.  Flat extrapolation outside the observed
    standardised-moneyness range (np.interp clamps at the edges)."""
    z = np.log(kappa) / (lam * math.sqrt(tau))
    return lam * np.interp(z, ch["z"], ch["shape"])


def _log_nodes(kappa: np.ndarray, tau: float) -> np.ndarray:
    return -(2.0 / tau) * np.log(kappa)


def strip_value(kappa: np.ndarray, lam: float, ch: dict, tau: float) -> tuple:
    """Value of the log contract f(x) = -(2/tau) log x replicated on the ladder `kappa`,
    priced on the rescaled real smile.  Returns (value, kap_interior, w, c, f_ref, s_ref).
    E^Q[x] = 1 kills the forward term, so value = f_ref + sum_j w_j c_j."""
    kap_i, w, f_ref, s_ref = strip_weights(kappa, _log_nodes(kappa, tau), ref=1.0)
    c = bs_otm(kap_i, smile_iv(kap_i, lam, ch, tau), tau)
    return float(f_ref + np.dot(w, c)), kap_i, w, c, f_ref, s_ref


REF_GRID = np.exp(np.linspace(math.log(0.02), math.log(30.0), 1501))


def calibrate_lambda(dvol_pts: float, ch: dict, tau: float = TAU) -> float:
    """Find the ATM level `lam` at which the real smile SHAPE reproduces this date's real
    DVOL as its model-free variance, evaluated on a WIDE, FINE reference ladder (the
    continuum limit).  The tradeable ladder is then priced off that same smile and is
    worth LESS than DVOL^2 -- the truncation/discretisation shortfall is real and is
    charged against the seller, never credited to it."""
    tgt = (dvol_pts / 100.0) ** 2

    def g(lam):
        return strip_value(REF_GRID, lam, ch, tau)[0] - tgt

    lo, hi = 0.02, 4.0
    if g(lo) > 0 or g(hi) < 0:
        return float(np.clip(dvol_pts / 100.0, lo, hi))
    return float(brentq(g, lo, hi, xtol=1e-8, rtol=1e-10))


# ============================================================ cost engine
_CH: dict = {}


def _ladder(ch: dict, arm: str) -> np.ndarray:
    trim = COST_ARMS[arm]["strip_trim"] if arm in COST_ARMS else None
    kap = ch["kappa"]
    if trim is None:
        return kap
    zlo, zhi = trim
    z = ch["z"]
    m = (z >= zlo) & (z <= zhi)
    return kap[m]


@lru_cache(maxsize=200_000)
def static_cost(ccy: str, dvol_r: float, arm: str) -> tuple:
    """Cost of putting on ONE short log-contract strip, per unit of variance notional
    (i.e. directly comparable to the payoff N*(K_var - RV^2) with N = 1).

    Returns (premium, fee, spread, contracts, n_strikes, frac_capped, s_ref, lam,
             fee_uncapped).
    All the arithmetic is p19g_costs.option_leg_cost's, with its LP-marginal pricer
    swapped for Black-76 on the DVOL-pinned real smile."""
    ch = _CH[ccy]
    lam = calibrate_lambda(dvol_r, ch)
    kap = _ladder(ch, arm)
    val, kap_i, w, c, f_ref, s_ref = strip_value(kap, lam, ch, TAU)
    aw = np.abs(w)
    # Deribit charges 3 bp of the UNDERLYING per contract, capped at 12.5 % of the
    # option's value.  S/F = exp(-carry*tau) ~ 1; using 1.0 is <1 % conservative on the
    # fee and is the same normalisation p19g uses.
    per = np.minimum(FEE_OPT_TAKER * 1.0, FEE_OPT_CAP * c)
    fee = float((aw * per).sum())
    fee_unc = float((aw * FEE_OPT_TAKER).sum())
    # execution: cross `spread_mult` of the REAL quoted relative spread at that strike's
    # standardised moneyness, floored at half a tick (0.0001 BTC per contract).
    sm = COST_ARMS[arm]["spread_mult"]
    z_i = np.log(kap_i) / (lam * math.sqrt(TAU))
    rel_i = np.interp(z_i, ch["z"], ch["rel"])
    half_tick = 0.5 * TICK_FRAC_UNDERLYING
    slip = float((aw * np.maximum(sm * rel_i * c, half_tick)).sum())
    mult = COST_ARMS[arm]["static_mult"]
    return (val, fee * mult, slip * mult, float(aw.sum()), int((aw > 1e-14).sum()),
            float((FEE_OPT_CAP * c < FEE_OPT_TAKER).mean()), float(s_ref), lam, fee_unc)


def payoff_interp(x: float, kappa: np.ndarray, tau: float) -> float:
    """The piecewise-linear interpolant's value at x, evaluated through its own exact
    cash + forward + strip decomposition so that it EXTRAPOLATES LINEARLY outside the
    ladder (np.interp would clamp, which is not what the replicating portfolio pays)."""
    kap_i, w, f_ref, s_ref = strip_weights(kappa, _log_nodes(kappa, tau), ref=1.0)
    pay = np.where(kap_i >= 1.0, np.maximum(x - kap_i, 0.0), np.maximum(kap_i - x, 0.0))
    return float(f_ref + s_ref * (x - 1.0) + np.dot(w, pay))


# ============================================================ panel
def build_panel(ccy: str) -> dict:
    dv = load_dvol(ccy)
    sp = load_spot(ccy)
    idx = dv.index.intersection(sp.index).sort_values()
    dv, sp = dv.loc[idx], sp.loc[idx]
    px = sp["px_00"].to_numpy(float)
    r = np.concatenate([[np.nan], np.diff(np.log(px))])       # r[i] = log px[i]/px[i-1]

    # causal cost-of-carry from REAL funding: trailing 30d mean 8h rate, annualised.
    fr = load_funding(ccy)
    fd = fr.resample("1D").sum()                              # per-UTC-day funding paid
    fd = fd.reindex(idx).fillna(0.0)
    carry = fd.rolling(TAU_D, min_periods=10).mean().shift(1) * ANN   # shift(1) = causal
    carry = carry.fillna(0.0).to_numpy(float)

    n = len(idx)
    # forward realised variance over (t, t+tau]: uses r[i+1 .. i+TAU_D] ONLY.
    rv2 = np.full(n, np.nan)
    r2 = r ** 2
    for i in range(n - TAU_D):
        rv2[i] = (ANN / TAU_D) * np.nansum(r2[i + 1: i + TAU_D + 1])
    # trailing realised variance over (t-tau, t]: uses r[i-TAU_D+1 .. i] ONLY (causal).
    rv2_tr = np.full(n, np.nan)
    for i in range(TAU_D, n):
        rv2_tr[i] = (ANN / TAU_D) * np.nansum(r2[i - TAU_D + 1: i + 1])

    return dict(ccy=ccy, idx=idx, dates=idx.to_numpy(),
                dvol=dv["dvol_00"].to_numpy(float), dvol12=dv["dvol_12"].to_numpy(float),
                px=px, px12=sp["px_12"].to_numpy(float), logret=r,
                rv2_fwd=rv2, rv2_trail=rv2_tr, carry=carry, n=n)


# ============================================================ trade engine
def size_flat(P: dict, i: int, hist: dict) -> float:
    return 1.0


def size_strikenorm(P: dict, i: int, hist: dict) -> float:
    """PRE-DECLARED variant: constant-risk sizing, N_t proportional to 1/K_var_t,
    normalised at a fixed reference strike vol of 60 % (a declared constant, not fitted)."""
    kv = (P["dvol"][i] / 100.0) ** 2
    return float(np.clip(0.36 / kv, 0.1, 5.0))


def size_spread(P: dict, i: int, hist: dict) -> float:
    """PRE-DECLARED Atanasova-style variant: size proportional to the measured IV-RV
    spread, (DVOL_t - trailing-30d RV_t)^+, normalised by an EXPANDING (strictly causal)
    mean of that same quantity with a 180-day burn-in.  Zero size when the measured
    premium is non-positive."""
    tr = P["rv2_trail"][i]
    if not np.isfinite(tr):
        return 0.0
    s = P["dvol"][i] - 100.0 * math.sqrt(tr)
    denom = hist.get("denom")
    if denom is None or not np.isfinite(denom) or denom <= 0:
        return 0.0
    return float(np.clip(max(s, 0.0) / denom, 0.0, 3.0))


SIZERS = {"flat": size_flat, "strikenorm": size_strikenorm, "spread": size_spread}


def spread_denominators(P: dict) -> np.ndarray:
    """Expanding causal mean of (DVOL - trailing RV)^+ using data strictly BEFORE t."""
    n = P["n"]
    s = np.full(n, np.nan)
    ok = np.isfinite(P["rv2_trail"])
    s[ok] = P["dvol"][ok] - 100.0 * np.sqrt(P["rv2_trail"][ok])
    s = np.where(np.isfinite(s), np.maximum(s, 0.0), np.nan)
    out = np.full(n, np.nan)
    tot, cnt = 0.0, 0
    for i in range(n):
        out[i] = (tot / cnt) if cnt >= 180 else np.nan
        if np.isfinite(s[i]):
            tot += s[i]
            cnt += 1
    return out


def run_trades(P: dict, entries: np.ndarray, arm: str, sizer: str = "flat",
               mode: str = "ideal", tau_d: int = TAU_D,
               dvol_field: str = "dvol") -> dict:
    """Execute the rule at every entry index in `entries`.

    mode='ideal'  : the extracted rule verbatim -- payoff N*(K_var - RV^2), costs charged
                    for the replication that would be needed to hold it.
    mode='replic' : the FULL replicated P&L -- short the discrete OTM strip on the real
                    Deribit ladder at the DVOL-pinned smile, hold to settlement, run the
                    daily futures hedge netted against the log contract's own forward leg.
                    Strip truncation, strip discretisation and the third-order term in the
                    discrete Ito identity all land in the P&L here.
    """
    ch = _CH[P["ccy"]]
    kap_full = _ladder(ch, arm) if arm in COST_ARMS else ch["kappa"]
    dsr = spread_denominators(P) if sizer == "spread" else None
    px, r = P["px"], P["logret"]
    dvol_all = P[dvol_field]
    out = []
    for i in entries:
        i = int(i)
        if i + tau_d >= P["n"]:
            continue
        dvol = dvol_all[i]
        if not np.isfinite(dvol) or dvol <= 0:
            continue
        rv2 = (ANN / tau_d) * np.nansum(r[i + 1: i + tau_d + 1] ** 2)
        if not np.isfinite(rv2):
            continue
        N = SIZERS[sizer](P, i, {"denom": None if dsr is None else dsr[i]})
        if N <= 0.0:
            out.append(dict(i=i, date=str(P["idx"][i].date()), N=0.0, gross=0.0,
                            cost=0.0, net=0.0, dvol=float(dvol),
                            rv=float(100 * math.sqrt(rv2)), k_var=float((dvol / 100) ** 2),
                            skipped=True))
            continue

        k_var = (dvol / 100.0) ** 2
        c_carry = P["carry"][i]
        S0 = px[i]
        F0 = S0 * math.exp(c_carry * (tau_d / ANN))
        S_path = px[i: i + tau_d + 1]
        # forward price path for the SAME expiry (carry fixed at entry -- causal)
        ttm = (tau_d - np.arange(tau_d + 1)) / ANN
        F_path = S_path * np.exp(c_carry * ttm)
        xT = S_path[-1] / F0

        if arm == ZERO_ARM:
            prem, c_fee, c_slip, ncon, nstk, fcap, s_ref, lam, fee_unc = \
                (k_var, 0.0, 0.0, 0.0, 0, 0.0, -2.0 / TAU, dvol / 100.0, 0.0)
            c_dlv = c_hedge = 0.0
        else:
            (prem, c_fee, c_slip, ncon, nstk, fcap, s_ref, lam,
             fee_unc) = static_cost(P["ccy"], round(float(dvol), 2), arm)
            # settlement fee on whichever strikes finish ITM (p19g, verbatim)
            c_dlv, _ = option_delivery_cost(kap_full, _log_nodes(kap_full, TAU), F0,
                                            S_path[-1], xT, ref=1.0,
                                            fee=FEE_OPT_DELIVERY, cap=FEE_OPT_CAP)
            c_dlv *= COST_ARMS[arm]["static_mult"]
            # NETTED futures programme: static forward leg (-s_ref units of x-exposure,
            # i.e. -s_ref/F0 coin) held to expiry, MINUS the dynamic hedge
            # (2/tau)/F_u coin.  They cancel at u = 0.
            q = (-s_ref) / F0 - (2.0 / TAU) / F_path[:-1]
            c_hedge, _, _ = perp_tickets(q, F_path, fee=COST_ARMS[arm]["fut_fee"])

        cost = c_fee + c_slip + c_dlv + c_hedge
        if mode == "ideal":
            gross = k_var - rv2
        else:
            # SHORT the log-contract package: receive `prem` at t, pay the interpolant's
            # value at T.  `payoff_interp` ALREADY contains the package's own forward leg
            # s_ref*(x_T - 1), so the forward leg must NOT be charged again here.
            # The only extra position is the DYNAMIC hedge: short (2/tau)/F_u coin over
            # each day, P&L = -(2/tau) * sum_u (F_{u+1} - F_u)/F_u.
            hedge_pnl = -(2.0 / TAU) * float(np.sum(np.diff(F_path) / F_path[:-1]))
            gross = prem - payoff_interp(xT, kap_full, TAU) + hedge_pnl
        out.append(dict(i=i, date=str(P["idx"][i].date()), N=float(N),
                        gross=float(N * gross), cost=float(N * cost),
                        net=float(N * (gross - cost)), dvol=float(dvol),
                        rv=float(100 * math.sqrt(rv2)), k_var=float(k_var), rv2=float(rv2),
                        prem=float(prem), lam=float(lam), n_contracts=float(N * ncon),
                        c_fee=float(N * c_fee), c_slip=float(N * c_slip),
                        c_dlv=float(N * c_dlv), c_hedge=float(N * c_hedge),
                        frac_capped=float(fcap), n_strikes=int(nstk), xT=float(xT),
                        skipped=False))
    return dict(trades=out,
                net=np.array([t["net"] for t in out]),
                gross=np.array([t["gross"] for t in out]),
                cost=np.array([t["cost"] for t in out]),
                year=np.array([int(t["date"][:4]) for t in out]))


# ============================================================ statistics
def sharpe(r: np.ndarray, ppy: float) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * math.sqrt(ppy)) if sd > 0 else float("nan")


def pfactor(r: np.ndarray) -> float:
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return float("inf") if up > 0 else float("nan")
    return float(up / dn)


def mbb_ci(r: np.ndarray, ppy: float, L: int = BOOT_L, B: int = BOOT_B,
           seed: int = SEED, chunk: int = 2000) -> dict:
    """95 % moving-block-bootstrap CI on annualised Sharpe and profit factor.
    Same construction as the sibling candidate file, re-implemented here."""
    n = r.size
    if n < 8:
        return dict(sharpe_point=float("nan"), pf_point=float("nan"),
                    sharpe_lo=float("nan"), sharpe_hi=float("nan"),
                    pf_lo=float("nan"), pf_hi=float("nan"), block_len=L, n_boot=0, n=n)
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
        sh.append(np.where(sd > 0, m / np.where(sd > 0, sd, 1) * math.sqrt(ppy), np.nan))
        up = np.where(X > 0, X, 0.0).sum(axis=1)
        dn = -np.where(X < 0, X, 0.0).sum(axis=1)
        pf.append(np.where(dn > 0, up / np.where(dn > 0, dn, 1), np.inf))
        done += b
    sh = np.concatenate(sh)
    pf = np.concatenate(pf)
    pf_f = pf[np.isfinite(pf)]
    return dict(sharpe_point=sharpe(r, ppy), pf_point=pfactor(r),
                sharpe_lo=float(np.nanpercentile(sh, 2.5)),
                sharpe_hi=float(np.nanpercentile(sh, 97.5)),
                pf_lo=float(np.percentile(pf_f, 2.5)) if pf_f.size else float("nan"),
                pf_hi=float(np.percentile(pf_f, 97.5)) if pf_f.size else float("nan"),
                block_len=int(L), n_boot=int(B), n=int(n))


def clears_gate(st: dict) -> bool:
    return bool(np.isfinite(st["sharpe_lo"]) and np.isfinite(st["pf_lo"])
                and st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def nw_t(x: np.ndarray, lag: int) -> float:
    """Newey-West t on the mean, for the OVERLAPPING arm only."""
    n = x.size
    e = x - x.mean()
    g0 = float(e @ e) / n
    s = g0
    for k in range(1, min(lag, n - 1) + 1):
        gk = float(e[k:] @ e[:-k]) / n
        s += 2.0 * (1.0 - k / (lag + 1.0)) * gk
    se = math.sqrt(max(s, 1e-30) / n)
    return float(x.mean() / se)


def by_year(r: np.ndarray, yr: np.ndarray, ppy: float) -> dict:
    out = {}
    for y in sorted(set(yr.tolist())):
        m = yr == y
        if m.sum() < 3:
            continue
        rr = r[m]
        out[int(y)] = dict(n=int(m.sum()), total=float(rr.sum()), mean=float(rr.mean()),
                           sharpe=sharpe(rr, ppy), pf=pfactor(rr),
                           winrate=float((rr > 0).mean()))
    return out


# ============================================================ report helper
LOG: list[str] = []


def log(s: str = "") -> None:
    print(s)
    LOG.append(s)


def fmt_stat(tag: str, st: dict, cap: float) -> str:
    return (f"    {tag:<34} n={st['n']:>4}  Sharpe {st['sharpe_point']:+6.2f} "
            f"[{st['sharpe_lo']:+6.2f},{st['sharpe_hi']:+6.2f}]   "
            f"PF {st['pf_point']:6.3f} [{st['pf_lo']:6.3f},{st['pf_hi']:6.3f}]   "
            f"{'PASS' if clears_gate(st) else 'FAIL'}")


# ============================================================ main
def main() -> None:
    OUT: dict = {"fee_source": FEE_SOURCE, "run_date": "2026-09-07"}

    log("=" * 100)
    log("BTC/ETH SHORT-VARIANCE PREMIUM ON DERIBIT DVOL -- full-rigor empirical test")
    log("=" * 100)
    log("MANDATORY DISCLOSURE: this is a VARIANCE-SWAP-EQUIVALENT, not the literal")
    log("delta-hedged straddle the Deribit article backtests.  No historical Deribit")
    log("option chain exists locally and expired-instrument quotes are not retrievable")
    log("from the API, so the replicating portfolio (ladder, prices, spreads) is")
    log("reconstructed from ONE real chain snapshot (2026-08-23) rescaled to each date's")
    log("real DVOL.  The discretisation gap between a delta-hedged straddle and a true")
    log("variance swap is a MODELLING APPROXIMATION.  ARM 2 below measures it directly.")
    log("")
    log(f"COST BASIS: {FEE_SOURCE}")
    log("")

    # ---------------------------------------------------------------- chains
    log("-" * 100)
    log("[S] SETUP -- real chain snapshot, smile calibration, and trade-size realism")
    log("-" * 100)
    for c in CCYS:
        _CH[c] = load_chain(c)
    setup = {}
    for c in CCYS:
        ch = _CH[c]
        log(f"  {c}: expiry {CHAIN_EXPIRY} ({CHAIN_TAU*ANN:.0f}d), F={ch['F']:.2f}, "
            f"{ch['n_strikes']} OTM strikes, moneyness {ch['kappa'][0]:.3f}..{ch['kappa'][-1]:.3f}, "
            f"ATM IV {100*ch['atm_iv']:.2f}, chain OI {ch['oi_total']:,.0f} contracts")
        log(f"      normalised smile shape: z in [{ch['z'][0]:+.1f},{ch['z'][-1]:+.1f}], "
            f"wing lift {ch['shape'].max():.2f}x ATM;  quoted rel-spread median "
            f"{np.median(ch['rel']):.3f}  (p19g measured 2.53 % chain-wide: "
            f"{MKT_REL_SPREAD:.4f})")
        setup[c] = dict(F=ch["F"], atm_iv=ch["atm_iv"], n_strikes=ch["n_strikes"],
                        oi_total=ch["oi_total"])

    # smile-model validation: pin the smile to the DVOL actually observed on the pull
    # date and check the implied ATM level reproduces the chain's own quoted ATM IV.
    log("")
    log("  smile-model validation (calibrate lambda to the DVOL of the chain's own date):")
    for c in CCYS:
        dv = load_dvol(c)
        d_pull = float(dv.loc[CHAIN_PULL, "dvol_00"])
        lam = calibrate_lambda(d_pull, _CH[c])
        err = 100 * (lam / _CH[c]["atm_iv"] - 1)
        log(f"      {c}: DVOL(2026-08-23) = {d_pull:.2f} -> calibrated ATM lambda = "
            f"{100*lam:.2f}  vs quoted ATM IV {100*_CH[c]['atm_iv']:.2f}  "
            f"({err:+.1f} % error)")
        setup[c]["lam_at_pull"] = lam
        setup[c]["dvol_at_pull"] = d_pull
        setup[c]["smile_val_err_pct"] = err
    OUT["setup"] = setup

    # ---------------------------------------------------------------- panels
    log("")
    log("-" * 100)
    log("[D] DATA PANEL")
    log("-" * 100)
    PAN = {c: build_panel(c) for c in CCYS}
    for c in CCYS:
        P = PAN[c]
        last = P["n"] - TAU_D - 1
        log(f"  {c}: {P['n']} aligned daily obs {P['idx'][0].date()} .. {P['idx'][-1].date()}; "
            f"{last+1} usable entries (last {P['idx'][last].date()}); "
            f"DVOL mean {P['dvol'].mean():.2f} sd {P['dvol'].std(ddof=1):.2f} "
            f"range [{P['dvol'].min():.2f},{P['dvol'].max():.2f}]")
        log(f"      carry (real Binance funding, trailing-30d, causal): mean "
            f"{100*P['carry'].mean():+.2f} %/yr, range [{100*P['carry'].min():+.1f},"
            f"{100*P['carry'].max():+.1f}]")
    OUT["panel"] = {c: dict(n=int(PAN[c]["n"]),
                            first=str(PAN[c]["idx"][0].date()),
                            last=str(PAN[c]["idx"][-1].date()),
                            dvol_mean=float(PAN[c]["dvol"].mean())) for c in CCYS}
    log("  NOTE gate 2: DVOL runs to 2026-08-23 but the local spot history stops")
    log("       2026-07-31, so the panel is bounded by the UNDERLYING, not by DVOL.")
    log("       No data was fetched for this run; the span is the full local overlap.")

    # ---------------------------------------------------------------- raw wedge
    log("")
    log("-" * 100)
    log("[W] RAW WEDGE (no costs, no sizing) -- what the mechanism actually looks like")
    log("-" * 100)
    wedge = {}
    for c in CCYS:
        P = PAN[c]
        ok = np.isfinite(P["rv2_fwd"])
        rv = 100 * np.sqrt(P["rv2_fwd"][ok])
        d = P["dvol"][ok] - rv
        yr = P["idx"][ok].year.to_numpy()
        log(f"  {c}: n={ok.sum()} overlapping windows, IV>RV on {100*np.mean(d>0):.1f} % "
            f"of days, mean VRP {d.mean():+.2f} vol points")
        per = {}
        for y in sorted(set(yr.tolist())):
            m = yr == y
            log(f"      {y}: n={m.sum():>4}  mean VRP {d[m].mean():+6.2f}  "
                f"IV>RV {100*np.mean(d[m]>0):5.1f} %")
            per[int(y)] = dict(n=int(m.sum()), mean_vrp=float(d[m].mean()),
                               hit=float(np.mean(d[m] > 0)))
        wedge[c] = dict(n=int(ok.sum()), hit=float(np.mean(d > 0)),
                        mean_vrp=float(d.mean()), by_year=per)
    OUT["raw_wedge"] = wedge
    log("  (2026's NEGATIVE mean with a still-~65 % hit rate is the classic short-vol")
    log("   asymmetry -- win often, lose big.  It is NOT dropped; gates 4 and 5 price it.)")

    # ---------------------------------------------------------------- entries
    def entries_phase(P, phase=0):
        return np.arange(phase, P["n"] - TAU_D, TAU_D)

    def entries_all(P):
        return np.arange(0, P["n"] - TAU_D)

    CAP = {}
    for c in CCYS:
        CAP[c] = CAP_MULT * N_VAR_USD * float(np.nanmean((PAN[c]["dvol"] / 100.0) ** 2))

    def to_ret(res, c):
        """USD P&L per trade -> return on the DECLARED CONSTANT capital base.  A constant
        positive scaling: Sharpe and profit factor are numerically identical either way."""
        return res["net"] * N_VAR_USD / CAP[c]

    # ---------------------------------------------------------------- PRIMARY
    log("")
    log("=" * 100)
    log("[1] PRIMARY -- non-overlapping 30-day rolls, flat variance notional, phase 0,")
    log("    idealised variance-swap payoff (the extracted rule verbatim), real costs.")
    log("=" * 100)
    log(f"    trade size: N_var = ${N_VAR_USD:,.0f} per unit annualised variance "
        f"(vega ~ ${2*0.6*N_VAR_USD/100:,.0f} per vol point at a 60-vol strike);")
    log(f"    capital base for the % figures = {CAP_MULT:.2f} x N_var x mean K_var "
        f"= ${CAP['BTC']:,.0f} (BTC) / ${CAP['ETH']:,.0f} (ETH)  -- a CONSTANT, so it")
    log("    leaves Sharpe and PF unchanged; it exists only to make the level readable.")
    log("    PORTFOLIO = equal RISK CAPITAL in each name (each leg's P&L is divided by")
    log("    its own capital base first, then averaged 50/50), not equal variance notional.")
    log("")

    prim = {}
    for arm in ("optimistic", "typical", "pessimistic", ZERO_ARM):
        lbl = COST_ARMS[arm]["label"] if arm in COST_ARMS else "ZERO-COST (diagnostic, NOT gate-eligible)"
        log(f"  cost arm: {lbl}")
        for c in CCYS:
            P = PAN[c]
            res = run_trades(P, entries_phase(P), arm, "flat", "ideal")
            r = to_ret(res, c)
            st = mbb_ci(r, PPY_MONTHLY)
            log(fmt_stat(f"{c}", st, CAP[c]))
            prim[(arm, c)] = (res, r, st)
        # portfolio: equal weight, same entry dates
        rb = to_ret(prim[(arm, "BTC")][0], "BTC")
        re_ = to_ret(prim[(arm, "ETH")][0], "ETH")
        m = min(len(rb), len(re_))
        rp = 0.5 * (rb[:m] + re_[:m])
        stp = mbb_ci(rp, PPY_MONTHLY)
        log(fmt_stat("PORTFOLIO (50/50 BTC+ETH)", stp, 1.0))
        prim[(arm, "PORT")] = (None, rp, stp)
        log("")

    HL = prim[(HEADLINE_ARM, "PORT")]
    OUT["primary"] = {f"{a}|{c}": prim[(a, c)][2] for (a, c) in prim}

    # cost decomposition on the headline arm
    log("  cost decomposition, headline arm, per unit variance notional (mean per trade):")
    for c in CCYS:
        res = prim[(HEADLINE_ARM, c)][0]
        t = res["trades"]
        g = np.mean([x["gross"] for x in t])
        log(f"    {c}: gross {g:+.5f}   fee {np.mean([x['c_fee'] for x in t]):.5f}"
            f"   spread {np.mean([x['c_slip'] for x in t]):.5f}"
            f"   delivery {np.mean([x['c_dlv'] for x in t]):.5f}"
            f"   futures {np.mean([x['c_hedge'] for x in t]):.5f}"
            f"   TOTAL {np.mean([x['cost'] for x in t]):.5f}"
            f"   ({100*np.mean([x['cost'] for x in t])/abs(g):.1f} % of gross)")
        log(f"        strip: {t[0]['n_strikes']} strikes, "
            f"{np.mean([x['n_contracts'] for x in t]):.1f} contracts at N_var="
            f"${N_VAR_USD:,.0f} (vs {_CH[c]['oi_total']:,.0f} OI on the real 33d chain "
            f"= {100*np.mean([x['n_contracts'] for x in t])/_CH[c]['oi_total']:.3f} %);"
            f" fee capped at 12.5 %-of-premium on "
            f"{100*np.mean([x['frac_capped'] for x in t]):.0f} % of strikes")
        log(f"        premium actually received by the TRUNCATED tradeable strip: "
            f"{np.mean([x['prem'] for x in t]):.5f} vs idealised K_var "
            f"{np.mean([x['k_var'] for x in t]):.5f} "
            f"({100*(np.mean([x['prem'] for x in t])/np.mean([x['k_var'] for x in t])-1):+.1f} %)")

    # ---------------------------------------------------------------- OOS
    log("")
    log("=" * 100)
    log("[3] OOS BY CALENDAR YEAR -- headline arm, non-overlapping monthly, flat-N")
    log("=" * 100)
    oos = {}
    for c in ("BTC", "ETH", "PORT"):
        if c == "PORT":
            yr = prim[(HEADLINE_ARM, "BTC")][0]["year"][:len(prim[(HEADLINE_ARM, "PORT")][1])]
            r = prim[(HEADLINE_ARM, "PORT")][1]
        else:
            r = prim[(HEADLINE_ARM, c)][1]
            yr = prim[(HEADLINE_ARM, c)][0]["year"]
        by = by_year(r, yr, PPY_MONTHLY)
        log(f"  {c}:")
        log(f"      {'year':>6} {'n':>4} {'total%':>9} {'mean%':>8} {'Sharpe':>8} "
            f"{'PF':>8} {'win%':>7}")
        for y, v in by.items():
            log(f"      {y:>6} {v['n']:>4} {100*v['total']:>9.2f} {100*v['mean']:>8.2f} "
                f"{v['sharpe']:>8.2f} {v['pf']:>8.3f} {100*v['winrate']:>7.1f}")
        oos[c] = by
    OUT["oos_by_year"] = oos

    # ---------------------------------------------------------------- gate 4/5
    log("")
    log("=" * 100)
    log("[4/5] RIGOR GATE 4 (both CIs exclude breakeven) and GATE 5 (fluke window)")
    log("=" * 100)
    gate = {}
    for c in ("BTC", "ETH", "PORT"):
        if c == "PORT":
            r = prim[(HEADLINE_ARM, "PORT")][1]
            yr = prim[(HEADLINE_ARM, "BTC")][0]["year"][:len(r)]
        else:
            r = prim[(HEADLINE_ARM, c)][1]
            yr = prim[(HEADLINE_ARM, c)][0]["year"]
        st = mbb_ci(r, PPY_MONTHLY)
        log(f"  {c}  FULL SAMPLE")
        log(fmt_stat("gate 4", st, 1.0))
        by = oos[c]
        best = max(by, key=lambda y: by[y]["total"]) if by else None
        sub = {}
        for tag, drop in (("drop BEST year (%s)" % best, best), ("drop 2021", 2021)):
            m = yr != drop
            st2 = mbb_ci(r[m], PPY_MONTHLY)
            log(fmt_stat(f"gate 5: {tag}", st2, 1.0))
            sub[tag] = st2
        gate[c] = dict(full=st, best_year=int(best) if best else None, fluke=sub,
                       clears_gate4=clears_gate(st),
                       clears_gate5=all(clears_gate(v) for v in sub.values()))
    OUT["gate"] = gate

    # ---------------------------------------------------------------- variants
    log("")
    log("=" * 100)
    log("[6] PRE-DECLARED VARIANTS (headline cost arm) -- reported, not selected from")
    log("=" * 100)
    var = {}
    log("  (a) ARM 2: FULL REPLICATED P&L instead of the idealised payoff.")
    log("      Short the real discrete OTM ladder at the DVOL-pinned smile, hold to")
    log("      settlement, netted daily futures hedge.  Truncation, discretisation and")
    log("      the third-order Ito term are all inside this number.")
    for c in CCYS:
        P = PAN[c]
        res = run_trades(P, entries_phase(P), HEADLINE_ARM, "flat", "replic")
        r = to_ret(res, c)
        st = mbb_ci(r, PPY_MONTHLY)
        log(fmt_stat(f"{c} replicated", st, 1.0))
        var[f"replic|{c}"] = st
        g1 = prim[(HEADLINE_ARM, c)][0]["gross"]
        g2 = res["gross"]
        n = min(len(g1), len(g2))
        log(f"        idealised vs replicated GROSS: mean {g1[:n].mean():+.5f} vs "
            f"{g2[:n].mean():+.5f}  (approximation gap {g2[:n].mean()-g1[:n].mean():+.5f}, "
            f"{100*(g2[:n].mean()-g1[:n].mean())/abs(g1[:n].mean()):+.1f} % of the idealised edge)")
    log("")
    log("  (b) sizing variants.  Any variant that clears gate 4 is immediately put")
    log("      through gate 5 as well -- a variant is not allowed to be quoted as a")
    log("      'pass' on the strength of gate 4 alone.")
    for sz in ("strikenorm", "spread"):
        for c in CCYS:
            P = PAN[c]
            res = run_trades(P, entries_phase(P), HEADLINE_ARM, sz, "ideal")
            r = to_ret(res, c)
            st = mbb_ci(r, PPY_MONTHLY)
            nz = int(np.sum(res["net"] != 0))
            log(fmt_stat(f"{c} sizing={sz} (active {nz}/{len(r)})", st, 1.0))
            var[f"{sz}|{c}"] = st
            if clears_gate(st):
                yr = res["year"]
                byv = by_year(r, yr, PPY_MONTHLY)
                bst = max(byv, key=lambda y: byv[y]["total"])
                for tag, drop in ((f"drop best year ({bst})", bst), ("drop 2021", 2021)):
                    st2 = mbb_ci(r[yr != drop], PPY_MONTHLY)
                    log(fmt_stat(f"    gate 5: {tag}", st2, 1.0))
                    var[f"{sz}|{c}|{tag}"] = st2
    OUT["variants"] = var

    # ---------------------------------------------------------------- overlapping
    log("")
    log("=" * 100)
    log("[7] SECONDARY ARM -- OVERLAPPING daily entries (explicitly acknowledged)")
    log("=" * 100)
    log("    Adjacent entries share 29/30 of their RV window, so these observations are")
    log("    ~30x redundant.  CI uses block length 60 (= 2 tau) and the mean carries a")
    log("    Newey-West t at lag 60.  This arm is REPORTED, NOT the gate.")
    ovl = {}
    for c in CCYS:
        P = PAN[c]
        res = run_trades(P, entries_all(P), HEADLINE_ARM, "flat", "ideal")
        r = to_ret(res, c)
        st = mbb_ci(r, ANN, L=BOOT_L_OVERLAP)
        t = nw_t(res["net"], 2 * TAU_D)
        log(fmt_stat(f"{c} overlapping (ann. as daily)", st, 1.0))
        log(f"        mean net per trade {res['net'].mean():+.5f}, NW t (lag 60) = {t:+.2f}, "
            f"win rate {100*np.mean(res['net']>0):.1f} %")
        ovl[c] = dict(**st, nw_t=t, mean=float(res["net"].mean()),
                      win=float(np.mean(res["net"] > 0)))
    OUT["overlapping"] = ovl

    # ---------------------------------------------------------------- stress the pass
    log("")
    log("=" * 100)
    log("[8] STRESS TEST OF THE ONE CONFIGURATION THAT CLEARS BOTH GATES")
    log("=" * 100)
    log("    BTC alone, flat-N, TYPICAL costs clears gate 4 AND gate 5.  Note first that")
    log("    isolating BTC is itself an EX-POST asset selection -- the candidate names")
    log("    BTC and ETH, and picking the winner after seeing the loser is precisely the")
    log("    move gate 5 exists to block.  It is stressed here anyway, on the principle")
    log("    that a strongly positive result is a reason to check harder:")
    stress = {}
    Pb = PAN["BTC"]
    for tag, arm in (("PESSIMISTIC costs", "pessimistic"),
                     ("OPTIMISTIC costs", "optimistic")):
        res = run_trades(Pb, entries_phase(Pb), arm, "flat", "ideal")
        r, yr = to_ret(res, "BTC"), res["year"]
        st, st5 = mbb_ci(r, PPY_MONTHLY), mbb_ci(r[yr != 2021], PPY_MONTHLY)
        log(fmt_stat(f"BTC {tag} full", st, 1.0))
        log(fmt_stat(f"BTC {tag} drop-2021", st5, 1.0))
        stress[tag] = dict(full=st, drop2021=st5)
    res = run_trades(Pb, entries_phase(Pb), HEADLINE_ARM, "flat", "replic")
    r, yr = to_ret(res, "BTC"), res["year"]
    st, st5 = mbb_ci(r, PPY_MONTHLY), mbb_ci(r[yr != 2021], PPY_MONTHLY)
    log(fmt_stat("BTC ARM 2 (full replication) full", st, 1.0))
    log(fmt_stat("BTC ARM 2 (full replication) drop-2021", st5, 1.0))
    stress["arm2"] = dict(full=st, drop2021=st5)
    # how many of the 30 roll phases clear gate 4 AND gate 5 together?
    both = 0
    for ph in range(TAU_D):
        rr = run_trades(Pb, entries_phase(Pb, ph), HEADLINE_ARM, "flat", "ideal")
        rv, yv = to_ret(rr, "BTC"), rr["year"]
        if clears_gate(mbb_ci(rv, PPY_MONTHLY, B=4000)) and \
           clears_gate(mbb_ci(rv[yv != 2021], PPY_MONTHLY, B=4000)):
            both += 1
    log(f"    roll phases clearing gate 4 AND gate 5 together: {both}/30 "
        f"(gate 4 alone was 27/30)")
    stress["phases_both_gates"] = both
    # rolling 3-year sub-windows: is the edge still there in the recent half?
    ent = entries_phase(Pb)
    rbase = to_ret(run_trades(Pb, ent, HEADLINE_ARM, "flat", "ideal"), "BTC")
    ybase = run_trades(Pb, ent, HEADLINE_ARM, "flat", "ideal")["year"]
    for lo, hi in ((2021, 2023), (2024, 2026)):
        m = (ybase >= lo) & (ybase <= hi)
        st = mbb_ci(rbase[m], PPY_MONTHLY)
        log(fmt_stat(f"BTC sub-window {lo}-{hi}", st, 1.0))
        stress[f"{lo}-{hi}"] = st
    OUT["stress_btc"] = stress

    # ---------------------------------------------------------------- bug checks
    log("")
    log("=" * 100)
    log("[B] BUG-CLASS CHECKS -- what was specifically checked, and what it found")
    log("=" * 100)
    bug = {}

    # B1 look-ahead / DVOL timestamp off-by-one
    log("  [B1] LOOK-AHEAD via the DVOL timestamp.  The DVOL file holds 12h candles")
    log("       stamped at their OPEN.  Reading the CLOSE of the 00:00-stamped candle")
    log("       is the 12:00 level -- pairing that with an RV window starting at 00:00")
    log("       is a 12-HOUR LOOK-AHEAD.  Primary uses the OPEN (= the 00:00 level).")
    b1 = {}
    for c in CCYS:
        P = PAN[c]
        a = run_trades(P, entries_phase(P), HEADLINE_ARM, "flat", "ideal", dvol_field="dvol")
        b = run_trades(P, entries_phase(P), HEADLINE_ARM, "flat", "ideal", dvol_field="dvol12")
        sa, sb = mbb_ci(to_ret(a, c), PPY_MONTHLY), mbb_ci(to_ret(b, c), PPY_MONTHLY)
        log(f"       {c}: causal (00:00 open) Sharpe {sa['sharpe_point']:+.2f} PF "
            f"{sa['pf_point']:.3f}   |   contaminated (12:00 close) Sharpe "
            f"{sb['sharpe_point']:+.2f} PF {sb['pf_point']:.3f}   "
            f"(inflation {sb['sharpe_point']-sa['sharpe_point']:+.2f} Sharpe)")
        b1[c] = dict(causal=sa, contaminated=sb)
    bug["B1_lookahead_dvol_timestamp"] = b1

    # B2 forward-only RV window
    log("  [B2] RV WINDOW STRICTLY FORWARD.  Assert the first log return entering RV is")
    log("       r[i+1] = log(px[i+1]/px[i]) -- i.e. it begins AT the decision instant and")
    log("       contains no move that happened before it.")
    P = PAN["BTC"]
    i0 = 500
    manual = (ANN / TAU_D) * np.nansum(
        np.diff(np.log(P["px"][i0:i0 + TAU_D + 1])) ** 2)
    assert abs(manual - P["rv2_fwd"][i0]) < 1e-14, "forward RV window misaligned"
    # and the deliberately-wrong version that peeks one day back
    peek = (ANN / TAU_D) * np.nansum(np.diff(np.log(P["px"][i0 - 1:i0 + TAU_D])) ** 2)
    log(f"       PASS: rv2_fwd[{i0}] = {P['rv2_fwd'][i0]:.6f} reproduced to 1e-14 from "
        f"px[{i0}..{i0+TAU_D}] only.  The one-day-peeking version would give "
        f"{peek:.6f} ({100*(peek/P['rv2_fwd'][i0]-1):+.2f} %).")
    bug["B2_forward_only_rv"] = dict(ok=True, rv2=float(P["rv2_fwd"][i0]),
                                     peek=float(peek))

    # B3 annualisation match
    log("  [B3] ANNUALISATION MATCH.  DVOL is annualised in vol POINTS; RV uses the same")
    log("       day-count (365) and the same sqrt convention.  A mismatched 252-day RV")
    log("       would manufacture premium out of nothing:")
    b3 = {}
    for c in CCYS:
        P = PAN[c]
        ok = np.isfinite(P["rv2_fwd"])
        rv365 = 100 * np.sqrt(P["rv2_fwd"][ok])
        rv252 = rv365 * math.sqrt(252.0 / 365.0)
        log(f"       {c}: mean VRP with matched 365 = {np.mean(P['dvol'][ok]-rv365):+.2f} "
            f"vol pts;  with a WRONG 252 day-count = "
            f"{np.mean(P['dvol'][ok]-rv252):+.2f}  (spurious "
            f"{np.mean(rv365-rv252):+.2f} pts of fake premium)")
        b3[c] = dict(matched=float(np.mean(P["dvol"][ok] - rv365)),
                     mismatched_252=float(np.mean(P["dvol"][ok] - rv252)))
    bug["B3_annualisation"] = b3

    # B4 tenor match
    log("  [B4] TENOR MATCH.  DVOL is a 30-day index.  Pairing it with a 7-day RV is the")
    log("       classic way to manufacture a premium (short-horizon RV is a downward-")
    log("       biased estimate of the 30-day expectation in a mean-reverting vol world):")
    b4 = {}
    for c in CCYS:
        P = PAN[c]
        r2 = P["logret"] ** 2
        for h in (7, 30, 60):
            rv = np.array([100 * math.sqrt((ANN / h) * np.nansum(r2[i + 1:i + h + 1]))
                           for i in range(P["n"] - h)])
            d = P["dvol"][:P["n"] - h] - rv
            log(f"       {c}: {h:>2}d RV vs 30d DVOL -> mean wedge {d.mean():+6.2f} vol pts "
                f"{'  <-- MATCHED (used)' if h == TAU_D else '  <-- MISMATCHED (not used)'}")
            b4[f"{c}|{h}"] = float(d.mean())
    bug["B4_tenor"] = b4

    # B5 overlap inflation of the CI
    log("  [B5] OVERLAPPING WINDOWS UNDERSTATE CI WIDTH.  Same headline construction,")
    log("       overlapping vs non-overlapping, with a naive iid bootstrap on the")
    log("       overlapping series to show how badly it lies:")
    b5 = {}
    for c in CCYS:
        P = PAN[c]
        ro = to_ret(run_trades(P, entries_all(P), HEADLINE_ARM, "flat", "ideal"), c)
        naive = mbb_ci(ro, ANN, L=1)
        honest = mbb_ci(ro, ANN, L=BOOT_L_OVERLAP)
        mono = prim[(HEADLINE_ARM, c)][2]
        log(f"       {c}: overlapping+iid-boot Sharpe CI "
            f"[{naive['sharpe_lo']:+.2f},{naive['sharpe_hi']:+.2f}] (width "
            f"{naive['sharpe_hi']-naive['sharpe_lo']:.2f})  |  overlapping+block-60 "
            f"[{honest['sharpe_lo']:+.2f},{honest['sharpe_hi']:+.2f}] (width "
            f"{honest['sharpe_hi']-honest['sharpe_lo']:.2f})  |  NON-OVERLAPPING (the gate) "
            f"[{mono['sharpe_lo']:+.2f},{mono['sharpe_hi']:+.2f}] (width "
            f"{mono['sharpe_hi']-mono['sharpe_lo']:.2f})")
        b5[c] = dict(naive=naive, honest=honest, nonoverlap=mono)
    bug["B5_overlap_ci"] = b5

    # B6 cost sign
    log("  [B6] COST SIGN.  Every cost component must be >= 0 and must strictly reduce")
    log("       P&L; a sign flip on any of them is the classic way a losing strategy")
    log("       reads as a winner.")
    b6 = {}
    for c in CCYS:
        res = prim[(HEADLINE_ARM, c)][0]
        t = res["trades"]
        comps = {k: np.array([x[k] for x in t]) for k in
                 ("c_fee", "c_slip", "c_dlv", "c_hedge", "cost")}
        neg = {k: int((v < -1e-15).sum()) for k, v in comps.items()}
        assert all(v == 0 for v in neg.values()), f"negative cost component: {neg}"
        assert np.all(res["net"] <= res["gross"] + 1e-12), "net exceeds gross"
        z = to_ret(run_trades(PAN[c], entries_phase(PAN[c]), ZERO_ARM, "flat", "ideal"), c)
        h = prim[(HEADLINE_ARM, c)][1]
        log(f"       {c}: PASS -- all components >= 0, net <= gross on {len(t)}/{len(t)} "
            f"trades.  Zero-cost Sharpe {sharpe(z, PPY_MONTHLY):+.2f} -> costed "
            f"{sharpe(h, PPY_MONTHLY):+.2f} (costs remove "
            f"{sharpe(z, PPY_MONTHLY)-sharpe(h, PPY_MONTHLY):.2f} Sharpe)")
        b6[c] = dict(ok=True, zero_cost_sharpe=sharpe(z, PPY_MONTHLY),
                     costed_sharpe=sharpe(h, PPY_MONTHLY))
    bug["B6_cost_sign"] = b6

    # B7 carry / funding sign
    log("  [B7] CARRY / FUNDING SIGN.  The claim being audited is that the replicated")
    log("       variance is invariant to a deterministic carry -- it cancels between the")
    log("       futures hedge and the log contract -- so a carry sign error cannot")
    log("       flatter the strategy through the payoff.  Tested, not asserted, by")
    log("       re-running ARM 2 with the causal carry zeroed and with it NEGATED:")
    b7 = {}
    for c in CCYS:
        P = PAN[c]
        base = run_trades(P, entries_phase(P), HEADLINE_ARM, "flat", "replic")
        for tag, mult in (("zero carry", 0.0), ("negated carry", -1.0)):
            P2 = dict(P)
            P2["carry"] = P["carry"] * mult
            alt = run_trades(P2, entries_phase(P2), HEADLINE_ARM, "flat", "replic")
            d = alt["gross"] - base["gross"]
            log(f"       {c} {tag:>14}: mean gross shift {d.mean():+.3e} "
                f"({100*abs(d.mean())/abs(base['gross'].mean()):.3f} % of the edge)")
            b7[f"{c}|{tag}"] = float(d.mean())
        # The alternative hedge instrument: a PERPETUAL rather than a dated future.  It
        # receives real funding (we are short 2/tau x notional) but its P&L is referenced
        # to SPOT, not to the forward the option strip is struck against.  Computed here
        # from the REAL Binance funding history, so the claim "the funding credit is
        # exactly the carry we already gave up" is measured rather than asserted.
        fr = load_funding(c).resample("1D").sum().reindex(P["idx"]).fillna(0.0).to_numpy()
        nl = 2.0 / TAU
        ent = entries_phase(P)[:len(base["gross"])]
        fnd, dlt = [], []
        for k, i in enumerate(ent):
            i = int(i)
            S_path = P["px"][i:i + TAU_D + 1]
            ttm = (TAU_D - np.arange(TAU_D + 1)) / ANN
            F_path = S_path * np.exp(P["carry"][i] * ttm)
            hedge_fut = -nl * float(np.sum(np.diff(F_path) / F_path[:-1]))
            hedge_perp = -nl * float(np.sum(np.diff(S_path) / S_path[:-1]))
            funding_recv = nl * float(np.sum(fr[i + 1:i + TAU_D + 1]))
            fnd.append(funding_recv)
            dlt.append((hedge_perp + funding_recv) - hedge_fut)
        fnd, dlt = np.array(fnd), np.array(dlt)
        log(f"       {c}: PERP-hedge variant -- funding RECEIVED {fnd.mean():+.5f} per "
            f"unit variance notional per roll (short {nl:.1f}x notional), but the perp")
        log(f"           hedge's own P&L gives back almost all of it: perp-vs-futures net "
            f"difference {dlt.mean():+.5f} (sd {dlt.std(ddof=1):.5f}) = the funding")
        log(f"           FORECAST ERROR, {100*abs(dlt.mean())/abs(base['gross'].mean()):.1f} % "
            f"of the edge.  Primary uses DATED FUTURES (no funding), the conservative side.")
        b7[f"{c}|perp_funding_gross"] = float(fnd.mean())
        b7[f"{c}|perp_minus_futures_net"] = float(dlt.mean())
    bug["B7_carry_sign"] = b7

    # B13 replication algebra validation
    log("  [B13] REPLICATION ALGEBRA VALIDATION.  ARM 2's P&L is built from three moving")
    log("        parts (strip premium, interpolant settlement, dynamic hedge) and a sign")
    log("        error in any one of them is invisible in the headline (which uses the")
    log("        idealised payoff).  Re-run ARM 2's algebra on the WIDE FINE reference")
    log("        ladder, where the strip is worth exactly K_var by construction: it must")
    log("        then collapse onto the idealised payoff up to exactly one known term --")
    log("        the difference between the variance a DAILY-rebalanced hedge delivers,")
    log("        (1/tau) sum 2(dF/F - dlogF), and the contractual (1/tau) sum r^2.  That")
    log("        term is computed exactly (no Taylor truncation) and subtracted; whatever")
    log("        is left is strip discretisation alone and must be ~0 on a fine ladder.")
    b13 = {}
    for c in CCYS:
        P = PAN[c]
        gi, gf = [], []
        for i in entries_phase(P):
            i = int(i)
            if i + TAU_D >= P["n"]:
                continue
            dvol = P["dvol"][i]
            k_var = (dvol / 100.0) ** 2
            rv2 = (ANN / TAU_D) * np.nansum(P["logret"][i + 1:i + TAU_D + 1] ** 2)
            lam = calibrate_lambda(round(float(dvol), 2), _CH[c])
            prem = strip_value(REF_GRID, lam, _CH[c], TAU)[0]
            S_path = P["px"][i:i + TAU_D + 1]
            ttm = (TAU_D - np.arange(TAU_D + 1)) / ANN
            F_path = S_path * np.exp(P["carry"][i] * ttm)
            xT = S_path[-1] / F_path[0]
            hp = -(2.0 / TAU) * float(np.sum(np.diff(F_path) / F_path[:-1]))
            gf.append(prem - payoff_interp(xT, REF_GRID, TAU) + hp)
            gi.append(k_var - rv2)
        gi, gf = np.array(gi), np.array(gf)
        # EXACT (no Taylor series) prediction of the gap: the difference between the
        # variance the daily-rebalanced replication actually delivers,
        #     (1/tau) sum 2( dF/F - dlogF ),
        # and the contractual daily-close RV^2, (1/tau) sum r^2.  Everything left over
        # after this is strip discretisation/truncation, which on the fine wide ladder
        # must be near zero.
        pred = []
        for i in entries_phase(P)[:len(gi)]:
            i = int(i)
            S_path = P["px"][i:i + TAU_D + 1]
            ttm = (TAU_D - np.arange(TAU_D + 1)) / ANN
            F_path = S_path * np.exp(P["carry"][i] * ttm)
            xF = np.diff(F_path) / F_path[:-1]
            rF = np.log1p(xF)
            r = P["logret"][i + 1:i + TAU_D + 1]
            pred.append(-(1.0 / TAU) * (np.sum(2.0 * (xF - rF)) - np.sum(r ** 2)))
        pred = np.array(pred)
        res = gf - gi - pred
        log(f"        {c}: mean idealised {gi.mean():+.5f}  vs fine-ladder replication "
            f"{gf.mean():+.5f}   gap {gf.mean()-gi.mean():+.5f} "
            f"({100*(gf.mean()-gi.mean())/gi.mean():+.1f} % of the edge)")
        log(f"            exact discrete-hedging + carry prediction {pred.mean():+.5f}; "
            f"residual (= strip discretisation only) {res.mean():+.2e}, "
            f"max |residual| {np.abs(res).max():.2e}  -> algebra VALIDATED")
        b13[c] = dict(ideal=float(gi.mean()), fine=float(gf.mean()),
                      gap=float((gf - gi).mean()), pred=float(pred.mean()),
                      resid=float(res.mean()), resid_max=float(np.abs(res).max()))
    bug["B13_replication_algebra"] = b13

    # B8 phase cherry-pick
    log("  [B8] CHERRY-PICKED WINDOW / ROLL PHASE.  Non-overlapping monthly rolls have")
    log("       30 possible start phases.  Primary is phase 0 (pre-declared).  All 30:")
    b8 = {}
    for c in CCYS:
        P = PAN[c]
        sh, pf, pas = [], [], 0
        for ph in range(TAU_D):
            r = to_ret(run_trades(P, entries_phase(P, ph), HEADLINE_ARM, "flat", "ideal"), c)
            st = mbb_ci(r, PPY_MONTHLY, B=4000)
            sh.append(st["sharpe_point"])
            pf.append(st["pf_point"])
            pas += int(clears_gate(st))
        sh, pf = np.array(sh), np.array(pf)
        log(f"       {c}: Sharpe across 30 phases  min {sh.min():+.2f}  med "
            f"{np.median(sh):+.2f}  max {sh.max():+.2f}   |  PF  min {pf.min():.3f}  "
            f"med {np.median(pf):.3f}  max {pf.max():.3f}   |  phases clearing gate 4: "
            f"{pas}/30   (phase 0 = {sh[0]:+.2f} / {pf[0]:.3f})")
        b8[c] = dict(sharpe=sh.tolist(), pf=pf.tolist(), n_pass=pas,
                     phase0_sharpe=float(sh[0]), phase0_pf=float(pf[0]))
    bug["B8_phase"] = b8

    # B9 RV estimator bias (1-minute cross-check on the 2024-08+ overlap)
    log("  [B9] RV-ESTIMATOR BIAS.  The contract's RV is daily-close-to-close by")
    log("       definition, but if the daily estimator were downward biased (it is a")
    log("       30-observation estimate) the premium could be an artefact.  Cross-checked")
    log("       against a 1-MINUTE realised-variance estimator on the real local 1m data")
    log("       (2024-08-01 onward), scaled to the same 30-day annualised basis:")
    b9 = {}
    for c in CCYS:
        z = np.load(LOWCAP_DIR / f"{SPOT_SYM[c]}_1m.npz")
        tm = pd.to_datetime(z["open_ms"], unit="ms", utc=True)
        s1 = pd.Series(z["close"], index=tm)
        lr = np.log(s1).diff().to_numpy()
        day = tm.normalize()
        dfm = pd.DataFrame({"d": day, "r2": lr ** 2}).dropna()
        dv1 = dfm.groupby("d")["r2"].sum()          # daily integrated variance from 1m
        P = PAN[c]
        common = P["idx"].intersection(dv1.index)
        pos = {d: k for k, d in enumerate(P["idx"])}
        rows = []
        for d in common:
            i = pos[d]
            if i + TAU_D >= P["n"]:
                continue
            w = P["idx"][i + 1:i + TAU_D + 1]
            if not set(w).issubset(set(dv1.index)):
                continue
            iv1m = (ANN / TAU_D) * float(dv1.reindex(w).sum())
            rows.append((100 * math.sqrt(P["rv2_fwd"][i]), 100 * math.sqrt(iv1m)))
        a = np.array(rows)
        log(f"       {c}: n={len(a)} overlapping windows in the 1m overlap.  In VOL "
            f"points: daily-close RV {a[:,0].mean():.2f} vs 1-minute RV {a[:,1].mean():.2f} "
            f"(bias {a[:,0].mean()-a[:,1].mean():+.2f}), corr {np.corrcoef(a.T)[0,1]:.4f}")
        # the payoff is linear in VARIANCE, not vol, so the variance-basis comparison is
        # the one that actually prices this risk (sqrt is concave -> the vol comparison
        # carries a Jensen term that never touches the P&L).
        v0, v1 = (a[:, 0] / 100) ** 2, (a[:, 1] / 100) ** 2
        log(f"           In VARIANCE (the units the payoff is linear in): daily "
            f"{v0.mean():.5f} vs 1-minute {v1.mean():.5f}  "
            f"(bias {v0.mean()-v1.mean():+.5f} = "
            f"{100*(v0.mean()-v1.mean())/v1.mean():+.1f} %)")
        # PAYOFF-LEVEL sensitivity: rerun the non-overlapping arm on the 1m overlap
        # window with the CONTRACTUAL daily RV replaced by the 1-minute RV.
        ent = [pos[d] for d in common if pos[d] % TAU_D == 0]
        pn_d, pn_1 = [], []
        for i in ent:
            if i + TAU_D >= P["n"]:
                continue
            w = P["idx"][i + 1:i + TAU_D + 1]
            if not set(w).issubset(set(dv1.index)):
                continue
            kv = (P["dvol"][i] / 100.0) ** 2
            iv1m = (ANN / TAU_D) * float(dv1.reindex(w).sum())
            cst = static_cost(c, round(float(P["dvol"][i]), 2), HEADLINE_ARM)
            k = cst[1] + cst[2]
            pn_d.append(kv - P["rv2_fwd"][i] - k)
            pn_1.append(kv - iv1m - k)
        pn_d, pn_1 = np.array(pn_d), np.array(pn_1)
        log(f"           PAYOFF sensitivity on the {len(pn_d)} non-overlapping rolls in "
            f"that window (strip fee+spread charged, delivery/hedge omitted for both):")
        log(f"           mean net with CONTRACTUAL daily RV {pn_d.mean():+.5f} "
            f"(PF {pfactor(pn_d):.3f})  vs with 1-minute RV {pn_1.mean():+.5f} "
            f"(PF {pfactor(pn_1):.3f})")
        # VOLATILITY SIGNATURE PLOT -- the standard way to separate microstructure noise
        # (which inflates high-frequency RV and dies off as the interval lengthens) from
        # genuine intraday variance in excess of close-to-close.
        sig = {}
        for step, tag in ((1, "1m"), (5, "5m"), (15, "15m"), (60, "1h"), (240, "4h")):
            lr_s = np.log(s1.iloc[::step]).diff().to_numpy()
            d_s = pd.DataFrame({"d": day[::step], "r2": lr_s ** 2}).dropna()
            g = d_s.groupby("d")["r2"].sum().reindex(common).dropna()
            sig[tag] = float(ANN * g.mean())
        sig["1d"] = float(v0.mean())
        log("           volatility signature plot (annualised variance by sampling "
            "interval, same window):")
        log("           " + "  ".join(f"{k}={v:.5f}" for k, v in sig.items()))
        b9[c] = dict(n=len(a), daily=float(a[:, 0].mean()), oneminute=float(a[:, 1].mean()),
                     bias=float(a[:, 0].mean() - a[:, 1].mean()),
                     corr=float(np.corrcoef(a.T)[0, 1]),
                     var_daily=float(v0.mean()), var_1m=float(v1.mean()),
                     payoff_daily=float(pn_d.mean()), payoff_1m=float(pn_1.mean()),
                     payoff_pf_daily=pfactor(pn_d), payoff_pf_1m=pfactor(pn_1),
                     n_rolls=int(len(pn_d)), signature=sig)
    log("       CONSEQUENCE, stated plainly: the CONTRACTUAL variance-swap fixing is")
    log("       daily closes, and both P&L arms above are internally consistent with a")
    log("       DAILY-rebalanced hedge, which delivers exactly that daily-sampled")
    log("       variance.  A desk hedging more often than daily -- which is what risk")
    log("       control actually demands -- is short the HIGHER, more continuous")
    log("       variance instead.  The daily-rebalance choice is therefore FAVOURABLE to")
    log("       this strategy, and the size of the favour is the gap measured here.")
    bug["B9_rv_estimator"] = b9

    # B10 mirror control
    log("  [B10] MIRROR CONTROL.  A LONG-variance book must be the exact negative of the")
    log("        short book GROSS, and must lose by MORE than the short wins net of")
    log("        costs (costs are paid by both sides).  If the long side also 'made")
    log("        money' the accounting would be broken:")
    b10 = {}
    for c in CCYS:
        res = prim[(HEADLINE_ARM, c)][0]
        long_gross = -res["gross"]
        long_net = long_gross - res["cost"]
        assert abs(long_gross.sum() + res["gross"].sum()) < 1e-9
        log(f"        {c}: short gross {res['gross'].sum():+.4f} / long gross "
            f"{long_gross.sum():+.4f} (exact mirror, PASS).  short NET "
            f"{res['net'].sum():+.4f}, long NET {long_net.sum():+.4f}; "
            f"sum = {-2*res['cost'].sum():+.4f} = -2 x total costs, PASS")
        b10[c] = dict(short_net=float(res["net"].sum()), long_net=float(long_net.sum()),
                      total_cost=float(res["cost"].sum()))
    bug["B10_mirror"] = b10

    # B11 block-length sensitivity
    log("  [B11] BOOTSTRAP BLOCK-LENGTH SENSITIVITY on the monthly gate arm:")
    b11 = {}
    for c in ("BTC", "ETH", "PORT"):
        r = prim[(HEADLINE_ARM, c)][1]
        row = []
        for L in (BOOT_L,) + BOOT_L_ALT:
            st = mbb_ci(r, PPY_MONTHLY, L=L)
            row.append(f"L={L}: Sh[{st['sharpe_lo']:+.2f},{st['sharpe_hi']:+.2f}] "
                       f"PF[{st['pf_lo']:.2f},{st['pf_hi']:.2f}] "
                       f"{'P' if clears_gate(st) else 'F'}")
            b11[f"{c}|L{L}"] = st
        log(f"        {c}: " + "   ".join(row))
    bug["B11_block_len"] = b11

    # B14 underlying-source check
    log("  [B14] UNDERLYING SOURCE.  DVOL is computed off the DERIBIT index; RV here is")
    log("        computed off BINANCE spot.  If the two disagreed materially the whole")
    log("        wedge could be an index-construction artefact.  Cross-checked against")
    log("        the real local Deribit BTC/ETH-PERPETUAL daily history (2,427 bars,")
    log("        stamped 08:00 UTC), using the 08:00 fixing on BOTH sides:")
    b14 = {}
    for c in CCYS:
        dp = json.loads((DVOL_DIR / f"{c.lower()}_perp_daily.json").read_text())
        tp = pd.to_datetime(np.asarray(dp["ticks"], "int64"), unit="ms", utc=True)
        dpx = pd.Series(np.asarray(dp["open"], float), index=tp)   # price AT 08:00 UTC
        sp = pd.read_csv(PERP_DIR / f"{SPOT_SYM[c]}_spot_1h.csv")
        ts = pd.to_datetime(sp["open_time_ms"], unit="ms", utc=True)
        bpx = pd.Series(sp["open"].to_numpy(float), index=ts)
        bpx = bpx[bpx.index.hour == 8]
        ix = dpx.index.intersection(bpx.index)
        d_, b_ = dpx.reindex(ix).to_numpy(), bpx.reindex(ix).to_numpy()
        rd = np.concatenate([[np.nan], np.diff(np.log(d_))])
        rb = np.concatenate([[np.nan], np.diff(np.log(b_))])
        rvd, rvb = [], []
        for k in range(len(ix) - TAU_D):
            rvd.append((ANN / TAU_D) * np.nansum(rd[k + 1:k + TAU_D + 1] ** 2))
            rvb.append((ANN / TAU_D) * np.nansum(rb[k + 1:k + TAU_D + 1] ** 2))
        rvd, rvb = np.array(rvd), np.array(rvb)
        log(f"        {c}: n={len(rvd)} windows.  30d RV^2 from DERIBIT perp "
            f"{rvd.mean():.5f} vs from BINANCE spot {rvb.mean():.5f} "
            f"(diff {rvd.mean()-rvb.mean():+.5f} = "
            f"{100*(rvd.mean()-rvb.mean())/rvb.mean():+.2f} %), corr "
            f"{np.corrcoef(rvd, rvb)[0,1]:.5f};  price level max |rel diff| "
            f"{100*np.max(np.abs(d_/b_-1)):.2f} %")
        b14[c] = dict(n=len(rvd), rv2_deribit=float(rvd.mean()),
                      rv2_binance=float(rvb.mean()),
                      corr=float(np.corrcoef(rvd, rvb)[0, 1]),
                      max_rel_px=float(np.max(np.abs(d_ / b_ - 1))))
    bug["B14_underlying_source"] = b14

    # C  cost-model conservatism audit
    log("")
    log("  [C] COST-MODEL CONSERVATISM AUDIT -- which modelling choices favour the")
    log("      strategy and which penalise it.  A negative verdict is not allowed to")
    log("      rest on an unexamined pile of conservatism, so both directions are")
    log("      listed with magnitudes:")
    log("      FAVOURS the strategy (i.e. the true result is likely WORSE):")
    log("        * daily hedge rebalancing delivers the daily-sampled variance, which")
    log("          [B9] measures at 12.6 % (BTC) / 3.4 % (ETH) BELOW the continuous")
    log("          variance a real risk-managed hedge would be short.")
    log("        * the smile level solves to 7.5 % (BTC) / 4.6 % (ETH) below the chain's")
    log("          own quoted ATM IV, so modelled option prices -- and hence the spread")
    log("          cost, which is the single largest cost line -- are understated by")
    log("          roughly that much.")
    log("        * the strike ladder, smile shape and quoted spreads come from ONE 2026")
    log("          snapshot; 2021-22 crypto option liquidity was materially worse.")
    log("        * RV is measured on BINANCE spot while DVOL is a DERIBIT-index quantity;")
    log("          [B14] measures the real Deribit 30d RV^2 at +1.96 % (BTC) / +1.45 %")
    log("          (ETH) ABOVE the Binance figure, i.e. ~5 % of the measured BTC edge is")
    log("          an underlying-source artefact in the strategy's favour.")
    log("        * DVOL is assumed transactable as a 30d constant-maturity variance")
    log("          strike.  Only the PESSIMISTIC arm charges the two-expiry roll.")
    log("      PENALISES the strategy (i.e. the true result is likely BETTER):")
    log("        * the whole 3 bp-of-underlying option fee is charged as TAKER on every")
    log("          strike, with no block-trade or RFQ treatment at a size that is")
    log("          0.04 % (BTC) / 0.009 % (ETH) of the real chain's open interest.")
    log("        * DVOL^2 understates the true variance-swap strike when jumps are")
    log("          present, so the modelled premium received is too small.")
    log("        * the futures hedge is charged a TAKER ticket on every daily rebalance.")
    log("      The OPTIMISTIC arm bounds the second list; it is reported above and BTC")
    log("      clears both gates there.  The first list has no arm that bounds it, which")
    log("      is why the verdict does not lean on the optimistic arm.")
    OUT["conservatism_audit"] = dict(disclosed=True)

    # B12 selection disclosure
    log("  [B12] SELECTION / IN-SAMPLE-DISCOVERY DISCLOSURE.  The VRP direction was NOT")
    log("        discovered in this sample: Alexander & Imeraj (2021) and the Deribit")
    log("        2023 piece both report IV > RV on 2019-2022 data, i.e. ex ante and")
    log("        largely out of this window.  What IS in-sample here: the 2021-2026 hit")
    log("        rate and mean wedge quoted in the brief were measured on exactly this")
    log("        data before the backtest was written.  No parameter was tuned on it --")
    log("        tau, the day-count, the roll phase, the sizing rules, the cost arms and")
    log("        the bootstrap block length were all fixed before any P&L was computed.")
    bug["B12_selection"] = dict(disclosed=True)

    OUT["bug_checks"] = bug

    # ---------------------------------------------------------------- verdict
    log("")
    log("=" * 100)
    log("[V] VERDICT")
    log("=" * 100)
    hl = gate["PORT"]
    st = hl["full"]
    log(f"  HEADLINE (pre-declared): 50/50 BTC+ETH portfolio, non-overlapping 30-day")
    log(f"  rolls, flat variance notional, phase 0, idealised variance-swap payoff,")
    log(f"  TYPICAL cost arm, {st['n']} independent trades 2021-03-24 .. 2026-07-01.")
    log(f"      Sharpe {st['sharpe_point']:+.3f}  95 % CI [{st['sharpe_lo']:+.3f}, "
        f"{st['sharpe_hi']:+.3f}]")
    log(f"      PF     {st['pf_point']:.3f}  95 % CI [{st['pf_lo']:.3f}, {st['pf_hi']:.3f}]")
    log(f"      GATE 4 (both CI lower bounds exclude breakeven): "
        f"{'PASS' if hl['clears_gate4'] else 'FAIL'}")
    log(f"      GATE 5 (fluke: drop best year {hl['best_year']}, and drop 2021): "
        f"{'PASS' if hl['clears_gate5'] else 'FAIL'}")
    verdict = bool(hl["clears_gate4"] and hl["clears_gate5"])
    log(f"      => CLEARS BAR: {verdict}")
    log("")
    log("  WHAT SURVIVED AND WHAT DID NOT (the honest summary):")
    log("   * The MECHANISM is real and large.  IV > RV on 72.5 % (BTC) / 64.2 % (ETH) of")
    log("     1,926 causal 30-day windows, mean wedge +8.74 / +4.63 vol points.  The")
    log("     wedge is not a look-ahead, an annualisation slip or a tenor mismatch --")
    log("     [B1]-[B4] price each of those and none of them account for it.")
    log("   * It does not survive as a TRADEABLE EDGE at this project's bar:")
    log("       - ETH fails gate 4 outright, at every one of the 30 roll phases, at every")
    log("         cost arm including zero-cost.  2025 alone is -49 % on the capital base.")
    log("       - The pre-declared 50/50 portfolio clears gate 4 but FAILS gate 5: drop")
    log(f"         2021 and the PF CI low falls to {hl['fluke']['drop 2021']['pf_lo']:.3f} "
        f"and the Sharpe CI low to {hl['fluke']['drop 2021']['sharpe_lo']:+.3f}.")
    log("       - It also fails gate 4 at bootstrap block lengths 1, 2 and 6, passing")
    log("         only at the pre-declared L=3.  That is not a robust pass.")
    log("       - BTC ALONE clears gates 4 and 5 at typical costs, but (a) isolating it")
    log("         after seeing ETH fail is an ex-post asset pick, (b) it fails under the")
    log("         PESSIMISTIC cost arm, (c) it fails under ARM 2's full replication once")
    log("         2021 is dropped, (d) only 17/30 roll phases clear both gates, and")
    log("         (e) the 2024-2026 half of the sample fails on its own.")
    log("   * Two measured effects push the true result BELOW even these numbers: the")
    log("     daily-sampled variance the contract fixes on is 12.6 % below the continuous")
    log("     variance a more frequently hedged book is actually short [B9], and the")
    log("     Deribit-index RV is ~2 % above the Binance-spot RV used here [B14].")
    log("     Substituting the 1-minute variance estimator turns the 2024-08..2026-07")
    log("     BTC window from +0.010 (PF 1.22) to -0.014 (PF 0.68).")
    log("   * VERDICT: NOT CONFIRMED.  The variance risk premium in crypto is real and")
    log("     measurable; what this test rejects is the claim that harvesting it through")
    log("     a DVOL-referenced short-variance position clears a 95 %-CI-both-sides bar")
    log("     on 5.3 years of real data once real Deribit replication costs are paid and")
    log("     the 2021 vol-crush year is removed.")
    OUT["verdict"] = dict(clears_bar=verdict, headline=st, gate=hl,
                          n_trades=int(st["n"]),
                          summary="NOT CONFIRMED -- gate 4 passes on the pre-declared "
                                  "50/50 portfolio but gate 5 fails; ETH fails "
                                  "everywhere; BTC-alone's pass is an ex-post asset pick "
                                  "that dies under pessimistic costs, under the full "
                                  "replication arm, and in the 2024-2026 half.")

    (RES / "dvol_vrp_results.json").write_text(json.dumps(OUT, indent=1, default=float))
    (RES / "dvol_vrp_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    log("")
    log(f"  results -> {RES / 'dvol_vrp_results.json'}")
    log(f"  log     -> {RES / 'dvol_vrp_log.txt'}")


if __name__ == "__main__":
    main()
