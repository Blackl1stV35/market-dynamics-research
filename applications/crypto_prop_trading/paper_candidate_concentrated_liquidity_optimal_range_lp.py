"""Predictable-Loss-Optimal Concentrated Liquidity Provision (Uniswap v3) -- full-rigor test.

CANDIDATE
---------
Angle:      AMM/DEX liquidity provision (concentrated liquidity, LVR-aware).  A held, non-latency-
            competitive position: the LP sells convexity (predictable loss, PL / LVR) to arbitrageurs
            in exchange for swap fees; the strategy is the range width that maximises fee income net
            of PL and net of real gas / rebalancing cost.
Sources:    PRIMARY  Cartea, Drissi & Monga, "Decentralised Finance and Automated Market Making:
            Predictable Loss and Optimal Liquidity Provision", arXiv:2309.08431 (v3, 2024-06-13),
            SSRN 4273989, forthcoming SIAM J. Financial Mathematics -- closed-form optimal spread.
            BASELINE  Fan, Marmolejo-Cossio, Moroz, Neuder, Rao & Parkes, "Strategic Liquidity
            Provision in Uniswap v3", arXiv:2106.12033 (AFT 2023) -- tau-reset fixed-width rule.
            METHOD REFERENCE ONLY  Urusov, Berezovskiy & Yanovich, arXiv:2410.09983 -- its parametric
            liquidity-profile approximation is deliberately NOT used: the real Swap event carries the
            pool's exact in-range liquidity, so ground truth is used instead.

RULE (pre-registered, from the candidate spec; deviations disclosed inline)
-------------------------------------------------------------------------
Data: every real Uniswap v3 `Swap` event of each pool, decoded by hand from eth_getLogs
  (amount0 int256, amount1 int256, sqrtPriceX96 uint160, liquidity uint128, tick int24).
  P_t = 10^(d1-d0) / (sqrtPriceX96/2^96)^2  (token0 per token1; USDC per ETH for the primary pool).
  Per-swap LP fee  fee_s = feeTier * |amount_in|, amount_in = the POSITIVE of (amount0, amount1),
  converted to USD at P_t.
Pool profitability pi_t (Cartea et al. eq. for the empirical pi, "percentage of total fees paid by
  LTs relative to the size of the pool" per day):   pi_t = sum_{s in trailing 24h} fee_s / S_s,
  S_s = 2 * L_s / sqrtP_s  (the pool's full-range-equivalent size in token0 at that swap, from the
  Swap event's own `liquidity` field -- the pool's true in-range liquidity at that instant).
  DISCLOSED DEVIATION from the brief's literal "dpi_s = fee_s_usd / L_active,s": that quantity has
  units USD per raw-liquidity-unit and cannot be inserted into delta* = 4 gamma / (8 pi - sigma^2)
  (delta, gamma, sigma^2 are dimensionless per day); the paper's own normalisation by pool size
  2 kappa sqrt(Z) is used, still with the per-swap exact liquidity the brief asks for.
  sigma_t = realised vol of log P over the same trailing 24h (sum of squared log returns between
  consecutive swaps, expressed per day).  mu_t (skewed arm only) = log(P_t / P_{t-24h}).
TREATMENT (Cartea et al., Theorem 1 / Sec. 4.3, mu = 0):  once per day at 00:00 UTC, using only
  swaps with timestamp <= the decision instant,   delta*_t = 4 gamma / (8 pi_t - sigma_t^2),
  gamma = 5e-7 pre-registered PRIMARY (a gamma sweep is a secondary arm, never the gate).
  Range = P_t * exp(-/+ delta*/2), snapped outward to the pool's tick spacing; burn+re-mint centred
  on the current price at every daily re-solve AND whenever price leaves the range.  Guard: if
  8 pi_t <= sigma_t^2 (the paper's own no-LP condition) hold NO position that day (not clamped).
  Secondary: skewed form  delta_s* = (2 gamma + mu^2 sigma^2) / (4 pi - sigma^2/2 + mu (mu - sigma^2/2)),
  upper half-width delta_s*/2 + mu, lower delta_s*/2 - mu (paper eq. 37), mu causal.
BASELINE (Fan et al. tau-reset):  half-width tau in {200, 400, 800, 1600, 3200} ticks (pre-registered
  grid), re-mint centred on the current tick whenever |tick - centre| > tau; tau = inf = static full
  range (v2-equivalent) control.
P&L (per swap, USD):  in-range iff tickLower <= tick_s < tickUpper (Uniswap's half-open convention);
  fee share = L_own / (L_active + L_own) * fee_s (own liquidity dilutes the pool); position value
  from the standard v3 closed form; PL = position value minus the mint-time bundle held unchanged,
  reported explicitly.  Capital C = USD 100,000 per pool (pre-registered; 10k / 1M sensitivities).
COSTS (all real):  gas per rebalance = gasUsed * (baseFee + priorityFee)(block) * P_ETH, gasUsed from
  real NonfungiblePositionManager / pool receipts (data/uniswap_v3_lp/gas_units_measured.json,
  measured 2026-09-08 at 6 epochs; a rebalance = burn+collect + swap + mint), baseFee & priority-fee
  percentiles from eth_feeHistory at the actual rebalance block (pre-London: baseFee = 0 and the
  "reward" percentiles are the real tx gasPrice percentiles -- disclosed, never 0-gas).
  Rebalancing swap cost = pool fee tier on the traded amount + exact in-tick price impact from the
  pool's own liquidity at that block.
  OPTIMISTIC: min gasUsed per leg, zero priority fee, mid-price swap (no fee, no impact).
  TYPICAL:    median gasUsed, block's median priority fee, pool fee + exact impact.  GATE arm.
  PESSIMISTIC: p75 gasUsed, block's p75 priority fee, pool fee + 2x impact, +1 block latency.
  ZERO_COST: diagnostic only.
BENCHMARKS (pre-registered):  (a) hold the initial two-token bundle, (b) 50/50 daily-rebalanced,
  (c) static full-range LP (tau = inf arm), (d) USDC at the real Aave supply rate (DefiLlama v3
  apyBase on disk from 2023-02-06 = on-chain currentLiquidityRate; on-chain Aave v2
  currentLiquidityRate for 2021-05..2023-02, fetched here by eth_call at one block per day).

RIGOR GATE (identical to the sibling FX project's)
-------------------------------------------------
1 strictly causal; 2 full real span 2021-05-05 (v3 launch) .. fetch head, real costs, no cost-free
headline; 3 OOS by CALENDAR YEAR 2021..2026 (5.3 y); 4 95% moving-block bootstrap (L = 30 d,
B = 5000) on annualised Sharpe and daily profit factor -- CONFIRMED-eligible only if Sharpe CI low
> 0 AND PF CI low > 1; 5 fluke: drop the best calendar year, gate 4 must still hold; 6 explicit
bug-class checks (see the [BUG-CLASS CHECKS] section of the log).

DATA-PIPELINE TRAP (found live 2026-09-08): tenderly's public gateway silently truncated a
50,000-block eth_getLogs to 17 logs (its halves returned 52,515).  MANDATORY here: chunks <= 20,000
blocks and, per chunk, a split-half re-fetch whose (block, logIndex) key-set must equal the whole
chunk's -- loud failure otherwise; plus periodic cross-provider (mevblocker) agreement checks.

CODE REUSE (explicit)
---------------------
REUSED (adapted): the keyless stdlib JSON-RPC client, Swap topic0, hand-rolled log decode and the
  Binance cross-check idea of applications/problem14_lvr_bridge/fetch_uniswap_pool.py (branch
  applications/problem14-lvr-bridge).  REUSED IN STRUCTURE: block_bootstrap / gate / by_year / fluke
  / cost-scenario scaffolding of paper_candidate_quarterly_futures_cash_and_carry_convergence.py.
  REUSED AS DATA: data/defi_lending/defillama_aave_v3_usdc_eth_aa70268e.json (Aave benchmark),
  applications/problem19_mot_bridge/data_crypto/dvol_eth_daily.json (short-variance proxy),
  data/crypto_lowcap/ETHUSDT_1m.npz and data/crypto_perpbasis/ETHUSDT_spot_1h.csv (price decode
  cross-check ONLY).  NOT reused: problem7_statarb_*'s cost_model.py (CEX taker/maker fees).
BUILT FRESH: everything else (chunked+verified swap fetcher, decoding to compact arrays, pi/sigma
  estimators, tau-reset and optimal-width engines, v3 position maths, gas/impact cost model,
  benchmarks, statistics, bug harness).

Run (the order actually used on 2026-09-08; outputs in results_concentrated_liquidity_lp/):
  python paper_candidate_concentrated_liquidity_optimal_range_lp.py --fetch <POOL> --workers 4 --head 25929241
  python paper_candidate_concentrated_liquidity_optimal_range_lp.py --table <POOL>          (primary first: others price ETH off it)
  python paper_candidate_concentrated_liquidity_optimal_range_lp.py --fees ; ... --aave
  python paper_candidate_concentrated_liquidity_optimal_range_lp.py --run --pools USDC_WETH_005          -> results.json / run.log
  python paper_candidate_concentrated_liquidity_optimal_range_lp.py --diag                              -> results_restart_diag.json
  python paper_candidate_concentrated_liquidity_optimal_range_lp.py --run --pools USDC_WETH_030,WBTC_WETH_030,USDC_USDT_001 --out _controls

RUN NOTES (things learned while running, all disclosed; none changes a pre-registered rule)
  * tenderly's public gateway also caps a single eth_getLogs at 50,000 results (explicit error) -- the whole-chunk
    call recurses into THIRDS, the verification halves into halves, so the two fetches stay independent.
  * a 0.5%-of-capital "bankrupt" stop is applied when equity can no longer pay gas (a strategy that is bankrupt
    holds zero thereafter; returns are 0, not NaN).  A rebalancing swap below 0.5% of value is skipped (mint with the
    scarcer token) -- otherwise every daily re-mint would be charged a phantom swap.  One-time ERC-20 approval gas is
    not charged (negligible).
  * --diag re-runs the arms with a fresh USD 100k every Jan 1 (injections netted out of P&L) so each calendar year is
    measured even when an earlier year bankrupted the compounding book.  SECONDARY diagnostic, never the gate.
  * np.searchsorted with a Python-int needle on an int32 column silently up-casts the whole column per call
    (44 ms on 11.6M rows); the needle is cast to the column dtype.  Results are identical, runtime 90x lower.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "uniswap_v3_lp"
DATA.mkdir(parents=True, exist_ok=True)
DEFI = ROOT / "data" / "defi_lending"
DVOL_ETH = ROOT / "applications" / "problem19_mot_bridge" / "data_crypto" / "dvol_eth_daily.json"
ETH1M = ROOT / "data" / "crypto_lowcap" / "ETHUSDT_1m.npz"
ETH1H = ROOT / "data" / "crypto_perpbasis" / "ETHUSDT_spot_1h.csv"
RES = HERE / "results_concentrated_liquidity_lp"
RES.mkdir(exist_ok=True)
_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# --------------------------------------------------------------------------- pools (verified live in fetch stage)
POOLS = {
    "USDC_WETH_005": dict(address="0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640", fee_ppm=500, spacing=10,
                          d0=6, d1=18, t0="USDC", t1="WETH", usd="t0", role="PRIMARY"),
    "USDC_WETH_030": dict(address="0x8ad599c3a0ff1de082011efddc58f1908eb6e6d8", fee_ppm=3000, spacing=60,
                          d0=6, d1=18, t0="USDC", t1="WETH", usd="t0", role="same-pair robustness arm"),
    "WBTC_WETH_030": dict(address="0xcbcdf9626bc03e24f779434178a73a0b4bad62ed", fee_ppm=3000, spacing=60,
                          d0=8, d1=18, t0="WBTC", t1="WETH", usd="t1_eth", role="low-flow stress case"),
    "USDC_USDT_001": dict(address="0x3416cf6c708da44db2624d63ea0aaef7113527c6", fee_ppm=100, spacing=1,
                          d0=6, d1=6, t0="USDC", t1="USDT", usd="t0", role="near-zero-convexity control"),
}
TOKENS = {"USDC": "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48", "WETH": "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2",
          "WBTC": "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599", "USDT": "0xdac17f958d2ee523a2206206994597c13d831ec7"}
# (the prior attempt's WBTC entry ended in ...c3f9 -- a typo caught live by verify_pool_live() on 2026-09-08, bug-class 5)
SWAP_TOPIC = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
V3_FACTORY_BLOCK = 12369621          # Uniswap v3 factory deployment (2021-05-04); no pool can have a swap before it
LONDON_BLOCK = 12965000              # EIP-1559 activation: baseFeePerGas exists from here
CHUNK = 20_000                       # HARD cap, see the data-pipeline trap in the docstring
Q96 = 2.0 ** 96
LN_TICK = math.log(1.0001)
MIN_TICK, MAX_TICK = -887272, 887272

RPC_ENDPOINTS = [
    {"url": "https://gateway.tenderly.co/public/mainnet", "max_range": 20000, "name": "tenderly"},
    {"url": "https://rpc.mevblocker.io", "max_range": 10000, "name": "mevblocker"},
]
_HEADERS = {"Content-Type": "application/json", "Accept-Encoding": "gzip, deflate",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-probe/1.0"}


# --------------------------------------------------------------------------- JSON-RPC client (stdlib only)
def _post_json(url: str, payload, timeout: float = 120.0):
    """gzip transport (measured live 2026-09-08: 6.2 MB of Swap logs -> 0.88 MB on the wire, 20.2 s -> 4.2 s)."""
    import gzip, zlib
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=_HEADERS, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            status = resp.status
            enc = resp.headers.get("Content-Encoding", "")
    except urllib.error.HTTPError as e:
        raw = e.read()
        status = e.code
        enc = e.headers.get("Content-Encoding", "") if e.headers else ""
    except Exception as e:  # noqa: BLE001
        return None, None, f"{type(e).__name__}: {e}"
    try:
        if enc == "gzip":
            raw = gzip.decompress(raw)
        elif enc == "deflate":
            raw = zlib.decompress(raw)
    except Exception as e:  # noqa: BLE001
        return status, None, f"decompress {type(e).__name__}: {e}"
    try:
        return status, json.loads(raw), None
    except json.JSONDecodeError:
        return status, None, raw[:300].decode(errors="replace")


def rpc(method: str, params: list, ep: dict | None = None, retries: int = 6):
    eps = [ep] if ep else RPC_ENDPOINTS
    last = None
    for attempt in range(retries):
        for e in eps:
            st, body, raw = _post_json(e["url"], {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
            if body is not None and "result" in body:
                return body["result"], e["name"]
            last = body.get("error") if isinstance(body, dict) else raw
            if isinstance(last, dict) and "more than" in json.dumps(last):
                raise RuntimeError(f"RPC {method} failed on all endpoints: {last}")   # deterministic result cap: no point retrying
            if st == 429:                       # rate-limited: back off hard before touching this provider again
                time.sleep(6.0 + 4.0 * attempt)
        time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"RPC {method} failed on all endpoints: {last}")


def rpc_batch(calls: list[tuple[str, list]], ep: dict | None = None, retries: int = 4) -> list:
    """Batch JSON-RPC (supported by both providers, verified live). Returns results in order."""
    eps = [ep] if ep else RPC_ENDPOINTS
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(calls)]
    last = None
    for attempt in range(retries):
        for e in eps:
            st, body, raw = _post_json(e["url"], payload, timeout=180)
            if isinstance(body, list) and len(body) == len(calls) and all("result" in b for b in body):
                body.sort(key=lambda b: b["id"])
                return [b["result"] for b in body]
            last = raw if body is None else str(body)[:300]
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"batch RPC failed: {last}")


def eth_call(to: str, data: str, block="latest") -> str:
    return rpc("eth_call", [{"to": to, "data": data}, block if isinstance(block, str) else hex(block)])[0]


def get_logs(address: str, a: int, b: int, ep: dict, parts: int = 3) -> list[dict]:
    """All Swap logs of `address` in [a, b] from ONE provider, splitting at its own max range.

    Tenderly's public gateway caps a single eth_getLogs at 50,000 results and returns an explicit error
    ('Query returned more than 50000 results', measured live 2026-09-08 on chunk [14949621, 14969620] = 51,030
    swaps).  On that error the range is split into `parts` sub-ranges recursively.  The whole-chunk path uses
    thirds and the verification path uses halves, so the two decompositions never coincide and the split re-fetch
    stays an independent check."""
    out = []
    x = a
    while x <= b:
        y = min(x + ep["max_range"] - 1, b)
        try:
            res, _ = rpc("eth_getLogs", [{"address": address, "topics": [SWAP_TOPIC], "fromBlock": hex(x), "toBlock": hex(y)}], ep=ep)
        except RuntimeError as e:
            if "more than" in str(e) and y > x:
                n = max(2, parts)
                step = (y - x + 1) // n
                bounds = [x + i * step for i in range(n)] + [y + 1]
                for i in range(n):
                    out.extend(get_logs(address, bounds[i], bounds[i + 1] - 1, ep, parts))
                x = y + 1
                continue
            raise
        out.extend(res)
        x = y + 1
    return out


# --------------------------------------------------------------------------- decode
def decode_logs(logs: list[dict], pool: dict) -> dict:
    """Decode Swap logs to compact arrays (token units, float64).  Reorg'd (removed) logs dropped."""
    n = len(logs)
    blk = np.empty(n, np.int64); li = np.empty(n, np.int32); ts = np.empty(n, np.int64)
    a0 = np.empty(n, np.float64); a1 = np.empty(n, np.float64); sp = np.empty(n, np.float64)
    L = np.empty(n, np.float64); tk = np.empty(n, np.int32)
    k = 0
    for lg in logs:
        if lg.get("removed"):
            continue
        d = bytes.fromhex(lg["data"][2:])
        if len(d) != 160:
            raise ValueError(f"unexpected Swap data length {len(d)} at {lg['transactionHash']}")
        blk[k] = int(lg["blockNumber"], 16)
        li[k] = int(lg["logIndex"], 16)
        ts[k] = int(lg["blockTimestamp"], 16) if "blockTimestamp" in lg else -1
        a0[k] = int.from_bytes(d[0:32], "big", signed=True) / 10 ** pool["d0"]
        a1[k] = int.from_bytes(d[32:64], "big", signed=True) / 10 ** pool["d1"]
        sp[k] = int.from_bytes(d[64:96], "big", signed=False) / Q96
        L[k] = float(int.from_bytes(d[96:128], "big", signed=False))
        tk[k] = int.from_bytes(d[128:160], "big", signed=True)
        k += 1
    return dict(block=blk[:k], logidx=li[:k], ts=ts[:k], amount0=a0[:k], amount1=a1[:k], sqrtp=sp[:k], liq=L[:k], tick=tk[:k])


# --------------------------------------------------------------------------- fetch stage
def verify_pool_live(key: str) -> dict:
    """Bug-class (5): token0/token1/fee/tickSpacing read live from the pool contract, compared to config."""
    p = POOLS[key]
    t0 = "0x" + eth_call(p["address"], "0x0dfe1681")[-40:]
    t1 = "0x" + eth_call(p["address"], "0xd21220a7")[-40:]
    fee = int(eth_call(p["address"], "0xddca3f43"), 16)
    spc = int(eth_call(p["address"], "0xd0c93a7c"), 16)
    ok = (t0 == TOKENS[p["t0"]] and t1 == TOKENS[p["t1"]] and fee == p["fee_ppm"] and spc == p["spacing"])
    out = dict(token0=t0, token1=t1, fee=fee, tickSpacing=spc, config_matches=ok, checked_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    if not ok:
        raise RuntimeError(f"pool config mismatch for {key}: {out}")
    return out


def fetch_chunk(pool: dict, a: int, b: int, xprov: bool) -> tuple[dict, dict]:
    """Fetch [a,b] whole + as two halves; key-sets must be identical (silent-truncation guard)."""
    T, M = RPC_ENDPOINTS[0], RPC_ENDPOINTS[1]
    mid = (a + b) // 2
    last_err = None
    for attempt in range(3):
        try:
            whole = get_logs(pool["address"], a, b, T, parts=3)
            lo = get_logs(pool["address"], a, mid, T, parts=2)
            hi = get_logs(pool["address"], mid + 1, b, T, parts=2)
            kw = {(l["blockNumber"], l["logIndex"]) for l in whole}
            kh = {(l["blockNumber"], l["logIndex"]) for l in lo} | {(l["blockNumber"], l["logIndex"]) for l in hi}
            info = dict(n=len(whole), n_lo=len(lo), n_hi=len(hi), keyset_equal=(kw == kh), attempt=attempt + 1)
            if kw != kh:
                last_err = f"split-half mismatch in [{a},{b}]: whole {len(whole)} vs halves {len(lo)}+{len(hi)}"
                time.sleep(2)
                continue
            if xprov:
                other = get_logs(pool["address"], a, b, M, parts=2)
                ko = {(l["blockNumber"], l["logIndex"]) for l in other}
                info["xprov_equal"] = (ko == kw)
                info["xprov_n"] = len(other)
                if ko != kw:
                    last_err = f"cross-provider mismatch in [{a},{b}]: tenderly {len(whole)} vs mevblocker {len(other)}"
                    time.sleep(2)
                    continue
            whole.sort(key=lambda l: (int(l["blockNumber"], 16), int(l["logIndex"], 16)))
            arrs = decode_logs(whole, pool)
            if (arrs["ts"] < 0).any():
                # older logs without blockTimestamp: fill from eth_getBlockByNumber (batched)
                miss = np.unique(arrs["block"][arrs["ts"] < 0]).tolist()
                tsmap = {}
                for i in range(0, len(miss), 25):
                    res = rpc_batch([("eth_getBlockByNumber", [hex(x), False]) for x in miss[i:i + 25]])
                    for x, r in zip(miss[i:i + 25], res):
                        tsmap[x] = int(r["timestamp"], 16)
                for i in np.where(arrs["ts"] < 0)[0]:
                    arrs["ts"][i] = tsmap[int(arrs["block"][i])]
                info["ts_backfilled_blocks"] = len(miss)
            return arrs, info
        except Exception as e:  # noqa: BLE001
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"chunk [{a},{b}] FAILED verification after 3 attempts: {last_err}")


def fetch_pool(key: str, workers: int = 4, head: int | None = None) -> None:
    pool = POOLS[key]
    pdir = DATA / key
    cdir = pdir / "chunks"
    cdir.mkdir(parents=True, exist_ok=True)
    mpath = pdir / "manifest.json"
    man = json.loads(mpath.read_text()) if mpath.exists() else {}
    if "live_check" not in man:
        man["live_check"] = verify_pool_live(key)
    if head is None:
        head = man.get("head") or int(rpc("eth_blockNumber", [])[0], 16)
    man["head"] = head
    man["start"] = V3_FACTORY_BLOCK
    man["chunk"] = CHUNK
    man.setdefault("chunks", {})
    mpath.write_text(json.dumps(man, indent=1))
    starts = list(range(V3_FACTORY_BLOCK, head + 1, CHUNK))
    todo = [a for a in starts if str(a) not in man["chunks"] or not man["chunks"][str(a)].get("keyset_equal")]
    log(f"[fetch {key}] head {head}, {len(starts)} chunks of {CHUNK}, {len(todo)} to do, {workers} workers")
    lock = threading.Lock()
    t0 = time.time()

    def work(a):
        b = min(a + CHUNK - 1, head)
        xprov = ((a - V3_FACTORY_BLOCK) // CHUNK) % 10 == 0
        arrs, info = fetch_chunk(pool, a, b, xprov)
        np.savez(cdir / f"{a}.npz", **arrs)
        return a, info

    # a chunk that fails verification/RPC is logged and re-queued for a later pass (never silently skipped, never
    # allowed to kill the main thread while workers keep running with a frozen manifest)
    for pas in range(4):
        if not todo:
            break
        failed = []
        done = 0
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(work, a): a for a in todo}
            for f in as_completed(futs):
                a = futs[f]
                try:
                    a, info = f.result()
                except Exception as e:  # noqa: BLE001
                    failed.append(a)
                    log(f"  {key}: chunk [{a}] FAILED pass {pas + 1}: {type(e).__name__}: {str(e)[:160]}")
                    continue
                with lock:
                    man["chunks"][str(a)] = info
                    done += 1
                    if done % 10 == 0 or done == len(todo):
                        mpath.write_text(json.dumps(man, indent=1))
                        el = time.time() - t0
                        log(f"  {key}: pass {pas + 1} {done}/{len(todo)} chunks ({el/60:.1f} min, {el/done*(len(todo)-done)/60:.1f} min left), "
                            f"last [{a}] n={info['n']} halves {info['n_lo']}+{info['n_hi']} xprov={info.get('xprov_equal', '-')}")
        mpath.write_text(json.dumps(man, indent=1))
        todo = failed
        if todo:
            log(f"  {key}: {len(todo)} chunks failed in pass {pas + 1}; retrying after 30 s")
            time.sleep(30)
    if todo:
        raise RuntimeError(f"{key}: {len(todo)} chunks still unverified after 4 passes: {todo[:10]}")
    consolidate(key)


COLS = ["block", "logidx", "ts", "amount0", "amount1", "sqrtp", "liq", "tick"]


def consolidate(key: str) -> None:
    """Concatenate chunk files into per-column .npy (memory-mappable), sorted by (block, logIndex)."""
    pdir = DATA / key
    man = json.loads((pdir / "manifest.json").read_text())
    starts = sorted(int(k) for k in man["chunks"])
    sizes = [man["chunks"][str(a)]["n"] for a in starts]
    N = sum(sizes)
    outs = {}
    dtypes = dict(block=np.int64, logidx=np.int32, ts=np.int64, amount0=np.float64, amount1=np.float64,
                  sqrtp=np.float64, liq=np.float64, tick=np.int32)
    for c in COLS:
        outs[c] = np.lib.format.open_memmap(pdir / f"{c}.npy", mode="w+", dtype=dtypes[c], shape=(N,))
    pos = 0
    for a, n in zip(starts, sizes):
        z = np.load(pdir / "chunks" / f"{a}.npz")
        m = len(z["block"])
        if m != n:
            raise RuntimeError(f"chunk {a}: manifest n={n} but file has {m}")
        for c in COLS:
            outs[c][pos:pos + m] = z[c]
        pos += m
    # blocks must be non-decreasing across chunk boundaries (chunks are disjoint, ascending)
    blk = outs["block"]
    if N > 1 and not bool(np.all(np.diff(blk[:]) >= 0)):
        raise RuntimeError("consolidated block column not sorted")
    for c in COLS:
        outs[c].flush()
        del outs[c]
    man["consolidated_n"] = int(N)
    (pdir / "manifest.json").write_text(json.dumps(man, indent=1))
    log(f"[consolidate {key}] {N:,} swaps -> {pdir}")


def load_pool(key: str) -> dict:
    pdir = DATA / key
    d = {c: np.load(pdir / f"{c}.npy", mmap_mode="r") for c in COLS}
    d["manifest"] = json.loads((pdir / "manifest.json").read_text())
    d["pool"] = POOLS[key]
    d["key"] = key
    return d


# ===========================================================================
#                                  ENGINE
# ===========================================================================
DAY = 86_400
CAPITAL = 100_000.0                  # pre-registered; 10k / 1M as sensitivities (primary arm, TYPICAL only)
GAMMA_PRIMARY = 5e-7                 # Cartea et al. Sec. 5.1 (their regression estimate, 1-minute repositioning)
GAMMA_SWEEP = [5e-7, 2e-6, 1e-5, 5e-5, 2e-4, 1e-3]
TAU_GRID = [200, 400, 800, 1600, 3200]
BOOT_B = 5000
BOOT_L = 30
SEED = 20260908
GATE_SCENARIO = "TYPICAL"
GAS_EPOCHS = {"2021-10": dt.datetime(2021, 10, 15, tzinfo=dt.timezone.utc), "2022-06": dt.datetime(2022, 6, 15, tzinfo=dt.timezone.utc),
              "2023-06": dt.datetime(2023, 6, 15, tzinfo=dt.timezone.utc), "2024-06": dt.datetime(2024, 6, 15, tzinfo=dt.timezone.utc),
              "2025-06": dt.datetime(2025, 6, 15, tzinfo=dt.timezone.utc), "2026-09": dt.datetime(2026, 9, 7, tzinfo=dt.timezone.utc)}
COST_SCENARIOS = {
    # gas_pct: which measured gasUsed percentile per leg; prio: feeHistory reward percentile (None = zero priority fee,
    # pre-London falls back to the p25 gasPrice because there is no such thing as zero gas then); fee_mult multiplies
    # the pool fee tier on the rebalancing swap; imp_mult multiplies the exact single-tick price impact; latency in blocks.
    "OPTIMISTIC":  dict(gas_pct="min",    prio=None, fee_mult=0.0, imp_mult=0.0, latency=1),
    "TYPICAL":     dict(gas_pct="median", prio=50,   fee_mult=1.0, imp_mult=1.0, latency=1),
    "PESSIMISTIC": dict(gas_pct="p75",    prio=75,   fee_mult=1.0, imp_mult=2.0, latency=2),
    "ZERO_COST":   dict(gas_pct=None,     prio=None, fee_mult=0.0, imp_mult=0.0, latency=1),
}
NON_GRADEABLE = {"ZERO_COST", "OPTIMISTIC"}


# --------------------------------------------------------------------------- compact engine table
TCOLS = ["ts", "block", "tick", "liq", "fee0", "fee1", "sqrtp", "usd0", "usd1"]


def build_table(key: str, tag: str = "table", chunk_prefix: bool = False) -> None:
    """Consolidated per-column .npy -> compact engine table (float32 where 7 digits suffice, float64 for sqrtp).

    fee0/fee1: LP fee of each swap in HUMAN units of the token that entered the pool (feeTier * |amount_in|,
    validated on-chain against feeGrowthGlobal, see data/uniswap_v3_lp/fee_convention_check_*.json).
    usd0/usd1: USD value of one human unit of token0 / token1 at that swap (pool-derived; the ETH leg of the
    WBTC/WETH and USDC/USDT pools uses the PRIMARY pool's own USDC/ETH price at the last block <= the swap block).
    chunk_prefix=True builds from the contiguous prefix of chunk files on disk (dev / partial-history mode).
    """
    p = POOLS[key]
    pdir = DATA / key
    if chunk_prefix:
        man = json.loads((pdir / "manifest.json").read_text())
        starts = []
        a = V3_FACTORY_BLOCK
        while (pdir / "chunks" / f"{a}.npz").exists() and man["chunks"].get(str(a), {}).get("keyset_equal"):
            starts.append(a)                    # only manifest-VERIFIED chunks, contiguous from the factory block
            a += CHUNK
        cols = {c: [] for c in COLS}
        for a in starts:
            z = np.load(pdir / "chunks" / f"{a}.npz")
            for c in COLS:
                cols[c].append(z[c])
        src = {c: np.concatenate(cols[c]) for c in COLS}
        log(f"[table {key}/{tag}] dev prefix: {len(starts)} chunks, {len(src['block']):,} swaps")
    else:
        src = {c: np.load(pdir / f"{c}.npy", mmap_mode="r") for c in COLS}
    N = len(src["block"])
    tdir = pdir / tag
    tdir.mkdir(exist_ok=True)
    out = {c: np.lib.format.open_memmap(tdir / f"{c}.npy", mode="w+", dtype=(np.float64 if c == "sqrtp" else np.int32 if c in ("ts", "block", "tick") else np.float32), shape=(N,)) for c in TCOLS}
    eth = None
    if p["usd"] != "t0":
        prim = load_table("USDC_WETH_005", tag)
        eth = prim
    fee = p["fee_ppm"] / 1e6
    scale = 10.0 ** (p["d1"] - p["d0"])
    B = 1_000_000
    for i in range(0, N, B):
        sl = slice(i, min(i + B, N))
        blk = np.asarray(src["block"][sl]); sp = np.asarray(src["sqrtp"][sl])
        a0 = np.asarray(src["amount0"][sl]); a1 = np.asarray(src["amount1"][sl])
        px = scale / (sp * sp)                      # token0 per token1, human units (USDC per ETH for the primary)
        if p["usd"] == "t0":
            usd1 = px; usd0 = np.ones_like(px)
        else:                                       # t1 = WETH priced by the primary pool at the last block <= this block
            j = np.searchsorted(eth["block"], blk, side="right") - 1
            j = np.clip(j, 0, len(eth["block"]) - 1)
            ethusd = eth["usd1"][j].astype(np.float64)
            usd1 = ethusd; usd0 = ethusd / px
        out["ts"][sl] = src["ts"][sl]; out["block"][sl] = blk; out["tick"][sl] = src["tick"][sl]
        out["liq"][sl] = src["liq"][sl]; out["sqrtp"][sl] = sp
        out["fee0"][sl] = np.where(a0 > 0, a0 * fee, 0.0)
        out["fee1"][sl] = np.where(a1 > 0, a1 * fee, 0.0)
        out["usd0"][sl] = usd0; out["usd1"][sl] = usd1
    for c in TCOLS:
        out[c].flush()
    meta = dict(n=int(N), built_utc=dt.datetime.now(dt.timezone.utc).isoformat(), first_ts=int(src["ts"][0]), last_ts=int(src["ts"][N - 1]),
                first_block=int(src["block"][0]), last_block=int(src["block"][N - 1]), chunk_prefix=chunk_prefix)
    (tdir / "meta.json").write_text(json.dumps(meta, indent=1))
    log(f"[table {key}/{tag}] {N:,} swaps {dt.datetime.fromtimestamp(meta['first_ts'], dt.timezone.utc):%Y-%m-%d} .. "
        f"{dt.datetime.fromtimestamp(meta['last_ts'], dt.timezone.utc):%Y-%m-%d}")


def load_table(key: str, tag: str = "table") -> dict:
    tdir = DATA / key / tag
    T = {c: np.load(tdir / f"{c}.npy", mmap_mode="r") for c in TCOLS}
    # block / ts / tick are searched and scanned on every exit-reset: np.searchsorted on a memmap costs ~3.6 ms per
    # call (profiled), so these three int32 columns (~46 MB each for 11.6M swaps) live in RAM; the rest stay memmapped.
    for c in ("block", "ts", "tick"):
        T[c] = np.array(T[c])
    T["meta"] = json.loads((tdir / "meta.json").read_text())
    T["pool"] = POOLS[key]; T["key"] = key
    return T


# --------------------------------------------------------------------------- gas-price + Aave samplers (real, cached)
def _midnights(t_first: int, t_last: int) -> np.ndarray:
    d0 = (t_first // DAY + 1) * DAY
    return np.arange(d0, t_last + 1, DAY, dtype=np.int64)


def fetch_fee_history(T: dict, hours: int = 6) -> dict:
    """eth_feeHistory sampled every `hours` h at the first block >= the sample instant (block located from the
    primary pool's own swap timestamps).  Per sample: mean baseFee and median reward p25/p50/p75 over 4 blocks.
    Pre-London: baseFee = 0 and the reward percentiles are the real tx gasPrice percentiles (verified live)."""
    path = DATA / f"fee_history_{hours}h.json"
    cache = json.loads(path.read_text()) if path.exists() else {"samples": {}}
    ts = T["ts"]; blk = T["block"]
    targets = np.arange((int(ts[0]) // DAY) * DAY, int(ts[-1]) + 1, hours * 3600, dtype=np.int64)
    todo = [int(t) for t in targets if str(int(t)) not in cache["samples"]]
    log(f"[feeHistory] {len(targets)} targets, {len(todo)} to fetch")
    for i in range(0, len(todo), 20):
        grp = todo[i:i + 20]
        blocks = []
        for t in grp:
            j = int(np.searchsorted(ts, t, side="left"))
            j = min(j, len(ts) - 1)
            blocks.append(int(blk[j]))
        res = rpc_batch([("eth_feeHistory", [hex(4), hex(b), [25, 50, 75]]) for b in blocks])
        for t, b, r in zip(grp, blocks, res):
            base = [int(x, 16) / 1e9 for x in r["baseFeePerGas"][:4]]
            rew = np.array([[int(x, 16) / 1e9 for x in row] for row in r["reward"]], dtype=float)
            cache["samples"][str(t)] = dict(block=b, base=float(np.mean(base)), r25=float(np.median(rew[:, 0])),
                                            r50=float(np.median(rew[:, 1])), r75=float(np.median(rew[:, 2])))
        if (i // 20) % 10 == 0:
            path.write_text(json.dumps(cache))
            log(f"  feeHistory {i + len(grp)}/{len(todo)}")
        time.sleep(0.2)
    cache["fetched_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    path.write_text(json.dumps(cache))
    return cache


def load_fee_history(hours: int = 6) -> dict:
    cache = json.loads((DATA / f"fee_history_{hours}h.json").read_text())
    ks = sorted(int(k) for k in cache["samples"])
    S = cache["samples"]
    return dict(ts=np.array(ks, dtype=np.int64), base=np.array([S[str(k)]["base"] for k in ks]),
                r25=np.array([S[str(k)]["r25"] for k in ks]), r50=np.array([S[str(k)]["r50"] for k in ks]),
                r75=np.array([S[str(k)]["r75"] for k in ks]))


AAVE_V2_POOL = "0x7d2768de32b0b80b7a3454c06bdac94a69ddc7a9"
AAVE_V3_START = dt.datetime(2023, 2, 6, tzinfo=dt.timezone.utc)


def fetch_aave_v2_daily(T: dict) -> dict:
    """Aave v2 LendingPool.getReserveData(USDC).currentLiquidityRate (ray, APR) by eth_call at the first block of
    each UTC day from the pool's first day up to the day before the DefiLlama v3 series starts (2023-02-06)."""
    path = DATA / "aave_v2_usdc_liquidity_rate_daily.json"
    cache = json.loads(path.read_text()) if path.exists() else {"days": {}}
    ts = T["ts"]; blk = T["block"]
    days = [int(d) for d in _midnights(int(ts[0]) - DAY, int(AAVE_V3_START.timestamp()) - 1)]
    todo = [d for d in days if str(d) not in cache["days"]]
    log(f"[aave v2] {len(days)} days, {len(todo)} to fetch")
    data = "0x35ea6a75" + "0" * 24 + TOKENS["USDC"][2:]
    for i in range(0, len(todo), 20):
        grp = todo[i:i + 20]
        blocks = [int(blk[min(int(np.searchsorted(ts, d, side="left")), len(ts) - 1)]) for d in grp]
        res = rpc_batch([("eth_call", [{"to": AAVE_V2_POOL, "data": data}, hex(b)]) for b in blocks])
        for d, b, r in zip(grp, blocks, res):
            w = [int(r[2 + 64 * k:2 + 64 * (k + 1)], 16) for k in range(6)]
            cache["days"][str(d)] = dict(block=b, liquidity_rate_apr=w[3] / 1e27)
        time.sleep(0.2)
    cache["fetched_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    path.write_text(json.dumps(cache))
    return cache


def load_aave_daily() -> dict:
    """Daily USDC supply growth factor, keyed by UTC midnight: v2 on-chain APR (compounded daily) before 2023-02-06,
    DefiLlama Aave v3 apyBase (an APY; daily factor (1+apy)^(1/365)) from 2023-02-06 (series on disk, 23:01 UTC stamps
    -> applied to the following UTC day)."""
    out = {}
    v2 = json.loads((DATA / "aave_v2_usdc_liquidity_rate_daily.json").read_text())["days"]
    for k, v in v2.items():
        out[int(k)] = 1.0 + v["liquidity_rate_apr"] / 365.0
    v3 = json.loads((DEFI / "defillama_aave_v3_usdc_eth_aa70268e.json").read_text())["data"]
    for row in v3:
        t = dt.datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
        d = int((t + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
        if row.get("apyBase") is not None:
            out[d] = (1.0 + row["apyBase"] / 100.0) ** (1.0 / 365.0)
    return out


# --------------------------------------------------------------------------- Uniswap v3 position maths (raw units)
def tick_sqrt(t: float) -> float:
    return 1.0001 ** (t / 2.0)


def unit_amounts(tl: int, th: int, s):
    """Raw token0/token1 amounts per unit of liquidity for range [tl, th) at sqrt-price s (scalar or array)."""
    sl, sh = tick_sqrt(tl), tick_sqrt(th)
    s = np.clip(s, sl, sh)
    return 1.0 / s - 1.0 / sh, s - sl


def snap_range(center_tick: float, half_lo: float, half_hi: float, spacing: int) -> tuple[int, int]:
    """Snap [center - half_lo, center + half_hi] (fractional ticks) OUTWARD to the pool's tick spacing.
    Guarantees at least one spacing on each side of the centre and tl < th."""
    tl = int(math.floor((center_tick - half_lo) / spacing) * spacing)
    th = int(math.ceil((center_tick + half_hi) / spacing) * spacing)
    if tl >= center_tick:
        tl -= spacing
    if th <= center_tick:
        th += spacing
    tl = max(tl, int(math.ceil(MIN_TICK / spacing) * spacing))
    th = min(th, int(math.floor(MAX_TICK / spacing) * spacing))
    return tl, th


def swap_impact(x_usd: float, sell_token0: bool, s: float, L: float, usd0: float, usd1: float, d0: int, d1: int) -> float:
    """Exact single-tick price impact fraction of trading x_usd through the pool at sqrt-price s with active
    liquidity L (fee already removed from the input)."""
    if x_usd <= 0 or L <= 0:
        return 0.0
    if sell_token0:
        dx = x_usd / usd0 * 10 ** d0
        return dx * s / (L + dx * s)
    dy = x_usd / usd1 * 10 ** d1
    return dy / (L * s + dy)


# --------------------------------------------------------------------------- per-day estimators (all causal)
def daily_inputs(T: dict) -> dict:
    """For each UTC midnight t_d: pi (prior day fees / 2 L sqrtP per swap, summed), sigma2 (sum of squared 1-min
    log returns of the pool rate over the prior day), mu (prior-day log return), plus mark index (last swap with
    ts < t_d) and the ETH/USD price at the mark."""
    ts = T["ts"]; N = len(ts)
    t0 = int(ts[0]); t1 = int(ts[-1])
    days = _midnights(t0, t1)                       # decision instants; day d covers [days[d], days[d+1])
    dayidx = np.searchsorted(days, ts, side="right") - 1          # -1 for swaps before the first midnight
    p = T["pool"]
    # pi: sum over swaps of fee_usd / S_usd,  S_usd = 2 L sqrtP / 10^d1 * usd1
    B = 1_000_000
    pi_day = np.zeros(len(days) + 1)
    vol_day = np.zeros(len(days) + 1); fee_day = np.zeros(len(days) + 1); n_day = np.zeros(len(days) + 1)
    for i in range(0, N, B):
        sl = slice(i, min(i + B, N))
        fee_usd = T["fee0"][sl].astype(np.float64) * T["usd0"][sl] + T["fee1"][sl].astype(np.float64) * T["usd1"][sl]
        S_usd = 2.0 * T["liq"][sl].astype(np.float64) * T["sqrtp"][sl] / 10 ** p["d1"] * T["usd1"][sl]
        ok = S_usd > 0
        di = dayidx[sl] + 1                            # shift so that -1 -> bin 0 (pre-first-midnight)
        pi_day += np.bincount(di[ok], weights=(fee_usd[ok] / S_usd[ok]), minlength=len(days) + 1)
        fee_day += np.bincount(di, weights=fee_usd, minlength=len(days) + 1)
        vol_day += np.bincount(di, weights=fee_usd / (p["fee_ppm"] / 1e6), minlength=len(days) + 1)
        n_day += np.bincount(di, minlength=len(days) + 1)
    # 1-minute pool rate series (last swap in each minute, forward-filled) for sigma
    minute0 = t0 // 60
    nmin = t1 // 60 - minute0 + 1
    logpx = np.full(nmin, np.nan)
    for i in range(0, N, B):
        sl = slice(i, min(i + B, N))
        m = (ts[sl] // 60 - minute0).astype(np.int64)
        lp = np.log(10.0 ** (p["d1"] - p["d0"]) / (T["sqrtp"][sl] ** 2))
        last = np.r_[np.where(np.diff(m) != 0)[0], len(m) - 1]   # last swap of each minute (ts is sorted)
        logpx[m[last]] = lp[last]                      # a minute spanning two blocks is overwritten by the later block
    # forward fill
    idx = np.where(~np.isnan(logpx), np.arange(nmin), 0)
    np.maximum.accumulate(idx, out=idx)
    logpx = logpx[idx]
    r2 = np.diff(logpx) ** 2                           # r2[k] = return of minute k+1
    r2 = np.concatenate([[0.0], r2])
    minday = ((np.arange(nmin) + minute0) * 60 // DAY) - (days[0] // DAY) + 1   # minute -> day bin (+1 shift)
    minday = np.clip(minday, 0, len(days))
    sig2_day = np.bincount(minday, weights=r2, minlength=len(days) + 1)
    mark = np.searchsorted(ts, days, side="left") - 1            # last swap with ts < t_d
    # decision at days[d] uses bin d (the prior calendar day [days[d-1], days[d]) is bin index (d-1)+1 = d)
    out = dict(days=days, mark=mark, pi=pi_day[:len(days)], sigma2=sig2_day[:len(days)], fee_usd=fee_day[:len(days)],
               vol_usd=vol_day[:len(days)], n_swaps=n_day[:len(days)])
    lp_at = np.log(10.0 ** (p["d1"] - p["d0"]) / (T["sqrtp"][np.clip(mark, 0, N - 1)] ** 2))
    mu = np.zeros(len(days)); mu[1:] = lp_at[1:] - lp_at[:-1]
    out["mu"] = mu
    out["valid"] = mark >= 0
    out["valid"][0] = False                                    # first midnight has no complete prior day
    return out


# --------------------------------------------------------------------------- policies
class Policy:
    name = "base"
    def __init__(self, **kw): self.__dict__.update(kw)
    def initial(self, ctx): return None            # range for the first mint, or None
    def daily(self, d, ctx): return ("keep", None)   # ("remint", (tl,th)) | ("keep", None) | ("no_lp", None) | ("rebalance5050", None)
    def on_exit(self, d, ctx): return None         # new range after an exit trigger (None = do not re-mint)
    def trigger(self, ticks, pos): return np.zeros(len(ticks), bool)


class TauReset(Policy):
    """Fan et al. tau-reset: mint [c - tau, c + tau] (snapped outward), reset when |tick - c| > tau.  tau=None -> static full range."""
    def __init__(self, tau, spacing):
        self.tau, self.spacing = tau, spacing
        self.name = "tau_inf_fullrange" if tau is None else f"tau_{tau}"
    def _range(self, ctx):
        if self.tau is None:
            return snap_range(ctx["tick"], 1e9, 1e9, self.spacing)
        return snap_range(ctx["tick"], self.tau, self.tau, self.spacing)
    def initial(self, ctx): return self._range(ctx)
    def on_exit(self, d, ctx): return self._range(ctx)
    def trigger(self, ticks, pos):
        if self.tau is None:
            return np.zeros(len(ticks), bool)
        return np.abs(ticks - pos["c"]) > self.tau


class CarteaOptimal(Policy):
    """Cartea-Drissi-Monga closed-form width, re-solved daily from the prior day's pi, sigma (and mu if skewed).
    remint_daily=True: burn + re-mint at every daily re-solve AND on range exit (PRIMARY reading of the brief).
    remint_daily=False: re-solve daily, apply the width only at the next exit-reset (gas-economised secondary arm)."""
    def __init__(self, gamma, spacing, remint_daily=True, skewed=False, label=None):
        self.gamma, self.spacing, self.remint_daily, self.skewed = gamma, spacing, remint_daily, skewed
        self.name = label or f"cartea_g{gamma:.0e}_{'daily' if remint_daily else 'exitonly'}{'_skew' if skewed else ''}"
        self.width = None            # (half_lo, half_hi) in log-price units, None = no-LP
        self.n_nolp = 0; self.n_solve = 0; self.deltas = []
    def solve(self, pi, s2, mu):
        g = self.gamma
        if not self.skewed:
            den = 8.0 * pi - s2
            if den <= 0:
                return None
            delta = 4.0 * g / den
            return (delta / 2.0, delta / 2.0)
        den = 8.0 * pi - s2 + 2.0 * mu * (mu - s2 / 2.0)
        if den <= 0:
            return None
        common = (2.0 * g + mu * mu * s2) / den
        dl, du = common - mu, common + mu
        if dl <= 0 or du <= 0:
            return None
        return (dl, du)
    def _range(self, ctx):
        hl, hh = self.width
        return snap_range(ctx["tick_exact"], hl / LN_TICK, hh / LN_TICK, self.spacing)
    def initial(self, ctx):
        self.width = self.solve(ctx["pi"], ctx["sigma2"], ctx["mu"]); self.n_solve += 1
        if self.width is None:
            self.n_nolp += 1; return None
        self.deltas.append(sum(self.width)); return self._range(ctx)
    def daily(self, d, ctx):
        self.width = self.solve(ctx["pi"], ctx["sigma2"], ctx["mu"]); self.n_solve += 1
        if self.width is None:
            self.n_nolp += 1; return ("no_lp", None)
        self.deltas.append(sum(self.width))
        if self.remint_daily or ctx["pos"] is None:
            return ("remint", self._range(ctx))
        return ("keep", None)
    def on_exit(self, d, ctx):
        return None if self.width is None else self._range(ctx)
    def trigger(self, ticks, pos):
        return (ticks < pos["tl"]) | (ticks >= pos["th"])


class Hold5050Daily(Policy):
    name = "bench_5050_daily_rebalanced"
    def daily(self, d, ctx): return ("rebalance5050", None)


class HoldBundle(Policy):
    name = "bench_hold_initial_bundle"


# --------------------------------------------------------------------------- simulator
def simulate(T: dict, D: dict, pol: Policy, sc_name: str, capital: float, gasinfo: dict, fees: dict, opts: dict | None = None) -> dict:
    """Event-driven swap-level simulation of one policy under one cost scenario.  Returns daily marks + attribution."""
    opts = opts or {}
    sc = COST_SCENARIOS[sc_name]
    p = T["pool"]; d0, d1 = p["d0"], p["d1"]; fee_tier = p["fee_ppm"] / 1e6
    ts = T["ts"]; blk = T["block"]; tick = T["tick"]; liq = T["liq"]; f0 = T["fee0"]; f1 = T["fee1"]; sq = T["sqrtp"]; u0 = T["usd0"]; u1 = T["usd1"]
    N = len(ts)
    days = D["days"]; mark = D["mark"]; valid = D["valid"]
    closed_interval = opts.get("closed_interval", False)         # bug-class (2) sensitivity only
    denom_active_only = opts.get("denom_active_only", False)     # bug-class (3) sensitivity only
    pre_swap_tick = opts.get("pre_swap_tick", False)             # in-range test on the PRE-swap tick (diagnostic)
    path_fraction = opts.get("path_fraction", False)             # fee weight = fraction of the swap's tick path inside the range (diagnostic)
    annual_restart = opts.get("annual_restart", False)           # fresh `capital` every Jan 1 (injection netted out of P&L) -- by-year diagnostic only
    BANKRUPT_FRAC = 0.005                                        # equity < 0.5% of capital -> stop (no further gas can be paid)
    # USD price of ETH at swap j (gas is paid in ETH): u1 is USD/ETH for USDC/WETH (token1 = WETH) and for WBTC/WETH
    # (usd1 = the primary pool's ETH price by construction); the stablecoin pool holds no ETH, so look it up.
    if T["key"] == "USDC_USDT_001":
        prim_lookup = fees["eth_price_lookup"]
        eth_usd_at = lambda j: prim_lookup(int(blk[j]))
    else:
        eth_usd_at = lambda j: float(u1[j])
    lat = sc["latency"]
    SWAP_SKIP_FRAC = 0.005   # no rebalancing swap when the imbalance is < 0.5% of value: mint with the scarcer token instead

    # ---- gas helpers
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
    acc = dict(fees=0.0, gas=0.0, swapcost=0.0, n_rebal=0, n_exit=0, n_swaps_traded=0, share_w=0.0, share_fw=0.0)
    ndays = len(days)
    eq = np.full(ndays, np.nan); c_fees = np.zeros(ndays); c_gas = np.zeros(ndays); c_swap = np.zeros(ndays); c_il = np.zeros(ndays)
    inpos = np.zeros(ndays, bool); n_rebal = np.zeros(ndays, int); widths = np.full(ndays, np.nan); nolp = np.zeros(ndays, bool)
    inj = np.zeros(ndays); restart_bankruptcies = []

    def holdings_value(j):
        v = st["h0"] * float(u0[j]) + st["h1"] * float(u1[j]) + st["fee0"] * float(u0[j]) + st["fee1"] * float(u1[j]) + st["cash"]
        if st["pos"] is not None:
            a0, a1 = unit_amounts(st["pos"]["tl"], st["pos"]["th"], float(sq[j]))
            L = st["pos"]["L"]
            v += L * a0 / 10 ** d0 * float(u0[j]) + L * a1 / 10 ** d1 * float(u1[j])
        return v

    def il_open(j):
        if st["pos"] is None:
            return 0.0
        P = st["pos"]; a0, a1 = unit_amounts(P["tl"], P["th"], float(sq[j]))
        vpos = P["L"] * a0 / 10 ** d0 * float(u0[j]) + P["L"] * a1 / 10 ** d1 * float(u1[j])
        vb = P["b0"] * float(u0[j]) + P["b1"] * float(u1[j])
        return vpos - vb

    def accrue(i, k):
        """Fees earned by the open position on swaps i..k inclusive (token units)."""
        if st["pos"] is None or k < i:
            return
        P = st["pos"]; sl = slice(i, k + 1)
        tk = tick[sl]
        if pre_swap_tick:
            tk = np.concatenate([[tick[i - 1] if i > 0 else tick[i]], tick[i:k]])
        m = (tk >= P["tl"]) & ((tk <= P["th"]) if closed_interval else (tk < P["th"]))
        L = P["L"]
        if path_fraction:
            pre = np.concatenate([[tick[i - 1] if i > 0 else tick[i]], tick[i:k]]).astype(np.float64)
            post = tick[sl].astype(np.float64)
            lo = np.minimum(pre, post); hi = np.maximum(pre, post)
            span = hi - lo
            ov = np.clip(np.minimum(hi, P["th"]) - np.maximum(lo, P["tl"]), 0.0, None)
            w = np.where(span > 0, ov / np.where(span > 0, span, 1.0), m.astype(np.float64))
            if not (w > 0).any():
                return
            den = liq[sl].astype(np.float64) + L
            sh = w * L / den
        else:
            if not m.any():
                return
            den = liq[sl].astype(np.float64) if denom_active_only else liq[sl].astype(np.float64) + L
            sh = np.where(m, L / den, 0.0)
        e0 = float(np.dot(f0[sl].astype(np.float64), sh)); e1 = float(np.dot(f1[sl].astype(np.float64), sh))
        st["fee0"] += e0; st["fee1"] += e1
        acc["fees"] += e0 * float(u0[k]) + e1 * float(u1[k])
        # dilution diagnostic: fee-weighted mean of our share L_own/(L_active+L_own) on in-range swaps
        fw = f0[sl].astype(np.float64) * float(u0[k]) + f1[sl].astype(np.float64) * float(u1[k])
        acc["share_w"] += float(np.dot(fw, sh)); acc["share_fw"] += float(np.dot(fw, (sh > 0).astype(np.float64)))

    def burn(j):
        if st["pos"] is None:
            return
        P = st["pos"]; a0, a1 = unit_amounts(P["tl"], P["th"], float(sq[j]))
        st["h0"] += P["L"] * a0 / 10 ** d0; st["h1"] += P["L"] * a1 / 10 ** d1
        st["il_real"] += il_open(j)
        st["h0"] += st["fee0"]; st["h1"] += st["fee1"]; st["fee0"] = st["fee1"] = 0.0
        st["pos"] = None

    def settle_cash(j):
        """Costs are booked to `cash` (negative); pay them out of holdings -- from the ETH leg first (gas is paid in
        ETH), then token0."""
        if st["cash"] >= 0:
            return
        U0, U1 = float(u0[j]), float(u1[j])
        owed = -st["cash"]
        if T["key"] != "USDC_USDT_001" and st["h1"] * U1 >= owed:
            st["h1"] -= owed / U1
        elif st["h0"] * U0 >= owed:
            st["h0"] -= owed / U0
        else:                                   # insufficient in one leg: take proportionally from both
            V = st["h0"] * U0 + st["h1"] * U1
            f = max(0.0, 1.0 - owed / V) if V > 0 else 0.0
            st["h0"] *= f; st["h1"] *= f
        st["cash"] = 0.0

    def rebalance_to(j, w0, t):
        """Swap through the pool so that a fraction w0 of holdings value is in token0 (skipped when the imbalance is
        below SWAP_SKIP_FRAC of value).  Books pool fee + exact impact + the swap's gas, all paid from holdings."""
        settle_cash(j)
        U0, U1 = float(u0[j]), float(u1[j])
        V = st["h0"] * U0 + st["h1"] * U1
        if V <= 0:
            return False
        x = st["h0"] * U0 - w0 * V
        X = abs(x)
        if X / V < SWAP_SKIP_FRAC:
            return False
        sell0 = x > 0
        imp = swap_impact(X, sell0, float(sq[j]), float(liq[j]), U0, U1, d0, d1)
        cost = X * (fee_tier * sc["fee_mult"] + imp * sc["imp_mult"])
        g = gas_usd(t, ["pool_swap_tx"], j)
        acc["swapcost"] += cost; acc["gas"] += g; acc["n_swaps_traded"] += 1
        V2 = max(V - cost - g, 0.0)
        st["h0"] = w0 * V2 / U0; st["h1"] = (1.0 - w0) * V2 / U1
        return True

    def check_bankrupt(j, d):
        """Once equity falls below BANKRUPT_FRAC of the initial capital the LP can no longer pay gas: liquidate the
        bookkeeping to zero and stop acting (the day is recorded)."""
        if st["bankrupt_day"] is not None:
            return True
        if holdings_value(j) < BANKRUPT_FRAC * capital:
            st["pos"] = None; st["h0"] = st["h1"] = st["fee0"] = st["fee1"] = 0.0; st["cash"] = 0.0
            st["bankrupt_day"] = int(d)
            return True
        return False

    def mint(j, tl, th, t, legs_gas):
        U0, U1 = float(u0[j]), float(u1[j]); s = float(sq[j])
        a0u, a1u = unit_amounts(tl, th, s)
        a0h, a1h = a0u / 10 ** d0, a1u / 10 ** d1
        v_unit = a0h * U0 + a1h * U1
        g = gas_usd(t, legs_gas, j)
        acc["gas"] += g; st["cash"] -= g
        settle_cash(j)
        w0 = a0h * U0 / v_unit
        rebalance_to(j, w0, t)
        V = st["h0"] * U0 + st["h1"] * U1
        if V <= 0:
            st["pos"] = None; return
        # mint the largest position the current holdings allow (exact when a swap was done, else the scarcer token binds)
        L = min(st["h0"] / a0h if a0h > 0 else float("inf"), st["h1"] / a1h if a1h > 0 else float("inf"))
        if not np.isfinite(L) or L <= 0:
            st["pos"] = None; return
        st["pos"] = dict(L=L, tl=tl, th=th, c=int(tick[j]), b0=L * a0h, b1=L * a1h, mint_idx=j)
        st["h0"] -= L * a0h; st["h1"] -= L * a1h
        acc["n_rebal"] += 1

    def exec_idx(j):
        """lat=1: state at the end of the trigger block b (our tx lands at the top of b+1);
        lat>=2: state at the bottom of block b+lat (our tx lands last in that block).
        The needle is cast to the column dtype: a Python-int needle makes NumPy up-cast the whole 11.6M-element
        column on every call (profiled at 44 ms/call, the dominant cost of the whole simulation)."""
        b = int(blk[j])
        target = np.int32(b + lat - 1) if lat < 2 else np.int32(b + lat)
        k = int(np.searchsorted(blk, target, side="right") - 1)
        return max(k, j)

    def ctx_at(j, d):
        s = float(sq[j])
        return dict(tick=int(tick[j]), tick_exact=math.log(s * s) / LN_TICK, pi=float(D["pi"][d]), sigma2=float(D["sigma2"][d]),
                    mu=float(D["mu"][d]), pos=st["pos"], j=j, day=d)

    def find_exit(i, end):
        if st["pos"] is None or i > end:
            return None
        W = 50_000
        x = i
        while x <= end:
            y = min(x + W - 1, end)
            hit = pol.trigger(tick[x:y + 1], st["pos"])
            if hit.any():
                return x + int(np.argmax(hit))
            x = y + 1
        return None

    # ---- start: first valid decision day with a complete prior day
    d_start = int(np.argmax(valid))
    if not valid[d_start]:
        raise RuntimeError("no valid decision day")
    j0 = int(mark[d_start])
    # initial capital held as token0 (USDC) for USD-quoted pools; as WETH for WBTC/WETH
    if p["usd"] == "t0":
        st["h0"] = capital / float(u0[j0])
    else:
        st["h1"] = capital / float(u1[j0])
    day_cost_base = dict(acc)
    last_il = 0.0
    eq[d_start] = holdings_value(j0)
    # first decision / mint at the exec state after the mark
    k = exec_idx(j0)
    if isinstance(pol, Hold5050Daily):
        rebalance_to(k, 0.5, int(ts[k]))
    elif isinstance(pol, HoldBundle):
        rebalance_to(k, 0.5, int(ts[k]))
    else:
        rng = pol.initial(ctx_at(k, d_start))
        if rng is not None:
            mint(k, rng[0], rng[1], int(ts[k]), ["mint_new_position"])
    i = k + 1
    for d in range(d_start, ndays - 1):
        day_end = int(mark[d + 1])
        t_next = int(days[d + 1])
        while True:
            jx = find_exit(i, day_end)
            if jx is None:
                accrue(i, day_end); i = day_end + 1
                break
            k = min(exec_idx(jx), day_end)
            accrue(i, k)
            acc["n_exit"] += 1
            burn(k)
            if check_bankrupt(k, d):
                i = day_end + 1
                break
            rng = pol.on_exit(d, ctx_at(k, d))
            if rng is not None:
                mint(k, rng[0], rng[1], int(ts[k]), ["burn_collect", "mint_new_position"])
            else:
                acc["gas"] += gas_usd(int(ts[k]), ["burn_collect"], k); st["cash"] -= gas_usd(int(ts[k]), ["burn_collect"], k); settle_cash(k)
            i = k + 1
        # ---- daily mark at t_{d+1} (state after the last swap with ts < t_{d+1})
        jm = day_end
        eq[d + 1] = holdings_value(jm)
        il_now = st["il_real"] + il_open(jm)
        c_fees[d + 1] = acc["fees"] - day_cost_base["fees"]; c_gas[d + 1] = acc["gas"] - day_cost_base["gas"]
        c_swap[d + 1] = acc["swapcost"] - day_cost_base["swapcost"]; n_rebal[d + 1] = acc["n_rebal"] - day_cost_base["n_rebal"]
        c_il[d + 1] = il_now - last_il; last_il = il_now
        inpos[d + 1] = st["pos"] is not None
        if st["pos"] is not None:
            widths[d + 1] = (st["pos"]["th"] - st["pos"]["tl"]) * LN_TICK
        day_cost_base = dict(acc)
        # ---- daily decision at t_{d+1}
        if d + 1 >= ndays - 1:
            break
        if annual_restart and valid[d + 1] and yr_of(int(days[d + 1])) != yr_of(int(days[d])):
            # New calendar year: close the book (burn, pay the burn gas), record the injection needed to bring equity
            # back to `capital`, and start the year afresh in token0 (token1 for WBTC/WETH).  Bankruptcy resets.
            k = exec_idx(jm)
            if st["pos"] is not None and st["bankrupt_day"] is None:
                accrue(i, k); burn(k)
                g = gas_usd(int(ts[k]), ["burn_collect"], k); acc["gas"] += g; st["cash"] -= g; settle_cash(k)
                i = k + 1
            if st["bankrupt_day"] is not None:
                restart_bankruptcies.append(int(st["bankrupt_day"]))
            V = holdings_value(k)
            inj[d + 1] = capital - V
            st["h0"] = st["h1"] = st["fee0"] = st["fee1"] = 0.0; st["cash"] = 0.0; st["pos"] = None; st["bankrupt_day"] = None
            if p["usd"] == "t0":
                st["h0"] = capital / float(u0[k])
            else:
                st["h1"] = capital / float(u1[k])
            # arms whose entry is not part of their daily rule re-enter now (Cartea re-mints in its daily decision,
            # the 50/50 benchmark rebalances in its daily action)
            if isinstance(pol, HoldBundle):
                rebalance_to(k, 0.5, int(ts[k])); i = k + 1
            elif isinstance(pol, TauReset):
                rng0 = pol.initial(ctx_at(k, d + 1))
                if rng0 is not None:
                    mint(k, rng0[0], rng0[1], int(ts[k]), ["mint_new_position"]); i = k + 1
        if not valid[d + 1] or st["bankrupt_day"] is not None:
            continue
        k = exec_idx(jm)
        if check_bankrupt(k, d + 1):
            continue
        action, rng = pol.daily(d + 1, ctx_at(k, d + 1))
        if action == "remint":
            accrue(i, k)
            had = st["pos"] is not None
            burn(k)
            mint(k, rng[0], rng[1], int(ts[k]), (["burn_collect"] if had else []) + ["mint_new_position"])
            i = k + 1
        elif action == "no_lp":
            nolp[d + 1] = True
            if st["pos"] is not None:
                accrue(i, k); burn(k)
                g = gas_usd(int(ts[k]), ["burn_collect"], k); acc["gas"] += g; st["cash"] -= g; settle_cash(k); i = k + 1
        elif action == "rebalance5050":
            rebalance_to(k, 0.5, int(ts[k])); i = k + 1
    # ---- assemble
    m = ~np.isnan(eq)
    idx = np.where(m)[0]
    dd = days[idx]
    e = eq[idx]
    inj_e = inj[idx][:-1]                       # injection booked right after mark t (before the next day's P&L)
    pnl = np.diff(e) - inj_e
    base = e[:-1] + inj_e
    ret = np.where(base > 0, pnl / np.where(base > 0, base, 1.0), 0.0)   # no capital -> no return (bankrupt)
    if st["bankrupt_day"] is not None and annual_restart:
        restart_bankruptcies.append(int(st["bankrupt_day"]))
    out = dict(policy=pol.name, scenario=sc_name, capital=capital, days=dd[1:], equity=e[1:], pnl=pnl, ret=ret, bankrupt_day=st["bankrupt_day"],
               injections=inj[idx][1:], restart_bankrupt_days=[int(days[x]) for x in restart_bankruptcies],
               fees=c_fees[idx][1:], gas=c_gas[idx][1:], swapcost=c_swap[idx][1:], il=c_il[idx][1:], inpos=inpos[idx][1:], nolp=nolp[idx][1:],
               n_rebal=n_rebal[idx][1:], width=widths[idx][1:], final_equity=float(e[-1]), start_equity=float(e[0]),
               fee_share_mean=float(acc["share_w"] / acc["share_fw"]) if acc["share_fw"] > 0 else float("nan"),
               n_rebal_total=int(acc["n_rebal"]), n_exit_total=int(acc["n_exit"]), fees_total=float(acc["fees"]), gas_total=float(acc["gas"]),
               swapcost_total=float(acc["swapcost"]), il_total=float(st["il_real"] + il_open(int(mark[idx[-1]]))))
    if isinstance(pol, CarteaOptimal):
        out["n_nolp_days"] = pol.n_nolp; out["n_solve"] = pol.n_solve
        out["delta_median"] = float(np.median(pol.deltas)) if pol.deltas else float("nan")
        out["delta_p10"] = float(np.percentile(pol.deltas, 10)) if pol.deltas else float("nan")
        out["delta_p90"] = float(np.percentile(pol.deltas, 90)) if pol.deltas else float("nan")
    return out


def simulate_aave(D: dict, aave: dict, capital: float, gasinfo: dict, fees: dict, sc_name: str, eth_usd_lookup) -> dict:
    """Benchmark (d): USDC parked at the real Aave supply rate, one deposit gas at the start."""
    days = D["days"]; valid = D["valid"]
    d_start = int(np.argmax(valid))
    eq = np.full(len(days), np.nan)
    e = capital
    sc = COST_SCENARIOS[sc_name]
    if sc["gas_pct"] is not None:
        t = int(days[d_start]); ep = fees["epoch_for"](t)
        units = fees["gas_units"][ep]["increase_existing"][sc["gas_pct"]]   # a plain supply() is ~ this size
        k = int(np.searchsorted(gasinfo["ts"], t, side="right") - 1); k = max(k, 0)
        gp = gasinfo["base"][k] + (gasinfo[f"r{sc['prio']}"][k] if sc["prio"] else (0.0 if gasinfo["base"][k] > 0 else gasinfo["r25"][k]))
        e -= units * gp * 1e-9 * eth_usd_lookup(t)
    eq[d_start] = e
    missing = 0
    for d in range(d_start, len(days) - 1):
        f = aave.get(int(days[d]))
        if f is None:
            missing += 1; f = 1.0
        e *= f
        eq[d + 1] = e
    m = ~np.isnan(eq); idx = np.where(m)[0]
    pnl = np.diff(eq[idx]); ret = pnl / eq[idx][:-1]
    return dict(policy="bench_aave_usdc", scenario=sc_name, capital=capital, days=days[idx][1:], equity=eq[idx][1:], pnl=pnl, ret=ret,
                final_equity=float(eq[idx][-1]), start_equity=float(eq[idx][0]), missing_rate_days=missing)


# --------------------------------------------------------------------------- statistics (structure reused from the quarterly-futures script)
def sharpe(r: np.ndarray, ppy: float = 365.0) -> float:
    r = np.asarray(r, float)
    r = r[~np.isnan(r)]
    if r.size < 2:
        return float("nan")
    s = float(np.std(r, ddof=1))
    if s == 0:
        return float("nan")
    return float(np.mean(r) / s * math.sqrt(ppy))


PF_CAP = 1e6


def pf(x: np.ndarray) -> float:
    x = np.asarray(x, float)
    g = x[x > 0].sum(); l = -x[x < 0].sum()
    if l == 0:
        return PF_CAP if g > 0 else float("nan")
    return float(g / l)


def _pct(a: np.ndarray, p: float) -> float:
    a = np.asarray(a, float); a = a[~np.isnan(a)]
    return float(np.percentile(a, p)) if a.size else float("nan")


def block_bootstrap(r: np.ndarray, x: np.ndarray, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED) -> dict:
    """Moving-block bootstrap of annualised Sharpe (on daily returns r) and profit factor (on daily P&L x)."""
    r = np.asarray(r, float); x = np.asarray(x, float)
    n = r.size
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / L))
    sh, pfs = np.empty(B), np.empty(B)
    for b in range(B):
        starts = rng.integers(0, max(1, n - L + 1), size=nb)
        idx = (starts[:, None] + np.arange(L)[None, :]).ravel()[:n]
        sh[b] = sharpe(r[idx]); pfs[b] = pf(x[idx])
    return dict(sharpe_point=sharpe(r), sharpe_lo=_pct(sh, 2.5), sharpe_hi=_pct(sh, 97.5),
                pf_point=pf(x), pf_lo=_pct(pfs, 2.5), pf_hi=_pct(pfs, 97.5), n=int(n), L=L, B=B)


def gate(r: np.ndarray, x: np.ndarray, L: int = BOOT_L) -> dict:
    g = block_bootstrap(r, x, L=L)
    g["gate_sharpe"] = bool(g["sharpe_lo"] > 0)
    g["gate_pf"] = bool(g["pf_lo"] > 1.0)
    g["clears"] = bool(g["gate_sharpe"] and g["gate_pf"])
    return g


def fmt_gate(g: dict, label: str) -> str:
    return (f"{label:44s} n={g['n']:5d}  Sharpe {g['sharpe_point']:+6.2f} [{g['sharpe_lo']:+6.2f},{g['sharpe_hi']:+6.2f}]  "
            f"PF {g['pf_point']:6.3f} [{g['pf_lo']:6.3f},{g['pf_hi']:6.3f}]  {'PASS' if g['clears'] else 'FAIL'}")


def yr_of(t: int) -> int:
    return dt.datetime.fromtimestamp(int(t), dt.timezone.utc).year


def by_year(res: dict) -> dict:
    out = {}
    years = np.array([yr_of(t) for t in res["days"]])
    for y in sorted(set(years.tolist())):
        m = years == y
        r = res["ret"][m]; x = res["pnl"][m]
        row = dict(n_days=int(m.sum()), net=float(x.sum()), ret_pct=float(np.prod(1 + r) - 1) * 100, sharpe=sharpe(r), pf=pf(x))
        for k in ("fees", "gas", "swapcost", "il"):
            if k in res:
                row[k] = float(res[k][m].sum())
        if "n_rebal" in res:
            row["n_rebal"] = int(res["n_rebal"][m].sum()); row["days_in_pos"] = int(res["inpos"][m].sum()); row["nolp_days"] = int(res["nolp"][m].sum())
        out[y] = row
    return out


def fmt_years(by: dict) -> str:
    lines = []
    for y, v in by.items():
        extra = ""
        if "fees" in v:
            extra = (f"  fees {v['fees']:>10,.0f} gas {v['gas']:>9,.0f} swap {v['swapcost']:>8,.0f} IL {v['il']:>10,.0f} rebal {v.get('n_rebal', 0):>6d} "
                     f"inpos {v.get('days_in_pos', 0):>3d} noLP {v.get('nolp_days', 0):>3d}")
        lines.append(f"    {y}: n={v['n_days']:3d} net {v['net']:>+11,.0f} ({v['ret_pct']:+6.1f}%) Sharpe {v['sharpe']:+5.2f} PF {v['pf']:5.2f}{extra}")
    return "\n".join(lines)


def fluke(res: dict, L: int = BOOT_L) -> dict:
    by = by_year(res)
    best = max(by, key=lambda y: by[y]["net"])
    years = np.array([yr_of(t) for t in res["days"]])
    m = years != best
    if m.sum() < 30:
        return dict(sharpe_point=float("nan"), sharpe_lo=float("nan"), sharpe_hi=float("nan"), pf_point=float("nan"), pf_lo=float("nan"),
                    pf_hi=float("nan"), n=int(m.sum()), L=L, B=BOOT_B, gate_sharpe=False, gate_pf=False, clears=False, excluded_year=int(best),
                    note="fewer than 30 days remain after excluding the best year")
    g = gate(res["ret"][m], res["pnl"][m], L=L)
    g["excluded_year"] = int(best)
    return g


def excess_vs(res: dict, bench: dict, L: int = BOOT_L, B: int = BOOT_B) -> dict:
    """Strategy minus benchmark daily returns (aligned on days): mean excess (annualised %) with a block-bootstrap CI."""
    ia = {int(t): k for k, t in enumerate(res["days"])}
    ib = {int(t): k for k, t in enumerate(bench["days"])}
    common = sorted(set(ia) & set(ib))
    ex = np.array([res["ret"][ia[t]] - bench["ret"][ib[t]] for t in common])
    n = ex.size
    rng = np.random.default_rng(SEED + 1)
    nb = int(math.ceil(n / L)); means = np.empty(B)
    for b in range(B):
        starts = rng.integers(0, max(1, n - L + 1), size=nb)
        idx = (starts[:, None] + np.arange(L)[None, :]).ravel()[:n]
        means[b] = ex[idx].mean()
    return dict(n=n, mean_ann_pct=float(ex.mean() * 365 * 100), lo_ann_pct=_pct(means, 2.5) * 365 * 100, hi_ann_pct=_pct(means, 97.5) * 365 * 100,
                beats=bool(_pct(means, 2.5) > 0), sharpe_of_excess=sharpe(ex))


# --------------------------------------------------------------------------- cross-checks
def binance_cross_check(T: dict, D: dict) -> dict:
    """Pool-derived midnight price vs Binance ETHUSDT 00:00 hourly open (2021-2026), and pool 1-min realised vol vs
    Binance 1-min realised vol on the local 1m overlap (2024-08 .. 2026-07).  Cross-check only, never an input."""
    out = {}
    try:
        h = pd.read_csv(ETH1H)
        bo = dict(zip((h["open_time_ms"] // 1000).astype(int), h["open"].astype(float)))
        px = 10.0 ** (T["pool"]["d1"] - T["pool"]["d0"]) / (T["sqrtp"][np.clip(D["mark"], 0, len(T["ts"]) - 1)] ** 2)
        rel = []
        for t, pxx, v in zip(D["days"], px, D["valid"]):
            if v and int(t) in bo:
                rel.append((pxx - bo[int(t)]) / bo[int(t)])
        rel = np.array(rel)
        out["price_n"] = int(rel.size); out["price_median_abs_rel_diff"] = float(np.median(np.abs(rel))) if rel.size else None
        out["price_p99_abs_rel_diff"] = float(np.percentile(np.abs(rel), 99)) if rel.size else None
        out["price_max_abs_rel_diff"] = float(np.abs(rel).max()) if rel.size else None
    except Exception as e:  # noqa: BLE001
        out["price_error"] = str(e)
    try:
        z = np.load(ETH1M)
        om = (z["open_ms"] // 1000).astype(np.int64); cl = z["close"].astype(float)
        lr2 = np.diff(np.log(cl)) ** 2
        dayb = ((om[1:] // DAY) * DAY)
        bdays, inv = np.unique(dayb, return_inverse=True)
        brv = np.bincount(inv, weights=lr2)
        bmap = dict(zip(bdays.tolist(), brv.tolist()))
        # pool sigma2 at decision t_d is for the prior day [t_d - DAY, t_d)
        pairs = [(D["sigma2"][d], bmap[int(D["days"][d]) - DAY]) for d in range(len(D["days"])) if D["valid"][d] and (int(D["days"][d]) - DAY) in bmap]
        a = np.array(pairs)
        if len(a) > 10:
            out["rv_n"] = int(len(a)); out["rv_corr"] = float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])
            out["rv_median_ratio_pool_over_binance"] = float(np.median(a[:, 0] / a[:, 1]))
            out["rv_pool_median_daily_vol_pct"] = float(np.median(np.sqrt(a[:, 0])) * 100); out["rv_binance_median_daily_vol_pct"] = float(np.median(np.sqrt(a[:, 1])) * 100)
    except Exception as e:  # noqa: BLE001
        out["rv_error"] = str(e)
    return out


def short_variance_proxy(D: dict, res: dict) -> dict:
    """Correlation of the strategy's daily returns with (i) -r_t^2 (the LP's own convexity) and (ii) the daily P&L of a
    short ETH variance swap struck at DVOL: (DVOL/100)^2/365 - r_t^2 (r_t = daily log return of the pool rate)."""
    out = {}
    try:
        dv = json.loads(DVOL_ETH.read_text())
        dmap = {int(row[0] // 1000): float(row[1]) for row in dv["data"]}       # open of the day
        px_by_day = {}
        lp = np.log(10.0 ** (POOLS[res.get("pool_key", "USDC_WETH_005")]["d1"] - POOLS[res.get("pool_key", "USDC_WETH_005")]["d0"]) / (D["_sqrt_at_mark"] ** 2))
        for t, v in zip(D["days"], lp):
            px_by_day[int(t)] = v
        xs, y1, y2 = [], [], []
        for t, r in zip(res["days"], res["ret"]):
            t = int(t)
            if t in px_by_day and (t - DAY) in px_by_day:
                rr = px_by_day[t] - px_by_day[t - DAY]
                xs.append(r); y1.append(-rr * rr)
                d = dmap.get(t - DAY)
                y2.append(((d / 100.0) ** 2 / 365.0 - rr * rr) if d is not None else np.nan)
        xs, y1, y2 = np.array(xs), np.array(y1), np.array(y2)
        out["n"] = int(xs.size)
        out["corr_vs_neg_r2"] = float(np.corrcoef(xs, y1)[0, 1]) if xs.size > 10 else None
        m = ~np.isnan(y2)
        out["corr_vs_short_varswap_dvol"] = float(np.corrcoef(xs[m], y2[m])[0, 1]) if m.sum() > 10 else None
        out["n_dvol"] = int(m.sum())
    except Exception as e:  # noqa: BLE001
        out["error"] = str(e)
    return out


# --------------------------------------------------------------------------- bug harness (unit-level, independent of the data)
def bug_harness() -> dict:
    out = {}
    # (2) half-open in-range test
    tl, th = 100, 200
    ticks = np.array([99, 100, 150, 199, 200, 201])
    inr = (ticks >= tl) & (ticks < th)
    out["halfopen_tickLower_in"] = bool(inr[1]); out["halfopen_tickUpper_out"] = bool(not inr[4])
    # (3) fee share denominator
    L_own, L_act, fee = 1e18, 4e18, 100.0
    out["fee_share_correct"] = L_own / (L_act + L_own) * fee; out["fee_share_active_only"] = L_own / L_act * fee
    out["fee_share_overstatement_if_wrong_pct"] = (out["fee_share_active_only"] / out["fee_share_correct"] - 1) * 100
    # v3 position maths: full-range value == 2 L sqrtP ; symmetric geometric range is 50/50 in value at the centre
    s = 2.0e4; L = 1e18
    a0, a1 = unit_amounts(MIN_TICK, MAX_TICK, s)
    out["fullrange_value_over_2LsqrtP"] = float((L * a0 * s * s + L * a1) / (2 * L * s))
    tl, th = 200000, 201000
    sc = tick_sqrt((tl + th) / 2)
    a0, a1 = unit_amounts(tl, th, sc)
    out["symmetric_range_token0_value_share"] = float(a0 * sc * sc / (a0 * sc * sc + a1))
    # snap: outward, at least one spacing each side, contains the centre
    for c, h in [(201023.4, 0.3), (201020.0, 0.3), (201023.4, 45.0)]:
        r = snap_range(c, h, h, 10)
        out[f"snap_{c}_{h}"] = dict(range=r, contains=bool(r[0] < c < r[1]), width_ticks=r[1] - r[0])
    # impact: small-trade limit ~ dx s / L
    out["impact_50k_vs_L2e19"] = swap_impact(50_000, True, 22360.0, 2e19, 1.0, 2000.0, 6, 18)
    # cost monotonicity is checked on the real runs (see log)
    return out


# --------------------------------------------------------------------------- run
def _gas_tables() -> dict:
    g = json.loads((DATA / "gas_units_measured.json").read_text())["epochs"]
    ep_ts = {k: int(v.timestamp()) for k, v in GAS_EPOCHS.items()}
    keys = sorted(ep_ts, key=lambda k: ep_ts[k])

    def epoch_for(t: int) -> str:
        return min(keys, key=lambda k: abs(ep_ts[k] - t))
    units = {}
    for k in keys:
        units[k] = {}
        for leg in ("mint_new_position", "burn_collect", "pool_swap_tx", "increase_existing"):
            v = g[k][leg]
            units[k][leg] = dict(min=v["min"], median=v["median"], p75=v["p75"], max=v["max"], n=v["n"])
    return dict(gas_units=units, epoch_for=epoch_for)


def run_pool(key: str, tag: str, gasinfo: dict, fees: dict, aave: dict, full: bool) -> dict:
    T = load_table(key, tag)
    D = daily_inputs(T)
    D["_sqrt_at_mark"] = T["sqrtp"][np.clip(D["mark"], 0, len(T["ts"]) - 1)]
    p = T["pool"]; sp = p["spacing"]
    v = D["valid"]
    log(f"\n{'=' * 110}\n[{key}] {p['role']}  fee {p['fee_ppm']} ppm, spacing {sp}, {T['meta']['n']:,} swaps, "
        f"{int(v.sum())} decision days {dt.datetime.fromtimestamp(int(D['days'][np.argmax(v)]), dt.timezone.utc):%Y-%m-%d} .. "
        f"{dt.datetime.fromtimestamp(int(D['days'][-1]), dt.timezone.utc):%Y-%m-%d}")
    pi = D["pi"][v]; s2 = D["sigma2"][v]
    log(f"  pi (per day): median {np.median(pi) * 100:.4f}%  p10 {np.percentile(pi, 10) * 100:.4f}%  p90 {np.percentile(pi, 90) * 100:.4f}%   "
        f"sigma (daily): median {np.median(np.sqrt(s2)) * 100:.2f}%  p10 {np.percentile(np.sqrt(s2), 10) * 100:.2f}%  p90 {np.percentile(np.sqrt(s2), 90) * 100:.2f}%   "
        f"no-LP days (8pi<=sigma^2): {int((8 * pi <= s2).sum())}/{len(pi)} ({(8 * pi <= s2).mean() * 100:.1f}%)")
    den = 8 * pi - s2; ok = den > 0
    dstar = 4 * GAMMA_PRIMARY / den[ok]
    log(f"  delta* (gamma={GAMMA_PRIMARY:.0e}) on LP days: median {np.median(dstar) * 100:.3f}%  p10 {np.percentile(dstar, 10) * 100:.3f}%  p90 {np.percentile(dstar, 90) * 100:.3f}%  "
        f"(one tick spacing = {sp * LN_TICK * 100:.2f}%)")
    log(f"  daily pool fees USD: median {np.median(D['fee_usd'][v]):,.0f}  daily LT volume USD median {np.median(D['vol_usd'][v]):,.0f}  swaps/day median {np.median(D['n_swaps'][v]):,.0f}")
    eth_lookup = fees["eth_price_lookup"]
    arms = {}
    scen = list(COST_SCENARIOS) if full else ["TYPICAL", "PESSIMISTIC", "ZERO_COST"]
    policies = [TauReset(t, sp) for t in TAU_GRID] + [TauReset(None, sp),
                CarteaOptimal(GAMMA_PRIMARY, sp, True, False, "cartea_PRIMARY_g5e-07_daily"),
                CarteaOptimal(GAMMA_PRIMARY, sp, False, False, "cartea_g5e-07_exitonly"),
                CarteaOptimal(GAMMA_PRIMARY, sp, True, True, "cartea_g5e-07_daily_skewed"),
                Hold5050Daily(), HoldBundle()]
    if full:
        policies += [CarteaOptimal(g, sp, True, False) for g in GAMMA_SWEEP if g != GAMMA_PRIMARY]
    for pol in policies:
        for scn in scen:
            t0 = time.time()
            pol_i = pol if not isinstance(pol, CarteaOptimal) else CarteaOptimal(pol.gamma, sp, pol.remint_daily, pol.skewed, pol.name)
            r = simulate(T, D, pol_i, scn, CAPITAL, gasinfo, fees)
            r["pool_key"] = key
            arms[(pol_i.name, scn)] = r
            log(f"  sim {pol_i.name:34s} {scn:11s} final {r['final_equity']:>12,.0f}  fees {r['fees_total']:>11,.0f} gas {r['gas_total']:>10,.0f} "
                f"swap {r['swapcost_total']:>9,.0f} IL {r['il_total']:>11,.0f} rebal {r['n_rebal_total']:>6d} exits {r['n_exit_total']:>6d} share {r['fee_share_mean'] * 100:5.1f}%"
                + (f" noLP {r['n_nolp_days']}/{r['n_solve']} d*med {r['delta_median'] * 100:.2f}%" if "n_nolp_days" in r else "")
                + (f" BANKRUPT {dt.datetime.fromtimestamp(int(D['days'][r['bankrupt_day']]), dt.timezone.utc):%Y-%m-%d}" if r.get("bankrupt_day") is not None else "") + f"  ({time.time() - t0:.0f}s)")
    for scn in scen:
        arms[("bench_aave_usdc", scn)] = simulate_aave(D, aave, CAPITAL, gasinfo, fees, scn, eth_lookup)
        arms[("bench_aave_usdc", scn)]["pool_key"] = key
    return dict(T=T, D=D, arms=arms, scen=scen)


def run_restart_diag(tag: str = "table") -> None:
    """SECONDARY diagnostic (not the gate): the same arms with a fresh USD 100k every calendar year, injections netted
    out of P&L, so each year is measured independently even when an earlier year was bankrupting."""
    log(f"Annual-restart diagnostic (fresh capital each Jan 1; injections netted out)  {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
    gasinfo = load_fee_history(); fees = _gas_tables(); aave = load_aave_daily()
    prim = load_table("USDC_WETH_005", tag)
    pb = prim["block"]; pu = prim["usd1"]; pts = prim["ts"]

    def eth_price_lookup(x: int) -> float:
        j = int(np.searchsorted(pts, np.int32(x), side="right") - 1) if x > 1_000_000_000 else int(np.searchsorted(pb, np.int32(x), side="right") - 1)
        return float(pu[max(j, 0)])
    fees["eth_price_lookup"] = eth_price_lookup
    T = prim; D = daily_inputs(T); sp = T["pool"]["spacing"]
    out = {"note": "annual restart diagnostic, TYPICAL unless stated; NOT the pre-registered gate", "arms": {}}
    arms = [("cartea_PRIMARY_g5e-07_daily", "TYPICAL", lambda: CarteaOptimal(GAMMA_PRIMARY, sp, True, False, "cartea_PRIMARY_g5e-07_daily")),
            ("cartea_PRIMARY_g5e-07_daily", "PESSIMISTIC", lambda: CarteaOptimal(GAMMA_PRIMARY, sp, True, False, "cartea_PRIMARY_g5e-07_daily")),
            ("cartea_PRIMARY_g5e-07_daily", "OPTIMISTIC", lambda: CarteaOptimal(GAMMA_PRIMARY, sp, True, False, "cartea_PRIMARY_g5e-07_daily")),
            ("cartea_PRIMARY_g5e-07_daily", "ZERO_COST", lambda: CarteaOptimal(GAMMA_PRIMARY, sp, True, False, "cartea_PRIMARY_g5e-07_daily")),
            ("cartea_g5e-07_exitonly", "TYPICAL", lambda: CarteaOptimal(GAMMA_PRIMARY, sp, False, False, "cartea_g5e-07_exitonly")),
            ("tau_3200", "TYPICAL", lambda: TauReset(3200, sp)), ("tau_1600", "TYPICAL", lambda: TauReset(1600, sp)),
            ("tau_inf_fullrange", "TYPICAL", lambda: TauReset(None, sp)),
            ("bench_hold_initial_bundle", "TYPICAL", lambda: HoldBundle()), ("bench_5050_daily_rebalanced", "TYPICAL", lambda: Hold5050Daily())]
    arms += [(f"cartea_g{g:.0e}_daily", "TYPICAL", (lambda g=g: CarteaOptimal(g, sp, True, False))) for g in GAMMA_SWEEP if g != GAMMA_PRIMARY]
    res = {}
    for name, scn, mk in arms:
        t0 = time.time()
        r = simulate(T, D, mk(), scn, CAPITAL, gasinfo, fees, dict(annual_restart=True))
        res[(name, scn)] = r
        g = gate(r["ret"], r["pnl"]); by = by_year(r)
        out["arms"][f"{name}|{scn}"] = dict(gate=g, by_year=by, restart_bankrupt_days=[dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d") for t in r["restart_bankrupt_days"]],
                                             fees_total=r["fees_total"], gas_total=r["gas_total"], swapcost_total=r["swapcost_total"], il_total=r["il_total"], n_rebal_total=r["n_rebal_total"],
                                             delta_median=r.get("delta_median"), fee_share_mean=r["fee_share_mean"])
        log("\n" + fmt_gate(g, f"{name} [{scn}] restart") + f"  ({time.time() - t0:.0f}s) bankrupt-years {out['arms'][f'{name}|{scn}']['restart_bankrupt_days']}")
        log(fmt_years(by))
    a = simulate_aave(D, aave, CAPITAL, gasinfo, fees, "TYPICAL", eth_price_lookup)
    res[("bench_aave_usdc", "TYPICAL")] = a
    out["arms"]["bench_aave_usdc|TYPICAL"] = dict(by_year=by_year(a))
    log("\n  primary (restart, TYPICAL) vs benchmarks (restart): annualised mean daily excess, 95% block-bootstrap CI")
    out["benchmarks"] = {}
    for b in ["bench_hold_initial_bundle", "bench_5050_daily_rebalanced", "tau_inf_fullrange", "bench_aave_usdc"]:
        ex = excess_vs(res[("cartea_PRIMARY_g5e-07_daily", "TYPICAL")], res[(b, "TYPICAL")]); out["benchmarks"][b] = ex
        log(f"  vs {b:30s} n={ex['n']:5d}  excess {ex['mean_ann_pct']:+7.2f}% p.a. [{ex['lo_ann_pct']:+7.2f},{ex['hi_ann_pct']:+7.2f}]  {'BEATS' if ex['beats'] else 'does NOT beat'}")
    # short-variance kinship on series that are alive in every year (the compounding primary is dead after 2021)
    D["_sqrt_at_mark"] = T["sqrtp"][np.clip(D["mark"], 0, len(T["ts"]) - 1)]
    out["short_variance_corr"] = {}
    for scn in ("TYPICAL", "ZERO_COST"):
        rr = res[("cartea_PRIMARY_g5e-07_daily", scn)]; rr["pool_key"] = "USDC_WETH_005"
        sv = short_variance_proxy(D, rr); out["short_variance_corr"][scn] = sv
        log(f"  [short-variance kinship, restart {scn}] primary daily returns vs -r^2: corr {sv.get('corr_vs_neg_r2')}; vs short DVOL variance-swap daily P&L: corr {sv.get('corr_vs_short_varswap_dvol')} (n={sv.get('n')}/{sv.get('n_dvol')})")
    # per-year gate on the primary restart series (the by-year table's Sharpe/PF are point estimates; add CIs per year)
    r = res[("cartea_PRIMARY_g5e-07_daily", "TYPICAL")]
    years = np.array([yr_of(t) for t in r["days"]])
    out["primary_by_year_gate"] = {}
    log("\n  primary (restart, TYPICAL) per-year 95% block-bootstrap gate:")
    for y in sorted(set(years.tolist())):
        m = years == y
        if m.sum() >= 60:
            g = gate(r["ret"][m], r["pnl"][m], L=min(BOOT_L, 15)); out["primary_by_year_gate"][int(y)] = g
            log("  " + fmt_gate(g, f"    {y}"))
    r = res[("cartea_PRIMARY_g5e-07_daily", "TYPICAL")]
    pd.DataFrame(dict(day=[dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%d") for t in r["days"]], equity=r["equity"], pnl=r["pnl"], ret=r["ret"], injection=r["injections"],
                      fees=r["fees"], gas=r["gas"], swapcost=r["swapcost"], il=r["il"], inpos=r["inpos"], nolp=r["nolp"], n_rebal=r["n_rebal"], width=r["width"])).to_csv(RES / "daily_USDC_WETH_005_primary_TYPICAL_annual_restart.csv", index=False)

    def conv(o):
        if isinstance(o, (np.floating, np.integer)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return str(o)
    (RES / "results_restart_diag.json").write_text(json.dumps(out, indent=1, default=conv))
    (RES / "run_restart_diag.log").write_text("\n".join(_log_lines), encoding="utf-8")


def run_all(pool_keys: list[str], tag: str = "table", out_suffix: str = "") -> None:
    t_start = time.time()
    log(f"Predictable-Loss-Optimal Concentrated Liquidity Provision -- full-rigor run  {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
    log(f"table tag: {tag}   capital USD {CAPITAL:,.0f}   gate scenario {GATE_SCENARIO}   bootstrap L={BOOT_L} B={BOOT_B} seed={SEED}")
    gasinfo = load_fee_history()
    fees = _gas_tables()
    aave = load_aave_daily()
    prim = load_table("USDC_WETH_005", tag)
    pb = prim["block"]; pu = prim["usd1"]; pts = prim["ts"]

    def eth_price_lookup(x: int) -> float:
        # accepts a block number (< 1e9) or a unix timestamp; needle cast to int32 (see exec_idx)
        if x > 1_000_000_000:
            j = int(np.searchsorted(pts, np.int32(x), side="right") - 1)
        else:
            j = int(np.searchsorted(pb, np.int32(x), side="right") - 1)
        return float(pu[max(j, 0)])
    fees["eth_price_lookup"] = eth_price_lookup
    log(f"gas units (measured receipts, median): " + "; ".join(f"{k}: mint {v['mint_new_position']['median']:,} burn {v['burn_collect']['median']:,} swap {v['pool_swap_tx']['median']:,}" for k, v in fees["gas_units"].items()))
    g0 = gasinfo
    log(f"gas price samples: {len(g0['ts'])} (6-hourly) {dt.datetime.fromtimestamp(int(g0['ts'][0]), dt.timezone.utc):%Y-%m-%d} .. {dt.datetime.fromtimestamp(int(g0['ts'][-1]), dt.timezone.utc):%Y-%m-%d}; "
        f"baseFee gwei by year: " + ", ".join(f"{y}: {np.median(g0['base'][[yr_of(t) == y for t in g0['ts']]]):.2f}" for y in sorted({yr_of(t) for t in g0["ts"]})))
    log(f"aave daily factors: {len(aave)} days; median APR by year: " + ", ".join(f"{y}: {(np.median([(f - 1) * 365 for d, f in aave.items() if yr_of(d) == y]) * 100):.2f}%" for y in sorted({yr_of(d) for d in aave})))
    log("\n[BUG HARNESS] " + json.dumps(bug_harness(), default=float))
    fc = DATA / "fee_convention_check_USDC_WETH_005.json"
    if fc.exists():
        f = json.loads(fc.read_text())
        log(f"[BUG-CLASS 4] fee convention vs on-chain feeGrowthGlobal: n={len(f['samples'])} ratio median {f['ratio_median']:.9f} min {f['ratio_min']:.9f} max {f['ratio_max']:.9f}")
    results = {"run_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "capital": CAPITAL, "gate_scenario": GATE_SCENARIO, "pools": {}}
    all_runs = {}
    for key in pool_keys:
        full = key == "USDC_WETH_005"
        R = run_pool(key, tag, gasinfo, fees, aave, full)
        all_runs[key] = R
        arms = R["arms"]; scen = R["scen"]
        pres = {"arms": {}, "gate": {}, "by_year": {}, "fluke": {}, "benchmarks": {}}
        log(f"\n  --- gate (scenario {GATE_SCENARIO}; PASS needs Sharpe CI low > 0 AND PF CI low > 1) ---")
        for (name, scn), r in arms.items():
            if scn != GATE_SCENARIO:
                continue
            g = gate(r["ret"], r["pnl"])
            pres["gate"][name] = g
            log("  " + fmt_gate(g, name))
        log(f"\n  --- cost-scenario ladder (final equity from {CAPITAL:,.0f}) ---")
        names = sorted({n for n, _ in arms})
        for name in names:
            row = "  " + f"{name:34s}" + "  ".join(f"{scn[:4]} {arms[(name, scn)]['final_equity']:>11,.0f}" for scn in scen if (name, scn) in arms)
            log(row)
        prim_name = "cartea_PRIMARY_g5e-07_daily"
        for name in [prim_name, "cartea_g5e-07_exitonly", "tau_inf_fullrange"] + [f"tau_{t}" for t in TAU_GRID]:
            r = arms[(name, GATE_SCENARIO)]
            by = by_year(r); pres["by_year"][name] = by
            log(f"\n  OOS by calendar year -- {name} [{GATE_SCENARIO}]")
            log(fmt_years(by))
        # fluke check on the primary + on any strategy arm that passes the gate (benchmarks are not candidates)
        for name, g in pres["gate"].items():
            if name == prim_name or (g["clears"] and not name.startswith("bench")):
                fl = fluke(arms[(name, GATE_SCENARIO)]); pres["fluke"][name] = fl
                log("  " + fmt_gate(fl, f"FLUKE {name} excl {fl['excluded_year']}"))
        bk = {n: r["bankrupt_day"] for (n, s), r in arms.items() if s == GATE_SCENARIO and r.get("bankrupt_day") is not None}
        if bk:
            log("  bankrupt (equity < 0.5% of capital, stopped) under TYPICAL: " + ", ".join(f"{n} on {dt.datetime.fromtimestamp(int(R['D']['days'][d]), dt.timezone.utc):%Y-%m-%d}" for n, d in bk.items()))
            pres["bankrupt_typical"] = {n: int(R["D"]["days"][d]) for n, d in bk.items()}
        # benchmarks: primary vs (a)(b)(c)(d) under the gate scenario
        log(f"\n  --- primary vs pre-registered benchmarks ({GATE_SCENARIO}): mean daily excess return, annualised, 95% block-bootstrap CI ---")
        for bname in ["bench_hold_initial_bundle", "bench_5050_daily_rebalanced", "tau_inf_fullrange", "bench_aave_usdc"]:
            ex = excess_vs(arms[(prim_name, GATE_SCENARIO)], arms[(bname, GATE_SCENARIO)]); pres["benchmarks"][bname] = ex
            log(f"  vs {bname:30s} n={ex['n']:5d}  excess {ex['mean_ann_pct']:+7.2f}% p.a. [{ex['lo_ann_pct']:+7.2f},{ex['hi_ann_pct']:+7.2f}]  {'BEATS' if ex['beats'] else 'does NOT beat'}")
        # pool-level diagnostics
        if key == "USDC_WETH_005":
            bx = binance_cross_check(R["T"], R["D"]); pres["binance_cross_check"] = bx
            log(f"\n  [BUG-CLASS 5 / cross-check] pool price vs Binance 00:00 open: n={bx.get('price_n')} median |rel diff| {bx.get('price_median_abs_rel_diff')}, p99 {bx.get('price_p99_abs_rel_diff')}, max {bx.get('price_max_abs_rel_diff')}; "
                f"1-min RV pool vs Binance: n={bx.get('rv_n')} corr {bx.get('rv_corr')} median ratio {bx.get('rv_median_ratio_pool_over_binance')} (pool med daily vol {bx.get('rv_pool_median_daily_vol_pct')}% vs binance {bx.get('rv_binance_median_daily_vol_pct')}%)")
            sv = short_variance_proxy(R["D"], arms[(prim_name, GATE_SCENARIO)]); pres["short_variance_corr"] = sv
            log(f"  [short-variance kinship] primary daily returns vs -r^2: corr {sv.get('corr_vs_neg_r2')}; vs short DVOL variance-swap daily P&L: corr {sv.get('corr_vs_short_varswap_dvol')} (n={sv.get('n')}/{sv.get('n_dvol')})")
            # LVR / PL reconciliation: realised IL per in-position day vs theory sigma^2/(2 delta) * V (paper eq. 9 with concentration 4/delta)
            r = arms[(prim_name, GATE_SCENARIO)]
            m = r["inpos"] & ~np.isnan(r["width"])
            if m.sum() > 10:
                dmap = {int(t): k for k, t in enumerate(R["D"]["days"])}
                s2 = np.array([R["D"]["sigma2"][dmap[int(t)] + 1] if dmap[int(t)] + 1 < len(R["D"]["days"]) else np.nan for t in r["days"][m]])
                theo = -s2 / (2 * r["width"][m]) * r["equity"][m]        # per day, in USD
                real = r["il"][m]
                ok = ~np.isnan(theo)
                pres["pl_reconciliation"] = dict(n=int(ok.sum()), realised_il_mean_usd=float(real[ok].mean()), theoretical_lvr_mean_usd=float(theo[ok].mean()),
                                                 ratio=float(real[ok].sum() / theo[ok].sum()) if theo[ok].sum() != 0 else None, corr=float(np.corrcoef(real[ok], theo[ok])[0, 1]))
                log(f"  [PL vs theory] in-position days n={ok.sum()}: realised IL mean {real[ok].mean():+,.0f} USD/day vs theoretical -sigma^2/(2 delta) V mean {theo[ok].mean():+,.0f} USD/day; ratio {pres['pl_reconciliation']['ratio']}, corr {pres['pl_reconciliation']['corr']:.3f}")
            # bug-class sensitivities on the primary arm (TYPICAL)
            log("\n  [BUG-CLASS 2/3/6 sensitivities on the primary arm, TYPICAL]")
            base = arms[(prim_name, GATE_SCENARIO)]
            for label, opts in [("closed_interval_in_range (WRONG variant)", dict(closed_interval=True)),
                                ("denominator_L_active_only (WRONG variant)", dict(denom_active_only=True)),
                                ("pre_swap_tick_in_range (diagnostic)", dict(pre_swap_tick=True)),
                                ("path_fraction_fee_weight (diagnostic)", dict(path_fraction=True))]:
                rr = simulate(R["T"], R["D"], CarteaOptimal(GAMMA_PRIMARY, R["T"]["pool"]["spacing"], True, False, prim_name), GATE_SCENARIO, CAPITAL, gasinfo, fees, opts)
                pres.setdefault("sensitivities", {})[label] = dict(final_equity=rr["final_equity"], fees_total=rr["fees_total"], vs_base_fees_pct=(rr["fees_total"] / base["fees_total"] - 1) * 100 if base["fees_total"] else None)
                log(f"    {label:45s} final {rr['final_equity']:>12,.0f} (base {base['final_equity']:>12,.0f})  fees {rr['fees_total']:>11,.0f} (base {base['fees_total']:>11,.0f}, {pres['sensitivities'][label]['vs_base_fees_pct']:+.1f}%)")
            # look-ahead placebo: feed the decision the NEXT day's pi/sigma (must differ; if it helps a lot the causal arm is not peeking)
            Dp = dict(R["D"]); Dp["pi"] = np.roll(R["D"]["pi"], -1); Dp["sigma2"] = np.roll(R["D"]["sigma2"], -1); Dp["mu"] = np.roll(R["D"]["mu"], -1)
            rr = simulate(R["T"], Dp, CarteaOptimal(GAMMA_PRIMARY, R["T"]["pool"]["spacing"], True, False, prim_name), GATE_SCENARIO, CAPITAL, gasinfo, fees)
            pres["lookahead_placebo_final_equity"] = rr["final_equity"]
            log(f"    look-ahead placebo (next-day pi/sigma fed to the solver)  final {rr['final_equity']:>12,.0f} vs causal {base['final_equity']:>12,.0f}")
            # capital sensitivities
            for cap in (10_000.0, 1_000_000.0):
                rr = simulate(R["T"], R["D"], CarteaOptimal(GAMMA_PRIMARY, R["T"]["pool"]["spacing"], True, False, prim_name), GATE_SCENARIO, cap, gasinfo, fees)
                g = gate(rr["ret"], rr["pnl"]); pres.setdefault("capital_sensitivity", {})[str(int(cap))] = dict(final_equity=rr["final_equity"], **g)
                log("    " + fmt_gate(g, f"primary at capital {cap:,.0f}") + f"  final {rr['final_equity']:,.0f}")
            # gamma sweep gate (secondary, never the gate)
            log("\n  [gamma sweep, TYPICAL -- secondary arm, NOT the pre-registered gate]")
            for (name, scn), r in arms.items():
                if scn == GATE_SCENARIO and name.startswith("cartea_g") and "daily" in name and "skew" not in name:
                    g = gate(r["ret"], r["pnl"]); pres.setdefault("gamma_sweep", {})[name] = dict(**g, final_equity=r["final_equity"], delta_median=r.get("delta_median"), n_rebal=r["n_rebal_total"])
                    log("    " + fmt_gate(g, f"{name} d*med {r.get('delta_median', float('nan')) * 100:.2f}% rebal {r['n_rebal_total']}"))
            # cost monotonicity check (bug-class: cost sign)
            mono = []
            tol = 0.005 * CAPITAL          # path effects (a 2-block latency can land on a luckier price) are allowed up to 0.5% of capital
            for name in names:
                fe = [arms[(name, s)]["final_equity"] for s in ["ZERO_COST", "OPTIMISTIC", "TYPICAL", "PESSIMISTIC"] if (name, s) in arms]
                if len(fe) == 4:
                    mono.append((name, bool(fe[0] >= fe[1] - tol and fe[1] >= fe[2] - tol and fe[2] >= fe[3] - tol)))
            pres["cost_monotonic"] = dict(mono)
            log(f"  [cost sign] ZERO >= OPT >= TYP >= PESS final equity for every arm (tol 0.5% of capital): {all(v for _, v in mono)} " + ("" if all(v for _, v in mono) else str([n for n, v in mono if not v])))
        # compact arm summaries + daily series for the primary
        for (name, scn), r in arms.items():
            pres["arms"][f"{name}|{scn}"] = {k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in r.items()
                                              if k in ("final_equity", "start_equity", "n_rebal_total", "n_exit_total", "fees_total", "gas_total", "swapcost_total", "il_total", "n_nolp_days", "n_solve", "delta_median", "delta_p10", "delta_p90", "fee_share_mean", "bankrupt_day")}
            if scn in ("PESSIMISTIC", "OPTIMISTIC") and name == prim_name:
                pres["by_year"][f"{name}|{scn}"] = by_year(r)
                pres["gate"][f"{name}|{scn}"] = gate(r["ret"], r["pnl"])
                log("  " + fmt_gate(pres["gate"][f"{name}|{scn}"], f"{name} [{scn}]"))
        r = arms[(prim_name, GATE_SCENARIO)]
        pd.DataFrame(dict(day=[dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%d") for t in r["days"]], equity=r["equity"], pnl=r["pnl"], ret=r["ret"],
                          fees=r["fees"], gas=r["gas"], swapcost=r["swapcost"], il=r["il"], inpos=r["inpos"], n_rebal=r["n_rebal"], width=r["width"])).to_csv(RES / f"daily_{key}_primary_{GATE_SCENARIO}.csv", index=False)
        vv = R["D"]["valid"]; pi_v = R["D"]["pi"][vv]; s2_v = R["D"]["sigma2"][vv]
        pres["daily_inputs"] = dict(n_days=int(vv.sum()), pi_median=float(np.median(pi_v)), sigma_daily_median=float(np.median(np.sqrt(s2_v))),
                                    nolp_share=float((8 * pi_v <= s2_v).mean()), first_day=int(R["D"]["days"][np.argmax(vv)]), last_day=int(R["D"]["days"][-1]))
        results["pools"][key] = pres
    # verdict
    prim = results["pools"].get("USDC_WETH_005", {})
    g = prim.get("gate", {}).get("cartea_PRIMARY_g5e-07_daily")
    fl = prim.get("fluke", {}).get("cartea_PRIMARY_g5e-07_daily")
    bench_ok = all(b["beats"] for b in prim.get("benchmarks", {}).values()) if prim.get("benchmarks") else False
    clears = bool(g and g["clears"] and fl and fl["clears"])
    results["verdict"] = dict(primary_arm="cartea_PRIMARY_g5e-07_daily", scenario=GATE_SCENARIO, gate=g, fluke=fl, beats_all_benchmarks=bench_ok,
                              clears_bar=clears, confirmed=bool(clears and bench_ok))
    log(f"\n{'=' * 110}\nVERDICT (primary arm, {GATE_SCENARIO}): gate {'PASS' if g and g['clears'] else 'FAIL'}; fluke {'PASS' if fl and fl['clears'] else 'FAIL'}; "
        f"beats all four benchmarks: {bench_ok}  ->  {'CONFIRMED-eligible' if results['verdict']['confirmed'] else 'NOT CONFIRMED'}")
    any_pass = [(k, n) for k, pr in results["pools"].items() for n, gg in pr.get("gate", {}).items() if gg["clears"] and not n.startswith("bench")]
    log(f"arms passing gate 4 across all pools (before fluke/benchmarks): {any_pass}")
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
    ap.add_argument("--fetch", default=None, help="pool key to fetch (verified, chunked, resumable)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--head", type=int, default=None, help="fixed head block (default: chain head at first call)")
    ap.add_argument("--consolidate", default=None)
    ap.add_argument("--table", default=None, help="build the compact engine table for a pool key (needs consolidated .npy, or --dev)")
    ap.add_argument("--dev", action="store_true", help="build/run on the contiguous prefix of chunk files on disk (tag 'dev')")
    ap.add_argument("--tag", default=None, help="table tag (default 'table', or 'dev' with --dev)")
    ap.add_argument("--fees", action="store_true", help="fetch the 6-hourly eth_feeHistory samples over the primary table's span")
    ap.add_argument("--aave", action="store_true", help="fetch Aave v2 USDC liquidity rate daily (pre-2023-02-06)")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--diag", action="store_true", help="annual-restart by-year diagnostic on the primary pool (secondary, not the gate)")
    ap.add_argument("--pools", default="USDC_WETH_005,USDC_WETH_030,WBTC_WETH_030,USDC_USDT_001")
    ap.add_argument("--out", default="", help="suffix for results/run-log file names (e.g. _controls)")
    args = ap.parse_args()
    tag = args.tag or ("dev" if args.dev else "table")
    if args.fetch:
        fetch_pool(args.fetch, workers=args.workers, head=args.head)
        return
    if args.consolidate:
        consolidate(args.consolidate)
        return
    if args.table:
        build_table(args.table, tag=tag, chunk_prefix=args.dev)
        return
    if args.fees:
        fetch_fee_history(load_table("USDC_WETH_005", tag))
        return
    if args.aave:
        fetch_aave_v2_daily(load_table("USDC_WETH_005", tag))
        return
    if args.diag:
        run_restart_diag(tag=tag)
        return
    if args.run:
        run_all([p for p in args.pools.split(",") if p], tag=tag, out_suffix=args.out)


if __name__ == "__main__":
    main()
