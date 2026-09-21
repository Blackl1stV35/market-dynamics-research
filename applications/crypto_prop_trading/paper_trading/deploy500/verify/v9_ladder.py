#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v9: re-run the capital ladder with the independent ledger; check the claimed thresholds.
claimed: ETH+BTC placeable>=95% from $434 ; 3 pools from $707 ; 3-pool fixed drag <1%/yr from $2,648 ; both from $2,648."""
import sys
sys.dont_write_bytecode = True
import os, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L

R = json.load(open(os.path.join(os.path.dirname(HERE), "out", "crypto_500_results.json"), encoding="utf-8"))
cc = R["cost_basis_used"]["cost_cases"]["central"]
E = json.load(open(os.path.join(HERE, "ee_table.json")))
grid = [c for c in E["grid"] if c <= 12000.0] + [25000.0, 50000.0, 100000.0, 250000.0]
grid = sorted(set(grid))
inp = L.load_inputs("A")
YRS = (inp["T"] - 1) / 365.0
SETS = {"ETH+BTC+SOL": ["ETH", "BTC", "SOL"], "ETH+BTC": ["ETH", "BTC"], "ETH+SOL": ["ETH", "SOL"], "ETH": ["ETH"]}
rows = []
t0 = time.time()
for c in grid:
    key = str(int(c))
    row = dict(capital=c)
    for sname, pools in SETS.items():
        ee = E["ee"][sname][key]
        r0 = L.simulate(inp, pools, c, ee, mode="exec", band=0.0, taker=cc["taker_bp"] * 1e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"])
        plc = r0["place"].mean(axis=0)
        trk = (np.abs(r0["hedge_usd"] - r0["target_usd"]) / np.maximum(r0["target_usd"], 1e-12)).mean(axis=0) * 1e4
        row[sname] = dict(min_placeable=float(plc.min()), placeable={p: float(x) for p, x in zip(pools, plc)}, max_track_bp=float(trk.max()))
        if sname in ("ETH+BTC+SOL", "ETH+BTC"):
            r1 = L.simulate(inp, pools, c, ee, mode="exec", band=0.10, taker=cc["taker_bp"] * 1e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"])
            row[sname]["fixed_drag_pct_yr"] = float(r1["S"]["rot_fix"] / YRS / c * 100)
            row[sname]["rot"] = r1["n_rot"]
            row[sname]["end_per_dollar"] = float(r1["eq"][-1] / c)
            row[sname]["ann_pct"] = float(L.metrics(r1["eq"])["ann_ret"] * 100)
    rows.append(row)
    if len(rows) % 20 == 0:
        print(f"{len(rows)}/{len(grid)} done, {time.time()-t0:.0f}s", flush=True)


def first_stable(flags):
    k = None
    for i in range(len(rows) - 1, -1, -1):
        if flags[i]:
            k = i
        else:
            break
    return rows[k]["capital"] if k is not None else None


def first_any(flags):
    for i, f in enumerate(flags):
        if f:
            return rows[i]["capital"]
    return None


thr = {}
for sname in SETS:
    f95 = [r[sname]["min_placeable"] >= 0.95 - 1e-12 for r in rows]
    f99 = [r[sname]["min_placeable"] >= 0.99 - 1e-12 for r in rows]
    ftk = [r[sname]["max_track_bp"] <= 1000 for r in rows]
    thr[sname] = dict(placeable95_stable=first_stable(f95), placeable95_first_any=first_any(f95), placeable99_stable=first_stable(f99),
                      track_le10pct_stable=first_stable(ftk))
for sname in ("ETH+BTC+SOL", "ETH+BTC"):
    fd = [r[sname]["fixed_drag_pct_yr"] < 1.0 for r in rows]
    thr[sname]["fixed_drag_lt1pct_stable"] = first_stable(fd)
    thr[sname]["fixed_drag_lt1pct_first_any"] = first_any(fd)
out = dict(thresholds=thr, rows=rows, grid_used=grid)
json.dump(out, open(os.path.join(HERE, "v9_ladder.json"), "w"), indent=1)
print(json.dumps(thr, indent=1))
claimed = R["headline"]["thresholds"]
print("claimed:", {k: v for k, v in claimed["smallest_capital_by_pool_set_stable"].items()}, claimed["both_executable_95pct_and_fixed_drag_below_1pct_central"])
print("claimed fixed-drag thresholds:", {k: claimed[k]["smallest_capital_stable"] for k in claimed if k.startswith("fixed_cost_drag")})
# neighbourhood table around the claimed thresholds
for c in (350, 400, 413, 434, 450, 478, 500, 600, 650, 707, 750, 819, 948, 1153, 2000, 2400, 2648, 2900, 5000, 6080, 10000):
    for r in rows:
        if r["capital"] == float(c):
            print(c, "ETH+BTC plc", round(r["ETH+BTC"]["min_placeable"], 3), "3pool plc", round(r["ETH+BTC+SOL"]["min_placeable"], 3),
                  "3pool drag", round(r["ETH+BTC+SOL"]["fixed_drag_pct_yr"], 3), "EB drag", round(r["ETH+BTC"]["fixed_drag_pct_yr"], 3),
                  "3pool ann%", round(r["ETH+BTC+SOL"]["ann_pct"], 2), "EB ann%", round(r["ETH+BTC"]["ann_pct"], 2))
