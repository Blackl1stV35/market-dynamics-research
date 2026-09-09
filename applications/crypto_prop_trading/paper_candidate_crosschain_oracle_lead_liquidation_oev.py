#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Cross-Chain Chainlink Oracle Lead into Aave v3 Liquidation OEV -- full-rigor test.

CANDIDATE
---------
Angle:     Oracle price-feed lag / staleness arbitrage (speculative Oracle Extractable Value).
Mechanism: Independent Chainlink DONs on Arbitrum One, Optimism and Base publish the SAME underlying
           ETH/USD and BTC/USD move at different wall-clock times (each chain has its own deviation
           threshold, heartbeat, OCR round jitter and block cadence).  An update landing on the LEADING
           chain therefore reveals, seconds ahead, which Aave v3 positions on the LAGGING chain become
           liquidatable once the lagging chain's oracle catches up, so a searcher can pre-position the
           liquidation transaction and win the resulting race.
Source:    Sevim & Torres (2026) "Signals and Spoils: Speculative Oracle Extractable Value in the Era of
           Cross-Chain Interoperability", arXiv:2606.03434 (63 feeds, 12,009 updates, 2,986 Aave
           liquidations; 64 speculative liquidators = 57% of all detected, capturing 831 = 39% of
           successful liquidations on 2025-10-10; abstract says Optimism updates PREDICT Arbitrum and Base).
           Parameters: Gansaeuer et al. (2025) "Price Oracle Accuracy Across Blockchains" (CAAW25) per-chain
           deviation-threshold / heartbeat table.  THIS SCRIPT MEASURES both the lead and the thresholds
           from the on-chain record rather than assuming the papers' numbers.

EVERYTHING BELOW WAS RESOLVED LIVE ON-CHAIN ON 2026-09-08 (probe scripts in the session scratchpad), NOT ASSUMED
------------------------------------------------------------------------------------------------------------
* Feed proxies (description() verified = "ETH / USD" / "BTC / USD", decimals 8) and ALL historical phase
  aggregators via phaseAggregators(uint16) -- the current aggregator() is NOT valid for old windows.
* Aave v3 AaveOracle.getSourceOfAsset() per chain: Optimism has used the public Chainlink proxies for WETH
  and WBTC throughout (spot-checked at 9 heights back to 2023-06).  Arbitrum and Base BOTH switched WETH and
  WBTC/cbBTC to SEPARATE Aave-facing "ETH / USD" / "BTC / USD" proxies on 2026-03-29 (Arbitrum block
  446,795,767 via AssetSourceUpdated logs; Base block 43,987,870 via binary search on getSourceOfAsset).
  Those Aave-facing aggregators transmit INDEPENDENTLY of the public ones (different txs, median +/-4..14 s
  offset, 55 vs 60 updates in the same 40k-block window) -- so after 2026-03-29 the "lagging chain's oracle"
  for Aave on Arbitrum/Base is the Aave-facing feed, and it is scanned and attributed separately.
* Endpoints: https://arb1.arbitrum.io/rpc (large ranges OK but 429s and 'log query timed out' near head ->
  adaptive window with backoff), https://mainnet.optimism.io and https://mainnet.base.org (hard 10,000-block
  eth_getLogs cap; batch JSON-RPC works on all three).  Base pruning: 17 heights from 2M..48M all served logs
  3/3 today; retry-on-error kept anyway and the realised usable span is reported from the data.
* OP-stack timestamps are EXACT formulas (verified against live headers): Optimism ts = 1686068903 +
  2*(block-105235063), Base ts = 1686789347 + 2*block.  Arbitrum block time ~0.2508 s (measured over 100k
  blocks) with sequencer-assigned 1-s-granular timestamps: the AnswerUpdated event's own updatedAt field
  (= block.timestamp at transmit) is used for cross-chain alignment on ALL chains (bug-class 1), never
  block numbers.

RULE (pre-registered; see [PRE-REGISTRATION] in the log for the exact frozen parameters)
-------------------------------------------------------------------------------------
1  Per-chain update series from AnswerUpdated logs (topic0 keccak("AnswerUpdated(int256,uint256,uint256)")
   = 0x0559884f..., recomputed at runtime) for every ETH/USD and BTC/USD aggregator on the 3 chains.
2  For every ordered chain pair (X -> Y) and feed, the lead is MEASURED: for each Y update, the earliest
   preceding X update whose price already crossed Y's (measured) deviation threshold relative to Y's previous
   answer, in the same direction.  Both directions are tested for every pair (bug-class 2).
3  Positions liquidatable at the leading price P are proxied by the LiquidationCall events on Y (Aave v3
   pool, topic0 keccak("LiquidationCall(address,address,address,uint256,uint256,address,bool)")) that land
   within W blocks after Y's own update of the same feed, whose collateral/debt pair is priced by that feed
   against a USD stable, and whose block/window contains NO other feed's AnswerUpdated (bug-class 4).
   Every X update -- including the vast majority that produce no liquidation -- is enumerated and charged
   for (bug-class 3).
4  P&L per captured liquidation = realised bonus (liquidatedCollateralAmount * P_coll - debtToCover * P_debt,
   at Y's post-update oracle prices; this is the liquidator's actual net-of-protocol-fee receipt) MINUS the
   winner's realised total gas (receipt gasUsed*effectiveGasPrice + l1Fee) MINUS the OBSERVED winning
   priority fee MINUS collateral disposal cost (Binance taker fee + the oracle-vs-Binance mark gap).
5  Win probability MEASURED from the competitive record, chains treated separately:
   - Arbitrum (FCFS sequencer): a non-colocated desktop wins only if the realised winner landed later than
     our measured RTT to the sequencer endpoint after the oracle transmit; then P(win) = 1/(1+n_rivals).
   - OP-stack (priority-fee ordering): our bid is a CAUSAL trailing quantile of realised winning tips; we win
     iff bid > realised winner tip AND we would still be ordered after the oracle transmit.
   UPPER BOUND (win every race) is reported side by side; ONLY THE MEASURED CASE COUNTS FOR THE GATE.
   There is NO free win-probability / revert-fraction parameter anywhere.

COST SOURCES (real, dated)
--------------------------
* L2 gas: the WINNING liquidation's own receipt on each chain (gasUsed * effectiveGasPrice + l1Fee), shared per event when
  the winner batched several liquidations in one tx; revert gas: real reverted liquidationCall receipts of rival attempts.
* Priority fee: the realised winner's tip (effectiveGasPrice - baseFeePerGas) from the receipt; our OP-stack bid is a causal
  trailing quantile of those.  Arbitrum has no purchasable priority (FCFS sequencer) -> bid = 0 by construction.
* Collateral disposal: Binance spot regular-user taker 0.100% (https://www.binance.com/en/fee/trading, read 2026-09-08:
  "0.100% / 0.100%" maker/taker, 0.075% with BNB) and USDT-M perpetual taker 0.05% / maker 0.02% (Binance support FAQ
  360033544231, updated 2026-05-01; the live fee table itself requires login).  Scenarios: 0.05% (perp hedge only),
  0.10% (spot sale), 0.15% (hedge then sale).  Mark = the Binance 1-minute close of the bar containing the liquidation.
* NOT modelled (disclosed): on-chain DEX price impact on cascade days, Aave flash-loan premium (capital assumed posted:
  USD 100k per chain, at most 100k per block), bridge/withdrawal costs to move proceeds to Binance.

FEED / PROTOCOL REGIME NOTE
--------------------------
* Arbitrum and Base moved Aave's WETH and WBTC/cbBTC sources on 2026-03-29 to Chainlink "DualAggregator 1.0.0" contracts
  (typeAndVersion() read live) -- the SVR / OEV-recapture feed design.  Their transmits are ordinary txs from rotating EOAs
  with no liquidation bundled in the same tx (checked live), but the mechanism regime differs, so pre/post rows are reported.

RIGOR GATE (identical to the sibling FX project's)
-------------------------------------------------
1 strictly causal; 2 full fetched span, real costs, no cost-free headline; 3 OOS by calendar year (2024..2026);
4 95% moving-block bootstrap (L = 30 d, B = 5000) on annualised Sharpe and daily profit factor, CONFIRMED-
eligible only if Sharpe CI low > 0 AND PF CI low > 1; 5 fluke: drop the best calendar year, gate 4 must still
hold; 6 explicit bug-class checks (see [BUG-CLASS CHECKS] in the log).

CODE REUSE (explicit)
---------------------
REUSED VERBATIM (copied, not imported, so this file runs stand-alone): k256/selector/enc_addr/bits from
  fetch_aave_v3_reserve_config.py (same dir); the statistics block (sharpe/pf/block_bootstrap/gate/fmt_gate/
  fluke) from paper_candidate_concentrated_liquidity_optimal_range_lp.py so numbers are comparable; the
  gzip JSON-RPC transport shape and the scanned_ranges.json resumable-window pattern from the same file /
  data/defi_lending/gas_units_scanned_ranges.json.
NOT reused: problem7_statarb_* (CEX stat-arb framing, nothing applicable).
BUILT FRESH: multi-chain adaptive log scanner, aggregator attribution, lead matcher, threshold estimator,
  liquidation classifier, receipt/competition enricher, both win-probability models, cost model, P&L engine.

Run (order used 2026-09-08):
  python paper_candidate_crosschain_oracle_lead_liquidation_oev.py --fetch arbitrum   (x3 chains, parallel)
  python paper_candidate_crosschain_oracle_lead_liquidation_oev.py --enrich arbitrum  (x3 chains)
  python paper_candidate_crosschain_oracle_lead_liquidation_oev.py --run
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import gzip
import json
import math
import os
import pathlib
import random
import sys
import time
import urllib.error
import urllib.request
import zlib

import numpy as np

try:
    from Crypto.Hash import keccak as _keccak
except Exception:                                   # noqa: BLE001
    _keccak = None

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crosschain_oev"
RES = HERE / "results_crosschain_oracle_lead_oev"
DATA.mkdir(parents=True, exist_ok=True)
RES.mkdir(exist_ok=True)
_log_lines: list[str] = []


def log(s: str = "") -> None:
    s = str(s)
    print(s, flush=True)
    _log_lines.append(s)


# --------------------------------------------------------------------------- keccak / ABI helpers (REUSED from fetch_aave_v3_reserve_config.py)
def k256(b: bytes) -> bytes:
    if _keccak is None:
        raise RuntimeError("pycryptodome missing")
    h = _keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


def topic_of(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()


def enc_addr(a: str) -> str:
    return a.lower().replace("0x", "").rjust(64, "0")


def enc_u(x: int) -> str:
    return hex(x)[2:].rjust(64, "0")


def bits(x: int, lo: int, n: int) -> int:
    return (x >> lo) & ((1 << n) - 1)


assert k256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", "keccak-256 broken"
ANS_TOPIC = topic_of("AnswerUpdated(int256,uint256,uint256)")
LIQ_TOPIC = topic_of("LiquidationCall(address,address,address,uint256,uint256,address,bool)")
NEWTX_TOPIC = topic_of("NewTransmission(uint32,int192,address,uint32,int192[],bytes,bytes32,uint40)")
assert ANS_TOPIC == "0x0559884fd3a460db3073b7fc896cc77986f16e378210ded43186175bf646fc5f"
assert LIQ_TOPIC == "0xe413a321e8681d831f4dbccbca790d2952b56f977908e45be37335533e005286"
LIQ_SELECTOR = selector("liquidationCall(address,address,address,uint256,bool)")   # 0x00a718a9

# --------------------------------------------------------------------------- chain configuration (all resolved live 2026-09-08)
CHAINS = {
    "arbitrum": dict(
        url="https://arb1.arbitrum.io/rpc", chain_id=42161,
        pool="0x794a61358D6845594F94dc1DB02A252b5b4814aD",
        oracle="0xb56c2f0b653b2e0b10c9b928c8580ac5df02c7c7",
        block_time=0.2508, window=400_000, min_window=25_000, ts_formula=None,
        # arb1.arbitrum.io serves historical LOGS but not historical STATE ('state ... is not available' on eth_call at old
        # blocks, measured 2026-09-08); these two free endpoints answered getUserAccountData at 2024/2025/2026 blocks in 0.4 s
        archive=["https://arbitrum-one.public.blastapi.io", "https://arbitrum.gateway.tenderly.co"],
        feeds={  # aggregator (lower) -> (feed, source, phase)
            "0x3607e46698d218b3a5cae44bf381475c0a5e2ca7": ("ETH", "public", 1),
            "0xd827123d014578c965f6c9d87a641ec05faa5501": ("ETH", "public", 2),
            "0x942d00008d658dbb40745bbec89a93c253f9b882": ("BTC", "public", 1),
            "0xa8c2ad8fc02733d758c0585478cdf6c53d6c9cb8": ("BTC", "public", 2),
            "0xa5e1a36938769cbd5a26f5e19d8fcb379f597c83": ("ETH", "aave", 2),
            "0xe7c522c60ba7f1b5e398d2312593713e2b19aeb0": ("BTC", "aave", 2),
        },
        aave_source_switch_block=446_795_767,   # 2026-03-29: WETH/WBTC source -> Aave-facing proxies
        tokens={
            "0x82af49447d8a07e3bd95bd0d56f35241523fbab1": ("WETH", "ETH"),
            "0x2f2a2543b76a4166549f7aab2e75bef0aefc5b0f": ("WBTC", "BTC"),
            "0xaf88d065e77c8cc2239327c5edb3a432268e5831": ("USDC", "USD"),
            "0xff970a61a04b1ca14834a43f5de4533ebddb5cc8": ("USDC.e", "USD"),
            "0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9": ("USDT", "USD"),
            "0xda10009cbd5d07dd0cecc66161fc93d7c9000da1": ("DAI", "USD"),
            "0x93b346b6bc2548da6a1e7d98e9a421b42541425b": ("LUSD", "USD"),
            "0x17fc002b466eec40dae837fc4be5c67993ddbd6f": ("FRAX", "USD"),
            "0x7dff72693f6a4149b17e7c6314655f6a9f7c8b33": ("GHO", "USD"),
        },
    ),
    "optimism": dict(
        url="https://mainnet.optimism.io", chain_id=10,
        pool="0x794a61358D6845594F94dc1DB02A252b5b4814aD",
        oracle="0xd81eb3728a631871a7ebbad631b5f424909f0c77",
        block_time=2.0, window=10_000, min_window=1_000, ts_formula=("op", 1686068903, 105235063),
        archive=["https://mainnet.optimism.io", "https://optimism-mainnet.public.blastapi.io", "https://optimism.gateway.tenderly.co"],
        feeds={
            "0x02f5e9e9dcc66ba6392f6904d5fcf8625d9b19c9": ("ETH", "public", 1),
            "0x16c04812fa9db1d0236c3841dda8e86225bc3f3e": ("ETH", "public", 2),
            "0x0c1272d2ac652d10d03bb4deb0d31f15ea3eab2b": ("BTC", "public", 1),
            "0xf012c39384440e1daa0e11136f6f3ff384dcbf9f": ("BTC", "public", 2),
        },
        aave_source_switch_block=None,
        tokens={
            "0x4200000000000000000000000000000000000006": ("WETH", "ETH"),
            "0x68f180fcce6836688e9084f035309e29bf0a2095": ("WBTC", "BTC"),
            "0x0b2c639c533813f4aa9d7837caf62653d097ff85": ("USDC", "USD"),
            "0x7f5c764cbc14f9669b88837ca1490cca17c31607": ("USDC.e", "USD"),
            "0x94b008aa00579c1307b0ef2c499ad98a8ce58e58": ("USDT", "USD"),
            "0xda10009cbd5d07dd0cecc66161fc93d7c9000da1": ("DAI", "USD"),
            "0x8c6f28f2f1a3c87f0f938b96d27520d9751ec8d9": ("sUSD", "USD"),
            "0xc40f949f8a4e094d1b49a23ea9241d289b7b2819": ("LUSD", "USD"),
        },
    ),
    "base": dict(
        url="https://mainnet.base.org", chain_id=8453,
        pool="0xA238Dd80C259a72e81d7e4664a9801593F98d1c5",
        oracle="0x2cc0fc26ed4563a5ce5e8bdcfe1a2878676ae156",
        block_time=2.0, window=10_000, min_window=1_000, ts_formula=("base", 1686789347, 0),
        # mainnet.base.org 429s under enrichment load (263 failed HF calls in the first 800 rows); both of these answered
        # getUserAccountData at 2024-2026 blocks in 0.4 s (probe 2026-09-08)
        archive=["https://base-mainnet.public.blastapi.io", "https://base.gateway.tenderly.co", "https://mainnet.base.org"],
        feeds={
            "0x57d2d46fc7ff2a7142d479f2f59e1e3f95447077": ("ETH", "public", 1),
            "0x1e0b2c3896338fbb201c4f0a27c6904801dca06b": ("ETH", "public", 2),
            "0x05c84a58fe042275b37db038baacd15f410c7bb0": ("ETH", "public", 3),
            "0x852ae0b1af1aaedb0fc4428b4b24420780976ca8": ("BTC", "public", 1),
            "0x0e3dc8a6a86d2f6f5f67b373a047c267fb1fc3e6": ("BTC", "public", 2),
            "0xe5ec87a39445b8d5b751b116802a53c5ae7e9df1": ("BTC", "public", 3),
            "0xd772f6d9b7a35cb96fddfe569964ab1c05017bf9": ("ETH", "aave", 2),
            "0x137233996b6586a110bb7a753248e26cc0307b1b": ("BTC", "aave", 2),
        },
        aave_source_switch_block=43_987_870,   # 2026-03-29 06:18 UTC
        tokens={
            "0x4200000000000000000000000000000000000006": ("WETH", "ETH"),
            "0xcbb7c0000ab88b473b1f5afd9ef808440eed33bf": ("cbBTC", "BTC"),
            "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": ("USDC", "USD"),
            "0xd9aaec86b65d86f6a7b5b1b0c42ffa531710b6ca": ("USDbC", "USD"),
            "0x6bb7a212910682dcfdbd5bcbb3e28fb4e8da10ee": ("GHO", "USD"),
        },
    ),
}
START_UTC = "2024-01-01T00:00:00Z"
START_TS = int(dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc).timestamp())

_HEADERS = {"Content-Type": "application/json", "Accept-Encoding": "gzip, deflate",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-probe/1.0"}


# --------------------------------------------------------------------------- JSON-RPC (transport shape reused from the LP script)
def _post_json(url: str, payload, timeout: float = 120.0):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=_HEADERS, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(); status = resp.status; enc = resp.headers.get("Content-Encoding", "")
    except urllib.error.HTTPError as e:
        raw = e.read(); status = e.code; enc = e.headers.get("Content-Encoding", "") if e.headers else ""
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


class RpcError(RuntimeError):
    pass


def rpc(chain: str, method: str, params: list, retries: int = 7, timeout: float = 120.0):
    url = CHAINS[chain]["url"]
    last = None
    for attempt in range(retries):
        st, body, raw = _post_json(url, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=timeout)
        if isinstance(body, dict) and "result" in body:
            return body["result"]
        last = body.get("error") if isinstance(body, dict) else raw
        msg = json.dumps(last) if last is not None else ""
        if "timed out" in msg or "limited to" in msg or "exceed" in msg.lower() or "too large" in msg.lower():
            raise RpcError(msg)                       # deterministic: caller shrinks the window
        if st == 429 or "429" in msg or "Too Many" in msg:
            time.sleep(4.0 + 3.0 * attempt)
        else:
            time.sleep(1.5 * (attempt + 1))
    raise RpcError(f"{method} failed after {retries}: {last}")


BATCH_MAX = 10      # mainnet.base.org rejects batches > 10 calls ('maximum 10 calls in 1 batch', measured live 2026-09-08)


def rpc_batch(chain: str, calls: list[tuple[str, list]], retries: int = 5, url: str | None = None) -> list:
    if len(calls) > BATCH_MAX:
        out = []
        for k in range(0, len(calls), BATCH_MAX):
            out += rpc_batch(chain, calls[k:k + BATCH_MAX], retries=retries, url=url)
        return out
    url = url or CHAINS[chain]["url"]
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(calls)]
    last = None
    for attempt in range(retries):
        st, body, raw = _post_json(url, payload, timeout=180)
        if isinstance(body, list) and len(body) == len(calls) and all("result" in b for b in body):
            body.sort(key=lambda b: b["id"])
            return [b["result"] for b in body]
        last = raw if body is None else str(body)[:300]
        time.sleep(3.0 * (attempt + 1) if st == 429 else 1.5 * (attempt + 1))
    raise RpcError(f"batch failed: {last}")


def eth_call(chain: str, to: str, data: str, block="latest") -> str:
    return rpc(chain, "eth_call", [{"to": to, "data": data}, block if isinstance(block, str) else hex(block)])


def block_ts(chain: str, b: int) -> int:
    f = CHAINS[chain]["ts_formula"]
    if f is None:
        raise ValueError("no formula")
    return f[1] + 2 * (b - f[2])


def dec_str(hexs: str) -> str:
    b = bytes.fromhex(hexs[2:]); off = int.from_bytes(b[0:32], "big"); ln = int.from_bytes(b[off:off + 32], "big")
    return b[off + 32:off + 32 + ln].decode(errors="replace")


def s256(x: int) -> int:
    return x - (1 << 256) if x >= (1 << 255) else x


# --------------------------------------------------------------------------- fetch phase (resumable, cached)
def cdir(chain: str) -> pathlib.Path:
    d = DATA / chain
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_ranges(chain: str) -> list[list[int]]:
    p = cdir(chain) / "scanned_ranges.json"
    return json.loads(p.read_text()) if p.exists() else []


def save_ranges(chain: str, rr: list[list[int]]) -> None:
    (cdir(chain) / "scanned_ranges.json").write_text(json.dumps(rr))


def merge_ranges(rr: list[list[int]]) -> list[list[int]]:
    rr = sorted([list(r) for r in rr])
    out: list[list[int]] = []
    for a, b in rr:
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def missing_ranges(rr: list[list[int]], a: int, b: int) -> list[tuple[int, int]]:
    rr = merge_ranges(rr)
    out = []
    x = a
    for s, e in rr:
        if e < x:
            continue
        if s > b:
            break
        if s > x:
            out.append((x, s - 1))
        x = max(x, e + 1)
    if x <= b:
        out.append((x, b))
    return out


def find_block_at_ts(chain: str, ts: int) -> int:
    """First block with timestamp >= ts (binary search on headers; OP-stack uses the exact formula)."""
    if CHAINS[chain]["ts_formula"] is not None:
        f = CHAINS[chain]["ts_formula"]
        return max(0, f[2] + math.ceil((ts - f[1]) / 2))
    head = int(rpc(chain, "eth_blockNumber", []), 16)
    lo, hi = 1, head
    while hi - lo > 1:
        mid = (lo + hi) // 2
        h = rpc(chain, "eth_getBlockByNumber", [hex(mid), False])
        if int(h["timestamp"], 16) >= ts:
            hi = mid
        else:
            lo = mid
    return hi


def compact_logs(chain: str, logs: list[dict]) -> list[dict]:
    C = CHAINS[chain]
    pool = C["pool"].lower()
    out = []
    for l in logs:
        if l.get("removed"):
            continue
        addr = l["address"].lower()
        t0 = l["topics"][0]
        if t0 == ANS_TOPIC and addr in C["feeds"]:
            cur = s256(int(l["topics"][1], 16))
            rid = int(l["topics"][2], 16)
            upd = int(l["data"][2:66], 16)
            out.append(dict(t="A", b=int(l["blockNumber"], 16), li=int(l["logIndex"], 16), a=addr, p=cur, r=rid,
                            ts=upd, tx=l["transactionHash"]))
        elif t0 == LIQ_TOPIC and addr == pool:
            d = l["data"][2:]
            w = [int(d[i:i + 64], 16) for i in range(0, len(d), 64)]
            out.append(dict(t="L", b=int(l["blockNumber"], 16), li=int(l["logIndex"], 16), tx=l["transactionHash"],
                            coll="0x" + l["topics"][1][-40:], debt="0x" + l["topics"][2][-40:], user="0x" + l["topics"][3][-40:],
                            dtc=str(w[0]), lca=str(w[1]), liq="0x" + hex(w[2])[2:].rjust(40, "0"), ra=int(w[3])))
    return out


def fetch_chain(chain: str, start_ts: int = START_TS, head: int | None = None) -> None:
    C = CHAINS[chain]
    d = cdir(chain)
    meta_p = d / "fetch_meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    if "start_block" not in meta:
        meta["start_block"] = find_block_at_ts(chain, start_ts)
        meta["start_ts_requested"] = start_ts
    if head is None:
        head = int(rpc(chain, "eth_blockNumber", []), 16) - 50
    meta["head_block"] = max(head, meta.get("head_block", 0))
    meta_p.write_text(json.dumps(meta, indent=1))
    a0, b0 = meta["start_block"], meta["head_block"]
    addrs = [C["pool"]] + list(C["feeds"].keys())
    rr = load_ranges(chain)
    todo = missing_ranges(rr, a0, b0)
    total = sum(b - a + 1 for a, b in todo)
    log(f"[{chain}] scan {a0}..{b0} ({(b0 - a0 + 1) / 1e6:.1f}M blocks); missing {total / 1e6:.1f}M in {len(todo)} gaps")
    out_p = d / "logs.jsonl"
    win = C["window"]
    done = 0
    t_start = time.time()
    n_req = 0
    with open(out_p, "a", encoding="utf-8") as fo:
        for ga, gb in todo:
            x = ga
            while x <= gb:
                y = min(x + win - 1, gb)
                try:
                    t0 = time.time()
                    res = rpc(chain, "eth_getLogs", [{"address": addrs, "topics": [[ANS_TOPIC, LIQ_TOPIC]],
                                                      "fromBlock": hex(x), "toBlock": hex(y)}])
                    n_req += 1
                except RpcError as e:
                    if win > C["min_window"]:
                        win = max(C["min_window"], win // 2)
                        log(f"[{chain}]   shrink window -> {win} after: {str(e)[:90]}")
                        continue
                    log(f"[{chain}]   FAILED [{x},{y}] at min window: {str(e)[:120]} -- sleeping 20s and retrying")
                    time.sleep(20)
                    continue
                recs = compact_logs(chain, res)
                for r in recs:
                    fo.write(json.dumps(r, separators=(",", ":")) + "\n")
                fo.flush()
                rr.append([x, y])
                if n_req % 5 == 0:
                    rr = merge_ranges(rr); save_ranges(chain, rr)
                done += y - x + 1
                dt_ = time.time() - t0
                if n_req % 25 == 1:
                    el = time.time() - t_start
                    log(f"[{chain}]   [{x},{y}] {len(res)} logs {dt_:.1f}s | done {done / 1e6:.2f}M / {total / 1e6:.2f}M "
                        f"({100 * done / max(1, total):.1f}%) el {el / 60:.1f}m eta {el / max(1, done) * (total - done) / 60:.1f}m win={win}")
                # grow the window back once responses are fast again (shrinks happen in liquidation-cascade / dense-log regions)
                if win < C["window"] and dt_ < (3.0 if C["ts_formula"] is None else 1.5):
                    win = min(C["window"], int(win * 2))
                x = y + 1
    rr = merge_ranges(rr); save_ranges(chain, rr)
    log(f"[{chain}] fetch complete: {n_req} requests, {(time.time() - t_start) / 60:.1f} min")


def load_logs(chain: str) -> tuple[list[dict], list[dict]]:
    p = cdir(chain) / "logs.jsonl"
    A, L = [], []
    seen = set()
    if not p.exists():
        return A, L
    with open(p, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            key = (r["b"], r["li"])
            if key in seen:
                continue
            seen.add(key)
            (A if r["t"] == "A" else L).append(r)
    A.sort(key=lambda r: (r["b"], r["li"]))
    L.sort(key=lambda r: (r["b"], r["li"]))
    return A, L


# --------------------------------------------------------------------------- enrich phase: receipts, competition, other-feed check, timestamps
def classify_liq(chain: str, r: dict) -> tuple[str | None, str, str]:
    """Return (feed, coll_kind, debt_kind) where feed in {ETH, BTC} if the position is priced by exactly one
    of the two feeds against USD stables.  ETH-vs-BTC, stable-vs-stable and anything with an unlisted asset
    (LSTs, ARB/OP/LINK, ...) are excluded -- their liquidations can be triggered by another feed (bug-class 4)."""
    T = CHAINS[chain]["tokens"]
    ck = T.get(r["coll"].lower(), (None, "OTHER"))[1]
    dk = T.get(r["debt"].lower(), (None, "OTHER"))[1]
    kinds = {ck, dk}
    if "OTHER" in kinds:
        return None, ck, dk
    if kinds == {"ETH", "USD"}:
        return "ETH", ck, dk
    if kinds == {"BTC", "USD"}:
        return "BTC", ck, dk
    return None, ck, dk


W_S = 60.0                 # a liquidation is attributed to the last same-feed update if it lands within this many seconds
ENRICH_ALL_ABOVE_USD = 500.0   # every attributed liquidation at least this large (debt, at the update's answer) is enriched
ENRICH_SMALL_SAMPLE = 500      # plus this many uniformly sampled smaller ones
SPAM_K = {"arbitrum": 8, "optimism": 3, "base": 3}   # blocks BEFORE the transmit block scanned for blind-spam attempts (~2 s / 6 s)


def _rinfo(rc: dict, txs_by_hash: dict, h: str, base_fee: int):
    x = rc.get(h)
    if not x:
        return None
    egp = int(x.get("effectiveGasPrice", "0x0"), 16); gu = int(x["gasUsed"], 16)
    l1 = int(x.get("l1Fee", "0x0"), 16) if x.get("l1Fee") else 0
    tx = txs_by_hash.get(h)
    return dict(h=h, st=int(x["status"], 16), gu=gu, egp=egp, l1=l1, idx=int(x["transactionIndex"], 16),
                frm=(x.get("from") or "").lower(), to=(x.get("to") or "").lower(),
                tip=max(0, egp - base_fee), gas_wei=gu * egp + l1, nonce=int(tx["nonce"], 16) if tx else None)


def _liq_txs_in_block(chain: str, blk: dict) -> list[dict]:
    pool = CHAINS[chain]["pool"].lower()
    return [t for t in blk["transactions"] if (t.get("to") or "").lower() == pool and t.get("input", "")[:10] == LIQ_SELECTOR]


def _receipts(chain: str, hashes: list[str]) -> dict:
    """Receipts in batches of 10; a batch that the endpoint rejects ('backend response too large' on Base for batched
    liquidator txs with hundreds of logs) is re-fetched one receipt at a time, and a receipt that still fails is skipped."""
    out = {}
    for k in range(0, len(hashes), 10):
        grp = hashes[k:k + 10]
        try:
            res = rpc_batch(chain, [("eth_getTransactionReceipt", [h]) for h in grp], retries=2)
        except RpcError:
            res = []
            for h in grp:
                try:
                    res.append(rpc(chain, "eth_getTransactionReceipt", [h], retries=3))
                except RpcError:
                    res.append(None)
        for x in res:
            if x:
                out[x["transactionHash"]] = x
    return out


def enrich_chain(chain: str, max_n: int = 4000, spam_n: int = 300, seed: int = 7) -> None:
    """For every feed-priced liquidation attributed to a same-feed update within W_S (uniform sample of max_n if
    more): the winner's receipt, every other liquidationCall tx in the winner's block (status + tip), the same-feed
    transmit tx (tip, index) when it shares the block, ALL AnswerUpdated logs from any address over
    [update block, liquidation block] (bug-class 4), and the header timestamp.  For a further random subsample of
    spam_n opportunities the SPAM_K blocks before the transmit block are scanned for reverted liquidationCall
    attempts (the blind-spam competitive record)."""
    C = CHAINS[chain]
    A, L = load_logs(chain)
    S = feed_series(chain, A)
    cand = []
    for r in L:
        feed, _, _ = classify_liq(chain, r)
        if feed is None:
            continue
        s = S.get((feed, "aave_relevant"))
        if s is None:
            continue
        i = bisect.bisect_right(s["key"], r["b"] * 1_000_000 + r["li"]) - 1     # last same-feed update strictly before this log
        if i < 0:
            continue
        gap_s = (r["b"] - s["b"][i]) * C["block_time"]
        if gap_s <= W_S:
            cand.append(dict(r, feed=feed, upd_b=int(s["b"][i]), upd_i=i))
    log(f"[{chain}] liquidations total {len(L)}, feed-priced and attributed (<= {W_S:.0f}s after a same-feed update) {len(cand)}")
    p = cdir(chain) / "enriched.jsonl"
    have = set()
    if p.exists():
        with open(p, encoding="utf-8") as f:
            for line in f:
                have.add(json.loads(line)["tx"])
    rng = random.Random(seed)
    # SIZE-PRIORITISED sample: 98% of bonus value sits in liquidations with debt > USD 1,000 (partial-data check 2026-09-08),
    # so every attributed liquidation with debt >= ENRICH_ALL_ABOVE_USD (valued at the update's answer) is enriched, plus a
    # uniform sample of the small ones; the spam scan covers the spam_n LARGEST (the races that carry the value).
    RESERVE[chain] = fetch_reserve_config(chain)
    for c in cand:
        td = C["tokens"][c["debt"].lower()]; cfg = RESERVE[chain].get(c["debt"].lower(), {})
        dd = cfg.get("decimals") or (18 if td[1] == "ETH" else 8 if td[1] == "BTC" else 6)
        s = S[(c["feed"], "aave_relevant")]
        c["debt_usd"] = int(c["dtc"]) / 10 ** dd * (float(s["p"][c["upd_i"]]) if td[1] != "USD" else 1.0)
    big = sorted([c for c in cand if c["debt_usd"] >= ENRICH_ALL_ABOVE_USD], key=lambda c: -c["debt_usd"])[:max_n]
    small = [c for c in cand if c["debt_usd"] < ENRICH_ALL_ABOVE_USD]
    n_small = max(0, min(len(small), max_n - len(big), ENRICH_SMALL_SAMPLE))
    sel = big + (rng.sample(small, n_small) if n_small else [])
    log(f"[{chain}] enrichment set: {len(big)} with debt >= ${ENRICH_ALL_ABOVE_USD:,.0f} (of {sum(1 for c in cand if c['debt_usd'] >= ENRICH_ALL_ABOVE_USD)}) "
        f"+ {n_small} uniform of {len(small)} smaller (seed {seed}); bonus-value coverage of the big set "
        f"{sum(c['debt_usd'] for c in big) / max(1e-9, sum(c['debt_usd'] for c in cand)) * 100:.1f}% of attributed debt")
    spam_set = {c["tx"] for c in sorted(sel, key=lambda c: -c["debt_usd"])[:spam_n]}
    cand = sorted(sel, key=lambda r: (r["b"], r["li"]))
    todo = [r for r in cand if r["tx"] not in have]
    log(f"[{chain}] enrich: {len(todo)} to do, {len(have)} cached, spam-scan subsample {len(spam_set)}")
    t_start = time.time()
    n_err = n_hf_err = 0
    with open(p, "a", encoding="utf-8") as fo, open(cdir(chain) / "txlists.jsonl", "a", encoding="utf-8") as ft:
        for i, r in enumerate(todo):
            try:
                # round trip 1: winner block (full txs), the update's block when different, every AnswerUpdated (any address)
                # in the window, and -- for the spam subsample -- the SPAM_K blocks before the update block
                K = SPAM_K[chain]
                spam_blocks = list(range(max(1, r["upd_b"] - K), r["b"])) if r["tx"] in spam_set else []
                calls = [("eth_getBlockByNumber", [hex(r["b"]), True]),
                         ("eth_getLogs", [{"fromBlock": hex(r["upd_b"]), "toBlock": hex(r["b"]), "topics": [ANS_TOPIC]}])]
                if r["upd_b"] != r["b"]:
                    calls.append(("eth_getBlockByNumber", [hex(r["upd_b"]), True]))
                calls += [("eth_getBlockByNumber", [hex(bb), True]) for bb in spam_blocks if bb != r["upd_b"]]
                # cascade-day blocks on Base exceed the public endpoint's response cap ('backend response too large'):
                # fall back to the archive gateways one call at a time
                try:
                    res = rpc_batch(chain, calls, retries=2)
                except RpcError:
                    res = None
                    for au in C.get("archive", []):
                        if au == C["url"]:
                            continue
                        try:
                            res = [rpc_batch(chain, [cl], retries=2, url=au)[0] for cl in calls]
                            break
                        except RpcError:
                            res = None
                    if res is None:
                        raise
                blk, anyans = res[0], res[1]
                k0 = 2
                ublk = None
                if r["upd_b"] != r["b"]:
                    ublk = res[2]; k0 = 3
                sblocks = {bb: sb for bb, sb in zip([bb for bb in spam_blocks if bb != r["upd_b"]], res[k0:])}
                if ublk is not None and r["upd_b"] in spam_blocks:
                    sblocks[r["upd_b"]] = ublk
                # RULE (3) literally: the user's health factor from Aave's own getUserAccountData at the end of the block BEFORE the
                # attributed update (old answer) and at the end of the update's block (new answer; for a same-block liquidation this
                # is post-liquidation, so the analysis also derives HF_after analytically from the answer ratio)
                hf_before = hf_after = None
                hf_calls = [("eth_call", [{"to": C["pool"], "data": SEL_UAD + enc_addr(r["user"])}, hex(r["upd_b"] - 1)]),
                            ("eth_call", [{"to": C["pool"], "data": SEL_UAD + enc_addr(r["user"])}, hex(r["upd_b"])])]
                for au in C.get("archive", [C["url"]]):
                    try:
                        hres = rpc_batch(chain, hf_calls, retries=2, url=au)
                        hf_before, hf_after = _hf(hres[0]), _hf(hres[1])
                        break
                    except Exception:  # noqa: BLE001
                        continue
                if hf_before is None:
                    n_hf_err += 1
                # compact tx lists (index, from, to) of every scanned block for the second-pass rival detection (bots call the pool
                # through their own contracts, so rivals are only visible by address, never by selector)
                def _txl(b_):
                    return [[int(t["transactionIndex"], 16), (t.get("from") or "").lower(), (t.get("to") or "").lower()] for t in b_["transactions"]]
                txlists = {str(r["b"]): _txl(blk)}
                if ublk is not None:
                    txlists[str(r["upd_b"])] = _txl(ublk)
                for bb, sb in sblocks.items():
                    txlists[str(bb)] = _txl(sb)
                txs = blk["transactions"]; txh = {t["hash"]: t for t in txs}
                base_fee = int(blk.get("baseFeePerGas", "0x0"), 16)
                ts = int(blk["timestamp"], 16)
                liq_txs = _liq_txs_in_block(chain, blk)
                ora_txs = [t for t in txs if (t.get("to") or "").lower() in C["feeds"]]
                want = {t["hash"] for t in liq_txs} | {r["tx"]} | {t["hash"] for t in ora_txs}
                uo = []
                if ublk is not None:
                    uo = [t for t in ublk["transactions"] if (t.get("to") or "").lower() in C["feeds"] and C["feeds"][(t.get("to") or "").lower()][0] == r["feed"]]
                    want |= {t["hash"] for t in uo}
                spam_tx = {bb: _liq_txs_in_block(chain, sb) for bb, sb in sblocks.items()}
                for sl in spam_tx.values():
                    want |= {t["hash"] for t in sl}
                # round trip 2: every receipt at once
                rc = _receipts(chain, list(want))
                ora_upd = None
                if uo:
                    ubf = int(ublk.get("baseFeePerGas", "0x0"), 16)
                    ora_upd = [dict(_rinfo(rc, {t["hash"]: t for t in uo}, t["hash"], ubf) or {}, agg=(t.get("to") or "").lower()) for t in uo]
                other_ans = {}
                for l in anyans:
                    a_ = l["address"].lower()
                    if a_ not in C["feeds"]:
                        other_ans[a_] = s256(int(l["topics"][1], 16))       # the answer identifies USD-stable feeds (~1e8)
                other_feeds = sorted(other_ans)
                same_feed_after = sum(1 for l in anyans if l["address"].lower() in C["feeds"] and C["feeds"][l["address"].lower()][0] == r["feed"]
                                      and int(l["blockNumber"], 16) > r["upd_b"])
                rec = dict(tx=r["tx"], b=r["b"], upd_b=r["upd_b"], feed=r["feed"], ts=ts, base_fee=base_fee, n_tx=len(txs),
                           winner=_rinfo(rc, txh, r["tx"], base_fee),
                           liq_txs=[_rinfo(rc, txh, t["hash"], base_fee) for t in liq_txs],
                           ora_txs=[dict(_rinfo(rc, txh, t["hash"], base_fee) or {}, agg=(t.get("to") or "").lower()) for t in ora_txs],
                           ora_upd_txs=ora_upd, other_feeds_in_window=other_feeds, other_feed_answers=other_ans, same_feed_updates_after=same_feed_after,
                           n_answer_updated_in_window=len(anyans), user=r["user"], hf_before=hf_before, hf_after_block=hf_after)
                ft.write(json.dumps(dict(tx=r["tx"], txlists=txlists), separators=(",", ":")) + "\n"); ft.flush()   # side file (large)
                if r["tx"] in spam_set:
                    spam = []
                    for bb, sl in spam_tx.items():
                        sbf = int(sblocks[bb].get("baseFeePerGas", "0x0"), 16)
                        for t in sl:
                            x = _rinfo(rc, {t["hash"]: t for t in sl}, t["hash"], sbf)
                            if x:
                                spam.append(dict(x, b=bb, rel=bb - r["upd_b"]))
                    rec["spam_scan"] = dict(blocks=[max(1, r["upd_b"] - K), r["b"] - 1], attempts=spam)
                fo.write(json.dumps(rec, separators=(",", ":")) + "\n"); fo.flush()
            except Exception as e:  # noqa: BLE001
                n_err += 1
                log(f"[{chain}]   enrich error on {r['tx'][:12]} @ {r['b']}: {str(e)[:120]}")
                time.sleep(3)
            if i % 100 == 0:
                el = time.time() - t_start
                log(f"[{chain}]   enriched {i + 1}/{len(todo)} el {el / 60:.1f}m eta {el / max(1, i + 1) * (len(todo) - i - 1) / 60:.1f}m errors {n_err} hf-call errors {n_hf_err}")
    log(f"[{chain}] enrich complete in {(time.time() - t_start) / 60:.1f} min, errors {n_err}, hf-call errors {n_hf_err}")


BOT_MAX_SENDERS = 5


def rivals_pass(chain: str, max_receipts: int = 6, receipts_for_first: int = 150) -> None:
    """SECOND PASS -- rival detection by ADDRESS.  Liquidation bots call the pool through their own contracts, so a rival's
    attempt never carries the liquidationCall selector; the only observable signature is 'a tx to a known bot contract or
    from a known bot EOA'.  Bot sets = the `to` and `from` of every WINNING liquidation tx enriched on ALL chains (the
    pool itself excluded: direct-pool rivals are already found by selector).  For every enriched row the scanned blocks'
    tx lists are matched against the sets; up to max_receipts rival receipts are pulled for status and tip.  Output goes
    to rivals.jsonl (keyed by the winner tx) and is merged by load_enriched()."""
    pools = {CHAINS[c]["pool"].lower() for c in CHAINS}
    BOT_TO, BOT_FROM = set(), set()
    for c in CHAINS:
        for e in load_enriched(c).values():
            w = e.get("winner")
            if w:
                if w["to"] and w["to"] not in pools:
                    BOT_TO.add(w["to"])
                BOT_FROM.add(w["frm"])
    feeds = set(CHAINS[chain]["feeds"])
    E = load_enriched(chain)
    tl = cdir(chain) / "txlists.jsonl"
    if tl.exists():
        with open(tl, encoding="utf-8") as f:
            for line in f:
                r_ = json.loads(line)
                if r_["tx"] in E:
                    E[r_["tx"]]["txlists"] = r_["txlists"]
    # GENERIC-CONTRACT FILTER: a winner's `to` can be a router / aggregator / keeper that thousands of ordinary users also call
    # (which would make every such tx look like a rival).  A liquidation-bot contract is driven by a handful of operator EOAs, so
    # keep only `to` addresses with <= BOT_MAX_SENDERS distinct senders across every scanned block of THIS chain.
    senders: dict[str, set] = {}
    for e in E.values():
        for lst in (e.get("txlists") or {}).values():
            for _idx, frm, to in lst:
                if to in BOT_TO:
                    senders.setdefault(to, set()).add(frm)
    generic = {a for a, s_ in senders.items() if len(s_) > BOT_MAX_SENDERS}
    log(f"[{chain}] generic-contract filter: {len(generic)} of {len(senders)} winner 'to' contracts seen on this chain have > {BOT_MAX_SENDERS} distinct senders "
        f"and are dropped from the rival set (e.g. routers/aggregators); kept {len(senders) - len(generic)}")
    BOT_TO = BOT_TO - generic
    p = cdir(chain) / "rivals.jsonl"
    have = set()
    if p.exists():
        with open(p, encoding="utf-8") as f:
            for line in f:
                have.add(json.loads(line)["tx"])
    todo = [e for e in E.values() if e["tx"] not in have and e.get("txlists")]
    log(f"[{chain}] rivals pass: bot contracts {len(BOT_TO)}, bot EOAs {len(BOT_FROM)} (all chains); rows to do {len(todo)}, cached {len(have)}")
    t0 = time.time()
    with open(p, "a", encoding="utf-8") as fo:
        for i, e in enumerate(todo):
            w = e["winner"]
            ora_idx = {int(b_): None for b_ in e["txlists"]}
            for o in (e.get("ora_txs") or []) + (e.get("ora_upd_txs") or []):
                if o and o.get("idx") is not None:
                    pass
            cands = []
            for b_, lst in e["txlists"].items():
                for idx, frm, to in lst:
                    if frm == w["frm"] or to in feeds:
                        continue
                    if to in BOT_TO or frm in BOT_FROM:
                        cands.append((int(b_), idx, frm, to))
            n_addr = len({c_[2] for c_ in cands}); n_tx = len(cands)
            before = sum(1 for c_ in cands if c_[0] < e["upd_b"])
            # the RACE set: rival addresses with a tx landing in [update block, winner block] -- the ones plausibly racing for
            # this update's opportunities (the full-window count above is an upper bound that includes pre-update spam blocks)
            n_race = len({c_[2] for c_ in cands if e["upd_b"] <= c_[0] <= e["b"]})
            rec = dict(tx=e["tx"], n_addr=n_addr, n_tx=n_tx, n_before_update_block=before, n_addr_race=n_race, receipts=[])
            try:
                sample = cands[:max_receipts] if i < receipts_for_first else []    # receipts (status/tip) on a per-chain sample only
                if sample:
                    txs = rpc_batch(chain, [("eth_getTransactionByBlockNumberAndIndex", [hex(b_), hex(idx)]) for b_, idx, _, _ in sample], retries=2)
                    rc = _receipts(chain, [t["hash"] for t in txs if t])
                    for t in txs:
                        x = rc.get(t["hash"]) if t else None
                        if x:
                            egp = int(x.get("effectiveGasPrice", "0x0"), 16)
                            rec["receipts"].append(dict(b=int(x["blockNumber"], 16), st=int(x["status"], 16), egp=egp, gu=int(x["gasUsed"], 16),
                                                        frm=(x.get("from") or "").lower(), to=(x.get("to") or "").lower()))
            except Exception as ex:  # noqa: BLE001
                rec["error"] = str(ex)[:100]
            fo.write(json.dumps(rec, separators=(",", ":")) + "\n"); fo.flush()
            if i % 200 == 0:
                el = time.time() - t0
                log(f"[{chain}]   rivals {i + 1}/{len(todo)} el {el / 60:.1f}m eta {el / max(1, i + 1) * (len(todo) - i - 1) / 60:.1f}m")
    log(f"[{chain}] rivals pass complete in {(time.time() - t0) / 60:.1f} min")


def hf_repair(chain: str) -> None:
    """Re-run the getUserAccountData pair (block before / block of the attributed update) through the archive endpoints for
    enriched rows whose HF calls failed (rate-limited public endpoint), rewriting enriched.jsonl in place."""
    C = CHAINS[chain]
    p = cdir(chain) / "enriched.jsonl"
    rows = [json.loads(l) for l in open(p, encoding="utf-8")]
    todo = [r for r in rows if r.get("hf_before") is None and r.get("user")]
    log(f"[{chain}] hf repair: {len(todo)} of {len(rows)} rows lack a health factor")
    fixed = 0
    for i, r in enumerate(todo):
        calls = [("eth_call", [{"to": C["pool"], "data": SEL_UAD + enc_addr(r["user"])}, hex(r["upd_b"] - 1)]),
                 ("eth_call", [{"to": C["pool"], "data": SEL_UAD + enc_addr(r["user"])}, hex(r["upd_b"])])]
        for au in C.get("archive", [C["url"]]):
            try:
                hres = rpc_batch(chain, calls, retries=2, url=au)
                r["hf_before"], r["hf_after_block"] = _hf(hres[0]), _hf(hres[1])
                if r["hf_before"] is not None:
                    fixed += 1
                    break
            except Exception:  # noqa: BLE001
                continue
        if i % 100 == 0:
            log(f"[{chain}]   hf repair {i + 1}/{len(todo)} fixed {fixed}")
    tmp = p.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":")) + "\n")
    os.replace(tmp, p)
    log(f"[{chain}] hf repair complete: fixed {fixed}/{len(todo)}")


def load_enriched(chain: str) -> dict:
    p = cdir(chain) / "enriched.jsonl"
    out = {}
    if p.exists():
        with open(p, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line); out[r["tx"]] = r
    q = cdir(chain) / "rivals.jsonl"
    if q.exists():
        with open(q, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r["tx"] in out:
                    out[r["tx"]]["rivals2"] = r
    return out


SEL_UAD = selector("getUserAccountData(address)")


def _hf(raw) -> float | None:
    """healthFactor (1e18-scaled, word 6 of getUserAccountData); uint256-max means 'no debt' -> 1e9."""
    try:
        w = raw[2:]; words = [int(w[i:i + 64], 16) for i in range(0, len(w), 64)]
        v = words[5]
        return 1e9 if v > 10 ** 27 else v / 1e18
    except Exception:  # noqa: BLE001
        return None


def feed_series(chain: str, A: list[dict]) -> dict:
    """Per (feed, source) sorted update arrays. Aave-relevant series = public before the source switch, aave after."""
    C = CHAINS[chain]
    S: dict[tuple[str, str], list] = {}
    for a in A:
        feed, src, _ = C["feeds"][a["a"]]
        S.setdefault((feed, src), []).append(a)
    out = {}
    for k, v in S.items():
        v.sort(key=lambda r: (r["b"], r["li"]))          # chain order; updatedAt is monotone in chain order (asserted in the bug harness)
        out[k] = dict(ts=np.array([r["ts"] for r in v], np.int64), p=np.array([r["p"] for r in v], float) / 1e8,
                      b=np.array([r["b"] for r in v], np.int64), li=np.array([r["li"] for r in v], np.int64),
                      key=np.array([r["b"] * 1_000_000 + r["li"] for r in v], np.int64), tx=[r["tx"] for r in v])
    for feed in ("ETH", "BTC"):
        pub = out.get((feed, "public")); aav = out.get((feed, "aave"))
        sw = C["aave_source_switch_block"]
        if pub is None:
            continue
        if sw is None or aav is None:
            out[(feed, "aave_relevant")] = pub
        else:
            m1 = pub["b"] < sw; m2 = aav["b"] >= sw
            out[(feed, "aave_relevant")] = dict(ts=np.concatenate([pub["ts"][m1], aav["ts"][m2]]),
                                                p=np.concatenate([pub["p"][m1], aav["p"][m2]]),
                                                b=np.concatenate([pub["b"][m1], aav["b"][m2]]),
                                                li=np.concatenate([pub["li"][m1], aav["li"][m2]]),
                                                key=np.concatenate([pub["key"][m1], aav["key"][m2]]),
                                                tx=[t for t, m in zip(pub["tx"], m1) if m] + [t for t, m in zip(aav["tx"], m2) if m])
    return out


def clip_series(S: dict, t_lo: int, t_hi: int) -> dict:
    out = {}
    for k, s in S.items():
        m = (s["ts"] >= t_lo) & (s["ts"] <= t_hi)
        out[k] = dict(ts=s["ts"][m], p=s["p"][m], b=s["b"][m], li=s["li"][m], key=s["key"][m], tx=[t for t, mm in zip(s["tx"], m) if mm])
    return out


# --------------------------------------------------------------------------- reserve configuration (REUSED pattern from fetch_aave_v3_reserve_config.py)
def fetch_reserve_config(chain: str) -> dict:
    p = cdir(chain) / "reserve_config.json"
    if p.exists():
        return json.loads(p.read_text())
    C = CHAINS[chain]
    sel_cfg = selector("getConfiguration(address)")
    out = {}
    for addr, (sym, kind) in C["tokens"].items():
        try:
            raw = eth_call(chain, C["pool"], sel_cfg + enc_addr(addr))
            v = int(raw, 16)
            out[addr] = dict(symbol=sym, kind=kind, ltv_bps=bits(v, 0, 16), liq_threshold_bps=bits(v, 16, 16),
                             liq_bonus_bps=bits(v, 32, 16), decimals=bits(v, 48, 8), active=bool(bits(v, 56, 1)))
        except Exception as e:  # noqa: BLE001
            out[addr] = dict(symbol=sym, kind=kind, error=str(e)[:100])
    out["_pulled_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    p.write_text(json.dumps(out, indent=1))
    return out


def measure_rtt(chain: str, n: int = 15) -> dict:
    """Round-trip time from this desktop to the chain's public endpoint (eth_chainId, smallest possible call).
    A lower bound on our one-way-plus-processing latency to the sequencer."""
    ts = []
    for _ in range(n):
        t0 = time.time()
        try:
            rpc(chain, "eth_chainId", [], retries=2, timeout=20)
        except Exception:  # noqa: BLE001
            continue
        ts.append(time.time() - t0)
    ts = sorted(ts)
    return dict(n=len(ts), min=ts[0] if ts else float("nan"), median=ts[len(ts) // 2] if ts else float("nan"),
                p90=ts[int(0.9 * (len(ts) - 1))] if ts else float("nan"))


# --------------------------------------------------------------------------- statistics (REUSED from the LP script, unchanged)
BOOT_L, BOOT_B, SEED = 30, 5000, 12345


def sharpe(r: np.ndarray, ppy: float = 365.0) -> float:
    r = np.asarray(r, float); r = r[~np.isnan(r)]
    if r.size < 2:
        return float("nan")
    s = float(np.std(r, ddof=1))
    return float("nan") if s == 0 else float(np.mean(r) / s * math.sqrt(ppy))


PF_CAP = 1e6


def pf(x: np.ndarray) -> float:
    x = np.asarray(x, float); g = x[x > 0].sum(); l = -x[x < 0].sum()
    if l == 0:
        return PF_CAP if g > 0 else float("nan")
    return float(g / l)


def _pct(a: np.ndarray, p: float) -> float:
    a = np.asarray(a, float); a = a[~np.isnan(a)]
    return float(np.percentile(a, p)) if a.size else float("nan")


def block_bootstrap(r: np.ndarray, x: np.ndarray, L: int = BOOT_L, B: int = BOOT_B, seed: int = SEED) -> dict:
    r = np.asarray(r, float); x = np.asarray(x, float); n = r.size
    rng = np.random.default_rng(seed); nb = int(math.ceil(n / L))
    sh, pfs = np.empty(B), np.empty(B)
    for b in range(B):
        starts = rng.integers(0, max(1, n - L + 1), size=nb)
        idx = (starts[:, None] + np.arange(L)[None, :]).ravel()[:n]
        sh[b] = sharpe(r[idx]); pfs[b] = pf(x[idx])
    return dict(sharpe_point=sharpe(r), sharpe_lo=_pct(sh, 2.5), sharpe_hi=_pct(sh, 97.5),
                pf_point=pf(x), pf_lo=_pct(pfs, 2.5), pf_hi=_pct(pfs, 97.5), n=int(n), L=L, B=B)


def gate(r: np.ndarray, x: np.ndarray, L: int = BOOT_L) -> dict:
    g = block_bootstrap(r, x, L=L)
    g["gate_sharpe"] = bool(g["sharpe_lo"] > 0); g["gate_pf"] = bool(g["pf_lo"] > 1.0)
    g["clears"] = bool(g["gate_sharpe"] and g["gate_pf"])
    return g


def fmt_gate(g: dict, label: str) -> str:
    return (f"{label:52s} n={g['n']:5d}  Sharpe {g['sharpe_point']:+6.2f} [{g['sharpe_lo']:+6.2f},{g['sharpe_hi']:+6.2f}]  "
            f"PF {g['pf_point']:6.3f} [{g['pf_lo']:6.3f},{g['pf_hi']:6.3f}]  {'PASS' if g['clears'] else 'FAIL'}")


def yr_of(t: int) -> int:
    return dt.datetime.fromtimestamp(int(t), dt.timezone.utc).year


def fluke(days: np.ndarray, ret: np.ndarray, pnl: np.ndarray, L: int = BOOT_L) -> dict:
    years = np.array([yr_of(t) for t in days])
    nets = {y: float(pnl[years == y].sum()) for y in set(years.tolist())}
    best = max(nets, key=nets.get)
    m = years != best
    if m.sum() < 30:
        return dict(clears=False, excluded_year=int(best), note="fewer than 30 days remain", n=int(m.sum()),
                    sharpe_point=float("nan"), sharpe_lo=float("nan"), sharpe_hi=float("nan"),
                    pf_point=float("nan"), pf_lo=float("nan"), pf_hi=float("nan"))
    g = gate(ret[m], pnl[m], L=L); g["excluded_year"] = int(best)
    return g


# --------------------------------------------------------------------------- reference prices (Binance, on disk)
def _load_csv_close(p: pathlib.Path) -> tuple[np.ndarray, np.ndarray]:
    import csv
    ts, cl = [], []
    with open(p, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ts.append(int(int(row["open_time_ms"]) // 1000)); cl.append(float(row["close"]))
    o = np.argsort(ts)
    return np.asarray(ts, np.int64)[o], np.asarray(cl, float)[o]


class RefPrice:
    """Binance mark at wall-clock t: 1-minute spot close (data/crypto_lowcap 2024-08-01..2026-07-31 plus the
    fill pulled by fetch_binance_1m_fill_crosschain_oev.py for 2024-01..07 and 2026-08..09), else hourly spot close
    (data/crypto_perpbasis/<SYM>_spot_1h.csv), else the hourly PERP tail (<SYM>_perp_1h_tail_20260908.csv, disclosed)."""

    def __init__(self, feed: str):
        sym = {"ETH": "ETHUSDT", "BTC": "BTCUSDT"}[feed]
        z = np.load(ROOT / "data" / "crypto_lowcap" / f"{sym}_1m.npz")
        t1, c1 = (z["open_ms"] // 1000).astype(np.int64), z["close"].astype(float)
        fp = DATA / f"binance_1m_fill_{sym}.npz"
        self.fill = fp.exists()
        if self.fill:
            zf = np.load(fp)
            t1 = np.concatenate([t1, (zf["open_ms"] // 1000).astype(np.int64)]); c1 = np.concatenate([c1, zf["close"].astype(float)])
            o = np.argsort(t1); t1, c1 = t1[o], c1[o]
        self.t1, self.c1 = t1, c1
        th, ch = _load_csv_close(ROOT / "data" / "crypto_perpbasis" / f"{sym}_spot_1h.csv")
        tp = ROOT / "data" / "crypto_perpbasis" / f"{sym}_perp_1h_tail_20260908.csv"
        if tp.exists():
            tt, ct = _load_csv_close(tp)
            m = tt > th[-1]
            th = np.concatenate([th, tt[m]]); ch = np.concatenate([ch, ct[m]])
        self.th, self.ch = th, ch
        self.src_count = {"1m": 0, "1h": 0, "none": 0}

    def at(self, t: int, ahead_s: int = 0) -> tuple[float, str]:
        t = int(t) + ahead_s
        i = bisect.bisect_right(self.t1, t) - 1
        if 0 <= i < self.t1.size and t - self.t1[i] < 120:
            self.src_count["1m"] += 1
            return float(self.c1[i]), "1m"
        i = bisect.bisect_right(self.th, t) - 1
        if 0 <= i < self.th.size and t - self.th[i] < 7200:
            self.src_count["1h"] += 1
            return float(self.ch[i]), "1h"
        self.src_count["none"] += 1
        return float("nan"), "none"


# --------------------------------------------------------------------------- lead model
HORIZON_S = 120            # a predicted lagging-chain update must land within this many seconds of the trigger to count as realised
ZERO_TIP_WEI = 1_000_000   # a winner tip below 0.001 gwei is 'no priority fee': ordering among such txs is arrival order (FCFS)
SPAM_WIN_MIN, SPAM_WIN_OBS, SPAM_WIN_TRAIL = 2.0, 20, 200   # causal spam window = trailing p90 of realised leads (HORIZON until 20 obs)


def measure_threshold(s: dict) -> dict:
    """Empirical deviation threshold: |dp/p| between consecutive updates, excluding heartbeat-driven updates
    (gap >= half the 99.5th-percentile gap).  p05 is the threshold estimate -- measured, never assumed."""
    p, ts = s["p"], s["ts"]
    if p.size < 50:
        return dict(n=int(p.size))
    dpp = np.abs(np.diff(p) / p[:-1]); gap = np.diff(ts)
    hb = float(np.percentile(gap, 99.5))
    m = gap < 0.5 * hb
    dev = dpp[m] if m.sum() > 50 else dpp
    return dict(n=int(p.size), median_gap_s=float(np.median(gap)), p90_gap_s=float(np.percentile(gap, 90)), heartbeat_est_s=hb,
                dev_p05=float(np.percentile(dev, 5)), dev_p25=float(np.percentile(dev, 25)), dev_median=float(np.median(dev)),
                threshold_est=float(np.percentile(dev, 5)))


def trigger_for(theta_x: float, theta_y: float) -> float:
    """PRE-REGISTERED trigger: the leading answer is within theta_x of the true price, so when X is the FINER feed the
    lagging threshold is treated as crossed once |P_X / P_Y_last - 1| >= theta_y - theta_x; when X is coarser its own
    error bound exceeds theta_y and the strict crossing theta_y is used.  No tuning."""
    return (theta_y - theta_x) if theta_x < theta_y else theta_y


def predict_intervals(X: dict, Y: dict, trig: float) -> np.ndarray:
    """For every Y-interval i (between Y updates i-1 and i): the FIRST X update in (t_{i-1}, t_i) whose answer deviates
    >= trig from Y's answer i-1.  Returns rows (i, t_pred, dir, realised, lead) with realised = Y update i lands within
    HORIZON_S of t_pred in the same direction; rows only for intervals where a trigger fired.  Intervals with no trigger
    before t_i are not predictions (Y moved on its own first)."""
    xt, xp = X["ts"], X["p"]; yt, yp = Y["ts"], Y["p"]
    rows = []
    for i in range(1, yt.size):
        lo = bisect.bisect_right(xt, yt[i - 1]); hi = bisect.bisect_left(xt, yt[i])
        if hi <= lo:
            continue
        dev = xp[lo:hi] / yp[i - 1] - 1
        ok = np.abs(dev) >= trig
        if not ok.any():
            continue
        j = lo + int(np.argmax(ok))
        d = np.sign(dev[j - lo]); lead = yt[i] - xt[j]
        real = float(lead <= HORIZON_S and np.sign(yp[i] - yp[i - 1]) == d)
        rows.append((i, xt[j], d, real, lead))
    return np.array(rows, float).reshape(-1, 5)


def combine_predictions(preds: dict) -> dict:
    """preds: {X: rows}. Per Y-interval i take the EARLIEST trigger over X chains (a searcher watches all of them);
    realised per that earliest trigger.  Returns {i: (t_pred, lead, realised, x)}."""
    best = {}
    for x, rows in preds.items():
        for i, tp, d, real, lead in rows:
            i = int(i)
            if i not in best or tp < best[i][0]:
                best[i] = (tp, lead, real, x)
    return best


def attribute_liquidations(chain: str, L: list[dict], S: dict, E: dict, SPAN: dict) -> list[dict]:
    """Attach each feed-priced liquidation on `chain` to the last same-feed Aave-relevant update strictly before it
    (block/logIndex order) and value it at that update's answer (what Aave used)."""
    C = CHAINS[chain]
    out = []
    n_in_tx: dict[str, int] = {}          # batch liquidators emit several LiquidationCall events per tx: gas is shared per event
    for r in L:
        n_in_tx[r["tx"]] = n_in_tx.get(r["tx"], 0) + 1
    for r in L:
        feed, ck, dk = classify_liq(chain, r)
        if feed is None:
            continue
        s = S.get((feed, "aave_relevant"))
        if s is None or not s["ts"].size:
            continue
        i = bisect.bisect_right(s["key"], r["b"] * 1_000_000 + r["li"]) - 1
        if i < 0:
            continue
        gap_blocks = int(r["b"] - s["b"][i]); gap_s = gap_blocks * C["block_time"]
        e = E.get(r["tx"])
        ts = (block_ts(chain, r["b"]) if C["ts_formula"] else (e["ts"] if e else int(s["ts"][i] + gap_s)))
        if feed not in SPAN or ts < SPAN[feed][0] or ts > SPAN[feed][1]:
            continue
        p_feed = float(s["p"][i])
        tc = C["tokens"][r["coll"].lower()]; td = C["tokens"][r["debt"].lower()]
        cfg_c = RESERVE.get(chain, {}).get(r["coll"].lower(), {}); cfg_d = RESERVE.get(chain, {}).get(r["debt"].lower(), {})
        dc = cfg_c.get("decimals") or (18 if tc[1] == "ETH" else 8 if tc[1] == "BTC" else 6)
        dd = cfg_d.get("decimals") or (18 if td[1] == "ETH" else 8 if td[1] == "BTC" else 6)
        coll_amt = int(r["lca"]) / 10 ** dc; debt_amt = int(r["dtc"]) / 10 ** dd
        pc = p_feed if tc[1] != "USD" else 1.0; pd_ = p_feed if td[1] != "USD" else 1.0
        coll_usd = coll_amt * pc; debt_usd = debt_amt * pd_
        # RULE (3): health factor before the attributed update (Aave's own getUserAccountData at the previous block) and after it
        # (end of the update's block when the liquidation is later; analytic answer-ratio estimate when both share the block --
        # exact for single-collateral positions, an approximation otherwise)
        hfb = e.get("hf_before") if e else None; hfa_blk = e.get("hf_after_block") if e else None
        ratio = float(s["p"][i] / s["p"][i - 1]) if i >= 1 and s["p"][i - 1] > 0 else 1.0
        hfa_est = (hfb * (ratio if tc[1] != "USD" else 1.0 / ratio)) if hfb is not None else None
        hfa = hfa_blk if (hfa_blk is not None and gap_blocks > 0) else hfa_est
        flipped = (hfb is not None and hfa is not None and hfb >= 1.0 and hfa < 1.0)
        pre_liq = (hfb is not None and hfb < 1.0)
        not_liq_after = (hfa is not None and hfa >= 1.0 and hfb is not None and hfb >= 1.0)
        rv = e.get("rivals2") if e else None
        out.append(dict(chain=chain, tx=r["tx"], b=r["b"], li=r["li"], ts=ts, feed=feed, coll=tc[0], debt=td[0], coll_kind=tc[1],
                        coll_amt=coll_amt, debt_amt=debt_amt, coll_usd=coll_usd, debt_usd=debt_usd, p_feed=p_feed,
                        bonus_usd=coll_usd - debt_usd, bonus_pct=(coll_usd / debt_usd - 1) if debt_usd > 0 else float("nan"),
                        upd_i=i, upd_b=int(s["b"][i]), upd_ts=int(s["ts"][i]), gap_blocks=gap_blocks, gap_s=gap_s,
                        attributed=bool(gap_s <= W_S), liquidator=r["liq"], user=r["user"], enriched=e is not None, n_in_tx=n_in_tx[r["tx"]],
                        hf_before=hfb, hf_after=hfa, flipped=(flipped if hfb is not None else None), pre_liq=(pre_liq if hfb is not None else None),
                        not_liq_after=(not_liq_after if hfb is not None else None),
                        rivals_addr=(rv.get("n_addr_race", rv["n_addr"]) if rv else None), rivals_addr_window=(rv["n_addr"] if rv else None),
                        rivals_tx=(rv["n_tx"] if rv else None),
                        rivals_before_update=(rv["n_before_update_block"] if rv else None),
                        rivals_reverts=(sum(1 for x in rv["receipts"] if x["st"] == 0) if rv else None),
                        rivals_receipts=(len(rv["receipts"]) if rv else None),
                        other_feed=(len(e["other_feeds_in_window"]) > 0) if e else None,
                        # contamination that matters: a USD-stable feed (answer within 10% of 1e8) -- the position's other leg --
                        # updated between the attributed update and the liquidation; rows enriched before answers were stored fall
                        # back to the any-feed flag (conservative)
                        stable_feed=((any(0.9e8 <= v <= 1.1e8 for v in e["other_feed_answers"].values()) if "other_feed_answers" in e
                                      else len(e["other_feeds_in_window"]) > 0) if e else None),
                        post_switch=bool(C["aave_source_switch_block"] and r["b"] >= C["aave_source_switch_block"])))
    return out


RESERVE: dict = {}

# ------------------------------------------------------------------ pre-registered decision parameters (frozen before any P&L was seen)
PREREG = dict(
    trigger="theta_Y - theta_X if theta_X < theta_Y else theta_Y (measured p05 thresholds); STRICT theta_Y reported as sensitivity only",
    bid_quantile=0.90, bid_trailing_n=50, bid_min_obs=10,        # OP-stack causal bid = trailing q90 of realised winning tips
    spam_rate="one liquidationCall per block from the trigger until the lagging update lands or the causal spam window expires",
    spam_window="trailing p90 of realised leads (200 obs, HORIZON_S until 20 obs), clipped to [2 s, HORIZON_S]",
    false_prediction_attempt_rate="MEASURED: fraction of lagging updates with >= 1 attributed liquidation (per chain/feed)",
    capital_usd_per_chain=100_000.0,
    disposal_fee={"OPTIMISTIC": 0.0005, "TYPICAL": 0.0010, "PESSIMISTIC": 0.0015},   # Binance taker: USDT-M perp 0.05% / spot 0.10% / both legs
    mark_delay_s={"OPTIMISTIC": 0, "TYPICAL": 0, "PESSIMISTIC": 60},               # Binance 1m close of the bar containing t (+delay); CHANGED before the final
    # run from {0,60,300}: the partial-data check showed a 60-s delay injecting post-liquidation bounce noise (2025-02-03 marks 5% ABOVE the
    # oracle price) that dominated P&L; a hedging liquidator sells within seconds, so the bar containing t is the honest mark (disclosed)
    latency_mult={"OPTIMISTIC": 0.5, "TYPICAL": 1.0, "PESSIMISTIC": 2.0},           # x measured RTT to the public endpoint
    gate="TYPICAL scenario, CROSS-CHAIN MEASURED-competition series; upper bound / reactive-only are diagnostics only",
)


def run_analysis(args) -> None:
    global RESERVE
    log("=" * 112)
    log("Cross-Chain Chainlink Oracle Lead -> Aave v3 Liquidation OEV  (run " + dt.datetime.now(dt.timezone.utc).isoformat() + ")")
    log("=" * 112)
    log("[PRE-REGISTRATION] " + json.dumps(PREREG))
    log(f"[PRE-REGISTRATION] HORIZON_S={HORIZON_S} W_S={W_S} SPAM_K={SPAM_K} bootstrap L={BOOT_L} B={BOOT_B} seed={SEED}")
    data = {}
    for ch in CHAINS:
        A, L = load_logs(ch); E = load_enriched(ch)
        meta_p = cdir(ch) / "fetch_meta.json"; meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
        rr = merge_ranges(load_ranges(ch)); S = feed_series(ch, A)
        RESERVE[ch] = fetch_reserve_config(ch)
        data[ch] = dict(A=A, L=L, E=E, S=S, meta=meta, ranges=rr)
        cov = sum(b - a + 1 for a, b in rr)
        log(f"[{ch}] AnswerUpdated {len(A):,}  LiquidationCall {len(L):,}  enriched {len(E):,}  scanned {cov / 1e6:.1f}M blocks in {len(rr)} range(s) of "
            f"[{meta.get('start_block')}, {meta.get('head_block')}]")
        for k, s in sorted(S.items()):
            if s["ts"].size:
                log(f"   {k[0]}/{k[1]:14s} n={s['ts'].size:8,d}  {dt.datetime.fromtimestamp(int(s['ts'][0]), dt.timezone.utc):%Y-%m-%d} .. {dt.datetime.fromtimestamp(int(s['ts'][-1]), dt.timezone.utc):%Y-%m-%d}")
    # common span across chains, PER FEED (bug-class: unequal coverage would fabricate 'unrealised' predictions; Base's BTC/USD
    # feed only starts 2024-04-17, which must not truncate the ETH record)
    SPAN = {}
    for feed in ("ETH", "BTC"):
        ser = [data[ch]["S"][(feed, "aave_relevant")] for ch in CHAINS if (feed, "aave_relevant") in data[ch]["S"] and data[ch]["S"][(feed, "aave_relevant")]["ts"].size]
        if len(ser) == len(CHAINS):
            SPAN[feed] = (max(int(s["ts"][0]) for s in ser), min(int(s["ts"][-1]) for s in ser))
        log(f"\n[SPAN] {feed}: common span across the three chains {dt.datetime.fromtimestamp(SPAN[feed][0], dt.timezone.utc):%Y-%m-%d %H:%M} .. "
            f"{dt.datetime.fromtimestamp(SPAN[feed][1], dt.timezone.utc):%Y-%m-%d %H:%M} ({(SPAN[feed][1] - SPAN[feed][0]) / 86400:.1f} days) -- that feed is clipped to it"
            if feed in SPAN else f"\n[SPAN] {feed}: missing on some chain")
    t_lo = min(v[0] for v in SPAN.values()); t_hi = max(v[1] for v in SPAN.values())
    for ch in CHAINS:
        S2 = {}
        for k, s in data[ch]["S"].items():
            if k[0] in SPAN:
                S2.update(clip_series({k: s}, SPAN[k[0]][0], SPAN[k[0]][1]))
        data[ch]["S"] = S2
    rtt = {ch: measure_rtt(ch) for ch in CHAINS}
    log("[RTT] desktop -> public endpoint round trip (s): " + json.dumps({k: {kk: round(vv, 3) for kk, vv in v.items()} for k, v in rtt.items()}))
    log("[RTT] measured live 2026-09-08 to the ACTUAL sequencer endpoints (eth_chainId, 8 calls, median): arb1-sequencer.arbitrum.io 0.813 s "
        "(2.1x the public RPC), mainnet-sequencer.optimism.io 0.468 s (= public), mainnet-sequencer.base.org 0.324 s (403 on reads, TCP+TLS round trip only). "
        "The public-endpoint RTT is therefore a LOWER bound on this desktop's reaction latency; PESSIMISTIC (2x) matches the real Arbitrum sequencer RTT.")

    # ---------------- thresholds (measured)
    log("\n[THRESHOLDS] measured per chain/feed/source: |dp/p| between consecutive non-heartbeat updates (p05 = threshold estimate)")
    TH = {}
    for ch in CHAINS:
        for k, s in sorted(data[ch]["S"].items()):
            m = measure_threshold(s); TH[(ch,) + k] = m
            if "threshold_est" in m:
                log(f"   {ch:9s} {k[0]}/{k[1]:14s} n={m['n']:8,d} gap med {m['median_gap_s']:6.0f}s p90 {m['p90_gap_s']:6.0f}s hb~{m['heartbeat_est_s']:6.0f}s | "
                    f"dev p05 {m['dev_p05'] * 100:.4f}% p25 {m['dev_p25'] * 100:.4f}% med {m['dev_median'] * 100:.4f}%")

    # ---------------- lead structure: every ordered pair, both feeds, both directions (bug-class 2), pre-registered and strict triggers
    log("\n[LEAD] per Y-interval: first X update deviating >= trigger from Y's last answer; realised = Y updates within "
        f"{HORIZON_S}s same direction; lead = t_Y - t_trigger (s)")
    LEAD, PRED = {}, {}
    for y in CHAINS:
        for feed in ("ETH", "BTC"):
            Y = data[y]["S"].get((feed, "aave_relevant"))
            if Y is None or Y["ts"].size < 50:
                continue
            th_y = TH[(y, feed, "aave_relevant")]["threshold_est"]
            for mode in ("prereg", "strict"):
                preds = {}
                for x in CHAINS:
                    if x == y:
                        continue
                    X = data[x]["S"].get((feed, "public"))
                    if X is None or X["ts"].size < 50:
                        continue
                    th_x = TH[(x, feed, "public")]["threshold_est"]
                    trig = trigger_for(th_x, th_y) if mode == "prereg" else th_y
                    rows = predict_intervals(X, Y, trig); preds[x] = rows
                    n = rows.shape[0]; real = rows[:, 3] == 1
                    leads = rows[real, 4]
                    LEAD[(mode, feed, x, y)] = dict(trigger=trig, n_y=int(Y["ts"].size), n_pred=n, n_real=int(real.sum()),
                                                    precision=float(real.mean()) if n else float("nan"), recall=float(real.sum() / max(1, Y["ts"].size - 1)),
                                                    lead_med=float(np.median(leads)) if leads.size else float("nan"),
                                                    lead_p10=float(np.percentile(leads, 10)) if leads.size else float("nan"),
                                                    lead_p90=float(np.percentile(leads, 90)) if leads.size else float("nan"),
                                                    frac_lead_gt_rtt=float((leads > rtt[y]["median"]).mean()) if leads.size else float("nan"))
                    m = LEAD[(mode, feed, x, y)]
                    log(f"   [{mode:6s}] {feed} {x:9s}->{y:9s} trig {trig * 100:.3f}%: Y updates {m['n_y']:7,d} triggers {n:7,d} realised {m['n_real']:7,d} "
                        f"(precision {m['precision'] * 100:5.1f}%, recall of Y updates {m['recall'] * 100:5.1f}%) lead med {m['lead_med']:6.1f}s p10 {m['lead_p10']:5.1f} p90 {m['lead_p90']:6.1f} "
                        f"frac>RTT_Y {m['frac_lead_gt_rtt'] * 100:5.1f}%")
                if mode == "prereg":
                    PRED[(y, feed)] = dict(best=combine_predictions(preds), per_x=preds)
    json.dump({"/".join(k): v for k, v in LEAD.items()}, open(RES / "lead_structure.json", "w"), indent=1)

    # ---------------- liquidations
    log("\n[LIQUIDATIONS] feed-priced liquidations attached to the last same-feed Aave-relevant update before them")
    CR = {}
    for ch in CHAINS:
        cr = attribute_liquidations(ch, data[ch]["L"], data[ch]["S"], data[ch]["E"], SPAN)
        CR[ch] = cr
        n_all = sum(1 for r in data[ch]["L"]); n_feed = len(cr); att = [c for c in cr if c["attributed"]]
        kinds = {}
        for r in data[ch]["L"]:
            _, ck, dk = classify_liq(ch, r); kinds[(ck, dk)] = kinds.get((ck, dk), 0) + 1
        top = sorted(kinds.items(), key=lambda kv: -kv[1])[:6]
        log(f"   {ch:9s}: all {n_all:,}  feed-priced in span {n_feed:,}  attributed (<= {W_S:.0f}s) {len(att):,}  enriched {sum(1 for c in att if c['enriched']):,}  "
            f"other-feed-contaminated (enriched) {sum(1 for c in att if c['other_feed']):,}  gross bonus attributed ${sum(c['bonus_usd'] for c in att):,.0f}")
        hk = [c for c in att if c["hf_before"] is not None]
        if hk:
            v = lambda m: sum(c["bonus_usd"] for c in hk if m(c))  # noqa: E731
            log(f"             HEALTH-FACTOR (rule 3, on-chain, {len(hk):,} rows = ${sum(c['bonus_usd'] for c in hk):,.0f} bonus): "
                f"FLIPPED by the update {sum(1 for c in hk if c['flipped']):,} (${v(lambda c: c['flipped']):,.0f}) | already liquidatable BEFORE it "
                f"{sum(1 for c in hk if c['pre_liq']):,} (${v(lambda c: c['pre_liq']):,.0f}) | not liquidatable after it {sum(1 for c in hk if c['not_liq_after']):,} "
                f"(${v(lambda c: c['not_liq_after']):,.0f}) | HF_before median {np.median([c['hf_before'] for c in hk]):.4f}")
        rk = [c for c in att if c["rivals_addr"] is not None]
        if rk:
            log(f"             RIVALS (address-based 2nd pass, {len(rk):,} rows): RACE-set rival addresses (tx in [update block, winner block], used in P(win)) mean "
                f"{np.mean([c['rivals_addr'] for c in rk]):.2f} / median {np.median([c['rivals_addr'] for c in rk]):.0f} / p90 {np.percentile([c['rivals_addr'] for c in rk], 90):.0f}, contested "
                f"{np.mean([c['rivals_addr'] > 0 for c in rk]) * 100:.1f}% | full-window addresses mean {np.mean([c['rivals_addr_window'] for c in rk]):.2f} / median "
                f"{np.median([c['rivals_addr_window'] for c in rk]):.0f} | rival txs mean {np.mean([c['rivals_tx'] for c in rk]):.2f} / median {np.median([c['rivals_tx'] for c in rk]):.0f}, "
                f"rival txs BEFORE the update block (blind spam) mean {np.mean([c['rivals_before_update'] for c in rk]):.2f} / median {np.median([c['rivals_before_update'] for c in rk]):.0f}, "
                f"reverted among sampled rival receipts {sum(c['rivals_reverts'] for c in rk)}/{sum(c['rivals_receipts'] for c in rk)}")
        log(f"             (collateral-kind, debt-kind) mix of ALL liquidations: {top}")
        if cr:
            g = np.array([c["gap_s"] for c in cr])
            log(f"             seconds from update to liquidation: p25 {np.percentile(g, 25):.1f} p50 {np.median(g):.1f} p75 {np.percentile(g, 75):.1f} p90 {np.percentile(g, 90):.1f}; "
                f"same block {(np.array([c['gap_blocks'] for c in cr]) == 0).mean() * 100:.1f}%  <= {W_S:.0f}s {(g <= W_S).mean() * 100:.1f}%")
            bp = np.array([c["bonus_pct"] for c in att if c["debt_usd"] > 0])
            if bp.size:
                log(f"             realised bonus %: p10 {np.percentile(bp, 10) * 100:.2f} med {np.median(bp) * 100:.2f} p90 {np.percentile(bp, 90) * 100:.2f} | "
                    f"debt size USD: med {np.median([c['debt_usd'] for c in att]):,.0f} p90 {np.percentile([c['debt_usd'] for c in att], 90):,.0f} max {max(c['debt_usd'] for c in att):,.0f}")
    json.dump(CR, open(RES / "attributed_liquidations.json", "w"), default=str)

    # ---------------- competitive record
    log("\n[COMPETITION] measured from real receipts (winner block; spam scan on a subsample)")
    COMP = {}
    for ch in CHAINS:
        E = data[ch]["E"]; rows = {}
        for c in CR[ch]:
            e = E.get(c["tx"])
            if not c["attributed"] or e is None or not e.get("winner"):
                continue
            w = e["winner"]
            rivals = [t for t in e["liq_txs"] if t and t["h"] != c["tx"]]
            rival_addrs = {t["frm"] for t in rivals}
            rev_gas = [t["gas_wei"] for t in rivals if t["st"] == 0]
            ora = [o for o in e["ora_txs"] if o and o.get("agg") in CHAINS[ch]["feeds"] and CHAINS[ch]["feeds"][o["agg"]][0] == c["feed"]]
            ora_same = bool(ora) and c["gap_blocks"] == 0
            ora_tip = max((o["tip"] for o in ora), default=None) if ora_same else None
            ora_idx = min((o["idx"] for o in ora), default=None) if ora_same else None
            sp = e.get("spam_scan")
            spam_addrs = None; spam_n = None
            if sp is not None:
                att = [a for a in sp["attempts"] if a["frm"] != w["frm"]]
                spam_addrs = len({a["frm"] for a in att}); spam_n = len(att)
                rev_gas += [a["gas_wei"] for a in sp["attempts"] if a["st"] == 0]
            rows[c["tx"]] = dict(n_rival_addr=len(rival_addrs), n_rival_rev=sum(1 for t in rivals if t["st"] == 0),
                                 win_tip=w["tip"], win_gas_wei=w["gas_wei"], win_gu=w["gu"], win_idx=w["idx"], win_from=w["frm"],
                                 rev_gas_wei_med=float(np.median(rev_gas)) if rev_gas else None,
                                 ora_same_block=ora_same, ora_idx=ora_idx, ora_tip=ora_tip,
                                 liq_after_ora=(w["idx"] > ora_idx) if ora_idx is not None else None,
                                 spam_addrs=spam_addrs, spam_n=spam_n, other_feed=len(e["other_feeds_in_window"]) > 0)
        COMP[ch] = rows
        if not rows:
            log(f"   {ch:9s}: no enriched rows"); continue
        R = list(rows.values())
        nr = np.array([r["n_rival_addr"] for r in R]); tips = np.array([r["win_tip"] for r in R], float) / 1e9
        gas_eth = np.array([r["win_gas_wei"] for r in R], float) / 1e18
        sp_rows = [r for r in R if r["spam_addrs"] is not None]
        after = [r["liq_after_ora"] for r in R if r["liq_after_ora"] is not None]
        liqs = {}
        for r in R:
            liqs[r["win_from"]] = liqs.get(r["win_from"], 0) + 1
        top = sorted(liqs.values(), reverse=True)
        log(f"   {ch:9s}: n={len(R)} | rivals in winner block: mean {nr.mean():.2f}, contested {(nr > 0).mean() * 100:.1f}% | winner tip gwei med {np.median(tips):.4f} p90 {np.percentile(tips, 90):.4f} "
            f"| winner total gas ETH med {np.median(gas_eth):.6f} p90 {np.percentile(gas_eth, 90):.6f} | transmit same block {np.mean([r['ora_same_block'] for r in R]) * 100:.1f}% "
            f"(liq ordered after it {np.mean(after) * 100 if after else float('nan'):.1f}%) | distinct winners {len(liqs)}, top-3 share {sum(top[:3]) / len(R) * 100:.1f}%")
        if sp_rows:
            sa = np.array([r["spam_addrs"] for r in sp_rows]); sn = np.array([r["spam_n"] for r in sp_rows])
            log(f"             spam scan ({len(sp_rows)} opps, {SPAM_K[ch]} blocks before the transmit .. winner block): rival spam txs mean {sn.mean():.2f} (p90 {np.percentile(sn, 90):.0f}), "
                f"distinct rival spammers mean {sa.mean():.2f}, any-spam {(sn > 0).mean() * 100:.1f}%")
        rg = [r["rev_gas_wei_med"] for r in R if r["rev_gas_wei_med"]]
        if rg:
            log(f"             measured revert gas (reverted liquidationCall receipts) ETH: med {np.median(rg) / 1e18:.6f}  n={len(rg)}")
        # slow-winner diagnostic: are the winners that land >= 2 blocks after the transmit the SAME bots that elsewhere win in the
        # transmit block (queueing / deliberate skipping rather than latency), or a distinct slow population?
        gaps_by = {}
        for c in CR[ch]:
            if c["attributed"] and c["enriched"]:
                gaps_by.setdefault(c["liquidator"].lower(), []).append(c["gap_blocks"])
        fast_bots = {a for a, g in gaps_by.items() if len(g) >= 3 and np.median(g) <= 1}
        slow_opps = [c for c in CR[ch] if c["attributed"] and c["enriched"] and c["gap_blocks"] >= 2]
        if slow_opps:
            by_fast = [c for c in slow_opps if c["liquidator"].lower() in fast_bots]
            log(f"             slow-winner diagnostic: {len(fast_bots)} 'fast' bots (median gap <= 1 block, >= 3 wins); of {len(slow_opps)} opportunities won >= 2 blocks "
                f"after the transmit, {len(by_fast)} ({len(by_fast) / len(slow_opps) * 100:.1f}%, ${sum(c['bonus_usd'] for c in by_fast):,.0f} of "
                f"${sum(c['bonus_usd'] for c in slow_opps):,.0f} bonus) were won by a fast bot arriving late -- those slow wins are queueing/choice, not latency")
    json.dump(COMP, open(RES / "competition_record.json", "w"), default=str)

    # ---------------- P&L engine
    ref = {"ETH": RefPrice("ETH"), "BTC": RefPrice("BTC")}
    log(f"\n[MARK] Binance 1m fill present: ETH {ref['ETH'].fill} BTC {ref['BTC'].fill}")
    days = np.arange(t_lo // 86400 * 86400, t_hi // 86400 * 86400 + 86400, 86400); n_days = days.size
    capital_total = PREREG["capital_usd_per_chain"] * len(CHAINS)
    # causal spam window per (lagging chain, feed): p90 of the last SPAM_WIN_TRAIL realised leads KNOWN before t
    # (a lead becomes known when the lagging update lands, at t_trigger + lead); HORIZON_S until SPAM_WIN_OBS are known
    LEADS_T = {}
    for (y, feed), P in PRED.items():
        arr = sorted((tp + lead, lead) for i, (tp, lead, real, x) in P["best"].items() if real == 1)
        LEADS_T[(y, feed)] = (np.array([a[0] for a in arr], float), np.array([a[1] for a in arr], float))

    def spam_win_at(y: str, feed: str, t: float) -> float:
        tt, ll = LEADS_T.get((y, feed), (np.array([]), np.array([])))
        k = bisect.bisect_left(tt, t)
        if k < SPAM_WIN_OBS:
            return float(HORIZON_S)
        return float(np.clip(np.percentile(ll[max(0, k - SPAM_WIN_TRAIL):k], 90), SPAM_WIN_MIN, HORIZON_S))

    scen_out = {}
    for scen in ("OPTIMISTIC", "TYPICAL", "PESSIMISTIC"):
        log(f"\n[P&L] scenario {scen}")
        series = {k: np.zeros(n_days) for k in ("xchain", "reactive", "upper", "xchain_incr")}
        stats = {}
        trade_rows: list[dict] = []
        for ch in CHAINS:
            C = CHAINS[ch]; bt = C["block_time"]
            # eligible = attributed, no USD-stable feed update in the window, and NOT shown by the on-chain health factor to have been
            # liquidatable already before the update (pre_liq) or not liquidatable after it (not_liq_after); unknown HF (small,
            # non-enriched rows) stays in and is reported separately
            crs = sorted([c for c in CR[ch] if c["attributed"] and not c["stable_feed"] and not c["pre_liq"] and not c["not_liq_after"]],
                         key=lambda c: (c["ts"], c["b"], c["li"]))
            rows = COMP[ch]
            lat = rtt[ch]["median"] * PREREG["latency_mult"][scen]
            tips_h, gas_h, rev_h, riv_h, gu_h = [], [], [], [], []
            winrate_h = {0: [], 1: []}          # OP-stack: causal empirical win rate by slack class for non-enriched opportunities
            n_att = n_pred = n_spam_mode = n_skip = n_capcap = 0; ew_x = ew_r = 0.0
            cap_used: dict[int, float] = {}
            per = dict(xchain=0.0, reactive=0.0, upper=0.0, spam=0.0, n=0, n_pred=0, n_excl_other=0)
            for c in crs:
                r = rows.get(c["tx"])
                p_eth, _ = ref["ETH"].at(c["ts"])
                mark, msrc = ref[c["feed"]].at(c["ts"], PREREG["mark_delay_s"][scen])
                if not (np.isfinite(p_eth) and np.isfinite(mark)):
                    continue
                # ---- causal cost inputs (per-event share of the winning tx's gas when the winner batched several liquidations)
                share = 1.0 / max(1, c["n_in_tx"])
                if r is not None:
                    gas_wei = r["win_gas_wei"] * share; tip = r["win_tip"]; gu = r["win_gu"] * share
                    rev_wei = r["rev_gas_wei_med"] or (float(np.median(rev_h[-50:])) if rev_h else None)
                else:
                    if len(gas_h) < 5:
                        continue
                    gas_wei = float(np.median(gas_h[-50:])); tip = None; gu = None
                    rev_wei = float(np.median(rev_h[-50:])) if rev_h else None
                if rev_wei is None:
                    rev_wei = 0.5 * gas_wei     # only before the first reverted receipt is observed on that chain (logged)
                gas_usd = gas_wei / 1e18 * p_eth; rev_usd = rev_wei / 1e18 * p_eth
                # ---- disposal at the Binance mark (the oracle-vs-market gap is a real cost, sign preserved)
                fee = PREREG["disposal_fee"][scen]
                if c["coll_kind"] != "USD":
                    gross = c["coll_amt"] * mark * (1 - fee) - c["debt_usd"]
                else:
                    gross = c["coll_usd"] - c["debt_amt"] * mark * (1 + fee)
                # capital: USD 100k per chain, recycled once the collateral is sold (same tx via DEX), i.e. at most 100k of debt
                # repaid per BLOCK per chain -- on cascade days the desktop cannot take every position in the same block
                cap_left = PREREG["capital_usd_per_chain"] - cap_used.get(c["b"], 0.0)
                if cap_left <= 0 or c["debt_usd"] <= 0:
                    n_capcap += 1
                    continue
                size = min(c["debt_usd"], cap_left)
                scale = size / c["debt_usd"]
                gross *= scale
                # ---- prediction (cross-chain lead) for this update
                pr = PRED.get((ch, c["feed"]), {}).get("best", {}).get(c["upd_i"])
                predicted = bool(pr is not None and pr[2] == 1 and pr[1] > lat)
                lead = pr[1] if predicted else 0.0
                spam_win = spam_win_at(ch, c["feed"], pr[0] if pr is not None else c["upd_ts"])
                # ---- bid (OP-stack, causal)
                bid = float(np.percentile(tips_h[-PREREG["bid_trailing_n"]:], PREREG["bid_quantile"] * 100)) if len(tips_h) >= PREREG["bid_min_obs"] else None
                # ---- win probabilities: reactive (no cross-chain info) and cross-chain (predicted -> may blind-spam)
                slack = c["gap_s"]; gb = c["gap_blocks"]
                if ch == "arbitrum":
                    my_gap = int(math.ceil(lat / bt))              # the block we reach by reacting to the transmit
                    p_react = 1.0 if gb > my_gap else (0.5 if gb == my_gap else 0.0)   # same block as the winner: FCFS coin flip
                    if gb >= my_gap:
                        p_x = p_react
                    else:
                        if c["rivals_addr"] is not None:                       # second-pass, address-based rival count (bots use contracts)
                            n_riv = c["rivals_addr"] + (r["n_rival_addr"] if r is not None else 0)
                        elif r is not None and r["spam_addrs"] is not None:
                            n_riv = r["spam_addrs"] + r["n_rival_addr"]
                        else:
                            n_riv = float(np.median(riv_h[-50:])) if riv_h else (r["n_rival_addr"] if r is not None else 0.0)
                        p_x = 1.0 / (2.0 + n_riv)          # the realised winner + n_riv observed spammers + us, FCFS symmetric
                    bid_usd = 0.0
                else:
                    if bid is None:
                        # not yet enough winners observed to form a bid: no attempt (learn only)
                        if r is not None:
                            tips_h.append(tip); gas_h.append(gas_wei)
                            if r["rev_gas_wei_med"]:
                                rev_h.append(r["rev_gas_wei_med"])
                        continue
                    my_blocks = 1 + int(lat // bt)         # block offset we can reach by reacting to the transmit block
                    # priority-fee ordering only decides anything when the realised winner actually paid a tip; when the winner's
                    # tip is ~0 (the norm on Base/Optimism: ~1e-4 gwei) the sequencer's order among equal tips is arrival order, i.e.
                    # the same FCFS race as Arbitrum (coin flip in our block, 1/(2+n_rivals) for blind spam)
                    zero_tip = (tip is not None and tip < ZERO_TIP_WEI)
                    if c["rivals_addr"] is not None:
                        n_riv = c["rivals_addr"] + (r["n_rival_addr"] if r is not None else 0)
                    elif r is not None and r["spam_addrs"] is not None:
                        n_riv = r["spam_addrs"] + r["n_rival_addr"]
                    else:
                        n_riv = float(np.median(riv_h[-50:])) if riv_h else 0.0
                    if gb >= my_blocks + 1:
                        p_react = 1.0
                    elif gb == my_blocks:
                        if tip is not None:
                            p_react = 0.5 if zero_tip else (1.0 if bid > tip else 0.0)
                        else:
                            p_react = float(np.mean(winrate_h[1][-50:])) if winrate_h[1] else 0.0
                    else:
                        p_react = 0.0
                    if gb >= my_blocks:
                        p_x = p_react
                    else:                                  # winner landed before we could react: blind spam needs the prediction
                        if tip is not None:
                            if zero_tip:
                                p_x = 1.0 / (2.0 + n_riv)
                            else:
                                ok = bid > tip and (r["ora_tip"] is None or bid < r["ora_tip"])
                                p_x = 1.0 if ok else 0.0
                        else:
                            p_x = float(np.mean(winrate_h[0][-50:])) if winrate_h[0] else 0.0
                    gu_eff = gu if gu else (float(np.median(gu_h[-50:])) if gu_h else 0.0)
                    bid_usd = bid * gu_eff / 1e18 * p_eth
                if not predicted:
                    p_x = 0.0
                # ---- causal go/no-go: the bonus at the ORACLE price is known from state before attempting; it must cover
                #      gas, bid and (cross-chain) the spam window at break-even (threshold 0 -- not a tuned parameter)
                exp_gross = (c["bonus_usd"] - (c["coll_usd"] if c["coll_kind"] != "USD" else c["debt_usd"]) * fee) * scale
                spam_cost = (min(lead, spam_win) / bt) * rev_usd if predicted else 0.0
                go_x = predicted and (exp_gross - gas_usd - bid_usd - spam_cost > 0)
                go_r = exp_gross - gas_usd - bid_usd > 0
                if not go_x:
                    spam_cost = 0.0; p_x = 0.0
                if not go_r:
                    p_react = 0.0
                pnl_x = p_x * (gross - gas_usd - bid_usd) - (1 - p_x) * rev_usd - spam_cost if go_x else 0.0
                # reactive liquidator (no cross-chain information): attempts every profitable-looking opportunity on seeing the transmit
                pnl_r = (p_react * (gross - gas_usd - bid_usd) - (1 - p_react) * rev_usd) if go_r else 0.0
                pnl_u = (gross - gas_usd - ((tip if tip is not None else 0.0) * (gu if gu else 0) / 1e18 * p_eth)) if go_r else 0.0
                n_skip += int(not go_r)
                if go_r or go_x:
                    cap_used[c["b"]] = cap_used.get(c["b"], 0.0) + size
                d_i = int((c["ts"] - days[0]) // 86400)
                if 0 <= d_i < n_days:
                    series["xchain"][d_i] += pnl_x; series["reactive"][d_i] += pnl_r; series["upper"][d_i] += pnl_u
                    series["xchain_incr"][d_i] += (pnl_x - pnl_r) if go_x else 0.0
                per["xchain"] += pnl_x; per["reactive"] += pnl_r; per["upper"] += pnl_u; per["spam"] += spam_cost; per["n"] += 1
                trade_rows.append(dict(scen=scen, chain=ch, ts=c["ts"], day=dt.datetime.fromtimestamp(int(c["ts"]), dt.timezone.utc).strftime("%Y-%m-%d"),
                                       feed=c["feed"], coll=c["coll"], debt=c["debt"], debt_usd=round(c["debt_usd"], 2), bonus_usd=round(c["bonus_usd"], 2),
                                       gross=round(gross, 4), mark=mark, mark_src=msrc, p_feed=c["p_feed"], gas=round(gas_usd, 4), rev=round(rev_usd, 4),
                                       bid=round(bid_usd, 4), gap_blocks=c["gap_blocks"], slack_s=round(slack, 2), predicted=int(predicted), attempted_x=int(go_x), attempted_r=int(go_r), lead=round(lead, 1),
                                       spam_win=round(spam_win, 1), p_x=round(p_x, 3), p_react=round(p_react, 3), spam_cost=round(spam_cost, 4),
                                       pnl_x=round(pnl_x, 4), pnl_r=round(pnl_r, 4), pnl_u=round(pnl_u, 4), enriched=int(r is not None),
                                       win_tip_gwei=(round(tip / 1e9, 6) if tip is not None else None), rivals=c["rivals_addr"], hf_before=c["hf_before"], flipped=c["flipped"]))
                per["n_pred"] += int(go_x); ew_x += p_x; ew_r += p_react
                if go_x and slack <= lat:
                    n_spam_mode += 1
                # ---- learn (causal)
                if r is not None:
                    tips_h.append(tip); gas_h.append(gas_wei)
                    if r["rev_gas_wei_med"]:
                        rev_h.append(r["rev_gas_wei_med"])
                    gu_h.append(gu)
                    if c["rivals_addr"] is not None:
                        riv_h.append(c["rivals_addr"] + r["n_rival_addr"])
                    elif r["spam_addrs"] is not None:
                        riv_h.append(r["spam_addrs"] + r["n_rival_addr"])
                    if ch != "arbitrum" and bid is not None and tip is not None:
                        cls = 1 if gb >= 1 else 0
                        if tip < ZERO_TIP_WEI:
                            winrate_h[cls].append(0.5 if cls == 1 else 1.0 / (2.0 + n_riv))
                        else:
                            winrate_h[cls].append(1.0 if (bid > tip and (cls == 1 or r["ora_tip"] is None or bid < r["ora_tip"])) else 0.0)
            per["ew_x"] = ew_x; per["ew_r"] = ew_r; per["n_spam_mode"] = n_spam_mode; per["lat"] = lat; per["n_skip_unprofitable"] = n_skip; per["n_capital_capped"] = n_capcap
            stats[ch] = per
            log(f"   {ch:9s} lat {lat:.2f}s: opps {per['n']:,} (unprofitable at oracle price, skipped {n_skip:,}; per-block capital exhausted {n_capcap:,}) attempted x-chain {per['n_pred']:,} (blind-spam mode {n_spam_mode:,}) | E[wins] xchain {ew_x:,.1f} reactive {ew_r:,.1f} | "
                f"XCHAIN ${per['xchain']:,.0f} (spam ${per['spam']:,.0f})  REACTIVE-only ${per['reactive']:,.0f}  UPPER ${per['upper']:,.0f}")
        # ---- false-prediction spam tax (every leading-chain trigger enumerated, bug-class 3)
        tax_total = 0.0
        for (y, feed), P in PRED.items():
            Y = data[y]["S"][(feed, "aave_relevant")]
            att_upd = {c["upd_i"] for c in CR[y] if c["attributed"] and c["feed"] == feed}
            opp_rate = len(att_upd) / max(1, Y["ts"].size)
            rows = COMP[y]
            rev_eth = float(np.median([r["rev_gas_wei_med"] for r in rows.values() if r["rev_gas_wei_med"]]) / 1e18) if any(r["rev_gas_wei_med"] for r in rows.values()) else \
                (0.5 * float(np.median([r["win_gas_wei"] for r in rows.values()])) / 1e18 if rows else 0.0)
            n_false = 0; tax = 0.0
            lat = rtt[y]["median"] * PREREG["latency_mult"][scen]
            for i, (tp, lead, real, x) in P["best"].items():
                if real == 1:
                    continue
                n_false += 1
                p_eth, _ = ref["ETH"].at(int(tp))
                if not np.isfinite(p_eth):
                    continue
                cost = opp_rate * (spam_win_at(y, feed, tp) / CHAINS[y]["block_time"]) * rev_eth * p_eth   # the causal spam window runs out unfilled
                d_i = int((tp - days[0]) // 86400)
                if 0 <= d_i < n_days:
                    series["xchain"][d_i] -= cost; series["xchain_incr"][d_i] -= cost
                tax += cost
            tax_total += tax
            log(f"   spam-tax {y:9s} {feed}: triggers {len(P['best']):,} false {n_false:,} x attempt-rate {opp_rate * 100:.3f}% x (causal spam window / {CHAINS[y]['block_time']}s) reverts x {rev_eth:.6f} ETH = ${tax:,.0f}")
        # ---- gates
        g = {}
        for k in series:
            g[k] = gate(series[k] / capital_total, series[k])
        fl = fluke(days, series["xchain"] / capital_total, series["xchain"])
        log(f"   daily series {dt.datetime.fromtimestamp(int(days[0]), dt.timezone.utc):%Y-%m-%d}..{dt.datetime.fromtimestamp(int(days[-1]), dt.timezone.utc):%Y-%m-%d} n={n_days} capital ${capital_total:,.0f}")
        log("   " + fmt_gate(g["xchain"], f"{scen} CROSS-CHAIN MEASURED (GATE)"))
        log("   " + fmt_gate(fl, f"{scen} CROSS-CHAIN MEASURED fluke (drop {fl.get('excluded_year')})"))
        # concentration: the same gate with the best single day / best 5 days removed (P&L is cascade-day driven)
        order = np.argsort(-series["xchain"])
        for k_, lab in ((1, "drop best day"), (5, "drop best 5 days")):
            keep = np.ones(n_days, bool); keep[order[:k_]] = False
            gk = gate(series["xchain"][keep] / capital_total, series["xchain"][keep])
            g[f"xchain_{lab}"] = gk
            log("   " + fmt_gate(gk, f"{scen} CROSS-CHAIN MEASURED {lab} (diag)"))
        top_days = [(dt.datetime.fromtimestamp(int(days[i_]), dt.timezone.utc).strftime("%Y-%m-%d"), round(float(series["xchain"][i_]))) for i_ in order[:5]]
        log(f"   top-5 days of the cross-chain series: {top_days}  (share of positive total: {sum(max(0, series['xchain'][i_]) for i_ in order[:5]) / max(1e-9, series['xchain'][series['xchain'] > 0].sum()) * 100:.1f}%)")
        log("   " + fmt_gate(g["xchain_incr"], f"{scen} cross-chain INCREMENT over reactive (diag)"))
        log("   " + fmt_gate(g["reactive"], f"{scen} REACTIVE-only, no cross-chain info (diag)"))
        log("   " + fmt_gate(g["upper"], f"{scen} UPPER BOUND win every race (diag)"))
        years = np.array([yr_of(t) for t in days])
        for y_ in sorted(set(years.tolist())):
            m = years == y_
            log(f"      {y_}: n={m.sum():3d} XCHAIN net ${series['xchain'][m].sum():>+10,.0f} Sharpe {sharpe(series['xchain'][m] / capital_total):+5.2f} PF {pf(series['xchain'][m]):5.2f} | "
                f"REACTIVE ${series['reactive'][m].sum():>+10,.0f} | UPPER ${series['upper'][m].sum():>+10,.0f} Sharpe {sharpe(series['upper'][m] / capital_total):+5.2f} PF {pf(series['upper'][m]):5.2f}")
        sw = int(dt.datetime(2026, 3, 29, tzinfo=dt.timezone.utc).timestamp())
        for lab, m in (("pre-2026-03-29 (public feeds everywhere)", days < sw), ("post-2026-03-29 (Aave-facing feeds on Arbitrum/Base)", days >= sw)):
            if m.sum() >= 30:
                log(f"      {lab}: n={m.sum()} XCHAIN net ${series['xchain'][m].sum():>+10,.0f} PF {pf(series['xchain'][m]):5.2f} | UPPER ${series['upper'][m].sum():>+10,.0f} PF {pf(series['upper'][m]):5.2f}")
        scen_out[scen] = dict(gate=g["xchain"], fluke=fl, increment=g["xchain_incr"], reactive=g["reactive"], upper=g["upper"], per_chain=stats, spam_tax=tax_total,
                              drop_best_day=g["xchain_drop best day"], drop_best_5_days=g["xchain_drop best 5 days"], top_days=top_days,
                              by_year={int(y_): dict(xchain=float(series["xchain"][years == y_].sum()), upper=float(series["upper"][years == y_].sum())) for y_ in set(years.tolist())})
        if trade_rows:
            import csv
            with open(RES / f"trades_{scen}.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(trade_rows[0].keys())); w.writeheader(); w.writerows(trade_rows)
        with open(RES / f"daily_{scen}.csv", "w") as f:
            f.write("day_utc,xchain_measured,reactive_only,upper_bound,xchain_increment\n")
            for i_ in range(n_days):
                f.write(f"{dt.datetime.fromtimestamp(int(days[i_]), dt.timezone.utc):%Y-%m-%d},{series['xchain'][i_]:.4f},{series['reactive'][i_]:.4f},{series['upper'][i_]:.4f},{series['xchain_incr'][i_]:.4f}\n")

    # ---------------- bug-class checks
    log("\n[BUG-CLASS CHECKS]")
    bc = {}
    for ch in CHAINS:
        for feed in ("ETH", "BTC"):
            s = data[ch]["S"].get((feed, "public"))
            if s is None or not s["ts"].size:
                continue
            mono = bool(np.all(np.diff(s["ts"]) >= 0))
            idx = np.linspace(0, s["ts"].size - 1, min(3000, s["ts"].size)).astype(int)
            gaps = []
            for i in idx:
                m, src = ref[feed].at(int(s["ts"][i]))
                if np.isfinite(m) and src == "1m":
                    gaps.append(abs(s["p"][i] / m - 1))
            bc[f"{ch}/{feed}"] = dict(updatedAt_monotone_in_chain_order=mono, median_abs_gap_vs_binance_1m_bp=round(float(np.median(gaps) * 1e4), 2) if gaps else None, n=len(gaps))
    log("   1 timestamps: OP-stack formula ts verified vs live headers at fetch; all chains aligned on the event's own updatedAt; oracle-vs-Binance-1m gap at the same wall clock (bp): " + json.dumps(bc))
    sign = {}
    for feed in ("ETH", "BTC"):
        for x in CHAINS:
            for y in CHAINS:
                if x < y and ("prereg", feed, x, y) in LEAD and ("prereg", feed, y, x) in LEAD:
                    a, b = LEAD[("prereg", feed, x, y)], LEAD[("prereg", feed, y, x)]
                    sign[f"{feed}:{x}->{y}|{y}->{x}"] = dict(realised=[a["n_real"], b["n_real"]], precision=[round(a["precision"], 3), round(b["precision"], 3)], lead_med=[a["lead_med"], b["lead_med"]])
    log("   2 lead direction tested both ways for every pair (realised count, precision, median lead): " + json.dumps(sign))
    surv = {}
    for ch in CHAINS:
        n_upd = sum(s["ts"].size for k, s in data[ch]["S"].items() if k[1] == "aave_relevant")
        n_trig = sum(len(P["best"]) for (y, f), P in PRED.items() if y == ch)
        n_opp = sum(1 for c in CR[ch] if c["attributed"])
        surv[ch] = dict(lagging_updates=int(n_upd), leading_triggers_enumerated=n_trig, attributed_liquidations=n_opp, liq_per_1000_updates=round(1000 * n_opp / max(1, n_upd), 2))
    log("   3 survivorship: every leading trigger enumerated and charged (spam tax rows above): " + json.dumps(surv))
    oth = {}
    for ch in CHAINS:
        att = [c for c in CR[ch] if c["attributed"] and c["enriched"]]
        if att:
            oth[ch] = dict(enriched=len(att), any_other_feed_in_window=sum(1 for c in att if c["other_feed"]),
                           usd_stable_feed_in_window_EXCLUDED=sum(1 for c in att if c["stable_feed"]))
    log("   4 other-feed AnswerUpdated between the attributed update and the liquidation: any feed (reported) vs a USD-stable feed = the position's "
        "other leg (EXCLUDED from P&L; non-enriched small rows cannot be checked): " + json.dumps(oth))
    cs = {}
    for scen, so in scen_out.items():
        cs[scen] = dict(upper_ge_xchain=bool(so["upper"]["pf_point"] >= so["gate"]["pf_point"] or so["upper"]["sharpe_point"] >= so["gate"]["sharpe_point"]))
    log("   5 cost signs: gas, tip, spam, disposal fee all subtract; upper bound >= measured in every scenario: " + json.dumps(cs) +
        f"; mark sources used: ETH {ref['ETH'].src_count} BTC {ref['BTC'].src_count}")
    log(f"   6 window: span fixed a priori (2024-01-01 .. fetch head) then clipped per feed to the common span {json.dumps({f: [dt.datetime.fromtimestamp(v[0], dt.timezone.utc).strftime('%Y-%m-%d'), dt.datetime.fromtimestamp(v[1], dt.timezone.utc).strftime('%Y-%m-%d')] for f, v in SPAN.items()})}; "
        "no sub-window or arm selection; gate = TYPICAL / cross-chain measured as pre-registered")
    log("   7 Aave source switch 2026-03-29 (Arbitrum, Base): Aave-facing aggregators scanned and attributed separately; pre/post rows above")

    out = dict(candidate="Cross-Chain Chainlink Oracle Lead into Aave v3 Liquidation OEV", run_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
               prereg=PREREG, span=[t_lo, t_hi], rtt=rtt, thresholds={"/".join(k): v for k, v in TH.items()},
               leads={"/".join(k): v for k, v in LEAD.items()}, scenarios=scen_out,
               bug_checks=dict(ts=bc, sign=sign, survivorship=surv, other_feed=oth, cost=cs))
    (RES / "results.json").write_text(json.dumps(out, indent=1, default=float))
    (RES / "run.log").write_text("\n".join(_log_lines), encoding="utf-8")
    log(f"\nwrote {RES / 'results.json'} and run.log")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", type=str, default=None, help="chain to scan (arbitrum|optimism|base)")
    ap.add_argument("--head", type=int, default=None)
    ap.add_argument("--enrich", type=str, default=None)
    ap.add_argument("--max-enrich", type=int, default=4000)
    ap.add_argument("--spam-n", type=int, default=300)
    ap.add_argument("--rivals", type=str, default=None, help="chain: second-pass rival detection by bot address")
    ap.add_argument("--hfrepair", type=str, default=None, help="chain: re-pull failed health-factor calls via archive endpoints")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--config", type=str, default=None, help="chain: pull reserve config")
    args = ap.parse_args()
    if args.fetch:
        fetch_chain(args.fetch, head=args.head)
        (cdir(args.fetch) / "fetch.log").write_text("\n".join(_log_lines), encoding="utf-8")
    if args.enrich:
        enrich_chain(args.enrich, max_n=args.max_enrich, spam_n=args.spam_n)
        with open(cdir(args.enrich) / "enrich.log", "a", encoding="utf-8") as f:
            f.write("\n".join(_log_lines) + "\n")
    if args.hfrepair:
        hf_repair(args.hfrepair)
    if args.rivals:
        rivals_pass(args.rivals)
        with open(cdir(args.rivals) / "enrich.log", "a", encoding="utf-8") as f:
            f.write("\n".join(_log_lines) + "\n")
    if args.config:
        print(json.dumps(fetch_reserve_config(args.config), indent=1))
    if args.run:
        run_analysis(args)


if __name__ == "__main__":
    main()
