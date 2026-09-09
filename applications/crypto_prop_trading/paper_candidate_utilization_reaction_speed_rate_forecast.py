#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: Utilization Reaction-Speed Rate Forecast (fitted flow response)
================================================================================
Aave v3 / SparkLend / Compound v3 / Fluid / Euler v2 STABLECOIN venues, Ethereum mainnet.

ANGLE
-----
Aave/Compound-style lending-rate mechanics -- forecast-then-rotate rather than react.  A rotation
that acts on the rate a pool WILL have, instead of the rate it HAS, should beat the confirmed
reactive rate-rotation lead if (and only if) borrower/lender flow really does mean-revert
utilisation at a fitted, pool-specific speed.

SOURCES (only the qualitative empirical regularities are borrowed)
------------------------------------------------------------------
* PRIMARY -- Bertucci, Bertucci, Gontier Delaunay, Gueant, Lesbre, "Agents' Behavior and Interest
  Rate Model Optimization in DeFi Lending", Mathematical Finance (Wiley, 2025) / SSRN 4802776.
  The paper fits agent reaction functions (deposit / borrow flow responding to a rate deviation)
  on real Ethereum lending-market data.  What is used here: the regularity that flow responds to
  the prevailing rate at a POOL-SPECIFIC SPEED, so a utilisation shock partly mean-reverts within
  days.  Implemented as a per-venue causal OLS AR(1) on utilisation.
* SECONDARY, PRE-REGISTERED AS SECONDARY -- Baude, Challet, Muni Toke, "Optimal risk-aware interest
  rates for decentralized lending protocols", arXiv:2502.19862.  What is used here: the regularity
  that flow intensity depends on the CURRENT RATE GAP versus an external reference rate.
  Implemented as the same forecast machinery driven by (own supply rate - cross-venue median).

*** SIMPLIFICATION THAT MUST BE STATED (and is, in the results file) ***
    Neither paper's optimal-control / Riccati / deep-learning apparatus is implemented.  Bertucci
    et al. solve a protocol-side control problem for the IRM; Baude et al. solve a risk-aware
    optimal-rate problem.  This candidate implements ONLY the reduced-form empirical regularity
    each paper documents (a fitted mean-reverting flow response), used as a lender-side forecast.
    A negative result here therefore falsifies the TRADEABILITY of the reduced-form regularity, not
    the papers' own control-theoretic results.

DISTINCTNESS FROM THE CLOSED MORPHO CANDIDATE (explicit, per instruction)
-------------------------------------------------------------------------
paper_candidate_morpho_adaptive_curve_rate_projection.py projected the Morpho IRM's OWN
DETERMINISTIC DRIFT: rateAtTarget adapts over time at FIXED utilisation, so the rate moves even
when nothing else does, and the projection is a contract-exact forward integration of a known ODE.
THIS candidate is the opposite object: the protocols here (Aave / Spark / Compound / Fluid / Euler)
have STATIC curves -- r is a fixed function of u -- so nothing drifts by itself.  What is forecast
is UTILISATION ITSELF, a stochastic state variable, via a STATISTICALLY FITTED reaction speed.
Morpho = deterministic drift of the curve;  here = stochastic mean reversion of the state.
THE MORPHO VERSION CAME BACK clears_bar = FALSE.  The prior for "forecast beats reactive" in this
family is therefore UNFAVOURABLE, and that is stated before any number below is read.

PRE-REGISTERED RULE (nothing tuned on the data; every constant fixed before the first run)
-------------------------------------------------------------------------------------------
Daily 23:00-UTC grid, DECISION_LAG = 1 (decision for period d uses the block of day d-1; execution
at block d priced with day-d gas; period d = [block_d, block_{d+1}) earns real index growth).

PRIMARY (Bertucci reaction speed), per venue v, at decision date t:
  ubar_{v,s}  = trailing UBAR_WIN=60-row mean of u on venue v using data <= s (min_periods=45).
  OLS on an EXPANDING window of pairs (s, s+1) with s+1 <= t-1 (STRICTLY causal -- the target of
  the last usable pair is observed at t-1, one day before the decision date's own observation):
        delta_u_{s+1} = a_v + b_v * (u_s - ubar_{v,s}) + eps
  requires FIT_MIN_PAIRS = 90 pairs, else the venue falls back to the plug-in (uhat = u_t).
  b_v (expected NEGATIVE) is the pool's fitted reaction speed.  phi_v = 1 + b_v, CLIPPED to
  [-1, +1] (the stationarity bound; a thin fit with b_v < -2 would otherwise explode) -- the clip
  rate is logged as bug check (c).
  Forecast h = 1..H_FCST = 3 days:  uhat_{t+h} = ubar_{v,t} + phi_v^h * (u_t - ubar_{v,t}),
  clipped to [0, 1].
  Mapped through the SAME contract-exact curve as candidate 1 with the curve parameters observed
  AT t (never later ones), anchored exactly as candidate 1's VState.rate does:
        rhat_v(t) = r_obs_v(t) * (1/3) * sum_{h=1..3} s_v(uhat_{t+h}) / s_v(u_t)
  (s_v = supply_eval on the venue's own on-chain curve; the anchor r_obs/s(u_t) is candidate 1's).

SECONDARY, PRE-REGISTERED AS SECONDARY AND REPORTED WHETHER OR NOT IT WINS (Baude rate gap):
  gap_v(t) = r_v(t) - median_{live w} r_w(t).  Same expanding causal window, same 90-pair minimum:
        delta_u_{s+1} = a_v + b_v * gap_v(s) + eps
  Forecast holds the gap at its date-t value (the honest simplification -- the future gap is not
  observable):  uhat_{t+h} = clip(u_t + h * (a_v + b_v * gap_v(t)), 0, 1).  Rotation identical.
  The panel's realised net flows (delta_S, delta_B) are ALSO regressed on the gap and the
  coefficients reported, as the paper-regularity check the source paper actually makes.

ROTATION: capital sits entirely in ONE venue.  Rotate on t+1 to argmax_v rhat_v(t) over the
DATE-CONDITIONAL live set, iff (rhat_best - rhat_cur) * H_HOLD/365 * C > gas(+swap) of the legs,
i.e. iff the gain exceeds tau_t = cost_usd / C * 365 / H_HOLD.  H_HOLD = 30 (candidate 1's).

GRADING (the pre-registered controls)
--------------------------------------
  (i)   REACTIVE rotation, trailing K_MEAN = 7 mean of the raw observed rate  -- PRIMARY CONTROL.
        This is exactly the comparison the Morpho candidate failed.  clears_bar is decided on
        EXCESS OVER THIS.
  (ii)  PLUG-IN control: uhat = u_t (no forecast, no slope penalty) -- with the anchor this is
        rotation on the current observed level, i.e. candidate 1's step-2 level.
  (iii) best static single venue (ex post; diagnostic).
  (iv)  equal weight across live venues (rebalanced when the live set changes).
All arms are graded with the SAME real index growth, the SAME self-impact haircut and the SAME
real costs, so the excess series is a like-for-like difference.

ARMS (both fully reported; headline pre-registered before the first run)
-------------------------------------------------------------------------
  ARM-G  GLOBAL: one argmax over all 10 stablecoin venues (USDC/USDT/DAI mixed).  This is the
         literal candidate spec.  A cross-TOKEN rotation needs a stablecoin swap, which is charged
         with REAL on-chain fee parameters + REAL measured swap gas + a disclosed price-impact bps
         (the ONLY non-measured cost component anywhere in this script; swept for sensitivity).
         *** PRE-REGISTERED HEADLINE ***  (typical scenario, $1M tier, excess over control (i)).
  ARM-B  PER-BOOK: three genuinely independent within-token rotations (USDC / USDT / DAI), each
         funded with C/3 so the total deployed notional equals ARM-G's, daily USD P&L summed.  No
         swap ever happens, so EVERY cost is measured.  The swap-free robustness arm.

GRADING WINDOW (corrected after run 1 exposed a truncation bug -- see bug check (l))
-------------------------------------------------------------------------------------
The graded window starts when every ROTATION policy is invested (all are, within ~8 days of the
panel start) and ends at the last day carrying a realised index growth.  It must NOT depend on
when a STATIC benchmark first exists.  Run 1 took the max over the rotation runs AND the ten
static runs, which let Euler v2 (first live 2025-09-25) truncate the headline series to 346 of
1310 days -- a silent violation of rigor gate 2 (full available real-data span).  Fixed: the
window start uses rotation policies only, the best-static benchmark is chosen only among venues
live at that start, and an assertion now enforces coverage >= 95% of the panel.  Both the buggy
and corrected numbers are reported in bug check (l) so the correction is auditable.

COSTS (real, dated, cited -- no invented numbers except the disclosed price-impact bps)
----------------------------------------------------------------------------------------
* Gas UNITS: REUSED, real mainnet receipts measured by the confirmed rotation candidate
  (data/defi_lending/gas_units_measured_receipts.csv -- real direct calls to Aave Pool.supply /
  .withdraw, Comet.supply / .withdraw, USDC approve).  p25/p50/p75 per scenario, per year where
  >= 5 receipts exist that year.
* Swap gas UNITS: measured FRESH here from REAL mainnet receipts of REAL single-hop swaps on the
  Uniswap v3 USDC/USDT 0.01% pool (0x3416...27C6) via the free keyless archive RPC, filtered to
  receipts with <= 4 logs (i.e. a bare Transfer/Transfer/Swap, no aggregator overhead).  Cached.
* Swap FEE: read LIVE from the pools themselves on 2026-09-09 -- Uniswap v3 USDC/USDT pool
  fee() = 100 => 0.01% = 1.0 bp;  Curve 3pool (0xbEbc...F1C7) fee() = 1500000 with FEE_DENOMINATOR
  1e10 => 0.015% = 1.5 bp.  DAI legs are charged the Curve 3pool rate, USDC<->USDT the Uniswap
  rate.  These are the protocols' own on-chain parameters, not documentation numbers.
* Gas PRICE: real baseFeePerGas at the ~23:00 UTC block of every day of the span (cached grid),
  plus a scenario priority tip.  ETH price: real Binance ETHUSDT.
* Token USD prices: real daily USDC / USDT / DAI (DeFiLlama coins, CoinGecko-sourced) -- carries
  the real March-2023 DAI depeg (min 0.9669) rather than assuming a hard $1 peg.
* Protocol deposit/withdraw fees: NONE on any of these venues; the reserve factor is already
  netted inside the supply-side rate (charging it again would be a cost double-count).

RIGOR GATE (identical to the FX project's, non-negotiable)
-----------------------------------------------------------
1. Strictly causal -- every fitted parameter uses only pairs whose target is observed at t-1.
   Asserted by a synthetic future-spike injection test and by a lag sweep.
2. Full available real-data span (2023-02-06 .. 2026-09-07, 1310 days), real costs, no cost-free
   headline number.
3. OOS by CALENDAR YEAR (span is 3.6 years, so year is the right granularity; quarter also shown).
4. 95% moving-block bootstrap (L = 30, B = 5000) CI on annualised Sharpe AND profit factor.
   CONFIRMED-eligible only if Sharpe CI low > 0 AND PF CI low > 1.0.
5. Fluke-window check: best calendar year dropped, gate 4 must still hold.
6. Explicit bug-class checks -- see the BUG-CHECK section of the run log.

REUSED vs BUILT FRESH (explicit, per instruction)
--------------------------------------------------
REUSED (COPIED with attribution, not imported -- those scripts run network setup at import time):
  * curve representation and evaluation -- kinked / piecewise_points / curve_eval / supply_eval /
    row_curve / VState.rate / VState.haircut  <- paper_candidate_n_venue_lending_allocation_self_impact.py
  * gas machinery -- venue_gas_keys / _q / gas_unit_quantiles / units_for / gas_table,
    COST_SCENARIOS shape                     <- same file
  * statistics scaffolding -- sharpe_pf / block_bootstrap / gate4 / summarise / period_labels /
    by_period / fluke_check / full_stats / clean   <- same file (which took it from the confirmed
    rotation candidate, which took it from paper_candidate_funding_rate_momentum_xsec.py)
  * grading-harness STRUCTURE (excess_vs_reactive / excess_vs_best_static / ew_excess, and the
    H_SET / WF_MIN_DAYS pre-registration pattern) <- paper_candidate_morpho_adaptive_curve_rate_projection.py
  * on-disk data -- data/defi_nvenue/daily_panel_onchain.csv, eth_daily_2300utc_grid.csv,
    token_prices_daily_usd.csv, data/defi_lending/gas_units_measured_receipts.csv,
    eth_basefee_daily_2300utc.csv.  NO new panel fetch.
BUILT FRESH:
  * the entire reaction-speed estimator (causal expanding cumulative-moment OLS, phi clip,
    multi-horizon iteration, anchored curve mapping) and its OOS forecast-quality diagnostics
  * the Baude cross-venue rate-gap secondary arm and its net-flow regressions
  * the global cross-token rotation engine and the stablecoin-swap cost model
  * every bug check in the BUG-CHECK section
NOT REUSED: applications/problem7_statarb_* -- that thread's cost_model.py is Binance
  taker/maker/funding machinery for perp stat-arb and has no bearing on on-chain gas; its
  screen/pb_engine code answers a different (statistical-power) question on a different asset set.
  Nothing from it is imported or copied.

Usage:  python paper_candidate_utilization_reaction_speed_rate_forecast.py [--refresh-swap-gas]
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "defi_nvenue"
DEFI = ROOT / "data" / "defi_lending"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_utilization_reaction_speed_forecast"
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "utilization_reaction_speed_forecast_log.txt"
RES_PATH = OUT / "utilization_reaction_speed_forecast_results.json"

PANEL_CSV = DATA / "daily_panel_onchain.csv"
GRID_CSV = DATA / "eth_daily_2300utc_grid.csv"
SIBLING_BASEFEE_CSV = DEFI / "eth_basefee_daily_2300utc.csv"
PRICES_CSV = DATA / "token_prices_daily_usd.csv"
SIBLING_UNITS_CSV = DEFI / "gas_units_measured_receipts.csv"
SWAP_UNITS_CSV = DATA / "gas_units_measured_receipts_swap.csv"
ETH_1H = ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_spot_1h.csv"
ETH_GAP = DEFI / "ETHUSDT_spot_1d_gap_2026-07-25_to_2026-09-07.csv"

RPC = "https://rpc.mevblocker.io"      # free, keyless ARCHIVE node (verified reachable 2026-09-09)

# --------------------------------------------------------------------------- universe
# candidate 1's venue set MINUS the WETH venues (different numeraire, excluded from the headline
# by instruction).  token is the book; all three are USD stablecoins so P&L is single-currency USD.
VENUES = [
    dict(key="aave_v3_USDC",     kind="aave",  token="USDC", group="core"),
    dict(key="aave_v3_USDT",     kind="aave",  token="USDT", group="core"),
    dict(key="aave_v3_DAI",      kind="aave",  token="DAI",  group="core"),
    dict(key="sparklend_USDT",   kind="aave",  token="USDT", group="core"),
    dict(key="sparklend_DAI",    kind="aave",  token="DAI",  group="core"),
    dict(key="compound_v3_USDC", kind="comet", token="USDC", group="core"),
    dict(key="compound_v3_USDT", kind="comet", token="USDT", group="core"),
    dict(key="fluid_USDC",       kind="fluid", token="USDC", group="short"),
    dict(key="fluid_USDT",       kind="fluid", token="USDT", group="short"),
    dict(key="euler_v2_USDC",    kind="euler", token="USDC", group="short"),
]
VKEYS = [v["key"] for v in VENUES]
BOOKS = ["USDC", "USDT", "DAI"]

# =========================================================================== PRE-REGISTRATION
# Every constant below was fixed before the first backtest run.  Nothing here is tuned on a result.
PANEL_START = "2023-02-06"
DECISION_LAG = 1          # decision for period d uses the block of day d-1  (candidate 1's convention)
UBAR_WIN = 60             # trailing-mean window for ubar (rows)
UBAR_MINP = 45            # min non-missing observations inside that 60-row window
FIT_MIN_PAIRS = 90        # expanding-window minimum (the spec's 90-day minimum)
H_FCST = 3                # forecast horizons h = 1..3, averaged
PHI_CLIP = (-1.0, 1.0)    # stationarity clip on phi = 1 + b  (bug check (c))
K_MEAN = 7                # PRIMARY CONTROL: trailing-mean window of the reactive rotation
H_HOLD = 30               # gas-amortisation horizon in the rotation gate (candidate 1's H_MIN_DAYS)
TIERS = [50_000.0, 250_000.0, 1_000_000.0, 5_000_000.0, 25_000_000.0]
HEADLINE_TIER = 1_000_000.0
HEADLINE_SCENARIO = "typical"
HEADLINE_ARM = "ARM_G"    # global cross-token rotation = the literal candidate spec
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30
BOOT_L_SENS = (10, 60)
BOOT_CHUNK = 500
SEED = 20260909
UNITS_MIN_PER_YEAR = 5
GAS_SAMPLE_HOUR_UTC = 23
B_BOOT_B = 2000           # bootstrap replicates for the per-venue b_v CI

# Real on-chain swap fee parameters, read live from the pools on 2026-09-09 (see docstring).
UNIV3_USDC_USDT_POOL = "0x3416cF6C708Da44DB2624D63ea0AAef7113527C6"
CURVE_3POOL = "0xbEbc44782C7dB0a1A60Cb6fe97d0b483032FF1C7"
SWAP_FEE_BPS = {"stable_stable": 1.0, "dai_leg": 1.5}   # verified on-chain below; asserted at runtime

COST_SCENARIOS = {
    # units_q  : quantile of the MEASURED gasUsed distribution used per call
    # basefee  : "day" = that day's sampled 23:00 UTC base fee; "p90_30d" = trailing-30d 90th pct
    # tip_gwei : priority fee added on top of base fee
    # impact_bps: stablecoin-swap PRICE IMPACT on top of the real pool fee.  THE ONLY NON-MEASURED
    #             COST NUMBER IN THIS SCRIPT.  Disclosed, and swept in the sensitivity section.
    "optimistic":  dict(units_q=0.25, basefee="day",     tip_gwei=0.0, impact_bps=0.0),
    "typical":     dict(units_q=0.50, basefee="day",     tip_gwei=1.0, impact_bps=1.0),
    "pessimistic": dict(units_q=0.75, basefee="p90_30d", tip_gwei=2.0, impact_bps=5.0),
}

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# =========================================================================== RPC (swap-gas only)
_sess = requests.Session()
_lock = threading.Lock()
_last = [0.0]
RPC_MAX_RPS = 6.0


def _throttle():
    with _lock:
        dt = time.time() - _last[0]
        if dt < 1.0 / RPC_MAX_RPS:
            time.sleep(1.0 / RPC_MAX_RPS - dt)
        _last[0] = time.time()


def rpc(method: str, params: list, retries: int = 8):
    for a in range(retries):
        try:
            _throttle()
            r = _sess.post(RPC, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=90)
            r.raise_for_status()
            j = r.json()
            if "error" in j:
                raise RuntimeError(j["error"])
            return j["result"]
        except Exception as e:
            if a == retries - 1:
                raise
            time.sleep(1.5 * (a + 1))
    return None


def call(to: str, data: str, blk="latest"):
    return rpc("eth_call", [{"to": to, "data": data}, blk if isinstance(blk, str) else hex(blk)])


# =========================================================================== DATA (all cached on disk)
def load_grid() -> pd.DataFrame:
    """Daily ~23:00 UTC block + base fee grid.  Cached by candidate 1; NO fetch."""
    src = GRID_CSV if GRID_CSV.exists() else SIBLING_BASEFEE_CSV
    g = pd.read_csv(src)
    g["date"] = pd.to_datetime(g["date"], utc=True)
    g = g[g["lag_s"].abs() <= 120].drop_duplicates("date").set_index("date").sort_index()
    g = g[g.index >= pd.Timestamp(PANEL_START, tz="UTC")]
    assert g.index.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all(), "daily grid has holes"
    return g


def load_eth_price(dates: pd.DatetimeIndex) -> pd.Series:
    """COPIED (attribution: candidate 1 / confirmed rotation candidate)."""
    h = pd.read_csv(ETH_1H, usecols=["open_time_ms", "open"])
    h["t"] = pd.to_datetime(h["open_time_ms"], unit="ms", utc=True)
    bar = h.set_index("t")
    bar = bar[bar.index.hour == GAS_SAMPLE_HOUR_UTC]["open"].astype(float)
    bar.index = bar.index.normalize()
    px = bar.reindex(dates)
    if px.isna().any() and ETH_GAP.exists():
        g = pd.read_csv(ETH_GAP)
        g["t"] = pd.to_datetime(g["open_time_ms"], unit="ms", utc=True).dt.normalize()
        px = px.fillna(g.set_index("t")["close"].astype(float).reindex(dates))
    px = px.ffill(limit=3)
    assert px.notna().all(), "ETH price gaps"
    return px


def load_token_prices(dates: pd.DatetimeIndex) -> pd.DataFrame:
    p = pd.read_csv(PRICES_CSV)
    p["date"] = pd.to_datetime(p["date"], utc=True)
    p = p.set_index("date").reindex(dates)
    p = p.ffill(limit=5).bfill(limit=5)
    assert p[BOOKS].notna().all().all(), "token USD price gaps"
    return p[BOOKS]


def load_panel() -> pd.DataFrame:
    p = pd.read_csv(PANEL_CSV, low_memory=False)
    p["date"] = pd.to_datetime(p["date"], utc=True)
    return p[p["venue"].isin(VKEYS)].copy()


# =========================================================================== CURVES
# COPIED VERBATIM (attribution: paper_candidate_n_venue_lending_allocation_self_impact.py).
# A curve is a list of segments (u_lo, u_hi, a, b): rate(u) = a + b*u on [u_lo, u_hi], APR fractions.
# ctype "A": supply(u) = u*borrow(u)*(1-fee) (Aave/Spark/Fluid/Euler);  "B": supply(u) = curve(u) (Comet).
def kinked(base: float, s1: float, s2: float, kink: float) -> list:
    if kink <= 0 or kink >= 1:
        return [(0.0, 1.0, base, s1)]
    b1 = s1 / kink
    b2 = s2 / (1.0 - kink)
    a2 = base + s1 - b2 * kink
    return [(0.0, kink, base, b1), (kink, 1.0, a2, b2)]


def piecewise_points(pts: list) -> list:
    segs = []
    for (u0, r0), (u1, r1) in zip(pts[:-1], pts[1:]):
        if u1 <= u0:
            continue
        b = (r1 - r0) / (u1 - u0)
        segs.append((u0, u1, r0 - b * u0, b))
    return segs


def curve_eval(segs: list, u: np.ndarray) -> np.ndarray:
    u = np.asarray(u, dtype=float)
    out = np.full(u.shape, np.nan)
    for (lo, hi, a, b) in segs:
        m = (u >= lo - 1e-12) & (u <= hi + 1e-12) & ~np.isfinite(out)
        out[m] = a + b * u[m]
    m = ~np.isfinite(out)
    if m.any():
        lo, hi, a, b = segs[0]
        mm = m & (u < lo)
        out[mm] = a + b * u[mm]
        lo, hi, a, b = segs[-1]
        mm = m & (u > hi)
        out[mm] = a + b * u[mm]
    return out


def supply_eval(ctype: str, segs: list, fee: float, u: np.ndarray) -> np.ndarray:
    u = np.asarray(u, dtype=float)
    if ctype == "A":
        return u * curve_eval(segs, u) * (1.0 - fee)
    return curve_eval(segs, u)


def row_curve(row: dict) -> tuple:
    """COPIED VERBATIM (attribution: candidate 1).  (ctype, segments, source) for a panel row."""
    kind = row["kind"]
    raw = row.get("curve_raw")
    if isinstance(raw, str) and raw and raw != "nan":
        c = json.loads(raw)
        if kind == "aave":
            opt, base, s1, s2 = c
            return "A", kinked(base, s1, s2, opt), f"aave_{row.get('strat_version')}"
        if kind == "fluid":
            return "A", piecewise_points([tuple(p) for p in c]), f"fluid_v{int(row.get('fluid_version', 0) or 0)}"
        if kind == "euler":
            base, s1, s2, kk = c
            segs = [(0.0, kk, base, s1), (kk, 1.0, base + (s1 - s2) * kk, s2)] if 0 < kk < 1 else [(0.0, 1.0, base, s1)]
            return "A", segs, "euler_linear_kink"
    if kind == "comet":
        kk, slo, shi, base = row["kink"], row["s_lo"], row["s_hi"], row["s_base"]
        segs = [(0.0, kk, base, slo), (kk, 1.0, base + (slo - shi) * kk, shi)] if 0 < kk < 1 else [(0.0, 1.0, base, slo)]
        return "B", segs, "comet_supply_curve"
    rb = float(row.get("r_borrow", np.nan))
    if np.isfinite(rb):
        return "A", [(0.0, 1.0, rb, 0.0)], "fallback_flat_observed_borrow"
    return "A", [(0.0, 1.0, 0.0, 0.0)], "none"


class VState:
    """COPIED (attribution: candidate 1).  Anchored rate model + self-impact haircut."""
    __slots__ = ("S", "B", "fee", "ctype", "segs", "anchor", "s0", "r_obs")

    def __init__(self, S, B, fee, ctype, segs, r_obs):
        self.S, self.B, self.fee, self.ctype, self.segs = float(S), float(B), float(fee), ctype, segs
        self.r_obs = float(r_obs)
        u0 = self.B / self.S if self.S > 0 else 0.0
        s0 = float(supply_eval(ctype, segs, self.fee, np.array([u0]))[0])
        self.s0 = s0
        self.anchor = (self.r_obs / s0) if (s0 > 1e-12 and np.isfinite(self.r_obs)) else 1.0

    def rate_at_u(self, u):
        """Anchored supply APR at an arbitrary utilisation (the forecast mapping)."""
        if self.s0 <= 1e-12:
            return np.full(np.shape(np.asarray(u, dtype=float)), max(self.r_obs, 0.0))
        return self.anchor * supply_eval(self.ctype, self.segs, self.fee, np.asarray(u, dtype=float))

    def haircut(self, x):
        """rate(x)/rate(0): multiplicative self-impact of depositing x, applied to realised returns."""
        if self.S <= 0 or self.B <= 0 or self.s0 <= 1e-12:
            return 1.0
        u = self.B / (self.S + float(x))
        return float(supply_eval(self.ctype, self.segs, self.fee, np.array([u]))[0]) / self.s0


# =========================================================================== GAS
def venue_gas_keys(v: dict) -> tuple:
    """COPIED (attribution: candidate 1).  Fluid / Euler (ERC-4626) use the Comet direct-call units."""
    if v["kind"] == "aave":
        return ("aave_withdraw", "aave_supply")
    return ("comet_withdraw", "comet_supply")


def _q(g: pd.Series) -> dict:
    return dict(n=int(len(g)), p25=float(g.quantile(0.25)), p50=float(g.median()),
                p75=float(g.quantile(0.75)), mean=float(g.mean()))


def gas_unit_quantiles(swap_df: pd.DataFrame | None) -> dict:
    """COPIED+EXTENDED (attribution: candidate 1).  Real measured receipts only."""
    sb = pd.read_csv(SIBLING_UNITS_CSV)
    sb = sb[sb["status"] == 1].copy()
    sb["year"] = sb["epoch"].str[:4].astype(int)
    out = {}
    for key in ("aave_supply", "aave_withdraw", "comet_supply", "comet_withdraw", "usdc_approve"):
        g = sb[sb["key"] == key]
        d = _q(g["gas_used"])
        d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
        d["source"] = "REUSED: confirmed rotation candidate's measured mainnet receipts (real direct calls)"
        out[key] = d
    out["approve"] = out.pop("usdc_approve")
    if swap_df is not None and len(swap_df) >= 20:
        d = _q(swap_df["gas_used"])
        d["by_year"] = {int(y): _q(swap_df[swap_df["year"] == y]["gas_used"])
                        for y in sorted(swap_df["year"].unique()) if (swap_df["year"] == y).sum() >= UNITS_MIN_PER_YEAR}
        d["source"] = "FRESH: measured mainnet receipts, single-hop Uniswap v3 USDC/USDT 0.01% swaps (<=4 logs)"
        out["swap"] = d
    return out


_QN = {0.25: "p25", 0.5: "p50", 0.75: "p75"}


def units_for(uq: dict, key: str, q: float, year: int) -> float:
    """COPIED (attribution: candidate 1)."""
    by = uq[key].get("by_year", {})
    if year in by and by[year]["n"] >= UNITS_MIN_PER_YEAR:
        return by[year][_QN[q]]
    return uq[key][_QN[q]]


def gas_table(grid: pd.DataFrame, eth: pd.Series, uq: dict, scen: str) -> dict:
    """COPIED (attribution: candidate 1).  USD gas per (day, units key) for a scenario."""
    sc = COST_SCENARIOS[scen]
    fee_day = grid["basefee_gwei"].astype(float)
    fee = fee_day if sc["basefee"] == "day" else fee_day.rolling(30, min_periods=5).quantile(0.90).fillna(fee_day)
    usd_per_gas = (fee + sc["tip_gwei"]) * 1e-9 * eth.reindex(grid.index)
    yrs = grid.index.year
    out = {}
    for key in uq:
        u = np.array([units_for(uq, key, sc["units_q"], int(y)) for y in yrs])
        out[key] = u * usd_per_gas.to_numpy()
    out["_usd_per_gas"] = usd_per_gas.to_numpy()
    return out


def read_swap_fees() -> dict:
    """REAL on-chain read of the two pools' own fee parameters (no documentation numbers)."""
    fee_uni = int(call(UNIV3_USDC_USDT_POOL, "0xddca3f43"), 16) / 1e6          # UniV3 fee() / 1e6
    fee_crv = int(call(CURVE_3POOL, "0xddca3f43"), 16) / 1e10                  # Curve fee() / FEE_DENOMINATOR
    return dict(univ3_usdc_usdt=fee_uni, curve_3pool=fee_crv,
                univ3_bps=fee_uni * 1e4, curve_bps=fee_crv * 1e4,
                read_utc=str(pd.Timestamp.now("UTC")), rpc=RPC,
                univ3_pool=UNIV3_USDC_USDT_POOL, curve_pool=CURVE_3POOL)


def measure_swap_units(grid: pd.DataFrame, refresh: bool) -> pd.DataFrame:
    """FRESH: real mainnet receipts of single-hop Uniswap v3 USDC/USDT 0.01% swaps.

    Filter to receipts with <= 4 logs: a bare Transfer / Transfer / Swap (+ optional 1), i.e. a
    direct pool swap with no aggregator / multi-hop overhead -- the same 'direct call' convention
    candidate 1 used for its Aave/Comet units.  Cached to disk; NO refetch unless --refresh-swap-gas.
    """
    if SWAP_UNITS_CSV.exists() and not refresh:
        d = pd.read_csv(SWAP_UNITS_CSV)
        if len(d) >= 20:
            return d
    TOPIC_SWAP = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
    epochs = ["2023-06-15", "2023-12-15", "2024-06-15", "2024-12-15", "2025-06-15", "2025-12-15", "2026-06-15", "2026-09-05"]
    rows = []
    for ep in epochs:
        ts = pd.Timestamp(ep, tz="UTC")
        if ts not in grid.index:
            continue
        b0 = int(grid.loc[ts, "block"])
        try:
            logs = rpc("eth_getLogs", [{"address": UNIV3_USDC_USDT_POOL.lower(), "fromBlock": hex(b0),
                                        "toBlock": hex(b0 + 1200), "topics": [TOPIC_SWAP]}])
        except Exception as e:
            log(f"    swap-gas scan {ep}: {e}")
            continue
        seen = []
        for l in logs:
            h = l["transactionHash"]
            if h in seen:
                continue
            seen.append(h)
            if len(seen) > 60:
                break
        got = 0
        for h in seen:
            if got >= 25:
                break
            try:
                r = rpc("eth_getTransactionReceipt", [h])
            except Exception:
                continue
            if r is None or int(r.get("status", "0x1"), 16) != 1:
                continue
            if len(r["logs"]) > 4:
                continue
            rows.append(dict(epoch=ep, year=int(ep[:4]), key="univ3_stable_swap", tx=h,
                             gas_used=int(r["gasUsed"], 16), nlogs=len(r["logs"]), status=1))
            got += 1
        log(f"    swap-gas epoch {ep}: {len(logs)} swap logs, {got} single-hop receipts kept")
    d = pd.DataFrame(rows)
    if len(d):
        d.to_csv(SWAP_UNITS_CSV, index=False)
    return d


# =========================================================================== UNIVERSE ARRAYS
class Uni:
    """Date x venue arrays for the stablecoin universe."""

    def __init__(self, panel: pd.DataFrame, grid: pd.DataFrame, prices: pd.DataFrame, venues: list):
        self.venues = venues
        self.keys = [v["key"] for v in venues]
        self.tokens = [v["token"] for v in venues]
        self.dates = grid.index
        n, m = len(self.dates), len(venues)
        self.n, self.m = n, m
        P = panel.set_index(["date", "venue"]).sort_index()
        f = lambda: np.full((n, m), np.nan)  # noqa: E731
        self.exists = np.zeros((n, m), dtype=bool)
        self.r_obs, self.S, self.B, self.avail, self.index, self.fee, self.cap, self.u = (f() for _ in range(8))
        self.ctype = np.empty((n, m), dtype=object)
        self.segs = np.empty((n, m), dtype=object)
        self.csrc = np.empty((n, m), dtype=object)
        for j, v in enumerate(venues):
            sub = P.xs(v["key"], level="venue").reindex(self.dates)
            ok = sub["ok"].fillna(False).astype(bool).to_numpy()
            for col, arr in (("r_obs", self.r_obs), ("S", self.S), ("B", self.B), ("avail", self.avail),
                             ("index", self.index), ("rf", self.fee), ("cap", self.cap), ("u", self.u)):
                if col in sub:
                    arr[:, j] = pd.to_numeric(sub[col], errors="coerce").to_numpy()
            recs = sub.to_dict("records")
            for d, rec in enumerate(recs):
                if ok[d]:
                    rec["kind"] = v["kind"]
                    ct, sg, src = row_curve(rec)
                    self.ctype[d, j], self.segs[d, j], self.csrc[d, j] = ct, sg, src
            self.exists[:, j] = ok
        self.fee = np.nan_to_num(self.fee, nan=0.0)
        self.exists &= np.isfinite(self.r_obs) & np.isfinite(self.S) & (self.S > 0) & np.isfinite(self.u)
        self.exists &= (self.u >= 0.0) & (self.u <= 1.5)
        # realised period return of period d = [block_d, block_{d+1}) -- REAL index growth
        self.ret = np.full((n, m), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.ret[:-1] = self.index[1:] / self.index[:-1] - 1.0
        both = self.exists & np.r_[self.exists[1:], np.zeros((1, m), dtype=bool)]
        self.ret[~both] = np.nan
        self.price = np.column_stack([prices[t].to_numpy() for t in self.tokens])
        self.gas_keys = [venue_gas_keys(v) for v in venues]
        self._vs: dict = {}

    def vstate(self, d: int, j: int) -> VState | None:
        if not self.exists[d, j]:
            return None
        k = (d, j)
        s = self._vs.get(k)
        if s is None:
            s = VState(self.S[d, j], self.B[d, j], self.fee[d, j], self.ctype[d, j], self.segs[d, j], self.r_obs[d, j])
            self._vs[k] = s
        return s

    def sub(self, idx: list):
        """A view restricted to venue indices idx (used for the per-book ARM-B)."""
        o = object.__new__(Uni)
        o.venues = [self.venues[j] for j in idx]
        o.keys = [self.keys[j] for j in idx]
        o.tokens = [self.tokens[j] for j in idx]
        o.dates, o.n, o.m = self.dates, self.n, len(idx)
        for a in ("exists", "r_obs", "S", "B", "avail", "index", "fee", "cap", "u", "ret", "ctype", "segs", "csrc", "price"):
            setattr(o, a, getattr(self, a)[:, idx])
        o.gas_keys = [self.gas_keys[j] for j in idx]
        o._vs = {}
        return o


# =========================================================================== REACTION-SPEED ESTIMATOR (fresh)
def trailing_mean(u: np.ndarray, exists: np.ndarray, win: int, minp: int) -> np.ndarray:
    """ubar_{v,s}: trailing `win`-row mean of u on venue v using data <= s (inclusive)."""
    n, m = u.shape
    out = np.full((n, m), np.nan)
    for j in range(m):
        s = pd.Series(np.where(exists[:, j], u[:, j], np.nan))
        out[:, j] = s.rolling(win, min_periods=minp).mean().to_numpy()
    return out


def expanding_ols(x: np.ndarray, y: np.ndarray, valid: np.ndarray, min_pairs: int):
    """Causal expanding OLS y = a + b x.  Pair s is 'observed' at row s+1.

    Returns (a, b, nobs) indexed by DECISION DATE t, using only pairs with s+1 <= t-1
    (i.e. s <= t-2).  Cumulative moments -> O(n) per venue, exact same numbers as a refit loop
    (asserted in bug check (a2)).
    """
    n, m = x.shape
    a = np.full((n, m), np.nan)
    b = np.full((n, m), np.nan)
    nob = np.zeros((n, m))
    for j in range(m):
        xv = np.where(valid[:, j], x[:, j], 0.0)
        yv = np.where(valid[:, j], y[:, j], 0.0)
        w = valid[:, j].astype(float)
        # C*[k] = sum over pair index s < k
        Cn = np.concatenate([[0.0], np.cumsum(w)])
        Cx = np.concatenate([[0.0], np.cumsum(xv)])
        Cy = np.concatenate([[0.0], np.cumsum(yv)])
        Cxx = np.concatenate([[0.0], np.cumsum(xv * xv)])
        Cxy = np.concatenate([[0.0], np.cumsum(xv * yv)])
        for t in range(n):
            k = t - 1                      # pairs s = 0..t-2  => s < t-1 = k
            if k <= 0:
                continue
            N = Cn[k]
            if N < min_pairs:
                nob[t, j] = N
                continue
            sx, sy, sxx, sxy = Cx[k], Cy[k], Cxx[k], Cxy[k]
            den = sxx - sx * sx / N
            nob[t, j] = N
            if den <= 1e-18:
                continue
            bb = (sxy - sx * sy / N) / den
            b[t, j] = bb
            a[t, j] = sy / N - bb * sx / N
    return a, b, nob


def forecast_rates_primary(uni: Uni, ubar: np.ndarray, a: np.ndarray, b: np.ndarray, nob: np.ndarray,
                           self_impact_cap: float = 0.0):
    """rhat_v(t) = anchored curve mapping of the AR(1)-iterated utilisation forecast.

    Falls back to the plug-in (uhat = u_t => rhat = r_obs) when the fit is not yet available.
    Returns (rhat, uhat_mean, phi_used, clip_flag, used_fit).
    """
    n, m = uni.n, uni.m
    rhat = np.full((n, m), np.nan)
    uhat_m = np.full((n, m), np.nan)
    phi_u = np.full((n, m), np.nan)
    clip = np.zeros((n, m), dtype=bool)
    used = np.zeros((n, m), dtype=bool)
    hs = np.arange(1, H_FCST + 1)
    for t in range(n):
        for j in range(m):
            if not uni.exists[t, j]:
                continue
            st = uni.vstate(t, j)
            u_t = uni.u[t, j]
            if self_impact_cap > 0 and uni.S[t, j] > 0:
                u_t = uni.B[t, j] / (uni.S[t, j] + self_impact_cap)
            ub = ubar[t, j]
            if np.isfinite(b[t, j]) and np.isfinite(ub) and nob[t, j] >= FIT_MIN_PAIRS:
                phi_raw = 1.0 + b[t, j]
                phi = float(np.clip(phi_raw, PHI_CLIP[0], PHI_CLIP[1]))
                clip[t, j] = phi != phi_raw
                phi_u[t, j] = phi
                uh = np.clip(ub + (phi ** hs) * (u_t - ub), 0.0, 1.0)
                used[t, j] = True
            else:
                uh = np.full(H_FCST, u_t)          # plug-in fallback
            uhat_m[t, j] = float(uh.mean())
            rr = st.rate_at_u(uh)
            rhat[t, j] = float(np.mean(rr))
    return rhat, uhat_m, phi_u, clip, used


def forecast_rates_secondary(uni: Uni, gap: np.ndarray, a: np.ndarray, b: np.ndarray, nob: np.ndarray):
    """Baude arm: uhat_{t+h} = clip(u_t + h*(a + b*gap_t), 0, 1); gap held at its date-t value."""
    n, m = uni.n, uni.m
    rhat = np.full((n, m), np.nan)
    used = np.zeros((n, m), dtype=bool)
    hs = np.arange(1, H_FCST + 1)
    for t in range(n):
        for j in range(m):
            if not uni.exists[t, j]:
                continue
            st = uni.vstate(t, j)
            u_t = uni.u[t, j]
            if np.isfinite(b[t, j]) and np.isfinite(gap[t, j]) and nob[t, j] >= FIT_MIN_PAIRS:
                step = a[t, j] + b[t, j] * gap[t, j]
                uh = np.clip(u_t + hs * step, 0.0, 1.0)
                used[t, j] = True
            else:
                uh = np.full(H_FCST, u_t)
            rhat[t, j] = float(np.mean(st.rate_at_u(uh)))
    return rhat, used


def reactive_signal(uni: Uni, K: int) -> np.ndarray:
    """PRIMARY CONTROL (i): trailing-K mean of the raw observed rate, live on all K days."""
    n, m = uni.n, uni.m
    sig = np.full((n, m), np.nan)
    for j in range(m):
        r = np.where(uni.exists[:, j], uni.r_obs[:, j], np.nan)
        s = pd.Series(r).rolling(K, min_periods=K).mean().to_numpy()
        sig[:, j] = np.where(uni.exists[:, j], s, np.nan)
    return sig


def plugin_signal(uni: Uni) -> np.ndarray:
    """CONTROL (ii): no forecast -- uhat = u_t, which with the anchor is exactly r_obs(t)."""
    return np.where(uni.exists, uni.r_obs, np.nan)


# =========================================================================== ENGINE (fresh)
def swap_cost_usd(tok_a: str, tok_b: str, C_usd: float, d: int, gas: dict, sc: dict, fees: dict) -> float:
    """Real pool fee + real measured swap gas + disclosed price-impact bps.  0 if same token."""
    if tok_a == tok_b:
        return 0.0
    rate = fees["curve_3pool"] if ("DAI" in (tok_a, tok_b)) else fees["univ3_usdc_usdt"]
    g = float(gas["swap"][d]) if "swap" in gas else 0.0
    return C_usd * (rate + sc["impact_bps"] / 1e4) + g


def run_rotation(uni: Uni, sig: np.ndarray, C_usd: float, gas: dict, sc: dict, fees: dict,
                 lag: int = DECISION_LAG, gas_on: bool = True, haircut_on: bool = True,
                 fixed_venue: int | None = None, equal_weight: bool = False,
                 h_hold: float = H_HOLD, allow_swap: bool = True) -> dict:
    """Daily loop.  Capital = constant USD notional C.  pos[d] = venue held during period d.

    Decision for period d uses index dd = d - lag (candidate 1's convention); execution priced at
    day-d gas; period d earns the REAL index growth of [block_d, block_{d+1}) times the self-impact
    haircut of our own C.
    """
    n, m = uni.n, uni.m
    net = np.zeros(n)
    gross = np.zeros(n)
    gcost = np.zeros(n)
    pos = np.full(n, -1, dtype=int)
    rot = np.zeros(n, dtype=bool)
    wts = np.zeros((n, m))
    approved = np.zeros(m, dtype=bool)
    cur = -1
    first = -1
    nrot = 0
    nswap = 0
    for d in range(n - 1):                       # last grid day has no realised period
        dd = d - lag
        if dd < 0:
            continue
        live = uni.exists[dd]
        if equal_weight:
            idx = np.where(live)[0]
            if len(idx) == 0:
                continue
            w = np.zeros(m)
            w[idx] = 1.0 / len(idx)
            prev = wts[d - 1] if d > 0 else np.zeros(m)
            if not np.allclose(w, prev):
                if first < 0:
                    first = d
                legs = [(j, "s" if w[j] > prev[j] else "w") for j in range(m) if abs(w[j] - prev[j]) > 1e-12]
                g = 0.0
                for j, side in legs:
                    g += float(gas[uni.gas_keys[j][0 if side == "w" else 1]][d])
                    if side == "s" and not approved[j]:
                        g += float(gas["approve"][d])
                        approved[j] = True
                gcost[d] = g if gas_on else 0.0
                rot[d] = True
                nrot += 1
            wts[d] = w
            tp = 0.0
            for j in np.where(w > 0)[0]:
                if not uni.exists[d, j] or not np.isfinite(uni.ret[d, j]):
                    continue
                c_j = C_usd * w[j]
                x_tok = c_j / uni.price[d, j]
                hc = uni.vstate(d, j).haircut(x_tok) if haircut_on else 1.0
                tp += c_j * uni.ret[d, j] * hc
            gross[d] = tp
            net[d] = tp - gcost[d]
            continue
        # ---- single-venue policies
        if fixed_venue is not None:
            if live[fixed_venue]:
                if cur < 0:
                    cur = fixed_venue
                    first = d
                    gcost[d] = (float(gas[uni.gas_keys[cur][1]][d]) + float(gas["approve"][d])) if gas_on else 0.0
                    approved[cur] = True
                    rot[d] = True
                    nrot += 1
        else:
            s = np.where(live & np.isfinite(sig[dd]), sig[dd], np.nan)
            if np.isfinite(s).any():
                if cur < 0:
                    cur = int(np.nanargmax(s))
                    first = d
                    gcost[d] = (float(gas[uni.gas_keys[cur][1]][d]) + float(gas["approve"][d])) if gas_on else 0.0
                    approved[cur] = True
                    rot[d] = True
                    nrot += 1
                else:
                    best = int(np.nanargmax(s))
                    move = False
                    if not live[cur] or not np.isfinite(s[cur]):
                        move = best != cur                     # forced: held venue left the panel
                    elif best != cur:
                        if not allow_swap and uni.tokens[best] != uni.tokens[cur]:
                            move = False
                        else:
                            g_est = (float(gas[uni.gas_keys[cur][0]][dd]) + float(gas[uni.gas_keys[best][1]][dd])
                                     + (0.0 if approved[best] else float(gas["approve"][dd])))
                            if allow_swap:
                                g_est += swap_cost_usd(uni.tokens[cur], uni.tokens[best], C_usd, dd, gas, sc, fees)
                            tau = g_est / C_usd * PPY / h_hold          # APR-fraction hurdle
                            # liquidity feasibility: our stake must be withdrawable from the current venue
                            x_tok = C_usd / uni.price[dd, cur]
                            ok_liq = (not np.isfinite(uni.avail[dd, cur])) or (uni.avail[dd, cur] >= x_tok)
                            move = (s[best] - s[cur] > tau) and ok_liq
                    if move:
                        g = (float(gas[uni.gas_keys[cur][0]][d]) + float(gas[uni.gas_keys[best][1]][d])
                             + (0.0 if approved[best] else float(gas["approve"][d])))
                        if uni.tokens[best] != uni.tokens[cur]:
                            g += swap_cost_usd(uni.tokens[cur], uni.tokens[best], C_usd, d, gas, sc, fees)
                            nswap += 1
                        gcost[d] = g if gas_on else 0.0
                        approved[best] = True
                        cur = best
                        rot[d] = True
                        nrot += 1
        if cur < 0:
            continue
        pos[d] = cur
        wts[d, cur] = 1.0
        if uni.exists[d, cur] and np.isfinite(uni.ret[d, cur]):
            x_tok = C_usd / uni.price[d, cur]
            hc = uni.vstate(d, cur).haircut(x_tok) if haircut_on else 1.0
            gross[d] = C_usd * uni.ret[d, cur] * hc
        net[d] = gross[d] - gcost[d]
    return dict(net=net, gross=gross, gas=gcost, pos=pos, rot=rot, wts=wts, first=first,
                n_rot=nrot, n_swap=nswap)


# =========================================================================== STATISTICS
# COPIED VERBATIM (attribution: candidate 1, which took it from the confirmed rotation candidate).
def sharpe_pf(r: np.ndarray):
    if r.size < 2:
        return np.nan, np.nan, np.nan
    m, sd = float(r.mean()), float(r.std(ddof=0))
    sh = m / sd * np.sqrt(PPY) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, m * PPY


def block_bootstrap(r: np.ndarray, L: int, B: int = BOOT_B, seed: int = SEED):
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
        mm = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = np.where(sd > 0, mm / sd * np.sqrt(PPY), np.nan)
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


def gate4(sl, pl) -> bool:
    return bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0 and pl > 1.0)


def summarise(r: np.ndarray, label: str, L: int = BOOT_L, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r, L)
    out = dict(label=label, periods=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               ann_pnl_usd=ann, total_pnl_usd=float(r.sum()), block_len=L, gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:64s} Sh {sh:+8.3f} CI[{sl:+8.3f},{shh:+8.3f}]  PF {pf:7.3f} CI[{pl:6.3f},{ph:8.3f}]  "
            f"ann ${ann:+11.0f}  tot ${r.sum():+11.0f}  gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def period_labels(idx: pd.DatetimeIndex, kind: str) -> np.ndarray:
    if kind == "year":
        return idx.year.to_numpy().astype(str)
    return np.array([f"{d.year}Q{(d.month - 1) // 3 + 1}" for d in idx])


def by_period(idx: pd.DatetimeIndex, r: np.ndarray, kind: str) -> dict:
    lab = period_labels(idx, kind)
    out = {}
    for y in sorted(set(lab.tolist())):
        i = lab == y
        sh, pf, ann = sharpe_pf(r[i])
        out[y] = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()))
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, kind: str, L: int = BOOT_L) -> dict:
    yb = by_period(idx, r, kind)
    lab = period_labels(idx, kind)
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = lab != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(best_period=str(best), days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh], pf=pf,
                pf_ci=[pl, ph], gate4_after_drop=gate4(sl, pl))


def full_stats(idx: pd.DatetimeIndex, r: np.ndarray, label: str, kind: str = "year", quiet: bool = False) -> dict:
    S = summarise(r, label, quiet=quiet)
    S["by_period"] = by_period(idx, r, kind)
    S["by_quarter"] = by_period(idx, r, "quarter")
    S["fluke"] = fluke_check(idx, r, kind)
    S["boot_L_sens"] = {}
    for L in BOOT_L_SENS:
        sl, shh, pl, ph = block_bootstrap(r, L)
        S["boot_L_sens"][L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph], gate4=gate4(sl, pl))
    S["clears"] = bool(S["gate4"] and S["fluke"]["gate4_after_drop"])
    if not quiet:
        f = S["fluke"]
        log("    OOS by year: " + "; ".join(
            f"{y}: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f} ${v['total_pnl_usd']:+,.0f}" for y, v in S["by_period"].items()))
        log(f"    fluke (drop best year {f['best_period']}): Sh {f['sharpe']:+.3f} CI[{f['sharpe_ci'][0]:+.3f},{f['sharpe_ci'][1]:+.3f}]  "
            f"PF {f['pf']:.3f} CI[{f['pf_ci'][0]:.3f},{f['pf_ci'][1]:.3f}] -> {'PASS' if f['gate4_after_drop'] else 'FAIL'};  "
            + "  ".join(f"L={L}: {'PASS' if v['gate4'] else 'FAIL'}" for L, v in S["boot_L_sens"].items()))
    return S


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (pd.Timestamp,)):
        return str(o)
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    return o


# =========================================================================== b_v DIAGNOSTICS (fresh)
def b_full_sample(x: np.ndarray, y: np.ndarray, valid: np.ndarray, keys: list) -> dict:
    """Per-venue full-sample b_v with Newey-West t and a moving-block bootstrap 95% CI.

    DIAGNOSTIC ONLY -- the backtest never uses these (it uses the causal expanding fits).
    """
    out = {}
    rng = np.random.default_rng(SEED)
    for j, k in enumerate(keys):
        m = valid[:, j]
        xx, yy = x[m, j], y[m, j]
        N = xx.size
        if N < FIT_MIN_PAIRS:
            out[k] = dict(n=int(N), b=None, note="insufficient pairs")
            continue
        xm, ym = xx.mean(), yy.mean()
        den = ((xx - xm) ** 2).sum()
        b = float(((xx - xm) * (yy - ym)).sum() / den)
        a = float(ym - b * xm)
        e = yy - (a + b * xx)
        z = (xx - xm) * e
        L = int(np.floor(4 * (N / 100) ** (2 / 9)))          # Newey-West standard lag rule
        S0 = float((z ** 2).sum())
        for l in range(1, max(L, 1) + 1):
            w = 1.0 - l / (L + 1)
            S0 += 2.0 * w * float((z[l:] * z[:-l]).sum())
        se = float(np.sqrt(max(S0, 0.0)) / den)
        # moving-block bootstrap CI on b
        Lb = min(BOOT_L, max(2, N // 10))
        nb = int(np.ceil(N / Lb))
        off = np.arange(Lb)
        st = rng.integers(0, N - Lb + 1, size=(B_BOOT_B, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(B_BOOT_B, -1)[:, :N]
        XB, YB = xx[idx], yy[idx]
        xbm, ybm = XB.mean(1, keepdims=True), YB.mean(1, keepdims=True)
        dnb = ((XB - xbm) ** 2).sum(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            bb = ((XB - xbm) * (YB - ybm)).sum(1) / dnb
        bb = bb[np.isfinite(bb)]
        out[k] = dict(n=int(N), b=b, a=a, se_nw=se, t_nw=(b / se if se > 0 else None),
                      ci95=[float(np.percentile(bb, 2.5)), float(np.percentile(bb, 97.5))],
                      half_life_days=(float(np.log(0.5) / np.log(abs(1 + b))) if -2 < b < 0 else None),
                      reliably_negative=bool(np.percentile(bb, 97.5) < 0))
    return out


def oos_forecast_quality(uni: Uni, ubar: np.ndarray, a: np.ndarray, b: np.ndarray, nob: np.ndarray) -> dict:
    """Is the 1-day-ahead utilisation forecast actually informative OUT OF SAMPLE?

    Uses ONLY the causal expanding fits (the ones the backtest uses).  Compared against the
    zero-change (random-walk) forecast, which is the plug-in control's implicit forecast.
    """
    n, m = uni.n, uni.m
    res = {}
    P_all, A_all = [], []
    for j in range(m):
        pr, ac = [], []
        for t in range(n - 1):
            if not (uni.exists[t, j] and uni.exists[t + 1, j]):
                continue
            if not (np.isfinite(b[t, j]) and np.isfinite(ubar[t, j]) and nob[t, j] >= FIT_MIN_PAIRS):
                continue
            phi = float(np.clip(1.0 + b[t, j], *PHI_CLIP))
            pred = np.clip(ubar[t, j] + phi * (uni.u[t, j] - ubar[t, j]), 0.0, 1.0) - uni.u[t, j]
            pr.append(pred)
            ac.append(uni.u[t + 1, j] - uni.u[t, j])
        pr, ac = np.array(pr), np.array(ac)
        if pr.size < 30:
            res[uni.keys[j]] = dict(n=int(pr.size), note="too few OOS points")
            continue
        sse = float(((ac - pr) ** 2).sum())
        sst = float((ac ** 2).sum())                  # random-walk (zero-change) benchmark
        res[uni.keys[j]] = dict(n=int(pr.size), oos_r2_vs_rw=float(1 - sse / sst) if sst > 0 else None,
                                corr=float(np.corrcoef(pr, ac)[0, 1]) if pr.std() > 0 else None,
                                sign_acc=float(np.mean(np.sign(pr) == np.sign(ac))),
                                mean_abs_pred=float(np.abs(pr).mean()), mean_abs_act=float(np.abs(ac).mean()))
        P_all.append(pr)
        A_all.append(ac)
    if P_all:
        P, A = np.concatenate(P_all), np.concatenate(A_all)
        sse, sst = float(((A - P) ** 2).sum()), float((A ** 2).sum())
        res["_pooled"] = dict(n=int(P.size), oos_r2_vs_rw=float(1 - sse / sst) if sst > 0 else None,
                              corr=float(np.corrcoef(P, A)[0, 1]), sign_acc=float(np.mean(np.sign(P) == np.sign(A))))
    return res


# =========================================================================== MAIN
def main(args):
    T0 = time.time()
    log("=" * 118)
    log("PAPER CANDIDATE: Utilization Reaction-Speed Rate Forecast (fitted flow response)")
    log("  Bertucci et al., Math. Finance 2025 / SSRN 4802776 (PRIMARY reaction speed)")
    log("  Baude, Challet, Muni Toke, arXiv:2502.19862 (SECONDARY, pre-registered as secondary: rate gap)")
    log("  SIMPLIFICATION: only the reduced-form empirical regularity is implemented.  Neither paper's")
    log("  optimal-control / Riccati / deep-learning apparatus is reproduced.  A negative result here")
    log("  falsifies the TRADEABILITY of the reduced-form regularity, not the papers' own theorems.")
    log("  DISTINCT FROM the closed Morpho candidate: Morpho projected the IRM's OWN DETERMINISTIC drift")
    log("  (rateAtTarget adapting at fixed u); here the curves are STATIC and what is forecast is the")
    log("  STOCHASTIC state u itself.  The Morpho version returned clears_bar=FALSE -> prior UNFAVOURABLE.")
    log("=" * 118)
    log(f"run_utc = {pd.Timestamp.now('UTC')}")
    log("")
    log("PRE-REGISTERED (fixed before the first run): "
        f"UBAR_WIN={UBAR_WIN}(minp {UBAR_MINP}) FIT_MIN_PAIRS={FIT_MIN_PAIRS} H_FCST={H_FCST} "
        f"PHI_CLIP={PHI_CLIP} K_MEAN={K_MEAN} H_HOLD={H_HOLD} DECISION_LAG={DECISION_LAG}")
    log(f"                 TIERS={TIERS} HEADLINE={HEADLINE_ARM}/{HEADLINE_SCENARIO}/${HEADLINE_TIER:,.0f} "
        f"BOOT L={BOOT_L} B={BOOT_B} SEED={SEED}  OOS=calendar year")
    log("")

    # ------------------------------------------------------------------ data
    log("[1] loading real on-disk data (no panel refetch) ...")
    grid = load_grid()
    dates = grid.index
    eth = load_eth_price(dates)
    prices = load_token_prices(dates)
    panel = load_panel()
    uni = Uni(panel, grid, prices, VENUES)
    log(f"    grid {dates[0].date()} .. {dates[-1].date()}  n={uni.n} days  venues={uni.m}")
    for j, k in enumerate(uni.keys):
        e = uni.exists[:, j]
        log(f"      {k:18s} live {int(e.sum()):5d}d  first={str(dates[np.argmax(e)].date()) if e.any() else '-':10s} "
            f"u med {np.nanmedian(uni.u[e, j]):.3f}  r_obs med {np.nanmedian(uni.r_obs[e, j])*100:.2f}%  "
            f"curve={pd.Series(uni.csrc[e, j]).mode().iat[0] if e.any() else '-'}")
    log(f"    token USD price ranges: " + "  ".join(
        f"{t}[{prices[t].min():.4f},{prices[t].max():.4f}]" for t in BOOKS))

    # ------------------------------------------------------------------ costs
    log("")
    log("[2] REAL cost model ...")
    fees = read_swap_fees()
    log(f"    on-chain swap fees read {fees['read_utc']} via {RPC}:")
    log(f"      Uniswap v3 USDC/USDT pool {UNIV3_USDC_USDT_POOL} fee() -> {fees['univ3_bps']:.2f} bp")
    log(f"      Curve 3pool               {CURVE_3POOL} fee() -> {fees['curve_bps']:.2f} bp")
    assert abs(fees["univ3_bps"] - SWAP_FEE_BPS["stable_stable"]) < 0.01, "UniV3 fee changed vs pre-registration"
    assert abs(fees["curve_bps"] - SWAP_FEE_BPS["dai_leg"]) < 0.01, "Curve fee changed vs pre-registration"
    swap_df = measure_swap_units(grid, args.refresh_swap_gas)
    uq = gas_unit_quantiles(swap_df if len(swap_df) else None)
    for k, v in uq.items():
        log(f"      units {k:16s} n={v['n']:4d}  p25={v['p25']:9,.0f} p50={v['p50']:9,.0f} p75={v['p75']:9,.0f}   {v['source'][:70]}")
    bf = grid["basefee_gwei"].astype(float)
    log(f"    base fee gwei: median {bf.median():.3f}  p90 {bf.quantile(0.9):.3f}  max {bf.max():.1f}   "
        f"ETH ${eth.min():,.0f}..${eth.max():,.0f}")
    gas_by_scen = {s: gas_table(grid, eth, uq, s) for s in COST_SCENARIOS}
    for s in COST_SCENARIOS:
        g = gas_by_scen[s]
        rot_usd = g["aave_withdraw"] + g["aave_supply"]
        log(f"      {s:12s} median 2-leg rotation gas ${np.median(rot_usd):7.2f}   "
            f"swap gas ${np.median(g['swap']):6.2f}" if "swap" in g else "")

    # ------------------------------------------------------------------ signals
    log("")
    log("[3] fitting the reaction speed (STRICTLY CAUSAL expanding OLS) ...")
    ubar = trailing_mean(uni.u, uni.exists, UBAR_WIN, UBAR_MINP)
    n, m = uni.n, uni.m
    x_own = np.full((n, m), np.nan)
    y_du = np.full((n, m), np.nan)
    valid = np.zeros((n, m), dtype=bool)
    x_own[:] = uni.u - ubar
    y_du[:-1] = uni.u[1:] - uni.u[:-1]
    valid[:-1] = uni.exists[:-1] & uni.exists[1:] & np.isfinite(x_own[:-1]) & np.isfinite(y_du[:-1])
    a_own, b_own, nob_own = expanding_ols(x_own, y_du, valid, FIT_MIN_PAIRS)

    # Baude arm: cross-venue median supply rate as the external reference
    r_masked = np.where(uni.exists, uni.r_obs, np.nan)
    with np.errstate(invalid="ignore"):
        r_ref = np.nanmedian(r_masked, axis=1)
    gap = r_masked - r_ref[:, None]
    valid_g = np.zeros((n, m), dtype=bool)
    valid_g[:-1] = uni.exists[:-1] & uni.exists[1:] & np.isfinite(gap[:-1]) & np.isfinite(y_du[:-1])
    a_gap, b_gap, nob_gap = expanding_ols(gap, y_du, valid_g, FIT_MIN_PAIRS)

    bstats = b_full_sample(x_own, y_du, valid, uni.keys)
    log("    PER-VENUE FITTED REACTION SPEED b_v (full sample, DIAGNOSTIC -- the backtest uses causal fits)")
    log(f"      {'venue':18s} {'n':>5s} {'b_v':>9s} {'NW t':>8s} {'95% CI':>22s} {'half-life':>10s}  reliably<0")
    for k, v in bstats.items():
        if v.get("b") is None:
            log(f"      {k:18s} {v['n']:5d}   ---  {v.get('note','')}")
            continue
        hl = f"{v['half_life_days']:.1f}d" if v["half_life_days"] else "   -"
        log(f"      {k:18s} {v['n']:5d} {v['b']:+9.4f} {v['t_nw']:+8.2f} "
            f"[{v['ci95'][0]:+9.4f},{v['ci95'][1]:+9.4f}] {hl:>10s}  {'YES' if v['reliably_negative'] else 'no'}")
    nneg = sum(1 for v in bstats.values() if v.get("reliably_negative"))
    log(f"    -> {nneg}/{len([v for v in bstats.values() if v.get('b') is not None])} venues have a RELIABLY NEGATIVE b_v")

    # Baude paper-regularity check: net flows on the rate gap
    log("    BAUDE REGULARITY CHECK -- realised net flows regressed on the cross-venue rate gap:")
    flow_reg = {}
    dS = np.full((n, m), np.nan)
    dB = np.full((n, m), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        dS[:-1] = (uni.S[1:] - uni.S[:-1]) / uni.S[:-1]
        dB[:-1] = (uni.B[1:] - uni.B[:-1]) / uni.B[:-1]
    for nm_, arr in (("delta_u", y_du), ("delta_S_frac", dS), ("delta_B_frac", dB)):
        vv = np.zeros((n, m), dtype=bool)
        vv[:-1] = uni.exists[:-1] & uni.exists[1:] & np.isfinite(gap[:-1]) & np.isfinite(arr[:-1])
        st = b_full_sample(gap, arr, vv, uni.keys)
        pooled_x = np.concatenate([gap[vv[:, j], j] for j in range(m)])
        pooled_y = np.concatenate([arr[vv[:, j], j] for j in range(m)])
        pb = float(np.polyfit(pooled_x, pooled_y, 1)[0]) if pooled_x.size > 50 else None
        flow_reg[nm_] = dict(per_venue=st, pooled_slope=pb, pooled_n=int(pooled_x.size))
        nn = sum(1 for v in st.values() if v.get("reliably_negative"))
        log(f"      {nm_:14s} pooled slope {pb:+.6f} (n={pooled_x.size})  reliably-negative venues {nn}/{m}")

    log("")
    log("[4] building signals ...")
    sig_react = reactive_signal(uni, K_MEAN)
    sig_plug = plugin_signal(uni)
    rhat, uhat_m, phi_u, clip_flag, used_fit = forecast_rates_primary(uni, ubar, a_own, b_own, nob_own)
    rhat_gap, used_gap = forecast_rates_secondary(uni, gap, a_gap, b_gap, nob_gap)
    tot_dec = int(uni.exists.sum())
    log(f"    PRIMARY forecast used on {int(used_fit.sum()):,}/{tot_dec:,} venue-days "
        f"({100*used_fit.sum()/tot_dec:.1f}%); plug-in fallback elsewhere (fit not yet available)")
    log(f"    bug check (c) phi clip: raw phi=1+b outside {PHI_CLIP} on "
        f"{int(clip_flag.sum()):,}/{max(int(used_fit.sum()),1):,} fitted venue-days "
        f"({100*clip_flag.sum()/max(used_fit.sum(),1):.3f}%)")
    fp = phi_u[np.isfinite(phi_u)]
    log(f"    phi used: median {np.median(fp):.4f}  p5 {np.percentile(fp,5):.4f}  p95 {np.percentile(fp,95):.4f}  "
        f"-> implied median 1-day mean reversion {100*(1-np.median(fp)):.2f}%/day")
    log(f"    SECONDARY (Baude gap) forecast used on {int(used_gap.sum()):,}/{tot_dec:,} venue-days")

    oosq = oos_forecast_quality(uni, ubar, a_own, b_own, nob_own)
    p = oosq.get("_pooled", {})
    log(f"    OOS 1-day utilisation forecast quality (causal fits only, pooled n={p.get('n')}): "
        f"R2 vs random-walk {p.get('oos_r2_vs_rw'):+.5f}  corr {p.get('corr'):+.4f}  sign-acc {p.get('sign_acc'):.4f}")
    for k in uni.keys:
        v = oosq.get(k, {})
        if v.get("oos_r2_vs_rw") is None:
            continue
        log(f"        {k:18s} n={v['n']:5d}  R2vsRW {v['oos_r2_vs_rw']:+.5f}  corr {v['corr']:+.4f}  sign {v['sign_acc']:.3f}")

    # ------------------------------------------------------------------ arms
    log("")
    log("[5] running the rotation engines ...")
    BOOK_IDX = {t: [j for j in range(uni.m) if uni.tokens[j] == t] for t in BOOKS}
    UNI_BOOK = {t: uni.sub(ix) for t, ix in BOOK_IDX.items()}
    SIG_BOOK = {t: {nm: s[:, BOOK_IDX[t]] for nm, s in
                    dict(forecast=rhat, reactive=sig_react, plugin=sig_plug, gap_secondary=rhat_gap).items()}
                for t in BOOKS}
    log("    ARM_B books: " + "; ".join(f"{t}={[uni.keys[j] for j in BOOK_IDX[t]]}" for t in BOOKS))
    SIGS = {"forecast": rhat, "reactive": sig_react, "plugin": sig_plug, "gap_secondary": rhat_gap}

    def graded(arm: str, scen: str, tier: float, **kw) -> dict:
        """Run every policy for one (arm, scenario, tier) and return the graded series.

        WINDOW: start = the last day on which any ROTATION policy first becomes invested.  Static
        benchmarks NEVER move this start (bug check (l)); the best static is chosen only among
        venues already live at the start, so it is a like-for-like full-window benchmark.
        """
        gas = gas_by_scen[scen]
        sc = COST_SCENARIOS[scen]
        if arm == "ARM_G":
            runs = {nm: run_rotation(uni, s, tier, gas, sc, fees, allow_swap=True, **kw) for nm, s in SIGS.items()}
            runs["equal"] = run_rotation(uni, None, tier, gas, sc, fees, equal_weight=True, allow_swap=True, **kw)
            statics = {uni.keys[j]: run_rotation(uni, None, tier, gas, sc, fees, fixed_venue=j, **kw)
                       for j in range(uni.m)}
            firsts = [r["first"] for r in runs.values() if r["first"] >= 0]
            d0 = max(firsts) if firsts else 0
            live = np.zeros(uni.n, dtype=bool)
            live[d0:uni.n - 1] = True
            elig = {k: r for k, r in statics.items() if 0 <= r["first"] <= d0}
            best_key = max(elig, key=lambda k: elig[k]["net"][live].sum())
            n_rot = {nm: runs[nm]["n_rot"] for nm in runs}
            n_swap = {nm: runs[nm]["n_swap"] for nm in runs}
        else:
            # three independent within-token books, each funded with tier/3, P&L summed
            per = tier / len(BOOKS)
            sub_runs = {t: {nm: run_rotation(UNI_BOOK[t], s, per, gas, sc, fees, **kw)
                            for nm, s in SIG_BOOK[t].items()} for t in BOOKS}
            for t in BOOKS:
                sub_runs[t]["equal"] = run_rotation(UNI_BOOK[t], None, per, gas, sc, fees, equal_weight=True, **kw)
            names = list(sub_runs[BOOKS[0]].keys())
            runs = {nm: dict(net=sum(sub_runs[t][nm]["net"] for t in BOOKS),
                             gas=sum(sub_runs[t][nm]["gas"] for t in BOOKS),
                             pos=sub_runs[BOOKS[0]][nm]["pos"],
                             first=max(sub_runs[t][nm]["first"] for t in BOOKS),
                             n_rot=sum(sub_runs[t][nm]["n_rot"] for t in BOOKS),
                             n_swap=0) for nm in names}
            statics = {}
            for t in BOOKS:
                for jj, j in enumerate(BOOK_IDX[t]):
                    statics[uni.keys[j]] = run_rotation(UNI_BOOK[t], None, per, gas, sc, fees, fixed_venue=jj, **kw)
            firsts = [r["first"] for r in runs.values() if r["first"] >= 0]
            d0 = max(firsts) if firsts else 0
            live = np.zeros(uni.n, dtype=bool)
            live[d0:uni.n - 1] = True
            # best static for ARM_B: the best live-at-d0 venue in EACH book, summed (like-for-like)
            bs_net = np.zeros(uni.n)
            bs_keys = []
            for t in BOOKS:
                cand = {uni.keys[j]: statics[uni.keys[j]] for j in BOOK_IDX[t]
                        if 0 <= statics[uni.keys[j]]["first"] <= d0}
                bk = max(cand, key=lambda k: cand[k]["net"][live].sum())
                bs_net += cand[bk]["net"]
                bs_keys.append(bk)
            statics["_best_per_book"] = dict(net=bs_net, first=d0)
            best_key = "_best_per_book"
            n_rot = {nm: runs[nm]["n_rot"] for nm in runs}
            n_swap = {nm: 0 for nm in runs}
            statics["_best_per_book_members"] = bs_keys
        cov = live.sum() / (uni.n - 1)
        assert cov >= 0.95, f"graded window covers only {cov:.1%} of the panel (gate 2 violation)"
        return dict(runs=runs, statics=statics, best_static=best_key, live=live, d0=d0,
                    n_rot=n_rot, n_swap=n_swap, coverage=float(cov))

    ARMS = {"ARM_G": dict(label="GLOBAL cross-token (10 venues) -- literal spec, HEADLINE"),
            "ARM_B": dict(label="PER-BOOK: 3 independent within-token rotations, tier/3 each -- swap-free")}

    stats: dict = {}
    for arm in ARMS:
        stats[arm] = {}
        log("")
        log("-" * 118)
        log(f"### {arm}: {ARMS[arm]['label']}")
        log("-" * 118)
        for scen in COST_SCENARIOS:
            stats[arm][scen] = {}
            for tier in TIERS:
                G = graded(arm, scen, tier)
                idx = uni.dates[G["live"]]
                F = G["runs"]["forecast"]["net"][G["live"]]
                R = G["runs"]["reactive"]["net"][G["live"]]
                PU = G["runs"]["plugin"]["net"][G["live"]]
                E = G["runs"]["equal"]["net"][G["live"]]
                BS = G["statics"][G["best_static"]]["net"][G["live"]]
                GP = G["runs"]["gap_secondary"]["net"][G["live"]]
                head = (scen == HEADLINE_SCENARIO and tier == HEADLINE_TIER)
                q = not head
                if head:
                    log("")
                    log(f"  ===== HEADLINE CELL: {scen}, ${tier:,.0f} =====")
                    log(f"  rotations: forecast {G['runs']['forecast']['n_rot']} (swaps {G['runs']['forecast']['n_swap']}), "
                        f"reactive {G['runs']['reactive']['n_rot']} (swaps {G['runs']['reactive']['n_swap']}), "
                        f"plugin {G['runs']['plugin']['n_rot']}, gap {G['runs']['gap_secondary']['n_rot']}")
                    log(f"  best static venue (ex post) = {G['best_static']}")
                    log(f"  absolute annualised yield on ${tier:,.0f}: forecast {F.sum()/len(F)*PPY/tier*100:+.3f}%  "
                        f"reactive {R.sum()/len(R)*PPY/tier*100:+.3f}%  plugin {PU.sum()/len(PU)*PPY/tier*100:+.3f}%  "
                        f"equal {E.sum()/len(E)*PPY/tier*100:+.3f}%  best-static {BS.sum()/len(BS)*PPY/tier*100:+.3f}%")
                cell = dict(
                    excess_vs_reactive=full_stats(idx, F - R, f"{arm} {scen} ${tier:,.0f}: FORECAST minus REACTIVE (i) [PRIMARY]", quiet=q),
                    excess_vs_plugin=full_stats(idx, F - PU, f"{arm} {scen} ${tier:,.0f}: FORECAST minus PLUG-IN (ii)", quiet=q),
                    excess_vs_best_static=full_stats(idx, F - BS, f"{arm} {scen} ${tier:,.0f}: FORECAST minus BEST-STATIC (iii)", quiet=q),
                    excess_vs_equal=full_stats(idx, F - E, f"{arm} {scen} ${tier:,.0f}: FORECAST minus EQUAL-WEIGHT (iv)", quiet=q),
                    secondary_gap_vs_reactive=full_stats(idx, GP - R, f"{arm} {scen} ${tier:,.0f}: GAP-SECONDARY minus REACTIVE (i)", quiet=q),
                    secondary_gap_vs_forecast=full_stats(idx, GP - F, f"{arm} {scen} ${tier:,.0f}: GAP-SECONDARY minus PRIMARY forecast", quiet=q),
                    control_reactive_vs_best_static=full_stats(idx, R - BS, f"{arm} {scen} ${tier:,.0f}: REACTIVE minus BEST-STATIC (context)", quiet=q),
                    best_static=G["best_static"], n_days=int(len(F)), start=str(idx[0].date()), end=str(idx[-1].date()),
                    panel_coverage=G["coverage"],
                    n_rot=dict(forecast=G["runs"]["forecast"]["n_rot"], reactive=G["runs"]["reactive"]["n_rot"],
                               plugin=G["runs"]["plugin"]["n_rot"], gap=G["runs"]["gap_secondary"]["n_rot"],
                               forecast_swaps=G["runs"]["forecast"]["n_swap"], reactive_swaps=G["runs"]["reactive"]["n_swap"]),
                    abs_ann_pct=dict(forecast=float(F.sum() / len(F) * PPY / tier * 100),
                                     reactive=float(R.sum() / len(R) * PPY / tier * 100),
                                     plugin=float(PU.sum() / len(PU) * PPY / tier * 100),
                                     equal=float(E.sum() / len(E) * PPY / tier * 100),
                                     best_static=float(BS.sum() / len(BS) * PPY / tier * 100),
                                     gap=float(GP.sum() / len(GP) * PPY / tier * 100)),
                )
                stats[arm][scen][f"{tier:.0f}"] = cell
            # compact tier table per scenario
            log(f"  [{arm}/{scen}] FORECAST minus REACTIVE across capital tiers:")
            for tier in TIERS:
                c = stats[arm][scen][f"{tier:.0f}"]["excess_vs_reactive"]
                log(f"      ${tier:>12,.0f}  Sh {c['sharpe']:+8.3f} CI[{c['sharpe_ci'][0]:+8.3f},{c['sharpe_ci'][1]:+8.3f}]  "
                    f"PF {c['pf']:7.3f} CI[{c['pf_ci'][0]:6.3f},{c['pf_ci'][1]:8.3f}]  ann ${c['ann_pnl_usd']:+10.0f}  "
                    f"gate4 {'PASS' if c['gate4'] else 'FAIL'}  fluke {'PASS' if c['fluke']['gate4_after_drop'] else 'FAIL'}")

    HEAD = stats[HEADLINE_ARM][HEADLINE_SCENARIO][f"{HEADLINE_TIER:.0f}"]
    hs = HEAD["excess_vs_reactive"]
    clears = bool(hs["gate4"] and hs["fluke"]["gate4_after_drop"])

    # ------------------------------------------------------------------ bug checks
    log("")
    log("=" * 118)
    log("BUG-CLASS CHECKS (what was specifically checked, and what it found)")
    log("=" * 118)
    bug = {}
    gasT = gas_by_scen[HEADLINE_SCENARIO]
    scT = COST_SCENARIOS[HEADLINE_SCENARIO]

    # (a) LOOK-AHEAD via synthetic future spike injection
    j_inj = uni.keys.index("aave_v3_DAI")
    d_inj = int(np.searchsorted(uni.dates, pd.Timestamp("2025-06-02", tz="UTC")))
    u_bak = uni.u.copy()
    base = run_rotation(uni, rhat, HEADLINE_TIER, gasT, scT, fees)
    uni.u[d_inj:, j_inj] = np.clip(uni.u[d_inj:, j_inj] + 0.25, 0.0, 1.0)
    uni._vs = {}
    ub2 = trailing_mean(uni.u, uni.exists, UBAR_WIN, UBAR_MINP)
    x2 = uni.u - ub2
    y2 = np.full((n, m), np.nan)
    y2[:-1] = uni.u[1:] - uni.u[:-1]
    v2 = np.zeros((n, m), dtype=bool)
    v2[:-1] = uni.exists[:-1] & uni.exists[1:] & np.isfinite(x2[:-1]) & np.isfinite(y2[:-1])
    a2, b2, nb2 = expanding_ols(x2, y2, v2, FIT_MIN_PAIRS)
    r2, _, _, _, _ = forecast_rates_primary(uni, ub2, a2, b2, nb2)
    inj = run_rotation(uni, r2, HEADLINE_TIER, gasT, scT, fees)
    uni.u = u_bak
    uni._vs = {}
    pre_same = bool(np.array_equal(base["pos"][:d_inj + 1], inj["pos"][:d_inj + 1]))
    post_diff = int((base["pos"][d_inj + 1:] != inj["pos"][d_inj + 1:]).sum())
    bug["a_lookahead_injection"] = dict(
        venue="aave_v3_DAI", inject_date=str(uni.dates[d_inj].date()), delta_u=0.25,
        positions_identical_up_to_and_including_injection_day=pre_same,
        position_days_changed_after=post_diff, verdict="PASS" if pre_same and post_diff > 0 else "FAIL")
    log(f"(a) LOOK-AHEAD injection (+0.25 u on aave_v3_DAI from {uni.dates[d_inj].date()} onward):")
    log(f"      positions on/before the injection day identical: {pre_same}   position-days changed after: {post_diff}")
    log(f"      -> {'PASS -- the signal cannot see the future' if pre_same and post_diff>0 else 'FAIL'}")

    # (a2) cumulative-moment OLS == naive refit
    jj, tt = 0, 800
    kk = tt - 1
    mm = valid[:kk, jj]
    xs, ys = x_own[:kk, jj][mm], y_du[:kk, jj][mm]
    bn = float(np.polyfit(xs, ys, 1)[0])
    bug["a2_expanding_ols_matches_naive_refit"] = dict(cum=float(b_own[tt, jj]), naive=bn,
                                                       abs_diff=abs(b_own[tt, jj] - bn), verdict="PASS" if abs(b_own[tt, jj] - bn) < 1e-10 else "FAIL")
    log(f"(a2) cumulative-moment expanding OLS vs naive refit at t={tt}, venue {uni.keys[jj]}: "
        f"{b_own[tt,jj]:.12f} vs {bn:.12f}  diff {abs(b_own[tt,jj]-bn):.2e} -> "
        f"{'PASS' if abs(b_own[tt,jj]-bn)<1e-10 else 'FAIL'}")

    # (b) OFF-BY-ONE in the delta_u alignment and the return alignment
    j0 = uni.keys.index("aave_v3_USDC")
    t0 = 500
    ok_du = abs(y_du[t0, j0] - (uni.u[t0 + 1, j0] - uni.u[t0, j0])) < 1e-15
    ok_ret = abs(uni.ret[t0, j0] - (uni.index[t0 + 1, j0] / uni.index[t0, j0] - 1.0)) < 1e-15
    # the pair used at decision date t has its TARGET observed at t-1 at the latest
    last_pair_target = None
    for s in range(n - 1):
        if valid[s, j0]:
            last_pair_target = s + 1
    kchk = 900
    npairs_used = int(valid[:kchk - 1, j0].sum())
    max_target_idx = max([s + 1 for s in range(kchk - 1) if valid[s, j0]], default=-1)
    ok_causal = max_target_idx <= kchk - 1
    # shifting the return series one day EARLIER must destroy the excess (a real off-by-one would help it)
    uni_shift = uni.sub(list(range(uni.m)))
    uni_shift.ret = np.r_[uni.ret[1:], np.full((1, m), np.nan)]
    sh_f = run_rotation(uni_shift, rhat, HEADLINE_TIER, gasT, scT, fees)
    sh_r = run_rotation(uni_shift, sig_react, HEADLINE_TIER, gasT, scT, fees)
    lv = np.zeros(n, dtype=bool)
    lv[max(sh_f["first"], sh_r["first"]):n - 1] = True
    shifted_ex = summarise((sh_f["net"] - sh_r["net"])[lv], "  (b) return series shifted 1d EARLIER: excess", quiet=True)
    bug["b_off_by_one"] = dict(delta_u_alignment_ok=bool(ok_du), realised_return_alignment_ok=bool(ok_ret),
                               fit_target_index_max=int(max_target_idx), decision_index=kchk, causal_ok=bool(ok_causal),
                               pairs_used_at_t900=npairs_used,
                               shifted_return_excess_sharpe=shifted_ex["sharpe"], shifted_return_excess_pf=shifted_ex["pf"],
                               verdict="PASS" if (ok_du and ok_ret and ok_causal) else "FAIL")
    log(f"(b) OFF-BY-ONE: delta_u[t] == u[t+1]-u[t] : {ok_du};  ret[t] == index[t+1]/index[t]-1 : {ok_ret}")
    log(f"      at decision t=900 the newest fitted pair's TARGET sits at index {max_target_idx} (<= 899 required): {ok_causal}")
    log(f"      control: shifting realised returns 1 day EARLIER gives excess Sh {shifted_ex['sharpe']:+.3f} "
        f"PF {shifted_ex['pf']:.3f} (a genuine off-by-one would IMPROVE, not degrade, the headline)")

    # (c) phi clip -- already logged; recorded
    bug["c_phi_clip"] = dict(clip_bounds=list(PHI_CLIP), fitted_venue_days=int(used_fit.sum()),
                             clipped_venue_days=int(clip_flag.sum()),
                             clipped_pct=float(100 * clip_flag.sum() / max(used_fit.sum(), 1)),
                             phi_median=float(np.median(fp)), phi_p5=float(np.percentile(fp, 5)),
                             phi_p95=float(np.percentile(fp, 95)),
                             raw_phi_min=float(np.nanmin(1 + b_own)), raw_phi_max=float(np.nanmax(1 + b_own)),
                             verdict="PASS")
    log(f"(c) PHI EXPLOSION CLIP: raw phi=1+b ranged [{np.nanmin(1+b_own):+.4f},{np.nanmax(1+b_own):+.4f}]; "
        f"clipped on {int(clip_flag.sum())} of {int(used_fit.sum())} fitted venue-days "
        f"({100*clip_flag.sum()/max(used_fit.sum(),1):.3f}%)")

    # (d) SURVIVORSHIP / date-conditional universe
    viol = []
    for j in range(m):
        fd = int(np.argmax(uni.exists[:, j])) if uni.exists[:, j].any() else n
        held_before = int((base["pos"][:fd] == j).sum())
        if held_before:
            viol.append((uni.keys[j], held_before))
    fluid_first = int(np.argmax(uni.exists[:, uni.keys.index("fluid_USDC")]))
    euler_first = int(np.argmax(uni.exists[:, uni.keys.index("euler_v2_USDC")]))
    bug["d_survivorship_date_conditional"] = dict(
        violations=viol, fluid_USDC_first_day_index=fluid_first, euler_v2_USDC_first_day_index=euler_first,
        fluid_first_date=str(uni.dates[fluid_first].date()), euler_first_date=str(uni.dates[euler_first].date()),
        venues_per_day_min=int(uni.exists.sum(1).min()), venues_per_day_max=int(uni.exists.sum(1).max()),
        verdict="PASS" if not viol else "FAIL")
    log(f"(d) SURVIVORSHIP: argmax universe is date-conditional.  Fluid enters at day index {fluid_first} "
        f"({uni.dates[fluid_first].date()}), Euler at {euler_first} ({uni.dates[euler_first].date()}); "
        f"live venues/day range {uni.exists.sum(1).min()}..{uni.exists.sum(1).max()}")
    log(f"      venue-days held BEFORE a venue's first live date: {viol if viol else 'NONE'} -> "
        f"{'PASS' if not viol else 'FAIL'}")

    # (e) COST SIGN
    f_free = run_rotation(uni, rhat, HEADLINE_TIER, gasT, scT, fees, gas_on=False)
    f_paid = base
    dd_cost = float(f_free["net"].sum() - f_paid["net"].sum())
    tot_gas = float(f_paid["gas"].sum())
    scen_costs = {s: float(run_rotation(uni, rhat, HEADLINE_TIER, gas_by_scen[s], COST_SCENARIOS[s], fees)["gas"].sum())
                  for s in COST_SCENARIOS}
    mono = scen_costs["optimistic"] <= scen_costs["typical"] <= scen_costs["pessimistic"]
    bug["e_cost_sign"] = dict(gas_free_minus_paid_usd=dd_cost, total_gas_charged_usd=tot_gas,
                              equal=bool(abs(dd_cost - tot_gas) < 1e-6), scenario_costs_usd=scen_costs,
                              monotone_optimistic_le_typical_le_pessimistic=bool(mono),
                              verdict="PASS" if (dd_cost > 0 and abs(dd_cost - tot_gas) < 1e-6 and mono) else "FAIL")
    log(f"(e) COST SIGN: turning gas OFF raises P&L by ${dd_cost:,.2f}, exactly the ${tot_gas:,.2f} charged "
        f"(match: {abs(dd_cost-tot_gas)<1e-6}).  Scenario totals optimistic ${scen_costs['optimistic']:,.0f} "
        f"<= typical ${scen_costs['typical']:,.0f} <= pessimistic ${scen_costs['pessimistic']:,.0f}: {mono}")

    # (f) CHERRY-PICKED WINDOW
    HL = stats[HEADLINE_ARM][HEADLINE_SCENARIO][f"{HEADLINE_TIER:.0f}"]["excess_vs_reactive"]
    Gh = graded(HEADLINE_ARM, HEADLINE_SCENARIO, HEADLINE_TIER)
    idxh = uni.dates[Gh["live"]]
    exh = (Gh["runs"]["forecast"]["net"] - Gh["runs"]["reactive"]["net"])[Gh["live"]]
    start_sub = {}
    for y in (2023, 2024, 2025):
        msk = idxh.year >= y
        if msk.sum() > 200:
            s = summarise(exh[msk], f"  (f) start {y}: excess vs reactive", quiet=True)
            start_sub[str(y)] = dict(days=int(msk.sum()), sharpe=s["sharpe"], pf=s["pf"], gate4=s["gate4"])
    drop_each = {}
    for y in sorted(set(idxh.year.tolist())):
        msk = idxh.year != y
        if msk.sum() > 200:
            s = summarise(exh[msk], f"  drop {y}", quiet=True)
            drop_each[str(y)] = dict(days=int(msk.sum()), sharpe=s["sharpe"], pf=s["pf"], gate4=s["gate4"])
    bug["f_cherry_picked_window"] = dict(start_year_subsamples=start_sub, drop_each_year=drop_each,
                                         all_start_windows_pass=bool(all(v["gate4"] for v in start_sub.values())),
                                         all_drop_one_year_pass=bool(all(v["gate4"] for v in drop_each.values())))
    log("(f) CHERRY-PICKED WINDOW: excess vs reactive, headline cell")
    log("      start-year subsamples: " + "; ".join(
        f"{y}+: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f} {'PASS' if v['gate4'] else 'FAIL'}" for y, v in start_sub.items()))
    log("      drop-one-year:         " + "; ".join(
        f"-{y}: Sh {v['sharpe']:+.2f} PF {v['pf']:.2f} {'PASS' if v['gate4'] else 'FAIL'}" for y, v in drop_each.items()))

    # (g) LAG SWEEP -- peeking must help, extra lag must hurt (if the signal is real)
    lag_sw = {}
    for lg in (0, 1, 2, 3):
        fr = run_rotation(uni, rhat, HEADLINE_TIER, gasT, scT, fees, lag=lg)
        rr = run_rotation(uni, sig_react, HEADLINE_TIER, gasT, scT, fees, lag=lg)
        lv = np.zeros(n, dtype=bool)
        lv[max(fr["first"], rr["first"]):n - 1] = True
        s = summarise((fr["net"] - rr["net"])[lv], f"  lag={lg}", quiet=True)
        lag_sw[lg] = dict(sharpe=s["sharpe"], pf=s["pf"], ann=s["ann_pnl_usd"], gate4=s["gate4"])
    bug["g_lag_sweep"] = lag_sw
    log("(g) LAG SWEEP (excess vs reactive; lag=1 is the pre-registered rule, lag=0 peeks at the same-day block):")
    for lg, v in lag_sw.items():
        log(f"      lag={lg}: Sh {v['sharpe']:+8.3f}  PF {v['pf']:7.3f}  ann ${v['ann']:+9.0f}  "
            f"{'PASS' if v['gate4'] else 'FAIL'}{'   <-- pre-registered' if lg == DECISION_LAG else ''}")

    # (h) PLACEBO -- random signal must NOT beat the reactive control
    rng = np.random.default_rng(SEED)
    plac = []
    Rref = run_rotation(uni, sig_react, HEADLINE_TIER, gasT, scT, fees)
    for _ in range(20):
        ps = np.where(uni.exists, rng.standard_normal((n, m)) * float(np.nanstd(uni.r_obs)) + np.nanmean(uni.r_obs), np.nan)
        pr = run_rotation(uni, ps, HEADLINE_TIER, gasT, scT, fees)
        lv = np.zeros(n, dtype=bool)
        lv[max(pr["first"], Rref["first"]):n - 1] = True
        plac.append(sharpe_pf((pr["net"] - Rref["net"])[lv])[0])
    bug["h_placebo_random_signal"] = dict(n=20, mean_sharpe=float(np.mean(plac)), max_sharpe=float(np.max(plac)),
                                          headline_sharpe=hs["sharpe"],
                                          headline_exceeds_all_placebos=bool(hs["sharpe"] > np.max(plac)))
    log(f"(h) PLACEBO: 20 random-signal rotations vs the SAME reactive control -> excess Sharpe mean "
        f"{np.mean(plac):+.3f}, max {np.max(plac):+.3f}; headline {hs['sharpe']:+.3f} "
        f"({'above' if hs['sharpe']>np.max(plac) else 'NOT above'} every placebo)")

    # (i) SWAP-COST SENSITIVITY (the only non-measured cost number)
    sw_sens = {}
    for bps in (0.0, 1.0, 2.0, 5.0, 10.0, 25.0):
        sc2 = dict(scT, impact_bps=bps)
        fr = run_rotation(uni, rhat, HEADLINE_TIER, gasT, sc2, fees)
        rr = run_rotation(uni, sig_react, HEADLINE_TIER, gasT, sc2, fees)
        lv = np.zeros(n, dtype=bool)
        lv[max(fr["first"], rr["first"]):n - 1] = True
        s = summarise((fr["net"] - rr["net"])[lv], f"  impact {bps}bp", quiet=True)
        sw_sens[bps] = dict(sharpe=s["sharpe"], pf=s["pf"], ann=s["ann_pnl_usd"], gate4=s["gate4"],
                            n_swap=fr["n_swap"])
    bug["i_swap_impact_sensitivity"] = sw_sens
    log("(i) SWAP PRICE-IMPACT SENSITIVITY (the ONLY non-measured cost number; typical = 1.0 bp):")
    for bps, v in sw_sens.items():
        log(f"      impact {bps:5.1f} bp: Sh {v['sharpe']:+8.3f}  PF {v['pf']:7.3f}  ann ${v['ann']:+9.0f}  "
            f"swaps {v['n_swap']:4d}  {'PASS' if v['gate4'] else 'FAIL'}")

    # (j) SELF-IMPACT HAIRCUT ON/OFF and unanchored-curve variant
    fr = run_rotation(uni, rhat, HEADLINE_TIER, gasT, scT, fees, haircut_on=False)
    rr = run_rotation(uni, sig_react, HEADLINE_TIER, gasT, scT, fees, haircut_on=False)
    lv = np.zeros(n, dtype=bool)
    lv[max(fr["first"], rr["first"]):n - 1] = True
    nohc = summarise((fr["net"] - rr["net"])[lv], "  (j) no self-impact haircut", quiet=True)
    rhat_si, _, _, _, _ = forecast_rates_primary(uni, ubar, a_own, b_own, nob_own, self_impact_cap=HEADLINE_TIER)
    fr2 = run_rotation(uni, rhat_si, HEADLINE_TIER, gasT, scT, fees)
    lv2 = np.zeros(n, dtype=bool)
    lv2[max(fr2["first"], Rref["first"]):n - 1] = True
    si = summarise((fr2["net"] - Rref["net"])[lv2], "  (j) self-impact-aware signal", quiet=True)
    bug["j_grading_variants"] = dict(no_haircut=dict(sharpe=nohc["sharpe"], pf=nohc["pf"], gate4=nohc["gate4"]),
                                     self_impact_aware_signal=dict(sharpe=si["sharpe"], pf=si["pf"], gate4=si["gate4"]))
    log(f"(j) GRADING VARIANTS: no self-impact haircut -> Sh {nohc['sharpe']:+.3f} PF {nohc['pf']:.3f} "
        f"{'PASS' if nohc['gate4'] else 'FAIL'};  self-impact-AWARE signal -> Sh {si['sharpe']:+.3f} "
        f"PF {si['pf']:.3f} {'PASS' if si['gate4'] else 'FAIL'}")

    # (k) is the FORECAST doing anything at all?  compare its positions to the plug-in's
    PL = run_rotation(uni, sig_plug, HEADLINE_TIER, gasT, scT, fees)
    both = (base["pos"] >= 0) & (PL["pos"] >= 0)
    same_frac = float((base["pos"][both] == PL["pos"][both]).mean())
    bothR = (base["pos"] >= 0) & (Rref["pos"] >= 0)
    same_R = float((base["pos"][bothR] == Rref["pos"][bothR]).mean())
    corr_sig = float(np.corrcoef(rhat[uni.exists], sig_plug[uni.exists])[0, 1])
    bug["k_signal_is_distinct"] = dict(pos_agreement_with_plugin=same_frac, pos_agreement_with_reactive=same_R,
                                       corr_rhat_vs_robs=corr_sig,
                                       mean_abs_rhat_minus_robs_bp=float(np.nanmean(np.abs(rhat - sig_plug)) * 1e4))
    log(f"(k) SIGNAL DISTINCTNESS: forecast holds the same venue as the plug-in on {100*same_frac:.1f}% of days, "
        f"same as reactive on {100*same_R:.1f}%; corr(rhat, r_obs) = {corr_sig:.6f}; "
        f"mean |rhat - r_obs| = {np.nanmean(np.abs(rhat-sig_plug))*1e4:.2f} bp APR")

    # (l) GRADING-WINDOW TRUNCATION -- the bug run 1 actually had, and its correction
    st_all = {uni.keys[j]: run_rotation(uni, None, HEADLINE_TIER, gasT, scT, fees, fixed_venue=j) for j in range(m)}
    d0_bad = max([r["first"] for r in list(Gh["runs"].values()) + list(st_all.values()) if r["first"] >= 0])
    lv_bad = np.zeros(n, dtype=bool)
    lv_bad[d0_bad:n - 1] = True
    ex_bad = (Gh["runs"]["forecast"]["net"] - Gh["runs"]["reactive"]["net"])[lv_bad]
    s_bad = summarise(ex_bad, "  (l) buggy window", quiet=True)
    bug["l_grading_window_truncation"] = dict(
        found_in="run 1 of this script",
        description=("window start took the max over rotation runs AND the ten STATIC benchmark runs, so "
                     "euler_v2_USDC (first live 2025-09-25) truncated the headline series to a "
                     f"{int(lv_bad.sum())}-day tail -- a silent rigor-gate-2 (full span) violation"),
        buggy_start=str(uni.dates[d0_bad].date()), buggy_days=int(lv_bad.sum()),
        buggy_sharpe=s_bad["sharpe"], buggy_pf=s_bad["pf"], buggy_gate4=s_bad["gate4"],
        corrected_start=HEAD["start"], corrected_days=HEAD["n_days"],
        corrected_sharpe=hs["sharpe"], corrected_pf=hs["pf"], corrected_gate4=hs["gate4"],
        corrected_panel_coverage=HEAD["panel_coverage"],
        fix=("window start uses ROTATION policies only; best-static chosen among venues live at that "
             "start; assertion enforces >= 95% panel coverage"),
        verdict="FIXED")
    log(f"(l) GRADING-WINDOW TRUNCATION (a real bug this script had in run 1, now fixed):")
    log(f"      buggy window   {uni.dates[d0_bad].date()} .. , {int(lv_bad.sum())} days "
        f"({100*lv_bad.sum()/(n-1):.1f}% of panel): Sh {s_bad['sharpe']:+.3f} PF {s_bad['pf']:.3f} "
        f"{'PASS' if s_bad['gate4'] else 'FAIL'}")
    log(f"      corrected      {HEAD['start']} .. {HEAD['end']}, {HEAD['n_days']} days "
        f"({100*HEAD['panel_coverage']:.1f}% of panel): Sh {hs['sharpe']:+.3f} PF {hs['pf']:.3f} "
        f"{'PASS' if hs['gate4'] else 'FAIL'}")
    log(f"      -> the headline below is the CORRECTED full-span number; both are reported so the")
    log(f"         correction is auditable and the buggy number cannot be mistaken for the result.")

    # (m) WHY does it lose?  Decompose SIGNAL quality from TURNOVER cost.
    def _ex(sig_a, sig_b, **kw):
        ra = run_rotation(uni, sig_a, HEADLINE_TIER, gasT, scT, fees, **kw)
        rb = run_rotation(uni, sig_b, HEADLINE_TIER, gasT, scT, fees, **kw)
        lvx = np.zeros(n, dtype=bool)
        lvx[max(ra["first"], rb["first"]):n - 1] = True
        s = summarise((ra["net"] - rb["net"])[lvx], "  x", quiet=True)
        return s, ra, rb

    s_free, fr_free, rr_free = _ex(rhat, sig_react, gas_on=False)
    s_paid, fr_paid, rr_paid = _ex(rhat, sig_react)
    gas_f = float(fr_paid["gas"].sum())
    gas_r = float(rr_paid["gas"].sum())
    bug["m_signal_vs_turnover_decomposition"] = dict(
        cost_free_excess=dict(sharpe=s_free["sharpe"], pf=s_free["pf"], total_usd=s_free["total_pnl_usd"],
                              gate4=s_free["gate4"]),
        with_cost_excess=dict(sharpe=s_paid["sharpe"], pf=s_paid["pf"], total_usd=s_paid["total_pnl_usd"],
                              gate4=s_paid["gate4"]),
        rotations=dict(forecast=int(fr_paid["n_rot"]), reactive=int(rr_paid["n_rot"]),
                       forecast_swaps=int(fr_paid["n_swap"]), reactive_swaps=int(rr_paid["n_swap"])),
        gas_usd=dict(forecast=gas_f, reactive=gas_r, difference=gas_f - gas_r),
        interpretation=("the share of the loss attributable to extra churn is "
                        f"{100*(gas_f-gas_r)/max(abs(s_paid['total_pnl_usd']),1e-9):.1f}% of the total shortfall"))
    log("(m) WHY IT LOSES -- signal quality vs turnover cost (headline cell):")
    log(f"      COST-FREE excess vs reactive: Sh {s_free['sharpe']:+.3f} PF {s_free['pf']:.3f} "
        f"total ${s_free['total_pnl_usd']:+,.0f}  {'PASS' if s_free['gate4'] else 'FAIL'}")
    log(f"      WITH-COST excess vs reactive: Sh {s_paid['sharpe']:+.3f} PF {s_paid['pf']:.3f} "
        f"total ${s_paid['total_pnl_usd']:+,.0f}  {'PASS' if s_paid['gate4'] else 'FAIL'}")
    log(f"      rotations: forecast {fr_paid['n_rot']} (gas ${gas_f:,.0f}) vs reactive {rr_paid['n_rot']} "
        f"(gas ${gas_r:,.0f});  extra churn costs ${gas_f-gas_r:,.0f} = "
        f"{100*(gas_f-gas_r)/max(abs(s_paid['total_pnl_usd']),1e-9):.1f}% of the shortfall")

    # (n) POST-HOC variant (labelled, does NOT affect clears_bar): smooth the forecast the same way
    #     the reactive control is smoothed, to isolate whether the loss is the forecast or the churn.
    rhat_sm = np.full((n, m), np.nan)
    for j in range(m):
        rr_ = np.where(uni.exists[:, j], rhat[:, j], np.nan)
        rhat_sm[:, j] = np.where(uni.exists[:, j], pd.Series(rr_).rolling(K_MEAN, min_periods=K_MEAN).mean().to_numpy(), np.nan)
    s_sm, fr_sm, _ = _ex(rhat_sm, sig_react)
    lv_sm = np.zeros(n, dtype=bool)
    lv_sm[max(fr_sm["first"], rr_paid["first"]):n - 1] = True
    s_smf = full_stats(uni.dates[lv_sm], (fr_sm["net"] - rr_paid["net"])[lv_sm],
                       "  (n) K7-SMOOTHED forecast minus reactive [POST-HOC]", quiet=True)
    bug["n_posthoc_smoothed_forecast"] = dict(
        status="POST-HOC VARIANT -- pre-registered rule is the unsmoothed forecast; this does NOT set clears_bar",
        sharpe=s_smf["sharpe"], sharpe_ci=s_smf["sharpe_ci"], pf=s_smf["pf"], pf_ci=s_smf["pf_ci"],
        gate4=s_smf["gate4"], fluke=s_smf["fluke"]["gate4_after_drop"], rotations=int(fr_sm["n_rot"]),
        by_year=s_smf["by_period"])
    log(f"(n) POST-HOC (not the pre-registered rule, does NOT set clears_bar): apply the SAME trailing-K7")
    log(f"      smoothing to the forecast -> Sh {s_smf['sharpe']:+.3f} CI[{s_smf['sharpe_ci'][0]:+.3f},"
        f"{s_smf['sharpe_ci'][1]:+.3f}] PF {s_smf['pf']:.3f} CI[{s_smf['pf_ci'][0]:.3f},{s_smf['pf_ci'][1]:.3f}] "
        f"rotations {fr_sm['n_rot']}  gate4 {'PASS' if s_smf['gate4'] else 'FAIL'} "
        f"fluke {'PASS' if s_smf['fluke']['gate4_after_drop'] else 'FAIL'}")

    # (o) ATTRIBUTION of check (j)'s self-impact-aware PASS: is it the FORECAST or candidate 1's
    #     already-confirmed SELF-IMPACT channel?  Run a self-impact-aware PLUG-IN (NO forecast).
    st_bak = (a_own.copy(), b_own.copy())
    a_no = np.full((n, m), np.nan)
    b_no = np.full((n, m), np.nan)
    nob_no = np.zeros((n, m))
    rhat_si_plug, _, _, _, _ = forecast_rates_primary(uni, ubar, a_no, b_no, nob_no, self_impact_cap=HEADLINE_TIER)
    s_sip, _, _ = _ex(rhat_si_plug, sig_react)
    s_sif, _, _ = _ex(rhat_si, sig_react)
    bug["o_self_impact_attribution"] = dict(
        aware_PLUGIN_no_forecast_vs_reactive=dict(sharpe=s_sip["sharpe"], pf=s_sip["pf"], gate4=s_sip["gate4"]),
        aware_FORECAST_vs_reactive=dict(sharpe=s_sif["sharpe"], pf=s_sif["pf"], gate4=s_sif["gate4"]),
        forecast_increment_sharpe=float(s_sif["sharpe"] - s_sip["sharpe"]),
        conclusion=("check (j)'s self-impact-aware PASS is the SELF-IMPACT channel, which candidate 1 "
                    "(n-venue allocation) already CONFIRMED, not this candidate's forecast channel"))
    log("(o) ATTRIBUTION of the self-impact-aware PASS seen in check (j):")
    log(f"      aware PLUG-IN (NO forecast) vs reactive: Sh {s_sip['sharpe']:+.3f} PF {s_sip['pf']:.3f} "
        f"{'PASS' if s_sip['gate4'] else 'FAIL'}")
    log(f"      aware FORECAST              vs reactive: Sh {s_sif['sharpe']:+.3f} PF {s_sif['pf']:.3f} "
        f"{'PASS' if s_sif['gate4'] else 'FAIL'}")
    log(f"      -> the forecast adds {s_sif['sharpe']-s_sip['sharpe']:+.3f} Sharpe on top of the self-impact")
    log(f"         channel.  The self-impact channel is candidate 1's ALREADY-CONFIRMED result, not this")
    log(f"         candidate's mechanism, so (j) must NOT be read as a win for the reaction-speed forecast.")

    # (p) MECHANISM-LEVEL signal quality, independent of the engine and of costs:
    #     how well does each signal at t rank venues by their REALISED next-3-day return?
    fwd = np.full((n, m), np.nan)
    for j in range(m):
        r_ = uni.ret[:, j]
        s_ = pd.Series(r_).rolling(H_FCST, min_periods=H_FCST).mean().shift(-(H_FCST - 1)).to_numpy()
        fwd[:, j] = s_
    from scipy.stats import spearmanr
    def rank_quality(sig, name):
        rho, hit, nn = [], [], 0
        for t in range(n - H_FCST - 1):
            liv = uni.exists[t] & np.isfinite(sig[t]) & np.isfinite(fwd[t + 1])
            if liv.sum() < 3:
                continue
            s_, f_ = sig[t][liv], fwd[t + 1][liv]
            if np.std(s_) == 0:
                continue
            rr = spearmanr(s_, f_).statistic
            if np.isfinite(rr):
                rho.append(rr)
            hit.append(float(np.argmax(s_) == np.argmax(f_)))
            nn += 1
        return dict(name=name, days=int(nn), mean_spearman=float(np.mean(rho)),
                    top1_hit_rate=float(np.mean(hit)), random_top1=float(np.mean(1.0 / uni.exists.sum(1)[uni.exists.sum(1) > 0])))
    rq = {k: rank_quality(s, k) for k, s in
          (("forecast_rhat", rhat), ("reactive_K7", sig_react), ("plugin_r_obs", sig_plug), ("gap_secondary", rhat_gap))}
    bug["p_forward_rank_quality"] = rq
    log("(p) MECHANISM-LEVEL signal quality (engine- and cost-free): rank venues at t by the REALISED")
    log(f"    next-{H_FCST}-day return; mean cross-sectional Spearman and top-1 hit rate")
    for k, v in rq.items():
        log(f"      {k:16s} days {v['days']:5d}  mean Spearman {v['mean_spearman']:+.4f}  "
            f"top-1 hit {v['top1_hit_rate']:.4f} (random {v['random_top1']:.4f})")

    # (q) ELIGIBILITY-MATCHED control.  The reactive signal needs K_MEAN=7 consecutive live days, the
    #     forecast needs only 1 -- so the forecast can pick venues the control literally cannot.
    #     Mask BOTH to the intersection of their finite sets and re-grade.
    both_ok = np.isfinite(rhat) & np.isfinite(sig_react) & uni.exists
    rhat_m = np.where(both_ok, rhat, np.nan)
    react_m = np.where(both_ok, sig_react, np.nan)
    s_match, fr_m, rr_m = _ex(rhat_m, react_m)
    n_extra = int((np.isfinite(rhat) & uni.exists & ~np.isfinite(sig_react)).sum())
    bug["q_eligibility_matched"] = dict(
        venue_days_forecast_eligible_but_reactive_not=n_extra,
        matched_sharpe=s_match["sharpe"], matched_pf=s_match["pf"], matched_gate4=s_match["gate4"],
        unmatched_sharpe=s_paid["sharpe"], unmatched_pf=s_paid["pf"],
        verdict="no confound" if (s_match["gate4"] == s_paid["gate4"]) else "ELIGIBILITY CONFOUND")
    log(f"(q) ELIGIBILITY-MATCHED: the forecast is eligible on {n_extra} venue-days where the K7 reactive")
    log(f"      control is not.  Masking both to the SAME eligible set: Sh {s_match['sharpe']:+.3f} "
        f"PF {s_match['pf']:.3f} {'PASS' if s_match['gate4'] else 'FAIL'}  vs unmatched Sh {s_paid['sharpe']:+.3f} "
        f"PF {s_paid['pf']:.3f} -> {'no confound, verdict unchanged' if s_match['gate4']==s_paid['gate4'] else 'CONFOUND'}")

    # (r) STRUCTURAL ZEROS.  2024 shows total excess EXACTLY 0.  Confirm that is agreement between
    #     the two arms (both parked in the same venue, no rotations) and not a dead/NaN signal, then
    #     re-grade on ACTIVE days only so the structural zeros cannot dilute Sharpe or PF.
    exh_all = (Gh["runs"]["forecast"]["net"] - Gh["runs"]["reactive"]["net"])[Gh["live"]]
    idx_all = uni.dates[Gh["live"]]
    nz = exh_all != 0.0
    posF = Gh["runs"]["forecast"]["pos"][Gh["live"]]
    posR = Gh["runs"]["reactive"]["pos"][Gh["live"]]
    agree = posF == posR
    yr_all = idx_all.year
    per_year_zero = {str(y): dict(days=int((yr_all == y).sum()),
                                  zero_days=int((~nz & (yr_all == y)).sum()),
                                  same_venue_days=int((agree & (yr_all == y)).sum()),
                                  venues_held_forecast=sorted(set(posF[yr_all == y].tolist())),
                                  venues_held_reactive=sorted(set(posR[yr_all == y].tolist())))
                     for y in sorted(set(yr_all.tolist()))}
    s_act = full_stats(idx_all[nz], exh_all[nz], "  (r) ACTIVE days only (structural zeros removed)", quiet=True)
    bug["r_structural_zero_days"] = dict(
        graded_days=int(len(exh_all)), zero_excess_days=int((~nz).sum()),
        zero_pct=float(100 * (~nz).sum() / len(exh_all)),
        days_both_arms_in_same_venue=int(agree.sum()),
        explanation=("the zeros are AGREEMENT, not a dead signal: on those days both arms hold the same "
                     "venue and neither rotates, so the excess is identically 0.  All of 2024 is one such "
                     "run (both parked in sparklend_USDT, zero rotations by either arm)"),
        per_year=per_year_zero,
        active_only=dict(days=int(nz.sum()), sharpe=s_act["sharpe"], sharpe_ci=s_act["sharpe_ci"],
                         pf=s_act["pf"], pf_ci=s_act["pf_ci"], gate4=s_act["gate4"],
                         fluke=s_act["fluke"]["gate4_after_drop"]),
        verdict="explained; verdict unchanged on active days only" if not s_act["gate4"] else "ACTIVE-ONLY DIFFERS")
    log("(r) STRUCTURAL ZEROS: "
        f"{int((~nz).sum())}/{len(exh_all)} graded days ({100*(~nz).sum()/len(exh_all):.1f}%) have EXACTLY zero excess")
    log(f"      cause: both arms hold the SAME venue and neither rotates on {int(agree.sum())} days.  All of 2024")
    log(f"      is one such run (both parked in sparklend_USDT, 0 rotations by either arm) -- agreement, not a")
    log(f"      dead signal.  Per year zero-days: " + ", ".join(f"{y}:{v['zero_days']}/{v['days']}" for y, v in per_year_zero.items()))
    log(f"      ACTIVE days only ({int(nz.sum())}d): Sh {s_act['sharpe']:+.3f} CI[{s_act['sharpe_ci'][0]:+.3f},"
        f"{s_act['sharpe_ci'][1]:+.3f}] PF {s_act['pf']:.3f} CI[{s_act['pf_ci'][0]:.3f},{s_act['pf_ci'][1]:.3f}] "
        f"gate4 {'PASS' if s_act['gate4'] else 'FAIL'} fluke {'PASS' if s_act['fluke']['gate4_after_drop'] else 'FAIL'}")

    # ------------------------------------------------------------------ verdict
    log("")
    log("=" * 118)
    log("HEADLINE (pre-registered cell: ARM_G global cross-token, typical costs, $1,000,000)")
    log("=" * 118)
    log(f"  GRADED SERIES = forecast rotation NET minus trailing-K7 REACTIVE rotation NET (control (i)),")
    log(f"  daily USD, {hs['periods']} days {HEAD['start']} .. {HEAD['end']} "
        f"({100*HEAD['panel_coverage']:.1f}% of the full 1310-day panel)")
    log(f"    Sharpe {hs['sharpe']:+.4f}  95% CI [{hs['sharpe_ci'][0]:+.4f}, {hs['sharpe_ci'][1]:+.4f}]")
    log(f"    PF     {hs['pf']:.4f}  95% CI [{hs['pf_ci'][0]:.4f}, {hs['pf_ci'][1]:.4f}]")
    log(f"    ann P&L ${hs['ann_pnl_usd']:+,.0f}  total ${hs['total_pnl_usd']:+,.0f}  on ${HEADLINE_TIER:,.0f}")
    log(f"    gate4 {'PASS' if hs['gate4'] else 'FAIL'}   fluke(drop {hs['fluke']['best_period']}) "
        f"{'PASS' if hs['fluke']['gate4_after_drop'] else 'FAIL'}")
    log(f"  OTHER CONTROLS at the headline cell:")
    for k in ("excess_vs_plugin", "excess_vs_best_static", "excess_vs_equal", "secondary_gap_vs_reactive",
              "secondary_gap_vs_forecast"):
        c = HEAD[k]
        log(f"    {k:28s} Sh {c['sharpe']:+8.3f} CI[{c['sharpe_ci'][0]:+8.3f},{c['sharpe_ci'][1]:+8.3f}]  "
            f"PF {c['pf']:7.3f} CI[{c['pf_ci'][0]:6.3f},{c['pf_ci'][1]:8.3f}]  "
            f"gate4 {'PASS' if c['gate4'] else 'FAIL'} fluke {'PASS' if c['fluke']['gate4_after_drop'] else 'FAIL'}")
    hb = stats["ARM_B"][HEADLINE_SCENARIO][f"{HEADLINE_TIER:.0f}"]["excess_vs_reactive"]
    log(f"  ARM_B (per-book, swap-free) same cell: Sh {hb['sharpe']:+.3f} CI[{hb['sharpe_ci'][0]:+.3f},"
        f"{hb['sharpe_ci'][1]:+.3f}]  PF {hb['pf']:.3f} CI[{hb['pf_ci'][0]:.3f},{hb['pf_ci'][1]:.3f}]  "
        f"gate4 {'PASS' if hb['gate4'] else 'FAIL'} fluke {'PASS' if hb['fluke']['gate4_after_drop'] else 'FAIL'}")
    log("")
    log(f"  ***  clears_bar = {clears}  ***   (gate 4 AND gate 5 on the PRIMARY graded series)")
    if not clears:
        log("  The reaction-speed forecast does NOT beat the reactive rotation after real costs.")
    if nneg == 0:
        log("  NOTE: b_v is NOT reliably negative out of sample on ANY venue -- the forecast that the")
        log("  P&L rests on is UNFOUNDED, independently of what the P&L says.")
    log(f"  runtime {time.time()-T0:.0f}s")

    res = dict(
        candidate="Utilization Reaction-Speed Rate Forecast (fitted flow response)",
        angle="Aave/Compound-style lending-rate mechanics -- forecast-then-rotate rather than react",
        run_utc=str(pd.Timestamp.now("UTC")),
        sources=dict(
            primary="Bertucci, Bertucci, Gontier Delaunay, Gueant, Lesbre, 'Agents' Behavior and Interest Rate Model Optimization in DeFi Lending', Mathematical Finance (Wiley, 2025) / SSRN 4802776",
            secondary_preregistered="Baude, Challet, Muni Toke, 'Optimal risk-aware interest rates for decentralized lending protocols', arXiv:2502.19862",
            simplification_disclosure=("Only the reduced-form empirical regularities are implemented. Neither paper's "
                                       "optimal-control / Riccati / deep-learning apparatus is reproduced. A negative "
                                       "result falsifies the TRADEABILITY of the reduced-form regularity, not the "
                                       "papers' own control-theoretic results."),
            distinctness_from_morpho_candidate=("NOT the closed Morpho candidate. Morpho projected the IRM's OWN "
                                                "DETERMINISTIC drift (rateAtTarget adapting over time at fixed "
                                                "utilisation). Here the protocols' curves are STATIC and what is "
                                                "forecast is UTILISATION itself, a stochastic state variable, via a "
                                                "statistically fitted reaction speed. The Morpho version returned "
                                                "clears_bar=false, so the prior for this family is UNFAVOURABLE.")),
        preregistered=dict(UBAR_WIN=UBAR_WIN, UBAR_MINP=UBAR_MINP, FIT_MIN_PAIRS=FIT_MIN_PAIRS, H_FCST=H_FCST,
                           PHI_CLIP=list(PHI_CLIP), K_MEAN=K_MEAN, H_HOLD=H_HOLD, DECISION_LAG=DECISION_LAG,
                           TIERS=TIERS, HEADLINE_ARM=HEADLINE_ARM, HEADLINE_SCENARIO=HEADLINE_SCENARIO,
                           HEADLINE_TIER=HEADLINE_TIER, BOOT_L=BOOT_L, BOOT_B=BOOT_B, SEED=SEED,
                           oos="calendar year (span 3.6y); quarter also reported",
                           primary_control="trailing-K7 reactive rotation (control (i))"),
        universe=dict(venues=uni.keys, tokens=uni.tokens, start=str(dates[0].date()), end=str(dates[-1].date()),
                      n_days=int(uni.n), weth_excluded=True,
                      live_days={k: int(uni.exists[:, j].sum()) for j, k in enumerate(uni.keys)},
                      first_live={k: str(uni.dates[int(np.argmax(uni.exists[:, j]))].date()) for j, k in enumerate(uni.keys)},
                      token_price_range={t: [float(prices[t].min()), float(prices[t].max())] for t in BOOKS}),
        cost_model=dict(scenarios=COST_SCENARIOS, swap_fees_onchain=fees, gas_units=uq,
                        basefee_gwei=dict(median=float(bf.median()), p90=float(bf.quantile(0.9)), max=float(bf.max())),
                        eth_usd=[float(eth.min()), float(eth.max())],
                        note=("Every cost is measured except the stablecoin-swap price-impact bps, which is disclosed "
                              "and swept in bug check (i). Protocol deposit/withdraw fees are zero on all venues; the "
                              "reserve factor is already netted inside the supply rate.")),
        reaction_speed=dict(per_venue_full_sample=bstats, n_reliably_negative=int(nneg),
                            n_venues_fitted=int(len([v for v in bstats.values() if v.get("b") is not None])),
                            phi_used=dict(median=float(np.median(fp)), p5=float(np.percentile(fp, 5)),
                                          p95=float(np.percentile(fp, 95))),
                            oos_forecast_quality=oosq,
                            forecast_used_venue_days=int(used_fit.sum()), total_venue_days=int(tot_dec)),
        baude_flow_regressions=flow_reg,
        stats=stats, headline=HEAD, bug_checks=bug, clears_bar=clears)
    RES_PATH.write_text(json.dumps(clean(res), indent=1))
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"  wrote {RES_PATH}")
    log(f"  wrote {LOG_PATH}")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-swap-gas", action="store_true")
    main(ap.parse_args())
