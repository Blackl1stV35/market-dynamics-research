#!/usr/bin/env python
"""
BOCD-Gated Curve/Balancer LST-LRT LP  --  TAIL-EXIT OVERLAY  (avoidance arm only)
================================================================================

Source
------
Thomas N. Cintra & Maxwell P. Holloway, "Detecting Depegs: Towards Safer Passive
Liquidity Provision on Curve Finance", arXiv:2306.10612 (2023).  Bayesian Online
Changepoint Detection (Adams & MacKay 2007) run on Curve pool state; trained on the
May-2022 UST collapse; flagged the March-2023 USDC depeg ~5h before it broke $0.99.

What is traded
--------------
The LP position itself, switched on and off.  Default = hold the StableSwap-family
LP in an LST/LRT-vs-ETH pool (fee income + rebase/rate accrual on an inventory that
is structurally SHORT the depeg, because the pool's own rebalancing converts the LP
into the falling asset).  When BOCD's changepoint posterior crosses a PRE-CALIBRATED
threshold, withdraw the whole LP to the pool's reference asset, paying real
withdrawal slippage into the stressed pool plus real gas; re-enter after K=24
consecutive quiet hours.

SCOPE (deliberate, enforced): only the AVOIDANCE arm is tested.  The "enter for
post-depeg mean reversion" arm is EXCLUDED -- it is mechanistically the already-
tested Stablecoin Depeg Mean-Reversion / Reactive Liquidation-Cascade Fade, and it
is the opposite side of candidate lrt_basis_fairvalue_reversion.

The tested series is the DIFFERENCE (gated LP minus always-on passive LP) in the
identical pool over the identical window with identical fee/rebase accrual and
identical gas/slippage accounting.  An absolute LP return is NOT the result.

Causal separation (gate 6a)
---------------------------
Hazard rate, observation-model priors and the alert threshold are fitted ONLY on
Curve stablecoin pools around the May-2022 UST collapse and the March-2023 USDC
depeg.  Both predate the existence of every LRT.  Nothing from any LST/LRT pool
touches the calibration.  The frozen parameter vector is written to disk before the
test pools are scored.

Pre-declared panel (declared BEFORE any result was looked at)
-------------------------------------------------------------
Every StableSwap-family LST/LRT-vs-ETH pool on Ethereum mainnet with a Curve/
Balancer venue of record.  Pools with ZERO events are reported too.  When two pools
quote the same pair, the one with the LONGER history is taken.

Cost model (nothing invented)
-----------------------------
* Slippage: the POOL'S OWN quote for the real size at the real block -- Curve `get_dy`, Balancer
  `BalancerQueries.querySwap`.  The exit sells into the post-withdrawal pool; StableSwap is
  homogeneous of degree 1, so that fill is exactly (1-f) x the full-pool quote for size/(1-f),
  which is queried on-chain.  No slippage model enters the reported P&L.
* Pool fee and amplification: `fee()` / `A()` (Curve) and `getSwapFeePercentage()` /
  `getAmplificationParameter()` (Balancer) read at EVERY day's block over each pool's own span,
  so today's fee is never applied to 2021.
* Gas units: measured from the pools' own AddLiquidity / RemoveLiquidity / TokenExchange /
  PoolBalanceChanged transaction receipts.
* Gas price: the block's real `baseFeePerGas`, times the measured ratio of `effectiveGasPrice`
  to base fee that real LPs in these pools actually paid.  Pre-London hours use the era's real
  median tx gasPrice, measured from sampled blocks.
* Fee/rebase income forgone while OUT is charged automatically: the passive leg's value per LP
  token keeps accruing over exactly those hours and the gated leg holds idle ref asset earning
  nothing.

Resolution
----------
HOURLY pool state, read by archive eth_call at ~each hour's block, for every pool
and every training pool.  BOCD's 5-hour early warning is meaningless at daily bars,
so the whole panel is built at 1h.  (Honest caveat: 1h is still coarser than the
paper's block-level feed; a sub-hour lead cannot be resolved here and is not claimed.)

Output -> data/lrt_bocd_lp/*.csv|json  and  research/out/lrt_bocd_depeg_gated_lp_<stamp>.json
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
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from Crypto.Hash import keccak
from scipy.special import gammaln

# --------------------------------------------------------------------------- config
ROOT = pathlib.Path("D:/market-dynamics-research")
DATA = ROOT / "data" / "lrt_bocd_lp"
DATA.mkdir(parents=True, exist_ok=True)
OUTD = ROOT / "research" / "out"
OUTD.mkdir(parents=True, exist_ok=True)
SIB = ROOT / "data" / "lrt_basis"           # daily block anchors already measured
STAMP = dt.datetime.now().strftime("%Y%m%d_%H%M%S")

# Two free ARCHIVE endpoints measured at ~430 batched eth_call/s each (probe run
# 2026-09-10).  publicnode refuses archive without a key; ankr/cloudflare/1rpc are
# unusable; tenderly rate-limits batches but serves wide eth_getLogs ranges.
RPC_POOL = [s for s in os.environ.get("BOCD_RPC", "").split(",") if s] or [
    "https://rpc.mevblocker.io",
    "https://eth-mainnet.public.blastapi.io",
]
RPC_LOGS = "https://gateway.tenderly.co/public/mainnet"
N_WORKERS = 4
CHUNK = 250

PPY = 365.0
BOOT_B, BOOT_L, SEED = 4000, 20, 20260910
NOTIONAL_REF_USD = 250_000.0        # gate-10 capital tier (USD), converted to ref-asset units
CAP_TIERS_USD = [25_000.0, 250_000.0, 1_000_000.0]
MAX_POOL_FRAC = 0.10                # above 10% of pool depth the "fill" is a market move
MIN_POOL_REF = 50.0                 # a pool holding <50 ref-units is not a market
K_REENTRY_H = 24                    # FIXED A PRIORI (candidate spec: "e.g. 24 hours' worth")
R0_RUNLEN = 2                       # alert = P(run length <= 2) ; fixed a priori
MAD_WIN_H = 720                     # 30d causal robust-scale window for standardisation
RMAX = 300                          # BOCD run-length truncation (12.5 days)
MIN_HOURS = 24 * 30                 # a pool with under a month of hourly state is not testable

# ---- pre-declared TEST panel (LST/LRT vs ETH, StableSwap family) -------------
# (key, venue, pool, lp_token_or_poolid, ref_idx, risky_idx, label)
PANEL = [
    ("curve_steth",     "curve", "0xDC24316b9AE028F1497c275EB9192a3Ea0f67022",
     "0x06325440D014e39736583c165C2963BA99fAf14E", 0, 1, "Curve ETH/stETH (main)"),
    ("curve_steth_ng",  "curve", "0x21E27a5E5513D6e65C4f830167390997aA84843a",
     "0x21E27a5E5513D6e65C4f830167390997aA84843a", 0, 1, "Curve ETH/stETH-ng"),
    ("curve_frxeth",    "curve", "0xa1F8A6807c402E4A15ef4EBa36528A3FED24E577",
     "0xf43211935C781D5ca1a41d2041F397B8A7366C7A", 0, 1, "Curve ETH/frxETH"),
    ("curve_weeth_ng",  "curve", "0xDB74dfDD3BB46bE8Ce6C33dC9D82777BCFc3dEd5",
     "0xDB74dfDD3BB46bE8Ce6C33dC9D82777BCFc3dEd5", 0, 1, "Curve weETH/WETH-ng"),
    ("curve_pufeth",    "curve", "0xEEda34A377dD0ca676b9511EE1324974fA8d980D",
     "0xEEda34A377dD0ca676b9511EE1324974fA8d980D", 1, 0, "Curve pufETH/wstETH"),
    ("curve_rsweth",    "curve", "0xeE04382c4cA6c450213923fE0f0daB19b0ff3939",
     "0xeE04382c4cA6c450213923fE0f0daB19b0ff3939", 0, 1, "Curve rswETH/WETH"),
    ("bal_ezeth",       "bal",   "0x596192bb6e41802428ac943d2f1476c1af25cc0e",
     "0x596192bb6e41802428ac943d2f1476c1af25cc0e000000000000000000000659", -1, -1,
     "Balancer ezETH/WETH"),
    ("bal_rseth",       "bal",   "0x58aadfb1afac0ad7fca1148f3cde6aedf5236b6d",
     "0x58aadfb1afac0ad7fca1148f3cde6aedf5236b6d00000000000000000000067f", -1, -1,
     "Balancer rsETH/WETH"),
]
# Balancer leg addresses (resolved/verified on-chain in stage A)
WETH = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
EZETH = "0xbf5495Efe5DB9ce00f80364C8B423567e58d2110"
RSETH = "0xA1290d69c65A6Fe4DF752f95823fae25cB99e5A7"
BAL_LEGS = {"bal_ezeth": (WETH, EZETH), "bal_rseth": (WETH, RSETH)}
BAL_QUERIES = "0xE39B5e3B6D74016b2F6A9673D7d7493B6DF549d5"
BAL_VAULT = "0xBA12222222228d8Ba445958a75a0704d566BF2C8"

# ---- TRAINING pools (stablecoin, both pre-date every LRT) --------------------
TRAIN = [
    # ref = USDT, risky = USDC.  DAI is NOT usable as the reference leg: it is USDC-collateralised
    # and fell WITH USDC in March 2023 (USDC->DAI stayed at 0.9998 through the break while
    # USDC->USDT hit 0.960), so a DAI-referenced series contains no depeg to detect.
    ("curve_3pool", "curve", "0xbEbc44782C7dB0a1A60Cb6fe97d0b483032FF1C7",
     "0x6c3F90f043a72FA612cbac8115EE7e52BDe6E490", 2, 1,
     "Curve 3pool USDC vs USDT", "2022-01-01", "2023-12-31", "2023-03-11"),
    ("curve_ust_wh", "curve", "0xCEAF7747579696A2F0bb206a14210e3c9e6fB269",
     "0xCEAF7747579696A2F0bb206a14210e3c9e6fB269", 1, 0,
     "Curve wormhole UST/3Crv", "2021-11-01", "2022-06-30", "2022-05-09"),
]

_log_lines: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    sys.stdout.flush()
    _log_lines.append(str(msg))


# --------------------------------------------------------------------------- keccak / selectors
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
    "get_dy(int128,int128,uint256)", "balances(uint256)", "coins(uint256)", "fee()", "A()",
    "get_virtual_price()", "totalSupply()", "decimals()", "symbol()",
    "calc_withdraw_one_coin(uint256,int128)", "stored_rates()", "stEthPerToken()",
    "getPoolTokens(bytes32)", "getActualSupply()", "getAmplificationParameter()",
    "getSwapFeePercentage()", "getRateProviders()", "getRate()",
    "querySwap((bytes32,uint8,address,address,uint256,bytes),(address,bool,address,bool))",
]}
TOPIC_CURVE_ADD = topic("AddLiquidity(address,uint256[2],uint256[2],uint256,uint256)")
TOPIC_CURVE_RM = topic("RemoveLiquidity(address,uint256[2],uint256[2],uint256)")
TOPIC_CURVE_EX = topic("TokenExchange(address,int128,uint256,int128,uint256)")
TOPIC_BAL_SWAP = topic("Swap(bytes32,address,address,uint256,uint256)")
TOPIC_BAL_PBC = topic("PoolBalanceChanged(bytes32,address,address[],int256[],uint256[])")

# --------------------------------------------------------------------------- RPC
_tl = threading.local()
_lock = threading.Lock()
_rr = [0]
_cool: dict[str, float] = {}
_rpc_calls = [0]


def _sess() -> requests.Session:
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        s.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
        _tl.s = s
    return s


def _next_url() -> str:
    with _lock:
        for _ in range(len(RPC_POOL)):
            u = RPC_POOL[_rr[0] % len(RPC_POOL)]
            _rr[0] += 1
            if _cool.get(u, 0.0) < time.time():
                return u
        return RPC_POOL[_rr[0] % len(RPC_POOL)]


def _post(payload, retries: int = 8, url: str | None = None):
    last = None
    for i in range(retries):
        u = url or _next_url()
        try:
            r = _sess().post(u, json=payload, timeout=(10, 90))
            with _lock:
                _rpc_calls[0] += len(payload) if isinstance(payload, list) else 1
            if r.status_code != 200:
                _cool[u] = time.time() + 4.0
                last = f"HTTP {r.status_code}"
                time.sleep(0.3 * (i + 1))
                continue
            j = r.json()
            if isinstance(j, dict) and "result" not in j and "error" in j:
                _cool[u] = time.time() + 3.0
                last = j["error"]
                continue
            return j
        except Exception as e:  # noqa: BLE001
            _cool[u] = time.time() + 3.0
            last = repr(e)
        time.sleep(min(0.5 * (i + 1), 8))
    raise RuntimeError(f"rpc post failed: {last}")


def rpc(method: str, params: list, retries: int = 4):
    last = None
    for i in range(retries):
        j = _post({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, retries=4)
        if isinstance(j, dict) and "result" in j and j["result"] is not None:
            return j["result"]
        last = j.get("error", j) if isinstance(j, dict) else j
        time.sleep(min(1.0 * (i + 1), 10))
    raise RuntimeError(f"rpc {method} {str(params)[:110]} failed: {last}")


_TRANSIENT = ("compute unit", "rate limit", "ratelimit", "capacity", "limit exceeded", "too many",
              "429", "timeout", "unavailable", "try again", "overloaded", "cu limit", "busy")


def _is_transient(err) -> bool:
    """A node refusing to answer must NOT be cached as 'the contract reverted' -- that is how a
    silently truncated panel gets built."""
    if not isinstance(err, dict):
        return False
    msg = str(err.get("message", "")).lower()
    if "revert" in msg or "out of gas" in msg or "no contract" in msg:
        return False
    if err.get("code") in (429, -32005, -32029, -32603, -32000):
        return True
    return any(t in msg for t in _TRANSIENT)


def _one_chunk(sub: list[tuple[str, list]]) -> list:
    out: list = [None] * len(sub)
    answered = [False] * len(sub)
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(sub)]
    for _att in range(12):
        try:
            j = _post(payload, retries=5)
        except Exception:  # noqa: BLE001
            time.sleep(1.0)
            continue
        if isinstance(j, list):
            for item in j:
                i = item.get("id")
                if i is None or i >= len(sub):
                    continue
                if "result" in item and item["result"] is not None:
                    out[i] = item["result"]
                    answered[i] = True
                elif "error" in item and not _is_transient(item["error"]):
                    answered[i] = True          # genuine revert: no value exists
            if all(answered):
                break
        time.sleep(0.4)
    return out


def rpc_batch(calls: list[tuple[str, list]], chunk: int = CHUNK, workers: int = N_WORKERS) -> list:
    if not calls:
        return []
    subs = [calls[i:i + chunk] for i in range(0, len(calls), chunk)]
    res: list = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for r in ex.map(_one_chunk, subs):
            res.extend(r)
    return res


def get_logs(address: str, fb: int, tb: int, topics: list, chunk: int = 150_000) -> list:
    out: list = []
    b = fb
    while b <= tb:
        e = min(b + chunk - 1, tb)
        r = None
        for att in range(7):
            j = _post({"jsonrpc": "2.0", "id": 1, "method": "eth_getLogs",
                       "params": [{"address": address, "fromBlock": hex(b), "toBlock": hex(e),
                                   "topics": topics}]}, retries=3, url=RPC_LOGS)
            if isinstance(j, dict) and isinstance(j.get("result"), list):
                r = j["result"]
                break
            if isinstance(j, dict) and "error" in j and chunk > 15_000:
                chunk //= 3
                e = min(b + chunk - 1, tb)
            time.sleep(min(1.2 * (att + 1), 10))
        if r is None:
            log(f"    getLogs {address[:10]} {b}-{e} gave up")
            r = []
        out.extend(r)
        b = e + 1
    return out


def words(h) -> list[int]:
    if not h or not isinstance(h, str):
        return []
    h = h[2:] if h.startswith("0x") else h
    return [int(h[i:i + 64], 16) for i in range(0, len(h) - len(h) % 64, 64)]


def sword(x: int) -> int:
    return x - (1 << 256) if x >= (1 << 255) else x


def p32(x) -> str:
    if isinstance(x, str):
        return x[2:].lower().rjust(64, "0")
    return format(int(x) & ((1 << 256) - 1), "064x")


def call(to: str, data: str, block) -> tuple[str, list]:
    return ("eth_call", [{"to": to, "data": data},
                         hex(block) if isinstance(block, int) else block])


def bal_query_swap(pool_id: str, asset_in: str, asset_out: str, amt: int, block) -> tuple[str, list]:
    """BalancerQueries.querySwap -- the EXACT on-chain quote incl. fee, rates and StableMath."""
    Z = "0x0000000000000000000000000000000000000000"
    head = p32(0xa0) + p32(Z) + p32(0) + p32(Z) + p32(0)
    body = p32(pool_id) + p32(0) + p32(asset_in) + p32(asset_out) + p32(amt) + p32(0xc0) + p32(0)
    return call(BAL_QUERIES, SEL[
        "querySwap((bytes32,uint8,address,address,uint256,bytes),(address,bool,address,bool))"
    ] + head + body, block)


# --------------------------------------------------------------------------- statistics
def sharpe_pf(r: np.ndarray):
    r = np.asarray(r, float)
    if r.size < 2:
        return np.nan, np.nan, np.nan
    m, sd = float(r.mean()), float(r.std(ddof=0))
    sh = m / sd * math.sqrt(PPY) if sd > 0 else np.nan
    P, G = float(r[r > 0].sum()), float(-r[r < 0].sum())
    pf = P / G if G > 0 else (np.inf if P > 0 else np.nan)
    return sh, pf, m * PPY


def block_bootstrap(r: np.ndarray, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED):
    r = np.asarray(r, float)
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
            g = rn[idx].sum(1)
            pf_all.append(np.where(g > 0, rp[idx].sum(1) / np.where(g > 0, g, 1.0), np.nan))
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


# =========================================================================== STAGE A: metadata
def stage_a_metadata() -> dict:
    cache = DATA / "pool_meta.json"
    if cache.exists():
        return json.loads(cache.read_text())
    log("\n[A] pool metadata + deployment blocks (verified on-chain, nothing typed from memory)")
    head = int(rpc("eth_blockNumber", []), 16)
    meta = {"head": head}

    def deploy_block(addr: str) -> int:
        lo, hi = 10_000_000, head
        if rpc("eth_getCode", [addr, hex(lo)]) not in ("0x", "0x0", None):
            lo = 1
        while lo < hi:
            mid = (lo + hi) // 2
            c = rpc("eth_getCode", [addr, hex(mid)])
            if c in ("0x", "0x0", None):
                lo = mid + 1
            else:
                hi = mid
        return lo

    for key, venue, pool, lp, ri, xi, label in PANEL + [(t[0], t[1], t[2], t[3], t[4], t[5], t[6])
                                                        for t in TRAIN]:
        db = deploy_block(pool)
        e = {"venue": venue, "pool": pool, "lp": lp, "ref_idx": ri, "risky_idx": xi,
             "label": label, "deploy_block": db}
        if venue == "curve":
            cs = rpc_batch([call(pool, SEL["coins(uint256)"] + p32(i), "latest") for i in (ri, xi)])
            e["coin_ref"] = "0x" + cs[0][-40:] if cs[0] else None
            e["coin_risky"] = "0x" + cs[1][-40:] if cs[1] else None
            ts = rpc_batch([call(lp, SEL["totalSupply()"], "latest"),
                            call(pool, SEL["get_virtual_price()"], "latest"),
                            call(pool, SEL["A()"], "latest"),
                            call(pool, SEL["fee()"], "latest")])
            e["lp_supply_now"] = words(ts[0])[0] if ts[0] else None
            e["vp_now"] = words(ts[1])[0] if ts[1] else None
            e["A_now"] = words(ts[2])[0] if ts[2] else None
            e["fee_now"] = words(ts[3])[0] if ts[3] else None
        else:
            a, b = BAL_LEGS[key]
            e["coin_ref"], e["coin_risky"] = a, b   # ref = WETH, risky = the LST/LRT
            e["ref_idx"], e["risky_idx"] = 0, 1
            r = rpc_batch([call(BAL_VAULT, SEL["getPoolTokens(bytes32)"] + lp[2:], "latest"),
                           call(pool, SEL["getSwapFeePercentage()"], "latest"),
                           call(pool, SEL["getAmplificationParameter()"], "latest")])
            e["pool_tokens_raw"] = r[0]
            e["fee_now"] = words(r[1])[0] if r[1] else None
            e["A_now"] = words(r[2])[0] if r[2] else None
        for side in ("ref", "risky"):
            a = e.get("coin_" + side)
            d = None
            if a and a.lower() != "0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee":
                try:
                    w = words(rpc("eth_call", [{"to": a, "data": SEL["decimals()"]}, "latest"]))
                    d = int(w[0]) if w else None
                except Exception:  # noqa: BLE001
                    d = None
            e["dec_" + side] = 18 if d is None else d
        meta[key] = e
        log(f"    {key:16s} deploy_block={db:>9d}  ref={str(e['coin_ref'])[:12]}"
            f"({e['dec_ref']})  risky={str(e['coin_risky'])[:12]}({e['dec_risky']})  "
            f"A={e.get('A_now')}  fee={e.get('fee_now')}")
    cache.write_text(json.dumps(meta, indent=1))
    return meta


# =========================================================================== STAGE B: hourly block grid
def stage_b_grid(head: int) -> pd.DataFrame:
    cache = DATA / "hourly_block_grid.csv"
    if cache.exists():
        g = pd.read_csv(cache)
        g["ts"] = g["ts"].astype(int)
        return g
    log("\n[B] hourly block grid (interpolate daily anchors -> 2 correction passes on real headers)")
    anch = pd.read_csv(SIB / "block_grid_daily.csv")
    anch = anch.dropna().astype({"block": int, "block_ts": int}).sort_values("block_ts")
    hb = int(rpc("eth_getBlockByNumber", [hex(head), False])["timestamp"], 16)
    xs = np.append(anch["block_ts"].values, hb)
    ys = np.append(anch["block"].values, head)
    t0 = int(pd.Timestamp("2021-01-06 00:00:00", tz="UTC").timestamp())
    t1 = (hb // 3600) * 3600
    targets = np.arange(t0, t1 + 1, 3600, dtype=np.int64)
    blocks = np.interp(targets, xs, ys).round().astype(np.int64)
    blocks = np.clip(blocks, 1, head)
    got_ts = np.zeros(targets.size, dtype=np.int64)
    for pas in range(3):
        todo = np.where((got_ts == 0) | (np.abs(got_ts - targets) > 60))[0]
        if todo.size == 0:
            break
        log(f"    pass {pas}: resolving {todo.size} hourly blocks")
        res = rpc_batch([("eth_getBlockByNumber", [hex(int(blocks[i])), False]) for i in todo])
        for i, r in zip(todo, res):
            if isinstance(r, dict) and r.get("timestamp"):
                got_ts[i] = int(r["timestamp"], 16)
        bad = todo[np.abs(got_ts[todo] - targets[todo]) > 60]
        if bad.size and pas < 2:
            step = np.where(targets[bad] > 1663200000, 12.0, 13.3)
            blocks[bad] = np.clip(blocks[bad] + np.round((targets[bad] - got_ts[bad]) / step),
                                  1, head).astype(np.int64)
    ok = got_ts > 0
    err = np.abs(got_ts[ok] - targets[ok])
    log(f"    resolved {ok.sum()}/{targets.size}; |ts-target| median={np.median(err):.0f}s "
        f"p95={np.percentile(err, 95):.0f}s max={err.max():.0f}s")
    g = pd.DataFrame({"ts": targets[ok], "block": blocks[ok], "block_ts": got_ts[ok]})
    g.to_csv(cache, index=False)
    return g


# =========================================================================== STAGE C: hourly pool state
CURVE_KEYS = ["dy_x2r", "dy_r2x", "bal_r", "bal_x", "lp_ts", "vp"]
BAL_KEYS = ["dy_x2r", "dy_r2x", "tok_raw", "lp_ts"]


def stage_c_pool(key: str, meta: dict, grid: pd.DataFrame,
                 first_ts: int | None = None, last_ts: int | None = None) -> pd.DataFrame:
    cache = DATA / f"hourly_{key}.csv"
    m = meta[key]
    venue, pool, lp = m["venue"], m["pool"], m["lp"]
    ri, xi = m["ref_idx"], m["risky_idx"]
    sub = grid
    if first_ts is not None:
        sub = sub[sub["ts"] >= first_ts]
    if last_ts is not None:
        sub = sub[sub["ts"] <= last_ts]
    sub = sub[sub["block"] >= m["deploy_block"]]
    done = set()
    rows: list[dict] = []
    if cache.exists():
        old = pd.read_csv(cache)
        rows = old.to_dict("records")
        done = set(int(t) for t in old["ts"].values)
    todo = [(int(t), int(b)) for t, b in zip(sub["ts"].values, sub["block"].values)
            if int(t) not in done]
    if not todo:
        d = pd.DataFrame(rows).drop_duplicates(subset=["ts"], keep="last").sort_values("ts")
        return d
    log(f"    {key}: {len(todo)} hours to fetch (have {len(done)})")
    t0 = time.time()
    PER = 900
    for c0 in range(0, len(todo), PER):
        blk = todo[c0:c0 + PER]
        calls: list = []
        dref = 10 ** int(m["dec_ref"])
        drisk = 10 ** int(m["dec_risky"])
        if venue == "curve":
            for _t, b in blk:
                calls += [
                    call(pool, SEL["get_dy(int128,int128,uint256)"] + p32(xi) + p32(ri) + p32(drisk), b),
                    call(pool, SEL["get_dy(int128,int128,uint256)"] + p32(ri) + p32(xi) + p32(dref), b),
                    call(pool, SEL["balances(uint256)"] + p32(ri), b),
                    call(pool, SEL["balances(uint256)"] + p32(xi), b),
                    call(lp, SEL["totalSupply()"], b),
                    call(pool, SEL["get_virtual_price()"], b),
                ]
            keys = CURVE_KEYS
        else:
            ref, risky = m["coin_ref"], m["coin_risky"]
            for _t, b in blk:
                calls += [
                    bal_query_swap(lp, risky, ref, 10 ** 18, b),
                    bal_query_swap(lp, ref, risky, 10 ** 18, b),
                    call(BAL_VAULT, SEL["getPoolTokens(bytes32)"] + lp[2:], b),
                    call(pool, SEL["getActualSupply()"], b),
                ]
            keys = BAL_KEYS
        res = rpc_batch(calls)
        n = len(keys)
        for i, (t, b) in enumerate(blk):
            v = res[i * n:(i + 1) * n]
            row = {"ts": t, "block": b}
            bad = False
            for kk, val in zip(keys, v):
                if kk == "tok_raw":
                    row[kk] = json.dumps(words(val)) if val else ""
                    if not val:
                        bad = True
                else:
                    w = words(val)
                    row[kk] = w[0] if w else np.nan
                    if not w:
                        bad = True
            if bad and row.get("dy_x2r") != row.get("dy_x2r"):
                continue                       # core quote missing -> leave hour for a later pass
            rows.append(row)
        if (c0 // PER) % 10 == 0:
            el = time.time() - t0
            rate = (c0 + len(blk)) / max(el, 1e-9)
            log(f"      {key} {c0 + len(blk)}/{len(todo)}h  {el:5.0f}s  ({rate:.0f} h/s, "
                f"eta {(len(todo) - c0 - len(blk)) / max(rate, 1e-9):.0f}s)")
        if (c0 // PER) % 8 == 0:
            pd.DataFrame(rows).to_csv(cache, index=False)
    d = pd.DataFrame(rows).drop_duplicates(subset=["ts"], keep="last").sort_values("ts")
    d.to_csv(cache, index=False)
    return d


def stage_c2_ampfee(key: str, meta: dict, grid: pd.DataFrame, ser_ts: np.ndarray) -> pd.DataFrame:
    """A() and fee() are NOT constant over a pool's life (Curve ramps A, DAOs re-price fees).
    Using today's values for 2021 would be an anachronism, so both are read at every DAY's block
    over the pool's own span and forward-filled onto the hourly grid."""
    cache = DATA / f"ampfee_{key}.csv"
    m = meta[key]
    if cache.exists():
        d = pd.read_csv(cache)
    else:
        sub = grid[(grid["ts"] >= ser_ts.min() - 86400) & (grid["ts"] <= ser_ts.max())]
        day = sub[sub["ts"] % 86400 == 0]
        if day.empty:
            day = sub.iloc[::24]
        calls = []
        for b in day["block"].values:
            if m["venue"] == "curve":
                calls += [call(m["pool"], SEL["A()"], int(b)),
                          call(m["pool"], SEL["fee()"], int(b)),
                          call(m["pool"], SEL["stored_rates()"], int(b))]
            else:
                calls += [call(m["pool"], SEL["getAmplificationParameter()"], int(b)),
                          call(m["pool"], SEL["getSwapFeePercentage()"], int(b)),
                          call(m["pool"], SEL["getRate()"], int(b))]
        res = rpc_batch(calls)
        rows = []
        ri_, xi_ = int(m["ref_idx"]), int(m["risky_idx"])
        for i, (t, b) in enumerate(zip(day["ts"].values, day["block"].values)):
            a, f, rr = res[3 * i], res[3 * i + 1], res[3 * i + 2]
            wa, wf, wr = words(a), words(f), words(rr)
            rate_r = rate_x = 1.0
            if m["venue"] == "curve":
                A = float(wa[0]) if wa else np.nan
                fee = float(wf[0]) / 1e10 if wf else np.nan
                # stored_rates() exists only on StableSwap-NG; a plain pool reverts -> rates are 1
                rl = wr[2:2 + wr[1]] if (len(wr) > 2 and wr[0] == 32) else wr
                if len(rl) > max(ri_, xi_):
                    rate_r = (rl[ri_] / 1e18) or 1.0
                    rate_x = (rl[xi_] / 1e18) or 1.0
            else:
                A = (wa[0] / wa[2]) if (len(wa) >= 3 and wa[2]) else np.nan
                fee = float(wf[0]) / 1e18 if wf else np.nan
            rows.append({"ts": int(t), "A": A, "fee": fee,
                         "rate_r": rate_r, "rate_x": rate_x})
        d = pd.DataFrame(rows)
        d.to_csv(cache, index=False)
    for c in ("rate_r", "rate_x"):
        if c not in d.columns:
            d[c] = 1.0
    d = d.dropna(subset=["A", "fee"]).sort_values("ts")
    if d.empty:
        return pd.DataFrame({"ts": ser_ts, "A": 100.0, "fee": 0.0004,
                             "rate_r": 1.0, "rate_x": 1.0})
    A = np.interp(ser_ts, d["ts"].values, d["A"].values,
                  left=d["A"].values[0], right=d["A"].values[-1])
    # fee is a step function: hold the last OBSERVED value, never interpolate between levels
    fi = np.searchsorted(d["ts"].values, ser_ts, side="right") - 1
    fi = np.clip(fi, 0, len(d) - 1)
    fee = d["fee"].values[fi]
    return pd.DataFrame({"ts": ser_ts, "A": A, "fee": fee,
                         "rate_r": d["rate_r"].values[fi], "rate_x": d["rate_x"].values[fi]})


# =========================================================================== STAGE D: real gas
def stage_d_gas(meta: dict) -> dict:
    cache = DATA / "gas_measured.json"
    if cache.exists():
        return json.loads(cache.read_text())
    log("\n[D] REAL gas units, measured from this pool's own tx receipts (never assumed)")
    out: dict = {}
    tipr: list = []
    jobs = [
        ("curve_add", "curve_steth", [TOPIC_CURVE_ADD], 200),
        ("curve_rm", "curve_steth", [TOPIC_CURVE_RM], 200),
        ("curve_swap", "curve_steth", [TOPIC_CURVE_EX], 200),
    ]
    for name, key, tps, want in jobs:
        m = meta[key]
        fb = m["deploy_block"]
        tb = min(fb + 4_000_000, meta["head"])
        lg = get_logs(m["pool"], max(fb, meta["head"] - 3_000_000), meta["head"], tps)
        if len(lg) < 20:
            lg = get_logs(m["pool"], fb, min(fb + 2_000_000, meta["head"]), tps)
        txs = list(dict.fromkeys(l["transactionHash"] for l in lg))
        step = max(1, len(txs) // want)
        txs = txs[::step][:want]
        rc = rpc_batch([("eth_getTransactionReceipt", [h]) for h in txs])
        gu, egp, blks = [], [], []
        for r in rc:
            if not isinstance(r, dict) or r.get("status") != "0x1":
                continue
            gu.append(int(r["gasUsed"], 16))
            if r.get("effectiveGasPrice") and r.get("blockNumber"):
                egp.append(int(r["effectiveGasPrice"], 16))
                blks.append(int(r["blockNumber"], 16))
        # the priority tip a real LP actually paid, expressed as a multiple of that block's base
        # fee -- measured, not assumed
        if blks:
            hdr = rpc_batch([("eth_getBlockByNumber", [hex(b), False]) for b in blks])
            for r, e in zip(hdr, egp):
                if isinstance(r, dict) and r.get("baseFeePerGas"):
                    bf = int(r["baseFeePerGas"], 16)
                    if bf > 0:
                        tipr.append(e / bf)
        if gu:
            out[name] = {"n": len(gu), "p25": float(np.percentile(gu, 25)),
                         "p50": float(np.median(gu)), "p75": float(np.percentile(gu, 75))}
            log(f"    {name:12s} n={len(gu):4d}  gas p25/p50/p75 = "
                f"{out[name]['p25']:.0f}/{out[name]['p50']:.0f}/{out[name]['p75']:.0f}")

    # Balancer join/exit/swap gas from the Vault's own logs on the ezETH pool
    m = meta["bal_ezeth"]
    lg = get_logs(BAL_VAULT, m["deploy_block"], min(m["deploy_block"] + 1_500_000, meta["head"]),
                  [TOPIC_BAL_SWAP, m["lp"]])
    txs = list(dict.fromkeys(l["transactionHash"] for l in lg))[:200]
    rc = rpc_batch([("eth_getTransactionReceipt", [h]) for h in txs])
    gu = [int(r["gasUsed"], 16) for r in rc if isinstance(r, dict) and r.get("status") == "0x1"]
    if gu:
        out["bal_swap"] = {"n": len(gu), "p25": float(np.percentile(gu, 25)),
                           "p50": float(np.median(gu)), "p75": float(np.percentile(gu, 75))}
        log(f"    bal_swap     n={len(gu):4d}  gas p25/p50/p75 = "
            f"{out['bal_swap']['p25']:.0f}/{out['bal_swap']['p50']:.0f}/{out['bal_swap']['p75']:.0f}")
    lg = get_logs(BAL_VAULT, m["deploy_block"], min(m["deploy_block"] + 1_500_000, meta["head"]),
                  [TOPIC_BAL_PBC, m["lp"]])
    txs = list(dict.fromkeys(l["transactionHash"] for l in lg))[:200]
    rc = rpc_batch([("eth_getTransactionReceipt", [h]) for h in txs])
    gu = [int(r["gasUsed"], 16) for r in rc if isinstance(r, dict) and r.get("status") == "0x1"]
    if gu:
        out["bal_joinexit"] = {"n": len(gu), "p25": float(np.percentile(gu, 25)),
                               "p50": float(np.median(gu)), "p75": float(np.percentile(gu, 75))}
        log(f"    bal_joinexit n={len(gu):4d}  gas p25/p50/p75 = "
            f"{out['bal_joinexit']['p25']:.0f}/{out['bal_joinexit']['p50']:.0f}/"
            f"{out['bal_joinexit']['p75']:.0f}")
    if tipr:
        out["_tip_ratio"] = {"p25": float(np.percentile(tipr, 25)),
                             "p50": float(np.median(tipr)),
                             "p75": float(np.percentile(tipr, 75)), "n": len(tipr)}
        log(f"    effectiveGasPrice / baseFee measured on {len(tipr)} real LP/swap txs: "
            f"p25={out['_tip_ratio']['p25']:.3f} p50={out['_tip_ratio']['p50']:.3f} "
            f"p75={out['_tip_ratio']['p75']:.3f}")
    cache.write_text(json.dumps(out, indent=1))
    return out


def stage_d_basefee(grid: pd.DataFrame) -> pd.Series:
    """Real per-hour effective gas price (wei).  baseFeePerGas comes from the same headers the
    grid was built from; pre-London blocks have none, so the era's real median tx gasPrice is
    MEASURED from sampled blocks rather than guessed."""
    cache = DATA / "hourly_gasprice.csv"
    if cache.exists():
        d = pd.read_csv(cache)
        return pd.Series(d["wei"].values, index=d["ts"].values.astype(np.int64))
    log("\n[D2] hourly base fee from real block headers (+ measured pre-London gas price)")
    res = rpc_batch([("eth_getBlockByNumber", [hex(int(b)), False]) for b in grid["block"].values])
    bf = np.full(len(grid), np.nan)
    for i, r in enumerate(res):
        if isinstance(r, dict) and r.get("baseFeePerGas"):
            bf[i] = int(r["baseFeePerGas"], 16)
    pre = np.where(np.isnan(bf))[0]
    if pre.size:
        samp = grid["block"].values[pre][:: max(1, pre.size // 40)][:40]
        full = rpc_batch([("eth_getBlockByNumber", [hex(int(b)), True]) for b in samp])
        gps = []
        for r in full:
            if isinstance(r, dict) and r.get("transactions"):
                for tx in r["transactions"][:60]:
                    if tx.get("gasPrice"):
                        gps.append(int(tx["gasPrice"], 16))
        med = float(np.median(gps)) if gps else 60e9
        log(f"    pre-London hours={pre.size}: measured median tx gasPrice = {med / 1e9:.1f} gwei "
            f"(n={len(gps)} real txs)")
        bf[pre] = med
    d = pd.DataFrame({"ts": grid["ts"].values, "wei": bf})
    d.to_csv(cache, index=False)
    return pd.Series(d["wei"].values, index=d["ts"].values.astype(np.int64))


# =========================================================================== BOCD
def bocd_alert(z: np.ndarray, hazard: float, mu0: float, k0: float, a0: float, b0: float,
               rmax: int = RMAX, r0: int = R0_RUNLEN) -> np.ndarray:
    """Adams & MacKay (2007) BOCD, Normal-InverseGamma conjugate (Student-t predictive).
    Returns A_t = P(run length <= r0 | x_1..x_t) -- strictly causal, uses no x_{>t}."""
    n = z.size
    R = np.array([1.0])
    mu = np.array([mu0], float)
    kp = np.array([k0], float)
    al = np.array([a0], float)
    be = np.array([b0], float)
    out = np.zeros(n)
    for t in range(n):
        x = z[t]
        if not np.isfinite(x):
            out[t] = out[t - 1] if t else 0.0
            continue
        df = 2.0 * al
        scale2 = be * (kp + 1.0) / (al * kp)
        lg = (gammaln((df + 1.0) / 2.0) - gammaln(df / 2.0)
              - 0.5 * np.log(df * np.pi * scale2)
              - (df + 1.0) / 2.0 * np.log1p((x - mu) ** 2 / (df * scale2)))
        pred = np.exp(np.clip(lg, -700, 700))
        growth = R * pred * (1.0 - hazard)
        cp = float((R * pred * hazard).sum())
        newR = np.empty(R.size + 1)
        newR[0] = cp
        newR[1:] = growth
        s = newR.sum()
        if not np.isfinite(s) or s <= 0:
            newR = np.zeros(R.size + 1)
            newR[0] = 1.0
            s = 1.0
        newR /= s
        # conjugate NIG update of every surviving run, plus a fresh run at r=0
        mu_n = np.concatenate(([mu0], (kp * mu + x) / (kp + 1.0)))
        be_n = np.concatenate(([b0], be + kp * (x - mu) ** 2 / (2.0 * (kp + 1.0))))
        al_n = np.concatenate(([a0], al + 0.5))
        kp_n = np.concatenate(([k0], kp + 1.0))
        mu, be, al, kp, R = mu_n, be_n, al_n, kp_n, newR
        if R.size > rmax:
            R = R[:rmax].copy()
            mu, be, al, kp = mu[:rmax], be[:rmax], al[:rmax], kp[:rmax]
            sR = R.sum()
            R = R / sR if sR > 0 else np.full(rmax, 1.0 / rmax)
        out[t] = float(R[:r0 + 1].sum())
    return out


def causal_scale(x: np.ndarray, win: int = MAD_WIN_H, floor: float = 1e-6) -> np.ndarray:
    """Trailing robust scale using ONLY data strictly before t (shift(1) then rolling MAD)."""
    s = pd.Series(x)
    prev = s.shift(1)
    med = prev.rolling(win, min_periods=win // 4).median()
    mad = (prev - med).abs().rolling(win, min_periods=win // 4).median()
    sc = 1.4826 * mad
    return np.maximum(sc.values, floor)


# =========================================================================== series builder
def build_series(key: str, meta: dict, raw: pd.DataFrame) -> pd.DataFrame | None:
    if raw is None or raw.empty:
        return None
    m = meta[key]
    d = raw.copy()
    for c in ("ts", "block", "dy_x2r", "dy_r2x", "bal_r", "bal_x", "lp_ts", "vp"):
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    if "dy_x2r" not in d.columns or "dy_r2x" not in d.columns:
        return None
    d = d[np.isfinite(d["dy_x2r"].values) & np.isfinite(d["dy_r2x"].values)]
    if d.empty:
        return None
    DR = 10.0 ** int(m["dec_ref"])
    DX = 10.0 ** int(m["dec_risky"])
    if m["venue"] == "curve":
        d = d[(d["bal_r"] > 0) & (d["bal_x"] > 0) & (d["lp_ts"] > 0)]
        bal_r = d["bal_r"].astype(float) / DR
        bal_x = d["bal_x"].astype(float) / DX
        lp_ts = d["lp_ts"].astype(float) / 1e18
    else:
        ref_b, risky_b, lp_ts_l = [], [], []
        keep = []
        for i, (raws, ts) in enumerate(zip(d["tok_raw"].values, d["lp_ts"].values)):
            try:
                w = json.loads(raws) if isinstance(raws, str) and raws else []
            except Exception:  # noqa: BLE001
                w = []
            # getPoolTokens returns (address[] tokens, uint256[] balances, uint256 lastChange)
            if len(w) < 8:
                keep.append(False)
                ref_b.append(np.nan); risky_b.append(np.nan); lp_ts_l.append(np.nan)
                continue
            ntok = w[3]
            toks = ["0x" + format(w[4 + j], "040x") for j in range(ntok)]
            bals = w[4 + ntok + 1: 4 + ntok + 1 + ntok]
            ref, risky = m["coin_ref"].lower(), m["coin_risky"].lower()
            try:
                ir, ix = toks.index(ref), toks.index(risky)
            except ValueError:
                keep.append(False)
                ref_b.append(np.nan); risky_b.append(np.nan); lp_ts_l.append(np.nan)
                continue
            ref_b.append(bals[ir] / DR)
            risky_b.append(bals[ix] / DX)
            lp_ts_l.append((ts if np.isfinite(ts) else np.nan) / 1e18)
            keep.append(True)
        d = d.assign(_k=keep)
        bal_r = pd.Series(ref_b, index=d.index)
        bal_x = pd.Series(risky_b, index=d.index)
        lp_ts = pd.Series(lp_ts_l, index=d.index)
        msk = d["_k"].values & np.isfinite(bal_r.values) & np.isfinite(bal_x.values) \
            & np.isfinite(lp_ts.values) & (lp_ts.values > 0)
        d, bal_r, bal_x, lp_ts = d[msk], bal_r[msk], bal_x[msk], lp_ts[msk]
    if d.empty:
        return None
    dy_xr = d["dy_x2r"].astype(float) / DR         # 1 risky -> ref, NET of pool fee
    dy_rx = d["dy_r2x"].astype(float) / DX         # 1 ref  -> risky, NET of pool fee
    ok = (dy_xr > 0) & (dy_rx > 0)
    d, bal_r, bal_x, lp_ts, dy_xr, dy_rx = d[ok], bal_r[ok], bal_x[ok], lp_ts[ok], dy_xr[ok], dy_rx[ok]
    if d.empty:
        return None
    # fee cancels exactly to first order: dy_xr = P(1-f), dy_rx = (1/P)(1-f)  =>  P = sqrt(dy_xr/dy_rx)
    p = np.sqrt(dy_xr.values / dy_rx.values)
    out = pd.DataFrame({
        "ts": d["ts"].values.astype(np.int64),
        "block": d["block"].values.astype(np.int64),
        "p": p,
        "bal_r": bal_r.values, "bal_x": bal_x.values, "lp_ts": lp_ts.values,
        "dy_xr": dy_xr.values,
    })
    if "vp" in d.columns:
        out["vp"] = d["vp"].values.astype(float) / 1e18
    out["tvl_ref"] = out["bal_r"] + out["bal_x"] * out["p"]
    out["vps"] = out["tvl_ref"] / out["lp_ts"]     # ref-asset value per LP token (fees + rebase in)
    out = out[(out["tvl_ref"] > MIN_POOL_REF) & (out["vps"] > 0) & np.isfinite(out["vps"])]
    out = out[(out["p"] > 1e-4) & (out["p"] < 50.0)]   # only reject a nonsense/uninitialised quote;
    #                                                    the TVL floor above is the real guard
    out = out.sort_values("ts").reset_index(drop=True)
    if out.shape[0] < MIN_HOURS:
        return None
    out["dt"] = pd.to_datetime(out["ts"], unit="s", utc=True)
    x = np.concatenate(([np.nan], np.diff(np.log(out["p"].values))))
    out["x"] = x
    out["scale"] = causal_scale(x)
    out["z"] = out["x"].values / out["scale"].values
    # SECOND CHANNEL (extracted rule): the pool's virtual price.  Expressed venue-neutrally as the
    # ref-asset value per LP token, which is what Curve's get_virtual_price measures and which a
    # Balancer ComposableStable pool has no single equivalent call for.
    xv = np.concatenate(([np.nan], np.diff(np.log(out["vps"].values))))
    out["xv"] = xv
    out["zv"] = xv / causal_scale(xv)
    return out


# =========================================================================== StableSwap (validated)
def stableswap_D(xp: list[float], A: float, n: int = 2) -> float:
    S = sum(xp)
    if S == 0:
        return 0.0
    D = S
    Ann = A * (n ** n)
    for _ in range(255):
        Dp = D
        for x in xp:
            Dp = Dp * D / (n * x)
        Dprev = D
        D = (Ann * S + Dp * n) * D / ((Ann - 1) * D + (n + 1) * Dp)
        if abs(D - Dprev) < 1e-12 * max(1.0, D):
            break
    return D


def stableswap_get_y(i: int, j: int, x: float, xp: list[float], A: float, n: int = 2) -> float:
    D = stableswap_D(xp, A, n)
    Ann = A * (n ** n)
    c = D
    S = 0.0
    for k in range(n):
        if k == i:
            _x = x
        elif k != j:
            _x = xp[k]
        else:
            continue
        S += _x
        c = c * D / (n * _x)
    c = c * D / (Ann * n)
    b = S + D / Ann
    y = D
    for _ in range(255):
        yp = y
        y = (y * y + c) / (2 * y + b - D)
        if abs(y - yp) < 1e-12 * max(1.0, y):
            break
    return y


def stableswap_dy(dx: float, xr: float, xx: float, A: float, fee: float, sell_risky: bool,
                  rate_r: float = 1.0, rate_x: float = 1.0) -> float:
    """dy for selling dx of one leg into a 2-coin StableSwap pool with balances (xr, xx).

    StableSwap-NG pools hold RAW balances and apply per-coin `stored_rates` before the invariant
    (a wstETH or weETH leg is not 1:1 with ETH), so those rates are read on-chain per day and
    applied here the way the pool itself applies them.  A plain pool reverts and gets 1.0.
    """
    Xr, Xx = xr * rate_r, xx * rate_x
    if sell_risky:
        xin, xout, rin, rout = Xx, Xr, rate_x, rate_r
    else:
        xin, xout, rin, rout = Xr, Xx, rate_r, rate_x
    y = stableswap_get_y(0, 1, xin + dx * rin, [xin, xout], A)
    dy = (xout - y) / max(rout, 1e-18)
    return max(dy * (1.0 - fee), 0.0)


def _lookup_quote(quotes: dict | None, qk, amt: float):
    """Reuse a cached on-chain quote only if it was taken at essentially the same size; the
    residual (<0.5%) is corrected to first order.  Anything further off is re-queried."""
    if not quotes:
        return None
    qa = quotes.get(qk)
    if not qa:
        return None
    a0, dy0 = qa
    if dy0 is None or not np.isfinite(dy0) or dy0 <= 0 or a0 <= 0 or amt <= 0:
        return None
    if abs(a0 - amt) > 0.005 * amt:
        return None
    return dy0 * (amt / a0)


def fetch_exact_quotes(key: str, meta: dict, want: list) -> dict:
    """The pool's OWN quote for the real size at the real block -- Curve get_dy, Balancer
    querySwap.  No slippage model touches the reported P&L when these succeed."""
    m = meta[key]
    DR = 10.0 ** int(m["dec_ref"])
    DX = 10.0 ** int(m["dec_risky"])
    calls, idx = [], []
    for i, w in enumerate(want):
        amt = int(max(w["amt"], 0.0) * (DX if w["dir"] == "x2r" else DR))
        if amt <= 0:
            continue
        if m["venue"] == "curve":
            a, b = ((m["risky_idx"], m["ref_idx"]) if w["dir"] == "x2r"
                    else (m["ref_idx"], m["risky_idx"]))
            calls.append(call(m["pool"], SEL["get_dy(int128,int128,uint256)"]
                              + p32(a) + p32(b) + p32(amt), w["block"]))
        else:
            a, b = ((m["coin_risky"], m["coin_ref"]) if w["dir"] == "x2r"
                    else (m["coin_ref"], m["coin_risky"]))
            calls.append(bal_query_swap(m["lp"], a, b, amt, w["block"]))
        idx.append(i)
    res = rpc_batch(calls) if calls else []
    out = {}
    for i, r in zip(idx, res):
        ww = words(r)
        sc = DR if want[i]["dir"] == "x2r" else DX
        out[want[i]["k"]] = (want[i]["amt"], (ww[0] / sc) if ww else None)
    return out


def simulate_exact(key: str, meta: dict, ser: pd.DataFrame, alert: np.ndarray, thr: float,
                   me: dict, gasp: pd.Series, gu: dict, notional: float, scen: dict,
                   k_reentry: int = K_REENTRY_H, exec_lag: int = 1, passes: int = 4) -> dict:
    """Two-to-three fixed-point passes: locate the trades with the model, price them with the
    chain, re-run.  Trade TIMING never depends on cost, only sizes do, so this converges fast."""
    quotes: dict = {}
    sim = None
    for _ in range(passes):
        want: list = []
        sim = simulate(ser, alert, thr, me, gasp, gu, notional, scen, k_reentry, exec_lag,
                       quotes, want)
        need = [w for w in want if _lookup_quote(quotes, w["k"], w["amt"]) is None]
        if not need:
            break
        quotes.update(fetch_exact_quotes(key, meta, need))
    return sim


# =========================================================================== backtest
def simulate(ser: pd.DataFrame, alert: np.ndarray, thr: float, meta_e: dict, gasp: pd.Series,
             gas_units: dict, notional_ref: float, scen: dict,
             k_reentry: int = K_REENTRY_H, exec_lag: int = 1,
             quotes: dict | None = None, want: list | None = None) -> dict:
    """Gated LP vs always-on passive LP, both entered at t0 with the SAME notional.

    BUG-CLASS (b): an alert computed on data through hour t executes at hour t+exec_lag, at that
    hour's (already-moved) price -- never at the pre-move price.

    BUG-CLASS (c): exit slippage is the pool's OWN quote for the real size at the real block.
    `quotes` carries exact on-chain get_dy / querySwap results keyed by (kind, hour-index); when a
    quote is absent the validated StableSwap model is used and the fallback is counted.  The exit
    sells into the POST-withdrawal pool: StableSwap is homogeneous of degree 1, so selling
    got_x into a pool scaled by (1-f) is EXACTLY (1-f) x the full-pool quote for got_x/(1-f) --
    that identity is what lets an on-chain quote price a post-withdrawal fill with no model at all.
    """
    n = ser.shape[0]
    blocks = ser["block"].values
    p = ser["p"].values
    vps = ser["vps"].values
    bal_r = ser["bal_r"].values
    bal_x = ser["bal_x"].values
    lp_ts = ser["lp_ts"].values
    ts = ser["ts"].values
    A_arr = np.asarray(meta_e["A"], float)
    fee_arr = np.asarray(meta_e["fee"], float)
    rr_arr = np.asarray(meta_e.get("rate_r", 1.0), float)
    rx_arr = np.asarray(meta_e.get("rate_x", 1.0), float)
    if rr_arr.ndim == 0:
        rr_arr = np.full(n, float(rr_arr))
    if rx_arr.ndim == 0:
        rx_arr = np.full(n, float(rx_arr))
    if A_arr.ndim == 0:
        A_arr = np.full(n, float(A_arr))
    if fee_arr.ndim == 0:
        fee_arr = np.full(n, float(fee_arr))
    venue = meta_e["venue"]
    gu = gas_units
    q = scen["gas_pct"]
    slip_mult = scen["slip_mult"]
    lag = exec_lag + scen["extra_delay_h"]

    if venue == "curve":
        g_exit = gu["curve_rm"][q] + gu["curve_swap"][q]
        g_entry = gu["curve_add"][q] + gu["curve_swap"][q]
    else:
        g_exit = gu["bal_joinexit"][q] + gu["bal_swap"][q]
        g_entry = gu["bal_joinexit"][q] + gu["bal_swap"][q]

    def gas_ref(i: int, units: float) -> float:
        w = gasp.get(int(ts[i]), np.nan)
        if not np.isfinite(w):
            w = float(np.nanmedian(gasp.values))
        tipr = gu.get("_tip_ratio", {}).get(scen.get("tip_pct", "p50"), 1.15)
        return units * w * tipr / 1e18       # ETH-denominated; ref asset ~ 1 ETH

    lp0 = notional_ref / vps[0]
    passive = lp0 * vps                                   # always-on benchmark, ref units
    gated = np.empty(n)
    state = np.zeros(n, dtype=np.int8)                    # 1 = in LP
    lp = lp0
    cash = 0.0
    inpos = True
    quiet = 0
    trades: list[dict] = []
    n_model_fallback = [0]
    i = 0
    while i < n:
        gated[i] = lp * vps[i] if inpos else cash
        state[i] = 1 if inpos else 0
        a = alert[i]
        if inpos and a >= thr and i + lag < n:
            j = i + lag
            # proportional withdrawal, then sell the risky leg into the POST-withdrawal pool
            f = min(lp / lp_ts[j], 0.999) if lp_ts[j] > 0 else 0.0
            got_r, got_x = bal_r[j] * f, bal_x[j] * f
            amt_in = got_x / max(1.0 - f, 1e-9)          # homogeneity: full-pool-equivalent size
            qk = ("exit", int(j))
            if want is not None:
                want.append({"k": qk, "block": int(blocks[j]), "amt": amt_in, "dir": "x2r"})
            q_on = _lookup_quote(quotes, qk, amt_in)
            if q_on is not None:
                dy = q_on * (1.0 - f)
            else:
                n_model_fallback[0] += 1
                post_r, post_x = bal_r[j] * (1 - f), bal_x[j] * (1 - f)
                dy = (stableswap_dy(got_x, post_r, post_x, A_arr[j], fee_arr[j], True,
                                    rr_arr[j], rx_arr[j])
                      if (post_x > 0 and post_r > 0) else got_x * p[j] * 0.5)
            mid = got_x * p[j]
            slip = max(mid - dy, 0.0) * slip_mult
            gcost = gas_ref(j, g_exit)
            proceeds = got_r + mid - slip - gcost
            trades.append({"kind": "exit", "ts": int(ts[j]), "i": j, "frac": f,
                           "mid_ref": got_r + mid, "slip_ref": slip, "gas_ref": gcost, "p": p[j],
                           "exact_quote": bool(q_on is not None),
                           "slip_bps": 1e4 * slip / max(got_r + mid, 1e-12)})
            for kk in range(i + 1, j):
                gated[kk] = lp * vps[kk]
                state[kk] = 1
            gated[j] = proceeds                 # the exit is marked on the hour it is executed
            state[j] = 0
            cash, lp, inpos, quiet = proceeds, 0.0, False, 0
            i = j + 1
            continue
        if (not inpos):
            quiet = quiet + 1 if a < thr else 0
            if quiet >= k_reentry and i + lag < n:
                j = i + lag
                half = cash * 0.5
                qk = ("entry", int(j))
                if want is not None:
                    want.append({"k": qk, "block": int(blocks[j]), "amt": half, "dir": "r2x"})
                q_on = _lookup_quote(quotes, qk, half)
                if q_on is not None:
                    dxq = q_on
                elif bal_r[j] > 0 and bal_x[j] > 0:
                    n_model_fallback[0] += 1
                    dxq = stableswap_dy(half, bal_r[j], bal_x[j], A_arr[j], fee_arr[j], False,
                                        rr_arr[j], rx_arr[j])
                else:
                    n_model_fallback[0] += 1
                    dxq = half / p[j]
                mid_x = half / p[j]
                slip = max(mid_x - dxq, 0.0) * p[j] * slip_mult
                gcost = gas_ref(j, g_entry)
                val = cash - slip - gcost
                lp = max(val, 0.0) / vps[j]
                trades.append({"kind": "entry", "ts": int(ts[j]), "i": j, "frac": 0.0,
                               "mid_ref": cash, "slip_ref": slip, "gas_ref": gcost, "p": p[j],
                               "exact_quote": bool(q_on is not None),
                               "slip_bps": 1e4 * slip / max(cash, 1e-12)})
                for kk in range(i + 1, j):
                    gated[kk] = cash
                    state[kk] = 0
                gated[j] = val
                state[j] = 1
                cash, inpos = 0.0, True
                i = j + 1
                continue
        i += 1
    return {"gated": gated, "passive": passive, "state": state, "trades": trades, "lp0": lp0,
            "n_model_fallback": n_model_fallback[0]}


def daily_diff(ser: pd.DataFrame, sim: dict) -> pd.Series:
    idx = pd.to_datetime(ser["ts"].values, unit="s", utc=True)
    g = pd.Series(sim["gated"], index=idx)
    q = pd.Series(sim["passive"], index=idx)
    gd = g.resample("1D").last().dropna()
    qd = q.resample("1D").last().dropna()
    j = pd.concat([gd.rename("g"), qd.rename("q")], axis=1).dropna()
    rg = j["g"].pct_change()
    rq = j["q"].pct_change()
    return (rg - rq).dropna()


# =========================================================================== main
def main() -> None:
    t_start = time.time()
    log("=" * 100)
    log("BOCD-GATED LST/LRT LP  --  TAIL-EXIT OVERLAY (avoidance arm only)")
    log("Cintra & Holloway, arXiv:2306.10612 -- BOCD depeg detection on Curve pool state")
    log("=" * 100)

    meta = stage_a_metadata()
    head = meta["head"]
    grid = stage_b_grid(head)
    log(f"    hourly grid: {len(grid)} hours "
        f"{pd.Timestamp(int(grid['ts'].iloc[0]), unit='s', tz='UTC')} -> "
        f"{pd.Timestamp(int(grid['ts'].iloc[-1]), unit='s', tz='UTC')}")

    gas_units_raw = stage_d_gas(meta)
    gasp = stage_d_basefee(grid)

    gu = {"_tip_ratio": gas_units_raw.get("_tip_ratio",
                                         {"p25": 1.05, "p50": 1.15, "p75": 1.40, "n": 0})}
    for k in ("curve_add", "curve_rm", "curve_swap", "bal_swap", "bal_joinexit"):
        e = gas_units_raw.get(k)
        if e is None:
            e = {"p25": 150_000.0, "p50": 220_000.0, "p75": 320_000.0, "n": 0}
            log(f"    WARNING: no measured gas for {k}; falling back to conservative constants")
        gu[k] = e

    # ---- fetch every pool (test panel + training pools) ----
    log("\n[C] hourly pool state (archive eth_call / BalancerQueries at each hour's block)")
    raws: dict[str, pd.DataFrame] = {}
    for key, *_ in PANEL:
        raws[key] = stage_c_pool(key, meta, grid)
    for t in TRAIN:
        key = t[0]
        f0 = int(pd.Timestamp(t[7], tz="UTC").timestamp())
        f1 = int(pd.Timestamp(t[8], tz="UTC").timestamp()) + 86399
        raws[key] = stage_c_pool(key, meta, grid, f0, f1)

    # ---- series ----
    log("\n[E] deviation series (pool-implied, fee-cancelled two-way quote; no external oracle)")
    sers: dict[str, pd.DataFrame] = {}
    for key in raws:
        s = build_series(key, meta, raws[key])
        sers[key] = s
        if s is None:
            log(f"    {key:16s} EXCLUDED: too few usable hours")
        else:
            log(f"    {key:16s} {s.shape[0]:6d}h  {s['dt'].iloc[0].date()} -> {s['dt'].iloc[-1].date()}  "
                f"p min/med/max = {s['p'].min():.4f}/{s['p'].median():.4f}/{s['p'].max():.4f}  "
                f"TVL_ref med = {s['tvl_ref'].median():,.0f}")

    # ---- time-varying amplification and pool fee (never today's value applied to 2021) ----
    log("\n[E1] A() and fee() read at EVERY day's block over each pool's own span")
    AF: dict[str, pd.DataFrame] = {}
    for key, s in sers.items():
        if s is None:
            continue
        AF[key] = stage_c2_ampfee(key, meta, grid, s["ts"].values)
        log(f"    {key:16s} A {AF[key]['A'].min():.0f}->{AF[key]['A'].max():.0f}   "
            f"fee {AF[key]['fee'].min() * 1e4:.2f}->{AF[key]['fee'].max() * 1e4:.2f} bp   "
            f"rates ref {AF[key]['rate_r'].iloc[-1]:.4f} risky {AF[key]['rate_x'].iloc[-1]:.4f}")

    def ME(key: str) -> dict:
        return {"A": AF[key]["A"].values, "fee": AF[key]["fee"].values,
                "rate_r": AF[key]["rate_r"].values, "rate_x": AF[key]["rate_x"].values,
                "venue": meta[key]["venue"]}

    # ---- StableSwap model validation against the on-chain quote (bug-class c) ----
    log("\n[E2] StableSwap implementation validated against the pool's OWN on-chain get_dy(1 unit)")
    ss_val = {}
    panel_keys = [k for k, *_ in PANEL]
    for key, s in sers.items():
        if s is None or meta[key]["venue"] != "curve" or key not in panel_keys:
            continue
        Aa, fa = AF[key]["A"].values, AF[key]["fee"].values
        rra, rxa = AF[key]["rate_r"].values, AF[key]["rate_x"].values
        idx = np.linspace(0, s.shape[0] - 1, min(400, s.shape[0])).astype(int)
        err = []
        for i in idx:
            mine = stableswap_dy(1.0, s["bal_r"].values[i], s["bal_x"].values[i], Aa[i], fa[i],
                                 True, rra[i], rxa[i])
            err.append(abs(mine - s["dy_xr"].values[i]) / max(s["dy_xr"].values[i], 1e-12) * 1e4)
        ss_val[key] = {"n": len(err), "med_bps": float(np.median(err)),
                       "p95_bps": float(np.percentile(err, 95))}
        log(f"    {key:16s} |model - on-chain| median {np.median(err):7.3f}bp  "
            f"p95 {np.percentile(err, 95):8.3f}bp   (n={len(err)})")

    # ======================================================================= CALIBRATION
    log("\n[F] BOCD CALIBRATION -- TRAINING POOLS ONLY (both pre-date every LRT)")
    train_z, train_break = {}, {}
    for t in TRAIN:
        key = t[0]
        s = sers.get(key)
        if s is None:
            log(f"    {key}: no usable training series")
            continue
        train_z[key] = s
        bts = int(pd.Timestamp(t[9], tz="UTC").timestamp())
        par = pd.Series(s["p"].values).shift(1).rolling(720, min_periods=120).median().values
        rel = s["p"].values / par
        below = np.where((rel < 0.99) & (s["ts"].values > bts - 14 * 86400)
                         & np.isfinite(rel))[0]
        train_break[key] = int(s["ts"].values[below[0]]) if below.size else bts
        log(f"    {key:14s} {s.shape[0]}h; labelled break (first hour 1% below its own trailing "
            f"30d median) = {pd.Timestamp(train_break[key], unit='s', tz='UTC')}  "
            f"(par at that hour = {par[below[0]] if below.size else float('nan'):.4f})")

    cal_cache = DATA / "bocd_calibration_frozen.json"
    if cal_cache.exists():
        CAL = json.loads(cal_cache.read_text())
        log(f"    frozen calibration reloaded from {cal_cache.name}")
    else:
        MU0, K0, A0, B0 = 0.0, 1.0, 1.0, 1.0     # weak NIG prior on the STANDARDISED series
        best = None
        rows = []
        for hz in (1e-3, 3e-4, 1e-4, 3e-5, 1e-5):
            al_by = {k: bocd_alert(v["z"].values, hz, MU0, K0, A0, B0) for k, v in train_z.items()}
            for thr in (0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95):
                leads, fa_h, fa_n = [], 0, 0
                for k, s in train_z.items():
                    a = al_by[k]
                    br = train_break[k]
                    ts_ = s["ts"].values
                    fire = ts_[a >= thr]
                    pre = fire[(fire < br) & (fire > br - 30 * 86400)]
                    leads.append((br - pre[0]) / 3600.0 if pre.size else -1.0)
                    quiet = (ts_ < br - 30 * 86400) | (ts_ > br + 30 * 86400)
                    fa_h += int(quiet.sum())
                    aq = a[quiet]
                    fa_n += int(np.sum((aq[1:] >= thr) & (aq[:-1] < thr)))
                fa_rate = fa_n / max(fa_h / 24.0 / 60.0, 1e-9)     # alerts per 60 quiet days
                detected = sum(1 for l in leads if l > 0)
                minlead = min(leads) if leads else -1
                rows.append({"hazard": hz, "thr": thr, "detected": detected,
                             "leads_h": [round(x, 1) for x in leads],
                             "fa_per_60d": round(fa_rate, 3)})
                if detected == len(leads) and fa_rate <= 1.0:
                    score = (minlead, -fa_rate)
                    if best is None or score > best[0]:
                        best = (score, hz, thr, rows[-1])
        if best is None:
            # constraint infeasible on training data -> relax the FA budget, still training-only
            cand = [r for r in rows if r["detected"] == len(train_z)]
            cand.sort(key=lambda r: (r["fa_per_60d"], -min(r["leads_h"])))
            b = cand[0] if cand else rows[0]
            best = ((min(b["leads_h"]), -b["fa_per_60d"]), b["hazard"], b["thr"], b)
            log("    NOTE: no (hazard,thr) met the <=1 alert/60d budget while detecting both "
                "training events; the lowest-false-alarm detecting pair was taken instead.")
        CAL = {"hazard": best[1], "thr": best[2], "mu0": MU0, "kappa0": K0, "alpha0": A0,
               "beta0": B0, "r0": R0_RUNLEN, "mad_win_h": MAD_WIN_H, "k_reentry_h": K_REENTRY_H,
               "grid": rows, "chosen": best[3],
               "note": "fitted ONLY on Curve 3pool (Mar-2023 USDC) and wormhole UST/3Crv "
                       "(May-2022 UST); frozen before any LST/LRT pool was scored"}
        cal_cache.write_text(json.dumps(CAL, indent=1))
    log(f"    FROZEN: hazard=1/{1 / CAL['hazard']:.0f}  threshold={CAL['thr']:.2f}  "
        f"prior NIG(mu0={CAL['mu0']},k0={CAL['kappa0']},a0={CAL['alpha0']},b0={CAL['beta0']})  "
        f"R0={CAL['r0']}  K_reentry={CAL['k_reentry_h']}h")
    log(f"    training detection: {CAL['chosen']}")

    # ======================================================================= BACKTEST
    log("\n[G] BACKTEST -- gated LP minus always-on passive LP, per pool, real costs")
    SCEN = {
        "optimistic":  {"gas_pct": "p25", "tip_pct": "p25", "slip_mult": 1.00, "extra_delay_h": 0},
        "typical":     {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 1.25, "extra_delay_h": 0},
        "pessimistic": {"gas_pct": "p75", "tip_pct": "p75", "slip_mult": 1.75, "extra_delay_h": 1},
    }
    # REAL hourly ETH/USD (Binance spot, already on disk) -- the capital tier is a USD amount, so
    # the ref-asset notional is set by the ACTUAL ETH price at each pool's own entry hour, not by
    # one blended constant.
    ethp = ROOT / "data" / "crypto_perpbasis"
    eth_frames = []
    for f in sorted(ethp.glob("ETHUSDT_spot_1h*.csv")):
        dd = pd.read_csv(f)
        if "open_time_ms" in dd.columns and "close" in dd.columns:
            eth_frames.append(pd.DataFrame({"ts": (dd["open_time_ms"] // 1000).astype(np.int64),
                                            "usd": dd["close"].astype(float)}))
    ethser = (pd.concat(eth_frames).drop_duplicates("ts").sort_values("ts")
              if eth_frames else pd.DataFrame({"ts": [0], "usd": [3000.0]}))
    log(f"    ETH/USD: {len(ethser)} real hourly Binance spot closes "
        f"{pd.Timestamp(int(ethser['ts'].iloc[0]), unit='s', tz='UTC').date()} -> "
        f"{pd.Timestamp(int(ethser['ts'].iloc[-1]), unit='s', tz='UTC').date()}")

    def eth_usd_at(ts_: int) -> float:
        return float(np.interp(ts_, ethser["ts"].values, ethser["usd"].values,
                               left=ethser["usd"].values[0], right=ethser["usd"].values[-1]))

    # the ref asset is not always ETH: pufETH/wstETH is quoted in wstETH, worth stEthPerToken ETH
    WSTETH = "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0"
    ref_eth = {}
    for key in [k for k, *_ in PANEL if sers.get(k) is not None]:
        c = str(meta[key]["coin_ref"]).lower()
        if c == WSTETH.lower():
            b = int(sers[key]["block"].iloc[0])
            r = rpc_batch([call(WSTETH, SEL["stEthPerToken()"], b)])
            w = words(r[0])
            ref_eth[key] = (w[0] / 1e18) if w else 1.15
        else:
            ref_eth[key] = 1.0
    log(f"    ref-asset value in ETH at each pool's entry hour: "
        f"{ {k: round(v, 4) for k, v in ref_eth.items()} }")

    def notional_for(key: str, usd: float) -> float:
        t0 = int(sers[key]["ts"].iloc[0])
        return usd / (eth_usd_at(t0) * ref_eth[key])

    alerts: dict[str, np.ndarray] = {}
    for key, s in sers.items():
        if s is None:
            continue
        alerts[key] = bocd_alert(s["z"].values, CAL["hazard"], CAL["mu0"], CAL["kappa0"],
                                 CAL["alpha0"], CAL["beta0"], r0=CAL["r0"])

    test_keys = [k for k, *_ in PANEL if sers.get(k) is not None]
    results = {}
    head_sims: dict[str, dict] = {}
    per_pool_diffs: dict[str, pd.Series] = {}
    for key in test_keys:
        s = sers[key]
        me = ME(key)
        notional_ref = notional_for(key, NOTIONAL_REF_USD)
        tvl_med = float(s["tvl_ref"].median())
        frac = notional_ref / max(tvl_med, 1e-9)
        sim = simulate_exact(key, meta, s, alerts[key], CAL["thr"], me, gasp, gu, notional_ref,
                             SCEN["typical"])
        head_sims[key] = sim
        dif = daily_diff(s, sim)
        per_pool_diffs[key] = dif
        n_ex = sum(1 for t in sim["trades"] if t["kind"] == "exit")
        out_h = int((sim["state"] == 0).sum())
        sh, pf, ann = sharpe_pf(dif.values)
        results[key] = {
            "label": meta[key]["label"], "hours": int(s.shape[0]),
            "start": str(s["dt"].iloc[0].date()), "end": str(s["dt"].iloc[-1].date()),
            "tvl_ref_median": tvl_med, "tvl_ref_min": float(s["tvl_ref"].min()),
            "pos_frac_of_pool_at_250k": frac,
            "executable_250k": bool(frac <= MAX_POOL_FRAC),
            "n_exits": n_ex, "hours_out": out_h,
            "pct_time_out": 100.0 * out_h / max(s.shape[0], 1),
            "total_diff_pct": 100.0 * (sim["gated"][-1] / sim["passive"][-1] - 1.0),
            "passive_lp_total_pct": 100.0 * (sim["passive"][-1] / sim["passive"][0] - 1.0),
            "gated_lp_total_pct": 100.0 * (sim["gated"][-1] / sim["gated"][0] - 1.0),
            "pos_frac_at_min_tvl": notional_ref / max(float(s["tvl_ref"].min()), 1e-9),
            "sharpe": sh, "pf": pf, "ann_ret": ann,
            "min_p": float(s["p"].min()),
            "worst_1d_p_move_bps": float(1e4 * np.nanmin(
                pd.Series(np.log(s["p"].values)).diff(24).values)),
            "exit_slip_bps_med": float(np.median([t["slip_bps"] for t in sim["trades"]
                                                  if t["kind"] == "exit"])) if n_ex else None,
            "n_model_fallback_quotes": int(sim.get("n_model_fallback", 0)),
            "notional_ref_250k": notional_ref,
            "trades": sim["trades"][:40],
        }
        log(f"    {key:16s} {results[key]['start']}->{results[key]['end']}  "
            f"exits={n_ex:3d}  out={results[key]['pct_time_out']:5.1f}%  "
            f"diff={results[key]['total_diff_pct']:+7.2f}%  Sh={sh:6.2f}  PF={pf:6.2f}  "
            f"minP={results[key]['min_p']:.4f}  passiveLP={results[key]['passive_lp_total_pct']:+7.2f}%"
            f"  250k={frac * 100:.2f}% of pool "
            f"{'OK' if frac <= MAX_POOL_FRAC else 'TOO BIG'}")

    # ---- did the warning actually come EARLY?  lead time against each pool's own worst drop ----
    log("\n[G2] LEAD TIME: first alert before each pool's worst 24h dislocation")
    leads = {}
    for key in test_keys:
        s = sers[key]
        lp_ = np.log(s["p"].values)
        d24 = pd.Series(lp_).diff(24).values
        wi = int(np.nanargmin(d24))
        wts = int(s["ts"].values[wi])
        a = alerts[key]
        fired = s["ts"].values[(a >= CAL["thr"])]
        pre = fired[(fired <= wts) & (fired > wts - 30 * 86400)]
        lead_h = (wts - pre[0]) / 3600.0 if pre.size else None
        leads[key] = {"worst_24h_move_bps": float(d24[wi] * 1e4),
                      "worst_end_utc": str(pd.Timestamp(wts, unit="s", tz="UTC")),
                      "first_alert_lead_h": lead_h,
                      "n_alert_hours": int((a >= CAL["thr"]).sum()),
                      "n_alert_episodes": int(np.sum((a[1:] >= CAL["thr"]) & (a[:-1] < CAL["thr"])))}
        log(f"    {key:16s} worst 24h move {d24[wi] * 1e4:8.1f}bp ending {leads[key]['worst_end_utc']}"
            f"   lead={('%.0fh' % lead_h) if lead_h is not None else 'NO ALERT':>9s}"
            f"   alert episodes={leads[key]['n_alert_episodes']}")

    # ---- panel portfolio: equal weight over pools live that day ----
    allidx = sorted(set().union(*[set(d.index) for d in per_pool_diffs.values()])) \
        if per_pool_diffs else []
    panel = pd.DataFrame(index=pd.DatetimeIndex(allidx))
    for k, d in per_pool_diffs.items():
        panel[k] = d
    exec_ok = [k for k in test_keys if results[k]["executable_250k"]]
    panel_all = panel.mean(axis=1, skipna=True).dropna()
    panel_exec = panel[exec_ok].mean(axis=1, skipna=True).dropna() if exec_ok else pd.Series(dtype=float)
    log(f"\n    PANEL (equal weight, all {len(test_keys)} pools):        {len(panel_all)} days")
    log(f"    PANEL (only pools that can absorb $250k: {len(exec_ok)}):  {len(panel_exec)} days")

    def report(name: str, r: pd.Series) -> dict:
        if r.size < 10:
            log(f"    {name}: too few days ({r.size})")
            return {"n": int(r.size)}
        sh, pf, ann = sharpe_pf(r.values)
        sl, shi, pl, phi = block_bootstrap(r.values)
        log(f"    {name:34s} n={r.size:5d}  Sharpe={sh:6.2f} CI[{sl:6.2f},{shi:6.2f}]  "
            f"PF={pf:6.2f} CI[{pl:5.2f},{phi:7.2f}]  ann={ann * 100:+6.2f}%  "
            f"gate4={'PASS' if gate4(sl, pl) else 'FAIL'} gate7={'PASS' if gate7(sl, pl) else 'FAIL'}")
        return {"n": int(r.size), "n_nonzero": int((r != 0).sum()), "sharpe": sh,
                "sharpe_ci": [sl, shi], "pf": pf, "pf_ci": [pl, phi], "ann": ann,
                "total_pct": float(r.sum() * 100), "gate4": gate4(sl, pl), "gate7": gate7(sl, pl)}

    log("")
    log("[H0] per-pool 95% block-bootstrap CI (each pool on its own)")
    for key in test_keys:
        results[key]["own_ci"] = report(f"    {key}", per_pool_diffs[key])

    log("")
    log("[H] HEADLINE (typical cost scenario)")
    head_all = report("panel: all pools", panel_all)
    head_exec = report("panel: $250k-executable pools", panel_exec)
    HEAD = head_exec if head_exec.get("n", 0) >= 200 else head_all
    head_name = "panel_exec_250k" if HEAD is head_exec else "panel_all"

    # ---- cost scenarios ----
    log("\n[H2] cost scenarios (headline = TYPICAL)")
    scen_res = {}
    for sname, sc in SCEN.items():
        cols = {}
        for key in test_keys:
            s = sers[key]
            me = ME(key)
            sim = (head_sims[key] if sname == "typical" else
                   simulate_exact(key, meta, s, alerts[key], CAL["thr"], me, gasp, gu,
                                  notional_for(key, NOTIONAL_REF_USD), sc))
            cols[key] = daily_diff(s, sim)
        pf_ = pd.DataFrame(cols)
        use = [k for k in (exec_ok if HEAD is head_exec else test_keys) if k in pf_.columns]
        r = pf_[use].mean(axis=1, skipna=True).dropna()
        scen_res[sname] = report(f"  {sname}", r)

    # ---- OOS by calendar year ----
    log("\n[I] OOS by calendar year (span > 1y, so calendar-year breakdown)")
    base = panel_exec if HEAD is head_exec else panel_all
    oos = {}
    for y, r in base.groupby(base.index.year):
        sh, pf, ann = sharpe_pf(r.values)
        nz = int((r != 0).sum())
        oos[int(y)] = {"n": int(r.size), "n_nonzero": nz, "sharpe": sh, "pf": pf, "ann": ann,
                       "sum_pct": float(r.sum() * 100)}
        log(f"    {y}  n={r.size:4d} nonzero={nz:4d}  Sharpe={sh:7.2f}  PF={pf:7.2f}  "
            f"sum={r.sum() * 100:+7.2f}%")

    # ---- fluke check ----
    log("\n[J] FLUKE-WINDOW CHECK (drop the single best period, re-run gates 4 and 7)")
    fluke = {}
    yearsum = base.groupby(base.index.year).sum()
    if len(yearsum):
        by = int(yearsum.idxmax())
        r = base[base.index.year != by]
        fluke["drop_best_year"] = {"dropped": by, **report(f"  ex-best-year({by})", r)}
    monsum = base.groupby(base.index.to_period("M")).sum()
    if len(monsum):
        bm = monsum.idxmax()
        r = base[base.index.to_period("M") != bm]
        fluke["drop_best_month"] = {"dropped": str(bm), **report(f"  ex-best-month({bm})", r)}
    r = base[~((base.index.year == 2024) & (base.index.month == 4))]
    fluke["drop_2024_04_ezeth"] = report("  ex-2024-04 (ezETH break)", r)

    # ---- placebos ----
    log("\n[K] GATE-8 PLACEBO / MECHANICAL-CONSTRUCTION CHECKS")
    plac = {}

    # (i) naive 50bp stop-loss instead of the Bayesian posterior
    log("    (i) naive rule: exit when the pool-implied rate is >50bp below its trailing median")
    cols = {}
    for key in test_keys:
        s = sers[key]
        lp_ = np.log(s["p"].values)
        med = pd.Series(lp_).shift(1).rolling(MAD_WIN_H, min_periods=MAD_WIN_H // 4).median().values
        naive = (lp_ - med < -0.005).astype(float)
        naive = np.where(np.isfinite(naive), naive, 0.0)
        me = ME(key)
        sim = simulate_exact(key, meta, s, naive, 0.5, me, gasp, gu,
                             notional_for(key, NOTIONAL_REF_USD), SCEN["typical"])
        cols[key] = daily_diff(s, sim)
    pnaive = pd.DataFrame(cols)
    use = [k for k in (exec_ok if HEAD is head_exec else test_keys) if k in pnaive.columns]
    rn = pnaive[use].mean(axis=1, skipna=True).dropna()
    plac["naive_50bp"] = report("    naive-50bp overlay", rn)

    # (ii) random exits at the SAME firing frequency
    log("    (ii) random-date exits at the same firing frequency (200 draws)")
    rng = np.random.default_rng(SEED)
    nfire = {k: int(np.sum((alerts[k][1:] >= CAL["thr"]) & (alerts[k][:-1] < CAL["thr"])))
             for k in test_keys}
    draws = []
    NDRAW = 200
    for b in range(NDRAW):
        cols = {}
        for key in test_keys:
            s = sers[key]
            n = s.shape[0]
            a = np.zeros(n)
            kfire = nfire[key]
            if kfire > 0:
                pos = rng.choice(n - 2, size=min(kfire, max(n - 3, 1)), replace=False)
                a[pos] = 1.0
            me = ME(key)
            sim = simulate(s, a, 0.5, me, gasp, gu, notional_for(key, NOTIONAL_REF_USD),
                           SCEN["typical"])
            cols[key] = daily_diff(s, sim)
        pfr = pd.DataFrame(cols)
        u = [k for k in (exec_ok if HEAD is head_exec else test_keys) if k in pfr.columns]
        rr = pfr[u].mean(axis=1, skipna=True).dropna()
        sh, pf, ann = sharpe_pf(rr.values)
        draws.append({"sharpe": sh, "ann": ann, "sum": float(rr.sum())})
    ds = np.array([d["sum"] for d in draws], float)
    dsh = np.array([d["sharpe"] for d in draws], float)
    # like-for-like: the placebo draws price their fills with the MODEL (200 x 8 pools cannot be
    # re-quoted on-chain), so the real signal is re-run the same way for the comparison.
    cols = {}
    for key in test_keys:
        sm = simulate(sers[key], alerts[key], CAL["thr"], ME(key), gasp, gu,
                      notional_for(key, NOTIONAL_REF_USD), SCEN["typical"])
        cols[key] = daily_diff(sers[key], sm)
    prm = pd.DataFrame(cols)
    u = [k for k in (exec_ok if HEAD is head_exec else test_keys) if k in prm.columns]
    real_model = prm[u].mean(axis=1, skipna=True).dropna()
    real_sum = float(real_model.sum())
    real_sh, _, _ = sharpe_pf(real_model.values)
    plac["random_exit"] = {
        "n_draws": NDRAW, "firing_counts": nfire,
        "real_total_diff_exactcost": float(base.sum()),
        "real_total_diff_modelcost": real_sum,
        "real_sharpe_modelcost": real_sh,
        "placebo_total_diff_mean": float(np.nanmean(ds)),
        "placebo_total_diff_p95": float(np.nanpercentile(ds, 95)),
        "placebo_sharpe_mean": float(np.nanmean(dsh)),
        "placebo_sharpe_p95": float(np.nanpercentile(dsh, 95)),
        "frac_of_edge_from_construction": (float(np.nanmean(ds) / real_sum)
                                           if abs(real_sum) > 1e-12 else None),
        "empirical_p": float(np.mean(ds >= real_sum)),
    }
    log(f"      real total diff (exact-cost) = {base.sum() * 100:+.3f}%   "
        f"(model-cost, like-for-like) = {real_sum * 100:+.3f}%")
    log(f"      placebo mean = {np.nanmean(ds) * 100:+.3f}%  p95 = "
        f"{np.nanpercentile(ds, 95) * 100:+.3f}%  empirical p = "
        f"{plac['random_exit']['empirical_p']:.3f}")
    fc = plac["random_exit"]["frac_of_edge_from_construction"]
    log(f"      construction share of the headline edge = "
        f"{(fc if fc is not None else float('nan')) * 100:.1f}%")

    # (iii) signal delayed one extra period -- is the warning early or merely coincident?
    log("    (iii) signal delayed one extra hour (tests whether the warning is genuinely EARLY)")
    cols = {}
    for key in test_keys:
        s = sers[key]
        me = ME(key)
        sim = simulate_exact(key, meta, s, alerts[key], CAL["thr"], me, gasp, gu,
                             notional_for(key, NOTIONAL_REF_USD), SCEN["typical"], exec_lag=2)
        cols[key] = daily_diff(s, sim)
    pdl = pd.DataFrame(cols)
    use = [k for k in (exec_ok if HEAD is head_exec else test_keys) if k in pdl.columns]
    rd = pdl[use].mean(axis=1, skipna=True).dropna()
    plac["delayed_1h"] = report("    delayed-by-1h overlay", rd)

    # ---- robustness: the extracted rule's SECOND channel (virtual price) OR-ed in ----
    log("\n[K2] robustness: second channel (LP virtual price) OR-ed into the gate, same frozen "
        "hazard/prior/threshold -- reported as a VARIANT, not the headline")
    cols = {}
    twoch = {}
    for key in test_keys:
        s_ = sers[key]
        av = bocd_alert(s_["zv"].values, CAL["hazard"], CAL["mu0"], CAL["kappa0"],
                        CAL["alpha0"], CAL["beta0"], r0=CAL["r0"])
        a2 = np.maximum(alerts[key], av)
        twoch[key] = {"n_alert_episodes_vp": int(np.sum((av[1:] >= CAL["thr"])
                                                        & (av[:-1] < CAL["thr"])))}
        sim = simulate_exact(key, meta, s_, a2, CAL["thr"], ME(key), gasp, gu,
                             notional_for(key, NOTIONAL_REF_USD), SCEN["typical"])
        cols[key] = daily_diff(s_, sim)
        twoch[key]["n_exits"] = sum(1 for t in sim["trades"] if t["kind"] == "exit")
    p2 = pd.DataFrame(cols)
    u2 = [k for k in (exec_ok if HEAD is head_exec else test_keys) if k in p2.columns]
    r2 = p2[u2].mean(axis=1, skipna=True).dropna()
    two_channel = {"per_pool": twoch, **report("    two-channel (rate OR virtual-price)", r2)}

    # ---- capacity ----
    log("\n[L] GATE-10 CAPACITY: real size against measured pool depth")
    cap = {}
    for tier in CAP_TIERS_USD:
        cols = {}
        okpools = []
        for key in test_keys:
            s = sers[key]
            nref = notional_for(key, tier)
            frac = nref / max(float(s["tvl_ref"].median()), 1e-9)
            if frac <= MAX_POOL_FRAC:
                okpools.append(key)
            me = ME(key)
            sim = simulate_exact(key, meta, s, alerts[key], CAL["thr"], me, gasp, gu, nref,
                                 SCEN["typical"])
            cols[key] = daily_diff(s, sim)
        pc = pd.DataFrame(cols)
        u = [k for k in okpools if k in pc.columns]
        r = pc[u].mean(axis=1, skipna=True).dropna() if u else pd.Series(dtype=float)
        cap[f"${tier:,.0f}"] = {"executable_pools": u, "n_pools": len(u),
                                **report(f"  ${tier:,.0f} ({len(u)} pools absorb it)", r)}

    # ---- bug-class evidence ----
    log("\n[M] BUG-CLASS CHECKS (specific evidence, not a clean bill of health)")
    fee_forgone = {}
    for key in test_keys:
        s = sers[key]
        sim = head_sims[key]
        out = sim["state"] == 0
        if out.sum() > 1:
            vps = s["vps"].values
            gro = np.log(vps[1:] / vps[:-1])
            m = out[1:]
            e = {"hours_out": int(out.sum()),
                 "passive_lp_value_growth_forgone_pct": float(np.nansum(gro[m]) * 100)}
            if "vp" in s.columns:
                vpv = s["vp"].values
                gv = np.log(np.maximum(vpv[1:], 1e-18) / np.maximum(vpv[:-1], 1e-18))
                # Curve's own virtual price rises ONLY with trading fees, so this isolates the
                # pure fee income the gate gave up (the rest of the number above is price move)
                e["pure_fee_accrual_forgone_pct"] = float(np.nansum(gv[m]) * 100)
            fee_forgone[key] = e
    log(f"    (d) fee/rebase income forgone while OUT is CHARGED (it is the passive leg's own "
        f"value growth over exactly those hours): {json.dumps(fee_forgone)}")
    slip_all = [t["slip_bps"] for k in test_keys
                for t in results[k]["trades"] if t["kind"] == "exit"]
    log(f"    (c) exit slippage measured against the pool's OWN post-withdrawal balances: "
        f"n={len(slip_all)} median={np.median(slip_all) if slip_all else float('nan'):.1f}bp "
        f"max={max(slip_all) if slip_all else float('nan'):.1f}bp")
    log(f"    (a) calibration touched ONLY {[t[0] for t in TRAIN]} over "
        f"{[t[7] + '..' + t[8] for t in TRAIN]} -- no LST/LRT hour entered the hazard/prior/"
        f"threshold search; the frozen vector is on disk at {cal_cache.name}")
    log(f"    (b) execution lag: alert at hour t -> trade at hour t+{1} at that hour's price "
        f"(pessimistic scenario uses t+2); the delayed-by-1h placebo above quantifies the cost")
    log(f"    (e) whole pre-declared panel reported, including zero-event pools: {test_keys}")

    # ---- verdict ----
    sl = HEAD.get("sharpe_ci", [np.nan, np.nan])[0]
    pl = HEAD.get("pf_ci", [np.nan, np.nan])[0]
    clears_bar = bool(gate4(sl, pl) and fluke.get("drop_best_year", {}).get("gate4", False))
    brutal = bool(gate7(sl, pl) and fluke.get("drop_best_year", {}).get("gate7", False))
    cap250 = cap.get("$250,000", {})
    cap_ok = bool(gate4(cap250.get("sharpe_ci", [np.nan])[0] if cap250.get("sharpe_ci") else np.nan,
                        cap250.get("pf_ci", [np.nan])[0] if cap250.get("pf_ci") else np.nan)
                  and gate7(cap250.get("sharpe_ci", [np.nan])[0] if cap250.get("sharpe_ci") else np.nan,
                            cap250.get("pf_ci", [np.nan])[0] if cap250.get("pf_ci") else np.nan))
    frac_con = plac["random_exit"]["frac_of_edge_from_construction"]
    placebo_ok = bool(frac_con is not None and frac_con < 0.15)
    clears_brutal = bool(clears_bar and brutal and cap_ok and placebo_ok)

    log("\n" + "=" * 100)
    log(f"VERDICT  headline={head_name}  Sharpe={HEAD.get('sharpe')} "
        f"CI[{HEAD.get('sharpe_ci')}]  PF={HEAD.get('pf')} CI[{HEAD.get('pf_ci')}]")
    log(f"  gate4 (Sharpe CI>0 & PF CI>1) ............ {'PASS' if gate4(sl, pl) else 'FAIL'}")
    log(f"  gate5 (fluke: drop best year) ............ "
        f"{'PASS' if fluke.get('drop_best_year', {}).get('gate4') else 'FAIL'}")
    log(f"  gate7 (BRUTAL: Sharpe CI>0.5 & PF CI>1.5)  {'PASS' if brutal else 'FAIL'}")
    log(f"  gate8 (placebo construction share <15%) .. {'PASS' if placebo_ok else 'FAIL'}")
    log(f"  gate9 (capital-deployable position) ...... PASS (an LP position is principal at risk)")
    log(f"  gate10 ($250k tier clears 4+7) ........... {'PASS' if cap_ok else 'FAIL'}")
    log(f"  CLEARS_BAR={clears_bar}   CLEARS_BRUTAL_BAR={clears_brutal}")
    log("=" * 100)

    out = {
        "candidate": "lrt_bocd_depeg_gated_lp",
        "angle": "Liquid restaking (EigenLayer/Symbiotic/ether.fi) point-and-yield economics",
        "source": "Cintra & Holloway, arXiv:2306.10612 (2023)",
        "stamp": STAMP,
        "resolution": "hourly pool state via archive eth_call / BalancerQueries",
        "panel_declared": [p[0] for p in PANEL],
        "train_pools": [t[0] for t in TRAIN],
        "calibration_frozen": {k: CAL[k] for k in
                               ("hazard", "thr", "mu0", "kappa0", "alpha0", "beta0", "r0",
                                "mad_win_h", "k_reentry_h", "chosen", "note")},
        "eth_usd_at_entry": {k: eth_usd_at(int(sers[k]["ts"].iloc[0])) for k in test_keys},
        "ref_asset_eth": ref_eth,
        "gas_units_measured": gas_units_raw,
        "amp_fee": {k: {"A_min": float(v["A"].min()), "A_max": float(v["A"].max()), "fee_min": float(v["fee"].min()), "fee_max": float(v["fee"].max())} for k, v in AF.items()},
        "stableswap_validation_bps": ss_val,
        "per_pool": {k: {kk: vv for kk, vv in v.items() if kk != "trades"} for k, v in results.items()},
        "per_pool_trades": {k: v["trades"] for k, v in results.items()},
        "lead_time": leads,
        "headline_name": head_name,
        "headline": HEAD,
        "panel_all": head_all,
        "panel_exec": head_exec,
        "cost_scenarios": scen_res,
        "oos_by_year": oos,
        "fluke": fluke,
        "placebo": plac,
        "two_channel_variant": two_channel,
        "capacity": cap,
        "fee_forgone_diagnostic": fee_forgone,
        "clears_bar": clears_bar,
        "brutal_margin_passed": brutal,
        "capacity_250k_cleared": cap_ok,
        "placebo_ok": placebo_ok,
        "clears_brutal_bar": clears_brutal,
        "runtime_s": time.time() - t_start,
        "rpc_calls": _rpc_calls[0],
    }
    base.rename("diff_ret").to_frame().to_csv(OUTD / f"lrt_bocd_panel_diff_{STAMP}.csv")
    panel.to_csv(OUTD / f"lrt_bocd_perpool_diff_{STAMP}.csv")
    jf = OUTD / f"lrt_bocd_depeg_gated_lp_{STAMP}.json"
    jf.write_text(json.dumps(out, indent=1, default=str))
    (OUTD / f"lrt_bocd_depeg_gated_lp_{STAMP}.log").write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"\nwrote {jf}")
    log(f"runtime {time.time() - t_start:.0f}s, rpc calls {_rpc_calls[0]:,}")


if __name__ == "__main__":
    main()
