#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""v6: intraday margin test, tracking error by price level, attribution, Sharpe meaning, rolling windows, per-year."""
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
HL = inp["HL"]                                   # [day, hour, pool(ETH,BTC,SOL), (high, low)]
dates = inp["dates"]
SETS = {"ETH+BTC": ["ETH", "BTC"], "ETH+BTC+SOL": ["ETH", "BTC", "SOL"], "ETH+SOL": ["ETH", "SOL"], "ETH": ["ETH"]}
out = {}


def run(sname, **kw):
    return L.simulate(inp, SETS[sname], CAP, EE[sname], taker=5e-4, gm_action=cc["gm_action"], bn_wd=cc["bn_wd"], arb_to_bn=cc["arb_to_bn"], **kw)


# ---------------------------------------------------------------- 1. margin coverage: daily-snapshot and intraday
def intraday(res, pools):
    P = [L.POOLS.index(p) for p in pools]
    T = inp["T"]
    qty = res["qty"]                             # coin qty after the day-t roll (held over day t -> t+1)
    px0 = inp["PX"][:, P]
    balp = res["bal"]                            # margin balance after the day-t roll/rotation
    notional = np.abs(qty * px0).sum(axis=1)
    worst_bal = np.full(T, np.nan)
    for t in range(T - 1):
        # hours 0..23 of day t (bars opening at t+0h .. t+23h) -- hour bar high/low of that hour
        loss_h = np.zeros(24)
        for k, i in enumerate(P):
            q = qty[t, k]
            hi = HL[t, :, i, 0]
            lo = HL[t, :, i, 1]
            ext = hi if q < 0 else lo            # adverse extreme for the position
            loss_h += q * (ext - px0[t, k])      # worst per-pool per-hour unrealised P&L (short: q<0 * (hi - p0) <= 0 when hi>p0)
        worst_bal[t] = balp[t] + np.nanmin(np.minimum(loss_h, 0.0)) if np.isfinite(loss_h).all() else np.nan
    return notional, worst_bal


for sname in ("ETH+BTC", "ETH+BTC+SOL", "ETH+SOL", "ETH"):
    res = run(sname, mode="exec", band=0.10)
    notional, wb = intraday(res, SETS[sname])
    ok = np.isfinite(wb) & (notional > 0)
    frac = wb[ok] / notional[ok]
    cov_pre = res["cov_pre"]
    need = 0.2 * notional
    out[sname] = dict(
        daily_snapshot=dict(min_cov_pre=float(np.nanmin(cov_pre)), days_cov_pre_lt0=int((cov_pre < 0).sum()),
                            days_lt_0p05=int((cov_pre < 0.05).sum()), days_lt_0p25=int((cov_pre < 0.25).sum()),
                            days_lt_0p5=int((cov_pre < 0.5).sum()), n=int(len(cov_pre))),
        post_rotation_bal_over_notional=dict(min=float(np.min(res["bal"][notional > 0] / notional[notional > 0])),
                                             p05=float(np.percentile(res["bal"][notional > 0] / notional[notional > 0], 5)),
                                             median=float(np.median(res["bal"][notional > 0] / notional[notional > 0]))),
        intraday_hourly_worst=dict(min_buffer_over_notional=float(frac.min()), days_below_0=int((frac < 0).sum()),
                                   days_below_0p5pct=int((frac < 0.005).sum()), days_below_1pct=int((frac < 0.01).sum()),
                                   days_below_2p5pct=int((frac < 0.025).sum()), n=int(ok.sum())))
    print(sname, json.dumps(out[sname]))

# largest adverse daily / intraday moves of the coins over the window
mv = {}
for j, s in enumerate(L.POOLS):
    px = inp["PX"][:, j]
    r = px[1:] / px[:-1] - 1
    hi = np.nanmax(HL[:-1, :, j, 0], axis=1)
    lo = np.nanmin(HL[:-1, :, j, 1], axis=1)
    up_intra = hi / px[:-1] - 1
    mv[s] = dict(max_close_to_close_up=float(r.max()), p99_up=float(np.percentile(r, 99)), max_intraday_up_from_open=float(up_intra.max()),
                 p99_intraday_up=float(np.percentile(up_intra, 99)), days_intraday_up_gt_5pct=int((up_intra > 0.05).sum()),
                 days_intraday_up_gt_10pct=int((up_intra > 0.10).sum()), max_intraday_down=float((lo / px[:-1] - 1).min()))
out["adverse_moves"] = mv
print(json.dumps(mv, indent=1))

# ---------------------------------------------------------------- 2. tracking error vs BTC price (lot granularity) for headline
res = run("ETH+BTC", mode="exec", band=0.10)
btc_px = inp["PX"][:, 1]
H, N = res["hedge_usd"], res["target_usd"]
bins = [(0, 40e3), (40e3, 60e3), (60e3, 80e3), (80e3, 100e3), (100e3, 1e9)]
tb = {}
for lo, hi in bins:
    m = (btc_px >= lo) & (btc_px < hi)
    if m.sum() == 0:
        continue
    err = np.abs(H[m, 1] - N[m, 1]) / np.maximum(N[m, 1], 1e-9)
    eth_err = np.abs(H[m, 0] - N[m, 0]) / np.maximum(N[m, 0], 1e-9)
    tb[f"BTC {int(lo/1e3)}k-{int(min(hi,1e9)/1e3)}k"] = dict(days=int(m.sum()), btc_mean_abs_track_err_pct=float(err.mean() * 100),
                                                          btc_share_days_zero_hedge=float((H[m, 1] == 0).mean()),
                                                          btc_lot_usd_mean=float((btc_px[m] * 0.001).mean()),
                                                          btc_target_usd_mean=float(N[m, 1].mean()),
                                                          eth_mean_abs_track_err_pct=float(eth_err.mean() * 100))
out["tracking_by_btc_price"] = tb
out["btc_price_dist"] = dict(mean=float(btc_px.mean()), median=float(np.median(btc_px)), p10=float(np.percentile(btc_px, 10)),
                            p90=float(np.percentile(btc_px, 90)), last=float(btc_px[-1]),
                            share_days_below_60k=float((btc_px < 60e3).mean()), share_days_above_78k=float((btc_px > 78e3).mean()))
print(json.dumps(tb, indent=1)); print(out["btc_price_dist"])

# ---------------------------------------------------------------- 3. attribution, Sharpe meaning, rolling windows, per year
eq = res["eq"]
r = eq[1:] / eq[:-1] - 1
n = len(r)
sh = r.mean() / r.std(ddof=1) * math.sqrt(365)
yrs = n / 365.0
se_sh = math.sqrt((1 + 0.5 * sh ** 2 / 365.0 * 365.0 / 365.0) / yrs) if False else math.sqrt((1 + 0.5 * (sh ** 2) / 365.0) / yrs)   # Lo (2002) iid, annualised
# Lo (2002): SE(SR_annual) ~ sqrt((1 + 0.5*SR_annual^2 / q)/T_years... ) with SR in per-period units; do it in per-period units to be exact
sr_d = r.mean() / r.std(ddof=1)
se_d = math.sqrt((1 + 0.5 * sr_d ** 2) / n)
se_ann = se_d * math.sqrt(365)
def autocorr(x, k):
    x = x - x.mean(); return float((x[k:] * x[:-k]).sum() / (x * x).sum())
ac = {k: autocorr(r, k) for k in (1, 2, 3, 5, 7)}
# weekly (non-overlapping 7-day) sharpe and variance ratio
w = np.array([np.prod(1 + r[i:i + 7]) - 1 for i in range(0, n - 6, 7)])
sh_w = float(w.mean() / w.std(ddof=1) * math.sqrt(52))
vr7 = float(w.var(ddof=1) / (7 * r.var(ddof=1)))
# rolling 365-day windows
roll = np.array([eq[i + 365] / eq[i] - 1 for i in range(0, len(eq) - 365)])
py = {}
for y in ("2023", "2024", "2025", "2026"):
    ix = [t for t, d in enumerate(dates) if d[:4] == y and t >= 1]
    t0, t1 = ix[0], ix[-1]
    rr = eq[t0:t1 + 1] / eq[t0 - 1:t1] - 1
    ndays = len(ix)
    py[y] = dict(days=ndays, ret_pct=float((eq[t1] / eq[t0 - 1] - 1) * 100),
                 ann_equiv_pct=float(((eq[t1] / eq[t0 - 1]) ** (365 / ndays) - 1) * 100),
                 sharpe=float(rr.mean() / rr.std(ddof=1) * math.sqrt(365)))
# t-stat of the mean daily return, and the implied one-year (365d) 5th pct return under a normal with parameter uncertainty
tstat = float(r.mean() / (r.std(ddof=1) / math.sqrt(n)))
mu_ann, sd_ann = r.mean() * 365, r.std(ddof=1) * math.sqrt(365)
se_mu_ann = sd_ann / math.sqrt(yrs)
S = res["S"]
out["headline_stats"] = dict(
    daily_sharpe=float(sh), sharpe_se_iid_lo2002=float(se_ann), sharpe_95ci=[float(sh - 1.96 * se_ann), float(sh + 1.96 * se_ann)],
    weekly_sharpe=sh_w, variance_ratio_7d=vr7, autocorr=ac, mean_ann_pct=float(mu_ann * 100), sd_ann_pct=float(sd_ann * 100),
    se_mean_ann_pct=float(se_mu_ann * 100), tstat_mean=tstat,
    rolling_365d_return_pct=dict(min=float(roll.min() * 100), p05=float(np.percentile(roll, 5) * 100), median=float(np.median(roll) * 100),
                                 max=float(roll.max() * 100), n_windows=int(len(roll))),
    per_year=py,
    attribution_usd=dict(lp=S["lp"], hedge_pnl=S["hedge"], funding=S["fund"], perp_trading_cost=-S["rebal"], rot_prop=-S["rot_prop"], rot_fixed=-S["rot_fix"]),
    n_days=int(n), years=float(yrs), worst_day_pct=float(r.min() * 100), best_day_pct=float(r.max() * 100))
print(json.dumps(out["headline_stats"], indent=1))
json.dump(out, open(os.path.join(HERE, "v6_results.json"), "w"), indent=1)
