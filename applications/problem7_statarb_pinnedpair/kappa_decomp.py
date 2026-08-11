"""
Honest kappa: separate a genuine OU from i.i.d. closing-print noise.

An OU observed with additive i.i.d. measurement noise of variance ratio r (noise
variance / OU variance) has, for h >= 1,

    ACF(h) = e^{-kappa h} / (1 + r)      =>      kappa_h := -ln ACF(h)/h
                                                        = kappa_inf + ln(1+r)/h .

So an OLS of the measured kappa_h ladder on 1/h returns kappa_inf as the INTERCEPT and
ln(1+r) as the slope.  The daily AR(1) MLE and even kappa_h21 therefore OVERSTATE the
reversion speed wherever the level carries noise -- on this universe by up to 80x.
kappa_inf is the primary throughout the round-4 pre-freeze power check: it is the
honest value and it is the unfavourable one.

Writes results/kappa_inf.json.  No held-out data is touched (the ladder comes from the
screening subsample only, via screen2's output).
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")


def main():
    out = {}
    for fam, fn in (("dualclass", "screen2.json"), ("etf", "screen2_etf.json")):
        d = json.load(open(os.path.join(RES, fn)))
        for k, v in d["pairs"].items():
            if "skip" in v or "error" in v:
                continue
            lad = v["kappa_ladder"]
            hs = np.array([int(h) for h in lad], float)
            ks = np.array([lad[h] for h in lad], float)
            m = ks > 0
            hs, ks = hs[m], ks[m]
            X = np.column_stack([np.ones_like(hs), 1.0 / hs])
            b, *_ = np.linalg.lstsq(X, ks, rcond=None)
            kinf = max(float(b[0]), 1e-6)
            r = float(np.exp(max(float(b[1]), 0.0)) - 1.0)
            out[k] = {"fam": fam, "kinf": kinf, "noise_share": r / (1.0 + r),
                      "flat": v["ladder_flatness"], "lag10": v["lag1_over_lag0"],
                      "dvA": v["dvol_A"] / 1e6, "dvB": v["dvol_B"] / 1e6,
                      "n_h": v["n_heldout"], "n": v["n_common"], "s": v["s"],
                      "chi": v["chi_hat"], "cT1": v["c_T1"], "k21": v["kappa_h21"]}
    with open(os.path.join(RES, "kappa_inf.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print(f"{'pair':12s} {'fam':9s} {'HLinf':>8s} {'noise%':>7s} {'flat':>7s} "
          f"{'lag1/0':>7s} {'Th@504':>7s}")
    for k, v in sorted(out.items(), key=lambda kv: -kv[1]["kinf"]):
        print(f"{k:12s} {v['fam']:9s} {np.log(2)/v['kinf']:8.1f} "
              f"{v['noise_share']*100:7.1f} {v['flat']:7.2f} {v['lag10']:7.3f} "
              f"{v['kinf']*504:7.1f}")
    print("wrote results/kappa_inf.json")


if __name__ == "__main__":
    main()
