"""
Merge the contiguous chunks written by `run_spread_backtest.py` with NPARTS > 1
into the single record file the reporting scripts read.

Same discipline as round 4's `run_fwd_merge.py`: the merge REFUSES a duplicate
date and REFUSES parts that disagree on the grid, the step, the payoff set or
the variant set, so a half-finished or mismatched rerun cannot be silently
folded in.
"""
import glob
import json
import os
import sys

from p19e_deribit import RES, dump_log, log

CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
TAG = sys.argv[2] if len(sys.argv) > 2 else ""
suf = f"_{TAG}" if TAG else ""

paths = sorted(glob.glob(os.path.join(RES, f"spread_backtest_{CCY}{suf}_part*.json")))
log(f"M0  merging {len(paths)} parts for {CCY.upper()}{suf}")
if not paths:
    raise SystemExit("no parts found")

meta = None
seen = {}
for p in paths:
    with open(p) as f:
        d = json.load(f)
    key = (d["ngrid"], d["step"], tuple(d["ms"]), tuple(d["variants"]))
    if meta is None:
        meta = (key, d)
    elif key != meta[0]:
        raise SystemExit(f"part {os.path.basename(p)} disagrees on config: "
                         f"{key} vs {meta[0]}")
    for r in d["records"]:
        if r["t"] in seen:
            raise SystemExit(f"duplicate date {r['t']} in {os.path.basename(p)}")
        seen[r["t"]] = r
    log(f"    {os.path.basename(p):46} {d['n']:4d} dates  "
        f"{d['records'][0]['t']} .. {d['records'][-1]['t']}")

recs = [seen[t] for t in sorted(seen)]
_, d0 = meta
OUT = dict(ccy=CCY, ngrid=d0["ngrid"], step=d0["step"], ms=d0["ms"],
           variants=d0["variants"], n=len(recs), equivalence={}, records=recs)
out = os.path.join(RES, f"spread_backtest_{CCY}{suf}.json")
with open(out, "w") as f:
    json.dump(OUT, f, default=float)
log("")
log(f"    {len(recs)} unique dates, {recs[0]['t']} .. {recs[-1]['t']}")
log(f"    -> results_crypto/{os.path.basename(out)}")
dump_log(f"spread_merge_{CCY}{suf}_log.txt")
