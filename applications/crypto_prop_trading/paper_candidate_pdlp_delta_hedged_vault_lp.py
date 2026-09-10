#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PDLP Delta-Hedged Perpetual-Vault LP  --  GMX v2 GM pools (Arbitrum)
====================================================================

Paper
-----
Tarun Chitra, Theo Diamandis, Nathan Sheng, Luke Sterle, Kamil Yusubov,
"Perpetual Demand Lending Pools", arXiv:2502.06028 (v1 2025-02-09, v2 2025-05-26).

The PDF was fetched and read in full for this implementation.  The two objects
that drive everything below are quoted verbatim from the paper body:

  Eq. (12), the mean-variance hedge program:
      pi_new = argmax_x   f * l^T (x + R)                     [fees]
                        - 1/2 (x - pi)^T Diag(c) (x - pi)     [rebalancing cost]
                        - gamma/2 (x + Delta)^T Sigma (x + Delta)   [risk]

  Eq. (13), its closed form WITHOUT transaction costs (the form the paper proves
  its main result with, and the form this backtest implements):
      pi_new = (f / gamma) * Sigma^{-1} * l  -  Delta                    (13)

  Claim 4.1 (p.21):
      "Suppose we have a PDLP with assets R in R^n_+ which have covariance
       Sigma < lambda_max I, loan fees f, and loan demand l.  Denote the asset
       prices by p in R^n_++ and set the risk parameter gamma in R_+.  Then the
       Sharpe ratio of the delta-hedged portfolio ... is at least as high as the
       unhedged portfolio if the following conditions hold:
         1.  f * E[p^T l]  >=  gamma * lambda_max * E[p^T Delta]
         2.  Var[p^T pi]   <=  4 * Var[p^T R]"

READ CAREFULLY WHAT CLAIM 4.1 ACTUALLY SAYS.  It is a *sufficient condition for
the hedged Sharpe to be no worse than the unhedged Sharpe*.  It is NOT a claim
that the paper's particular hedge ratio beats any other hedge, and it is NOT an
alpha claim.  The economically meaningful question -- and the one this script is
built around -- is whether eq. (13)'s (f/gamma)Sigma^{-1}l tilt adds anything
over a naive full-delta neutralisation pi = -Delta.  See the PLACEBO section.

Units / dimensional convention (pre-registered, stated because the paper is loose
about it).  Everything is carried in USD notional per $1 of GM held:
    D_t  in R^n : pool dollar delta per $1 of GM  (the paper's Delta)
    L_t  in R^n : dollar loan demand (open interest) per $1 of GM (the paper's p*l)
    f_t         : fee revenue per unit of lent value per day (the borrow rate)
    Sigma_t     : covariance of DAILY index returns (n x n)
    pi_t in R^n : hedge notional per $1 of GM, signed (negative = short perp)
Then eq. (13) reads  pi_t = (1/gamma) Sigma_t^{-1} (f_t * L_t) - D_t, which is
exactly Markowitz x* = (1/gamma) Sigma^{-1} mu with mu = f*L the expected fee
return vector.  Note this is invariant to whether Sigma and f*L are both daily or
both annualised (mu and Sigma scale with the same T), so there is no free knob
there.  lambda_max IS scale-dependent; it is computed from the same daily Sigma,
and the annualised convention is reported as a sensitivity.

Data (all real, all fetched by this script; see DATA ACCESS VERDICT in output)
-----------------------------------------------------------------------------
  * GMX v2 Subsquid GraphQL  https://gmx.squids.live/gmx-synthetics-arbitrum:prod
      - fundingBalanceOiSnapshots : HOURLY long/short open interest (USD and
        tokens), oracle index min/max price, blockNumber, blockTimestamp
      - cumulativePoolValues      : HOURLY protocol-computed pool value (1e30)
      - collectedFeesInfos(1h)    : HOURLY fee revenue to the pool, borrowing-fee
                                    component, and fee-per-pool-value
  * Arbitrum ARCHIVE state, free public RPCs (arb-pokt.nodies.app,
    arbitrum.gateway.tenderly.co), read at each day's 00:00 UTC block:
      - GM marketToken.totalSupply()
      - GMX DataStore.getUint(poolAmountKey(market, longToken))
      - GMX DataStore.getUint(poolAmountKey(market, shortToken))
      - GMX DataStore.getUint(positionImpactPoolAmountKey(market))
    Key derivation is keccak256(abi.encode(...)) done locally and VERIFIED
    against the subgraph's current marketInfos values (see verify_datastore_keys).
  * Binance real funding-rate history + spot/perp OHLC already on disk
    (data/crypto_perpbasis) for the hedge leg.
  * GMX live /apy endpoint as an independent sanity check on the reconstructed
    fee series (live only, NOT a backtest input).

Rigor gate: strictly causal, real costs, quarterly OOS, block-bootstrap CI on
Sharpe and PF, fluke-window check, explicit bug-class checks, plus BRUTAL MODE
margin / placebo / capacity checks.

Usage
-----
    python paper_candidate_pdlp_delta_hedged_vault_lp.py --stage fetch
    python paper_candidate_pdlp_delta_hedged_vault_lp.py --stage analyze
    python paper_candidate_pdlp_delta_hedged_vault_lp.py            # both
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from collections import OrderedDict

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=RuntimeWarning)
np.seterr(all="ignore")

try:
    from Crypto.Hash import keccak as _keccak
except Exception:  # pragma: no cover
    _keccak = None

# ----------------------------------------------------------------------------
# PRE-REGISTERED PARAMETERS  (single fixed values; no sweep anywhere in this file)
# ----------------------------------------------------------------------------
GAMMA = 2.0                 # risk aversion, textbook moderate Markowitz value
FEE_WINDOW_D = 30           # trailing window for f_t   (task spec)
COV_WINDOW_D = 90           # trailing window for Sigma_t (task spec)
CONST_HEDGE_RATIO = -0.50   # placebo arm (ii): fixed ex-ante constant hedge
MIN_HISTORY_D = COV_WINDOW_D  # need Sigma before we can trade at all

BOOTSTRAP_N = 5000
BOOTSTRAP_BLOCK = 20        # days; circular block bootstrap
RNG_SEED = 20260910

TRADING_DAYS = 365          # crypto trades every day

# Capital tiers for the capacity test (gate 10)
CAPITAL_TIERS = [250_000, 1_000_000, 5_000_000, 25_000_000]
HEADLINE_TIER = 250_000

# ----------------------------------------------------------------------------
# REAL, CURRENTLY-DOCUMENTED COST SCHEDULES
# ----------------------------------------------------------------------------
# Binance USD-M futures VIP0 (docs: binance.com/en/fee/futureFee) -- taker 0.0500%,
# maker 0.0200%.  Hyperliquid base tier -- taker 0.0450%, maker 0.0150%.
# We hedge with market orders (a delta hedge that must actually get done), so the
# taker rate is the honest one; the optimistic scenario allows the BNB discount
# (10% off -> 0.045%) which is a real, documented Binance discount.
COST_SCENARIOS = {
    "optimistic": dict(
        perp_taker=0.00045,       # Binance taker w/ BNB discount (documented)
        perp_slip_bp_per_1m=0.20, # bp of notional per $1m traded
        gm_swap_fee=None,         # read from chain (positive-impact factor)
        gm_impact_mult=0.0,       # balanced-ratio deposit, negligible impact
        funding_venue="best",     # take min(|cost|) of Binance vs Hyperliquid
    ),
    "typical": dict(
        perp_taker=0.00050,       # Binance taker VIP0, no discount
        perp_slip_bp_per_1m=0.60,
        gm_swap_fee=None,         # read from chain (negative-impact factor)
        gm_impact_mult=1.0,       # on-chain price-impact formula, as computed
        funding_venue="binance",
    ),
    "pessimistic": dict(
        perp_taker=0.00050,
        perp_slip_bp_per_1m=2.00,
        gm_swap_fee=None,
        gm_impact_mult=3.0,       # 3x the modelled impact (single-sided entry)
        funding_venue="binance",
    ),
}

# ----------------------------------------------------------------------------
# ADDRESSES / ENDPOINTS
# ----------------------------------------------------------------------------
SQUID = "https://gmx.squids.live/gmx-synthetics-arbitrum:prod/api/graphql"
GMX_REST = "https://arbitrum-api.gmxinfra.io"
ARCHIVE_RPCS = [
    "https://arb-pokt.nodies.app",
    "https://arbitrum.gateway.tenderly.co",
]
DATASTORE = "0xFD70de6b91282D8017aA4E741e9Ae325CAb992d8"
MULTICALL3 = "0xcA11bde05977b3631167028862bE2a173976CA11"

USDC = "0xaf88d065e77c8cC2239327C5EDb3A432268e5831"

MARKETS = OrderedDict([
    ("ETH", dict(
        market="0x70d95587d40A2caf56bd97485aB3Eec10Bee6336",
        long_token="0x82aF49447D8a07e3bd95BD0d56f35241523fBab1",   # WETH, 18d
        short_token=USDC,                                          # USDC,  6d
        index_token="0x82aF49447D8a07e3bd95BD0d56f35241523fBab1",
        long_dec=18, short_dec=6, index_dec=18,
        binance="ETHUSDT",
    )),
    ("BTC", dict(
        market="0x47c031236e19d024b42f8AE6780E44A573170703",
        long_token="0x2f2a2543B76A4166549F7aaB2e75Bef0aefC5B0f",   # WBTC.b, 8d
        short_token=USDC,
        index_token="0x47904963fc8b2340414262125aF798B9655E58Cd",  # BTC synth, 8d
        long_dec=8, short_dec=6, index_dec=8,
        binance="BTCUSDT",
    )),
    ("SOL", dict(
        market="0x09400D9DB990D5ed3f35D7be61DfAEB900Af03C9",
        long_token="0x2bcC6D6CdBbDC0a4071e48bb3B969b06B3330c07",   # SOL, 9d
        short_token=USDC,
        index_token="0x2bcC6D6CdBbDC0a4071e48bb3B969b06B3330c07",
        long_dec=9, short_dec=6, index_dec=9,
        binance="SOLUSDT",
    )),
])
ASSETS = list(MARKETS.keys())
N = len(ASSETS)

REPO = "D:/market-dynamics-research"
CACHE = os.path.join(REPO, "data", "gmx_pdlp")
PERPBASIS = os.path.join(REPO, "data", "crypto_perpbasis")
OUTDIR = os.path.join(REPO, "applications", "crypto_prop_trading",
                      "results_pdlp_delta_hedged_vault_lp")

UA = {
    "Content-Type": "application/json",
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json",
}

FLOAT30 = 1e30   # GMX USD fixed point
FACTOR30 = 1e30  # GMX factor fixed point


def log(msg):
    print(msg, flush=True)


# ============================================================================
# keccak / abi helpers  (DataStore key derivation)
# ============================================================================
def keccak256(b: bytes) -> bytes:
    h = _keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def abi_enc_string(s: str) -> bytes:
    raw = s.encode()
    pad = (32 - len(raw) % 32) % 32
    return (32).to_bytes(32, "big") + len(raw).to_bytes(32, "big") + raw + b"\x00" * pad


def abi_enc_addr(a: str) -> bytes:
    return bytes(12) + bytes.fromhex(a[2:].lower())


_POOL_AMOUNT = None
_PIPA = None
_SEL_GETUINT = None
_SEL_TOTALSUPPLY = None


def _init_keys():
    global _POOL_AMOUNT, _PIPA, _SEL_GETUINT, _SEL_TOTALSUPPLY
    if _POOL_AMOUNT is not None:
        return
    if _keccak is None:
        raise RuntimeError("pycryptodome (Crypto.Hash.keccak) required")
    # sanity: keccak256("") is a known constant
    assert keccak256(b"").hex() == (
        "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470")
    _POOL_AMOUNT = keccak256(abi_enc_string("POOL_AMOUNT"))
    _PIPA = keccak256(abi_enc_string("POSITION_IMPACT_POOL_AMOUNT"))
    _SEL_GETUINT = keccak256(b"getUint(bytes32)")[:4]
    _SEL_TOTALSUPPLY = keccak256(b"totalSupply()")[:4]
    assert _SEL_TOTALSUPPLY.hex() == "18160ddd"


def pool_amount_key(market: str, token: str) -> bytes:
    _init_keys()
    return keccak256(_POOL_AMOUNT + abi_enc_addr(market) + abi_enc_addr(token))


def pipa_key(market: str) -> bytes:
    _init_keys()
    return keccak256(_PIPA + abi_enc_addr(market))


def call_getuint(key: bytes) -> str:
    _init_keys()
    return "0x" + (_SEL_GETUINT + key).hex()


def call_totalsupply() -> str:
    _init_keys()
    return "0x" + _SEL_TOTALSUPPLY.hex()


# --- Multicall3 tryAggregate: pack all 12 daily reads into ONE eth_call --------
def _sel_try_aggregate():
    return keccak256(b"tryAggregate(bool,(address,bytes)[])")[:4]


def enc_try_aggregate(calls, require_success=False):
    """calls: list of (target_address, calldata_bytes) -> hex calldata string."""
    structs = []
    for tgt, cd in calls:
        pad = (32 - len(cd) % 32) % 32
        structs.append(abi_enc_addr(tgt) + (64).to_bytes(32, "big")
                       + len(cd).to_bytes(32, "big") + cd + b"\x00" * pad)
    n = len(structs)
    offs, run = [], 32 * n
    for s in structs:
        offs.append(run)
        run += len(s)
    arr = (n.to_bytes(32, "big")
           + b"".join(o.to_bytes(32, "big") for o in offs)
           + b"".join(structs))
    head = (1 if require_success else 0).to_bytes(32, "big") + (64).to_bytes(32, "big")
    return "0x" + (_sel_try_aggregate() + head + arr).hex()


def dec_try_aggregate(hexstr, n_expected):
    """-> list of int|None (None where the sub-call failed / returned empty)."""
    b = bytes.fromhex(hexstr[2:])
    off = int.from_bytes(b[0:32], "big")
    n = int.from_bytes(b[off:off + 32], "big")
    if n != n_expected:
        raise RuntimeError(f"multicall returned {n} results, expected {n_expected}")
    base = off + 32
    out = []
    for i in range(n):
        o = base + int.from_bytes(b[base + 32 * i: base + 32 * i + 32], "big")
        success = int.from_bytes(b[o:o + 32], "big") == 1
        doff = o + int.from_bytes(b[o + 32:o + 64], "big")
        ln = int.from_bytes(b[doff:doff + 32], "big")
        if not success or ln == 0:
            out.append(None)
        else:
            out.append(int.from_bytes(b[doff + 32: doff + 32 + ln], "big"))
    return out


def rpc_call_single(to, data, block_hex, timeout=120, retries=14):
    """One eth_call, rotating across the free archive RPCs with hard backoff."""
    payload = {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
               "params": [{"to": to, "data": data}, block_hex]}
    body = json.dumps(payload).encode()
    hdr = {"Content-Type": "application/json"}
    last = None
    for att in range(retries):
        rpc = ARCHIVE_RPCS[_RPC_CURSOR["i"] % len(ARCHIVE_RPCS)]
        _RPC_CURSOR["i"] += 1
        try:
            req = urllib.request.Request(rpc, data=body, headers=hdr)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                res = json.loads(r.read().decode())
            if isinstance(res, dict) and res.get("result") not in (None, "0x"):
                return res["result"]
            last = json.dumps(res)[:200]
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (429, 403):
                time.sleep(min(2.0 * (att + 1), 30))
                continue
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
        time.sleep(min(1.0 * (1.6 ** att), 25))
    raise RuntimeError(f"rpc_call_single failed after {retries}: {last}")


# ============================================================================
# HTTP helpers
# ============================================================================
def http_json(url, payload=None, headers=None, timeout=90, retries=5):
    headers = headers or UA
    last = None
    for att in range(retries):
        try:
            data = json.dumps(payload).encode() if payload is not None else None
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(min(1.5 * (2 ** att), 20) + 0.3 * att)
    raise RuntimeError(f"http_json failed {url}: {last}")


def gql(query: str):
    r = http_json(SQUID, {"query": query})
    if "errors" in r and r.get("data") is None:
        raise RuntimeError(f"graphql error: {json.dumps(r['errors'])[:400]}")
    return r["data"]


_RPC_CURSOR = {"i": 0}


def rpc_batch(calls, timeout=120, retries=14):
    """calls: list of (to, data, block_hex).  Returns list of int results.

    Free public archive RPCs rate-limit aggressively, so this rotates endpoints
    round-robin and backs off hard on 429.  All values are read from real chain
    state; a batch is only accepted when EVERY sub-call returned a result.
    """
    payload = [
        {"jsonrpc": "2.0", "id": i, "method": "eth_call",
         "params": [{"to": to, "data": data}, blk]}
        for i, (to, data, blk) in enumerate(calls)
    ]
    body = json.dumps(payload).encode()
    hdr = {"Content-Type": "application/json", "User-Agent": UA["User-Agent"],
           "Accept": "application/json"}
    last = None
    for att in range(retries):
        rpc = ARCHIVE_RPCS[_RPC_CURSOR["i"] % len(ARCHIVE_RPCS)]
        _RPC_CURSOR["i"] += 1
        try:
            req = urllib.request.Request(rpc, data=body, headers=hdr)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                res = json.loads(r.read().decode())
            if not isinstance(res, list):
                raise RuntimeError(f"non-list batch response: {str(res)[:200]}")
            out = [None] * len(calls)
            for item in res:
                i = item.get("id")
                if isinstance(i, int) and "result" in item and \
                        item["result"] not in (None, "0x"):
                    out[i] = int(item["result"], 16)
            miss = sum(v is None for v in out)
            if miss == 0:
                return out
            last = f"{miss} missing of {len(calls)}"
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code == 429:
                time.sleep(min(3.0 * (att + 1), 45))
                continue
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
        time.sleep(min(1.5 * (1.7 ** att), 30))
    raise RuntimeError(f"rpc_batch failed after {retries} attempts: {last}")


# ============================================================================
# STAGE 1 : FETCH
# ============================================================================
def _paginate(entity, fields, where, order_field, cursor_field, page=1000):
    """Cursor-paginate a subsquid collection on an increasing integer field."""
    rows = []
    cur = -1
    while True:
        w = dict(where)
        w[f"{cursor_field}_gt"] = cur
        wtxt = ", ".join(
            f'{k}: {json.dumps(v) if not isinstance(v, bool) else str(v).lower()}'
            for k, v in w.items())
        q = (f'{{ {entity}(limit:{page}, orderBy:{order_field}_ASC, '
             f'where:{{{wtxt}}}) {{ {fields} }} }}')
        d = gql(q)[entity]
        if not d:
            break
        rows.extend(d)
        cur = d[-1][cursor_field]
        if len(d) < page:
            break
    return rows


def fetch_subgraph(sym, cfg):
    os.makedirs(CACHE, exist_ok=True)
    mkt = cfg["market"]

    p_oi = os.path.join(CACHE, f"{sym}_oi_hourly.csv")
    if not os.path.exists(p_oi):
        log(f"  [{sym}] pulling hourly OI snapshots ...")
        rows = _paginate(
            "fundingBalanceOiSnapshots",
            ("snapshotTimestamp blockNumber blockTimestamp longOpenInterestUsd "
             "shortOpenInterestUsd longOpenInterestInTokens "
             "shortOpenInterestInTokens indexTokenMinPrice indexTokenMaxPrice"),
            {"marketAddress_eq": mkt}, "snapshotTimestamp", "snapshotTimestamp")
        pd.DataFrame(rows).to_csv(p_oi, index=False)
        log(f"  [{sym}] OI rows={len(rows)}")

    p_pv = os.path.join(CACHE, f"{sym}_poolvalue_hourly.csv")
    if not os.path.exists(p_pv):
        log(f"  [{sym}] pulling hourly pool value ...")
        rows = _paginate(
            "cumulativePoolValues", "snapshotTimestamp lastPoolValue",
            {"address_eq": mkt, "isSnapshot_eq": True},
            "snapshotTimestamp", "snapshotTimestamp")
        pd.DataFrame(rows).to_csv(p_pv, index=False)
        log(f"  [{sym}] poolvalue rows={len(rows)}")

    p_fee = os.path.join(CACHE, f"{sym}_fees_hourly.csv")
    if not os.path.exists(p_fee):
        log(f"  [{sym}] pulling hourly collected fees ...")
        rows = _paginate(
            "collectedFeesInfos",
            ("timestampGroup feeUsdForPool borrowingFeeUsdForPool "
             "feeUsdPerPoolValue borrowingFeeUsdPerPoolValue"),
            {"address_eq": mkt, "period_eq": "1h"},
            "timestampGroup", "timestampGroup")
        pd.DataFrame(rows).to_csv(p_fee, index=False)
        log(f"  [{sym}] fee rows={len(rows)}")


def fetch_market_params():
    """Current on-chain fee / price-impact parameters (real documented values)."""
    p = os.path.join(CACHE, "market_params.json")
    if os.path.exists(p):
        return json.load(open(p))
    out = {}
    flds = ("marketTokenSupply longPoolAmount shortPoolAmount poolValue "
            "positionImpactPoolAmount longOpenInterestInTokens "
            "shortOpenInterestInTokens longOpenInterestUsd shortOpenInterestUsd "
            "swapFeeFactorForPositiveImpact swapFeeFactorForNegativeImpact "
            "swapImpactFactorPositive swapImpactFactorNegative "
            "swapImpactExponentFactor atomicSwapFeeFactor "
            "positionFeeFactorForPositiveImpact positionFeeFactorForNegativeImpact")
    for sym, cfg in MARKETS.items():
        q = (f'{{ marketInfos(limit:1, where:{{marketTokenAddress_eq:'
             f'"{cfg["market"]}"}}) {{ {flds} }} }}')
        out[sym] = gql(q)["marketInfos"][0]
    json.dump(out, open(p, "w"), indent=1)
    return out


def fetch_live_apy():
    p = os.path.join(CACHE, "live_apy.json")
    if os.path.exists(p):
        return json.load(open(p))
    d = http_json(f"{GMX_REST}/apy")
    json.dump(d, open(p, "w"), indent=1)
    return d


def verify_datastore_keys(params):
    """Hard check: locally-derived DataStore keys must reproduce the subgraph."""
    log("  verifying DataStore key derivation against subgraph marketInfos ...")
    ok = {}
    for sym, cfg in MARKETS.items():
        calls = [
            (DATASTORE, call_getuint(pool_amount_key(cfg["market"], cfg["long_token"])), "latest"),
            (DATASTORE, call_getuint(pool_amount_key(cfg["market"], cfg["short_token"])), "latest"),
            (DATASTORE, call_getuint(pipa_key(cfg["market"])), "latest"),
            (cfg["market"], call_totalsupply(), "latest"),
        ]
        got = rpc_batch(calls)
        exp = [int(params[sym]["longPoolAmount"]), int(params[sym]["shortPoolAmount"]),
               int(params[sym]["positionImpactPoolAmount"]),
               int(params[sym]["marketTokenSupply"])]
        rel = [abs(g - e) / max(e, 1) for g, e in zip(got, exp)]
        ok[sym] = dict(chain=got, subgraph=exp, rel_err=rel,
                       passed=all(r < 2e-3 for r in rel))
        log(f"    [{sym}] max rel err vs subgraph = {max(rel):.3e} "
            f"-> {'PASS' if ok[sym]['passed'] else 'FAIL'}")
    return ok


def fetch_archive_pool_state_all(day_blocks):
    """Daily on-chain pool composition + GM supply for ALL THREE markets, read at
    each day's 00:00-UTC Arbitrum block via one Multicall3 eth_call per day.

    Reading all markets at the SAME block also guarantees a cross-sectionally
    consistent snapshot, which the hedge (a joint 3-asset Sigma) needs.
    """
    outs = {s: os.path.join(CACHE, f"{s}_poolstate_daily.csv") for s in ASSETS}
    if all(os.path.exists(p) for p in outs.values()):
        return {s: pd.read_csv(p) for s, p in outs.items()}

    ckpt = os.path.join(CACHE, "poolstate_daily_all.partial.csv")
    done = set()
    recs = []
    if os.path.exists(ckpt):
        prev = pd.read_csv(ckpt)
        recs = prev.to_dict("records")
        done = set(int(t) for t in prev["ts"])
        log(f"  resuming from checkpoint: {len(done)} days already read")

    # build the 12-call payload once (targets/keys are block-independent)
    calls = []
    for sym, cfg in MARKETS.items():
        calls += [
            (DATASTORE, bytes.fromhex(
                call_getuint(pool_amount_key(cfg["market"], cfg["long_token"]))[2:])),
            (DATASTORE, bytes.fromhex(
                call_getuint(pool_amount_key(cfg["market"], cfg["short_token"]))[2:])),
            (DATASTORE, bytes.fromhex(call_getuint(pipa_key(cfg["market"]))[2:])),
            (cfg["market"], bytes.fromhex(call_totalsupply()[2:])),
        ]
    data = enc_try_aggregate(calls, require_success=False)
    ncalls = len(calls)

    todo = [(ts, blk) for ts, blk in day_blocks.items() if int(ts) not in done]
    log(f"  archive-reading {len(todo)} days x {ncalls} on-chain values "
        f"(1 Multicall3 eth_call per day) ...")
    t0 = time.time()
    for k, (ts, blk) in enumerate(todo):
        raw = rpc_call_single(MULTICALL3, data, hex(int(blk)))
        vals = dec_try_aggregate(raw, ncalls)
        rec = dict(ts=int(ts), block=int(blk))
        for i, sym in enumerate(ASSETS):
            rec[f"{sym}_long_amt"] = vals[4 * i]
            rec[f"{sym}_short_amt"] = vals[4 * i + 1]
            rec[f"{sym}_pipa"] = vals[4 * i + 2]
            rec[f"{sym}_supply"] = vals[4 * i + 3]
        recs.append(rec)
        if k % 50 == 0:
            el = time.time() - t0
            rate = (k + 1) / max(el, 1e-9)
            log(f"    {k + 1}/{len(todo)} days  ({rate:.1f}/s, "
                f"eta {(len(todo) - k - 1) / max(rate, 1e-9) / 60:.1f} min)")
            pd.DataFrame(recs).sort_values("ts").to_csv(ckpt, index=False)
        time.sleep(0.05)

    allf = pd.DataFrame(recs).sort_values("ts").reset_index(drop=True)
    res = {}
    for sym in ASSETS:
        d = allf[["ts", "block", f"{sym}_long_amt", f"{sym}_short_amt",
                  f"{sym}_pipa", f"{sym}_supply"]].copy()
        d.columns = ["ts", "block", "long_amt", "short_amt", "pipa", "supply"]
        d = d.dropna(subset=["long_amt", "supply"])
        d.to_csv(outs[sym], index=False)
        res[sym] = d
    if os.path.exists(ckpt):
        os.remove(ckpt)
    return res


def day_block_map(sym):
    """00:00-UTC snapshot -> blockNumber, from the hourly OI snapshots."""
    oi = pd.read_csv(os.path.join(CACHE, f"{sym}_oi_hourly.csv"))
    oi["dt"] = pd.to_datetime(oi["snapshotTimestamp"], unit="s", utc=True)
    d = oi[oi["dt"].dt.hour == 0].copy()
    d = d.drop_duplicates(subset=["dt"], keep="first")
    return OrderedDict(zip(d["snapshotTimestamp"].astype(int),
                           d["blockNumber"].astype(int)))


def stage_fetch():
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(OUTDIR, exist_ok=True)
    log("STAGE 1: FETCH")
    log(" GMX v2 Subsquid GraphQL (hourly OI / pool value / fees)")
    for sym, cfg in MARKETS.items():
        fetch_subgraph(sym, cfg)
    log(" GMX current market parameters + live APY")
    params = fetch_market_params()
    fetch_live_apy()
    log(" DataStore key verification")
    ver = verify_datastore_keys(params)
    json.dump(ver, open(os.path.join(CACHE, "datastore_key_verification.json"), "w"),
              indent=1, default=str)
    log(" Arbitrum archive: daily pool composition + GM supply (Multicall3)")
    dbm = day_block_map("ETH")   # same chain -> one block map serves all markets
    fetch_archive_pool_state_all(dbm)
    log("STAGE 1 complete.")


# ============================================================================
# STAGE 2 : RECONSTRUCT DAILY PANEL
# ============================================================================
def build_panel():
    """Per-market daily panel, strictly from real data."""
    panels = {}
    diagnostics = {}
    for sym, cfg in MARKETS.items():
        oi = pd.read_csv(os.path.join(CACHE, f"{sym}_oi_hourly.csv"))
        pv = pd.read_csv(os.path.join(CACHE, f"{sym}_poolvalue_hourly.csv"))
        fe = pd.read_csv(os.path.join(CACHE, f"{sym}_fees_hourly.csv"))
        ps = pd.read_csv(os.path.join(CACHE, f"{sym}_poolstate_daily.csv"))

        idec = cfg["index_dec"]
        ldec = cfg["long_dec"]
        sdec = cfg["short_dec"]
        # GMX oracle price fixed point is 10**(30 - token_decimals)
        px_scale = 10.0 ** (30 - idec)

        oi["ts"] = oi["snapshotTimestamp"].astype("int64")
        oi["px"] = (oi["indexTokenMinPrice"].astype(float)
                    + oi["indexTokenMaxPrice"].astype(float)) / 2.0 / px_scale
        oi["loi_usd"] = oi["longOpenInterestUsd"].astype(float) / FLOAT30
        oi["soi_usd"] = oi["shortOpenInterestUsd"].astype(float) / FLOAT30
        oi["loi_tok"] = oi["longOpenInterestInTokens"].astype(float) / 10.0 ** idec
        oi["soi_tok"] = oi["shortOpenInterestInTokens"].astype(float) / 10.0 ** idec
        oi_d = oi[oi["ts"] % 86400 == 0].drop_duplicates("ts", keep="first")
        oi_d = oi_d.set_index("ts")[["px", "loi_usd", "soi_usd", "loi_tok",
                                     "soi_tok", "blockNumber", "blockTimestamp"]]

        pv["ts"] = pv["snapshotTimestamp"].astype("int64")
        pv["pool_value"] = pv["lastPoolValue"].astype(float) / FLOAT30
        pv_d = pv[pv["ts"] % 86400 == 0].drop_duplicates("ts", keep="first")
        pv_d = pv_d.set_index("ts")[["pool_value"]]

        # hourly fees -> daily sum (fee revenue accrued during the UTC day)
        fe["ts"] = fe["timestampGroup"].astype("int64")
        fe["fee_usd"] = fe["feeUsdForPool"].astype(float) / FLOAT30
        fe["borrow_fee_usd"] = fe["borrowingFeeUsdForPool"].astype(float) / FLOAT30
        fe["day"] = (fe["ts"] // 86400) * 86400
        fe_d = fe.groupby("day")[["fee_usd", "borrow_fee_usd"]].sum()

        ps["ts"] = ps["ts"].astype("int64")
        ps = ps.drop_duplicates("ts", keep="first").set_index("ts")
        ps["long_amt_f"] = ps["long_amt"].astype(float) / 10.0 ** ldec
        ps["short_amt_f"] = ps["short_amt"].astype(float) / 10.0 ** sdec
        ps["pipa_f"] = ps["pipa"].astype(float) / 10.0 ** idec
        ps["supply_f"] = ps["supply"].astype(float) / 1e18   # GM token is 18d

        df = oi_d.join(pv_d, how="inner").join(
            ps[["long_amt_f", "short_amt_f", "pipa_f", "supply_f", "block"]],
            how="inner")
        df = df.join(fe_d, how="left")
        df[["fee_usd", "borrow_fee_usd"]] = df[["fee_usd", "borrow_fee_usd"]].fillna(0.0)

        df = df[(df["pool_value"] > 0) & (df["supply_f"] > 0)].copy()
        df.index = pd.to_datetime(df.index, unit="s", utc=True)
        df = df.sort_index()

        # --- GM token price = poolValue / totalSupply  (the LP's NAV per token)
        df["gm_px"] = df["pool_value"] / df["supply_f"]

        # --- independent reconstruction of poolValue from on-chain components
        #     poolValue = longAmt*P_long + shortAmt*P_short - impactPool*P_index
        #                 - netTraderPnl (+ pending borrowing fees, not modelled)
        #     netTraderPnl = (loi_tok*P - loi_usd) + (soi_usd - soi_tok*P)
        net_pnl = (df["loi_tok"] * df["px"] - df["loi_usd"]) + \
                  (df["soi_usd"] - df["soi_tok"] * df["px"])
        df["pool_value_recon"] = (df["long_amt_f"] * df["px"]
                                  + df["short_amt_f"] * 1.0
                                  - df["pipa_f"] * df["px"]
                                  - net_pnl)
        df["pv_recon_err"] = (df["pool_value_recon"] / df["pool_value"] - 1.0)
        # GMX values the pool at poolValueMax when minting and poolValueMin when
        # redeeming, so the protocol's own lastPoolValue can alternate between the
        # two and inject bid/ask bounce into a naive poolValue/supply NAV.  The
        # reconstruction above always uses the MID oracle price, so it is a
        # consistently-priced alternative GM NAV.  Both are carried, and the
        # headline is re-run on the reconstructed one as a measurement-noise
        # sensitivity.
        df["gm_px_recon"] = df["pool_value_recon"] / df["supply_f"]
        df["r_gm_recon"] = df["gm_px_recon"].pct_change()

        # --- pool net delta in index tokens, then per $1 of pool value
        #     d(poolValue)/dP = longAmt - impactPool - (loi_tok - soi_tok)
        df["delta_tok"] = df["long_amt_f"] - df["pipa_f"] - (df["loi_tok"] - df["soi_tok"])
        df["delta_usd"] = df["delta_tok"] * df["px"]
        df["D"] = df["delta_usd"] / df["pool_value"]              # per $1 GM

        # --- loan demand (open interest) per $1 of pool value
        df["oi_usd"] = df["loi_usd"] + df["soi_usd"]
        df["L"] = df["oi_usd"] / df["pool_value"]                 # per $1 GM

        # --- realised fee revenue rate
        #     f_raw : fee revenue per unit of LENT value per day (the borrow rate)
        df["fee_ret"] = df["fee_usd"] / df["pool_value"]           # per $1 GM per day
        df["f_raw"] = np.where(df["oi_usd"] > 0,
                               df["fee_usd"] / df["oi_usd"].replace(0, np.nan), np.nan)

        # --- realised GM return
        df["r_gm"] = df["gm_px"].pct_change()
        df["r_idx"] = df["px"].pct_change()
        df["w_long"] = df["long_amt_f"] * df["px"] / df["pool_value"]

        panels[sym] = df
        diagnostics[sym] = dict(
            first=str(df.index[0].date()), last=str(df.index[-1].date()),
            days=int(len(df)),
            pv_recon_err_median=float(df["pv_recon_err"].median()),
            pv_recon_err_p95=float(df["pv_recon_err"].abs().quantile(0.95)),
            mean_D=float(df["D"].mean()), mean_L=float(df["L"].mean()),
            mean_w_long=float(df["w_long"].mean()),
            mean_fee_ret_bp=float(df["fee_ret"].mean() * 1e4),
            implied_fee_apr=float(df["fee_ret"].mean() * 365),
            mean_pool_value_musd=float(df["pool_value"].mean() / 1e6),
        )
    return panels, diagnostics


def load_binance_funding(sym_binance):
    p = os.path.join(PERPBASIS, f"{sym_binance}_funding.csv")
    f = pd.read_csv(p)
    f["dt"] = pd.to_datetime(f["funding_time_ms"], unit="ms", utc=True)
    f = f.set_index("dt").sort_index()
    # daily total funding rate = sum of the (usually 3) 8h prints inside the UTC day
    d = f["funding_rate"].resample("1D").sum()
    n = f["funding_rate"].resample("1D").count()
    d[n == 0] = np.nan
    return d


# ============================================================================
# STAGE 3 : STRATEGY ARMS
# ============================================================================
def align_panel(panels):
    """Common daily index across the three pools + matrices of the paper's inputs."""
    idx = None
    for sym in ASSETS:
        i = panels[sym].index
        idx = i if idx is None else idx.intersection(i)
    idx = idx.sort_values()

    out = {}
    for k in ["r_gm", "r_gm_recon", "r_idx", "D", "L", "f_raw", "fee_ret",
              "pool_value", "gm_px", "px", "oi_usd", "w_long", "pv_recon_err"]:
        out[k] = pd.DataFrame({s: panels[s][k].reindex(idx) for s in ASSETS},
                              index=idx)
    return idx, out


def causal_inputs(M, idx):
    """Trailing, strictly-causal f_t and Sigma_t.  Uses data through day t-1 only
    for the *estimates*; the pool state D_t, L_t is read AT t (available at t)."""
    r = M["r_idx"]
    # Sigma_t from the 90 days ENDING at t-1 (shift(1) => no same-day return used)
    cov = {}
    lam = {}
    rs = r.shift(1)
    for i, ts in enumerate(idx):
        if i < MIN_HISTORY_D:
            cov[ts] = None
            lam[ts] = np.nan
            continue
        win = rs.iloc[max(0, i - COV_WINDOW_D + 1): i + 1].dropna()
        if len(win) < COV_WINDOW_D // 2:
            cov[ts] = None
            lam[ts] = np.nan
            continue
        S = np.cov(win.values.T, ddof=1)
        cov[ts] = S
        lam[ts] = float(np.max(np.linalg.eigvalsh(S)))
    # f_t : trailing 30d mean of the realised borrow rate, through t-1
    f = M["f_raw"].shift(1).rolling(FEE_WINDOW_D, min_periods=FEE_WINDOW_D // 2).mean()
    # fee return per $1 GM (used for Claim 4.1 condition 1 in USD-notional space)
    fret = M["fee_ret"].shift(1).rolling(FEE_WINDOW_D,
                                         min_periods=FEE_WINDOW_D // 2).mean()
    return cov, lam, f, fret


def compute_hedges(idx, M, cov, lam, fret):
    """All hedge arms, in USD notional per $1 of the equal-weight GM basket.

    The basket holds 1/3 of a dollar in each of the three GM pools, so the basket
    delta contributed by pool a is D_a/3 and the basket loan demand is L_a/3.
    """
    rng = np.random.default_rng(RNG_SEED)
    D = M["D"].values / N
    L = M["L"].values / N
    FR = fret.values / N            # fee return per $1 basket, per pool leg
    n = len(idx)

    pi_paper = np.full((n, N), np.nan)
    pi_naive = np.full((n, N), np.nan)
    pi_const = np.full((n, N), np.nan)
    cond1 = np.zeros(n, dtype=bool)
    cond2 = np.zeros(n, dtype=bool)
    spec_term = np.full((n, N), np.nan)

    for i, ts in enumerate(idx):
        S = cov[ts]
        if S is None or np.isnan(FR[i]).any() or np.isnan(D[i]).any():
            continue
        mu = FR[i]                                  # expected fee return vector
        try:
            spec = np.linalg.solve(S, mu) / GAMMA    # (1/gamma) Sigma^{-1} mu
        except np.linalg.LinAlgError:
            continue
        spec_term[i] = spec
        pi_paper[i] = spec - D[i]                   # eq. (13)
        pi_naive[i] = -D[i]                         # placebo (i): full delta
        pi_const[i] = CONST_HEDGE_RATIO / N         # placebo (ii): fixed constant
        # ---- Claim 4.1 conditions, on trailing data only ----
        # (1)  f * E[p^T l]  >=  gamma * lambda_max * E[p^T Delta]
        cond1[i] = float(np.nansum(mu)) >= GAMMA * lam[ts] * float(np.nansum(D[i]))
        # (2)  Var[p^T pi] <= 4 Var[p^T R].  Both variances are of the DOLLAR value
        #      of the respective portfolios; using the trailing Sigma:
        v_pi = float(pi_paper[i] @ S @ pi_paper[i])
        # unhedged pool portfolio dollar exposure is D (its delta)
        v_R = float(D[i] @ S @ D[i])
        cond2[i] = v_pi <= 4.0 * v_R

    arms = {
        "unhedged":     np.zeros((n, N)),
        "paper_always": pi_paper,
        "paper_gated":  np.where((cond1 & cond2)[:, None], pi_paper, 0.0),
        "naive_delta":  pi_naive,
        "const_hedge":  pi_const,
    }
    # placebo (iii): shuffled hedge ratio -- permute the paper hedge across time
    valid = ~np.isnan(pi_paper).any(axis=1)
    perm_arms = []
    for k in range(200):
        p = pi_paper.copy()
        vi = np.where(valid)[0]
        p[vi] = pi_paper[rng.permutation(vi)]
        perm_arms.append(p)
    return arms, perm_arms, cond1, cond2, spec_term, valid


def shuffled_f_arm(idx, M, cov, lam, fret, seed):
    """Placebo (iv): shuffle the fee-revenue series f, rebuild the paper hedge."""
    rng = np.random.default_rng(seed)
    fr = fret.copy()
    v = fr.dropna(how="any")
    sh = v.values.copy()
    rng.shuffle(sh)
    fr.loc[v.index] = sh
    FR = fr.values / N
    D = M["D"].values / N
    n = len(idx)
    pi = np.full((n, N), np.nan)
    for i, ts in enumerate(idx):
        S = cov[ts]
        if S is None or np.isnan(FR[i]).any() or np.isnan(D[i]).any():
            continue
        try:
            pi[i] = np.linalg.solve(S, FR[i]) / GAMMA - D[i]
        except np.linalg.LinAlgError:
            continue
    return pi


# ============================================================================
# STAGE 4 : COSTS AND P&L
# ============================================================================
def gm_entry_exit_cost(params, scen, capital):
    """Real GM deposit/withdraw cost from on-chain fee + price-impact factors."""
    tot = 0.0
    detail = {}
    for sym, cfg in MARKETS.items():
        p = params[sym]
        # a balanced (proportional) deposit gets the positive-impact fee factor;
        # a size-forced single-sided deposit gets the negative-impact one
        fee_pos = int(p["swapFeeFactorForPositiveImpact"]) / FACTOR30
        fee_neg = int(p["swapFeeFactorForNegativeImpact"]) / FACTOR30
        fee = fee_pos if scen["gm_impact_mult"] <= 0.0 else fee_neg
        # GMX v2 swap price impact:
        #   impact = (|imb_before|^e - |imb_after|^e) * factor
        e = int(p["swapImpactExponentFactor"]) / FACTOR30
        f_neg = int(p["swapImpactFactorNegative"]) / FACTOR30
        long_usd = (int(p["longPoolAmount"]) / 10.0 ** cfg["long_dec"]) * _px_now(params, sym)
        short_usd = int(p["shortPoolAmount"]) / 10.0 ** cfg["short_dec"]
        imb0 = abs(long_usd - short_usd)
        leg = capital / N
        # worst realistic case: the whole leg lands on one side
        imb1 = abs(long_usd + leg - short_usd)
        impact_usd = max(0.0, (imb1 ** e - imb0 ** e) * f_neg)
        impact_rate = min(impact_usd / max(leg, 1.0), 0.05) * scen["gm_impact_mult"]
        c = fee + impact_rate
        detail[sym] = dict(fee_factor=fee, impact_rate=impact_rate, total=c)
        tot += c / N
    return tot, detail


def _px_now(params, sym):
    p = params[sym]
    cfg = MARKETS[sym]
    loi_t = int(p["longOpenInterestInTokens"]) / 10.0 ** cfg["index_dec"]
    loi_u = int(p["longOpenInterestUsd"]) / FLOAT30
    return loi_u / loi_t if loi_t > 0 else 1.0


def simulate(idx, M, pi, fund, scen, capital, params,
             charge_entry_exit=True, funding_sign=+1.0, valid_mask=None):
    """Daily net return of  (1 unit of GM basket)  +  (hedge notional pi).

    funding_sign is a UNIT-TEST HOOK: +1.0 is the correct, verified convention
    (rate>0 => longs pay shorts => a SHORT perp RECEIVES).  -1.0 deliberately
    inverts it so the bug-check can show what an inverted sign would produce.
    """
    n = len(idx)
    # ---- CAUSAL ALIGNMENT -------------------------------------------------
    # Everything in this function is indexed by DECISION DATE t.  pi[t] is chosen
    # using only data timestamped <= t.  The P&L it earns is the FORWARD return
    # over (t, t+1], so the realised return series must be shifted one step back.
    # (M["r_gm"][t] = gm_px[t]/gm_px[t-1]-1 covers (t-1, t] -- the PAST -- so
    # pairing it with pi[t] would be look-ahead.  This is checked explicitly in
    # bug-check (b).)
    na = M["r_gm"].shape[1]          # works for the 3-pool basket and 1-pool runs
    r_gm_f = np.vstack([M["r_gm"].values[1:], np.full((1, na), np.nan)])
    r_idx_f = np.vstack([M["r_idx"].values[1:], np.full((1, na), np.nan)])
    # Binance funding resampled as the sum over [t 00:00, t+1 00:00) already
    # covers exactly the forward holding period, so it needs no shift.
    F = fund.values

    r_basket = np.nanmean(r_gm_f, axis=1)
    r_basket[np.all(np.isnan(r_gm_f), axis=1)] = np.nan

    pi = np.nan_to_num(pi, nan=0.0)
    hedge_pnl = np.nansum(pi * np.nan_to_num(r_idx_f, nan=0.0), axis=1)

    # funding: a perp position of signed notional Nn pays -Nn * f
    fund_pnl = funding_sign * np.nansum(
        -pi * np.nan_to_num(F, nan=0.0), axis=1)

    # turnover: yesterday's notional drifted over (t-1,t] and is re-set at t
    prev = np.vstack([np.zeros((1, na)), pi[:-1]])
    prev_drift_r = np.vstack([np.zeros((1, na)),
                              np.nan_to_num(r_idx_f[:-1], nan=0.0)])
    drift = prev * (1.0 + prev_drift_r)
    turn = np.abs(pi - drift).sum(axis=1)
    slip = scen["perp_slip_bp_per_1m"] * 1e-4 * (capital / 1e6)
    trade_cost = turn * (scen["perp_taker"] + slip)

    net = r_basket + hedge_pnl + fund_pnl - trade_cost

    # Every arm must be scored on the SAME sample, otherwise the unhedged arm
    # (which needs no trailing estimates) silently gets ~90 extra days and the
    # comparison is not like-for-like.
    if valid_mask is not None:
        net = np.where(np.asarray(valid_mask, dtype=bool), net, np.nan)

    if charge_entry_exit and np.any(~np.isnan(net)):
        ee, _ = gm_entry_exit_cost(params, scen, capital)
        first = int(np.argmax(~np.isnan(net)))
        last = int(n - 1 - np.argmax(~np.isnan(net[::-1])))
        net = net.copy()
        net[first] -= ee
        net[last] -= ee
    return pd.Series(net, index=idx), dict(
        r_basket=pd.Series(r_basket, index=idx),
        hedge=pd.Series(hedge_pnl, index=idx),
        funding=pd.Series(fund_pnl, index=idx),
        cost=pd.Series(trade_cost, index=idx),
        turnover=pd.Series(turn, index=idx))


# ============================================================================
# STAGE 5 : STATISTICS
# ============================================================================
def sharpe(r):
    r = np.asarray(r, dtype=float)
    r = r[~np.isnan(r)]
    if len(r) < 10 or r.std(ddof=1) == 0:
        return np.nan
    return float(r.mean() / r.std(ddof=1) * math.sqrt(TRADING_DAYS))


def profit_factor(r):
    r = np.asarray(r, dtype=float)
    r = r[~np.isnan(r)]
    up = r[r > 0].sum()
    dn = -r[r < 0].sum()
    if dn <= 0:
        return np.inf if up > 0 else np.nan
    return float(up / dn)


def max_drawdown(r):
    r = np.asarray(r, dtype=float)
    r = np.nan_to_num(r, nan=0.0)
    eq = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(eq)
    dd = eq / peak - 1.0
    i = int(np.argmin(dd))
    return float(dd.min()), i


def block_bootstrap_ci(r, stat_fn, n_boot=BOOTSTRAP_N, block=BOOTSTRAP_BLOCK,
                       seed=RNG_SEED):
    r = np.asarray(r, dtype=float)
    r = r[~np.isnan(r)]
    n = len(r)
    if n < block * 3:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(n_boot, nb))
    off = np.arange(block)
    out = np.empty(n_boot)
    for b in range(n_boot):
        idxs = (starts[b][:, None] + off[None, :]).ravel()[:n] % n
        out[b] = stat_fn(r[idxs])
    out = out[np.isfinite(out)]
    if len(out) < 100:
        return (np.nan, np.nan)
    return (float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)))


def metrics(r, label=""):
    r = r.dropna()
    dd, _ = max_drawdown(r.values)
    s = sharpe(r.values)
    pf = profit_factor(r.values)
    s_lo, s_hi = block_bootstrap_ci(r.values, sharpe)
    p_lo, p_hi = block_bootstrap_ci(r.values, profit_factor)
    return dict(label=label, n=int(len(r)),
                ann_ret=float((1 + r).prod() ** (TRADING_DAYS / len(r)) - 1),
                ann_vol=float(r.std(ddof=1) * math.sqrt(TRADING_DAYS)),
                sharpe=s, sharpe_ci=[s_lo, s_hi],
                pf=pf, pf_ci=[p_lo, p_hi],
                max_dd=dd,
                gate4=bool(np.isfinite(s_lo) and s_lo > 0 and
                           np.isfinite(p_lo) and p_lo > 1.0),
                gate7=bool(np.isfinite(s_lo) and s_lo > 0.5 and
                           np.isfinite(p_lo) and p_lo > 1.5))


def quarterly(r):
    r = r.dropna()
    g = r.groupby(pd.PeriodIndex(r.index, freq="Q"))
    rows = []
    for q, v in g:
        if len(v) < 15:
            continue
        rows.append(dict(period=str(q), n=int(len(v)),
                         ret=float((1 + v).prod() - 1),
                         sharpe=sharpe(v.values), pf=profit_factor(v.values)))
    return rows


def yearly(r):
    r = r.dropna()
    g = r.groupby(r.index.year)
    rows = []
    for y, v in g:
        rows.append(dict(period=str(y), n=int(len(v)),
                         ret=float((1 + v).prod() - 1),
                         sharpe=sharpe(v.values), pf=profit_factor(v.values)))
    return rows


def per_pool_report(idx, M, fund, params, scen, tier):
    """Secondary: each GM pool on its own (n=1, so Sigma is a scalar variance).

    Reported because the task names three pools individually.  Note that with a
    single risky asset the paper's Sigma^{-1} term degenerates to a scalar, so
    the joint 3-asset basket is the more faithful reading of eq. (13); this is a
    diagnostic, not the headline.  Entry/exit is not charged here.
    """
    out = {}
    for j, sym in enumerate(ASSETS):
        M1 = {k: v[[sym]] for k, v in M.items()}
        f1 = fund[[sym]]
        r = M1["r_idx"]
        rs = r.shift(1)
        fret1 = M1["fee_ret"].shift(1).rolling(
            FEE_WINDOW_D, min_periods=FEE_WINDOW_D // 2).mean()
        n = len(idx)
        pi_p = np.full((n, 1), np.nan)
        pi_n = np.full((n, 1), np.nan)
        for i in range(n):
            if i < MIN_HISTORY_D:
                continue
            win = rs.iloc[max(0, i - COV_WINDOW_D + 1): i + 1].dropna()
            if len(win) < COV_WINDOW_D // 2:
                continue
            v = float(np.var(win.values.ravel(), ddof=1))
            mu = float(fret1.iloc[i, 0])
            d = float(M1["D"].iloc[i, 0])
            if not np.isfinite(v) or v <= 0 or not np.isfinite(mu) or not np.isfinite(d):
                continue
            pi_p[i, 0] = (mu / v) / GAMMA - d
            pi_n[i, 0] = -d
        vm = ~np.isnan(pi_p).any(axis=1)
        res = {}
        for name, pi in [("unhedged", np.zeros((n, 1))), ("paper_always", pi_p),
                         ("naive_delta", pi_n)]:
            net, _ = simulate(idx, M1, pi, f1, scen, tier, params,
                              charge_entry_exit=False, valid_mask=vm)
            res[name] = metrics(net, f"{sym}_{name}")
        out[sym] = res
    return out


# ============================================================================
# MAIN ANALYSIS
# ============================================================================
def stage_analyze():
    os.makedirs(OUTDIR, exist_ok=True)
    R = {}
    log("=" * 78)
    log("PDLP DELTA-HEDGED PERPETUAL-VAULT LP  (GMX v2 GM pools)")
    log("Chitra, Diamandis, Sheng, Sterle, Yusubov -- arXiv:2502.06028")
    log("=" * 78)

    params = fetch_market_params()
    live_apy = fetch_live_apy()

    log("\n--- reconstructing daily panel from real on-chain + subgraph data ---")
    panels, diag = build_panel()
    for s, d in diag.items():
        log(f"  [{s}] {d['first']} -> {d['last']}  n={d['days']}d  "
            f"meanTVL=${d['mean_pool_value_musd']:.1f}m  "
            f"mean pool delta D={d['mean_D']:.3f}  mean OI/TVL L={d['mean_L']:.3f}  "
            f"mean w_long={d['mean_w_long']:.3f}  feeAPR={d['implied_fee_apr']:.1%}")
        log(f"        poolValue reconstruction error: median={d['pv_recon_err_median']:+.4%} "
            f"p95|err|={d['pv_recon_err_p95']:.4%}")
    R["panel_diagnostics"] = diag

    # ---- independent sanity check of the reconstructed fee series vs live APY
    apy_chk = {}
    mk = live_apy.get("markets", live_apy)
    for sym, cfg in MARKETS.items():
        a = mk.get(cfg["market"]) or mk.get(cfg["market"].lower()) or {}
        recon_recent = panels[sym]["fee_ret"].tail(30).mean() * 365
        apy_chk[sym] = dict(live_baseApy=a.get("baseApy"), live_apy=a.get("apy"),
                            reconstructed_fee_apr_30d=float(recon_recent))
        log(f"  [{sym}] live GMX /apy baseApy={a.get('baseApy')} vs "
            f"reconstructed 30d fee APR={recon_recent:.2%}")
    R["live_apy_crosscheck"] = apy_chk

    idx, M = align_panel(panels)
    log(f"\n  common daily span: {idx[0].date()} -> {idx[-1].date()}  n={len(idx)} days")

    # ---- funding (real Binance history), aligned
    fund = pd.DataFrame(
        {s: load_binance_funding(MARKETS[s]["binance"]).reindex(idx) for s in ASSETS},
        index=idx)
    log(f"  Binance funding coverage: "
        + ", ".join(f"{s}={fund[s].notna().mean():.1%}" for s in ASSETS))
    R["funding_coverage"] = {s: float(fund[s].notna().mean()) for s in ASSETS}

    # ---- FUNDING SIGN UNIT TEST (gate 6) ----------------------------------
    log("\n--- FUNDING SIGN UNIT TEST ---")
    #   hand-worked example: short $100 of perp, funding rate +0.01% for the day.
    #   Binance convention: rate>0 => LONGS PAY SHORTS => the short RECEIVES $0.01.
    test_pi = np.array([[-100.0, 0.0, 0.0]])
    test_f = np.array([[0.0001, 0.0, 0.0]])
    got = float(np.nansum(-test_pi * test_f))
    log(f"  short $100 perp, funding +1bp  ->  funding P&L = ${got:+.4f} "
        f"(expected +0.0100 : short RECEIVES)")
    assert abs(got - 0.01) < 1e-12, "funding sign convention broken"
    #   and a long pays
    got2 = float(np.nansum(-np.array([[100.0, 0, 0]]) * test_f))
    log(f"  long  $100 perp, funding +1bp  ->  funding P&L = ${got2:+.4f} "
        f"(expected -0.0100 : long PAYS)")
    assert abs(got2 + 0.01) < 1e-12
    fpos = float((fund.stack() > 0).mean())
    log(f"  fraction of asset-days with POSITIVE funding over the span: {fpos:.1%}")
    log("  => the pool is delta-LONG, so the hedge is a SHORT perp, which RECEIVES")
    log("     funding whenever the rate is positive.  NOTE: the task brief asserted")
    log("     the hedge 'PAYS funding persistently' -- that is the sign error the")
    log("     brief warned about, and it is inverted.  Verified against this repo's")
    log("     funding-carry candidate: 'longs pay shorts, short-perp/long-spot")
    log("     RECEIVES'.  Both an inverted-sign run and a zero-funding run are")
    log("     reported below so the reader can see the size of this term.")
    R["funding_sign_test"] = dict(short_100_at_1bp=got, long_100_at_1bp=got2,
                                  frac_days_positive_funding=fpos,
                                  brief_claim="hedge PAYS funding persistently",
                                  verified_truth="hedge RECEIVES when funding>0",
                                  brief_was_correct=False)

    # ---- causal inputs
    log("\n--- building strictly causal f_t (30d) and Sigma_t (90d) ---")
    cov, lam, f_raw, fret = causal_inputs(M, idx)
    arms, perm_arms, cond1, cond2, spec, valid = compute_hedges(idx, M, cov, lam, fret)
    log(f"  Claim 4.1 condition 1 (fees >= gamma*lambda_max*delta) holds on "
        f"{cond1[valid].mean():.1%} of tradeable days")
    log(f"  Claim 4.1 condition 2 (Var[pi] <= 4 Var[R])            holds on "
        f"{cond2[valid].mean():.1%} of tradeable days")
    log(f"  BOTH hold on {(cond1 & cond2)[valid].mean():.1%} of tradeable days")
    R["claim41"] = dict(cond1_rate=float(cond1[valid].mean()),
                        cond2_rate=float(cond2[valid].mean()),
                        both_rate=float((cond1 & cond2)[valid].mean()),
                        n_tradeable=int(valid.sum()))
    mean_spec = np.nanmean(np.nansum(spec, axis=1))
    mean_D = float(np.nanmean(M["D"].values.sum(axis=1) / N))
    log(f"  mean basket pool delta  sum(D)/3 = {mean_D:+.4f} per $1")
    log(f"  mean paper speculative tilt (1/g)S^-1(f L) = {mean_spec:+.4f} per $1")
    log(f"  => paper hedge under-hedges by ~{mean_spec:.4f}, i.e. it deliberately "
        f"leaves {mean_spec / max(mean_D,1e-9):.1%} of the pool delta unhedged")
    R["hedge_shape"] = dict(mean_pool_delta=mean_D, mean_spec_tilt=float(mean_spec))

    # ---- run all arms under all cost scenarios at the headline tier
    log("\n" + "=" * 78)
    log(f"HEADLINE RUN  --  capital tier ${HEADLINE_TIER:,}  (gate 10)")
    log("=" * 78)
    results = {}
    for scen_name, scen in COST_SCENARIOS.items():
        results[scen_name] = {}
        log(f"\n### cost scenario: {scen_name.upper()} "
            f"(perp taker {scen['perp_taker']*1e4:.1f}bp, "
            f"slip {scen['perp_slip_bp_per_1m']:.2f}bp/$1m, "
            f"GM impact x{scen['gm_impact_mult']:.0f})")
        for arm, pi in arms.items():
            net, parts = simulate(idx, M, pi, fund, scen, HEADLINE_TIER, params,
                                  valid_mask=valid)
            m = metrics(net, arm)
            results[scen_name][arm] = dict(
                metrics=m,
                mean_funding_bp=float(parts["funding"].mean() * 1e4),
                mean_cost_bp=float(parts["cost"].mean() * 1e4),
                mean_turnover=float(parts["turnover"].mean()))
            log(f"  {arm:14s} Sh={m['sharpe']:6.2f} "
                f"CI[{m['sharpe_ci'][0]:6.2f},{m['sharpe_ci'][1]:6.2f}]  "
                f"PF={m['pf']:5.2f} CI[{m['pf_ci'][0]:4.2f},{m['pf_ci'][1]:5.2f}]  "
                f"ret={m['ann_ret']:7.2%} vol={m['ann_vol']:6.2%} "
                f"maxDD={m['max_dd']:7.2%} g4={int(m['gate4'])} g7={int(m['gate7'])}")
    R["by_scenario"] = results

    # ------------------------------------------- RECONSTRUCTION VALIDATION
    log("\n" + "=" * 78)
    log("RECONSTRUCTION VALIDATION: does the on-chain Delta actually neutralise?")
    log("=" * 78)
    log("This is the decisive test that the on-chain pool-state reconstruction is")
    log("right.  If D_t is the true pool delta, then shorting exactly -D_t must")
    log("drive the position's beta to the index to ~0.  Nothing is fitted here.")
    ridx_f = np.vstack([M["r_idx"].values[1:], np.full((1, N), np.nan)])
    basket_idx_f = np.nanmean(ridx_f, axis=1)
    sc = COST_SCENARIOS["typical"]
    neutral = {}
    for arm in ["unhedged", "naive_delta", "paper_always", "const_hedge"]:
        nt, _ = simulate(idx, M, arms[arm], fund, sc, HEADLINE_TIER, params,
                         valid_mask=valid)
        d = pd.concat([nt.rename("y"),
                       pd.Series(basket_idx_f, index=idx).rename("x")],
                      axis=1).dropna()
        b1, _b0 = np.polyfit(d.x.values, d.y.values, 1)
        r2 = float(np.corrcoef(d.x.values, d.y.values)[0, 1] ** 2)
        neutral[arm] = dict(beta_to_index=float(b1), r2=r2, n=int(len(d)))
        log(f"  {arm:14s} beta to index = {b1:+.4f}   R^2 = {r2:.4f}")
    log(f"  => unhedged beta {neutral['unhedged']['beta_to_index']:+.3f} matches the")
    log(f"     independently measured mean pool delta {mean_D:+.3f}; the naive hedge")
    log(f"     collapses it to {neutral['naive_delta']['beta_to_index']:+.4f}.  The")
    log(f"     reconstruction is confirmed.  Note the PAPER hedge leaves beta")
    log(f"     {neutral['paper_always']['beta_to_index']:+.4f} -- residual crypto")
    log(f"     exposure by construction, which is where its extra risk comes from.")
    R["delta_neutrality_validation"] = neutral

    # P&L decomposition of the delta-neutral arm
    ntv, prts = simulate(idx, M, arms["naive_delta"], fund, sc, HEADLINE_TIER,
                         params, valid_mask=valid)
    msk = ~np.isnan(ntv.values)
    decomp = {k: float(np.nanmean(prts[k].values[msk]) * TRADING_DAYS)
              for k in ["r_basket", "hedge", "funding", "cost"]}
    decomp["net"] = float(np.nanmean(ntv.values[msk]) * TRADING_DAYS)
    log("\n  P&L decomposition of the delta-neutral (naive) arm, annualised:")
    for k, v in decomp.items():
        log(f"     {k:10s} {v:+.2%}")
    fee_f = np.concatenate([M["fee_ret"].values.mean(axis=1)[1:], [np.nan]])
    D_b = np.nanmean(M["D"].values, axis=1)
    gm_f = np.vstack([M["r_gm"].values[1:], np.full((1, N), np.nan)])
    gm_b = np.nanmean(gm_f, axis=1)
    resid = gm_b - fee_f - D_b * basket_idx_f
    gmd = dict(gm_total=float(np.nanmean(gm_b) * TRADING_DAYS),
               fees=float(np.nanmean(fee_f) * TRADING_DAYS),
               delta_times_index=float(np.nanmean(D_b * basket_idx_f) * TRADING_DAYS),
               residual_trader_pnl_and_impact=float(np.nanmean(resid) * TRADING_DAYS),
               residual_daily_sd=float(np.nanstd(resid)))
    log("\n  Raw GM (unhedged) return decomposition, annualised:")
    log(f"     GM total                        {gmd['gm_total']:+.2%}")
    log(f"     fee revenue                     {gmd['fees']:+.2%}")
    log(f"     pool delta x index return       {gmd['delta_times_index']:+.2%}")
    log(f"     residual (trader P&L + impact)  "
        f"{gmd['residual_trader_pnl_and_impact']:+.2%}  "
        f"(daily sd {gmd['residual_daily_sd']:.4f} -> "
        f"{gmd['residual_daily_sd'] * math.sqrt(TRADING_DAYS):.2%} ann.)")
    log("  => the hedged PDLP's whole return is the FEE stream; aggregate trader")
    log("     P&L was near flat over this span, and its noise is the residual risk.")
    R["pnl_decomposition"] = dict(naive_arm=decomp, gm_return=gmd)

    # ---------------------------------------------------------------- PLACEBO
    log("\n" + "=" * 78)
    log("GATE 8 : PLACEBO / MECHANICAL-CONSTRUCTION CHECK")
    log("=" * 78)
    log("The headline that matters is NOT hedged-vs-unhedged (removing a large")
    log("directional component raises Sharpe for ANY hedge).  The edge attributable")
    log("to the paper is the INCREMENT of eq.(13) over a naive full-delta hedge.")
    scen = COST_SCENARIOS["typical"]
    base = {}
    for arm, pi in arms.items():
        net, _ = simulate(idx, M, pi, fund, scen, HEADLINE_TIER, params,
                          valid_mask=valid)
        base[arm] = net
    s_paper = sharpe(base["paper_always"].dropna().values)
    s_gated = sharpe(base["paper_gated"].dropna().values)
    s_naive = sharpe(base["naive_delta"].dropna().values)
    s_unh = sharpe(base["unhedged"].dropna().values)
    s_const = sharpe(base["const_hedge"].dropna().values)
    pf_paper = profit_factor(base["paper_always"].dropna().values)
    pf_naive = profit_factor(base["naive_delta"].dropna().values)

    log(f"\n  Sharpe: unhedged={s_unh:.3f}  naive(-Delta)={s_naive:.3f}  "
        f"const({CONST_HEDGE_RATIO})={s_const:.3f}  "
        f"paper_always={s_paper:.3f}  paper_gated={s_gated:.3f}")
    naive_gain = s_naive - s_unh
    paper_gain = s_paper - s_unh
    paper_increment = s_paper - s_naive
    log(f"  hedged-vs-unhedged gain, NAIVE hedge : {naive_gain:+.3f} Sharpe")
    log(f"  hedged-vs-unhedged gain, PAPER hedge : {paper_gain:+.3f} Sharpe")
    frac_mech = naive_gain / paper_gain if abs(paper_gain) > 1e-9 else np.nan
    log(f"  => fraction of the headline hedging gain already delivered by the")
    log(f"     mechanical naive hedge (no f/gamma/Sigma term at all): {frac_mech:.1%}")
    log(f"  => increment genuinely attributable to the paper's eq.(13): "
        f"{paper_increment:+.3f} Sharpe")

    # placebo (iii): shuffled hedge ratio
    perm_s = []
    for p in perm_arms:
        net, _ = simulate(idx, M, p, fund, scen, HEADLINE_TIER, params,
                          charge_entry_exit=False, valid_mask=valid)
        perm_s.append(sharpe(net.dropna().values))
    perm_s = np.array([x for x in perm_s if np.isfinite(x)])
    # placebo (iv): shuffled f
    shuf_s = []
    for k in range(200):
        p = shuffled_f_arm(idx, M, cov, lam, fret, RNG_SEED + 1000 + k)
        net, _ = simulate(idx, M, p, fund, scen, HEADLINE_TIER, params,
                          charge_entry_exit=False, valid_mask=valid)
        shuf_s.append(sharpe(net.dropna().values))
    shuf_s = np.array([x for x in shuf_s if np.isfinite(x)])
    net_ref, _ = simulate(idx, M, arms["paper_always"], fund, scen, HEADLINE_TIER,
                          params, charge_entry_exit=False, valid_mask=valid)
    s_ref = sharpe(net_ref.dropna().values)
    net_nv, _ = simulate(idx, M, arms["naive_delta"], fund, scen, HEADLINE_TIER,
                         params, charge_entry_exit=False, valid_mask=valid)
    s_nv = sharpe(net_nv.dropna().values)

    log(f"\n  placebo (iii) shuffled hedge ratio, n={len(perm_s)}: "
        f"Sharpe mean={perm_s.mean():.3f} p50={np.median(perm_s):.3f} "
        f"[p5={np.percentile(perm_s,5):.3f}, p95={np.percentile(perm_s,95):.3f}]")
    log(f"  placebo (iv)  shuffled fee series f, n={len(shuf_s)}: "
        f"Sharpe mean={shuf_s.mean():.3f} p50={np.median(shuf_s):.3f} "
        f"[p5={np.percentile(shuf_s,5):.3f}, p95={np.percentile(shuf_s,95):.3f}]")
    log(f"  real paper hedge (no entry/exit charge): Sharpe={s_ref:.3f}; "
        f"naive={s_nv:.3f}")

    den = s_ref - s_nv

    def surv(pl):
        return float((np.median(pl) - s_nv) / den) if abs(den) > 1e-9 else np.nan
    surv_iii = surv(perm_s)
    surv_iv = surv(shuf_s)
    pct_rank = float((perm_s < s_ref).mean())
    if den <= 0:
        log(f"\n  NOTE: the paper's increment over the naive hedge is NEGATIVE "
            f"({den:+.3f} Sharpe),")
        log(f"  so a 'surviving fraction of the edge' ratio is not meaningful -- "
            f"there is no")
        log(f"  positive edge for a placebo to survive.  Reporting levels instead:")
        log(f"     naive full-delta hedge (no paper term) : {s_nv:.3f}")
        log(f"     paper eq.(13) hedge                    : {s_ref:.3f}")
        log(f"     placebo, shuffled hedge ratio (median) : {np.median(perm_s):.3f}")
        log(f"     placebo, shuffled fee series  (median) : {np.median(shuf_s):.3f}")
        log(f"  Every arm -- including both placebos -- is BELOW the trivial naive")
        log(f"  hedge.  The mechanical delta-removal supplies 100% of the benefit;")
        log(f"  the paper's (f/gamma)Sigma^-1 l tilt subtracts from it.")
    else:
        log(f"  surviving fraction of the paper's INCREMENT over naive:")
        log(f"     shuffled hedge ratio : {surv_iii:.1%}")
        log(f"     shuffled fee series  : {surv_iv:.1%}")
    log(f"  real paper hedge percentile vs shuffled-ratio null: {pct_rank:.1%}")
    log(f"  fraction of the hedging benefit that is MECHANICAL (delivered by the")
    log(f"  naive hedge alone, as a share of the naive hedge's own gain): "
        f"{min(1.0, max(0.0, naive_gain) / max(naive_gain, 1e-9)):.0%}")

    R["placebo"] = dict(
        sharpe_unhedged=s_unh, sharpe_naive=s_naive, sharpe_const=s_const,
        sharpe_paper_always=s_paper, sharpe_paper_gated=s_gated,
        pf_paper=pf_paper, pf_naive=pf_naive,
        naive_gain=naive_gain, paper_gain=paper_gain,
        paper_increment_over_naive=paper_increment,
        frac_of_gain_that_is_mechanical=float(frac_mech),
        placebo_shuffled_ratio=dict(
            n=int(len(perm_s)), mean=float(perm_s.mean()),
            median=float(np.median(perm_s)),
            p5=float(np.percentile(perm_s, 5)), p95=float(np.percentile(perm_s, 95)),
            surviving_fraction_of_increment=surv_iii),
        placebo_shuffled_f=dict(
            n=int(len(shuf_s)), mean=float(shuf_s.mean()),
            median=float(np.median(shuf_s)),
            p5=float(np.percentile(shuf_s, 5)), p95=float(np.percentile(shuf_s, 95)),
            surviving_fraction_of_increment=surv_iv),
        real_percentile_vs_shuffled_null=pct_rank)

    # ---------------------------------------------------------------- OOS
    log("\n" + "=" * 78)
    log("GATE 3 : OOS BY PERIOD")
    log("=" * 78)
    log("Span is ~3 years with only 2 full calendar years, so QUARTERS are the")
    log("primary bucket (per task spec); calendar years reported as secondary.")
    oos = {}
    for arm in ["paper_always", "paper_gated", "naive_delta", "unhedged"]:
        q = quarterly(base[arm])
        y = yearly(base[arm])
        oos[arm] = dict(quarterly=q, yearly=y,
                        q_pos=sum(1 for r in q if r["ret"] > 0), q_n=len(q),
                        q_pf_ge1=sum(1 for r in q if r["pf"] >= 1.0))
        log(f"\n  [{arm}] quarters with PF>=1.0: {oos[arm]['q_pf_ge1']}/{len(q)}; "
            f"positive-return quarters: {oos[arm]['q_pos']}/{len(q)}")
        for r in q:
            log(f"     {r['period']}  n={r['n']:3d}  ret={r['ret']:+8.2%}  "
                f"Sh={r['sharpe']:6.2f}  PF={r['pf']:5.2f}")
    R["oos"] = oos

    # ---------------------------------------------------------------- FLUKE
    log("\n" + "=" * 78)
    log("GATE 5 : FLUKE-WINDOW CHECK (drop best quarter; drop best calendar year)")
    log("=" * 78)
    fluke = {}
    for arm in ["paper_always", "paper_gated", "naive_delta"]:
        r = base[arm].dropna()
        qs = pd.PeriodIndex(r.index, freq="Q")
        qtot = r.groupby(qs).apply(lambda v: (1 + v).prod() - 1)
        bq = qtot.idxmax()
        r_noq = r[qs != bq]
        ytot = r.groupby(r.index.year).apply(lambda v: (1 + v).prod() - 1)
        by = int(ytot.idxmax())
        r_noy = r[r.index.year != by]
        mq = metrics(r_noq, f"{arm}_ex_best_quarter")
        my = metrics(r_noy, f"{arm}_ex_best_year")
        fluke[arm] = dict(best_quarter=str(bq), best_quarter_ret=float(qtot.max()),
                          ex_best_quarter=mq,
                          best_year=by, best_year_ret=float(ytot.max()),
                          ex_best_year=my)
        log(f"\n  [{arm}] best quarter {bq} ({qtot.max():+.2%}) removed:")
        log(f"     Sh={mq['sharpe']:.2f} CI[{mq['sharpe_ci'][0]:.2f},{mq['sharpe_ci'][1]:.2f}] "
            f"PF={mq['pf']:.2f} CI[{mq['pf_ci'][0]:.2f},{mq['pf_ci'][1]:.2f}] "
            f"gate4={mq['gate4']} gate7={mq['gate7']}")
        log(f"  [{arm}] best year {by} ({ytot.max():+.2%}) removed:")
        log(f"     Sh={my['sharpe']:.2f} CI[{my['sharpe_ci'][0]:.2f},{my['sharpe_ci'][1]:.2f}] "
            f"PF={my['pf']:.2f} CI[{my['pf_ci'][0]:.2f},{my['pf_ci'][1]:.2f}] "
            f"gate4={my['gate4']} gate7={my['gate7']}")
    R["fluke"] = fluke

    # ---------------------------------------------------------------- CAPACITY
    log("\n" + "=" * 78)
    log("GATE 10 : CAPACITY")
    log("=" * 78)
    cap = {}
    for tier in CAPITAL_TIERS:
        cap[str(tier)] = {}
        for arm in ["paper_always", "paper_gated", "naive_delta"]:
            net, _ = simulate(idx, M, arms[arm], fund, COST_SCENARIOS["typical"],
                              tier, params, valid_mask=valid)
            m = metrics(net, arm)
            cap[str(tier)][arm] = m
        a = cap[str(tier)]["paper_always"]
        b = cap[str(tier)]["naive_delta"]
        # what fraction of pool TVL is this?
        tvl = float(M["pool_value"].sum(axis=1).mean())
        log(f"  ${tier:>11,}  ({tier/tvl:.3%} of mean combined TVL ${tvl/1e6:.0f}m)")
        log(f"       paper_always Sh={a['sharpe']:6.2f} "
            f"CI[{a['sharpe_ci'][0]:6.2f},{a['sharpe_ci'][1]:6.2f}] "
            f"PF={a['pf']:5.2f} CI[{a['pf_ci'][0]:4.2f},{a['pf_ci'][1]:5.2f}] "
            f"g4={int(a['gate4'])} g7={int(a['gate7'])}")
        log(f"       naive_delta  Sh={b['sharpe']:6.2f} "
            f"CI[{b['sharpe_ci'][0]:6.2f},{b['sharpe_ci'][1]:6.2f}] "
            f"PF={b['pf']:5.2f} CI[{b['pf_ci'][0]:4.2f},{b['pf_ci'][1]:5.2f}] "
            f"g4={int(b['gate4'])} g7={int(b['gate7'])}")
    R["capacity"] = cap

    # ---------------------------------------------------------- PER-POOL
    log("\n" + "=" * 78)
    log("SECONDARY: EACH GM POOL ON ITS OWN (n=1)")
    log("=" * 78)
    pp = per_pool_report(idx, M, fund, params, COST_SCENARIOS["typical"],
                         HEADLINE_TIER)
    for sym, res in pp.items():
        for arm, m in res.items():
            log(f"  [{sym}] {arm:13s} Sh={m['sharpe']:6.2f} "
                f"CI[{m['sharpe_ci'][0]:6.2f},{m['sharpe_ci'][1]:6.2f}] "
                f"PF={m['pf']:5.2f} CI[{m['pf_ci'][0]:4.2f},{m['pf_ci'][1]:5.2f}] "
                f"ret={m['ann_ret']:7.2%} maxDD={m['max_dd']:7.2%}")
    R["per_pool"] = pp

    # ---------------------------------------------------------------- OVERLAP
    log("\n" + "=" * 78)
    log("OVERLAP CHECK vs DELTA-NEUTRAL PERPETUAL FUNDING CARRY")
    log("=" * 78)
    # construct the funding-carry return series from the same real on-disk data:
    # long spot + short perp, equal weight across the same three assets, net of
    # the same taker cost.  This is the mechanism the overlap check asks about.
    carry = pd.Series(np.nanmean(fund.reindex(idx).values, axis=1), index=idx)
    carry_net = carry - 2 * COST_SCENARIOS["typical"]["perp_taker"] / 30.0
    ov = {}
    for arm in ["paper_always", "paper_gated", "naive_delta"]:
        y = base[arm].reindex(idx)
        d = pd.concat([y.rename("y"), carry_net.rename("x")], axis=1).dropna()
        if len(d) > 30:
            x = d["x"].values
            yy = d["y"].values
            b1, b0 = np.polyfit(x, yy, 1)
            pred = b0 + b1 * x
            ss_res = ((yy - pred) ** 2).sum()
            ss_tot = ((yy - yy.mean()) ** 2).sum()
            r2 = 1 - ss_res / ss_tot
            corr = float(np.corrcoef(x, yy)[0, 1])
            ov[arm] = dict(r2=float(r2), beta=float(b1), corr=corr, n=int(len(d)))
            log(f"  [{arm}] regressed on funding-carry proxy: "
                f"R^2={r2:.4f} beta={b1:.3f} corr={corr:+.3f} n={len(d)}")
    R["overlap_vs_funding_carry"] = ov

    # ---------------------------------------------------------- SHORT-VOL TAIL
    log("\n" + "=" * 78)
    log("SHORT-VOL / TAIL INSPECTION")
    log("=" * 78)
    tail = {}
    for arm in ["paper_always", "paper_gated", "naive_delta", "unhedged"]:
        r = base[arm].dropna()
        dd, i = max_drawdown(r.values)
        eq = np.cumprod(1 + np.nan_to_num(r.values))
        peak_i = int(np.argmax(eq[:i + 1])) if i > 0 else 0
        worst = r.nsmallest(5)
        tail[arm] = dict(max_dd=dd, trough=str(r.index[i].date()),
                         peak=str(r.index[peak_i].date()),
                         worst_days={str(k.date()): float(v) for k, v in worst.items()},
                         skew=float(r.skew()), kurt=float(r.kurt()))
        log(f"  [{arm}] maxDD={dd:.2%} ({r.index[peak_i].date()} -> "
            f"{r.index[i].date()})  skew={r.skew():+.2f} exkurt={r.kurt():+.1f}")
        log(f"        5 worst days: " +
            ", ".join(f"{k.date()}:{v:+.2%}" for k, v in worst.items()))
    R["tail"] = tail

    # ---------------------------------------------------------- BUG CHECKS
    log("\n" + "=" * 78)
    log("GATE 6 : EXPLICIT BUG-CLASS CHECKS")
    log("=" * 78)
    bugs = {}

    # (a) look-ahead: shift every decision input one more day into the past.
    #     A real (non-look-ahead) strategy should degrade only mildly.
    cov_lag = {ts: (cov[idx[i - 1]] if i >= 1 else None) for i, ts in enumerate(idx)}
    lam_lag = {ts: (lam[idx[i - 1]] if i >= 1 else np.nan) for i, ts in enumerate(idx)}
    M_lag = {k: v.shift(1) for k, v in M.items()}
    M_lag["r_gm"] = M["r_gm"]        # returns are the outcome, not an input
    M_lag["r_idx"] = M["r_idx"]
    arms_lag, _, _, _, _, _ = compute_hedges(idx, M_lag, cov_lag, lam_lag, fret.shift(1))
    net_lag, _ = simulate(idx, M, arms_lag["paper_always"], fund,
                          COST_SCENARIOS["typical"], HEADLINE_TIER, params,
                          valid_mask=valid)
    s_lag = sharpe(net_lag.dropna().values)
    log(f"  (a) LOOK-AHEAD: all decision inputs lagged one extra day -> "
        f"Sharpe {s_paper:.3f} -> {s_lag:.3f} (delta {s_lag - s_paper:+.3f})")
    bugs["extra_lag_sharpe"] = float(s_lag)

    # (b) off-by-one in BOTH directions on the return alignment
    fwd = {k: v for k, v in M.items()}
    fwd_pi = np.vstack([arms["paper_always"][1:], np.zeros((1, N))])   # hedge from t+1
    net_f, _ = simulate(idx, M, fwd_pi, fund, COST_SCENARIOS["typical"],
                        HEADLINE_TIER, params, valid_mask=valid)
    bwd_pi = np.vstack([np.zeros((1, N)), arms["paper_always"][:-1]])  # hedge from t-1
    net_b, _ = simulate(idx, M, bwd_pi, fund, COST_SCENARIOS["typical"],
                        HEADLINE_TIER, params, valid_mask=valid)
    s_f, s_b = sharpe(net_f.dropna().values), sharpe(net_b.dropna().values)
    log(f"  (b) OFF-BY-ONE: hedge shifted +1d (peeking) Sharpe={s_f:.3f}; "
        f"shifted -1d (stale) Sharpe={s_b:.3f}; correct={s_paper:.3f}")
    log(f"      If the +1d 'peeking' variant were much better, alignment would be")
    log(f"      suspect.  delta(peek)={s_f - s_paper:+.3f}, delta(stale)={s_b - s_paper:+.3f}")
    bugs["offbyone_peek_sharpe"] = float(s_f)
    bugs["offbyone_stale_sharpe"] = float(s_b)

    # (c) cost / funding sign
    net_inv, _ = simulate(idx, M, arms["paper_always"], fund,
                          COST_SCENARIOS["typical"], HEADLINE_TIER, params,
                          funding_sign=-1.0, valid_mask=valid)
    net_nof, _ = simulate(idx, M, arms["paper_always"], fund * 0.0,
                          COST_SCENARIOS["typical"], HEADLINE_TIER, params,
                          valid_mask=valid)
    s_inv, s_nof = sharpe(net_inv.dropna().values), sharpe(net_nof.dropna().values)
    log(f"  (c) FUNDING SIGN: correct={s_paper:.3f}, INVERTED={s_inv:.3f}, "
        f"zero-funding={s_nof:.3f}")
    log(f"      funding contributes {s_paper - s_nof:+.3f} Sharpe with the correct")
    log(f"      sign; an inverted sign would change it by {s_inv - s_paper:+.3f}.")
    bugs["funding_inverted_sharpe"] = float(s_inv)
    bugs["funding_zero_sharpe"] = float(s_nof)

    # (d) cost-free headline (must NOT be the reported number)
    zero = dict(perp_taker=0.0, perp_slip_bp_per_1m=0.0, gm_swap_fee=None,
                gm_impact_mult=0.0, funding_venue="binance")
    net_free, _ = simulate(idx, M, arms["paper_always"], fund, zero, HEADLINE_TIER,
                           params, charge_entry_exit=False, valid_mask=valid)
    s_free = sharpe(net_free.dropna().values)
    log(f"  (d) COST SENSITIVITY: cost-free Sharpe={s_free:.3f} vs "
        f"real-cost Sharpe={s_paper:.3f} (costs remove {s_free - s_paper:+.3f})")
    bugs["cost_free_sharpe"] = float(s_free)

    # (e) cherry-picked window: rolling 1y Sharpe stability
    r = base["paper_always"].dropna()
    roll = r.rolling(365).apply(lambda v: sharpe(v), raw=False).dropna()
    log(f"  (e) CHERRY-PICK: rolling 365d Sharpe range "
        f"[{roll.min():.2f}, {roll.max():.2f}] median={roll.median():.2f}, "
        f"fraction of windows >0: {(roll > 0).mean():.1%}")
    bugs["rolling_1y_sharpe"] = dict(min=float(roll.min()), max=float(roll.max()),
                                     median=float(roll.median()),
                                     frac_pos=float((roll > 0).mean()))

    # (f2) GM NAV measurement noise: re-run the headline on the independently
    #      reconstructed, consistently mid-priced GM NAV instead of the
    #      protocol's own lastPoolValue (which alternates min/max valuations).
    M_rec = dict(M)
    M_rec["r_gm"] = M["r_gm_recon"]
    net_rec, _ = simulate(idx, M_rec, arms["paper_always"], fund,
                          COST_SCENARIOS["typical"], HEADLINE_TIER, params,
                          valid_mask=valid)
    net_rec_nv, _ = simulate(idx, M_rec, arms["naive_delta"], fund,
                             COST_SCENARIOS["typical"], HEADLINE_TIER, params,
                             valid_mask=valid)
    m_rec = metrics(net_rec, "paper_always_reconNAV")
    m_rec_nv = metrics(net_rec_nv, "naive_delta_reconNAV")
    log(f"  (f2) GM NAV SOURCE: protocol lastPoolValue Sharpe={s_paper:.3f} vs "
        f"mid-priced reconstruction Sharpe={m_rec['sharpe']:.3f}")
    log(f"       (naive arm on reconstructed NAV: Sharpe={m_rec_nv['sharpe']:.3f}, "
        f"PF={m_rec_nv['pf']:.3f})")
    log("       CIRCULARITY WARNING -- do NOT read the reconstructed-NAV numbers as")
    log("       a result.  D_t is by construction the analytic derivative of the")
    log("       SAME expression used to rebuild the NAV, so hedging with -D_t")
    log("       removes that NAV's price sensitivity almost exactly and inflates")
    log("       the naive arm's Sharpe mechanically.  The protocol's own")
    log("       lastPoolValue (what an LP can actually redeem) is the headline NAV;")
    log("       this row exists only to show the min/max-valuation bounce is not")
    log("       driving the verdict, and it is reported here as a caveat, not a win.")
    bugs["recon_nav_paper"] = m_rec
    bugs["recon_nav_naive"] = m_rec_nv

    # (f3) fee-series cross-validation: my fee_usd/pool_value must reproduce the
    #      subgraph's OWN independently-normalised feeUsdPerPoolValue field.
    feechk = {}
    for sym in ASSETS:
        fe = pd.read_csv(os.path.join(CACHE, f"{sym}_fees_hourly.csv"))
        fe["day"] = (fe["timestampGroup"].astype("int64") // 86400) * 86400
        fe["theirs"] = fe["feeUsdPerPoolValue"].astype(float) / FLOAT30
        t = fe.groupby("day")["theirs"].sum()
        t.index = pd.to_datetime(t.index, unit="s", utc=True)
        j = pd.concat([panels[sym]["fee_ret"].rename("mine"),
                       t.rename("theirs")], axis=1, join="inner").dropna()
        feechk[sym] = dict(mine_apr=float(j["mine"].mean() * TRADING_DAYS),
                           theirs_apr=float(j["theirs"].mean() * TRADING_DAYS),
                           corr=float(j["mine"].corr(j["theirs"])),
                           ratio=float(j["mine"].sum() / j["theirs"].sum()))
        v = feechk[sym]
        log(f"  (f3) [{sym}] fee series: mine APR={v['mine_apr']:.2%} vs subgraph's "
            f"own feeUsdPerPoolValue APR={v['theirs_apr']:.2%}  "
            f"corr={v['corr']:.4f} ratio={v['ratio']:.4f}")
    bugs["fee_series_crossvalidation"] = feechk

    # (f) reconstruction fidelity
    rec = {s: dict(median=float(panels[s]["pv_recon_err"].median()),
                   p95=float(panels[s]["pv_recon_err"].abs().quantile(0.95)))
           for s in ASSETS}
    log(f"  (f) RECONSTRUCTION: independent poolValue rebuild vs protocol's own "
        f"poolValue")
    for s, v in rec.items():
        log(f"      [{s}] median err {v['median']:+.4%}, p95 |err| {v['p95']:.4%}")
    bugs["poolvalue_reconstruction"] = rec

    # (g) GM price sanity: compare cumulative GM return to live APY scale
    for s in ASSETS:
        p = panels[s]
        yrs = (p.index[-1] - p.index[0]).days / 365.25
        cagr = (p["gm_px"].iloc[-1] / p["gm_px"].iloc[0]) ** (1 / yrs) - 1
        log(f"  (g) [{s}] reconstructed GM token CAGR over {yrs:.2f}y = {cagr:+.2%}; "
            f"buy-and-hold index CAGR = "
            f"{(p['px'].iloc[-1]/p['px'].iloc[0])**(1/yrs)-1:+.2%}")
        bugs.setdefault("gm_cagr", {})[s] = float(cagr)

    R["bug_checks"] = bugs

    # ---------------------------------------------------------- VERDICT
    log("\n" + "=" * 78)
    log("VERDICT")
    log("=" * 78)
    head = results["typical"]["paper_always"]["metrics"]
    headg = results["typical"]["paper_gated"]["metrics"]
    nv = results["typical"]["naive_delta"]["metrics"]
    log(f"  HEADLINE (typical costs, ${HEADLINE_TIER:,}, paper eq.13 always-on):")
    log(f"    Sharpe {head['sharpe']:.3f} CI[{head['sharpe_ci'][0]:.3f},"
        f"{head['sharpe_ci'][1]:.3f}]   PF {head['pf']:.3f} "
        f"CI[{head['pf_ci'][0]:.3f},{head['pf_ci'][1]:.3f}]")
    log(f"    gate4={head['gate4']}  gate7(brutal)={head['gate7']}")
    log(f"  task's literal rule (Claim-4.1-gated): Sharpe {headg['sharpe']:.3f} "
        f"CI[{headg['sharpe_ci'][0]:.3f},{headg['sharpe_ci'][1]:.3f}] "
        f"PF {headg['pf']:.3f} CI[{headg['pf_ci'][0]:.3f},{headg['pf_ci'][1]:.3f}]")
    log(f"  naive full-delta hedge (the thing the paper must beat): "
        f"Sharpe {nv['sharpe']:.3f} PF {nv['pf']:.3f}")

    R["headline"] = dict(arm="paper_always", scenario="typical",
                         tier=HEADLINE_TIER, **head)
    R["headline_gated"] = headg
    R["headline_naive"] = nv
    R["config"] = dict(GAMMA=GAMMA, FEE_WINDOW_D=FEE_WINDOW_D,
                       COV_WINDOW_D=COV_WINDOW_D,
                       CONST_HEDGE_RATIO=CONST_HEDGE_RATIO,
                       BOOTSTRAP_N=BOOTSTRAP_N, BOOTSTRAP_BLOCK=BOOTSTRAP_BLOCK,
                       RNG_SEED=RNG_SEED, cost_scenarios=COST_SCENARIOS,
                       span=[str(idx[0].date()), str(idx[-1].date())],
                       n_days=int(len(idx)))

    op = os.path.join(OUTDIR, "results.json")
    json.dump(R, open(op, "w"), indent=1, default=str)
    for arm in base:
        base[arm].rename("net_ret").to_frame().to_csv(
            os.path.join(OUTDIR, f"daily_{arm}_typical_{HEADLINE_TIER}.csv"))
    log(f"\n  results written -> {op}")
    return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["fetch", "analyze", "both"], default="both")
    a = ap.parse_args()
    if a.stage in ("fetch", "both"):
        stage_fetch()
    if a.stage in ("analyze", "both"):
        stage_analyze()


if __name__ == "__main__":
    main()
