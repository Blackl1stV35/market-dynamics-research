#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""
PAPER-TRADING HARNESS  --  Naive Full-Delta-Neutral GM-Pool LP (user-promoted near-miss)
=========================================================================================
Forward, real-time paper test of the pre-registered rule pi_t = -Delta_t:
hold GMX v2 GM pools (ETH, BTC, SOL on Arbitrum) and hedge each with a Binance USD-M
perpetual short sized to the pool's on-chain net delta read at the 00:00-UTC block.

NO ORDERS ARE EVER PLACED.  This program needs no API key and holds no credential.  It only
calls PUBLIC READ-ONLY endpoints (Subsquid GraphQL, Arbitrum archive RPC eth_call, Binance
fapi market-data paths).  Positions are bookkeeping entries in state.json.

The ledger arithmetic is a line-for-line port of the OPERATIONAL SELF-FUNDING LEDGER in
paper_candidate_naive_delta_neutral_gm_lp.py (GM <-> Binance-margin rotation, 20% margin
fraction, $5 fixed transfer cost, 0.5x/2.0x rotation band, 'typical' cost scenario, $250k).
selftest_paper_engine.py replays the full 2023-2026 history through this engine and checks it
against the committed results.json (rotations, rotation cost, worst margin coverage, Sharpe).

Arms (all $250k, all paper):
  primary   real-time delta hedge, ETH+BTC+SOL         <- the pre-registered candidate
  const050  fixed -0.50 hedge ratio, ETH+BTC+SOL       <- shadow arm (verification found it captures most of the edge)
  ethbtc    real-time delta hedge, ETH+BTC only        <- shadow arm (second follow-up variant)
  unhedged  buy-and-hold GM, ETH+BTC+SOL, no perp      <- reference

Commands:
  run        process every due 00:00-UTC snapshot (idempotent, resumable; used by the scheduler)
  report     rebuild report.md / daily_log.csv / chart from state.json
"""
import os
import sys
import json
import time
import math
import argparse
import datetime as dt
import urllib.parse
from collections import OrderedDict

import numpy as np
import pandas as pd

try:
    import msvcrt
except ImportError:          # non-Windows fallback
    msvcrt = None

HERE = os.path.dirname(os.path.abspath(__file__))
CT_DIR = os.path.dirname(HERE)
if CT_DIR not in sys.path:
    sys.path.insert(0, CT_DIR)

import paper_candidate_pdlp_delta_hedged_vault_lp as pdlp   # noqa: E402

POOLS_ALL = list(pdlp.MARKETS.keys())
BINANCE = {s: pdlp.MARKETS[s]["binance"] for s in POOLS_ALL}
FAPI = "https://fapi.binance.com"

# ------------------------------------------------------------------ pre-registered constants
CAPITAL = 250_000.0
SC = dict(perp_taker=0.00050, perp_slip_bp_per_1m=0.60, gm_impact_mult=1.0)   # 'typical'
MF = 0.20
TRANSFER_FIXED_USD = 5.0
BAND_LO, BAND_HI = 0.5, 2.0
CONST_HEDGE = 0.50

ARMS = OrderedDict([
    ("primary",  dict(pools=["ETH", "BTC", "SOL"], kind="delta")),
    ("const050", dict(pools=["ETH", "BTC", "SOL"], kind="const")),
    ("ethbtc",   dict(pools=["ETH", "BTC"],        kind="delta")),
    ("unhedged", dict(pools=["ETH", "BTC", "SOL"], kind="none")),
])

ALERT = dict(delta_lo=0.25, delta_hi=0.75, pv_recon_abs=0.03, max_abs_daily_ret=0.02,
             block_lag_s=300, snapshot_latency_min=45, min_coverage=0.25)

ON_TIME_S = 15 * 60                 # a run that starts within 15 min of 00:00 UTC is "on time"
EE_BOUNDS = (1e-4, 5e-3)            # sane range for the GM entry/exit cost (backtest value 7.6 bp)
EXPECTED_FUNDING_PRINTS = 3         # 8-hour funding: three prints per UTC day

BACKTEST_DAILY_MEAN = 0.22650874786610742 / 365.0      # K_self_funding_ledger ann_ret / 365
BACKTEST_DAILY_SD = 0.07831002622319755 / math.sqrt(365.0)   # K_self_funding_ledger ann_vol

OI_FIELDS = ("snapshotTimestamp blockNumber blockTimestamp longOpenInterestUsd "
             "shortOpenInterestUsd longOpenInterestInTokens shortOpenInterestInTokens "
             "indexTokenMinPrice indexTokenMaxPrice")
PARAM_FIELDS = ("marketTokenSupply longPoolAmount shortPoolAmount poolValue "
                "positionImpactPoolAmount longOpenInterestInTokens shortOpenInterestInTokens "
                "longOpenInterestUsd shortOpenInterestUsd swapFeeFactorForPositiveImpact "
                "swapFeeFactorForNegativeImpact swapImpactFactorPositive swapImpactFactorNegative "
                "swapImpactExponentFactor atomicSwapFeeFactor positionFeeFactorForPositiveImpact "
                "positionFeeFactorForNegativeImpact")


# ------------------------------------------------------------------ small utilities
def utc_now():
    return dt.datetime.now(dt.timezone.utc)


def date_to_ts(d):
    return int(dt.datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


def ts_to_date(ts):
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%d")


LOG_FILE = {"path": None}


def log(msg):
    line = f"[{utc_now().strftime('%Y-%m-%d %H:%M:%S')}Z] {msg}"
    try:
        print(line, flush=True)
    except (OSError, ValueError):
        pass
    if LOG_FILE["path"]:
        try:
            with open(LOG_FILE["path"], "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass                       # a locked log file must not kill a run


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, default=float)
        f.flush()
        os.fsync(f.fileno())
    if path.endswith("state.json") and os.path.exists(path):
        try:
            import shutil
            shutil.copyfile(path, path + ".bak")       # previous good copy, used if the file is ever unreadable
        except OSError:
            pass
    last = None
    for i in range(40):          # a reader (dashboard, antivirus) can hold the file open for a few ms
        try:
            os.replace(tmp, path)
            return
        except PermissionError as e:
            last = e
            time.sleep(0.05 + 0.01 * i)
    raise last


def safe_write(path, writer):
    """Run writer(path); if the file is locked or unwritable, write a timestamped fallback instead."""
    try:
        writer(path)
        return path
    except OSError as e:
        alt = f"{path}.{utc_now().strftime('%Y%m%dT%H%M%S')}.fallback"
        log(f"WARNING: could not write {os.path.basename(path)} ({type(e).__name__}); writing {os.path.basename(alt)} instead")
        writer(alt)
        return alt


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError):
        bak = path + ".bak"
        if os.path.exists(bak):
            log(f"WARNING: {os.path.basename(path)} is unreadable; using {os.path.basename(bak)}")
            with open(bak, encoding="utf-8") as f:
                return json.load(f)
        raise


# ------------------------------------------------------------------ data access (public, read-only)
def sq(entity, fields, where, order, limit=1000):
    parts = []
    for k, v in where.items():
        parts.append(f"{k}: {str(v).lower() if isinstance(v, bool) else json.dumps(v)}")
    q = (f"{{ {entity}(limit:{limit}, orderBy:{order}_ASC, "
         f"where:{{{', '.join(parts)}}}) {{ {fields} }} }}")
    return pdlp.gql(q)[entity]


_CALLS = {}


def _multicall_payload():
    if "data" not in _CALLS:
        calls = []
        for sym, cfg in pdlp.MARKETS.items():
            calls += [
                (pdlp.DATASTORE, bytes.fromhex(
                    pdlp.call_getuint(pdlp.pool_amount_key(cfg["market"], cfg["long_token"]))[2:])),
                (pdlp.DATASTORE, bytes.fromhex(
                    pdlp.call_getuint(pdlp.pool_amount_key(cfg["market"], cfg["short_token"]))[2:])),
                (pdlp.DATASTORE, bytes.fromhex(pdlp.call_getuint(pdlp.pipa_key(cfg["market"]))[2:])),
                (cfg["market"], bytes.fromhex(pdlp.call_totalsupply()[2:])),
            ]
        _CALLS["n"] = len(calls)
        _CALLS["data"] = pdlp.enc_try_aggregate(calls, require_success=False)
    return _CALLS["data"], _CALLS["n"]


def fetch_onchain(ts):
    """Subsquid hourly snapshots + Multicall3 archive read at the 00:00-UTC block.
    Returns None while the snapshot is not yet published."""
    oi, pv = {}, {}
    for sym, cfg in pdlp.MARKETS.items():
        r = sq("fundingBalanceOiSnapshots", OI_FIELDS,
               {"marketAddress_eq": cfg["market"], "snapshotTimestamp_eq": int(ts)},
               "snapshotTimestamp", 5)
        p = sq("cumulativePoolValues", "snapshotTimestamp lastPoolValue",
               {"address_eq": cfg["market"], "isSnapshot_eq": True,
                "snapshotTimestamp_eq": int(ts)}, "snapshotTimestamp", 5)
        if not r or not p:
            return None
        oi[sym], pv[sym] = r[0], p[0]
    blk = int(oi["ETH"]["blockNumber"])
    data, n = _multicall_payload()
    raw = pdlp.rpc_call_single(pdlp.MULTICALL3, data, hex(blk))
    vals = pdlp.dec_try_aggregate(raw, n)
    if any(v is None for v in vals):
        raise RuntimeError("multicall returned an empty sub-call")
    mismatch = any(int(oi[s_]["blockNumber"]) != blk for s_ in oi)
    return dict(oi=oi, pv=pv, block=blk, vals=vals, block_mismatch=bool(mismatch))


def panel_row(sym, oi, pv, v4):
    """Exact port of pdlp.build_panel's per-row arithmetic."""
    cfg = pdlp.MARKETS[sym]
    idec, ldec, sdec = cfg["index_dec"], cfg["long_dec"], cfg["short_dec"]
    px_scale = 10.0 ** (30 - idec)
    px = (float(oi["indexTokenMinPrice"]) + float(oi["indexTokenMaxPrice"])) / 2.0 / px_scale
    loi_usd = float(oi["longOpenInterestUsd"]) / pdlp.FLOAT30
    soi_usd = float(oi["shortOpenInterestUsd"]) / pdlp.FLOAT30
    loi_tok = float(oi["longOpenInterestInTokens"]) / 10.0 ** idec
    soi_tok = float(oi["shortOpenInterestInTokens"]) / 10.0 ** idec
    pool_value = float(pv["lastPoolValue"]) / pdlp.FLOAT30
    long_amt_f = float(v4[0]) / 10.0 ** ldec
    short_amt_f = float(v4[1]) / 10.0 ** sdec
    pipa_f = float(v4[2]) / 10.0 ** idec
    supply_f = float(v4[3]) / 1e18
    gm_px = pool_value / supply_f
    net_pnl = (loi_tok * px - loi_usd) + (soi_usd - soi_tok * px)
    pv_recon = long_amt_f * px + short_amt_f * 1.0 - pipa_f * px - net_pnl
    delta_tok = long_amt_f - pipa_f - (loi_tok - soi_tok)
    D = (delta_tok * px) / pool_value
    return dict(px=px, pool_value=pool_value, supply=supply_f, gm_px=gm_px,
                gm_px_recon=pv_recon / supply_f, pv_recon_err=pv_recon / pool_value - 1.0,
                D=D, loi_usd=loi_usd, soi_usd=soi_usd, loi_tok=loi_tok, soi_tok=soi_tok,
                long_amt=long_amt_f, short_amt=short_amt_f, pipa=pipa_f)


def bn(path, **params):
    url = FAPI + path + (("?" + urllib.parse.urlencode(params)) if params else "")
    return pdlp.http_json(url, retries=4, timeout=30)


def perp_open(sym_b, ts):
    k = bn("/fapi/v1/klines", symbol=sym_b, interval="1h", startTime=int(ts) * 1000, limit=1)
    if not k or int(k[0][0]) != int(ts) * 1000:
        return None
    return float(k[0][1])


def funding_window_sum(sym_b, ts):
    """Funding earned by a position set at 00:00 UTC of `ts` and held to the next 00:00 (window
    (ts, ts+1d]).  Attribution uses the NOMINAL settlement time: a print stamped a few ms after
    00:00 (Binance stamps drift +0..+4 ms) still belongs to the window that ENDS at that 00:00,
    hence the 1-second (not 1-ms) shift.  Returns (sum, n_prints, last_print_ms)."""
    rows = bn("/fapi/v1/fundingRate", symbol=sym_b,
              startTime=(int(ts) - 2 * 86400) * 1000, endTime=(int(ts) + 3 * 86400) * 1000,
              limit=1000)
    if not rows:
        return None
    ft = np.array([int(r["fundingTime"]) for r in rows], dtype="int64")
    fr = np.array([float(r["fundingRate"]) for r in rows])
    day = (ft - 1000) // 86_400_000
    m = day == (int(ts) // 86400)
    if not m.any():
        return None
    return float(fr[m].sum()), int(m.sum()), int(ft.max())


def fetch_params():
    out = {}
    for sym, cfg in pdlp.MARKETS.items():
        q = (f'{{ marketInfos(limit:1, where:{{marketTokenAddress_eq:"{cfg["market"]}"}}) '
             f'{{ {PARAM_FIELDS} }} }}')
        out[sym] = pdlp.gql(q)["marketInfos"][0]
    return out


def fetch_filters():
    info = bn("/fapi/v1/exchangeInfo")
    out = {}
    for s in info["symbols"]:
        if s["symbol"] in BINANCE.values():
            fl = {f["filterType"]: f for f in s["filters"]}
            mls = fl.get("MARKET_LOT_SIZE") or fl.get("LOT_SIZE") or {}
            mn = fl.get("MIN_NOTIONAL") or {}
            if not all(k in mls for k in ("stepSize", "minQty")) or "notional" not in mn:
                continue                      # incomplete filter data: leave the symbol out so feasibility is n/a
            out[s["symbol"]] = dict(step=float(mls["stepSize"]), min_qty=float(mls["minQty"]),
                                    min_notional=float(mn["notional"]))
    return out


def fetch_fees_day(ts):
    """USD fee income paid to each pool during the UTC day starting at ts (informational)."""
    out = {}
    for sym, cfg in pdlp.MARKETS.items():
        rows = sq("collectedFeesInfos", "timestampGroup feeUsdForPool",
                  {"address_eq": cfg["market"], "period_eq": "1h",
                   "timestampGroup_gte": int(ts), "timestampGroup_lt": int(ts) + 86400},
                  "timestampGroup", 1000)
        out[sym] = sum(float(r["feeUsdForPool"]) for r in rows) / pdlp.FLOAT30
    return out


def book_diag(sym_b, notional, side, ref_open):
    """Walk the live order book for a market order of `notional` USD (informational)."""
    bt = bn("/fapi/v1/ticker/bookTicker", symbol=sym_b)
    d = bn("/fapi/v1/depth", symbol=sym_b, limit=100)
    bid, ask = float(bt["bidPrice"]), float(bt["askPrice"])
    mid = (bid + ask) / 2.0
    levels = d["asks"] if side == "buy" else d["bids"]
    rem, qty_f, notl_f = float(notional), 0.0, 0.0
    for p, q in levels:
        p, q = float(p), float(q)
        take = min(rem, p * q)
        qty_f += take / p
        notl_f += take
        rem -= take
        if rem <= 1e-9:
            break
    exhausted = rem > 1e-6
    avg = notl_f / qty_f if qty_f > 0 else mid
    sign = 1.0 if side == "buy" else -1.0
    return dict(mid=mid, half_spread_bp=(ask - bid) / 2.0 / mid * 1e4,
                slip_bp=(avg / mid - 1.0) * 1e4 * sign, book_exhausted=bool(exhausted),
                lag_drift_bp=(mid / ref_open - 1.0) * 1e4 if ref_open else None)


# ------------------------------------------------------------------ cost helpers (ported)
def unit_cost():
    return SC["perp_taker"] + SC["perp_slip_bp_per_1m"] * 1e-4 * (CAPITAL / 1e6)


def ee_rate_for(params, pools, capital=CAPITAL):
    """GM deposit/withdraw cost for a pool subset; identical to pdlp.gm_entry_exit_cost when
    `pools` is the full set (checked in the self-test)."""
    n = len(pools)
    tot = 0.0
    for sym in pools:
        cfg = pdlp.MARKETS[sym]
        p = params[sym]
        fee_pos = int(p["swapFeeFactorForPositiveImpact"]) / pdlp.FACTOR30
        fee_neg = int(p["swapFeeFactorForNegativeImpact"]) / pdlp.FACTOR30
        fee = fee_pos if SC["gm_impact_mult"] <= 0.0 else fee_neg
        e = int(p["swapImpactExponentFactor"]) / pdlp.FACTOR30
        f_neg = int(p["swapImpactFactorNegative"]) / pdlp.FACTOR30
        long_usd = (int(p["longPoolAmount"]) / 10.0 ** cfg["long_dec"]) * pdlp._px_now(params, sym)
        short_usd = int(p["shortPoolAmount"]) / 10.0 ** cfg["short_dec"]
        imb0 = abs(long_usd - short_usd)
        leg = capital / n
        imb1 = abs(long_usd + leg - short_usd)
        impact_usd = max(0.0, (imb1 ** e - imb0 ** e) * f_neg)
        impact_rate = min(impact_usd / max(leg, 1.0), 0.05) * SC["gm_impact_mult"]
        tot += (fee + impact_rate) / n
    return tot


# ------------------------------------------------------------------ the paper ledger engine
def new_arm(name):
    spec = ARMS[name]
    return dict(name=name, pools=list(spec["pools"]), kind=spec["kind"], V={}, bal=0.0,
                prevN={}, last_rperp={}, started=False, n_tx=0, tx_cost=0.0,
                minbal_ratio=None, minpre_ratio=None, eq=[])


def hvec(arm, snap):
    if arm["kind"] == "delta":
        return {a: snap["pools"][a]["D"] for a in arm["pools"]}
    if arm["kind"] == "const":
        return {a: CONST_HEDGE for a in arm["pools"]}
    return {a: 0.0 for a in arm["pools"]}


def open_arm(arm, snap, ee):
    pools, n = arm["pools"], len(arm["pools"])
    arm["prevN"] = {a: 0.0 for a in pools}
    arm["last_rperp"] = {a: 0.0 for a in pools}
    if arm["kind"] == "none":
        arm["V"] = {a: CAPITAL / n * (1.0 - ee) for a in pools}
        arm["bal"] = 0.0
    else:
        h = hvec(arm, snap)
        tgt0 = MF * sum(abs(h[a]) * (CAPITAL / n) for a in pools)
        gm0 = CAPITAL - tgt0
        arm["V"] = {a: gm0 / n * (1.0 - ee) for a in pools}
        arm["bal"] = tgt0
    arm["started"] = True


def settle(arm, r_gm, r_perp, fund):
    pools = arm["pools"]
    lp = sum(arm["V"][a] * r_gm[a] for a in pools)
    hedge = sum(arm["prevN"][a] * r_perp[a] for a in pools)
    fnd = sum(-arm["prevN"][a] * fund[a] for a in pools)
    arm["bal"] += hedge + fnd
    for a in pools:
        arm["V"][a] *= (1.0 + r_gm[a])
    arm["last_rperp"] = {a: r_perp[a] for a in pools}
    return dict(lp=lp, hedge=hedge, fund=fnd)


def roll(arm, snap, ee):
    pools, n = arm["pools"], len(arm["pools"])
    info = dict(rebal_cost=0.0, rot_cost=0.0, rotated=False, need=0.0, cov=None, cov_pre=None,
                trade={}, N={}, D={})
    if arm["kind"] == "none":
        info["eq"] = sum(arm["V"].values())
        info["V_total"] = info["eq"]
        info["bal"] = 0.0
        return info
    h = hvec(arm, snap)
    Nt = {a: -h[a] * arm["V"][a] for a in pools}
    need = MF * sum(abs(Nt[a]) for a in pools)
    drift = {a: arm["prevN"][a] * (1.0 + arm["last_rperp"][a]) for a in pools}
    trade = {a: Nt[a] - drift[a] for a in pools}
    rebal = sum(abs(trade[a]) for a in pools) * unit_cost()
    arm["bal"] -= rebal
    cov_pre = arm["bal"] / max(need, 1e-9)
    arm["minpre_ratio"] = cov_pre if arm.get("minpre_ratio") is None else min(arm["minpre_ratio"], cov_pre)
    if arm["bal"] < BAND_LO * need or arm["bal"] > BAND_HI * need:
        move = need - arm["bal"]
        vs = sum(arm["V"].values())
        if move > 0:
            take = min(move, vs * 0.999)
            scale = 1.0 - take / max(vs, 1e-9)
            for a in pools:
                arm["V"][a] *= scale
            arm["bal"] += take * (1.0 - ee) - TRANSFER_FIXED_USD
            info["rot_cost"] = take * ee + TRANSFER_FIXED_USD
        else:
            give = -move
            arm["bal"] -= give + TRANSFER_FIXED_USD
            for a in pools:
                arm["V"][a] += give * (1.0 - ee) / n
            info["rot_cost"] = give * ee + TRANSFER_FIXED_USD
        arm["n_tx"] += 1
        arm["tx_cost"] += info["rot_cost"]
        info["rotated"] = True
    cov = arm["bal"] / max(need, 1e-9)
    arm["minbal_ratio"] = cov if arm["minbal_ratio"] is None else min(arm["minbal_ratio"], cov)
    arm["prevN"] = Nt
    info.update(rebal_cost=rebal, need=need, cov=cov, cov_pre=cov_pre, trade=trade, N=Nt, D=h,
                V_total=sum(arm["V"].values()), bal=arm["bal"],
                eq=sum(arm["V"].values()) + arm["bal"])
    return info


def advance_engine(arms, prev_snap, snap, fund, params):
    """Pure ledger step for every arm.  prev_snap None => opening day."""
    out = {}
    for name, arm in arms.items():
        pools = arm["pools"]
        ee = ee_rate_for(params, pools)
        if prev_snap is None:
            open_arm(arm, snap, ee)
            sinfo = dict(lp=0.0, hedge=0.0, fund=0.0)
        else:
            r_gm = {a: snap["pools"][a]["gm_px"] / prev_snap["pools"][a]["gm_px"] - 1.0
                    for a in pools}
            r_perp = {a: snap["perp_open"][a] / prev_snap["perp_open"][a] - 1.0 for a in pools}
            sinfo = settle(arm, r_gm, r_perp, {a: fund[a] for a in pools})
        rinfo = roll(arm, snap, ee)
        arm["eq"].append(dict(ts=snap["ts"], date=snap["date"], eq=rinfo["eq"]))
        out[name] = dict(settle=sinfo, roll=rinfo)
    return out


# ------------------------------------------------------------------ state / snapshot acquisition
def init_state(start_date, n_days):
    return dict(version=1, created_utc=utc_now().isoformat(), test_start=start_date,
                n_days=int(n_days), finished=False, processed=[], prev_snap=None, params=None,
                arms={n: new_arm(n) for n in ARMS}, rows=[], exec=[], alerts=[], meta=[],
                liquidation={}, latency_misses=[])


def acquire_snapshot(ts, wait_min):
    deadline = time.time() + wait_min * 60.0
    while True:
        try:
            on = fetch_onchain(ts)
            po = {s: perp_open(BINANCE[s], ts) for s in POOLS_ALL}
            if on is not None and all(v is not None for v in po.values()):
                pools = {s: panel_row(s, on["oi"][s], on["pv"][s],
                                      on["vals"][4 * i:4 * i + 4])
                         for i, s in enumerate(POOLS_ALL)}
                return dict(ts=int(ts), date=ts_to_date(ts), block=on["block"],
                            block_lag_s=int(on["oi"]["ETH"]["blockTimestamp"]) - int(ts),
                            fetched_utc=utc_now().isoformat(), pools=pools, perp_open=po,
                            block_mismatch=bool(on.get("block_mismatch")))
        except Exception as e:  # noqa: BLE001
            log(f"  snapshot {ts_to_date(ts)}: fetch error {type(e).__name__}: {str(e)[:160]}")
        if time.time() >= deadline:
            return None
        log(f"  snapshot {ts_to_date(ts)} not ready, retrying in 60s")
        time.sleep(60)


def acquire_funding(prev_ts, snap_ts, wait_min):
    """Funding over (prev_ts, snap_ts]; requires the 00:00 print of snap_ts to be published."""
    deadline = time.time() + wait_min * 60.0
    while True:
        try:
            out, ok = {}, True
            for s in POOLS_ALL:
                r = funding_window_sum(BINANCE[s], prev_ts)
                if r is None or r[2] < int(snap_ts) * 1000 - 1000:
                    ok = False
                    break
                out[s] = r
            if ok:
                return {s: v[0] for s, v in out.items()}, {s: v[1] for s, v in out.items()}
        except Exception as e:  # noqa: BLE001
            log(f"  funding fetch error {type(e).__name__}: {str(e)[:160]}")
        if time.time() >= deadline:
            return None
        time.sleep(60)


# ------------------------------------------------------------------ one snapshot
def process_snapshot(state, snap, fund, nprints, params, filters, live_diag, on_time=False):
    prev = state["prev_snap"]
    infos = advance_engine(state["arms"], prev, snap, fund, params)
    d = snap["date"]
    fees = None
    if prev is not None:
        try:
            fees = fetch_fees_day(prev["ts"])
        except Exception as e:  # noqa: BLE001
            log(f"  fee fetch failed (informational): {type(e).__name__}")
    for name, info in infos.items():
        arm = state["arms"][name]
        eqs = arm["eq"]
        ret = (eqs[-1]["eq"] / eqs[-2]["eq"] - 1.0) if len(eqs) >= 2 else None
        row = dict(date=d, arm=name, eq=info["roll"]["eq"], ret=ret,
                   lp_usd=info["settle"]["lp"], hedge_usd=info["settle"]["hedge"],
                   funding_usd=info["settle"]["fund"], rebal_cost_usd=info["roll"]["rebal_cost"],
                   rot_cost_usd=info["roll"]["rot_cost"], rotated=info["roll"]["rotated"],
                   V_total=info["roll"]["V_total"], margin_bal=info["roll"]["bal"],
                   need=info["roll"]["need"], coverage=info["roll"]["cov"],
                   coverage_pre=info["roll"]["cov_pre"])
        for a in POOLS_ALL:
            row[f"D_{a}"] = snap["pools"][a]["D"]
            row[f"N_{a}"] = info["roll"]["N"].get(a)
        state["rows"].append(row)
        if arm["kind"] != "none" and ret is not None and abs(ret) > ALERT["max_abs_daily_ret"]:
            state["alerts"].append(f"{d} {name}: |daily return| {ret:.3%} > {ALERT['max_abs_daily_ret']:.0%}")
        cov_pre = info["roll"]["cov_pre"]
        if cov_pre is not None and cov_pre < ALERT["min_coverage"]:
            state["alerts"].append(f"{d} {name}: margin coverage {cov_pre:.2f} < {ALERT['min_coverage']} before rotation")
    for a in POOLS_ALL:
        D = snap["pools"][a]["D"]
        if not (ALERT["delta_lo"] <= D <= ALERT["delta_hi"]):
            state["alerts"].append(f"{d} {a}: pool delta {D:.3f} outside [{ALERT['delta_lo']},{ALERT['delta_hi']}]")
        if abs(snap["pools"][a]["pv_recon_err"]) > ALERT["pv_recon_abs"]:
            state["alerts"].append(f"{d} {a}: pool-value reconstruction error {snap['pools'][a]['pv_recon_err']:.2%}")
    if snap["block_lag_s"] > ALERT["block_lag_s"]:
        state["alerts"].append(f"{d}: on-chain snapshot block lag {snap['block_lag_s']}s")
    lat = (dt.datetime.fromisoformat(snap["fetched_utc"]).timestamp() - snap["ts"]) / 60.0
    ee_all = ee_rate_for(params, POOLS_ALL)
    state["meta"].append(dict(date=d, fetched_utc=snap["fetched_utc"], latency_min=lat,
                              block=snap["block"], block_lag_s=snap["block_lag_s"],
                              funding_prints=nprints, live_diag=bool(live_diag), on_time=bool(on_time),
                              ee=ee_all, block_mismatch=bool(snap.get("block_mismatch")), fees_usd=fees))
    if on_time and lat > ALERT["snapshot_latency_min"]:
        state["alerts"].append(f"{d}: snapshot only available {lat:.0f} min after 00:00 UTC")
    if snap.get("block_mismatch"):
        state["alerts"].append(f"{d}: markets' OI snapshots reference different blocks; the ETH block was used for all")
    if nprints:
        odd = {k: v for k, v in nprints.items() if v != EXPECTED_FUNDING_PRINTS}
        if odd:
            state["alerts"].append(f"{d}: funding window has an unexpected number of prints {odd}")

    # order feasibility + live book diagnostics for the PRIMARY arm's orders. The order is the gap between the
    # ideal position and what is actually held; sub-minimum gaps are skipped and the residual is carried forward.
    prim = infos["primary"]["roll"]
    held_qty = state.setdefault("held_qty", {})
    for a in ARMS["primary"]["pools"]:
        sym_b = BINANCE[a]
        ref = snap["perp_open"][a]
        pos = prim["N"][a]
        tgt_qty = pos / ref
        delta_qty = tgt_qty - held_qty.get(a, 0.0)
        order = delta_qty * ref
        if abs(order) < 1e-9:
            continue
        side = "buy" if delta_qty > 0 else "sell"
        rec = dict(date=d, pool=a, order_usd=order, side=side, first_day=prev is None, position_usd=pos)
        fl = (filters or {}).get(sym_b)
        if fl and ref:
            step = fl["step"]
            qty = abs(delta_qty)
            qr = math.floor(qty / step + 1e-12) * step if step > 0 else qty
            executable = bool(qr >= fl["min_qty"] and qr * ref >= fl["min_notional"])
            if executable:
                held_qty[a] = held_qty.get(a, 0.0) + math.copysign(qr, delta_qty)
            rec["executable"] = executable
            rec["qty"] = qty
            rec["qty_rounded"] = qr
        held_usd = held_qty.get(a, 0.0) * ref
        resid = abs(pos - held_usd) if (fl and ref) else None
        rec["held_usd"] = held_usd if (fl and ref) else None
        rec["track_err_usd"] = resid
        rec["track_err_bp"] = (resid / abs(pos) * 1e4) if (resid is not None and abs(pos) > 0) else None
        if live_diag and rec.get("executable") is not False:
            size = (rec["qty_rounded"] * ref) if rec.get("executable") else abs(order)
            rec["live_book_attempted"] = True
            try:
                rec.update(book_diag(sym_b, size, side, ref))
                rec["modeled_slip_bp"] = SC["perp_slip_bp_per_1m"] * (CAPITAL / 1e6)
            except Exception as e:  # noqa: BLE001
                rec["book_error"] = f"{type(e).__name__}"
        state["exec"].append(rec)
    state["processed"].append(snap["ts"])
    state["prev_snap"] = snap


def finalize(state):
    ee_cache = {}
    for name, arm in state["arms"].items():
        ee = ee_rate_for(state["params"], arm["pools"])
        ee_cache[name] = ee
        vs = sum(arm["V"].values())
        if arm["kind"] == "none":
            liq = vs * (1.0 - ee)
        else:
            close = sum(abs(arm["prevN"][a]) for a in arm["pools"]) * unit_cost()
            liq = vs * (1.0 - ee) + arm["bal"] - close
        state["liquidation"][name] = dict(mark_to_market=arm["eq"][-1]["eq"],
                                          liquidation_value=liq,
                                          exit_cost=arm["eq"][-1]["eq"] - liq)
    state["finished"] = True


# ------------------------------------------------------------------ report
def series_stats(eq):
    e = np.array([x["eq"] for x in eq], dtype=float)
    r = e[1:] / e[:-1] - 1.0
    return e, r


def _cov_min(state):
    vals = []
    for a in state["arms"].values():
        if a["kind"] == "none":
            continue
        v = a.get("minpre_ratio")
        if v is None:
            v = a.get("minbal_ratio")
        if v is not None:
            vals.append(v)
    return min(vals) if vals else None


def health_checks(state):
    checks = []
    n = state["n_days"]
    got = len(state["processed"])
    checks.append(("All %d daily snapshots acquired with no gap" % (n + 1), got == n + 1,
                   f"{got} of {n + 1}"))
    gaps = [b - a for a, b in zip(state["processed"][:-1], state["processed"][1:])]
    checks.append(("Snapshots exactly 24h apart", (all(g == 86400 for g in gaps) if gaps else None),
                   f"gaps={sorted(set(gaps))}" if gaps else "needs at least two snapshots"))
    on = [m for m in state["meta"] if m.get("on_time")]
    miss = state.get("latency_misses", [])
    lat_name = f"Snapshots available within {ALERT['snapshot_latency_min']} min of 00:00 UTC when the run starts on time"
    if on or miss:
        worst = max((m["latency_min"] for m in on), default=0.0)
        checks.append((lat_name, worst <= ALERT["snapshot_latency_min"] and not miss,
                       f"worst {worst:.1f} min over {len(on)} on-time runs; {len(miss)} not available within the wait"))
    else:
        checks.append(("Snapshot latency", None, "no on-time run yet (late or backfilled runs are not a latency measure)"))
    bad_d = [a for a in state["alerts"] if "pool delta" in a]
    checks.append((f"Pool delta inside [{ALERT['delta_lo']},{ALERT['delta_hi']}] every pool-day", not bad_d,
                   f"{len(bad_d)} breaches"))
    bad_pv = [a for a in state["alerts"] if "reconstruction error" in a]
    checks.append((f"Pool-value reconstruction error <= {ALERT['pv_recon_abs']:.0%}", not bad_pv, f"{len(bad_pv)} breaches"))
    ex = state["exec"]
    if ex:
        first = [e for e in ex if e.get("first_day")]
        if first:
            nm = "Opening hedge orders executable under Binance lot size and min notional"
            if any(e.get("executable") is None for e in first):
                checks.append((nm, None, "exchange filters unavailable, feasibility not assessed"))
            else:
                checks.append((nm, all(e["executable"] is True for e in first), f"{len(first)} orders"))
        n_skip = sum(1 for e in ex if e.get("executable") is False)
        tr = [e["track_err_bp"] for e in ex if e.get("track_err_bp") is not None]
        unmeasured = [e for e in ex if e.get("track_err_bp") is None]
        if tr or unmeasured:
            nm = "Held hedge stays within 50 bp of target notional after lot-size and min-notional rules"
            if unmeasured:
                checks.append((nm, None, f"{len(unmeasured)} of {len(ex)} orders could not be measured (exchange filters unavailable)"))
            else:
                checks.append((nm, max(tr) <= 50.0,
                               f"max {max(tr):.1f} bp cumulative; {n_skip} of {len(ex)} daily orders below the executable "
                               f"minimum and skipped, residual carried forward"))
        live_ex = [e for e in ex if e.get("live_book_attempted")]
        if live_ex:
            book = [e for e in live_ex if "slip_bp" in e]
            nm = "Measured book-walk slippage <= 2 bp and book never exhausted"
            if len(book) < len(live_ex):
                checks.append((nm, False, f"book diagnostics missing for {len(live_ex) - len(book)} of {len(live_ex)} live orders"))
            else:
                sl = max(e["slip_bp"] for e in book)
                exh = any(e.get("book_exhausted") for e in book)
                checks.append((nm, sl <= 2.0 and not exh, f"max {sl:.2f} bp over {len(book)} orders"))
    cm = _cov_min(state)
    if cm is not None:
        checks.append((f"Margin coverage never below {ALERT['min_coverage']}x of target before any rotation",
                       cm >= ALERT["min_coverage"], f"min {cm:.3f}"))
    big = [a for a in state["alerts"] if "daily return" in a]
    checks.append((f"No arm daily return beyond +/-{ALERT['max_abs_daily_ret']:.0%}", not big, f"{len(big)} breaches"))
    return checks


def write_report(state, outdir):
    rows = pd.DataFrame(state["rows"])
    safe_write(os.path.join(outdir, "daily_log.csv"), lambda p: rows.to_csv(p, index=False))
    if state["exec"]:
        ex_df = pd.DataFrame(state["exec"])
        safe_write(os.path.join(outdir, "exec_log.csv"), lambda p: ex_df.to_csv(p, index=False))
    L = []
    L.append("PAPER TEST REPORT: Naive Full-Delta-Neutral GM-Pool LP")
    L.append(f"Window: {ts_to_date(state['processed'][0])} to {ts_to_date(state['processed'][-1])} "
             f"({len(state['processed']) - 1} settled days). Paper only, no orders placed.")
    L.append("")
    L.append("ARM RESULTS (capital $250,000; typical costs; bookkeeping mark-to-market)")
    hdr = (f"{'arm':10s} {'end equity':>12s} {'return':>8s} {'mean/day':>9s} {'sd/day':>8s} {'liq. value':>12s} "
           f"{'net vs $250k':>13s} {'rot.':>5s} {'min cov':>8s}")
    L.append(hdr)
    for name, arm in state["arms"].items():
        e, r = series_stats(arm["eq"])
        liq = state["liquidation"].get(name, {}).get("liquidation_value", float("nan"))
        mv = arm.get("minpre_ratio") if arm.get("minpre_ratio") is not None else arm.get("minbal_ratio")
        mc = "n/a" if (mv is None or arm["kind"] == "none") else f"{mv:.2f}"
        L.append(f"{name:10s} {e[-1]:12,.0f} {e[-1] / e[0] - 1:8.2%} {r.mean() * 1e4:8.1f}bp "
                 f"{r.std(ddof=1) * 1e4 if len(r) > 1 else float('nan'):7.1f}bp {liq:12,.0f} "
                 f"{liq - CAPITAL:+13,.0f} {arm['n_tx']:5d} {mc:>8s}")
    L.append("")
    L.append("Return is measured from the first snapshot, which is already after entry costs. 'net vs $250k' is the "
             "liquidation value less the $250,000 start, so it includes entry and exit costs; it also counts the "
             "final-day rebalance, a slightly conservative approximation. Min cov is the lowest margin coverage seen "
             "before any capital rotation.")
    L.append("")
    L.append("Backtest expectation for the self-funding primary ledger: mean +6.2 bp/day, "
             "sd 41 bp/day (7-day sd about 1.1%). Seven daily observations cannot distinguish an "
             "edge from noise; this test validates the PIPELINE, not the strategy.")
    L.append("")
    L.append("PIPELINE HEALTH CHECKS")
    for name, ok, det in health_checks(state):
        tag = "n/a " if ok is None else ("PASS" if ok else "FAIL")
        L.append(f"  [{tag}] {name}  ({det})")
    L.append("")
    if state["alerts"]:
        L.append("ALERTS RAISED")
        for a in state["alerts"]:
            L.append("  " + a)
    else:
        L.append("ALERTS RAISED: none")
    L.append("")
    L.append("PRIMARY ARM DAILY DETAIL (USD)")
    p = rows[rows["arm"] == "primary"]
    L.append(f"{'date':11s} {'equity':>10s} {'LP':>9s} {'hedge':>9s} {'funding':>8s} {'costs':>7s} {'cov':>6s} {'cov pre':>8s}  D(ETH,BTC,SOL)")
    for _, x in p.iterrows():
        L.append(f"{x['date']:11s} {x['eq']:10,.0f} {x['lp_usd']:9,.0f} {x['hedge_usd']:9,.0f} "
                 f"{x['funding_usd']:8,.1f} {x['rebal_cost_usd'] + x['rot_cost_usd']:7,.1f} {x['coverage']:6.2f} "
                 f"{(x['coverage_pre'] if 'coverage_pre' in x and pd.notna(x['coverage_pre']) else float('nan')):8.2f}  "
                 f"{x['D_ETH']:.3f},{x['D_BTC']:.3f},{x['D_SOL']:.3f}")
    if state["exec"]:
        book = [e for e in state["exec"] if "slip_bp" in e]
        if book:
            L.append("")
            L.append("EXECUTION REALISM (live book walk vs cost model)")
            L.append(f"  measured slippage: mean {np.mean([e['slip_bp'] for e in book]):.2f} bp, "
                     f"max {max(e['slip_bp'] for e in book):.2f} bp; modeled: "
                     f"{np.mean([e['modeled_slip_bp'] for e in book if 'modeled_slip_bp' in e]):.2f} bp")
            L.append(f"  mean half-spread {np.mean([e['half_spread_bp'] for e in book]):.2f} bp; "
                     f"mean price drift 00:00 open to check time {np.mean([abs(e['lag_drift_bp']) for e in book if e.get('lag_drift_bp') is not None]):.1f} bp (absolute)")
    def _w(p):
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
    safe_write(os.path.join(outdir, "report.txt"), _w)
    try:
        _chart(state, outdir)
    except Exception as e:  # noqa: BLE001
        log(f"WARNING: chart not written ({type(e).__name__}: {str(e)[:120]})")
    return "\n".join(L)


def _chart(state, outdir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.4, 3.8), dpi=150)
    styles = {"primary": ("black", "-", "o"), "const050": ("0.35", "--", "s"),
              "ethbtc": ("0.55", "-.", "^"), "unhedged": ("0.7", ":", "x")}
    labels = {"primary": "Primary: real-time delta, 3 pools", "const050": "Shadow: fixed 0.50 hedge, 3 pools",
              "ethbtc": "Shadow: real-time delta, ETH+BTC", "unhedged": "Reference: unhedged GM, 3 pools"}
    for name, arm in state["arms"].items():
        e = np.array([x["eq"] for x in arm["eq"]], dtype=float)
        c, ls, mk = styles[name]
        ax.plot(range(len(e)), (e / e[0] - 1.0) * 100.0, color=c, linestyle=ls, marker=mk, ms=4,
                lw=1.3, label=labels[name])
    dates = [x["date"] for x in state["arms"]["primary"]["eq"]]
    ax.set_xticks(range(len(dates)))
    ax.set_xticklabels([d[5:] for d in dates], rotation=0, fontsize=8)
    ax.set_xlabel("Snapshot date (UTC, month-day)")
    ax.set_ylabel("Equity change since first snapshot (%)")
    ax.set_title("Paper test equity, $250,000 per arm")
    ax.grid(True, color="0.85", lw=0.5)
    ax.legend(fontsize=7, frameon=False, loc="best")
    fig.tight_layout()
    safe_write(os.path.join(outdir, "paper_equity_chart.png"), lambda p: fig.savefig(p, facecolor="white", format="png"))
    plt.close(fig)


# ------------------------------------------------------------------ commands
def _acquire_lock(sdir):
    """OS-level lock on run.lock: it is released by the OS if the process is killed or crashes, so a stale
    lock can never block a retry. Returns the open descriptor (close it to release) or None if held."""
    path = os.path.join(sdir, "run.lock")
    try:
        fd = os.open(path, os.O_CREAT | os.O_RDWR)
    except OSError:
        return None
    try:
        os.lseek(fd, 0, os.SEEK_SET)
        if msvcrt is not None:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    try:
        os.lseek(fd, 1, os.SEEK_SET)
        os.write(fd, f"pid {os.getpid()} {utc_now().isoformat()}\n".encode())
    except OSError:
        pass
    return fd


def _emit_report(state, sdir):
    try:
        print(write_report(state, sdir))
    except Exception:  # noqa: BLE001
        import traceback
        log("WARNING: report generation failed; rerun `report` or the next `run` to retry\n" + traceback.format_exc())


def cmd_run(a):
    sdir = os.path.abspath(a.state_dir)
    os.makedirs(sdir, exist_ok=True)
    lock = _acquire_lock(sdir)
    if lock is None:
        log("another run is in progress (run.lock is held by a live process); exiting")
        return 0
    try:
        return _cmd_run_locked(a, sdir)
    finally:
        try:
            os.close(lock)
        except OSError:
            pass


def _cmd_run_locked(a, sdir):
    spath = os.path.join(sdir, "state.json")
    state = load_json(spath)
    if state is None:
        state = init_state(a.start, a.days)
        log(f"new paper test: start {state['test_start']}, {state['n_days']} settlement days, dir {sdir}")
    if state["finished"]:
        if not os.path.exists(os.path.join(sdir, "report.txt")):
            log("test finished but report.txt is missing; regenerating the report")
            _emit_report(state, sdir)
        else:
            log("test already finished; nothing to do")
        return 0
    start_ts = date_to_ts(state["test_start"])
    end_ts = start_ts + state["n_days"] * 86400
    now_ts = int(utc_now().timestamp())
    due_ts = (now_ts // 86400) * 86400
    nxt = start_ts if not state["processed"] else state["processed"][-1] + 86400
    target = min(due_ts, end_ts)
    if nxt > target:
        log(f"nothing due (next snapshot {ts_to_date(nxt)} 00:00 UTC)")
        return 0
    try:
        fresh = fetch_params()
        ee = ee_rate_for(fresh, POOLS_ALL)
        if EE_BOUNDS[0] <= ee <= EE_BOUNDS[1]:
            state["params"] = fresh
        else:
            msg = f"market params rejected: GM entry/exit cost {ee:.4%} outside {EE_BOUNDS}; kept the previous params"
            state["alerts"].append(f"{utc_now().strftime('%Y-%m-%d')}: {msg}")
            log(msg)
    except Exception as e:  # noqa: BLE001
        log(f"market param refresh failed ({type(e).__name__}); reusing stored params if any")
    if state["params"] is None:
        log("no usable market params; nothing was changed")
        return 2
    try:
        filters = fetch_filters()
        save_json(os.path.join(sdir, "exchange_filters.json"), filters)
    except Exception as e:  # noqa: BLE001
        filters = load_json(os.path.join(sdir, "exchange_filters.json"))
        log(f"exchange filter fetch failed ({type(e).__name__}); using stored filters")
    done_this_run = 0
    missing = False
    for ts in range(nxt, target + 1, 86400):
        if a.max_snapshots and done_this_run >= a.max_snapshots:
            log(f"stopping after {done_this_run} snapshot(s) (--max-snapshots)")
            break
        recent = (now_ts - ts) < 3 * 3600
        on_time = (now_ts - ts) <= ON_TIME_S
        live_diag = bool((recent or (a.force_live_diag and ts == target)) and not a.no_live_diag)
        wait = a.wait_min if recent else 0
        snap = acquire_snapshot(ts, wait)
        if snap is None:
            state["alerts"].append(f"{ts_to_date(ts)}: snapshot unavailable at run time")
            if on_time and ts_to_date(ts) not in state["latency_misses"]:
                state["latency_misses"].append(ts_to_date(ts))
            log(f"snapshot {ts_to_date(ts)} unavailable; will retry on the next run")
            missing = True
            break
        fund, nprints = None, None
        if state["prev_snap"] is not None:
            res = acquire_funding(state["prev_snap"]["ts"], ts, wait)
            if res is None:
                state["alerts"].append(f"{ts_to_date(ts)}: funding window incomplete at run time")
                log("funding window incomplete; will retry on the next run")
                missing = True
                break
            fund, nprints = res
        process_snapshot(state, snap, fund, nprints, state["params"], filters, live_diag, on_time)
        save_json(spath, state)
        done_this_run += 1
        e = state["arms"]["primary"]["eq"][-1]["eq"]
        log(f"processed {snap['date']}: primary equity ${e:,.0f}; "
            f"deltas ETH {snap['pools']['ETH']['D']:.3f} BTC {snap['pools']['BTC']['D']:.3f} SOL {snap['pools']['SOL']['D']:.3f}")
    if len(state["processed"]) == state["n_days"] + 1 and not state["finished"]:
        finalize(state)
        save_json(spath, state)
        log("test window complete; final report written")
    save_json(spath, state)
    if state["processed"]:
        if state["finished"]:
            _emit_report(state, sdir)
        else:
            try:
                _partial_outputs(state, sdir)
            except Exception as e:  # noqa: BLE001
                log(f"WARNING: partial outputs not written ({type(e).__name__}); state.json is intact")
    return 3 if missing else 0


def _partial_outputs(state, sdir):
    df = pd.DataFrame(state["rows"])
    safe_write(os.path.join(sdir, "daily_log.csv"), lambda p: df.to_csv(p, index=False))
    if state["exec"]:
        ex_df = pd.DataFrame(state["exec"])
        safe_write(os.path.join(sdir, "exec_log.csv"), lambda p: ex_df.to_csv(p, index=False))

    def _w(p):
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(state["alerts"]) + ("\n" if state["alerts"] else ""))
    safe_write(os.path.join(sdir, "alerts.log"), _w)


def cmd_report(a):
    sdir = os.path.abspath(a.state_dir)
    state = load_json(os.path.join(sdir, "state.json"))
    if state is None or len(state["processed"]) < 2:
        log("no settled days yet")
        return 1
    if not state["finished"]:
        finalize(state)
        state["finished"] = False
    print(write_report(state, sdir))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--state-dir", default=os.path.join(HERE, "live"))
    r.add_argument("--start", default="2026-09-21", help="opening snapshot date (00:00 UTC)")
    r.add_argument("--days", type=int, default=7, help="number of settlement days")
    r.add_argument("--wait-min", type=float, default=45.0, help="max minutes to wait for the newest snapshot")
    r.add_argument("--no-live-diag", action="store_true", help="skip live order-book diagnostics (backfill/dry run)")
    r.add_argument("--force-live-diag", action="store_true", help="test only: run book diagnostics on the newest snapshot even if it is old")
    r.add_argument("--max-snapshots", type=int, default=0, help="test only: process at most N snapshots per invocation")
    r.set_defaults(fn=cmd_run)
    p = sub.add_parser("report")
    p.add_argument("--state-dir", default=os.path.join(HERE, "live"))
    p.set_defaults(fn=cmd_report)
    a = ap.parse_args()
    sdir = os.path.abspath(a.state_dir)
    try:
        os.makedirs(sdir, exist_ok=True)
    except OSError:
        sys.exit(2)
    LOG_FILE["path"] = os.path.join(sdir, "run_log.txt")
    try:
        sys.exit(a.fn(a))
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        import traceback
        log("UNCAUGHT EXCEPTION\n" + traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
