"""
S6: how much of section 4.4's measure-free result is the frozen-shape approximation?

Section 4.4 finds the historical mean realised payoff sitting **0.60 sigma** below
the historical mean model-free upper bound -- a genuinely sharp test, and the
sharpest confrontation with realised data in this thread.  But the margin is
    (mean sup - mean payoff) / mean sup = (0.128501 - 0.118822) / 0.128501 = 7.5%
and crypto round 1's H5 measured the frozen-shape approximation as worth **7.2%**
on the upper endpoint of ITS product.  Those two numbers are the same size, so the
sharpness of the test cannot be asserted -- it has to be measured for THIS payoff.

This script is round 1's H5 for the forward-start call: re-run the walk-forward
with the standardised smile shape taken from two OTHER real slices of the same
chain (124-day and 215-day, which have visibly different SVI parameters), every
other input identical, and report how far the mean bound moves.

Run at STEP = 14 (biweekly) purely on runtime; 60-day windows overlap so heavily
that the weekly and biweekly samples carry nearly the same information.  The base
shape is re-run at the SAME step so the three rows are strictly comparable rather
than being compared against section 4.4's weekly numbers.
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index, nw_se
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import logcontract_vol
from p19f_shortchain import SPX_FS, fit_slices_cached, leg_sigma, walk_forward

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
NG = 96
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 14
CAP = 0.1417
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])
SHAPES = [date(2026, 9, 25), date(2026, 12, 25), date(2027, 3, 26)]

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
slices = fit_slices_cached(rows, SHAPES, S, asof.date(), stamp, CCY, RES)

dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos]

log(f"F1  {CCY.upper()} frozen-shape sensitivity of the forward-start structure "
    f"(round 1's H5 for this payoff), STEP = {STEP}, n = {NG}")
log("")
log(f"    {'shape source':>26} {'dte':>5} {'ATM iv':>8} {'logK vol':>9} "
    f"{'mean sup':>10} {'mean inf':>10} {'mean width':>11} {'mean payoff':>12} "
    f"{'sig below sup':>14}")
out = dict(ccy=CCY, step=STEP, ngrid=NG, rows=[])
for sl in slices:
    th = tuple(sl["svi"]["theta"])
    recs = walk_forward(dv, ix, ds, pos, dates, th, Z, NG, CAP, step=STEP,
                        tag=str(sl["expiry"]), verbose=False)
    if not recs:
        continue
    sup = np.array([r["fs_sup"] for r in recs])
    inf = np.array([r["fs_inf"] for r in recs])
    xi = np.array([r["fs_payoff"] for r in recs])
    se = nw_se(xi, 2 * 60 // STEP)
    r = dict(shape=str(sl["expiry"]), dte=sl["dte"], n=len(recs),
             atm=sl["svi"]["atm_iv"], logk=logcontract_vol(th),
             mean_sup=float(sup.mean()), mean_inf=float(inf.mean()),
             mean_width=float((sup - inf).mean()), mean_payoff=float(xi.mean()),
             se=float(se), sig_below_sup=float((sup.mean() - xi.mean()) / se),
             inside=bool(inf.mean() <= xi.mean() <= sup.mean()))
    log(f"    {r['shape']:>26} {r['dte']:5d} {100*r['atm']:7.2f}% {100*r['logk']:8.2f}% "
        f"{r['mean_sup']:10.6f} {r['mean_inf']:10.6f} {r['mean_width']:11.6f} "
        f"{r['mean_payoff']:12.6f} {r['sig_below_sup']:13.2f}")
    out["rows"].append(r)

if out["rows"]:
    sups = [r["mean_sup"] for r in out["rows"]]
    base = out["rows"][0]["mean_sup"]
    spread = (max(sups) - min(sups)) / base
    log("")
    log(f"    spread of the mean upper bound across three REAL smile shapes: "
        f"{100*spread:.2f}% of the base value")
    log(f"    the section-4.4 margin (mean sup - mean payoff)/mean sup on this sample: "
        f"{100*(out['rows'][0]['mean_sup']-out['rows'][0]['mean_payoff'])/base:.2f}%")
    log(f"    realised mean inside the band under ALL shapes: "
        f"{all(r['inside'] for r in out['rows'])}")
    log(f"    smallest margin in sigma across the three shapes: "
        f"{min(r['sig_below_sup'] for r in out['rows']):.2f}")
    out["spread_frac"] = spread
    out["all_inside"] = bool(all(r["inside"] for r in out["rows"]))
    out["min_sigma"] = float(min(r["sig_below_sup"] for r in out["rows"]))

with open(os.path.join(RES, f"shortchain_shape_{CCY}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log(f"shortchain_shape_{CCY}_log.txt")
