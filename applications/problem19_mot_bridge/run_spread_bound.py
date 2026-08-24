"""
J4-J6: the live-chain band of the forward-start CALL SPREAD, on round 2's own
grid, with the grid-convergence sweep round 3's section 6.2 never ran.

Round 3 section 6.2 priced this structure at ONE grid size (n = 192) on ONE date
and never checked convergence -- its own audit item B8b.  Round 2's headline
band for the naked call is quoted at n = 256, so that is the grid the comparison
has to be made on, and the sweep has to show the number is not the grid.

  J4  grid sweep, every m, n in {96, 128, 192, 256}
  J5  the band at round 2's own n = 256, with the dual's dynamic-position range
      and node-level domination
  J6  the strikes in USD, which section N4 of `run_spread_market.py` needs in
      order to price the LEGGED benchmark out of the real chain
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import leg_hedge
from p19f_shortchain import (BTC_SEL2, ETH_SEL2, SPX_FS, discretise,
                             fit_slices_cached, leg_sigma, spread_stats,
                             volmatched_strike)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
NS = [int(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2
                       else ["96", "128", "192", "256"])]
MS = [float(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3
                         else ["inf", "4", "3", "2", "1.5", "1"])]

SEL = BTC_SEL2 if CCY == "btc" else ETH_SEL2
rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
slices = fit_slices_cached(rows, SEL, S, asof.date(), stamp, CCY, RES)
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]
T = [sl["T"] for sl in slices]
atm = [sl["svi"]["atm_iv"] for sl in slices]
fwd_vol = float(np.sqrt(max(atm[1] ** 2 * T[1] - atm[0] ** 2 * T[0], 1e-12)
                        / (T[1] - T[0])))
sig = leg_sigma(T[0], T[1], fwd_vol)
kVM, zSPX = volmatched_strike(SPX_FS["k"], T1=T[0], T2=T[1], fwd_vol=fwd_vol)
sp = spread_stats(slices[1])

log(f"J4  {CCY.upper()} forward-start CALL SPREAD, live chain {stamp[:19]}Z, "
    f"leg {SEL[0]} -> {SEL[1]} ({round(365*(T[1]-T[0]))} d)")
log(f"    k1 = {kVM:.6f} (round 2's vol-matched strike, z = {zSPX:.4f}), "
    f"sigma_leg = {100*sig:.3f}%")
log(f"    k2 = k1 + m * sigma_leg;  m = inf is round 2's naked call")
log(f"    F(T1) = {F[1]:,.2f}   F(T2) = {F[2]:,.2f}   spot = {S:,.2f}")
log("")
log(f"    {'m':>6} {'n':>5} {'sup':>12} {'inf':>12} {'width':>11} {'w/mid':>8} "
    f"{'w/sigma':>9} {'D max':>9} {'D min':>9} {'node slack':>12}")

OUT = []
for m in MS:
    k2 = kVM + m * sig if np.isfinite(m) else float("inf")
    prev = None
    for n in NS:
        g, ms_ = discretise(thetas, n)
        R = (g[None, :] * F[2]) / (g[:, None] * F[1])
        fm = np.maximum(R - kVM, 0.0)
        if np.isfinite(k2):
            fm = fm - np.maximum(R - k2, 0.0)
        up = leg_hedge(g, ms_[0], g, ms_[1], fm, maximise=True)
        dn = leg_hedge(g, ms_[0], g, ms_[1], fm, maximise=False)
        if up is None or dn is None:
            log(f"    {m:6.1f} {n:5d}  LP FAILED")
            continue
        w = up["value"] - dn["value"]
        mid = 0.5 * (up["value"] + dn["value"])
        chg = "" if prev is None else f"  ({100*(w-prev)/prev:+.3f}% vs prev n)"
        log(f"    {m:6.1f} {len(g):5d} {up['value']:12.7f} {dn['value']:12.7f} "
            f"{w:11.7f} {w/mid:8.4f} {w/sig:9.4f} {up['delta'].max():9.3f} "
            f"{up['delta'].min():9.3f} {up['node_min_slack']:12.2e}{chg}")
        prev = w
        OUT.append(dict(m=m, k2=k2, n=len(g), sup=up["value"], inf=dn["value"],
                        width=w, wom=w / mid, w_sigma=w / sig,
                        delta_max=float(up["delta"].max()),
                        delta_min=float(up["delta"].min()),
                        node_min_slack=up["node_min_slack"]))
    log("")

NREF = max(NS)
ref = {r["m"]: r for r in OUT if r["n"] >= NREF - 8}
base = ref.get(float("inf"))
log(f"J5  the band at n = {NREF}, against round 2's naked call, and against the")
log(f"    median quoted VANILLA spread of {100*sp['median_spread_frac_spot']:.4f}% "
    f"of spot / {100*sp['median_rel_spread']:.2f}% of premium (round 2's own")
log(f"    benchmark, carried forward here only for continuity -- the call-spread")
log(f"    benchmarks are in `run_spread_market.py`)")
log("")
log(f"    {'m':>6} {'k2':>9} {'K1 USD':>11} {'K2 USD':>11} {'width':>10} "
    f"{'vs naked':>9} {'w/mid':>8} {'D max':>9} {'/vanilla':>10}")
for m in MS:
    r = ref.get(m)
    if r is None:
        continue
    # the strike a desk would warehouse ex ante: k x F(T_1), the forward the
    # market quotes today for the date the strike is actually SET on.
    K1u = kVM * F[1]
    K2s = f"{r['k2'] * F[1]:11,.0f}" if np.isfinite(r["k2"]) else f"{'n/a':>11}"
    log(f"    {m:6.1f} {r['k2']:9.4f} {K1u:11,.0f} {K2s} "
        f"{100*r['width']:9.4f}% "
        f"{(r['width']/base['width'] if base else float('nan')):8.3f}x "
        f"{r['wom']:8.4f} {r['delta_max']:9.3f} "
        f"{r['width']/sp['median_spread_frac_spot']:9.1f}x")

log("")
log("J6  the strikes the LEGGED market benchmark needs, in USD on the E leg's")
log("    own forward.  A forward-start call spread struck at k1, k2 x S(T_1) is")
log("    NOT a listed instrument; the honest legged proxy prices the two vanilla")
log("    calls at k1 x F(T_1) and k2 x F(T_1) on the T_2 chain, which is what a")
log("    desk would trade to warehouse the same strike ladder at the money.")
K1_usd = kVM * F[1]
log(f"    K1 = k1 x F(T_1) = {kVM:.6f} x {F[1]:,.2f} = {K1_usd:,.1f}")
for m in MS:
    if not np.isfinite(m):
        continue
    log(f"    m = {m:4.1f}:  K2 = {(kVM + m*sig):.6f} x {F[1]:,.2f} = "
        f"{(kVM + m*sig)*F[1]:,.1f}")

with open(os.path.join(RES, f"spread_bound_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, asof=stamp, spot=S, F=F, T=T, sigma_leg=sig,
                   k1=kVM, z=zSPX, fwd_vol=fwd_vol,
                   vanilla=dict(median_spread_frac_spot=sp["median_spread_frac_spot"],
                                median_rel_spread=sp["median_rel_spread"],
                                n=sp["n"]),
                   rows=OUT), f, indent=1, default=float)
log("")
log(f"    -> results_crypto/spread_bound_{CCY}.json")
dump_log(f"spread_bound_{CCY}_log.txt")
