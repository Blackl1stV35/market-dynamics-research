#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v7: (3) $5-per-rotation vs real per-action costs decomposition; (5) bootstrap re-implementation and stress of the P(final<500)=0 statement."""
import sys
sys.dont_write_bytecode = True
import os, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v3_ledger as L

R = json.load(open(os.path.join(os.path.dirname(HERE), "out", "crypto_500_results.json"), encoding="utf-8"))
EE = R["cost_basis_used"]["ee_engine_central_by_set_at_500"]
cc = R["cost_basis_used"]["cost_cases"]["central"]
CAP = 500.0
inp = L.load_inputs("A")
SETS = {"ETH+BTC": ["ETH", "BTC"], "ETH+BTC+SOL": ["ETH", "BTC", "SOL"]}
out = {}


def run(sname, **kw):
    return L.simulate(inp, SETS[sname], CAP, EE[sname], taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"], **kw)


# ------------------------------------------------------------------ (3) cost decomposition, 3-pool ideal
rows = []
for c in (0.0, 0.5, 1.0, 1.283, 2.0, 3.0, 4.0, 5.0):
    res = run("ETH+BTC+SOL", mode="ideal", fixed_const=c)
    m = L.metrics(res["eq"])
    rows.append(dict(flat_usd_per_rotation=c, end=m["end"], rot=res["n_rot"], fixed_total=res["S"]["rot_fix"], ann=m["ann_ret"] * 100, sharpe=m["sharpe"]))
real = run("ETH+BTC+SOL", mode="ideal")
m_real = L.metrics(real["eq"])
rows.append(dict(flat_usd_per_rotation="real per-action (n*0.40+0.20 / n*0.40+0.03)", end=m_real["end"], rot=real["n_rot"], fixed_total=real["S"]["rot_fix"],
                 ann=m_real["ann_ret"] * 100, sharpe=m_real["sharpe"]))
out["flat_cost_sweep_3pool_ideal"] = rows
for r in rows:
    print(r)
# realised average real fixed cost per rotation, split by direction
fx_deposit, fx_withdraw = 3 * cc["gm_action"] + cc["bn_wd"], 3 * cc["gm_action"] + cc["arb_to_bn"]
nd = int(sum(1 for t in range(inp["T"]) if real["rot_day"][t] and real["bal"][t] is not None))
print("per-rotation real fixed cost (3 pools): deposit-to-GM", fx_deposit, " withdraw-from-GM", fx_withdraw)
# count deposit/withdraw rotations in the real run by sign of change in sum V ... reconstruct from cost: fixed_total = a*fx_dep + b*fx_wd, a+b = n_rot
a_plus_b = real["n_rot"]
# solve for a (deposits): fixed_total = a*fx_deposit + (n-a)*fx_withdraw
a = (real["S"]["rot_fix"] - a_plus_b * fx_withdraw) / (fx_deposit - fx_withdraw)
print("deposits", a, "withdrawals", a_plus_b - a, "mean fixed/rotation", real["S"]["rot_fix"] / a_plus_b)
out["real_rotation_mix_3pool_ideal"] = dict(n=a_plus_b, deposits=a, withdrawals=a_plus_b - a, mean_fixed=real["S"]["rot_fix"] / a_plus_b)
# decomposition of the 812.40 - 432.03 gap
m5 = run("ETH+BTC+SOL", mode="ideal", fixed_const=5.0)
mm5 = L.metrics(m5["eq"])
gap = m_real["end"] - mm5["end"]
S5, S0 = m5["S"], real["S"]
dec = dict(gap_end_equity=gap,
           fixed_cost_totals=dict(model5=S5["rot_fix"], real=S0["rot_fix"], diff=S5["rot_fix"] - S0["rot_fix"]),
           rotations=dict(model5=m5["n_rot"], real=real["n_rot"]),
           of_which_price_per_rotation_effect=real["n_rot"] * (5.0 - S0["rot_fix"] / real["n_rot"]),
           of_which_extra_rotations_effect=(m5["n_rot"] - real["n_rot"]) * 5.0,
           other_components_diff=dict(lp=S0["lp"] - S5["lp"], hedge=S0["hedge"] - S5["hedge"], fund=S0["fund"] - S5["fund"],
                                     rebal=-(S0["rebal"] - S5["rebal"]), rot_prop=-(S0["rot_prop"] - S5["rot_prop"])))
out["decomposition_432_vs_812"] = dec
print(json.dumps(dec, indent=1))
# GM actions per rotation
out["gm_actions_per_rotation"] = dict(prop_3pool=real["n_gm_act"] / real["n_rot"], prop_ethbtc=run("ETH+BTC", mode="ideal")["n_gm_act"] / run("ETH+BTC", mode="ideal")["n_rot"])

# ------------------------------------------------------------------ (5) bootstrap
ex = run("ETH+BTC", mode="exec", band=0.10)
eq = ex["eq"]
r = eq[1:] / eq[:-1] - 1
dates = ex["dates"]


def boot(rr, horizon=365, n_paths=4000, block=20, seed=12345, start=500.0, shift=0.0):
    rr = np.asarray(rr, float) + shift
    n = len(rr)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(horizon / block))
    st = rng.integers(0, n, size=(n_paths, nb))
    ii = ((st[:, :, None] + np.arange(block)[None, None, :]) % n).reshape(n_paths, -1)[:, :horizon]
    path = start * np.cumprod(1.0 + rr[ii], axis=1)
    e0 = np.concatenate([np.full((n_paths, 1), start), path], axis=1)
    pk = np.maximum.accumulate(e0, axis=1)
    dd = 1 - e0 / pk
    fin = path[:, -1]
    return dict(p05=float(np.percentile(fin, 5)), p50=float(np.percentile(fin, 50)), p95=float(np.percentile(fin, 95)),
                p_lt_start=float((fin < start).mean()), p_mdd_gt_30=float((dd.max(axis=1) > 0.30).mean()),
                mdd_p50=float(np.percentile(dd.max(axis=1), 50) * 100), mdd_p95=float(np.percentile(dd.max(axis=1), 95) * 100))


bt = {}
bt["reproduce_full_sample"] = boot(r)
bt["claimed_full_sample_(json)"] = dict(p05=R["fan"]["variants"]["exec__ETH_BTC"]["by_horizon"]["365"]["equity_final_percentiles"]["p05"],
                                        p50=R["fan"]["variants"]["exec__ETH_BTC"]["by_horizon"]["365"]["equity_final_percentiles"]["p50"],
                                        p95=R["fan"]["variants"]["exec__ETH_BTC"]["by_horizon"]["365"]["equity_final_percentiles"]["p95"],
                                        p_lt_start=R["fan"]["variants"]["exec__ETH_BTC"]["by_horizon"]["365"]["p_final_below_start"])
d = {y: np.array([i for i, dd_ in enumerate(dates[1:]) if dd_[:4] == y]) for y in ("2023", "2024", "2025", "2026")}
bt["only_2025_2026_returns"] = boot(r[np.concatenate([d["2025"], d["2026"]])])
bt["only_2026_returns"] = boot(r[d["2026"]])
bt["only_2025_returns"] = boot(r[d["2025"]])
bt["only_2024_returns"] = boot(r[d["2024"]])
bt["last_365_returns"] = boot(r[-365:])
bt["last_180_returns"] = boot(r[-180:])
# mean-uncertainty: shift the daily mean down by k standard errors of the mean (se of the full-sample mean)
se_day = r.std(ddof=1) / math.sqrt(len(r))
for k in (1, 2, 3, 4, 5):
    bt[f"mean_shifted_down_{k}_se"] = boot(r, shift=-k * se_day)
bt["demeaned_null"] = boot(r - r.mean() + 0.0)
bt["block_1_iid"] = boot(r, block=1)
bt["block_60"] = boot(r, block=60)
bt["se_mean_daily"] = float(se_day)
bt["annual_mean_pct"] = float(r.mean() * 365 * 100)
bt["annualised_mean_shift_per_se_pct"] = float(se_day * 365 * 100)
out["bootstrap"] = bt
for k, v in bt.items():
    if isinstance(v, dict):
        print(f"{k:32s}", {a: round(b, 4) for a, b in v.items()})
# last-365 and last-252 realised
out["last_365d_realised_return_pct"] = float((eq[-1] / eq[-366] - 1) * 100)
out["last_180d_realised_return_pct"] = float((eq[-1] / eq[-181] - 1) * 100)
out["last_90d_realised_return_pct"] = float((eq[-1] / eq[-91] - 1) * 100)
print("last 365/180/90d realised %:", out["last_365d_realised_return_pct"], out["last_180d_realised_return_pct"], out["last_90d_realised_return_pct"])
json.dump(out, open(os.path.join(HERE, "v7_results.json"), "w"), indent=1)
