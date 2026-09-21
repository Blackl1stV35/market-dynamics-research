#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v13: signed tracking error of the executable hedge, fixed-cost drag at $500 vs $250k (recomputed), funding/regime share."""
import sys
sys.dont_write_bytecode = True
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L

R = json.load(open(os.path.join(os.path.dirname(HERE), "out", "crypto_500_results.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "ee_table.json")))
EE = R["cost_basis_used"]["ee_engine_central_by_set_at_500"]
cc = R["cost_basis_used"]["cost_cases"]["central"]
inp = L.load_inputs("A")
YRS = (inp["T"] - 1) / 365.0
out = {}
for sname, pools in {"ETH+BTC": ["ETH", "BTC"], "ETH+BTC+SOL": ["ETH", "BTC", "SOL"]}.items():
    res = L.simulate(inp, pools, 500.0, EE[sname], mode="exec", band=0.10, taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"])
    H, N = res["hedge_usd"], res["target_usd"]
    st = {}
    for k, p in enumerate(pools):
        e = (H[:, k] - N[:, k]) / np.maximum(N[:, k], 1e-9)
        st[p] = dict(mean_signed_err_pct=float(e.mean() * 100), mean_abs_err_pct=float(np.abs(e).mean() * 100), median_abs_err_pct=float(np.median(np.abs(e)) * 100),
                     share_over_gt25=float((e > 0.25).mean()), share_under_gt25=float((e < -0.25).mean()), share_within10=float((np.abs(e) <= 0.10).mean()),
                     hedge_usd_median=float(np.median(H[:, k])), target_usd_median=float(np.median(N[:, k])))
    eq = res["eq"]
    out[sname] = dict(tracking=st, mean_equity=float(eq.mean()), fixed_drag_pct_of_initial=float(res["S"]["rot_fix"] / YRS / 500 * 100),
                      fixed_drag_pct_of_mean_equity=float(res["S"]["rot_fix"] / YRS / eq.mean() * 100),
                      total_cost_pct_yr=float((res["S"]["rot_fix"] + res["S"]["rebal"] + res["S"]["rot_prop"]) / YRS / 500 * 100),
                      gross_alpha=dict(lp_plus_hedge=res["S"]["lp"] + res["S"]["hedge"], funding=res["S"]["fund"],
                                       costs=-(res["S"]["rot_fix"] + res["S"]["rebal"] + res["S"]["rot_prop"]),
                                       funding_share_of_net=float(res["S"]["fund"] / (eq[-1] - eq[0]))))
    print(sname, json.dumps(out[sname], indent=1))
# $250k recompute (real per-action costs, ideal and exec)
for mode, kw in (("ideal", {}), ("exec", dict(band=0.10))):
    r = L.simulate(inp, ["ETH", "BTC", "SOL"], 250000.0, E["ee"]["ETH+BTC+SOL"]["250000"], mode=mode, taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"], **kw)
    out[f"3pool_250k_{mode}_real_cost"] = dict(rot=r["n_rot"], fixed_total=r["S"]["rot_fix"], drag_pct_yr=float(r["S"]["rot_fix"] / YRS / 250000 * 100),
                                              ann=L.metrics(r["eq"])["ann_ret"] * 100, sharpe=L.metrics(r["eq"])["sharpe"])
    print("250k", mode, out[f"3pool_250k_{mode}_real_cost"])
tab = R["rotation_and_fixed_cost_drag_table"]["rows"]
out["json_drag_table"] = [dict(label=r["label"], rot=r["n_rotations"], drag=r["fixed_cost_drag_pct_per_year"], ann=r["ann_ret"]) for r in tab]
for r in out["json_drag_table"]:
    print(r)
json.dump(out, open(os.path.join(HERE, "v13_results.json"), "w"), indent=1)
