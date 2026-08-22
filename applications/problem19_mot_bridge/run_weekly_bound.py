"""
Round 2 driver, step 3b/4: the headline model-free bounds on the four calendars.

B0  the calendar repair: how badly independent per-slice SVI fitting breaks
    convex order on each calendar, how much has to move to fix it, and whether
    the LP is feasible at all without the repair
B1  the +-5% cliquet band on M4 / M7 / W12 / W23, at converged grid resolution,
    with the grid-convergence sweep round 1's own 5.2 insists on
B2  the naive Black-Scholes benchmark per calendar, and the side-by-side
    comparison table against round 1's published numbers
"""

import json
import os
import time

import numpy as np

from p19b_chain import chain_bound, cliquet_leg
from p19b_inspect import RES
from p19c_bench import bs_cliquet
from p19c_calendars import CALENDARS, describe
from p19c_repair import convex_order_violations, repair_calendar
from p19c_slices import forwards, load_slices_for, marginals_for

CAP, FLOOR = 0.05, -0.05
NS = [32, 64, 128, 256]
N_HEAD = 256
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def prepare(name, n, method="A", repair=True):
    """slices, grid, repaired marginals, forwards, repair report."""
    slices = load_slices_for(CALENDARS[name], verbose=False)
    grid, qs = marginals_for(slices, n, method=method)
    nv0, worst0 = convex_order_violations(grid, qs)
    rep = None
    if repair:
        qs, rep = repair_calendar(grid, qs)
    nv1, worst1 = convex_order_violations(grid, qs)
    return dict(name=name, slices=slices, grid=grid, qs=qs, F=forwards(slices),
                viol_before=nv0, worst_before=worst0,
                viol_after=nv1, worst_after=worst1, repair=rep)


def main():
    t0 = time.time()

    # ------------------------------------------------------------------ B0
    log("=" * 116)
    log(f"B0  CALENDAR REPAIR DIAGNOSTICS (n = {N_HEAD}, method A)")
    log("=" * 116)
    log("  Independent per-slice SVI fitting injects calendar arbitrage the market does not")
    log("  have.  Round 1 predicted this (4.2) and did not hit it; a dense calendar does.")
    log(f"  {'cal':<6}{'legs':>6}{'viol before':>13}{'worst before':>15}{'viol after':>12}"
        f"{'worst after':>14}{'max put move':>14}{'in idx pts':>12}{'max TV':>10}{'in halfsp':>10}")
    preps = {}
    b0 = {}
    for name in ["M4", "M7", "W12", "W23"]:
        p = prepare(name, N_HEAD)
        preps[name] = p
        DF = p["slices"][-1]["D"] * p["slices"][-1]["F"]
        # express each slice's repair move in that slice's own quoted half-spreads
        for r, sl in zip(p["repair"], p["slices"]):
            dfi = sl["D"] * sl["F"]
            hs = float(np.median([max(0.5 * q["spread"], 0.025) for q in sl["quotes"]]))
            r["max_put_increase_index_points"] = r["max_put_increase"] * dfi
            r["median_half_spread_points"] = hs
            r["max_put_increase_in_half_spreads"] = r["max_put_increase"] * dfi / hs
        mx = max(r["max_put_increase"] for r in p["repair"])
        mxhs = max(r["max_put_increase_in_half_spreads"] for r in p["repair"])
        tv = max(r["total_variation"] for r in p["repair"])
        b0[name] = dict(legs=len(p["slices"]), max_move_half_spreads=mxhs,
                        viol_before=p["viol_before"],
                        worst_before=p["worst_before"], viol_after=p["viol_after"],
                        worst_after=p["worst_after"], max_put_increase=mx,
                        max_put_increase_index_points=mx * DF, max_total_variation=tv,
                        per_slice=p["repair"])
        log(f"  {name:<6}{len(p['slices']):>6}{p['viol_before']:>13}{p['worst_before']:>15.2e}"
            f"{p['viol_after']:>12}{p['worst_after']:>14.2e}{mx:>14.2e}{mx*DF:>12.4f}"
            f"{tv:>10.2e}{mxhs:>10.2f}")
    OUT["B0_repair"] = b0

    log()
    log("  Feasibility of the martingale LP WITHOUT the repair (one leg per consecutive pair):")
    feas = {}
    for name in ["M4", "W23"]:
        p = prepare(name, N_HEAD, repair=False)
        leg = cliquet_leg(p["F"], CAP, FLOOR)
        r = chain_bound([p["grid"]] * len(p["slices"]), p["qs"], leg, maximise=True)
        feas[name] = dict(ok=bool(r["ok"]), status=str(r.get("status")),
                          failed_leg=r.get("leg"))
        log(f"    {name}: ok = {r['ok']}"
            + ("" if r["ok"] else f"   FAILED at leg {r.get('leg')}: {r.get('status')}"))
    OUT["B0_feasibility_unrepaired"] = feas

    # ------------------------------------------------------------------ B1
    log()
    log("=" * 116)
    log(f"B1  MODEL-FREE BAND FOR THE +-5% CLIQUET, GRID SWEEP, ALL FOUR CALENDARS")
    log("=" * 116)
    log("  payoff  sum_i min(+5%, max(-5%, S(T_i)/S(T_(i-1)) - 1)),  S(T_0) = spot,")
    log("  identical horizon (today -> 2027-03-19, 209 days) in every case.")
    conv = {}
    for name in ["M4", "M7", "W12", "W23"]:
        log()
        d = describe(CALENDARS[name])
        log(f"  {name}: {d['n_legs']} legs, mean gap {d['mean_gap']:.1f}d, max gap {d['max_gap']}d")
        log(f"    {'n':>5}{'sup':>13}{'inf':>13}{'width':>12}{'d(sup)':>11}{'d(inf)':>11}{'wall_s':>9}")
        rows, prev = [], None
        for n in NS:
            p = prepare(name, n)
            leg = cliquet_leg(p["F"], CAP, FLOOR)
            hi = chain_bound([p["grid"]] * len(p["slices"]), p["qs"], leg, maximise=True)
            lo = chain_bound([p["grid"]] * len(p["slices"]), p["qs"], leg, maximise=False)
            if not (hi["ok"] and lo["ok"]):
                log(f"    n={n}: FAILED {hi.get('status')} / {lo.get('status')}")
                continue
            r = dict(n=len(p["grid"]), sup=hi["value"], inf=lo["value"],
                     width=hi["value"] - lo["value"], wall=hi["wall"] + lo["wall"],
                     legs_sup=[l["value"] for l in hi["legs"]],
                     legs_inf=[l["value"] for l in lo["legs"]],
                     viol_before=p["viol_before"], viol_after=p["viol_after"])
            ds = "" if prev is None else f"{r['sup']-prev['sup']:+.2e}"
            di = "" if prev is None else f"{r['inf']-prev['inf']:+.2e}"
            rows.append(r)
            prev = r
            log(f"    {r['n']:>5}{r['sup']:>13.8f}{r['inf']:>13.8f}{r['width']:>12.8f}"
                f"{ds:>11}{di:>11}{r['wall']:>9.1f}")
        conv[name] = rows
    OUT["B1_convergence"] = conv

    # ------------------------------------------------------------------ B2
    log()
    log("=" * 116)
    log("B2  NAIVE BLACK-SCHOLES BENCHMARK AND THE SIDE-BY-SIDE COMPARISON")
    log("=" * 116)
    comp = {}
    log(f"  {'cal':<6}{'legs':>6}{'mean gap':>10}{'max gap':>9}{'inf':>11}{'sup':>11}"
        f"{'width':>11}{'BS':>11}{'width/BS':>10}{'width/mid':>11}")
    for name in ["M4", "M7", "W12", "W23"]:
        r = conv[name][-1]
        p = preps[name]
        bs, se, diag = bs_cliquet(p["slices"], p["F"],
                                  np.full(len(p["slices"]), CAP),
                                  np.full(len(p["slices"]), FLOOR))
        d = describe(CALENDARS[name])
        mid = 0.5 * (r["sup"] + r["inf"])
        comp[name] = dict(n_legs=d["n_legs"], mean_gap=d["mean_gap"], max_gap=d["max_gap"],
                          inf=r["inf"], sup=r["sup"], width=r["width"],
                          bs=bs, bs_se=se, width_over_bs=r["width"] / bs,
                          width_over_mid=r["width"] / mid if mid != 0 else None,
                          midpoint=mid, sup_over_bs=r["sup"] / bs,
                          bs_inside=bool(r["inf"] <= bs <= r["sup"]),
                          n=r["n"], sigma_leg=diag["sigma_leg"],
                          cap_over_sigma=[CAP / s for s in diag["sigma_leg"]])
        log(f"  {name:<6}{d['n_legs']:>6}{d['mean_gap']:>10.1f}{d['max_gap']:>9}"
            f"{r['inf']:>11.6f}{r['sup']:>11.6f}{r['width']:>11.6f}{bs:>11.6f}"
            f"{r['width']/bs:>10.2f}x{100*r['width']/mid:>10.0f}%")
    OUT["B2_comparison"] = comp
    log()
    log("  (width/BS = band width as a multiple of the naive Black-Scholes point estimate;")
    log("   width/mid = band width as a percentage of its own midpoint -- round 1's single-")
    log("   period forward-start benchmark was 32% on this measure.)")
    log(f"  Black-Scholes estimate inside the band on every calendar: "
        f"{all(v['bs_inside'] for v in comp.values())}")

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log(f"\ntotal wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "weekly_bound.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "weekly_bound_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
