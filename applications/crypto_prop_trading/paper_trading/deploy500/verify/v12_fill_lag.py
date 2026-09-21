#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v12: proper execution-lag stress -- decide at the 00:00 snapshot, FILL at 01:00 (close of the 00:00 hourly bar), equity marked at 00:00.
The earlier mixed-time variant in v11 (perp measured 01:00->01:00 against a 00:00 GM mark) is NOT used for conclusions."""
import sys
sys.dont_write_bytecode = True
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L
import v1_inputs as V1

R = json.load(open(os.path.join(os.path.dirname(HERE), "out", "crypto_500_results.json"), encoding="utf-8"))
EE = R["cost_basis_used"]["ee_engine_central_by_set_at_500"]
cc = R["cost_basis_used"]["cost_cases"]["central"]
base = L.load_inputs("A")
P01 = np.zeros_like(base["PX"])
for j, s in enumerate(L.POOLS):
    rows = V1.perp_rows(s)
    for t in range(base["T"]):
        r = rows.get(int(base["ts"][t]) * 1000)
        P01[t, j] = r[3] if r else np.nan
assert np.isfinite(P01).all()
SETS = {"ETH+BTC": ["ETH", "BTC"], "ETH+BTC+SOL": ["ETH", "BTC", "SOL"]}
out = {}
for sname, pools in SETS.items():
    for tag, kw in (("base_fill_0000", {}), ("fill_0100_marks_0000", dict(pxf=P01))):
        for mode in ("exec", "ideal"):
            res = L.simulate(base, pools, 500.0, EE[sname], mode=mode, band=0.10, taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"], **kw)
            m = L.metrics(res["eq"])
            k = f"{sname}|{mode}|{tag}"
            out[k] = dict(end=m["end"], ann=m["ann_ret"] * 100, sharpe=m["sharpe"], mdd=m["max_dd"] * 100, rot=res["n_rot"], mincov=float(np.nanmin(res["cov_pre"])))
            print(f"{k:44s} end {m['end']:8.2f} ann {m['ann_ret']*100:6.2f} sharpe {m['sharpe']:5.2f} mdd {m['max_dd']*100:6.2f} rot {res['n_rot']} mincov {np.nanmin(res['cov_pre']):.3f}")
json.dump(out, open(os.path.join(HERE, "v12_results.json"), "w"), indent=1)
