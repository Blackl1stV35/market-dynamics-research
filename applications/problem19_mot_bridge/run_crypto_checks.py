"""
S5: the sanity checks round 1 ran, repeated on the Deribit data, plus the
NORMALISED BTC-vs-SPX comparison that the raw width cannot give.

K1  cap sweep + the three normalisations (notional / trivial ceiling / vol units)
K2  degenerate payoff: a single quoted vanilla must collapse the band to a point
    AND reprice the market
K3  leg 1 must have zero width (it starts from a known spot)
K4  a single-period forward-start call: band as a fraction of its own midpoint
K5  the supermartingale cone must collapse onto the martingale cone
"""
import json
import os
from datetime import date

import numpy as np

from p19b_chain import (chain_bound, cliquet_leg, forward_start_leg,
                        two_marginal_mot)
from p19b_marginals import (KGRID, build_common_grid, exact_mean_fix,
                            project_barycentric)
from p19b_svi import bs76, svi_density_k, svi_w
from p19e_deribit import RES, build_pairs, dump_log, load_chain, log, spot_index
from p19e_slices import build_slice, fit_slice

SEL = [date(2026, 9, 25), date(2026, 10, 30), date(2026, 12, 25), date(2027, 3, 26)]
SPX = dict(sup=0.06681533, inf=-0.01245703, width=0.07927237, bs=0.008741,
           cap=0.05, mean_fwd_vol=0.1474,
           fs_sup=None)  # round 1 section 8.3 forward-start band, filled in below

rows, asof, stamp = load_chain("btc")
S = spot_index("btc")
today = asof.date()
slices = [fit_slice(build_slice(rows, e, S, today)) for e in SEL]
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]
T = [sl["T"] for sl in slices]
atm = [sl["svi"]["atm_iv"] for sl in slices]
tv = [a * a * t for a, t in zip(atm, T)]
fv, pW, pT = [], 0.0, 0.0
for w, t in zip(tv, T):
    fv.append(float(np.sqrt(max(w - pW, 1e-12) / (t - pT))))
    pW, pT = w, t
VOLR = float(np.mean(fv) / SPX["mean_fwd_vol"])


def grids_for(n):
    g = build_common_grid(thetas, n)
    gs, ms = [], []
    for th in thetas:
        q = project_barycentric(th, g)
        q, _ = exact_mean_fix(q, g)
        gs.append(g)
        ms.append(q)
    return gs, ms


out = {}
N = 128
gs, ms = grids_for(N)

# ------------------------------------------------------------------ K1
log("K1  cap sweep and normalisations  (n = 128; the n=320 numbers are in crypto_bound.json)")
log(f"    BTC mean forward vol {100*np.mean(fv):.2f}%,  SPX {100*SPX['mean_fwd_vol']:.2f}%,"
    f"  ratio {VOLR:.3f}x")
log("")
log(f"    {'cap':>7} {'sup':>10} {'inf':>10} {'width':>10} {'w/ceiling':>10} {'w/volratio':>11}")
sweep = []
for cap in (0.02, 0.05, 0.08, 0.1417, 0.20, 0.30, 0.50):
    f = cliquet_leg(F, cap, -cap)
    hi = chain_bound(gs, ms, f, maximise=True, martingale=True, x0=1.0)
    lo = chain_bound(gs, ms, f, maximise=False, martingale=True, x0=1.0)
    w = hi["value"] - lo["value"]
    ceil = 8.0 * cap                      # the vacuous band [-4cap, +4cap]
    log(f"    {100*cap:6.2f}% {100*hi['value']:9.3f}% {100*lo['value']:9.3f}% "
        f"{100*w:9.3f}% {100*w/ceil:9.2f}% {100*w/VOLR:10.3f}%")
    sweep.append(dict(cap=cap, sup=hi["value"], inf=lo["value"], width=w,
                      frac_ceiling=w / ceil, width_over_volratio=w / VOLR))
log("")
log(f"    SPX round 1 reference (n=320, cap 5%): width {100*SPX['width']:.3f}% of notional, "
    f"{100*SPX['width']/(8*0.05):.2f}% of its own ceiling")
out["K1"] = dict(sweep=sweep, volratio=VOLR, spx=SPX)

# ------------------------------------------------------------------ K2
log("")
log("K2  degenerate payoff: a single QUOTED vanilla at maturity 3 (2026-12-25).")
log("    sup and inf must coincide (no model risk) and reprice the market.")
sl3 = slices[2]
qs = [q for q in sl3["quotes"] if 0.85 <= q["K"] / sl3["F"] <= 1.20]
qs = qs[:: max(1, len(qs) // 8)][:8]
log(f"    {'K':>9} {'kappa':>7} {'LP sup':>12} {'LP inf':>12} {'|s-i|':>10} "
    f"{'LP $':>10} {'bid $':>9} {'ask $':>9} {'in':>4} {'err/hs':>7}")
k2 = []
for q in qs:
    kap = q["K"] / sl3["F"]
    cp = q["cp"]          # the OTM leg that is actually QUOTED at this strike

    def pay(i, xa, xb, kap=kap, cp=cp):
        if i != 3:
            return np.zeros((len(xa), len(xb)))
        v = (np.maximum(xb - kap, 0.0) if cp == "C"
             else np.maximum(kap - xb, 0.0))
        return v[None, :] * np.ones((len(xa), 1))

    hi = chain_bound(gs, ms, pay, maximise=True, martingale=True, x0=1.0)
    lo = chain_bound(gs, ms, pay, maximise=False, martingale=True, x0=1.0)
    px = hi["value"] * sl3["D"] * sl3["F"]
    hs = 0.5 * q["spread"]
    inside = q["bid"] <= px <= q["ask"]
    err = (px - q["mid"]) / hs
    log(f"    {q['K']:9,.0f}{cp:>2s} {kap:7.4f} {hi['value']:12.8f} {lo['value']:12.8f} "
        f"{abs(hi['value']-lo['value']):10.2e} {px:10,.1f} {q['bid']:9,.1f} {q['ask']:9,.1f} "
        f"{'YES' if inside else 'no':>4} {err:+7.2f}")
    k2.append(dict(K=q["K"], kappa=kap, sup=hi["value"], inf=lo["value"],
                   gap=abs(hi["value"] - lo["value"]), lp_usd=px,
                   bid=q["bid"], ask=q["ask"], inside=bool(inside), err_hs=float(err)))
gapmax = max(r["gap"] for r in k2)
ninside = sum(r["inside"] for r in k2)
rmse_hs = float(np.sqrt(np.mean([r["err_hs"] ** 2 for r in k2])))
log(f"    max |sup - inf| = {gapmax:.2e}   |   {ninside}/{len(k2)} inside the quoted spread, "
    f"RMSE {rmse_hs:.2f} half-spreads")
out["K2"] = dict(rows=k2, max_gap=gapmax, n_inside=ninside, n=len(k2), rmse_hs=rmse_hs)

# ------------------------------------------------------------------ K3
log("")
log("K3  leg 1 zero width (payoff starts from the known spot -> statically spanned)")
f = cliquet_leg(F, 0.05, -0.05)
hi = chain_bound(gs, ms, f, maximise=True, martingale=True, x0=1.0)
lo = chain_bound(gs, ms, f, maximise=False, martingale=True, x0=1.0)
g1 = abs(hi["legs"][0]["value"] - lo["legs"][0]["value"])
log(f"    leg1 sup {hi['legs'][0]['value']:.10f}   inf {lo['legs'][0]['value']:.10f}"
    f"   |gap| = {g1:.2e}")
log(f"    legs 2-4 gaps: " + ", ".join(
    f"{abs(hi['legs'][i]['value']-lo['legs'][i]['value']):.4f}" for i in (1, 2, 3)))
out["K3"] = dict(leg1_gap=g1,
                 leg_gaps=[abs(hi["legs"][i]["value"] - lo["legs"][i]["value"])
                           for i in range(4)])

# ------------------------------------------------------------------ K4
log("")
log("K4  single-period forward-start call  (S_T3/S_T2 - k)^+  on leg 3 only")
log(f"    {'k':>6} {'sup':>11} {'inf':>11} {'width':>11} {'mid':>11} {'width/mid':>10}")
k4 = []
for kk in (0.95, 1.00, 1.05):
    f = forward_start_leg(F, 3, kk)
    hi = chain_bound(gs, ms, f, maximise=True, martingale=True, x0=1.0)
    lo = chain_bound(gs, ms, f, maximise=False, martingale=True, x0=1.0)
    w = hi["value"] - lo["value"]
    mid = 0.5 * (hi["value"] + lo["value"])
    log(f"    {kk:6.2f} {hi['value']:11.6f} {lo['value']:11.6f} {w:11.6f} {mid:11.6f} "
        f"{w/mid:9.3f}x")
    k4.append(dict(k=kk, sup=hi["value"], inf=lo["value"], width=w, mid=mid,
                   width_over_mid=w / mid))
log("    SPX round 1 section 8.3: the same one-period forward-start call had a band")
log("    32% of its midpoint, against 292% for the four-period cliquet.")
out["K4"] = k4

# ------------------------------------------------------------------ K5
log("")
log("K5  supermartingale cone vs martingale cone (attempt 4 Theorem 6.1 / round 1 8.2)")
f = cliquet_leg(F, 0.05, -0.05)
hm = chain_bound(gs, ms, f, maximise=True, martingale=True, x0=1.0)
lm = chain_bound(gs, ms, f, maximise=False, martingale=True, x0=1.0)
hs2 = chain_bound(gs, ms, f, maximise=True, martingale=False, x0=1.0)
ls2 = chain_bound(gs, ms, f, maximise=False, martingale=False, x0=1.0)
log(f"    martingale   sup {hm['value']:.10f}")
log(f"    supermart.   sup {hs2['value']:.10f}   diff {abs(hs2['value']-hm['value']):.2e}")
log(f"    martingale   inf {lm['value']:.10f}")
log(f"    supermart.   inf {ls2['value']:.10f}   diff {abs(ls2['value']-lm['value']):.2e}")
out["K5"] = dict(mart_sup=hm["value"], super_sup=hs2["value"],
                 mart_inf=lm["value"], super_inf=ls2["value"],
                 dsup=abs(hs2["value"] - hm["value"]),
                 dinf=abs(ls2["value"] - lm["value"]))

with open(os.path.join(RES, "crypto_checks.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log("crypto_checks_log.txt")
