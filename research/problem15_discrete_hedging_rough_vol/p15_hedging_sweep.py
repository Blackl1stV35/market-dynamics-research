# Problem 15 -- main numerical experiment.
#
# For each H in a sweep spanning [0.05, 0.45] (plus H=0.5 as the classical sanity check) and a
# fixed rho (the H x n headline sweep; a separate, smaller rho x H check lives in
# p15_rho_check.py): simulate n_outer outer paths of (S_t, V_t) on a single FINE time grid
# (n_max rebalancing slots), price+Delta+Vega a European call at every fine-grid point via the
# nested-MC pricer of p15_lib.price_call_nested (frozen/Markovian-restart approximation, see
# that module's docstring), then for each coarser n in {4,8,16,32} (n | n_max, so every n-grid
# is a genuine subsample of the SAME underlying path -- a common-random-numbers /
# Richardson-refinement design, not independently-discretized paths at each n) compute the
# discrete Delta+Vega hedging error epsilon_n on every outer path, its sample variance across
# outer paths, and a bootstrap CI (resampling outer-path indices, respecting the shared-path
# structure across n). Finally regress log(Var[epsilon_n]) on log(n) and bootstrap the slope.
#
# Compute budget (see attempt1.md sec 4 for the full accounting): n_max=32 grid points, one
# nested-MC call (3 CRN sub-batches) per point per H -- NOT one per (H, n) pair, since the n=4,
# 8, 16 grids all reuse a strict subset of the n=32 grid's own precomputed Price/Delta/Vega.

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import simulate_joint, price_call_nested  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

# ---- model / contract parameters (shared across the whole sweep) ----
KAPPA = 2.0
THETA = 0.04          # long-run mean variance; v0 = THETA (start at stationarity, no
B = KAPPA * THETA     # transient drift dominating the small-Delta_t signal we are measuring)
NU = 0.25
S0 = 100.0
K_STRIKE = 100.0
T_HORIZON = 0.5

N_MAX = 32
N_VALUES = [4, 8, 16, 32]
N_OUTER = 300
INNER_REPS = 2500
N_INNER_STEPS = 20

H_VALUES = [0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
RHO_MAIN = -0.3

N_BOOTSTRAP = 1000
RNG_SEED_BASE = 20260814


def run_one_H(H, rho, seed, n_outer=N_OUTER, verbose=True):
    rng = np.random.default_rng(seed)

    # 1. outer path, fine grid (n_max steps), n_outer paths
    v0_vec = np.full(n_outer, THETA)
    times, V_outer, L_outer = simulate_joint(H, KAPPA, B, NU, rho, v0_vec, T_HORIZON,
                                              N_MAX, n_outer, rng)
    S_outer = S0 * np.exp(L_outer)   # shape (N_MAX+1, n_outer)

    # 2. nested-MC Price/Delta/Vega at every fine-grid point i=0..N_MAX-1 (NOT at i=N_MAX,
    #    the terminal payoff is used directly there)
    Price = np.zeros((N_MAX, n_outer))
    Delta = np.zeros((N_MAX, n_outer))
    Vega = np.zeros((N_MAX, n_outer))
    for i in range(N_MAX):
        t_i = times[i]
        T_remain = T_HORIZON - t_i
        res = price_call_nested(H, KAPPA, B, NU, rho, S_outer[i], V_outer[i], T_remain,
                                 K_STRIKE, N_INNER_STEPS, INNER_REPS, rng)
        Price[i] = res["price"]
        Delta[i] = res["delta"]
        Vega[i] = res["vega"]
    Price_term = np.maximum(S_outer[N_MAX] - K_STRIKE, 0.0)  # payoff at maturity

    # 3. for each n, build epsilon_n across all outer paths from the shared fine grid
    per_n = {}
    for n in N_VALUES:
        stride = N_MAX // n
        idx = np.arange(0, N_MAX + 1, stride)  # length n+1, idx[-1] = N_MAX
        assert len(idx) == n + 1
        eps = np.zeros(n_outer)
        for k in range(n):
            i0, i1 = idx[k], idx[k + 1]
            S0_k, S1_k = S_outer[i0], S_outer[i1]
            V0_k, V1_k = V_outer[i0], V_outer[i1]
            Price0_k = Price[i0]
            Price1_k = Price[i1] if i1 < N_MAX else Price_term
            hedge_pnl = Delta[i0] * (S1_k - S0_k) + Vega[i0] * (V1_k - V0_k)
            eps += (Price1_k - Price0_k) - hedge_pnl
        per_n[n] = eps

    if verbose:
        for n in N_VALUES:
            e = per_n[n]
            print(f"  H={H:.2f} n={n:3d}: mean(eps)={e.mean():+.4f} sd(eps)={e.std(ddof=1):.4f} "
                  f"Var={e.var(ddof=1):.5f}")

    return per_n


def bootstrap_slope(per_n, n_values, n_boot=N_BOOTSTRAP, rng=None):
    """per_n: dict n -> array of eps (same outer-path index across n). Returns point estimate
    of (slope, intercept) from the actual sample, plus a bootstrap distribution of slopes
    (resampling outer-path indices WITH the same resample applied across every n, respecting
    the shared-path/common-random-numbers structure)."""
    if rng is None:
        rng = np.random.default_rng(1)
    n_outer = len(next(iter(per_n.values())))
    log_n = np.log(np.array(n_values, dtype=float))

    def slope_from_indices(idx):
        var_hat = np.array([per_n[n][idx].var(ddof=1) for n in n_values])
        A = np.vstack([log_n, np.ones_like(log_n)]).T
        slope, intercept = np.linalg.lstsq(A, np.log(var_hat), rcond=None)[0]
        return slope, intercept, var_hat

    point_slope, point_intercept, point_var = slope_from_indices(np.arange(n_outer))

    boot_slopes = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n_outer, size=n_outer)
        s, _, _ = slope_from_indices(idx)
        boot_slopes[b] = s

    ci_lo, ci_hi = np.percentile(boot_slopes, [2.5, 97.5])
    return {
        "point_slope": float(point_slope),
        "point_intercept": float(point_intercept),
        "point_var_by_n": point_var.tolist(),
        "bootstrap_ci_95": [float(ci_lo), float(ci_hi)],
        "bootstrap_se": float(boot_slopes.std(ddof=1)),
        "bootstrap_slopes_mean": float(boot_slopes.mean()),
    }


if __name__ == "__main__":
    out = {
        "params": {"kappa": KAPPA, "theta": THETA, "b": B, "nu": NU, "S0": S0, "K": K_STRIKE,
                   "T": T_HORIZON, "n_max": N_MAX, "n_values": N_VALUES, "n_outer": N_OUTER,
                   "inner_reps": INNER_REPS, "n_inner_steps": N_INNER_STEPS, "rho": RHO_MAIN},
        "by_H": [],
    }
    for hi, H in enumerate(H_VALUES):
        print(f"=== H={H} (rho={RHO_MAIN}) ===")
        seed = RNG_SEED_BASE + hi
        per_n = run_one_H(H, RHO_MAIN, seed)
        slope_res = bootstrap_slope(per_n, N_VALUES, rng=np.random.default_rng(500 + hi))
        predicted = 1 - 4 * H
        print(f"  --> log-log slope = {slope_res['point_slope']:.3f}  "
              f"95% CI = [{slope_res['bootstrap_ci_95'][0]:.3f}, "
              f"{slope_res['bootstrap_ci_95'][1]:.3f}]  predicted (1-4H) = {predicted:.3f}")
        out["by_H"].append({
            "H": H, "seed": seed,
            "predicted_slope_1_minus_4H": predicted,
            "var_by_n": {str(n): float(per_n[n].var(ddof=1)) for n in N_VALUES},
            "mean_by_n": {str(n): float(per_n[n].mean()) for n in N_VALUES},
            "sample_eps_by_n": {str(n): per_n[n].tolist() for n in N_VALUES},
            "slope_fit": slope_res,
        })
        with open(os.path.join(RESULTS_DIR, "p15_hedging_sweep_results.json"), "w") as f:
            json.dump(out, f, indent=2)

    print("Saved results/p15_hedging_sweep_results.json")
