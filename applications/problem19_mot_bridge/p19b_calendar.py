"""
Problem 19 applied bridge, step 3 (raw-data version): is the CONVEX-ORDER /
peacock hypothesis that the whole theory assumes actually satisfied by the RAW
quoted SPX chain, before any SVI smoothing touches it?

In forward-normalised units x = S_T/F(T), no-calendar-arbitrage for the
martingale X is exactly
      c_i(kappa) := C_i(kappa F_i) / (D_i F_i)   nondecreasing in i, for all kappa,
which is the same statement as mu_1 <=_cx mu_2 <=_cx ... (Kellerer / Strassen).

Two tests per consecutive pair:
  C1  MID test: c_i^mid(kappa) <= c_j^mid(kappa) at every quoted kappa of the
      shorter maturity that lies inside the longer maturity's quoted range, with
      c_j obtained by LINEAR interpolation of the longer slice's quotes.  Linear
      interpolation of a convex function OVERSTATES it, so a detected violation
      is conservative -- it is a violation of the true interpolated curve too.
  C2  EXECUTABLE test: is bid_i(kappa) > ask_j(kappa)?  That is the only version
      that is a genuine arbitrage a trader could lift; C1 violations inside the
      spread are microstructure noise, not free money.

Put quotes are converted to the corresponding call by exact put-call parity
using this slice's OWN fitted (D, F), so both wings are usable.
"""

import json
import os
from datetime import date

import numpy as np

from p19b_inspect import RES, load_chain, parse_options
from p19b_marginals import SELECTION, load_slices


def normalised_call_curves(sl):
    """kappa -> (c_bid, c_mid, c_ask) in units of D*F, from OTM quotes + parity."""
    F, D = sl["F"], sl["D"]
    kap, cb, cm, ca = [], [], [], []
    for r in sl["quotes"]:
        k = r["K"] / F
        if r["cp"] == "C":
            b, m, a = r["bid"], r["mid"], r["ask"]
        else:                                     # C = P + D(F - K)
            shift = D * (F - r["K"])
            b, m, a = r["bid"] + shift, r["mid"] + shift, r["ask"] + shift
        kap.append(k)
        cb.append(b / (D * F)); cm.append(m / (D * F)); ca.append(a / (D * F))
    o = np.argsort(kap)
    return (np.array(kap)[o], np.array(cb)[o], np.array(cm)[o], np.array(ca)[o])


def main():
    slices = load_slices()
    curves = [normalised_call_curves(s) for s in slices]
    out = {"pairs": []}
    lines = []

    def log(m=""):
        print(m)
        lines.append(str(m))

    log("=" * 100)
    log("C1/C2  RAW-QUOTE CALENDAR / CONVEX-ORDER CHECK (no SVI anywhere)")
    log("=" * 100)
    for i in range(len(slices) - 1):
        j = i + 1
        ki, bi, mi, ai = curves[i]
        kj, bj, mj, aj = curves[j]
        lo, hi = max(ki.min(), kj.min()), min(ki.max(), kj.max())
        sel = (ki >= lo) & (ki <= hi)
        kk = ki[sel]
        cj_mid = np.interp(kk, kj, mj)
        cj_ask = np.interp(kk, kj, aj)
        d_mid = cj_mid - mi[sel]
        d_exe = cj_ask - bi[sel]
        nviol_mid = int(np.sum(d_mid < 0))
        nviol_exe = int(np.sum(d_exe < 0))
        worst = int(np.argmin(d_mid))
        r = dict(pair=f"{slices[i]['expiry']} -> {slices[j]['expiry']}",
                 kappa_lo=float(lo), kappa_hi=float(hi), n_tested=int(sel.sum()),
                 mid_violations=nviol_mid,
                 mid_worst=float(d_mid.min()), mid_worst_kappa=float(kk[worst]),
                 mid_worst_in_index_points=float(d_mid.min() * slices[i]["D"] * slices[i]["F"]),
                 executable_violations=nviol_exe,
                 executable_worst=float(d_exe.min()),
                 executable_worst_kappa=float(kk[int(np.argmin(d_exe))]))
        out["pairs"].append(r)
        log(f"  {r['pair']}")
        log(f"    common quoted kappa range [{lo:.4f}, {hi:.4f}], {int(sel.sum())} test strikes")
        log(f"    C1 MID       : {nviol_mid} violations; worst c_j - c_i = "
            f"{d_mid.min():+.3e} at kappa = {kk[worst]:.4f}  "
            f"(= {d_mid.min()*slices[i]['D']*slices[i]['F']:+.4f} index points)")
        log(f"    C2 EXECUTABLE: {nviol_exe} violations (bid_i > ask_j); worst "
            f"ask_j - bid_i = {d_exe.min():+.3e} at kappa = {kk[int(np.argmin(d_exe))]:.4f}")
        log(f"    -> {'CLEAN' if nviol_exe == 0 else 'EXECUTABLE CALENDAR ARBITRAGE PRESENT'}")
    # ---- C3: where (if anywhere) the SVI-SMOOTHED marginals break convex order,
    #      and how that region compares with the range the fit actually saw.
    from p19b_marginals import KGRID
    from p19b_svi import FIT_MAX_RELSPREAD, FIT_MIN_MID, svi_density_k
    log()
    log("=" * 100)
    log("C3  SAME CHECK ON THE SVI-SMOOTHED MARGINALS -- localising the smoother's own damage")
    log("=" * 100)
    xx = np.exp(KGRID)
    kaps = np.exp(np.linspace(np.log(0.04), np.log(3.0), 4000))
    puts = []
    for s in slices:
        pk = svi_density_k(KGRID, s["svi"]["theta"])
        puts.append(np.array([float(np.trapezoid(np.maximum(k - xx, 0.0) * pk, KGRID))
                              for k in kaps]))

    def fitted_kappa_range(s):
        q = [r for r in s["quotes"]
             if r["mid"] >= FIT_MIN_MID and (r["ask"] - r["bid"]) / r["mid"] <= FIT_MAX_RELSPREAD]
        return min(r["K"] for r in q) / s["F"], max(r["K"] for r in q) / s["F"]

    out["svi_pairs"] = []
    for i in range(len(slices) - 1):
        d = puts[i + 1] - puts[i]
        v = d < -1e-14
        fa, fb = fitted_kappa_range(slices[i]), fitted_kappa_range(slices[i + 1])
        r = dict(pair=f"{slices[i]['expiry']} -> {slices[i+1]['expiry']}",
                 n_tested=len(kaps), violations=int(v.sum()),
                 worst=float(d.min()), worst_kappa=float(kaps[int(np.argmin(d))]),
                 violation_kappa_lo=float(kaps[v].min()) if v.any() else None,
                 violation_kappa_hi=float(kaps[v].max()) if v.any() else None,
                 fitted_kappa_range_i=list(fa), fitted_kappa_range_j=list(fb))
        out["svi_pairs"].append(r)
        if v.any():
            log(f"  {r['pair']}: {int(v.sum())}/{len(kaps)} violations on kappa in "
                f"[{r['violation_kappa_lo']:.4f}, {r['violation_kappa_hi']:.4f}]; worst "
                f"{d.min():+.3e} at kappa={r['worst_kappa']:.4f}")
        else:
            log(f"  {r['pair']}: no violation over kappa in [0.04, 3.00]")
        log(f"      fitted kappa ranges: [{fa[0]:.4f}, {fa[1]:.4f}] and [{fb[0]:.4f}, {fb[1]:.4f}]"
            f"  -> violations begin "
            f"{'ABOVE both fitted ranges' if v.any() and kaps[v].min() > max(fa[1], fb[1]) else ''}"
            f"{'above the shorter slice''s fitted range' if v.any() and fa[1] < kaps[v].min() <= fb[1] else ''}"
            f"{'n/a' if not v.any() else ''}")

    with open(os.path.join(RES, "calendar_check.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    with open(os.path.join(RES, "calendar_check_log.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
