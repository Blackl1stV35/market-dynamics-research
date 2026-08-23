"""
Problem 19 applied bridge, round 3, step 1: the DIAGNOSTIC that decides whether the
joint SPX/VIX problem is even feasible, before any LP is built.

The CBOE VIX identity at a VIX expiry W, in the forward-normalised coordinates
X_t := S_t / F(t) that rounds 1-2 use throughout:

    E^Q[ ln X_E - ln X_W | F_W ]  =  -(1/2) (VIX_W/100)^2 tau  =:  Y_W ,
    E = W + 30 calendar days,  tau = 30/365.                                  (C)

Take unconditional expectations of (C) (tower).  The left side becomes
mu_E(ln x) - mu_W(ln x): a functional of the two QUOTED SPX marginals alone.  So
the MEAN of the VIX constraint is not a constraint on the transport plan at all --
it is a consistency condition between two markets.  Attempt 7's Lemma 2.4(i) is
exactly this statement ("a growth gauge is priced identically by every feasible
model"), with the gauge Phi = +/- (ln x_E - ln x_W), which lies in attempt 7's
ENLARGED static class Lambda^T_mu (Definition 2.2) precisely because Remark 2.3
enlarged it to admit log contracts.

This script measures the two sides:

  V1  the VIX slice at W: parity -> SVI -> Breeden-Litzenberger -> E[VIX_W^2]
  V2  the SPX slices at W and E: E[ln X_W], E[ln X_E], hence the SPX-implied
      30-day FORWARD log-contract variance
  V3  the discrepancy, in variance and in vol points, continuous and discretised
  V4  the same for the other two VIX expiries whose 30-day windows land on round
      1's own marginal dates (2026-11-18 -> 2026-12-18, 2027-02-17 -> 2027-03-19),
      where the SPX end date is quoted but the VIX date itself is NOT an SPX
      expiry in this snapshot -- reported for context only.
"""

import json
import os
from datetime import date

import numpy as np

import p19d_vixmarg as VM
from p19b_inspect import RES
from p19b_marginals import KGRID
from p19b_svi import svi_density_k
from p19c_slices import load_slices_for, marginals_for

TAU = VM.TAU
LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


# The one exactly-alignable window in this snapshot.
W_DATE, W_ROOT = date(2026, 9, 16), "SPXW"     # = the September VIX expiry
E_DATE, E_ROOT = date(2026, 10, 16), "SPX"     # = W + 30 days = round 1's T2
T3, T4 = (date(2026, 12, 18), "SPX"), (date(2027, 3, 19), "SPX")


def log_moment(theta):
    """E[ln X] under the SVI marginal, on the fine KGRID (X = S_T/F, so ln X = k)."""
    pk = svi_density_k(KGRID, theta)
    mass = np.trapezoid(pk, KGRID)
    return float(np.trapezoid(KGRID * pk, KGRID) / mass), float(mass)


def vol_pts(var, t):
    return 100.0 * np.sqrt(max(var, 0.0) / t)


def main():
    out = {}

    # ---------------------------------------------------------------- V1  VIX
    log("=" * 78)
    log("V1  THE VIX SLICE AT W = 2026-09-16 (the September VIX monthly expiry)")
    log("=" * 78)
    vsl = VM.load_vix_slices([(W_DATE, "VIX")])[0]
    th_v, Fv = vsl["svi"]["theta"], vsl["F"]
    mom = VM.vix_moments(th_v, Fv)
    log(f"  dte {vsl['dte']}  T {vsl['T']:.6f}  VIX future F = {Fv:.4f}  D = {vsl['D']:.6f}")
    log(f"  parity resid rms {vsl['parity']['resid_rms']:.5f}  npairs {vsl['parity']['n_pairs']}")
    s = vsl["svi"]
    log(f"  SVI: quotes {s['n_quotes']}/{s['n_quotes_raw']}  price rmse {s['price_rmse']:.4f} "
        f"({s['price_rmse_in_halfspreads']:.2f} half-spreads)  inside {100*s['frac_model_inside_spread']:.1f}%")
    log(f"       durrleman min {s['durrleman_min']:.3e} at k={s['durrleman_min_k']:.3f}  "
        f"butterfly-free {s['butterfly_free']}  k range [{s['k_lo']:.3f},{s['k_hi']:.3f}]")
    log(f"  density mass {mom['mass']:.8f}  min density {mom['min_density']:.3e}")
    log(f"  E[VIX_W]   = {mom['E_vix']:.4f}   (must equal the future F = {Fv:.4f}: "
        f"diff {mom['E_vix']-Fv:+.2e})")
    log(f"  E[VIX_W^2] = {mom['E_vix2']:.4f}   sd(VIX_W) = {mom['sd_vix']:.4f}")
    log(f"  sqrt(E[VIX^2]) = {np.sqrt(mom['E_vix2']):.4f}  (>= F by Jensen: "
        f"convexity premium {np.sqrt(mom['E_vix2'])-Fv:+.4f} vol pts)")
    E_V = mom["E_vix2"] / 1e4 * TAU            # E[(VIX/100)^2 * tau] = 30d fwd log-variance
    m_nu = -0.5 * E_V
    log(f"  => E[V_W] = E[(VIX/100)^2]*tau = {E_V:.8f}   m_nu = -E[V_W]/2 = {m_nu:.8f}")
    out["V1"] = dict(F_vix=Fv, D=vsl["D"], T=vsl["T"], dte=vsl["dte"], svi=s,
                     moments=mom, E_V=E_V, m_nu=m_nu)

    # ---------------------------------------------------------------- V2  SPX
    log()
    log("=" * 78)
    log("V2  THE SPX SLICES AT W AND E, AND THEIR LOG-CONTRACT MOMENTS")
    log("=" * 78)
    sls = load_slices_for([(W_DATE, W_ROOT), (E_DATE, E_ROOT), T3, T4])
    lm = []
    for sl in sls:
        m, mass = log_moment(sl["svi"]["theta"])
        lm.append(m)
        log(f"  {sl['expiry']} {sl['root']}  dte {sl['dte']:3d}  T {sl['T']:.6f}  F {sl['F']:.2f}  "
            f"E[ln X] = {m:+.8f}  w_log = -2E[ln X] = {-2*m:.8f}  "
            f"(log-contract vol {vol_pts(-2*m, sl['T']):.3f}%)  mass {mass:.6f}")
    m_spx = lm[1] - lm[0]
    fwd_logvar = -2.0 * m_spx
    log()
    log(f"  SPX-implied 30d forward log-contract variance over [W,E]:")
    log(f"     m_SPX = E[ln X_E] - E[ln X_W] = {m_spx:+.8f}")
    log(f"     -2*m_SPX = {fwd_logvar:.8f}   ->  annualised {vol_pts(fwd_logvar, TAU):.4f} vol pts")
    log(f"  VIX-implied same object:  E[V_W] = {E_V:.8f}  ->  "
        f"annualised {vol_pts(E_V, TAU):.4f} vol pts  (= sqrt(E[VIX^2]) = {np.sqrt(mom['E_vix2']):.4f})")
    out["V2"] = dict(expiries=[s["expiry"] for s in sls], roots=[s["root"] for s in sls],
                     T=[s["T"] for s in sls], F=[s["F"] for s in sls],
                     E_logX=lm, m_spx=m_spx, fwd_logvar=fwd_logvar)

    # ------------------------------------------------------- V3  the discrepancy
    log()
    log("=" * 78)
    log("V3  THE DISCREPANCY  (feasibility of the exact joint problem hangs on this)")
    log("=" * 78)
    delta = m_nu - m_spx
    log(f"  delta = m_nu - m_SPX = {delta:+.8e}")
    log(f"  in variance terms: E[V_W] - (-2 m_SPX) = {E_V - fwd_logvar:+.8e}")
    log(f"  ratio  E[V_W] / (-2 m_SPX) = {E_V/fwd_logvar:.6f}")
    log(f"  in ANNUALISED VOL POINTS: VIX side {vol_pts(E_V,TAU):.4f}  vs  "
        f"SPX side {vol_pts(fwd_logvar,TAU):.4f}   ->  gap {vol_pts(E_V,TAU)-vol_pts(fwd_logvar,TAU):+.4f} vol pts")
    out["V3"] = dict(delta=delta, E_V=E_V, fwd_logvar=fwd_logvar,
                     ratio=E_V / fwd_logvar,
                     vol_vix=vol_pts(E_V, TAU), vol_spx=vol_pts(fwd_logvar, TAU))

    # discretisation: does the LP grid preserve the log moments?
    log()
    log("  Discretised (the numbers the LP will actually see):")
    log(f"  {'n':>5} {'E[ln X_W]':>14} {'E[ln X_E]':>14} {'m_SPX(disc)':>14} "
        f"{'-2m (vol pts)':>14} {'vs cont':>12}")
    disc = {}
    for n in (32, 64, 128, 192, 256):
        grid, qs = marginals_for(sls, n, method="A")
        lw = float(qs[0] @ np.log(grid))
        le = float(qs[1] @ np.log(grid))
        md = le - lw
        disc[n] = dict(E_logW=lw, E_logE=le, m_spx=md, vol=vol_pts(-2 * md, TAU))
        log(f"  {n:>5} {lw:>14.8f} {le:>14.8f} {md:>+14.8f} {vol_pts(-2*md,TAU):>14.4f} "
            f"{vol_pts(-2*md,TAU)-vol_pts(fwd_logvar,TAU):>+12.4f}")
    out["V3_disc"] = disc

    # ------------------------------------------- V4  the other two aligned windows
    log()
    log("=" * 78)
    log("V4  THE OTHER TWO 30-DAY WINDOWS THAT LAND ON ROUND 1'S MARGINAL DATES")
    log("=" * 78)
    log("  (context only: the VIX expiry itself is not a quoted SPX expiry in this")
    log("   snapshot, so no exactly-aligned SPX marginal at W exists for these.)")
    ctx = {}
    for wd, ed in ((date(2026, 11, 18), date(2026, 12, 18)),
                   (date(2027, 2, 17), date(2027, 3, 19))):
        v = VM.load_vix_slices([(wd, "VIX")])[0]
        mm = VM.vix_moments(v["svi"]["theta"], v["F"])
        ev = mm["E_vix2"] / 1e4 * TAU
        log(f"  VIX {wd} -> SPX {ed}:  F_vix {v['F']:.4f}  sqrt(E[VIX^2]) "
            f"{np.sqrt(mm['E_vix2']):.4f}  E[V] {ev:.8f}")
        ctx[str(wd)] = dict(F_vix=v["F"], E_vix2=mm["E_vix2"], E_V=ev,
                            svi=v["svi"])
    out["V4"] = ctx

    with open(os.path.join(RES, "vix_diag.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(RES, "vix_diag_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    log()
    log("wrote results/vix_diag.json, results/vix_diag_log.txt")


if __name__ == "__main__":
    main()
