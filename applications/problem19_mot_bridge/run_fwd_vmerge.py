"""
Fold a re-run SUBSET of variants back into a completed sweep.

Why this exists, recorded rather than tidied away: the first pass of this round
ran all seven variants together, and only afterwards did the diagnostics in
`p19h_futcurve`'s header turn up the 08:00-UTC bar-alignment defect, which
affects ONLY the two dated-futures variants.  Re-running the whole 50-minute
sweep to fix two columns would be wasteful, and quietly hand-editing a results
file would be worse.  So the two variants are re-solved into their own tagged
file and folded back here, with three assertions that make a silent mismatch
impossible:

  * the two files must agree on `ngrid`, `step` and the date list;
  * every field the fold does NOT own -- `payoff`, `k`, `S_t`, `S_W`, `S_E` --
    must be bit-identical between them, since those do not depend on the
    forward at all;
  * the variants being folded in must already exist in the target, so a typo
    cannot silently add a column instead of replacing one.
"""
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, log

CCY = "btc"
TAG = sys.argv[1] if len(sys.argv) > 1 else "futfix"

main_p = os.path.join(RES, f"fwd_backtest_{CCY}.json")
new_p = os.path.join(RES, f"fwd_backtest_{CCY}_{TAG}.json")
with open(main_p) as f:
    M = json.load(f)
with open(new_p) as f:
    N = json.load(f)

if (M["ngrid"], M["step"]) != (N["ngrid"], N["step"]):
    raise SystemExit("run settings differ between the two files")
mrec = {r["t"]: r for r in M["records"]}
nrec = {r["t"]: r for r in N["records"]}
if set(mrec) != set(nrec):
    raise SystemExit(f"date sets differ: {len(mrec)} vs {len(nrec)}")
for v in N["variants"]:
    if v not in M["variants"]:
        raise SystemExit(f"variant {v} is not in the target file -- typo?")

INVARIANT = ["payoff", "k", "S_t", "S_W", "S_E", "dvol", "sig"]
worst = {k: 0.0 for k in INVARIANT}
for t, r in mrec.items():
    for k in INVARIANT:
        worst[k] = max(worst[k], abs(float(r[k]) - float(nrec[t][k])))
log(f"    folding {', '.join(N['variants'])} from {os.path.basename(new_p)} "
    f"into {os.path.basename(main_p)}")
log(f"    {len(mrec)} dates, matched exactly")
log("    forward-INDEPENDENT fields must be bit-identical between the two runs:")
for k in INVARIANT:
    log(f"      max |diff| {k:8} = {worst[k]:.3e}")
if max(worst.values()) > 0.0:
    raise SystemExit("forward-independent fields differ -- refusing to fold")

before = {}
for v in N["variants"]:
    a = np.array([mrec[t]["v"][v]["sup_fund_net"] for t in mrec], float)
    before[v] = (float(a.mean()), float(a.std(ddof=1)))
for t, r in mrec.items():
    for v in N["variants"]:
        r["v"][v] = nrec[t]["v"][v]
log("")
log("    the folded columns, before and after (sup_fund_net, bp of notional):")
log(f"    {'variant':12} {'mean before':>13} {'sd before':>11} "
    f"{'mean after':>12} {'sd after':>10}")
for v in N["variants"]:
    a = np.array([mrec[t]["v"][v]["sup_fund_net"] for t in mrec], float)
    log(f"    {v:12} {1e4*before[v][0]:+13.2f} {1e4*before[v][1]:11.2f} "
        f"{1e4*a.mean():+12.2f} {1e4*a.std(ddof=1):10.2f}")

M["records"] = [mrec[t] for t in sorted(mrec)]
M["folded"] = M.get("folded", []) + [dict(tag=TAG, variants=N["variants"])]
with open(main_p, "w") as f:
    json.dump(M, f, default=float)
log("")
log(f"    -> {os.path.basename(main_p)} updated in place")
dump_log(f"fwd_vmerge_{CCY}_{TAG}_log.txt")
