"""
Round 3, step 3: the whole 4-leg cliquet, with the VIX rows on leg 2 only.

C0  the two degenerate checks that bracket the sandwich
C1  the headline band: matched control vs VIX-constrained
C2  leg attribution
C3  FEASIBILITY of the exact market-level constraint (no rescaling at all)
C4  sensitivity: nu atom count, VIX-wing extrapolation, tail cut, rescaling mode
C5  LP duality gap
"""

import json
import os
import sys
import time
from datetime import date

import numpy as np

import p19d_logcontract as LC
import p19d_vixmarg as VM
from p19b_chain import cliquet_leg, two_marginal_mot
from p19b_inspect import RES
from p19c_slices import forwards, load_slices_for
from p19c_repair import convex_order_violations, repair_calendar
from p19d_grids import log_uniform_grids

SEL = [(date(2026, 9, 16), "SPXW"), (date(2026, 10, 16), "SPX"),
       (date(2026, 12, 18), "SPX"), (date(2027, 3, 19), "SPX")]
VIX_W = (date(2026, 9, 16), "VIX")
CAP, FLOOR = 0.05, -0.05
K_CAP, M_ATOMS, VIX_LEG = 2.0, 24, 2

LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


_GC = {}


def grids(sls, n):
    """Log-uniform common grid + round 2's post-hoc calendar repair.

    The repair is NEEDED here and was not in round 1: on a grid uniform in ln x
    the far wings carry many nodes, and there the independently fitted SVI slices
    at 118 d and 209 d cross in discrete convex order, so leg 4's martingale LP is
    infeasible (Strassen needs mu_i <=_cx mu_{i+1}, not nearly).  Round 2's
    `repair_calendar` enforces it by a running pointwise maximum of the put
    curves: mean-preserving, and it moves every marginal OUTWARD in convex order,
    so the band moves in the CONSERVATIVE (wider) direction.
    """
    if n in _GC:
        return _GC[n]
    gq = log_uniform_grids(sls, n)
    g = gq[0][0]
    qs = [x[1] for x in gq]
    before = convex_order_violations(g, qs)
    qs2, rep = repair_calendar(g, qs)
    after = convex_order_violations(g, qs2)
    out = ([(g, q, 0.0) for q in qs2], dict(before=before, after=after, repair=rep))
    _GC[n] = out
    return out


def chain(sls, F, n, y=None, nu=None, maximise=True, scale="mult", sides=("lo", "hi"),
          rescale=True, retry=True):
    gq, _ = grids(sls, n)
    xa, qa = np.array([1.0]), np.array([1.0])
    legf = cliquet_leg(F, CAP, FLOOR)
    total, legs, info = 0.0, [], {}
    for i in range(len(gq)):
        xb, qb = gq[i][0], gq[i][1]
        fmat = legf(i + 1, xa, xb)
        if y is not None and i + 1 == VIX_LEG:
            md = float(qb @ np.log(xb)) - float(qa @ np.log(xa))
            if rescale:
                y2, si = LC.rescale_nu(y, nu, md, scale)
            else:
                y2, si = y, dict(mode="none", mean_before=float(nu @ y))
            r = LC.leg_lp_sandwich(xa, qa, xb, qb, y2, nu, fmat, maximise=maximise,
                                   sides=sides, retry=retry)
            info.update(scale=si, m_disc=md, excl_rows=r.get("n_rows_excluded"),
                        excl_mass=r.get("excluded_mass"))
        else:
            r = two_marginal_mot(xa, qa, xb, qb, fmat, maximise=maximise)
        if not r["ok"]:
            return dict(ok=False, leg=i + 1, status=r.get("status"), **info)
        total += r["value"]
        legs.append(r["value"])
        xa, qa = xb, qb
    return dict(ok=True, value=float(total), legs=legs, **info)


def band_at(sls, F, n, y, nu, **kw):
    s = chain(sls, F, n, y, nu, maximise=True, **kw)
    t = chain(sls, F, n, y, nu, maximise=False, **kw)
    if not (s["ok"] and t["ok"]):
        return dict(ok=False, sup=s, inf=t)
    return dict(ok=True, sup=s["value"], inf=t["value"],
                width=s["value"] - t["value"], legs_sup=s["legs"], legs_inf=t["legs"],
                scale=s.get("scale"), m_disc=s.get("m_disc"),
                excl_rows=s.get("excl_rows"), excl_mass=s.get("excl_mass"))


def main():
    out = {}
    sls = load_slices_for(SEL, verbose=False)
    F = forwards(sls)
    vsl = VM.load_vix_slices([VIX_W], verbose=False)[0]
    th_v, Fv = vsl["svi"]["theta"], vsl["F"]
    y0, nu0, ni = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=K_CAP)

    NS = (32, 48, 64, 96, 128)

    log("=" * 78)
    log("C-1  THE CALENDAR REPAIR THE LOG-UNIFORM GRID MAKES NECESSARY")
    log("=" * 78)
    rep = {}
    for n in NS:
        _, info = grids(sls, n)
        rep[n] = dict(before=info["before"], after=info["after"],
                      max_put_increase=[r["max_put_increase"] for r in info["repair"]],
                      total_variation=[r["total_variation"] for r in info["repair"]])
        log(f"  n={n:>4}  violations before {info['before'][0]:>5} (worst "
            f"{info['before'][1]:+.3e})  after {info['after'][0]:>3} (worst "
            f"{info['after'][1]:+.3e})   max put increase "
            f"{max(r['max_put_increase'] for r in info['repair']):.3e}   max TV "
            f"{max(r['total_variation'] for r in info['repair']):.3e}")
    out["Cm1"] = rep

    # -------------------------------------------------------------------- C1
    log("=" * 78)
    log("C1  THE 4-LEG CLIQUET BAND: matched control vs VIX-constrained")
    log("=" * 78)
    log(f"  {'n':>5} {'ctl inf':>12} {'ctl sup':>12} {'ctl width':>11} "
        f"{'vix inf':>12} {'vix sup':>12} {'vix width':>11} {'tighten':>9} {'wall':>7}")
    band = {}
    for n in NS:
        t0 = time.time()
        c = band_at(sls, F, n, None, None)
        v = band_at(sls, F, n, y0, nu0)
        band[n] = dict(ctl_inf=c["inf"], ctl_sup=c["sup"], ctl_width=c["width"],
                       vix_inf=v["inf"], vix_sup=v["sup"], vix_width=v["width"],
                       tighten=1 - v["width"] / c["width"],
                       ctl_legs_sup=c["legs_sup"], ctl_legs_inf=c["legs_inf"],
                       vix_legs_sup=v["legs_sup"], vix_legs_inf=v["legs_inf"],
                       scale=v["scale"], m_disc=v["m_disc"],
                       excl_rows=v["excl_rows"], excl_mass=v["excl_mass"],
                       wall=time.time() - t0)
        b = band[n]
        log(f"  {n:>5} {b['ctl_inf']:>+12.8f} {b['ctl_sup']:>+12.8f} {b['ctl_width']:>11.8f} "
            f"{b['vix_inf']:>+12.8f} {b['vix_sup']:>+12.8f} {b['vix_width']:>11.8f} "
            f"{100*b['tighten']:>8.3f}% {b['wall']:>6.1f}s")
        sys.stdout.flush()
    out["C1"] = band
    nb = max(band)

    # -------------------------------------------------------------------- C0
    log()
    log("=" * 78)
    log("C0  THE TWO DEGENERATE CHECKS THAT BRACKET THE SANDWICH  (n = 96)")
    log("=" * 78)
    n = 96
    md = band[n]["m_disc"]
    ctl = band[n]
    # (a) a VACUOUS nu: same mean, dispersion so large that both sides are slack
    yv = np.array([50.0 * md, md / 50.0])
    p = (md - yv[1]) / (yv[0] - yv[1])
    nuv = np.array([p, 1 - p])
    a = band_at(sls, F, n, yv, nuv, rescale=False)
    log(f"  (a) nu = 2 atoms at 50x and 1/50x the mean forward variance (vacuous):")
    log(f"      inf {a['inf']:+.10f} vs control {ctl['ctl_inf']:+.10f} "
        f"(diff {a['inf']-ctl['ctl_inf']:+.2e})")
    log(f"      sup {a['sup']:+.10f} vs control {ctl['ctl_sup']:+.10f} "
        f"(diff {a['sup']-ctl['ctl_sup']:+.2e})")
    # (b) a POINT-MASS nu: deterministic forward variance, the maximum information
    b1 = band_at(sls, F, n, np.array([md]), np.array([1.0]), rescale=False)
    log(f"  (b) nu = a single atom (forward variance deterministic -- the MOST any")
    log(f"      VIX quote could ever say):")
    log(f"      band [{b1['inf']:+.8f}, {b1['sup']:+.8f}] width {b1['width']:.8f}  "
        f"vs control width {ctl['ctl_width']:.8f}  -> tighten "
        f"{100*(1-b1['width']/ctl['ctl_width']):.3f}%")
    log(f"      the real VIX nu achieves {100*ctl['tighten']:.3f}% of the "
        f"{100*(1-b1['width']/ctl['ctl_width']):.3f}% ceiling.")
    out["C0"] = dict(vacuous=dict(inf=a["inf"], sup=a["sup"]),
                     pointmass=dict(inf=b1["inf"], sup=b1["sup"], width=b1["width"]),
                     control=dict(inf=ctl["ctl_inf"], sup=ctl["ctl_sup"],
                                  width=ctl["ctl_width"]))

    # -------------------------------------------------------------------- C2
    log()
    log("=" * 78)
    log(f"C2  LEG ATTRIBUTION at n = {nb}")
    log("=" * 78)
    b = band[nb]
    log(f"  {'leg':>4} {'ctl sup':>12} {'ctl inf':>12} {'ctl width':>11} "
        f"{'vix sup':>12} {'vix inf':>12} {'vix width':>11} {'tighten':>9}")
    att = []
    for i in range(4):
        cw = b["ctl_legs_sup"][i] - b["ctl_legs_inf"][i]
        vw = b["vix_legs_sup"][i] - b["vix_legs_inf"][i]
        t = (1 - vw / cw) if cw > 1e-13 else 0.0
        att.append(dict(leg=i + 1, ctl_width=cw, vix_width=vw, tighten=t))
        log(f"  {i+1:>4} {b['ctl_legs_sup'][i]:>+12.8f} {b['ctl_legs_inf'][i]:>+12.8f} "
            f"{cw:>11.8f} {b['vix_legs_sup'][i]:>+12.8f} {b['vix_legs_inf'][i]:>+12.8f} "
            f"{vw:>11.8f} {100*t:>8.3f}%")
    out["C2"] = dict(n=nb, legs=att)

    # -------------------------------------------------------------------- C3
    log()
    log("=" * 78)
    log("C3  FEASIBILITY OF THE EXACT MARKET-LEVEL CONSTRAINT (no rescaling)")
    log("=" * 78)
    log("  Attempt 7 Lemma 2.4(i) forces mean(nu) = mu_E(ln) - mu_W(ln) EXACTLY.")
    feas = {}
    for kc in ((-0.154, 1.233), 1.233, 1.5, 2.0, 3.0, 4.0):
        yy, nn, ii = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=kc)
        mn = float(nn @ yy)
        r = band_at(sls, F, 96, yy, nn, rescale=False, retry=False)
        feas[str(kc)] = dict(k_cap=str(kc), mean_nu=mn, m_disc=md,
                             delta=mn - md, ratio=mn / md, ok=bool(r["ok"]),
                             vol=100 * np.sqrt(-2 * mn / LC.TAU),
                             vix_min=ii["vix_min"], vix_max=ii["vix_max"])
        log(f"  k_cap {str(kc):>15}  VIX supp [{ii['vix_min']:6.2f},{ii['vix_max']:8.2f}]  "
            f"VIX-implied fwd vol {100*np.sqrt(-2*mn/LC.TAU):7.4f}  "
            f"vs SPX {100*np.sqrt(-2*md/LC.TAU):7.4f}  "
            f"delta {mn-md:+.3e}  LP feasible: {r['ok']}")
        sys.stdout.flush()
    out["C3"] = feas

    # -------------------------------------------------------------------- C4
    log()
    log("=" * 78)
    log("C4  SENSITIVITY  (n = 96, rescaled to the SPX log moment throughout)")
    log("=" * 78)
    n, sens = 96, {}
    c96 = band[96]
    log("  (a) number of nu atoms m")
    for m in (4, 8, 12, 24, 40, 64):
        yy, nn, ii = LC.nu_from_vix(th_v, Fv, m, k_cap=K_CAP)
        r = band_at(sls, F, n, yy, nn)
        sens[f"m{m}"] = dict(m=ii["n_atoms"], inf=r["inf"], sup=r["sup"],
                             width=r["width"], tighten=1 - r["width"] / c96["ctl_width"])
        log(f"      m={ii['n_atoms']:>3}  [{r['inf']:+.8f}, {r['sup']:+.8f}]  "
            f"width {r['width']:.8f}  tighten {100*(1-r['width']/c96['ctl_width']):>7.3f}%")
        sys.stdout.flush()
    log("  (b) VIX-smile extrapolation window  (quoted k range is [-0.154, +1.233])")
    for kc in ((-0.154, 1.233), 1.233, 1.5, 2.0, 3.0, 4.0):
        yy, nn, ii = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=kc)
        r = band_at(sls, F, n, yy, nn)
        sens[f"kcap_{kc}"] = dict(k_cap=str(kc), vix_min=ii["vix_min"], vix_max=ii["vix_max"],
                                  inf=r["inf"], sup=r["sup"], width=r["width"],
                                  tighten=1 - r["width"] / c96["ctl_width"])
        log(f"      k_cap {str(kc):>15}  VIX [{ii['vix_min']:6.2f},{ii['vix_max']:8.2f}]  "
            f"width {r['width']:.8f}  tighten "
            f"{100*(1-r['width']/c96['ctl_width']):>7.3f}%")
        sys.stdout.flush()
    log("  (c) nu tail-quantile cut u_tail  (sets nu's own support endpoints)")
    for ut in (2e-4, 1e-3, 5e-3, 2e-2):
        yy, nn, ii = LC.nu_from_vix(th_v, Fv, M_ATOMS, u_tail=ut, k_cap=K_CAP)
        r = band_at(sls, F, n, yy, nn)
        sens[f"utail{ut}"] = dict(u_tail=ut, vix_min=ii["vix_min"], vix_max=ii["vix_max"],
                                  width=r["width"],
                                  tighten=1 - r["width"] / c96["ctl_width"])
        log(f"      u_tail {ut:>7.1e}  VIX [{ii['vix_min']:6.2f},{ii['vix_max']:8.2f}]  "
            f"width {r['width']:.8f}  tighten "
            f"{100*(1-r['width']/c96['ctl_width']):>7.3f}%")
        sys.stdout.flush()
    log("  (d) rescaling mode")
    for sc in ("mult", "add"):
        r = band_at(sls, F, n, y0, nu0, scale=sc)
        sens[f"scale_{sc}"] = dict(inf=r["inf"], sup=r["sup"], width=r["width"],
                                   tighten=1 - r["width"] / c96["ctl_width"])
        log(f"      {sc:>5}  [{r['inf']:+.8f}, {r['sup']:+.8f}]  width {r['width']:.8f}  "
            f"tighten {100*(1-r['width']/c96['ctl_width']):>7.3f}%")
    out["C4"] = sens

    with open(os.path.join(RES, "vix_chain.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(RES, "vix_chain_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    log()
    log("wrote results/vix_chain.json, results/vix_chain_log.txt")


if __name__ == "__main__":
    main()
