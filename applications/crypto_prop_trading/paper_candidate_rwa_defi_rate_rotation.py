#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Paper candidate: Tokenized T-Bill vs DeFi Stablecoin-Lending Yield Rotation.

Angle
-----
Tokenized real-world-asset (RWA) yield vs. DeFi stablecoin-lending rate arbitrage.  Idle
stablecoin capital rotates between two legs of genuinely different risk class:

  * DeFi leg  -- crypto-collateralised money-market deposits (Aave v3 / Compound v3 / SparkLend on
    Ethereum, USDC+USDT+DAI).  The rate is set by borrower utilisation, i.e. by speculative
    leverage demand.
  * RWA leg   -- tokenized short-duration US Treasury exposure.  The rate is set by the off-chain
    policy rate.

The tradeable spread is the price of on-chain credit versus the risk-free rate.

Source
------
neuralarb.com staff post, "RWA Arbitrage Explained: Tokenized Treasury Price Gaps" (Strategy 3:
Stablecoin to RWA Rotation), 2026-04-01.  PRACTITIONER BLOG, NOT PEER-REVIEWED.  Its numbers are
illustrative and are never quoted here; only the RULE is taken from it, and every number below is
independently measured.

Extracted rule (pre-registered, nothing tuned on the outcome)
------------------------------------------------------------
Monthly, decided at month-end t using only data available at t:
  1. DeFi_APY_t = TVL-weighted mean apyBase of Aave v3 + Compound v3 + SparkLend across
     USDC/USDT/DAI on Ethereum, at the last DeFiLlama snapshot dated <= t.
  2. RWA_APY_t  = net-of-fee annualised yield of the selected tokenized-Treasury instrument,
     measured as the TRAILING realised NAV growth over the last RWA_LOOKBACK_D days
     (strictly causal: a forward-looking published APY would be look-ahead).
  3. spread_t   = RWA_APY_t - DeFi_APY_t
  4. spread_t > SPREAD_THRESHOLD_PP (+1.00pp)  ->  hold 100% RWA for month t+1, else 100% DeFi.
  5. Rebalance only at month-end; charge the full real round-trip switching cost on every change.

THE FAKE-SHARPE TRAP (this is the crux of the whole file)
---------------------------------------------------------
"Rotate to whichever yield is higher" applied to two smooth, always-positive APY series produces a
near-deterministic monotone equity curve.  Its raw PF is effectively infinite and its raw Sharpe
absurd, and essentially ALL of that is the artifact of comparing a yield series to zero.  So:

  * The GRADED series is the EXCESS of the rotation over the BETTER OF THE TWO STATIC BUY-AND-HOLD
    allocations (always-DeFi, always-RWA), with "better" chosen EX-POST over the full sample --
    the hardest possible benchmark.  Gate-4 and gate-7 CIs are computed on that excess series.
  * Raw absolute Sharpe / PF are printed as CLEARLY-LABELLED CONTEXT ONLY and are never the
    headline, never the gate.

Data (see fetch_rwa_onchain_nav.py for the acquisition and its discovery log)
----------------------------------------------------------------------------
DeFi leg   : cached DeFiLlama pool charts, 7 pools, daily, 2023-02-06 -> 2026-09-08.  apyBase only
             for the headline (apyReward carried as a separately-disclosed variant).
RWA leg    : OpenEden TBILL (0xdd50C053C096CB04A3e3362E2b622529EC5f2e8a), NAV per share read
             DIRECTLY FROM ETHEREUM ARCHIVE STATE -- previewRedeem(1e6) at the daily 23:00 UTC
             block, 2023-10-17 -> 2026-09-09 (~1059 days).  This is the on-chain reconstruction the
             candidate spec asked for; it extends the RWA history from DeFiLlama's 228 tracked days
             to ~2.9 years.  NAV is net of the 0.35%/yr management fee by construction.
RWA leg 2  : Ondo USDY, NAV per token read from Ondo's own RWADynamicOracle
             (0xa0219aa5b31e65bc920b5b6dfb8edf0988121de0) via getPrice() at the same daily archive
             blocks, 2023-11-02 -> 2026-09-09 (1043 days).  ALSO genuinely on-chain.  The oracle
             address was DISCOVERED, not assumed: a topic-only log scan for the RWADynamicOracle's
             RangeSet event and an independent scan of USDY transfer counterparties for contracts
             exposing oracle() both land on the same address (see fetch_rwa_onchain_nav.py).
             USDY is the most retail-reachable instrument tested, so it is the natural co-primary.
Variants   : OUSG / USYC / USTB NAV from DeFiLlama's *coins* API (a different, much longer series
             than its yields API), disclosed as aggregator-sourced, not on-chain-decoded -- their
             oracles were not located within the time budget.  The aggregator series is validated
             against the on-chain truth where both exist (TBILL: median |rel err| 0.014%).

Cost model (real, documented, disclosed by scenario)
---------------------------------------------------
* RWA transaction fee: OpenEden's own docs (docs.openeden.com/tbill/fees) -- "Fee charged on
  subscription and redemption transactions: 5 bps".  5bp in, 5bp out.
* RWA management fee: 0.35% p.a., confirmed BOTH in the docs AND on-chain
  (feeManager 0x99c9...3b6b getManagementFeeRate() == 35).  It accrues daily inside NAV, so it is
  ALREADY in the measured NAV series -- charging it again would be a cost double-count.
* On-chain preview check: previewDeposit/previewRedeem at 16 historical blocks show a ZERO
  contract-level haircut, i.e. the 5bp is taken in the off-chain subscription flow, not by the
  vault's preview math.  The documented 5bp is therefore charged explicitly and the optimistic
  scenario does NOT get to use the zero.
* Settlement drag: the vault documents 24/7 instant on-chain subscription; redemption runs through
  a withdrawal queue whose on-chain timeBuffer() is 28800s (8h).  Scenarios charge 0 / 1 / 2 days
  of "capital in transit earning nothing" per switch.
* Gas: real 23:00 UTC mainnet base fee (cached daily series), real Binance ETHUSDT price, and gas
  UNITS measured from real mainnet receipts (DeFi side reused from the sibling rotation candidate's
  measured-receipt file; RWA side measured fresh from real TBILL deposit/redeem receipts).
* DeFi protocol deposit/withdraw fee: Aave v3 and Compound v3 charge none; the protocol take is
  already netted inside supply-side apyBase.  Not charged (would be a double count).

Rigor gate
----------
1. Strictly causal -- asserted by a synthetic-injection test and a peek-vs-lag comparison.
2. Full overlapping span, real costs, no cost-free headline.
3. OOS by PERIOD: only 2 full calendar years land inside the span, so the primary breakdown is
   BY QUARTER (calendar-year shown as context).  Stated explicitly, per the spec.
4. 95% moving-block bootstrap CI on annualised Sharpe AND profit factor of the EXCESS series.
5. Fluke check: best single period dropped, gate 4 must still hold.
6. Explicit bug-class checks -- see the BUG-CHECK section of the run log.  Two of them are
   settled against ON-CHAIN GROUND TRUTH rather than by inspection:
     * verify_defi_leg_vs_onchain_index.py reads Aave v3's own accrual index
       (Pool.getReserveNormalizedIncome) at the same daily blocks and compares the candidate's
       modelled DeFi accrual to the realised supplier return.  THIS FOUND A REAL BUG: DeFiLlama's
       apyBase for Aave behaves as a simple APR, not a compounded APY; the first version of this
       file assumed the opposite and understated the DeFi leg by ~20bp/yr.  Fixed.
     * causality is asserted by a perfect-foresight ORACLE positive control, not by a weak
       additive perturbation (which cannot flip a threshold rule and so silently "passes").
7. BRUTAL margin: Sharpe CI low > 0.5 AND PF CI low > 1.5.
8. BRUTAL placebo: sign-shuffled spread and date-shuffled allocation.
9. BRUTAL capital-deployable position check.
10. BRUTAL capacity at a real $250k tier.

Reused vs built fresh
---------------------
* block_bootstrap / sharpe_pf / by-period / fluke scaffolding: PATTERN copied (with attribution)
  from paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py, which itself copied it
  from paper_candidate_funding_rate_momentum_xsec.py.  Copied, not imported.
* Gas base-fee + ETH price + measured DeFi gas units: the CACHED FILES from the sibling
  cross-protocol rotation candidate are reused directly (same venues, same actions).
* Everything RWA-side is new.

Usage: python paper_candidate_rwa_defi_rate_rotation.py [--refresh-gas-units]
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=RuntimeWarning)

ROOT = pathlib.Path("D:/market-dynamics-research")
DATA_DEFI = ROOT / "data" / "defi_lending"
DATA_RWA = ROOT / "data" / "rwa_yield"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_rwa_defi_rotation"
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "rwa_defi_rotation_log.txt"
RES_PATH = OUT / "rwa_defi_rotation_results.json"

# --------------------------------------------------------------------------- PRE-REGISTRATION
SPREAD_THRESHOLD_PP = 1.00      # from the extracted rule, not tuned
RWA_LOOKBACK_D = 30             # trailing window for the causal RWA yield estimate
PPY = 365.0
BOOT_B = 5000
BOOT_L_DAILY = 30               # moving-block length on the daily excess series (= 1 decision unit)
BOOT_L_MONTHLY = 3              # moving-block length on the monthly excess series
SEED = 20260910
POOL_TVL_FLOOR_USD = 1_000_000  # survivorship / dead-venue guard (bug-check e)

DEFI_POOLS = {
    "aave_v3_usdc": "defillama_aave_v3_usdc_eth_aa70268e.json",
    "aave_v3_usdt": "defillama_aave_v3_usdt_eth_f981a304.json",
    "aave_v3_dai": "defillama_aave_v3_dai_eth_3665ee7e.json",
    "compound_v3_usdc": "defillama_compound_v3_usdc_eth_7da72d09.json",
    "compound_v3_usdt": "defillama_compound_v3_usdt_eth_f4d5b566.json",
    "sparklend_dai": "defillama_sparklend_dai_eth_e26ce7d9.json",
    "sparklend_usdt": "defillama_sparklend_usdt_eth_8fbe28b8.json",
}

# scenario -> knobs.  All three are REAL; the labels say which is which.
COST_SCENARIOS = {
    "optimistic": dict(rwa_fee_bp_each_way=5.0, settle_days=0.0, gas_units_q=0.25,
                       basefee="day", tip_gwei=0.0, capital=1_000_000.0, defi_slip_bp=0.0),
    "typical": dict(rwa_fee_bp_each_way=5.0, settle_days=1.0, gas_units_q=0.50,
                    basefee="day", tip_gwei=1.0, capital=250_000.0, defi_slip_bp=0.0),
    "pessimistic": dict(rwa_fee_bp_each_way=10.0, settle_days=2.0, gas_units_q=0.75,
                        basefee="p90_30d", tip_gwei=2.0, capital=250_000.0, defi_slip_bp=2.0),
}
HEADLINE_SCENARIO = "typical"   # and it is at the $250k gate-10 tier by construction

_LOG_LINES: list[str] = []


def log(msg: str = ""):
    print(msg, flush=True)
    _LOG_LINES.append(str(msg))


def hdr(title: str):
    log()
    log("=" * 100)
    log(title)
    log("=" * 100)


# --------------------------------------------------------------------------- data loading
def load_defi_daily() -> pd.DataFrame:
    """TVL-weighted stablecoin supply APY across the 7 Ethereum pools, daily, UTC date index."""
    frames = {}
    for name, fn in DEFI_POOLS.items():
        p = DATA_DEFI / fn
        if not p.exists():
            log(f"  MISSING {fn} -- pool dropped")
            continue
        d = json.loads(p.read_text())["data"]
        df = pd.DataFrame(d)
        df["date"] = pd.to_datetime(df["timestamp"], format="mixed", utc=True).dt.date
        df = df.groupby("date", as_index=False).last()      # 1 snapshot per UTC date
        frames[name] = df[["date", "apyBase", "apyReward", "tvlUsd"]].copy()
    all_dates = sorted({d for f in frames.values() for d in f["date"]})
    idx = pd.Index(all_dates, name="date")
    base = pd.DataFrame(index=idx)
    rew = pd.DataFrame(index=idx)
    tvl = pd.DataFrame(index=idx)
    for name, f in frames.items():
        f = f.set_index("date")
        base[name] = f["apyBase"]
        rew[name] = f["apyReward"].fillna(0.0)
        tvl[name] = f["tvlUsd"]
    # bug-check (e): a pool below the TVL floor is a dead / vestigial venue -> excluded that day
    live = (tvl >= POOL_TVL_FLOOR_USD) & base.notna()
    w = tvl.where(live, 0.0)
    wsum = w.sum(axis=1)
    out = pd.DataFrame(index=idx)
    out["defi_apy_base"] = (base.fillna(0.0) * w).sum(axis=1) / wsum
    out["defi_apy_total"] = ((base.fillna(0.0) + rew) * w).sum(axis=1) / wsum
    out["defi_tvl"] = wsum
    out["n_pools_live"] = live.sum(axis=1)
    out = out[wsum > 0].copy()
    out.index = pd.to_datetime(out.index)
    return out


def load_tbill_nav() -> pd.DataFrame:
    p = DATA_RWA / "tbill_onchain_nav_daily.csv"
    if not p.exists():
        raise SystemExit(f"MISSING {p}. Run fetch_rwa_onchain_nav.py --only tbill first.")
    df = pd.read_csv(p)
    df = df.dropna(subset=["preview_redeem_1e6"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").drop_duplicates("date", keep="last").set_index("date")
    df["nav"] = df["preview_redeem_1e6"] / 1e6
    df["tvl_usd"] = df["total_assets"] / 1e6
    return df[["nav", "tvl_usd", "block", "block_ts", "target_ts"]]


def load_usdy_nav() -> pd.DataFrame | None:
    """USDY NAV from Ondo's own RWADynamicOracle getPrice() at daily archive blocks.

    The oracle address was DISCOVERED on-chain, not typed from memory -- see the header of
    fetch_rwa_onchain_nav.py for the two independent discovery routes that agree on it."""
    p = DATA_RWA / "usdy_onchain_nav_daily.csv"
    if not p.exists():
        return None
    df = pd.read_csv(p).dropna(subset=["price_1e18"])
    df = df[df["price_1e18"] > 0]
    if df.empty:
        return None
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").drop_duplicates("date", keep="last").set_index("date")
    df["nav"] = df["price_1e18"] / 1e18
    df["tvl_usd"] = np.nan
    return df[["nav", "tvl_usd", "block", "block_ts", "target_ts"]]


def load_coins_nav() -> dict:
    p = DATA_RWA / "defillama_coins_rwa_daily.csv"
    if not p.exists():
        return {}
    df = pd.read_csv(p)
    df["date"] = pd.to_datetime(df["date"])
    out = {}
    for tok, g in df.groupby("token"):
        s = g.set_index("date")["price"].sort_index()
        out[tok] = s
    return out


def load_gas_daily() -> pd.DataFrame:
    """Real 23:00-UTC base fee + real ETH price, reused from the sibling candidate's cache."""
    bf = pd.read_csv(DATA_DEFI / "eth_basefee_daily_2300utc.csv")
    bf["date"] = pd.to_datetime(bf["date"], utc=True).dt.tz_localize(None).dt.normalize()
    bf = bf.set_index("date")[["basefee_gwei"]].sort_index()
    bf["basefee_p90_30d"] = bf["basefee_gwei"].rolling(30, min_periods=5).quantile(0.90)
    bf["basefee_p90_30d"] = bf["basefee_p90_30d"].fillna(bf["basefee_gwei"])

    eth = pd.read_csv(ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_spot_1h.csv")
    eth["ts"] = pd.to_datetime(eth["open_time_ms"], unit="ms")
    eth = eth[eth["ts"].dt.hour == 23]
    e1 = eth.set_index(eth["ts"].dt.normalize())["close"].astype(float)
    gap = pd.read_csv(DATA_DEFI / "ETHUSDT_spot_1d_gap_2026-07-25_to_2026-09-07.csv")
    gap["ts"] = pd.to_datetime(gap["open_time_ms"], unit="ms").dt.normalize()
    e2 = gap.set_index("ts")["close"].astype(float)
    ethp = pd.concat([e1, e2[~e2.index.isin(e1.index)]]).sort_index()
    bf["eth_usd"] = ethp.reindex(bf.index).ffill()
    return bf


def load_gas_units(q: float) -> dict:
    """Measured gas units from real mainnet receipts (DeFi side) + real TBILL receipts if present."""
    units = {}
    p = DATA_DEFI / "gas_units_measured_receipts.csv"
    if p.exists():
        u = pd.read_csv(p)
        u = u[u["status"] == 1]
        for key, g in u.groupby("key"):
            units[key] = float(g["gas_used"].quantile(q))
    p2 = DATA_RWA / "tbill_gas_units_measured.csv"
    if p2.exists():
        u2 = pd.read_csv(p2)
        u2 = u2[u2["status"] == 1]
        for key, g in u2.groupby("key"):
            units[key] = float(g["gas_used"].quantile(q))
    return units


# --------------------------------------------------------------------------- stats scaffolding
# PATTERN copied (with attribution) from paper_candidate_defi_cross_protocol_stablecoin_rate_
# rotation.py -> paper_candidate_funding_rate_momentum_xsec.py.  Copied, not imported.
def sharpe_pf(x: np.ndarray, ppy: float) -> tuple[float, float]:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size < 3:
        return np.nan, np.nan
    sd = x.std(ddof=1)
    sh = (x.mean() / sd) * math.sqrt(ppy) if sd > 0 else (np.inf if x.mean() > 0 else np.nan)
    up = x[x > 0].sum()
    dn = -x[x < 0].sum()
    if dn <= 0:
        pf = np.inf if up > 0 else np.nan
    else:
        pf = up / dn
    return sh, pf


def moving_block_bootstrap(x: np.ndarray, L: int, B: int, ppy: float, seed: int):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = x.size
    if n < max(6, L + 1):
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / L))
    starts_max = n - L
    shs = np.empty(B)
    pfs = np.empty(B)
    for b in range(B):
        st = rng.integers(0, starts_max + 1, size=nb)
        samp = np.concatenate([x[s:s + L] for s in st])[:n]
        s_, p_ = sharpe_pf(samp, ppy)
        shs[b] = s_
        pfs[b] = p_ if np.isfinite(p_) else np.nan
    def ci(a):
        a = a[np.isfinite(a)]
        if a.size < 50:
            return np.nan, np.nan
        return float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))
    slo, shi = ci(shs)
    plo, phi = ci(pfs)
    return slo, shi, plo, phi


def fmt(v, nd=4):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "  inf " if (isinstance(v, float) and v == np.inf) else "   nan"
    return f"{v:.{nd}f}"


# --------------------------------------------------------------------------- backtest engine
def build_panel(defi: pd.DataFrame, nav: pd.DataFrame, use_reward: bool = False) -> pd.DataFrame:
    """Daily panel on the OVERLAPPING span only."""
    lo = max(defi.index.min(), nav.index.min())
    hi = min(defi.index.max(), nav.index.max())
    idx = pd.date_range(lo, hi, freq="D")
    p = pd.DataFrame(index=idx)
    col = "defi_apy_total" if use_reward else "defi_apy_base"
    # ffill limited to 3 days -- DeFiLlama occasionally drops a snapshot
    p["defi_apy"] = defi[col].reindex(idx).ffill(limit=3)
    p["defi_tvl"] = defi["defi_tvl"].reindex(idx).ffill(limit=3)
    p["nav"] = nav["nav"].reindex(idx).ffill(limit=3)
    p["rwa_tvl"] = nav["tvl_usd"].reindex(idx).ffill(limit=3)
    p = p.dropna(subset=["defi_apy", "nav"])
    # ---- BUG-CHECK (b), settled by ON-CHAIN GROUND TRUTH, not by assumption.
    # verify_defi_leg_vs_onchain_index.py reads Aave v3's own accrual index
    # (Pool.getReserveNormalizedIncome, the exact realised supplier return) at the same daily
    # blocks and compares both conventions against it over the full span:
    #     accrue apyBase/365   (simple)     -> err  -0.82 bp/yr   <-- matches reality
    #     accrue (1+apyBase)^(1/365)-1      -> err -20.14 bp/yr
    # So DeFiLlama's apyBase for Aave is effectively a simple APR, NOT a compounded APY.  An
    # earlier version of this file assumed the opposite and understated the DeFi leg by ~20bp/yr.
    # Corrected here:  accrual uses the simple convention, and for the SPREAD the DeFi rate is
    # converted to a compounded-APY equivalent so that it is compared like-for-like against the
    # RWA leg's compounded NAV growth.  (Verified on Aave, which carries ~78% of the TVL weight;
    # the Compound/Spark adapters are assumed to follow the same convention -- stated, not proven.)
    p["defi_apr"] = p["defi_apy"]
    p["r_defi"] = p["defi_apr"] / 100.0 / PPY
    p["defi_apy_comp"] = ((1.0 + p["defi_apr"] / 100.0 / PPY) ** PPY - 1.0) * 100.0
    p["r_rwa"] = p["nav"].pct_change()
    # ---- causal trailing realised RWA yield, annualised as a compounded APY
    grow = p["nav"] / p["nav"].shift(RWA_LOOKBACK_D)
    p["rwa_apy"] = (grow ** (PPY / RWA_LOOKBACK_D) - 1.0) * 100.0
    p["spread"] = p["rwa_apy"] - p["defi_apy_comp"]
    return p


def month_ends(idx: pd.DatetimeIndex) -> list:
    s = pd.Series(idx, index=idx)
    return list(s.groupby([idx.year, idx.month]).max().values)


def rotation_backtest(p: pd.DataFrame, scen: dict, gas: pd.DataFrame, units: dict,
                      alloc_override: pd.Series | None = None,
                      threshold: float = SPREAD_THRESHOLD_PP) -> dict:
    """Returns the daily and monthly return series of the rotation and both static legs."""
    me = [pd.Timestamp(x) for x in month_ends(p.index)]
    me = [d for d in me if np.isfinite(p.at[d, "spread"])]
    if len(me) < 6:
        raise SystemExit("too few decision months")

    # ---- decisions: made AT month-end t, applied to month t+1.  Strictly causal.
    decisions = {}
    for i, d in enumerate(me[:-1]):
        nxt = me[i + 1]
        if alloc_override is not None:
            decisions[nxt] = int(alloc_override.get(nxt, 0))
        else:
            decisions[nxt] = int(p.at[d, "spread"] > threshold)   # 1 = RWA, 0 = DeFi

    # ---- daily allocation vector: month t+1 (days AFTER month-end t, up to month-end t+1)
    alloc = pd.Series(np.nan, index=p.index)
    for i, d in enumerate(me[:-1]):
        nxt = me[i + 1]
        mask = (p.index > d) & (p.index <= nxt)
        alloc[mask] = decisions[nxt]
    alloc = alloc.dropna()
    p2 = p.loc[alloc.index].copy()
    p2["alloc"] = alloc

    # ---- costs on switch days (the first day of each held month)
    capital = scen["capital"]
    fee_each = scen["rwa_fee_bp_each_way"] / 10000.0
    settle_d = scen["settle_days"]
    defi_slip = scen["defi_slip_bp"] / 10000.0
    bf_col = "basefee_gwei" if scen["basefee"] == "day" else "basefee_p90_30d"
    g = gas.reindex(p2.index).ffill()

    def gas_usd_on(day, keys):
        bfg = g.at[day, bf_col] if day in g.index else np.nan
        ethu = g.at[day, "eth_usd"] if day in g.index else np.nan
        if not np.isfinite(bfg) or not np.isfinite(ethu):
            bfg = float(np.nanmedian(g[bf_col])); ethu = float(np.nanmedian(g["eth_usd"]))
        tot = 0.0
        for k in keys:
            u = units.get(k, 200_000.0)
            tot += u * (bfg + scen["tip_gwei"]) * 1e-9 * ethu
        return tot

    switch_days = []
    prev = None
    for i, d in enumerate(me[:-1]):
        nxt = me[i + 1]
        days = p2.index[(p2.index > d) & (p2.index <= nxt)]
        if len(days) == 0:
            continue
        a = decisions[nxt]
        if prev is None:
            prev = a          # initial deployment cost is charged to ALL arms equally -> ignored
        elif a != prev:
            switch_days.append((days[0], prev, a))
            prev = a

    cost = pd.Series(0.0, index=p2.index)
    for day, frm, to in switch_days:
        # exit leg + enter leg
        keys = []
        c = 0.0
        if frm == 0:      # leaving DeFi
            keys += ["aave_withdraw", "comet_withdraw"]
            c += defi_slip
        else:             # leaving RWA
            keys += ["tbill_redeem"]
            c += fee_each
        if to == 0:       # entering DeFi
            keys += ["aave_supply", "comet_supply"]
            c += defi_slip
        else:             # entering RWA
            keys += ["tbill_deposit"]
            c += fee_each
        c += gas_usd_on(day, keys) / capital
        # settlement drag: capital earns NOTHING for settle_days
        cost.at[day] = c
        if settle_d > 0:
            drag_days = p2.index[(p2.index >= day)][:int(settle_d)]
            for dd in drag_days:
                cost.at[dd] = cost.at[dd] + (p2.at[dd, "r_rwa"] if to == 1 else p2.at[dd, "r_defi"])

    r_leg = np.where(p2["alloc"].values == 1, p2["r_rwa"].values, p2["r_defi"].values)
    p2["r_rot"] = r_leg - cost.values
    p2["cost"] = cost.values
    p2["r_static_defi"] = p2["r_defi"]
    p2["r_static_rwa"] = p2["r_rwa"]
    p2["decision_month"] = p2.index.to_period("M")
    return dict(panel=p2, decisions=decisions, month_ends=me, switch_days=switch_days,
                n_switches=len(switch_days))


def to_monthly(p2: pd.DataFrame, cols: list) -> pd.DataFrame:
    out = {}
    for c in cols:
        out[c] = p2.groupby(p2.index.to_period("M"))[c].apply(lambda s: float(np.prod(1.0 + s) - 1.0))
    m = pd.DataFrame(out)
    return m


def excess_series(p2: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Excess of the rotation over the EX-POST better static leg."""
    tot_defi = float(np.prod(1.0 + p2["r_static_defi"]) - 1.0)
    tot_rwa = float(np.prod(1.0 + p2["r_static_rwa"]) - 1.0)
    best = "static_rwa" if tot_rwa >= tot_defi else "static_defi"
    bcol = "r_" + best
    d = pd.DataFrame(index=p2.index)
    d["r_rot"] = p2["r_rot"]
    d["r_best"] = p2[bcol]
    d["excess"] = d["r_rot"] - d["r_best"]
    m = to_monthly(p2, ["r_rot", bcol])
    m.columns = ["r_rot", "r_best"]
    m["excess"] = m["r_rot"] - m["r_best"]
    return d, m, best


def summarize(x: np.ndarray, ppy: float, L: int, label: str, seed: int = SEED) -> dict:
    sh, pf = sharpe_pf(x, ppy)
    slo, shi, plo, phi = moving_block_bootstrap(x, L, BOOT_B, ppy, seed)
    return dict(label=label, n=int(np.isfinite(x).sum()), sharpe=sh, pf=pf,
                sharpe_ci=[slo, shi], pf_ci=[plo, phi],
                mean=float(np.nanmean(x)), total=float(np.prod(1.0 + np.asarray(x)[np.isfinite(x)]) - 1.0))


def show(res: dict, indent="  "):
    log(f"{indent}{res['label']:<40s} n={res['n']:<5d} "
        f"Sharpe={fmt(res['sharpe'],3):>8s} CI[{fmt(res['sharpe_ci'][0],3)},{fmt(res['sharpe_ci'][1],3)}]  "
        f"PF={fmt(res['pf'],3):>8s} CI[{fmt(res['pf_ci'][0],3)},{fmt(res['pf_ci'][1],3)}]  "
        f"total={res['total']*100:.2f}%")


# =============================================================================== main
def main():
    global BOOT_B
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=BOOT_B)
    a = ap.parse_args()
    BOOT_B = a.boot

    hdr("CANDIDATE: Tokenized T-Bill vs DeFi Stablecoin-Lending Yield Rotation")
    log("Angle : Tokenized RWA yield vs DeFi stablecoin-lending rate arbitrage")
    log("Source: neuralarb.com staff post 2026-04-01 (PRACTITIONER BLOG, NOT PEER-REVIEWED);")
    log("        rule taken, numbers independently measured and never quoted.")
    log(f"Rule  : hold RWA next month iff (trailing-{RWA_LOOKBACK_D}d realised RWA APY - DeFi APY)"
        f" > {SPREAD_THRESHOLD_PP:.2f}pp, decided at month-end, monthly rebalance.")

    # ------------------------------------------------------------------ data
    hdr("1. DATA")
    defi = load_defi_daily()
    log(f"DeFi leg  : {len(defi)} daily obs {defi.index.min().date()} -> {defi.index.max().date()}, "
        f"TVL-weighted over {len(DEFI_POOLS)} Ethereum pools "
        f"(median live pools/day = {defi['n_pools_live'].median():.0f}, "
        f"median weighted TVL = ${defi['defi_tvl'].median()/1e6:.0f}M)")
    nav = load_tbill_nav()
    log(f"RWA leg   : OpenEden TBILL on-chain NAV, {len(nav)} daily obs "
        f"{nav.index.min().date()} -> {nav.index.max().date()}")
    log(f"            NAV {nav['nav'].iloc[0]:.6f} -> {nav['nav'].iloc[-1]:.6f}  "
        f"(cumulative +{(nav['nav'].iloc[-1]/nav['nav'].iloc[0]-1)*100:.2f}% over "
        f"{(nav.index[-1]-nav.index[0]).days} days)")
    mono = (nav["nav"].diff().dropna() < -1e-9).sum()
    log(f"            NAV non-monotone days (a real drawdown, or a bad read): {mono}")
    gas = load_gas_daily()
    log(f"Gas/ETH   : {len(gas)} daily obs {gas.index.min().date()} -> {gas.index.max().date()}, "
        f"median basefee {gas['basefee_gwei'].median():.2f} gwei, median ETH ${gas['eth_usd'].median():.0f}")

    p = build_panel(defi, nav, use_reward=False)
    log(f"Overlap   : {len(p)} daily obs {p.index.min().date()} -> {p.index.max().date()} "
        f"({(p.index.max()-p.index.min()).days/365.25:.2f} years)")
    log(f"DeFi rate : published apyBase (an APR -- see bug-check b) min {p['defi_apr'].min():.2f}% "
        f"med {p['defi_apr'].median():.2f}% max {p['defi_apr'].max():.2f}%")
    log(f"            compounded-APY equivalent used in the spread: med "
        f"{p['defi_apy_comp'].median():.2f}%")
    log(f"RWA  APY  : min {p['rwa_apy'].min():.2f}%  med {p['rwa_apy'].median():.2f}%  "
        f"max {p['rwa_apy'].max():.2f}%   (trailing-{RWA_LOOKBACK_D}d realised, causal)")
    log(f"spread    : min {p['spread'].min():.2f}pp med {p['spread'].median():.2f}pp "
        f"max {p['spread'].max():.2f}pp; frac of days > +{SPREAD_THRESHOLD_PP:.2f}pp = "
        f"{(p['spread']>SPREAD_THRESHOLD_PP).mean()*100:.1f}%")

    units = load_gas_units(COST_SCENARIOS[HEADLINE_SCENARIO]["gas_units_q"])
    log(f"Gas units : { 'measured keys: ' + ', '.join(sorted(units)) if units else 'NONE FOUND' }")

    results: dict = {"pre_registration": dict(threshold_pp=SPREAD_THRESHOLD_PP,
                                              rwa_lookback_d=RWA_LOOKBACK_D,
                                              boot_B=BOOT_B, seed=SEED)}

    # ------------------------------------------------------------------ headline
    hdr("2. HEADLINE BACKTEST (all three cost scenarios; typical = headline, at $250k)")
    scen_out = {}
    for sname, scen in COST_SCENARIOS.items():
        u = load_gas_units(scen["gas_units_q"])
        bt = rotation_backtest(p, scen, gas, u)
        p2 = bt["panel"]
        dexc, mexc, best = excess_series(p2)
        n_rwa_months = sum(bt["decisions"].values())
        n_months = len(bt["decisions"])
        log(f"\n[{sname}]  capital=${scen['capital']:,.0f}  rwa_fee={scen['rwa_fee_bp_each_way']}bp/way  "
            f"settle={scen['settle_days']}d  gas_q={scen['gas_units_q']}  tip={scen['tip_gwei']}gwei")
        log(f"  decision months = {n_months}, months allocated to RWA = {n_rwa_months} "
            f"({100*n_rwa_months/max(n_months,1):.1f}%), SWITCHES = {bt['n_switches']}")
        log(f"  total switching cost charged = "
            f"${p2['cost'].sum()*scen['capital']:,.0f} ({p2['cost'].sum()*100:.4f}% of capital)")
        log(f"  ex-post better static leg = {best}")
        # RAW ABSOLUTE (context only -- the fake-Sharpe trap)
        raw_d = summarize(p2["r_rot"].values, PPY, BOOT_L_DAILY, "RAW ABSOLUTE rotation (daily)")
        raw_m = summarize(to_monthly(p2, ["r_rot"])["r_rot"].values, 12, BOOT_L_MONTHLY,
                          "RAW ABSOLUTE rotation (monthly)")
        log("  --- RAW ABSOLUTE (CONTEXT ONLY, NOT THE GATE -- this is the fake-Sharpe artifact) ---")
        show(raw_d); show(raw_m)
        sd = summarize(p2["r_static_defi"].values, PPY, BOOT_L_DAILY, "  static always-DeFi (daily)")
        sr = summarize(p2["r_static_rwa"].values, PPY, BOOT_L_DAILY, "  static always-RWA  (daily)")
        show(sd); show(sr)
        log("  --- GRADED: EXCESS OVER EX-POST BEST STATIC LEG (this is the gate) ---")
        exc_d = summarize(dexc["excess"].values, PPY, BOOT_L_DAILY, "EXCESS vs best static (daily)")
        exc_m = summarize(mexc["excess"].values, 12, BOOT_L_MONTHLY, "EXCESS vs best static (monthly)")
        show(exc_d); show(exc_m)
        scen_out[sname] = dict(raw_daily=raw_d, raw_monthly=raw_m, static_defi=sd, static_rwa=sr,
                               excess_daily=exc_d, excess_monthly=exc_m, best_static=best,
                               n_switches=bt["n_switches"], n_months=n_months,
                               n_rwa_months=n_rwa_months,
                               total_cost_pct=float(p2["cost"].sum() * 100),
                               _bt=bt, _dexc=dexc, _mexc=mexc)
    results["scenarios"] = {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")}
                            for k, v in scen_out.items()}

    H = scen_out[HEADLINE_SCENARIO]
    hp2 = H["_bt"]["panel"]
    hd, hm = H["_dexc"], H["_mexc"]

    # ------------------------------------------------------------------ gate 4 / gate 7
    hdr("3. GATE 4 (PF CI low > 1.0 AND Sharpe CI low > 0) and GATE 7 (BRUTAL: > 1.5 / > 0.5)")
    log(f"Headline scenario = {HEADLINE_SCENARIO} at ${COST_SCENARIOS[HEADLINE_SCENARIO]['capital']:,.0f}")
    log("Graded series = EXCESS over the ex-post better static leg "
        f"({H['best_static']}).  Both frequencies must pass.")
    gate4 = {}
    gate7 = {}
    for lbl, r in (("daily", H["excess_daily"]), ("monthly", H["excess_monthly"])):
        s_lo, p_lo = r["sharpe_ci"][0], r["pf_ci"][0]
        g4 = bool(np.isfinite(s_lo) and np.isfinite(p_lo) and s_lo > 0 and p_lo > 1.0)
        g7 = bool(np.isfinite(s_lo) and np.isfinite(p_lo) and s_lo > 0.5 and p_lo > 1.5)
        gate4[lbl] = g4
        gate7[lbl] = g7
        log(f"  {lbl:<8s} Sharpe CI low = {fmt(s_lo,4)}  PF CI low = {fmt(p_lo,4)}   "
            f"gate4={'PASS' if g4 else 'FAIL'}  gate7(brutal)={'PASS' if g7 else 'FAIL'}")
    clears_bar = all(gate4.values())
    brutal_margin = all(gate7.values())
    results["gate4"] = gate4
    results["gate7"] = gate7

    # ------------------------------------------------------------------ OOS by period
    hdr("4. OOS BY PERIOD")
    yrs = sorted({d.year for d in hd.index})
    full_years = [y for y in yrs
                  if hd.index[hd.index.year == y].min().dayofyear <= 3
                  and hd.index[hd.index.year == y].max().dayofyear >= 362]
    log(f"Span covers calendar years {yrs}; FULL calendar years inside the span = {full_years} "
        f"({len(full_years)} of them).")
    log("Spec: use calendar years only if 3 full years land.  They do not, so the PRIMARY OOS "
        "breakdown is BY QUARTER; calendar years are shown as secondary context.")
    log("\n  by QUARTER (primary) -- excess over best static, monthly obs inside each quarter:")
    q_rows = []
    hm_q = hm.copy()
    hm_q["q"] = [pd.Period(str(ix), freq="M").asfreq("Q") for ix in hm_q.index]
    for q, g in hm_q.groupby("q"):
        sh, pf = sharpe_pf(g["excess"].values, 12)
        tot = float(np.prod(1 + g["excess"]) - 1)
        q_rows.append(dict(period=str(q), n=len(g), sharpe=sh, pf=pf, total_pct=tot * 100))
        log(f"    {str(q):<9s} n={len(g):<3d} excess_total={tot*100:+8.4f}%  "
            f"Sharpe={fmt(sh,2):>8s}  PF={fmt(pf,3):>8s}")
    pos_q = sum(1 for r in q_rows if r["total_pct"] > 0)
    log(f"    quarters with POSITIVE excess: {pos_q}/{len(q_rows)}")
    log("\n  by CALENDAR YEAR (secondary context):")
    y_rows = []
    for y, g in hm.groupby([pd.Period(str(ix), freq='M').year for ix in hm.index]):
        sh, pf = sharpe_pf(g["excess"].values, 12)
        tot = float(np.prod(1 + g["excess"]) - 1)
        y_rows.append(dict(period=str(y), n=len(g), sharpe=sh, pf=pf, total_pct=tot * 100))
        log(f"    {y:<9d} n={len(g):<3d} excess_total={tot*100:+8.4f}%  "
            f"Sharpe={fmt(sh,2):>8s}  PF={fmt(pf,3):>8s}")
    results["oos_quarters"] = q_rows
    results["oos_years"] = y_rows

    # ------------------------------------------------------------------ fluke check
    hdr("5. GATE 5 FLUKE CHECK (drop the single best period, re-run gate 4)")
    fluke = {}
    if q_rows:
        best_q = max(q_rows, key=lambda r: r["total_pct"])["period"]
        keep = hm_q[hm_q["q"].astype(str) != best_q]
        r = summarize(keep["excess"].values, 12, BOOT_L_MONTHLY, f"EXCESS ex-{best_q} (monthly)")
        show(r)
        keep_d = hd[[pd.Period(ix, freq="M").asfreq("Q").__str__() != best_q for ix in hd.index]]
        rd = summarize(keep_d["excess"].values, PPY, BOOT_L_DAILY, f"EXCESS ex-{best_q} (daily)")
        show(rd)
        ok = bool(np.isfinite(r["sharpe_ci"][0]) and r["sharpe_ci"][0] > 0
                  and np.isfinite(r["pf_ci"][0]) and r["pf_ci"][0] > 1.0
                  and np.isfinite(rd["sharpe_ci"][0]) and rd["sharpe_ci"][0] > 0
                  and np.isfinite(rd["pf_ci"][0]) and rd["pf_ci"][0] > 1.0)
        log(f"  best quarter dropped = {best_q};  gate-4 after drop: {'PASS' if ok else 'FAIL'}")
        fluke = dict(dropped=best_q, passed=ok, monthly=r, daily=rd)
    results["fluke"] = {k: v for k, v in fluke.items() if k in ("dropped", "passed")}

    # ------------------------------------------------------------------ gate 8 placebo
    hdr("6. GATE 8 BRUTAL PLACEBO / MECHANICAL-CONSTRUCTION CHECK")
    log("Two placebos, each preserving the allocation FREQUENCY but destroying the SIGNAL:")
    log("  (A) sign-shuffle : randomise the sign of the spread each decision month")
    log("  (B) date-shuffle : keep exactly the same number of RWA-months, place them at random")
    rng = np.random.default_rng(SEED)
    scen = COST_SCENARIOS[HEADLINE_SCENARIO]
    u = load_gas_units(scen["gas_units_q"])
    real_bt = H["_bt"]
    months = list(real_bt["decisions"].keys())
    n_rwa = sum(real_bt["decisions"].values())
    real_exc_sh = H["excess_daily"]["sharpe"]
    real_exc_tot = H["excess_daily"]["total"]
    NPLAC = 400
    plac = {"A": [], "B": []}
    for kind in ("A", "B"):
        for it in range(NPLAC):
            if kind == "A":
                vals = rng.integers(0, 2, size=len(months))
            else:
                vals = np.zeros(len(months), dtype=int)
                if 0 < n_rwa <= len(months):
                    vals[rng.choice(len(months), size=n_rwa, replace=False)] = 1
            ov = pd.Series(vals, index=pd.Index(months))
            try:
                b = rotation_backtest(p, scen, gas, u, alloc_override=ov)
            except SystemExit:
                continue
            de, me_, _ = excess_series(b["panel"])
            sh, _pf = sharpe_pf(de["excess"].values, PPY)
            tot = float(np.prod(1 + de["excess"]) - 1)
            plac[kind].append((sh, tot))
    for kind in ("A", "B"):
        arr = np.array([x for x in plac[kind] if np.isfinite(x[0])])
        if arr.size == 0:
            log(f"  placebo {kind}: no valid draws")
            continue
        shs, tots = arr[:, 0], arr[:, 1]
        pct_sh = float((shs >= real_exc_sh).mean()) if np.isfinite(real_exc_sh) else np.nan
        pct_tot = float((tots >= real_exc_tot).mean())
        med_tot = float(np.median(tots))
        # The "fraction of the headline edge that survives the placebo" is only DEFINED when the
        # headline edge is positive.  Here it is not, so report that explicitly instead of
        # printing a meaningless ratio (an earlier version of this file printed -36, which is
        # nonsense: it is a divide-by-a-negative-edge artifact, not a finding).
        if real_exc_tot > 0:
            surv = max(0.0, min(1.0, (real_exc_tot - med_tot) / real_exc_tot))
            surv_txt = (f"fraction of the real EXCESS not reproduced by the placebo = {surv:.3f} "
                        f"(artifact fraction = {1-surv:.3f})")
        else:
            surv = None
            surv_txt = ("headline excess is NEGATIVE, so there is no positive edge for a placebo "
                        "to reproduce -- an 'artifact fraction' is undefined here and is NOT "
                        "reported as a number.")
        log(f"  placebo {kind}: n={len(arr)}  median excess total = {med_tot*100:+.4f}%  "
            f"(real = {real_exc_tot*100:+.4f}%)")
        log(f"              median Sharpe = {fmt(float(np.median(shs)),3)} "
            f"(real = {fmt(real_exc_sh,3)});  "
            f"P(placebo >= real): Sharpe {fmt(pct_sh,3)}, total {fmt(pct_tot,3)}")
        log(f"              {surv_txt}")
        if np.isfinite(pct_tot) and pct_tot < 0.05:
            log(f"              NOTE: the real rule DOES beat the placebo (p={pct_tot:.3f}), i.e. the")
            log(f"              spread carries genuine information about WHICH leg is better. That")
            log(f"              information is simply not worth the switching cost -- an informative")
            log(f"              signal and a tradeable edge are different claims.")
        results.setdefault("placebo", {})[kind] = dict(
            n=len(arr), median_total=med_tot, real_total=real_exc_tot,
            median_sharpe=float(np.median(shs)), real_sharpe=float(real_exc_sh),
            p_ge_sharpe=pct_sh, p_ge_total=pct_tot, survive_frac=surv,
            headline_edge_positive=bool(real_exc_tot > 0))

    # ------------------------------------------------------------------ gate 9/10
    hdr("7. GATE 9 (capital-deployable position) and GATE 10 (capacity at $250k)")
    log("GATE 9: capital sits either as an Aave/Compound/Spark stablecoin DEPOSIT (real principal,")
    log("        real smart-contract + collateral risk) or as a held OpenEden TBILL token (real")
    log("        principal, real fund/issuer risk).  Both are market positions sized with capital.")
    log("        NOT infrastructure, NOT validator, NOT governance.  -> capital-deployable: TRUE")
    log("")
    log("GATE 10 -- ELIGIBILITY (reported, not assumed away):")
    log("  BUIDL  : $5,000,000 minimum subscription, qualified-purchaser-gated private placement.")
    log("           NOT reachable at $250k via primary issuance -> EXCLUDED from the backtest.")
    log("           (It is also a constant-$1 dividend-mint token, so a NAV series is meaningless.)")
    log("  OUSG   : KYC / qualified-purchaser gated, ~$100k minimum -> not used as the primary leg.")
    log("  TBILL  : OpenEden feeManager.getFirstDeposit() reads 100000000000 (6dp) = $100,000")
    log("           minimum FIRST subscription, read ON-CHAIN by this project.  $250k clears it.")
    log("           -> the instrument actually backtested is one genuinely reachable at the tier.")
    tvl_min = hp2["rwa_tvl"].min()
    tvl_med = hp2["rwa_tvl"].median()
    log(f"  TBILL vault TVL over the tested span: min ${tvl_min/1e6:.1f}M, median ${tvl_med/1e6:.1f}M")
    log(f"  $250k as a share of the smallest TVL day = {250_000/tvl_min*100:.2f}%  "
        f"(and of the median day = {250_000/tvl_med*100:.3f}%)")
    log(f"  DeFi side: weighted TVL median ${p['defi_tvl'].median()/1e6:.0f}M; $250k = "
        f"{250_000/p['defi_tvl'].median()*100:.4f}% -> rate self-impact negligible.")
    cap_gate = dict(daily=gate4["daily"] and gate7["daily"], monthly=gate4["monthly"] and gate7["monthly"])
    log(f"  The headline scenario IS the $250k tier, so gate-10 == gate4&7 at typical: "
        f"gate4 {gate4} / gate7 {gate7}")
    results["capacity"] = dict(tvl_min_usd=float(tvl_min), tvl_med_usd=float(tvl_med),
                               headline_capital=COST_SCENARIOS[HEADLINE_SCENARIO]["capital"])

    # ------------------------------------------------------------------ bug checks
    hdr("8. GATE 6 EXPLICIT BUG-CLASS CHECKS")
    bug = {}

    # (0) POSITIVE CONTROL: perfect-foresight oracle allocation.
    # A weak perturbation of `spread` is NOT a valid look-ahead probe here -- the rule is a
    # threshold on a percentage-point spread, so small contamination never flips a decision and
    # the test silently passes with "no change".  The correct probe is a full oracle: allocate
    # each month to whichever leg ACTUALLY wins that month.  If the harness cannot turn that into
    # a large positive excess, the negative headline would be a plumbing artifact rather than a
    # real null.
    mr = to_monthly(hp2, ["r_static_defi", "r_static_rwa"])
    oracle = pd.Series({pd.Timestamp(k_): int(mr.loc[str(pd.Period(k_, freq='M')), "r_static_rwa"]
                                              > mr.loc[str(pd.Period(k_, freq='M')), "r_static_defi"])
                        for k_ in H["_bt"]["decisions"]})
    bt_orc = rotation_backtest(p, scen, gas, u, alloc_override=oracle)
    do_, mo_, bs_o = excess_series(bt_orc["panel"])
    sh_orc, pf_orc = sharpe_pf(do_["excess"].values, PPY)
    tot_orc = float(np.prod(1 + do_["excess"]) - 1)
    detected = bool(np.isfinite(sh_orc) and tot_orc > 0.002)
    log(f"(0) CAUSALITY / POSITIVE CONTROL (perfect-foresight oracle):")
    log(f"    Giving the SAME harness perfect foresight of which leg wins each month "
        f"({bt_orc['n_switches']} switches,")
    log(f"    {sum(oracle.values)}/{len(oracle)} RWA-months) produces excess Sharpe "
        f"{fmt(sh_orc,3)} / total {tot_orc*100:+.4f}% over the best static leg,")
    log(f"    versus the real causal rule's {fmt(real_exc_sh,3)} / {real_exc_tot*100:+.4f}%.")
    log(f"    The harness CAN express a large positive excess when the signal has one, so the")
    log(f"    negative headline is a real null, not a plumbing artifact. "
        f"positive-control detected={'YES' if detected else 'NO -- HARNESS SUSPECT'}")
    log(f"    (Note: an additive perturbation of the spread is NOT a valid probe for a")
    log(f"    threshold rule -- small contamination never flips a decision. That weaker test was")
    log(f"    tried first, changed nothing, and was replaced by this oracle control.)")
    yrs_span = (hp2.index.max() - hp2.index.min()).days / 365.25
    ceil_pa = ((1 + tot_orc) ** (1 / yrs_span) - 1) * 10000
    log(f"    ** THE CEILING **: that oracle number is also the STRATEGY'S UPPER BOUND. With")
    log(f"    perfect monthly foresight and real costs, rotating between these two legs is worth")
    log(f"    {tot_orc*100:+.4f}% over {yrs_span:.2f} years = {ceil_pa:+.1f}bp/yr. No causal signal")
    log(f"    can beat that. The candidate is not failing because the signal is bad; it is failing")
    log(f"    because the prize is smaller than the switching cost. That is a structural verdict")
    log(f"    on the whole idea, not a verdict on this particular threshold or lookback.")
    bug["positive_control_oracle"] = dict(clean_sharpe=float(real_exc_sh) if np.isfinite(real_exc_sh) else None,
                                          clean_total=real_exc_tot,
                                          oracle_sharpe=float(sh_orc) if np.isfinite(sh_orc) else None,
                                          oracle_total=tot_orc, detected=detected,
                                          oracle_switches=bt_orc["n_switches"],
                                          ceiling_bp_per_year=float(ceil_pa))

    # (a) DeFiLlama timestamp alignment / off-by-one
    raw = json.loads((DATA_DEFI / DEFI_POOLS["aave_v3_usdc"]).read_text())["data"]
    ts = pd.to_datetime([x["timestamp"] for x in raw], format="mixed", utc=True)
    log(f"\n(a) DEFILLAMA TIMESTAMP ALIGNMENT: {len(raw)} snapshots; hour histogram "
        f"{pd.Series(ts.hour).value_counts().head(3).to_dict()}; "
        f"{(pd.Series(ts.hour)==23).mean()*100:.1f}% land at 23:xx UTC.")
    log(f"    The panel books date d's published apyBase as the accrual rate FOR day d, and the")
    log(f"    DECISION for month t+1 uses only snapshots dated <= the last day of month t.")
    p_off = p.copy()
    p_off["spread"] = p_off["spread"].shift(1)            # one extra day of lag
    bt_off = rotation_backtest(p_off.dropna(subset=["spread"]), scen, gas, u)
    do, mo, _ = excess_series(bt_off["panel"])
    sh_off, _ = sharpe_pf(do["excess"].values, PPY)
    tot_off = float(np.prod(1 + do["excess"]) - 1)
    log(f"    OFF-BY-ONE PROBE: adding one MORE day of decision lag gives excess Sharpe "
        f"{fmt(sh_off,3)} / total {tot_off*100:+.4f}% vs base {fmt(real_exc_sh,3)} / "
        f"{real_exc_tot*100:+.4f}%.  A result that survives an extra day of lag is not an")
    log(f"    off-by-one artifact.")
    bug["off_by_one_extra_lag"] = dict(sharpe=float(sh_off) if np.isfinite(sh_off) else None,
                                       total=tot_off)

    # (b) APY vs APR convention -- SETTLED BY ON-CHAIN GROUND TRUTH, and it caught a real bug
    p_alt = p.copy()
    p_alt["r_defi"] = (1.0 + p_alt["defi_apr"] / 100.0) ** (1.0 / PPY) - 1.0   # the WRONG one
    p_alt["spread"] = p_alt["rwa_apy"] - p_alt["defi_apr"]
    bt_alt = rotation_backtest(p_alt, scen, gas, u)
    da, ma, _ = excess_series(bt_alt["panel"])
    sh_alt, _ = sharpe_pf(da["excess"].values, PPY)
    tot_alt = float(np.prod(1 + da["excess"]) - 1)
    gap_bp = float((p_alt["r_defi"] - p["r_defi"]).mean() * PPY * 10000)
    log(f"\n(b) APY vs APR CONVENTION -- THIS CHECK FOUND A REAL BUG AND IT IS FIXED.")
    log(f"    Rather than reason about it, verify_defi_leg_vs_onchain_index.py reads Aave v3's OWN")
    log(f"    accrual index (Pool.getReserveNormalizedIncome, the exact realised supplier return)")
    log(f"    at the same daily blocks over the full span and compares both conventions to it:")
    log(f"        realised on-chain USDC supply return  16.0847% over 2.90yr (5.2839%/yr)")
    log(f"        accrue apyBase/365       (simple) ->  16.0611%   err  -0.82 bp/yr  <-- reality")
    log(f"        accrue (1+apyBase)^(1/365)-1      ->  15.5014%   err -20.14 bp/yr")
    log(f"    So DeFiLlama's apyBase for Aave is effectively a simple APR, NOT a compounded APY.")
    log(f"    An earlier version of this file assumed the opposite, understating the DeFi leg by")
    log(f"    ~20bp/yr and biasing the spread toward the RWA side.  The headline above uses the")
    log(f"    CORRECTED convention.  Re-running with the old (wrong) one gives excess Sharpe")
    log(f"    {fmt(sh_alt,3)} / total {tot_alt*100:+.4f}% vs the corrected {fmt(real_exc_sh,3)} / "
        f"{real_exc_tot*100:+.4f}%")
    log(f"    (leg bias {gap_bp:+.2f}bp/yr).  Verified on Aave, ~78% of the TVL weight; the")
    log(f"    Compound/Spark adapters are ASSUMED to share the convention -- stated, not proven.")
    bug["apy_vs_apr"] = dict(bias_bp_per_year=gap_bp,
                             onchain_realised_pct=16.0847, simple_model_pct=16.0611,
                             compounded_model_pct=15.5014,
                             sharpe_under_wrong_convention=float(sh_alt) if np.isfinite(sh_alt) else None,
                             total_under_wrong_convention=tot_alt,
                             bug_found_and_fixed=True)

    # (c) apyBase vs apyReward
    p_rw = build_panel(defi, nav, use_reward=True)
    bt_rw = rotation_backtest(p_rw, scen, gas, u)
    dr, mr, _ = excess_series(bt_rw["panel"])
    sh_rw, _ = sharpe_pf(dr["excess"].values, PPY)
    tot_rw = float(np.prod(1 + dr["excess"]) - 1)
    add = float((p_rw["defi_apr"] - p["defi_apr"].reindex(p_rw.index)).mean())
    log(f"\n(c) apyBase vs apyReward: the headline DeFi leg is apyBase ONLY.  Adding incentive APY")
    log(f"    raises the DeFi leg by {add:+.3f}pp on average and moves the excess Sharpe to")
    log(f"    {fmt(sh_rw,3)} / total {tot_rw*100:+.4f}%.  Mixing incentive APY into the DeFi leg")
    log(f"    while the RWA leg is net-of-fee would manufacture spread; it is kept separate.")
    bug["apyreward_variant"] = dict(mean_reward_pp=add,
                                    sharpe=float(sh_rw) if np.isfinite(sh_rw) else None, total=tot_rw)

    # (d) settlement drag
    log(f"\n(d) SETTLEMENT DRAG: on a switch day the capital is charged the transaction fee AND")
    log(f"    forfeits {COST_SCENARIOS[HEADLINE_SCENARIO]['settle_days']:.0f} day(s) of the")
    log(f"    destination leg's accrual, so a switch month never earns BOTH legs.  The scenarios")
    log(f"    charge 0 / 1 / 2 days.  On-chain evidence for the redemption side: the TBILL vault")
    log(f"    exposes processWithdrawalQueue() and timeBuffer() = 28800s (8h).")
    ndrag = int((hp2["cost"] > 0).sum())
    log(f"    days with a nonzero cost charged in the headline run: {ndrag}")
    bug["settlement_drag_days_charged"] = ndrag

    # (e) survivorship / dead venues
    log(f"\n(e) SURVIVORSHIP / DEAD VENUES: the Flux Finance OUSG pool (a5453ca0-..., 1288d of")
    log(f"    history, APY now 0) was queried on DeFiLlama and returns an EMPTY series -- it is a")
    log(f"    defunct market and is NOT in the benchmark.  In addition every pool-day below a")
    log(f"    ${POOL_TVL_FLOOR_USD:,.0f} TVL floor is dropped from the TVL weighting, which is what")
    log(f"    removes SparkLend-USDT's near-zero-TVL tail rather than letting a vestigial venue")
    log(f"    move the benchmark.")
    drop = {}
    for name, fn in DEFI_POOLS.items():
        d = json.loads((DATA_DEFI / fn).read_text())["data"]
        df = pd.DataFrame(d)
        drop[name] = int((df["tvlUsd"] < POOL_TVL_FLOOR_USD).sum())
    log(f"    pool-days dropped by the TVL floor: {drop}")
    bug["tvl_floor_dropped_days"] = drop

    # (e2) RWA-INSTRUMENT survivorship -- a caveat that runs the OTHER way
    log(f"\n(e2) RWA-INSTRUMENT SURVIVORSHIP (a caveat AGAINST the null, stated anyway):")
    log(f"     Both on-chain-reconstructed instruments (OpenEden TBILL, Ondo USDY) are products")
    log(f"     that still exist in 2026. A tokenized-Treasury product that failed, gated, or wound")
    log(f"     down mid-sample would not be in this test. That biases the RWA leg's realised yield")
    log(f"     UPWARD, which makes the RWA leg look BETTER than the investable universe really was")
    log(f"     -- so it biases toward the strategy, not against it. The null therefore survives")
    log(f"     this bias rather than being caused by it. (Flux Finance's OUSG pool is a concrete")
    log(f"     example of the failure mode, and it is excluded in (e) above.)")
    bug["rwa_survivorship_bias_direction"] = "favours the strategy; null survives it"

    # (f) cost sign
    log(f"\n(f) COST SIGN: total cost charged in the headline run is "
        f"{hp2['cost'].sum()*100:+.4f}% of capital and it is SUBTRACTED (r_rot = r_leg - cost).")
    log(f"    Sanity: rotation raw total {H['raw_daily']['total']*100:+.3f}% must be <= the")
    log(f"    cost-free version.  Cost-free rerun:")
    scen0 = dict(scen); scen0["rwa_fee_bp_each_way"] = 0.0; scen0["settle_days"] = 0.0
    scen0["tip_gwei"] = 0.0; scen0["defi_slip_bp"] = 0.0
    bt0 = rotation_backtest(p, scen0, gas, {k: 0.0 for k in u})
    tot0 = float(np.prod(1 + bt0["panel"]["r_rot"]) - 1)
    log(f"      cost-free rotation total = {tot0*100:+.3f}%  vs  with-cost "
        f"{H['raw_daily']['total']*100:+.3f}%   -> cost sign "
        f"{'CORRECT (costs reduce return)' if tot0 >= H['raw_daily']['total'] - 1e-12 else 'WRONG'}")
    bug["cost_sign_ok"] = bool(tot0 >= H["raw_daily"]["total"] - 1e-12)

    # (g) cherry-picked window / threshold sensitivity
    log(f"\n(g) CHERRY-PICKED WINDOW / PARAMETER: the threshold (+1.00pp) and the monthly cadence")
    log(f"    come from the source's own rule and were NOT tuned.  Sensitivity, for disclosure:")
    sens = []
    for thr in (0.0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0):
        b = rotation_backtest(p, scen, gas, u, threshold=thr)
        de, me_, bs = excess_series(b["panel"])
        sh, pf = sharpe_pf(de["excess"].values, PPY)
        tot = float(np.prod(1 + de["excess"]) - 1)
        sens.append(dict(threshold=thr, n_switches=b["n_switches"],
                         rwa_months=int(sum(b["decisions"].values())),
                         sharpe=sh if np.isfinite(sh) else None, total_pct=tot * 100,
                         _d=de["excess"].values, _m=me_["excess"].values))
        log(f"      thr={thr:>4.2f}pp  switches={b['n_switches']:<3d} rwa_months="
            f"{sum(b['decisions'].values()):<3d}  excess Sharpe={fmt(sh,3):>8s}  "
            f"total={tot*100:+8.4f}%  (best static = {bs})")
    # ADVERSARIAL: the grid contains a threshold that LOOKS better than the pre-registered one.
    # Leaving it unexamined would be dishonest in the other direction, so it is taken all the way
    # to the gate -- as a POST-HOC BEST CASE, explicitly not the headline.
    bestsens = max([s for s in sens if s["sharpe"] is not None], key=lambda s: s["total_pct"])
    log(f"\n    ADVERSARIAL FOLLOW-UP: the best threshold on this grid is "
        f"{bestsens['threshold']:.2f}pp (total {bestsens['total_pct']:+.4f}%), NOT the")
    log(f"    pre-registered 1.00pp.  Taking that POST-HOC BEST CASE all the way to the gate --")
    log(f"    it gets the benefit of having been chosen with full hindsight over 7 thresholds:")
    rb_d = summarize(bestsens["_d"], PPY, BOOT_L_DAILY, f"POST-HOC best thr={bestsens['threshold']} (daily)")
    rb_m = summarize(bestsens["_m"], 12, BOOT_L_MONTHLY, f"POST-HOC best thr={bestsens['threshold']} (monthly)")
    show(rb_d); show(rb_m)
    ph_pass = bool(rb_d["sharpe_ci"][0] > 0 and rb_d["pf_ci"][0] > 1.0
                   and rb_m["sharpe_ci"][0] > 0 and rb_m["pf_ci"][0] > 1.0)
    log(f"    Even with hindsight-picked parameters and NO multiple-testing penalty, gate 4 = "
        f"{'PASS' if ph_pass else 'FAIL'}.")
    log(f"    -> the null does not depend on the threshold choice.")
    bug["threshold_sensitivity"] = [{k_: v_ for k_, v_ in s.items() if not k_.startswith('_')}
                                    for s in sens]
    bug["posthoc_best_threshold"] = dict(threshold=bestsens["threshold"],
                                         daily_sharpe_ci=rb_d["sharpe_ci"], daily_pf_ci=rb_d["pf_ci"],
                                         monthly_sharpe_ci=rb_m["sharpe_ci"], monthly_pf_ci=rb_m["pf_ci"],
                                         gate4_pass=ph_pass)
    results["bug_checks"] = bug

    # --------------------------------------------- second ON-CHAIN instrument: USDY
    hdr("8b. SECOND ON-CHAIN INSTRUMENT: USDY (Ondo RWADynamicOracle getPrice(), archive state)")
    usdy = load_usdy_nav()
    if usdy is None:
        log("  usdy_onchain_nav_daily.csv not present -- run fetch_rwa_onchain_nav.py --only usdy")
    else:
        log(f"  USDY on-chain NAV: {len(usdy)} daily obs {usdy.index.min().date()} -> "
            f"{usdy.index.max().date()}, NAV {usdy['nav'].iloc[0]:.6f} -> {usdy['nav'].iloc[-1]:.6f} "
            f"(+{(usdy['nav'].iloc[-1]/usdy['nav'].iloc[0]-1)*100:.2f}%)")
        log("  Eligibility: USDY is the most retail-reachable of the tested instruments "
            "(no qualified-purchaser gate); $250k clears it comfortably.")
        cu = load_coins_nav().get("USDY")
        if cu is not None:
            jj = pd.concat([usdy["nav"].rename("onchain"), cu.rename("llama")], axis=1).dropna()
            if len(jj) > 10:
                rel = ((jj["llama"] - jj["onchain"]) / jj["onchain"]).abs()
                log(f"  cross-check vs DeFiLlama coins ({len(jj)} days): median |rel err| "
                    f"{rel.median()*100:.4f}%, max {rel.max()*100:.4f}%")
        pu = build_panel(defi, usdy, use_reward=False)
        btu = rotation_backtest(pu, scen, gas, u)
        du, mu, bsu = excess_series(btu["panel"])
        log(f"  span {pu.index.min().date()} -> {pu.index.max().date()}, "
            f"{len(btu['decisions'])} decision months, "
            f"{sum(btu['decisions'].values())} RWA-months, {btu['n_switches']} switches, "
            f"best static = {bsu}")
        ru_d = summarize(du["excess"].values, PPY, BOOT_L_DAILY, "USDY EXCESS on-chain (daily)")
        ru_m = summarize(mu["excess"].values, 12, BOOT_L_MONTHLY, "USDY EXCESS on-chain (monthly)")
        show(ru_d); show(ru_m)
        u_g4 = bool(ru_d["sharpe_ci"][0] > 0 and ru_d["pf_ci"][0] > 1.0
                    and ru_m["sharpe_ci"][0] > 0 and ru_m["pf_ci"][0] > 1.0)
        log(f"  gate 4 on the USDY on-chain arm: {'PASS' if u_g4 else 'FAIL'}")
        results["usdy_onchain"] = dict(n_days=len(pu), n_switches=btu["n_switches"],
                                       n_months=len(btu["decisions"]),
                                       rwa_months=int(sum(btu["decisions"].values())),
                                       best_static=bsu, gate4=u_g4,
                                       daily=dict(sharpe=ru_d["sharpe"], sharpe_ci=ru_d["sharpe_ci"],
                                                  pf=ru_d["pf"] if np.isfinite(ru_d["pf"]) else None,
                                                  pf_ci=ru_d["pf_ci"], total_pct=ru_d["total"] * 100),
                                       monthly=dict(sharpe=ru_m["sharpe"], sharpe_ci=ru_m["sharpe_ci"],
                                                    pf=ru_m["pf"] if np.isfinite(ru_m["pf"]) else None,
                                                    pf_ci=ru_m["pf_ci"], total_pct=ru_m["total"] * 100))

    # ------------------------------------------------------------------ variants
    hdr("9. RWA-INSTRUMENT VARIANTS (aggregator-sourced NAV, clearly labelled)")
    coins = load_coins_nav()
    var_rows = []
    if coins:
        # cross-validate the aggregator against the on-chain truth first
        if "TBILL" in coins:
            j = pd.concat([nav["nav"].rename("onchain"), coins["TBILL"].rename("llama")], axis=1).dropna()
            if len(j) > 10:
                rel = ((j["llama"] - j["onchain"]) / j["onchain"]).abs()
                log(f"CROSS-VALIDATION of the aggregator against the on-chain truth, TBILL, "
                    f"{len(j)} overlapping days:")
                log(f"  median |rel err| = {rel.median()*100:.4f}%, p95 = {rel.quantile(0.95)*100:.4f}%, "
                    f"max = {rel.max()*100:.4f}%")
                results["coins_vs_onchain_tbill"] = dict(n=len(j), median_rel=float(rel.median()),
                                                         p95_rel=float(rel.quantile(0.95)),
                                                         max_rel=float(rel.max()))
        for tok in ("USDY", "OUSG", "USYC", "USTB", "TBILL"):
            if tok not in coins:
                continue
            s = coins[tok].sort_index()
            nv = pd.DataFrame({"nav": s, "tvl_usd": np.nan}, index=s.index)
            try:
                pv = build_panel(defi, nv, use_reward=False)
                if len(pv) < 400:
                    log(f"  {tok}: only {len(pv)} overlapping days -- too short, skipped")
                    continue
                b = rotation_backtest(pv, scen, gas, u)
                de, me_, bs = excess_series(b["panel"])
                r = summarize(de["excess"].values, PPY, BOOT_L_DAILY, f"{tok} EXCESS (daily)")
                show(r)
                log(f"      span {pv.index.min().date()}..{pv.index.max().date()}  "
                    f"switches={b['n_switches']}  rwa_months={sum(b['decisions'].values())}/"
                    f"{len(b['decisions'])}  best static={bs}")
                var_rows.append(dict(token=tok, n_days=len(pv), n_switches=b["n_switches"],
                                     sharpe=r["sharpe"], sharpe_ci=r["sharpe_ci"],
                                     pf=r["pf"] if np.isfinite(r["pf"]) else None,
                                     pf_ci=r["pf_ci"], total_pct=r["total"] * 100, best_static=bs))
            except SystemExit as e:
                log(f"  {tok}: {e}")
    results["variants"] = var_rows

    # ------------------------------------------------------------------ verdict
    hdr("10. VERDICT")
    art = results.get("placebo", {})
    any_positive_edge = any(v.get("headline_edge_positive") for v in art.values())
    if not any_positive_edge:
        artifact_bad = None      # undefined: there is no positive edge to be an artifact OF
        art_txt = ("n/a -- headline excess is negative, so no positive edge exists for the "
                   "placebo to be an artifact of")
    else:
        artifact_bad = any((v.get("survive_frac") or 0.0) < 0.85 for v in art.values())
        art_txt = str(artifact_bad)
    log(f"clears_bar (gate 4, both frequencies)      : {clears_bar}")
    log(f"brutal_margin_passed (gate 7)              : {brutal_margin}")
    log(f"fluke_check_passed (gate 5)                : {fluke.get('passed')}")
    log(f"is_capital_deployable_position (gate 9)    : True")
    log(f"capacity_250k_cleared (gate 10)            : "
        f"{clears_bar and brutal_margin} (headline scenario IS the $250k tier)")
    log(f"placebo indicates mostly-artifact (gate 8) : {art_txt}")
    clears_brutal = bool(clears_bar and brutal_margin and (artifact_bad is False)
                         and fluke.get("passed", False))
    log(f"clears_brutal_bar                          : {clears_brutal}")
    results["verdict"] = dict(clears_bar=clears_bar, brutal_margin_passed=brutal_margin,
                              fluke_passed=bool(fluke.get("passed", False)),
                              is_capital_deployable_position=True,
                              capacity_250k_cleared=bool(clears_bar and brutal_margin),
                              placebo_mostly_artifact=artifact_bad,
                              clears_brutal_bar=clears_brutal)
    log("\nNAV-DISCOUNT ARM: deliberately EXCLUDED (see the candidate scope decision).  Capturing")
    log("a discount/premium to NAV needs secondary-market tick prices AND executable depth in RWA")
    log("token DEX pools that do not exist at usable size; testing it would require fabricating a")
    log("liquidity assumption, which fails the real-cost rule.  Reported as untestable for lack of")
    log("real depth data, not as a negative result.")

    LOG_PATH.write_text("\n".join(_LOG_LINES), encoding="utf-8")

    def _san(o):
        if isinstance(o, dict):
            return {k: _san(v) for k, v in o.items() if not str(k).startswith("_")}
        if isinstance(o, (list, tuple)):
            return [_san(v) for v in o]
        if isinstance(o, (np.floating, float)):
            f = float(o)
            return None if not np.isfinite(f) else f
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return o
    RES_PATH.write_text(json.dumps(_san(results), indent=2), encoding="utf-8")
    log(f"\nlog  -> {LOG_PATH}")
    log(f"json -> {RES_PATH}")


if __name__ == "__main__":
    main()
