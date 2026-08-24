"""
R1-R6: every table in sections 3, 4 and 8, as pure post-processing of
`run_spread_backtest.py`'s records.  No LP is re-solved here.

  R1  the band's historical distribution, per payoff
  R2  the FRICTIONLESS superhedge slack -- the margin, before any cost
  R3  the tolerance curve: how big a flat toll each payoff's margin absorbs
  R4  THE HEADLINE: superhedge slack NET OF COSTS, per payoff, per bundle
  R5  the measure-free check (the realised mean must sit inside the mean band)
  R6  the dual's dynamic position, historically -- round 3's 18x, on 275 dates
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, log
from p19j_book import load_spread, loss_stats, payoff_names, tolerance_curve

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
TAG = sys.argv[2] if len(sys.argv) > 2 else ""
VARIANTS = (sys.argv[3].split(",") if len(sys.argv) > 3 else ["fut", "futlock"])
BUNDLES_R = ["fees_only", "fees_funding", "harshest"]
TOLLS = [0, 5, 10, 20, 29, 40, 60, 100, 150, 200]

names, meta = payoff_names(ccy=CCY, tag=TAG)
log(f"R0  {CCY.upper()} call-spread walk-forward, {meta['n']} dates, "
    f"n = {meta['ngrid']}, step {meta['step']} d")
log(f"    payoffs {', '.join(names)};  forwards {', '.join(meta['variants'])}")
eq = meta.get("equivalence") or {}
if eq:
    log(f"    harness equivalence vs round 4's committed records: "
        f"max |diff| over all fields = {max(eq.values()):.3e}")
log("")

books = {}
for nm in names:
    for v in VARIANTS:
        for b in BUNDLES_R + ["frictionless"]:
            books[(nm, v, b)] = load_spread(nm, v, b, ccy=CCY, tag=TAG)[0]

REF = VARIANTS[-1]
base = "naked"

# ------------------------------------------------------------------ R1
log("R1  the model-free band, historical distribution (identical across cost")
log("    bundles -- the band is frictionless by construction)")
log(f"    {'payoff':8} {'mean width':>11} {'x naked':>8} {'mean w/mid':>11} "
    f"{'p5 width':>10} {'p95 width':>10} {'mean sup':>10} {'mean inf':>10}")
R1 = {}
wnak = None
for nm in names:
    bk = books[(nm, REF, "frictionless")]
    w = np.array([r["width"] for r in bk], float)
    wm = np.array([r["width"] / (0.5 * (r["sup"] + r["inf"])) for r in bk], float)
    if wnak is None:
        wnak = w.mean()
    R1[nm] = dict(mean_width=float(w.mean()), mean_wom=float(wm.mean()),
                  p5=float(np.percentile(w, 5)), p95=float(np.percentile(w, 95)),
                  mean_sup=float(np.mean([r["sup"] for r in bk])),
                  mean_inf=float(np.mean([r["inf"] for r in bk])))
    log(f"    {nm:8} {100*w.mean():10.4f}% {w.mean()/wnak:7.3f}x "
        f"{wm.mean():11.4f} {100*np.percentile(w, 5):9.4f}% "
        f"{100*np.percentile(w, 95):9.4f}% {R1[nm]['mean_sup']:10.6f} "
        f"{R1[nm]['mean_inf']:10.6f}")

# ------------------------------------------------------------------ R2
log("")
log("R2  the FRICTIONLESS superhedge slack -- the pathwise margin itself, with")
log("    no cost model in it at all.  This is the quantity round 4 section 6.1")
log("    showed has a 1st percentile of +0.1 bp for the naked call.")
log(f"    {'payoff':8} {'mean':>9} {'median':>9} {'p25':>9} {'p10':>9} "
    f"{'p5':>9} {'p1':>9} {'min':>9}  (bp of notional)")
R2 = {}
for nm in names:
    x = np.array([r["slack_up"] for r in books[(nm, REF, "frictionless")]], float)
    pc = {k: 1e4 * float(np.percentile(x, k)) for k in (25, 10, 5, 1)}
    R2[nm] = dict(mean_bp=1e4 * float(x.mean()),
                  median_bp=1e4 * float(np.median(x)), min_bp=1e4 * float(x.min()),
                  **{f"p{k}_bp": pc[k] for k in pc})
    log(f"    {nm:8} {1e4*x.mean():9.1f} {1e4*np.median(x):9.1f} {pc[25]:9.1f} "
        f"{pc[10]:9.1f} {pc[5]:9.1f} {pc[1]:9.1f} {1e4*x.min():9.1f}")

# ------------------------------------------------------------------ R3
log("")
log("R3  the TOLERANCE CURVE: trials pushed below zero by a flat toll of size t.")
log("    Round 4's decisive number was that the naked call needs total costs")
log("    under 0.1 bp to keep its 3/275 record.  The capped structure's own")
log("    number is in the same row of this table.")
log(f"    {'toll bp':>8} " + " ".join(f"{nm:>12}" for nm in names))
R3 = {}
for nm in names:
    x = [r["slack_up"] for r in books[(nm, REF, "frictionless")]]
    R3[nm] = tolerance_curve(x, TOLLS)
N = meta["n"]
for j, t in enumerate(TOLLS):
    log(f"    {t:8d} " + " ".join(
        f"{R3[nm][j]:5d} ({100*R3[nm][j]/N:4.1f}%)" for nm in names))

# ------------------------------------------------------------------ R4
log("")
log("R4  THE HEADLINE -- superhedge slack NET OF COSTS, round 3's cost model")
log("    unchanged, round 4's dated-futures forwards.  Compare directly with")
log("    round 4 section 4.5, whose `futlock` fees+funding row is 53/275 (19.3%).")
log(f"    {'payoff':8} {'variant':8} {'bundle':14} {'mean bp':>9} {'loss':>10} "
    f"{'%':>7} {'p5 bp':>9} {'p1 bp':>9} {'worst bp':>10}")
R4 = {}
for nm in names:
    for v in VARIANTS:
        for b in BUNDLES_R:
            bk = books[(nm, v, b)]
            s = loss_stats([r["pnl"] for r in bk])
            R4[f"{nm}|{v}|{b}"] = s
            log(f"    {nm:8} {v:8} {b:14} {s['mean_bp']:9.1f} "
                f"{s['n_loss']:4d}/{s['n']:<5d} {100*s['loss_rate']:6.1f}% "
                f"{s['p5_bp']:9.1f} {s['p1_bp']:9.1f} {s['worst_bp']:10.1f}")
    log("")

# ------------------------------------------------------------------ R5
log("R5  the measure-free check -- the realised mean payoff must sit inside the")
log("    mean model-free band, under EVERY measure, for every payoff.")
log(f"    {'payoff':8} {'mean inf':>11} {'mean payoff':>12} {'mean sup':>11} "
    f"{'inside?':>8} {'sup/mean':>9} {'sigma below sup':>16}")
R5 = {}
for nm in names:
    bk = books[(nm, REF, "frictionless")]
    xi = np.array([r["payoff"] for r in bk], float)
    lo = np.array([r["inf"] for r in bk], float)
    hi = np.array([r["sup"] for r in bk], float)
    se = xi.std(ddof=1) / np.sqrt(xi.size)
    z = (hi.mean() - xi.mean()) / se
    R5[nm] = dict(mean_inf=float(lo.mean()), mean_payoff=float(xi.mean()),
                  mean_sup=float(hi.mean()), se=float(se), z=float(z),
                  inside=bool(lo.mean() <= xi.mean() <= hi.mean()))
    log(f"    {nm:8} {lo.mean():11.6f} {xi.mean():12.6f} {hi.mean():11.6f} "
        f"{'YES' if R5[nm]['inside'] else 'NO':>8} "
        f"{hi.mean()/xi.mean():9.3f} {z:15.2f}")

# ------------------------------------------------------------------ R6
log("")
log("R6  the dual's dynamic position, over the 275 dates -- round 3's live-chain")
log("    18x reduction, checked historically.")
log(f"    {'payoff':8} {'mean D max':>12} {'median':>10} {'p95':>10} "
    f"{'worst date':>12} {'mean D(atm)':>12} {'mean contracts':>15}")
R6 = {}
for nm in names:
    bk = books[(nm, REF, "frictionless")]
    dm = np.array([r["delta_max"] for r in bk], float)
    ct = np.array([r["contracts"] for r in bk], float)
    R6[nm] = dict(mean=float(dm.mean()), median=float(np.median(dm)),
                  p95=float(np.percentile(dm, 95)), max=float(dm.max()),
                  contracts=float(ct.mean()))
    log(f"    {nm:8} {dm.mean():12.2f} {np.median(dm):10.2f} "
        f"{np.percentile(dm, 95):10.2f} {dm.max():12.2f} {'':>12} "
        f"{ct.mean():15.3f}")

with open(os.path.join(RES, f"spread_report_{CCY}{'_'+TAG if TAG else ''}.json"),
          "w") as f:
    json.dump(dict(ccy=CCY, n=N, names=names, R1=R1, R2=R2,
                   R3={k: v for k, v in R3.items()}, tolls=TOLLS, R4=R4,
                   R5=R5, R6=R6), f, indent=1, default=float)
log("")
log(f"    -> results_crypto/spread_report_{CCY}.json")
dump_log(f"spread_report_{CCY}{'_'+TAG if TAG else ''}_log.txt")
