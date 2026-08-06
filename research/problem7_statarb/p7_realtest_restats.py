"""Recompute every test statistic from the SAVED null draws, without re-simulating.

`p7_realtest_main.py` stores the real per-anchor rates and the full N2 / N3 null summaries
in `results/primary_per_anchor.npz`.  This script reloads them and rewrites
`results/primary_results.json` with the current statistics code, so the committed JSON is
always the output of the committed code for the committed draws (and so a statistics fix
does not require re-running 999 x 4 permutations).
"""
import json
import os

import numpy as np

import p7_realtest_lib as L
from p7_realtest_main import VARIANTS, stats_for_arm


def main():
    z = np.load(os.path.join(L.RESULTS, "primary_per_anchor.npz"))
    n2, n3 = z["n2_summary"], z["n3_summary"]
    real = {a: {i: {v: z[f"{i}_{v}_arm{a}"] for v in VARIANTS} for i in L.INSTS}
            for a in range(len(L.COST_ARMS))}
    old = json.load(open(os.path.join(L.RESULTS, "primary_results.json")))
    res = dict(meta=old["meta"], arms={})
    for a, mult in enumerate(L.COST_ARMS):
        res["arms"][str(mult)] = stats_for_arm(real[a], n2, a, mult,
                                               n3_rho=n3 if a == 0 else None)
    with open(os.path.join(L.RESULTS, "primary_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    p = res["arms"]["1.0"]
    print("rho_bar(T)  ", np.round(p["rho_pooled"]["full"], 6))
    print("P1 rejects  ", p["P1"]["n_reject_holm"], "/8; insts>=6/8:",
          p["P1"]["n_inst_reject_ge6of8"])
    print("P2a slope   ", f"{p['P2']['slope']:+.6g}  p(<0)={p['P2']['p_slope_negative']:.4f}"
          f"  p(>0)={p['P2']['p_slope_positive']:.4f}")
    print("P4 diff     ", f"{p['P4']['diff_T100']:+.6g}  p={p['P4']['p_diff_positive']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
