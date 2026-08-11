"""
ADDED DIAGNOSTIC (not pre-registered).  Why did the anchor-local gate fail?

The panel's out-of-sample AR(1)-MLE half-life is 80-206 d against 6-26 d on the
screening subsample -- Theta@730d falls from 19-83 to 2.5-6.3.  There are two
candidate mechanisms and they have different consequences:

  (a) SELECTION.  The panel was chosen for the most negative Engle-Granger t
      within each chi-stratum among pairs already gated on Theta@730d >= 12,
      all measured on the screening subsample.  kappa_hat is noisy, so the
      selected pairs' kappa is upward-biased and must regress out of sample --
      attempt 1's section 9 selection problem, seen from the estimator side.
  (b) REGIME.  Cross-coin cointegration genuinely weakened in 2023-2026 for
      every pair, selected or not.

They are separated by measuring the same screening -> held-out kappa change on
pairs that were NOT selected: all 1 596 screened pairs, split by whether they
passed the screening gates.  Under (a) the shrinkage is concentrated in the
admitted set; under (b) it is common to all.

No cointegration test is needed, so this costs one OLS and one AR(1) fit per
pair per subsample.
"""
import itertools
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_real import DATA, OUTD  # noqa: E402

SCREEN_FRAC = 0.40


def ar1_kappa(r):
    r = r - r.mean()
    rho = float(r[:-1] @ r[1:]) / float(r[:-1] @ r[:-1])
    return -np.log(min(max(rho, 1e-9), 1 - 1e-12))


def main():
    syms = sorted(f.replace("_spot_1h.npz", "")
                  for f in os.listdir(DATA) if f.endswith("_spot_1h.npz"))
    cache = {}
    for s in syms:
        z = np.load(os.path.join(DATA, f"{s}_spot_1h.npz"))
        cache[s] = (z["open_time_ms"], np.log(z["close"].astype(np.float64)))
    screen = {(r["A"], r["B"]): r for r in
              json.load(open(os.path.join(OUTD, "screen2.json")))}
    old = {(r["A"], r["B"]): r for r in
           json.load(open(os.path.join(OUTD, "screen_all_pairs.json")))}
    thr = json.load(open(os.path.join(OUTD, "panel_final.json")))["threshold"]
    rows = []
    for A, B in itertools.combinations(syms, 2):
        r = screen.get((A, B)) or screen.get((B, A))
        if r is None:
            continue
        ta, la = cache[r["A"]]
        tb, lb = cache[r["B"]]
        t, ia, ib = np.intersect1d(ta, tb, return_indices=True)
        y, x = la[ia], lb[ib]
        n = t.size
        ns = int(n * SCREEN_FRAC)
        ys, xs = y[:ns], x[:ns]
        xc = xs - xs.mean()
        b = float(xc @ (ys - ys.mean())) / float(xc @ xc)
        ks = ar1_kappa(ys - b * xs)
        yh, xh = y[ns:], x[ns:]
        # kappa out of sample at the SCREENING beta (what the trader holds)
        kh = ar1_kappa(yh - b * xh)
        # and at the out-of-sample re-fitted beta (an upper bound on the OOS kappa)
        xch = xh - xh.mean()
        bh = float(xch @ (yh - yh.mean())) / float(xch @ xch)
        kh2 = ar1_kappa(yh - bh * xh)
        o = old[(r["A"], r["B"])]
        adm = bool(r["eg_p"] <= 0.01 and o["adfB_p"] > 0.10
                   and o["drift_tn"] <= 1.5 and o["corr_u"] >= 0.97
                   and r["kappa_mle"] * 17520 >= 12 and r["z_beta"] <= thr)
        rows.append(dict(A=r["A"], B=r["B"], eg_p=r["eg_p"], adm=adm,
                         k_s=float(ks), k_h=float(kh), k_h_refit=float(kh2),
                         th_s=float(ks * 17520), th_h=float(kh * 17520),
                         th_h_refit=float(kh2 * 17520)))
    a = np.array([r["th_s"] for r in rows])
    h = np.array([r["th_h"] for r in rows])
    hr = np.array([r["th_h_refit"] for r in rows])
    adm = np.array([r["adm"] for r in rows])
    g1 = np.array([r["eg_p"] <= 0.01 for r in rows])
    out = {"n_pairs": len(rows)}
    for nm, m in (("all_1596", np.ones(len(rows), bool)),
                  ("EG_p<=0.01_245", g1),
                  ("admissible_146", adm),
                  ("NOT_admissible", ~adm)):
        if m.sum() == 0:
            continue
        out[nm] = dict(n=int(m.sum()),
                       theta_screen_med=float(np.median(a[m])),
                       theta_heldout_med=float(np.median(h[m])),
                       theta_heldout_refit_med=float(np.median(hr[m])),
                       ratio_med=float(np.median(h[m] / a[m])),
                       ratio_refit_med=float(np.median(hr[m] / a[m])),
                       frac_heldout_ge12=float((h[m] >= 12).mean()),
                       frac_heldout_refit_ge12=float((hr[m] >= 12).mean()))
        print(f"{nm:18s} n={m.sum():5d}  Theta@730d screen med "
              f"{np.median(a[m]):7.2f} -> held-out med {np.median(h[m]):6.2f} "
              f"(refit {np.median(hr[m]):6.2f})  ratio med "
              f"{np.median(h[m]/a[m]):.3f} (refit "
              f"{np.median(hr[m]/a[m]):.3f})  frac >=12 out of sample "
              f"{(h[m]>=12).mean():.3f}", flush=True)
    json.dump(dict(summary=out, rows=rows),
              open(os.path.join(OUTD, "rp_kappadecay.json"), "w"), default=float)
    print("wrote rp_kappadecay.json")


if __name__ == "__main__":
    main()
