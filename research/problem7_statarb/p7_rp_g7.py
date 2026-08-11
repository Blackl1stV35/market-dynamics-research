"""
G7 (anchor-local admissibility) in full detail, and at both readings of `T_max`.

The pre-registration says (section 2.3, 3.2): at each anchor, recompute on "the
`T_max` bars immediately preceding it" -- G1 at p <= 0.05, G1c (leg-B
drift-to-noise <= 1.5) and `c` within 3x of its screening value.  `T_max` is
ambiguous between
   (a) 730 d, the longest span in the frozen grid of section 6.2, and
   (b) 224 d, which is literally what the committed screening scripts call
       T_MAX_D / T_MAX_B and what the panel's drift-t column was computed on.
Both are evaluated here, and each sub-gate's own pass rate is reported, because
this gate decides section 9.4's NOT-RUN branch and must not rest on a reading.
"""
import json
import os
import sys

import numpy as np
from statsmodels.tsa.stattools import coint

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_real import BARS_PER_DAY, FEE, OUTD, load_pair  # noqa: E402

SCREEN_FRAC = 0.40
TAU_D, STEP_D = 28, 7


def scan(PA, PB, anchors, w):
    eg = np.empty(anchors.size)
    dt = np.empty(anchors.size)
    cl = np.empty(anchors.size)
    for i, e in enumerate(anchors):
        a = int(e) - w
        y, x = PA[a:e], PB[a:e]
        try:
            eg[i] = float(coint(y, x, trend="c", maxlag=24, autolag=None)[1])
        except Exception:                                       # noqa: BLE001
            eg[i] = np.nan
        xc = x - x.mean()
        b = float(xc @ (y - y.mean())) / float(xc @ xc)
        s = float((y - b * x).std(ddof=1))
        d = np.diff(x)
        dt[i] = abs(d.mean()) * np.sqrt(d.size) / d.std(ddof=1)
        cl[i] = 2.0 * FEE * (1.0 + abs(b)) / s
    return eg, dt, cl


def main():
    panel = json.load(open(os.path.join(OUTD, "panel_final.json")))["panel"]
    out = {}
    for row in panel:
        A, B = row["A"], row["B"]
        key = f"{A[:-4]}/{B[:-4]}"
        t, PA, PB = load_pair(A, B)
        n = PA.size
        ns = int(n * SCREEN_FRAC)
        anc = np.arange(ns, n - TAU_D * BARS_PER_DAY + 1, STEP_D * BARS_PER_DAY)
        c_scr = 2.0 * FEE * (1.0 + abs(row["beta"])) / row["s"]
        rec = {"c_screen": c_scr, "n_anchors": int(anc.size)}
        for Tm in (730, 224):
            eg, dt, cl = scan(PA, PB, anc, Tm * BARS_PER_DAY)
            g1 = eg <= 0.05
            g1c = dt <= 1.5
            gc = (cl <= 3 * c_scr) & (cl >= c_scr / 3.0)
            rec[f"Tmax{Tm}"] = dict(
                eg_pass=float(g1.mean()), g1c_pass=float(g1c.mean()),
                c_pass=float(gc.mean()), all_pass=float((g1 & g1c & gc).mean()),
                eg_p_med=float(np.nanmedian(eg)),
                eg_p_q05=float(np.nanquantile(eg, .05)),
                eg_p_at_01=float((eg <= 0.01).mean()),
                drift_med=float(np.median(dt)), drift_max=float(dt.max()),
                c_med=float(np.median(cl)), c_min=float(cl.min()),
                c_max=float(cl.max()),
                c_ratio_med=float(np.median(cl) / c_scr))
            print(f"{key:12s} Tmax={Tm:3d}d  EG<=.05 {g1.mean():.3f}  "
                  f"G1c {g1c.mean():.3f}  c3x {gc.mean():.3f}  ALL "
                  f"{(g1 & g1c & gc).mean():.3f}   (EG p med {np.nanmedian(eg):.3f})",
                  flush=True)
        out[key] = rec
    keys = [k for k in out if "/" in k]
    for Tm in (730, 224):
        fr = [out[k][f"Tmax{Tm}"]["all_pass"] for k in keys]
        below = sum(1 for f in fr if f < 0.50)
        print(f"\nT_max={Tm}d: admissible fractions {[round(f,3) for f in fr]}; "
              f"{below}/6 pairs below 50 %  -> section 9.4 NOT RUN "
              f"{'FIRES' if below > 3 else 'does not fire'}")
        out[f"summary_Tmax{Tm}"] = dict(fracs=fr, n_below_50=below,
                                        not_run=bool(below > 3))
    json.dump(out, open(os.path.join(OUTD, "rp_g7.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
