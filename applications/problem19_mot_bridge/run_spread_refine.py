"""
C7: how much of the capped structure's tail is ECONOMICS and how much is the
GRID?  -- the check that decides how sections 3, 4 and 6 must be read.

`run_spread_c6.py` found that the capped payoff's continuum-extension violations
(worst -749 bp at n = 48, -378 bp at n = 96) CLEAR at n = 192, landing at
-0.013 bp -- identical to the naked call's own control.  The 275-date walk-
forward runs at n = 96, which is round 2's own historical grid, so its
-1315 bp frictionless tail is under suspicion of being the same artefact.

This script settles it on the actual offending trials rather than by argument:
every trial whose n = 96 frictionless slack is negative or in the worst 15, for
every payoff, is RE-SOLVED at n = 192 and n = 256 and its slack recomputed.  If
the tail is discretisation it disappears; if it is economics it does not.

The costs are held at their n = 96 values and the corrected quantity is reported
as FRICTIONLESS slack plus that trial's own already-computed cost, which is
labelled as such: the fee bill is a ~30 bp quantity with a ~2 bp grid
sensitivity, and the effect under test is 1,300 bp.
"""
import json
import os
import sys
from datetime import date

import numpy as np

from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_hedge import calibrate_to_dvol, hedge_value_at, leg_hedge
from p19f_shortchain import (SPX_FS, cached_marginals, fit_slices_cached,
                             leg_sigma)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
VARIANT = sys.argv[2] if len(sys.argv) > 2 else "futlock"
NS = [int(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3
                       else ["192", "256"])]
WORST = int(sys.argv[4]) if len(sys.argv) > 4 else 15
H1D, H2D = 30, 60
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])

with open(os.path.join(RES, f"spread_backtest_{CCY}.json")) as f:
    D = json.load(f)
recs = {r["t"]: r for r in D["records"]}
names = list(D["records"][0]["p"].keys())

rows, asof, stamp = load_chain(CCY)
S0 = spot_index(CCY)
TH0 = tuple(fit_slices_cached(rows, [date(2026, 9, 25)], S0, asof.date(), stamp,
                              CCY, RES)[0]["svi"]["theta"])
dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}

log(f"C7  {CCY.upper()} grid refinement of the tail, variant {VARIANT}, "
    f"base grid n = {D['ngrid']}, refined to {NS}")
log("")

OUT = {}
for nm in names:
    sl = {t: r["p"][nm][VARIANT]["slack_up"] for t, r in recs.items()}
    neg = [t for t in sl if sl[t] < 0]
    worst = sorted(sl, key=lambda t: sl[t])[:WORST]
    todo = sorted(set(neg) | set(worst))
    log(f"    {nm}: {len(neg)} trials with negative n = {D['ngrid']} slack, "
        f"{len(todo)} re-solved (negatives + worst {WORST})")
    log(f"    {'date':12} {'k':>8} {'k2':>8} " +
        f"{'n=' + str(D['ngrid']):>12} " +
        " ".join(f"{'n='+str(n):>12}" for n in NS))
    res = []
    for t in todo:
        r = recs[t]
        v = r["p"][nm][VARIANT]
        d = date(*[int(x) for x in t.split("-")])
        i = pos[d]
        S_W, S_E = r["S_W"], r["S_E"]
        F_W, F_E = v["F_W"], v["F_E"]
        R_real = S_E / S_W
        c = calibrate_to_dvol(TH0, r["dvol"] / 100.0)
        row = dict(t=t, base=sl[t], cost=v["sup_fees"] + v["sup_fund_net"])
        for n in NS:
            mm = cached_marginals(TH0, c, n)
            if mm is None:
                row[str(n)] = None
                continue
            g, qW, qE, wATM = mm
            sig_t = float(np.sqrt(wATM))
            k_t = 1.0 + Z * sig_t
            k2 = r["pay"][nm]["k2"]
            Rm = (g[None, :] * F_E) / (g[:, None] * F_W)
            fm = np.maximum(Rm - k_t, 0.0)
            xi = max(R_real - k_t, 0.0)
            if np.isfinite(k2):
                fm = fm - np.maximum(Rm - k2, 0.0)
                xi -= max(R_real - k2, 0.0)
            up = leg_hedge(g, qW, g, qE, fm, maximise=True)
            if up is None:
                row[str(n)] = None
                continue
            hv, _ = hedge_value_at(g, up["phi"], up["psi"], up["delta"], g,
                                   S_W / F_W, S_E / F_E)
            row[str(n)] = float(hv - xi)
        res.append(row)
        log(f"    {t:12} {r['k']:8.4f} "
            f"{(r['pay'][nm]['k2'] if np.isfinite(r['pay'][nm]['k2']) else float('nan')):8.4f} "
            f"{1e4*row['base']:12.2f} " +
            " ".join(f"{1e4*row[str(n)]:12.2f}" if row[str(n)] is not None
                     else f"{'FAIL':>12}" for n in NS))
    OUT[nm] = res
    log("")

log("C7b THE CORRECTED TAIL.  The full 275-trial distribution with the re-solved")
log("    trials substituted at the finest grid, everything else left at n = 96.")
log("    Costs are the n = 96 ones (a ~30 bp quantity against a ~1,300 bp effect).")
log("")
NF = str(NS[-1])
log(f"    {'payoff':8} {'':14} {'p1 bp':>10} {'min bp':>11} {'<0':>8} "
    f"{'net loss':>10} {'net worst bp':>13}")
CORR = {}
for nm in names:
    base = np.array([recs[t]["p"][nm][VARIANT]["slack_up"] for t in sorted(recs)],
                    float)
    cost = np.array([recs[t]["p"][nm][VARIANT]["sup_fees"]
                     + recs[t]["p"][nm][VARIANT]["sup_fund_net"]
                     for t in sorted(recs)], float)
    fixed = base.copy()
    idx = {t: j for j, t in enumerate(sorted(recs))}
    nch = 0
    for row in OUT[nm]:
        if row.get(NF) is not None:
            fixed[idx[row["t"]]] = row[NF]
            nch += 1
    for lab, x in (("n = 96 (as run)", base), (f"n = {NF} on the tail", fixed)):
        net = x - cost
        log(f"    {nm:8} {lab:14} {1e4*np.percentile(x, 1):10.2f} "
            f"{1e4*x.min():11.2f} {int((x < 0).sum()):5d}/275 "
            f"{int((net < 0).sum()):6d}/275 {1e4*net.min():13.2f}")
    CORR[nm] = dict(n_refined=nch,
                    base_p1_bp=1e4 * float(np.percentile(base, 1)),
                    base_min_bp=1e4 * float(base.min()),
                    base_nneg=int((base < 0).sum()),
                    base_net_loss=int(((base - cost) < 0).sum()),
                    base_net_worst_bp=1e4 * float((base - cost).min()),
                    fix_p1_bp=1e4 * float(np.percentile(fixed, 1)),
                    fix_min_bp=1e4 * float(fixed.min()),
                    fix_nneg=int((fixed < 0).sum()),
                    fix_net_loss=int(((fixed - cost) < 0).sum()),
                    fix_net_worst_bp=1e4 * float((fixed - cost).min()),
                    fix_pnl_bp=[1e4 * float(x) for x in (fixed - cost)])
    log("")

with open(os.path.join(RES, f"spread_refine_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, variant=VARIANT, base_n=D["ngrid"], ns=NS,
                   trials=OUT, corrected=CORR,
                   dates=sorted(recs)), f, indent=1, default=float)
log(f"    -> results_crypto/spread_refine_{CCY}.json")
dump_log(f"spread_refine_{CCY}_log.txt")
