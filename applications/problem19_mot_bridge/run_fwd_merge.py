"""
Merge the chunked `run_fwd_backtest.py` parts into one record set and run L0,
the harness-equivalence check against round 3's own committed per-date records.

The 275-date, 7-variant sweep is ~40 minutes of LP solving on this machine.
Run once as a background process, it was killed silently and left a zero-byte
log; it is therefore run as six bounded foreground chunks instead, and this
script stitches them.  The chunks are CONTIGUOUS and disjoint by construction
(`todo[lo:hi]`), and the merge asserts that: any duplicate date is a fatal
error, not a silently-kept last-writer.
"""
import glob
import json
import os
import sys

import numpy as np

from p19e_deribit import RES, dump_log, log

# Currency (round-4-final-cleanup): argv[1] extends the merge to ETH's chunked
# parts; default preserves the original BTC-only invocation.
CCY = sys.argv[1] if len(sys.argv) > 1 else "btc"
parts = sorted(glob.glob(os.path.join(RES, f"fwd_backtest_{CCY}_part*.json")))
if not parts:
    raise SystemExit("no part files found")

recs, meta = [], None
seen = {}
for p in parts:
    with open(p) as f:
        o = json.load(f)
    meta = meta or o
    if o["variants"] != meta["variants"] or o["ngrid"] != meta["ngrid"] \
            or o["step"] != meta["step"]:
        raise SystemExit(f"part {p} disagrees with the others on the run settings")
    for r in o["records"]:
        if r["t"] in seen:
            raise SystemExit(f"duplicate date {r['t']} in {p} and {seen[r['t']]}")
        seen[r["t"]] = os.path.basename(p)
        recs.append(r)
recs.sort(key=lambda r: r["t"])
VS = meta["variants"]

log(f"    merged {len(parts)} parts -> {len(recs)} dates, "
    f"{recs[0]['t']} .. {recs[-1]['t']}")
log(f"    variants: {', '.join(VS)}   n = {meta['ngrid']}   step = {meta['step']} d")
log("")
log("L0  HARNESS EQUIVALENCE -- variant `r2` must reproduce round 3's committed")
log("    per-date records, which were produced by a DIFFERENT script")
log("    (`run_fee_backtest.py`), on every field this round recomputes.")
ref_path = os.path.join(RES, f"fee_backtest_{CCY}.json")
eq = {}
if "r2" in VS and os.path.exists(ref_path):
    with open(ref_path) as f:
        ref = {r["t"]: r for r in json.load(f)["records"]}
    pairs = [(r, ref[r["t"]]) for r in recs if r["t"] in ref]
    log(f"    {len(pairs)} of {len(recs)} dates matched against round 3's records")
    log(f"    {'field':26} {'max |diff|':>14} {'this round mean':>18} "
        f"{'round 3 mean':>15}")
    FIELDS = [("sup", "sup"), ("inf", "inf"), ("payoff", "payoff"),
              ("slack_up", "slack_up"), ("sup_fee_opt", "sup_fee_opt"),
              ("sup_fee_deliv", "sup_fee_deliv"),
              ("sup_fund_gross", "sup_fund_gross"),
              ("sup_carry_credit", "sup_carry_credit"),
              ("sup_fund_net", "sup_fund_net"), ("sup_delta", "sup_delta"),
              ("sup_fee_fwd", "sup_fee_perp")]
    for mine, theirs in FIELDS:
        a = np.array([(p[0]["v"]["r2"][mine] if mine in p[0]["v"]["r2"]
                       else p[0][mine]) for p in pairs], float)
        b = np.array([p[1][theirs] for p in pairs], float)
        eq[mine] = float(np.abs(a - b).max())
        log(f"    {mine:26} {np.abs(a-b).max():14.3e} {a.mean():18.9f} "
            f"{b.mean():15.9f}")
    log("")
    log(f"    worst |diff| over all {len(FIELDS)} fields: "
        f"{max(eq.values()):.3e}   "
        f"{'PASS' if max(eq.values()) < 1e-12 else 'CHECK'}")
else:
    log("    round 3's records not found -- equivalence check SKIPPED")

OUT = dict(ccy=CCY, ngrid=meta["ngrid"], step=meta["step"], variants=VS,
           n=len(recs), equivalence=eq, records=recs)
with open(os.path.join(RES, f"fwd_backtest_{CCY}.json"), "w") as f:
    json.dump(OUT, f, default=float)
log("")
log(f"    -> results_crypto/fwd_backtest_{CCY}.json")
dump_log(f"fwd_backtest_{CCY}_merge_log.txt")
