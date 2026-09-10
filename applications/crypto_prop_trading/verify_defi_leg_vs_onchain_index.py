#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verify the DeFi leg of the RWA-rotation candidate against Aave v3's OWN on-chain accrual index.

Why: bug-class checks (a) "is DeFiLlama's apyBase at date t the rate observable ON t, or a next-day
revision?" and (b) "is the APY/APR compounding convention right?" are usually answered by staring at
timestamps.  They can instead be answered decisively, because Aave publishes the ground truth
on-chain: Pool.getReserveNormalizedIncome(asset) is a monotone accrual INDEX (RAY, 1e27).  A USDC
supplier's realised return between two blocks is exactly index_t2/index_t1 - 1 -- the direct
analogue of the TBILL NAV series.

So: read the index at the same daily 23:00-UTC blocks the candidate uses, compute the REALISED
Aave USDC supply return month by month, and compare it against what the candidate's DeFiLlama-driven
accrual model says that month earned.  If the model is off by a day, or is using APR where APY is
meant, the discrepancy shows up here as a systematic bias.

Output -> data/rwa_yield/aave_usdc_index_daily.csv  and a printed comparison.
"""
from __future__ import annotations

import csv
import datetime as dt
import itertools
import json
import pathlib
import time

import numpy as np
import pandas as pd
import requests
from Crypto.Hash import keccak

ROOT = pathlib.Path("D:/market-dynamics-research")
OUT = ROOT / "data" / "rwa_yield"
DEFI = ROOT / "data" / "defi_lending"
OUT_CSV = OUT / "aave_usdc_index_daily.csv"

EPS = ["https://eth.drpc.org", "https://rpc.mevblocker.io",
       "https://gateway.tenderly.co/public/mainnet"]
_CYC = itertools.cycle(EPS)
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})

POOL = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"


def _k(b):
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


SEL = "0xd15e0053"  # getReserveNormalizedIncome(address)
assert "0x" + _k(b"getReserveNormalizedIncome(address)").hex()[:8] == SEL


def rpc_batch(calls, tries=12):
    payload = [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, m, p in calls]
    last = None
    for att in range(tries):
        try:
            j = S.post(next(_CYC), json=payload, timeout=90).json()
            if isinstance(j, dict):
                last = j; time.sleep(0.3); continue
            out, bad = {}, 0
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


def main():
    # reuse the EXACT blocks the TBILL NAV series used, so the alignment being tested is the same
    nav = pd.read_csv(OUT / "tbill_onchain_nav_daily.csv").dropna(subset=["block"])
    nav["date"] = pd.to_datetime(nav["date"])
    blocks = nav[["date", "block"]].astype({"block": int}).values.tolist()

    if OUT_CSV.exists():
        idx = pd.read_csv(OUT_CSV)
        print(f"[cache] {OUT_CSV.name} ({len(idx)} rows)")
    else:
        arg = SEL + USDC[2:].lower().rjust(64, "0")
        rows = []
        B = 60
        for i in range(0, len(blocks), B):
            sub = blocks[i:i + B]
            res = rpc_batch([(j, "eth_call", [{"to": POOL, "data": arg}, hex(int(b))])
                             for j, (_, b) in enumerate(sub)])
            for j, (d, b) in enumerate(sub):
                v = res.get(j)
                rows.append(dict(date=pd.Timestamp(d).date().isoformat(), block=int(b),
                                 income_index=int(v, 16) if isinstance(v, str) and len(v) > 2 else None))
            print(f"  aave index {i+len(sub)}/{len(blocks)}", end="\r", flush=True)
        print()
        with OUT_CSV.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["date", "block", "income_index"])
            w.writeheader(); w.writerows(rows)
        idx = pd.DataFrame(rows)
        print(f"wrote {OUT_CSV} ({len(rows)} rows)")

    idx = idx.dropna(subset=["income_index"])
    idx["date"] = pd.to_datetime(idx["date"])
    idx = idx.sort_values("date").set_index("date")
    idx["index"] = idx["income_index"].astype(float) / 1e27
    print(f"\nAave v3 USDC normalized-income index: {idx['index'].iloc[0]:.9f} -> "
          f"{idx['index'].iloc[-1]:.9f} over {len(idx)} days "
          f"({idx.index.min().date()} -> {idx.index.max().date()})")
    realized_total = idx["index"].iloc[-1] / idx["index"].iloc[0] - 1
    yrs = (idx.index[-1] - idx.index[0]).days / 365.25
    print(f"  REALISED on-chain USDC supply return: {realized_total*100:.4f}% over {yrs:.2f} yr "
          f"= {((1+realized_total)**(1/yrs)-1)*100:.4f}%/yr")

    # what the candidate's DeFiLlama-driven model says for the SAME pool over the SAME days
    d = json.loads((DEFI / "defillama_aave_v3_usdc_eth_aa70268e.json").read_text())["data"]
    df = pd.DataFrame(d)
    df["date"] = pd.to_datetime(df["timestamp"], format="mixed", utc=True).dt.tz_localize(None).dt.normalize()
    df = df.groupby("date", as_index=False).last().set_index("date")
    apy = df["apyBase"].reindex(idx.index).ffill(limit=3)

    for label, daily in (("APY convention (1+apy)^(1/365)-1  [the candidate's]",
                          (1 + apy / 100.0) ** (1 / 365.0) - 1),
                         ("APR convention apy/365            [the alternative]",
                          apy / 100.0 / 365.0)):
        for shift, sname in ((0, "same-day"), (1, "lagged 1d"), (-1, "led 1d")):
            s = daily.shift(shift).dropna()
            j = s.index.intersection(idx.index)
            model = float(np.prod(1 + s.reindex(j)) - 1)
            real = idx["index"].reindex(j).iloc[-1] / idx["index"].reindex(j).iloc[0] - 1
            err_bp_yr = (model - real) / yrs * 10000
            print(f"  {label:<52s} {sname:<10s} model {model*100:7.4f}% vs realised "
                  f"{real*100:7.4f}%  err {err_bp_yr:+7.2f} bp/yr")

    print("\nINTERPRETATION: the alignment/convention pair with the SMALLEST |err| is the correct")
    print("one. If 'same-day + APY' wins, DeFiLlama's date-t print is the rate observable ON t and")
    print("the candidate's compounding convention is right -- bug-classes (a) and (b) cleared by")
    print("on-chain ground truth rather than by inspection.")


if __name__ == "__main__":
    main()
