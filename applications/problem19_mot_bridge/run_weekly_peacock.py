"""
Round 2 driver, step 3a: the convex-order / peacock check across ALL 22
consecutive pairs of the dense weekly calendar W23.

Round 1 tested three consecutive monthly pairs (1,342 strikes) and found zero
violations at mid and at executable bid/ask.  The weekly calendar is a much
harder test: eight of the 22 pairs are ONE calendar day apart, where the required
inequality has essentially no slack.  A genuine executable violation at a
one-day gap would be a real finding about short-horizon calendar arbitrage in
weekly SPX options; a clean sweep is a much stronger confirmation of the theory's
standing hypothesis than round 1 could give.

P1  raw quotes, all consecutive W23 pairs (mid + executable)
P2  SVI-smoothed densities, all consecutive W23 pairs, violations localised
    against the fitted kappa range
P3  the discretised marginals the LP actually consumes, at the production grid
"""

import json
import os
import time

import numpy as np

from p19b_inspect import RES
from p19c_calendars import CALENDARS
from p19c_peacock import discrete_pairs, raw_quote_pairs, svi_pairs
from p19c_slices import load_slices_for, marginals_for

N_GRID = 256
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def main():
    t0 = time.time()
    slices = load_slices_for(CALENDARS["W23"])

    # ------------------------------------------------------------------ P1
    log("=" * 118)
    log("P1  RAW-QUOTE CALENDAR / CONVEX-ORDER CHECK, ALL 22 CONSECUTIVE PAIRS OF W23 (no SVI)")
    log("=" * 118)
    rows = raw_quote_pairs(slices)
    log(f"  {'pair':<26}{'gap':>5}{'roots':>11}{'strikes':>9}{'kap_lo':>8}{'kap_hi':>8}"
        f"{'midviol':>9}{'worst_mid':>12}{'pts':>9}{'exeviol':>9}{'worst_exe':>12}")
    tot_strikes = tot_mid = tot_exe = 0
    for r in rows:
        if r.get("skipped"):
            log(f"  {r['pair']:<26}  SKIPPED (no common quoted kappa)")
            continue
        tot_strikes += r["n_tested"]
        tot_mid += r["mid_violations"]
        tot_exe += r["executable_violations"]
        log(f"  {r['pair']:<26}{r['gap_days']:>5}{r['root_i']+'/'+r['root_j']:>11}"
            f"{r['n_tested']:>9}{r['kappa_lo']:>8.3f}{r['kappa_hi']:>8.3f}"
            f"{r['mid_violations']:>9}{r['mid_worst']:>12.3e}"
            f"{r['mid_worst_index_points']:>9.3f}"
            f"{r['executable_violations']:>9}{r['executable_worst']:>12.3e}")
    log()
    log(f"  TOTAL: {tot_strikes:,} test strikes over {len([r for r in rows if not r.get('skipped')])} "
        f"consecutive pairs")
    log(f"         mid-quote violations       : {tot_mid}")
    log(f"         EXECUTABLE violations      : {tot_exe}   "
        f"{'-> CLEAN' if tot_exe == 0 else '-> EXECUTABLE CALENDAR ARBITRAGE PRESENT'}")
    one_day = [r for r in rows if not r.get("skipped") and r["gap_days"] == 1]
    log(f"         of which one-day-gap pairs : {len(one_day)} pairs, "
        f"{sum(r['n_tested'] for r in one_day):,} strikes, "
        f"{sum(r['mid_violations'] for r in one_day)} mid / "
        f"{sum(r['executable_violations'] for r in one_day)} executable violations")
    OUT["P1_raw"] = rows
    OUT["P1_totals"] = dict(strikes=tot_strikes, mid=tot_mid, executable=tot_exe,
                            pairs=len([r for r in rows if not r.get("skipped")]))

    # ------------------------------------------------------------------ P2
    log()
    log("=" * 118)
    log("P2  SAME CHECK ON THE SVI-SMOOTHED DENSITIES (kappa in [0.04, 3.0], 4000 points)")
    log("=" * 118)
    sp = svi_pairs(slices)
    log(f"  {'pair':<26}{'gap':>5}{'viol':>7}{'worst':>12}{'at kappa':>10}"
        f"{'viol band':>22}{'max fitted kap':>16}{'viol inside fit':>17}")
    for r in sp:
        band = ("-" if r["violations"] == 0
                else f"[{r['violation_kappa_lo']:.3f},{r['violation_kappa_hi']:.3f}]")
        log(f"  {r['pair']:<26}{r['gap_days']:>5}{r['violations']:>7}{r['worst']:>12.2e}"
            f"{r['worst_kappa']:>10.4f}{band:>22}{r['max_fitted_kappa']:>16.4f}"
            f"{r['violations_inside_fitted']:>17}")
    nv = sum(r["violations"] for r in sp)
    nvi = sum(r["violations_inside_fitted"] for r in sp)
    log()
    log(f"  SVI-density violations: {nv} of {len(sp)*4000:,} tests over {len(sp)} pairs; "
        f"{nvi} of them inside the jointly fitted kappa range")
    OUT["P2_svi"] = sp
    OUT["P2_totals"] = dict(violations=nv, violations_inside_fitted=nvi,
                            tests=len(sp) * 4000)

    # ------------------------------------------------------------------ P3
    log()
    log("=" * 118)
    log(f"P3  THE DISCRETISED MARGINALS THE LP CONSUMES (n = {N_GRID}, method A)")
    log("=" * 118)
    grid, qs = marginals_for(slices, N_GRID)
    labels = [s["expiry"] for s in slices]
    dp = discrete_pairs(grid, qs, labels)
    worst = min(r["worst"] for r in dp)
    nviol = sum(r["violations"] for r in dp)
    log(f"  grid n = {len(grid)}, range [{grid[0]:.4f}, {grid[-1]:.4f}]")
    log(f"  consecutive pairs tested: {len(dp)}, test kappas per pair: {len(grid)}")
    log(f"  total convex-order violations (tol 1e-12): {nviol}")
    log(f"  worst  E[(k-X_j)^+] - E[(k-X_i)^+] over all pairs and kappas: {worst:.3e}")
    log(f"  all discrete means equal 1 to: "
        f"{max(abs(r['mean_i']-1) for r in dp):.2e} / {max(abs(r['mean_j']-1) for r in dp):.2e}")
    bad = [r for r in dp if r["violations"] > 0]
    for r in bad:
        log(f"    VIOLATION {r['pair']}: {r['violations']} at worst {r['worst']:.3e} "
            f"(kappa {r['worst_kappa']:.4f})")
    OUT["P3_discrete"] = dict(n=len(grid), pairs=dp, total_violations=nviol, worst=worst)

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log(f"\ntotal wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "weekly_peacock.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "weekly_peacock_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
