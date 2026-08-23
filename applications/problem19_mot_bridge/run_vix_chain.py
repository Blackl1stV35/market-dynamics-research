"""
Round 3, step 3: the whole 4-leg cliquet, with the VIX rows on leg 2 only.

C0  the chain decomposition with a leg-local constraint (note Lemma 4.1)
C1  the headline band: matched control vs VIX-constrained, and round 1 alongside
C2  leg attribution
C3  FEASIBILITY of the exact market-level constraint (no rescaling at all)
C4  sensitivity: nu atom count, VIX-wing extrapolation cap, rescaling mode
C5  duality gap on the constrained leg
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
from p19d_grids import per_maturity_grids

SEL = [(date(2026, 9, 16), "SPXW"), (date(2026, 10, 16), "SPX"),
       (date(2026, 12, 18), "SPX"), (date(2027, 3, 19), "SPX")]
VIX_W = (date(2026, 9, 16), "VIX")
CAP, FLOOR = 0.05, -0.05
K_CAP, M_ATOMS = 2.0, 24
VIX_LEG = 2

LOG = []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def chain(sls, F, n, y=None, nu=None, mode="per_l", maximise=True, scale="mult"):
    """
    Chain-decomposed bound with the VIX rows imposed on leg VIX_LEG only.
    y/nu = None reproduces the unconstrained control on identical grids.
    """
    gq = per_maturity_grids(sls, n)
    xa, qa = np.array([1.0]), np.array([1.0])
    legf = cliquet_leg(F, CAP, FLOOR)
    total, legs, info = 0.0, [], {}
    for i in range(len(gq)):
        xb, qb = gq[i][0], gq[i][1]
        fmat = legf(i + 1, xa, xb)
        if y is not None and i + 1 == VIX_LEG:
            m_disc = float(qb @ np.log(xb)) - float(qa @ np.log(xa))
            y2, sinfo = LC.rescale_nu(y, nu, m_disc, scale)
            r = LC.leg_lp_vix(xa, qa, xb, qb, y2, nu, fmat, mode=mode, maximise=maximise)
            info["scale"] = sinfo
            info["m_disc"] = m_disc
            if r["ok"]:
                info["dual_gap"] = r["dual_gap"]
                info["nu_duals"] = r["nu_duals"]
        else:
            r = two_marginal_mot(xa, qa, xb, qb, fmat, maximise=maximise)
        if not r["ok"]:
            return dict(ok=False, leg=i + 1, status=r.get("status"), **info)
        total += r["value"]
        legs.append(r["value"])
        xa, qa = xb, qb
    return dict(ok=True, value=float(total), legs=legs, **info)


def main():
    out = {}
    sls = load_slices_for(SEL, verbose=False)
    F = forwards(sls)
    vsl = VM.load_vix_slices([VIX_W], verbose=False)[0]
    th_v, Fv = vsl["svi"]["theta"], vsl["F"]
    y0, nu0, ninfo = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=K_CAP)

    # -------------------------------------------------------------------- C1
    log("=" * 78)
    log("C1  THE 4-LEG CLIQUET BAND: matched control vs VIX-constrained")
    log("=" * 78)
    log(f"  {'n':>5} {'ctl inf':>12} {'ctl sup':>12} {'ctl width':>11} "
        f"{'vix inf':>12} {'vix sup':>12} {'vix width':>11} {'tighten':>9} {'s':>7}")
    band = {}
    for n in (32, 48, 64, 96, 128, 192):
        t0 = time.time()
        row = {}
        for maxi in (True, False):
            k = "sup" if maxi else "inf"
            row[f"ctl_{k}"] = chain(sls, F, n, maximise=maxi)
            row[f"vix_{k}"] = chain(sls, F, n, y0, nu0, maximise=maxi)
        cw = row["ctl_sup"]["value"] - row["ctl_inf"]["value"]
        vw = row["vix_sup"]["value"] - row["vix_inf"]["value"]
        band[n] = dict(ctl_inf=row["ctl_inf"]["value"], ctl_sup=row["ctl_sup"]["value"],
                       vix_inf=row["vix_inf"]["value"], vix_sup=row["vix_sup"]["value"],
                       ctl_width=cw, vix_width=vw, tighten=1.0 - vw / cw,
                       ctl_legs=row["ctl_sup"]["legs"], vix_legs=row["vix_sup"]["legs"],
                       ctl_legs_inf=row["ctl_inf"]["legs"],
                       vix_legs_inf=row["vix_inf"]["legs"],
                       scale=row["vix_sup"].get("scale"),
                       dual_gap=row["vix_sup"].get("dual_gap"),
                       wall=time.time() - t0)
        log(f"  {n:>5} {band[n]['ctl_inf']:>12.8f} {band[n]['ctl_sup']:>12.8f} {cw:>11.8f} "
            f"{band[n]['vix_inf']:>12.8f} {band[n]['vix_sup']:>12.8f} {vw:>11.8f} "
            f"{100*band[n]['tighten']:>8.3f}% {band[n]['wall']:>6.1f}")
        sys.stdout.flush()
    out["C1"] = band

    # -------------------------------------------------------------------- C2
    log()
    log("=" * 78)
    log("C2  LEG ATTRIBUTION at the finest grid solved")
    log("=" * 78)
    nb = max(band)
    b = band[nb]
    log(f"  {'leg':>4} {'ctl sup':>12} {'ctl inf':>12} {'ctl width':>11} "
        f"{'vix sup':>12} {'vix inf':>12} {'vix width':>11} {'tighten':>9}")
    for i in range(4):
        cw = b["ctl_legs"][i] - b["ctl_legs_inf"][i]
        vw = b["vix_legs"][i] - b["vix_legs_inf"][i]
        t = (1 - vw / cw) if cw > 1e-14 else 0.0
        log(f"  {i+1:>4} {b['ctl_legs'][i]:>12.8f} {b['ctl_legs_inf'][i]:>12.8f} {cw:>11.8f} "
            f"{b['vix_legs'][i]:>12.8f} {b['vix_legs_inf'][i]:>12.8f} {vw:>11.8f} "
            f"{100*t:>8.3f}%")
    out["C2"] = dict(n=nb)

    # -------------------------------------------------------------------- C3
    log()
    log("=" * 78)
    log("C3  FEASIBILITY OF THE EXACT MARKET-LEVEL CONSTRAINT (no rescaling)")
    log("=" * 78)
    log("  Attempt 7's Lemma 2.4(i) forces  mean(nu) = mu_E(ln) - mu_W(ln)  EXACTLY.")
    log("  This block imposes the market's own nu with NO level adjustment.")
    feas = {}
    for n in (48, 64, 96, 128):
        gq = per_maturity_grids(sls[:2], n)
        u, qu = gq[0][0], gq[0][1]
        v, qv = gq[1][0], gq[1][1]
        fmat = cliquet_leg(F, CAP, FLOOR)(2, u, v)
        m_disc = float(qv @ np.log(v)) - float(qu @ np.log(u))
        r = LC.leg_lp_vix(u, qu, v, qv, y0, nu0, fmat, mode="per_l", maximise=True)
        feas[n] = dict(m_disc=m_disc, mean_nu=float(nu0 @ y0),
                       delta=float(nu0 @ y0) - m_disc, ok=bool(r["ok"]),
                       status=r.get("status"))
        log(f"  n={n:>4}  m_disc {m_disc:+.8f}  mean(nu) {float(nu0@y0):+.8f}  "
            f"delta {float(nu0@y0)-m_disc:+.3e}  LP feasible: {r['ok']}")
    out["C3"] = feas

    # -------------------------------------------------------------------- C4
    log()
    log("=" * 78)
    log("C4  SENSITIVITY  (n = 96 throughout)")
    log("=" * 78)
    n = 96
    sens = {}
    log("  (a) number of nu atoms m")
    for m in (4, 8, 12, 24, 40, 64):
        yy, nn, ii = LC.nu_from_vix(th_v, Fv, m, k_cap=K_CAP)
        s = chain(sls, F, n, yy, nn, maximise=True)
        t = chain(sls, F, n, yy, nn, maximise=False)
        c = band[n]
        w = s["value"] - t["value"]
        sens[f"m{m}"] = dict(m=ii["n_atoms"], sup=s["value"], inf=t["value"], width=w,
                             tighten=1 - w / c["ctl_width"])
        log(f"      m={ii['n_atoms']:>3}  inf {t['value']:>12.8f}  sup {s['value']:>12.8f}  "
            f"width {w:>11.8f}  tighten {100*(1-w/c['ctl_width']):>7.3f}%")
        sys.stdout.flush()
    log("  (b) VIX-wing extrapolation cap k_cap  (last quoted k = 1.233 -> VIX 60)")
    for kc in (1.233, 1.5, 2.0, 3.0, None):
        yy, nn, ii = LC.nu_from_vix(th_v, Fv, M_ATOMS, k_cap=kc)
        s = chain(sls, F, n, yy, nn, maximise=True)
        t = chain(sls, F, n, yy, nn, maximise=False)
        c = band[n]
        w = s["value"] - t["value"]
        sens[f"kcap{kc}"] = dict(k_cap=kc, vix_max=ii["vix_max"],
                                 EV=ii["EV_cont"],
                                 vol=100 * np.sqrt(ii["EV_cont"] / LC.TAU),
                                 sup=s["value"], inf=t["value"], width=w,
                                 tighten=1 - w / c["ctl_width"])
        log(f"      k_cap {str(kc):>5}  VIXmax {ii['vix_max']:>7.1f}  "
            f"sqrt(E[VIX^2]) {100*np.sqrt(ii['EV_cont']/LC.TAU):>7.4f}  "
            f"width {w:>11.8f}  tighten {100*(1-w/c['ctl_width']):>7.3f}%")
        sys.stdout.flush()
    log("  (c) rescaling mode")
    for sc in ("mult", "add"):
        s = chain(sls, F, n, y0, nu0, maximise=True, scale=sc)
        t = chain(sls, F, n, y0, nu0, maximise=False, scale=sc)
        c = band[n]
        w = s["value"] - t["value"]
        sens[f"scale_{sc}"] = dict(sup=s["value"], inf=t["value"], width=w,
                                   tighten=1 - w / c["ctl_width"])
        log(f"      {sc:>5}  inf {t['value']:>12.8f}  sup {s['value']:>12.8f}  "
            f"width {w:>11.8f}  tighten {100*(1-w/c['ctl_width']):>7.3f}%")
    out["C4"] = sens

    # -------------------------------------------------------------------- C5
    log()
    log("=" * 78)
    log("C5  LP DUALITY GAP ON THE CONSTRAINED LEG, AND THE VIX ROW PRICES")
    log("=" * 78)
    for n in sorted(band):
        log(f"  n={n:>4}  |primal - dual| = {abs(band[n]['dual_gap']):.3e}")
    r = chain(sls, F, 96, y0, nu0, maximise=True)
    d = np.array(r["nu_duals"])
    log(f"  nu-row multipliers at n=96: min {d.min():+.6e}  max {d.max():+.6e}  "
        f"|.| sum {np.abs(d).sum():.6e}")
    log("  (these are the prices the superhedge pays for each VIX-marginal row;")
    log("   they are the marginal value of the VIX information, atom by atom.)")
    out["C5"] = dict(nu_duals=r["nu_duals"])

    with open(os.path.join(RES, "vix_chain.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(RES, "vix_chain_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    log()
    log("wrote results/vix_chain.json, results/vix_chain_log.txt")


if __name__ == "__main__":
    main()
