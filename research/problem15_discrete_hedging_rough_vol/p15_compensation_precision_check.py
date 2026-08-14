# Problem 15, REPAIR ROUND closeout: the last loose end from the 3-way adversarial re-verification
# of attempt2_driftless_hedge_repair.md. Three independent re-verifiers of the repair round each
# found the SAME small, non-mathematical gap: notes/problem15_discrete_hedging_rough_vol/
# attempt2_driftless_hedge_repair.md states, in two places (sec 2.2 and sec 2.4), that
# `p15_lib.compensated_dV_increments` was "verified to machine precision -- 4e-17 absolute --
# against a brute-force reconstruction of the scheme's own internal E_k[.]-removal" -- but no
# script anywhere in the committed codebase actually performs or prints this check. All three
# re-verifiers independently reconstructed the number themselves (each landing somewhere in
# 2.8e-17--5.6e-17) and confirmed the claim is substantively TRUE, just never backed by committed,
# runnable code -- the same "true-but-uncommitted-code" house-discipline violation this same
# problem already got dinged for once before (see problem 13's precedent, and item 4 of this same
# repair round, sec 4 of the note). This script closes it properly: an actual, runnable,
# independent brute-force check, with its own output committed to results/.
#
# WHAT compensated_dV_increments CLAIMS (p15_lib.py's own docstring, attempt2 sec 2.2): writing
# the discrete Volterra-sqrt increment as Delta V_k = D_k + A_k + M_k (D_k = deterministic
# drift-history increment, A_k = memory-reweighted ALREADY-REALIZED noise, both F_{t_k}-measurable,
# M_k = the single brand-new-noise (m=0) term), the function returns M_k via the closed-form
# shortcut M_k = K(dt) * nu * sqrt(V[k]) * dW[k], where K(dt) = Kvec[0] is the scheme's own FIRST
# kernel weight (the weight the left-point Euler/Volterra recursion always applies to the CURRENT
# step's diffusion contribution).
#
# BRUTE-FORCE METHOD USED HERE (the task's own "equivalent direct E_k[.]-removal reconstruction",
# in place of a literal, wastefully-repeated full path resimulation): for a REAL path (V, dW)
# produced by p15_lib.simulate_joint (the actual scheme under test), reconstruct, from scratch and
# WITHOUT calling compensated_dV_increments or p15_lib.kernel_weights anywhere, what V[j+1] WOULD
# have been had the single driving-noise increment dW[j] been zero -- i.e. re-derive the scheme's
# own convolution sum V'[j+1] = v0 + dt*(w . drift_hist[:j+1]) + (w . diff_hist_with_step_j_ZEROED)
# by hand (own locally-recomputed kernel weights, own locally-rebuilt drift_hist/diff_hist arrays
# from the real V and dW). Because V[0..j] cannot depend on dW[j] (dW[j] is only drawn to produce
# V[j+1]), this V'[j+1] is EXACTLY what a literal re-simulation with dW[j] zeroed out would give
# for that one step -- it is just computed without the wasted cost of re-running steps j+2..n_steps
# (whose values a literal resimulation would also need to produce but which nobody needs here). The
# brute-force reconstruction of M_k is then simply
#     M_bruteforce[j] := V[j+1] - V'[j+1] ,
# an entirely independent code path from compensated_dV_increments's one-line closed form: it never
# imports the K(dt)=Kvec[0] shortcut, never touches drift_hist/diff_hist bookkeeping from inside
# p15_lib, and recomputes the kernel weights itself from the model's own K(t) = t^{H-1/2}/Gamma(H+
# 1/2) definition rather than importing p15_lib.kernel_weights.
#
# Swept across H in {0.05, 0.25, 0.45} (spanning the H range used throughout this problem's other
# scripts, e.g. p15_moment_check.py's H_VALUES / p15_bias_reconciliation.py's H_VALUES) and across
# several n_steps values (16, 64, 256), same (kappa, theta, nu, T) convention as
# p15_h05_corollary_check.py / p15_bias_reconciliation.py, to check the machine-precision agreement
# holds regardless of how long the convolution sum being reconstructed is.

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import simulate_joint, compensated_dV_increments  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

KAPPA = 2.0
THETA = 0.04
B = KAPPA * THETA
NU = 0.25
V0 = THETA
T_HORIZON = 0.5
RHO = 0.0  # irrelevant here: only V and dW are used, the log-price leg L is never touched

H_VALUES = [0.05, 0.25, 0.45]
N_STEPS_VALUES = [16, 64, 256]
N_PATHS = 20000
SEED_BASE = 20260814


def bruteforce_compensated_leg(H, kappa, b, nu, v0, dt, n_steps, V, dW):
    """Independent, from-scratch reconstruction of M_k (see module docstring). Does NOT call
    compensated_dV_increments or p15_lib.kernel_weights anywhere -- the kernel weights, and the
    drift_hist/diff_hist bookkeeping, are both rebuilt here from scratch out of the REAL simulated
    (V, dW) path alone.

    V: (n_steps+1, n_paths) real path from simulate_joint.
    dW: (n_steps, n_paths), the SAME noise draw used to build V (via return_dW=True).

    Returns: M_bf, shape (n_steps, n_paths).
    """
    n_paths = V.shape[1]

    # Kernel weights, recomputed locally from the model's own K(t) = t^{H-1/2}/Gamma(H+1/2)
    # definition (NOT imported from p15_lib.kernel_weights): Kvec_indep[m-1] = K(m*dt).
    m = np.arange(1, n_steps + 1, dtype=np.float64)
    Kvec_indep = (m * dt) ** (H - 0.5) / math.gamma(H + 0.5)

    # drift_hist/diff_hist rebuilt from scratch out of the REAL (V, dW) path -- matches
    # simulate_joint's own internal convention (full-truncation clipping, Vj = max(V[j],0), no
    # theta_fn term -- simulate_joint never uses theta_fn) exactly, but via code that never reads
    # simulate_joint's internals: it is recomputed purely from the function's own I/O (V and dW).
    Vc = np.maximum(V[:-1], 0.0)                    # shape (n_steps, n_paths)
    drift_hist = b - kappa * Vc                      # shape (n_steps, n_paths)
    diff_hist = nu * np.sqrt(Vc) * dW                 # shape (n_steps, n_paths)

    M_bf = np.zeros((n_steps, n_paths))
    for j in range(n_steps):
        w = Kvec_indep[j::-1]                        # length j+1, w[i] = Kvec_indep[j-i]
        diff_hist_zeroed = diff_hist[:j + 1].copy()
        diff_hist_zeroed[j] = 0.0                     # zero OUT the single new-noise draw dW[j]
        V_prime_jplus1 = v0 + dt * (w @ drift_hist[:j + 1]) + (w @ diff_hist_zeroed)
        # V[0..j] cannot depend on dW[j] (only drawn to produce V[j+1]), so V_prime_jplus1 is
        # EXACTLY what a literal full resimulation with dW[j] zeroed would give for step j+1.
        M_bf[j] = V[j + 1] - V_prime_jplus1

    return M_bf


def run_one(H, n_steps, n_paths, seed):
    dt = T_HORIZON / n_steps
    rng = np.random.default_rng(seed)
    times, V, L, dW = simulate_joint(H, KAPPA, B, NU, RHO, V0, T_HORIZON, n_steps, n_paths, rng,
                                      return_dW=True)

    M_own = compensated_dV_increments(H, NU, dt, V, dW)
    M_bf = bruteforce_compensated_leg(H, KAPPA, B, NU, V0, dt, n_steps, V, dW)

    abs_diff = np.abs(M_own - M_bf)
    max_abs_diff = float(abs_diff.max())
    mean_abs_diff = float(abs_diff.mean())

    # relative diff, only over entries where M_own is not itself ~0 (avoids division blowups at
    # entries where V happens to be ~0, an uninformative denominator-near-zero artifact, not a
    # precision issue)
    denom = np.abs(M_own)
    mask = denom > 1e-12
    max_rel_diff = float((abs_diff[mask] / denom[mask]).max()) if mask.any() else float("nan")

    return {
        "H": H, "n_steps": n_steps, "n_paths": n_paths, "dt": dt,
        "max_abs_diff": max_abs_diff, "mean_abs_diff": mean_abs_diff,
        "max_rel_diff": max_rel_diff,
        "max_abs_M_own": float(denom.max()),
    }


if __name__ == "__main__":
    results = []
    global_max_abs_diff = 0.0

    for H in H_VALUES:
        for n_steps in N_STEPS_VALUES:
            seed = SEED_BASE + int(round(H * 1000)) * 100003 + n_steps
            res = run_one(H, n_steps, N_PATHS, seed)
            results.append(res)
            global_max_abs_diff = max(global_max_abs_diff, res["max_abs_diff"])
            print(f"H={H:.2f}  n_steps={n_steps:4d}  max_abs_diff={res['max_abs_diff']:.3e}  "
                  f"mean_abs_diff={res['mean_abs_diff']:.3e}  max_rel_diff={res['max_rel_diff']:.3e}")

    print(f"\nGlobal max |M_own - M_bruteforce)| across all H in {H_VALUES}, "
          f"n_steps in {N_STEPS_VALUES}, n_paths={N_PATHS}: {global_max_abs_diff:.3e}")
    print("(Previously-cited, uncommitted figure in attempt2_driftless_hedge_repair.md sec "
          "2.2/2.4: 4e-17 absolute; three independent re-verifiers' own reconstructions: "
          "2.8e-17--5.6e-17.)")

    out = {
        "description": "Brute-force machine-precision check of p15_lib.compensated_dV_increments "
                        "against an independent, from-scratch reconstruction of the scheme's own "
                        "E_k[.]-removal (see module docstring for the exact method). Closes the "
                        "last loose end flagged by all three re-verifiers of the attempt2 repair "
                        "round: the '4e-17 absolute' claim in attempt2_driftless_hedge_repair.md "
                        "sec 2.2/2.4 was true but had no committed, runnable script behind it.",
        "params": {"kappa": KAPPA, "theta": THETA, "nu": NU, "v0": V0, "T": T_HORIZON,
                   "rho": RHO, "H_values": H_VALUES, "n_steps_values": N_STEPS_VALUES,
                   "n_paths": N_PATHS, "seed_base": SEED_BASE},
        "per_case": results,
        "global_max_abs_diff": global_max_abs_diff,
        "previously_cited_uncommitted_figure_abs": 4e-17,
        "reverifiers_own_reconstructions_range_abs": [2.8e-17, 5.6e-17],
    }
    with open(os.path.join(RESULTS_DIR, "p15_compensation_precision_check_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved results/p15_compensation_precision_check_results.json")
