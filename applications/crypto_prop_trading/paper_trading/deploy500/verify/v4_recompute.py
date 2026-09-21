#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v4: independent recompute of the headline variants, identity checks, and path comparison against crypto_500_equity.csv."""
import sys
sys.dont_write_bytecode = True
import os, json, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L

OUT500 = os.path.join(os.path.dirname(HERE), "out")
R = json.load(open(os.path.join(OUT500, "crypto_500_results.json"), encoding="utf-8"))
EE = R["cost_basis_used"]["ee_engine_central_by_set_at_500"]          # cost basis in the results JSON
SETS = {"ETH+BTC+SOL": ["ETH", "BTC", "SOL"], "ETH+BTC": ["ETH", "BTC"], "ETH+SOL": ["ETH", "SOL"], "ETH": ["ETH"]}
cc = R["cost_basis_used"]["cost_cases"]["central"]
CAP = 500.0
inp = L.load_inputs("A")


def slug(s):
    return s.replace("+", "_")


def entry_cost(pools, ee):
    P = [L.POOLS.index(p) for p in pools]
    n = len(P)
    tgt0 = L.MF * np.sum(np.abs(inp["D"][0, P]) * (CAP / n))
    return (CAP - tgt0) * ee


def run(name, pools, mode, **kw):
    ee = EE["+".join(pools)] if "+".join(pools) in EE else EE[name]
    res = L.simulate(inp, pools, CAP, ee, mode=mode, taker=cc["taker_bp"] * 1e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"],
                     arb_to_bn=cc["arb_to_bn"], **kw)
    m = L.metrics(res["eq"])
    S = res["S"]
    resid = res["eq"][-1] - (CAP - entry_cost(pools, ee) + S["lp"] + S["hedge"] + S["fund"] - S["rebal"] - S["rot_prop"] - S["rot_fix"])
    m.update(n_rot=res["n_rot"], n_gm=res["n_gm_act"], fixed=S["rot_fix"], rot_prop=S["rot_prop"], rebal=S["rebal"], lp=S["lp"],
             hedge=S["hedge"], fund=S["fund"], identity_residual_usd=float(resid),
             min_cov_pre=float(np.nanmin(res["cov_pre"])), neg_days=int((res["cov_pre"] < 0).sum()), lt05=int((res["cov_pre"] < 0.05).sum()),
             lt25=int((res["cov_pre"] < 0.25).sum()), min_cov_post=float(np.nanmin(res["cov_post"])))
    return res, m


rows = {}
paths = {}
spec = [("ideal_model5", "ETH+BTC+SOL", "ideal", dict(fixed_const=5.0)), ("ideal_real", "ETH+BTC+SOL", "ideal", {}),
        ("exec", "ETH+BTC+SOL", "exec", dict(band=0.10)),
        ("ideal_model5", "ETH+BTC", "ideal", dict(fixed_const=5.0)), ("ideal_real", "ETH+BTC", "ideal", {}),
        ("exec", "ETH+BTC", "exec", dict(band=0.10)),
        ("exec", "ETH+SOL", "exec", dict(band=0.10)), ("ideal_real", "ETH+SOL", "ideal", {}),
        ("exec", "ETH", "exec", dict(band=0.10)), ("ideal_real", "ETH", "ideal", {}),
        ("exec_band00", "ETH+BTC", "exec", dict(band=0.0)), ("exec_band00", "ETH+BTC+SOL", "exec", dict(band=0.0)),
        ("exec_band20", "ETH+BTC", "exec", dict(band=0.20)), ("exec_band30", "ETH+BTC", "exec", dict(band=0.30))]
for kind, sname, mode, kw in spec:
    res, m = run(sname, SETS[sname], mode, **kw)
    key = f"{kind}__{slug(sname)}"
    rows[key] = m
    paths[key] = res["eq"]

# ---- compare with claimed
comp = {}
for key, m in rows.items():
    c = R["variants"].get(key)
    if c is None:
        continue
    cm = c["metrics"]
    comp[key] = dict(
        end=(m["end"], c["equity_end"]), ann_pct=(m["ann_ret"] * 100, cm["ann_ret"] * 100), sharpe=(m["sharpe"], cm["sharpe"]),
        mdd_pct=(m["max_dd"] * 100, cm["max_dd"] * 100), rot=(m["n_rot"], c["n_rotations"]), gm_actions=(m["n_gm"], c["n_gm_actions"]),
        fixed=(m["fixed"], c["fixed_cost_usd_total"]), min_cov_pre=(m["min_cov_pre"], c["min_margin_coverage_pre_rotation"]),
        neg_days=(m["neg_days"], c["days_coverage_pre_below_0_margin_exhausted"]))
# ---- path comparison
with open(os.path.join(OUT500, "crypto_500_equity.csv"), newline="") as f:
    rd = csv.reader(f)
    hdr = next(rd)
    cols = {h: [] for h in hdr}
    for row in rd:
        for h, v in zip(hdr, row):
            cols[h].append(v)
pathdiff = {}
for key, eq in paths.items():
    if key in cols:
        theirs = np.array(cols[key], float)
        pathdiff[key] = dict(max_abs_diff_usd=float(np.max(np.abs(theirs - eq))), end_theirs=float(theirs[-1]), end_mine=float(eq[-1]))
json.dump(dict(mine=rows, compare=comp, pathdiff=pathdiff), open(os.path.join(HERE, "v4_results.json"), "w"), indent=1)

print(f"{'variant':30s} {'end mine/claimed':>22s} {'ann%':>15s} {'sharpe':>13s} {'mdd%':>13s} {'rot':>9s} {'gmact':>9s} {'fixed$':>16s} {'minCovPre':>17s} neg")
for k, c in comp.items():
    print(f"{k:30s} {c['end'][0]:10.2f}/{c['end'][1]:9.2f} {c['ann_pct'][0]:7.2f}/{c['ann_pct'][1]:6.2f} {c['sharpe'][0]:6.3f}/{c['sharpe'][1]:6.3f} "
          f"{c['mdd_pct'][0]:6.3f}/{c['mdd_pct'][1]:6.3f} {c['rot'][0]:3d}/{c['rot'][1]:3d} {c['gm_actions'][0]:4d}/{c['gm_actions'][1]:4d} "
          f"{c['fixed'][0]:7.2f}/{c['fixed'][1]:7.2f} {c['min_cov_pre'][0]:8.4f}/{c['min_cov_pre'][1]:8.4f} {c['neg_days'][0]}/{c['neg_days'][1]}")
print("identity residuals (USD):", {k: round(m["identity_residual_usd"], 9) for k, m in rows.items()})
print("path diffs:", {k: round(v["max_abs_diff_usd"], 6) for k, v in pathdiff.items()})
