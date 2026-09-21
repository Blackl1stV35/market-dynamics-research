#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v5: sensitivity of the headline to modelling conventions (rounding, band, order-min on reductions, period-correct
min-notional, funding day attribution, rotation policy) using the independent ledger."""
import sys
sys.dont_write_bytecode = True
import os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L

R = json.load(open(os.path.join(os.path.dirname(HERE), "out", "crypto_500_results.json"), encoding="utf-8"))
EE = R["cost_basis_used"]["ee_engine_central_by_set_at_500"]
cc = R["cost_basis_used"]["cost_cases"]["central"]
CAP = 500.0
INP = {"A": L.load_inputs("A"), "B": L.load_inputs("B")}
SETS = {"ETH+BTC+SOL": ["ETH", "BTC", "SOL"], "ETH+BTC": ["ETH", "BTC"], "ETH+SOL": ["ETH", "SOL"], "ETH": ["ETH"]}


def go(sname, fund="A", **kw):
    pools = SETS[sname]
    res = L.simulate(INP[fund], pools, CAP, EE[sname], taker=cc["taker_bp"] * 1e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"],
                     arb_to_bn=cc["arb_to_bn"], **kw)
    m = L.metrics(res["eq"])
    S = res["S"]
    hedged_days = res["hedge_usd"]
    plc = res["place"].mean(axis=0)
    out = dict(end=m["end"], ann=m["ann_ret"] * 100, sharpe=m["sharpe"], mdd=m["max_dd"] * 100, rot=res["n_rot"], gm=res["n_gm_act"],
               fixed=S["rot_fix"], rebal=S["rebal"], lp=S["lp"], hedge=S["hedge"], fund=S["fund"],
               mincov=float(np.nanmin(res["cov_pre"])), neg=int((res["cov_pre"] < 0).sum()),
               placeable={p: float(x) for p, x in zip(sname.split("+"), plc)}, trade_days=int(res["trade_days"].sum()))
    return out, res


def show(tag, o):
    print(f"{tag:58s} end {o['end']:8.2f} ann {o['ann']:6.2f} sh {o['sharpe']:5.2f} mdd {o['mdd']:6.2f} rot {o['rot']:3d} gm {o['gm']:3d} "
          f"fixed {o['fixed']:6.2f} mincov {o['mincov']:7.3f} neg {o['neg']} plc {json.dumps({k: round(v, 3) for k, v in o['placeable'].items()})}")


results = {}
for sname in ("ETH+BTC", "ETH+BTC+SOL", "ETH+SOL", "ETH"):
    print("=" * 30, sname)
    base, _ = go(sname, mode="exec", band=0.10)
    show("headline convention (today filters, nearest, band10, fund A)", base)
    results[f"{sname}|base"] = base
    for tag, kw, fund in [
        ("funding strict forward-exclusive (B)", dict(mode="exec", band=0.10), "B"),
        ("period-correct min-notional (BTC 5/100/50, ETH 5/20)", dict(mode="exec", band=0.10, filt="period"), "A"),
        ("period-correct + funding B", dict(mode="exec", band=0.10, filt="period"), "B"),
        ("reduce-only exempt from order-min", dict(mode="exec", band=0.10, reduce_exempt=True), "A"),
        ("period-correct + reduce-only exempt", dict(mode="exec", band=0.10, filt="period", reduce_exempt=True), "A"),
        ("rounding floor (never over-hedge)", dict(mode="exec", band=0.10, rounding="floor"), "A"),
        ("rounding ceil (never under-hedge)", dict(mode="exec", band=0.10, rounding="ceil"), "A"),
        ("BTC min notional forced 100 all window", dict(mode="exec", band=0.10, min_notional_override={"ETH": 20.0, "BTC": 100.0, "SOL": 5.0}), "A"),
        ("BTC min notional forced 5 all window", dict(mode="exec", band=0.10, min_notional_override={"ETH": 5.0, "BTC": 5.0, "SOL": 5.0}), "A"),
        ("greedy rotation", dict(mode="exec", band=0.10, rot="greedy"), "A"),
        ("ideal (no lots), real fixed costs", dict(mode="ideal"), "A"),
        ("ideal, model $5 per rotation", dict(mode="ideal", fixed_const=5.0), "A"),
    ]:
        o, _ = go(sname, fund=fund, **kw)
        results[f"{sname}|{tag}"] = o
        show(tag, o)
json.dump(results, open(os.path.join(HERE, "v5_sensitivities.json"), "w"), indent=1)
