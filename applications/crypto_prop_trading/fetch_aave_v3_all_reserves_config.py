#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Pull the Aave v3 (Ethereum mainnet) reserve configuration for EVERY listed reserve, ON-CHAIN.

Extends this thread's existing `fetch_aave_v3_reserve_config.py` (which pulls WETH + WBTC only).
REUSED from that script, disclosed: the RPC endpoint, the `rpc()`/`selector()`/keccak pattern,
the ReserveConfigurationMap bit layout, and the PoolDataProvider cross-check.  NEW here: the
reserve list is DERIVED on-chain from Pool.getReservesList() and each token's symbol is read from
the token contract, so no token address is ever typed from memory.

Why the DeFi-aggregate-fragility candidate needs it: the paper's risk measure R_I weights the
unpegged collateral basket by each coin's own liquidation threshold tau_j.  The DeFiLlama arm of
that candidate carries ~40 unpegged tokens, so tau_j has to be real for all of them, not one
number copied across the basket.

Output -> data/aave_v3_params/aave_v3_ethereum_all_reserves_config.json
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import time

import requests
from Crypto.Hash import keccak

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "aave_v3_params"
OUT.mkdir(parents=True, exist_ok=True)
OUT_JSON = OUT / "aave_v3_ethereum_all_reserves_config.json"

RPC_URL = "https://ethereum-rpc.publicnode.com"
POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
ADDRESSES_PROVIDER = "0x2f39d218133AFaB8F2B819B1066c7E434Ad94E9e"

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


assert k256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", \
    "keccak-256 self-test failed"


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


def rpc(method: str, params: list, retries: int = 8):
    last = None
    for i in range(retries):
        try:
            r = S.post(RPC_URL, json={"jsonrpc": "2.0", "id": 1,
                                      "method": method, "params": params}, timeout=60)
            j = r.json()
            if "error" in j:
                last = j["error"]
            else:
                return j["result"]
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(0.5 * (i + 1))
    raise RuntimeError(f"rpc {method} failed: {last}")


def call(to: str, data: str, block: str) -> str:
    return rpc("eth_call", [{"to": to, "data": data}, block])


def dec_addr_array(hexstr: str) -> list[str]:
    b = bytes.fromhex(hexstr[2:])
    n = int.from_bytes(b[32:64], "big")
    return ["0x" + b[64 + 32 * i + 12: 64 + 32 * (i + 1)].hex() for i in range(n)]


def dec_string(hexstr: str) -> str:
    b = bytes.fromhex(hexstr[2:])
    if len(b) == 32:                       # bytes32 symbol (old tokens e.g. MKR)
        return b.rstrip(b"\x00").decode("utf-8", "replace")
    n = int.from_bytes(b[32:64], "big")
    return b[64:64 + n].decode("utf-8", "replace")


blk_hex = rpc("eth_blockNumber", [])
blk = int(blk_hex, 16)
head = rpc("eth_getBlockByNumber", [blk_hex, False])
blk_ts = int(head["timestamp"], 16)

SEL_RESERVES = selector("getReservesList()")
SEL_CONFIG = selector("getConfiguration(address)")
SEL_PDP = selector("getPoolDataProvider()")
SEL_PDP_CFG = selector("getReserveConfigurationData(address)")
SEL_SYMBOL = selector("symbol()")

pdp = "0x" + call(ADDRESSES_PROVIDER, SEL_PDP, blk_hex)[-40:]
reserves = dec_addr_array(call(POOL, SEL_RESERVES, blk_hex))
print(f"block {blk} ({dt.datetime.fromtimestamp(blk_ts, dt.timezone.utc)}) "
      f"pdp={pdp} reserves={len(reserves)}")

assets = {}
for a in reserves:
    arg = SEL_CONFIG + a[2:].rjust(64, "0")
    bm = int(call(POOL, arg, blk_hex), 16)
    ltv = bm & 0xFFFF
    lt = (bm >> 16) & 0xFFFF
    lb = (bm >> 32) & 0xFFFF
    dec = (bm >> 48) & 0xFF
    # independent cross-check through the data provider
    pdp_raw = call(pdp, SEL_PDP_CFG + a[2:].rjust(64, "0"), blk_hex)
    w = [int(pdp_raw[2 + 64 * i: 2 + 64 * (i + 1)], 16) for i in range(4)]
    assert (w[1], w[2], w[3]) == (ltv, lt, lb), f"config mismatch for {a}: {w[:4]} vs {(ltv, lt, lb)}"
    try:
        sym = dec_string(call(a, SEL_SYMBOL, blk_hex))
    except Exception:  # noqa: BLE001
        sym = a
    assets[sym.upper()] = dict(address=a, ltv_bps=ltv, liq_threshold_bps=lt, liq_bonus_bps=lb,
                               decimals=dec, ltv=ltv / 1e4, liq_threshold=lt / 1e4,
                               liq_bonus=lb / 1e4)
    print(f"  {sym:10s} lt={lt/1e4:.4f} bonus={lb/1e4:.4f} ltv={ltv/1e4:.4f}")

OUT_JSON.write_text(json.dumps(dict(
    pulled_utc=dt.datetime.now(dt.timezone.utc).isoformat(), rpc=RPC_URL,
    block_number=blk, block_time_utc=dt.datetime.fromtimestamp(blk_ts, dt.timezone.utc).isoformat(),
    pool=POOL, addresses_provider=ADDRESSES_PROVIDER, pool_data_provider=pdp,
    selectors={"getReservesList()": SEL_RESERVES, "getConfiguration(address)": SEL_CONFIG,
               "getReserveConfigurationData(address)": SEL_PDP_CFG},
    cross_check="Pool.getConfiguration bitmap == PoolDataProvider.getReserveConfigurationData",
    assets=assets), indent=1))
print("->", OUT_JSON, len(assets), "reserves")
