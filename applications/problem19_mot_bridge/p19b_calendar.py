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
    with open(os.path.join(RES, "calendar_check.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    with open(os.path.join(RES, "calendar_check_log.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
