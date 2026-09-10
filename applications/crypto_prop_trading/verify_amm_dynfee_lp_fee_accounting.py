#!/usr/bin/env python
"""INDEPENDENT cross-check of the dynamic-fee test's LP fee accounting (bug class: fee sign/scale).

The main script computes every fee itself as tier x |amount_in| from the RAW amount columns and
values it with the Binance external price.  This script recomputes the SAME quantity down a
completely different code path: it uses the fee0/fee1/usd0/usd1 columns of the pre-existing
`table/` built by paper_candidate_concentrated_liquidity_optimal_range_lp.py, which were validated
ON-CHAIN against feeGrowthGlobal{0,1}X128 (data/uniswap_v3_lp/fee_convention_check_USDC_WETH_005.json).

If the two agree, the $250k LP's historical fee income -- the denominator of every "fee difference"
number in the headline -- is right.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_amm_inventory_conditioned_dynamic_fee as dyn   # noqa: E402
import paper_candidate_concentrated_liquidity_optimal_range_lp as clc  # noqa: E402

KEY = sys.argv[1] if len(sys.argv) > 1 else "USDC_WETH_005"
DAY = 86_400


def main():
    p = dyn.POOLS[KEY]
    d0, d1 = p["d0"], p["d1"]
    P0d = 10.0 ** d0
    tier = p["fee_ppm"] / 1e6
    tdir = dyn.DATA / KEY / "table"
    if not tdir.exists():
        print(f"no table/ for {KEY} -- skip"); return 0
    T = {c: np.load(tdir / f"{c}.npy", mmap_mode="r") for c in ("ts", "liq", "fee0", "fee1", "usd0", "usd1", "sqrtp")}
    A = dyn.prep_pool(KEY, "TYPICAL")
    N = len(T["ts"])
    assert N == len(A["ts"]), (N, len(A["ts"]))
    # daily L_own from the REAL midnight pool state, exactly as the engine does it
    d_first = int(A["ts"][0]) // DAY
    d_last = int(A["ts"][N - 1]) // DAY
    nb = d_last - d_first + 2
    bts = (np.arange(nb, dtype=np.int64) + d_first) * DAY
    u0_b, pe_b, _ = dyn.ext_pair(p, bts)
    ts = np.asarray(A["ts"])
    j = np.clip(np.searchsorted(ts, bts, side="left"), 0, N - 1)
    s_real_b = np.asarray(A["s_pre"])[j]
    L_own_b = dyn.CAPITAL * s_real_b * P0d / (2.0 * np.where(u0_b > 0, u0_b, 1.0))
    day_of = (ts // DAY - d_first).astype(np.int64)
    tot_a = tot_b = 0.0
    B = 1_000_000
    for i in range(0, N, B):
        sl = slice(i, min(i + B, N))
        L = np.asarray(A["L"][sl], float)
        Lo = L_own_b[day_of[sl]]
        share = Lo / (Lo + L)
        # (A) main-script path: tier x |amount_in|, valued with the BINANCE external price
        a0 = np.asarray(A["a0"][sl], float); a1 = np.asarray(A["a1"][sl], float)
        u0 = np.asarray(A["u0"][sl], float); pe = np.asarray(A["pext"][sl], float)
        fA = np.where(a0 > 0, a0 * tier * u0, a1 * tier * pe * u0)
        # (B) independent path: the on-chain-validated fee0/fee1 columns, valued with the table's
        #     own POOL-derived usd0/usd1 (a different price source as well as a different fee source)
        fB = (np.asarray(T["fee0"][sl], float) * np.asarray(T["usd0"][sl], float)
              + np.asarray(T["fee1"][sl], float) * np.asarray(T["usd1"][sl], float))
        ok = np.asarray(A["ok"][sl], np.int8).astype(bool)
        tot_a += float((fA * share)[ok].sum()); tot_b += float((fB * share)[ok].sum())
    out = dict(pool=KEY, n_swaps=int(N),
               lp_fee_usd_main_path=tot_a, lp_fee_usd_independent_path=tot_b,
               ratio=tot_a / tot_b if tot_b else float("nan"),
               note="path A = tier x |amount_in| x Binance price (main script); path B = on-chain-validated "
                    "fee0/fee1 columns x pool-derived usd0/usd1 (concentrated-liquidity script's table)")
    print(json.dumps(out, indent=1))
    (dyn.RES / f"verify_lp_fee_accounting_{KEY}.json").write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
