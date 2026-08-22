"""
Round 2 driver, step 6: the CONFOUND-FREE version of the calendar-density test.

run_weekly_bound.py compares cliquets whose legs ARE the calendar, so denser
quoting also means a different product.  Here the product is frozen -- round 1's
own payoff on round 1's own monitoring dates -- and the intervening quoted
maturities enter only as extra marginal constraints.  This is the exact question
round 1's 10(d) actually claimed ("the lever is quoting density along the
calendar"): does knowing the market's own quoted marginals INSIDE a gap narrow
the model-free band for a payoff that does not look at them?

R1  the 91-day gap (2026-12-18 -> 2027-03-19), round 1's single largest
    contributor at 49% of its whole band: refine it with 1, 2 and 4 intermediate
    quoted maturities and watch sup / inf
R2  the 63-day gap (2026-10-16 -> 2026-12-18) refined the same way
R3  the same test on the payoff round 1 found nearly priceable, a single-period
    forward-start call, where any tightening would be most visible in relative
    terms
R4  grid-refinement control: R1 repeated at several n, so a null result cannot be
    dismissed as a coarse-grid artefact
"""

import json
import os
import time

import numpy as np

from p19b_inspect import RES
from p19c_calendars import CALENDARS
from p19c_refine import (cliquet_block_payoff, forward_start_block_payoff,
                         refined_block)
from p19c_repair import convex_order_violations, repair_calendar
from p19c_slices import load_slices_for, marginals_for

CAP, FLOOR = 0.05, -0.05
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def setup(n):
    slices = load_slices_for(CALENDARS["W23"], verbose=False)
    grid, qs = marginals_for(slices, n)
    qs, _ = repair_calendar(grid, qs)
    by_dte = {s["dte"]: i for i, s in enumerate(slices)}
    return slices, grid, qs, by_dte


def ladder(slices, grid, qs, by_dte, a, b, inter_sets, payoff):
    """Run sup/inf on a block a->b for a ladder of intermediate maturity sets."""
    ia, ib = by_dte[a], by_dte[b]
    f = payoff(grid, slices[ia]["F"], slices[ib]["F"])
    rows = []
    base = None
    for tag, inter in inter_sets:
        idx = [ia] + [by_dte[d] for d in inter] + [ib]
        margs = [qs[i] for i in idx]
        hi = refined_block(grid, margs, f, maximise=True)
        lo = refined_block(grid, margs, f, maximise=False)
        if not (hi["ok"] and lo["ok"]):
            log(f"    {tag:<28} FAILED  {hi.get('status') or lo.get('status')}")
            rows.append(dict(tag=tag, intermediates=list(inter), ok=False,
                             status=str(hi.get("status") or lo.get("status"))))
            continue
        w = hi["value"] - lo["value"]
        if base is None:
            base = w
        rows.append(dict(tag=tag, intermediates=list(inter), ok=True,
                         sup=hi["value"], inf=lo["value"], width=w,
                         width_vs_base=w / base, nvar=hi["nvar"], nrow=hi["nrow"],
                         wall=hi["wall"] + lo["wall"]))
        log(f"    {tag:<28}{hi['value']:>13.8f}{lo['value']:>13.8f}{w:>12.8f}"
            f"{100*w/base:>10.4f}%{hi['nvar']:>10,}{hi['wall']+lo['wall']:>8.1f}s")
    return rows


def main():
    t0 = time.time()
    N = int(os.environ.get("P19C_N", "32"))
    slices, grid, qs, by_dte = setup(N)
    nv, worst = convex_order_violations(grid, qs)
    log("=" * 118)
    log(f"CALENDAR-REFINEMENT TEST  (common grid n = {len(grid)}, W23 marginals, repaired)")
    log("=" * 118)
    log(f"  convex-order violations after repair: {nv} (worst {worst:.2e})")
    log(f"  available quoted maturities (dte): {sorted(by_dte)}")
    OUT["n"] = len(grid)
    hdr = (f"    {'intermediate maturities':<26}{'sup':>14}{'inf':>14}{'width':>13}"
           f"{'vs base':>11}{'nvar':>11}{'wall':>9}")

    sets91 = [("none (round-1 setting)", []),
              ("+160d", [160]),
              ("+146d, +181d", [146, 181]),
              ("+131,146,160,181", [131, 146, 160, 181])]
    sets63 = [("none (round-1 setting)", []),
              ("+90d", [90]),
              ("+69d, +100d", [69, 100]),
              ("+69,73,74,90,100", [69, 73, 74, 90, 100])]

    # ------------------------------------------------------------------ R1
    log()
    log("R1  THE 91-DAY GAP  2026-12-18 (118d) -> 2027-03-19 (209d), one cliquet leg")
    log("    round 1 (8.2b): this single leg carried 49% of the entire 4-period band,")
    log("    and round 1 (10d) read that as 'the lever is quoting density along the calendar'.")
    log(hdr)
    OUT["R1_gap91_cliquet"] = ladder(
        slices, grid, qs, by_dte, 118, 209, sets91,
        lambda g, Fa, Fb: cliquet_block_payoff(g, Fa, Fb, CAP, FLOOR))

    # ------------------------------------------------------------------ R2
    log()
    log("R2  THE 63-DAY GAP  2026-10-16 (55d) -> 2026-12-18 (118d), one cliquet leg")
    log(hdr)
    OUT["R2_gap63_cliquet"] = ladder(
        slices, grid, qs, by_dte, 55, 118, sets63,
        lambda g, Fa, Fb: cliquet_block_payoff(g, Fa, Fb, CAP, FLOOR))

    # ------------------------------------------------------------------ R3
    log()
    log("R3  FORWARD-START CALL (S_209/S_118 - k)^+ ON THE SAME 91-DAY GAP")
    log("    round 1's 8.3 found this payoff family the closest to model-free priceable")
    r3 = {}
    for k in (0.98, 1.00, 1.02):
        log(f"  strike k = {k:.2f}")
        log(hdr)
        r3[f"k={k:.2f}"] = ladder(
            slices, grid, qs, by_dte, 118, 209, sets91,
            lambda g, Fa, Fb, kk=k: forward_start_block_payoff(g, Fa, Fb, kk))
    OUT["R3_forward_start"] = r3

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log("")
    log(f"total wall {OUT['wall_seconds']} s")
    tag = f"_n{len(grid)}"
    with open(os.path.join(RES, f"weekly_refine{tag}.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, f"weekly_refine{tag}_log.txt"), "w") as f:
        f.write(chr(10).join(LOG) + chr(10))


if __name__ == "__main__":
    main()
