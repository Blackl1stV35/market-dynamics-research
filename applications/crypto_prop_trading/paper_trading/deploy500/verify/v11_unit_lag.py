#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v11: (a) synthetic unit tests of sign/rounding/funding/tracking-error P&L; (b) execution-lag stress (fill at 01:00 instead of 00:00);
(c) stale-delta stress (delta one day old); (d) attribution comparison with the results JSON."""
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
out = {}

# ------------------------------------------------------------------ (a) synthetic unit tests (ETH only, coin step forced to 1.0 -> lot = $100 at price 100)
def synth(D, GM, PX, FU):
    T = len(D)
    return dict(T=T, ts=np.arange(T), dates=[f"2024-01-{i+1:02d}" for i in range(T)], D=np.array(D, float).reshape(T, 1).repeat(3, 1),
                GM=np.array(GM, float).reshape(T, 1).repeat(3, 1), PX=np.array(PX, float).reshape(T, 1).repeat(3, 1),
                FU=np.array(FU, float).reshape(T, 1).repeat(3, 1), HL=None)


# pure-delta-1 pool (GM behaves like the coin, D=1), capital 1000, no fees.  Day0: V=800, margin=200 -> target short 8.0 coins at 100.
# Force V=850 by changing capital: cap=1062.5 -> tgt0=212.5, gm=850 -> target 8.5 coins -> nearest lot count = 9 (over-hedge by 0.5 coin)
inp = synth([1.0, 1.0, 1.0], [100.0, 110.0, 121.0], [100.0, 110.0, 121.0], [0.001, 0.001, 0.001])
res = L.simulate(inp, ["ETH"], 1062.5, 0.0, mode="exec", taker=0.0, gm_action=0.0, bn_wd=0.0, arb_to_bn=0.0, band=0.0, lot_step_mult=1000.0,
                 min_notional_override={"ETH": 0.0, "BTC": 0.0, "SOL": 0.0})
q0 = res["qty"][0, 0]
# expected day1: LP +85 ; perp: -9 coins * (110-100) = -90 ; funding: +9 coins*100*0.001 = +0.9  -> net = -4.1 ; residual short 0.5 coin -> loses 5
S = res["S"]
tests = dict(qty_day0=float(q0), expected_qty_day0=-9.0, lp_day1_plus_day2=float(S["lp"]), hedge=float(S["hedge"]), fund=float(S["fund"]))
# day1 (100->110): lp = 850*0.10 = 85 ; hedge = -9*10 = -90 ; fund = +9*100*0.001 = 0.9
# then rebalance at day1: V = 935 ; target 9.35 short at 110 -> 8.5 coins... V/lot: 935/110 = 8.5 lots(coin) -> tl -> nearest 9 (8.5 rounds to 9) -> hold 9 (no trade)
# day2 (110->121): lp = 935*0.10 = 93.5; hedge = -9*11 = -99 ; fund = 9*110*0.001 = 0.99
exp_lp, exp_hedge, exp_fund = 85 + 93.5, -90 - 99, 0.9 + 0.99
tests.update(expected_lp=exp_lp, expected_hedge=exp_hedge, expected_fund=exp_fund)
tests["sign_ok"] = bool(abs(S["hedge"] - exp_hedge) < 1e-9 and abs(S["fund"] - exp_fund) < 1e-9 and abs(S["lp"] - exp_lp) < 1e-9)
# tracking-error P&L present in equity: equity change = lp + hedge + fund exactly (no costs) ; residual delta of +0.5 coin earned/lost (10 and 11) shows up as +/-
eq_change = res["eq"][-1] - res["eq"][0]
tests["equity_change"] = float(eq_change)
tests["expected_equity_change"] = float(exp_lp + exp_hedge + exp_fund)
tests["residual_delta_pnl_in_equity"] = float(exp_lp + exp_hedge - (-0.0) )
tests["over_hedge_costs_when_price_rises"] = bool(exp_lp + exp_hedge < 0)
out["unit_test_overhedge"] = tests
print(json.dumps(tests, indent=1))
# under-hedge check: capital such that target = 8.4 -> nearest 8 (under-hedge by 0.4): rising price -> positive residual P&L
res2 = L.simulate(inp, ["ETH"], 1050.0, 0.0, mode="exec", taker=0.0, gm_action=0.0, bn_wd=0.0, arb_to_bn=0.0, band=0.0, lot_step_mult=1000.0,
                  min_notional_override={"ETH": 0.0, "BTC": 0.0, "SOL": 0.0})
print("under-hedge: qty0", res2["qty"][0, 0], "lp+hedge", res2["S"]["lp"] + res2["S"]["hedge"])
out["unit_test_underhedge"] = dict(qty0=float(res2["qty"][0, 0]), lp_plus_hedge=float(res2["S"]["lp"] + res2["S"]["hedge"]))
# funding sign with negative rate: short PAYS
inp3 = synth([1.0, 1.0], [100.0, 100.0], [100.0, 100.0], [-0.002, -0.002])
r3 = L.simulate(inp3, ["ETH"], 1000.0, 0.0, mode="ideal", taker=0.0, gm_action=0.0, bn_wd=0.0, arb_to_bn=0.0)
print("negative funding: fund pnl (short pays)", r3["S"]["fund"])
out["unit_test_negative_funding"] = dict(fund=float(r3["S"]["fund"]), expected=-(800 * 0.002))

# ------------------------------------------------------------------ (d) attribution vs json
base = L.load_inputs("A")
SETS = {"ETH+BTC": ["ETH", "BTC"], "ETH+BTC+SOL": ["ETH", "BTC", "SOL"]}


def run(inp_, sname, **kw):
    return L.simulate(inp_, SETS[sname], 500.0, EE[sname], taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"], **kw)


att = {}
for sname in SETS:
    res = run(base, sname, mode="exec", band=0.10)
    j = R["variants"][f"exec__{sname.replace('+', '_')}"]["attribution_usd"]
    att[sname] = dict(mine=dict(lp=res["S"]["lp"], hedge=res["S"]["hedge"], fund=res["S"]["fund"], perp_cost=-res["S"]["rebal"], rot_prop=-res["S"]["rot_prop"], rot_fix=-res["S"]["rot_fix"]),
                      json=dict(lp=j["lp_pnl"], hedge=j["perp_hedge_pnl"], fund=j["funding_received"], perp_cost=j["perp_trading_cost"], rot_prop=j["rotation_proportional_cost"], rot_fix=j["rotation_fixed_cost"]))
out["attribution"] = att
print(json.dumps(att, indent=1))

# ------------------------------------------------------------------ (b) execution lag: fill at 01:00 (close of the 00:00 hourly bar)
P01 = np.zeros_like(base["PX"])
for j, s in enumerate(L.POOLS):
    rows = V1.perp_rows(s)
    for t in range(base["T"]):
        r = rows.get(int(base["ts"][t]) * 1000)
        P01[t, j] = r[3] if r else np.nan
assert np.isfinite(P01).all()
lag = dict(base)
lag["PX"] = P01
stale = dict(base)
Dl = base["D"].copy()
Dl[1:] = base["D"][:-1]
stale["D"] = Dl
res_l = {}
for sname in SETS:
    for tag, inp_ in (("base", base), ("fill_at_0100", lag), ("delta_one_day_stale", stale)):
        res = run(inp_, sname, mode="exec", band=0.10)
        m = L.metrics(res["eq"])
        res_l[f"{sname}|{tag}"] = dict(end=m["end"], ann=m["ann_ret"] * 100, sharpe=m["sharpe"], mdd=m["max_dd"] * 100, rot=res["n_rot"])
        print(f"{sname:12s} {tag:22s} end {m['end']:8.2f} ann {m['ann_ret']*100:6.2f} sharpe {m['sharpe']:5.2f} mdd {m['max_dd']*100:6.2f} rot {res['n_rot']}")
out["execution_lag_and_stale_delta"] = res_l
# how large is the 00:00 -> 01:00 move (bp) vs the hedge P&L scale
mv = np.abs(P01 / base["PX"] - 1) * 1e4
out["abs_move_0000_to_0100_bp_mean_by_pool"] = {s: float(mv[:, j].mean()) for j, s in enumerate(L.POOLS)}
print(out["abs_move_0000_to_0100_bp_mean_by_pool"])
json.dump(out, open(os.path.join(HERE, "v11_results.json"), "w"), indent=1)
