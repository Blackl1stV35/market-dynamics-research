#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Paper candidate: Cross-Protocol Stablecoin Lending-Rate Rotation (Aave v3 vs Compound v3, USDC,
Ethereum mainnet).

Source papers
-------------
* Gudgeon, Werner, Perez & Knottenbelt (2020), "DeFi Protocols for Loanable Funds",
  arXiv:2006.13922 -- same-asset supply rates across Compound / Aave / dYdX are cointegrated but
  error-correct with a lag (adjustment speeds 0.115-0.607/day, Compound the rate leader).
* Castro-Iragorri, Ramirez & Velez (2021), arXiv:2107.14678 -- protocols' own stablecoin
  borrow-supply margin averages only 6-29bp.  NOT charged as a cost here (see TRAP 1 below).

Extracted rule (pre-registered, nothing tuned on the data)
----------------------------------------------------------
  s_t      = apyBase_compound(t) - apyBase_aave(t)         [annualised percentage points]
  s_hat_t  = trailing K_MEAN-day mean of s, using snapshots <= t only
  Capital C sits entirely in ONE venue.  If it sits in venue X and s_hat_t favours venue Y by
  more than tau_t, rotate at the start of period t+1, else hold.
  tau_t    = (rotation gas USD estimated with day-t information / C) * (365 / H_MIN_DAYS) * 100
             -- derived from real costs, not chosen: rotate only if the expected excess over the
             minimum holding horizon exceeds the gas it takes to move.

Timing model (TRAP 3)
---------------------
DeFiLlama snapshots land irregularly intra-day (median 23:02 UTC, a few earlier).  We align on
UTC DATE.  "Period d" is the 24h beginning at date d's snapshot; its accrual is proxied by the
apyBase published in date d's snapshot.  The position held during period d is decided from
snapshots <= d-1 (one full day of lag).  Day-t's snapshot NEVER funds day-t's accrual.
Execution (both txs of a rotation) is priced at the 23:00 UTC block base fee of date d and the
23:00 UTC ETH price of date d.

Graded series (the crux)
------------------------
Absolute stablecoin yield is almost always positive, so PF on it is meaningless.  The graded
series is the EXCESS:  C * (APY_held(d) - APY_other(d)) / 365 / 100  minus gas on rotation days.
Absolute return vs always-Aave / always-Compound / 50-50 is reported alongside.

Cost model (HFM_COST_SCENARIOS pattern: optimistic / typical / pessimistic, all disclosed)
-----------------------------------------------------------------------------------------
* Gas UNITS: measured from REAL mainnet receipts of REAL direct calls to the two contracts
  (Aave Pool.withdraw / Pool.supply, Comet.withdraw / Comet.supply, USDC-asset only), sampled at
  four epochs across the data span via the free, keyless publicnode RPC.  No documentation
  number is used -- the measured p25 / p50 / p75 feed the three scenarios.
* Gas PRICE: real baseFeePerGas from eth_getBlockByNumber at ~23:00 UTC every day of the span
  (median of 3 blocks ~5 min apart), plus a scenario-specific priority tip.
* ETH price: real Binance ETHUSDT (1h on disk to 2026-07-31, daily klines for the gap after).
* Protocol fees: Aave v3 and Compound v3 charge NO deposit/withdraw fee.  The protocols' take
  (reserve factor) is already netted inside the supply-side apyBase -- charging Castro-Iragorri's
  6-29bp margin again would be a double count / cost-sign error (TRAP 1).  Not charged.
* Capacity self-impact (TRAP 4): pessimistic arm haircuts each venue's rate by
  (L / (L + C))^GAMMA with L = DeFiLlama tvlUsd (= AVAILABLE liquidity = supply - borrow for both
  adapters, verified in the adapter source), which is SMALLER than total supply, so the haircut is
  conservative.

Rigor gate (identical to the FX project's)
------------------------------------------
1. Strictly causal (asserted by a synthetic-injection test and a peek/lag comparison).
2. Full span, real costs, no cost-free headline.
3. OOS by calendar year (2023 partial from Feb, 2024, 2025, 2026 partial to Sep).
4. 95% moving-block bootstrap CI on annualised Sharpe AND profit factor; CONFIRMED-eligible only
   if PF CI low > 1.0 and Sharpe CI low > 0.
5. Fluke check: best calendar year dropped, gate 4 must still hold.
6. Explicit bug-class checks -- see the BUG-CHECK section at the bottom of the run log.

Reused vs built fresh
---------------------
* block_bootstrap / sharpe_pf / by-year / fluke scaffolding: PATTERN copied (with attribution)
  from applications/crypto_prop_trading/paper_candidate_funding_rate_momentum_xsec.py.  Copied,
  not imported -- those modules execute exchange-specific top-level setup on import.
* problem7_statarb_perpbasis/cost_model.py is Binance-fee machinery and does NOT apply; the gas
  cost model here is built fresh.
* Nothing is reused from problem7_statarb_realpair's AAVE/COMP token-PRICE pair -- that is a
  different question (token prices, not lending rates).

Usage:  python paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py [--refresh-rates]
        [--refresh-gas] [--refresh-units]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# --------------------------------------------------------------------------- paths
ROOT = Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "defi_lending"
OUT = ROOT / "applications" / "crypto_prop_trading" / "results_defi_stablecoin_rotation"
DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT / "defi_stablecoin_rotation_log.txt"
RES_PATH = OUT / "defi_stablecoin_rotation_results.json"

AAVE_POOL_ID = "aa70268e-4b52-42bf-a116-608b370f9501"
COMP_POOL_ID = "7da72d09-56ca-4ec5-a45f-59114353e487"
AAVE_JSON = DATA / "defillama_aave_v3_usdc_eth_aa70268e.json"
COMP_JSON = DATA / "defillama_compound_v3_usdc_eth_7da72d09.json"
ETH_1H = ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_spot_1h.csv"
ETH_GAP = DATA / "ETHUSDT_spot_1d_gap_2026-07-25_to_2026-09-07.csv"
BASEFEE_CSV = DATA / "eth_basefee_daily_2300utc.csv"
UNITS_CSV = DATA / "gas_units_measured_receipts.csv"

RPC = "https://ethereum-rpc.publicnode.com"
AAVE_POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2".lower()   # Aave v3 Ethereum Pool proxy
COMET_USDC = "0xc3d688B66703497DAA19211EEdff47f25384cdc3".lower()  # Compound v3 cUSDCv3 (Comet)
USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48".lower()
SEL = {  # keccak256(signature)[:4], computed with pycryptodome in the probe step
    "aave_supply": "0x617ba037",     # supply(address,uint256,address,uint16)
    "aave_withdraw": "0x69328dec",   # withdraw(address,uint256,address)
    "comet_supply": "0xf2b9fdb8",    # supply(address,uint256)
    "comet_withdraw": "0xf3fef3a3",  # withdraw(address,uint256)
    "usdc_approve": "0x095ea7b3",    # approve(address,uint256)
}

# --------------------------------------------------------------------------- PRE-REGISTRATION
K_MEAN = 7            # trailing-mean window for s_hat (pre-registered by the candidate spec)
H_MIN_DAYS = 30       # minimum assumed holding horizon feeding tau (pre-registered here, before
                      # any result was seen; sensitivity grid reported but NOT used for headline)
FFILL_LIMIT = 3       # forward-fill limit for the 3 missing Compound snapshot days
PPY = 365.0
BOOT_B = 5000
BOOT_L = 30           # daily obs, moving-block length (primary; same convention as the sibling
                      # daily-series candidates mvrv / onchain_netflow / whale_vol_spike)
BOOT_L_SENS = (10, 60)
BOOT_CHUNK = 500
SEED = 20260907
GAS_SAMPLE_HOUR_UTC = 23          # DeFiLlama snapshots land ~23:01 UTC (median) -> execute then
GAS_SAMPLE_OFFSETS = (0, 25)      # blocks: ~0 and ~5 min after 23:00 UTC; median (=mean) used
UNITS_EPOCH_DATES = ("2023-06-15", "2024-06-15", "2025-06-15", "2026-09-06")
# (start date, blocks scanned from 12:00 UTC of that date).  Direct calls to Comet are rare (most
# traffic routes via the Bulker), and Aave's gas fell ~30% across v3.1-v3.3, so each year gets its
# own sample where attainable; widths were raised after a first 400-block pass found too few.
UNITS_SCAN_RANGES = (("2023-06-15", 1200), ("2024-06-15", 1200), ("2025-06-15", 800),
                     ("2026-09-06", 400), ("2026-09-05", 800), ("2026-09-04", 800))
UNITS_RANGES_JSON = DATA / "gas_units_scanned_ranges.json"
UNITS_MAX_RECEIPTS_PER_KEY = 100
UNITS_MIN_PER_YEAR = 5        # per-year gas units used when a key has >= this many samples in that
                              # year's epoch; otherwise the pooled distribution is used
WARMUP_DAYS = K_MEAN + 1

COST_SCENARIOS = {
    # units_q: quantile of the measured gasUsed distribution used per call
    # basefee: "day" = that day's sampled median base fee; "p90_30d" = trailing-30d 90th pct
    # tip_gwei: priority fee added on top of base fee
    # gamma: utilization self-impact exponent (0 = none)
    "optimistic":  dict(units_q=0.25, basefee="day",     tip_gwei=0.0, capital=1_000_000.0, gamma=0.0),
    "typical":     dict(units_q=0.50, basefee="day",     tip_gwei=1.0, capital=250_000.0,   gamma=0.0),
    "pessimistic": dict(units_q=0.75, basefee="p90_30d", tip_gwei=2.0, capital=50_000.0,    gamma=2.0),
}
HEADLINE_SCENARIO = "typical"

_log_lines: list[str] = []


def log(msg: str = ""):
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# --------------------------------------------------------------------------- RPC helpers
_sess = requests.Session()
_throttle_lock = __import__("threading").Lock()
_last_call = [0.0]
RPC_MAX_RPS = 9.0          # publicnode rate-limited us at ~30 req/s; stay well under
RPC_THREADS = 4


def _throttle():
    with _throttle_lock:
        now = time.time()
        wait = _last_call[0] + 1.0 / RPC_MAX_RPS - now
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.time()


def rpc(method: str, params: list, retries: int = 10):
    last = None
    for i in range(retries):
        _throttle()
        try:
            r = _sess.post(RPC, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
                           timeout=60)
            j = r.json()
            if "result" in j and j["result"] is not None:
                return j["result"]
            last = j.get("error", j)
            if isinstance(last, dict) and last.get("code") == -32005:  # rate limit: back off hard
                time.sleep(5.0 * (i + 1))
                continue
        except Exception as e:  # noqa: BLE001
            last = repr(e)
        time.sleep(1.0 * (i + 1))
    raise RuntimeError(f"rpc {method} {params[:1]} failed: {last}")


def header(bn: int) -> tuple[int, int, float]:
    r = rpc("eth_getBlockByNumber", [hex(bn), False])
    return bn, int(r["timestamp"], 16), int(r["baseFeePerGas"], 16) / 1e9


_HEAD = [None]   # (latest block number, its timestamp) -- set once per run; searches are clamped to it


def block_at(ts_target: int, anchor: tuple[int, int], max_iter: int = 6) -> tuple[int, int, float]:
    """Find the first block with timestamp >= ts_target (within one slot) by iterative
    correction from an anchor (block, ts).  Post-merge slots are 12 s; misses are corrected.
    Targets at/after the chain head (e.g. 23:00 UTC of the run day) resolve to the head block."""
    b0, t0 = anchor
    head_b, head_t = _HEAD[0] if _HEAD[0] else (None, None)
    if head_t is not None and ts_target >= head_t - 12:
        return header(head_b)
    b = b0 + int((ts_target - t0) / 12.05)
    b = max(b, 1)
    if head_b is not None:
        b = min(b, head_b)
    bn, ts, fee = header(b)
    for _ in range(max_iter):
        diff = ts_target - ts
        if -60 <= diff < 120:   # within 2 minutes of the target is plenty for a base-fee sample
            break
        step = int(round(diff / 12.0))
        if step == 0:
            step = 1 if diff > 0 else -1
        b = max(bn + step, 1)
        if head_b is not None:
            b = min(b, head_b)
        if b == bn:
            break
        bn, ts, fee = header(b)
    return bn, ts, fee


def set_head():
    latest = int(rpc("eth_blockNumber", []), 16)
    h = header(latest)
    _HEAD[0] = (h[0], h[1])
    return (h[0], h[1])


# --------------------------------------------------------------------------- data: rates
def fetch_pool(pool_id: str, path: Path, refresh: bool) -> pd.DataFrame:
    if refresh or not path.exists():
        r = requests.get(f"https://yields.llama.fi/chart/{pool_id}", timeout=90)
        r.raise_for_status()
        j = r.json()
        assert j.get("status") == "success", j.get("status")
        path.write_text(json.dumps(j))
    j = json.loads(path.read_text())
    df = pd.DataFrame(j["data"])
    df["ts"] = pd.to_datetime(df["timestamp"], utc=True)
    df["date"] = df["ts"].dt.normalize()
    assert not df["date"].duplicated().any(), "duplicate snapshot dates"
    return df.set_index("date").sort_index()


def build_panel(refresh: bool) -> tuple[pd.DataFrame, dict]:
    a = fetch_pool(AAVE_POOL_ID, AAVE_JSON, refresh)
    c = fetch_pool(COMP_POOL_ID, COMP_JSON, refresh)
    # TRAP 2: use apyBase, never apy.  Record how often they differ so the trap is visible.
    trap2 = dict(
        aave_days_apy_ne_apyBase=int(((a["apy"] - a["apyBase"]).abs() > 1e-9).sum()),
        comp_days_apy_ne_apyBase=int(((c["apy"] - c["apyBase"]).abs() > 1e-9).sum()),
        comp_apyReward_mean_pp=float(c["apyReward"].fillna(0).mean()),
        comp_apyReward_max_pp=float(c["apyReward"].fillna(0).max()),
        aave_apyReward_nonzero=int((a["apyReward"].fillna(0) != 0).sum()),
    )
    start = max(a.index.min(), c.index.min())
    end = min(a.index.max(), c.index.max())
    dates = pd.date_range(start, end, freq="D", tz="UTC")
    A = a.reindex(dates)
    Cc = c.reindex(dates)
    miss_a = A["apyBase"].isna()
    miss_c = Cc["apyBase"].isna()
    A = A.ffill(limit=FFILL_LIMIT)
    Cc = Cc.ffill(limit=FFILL_LIMIT)
    p = pd.DataFrame({
        "r_a": A["apyBase"].astype(float), "r_c": Cc["apyBase"].astype(float),
        "apy_a": A["apy"].astype(float), "apy_c": Cc["apy"].astype(float),
        "L_a": A["tvlUsd"].astype(float), "L_c": Cc["tvlUsd"].astype(float),
        "filled_a": miss_a.values, "filled_c": miss_c.values,
        "snap_hour_a": (A["ts"].dt.hour + A["ts"].dt.minute / 60.0),
        "snap_hour_c": (Cc["ts"].dt.hour + Cc["ts"].dt.minute / 60.0),
    }, index=dates)
    assert p["r_a"].notna().all() and p["r_c"].notna().all(), "unfilled gap > FFILL_LIMIT"
    p["s"] = p["r_c"] - p["r_a"]
    meta = dict(aave_raw_rows=int(len(a)), comp_raw_rows=int(len(c)),
                aave_first=str(a.index.min().date()), comp_first=str(c.index.min().date()),
                overlap_start=str(start.date()), overlap_end=str(end.date()),
                calendar_days=int(len(dates)),
                comp_days_ffilled=int(miss_c.sum()), aave_days_ffilled=int(miss_a.sum()),
                snapshot_hour_median_utc=float(np.nanmedian(p["snap_hour_a"])),
                trap2=trap2)
    return p, meta


# --------------------------------------------------------------------------- data: ETH price
def eth_price_2300utc(dates: pd.DatetimeIndex) -> pd.Series:
    h = pd.read_csv(ETH_1H, usecols=["open_time_ms", "open", "close"])
    h["t"] = pd.to_datetime(h["open_time_ms"], unit="ms", utc=True)
    h = h.set_index("t")
    # price at 23:00 UTC = open of the 23:00 1h bar
    bar = h[h.index.hour == GAS_SAMPLE_HOUR_UTC]["open"].astype(float)
    bar.index = bar.index.normalize()
    px = bar.reindex(dates)
    if px.isna().any():
        g = pd.read_csv(ETH_GAP)
        g["t"] = pd.to_datetime(g["open_time_ms"], unit="ms", utc=True).dt.normalize()
        gap = g.set_index("t")["close"].astype(float)  # daily close = 00:00 UTC next day
        px = px.fillna(gap.reindex(dates))
    px = px.ffill(limit=2)
    assert px.notna().all(), f"ETH price missing on {px[px.isna()].index[:5]}"
    return px


# --------------------------------------------------------------------------- data: base fee
def sample_basefees(dates: pd.DatetimeIndex, refresh: bool) -> pd.DataFrame:
    """Resumable: rows already in the cache CSV are kept; only missing dates are sampled."""
    have = None
    if BASEFEE_CSV.exists() and not refresh:
        have = pd.read_csv(BASEFEE_CSV)
        have["date"] = pd.to_datetime(have["date"], utc=True)
        have = have.drop_duplicates("date").set_index("date").sort_index()
        missing = [d for d in dates if d not in have.index]
        if not missing:
            return have.reindex(dates)
        log(f"  base-fee cache has {len(have)} days; sampling {len(missing)} missing days")
    else:
        missing = list(dates)
        log(f"  sampling baseFeePerGas at {GAS_SAMPLE_HOUR_UTC}:00 UTC for {len(missing)} days via publicnode "
            f"({RPC_THREADS} threads, <= {RPC_MAX_RPS:.0f} req/s) ...")
    anchor = set_head()
    targets = {d: int(d.timestamp()) + GAS_SAMPLE_HOUR_UTC * 3600 for d in missing}
    # coarse anchors every ~60 days so per-day searches converge in 1-2 hops
    coarse_days = missing[::60]
    coarse = {}
    with ThreadPoolExecutor(RPC_THREADS) as ex:
        for d, res in zip(coarse_days, ex.map(lambda d: block_at(targets[d], anchor), coarse_days)):
            coarse[d] = (res[0], res[1])
    coarse_keys = list(coarse)

    def one_day(d):
        # nearest coarse anchor at or before d
        anc_key = max((k for k in coarse_keys if k <= d), default=coarse_keys[0])
        b0, ts0, fee0 = block_at(targets[d], coarse[anc_key])
        fees = [fee0]
        for off in GAS_SAMPLE_OFFSETS[1:]:
            bb = b0 + off
            if _HEAD[0] and bb > _HEAD[0][0]:
                bb = max(b0 - off, 1)   # at the chain head: sample backwards instead
            _, _, f = header(bb)
            fees.append(f)
        row = dict(date=d, block=b0, block_ts=ts0, lag_s=ts0 - targets[d],
                   basefee_gwei=float(np.median(fees)))
        for i_, f in enumerate(fees):
            row[f"fee{i_}"] = f
        return row

    rows = []
    t0 = time.time()
    CH = 100
    with ThreadPoolExecutor(RPC_THREADS) as ex:
        for c0 in range(0, len(missing), CH):
            chunk = missing[c0:c0 + CH]
            rows.extend(ex.map(one_day, chunk))
            part = pd.DataFrame(rows).set_index("date")
            allbf = pd.concat([have, part]) if have is not None else part
            allbf = allbf[~allbf.index.duplicated(keep="last")].sort_index()
            allbf.to_csv(BASEFEE_CSV)   # incremental persistence -> resumable
            log(f"    {min(c0 + CH, len(missing))}/{len(missing)} days  {time.time() - t0:.0f}s")
    log(f"  base-fee sampling done in {time.time() - t0:.0f}s; cached {BASEFEE_CSV}")
    return allbf.reindex(dates)


# --------------------------------------------------------------------------- data: gas units
def measure_gas_units(refresh: bool) -> pd.DataFrame:
    """Resumable per block range: ranges recorded in the sidecar JSON are not re-scanned."""
    have = None
    scanned: list[list[int]] = []
    if UNITS_CSV.exists() and not refresh:
        have = pd.read_csv(UNITS_CSV)
        if UNITS_RANGES_JSON.exists():
            scanned = json.loads(UNITS_RANGES_JSON.read_text())
        elif len(have):
            # legacy first pass (400 blocks from 12:00 UTC of each epoch date): reconstruct
            for ed in UNITS_EPOCH_DATES:
                sub = have[have["epoch"] == ed]
                if len(sub):
                    scanned.append([int(sub["block"].min()), int(sub["block"].min()) + 400])
    anchor = None
    want = {  # (to, selector) -> key
        (AAVE_POOL, SEL["aave_supply"]): "aave_supply",
        (AAVE_POOL, SEL["aave_withdraw"]): "aave_withdraw",
        (COMET_USDC, SEL["comet_supply"]): "comet_supply",
        (COMET_USDC, SEL["comet_withdraw"]): "comet_withdraw",
        (USDC, SEL["usdc_approve"]): "usdc_approve",
    }
    rows = [] if have is None else have.to_dict("records")
    for ed, width in UNITS_SCAN_RANGES:
        if anchor is None:
            anchor = set_head()
            log("  measuring REAL gasUsed from real direct-call receipts via publicnode ...")
        ts = int(pd.Timestamp(ed, tz="UTC").timestamp()) + 12 * 3600
        b0, _, _ = block_at(ts, anchor)
        blocks = [b for b in range(b0, b0 + width) if not any(lo <= b < hi for lo, hi in scanned)]
        if not blocks:
            continue
        t0 = time.time()

        def full(bn):
            return rpc("eth_getBlockByNumber", [hex(bn), True])["transactions"]

        cands = []
        with ThreadPoolExecutor(RPC_THREADS) as ex:
            for txs in ex.map(full, blocks):
                for t in txs:
                    to = (t.get("to") or "").lower()
                    inp = t.get("input") or ""
                    key = want.get((to, inp[:10].lower()))
                    if key is None:
                        continue
                    asset = None
                    if key.startswith(("aave", "comet")) and len(inp) >= 74:
                        asset = "0x" + inp[34:74].lower()
                    elif key == "usdc_approve" and len(inp) >= 74:
                        asset = "0x" + inp[34:74].lower()  # spender
                    cands.append(dict(epoch=ed, block=int(t["blockNumber"], 16), tx=t["hash"],
                                      key=key, asset=asset))
        log(f"    range {ed}: {len(blocks)} new blocks {blocks[0]}..{blocks[-1]}, "
            f"{len(cands)} direct-call candidates in {time.time() - t0:.0f}s")
        # keep USDC-asset calls for the pool functions; cap per key
        keep = []
        per = {}
        for cnd in cands:
            if cnd["key"].startswith(("aave", "comet")) and cnd["asset"] != USDC:
                continue
            if cnd["key"] == "usdc_approve" and cnd["asset"] not in (AAVE_POOL, COMET_USDC):
                # keep a generic approve sample too, tagged, but prefer the two spenders
                cnd = dict(cnd, key="usdc_approve_other")
            per[cnd["key"]] = per.get(cnd["key"], 0) + 1
            if per[cnd["key"]] <= UNITS_MAX_RECEIPTS_PER_KEY:
                keep.append(cnd)

        def rcpt(cnd):
            r = rpc("eth_getTransactionReceipt", [cnd["tx"]])
            return dict(cnd, gas_used=int(r["gasUsed"], 16), status=int(r["status"], 16),
                        eff_gas_price_gwei=int(r["effectiveGasPrice"], 16) / 1e9)

        t0 = time.time()
        with ThreadPoolExecutor(RPC_THREADS) as ex:
            got = list(ex.map(rcpt, keep))
        rows.extend(got)
        log(f"    range {ed}: {len(got)} receipts in {time.time() - t0:.0f}s  "
            + ", ".join(f"{k}={sum(1 for g in got if g['key'] == k)}" for k in sorted(per)))
        scanned.append([int(blocks[0]), int(blocks[-1]) + 1])
        pd.DataFrame(rows).to_csv(UNITS_CSV, index=False)   # per-range persistence -> resumable
        UNITS_RANGES_JSON.write_text(json.dumps(scanned))
    df = pd.DataFrame(rows)
    df.to_csv(UNITS_CSV, index=False)
    UNITS_RANGES_JSON.write_text(json.dumps(scanned))
    return df


def _q(g: pd.Series) -> dict:
    return dict(n=int(len(g)), p25=float(g.quantile(0.25)), p50=float(g.median()),
                p75=float(g.quantile(0.75)), mean=float(g.mean()))


def gas_unit_quantiles(units: pd.DataFrame) -> dict:
    """Pooled and per-year quantiles of measured gasUsed (successful txs only)."""
    ok = units[units["status"] == 1].copy()
    ok["year"] = ok["epoch"].str[:4].astype(int)
    out = {}
    for key in ["aave_supply", "aave_withdraw", "comet_supply", "comet_withdraw", "usdc_approve",
                "usdc_approve_other"]:
        g = ok[ok["key"] == key]
        if len(g) == 0:
            continue
        d = _q(g["gas_used"])
        d["by_year"] = {int(y): _q(g[g["year"] == y]["gas_used"]) for y in sorted(g["year"].unique())}
        out[key] = d
    if "usdc_approve" not in out and "usdc_approve_other" in out:
        out["usdc_approve"] = out["usdc_approve_other"]
    return out


# --------------------------------------------------------------------------- cost model
_QN = {0.25: "p25", 0.5: "p50", 0.75: "p75"}


def units_for(uq: dict, key: str, q: float, year: int) -> float:
    """Quantile q of the measured gasUsed for `key`: that year's own sample if it has at least
    UNITS_MIN_PER_YEAR successful receipts, else the pooled sample."""
    by = uq[key].get("by_year", {})
    if year in by and by[year]["n"] >= UNITS_MIN_PER_YEAR:
        return by[year][_QN[q]]
    return uq[key][_QN[q]]


def rotation_gas_units(uq: dict, q: float, year: int) -> dict:
    """Gas units for each rotation direction at quantile q (per-year where attainable)."""
    pick = lambda k: units_for(uq, k, q, year)  # noqa: E731
    return dict(
        a_to_c=pick("aave_withdraw") + pick("comet_supply"),   # Aave withdraw + Comet supply
        c_to_a=pick("comet_withdraw") + pick("aave_supply"),   # Comet withdraw + Aave supply
        approve=pick("usdc_approve"),                          # one-time per venue
    )


def build_costs(p: pd.DataFrame, bf: pd.DataFrame, eth: pd.Series, uq: dict, scen: str,
                gamma_override: float | None = None, gas_mult: float = 1.0) -> pd.DataFrame:
    sc = dict(COST_SCENARIOS[scen])
    if gamma_override is not None:
        sc["gamma"] = gamma_override
    yrs = p.index.year
    units = {k: pd.Series([rotation_gas_units(uq, sc["units_q"], int(y))[k] for y in yrs], index=p.index)
             for k in ("a_to_c", "c_to_a", "approve")}
    fee_day = bf["basefee_gwei"].astype(float)
    if sc["basefee"] == "day":
        fee = fee_day
    elif sc["basefee"] == "p90_30d":
        fee = fee_day.rolling(30, min_periods=5).quantile(0.90).fillna(fee_day)
    else:
        raise ValueError(sc["basefee"])
    gwei = fee + sc["tip_gwei"]
    usd_per_gas = gwei * 1e-9 * eth * gas_mult  # USD per gas unit
    c = pd.DataFrame(index=p.index)
    c["gas_a_to_c_usd"] = units["a_to_c"] * usd_per_gas
    c["gas_c_to_a_usd"] = units["c_to_a"] * usd_per_gas
    c["gas_approve_usd"] = units["approve"] * usd_per_gas
    c["basefee_used_gwei"] = fee
    c["eth"] = eth
    # tau_d in pp, from day-d information only (estimate for a rotation executed next day)
    C = sc["capital"]
    c["tau_a_to_c"] = c["gas_a_to_c_usd"] / C * (PPY / H_MIN_DAYS) * 100.0
    c["tau_c_to_a"] = c["gas_c_to_a_usd"] / C * (PPY / H_MIN_DAYS) * 100.0
    # effective rates after utilization self-impact haircut (pessimistic only, gamma > 0)
    g = sc["gamma"]
    if g > 0:
        c["r_a_eff"] = p["r_a"] * (p["L_a"] / (p["L_a"] + C)) ** g
        c["r_c_eff"] = p["r_c"] * (p["L_c"] / (p["L_c"] + C)) ** g
    else:
        c["r_a_eff"] = p["r_a"]
        c["r_c_eff"] = p["r_c"]
    return c


# --------------------------------------------------------------------------- strategy engine
def run_rotation(p: pd.DataFrame, c: pd.DataFrame, scen: str, k: int = K_MEAN,
                 decision_lag: int = 1, h_min: float = H_MIN_DAYS, gas_on: bool = True,
                 accrual: str = "snapshot", spread_override: pd.Series | None = None,
                 tau_override: float | None = None) -> dict:
    """Daily loop.  pos[d] in {0: Aave, 1: Compound} is the venue held during period d.
    Decision for period d uses s_hat at d - decision_lag (decision_lag=1 is the pre-registered
    causal rule; 0 is the PEEK comparator used only as a bug check; 2 is an extra-lag check)."""
    C = COST_SCENARIOS[scen]["capital"]
    s = (spread_override if spread_override is not None else p["s"]).astype(float)
    s_hat = s.rolling(k, min_periods=k).mean()
    n = len(p)
    r_a = c["r_a_eff"].to_numpy()
    r_c = c["r_c_eff"].to_numpy()
    if accrual == "trapezoid":  # mean of this and next snapshot as the period rate (diagnostic)
        r_a = 0.5 * (r_a + np.r_[r_a[1:], r_a[-1]])
        r_c = 0.5 * (r_c + np.r_[r_c[1:], r_c[-1]])
    sh = s_hat.to_numpy()
    scale = PPY / h_min
    tau_ac = (c["gas_a_to_c_usd"].to_numpy() / C * scale * 100.0) if tau_override is None \
        else np.full(n, tau_override)
    tau_ca = (c["gas_c_to_a_usd"].to_numpy() / C * scale * 100.0) if tau_override is None \
        else np.full(n, tau_override)
    g_ac = c["gas_a_to_c_usd"].to_numpy()
    g_ca = c["gas_c_to_a_usd"].to_numpy()
    g_ap = c["gas_approve_usd"].to_numpy()
    pos = np.full(n, -1, dtype=int)
    gas = np.zeros(n)
    rot = np.zeros(n, dtype=bool)
    approved = {0: False, 1: False}
    start = None
    cur = -1
    for d in range(n):
        j = d - decision_lag  # index of the latest snapshot the decision may use
        if j < 0 or not np.isfinite(sh[j]):
            continue
        if cur < 0:  # initial allocation: sign of s_hat, no threshold (initial deposit gas is
            cur = 1 if sh[j] > 0 else 0   # common to every benchmark and not part of the excess)
            approved[cur] = True
            start = d
            pos[d] = cur
            continue
        if cur == 0 and sh[j] > tau_ac[j]:
            cur = 1
            rot[d] = True
            gas[d] = g_ac[d] + (0.0 if approved[1] else g_ap[d])
            approved[1] = True
        elif cur == 1 and sh[j] < -tau_ca[j]:
            cur = 0
            rot[d] = True
            gas[d] = g_ca[d] + (0.0 if approved[0] else g_ap[d])
            approved[0] = True
        pos[d] = cur
    if not gas_on:
        gas[:] = 0.0
    live = pos >= 0
    r_held = np.where(pos == 1, r_c, r_a)
    r_other = np.where(pos == 1, r_a, r_c)
    excess = np.where(live, C * (r_held - r_other) / PPY / 100.0, 0.0)
    absolute = np.where(live, C * r_held / PPY / 100.0, 0.0)
    net = excess - gas
    out = dict(scenario=scen, k=k, decision_lag=decision_lag, h_min=h_min, capital=C,
               idx=p.index, live=live, pos=pos, rot=rot, gas=gas, excess=excess,
               net=net, absolute=absolute - gas, start=start,
               r_a=r_a, r_c=r_c, tau_ac=tau_ac, tau_ca=tau_ca)
    return out


def static_series(p: pd.DataFrame, c: pd.DataFrame, scen: str, live: np.ndarray) -> dict:
    C = COST_SCENARIOS[scen]["capital"]
    r_a = c["r_a_eff"].to_numpy()
    r_c = c["r_c_eff"].to_numpy()
    z = np.where(live, 1.0, 0.0)
    return dict(
        always_aave_abs=z * C * r_a / PPY / 100.0,
        always_comp_abs=z * C * r_c / PPY / 100.0,
        fifty_fifty_abs=z * C * 0.5 * (r_a + r_c) / PPY / 100.0,
        always_aave_excess=z * C * (r_a - r_c) / PPY / 100.0,
        always_comp_excess=z * C * (r_c - r_a) / PPY / 100.0,
    )


# --------------------------------------------------------------------------- statistics
# PATTERN copied from paper_candidate_funding_rate_momentum_xsec.py (sharpe_pf / block_bootstrap /
# by_year / fluke_check); adapted to a daily series (PPY=365) and to a USD P&L series.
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
        m = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = np.where(sd > 0, m / sd * np.sqrt(PPY), np.nan)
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
    out = dict(label=label, periods=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf,
               pf_ci=[pl, ph], ann_pnl_usd=ann, total_pnl_usd=float(r.sum()), block_len=L,
               gate4=gate4(sl, pl))
    if not quiet:
        log(f"  {label:52s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:6.3f} "
            f"CI[{pl:5.3f},{ph:6.3f}]  ann ${ann:+10.0f}  total ${r.sum():+10.0f}  "
            f"gate4={'PASS' if out['gate4'] else 'FAIL'}")
    return out


def by_year(idx: pd.DatetimeIndex, r: np.ndarray, extra: dict | None = None) -> dict:
    yr = idx.year.to_numpy()
    out = {}
    for y in sorted(set(yr.tolist())):
        i = yr == y
        sh, pf, ann = sharpe_pf(r[i])
        row = dict(days=int(i.sum()), sharpe=sh, pf=pf, total_pnl_usd=float(r[i].sum()),
                   ann_pnl_usd=ann)
        if extra:
            for kx, v in extra.items():
                row[kx] = float(v[i].sum()) if v.dtype != bool else int(v[i].sum())
        out[int(y)] = row
    return out


def fluke_check(idx: pd.DatetimeIndex, r: np.ndarray, L: int = BOOT_L) -> dict:
    yb = by_year(idx, r)
    yr = idx.year.to_numpy()
    best = max(yb, key=lambda y: (yb[y]["sharpe"] if np.isfinite(yb[y]["sharpe"]) else -9e9))
    keep = yr != best
    rr = r[keep]
    sh, pf, ann = sharpe_pf(rr)
    sl, shh, pl, ph = block_bootstrap(rr, L)
    return dict(best_year=int(best), days=int(keep.sum()), sharpe=sh, sharpe_ci=[sl, shh],
                pf=pf, pf_ci=[pl, ph], gate4_after_drop=gate4(sl, pl))


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-rates", action="store_true")
    ap.add_argument("--refresh-gas", action="store_true")
    ap.add_argument("--refresh-units", action="store_true")
    args = ap.parse_args()
    T0 = time.time()
    log("=" * 100)
    log("Cross-Protocol Stablecoin Lending-Rate Rotation -- Aave v3 vs Compound v3 USDC (Ethereum)")
    log(f"run started {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M:%S} UTC   argv={sys.argv[1:]}")
    log(f"PRE-REGISTERED: K_MEAN={K_MEAN}  H_MIN_DAYS={H_MIN_DAYS}  BOOT_L={BOOT_L}  BOOT_B={BOOT_B}  "
        f"SEED={SEED}  headline scenario={HEADLINE_SCENARIO}  decision lag = 1 full day")
    log("=" * 100)

    # ---------------- data
    log("\n[1] Rates (DeFiLlama apyBase, cached JSON in data/defi_lending)")
    p, meta = build_panel(args.refresh_rates)
    log(f"  Aave v3 USDC: {meta['aave_raw_rows']} snapshots from {meta['aave_first']}; "
        f"Compound v3 USDC: {meta['comp_raw_rows']} from {meta['comp_first']}")
    log(f"  overlap {meta['overlap_start']} .. {meta['overlap_end']}  = {meta['calendar_days']} calendar days; "
        f"Compound days forward-filled: {meta['comp_days_ffilled']} (limit {FFILL_LIMIT}), Aave: {meta['aave_days_ffilled']}")
    log(f"  snapshot hour median {meta['snapshot_hour_median_utc']:.2f} UTC -> align on UTC date, lag 1 day (TRAP 3)")
    t2 = meta["trap2"]
    log(f"  TRAP 2 (apy vs apyBase): Compound apy != apyBase on {t2['comp_days_apy_ne_apyBase']} days "
        f"(apyReward mean {t2['comp_apyReward_mean_pp']:.3f}pp, max {t2['comp_apyReward_max_pp']:.3f}pp); "
        f"Aave differs on {t2['aave_days_apy_ne_apyBase']} days.  Using apyBase ONLY.")
    s = p["s"]
    log(f"  spread s = comp - aave (pp): mean {s.mean():+.3f} median {s.median():+.3f} sd {s.std():.3f} "
        f"min {s.min():+.2f} max {s.max():+.2f}; days comp>aave {(s > 0).sum()} vs aave>comp {(s < 0).sum()}; "
        f"sign flips {(np.sign(s).diff().abs() > 0).sum()}")
    log("  spread ACF: " + "  ".join(f"lag{l}={s.autocorr(l):+.3f}" for l in (1, 2, 3, 5, 7, 14, 30)))

    log("\n[2] ETH price at 23:00 UTC (Binance ETHUSDT 1h on disk; daily-close for the 2026-08 gap)")
    eth = eth_price_2300utc(p.index)
    log(f"  ETH: first ${eth.iloc[0]:.0f}  last ${eth.iloc[-1]:.0f}  min ${eth.min():.0f}  max ${eth.max():.0f}")

    log("\n[3] Gas base fee (real baseFeePerGas, publicnode eth_getBlockByNumber)")
    bf = sample_basefees(p.index, args.refresh_gas)
    assert bf["basefee_gwei"].notna().all(), "base fee gaps"
    lag_ok = (bf["lag_s"].abs() <= 120).mean()
    n_far = int((bf["lag_s"].abs() > 120).sum())
    log(f"  {len(bf)} days sampled; block-time lands within 120s of 23:00 UTC on {lag_ok * 100:.1f}% of days; "
        f"{n_far} day(s) further (the run day itself: 23:00 UTC not yet mined, chain head used); "
        f"2 blocks/day ~5 min apart, median |fee0-fee1|/fee = {((bf['fee0'] - bf['fee1']).abs() / bf['basefee_gwei']).median():.3f}")
    q = bf["basefee_gwei"].quantile([0.1, 0.5, 0.9])
    log(f"  base fee gwei: p10 {q[0.1]:.2f}  p50 {q[0.5]:.2f}  p90 {q[0.9]:.2f}; by year median: "
        + ", ".join(f"{y}={v:.2f}" for y, v in bf["basefee_gwei"].groupby(bf.index.year).median().items()))

    log("\n[4] Gas units: measured from REAL receipts of REAL direct calls (USDC asset only)")
    units = measure_gas_units(args.refresh_units)
    uq = gas_unit_quantiles(units)
    for k_, v in uq.items():
        log(f"  {k_:20s} pooled n={v['n']:4d}  p25 {v['p25']:8.0f}  p50 {v['p50']:8.0f}  p75 {v['p75']:8.0f}  |  "
            "by year (n, p50): " + ", ".join(f"{y}=({d['n']}, {d['p50']:.0f}){'*' if d['n'] >= UNITS_MIN_PER_YEAR else ''}"
                                             for y, d in v["by_year"].items()))
    log(f"  (* = that year's own sample is used for that year; otherwise pooled)")
    failed = units[units["status"] != 1]
    log(f"  reverted txs excluded: {len(failed)};  scanned block ranges: {json.loads(UNITS_RANGES_JSON.read_text()) if UNITS_RANGES_JSON.exists() else 'n/a'}")
    for need in ["aave_supply", "aave_withdraw", "comet_supply", "comet_withdraw", "usdc_approve"]:
        assert need in uq and uq[need]["n"] >= 10, f"too few measured receipts for {need}"

    # ---------------- costs and runs
    log("\n[5] Cost scenarios (HFM_COST_SCENARIOS pattern)")
    costs, runs, stats = {}, {}, {}
    for scen, sc in COST_SCENARIOS.items():
        c = build_costs(p, bf, eth, uq, scen)
        costs[scen] = c
        uy = {y: rotation_gas_units(uq, sc["units_q"], y) for y in sorted(set(p.index.year))}
        log(f"  {scen:12s} C=${sc['capital']:,.0f}  basefee={sc['basefee']} +{sc['tip_gwei']}gwei  gamma={sc['gamma']}  "
            "units A->C / C->A by year: " + ", ".join(f"{y}={u['a_to_c']:.0f}/{u['c_to_a']:.0f}" for y, u in uy.items())
            + f"  (+approve {uy[max(uy)]['approve']:.0f} once/venue)")
        log(f"    rotation gas USD: median ${c['gas_a_to_c_usd'].median():.2f}  p90 ${c['gas_a_to_c_usd'].quantile(.9):.2f}  "
            f"max ${c['gas_a_to_c_usd'].max():.2f};  tau (pp): median {c['tau_a_to_c'].median():.4f}  "
            f"p90 {c['tau_a_to_c'].quantile(.9):.4f}  max {c['tau_a_to_c'].max():.4f}")
        if sc["gamma"] > 0:
            hc_a = 1 - (c["r_a_eff"] / p["r_a"]).mean()
            hc_c = 1 - (c["r_c_eff"] / p["r_c"]).mean()
            log(f"    self-impact haircut mean: Aave {hc_a * 100:.2f}%  Compound {hc_c * 100:.2f}%  "
                f"(max Compound {(1 - c['r_c_eff'] / p['r_c']).max() * 100:.1f}%)")

    log("\n[6] Strategy runs -- GRADED SERIES = excess over the venue NOT held, minus gas")
    for scen in COST_SCENARIOS:
        r = run_rotation(p, costs[scen], scen)
        runs[scen] = r
        live = r["live"]
        idx = r["idx"][live]
        net = r["net"][live]
        st = static_series(p, costs[scen], scen, live)
        n_rot = int(r["rot"].sum())
        hold = live.sum() / max(n_rot, 1)
        log(f"\n  --- {scen} (C=${r['capital']:,.0f}) : {live.sum()} live days, {n_rot} rotations, "
            f"mean hold {hold:.1f} d, days in Compound {(r['pos'][live] == 1).mean() * 100:.1f}%, "
            f"total gas ${r['gas'].sum():,.2f}, gross excess ${r['excess'][live].sum():,.2f}")
        S = dict(
            strategy_net=summarise(net, f"{scen}: rotation NET excess (graded)"),
            strategy_gross=summarise(r["excess"][live], f"{scen}: rotation GROSS excess (no gas, diag only)"),
            always_aave_excess=summarise(st["always_aave_excess"][live], f"{scen}: always-Aave excess"),
            always_comp_excess=summarise(st["always_comp_excess"][live], f"{scen}: always-Compound excess"),
            vs_always_comp=summarise(r["absolute"][live] - st["always_comp_abs"][live],
                                     f"{scen}: strategy MINUS always-Compound (abs, diag)"),
            vs_always_aave=summarise(r["absolute"][live] - st["always_aave_abs"][live],
                                     f"{scen}: strategy MINUS always-Aave (abs, diag)"),
        )
        # absolute-return comparison (informational)
        abs_strat = r["absolute"][live]
        aa, ac, ff = st["always_aave_abs"][live], st["always_comp_abs"][live], st["fifty_fifty_abs"][live]
        C = r["capital"]
        yrs = live.sum() / PPY
        log(f"  absolute return, annualised on C: strategy {abs_strat.sum() / yrs / C * 100:+.3f}%  "
            f"always-Aave {aa.sum() / yrs / C * 100:+.3f}%  always-Compound {ac.sum() / yrs / C * 100:+.3f}%  "
            f"50/50 {ff.sum() / yrs / C * 100:+.3f}%   -> strategy minus best static = "
            f"{(abs_strat.sum() - max(aa.sum(), ac.sum())) / yrs / C * 100:+.3f}% p.a. "
            f"(best-static chosen ex post: diagnostic only)")
        S["abs_ann_pct"] = dict(strategy=abs_strat.sum() / yrs / C * 100, always_aave=aa.sum() / yrs / C * 100,
                                always_comp=ac.sum() / yrs / C * 100, fifty_fifty=ff.sum() / yrs / C * 100)
        S["n_rotations"] = n_rot
        S["total_gas_usd"] = float(r["gas"].sum())
        S["days_live"] = int(live.sum())
        # OOS by calendar year
        S["by_year"] = by_year(idx, net, extra=dict(rot=r["rot"][live], gas=r["gas"][live]))
        log("  OOS by calendar year (net excess):")
        for y, row in S["by_year"].items():
            log(f"    {y}: days {row['days']:4d}  Sh {row['sharpe']:+7.3f}  PF {row['pf']:6.3f}  "
                f"total ${row['total_pnl_usd']:+9.2f}  rot {row['rot']:3d}  gas ${row['gas']:8.2f}")
        S["fluke"] = fluke_check(idx, net)
        f = S["fluke"]
        log(f"  fluke (drop best year {f['best_year']}): Sh {f['sharpe']:+.3f} CI[{f['sharpe_ci'][0]:+.3f},{f['sharpe_ci'][1]:+.3f}]  "
            f"PF {f['pf']:.3f} CI[{f['pf_ci'][0]:.3f},{f['pf_ci'][1]:.3f}]  gate4_after_drop={'PASS' if f['gate4_after_drop'] else 'FAIL'}")
        # block-length sensitivity
        S["boot_L_sens"] = {}
        for L in BOOT_L_SENS:
            sl, shh, pl, ph = block_bootstrap(net, L)
            S["boot_L_sens"][L] = dict(sharpe_ci=[sl, shh], pf_ci=[pl, ph], gate4=gate4(sl, pl))
            log(f"  bootstrap L={L:2d}: Sh CI[{sl:+.3f},{shh:+.3f}]  PF CI[{pl:.3f},{ph:.3f}]  gate4={'PASS' if gate4(sl, pl) else 'FAIL'}")
        stats[scen] = S

    # ---------------- oracle / placebo / attribution (typical scenario)
    log("\n[7] Diagnostics (typical scenario)")
    scen = HEADLINE_SCENARIO
    c = costs[scen]
    r = runs[scen]
    live = r["live"]
    C = r["capital"]
    net = r["net"][live]
    # perfect-foresight oracle: hold the better venue every period, pay gas on switches
    r_a, r_c = c["r_a_eff"].to_numpy(), c["r_c_eff"].to_numpy()
    opos = (r_c > r_a).astype(int)
    oswitch = np.r_[False, opos[1:] != opos[:-1]] & live
    ogas = np.where(oswitch, np.where(opos == 1, c["gas_a_to_c_usd"], c["gas_c_to_a_usd"]), 0.0)
    oracle = np.where(live, C * np.abs(r_c - r_a) / PPY / 100.0, 0.0) - ogas
    ora = summarise(oracle[live], "oracle (perfect foresight, gas paid)", quiet=True)
    log(f"  oracle upper bound: total ${oracle[live].sum():,.0f} with {int(oswitch.sum())} switches; "
        f"strategy captures {net.sum() / max(oracle[live].sum(), 1e-9) * 100:.1f}% of it")
    # placebo: same number of rotations at random days
    rng = np.random.default_rng(SEED)
    n_rot = int(r["rot"].sum())
    live_idx = np.where(live)[0]
    plc = []
    for _ in range(300):
        days = np.sort(rng.choice(live_idx[1:], size=n_rot, replace=False))
        pos = np.zeros(len(p), dtype=int)
        cur = r["pos"][live_idx[0]]
        last = live_idx[0]
        for dd in list(days) + [len(p)]:
            pos[last:dd] = cur
            cur = 1 - cur
            last = dd
        rh = np.where(pos == 1, r_c, r_a)
        ro = np.where(pos == 1, r_a, r_c)
        g = np.zeros(len(p))
        g[days] = np.where(pos[days] == 1, c["gas_a_to_c_usd"].to_numpy()[days], c["gas_c_to_a_usd"].to_numpy()[days])
        pl_net = (C * (rh - ro) / PPY / 100.0 - g)[live]
        plc.append(sharpe_pf(pl_net)[0])
    plc = np.array(plc)
    pct = float((plc < sharpe_pf(net)[0]).mean() * 100)
    log(f"  placebo (300 random rotation schedules, same count): Sharpe median {np.median(plc):+.3f}  "
        f"p95 {np.percentile(plc, 95):+.3f}; strategy Sharpe {sharpe_pf(net)[0]:+.3f} is at percentile {pct:.1f}")
    # TRAP 5: top-1% |spread| days attribution
    s_live = p["s"].to_numpy()[live]
    thr = np.quantile(np.abs(s_live), 0.99)
    top = np.abs(s_live) >= thr
    share = net[top].sum() / net.sum() if abs(net.sum()) > 1e-9 else np.nan
    log(f"  TRAP 5: top-1% |spread| days (|s| >= {thr:.2f}pp, n={int(top.sum())}): net ${net[top].sum():+,.0f} "
        f"of total ${net.sum():+,.0f} = {share * 100:.1f}%;  excluding them: Sh {sharpe_pf(net[~top])[0]:+.3f} "
        f"PF {sharpe_pf(net[~top])[1]:.3f}")
    # winsorised-rate diagnostic (both venues capped at 25% APY)
    pw = p.copy()
    pw["r_a"] = pw["r_a"].clip(upper=25.0)
    pw["r_c"] = pw["r_c"].clip(upper=25.0)
    pw["s"] = pw["r_c"] - pw["r_a"]
    cw = build_costs(pw, bf, eth, uq, scen)
    rw = run_rotation(pw, cw, scen)
    ww = summarise(rw["net"][rw["live"]], "typical, rates winsorised at 25% APY (diag)", quiet=True)
    log(f"  winsorised (25% cap): Sh {ww['sharpe']:+.3f} CI[{ww['sharpe_ci'][0]:+.3f},{ww['sharpe_ci'][1]:+.3f}]  "
        f"PF {ww['pf']:.3f} CI[{ww['pf_ci'][0]:.3f},{ww['pf_ci'][1]:.3f}]  rotations {int(rw['rot'].sum())}")
    # accrual proxy diagnostic
    rt = run_rotation(p, c, scen, accrual="trapezoid")
    tt = summarise(rt["net"][rt["live"]], "typical, trapezoid accrual proxy (diag)", quiet=True)
    log(f"  trapezoid accrual proxy: Sh {tt['sharpe']:+.3f} CI[{tt['sharpe_ci'][0]:+.3f},{tt['sharpe_ci'][1]:+.3f}]  "
        f"PF {tt['pf']:.3f} CI[{tt['pf_ci'][0]:.3f},{tt['pf_ci'][1]:.3f}]")
    # ---- economic robustness variants (strong headline => check harder, not less)
    log("  economic robustness variants (graded series | strategy MINUS always-Compound):")
    variants = {}

    def variant(label, scen_, p_=None, gamma=None, gas_mult=1.0):
        p_ = p if p_ is None else p_
        c_ = build_costs(p_, bf, eth, uq, scen_, gamma_override=gamma, gas_mult=gas_mult)
        r_ = run_rotation(p_, c_, scen_)
        lv = r_["live"]
        st_ = static_series(p_, c_, scen_, lv)
        g = summarise(r_["net"][lv], label, quiet=True)
        v = summarise(r_["absolute"][lv] - st_["always_comp_abs"][lv], label + " vs comp", quiet=True)
        Cc = r_["capital"]
        yrs_ = lv.sum() / PPY
        abs_ = dict(strategy=r_["absolute"][lv].sum() / yrs_ / Cc * 100,
                    always_comp=st_["always_comp_abs"][lv].sum() / yrs_ / Cc * 100,
                    always_aave=st_["always_aave_abs"][lv].sum() / yrs_ / Cc * 100)
        log(f"    {label:44s} Sh {g['sharpe']:+.2f} CI[{g['sharpe_ci'][0]:+.2f},{g['sharpe_ci'][1]:+.2f}] "
            f"PF {g['pf']:.2f} CI[{g['pf_ci'][0]:.2f},{g['pf_ci'][1]:.2f}] rot {int(r_['rot'].sum()):3d} | "
            f"vs comp: Sh {v['sharpe']:+.2f} CI[{v['sharpe_ci'][0]:+.2f},{v['sharpe_ci'][1]:+.2f}] "
            f"{(abs_['strategy'] - abs_['always_comp']):+.3f}% p.a.")
        variants[label] = dict(graded=g, vs_comp=v, abs_ann_pct=abs_, rotations=int(r_["rot"].sum()),
                               total_gas=float(r_["gas"].sum()))

    variant("typical, self-impact gamma=1", "typical", gamma=1.0)
    variant("typical, self-impact gamma=2", "typical", gamma=2.0)
    variant("optimistic $1M, self-impact gamma=2", "optimistic", gamma=2.0)
    variant("typical, gas x3", "typical", gas_mult=3.0)
    variant("typical, gas x10", "typical", gas_mult=10.0)
    p_rw = p.copy()
    p_rw["r_c"] = p["apy_c"]          # Compound apyBase + apyReward (COMP), Aave unchanged (no rewards)
    p_rw["s"] = p_rw["r_c"] - p_rw["r_a"]
    variant("typical, COMP rewards INCLUDED in Compound", "typical", p_=p_rw)
    variant("typical, COMP rewards incl + gamma=2", "typical", p_=p_rw, gamma=2.0)

    diag = dict(oracle=ora, oracle_total=float(oracle[live].sum()), oracle_switches=int(oswitch.sum()),
                capture_frac=float(net.sum() / max(oracle[live].sum(), 1e-9)),
                placebo_sharpe_median=float(np.median(plc)), placebo_sharpe_p95=float(np.percentile(plc, 95)),
                strategy_sharpe_placebo_pct=pct, top1pct_threshold_pp=float(thr), top1pct_days=int(top.sum()),
                top1pct_net_share=float(share), winsorised25=ww, trapezoid=tt, variants=variants)

    # ---------------- sensitivity grid (typical) -- reported, NOT used for headline
    log("\n[8] Sensitivity grid (typical scenario; headline fixed at K=7, H_min=30 -- reported only)")
    grid = {}
    log("  K \\ H_min      " + "".join(f"{h:>22d}" for h in (7, 14, 30, 60, 90)))
    for k in (1, 3, 7, 14, 30):
        row = []
        for h in (7, 14, 30, 60, 90):
            rr = run_rotation(p, c, scen, k=k, h_min=h)
            sh, pf, _ = sharpe_pf(rr["net"][rr["live"]])
            grid[f"k{k}_h{h}"] = dict(sharpe=sh, pf=pf, rotations=int(rr["rot"].sum()),
                                      total=float(rr["net"][rr["live"]].sum()))
            row.append(f"Sh{sh:+6.2f} PF{pf:5.2f} n{int(rr['rot'].sum()):3d}")
        log(f"  K={k:2d}          " + "".join(f"{x:>22s}" for x in row))
    n_pos = sum(1 for v in grid.values() if np.isfinite(v["sharpe"]) and v["sharpe"] > 0)
    log(f"  grid cells with Sharpe > 0: {n_pos}/{len(grid)}")

    # ---------------- BUG CHECKS
    log("\n[9] BUG-CLASS CHECKS")
    bugs = {}
    # (a) look-ahead: synthetic injection -- spread 0 everywhere, +10pp from day D for 20 days
    D = 400
    syn = pd.Series(0.0, index=p.index)
    syn.iloc[D:D + 20] = 10.0
    rs = run_rotation(p, c, scen, spread_override=syn, tau_override=0.5)
    first_comp = int(np.argmax(rs["pos"] == 1)) if (rs["pos"] == 1).any() else -1
    # s_hat crosses 0.5 at day D+? : mean of 7 with m tens -> 10m/7 > 0.5 -> m>=1 -> s_hat_D > tau
    # so the decision at D flips the position for period D+1.  Position on day D must still be Aave.
    bugs["lookahead_injection"] = dict(inject_day=D, first_compound_day=first_comp,
                                       pos_on_inject_day=int(rs["pos"][D]),
                                       ok=bool(first_comp == D + 1 and rs["pos"][D] == 0))
    log(f"  (a) look-ahead injection: +10pp spread from day {D}; position flips to Compound on day "
        f"{first_comp} (expected {D + 1}), position ON day {D} = {'Aave' if rs['pos'][D] == 0 else 'Compound'} "
        f"-> {'OK' if bugs['lookahead_injection']['ok'] else 'FAIL'}")
    # (b) peek comparator: lag 0 must be materially better; lag 2 should not beat lag 1 by much
    res_lag = {}
    for lag in (0, 1, 2):
        rl = run_rotation(p, c, scen, decision_lag=lag)
        sh, pf, ann = sharpe_pf(rl["net"][rl["live"]])
        res_lag[lag] = dict(sharpe=sh, pf=pf, total=float(rl["net"][rl["live"]].sum()), rotations=int(rl["rot"].sum()))
        log(f"  (b) decision lag {lag}: Sh {sh:+.3f}  PF {pf:.3f}  total ${rl['net'][rl['live']].sum():+,.0f}  "
            f"rot {int(rl['rot'].sum())}{'   <- PEEK (uses same-day snapshot; bug-check only)' if lag == 0 else ''}")
    bugs["lag_comparison"] = res_lag
    bugs["peek_is_better"] = bool(res_lag[0]["sharpe"] > res_lag[1]["sharpe"])
    log(f"      peek > causal: {bugs['peek_is_better']} (if the peek were NOT better, the lag would be suspect)")
    # (c) cost sign: gas >= 0 always, charged only on rotation days, costed <= cost-free everywhere
    rf = run_rotation(p, c, scen, gas_on=False)
    bugs["cost_sign"] = dict(gas_min=float(r["gas"].min()), gas_only_on_rotations=bool((r["gas"][~r["rot"]] == 0).all()),
                             gas_positive_on_all_rotations=bool((r["gas"][r["rot"]] > 0).all()),
                             costed_le_costfree_all_days=bool(np.all(r["net"] <= rf["net"] + 1e-12)),
                             total_gas=float(r["gas"].sum()), n_rot=int(r["rot"].sum()),
                             gas_per_rotation_mean=float(r["gas"][r["rot"]].mean()))
    log(f"  (c) cost sign: gas min {bugs['cost_sign']['gas_min']:.4f}, only on rotation days {bugs['cost_sign']['gas_only_on_rotations']}, "
        f">0 on every rotation {bugs['cost_sign']['gas_positive_on_all_rotations']}, costed<=cost-free every day "
        f"{bugs['cost_sign']['costed_le_costfree_all_days']}; mean gas/rotation ${bugs['cost_sign']['gas_per_rotation_mean']:.2f}")
    # (d) accrual/excess identity: strategy abs - always-Aave abs == excess when in Compound etc.
    st = static_series(p, c, scen, live)
    ex_chk = np.where(r["pos"] == 1, st["always_comp_excess"], st["always_aave_excess"])
    bugs["excess_identity_ok"] = bool(np.allclose(ex_chk[live], r["excess"][live]))
    abs_chk = np.where(r["pos"] == 1, st["always_comp_abs"], st["always_aave_abs"]) - r["gas"]
    bugs["absolute_identity_ok"] = bool(np.allclose(abs_chk[live], r["absolute"][live]))
    log(f"  (d) excess/absolute identities vs static series: {bugs['excess_identity_ok']} / {bugs['absolute_identity_ok']}")
    # (e) TRAP 1 / TRAP 2 by INDEPENDENT recomputation: rebuild the graded series straight from the
    #     raw DeFiLlama JSON apyBase fields (separate code path: dict lookups, no pandas panel),
    #     using the engine's positions and gas.  If any extra cost term (e.g. a protocol margin) or
    #     any apy/apyReward leakage existed in the engine, this would not reconcile.
    raw_a = {d["timestamp"][:10]: d["apyBase"] for d in json.loads(AAVE_JSON.read_text())["data"]}
    raw_c = {d["timestamp"][:10]: d["apyBase"] for d in json.loads(COMP_JSON.read_text())["data"]}
    C = r["capital"]
    indep = np.zeros(len(p))
    last_a = last_c = None
    for i, d in enumerate(p.index):
        key = d.strftime("%Y-%m-%d")
        last_a = raw_a.get(key, last_a)
        last_c = raw_c.get(key, last_c)
        if r["pos"][i] < 0:
            continue
        held, other = (last_c, last_a) if r["pos"][i] == 1 else (last_a, last_c)
        indep[i] = C * (held - other) / 365.0 / 100.0 - r["gas"][i]
    diff = np.abs(indep[live] - r["net"][live]).max()
    bugs["trap1_trap2_independent_recompute"] = dict(max_abs_diff_usd=float(diff), ok=bool(diff < 1e-6))
    log(f"  (e) TRAP 1+2: graded series independently rebuilt from raw JSON apyBase (no margin term, no apy/"
        f"apyReward): max |diff| ${diff:.2e} -> {'OK' if diff < 1e-6 else 'FAIL'}")
    # (i) data-source semantics: live on-chain rates vs DeFiLlama's latest apyBase (independent of
    #     the DeFiLlama adapter).  Aave: Pool.getReserveData(USDC).currentLiquidityRate (ray, APR).
    #     Compound: Comet.getSupplyRate(Comet.getUtilization()) (per-second, 1e18) * secondsPerYear.
    try:
        from Crypto.Hash import keccak  # pycryptodome

        def sel(sig):
            k = keccak.new(digest_bits=256)
            k.update(sig.encode())
            return "0x" + k.hexdigest()[:8]

        pad = USDC[2:].rjust(64, "0")
        res = rpc("eth_call", [{"to": AAVE_POOL, "data": sel("getReserveData(address)") + pad}, "latest"])
        words = [res[2 + 64 * i: 2 + 64 * (i + 1)] for i in range((len(res) - 2) // 64)]
        aave_live = int(words[2], 16) / 1e27 * 100.0          # currentLiquidityRate is the 3rd word
        util = rpc("eth_call", [{"to": COMET_USDC, "data": sel("getUtilization()")}, "latest"])
        sr = rpc("eth_call", [{"to": COMET_USDC, "data": sel("getSupplyRate(uint256)") + util[2:].rjust(64, "0")}, "latest"])
        comp_live = int(sr, 16) / 1e18 * 31_536_000 * 100.0
        bugs["onchain_rate_check"] = dict(aave_live_apr_pct=aave_live, aave_llama_last=float(p["r_a"].iloc[-1]),
                                          comp_live_apr_pct=comp_live, comp_llama_last=float(p["r_c"].iloc[-1]),
                                          comp_utilization=int(util, 16) / 1e18)
        log(f"  (i) live on-chain vs DeFiLlama latest apyBase: Aave {aave_live:.3f}% vs {p['r_a'].iloc[-1]:.3f}%;  "
            f"Compound {comp_live:.3f}% vs {p['r_c'].iloc[-1]:.3f}% (utilization {int(util, 16) / 1e18:.3f})  "
            f"[same-day drift expected; scaling/side must match]")
    except Exception as e:  # noqa: BLE001
        bugs["onchain_rate_check"] = dict(error=repr(e))
        log(f"  (i) live on-chain rate check unavailable: {e!r}")
    # (f) full-window: no date filtering
    bugs["full_window"] = dict(first=str(p.index[0].date()), last=str(p.index[-1].date()),
                               days=int(len(p)), warmup=int(r["start"]))
    log(f"  (f) full window used: {p.index[0].date()} .. {p.index[-1].date()} ({len(p)} days), first live day index {r['start']}")
    # (g) gas-price realism cross-check: median effectiveGasPrice paid by the REAL measured txs vs our
    #     base+tip assumption on the same epochs
    okr = units[units["status"] == 1]
    eff = {e: float(okr[okr["epoch"] == e]["eff_gas_price_gwei"].median()) for e in UNITS_EPOCH_DATES}
    ours = {}
    for e in UNITS_EPOCH_DATES:
        d0 = pd.Timestamp(e, tz="UTC")
        if d0 in bf.index:
            ours[e] = float(bf.loc[d0, "basefee_gwei"])
    bugs["effective_gas_price_check"] = dict(real_median_eff_gwei=eff, our_basefee_gwei_2300utc=ours)
    log("  (g) real effectiveGasPrice paid by measured txs (median, gwei) vs our 23:00 base fee: "
        + "; ".join(f"{e[:7]}: real {eff[e]:.2f} vs base {ours.get(e, float('nan')):.2f}" for e in UNITS_EPOCH_DATES))
    # (h) trailing mean causality: s_hat at d uses s[d-6..d] only -- verify by recomputation
    sh_chk = p["s"].rolling(K_MEAN).mean()
    manual = np.array([p["s"].iloc[i - K_MEAN + 1:i + 1].mean() if i >= K_MEAN - 1 else np.nan for i in range(len(p))])
    bugs["s_hat_recompute_ok"] = bool(np.allclose(np.nan_to_num(sh_chk.to_numpy()), np.nan_to_num(manual)))
    log(f"  (h) s_hat trailing-window recomputation matches: {bugs['s_hat_recompute_ok']}")

    # ---------------- verdict
    H = stats[HEADLINE_SCENARIO]["strategy_net"]
    F = stats[HEADLINE_SCENARIO]["fluke"]
    pess = stats["pessimistic"]["strategy_net"]
    clears = bool(H["gate4"] and F["gate4_after_drop"])
    log("\n[10] VERDICT")
    log(f"  headline ({HEADLINE_SCENARIO}): Sharpe {H['sharpe']:+.3f} CI[{H['sharpe_ci'][0]:+.3f},{H['sharpe_ci'][1]:+.3f}]  "
        f"PF {H['pf']:.3f} CI[{H['pf_ci'][0]:.3f},{H['pf_ci'][1]:.3f}]  gate4={'PASS' if H['gate4'] else 'FAIL'}  "
        f"fluke={'PASS' if F['gate4_after_drop'] else 'FAIL'}")
    log(f"  pessimistic: Sharpe {pess['sharpe']:+.3f} CI[{pess['sharpe_ci'][0]:+.3f},{pess['sharpe_ci'][1]:+.3f}]  "
        f"PF {pess['pf']:.3f} CI[{pess['pf_ci'][0]:.3f},{pess['pf_ci'][1]:.3f}]  "
        f"fluke={'PASS' if stats['pessimistic']['fluke']['gate4_after_drop'] else 'FAIL'}")
    V = stats[HEADLINE_SCENARIO]["vs_always_comp"]
    A_ = stats[HEADLINE_SCENARIO]["abs_ann_pct"]
    log(f"  ECONOMICS (headline): strategy {A_['strategy']:+.3f}% p.a. vs always-Compound {A_['always_comp']:+.3f}% "
        f"vs always-Aave {A_['always_aave']:+.3f}%; strategy MINUS always-Compound Sharpe {V['sharpe']:+.3f} "
        f"CI[{V['sharpe_ci'][0]:+.3f},{V['sharpe_ci'][1]:+.3f}] PF {V['pf']:.3f} CI[{V['pf_ci'][0]:.3f},{V['pf_ci'][1]:.3f}]")
    log(f"  CLEARS BAR (gate 4 AND fluke on the pre-registered graded series, headline scenario): {clears}")
    log(f"\nrun finished in {time.time() - T0:.0f}s")

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (pd.Timestamp,)):
            return str(o)
        return o

    res = dict(candidate="Cross-Protocol Stablecoin Lending-Rate Rotation (Aave v3 vs Compound v3 USDC)",
               run_utc=str(pd.Timestamp.now("UTC")), preregistered=dict(K_MEAN=K_MEAN, H_MIN_DAYS=H_MIN_DAYS,
               BOOT_L=BOOT_L, BOOT_B=BOOT_B, SEED=SEED, headline=HEADLINE_SCENARIO, decision_lag=1),
               data=meta, cost_scenarios=COST_SCENARIOS, gas_units_measured=uq,
               basefee_summary=dict(p10=float(q[0.1]), p50=float(q[0.5]), p90=float(q[0.9])),
               stats=stats, diagnostics=diag, sensitivity_grid=grid, bug_checks=bugs, clears_bar=clears)
    RES_PATH.write_text(json.dumps(clean(res), indent=1))
    LOG_PATH.write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"results -> {RES_PATH}\nlog -> {LOG_PATH}")


if __name__ == "__main__":
    main()
