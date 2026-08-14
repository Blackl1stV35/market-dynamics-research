# Problem 15, self-check Part A (run BEFORE trusting the hedging simulation, per the task's own
# instruction): verify E[(Delta V)^2] empirically matches the Delta_t^{2H}-type scaling derived
# in attempt1.md sec 3.2, at two points along a path -- the very FIRST step (no "memory" term
# possible, an unconfounded check of the "new noise" M2 piece alone) and an INTERIOR step (where
# the memory term M1 is present too) -- and reports the ratio of the two, which attempt1.md's
# derivation predicts should stay O(1) (not diverge) as dt -> 0, i.e. the memory term M1 is the
# SAME ORDER as M2, not a larger, different-order contribution.
#
# Also checks that p13_lib's `simulate_volterra_sqrt` genuinely accepts a vector v0 (silently
# relied on throughout p15_lib.py's nested pricer) by comparing a vector-v0 run against a loop
# of scalar-v0 runs.

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import kernel_weights, simulate_volterra_sqrt  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

V0 = 0.04
KAPPA = 2.0
B = KAPPA * 0.04
NU = 0.25
T_CHECK = 0.5
N_PATHS = 300_000
H_VALUES = [0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
N_STEPS_LIST = [8, 16, 32, 64, 128]   # -> dt = T_CHECK/n_steps, 4 octaves
INTERIOR_FRAC = 0.5  # interior step index = floor(n_steps * INTERIOR_FRAC)


def loglog_slope(x, y):
    lx, ly = np.log(x), np.log(y)
    A = np.vstack([lx, np.ones_like(lx)]).T
    slope, intercept = np.linalg.lstsq(A, ly, rcond=None)[0]
    resid = ly - (A @ np.array([slope, intercept]))
    return float(slope), float(intercept), float(np.sqrt((resid ** 2).mean()))


def part_vector_v0_check():
    """Vector-v0 support of simulate_volterra_sqrt: vector run must match a loop of scalar
    runs on the SAME noise (checked by re-seeding identically per path group)."""
    rng1 = np.random.default_rng(12345)
    v0_vec = np.array([0.02, 0.04, 0.08, 0.16])
    n_paths_each = 50_000
    v0_full = np.repeat(v0_vec, n_paths_each)
    _, V_vec = simulate_volterra_sqrt(0.15, KAPPA, B, NU, v0_full, 0.25, 16,
                                       v0_full.shape[0], rng1)
    means_vec = V_vec[-1].reshape(len(v0_vec), n_paths_each).mean(axis=1)

    rng2 = np.random.default_rng(12345)
    means_scalar = []
    for v0_s in v0_vec:
        _, V_s = simulate_volterra_sqrt(0.15, KAPPA, B, NU, v0_s, 0.25, 16,
                                         n_paths_each, rng2)
        means_scalar.append(V_s[-1].mean())
    means_scalar = np.array(means_scalar)

    rel_err = np.abs(means_vec - means_scalar) / np.abs(means_scalar)
    return {
        "v0_values": v0_vec.tolist(),
        "mean_VT_vector_call": means_vec.tolist(),
        "mean_VT_scalar_calls_same_seed_stream": means_scalar.tolist(),
        "max_rel_err": float(rel_err.max()),
        "note": "vector-v0 and scalar-v0 calls draw from the SAME rng in the SAME order "
                "(one big draw vs 4 sequential smaller draws), so they are not expected to "
                "match path-by-path; this checks the ENSEMBLE MEAN (a well-defined, "
                "seed-order-independent quantity) agrees, confirming vector-v0 broadcasting "
                "is not silently doing something degenerate (e.g. collapsing all paths to "
                "v0[0]).",
    }


def part_first_and_interior_step(H):
    first_var = []
    interior_var = []
    dts = []
    for n_steps in N_STEPS_LIST:
        rng = np.random.default_rng(1000 + n_steps)
        _, V = simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T_CHECK, n_steps, N_PATHS, rng)
        dt = T_CHECK / n_steps
        dV_first = V[1] - V[0]
        k_int = max(2, int(n_steps * INTERIOR_FRAC))
        dV_interior = V[k_int] - V[k_int - 1]
        dts.append(dt)
        first_var.append(float(np.var(dV_first)))
        interior_var.append(float(np.var(dV_interior)))

    dts = np.array(dts)
    first_var = np.array(first_var)
    interior_var = np.array(interior_var)

    slope_first, intercept_first, rmse_first = loglog_slope(dts, first_var)
    slope_interior, intercept_interior, rmse_interior = loglog_slope(dts, interior_var)

    # closed-form prediction for the first-step variance (no memory term possible):
    # Var(V_1 - v0) ~ c1 * v0 * dt^{2H},  c1 = nu^2 / (2H * Gamma(H+1/2)^2)   (attempt1.md sec 3.2)
    c1 = NU ** 2 / (2 * H * math.gamma(H + 0.5) ** 2)
    predicted_first = c1 * V0 * dts ** (2 * H)
    ratio_pred_actual = (predicted_first / first_var).tolist()

    return {
        "H": H,
        "dts": dts.tolist(),
        "var_first_step": first_var.tolist(),
        "var_interior_step": interior_var.tolist(),
        "loglog_slope_first_step": slope_first,
        "loglog_slope_interior_step": slope_interior,
        "predicted_slope_2H": 2 * H,
        "c1_closed_form": c1,
        "predicted_first_step_var": predicted_first.tolist(),
        "ratio_predicted_over_empirical_first_step": ratio_pred_actual,
        "ratio_interior_over_first_at_each_dt": (interior_var / first_var).tolist(),
        "rmse_loglog_fit_first": rmse_first,
        "rmse_loglog_fit_interior": rmse_interior,
    }


if __name__ == "__main__":
    out = {"model_params": {"v0": V0, "kappa": KAPPA, "b": B, "nu": NU, "T_check": T_CHECK,
                             "n_paths": N_PATHS, "n_steps_list": N_STEPS_LIST},
           "vector_v0_check": part_vector_v0_check(),
           "per_H": []}
    for H in H_VALUES:
        res = part_first_and_interior_step(H)
        out["per_H"].append(res)
        print(f"H={H:.2f}  slope(first)={res['loglog_slope_first_step']:.4f} "
              f"slope(interior)={res['loglog_slope_interior_step']:.4f}  "
              f"predicted 2H={2*H:.2f}  "
              f"interior/first ratio range=[{min(res['ratio_interior_over_first_at_each_dt']):.3f},"
              f"{max(res['ratio_interior_over_first_at_each_dt']):.3f}]")

    with open(os.path.join(RESULTS_DIR, "p15_moment_check_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("vector_v0_check max_rel_err:", out["vector_v0_check"]["max_rel_err"])
    print("Saved results/p15_moment_check_results.json")
