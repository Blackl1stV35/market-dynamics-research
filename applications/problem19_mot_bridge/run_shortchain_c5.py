"""
S3b: C5, the MECHANICAL no-look-ahead test, in its own script.

Why separate: the first version of this test lived inside `run_shortchain_checks.py`
and it was WRONG in a way worth recording rather than quietly fixing.  It corrupted
the future index path by a COMMON multiplicative factor (every level from t onward
x 1.37) and then checked that the realised payoff changed.  It did not change --
and it could not have, because the payoff is
    (S_E / S_W - k)^+
i.e. a RATIO, in which any common scale factor cancels exactly.  The test reported
`max |change in realised payoff| = 0.0000`, which is precisely the "no teeth"
condition the test itself was written to detect, so the defect announced itself.
It is fixed here by corrupting with a factor that VARIES along the path,

    level_j  ->  level_j * exp(0.02 * (j - cut))     for j > cut,

so `S_W` and `S_E` are moved by different amounts and the ratio genuinely changes
(by exp(0.6) over the 30-day gap).  `S_t` (which is the ds[pos-1] print, index
`cut`) and the carry are untouched.

The corruption must be applied SEPARATELY for each date: "the future" is
date-relative, so a single global corruption would also poison the `S_t` of every
later date and the test would fail for the wrong reason.

WHAT MUST HOLD:
  * the bound, the strike and `S_t` are bit-identical  -> no look-ahead
  * the realised payoff changes                        -> the test has teeth
"""
import json
import os
import sys

import numpy as np

from p19b_svi import svi_w
from p19e_backtest import load_dvol, load_index
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19f_shortchain import (BTC_SEL2, SPX_FS, fit_slices_cached, leg_sigma,
                             volmatched_strike, walk_forward)

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
CAP = 0.1417
NG = 96
Z = (SPX_FS["k"] - 1.0) / leg_sigma(SPX_FS["T1"], SPX_FS["T2"], SPX_FS["fwd_vol"])

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
slices = fit_slices_cached(rows, BTC_SEL2, S, asof.date(), stamp, CCY, RES)
TH0 = tuple(slices[0]["svi"]["theta"])

dv = load_dvol(CCY)
ix = load_index(CCY)
ds = sorted(ix)
pos = {d: i for i, d in enumerate(ds)}
dates = [d for d in sorted(dv) if d in pos]

log(f"C5  NO LOOK-AHEAD for {CCY.upper()}, checked mechanically (not asserted).")
log("    For each tested date, the panel is rebuilt with THAT DATE's own future")
log("    corrupted by a PATH-VARYING factor exp(0.02*(j-cut)) applied to every index")
log("    level strictly after the date's own S_t print.  A common multiplicative")
log("    factor would cancel in the ratio payoff -- that was the first version of")
log("    this test and it correctly reported itself as having no teeth.")
log("")
log(f"    {'date':>12} {'d sup':>10} {'d inf':>10} {'d k_t':>10} {'d S_t':>10} "
    f"{'payoff base':>12} {'payoff alt':>11} {'d payoff':>10}")

cands = dates[::220][:10]
recs, dsup, dinf, dk, dSt, dxi = [], 0.0, 0.0, 0.0, 0.0, 0.0
for d0 in cands:
    b0 = walk_forward(dv, ix, ds, pos, [d0], TH0, Z, NG, CAP, step=1,
                      tag="c5", verbose=False)
    if not b0:
        continue
    cut = pos[d0] - 1
    ix2 = {d: ((v[0] * float(np.exp(0.02 * (pos[d] - cut))), v[1], v[2])
               if pos[d] > cut else v) for d, v in ix.items()}
    a0 = walk_forward(dv, ix2, ds, pos, [d0], TH0, Z, NG, CAP, step=1,
                      tag="c5", verbose=False)
    if not a0:
        continue
    b, a = b0[0], a0[0]
    r = dict(t=d0, dsup=abs(b["fs_sup"] - a["fs_sup"]),
             dinf=abs(b["fs_inf"] - a["fs_inf"]),
             dk=abs(b["k"] - a["k"]), dSt=abs(b["S_t"] - a["S_t"]),
             xi_b=b["fs_payoff"], xi_a=a["fs_payoff"],
             dxi=abs(b["fs_payoff"] - a["fs_payoff"]))
    log(f"    {d0:>12} {r['dsup']:10.2e} {r['dinf']:10.2e} {r['dk']:10.2e} "
        f"{r['dSt']:10.2e} {r['xi_b']:12.6f} {r['xi_a']:11.6f} {r['dxi']:10.6f}")
    recs.append(r)
    dsup, dinf = max(dsup, r["dsup"]), max(dinf, r["dinf"])
    dk, dSt, dxi = max(dk, r["dk"]), max(dSt, r["dSt"]), max(dxi, r["dxi"])

log("")
log(f"    dates tested: {len(recs)}")
log(f"    max |change in sup|             = {dsup:.2e}   (must be exactly 0)")
log(f"    max |change in inf|             = {dinf:.2e}   (must be exactly 0)")
log(f"    max |change in strike k_t|      = {dk:.2e}   (must be exactly 0)")
log(f"    max |change in S_t|             = {dSt:.2e}   (must be exactly 0)")
log(f"    max |change in realised payoff| = {dxi:.6f}   (must be > 0: teeth)")
ok = (dsup == 0.0 and dinf == 0.0 and dk == 0.0 and dSt == 0.0 and dxi > 0.0)
log(f"    VERDICT: {'PASS' if ok else 'FAIL'}")

with open(os.path.join(RES, f"shortchain_c5_{CCY}.json"), "w") as f:
    json.dump(dict(ccy=CCY, n=len(recs), dsup=dsup, dinf=dinf, dk=dk, dSt=dSt,
                   dxi=dxi, passes=bool(ok), rows=recs), f, indent=1, default=float)
dump_log(f"shortchain_c5_{CCY}_log.txt")
