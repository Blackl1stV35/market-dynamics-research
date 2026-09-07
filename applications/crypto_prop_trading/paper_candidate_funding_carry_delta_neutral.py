"""Delta-Neutral Perpetual Funding Carry -- full-rigor empirical test.

CANDIDATE
---------
Angle:      perpetual funding-rate / cash-and-carry basis trade.
Mechanism:  perpetual longs structurally outnumber shorts in crypto, so the funding
            mechanism pays a persistent risk premium to whoever holds the
            delta-neutral short-perp / long-spot book and absorbs leveraged long demand.
Sources:    Werapun, Karode, Suaboot, Arpornthip & Sangiamkul (2025), "Exploring Risk and
            Return Profiles of Funding Rate Arbitrage on CEX and DEX", Blockchain: Research
            and Applications 100354  (delta-neutral ALWAYS-ON construction);
            DolphinDB practitioner write-up (explicit +/-0.03 % threshold variant).
            BOTH SOURCES WERE PAYWALLED/403 TO THE SURVEY.  Their numeric headline claims
            (115.9 %/6mo; 4.4 % ann.) are UNVERIFIED, are NOT targets, and are never
            compared against below.  Only the *construction* is taken from them, and the
            construction is unambiguous.

WHY THIS IS NOT A RE-DERIVATION OF problem7_statarb_perpbasis's NO-GO
--------------------------------------------------------------------
`applications/problem7_statarb_perpbasis` traded the basis INCREMENT with a Bertram
double-threshold OU mean-reversion policy.  Its binding constraint was c = c_tilde / s,
i.e. the round trip is paid PER REVERSAL against a basis sd of 11-23 bp with a cheapest
round trip of 18.6 bp -- cost scales with reversal count, so the design died in the screen.
Funding carry pays the round trip ONCE per funding REGIME and then accrues 3 payments/day
for the entire holding window: cost amortises over TIME, not over reversals.  Different
mechanism (income / risk-premium harvest, not mean reversion), different cost geometry.
That thread's NO-GO is neither contradicted nor re-derived here.

CODE REUSE (explicit)
---------------------
REUSED VERBATIM (as data, not re-run): the measured cost model
  applications/problem7_statarb_perpbasis/results/cost_model.json
  -- Binance VIP-0 published fee rates + Roll(1984) half-spread estimates per leg per
     symbol, with a half-tick floor, and its optimistic/typical/pessimistic c_tilde arms.
  Its fee constants were RE-VERIFIED against Binance's currently published schedule on
  2026-09-07 (see FEE_VERIFICATION below).
REUSED IN SPIRIT, REWRITTEN HERE: the aligned-hourly-panel loader (problem7's lib.load
  intersects the two legs on open_time_ms).  Rewritten because this test additionally
  needs bar OPEN prices (perp mark at the funding timestamp) and a settlement->bar index
  map, which lib.load does not build.
BUILT FRESH: everything else -- signal, position/settlement engine, funding accounting,
  cost accounting, carry-vs-convergence decomposition, block bootstrap, OOS split,
  fluke check, bug-class harness, placebo controls.

AUDIT + EXTENSION PASS (2026-09-07, second pass over this same file)
-------------------------------------------------------------------
The engine was re-read line by line and independently cross-checked before being trusted.
What that pass changed:
  * DATA PROVENANCE, newly verified: the local funding CSVs were compared ROW-EXACT against
    Binance's live public /fapi/v1/fundingRate endpoint over four windows spanning the bull,
    bear and flat regimes (BTCUSDT 2021Q1 + 2025Q1, XRPUSDT 2024Q1, BNBUSDT 2022 H2).
    1086/1086 overlapping settlements matched to 0.000e+00 absolute difference.  Check [Q].
  * BORROW COST, newly sourced: the previous pass concluded Binance's margin interest
    schedule was un-sourceable and therefore demoted every short-spot construction to a
    non-gate-eligible "upper bound".  That was wrong -- Binance publishes the whole VIP
    borrow table on an unauthenticated endpoint (see BORROW_SOURCE).  Real VIP-0 rates are
    now charged on the short-spot leg and the both-sides variants are GATE-ELIGIBLE.
  * INDEPENDENT P&L RE-DERIVATION, new: check [O] recomputes the ENTIRE per-interval P&L
    (funding + basis + costs + borrow, not just the funding leg) with a separate vectorised
    implementation that shares no code path with run_engine, and asserts agreement to 1e-12.
  * CHURN DIAGNOSTIC, new: check [P] asks whether the loss is an artifact of the specified
    rule's exit condition by re-running with a decoupled (hysteresis) exit.  Explicitly
    EXPLORATORY and NOT gate-eligible -- reported so a negative verdict cannot be blamed on
    an unnecessarily churny reading of the rule.
  * Interval P&L is now stamped with the timestamp of the settlement it is PAID at
    (ft[k+1]), not the one that produced the signal (ft[k]); this only moves calendar-year
    boundaries by one 8 h interval but it is the correct label.
Nothing in the audit changed the verdict's direction; the extensions all push in the
strategy's FAVOUR (a cheaper, now-eligible short side and a churn-free variant) and it still
fails.

RIGOR GATE  (identical to the sibling FX project's; CONFIRMED-eligible only if ALL hold)
---------------------------------------------------------------------------------------
1. strictly causal: a funding rate printed at settlement k may only drive a position
   entered at or after k.  Enforced structurally (execution at the CLOSE of the hourly bar
   whose OPEN is the settlement instant) and asserted at run time.
2. full available real-data span, real costs applied, no cost-free headline.
3. OOS by calendar year (2021..2026; 2026 partial through 2026-07-31).
4. 95 % moving-block-bootstrap CI on annualised Sharpe AND profit factor; BOTH lower
   bounds must exclude breakeven (Sharpe CI low > 0, PF CI low > 1.0).
5. fluke-window check: drop the single best calendar year, must still clear gate 4.
6. explicit bug-class checks (funding sign, funding off-by-one, cost sign, short-spot
   borrow, crash-window / crash-compensation, cherry-picked window).

Run:  python paper_candidate_funding_carry_delta_neutral.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto_perpbasis"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_funding_carry"
RES.mkdir(exist_ok=True)

# --------------------------------------------------------------------------- config
CARRY_SYMS = ["BTCUSDT", "ETHUSDT", "DOGEUSDT", "XRPUSDT",
              "FILUSDT", "THETAUSDT", "KNCUSDT"]
PLACEBO_SYMS = ["SOLUSDT", "BNBUSDT"]          # negative / ~zero mean carry -- see below
ALL_SYMS = CARRY_SYMS + PLACEBO_SYMS

THRESH = 0.0003            # +/- 3 bp per 8 h, DolphinDB variant
BOOT_B = 5000
BOOT_L = 90                # 90 settlements = 30 days, moving-block length (primary)
BOOT_L_ALT = (30, 180)     # sensitivity
SEED = 20260907
HOUR_MS = 3_600_000

# Binance fee schedule RE-VERIFIED 2026-09-07 (today) against the exchange's own pages.
FEE_VERIFICATION = {
    "checked_utc": "2026-09-07",
    "spot_vip0_maker_taker": "0.100% / 0.100%",
    "spot_vip0_source": "https://www.binance.com/en/fee/schedule  (fetched 2026-09-07: "
                        "'Maker / Taker: 0.100% / 0.100%', BNB 25% off -> 0.07500%/0.07500%)",
    "usdm_futures_vip0_maker_taker": "0.0200% / 0.0500%",
    "usdm_futures_vip0_source": "https://www.binance.com/en/fee/futureFee returned a "
                                "login-gated empty table on 2026-09-07; rate confirmed as "
                                "0.0200%/0.0500% for VIP0 via web search of current (2026) "
                                "published summaries AND by Binance's own fee FAQ "
                                "(https://www.binance.com/en/support/faq/detail/360033544231) "
                                "which computes its worked examples at 0.02% maker / 0.05% "
                                "taker.  DISCLOSED as a secondary-source confirmation, not a "
                                "direct scrape of the gated table.",
    "bnb_discount": "25% spot / 10% USDM futures",
    "agreement_with_reused_cost_model": "IDENTICAL to the constants baked into "
                                        "problem7_statarb_perpbasis/cost_model.py on "
                                        "2026-08-06 -- no drift in 1 month, model reused as-is.",
    "spot_reverify_2026_09_07": "https://www.binance.com/en/fee/schedule fetched 2026-09-07: "
                                "Regular User (VIP 0) spot Maker/Taker = 0.100% / 0.100%, "
                                "'BNB 25% off' -> 0.075%/0.075%.  CONFIRMS the reused constants.",
    "margin_borrow_schedule": "SOURCED 2026-09-07 -- this run SUPERSEDES the earlier "
                              "'NOT SOURCEABLE' finding.  Binance's PUBLIC, unauthenticated "
                              "margin VIP-spec endpoint "
                              "https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/"
                              "list-all returns a per-asset dailyInterestRate for every VIP "
                              "level (470 assets).  VIP-0 rates are recorded in "
                              "BORROW_DAILY_VIP0 and are charged against the SHORT-SPOT leg, "
                              "so the both-sides constructions are now GATE-ELIGIBLE instead "
                              "of upper bounds.  CAVEAT: these are TODAY's floating rates "
                              "applied to a 2021-2026 backtest -- the same disclosure class as "
                              "the cost model's 'quoted_today' spread arm.  2x and 4x stress "
                              "arms are run.",
}

# Binance cross-margin VIP-0 borrow rates: per-asset dailyInterestRate, pulled 2026-09-07 from
# the PUBLIC endpoint above (no auth needed).  Annualised = daily * 365.  Charged on the SHORT
# SPOT leg only -- the long-spot/short-perp book borrows nothing and pays none of this.
BORROW_DAILY_VIP0 = {          # base asset -> daily interest rate (fraction)
    "BTC": 0.00001202,         # 0.44 %/yr
    "ETH": 0.00006048,         # 2.21 %/yr
    "DOGE": 0.00009321,        # 3.40 %/yr
    "XRP": 0.00009678,         # 3.53 %/yr
    "FIL": 0.00005258,         # 1.92 %/yr
    "THETA": 0.00009224,       # 3.37 %/yr
    "KNC": 0.00193157,         # 70.50 %/yr  <-- alone kills any short-KNC-spot construction
    "SOL": 0.00015181,         # 5.54 %/yr
    "BNB": 0.00008032,         # 2.93 %/yr
}
BORROW_SOURCE = ("https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/list-all "
                 "(public, unauthenticated), pulled 2026-09-07, vipLevel '0' dailyInterestRate")
BORROW_STRESS = (1.0, 2.0, 4.0)
# NOTE (conservative direction): the short-spot leg's USDT sale proceeds would earn interest in
# reality; that credit is NOT modelled, so the short side is charged slightly too much, never
# too little.  It does not change any verdict below (the short side loses by far more than the
# borrow cost).


def borrow_hourly(sym: str, mult: float = 1.0) -> float:
    """Hourly coin-borrow cost for the SHORT SPOT leg, fraction of the coin notional."""
    base = sym[:-4] if sym.endswith("USDT") else sym
    return BORROW_DAILY_VIP0[base] / 24.0 * mult

# --------------------------------------------------------------------------- data


def load_panel(sym: str) -> dict:
    """Aligned hourly perp/spot panel + funding schedule for one symbol.

    Alignment is the INTERSECTION of the two legs' open_time_ms, so F and S are always the
    same wall-clock hour (same convention as problem7's lib.load).  Additionally returns
    bar OPEN prices, needed because Binance charges funding on the perp notional marked at
    the funding TIMESTAMP, which is the OPEN of the settlement hour, not its close.
    """
    p = pd.read_csv(DATA / f"{sym}_perp_1h.csv")
    s = pd.read_csv(DATA / f"{sym}_spot_1h.csv")
    common, ip, is_ = np.intersect1d(p["open_time_ms"].values, s["open_time_ms"].values,
                                     return_indices=True)
    fr = pd.read_csv(DATA / f"{sym}_funding.csv")
    info = json.loads((DATA / f"{sym}_fundinginfo.json").read_text())
    return dict(
        sym=sym,
        t=common.astype(np.int64),
        F=p["close"].values[ip].astype(float),
        S=s["close"].values[is_].astype(float),
        Fopen=p["open"].values[ip].astype(float),
        f_t=fr["funding_time_ms"].values.astype(np.int64),
        f_r=fr["funding_rate"].values.astype(float),
        cap=float(info["adjustedFundingRateCap"]),
        floor=float(info["adjustedFundingRateFloor"]),
        perp_gap=int(p.shape[0] - common.size),
        spot_gap=int(s.shape[0] - common.size),
    )


def settlement_bar_map(panel: dict) -> tuple[np.ndarray, np.ndarray]:
    """For each funding settlement, the index of the hourly bar it falls inside.

    A settlement at 00:00:00.009 UTC lands in the bar with open_time 00:00.  The strategy
    executes at that bar's CLOSE (00:59:59.999), i.e. strictly AFTER the rate is printed.
    Returns (bar_index, valid_mask).
    """
    t = panel["t"]
    hour_open = (panel["f_t"] // HOUR_MS) * HOUR_MS
    idx = np.searchsorted(t, hour_open)
    ok = (idx < t.size)
    idx_c = np.clip(idx, 0, t.size - 1)
    ok &= (t[idx_c] == hour_open)
    return idx_c, ok


# --------------------------------------------------------------------------- signal


def target_positions_hysteresis(f: np.ndarray, allow_short_spot: bool,
                                enter: float = THRESH, exit_: float = 0.0) -> np.ndarray:
    """EXPLORATORY ONLY -- NOT the specified rule and NOT gate-eligible.

    The candidate as specified enters when |f_k| > 3 bp and exits the moment that same
    condition fails, so a funding print that pokes above 3 bp for one settlement and falls
    back produces a one-interval hold.  This variant decouples the exit: enter at |f| > enter,
    then hold while f merely KEEPS ITS SIGN and |f| > exit_.  It exists to answer one
    question -- is the measured loss an artifact of a churny exit, or is the premium itself
    too small?  It is reported separately and is never the headline, because choosing
    `exit_` after seeing the data is exactly the free parameter the rigor gate forbids.
    """
    K = f.size
    tgt = np.zeros(K)
    cur = 0.0
    for k in range(K):
        if cur == 0.0:
            if f[k] > enter:
                cur = -1.0
            elif f[k] < -enter:
                cur = 1.0
        elif cur < 0.0:                       # short perp: hold while f still positive-ish
            if not (f[k] > exit_):
                cur = -1.0 if f[k] > enter else (1.0 if f[k] < -enter else 0.0)
        else:                                 # long perp: hold while f still negative-ish
            if not (f[k] < -exit_):
                cur = 1.0 if f[k] < -enter else (-1.0 if f[k] > enter else 0.0)
        tgt[k] = cur
    if not allow_short_spot:
        tgt = np.where(tgt > 0, 0.0, tgt)
    return tgt


def target_positions(f: np.ndarray, variant: str, allow_short_spot: bool,
                     thresh: float = THRESH, zero_tiebreak: str = "inherit") -> np.ndarray:
    """Target PERP side over the interval that STARTS at settlement k.

    +1 = long perp (=> short spot), -1 = short perp (=> long spot), 0 = flat.
    Purely a function of f[k] (the rate printed AT k), so it is causal by construction and
    carries no hysteresis: "held across consecutive settlements while the threshold
    condition keeps its sign" is exactly this state function -- the position is only
    TRADED when the target changes, which is the whole point of the cost geometry.
    """
    if variant == "threshold":
        tgt = np.where(f > thresh, -1.0, np.where(f < -thresh, 1.0, 0.0))
    elif variant == "alwayson":
        tgt = -np.sign(f)
        # TIE-BREAK on an exactly-zero printed rate.  The source says "never flat, flipping
        # only on sign change", but sign(0) = 0 is undefined for a never-flat rule, so this
        # is OUR choice, not the source's.  It is material: BNBUSDT prints EXACTLY 0.0 on
        # 50.9 % of its settlements (BTCUSDT: 0.0 %), so "inherit" makes BNB's position
        # enormously sticky.  Both readings are run; see bug harness [E2].
        if zero_tiebreak == "inherit":
            for k in range(1, tgt.size):
                if tgt[k] == 0.0:
                    tgt[k] = tgt[k - 1]
        elif zero_tiebreak != "flat":
            raise ValueError(zero_tiebreak)
    else:
        raise ValueError(variant)
    if not allow_short_spot:
        tgt = np.where(tgt > 0, 0.0, tgt)      # drop the long-perp/short-spot side
    return tgt


# --------------------------------------------------------------------------- engine


def run_engine(panel: dict, tgt: np.ndarray, k1: float,
               borrow_per_hour: float = 0.0,
               funding_offbyone_bug: bool = False,
               notional_mode: str = "fixed_coin") -> dict:
    """Settlement-grid P&L for the delta-neutral book.  Returns are fractions of a FIXED
    per-leg capital C (each trade sized q = C / S_entry coins on BOTH legs, so the book is
    exactly coin-neutral and never needs rebalancing).  Sharpe and PF are scale-invariant,
    so the choice of C does not touch the gate; only the reported annualised RETURN does.

    Interval k spans (close of bar e_k, close of bar e_{k+1}] and contains exactly the
    funding settlement at T_{k+1}.  Attribution:
      r_cost[k]   trade executed at close of bar e_k (entry / exit / flip)
      r_fund[k]   funding cash flow at settlement T_{k+1}  ->  -p * f[k+1] * Fopen[e_{k+1}]/S_entry
      r_basis[k]  p * (B[e_{k+1}] - B[e_k]) / S_entry,   B = F - S   (marked at bar closes)
      r_borrow[k] coin-borrow charge while the SPOT leg is short (p = +1 only)

    notional_mode:
      "fixed_coin"     -- the candidate AS SPECIFIED ("1 coin perp vs 1 coin spot, no
                          rebalancing").  Every leg of a trade is divided by S at ENTRY, so
                          as the coin price rises the position's USD notional (and hence the
                          funding it earns, AND the perp margin it consumes) grows relative
                          to the committed capital.  This is a real LEVERAGE effect, not
                          carry: measured below, it inflates the funding leg by ~1.4x.
      "const_notional" -- everything divided by S at the START OF EACH INTERVAL, i.e. the
                          book is conceptually re-marked to a constant USD notional.  Removes
                          the leverage effect.  Run as a bug-class control; the verdict must
                          not depend on which convention is used.
    """
    if notional_mode not in ("fixed_coin", "const_notional"):
        raise ValueError(notional_mode)
    e, ok = settlement_bar_map(panel)
    F, S, Fo, t = panel["F"], panel["S"], panel["Fopen"], panel["t"]
    f, ft = panel["f_r"], panel["f_t"]
    B = F - S
    K = f.size

    r_fund = np.zeros(K)
    r_basis = np.zeros(K)
    r_cost = np.zeros(K)
    r_borrow = np.zeros(K)
    pos = np.zeros(K)

    cur_p, entry_S = 0.0, np.nan
    trades = []                      # (entry_k, exit_k, side, pnl)
    open_tr = None
    n_lookahead_viol = 0

    for k in range(K - 1):
        if not (ok[k] and ok[k + 1]) or e[k + 1] <= e[k]:
            # unusable settlement -> hold state, book nothing (never happens on this data,
            # asserted in the QC block below)
            pos[k] = cur_p
            continue

        # ---- strict-causality assertion: we execute at the bar CLOSE, which is after the
        #      settlement instant that produced the signal.
        if t[e[k]] + HOUR_MS <= ft[k]:
            n_lookahead_viol += 1

        want = tgt[k]
        if want != cur_p:
            c = 0.0
            if cur_p != 0.0:
                drift = (S[e[k]] / entry_S) if notional_mode == "fixed_coin" else 1.0
                c += k1 * drift                        # close: notional has drifted with price
                open_tr["exit_k"] = k
                open_tr["exit_bar"] = e[k]
                open_tr["cost_exit"] = k1 * drift
                trades.append(open_tr)
                open_tr = None
            if want != 0.0:
                c += k1                                 # open: notional == C by construction
                entry_S = S[e[k]]
                open_tr = dict(entry_k=k, entry_bar=e[k], side=want, cost_entry=k1,
                               fund=0.0, basis=0.0, borrow=0.0, exit_k=None,
                               exit_bar=None, cost_exit=0.0)
            else:
                entry_S = np.nan
            r_cost[k] -= c
            cur_p = want

        pos[k] = cur_p
        if cur_p == 0.0:
            continue

        fk = f[k] if funding_offbyone_bug else f[k + 1]   # BUG ARM: credits the rate that
        #                                                  was printed BEFORE we entered
        den = entry_S if notional_mode == "fixed_coin" else S[e[k]]
        fu = -cur_p * fk * (Fo[e[k + 1]] / den)
        ba = cur_p * (B[e[k + 1]] - B[e[k]]) / den
        r_fund[k] += fu
        r_basis[k] += ba
        open_tr["fund"] += fu
        open_tr["basis"] += ba
        if cur_p > 0.0 and borrow_per_hour > 0.0:        # short spot leg -> coin borrow
            hrs = (ft[k + 1] - ft[k]) / HOUR_MS
            bo = -borrow_per_hour * hrs * (S[e[k]] / den)
            r_borrow[k] += bo
            open_tr["borrow"] += bo

    # close any open position at the last usable settlement bar
    klast = K - 2
    if cur_p != 0.0 and ok[klast]:
        cc = k1 * ((S[e[klast + 1] if ok[klast + 1] else e[klast]] / entry_S)
                   if notional_mode == "fixed_coin" else 1.0)
        r_cost[klast] -= cc
        open_tr["exit_k"] = klast
        open_tr["exit_bar"] = e[klast]
        open_tr["cost_exit"] = cc
        trades.append(open_tr)

    r = (r_fund + r_basis + r_cost + r_borrow)[: K - 1]
    out = dict(r=r, r_fund=r_fund[: K - 1], r_basis=r_basis[: K - 1],
               r_cost=r_cost[: K - 1], r_borrow=r_borrow[: K - 1],
               # interval k is STAMPED with the settlement it is PAID at, T_{k+1}, not the
               # one that produced the signal.  Only moves year boundaries by one interval.
               pos=pos[: K - 1], t_ms=ft[1: K], bar=e[: K - 1], ok=ok[: K - 1],
               trades=trades, n_lookahead_viol=n_lookahead_viol,
               n_unusable=int((~ok).sum()))
    for tr in trades:
        tr["pnl"] = tr["fund"] + tr["basis"] + tr["borrow"] - tr["cost_entry"] - tr["cost_exit"]
    return out


# ------------------------------------------- INDEPENDENT re-derivation (bug-class check [O])


def independent_pnl(panel: dict, tgt: np.ndarray, k1: float,
                    borrow_per_hour: float = 0.0) -> dict:
    """Fully vectorised re-derivation of the SAME P&L, sharing no code path with run_engine.

    run_engine is a stateful python loop; this is a closed-form array computation written from
    the specification, not from that loop.  If the two agree to floating-point tolerance on
    every one of the ~6100 intervals of every symbol, the loop's state handling (entry-price
    carry, cost on entry AND exit, exit-notional drift, funding index, borrow gating) is not
    silently wrong.  Requires a clean settlement grid, which is asserted (and holds on this
    data: zero unusable settlements).
    """
    e, ok = settlement_bar_map(panel)
    F, S, Fo = panel["F"], panel["S"], panel["Fopen"]
    f, ft = panel["f_r"], panel["f_t"]
    B = F - S
    K = f.size
    n = K - 1

    # An interval is bookable only if both of its endpoints map to a real aligned bar and the
    # bars advance.  On unbookable intervals the engine books nothing and HOLDS the position
    # state, so the effective position is the last bookable target, forward-filled.
    valid = ok[:n] & ok[1:K] & (e[1:K] > e[:n])
    p = pd.Series(np.where(valid, np.asarray(tgt[:n], float), np.nan)).ffill().fillna(0.0).values
    prev = np.concatenate(([0.0], p[:-1]))
    changed = p != prev

    # entry price of the currently-open leg: S at the bar-close where it was opened, held
    # forward until the position changes.
    opened_at = np.where(valid & changed & (p != 0.0), np.arange(n), -1)
    ffill = np.maximum.accumulate(opened_at)
    entS = np.where(ffill >= 0, S[e[np.maximum(ffill, 0)]], np.nan)
    den = np.where(p != 0.0, entS, 1.0)
    den = np.where(np.isfinite(den), den, 1.0)

    k0, k1i = e[:n], e[1:K]                      # bar index at interval start / end
    live = valid & (p != 0.0)
    r_fund = np.where(live, -p * f[1:K] * Fo[k1i] / den, 0.0)
    r_basis = np.where(live, p * (B[k1i] - B[k0]) / den, 0.0)
    hrs = (ft[1:K] - ft[:n]) / HOUR_MS
    r_borrow = np.where(live & (p > 0.0), -borrow_per_hour * hrs * S[k0] / den, 0.0)

    prev_den = np.concatenate(([1.0], den[:-1]))
    close_c = np.where(valid & changed & (prev != 0.0), k1 * S[k0] / prev_den, 0.0)
    open_c = np.where(valid & changed & (p != 0.0), k1, 0.0)
    r_cost = -(close_c + open_c)
    if p[n - 1] != 0.0 and ok[n - 1]:             # forced close-out at the last interval
        r_cost[n - 1] -= k1 * S[e[K - 1] if ok[K - 1] else e[n - 1]] / den[n - 1]

    return dict(r=r_fund + r_basis + r_cost + r_borrow, r_fund=r_fund, r_basis=r_basis,
                r_cost=r_cost, r_borrow=r_borrow, pos=p, t_ms=ft[1:K])


# --------------------------------------------------------------------------- statistics


def periods_per_year(t_ms: np.ndarray) -> float:
    span_yr = (t_ms[-1] - t_ms[0]) / (1000 * 86400 * 365.25)
    return t_ms.size / span_yr


def sharpe(r: np.ndarray, ppy: float) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(ppy)) if sd > 0 else float("nan")


def pfactor(r: np.ndarray) -> float:
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return float("inf") if up > 0 else float("nan")
    return float(up / dn)


def mbb_ci(r: np.ndarray, ppy: float, L: int = BOOT_L, B: int = BOOT_B,
           seed: int = SEED, chunk: int = 500) -> dict:
    """95 % moving-block-bootstrap CI on annualised Sharpe and profit factor."""
    n = r.size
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
        sh.append(np.where(sd > 0, m / np.where(sd > 0, sd, 1) * np.sqrt(ppy), np.nan))
        up = np.where(X > 0, X, 0.0).sum(axis=1)
        dn = -np.where(X < 0, X, 0.0).sum(axis=1)
        pf.append(np.where(dn > 0, up / np.where(dn > 0, dn, 1), np.inf))
        done += b
    sh = np.concatenate(sh)
    pf = np.concatenate(pf)
    pf_f = pf[np.isfinite(pf)]
    return dict(
        sharpe_point=sharpe(r, ppy), pf_point=pfactor(r),
        sharpe_lo=float(np.nanpercentile(sh, 2.5)), sharpe_hi=float(np.nanpercentile(sh, 97.5)),
        pf_lo=float(np.percentile(pf_f, 2.5)) if pf_f.size else float("nan"),
        pf_hi=float(np.percentile(pf_f, 97.5)) if pf_f.size else float("nan"),
        block_len=int(L), n_boot=int(B), n=int(n))


def clears_gate(st: dict) -> bool:
    return bool(st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def by_year(r: np.ndarray, t_ms: np.ndarray, ppy: float) -> dict:
    yr = pd.to_datetime(t_ms, unit="ms", utc=True).year
    out = {}
    for y in sorted(set(yr)):
        m = yr == y
        if m.sum() < 30:
            continue
        rr = r[m]
        out[int(y)] = dict(n=int(m.sum()), ret=float(rr.sum()),
                           sharpe=sharpe(rr, ppy), pf=pfactor(rr),
                           active_frac=float((rr != 0).mean()))
    return out


# --------------------------------------------------------------------------- cost arms

COST_ARMS = {                       # name -> (json key, scenario label)
    "optimistic_maker_bnb": ("maker_bnb", "OPTIMISTIC"),
    "optimistic_half_taker": ("x0.5", "OPTIMISTIC"),
    "typical_primary": ("primary", "TYPICAL  <-- HEADLINE"),
    "typical_quoted_today": ("quoted_today", "TYPICAL"),
    "pessimistic_2x": ("x2", "PESSIMISTIC"),
    "pessimistic_4x": ("x4", "PESSIMISTIC"),
}
HEADLINE_ARM = "typical_primary"


def k1_of(cost: dict, sym: str, arm: str) -> float:
    """One-way all-in cost of the whole book (spot leg + perp leg), as a fraction of the
    per-leg notional.  problem7's c_tilde is the ROUND TRIP, so k1 = c_tilde / 2."""
    return float(cost["ctilde"][sym][COST_ARMS[arm][0]]) / 2.0


# --------------------------------------------------------------------------- QC / bugs


def qc_block(panels: dict, cost: dict) -> dict:
    """Bug-class checks that do not need a backtest."""
    qc = {}

    # (1) FUNDING SIGN.  Binance convention: rate > 0  =>  longs pay shorts.  Verified
    #     structurally rather than assumed: a positive rate must coincide with the perp
    #     trading ABOVE spot (a premium), because the rate is built from the premium index.
    #     If our sign convention were inverted, corr(f, basis) would be negative.
    sgn = {}
    for s, p in panels.items():
        e, ok = settlement_bar_map(p)
        b = ((p["F"] - p["S"]) / p["S"])[e[ok]]
        fr = p["f_r"][ok]
        sgn[s] = dict(corr_f_basis=float(np.corrcoef(fr, b)[0, 1]),
                      mean_basis_bp_when_f_gt_3bp=float(b[fr > THRESH].mean() * 1e4),
                      mean_basis_bp_when_f_lt_m3bp=float(b[fr < -THRESH].mean() * 1e4)
                      if (fr < -THRESH).sum() else float("nan"))
    qc["funding_sign_structural"] = sgn

    # (1b) named high-funding episode: 2021-01..2021-04 BTC (the canonical leveraged-long
    #      squeeze).  A short-perp holder must have RECEIVED, so the summed rate is > 0 and
    #      the perp must have been at a premium in that window.
    p = panels["BTCUSDT"]
    e, ok = settlement_bar_map(p)
    ts = pd.to_datetime(p["f_t"], unit="ms", utc=True)
    m = (ts >= "2021-01-01") & (ts < "2021-05-01") & ok
    b = ((p["F"] - p["S"]) / p["S"])[e[m]]
    qc["episode_2021Q1_BTC"] = dict(
        n_settlements=int(m.sum()),
        sum_funding_pct=float(p["f_r"][m].sum() * 100),
        mean_funding_bp=float(p["f_r"][m].mean() * 1e4),
        mean_basis_bp=float(b.mean() * 1e4),
        interpretation="rate>0 and basis>0 together => perp at a premium, longs pay shorts, "
                       "short-perp/long-spot RECEIVES.  Sign convention confirmed.")

    # (2) funding-rate CAP.  fundinginfo.json carries the CURRENT adjusted cap; Binance has
    #     raised/lowered caps over time, so historical prints legitimately sit outside it.
    #     What would be a real data defect is a print outside the widest cap Binance ever
    #     ran (2 %/8h on these contracts) or a sign-flipped print, so report magnitudes.
    cap = {}
    for s, p in panels.items():
        f = p["f_r"]
        n_out = int(((f > p["cap"] + 1e-12) | (f < p["floor"] - 1e-12)).sum())
        cap[s] = dict(current_cap=p["cap"], n_outside_current_cap=n_out,
                      frac_outside=n_out / f.size,
                      max_abs_printed=float(np.abs(f).max()),
                      max_abs_gt_2pct=bool(np.abs(f).max() > 0.02 + 1e-9),
                      first_outside=str(pd.to_datetime(
                          p["f_t"][(f > p["cap"] + 1e-12) | (f < p["floor"] - 1e-12)][0],
                          unit="ms", utc=True)) if n_out else None,
                      last_outside=str(pd.to_datetime(
                          p["f_t"][(f > p["cap"] + 1e-12) | (f < p["floor"] - 1e-12)][-1],
                          unit="ms", utc=True)) if n_out else None)
    qc["cap_check"] = cap

    # (3) settlement grid regularity (SOLUSDT ran 2 h funding during the Nov-2022 FTX
    #     collapse -- a real exchange action, handled by using actual elapsed hours).
    grid = {}
    for s, p in panels.items():
        d = np.diff(p["f_t"]) / HOUR_MS
        vals, cnt = np.unique(np.round(d, 2), return_counts=True)
        grid[s] = {float(v): int(c) for v, c in zip(vals, cnt)}
    qc["settlement_gaps_hours"] = grid

    # (4) panel alignment / data holes
    qc["panel"] = {s: dict(n_bars=int(p["t"].size), perp_gap=p["perp_gap"],
                           spot_gap=p["spot_gap"], n_settlements=int(p["f_r"].size),
                           first=str(pd.to_datetime(p["t"][0], unit="ms", utc=True)),
                           last=str(pd.to_datetime(p["t"][-1], unit="ms", utc=True)),
                           unusable_settlements=int((~settlement_bar_map(p)[1]).sum()))
                   for s, p in panels.items()}

    qc["cost_model_reused"] = dict(
        path=str(COST_JSON), built_utc=cost["built_utc"], fees=cost["fees"],
        ctilde_bp_primary={s: round(cost["ctilde"][s]["primary"] * 1e4, 3) for s in ALL_SYMS},
        ctilde_bp_maker_bnb={s: round(cost["ctilde"][s]["maker_bnb"] * 1e4, 3) for s in ALL_SYMS})
    return qc


# --------------------------------------------------------------------------- main


def main() -> None:
    print("=" * 100)
    print("DELTA-NEUTRAL PERPETUAL FUNDING CARRY -- full-rigor test")
    print(f"run_utc = {dt.datetime.now(dt.timezone.utc).isoformat()}")
    print("=" * 100)

    cost = json.loads(COST_JSON.read_text())
    panels = {s: load_panel(s) for s in ALL_SYMS}

    print("\n[FEES] re-verified 2026-09-07")
    for k, v in FEE_VERIFICATION.items():
        print(f"  {k}: {v}")

    qc = qc_block(panels, cost)
    print("\n[QC / BUG-CLASS PRE-CHECKS]")
    print("  funding sign (structural: corr(f, relative basis) must be > 0):")
    for s, d in qc["funding_sign_structural"].items():
        print(f"    {s:10s} corr={d['corr_f_basis']:+.3f}  "
              f"basis|f>+3bp={d['mean_basis_bp_when_f_gt_3bp']:+7.2f}bp  "
              f"basis|f<-3bp={d['mean_basis_bp_when_f_lt_m3bp']:+7.2f}bp")
    ep = qc["episode_2021Q1_BTC"]
    print(f"  2021Q1 BTC episode: n={ep['n_settlements']} sum_funding={ep['sum_funding_pct']:.2f}% "
          f"mean={ep['mean_funding_bp']:.2f}bp mean_basis={ep['mean_basis_bp']:.2f}bp")
    print("  funding-rate cap check (fundinginfo carries the CURRENT cap; historical caps "
          "differed, so 'outside' is expected -- what matters is no print beyond the widest "
          "cap Binance ever ran, 2%/8h):")
    for s, d in qc["cap_check"].items():
        print(f"    {s:10s} cap_now={d['current_cap']:.5f} outside={d['n_outside_current_cap']:5d}"
              f" ({d['frac_outside']*100:5.2f}%) max|f|={d['max_abs_printed']*100:.3f}%"
              f" beyond_2pct={d['max_abs_gt_2pct']} window={str(d['first_outside'])[:10]}"
              f"..{str(d['last_outside'])[:10]}")
    print(f"  unusable settlements (no aligned bar): "
          f"{ {s: v['unusable_settlements'] for s, v in qc['panel'].items()} }")
    print(f"  SOLUSDT settlement gaps (h): {qc['settlement_gaps_hours']['SOLUSDT']}")
    print(f"  cost model reused: {COST_JSON.name} built {cost['built_utc']}")
    print("  c_tilde round trip (bp): primary "
          f"{qc['cost_model_reused']['ctilde_bp_primary']}")

    results: dict = {"fee_verification": FEE_VERIFICATION, "qc": qc, "runs": {}}

    # ---------------------------------------------------------------- variant sweep
    # Both-sides variants are now GATE-ELIGIBLE because the short-spot leg's real borrow cost
    # was sourced from Binance's public margin VIP-spec endpoint on 2026-09-07 and is charged
    # per hour held (see BORROW_DAILY_VIP0 / borrow_hourly).
    VARIANTS = [
        # (name, signal variant, allow_short_spot, gate_eligible)
        ("PRIMARY_threshold_longonly", "threshold", False, True),
        ("PRIMARY_threshold_bothsides_BORROWCHARGED", "threshold", True, True),
        ("SECONDARY_alwayson_longonly", "alwayson", False, True),
        ("SECONDARY_alwayson_bothsides_BORROWCHARGED", "alwayson", True, True),
    ]

    def bph(sym: str, shortspot: bool, mult: float = 1.0) -> float:
        return borrow_hourly(sym, mult) if shortspot else 0.0

    per_variant_series: dict = {}

    for vname, vkind, shortspot, eligible in VARIANTS:
        print("\n" + "=" * 100)
        print(f"VARIANT: {vname}   (gate-eligible: {eligible})")
        if shortspot:
            print("  short-SPOT leg enabled; real Binance VIP-0 coin borrow charged per hour "
                  "held.  Source: " + BORROW_SOURCE)
            print("  borrow (%/yr): " + ", ".join(
                f"{s}={BORROW_DAILY_VIP0[s[:-4]]*365*100:.2f}" for s in ALL_SYMS))
        print("=" * 100)
        results["runs"][vname] = {}
        per_variant_series[vname] = {}

        for arm in COST_ARMS:
            head = (arm == HEADLINE_ARM)
            print(f"\n--- cost arm {arm} [{COST_ARMS[arm][1]}] ---")
            print(f"{'symbol':10s} {'ctRT(bp)':>9s} {'act%':>6s} {'trades':>7s} "
                  f"{'net%/yr':>9s} {'carry%':>8s} {'conv%':>8s} {'cost%':>8s} "
                  f"{'Sharpe':>7s} [{'CIlo':>6s},{'CIhi':>6s}] {'PF':>6s} "
                  f"[{'CIlo':>5s},{'CIhi':>5s}] {'gate':>5s}")
            arm_out = {}
            for s in ALL_SYMS:
                p = panels[s]
                k1 = k1_of(cost, s, arm)
                tgt = target_positions(p["f_r"], vkind, shortspot)
                eng = run_engine(p, tgt, k1, borrow_per_hour=bph(s, shortspot))
                r, ppy = eng["r"], periods_per_year(eng["t_ms"])
                st = mbb_ci(r, ppy)
                yrs = (eng["t_ms"][-1] - eng["t_ms"][0]) / (1000 * 86400 * 365.25)
                rec = dict(
                    ctilde_rt_bp=k1 * 2 * 1e4,
                    active_frac=float((eng["pos"] != 0).mean()),
                    n_trades=len(eng["trades"]),
                    net_ret_pct_per_yr=float(r.sum() / yrs * 100),
                    carry_pct_per_yr=float(eng["r_fund"].sum() / yrs * 100),
                    conv_pct_per_yr=float(eng["r_basis"].sum() / yrs * 100),
                    cost_pct_per_yr=float(eng["r_cost"].sum() / yrs * 100),
                    borrow_pct_per_yr=float(eng["r_borrow"].sum() / yrs * 100),
                    lookahead_violations=eng["n_lookahead_viol"],
                    **st)
                rec["clears_gate4"] = clears_gate(st)
                arm_out[s] = rec
                if head:
                    per_variant_series[vname][s] = dict(
                        r=r, t=eng["t_ms"], ppy=ppy, eng=eng)
                tag = "PLACEBO" if s in PLACEBO_SYMS else ""
                print(f"{s:10s} {rec['ctilde_rt_bp']:9.2f} {rec['active_frac']*100:6.1f} "
                      f"{rec['n_trades']:7d} {rec['net_ret_pct_per_yr']:9.2f} "
                      f"{rec['carry_pct_per_yr']:8.2f} {rec['conv_pct_per_yr']:8.2f} "
                      f"{rec['cost_pct_per_yr']:8.2f} {st['sharpe_point']:7.2f} "
                      f"[{st['sharpe_lo']:6.2f},{st['sharpe_hi']:6.2f}] "
                      f"{st['pf_point']:6.2f} [{st['pf_lo']:5.2f},{st['pf_hi']:5.2f}] "
                      f"{'YES' if rec['clears_gate4'] else 'no':>5s} {tag}")

            # ---- equal-weight portfolio over the 7 CARRY symbols (placebos excluded)
            base = panels["BTCUSDT"]["f_t"][1: panels["BTCUSDT"]["f_r"].size]
            acc = np.zeros(base.size)
            for s in CARRY_SYMS:
                p = panels[s]
                k1 = k1_of(cost, s, arm)
                eng = run_engine(p, target_positions(p["f_r"], vkind, shortspot), k1,
                                 borrow_per_hour=bph(s, shortspot))
                assert np.array_equal(eng["t_ms"], base), f"{s} grid mismatch"
                acc += eng["r"] / len(CARRY_SYMS)
            ppy = periods_per_year(base)
            stp = mbb_ci(acc, ppy)
            yrs = (base[-1] - base[0]) / (1000 * 86400 * 365.25)
            arm_out["PORTFOLIO_EW7"] = dict(
                ctilde_rt_bp=float("nan"),
                active_frac=float((acc != 0).mean()), n_trades=-1,
                net_ret_pct_per_yr=float(acc.sum() / yrs * 100),
                carry_pct_per_yr=float("nan"), conv_pct_per_yr=float("nan"),
                cost_pct_per_yr=float("nan"), borrow_pct_per_yr=float("nan"),
                lookahead_violations=0,
                clears_gate4=clears_gate(stp), **stp)
            print(f"{'PORT_EW7':10s} {'--':>9s} {(acc!=0).mean()*100:6.1f} {'--':>7s} "
                  f"{acc.sum()/yrs*100:9.2f} {'--':>8s} {'--':>8s} {'--':>8s} "
                  f"{stp['sharpe_point']:7.2f} [{stp['sharpe_lo']:6.2f},{stp['sharpe_hi']:6.2f}] "
                  f"{stp['pf_point']:6.2f} [{stp['pf_lo']:5.2f},{stp['pf_hi']:5.2f}] "
                  f"{'YES' if clears_gate(stp) else 'no':>5s}")
            if head:
                per_variant_series[vname]["PORTFOLIO_EW7"] = dict(
                    r=acc, t=base, ppy=ppy, eng=None)
            results["runs"][vname][arm] = arm_out

    # ---------------------------------------------------------------- OOS + fluke
    print("\n" + "=" * 100)
    print("OOS BY CALENDAR YEAR + FLUKE-WINDOW CHECK  (headline cost arm = "
          f"{HEADLINE_ARM}, gate-eligible variants only)")
    print("=" * 100)
    results["oos"] = {}
    for vname, _, _, eligible in VARIANTS:
        if not eligible:
            continue
        results["oos"][vname] = {}
        print(f"\n### {vname}")
        for s in CARRY_SYMS + ["PORTFOLIO_EW7"] + PLACEBO_SYMS:
            d = per_variant_series[vname][s]
            r, t, ppy = d["r"], d["t"], d["ppy"]
            yb = by_year(r, t, ppy)
            yrs_pos = sum(1 for v in yb.values() if v["ret"] > 0)
            best_y = max(yb, key=lambda y: yb[y]["ret"])
            yr_arr = pd.to_datetime(t, unit="ms", utc=True).year
            r_ex = r[yr_arr != best_y]
            t_ex = t[yr_arr != best_y]
            st_ex = mbb_ci(r_ex, periods_per_year(t_ex))
            st_full = mbb_ci(r, ppy)
            results["oos"][vname][s] = dict(
                by_year=yb, years_positive=yrs_pos, n_years=len(yb),
                best_year=int(best_y), full=st_full, ex_best_year=st_ex,
                fluke_passed=clears_gate(st_ex), full_passed=clears_gate(st_full))
            tag = "  [PLACEBO]" if s in PLACEBO_SYMS else ""
            print(f"\n  {s}{tag}   yrs positive {yrs_pos}/{len(yb)}   best year {best_y}")
            print(f"    {'year':>6s} {'n':>5s} {'act%':>6s} {'ret%':>9s} {'Sharpe':>7s} {'PF':>7s}")
            for y, v in yb.items():
                print(f"    {y:6d} {v['n']:5d} {v['active_frac']*100:6.1f} "
                      f"{v['ret']*100:9.2f} {v['sharpe']:7.2f} {v['pf']:7.2f}")
            print(f"    FULL      Sharpe {st_full['sharpe_point']:6.2f} "
                  f"[{st_full['sharpe_lo']:6.2f},{st_full['sharpe_hi']:6.2f}]   "
                  f"PF {st_full['pf_point']:5.2f} [{st_full['pf_lo']:5.2f},{st_full['pf_hi']:5.2f}]"
                  f"   gate4 {'PASS' if clears_gate(st_full) else 'FAIL'}")
            print(f"    EX-{best_y}   Sharpe {st_ex['sharpe_point']:6.2f} "
                  f"[{st_ex['sharpe_lo']:6.2f},{st_ex['sharpe_hi']:6.2f}]   "
                  f"PF {st_ex['pf_point']:5.2f} [{st_ex['pf_lo']:5.2f},{st_ex['pf_hi']:5.2f}]"
                  f"   gate5 {'PASS' if clears_gate(st_ex) else 'FAIL'}")

    # ---------------------------------------------------------------- bug harness
    print("\n" + "=" * 100)
    print("EXPLICIT BUG-CLASS HARNESS")
    print("=" * 100)
    bugs: dict = {}

    # (A) funding OFF-BY-ONE.  Credit f[k] (printed BEFORE entry) instead of f[k+1].
    print("\n[A] funding off-by-one (credit the rate printed at k to a position entered at k)")
    print(f"    {'symbol':10s} {'correct Sh':>11s} {'buggy Sh':>10s} {'correct PF':>11s} "
          f"{'buggy PF':>9s} {'ret infl x':>11s}")
    bugs["offbyone"] = {}
    for s in CARRY_SYMS:
        p = panels[s]
        k1 = k1_of(cost, s, HEADLINE_ARM)
        tg = target_positions(p["f_r"], "threshold", False)
        a = run_engine(p, tg, k1)
        b = run_engine(p, tg, k1, funding_offbyone_bug=True)
        ppy = periods_per_year(a["t_ms"])
        infl = (b["r"].sum() / a["r"].sum()) if a["r"].sum() != 0 else float("nan")
        bugs["offbyone"][s] = dict(correct_sharpe=sharpe(a["r"], ppy),
                                   buggy_sharpe=sharpe(b["r"], ppy),
                                   correct_pf=pfactor(a["r"]), buggy_pf=pfactor(b["r"]),
                                   ret_inflation_x=float(infl))
        print(f"    {s:10s} {sharpe(a['r'],ppy):11.3f} {sharpe(b['r'],ppy):10.3f} "
              f"{pfactor(a['r']):11.3f} {pfactor(b['r']):9.3f} {infl:11.3f}")
    print("    -> the two differ, so the engine is genuinely sensitive to this off-by-one;")
    print("       the SHIPPED number is the 'correct' column (f[k+1] to a position open at T_{k+1}).")

    # (B) COST SIGN.  Zero-cost run must be strictly BETTER than the costed run.
    print("\n[B] cost sign (zero-cost must dominate costed; if not, the sign is flipped)")
    bugs["cost_sign"] = {}
    okc = True
    for s in CARRY_SYMS:
        p = panels[s]
        tg = target_positions(p["f_r"], "threshold", False)
        a = run_engine(p, tg, k1_of(cost, s, HEADLINE_ARM))
        z = run_engine(p, tg, 0.0)
        good = z["r"].sum() > a["r"].sum()
        okc &= good
        bugs["cost_sign"][s] = dict(costed=float(a["r"].sum()), free=float(z["r"].sum()),
                                    ok=bool(good))
        print(f"    {s:10s} costed {a['r'].sum()*100:8.2f}%   cost-free {z['r'].sum()*100:8.2f}%"
              f"   {'ok' if good else 'FLIPPED'}")
    bugs["cost_sign_all_ok"] = bool(okc)

    # (C) LOOK-AHEAD accounting
    lav = {s: run_engine(panels[s], target_positions(panels[s]["f_r"], "threshold", False),
                         k1_of(cost, s, HEADLINE_ARM))["n_lookahead_viol"] for s in ALL_SYMS}
    bugs["lookahead_violations"] = lav
    print(f"\n[C] look-ahead: execution bar close must postdate the funding print -> "
          f"violations {lav}")

    # (D) CRASH / DISLOCATION WINDOWS -- is the carry just crash compensation?
    print("\n[D] crash-window check: the delta-neutral book is SHORT a perp/spot dislocation.")
    print("    Worst 10 single settlement intervals by strategy P&L, headline variant:")
    bugs["crash"] = {}
    for s in CARRY_SYMS[:3] + ["PORTFOLIO_EW7"]:
        d = per_variant_series["PRIMARY_threshold_longonly"][s]
        r, t = d["r"], d["t"]
        o = np.argsort(r)[:10]
        ts = pd.to_datetime(t[o], unit="ms", utc=True)
        bugs["crash"][s] = [dict(t=str(x), r_bp=float(y * 1e4)) for x, y in zip(ts, r[o])]
        print(f"    {s}: " + ", ".join(f"{str(x)[:16]}={y*1e4:+.0f}bp" for x, y in zip(ts, r[o])))
    # named dislocation events inside the span
    EVENTS = {"2021-05-19 deleveraging": ("2021-05-18", "2021-05-24"),
              "2021-12-04 flash crash": ("2021-12-03", "2021-12-08"),
              "2022-05 LUNA/UST": ("2022-05-09", "2022-05-16"),
              "2022-06 3AC/Celsius": ("2022-06-12", "2022-06-20"),
              "2022-11 FTX collapse": ("2022-11-07", "2022-11-16"),
              "2023-03 USDC depeg": ("2023-03-10", "2023-03-15"),
              "2024-08-05 carry unwind": ("2024-08-03", "2024-08-09"),
              "2025-02-03 tariff gap": ("2025-02-02", "2025-02-06")}
    print("\n    Named dislocation windows (portfolio, headline variant), bp:")
    d = per_variant_series["PRIMARY_threshold_longonly"]["PORTFOLIO_EW7"]
    ts_all = pd.to_datetime(d["t"], unit="ms", utc=True)
    bugs["crash_events"] = {}
    for nm, (a0, a1) in EVENTS.items():
        m = (ts_all >= a0) & (ts_all < a1)
        if m.sum() == 0:
            continue
        seg = d["r"][m]
        bugs["crash_events"][nm] = dict(n=int(m.sum()), tot_bp=float(seg.sum() * 1e4),
                                        worst_bp=float(seg.min() * 1e4),
                                        active_frac=float((seg != 0).mean()))
        print(f"      {nm:28s} n={m.sum():3d} total={seg.sum()*1e4:+8.1f}bp "
              f"worst={seg.min()*1e4:+8.1f}bp active={100*(seg!=0).mean():5.1f}%")

    # (E) PLACEBO verdict
    print("\n[E] placebo controls (BNBUSDT mean carry -0.051bp/8h and only 23.6% of prints "
          "positive; SOLUSDT ~zero-mean +0.065bp).")
    print("    If the construction 'works' on these, the result is an artifact of the "
          "construction, not a carry premium.")
    bugs["placebo"] = {}
    for vname, _, _, eligible in VARIANTS:
        if not eligible:
            continue
        for s in PLACEBO_SYMS:
            rec = results["runs"][vname][HEADLINE_ARM][s]
            bugs["placebo"][f"{vname}|{s}"] = rec
            print(f"    {vname:29s} {s:10s} net {rec['net_ret_pct_per_yr']:+7.2f}%/yr  "
                  f"Sharpe {rec['sharpe_point']:+6.2f} "
                  f"[{rec['sharpe_lo']:+.2f},{rec['sharpe_hi']:+.2f}]  "
                  f"PF {rec['pf_point']:5.2f} [{rec['pf_lo']:.2f},{rec['pf_hi']:.2f}]  "
                  f"gate4 {'CLEARS -> ARTIFACT FLAG' if rec['clears_gate4'] else 'no (good)'}")

    # (F) BLOCK-LENGTH sensitivity of the bootstrap
    print("\n[F] bootstrap block-length sensitivity (headline variant, portfolio)")
    d = per_variant_series["PRIMARY_threshold_longonly"]["PORTFOLIO_EW7"]
    bugs["block_sensitivity"] = {}
    for L in (BOOT_L,) + BOOT_L_ALT:
        st = mbb_ci(d["r"], d["ppy"], L=L)
        bugs["block_sensitivity"][L] = st
        print(f"    L={L:4d} ({L/3:5.0f}d)  Sharpe {st['sharpe_point']:6.2f} "
              f"[{st['sharpe_lo']:6.2f},{st['sharpe_hi']:6.2f}]  PF {st['pf_point']:5.2f} "
              f"[{st['pf_lo']:5.2f},{st['pf_hi']:5.2f}]")

    # (G) RISK-FREE sensitivity: the long-spot leg ties up cash; a positive rf is a hurdle.
    print("\n[G] risk-free hurdle sensitivity (long spot leg ties up cash; rf on capital)")
    bugs["rf"] = {}
    for rf in (0.0, 0.02, 0.04):
        rr = d["r"] - rf / d["ppy"]
        st = mbb_ci(rr, d["ppy"])
        bugs["rf"][rf] = st
        print(f"    rf={rf*100:4.1f}%/yr  Sharpe {st['sharpe_point']:6.2f} "
              f"[{st['sharpe_lo']:6.2f},{st['sharpe_hi']:6.2f}]  PF {st['pf_point']:5.2f} "
              f"[{st['pf_lo']:5.2f},{st['pf_hi']:5.2f}]")

    # (H) CARRY vs CONVERGENCE decomposition (He et al. 2024 Table 9 split, free by-product)
    print("\n[H] carry vs convergence decomposition (headline arm, PRIMARY threshold long-only)")
    print(f"    {'symbol':10s} {'carry%/yr':>10s} {'conv%/yr':>10s} {'cost%/yr':>10s} "
          f"{'net%/yr':>10s} {'conv share':>11s}")
    bugs["decomposition"] = {}
    for s in ALL_SYMS:
        rec = results["runs"]["PRIMARY_threshold_longonly"][HEADLINE_ARM][s]
        share = rec["conv_pct_per_yr"] / (abs(rec["carry_pct_per_yr"]) + 1e-12)
        bugs["decomposition"][s] = rec
        print(f"    {s:10s} {rec['carry_pct_per_yr']:10.2f} {rec['conv_pct_per_yr']:10.2f} "
              f"{rec['cost_pct_per_yr']:10.2f} {rec['net_ret_pct_per_yr']:10.2f} "
              f"{share:11.2f}")

    # (E2) PLACEBO FOLLOW-UP: BNBUSDT prints EXACTLY 0.0 on half its settlements, so the
    #      always-on tie-break rule (ours, not the source's) decides its whole result.
    print("\n[E2] placebo follow-up -- exact-zero funding prints and the always-on tie-break")
    zfrac = {s: float((panels[s]["f_r"] == 0.0).mean()) for s in ALL_SYMS}
    print(f"    fraction of settlements printing EXACTLY 0.0: "
          f"{ {s: round(v*100, 1) for s, v in zfrac.items()} }")
    bugs["exact_zero_frac"] = zfrac
    bugs["zero_tiebreak"] = {}
    print(f"    {'symbol':10s} {'tiebreak':10s} {'trades':>7s} {'act%':>6s} {'net%/yr':>9s} "
          f"{'Sharpe':>7s} {'PF':>6s} {'gate4':>6s}")
    for s in ("BNBUSDT", "SOLUSDT", "BTCUSDT", "XRPUSDT"):
        p = panels[s]
        for tb in ("inherit", "flat"):
            tg = target_positions(p["f_r"], "alwayson", False, zero_tiebreak=tb)
            eg = run_engine(p, tg, k1_of(cost, s, HEADLINE_ARM))
            ppy = periods_per_year(eg["t_ms"])
            st = mbb_ci(eg["r"], ppy)
            yrs = (eg["t_ms"][-1] - eg["t_ms"][0]) / (1000 * 86400 * 365.25)
            bugs["zero_tiebreak"][f"{s}|{tb}"] = dict(
                trades=len(eg["trades"]), net_pct_yr=float(eg["r"].sum() / yrs * 100),
                clears_gate4=clears_gate(st), **st)
            print(f"    {s:10s} {tb:10s} {len(eg['trades']):7d} "
                  f"{(eg['pos']!=0).mean()*100:6.1f} {eg['r'].sum()/yrs*100:9.2f} "
                  f"{st['sharpe_point']:7.2f} {st['pf_point']:6.2f} "
                  f"{'PASS' if clears_gate(st) else 'fail':>6s}")

    # (I) NOTIONAL-ACCOUNTING control.  "1 coin vs 1 coin, no rebalancing" lets the USD
    #     notional (and the funding it earns) drift with price against a fixed capital base.
    print("\n[I] notional accounting: fixed_coin (as specified) vs const_notional control")
    print(f"    {'symbol':10s} {'mode':15s} {'carry%/yr':>10s} {'net%/yr':>9s} "
          f"{'Sharpe':>7s} {'PF':>6s} {'gate4':>6s}")
    bugs["notional_mode"] = {}
    for s in CARRY_SYMS + PLACEBO_SYMS:
        p = panels[s]
        tg = target_positions(p["f_r"], "threshold", False)
        for mode in ("fixed_coin", "const_notional"):
            eg = run_engine(p, tg, k1_of(cost, s, HEADLINE_ARM), notional_mode=mode)
            ppy = periods_per_year(eg["t_ms"])
            st = mbb_ci(eg["r"], ppy)
            yrs = (eg["t_ms"][-1] - eg["t_ms"][0]) / (1000 * 86400 * 365.25)
            bugs["notional_mode"][f"{s}|{mode}"] = dict(
                carry_pct_yr=float(eg["r_fund"].sum() / yrs * 100),
                net_pct_yr=float(eg["r"].sum() / yrs * 100),
                clears_gate4=clears_gate(st), **st)
            print(f"    {s:10s} {mode:15s} {eg['r_fund'].sum()/yrs*100:10.2f} "
                  f"{eg['r'].sum()/yrs*100:9.2f} {st['sharpe_point']:7.2f} "
                  f"{st['pf_point']:6.2f} {'PASS' if clears_gate(st) else 'fail':>6s}")

    # (J) INDEPENDENT recomputation of the funding leg, engine bypassed entirely.
    print("\n[J] independent funding-leg recomputation (no engine): sum of f[k+1] over the "
          "settlements the position was open for, at unit notional")
    bugs["funding_recompute"] = {}
    for s in CARRY_SYMS + PLACEBO_SYMS:
        p = panels[s]
        tg = target_positions(p["f_r"], "threshold", False)
        eg = run_engine(p, tg, k1_of(cost, s, HEADLINE_ARM))
        eg_cn = run_engine(p, tg, k1_of(cost, s, HEADLINE_ARM), notional_mode="const_notional")
        direct = float(-(tg[:-1] * p["f_r"][1:])[tg[:-1] != 0].sum())
        bugs["funding_recompute"][s] = dict(
            engine_fixed_coin=float(eg["r_fund"].sum()),
            engine_const_notional=float(eg_cn["r_fund"].sum()),
            direct_unit_notional=direct,
            ratio_const_vs_direct=float(eg_cn["r_fund"].sum() / direct) if direct else float("nan"))
        print(f"    {s:10s} direct={direct*100:8.2f}%  engine[const_notional]="
              f"{eg_cn['r_fund'].sum()*100:8.2f}% (ratio {eg_cn['r_fund'].sum()/direct:6.4f})"
              f"  engine[fixed_coin]={eg['r_fund'].sum()*100:8.2f}%")
    print("    -> const_notional must match the direct sum to ~1.00x (it differs only by the")
    print("       perp-vs-spot price ratio at settlement); fixed_coin is larger BY DESIGN and")
    print("       that excess is price-drift leverage, not carry.")

    # (K) HOLDING-PERIOD distribution: the candidate's whole cost argument is that the round
    #     trip amortises over a long hold.  Measure the hold actually delivered.
    print("\n[K] holding-period distribution (PRIMARY threshold long-only) vs the hold needed "
          "to pay the round trip")
    print(f"    {'symbol':10s} {'trades':>7s} {'med hold':>9s} {'mean hold':>10s} "
          f"{'cap/8h(bp)':>11s} {'RT(bp)':>8s} {'need':>7s} {'%>=need':>8s}")
    bugs["holding"] = {}
    for s in CARRY_SYMS:
        p = panels[s]
        k1 = k1_of(cost, s, HEADLINE_ARM)
        tg = target_positions(p["f_r"], "threshold", False)
        eg = run_engine(p, tg, k1)
        holds = np.array([(t["exit_k"] - t["entry_k"]) for t in eg["trades"]
                          if t["exit_k"] is not None], float)
        act = tg[:-1] != 0
        cap8 = float(np.abs(p["f_r"][1:][act]).mean()) * 1e4
        rt = k1 * 2 * 1e4
        need = rt / cap8
        bugs["holding"][s] = dict(n_trades=len(holds), median_hold=float(np.median(holds)),
                                  mean_hold=float(holds.mean()), capture_bp_per_8h=cap8,
                                  roundtrip_bp=rt, settlements_needed=float(need),
                                  frac_holds_ge_need=float((holds >= need).mean()))
        print(f"    {s:10s} {len(holds):7d} {np.median(holds):9.1f} {holds.mean():10.1f} "
              f"{cap8:11.2f} {rt:8.2f} {need:7.1f} {(holds>=need).mean()*100:8.1f}")

    # (L) TRADE-LEVEL profit factor, as a cross-check on the interval-series PF.
    print("\n[L] trade-level PF cross-check (PRIMARY threshold long-only, headline arm)")
    bugs["trade_pf"] = {}
    for s in CARRY_SYMS + PLACEBO_SYMS:
        p = panels[s]
        eg = run_engine(p, target_positions(p["f_r"], "threshold", False),
                        k1_of(cost, s, HEADLINE_ARM))
        pnl = np.array([t["pnl"] for t in eg["trades"]], float)
        up, dn = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
        tp = float(up / dn) if dn > 0 else float("inf")
        bugs["trade_pf"][s] = dict(n=len(pnl), win_rate=float((pnl > 0).mean()), trade_pf=tp,
                                   interval_pf=results["runs"]["PRIMARY_threshold_longonly"]
                                   [HEADLINE_ARM][s]["pf_point"])
        print(f"    {s:10s} n={len(pnl):4d} win_rate={100*(pnl>0).mean():5.1f}%  "
              f"trade_PF={tp:5.2f}  interval_PF="
              f"{results['runs']['PRIMARY_threshold_longonly'][HEADLINE_ARM][s]['pf_point']:5.2f}")

    # (M) IS THE FAILURE ONLY ABOUT COSTS?  Run gate4 AND gate5 on the EW7 portfolio at
    #     EVERY cost arm, including the two optimistic ones.  If the optimistic arms clear
    #     gate4 but still fail gate5, the binding problem is TIME-CONCENTRATION of the
    #     premium, not the fee schedule -- a much harder thing to trade around.
    print("\n[M] gate4 + gate5 on the EW7 portfolio at EVERY cost arm (is the failure only "
          "about costs?)")
    print(f"    {'variant':29s} {'arm':22s} {'Sh full':>8s} {'ShCIlo':>7s} {'PF full':>8s} "
          f"{'PFCIlo':>7s} {'g4':>4s} | {'Sh ex-best':>10s} {'ShCIlo':>7s} {'PF ex':>6s} "
          f"{'PFCIlo':>7s} {'g5':>4s}")
    bugs["all_arm_gates"] = {}
    for vname, vkind, shortspot, eligible in VARIANTS:
        if not eligible:
            continue
        for arm in COST_ARMS:
            base = panels["BTCUSDT"]["f_t"][1: panels["BTCUSDT"]["f_r"].size]
            acc = np.zeros(base.size)
            for s in CARRY_SYMS:
                p = panels[s]
                eg = run_engine(p, target_positions(p["f_r"], vkind, shortspot),
                                k1_of(cost, s, arm), borrow_per_hour=bph(s, shortspot))
                acc += eg["r"] / len(CARRY_SYMS)
            ppy = periods_per_year(base)
            sf = mbb_ci(acc, ppy)
            yb = by_year(acc, base, ppy)
            by = max(yb, key=lambda y: yb[y]["ret"])
            msk = pd.to_datetime(base, unit="ms", utc=True).year != by
            sx = mbb_ci(acc[msk], periods_per_year(base[msk]))
            bugs["all_arm_gates"][f"{vname}|{arm}"] = dict(
                best_year=int(by), full=sf, ex_best=sx,
                g4=clears_gate(sf), g5=clears_gate(sx))
            print(f"    {vname:29s} {arm:22s} {sf['sharpe_point']:8.2f} {sf['sharpe_lo']:7.2f} "
                  f"{sf['pf_point']:8.2f} {sf['pf_lo']:7.2f} "
                  f"{'PASS' if clears_gate(sf) else 'fail':>4s} | "
                  f"{sx['sharpe_point']:10.2f} {sx['sharpe_lo']:7.2f} {sx['pf_point']:6.2f} "
                  f"{sx['pf_lo']:7.2f} {'PASS' if clears_gate(sx) else 'fail':>4s}")

    # (N) TIME-CONCENTRATION of the raw premium, measured on the RAW funding data with no
    #     strategy at all -- the thing gate 5 is actually reacting to.
    print("\n[N] raw-data time concentration: count of settlements printing f > +3bp, by year")
    print(f"    {'symbol':10s} " + " ".join(f"{y:>6d}" for y in range(2021, 2027)) + "   total")
    bugs["threshold_hits_by_year"] = {}
    for s in ALL_SYMS:
        p = panels[s]
        yr = pd.to_datetime(p["f_t"], unit="ms", utc=True).year
        hits = [(int(((yr == y) & (p["f_r"] > THRESH)).sum())) for y in range(2021, 2027)]
        mx = [float(p["f_r"][yr == y].max() * 1e4) for y in range(2021, 2027)]
        bugs["threshold_hits_by_year"][s] = dict(hits=hits, max_bp=mx, total=int(sum(hits)))
        print(f"    {s:10s} " + " ".join(f"{h:6d}" for h in hits) + f"   {sum(hits):5d}")
    print(f"    {'max f (bp)':10s} (BTCUSDT) " +
          " ".join(f"{m:6.2f}" for m in bugs['threshold_hits_by_year']['BTCUSDT']['max_bp']))
    print("    -> a max of exactly 1.00 bp in 2022/2025/2026 is Binance's 0.01%/8h interest-rate")
    print("       anchor, i.e. the premium genuinely vanished; the data is NOT clipped (the same")
    print("       years print large NEGATIVE rates, e.g. BTCUSDT 2022 min -11.92 bp).")

    # (O) INDEPENDENT RE-DERIVATION of the whole P&L (not just the funding leg).  A second,
    #     vectorised implementation written from the spec rather than from the loop; it must
    #     agree interval-by-interval with run_engine on every symbol, every leg, both signal
    #     variants, with and without the short-spot leg.
    print("\n[O] independent re-derivation of the FULL per-interval P&L (separate code path)")
    print(f"    {'symbol':10s} {'variant':12s} {'shortspot':>10s} "
          f"{'max|d r|':>11s} {'max|d fund|':>12s} {'max|d cost|':>12s} {'max|d bas|':>11s} "
          f"{'max|d borrow|':>14s} {'agree':>6s}")
    bugs["independent_recheck"] = {}
    worst = 0.0
    for s in ALL_SYMS:
        p = panels[s]
        for vkind in ("threshold", "alwayson"):
            for ss in (False, True):
                k1 = k1_of(cost, s, HEADLINE_ARM)
                bh = borrow_hourly(s) if ss else 0.0
                tg = target_positions(p["f_r"], vkind, ss)
                a = run_engine(p, tg, k1, borrow_per_hour=bh)
                b = independent_pnl(p, tg, k1, borrow_per_hour=bh)
                d = {kk: float(np.max(np.abs(a[kk] - b[kk])))
                     for kk in ("r", "r_fund", "r_cost", "r_basis", "r_borrow")}
                assert np.array_equal(a["t_ms"], b["t_ms"])
                agree = max(d.values()) < 1e-12
                worst = max(worst, max(d.values()))
                bugs["independent_recheck"][f"{s}|{vkind}|ss={ss}"] = dict(agree=bool(agree), **d)
                print(f"    {s:10s} {vkind:12s} {str(ss):>10s} {d['r']:11.2e} "
                      f"{d['r_fund']:12.2e} {d['r_cost']:12.2e} {d['r_basis']:11.2e} "
                      f"{d['r_borrow']:14.2e} {'OK' if agree else 'MISMATCH':>6s}")
    bugs["independent_recheck_worst_abs_diff"] = worst
    print(f"    -> worst absolute discrepancy across all 36 combinations: {worst:.3e} "
          f"({'PASS' if worst < 1e-12 else 'FAIL'})")

    # (P) CHURN DIAGNOSTIC -- EXPLORATORY, NOT GATE-ELIGIBLE.  Is the loss caused by the
    #     specified rule's symmetric exit (which produces one-interval holds whenever funding
    #     pokes over 3 bp and falls back), or by the size of the premium itself?
    print("\n[P] churn diagnostic: decoupled (hysteresis) exit -- EXPLORATORY, NOT the "
          "specified rule, NOT gate-eligible")
    print(f"    {'symbol':10s} {'exit@':>7s} {'trades':>7s} {'med hold':>9s} {'act%':>6s} "
          f"{'carry%/yr':>10s} {'cost%/yr':>9s} {'net%/yr':>9s} {'Sharpe':>7s} {'ShCIlo':>7s} "
          f"{'PF':>6s} {'PFCIlo':>7s} {'g4':>4s}")
    bugs["hysteresis"] = {}
    for s in CARRY_SYMS + ["PORTFOLIO_EW7"]:
        for ex in (0.0, 0.0001):
            if s == "PORTFOLIO_EW7":
                base = panels["BTCUSDT"]["f_t"][1: panels["BTCUSDT"]["f_r"].size]
                acc = np.zeros(base.size)
                ntr, hold = 0, []
                for ss_ in CARRY_SYMS:
                    pp = panels[ss_]
                    eg = run_engine(pp, target_positions_hysteresis(pp["f_r"], False, THRESH, ex),
                                    k1_of(cost, ss_, HEADLINE_ARM))
                    acc += eg["r"] / len(CARRY_SYMS)
                    ntr += len(eg["trades"])
                    hold += [t["exit_k"] - t["entry_k"] for t in eg["trades"]
                             if t["exit_k"] is not None]
                rr, tt, ppy = acc, base, periods_per_year(base)
                car = cst = float("nan")
            else:
                pp = panels[s]
                eg = run_engine(pp, target_positions_hysteresis(pp["f_r"], False, THRESH, ex),
                                k1_of(cost, s, HEADLINE_ARM))
                rr, tt, ppy = eg["r"], eg["t_ms"], periods_per_year(eg["t_ms"])
                ntr = len(eg["trades"])
                hold = [t["exit_k"] - t["entry_k"] for t in eg["trades"]
                        if t["exit_k"] is not None]
                yrs_ = (tt[-1] - tt[0]) / (1000 * 86400 * 365.25)
                car, cst = eg["r_fund"].sum() / yrs_ * 100, eg["r_cost"].sum() / yrs_ * 100
            yrs_ = (tt[-1] - tt[0]) / (1000 * 86400 * 365.25)
            st = mbb_ci(rr, ppy)
            bugs["hysteresis"][f"{s}|exit{ex}"] = dict(
                n_trades=ntr, median_hold=float(np.median(hold)) if hold else float("nan"),
                net_pct_yr=float(rr.sum() / yrs_ * 100), clears_gate4=clears_gate(st), **st)
            print(f"    {s:10s} {ex*1e4:6.1f}b {ntr:7d} "
                  f"{(np.median(hold) if hold else float('nan')):9.1f} "
                  f"{(rr!=0).mean()*100:6.1f} {car:10.2f} {cst:9.2f} "
                  f"{rr.sum()/yrs_*100:9.2f} {st['sharpe_point']:7.2f} {st['sharpe_lo']:7.2f} "
                  f"{st['pf_point']:6.2f} {st['pf_lo']:7.2f} "
                  f"{'PASS' if clears_gate(st) else 'fail':>4s}")

    # (R) BORROW-RATE STRESS on the newly gate-eligible both-sides constructions.  Today's
    #     quoted VIP-0 rate is applied to a 2021-2026 backtest, so stress it 2x and 4x.
    print("\n[R] borrow-rate stress (both-sides constructions; today's VIP-0 rate x1/x2/x4)")
    print(f"    {'variant':24s} {'mult':>5s} {'net%/yr':>9s} {'borrow%/yr':>11s} "
          f"{'Sharpe':>7s} {'ShCIlo':>7s} {'PF':>6s} {'PFCIlo':>7s} {'g4':>5s}")
    bugs["borrow_stress"] = {}
    for vname, vkind in (("threshold", "threshold"), ("alwayson", "alwayson")):
        for mult in BORROW_STRESS:
            base = panels["BTCUSDT"]["f_t"][1: panels["BTCUSDT"]["f_r"].size]
            acc = np.zeros(base.size)
            bor = 0.0
            for s in CARRY_SYMS:
                pp = panels[s]
                eg = run_engine(pp, target_positions(pp["f_r"], vkind, True),
                                k1_of(cost, s, HEADLINE_ARM),
                                borrow_per_hour=borrow_hourly(s, mult))
                acc += eg["r"] / len(CARRY_SYMS)
                bor += eg["r_borrow"].sum() / len(CARRY_SYMS)
            ppy = periods_per_year(base)
            yrs_ = (base[-1] - base[0]) / (1000 * 86400 * 365.25)
            st = mbb_ci(acc, ppy)
            bugs["borrow_stress"][f"{vname}|x{mult}"] = dict(
                net_pct_yr=float(acc.sum() / yrs_ * 100),
                borrow_pct_yr=float(bor / yrs_ * 100), clears_gate4=clears_gate(st), **st)
            print(f"    {vname:24s} {mult:5.1f} {acc.sum()/yrs_*100:9.2f} "
                  f"{bor/yrs_*100:11.2f} {st['sharpe_point']:7.2f} {st['sharpe_lo']:7.2f} "
                  f"{st['pf_point']:6.2f} {st['pf_lo']:7.2f} "
                  f"{'PASS' if clears_gate(st) else 'fail':>5s}")

    # (Q) DATA PROVENANCE -- the local funding CSVs against Binance's LIVE public endpoint.
    #     Everything above rests on these 6118 rows per symbol being the real printed rates.
    print("\n[Q] data provenance: local funding CSV vs live Binance /fapi/v1/fundingRate")
    bugs["provenance"] = {}
    try:
        import urllib.request
        tot_m, tot_d = 0, 0.0
        for sym, lo, hi in (("BTCUSDT", "2021-02-01", "2021-05-01"),
                            ("BTCUSDT", "2025-01-01", "2025-04-01"),
                            ("XRPUSDT", "2024-01-01", "2024-04-01"),
                            ("BNBUSDT", "2022-06-01", "2022-09-01")):
            st_ = int(pd.Timestamp(lo, tz="UTC").timestamp() * 1000)
            en_ = int(pd.Timestamp(hi, tz="UTC").timestamp() * 1000)
            url = (f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}"
                   f"&startTime={st_}&endTime={en_}&limit=1000")
            api = pd.DataFrame([{"t": r["fundingTime"], "r": float(r["fundingRate"])}
                                for r in json.loads(
                                    urllib.request.urlopen(url, timeout=60).read())])
            loc = pd.DataFrame({"t": panels[sym]["f_t"], "r": panels[sym]["f_r"]})
            loc = loc[(loc.t >= st_) & (loc.t < en_)]
            mg = api.merge(loc, on="t", suffixes=("_api", "_loc"))
            dmax = float(np.abs(mg.r_api - mg.r_loc).max()) if len(mg) else float("nan")
            tot_m += len(mg)
            tot_d = max(tot_d, dmax if np.isfinite(dmax) else 0.0)
            bugs["provenance"][f"{sym}|{lo}..{hi}"] = dict(
                n_api=len(api), n_local=len(loc), n_matched=len(mg), max_abs_diff=dmax)
            print(f"    {sym:10s} {lo}..{hi}  api={len(api):4d} local={len(loc):4d} "
                  f"matched={len(mg):4d} max|diff|={dmax:.3e}")
        bugs["provenance"]["total_matched"] = tot_m
        bugs["provenance"]["worst_abs_diff"] = tot_d
        print(f"    -> {tot_m} settlements matched, worst absolute difference {tot_d:.3e} "
              f"({'PASS -- local data IS the exchange data' if tot_d == 0 else 'DIFFERS'})")
    except Exception as exc:                                   # network unavailable
        bugs["provenance"]["error"] = repr(exc)
        print(f"    live check unavailable this run: {exc!r}")

    # (S) DEEP DIVE on the hysteresis hybrid, because [P] came back STRONGLY POSITIVE and a
    #     strongly positive number is a reason to check harder, not to stop checking.
    #
    #     WHAT THIS CONSTRUCTION IS.  Enter when f > +3 bp (the DolphinDB source's entry) and
    #     hold while f merely keeps its sign (the Werapun source's "flipping only on sign
    #     change" hold).  It is therefore a HYBRID OF THE TWO CITED SOURCES rather than a free
    #     parameter invented here -- but it is still NOT the candidate as specified, and the
    #     decision to look at it was made AFTER seeing that the specified rule churned.  It is
    #     reported in full and is explicitly NOT eligible to be called CONFIRMED on this run;
    #     it is a lead that would have to be pre-registered and re-tested.
    print("\n" + "=" * 100)
    print("[S] DEEP DIVE -- hysteresis hybrid (enter f>+3bp, hold while f>0), FULL GATE 4+5")
    print("    NOT the specified rule.  Reported because [P] was strongly positive.")
    print("=" * 100)
    bugs["hysteresis_deep"] = {}

    def gate_report(r, t):
        ppy_ = periods_per_year(t)
        full = mbb_ci(r, ppy_)
        yb_ = by_year(r, t, ppy_)
        if not yb_:
            return None
        by_ = max(yb_, key=lambda y: yb_[y]["ret"])
        msk_ = pd.to_datetime(t, unit="ms", utc=True).year != by_
        ex_ = mbb_ci(r[msk_], periods_per_year(t[msk_]))
        return dict(full=full, ex_best=ex_, best_year=int(by_), by_year=yb_,
                    g4=clears_gate(full), g5=clears_gate(ex_))

    def hyst_series(sym, arm, mode="fixed_coin"):
        pp = panels[sym]
        return run_engine(pp, target_positions_hysteresis(pp["f_r"], False, THRESH, 0.0),
                          k1_of(cost, sym, arm), notional_mode=mode)

    print(f"\n    S1. every cost arm, EW7 portfolio (fixed_coin, as specified)")
    print(f"    {'arm':22s} {'net%/yr':>9s} {'Sh full':>8s} {'ShCIlo':>7s} {'PF full':>8s} "
          f"{'PFCIlo':>7s} {'g4':>5s} | {'best yr':>7s} {'Sh ex':>7s} {'ShCIlo':>7s} "
          f"{'PF ex':>6s} {'PFCIlo':>7s} {'g5':>5s}")
    for arm in COST_ARMS:
        base = panels["BTCUSDT"]["f_t"][1: panels["BTCUSDT"]["f_r"].size]
        acc = np.zeros(base.size)
        for s in CARRY_SYMS:
            acc += hyst_series(s, arm)["r"] / len(CARRY_SYMS)
        g = gate_report(acc, base)
        yrs_ = (base[-1] - base[0]) / (1000 * 86400 * 365.25)
        bugs["hysteresis_deep"][f"PORTFOLIO|{arm}"] = dict(
            net_pct_yr=float(acc.sum() / yrs_ * 100), **g)
        print(f"    {arm:22s} {acc.sum()/yrs_*100:9.2f} {g['full']['sharpe_point']:8.2f} "
              f"{g['full']['sharpe_lo']:7.2f} {g['full']['pf_point']:8.2f} "
              f"{g['full']['pf_lo']:7.2f} {'PASS' if g['g4'] else 'fail':>5s} | "
              f"{g['best_year']:7d} {g['ex_best']['sharpe_point']:7.2f} "
              f"{g['ex_best']['sharpe_lo']:7.2f} {g['ex_best']['pf_point']:6.2f} "
              f"{g['ex_best']['pf_lo']:7.2f} {'PASS' if g['g5'] else 'fail':>5s}")

    print(f"\n    S2. per symbol at the HEADLINE cost arm ({HEADLINE_ARM}), incl. PLACEBOS")
    print(f"    {'symbol':10s} {'trades':>7s} {'net%/yr':>9s} {'Sh full':>8s} {'ShCIlo':>7s} "
          f"{'PF':>6s} {'PFCIlo':>7s} {'g4':>5s} | {'best':>5s} {'Sh ex':>7s} {'ShCIlo':>7s} "
          f"{'PF ex':>6s} {'PFCIlo':>7s} {'g5':>5s}")
    for s in CARRY_SYMS + PLACEBO_SYMS:
        eg = hyst_series(s, HEADLINE_ARM)
        g = gate_report(eg["r"], eg["t_ms"])
        yrs_ = (eg["t_ms"][-1] - eg["t_ms"][0]) / (1000 * 86400 * 365.25)
        bugs["hysteresis_deep"][f"{s}|{HEADLINE_ARM}"] = dict(
            n_trades=len(eg["trades"]), net_pct_yr=float(eg["r"].sum() / yrs_ * 100), **g)
        tag = " PLACEBO" if s in PLACEBO_SYMS else ""
        print(f"    {s:10s} {len(eg['trades']):7d} {eg['r'].sum()/yrs_*100:9.2f} "
              f"{g['full']['sharpe_point']:8.2f} {g['full']['sharpe_lo']:7.2f} "
              f"{g['full']['pf_point']:6.2f} {g['full']['pf_lo']:7.2f} "
              f"{'PASS' if g['g4'] else 'fail':>5s} | {g['best_year']:5d} "
              f"{g['ex_best']['sharpe_point']:7.2f} {g['ex_best']['sharpe_lo']:7.2f} "
              f"{g['ex_best']['pf_point']:6.2f} {g['ex_best']['pf_lo']:7.2f} "
              f"{'PASS' if g['g5'] else 'fail':>5s}{tag}")

    print(f"\n    S3. year-by-year, EW7 portfolio at {HEADLINE_ARM}")
    base = panels["BTCUSDT"]["f_t"][1: panels["BTCUSDT"]["f_r"].size]
    acc = np.zeros(base.size)
    for s in CARRY_SYMS:
        acc += hyst_series(s, HEADLINE_ARM)["r"] / len(CARRY_SYMS)
    yb = by_year(acc, base, periods_per_year(base))
    print(f"    {'year':>6s} {'n':>5s} {'act%':>6s} {'ret%':>9s} {'Sharpe':>8s} {'PF':>8s}")
    for y, v in yb.items():
        print(f"    {y:6d} {v['n']:5d} {v['active_frac']*100:6.1f} {v['ret']*100:9.2f} "
              f"{v['sharpe']:8.2f} {v['pf']:8.2f}")
    bugs["hysteresis_deep"]["portfolio_by_year"] = yb

    print("\n    S4. notional-accounting control + long-block bootstrap (the hold is only a "
          "handful of episodes, so short blocks overstate precision)")
    print(f"    {'what':28s} {'net%/yr':>9s} {'Sharpe':>8s} {'ShCIlo':>7s} {'PF':>7s} "
          f"{'PFCIlo':>7s} {'g4':>5s}")
    for mode in ("fixed_coin", "const_notional"):
        acc2 = np.zeros(base.size)
        for s in CARRY_SYMS:
            acc2 += hyst_series(s, HEADLINE_ARM, mode)["r"] / len(CARRY_SYMS)
        yrs_ = (base[-1] - base[0]) / (1000 * 86400 * 365.25)
        for L in (90, 365, 1095):
            st = mbb_ci(acc2, periods_per_year(base), L=L)
            bugs["hysteresis_deep"][f"portfolio|{mode}|L{L}"] = dict(
                net_pct_yr=float(acc2.sum() / yrs_ * 100), clears_gate4=clears_gate(st), **st)
            print(f"    {mode + ' L=' + str(L):28s} {acc2.sum()/yrs_*100:9.2f} "
                  f"{st['sharpe_point']:8.2f} {st['sharpe_lo']:7.2f} {st['pf_point']:7.2f} "
                  f"{st['pf_lo']:7.2f} {'PASS' if clears_gate(st) else 'fail':>5s}")

    print("\n    S5. trade-level view -- how many independent bets is this really?")
    print(f"    {'symbol':10s} {'trades':>7s} {'win%':>6s} {'best trade%':>12s} "
          f"{'2nd best%':>10s} {'top-1 share of gross gain':>26s}")
    for s in CARRY_SYMS:
        eg = hyst_series(s, HEADLINE_ARM)
        pnl = np.sort(np.array([t["pnl"] for t in eg["trades"]], float))[::-1]
        gg = pnl[pnl > 0].sum()
        bugs["hysteresis_deep"][f"{s}|trades"] = dict(
            n=len(pnl), win_rate=float((pnl > 0).mean()),
            pnl_pct=[float(x * 100) for x in pnl],
            top1_share=float(pnl[0] / gg) if gg > 0 else float("nan"))
        print(f"    {s:10s} {len(pnl):7d} {100*(pnl>0).mean():6.1f} {pnl[0]*100:12.2f} "
              f"{(pnl[1]*100 if len(pnl) > 1 else float('nan')):10.2f} "
              f"{(pnl[0]/gg if gg > 0 else float('nan')):26.3f}")

    # (T) MARGIN VIABILITY of the "1 coin vs 1 coin, no rebalancing" book.  The candidate's own
    #     sizing rule means the USD notional drifts with the coin price while the committed
    #     capital does not.  Binance keeps the SPOT wallet and the USDM-FUTURES wallet
    #     separate, so a rally makes the short-perp leg's unrealised loss grow without bound
    #     against the futures margin, while the offsetting gain sits in the spot wallet.  The
    #     backtest silently assumes that transfer always happens in time.  Quantify it: the
    #     peak price multiple inside each hold IS the peak variation margin, in units of the
    #     committed per-leg capital.
    print("\n[T] margin viability of the specified 'no rebalancing' sizing (hysteresis hold)")
    print(f"    {'symbol':10s} {'trades':>7s} {'max S_t/S_entry':>16s} {'when':>12s} "
          f"{'implied peak perp margin call (x capital)':>42s}")
    bugs["margin_viability"] = {}
    for s in CARRY_SYMS + PLACEBO_SYMS:
        pp = panels[s]
        eg = run_engine(pp, target_positions_hysteresis(pp["f_r"], False, THRESH, 0.0),
                        k1_of(cost, s, HEADLINE_ARM))
        worst_mult, worst_when = 1.0, None
        for tr in eg["trades"]:
            if tr["exit_bar"] is None:
                continue
            seg = pp["S"][tr["entry_bar"]: tr["exit_bar"] + 1]
            m = float(seg.max() / pp["S"][tr["entry_bar"]])
            if m > worst_mult:
                worst_mult = m
                worst_when = str(pd.to_datetime(pp["f_t"][tr["entry_k"]], unit="ms",
                                                utc=True))[:10]
        bugs["margin_viability"][s] = dict(n_trades=len(eg["trades"]),
                                           max_price_multiple=worst_mult,
                                           entry_date=worst_when,
                                           peak_margin_x_capital=worst_mult - 1.0)
        print(f"    {s:10s} {len(eg['trades']):7d} {worst_mult:16.2f} {str(worst_when):>12s} "
              f"{worst_mult - 1.0:42.2f}")
    print("    -> the short-perp leg needs this much extra variation margin, in multiples of the")
    print("       per-leg capital, transferred from the SPOT wallet mid-trade.  Nothing in the")
    print("       candidate's construction provides it, and no backtest here models a failure to")
    print("       deliver it.  const_notional (which rebalances) is the leverage-free reading and")
    print("       is the number to believe: it cuts the hybrid from 14.78%/yr to 8.52%/yr.")

    results["bugs"] = bugs

    # ---------------------------------------------------------------- verdict
    print("\n" + "=" * 100)
    print("VERDICT")
    print("=" * 100)
    hv = "PRIMARY_threshold_longonly"
    port = results["oos"][hv]["PORTFOLIO_EW7"]
    print(f"Headline construction : {hv}, cost arm {HEADLINE_ARM} (TYPICAL: Binance VIP-0 "
          "taker both legs + Roll(1984) half-spreads)")
    print(f"Headline instrument   : equal-weight portfolio of the {len(CARRY_SYMS)} carry symbols")
    f_ = port["full"]
    x_ = port["ex_best_year"]
    print(f"  gate4 FULL     Sharpe {f_['sharpe_point']:.3f} "
          f"[{f_['sharpe_lo']:.3f}, {f_['sharpe_hi']:.3f}]  "
          f"PF {f_['pf_point']:.3f} [{f_['pf_lo']:.3f}, {f_['pf_hi']:.3f}]  "
          f"-> {'PASS' if port['full_passed'] else 'FAIL'}")
    print(f"  gate5 EX-{port['best_year']}  Sharpe {x_['sharpe_point']:.3f} "
          f"[{x_['sharpe_lo']:.3f}, {x_['sharpe_hi']:.3f}]  "
          f"PF {x_['pf_point']:.3f} [{x_['pf_lo']:.3f}, {x_['pf_hi']:.3f}]  "
          f"-> {'PASS' if port['fluke_passed'] else 'FAIL'}")
    per_sym_pass = {s: (results["oos"][hv][s]["full_passed"],
                        results["oos"][hv][s]["fluke_passed"]) for s in CARRY_SYMS}
    print(f"  per-symbol (gate4, gate5): {per_sym_pass}")

    # the SECONDARY (always-on) construction is also gate-eligible -- report it too, so the
    # verdict is not smuggled in by only quoting the variant that lost.
    sv = "SECONDARY_alwayson_longonly"
    sp = results["oos"][sv]["PORTFOLIO_EW7"]
    print(f"  secondary construction ({sv}) portfolio: "
          f"Sharpe {sp['full']['sharpe_point']:.3f} "
          f"[{sp['full']['sharpe_lo']:.3f}, {sp['full']['sharpe_hi']:.3f}]  "
          f"PF {sp['full']['pf_point']:.3f} "
          f"[{sp['full']['pf_lo']:.3f}, {sp['full']['pf_hi']:.3f}]  "
          f"gate4 {'PASS' if sp['full_passed'] else 'FAIL'}, "
          f"gate5 {'PASS' if sp['fluke_passed'] else 'FAIL'}")

    placebo_hits = [f"{v}|{s}" for v, _, _, el in VARIANTS if el for s in PLACEBO_SYMS
                    if results["runs"][v][HEADLINE_ARM][s]["clears_gate4"]]
    placebo_clean = not placebo_hits
    print(f"  placebo clean across BOTH gate-eligible constructions: {placebo_clean}"
          + (f"   HITS: {placebo_hits}" if placebo_hits else ""))
    any_sym_clears = [f"{v}|{s}" for v, _, _, el in VARIANTS if el
                      for s in CARRY_SYMS + ["PORTFOLIO_EW7"]
                      if results["oos"][v][s]["full_passed"] and results["oos"][v][s]["fluke_passed"]]
    print(f"  carry symbols clearing BOTH gate4 and gate5 at the headline cost arm: "
          f"{any_sym_clears if any_sym_clears else 'NONE'}")
    hd = bugs["hysteresis_deep"].get(f"PORTFOLIO|{HEADLINE_ARM}")
    if hd:
        print(f"\n  NON-SPECIFIED HYBRID (enter f>+3bp, hold while f>0) -- reported as a LEAD, "
              f"NOT as this candidate's result:")
        print(f"    gate4 Sharpe {hd['full']['sharpe_point']:.2f} "
              f"[{hd['full']['sharpe_lo']:.2f}, {hd['full']['sharpe_hi']:.2f}]  "
              f"PF {hd['full']['pf_point']:.2f} "
              f"[{hd['full']['pf_lo']:.2f}, {hd['full']['pf_hi']:.2f}] "
              f"-> {'PASS' if hd['g4'] else 'FAIL'}")
        print(f"    gate5 ex-{hd['best_year']} Sharpe {hd['ex_best']['sharpe_point']:.2f} "
              f"[{hd['ex_best']['sharpe_lo']:.2f}, {hd['ex_best']['sharpe_hi']:.2f}]  "
              f"PF {hd['ex_best']['pf_point']:.2f} "
              f"[{hd['ex_best']['pf_lo']:.2f}, {hd['ex_best']['pf_hi']:.2f}] "
              f"-> {'PASS' if hd['g5'] else 'FAIL'}")
        pl = {s: bugs["hysteresis_deep"][f"{s}|{HEADLINE_ARM}"]["g4"] for s in PLACEBO_SYMS}
        print(f"    placebo gate4 (must be False to be clean): {pl}")
        results["hybrid_lead"] = dict(
            description="enter f>+3bp (DolphinDB entry), hold while f>0 (Werapun sign hold); "
                        "NOT the specified rule, exit condition examined only after the "
                        "specified rule was seen to churn -- lead only, never CONFIRMED here",
            gate4=hd["g4"], gate5=hd["g5"], full=hd["full"], ex_best=hd["ex_best"],
            best_year=hd["best_year"], placebo_gate4=pl)

    clears = bool(port["full_passed"] and port["fluke_passed"] and placebo_clean)
    results["verdict"] = dict(headline_variant=hv, headline_cost_arm=HEADLINE_ARM,
                              clears_bar=clears, placebo_clean=placebo_clean,
                              placebo_hits=placebo_hits,
                              carry_symbols_clearing_both_gates=any_sym_clears,
                              portfolio=port["full"], portfolio_ex_best=port["ex_best_year"],
                              secondary_portfolio=sp["full"],
                              secondary_portfolio_ex_best=sp["ex_best_year"])
    print(f"\nCLEARS_BAR = {clears}")

    def _j(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return str(o)

    (RES / "funding_carry_results.json").write_text(json.dumps(results, indent=1, default=_j))
    print(f"\nwrote {RES / 'funding_carry_results.json'}")


if __name__ == "__main__":
    main()
