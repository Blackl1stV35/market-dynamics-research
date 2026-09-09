#!/usr/bin/env python
r"""CEX-vs-DEX PERPETUAL FUNDING DIFFERENTIAL  (Hyperliquid vs Binance USDT-M)

Candidate under test
--------------------
Werapun, Karode, Suaboot, Arpornthip & Sangiamkul (2025), "Exploring risk and return
profiles of funding rate arbitrage on CEX and DEX", *Blockchain: Research and
Applications* (KeAi/Elsevier), doi:10.1016/j.bcra.2025.100354.  Their central claim is
that the SAME delta-neutral funding rule earns a strongly positive Sharpe on
perpetual-DEX venues (Drift 23.55, ApolloX 6.50) and a strongly negative one on CEX
venues (Binance -7.34, BitMEX -7.93).  If that venue asymmetry is real and persistent,
the clean way to isolate it is not to trade either venue alone but to trade the
DIFFERENCE, which is what the primary arm here does.

Mechanism
---------
Two perpetual venues price the same coin's leverage demand differently: thin on-chain
open interest and structurally long-biased retail flow on the DEX versus deep,
two-sided institutional flow on the CEX.  A notional-matched pair -- short the perp on
whichever venue is paying the richer funding, long the perp on the cheaper venue --
harvests the funding SPREAD while the two price legs (both tracking the same coin)
very nearly cancel.  What does NOT cancel is the divergence of the two venues' own
premia between entry and exit; that is charged here as a real cost, never assumed zero.

ARMS
----
PRIMARY_A  (the extracted rule, HEADLINE)
    At each Binance funding settlement boundary t_k, with s(t_k) = f_hl(t_k) - f_bin(t_k)
    where f_hl is the SUM of Hyperliquid funding prints inside the identical wall-clock
    window that Binance's settlement covers:
        pos = +1 (short HL perp, long Binance perp) if s > +c_enter
        pos = -1 (mirror)                           if s < -c_enter
        else hold the prior position while |s| >= c_exit and sign(s) == prior sign,
             otherwise flat.
    c_enter = round-trip pair cost / H, H = expected holding horizon in settlements,
    FIXED EX ANTE at H = 3 (24 h).  Full sweep over H reported.

PRIMARY_B  (structural-persistence variant, disclosed as a variant, not the headline)
    pos = sign(trailing mean of s over the last W = 90 settlements), strictly causal,
    with the same hysteresis dead-band.  This exists because the mechanism above is a
    claim about a PERSISTENT venue asymmetry, and a persistent asymmetry is harvested
    by holding, not by churning.

SECONDARY  (paper-faithful single-venue DEX rule -- explicitly the near-cousin of this
    project's already-REJECTED cycle-1 `paper_candidate_funding_carry_delta_neutral`
    candidate, and reported separately for exactly that reason)
    At each hourly HL settlement: if f_hl > 0 hold long Binance SPOT + short HL perp,
    notional matched; if f_hl < 0 hold the mirror (short spot, charged Binance's public
    VIP-0 margin borrow).  It answers the paper's own causal claim -- does the DEX-side
    funding premium survive costs where the CEX-side one did not -- and is NEVER the
    headline.

WHAT IS REUSED vs BUILT FRESH  (explicit, per the thread's disclosure rule)
--------------------------------------------------------------------------
REUSED (data artifact):  problem7_statarb_perpbasis/results/cost_model.json -- the
    Binance VIP-0 fee constants and the Roll(1984) / live-quote half-spread estimates
    per symbol.  Built 2026-08-06, re-verified against Binance's published schedule
    2026-09-07 by the funding-carry run with zero drift.
REUSED (estimator code, COPIED verbatim with attribution, not imported):  `sharpe`,
    `pfactor`, `mbb_ci`, `periods_per_year` from
    crypto_prop_trading/paper_candidate_funding_carry_delta_neutral.py, so that the
    CI machinery is bit-for-bit the same one every other candidate in this thread was
    judged by.  Copied rather than imported to keep this file self-contained.
REUSED (schema):  the results/QC/bug-block layout of that same funding-carry script.
BUILT FRESH:  the Hyperliquid puller (fetch_hyperliquid_funding.py), the venue
    interval-alignment layer, the HL fee/slippage constants, the cross-venue basis
    divergence charge, and every arm above.  problem7_statarb_* never touched a DEX
    venue, so nothing from its engines applies to the cross-venue leg.

DATA (all real, verified on disk / live 2026-09-09)
--------------------------------------------------
Binance:  data/crypto_perpbasis/{SYM}_funding.csv (real settled funding, 2020-12-31 ->
    2026-07/08), {SYM}_fundinginfo.json (real per-symbol fundingIntervalHours and
    adjustedFundingRateCap -- READ, never hardcoded), {SYM}_perp_1h.csv and
    {SYM}_spot_1h.csv (real klines).
Hyperliquid:  data/crypto_dexfunding/{COIN}_hl_funding.csv -- real fundingRate AND
    premium pulled today from POST api.hyperliquid.xyz/info {"type":"fundingHistory"},
    28 631 rows/coin, 2023-05-12 -> 2026-09-09; plus hl_l2_snapshot.json (live L2 book,
    measured today) and hl_meta.json.

USABLE SPAN AND WHY (do not claim six calendar years):
    Hyperliquid mainnet perp funding begins 2023-05-12; the Binance spot 1-hour series
    needed for the Binance-side basis ends 2026-07-31.  The overlap is therefore
    2023-05-12 -> 2026-07-31, ~3.22 years, so the OOS breakdown is by calendar year with
    the two end years flagged partial: 2023 (from May 12), 2024, 2025, 2026 (to Jul 31).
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
BDATA = ROOT / "data" / "crypto_perpbasis"
HDATA = ROOT / "data" / "crypto_dexfunding"
COST_JSON = ROOT / "applications" / "problem7_statarb_perpbasis" / "results" / "cost_model.json"
RES = HERE / "results_cex_dex_funding_differential"
RES.mkdir(exist_ok=True)

HOUR_MS = 3_600_000

# --------------------------------------------------------------------------- config
PAIRS = [("BTCUSDT", "BTC"), ("ETHUSDT", "ETH"), ("SOLUSDT", "SOL"),
         ("DOGEUSDT", "DOGE"), ("XRPUSDT", "XRP")]

# ---- EX-ANTE parameters.  Declared here, before any result is seen, exactly as the
#      pre-registration requires.  The sweeps below are reported as sensitivity, the
#      headline is the H_EXANTE / EXIT_FRAC / W_EXANTE row.
H_EXANTE = 3            # expected holding horizon, settlements (3 x 8h = 24h)
H_SWEEP = (1, 3, 6, 12, 24, 45, 90)
EXIT_FRAC = 0.5         # c_exit = EXIT_FRAC * c_enter  (hysteresis dead-band)
W_EXANTE = 90           # PRIMARY_B trailing-mean window, settlements (30 days)
W_SWEEP = (30, 90, 180)

BOOT_B = 5000
BOOT_L = 90             # 90 settlements = 30 days (identical to the funding-carry run)
BOOT_L_ALT = (30, 180)
SEED = 20260909

# ---------------------------------------------------------------- fee verification
# Hyperliquid: fetched TODAY, 2026-09-09, and NOT taken from the survey's assumption.
# Two independent reads, in agreement:
#   (a) AUTHORITATIVE -- the exchange's own public API,
#       POST https://api.hyperliquid.xyz/info {"type":"userFees","user":<any address>}
#       -> feeSchedule {"cross":"0.00045","add":"0.00015",
#                       "spotCross":"0.0007","spotAdd":"0.0004"}
#       i.e. base-tier perps TAKER 0.045 % / MAKER 0.015 %.
#   (b) https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees  (Tier 0:
#       maker 0.015 %, taker 0.045 %), corroborated by 2026 third-party summaries.
FEE_HL_TAKER = 0.00045
FEE_HL_MAKER = 0.00015
FEE_HL_SPOT_TAKER = 0.00070          # not used by any arm here; recorded for completeness
FEE_VERIFICATION = {
    "checked_utc": "2026-09-09",
    "hyperliquid_perp_base_tier_maker_taker": "0.015% / 0.045%",
    "hyperliquid_source_primary": (
        "AUTHORITATIVE, exchange's own public API: POST https://api.hyperliquid.xyz/info "
        "{'type':'userFees','user':'0x00..01'} returned feeSchedule "
        "{'cross':'0.00045','add':'0.00015','spotCross':'0.0007','spotAdd':'0.0004'} "
        "on 2026-09-09.  'cross' = taker, 'add' = maker.  This is a direct read of the "
        "live schedule, NOT a scrape of a marketing page."),
    "hyperliquid_source_secondary": (
        "https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees fetched 2026-09-09: "
        "Tier 0 perps maker 0.015% / taker 0.045%.  Agrees with the API."),
    "hyperliquid_discounts_NOT_taken": (
        "HYPE-staking discounts (up to 40% at Diamond, >500k HYPE) and referral discounts "
        "exist but are NOT applied in any arm -- assuming them would be inventing a cheaper "
        "cost basis than a plain retail account gets."),
    "hyperliquid_funding_mechanics_source": (
        "https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding fetched 2026-09-09: "
        "F = P + clamp(interest - P, -0.0005, +0.0005) with interest = 0.01%/8h "
        "(= 0.00125%/h = 0.0000125 per hourly print), paid HOURLY at 1/8 of the 8h rate, "
        "capped at 4%/hour.  NOTE: this is the SAME formula family Binance uses with the "
        "SAME 0.01%/8h interest baseline -- hence bug-class (2) below."),
    "binance_reused_constants": (
        "problem7_statarb_perpbasis/results/cost_model.json, built 2026-08-06, re-verified "
        "against Binance's published VIP-0 schedule on 2026-09-07 by this thread's "
        "funding-carry run with ZERO drift: spot 0.100%/0.100% (BNB 25% off), USDT-M "
        "futures maker 0.0200% / taker 0.0500% (BNB 10% off)."),
    "hl_slippage": (
        "MEASURED TODAY from a real live L2 book snapshot "
        "(POST /info {'type':'l2Book','coin':...}) at an assumed $100k clip, stored in "
        "data/crypto_dexfunding/hl_l2_snapshot.json.  DISCLOSED as measured in the "
        "held-out calendar period -- it is a cost input, never an outcome; same "
        "disclosure class as the Binance cost model's 'quoted_today' arm."),
}
ASSUMED_CLIP_USD = 100_000

# Binance cross-margin VIP-0 daily borrow rates, pulled 2026-09-07 from the public
# endpoint https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/list-all by this
# thread's funding-carry run.  REUSED verbatim; charged only on a SHORT-SPOT leg, which
# only the SECONDARY both-sides arm ever holds.
BORROW_DAILY_VIP0 = {"BTC": 0.00001202, "ETH": 0.00006048, "SOL": 0.00015181,
                     "DOGE": 0.00009321, "XRP": 0.00009678}

# HL documented funding constants (used only for the formula-artifact / cap bug checks)
HL_INTEREST_PER_HOUR = 0.0000125
HL_INTEREST_PER_8H = 0.0001
HL_CLAMP_8H = 0.0005
HL_CAP_PER_HOUR = 0.04


# ================================================================= estimator helpers
# COPIED VERBATIM (attribution above) from
# crypto_prop_trading/paper_candidate_funding_carry_delta_neutral.py so this candidate is
# judged by bit-for-bit the same CI machinery as every other candidate in this thread.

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
           seed: int = SEED) -> dict:
    """95 % moving-block-bootstrap CI on annualised Sharpe and profit factor."""
    n = r.size
    if n < 8 or r.std(ddof=1) == 0:          # degenerate / all-flat arm
        return dict(sharpe_point=float("nan"), pf_point=float("nan"),
                    sharpe_lo=float("nan"), sharpe_hi=float("nan"),
                    pf_lo=float("nan"), pf_hi=float("nan"),
                    block_len=int(L), n_boot=0, n=int(n), degenerate=True)
    L = min(L, max(2, n // 4))
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    chunk = max(25, int(6e6 // max(1, nb * L)))          # RAM-aware (7.3 GB laptop)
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
    """RIGOR GATE step 4: BOTH CIs must exclude breakeven."""
    return bool(st["sharpe_lo"] > 0.0 and st["pf_lo"] > 1.0)


def by_year(r: np.ndarray, t_ms: np.ndarray, ppy: float) -> dict:
    yr = pd.to_datetime(t_ms, unit="ms", utc=True).year
    out = {}
    for y in sorted(set(yr)):
        m = yr == y
        if m.sum() < 30:
            continue
        rr = r[m]
        out[int(y)] = dict(n=int(m.sum()), ret_pct=float(rr.sum() * 100),
                           sharpe=sharpe(rr, ppy), pf=pfactor(rr),
                           active_frac=float((rr != 0).mean()))
    return out


# ===================================================================== data loading

def _read_binance_funding(sym: str) -> pd.DataFrame:
    d = pd.read_csv(BDATA / f"{sym}_funding.csv")
    tail = BDATA / f"{sym}_funding_tail_20260908.csv"
    if tail.exists():
        t = pd.read_csv(tail)
        d = pd.concat([d[["funding_time_ms", "funding_rate"]],
                       t[["funding_time_ms", "funding_rate"]]], ignore_index=True)
    d = d[["funding_time_ms", "funding_rate"]].drop_duplicates("funding_time_ms")
    return d.sort_values("funding_time_ms").reset_index(drop=True)


def _read_klines(sym: str, leg: str) -> pd.DataFrame:
    d = pd.read_csv(BDATA / f"{sym}_{leg}_1h.csv",
                    usecols=["open_time_ms", "open", "close"])
    tail = BDATA / f"{sym}_{leg}_1h_tail_20260908.csv"
    if tail.exists():
        t = pd.read_csv(tail, usecols=["open_time_ms", "open", "close"])
        d = pd.concat([d, t], ignore_index=True)
    return d.drop_duplicates("open_time_ms").sort_values("open_time_ms").reset_index(drop=True)


def build_panel(sym: str, coin: str) -> dict:
    """Align the two venues onto Binance's OWN settlement grid.

    f_hl(t_k) = SUM of every Hyperliquid funding print in the half-open wall-clock
    window (t_{k-1}, t_k] that Binance's settlement at t_k covers.  The window length
    comes from the symbol's real fundingIntervalHours -- never hardcoded to 8 -- and the
    HL side is aggregated by TIMESTAMP, so it is automatically correct across HL's own
    8-hourly (launch, 2023-05/07) and hourly (mid-2023 onward) regimes.
    """
    info = json.loads((BDATA / f"{sym}_fundinginfo.json").read_text())
    iv_h = int(info["fundingIntervalHours"])
    cap = float(info["adjustedFundingRateCap"])
    floor = float(info["adjustedFundingRateFloor"])

    bf = _read_binance_funding(sym)
    hl = pd.read_csv(HDATA / f"{coin}_hl_funding.csv")
    hl["funding_rate"] = hl["funding_rate"].astype(float)
    hl["premium"] = pd.to_numeric(hl["premium"], errors="coerce")

    perp = _read_klines(sym, "perp")
    spot = _read_klines(sym, "spot")
    kl = perp.merge(spot, on="open_time_ms", suffixes=("_p", "_s"))
    # basis available AT time t = close of the bar that ENDS at t  (open_time == t - 1h)
    kl["end_ms"] = kl["open_time_ms"] + HOUR_MS
    kl["basis_bin"] = kl["close_p"] / kl["close_s"] - 1.0
    # off-by-one alternative: the OPEN of the bar that STARTS at t
    kl["basis_bin_alt"] = kl["open_p"] / kl["open_s"] - 1.0
    basis_at = dict(zip(kl["end_ms"].values, kl["basis_bin"].values))
    basis_alt_at = dict(zip(kl["open_time_ms"].values, kl["basis_bin_alt"].values))

    # snap everything to the hour so ms jitter (Binance ...009, HL ...048) cannot bite
    bf["hr"] = (bf["funding_time_ms"] // HOUR_MS) * HOUR_MS
    hl["hr"] = (hl["time_ms"] // HOUR_MS) * HOUR_MS
    hl_sum = hl.groupby("hr")["funding_rate"].sum()
    hl_cnt = hl.groupby("hr")["funding_rate"].size()
    hl_prem = hl.groupby("hr")["premium"].last()

    hl_hours = np.sort(hl["hr"].unique())
    hl_lo, hl_hi = hl_hours[0], hl_hours[-1]
    kl_hi = int(kl["end_ms"].max())

    rows = []
    prev_t = None
    for t, fb in zip(bf["hr"].values, bf["funding_rate"].values):
        if prev_t is None:
            prev_t = t
            continue
        gap_h = (t - prev_t) // HOUR_MS
        if gap_h != iv_h:                       # Binance settlement gap anomaly -> skip
            prev_t = t
            continue
        if t < hl_lo or t > min(hl_hi, kl_hi):
            prev_t = t
            continue
        win = np.arange(prev_t + HOUR_MS, t + HOUR_MS, HOUR_MS)
        got = [h for h in win if h in hl_sum.index]
        if not got:
            prev_t = t
            continue
        n_prints = int(sum(hl_cnt.get(h, 0) for h in got))
        f_hl = float(sum(hl_sum.get(h, 0.0) for h in got))
        # HL coverage: hourly regime needs ~all iv_h prints; launch 8h regime gives 1
        # print landing exactly on t.  Anything else is an incomplete window.
        complete = (n_prints >= iv_h - 1) or (n_prints == 1 and got[-1] == t)
        prem = hl_prem.get(got[-1], np.nan)
        b = basis_at.get(int(t), np.nan)
        b_alt = basis_alt_at.get(int(t), np.nan)
        rows.append((t, float(fb), f_hl, n_prints, bool(complete),
                     float(prem), float(b), float(b_alt)))
        prev_t = t

    df = pd.DataFrame(rows, columns=["t_ms", "f_bin", "f_hl", "n_hl_prints",
                                     "complete", "prem_hl", "basis_bin", "basis_bin_alt"])
    df = df[df["complete"] & np.isfinite(df["prem_hl"]) & np.isfinite(df["basis_bin"])]
    df = df.reset_index(drop=True)
    df["s"] = df["f_hl"] - df["f_bin"]
    df["d"] = df["prem_hl"] - df["basis_bin"]            # cross-venue mark divergence
    df["d_alt"] = df["prem_hl"] - df["basis_bin_alt"]
    return dict(sym=sym, coin=coin, iv_h=iv_h, cap=cap, floor=floor, df=df,
                n_raw_bin=len(bf), n_raw_hl=len(hl))


# ========================================================================== costs

def cost_constants(cost_json: dict, l2: dict, sym: str, coin: str) -> dict:
    """One-way cost of ONE unit of the CROSS-VENUE PAIR (one HL perp trade + one
    Binance perp trade), under the three disclosed scenarios."""
    ps = cost_json["per_symbol"][sym]
    hs_bin_roll = float(ps["roll_hs_perp"])        # in-sample Roll(1984), UPPER bound
    hs_bin_live = float(ps["live_hs_perp"])        # quoted today
    hs_bin = max(hs_bin_roll, float(ps["halftick_perp"]))
    b = l2["books"][coin]
    hs_hl = float(b["half_spread_frac"])
    slip_hl = float(b["sweep"][str(ASSUMED_CLIP_USD)])
    if not np.isfinite(slip_hl):
        slip_hl = 5 * hs_hl
    fee_bin_taker, fee_bin_maker = 0.00050, 0.00020
    bnb_perp = 0.10
    return {
        # maker on BOTH legs, BNB discount on the Binance leg, no spread crossed
        "optimistic": FEE_HL_MAKER + fee_bin_maker * (1 - bnb_perp),
        # taker on ONE leg (Binance, the deeper book) + its half-spread; HL passive
        "typical": FEE_HL_MAKER + fee_bin_taker + hs_bin,
        # taker BOTH legs + 2x measured slippage on each
        "pessimistic": (FEE_HL_TAKER + 2 * (hs_hl + slip_hl)
                        + fee_bin_taker + 2 * hs_bin),
        "_parts": dict(hs_bin_roll=hs_bin_roll, hs_bin_live=hs_bin_live, hs_bin_used=hs_bin,
                       hs_hl_live=hs_hl, slip_hl_100k=slip_hl,
                       fee_hl_maker=FEE_HL_MAKER, fee_hl_taker=FEE_HL_TAKER,
                       fee_bin_maker=fee_bin_maker, fee_bin_taker=fee_bin_taker),
    }


def cost_constants_secondary(cost_json: dict, l2: dict, sym: str, coin: str) -> dict:
    """One-way cost of the SECONDARY arm's unit: one Binance SPOT trade + one HL perp."""
    ps = cost_json["per_symbol"][sym]
    hs_spot = max(float(ps["roll_hs_spot"]), float(ps["halftick_spot"]))
    b = l2["books"][coin]
    hs_hl = float(b["half_spread_frac"])
    slip_hl = float(b["sweep"][str(ASSUMED_CLIP_USD)])
    if not np.isfinite(slip_hl):
        slip_hl = 5 * hs_hl
    fee_sp_taker, fee_sp_maker, bnb_spot = 0.00100, 0.00100, 0.25
    return {
        "optimistic": FEE_HL_MAKER + fee_sp_maker * (1 - bnb_spot),
        "typical": FEE_HL_MAKER + fee_sp_taker * (1 - bnb_spot) + hs_spot,
        "pessimistic": (FEE_HL_TAKER + 2 * (hs_hl + slip_hl)
                        + fee_sp_taker + 2 * hs_spot),
    }


# ========================================================================== signal

def positions_threshold(s: np.ndarray, c_enter: float, c_exit: float) -> np.ndarray:
    """STRICTLY CAUSAL.  pos[k] is decided from s[0..k] only and earns over (k, k+1]."""
    pos = np.zeros(s.size)
    p = 0.0
    for k in range(s.size):
        x = s[k]
        if x > c_enter:
            p = 1.0
        elif x < -c_enter:
            p = -1.0
        elif p != 0.0 and (abs(x) < c_exit or np.sign(x) != p):
            p = 0.0
        pos[k] = p
    return pos


def positions_trailing_sign(s: np.ndarray, w: int, c_enter: float,
                            c_exit: float) -> np.ndarray:
    """STRICTLY CAUSAL trailing-mean-sign.  m[k] uses s[k-w+1..k] inclusive, i.e. only
    realised data at or before the decision boundary; pos[k] earns over (k, k+1]."""
    cs = np.concatenate([[0.0], np.cumsum(s)])
    m = np.full(s.size, np.nan)
    for k in range(s.size):
        lo = max(0, k - w + 1)
        m[k] = (cs[k + 1] - cs[lo]) / (k + 1 - lo)
    pos = np.zeros(s.size)
    p = 0.0
    for k in range(s.size):
        if k < w - 1:                      # warm-up: no position until the window is full
            pos[k] = 0.0
            continue
        x = m[k]
        if x > c_enter:
            p = 1.0
        elif x < -c_enter:
            p = -1.0
        elif p != 0.0 and (abs(x) < c_exit or np.sign(x) != p):
            p = 0.0
        pos[k] = p
    return pos, m


# ========================================================================== engine

def run_pair(df: pd.DataFrame, pos: np.ndarray, k1: float,
             div_mult: float = 1.0) -> dict:
    """Cross-venue pair P&L, per unit of ONE-LEG notional, per settlement.

    pos[k] = +1 means SHORT the HL perp and LONG the Binance perp, matched 1:1 in USD.
    Over (t_k, t_{k+1}] that position:
        RECEIVES the HL funding settled at t_{k+1}   (+f_hl, longs pay shorts)
        PAYS    the Binance funding settled at t_{k+1} (-f_bin)
        => funding leg = pos[k] * s[k+1]
    and its two price legs cancel except for the change in the venues' relative premium
        price leg = -pos[k] * (d[k+1] - d[k])
    Turnover cost is charged AT t_k on the change from pos[k-1] to pos[k].
    """
    s = df["s"].values
    d = df["d"].values
    n = s.size
    prev = np.concatenate([[0.0], pos[:-1]])
    turn = np.abs(pos - prev)
    fund = np.zeros(n)
    price = np.zeros(n)
    fund[:-1] = pos[:-1] * s[1:]
    price[:-1] = -pos[:-1] * (d[1:] - d[:-1]) * div_mult
    cost = -k1 * turn
    r = fund + price + cost
    r = r[:-1]                                   # last step has no realised next window
    return dict(r=r, t_ms=df["t_ms"].values[:-1],
                fund=fund[:-1], price=price[:-1], cost=cost[:-1],
                pos=pos[:-1], turnover=float(turn[:-1].sum()),
                n_trades=int((turn[:-1] > 0).sum()),
                active_frac=float((pos[:-1] != 0).mean()))


def run_pair_independent(df: pd.DataFrame, pos: np.ndarray, k1: float) -> np.ndarray:
    """BUG-CLASS CHECK: a second, deliberately different implementation of the same
    P&L (explicit python loop, explicit running position, costs booked separately)."""
    s = df["s"].tolist()
    d = df["d"].tolist()
    out = []
    held = 0.0
    for k in range(len(s) - 1):
        want = pos[k]
        c = k1 * abs(want - held)
        held = want
        funding = held * s[k + 1]
        pricepnl = -held * (d[k + 1] - d[k])
        out.append(funding + pricepnl - c)
    return np.asarray(out)


def run_secondary(hl: pd.DataFrame, pos: np.ndarray, k1: float,
                  borrow_hourly: float) -> dict:
    """SECONDARY arm, on HL's OWN hourly grid.
    pos = +1: long Binance SPOT + short HL perp  -> receives f_hl, pays d(prem_hl)
    pos = -1: short Binance SPOT + long HL perp  -> pays f_hl, plus coin borrow cost
    """
    f = hl["f_hl"].values
    p = hl["prem_hl"].values
    n = f.size
    prev = np.concatenate([[0.0], pos[:-1]])
    turn = np.abs(pos - prev)
    fund = np.zeros(n)
    price = np.zeros(n)
    fund[:-1] = pos[:-1] * f[1:]
    price[:-1] = -pos[:-1] * (p[1:] - p[:-1])
    borrow = -borrow_hourly * (pos < 0).astype(float)     # only the short-spot side
    r = (fund + price + borrow - k1 * turn)[:-1]
    return dict(r=r, t_ms=hl["t_ms"].values[:-1], pos=pos[:-1],
                n_trades=int((turn[:-1] > 0).sum()),
                active_frac=float((pos[:-1] != 0).mean()),
                fund=fund[:-1], price=price[:-1], cost=(-k1 * turn)[:-1],
                borrow=borrow[:-1])


# =========================================================================== QC

def qc_block(panels: dict, raw_hl: dict) -> dict:
    q = {}

    # ---- (1) FUNDING-INTERVAL ALIGNMENT -------------------------------------------
    iv = {}
    for sym, P in panels.items():
        df = P["df"]
        iv[sym] = dict(
            binance_fundingIntervalHours_FROM_JSON=P["iv_h"],
            binance_cap_FROM_JSON=P["cap"], binance_floor_FROM_JSON=P["floor"],
            aligned_settlements=int(len(df)),
            hl_prints_per_window_counts={str(k): int(v) for k, v in
                                         df["n_hl_prints"].value_counts().items()},
            first_utc=str(pd.to_datetime(df["t_ms"].iloc[0], unit="ms", utc=True)),
            last_utc=str(pd.to_datetime(df["t_ms"].iloc[-1], unit="ms", utc=True)))
    q["interval_alignment"] = iv
    q["hl_raw_gap_regimes"] = {}
    for coin, h in raw_hl.items():
        g = np.diff(h["time_ms"].values) / HOUR_MS
        vc = pd.Series(np.round(g, 2)).value_counts()
        q["hl_raw_gap_regimes"][coin] = {
            "distinct_gap_hours_top": {str(k): int(v) for k, v in vc.head(6).items()},
            "n_8h_gaps": int((np.round(g, 2) == 8.0).sum()),
            "n_1h_gaps": int((np.round(g, 2) == 1.0).sum()),
            "regime_note": ("HL prints are 8-HOURLY at mainnet launch and HOURLY from "
                            "mid-2023.  The aligner sums by TIMESTAMP inside each Binance "
                            "window, so both regimes are handled without a hardcoded 8h.")}

    # ---- (2) FORMULA-ARTIFACT CHECK (shared 0.01%/8h interest baseline) -----------
    fa = {}
    for sym, P in panels.items():
        df = P["df"]
        h = raw_hl[P["coin"]]
        hr = h["funding_rate"].values
        gaps = np.concatenate([[np.nan], np.diff(h["time_ms"].values) / HOUR_MS])
        hourly = np.isclose(gaps, 1.0, atol=0.1)
        at_base_hr = np.isclose(hr[hourly], HL_INTEREST_PER_HOUR, rtol=0, atol=1e-12)
        # baseline the two venues SHARE, expressed per Binance settlement window
        base_per_window = HL_INTEREST_PER_8H * (P["iv_h"] / 8.0)
        s = df["s"].values
        f_hl, f_bin = df["f_hl"].values, df["f_bin"].values
        # decomposition: what the spread would be if BOTH venues sat exactly on the
        # shared baseline is identically zero, so any non-zero mean spread is premium-driven
        s_if_both_baseline = 0.0
        fa[sym] = dict(
            hl_frac_prints_exactly_at_hourly_baseline=float(at_base_hr.mean()),
            bin_frac_settlements_exactly_at_baseline=float(
                np.isclose(f_bin, base_per_window, atol=1e-12).mean()),
            both_at_baseline_frac=float((np.isclose(f_hl, base_per_window, atol=1e-9)
                                         & np.isclose(f_bin, base_per_window,
                                                      atol=1e-12)).mean()),
            spread_if_both_on_baseline=s_if_both_baseline,
            mean_s_all=float(s.mean()),
            mean_s_when_both_on_baseline=float(
                s[np.isclose(f_hl, base_per_window, atol=1e-9)
                  & np.isclose(f_bin, base_per_window, atol=1e-12)].mean())
            if (np.isclose(f_hl, base_per_window, atol=1e-9)
                & np.isclose(f_bin, base_per_window, atol=1e-12)).any() else None,
            mean_f_hl_per_window=float(f_hl.mean()),
            mean_f_bin_per_window=float(f_bin.mean()),
            shared_baseline_per_window=base_per_window,
            hl_mean_vs_baseline=float(f_hl.mean() - base_per_window),
            bin_mean_vs_baseline=float(f_bin.mean() - base_per_window),
            f_hl_ann_pct=float(f_hl.mean() * (8766.0 / P["iv_h"]) * 100),
            f_bin_ann_pct=float(f_bin.mean() * (8766.0 / P["iv_h"]) * 100),
            s_ann_pct=float(s.mean() * (8766.0 / P["iv_h"]) * 100),
            frac_windows_s_positive=float((s > 0).mean()),
            corr_s_with_prem_divergence=float(np.corrcoef(s, df["d"].values)[0, 1]),
            verdict=("premium-driven if the shared baseline nets to zero AND the mean "
                     "spread is non-zero AND s correlates with the premium divergence"))
    q["formula_artifact"] = fa

    # ---- (3) CAP / CLAMP ARTIFACT CHECK -------------------------------------------
    cap = {}
    for sym, P in panels.items():
        df = P["df"]
        h = raw_hl[P["coin"]]
        hr = h["funding_rate"].values
        s = df["s"].values
        f_bin = df["f_bin"].values
        at_bin_cap = (np.isclose(f_bin, P["cap"], rtol=1e-6)
                      | np.isclose(f_bin, P["floor"], rtol=1e-6))
        near_hl_cap = np.abs(hr) >= 0.9 * HL_CAP_PER_HOUR
        top = np.argsort(-np.abs(s))[:50]
        cap[sym] = dict(
            binance_cap=P["cap"], binance_floor=P["floor"],
            frac_binance_at_cap=float(at_bin_cap.mean()),
            hl_documented_cap_per_hour=HL_CAP_PER_HOUR,
            frac_hl_prints_near_cap=float(near_hl_cap.mean()),
            max_abs_hl_print=float(np.abs(hr).max()),
            frac_of_top50_abs_spread_windows_with_binance_at_cap=float(
                at_bin_cap[top].mean()),
            note=("If the extreme spreads were cap artifacts, the top-|s| windows would "
                  "be dominated by a capped Binance rate.  Reported so the reader can "
                  "see whether they are."))
    q["cap_artifact"] = cap

    # ---- (4) SIGN CONVENTION (structural) ------------------------------------------
    sg = {}
    for sym, P in panels.items():
        df = P["df"]
        sg[sym] = dict(
            corr_f_hl_with_hl_premium=float(np.corrcoef(df["f_hl"], df["prem_hl"])[0, 1]),
            corr_f_bin_with_bin_basis=float(np.corrcoef(df["f_bin"], df["basis_bin"])[0, 1]),
            mean_f_hl_when_prem_pos=float(df["f_hl"][df["prem_hl"] > 0].mean()),
            mean_f_hl_when_prem_neg=float(df["f_hl"][df["prem_hl"] < 0].mean()),
            interpretation=("Both correlations must be POSITIVE: a perp trading above its "
                            "index carries positive funding, longs pay shorts, and the "
                            "SHORT leg on that venue RECEIVES.  That is the sign the "
                            "engine books (pos=+1 short-HL earns +f_hl)."))
    q["sign_convention"] = sg
    return q


# ========================================================================== main

def summarize(res: dict, ppy: float, label: str) -> dict:
    st = mbb_ci(res["r"], ppy)
    st.update(
        label=label,
        net_pct_per_yr_1leg=float(res["r"].mean() * ppy * 100),
        net_pct_per_yr_grossnotional=float(res["r"].mean() * ppy * 100 / 2.0),
        funding_pct_per_yr=float(res["fund"].mean() * ppy * 100),
        price_divergence_pct_per_yr=float(res["price"].mean() * ppy * 100),
        cost_pct_per_yr=float(res["cost"].mean() * ppy * 100),
        n_trades=res["n_trades"], turnover=res["turnover"] if "turnover" in res else None,
        active_frac=res["active_frac"],
        rotations_per_yr=float(res["n_trades"] / (res["r"].size / ppy)),
        clears_gate4=clears_gate(st))
    return st


def main() -> None:
    t0 = dt.datetime.now(dt.timezone.utc)
    cost_json = json.loads(COST_JSON.read_text())
    l2 = json.loads((HDATA / "hl_l2_snapshot.json").read_text())

    out = {"candidate": "CEX-vs-DEX Perpetual Funding Differential (Hyperliquid vs Binance)",
           "source_paper": ("Werapun, Karode, Suaboot, Arpornthip & Sangiamkul (2025), "
                            "Blockchain: Research and Applications, "
                            "doi:10.1016/j.bcra.2025.100354"),
           "run_utc": t0.isoformat(),
           "fee_verification": FEE_VERIFICATION,
           "exante_parameters": dict(H_EXANTE=H_EXANTE, EXIT_FRAC=EXIT_FRAC,
                                     W_EXANTE=W_EXANTE, H_SWEEP=list(H_SWEEP),
                                     W_SWEEP=list(W_SWEEP), BOOT_L=BOOT_L,
                                     BOOT_B=BOOT_B, SEED=SEED,
                                     assumed_clip_usd=ASSUMED_CLIP_USD)}

    # ---------------- load ---------------------------------------------------------
    panels, raw_hl, costs, costs_sec = {}, {}, {}, {}
    print("=" * 100)
    print("LOADING + ALIGNING  (Binance settlement grid, HL summed by real timestamps)")
    print("=" * 100)
    for sym, coin in PAIRS:
        P = build_panel(sym, coin)
        panels[sym] = P
        raw_hl[coin] = pd.read_csv(HDATA / f"{coin}_hl_funding.csv")
        costs[sym] = cost_constants(cost_json, l2, sym, coin)
        costs_sec[sym] = cost_constants_secondary(cost_json, l2, sym, coin)
        df = P["df"]
        print(f"  {sym:9s}/{coin:5s} iv={P['iv_h']}h  n={len(df):5d}  "
              f"{str(pd.to_datetime(df['t_ms'].iloc[0], unit='ms', utc=True))[:10]} -> "
              f"{str(pd.to_datetime(df['t_ms'].iloc[-1], unit='ms', utc=True))[:10]}  "
              f"mean_s={df['s'].mean()*1e4:+.3f}bp/{P['iv_h']}h "
              f"({df['s'].mean()*(8766/P['iv_h'])*100:+.2f}%/yr)  "
              f"k1_typ={costs[sym]['typical']*1e4:.2f}bp")

    out["cost_constants"] = {s: {k: v for k, v in c.items()} for s, c in costs.items()}
    out["cost_constants_secondary"] = costs_sec

    # ---------------- QC -----------------------------------------------------------
    print()
    print("=" * 100)
    print("QC / BUG-CLASS BLOCKS")
    print("=" * 100)
    out["qc"] = qc_block(panels, raw_hl)
    for sym in panels:
        fa = out["qc"]["formula_artifact"][sym]
        print(f"  [2] {sym:9s} f_hl={fa['f_hl_ann_pct']:+7.3f}%/yr  "
              f"f_bin={fa['f_bin_ann_pct']:+7.3f}%/yr  s={fa['s_ann_pct']:+7.3f}%/yr  "
              f"s>0 in {fa['frac_windows_s_positive']*100:5.1f}% of windows  "
              f"HL at baseline {fa['hl_frac_prints_exactly_at_hourly_baseline']*100:4.1f}%  "
              f"corr(s,d)={fa['corr_s_with_prem_divergence']:+.3f}")
    for sym in panels:
        cp = out["qc"]["cap_artifact"][sym]
        print(f"  [3] {sym:9s} binance at cap {cp['frac_binance_at_cap']*100:.3f}%  "
              f"top50|s| with capped binance {cp['frac_of_top50_abs_spread_windows_with_binance_at_cap']*100:.1f}%  "
              f"max|HL print|={cp['max_abs_hl_print']:.5f} (cap {HL_CAP_PER_HOUR})")
    for sym in panels:
        sg = out["qc"]["sign_convention"][sym]
        print(f"  [4] {sym:9s} corr(f_hl,prem_hl)={sg['corr_f_hl_with_hl_premium']:+.3f}  "
              f"corr(f_bin,basis_bin)={sg['corr_f_bin_with_bin_basis']:+.3f}")

    # ---------------- PRIMARY arms -------------------------------------------------
    arms = {}
    for arm in ("PRIMARY_A_threshold", "PRIMARY_B_trailing_sign"):
        arms[arm] = {}
        for scen in ("optimistic", "typical", "pessimistic"):
            arms[arm][scen] = {}

    port_series = {}
    print()
    print("=" * 100)
    print("PRIMARY ARMS  (headline = PRIMARY_A_threshold / typical / H=3)")
    print("=" * 100)
    for scen in ("optimistic", "typical", "pessimistic"):
        for arm in ("PRIMARY_A_threshold", "PRIMARY_B_trailing_sign"):
            print(f"\n--- {arm}   cost scenario = {scen.upper()}"
                  f"{'   <-- HEADLINE' if (arm=='PRIMARY_A_threshold' and scen=='typical') else ''}")
            per_sym = {}
            common = None
            ser = {}
            for sym, coin in PAIRS:
                P = panels[sym]
                df = P["df"]
                k1 = costs[sym][scen]
                c_enter = 2 * k1 / H_EXANTE
                c_exit = EXIT_FRAC * c_enter
                if arm == "PRIMARY_A_threshold":
                    pos = positions_threshold(df["s"].values, c_enter, c_exit)
                else:
                    # PRIMARY_B holds for W settlements by construction, so its
                    # break-even threshold amortises the SAME round-trip cost over W,
                    # not over H.  (Using H here makes the arm identically flat at
                    # typical cost -- a specification bug, not a result.)
                    c_enter = 2 * k1 / W_EXANTE
                    c_exit = EXIT_FRAC * c_enter
                    pos, _ = positions_trailing_sign(df["s"].values, W_EXANTE,
                                                     c_enter, c_exit)
                res = run_pair(df, pos, k1)
                ppy = 8766.0 / P["iv_h"]
                st = summarize(res, ppy, f"{arm}|{scen}|{sym}")
                st["c_enter_bp"] = c_enter * 1e4
                st["c_exit_bp"] = c_exit * 1e4
                st["k1_bp"] = k1 * 1e4
                st["roundtrip_bp"] = 2 * k1 * 1e4
                st["by_year"] = by_year(res["r"], res["t_ms"], ppy)
                # fluke-window check (gate 5): drop the single best calendar year
                yrs = st["by_year"]
                if yrs:
                    best = max(yrs, key=lambda y: yrs[y]["ret_pct"])
                    m = pd.to_datetime(res["t_ms"], unit="ms", utc=True).year != best
                    if m.sum() > 200:
                        exb = mbb_ci(res["r"][m], ppy)
                        exb["excluded_year"] = int(best)
                        exb["clears_gate4"] = clears_gate(exb)
                        st["ex_best_year"] = exb
                per_sym[sym] = st
                ser[sym] = pd.Series(res["r"], index=res["t_ms"])
                print(f"   {sym:9s} net={st['net_pct_per_yr_1leg']:+7.3f}%/yr "
                      f"(fund {st['funding_pct_per_yr']:+6.3f} / basis "
                      f"{st['price_divergence_pct_per_yr']:+6.3f} / cost "
                      f"{st['cost_pct_per_yr']:+6.3f})  "
                      f"act={st['active_frac']*100:4.1f}%  rot/yr={st['rotations_per_yr']:5.1f}  "
                      f"SR={st['sharpe_point']:+6.2f} [{st['sharpe_lo']:+6.2f},{st['sharpe_hi']:+6.2f}]  "
                      f"PF={st['pf_point']:5.3f} [{st['pf_lo']:5.3f},{st['pf_hi']:5.3f}]  "
                      f"gate4={'PASS' if st['clears_gate4'] else 'fail'}")
                common = ser[sym].index if common is None else common.intersection(ser[sym].index)
            # equal-weight portfolio over the common settlement grid
            pw = pd.DataFrame({s: ser[s].reindex(common) for s in ser}).dropna()
            rp = pw.mean(axis=1).values
            tp = pw.index.values
            ppy_p = 8766.0 / 8
            stp = mbb_ci(rp, ppy_p)
            stp["clears_gate4"] = clears_gate(stp)
            stp["net_pct_per_yr_1leg"] = float(rp.mean() * ppy_p * 100)
            stp["by_year"] = by_year(rp, tp, ppy_p)
            yrs = stp["by_year"]
            best = max(yrs, key=lambda y: yrs[y]["ret_pct"])
            m = pd.to_datetime(tp, unit="ms", utc=True).year != best
            exb = mbb_ci(rp[m], ppy_p)
            exb["excluded_year"] = int(best)
            exb["clears_gate4"] = clears_gate(exb)
            stp["ex_best_year"] = exb
            per_sym["PORTFOLIO_EW5"] = stp
            print(f"   {'PORT_EW5':9s} net={stp['net_pct_per_yr_1leg']:+7.3f}%/yr"
                  f"{'':38s}"
                  f"SR={stp['sharpe_point']:+6.2f} [{stp['sharpe_lo']:+6.2f},{stp['sharpe_hi']:+6.2f}]  "
                  f"PF={stp['pf_point']:5.3f} [{stp['pf_lo']:5.3f},{stp['pf_hi']:5.3f}]  "
                  f"gate4={'PASS' if stp['clears_gate4'] else 'fail'}")
            print(f"   {'  ex-best':9s} (drop {exb['excluded_year']}) "
                  f"{'':44s}"
                  f"SR={exb['sharpe_point']:+6.2f} [{exb['sharpe_lo']:+6.2f},{exb['sharpe_hi']:+6.2f}]  "
                  f"PF={exb['pf_point']:5.3f} [{exb['pf_lo']:5.3f},{exb['pf_hi']:5.3f}]  "
                  f"gate5={'PASS' if exb['clears_gate4'] else 'fail'}")
            arms[arm][scen] = per_sym
            if arm == "PRIMARY_A_threshold" and scen == "typical":
                port_series["headline"] = (rp, tp, pw)
    out["runs"] = arms

    # ---------------- sensitivity sweeps -------------------------------------------
    print()
    print("=" * 100)
    print("SENSITIVITY SWEEPS  (typical cost arm)")
    print("=" * 100)
    sweep = {"H_sweep_PRIMARY_A": {}, "W_sweep_PRIMARY_B": {}, "always_on_no_threshold": {}}
    for H in H_SWEEP:
        row = {}
        for sym, coin in PAIRS:
            P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
            ce = 2 * k1 / H
            pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
            res = run_pair(df, pos, k1)
            ppy = 8766.0 / P["iv_h"]
            row[sym] = dict(c_enter_bp=ce * 1e4, sharpe=sharpe(res["r"], ppy),
                            pf=pfactor(res["r"]), active=res["active_frac"],
                            rot_yr=res["n_trades"] / (res["r"].size / ppy),
                            net_pct_yr=float(res["r"].mean() * ppy * 100))
        sweep["H_sweep_PRIMARY_A"][str(H)] = row
        print(f"  H={H:3d}  " + "  ".join(
            f"{s.replace('USDT',''):4s} SR{row[s]['sharpe']:+6.2f} PF{row[s]['pf']:5.2f} "
            f"a{row[s]['active']*100:4.0f}%" for s, _ in PAIRS))
    for W in W_SWEEP:
        row = {}
        for sym, coin in PAIRS:
            P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
            ce = 2 * k1 / W
            pos, _ = positions_trailing_sign(df["s"].values, W, ce, EXIT_FRAC * ce)
            res = run_pair(df, pos, k1)
            ppy = 8766.0 / P["iv_h"]
            row[sym] = dict(sharpe=sharpe(res["r"], ppy), pf=pfactor(res["r"]),
                            active=res["active_frac"],
                            net_pct_yr=float(res["r"].mean() * ppy * 100))
        sweep["W_sweep_PRIMARY_B"][str(W)] = row
        print(f"  W={W:3d}  " + "  ".join(
            f"{s.replace('USDT',''):4s} SR{row[s]['sharpe']:+6.2f} PF{row[s]['pf']:5.2f} "
            f"a{row[s]['active']*100:4.0f}%" for s, _ in PAIRS))
    # always-on: pos = sign(s), no dead-band -- the maximum-turnover bound
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
        pos = np.sign(df["s"].values)
        res = run_pair(df, pos, k1)
        ppy = 8766.0 / P["iv_h"]
        sweep["always_on_no_threshold"][sym] = dict(
            sharpe=sharpe(res["r"], ppy), pf=pfactor(res["r"]),
            rot_yr=res["n_trades"] / (res["r"].size / ppy),
            net_pct_yr=float(res["r"].mean() * ppy * 100),
            gross_before_cost_pct_yr=float((res["fund"] + res["price"]).mean() * ppy * 100),
            cost_pct_yr=float(res["cost"].mean() * ppy * 100))
    print("  always-on sign(s):  " + "  ".join(
        f"{s.replace('USDT','')} net{sweep['always_on_no_threshold'][s]['net_pct_yr']:+6.2f}%"
        f"(gross{sweep['always_on_no_threshold'][s]['gross_before_cost_pct_yr']:+6.2f}"
        f"/cost{sweep['always_on_no_threshold'][s]['cost_pct_yr']:+6.2f})" for s, _ in PAIRS))
    out["sensitivity"] = sweep

    # ---------------- SECONDARY arm ------------------------------------------------
    print()
    print("=" * 100)
    print("SECONDARY ARM (paper-faithful single-venue DEX rule -- NOT the headline;")
    print("               explicitly the near-cousin of the REJECTED cycle-1 candidate)")
    print("=" * 100)
    sec = {}
    for scen in ("optimistic", "typical", "pessimistic"):
        sec[scen] = {}
        for both in (False, True):
            key = "bothsides_BORROWCHARGED" if both else "longspot_only"
            sec[scen][key] = {}
            for sym, coin in PAIRS:
                h = raw_hl[coin].copy()
                h["premium"] = pd.to_numeric(h["premium"], errors="coerce")
                h = h.dropna(subset=["premium"]).reset_index(drop=True)
                gaps = np.concatenate([[1.0], np.diff(h["time_ms"].values) / HOUR_MS])
                h = h[np.isclose(gaps, 1.0, atol=0.15)].reset_index(drop=True)
                # clip to the Binance-spot-available window for comparability
                hi = int(panels[sym]["df"]["t_ms"].iloc[-1])
                h = h[h["time_ms"] <= hi].reset_index(drop=True)
                hh = pd.DataFrame({"t_ms": h["time_ms"].values,
                                   "f_hl": h["funding_rate"].astype(float).values,
                                   "prem_hl": h["premium"].values})
                k1 = costs_sec[sym][scen]
                ce = 2 * k1 / (H_EXANTE * 8)          # same rule, hourly settlements
                cx = EXIT_FRAC * ce
                pos = positions_threshold(hh["f_hl"].values, ce, cx)
                if not both:
                    pos = np.maximum(pos, 0.0)
                bh = BORROW_DAILY_VIP0[coin] / 24.0
                res = run_secondary(hh, pos, k1, bh)
                ppy = 8766.0
                st = mbb_ci(res["r"], ppy)
                st.update(clears_gate4=clears_gate(st),
                          net_pct_per_yr=float(res["r"].mean() * ppy * 100),
                          funding_pct_per_yr=float(res["fund"].mean() * ppy * 100),
                          premium_move_pct_per_yr=float(res["price"].mean() * ppy * 100),
                          cost_pct_per_yr=float(res["cost"].mean() * ppy * 100),
                          borrow_pct_per_yr=float(res["borrow"].mean() * ppy * 100),
                          active_frac=res["active_frac"], n_trades=res["n_trades"],
                          c_enter_bp=ce * 1e4, k1_bp=k1 * 1e4,
                          by_year=by_year(res["r"], res["t_ms"], ppy))
                sec[scen][key][sym] = st
                if scen == "typical":
                    print(f"   {scen:11s} {key:24s} {sym:9s} "
                          f"net={st['net_pct_per_yr']:+8.3f}%/yr  "
                          f"act={st['active_frac']*100:4.1f}%  "
                          f"SR={st['sharpe_point']:+6.2f} [{st['sharpe_lo']:+6.2f},{st['sharpe_hi']:+6.2f}]  "
                          f"PF={st['pf_point']:5.3f} [{st['pf_lo']:5.3f},{st['pf_hi']:5.3f}]  "
                          f"gate4={'PASS' if st['clears_gate4'] else 'fail'}")
    out["secondary"] = sec

    # ---------------- BUG-CLASS CHECKS ---------------------------------------------
    print()
    print("=" * 100)
    print("EXPLICIT BUG-CLASS CHECKS")
    print("=" * 100)
    bugs = {}

    # [A] look-ahead: shift the signal one settlement LATER (peeking) -- must IMPROVE.
    #     and one settlement EARLIER (stale) -- must degrade.  If the honest run already
    #     matches the peeking run, the honest run was peeking.
    la = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
        ce = 2 * k1 / H_EXANTE
        pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
        ppy = 8766.0 / P["iv_h"]
        honest = run_pair(df, pos, k1)
        peek = run_pair(df, np.concatenate([pos[1:], [pos[-1]]]), k1)   # sees s[k+1]
        stale = run_pair(df, np.concatenate([[0.0], pos[:-1]]), k1)
        la[sym] = dict(honest_sharpe=sharpe(honest["r"], ppy),
                       peeking_sharpe=sharpe(peek["r"], ppy),
                       stale_sharpe=sharpe(stale["r"], ppy),
                       honest_net_pct_yr=float(honest["r"].mean() * ppy * 100),
                       peeking_net_pct_yr=float(peek["r"].mean() * ppy * 100),
                       stale_net_pct_yr=float(stale["r"].mean() * ppy * 100))
    bugs["lookahead"] = la
    print("  [A] look-ahead   " + "  ".join(
        f"{s.replace('USDT','')} honest{la[s]['honest_sharpe']:+.2f}/"
        f"peek{la[s]['peeking_sharpe']:+.2f}/stale{la[s]['stale_sharpe']:+.2f}"
        for s, _ in PAIRS))

    # [B] off-by-one on the basis timestamp: rebuild d from the OPEN of the bar starting
    #     at t instead of the CLOSE of the bar ending at t.
    ob = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"].copy(); k1 = costs[sym]["typical"]
        ce = 2 * k1 / H_EXANTE
        pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
        ppy = 8766.0 / P["iv_h"]
        base = run_pair(df, pos, k1)
        alt = df.copy(); alt["d"] = alt["d_alt"]
        r2 = run_pair(alt, pos, k1)
        ob[sym] = dict(base_sharpe=sharpe(base["r"], ppy), alt_sharpe=sharpe(r2["r"], ppy),
                       base_net=float(base["r"].mean() * ppy * 100),
                       alt_net=float(r2["r"].mean() * ppy * 100),
                       corr_d_vs_d_alt=float(np.corrcoef(df["d"], df["d_alt"])[0, 1]))
    bugs["offbyone_basis_timestamp"] = ob
    print("  [B] off-by-one   " + "  ".join(
        f"{s.replace('USDT','')} {ob[s]['base_sharpe']:+.2f}->{ob[s]['alt_sharpe']:+.2f}"
        for s, _ in PAIRS))

    # [C] cost/funding SIGN error: flipping the cost sign must IMPROVE P&L; flipping the
    #     funding sign must (for a genuine carry harvester) reverse it.
    cs = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
        ce = 2 * k1 / H_EXANTE
        pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
        ppy = 8766.0 / P["iv_h"]
        base = run_pair(df, pos, k1)
        free = run_pair(df, pos, 0.0)
        flip = df.copy(); flip["s"] = -flip["s"]
        rev = run_pair(flip, pos, k1)
        cs[sym] = dict(net_with_cost=float(base["r"].mean() * ppy * 100),
                       net_cost_free=float(free["r"].mean() * ppy * 100),
                       cost_must_be_negative=float(base["cost"].mean() * ppy * 100),
                       net_with_funding_sign_flipped=float(rev["r"].mean() * ppy * 100),
                       ok_cost_free_is_better=bool(free["r"].mean() > base["r"].mean()))
    bugs["cost_and_funding_sign"] = cs
    print("  [C] cost sign    " + "  ".join(
        f"{s.replace('USDT','')} cost{cs[s]['cost_must_be_negative']:+.2f}%"
        f"{'ok' if cs[s]['ok_cost_free_is_better'] else 'BAD'}" for s, _ in PAIRS))

    # [D] basis-divergence charge: is it being charged at all, and how much does it cost?
    bd = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
        ce = 2 * k1 / H_EXANTE
        pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
        ppy = 8766.0 / P["iv_h"]
        base = run_pair(df, pos, k1, div_mult=1.0)
        zero = run_pair(df, pos, k1, div_mult=0.0)
        dbl = run_pair(df, pos, k1, div_mult=2.0)
        bd[sym] = dict(charged_sharpe=sharpe(base["r"], ppy),
                       ignored_sharpe_DIAGNOSTIC_ONLY=sharpe(zero["r"], ppy),
                       stress_2x_sharpe=sharpe(dbl["r"], ppy),
                       charged_net=float(base["r"].mean() * ppy * 100),
                       ignored_net_DIAGNOSTIC_ONLY=float(zero["r"].mean() * ppy * 100),
                       stress_2x_net=float(dbl["r"].mean() * ppy * 100))
    bugs["basis_divergence_charge"] = bd
    print("  [D] basis charge " + "  ".join(
        f"{s.replace('USDT','')} chg{bd[s]['charged_sharpe']:+.2f}/"
        f"ign{bd[s]['ignored_sharpe_DIAGNOSTIC_ONLY']:+.2f}/2x{bd[s]['stress_2x_sharpe']:+.2f}"
        for s, _ in PAIRS))

    # [E] INDEPENDENT re-derivation of the P&L (second implementation)
    ind = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
        ce = 2 * k1 / H_EXANTE
        pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
        a = run_pair(df, pos, k1)["r"]
        b = run_pair_independent(df, pos, k1)
        ind[sym] = dict(max_abs_diff=float(np.max(np.abs(a - b))),
                        agree=bool(np.allclose(a, b, atol=1e-15)))
    bugs["independent_recheck"] = ind
    print("  [E] independent  " + "  ".join(
        f"{s.replace('USDT','')} {'OK' if ind[s]['agree'] else 'MISMATCH'}" for s, _ in PAIRS))

    # [F] PLACEBO: random sign flips of the position path.  The real Sharpe must sit in
    #     the tail of the placebo distribution, otherwise the "edge" is noise.
    rng = np.random.default_rng(SEED)
    pl = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
        ce = 2 * k1 / H_EXANTE
        pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
        ppy = 8766.0 / P["iv_h"]
        real = sharpe(run_pair(df, pos, k1)["r"], ppy)
        null = []
        for _ in range(400):
            flip = rng.choice([-1.0, 1.0], size=pos.size)
            null.append(sharpe(run_pair(df, pos * flip, k1)["r"], ppy))
        null = np.asarray(null)
        pl[sym] = dict(real_sharpe=real, placebo_mean=float(null.mean()),
                       placebo_sd=float(null.std()),
                       pctile_of_real=float((null < real).mean()),
                       two_sided_p=float((np.abs(null - null.mean())
                                          >= abs(real - null.mean())).mean()))
    bugs["placebo_random_sign"] = pl
    print("  [F] placebo      " + "  ".join(
        f"{s.replace('USDT','')} p={pl[s]['two_sided_p']:.3f}" for s, _ in PAIRS))

    # [G] cherry-picked window: rolling 1-year sub-windows of the headline portfolio
    rp, tp, pw = port_series["headline"]
    ppy_p = 8766.0 / 8
    yrwin = []
    step = int(ppy_p / 12)                # monthly steps
    win = int(ppy_p)
    for a in range(0, max(1, rp.size - win), step):
        seg = rp[a:a + win]
        if seg.size < win * 0.9:
            break
        yrwin.append(dict(start=str(pd.to_datetime(tp[a], unit="ms", utc=True))[:10],
                          sharpe=sharpe(seg, ppy_p), pf=pfactor(seg),
                          ret_pct=float(seg.sum() * 100)))
    bugs["rolling_1y_windows_headline_portfolio"] = dict(
        n_windows=len(yrwin), frac_positive=float(np.mean([w["ret_pct"] > 0 for w in yrwin]))
        if yrwin else None,
        best=max(yrwin, key=lambda w: w["ret_pct"]) if yrwin else None,
        worst=min(yrwin, key=lambda w: w["ret_pct"]) if yrwin else None,
        windows=yrwin)
    if yrwin:
        print(f"  [G] rolling 1y   {len(yrwin)} windows, "
              f"{bugs['rolling_1y_windows_headline_portfolio']['frac_positive']*100:.0f}% positive, "
              f"best {bugs['rolling_1y_windows_headline_portfolio']['best']['ret_pct']:+.2f}% "
              f"worst {bugs['rolling_1y_windows_headline_portfolio']['worst']['ret_pct']:+.2f}%")

    # [H] block-length sensitivity of the CI
    bl = {}
    for L in (BOOT_L,) + BOOT_L_ALT:
        st = mbb_ci(rp, ppy_p, L=L)
        bl[str(L)] = dict(sharpe_lo=st["sharpe_lo"], sharpe_hi=st["sharpe_hi"],
                          pf_lo=st["pf_lo"], pf_hi=st["pf_hi"],
                          clears=clears_gate(st))
    bugs["block_length_sensitivity"] = bl
    print("  [H] block len    " + "  ".join(
        f"L={L}: SRlo{bl[str(L)]['sharpe_lo']:+.2f} PFlo{bl[str(L)]['pf_lo']:.3f}"
        for L in (BOOT_L,) + BOOT_L_ALT))

    # [I] MEASURED-DIVERGENCE-NOISE STRESS  -- the most important check in this file.
    #
    # The engine never sees a real Hyperliquid PRICE: HL's candleSnapshot is empty before
    # ~2026-02 (probed live, see verify_cex_dex_basis_proxy.py), so the cross-venue mark
    # divergence over 2023-2025 has to be proxied by  d = premium_HL - basis_binance.
    # premium_HL is an hourly AVERAGE of 5-second samples while basis_binance is a bar
    # close, and averaging destroys variance -- so the proxy can make the pair's
    # mark-to-market path look smoother than it really is and INFLATE the Sharpe.
    #
    # Over 2026-02..2026-07, where real HL 1h closes DO exist, the true divergence
    #     d_true = HL_close / Binance_perp_close - 1
    # is measured against the proxy, giving  d_true ~ a * d_proxy + eps.  Both a and
    # sd(eps) are estimated there and the missing orthogonal noise eps is then injected
    # across the FULL history, over many seeds, and the gate re-run on the noisier series.
    print()
    print("  [I] measured-divergence-noise stress (real HL prices, 2026-02..2026-07)")
    stress = {"calibration": {}, "arms": {}}
    calib = {}
    for sym, coin in PAIRS:
        cpath = HDATA / f"{coin}_hl_1h_2026.csv"
        if not cpath.exists():
            continue
        hlpx = pd.read_csv(cpath)
        perp = pd.read_csv(BDATA / f"{sym}_perp_1h.csv", usecols=["open_time_ms", "close"])
        spot = pd.read_csv(BDATA / f"{sym}_spot_1h.csv", usecols=["open_time_ms", "close"])
        hf = pd.read_csv(HDATA / f"{coin}_hl_funding.csv")
        hf["premium"] = pd.to_numeric(hf["premium"], errors="coerce")
        hf["open_time_ms"] = (hf["time_ms"] // HOUR_MS) * HOUR_MS - HOUR_MS
        hf = hf.groupby("open_time_ms")["premium"].last().reset_index()
        m = (hlpx.merge(perp, on="open_time_ms", suffixes=("", "_p"))
                 .merge(spot, on="open_time_ms", suffixes=("_p", "_s"))
                 .merge(hf, on="open_time_ms").dropna())
        m["end_ms"] = m["open_time_ms"] + HOUR_MS
        m = m[(m["end_ms"] % (8 * HOUR_MS)) == 0].reset_index(drop=True)
        dtrue = (m["hl_close"] / m["close_p"] - 1.0).values
        dprox = (m["premium"] - (m["close_p"] / m["close_s"] - 1.0)).values
        x, y = np.diff(dprox), np.diff(dtrue)
        a = float(np.cov(x, y)[0, 1] / np.var(x))
        sd_eps = float(np.sqrt(max(0.0, np.var(y) - a * a * np.var(x))))
        calib[sym] = dict(a=a, sd_eps_bp=sd_eps * 1e4,
                          sd_delta_true_bp=float(np.std(y) * 1e4),
                          sd_delta_proxy_bp=float(np.std(x) * 1e4),
                          understatement_x=float(np.std(y) / np.std(x)),
                          delta_corr=float(np.corrcoef(x, y)[0, 1]), n=int(len(m)))
        print(f"      {sym:9s} a={a:+.3f} sd_eps={sd_eps*1e4:.3f}bp  "
              f"sd(dd) true={np.std(y)*1e4:.3f} vs proxy={np.std(x)*1e4:.3f}bp "
              f"(x{np.std(y)/np.std(x):.2f})  corr={np.corrcoef(x, y)[0, 1]:+.3f}")
    stress["calibration"] = calib

    # CORRELATED residuals.  A first pass injected eps INDEPENDENTLY per symbol and the
    # portfolio Sharpe went UP, which is the tell that independent noise diversifies away
    # in an equal-weight book.  Measured on the same 2026 window, the TRUE divergence
    # shocks are ~0.238 mean pairwise correlation across the five coins against only
    # ~0.139 for the proxy, so the EW-portfolio divergence sd is understated by 1.59x --
    # worse than the 1.41x per-symbol understatement.  The residual covariance is
    # therefore estimated as a FULL 5x5 matrix and the injected noise is drawn with that
    # correlation via Cholesky.  Anything less flatters the portfolio.
    resid = {}
    for sym, coin in PAIRS:
        cpath = HDATA / f"{coin}_hl_1h_2026.csv"
        if not cpath.exists() or sym not in calib:
            continue
        hlpx = pd.read_csv(cpath)
        perp = pd.read_csv(BDATA / f"{sym}_perp_1h.csv", usecols=["open_time_ms", "close"])
        spot = pd.read_csv(BDATA / f"{sym}_spot_1h.csv", usecols=["open_time_ms", "close"])
        hf = pd.read_csv(HDATA / f"{coin}_hl_funding.csv")
        hf["premium"] = pd.to_numeric(hf["premium"], errors="coerce")
        hf["open_time_ms"] = (hf["time_ms"] // HOUR_MS) * HOUR_MS - HOUR_MS
        hf = hf.groupby("open_time_ms")["premium"].last().reset_index()
        m = (hlpx.merge(perp, on="open_time_ms", suffixes=("", "_p"))
                 .merge(spot, on="open_time_ms", suffixes=("_p", "_s"))
                 .merge(hf, on="open_time_ms").dropna())
        m["end_ms"] = m["open_time_ms"] + HOUR_MS
        m = m[(m["end_ms"] % (8 * HOUR_MS)) == 0].set_index("end_ms")
        dtr = (m["hl_close"] / m["close_p"] - 1.0).diff()
        dpr = (m["premium"] - (m["close_p"] / m["close_s"] - 1.0)).diff()
        resid[sym] = (dtr - calib[sym]["a"] * dpr).dropna()
    R = pd.DataFrame(resid).dropna()
    SIG = np.cov(R.values, rowvar=False)
    CHOL = np.linalg.cholesky(SIG + 1e-18 * np.eye(SIG.shape[0]))
    stress["residual_covariance"] = dict(
        symbols=list(R.columns), n_obs=int(len(R)),
        corr=pd.DataFrame(np.corrcoef(R.values, rowvar=False),
                          index=R.columns, columns=R.columns).round(4).to_dict(),
        sd_bp={c: float(R[c].std() * 1e4) for c in R.columns},
        mean_offdiag_corr_TRUE_deltas=0.238, mean_offdiag_corr_PROXY_deltas=0.139,
        ew_portfolio_divergence_sd_understatement_x=1.59)
    stress["method"] = (
        "d_true ~ a*d_proxy + eps, calibrated on 2026-02..2026-07 where real HL 1h closes "
        "exist.  eps is drawn from the MEASURED 5x5 residual covariance (Cholesky), not "
        "independently, so the injected noise carries the real cross-coin correlation of "
        "cross-venue shocks, and is applied across the full 2023-2026 history over "
        "N_DRAWS seeds with the gate re-run each time.  Mean P&L is unchanged by "
        "construction; only the variance -- and so Sharpe, PF and the CIs -- move.")
    # WHICH STRESS IS PRIMARY.  The regression form (a*d_proxy + eps) turned out NOT to
    # bite: the full-history proxy divergence is far noisier than the 2026 window it was
    # calibrated on (sd(delta d) ~3.3-4.4 bp over 2023-2026 vs ~1.7-2.3 bp in 2026), so
    # applying a 2026-fitted a<1 SHRINKS the 2023-2024 divergence by about as much as eps
    # adds back, and portfolio variance barely moves (measured ratio 1.00).  That is an
    # artifact of extrapolating the calibration, not evidence of robustness.  The
    # PRIMARY stress is therefore the strictly conservative ADDITIVE form -- keep the
    # proxy divergence untouched (a = 1) and add the measured residual noise on top, so
    # variance can only ever go UP, never down, in every year.
    STRESS_MODES = (("additive_conservative_PRIMARY", 1.0),
                    ("regression_a_shrunk_SECONDARY", None))
    N_DRAWS = 40
    rngS = np.random.default_rng(SEED + 1)
    SYMS_R = list(R.columns)
    for mode_name, a_fixed in STRESS_MODES:
     stress["arms"][mode_name] = {}
     for arm in ("PRIMARY_A_threshold", "PRIMARY_B_trailing_sign"):
        rows = {}
        port_draws = []
        for draw in range(N_DRAWS):
            ser = {}
            # One CORRELATED noise panel per draw, generated ON THE SHARED TIMESTAMP GRID
            # (XRP's HL history starts 111 settlements later than BTC's -- indexing the
            # noise positionally would silently decorrelate XRP and re-flatter the book).
            UNION = np.unique(np.concatenate([panels[s_]["df"]["t_ms"].values
                                              for s_ in SYMS_R]))
            Z = rngS.standard_normal((UNION.size, len(SYMS_R))) @ CHOL.T
            EPS = {s_: pd.Series(Z[:, i], index=UNION) for i, s_ in enumerate(SYMS_R)}
            for sym, coin in PAIRS:
                if sym not in calib:
                    continue
                P = panels[sym]; df = P["df"].copy(); k1 = costs[sym]["typical"]
                a = calib[sym]["a"] if a_fixed is None else a_fixed
                # eps aligned to the settlement the increment ENDS on
                dd = (a * np.diff(df["d"].values)
                      + EPS[sym].reindex(df["t_ms"].values[1:]).values)
                df["d"] = np.concatenate([[df["d"].values[0]],
                                          df["d"].values[0] + np.cumsum(dd)])
                if arm == "PRIMARY_A_threshold":
                    ce = 2 * k1 / H_EXANTE
                    pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
                else:
                    ce = 2 * k1 / W_EXANTE
                    pos, _ = positions_trailing_sign(df["s"].values, W_EXANTE, ce,
                                                     EXIT_FRAC * ce)
                res = run_pair(df, pos, k1)
                ppy = 8766.0 / P["iv_h"]
                rows.setdefault(sym, []).append((sharpe(res["r"], ppy), pfactor(res["r"])))
                ser[sym] = pd.Series(res["r"], index=res["t_ms"])
            common = None
            for s_ in ser:
                common = ser[s_].index if common is None else common.intersection(ser[s_].index)
            pwd = pd.DataFrame({s_: ser[s_].reindex(common) for s_ in ser}).dropna()
            port_draws.append(pwd.mean(axis=1).values)
        ppy_p = 8766.0 / 8
        psr = np.array([sharpe(r, ppy_p) for r in port_draws])
        ppf = np.array([pfactor(r) for r in port_draws])
        med = int(np.argsort(psr)[len(psr) // 2])
        st_med = mbb_ci(port_draws[med], ppy_p)
        st_med["clears_gate4"] = clears_gate(st_med)
        tpm = pd.to_datetime(pw.index.values[:port_draws[med].size], unit="ms", utc=True)
        yb = by_year(port_draws[med], pw.index.values[:port_draws[med].size], ppy_p)
        best = max(yb, key=lambda y: yb[y]["ret_pct"])
        mk = tpm.year != best
        exb2 = mbb_ci(port_draws[med][mk], ppy_p)
        exb2["excluded_year"] = int(best)
        exb2["clears_gate4"] = clears_gate(exb2)
        stress["arms"][mode_name][arm] = dict(
            n_draws=N_DRAWS,
            portfolio_return_sd_per_8h_bp=float(np.median(
                [r.std(ddof=1) for r in port_draws]) * 1e4),
            portfolio_sharpe_median=float(np.median(psr)),
            portfolio_sharpe_p05=float(np.percentile(psr, 5)),
            portfolio_pf_median=float(np.median(ppf)),
            portfolio_pf_p05=float(np.percentile(ppf, 5)),
            median_draw_gate4=st_med, median_draw_gate5=exb2,
            median_draw_by_year=yb,
            per_symbol_median_sharpe={s_: float(np.median([v[0] for v in rows[s_]]))
                                      for s_ in rows},
            per_symbol_median_pf={s_: float(np.median([v[1] for v in rows[s_]]))
                                  for s_ in rows})
        A = stress["arms"][mode_name][arm]
        print(f"      [{mode_name[:10]}] {arm:26s} sd={A['portfolio_return_sd_per_8h_bp']:.3f}bp "
              f"SR med={A['portfolio_sharpe_median']:+6.2f} "
              f"PF med={A['portfolio_pf_median']:5.3f}  |  median-draw gate4="
              f"{'PASS' if st_med['clears_gate4'] else 'fail'} "
              f"(SR CI[{st_med['sharpe_lo']:+.2f},{st_med['sharpe_hi']:+.2f}] "
              f"PF CI[{st_med['pf_lo']:.3f},{st_med['pf_hi']:.3f}])  gate5="
              f"{'PASS' if exb2['clears_gate4'] else 'fail'} (drop {exb2['excluded_year']})")
        print(f"      {'':26s} median-draw by year: " + "  ".join(
            f"{y}:{v['ret_pct']:+.2f}%" for y, v in yb.items()))
    bugs["divergence_noise_stress"] = stress

    # [J] FORWARD SUB-PERIOD GATE -- the most recent bucket on its own.  A structural
    #     venue asymmetry that is real should still be there in the newest data.
    print()
    print("  [J] forward sub-period gate (2026 only, Jan 1 -> Jul 31, typical cost)")
    fwd = {}
    for arm in ("PRIMARY_A_threshold", "PRIMARY_B_trailing_sign"):
        ser = {}
        for sym, coin in PAIRS:
            P = panels[sym]; df = P["df"]; k1 = costs[sym]["typical"]
            if arm == "PRIMARY_A_threshold":
                ce = 2 * k1 / H_EXANTE
                pos = positions_threshold(df["s"].values, ce, EXIT_FRAC * ce)
            else:
                ce = 2 * k1 / W_EXANTE
                pos, _ = positions_trailing_sign(df["s"].values, W_EXANTE, ce,
                                                 EXIT_FRAC * ce)
            res = run_pair(df, pos, k1)
            ser[sym] = pd.Series(res["r"], index=res["t_ms"])
        common = None
        for s_ in ser:
            common = ser[s_].index if common is None else common.intersection(ser[s_].index)
        pwd = pd.DataFrame({s_: ser[s_].reindex(common) for s_ in ser}).dropna()
        rp2 = pwd.mean(axis=1).values
        tp2 = pwd.index.values
        m26 = pd.to_datetime(tp2, unit="ms", utc=True).year == 2026
        ppy_p = 8766.0 / 8
        if m26.sum() > 100 and rp2[m26].std(ddof=1) > 0:
            st26 = mbb_ci(rp2[m26], ppy_p, L=30)
            st26["clears_gate4"] = clears_gate(st26)
            st26["net_pct_per_yr"] = float(rp2[m26].mean() * ppy_p * 100)
        else:
            st26 = {"degenerate": True, "clears_gate4": False,
                    "net_pct_per_yr": float(rp2[m26].mean() * ppy_p * 100)
                    if m26.sum() else 0.0, "n": int(m26.sum())}
        fwd[arm] = st26
        print(f"      {arm:26s} 2026 net={st26.get('net_pct_per_yr', 0):+7.3f}%/yr  "
              f"SR={st26.get('sharpe_point', float('nan')):+6.2f} "
              f"[{st26.get('sharpe_lo', float('nan')):+6.2f},"
              f"{st26.get('sharpe_hi', float('nan')):+6.2f}]  "
              f"PF={st26.get('pf_point', float('nan')):5.3f} "
              f"[{st26.get('pf_lo', float('nan')):5.3f},"
              f"{st26.get('pf_hi', float('nan')):5.3f}]  "
              f"gate4={'PASS' if st26['clears_gate4'] else 'fail'}")
    bugs["forward_2026_subperiod"] = fwd

    # [L] WHERE DOES THE SPREAD ACTUALLY COME FROM?  Both venues run the SAME funding
    #     formula family with the SAME 0.01%/8h interest baseline (10.95%/yr), so a
    #     non-zero mean spread must come from the two venues' premia escaping their
    #     clamps in different directions.  This block decomposes exactly that, and
    #     independently re-derives the survey brief's own Q1-2025 spot check rather than
    #     taking its number: the brief reported HL BTC funding annualising to 10.18%/yr
    #     vs Binance 5.25%/yr (spread +4.94%/yr, positive in 73% of aligned 8h windows)
    #     and claimed HL's mean hourly rate sat BELOW its own 0.0000125 baseline.
    print()
    print("  [L] spread decomposition + independent re-derivation of the brief's Q1-2025 check")
    dec = {}
    for sym, coin in PAIRS:
        P = panels[sym]; df = P["df"]
        base = HL_INTEREST_PER_8H * (P["iv_h"] / 8.0)
        ann = 8766.0 / P["iv_h"]
        q1 = df[(df["t_ms"] >= int(dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc)
                                   .timestamp() * 1000))
                & (df["t_ms"] < int(dt.datetime(2025, 4, 1, tzinfo=dt.timezone.utc)
                                    .timestamp() * 1000))]
        dec[sym] = dict(
            shared_baseline_ann_pct=base * ann * 100,
            full_hl_ann_pct=float(df["f_hl"].mean() * ann * 100),
            full_bin_ann_pct=float(df["f_bin"].mean() * ann * 100),
            hl_ABOVE_or_BELOW_baseline=("ABOVE" if df["f_hl"].mean() > base else "BELOW"),
            bin_ABOVE_or_BELOW_baseline=("ABOVE" if df["f_bin"].mean() > base else "BELOW"),
            frac_hl_pinned_to_baseline=float(np.isclose(df["f_hl"], base, atol=1e-9).mean()),
            frac_bin_pinned_to_baseline=float(np.isclose(df["f_bin"], base,
                                                         atol=1e-12).mean()),
            mean_prem_hl_bp=float(df["prem_hl"].mean() * 1e4),
            mean_basis_bin_bp=float(df["basis_bin"].mean() * 1e4),
            Q1_2025_reproduction=dict(
                n=int(len(q1)),
                hl_ann_pct=float(q1["f_hl"].mean() * ann * 100),
                bin_ann_pct=float(q1["f_bin"].mean() * ann * 100),
                spread_ann_pct=float(q1["s"].mean() * ann * 100),
                frac_windows_positive=float((q1["s"] > 0).mean()),
                hl_mean_vs_own_baseline=("ABOVE" if q1["f_hl"].mean() > base else "BELOW")),
        )
        if sym == "BTCUSDT":
            d0 = dec[sym]["Q1_2025_reproduction"]
            dec[sym]["Q1_2025_vs_brief"] = (
                f"BRIEF claimed HL 10.18%/yr, Binance 5.25%/yr, spread +4.94%/yr, 73% of "
                f"windows positive, HL BELOW its own baseline.  RE-DERIVED HERE: HL "
                f"{d0['hl_ann_pct']:.2f}%/yr, Binance {d0['bin_ann_pct']:.2f}%/yr, spread "
                f"{d0['spread_ann_pct']:+.2f}%/yr, {d0['frac_windows_positive']*100:.1f}% "
                f"of windows positive, HL {d0['hl_mean_vs_own_baseline']} its own "
                f"baseline.  The DIRECTION of the spread reproduces; the brief's "
                f"'HL below its own baseline' claim is checked here on real data and "
                f"the answer is recorded above, not assumed.")
        print(f"      {sym:9s} baseline={base*ann*100:5.2f}%/yr  "
              f"HL={dec[sym]['full_hl_ann_pct']:+7.3f} ({dec[sym]['hl_ABOVE_or_BELOW_baseline']:5s}, "
              f"pinned {dec[sym]['frac_hl_pinned_to_baseline']*100:4.1f}%)  "
              f"BIN={dec[sym]['full_bin_ann_pct']:+7.3f} "
              f"({dec[sym]['bin_ABOVE_or_BELOW_baseline']:5s}, "
              f"pinned {dec[sym]['frac_bin_pinned_to_baseline']*100:4.1f}%)  "
              f"prem_HL={dec[sym]['mean_prem_hl_bp']:+6.2f}bp vs "
              f"basis_BIN={dec[sym]['mean_basis_bin_bp']:+6.2f}bp")
    print(f"      Q1-2025 BTC re-derivation: {dec['BTCUSDT']['Q1_2025_vs_brief']}")
    bugs["spread_decomposition_and_brief_recheck"] = dec

    # [M] HL WINDOW-SHIFT off-by-one.  An HL print stamped at hour h could plausibly be
    #     the funding charged FOR the hour ending at h (assumed here) or FOR the hour
    #     beginning at h.  On an 8h aggregation the two windows overlap 7/8, so the
    #     effect should be small -- but "should be" is not a check.  Both are run.
    print()
    print("  [M] HL window-shift off-by-one (window shifted +/- 1 hour)")
    wsh = {}
    for sym, coin in PAIRS:
        P = panels[sym]; iv = P["iv_h"]
        hl = raw_hl[coin].copy()
        hl["hr"] = (hl["time_ms"] // HOUR_MS) * HOUR_MS
        hsum = hl.groupby("hr")["funding_rate"].sum()
        base_df = P["df"]
        wsh[sym] = {}
        for shift in (-1, 0, 1):
            fhl = np.array([float(sum(hsum.get(int(t) - (iv - 1 - j) * HOUR_MS
                                              + shift * HOUR_MS, 0.0)
                                      for j in range(iv)))
                            for t in base_df["t_ms"].values])
            df2 = base_df.copy(); df2["f_hl"] = fhl; df2["s"] = fhl - df2["f_bin"]
            k1 = costs[sym]["typical"]; ce = 2 * k1 / W_EXANTE
            pos, _ = positions_trailing_sign(df2["s"].values, W_EXANTE, ce, EXIT_FRAC * ce)
            res = run_pair(df2, pos, k1)
            ppy = 8766.0 / iv
            wsh[sym][str(shift)] = dict(
                mean_s_ann_pct=float(df2["s"].mean() * ppy * 100),
                sharpe=sharpe(res["r"], ppy), pf=pfactor(res["r"]),
                net_pct_yr=float(res["r"].mean() * ppy * 100))
        print(f"      {sym:9s} " + "  ".join(
            f"shift{k:>3s}h: s={wsh[sym][k]['mean_s_ann_pct']:+6.2f}%/yr "
            f"SR={wsh[sym][k]['sharpe']:+5.2f}" for k in ("-1", "0", "1")))
    bugs["hl_window_shift_offbyone"] = wsh

    # [K] venue capacity -- fetched live today.  A statistically real edge that cannot be
    #     sized is still not deployable, and the thinnest name here is the strongest one.
    bugs["hl_capacity_measured_today"] = {
        "source": "POST api.hyperliquid.xyz/info {'type':'metaAndAssetCtxs'} + l2Book, "
                  "fetched 2026-09-09",
        "open_interest_usd": {"BTC": 2_977_307_396, "ETH": 2_502_864_872,
                              "SOL": 581_596_215, "XRP": 240_576_817,
                              "DOGE": 84_193_648},
        "l2_depth_usd_10_levels_bid": {c: json.loads(
            (HDATA / "hl_l2_snapshot.json").read_text())["books"][c]["depth_usd_bid_10lvl"]
            for c in ("BTC", "ETH", "SOL", "DOGE", "XRP")},
        "note": ("DOGE -- the ONLY symbol that clears gate4 AND gate5 on the headline "
                 "PRIMARY_A arm -- has the smallest HL open interest ($84 m) and only "
                 "~$122 k of visible 10-level bid depth; a $500 k clip does not fill "
                 "inside 10 levels at all.  BTC/ETH, which are deep, are the two symbols "
                 "whose headline CIs straddle breakeven."),
    }

    out["bugs"] = bugs

    # ---------------- VERDICT -------------------------------------------------------
    head = arms["PRIMARY_A_threshold"]["typical"]
    hp = head["PORTFOLIO_EW5"]
    exb = hp["ex_best_year"]
    syms_pass = [s for s in head if s != "PORTFOLIO_EW5" and head[s]["clears_gate4"]]
    syms_pass_fluke = [s for s in syms_pass
                       if head[s].get("ex_best_year", {}).get("clears_gate4", False)]
    verdict = dict(
        headline_arm="PRIMARY_A_threshold", headline_cost_arm="typical",
        headline_scope="PORTFOLIO_EW5",
        gate4_portfolio=bool(hp["clears_gate4"]),
        gate5_portfolio=bool(exb["clears_gate4"]),
        clears_bar=bool(hp["clears_gate4"] and exb["clears_gate4"]),
        symbols_clearing_gate4=syms_pass,
        symbols_clearing_gate4_and_gate5=syms_pass_fluke,
        portfolio=dict(sharpe_point=hp["sharpe_point"], sharpe_lo=hp["sharpe_lo"],
                       sharpe_hi=hp["sharpe_hi"], pf_point=hp["pf_point"],
                       pf_lo=hp["pf_lo"], pf_hi=hp["pf_hi"], n=hp["n"]),
        portfolio_ex_best_year=dict(excluded_year=exb["excluded_year"],
                                    sharpe_point=exb["sharpe_point"],
                                    sharpe_lo=exb["sharpe_lo"], sharpe_hi=exb["sharpe_hi"],
                                    pf_point=exb["pf_point"], pf_lo=exb["pf_lo"],
                                    pf_hi=exb["pf_hi"], n=exb["n"]),
        secondary_typical_longonly_gate4=[
            s for s, _ in PAIRS if sec["typical"]["longspot_only"][s]["clears_gate4"]],
    )
    # ---- the VARIANT arm (PRIMARY_B), reported separately and never as the headline
    vb = arms["PRIMARY_B_trailing_sign"]["typical"]["PORTFOLIO_EW5"]
    vbx = vb["ex_best_year"]
    sB = (bugs["divergence_noise_stress"]["arms"]["additive_conservative_PRIMARY"]
                                                 ["PRIMARY_B_trailing_sign"])
    verdict["variant_PRIMARY_B_trailing_sign"] = dict(
        note=("NOT the pre-registered headline rule.  It is the structural-persistence "
              "reading of the same mechanism: hold the pair while the causal trailing-mean "
              "spread is favourable.  Reported because it, not the extracted threshold "
              "rule, is what actually survives cost."),
        gate4=bool(vb["clears_gate4"]), gate5=bool(vbx["clears_gate4"]),
        sharpe_point=vb["sharpe_point"], sharpe_lo=vb["sharpe_lo"], sharpe_hi=vb["sharpe_hi"],
        pf_point=vb["pf_point"], pf_lo=vb["pf_lo"], pf_hi=vb["pf_hi"],
        gate4_all_three_cost_scenarios=bool(
            arms["PRIMARY_B_trailing_sign"]["optimistic"]["PORTFOLIO_EW5"]["clears_gate4"]
            and vb["clears_gate4"]
            and arms["PRIMARY_B_trailing_sign"]["pessimistic"]["PORTFOLIO_EW5"]["clears_gate4"]),
        by_year=vb["by_year"],
        after_divergence_noise_stress=dict(
            sharpe_median=sB["portfolio_sharpe_median"], pf_median=sB["portfolio_pf_median"],
            median_draw_gate4=sB["median_draw_gate4"]["clears_gate4"],
            median_draw_gate5=sB["median_draw_gate5"]["clears_gate4"],
            median_draw_sharpe_ci=[sB["median_draw_gate4"]["sharpe_lo"],
                                   sB["median_draw_gate4"]["sharpe_hi"]],
            median_draw_pf_ci=[sB["median_draw_gate4"]["pf_lo"],
                               sB["median_draw_gate4"]["pf_hi"]]),
        forward_2026_gate4=bugs["forward_2026_subperiod"][
            "PRIMARY_B_trailing_sign"]["clears_gate4"],
        forward_2026_net_pct_per_yr=bugs["forward_2026_subperiod"][
            "PRIMARY_B_trailing_sign"].get("net_pct_per_yr"))
    verdict["decay"] = {
        "PRIMARY_A_active_frac_by_year": {
            y: v["active_frac"] for y, v in hp["by_year"].items()},
        "PRIMARY_B_ret_pct_by_year": {y: v["ret_pct"] for y, v in vb["by_year"].items()},
        "reading": ("The venue spread is compressing.  PRIMARY_A's threshold stops firing "
                    "entirely in 2026; PRIMARY_B stays positive but its annual return "
                    "falls by roughly an order of magnitude from 2024 to 2026."),
    }
    out["verdict"] = verdict

    print()
    print("=" * 100)
    print("VERDICT  (rigor gate steps 4 + 5, headline = PRIMARY_A / typical / EW5 portfolio)")
    print("=" * 100)
    print(f"  gate4 (both CIs exclude breakeven): {'PASS' if verdict['gate4_portfolio'] else 'FAIL'}")
    print(f"     Sharpe {hp['sharpe_point']:+.3f}  CI95 [{hp['sharpe_lo']:+.3f}, {hp['sharpe_hi']:+.3f}]")
    print(f"     PF     {hp['pf_point']:.4f}  CI95 [{hp['pf_lo']:.4f}, {hp['pf_hi']:.4f}]")
    print(f"  gate5 (drop best year {exb['excluded_year']}): {'PASS' if verdict['gate5_portfolio'] else 'FAIL'}")
    print(f"     Sharpe {exb['sharpe_point']:+.3f}  CI95 [{exb['sharpe_lo']:+.3f}, {exb['sharpe_hi']:+.3f}]")
    print(f"     PF     {exb['pf_point']:.4f}  CI95 [{exb['pf_lo']:.4f}, {exb['pf_hi']:.4f}]")
    print(f"  per-symbol clearing gate4      : {syms_pass or 'NONE'}")
    print(f"  per-symbol clearing gate4+gate5: {syms_pass_fluke or 'NONE'}")
    print(f"  >>> CLEARS_BAR = {verdict['clears_bar']}")
    print()
    print("  OOS by calendar year (headline portfolio; 2023 partial from May 12, "
          "2026 partial to Jul 31):")
    for y, v in hp["by_year"].items():
        print(f"     {y}  n={v['n']:5d}  ret={v['ret_pct']:+7.3f}%  "
              f"SR={v['sharpe']:+6.2f}  PF={v['pf']:5.3f}  active={v['active_frac']*100:4.1f}%")
    V = verdict["variant_PRIMARY_B_trailing_sign"]
    print()
    print("  VARIANT PRIMARY_B_trailing_sign (NOT the headline rule):")
    print(f"     gate4={'PASS' if V['gate4'] else 'FAIL'}  gate5={'PASS' if V['gate5'] else 'FAIL'}"
          f"  all-3-cost-scenarios={'PASS' if V['gate4_all_three_cost_scenarios'] else 'FAIL'}")
    print(f"     Sharpe {V['sharpe_point']:+.3f} CI95 [{V['sharpe_lo']:+.3f}, {V['sharpe_hi']:+.3f}]"
          f"   PF {V['pf_point']:.4f} CI95 [{V['pf_lo']:.4f}, {V['pf_hi']:.4f}]")
    A = V["after_divergence_noise_stress"]
    print(f"     after measured-divergence-noise stress: SR med {A['sharpe_median']:+.3f} "
          f"CI [{A['median_draw_sharpe_ci'][0]:+.3f},{A['median_draw_sharpe_ci'][1]:+.3f}], "
          f"PF med {A['pf_median']:.3f} CI [{A['median_draw_pf_ci'][0]:.3f},"
          f"{A['median_draw_pf_ci'][1]:.3f}]  gate4="
          f"{'PASS' if A['median_draw_gate4'] else 'FAIL'} gate5="
          f"{'PASS' if A['median_draw_gate5'] else 'FAIL'}")
    print(f"     by year: " + "  ".join(f"{y}:{r:+.2f}%"
                                        for y, r in verdict['decay']['PRIMARY_B_ret_pct_by_year'].items()))
    print(f"     forward 2026-only gate4={'PASS' if V['forward_2026_gate4'] else 'FAIL'} "
          f"(net {V['forward_2026_net_pct_per_yr']:+.3f}%/yr)")

    (RES / "cex_dex_funding_differential_results.json").write_text(
        json.dumps(out, indent=1, default=float))
    print(f"\nwrote {RES / 'cex_dex_funding_differential_results.json'}")
    print(f"elapsed {(dt.datetime.now(dt.timezone.utc) - t0).total_seconds():.1f}s")


if __name__ == "__main__":
    main()
