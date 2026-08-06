"""Where does the loss come from?  Episode decomposition (descriptive, post-hoc).

For the frozen primary policy at T = 1000, attribute each anchor's PnL to the calendar
year its evaluation window starts in, and report the anchor-level PnL distribution.  This
separates "a few catastrophic regime episodes" from "a persistent bleed" -- a distinction
the pooled mean cannot make and that the attribution argument needs.

Writes applications/problem7_statarb/results/episodes.json
"""
import json
import os

import numpy as np

import p7_realtest_lib as L
from engine import backtest_multi, band, fit_window_moment, prefix_moments


def main():
    out = {}
    for i in L.INSTS:
        S = L.get_sample(i)
        anc = L.anchors_for(S["n"])
        P = prefix_moments(S["x"])
        ct = L.ctilde_of(i)
        pnl, yrs = [], []
        for e in anc:
            _, mh, sh, _ = fit_window_moment(P, e - 1000, e)
            lo, hi, _ = band(sh, mh, ct)
            v = float(backtest_multi(S["x"][e:e + L.TAU], [lo], [hi], ct, None,
                                     S["hand"][e:e + L.TAU])[0])
            pnl.append(v / L.TAU / L.SCREEN[i]["s"])
            yrs.append(int(S["dates"][e].year))
        pnl = np.array(pnl); yrs = np.array(yrs)
        srt = np.argsort(pnl)
        tot = pnl.sum()
        worst5 = pnl[srt[:5]].sum()
        by_year = {}
        for y in sorted(set(yrs)):
            m = yrs == y
            by_year[str(y)] = dict(n=int(m.sum()), mean_rho=float(pnl[m].mean()))
        out[i] = dict(
            mean_rho=float(pnl.mean()), median_rho=float(np.median(pnl)),
            frac_positive=float(np.mean(pnl > 0)),
            share_of_total_from_worst_5_anchors=float(worst5 / tot) if tot else np.nan,
            n_anchors=len(anc),
            mean_excluding_worst_10pct=float(np.sort(pnl)[int(0.1 * len(pnl)):].mean()),
            mean_excluding_best_10pct=float(np.sort(pnl)[:-max(1, int(0.1 * len(pnl)))].mean()),
            worst_anchor_start=str(S["dates"][anc[srt[0]]].date()),
            best_anchor_start=str(S["dates"][anc[srt[-1]]].date()),
            by_start_year=by_year)
    os.makedirs(L.RESULTS, exist_ok=True)
    with open(os.path.join(L.RESULTS, "episodes.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)

    print("T=1000, primary cost arm; rho = PnL/tau/s_screening")
    print(f"{'inst':5s} {'mean':>9s} {'median':>9s} {'f>0':>5s} {'trim worst10%':>13s}"
          f" {'trim best10%':>12s}  worst window start")
    for i in L.INSTS:
        d = out[i]
        print(f"{i:5s} {d['mean_rho']:+9.5f} {d['median_rho']:+9.5f} {d['frac_positive']:5.2f}"
              f" {d['mean_excluding_worst_10pct']:+13.5f}"
              f" {d['mean_excluding_best_10pct']:+12.5f}  {d['worst_anchor_start']}")
    print("\nmean rho by evaluation-window start year")
    yrs = sorted({y for i in L.INSTS for y in out[i]["by_start_year"]})
    print("year " + " ".join(f"{y[2:]:>7s}" for y in yrs))
    for i in L.INSTS:
        cells = []
        for y in yrs:
            d = out[i]["by_start_year"].get(y)
            cells.append(f"{d['mean_rho']:+7.4f}" if d else "      .")
        print(f"{i:4s} " + " ".join(cells))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
