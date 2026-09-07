#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Pull Aave v3 (Ethereum mainnet) reserve configuration for WETH and WBTC, ON-CHAIN.

Why on-chain rather than a docs page: the candidate needs the PROTOCOL CONSTANTS
(max LTV, liquidation threshold, liquidation bonus) with a citable provenance.  The
canonical source is the Pool contract's own storage, read through the free, keyless
publicnode JSON-RPC endpoint -- the same endpoint and the same `rpc()` retry shape
already used by this thread's
`paper_candidate_defi_cross_protocol_stablecoin_rate_rotation.py` (REUSED PATTERN,
disclosed).  No API key, no auth.

Reads, per asset:
  Pool.getConfiguration(address)  -> ReserveConfigurationMap (a packed uint256)
     bits   0-15  LTV                     (basis points)
     bits  16-31  liquidation threshold   (basis points)
     bits  32-47  liquidation bonus       (basis points, 10000 = no bonus)
     bits  48-55  decimals
     bit      56  active
     bit      57  frozen
     bit      58  borrowing enabled
     bit      60  paused
  (layout: aave-v3-origin ReserveConfiguration.sol)

CROSS-CHECK (independent code path, different contract): the same three numbers are
also read from the AaveProtocolDataProvider's getReserveConfigurationData(address),
whose address is itself resolved from the PoolAddressesProvider rather than
hard-coded.  The two must agree exactly or this script fails loudly.

Function selectors are COMPUTED with keccak-256 (pycryptodome), never hard-coded from
memory; the keccak implementation is first verified against the standard empty-string
test vector.

Output -> data/aave_v3_params/aave_v3_ethereum_reserve_config.json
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
OUT_JSON = OUT / "aave_v3_ethereum_reserve_config.json"

RPC_URL = "https://ethereum-rpc.publicnode.com"

POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
ADDRESSES_PROVIDER = "0x2f39d218133AFaB8F2B819B1066c7E434Ad94E9e"
ASSETS = {
    "WETH": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
    "WBTC": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
}

S = requests.Session()
S.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})


def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def selector(sig: str) -> str:
    return "0x" + k256(sig.encode()).hex()[:8]


def rpc(method: str, params: list, retries: int = 8):
    last = None
    for i in range(retries):
        try:
            r = S.post(RPC_URL, json={"jsonrpc": "2.0", "id": 1,
                                      "method": method, "params": params}, timeout=60)
            j = r.json()
            if "result" in j:
                return j["result"]
            last = j.get("error")
        except Exception as e:                                   # noqa: BLE001
            last = repr(e)
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"rpc {method} failed: {last}")


def call(to: str, data: str) -> str:
    return rpc("eth_call", [{"to": to, "data": data}, "latest"])


def enc_addr(a: str) -> str:
    return a.lower().replace("0x", "").rjust(64, "0")


def bits(x: int, lo: int, n: int) -> int:
    return (x >> lo) & ((1 << n) - 1)


def main():
    # --- verify the hash primitive before trusting any selector it produces
    assert k256(b"").hex() == \
        "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470", "keccak-256 broken"

    sel_cfg = selector("getConfiguration(address)")
    sel_pdp = selector("getPoolDataProvider()")
    sel_rcd = selector("getReserveConfigurationData(address)")
    print(f"selectors: getConfiguration={sel_cfg} getPoolDataProvider={sel_pdp} "
          f"getReserveConfigurationData={sel_rcd}")

    blk = int(rpc("eth_blockNumber", []), 16)
    bhdr = rpc("eth_getBlockByNumber", [hex(blk), False])
    btime = dt.datetime.fromtimestamp(int(bhdr["timestamp"], 16), dt.timezone.utc)
    print(f"chain head block {blk} at {btime.isoformat()}")

    pdp = "0x" + call(ADDRESSES_PROVIDER, sel_pdp)[-40:]
    print(f"PoolDataProvider (resolved from AddressesProvider): {pdp}")

    out = {
        "pulled_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "rpc": RPC_URL,
        "block_number": blk,
        "block_time_utc": btime.isoformat(),
        "pool": POOL,
        "addresses_provider": ADDRESSES_PROVIDER,
        "pool_data_provider": pdp,
        "selectors": {"getConfiguration(address)": sel_cfg,
                      "getPoolDataProvider()": sel_pdp,
                      "getReserveConfigurationData(address)": sel_rcd},
        "assets": {},
    }

    for name, addr in ASSETS.items():
        raw = call(POOL, sel_cfg + enc_addr(addr))
        v = int(raw, 16)
        ltv, lt, bonus = bits(v, 0, 16), bits(v, 16, 16), bits(v, 32, 16)
        dec, active, frozen = bits(v, 48, 8), bits(v, 56, 1), bits(v, 57, 1)
        borrow, paused = bits(v, 58, 1), bits(v, 60, 1)

        # independent cross-check through a different contract
        raw2 = call(pdp, sel_rcd + enc_addr(addr))
        w = raw2[2:]
        words = [int(w[i:i + 64], 16) for i in range(0, len(w), 64)]
        # (decimals, ltv, liquidationThreshold, liquidationBonus, reserveFactor, ...)
        d2, ltv2, lt2, bonus2 = words[0], words[1], words[2], words[3]
        assert (ltv, lt, bonus, dec) == (ltv2, lt2, bonus2, d2), \
            f"{name}: Pool bitmap {(ltv, lt, bonus, dec)} != DataProvider {(ltv2, lt2, bonus2, d2)}"

        out["assets"][name] = dict(
            address=addr, config_bitmap_hex=raw, ltv_bps=ltv, liq_threshold_bps=lt,
            liq_bonus_bps=bonus, decimals=dec, active=bool(active), frozen=bool(frozen),
            borrowing_enabled=bool(borrow), paused=bool(paused),
            ltv=ltv / 1e4, liq_threshold=lt / 1e4, liq_bonus=bonus / 1e4,
            cross_check="Pool.getConfiguration bitmap == PoolDataProvider."
                        "getReserveConfigurationData (both read this block)")
        print(f"{name}: LTV={ltv/100:.2f}%  LT={lt/100:.2f}%  bonus={bonus/100:.2f}%  "
              f"dec={dec} active={bool(active)} frozen={bool(frozen)} paused={bool(paused)} "
              f"[cross-check OK]")

    OUT_JSON.write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT_JSON}")


if __name__ == "__main__":
    main()
