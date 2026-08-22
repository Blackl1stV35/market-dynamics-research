"""
Round 2 driver, step 1-2: fit every maturity the four calendars need and report
the SVI fit quality slice by slice, with the SAME statistics round 1 reported for
its four monthlies (spx_first_test.md 3.1).  This is the "are the weekly quotes
genuinely usable" gate: if the weekly fits are materially worse than the monthly
ones, every later comparison inherits that, and it has to be visible here.

F1  SVI fit quality per slice (all 23 maturities of the densest calendar)
F2  extracted-density verification per slice: unit mass, E[x] = 1, p >= 0
F3  calendar summary: gaps, per-leg forward vols, cap/sigma ratios
"""

import json
import os
import time

import numpy as np

from p19b_inspect import RES
from p19b_marginals import KGRID, density_A, verify_A
from p19c_calendars import ASOF, CALENDARS, describe, gaps
from p19c_slices import atm_vol, leg_vols, load_slices_for

OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def main():
    t0 = time.time()
    sel = CALENDARS["W23"]
    log("=" * 112)
    log("F1  SVI FIT QUALITY, ALL 23 MATURITIES OF THE DENSEST CALENDAR")
    log("=" * 112)
    slices = load_slices_for(sel)

    log(f"  {'expiry':<12}{'root':<6}{'dte':>5}{'nq_fit':>8}{'nq_raw':>8}{'k_lo':>8}{'k_hi':>7}"
        f"{'rmse_pts':>10}{'in_hs':>8}{'inside%':>9}{'ivRMSE':>9}{'min_g':>11}{'ATMvol':>8}")
    rows = []
    for sl in slices:
        s = sl["svi"]
        av = atm_vol(s["theta"], sl["T"])
        r = dict(expiry=sl["expiry"], root=sl["root"], dte=sl["dte"], T=sl["T"],
                 F=sl["F"], D=sl["D"],
                 n_quotes_fit=s["n_quotes"], n_quotes_raw=sl["n_quotes_raw"],
                 k_lo=s["k_lo"], k_hi=s["k_hi"],
                 price_rmse=s["price_rmse"],
                 rmse_halfspreads=s["price_rmse_in_halfspreads"],
                 frac_inside=s["frac_model_inside_spread"],
                 iv_rmse_bp=1e4 * s["iv_rmse"],
                 durrleman_min=s["durrleman_min"], atm_vol=av,
                 theta=s["theta"])
        rows.append(r)
        log(f"  {sl['expiry']:<12}{sl['root']:<6}{sl['dte']:>5}{s['n_quotes']:>8}"
            f"{sl['n_quotes_raw']:>8}{s['k_lo']:>8.2f}{s['k_hi']:>7.2f}"
            f"{s['price_rmse']:>10.3f}{s['price_rmse_in_halfspreads']:>8.2f}"
            f"{100*s['frac_model_inside_spread']:>8.1f}%{1e4*s['iv_rmse']:>8.0f}bp"
            f"{s['durrleman_min']:>11.2e}{100*av:>7.2f}%")
    OUT["F1_fits"] = rows

    a = np.array([r["rmse_halfspreads"] for r in rows])
    isw = np.array([r["root"] == "SPXW" for r in rows])
    log()
    log(f"  RMSE in half-spreads: SPXW slices  median {np.median(a[isw]):.2f}  "
        f"range {a[isw].min():.2f}-{a[isw].max():.2f}  (n={isw.sum()})")
    log(f"                        SPX  slices  median {np.median(a[~isw]):.2f}  "
        f"range {a[~isw].min():.2f}-{a[~isw].max():.2f}  (n={(~isw).sum()})")
    log(f"  butterfly-arbitrage-free (min Durrleman g > 0) on all {len(rows)} slices: "
        f"{bool(all(r['durrleman_min'] > 0 for r in rows))}")

    # ------------------------------------------------------------------ F2
    log()
    log("=" * 112)
    log("F2  EXTRACTED-DENSITY VERIFICATION (analytic Breeden-Litzenberger, 260,001 nodes)")
    log("=" * 112)
    log(f"  {'expiry':<12}{'dte':>5}{'int p dk':>14}{'E[x]':>14}{'min p_x':>12}{'sd(x)':>10}")
    ver = []
    for sl in slices:
        x, px, pk = density_A(sl["svi"]["theta"])
        v = verify_A(x, px, pk)
        v.update(expiry=sl["expiry"], dte=sl["dte"])
        ver.append(v)
        log(f"  {sl['expiry']:<12}{sl['dte']:>5}{v['mass']:>14.9f}{v['mean']:>14.9f}"
            f"{v['min_density']:>12.2e}{v['std']:>10.5f}")
    OUT["F2_density_verification"] = ver
    log(f"  all masses within 1e-8 of 1: "
        f"{bool(all(abs(v['mass']-1) < 1e-8 for v in ver))};  "
        f"all means within 1e-7 of 1: {bool(all(abs(v['mean']-1) < 1e-7 for v in ver))};  "
        f"all densities strictly positive: {bool(all(v['min_density'] > 0 for v in ver))}")

    # ------------------------------------------------------------------ F3
    log()
    log("=" * 112)
    log("F3  THE FOUR CALENDARS: gaps, per-leg forward vol, and cap/sigma for the +-5% cliquet")
    log("=" * 112)
    cal_out = {}
    for name, cal in CALENDARS.items():
        sub = [s for s in slices if (s["expiry"], s["root"]) in
               {(str(e), r) for e, r in cal}]
        sub = sorted(sub, key=lambda s: s["dte"])
        lv = leg_vols(sub)
        d = describe(cal)
        cal_out[name] = dict(
            **d,
            dtes=[s["dte"] for s in sub],
            sigma_leg=[float(v) for v in lv["sigma_leg"]],
            fwd_vol_ann=[float(v) for v in lv["fwd_vol_ann"]],
            cap_over_sigma=[float(0.05 / v) if v > 0 else None for v in lv["sigma_leg"]],
            min_fwd_var=float(lv["fwd_var"].min()))
        log(f"  {name}: {d['n_legs']} legs, last dte {d['dte_last']}, mean gap "
            f"{d['mean_gap']:.1f}d, max gap {d['max_gap']}d, roots {d['roots']}")
        log(f"      gaps         {d['gaps']}")
        log(f"      sigma_leg %  {[round(100*v, 2) for v in lv['sigma_leg']]}")
        log(f"      5% / sigma   {[round(0.05/v, 2) if v > 0 else None for v in lv['sigma_leg']]}")
        log(f"      min forward variance {lv['fwd_var'].min():+.3e} "
            f"({'OK' if lv['fwd_var'].min() > 0 else 'NEGATIVE -- ATM total variance not monotone'})")
    OUT["F3_calendars"] = cal_out

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log(f"\ntotal wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "weekly_fits.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "weekly_fits_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
