#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Measure REAL gas units for OpenEden TBILL deposit / redeem from actual mainnet receipts.

The DeFi side of the RWA-vs-DeFi rotation candidate already has measured gas units (reused from
the cross-protocol rotation candidate's gas_units_measured_receipts.csv).  The RWA side did not,
and the backtest was falling back to a 200k-gas placeholder.  This replaces that placeholder with
the p25/p50/p75 of real gasUsed on real calls to the vault.

Method: scan TBILL logs for Transfer events, pull each tx, keep the ones whose input selector is
deposit(uint256,address) / redeem(uint256,address) / redeem(uint256), then read the receipt.

Output -> data/rwa_yield/tbill_gas_units_measured.csv
"""
from __future__ import annotations

import csv
import itertools
import pathlib
import time

import requests
from Crypto.Hash import keccak

ROOT = pathlib.Path("D:/market-dynamics-research")
OUT = ROOT / "data" / "rwa_yield"
OUT.mkdir(parents=True, exist_ok=True)
OUT_CSV = OUT / "tbill_gas_units_measured.csv"

EPS = ["https://eth.drpc.org", "https://rpc.mevblocker.io",
       "https://gateway.tenderly.co/public/mainnet"]
_CYC = itertools.cycle(EPS)
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
TBILL = "0xdd50c053c096cb04a3e3362e2b622529ec5f2e8a"


def k(b):
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def sel(s):
    return "0x" + k(s.encode()).hex()[:8]


SELS = {
    sel("deposit(uint256,address)"): "tbill_deposit",
    sel("redeem(uint256,address)"): "tbill_redeem",
    sel("redeem(uint256)"): "tbill_redeem",
    sel("offRamp(uint256)"): "tbill_redeem",
    sel("mintTo(address,uint256)"): "tbill_deposit",
}
TRANSFER = "0x" + k(b"Transfer(address,address,uint256)").hex()


def rpc(m, p, tries=10):
    last = None
    for i in range(tries):
        try:
            r = S.post(next(_CYC), json={"jsonrpc": "2.0", "id": 1, "method": m, "params": p},
                       timeout=45).json()
            if "error" in r:
                last = r["error"]
            else:
                return r["result"]
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(0.2 + 0.1 * i)
    raise RuntimeError(str(last)[:150])


def rpc_batch(calls, tries=10):
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, m, p in calls]
    last = None
    for att in range(tries):
        try:
            j = S.post(next(_CYC), json=payload, timeout=90).json()
            if isinstance(j, dict):
                last = j
                time.sleep(0.3); continue
            out = {}
            bad = 0
            for it in j:
                if "error" in it:
                    out[it["id"]] = None; bad += 1
                else:
                    out[it["id"]] = it["result"]
            if bad > len(payload) // 2:
                last = "majority errored"; time.sleep(0.4); continue
            return out
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(0.3 + 0.2 * att)
    raise RuntimeError(str(last)[:150])


# sample four epochs across the tested span so a gas-schedule change is visible
EPOCHS = [("2023-11", 18500000, 40000), ("2024-06", 20000000, 40000),
          ("2025-03", 22000000, 40000), ("2026-01", 24300000, 40000),
          ("2026-08", 25700000, 60000)]

rows = []
seen_tx = set()
for label, start, width in EPOCHS:
    txs = []
    step = 2000
    for lo in range(start, start + width, step):
        try:
            logs = rpc("eth_getLogs", [{"address": TBILL, "topics": [TRANSFER],
                                        "fromBlock": hex(lo), "toBlock": hex(lo + step - 1)}])
        except Exception as e:  # noqa: BLE001
            print(f"  {label} {lo} logs err {str(e)[:70]}")
            continue
        for lg in logs or []:
            h = lg["transactionHash"]
            if h not in seen_tx:
                seen_tx.add(h)
                txs.append(h)
        if len(txs) >= 220:
            break
    print(f"  {label}: {len(txs)} candidate txs")
    B = 40
    for i in range(0, len(txs), B):
        chunk = txs[i:i + B]
        got = rpc_batch([(j, "eth_getTransactionByHash", [h]) for j, h in enumerate(chunk)])
        want = []
        for j, h in enumerate(chunk):
            t = got.get(j)
            if not t or not t.get("to") or t["to"].lower() != TBILL:
                continue
            s = (t.get("input") or "0x")[:10]
            if s in SELS:
                want.append((h, SELS[s], s))
        if not want:
            continue
        rec = rpc_batch([(j, "eth_getTransactionReceipt", [h]) for j, (h, _, _) in enumerate(want)])
        for j, (h, key, s) in enumerate(want):
            r = rec.get(j)
            if not r:
                continue
            rows.append(dict(epoch=label, block=int(r["blockNumber"], 16), tx=h, key=key,
                             selector=s, gas_used=int(r["gasUsed"], 16),
                             status=int(r.get("status", "0x1"), 16),
                             eff_gas_price_gwei=int(r.get("effectiveGasPrice", "0x0"), 16) / 1e9))
    print(f"     -> {len(rows)} receipts so far")

if not rows:
    raise SystemExit("no TBILL deposit/redeem receipts found")
with OUT_CSV.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {OUT_CSV} ({len(rows)} rows)")
import collections
c = collections.Counter(r["key"] for r in rows)
print("by key:", dict(c))
for key in sorted(c):
    g = sorted(r["gas_used"] for r in rows if r["key"] == key and r["status"] == 1)
    if g:
        q = lambda p: g[min(len(g) - 1, int(p * (len(g) - 1)))]
        print(f"  {key:<16s} n={len(g):<4d} p25={q(.25)} p50={q(.5)} p75={q(.75)}")
