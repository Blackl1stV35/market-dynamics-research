"""
Round 3, step 2: the leg-[W,E] computation, where the VIX constraint acts.

L0  setup, the nu atoms, and the log moments the LP will actually see
L1  DEGENERATE CHECK: nu = a single atom at its own mean.  Then (N) says nothing
    beyond the mean, and attempt 7's Lemma 2.4(i) says the mean is free of the
    plan.  The constrained bound must reproduce the unconstrained one EXACTLY.
L2  which SIDE of the sandwich carries information
L3  grid convergence of the leg bound
L4  the per-(i,l) three-index formulation and its slack diagnostic
L5  the undiluted measure: forward-start calls on the same leg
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
from p19d_grids import log_moment_cont, log_uniform_grids, per_maturity_grids

SEL = [(date(2026, 9, 16), "SPXW"), (date(2026, 10, 16), "SPX"),
       (date(2026, 12, 18), "SPX"), (date(2027, 3, 19), "SPX")]
VIX_W = (date(2026, 9, 16), "VIX")
CAP, FLOOR = 0.05, -0.05
K_CAP, M_ATOMS = 2.0, 24

LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def leg_data(sls, F, n):
    gq = log_uniform_grids(sls[:2], n)
    u, qu, _ = gq[0]
    v, qv, _ = gq[1]
    fmat = cliquet_leg(F, CAP, FLOOR)(2, u, v)
    m_disc = float(qv @ np.log(v)) - float(qu @ np.log(u))
    return u, qu, v, qv, fmat, m_disc


def main():
    out = {}
    sls = load_slices_for(SEL, verbose=False)
    F = forwards(sls)
    vsl = VM.load_vix_slices([VIX_W], verbose=False)[0]
    th_v, Fv = vsl["svi"]["theta"], vsl["F"]

    log("=" * 78)
    log("L0  SETUP")
    log("=" * 78)
    y0, nu0, ni = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=K_CAP)
    mnu = float(nu0 @ y0)
    log(f"  nu: {ni['n_atoms']} atoms, k_cap {K_CAP} (k in [{ni['k_lo']:.3f},{ni['k_hi']:.3f}]),"
        f" VIX support [{ni['vix_min']:.2f}, {ni['vix_max']:.2f}]")
    log(f"      E[V] cont {ni['EV_cont']:.8f} disc {ni['EV_disc']:.8f} "
        f"(rel {ni['EV_disc']/ni['EV_cont']-1:+.2e})  mean(nu) {mnu:.8f}")
    mc = log_moment_cont(sls[1]["svi"]["theta"]) - log_moment_cont(sls[0]["svi"]["theta"])
    log(f"      continuum m_SPX {mc:.8f}  ->  market level gap  mean(nu)/m_SPX = {mnu/mc:.6f}")
    log()
    log("  log moment on the LOG-UNIFORM grid (uniform in ln x; the round-1 quantile")
    log("  grid's own bias in this moment was larger than the whole SPX/VIX gap):")
    log(f"  {'n':>5} {'m_disc(logunif)':>17} {'vol':>9} {'m_disc(quantile)':>18} {'vol':>9}")
    lm = {}
    for n in (32, 64, 96, 128, 192, 256):
        _, _, _, _, _, md = leg_data(sls, F, n)
        gq2 = per_maturity_grids(sls[:2], n)
        md2 = float(gq2[1][1] @ np.log(gq2[1][0])) - float(gq2[0][1] @ np.log(gq2[0][0]))
        vol = 100 * np.sqrt(-2 * md / LC.TAU)
        vol2 = 100 * np.sqrt(-2 * md2 / LC.TAU)
        lm[n] = dict(logunif=md, logunif_vol=vol, quantile=md2, quantile_vol=vol2)
        log(f"  {n:>5} {md:>17.8f} {vol:>9.4f} {md2:>18.8f} {vol2:>9.4f}")
    log(f"  continuum: {mc:.8f}   vol {100*np.sqrt(-2*mc/LC.TAU):.4f}")
    out["L0"] = dict(nu_info=ni, mean_nu=mnu, m_spx_cont=mc, logmoments=lm)

    # ------------------------------------------------------------------- L1
    log()
    log("=" * 78)
    log("L1  DEGENERATE CHECK: a one-atom nu must change NOTHING")
    log("=" * 78)
    n = 96
    u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
    deg = {}
    for maxi in (True, False):
        r0 = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)
        y1, nu1 = np.array([m_disc]), np.array([1.0])
        r1 = LC.leg_lp_sandwich(u, qu, v, qv, y1, nu1, fmat, maximise=maxi)
        r2 = LC.leg_lp_vix(u, qu, v, qv, y1, nu1, fmat, mode="per_l", maximise=maxi)
        log(f"  {'sup' if maxi else 'inf'}: unconstrained {r0['value']:.12f}   "
            f"sandwich {r1['value']:.12f} (diff {r1['value']-r0['value']:+.2e})   "
            f"3-index per_l {r2['value']:.12f} (diff {r2['value']-r0['value']:+.2e})")
        deg["sup" if maxi else "inf"] = dict(unc=r0["value"], sandwich=r1["value"],
                                             per_l=r2["value"])
    out["L1"] = deg

    # ------------------------------------------------------------------- L2
    log()
    log("=" * 78)
    log("L2  WHICH SIDE OF THE SANDWICH CARRIES INFORMATION?")
    log("=" * 78)
    log("     law( E[R|X_W] )  <=_cx  nu  <=_cx  law(R),   R := ln(X_E/X_W)")
    log("     'lo' = the RIGHT inequality (Strassen);  'hi' = the LEFT one (Jensen)")
    sides = {}
    for n in (48, 64, 96, 128):
        u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
        y2, si = LC.rescale_nu(y0, nu0, m_disc, "mult")
        row = {"scale": si["factor"]}
        for maxi in (True, False):
            kk = "sup" if maxi else "inf"
            row[f"unc_{kk}"] = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)["value"]
            for sd, nm in ((("lo",), "lo"), (("hi",), "hi"), (("lo", "hi"), "both")):
                r = LC.leg_lp_sandwich(u, qu, v, qv, y2, nu0, fmat, maximise=maxi, sides=sd)
                row[f"{nm}_{kk}"] = r["value"] if r["ok"] else None
                row["excl_rows"] = r.get("n_rows_excluded")
                row["excl_mass"] = r.get("excluded_mass")
        sides[n] = row
        log(f"  n={n:>4} scale {si['factor']:.4f}  excluded rows {row['excl_rows']} "
            f"(mass {row['excl_mass']:.2e})")
        for kk in ("inf", "sup"):
            log(f"        {kk}: unc {row[f'unc_{kk}']:+.8f}  lo-only {row[f'lo_{kk}']:+.8f}  "
                f"hi-only {row[f'hi_{kk}']:+.8f}  both {row[f'both_{kk}']:+.8f}")
        sys.stdout.flush()
    out["L2"] = sides

    # ------------------------------------------------------------------- L3
    log()
    log("=" * 78)
    log("L3  GRID CONVERGENCE OF THE LEG BOUND")
    log("=" * 78)
    log(f"  {'n':>5} {'unc inf':>12} {'unc sup':>12} {'unc width':>11} {'vix inf':>12} "
        f"{'vix sup':>12} {'vix width':>11} {'tighten':>9} {'wall':>7}")
    conv = {}
    for n in (32, 48, 64, 96, 128):   # 160 and 192 were run in a first pass; see the note's 6.2
        t0 = time.time()
        u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
        y2, si = LC.rescale_nu(y0, nu0, m_disc, "mult")
        row = dict(scale=si["factor"], m_disc=m_disc)
        for maxi in (True, False):
            kk = "sup" if maxi else "inf"
            row[f"unc_{kk}"] = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)["value"]
            r = LC.leg_lp_sandwich(u, qu, v, qv, y2, nu0, fmat, maximise=maxi)
            row[f"vix_{kk}"] = r["value"] if r["ok"] else None
        uw = row["unc_sup"] - row["unc_inf"]
        vw = row["vix_sup"] - row["vix_inf"]
        row.update(unc_width=uw, vix_width=vw, tighten=1 - vw / uw, wall=time.time() - t0)
        conv[n] = row
        log(f"  {n:>5} {row['unc_inf']:>+12.8f} {row['unc_sup']:>+12.8f} {uw:>11.8f} "
            f"{row['vix_inf']:>+12.8f} {row['vix_sup']:>+12.8f} {vw:>11.8f} "
            f"{100*row['tighten']:>8.3f}% {row['wall']:>6.1f}s")
        sys.stdout.flush()
    out["L3"] = conv

    # ------------------------------------------------------------------- L4
    log()
    log("=" * 78)
    log("L4  THE THREE-INDEX (X_W, Y_W, X_E) FORMULATION, AND ITS SLACK DIAGNOSTIC")
    log("=" * 78)
    log("  per_l  = (L) conditioned on Y_W only;  per_il = on (X_W, Y_W).")
    log(f"  {'n':>5} {'per_l sup':>13} {'per_l inf':>13} {'vs unc':>10} "
        f"{'per_il min L1 slack':>21} {'dropped cells':>14}")
    thr = {}
    for n in (32, 48, 64):
        u, qu, v, qv, fmat, m_disc = leg_data(sls, F, n)
        y2, _ = LC.rescale_nu(y0, nu0, m_disc, "mult")
        a = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_l", maximise=True)
        b = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_l", maximise=False)
        c = LC.leg_lp_vix(u, qu, v, qv, y2, nu0, fmat, mode="per_il", maximise=True,
                          minimise_slack=True)
        u0 = two_marginal_mot(u, qu, v, qv, fmat, maximise=True)["value"]
        i0 = two_marginal_mot(u, qu, v, qv, fmat, maximise=False)["value"]
        thr[n] = dict(per_l_sup=a.get("value"), per_l_inf=b.get("value"),
                      unc_sup=u0, unc_inf=i0,
                      slack=c.get("min_total_slack"),
                      dropped=c.get("n_cells_dropped"), cells=c.get("n_cells_total"))
        log(f"  {n:>5} {a['value']:>13.8f} {b['value']:>13.8f} "
            f"{max(abs(a['value']-u0), abs(b['value']-i0)):>10.1e} "
            f"{c['min_total_slack']:>21.6e} {c['n_cells_dropped']:>6}/{c['n_cells_total']:<7}")
        sys.stdout.flush()
    out["L4"] = thr

    # ------------------------------------------------------------------- L5
    log()
    log("=" * 78)
    log("L5  THE UNDILUTED MEASURE: forward-start calls on the SAME leg (n = 96)")
    log("=" * 78)
    n = 96
    u, qu, v, qv, _, m_disc = leg_data(sls, F, n)
    y2, _ = LC.rescale_nu(y0, nu0, m_disc, "mult")
    log(f"  {'strike':>7} {'unc inf':>12} {'unc sup':>12} {'unc width':>11} "
        f"{'vix inf':>12} {'vix sup':>12} {'vix width':>11} {'tighten':>9}")
    fs = {}
    for k in (0.96, 0.98, 1.00, 1.02, 1.04):
        fmat = forward_start_leg(F, 2, k)(2, u, v)
        row = {}
        for maxi in (True, False):
            kk = "sup" if maxi else "inf"
            row[f"unc_{kk}"] = two_marginal_mot(u, qu, v, qv, fmat, maximise=maxi)["value"]
            r = LC.leg_lp_sandwich(u, qu, v, qv, y2, nu0, fmat, maximise=maxi)
            row[f"vix_{kk}"] = r["value"] if r["ok"] else None
        uw = row["unc_sup"] - row["unc_inf"]
        vw = row["vix_sup"] - row["vix_inf"]
        row["tighten"] = 1 - vw / uw if uw > 1e-14 else None
        fs[k] = row
        log(f"  {k:>7.2f} {row['unc_inf']:>+12.8f} {row['unc_sup']:>+12.8f} {uw:>11.8f} "
            f"{row['vix_inf']:>+12.8f} {row['vix_sup']:>+12.8f} {vw:>11.8f} "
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
