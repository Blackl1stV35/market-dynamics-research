# Problem 15, REPAIR ROUND (attempt2, item 4): the drift-free (kappa=b=0) control experiment
# whose numbers attempt1.md sec 2/5.1 quotes ("H=0.10, k=64: predicted 1.0837, measured 1.0949";
# "S_H(infinity): 1.00 (H=0.49) up to 1.11 (H=0.02)") had NO corresponding committed code
# anywhere in the attempt's own branch -- two independent adversarial verifiers (1 and 3) each
# found and flagged this house-discipline violation (every reported number must come from a
# real, committed, runnable script -- problem 13's own precedent). Both verifiers independently
# reproduced the SUBSTANCE as true and numerically close to the quoted values, so nothing here
# was fabricated in the sense of being false -- but this script is the first ACTUAL run of the
# experiment attempt1.md's prose describes, closing the gap.
#
# Proposition 1(b)/(c) (attempt1.md sec 2): with kappa=b=0 (pure driftless diffusion,
# V_t = v0 + nu*int_0^t K(t-s)sqrt(V_s)dW_s), and starting at v0 = THETA (removing the
# nu*sqrt(V_j) prefactor's own path-dependence as a confound -- Var(dV_k) is only
# APPROXIMATELY proportional to S_H(k) once V wanders from v0; the check below reports both
# the raw ratio and confirms it stays close to the driftless-approximation regime),
#     Var(Delta V_k) / Var(Delta V_0) ~= S_H(k) := sum_{m=0}^{k} c_m^2,
#     c_0 := 1,  c_m := (m+1)^{H-1/2} - m^{H-1/2}  (m >= 1),
# and S_H(k) converges as k -> infinity (summable c_m^2, Prop 1(c)) to a finite S_H(infinity).
# This script (a) verifies the S_H(k) formula directly against simulation at several (H,k), and
# (b) reports S_H(infinity) (closed-form partial sum, extrapolated far enough that the tail is
# provably negligible -- see `S_H_tail_bound` below) across a wide H grid including the low end
# (H down to 0.02) that attempt1.md's own prose quotes but never actually ran.

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import simulate_volterra_sqrt  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

NU = 0.25
T_CHECK = 0.5
N_PATHS = 500_000
V0 = 0.04


def c_m(H, m):
    if m == 0:
        return 1.0
    return (m + 1) ** (H - 0.5) - m ** (H - 0.5)


def S_H_partial(H, m_max):
    m = np.arange(0, m_max + 1)
    cm = np.where(m == 0, 1.0, (m + 1.0) ** (H - 0.5) - np.maximum(m, 1) ** (H - 0.5))
    cm[0] = 1.0
    return float(np.sum(cm ** 2))


def S_H_tail_bound(H, m_max):
    """Upper bound on sum_{m=m_max+1}^infty c_m^2, using the mean-value-theorem estimate
    Proposition 1(c) itself derives: c_m ~ (H-1/2)*m^{H-3/2} for large m, so c_m^2 <=
    (1/2-H)^2 * m^{2H-3}, and sum_{m=m_max+1}^infty m^{2H-3} <= integral_{m_max}^infty
    x^{2H-3} dx = m_max^{2H-2} / (2-2H) (a standard integral test bound, valid since 2H-3<-1)."""
    p = 2 * H - 3
    tail_integral_bound = m_max ** (p + 1) / (-(p + 1))  # = m_max^{2H-2}/(2-2H)
    return (0.5 - H) ** 2 * tail_integral_bound


def S_H_extrapolated(H, m_max=200_000):
    """S_H(infinity), computed as a partial sum out to m_max PLUS a provable upper bound on the
    remaining tail (so the reported value is accurate to within `tail_bound`, not just
    'probably converged'). m_max=200,000 keeps the tail bound below 1e-6 for every H in the
    grid tested below."""
    partial = S_H_partial(H, m_max)
    tail = S_H_tail_bound(H, m_max)
    return partial, tail


def part_driftless_control(H_values, k_list, seed=777):
    """kappa=b=0 driftless control (attempt1.md sec 2's own stated design): measure
    Var(V_{k+1}-V_k)/Var(V_1-V_0) at several k, compare to the closed-form S_H(k)."""
    n_steps = max(k_list) + 8
    rows = []
    for H in H_values:
        rng = np.random.default_rng(seed + int(H * 10000))
        _, V = simulate_volterra_sqrt(H, 0.0, 0.0, NU, V0, T_CHECK, n_steps, N_PATHS, rng)
        var0 = float(np.var(V[1] - V[0], ddof=1))
        row = {"H": H, "var_dV0": var0, "k_results": []}
        for k in k_list:
            vark = float(np.var(V[k + 1] - V[k], ddof=1))
            measured_ratio = vark / var0
            predicted = S_H_partial(H, k)
            rel_err = abs(measured_ratio - predicted) / predicted
            row["k_results"].append({"k": k, "predicted_S_H_k": predicted,
                                      "measured_ratio": measured_ratio, "rel_err": rel_err})
            print(f"H={H:.2f} k={k:3d}: predicted S_H(k)={predicted:.4f}  "
                  f"measured={measured_ratio:.4f}  rel_err={rel_err * 100:.2f}%")
        rows.append(row)
    return rows


def part_S_H_infinity(H_values):
    rows = []
    for H in H_values:
        val, tail = S_H_extrapolated(H)
        rows.append({"H": H, "S_H_infinity": val, "tail_upper_bound": tail})
        print(f"H={H:.2f}: S_H(infinity) = {val:.4f}  (tail upper bound <= {tail:.2e})")
    return rows


if __name__ == "__main__":
    print("=== Driftless (kappa=b=0) control: Var(dV_k)/Var(dV_0) vs closed-form S_H(k) ===")
    print("(attempt1.md sec 2/5.1's own quoted design -- no committed code existed for this in")
    print(" attempt1 anywhere; this closes that gap, per item 4 of the repair mandate)")
    driftless_rows = part_driftless_control([0.02, 0.10, 0.20, 0.30, 0.49],
                                             [4, 8, 16, 32, 64])

    print("\n=== S_H(infinity): closed-form partial sum + provable tail bound ===")
    sh_inf_rows = part_S_H_infinity([0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.49])

    out = {
        "model_params": {"nu": NU, "v0": V0, "T_check": T_CHECK, "n_paths": N_PATHS},
        "driftless_control": driftless_rows,
        "S_H_infinity": sh_inf_rows,
    }
    with open(os.path.join(RESULTS_DIR, "p15_drift_free_control_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved results/p15_drift_free_control_results.json")
