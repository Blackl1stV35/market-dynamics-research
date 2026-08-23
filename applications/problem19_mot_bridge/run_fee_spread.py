"""
G7: the reformulation lever, tested rather than asserted.

G6 refuted the hypothesis this script exists to replace.  I had expected round
2's `Delta` running to +72 to be a harmless tail of the hedge SPECIFICATION that
could simply be truncated away, and G6 says otherwise: capping the dual's dynamic
position at D = 10 breaks node-level superhedge domination by **-287 units of
notional**, on a region carrying only 7.4e-4 of mu_1's mass.  The reason is not
numerical.  A naked forward-start call's payoff (S_E/S_W - k)^+ is itself
UNBOUNDED as S_W -> 0, so the large position is not an artefact -- it is what
dominating an unbounded payoff costs.

Which means the productive reformulation is not to truncate the HEDGE but to cap
the PAYOFF: trade the forward-start call SPREAD

    (R - k1)^+  -  (R - k2)^+ ,

which is what a desk would write anyway (bounded risk), and which
`p19f_shortchain.fs_call_spread` already implements.  This script measures what
that buys: the band, the dual's Delta range, and the static-leg fee, against the
naked call at the same lower strike.
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import leg_hedge
from p19f_shortchain import (BTC_SEL2, SPX_FS, discretise, fit_slices_cached,
                             leg_sigma, spread_stats, volmatched_strike)
from p19g_costs import (FEE_OPT_TAKER, FEE_PERP_TAKER, MKT_REL_SPREAD,
                        MKT_SPREAD_FRAC_SPOT, option_leg_cost, perp_tickets,
                        strip_weights)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 192

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
slices = fit_slices_cached(rows, BTC_SEL2, S, asof.date(), stamp, CCY, RES)
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]
T = [sl["T"] for sl in slices]
atm = [sl["svi"]["atm_iv"] for sl in slices]
fwd_vol = float(np.sqrt(max(atm[1] ** 2 * T[1] - atm[0] ** 2 * T[0], 1e-12)
                        / (T[1] - T[0])))
sig = leg_sigma(T[0], T[1], fwd_vol)
kVM, zSPX = volmatched_strike(SPX_FS["k"], T1=T[0], T2=T[1], fwd_vol=fwd_vol)

g, ms = discretise(thetas, N)
R = (g[None, :] * F[2]) / (g[:, None] * F[1])
sp = spread_stats(slices[1])

log(f"G7  {CCY.upper()} -- capping the PAYOFF instead of truncating the hedge, n = {len(g)}")
log(f"    lower strike k1 = {kVM:.4f} (round 2's vol-matched strike), leg sigma "
    f"{100*sig:.2f}% of notional")
log(f"    upper strike k2 = k1 + m * sigma_leg, so m is the spread's width in the")
log(f"    leg's own standard deviations.  m = inf is round 2's naked call.")
log("")
log(f"    {'m':>6} {'k2':>8} {'sup':>11} {'inf':>11} {'width':>10} {'w/mid':>8} "
    f"{'Delta max':>11} {'Delta atm':>10} {'fee bp':>8} {'contracts':>10} "
    f"{'band/spread':>12}")
OUT = []
for m in (float("inf"), 4.0, 3.0, 2.0, 1.5, 1.0):
    k2 = kVM + m * sig
    fm = (np.maximum(R - kVM, 0.0) if not np.isfinite(m)
          else np.maximum(R - kVM, 0.0) - np.maximum(R - k2, 0.0))
    up = leg_hedge(g, ms[0], g, ms[1], fm, maximise=True)
    dn = leg_hedge(g, ms[0], g, ms[1], fm, maximise=False)
    if up is None or dn is None:
        log(f"    {m:6.1f}  LP FAILED")
        continue
    w = up["value"] - dn["value"]
    mid = 0.5 * (up["value"] + dn["value"])
    cphi = option_leg_cost(g, ms[0], up["phi"], F[1], S, fee=FEE_OPT_TAKER,
                           slip_abs=MKT_SPREAD_FRAC_SPOT, slip_rel=MKT_REL_SPREAD)
    cpsi = option_leg_cost(g, ms[1], up["psi"], F[2], S, fee=FEE_OPT_TAKER,
                           slip_abs=MKT_SPREAD_FRAC_SPOT, slip_rel=MKT_REL_SPREAD)
    d_atm = float(np.interp(1.0, g, up["delta"]))
    _, _, _, s1 = strip_weights(g, up["phi"], 1.0)
    _, _, _, s2 = strip_weights(g, up["psi"], 1.0)
    tk, _, _ = perp_tickets([s1 / F[1] + s2 / F[2], s2 / F[2] + d_atm / F[2]],
                            [S, S, S])
    fee = cphi["fee"] + cpsi["fee"]
    log(f"    {m:6.1f} {k2:8.4f} {up['value']:11.7f} {dn['value']:11.7f} {w:10.6f} "
        f"{w/mid:8.3f} {up['delta'].max():11.3f} {d_atm:10.4f} {1e4*fee:8.2f} "
        f"{cphi['contracts']+cpsi['contracts']:10.3f} "
        f"{w/sp['median_spread_frac_spot']:11.1f}x")
    OUT.append(dict(m=m, k2=k2, sup=up["value"], inf=dn["value"], width=w,
                    wom=w / mid, delta_max=float(up["delta"].max()),
                    delta_atm=d_atm, fee=fee, tickets=tk,
                    contracts=cphi["contracts"] + cpsi["contracts"],
                    slip_rel=cphi["slip_rel"] + cpsi["slip_rel"],
                    node_min_slack=up["node_min_slack"]))

log("")
log("    node-level superhedge domination (must be >= 0) and the cost-widened band:")
log(f"    {'m':>6} {'node min slack':>16} {'TC_super bp':>12} {'widened width':>15} "
    f"{'x frictionless':>15}")
base = OUT[0]["width"] if OUT else float("nan")
for r in OUT:
    tcs = r["fee"] + r["tickets"]
    log(f"    {r['m']:6.1f} {r['node_min_slack']:16.2e} {1e4*tcs:12.2f} "
        f"{100*(r['width']+2*tcs):14.3f}% {(r['width']+2*tcs)/r['width']:14.3f}x")

with open(os.path.join(RES, f"fee_spread_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, n=len(g), k1=kVM, sigma_leg=sig, rows=OUT), f,
              indent=1, default=float)
dump_log(f"fee_spread_{CCY}_log.txt")
