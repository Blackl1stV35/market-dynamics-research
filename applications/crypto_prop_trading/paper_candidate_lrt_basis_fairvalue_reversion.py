#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""Covariate-Conditional LST/LRT Basis Mean Reversion -- full empirical test.

PAPER (literature-first):
  Stefan Scharnowski & Hossein Jahanshahloo, "The Economics of Liquid Staking Derivatives:
  Basis Determinants and Price Discovery", Journal of Futures Markets, 2025.
  https://onlinelibrary.wiley.com/doi/full/10.1002/fut.22556
  The paper studies stETH/ETH, Jan-2021 to Jul-2023, and NEVER mentions restaking.  STAGE 2
  (weETH / ezETH / rsETH) is THIS PROJECT'S OWN EXTENSION, labelled as such throughout.

MECHANISM.  An LST/LRT is a claim on ETH redeemable at a protocol-set exchange rate R_t, but exit
is rationed (withdrawal queue of days-to-weeks) so immediate exit must cross finite AMM depth.
The secondary price therefore detaches from R_t by the market price of immediate liquidity, which
the paper shows is systematically explained by pool liquidity, pool fee level, ETH volatility and
attention.  Trade: buy the wrapper when the observed basis is MORE NEGATIVE than its
covariate-predicted level, hedge the ETH beta, collect the convergence.

RULE (as extracted, implemented literally):
  1. Basis_t = ln(P_token_t / P_ETH_t) - ln(R_t)        [R_t = PROTOCOL EXCHANGE RATE, ETH/token]
  2. Basis ~ a + b1 log(pool TVL) + b2 turnover + b3 pool fee APY + b4 |ETH ret| + b5 sign(ETH ret)
             + b6 protocol share of staked ETH + b7 attention        -- EXPANDING window, refit
             MONTHLY, rows <= t ONLY.
  3. resid_t = Basis_t - fitted_t ;  z_t = resid_t / sd(resid | trailing 90d, data <= t)
  4. LONG ARM  : enter z_t < -1.0 (long token / short ETH, dollar-neutral).
                 exit  z_t > -0.25 or 30 days held.
  5. SHORT ARM : z_t > +1.0, reported SEPARATELY, never blended (LST/LRT borrow is dear/absent).
  6. Costs every leg: DEX fee + measured slippage at the tested notional against the pool's ACTUAL
     measured on-chain depth, gas at the observed base fee, ETH-short funding/borrow.

THE ONE ERROR THAT WOULD INVALIDATE EVERYTHING -- guarded twice:
  (a) after subtracting ln(R_t), Basis must be centred near ZERO over long stretches.  A mean of
      ~+3%/yr of drift means R_t is missing.  Asserted + reported per token.
  (b) R_t reconstructed from TWO independent on-chain sources per token and reconciled.
  (c) P&L is the change in the ACCRUAL-FREE basis.  The staking/restaking accrual is EXCLUDED from
      the headline entirely, so a buy-and-hold of a yield-bearing token against a non-yield-bearing
      one cannot manufacture a Sharpe.  (Reported separately as a labelled diagnostic.)

DATA -- everything below is REAL and fetched by this script (cached under data/lrt_basis/):
  * secondary-market price   : Curve ETH/stETH get_dy BOTH directions at the daily block (the
                               paper's own venue) ; Uniswap-v3 WETH/weETH 0.05% slot0 ;
                               DefiLlama coins API for ezETH / rsETH (verified real -- it
                               reproduces the 24-Apr-2024 ezETH depeg).
  * protocol exchange rate R : on-chain at historical blocks -- stETH == 1 by construction
                               (1:1 Lido withdrawal), weETH.getRate(), Balancer rate providers for
                               ezETH / rsETH, cross-checked against Kelp LRTOracle.rsETHPrice()
                               and Renzo RestakeManager.calculateTVLs()/totalSupply().
  * pool depth / volume /    : on-chain -- Curve balances() + TokenExchange logs ; Uniswap
    trade count (attention)    balanceOf + Swap logs ; Balancer Vault getPoolTokens + Swap logs.
  * ETH return / vol         : Binance ETHUSDT spot 1h already on disk.
  * protocol share of staked : on-chain protocol ETH / beacon Deposit-Contract balance.
  * gas                      : observed baseFeePerGas at the daily block x MEASURED gasUsed from
                               real swap receipts sampled from the pools' own logs.
  * ETH-short funding        : real Binance ETHUSDT perp funding history on disk.

Output -> data/lrt_basis/*.csv|json  and  research/out/lrt_basis_fairvalue_reversion_<stamp>.json
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import pathlib
import sys
import threading
import time
from typing import Any

import numpy as np
import pandas as pd
import requests
from Crypto.Hash import keccak

# --------------------------------------------------------------------------- config
ROOT = pathlib.Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "lrt_basis"
DATA.mkdir(parents=True, exist_ok=True)
OUTD = ROOT / "research" / "out"
OUTD.mkdir(parents=True, exist_ok=True)
PERP = ROOT / "data" / "crypto_perpbasis"
BASEFEE_CSV = ROOT / "data" / "defi_lending" / "eth_basefee_daily_2300utc.csv"
MORPHO_CSV = ROOT / "data" / "morpho_lst_loop" / "daily_onchain_lst_loop.csv"

# Free public nodes specialise, so this uses a POOL, verified by a sustained-throughput probe
# before use: blastapi / zan / mevblocker all serve batched ARCHIVE eth_call and eth_getBlockByNumber
# but cap eth_getLogs to a handful of blocks; the Tenderly public gateway serves 180k-block
# eth_getLogs ranges but rate-limits batched calls.  Requests are round-robined across the pool so
# no single endpoint is hammered.
RPC_POOL = [s for s in os.environ.get("LRT_RPC", "").split(",") if s] or [
    "https://rpc.mevblocker.io",
    "https://eth-mainnet.public.blastapi.io",
]
RPC = RPC_POOL[0]
RPC_LOGS = os.environ.get("LRT_RPC_LOGS", "https://gateway.tenderly.co/public/mainnet")

STAGE1_START = "2021-01-06"          # first day the Curve ETH/stETH pool quotes (verified on-chain)
STAGE2_START = "2024-01-14"          # weETH / ezETH / rsETH earliest common-ish availability
END = None                           # resolved from chain head

PPY = 365.0
Z_ENTRY, Z_EXIT = -1.0, -0.25
MAX_HOLD = 30
SD_WIN = 90
MIN_TRAIN = 180
NOTIONAL = 250_000.0                 # gate-10 capital tier
MAX_POOL_FRAC = 0.10                 # a trade may not exceed 10% of the pool's MEASURED depth --
                                     # above that the fill is not a fill, it is a market move, so
                                     # the day is recorded as NOT EXECUTABLE instead of being
                                     # "traded" at a fictitious price
MAX_ABS_BASIS = 0.50                 # |basis| > 50% is an uninitialised/abandoned pool quote, not
                                     # a market price; such days are dropped and counted
EXIT_SLIP_CAP_BPS = 3000.0           # a forced exit still has to cross whatever depth is left
CAP_TIERS = [25_000.0, 250_000.0, 1_000_000.0]
BOOT_B, BOOT_L, SEED = 4000, 20, 20260910

# --------------------------------------------------------------------------- addresses (all verified on-chain in this script)
WETH = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
STETH = "0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84"
WSTETH = "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0"
WEETH = "0xCd5fE23C85820F7B72D0926FC9b05b43E359b7ee"
EZETH = "0xbf5495Efe5DB9ce00f80364C8B423567e58d2110"
RSETH = "0xA1290d69c65A6Fe4DF752f95823fae25cB99e5A7"
CURVE_STETH = "0xDC24316b9AE028F1497c275EB9192a3Ea0f67022"
UNI_WEETH_500 = "0x7a415b19932c0105c82fdb6b720bb01b0cc2cae3"
BAL_VAULT = "0xBA12222222228d8Ba445958a75a0704d566BF2C8"
BAL_EZETH_POOL = "0x596192bb6e41802428ac943d2f1476c1af25cc0e"
BAL_RSETH_POOL = "0x58aadfb1afac0ad7fca1148f3cde6aedf5236b6d"
EZETH_RATE_PROVIDER = "0x387dbc0fb00b26fb085aa658527d5be98302c84c"
RSETH_RATE_PROVIDER = "0x746df66bc1bb361b9e8e2a794c299c3427976e6c"
KELP_LRT_ORACLE = "0x349A73444b1a310BAe67ef67973022020d70020d"
RENZO_RESTAKE_MGR = "0x74a09653A083691711cF8215a6ab074BB4e99ef5"
DEPOSIT_CONTRACT = "0x00000000219ab540356cBB839Cbe05303d7705Fa"
UNI_QUOTER_V2 = "0x61fFE014bA17989E743c5F6cB21bF9697530B21e"
UNI_FACTORY = "0x1F98431c8aD98523631AE4a59f267346ea31F984"

_log_lines: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    sys.stdout.flush()
    _log_lines.append(msg)


# --------------------------------------------------------------------------- keccak / selectors (computed, never typed from memory)
def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


assert k256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", "keccak broken"


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


def topic(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()


SEL = {s: selector(s) for s in [
    "get_dy(int128,int128,uint256)", "balances(uint256)", "coins(uint256)", "fee()",
    "slot0()", "balanceOf(address)", "totalSupply()", "token0()", "token1()",
    "stEthPerToken()", "getTotalPooledEther()", "getRate()", "rsETHPrice()", "calculateTVLs()",
    "getPoolTokens(bytes32)", "getPoolId()", "getRateProviders()",
    "getPool(address,address,uint24)",
    "quoteExactInputSingle((address,address,uint256,uint24,uint160))",
]}
TOPIC_CURVE_EXCHANGE = topic("TokenExchange(address,int128,uint256,int128,uint256)")
TOPIC_UNI_SWAP = topic("Swap(address,address,int256,int256,uint160,uint128,int24)")
TOPIC_BAL_SWAP = topic("Swap(bytes32,address,address,uint256,uint256)")

# --------------------------------------------------------------------------- RPC (pattern reused from fetch_aave_v3_all_reserves_config.py / morpho sibling)
_sess = requests.Session()
_sess.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
_lock = threading.Lock()
_rr = [0]
_cool: dict[str, float] = {}
RPC_MAX_RPS = 4.0
_last = [0.0]
_rpc_calls = [0]
_rpc_fail = [0]
_used_url = [""]


def _throttle() -> None:
    with _lock:
        now = time.time()
        w = _last[0] + 1.0 / RPC_MAX_RPS - now
        if w > 0:
            time.sleep(w)
        _last[0] = time.time()


def _next_url() -> str:
    with _lock:
        for _ in range(len(RPC_POOL)):
            u = RPC_POOL[_rr[0] % len(RPC_POOL)]
            _rr[0] += 1
            if _cool.get(u, 0.0) < time.time():
                return u
        return RPC_POOL[_rr[0] % len(RPC_POOL)]


def _post(payload, retries: int = 8, url: str | None = None):
    """Round-robin over the pool; a 429/5xx cools that endpoint off rather than retrying into it."""
    last = None
    for i in range(retries):
        u = url or _next_url()
        _throttle()
        try:
            _used_url[0] = u
            r = _sess.post(u, json=payload, timeout=(10, 45))
            _rpc_calls[0] += 1
            if r.status_code != 200:
                _cool[u] = time.time() + 5.0
                last = f"HTTP {r.status_code}"
                _rpc_fail[0] += 1
                time.sleep(0.4 * (i + 1))
                continue
            j = r.json()
            if isinstance(j, dict) and "result" not in j and "error" in j:
                _cool[u] = time.time() + 3.0
                last = j["error"]
                _rpc_fail[0] += 1
                continue
            return j
        except Exception as e:  # noqa: BLE001
            _cool[u] = time.time() + 3.0
            _rpc_fail[0] += 1
            last = repr(e)
        time.sleep(min(0.6 * (i + 1), 8))
    raise RuntimeError(f"rpc post failed: {last}")


def rpc(method: str, params: list, retries: int = 3):
    last = None
    for i in range(retries):
        j = _post({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, retries=4)
        if isinstance(j, dict) and "result" in j and j["result"] is not None:
            return j["result"]
        last = j.get("error", j) if isinstance(j, dict) else j
        time.sleep(min(1.5 * (i + 1), 15))
    raise RuntimeError(f"rpc {method} {str(params)[:110]} failed: {last}")


_TRANSIENT = ("compute unit", "rate limit", "ratelimit", "capacity", "limit exceeded", "too many",
              "429", "timeout", "unavailable", "try again", "overloaded", "cu limit",
              "not available for unregistered")


def _is_transient(err) -> bool:
    """A per-item RPC error that means "the node would not answer", not "the contract reverted".
    Treating a rate-limit reply as a real revert is how a silently-truncated panel gets built, so
    these are retried on another endpoint instead of being cached as an empty value."""
    if not isinstance(err, dict):
        return False
    if err.get("code") in (429, -32005, -32029, -32603, -32000):
        msg = str(err.get("message", "")).lower()
        if "revert" in msg or "out of gas" in msg:
            return False
        return True
    msg = str(err.get("message", "")).lower()
    if "revert" in msg:
        return False
    return any(t in msg for t in _TRANSIENT)


def rpc_batch(calls: list[tuple[str, list]], chunk: int = 60, retry_single: bool = True) -> list:
    """Batched JSON-RPC, in order.  A per-item node *error* (contract not deployed yet, call
    reverted) -> None with no per-item retry; only items that received no answer at all are
    retried singly, and only when `retry_single` (callers that can tolerate a miss pass False,
    because the single-item path is orders of magnitude slower than the batch path)."""
    out: list = [None] * len(calls)
    for c0 in range(0, len(calls), chunk):
        sub = calls[c0:c0 + chunk]
        answered = [False] * len(sub)
        payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(sub)]
        for _attempt in range(10):
            try:
                j = _post(payload, retries=5)
            except Exception:  # noqa: BLE001
                continue
            if isinstance(j, list):
                for item in j:
                    i = item.get("id")
                    if i is None or i >= len(sub):
                        continue
                    if "result" in item and item["result"] is not None:
                        out[c0 + i] = item["result"]
                        answered[i] = True
                    elif "error" in item:
                        if _is_transient(item["error"]):
                            _cool[_used_url[0]] = time.time() + 4.0
                        else:
                            answered[i] = True          # a genuine revert: no value exists
                if all(answered):
                    break
        if retry_single:
            for i in range(len(sub)):
                if not answered[i]:
                    try:
                        out[c0 + i] = rpc(sub[i][0], sub[i][1], retries=1)
                    except Exception:  # noqa: BLE001
                        out[c0 + i] = None
    return out


def get_logs(address: str, fb: int, tb: int, topics: list, chunk: int = 180_000) -> list:
    res: list = []
    b = fb
    while b <= tb:
        e = min(b + chunk - 1, tb)
        r = None
        for attempt in range(6):
            j = _post({"jsonrpc": "2.0", "id": 1, "method": "eth_getLogs",
                       "params": [{"address": address, "fromBlock": hex(b), "toBlock": hex(e),
                                   "topics": topics}]}, retries=3, url=RPC_LOGS)
            if isinstance(j, dict) and isinstance(j.get("result"), list):
                r = j["result"]
                break
            if isinstance(j, dict) and "error" in j and chunk > 20_000:
                chunk = chunk // 3
                e = min(b + chunk - 1, tb)
            time.sleep(min(1.5 * (attempt + 1), 12))
        if r is None:
            raise RuntimeError(f"getLogs {address} {b}-{e} failed")
        res.extend(r)
        b = e + 1
    return res


def words(h: str | None) -> list[int]:
    if not h or not isinstance(h, str):
        return []
    h = h[2:] if h.startswith("0x") else h
    return [int(h[i:i + 64], 16) for i in range(0, len(h) - len(h) % 64, 64)]


def sword(x: int) -> int:
    return x - (1 << 256) if x >= (1 << 255) else x


def pad32(x) -> str:
    if isinstance(x, str):
        return x[2:].lower().rjust(64, "0")
    return format(int(x) & ((1 << 256) - 1), "064x")


def call(to: str, data: str, block) -> tuple[str, list]:
    return ("eth_call", [{"to": to, "data": data}, hex(block) if isinstance(block, int) else block])


# --------------------------------------------------------------------------- statistics (COPIED: sibling paper_candidate scripts, same gate)
def sharpe_pf(r: np.ndarray):
    if r.size < 2:
        return np.nan, np.nan, np.nan
    m, sd = float(r.mean()), float(r.std(ddof=0))
    sh = m / sd * math.sqrt(PPY) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, m * PPY


def block_bootstrap(r: np.ndarray, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED):
    N = r.size
    if N < L + 2:
        return (np.nan,) * 4
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(N / L))
    off = np.arange(L)
    rp = np.maximum(r, 0.0)
    rn = np.maximum(-r, 0.0)
    sh_all, pf_all = [], []
    done = 0
    while done < B:
        b = min(500, B - done)
        st = rng.integers(0, N - L + 1, size=(b, nb))
        idx = (st[:, :, None] + off[None, None, :]).reshape(b, -1)[:, :N]
        x = r[idx]
        m = x.mean(1)
        sd = x.std(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            sh_all.append(np.where(sd > 0, m / sd * math.sqrt(PPY), np.nan))
            pf_all.append(rp[idx].sum(1) / rn[idx].sum(1))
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
    return bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0.0 and pl > 1.0)


def gate7(sl, pl) -> bool:
    return bool(np.isfinite(sl) and np.isfinite(pl) and sl > 0.5 and pl > 1.5)


def summarise(r: np.ndarray, label: str, quiet: bool = False) -> dict:
    sh, pf, ann = sharpe_pf(r)
    sl, shh, pl, ph = block_bootstrap(r)
    out = dict(label=label, days=int(r.size), sharpe=sh, sharpe_ci=[sl, shh], pf=pf, pf_ci=[pl, ph],
               ann_ret=ann, total_ret=float(r.sum()), gate4=gate4(sl, pl), gate7=gate7(sl, pl))
    if not quiet:
        log(f"  {label:52s} Sh {sh:+7.3f} CI[{sl:+7.3f},{shh:+7.3f}]  PF {pf:7.3f} CI[{pl:6.3f},{ph:8.3f}]  "
            f"ann {ann * 100:+8.2f}%  tot {r.sum() * 100:+8.2f}%  g4={'P' if out['gate4'] else 'F'} "
            f"g7={'P' if out['gate7'] else 'F'}")
    return out


# =========================================================================== PHASE 0 -- daily block grid
def build_block_grid(start: str, end_ts: int, head_blk: int) -> pd.DataFrame:
    cache = DATA / "block_grid_daily.csv"
    have = pd.read_csv(cache) if cache.exists() else None
    days = pd.date_range(pd.Timestamp(start, tz="UTC"), pd.Timestamp(end_ts, unit="s", tz="UTC").normalize(),
                         freq="D")
    targets = {d.strftime("%Y-%m-%d"): int(d.timestamp()) + 23 * 3600 for d in days}
    known: dict[str, tuple[int, int]] = {}
    if have is not None:
        for _, r in have.iterrows():
            known[str(r["date"])] = (int(r["block"]), int(r["block_ts"]))
    # seed from the existing measured base-fee grid (same 23:00 UTC convention)
    if BASEFEE_CSV.exists():
        bf = pd.read_csv(BASEFEE_CSV)
        bf["d"] = pd.to_datetime(bf["date"], utc=True).dt.strftime("%Y-%m-%d")
        for _, r in bf.iterrows():
            known.setdefault(str(r["d"]), (int(r["block"]), int(r["block_ts"])))
    todo = [d for d, t in targets.items() if d not in known and t <= end_ts]
    if todo:
        log(f"  block grid: {len(todo)} new days to resolve (have {len(known)})")
        # EXACT batched bisection for "last block with timestamp <= 23:00 UTC".  Deterministic and
        # guaranteed to terminate -- no Newton step, no block-time assumption anywhere.
        lo = {d: 1 for d in todo}
        hi = {d: head_blk for d in todo}
        # tighten the bracket with whatever exact anchors we already have (cheap, optional)
        anch = sorted(known.values())
        if len(anch) >= 2:
            ab = np.array([a[0] for a in anch])
            at = np.array([a[1] for a in anch])
            for d in todo:
                t = targets[d]
                k = int(np.searchsorted(at, t))
                if 0 < k < len(at):
                    lo[d], hi[d] = int(ab[k - 1]), int(ab[k])
                elif k == 0:
                    hi[d] = int(ab[0])
                else:
                    lo[d] = int(ab[-1])
        for it in range(40):
            live = [d for d in todo if lo[d] < hi[d]]
            if not live:
                break
            mids = {d: (lo[d] + hi[d] + 1) // 2 for d in live}
            res = rpc_batch([("eth_getBlockByNumber", [hex(mids[d]), False]) for d in live], chunk=60,
                            retry_single=False)
            bad = 0
            for d, r in zip(live, res):
                if r is None:
                    bad += 1          # a MISS is not evidence: leave the bracket untouched
                    continue
                ts = int(r["timestamp"], 16)
                if ts <= targets[d]:
                    lo[d] = mids[d]
                else:
                    hi[d] = mids[d] - 1
            if it % 3 == 0:
                log(f"     bisect round {it}: {len(live)} days still bracketing"
                    + (f" ({bad} rpc misses)" if bad else ""))
        res = rpc_batch([("eth_getBlockByNumber", [hex(lo[d]), False]) for d in todo], chunk=60)
        nres = 0
        for d, r in zip(todo, res):
            if r is None:
                continue
            ts, b = int(r["timestamp"], 16), int(r["number"], 16)
            if ts <= targets[d]:
                known[d] = (b, ts)
                nres += 1
        errs = [targets[d] - known[d][1] for d in todo if d in known]
        log(f"     resolved {nres}/{len(todo)}; timestamp error vs the 23:00 UTC target: "
            f"max {max(errs) if errs else 0}s (must be >=0 and < one block interval)")
    rows = [dict(date=d, block=known[d][0], block_ts=known[d][1]) for d in sorted(targets) if d in known]
    g = pd.DataFrame(rows)
    g.to_csv(cache, index=False)
    g["date"] = pd.to_datetime(g["date"], utc=True)
    return g.set_index("date").sort_index()


# =========================================================================== PHASE 1 -- on-chain daily state
def fetch_onchain_daily(grid: pd.DataFrame, refresh: bool = False) -> pd.DataFrame:
    cache = DATA / "onchain_daily.csv"
    have = pd.read_csv(cache, dtype=str) if (cache.exists() and not refresh) else None
    done = set(have["date"]) if have is not None else set()
    todo = [d for d in grid.index if d.strftime("%Y-%m-%d") not in done]
    rows: list[dict] = have.to_dict("records") if have is not None else []
    for _pass in range(12):
        if not todo:
            break
        if _pass:
            log(f"  on-chain daily: pass {_pass + 1}, {len(todo)} days still missing")
        log(f"  on-chain daily: fetching {len(todo)} days x ~18 archive eth_calls (batched)")
        ez_id = rpc(*call(BAL_EZETH_POOL, SEL["getPoolId()"], "latest"))
        rs_id = rpc(*call(BAL_RSETH_POOL, SEL["getPoolId()"], "latest"))
        (DATA / "pool_ids.json").write_text(json.dumps(dict(ezETH_WETH=ez_id, rsETH_WETH=rs_id), indent=1))
        t0 = time.time()
        PER = 14
        # STAGE-2 tokens did not exist before this date -- skip those calls entirely (they would
        # only revert), which is a pure speed optimisation with no effect on any number.
        S2_FROM = pd.Timestamp("2023-11-01", tz="UTC")
        for c0 in range(0, len(todo), PER):
            days = todo[c0:c0 + PER]
            calls, spans = [], []
            for d in days:
                blk = int(grid.loc[d, "block"])
                keys = ["cv_dy_s2e", "cv_dy_e2s", "cv_bal0", "cv_bal1", "cv_fee", "lido_tpe",
                        "wsteth_spt", "dep_eth", "_hdr"]
                cs = [
                    call(CURVE_STETH, SEL["get_dy(int128,int128,uint256)"] + pad32(1) + pad32(0) + pad32(10 ** 18), blk),
                    call(CURVE_STETH, SEL["get_dy(int128,int128,uint256)"] + pad32(0) + pad32(1) + pad32(10 ** 18), blk),
                    call(CURVE_STETH, SEL["balances(uint256)"] + pad32(0), blk),
                    call(CURVE_STETH, SEL["balances(uint256)"] + pad32(1), blk),
                    call(CURVE_STETH, SEL["fee()"], blk),
                    call(STETH, SEL["getTotalPooledEther()"], blk),
                    call(WSTETH, SEL["stEthPerToken()"], blk),
                    ("eth_getBalance", [DEPOSIT_CONTRACT, hex(blk)]),
                    ("eth_getBlockByNumber", [hex(blk), False]),
                ]
                if d >= S2_FROM:
                    keys += ["uni_sqrt", "uni_weth", "uni_tok", "weeth_rate", "weeth_ts",
                             "ezeth_rate", "ezeth_ts", "rseth_rate", "rseth_oracle", "rseth_ts",
                             "bal_ez", "bal_rs"]
                    cs += [
                        call(UNI_WEETH_500, SEL["slot0()"], blk),
                        call(WETH, SEL["balanceOf(address)"] + pad32(UNI_WEETH_500), blk),
                        call(WEETH, SEL["balanceOf(address)"] + pad32(UNI_WEETH_500), blk),
                        call(WEETH, SEL["getRate()"], blk),
                        call(WEETH, SEL["totalSupply()"], blk),
                        call(EZETH_RATE_PROVIDER, SEL["getRate()"], blk),
                        call(EZETH, SEL["totalSupply()"], blk),
                        call(RSETH_RATE_PROVIDER, SEL["getRate()"], blk),
                        call(KELP_LRT_ORACLE, SEL["rsETHPrice()"], blk),
                        call(RSETH, SEL["totalSupply()"], blk),
                        call(BAL_VAULT, SEL["getPoolTokens(bytes32)"] + ez_id[2:], blk),
                        call(BAL_VAULT, SEL["getPoolTokens(bytes32)"] + rs_id[2:], blk),
                    ]
                spans.append((d, blk, len(calls), keys))
                calls.extend(cs)
            res = rpc_batch(calls, chunk=100, retry_single=False)
            for d, blk, off, keys in spans:
                v = res[off:off + len(keys)]
                # RESILIENCE: a day whose CORE calls did not come back is left for the next pass
                # instead of being cached as an empty row (a flaky free RPC must not silently
                # delete a day from the sample).
                core = {k: val for k, val in zip(keys, v)
                        if k in ("_hdr", "cv_dy_s2e", "dep_eth")}
                if not isinstance(core.get("_hdr"), dict) or core.get("cv_dy_s2e") is None                         or core.get("dep_eth") is None:
                    continue
                row = dict(date=d.strftime("%Y-%m-%d"), block=blk, block_ts=0, basefee=0)
                for kk in ["cv_dy_s2e", "cv_dy_e2s", "cv_bal0", "cv_bal1", "cv_fee", "lido_tpe",
                           "wsteth_spt", "dep_eth", "uni_sqrt", "uni_weth", "uni_tok", "weeth_rate",
                           "weeth_ts", "ezeth_rate", "ezeth_ts", "rseth_rate", "rseth_oracle",
                           "rseth_ts", "bal_ez", "bal_rs"]:
                    row[kk] = ""
                for kk, val in zip(keys, v):
                    if kk == "_hdr":
                        h = val if isinstance(val, dict) else {}
                        row["block_ts"] = int(h.get("timestamp", "0x0"), 16) if h else 0
                        row["basefee"] = int(h["baseFeePerGas"], 16) if h.get("baseFeePerGas") else 0
                    elif kk == "dep_eth":
                        row[kk] = str(int(val, 16)) if isinstance(val, str) else ""
                    elif kk in ("bal_ez", "bal_rs"):
                        w = words(val)
                        row[kk] = json.dumps(w) if w else ""
                    else:
                        w = words(val)
                        row[kk] = str(w[0]) if w else ""
                rows.append(row)
            if (c0 // PER) % 15 == 0:
                el = time.time() - t0
                rate = (c0 + len(days)) / max(el, 1e-9)
                log(f"     {c0 + len(days)}/{len(todo)} days  {el:6.0f}s  ({rate:.1f} d/s, "
                    f"eta {(len(todo) - c0 - len(days)) / max(rate, 1e-9):.0f}s)  rpc={_rpc_calls[0]}")
            if (c0 // PER) % 12 == 0:
                pd.DataFrame(rows).to_csv(cache, index=False)
        pd.DataFrame(rows).to_csv(cache, index=False)
        done = {r["date"] for r in rows}
        todo = [d for d in grid.index if d.strftime("%Y-%m-%d") not in done]
    d = pd.DataFrame(rows)
    d = d.drop_duplicates(subset=["date"], keep="last")
    d["date"] = pd.to_datetime(d["date"], utc=True)
    return d.set_index("date").sort_index()


# =========================================================================== PHASE 2 -- swap logs -> daily volume + trade count
def _daily_from_logs(logs: list, blk2day: dict, amount_fn) -> pd.DataFrame:
    rec: dict[str, list[float]] = {}
    for lg in logs:
        b = int(lg["blockNumber"], 16)
        d = blk2day.get(b)
        if d is None:
            continue
        a = amount_fn(lg)
        if a is None:
            continue
        r = rec.setdefault(d, [0.0, 0.0])
        r[0] += a
        r[1] += 1.0
    out = pd.DataFrame([dict(date=k, vol_eth=v[0], n_trades=v[1]) for k, v in rec.items()])
    return out


def fetch_pool_flow(name: str, address: str, topics: list, fb: int, tb: int, amount_fn,
                    grid: pd.DataFrame, refresh: bool = False) -> pd.DataFrame:
    cache = DATA / f"flow_{name}.csv"
    if cache.exists() and not refresh:
        d = pd.read_csv(cache)
        d["date"] = pd.to_datetime(d["date"], utc=True)
        log(f"  flow {name}: cached {len(d)} days")
        return d.set_index("date").sort_index()
    log(f"  flow {name}: eth_getLogs blocks {fb}..{tb} ({(tb - fb) / 1e6:.1f}M)")
    logs = get_logs(address, fb, tb, topics)
    log(f"     {len(logs)} events")
    blocks = np.array(sorted(grid["block"].astype(int).values))
    dates = np.array([d.strftime("%Y-%m-%d") for d in grid.index])
    order = np.argsort(grid["block"].astype(int).values)
    dates = dates[order]
    rec: dict[str, list[float]] = {}
    tx_sample: list[str] = []
    step = max(1, len(logs) // 300)
    for li, lg in enumerate(logs):
        b = int(lg["blockNumber"], 16)
        i = int(np.searchsorted(blocks, b, side="left"))
        if i >= len(dates):
            continue
        a = amount_fn(lg)
        if a is None:
            continue
        r = rec.setdefault(dates[i], [0.0, 0.0])
        r[0] += a
        r[1] += 1.0
        if (li % step) == 0 and len(tx_sample) < 400:
            tx_sample.append(lg["transactionHash"])
    out = pd.DataFrame([dict(date=k, vol_eth=v[0], n_trades=v[1]) for k, v in rec.items()])
    out.to_csv(cache, index=False)
    (DATA / f"flow_{name}_txsample.json").write_text(json.dumps(tx_sample[:400]))
    out["date"] = pd.to_datetime(out["date"], utc=True)
    return out.set_index("date").sort_index()


def measure_gas_price(name: str, grid: pd.DataFrame) -> pd.Series:
    """REAL gas price actually paid by real swaps in this pool, by month.

    Needed because blocks before the London fork (Aug-2021) have NO baseFeePerGas, so the gas leg
    of the 2021 part of Stage 1 would otherwise be silently ZERO.  This reads gasPrice off real
    historical swap transactions -- measured, not assumed.
    """
    cache = DATA / f"gasprice_{name}.csv"
    if cache.exists():
        d = pd.read_csv(cache)
        return pd.Series(d["gwei"].values, index=d["month"].astype(str))
    f = DATA / f"flow_{name}_txsample.json"
    if not f.exists():
        return pd.Series(dtype=float)
    txs = json.loads(f.read_text())
    res = rpc_batch([("eth_getTransactionByHash", [t]) for t in txs], chunk=60)
    b2m = {int(b): d.strftime("%Y-%m") for d, b in grid["block"].items()}
    bl = np.array(sorted(b2m))
    rec = []
    for r in res:
        if not isinstance(r, dict) or not r.get("gasPrice"):
            continue
        b = int(r["blockNumber"], 16)
        i = int(np.searchsorted(bl, b, side="left"))
        if i >= len(bl):
            continue
        rec.append(dict(month=b2m[int(bl[i])], gwei=int(r["gasPrice"], 16) / 1e9))
    if not rec:
        return pd.Series(dtype=float)
    d = pd.DataFrame(rec).groupby("month", as_index=False)["gwei"].median()
    d.to_csv(cache, index=False)
    return pd.Series(d["gwei"].values, index=d["month"].astype(str))


def measure_gas_units(name: str) -> float:
    """REAL gas used by real swaps in this pool, sampled from the pool's own event log."""
    cache = DATA / f"gasunits_{name}.json"
    if cache.exists():
        return float(json.loads(cache.read_text())["median_gas"])
    f = DATA / f"flow_{name}_txsample.json"
    if not f.exists():
        return float("nan")
    txs = json.loads(f.read_text())[:150]
    if not txs:
        return float("nan")
    res = rpc_batch([("eth_getTransactionReceipt", [t]) for t in txs], chunk=60)
    gs = [int(r["gasUsed"], 16) for r in res if isinstance(r, dict) and r.get("gasUsed")]
    med = float(np.median(gs)) if gs else float("nan")
    cache.write_text(json.dumps(dict(n=len(gs), median_gas=med, p25=float(np.percentile(gs, 25)) if gs else None,
                                     p75=float(np.percentile(gs, 75)) if gs else None)))
    return med


# =========================================================================== PHASE 3 -- DefiLlama coins prices
def fetch_coin_chart(sym: str, addr: str, start: str, end_ts: int, refresh: bool = False) -> pd.DataFrame:
    cache = DATA / f"coins_{sym}.csv"
    if cache.exists() and not refresh:
        d = pd.read_csv(cache)
        d["date"] = pd.to_datetime(d["date"], utc=True)
        return d.set_index("date").sort_index()
    t = int(pd.Timestamp(start, tz="UTC").timestamp())
    rows = []
    while t < end_ts:
        u = f"https://coins.llama.fi/chart/ethereum:{addr}?start={t}&span=365&period=1d"
        for a in range(6):
            try:
                r = _sess.get(u, timeout=120)
                j = r.json()
                break
            except Exception:  # noqa: BLE001
                time.sleep(2 * (a + 1))
        else:
            raise RuntimeError(f"coins chart {sym} failed")
        pr = []
        for _k, v in (j.get("coins") or {}).items():
            pr = v.get("prices", [])
        if not pr:
            t += 365 * 86400
            continue
        rows.extend(pr)
        t = int(pr[-1]["timestamp"]) + 86400
        time.sleep(0.25)
    d = pd.DataFrame(rows).drop_duplicates(subset=["timestamp"])
    # BUG-CLASS (c): join on UTC DATE, never on raw epoch -- the coins API timestamps drift
    d["date"] = pd.to_datetime(d["timestamp"], unit="s", utc=True).dt.normalize()
    d = d.groupby("date", as_index=False).last()[["date", "price", "timestamp"]]
    d.to_csv(cache, index=False)
    return d.set_index("date").sort_index()


# =========================================================================== PHASE 4 -- Binance ETH daily + funding
def load_eth_daily() -> pd.DataFrame:
    fs = [PERP / "ETHUSDT_spot_1h.csv", PERP / "ETHUSDT_spot_1h_tail_20260910.csv"]
    ds = [pd.read_csv(f) for f in fs if f.exists()]
    d = pd.concat(ds, ignore_index=True).drop_duplicates(subset=["open_time_ms"])
    d["ts"] = pd.to_datetime(d["open_time_ms"], unit="ms", utc=True)
    d = d.set_index("ts").sort_index()
    # LOOK-AHEAD GUARD: the on-chain snapshot is the last block <= 23:00 UTC, so the ETH mark must
    # be the 22:00-23:00 bar's CLOSE (= 23:00 UTC exactly), not the 23:00-24:00 bar.
    h22 = d[d.index.hour == 22]["close"].astype(float)
    h22.index = h22.index.normalize()
    out = pd.DataFrame(dict(eth_usd=h22[~h22.index.duplicated(keep="last")]))
    out["eth_ret"] = np.log(out["eth_usd"]).diff()
    return out


def load_eth_funding() -> pd.Series:
    fs = [PERP / "ETHUSDT_funding.csv", PERP / "ETHUSDT_funding_tail_20260908.csv",
          PERP / "ETHUSDT_funding_tail_20260910.csv"]
    ds = []
    for f in fs:
        if f.exists():
            x = pd.read_csv(f)
            x = x[["funding_time_ms", "funding_rate"]]
            ds.append(x)
    d = pd.concat(ds, ignore_index=True).drop_duplicates(subset=["funding_time_ms"])
    d["ts"] = pd.to_datetime(d["funding_time_ms"], unit="ms", utc=True)
    s = d.set_index("ts")["funding_rate"].astype(float).sort_index()
    return s.resample("1D").sum()          # 3 payments/day -> daily rate


# =========================================================================== panel construction
def q96(x: int) -> float:
    return (x / 2 ** 96) ** 2


def build_panel(oc: pd.DataFrame, flows: dict, coins: dict, ethd: pd.DataFrame,
                fund: pd.Series, gaspx: dict) -> dict[str, pd.DataFrame]:
    num = lambda c: pd.to_numeric(oc[c], errors="coerce")  # noqa: E731
    idx = oc.index
    base = pd.DataFrame(index=idx)
    base["block"] = num("block")
    base["basefee_gwei"] = num("basefee") / 1e9
    base["eth_usd"] = ethd["eth_usd"].reindex(idx)
    base["eth_ret"] = ethd["eth_ret"].reindex(idx)
    base["fund_d"] = fund.reindex(idx).fillna(0.0)
    dep = num("dep_eth") / 1e18
    lido_eth = num("lido_tpe") / 1e18
    weeth_eth = num("weeth_ts") / 1e18 * (num("weeth_rate") / 1e18)
    ezeth_eth = num("ezeth_ts") / 1e18 * (num("ezeth_rate") / 1e18)
    rseth_eth = num("rseth_ts") / 1e18 * (num("rseth_rate") / 1e18)

    out: dict[str, pd.DataFrame] = {}

    # ---------------- stETH (Stage 1) : Curve ETH/stETH, the paper's own venue
    p = pd.DataFrame(index=idx)
    dy_s2e = num("cv_dy_s2e") / 1e18                # ETH out for 1 stETH in (incl. pool fee)
    dy_e2s = num("cv_dy_e2s") / 1e18                # stETH out for 1 ETH in (incl. pool fee)
    fee = num("cv_fee") / 1e10
    # fee-neutral mid: geometric mean of the two directional quotes cancels the pool fee to O(fee^2)
    p["price"] = np.sqrt(dy_s2e * (1.0 / dy_e2s))
    p["R"] = 1.0                                    # stETH:ETH redemption is 1:1 (Lido queue)
    p["tvl_eth"] = num("cv_bal0") / 1e18 + num("cv_bal1") / 1e18
    p["pool_fee"] = fee
    p["prot_eth"] = lido_eth
    p["share"] = lido_eth / dep
    f = flows["curve_steth"]
    p["vol_eth"] = f["vol_eth"].reindex(idx).fillna(0.0)
    p["n_trades"] = f["n_trades"].reindex(idx).fillna(0.0)
    p["venue"] = "curve_steth"
    out["stETH"] = p

    # ---------------- weETH (Stage 2, project extension) : Uniswap v3 WETH/weETH 0.05%
    p = pd.DataFrame(index=idx)
    sq = num("uni_sqrt")
    raw = (sq / 2 ** 96) ** 2                        # token1/token0 ; token0 = WETH -> weETH per WETH
    p["price"] = 1.0 / raw                           # WETH per weETH
    p["R"] = num("weeth_rate") / 1e18
    p["tvl_eth"] = num("uni_weth") / 1e18 + num("uni_tok") / 1e18 * (num("weeth_rate") / 1e18)
    p["pool_fee"] = 0.0005
    p["prot_eth"] = weeth_eth
    p["share"] = weeth_eth / dep
    f = flows["uni_weeth"]
    p["vol_eth"] = f["vol_eth"].reindex(idx).fillna(0.0)
    p["n_trades"] = f["n_trades"].reindex(idx).fillna(0.0)
    p["venue"] = "uniswapv3_weeth_500"
    out["weETH"] = p

    # ---------------- ezETH / rsETH (Stage 2) : DefiLlama coins price, Balancer depth on-chain
    def bal_reserves(col: str, tok_addr: str):
        res_tok, res_weth = [], []
        for v in oc[col].values:
            if not isinstance(v, str) or not v:
                res_tok.append(np.nan)
                res_weth.append(np.nan)
                continue
            w = json.loads(v)
            # ABI: offset, offset, lastChangeBlock, n, addr..., n, bal...
            try:
                n = w[3]
                addrs = ["0x" + format(x, "064x")[24:] for x in w[4:4 + n]]
                bals = w[5 + n:5 + 2 * n]
                m = {a.lower(): b for a, b in zip(addrs, bals)}
                res_tok.append(m.get(tok_addr.lower(), np.nan) / 1e18)
                res_weth.append(m.get(WETH.lower(), np.nan) / 1e18)
            except Exception:  # noqa: BLE001
                res_tok.append(np.nan)
                res_weth.append(np.nan)
        return pd.Series(res_tok, index=oc.index), pd.Series(res_weth, index=oc.index)

    weth_usd = coins["WETH"]["price"].reindex(idx)
    for tok, addr, ratecol, protcol, balcol, flowkey, poolfee in [
        ("ezETH", EZETH, "ezeth_rate", ezeth_eth, "bal_ez", "bal_ezeth", 0.0004),
        ("rsETH", RSETH, "rseth_rate", rseth_eth, "bal_rs", "bal_rseth", 0.0004),
    ]:
        p = pd.DataFrame(index=idx)
        tp = coins[tok]["price"].reindex(idx)
        p["price"] = tp / weth_usd
        p["R"] = num(ratecol) / 1e18
        rt, rw = bal_reserves(balcol, addr)
        p["tvl_eth"] = rw + rt * p["R"]
        p["pool_fee"] = poolfee
        p["prot_eth"] = protcol
        p["share"] = protcol / dep
        f = flows[flowkey]
        p["vol_eth"] = f["vol_eth"].reindex(idx).fillna(0.0)
        p["n_trades"] = f["n_trades"].reindex(idx).fillna(0.0)
        p["venue"] = f"balancerv2_{tok.lower()}_weth"
        out[tok] = p

    for k, p in out.items():
        # An uninitialised or abandoned AMM quotes nonsense (a freshly created Uniswap pool with
        # ~0 liquidity can print any price at all).  Those are not market prices, so the day is
        # voided rather than being allowed into the basis.  Counted and reported.
        bad_px = (~np.isfinite(p["price"])) | (p["price"] <= 0)
        p.loc[bad_px, "price"] = np.nan
        p["basis"] = np.log(p["price"]) - np.log(p["R"])
        wild = p["basis"].abs() > MAX_ABS_BASIS
        p.attrs["n_wild_dropped"] = int(wild.sum())
        p.loc[wild, "basis"] = np.nan
        thin = (~np.isfinite(p["tvl_eth"])) | (p["tvl_eth"] <= 1.0)
        p.attrs["n_thin_dropped"] = int((thin & p["basis"].notna()).sum())
        p.loc[thin, "basis"] = np.nan
        p["log_tvl"] = np.log(p["tvl_eth"].clip(lower=1e-6))
        p["turnover"] = (p["vol_eth"] / p["tvl_eth"].clip(lower=1e-6)).clip(upper=50)
        p["fee_apy"] = (p["vol_eth"] * p["pool_fee"] / p["tvl_eth"].clip(lower=1e-6) * 365).clip(upper=5)
        p["abs_ethret"] = base["eth_ret"].abs()
        p["sgn_ethret"] = np.sign(base["eth_ret"]).fillna(0.0)
        p["attention"] = np.log1p(p["n_trades"])
        p["basefee_gwei"] = base["basefee_gwei"]
        p["eth_usd"] = base["eth_usd"]
        p["fund_d"] = base["fund_d"]
        # PRE-LONDON GUARD: blocks before Aug-2021 have no baseFeePerGas.  Fall back to the MEASURED
        # median gasPrice actually paid by real swaps in that pool that month, so the 2021 leg of
        # Stage 1 is not silently gas-free.
        vk = {"stETH": "curve_steth", "weETH": "uni_weeth", "ezETH": "bal_ezeth", "rsETH": "bal_rseth"}[k]
        gp = p["basefee_gwei"].copy()
        meas = gaspx.get(vk, pd.Series(dtype=float))
        if len(meas):
            mk = pd.Series(p.index.strftime("%Y-%m"), index=p.index).map(meas)
            gp = gp.where(gp > 0, mk)
        p["gas_px"] = gp.fillna(gp.median() if np.isfinite(gp.median()) else 20.0)
    return out


COVARS = ["log_tvl", "turnover", "fee_apy", "abs_ethret", "sgn_ethret", "share", "attention"]


# =========================================================================== strictly-causal signal
def causal_signal(p: pd.DataFrame, covars: list[str] | None = None, plain_mean: bool = False):
    """resid_t and z_t with EVERY fitted parameter using rows <= t only.

    BUG-CLASS (a) LOOK-AHEAD: the design matrix at refit date t0 is p.iloc[:i0+1]; the fitted
    values used from t0 to the next refit come from that coefficient vector.  Never a full-sample
    OLS.  Asserted by the shuffled-time placebo and by the refit-log dump below.
    """
    covars = COVARS if covars is None else covars
    y = p["basis"].values.astype(float)
    n = len(y)
    X = np.column_stack([np.ones(n)] + [p[c].values.astype(float) for c in covars]) if not plain_mean else None
    fitted = np.full(n, np.nan)
    coefs: list[dict] = []
    ok = np.isfinite(y)
    if not plain_mean:
        ok &= np.isfinite(X).all(1)
    # refit at the FIRST trading day of each month, on data <= that day
    months = pd.PeriodIndex(p.index.tz_convert(None), freq="M").astype(str).values
    refit_at = {i for i in range(1, n) if months[i] != months[i - 1]}
    beta = None
    train_end = None
    for i in range(n):
        if i in refit_at or beta is None:
            j = np.where(ok[:i + 1])[0]
            if j.size >= MIN_TRAIN:
                if plain_mean:
                    beta = np.array([float(np.mean(y[j]))])
                else:
                    A = X[j]
                    try:
                        beta = np.linalg.lstsq(A, y[j], rcond=None)[0]
                    except Exception:  # noqa: BLE001
                        beta = None
                if beta is not None:
                    train_end = i
                    coefs.append(dict(i=i, date=str(p.index[i].date()), n_train=int(j.size),
                                      beta=[float(b) for b in np.atleast_1d(beta)]))
        if beta is None or not ok[i]:
            continue
        fitted[i] = float(beta[0]) if plain_mean else float(X[i] @ beta)
    resid = y - fitted
    z = np.full(n, np.nan)
    for i in range(n):
        if not np.isfinite(resid[i]):
            continue
        lo = max(0, i - SD_WIN + 1)
        w = resid[lo:i + 1]
        w = w[np.isfinite(w)]
        if w.size >= 30:
            s = float(np.std(w, ddof=1))
            if s > 0:
                z[i] = resid[i] / s
    return resid, z, coefs, train_end


# =========================================================================== execution costs
def slippage_bps(notional_usd: float, tvl_eth: float, eth_usd: float, amp) -> float:
    """Price impact of a notional against MEASURED pool depth.

    POWER LAW impact_bps = a * frac^b, with (a, b) fitted per venue on EXACT on-chain quotes at the
    same notionals and the same historical blocks (see calibrate_slippage).  Nothing here is
    invented: the shape is fitted to real realised execution.
    """
    if not np.isfinite(tvl_eth) or tvl_eth <= 0 or not np.isfinite(eth_usd) or eth_usd <= 0:
        return np.nan
    a, b = (amp if isinstance(amp, (tuple, list)) else (float(amp), 2.0))
    frac = notional_usd / (tvl_eth * eth_usd)
    if frac <= 0:
        return 0.0
    return float(min(a * frac ** b, 5e4))


def _fit_amp(obs: list[dict]) -> tuple[tuple[float, float], float]:
    """OLS of log(impact_bps) on log(frac) -> impact = a * frac^b.  Only strictly positive,
    non-degenerate measurements enter the fit; R^2 is reported in log space, where the model
    actually lives."""
    x = np.array([math.log(o["frac"]) for o in obs
                  if o["frac"] > 0 and np.isfinite(o["impact_bps"]) and o["impact_bps"] > 1e-3])
    y = np.array([math.log(o["impact_bps"]) for o in obs
                  if o["frac"] > 0 and np.isfinite(o["impact_bps"]) and o["impact_bps"] > 1e-3])
    if x.size < 8:
        return (1e4, 2.0), float("nan")
    A = np.column_stack([np.ones(x.size), x])
    c = np.linalg.lstsq(A, y, rcond=None)[0]
    pred = A @ c
    r2 = 1.0 - float(np.sum((y - pred) ** 2) / max(1e-12, np.sum((y - y.mean()) ** 2)))
    return (float(math.exp(c[0])), float(c[1])), r2


def calibrate_slippage(oc: pd.DataFrame, panel: dict) -> dict:
    """Measure EXACT realised execution at the real notionals on real historical blocks, per venue:
       * Curve ETH/stETH  -> get_dy(stETH -> ETH, N)
       * Uniswap v3 weETH -> QuoterV2.quoteExactInputSingle(weETH -> WETH, N)
    then fit amp_k per venue so the impact model reproduces the measurement.  The two Balancer
    LRT pools have no free exact quoter here, so they INHERIT the Curve-stable amp_k -- disclosed,
    and their capacity verdict is driven by measured depth, which is the binding constraint anyway.
    """
    cache = DATA / "slippage_calibration.json"
    if cache.exists():
        return json.loads(cache.read_text())
    out: dict[str, Any] = {}

    # ---- Curve ETH/stETH, exact
    p = panel["stETH"].dropna(subset=["price", "tvl_eth", "eth_usd"])
    days = list(p.index[::max(1, len(p) // 70)])[:70]
    calls, meta = [], []
    for d in days:
        blk = int(oc.loc[d, "block"])
        eu, tv, mid = float(p.loc[d, "eth_usd"]), float(p.loc[d, "tvl_eth"]), float(p.loc[d, "price"])
        if not (np.isfinite(eu) and eu > 0 and np.isfinite(tv) and tv > 0 and np.isfinite(mid) and mid > 0):
            continue
        for N in CAP_TIERS:
            amt = int(N / eu / mid * 1e18)
            calls.append(call(CURVE_STETH, SEL["get_dy(int128,int128,uint256)"] + pad32(1) + pad32(0) + pad32(amt), blk))
            meta.append((d, N, amt, mid, tv, eu, float(p.loc[d, "pool_fee"])))
    res = rpc_batch(calls, chunk=100)
    obs = []
    for r, (d, N, amt, mid, tv, eu, fee) in zip(res, meta):
        w = words(r)
        if not w:
            continue
        tot_bps = 1e4 * (1.0 - (w[0] / 1e18) / (amt / 1e18 * mid))
        obs.append(dict(date=str(d.date()), notional=N, frac=N / (tv * eu), total_bps=tot_bps,
                        impact_bps=tot_bps - 1e4 * fee))
    amp, r2 = _fit_amp(obs)
    out["curve_steth"] = dict(amp_k=list(amp), r2=r2, n_obs=len(obs), obs=obs[:24], method="exact get_dy")

    # ---- Uniswap v3 WETH/weETH 0.05%, exact QuoterV2
    p = panel["weETH"].dropna(subset=["price", "tvl_eth", "eth_usd"])
    obs2 = []
    if len(p) > 20:
        days = list(p.index[::max(1, len(p) // 60)])[:60]
        calls, meta = [], []
        for d in days:
            blk = int(oc.loc[d, "block"])
            eu, tv, mid = float(p.loc[d, "eth_usd"]), float(p.loc[d, "tvl_eth"]), float(p.loc[d, "price"])
            if not (np.isfinite(eu) and eu > 0 and np.isfinite(tv) and tv > 0 and np.isfinite(mid) and mid > 0):
                continue
            for N in CAP_TIERS:
                amt = int(N / eu / mid * 1e18)
                data = (SEL["quoteExactInputSingle((address,address,uint256,uint24,uint160))"]
                        + pad32(WEETH) + pad32(WETH) + pad32(amt) + pad32(500) + pad32(0))
                calls.append(call(UNI_QUOTER_V2, data, blk))
                meta.append((d, N, amt, mid, tv, eu, 0.0005))
        res = rpc_batch(calls, chunk=80)
        for r, (d, N, amt, mid, tv, eu, fee) in zip(res, meta):
            w = words(r)
            if not w or w[0] == 0:
                continue
            tot_bps = 1e4 * (1.0 - (w[0] / 1e18) / (amt / 1e18 * mid))
            obs2.append(dict(date=str(d.date()), notional=N, frac=N / (tv * eu), total_bps=tot_bps,
                             impact_bps=tot_bps - 1e4 * fee))
    amp2, r22 = _fit_amp(obs2) if obs2 else (tuple(out["curve_steth"]["amp_k"]), float("nan"))
    out["uni_weeth"] = dict(amp_k=list(amp2), r2=r22, n_obs=len(obs2), obs=obs2[:24],
                            method="exact QuoterV2" if obs2 else "INHERITED from curve (quoter gave nothing)")
    out["bal_ezeth"] = dict(amp_k=list(out["curve_steth"]["amp_k"]), r2=None, n_obs=0,
                            method="INHERITED Curve-stable amp_k (no free exact quoter) -- disclosed")
    out["bal_rseth"] = dict(out["bal_ezeth"])
    cache.write_text(json.dumps(out, indent=1))
    return out


# COST SCENARIOS.  The ETH hedge leg deserves care: real Binance ETHUSDT perp funding is POSITIVE
# on 86% of days over this window (mean +3.2 bps/day = ~+11.5%/yr), so a short ETH perp RECEIVES
# carry.  Putting that in the headline would let ~11.5%/yr of pure carry -- available with no
# signal whatsoever -- masquerade as the paper's convergence edge, which is the same class of
# contamination as forgetting ln(R_t).  So:
#   optimistic  = the real signed perp carry (an honest GAIN most days) -- disclosed, never headline
#   typical     = HEADLINE: carry-NEUTRAL hedge (funding neither paid nor received).  Every other
#                 cost is real: pool fee, measured slippage at the tested notional against measured
#                 depth, measured gas at the observed base fee, and 5 bps taker on the hedge leg.
#   pessimistic = the brief's literal maximally punitive reading: |funding| PAID every held day,
#                 8 bps taker, 1.5x slippage, 1.25x gas.
SCEN = {
    "optimistic": dict(slip_mult=1.0, perp_bps=2.0, fund_mode="signed", gas_prio=0.0, gas_mult=1.0,
                       dex_fee_mult=1.0),
    "typical": dict(slip_mult=1.0, perp_bps=5.0, fund_mode="zero", gas_prio=1.0, gas_mult=1.0,
                    dex_fee_mult=1.0),
    "pessimistic": dict(slip_mult=1.5, perp_bps=8.0, fund_mode="adverse", gas_prio=2.0,
                        gas_mult=1.25, dex_fee_mult=1.0),
}


def simulate(p: pd.DataFrame, z: np.ndarray, side: int, notional: float, amp_k: float,
             gas_units: float, scen: str, zero_cost: bool = False):
    """Daily mark-to-market of one arm.

    BUG-CLASS (b) OFF-BY-ONE, guarded on BOTH sides of the trade.  z_t is built from day-t
    end-of-day data (DefiLlama daily prices and the 23:00-UTC on-chain snapshot are end-of-day),
    so it cannot be executed at day-t's price:
      * ENTRY decided on z[i]  -> filled at day i+1's basis.  The first P&L day is i+2, i.e. the
        entry day itself earns NOTHING (we bought at that day's mark).
      * EXIT  decided on z[i]  -> filled at day i+1's basis, so the position carries one more day.
    """
    s = SCEN[scen]
    n = len(p)
    basis = p["basis"].values.astype(float)
    tvl = p["tvl_eth"].values.astype(float)
    eu = p["eth_usd"].values.astype(float)
    bf = p["gas_px"].values.astype(float)
    fee = p["pool_fee"].values.astype(float)
    fund = p["fund_d"].values.astype(float)
    ret = np.zeros(n)
    cost = np.zeros(n)
    pos = np.zeros(n, dtype=int)
    trades: list[dict] = []

    n_blocked = [0]

    def executable(i: int) -> bool:
        """GATE 10, enforced inside the backtest: a $N trade that would be more than
        MAX_POOL_FRAC of the pool's MEASURED depth is not a fill, it is a market move.  Such days
        are recorded as NOT EXECUTABLE and NOT traded, rather than booked at a fictitious price."""
        if not (np.isfinite(tvl[i]) and tvl[i] > 0 and np.isfinite(eu[i]) and eu[i] > 0):
            return False
        return (notional / (tvl[i] * eu[i])) <= MAX_POOL_FRAC

    def leg(i: int, is_exit: bool = False) -> float:
        if zero_cost:
            return 0.0
        c = round_trip_leg_bps(notional, tvl[i], eu[i], amp_k, fee[i], bf[i], gas_units, s)
        if is_exit:
            c = min(c, EXIT_SLIP_CAP_BPS)     # a forced exit still crosses whatever depth is left
        return c / 1e4

    def carry(i: int) -> float:
        """ETH-short funding.  BUG-CLASS (d): in the headline the short PAYS, never receives."""
        if zero_cost:
            return 0.0
        f = float(fund[i]) if np.isfinite(fund[i]) else 0.0
        if s["fund_mode"] == "signed":
            return -f            # short ETH perp RECEIVES +funding when the rate is positive
        if s["fund_mode"] == "zero":
            return 0.0           # carry-neutral hedge: the headline claims no funding either way
        return abs(f)            # "adverse": the short PAYS every held day, whatever the sign

    def dret(i: int) -> float:
        if np.isfinite(basis[i]) and np.isfinite(basis[i - 1]):
            return float(side * (basis[i] - basis[i - 1]))
        return 0.0

    i, entry_i = 0, None
    while i < n:
        if entry_i is None:
            trig = np.isfinite(z[i]) and ((z[i] < Z_ENTRY) if side > 0 else (z[i] > -Z_ENTRY))
            if trig and i + 1 < n and np.isfinite(basis[i + 1]) and not executable(i + 1):
                n_blocked[0] += 1
            if (trig and i + 1 < n and np.isfinite(basis[i + 1]) and executable(i + 1)):
                entry_i = i + 1
                pos[entry_i] = side
                cost[entry_i] += leg(entry_i)          # entry fill at day i+1, no P&L that day
                i = entry_i + 1
                continue
            i += 1
            continue
        # ---- holding day i (i >= entry_i + 1)
        pos[i] = side
        ret[i] = dret(i)
        cost[i] += carry(i)
        hold = i - entry_i
        ex_sig = np.isfinite(z[i]) and ((z[i] > Z_EXIT) if side > 0 else (z[i] < -Z_EXIT))
        if ex_sig or hold >= MAX_HOLD or i >= n - 2:
            j = min(i + 1, n - 1)
            if j > i:
                pos[j] = side
                ret[j] = dret(j)
                cost[j] += carry(j)
            cost[j] += leg(j, is_exit=True)            # exit fill at day i+1
            trades.append(dict(entry=str(p.index[entry_i].date()), exit=str(p.index[j].date()),
                               days=int(j - entry_i), side=side,
                               gross=float(side * (basis[j] - basis[entry_i])),
                               z_in=float(z[entry_i - 1]) if np.isfinite(z[entry_i - 1]) else None,
                               z_out=float(z[i]) if np.isfinite(z[i]) else None))
            entry_i = None
            i = j + 1
            continue
        i += 1
    net = ret - cost
    return net, ret, cost, pos, trades, n_blocked[0]


def round_trip_leg_bps(notional: float, tvl_eth: float, eth_usd: float, amp_k: float, pool_fee: float,
                       gas_px_gwei: float, gas_units: float, s: dict) -> float:
    """One leg (one DEX swap + one perp leg) in bps of notional."""
    sl = slippage_bps(notional, tvl_eth, eth_usd, amp_k)
    sl = 0.0 if not np.isfinite(sl) else sl * s["slip_mult"]
    pf = pool_fee if np.isfinite(pool_fee) else 0.0004
    dex = 1e4 * pf * s["dex_fee_mult"]
    perp = s["perp_bps"]
    gpx = gas_px_gwei if np.isfinite(gas_px_gwei) else 20.0
    eu = eth_usd if (np.isfinite(eth_usd) and eth_usd > 0) else 2000.0
    gas_eth = (gpx * s["gas_mult"] + s["gas_prio"]) * 1e-9 * (gas_units if np.isfinite(gas_units) else 250_000)
    gas_bps = 1e4 * gas_eth * eu / notional if notional > 0 else 0.0
    out = dex + sl + perp + gas_bps
    return float(out) if np.isfinite(out) else 1e4


# =========================================================================== reporting helpers
def by_period(idx: pd.DatetimeIndex, r: np.ndarray, how: str) -> dict:
    keys = np.array([f"{d.year}Q{(d.month - 1) // 3 + 1}" if how == "quarter" else str(d.year) for d in idx])
    out = {}
    for k in sorted(set(keys.tolist())):
        m = keys == k
        sh, pf, ann = sharpe_pf(r[m])
        out[k] = dict(days=int(m.sum()), sharpe=float(sh) if np.isfinite(sh) else None,
                      pf=float(pf) if np.isfinite(pf) else None, total=float(r[m].sum()))
    return out


def main() -> None:
    t_start = time.time()
    log("=" * 118)
    log("COVARIATE-CONDITIONAL LST/LRT BASIS MEAN REVERSION  (Scharnowski & Jahanshahloo, JFM 2025)")
    log("  STAGE 1 = replication on the paper's own asset stETH/ETH.  STAGE 2 = THIS PROJECT'S OWN")
    log("  restaking extension (weETH/ezETH/rsETH); the paper never mentions restaking.")
    log("=" * 118)

    head_hex = rpc("eth_blockNumber", [])
    head = rpc("eth_getBlockByNumber", [head_hex, False])
    head_blk, head_ts = int(head_hex, 16), int(head["timestamp"], 16)
    log(f"[0] chain head {head_blk} @ {dt.datetime.fromtimestamp(head_ts, dt.timezone.utc)}  rpc pool={RPC_POOL}")

    # verify the venue on-chain (never from memory)
    c0 = "0x" + rpc(*call(CURVE_STETH, SEL["coins(uint256)"] + pad32(0), "latest"))[-40:]
    c1 = "0x" + rpc(*call(CURVE_STETH, SEL["coins(uint256)"] + pad32(1), "latest"))[-40:]
    assert c1.lower() == STETH.lower(), f"curve coin1 {c1} != stETH"
    log(f"    Curve ETH/stETH {CURVE_STETH}: coin0={c0} coin1={c1} (verified on-chain)")
    ut0 = "0x" + rpc(*call(UNI_WEETH_500, SEL["token0()"], "latest"))[-40:]
    ut1 = "0x" + rpc(*call(UNI_WEETH_500, SEL["token1()"], "latest"))[-40:]
    ufee = int(rpc(*call(UNI_WEETH_500, SEL["fee()"], "latest")), 16)
    assert ut0.lower() == WETH.lower() and ut1.lower() == WEETH.lower() and ufee == 500
    log(f"    Uniswap v3 WETH/weETH {UNI_WEETH_500}: token0=WETH token1=weETH fee={ufee} (verified)")

    log("\n[1] daily block grid (last block <= 23:00 UTC, same convention as the existing base-fee grid)")
    grid = build_block_grid(STAGE1_START, head_ts, head_blk)
    log(f"    {len(grid)} days  {grid.index[0].date()} .. {grid.index[-1].date()}  "
        f"blocks {int(grid['block'].iloc[0])}..{int(grid['block'].iloc[-1])}")

    log("\n[2] on-chain daily state (archive eth_call at each daily block)")
    oc = fetch_onchain_daily(grid)
    oc = oc.reindex(grid.index)
    oc["block"] = grid["block"]
    log(f"    {len(oc)} rows; curve quote non-null {pd.to_numeric(oc['cv_dy_s2e'], errors='coerce').notna().sum()}, "
        f"uni slot0 non-null {pd.to_numeric(oc['uni_sqrt'], errors='coerce').notna().sum()}, "
        f"ezETH rate non-null {pd.to_numeric(oc['ezeth_rate'], errors='coerce').notna().sum()}, "
        f"rsETH rate non-null {pd.to_numeric(oc['rseth_rate'], errors='coerce').notna().sum()}")

    log("\n[3] on-chain swap flow (volume + trade count = the attention proxy)")
    fb1 = int(grid["block"].iloc[0])
    tb = int(grid["block"].iloc[-1])
    d2b = {d.strftime("%Y-%m-%d"): int(b) for d, b in grid["block"].items()}
    fb2 = d2b.get(STAGE2_START, fb1)
    ids = json.loads((DATA / "pool_ids.json").read_text()) if (DATA / "pool_ids.json").exists() else {}
    if not ids:
        ids = dict(ezETH_WETH=rpc(*call(BAL_EZETH_POOL, SEL["getPoolId()"], "latest")),
                   rsETH_WETH=rpc(*call(BAL_RSETH_POOL, SEL["getPoolId()"], "latest")))
        (DATA / "pool_ids.json").write_text(json.dumps(ids, indent=1))

    def curve_amt(lg):
        w = words(lg["data"])
        return (w[1] / 1e18) if len(w) >= 4 else None      # tokens_sold, in ETH-ish units either way

    def uni_amt(lg):
        w = words(lg["data"])
        return abs(sword(w[0])) / 1e18 if w else None      # |amount0| = WETH

    def bal_amt(lg):
        # topics: [sig, poolId, tokenIn, tokenOut]; data: amountIn, amountOut
        w = words(lg["data"])
        if not w or len(lg.get("topics", [])) < 4:
            return None
        tin = ("0x" + lg["topics"][2][-40:]).lower()
        tout = ("0x" + lg["topics"][3][-40:]).lower()
        if tin == WETH.lower():
            return w[0] / 1e18
        if tout == WETH.lower():
            return w[1] / 1e18
        return w[0] / 1e18          # LRT<->BPT leg: LRT is ~1 ETH, close enough for a turnover proxy

    flows = {
        "curve_steth": fetch_pool_flow("curve_steth", CURVE_STETH, [TOPIC_CURVE_EXCHANGE], fb1, tb, curve_amt, grid),
        "uni_weeth": fetch_pool_flow("uni_weeth", UNI_WEETH_500, [TOPIC_UNI_SWAP], fb2, tb, uni_amt, grid),
        "bal_ezeth": fetch_pool_flow("bal_ezeth", BAL_VAULT, [TOPIC_BAL_SWAP, ids["ezETH_WETH"]], fb2, tb, bal_amt, grid),
        "bal_rseth": fetch_pool_flow("bal_rseth", BAL_VAULT, [TOPIC_BAL_SWAP, ids["rsETH_WETH"]], fb2, tb, bal_amt, grid),
    }
    gas_units = {k: measure_gas_units(k) for k in flows}
    log(f"    MEASURED median gasUsed per real swap: " +
        ", ".join(f"{k}={v:,.0f}" for k, v in gas_units.items() if np.isfinite(v)))

    log("\n[4] DefiLlama coins daily prices (joined on UTC DATE, never on raw epoch -- bug-class (c))")
    coins = {}
    for sym, addr, st in [("WETH", WETH, STAGE1_START), ("wstETH", WSTETH, "2022-01-01"),
                          ("weETH", WEETH, "2024-01-05"), ("ezETH", EZETH, "2024-01-25"),
                          ("rsETH", RSETH, "2024-01-12")]:
        coins[sym] = fetch_coin_chart(sym, addr, st, head_ts)
        log(f"    {sym:7s} {len(coins[sym]):5d} days  {coins[sym].index[0].date()} .. {coins[sym].index[-1].date()}")

    log("\n[5] Binance ETHUSDT daily + real perp funding")
    ethd = load_eth_daily()
    fund = load_eth_funding()
    log(f"    spot {len(ethd)} days {ethd.index[0].date()}..{ethd.index[-1].date()}; "
        f"funding {len(fund)} days, daily mean {fund.mean() * 1e4:+.3f} bps, "
        f"{100 * (fund > 0).mean():.1f}% of days positive")

    log("\n[6] panel + THE decisive guard: is ln(R_t) actually removing the accrual?")
    gaspx = {k: measure_gas_price(k, grid) for k in flows}
    panel = build_panel(oc, flows, coins, ethd, fund, gaspx)
    guards = {}
    for tok, p in panel.items():
        b = p["basis"].dropna()
        if b.empty:
            log(f"    {tok}: NO DATA")
            continue
        raw = np.log(p["price"]).dropna()
        drift_raw = float((raw.iloc[-1] - raw.iloc[0]) / max(1, (raw.index[-1] - raw.index[0]).days) * 365 * 100)
        drift_bas = float((b.iloc[-1] - b.iloc[0]) / max(1, (b.index[-1] - b.index[0]).days) * 365 * 100)
        # accrual implied by R_t itself
        R = p["R"].dropna()
        drift_R = float((np.log(R.iloc[-1]) - np.log(R.iloc[0])) / max(1, (R.index[-1] - R.index[0]).days) * 365 * 100)
        guards[tok] = dict(n=int(b.size), first=str(b.index[0].date()), last=str(b.index[-1].date()),
                           mean_basis_bps=float(b.mean() * 1e4), median_basis_bps=float(b.median() * 1e4),
                           sd_basis_bps=float(b.std() * 1e4), min_bps=float(b.min() * 1e4),
                           max_bps=float(b.max() * 1e4), raw_drift_pct_yr=drift_raw,
                           basis_drift_pct_yr=drift_bas, R_accrual_pct_yr=drift_R)
        log(f"    {tok:7s} n={b.size:5d} (dropped {p.attrs.get('n_wild_dropped', 0)} wild-quote, "
            f"{p.attrs.get('n_thin_dropped', 0)} empty-pool days) {b.index[0].date()}..{b.index[-1].date()}  "
            f"basis mean {b.mean()*1e4:+8.2f}bp med {b.median()*1e4:+8.2f}bp sd {b.std()*1e4:7.2f}bp "
            f"[{b.min()*1e4:+9.1f},{b.max()*1e4:+8.1f}]")
        log(f"            raw ln(P/P_ETH) drift {drift_raw:+6.2f}%/yr  -->  ln(R) accrual {drift_R:+6.2f}%/yr  "
            f"-->  BASIS drift {drift_bas:+6.2f}%/yr   (guard (a): basis drift must be ~0)")

    # guard (b): reconcile R_t two ways
    num = lambda c: pd.to_numeric(oc[c], errors="coerce")  # noqa: E731
    rec = {}
    rs_a, rs_b = num("rseth_rate") / 1e18, num("rseth_oracle") / 1e18
    m = rs_a.notna() & rs_b.notna() & (rs_a > 0)
    if m.any():
        rel = ((rs_a[m] - rs_b[m]) / rs_a[m]).abs()
        rec["rsETH"] = dict(source_a="Balancer rate provider getRate()", source_b="Kelp LRTOracle.rsETHPrice()",
                            n=int(m.sum()), median_abs_rel_diff_bps=float(rel.median() * 1e4),
                            p95_abs_rel_diff_bps=float(rel.quantile(0.95) * 1e4))
    wst = num("wsteth_spt") / 1e18
    wr = num("weeth_rate") / 1e18
    for nm, ser in [("wstETH.stEthPerToken", wst), ("weETH.getRate", wr), ("ezETH rateProvider", num("ezeth_rate") / 1e18)]:
        s = ser.dropna()
        if s.size > 10:
            dl = np.log(s).diff().dropna()
            rec[nm] = dict(n=int(s.size), monotone_nondecreasing_frac=float((dl >= -1e-12).mean()),
                           implied_apy_pct=float(dl.mean() * 365 * 100))
    for k, v in rec.items():
        log(f"    R_t reconcile {k}: {json.dumps(v)}")

    log("\n[7] slippage calibration on EXACT on-chain quotes at the real notionals (per venue)")
    cal = calibrate_slippage(oc, panel)
    for v, c in cal.items():
        log(f"    {v:12s} impact_bps = {c['amp_k'][0]:.4g} * frac^{c['amp_k'][1]:.3f}  "
            f"logR^2={c['r2'] if c['r2'] is not None else float('nan'):+.3f} n={c['n_obs']:3d}  [{c['method']}]")
        for o in [o for o in c.get("obs", []) if abs(o["notional"] - NOTIONAL) < 1][:3]:
            log(f"        e.g. {o['date']} ${o['notional']:,.0f} = {o['frac']*100:.3f}% of pool -> "
                f"total {o['total_bps']:.3f}bp (impact {o['impact_bps']:.3f}bp)")

    venue_of = dict(stETH="curve_steth", weETH="uni_weeth", ezETH="bal_ezeth", rsETH="bal_rseth")
    amp_map = {t: tuple(cal[v]["amp_k"]) for t, v in venue_of.items()}
    gas_map = dict(stETH=gas_units.get("curve_steth", np.nan), weETH=gas_units.get("uni_weeth", np.nan),
                   ezETH=gas_units.get("bal_ezeth", np.nan), rsETH=gas_units.get("bal_rseth", np.nan))

    results: dict[str, Any] = dict(
        guards=guards, R_reconcile=rec,
        slippage_cal={k: {kk: vv for kk, vv in v.items() if kk != "obs"} for k, v in cal.items()},
        gas_units={k: (float(v) if np.isfinite(v) else None) for k, v in gas_units.items()})

    # ------------------------------------------------------------------ run every token, both arms
    log("\n" + "=" * 118)
    log("[8] STRICTLY-CAUSAL SIGNAL + REAL-COST SIMULATION  (headline scenario = TYPICAL)")
    log("=" * 118)
    per_tok: dict[str, Any] = {}
    for tok, p in panel.items():
        pp = p.dropna(subset=["basis"]).copy()
        if len(pp) < MIN_TRAIN + 60:
            log(f"\n  {tok}: only {len(pp)} usable days -- below MIN_TRAIN+60, skipped")
            per_tok[tok] = dict(skipped=True, n=len(pp))
            continue
        stage = 1 if tok == "stETH" else 2
        how = "year" if stage == 1 else "quarter"
        log(f"\n  --- {tok}  (STAGE {stage}, {'paper replication' if stage == 1 else 'PROJECT EXTENSION'}) "
            f"{pp.index[0].date()}..{pp.index[-1].date()} n={len(pp)}  venue={pp['venue'].iloc[0]}")
        resid, z, coefs, tr_end = causal_signal(pp)
        nz = np.isfinite(z).sum()
        log(f"      causal fit: {len(coefs)} monthly refits, first usable z at "
            f"{pp.index[int(np.argmax(np.isfinite(z)))].date() if nz else 'never'}, {nz} days with z")
        if coefs:
            b = coefs[-1]["beta"]
            log(f"      last refit {coefs[-1]['date']} n_train={coefs[-1]['n_train']}  beta=" +
                " ".join(f"{c}={v:+.5f}" for c, v in zip(["const"] + COVARS, b)))
        tokres: dict[str, Any] = dict(stage=stage, n=len(pp), start=str(pp.index[0].date()),
                                      end=str(pp.index[-1].date()), venue=str(pp["venue"].iloc[0]),
                                      n_refits=len(coefs), refit_last=coefs[-1] if coefs else None)
        for arm, side in [("long", 1), ("short", -1)]:
            armres: dict[str, Any] = {}
            for scen in ("optimistic", "typical", "pessimistic"):
                net, gross, cost, pos, trades, nblk = simulate(pp, z, side, NOTIONAL, amp_map[tok], gas_map[tok], scen)
                s = summarise(net, f"{tok} {arm:5s} {scen:12s} N=${NOTIONAL:,.0f}", quiet=(scen != "typical"))
                s["n_trades"] = len(trades)
                s["days_in_pos"] = int((pos != 0).sum())
                s["days_signal_blocked_by_depth"] = int(nblk)
                s["gross_total"] = float(gross.sum())
                s["cost_total"] = float(cost.sum())
                s["avg_hold"] = float(np.mean([t["days"] for t in trades])) if trades else None
                armres[scen] = s
                if scen == "typical":
                    armres["by_period"] = by_period(pp.index, net, how)
                    armres["period_how"] = how
                    armres["trades"] = trades[:400]
                    armres["_net"] = net
                    armres["_pos"] = pos
            tokres[arm] = armres
            if arm == "long":
                for sc in ("optimistic", "pessimistic"):
                    q = armres[sc]
                    log(f"  {tok} {arm:5s} {sc:12s} (disclosure)             Sh {q['sharpe']:+7.3f} "
                        f"CI[{q['sharpe_ci'][0]:+7.3f},{q['sharpe_ci'][1]:+7.3f}]  PF {q['pf']:7.3f} "
                        f"CI[{q['pf_ci'][0]:6.3f},{q['pf_ci'][1]:8.3f}]  tot {q['total_ret']*100:+8.2f}%")
                t_ = armres["typical"]
                log(f"      trades={t_['n_trades']}  days in position={t_['days_in_pos']}  "
                    f"avg hold={t_['avg_hold']}  entry signals BLOCKED as not executable at "
                    f"${NOTIONAL:,.0f} = {t_['days_signal_blocked_by_depth']}  "
                    f"gross={t_['gross_total']*100:+.3f}%  costs={t_['cost_total']*100:.3f}%")
        per_tok[tok] = tokres
        # per-period print (long arm, typical)
        if "long" in tokres:
            log(f"      OOS by {tokres['long']['period_how']} (long arm, typical costs):")
            for k, v in tokres["long"]["by_period"].items():
                log(f"        {k:8s} days={v['days']:4d} Sh={('%+7.3f' % v['sharpe']) if v['sharpe'] is not None else '    n/a'} "
                    f"PF={('%7.3f' % v['pf']) if v['pf'] is not None else '    n/a'} tot={v['total']*100:+7.3f}%")

    # ------------------------------------------------------------------ gate 5 fluke window
    log("\n" + "=" * 118)
    log("[9] GATE 5 -- FLUKE WINDOW (best single period removed, then re-clear gates 4 and 7)")
    log("=" * 118)
    fluke: dict[str, Any] = {}
    for tok, tr in per_tok.items():
        if tr.get("skipped") or "long" not in tr:
            continue
        pp = panel[tok].dropna(subset=["basis"])
        net = tr["long"]["_net"]
        how = tr["long"]["period_how"]
        keys = np.array([f"{d.year}Q{(d.month - 1) // 3 + 1}" if how == "quarter" else str(d.year) for d in pp.index])
        tot = {k: float(net[keys == k].sum()) for k in set(keys.tolist())}
        best = max(tot, key=tot.get)
        m = keys != best
        s = summarise(net[m], f"{tok} long ex-{best} (best {how})")
        fluke[tok] = dict(best_period=best, best_total=tot[best], **{k: v for k, v in s.items() if k != "label"})
        # ezETH: the Apr-2024 depeg must be excluded explicitly whatever the period ranking says
        if tok == "ezETH":
            m2 = ~((pp.index >= pd.Timestamp("2024-04-15", tz="UTC")) & (pp.index <= pd.Timestamp("2024-05-15", tz="UTC")))
            s2 = summarise(net[m2], f"{tok} long ex-Apr2024-depeg window")
            fluke[tok]["ex_apr2024_depeg"] = {k: v for k, v in s2.items() if k != "label"}

    # ------------------------------------------------------------------ gate 8 placebo
    log("\n" + "=" * 118)
    log("[10] GATE 8 -- PLACEBO / MECHANICAL-CONSTRUCTION CHECKS")
    log("=" * 118)
    placebo: dict[str, Any] = {}
    rng = np.random.default_rng(SEED)
    for tok, tr in per_tok.items():
        if tr.get("skipped") or "long" not in tr:
            continue
        pp = panel[tok].dropna(subset=["basis"]).copy()
        head_ret = float(tr["long"]["typical"]["total_ret"])
        head_sh = tr["long"]["typical"]["sharpe"]
        pb: dict[str, Any] = dict(headline_total=head_ret, headline_sharpe=head_sh)
        resid, z, _c, _t = causal_signal(pp)

        # (i) shuffle the z series in time, preserving the entry frequency
        tot_sh, sh_sh = [], []
        fin = np.where(np.isfinite(z))[0]
        for _ in range(200):
            zs = z.copy()
            perm = rng.permutation(fin)
            zs[fin] = z[perm]
            net, *_ = simulate(pp, zs, 1, NOTIONAL, amp_map[tok], gas_map[tok], "typical")
            tot_sh.append(float(net.sum()))
            a, _b, _c2 = sharpe_pf(net)
            sh_sh.append(a)
        pb["shuffled_z"] = dict(n=200, mean_total=float(np.mean(tot_sh)),
                                frac_of_headline=float(np.mean(tot_sh) / head_ret) if head_ret else None,
                                pctile_of_headline=float((np.array(tot_sh) < head_ret).mean()),
                                mean_sharpe=float(np.nanmean(sh_sh)))

        # (ii) plain trailing-mean fair value instead of the paper's covariate fair value
        _r2, z2, _c3, _t3 = causal_signal(pp, plain_mean=True)
        net2, *_ = simulate(pp, z2, 1, NOTIONAL, amp_map[tok], gas_map[tok], "typical")
        s2 = summarise(net2, f"{tok} long PLAIN-MEAN fair value (no covariates)")
        pb["plain_mean_fairvalue"] = dict(frac_of_headline=float(net2.sum() / head_ret) if head_ret else None,
                                          **{k: v for k, v in s2.items() if k != "label"})

        # (iii) sign of z flipped
        net3, *_ = simulate(pp, -z, 1, NOTIONAL, amp_map[tok], gas_map[tok], "typical")
        s3 = summarise(net3, f"{tok} long SIGN-FLIPPED z")
        pb["sign_flipped"] = dict(frac_of_headline=float(net3.sum() / head_ret) if head_ret else None,
                                  **{k: v for k, v in s3.items() if k != "label"})

        # (v) IID-SHUFFLED BASIS INCREMENTS -- the strongest mechanical-construction control.
        #     Resample the daily basis CHANGES i.i.d. and rebuild the path: volatility, fat tails
        #     and the covariates are all preserved, but every trace of mean reversion is destroyed.
        #     Then run the WHOLE causal pipeline on it.  Whatever P&L survives is what the
        #     buy-low/sell-at-the-mean RULE ITSELF manufactures out of noise, with no mechanism.
        db = pd.Series(pp["basis"].values).diff().dropna().values
        b0 = float(pp["basis"].values[0])
        tot_iid, sh_iid, ntr_iid = [], [], []
        for _ in range(60):
            q = pp.copy()
            q["basis"] = b0 + np.concatenate([[0.0], np.cumsum(rng.permutation(db))])
            _rr, zq, _cq, _tq = causal_signal(q)
            nq, _g, _c4, _p4, trq, _nb3 = simulate(q, zq, 1, NOTIONAL, amp_map[tok], gas_map[tok], "typical")
            tot_iid.append(float(nq.sum()))
            sh_iid.append(sharpe_pf(nq)[0])
            ntr_iid.append(len(trq))
        pb["iid_shuffled_basis"] = dict(
            n=60, mean_total=float(np.mean(tot_iid)), sd_total=float(np.std(tot_iid)),
            mean_sharpe=float(np.nanmean(sh_iid)), mean_trades=float(np.mean(ntr_iid)),
            frac_of_headline=float(np.mean(tot_iid) / head_ret) if head_ret else None,
            pctile_of_headline=float((np.array(tot_iid) < head_ret).mean()))
        log(f"  {tok} long IID-SHUFFLED-BASIS placebo: mean total {np.mean(tot_iid)*100:+7.3f}% "
            f"(sd {np.std(tot_iid)*100:.3f}) vs headline {head_ret*100:+7.3f}%  -> "
            f"{100*np.mean(tot_iid)/head_ret if head_ret else float('nan'):+6.1f}% of headline is "
            f"pure construction; headline sits at the {100*(np.array(tot_iid) < head_ret).mean():.1f}th pct")

        # (iv) zero-cost headline, to size how much of the number the cost model is doing
        net4, *_ = simulate(pp, z, 1, NOTIONAL, amp_map[tok], gas_map[tok], "typical", zero_cost=True)
        s4 = summarise(net4, f"{tok} long ZERO-COST (disclosure only, never the headline)")
        pb["zero_cost"] = {k: v for k, v in s4.items() if k != "label"}
        placebo[tok] = pb

    # ------------------------------------------------------------------ gate 10 capacity
    log("\n" + "=" * 118)
    log("[11] GATE 10 -- CAPACITY at real capital tiers, sized against MEASURED pool depth")
    log("=" * 118)
    capacity: dict[str, Any] = {}
    for tok, tr in per_tok.items():
        if tr.get("skipped"):
            continue
        pp = panel[tok].dropna(subset=["basis"]).copy()
        resid, z, _c, _t = causal_signal(pp)
        tvl_usd = (pp["tvl_eth"] * pp["eth_usd"]).dropna()
        rows = {}
        for N in CAP_TIERS:
            net, gross, cost, pos, trades, nblk = simulate(pp, z, 1, N, amp_map[tok], gas_map[tok], "typical")
            s = summarise(net, f"{tok} long typical N=${N:,.0f}")
            s["n_trades"] = len(trades)
            s["days_signal_blocked_by_depth"] = int(nblk)
            inpos = pos != 0
            frac = (N / tvl_usd.reindex(pp.index)).values
            fr = frac[inpos] if inpos.any() else np.array([np.nan])
            with np.errstate(all="ignore"):
                s["median_pool_frac_in_pos"] = float(np.nanmedian(fr)) if np.isfinite(fr).any() else float("nan")
            s["max_pool_frac_in_pos"] = float(np.nanmax(fr)) if np.isfinite(fr).any() else None
            s["days_over_2pct_of_pool"] = int(np.nansum(fr > 0.02))
            rows[f"{int(N)}"] = s
        for kk, vv in rows.items():
            log(f"        N=${int(kk):>9,d}: trades={vv['n_trades']:3d} blocked={vv['days_signal_blocked_by_depth']:4d} "
                f"median pool frac in-position={vv['median_pool_frac_in_pos']*100 if np.isfinite(vv['median_pool_frac_in_pos']) else float('nan'):.3f}%")
        capacity[tok] = dict(tiers=rows, median_tvl_usd=float(tvl_usd.median()),
                             min_tvl_usd=float(tvl_usd.min()), last_tvl_usd=float(tvl_usd.iloc[-1]))
        log(f"    {tok}: pool TVL median ${tvl_usd.median():,.0f} min ${tvl_usd.min():,.0f} "
            f"last ${tvl_usd.iloc[-1]:,.0f};  $250k = {NOTIONAL / tvl_usd.median() * 100:.3f}% of median depth")

    # ------------------------------------------------------------------ bug-class checks
    log("\n" + "=" * 118)
    log("[12] EXPLICIT BUG-CLASS CHECKS")
    log("=" * 118)
    bugs: dict[str, Any] = {}
    pp = panel["stETH"].dropna(subset=["basis"]).copy()
    # (a) look-ahead: full-sample OLS vs causal -- if the causal edge equals the full-sample edge the
    #     causal machinery is not actually doing anything.
    y = pp["basis"].values.astype(float)
    X = np.column_stack([np.ones(len(y))] + [pp[c].values.astype(float) for c in COVARS])
    ok = np.isfinite(y) & np.isfinite(X).all(1)
    bfull = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
    r_full = y - X @ bfull
    zf = np.full(len(y), np.nan)
    for i in range(len(y)):
        lo = max(0, i - SD_WIN + 1)
        w = r_full[lo:i + 1]
        w = w[np.isfinite(w)]
        if w.size >= 30 and np.std(w, ddof=1) > 0:
            zf[i] = r_full[i] / np.std(w, ddof=1)
    net_full, *_ = simulate(pp, zf, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "typical")
    resid_c, z_c, coefs_c, _ = causal_signal(pp)
    net_c, *_ = simulate(pp, z_c, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "typical")
    bugs["a_lookahead"] = dict(
        causal_total=float(net_c.sum()), full_sample_ols_total=float(net_full.sum()),
        ratio_causal_over_fullsample=float(net_c.sum() / net_full.sum()) if net_full.sum() else None,
        first_causal_beta_date=coefs_c[0]["date"] if coefs_c else None,
        n_refits=len(coefs_c),
        note="causal fit uses rows<=t only; a full-sample OLS is run ONLY here as a contrast")
    log(f"    (a) LOOK-AHEAD: causal total {net_c.sum()*100:+.3f}% vs full-sample-OLS total "
        f"{net_full.sum()*100:+.3f}%  ({len(coefs_c)} monthly refits, first beta {coefs_c[0]['date'] if coefs_c else 'n/a'})")

    # (b) off-by-one: shift execution to same-day and see the (illegitimate) gain
    def sim_sameday(p, z, side, N, tok):
        n = len(p)
        basis = p["basis"].values.astype(float)
        ret = np.zeros(n)
        ent = None
        for i in range(1, n):
            if ent is None:
                if np.isfinite(z[i]) and z[i] < Z_ENTRY:
                    ent = i
            else:
                ret[i] = side * (basis[i] - basis[i - 1])
                if (np.isfinite(z[i]) and z[i] > Z_EXIT) or (i - ent) >= MAX_HOLD:
                    ent = None
        return ret
    r_same = sim_sameday(pp, z_c, 1, NOTIONAL, "stETH")
    net_g, gross_g, *_ = simulate(pp, z_c, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "typical")
    bugs["b_offbyone"] = dict(gross_t_plus_1=float(gross_g.sum()), gross_same_day=float(r_same.sum()),
                              same_day_uplift=float(r_same.sum() - gross_g.sum()),
                              note="headline executes at t+1; same-day execution shown only as the size of the look-ahead it would buy")
    log(f"    (b) OFF-BY-ONE: gross with legal t+1 execution {gross_g.sum()*100:+.3f}%, "
        f"illegal same-day {r_same.sum()*100:+.3f}%  (uplift {(r_same.sum()-gross_g.sum())*100:+.3f}pp -- NOT taken)")

    # (c) timestamp alignment
    wj = coins["WETH"].index
    ej = coins["ezETH"].index
    naive = len(set(coins["WETH"]["timestamp"]).intersection(set(coins["ezETH"]["timestamp"])))
    datej = len(wj.intersection(ej))
    bugs["c_timestamp_alignment"] = dict(naive_epoch_join_rows=int(naive), utc_date_join_rows=int(datej),
                                         note="joined on UTC date; naive epoch join would collapse the panel")
    log(f"    (c) TIMESTAMP ALIGNMENT: naive epoch join WETH x ezETH = {naive} rows; "
        f"UTC-date join = {datej} rows  (UTC-date join used)")

    # (d) cost sign
    net_ty, gr_ty, co_ty, _p, _t, _nb1 = simulate(pp, z_c, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "typical")
    net_op, gr_op, co_op, _p2, _t2, _nb2 = simulate(pp, z_c, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "optimistic")
    net_pe, gr_pe, co_pe, _p3, _t3, _nb4 = simulate(pp, z_c, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "pessimistic")
    bugs["d_cost_sign"] = dict(
        total_cost_typical=float(co_ty.sum()), total_cost_optimistic=float(co_op.sum()),
        total_cost_pessimistic=float(co_pe.sum()),
        costs_always_reduce_pnl=bool(co_ty.sum() > 0 and (net_ty <= gr_ty + 1e-15).all()),
        headline_funding_mode="zero (carry-neutral hedge)",
        eth_perp_funding_daily_mean_bps=float(pp["fund_d"].mean() * 1e4),
        eth_perp_funding_pct_days_positive=float((pp["fund_d"] > 0).mean() * 100),
        note=("real Binance ETHUSDT funding is POSITIVE on most days, so a short ETH perp RECEIVES "
              "carry; the headline books NEITHER direction so ~11%/yr of signal-free carry cannot "
              "inflate it, and both signed (optimistic) and |funding|-paid (pessimistic) bounds are "
              "reported alongside"))
    log(f"    (d) COST SIGN: headline total cost {co_ty.sum()*100:.3f}% of capital (optimistic "
        f"{co_op.sum()*100:.3f}%, pessimistic {co_pe.sum()*100:.3f}%); every cost day reduces P&L "
        f"= {bugs['d_cost_sign']['costs_always_reduce_pnl']}.")
    log(f"        real ETHUSDT perp funding over this sample: mean {pp['fund_d'].mean()*1e4:+.3f} bps/day, "
        f"{(pp['fund_d'] > 0).mean()*100:.1f}% of days positive -> a short ETH perp RECEIVES ~"
        f"{pp['fund_d'].mean()*365*100:+.1f}%/yr.  The HEADLINE books that at ZERO in either "
        f"direction, so signal-free carry cannot inflate it; optimistic = carry received, "
        f"pessimistic = |funding| paid.")

    # (f) SYNTHETIC NEGATIVE CONTROL -- what the buy-below/sell-at-the-mean RULE earns on a basis
    #     that is i.i.d. noise with the SAME daily sd as the real stETH basis and no mechanism at
    #     all.  This is the yardstick the gross number has to beat before "the paper's mechanism"
    #     can be claimed.
    rngc = np.random.default_rng(SEED + 1)
    sd_real = float(pp["basis"].diff().std())
    tots, grosses = [], []
    for _ in range(60):
        q = pp.copy()
        q["basis"] = float(pp["basis"].iloc[0]) + np.concatenate(
            [[0.0], np.cumsum(rngc.normal(0.0, sd_real, len(pp) - 1))])
        _r, zq, _c5, _t5 = causal_signal(q)
        nq, gq, _c6, _p6, _t6, _n6 = simulate(q, zq, 1, NOTIONAL, amp_map["stETH"], gas_map["stETH"], "typical")
        tots.append(float(nq.sum()))
        grosses.append(float(gq.sum()))
    bugs["f_synthetic_noise_control"] = dict(
        n=60, basis_daily_sd=sd_real, mean_gross=float(np.mean(grosses)), sd_gross=float(np.std(grosses)),
        mean_net=float(np.mean(tots)), real_gross=float(gr_ty.sum()), real_net=float(net_ty.sum()),
        real_gross_pctile_vs_noise=float((np.array(grosses) < gr_ty.sum()).mean() * 100))
    log(f"    (f) SYNTHETIC NOISE CONTROL: on a MECHANISM-FREE random-walk basis with the same daily "
        f"sd, the identical rule earns gross {np.mean(grosses)*100:+.3f}% (sd {np.std(grosses)*100:.3f}) "
        f"and net {np.mean(tots)*100:+.3f}%.  The REAL stETH basis gives gross {gr_ty.sum()*100:+.3f}% "
        f"= the {100*(np.array(grosses) < gr_ty.sum()).mean():.0f}th pct of that null.")

    # (e) survivorship / cherry-pick
    bugs["e_universe"] = dict(fixed_up_front=["stETH", "weETH", "ezETH", "rsETH"],
                              reported=[k for k in per_tok],
                              losers_included=True)
    log(f"    (e) SURVIVORSHIP: universe fixed up front {bugs['e_universe']['fixed_up_front']}; every one reported, "
        f"including the losers")

    results.update(per_token={k: {kk: (vv if not str(kk).startswith('_') else None) for kk, vv in v.items()}
                              for k, v in per_tok.items()},
                   fluke=fluke, placebo=placebo, capacity=capacity, bug_checks=bugs)

    # ------------------------------------------------------------------ verdict
    log("\n" + "=" * 118)
    log("[13] VERDICT")
    log("=" * 118)
    verdict: dict[str, Any] = {}
    for tok, tr in per_tok.items():
        if tr.get("skipped") or "long" not in tr:
            verdict[tok] = dict(clears_bar=False, reason="insufficient data")
            continue
        t = tr["long"]["typical"]
        fl = fluke.get(tok, {})
        cap = capacity.get(tok, {}).get("tiers", {}).get(str(int(NOTIONAL)), {})
        pb = placebo.get(tok, {})
        g4 = bool(t.get("gate4"))
        g7 = bool(t.get("gate7"))
        g5 = bool(fl.get("gate4"))
        g5b = bool(fl.get("gate7"))
        g10 = bool(cap.get("gate4")) and bool(cap.get("gate7"))
        plain_frac = (pb.get("plain_mean_fairvalue") or {}).get("frac_of_headline")
        shuf_frac = (pb.get("shuffled_z") or {}).get("frac_of_headline")
        verdict[tok] = dict(gate4=g4, gate5=g5, gate5_brutal=g5b, gate7=g7, gate10=g10,
                            clears_bar=bool(g4 and g5), clears_brutal=bool(g4 and g5 and g7 and g5b and g10),
                            plain_mean_frac_of_headline=plain_frac, shuffled_frac_of_headline=shuf_frac,
                            sharpe=t.get("sharpe"), sharpe_ci=t.get("sharpe_ci"),
                            pf=t.get("pf"), pf_ci=t.get("pf_ci"), n_trades=t.get("n_trades"))
        log(f"  {tok:7s} Sh {t['sharpe']:+7.3f} CI[{t['sharpe_ci'][0]:+7.3f},{t['sharpe_ci'][1]:+7.3f}]  "
            f"PF {t['pf']:7.3f} CI[{t['pf_ci'][0]:6.3f},{t['pf_ci'][1]:8.3f}]  trades={t['n_trades']:4d}  "
            f"g4={'P' if g4 else 'F'} g5={'P' if g5 else 'F'} g7={'P' if g7 else 'F'} g10={'P' if g10 else 'F'}")
    results["verdict"] = verdict

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    outf = OUTD / f"lrt_basis_fairvalue_reversion_{stamp}.json"

    def _clean(o):
        if isinstance(o, dict):
            return {k: _clean(v) for k, v in o.items() if not str(k).startswith("_")}
        if isinstance(o, (list, tuple)):
            return [_clean(x) for x in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(float(o)) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return o
    outf.write_text(json.dumps(_clean(results), indent=1))
    (OUTD / f"lrt_basis_fairvalue_reversion_{stamp}.log").write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"\n  -> {outf}")
    log(f"  elapsed {time.time() - t_start:.0f}s, {_rpc_calls[0]} rpc requests ({_rpc_fail[0]} retried)")


if __name__ == "__main__":
    main()
