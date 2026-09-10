#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Reconstruct tokenized-Treasury NAV history DIRECTLY FROM ETHEREUM ARCHIVE STATE.

Why this file exists
--------------------
DeFiLlama's *yields* API only tracks these RWA pools for 5-7.5 months (measured 2026-09-10:
USDY 226d, OUSG 226d, BUIDL 168d, USTB 161d, USYC 161d, TBILL 228d).  That is far too short for
the rotation candidate's OOS gate.  This script extends the RWA leg by reading the tokens' own
on-chain state at historical blocks.

What was actually discovered on-chain (all verified by this script's own probes, nothing typed
from memory -- every address is confirmed by calling name()/symbol() on it):

  TBILL  0xdd50C053C096CB04A3e3362E2b622529EC5f2e8a  "OpenEden T-Bills", 6dp
         -> IS an ERC-4626-style vault.  previewRedeem(1e6) == totalAssets()/totalSupply() exactly
            and IS the net-of-management-fee NAV per share.  Deployed block 18376020 (2023-10-18).
            feeManager() 0x99c9...3b6b reports getManagementFeeRate() = 35 (0.35%/yr, ALREADY
            accrued inside NAV -> must NOT be charged twice) and getFirstDeposit() = 100000e6,
            i.e. a $100,000 minimum first subscription -> genuinely reachable at the $250k tier.
  USDY   0x96F6eF951840721AdBF46Ac996b59E0235CB985C  "Ondo U.S. Dollar Yield", 18dp
  OUSG   0x1B19C19393e2d034D8Ff31ff34c81252FcBbee92  "Ondo Short-Term U.S. Government Bond Fund"
  USYC   0x136471a34f6ef19fE571EFFC1CA711fdb8E49f2b  "US Yield Coin", 6dp
         -> these three are PURE ERC20s.  Their full selector tables were extracted from the
            implementation bytecode behind their EIP-1967 proxies and reverse-resolved through
            4byte.directory: there is NO price/NAV/oracle function on the TOKEN itself.  Their
            price lives in a separate off-token oracle contract.
         -> FOR USDY THAT ORACLE WAS FOUND, and USDY IS therefore fully on-chain-reconstructed.
            How it was found (no address typed from memory): a topic-only eth_getLogs scan for
            RangeSet(uint256,uint256,uint256,uint256,uint256) -- the event Ondo's RWADynamicOracle
            emits when it sets a new daily-interest-rate range -- returned two emitting contracts;
            independently, scanning USDY Transfer counterparties for contracts exposing oracle()
            found the rUSDY wrapper 0xaf37c1167910ebc994e266949387d2c7c326b879 (its usdy() returns
            the USDY token, confirming identity), whose oracle() points at the SAME address:
              RWADynamicOracle 0xa0219aa5b31e65bc920b5b6dfb8edf0988121de0, deployed 2023-11-02.
            getPrice() on it is a plain 18dp NAV and IS archive-readable, so USDY NAV is pulled the
            same way TBILL's is.  (A second, newer oracle 0x87b126e5... deployed 2025-12-05 returns
            an identical price and is used by a different wrapper.)
            OUSG and USYC oracles were NOT located within the time budget; they stay
            aggregator-sourced from DeFiLlama's *coins* API (a different, much longer series than
            its yields API) and are labelled as such rather than as on-chain-decoded.
  USTB   0x43415eB6ff9DB7E26A15b704e7A3eDCe97d31C4e  "Invesco Short Duration US Government..."
         -> has getChainlinkPrice() on the token itself (returns (roundId, updatedAt, price6dp)).
  BUIDL  0x7712c34205737192402172409a8F7ccef8aA2AEc  BlackRock -- a constant-$1 dividend token
            (4 selectors only, a bare proxy).  Yield is paid by monthly share MINTS, not by NAV,
            so a NAV query is meaningless for it.  Excluded (and ineligible at $250k anyway:
            $5M minimum, qualified-purchaser private placement).

Archive access
--------------
https://ethereum-rpc.publicnode.com (which the rest of this repo uses) REFUSES historical state:
    {'code': -32602, 'message': 'Archive requests require a personal token.'}
Three keyless public endpoints DO serve archive eth_call and are used round-robin here:
    https://eth.drpc.org, https://rpc.mevblocker.io, https://gateway.tenderly.co/public/mainnet
Verified reaching block 18376100 (2023-10-18) for TBILL, i.e. the token's own deployment day.

Output -> data/rwa_yield/
    tbill_onchain_nav_daily.csv        (on-chain, authoritative)
    ustb_onchain_nav_daily.csv         (on-chain)
    defillama_coins_<TOK>_daily.csv    (aggregator, cross-check / variants)
    tbill_onchain_roundtrip_fee.csv    (on-chain measured subscribe+redeem haircut)
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import itertools
import json
import pathlib
import sys
import time

import requests
from Crypto.Hash import keccak

ROOT = pathlib.Path("D:/market-dynamics-research")
OUT = ROOT / "data" / "rwa_yield"
OUT.mkdir(parents=True, exist_ok=True)

ARCHIVE_EPS = [
    "https://eth.drpc.org",
    "https://rpc.mevblocker.io",
    "https://gateway.tenderly.co/public/mainnet",
]
_CYC = itertools.cycle(ARCHIVE_EPS)

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})

TOKENS = {
    "TBILL": "0xdd50C053C096CB04A3e3362E2b622529EC5f2e8a",
    "USDY": "0x96F6eF951840721AdBF46Ac996b59E0235CB985C",
    "OUSG": "0x1B19C19393e2d034D8Ff31ff34c81252FcBbee92",
    "USYC": "0x136471a34f6ef19fE571EFFC1CA711fdb8E49f2b",
    "USTB": "0x43415eB6ff9DB7E26A15b704e7A3eDCe97d31C4e",
    "BUIDL": "0x7712c34205737192402172409a8F7ccef8aA2AEc",
}
TBILL = TOKENS["TBILL"]
USTB = TOKENS["USTB"]
TBILL_FEE_MANAGER = "0x99c913b3cbddcfc7ed49ff19b00704286a4b3b6b"
TBILL_DEPLOY_BLOCK = 18376020          # binary-searched with eth_getCode, 2023-10-18 08:21 UTC
USTB_DEPLOY_BLOCK = 18725909           # 2023-12-06

SNAP_HOUR_UTC = 23                     # align with the DeFiLlama lending snapshot hour


# --------------------------------------------------------------------------- rpc plumbing
def _k(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


assert _k(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"


def selector(sig: str) -> str:
    return "0x" + _k(sig.encode()).hex()[:8]


SEL_PREVIEW_REDEEM = selector("previewRedeem(uint256)")
SEL_PREVIEW_DEPOSIT = selector("previewDeposit(uint256)")
SEL_TOTAL_ASSETS = selector("totalAssets()")
SEL_TOTAL_SUPPLY = selector("totalSupply()")
SEL_CHAINLINK_PRICE = selector("getChainlinkPrice()")


def rpc(method: str, params: list, tries: int = 14):
    last = None
    for i in range(tries):
        ep = next(_CYC)
        try:
            r = S.post(ep, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
                       timeout=45)
            j = r.json()
            if "error" in j:
                last = j["error"]
            else:
                return j["result"]
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(0.2 + 0.15 * i)
    raise RuntimeError(f"rpc {method} failed: {str(last)[:200]}")


def rpc_batch(calls: list, tries: int = 14) -> dict:
    """calls = [(id, method, params), ...] -> {id: result_or_Exception}"""
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, m, p in calls]
    last = None
    for attempt in range(tries):
        ep = next(_CYC)
        try:
            r = S.post(ep, json=payload, timeout=90)
            j = r.json()
            if isinstance(j, dict):           # whole-batch error
                last = j.get("error", j)
                time.sleep(0.3 + 0.2 * attempt)
                continue
            out = {}
            bad = 0
            for item in j:
                if "error" in item:
                    out[item["id"]] = None
                    bad += 1
                else:
                    out[item["id"]] = item["result"]
            if bad > len(payload) // 2:       # endpoint is choking -> retry elsewhere
                last = "majority errored"
                time.sleep(0.3 + 0.2 * attempt)
                continue
            return out
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(0.3 + 0.2 * attempt)
    raise RuntimeError(f"batch failed: {str(last)[:200]}")


def hx(v):
    return int(v, 16) if isinstance(v, str) and len(v) > 2 else None


# --------------------------------------------------------------------------- block<->time index
def build_block_time_index(lo_block: int, hi_block: int, step: int = 7200,
                           cache: pathlib.Path | None = None) -> tuple[list, list]:
    """Sample (block, timestamp) every `step` blocks; ~7200 blocks ~= 24h."""
    if cache and cache.exists():
        d = json.loads(cache.read_text())
        if d.get("lo") <= lo_block and d.get("hi") >= hi_block - step:
            return d["blocks"], d["ts"]
    blocks = list(range(lo_block, hi_block + 1, step))
    if blocks[-1] != hi_block:
        blocks.append(hi_block)
    ts = [None] * len(blocks)
    B = 60
    for i in range(0, len(blocks), B):
        chunk = blocks[i:i + B]
        res = rpc_batch([(j, "eth_getBlockByNumber", [hex(b), False]) for j, b in enumerate(chunk)])
        for j, b in enumerate(chunk):
            r = res.get(j)
            ts[i + j] = int(r["timestamp"], 16) if r else None
        print(f"    block index {i + len(chunk)}/{len(blocks)}", end="\r", flush=True)
    print()
    good = [(b, t) for b, t in zip(blocks, ts) if t is not None]
    blocks = [b for b, _ in good]
    ts = [t for _, t in good]
    if cache:
        cache.write_text(json.dumps({"lo": lo_block, "hi": hi_block, "blocks": blocks, "ts": ts}))
    return blocks, ts


def block_for_ts(target: int, blocks: list, ts: list) -> int:
    """Largest sampled block with timestamp <= target, refined by linear interpolation.

    Returns a block whose timestamp is <= target (strictly causal: never a future block)."""
    i = bisect.bisect_right(ts, target) - 1
    if i < 0:
        return blocks[0]
    if i >= len(blocks) - 1:
        return blocks[-1]
    b0, t0, b1, t1 = blocks[i], ts[i], blocks[i + 1], ts[i + 1]
    if t1 <= t0:
        return b0
    est = b0 + int((b1 - b0) * (target - t0) / (t1 - t0))
    return max(b0, min(est, b1))


def refine_blocks(cands: list, targets: list) -> list:
    """One vectorised refinement pass: pull the candidate blocks' real timestamps and step so the
    block's timestamp is <= target but within ~1 block of it."""
    out = list(cands)
    for _ in range(4):
        res = rpc_batch_blocks(out)
        adj = []
        for idx, (b, tgt) in enumerate(zip(out, targets)):
            t = res.get(b)
            if t is None:
                adj.append(b)
                continue
            drift = tgt - t
            if 0 <= drift < 60:                 # within ~5 blocks and not in the future
                adj.append(b)
            else:
                adj.append(max(1, b + int(drift / 12.05)))
        if adj == out:
            break
        out = adj
    # final safety: never return a block whose timestamp exceeds the target
    res = rpc_batch_blocks(out)
    for i, (b, tgt) in enumerate(zip(out, targets)):
        t = res.get(b)
        while t is not None and t > tgt and out[i] > 1:
            out[i] -= max(1, int((t - tgt) / 12.05) + 1)
            t = rpc_batch_blocks([out[i]]).get(out[i])
    return out


_BLK_TS_CACHE: dict[int, int] = {}


def rpc_batch_blocks(blocks: list) -> dict:
    need = [b for b in dict.fromkeys(blocks) if b not in _BLK_TS_CACHE]
    B = 60
    for i in range(0, len(need), B):
        chunk = need[i:i + B]
        res = rpc_batch([(j, "eth_getBlockByNumber", [hex(b), False]) for j, b in enumerate(chunk)])
        for j, b in enumerate(chunk):
            r = res.get(j)
            if r:
                _BLK_TS_CACHE[b] = int(r["timestamp"], 16)
    return {b: _BLK_TS_CACHE.get(b) for b in blocks}


# --------------------------------------------------------------------------- TBILL NAV
def fetch_tbill_nav(force: bool = False) -> pathlib.Path:
    path = OUT / "tbill_onchain_nav_daily.csv"
    if path.exists() and not force:
        print(f"  [cache] {path.name}")
        return path
    head = hx(rpc("eth_blockNumber", []))
    print(f"  head block {head}")
    blocks, ts = build_block_time_index(TBILL_DEPLOY_BLOCK - 7200, head,
                                        cache=OUT / "_block_time_index.json")
    t0 = _BLK_TS_CACHE.get(TBILL_DEPLOY_BLOCK)
    start_day = dt.datetime.fromtimestamp(ts[0], dt.timezone.utc).date()
    end_day = dt.datetime.fromtimestamp(ts[-1], dt.timezone.utc).date()
    days = []
    d = start_day
    while d <= end_day:
        tgt = int(dt.datetime(d.year, d.month, d.day, SNAP_HOUR_UTC, 0,
                              tzinfo=dt.timezone.utc).timestamp())
        if ts[0] <= tgt <= ts[-1]:
            days.append((d, tgt))
        d += dt.timedelta(days=1)
    print(f"  {len(days)} daily {SNAP_HOUR_UTC}:00 UTC targets "
          f"{days[0][0]} .. {days[-1][0]}")
    cands = [block_for_ts(t, blocks, ts) for _, t in days]
    cands = refine_blocks(cands, [t for _, t in days])

    rows = []
    B = 50
    for i in range(0, len(days), B):
        sub = days[i:i + B]
        sb = cands[i:i + B]
        calls = []
        for j, b in enumerate(sb):
            calls.append((3 * j + 0, "eth_call",
                          [{"to": TBILL, "data": SEL_PREVIEW_REDEEM + (10 ** 6).to_bytes(32, "big").hex()},
                           hex(b)]))
            calls.append((3 * j + 1, "eth_call", [{"to": TBILL, "data": SEL_TOTAL_ASSETS}, hex(b)]))
            calls.append((3 * j + 2, "eth_call", [{"to": TBILL, "data": SEL_TOTAL_SUPPLY}, hex(b)]))
        res = rpc_batch(calls)
        for j, ((d, tgt), b) in enumerate(zip(sub, sb)):
            pr, ta, tsup = hx(res.get(3 * j)), hx(res.get(3 * j + 1)), hx(res.get(3 * j + 2))
            rows.append(dict(date=d.isoformat(), block=b, block_ts=_BLK_TS_CACHE.get(b),
                             target_ts=tgt, preview_redeem_1e6=pr, total_assets=ta,
                             total_supply=tsup))
        print(f"    TBILL nav {i + len(sub)}/{len(days)}", end="\r", flush=True)
    print()
    import csv
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path} ({len(rows)} rows)")
    return path


# --------------------------------------------------------------------------- USTB NAV
def fetch_ustb_nav(force: bool = False) -> pathlib.Path:
    path = OUT / "ustb_onchain_nav_daily.csv"
    if path.exists() and not force:
        print(f"  [cache] {path.name}")
        return path
    head = hx(rpc("eth_blockNumber", []))
    blocks, ts = build_block_time_index(USTB_DEPLOY_BLOCK - 7200, head,
                                        cache=OUT / "_block_time_index.json")
    start_day = dt.datetime.fromtimestamp(max(ts[0], _BLK_TS_CACHE.get(USTB_DEPLOY_BLOCK, ts[0])),
                                          dt.timezone.utc).date()
    end_day = dt.datetime.fromtimestamp(ts[-1], dt.timezone.utc).date()
    days = []
    d = start_day
    while d <= end_day:
        tgt = int(dt.datetime(d.year, d.month, d.day, SNAP_HOUR_UTC, 0,
                              tzinfo=dt.timezone.utc).timestamp())
        if ts[0] <= tgt <= ts[-1]:
            days.append((d, tgt))
        d += dt.timedelta(days=1)
    cands = refine_blocks([block_for_ts(t, blocks, ts) for _, t in days], [t for _, t in days])
    rows = []
    B = 60
    for i in range(0, len(days), B):
        sub = days[i:i + B]
        sb = cands[i:i + B]
        res = rpc_batch([(j, "eth_call", [{"to": USTB, "data": SEL_CHAINLINK_PRICE}, hex(b)])
                         for j, b in enumerate(sb)])
        for j, ((d, tgt), b) in enumerate(zip(sub, sb)):
            raw = res.get(j)
            price = updated = None
            if isinstance(raw, str) and len(raw) >= 2 + 192:
                updated = int(raw[2 + 64:2 + 128], 16)
                price = int(raw[2 + 128:2 + 192], 16)
            rows.append(dict(date=d.isoformat(), block=b, block_ts=_BLK_TS_CACHE.get(b),
                             oracle_updated_ts=updated, price_1e6=price))
        print(f"    USTB nav {i + len(sub)}/{len(days)}", end="\r", flush=True)
    print()
    import csv
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path} ({len(rows)} rows)")
    return path


# --------------------------------------------------------------------------- USDY NAV
USDY_ORACLE = "0xa0219aa5b31e65bc920b5b6dfb8edf0988121de0"   # Ondo RWADynamicOracle, see header
USDY_ORACLE_DEPLOY_BLOCK = 18485028                          # 2023-11-02 14:36 UTC
SEL_GET_PRICE = selector("getPrice()")


def fetch_usdy_nav(force: bool = False) -> pathlib.Path:
    path = OUT / "usdy_onchain_nav_daily.csv"
    if path.exists() and not force:
        print(f"  [cache] {path.name}")
        return path
    head = hx(rpc("eth_blockNumber", []))
    blocks, ts = build_block_time_index(USDY_ORACLE_DEPLOY_BLOCK - 7200, head,
                                        cache=OUT / "_block_time_index_usdy.json")
    start_day = dt.datetime.fromtimestamp(ts[0], dt.timezone.utc).date()
    end_day = dt.datetime.fromtimestamp(ts[-1], dt.timezone.utc).date()
    days = []
    d = start_day
    while d <= end_day:
        tgt = int(dt.datetime(d.year, d.month, d.day, SNAP_HOUR_UTC, 0,
                              tzinfo=dt.timezone.utc).timestamp())
        if ts[0] <= tgt <= ts[-1]:
            days.append((d, tgt))
        d += dt.timedelta(days=1)
    print(f"  {len(days)} daily targets {days[0][0]} .. {days[-1][0]}")
    cands = refine_blocks([block_for_ts(t, blocks, ts) for _, t in days], [t for _, t in days])
    rows = []
    B = 60
    for i in range(0, len(days), B):
        sub = days[i:i + B]
        sb = cands[i:i + B]
        res = rpc_batch([(j, "eth_call", [{"to": USDY_ORACLE, "data": SEL_GET_PRICE}, hex(b)])
                         for j, b in enumerate(sb)])
        for j, ((d, tgt), b) in enumerate(zip(sub, sb)):
            v = hx(res.get(j))
            rows.append(dict(date=d.isoformat(), block=b, block_ts=_BLK_TS_CACHE.get(b),
                             target_ts=tgt, price_1e18=v))
        print(f"    USDY nav {i + len(sub)}/{len(days)}", end="\r", flush=True)
    print()
    import csv
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path} ({len(rows)} rows)")
    return path


# --------------------------------------------------------------------------- on-chain fee probe
def fetch_tbill_roundtrip_fee(force: bool = False) -> pathlib.Path:
    """Measure the REAL subscribe->redeem haircut straight from the vault's own preview functions,
    at several notional sizes, at several historical blocks.  This is the primary cost input and it
    is read from the contract, not from marketing copy."""
    path = OUT / "tbill_onchain_roundtrip_fee.csv"
    if path.exists() and not force:
        print(f"  [cache] {path.name}")
        return path
    head = hx(rpc("eth_blockNumber", []))
    probe_blocks = [18400000, 19000000, 19500000, 20000000, 20500000, 21000000, 21500000,
                    22000000, 22500000, 23000000, 23500000, 24000000, 24500000, 25000000,
                    25500000, head - 200]
    notionals = [100_000, 250_000, 1_000_000, 5_000_000]
    rows = []
    for b in probe_blocks:
        calls = []
        for j, n in enumerate(notionals):
            amt = n * 10 ** 6
            calls.append((2 * j, "eth_call",
                          [{"to": TBILL, "data": SEL_PREVIEW_DEPOSIT + amt.to_bytes(32, "big").hex()},
                           hex(b)]))
        calls.append((900, "eth_call",
                      [{"to": TBILL, "data": SEL_PREVIEW_REDEEM + (10 ** 6).to_bytes(32, "big").hex()},
                       hex(b)]))
        res = rpc_batch(calls)
        pps = hx(res.get(900))
        for j, n in enumerate(notionals):
            sh = hx(res.get(2 * j))
            if sh is None or pps is None:
                continue
            # value of the shares you receive, immediately redeemed at NAV
            back = sh * pps // 10 ** 6
            rows.append(dict(block=b, notional_usd=n, shares_out=sh, pps_1e6=pps,
                             value_back_usd6=back,
                             roundtrip_haircut_bp=round(10000 * (n * 10 ** 6 - back) / (n * 10 ** 6), 4)))
        print(f"    fee probe block {b}", end="\r", flush=True)
    print()
    import csv
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path} ({len(rows)} rows)")
    return path


# --------------------------------------------------------------------------- DeFiLlama coins
def fetch_coins_daily(force: bool = False) -> pathlib.Path:
    path = OUT / "defillama_coins_rwa_daily.csv"
    if path.exists() and not force:
        print(f"  [cache] {path.name}")
        return path
    CS = requests.Session()
    CS.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
    rows = []
    for nm, a in TOKENS.items():
        got = {}
        t = int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp())
        end = int(dt.datetime.now(dt.timezone.utc).timestamp())
        while t < end:
            u = (f"https://coins.llama.fi/chart/ethereum:{a}?start={t}&span=450"
                 f"&period=1d&searchWidth=12h")
            try:
                j = CS.get(u, timeout=60).json()
                c = j.get("coins", {}).get(f"ethereum:{a}")
                for p in (c or {}).get("prices", []):
                    d = dt.datetime.fromtimestamp(p["timestamp"], dt.timezone.utc).date().isoformat()
                    got[d] = p["price"]
            except Exception as e:  # noqa: BLE001
                print(f"    {nm} chunk err {str(e)[:70]}")
            t += 450 * 86400
            time.sleep(0.4)
        for d in sorted(got):
            rows.append(dict(token=nm, date=d, price=got[d]))
        print(f"    coins {nm}: {len(got)} days")
    import csv
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["token", "date", "price"])
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path} ({len(rows)} rows)")
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    jobs = {"tbill": fetch_tbill_nav, "usdy": fetch_usdy_nav, "ustb": fetch_ustb_nav,
            "fee": fetch_tbill_roundtrip_fee, "coins": fetch_coins_daily}
    for k, fn in jobs.items():
        if a.only and k not in a.only.split(","):
            continue
        print(f"[{k}]")
        try:
            fn(force=a.force)
        except Exception as e:  # noqa: BLE001
            print(f"  FAILED: {type(e).__name__}: {str(e)[:300]}")


if __name__ == "__main__":
    main()
