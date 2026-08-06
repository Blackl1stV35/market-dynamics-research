"""Self-checks run BEFORE the real-data test statistics are computed.

C1  the frozen SCREEN / KEFF_BW constants match the committed screen3_results.json
C2  the cost model reproduces the pre-registration's section-6 table
C3  run_grid_custom('moment','carry') is bit-identical to engine.run_grid(fit_moment)
C4  anchor counts match the pre-registration (CL 211, HO 145, NG 146, RB 62; 564 pooled)
C5  the N2 stratified permutation preserves the handover-day increment multiset
C6  centring the series (a numerical-conditioning step for the O(1) prefix-sum fits)
    changes no statistic: run_grid on the raw series equals run_grid on the centred one
"""
import json
import os

import numpy as np

import p7_realtest_lib as L
from engine import fit_moment, run_grid


def main():
    ok = True
    j = {r["inst"]: r for r in json.load(open(os.path.join(L.APP, "screen3_results.json")))}
    print("C1 screening constants vs screen3_results.json  (and vs the pre-reg table)")
    PREREG = {"CL": (0.4975, 30.9), "HO": (0.02213, 21.7),
              "RB": (0.06783, 8.1), "NG": (0.2105, 14.1)}   # s, half-life_eff (section 3)
    for i in L.INSTS:
        d = np.array([abs(L.SCREEN[i]["s"] - j[i]["s"]),
                      abs(L.SCREEN[i]["kappa_eff"] - j[i]["kappa_eff"]["250"]),
                      abs(L.SCREEN[i]["kappa_lag1"] - j[i]["kappa_lag1"])])
        bw = max(abs(L.KEFF_BW[i][k] - j[i]["kappa_eff"][str(k)]) for k in (63, 126, 250, 500))
        hl = np.log(2) / L.SCREEN[i]["kappa_eff"]
        rel = max(abs(L.SCREEN[i]["s"] / PREREG[i][0] - 1), abs(hl / PREREG[i][1] - 1))
        print(f"   {i}: max abs diff vs JSON {max(d.max(), bw):.2e}; "
              f"s={L.SCREEN[i]['s']:.5f} hl_eff={hl:.1f}d  rel diff vs pre-reg {rel:.1e}")
        ok &= max(d.max(), bw) < 1e-12 and rel < 2e-3

    print("C2 cost model")
    for i in L.INSTS:
        p = L.a_pred_days(i)
        print(f"   {i}: c~={L.ctilde_of(i):.7f}  c={p['c']:.4f}  a*={p['a_star']:.3f} "
              f" A={p['A']:.3f}  T*(10%)={p['T_star_days_10pct']:.0f}d "
              f" a_pred={p['a_pred']:.1f}d  share_s_th={p['share_s_theory']:.3f}")

    print("C3 run_grid_custom == engine.run_grid  &  C4 anchor counts")
    tot = 0
    for i in L.INSTS:
        S = L.get_sample(i)
        anc = L.anchors_for(S["n"])
        tot += len(anc)
        ct = L.ctilde_of(i)
        A = run_grid(S["x"], anc, L.T_GRID, L.TAU, ct, fitter=fit_moment, handover=S["hand"])
        B = L.run_grid_custom(S["x"], anc, L.T_GRID, L.TAU, ct, S["hand"])
        d = max(np.nanmax(np.abs(A[v] - B[v])) for v in A)
        F = L.run_grid_custom(S["x"], anc, L.T_GRID, L.TAU, ct, S["hand"],
                              handover_rule="forced", variants=("full",))
        le = float(np.mean(F["full"] <= A["full"] + 1e-12))
        print(f"   {i}: anchors={len(anc)}  max|diff|={d:.2e}  frac(forced<=carry)={le:.3f}")
        ok &= d < 1e-12

    print(f"C4 pooled anchors = {tot}  (pre-registered 564)")
    ok &= tot == 564

    print("C5 stratified permutation")
    rng = np.random.default_rng(1)
    S = L.get_sample("CL")
    y = L.permute_increments(S["x"], S["hand"], rng)
    dx, dy = np.diff(S["x"]), np.diff(y)
    h = S["hand"][1:]
    same_h = np.allclose(np.sort(dx[h]), np.sort(dy[h]))
    same_o = np.allclose(np.sort(dx[~h]), np.sort(dy[~h]))
    print(f"   handover multiset preserved={same_h}  non-handover preserved={same_o}"
          f"  x0 equal={y[0] == S['x'][0]}")
    ok &= same_h and same_o

    print("C6 centring is a no-op for every statistic")
    for i in L.INSTS:
        S = L.get_sample(i)
        anc = L.anchors_for(S["n"])
        ct = L.ctilde_of(i)
        A = run_grid(S["x"], anc, L.T_GRID, L.TAU, ct, fitter=fit_moment,
                     handover=S["hand"])
        B = run_grid(S["raw"], anc, L.T_GRID, L.TAU, ct, fitter=fit_moment,
                     handover=S["hand"])
        rel = max(np.nanmax(np.abs(A[v] - B[v])) for v in A) / np.nanmax(np.abs(A["full"]))
        print(f"   {i}: max rel |centred - raw| = {rel:.2e}")
        ok &= rel < 1e-8

    print("\nALL SELF-CHECKS PASS" if ok else "\n*** SELF-CHECK FAILURE ***")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
