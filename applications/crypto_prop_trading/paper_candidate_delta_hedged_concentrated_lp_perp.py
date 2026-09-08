"""Delta-Hedged Concentrated Liquidity Provision via Perpetual Futures -- full-rigor test.

CANDIDATE
---------
Angle:      AMM/DEX liquidity provision (concentrated liquidity, LVR-aware) -- HEDGED variant.  Hold a Uniswap v3
            LP position and short its own token-X exposure on a Binance USDT-M perpetual, isolating swap fees +
            funding carry from the directional (inventory) risk, leaving LVR / impermanent loss + hedging costs.
Sources:    PRIMARY  Maire & Wunsch, "Market Neutral Liquidity Provision", Ledger 9 (2024) 73-88,
            DOI 10.5195/LEDGER.2024.389 -- closed-form LP delta = -x(P) (their eqs. 4-5, 7); the abstract (re-read
            2026-09-08) says the hedge "typically earns carry from futures contango".  NOTE: their full hedge portfolio
            also contains OPTIONS (for the convexity / LVR leg); this candidate tests ONLY the futures/perp delta leg,
            so LVR is deliberately left as the residual risk -- that is the question posed.
            SECONDARY ARM  Lipton, Lucic & Sepp, "Unified Approach for Hedging Impermanent Loss of Liquidity Provision",
            arXiv:2407.05146 (Digital Finance 2025), Def. 2.2 / eqs. (5)-(7): static "borrowed LP" hedge -- short x0 =
            x(P_0) once at inception, never rehedged.
            DIAGNOSTIC ONLY  Milionis, Moallemi, Roughgarden & Zhang, arXiv:2208.06046 (LVR) -- used to decompose the
            hedged residual into a theoretical LVR line and a hedge-tracking-error line; never a decision input.

HONEST PRIOR (stated up front, before any number below was produced)
--------------------------------------------------------------------
Arithmetically this is (funding carry, REJECTED in cycle 1 as a stand-alone timing strategy) + (concentrated LP,
measured NEGATIVE in cycle 5: Sharpe -1.18, PF 0.014 unhedged on this pool).  A negative result is the base case.
It is NOT determined by those priors because (a) cycle 5's failure was an UNHEDGED equity curve carrying ETH's
directional path and per-arm compounding bankruptcies; the hedge removes the directional term, and (b) funding to a
short is positive in every year of the pool span on this desktop's real data (ETH +37.5% 2021, +0.8% 2022,
+8.3% 2023, +13.0% 2024, +4.9% 2025, +1.2% 2026 YTD -- re-summed from the local CSV + verified tail on 2026-09-08).
The narrow open question: does any pre-registered range configuration have (fees - LVR) > -(funding - costs)?
Cycle 5's own diagnostic said "fees ~= IL at best before any cost" on the primary pool -- the regime where a
~3-4%/yr carry on LP capital could flip the sign.  Answering it cleanly closes the AMM/LP angle either way.

PRE-REGISTERED RULE (from the candidate spec; deviations disclosed inline)
--------------------------------------------------------------------------
POSITION: mint a Uniswap v3 position of liquidity l over [P_L, P_U]; tau-reset half-width tau in
  {800, 1600, 3200 ticks, inf (full range)}; re-mint centred on the current tick when |tick - centre| > tau.
  The range rule is NOT the object of study (cycle 5 tested range optimisation and it failed).
DELTA:  x(P) = the position's current token-X holding = the risky-token leg of lp.unit_amounts() (token1/WETH for
  the USDC/WETH pools, token0/WBTC for WBTC/USDC).  The independent closed form
  x(P) = l (1/sqrt(P) - 1/sqrt(P_U)) (clipped: 0 for P >= P_U, l(1/sqrt(P_L) - 1/sqrt(P_U)) for P <= P_L) is
  computed separately at every hedge decision and asserted equal (rel 1e-9); a finite-difference dV/dP of the
  position's USD value is asserted equal to x as well (orientation is the top bug risk, see BUG CHECKS).
HEDGE ARM 1 (Maire-Wunsch, continuous): short perp of size x(P_t); rehedge (i) when |x(P_t) - x_held| / x_held > theta,
  theta in {2%, 5%, 10%, 25%} (x_held = 0 fallback: trigger when x(P_t) > theta * x_full, x_full = the position's
  maximal token-X holding -- DISCLOSED fallback, the spec's ratio is undefined there), and separately (ii) on a fixed
  clock in {8h, 24h}.  Every arm also rehedges immediately after each burn+re-mint (the position's own delta jumps
  there; without this the "hedge" would be of a position that no longer exists).
HEDGE ARM 2 (Lipton static): short x0 = x(P_0) at each mint, never rehedged in between, closed at the next burn.
GATE ARM (named before the first run, never changed): pool USDC/WETH 0.05%, tau = 3200 (the widest CONCENTRATED
  arm -- the brief's question is about the concentrated regime), hedge = 8h clock (the funding grid; no free theta),
  TYPICAL costs.  Everything else is reported as the full surface.  DISCLOSURE: cycle 5's unhedged fee / IL lines for
  these same tau arms were visible to me before this pre-registration; the hedged / funding / perp-cost terms were not.
  If a non-gate arm passes while the gate arm fails, that is exploratory and is reported as such, not as a pass.
FILLS: a rehedge decided at time t fills at the CLOSE of the Binance perp 1h bar containing t (the next available
  price after the decision, never the trigger price); PESSIMISTIC adds one more bar.  Funding: the REAL 8h prints,
  applied to the perp quantity actually held at each settlement instant, marked at the perp bar OPEN of the settlement
  hour (the sibling funding-carry script's already-fixed convention); a short RECEIVES when the rate is positive.
P&L = LP swap fees (own liquidity diluted by L_own/(L_active+L_own), half-open in-range test, from each Swap event's
  own liquidity field) + LP position revaluation + perp mark-to-market + funding - perp fees - perp slippage
  - gas (mint/burn/collect + rebalancing swap) - pool fee/impact of the rebalancing swap.
  Capital: USD 100,000 in the pool + USD 50,000 perp margin account (max hedge notional ~= LP value at the range's
  lower bound -> <= 2x leverage on the margin; the margin's minimum and its ratio to notional are reported).
  Returns are on the TOTAL committed capital (150k); Sharpe / PF are scale-invariant to this choice.

REQUIRED DECOMPOSITION (per year, USD): fees | LVR_theory (Milionis: sigma^2/2 * P^2 |x'(P)| dt, time-weighted over
  in-range time with the day's own 1-min pool RV) | lp_dv (LP price revaluation, ex fees, ex costs) | hedge_mtm |
  residual = lp_dv + hedge_mtm (the realised convexity loss net of hedge error) | tracking = residual + LVR_theory |
  funding | gas | swapcost | perp_fee | perp_slip.  Identity net = fees + lp_dv + hedge_mtm + funding - gas -
  swapcost - perp_fee - perp_slip is asserted daily.

COSTS (all real; scenario -> which is which)
  LP side: lp.COST_SCENARIOS (measured gas units by epoch x block feeHistory x contemporaneous ETH price from the
    primary pool; pool fee + exact in-tick impact on the rebalancing swap; +1 / +2 block latency).
  Perp side (Binance USDT-M, VIP 0, re-verified 2026-09-08, see FEE_VERIFICATION):
    OPTIMISTIC   maker 0.02% x 0.9 (BNB) = 0.018%, zero slippage, fill at the containing bar's close.
    TYPICAL      taker 0.05%, slippage = Roll (1984) half-spread per symbol from problem7's cost_model.json
                 (ETHUSDT 2.34 bp, BTCUSDT 1.25 bp -- estimated on hourly data, conservative vs the live half-tick),
                 fill at the containing bar's close.                                         <-- GATE scenario
    PESSIMISTIC  taker 0.05%, 2x Roll half-spread, fill one bar later.
    ZERO_COST    diagnostic only.
  Position size: hedge notional <= ~USD 100k on ETHUSDT / BTCUSDT perps (daily volume in the tens of USD bn) --
  market impact beyond the half-spread is not modelled (disclosed; at this size it is not the binding cost).

RIGOR GATE (identical to the sibling FX project's)
  1 strictly causal (decisions use pool state at or before the decision instant; fills strictly after);
  2 full real span 2021-05-05 (v3 launch) .. 2026-09-08 with real costs, no cost-free headline;
  3 OOS by CALENDAR YEAR 2021..2026 (5.3 y span);  4 95% moving-block bootstrap (L = 30 d, B = 5000) on annualised
  Sharpe and daily PF, CONFIRMED-eligible only if Sharpe CI low > 0 AND PF CI low > 1;  5 fluke: drop the best
  calendar year, gate 4 must still hold;  6 explicit bug-class checks, see [BUG CHECKS] in the log.

CODE REUSE (explicit)
  REUSED AS A MODULE (imported, not copied): paper_candidate_concentrated_liquidity_optimal_range_lp (lp): pool
    decode/table (P = 10^(d1-d0)/sqrtp^2), unit_amounts, tick_sqrt, snap_range, swap_impact, load_fee_history,
    _gas_tables (measured gas units by epoch), COST_SCENARIOS, daily_inputs (1-min sigma^2, marks), block_bootstrap /
    gate / fluke / fmt_gate / by_year scaffolding, and lp.simulate + lp.TauReset as the RECONCILIATION oracle.
  PORTED (copied with the hedge hooks added, then reconciled to the oracle to 1e-6): the LP leg of lp.simulate
    (accrue / burn / mint / rebalance_to / settle_cash / gas_usd / exec_idx / find_exit).  Reconciliation: the
    hedge="none" arm must reproduce lp.simulate(TauReset) equity to floating precision -- asserted in the log.
  REUSED AS CONVENTION: the funding settlement timing of paper_candidate_funding_carry_delta_neutral.py (settlement
    at T lands in the bar opening at T; notional marked at that bar's OPEN; a position opened after T is not charged
    at T) and its Binance fee constants; REUSED AS DATA: problem7_statarb_perpbasis/results/cost_model.json (Roll
    half-spreads), data/uniswap_v3_lp/{gas_units_measured.json, fee_history_6h.json}, data/crypto_perpbasis/
    {ETHUSDT,BTCUSDT}_{funding,perp_1h}.csv + the *_tail_20260908.csv files fetched today from Binance's public API
    (overlap with the local files verified row-exact: 60/60 funding prints, 48/48 bars, zero difference).
  BUILT FRESH: the WBTC/USDC table builder (USD is token1 there), the hedged event engine (perp fills, pending-fill
    ordering, funding, margin), the decomposition, the delta unit tests, the bug arms.
  WBTC_USDC_030 swaps were fetched by paper_candidate_dex_cross_pool_cyclic_arbitrage.py (same verified fetcher).

Run:  python paper_candidate_delta_hedged_concentrated_lp_perp.py --table WBTC_USDC_030      (once)
      python paper_candidate_delta_hedged_concentrated_lp_perp.py --run                     -> results_delta_hedged_lp/
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import sys
import time

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_concentrated_liquidity_optimal_range_lp as lp  # noqa: E402  (REUSED, see docstring)

ROOT = lp.ROOT
DATA = lp.DATA
PERP_DIR = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_delta_hedged_lp"
RES.mkdir(exist_ok=True)
_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# --------------------------------------------------------------------------- pools
POOLS = {
    "USDC_WETH_005": dict(lp.POOLS["USDC_WETH_005"], risky="t1", perp="ETHUSDT", role="PRIMARY (gate pool)"),
    "USDC_WETH_030": dict(lp.POOLS["USDC_WETH_030"], risky="t1", perp="ETHUSDT", role="fee-tier robustness arm"),
    "WBTC_USDC_030": dict(address="0x99ac8ca7087fa4a2a1fb6357269965a2014abc35", fee_ppm=3000, spacing=60, d0=8, d1=6,
                          t0="WBTC", t1="USDC", usd="t1", risky="t0", perp="BTCUSDT", role="independent second asset"),
}
for _k, _v in POOLS.items():
    lp.POOLS.setdefault(_k, {}).update(_v)      # lp.load_table / lp.daily_inputs read lp.POOLS[key]

DAY = 86_400
CAPITAL = 100_000.0            # LP capital in the pool (pre-registered, same as cycle 5)
MARGIN_FRAC = 0.5              # perp margin account = 50% of LP capital (USD 50k), held in USDT, no interest credited
TAU_GRID = [800, 1600, 3200, None]
HEDGE_ARMS = {
    "none": dict(mode="none"),                       # unhedged LP (reconciliation oracle + beta control)
    "static": dict(mode="static"),                   # Lipton et al. borrowed-LP static hedge (arm 2)
    "clock8h": dict(mode="clock", hours=8),          # GATE hedge arm
    "clock24h": dict(mode="clock", hours=24),
    "thr2": dict(mode="thresh", theta=0.02),
    "thr5": dict(mode="thresh", theta=0.05),
    "thr10": dict(mode="thresh", theta=0.10),
    "thr25": dict(mode="thresh", theta=0.25),
}
GATE = dict(pool="USDC_WETH_005", tau="tau_3200", hedge="clock8h", scenario="TYPICAL")
BOOT_L, BOOT_B, SEED = lp.BOOT_L, lp.BOOT_B, lp.SEED

FEE_VERIFICATION = {
    "checked_utc": "2026-09-08",
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "bnb_discount_usdm": "10%",
    "source_1": "https://www.binance.com/en/support/faq/detail/360033544231 (Binance's own futures-fee FAQ) fetched "
                "2026-09-08: worked examples computed at 0.02% maker / 0.05% taker; 'a 10% discount on standard "
                "trading fees when they use BNB to pay' on USDS-M.",
    "source_2": "https://www.binance.com/en/fee/futureFee fetched 2026-09-08: the fee table is login-gated ('No records "
                "found'), same as the sibling script found on 2026-09-07 -- DISCLOSED, not a direct scrape.",
    "source_3": "web search 2026-09-08 (bitdegree / tradersunion / dappgrid 2026 summaries): USDS-M 0.02% / 0.05% "
                "VIP0, 10% BNB discount -- secondary confirmation.",
    "agreement_with_reused_cost_model": "IDENTICAL to problem7_statarb_perpbasis/results/cost_model.json "
                                        "(perp_maker 0.0002, perp_taker 0.0005, bnb_disc_perp 0.1).",
    "slippage": "Roll (1984) half-spread per symbol from cost_model.json ('hs_perp_used'): estimated on hourly "
                "perp bars -> conservative relative to the live half-tick (~0.03 bp on ETHUSDT).",
}


def _load_cost_model() -> dict:
    c = json.loads(COST_JSON.read_text())
    f = c["fees"]
    assert abs(f["perp_taker"] - 0.0005) < 1e-12 and abs(f["perp_maker"] - 0.0002) < 1e-12 and abs(f["bnb_disc_perp"] - 0.1) < 1e-12
    return dict(hs={s: float(c["per_symbol"][s]["hs_perp_used"]) for s in ("ETHUSDT", "BTCUSDT")},
                taker=float(f["perp_taker"]), maker=float(f["perp_maker"]), bnb=float(f["bnb_disc_perp"]))


COST = _load_cost_model()
PERP_COST = {
    "OPTIMISTIC":  dict(fee=COST["maker"] * (1.0 - COST["bnb"]), slip_mult=0.0, extra_bars=0),
    "TYPICAL":     dict(fee=COST["taker"], slip_mult=1.0, extra_bars=0),
    "PESSIMISTIC": dict(fee=COST["taker"], slip_mult=2.0, extra_bars=1),
    "ZERO_COST":   dict(fee=0.0, slip_mult=0.0, extra_bars=0),
}


# --------------------------------------------------------------------------- data
def build_table_usd_t1(key: str) -> None:
    """Compact engine table for a pool whose USD leg is token1 (WBTC/USDC: token0 = WBTC, token1 = USDC).
    Same columns / dtypes as lp.build_table so lp.load_table works unchanged.  usd1 = 1, usd0 = USD per token0."""
    p = POOLS[key]
    pdir = DATA / key
    src = {c: np.load(pdir / f"{c}.npy", mmap_mode="r") for c in lp.COLS}
    N = len(src["block"])
    tdir = pdir / "table"
    tdir.mkdir(exist_ok=True)
    out = {c: np.lib.format.open_memmap(tdir / f"{c}.npy", mode="w+",
                                        dtype=(np.float64 if c == "sqrtp" else np.int32 if c in ("ts", "block", "tick") else np.float32),
                                        shape=(N,)) for c in lp.TCOLS}
    fee = p["fee_ppm"] / 1e6
    scale = 10.0 ** (p["d1"] - p["d0"])
    B = 1_000_000
    for i in range(0, N, B):
        sl = slice(i, min(i + B, N))
        sp = np.asarray(src["sqrtp"][sl]); a0 = np.asarray(src["amount0"][sl]); a1 = np.asarray(src["amount1"][sl])
        px = scale / (sp * sp)                  # token0 per token1 in human units (WBTC per USDC)
        out["ts"][sl] = src["ts"][sl]; out["block"][sl] = src["block"][sl]; out["tick"][sl] = src["tick"][sl]
        out["liq"][sl] = src["liq"][sl]; out["sqrtp"][sl] = sp
        out["fee0"][sl] = np.where(a0 > 0, a0 * fee, 0.0); out["fee1"][sl] = np.where(a1 > 0, a1 * fee, 0.0)
        out["usd0"][sl] = 1.0 / px; out["usd1"][sl] = 1.0
    for c in lp.TCOLS:
        out[c].flush()
    meta = dict(n=int(N), built_utc=dt.datetime.now(dt.timezone.utc).isoformat(), first_ts=int(src["ts"][0]), last_ts=int(src["ts"][N - 1]),
                first_block=int(src["block"][0]), last_block=int(src["block"][N - 1]), chunk_prefix=False, usd_leg="t1", built_by=pathlib.Path(__file__).name)
    (tdir / "meta.json").write_text(json.dumps(meta, indent=1))
    log(f"[table {key}] {N:,} swaps {dt.datetime.fromtimestamp(meta['first_ts'], dt.timezone.utc):%Y-%m-%d} .. {dt.datetime.fromtimestamp(meta['last_ts'], dt.timezone.utc):%Y-%m-%d}  (USD = token1)")


def load_perp(sym: str) -> dict:
    """Binance USDT-M perp 1h bars + real 8h funding prints: local CSV + the verified tail fetched 2026-09-08."""
    p = pd.concat([pd.read_csv(PERP_DIR / f"{sym}_perp_1h.csv"), pd.read_csv(PERP_DIR / f"{sym}_perp_1h_tail_20260908.csv")],
                  ignore_index=True).drop_duplicates("open_time_ms").sort_values("open_time_ms")
    f = pd.concat([pd.read_csv(PERP_DIR / f"{sym}_funding.csv"), pd.read_csv(PERP_DIR / f"{sym}_funding_tail_20260908.csv")],
                  ignore_index=True).drop_duplicates("funding_time_ms").sort_values("funding_time_ms")
    bar_t = (p["open_time_ms"].values // 1000).astype(np.int64)
    if not np.all(np.diff(bar_t) == 3600):
        raise RuntimeError(f"{sym}: perp 1h grid has gaps")
    f_t = (f["funding_time_ms"].values // 1000).astype(np.int64)          # settlement instant (the +ms jitter dropped)
    if not np.all(np.abs(np.diff(f_t) - 8 * 3600) <= 1):
        raise RuntimeError(f"{sym}: funding grid irregular")
    return dict(sym=sym, bar_t=bar_t, open=p["open"].values.astype(float), close=p["close"].values.astype(float),
                f_t=f_t, f_r=f["funding_rate"].values.astype(float), n_bars=int(len(bar_t)), n_fund=int(len(f_t)))


# --------------------------------------------------------------------------- delta helpers (three independent routes)
def x_from_amounts(L: float, tl: int, th: int, s: float, d0: int, d1: int, risky_t1: bool) -> float:
    """Route A (the spec's rule): the risky-token leg of lp.unit_amounts, human units."""
    a0, a1 = lp.unit_amounts(tl, th, s)
    return L * (a1 / 10 ** d1 if risky_t1 else a0 / 10 ** d0)


def x_closed_form(L: float, tl: int, th: int, s: float, d0: int, d1: int, risky_t1: bool) -> float:
    """Route B (Maire-Wunsch eqs. 4-5): x(P) = l (1/sqrt(P) - 1/sqrt(P_U)), P = USD per risky token, clipped to the
    range.  Written from the paper's formula, not from unit_amounts."""
    Lh = L / 10.0 ** ((d0 + d1) / 2.0)
    if risky_t1:                       # risky = token1: P = 10^(d1-d0)/s^2, P_U <-> tl (lowest s), P_L <-> th
        c = 10.0 ** ((d1 - d0) / 2.0)
        sqP, sqPU, sqPL = c / s, c / lp.tick_sqrt(tl), c / lp.tick_sqrt(th)
    else:                              # risky = token0: P = s^2 * 10^(d0-d1), P_L <-> tl, P_U <-> th
        c = 10.0 ** ((d0 - d1) / 2.0)
        sqP, sqPL, sqPU = s * c, lp.tick_sqrt(tl) * c, lp.tick_sqrt(th) * c
    sqP = min(max(sqP, sqPL), sqPU)
    return Lh * (1.0 / sqP - 1.0 / sqPU)


def x_finite_difference(L: float, tl: int, th: int, s: float, d0: int, d1: int, risky_t1: bool, h: float = 1e-5) -> float:
    """Route C: numerical dV/dP of the position's USD value w.r.t. the risky token's USD price (the LP delta)."""
    def V(ss):
        a0, a1 = lp.unit_amounts(tl, th, ss)
        U0, U1 = (1.0, 10.0 ** (d1 - d0) / (ss * ss)) if risky_t1 else (ss * ss * 10.0 ** (d0 - d1), 1.0)
        return L * (a0 / 10 ** d0 * U0 + a1 / 10 ** d1 * U1)
    def P(ss):
        return 10.0 ** (d1 - d0) / (ss * ss) if risky_t1 else ss * ss * 10.0 ** (d0 - d1)
    sp_, sm_ = s * (1 + h), s * (1 - h)
    return (V(sp_) - V(sm_)) / (P(sp_) - P(sm_))


def risky_sqrtP(s, d0: int, d1: int, risky_t1: bool):
    return 10.0 ** ((d1 - d0) / 2.0) / s if risky_t1 else s * 10.0 ** ((d0 - d1) / 2.0)


def perp_mtm(q: float, F_prev: float, F: float) -> float:
    """Mark-to-market of a signed perp quantity q (short = negative) from F_prev to F: a short loses when F rises."""
    return q * (F - F_prev)


def funding_cash(q: float, rate: float, mark: float) -> float:
    """Funding cash flow at a settlement for signed quantity q: longs pay shorts when rate > 0."""
    return -q * rate * mark


# --------------------------------------------------------------------------- engine
def simulate_hedged(T: dict, D: dict, perp: dict, tau, hcfg: dict, sc_name: str, capital: float, gasinfo: dict, fees: dict,
                    opts: dict | None = None) -> dict:
    """Event-driven, swap-level simulation of one (tau, hedge, cost-scenario) arm.  The LP leg is a port of lp.simulate
    (reconciled to it); the hedge leg is new.  Returns daily marks + the full attribution."""
    opts = opts or {}
    sc = lp.COST_SCENARIOS[sc_name]; pc = PERP_COST[sc_name]
    p = T["pool"]; d0, d1 = p["d0"], p["d1"]; fee_tier = p["fee_ppm"] / 1e6; spacing = p["spacing"]
    risky_t1 = p["risky"] == "t1"
    mode = hcfg["mode"]
    ts = T["ts"]; blk = T["block"]; tick = T["tick"]; liq = T["liq"]; f0 = T["fee0"]; f1 = T["fee1"]; sq = T["sqrtp"]; u0 = T["usd0"]; u1 = T["usd1"]
    N = len(ts)
    days = D["days"]; mark = D["mark"]; valid = D["valid"]; ndays = len(days)
    bar_t = perp["bar_t"]; b_open = perp["open"]; b_close = perp["close"]; f_t = perp["f_t"]; f_r = perp["f_r"]
    hs = COST["hs"][p["perp"]] * pc["slip_mult"]
    fill_at_trigger = opts.get("fill_at_trigger_price", False)   # WRONG variant (bug-class: fill must be the NEXT price)
    funding_offbyone = opts.get("funding_offbyone", False)       # WRONG variant (bug-class: settlement off-by-one)
    delta_check = opts.get("delta_check", True)
    lat = sc["latency"]
    BANKRUPT_FRAC, SWAP_SKIP_FRAC = 0.005, 0.005
    Lh_scale = 10.0 ** ((d0 + d1) / 2.0)
    if p["usd"] == "t0" and p["t1"] == "WETH":
        eth_usd_at = lambda j: float(u1[j])                                   # gas paid in ETH at the pool's own ETH price
    else:
        eth_usd_at = lambda j: fees["eth_price_lookup"](int(blk[j]))          # WBTC/USDC: primary pool's ETH price at that block

    # ---- gas (ported from lp.simulate)
    def gas_price_gwei(t):
        k = int(np.searchsorted(gasinfo["ts"], t, side="right") - 1); k = max(k, 0)
        base = gasinfo["base"][k]
        if sc["prio"] is None:
            return base if base > 0 else gasinfo["r25"][k]
        return base + gasinfo[f"r{sc['prio']}"][k]

    def gas_usd(t, legs, j):
        if sc["gas_pct"] is None:
            return 0.0
        ep = fees["epoch_for"](t)
        units = sum(fees["gas_units"][ep][leg][sc["gas_pct"]] for leg in legs)
        return units * gas_price_gwei(t) * 1e-9 * eth_usd_at(j)

    # ---- state
    st = dict(h0=0.0, h1=0.0, fee0=0.0, fee1=0.0, cash=0.0, pos=None, il_real=0.0, bankrupt_day=None)
    hz = dict(q=0.0, F_last=float("nan"), x_ref=0.0, pend=None, pend_until=-1, M=MARGIN_FRAC * capital, n_fills=0, n_dec=0, turnover=0.0)
    acc = dict(fees=0.0, gas=0.0, swapcost=0.0, n_rebal=0, n_exit=0, funding=0.0, perp_fee=0.0, perp_slip=0.0, hedge=0.0, lvr=0.0,
               inrange_t=0.0, delta_maxrel_B=0.0, delta_maxrel_C=0.0, n_delta_checks=0, fill_order_viol=0)
    fills = []
    eq = np.full(ndays, np.nan); lp_eq = np.full(ndays, np.nan)
    C = {k: np.zeros(ndays) for k in ("fees", "gas", "swapcost", "il", "funding", "perp_fee", "perp_slip", "hedge", "lvr", "inrange")}
    n_rebal = np.zeros(ndays, int); n_fills_d = np.zeros(ndays, int); q_d = np.zeros(ndays); F_d = np.full(ndays, np.nan); M_d = np.full(ndays, np.nan)
    inpos = np.zeros(ndays, bool)
    sig2_now = [0.0]

    # ---- LP leg (ported from lp.simulate; hedge hooks added)
    def holdings_value(j):
        v = st["h0"] * float(u0[j]) + st["h1"] * float(u1[j]) + st["fee0"] * float(u0[j]) + st["fee1"] * float(u1[j]) + st["cash"]
        if st["pos"] is not None:
            a0, a1 = lp.unit_amounts(st["pos"]["tl"], st["pos"]["th"], float(sq[j]))
            L = st["pos"]["L"]
            v += L * a0 / 10 ** d0 * float(u0[j]) + L * a1 / 10 ** d1 * float(u1[j])
        return v

    def il_open(j):
        if st["pos"] is None:
            return 0.0
        P = st["pos"]; a0, a1 = lp.unit_amounts(P["tl"], P["th"], float(sq[j]))
        vpos = P["L"] * a0 / 10 ** d0 * float(u0[j]) + P["L"] * a1 / 10 ** d1 * float(u1[j])
        return vpos - (P["b0"] * float(u0[j]) + P["b1"] * float(u1[j]))

    def accrue(i, k):
        """Fees earned by the open position on swaps i..k inclusive (token units) + the LVR_theory diagnostic."""
        if st["pos"] is None or k < i:
            return
        P = st["pos"]; sl = slice(i, k + 1)
        tk = tick[sl]
        m = (tk >= P["tl"]) & (tk < P["th"])
        L = P["L"]
        if m.any():
            # Milionis LVR rate = sigma^2/2 * P^2 |x'(P)| = sigma^2 * L_h * sqrt(P) / 4 per unit time while in range,
            # time-weighted by the interval each post-swap state persists (diagnostic only; the day's own RV)
            tt = ts[sl].astype(np.float64)
            tnext = float(ts[k + 1]) if k + 1 < N else tt[-1]
            dtj = np.diff(np.r_[tt, tnext])
            sqP = risky_sqrtP(np.asarray(sq[sl], dtype=np.float64), d0, d1, risky_t1)
            w = float(np.dot(m.astype(np.float64) * dtj, sqP))
            acc["lvr"] += sig2_now[0] * (L / Lh_scale) * w / 4.0 / DAY
            acc["inrange_t"] += float((m * dtj).sum())
            den = liq[sl].astype(np.float64) + L
            sh = np.where(m, L / den, 0.0)
            e0 = float(np.dot(f0[sl].astype(np.float64), sh)); e1 = float(np.dot(f1[sl].astype(np.float64), sh))
            st["fee0"] += e0; st["fee1"] += e1
            acc["fees"] += e0 * float(u0[k]) + e1 * float(u1[k])

    def burn(j):
        if st["pos"] is None:
            return
        P = st["pos"]; a0, a1 = lp.unit_amounts(P["tl"], P["th"], float(sq[j]))
        st["h0"] += P["L"] * a0 / 10 ** d0; st["h1"] += P["L"] * a1 / 10 ** d1
        st["il_real"] += il_open(j)
        st["h0"] += st["fee0"]; st["h1"] += st["fee1"]; st["fee0"] = st["fee1"] = 0.0
        st["pos"] = None

    def settle_cash(j):
        if st["cash"] >= 0:
            return
        U0, U1 = float(u0[j]), float(u1[j]); owed = -st["cash"]
        if st["h1"] * U1 >= owed:
            st["h1"] -= owed / U1
        elif st["h0"] * U0 >= owed:
            st["h0"] -= owed / U0
        else:
            V = st["h0"] * U0 + st["h1"] * U1
            f = max(0.0, 1.0 - owed / V) if V > 0 else 0.0
            st["h0"] *= f; st["h1"] *= f
        st["cash"] = 0.0

    def rebalance_to(j, w0, t):
        settle_cash(j)
        U0, U1 = float(u0[j]), float(u1[j]); V = st["h0"] * U0 + st["h1"] * U1
        if V <= 0:
            return False
        x = st["h0"] * U0 - w0 * V; X = abs(x)
        if X / V < SWAP_SKIP_FRAC:
            return False
        imp = lp.swap_impact(X, x > 0, float(sq[j]), float(liq[j]), U0, U1, d0, d1)
        cost = X * (fee_tier * sc["fee_mult"] + imp * sc["imp_mult"])
        g = gas_usd(t, ["pool_swap_tx"], j)
        acc["swapcost"] += cost; acc["gas"] += g
        V2 = max(V - cost - g, 0.0)
        st["h0"] = w0 * V2 / U0; st["h1"] = (1.0 - w0) * V2 / U1
        return True

    def check_bankrupt(j, d):
        if st["bankrupt_day"] is not None:
            return True
        if holdings_value(j) < BANKRUPT_FRAC * capital:
            st["pos"] = None; st["h0"] = st["h1"] = st["fee0"] = st["fee1"] = 0.0; st["cash"] = 0.0
            st["bankrupt_day"] = int(d)
            return True
        return False

    def mint(j, tl, th, t, legs_gas):
        U0, U1 = float(u0[j]), float(u1[j]); s = float(sq[j])
        a0u, a1u = lp.unit_amounts(tl, th, s)
        a0h, a1h = a0u / 10 ** d0, a1u / 10 ** d1
        v_unit = a0h * U0 + a1h * U1
        g = gas_usd(t, legs_gas, j)
        acc["gas"] += g; st["cash"] -= g
        settle_cash(j)
        rebalance_to(j, a0h * U0 / v_unit, t)
        V = st["h0"] * U0 + st["h1"] * U1
        if V <= 0:
            st["pos"] = None; return
        L = min(st["h0"] / a0h if a0h > 0 else float("inf"), st["h1"] / a1h if a1h > 0 else float("inf"))
        if not np.isfinite(L) or L <= 0:
            st["pos"] = None; return
        st["pos"] = dict(L=L, tl=tl, th=th, c=int(tick[j]), b0=L * a0h, b1=L * a1h, mint_idx=j)
        st["h0"] -= L * a0h; st["h1"] -= L * a1h
        acc["n_rebal"] += 1

    def exec_idx(j):
        b = int(blk[j])
        target = np.int32(b + lat - 1) if lat < 2 else np.int32(b + lat)
        k = int(np.searchsorted(blk, target, side="right") - 1)
        return max(k, j)

    def new_range(j):
        if tau is None:
            return lp.snap_range(int(tick[j]), 1e9, 1e9, spacing)
        return lp.snap_range(int(tick[j]), tau, tau, spacing)

    def find_exit(i, end):
        if st["pos"] is None or i > end or tau is None:
            return None
        W = 50_000; x = i; c = st["pos"]["c"]
        while x <= end:
            y = min(x + W - 1, end)
            hit = np.abs(tick[x:y + 1] - c) > tau
            if hit.any():
                return x + int(np.argmax(hit))
            x = y + 1
        return None

    # ---- hedge leg
    def x_now(j):
        if st["pos"] is None:
            return 0.0
        P = st["pos"]; s = float(sq[j])
        x = x_from_amounts(P["L"], P["tl"], P["th"], s, d0, d1, risky_t1)
        if delta_check:
            xb = x_closed_form(P["L"], P["tl"], P["th"], s, d0, d1, risky_t1)
            ref = max(abs(x), abs(xb), 1e-12)
            acc["delta_maxrel_B"] = max(acc["delta_maxrel_B"], abs(x - xb) / ref)
            sl_, sh_ = lp.tick_sqrt(P["tl"]), lp.tick_sqrt(P["th"])
            if sl_ * 1.001 < s < sh_ / 1.001:          # finite difference only strictly inside the range (kinks at the bounds)
                xc = x_finite_difference(P["L"], P["tl"], P["th"], s, d0, d1, risky_t1)
                acc["delta_maxrel_C"] = max(acc["delta_maxrel_C"], abs(x - xc) / max(abs(x), 1e-12))
            acc["n_delta_checks"] += 1
        return x

    def x_full():
        P = st["pos"]
        return x_from_amounts(P["L"], P["tl"], P["th"], lp.tick_sqrt(P["th"]) if risky_t1 else lp.tick_sqrt(P["tl"]), d0, d1, risky_t1)

    def bar_idx(t):
        return int(np.searchsorted(bar_t, t, side="right") - 1)

    def mtm(F):
        # signed perp quantity q (short = negative): MTM = q * dF.  (The first dev run had -q * dF here -- a LONG's
        # sign -- and the pre-registered decomposition caught it: the "tracking" line came out at +74k against a
        # theoretical LVR of -63k, and the "short" showed +28k over a window in which ETH rose.  Kept as a unit test.)
        if not math.isnan(hz["F_last"]):
            dv = perp_mtm(hz["q"], hz["F_last"], F)
            hz["M"] += dv; acc["hedge"] += dv
        hz["F_last"] = F

    def apply_pending(t_now):
        """Execute a pending fill whose fill time precedes t_now (events are processed in time order)."""
        pe = hz["pend"]
        if pe is not None and pe["t_fill"] < t_now:
            F = pe["F"]; mtm(F)
            dq = pe["q_new"] - hz["q"]; notional = abs(dq) * F
            fee = pc["fee"] * notional; slip = hs * notional
            hz["M"] -= fee + slip; acc["perp_fee"] += fee; acc["perp_slip"] += slip
            hz["q"] = pe["q_new"]; hz["n_fills"] += 1; hz["turnover"] += notional
            fills.append((pe["t_dec"], pe["t_fill"], dq, F))
            hz["pend"] = None

    def pool_price(j):
        return float(u1[j]) if risky_t1 else float(u0[j])

    def decide_hedge(t_dec, x_target, j_pool):
        """Decision at t_dec (using only state at t_dec); fill at the close of the perp bar containing t_dec (+extra)."""
        b = bar_idx(t_dec) + pc["extra_bars"]
        if b >= len(bar_t):
            return
        if fill_at_trigger:
            t_fill, F = int(t_dec), pool_price(j_pool)         # WRONG variant: the trigger's own pool price, no latency
        else:
            t_fill, F = int(bar_t[b]) + 3599, float(b_close[b])
        if t_fill < t_dec:
            acc["fill_order_viol"] += 1
        apply_pending(t_dec)
        hz["pend"] = dict(t_fill=t_fill, F=F, q_new=-x_target, t_dec=int(t_dec))
        hz["x_ref"] = x_target; hz["n_dec"] += 1; hz["pend_until"] = t_fill

    def find_hedge_trigger(i, end):
        if mode != "thresh" or st["pos"] is None or i > end:
            return None
        i0 = max(i, int(np.searchsorted(ts, np.int32(hz["pend_until"]), side="right")))   # first swap after the pending fill
        if i0 > end:
            return None
        P = st["pos"]; theta = hcfg["theta"]; xref = hz["x_ref"]; xf = x_full()
        W = 50_000; x = i0
        while x <= end:
            y = min(x + W - 1, end)
            a0, a1 = lp.unit_amounts(P["tl"], P["th"], np.asarray(sq[x:y + 1], dtype=np.float64))
            xs = P["L"] * (a1 / 10 ** d1 if risky_t1 else a0 / 10 ** d0)
            hit = (np.abs(xs - xref) / xref > theta) if xref > 0 else (xs > theta * xf)
            if hit.any():
                return x + int(np.argmax(hit))
            x = y + 1
        return None

    def funding_event(kf):
        T_ = int(f_t[kf]); apply_pending(T_)
        if hz["q"] == 0.0:
            return
        rate = float(f_r[kf + 1]) if (funding_offbyone and kf + 1 < len(f_r)) else float(f_r[kf])
        b = bar_idx(T_)
        if bar_t[b] != T_:
            raise RuntimeError("funding settlement not on the hourly grid")
        cash = funding_cash(hz["q"], rate, float(b_open[b]))      # short (q < 0) RECEIVES when rate > 0
        hz["M"] += cash; acc["funding"] += cash

    def clock_event(T_):
        apply_pending(T_)
        j = int(np.searchsorted(ts, np.int32(T_), side="left") - 1)      # last swap strictly before T_
        j = max(j, 0)
        decide_hedge(T_, x_now(j), j)

    def hedge_after_mint(k):
        if mode == "none" or st["pos"] is None:
            if mode != "none" and st["pos"] is None and hz["q"] != 0.0:
                decide_hedge(int(ts[k]), 0.0, k)
            return
        decide_hedge(int(ts[k]), x_now(k), k)

    # ---- start
    d_start = int(np.argmax(valid))
    if not valid[d_start]:
        raise RuntimeError("no valid decision day")
    j0 = int(mark[d_start])
    if p["usd"] == "t0":
        st["h0"] = capital / float(u0[j0])
    else:
        st["h1"] = capital / float(u1[j0])
    k = exec_idx(j0)
    rng = new_range(k)
    mint(k, rng[0], rng[1], int(ts[k]), ["mint_new_position"])
    t_mint0 = int(ts[k])
    hedge_after_mint(k)
    lp_eq[d_start] = holdings_value(j0); eq[d_start] = lp_eq[d_start] + hz["M"]
    base = dict(acc); last_il = 0.0
    i = k + 1
    kf = int(np.searchsorted(f_t, t_mint0, side="right"))                  # first settlement strictly after the initial mint
    hours = hcfg.get("hours", 0)
    for d in range(d_start, ndays - 1):
        day_end = int(mark[d + 1]); t_day = int(days[d]); t_next = int(days[d + 1])
        sig2_now[0] = float(D["sigma2"][d + 1]) if d + 1 < ndays else 0.0
        # timed events of this day: funding settlements (0) then clock decisions (1) at equal instants
        ev = []
        while kf < len(f_t) and f_t[kf] < t_next:
            if f_t[kf] > t_mint0:
                ev.append((int(f_t[kf]), 0, kf))
            kf += 1
        if mode == "clock":
            for h in range(0, 24, hours):
                tt = t_day + h * 3600
                if t_mint0 < tt < t_next:
                    ev.append((tt, 1, -1))
        ev.sort(); e_ptr = 0
        while True:
            if st["bankrupt_day"] is not None:
                # LP leg dead: only timed events remain (funding on any residual hedge); flatten the hedge once
                if hz["q"] != 0.0 and hz["pend"] is None:
                    decide_hedge(int(ts[min(i, day_end)]), 0.0, min(i, day_end))
                while e_ptr < len(ev):
                    t_ev, kind, idx = ev[e_ptr]; e_ptr += 1
                    if kind == 0:
                        funding_event(idx)
                i = day_end + 1
                break
            jx = find_exit(i, day_end)
            jh = find_hedge_trigger(i, day_end)
            t_ev = ev[e_ptr][0] if e_ptr < len(ev) else float("inf")
            tx = int(ts[jx]) if jx is not None else float("inf")
            th_ = int(ts[jh]) if jh is not None else float("inf")
            if t_ev == float("inf") and jx is None and jh is None:
                break
            if t_ev < min(tx, th_):
                _, kind, idx = ev[e_ptr]; e_ptr += 1
                if kind == 0:
                    funding_event(idx)
                else:
                    clock_event(t_ev)
                continue
            if tx <= th_:
                kx = min(exec_idx(jx), day_end)
                accrue(i, kx); acc["n_exit"] += 1
                burn(kx)
                if check_bankrupt(kx, d):
                    i = day_end + 1
                    continue
                rng = new_range(kx)
                mint(kx, rng[0], rng[1], int(ts[kx]), ["burn_collect", "mint_new_position"])
                apply_pending(int(ts[kx]))
                hedge_after_mint(kx)
                i = kx + 1
            else:
                decide_hedge(int(ts[jh]), x_now(jh), jh)
        if st["bankrupt_day"] is None:
            accrue(i, day_end)
        i = day_end + 1
        # ---- daily mark at t_next: LP at the last swap before midnight, hedge at the 23:00 bar's close
        apply_pending(t_next)
        b = bar_idx(t_next - 1)
        Fm = float(b_close[b]); mtm(Fm)
        lp_eq[d + 1] = holdings_value(day_end); eq[d + 1] = lp_eq[d + 1] + hz["M"]
        il_now = st["il_real"] + il_open(day_end)
        for kk in ("fees", "gas", "swapcost", "funding", "perp_fee", "perp_slip", "hedge", "lvr"):
            C[kk][d + 1] = acc[kk] - base[kk]
        C["il"][d + 1] = il_now - last_il; last_il = il_now
        C["inrange"][d + 1] = (acc["inrange_t"] - base["inrange_t"]) / DAY
        n_rebal[d + 1] = acc["n_rebal"] - base["n_rebal"]; n_fills_d[d + 1] = hz["n_fills"] - base.get("_nf", 0)
        q_d[d + 1] = hz["q"]; F_d[d + 1] = Fm; M_d[d + 1] = hz["M"]; inpos[d + 1] = st["pos"] is not None
        base = dict(acc); base["_nf"] = hz["n_fills"]
        if d + 1 < ndays - 1 and valid[d + 1] and st["bankrupt_day"] is None:
            check_bankrupt(exec_idx(day_end), d + 1)
    # ---- assemble
    idx = np.where(~np.isnan(eq))[0]
    dd = days[idx]; e = eq[idx]
    pnl = np.diff(e); ret = np.where(e[:-1] > 0, pnl / np.where(e[:-1] > 0, e[:-1], 1.0), 0.0)
    lines = {k: C[k][idx][1:] for k in C}
    lpe = lp_eq[idx]
    lines["lp_dv"] = np.diff(lpe) - lines["fees"] + lines["gas"] + lines["swapcost"]
    recon = pnl - (lines["fees"] + lines["lp_dv"] + lines["hedge"] + lines["funding"] - lines["gas"] - lines["swapcost"] - lines["perp_fee"] - lines["perp_slip"])
    Fd = F_d[idx]; qd = q_d[idx]; Md = M_d[idx]
    notional = np.abs(qd[1:]) * Fd[1:]
    with np.errstate(divide="ignore", invalid="ignore"):
        m_over_n = np.where(notional > 0, Md[1:] / np.where(notional > 0, notional, 1.0), np.inf)
    out = dict(tau=("tau_inf_fullrange" if tau is None else f"tau_{tau}"), hedge_arm=hcfg.get("name", mode), scenario=sc_name, capital=capital,
               total_capital=capital * (1 + MARGIN_FRAC), days=dd[1:], equity=e[1:], pnl=pnl, ret=ret, lp_equity=lpe[1:], margin=Md[1:],
               q=qd[1:], F=Fd[1:], notional=notional, inpos=inpos[idx][1:], n_rebal=n_rebal[idx][1:], n_fills=n_fills_d[idx][1:],
               final_equity=float(e[-1]), start_equity=float(e[0]), bankrupt_day=st["bankrupt_day"],
               n_rebal_total=int(acc["n_rebal"]), n_exit_total=int(acc["n_exit"]), n_fills_total=int(hz["n_fills"]), n_dec_total=int(hz["n_dec"]),
               turnover_usd=float(hz["turnover"]), fees_total=float(acc["fees"]), gas_total=float(acc["gas"]), swapcost_total=float(acc["swapcost"]),
               il_total=float(st["il_real"] + il_open(int(mark[idx[-1]]))), funding_total=float(acc["funding"]), perp_fee_total=float(acc["perp_fee"]),
               perp_slip_total=float(acc["perp_slip"]), hedge_total=float(acc["hedge"]), lvr_total=float(acc["lvr"]),
               recon_max_abs=float(np.abs(recon).max()) if recon.size else 0.0, delta_maxrel_B=float(acc["delta_maxrel_B"]),
               delta_maxrel_C=float(acc["delta_maxrel_C"]), n_delta_checks=int(acc["n_delta_checks"]), fill_order_viol=int(acc["fill_order_viol"]),
               margin_min=float(np.nanmin(Md[1:])) if Md[1:].size else float("nan"), margin_over_notional_min=float(np.min(m_over_n)) if m_over_n.size else float("inf"),
               days_margin_below_1pct=int((m_over_n < 0.01).sum()), fills_sample=fills[:5] + fills[-3:], **lines)
    return out


# --------------------------------------------------------------------------- statistics / formatting (lp's harness reused)
def by_year(res: dict) -> dict:
    out = {}
    years = np.array([lp.yr_of(t) for t in res["days"]])
    for y in sorted(set(years.tolist())):
        m = years == y
        r = res["ret"][m]; x = res["pnl"][m]
        row = dict(n_days=int(m.sum()), net=float(x.sum()), ret_pct=float(np.prod(1 + r) - 1) * 100, sharpe=lp.sharpe(r), pf=lp.pf(x))
        for k in ("fees", "lvr", "lp_dv", "hedge", "funding", "gas", "swapcost", "perp_fee", "perp_slip", "il"):
            row[k] = float(res[k][m].sum())
        row["residual"] = row["lp_dv"] + row["hedge"]; row["tracking"] = row["residual"] + row["lvr"]
        row["n_rebal"] = int(res["n_rebal"][m].sum()); row["n_fills"] = int(res["n_fills"][m].sum())
        row["inrange_frac"] = float(res["inrange"][m].mean()); row["notional_mean"] = float(res["notional"][m].mean())
        out[y] = row
    return out


def fmt_years(by: dict) -> str:
    hdr = (f"    {'year':4s} {'n':>3s} {'net':>9s} {'ret%':>7s} {'Sharpe':>6s} {'PF':>5s} | {'fees':>8s} {'-LVRthy':>8s} {'lp_dv':>9s} {'hedge':>9s} "
           f"{'resid':>8s} {'track':>8s} {'funding':>8s} {'gas':>6s} {'swap':>6s} {'pfee':>6s} {'pslip':>5s} | {'rebal':>5s} {'fills':>5s} {'inrng':>5s} {'notl':>7s}")
    lines = [hdr]
    for y, v in by.items():
        lines.append(f"    {y:4d} {v['n_days']:3d} {v['net']:>+9,.0f} {v['ret_pct']:>+7.1f} {v['sharpe']:>+6.2f} {v['pf']:>5.2f} | {v['fees']:>8,.0f} {-v['lvr']:>8,.0f} "
                     f"{v['lp_dv']:>+9,.0f} {v['hedge']:>+9,.0f} {v['residual']:>+8,.0f} {v['tracking']:>+8,.0f} {v['funding']:>+8,.0f} {v['gas']:>6,.0f} {v['swapcost']:>6,.0f} "
                     f"{v['perp_fee']:>6,.0f} {v['perp_slip']:>5,.0f} | {v['n_rebal']:>5d} {v['n_fills']:>5d} {v['inrange_frac']:>5.2f} {v['notional_mean']:>7,.0f}")
    return "\n".join(lines)


def fluke(res: dict, L: int = BOOT_L) -> dict:
    """Best calendar year (by net P&L) excluded; gate 4 re-run on the rest (mirror of lp.fluke on this result layout)."""
    by = by_year(res)
    best = max(by, key=lambda y: by[y]["net"])
    years = np.array([lp.yr_of(t) for t in res["days"]])
    m = years != best
    if m.sum() < 30:
        return dict(sharpe_point=float("nan"), sharpe_lo=float("nan"), sharpe_hi=float("nan"), pf_point=float("nan"), pf_lo=float("nan"), pf_hi=float("nan"),
                    n=int(m.sum()), L=L, B=BOOT_B, gate_sharpe=False, gate_pf=False, clears=False, excluded_year=int(best), note="fewer than 30 days remain")
    g = lp.gate(res["ret"][m], res["pnl"][m], L=L)
    g["excluded_year"] = int(best)
    return g


def beta_vs_asset(res: dict) -> dict:
    """Daily strategy return regressed on the perp's own close-to-close log return (hedge effectiveness check)."""
    F = res["F"]; r = res["ret"]
    ok = ~np.isnan(F)
    F = F[ok]; r = r[ok]
    if F.size < 30:
        return dict(n=int(F.size))
    ra = np.diff(np.log(F)); rs = r[1:]
    v = np.var(ra)
    return dict(n=int(rs.size), beta=float(np.cov(rs, ra)[0, 1] / v) if v > 0 else float("nan"), corr=float(np.corrcoef(rs, ra)[0, 1]),
                ann_vol_pct=float(np.std(rs, ddof=1) * math.sqrt(365) * 100))


def arm_line(r: dict, g: dict | None = None) -> str:
    s = (f"{r['tau']:17s} {r['hedge_arm']:8s} {r['scenario']:11s} final {r['final_equity']:>10,.0f} | fees {r['fees_total']:>8,.0f} lvr {-r['lvr_total']:>8,.0f} "
         f"lp_dv {r['lp_dv'].sum():>+9,.0f} hedge {r['hedge_total']:>+9,.0f} fund {r['funding_total']:>+8,.0f} gas {r['gas_total']:>6,.0f} swap {r['swapcost_total']:>6,.0f} "
         f"pfee {r['perp_fee_total']:>6,.0f} pslip {r['perp_slip_total']:>5,.0f} | rebal {r['n_rebal_total']:>4d} fills {r['n_fills_total']:>5d} turn {r['turnover_usd'] / 1e6:>6.1f}M")
    if g is not None:
        s += f" | Sharpe {g['sharpe_point']:+5.2f} [{g['sharpe_lo']:+5.2f},{g['sharpe_hi']:+5.2f}] PF {g['pf_point']:5.3f} [{g['pf_lo']:5.3f},{g['pf_hi']:5.3f}] {'PASS' if g['clears'] else 'FAIL'}"
    if r.get("bankrupt_day") is not None:
        s += " BANKRUPT-LP"
    return s


# --------------------------------------------------------------------------- bug harness (data-independent unit tests)
def bug_harness() -> dict:
    out = {}
    # (1) funding sign: a short receives when the rate is positive, a long pays
    q_short, q_long, rate, markp = -1.0, 1.0, 1e-4, 2000.0
    out["funding_short_receives"] = -q_short * rate * markp
    out["funding_long_pays"] = -q_long * rate * markp
    out["funding_sign_ok"] = bool(out["funding_short_receives"] > 0 > out["funding_long_pays"])
    assert abs(funding_cash(q_short, rate, markp) - out["funding_short_receives"]) < 1e-12
    # (1b) perp MTM sign: a short of 1 coin loses 100 when the price rises 2000 -> 2100; a long gains 100
    out["mtm_short_on_rise"] = perp_mtm(-1.0, 2000.0, 2100.0); out["mtm_long_on_rise"] = perp_mtm(1.0, 2000.0, 2100.0)
    out["mtm_sign_ok"] = bool(out["mtm_short_on_rise"] == -100.0 and out["mtm_long_on_rise"] == 100.0)
    # (1c) the hedged book: LP delta +x (long the risky token) + short x on the perp = zero first-order exposure
    x = 12.5; dP = 37.0
    out["hedged_first_order_exposure"] = x * dP + perp_mtm(-x, 2000.0, 2000.0 + dP)
    out["hedge_cancels_delta_ok"] = bool(abs(out["hedged_first_order_exposure"]) < 1e-9)
    # (2) delta orientation, USDC/WETH-like (risky = token1) and WBTC/USDC-like (risky = token0): three routes must agree
    checks = {}
    for label, (d0, d1, risky_t1, tl, th) in {"usdc_weth": (6, 18, True, 199_000, 202_000), "wbtc_usdc": (8, 6, False, 60_000, 66_000)}.items():
        L = 3.7e18 if risky_t1 else 2.1e13
        rows = []
        for frac in (-0.2, 0.05, 0.5, 0.95, 1.2):
            s = lp.tick_sqrt(tl + frac * (th - tl))
            xa = x_from_amounts(L, tl, th, s, d0, d1, risky_t1); xb = x_closed_form(L, tl, th, s, d0, d1, risky_t1)
            row = dict(frac=frac, x_amounts=xa, x_closed_form=xb, rel_AB=abs(xa - xb) / max(abs(xa), abs(xb), 1e-12))
            if 0 < frac < 1:
                xc = x_finite_difference(L, tl, th, s, d0, d1, risky_t1); row["x_fd"] = xc; row["rel_AC"] = abs(xa - xc) / max(abs(xa), 1e-12)
            rows.append(row)
        # orientation: at the LOW risky price the position must be ALL risky token; at the HIGH price none
        s_lowP = lp.tick_sqrt(th) if risky_t1 else lp.tick_sqrt(tl)
        s_highP = lp.tick_sqrt(tl) if risky_t1 else lp.tick_sqrt(th)
        x_lo, x_hi = x_from_amounts(L, tl, th, s_lowP, d0, d1, risky_t1), x_from_amounts(L, tl, th, s_highP, d0, d1, risky_t1)
        checks[label] = dict(rows=rows, max_rel_AB=max(r["rel_AB"] for r in rows), max_rel_AC=max(r.get("rel_AC", 0) for r in rows),
                             x_at_lowest_price=x_lo, x_at_highest_price=x_hi, orientation_ok=bool(x_lo > 0 and x_hi == 0))
    out["delta"] = checks
    out["delta_ok"] = bool(all(c["max_rel_AB"] < 1e-9 and c["max_rel_AC"] < 1e-4 and c["orientation_ok"] for c in checks.values()))
    # (3) fill ordering: the fill (bar close) never precedes the decision
    bar_t = np.arange(0, 10 * 3600, 3600)
    viol = 0
    for t_dec in (0, 1, 1799, 3599, 3600, 7200 + 2000):
        b = int(np.searchsorted(bar_t, t_dec, side="right") - 1); t_fill = int(bar_t[b]) + 3599
        viol += int(t_fill < t_dec)
    out["fill_after_decision_ok"] = bool(viol == 0)
    # (4) settlement ordering: a fill at hh:59:59 lands BEFORE the (hh+1):00:00 settlement, a decision at hh:00 fills after it
    out["fill_before_next_settlement_ok"] = bool((3599 < 3600) and (3600 + 3599 > 3600))
    # (5) gas in ETH at the contemporaneous price: units * gwei * 1e-9 * ETH_USD
    out["gas_usd_450k_units_30gwei_eth2000"] = 450_000 * 30 * 1e-9 * 2000.0
    out["gas_formula_ok"] = bool(abs(out["gas_usd_450k_units_30gwei_eth2000"] - 27.0) < 1e-9)
    # (6) LVR formula sanity: sigma^2 L_h sqrt(P)/4 == sigma^2/2 P^2 |x'(P)| with x'(P) = -L_h/(2 P^1.5)
    Lh, P, s2 = 12.5, 2000.0, 0.03 ** 2
    out["lvr_identity_ok"] = bool(abs(s2 * Lh * math.sqrt(P) / 4 - s2 / 2 * P * P * Lh / (2 * P ** 1.5)) < 1e-12)
    return out


# --------------------------------------------------------------------------- run
def _truncate(D: dict, max_days: int) -> dict:
    Dn = dict(D)
    for k in ("days", "mark", "pi", "sigma2", "mu", "valid", "fee_usd", "vol_usd", "n_swaps"):
        Dn[k] = D[k][:max_days]
    return Dn


def scenarios_for(key: str, hname: str) -> list[str]:
    if key == GATE["pool"]:
        return list(lp.COST_SCENARIOS) if hname in ("clock8h", "none", "static") else ["TYPICAL"]
    return ["TYPICAL", "PESSIMISTIC", "ZERO_COST"] if hname == "clock8h" else ["TYPICAL"]


def run_all(pool_keys: list[str], max_days: int | None = None, out_suffix: str = "") -> None:
    t_start = time.time()
    log(f"Delta-Hedged Concentrated LP via Perpetual Futures -- full-rigor run  {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
    log(f"LP capital USD {CAPITAL:,.0f} + perp margin USD {MARGIN_FRAC * CAPITAL:,.0f}; gate arm {GATE}; bootstrap L={BOOT_L} B={BOOT_B} seed={SEED}"
        + (f"; DEV max_days={max_days}" if max_days else ""))
    log(f"perp costs: {json.dumps({k: dict(fee_pct=round(v['fee'] * 100, 4), slip_bp=dict((s, round(COST['hs'][s] * v['slip_mult'] * 1e4, 3)) for s in COST['hs']), extra_bars=v['extra_bars']) for k, v in PERP_COST.items()})}")
    log("[FEES] " + json.dumps(FEE_VERIFICATION, indent=None))
    bh = bug_harness()
    log("[BUG HARNESS] " + json.dumps(bh, default=float))
    if not (bh["funding_sign_ok"] and bh["mtm_sign_ok"] and bh["hedge_cancels_delta_ok"] and bh["delta_ok"] and bh["fill_after_decision_ok"] and bh["gas_formula_ok"] and bh["lvr_identity_ok"]):
        raise RuntimeError("bug harness failed")
    gasinfo = lp.load_fee_history(); fees = lp._gas_tables()
    prim = lp.load_table("USDC_WETH_005")
    pb = prim["block"]; pu = prim["usd1"]; pts = prim["ts"]

    def eth_price_lookup(x: int) -> float:
        j = int(np.searchsorted(pts, np.int32(x), side="right") - 1) if x > 1_000_000_000 else int(np.searchsorted(pb, np.int32(x), side="right") - 1)
        return float(pu[max(j, 0)])
    fees["eth_price_lookup"] = eth_price_lookup
    results = {"run_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "capital": CAPITAL, "margin_frac": MARGIN_FRAC, "gate": GATE,
               "fee_verification": FEE_VERIFICATION, "perp_cost": PERP_COST, "roll_half_spreads": COST["hs"], "bug_harness": bh, "pools": {}}
    for key in pool_keys:
        T = prim if key == "USDC_WETH_005" else lp.load_table(key)
        D = lp.daily_inputs(T)
        if max_days:
            D = _truncate(D, max_days)
        p = T["pool"]; perp = load_perp(p["perp"])
        v = D["valid"]
        log(f"\n{'=' * 120}\n[{key}] {p['role']}  fee {p['fee_ppm']} ppm, spacing {p['spacing']}, risky token = {p['t1'] if p['risky'] == 't1' else p['t0']}, "
            f"hedge = {p['perp']} perp ({perp['n_bars']:,} bars, {perp['n_fund']:,} funding prints); {T['meta']['n']:,} swaps, {int(v.sum())} decision days "
            f"{dt.datetime.fromtimestamp(int(D['days'][np.argmax(v)]), dt.timezone.utc):%Y-%m-%d} .. {dt.datetime.fromtimestamp(int(D['days'][-1]), dt.timezone.utc):%Y-%m-%d}")
        # funding to a short, by year, on this symbol (structural check of the brief's prior; raw data, no engine)
        fy = {}
        for t, r in zip(perp["f_t"], perp["f_r"]):
            y = lp.yr_of(int(t))
            if y >= 2021:
                fy[y] = fy.get(y, 0.0) + r
        log(f"  raw funding to a full short by year (% of notional): " + ", ".join(f"{y}: {x * 100:+.2f}" for y, x in sorted(fy.items())))
        pres = {"raw_funding_by_year_pct": {int(y): float(x * 100) for y, x in fy.items()}, "arms": {}, "gate": {}, "by_year": {}, "fluke": {}, "beta": {}, "bugs": {}}
        # ---- reconciliation: hedge=none must reproduce lp.simulate(TauReset) (the LP leg is a port, not a rewrite)
        rec = {}
        for tau in (3200, None):
            t0 = time.time()
            ora = lp.simulate(T, D, lp.TauReset(tau, p["spacing"]), "TYPICAL", CAPITAL, gasinfo, fees)
            mine = simulate_hedged(T, D, perp, tau, dict(HEDGE_ARMS["none"], name="none"), "TYPICAL", CAPITAL, gasinfo, fees)
            n = min(len(ora["equity"]), len(mine["equity"]))
            diff = float(np.abs((mine["equity"][:n] - MARGIN_FRAC * CAPITAL) - ora["equity"][:n]).max())
            rec[mine["tau"]] = dict(max_abs_equity_diff=diff, n=n, oracle_final=ora["final_equity"], mine_final_lp=mine["final_equity"] - MARGIN_FRAC * CAPITAL,
                                    fees_oracle=ora["fees_total"], fees_mine=mine["fees_total"], il_oracle=ora["il_total"], il_mine=mine["il_total"])
            log(f"  [RECONCILE vs lp.simulate] {mine['tau']:17s} n={n} max|equity diff| {diff:.6f} USD  (oracle final {ora['final_equity']:,.2f}, mine {mine['final_equity'] - MARGIN_FRAC * CAPITAL:,.2f}; "
                f"fees {ora['fees_total']:,.2f} vs {mine['fees_total']:,.2f}; IL {ora['il_total']:,.2f} vs {mine['il_total']:,.2f})  ({time.time() - t0:.0f}s)")
            if diff > 1e-3:
                raise RuntimeError(f"reconciliation failed for {mine['tau']}: {diff}")
        pres["reconciliation"] = rec
        # ---- the surface
        arms = {}
        for tau in TAU_GRID:
            for hname, hcfg in HEDGE_ARMS.items():
                for scn in scenarios_for(key, hname):
                    t0 = time.time()
                    r = simulate_hedged(T, D, perp, tau, dict(hcfg, name=hname), scn, CAPITAL, gasinfo, fees)
                    r["pool_key"] = key
                    arms[(r["tau"], hname, scn)] = r
                    if r["recon_max_abs"] > 1e-4 or r["fill_order_viol"] > 0 or r["delta_maxrel_B"] > 1e-9 or r["delta_maxrel_C"] > 1e-4:
                        raise RuntimeError(f"invariant violated in {r['tau']}/{hname}/{scn}: recon {r['recon_max_abs']} viol {r['fill_order_viol']} dB {r['delta_maxrel_B']} dC {r['delta_maxrel_C']}")
                    log("  sim " + arm_line(r) + f"  ({time.time() - t0:.0f}s)")
        # ---- gate table (TYPICAL)
        log(f"\n  --- gate table, scenario TYPICAL (PASS needs Sharpe CI low > 0 AND PF CI low > 1; returns on total capital {CAPITAL * (1 + MARGIN_FRAC):,.0f}) ---")
        for (tn, hn, scn), r in arms.items():
            if scn != "TYPICAL":
                continue
            g = lp.gate(r["ret"], r["pnl"]); pres["gate"][f"{tn}|{hn}"] = g
            log("  " + arm_line(r, g))
        # ---- OOS by year: the gate arm, the clock8h arms across tau, the unhedged control and the static arm at the gate tau
        for tn, hn in [(GATE["tau"], GATE["hedge"])] + [(t, "clock8h") for t in ("tau_800", "tau_1600", "tau_3200", "tau_inf_fullrange") if t != GATE["tau"]] + \
                      [(GATE["tau"], "none"), (GATE["tau"], "static"), (GATE["tau"], "thr5"), ("tau_inf_fullrange", "none")]:
            r = arms[(tn, hn, "TYPICAL")]; by = by_year(r); pres["by_year"][f"{tn}|{hn}"] = by
            log(f"\n  OOS by calendar year -- {tn} / {hn} [TYPICAL]  (USD; -LVRthy = Milionis theoretical LVR, resid = lp_dv + hedge, track = resid + LVRthy)")
            log(fmt_years(by))
        # ---- fluke on the gate arm and on every passing arm
        for (tn, hn, scn), r in arms.items():
            if scn != "TYPICAL":
                continue
            g = pres["gate"][f"{tn}|{hn}"]
            if (tn == GATE["tau"] and hn == GATE["hedge"]) or (g["clears"] and hn != "none"):
                fl = fluke(r); pres["fluke"][f"{tn}|{hn}"] = fl
                log("  " + lp.fmt_gate(fl, f"FLUKE {tn}/{hn} excl {fl['excluded_year']}"))
        # ---- cost ladder (gate hedge across tau, plus none / static)
        log(f"\n  --- cost-scenario ladder (final equity from {CAPITAL * (1 + MARGIN_FRAC):,.0f}) ---")
        mono = []; bankrupt_arms = []
        for tn in ("tau_800", "tau_1600", "tau_3200", "tau_inf_fullrange"):
            for hn in ("clock8h", "none", "static"):
                fe = {s: arms[(tn, hn, s)]["final_equity"] for s in lp.COST_SCENARIOS if (tn, hn, s) in arms}
                bk = {s: arms[(tn, hn, s)]["bankrupt_day"] for s in lp.COST_SCENARIOS if (tn, hn, s) in arms and arms[(tn, hn, s)]["bankrupt_day"] is not None}
                if fe:
                    log(f"  {tn:17s} {hn:8s} " + "  ".join(f"{s[:4]} {v:>10,.0f}" for s, v in fe.items())
                        + ("" if not bk else "   LP BANKRUPT on " + ", ".join(f"{s[:4]} {dt.datetime.fromtimestamp(int(D['days'][d]), dt.timezone.utc):%Y-%m-%d}" for s, d in bk.items())))
                if len(fe) == 4:
                    if bk:
                        bankrupt_arms.append(f"{tn}|{hn}")      # final equity across scenarios is then a bankruptcy-DATE path effect, not a cost ordering
                        continue
                    tol = 0.005 * CAPITAL
                    ok = fe["ZERO_COST"] >= fe["OPTIMISTIC"] - tol >= fe["TYPICAL"] - 2 * tol >= fe["PESSIMISTIC"] - 3 * tol
                    mono.append((f"{tn}|{hn}", bool(ok)))
        pres["cost_monotonic"] = dict(mono); pres["cost_monotonic_excluded_bankrupt"] = bankrupt_arms
        if mono:
            log(f"  [cost sign] ZERO >= OPT >= TYP >= PESS on non-bankrupt arms (tol 0.5% of LP capital per step): {all(v for _, v in mono)} "
                + ("" if all(v for _, v in mono) else str([n for n, v in mono if not v])) + (f"; excluded (LP bankrupt in some scenario, date path effect): {bankrupt_arms}" if bankrupt_arms else ""))
        for scn in ("OPTIMISTIC", "PESSIMISTIC", "ZERO_COST"):
            if (GATE["tau"], GATE["hedge"], scn) in arms:
                r = arms[(GATE["tau"], GATE["hedge"], scn)]; g = lp.gate(r["ret"], r["pnl"]); pres["gate"][f"{GATE['tau']}|{GATE['hedge']}|{scn}"] = g
                log("  " + arm_line(r, g))
        # ---- hedge effectiveness: beta to the asset, vol
        log("\n  [HEDGE EFFECTIVENESS] daily return beta / corr to the perp's own daily log return (TYPICAL)")
        for tn in ("tau_3200", "tau_inf_fullrange"):
            for hn in ("none", "static", "clock8h", "clock24h", "thr2", "thr25"):
                b = beta_vs_asset(arms[(tn, hn, "TYPICAL")]); pres["beta"][f"{tn}|{hn}"] = b
                r = arms[(tn, hn, "TYPICAL")]
                log(f"    {tn:17s} {hn:8s} beta {b.get('beta', float('nan')):+7.3f} corr {b.get('corr', float('nan')):+6.3f} ann.vol {b.get('ann_vol_pct', float('nan')):6.2f}%  "
                    f"margin min {r['margin_min']:>9,.0f} min(margin/notional) {r['margin_over_notional_min']:6.2f} days<1% {r['days_margin_below_1pct']}")
        # ---- bug arms on the gate arm (WRONG variants must differ; direction of the difference is informative)
        gr = arms[(GATE["tau"], GATE["hedge"], "TYPICAL")]
        log("\n  [BUG CHECKS on the gate arm, TYPICAL]")
        log(f"    delta orientation: {gr['n_delta_checks']} hedge decisions; max rel |x_amounts - x_closed_form| {gr['delta_maxrel_B']:.2e}; "
            f"max rel |x - dV/dP (finite diff)| {gr['delta_maxrel_C']:.2e}; fill-before-decision violations {gr['fill_order_viol']}; "
            f"daily P&L identity max |resid| {gr['recon_max_abs']:.2e} USD")
        log(f"    fills sample (t_dec, t_fill, dq coins, F): " + "; ".join(f"({dt.datetime.fromtimestamp(a, dt.timezone.utc):%m-%d %H:%M:%S} -> {dt.datetime.fromtimestamp(b, dt.timezone.utc):%H:%M:%S}, {c:+.4f}, {f:,.1f})" for a, b, c, f in gr["fills_sample"][:4]))
        ob = simulate_hedged(T, D, perp, 3200, dict(HEDGE_ARMS["clock8h"], name="clock8h"), "TYPICAL", CAPITAL, gasinfo, fees, dict(funding_offbyone=True))
        ft = simulate_hedged(T, D, perp, 3200, dict(HEDGE_ARMS["clock8h"], name="clock8h"), "TYPICAL", CAPITAL, gasinfo, fees, dict(fill_at_trigger_price=True))
        pres["bugs"] = dict(funding_offbyone=dict(funding_total=ob["funding_total"], final=ob["final_equity"], base_funding=gr["funding_total"], base_final=gr["final_equity"]),
                            fill_at_trigger_price=dict(hedge_total=ft["hedge_total"], final=ft["final_equity"], base_hedge=gr["hedge_total"], base_final=gr["final_equity"]))
        log(f"    funding off-by-one (WRONG: rate printed at the NEXT settlement): funding {ob['funding_total']:+,.0f} vs correct {gr['funding_total']:+,.0f}; final {ob['final_equity']:,.0f} vs {gr['final_equity']:,.0f}")
        log(f"    fill at the trigger's own pool price (WRONG: no latency, not the next price): hedge {ft['hedge_total']:+,.0f} vs correct {gr['hedge_total']:+,.0f}; final {ft['final_equity']:,.0f} vs {gr['final_equity']:,.0f}")
        fs = gr["funding"]; pos_days = int((fs > 0).sum()); neg_days = int((fs < 0).sum())
        log(f"    funding sign on the real book: {pos_days} days received, {neg_days} days paid, total {gr['funding_total']:+,.0f} on mean notional {np.mean(gr['notional']):,.0f}")
        # ---- perp vs pool price agreement (the two legs are marked on different venues)
        Fm = gr["F"]; pxm = np.array([float(prim["usd1"][j]) for j in np.clip(D["mark"], 0, len(prim["ts"]) - 1)])[1:] if key != "WBTC_USDC_030" else None
        if pxm is not None and len(pxm) == len(Fm):
            rel = (Fm - pxm) / pxm; rel = rel[~np.isnan(rel)]
            pres["perp_vs_pool_mark"] = dict(n=int(rel.size), median_abs_rel=float(np.median(np.abs(rel))), p99_abs_rel=float(np.percentile(np.abs(rel), 99)), mean_rel=float(rel.mean()))
            log(f"    perp close vs pool price at the daily mark: n={rel.size} median |rel| {np.median(np.abs(rel)):.5f} p99 {np.percentile(np.abs(rel), 99):.5f} mean {rel.mean():+.5f}")
        # ---- compact arm summaries + daily series for the gate arm
        for (tn, hn, scn), r in arms.items():
            pres["arms"][f"{tn}|{hn}|{scn}"] = {k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in r.items()
                                                if k in ("final_equity", "start_equity", "n_rebal_total", "n_exit_total", "n_fills_total", "n_dec_total", "turnover_usd", "fees_total", "gas_total",
                                                         "swapcost_total", "il_total", "funding_total", "perp_fee_total", "perp_slip_total", "hedge_total", "lvr_total", "margin_min",
                                                         "margin_over_notional_min", "days_margin_below_1pct", "bankrupt_day", "delta_maxrel_B", "delta_maxrel_C", "recon_max_abs")}
            pres["arms"][f"{tn}|{hn}|{scn}"]["lp_dv_total"] = float(r["lp_dv"].sum())
        r = gr
        pd.DataFrame(dict(day=[dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%d") for t in r["days"]], equity=r["equity"], lp_equity=r["lp_equity"], margin=r["margin"],
                          pnl=r["pnl"], ret=r["ret"], fees=r["fees"], lvr_theory=r["lvr"], lp_dv=r["lp_dv"], hedge_mtm=r["hedge"], funding=r["funding"], gas=r["gas"], swapcost=r["swapcost"],
                          perp_fee=r["perp_fee"], perp_slip=r["perp_slip"], il=r["il"], q=r["q"], F=r["F"], notional=r["notional"], inrange=r["inrange"], n_rebal=r["n_rebal"], n_fills=r["n_fills"])
                     ).to_csv(RES / f"daily_{key}_{GATE['tau']}_{GATE['hedge']}_TYPICAL{out_suffix}.csv", index=False)
        results["pools"][key] = pres
    # ---- verdict
    gp = results["pools"].get(GATE["pool"], {})
    gk = f"{GATE['tau']}|{GATE['hedge']}"
    g = gp.get("gate", {}).get(gk); fl = gp.get("fluke", {}).get(gk)
    clears = bool(g and g["clears"] and fl and fl["clears"])
    passing = [(k, n) for k, pr in results["pools"].items() for n, gg in pr.get("gate", {}).items() if gg["clears"] and "|none" not in n and n.count("|") == 1]
    passing_fluke = [(k, n) for k, pr in results["pools"].items() for n, ff in pr.get("fluke", {}).items() if ff["clears"] and "|none" not in n]
    results["verdict"] = dict(gate_arm=gk, pool=GATE["pool"], scenario="TYPICAL", gate=g, fluke=fl, clears_bar=clears,
                              arms_passing_gate4_anywhere=passing, arms_passing_gate4_and_fluke_anywhere=passing_fluke)
    log(f"\n{'=' * 120}\nVERDICT (gate arm {GATE['pool']} {gk}, TYPICAL): gate {'PASS' if g and g['clears'] else 'FAIL'}; fluke {'PASS' if fl and fl['clears'] else 'FAIL'}  ->  "
        f"{'CONFIRMED-eligible' if clears else 'NOT CONFIRMED'}")
    log(f"arms passing gate 4 anywhere (TYPICAL, hedged arms only, before fluke): {passing}")
    log(f"arms passing gate 4 AND fluke anywhere (exploratory if not the gate arm): {passing_fluke}")
    log(f"total runtime {(time.time() - t_start) / 60:.1f} min")

    def conv(o):
        if isinstance(o, (np.floating, np.integer)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return str(o)
    (RES / f"results{out_suffix}.json").write_text(json.dumps(results, indent=1, default=conv))
    (RES / f"run{out_suffix}.log").write_text("\n".join(_log_lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=None, help="build the engine table for a USD-is-token1 pool (WBTC_USDC_030)")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--pools", default="USDC_WETH_005,USDC_WETH_030,WBTC_USDC_030")
    ap.add_argument("--max-days", type=int, default=None, help="DEV ONLY: truncate the day grid")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    if args.table:
        build_table_usd_t1(args.table)
        return
    if args.run:
        run_all([p for p in args.pools.split(",") if p], max_days=args.max_days, out_suffix=args.out)


if __name__ == "__main__":
    main()
