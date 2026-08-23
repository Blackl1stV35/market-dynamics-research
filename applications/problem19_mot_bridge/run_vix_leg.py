"""
Round 3, step 2: the leg-[W,E] computation, where the VIX constraint actually acts.

L0  setup and the nu atoms
L1  DEGENERATE CHECK: nu = a single atom at its own mean.  Then (N) says nothing
    beyond the mean, and attempt 7's Lemma 2.4(i) says the mean is free.  The
    constrained bound must therefore reproduce the unconstrained one EXACTLY.
L2  grid convergence, unconstrained vs VIX-constrained, sup and inf
L3  the cross-check: mode "per_l" against the (n_W*n_E)-variable convex-order LP
L4  the per-(i,l) slack diagnostic
L5  a forward-start call on the same leg -- the undiluted measure of the effect
"""

import json
import os
import sys
import time
from datetime import date

import numpy as np

import p19d_logcontract as LC
import p19d_vixmarg as VM
from p19b_chain import cliquet_leg, forward_start_leg, two_marginal_mot
from p19b_inspect import RES
from p19c_slices import forwards, load_slices_for
from p19d_grids import per_maturity_grids

SEL = [(date(2026, 9, 16), "SPXW"), (date(2026, 10, 16), "SPX"),
       (date(2026, 12, 18), "SPX"), (date(2027, 3, 19), "SPX")]
VIX_W = (date(2026, 9, 16), "VIX")
CAP, FLOOR = 0.05, -0.05
K_CAP = 2.0            # base case: SVI extrapolation of the VIX wing to VIX ~ 117
M_ATOMS = 24

LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def setup():
    sls = load_slices_for(SEL, verbose=False)
    vsl = VM.load_vix_slices([VIX_W], verbose=False)[0]
    return sls, vsl, forwards(sls)


def leg_data(sls, F, n):
    gq = per_maturity_grids(sls[:2], n)
    u, qu, _ = gq[0]
    v, qv, _ = gq[1]
    fmat = cliquet_leg(F, CAP, FLOOR)(2, u, v)
    m_disc = float(qv @ np.log(v)) - float(qu @ np.log(u))
    return u, qu, v, qv, fmat, m_disc


def main():
    out = {}
    sls, vsl, F = setup()
    th_v, Fv = vsl["svi"]["theta"], vsl["F"]

    log("=" * 78)
    log("L0  SETUP")
    log("=" * 78)
    y0, nu0, ninfo = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=K_CAP)
    log(f"  nu: {ninfo['n_atoms']} atoms, k_cap {K_CAP}, VIX support "
        f"[{ninfo['vix_min']:.2f}, {ninfo['vix_max']:.2f}]")
    log(f"      E[V] continuum {ninfo['EV_cont']:.8f}  discretised {ninfo['EV_disc']:.8f}  "
        f"(rel {ninfo['EV_disc']/ninfo['EV_cont']-1:+.2e})")
    log(f"      mean(nu) = {float(nu0 @ y0):.8f}   sd(nu) = "
        f"{float(np.sqrt(nu0 @ (y0 - nu0@y0)**2)):.8f}   "
        f"cv = {float(np.sqrt(nu0 @ (y0 - nu0@y0)**2) / abs(nu0@y0)):.4f}")
    out["L0"] = dict(nu_info=ninfo, mean_nu=float(nu0 @ y0),
                     sd_nu=float(np.sqrt(nu0 @ (y0 - nu0 @ y0) ** 2)))

    # ------------------------------------------------------------------- L1
    log()
    log("=" * 78)
    log("L1  DEGENERATE CHECK: a one-atom nu must change NOTHING")
    log("=" * 78)
    n = 64
    u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
    deg = {}
    for maxi in (True, False):
        r0 = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)
        y1 = np.array([m_disc])
        nu1 = np.array([1.0])
        r1 = LC.leg_lp_vix(u, qu, v, qv, y1, nu1, fmat, mode="per_l", maximise=maxi)
        r2 = LC.leg_lp_vix(u, qu, v, qv, y1, nu1, fmat, mode="per_il", maximise=maxi)
        p2 = f"{r2['value']:.12f} (diff {r2['value']-r0['value']:+.2e})" if r2["ok"]             else "INFEASIBLE (grid artefact -- see L4)"
        log(f"  {'sup' if maxi else 'inf'}: unconstrained {r0['value']:.12f}  "
            f"per_l {r1['value']:.12f} (diff {r1['value']-r0['value']:+.2e})  "
            f"per_il {p2}")
        deg["sup" if maxi else "inf"] = dict(unc=r0["value"], per_l=r1["value"],
                                             per_il=r2.get("value"))
    out["L1"] = deg

    # ------------------------------------------------------------------- L2
    log()
    log("=" * 78)
    log("L2  GRID CONVERGENCE: leg 2 bound, unconstrained vs VIX-constrained (per_l)")
    log("=" * 78)
    log(f"  {'n':>5} {'m_disc':>13} {'scale':>7} {'unc inf':>12} {'unc sup':>12} "
        f"{'unc width':>11} {'vix inf':>12} {'vix sup':>12} {'vix width':>11} "
        f"{'tighten':>9} {'gap':>10} {'s':>7}")
    conv = {}
    for n in (32, 48, 64, 96, 128, 192, 256):
        t0 = time.time()
        u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
        y2, sinfo = LC.rescale_nu(y0, nu0, m_disc, "mult")
        row = dict(n=n, m_disc=m_disc, scale=sinfo["factor"])
        for maxi in (True, False):
            k = "sup" if maxi else "inf"
            r0 = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)
            r1 = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_l", maximise=maxi)
            row[f"unc_{k}"] = r0["value"] if r0["ok"] else None
            row[f"vix_{k}"] = r1["value"] if r1["ok"] else None
            row[f"gap_{k}"] = r1.get("dual_gap")
            row[f"ok_{k}"] = bool(r1["ok"])
        uw = row["unc_sup"] - row["unc_inf"]
        vw = row["vix_sup"] - row["vix_inf"]
        row["unc_width"], row["vix_width"] = uw, vw
        row["tighten"] = 1.0 - vw / uw
        row["wall"] = time.time() - t0
        conv[n] = row
        log(f"  {n:>5} {m_disc:>+13.8f} {sinfo['factor']:>7.4f} {row['unc_inf']:>12.8f} "
            f"{row['unc_sup']:>12.8f} {uw:>11.8f} {row['vix_inf']:>12.8f} "
            f"{row['vix_sup']:>12.8f} {vw:>11.8f} {100*row['tighten']:>8.3f}% "
            f"{max(abs(row['gap_sup']), abs(row['gap_inf'])):>10.1e} {row['wall']:>6.1f}")
        sys.stdout.flush()
    out["L2"] = conv

    # ------------------------------------------------------------------- L3
    log()
    log("=" * 78)
    log("L3  CROSS-CHECK: mode 'per_l'  ==  the convex-order LP  nu <=_cx law(ln(X_E/X_W))")
    log("=" * 78)
    xc = {}
    for n in (32, 48, 64, 96, 128):
        u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
        y2, _ = LC.rescale_nu(y0, nu0, m_disc, "mult")
        rowd = {}
        for maxi in (True, False):
            k = "sup" if maxi else "inf"
            a = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_l", maximise=maxi)
            b = LC.leg_lp_convex_order(u, qu, v, qv, y2, nu0, fmat, maximise=maxi)
            rowd[k] = dict(per_l=a["value"] if a["ok"] else None,
                           cx=b["value"] if b["ok"] else None,
                           diff=(a["value"] - b["value"]) if (a["ok"] and b["ok"]) else None,
                           wall_per_l=a["wall"], wall_cx=b["wall"])
        xc[n] = rowd
        log(f"  n={n:>4}  sup: per_l {rowd['sup']['per_l']:.10f}  cx {rowd['sup']['cx']:.10f}  "
            f"diff {rowd['sup']['diff']:+.2e}   |  inf: per_l {rowd['inf']['per_l']:.10f}  "
            f"cx {rowd['inf']['cx']:.10f}  diff {rowd['inf']['diff']:+.2e}")
        sys.stdout.flush()
    out["L3"] = xc

    # ------------------------------------------------------------------- L4
    log()
    log("=" * 78)
    log("L4  THE per-(i,l) SLACK DIAGNOSTIC (is the stronger conditioning feasible?)")
    log("=" * 78)
    log(f"  {'n':>5} {'cells':>7} {'dropped':>8} {'drop mass':>11} {'min L1 slack':>14} "
        f"{'max row':>11} {'rel to |m|':>11}")
    sl4 = {}
    for n in (32, 48, 64, 96, 128):
        u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
        y2, _ = LC.rescale_nu(y0, nu0, m_disc, "mult")
        r = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_il",
                          maximise=True, minimise_slack=True)
        sl4[n] = {k: r.get(k) for k in ("min_total_slack", "max_abs_row_slack",
                                        "n_cells_total", "n_cells_dropped",
                                        "dropped_mass", "wall")}
        sl4[n]["rel"] = r["min_total_slack"] / abs(m_disc)
        log(f"  {n:>5} {r['n_cells_total']:>7} {r['n_cells_dropped']:>8} "
            f"{r['dropped_mass']:>11.3e} {r['min_total_slack']:>14.6e} "
            f"{r['max_abs_row_slack']:>11.3e} {sl4[n]['rel']:>11.3e}")
        sys.stdout.flush()
    out["L4"] = sl4

    # ------------------------------------------------------------------- L5
    log()
    log("=" * 78)
    log("L5  THE UNDILUTED MEASURE: a forward-start call on the SAME leg")
    log("=" * 78)
    n = 128
    u, qu, v, qv, _, m_disc = leg_data(sls, F, n)
    y2, _ = LC.rescale_nu(y0, nu0, m_disc, "mult")
    fs = {}
    log(f"  {'strike':>7} {'unc inf':>12} {'unc sup':>12} {'unc width':>11} "
        f"{'vix inf':>12} {'vix sup':>12} {'vix width':>11} {'tighten':>9}")
    for k in (0.96, 0.98, 1.00, 1.02, 1.04):
        fmat = forward_start_leg(F, 2, k)(2, u, v)
        row = {}
        for maxi in (True, False):
            kk = "sup" if maxi else "inf"
            row[f"unc_{kk}"] = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)["value"]
            r1 = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_l", maximise=maxi)
            row[f"vix_{kk}"] = r1["value"]
        uw = row["unc_sup"] - row["unc_inf"]
        vw = row["vix_sup"] - row["vix_inf"]
        row["tighten"] = 1.0 - vw / uw if uw > 0 else None
        fs[k] = row
        log(f"  {k:>7.2f} {row['unc_inf']:>12.8f} {row['unc_sup']:>12.8f} {uw:>11.8f} "
            f"{row['vix_inf']:>12.8f} {row['vix_sup']:>12.8f} {vw:>11.8f} "
            f"{100*row['tighten']:>8.3f}%")
        sys.stdout.flush()
    out["L5"] = fs

    with open(os.path.join(RES, "vix_leg.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(RES, "vix_leg_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    log()
    log("wrote results/vix_leg.json, results/vix_leg_log.txt")


if __name__ == "__main__":
    main()
