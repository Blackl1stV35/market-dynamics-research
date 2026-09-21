#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v10: (a) capital-jitter of the headline return (lot-rounding noise); (b) period-correct-filter ladder; (c) claimed drag thresholds by cost case."""
import sys
sys.dont_write_bytecode = True
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L

R = json.load(open(os.path.join(os.path.dirname(HERE), "out", "crypto_500_results.json"), encoding="utf-8"))
cc = R["cost_basis_used"]["cost_cases"]["central"]
E = json.load(open(os.path.join(HERE, "ee_table.json")))
LD = json.load(open(os.path.join(HERE, "v9_ladder.json")))
rows = LD["rows"]
out = {}
# (a) jitter of ann return across neighbouring capitals (same strategy, only lot rounding + path differ)
for sname in ("ETH+BTC", "ETH+BTC+SOL"):
    for lo, hi in ((450, 800), (700, 1500), (1500, 6000)):
        v = np.array([r[sname]["ann_pct"] for r in rows if lo <= r["capital"] <= hi])
        e = np.array([r[sname]["end_per_dollar"] * 500 for r in rows if lo <= r["capital"] <= hi])
        out[f"jitter_{sname}_{lo}-{hi}"] = dict(n=int(len(v)), ann_mean=float(v.mean()), ann_sd=float(v.std(ddof=1)), ann_min=float(v.min()), ann_max=float(v.max()),
                                                end_per_500_min=float(e.min()), end_per_500_max=float(e.max()))
        print(f"jitter {sname:12s} {lo}-{hi}: n={len(v)} ann mean {v.mean():.2f} sd {v.std(ddof=1):.2f} min {v.min():.2f} max {v.max():.2f}  end-per-$500 {e.min():.0f}..{e.max():.0f}")
# (b) period-correct filters
inp = L.load_inputs("A")
SETS = {"ETH+BTC+SOL": ["ETH", "BTC", "SOL"], "ETH+BTC": ["ETH", "BTC"], "ETH+SOL": ["ETH", "SOL"], "ETH": ["ETH"]}
caps = [300, 400, 500, 600, 700, 850, 1000, 1200, 1500, 2000, 2500, 3000, 4000, 5000, 6500, 8000, 10000, 15000]
pc = {}
for c in caps:
    key = str(int(c))
    kk = min(E["ee"]["ETH+BTC"].keys(), key=lambda s: abs(float(s) - c))
    pc[c] = {}
    for sname, pools in SETS.items():
        ee = E["ee"][sname][kk]
        r0 = L.simulate(inp, pools, float(c), ee, mode="exec", band=0.0, filt="period", taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"])
        plc = r0["place"].mean(axis=0)
        pc[c][sname] = dict(min_placeable=float(plc.min()), btc=float(plc[pools.index("BTC")]) if "BTC" in pools else None)
    print(c, {s: round(pc[c][s]["min_placeable"], 3) for s in SETS})
out["period_correct_placeable"] = pc
# (c) claimed fixed-drag thresholds by cost case (from crypto_500 JSON)
thr = R["capital_ladder_thresholds"]
out["claimed_fixed_drag_thresholds"] = {k: v["smallest_capital_stable"] for k, v in thr.items() if k.startswith("fixed_cost_drag")}
print(out["claimed_fixed_drag_thresholds"])
json.dump(out, open(os.path.join(HERE, "v10_results.json"), "w"), indent=1)
