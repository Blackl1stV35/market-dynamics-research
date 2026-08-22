"""Driver: build + verify the four SPX marginals, discretise, check convex order."""

import json
import os
import sys

import numpy as np

from p19b_inspect import RES, load_chain, parse_options
from p19b_marginals import (SELECTION, build_common_grid, convex_order_report,
                            density_A, density_B, load_slices,
                            project_barycentric, put_curve, quantiles_from_pk,
                            verify_A)

NGRID = int(sys.argv[1]) if len(sys.argv) > 1 else 20
OUT, LOG = {}, []


def log(m=""):
    print(m)
    LOG.append(str(m))


def main():
    slices = load_slices()
    thetas = [sl["svi"]["theta"] for sl in slices]

    log("=" * 92)
    log("M1  METHOD-A (SVI + analytic Breeden-Litzenberger) MARGINAL VERIFICATION")
    log("=" * 92)
    log(f"  {'expiry':<12}{'dte':>5}{'F':>9}{'mass':>12}{'mean':>12}{'min p_x':>13}"
        f"{'std':>9}{'ATMvol':>9}")
    ver = []
    for sl, th in zip(slices, thetas):
        x, px, pk = density_A(th)
        v = verify_A(x, px, pk)
        v.update(expiry=sl["expiry"], dte=sl["dte"], F=sl["F"], T=sl["T"])
        ver.append(v)
        a, b, rho, m, s = sl["svi"]["theta"]
        w0 = a + b * (rho * (0.0 - m) + np.sqrt(m * m + s * s))
        atmvol = np.sqrt(max(w0, 1e-14) / sl["T"])
        v["atm_vol"] = float(atmvol)
        log(f"  {sl['expiry']:<12}{sl['dte']:>5}{sl['F']:>9.1f}{v['mass']:>12.9f}"
            f"{v['mean']:>12.9f}{v['min_density']:>13.3e}{v['std']:>9.5f}"
            f"{100*atmvol:>8.2f}%")
    OUT["M1_methodA_verification"] = ver

    log()
    log("=" * 92)
    log(f"M2  COMMON GRID (n = {NGRID}) AND DISCRETISED MARGINALS")
    log("=" * 92)
    grid = build_common_grid(thetas, NGRID)
    log(f"  grid ({len(grid)} nodes, x = S_T/F): "
        + ", ".join(f"{g:.4f}" for g in grid))
    qs_A, qs_B, disc = [], [], []
    for sl, th in zip(slices, thetas):
        qA = project_barycentric(th, grid)
        qB, resB = density_B(sl, grid)
        qs_A.append(qA)
        qs_B.append(qB)
        d = dict(expiry=sl["expiry"], dte=sl["dte"],
                 A_mass=float(qA.sum()), A_mean=float(qA @ grid),
                 A_std=float(np.sqrt(qA @ (grid - 1.0) ** 2)),
                 B_mass=float(qB.sum()), B_mean=float(qB @ grid),
                 B_std=float(np.sqrt(qB @ (grid - 1.0) ** 2)),
                 AB_total_variation=float(0.5 * np.abs(qA - qB).sum()),
                 B_fit_cost=float(resB.cost))
        disc.append(d)
        log(f"  {sl['expiry']}  A: mass {d['A_mass']:.12f} mean {d['A_mean']:.9f} "
            f"sd {d['A_std']:.5f}   |   B: mass {d['B_mass']:.12f} mean {d['B_mean']:.9f} "
            f"sd {d['B_std']:.5f}   |  TV(A,B) = {d['AB_total_variation']:.4f}")
    OUT["M2_discretised"] = dict(n=len(grid), grid=[float(g) for g in grid], rows=disc,
                                 qA=[[float(v) for v in q] for q in qs_A],
                                 qB=[[float(v) for v in q] for q in qs_B])

    log()
    log("=" * 92)
    log("M3  CONVEX ORDER / PEACOCK CHECK  (mu_1 <=_cx mu_2 <=_cx mu_3 <=_cx mu_4 ?)")
    log("=" * 92)
    log("  test: kappa -> E[(kappa - X_i)^+] must be pointwise NONDECREASING in i")
    kaps = np.unique(np.concatenate([grid, np.linspace(grid[0], grid[-1], 2000)]))
    labels = [s["expiry"] for s in slices]
    for name, qs in [("A (SVI+BL, barycentric)", qs_A), ("B (direct constrained fit)", qs_B)]:
        rows = convex_order_report(grid, qs, labels, kaps)
        OUT.setdefault("M3_convex_order", {})[name] = rows
        log(f"  -- marginals from method {name}")
        for r in rows:
            ok = "OK" if r["n_violations"] == 0 else "VIOLATION"
            log(f"     {r['pair']}:  min[P_j(k)-P_i(k)] = {r['min_diff']:+.6e} at "
                f"kappa={r['min_diff_at_kappa']:.4f}   viol {r['n_violations']}/{r['n_kappa']}"
                f"   means {r['mean_a']:.9f}/{r['mean_b']:.9f}   -> {ok}")

    # continuous (pre-discretisation) convex order, to separate market from grid
    log()
    log("  -- same check on the CONTINUOUS method-A densities (no discretisation),")
    log("     so a violation here is the market's, not the grid's:")
    from p19b_marginals import KGRID
    from p19b_svi import svi_density_k
    kaps_c = np.exp(np.linspace(np.log(grid[0]), np.log(grid[-1]), 3000))
    pcs = []
    for th in thetas:
        pk = svi_density_k(KGRID, th)
        xx = np.exp(KGRID)
        pcs.append(np.array([float(np.trapezoid(np.maximum(k - xx, 0.0) * pk, KGRID))
                             for k in kaps_c]))
    cont = []
    for i in range(len(pcs) - 1):
        d = pcs[i + 1] - pcs[i]
        cont.append(dict(pair=f"{labels[i]} -> {labels[i+1]}", min_diff=float(d.min()),
                         at_kappa=float(kaps_c[int(np.argmin(d))]),
                         n_violations=int(np.sum(d < -1e-12)), n=len(kaps_c)))
        log(f"     {cont[-1]['pair']}:  min diff {d.min():+.6e} at kappa="
            f"{kaps_c[int(np.argmin(d))]:.4f}   viol {cont[-1]['n_violations']}/{len(kaps_c)}"
            f"   -> {'OK' if cont[-1]['n_violations']==0 else 'VIOLATION'}")
    OUT["M3_convex_order_continuous"] = cont

    np.savez(os.path.join(RES, f"marginals_n{len(grid)}.npz"), grid=grid,
             qA=np.array(qs_A), qB=np.array(qs_B),
             F=np.array([s["F"] for s in slices]), D=np.array([s["D"] for s in slices]),
             T=np.array([s["T"] for s in slices]))
    with open(os.path.join(RES, f"marginals_n{len(grid)}.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, f"marginals_n{len(grid)}_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
