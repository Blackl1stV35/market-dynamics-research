"""
Problem 6 applied scoping, part D -- the closing arithmetic.

Inverts the part-C shape scan: what vol-of-vol does the *realised-variance dispersion* of
each real series imply inside a rough-Heston frame, and how big is the Bourdon-Jeannin
boundary atom at that vol-of-vol?  This is the number the whole gate turns on.

Reads results/shape_scan.json.  Deterministic.  Writes results/summary.json.
"""
import json
import os
import numpy as np
from p6_atom_bound import bj_atom_lower_bound

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")

# (nu, q25, frac(V==0)) for the H = 0.10 rough-Heston family, from the part-C scan
NU_GRID_H010 = [(0.10, 0.759, 0.000), (0.15, 0.642, 0.007), (0.20, 0.576, 0.045),
                (0.25, 0.476, 0.085), (0.30, 0.375, 0.201), (0.40, 0.240, 0.348)]
NU_GRID_H005 = [(0.10, 0.660, 0.039), (0.15, 0.534, 0.138), (0.20, 0.312, 0.330),
                (0.25, 0.218, 0.406), (0.30, 0.188, 0.441), (0.40, 0.083, 0.594)]

T_DAY = 1.0 / 365.25
V0 = 0.040
KAPPA = 0.30
B = KAPPA * V0


def implied(grid, q25_target):
    xs = np.array([g[1] for g in grid])[::-1]        # q25 increasing
    nus = np.array([g[0] for g in grid])[::-1]
    fz = np.array([g[2] for g in grid])[::-1]
    if q25_target < xs.min() or q25_target > xs.max():
        return None, None
    return float(np.interp(q25_target, xs, nus)), float(np.interp(q25_target, xs, fz))


def main():
    with open(os.path.join(OUT, "shape_scan.json")) as f:
        scan = json.load(f)
    out = {}
    print("=" * 100)
    print("D. What vol-of-vol does each real series' RV dispersion imply, and how big is the")
    print("   Bourdon-Jeannin boundary atom there?   (v0 = theta = 0.04, kappa = 0.30)")
    print("=" * 100)
    hdr = (f"{'series':<16}{'q25':>8}" + f"{'nu|H=.10':>10}{'P(V_day=0)>=':>14}{'sim V==0':>10}"
           + f"{'nu|H=.05':>10}{'P(V_day=0)>=':>14}{'sim V==0':>10}")
    print(hdr)
    print("-" * len(hdr))
    for sym, v in scan["real"].items():
        row = {"q25": v["q25"]}
        cells = ""
        for H, grid in ((0.10, NU_GRID_H010), (0.05, NU_GRID_H005)):
            nu, fz = implied(grid, v["q25"])
            if nu is None:
                cells += f"{'-':>10}{'-':>14}{'-':>10}"
                row[f"H={H}"] = None
                continue
            p, _, _ = bj_atom_lower_bound(H, nu, V0, B, T_DAY)
            row[f"H={H}"] = {"implied_nu": nu, "bj_atom_lb_1day": p, "sim_frac_V_eq_0": fz}
            cells += f"{nu:>10.3f}{p:>14.4f}{fz:>10.3f}"
        out[sym] = row
        print(f"{sym:<16}{v['q25']:>8.3f}" + cells)

    print()
    print("For reference, the atom at the *published* SPX-style vol-of-vol nu = 0.30:")
    for H in (0.10, 0.05):
        p, _, _ = bj_atom_lower_bound(H, 0.30, V0, B, T_DAY)
        print(f"   H = {H:.2f}, nu = 0.30 ->  P(V_day = 0) >= {p:.3f}")

    print()
    print("=" * 100)
    print("D2. Signal vs noise on the one statistic that isolates the boundary")
    print("=" * 100)
    nf = scan["mc_noise_floor"]
    for stat in ("q05_over_q25", "q01_over_q25"):
        key = stat.replace("_over_", "/").replace("q0", "q0")
        key = "q05/q25" if "q05" in stat else "q01/q25"
        ratios = [scan["interpolated_at_real_q25"][s][key]["data"]
                  / scan["interpolated_at_real_q25"][s][key]["rHeston H=0.10"]
                  for s in scan["interpolated_at_real_q25"]
                  if scan["interpolated_at_real_q25"][s][key]["rHeston H=0.10"]]
        ctrl = [scan["interpolated_at_real_q25"][s][key]["data"]
                / scan["interpolated_at_real_q25"][s][key]["logN AR1"]
                for s in scan["interpolated_at_real_q25"]
                if scan["interpolated_at_real_q25"][s][key]["logN AR1"]]
        band = nf[stat]["p95"] / nf[stat]["p05"]
        print(f"  {key}:  data/rHeston ratio across 7 real series = "
              f"[{min(ratios):.2f}, {max(ratios):.2f}]")
        print(f"           data/boundary-free-control ratio      = [{min(ctrl):.2f}, {max(ctrl):.2f}]")
        print(f"           model's own 90% path-bootstrap band   = {band:.2f}x")
        print(f"           -> signal ({max(ratios):.2f}x max) vs noise ({band:.2f}x): "
              f"{'INSIDE the noise band' if max(ratios) <= band else 'outside the noise band'}")
        out.setdefault("signal_vs_noise", {})[key] = {
            "data_over_rheston_min": min(ratios), "data_over_rheston_max": max(ratios),
            "data_over_control_min": min(ctrl), "data_over_control_max": max(ctrl),
            "bootstrap_band_width": band}

    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"\nwrote {os.path.join(OUT, 'summary.json')}")


if __name__ == "__main__":
    main()
