#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
================================================================================================
CANDIDATE: Aggregate Deposit/Borrow Fragility Metric as a Forced-Selling Short Signal
ANGLE    : Predictive (not reactive) liquidation / bad-debt risk modelling, built directly from
           protocol-level lending accounting + market data.
================================================================================================

SOURCE PAPER
------------
Jeremy Bertomeu, Xiumin Martin, Ibrahima Sall, "Measuring DeFi Risk", arXiv:2609.07902v1
[q-fin.GN], submitted 7 Sep 2026.  The PDF was downloaded for real by this session on
2026-09-10 from https://arxiv.org/pdf/2609.07902v1 (HTTP 200, 929 849 bytes, 15 pages) and the
equations below are transcribed from that PDF, not paraphrased from the abstract.

>>> IMPORTANT ATTRIBUTION BOUNDARY <<<
The paper is a RISK-MEASUREMENT paper.  It publishes no trading rule, no backtest and no
directional claim.  The short overlay tested here is OUR extension.  A negative result
falsifies OUR overlay, NOT the authors' risk measures.

PAPER EQUATIONS REPRODUCED VERBATIM (page/eq numbers from the PDF)
-----------------------------------------------------------------
Section 2 "Risk Measures", two trading dates t = 0,1 and j in [-J, J] coins; j <= 0 denotes
stable coins pegged to USD, j > 0 denotes unpegged coins.  Each coin has its own liquidation
threshold tau_j and liquidation premium pi_j.  Interest is omitted ("we omit interest rates as
they are negligible on a daily basis relative to price changes", p.8).

  (2.1)  D_j = sum_i 1{theta_ij >= 0} theta_ij ,     B_j = sum_i 1{theta_ij < 0} |theta_ij|

  (2.2)  h  =  p * sum_{j>0} (D_j - B_j) tau_j  /  sum_{j<=0} B_j

  (2.3)  R_I  =  sum_{j<=0} B_j  /  sum_{j>0} (D_j - B_j) tau_j
         "captures the overall price change that can lead to liquidation by the synthetic
          type B investor."

  (2.4)  p * sum_{j>0} (D_j - B_j)  -  sum_{j<=0} B_j (1 + pi_j)

  (2.5)  R_II  =  sum_{j<=0} B_j (1 + pi_j)  /  sum_{j>0} (D_j - B_j)
         "is the point at which type B may no longer be solvent and, therefore, loans may
          become under collateralized."

Interpretation given by the authors (p.8-9): the measure is "a proportional reduction in all
unpegged coin prices that would cause a specific negative event ... A risk measure of zero means
that coin prices would have to fall to zero value for the event to trigger, while a risk measure
of one or above means that coin prices at the current level (100% of current prices) trigger the
event."  So HIGHER R = MORE fragile.  Empirically the authors compute the measures daily from
2021-04-01 to 2022-05-18 for Compound and Aave and find R_I briefly above one in June/July 2021.

Sample-classification rule taken from the paper (p.10): "We do not include as stable coins any
coin backed exclusively by a portfolio of other unpegged cryptocurrencies ... this classification
rules out coins supported by a basket of coins such as Terra USD or DAI."  DAI/GHO/crvUSD/USDe/
sUSDe/USDS/sDAI/FRAX/LUSD/sUSD and the Pendle PT-* wrappers are therefore DROPPED from the
aggregate entirely (they are neither fiat-backed stables nor unpegged collateral coins).
A sensitivity that instead counts them as stables is reported and is NOT gate-eligible.

OUR DIRECTIONAL OVERLAY -- PRE-REGISTERED BEFORE ANY P&L WAS COMPUTED
--------------------------------------------------------------------
(1) STATE.  Daily, from the on-chain panel of real per-reserve supplied S_t and borrowed B_t,
    read at a fixed daily block.  data/defi_nvenue/daily_panel_onchain.csv, 17 030 rows =
    13 venue-token markets x 1 310 daily dates, 2023-02-06 .. 2026-09-07.  The panel's block
    grid is 23:00 UTC (verified below), NOT 00:00 UTC as the `date` label suggests -- this is
    an explicit off-by-one bug-class check, see BUG-CLASS [B].
(2) METRIC.  F_t = R_I from eq (2.3) (headline).  R_II from eq (2.5) is the secondary metric.
(3) SIGNAL.  Enter SHORT the collateral asset's USDT-M perp at the next bar open when F_t
    exceeds its EXPANDING-window q-th percentile computed on history strictly up to t-1,
    q = 90.  Secondary arm: same rule on dF_t over k days, k in {1, 7}.
(4) EXIT.  When F_t falls back below its expanding-window 50th percentile (also computed on
    history strictly up to t-1), or after H = 10 calendar days held, whichever comes first.
    H is a single pre-registered value on the gate arm; H in {5, 20} are reported as
    NON-gate-eligible sensitivities.
(5) SIZING.  Constant notional = the capital tier while in position.  The rule "notional scaled
    to the $-notional the metric flags as at-risk, capped at the capital tier" degenerates to
    exactly this: entry requires F_t above its own q90, so the at-risk scaling is always at or
    above the cap and the cap binds on every entry.  This is stated, not silently simplified.
    Gate tier = 250 000 USD (BRUTAL gate 10); 50k / 1M / 5M / 25M reported as sensitivities.
(6) DEGENERACY ARMS, run alongside and not after: (a) raw utilization U_t = B_t/D_t alone,
    (b) 7-day deposit growth dD_t alone, (c) a pure price-trend control, (d) unconditional
    always-short.  Plus a paired difference test (headline daily P&L minus control daily P&L,
    block-bootstrapped) for each.
(7) COSTS.  See the cost block below.  Real published Binance USDT-M taker fee, real 8h funding
    from the on-disk CSVs with the SHORT sign convention, and a size-tiered impact term computed
    from REAL measured Binance order-book depth.

ARMS
----
  A_PANEL_RI_ETH   HEADLINE / GATE.  On-chain panel -> R_I -> short ETHUSDT perp.
  A2_PANEL_RII_ETH secondary metric R_II, same rule.
  B_PANEL_dRI_k1 / _k7   secondary dF arms.
  C_LLAMA_AAVE_ETH   DeFiLlama api.llama.fi/protocol/aave-v3, Ethereum chain, FULL token basket
                     (the paper-faithful basket; the on-chain panel carries only WETH on the
                     unpegged side).  SECONDARY, revision-prone -- see BUG-CLASS [E].
  C2_LLAMA_AAVE_COMP_ETH   Aave v3 + Compound v3 Ethereum combined -- closest to the paper's own
                     "Compound and Aave" sample.
  D_LLAMA_ALLCHAIN_BTC     all-chain Aave v3 aggregate -> short BTCUSDT perp (no WBTC reserve
                     exists in the on-chain panel, so the BTC leg has to come from here).
                     Span reaches back to 2022-03-14, adding a partial 2022 OOS bucket.

WHAT WAS REUSED vs BUILT FRESH  (explicit, per the task's instruction)
---------------------------------------------------------------------
REUSED (as CODE PATTERN, re-implemented here, not imported):
  * the gate/bootstrap convention -- daily block bootstrap for Sharpe + a trade-CLUSTER bootstrap
    for profit factor, PF_CAP/_pct handling of infinite PFs -- from this thread's
    applications/crypto_prop_trading/paper_candidate_quarterly_futures_cash_and_carry_convergence.py
  * the OPTIMISTIC/TYPICAL/PESSIMISTIC/MAKER_FLOOR/ZERO_COST scenario layout and the
    FEE_SOURCES documentation block from
    applications/crypto_prop_trading/paper_candidate_defi_liquidation_barrier_probability.py
    (which itself reused it from paper_candidate_tsm_28d_5d_han_kang_ryu.py).
REUSED (as DATA):
  * applications/problem7_statarb_perpbasis/results/cost_model.json -- Roll (1984) effective
    half-spreads per venue measured on 1-minute klines, built 2026-08-06 by the SEPARATE
    problem7 stat-arb thread.  Used as a measured input only.
  * data/defi_nvenue/daily_panel_onchain.csv -- built 2026-09-08 by this thread's n-venue
    lending candidate.  Signal source.
  * data/crypto_bookdepth/{BTC,ETH}USDT_bookdepth.npz -- real Binance order-book depth
    (notional within 1% of mid), built 2026-09-07 by this thread's order-book candidate.
    Used to make the size-tiered slippage REAL rather than assumed.
NOTHING is imported from applications/problem7_statarb_* : that thread's framing (statistical
power of cointegration tests) is a different question and its conclusions are not restated here.
BUILT FRESH for this candidate: the fragility metric itself, the DeFiLlama loaders and the
net-vs-gross pinning test, the signal/backtest engine, all degeneracy and placebo machinery,
fetch_spot_tail_20260910.py, fetch_perp_funding_tail_20260910.py and
fetch_aave_v3_all_reserves_config.py.

DISTINCTNESS / ADJACENCY DISCLOSURE
-----------------------------------
ADJACENT to this thread's already-CLOSED "DeFi Liquidation-Barrier Probability" candidate
(paper_candidate_defi_liquidation_barrier_probability.py, clears_bar = False, 2026-09-07): same
economic thesis (deleveraging -> forced selling), genuinely different input.  That candidate used
ONE synthetic representative borrower and a GBM first-passage barrier; this one uses REAL
aggregate on-chain deposit/borrow accounting and a structural claim valuation with no price
process at all.  That is exactly the weakness the prior test exposed, so this is a successor and
not a re-run -- but the unfavourable prior from the adjacent null is stated up front.
ALSO ADJACENT: this thread's utilization-mechanics candidates.  That is precisely why the raw
utilization U_t = B_t/D_t degeneracy arm is MANDATORY and is run alongside, not after.

BUG-CLASS CHECKS ACTUALLY PERFORMED (findings printed at run time, not just asserted)
-------------------------------------------------------------------------------------
 [A] ok=False rows: 2 598 of 17 030.  Are they sporadic missingness or pre-launch?  Checked per
     venue against the first ok date; forward-filled with an explicit staleness cap; never zero.
 [B] Off-by-one / look-ahead on the panel read.  The `date` column labels 00:00 UTC but
     block_ts is ~23:00 UTC of the SAME date.  Entering on the labelled date's 00:00 open would
     be 23 hours of look-ahead.  Entry is therefore at date+1 00:00 UTC (1 h after the block).
     A DECISION_LAG = +1 extra day arm is also reported.
 [C] Funding sign for a SHORT.  A short RECEIVES funding when the rate is positive.  Verified
     against an always-short position over a known positive-funding regime, printed at run time.
 [D] DeFiLlama net-vs-gross definitional trap.  Pinned empirically against the on-chain panel
     over the overlap, per token, before use.
 [E] DeFiLlama retroactive revision = a real look-ahead channel.  Disclosed; it is why the
     on-chain panel is the headline and the llama arms are secondary.
 [F] Cherry-picked window: full available span for every arm, fluke check by best-year exclusion
     AND best-trade-cluster exclusion.
 [G] Point-in-time-ness of tau_j: the Aave reserve config is read at ONE block (2026-09-10).
     Mitigated by the uniform-tau sensitivity, which is provably percentile-rank-identical.
 [H] Accounting identity: sum(daily P&L) == sum(trade net) asserted per arm/scenario/tier.

Written 2026-09-10.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
ROOT = pathlib.Path("D:/market-dynamics-research")
DATA = ROOT / "data"
PANEL_CSV = DATA / "defi_nvenue" / "daily_panel_onchain.csv"
TOKPX_CSV = DATA / "defi_nvenue" / "token_prices_daily_usd.csv"
PB = DATA / "crypto_perpbasis"
DEPTH = DATA / "crypto_bookdepth"
AAVE_CFG = DATA / "aave_v3_params" / "aave_v3_ethereum_all_reserves_config.json"
COSTMODEL = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
SCRATCH = pathlib.Path("D:/Temp/claude/d--xauusd-system/"
                       "9c564d34-654f-4a6b-bd23-31779955c95a/scratchpad")
LLAMA_AAVE = SCRATCH / "llama_aave_v3.json"
LLAMA_COMP = SCRATCH / "llama_compound_v3.json"
OUTDIR = ROOT / "applications" / "crypto_prop_trading" / "results_defi_aggregate_fragility"
OUTDIR.mkdir(parents=True, exist_ok=True)
LOGP = OUTDIR / "defi_aggregate_fragility_log.txt"
RESP = OUTDIR / "defi_aggregate_fragility_results.json"

_LOG: list[str] = []


def log(s: str = "") -> None:
    print(s)
    _LOG.append(s)


# --------------------------------------------------------------------------- PRE-REGISTRATION
PREREG = dict(
    Q_ENTER=90,                 # expanding-window entry percentile
    Q_EXIT=50,                  # expanding-window exit percentile
    H_HOLD=10,                  # max days held, single value on the gate arm
    H_SENS=[5, 20],             # NOT gate-eligible
    K_DELTA=[1, 7],             # dF horizons (secondary arm only)
    MIN_HIST=180,               # warm-up before the expanding percentile is usable
    STALENESS_CAP_D=7,          # forward-fill cap for MISSING (ok=False) rows post-launch
    DECISION_LAG_D=0,           # 0 => enter at (signal date + 1) 00:00 UTC open (1h after block)
    TIERS=[50_000, 250_000, 1_000_000, 5_000_000, 25_000_000],
    GATE_TIER=250_000,
    HEADLINE_ARM="A_PANEL_RI_ETH",
    HEADLINE_SCENARIO="TYPICAL",
    HEADLINE_METRIC="RI",
    BOOT_L=20,                  # block length in days for the daily block bootstrap
    BOOT_B=5000,
    SEED=20260910,
    PLACEBO_N=2000,
    OOS="calendar year",
)
BOOT_L, BOOT_B, SEED = PREREG["BOOT_L"], PREREG["BOOT_B"], PREREG["SEED"]

# Paper's coin classification (p.10).  Fiat/audited-reserve-backed stables only.
STABLE_FIAT = {"USDC", "USDT", "PYUSD", "FDUSD", "TUSD", "USDBC", "EURC", "RLUSD",
               "USDTB", "USDP", "USD1", "USDG", "MUSD"}
# Backed by a basket of unpegged coins (or synthetic) -> dropped from the aggregate entirely.
DROP_BASKET = {"DAI", "GHO", "SDAI", "M.DAI", "CRVUSD", "LUSD", "SUSD", "FRAX", "USDE",
               "SUSDE", "USDS", "SUSDS", "MIM", "USDD", "BOLD", "EUSDE", "SYRUPUSDT",
               "SRUSDE", "USDL", "DOLA", "RAI"}


def is_dropped(sym: str) -> bool:
    s = sym.upper()
    return s in DROP_BASKET or s.startswith("PT-")


def coin_class(sym: str) -> str:
    """'stable' (j<=0), 'unpegged' (j>0) or 'drop'."""
    s = sym.upper()
    if is_dropped(s):
        return "drop"
    return "stable" if s in STABLE_FIAT else "unpegged"


# --------------------------------------------------------------------------- cost model / fees
# Fee schedule RE-VERIFIED BY THIS SESSION on 2026-09-10 (not a remembered number):
#   * https://www.binance.com/en/fee/futureFee  -> fetched 2026-09-10, the USDS-M fee table is
#     LOGIN-GATED ("Log in and see a full overview of your fee..."); no public rate is rendered.
#     This is the same gating this thread recorded on 2026-09-07.
#   * https://www.binance.com/en/support/faq/detail/360033544231 ("Futures Trading Fee Rate")
#     -> fetched 2026-09-10, HTTP 200.  States that a Regular User's maker fee is 0.02% and a
#     Regular User's taker fee is 0.05%, and that "users receive a 10% discount on standard
#     trading fees when they use BNB to pay for trading fees" on USDS-M Futures.
#   DISCLOSURE: 0.0200%/0.0500% is therefore a SECONDARY-SOURCE confirmation (Binance's own FAQ
#   worked example), not a scrape of the gated table.  It matches the constants frozen in
#   applications/problem7_statarb_perpbasis/results/cost_model.json (2026-08-06).
FEE_SOURCES = {
    "checked_utc": "2026-09-10",
    "usdm_futures_vip0_taker": 0.00050,
    "usdm_futures_vip0_maker": 0.00020,
    "usdm_bnb_discount": 0.10,
    "gated_page": "https://www.binance.com/en/fee/futureFee (login-gated on 2026-09-10)",
    "faq_page": "https://www.binance.com/en/support/faq/detail/360033544231 (200 on 2026-09-10)",
    "halfspread": ("applications/problem7_statarb_perpbasis/results/cost_model.json -- Roll "
                   "(1984) effective half-spread per leg, measured on 1-minute klines over 14 "
                   "days spanning 2021-01..2023-03. BTCUSDT perp 1.254 bp, ETHUSDT perp "
                   "2.339 bp. REUSED AS DATA from the separate problem7 thread."),
    "impact": ("data/crypto_bookdepth/<SYM>_bookdepth.npz -- REAL Binance order-book notional "
               "within 1% of mid, ~2 800 snapshots/day, 2023-01-01..2026-08-31. Impact for a "
               "notional N is modelled as a uniform-density walk of the 1% band: "
               "0.5 * 0.01 * N / depth1pct, using the ACTUAL depth on the actual trade day "
               "(median intraday depth for OPTIMISTIC/TYPICAL, that day's 5th-percentile "
               "intraday depth for PESSIMISTIC). Sell legs hit the bid side, buy legs the ask "
               "side. Days outside the depth file fall back to the whole-sample median."),
    "funding": ("data/crypto_perpbasis/<SYM>_funding.csv + _funding_tail_20260908.csv + "
                "_funding_tail_20260910.csv -- REAL Binance 8h funding settlements, charged "
                "settlement-by-settlement at the actual timestamps, never annualised."),
}
FEE_TAKER = 0.00050
FEE_TAKER_BNB = 0.00045
FEE_MAKER = 0.00020

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(fee=FEE_TAKER_BNB, hs_mult=0.5, depth="med",
                        note="VIP-0 taker with the 10% BNB discount; half the measured Roll "
                             "half-spread (Roll on 1m bars over-states the quoted spread); "
                             "impact at the trade day's median measured depth."),
    "TYPICAL":     dict(fee=FEE_TAKER, hs_mult=1.0, depth="med",
                        note="VIP-0 USDT-M taker 0.050% + the full measured Roll half-spread + "
                             "impact at the trade day's median measured depth. GATE ARM."),
    "PESSIMISTIC": dict(fee=FEE_TAKER, hs_mult=2.0, depth="p5",
                        note="VIP-0 taker + 2x Roll half-spread + impact computed at the trade "
                             "day's 5th-percentile intraday depth (a genuinely thin book)."),
    "MAKER_FLOOR": dict(fee=FEE_MAKER, hs_mult=0.0, depth="med",
                        note="NOT GATE-ELIGIBLE. VIP-0 maker 0.020%, no spread paid. A "
                             "threshold-crossing risk-off entry cannot be reliably worked "
                             "passively, so this is a floor, never a headline."),
    "ZERO_COST":   dict(fee=0.0, hs_mult=0.0, depth="med",
                        note="DIAGNOSTIC ONLY, NOT GATE-ELIGIBLE. Zero transaction cost; real "
                             "funding still applied. Separates 'a raw edge that costs eat' "
                             "from 'no raw edge at all'."),
}
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}


# --------------------------------------------------------------------------- statistics
def sharpe(r: np.ndarray, ppy: float = 365.0) -> float:
    r = np.asarray(r, float)
    if r.size < 2 or r.std(ddof=1) == 0:
        return float("nan")
    return float(r.mean() / r.std(ddof=1) * math.sqrt(ppy))


def pf(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    p_, n_ = x[x > 0].sum(), -x[x < 0].sum()
    if n_ == 0:
        return float("inf") if p_ > 0 else float("nan")
    return float(p_ / n_)


PF_CAP = 1e6


def _pct(a: np.ndarray, p: float) -> float:
    a = np.where(np.isinf(np.asarray(a, float)), PF_CAP, np.asarray(a, float))
    v = float(np.nanpercentile(a, p))
    return float("inf") if v >= PF_CAP else v


def block_bootstrap(r: np.ndarray, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED) -> dict:
    """REUSED CONVENTION (re-implemented) from paper_candidate_quarterly_futures_cash_and_carry."""
    r = np.asarray(r, float)
    n = r.size
    if n < L + 1:
        return dict(sharpe_point=sharpe(r), sharpe_lo=float("nan"), sharpe_hi=float("nan"),
                    pf_daily_point=pf(r), pf_daily_lo=float("nan"), pf_daily_hi=float("nan"),
                    n=int(n), L=L, B=B)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / L))
    starts = rng.integers(0, n - L + 1, size=(B, nb))
    idx = (starts[:, :, None] + np.arange(L)[None, None, :]).reshape(B, -1)[:, :n]
    x = r[idx]
    m = x.mean(1)
    sd = x.std(1, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        sh = np.where(sd > 0, m / sd * math.sqrt(365.0), np.nan)
    pos = np.where(x > 0, x, 0.0).sum(1)
    neg = -np.where(x < 0, x, 0.0).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        pfs = np.where(neg > 0, pos / neg, np.where(pos > 0, np.inf, np.nan))
    return dict(sharpe_point=sharpe(r), sharpe_lo=float(np.nanpercentile(sh, 2.5)),
                sharpe_hi=float(np.nanpercentile(sh, 97.5)), pf_daily_point=pf(r),
                pf_daily_lo=_pct(pfs, 2.5), pf_daily_hi=_pct(pfs, 97.5), n=int(n), L=L, B=B)


def trade_clusters(trades: list[dict]) -> list[list[int]]:
    iv = sorted(range(len(trades)), key=lambda i: trades[i]["entry"])
    out, cur, end = [], [], None
    for i in iv:
        a, b = trades[i]["entry"], trades[i]["exit"]
        if cur and a <= end:
            cur.append(i)
            end = max(end, b)
        else:
            if cur:
                out.append(cur)
            cur, end = [i], b
    if cur:
        out.append(cur)
    return out


def cluster_bootstrap_pf(trades: list[dict], B: int = BOOT_B, seed: int = SEED) -> dict:
    nets = np.array([t["net"] for t in trades], float)
    if nets.size == 0:
        return dict(pf_point=float("nan"), pf_lo=float("nan"), pf_hi=float("nan"),
                    n_trades=0, n_clusters=0)
    cl = trade_clusters(trades)
    rng = np.random.default_rng(seed + 1)
    out = np.empty(B)
    for b in range(B):
        pick = rng.integers(0, len(cl), size=len(cl))
        out[b] = pf(np.concatenate([nets[cl[k]] for k in pick]))
    return dict(pf_point=pf(nets), pf_lo=_pct(out, 2.5), pf_hi=_pct(out, 97.5),
                n_trades=int(nets.size), n_clusters=len(cl))


MIN_TRADES = 10   # see the note in main(): validity guard added AFTER the first run


def gate_stats(daily: np.ndarray, trades: list[dict], L: int = BOOT_L) -> dict:
    g = dict(**block_bootstrap(daily, L=L), **cluster_bootstrap_pf(trades))
    g["enough_trades"] = bool(g["n_trades"] >= MIN_TRADES)
    g["gate_sharpe"] = bool(np.isfinite(g["sharpe_lo"]) and g["sharpe_lo"] > 0
                            and g["enough_trades"])
    g["gate_pf_trade"] = bool(np.isfinite(g["pf_lo"]) and g["pf_lo"] > 1.0
                              and g["enough_trades"])
    g["gate_pf_daily"] = bool(np.isfinite(g["pf_daily_lo"]) and g["pf_daily_lo"] > 1.0)
    # rigor gate 4
    g["clears_gate4"] = bool(g["gate_sharpe"] and g["gate_pf_trade"])
    # BRUTAL gate 7
    g["brutal_sharpe"] = bool(np.isfinite(g["sharpe_lo"]) and g["sharpe_lo"] > 0.5
                              and g["enough_trades"])
    g["brutal_pf"] = bool(np.isfinite(g["pf_lo"]) and g["pf_lo"] > 1.5 and g["enough_trades"])
    g["clears_gate7"] = bool(g["brutal_sharpe"] and g["brutal_pf"])
    return g


def fmt_gate(g: dict, label: str) -> str:
    return (f"{label:40s} Sh {g['sharpe_point']:6.2f} CI[{g['sharpe_lo']:6.2f},{g['sharpe_hi']:6.2f}]"
            f" | trPF {g['pf_point']:6.2f} CI[{g['pf_lo']:5.2f},{g['pf_hi']:7.2f}]"
            f" n={g['n_trades']:3d}/{g['n_clusters']:3d}cl"
            f" | dPF {g['pf_daily_point']:5.2f} CI[{g['pf_daily_lo']:4.2f},{g['pf_daily_hi']:5.2f}]"
            f" | g4 {'PASS' if g['clears_gate4'] else 'fail'}"
            f" g7 {'PASS' if g['clears_gate7'] else 'fail'}"
            f"{'' if g['enough_trades'] else ' [n<MIN_TRADES: NOT gradeable]'}")


# =========================================================================== market data
def _read_klines(paths: list[pathlib.Path]) -> pd.DataFrame:
    fr = []
    for p in paths:
        if p.exists():
            d = pd.read_csv(p)
            d["t"] = pd.to_datetime(d["open_time_ms"], unit="ms", utc=True)
            fr.append(d[["t", "open", "high", "low", "close"]])
    d = pd.concat(fr).drop_duplicates("t", keep="last").sort_values("t").set_index("t")
    return d


def load_market(sym: str) -> dict:
    perp = _read_klines([PB / f"{sym}_perp_1h.csv",
                         PB / f"{sym}_perp_1h_tail_20260908.csv",
                         PB / f"{sym}_perp_1h_tail_20260910.csv"])
    spot = _read_klines([PB / f"{sym}_spot_1h.csv",
                         PB / f"{sym}_spot_1h_tail_20260910.csv"])
    # execution price = perp OPEN of the 00:00 UTC hourly bar
    p0 = perp[perp.index.hour == 0]["open"]
    p0.index = p0.index.normalize()
    # USD valuation price for the on-chain state = spot CLOSE of the 22:00 bar (= 23:00:00 UTC,
    # i.e. the panel's own block time).  Causal for a decision taken at 23:00 on that date.
    s23 = spot[spot.index.hour == 22]["close"]
    s23.index = s23.index.normalize()

    fr = []
    for p in [PB / f"{sym}_funding.csv", PB / f"{sym}_funding_tail_20260908.csv",
              PB / f"{sym}_funding_tail_20260910.csv"]:
        if p.exists():
            d = pd.read_csv(p)
            d["t"] = pd.to_datetime(d["funding_time_ms"], unit="ms", utc=True)
            fr.append(d[["t", "funding_rate"]])
    f = pd.concat(fr).sort_values("t")
    # settlements are at 00/08/16 UTC with a few ms of jitter -> snap to the nominal instant
    f["t"] = f["t"].dt.round("1h")
    f = f.drop_duplicates("t", keep="last").set_index("t")["funding_rate"].astype(float)

    z = np.load(DEPTH / f"{sym}_bookdepth.npz", allow_pickle=True)
    dts = pd.to_datetime(z["ts_ms"], unit="ms", utc=True).normalize()
    dd = pd.DataFrame({"d": dts, "bid": z["bid1"], "ask": z["ask1"]})
    dep = dd.groupby("d").agg(bid_med=("bid", "median"), ask_med=("ask", "median"),
                              bid_p5=("bid", lambda x: np.percentile(x, 5)),
                              ask_p5=("ask", lambda x: np.percentile(x, 5)))
    return dict(perp_open=p0, spot23=s23, funding=f, depth=dep,
                depth_fallback=dict(bid_med=float(dep["bid_med"].median()),
                                    ask_med=float(dep["ask_med"].median()),
                                    bid_p5=float(dep["bid_p5"].median()),
                                    ask_p5=float(dep["ask_p5"].median())))


# =========================================================================== signal sources
def build_panel_metric(eth_px: pd.Series, tau_map: dict, uniform_tau: float | None = None,
                       count_basket_as_stable: bool = False) -> dict:
    df = pd.read_csv(PANEL_CSV, low_memory=False)
    df["date"] = pd.to_datetime(df["date"], utc=True)
    df["ok"] = df["ok"].astype(bool)

    # ---- BUG-CLASS [B]: verify the block grid really is 23:00 UTC, not the labelled 00:00
    bt = pd.to_datetime(df.loc[df.ok, "block_ts"], unit="s", utc=True)
    off_h = (bt - df.loc[df.ok, "date"]).dt.total_seconds() / 3600.0
    grid = dict(min_h=float(off_h.min()), max_h=float(off_h.max()), mean_h=float(off_h.mean()))

    # ---- BUG-CLASS [A]: are ok=False rows pre-launch or sporadic?
    miss = {}
    for ven, d in df.groupby("venue"):
        d = d.sort_values("date")
        okd = d.loc[d.ok, "date"]
        if okd.empty:
            miss[ven] = dict(first_ok=None, n_ok=0, gaps_after_launch=0)
            continue
        first = okd.min()
        after = d[d["date"] >= first]
        miss[ven] = dict(first_ok=str(first.date()), n_ok=int(d.ok.sum()),
                         gaps_after_launch=int((~after["ok"]).sum()),
                         n_prelaunch=int((~d.ok).sum() - (~after["ok"]).sum()))

    S = df.pivot_table(index="date", columns="venue", values="S")
    B = df.pivot_table(index="date", columns="venue", values="B")
    OK = df.pivot_table(index="date", columns="venue", values="ok", aggfunc="first").astype(bool)
    idx = S.index

    tp = pd.read_csv(TOKPX_CSV)
    tp["date"] = pd.to_datetime(tp["date"], utc=True)
    tp = tp.set_index("date")
    ethp_raw = eth_px.reindex(idx)
    ethp = ethp_raw.ffill()
    n_ffill_px = int(ethp_raw.isna().sum())
    assert ethp.notna().all(), f"missing ETH USD price on {int(ethp.isna().sum())} panel days"

    cap = PREREG["STALENESS_CAP_D"]
    stab_B = pd.Series(0.0, index=idx)
    unp_D = pd.Series(0.0, index=idx)
    unp_Dtau = pd.Series(0.0, index=idx)
    unp_B = pd.Series(0.0, index=idx)
    unp_Btau = pd.Series(0.0, index=idx)
    stab_Bpi = pd.Series(0.0, index=idx)
    tot_D = pd.Series(0.0, index=idx)
    tot_B = pd.Series(0.0, index=idx)
    ffill_used = 0
    for ven in S.columns:
        tok = ven.split("_")[-1]
        cls = coin_class(tok)
        if cls == "drop" and not count_basket_as_stable:
            continue
        if cls == "drop":
            cls = "stable"
        m = OK[ven]
        first = m.idxmax() if m.any() else None
        if first is None:
            continue
        live = idx >= first
        s = S[ven].where(m)
        b = B[ven].where(m)
        # forward-fill MISSING rows post-launch with a staleness cap (never zero)
        sf = s.ffill(limit=cap)
        bf = b.ffill(limit=cap)
        ffill_used += int(((~m) & pd.Series(live, index=idx) & sf.notna()).sum())
        sf = sf.where(pd.Series(live, index=idx))
        bf = bf.where(pd.Series(live, index=idx))
        px = ethp if tok == "WETH" else tp[tok].reindex(idx).ffill().fillna(1.0)
        s_usd = (sf * px).fillna(0.0)
        b_usd = (bf * px).fillna(0.0)
        tau = uniform_tau if uniform_tau is not None else tau_map.get(tok.upper(), 0.83)
        pi = tau_map.get("__pi__", {}).get(tok.upper(), 0.05)
        tot_D += s_usd
        tot_B += b_usd
        if cls == "stable":
            stab_B += b_usd
            stab_Bpi += b_usd * (1.0 + pi)
        else:
            unp_D += s_usd
            unp_B += b_usd
            unp_Dtau += s_usd * tau
            unp_Btau += b_usd * tau

    net = unp_D - unp_B
    net_tau = unp_Dtau - unp_Btau
    out = pd.DataFrame(dict(RI=stab_B / net_tau, RII=stab_Bpi / net,
                            U=tot_B / tot_D, D=tot_D, B=tot_B, net_unpegged=net), index=idx)
    return dict(metric=out, grid=grid, missing=miss, ffill_rows=int(ffill_used),
                px_days_ffilled=n_ffill_px)


def _llama_daily(fn: pathlib.Path, sup_key: str, bor_key: str) -> tuple[dict, dict]:
    d = json.loads(fn.read_text())
    ct = d["chainTvls"]

    def to_map(entries):
        m = {}
        for e in entries:
            ts = pd.Timestamp(dt.datetime.fromtimestamp(e["date"], dt.timezone.utc))
            m[ts.normalize()] = e["tokens"]
        return m
    return to_map(ct[sup_key]["tokensInUsd"]), to_map(ct[bor_key]["tokensInUsd"])


def build_llama_metric(sources: list[tuple[pathlib.Path, str, str]], tau_map: dict,
                       uniform_tau: float | None = None) -> pd.DataFrame:
    """DeFiLlama arm.  D_j = tvl_j + borrowed_j  (the 'tvl' series is NET -- pinned in
    pin_llama_definition() before this is used)."""
    maps = [_llama_daily(fn, sk, bk) for fn, sk, bk in sources]
    dates = sorted(set.intersection(*[set(S) & set(B) for S, B in maps]))
    rows = []
    for d0 in dates:
        sB = sBpi = uD = uB = uDt = uBt = tD = tB = 0.0
        for S, B in maps:
            s, b = S[d0], B[d0]
            for t in set(s) | set(b):
                cls = coin_class(t)
                if cls == "drop":
                    continue
                bv = float(b.get(t, 0.0))
                sv = float(s.get(t, 0.0)) + bv
                tD += sv
                tB += bv
                if cls == "stable":
                    sB += bv
                    sBpi += bv * (1.0 + tau_map.get("__pi__", {}).get(t.upper(), 0.05))
                else:
                    tau = uniform_tau if uniform_tau is not None else tau_map.get(t.upper(), 0.75)
                    uD += sv
                    uB += bv
                    uDt += sv * tau
                    uBt += bv * tau
        net, nett = uD - uB, uDt - uBt
        rows.append((d0, sB / nett if nett > 0 else np.nan,
                     sBpi / net if net > 0 else np.nan,
                     tB / tD if tD > 0 else np.nan, tD, tB, net))
    return pd.DataFrame(rows, columns=["date", "RI", "RII", "U", "D", "B", "net_unpegged"]
                        ).set_index("date")


def pin_llama_definition(eth_px: pd.Series) -> dict:
    """BUG-CLASS [D].  DeFiLlama's lending 'tvl' is NET for some adapters and GROSS for others.
    Pin it empirically against the on-chain panel over the overlapping window, per token, BEFORE
    either series is used.  Reports the median ratio under both hypotheses."""
    S, B = _llama_daily(LLAMA_AAVE, "Ethereum", "Ethereum-borrowed")
    df = pd.read_csv(PANEL_CSV, low_memory=False)
    df["date"] = pd.to_datetime(df["date"], utc=True)
    df["ok"] = df["ok"].astype(bool)
    tp = pd.read_csv(TOKPX_CSV)
    tp["date"] = pd.to_datetime(tp["date"], utc=True)
    tp = tp.set_index("date")
    out = {}
    for tok, ven in [("WETH", "aave_v3_WETH"), ("USDC", "aave_v3_USDC"),
                     ("USDT", "aave_v3_USDT"), ("DAI", "aave_v3_DAI")]:
        p = df[(df.venue == ven) & df.ok].set_index("date")
        px = eth_px if tok == "WETH" else tp[tok]
        common = sorted(set(S) & set(p.index))
        if not common:
            continue
        s_on = np.array([p.loc[c, "S"] * float(px.get(c, np.nan)) for c in common], float)
        b_on = np.array([p.loc[c, "B"] * float(px.get(c, np.nan)) for c in common], float)
        tvl = np.array([S[c].get(tok, np.nan) for c in common], float)
        bor = np.array([B[c].get(tok, np.nan) for c in common], float)
        m = np.isfinite(s_on) & np.isfinite(tvl) & np.isfinite(bor) & (s_on > 0)
        out[tok] = dict(n=int(m.sum()),
                        ratio_if_net=float(np.median((tvl[m] + bor[m]) / s_on[m])),
                        ratio_if_gross=float(np.median(tvl[m] / s_on[m])),
                        borrow_ratio=float(np.median(bor[m] / b_on[m])))
    net_err = np.mean([abs(v["ratio_if_net"] - 1) for v in out.values()])
    gross_err = np.mean([abs(v["ratio_if_gross"] - 1) for v in out.values()])
    out["verdict"] = "NET (D_j = tvl_j + borrowed_j)" if net_err < gross_err else "GROSS"
    out["mean_abs_err_net"] = float(net_err)
    out["mean_abs_err_gross"] = float(gross_err)
    return out


# =========================================================================== signal engine
def expanding_threshold(x: np.ndarray, q: float, min_hist: int) -> np.ndarray:
    """Percentile of x[0:t] (STRICTLY up to t-1) for each t.  NaN before min_hist."""
    n = x.size
    out = np.full(n, np.nan)
    for t in range(min_hist, n):
        h = x[:t]
        h = h[np.isfinite(h)]
        if h.size >= min_hist:
            out[t] = np.percentile(h, q)
    return out


def state_machine(F: np.ndarray, q_in: float, q_out: float, H: int,
                  min_hist: int) -> np.ndarray:
    """Returns state[i] in {0,1}: short over the trading day (signal date i + 1)."""
    thr_in = expanding_threshold(F, q_in, min_hist)
    thr_out = expanding_threshold(F, q_out, min_hist)
    st = np.zeros(F.size, int)
    pos, held = 0, 0
    for i in range(F.size):
        if not np.isfinite(thr_in[i]) or not np.isfinite(F[i]):
            st[i] = 0
            pos, held = 0, 0
            continue
        if pos == 0:
            if F[i] > thr_in[i]:
                pos, held = 1, 0
        else:
            held += 1
            if (np.isfinite(thr_out[i]) and F[i] < thr_out[i]) or held >= H:
                pos, held = 0, 0
        st[i] = pos
    return st


# =========================================================================== backtest engine
_GRID_CACHE: dict = {}


def prep_grid(mkt: dict, sym: str, lo: pd.Timestamp, hi: pd.Timestamp,
              drop_boundary_funding: bool) -> dict:
    """Everything about the market that does not depend on the signal, built once and cached.
    Trading day D means: short over [D 00:00, D+1 00:00) at the perp OPEN of each 00:00 bar."""
    key = (sym, lo, hi, drop_boundary_funding)
    if key in _GRID_CACHE:
        return _GRID_CACHE[key]
    p0 = mkt["perp_open"]
    nxt = p0.index + pd.Timedelta(days=1)
    have_next = pd.Index(nxt).isin(p0.index)
    days = p0.index[(p0.index >= lo) & (p0.index <= hi) & have_next]
    px = p0.reindex(days).values.astype(float)
    px1 = p0.reindex(days + pd.Timedelta(days=1)).values.astype(float)
    assert np.isfinite(px).all() and np.isfinite(px1).all(), "price gap on the trading grid"
    f = mkt["funding"]
    parts = [f.reindex(days + pd.Timedelta(hours=8)).values,
             f.reindex(days + pd.Timedelta(hours=16)).values]
    if not drop_boundary_funding:
        parts.append(f.reindex(days + pd.Timedelta(days=1)).values)
    fsum = np.nansum(np.vstack([p.astype(float) for p in parts]), axis=0)
    dep, dfb = mkt["depth"], mkt["depth_fallback"]
    d = {}
    for k in ("bid_med", "ask_med", "bid_p5", "ask_p5"):
        d[k] = dep[k].reindex(days).fillna(dfb[k]).values.astype(float)
    g = dict(days=days, px=px, px1=px1, ret=(px1 - px) / px, fsum=fsum, depth=d)
    _GRID_CACHE[key] = g
    return g


def backtest(state: pd.Series, mkt: dict, tier: float, scenario: str, side: int = -1,
             lag_days: int = 0, hs: float = 0.0, drop_boundary_funding: bool = False,
             sym: str = "") -> dict:
    """state: index = SIGNAL date D, value in {0,1}. Position is held over trading day D+1.
    side = -1 for SHORT, +1 for LONG.  Returns daily P&L (USD), trades and diagnostics."""
    sc = COST_SCENARIOS[scenario]
    held = pd.Series(state.values, index=state.index + pd.Timedelta(days=1 + lag_days))
    G = prep_grid(mkt, sym, held.index.min(), held.index.max(), drop_boundary_funding)
    days, px, px1, fsum = G["days"], G["px"], G["px1"], G["fsum"]
    h = held.reindex(days).fillna(0).values.astype(np.int64)

    gross = side * h * tier * G["ret"]
    funding = -side * h * tier * fsum      # a SHORT (side=-1) RECEIVES +rate*notional
    dsfx = "_p5" if sc["depth"] == "p5" else "_med"
    impact_on = scenario not in ("ZERO_COST", "MAKER_FLOOR")   # maker legs pay no impact

    def leg_cost(k: int, buy: bool) -> float:
        c = sc["fee"] + sc["hs_mult"] * hs
        if impact_on:
            dq = G["depth"][("ask" if buy else "bid") + dsfx][k]
            if dq > 0:
                c += 0.5 * 0.01 * tier / dq
        return c

    cost = np.zeros(days.size)
    trades = []
    i = 0
    n = days.size
    while i < n:
        if h[i] == 0:
            i += 1
            continue
        j = i
        while j + 1 < n and h[j + 1] == 1:
            j += 1
        # entry leg on day i (a SHORT sells -> hits the bid), exit leg attributed to day j
        c_in = leg_cost(i, buy=(side > 0)) * tier
        c_out = leg_cost(j, buy=(side < 0)) * tier
        cost[i] += c_in
        cost[j] += c_out
        g = float(gross[i:j + 1].sum())
        f = float(funding[i:j + 1].sum())
        trades.append(dict(entry=days[i], exit=days[j] + pd.Timedelta(days=1),
                           days=int(j - i + 1), entry_px=float(px[i]), exit_px=float(px1[j]),
                           gross=g, funding=f, cost=float(c_in + c_out),
                           net=float(g + f - c_in - c_out)))
        i = j + 1

    daily = gross + funding - cost
    # BUG-CLASS [H]
    lhs, rhs = float(daily.sum()), float(sum(t["net"] for t in trades))
    assert abs(lhs - rhs) < 1e-6 * max(1.0, abs(lhs)), f"identity broken {lhs} vs {rhs}"
    return dict(days=days, daily=daily, ret=daily / tier, trades=trades, h=h,
                gross=float(gross.sum()), funding=float(funding.sum()),
                cost=float(cost.sum()), net=lhs, tim=float(h.mean()))


def by_year(days: pd.DatetimeIndex, r: np.ndarray, trades: list[dict]) -> dict:
    out = {}
    yr = days.year.values
    for y in sorted(set(yr.tolist())):
        m = yr == y
        tr = [t for t in trades if t["entry"].year == y]
        out[int(y)] = dict(days=int(m.sum()), ret=float(r[m].sum()),
                           sharpe=sharpe(r[m]), pf_daily=pf(r[m]),
                           pf_trade=pf(np.array([t["net"] for t in tr], float)) if tr else float("nan"),
                           trades=len(tr),
                           first=str(days[m][0].date()), last=str(days[m][-1].date()))
    return out


# =========================================================================== main
def main() -> None:
    t_start = dt.datetime.now(dt.timezone.utc)
    log("=" * 100)
    log("CANDIDATE: Aggregate Deposit/Borrow Fragility Metric as a Forced-Selling Short Signal")
    log("SOURCE   : Bertomeu, Martin & Sall, 'Measuring DeFi Risk', arXiv:2609.07902v1 (2026-09-07)")
    log("           risk-measurement paper; the directional SHORT overlay is OUR extension.")
    log(f"RUN      : {t_start.isoformat()}")
    log("=" * 100)
    log("PRE-REGISTRATION (frozen before any P&L):")
    for k, v in PREREG.items():
        log(f"  {k:18s} = {v}")
    log("")

    # --------------------------------------------------------------- 1. real tau / pi
    cfg = json.loads(AAVE_CFG.read_text())
    tau_map = {k.upper(): v["liq_threshold"] for k, v in cfg["assets"].items()}
    tau_map["__pi__"] = {k.upper(): max(0.0, v["liq_bonus"] - 1.0) for k, v in cfg["assets"].items()}
    log(f"[1] REAL on-chain Aave v3 reserve config: {len(cfg['assets'])} reserves, block "
        f"{cfg['block_number']} ({cfg['block_time_utc']}), cross-checked "
        f"Pool.getConfiguration == PoolDataProvider.getReserveConfigurationData.")
    log(f"    tau(WETH)={tau_map.get('WETH')}  tau(WBTC)={tau_map.get('WBTC')}  "
        f"pi(WETH)={tau_map['__pi__'].get('WETH')}")
    log("    BUG-CLASS [G]: this is a POINT-IN-TIME read applied to the whole history. A uniform-"
        "tau sensitivity (percentile-rank-identical by construction) is run below.")
    log("")

    # --------------------------------------------------------------- 2. market data
    log("[2] Market data (Binance, real):")
    mkts = {}
    for s in ("ETHUSDT", "BTCUSDT"):
        mkts[s] = load_market(s)
        m = mkts[s]
        log(f"    {s}: perp 00:00 opens {m['perp_open'].index.min().date()}.."
            f"{m['perp_open'].index.max().date()} ({len(m['perp_open'])}d); "
            f"funding {len(m['funding'])} settlements "
            f"{m['funding'].index.min().date()}..{m['funding'].index.max().date()}; "
            f"depth {len(m['depth'])} days")
    cm = json.loads(COSTMODEL.read_text())
    HS = {s: float(cm["per_symbol"][s]["hs_perp_used"]) for s in ("ETHUSDT", "BTCUSDT")}
    log(f"    measured Roll half-spreads (REUSED AS DATA, problem7 cost_model.json): "
        f"ETH {HS['ETHUSDT']*1e4:.3f} bp, BTC {HS['BTCUSDT']*1e4:.3f} bp")
    for s in ("ETHUSDT", "BTCUSDT"):
        d = mkts[s]["depth"]
        log(f"    {s} 1%-band depth (USD): median bid {d['bid_med'].median():,.0f} / "
            f"p5-intraday median {d['bid_p5'].median():,.0f}  -> impact on 250k at median "
            f"depth = {0.5*0.01*250_000/d['bid_med'].median()*1e4:.3f} bp")
    log("")

    # --------------------------------------------------------------- 3. funding sign check
    fund_eth = mkts["ETHUSDT"]["funding"]
    pos_share = float((fund_eth > 0).mean())
    log(f"[3] BUG-CLASS [C] funding sign. ETHUSDT funding rate is POSITIVE on "
        f"{pos_share*100:.1f}% of settlements (mean {fund_eth.mean()*1e4:.3f} bp/8h = "
        f"{fund_eth.mean()*3*365*100:.2f}%/yr). Convention implemented: a SHORT RECEIVES "
        f"+rate*notional. A permanently-short position therefore EARNS carry on average -- this "
        f"is a construction-side positive bias and is isolated explicitly in the placebo block.")
    log("")

    # --------------------------------------------------------------- 4. signal sources
    log("[4] Signal construction.")
    pin = pin_llama_definition(mkts["ETHUSDT"]["spot23"])
    log(f"    BUG-CLASS [D] DeFiLlama net-vs-gross pin: verdict = {pin['verdict']}")
    for tok in ("WETH", "USDC", "USDT", "DAI"):
        if tok in pin:
            v = pin[tok]
            log(f"      {tok:5s} n={v['n']:4d}  (tvl+borrowed)/S_onchain={v['ratio_if_net']:.4f}"
                f"   tvl/S_onchain={v['ratio_if_gross']:.4f}   B_llama/B_onchain="
                f"{v['borrow_ratio']:.4f}")
    assert pin["verdict"].startswith("NET"), "llama definition pin failed -- do not proceed"

    pan = build_panel_metric(mkts["ETHUSDT"]["spot23"], tau_map)
    log(f"    on-chain panel: block-time offset from the labelled date = "
        f"{pan['grid']['min_h']:.3f}..{pan['grid']['max_h']:.3f} h (mean "
        f"{pan['grid']['mean_h']:.3f}) -> BUG-CLASS [B] CONFIRMED: the label is 00:00 but the "
        f"read is ~23:00 of the SAME day. Entry is at date+1 00:00 UTC (1 h later).")
    npre = sum(v.get("n_prelaunch", 0) for v in pan["missing"].values())
    ngap = sum(v.get("gaps_after_launch", 0) for v in pan["missing"].values())
    log(f"    BUG-CLASS [A] ok=False rows: {npre} are PRE-LAUNCH (market not deployed yet) and "
        f"{ngap} are post-launch gaps; forward-filled rows actually used = {pan['ffill_rows']}.")
    for ven, v in sorted(pan["missing"].items()):
        log(f"      {ven:18s} first_ok {v['first_ok']}  ok_days {v['n_ok']:5d}  "
            f"post-launch gaps {v['gaps_after_launch']}")

    P = pan["metric"]
    log(f"    PANEL R_I  : n={P['RI'].notna().sum()}  min {P['RI'].min():.3f}  "
        f"median {P['RI'].median():.3f}  max {P['RI'].max():.3f}")
    log(f"    PANEL R_II : min {P['RII'].min():.3f}  median {P['RII'].median():.3f}  "
        f"max {P['RII'].max():.3f}")
    log("    NOTE (fidelity, stated before any P&L): the on-chain panel's UNPEGGED side is WETH "
        "ONLY (no wstETH/WBTC/LINK reserves are in it), so sum_{j>0}(D_j-B_j) is far smaller "
        "than the paper's own basket and R_I sits well above 1 throughout. The DeFiLlama arms "
        "carry the FULL basket and are the paper-faithful reconstruction; both are reported.")

    L_AAVE = build_llama_metric([(LLAMA_AAVE, "Ethereum", "Ethereum-borrowed")], tau_map)
    L_BOTH = build_llama_metric([(LLAMA_AAVE, "Ethereum", "Ethereum-borrowed"),
                                 (LLAMA_COMP, "Ethereum", "Ethereum-borrowed")], tau_map)
    # all-chain: top-level 'tokensInUsd' is the net all-chain supply, chainTvls['borrowed'] the
    # all-chain borrow.  Built directly because the all-chain supply series is not under
    # chainTvls at all.
    _d = json.loads(LLAMA_AAVE.read_text())
    _sup = {pd.Timestamp(dt.datetime.fromtimestamp(e["date"], dt.timezone.utc)).normalize():
            e["tokens"] for e in _d["tokensInUsd"]}
    _bor = {pd.Timestamp(dt.datetime.fromtimestamp(e["date"], dt.timezone.utc)).normalize():
            e["tokens"] for e in _d["chainTvls"]["borrowed"]["tokensInUsd"]}
    _rows = []
    for d0 in sorted(set(_sup) & set(_bor)):
        s, b = _sup[d0], _bor[d0]
        sB = sBpi = uD = uB = uDt = uBt = tD = tB = 0.0
        for t in set(s) | set(b):
            cls = coin_class(t)
            if cls == "drop":
                continue
            bv = float(b.get(t, 0.0))
            sv = float(s.get(t, 0.0)) + bv
            tD += sv
            tB += bv
            if cls == "stable":
                sB += bv
                sBpi += bv * (1.0 + tau_map["__pi__"].get(t.upper(), 0.05))
            else:
                tau = tau_map.get(t.upper(), 0.75)
                uD += sv
                uB += bv
                uDt += sv * tau
                uBt += bv * tau
        net, nett = uD - uB, uDt - uBt
        _rows.append((d0, sB / nett if nett > 0 else np.nan, sBpi / net if net > 0 else np.nan,
                      tB / tD if tD > 0 else np.nan, tD, tB, net))
    L_ALL = pd.DataFrame(_rows, columns=["date", "RI", "RII", "U", "D", "B", "net_unpegged"]
                         ).set_index("date")

    for nm, dfm in [("C_LLAMA_AAVE_ETH", L_AAVE), ("C2_LLAMA_AAVE_COMP_ETH", L_BOTH),
                    ("D_LLAMA_ALLCHAIN", L_ALL)]:
        log(f"    {nm:24s} {dfm.index.min().date()}..{dfm.index.max().date()} n={len(dfm)}  "
            f"R_I min {dfm['RI'].min():.3f} med {dfm['RI'].median():.3f} max {dfm['RI'].max():.3f}")
    log("    BUG-CLASS [E]: DeFiLlama revises history retroactively when adapters change, so "
        "these are NOT point-in-time vintages. That is a genuine look-ahead channel and is "
        "exactly why the llama arms are SECONDARY and the on-chain panel is the headline.")
    log("")

    # --------------------------------------------------------------- 5. arms
    def make_state(sig: pd.Series, H: int | None = None, q_in: float | None = None,
                   q_out: float | None = None) -> pd.Series:
        """Trimmed to start at the first DECIDABLE date, so the 180-day expanding-window
        warm-up is not counted as flat trading days that would deflate the Sharpe."""
        F = sig.values.astype(float)
        st = state_machine(F, q_in or PREREG["Q_ENTER"], q_out or PREREG["Q_EXIT"],
                           H or PREREG["H_HOLD"], PREREG["MIN_HIST"])
        return pd.Series(st, index=sig.index).iloc[PREREG["MIN_HIST"]:]

    ARMS: dict[str, dict] = {}
    ARMS["A_PANEL_RI_ETH"] = dict(sig=P["RI"].dropna(), sym="ETHUSDT",
                                  desc="HEADLINE/GATE: on-chain panel R_I (eq 2.3) -> short ETH perp")
    ARMS["A2_PANEL_RII_ETH"] = dict(sig=P["RII"].dropna(), sym="ETHUSDT",
                                    desc="secondary metric R_II (eq 2.5)")
    for k in PREREG["K_DELTA"]:
        ARMS[f"B_PANEL_dRI_k{k}"] = dict(sig=P["RI"].diff(k).dropna(), sym="ETHUSDT",
                                         desc=f"secondary: {k}-day change in R_I")
    ARMS["C_LLAMA_AAVE_ETH"] = dict(sig=L_AAVE["RI"].dropna(), sym="ETHUSDT",
                                    desc="secondary: DeFiLlama Aave v3 Ethereum, FULL basket")
    ARMS["C2_LLAMA_AAVE_COMP_ETH"] = dict(sig=L_BOTH["RI"].dropna(), sym="ETHUSDT",
                                          desc="secondary: Aave v3 + Compound v3 Ethereum "
                                               "(closest to the paper's own sample)")
    ARMS["D_LLAMA_ALLCHAIN_BTC"] = dict(sig=L_ALL["RI"].dropna(), sym="BTCUSDT",
                                        desc="secondary: all-chain Aave v3 aggregate -> short BTC")
    ARMS["D2_LLAMA_ALLCHAIN_ETH"] = dict(sig=L_ALL["RI"].dropna(), sym="ETHUSDT",
                                         desc="secondary: all-chain aggregate -> short ETH "
                                              "(longest span, adds a partial 2022 bucket)")

    log("[5] ARM RESULTS -- TYPICAL costs, gate tier $250 000, SHORT.")
    log("    (g4 = rigor gate 4: Sharpe CI low > 0 AND trade-PF CI low > 1.0)")
    log("    (g7 = BRUTAL gate 7: Sharpe CI low > 0.5 AND trade-PF CI low > 1.5)")
    results = {}
    for name, a in ARMS.items():
        st = make_state(a["sig"])
        bt = backtest(st, mkts[a["sym"]], PREREG["GATE_TIER"], "TYPICAL",
                      hs=HS[a["sym"]], sym=a["sym"])
        g = gate_stats(bt["ret"], bt["trades"])
        results[name] = dict(desc=a["desc"], sym=a["sym"], gate=g, bt_summary=dict(
            n_days=int(bt["days"].size), tim=bt["tim"], gross=bt["gross"],
            funding=bt["funding"], cost=bt["cost"], net=bt["net"],
            ann_ret=float(bt["ret"].mean() * 365),
            first=str(bt["days"][0].date()), last=str(bt["days"][-1].date())))
        log("  " + fmt_gate(g, name))
        log(f"      {a['desc']}")
        log(f"      span {bt['days'][0].date()}..{bt['days'][-1].date()}  "
            f"{bt['days'].size}d  time-in-mkt {bt['tim']*100:5.1f}%  "
            f"ann.ret {bt['ret'].mean()*365*100:+6.2f}%  "
            f"P&L decomposition: price {bt['gross']:+,.0f} / funding {bt['funding']:+,.0f} / "
            f"cost {-bt['cost']:+,.0f} = net {bt['net']:+,.0f} USD")
    log("")

    HEAD = PREREG["HEADLINE_ARM"]
    head_sig = ARMS[HEAD]["sig"]
    head_sym = ARMS[HEAD]["sym"]
    head_state = make_state(head_sig)
    head_bt = backtest(head_state, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                       hs=HS[head_sym], sym=head_sym)
    head_gate = gate_stats(head_bt["ret"], head_bt["trades"])

    # ---- structural notes found by the independent diagnostics script and re-derived here
    log("[5b] STRUCTURAL NOTES (each re-derived independently in "
        "defi_aggregate_fragility_diagnostics.py).")
    rr = (P["RII"] / P["RI"]).dropna()
    log(f"     R_II/R_I on the panel is a CONSTANT {rr.min():.6f} (spread {rr.max()-rr.min():.2e}) "
        f"= tau_WETH*(1+pi_stable) = {tau_map['WETH']*(1+tau_map['__pi__']['USDC']):.6f}. With a "
        f"single unpegged coin and a single stable-side pi, eq (2.5) is an exact positive scalar "
        f"multiple of eq (2.3), so their percentile ranks -- and hence the signals -- are "
        f"IDENTICAL. Arms A and A2 being byte-identical is that identity, not a copy/paste bug.")
    durs = np.array([t["days"] for t in head_bt["trades"]], int)
    n_stop = int((durs >= PREREG["H_HOLD"]).sum())
    log(f"     Exit reasons: {n_stop} of {durs.size} positions ({n_stop/max(1,durs.size)*100:.0f}%) "
        f"exit on the H={PREREG['H_HOLD']} time stop; mean duration {durs.mean():.2f} d. R_I "
        f"trends up so strongly that it almost never falls back below its own EXPANDING 50th "
        f"percentile inside the holding window, so the pre-registered mean-reversion exit is "
        f"effectively inert and the rule degenerates to a fixed {PREREG['H_HOLD']}-day short.")
    log(f"     Absolute-threshold reading of the paper: R_I > 1 means current prices already "
        f"trigger. Panel R_I is in [{P['RI'].min():.2f}, {P['RI'].max():.2f}] -- above 1 on "
        f"{float((P['RI']>1).mean())*100:.0f}% of days -- while the paper-faithful full-basket "
        f"llama arm never exceeds {L_BOTH['RI'].max():.3f}. An absolute-threshold version of the "
        f"overlay would therefore be always-on in one arm and never-on in the other; only the "
        f"pre-registered RELATIVE (expanding-percentile) form is testable at all.")
    early = L_ALL[L_ALL.index < pd.Timestamp("2022-06-01", tz="UTC")]
    log(f"     All-chain llama arm data-onboarding artefact: {int((early['D']*0 + (early['RI']<0.05)).sum())} "
        f"of its first {len(early)} days have essentially no recognised stable borrow (adapters "
        f"not yet written for most chains), so its expanding q90 is set by an onboarding "
        f"artefact rather than by real fragility. Arms D/D2 are reported but are NOT usable "
        f"evidence, and they also fail the MIN_TRADES={MIN_TRADES} validity guard (1 trade each).")
    log("")

    # --------------------------------------------------------------- 6. OOS by year
    log("[6] OOS by calendar year -- HEADLINE arm, TYPICAL, $250k.")
    log("    Span is 3.1 trading years after the 180-day expanding-window warm-up, so the "
        "buckets are 2023 (PARTIAL, from the warm-up end), 2024, 2025, 2026 (PARTIAL, to the "
        "data end). 2 of 4 buckets are partial. The all-chain llama arm (D2) adds a partial "
        "2022 bucket and is reported for that reason.")
    oos = by_year(head_bt["days"], head_bt["ret"], head_bt["trades"])
    for y, v in oos.items():
        log(f"    {y}  {v['first']}..{v['last']}  {v['days']:4d}d  trades {v['trades']:3d}  "
            f"ret {v['ret']*100:+7.2f}%  Sharpe {v['sharpe']:+6.2f}  "
            f"dailyPF {v['pf_daily']:5.2f}  tradePF {v['pf_trade']:6.2f}")
    st_d2 = make_state(ARMS["D2_LLAMA_ALLCHAIN_ETH"]["sig"])
    bt_d2 = backtest(st_d2, mkts["ETHUSDT"], PREREG["GATE_TIER"], "TYPICAL",
                     hs=HS["ETHUSDT"], sym="ETHUSDT")
    oos_d2 = by_year(bt_d2["days"], bt_d2["ret"], bt_d2["trades"])
    log("    D2_LLAMA_ALLCHAIN_ETH (longest span):")
    for y, v in oos_d2.items():
        log(f"    {y}  {v['first']}..{v['last']}  {v['days']:4d}d  trades {v['trades']:3d}  "
            f"ret {v['ret']*100:+7.2f}%  Sharpe {v['sharpe']:+6.2f}  tradePF {v['pf_trade']:6.2f}")
    log("")

    # --------------------------------------------------------------- 7. fluke check
    log("[7] FLUKE-WINDOW CHECK (rigor gate 5) -- HEADLINE arm.")
    log("    NOTE: the paper's own motivating episode is mid-2021, which is BEFORE every data "
        "series available here begins. This test therefore cannot reproduce the authors' "
        "headline event and is genuinely out-of-sample relative to their evidence.")
    yrs = list(oos)
    fl = {}
    if yrs:
        best = max(yrs, key=lambda y: oos[y]["ret"])
        m = head_bt["days"].year.values != best
        tr = [t for t in head_bt["trades"] if t["entry"].year != best]
        g = gate_stats(head_bt["ret"][m], tr)
        fl["best_year_excluded"] = dict(year=int(best), gate=g)
        log("  " + fmt_gate(g, f"drop best year ({best})"))
        cl = trade_clusters(head_bt["trades"])
        if cl:
            sums = [sum(head_bt["trades"][i]["net"] for i in c) for c in cl]
            bi = int(np.argmax(sums))
            drop = set(cl[bi])
            tr2 = [t for i, t in enumerate(head_bt["trades"]) if i not in drop]
            keep = np.ones(head_bt["days"].size, bool)
            for i in drop:
                t = head_bt["trades"][i]
                keep &= ~((head_bt["days"] >= t["entry"]) & (head_bt["days"] < t["exit"]))
            g2 = gate_stats(head_bt["ret"][keep], tr2)
            fl["best_cluster_excluded"] = dict(cluster_pnl=float(sums[bi]),
                                               share_of_net=float(sums[bi] / head_bt["net"])
                                               if head_bt["net"] else float("nan"), gate=g2)
            log("  " + fmt_gate(g2, "drop best trade-cluster"))
    log("")

    # --------------------------------------------------------------- 8. degeneracy arms
    log("[8] MANDATORY DEGENERACY ARMS (run alongside, not after).")
    U = P["U"].dropna()
    dD = (P["D"].pct_change(7)).dropna()
    px_sig = mkts["ETHUSDT"]["spot23"].reindex(P.index).ffill()
    trend = px_sig.pct_change(7).dropna()
    controls = {
        "(a) raw utilization U_t = B/D": U,
        "(b) 7d deposit growth dD_t": dD,
        "(c) 7d price trend (short after a rally)": trend,
    }
    deg = {}
    for lbl, sig in controls.items():
        st = make_state(sig)
        bt = backtest(st, mkts["ETHUSDT"], PREREG["GATE_TIER"], "TYPICAL",
                      hs=HS["ETHUSDT"], sym="ETHUSDT")
        g = gate_stats(bt["ret"], bt["trades"])
        deg[lbl] = dict(gate=g, tim=bt["tim"], ann=float(bt["ret"].mean() * 365),
                        net=bt["net"], funding=bt["funding"], gross=bt["gross"])
        log("  " + fmt_gate(g, lbl))
        log(f"      time-in-mkt {bt['tim']*100:5.1f}%  ann {bt['ret'].mean()*365*100:+6.2f}%  "
            f"price {bt['gross']:+,.0f} / funding {bt['funding']:+,.0f}")
        # paired difference vs the headline on the common trading grid
        common = head_bt["days"].intersection(bt["days"])
        a = pd.Series(head_bt["ret"], index=head_bt["days"]).reindex(common).values
        b = pd.Series(bt["ret"], index=bt["days"]).reindex(common).values
        dg = block_bootstrap(a - b)
        deg[lbl]["diff_vs_headline"] = dg
        log(f"      DIFF (headline - control): Sharpe {dg['sharpe_point']:+6.2f} "
            f"CI[{dg['sharpe_lo']:+6.2f},{dg['sharpe_hi']:+6.2f}]  -> "
            f"{'headline ADDS information' if dg['sharpe_lo'] > 0 else 'CI crosses zero: NO incremental information'}")

    # (d) unconditional always-short, on exactly the headline's own decidable span
    st_all = pd.Series(1, index=head_state.index)
    bt_all = backtest(st_all, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                      hs=HS[head_sym], sym=head_sym)
    g_all = gate_stats(bt_all["ret"], bt_all["trades"])
    deg["(d) unconditional ALWAYS-SHORT"] = dict(
        gate=g_all, tim=bt_all["tim"], ann=float(bt_all["ret"].mean() * 365),
        net=bt_all["net"], funding=bt_all["funding"], gross=bt_all["gross"])
    log("  " + fmt_gate(g_all, "(d) unconditional ALWAYS-SHORT"))
    log(f"      ann {bt_all['ret'].mean()*365*100:+6.2f}%  price {bt_all['gross']:+,.0f} / "
        f"funding {bt_all['funding']:+,.0f} / cost {-bt_all['cost']:+,.0f}")
    scaled = bt_all["ret"].mean() * 365 * head_bt["tim"]
    log(f"      exposure-matched always-short (scaled to the headline's "
        f"{head_bt['tim']*100:.1f}% time-in-market): {scaled*100:+.2f}% ann. vs headline "
        f"{head_bt['ret'].mean()*365*100:+.2f}%")
    log("")

    # --------------------------------------------------------------- 8b. hypothesis test
    log("[8b] UNDERLYING-HYPOTHESIS TEST (rule-free).")
    log("     The trading rule bundles the metric with a percentile trigger, a holding period "
        "and costs. This tests the ECONOMIC THESIS on its own: if system-wide over-leverage "
        "precedes deleveraging-driven forced selling, then a HIGH fragility reading must predict "
        "a LOWER forward return. Spearman rank correlation between F_t and the forward "
        f"{PREREG['H_HOLD']}-day perp return (entry at t+1 open, exit at t+1+H open), with a "
        "block bootstrap over the same 20-day blocks. A NEGATIVE correlation supports the thesis.")
    from scipy.stats import spearmanr  # noqa: PLC0415
    p0e = mkts["ETHUSDT"]["perp_open"]
    H = PREREG["H_HOLD"]

    def fwd_ret(sig_index: pd.DatetimeIndex) -> np.ndarray:
        a = sig_index + pd.Timedelta(days=1)
        b = sig_index + pd.Timedelta(days=1 + H)
        pa = p0e.reindex(a).values.astype(float)
        pb = p0e.reindex(b).values.astype(float)
        return pb / pa - 1.0

    hyp = {}
    for lbl, s in [("PANEL R_I (headline metric)", P["RI"].dropna()),
                   ("LLAMA aave-v3 ETH R_I (full basket)", L_AAVE["RI"].dropna()),
                   ("LLAMA aave+comp ETH R_I", L_BOTH["RI"].dropna()),
                   ("PANEL utilization U_t (control)", P["U"].dropna())]:
        s = s.iloc[PREREG["MIN_HIST"]:]
        f = fwd_ret(s.index)
        m = np.isfinite(f) & np.isfinite(s.values)
        x, y = s.values[m], f[m]
        rho = float(spearmanr(x, y).statistic)
        rng2 = np.random.default_rng(SEED + 3)
        nb = int(math.ceil(x.size / BOOT_L))
        bs = np.empty(1000)
        for b in range(1000):
            st_ = rng2.integers(0, max(1, x.size - BOOT_L + 1), size=nb)
            ii = (st_[:, None] + np.arange(BOOT_L)[None, :]).ravel()[:x.size]
            bs[b] = spearmanr(x[ii], y[ii]).statistic
        lo95, hi95 = float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))
        # top-decile conditional mean, causal expanding percentile
        thr = expanding_threshold(s.values.astype(float), PREREG["Q_ENTER"], 1)
        top = np.isfinite(thr) & (s.values > thr) & m
        rest = np.isfinite(thr) & ~(s.values > thr) & m
        hyp[lbl] = dict(spearman=rho, ci=[lo95, hi95], n=int(x.size),
                        top_decile_mean_fwd=float(np.nanmean(f[top])) if top.any() else float("nan"),
                        rest_mean_fwd=float(np.nanmean(f[rest])) if rest.any() else float("nan"),
                        n_top=int(top.sum()))
        log(f"     {lbl:38s} rho {rho:+.4f} CI[{lo95:+.4f},{hi95:+.4f}]  n={x.size:4d}  "
            f"fwd{H}d mean: top-decile {np.nanmean(f[top])*100:+6.2f}% vs rest "
            f"{np.nanmean(f[rest])*100:+6.2f}%  "
            f"({'supports thesis' if hi95 < 0 else 'no support: CI includes 0 or is positive'})")
    log("")

    # --------------------------------------------------------------- 9. PLACEBO (BRUTAL gate 8)
    log("[9] BRUTAL GATE 8 -- MANDATORY PLACEBO / MECHANICAL-CONSTRUCTION CHECK.")
    log("    Construction-bias audit FIRST: this P&L is a directional perp short with real "
        "costs, so it is NOT non-negative by construction. The one genuine construction-side "
        "positive bias is FUNDING: a short RECEIVES funding whenever the rate is positive, "
        "which it is most of the time. Any always-short exposure therefore earns carry "
        "regardless of signal. Three placebos below isolate exactly that.")
    rng = np.random.default_rng(SEED + 7)
    head_ann = float(head_bt["ret"].mean() * 365)
    durs = np.array([t["days"] for t in head_bt["trades"]], int)
    n_tr = len(head_bt["trades"])
    sig_idx = head_state.index          # exactly the headline's own decidable span
    elig = np.arange(sig_idx.size)

    # P1 random-entry placebo: same trade count, durations resampled from the real ones
    p1 = np.empty(PREREG["PLACEBO_N"])
    p1_sh = np.empty(PREREG["PLACEBO_N"])
    for b in range(PREREG["PLACEBO_N"]):
        st = np.zeros(sig_idx.size, int)
        for _ in range(n_tr):
            s0 = int(rng.choice(elig))
            d0 = int(rng.choice(durs)) if durs.size else 1
            st[s0:min(s0 + d0, sig_idx.size)] = 1
        bt = backtest(pd.Series(st, index=sig_idx), mkts[head_sym], PREREG["GATE_TIER"],
                      "TYPICAL", hs=HS[head_sym], sym=head_sym)
        p1[b] = bt["ret"].mean() * 365
        p1_sh[b] = sharpe(bt["ret"])

    # P2 circular-shift placebo: keep every serial property of the signal, break its alignment
    p2 = np.empty(PREREG["PLACEBO_N"] // 4)
    p2_sh = np.empty(p2.size)
    Fv = head_sig.values.astype(float)
    for b in range(p2.size):
        k = int(rng.integers(60, Fv.size - 60))
        st = state_machine(np.roll(Fv, k), PREREG["Q_ENTER"], PREREG["Q_EXIT"],
                           PREREG["H_HOLD"], PREREG["MIN_HIST"])[PREREG["MIN_HIST"]:]
        bt = backtest(pd.Series(st, index=sig_idx), mkts[head_sym], PREREG["GATE_TIER"],
                      "TYPICAL", hs=HS[head_sym], sym=head_sym)
        p2[b] = bt["ret"].mean() * 365
        p2_sh[b] = sharpe(bt["ret"])

    # P3 side-flip: identical entries, LONG instead of SHORT
    bt3 = backtest(head_state, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                   side=+1, hs=HS[head_sym], sym=head_sym)

    # P4 PRICE-ONLY placebo.  The one construction-side positive bias here is the short-side
    # funding carry, which every always-short position earns regardless of signal.  P4 strips
    # funding AND costs and places the DIRECTIONAL component alone against random entry, so the
    # carry cannot flatter either side of the comparison.
    zc = dict(COST_SCENARIOS["ZERO_COST"])
    COST_SCENARIOS["_PRICEONLY"] = zc
    bt4h = backtest(head_state, mkts[head_sym], PREREG["GATE_TIER"], "ZERO_COST",
                    hs=0.0, sym=head_sym)
    head_price_ann = float((bt4h["gross"] / PREREG["GATE_TIER"]) / bt4h["days"].size * 365)
    p4 = np.empty(PREREG["PLACEBO_N"] // 2)
    for b in range(p4.size):
        st = np.zeros(sig_idx.size, int)
        for _ in range(n_tr):
            s0 = int(rng.choice(elig))
            d0 = int(rng.choice(durs)) if durs.size else 1
            st[s0:min(s0 + d0, sig_idx.size)] = 1
        bt = backtest(pd.Series(st, index=sig_idx), mkts[head_sym], PREREG["GATE_TIER"],
                      "ZERO_COST", hs=0.0, sym=head_sym)
        p4[b] = float((bt["gross"] / PREREG["GATE_TIER"]) / bt["days"].size * 365)
    pv4 = float((p4 >= head_price_ann).mean())

    pv1 = float((p1 >= head_ann).mean())
    pv2 = float((p2 >= head_ann).mean())

    # ---- WELL-DEFINED gate-8 artifact fraction.
    # "median placebo / headline" is arithmetically meaningless when the headline edge is <= 0
    # (dividing by a negative denominator flips the sign and inflates the ratio without bound;
    # an earlier revision of this script printed +2991.7% for exactly that reason).  Definition
    # used here instead:
    #   * headline net ann <= 0  -> there is NO edge for a placebo to explain.  The artifact
    #     fraction is set to 1.0 (100%) and the gate FAILS, which is the honest reading.
    #   * headline net ann  > 0  -> artifact fraction = max(0, median placebo) / headline,
    #     i.e. the share of the headline that a signal-free rule of identical shape reproduces.
    def artifact_fraction(placebo_ann: np.ndarray, head: float) -> float:
        if not np.isfinite(head) or head <= 0:
            return 1.0
        return float(max(0.0, float(np.median(placebo_ann))) / head)

    af1 = artifact_fraction(p1, head_ann)
    af2 = artifact_fraction(p2, head_ann)
    af4 = artifact_fraction(p4, head_price_ann)
    gross_pos = max(head_bt["gross"], 0.0) + max(head_bt["funding"], 0.0)
    fund_share_gross_pos = (head_bt["funding"] / gross_pos) if gross_pos > 0 else float("nan")

    log(f"    headline ann. return                     {head_ann*100:+7.2f}%   "
        f"Sharpe {head_gate['sharpe_point']:+.3f}")
    log(f"    P1 random-entry placebo   ({PREREG['PLACEBO_N']} reps)  median "
        f"{np.median(p1)*100:+7.2f}%  mean {p1.mean()*100:+7.2f}%  "
        f"p95 {np.percentile(p1,95)*100:+7.2f}%   empirical p = {pv1:.4f}")
    log(f"       -> artifact fraction = {af1*100:.1f}%")
    log(f"    P2 circular-shift placebo ({p2.size} reps)  median "
        f"{np.median(p2)*100:+7.2f}%  mean {p2.mean()*100:+7.2f}%  "
        f"p95 {np.percentile(p2,95)*100:+7.2f}%   empirical p = {pv2:.4f}")
    log(f"       -> artifact fraction = {af2*100:.1f}%")
    log(f"    P4 PRICE-ONLY placebo     ({p4.size} reps, funding AND costs stripped from BOTH "
        f"sides)")
    log(f"       headline price-only ann {head_price_ann*100:+7.3f}%   placebo median "
        f"{np.median(p4)*100:+7.3f}%  sd {p4.std()*100:5.2f}pp  "
        f"p95 {np.percentile(p4,95)*100:+7.2f}%   empirical p = {pv4:.4f}")
    log(f"       -> the real signal sits at the {100*(1-pv4):.1f}th percentile of random entry; "
        f"artifact fraction = {af4*100:.1f}%")
    log(f"    P3 side-flip (same entries, LONG):  ann {bt3['ret'].mean()*365*100:+7.2f}%  "
        f"Sharpe {sharpe(bt3['ret']):+.3f}")
    fund_share = (head_bt["funding"] / head_bt["net"]) if head_bt["net"] else float("nan")
    log(f"    P&L decomposition: price {head_bt['gross']:+,.0f} / funding "
        f"{head_bt['funding']:+,.0f} / cost {-head_bt['cost']:+,.0f} = net {head_bt['net']:+,.0f}")
    log(f"    Funding share of GROSS POSITIVE P&L: {fund_share_gross_pos*100:.1f}%  <- the "
        f"mechanical short-side carry that ANY always-short position earns regardless of signal. "
        f"The directional component contributes {head_bt['gross']/PREREG['GATE_TIER']*100:+.3f}% "
        f"of capital over the whole {bt4h['days'].size/365:.2f}-year span.")
    placebo = dict(headline_ann=head_ann, p1_median=float(np.median(p1)), p1_mean=float(p1.mean()),
                   p1_p95=float(np.percentile(p1, 95)), p1_pvalue=pv1,
                   p1_artifact_fraction=af1, p1_sharpe_median=float(np.median(p1_sh)),
                   p2_median=float(np.median(p2)), p2_mean=float(p2.mean()),
                   p2_p95=float(np.percentile(p2, 95)), p2_pvalue=pv2,
                   p2_artifact_fraction=af2, p2_sharpe_median=float(np.median(p2_sh)),
                   p4_headline_price_only_ann=head_price_ann,
                   p4_median=float(np.median(p4)), p4_pvalue=pv4, p4_artifact_fraction=af4,
                   p3_long_ann=float(bt3["ret"].mean() * 365), p3_long_sharpe=sharpe(bt3["ret"]),
                   funding_share_of_net=float(fund_share),
                   funding_share_of_gross_positive=float(fund_share_gross_pos),
                   always_short_ann=float(bt_all["ret"].mean() * 365),
                   always_short_exposure_matched=float(scaled))
    COST_SCENARIOS.pop("_PRICEONLY", None)   # never let the diagnostic leak into the capacity grid
    log("")

    # --------------------------------------------------------------- 10. capacity + scenarios
    log("[10] BRUTAL GATE 10 -- CAPACITY. HEADLINE arm across capital tiers x cost scenarios.")
    cap = {}
    for tier in PREREG["TIERS"]:
        cap[tier] = {}
        for scn in COST_SCENARIOS:
            bt = backtest(head_state, mkts[head_sym], float(tier), scn,
                          hs=HS[head_sym], sym=head_sym)
            g = gate_stats(bt["ret"], bt["trades"])
            cap[tier][scn] = dict(gate=g, ann=float(bt["ret"].mean() * 365),
                                  cost_bp_rt=float(bt["cost"] / max(1, len(bt["trades"])) /
                                                   tier * 1e4),
                                  gradeable=scn not in NON_GRADEABLE)
            tag = "" if scn not in NON_GRADEABLE else "  [NOT GATE-ELIGIBLE]"
            log("  " + fmt_gate(g, f"${tier:>11,.0f} {scn:12s}") +
                f" ann {bt['ret'].mean()*365*100:+6.2f}% rt-cost "
                f"{bt['cost']/max(1,len(bt['trades']))/tier*1e4:5.1f}bp{tag}")
    log("")

    # --------------------------------------------------------------- 11. sensitivities
    log("[11] NON-GATE SENSITIVITIES (disclosed, never a headline).")
    sens = {}
    for H in PREREG["H_SENS"]:
        st = make_state(head_sig, H=H)
        bt = backtest(st, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                      hs=HS[head_sym], sym=head_sym)
        g = gate_stats(bt["ret"], bt["trades"])
        sens[f"H={H}"] = dict(gate=g, ann=float(bt["ret"].mean() * 365))
        log("  " + fmt_gate(g, f"H={H} days"))
    bt = backtest(head_state, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                  lag_days=1, hs=HS[head_sym], sym=head_sym)
    g = gate_stats(bt["ret"], bt["trades"])
    sens["decision_lag_+1d"] = dict(gate=g, ann=float(bt["ret"].mean() * 365))
    log("  " + fmt_gate(g, "decision lag +1 extra day"))
    bt = backtest(head_state, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                  hs=HS[head_sym], drop_boundary_funding=True, sym=head_sym)
    g = gate_stats(bt["ret"], bt["trades"])
    sens["funding_boundary_excluded"] = dict(gate=g, ann=float(bt["ret"].mean() * 365))
    log("  " + fmt_gate(g, "exclude the 00:00 boundary funding"))
    pan_u = build_panel_metric(mkts["ETHUSDT"]["spot23"], tau_map, uniform_tau=1.0)
    st_u = make_state(pan_u["metric"]["RI"].dropna())
    same = int((st_u.values != head_state.reindex(st_u.index).fillna(0).values).sum())
    log(f"  uniform-tau (BUG-CLASS [G]) rebuild: {same} of {st_u.size} position-days differ "
        f"-> {'IDENTICAL as predicted' if same == 0 else 'NOT identical, investigate'}")
    sens["uniform_tau_position_days_differing"] = same
    pan_b = build_panel_metric(mkts["ETHUSDT"]["spot23"], tau_map, count_basket_as_stable=True)
    st_b = make_state(pan_b["metric"]["RI"].dropna())
    bt = backtest(st_b, mkts[head_sym], PREREG["GATE_TIER"], "TYPICAL",
                  hs=HS[head_sym], sym=head_sym)
    g = gate_stats(bt["ret"], bt["trades"])
    sens["basket_backed_counted_as_stable"] = dict(gate=g, ann=float(bt["ret"].mean() * 365))
    log("  " + fmt_gate(g, "DAI/GHO/etc counted as stables"))
    log("")

    # --------------------------------------------------------------- 12. verdict
    g4 = head_gate["clears_gate4"]
    g5 = bool(fl.get("best_year_excluded", {}).get("gate", {}).get("clears_gate4", False))
    g7 = head_gate["clears_gate7"]
    g10 = bool(cap[PREREG["GATE_TIER"]]["TYPICAL"]["gate"]["clears_gate4"] and
               cap[PREREG["GATE_TIER"]]["TYPICAL"]["gate"]["clears_gate7"])
    art = max(placebo["p1_artifact_fraction"], placebo["p2_artifact_fraction"],
              placebo["p4_artifact_fraction"])
    g8 = bool(art <= 0.15)
    clears_bar = bool(g4 and g5)
    clears_brutal = bool(clears_bar and g7 and g10 and g8)

    log("=" * 100)
    log("VERDICT")
    log(f"  gate 4  (Sharpe CI low > 0 AND trade-PF CI low > 1.0)        : "
        f"{'PASS' if g4 else 'FAIL'}")
    log(f"  gate 5  (fluke: best year excluded, still clears gate 4)     : "
        f"{'PASS' if g5 else 'FAIL'}")
    log(f"  clears_bar (gate 4 AND gate 5)                               : "
        f"{'TRUE' if clears_bar else 'FALSE'}")
    log(f"  BRUTAL 7  (Sharpe CI low > 0.5 AND trade-PF CI low > 1.5)    : "
        f"{'PASS' if g7 else 'FAIL'}")
    log(f"  BRUTAL 8  (placebo artifact fraction <= 15%)                 : "
        f"{'PASS' if g8 else 'FAIL'}  (max artifact fraction {art*100:+.1f}%)")
    log(f"  BRUTAL 9  (genuine capital-deployable market position)       : PASS "
        f"(a plain Binance USDT-M perp short sized in USD; no validator, infrastructure or "
        f"governance component)")
    log(f"  BRUTAL 10 (clears 4+7 at the $250k tier)                     : "
        f"{'PASS' if g10 else 'FAIL'}")
    log(f"  clears_brutal_bar                                            : "
        f"{'TRUE' if clears_brutal else 'FALSE'}")
    log("=" * 100)

    out = dict(
        candidate="Aggregate Deposit/Borrow Fragility Metric as a Forced-Selling Short Signal",
        angle="Predictive liquidation/bad-debt risk modelling from protocol accounting + market data",
        source="Bertomeu, Martin & Sall, 'Measuring DeFi Risk', arXiv:2609.07902v1 (2026-09-07); "
               "PDF downloaded 2026-09-10; equations 2.1-2.5 reproduced in the script header. "
               "The SHORT overlay is OUR extension, not the authors' claim.",
        run_utc=t_start.isoformat(), finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        prereg=PREREG, fee_sources=FEE_SOURCES,
        cost_scenarios={k: dict(v) for k, v in COST_SCENARIOS.items()},
        llama_definition_pin=pin, panel_grid=pan["grid"], panel_missing=pan["missing"],
        arms=results, headline_arm=HEAD, headline_gate=head_gate,
        headline_summary=results[HEAD]["bt_summary"], oos_by_year=oos,
        oos_by_year_longest_span=oos_d2, fluke=fl, degeneracy=deg, placebo=placebo,
        capacity={str(k): v for k, v in cap.items()}, sensitivities=sens,
        clears_bar=clears_bar, brutal_margin_passed=g7, capacity_250k_cleared=g10,
        placebo_artifact_fraction=art, is_capital_deployable_position=True,
        clears_brutal_bar=clears_brutal)
    RESP.write_text(json.dumps(out, indent=1, default=str))
    LOGP.write_text("\n".join(_LOG), encoding="utf-8")
    log(f"\nresults -> {RESP}\nlog     -> {LOGP}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        LOGP.write_text("\n".join(_LOG), encoding="utf-8")
        raise
