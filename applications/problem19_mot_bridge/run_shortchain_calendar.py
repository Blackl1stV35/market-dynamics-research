"""
S5: the CALENDAR-DENSITY sweep -- the one lever that could actually make a
model-free band tradeable, tested on real quotes instead of extrapolated.

SPX round 1 section 10(d) closed with: "the lever is not resolution, not the
smoother, and not a better LP -- it is quoting density along the calendar.  A
payoff whose monitoring dates are one liquid expiry apart is close to model-free
priceable; one that steps across a quarter is not."  That was an inference from a
leg-attribution table, not a measurement: round 1's four SPX maturities were 27 /
55 / 118 / 209 days apart and nothing shorter was ever priced.

Deribit quotes DAILY BTC expiries.  So the claim is directly testable here: run
the IDENTICAL forward-start structure, at the IDENTICAL moneyness in leg-sigma
units, across real quoted maturity pairs whose leg length runs from ONE DAY to
thirty-five, and put each band next to that pair's OWN real quoted bid-ask.

The band is expected to shrink like sqrt(leg length) (it is proportional to the
leg's own standard deviation at fixed moneyness-in-sigmas).  The QUOTED SPREAD is
not expected to shrink the same way -- short-dated options are cheap, so their
spreads are tight in absolute terms and wide in relative terms.  Which of the two
effects wins is exactly what decides whether calendar density is a real lever or
a mirage, and it cannot be settled without the quotes.
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19b_svi import bs76
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_slices import _STARTS_COARSE
from p19f_shortchain import (SPX_FS, fit_slices_cached, fs_call, leg_sigma,
                             spread_stats, two_leg_band, volmatched_strike)

# The 1-5 day Deribit slices are badly enough conditioned that the standard
# 144-start / 4000-nfev multistart burns ~10 minutes PER SLICE on this laptop.
# The whole sweep therefore uses a COARSER multistart (24 starts / 1500 nfev),
# applied UNIFORMLY to every slice including the 33d and 68d ones -- so within the
# sweep the extraction is identical everywhere -- and E3 cross-checks the 33d->68d
# row against section 2's full-multistart number.  If the two disagree, the sweep
# is an artefact of the fitter and says so.

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 192

PAIRS = [(date(2026, 8, 24), date(2026, 8, 25)),
         (date(2026, 8, 25), date(2026, 8, 26)),
         (date(2026, 8, 26), date(2026, 8, 28)),
         (date(2026, 9, 4), date(2026, 9, 11)),
         (date(2026, 9, 11), date(2026, 9, 25)),
         (date(2026, 9, 25), date(2026, 10, 30))]

Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
today = asof.date()

log(f"E1  {CCY.upper()} calendar-density sweep, n = {N}, moneyness held at z = {Z:+.4f} leg sigmas")
log(f"    (chain pulled {stamp}, spot {S:,.2f})")
log("")
log(f"    {'T1':>11} {'T2':>11} {'leg d':>6} {'ATM1':>7} {'ATM2':>7} {'fwd vol':>8} "
    f"{'sig_leg':>8} {'k_VM':>7} {'fit1 hs':>8} {'fit2 hs':>8}")
info = []
for e1, e2 in PAIRS:
    sls = fit_slices_cached(rows, [e1, e2], S, today, stamp, CCY, RES,
                            tag="coarse", starts=_STARTS_COARSE, max_nfev=1500)
    T = [sl["T"] for sl in sls]
    atm = [sl["svi"]["atm_iv"] for sl in sls]
    w = [a * a * t for a, t in zip(atm, T)]
    dv2 = w[1] - w[0]
    fv = float(np.sqrt(max(dv2, 1e-12) / max(T[1] - T[0], 1e-12)))
    sig = leg_sigma(T[0], T[1], fv)
    kVM, _ = volmatched_strike(SPX_FS["k"], T1=T[0], T2=T[1], fwd_vol=fv)
    log(f"    {str(e1):>11} {str(e2):>11} {sls[1]['dte']-sls[0]['dte']:6d} "
        f"{100*atm[0]:6.2f}% {100*atm[1]:6.2f}% {100*fv:7.2f}% {100*sig:7.2f}% "
        f"{kVM:7.4f} {sls[0]['svi']['price_rmse_in_halfspreads']:8.2f} "
        f"{sls[1]['svi']['price_rmse_in_halfspreads']:8.2f}")
    info.append(dict(e1=e1, e2=e2, sls=sls, T=T, atm=atm, fwd_vol=fv, sig=sig,
                     kVM=kVM, fwd_var_ok=bool(dv2 > 0)))
log("")
log("    `fit hs` is the SVI fit's price RMSE in quoted half-spreads -- the short-dated")
log("    slices are where the extraction is weakest and the column is here to show it.")
bad = [i for i in info if not i["fwd_var_ok"]]
if bad:
    log(f"    WARNING: non-monotone ATM total variance on {len(bad)} pair(s); the forward")
    log("    variance was floored at 1e-12 and those rows must not be read as a leg vol.")

log("")
log(f"E2  the band, and the SAME pair's own real quoted bid-ask")
log(f"    {'T1 -> T2':>25} {'leg d':>6} {'sig_leg':>8} {'width':>9} {'w/mid':>8} "
    f"{'w/sig':>7} {'mkt spr':>9} {'mkt rel':>8} {'w/spr':>8} {'(w/mid)/rel':>12}")
out = dict(ccy=CCY, n=N, z=Z, rows=[])
for it in info:
    sls, F = it["sls"], [S] + [sl["F"] for sl in it["sls"]]
    b = two_leg_band([sl["svi"]["theta"] for sl in sls], F,
                     fs_call(F, 2, it["kVM"]), N)
    if b is None:
        log(f"    {str(it['e1'])+' -> '+str(it['e2']):>25}   LP INFEASIBLE "
            f"(convex order fails between these two extracted marginals)")
        out["rows"].append(dict(e1=str(it["e1"]), e2=str(it["e2"]), ok=False))
        continue
    sp = spread_stats(sls[1])
    if sp is None:
        continue
    legd = sls[1]["dte"] - sls[0]["dte"]
    r = dict(e1=str(it["e1"]), e2=str(it["e2"]), ok=True, leg_days=legd,
             sig_leg=it["sig"], k=it["kVM"], sup=b["sup"], inf=b["inf"],
             width=b["width"], mid=b["mid"], wom=b["width_over_mid"],
             w_over_sig=b["width"] / it["sig"],
             mkt_spread=sp["median_spread_frac_spot"],
             mkt_rel=sp["median_rel_spread"],
             band_over_spread=b["width"] / sp["median_spread_frac_spot"],
             wom_over_rel=b["width_over_mid"] / sp["median_rel_spread"],
             n_mkt_quotes=sp["n"])
    log(f"    {r['e1']+' -> '+r['e2']:>25} {legd:6d} {100*r['sig_leg']:7.2f}% "
        f"{100*r['width']:8.3f}% {r['wom']:8.3f} {r['w_over_sig']:7.3f} "
        f"{100*r['mkt_spread']:8.4f}% {100*r['mkt_rel']:7.2f}% "
        f"{r['band_over_spread']:7.1f}x {r['wom_over_rel']:11.1f}x")
    out["rows"].append(r)

log("")
log("    `w/sig` = band width in units of the leg's own standard deviation.  If the")
log("    2-leg band really is governed by payoff-scale-to-volatility alone, this column")
log("    should be roughly CONSTANT down the table while everything else moves.")
log("    `w/spr` = how many quoted vanilla spreads wide the model-free price is.")
log("    `(w/mid)/rel` = the same question in relative terms, and the sharper one.")
log("")
log("E3  CROSS-CHECK of the coarse multistart: the 2026-09-25 -> 2026-10-30 row above")
log("    against section 2's SAME band computed with the FULL 144-start fit at n = 256.")
log("    A material disagreement would mean the sweep measures the fitter, not the market.")
last = [r for r in out["rows"] if r.get("ok") and r["e1"] == "2026-09-25"]
if last:
    log(f"    coarse-fit width {100*last[0]['width']:.4f}% of notional, "
        f"w/mid {last[0]['wom']:.4f}")
    log(f"    section 2 (full fit, n=256): width 3.3351% of notional, w/mid 0.3624")
log("")
log(f"    SPX round 1 8.3 reference: w/mid = {SPX_FS['width']/SPX_FS['mid']:.3f}, "
    f"w/sig = {SPX_FS['width']/leg_sigma(SPX_FS['T1'],SPX_FS['T2'],SPX_FS['fwd_vol']):.3f}")

with open(os.path.join(RES, f"shortchain_calendar_{CCY}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log(f"shortchain_calendar_{CCY}_log.txt")
