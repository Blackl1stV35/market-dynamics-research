"""Dated-Quarterly Futures Cash-and-Carry Convergence (dislocation-conditional) -- full-rigor test.

CANDIDATE
---------
Angle:      futures term-structure / calendar-basis trades on DATED quarterly contracts
            (distinct from the open-ended perp funding stream already tested and rejected).
Mechanism:  a dated quarterly must converge to spot at a KNOWN settlement instant (last Friday of
            Mar/Jun/Sep/Dec, 08:00 UTC).  An annualised premium above the round-trip cost is a
            deterministic-convergence carry whose P&L is locked to expiry.
Sources:    De Blasis & Webb (2022), "Arbitrage, contract design, and market structure in Bitcoin
            futures markets", J. Futures Markets 42(3) 492-524; Chi, Hao, Hu & Ran (2023), JFM 43(8)
            (two-nearest-contract basis construction, used as a secondary arm only).
Rule (pre-registered, from the candidate spec):
    daily at 00:00 UTC:  b_t = (F_q,t / S_t - 1) * 365 / DTE_t          (F_q = CURRENT quarterly)
                         tau_t = 2 * (spot_fee + fut_fee + hs_spot + hs_fut) * 365 / DTE_t
    ENTER contango arb  if b_t >  tau_t + BUFFER : long 1 unit spot, short 1 unit quarterly
    ENTER backwardation if b_t < -(tau_b,t + BUFFER): short 1 unit perp, long 1 unit quarterly
                         (tau_b uses the perp leg's fee/half-spread; real funding charged/credited)
    HOLD to convergence; EXIT at the pre-registered roll point (DTE <= 5.5 calendar days, i.e.
    the Sunday 00:00 UTC decision before a Friday 08:00 UTC settlement -- "5 calendar days
    before") or earlier if |b_t| < 0.25 * tau_t.  One position per asset, no leverage, no
    pyramiding.  BUFFER (the spec's "disclosed buffer") = 1.0 percentage point ANNUALISED,
    fixed before any P&L was computed; a buffer grid is reported as a sensitivity only.

CONSTRUCTION CHOICES THAT MATTER (all decided BEFORE running, see the bug-check section)
--------------------------------------------------------------------------------------
* PER-CONTRACT series, NOT the stitched /continuousKlines CURRENT_QUARTER series.  Each of the 48
  delivered BTC/ETH quarterlies (210326 .. 261225) is fetched under its own symbol and truncated
  at its own settlement instant; the expiry calendar is DECODED FROM THE SYMBOL and cross-checked
  against (a) the last-Friday rule, (b) live exchangeInfo deliveryDate for the two live contracts,
  (c) the empirical last-traded bar.  The stitched series is loaded only to QUANTIFY the roll-day
  contamination it would have injected.
* ZOMBIE BARS: Binance keeps serving klines for a delivered contract for days-to-weeks after
  08:00 UTC on settlement day, frozen at the settlement price with ~zero volume.  Every such bar
  is dropped (counted + reported).  This is the "using a future's price after its own settlement"
  bug class, and it is real in this data.
* EXECUTION LAG: the signal is computed on the 00:00 UTC closes (daily bar close_time =
  23:59:59.999); execution is at the CLOSE of the 00:00-01:00 hourly bar (01:00 UTC) on both
  legs.  Same-instant execution is a reported sensitivity, never the gate.
* Costs are the scenario's; the ENTRY SIGNAL's tau_t always uses the TYPICAL cost so that every
  scenario trades the identical trade list (scenarios differ only in what is charged).

RIGOR GATE (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
--------------------------------------------------------------------------------------
1. strictly causal (asserted structurally: every execution timestamp > its decision timestamp;
   every price used at a decision has close_time <= decision time).
2. full real-data span 2021-02-04 .. 2026-09-01 (00:00 UTC decision using the 2026-08-31 close),
   real costs applied, no cost-free headline.
3. OOS by CALENDAR YEAR 2021..2026 (2026 partial to 2026-08-31) -- span is 5.6 years.
4. 95 % moving-block-bootstrap CI (L = 30 days, B = 5000) on annualised Sharpe of the DAILY
   mark-to-market series and a cluster bootstrap on the TRADE profit factor; CONFIRMED-eligible
   only if Sharpe CI low > 0 AND trade-PF CI low > 1.0 (the daily-MTM PF is reported too and,
   as the strictest reading, must also clear).
5. fluke-window check: drop the single best calendar year, must still clear gate 4.
6. explicit bug-class checks: look-ahead, DTE off-by-one at 08:00 UTC, roll-stitch contamination,
   post-settlement price use, cost sign, funding sign, P&L identity, margin excursion,
   cherry-picked window / parameter cell, and the MANDATORY redundancy check vs perp funding carry.

CODE REUSE (explicit)
---------------------
REUSED AS DATA: applications/problem7_statarb_perpbasis/results/cost_model.json -- Binance VIP-0
  published fee rates (re-verified live today, see FEE_SOURCES) and the Roll (1984) half-spreads
  on the SPOT and PERP legs per symbol (BTC/ETH).  Cross-checked against the independent
  crypto_xsec_vision/roll_halfspread_cache.json symbol-year values (they agree to ~0.2 bp).
REUSED IN STRUCTURE: the OPTIMISTIC/TYPICAL/PESSIMISTIC/MAKER_FLOOR/ZERO_COST scenario dict +
  leg_cost() pattern of paper_candidate_xsec_size_momentum_volume_factors.py (rewritten here
  with a third leg type and an explicit impact term; the earlier file's "ambiguous 0.095 % fee
  row" bracket is NOT carried over -- on today's fetch that row is a USDC-pair SPOT promo, not a
  futures fee).
BUILT FRESH: fetch_quarterly_futures.py (per-contract quarterly kline fetcher, explicit expiry
  calendar, zombie audit, Roll spread on the quarterlies' own 1-minute bars), and everything in
  this file: signal, position engine for both arms, funding accounting for the backwardation arm,
  cost scenarios, bootstraps, OOS split, fluke check, bug-class harness, redundancy check.

Run:  python paper_candidate_quarterly_futures_cash_and_carry_convergence.py
"""
from __future__ import annotations

import datetime as dt
import json
import math
import pathlib
import sys
import time
from collections import defaultdict

import numpy as np
import pandas as pd

try:
    import requests
except Exception:  # noqa: BLE001
    requests = None

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
QDATA = ROOT / "data" / "crypto_quarterly"
PBDATA = ROOT / "data" / "crypto_perpbasis"
SPOT1D = ROOT / "data" / "crypto_xsec_vision" / "spot_1d"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
ROLL_CACHE = ROOT / "data" / "crypto_xsec_vision" / "roll_halfspread_cache.json"
RES = HERE / "results_quarterly_cash_and_carry"
RES.mkdir(exist_ok=True)
LOGF = RES / "run.log"
_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# --------------------------------------------------------------------------- config
PAIRS = ["BTCUSDT", "ETHUSDT"]
DAY = 86_400_000
HOUR = 3_600_000
BUFFER = 0.01                 # pre-registered: +1.0 pp ANNUALISED on top of tau_t
EXIT_DTE = 5.5                # exit at the first 00:00 UTC decision with DTE <= 5.5 d (Sunday)
EXIT_BAND = 0.25              # early exit if |b_t| < 0.25 * tau_t
EXEC_LAG_H = 1                # execute at the close of the 00:00-01:00 UTC hourly bar
ALLOW_BACKWARDATION = True
START_MS = int(dt.datetime(2021, 2, 4, tzinfo=dt.timezone.utc).timestamp() * 1000)
END_MS = int(dt.datetime(2026, 9, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)   # last decision
BOOT_B = 5000
BOOT_L = 30
BOOT_L_ALT = (10, 60, 90)
SEED = 20260908
ASSUMED_NOTIONAL_PER_LEG_USDT = 100_000
GATE_SCENARIO = "TYPICAL"

# --------------------------------------------------------------------------- fees (sourced today)
FEE_SOURCES = {
    "checked_utc": "2026-09-08",
    "spot_vip0": ("https://www.binance.com/en/fee/schedule fetched 2026-09-08 (WebFetch): Regular "
                  "User (VIP 0) Spot Maker/Taker = 0.100% / 0.100%; with BNB 25% off = 0.07500% / "
                  "0.07500%.  The same page shows 'Standard / 0.095%' and '0.07125%' rows -- on "
                  "today's fetch these are USDC-pair SPOT promo rates, NOT a futures fee; they are "
                  "not used."),
    "usdm_futures_vip0": ("https://www.binance.com/en/support/faq/detail/360033544231 fetched "
                          "2026-09-08 (WebFetch): 'a Regular User's maker fee is 0.02% and a Regular "
                          "User's taker fee is 0.05%' with the worked example 10,104 * 0.05% = 5.052 "
                          "USDT.  Binance's USDS-M schedule applies to every USDS-margined contract, "
                          "perpetual and dated quarterly alike (the quarterlies are BTCUSDT_YYMMDD "
                          "under the same /fapi venue and fee table).  BNB pays 10% off -> 0.045%."),
    "quarterly_spec": ("https://www.binance.com/en/support/faq/usdt-margined-quarterly-contract-"
                       "specification-and-trading-rules-3ae441db4ae740e19af3fe9228eb6619 fetched "
                       "2026-09-08: 'will expire on the last Friday of the relevant quarter' (e.g. "
                       "'BTCUSDT Quarterly 0326' expires 2021-03-26 8:00 AM UTC); 'Binance usually "
                       "launches the USDS-Margined Delivery Contract for the next quarter 1 week "
                       "before the settlement date' (matches the data through 2023-06; from "
                       "2023-09-29 the next contract is listed at the previous settlement, 6 months "
                       "out -- see the listing audit)."),
    "delivery_settlement": ("https://www.binance.com/en/support/faq/delivery-and-settlement-of-"
                            "quarterly-futures-a3401595e1734084959c61491bc0dbe3 fetched 2026-09-08: "
                            "delivery 'the last Friday of each calendar quarter at 08:00:00 UTC'; "
                            "settlement price = 'the average of the price index every second over "
                            "the last 30 mins (between 07:30 and 08:00 UTC)'; 'The Settlement Fee is "
                            "charged the same as the taker fee for all positions settled on the "
                            "delivery date'; reduce-only 10 minutes before delivery.  The "
                            "pre-registered rule exits >= 5 days early, so NO settlement fee is "
                            "charged in any gate arm; the hold-to-delivery variant charges 0.05%."),
    "live_exchangeinfo": "data/crypto_quarterly/live_exchangeinfo_quarterlies.json (2026-09-08)",
    "halfspread_spot_perp": ("REUSED AS DATA from problem7_statarb_perpbasis/results/cost_model.json: "
                             "Roll (1984) half-spread on real 1-minute bars, half-tick floored "
                             "(BTC spot 0.91 bp / perp 1.25 bp; ETH spot 1.78 bp / perp 2.34 bp)."),
    "halfspread_quarterly": ("MEASURED FRESH by fetch_quarterly_futures.py: Roll (1984) on the "
                             "quarterly contract's OWN 1-minute Vision bars (15th of each month of "
                             "its life), per-contract median, pair-wide median fallback when the "
                             "autocovariance is not negative, floored at 1 bp."),
    "funding": "data/crypto_perpbasis/<SYM>_funding.csv (real settlements, through 2026-08-31 16:00)",
}
def _liq_fee() -> tuple[float, str]:
    f = QDATA / "live_liquidation_fee_2026-09-08.json"
    if f.exists():
        j = json.loads(f.read_text())
        vals = [float(j[s]["liquidationFee"]) for s in j if isinstance(j.get(s), dict) and j[s].get("liquidationFee")]
        if vals:
            return max(vals), f"{f.name}: /fapi/v1/exchangeInfo 'liquidationFee' per symbol = {[(s, j[s]['liquidationFee']) for s in j if isinstance(j.get(s), dict) and j[s].get('liquidationFee')]} -> max used"
    return 0.0125, "NOT SOURCED at run time -- 1.25% placeholder (upper end of Binance's published USDS-M range); disclosed"


LIQ_FEE, LIQ_FEE_SOURCE = _liq_fee()
FEE_SOURCES["liquidation_fee"] = LIQ_FEE_SOURCE
LIQ_THRESHOLD = 0.90             # 1x USDT-collateral variant: forced close when the short leg is +90% against
FEE_SPOT_TAKER = 0.00100
FEE_SPOT_TAKER_BNB = 0.00075
FEE_SPOT_MAKER = 0.00100
FEE_FUT_TAKER = 0.00050          # USDS-M taker, applies to perp AND dated quarterlies
FEE_FUT_TAKER_BNB = 0.00045
FEE_FUT_MAKER = 0.00020
SETTLEMENT_FEE = 0.00050         # "same as the taker fee" -- hold-to-delivery variant only
HS_FLOOR_FUT = 0.0001

COST_SCENARIOS = {
    "OPTIMISTIC":  dict(spot_fee=FEE_SPOT_TAKER_BNB, fut_fee=FEE_FUT_TAKER_BNB, hs_mult=0.5, impact=0.0,
                        note="VIP-0 taker with the BNB discount, half the measured Roll half-spread "
                             "(Roll on 1m bars is an upper bound on the quoted spread), no impact."),
    "TYPICAL":     dict(spot_fee=FEE_SPOT_TAKER, fut_fee=FEE_FUT_TAKER, hs_mult=1.0, impact=0.0,
                        note="VIP-0 taker 0.100% spot / 0.050% USDS-M + measured Roll half-spread "
                             "on every leg.  PRIMARY / GATE arm."),
    "PESSIMISTIC": dict(spot_fee=FEE_SPOT_TAKER, fut_fee=FEE_FUT_TAKER, hs_mult=2.0, impact=1.0,
                        note="VIP-0 taker + 2x Roll half-spread + the LIVE walk-the-book impact of a "
                             f"USD {ASSUMED_NOTIONAL_PER_LEG_USDT:,} market order on the quarterly leg, "
                             "measured 2026-09-08 (disclosed as today's book applied to history)."),
    "MAKER_FLOOR": dict(spot_fee=FEE_SPOT_MAKER, fut_fee=FEE_FUT_MAKER, hs_mult=0.0, impact=0.0,
                        note="VIP-0 maker, zero spread paid.  NOT gate-eligible (assumes 100% "
                             "passive fills on both legs at the same instant)."),
    "ZERO_COST":   dict(spot_fee=0.0, fut_fee=0.0, hs_mult=0.0, impact=0.0,
                        note="DIAGNOSTIC ONLY: zero transaction cost (real funding still applied in "
                             "the backwardation arm).  Separates 'raw edge that costs eat' from "
                             "'no raw edge'."),
}
NON_GRADEABLE = {"MAKER_FLOOR", "ZERO_COST"}


def leg_cost(fee: float, hs: float, hs_mult: float, impact: float = 0.0) -> float:
    """One-way, per-leg, fraction of that leg's notional (pattern of the xsec harness)."""
    return fee + hs_mult * hs + impact


# --------------------------------------------------------------------------- data
def ts(ms: int) -> str:
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def yr(ms: int) -> int:
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).year


def expiry_from_symbol(sym: str) -> int:
    code = sym.split("_")[1]
    e = dt.datetime.strptime(code, "%y%m%d").replace(hour=8, tzinfo=dt.timezone.utc)
    return int(e.timestamp() * 1000)


def load_contracts(pair: str) -> list[dict]:
    meta = json.loads((QDATA / "contracts.json").read_text())
    out = []
    for sym in meta["contracts"]:
        if not sym.startswith(pair + "_"):
            continue
        exp = expiry_from_symbol(sym)
        d = pd.read_csv(QDATA / f"{sym}_1d.csv")
        h = pd.read_csv(QDATA / f"{sym}_1h.csv")
        # a daily bar is usable at the mark instant open_time + 1d only if the contract is still
        # alive at that instant; an hourly bar is usable only if it CLOSES at or before expiry
        d_ok = d[d.open_time_ms + DAY <= exp]
        h_ok = h[h.open_time_ms + HOUR <= exp]
        zomb_d = int((d.open_time_ms >= exp).sum())        # bars that OPEN after settlement
        zomb_h = int((h.open_time_ms >= exp).sum())
        zomb_h_df = h[h.open_time_ms >= exp]
        roll = json.loads((QDATA / "roll_1m" / f"{sym}_roll.json").read_text())
        out.append(dict(
            sym=sym, pair=pair, expiry=exp,
            first_h=int(h.open_time_ms.iloc[0]), first_d=int(d.open_time_ms.iloc[0]),
            last_valid_h=int(h_ok.open_time_ms.iloc[-1]) if len(h_ok) else None,
            last_valid_h_close=float(h_ok.close.iloc[-1]) if len(h_ok) else None,
            d_close={int(r.open_time_ms) + DAY: float(r.close) for r in d_ok.itertuples()},
            h_close={int(r.open_time_ms): float(r.close) for r in h_ok.itertuples()},
            h_open={int(r.open_time_ms): float(r.open) for r in h_ok.itertuples()},
            zombie_1d=zomb_d, zombie_1h=zomb_h,
            zombie_1h_unique_closes=int(zomb_h_df.close.nunique()) if len(zomb_h_df) else 0,
            zombie_1h_volume=float(zomb_h_df.volume.sum()) if len(zomb_h_df) else 0.0,
            roll_median_hs=roll.get("median_hs"), roll_n=roll.get("n_neg_cov", 0),
            n_d=len(d_ok), n_h=len(h_ok),
        ))
    out.sort(key=lambda c: c["expiry"])
    return out


def load_hourly(pair: str, leg: str) -> pd.DataFrame:
    base = pd.read_csv(PBDATA / f"{pair}_{leg}_1h.csv")
    tail = pd.read_csv(QDATA / f"{pair}_{leg}_1h_tail2026-08.csv")
    cols = ["open_time_ms", "open", "high", "low", "close", "volume"]
    df = pd.concat([base[cols], tail[cols]]).drop_duplicates("open_time_ms", keep="first")
    return df.sort_values("open_time_ms").reset_index(drop=True)


def load_spot_daily(pair: str) -> dict[int, float]:
    d = pd.read_csv(SPOT1D / f"{pair}.csv")
    return {int(r.open_time_ms) + DAY: float(r.close) for r in d.itertuples()}


def load_funding(pair: str) -> tuple[np.ndarray, np.ndarray]:
    f = pd.read_csv(PBDATA / f"{pair}_funding.csv")
    t = (np.round(f.funding_time_ms.values / HOUR) * HOUR).astype(np.int64)
    return t, f.funding_rate.values.astype(float)


class Panel:
    def __init__(self, pair: str):
        self.pair = pair
        self.contracts = load_contracts(pair)
        self.spot_d = load_spot_daily(pair)
        sh = load_hourly(pair, "spot")
        ph = load_hourly(pair, "perp")
        self.spot_h_close = {int(r.open_time_ms): float(r.close) for r in sh.itertuples()}
        self.spot_h_open = {int(r.open_time_ms): float(r.open) for r in sh.itertuples()}
        self.perp_h_close = {int(r.open_time_ms): float(r.close) for r in ph.itertuples()}
        self.perp_h_open = {int(r.open_time_ms): float(r.open) for r in ph.itertuples()}
        self.ft, self.fr = load_funding(pair)
        self.fund_map = dict(zip(self.ft.tolist(), self.fr.tolist()))
        cm = json.loads(COST_JSON.read_text())["per_symbol"][pair]
        self.hs_spot = float(cm["hs_spot_used"])
        self.hs_perp = float(cm["hs_perp_used"])
        rolls = [c["roll_median_hs"] for c in self.contracts if c["roll_median_hs"]]
        self.hs_fut_pairwide = float(np.median(rolls))
        for c in self.contracts:
            hs = c["roll_median_hs"] if c["roll_median_hs"] else self.hs_fut_pairwide
            c["hs_fut"] = max(float(hs), HS_FLOOR_FUT)
        self.impact_fut = 0.0     # filled by measure_live_impact()
        self.impact_spot = 0.0

    # --- price accessors (all keyed by the 00:00 UTC mark instant t) ---
    def perp_mark(self, t: int):
        return self.perp_h_close.get(t - HOUR)           # price AT t = close of the bar ending at t

    def spot_mark(self, t: int):
        return self.spot_d.get(t)

    def live_contracts(self, t: int):
        live = [c for c in self.contracts if c["expiry"] > t and c["first_h"] <= t]
        live.sort(key=lambda c: c["expiry"])
        return live

    def funding_between(self, a: int, b: int):
        """Settlements with a < f <= b  ->  list of (f, rate)."""
        lo = np.searchsorted(self.ft, a, side="right")
        hi = np.searchsorted(self.ft, b, side="right")
        return [(int(self.ft[i]), float(self.fr[i])) for i in range(lo, hi)]


# --------------------------------------------------------------------------- live impact (PESSIMISTIC only)
def measure_live_impact() -> dict:
    f = QDATA / "live_impact_2026-09-08.json"
    if f.exists():
        return json.loads(f.read_text())
    out = {"measured_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "notional": ASSUMED_NOTIONAL_PER_LEG_USDT}
    if requests is None:
        out["error"] = "requests unavailable"
        f.write_text(json.dumps(out, indent=1))
        return out
    S = requests.Session()
    S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
    live = json.loads((QDATA / "live_exchangeinfo_quarterlies.json").read_text())["symbols"]

    def walk(book, side, usd):
        lv = [(float(p), float(q)) for p, q in book[side]]
        mid = (float(book["bids"][0][0]) + float(book["asks"][0][0])) / 2
        filled = 0.0
        cost = 0.0
        for p, q in lv:
            take = min(q, (usd - filled) / p)
            if take <= 0:
                break
            filled += take * p
            cost += take * p * (p / mid - 1)
            if filled >= usd - 1e-9:
                break
        if filled < usd * 0.999:
            return None
        return cost / filled           # average adverse deviation from mid, fraction

    for sym, m in live.items():
        try:
            book = S.get("https://fapi.binance.com/fapi/v1/depth", params=dict(symbol=sym, limit=1000), timeout=30).json()
            buy = walk(book, "asks", ASSUMED_NOTIONAL_PER_LEG_USDT)
            sell = walk(book, "bids", ASSUMED_NOTIONAL_PER_LEG_USDT)
            sell = -sell if sell is not None else None
            out[sym] = dict(contractType=m["contractType"], buy_impact=buy, sell_impact=sell,
                            best_bid=float(book["bids"][0][0]), best_ask=float(book["asks"][0][0]))
        except Exception as e:  # noqa: BLE001
            out[sym] = dict(error=str(e))
        time.sleep(0.3)
    for pair in PAIRS:
        try:
            book = S.get("https://api.binance.com/api/v3/depth", params=dict(symbol=pair, limit=5000), timeout=30).json()
            buy = walk(book, "asks", ASSUMED_NOTIONAL_PER_LEG_USDT)
            sell = walk(book, "bids", ASSUMED_NOTIONAL_PER_LEG_USDT)
            out[pair + "_spot"] = dict(buy_impact=buy, sell_impact=(-sell if sell is not None else None))
        except Exception as e:  # noqa: BLE001
            out[pair + "_spot"] = dict(error=str(e))
    f.write_text(json.dumps(out, indent=1))
    return out


# --------------------------------------------------------------------------- engine
def scenario_costs(P: Panel, sc: dict, contract: dict):
    """(spot_cost, fut_cost, perp_cost) one-way fractions for this scenario/contract."""
    cs = leg_cost(sc["spot_fee"], P.hs_spot, sc["hs_mult"], sc["impact"] * P.impact_spot)
    cf = leg_cost(sc["fut_fee"], contract["hs_fut"], sc["hs_mult"], sc["impact"] * P.impact_fut)
    cp = leg_cost(sc["fut_fee"], P.hs_perp, sc["hs_mult"], 0.0)   # perp book is deep, no impact term
    return cs, cf, cp


def signal_costs_typical(P: Panel, contract: dict):
    sc = COST_SCENARIOS["TYPICAL"]
    return scenario_costs(P, sc, contract)


def run_engine(P: Panel, params: dict, sc: dict, peek: int = 0) -> tuple[pd.Series, list[dict], dict]:
    """One asset, one parameter set, one cost scenario.

    Returns (daily net P&L per $1 notional keyed by mark instant, closed trades, audit counters).
    `peek` (days) is used ONLY by the anti-causal probe: it shifts the signal to use a FUTURE
    day's basis, to show what leakage would do.  peek=0 in every reported arm.
    """
    buffer, exit_dte, exit_band, lag_h = params["buffer"], params["exit_dte"], params["exit_band"], params["lag_h"]
    allow_bw = params.get("allow_backwardation", True)
    use_two_nearest = params.get("two_nearest", False)
    hold_to_delivery = params.get("hold_to_delivery", False)
    liq_threshold = params.get("liq_threshold", None)     # None = spot leg collateralises the short (multi-assets)
    pnl = defaultdict(float)
    trades: list[dict] = []
    audit = dict(exec_missing_fallback=0, hold_no_mark=0, entry_blocked_dte=0, causal_violations=0,
                 signal_days=0, entry_signal_days=0)
    pos = None
    t = START_MS
    while t <= END_MS:
        live = P.live_contracts(t)
        S_t = P.spot_mark(t)
        P_t = P.perp_mark(t)
        exited_today = False
        # ---------------- 1) mark + exit
        if pos is not None:
            c = pos["c"]
            F_t = c["d_close"].get(t)
            L_t = S_t if pos["arm"] == "contango" else P_t
            if F_t is None or L_t is None:
                audit["hold_no_mark"] += 1
            else:
                q = pos["q"]
                if pos["arm"] == "contango":
                    mtm = q * ((L_t - pos["prev_L"]) - (F_t - pos["prev_F"]))
                else:
                    mtm = q * ((F_t - pos["prev_F"]) - (L_t - pos["prev_L"]))
                    for f_ms, rate in P.funding_between(pos["prev_t"], t):
                        pm = P.perp_h_open.get(f_ms)
                        if pm is None:
                            pm = L_t
                        fund = rate * q * pm             # SHORT perp RECEIVES when rate > 0
                        pnl[t] += fund
                        pos["funding"] += fund
                pnl[t] += mtm
                pos["gross_acc"] += mtm
                pos["prev_F"], pos["prev_L"], pos["prev_t"] = F_t, L_t, t
                adverse = (F_t / pos["F0"] - 1) if pos["arm"] == "contango" else (L_t / pos["L0"] - 1)
                pos["mae"] = max(pos["mae"], adverse)
                dte = (c["expiry"] - t) / DAY
                b_t = (F_t / L_t - 1) * 365 / dte
                cs, cf, cp = signal_costs_typical(P, c)
                tau = 2 * ((cs + cf) if pos["arm"] == "contango" else (cp + cf)) * 365 / dte
                reason = None
                if liq_threshold is not None and adverse >= liq_threshold:
                    # 1x USDT-collateral variant: the exchange closes the SHORT leg at the mark; the
                    # other leg is closed at the same instant; liquidation clearance fee on the
                    # liquidated leg's notional (Binance's published per-symbol 'liquidationFee').
                    reason = "liquidation"
                elif hold_to_delivery:
                    if dte <= 1.0:     # last decision before Friday 08:00 -> settle at delivery
                        reason = "delivery"
                elif dte <= exit_dte:
                    reason = "roll_point"
                elif abs(b_t) < exit_band * tau:
                    reason = "band"
                if reason is not None:
                    if reason == "delivery":
                        # future settles at 08:00 UTC at the settlement price (~ the last valid
                        # hourly close); the other leg is closed at its 08:00 price (open of the
                        # 08:00 hourly bar).  Settlement fee charged on the future.
                        x_t = c["expiry"]
                        F_x = c["last_valid_h_close"]
                        L_x = (P.spot_h_open.get(x_t) if pos["arm"] == "contango" else P.perp_h_open.get(x_t))
                        if L_x is None:
                            L_x = L_t
                        cs_, cf_, cp_ = scenario_costs(P, sc, c)
                        cf_ = SETTLEMENT_FEE if sc["fut_fee"] > 0 else 0.0
                        w_end = x_t + (DAY - x_t % DAY)   # next mark after the settlement instant
                    elif reason == "liquidation":
                        x_t = t                            # closed at the mark, no lag
                        F_x, L_x = F_t, L_t
                        cs_, cf_, cp_ = scenario_costs(P, sc, c)
                        if pos["arm"] == "contango":
                            cf_ = cf_ + LIQ_FEE            # short FUTURE is the liquidated leg
                        else:
                            cp_ = cp_ + LIQ_FEE            # short PERP is the liquidated leg
                        w_end = t + DAY
                    else:
                        x_t = t + lag_h * HOUR
                        if lag_h == 0:
                            F_x, L_x = F_t, L_t
                        else:
                            F_x = c["h_close"].get(t)
                            L_x = P.spot_h_close.get(t) if pos["arm"] == "contango" else P.perp_h_close.get(t)
                            if F_x is None or L_x is None:
                                audit["exec_missing_fallback"] += 1
                                F_x, L_x = F_t, L_t
                        cs_, cf_, cp_ = scenario_costs(P, sc, c)
                        w_end = t + DAY
                    if x_t <= t and lag_h > 0 and reason not in ("delivery", "liquidation"):
                        audit["causal_violations"] += 1
                    if pos["arm"] == "contango":
                        seg = q * ((L_x - L_t) - (F_x - F_t))
                        cost = q * L_x * cs_ + q * F_x * cf_
                    else:
                        seg = q * ((F_x - F_t) - (L_x - L_t))
                        cost = q * L_x * cp_ + q * F_x * cf_
                        if reason == "delivery":
                            for f_ms, rate in P.funding_between(t, x_t):
                                pm = P.perp_h_open.get(f_ms) or L_x
                                fund = rate * q * pm
                                pnl[w_end] += fund
                                pos["funding"] += fund
                    pnl[w_end] += seg - cost
                    pos["gross_acc"] += seg
                    pos["cost"] += cost
                    gross_identity = (q * ((L_x - pos["L0"]) - (F_x - pos["F0"])) if pos["arm"] == "contango"
                                      else q * ((F_x - pos["F0"]) - (L_x - pos["L0"])))
                    trades.append(dict(
                        pair=P.pair, sym=c["sym"], arm=pos["arm"], entry_t=pos["entry_t"], exit_t=x_t,
                        entry_year=yr(pos["entry_t"]), exit_year=yr(x_t),
                        F0=pos["F0"], L0=pos["L0"], F1=F_x, L1=L_x, q=q,
                        b_entry=pos["b_entry"], dte_entry=pos["dte_entry"], dte_exit=dte,
                        tau_entry=pos["tau_entry"], gross=pos["gross_acc"], gross_identity=gross_identity,
                        cost=pos["cost"], funding=pos["funding"],
                        net=pos["gross_acc"] + pos["funding"] - pos["cost"],
                        hold_days=(x_t - pos["entry_t"]) / DAY, mae=pos["mae"], reason=reason,
                    ))
                    pos = None
                    exited_today = True
        # ---------------- 2) entry
        if pos is None and not exited_today and live:
            cands = live[:2] if use_two_nearest else live[:1]
            best = None
            for c in cands:
                tt = t + peek * DAY
                F_sig = c["d_close"].get(tt)
                S_sig = P.spot_mark(tt)
                P_sig = P.perp_mark(tt)
                dte = (c["expiry"] - t) / DAY
                if F_sig is None or S_sig is None:
                    continue
                audit["signal_days"] += 1
                if dte <= exit_dte:
                    audit["entry_blocked_dte"] += 1
                    continue
                cs, cf, cp = signal_costs_typical(P, c)
                b_t = (F_sig / S_sig - 1) * 365 / dte
                tau_c = 2 * (cs + cf) * 365 / dte
                tau_b = 2 * (cp + cf) * 365 / dte
                arm = None
                edge = None
                if b_t > tau_c + buffer:
                    arm, edge = "contango", b_t - tau_c
                elif allow_bw and P_sig is not None and b_t < -(tau_b + buffer):
                    # the backwardation arm's true carry is future-vs-PERP, not future-vs-spot;
                    # require the perp-relative basis to clear as well (the leg actually traded)
                    b_p = (F_sig / P_sig - 1) * 365 / dte
                    if b_p < -(tau_b + buffer):
                        arm, edge = "backwardation", -b_p - tau_b
                if arm is None:
                    continue
                if best is None or edge > best[0]:
                    best = (edge, c, arm, b_t, dte, tau_c if arm == "contango" else tau_b)
            if best is not None:
                audit["entry_signal_days"] += 1
                edge, c, arm, b_t, dte, tau = best
                x_t = t + lag_h * HOUR
                if lag_h == 0:
                    F_x = c["d_close"].get(t)
                    L_x = P.spot_mark(t) if arm == "contango" else P.perp_mark(t)
                else:
                    F_x = c["h_close"].get(t)
                    L_x = P.spot_h_close.get(t) if arm == "contango" else P.perp_h_close.get(t)
                if F_x is None or L_x is None:
                    audit["exec_missing_fallback"] += 1
                else:
                    if x_t <= t and lag_h > 0:
                        audit["causal_violations"] += 1
                    q = 1.0 / L_x                       # $1 notional on the spot/perp leg
                    cs_, cf_, cp_ = scenario_costs(P, sc, c)
                    cost = q * L_x * (cs_ if arm == "contango" else cp_) + q * F_x * cf_
                    pnl[t + DAY] -= cost
                    pos = dict(c=c, arm=arm, q=q, F0=F_x, L0=L_x, prev_F=F_x, prev_L=L_x, prev_t=x_t,
                               entry_t=x_t, b_entry=b_t, dte_entry=dte, tau_entry=tau, gross_acc=0.0,
                               cost=cost, funding=0.0, mae=0.0)
        t += DAY
    # open position at the end of the span: mark-to-market P&L is already in `pnl`; the trade is
    # NOT in `trades` (it has no exit).  Reported separately.
    open_pos = None
    if pos is not None:
        open_pos = dict(sym=pos["c"]["sym"], arm=pos["arm"], entry_t=pos["entry_t"],
                        unrealised=pos["gross_acc"] + pos["funding"] - pos["cost"])
    audit["open_position_at_end"] = open_pos
    idx = np.arange(START_MS + DAY, END_MS + DAY + 1, DAY)
    s = pd.Series([pnl.get(int(i), 0.0) for i in idx], index=idx, dtype=float)
    return s, trades, audit


# --------------------------------------------------------------------------- statistics
def sharpe(r: np.ndarray, ppy: float = 365.0) -> float:
    r = np.asarray(r, float)
    if r.size < 2 or r.std(ddof=1) == 0:
        return float("nan")
    return float(r.mean() / r.std(ddof=1) * math.sqrt(ppy))


def pf(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    pos_, neg_ = x[x > 0].sum(), -x[x < 0].sum()
    if neg_ == 0:
        return float("inf") if pos_ > 0 else float("nan")
    return float(pos_ / neg_)


PF_CAP = 1e6


def _pct(a: np.ndarray, p: float) -> float:
    """Percentile with +inf PFs (no losing element in a resample) handled explicitly: they are
    capped at PF_CAP so that interpolation never produces inf-inf = nan; a result >= PF_CAP is
    reported as inf."""
    a = np.asarray(a, float)
    a = np.where(np.isinf(a), PF_CAP, a)
    v = float(np.nanpercentile(a, p))
    return float("inf") if v >= PF_CAP else v


def block_bootstrap(r: np.ndarray, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED) -> dict:
    r = np.asarray(r, float)
    n = r.size
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / L))
    sh, pfs = np.empty(B), np.empty(B)
    for b in range(B):
        starts = rng.integers(0, max(1, n - L + 1), size=nb)
        idx = (starts[:, None] + np.arange(L)[None, :]).ravel()[:n]
        x = r[idx]
        sh[b] = sharpe(x)
        pfs[b] = pf(x)
    return dict(sharpe_point=sharpe(r), sharpe_lo=float(np.nanpercentile(sh, 2.5)),
                sharpe_hi=float(np.nanpercentile(sh, 97.5)),
                pf_daily_point=pf(r), pf_daily_lo=_pct(pfs, 2.5),
                pf_daily_hi=_pct(pfs, 97.5), n=int(n), L=L, B=B)


def trade_clusters(trades: list[dict]) -> list[list[int]]:
    """Group trades whose holding intervals overlap in calendar time (across assets) -- the
    dependence unit for the trade-level bootstrap."""
    iv = sorted(range(len(trades)), key=lambda i: trades[i]["entry_t"])
    clusters, cur, cur_end = [], [], None
    for i in iv:
        a, b = trades[i]["entry_t"], trades[i]["exit_t"]
        if cur and a <= cur_end:
            cur.append(i)
            cur_end = max(cur_end, b)
        else:
            if cur:
                clusters.append(cur)
            cur, cur_end = [i], b
    if cur:
        clusters.append(cur)
    return clusters


def cluster_bootstrap_pf(trades: list[dict], B: int = BOOT_B, seed: int = SEED) -> dict:
    nets = np.array([tr["net"] for tr in trades], float)
    if nets.size == 0:
        return dict(pf_point=float("nan"), pf_lo=float("nan"), pf_hi=float("nan"), n_trades=0, n_clusters=0)
    cl = trade_clusters(trades)
    rng = np.random.default_rng(seed + 1)
    out = np.empty(B)
    for b in range(B):
        pick = rng.integers(0, len(cl), size=len(cl))
        x = np.concatenate([nets[cl[k]] for k in pick])
        out[b] = pf(x)
    return dict(pf_point=pf(nets), pf_lo=_pct(out, 2.5),
                pf_hi=_pct(out, 97.5), n_trades=int(nets.size), n_clusters=len(cl))


def gate(daily: np.ndarray, trades: list[dict], L: int = BOOT_L) -> dict:
    bb = block_bootstrap(daily, L=L)
    tb = cluster_bootstrap_pf(trades)
    g = dict(**bb, **tb)
    g["gate_sharpe"] = bool(bb["sharpe_lo"] > 0)
    g["gate_pf_trade"] = bool(tb["pf_lo"] > 1.0)
    g["gate_pf_daily"] = bool(bb["pf_daily_lo"] > 1.0)
    g["clears"] = bool(g["gate_sharpe"] and g["gate_pf_trade"])
    g["clears_strict"] = bool(g["clears"] and g["gate_pf_daily"])
    return g


def fmt_gate(g: dict, label: str) -> str:
    return (f"{label:44s} Sharpe {g['sharpe_point']:6.2f} CI[{g['sharpe_lo']:6.2f},{g['sharpe_hi']:6.2f}] "
            f"| tradePF {g['pf_point']:6.2f} CI[{g['pf_lo']:5.2f},{g['pf_hi']:6.2f}] n={g['n_trades']:3d}/{g['n_clusters']:2d}cl "
            f"| dailyPF {g['pf_daily_point']:5.2f} CI[{g['pf_daily_lo']:4.2f},{g['pf_daily_hi']:4.2f}] "
            f"| gate4 {'PASS' if g['clears'] else 'FAIL'}{'(strict PASS)' if g['clears_strict'] else ''}")


def by_year(daily: pd.Series, trades: list[dict]) -> dict:
    out = {}
    years = sorted({yr(int(i)) for i in daily.index})
    for y in years:
        m = np.array([yr(int(i)) == y for i in daily.index])
        r = daily.values[m]
        tr = [t for t in trades if t["exit_year"] == y]
        out[y] = dict(net=float(r.sum()), sharpe=sharpe(r), n_days=int(m.sum()),
                      days_in_pos=int((r != 0).sum()), n_trades=len(tr),
                      trade_pf=pf(np.array([t["net"] for t in tr])) if tr else float("nan"),
                      trade_net=float(sum(t["net"] for t in tr)))
    return out


def fmt_years(by: dict) -> str:
    lines = ["  year   net(per $1 notional)  Sharpe   days_in_pos  n_trades  tradePF   trade_net"]
    for y, v in by.items():
        lines.append(f"  {y}   {v['net']*100:8.3f}%           {v['sharpe']:6.2f}   {v['days_in_pos']:4d}/{v['n_days']:3d}"
                     f"     {v['n_trades']:3d}      {v['trade_pf']:6.2f}   {v['trade_net']*100:7.3f}%")
    return "\n".join(lines)


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    log("=" * 110)
    log("DATED-QUARTERLY FUTURES CASH-AND-CARRY CONVERGENCE (dislocation-conditional) -- full-rigor test")
    log(f"run {dt.datetime.now(dt.timezone.utc).isoformat()}  |  span {ts(START_MS)} .. {ts(END_MS)} (decision instants)")
    log("=" * 110)
    imp = measure_live_impact()
    panels = {p: Panel(p) for p in PAIRS}
    for p in PAIRS:
        P = panels[p]
        cur = [s for s, m in imp.items() if s.startswith(p + "_") and isinstance(m, dict) and m.get("contractType") == "CURRENT_QUARTER"]
        v = [imp[s][k] for s in cur for k in ("buy_impact", "sell_impact") if imp[s].get(k) is not None]
        P.impact_fut = float(np.mean(v)) if v else 0.0005
        vs = [imp.get(p + "_spot", {}).get(k) for k in ("buy_impact", "sell_impact")]
        vs = [x for x in vs if x is not None]
        P.impact_spot = float(np.mean(vs)) if vs else 0.0

    # ------------------------------------------------------------------ data + calendar audit
    log("\n[DATA / EXPIRY-CALENDAR AUDIT]  (bug classes: DTE off-by-one at 08:00 UTC, post-settlement price use)")
    audit_rows = []
    for p in PAIRS:
        P = panels[p]
        for c in P.contracts:
            e = dt.datetime.fromtimestamp(c["expiry"] / 1000, dt.timezone.utc)
            conv = None
            if c["last_valid_h"] is not None:
                s8 = P.spot_h_open.get(c["expiry"])           # spot AT 08:00 on delivery day
                if s8:
                    conv = c["last_valid_h_close"] / s8 - 1
            audit_rows.append(dict(sym=c["sym"], expiry=ts(c["expiry"]), weekday=e.strftime("%a"),
                                   listed_h=ts(c["first_h"]), last_valid_h=ts(c["last_valid_h"]) if c["last_valid_h"] else None,
                                   last_valid_is_0700=(c["last_valid_h"] == c["expiry"] - HOUR) if c["last_valid_h"] else None,
                                   zombie_1h=c["zombie_1h"], zombie_1d=c["zombie_1d"],
                                   zombie_unique_closes=c["zombie_1h_unique_closes"], zombie_vol=c["zombie_1h_volume"],
                                   conv_bp=conv * 1e4 if conv is not None else None,
                                   hs_fut_bp=c["hs_fut"] * 1e4, roll_n=c["roll_n"]))
    adf = pd.DataFrame(audit_rows)
    log(adf.to_string(index=False, float_format=lambda x: f"{x:8.2f}"))
    n_fri = int((adf.weekday == "Fri").sum())
    log(f"\n  expiry weekday == Friday: {n_fri}/{len(adf)} | last valid hourly bar opens 07:00 on delivery day: "
        f"{int(adf.last_valid_is_0700.fillna(False).sum())}/{int(adf.last_valid_is_0700.notna().sum())} (live contracts have no delivery yet)")
    zt = adf.zombie_1h.sum()
    log(f"  ZOMBIE post-settlement bars dropped: {int(zt)} hourly / {int(adf.zombie_1d.sum())} daily across {int((adf.zombie_1h>0).sum())} contracts; "
        f"every zombie run has exactly {sorted(set(adf[adf.zombie_1h>0].zombie_unique_closes))} distinct close(s) (frozen at settlement) -- "
        f"had they been used, a 'future' price would have been read after the contract died.")
    cv = adf.conv_bp.dropna()
    log(f"  convergence at the last valid bar vs spot@08:00: median |basis| {np.median(np.abs(cv)):.1f} bp, max {np.abs(cv).max():.1f} bp "
        f"(n={len(cv)}) -- a wrong calendar would show tens/hundreds of bp here.")
    live = json.loads((QDATA / "live_exchangeinfo_quarterlies.json").read_text())["symbols"]
    for s, m in live.items():
        log(f"  live exchangeInfo {s}: deliveryDate {ts(m['deliveryDate'])} == symbol-decoded {ts(expiry_from_symbol(s))}: "
            f"{m['deliveryDate'] == expiry_from_symbol(s)} | onboard {ts(m['onboardDate'])}")
    # DTE at the decision instants around a settlement
    c0 = panels["BTCUSDT"].contracts[12]
    for k in (7, 6, 5, 1, 0):
        tdec = c0["expiry"] - c0["expiry"] % DAY - k * DAY
        log(f"  DTE check {c0['sym']}: decision {ts(tdec)} -> DTE = {(c0['expiry']-tdec)/DAY:.3f} d "
            f"({'EXIT (<=5.5)' if (c0['expiry']-tdec)/DAY <= EXIT_DTE else 'hold'})")
    # listing regime
    log("  listing regime (first hourly bar relative to the PREVIOUS contract's expiry):")
    for p in PAIRS:
        cs = panels[p].contracts
        gaps = [(cs[i]["sym"], (cs[i-1]["expiry"] - cs[i]["first_h"]) / DAY) for i in range(1, len(cs))]
        log(f"    {p}: " + ", ".join(f"{s.split('_')[1]}:{g:+.0f}d" for s, g in gaps))
    log("    (positive = listed N days BEFORE the previous settlement; ~7-10 d through 2023-06, then 182 d = at the previous settlement)")

    # spot 1d vs 1h consistency
    for p in PAIRS:
        P = panels[p]
        diffs = []
        for t, c in P.spot_d.items():
            o = P.spot_h_open.get(t)
            if o:
                diffs.append(abs(o / c - 1))
        log(f"  spot {p}: |1h open at t / 1d close at t - 1| median {np.median(diffs)*1e4:.2f} bp, 99th pct {np.percentile(diffs,99)*1e4:.2f} bp (n={len(diffs)}) -- the two spot sources agree")

    # ------------------------------------------------------------------ cost model
    log("\n[COST MODEL]")
    for k, v in FEE_SOURCES.items():
        log(f"  {k}: {v}")
    for p in PAIRS:
        P = panels[p]
        log(f"  {p}: hs_spot {P.hs_spot*1e4:.2f} bp | hs_perp {P.hs_perp*1e4:.2f} bp | hs_quarterly per-contract median "
            f"{np.median([c['hs_fut'] for c in P.contracts])*1e4:.2f} bp (range {min(c['hs_fut'] for c in P.contracts)*1e4:.2f}.."
            f"{max(c['hs_fut'] for c in P.contracts)*1e4:.2f}) | live USD100k impact: quarterly {P.impact_fut*1e4:.2f} bp, spot {P.impact_spot*1e4:.2f} bp")
    log(f"  live impact record: {json.dumps({k: v for k, v in imp.items() if k != 'measured_utc'})[:600]}")
    log(f"  liquidation fee: {LIQ_FEE*100:.3f}% ({LIQ_FEE_SOURCE[:160]})")
    # size sanity: assumed USD 100k per leg vs the quarterlies' own daily quote volume
    log("  quarterly-contract daily quote volume (valid bars only), median / 10th pct by year, and the USD 100k order as a share of the median:")
    for p in PAIRS:
        vols = []
        for c in panels[p].contracts:
            d = pd.read_csv(QDATA / f"{c['sym']}_1d.csv")
            d = d[d.open_time_ms + DAY <= c["expiry"]]
            vols.append(pd.DataFrame(dict(year=[yr(int(x)) for x in d.open_time_ms], qv=d.quote_volume.values)))
        vv = pd.concat(vols)
        log(f"    {p}: " + " | ".join(f"{y}: ${g.qv.median()/1e6:.1f}M / ${g.qv.quantile(.1)/1e6:.1f}M ({ASSUMED_NOTIONAL_PER_LEG_USDT/g.qv.median()*100:.2f}%)"
                                      for y, g in vv.groupby('year')))
    for k, v in COST_SCENARIOS.items():
        P = panels["BTCUSDT"]
        c = P.contracts[15]
        cs, cf, cp = scenario_costs(P, v, c)
        log(f"  {k:12s} BTC one-way spot {cs*1e4:6.2f} bp | quarterly {cf*1e4:6.2f} bp | perp {cp*1e4:6.2f} bp "
            f"-> contango round trip {2*(cs+cf)*1e4:6.1f} bp = {2*(cs+cf)*365/90*100:.2f}% ann @90 DTE  :: {v['note']}")
    try:
        rc = json.loads(ROLL_CACHE.read_text())
        for p in PAIRS:
            vals = [v for k, v in rc.items() if k.startswith(p + "|") and k[-10:] >= "2021" and v]
            log(f"  cross-check spot hs {p}: independent symbol-year Roll cache 2021-2026 median {np.median(vals)*1e4:.2f} bp vs reused {panels[p].hs_spot*1e4:.2f} bp")
    except Exception as e:  # noqa: BLE001
        log(f"  roll cache cross-check unavailable: {e}")

    # ------------------------------------------------------------------ descriptive basis table
    log("\n[DESCRIPTIVE: annualised basis of the CURRENT quarterly vs spot at the 00:00 UTC decision instants]")
    log("  year  n_days  median raw basis  median b_t(ann)  p25   p75   frac b>tau+buf  frac b<-(tau+buf)   (TYPICAL tau)")
    desc = {}
    for p in PAIRS:
        P = panels[p]
        rows = []
        t = START_MS
        while t <= END_MS:
            live = P.live_contracts(t)
            if live:
                c = live[0]
                F, S = c["d_close"].get(t), P.spot_mark(t)
                if F and S:
                    dte = (c["expiry"] - t) / DAY
                    cs, cf, cp = signal_costs_typical(P, c)
                    b = (F / S - 1) * 365 / dte
                    tau = 2 * (cs + cf) * 365 / dte
                    rows.append((yr(t), F / S - 1, b, b > tau + BUFFER, b < -(2 * (cp + cf) * 365 / dte + BUFFER), dte))
            t += DAY
        df = pd.DataFrame(rows, columns=["year", "raw", "b", "sig_c", "sig_b", "dte"])
        desc[p] = {}
        for y, g in df.groupby("year"):
            desc[p][int(y)] = dict(n=len(g), med_raw=float(g.raw.median()), med_b=float(g.b.median()),
                                   frac_c=float(g.sig_c.mean()), frac_b=float(g.sig_b.mean()))
            log(f"  {p} {y}  {len(g):4d}    {g.raw.median()*100:6.2f}%          {g.b.median()*100:6.2f}%   "
                f"{g.b.quantile(.25)*100:5.2f} {g.b.quantile(.75)*100:5.2f}     {g.sig_c.mean():.2f}            {g.sig_b.mean():.2f}")

    # ------------------------------------------------------------------ PRIMARY
    PRIMARY = dict(buffer=BUFFER, exit_dte=EXIT_DTE, exit_band=EXIT_BAND, lag_h=EXEC_LAG_H, allow_backwardation=ALLOW_BACKWARDATION)
    log("\n" + "=" * 110)
    log(f"PRIMARY ARM: buffer {BUFFER*100:.1f} pp ann, exit DTE <= {EXIT_DTE}, band {EXIT_BAND}*tau, exec lag {EXEC_LAG_H} h, both arms, "
        f"EW BTC+ETH portfolio, {GATE_SCENARIO} costs")
    log("=" * 110)
    results = dict(fee_sources=FEE_SOURCES, cost_scenarios={k: dict(v) for k, v in COST_SCENARIOS.items()},
                   params=PRIMARY, live_impact=imp, calendar_audit=audit_rows, descriptive=desc, arms={})
    scen_out = {}
    for sc_name, sc in COST_SCENARIOS.items():
        per = {}
        for p in PAIRS:
            s, tr, au = run_engine(panels[p], PRIMARY, sc)
            per[p] = (s, tr, au)
        port = sum(per[p][0] for p in PAIRS) / len(PAIRS)
        all_tr = [t for p in PAIRS for t in per[p][1]]
        g = gate(port.values, all_tr)
        scen_out[sc_name] = dict(port=port, per=per, trades=all_tr, gate=g)
        results["arms"][sc_name] = dict(gate=g, by_year=by_year(port, all_tr),
                                        per_asset={p: gate(per[p][0].values, per[p][1]) for p in PAIRS},
                                        audit={p: per[p][2] for p in PAIRS})
        tag = "" if sc_name not in NON_GRADEABLE else "  [NOT GATE-ELIGIBLE]"
        log(fmt_gate(g, f"{sc_name} / EW portfolio") + tag)
        for p in PAIRS:
            log(fmt_gate(results["arms"][sc_name]["per_asset"][p], f"   {sc_name} / {p}"))
    prim = scen_out[GATE_SCENARIO]
    G = prim["gate"]
    trades = prim["trades"]
    port = prim["port"]
    log("\n  audit counters (TYPICAL): " + json.dumps({p: prim["per"][p][2] for p in PAIRS}, default=str))
    log(f"  total net (per $1 notional per asset, EW): {port.sum()*100:.3f}% over {len(port)/365:.2f} yr = "
        f"{port.sum()/(len(port)/365)*100:.3f}% p.a. on 1x notional; on a NO-LEVERAGE 2x capital base "
        f"(spot + fully collateralised short) = {port.sum()/(len(port)/365)*50:.3f}% p.a.  Sharpe/PF are capital-scale invariant.")
    log(f"  days in position: BTC {int((prim['per']['BTCUSDT'][0]!=0).sum())}, ETH {int((prim['per']['ETHUSDT'][0]!=0).sum())} of {len(port)}")

    # trade list
    log("\n[TRADES -- TYPICAL, per $1 notional]")
    log("  pair     contract        arm            entry            exit             DTEin  b_entry  tau_in  hold  gross    cost   funding    net    MAE   reason")
    for tr in sorted(trades, key=lambda x: x["entry_t"]):
        log(f"  {tr['pair']:8s} {tr['sym']:15s} {tr['arm']:13s} {ts(tr['entry_t'])} {ts(tr['exit_t'])} {tr['dte_entry']:5.1f} "
            f"{tr['b_entry']*100:7.2f}% {tr['tau_entry']*100:6.2f}% {tr['hold_days']:4.0f} {tr['gross']*100:7.3f}% {tr['cost']*100:6.3f}% "
            f"{tr['funding']*100:7.3f}% {tr['net']*100:7.3f}% {tr['mae']*100:5.1f}% {tr['reason']}")
    for p in PAIRS:
        op = prim["per"][p][2]["open_position_at_end"]
        if op:
            log(f"  OPEN at span end ({p}): {op['sym']} {op['arm']} since {ts(op['entry_t'])}, unrealised net {op['unrealised']*100:.3f}% "
                f"(its MTM IS in the daily series; not a closed trade)")
    if trades:
        nets = np.array([t["net"] for t in trades])
        log(f"  {len(trades)} closed trades: win rate {np.mean(nets>0):.2f}, mean net {nets.mean()*100:.3f}%, median {np.median(nets)*100:.3f}%, "
            f"min {nets.min()*100:.3f}%, max {nets.max()*100:.3f}%; contango {sum(t['arm']=='contango' for t in trades)}, "
            f"backwardation {sum(t['arm']=='backwardation' for t in trades)}; mean hold {np.mean([t['hold_days'] for t in trades]):.0f} d")
        top = sorted(trades, key=lambda x: -x["net"])[:5]
        log(f"  top-5 trades share of gross positive net: {sum(t['net'] for t in top)/nets[nets>0].sum():.2f}")

    # ------------------------------------------------------------------ OOS by year + fluke
    log("\n[OOS BY CALENDAR YEAR -- TYPICAL, EW portfolio]  (2026 partial to 2026-08-31)")
    byy = results["arms"][GATE_SCENARIO]["by_year"]
    log(fmt_years(byy))
    for p in PAIRS:
        log(f"  {p}:")
        log(fmt_years(by_year(prim["per"][p][0], prim["per"][p][1])))
    best_year = max(byy, key=lambda y: byy[y]["net"])
    m = np.array([yr(int(i)) != best_year for i in port.index])
    fl_tr = [t for t in trades if t["exit_year"] != best_year]
    FL = gate(port.values[m], fl_tr)
    log(f"\n[FLUKE CHECK] drop best year {best_year} (net {byy[best_year]['net']*100:.3f}%):")
    log(fmt_gate(FL, f"   ex-{best_year} / EW portfolio"))
    worst_year = min(byy, key=lambda y: byy[y]["net"])
    log(f"  years with positive net: {sum(v['net']>0 for v in byy.values())}/{len(byy)}; worst year {worst_year} net {byy[worst_year]['net']*100:.3f}%")
    results["fluke"] = dict(best_year=best_year, gate=FL)
    # harder-than-required: drop the best TWO years (both bull-market carry years) -- diagnostic, not the gate
    top2 = sorted(byy, key=lambda y: -byy[y]["net"])[:2]
    m2 = np.array([yr(int(i)) not in top2 for i in port.index])
    FL2 = gate(port.values[m2], [t for t in trades if t["exit_year"] not in top2])
    log(f"  [beyond the gate] drop best TWO years {top2}:")
    log(fmt_gate(FL2, f"   ex-{top2[0]}/{top2[1]} / EW portfolio"))
    results["fluke_two"] = dict(dropped=top2, gate=FL2)
    # rf-adjusted by-year excess (a cash-and-carry competes with the USDT risk-free rate) -- diagnostic
    log("\n[RF-ADJUSTED BY-YEAR EXCESS -- diagnostic; the gate uses rf = 0 like every other candidate in this thread]")
    log("  year   net 1x    excess@2%  @4%   @5%   |  net 2x(no-lev)  excess@2%  @4%   @5%")
    rf_tab = {}
    for y, v in byy.items():
        frac = v["n_days"] / 365
        row = [v["net"]] + [v["net"] - rf * frac for rf in (0.02, 0.04, 0.05)] + [v["net"] / 2] + [v["net"] / 2 - rf * frac for rf in (0.02, 0.04, 0.05)]
        rf_tab[y] = row
        log(f"  {y}  {row[0]*100:6.2f}%   {row[1]*100:6.2f}% {row[2]*100:6.2f}% {row[3]*100:6.2f}%  |   {row[4]*100:6.2f}%       {row[5]*100:6.2f}% {row[6]*100:6.2f}% {row[7]*100:6.2f}%")
    for k, rf in ((2, 0.04), (3, 0.05), (6, 0.04), (7, 0.05)):
        cap = "1x" if k < 4 else "2x"
        log(f"  years beating rf {rf*100:.0f}% on {cap} capital: {sum(r[k] > 0 for r in rf_tab.values())}/{len(rf_tab)}")
    results["rf_by_year"] = {str(k): v for k, v in rf_tab.items()}

    # ------------------------------------------------------------------ block-length sensitivity
    log("\n[BOOTSTRAP BLOCK-LENGTH SENSITIVITY -- TYPICAL]")
    results["block_sens"] = {}
    for L in (BOOT_L,) + BOOT_L_ALT:
        bb = block_bootstrap(port.values, L=L)
        results["block_sens"][L] = bb
        log(f"  L={L:3d}: Sharpe {bb['sharpe_point']:.2f} CI[{bb['sharpe_lo']:.2f},{bb['sharpe_hi']:.2f}] dailyPF {bb['pf_daily_point']:.3f} CI[{bb['pf_daily_lo']:.3f},{bb['pf_daily_hi']:.3f}]")

    # ------------------------------------------------------------------ decomposition + variants
    log("\n[VARIANTS -- TYPICAL costs; none of these is the gate]")
    variants = {
        "contango-only": dict(PRIMARY, allow_backwardation=False),
        "same-instant exec (lag 0)": dict(PRIMARY, lag_h=0),
        "two-nearest contract (Chi et al.)": dict(PRIMARY, two_nearest=True),
        "hold to delivery (+0.05% settlement fee)": dict(PRIMARY, hold_to_delivery=True),
        f"1x USDT collateral: liquidated at +{LIQ_THRESHOLD*100:.0f}% (+{LIQ_FEE*100:.2f}% liq fee)": dict(PRIMARY, liq_threshold=LIQ_THRESHOLD),
    }
    results["variants"] = {}
    for name, prm in variants.items():
        per = {p: run_engine(panels[p], prm, COST_SCENARIOS["TYPICAL"]) for p in PAIRS}
        pv = sum(per[p][0] for p in PAIRS) / len(PAIRS)
        tv = [t for p in PAIRS for t in per[p][1]]
        gv = gate(pv.values, tv)
        results["variants"][name] = dict(gate=gv, by_year=by_year(pv, tv))
        log(fmt_gate(gv, f"   {name}"))
        if "liquidat" in name:
            lq = [t for t in tv if t["reason"] == "liquidation"]
            log(f"      liquidations: {len(lq)} -> " + "; ".join(f"{t['sym']} {ts(t['entry_t'])[:10]} net {t['net']*100:+.2f}%" for t in lq) +
                f" | total net {pv.sum()*100:.3f}% vs primary {port.sum()*100:.3f}% (multi-assets mode launched 2021-Q3-Q4; before that the "
                f"spot leg could NOT collateralise a USDS-M short, so the 2021 liquidations are the realistic case for that year)")
    bw = [t for t in trades if t["arm"] == "backwardation"]
    if bw:
        log(f"  backwardation-arm trades alone: n={len(bw)}, net sum {sum(t['net'] for t in bw)*100:.3f}%, funding sum {sum(t['funding'] for t in bw)*100:.3f}%")

    # ------------------------------------------------------------------ parameter grid (cherry-pick check)
    log("\n[PARAMETER GRID -- cherry-picked-cell check, TYPICAL, EW portfolio]  (primary cell marked *)")
    grid = []
    for buf in (0.0, 0.005, 0.01, 0.02, 0.04):
        for xd in (5.5, 2.5, 1.5):
            for xb in (0.25, 0.0):
                prm = dict(PRIMARY, buffer=buf, exit_dte=xd, exit_band=xb)
                per = {p: run_engine(panels[p], prm, COST_SCENARIOS["TYPICAL"]) for p in PAIRS}
                pv = sum(per[p][0] for p in PAIRS) / len(PAIRS)
                tv = [t for p in PAIRS for t in per[p][1]]
                nets = np.array([t["net"] for t in tv]) if tv else np.array([])
                grid.append(dict(buffer=buf, exit_dte=xd, exit_band=xb, sharpe=sharpe(pv.values), net=float(pv.sum()),
                                 n_trades=len(tv), trade_pf=pf(nets) if tv else float("nan"),
                                 primary=(buf == BUFFER and xd == EXIT_DTE and xb == EXIT_BAND)))
    gdf = pd.DataFrame(grid).sort_values("sharpe", ascending=False).reset_index(drop=True)
    rank = int(gdf.index[gdf.primary][0]) + 1
    for r in gdf.itertuples():
        log(f"  {'*' if r.primary else ' '} buffer {r.buffer*100:4.1f}pp exitDTE {r.exit_dte:3.1f} band {r.exit_band:4.2f}: Sharpe {r.sharpe:6.2f} net {r.net*100:7.3f}% "
            f"n={r.n_trades:3d} tradePF {r.trade_pf:6.2f}")
    log(f"  primary cell rank by Sharpe: {rank}/{len(gdf)}  (sign of a cherry-picked cell would be rank 1 with a steep fall-off)")
    results["grid"] = grid
    results["grid_primary_rank"] = rank

    # ------------------------------------------------------------------ bug-class checks
    log("\n[BUG-CLASS CHECKS]")
    checks = {}
    # [A] look-ahead: structural + anti-causal probe
    viol = sum(prim["per"][p][2]["causal_violations"] for p in PAIRS)
    ok_exec = all(t["exit_t"] > t["entry_t"] for t in trades)
    peek_out = {}
    for k in (1, 3):
        per = {p: run_engine(panels[p], PRIMARY, COST_SCENARIOS["TYPICAL"], peek=k) for p in PAIRS}
        pv = sum(per[p][0] for p in PAIRS) / len(PAIRS)
        peek_out[k] = dict(sharpe=sharpe(pv.values), net=float(pv.sum()), n=sum(len(per[p][1]) for p in PAIRS))
    log(f"  [A] look-ahead: execution-after-decision violations = {viol}; every exit_t > entry_t: {ok_exec}; signal inputs are the "
        f"23:59:59.999 closes of the bar ending AT the decision instant (close_time < t by construction) and execution is the 01:00 close.")
    log(f"      anti-causal probe (signal peeks k days AHEAD -- deliberately wrong): " +
        "; ".join(f"k={k}: Sharpe {v['sharpe']:.2f} net {v['net']*100:.3f}% n={v['n']}" for k, v in peek_out.items()) +
        f"  vs causal Sharpe {G['sharpe_point']:.2f} net {port.sum()*100:.3f}%  (a slow carry signal barely moves under a 1-3 d peek; "
        f"the probe shows the harness IS sensitive to the signal timing rather than proving anything about leakage).")
    checks["lookahead"] = dict(violations=viol, exit_after_entry=ok_exec, peek=peek_out)
    # [B] roll-stitch contamination
    stitch = {}
    for p in PAIRS:
        st = pd.read_csv(QDATA / f"{p}_stitched_CURRENT_QUARTER_1d.csv")
        st_close = {int(r.open_time_ms) + DAY: float(r.close) for r in st.itertuples()}
        st_open = {int(r.open_time_ms): float(r.open) for r in st.itertuples()}
        P = panels[p]
        mism, fake = 0, []
        for c in P.contracts:
            e = c["expiry"]
            day0 = e - e % DAY                       # 00:00 of settlement day
            o = st_open.get(day0)
            cl = st_close.get(day0 + DAY)
            if o and cl:
                nxt = [x for x in P.contracts if x["first_h"] <= day0 + DAY and x["expiry"] > e]
                if nxt:
                    n0 = nxt[0]
                    f_old_0700 = c["last_valid_h_close"]
                    f_new_0800 = n0["h_open"].get(e)
                    if f_old_0700 and f_new_0800:
                        fake.append(f_new_0800 / f_old_0700 - 1)
                        mism += 1
        # days where the stitched close differs from my current-contract close
        ndiff, n = 0, 0
        t = START_MS
        while t <= END_MS:
            lv = P.live_contracts(t)
            if lv and lv[0]["d_close"].get(t) and st_close.get(t):
                n += 1
                if abs(lv[0]["d_close"][t] / st_close[t] - 1) > 1e-9:
                    ndiff += 1
            t += DAY
        stitch[p] = dict(roll_days=mism, fake_jump_bp=[x * 1e4 for x in fake], sum_fake_jump_pct=float(np.sum(fake)) * 100,
                         stitched_vs_percontract_mismatch_days=ndiff, days_compared=n)
        log(f"  [B] roll-stitch {p}: stitched CURRENT_QUARTER 1d close == my current-contract close on {n-ndiff}/{n} decision days "
            f"({ndiff} mismatches, all on settlement days when the stitched bar switches contract at 08:00); the stitched series' "
            f"08:00 contract switch would inject a fake jump on {mism} roll days: median {np.median(fake)*1e4:+.0f} bp, "
            f"max {np.max(fake)*1e4:+.0f} bp, sum {np.sum(fake)*100:+.2f}% -- a SHORT-future P&L built on the stitched series would "
            f"have booked minus that.  Per-contract construction: zero exposure to it (never holds across a settlement).")
    checks["roll_stitch"] = stitch
    # [C] DTE off-by-one: is any trade exited with dte_exit < 0 or entered with DTE <= exit? any exit_t >= expiry?
    exp_map = {c["sym"]: c["expiry"] for p in PAIRS for c in panels[p].contracts}
    late = [t for t in trades if t["exit_t"] > exp_map[t["sym"]]]
    early_ok = all(t["dte_entry"] > EXIT_DTE for t in trades)
    log(f"  [C] DTE/settlement: trades exiting AFTER their contract's 08:00 UTC settlement = {len(late)}; all entries have DTE > {EXIT_DTE}: {early_ok}; "
        f"min dte_exit among roll-point exits = {min([t['dte_exit'] for t in trades if t['reason']=='roll_point'] or [float('nan')]):.3f} d "
        f"(Sunday 00:00 -> Friday 08:00 = 5.333 d; a 00:00-anchored calendar would print 5.000/6.000 here).")
    checks["dte"] = dict(late_exits=len(late), entries_above_exit_dte=early_ok)
    # [D] cost sign + monotonicity + funding sign
    cost_ok = all(t["cost"] > 0 and t["net"] <= t["gross"] + t["funding"] for t in trades)
    mono = (scen_out["OPTIMISTIC"]["port"].sum() >= scen_out["TYPICAL"]["port"].sum() >= scen_out["PESSIMISTIC"]["port"].sum())
    zc = scen_out["ZERO_COST"]["port"].sum()
    log(f"  [D] cost sign: every trade has cost > 0 and net <= gross+funding: {cost_ok}; OPTIMISTIC >= TYPICAL >= PESSIMISTIC total net: {mono} "
        f"({scen_out['OPTIMISTIC']['port'].sum()*100:.3f}% >= {port.sum()*100:.3f}% >= {scen_out['PESSIMISTIC']['port'].sum()*100:.3f}%); "
        f"ZERO_COST total {zc*100:.3f}% -> costs consume {(1-port.sum()/zc)*100 if zc else float('nan'):.0f}% of the gross edge.")
    # funding sign unit test: 2021-Q1 BTC (positive funding) -- a short perp must ACCRUE positive funding
    P = panels["BTCUSDT"]
    a, b = int(dt.datetime(2021, 2, 1, tzinfo=dt.timezone.utc).timestamp() * 1000), int(dt.datetime(2021, 4, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    fl = P.funding_between(a, b)
    q = 1.0 / P.perp_h_open[fl[0][0]]
    acc = sum(r * q * P.perp_h_open.get(f, P.perp_h_open[fl[0][0]]) for f, r in fl)
    log(f"  [D] funding sign: 2021-02..03 BTC, {len(fl)} settlements, mean rate {np.mean([r for _, r in fl])*1e4:.1f} bp/8h (>0, longs pay): "
        f"a $1 SHORT perp accrues {acc*100:+.2f}% -> positive, i.e. the short RECEIVES when rate>0 (Binance convention). "
        f"Settlement grid: {sum(1 for f,_ in fl if f % (8*HOUR) == 0)}/{len(fl)} on the 00/08/16 UTC grid.")
    checks["cost_sign"] = dict(all_trades_cost_positive=cost_ok, scenario_monotone=bool(mono), funding_unit_test_pct=acc * 100)
    # [E] post-settlement price use: assert no used bar beyond expiry (structural) + count dropped
    used_after = 0
    for p in PAIRS:
        for c in panels[p].contracts:
            used_after += sum(1 for k in c["d_close"] if k > c["expiry"]) + sum(1 for k in c["h_close"] if k + HOUR > c["expiry"])
    log(f"  [E] post-settlement price use: bars retained beyond a contract's settlement = {used_after} (must be 0); zombie bars dropped = {int(zt)} hourly.")
    checks["post_settlement"] = dict(retained_beyond_expiry=used_after, zombie_dropped_1h=int(zt))
    # [G] P&L identity
    idd = max(abs(t["gross"] - t["gross_identity"]) for t in trades) if trades else 0.0
    log(f"  [G] P&L identity: max |sum of daily MTM segments - q*((L1-L0)-(F1-F0))| over trades = {idd:.2e} (independent closed-form recomputation).")
    checks["pnl_identity_max_abs_diff"] = idd
    # [H] margin excursion
    if trades:
        mae = np.array([t["mae"] for t in trades])
        log(f"  [H] margin excursion on the SHORT leg (F_t/F0-1 max within trade): median {np.median(mae)*100:.1f}%, max {mae.max()*100:.1f}%; "
            f"trades > 50% (top-up territory on a 1x-collateralised short): {int((mae>0.5).sum())}; > 90% (liquidation on 1x): {int((mae>0.9).sum())}. "
            f"No liquidation is modelled; the spot leg is the natural collateral (multi-asset mode) -- disclosed, not charged.")
        checks["margin"] = dict(median_mae=float(np.median(mae)), max_mae=float(mae.max()), n_gt_50=int((mae > 0.5).sum()), n_gt_90=int((mae > 0.9).sum()))
    # [F] cherry-pick
    log(f"  [F] cherry-picked window/cell: full 2021-02..2026-08 span, both assets in the gate, no ex-post asset drop; grid rank {rank}/{len(gdf)}; by-year above.")

    # ------------------------------------------------------------------ [I] MANDATORY redundancy check vs perp funding carry
    log("\n[I] REDUNDANCY CHECK vs the rejected Delta-Neutral Perpetual Funding Carry (same dates, same accounting)")
    red = {}
    for p in PAIRS:
        P = panels[p]
        idx = prim["per"][p][0].index
        fc = []
        for t in idx:
            t = int(t)
            S1, S0 = P.spot_mark(t), P.spot_mark(t - DAY)
            P1, P0 = P.perp_mark(t), P.perp_mark(t - DAY)
            if None in (S1, S0, P1, P0):
                fc.append(np.nan)
                continue
            q = 1.0 / S0
            v = q * ((S1 - S0) - (P1 - P0))
            for f_ms, rate in P.funding_between(t - DAY, t):
                v += rate * q * (P.perp_h_open.get(f_ms) or P1)
            fc.append(v)
        fc = pd.Series(fc, index=idx)
        qs = prim["per"][p][0]
        inpos = qs != 0
        rho_daily = float(np.corrcoef(qs[inpos & fc.notna()], fc[inpos & fc.notna()])[0, 1]) if inpos.sum() > 10 else float("nan")
        # monthly
        ym = pd.Series([f"{yr(int(i))}-{dt.datetime.fromtimestamp(int(i)/1000, dt.timezone.utc).month:02d}" for i in idx], index=idx)
        qm = qs.groupby(ym.values).sum()
        fm = fc.groupby(ym.values).sum()
        keep = (qm != 0) & fm.notna()
        rho_month = float(np.corrcoef(qm[keep], fm[keep])[0, 1]) if keep.sum() > 5 else float("nan")
        # funding carry restricted to the SAME in-position windows
        fc_same = fc.where(inpos, 0.0).fillna(0.0)
        # signal-level: b_t vs trailing-30d annualised funding
        bt, fa = [], []
        t = START_MS
        while t <= END_MS:
            lv = P.live_contracts(t)
            if lv:
                c = lv[0]
                F, S = c["d_close"].get(t), P.spot_mark(t)
                if F and S:
                    fl_ = P.funding_between(t - 30 * DAY, t)
                    if len(fl_) >= 60:
                        bt.append((F / S - 1) * 365 / ((c["expiry"] - t) / DAY))
                        fa.append(np.mean([r for _, r in fl_]) * 3 * 365)
            t += DAY
        rho_sig = float(np.corrcoef(bt, fa)[0, 1])
        red[p] = dict(rho_daily_inpos=rho_daily, rho_monthly=rho_month, rho_signal_vs_trailing_funding=rho_sig,
                      funding_carry_same_windows_sharpe=sharpe(fc_same.values), funding_carry_same_windows_net=float(fc_same.sum()),
                      quarterly_sharpe=sharpe(qs.values), quarterly_net=float(qs.sum()),
                      funding_carry_alwayson_sharpe=sharpe(fc.dropna().values), funding_carry_alwayson_net=float(fc.dropna().sum()))
        log(f"  {p}: corr(daily P&L, funding-carry daily P&L) on in-position days = {rho_daily:+.3f} | monthly = {rho_month:+.3f} | "
            f"corr(b_t, trailing-30d annualised funding) = {rho_sig:+.3f}")
        log(f"       funding carry run on the SAME windows: net {fc_same.sum()*100:+.3f}% Sharpe {sharpe(fc_same.values):.2f}  vs quarterly net {qs.sum()*100:+.3f}% "
            f"Sharpe {sharpe(qs.values):.2f}; always-on funding carry (gross, no costs): net {fc.dropna().sum()*100:+.3f}% Sharpe {sharpe(fc.dropna().values):.2f}")
    rho_max = max(abs(v["rho_daily_inpos"]) for v in red.values())
    rho_m_max = max(abs(v["rho_monthly"]) for v in red.values())
    equivalent = bool(rho_max > 0.8 or rho_m_max > 0.8)
    log(f"  verdict: max |rho| daily {rho_max:.3f}, monthly {rho_m_max:.3f} -> {'MECHANISTICALLY EQUIVALENT to funding carry (|rho|>0.8)' if equivalent else 'DISTINCT P&L stream (|rho| <= 0.8)'}"
        f"; the SIGNALS are correlated (both are leveraged-long-demand gauges) but the quarterly P&L is the locked term-structure "
        f"convergence, the funding P&L the open-ended 8h stream.")
    red["equivalent_to_funding_carry"] = equivalent
    checks["redundancy"] = red

    # ------------------------------------------------------------------ rf sensitivity (non-gate)
    log("\n[RISK-FREE SENSITIVITY -- non-gate; a cash-and-carry competes with the USDT risk-free rate]")
    for rf in (0.0, 0.02, 0.04):
        for cap in (1, 2):
            r = port.values / cap - rf / 365
            log(f"  rf {rf*100:.0f}% on {cap}x capital: ann. excess return {r.mean()*365*100:+.2f}%, Sharpe {sharpe(r):.2f}")

    # ------------------------------------------------------------------ verdict
    log("\n" + "=" * 110)
    clears = bool(G["clears"] and FL["clears"])
    clears_strict = bool(G["clears_strict"] and FL["clears_strict"])
    log(f"VERDICT (pre-registered gate, TYPICAL, EW BTC+ETH, 1h exec lag):")
    log(f"  gate 4 full sample: Sharpe CI low {G['sharpe_lo']:.2f} > 0 -> {G['gate_sharpe']}; trade-PF CI low {G['pf_lo']:.2f} > 1 -> {G['gate_pf_trade']}; "
        f"daily-PF CI low {G['pf_daily_lo']:.3f} > 1 -> {G['gate_pf_daily']}")
    log(f"  gate 5 ex-{best_year}:   Sharpe CI low {FL['sharpe_lo']:.2f} > 0 -> {FL['gate_sharpe']}; trade-PF CI low {FL['pf_lo']:.2f} > 1 -> {FL['gate_pf_trade']}; "
        f"daily-PF CI low {FL['pf_daily_lo']:.3f} > 1 -> {FL['gate_pf_daily']}")
    log(f"  CLEARS BAR (Sharpe + trade-PF, full + fluke): {clears}   | strict reading incl. daily-MTM PF: {clears_strict}")
    log(f"  redundancy vs funding carry: {'EQUIVALENT' if equivalent else 'distinct'} (max |rho| {max(rho_max, rho_m_max):.3f})")
    log(f"  PESSIMISTIC arm clears: {scen_out['PESSIMISTIC']['gate']['clears']}; OPTIMISTIC clears: {scen_out['OPTIMISTIC']['gate']['clears']}")
    log(f"elapsed {time.time()-t0:.0f}s")
    results["verdict"] = dict(clears_bar=clears, clears_strict=clears_strict, gate_full=G, gate_fluke=FL, best_year=best_year,
                              redundancy_equivalent=equivalent, pessimistic_clears=scen_out["PESSIMISTIC"]["gate"]["clears"],
                              optimistic_clears=scen_out["OPTIMISTIC"]["gate"]["clears"])
    results["checks"] = checks
    results["trades_typical"] = trades
    port.rename("ew_portfolio_daily_net").to_csv(RES / "daily_pnl_typical_ew.csv", header=True)
    pd.DataFrame(trades).to_csv(RES / "trades_typical.csv", index=False)

    def conv(o):
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (pd.Series, pd.DataFrame)):
            return None
        if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
            return str(o)
        return str(o)
    (RES / "results.json").write_text(json.dumps(results, indent=1, default=conv))
    LOGF.write_text("\n".join(_log_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
