"""
Robustness arm 13 (section 10): the whole 146-pair admissible set, as a
low-power breadth check -- here used for the one question the panel cannot
answer on its own.

The panel's anchor-local admissible fraction (G7) is 0.6-36 %.  Is that a
property of the six pairs the frozen stratification happened to pick, or of the
instrument class?  This runs G7 on all 146 pairs that passed every screening
moment-arm gate, at T_max = 730 d, and reports the distribution.

Cannot upgrade any verdict (section 10).
"""
import json
import os
import sys
import time

import numpy as np
from statsmodels.tsa.stattools import coint

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_real import BARS_PER_DAY, FEE, OUTD, load_pair  # noqa: E402

SCREEN_FRAC, TAU_D, STEP_D, TMAX_D = 0.40, 28, 7, 730


def main():
    rows = json.load(open(os.path.join(OUTD, "screen2.json")))
    old = {(r["A"], r["B"]): r for r in
           json.load(open(os.path.join(OUTD, "screen_all_pairs.json")))}
    thr = json.load(open(os.path.join(OUTD, "panel_final.json")))["threshold"]
    ok = []
    for r in rows:
        o = old[(r["A"], r["B"])]
        if (r["eg_p"] <= 0.01 and o["adfB_p"] > 0.10 and o["drift_tn"] <= 1.5
                and o["corr_u"] >= 0.97 and r["kappa_mle"] * 730 * 24 >= 12
                and r["z_beta"] <= thr):
            ok.append(r)
    print(f"{len(ok)} admissible pairs", flush=True)
    w = TMAX_D * BARS_PER_DAY
    out = []
    t0 = time.time()
    for i, r in enumerate(ok):
        t, PA, PB = load_pair(r["A"], r["B"])
        n = PA.size
        ns = int(n * SCREEN_FRAC)
        anc = np.arange(ns, n - TAU_D * BARS_PER_DAY + 1, STEP_D * BARS_PER_DAY)
        c_scr = 2.0 * FEE * (1.0 + abs(r["beta"])) / r["s"]
        eg = np.empty(anc.size)
        dt = np.empty(anc.size)
        cl = np.empty(anc.size)
        for j, e in enumerate(anc):
            a = int(e) - w
            y, x = PA[a:e], PB[a:e]
            try:
                eg[j] = float(coint(y, x, trend="c", maxlag=24, autolag=None)[1])
            except Exception:                                   # noqa: BLE001
                eg[j] = np.nan
            xc = x - x.mean()
            b = float(xc @ (y - y.mean())) / float(xc @ xc)
            s = float((y - b * x).std(ddof=1))
            d = np.diff(x)
            dt[j] = abs(d.mean()) * np.sqrt(d.size) / d.std(ddof=1)
            cl[j] = 2.0 * FEE * (1.0 + abs(b)) / s
        g = (eg <= 0.05) & (dt <= 1.5) & (cl <= 3 * c_scr) & (cl >= c_scr / 3)
        # out-of-sample OU fit of the full-sample residual
        xa = PB - PB.mean()
        bf = float(xa @ (PA - PA.mean())) / float(xa @ xa)
        rh = PA[ns:] - bf * PB[ns:]
        rh = rh - rh.mean()
        rho = float(rh[:-1] @ rh[1:]) / float(rh[:-1] @ rh[:-1])
        kh = -np.log(min(max(rho, 1e-9), 1 - 1e-12))
        out.append(dict(A=r["A"], B=r["B"], chi=r["chi"],
                        eg_t_screen=r["eg_t"], eg_p_screen=r["eg_p"],
                        kappa_screen=r["kappa_mle"], kappa_heldout=float(kh),
                        theta730_screen=float(r["kappa_mle"] * 17520),
                        theta730_heldout=float(kh * 17520),
                        adm=float(g.mean()), eg_pass=float((eg <= .05).mean()),
                        eg_p_med=float(np.nanmedian(eg))))
        if (i + 1) % 10 == 0:
            print(f"  {i+1}/{len(ok)}  ({time.time()-t0:.0f}s)  "
                  f"adm so far med {np.median([q['adm'] for q in out]):.3f}",
                  flush=True)
    a = np.array([q["adm"] for q in out])
    ks = np.array([q["theta730_heldout"] for q in out])
    kss = np.array([q["theta730_screen"] for q in out])
    print(f"\nadmissible fraction over {len(out)} pairs: "
          f"q05 {np.quantile(a,.05):.3f} med {np.median(a):.3f} "
          f"q95 {np.quantile(a,.95):.3f} max {a.max():.3f}; "
          f"{int((a>=0.5).sum())} pairs at or above 50 %")
    print(f"Theta@730d screening med {np.median(kss):.1f} -> held-out med "
          f"{np.median(ks):.1f}; {int((ks>=12).sum())}/{len(out)} still pass G5 "
          f"out of sample")
    json.dump(dict(pairs=out,
                   adm_q05=float(np.quantile(a, .05)),
                   adm_med=float(np.median(a)),
                   adm_q95=float(np.quantile(a, .95)),
                   adm_max=float(a.max()),
                   n_ge_50=int((a >= 0.5).sum()),
                   theta_screen_med=float(np.median(kss)),
                   theta_heldout_med=float(np.median(ks)),
                   n_pass_G5_heldout=int((ks >= 12).sum())),
              open(os.path.join(OUTD, "rp_breadth_g7.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
