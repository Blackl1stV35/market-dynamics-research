# Problem 15 -- main numerical experiment.
#
# REPAIR ROUND (attempt2 sec 2/3, superseding attempt1's design in two ways -- see
# notes/problem15_discrete_hedging_rough_vol/attempt2_driftless_hedge_repair.md for the full
# derivation and cross-references):
#
#   (1) hedge_pnl now uses the CORRECTED, driftless Vega leg: Delta*dS + Vega*M, M =
#       p15_lib.compensated_dV_increments -- NOT the full dV increment attempt1 used (which
#       three independent adversarial verifiers found leaves an uncancelled -kappa(theta-V)*
#       Vega*dt term per step that does not vanish as n->infinity; see attempt2 sec 2).
#   (2) FRESH, independent discretization at EVERY n (no more shared-fine-grid subsampling) --
#       verifier 1 found the two designs materially disagree at low H (up to 1.8x variance
#       ratio at H=0.05), and fresh-per-n is the design Proposition 1 itself validates (attempt2
#       sec 2.4 / item 3). This costs somewhat more compute (no reuse of Price/Delta/Vega across
#       n) but removes a genuine methodological confound.
#
# For each H in the sweep and a fixed rho: for each n in N_VALUES independently, simulate
# n_outer FRESH outer paths of (S_t, V_t) with n_steps=n, price+Delta+Vega a European call at
# every rebalancing point via the nested-MC pricer of p15_lib.price_call_nested
# (frozen/Markovian-restart approximation, that module's own docstring), compute the discrete
# hedging error epsilon_n under BOTH the old (buggy) and new (corrected) hedge on every outer
# path, its sample variance, and a bootstrap CI. Finally regress log(Var[epsilon_n]) on log(n)
# and bootstrap the slope, for the corrected hedge (the headline number) and, for reference/
# comparison, the old hedge too.

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import simulate_joint, price_call_nested, compensated_dV_increments  # noqa: E402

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

N_VALUES = [4, 8, 16, 32]
N_OUTER = 300
INNER_REPS = 2500
N_INNER_STEPS = 20

H_VALUES = [0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
RHO_MAIN = -0.3

N_BOOTSTRAP = 1000
RNG_SEED_BASE = 20260814


def run_one_n(H, rho, n, seed, n_outer=N_OUTER):
    """FRESH discretization at this specific n (item 3): simulate n_outer independent (S,V)
    paths with n_steps=n directly (no shared fine grid, no subsampling). Returns
    (eps_old, eps_new) -- the realized hedging error under the OLD (buggy, full-dV) and NEW
    (corrected, driftless-M) hedge, on the SAME simulated paths so the two are directly
    comparable path-by-path."""
    rng = np.random.default_rng(seed)
    v0_vec = np.full(n_outer, THETA)
    times, V_outer, L_outer, dW = simulate_joint(H, KAPPA, B, NU, rho, v0_vec, T_HORIZON,
                                                  n, n_outer, rng, return_dW=True)
    S_outer = S0 * np.exp(L_outer)
    dt = T_HORIZON / n
    M = compensated_dV_increments(H, NU, dt, V_outer, dW)   # shape (n, n_outer)

    Price = np.zeros((n, n_outer))
    Delta = np.zeros((n, n_outer))
    Vega = np.zeros((n, n_outer))
    for i in range(n):
        t_i = times[i]
        T_remain = T_HORIZON - t_i
        res = price_call_nested(H, KAPPA, B, NU, rho, S_outer[i], V_outer[i], T_remain,
                                 K_STRIKE, N_INNER_STEPS, INNER_REPS, rng)
        Price[i] = res["price"]
        Delta[i] = res["delta"]
        Vega[i] = res["vega"]
    Price_term = np.maximum(S_outer[n] - K_STRIKE, 0.0)

    dS = S_outer[1:] - S_outer[:-1]
    dV = V_outer[1:] - V_outer[:-1]
    Price_next = np.vstack([Price[1:], Price_term[None, :]])
    dC = Price_next - Price

    hedge_old = Delta * dS + Vega * dV
    hedge_new = Delta * dS + Vega * M

    eps_old = (dC - hedge_old).sum(axis=0)
    eps_new = (dC - hedge_new).sum(axis=0)
    return eps_old, eps_new


def run_one_H(H, rho, seed, n_outer=N_OUTER, verbose=True):
    """Runs run_one_n independently for every n in N_VALUES (fresh discretization each time --
    item 3), returning per_n_old, per_n_new dicts (n -> eps array)."""
    per_n_old, per_n_new = {}, {}
    for ni, n in enumerate(N_VALUES):
        eps_old, eps_new = run_one_n(H, rho, n, seed + 9973 * (ni + 1), n_outer=n_outer)
        per_n_old[n] = eps_old
        per_n_new[n] = eps_new
        if verbose:
            print(f"  H={H:.2f} n={n:3d}: mean(eps_new)={eps_new.mean():+.4f} "
                  f"var(eps_new)={eps_new.var(ddof=1):.5f}  |  mean(eps_old)={eps_old.mean():+.4f} "
                  f"var(eps_old)={eps_old.var(ddof=1):.5f}")
    return per_n_old, per_n_new


def bootstrap_slope(per_n, n_values, n_boot=N_BOOTSTRAP, rng=None):
    """per_n: dict n -> array of eps. n_outer may differ across n under the fresh-per-n design
    (they need not be paired path-by-path any more, unlike attempt1's shared-grid design), so
    each n is bootstrapped with its OWN index draws (never mixed across n)."""
    if rng is None:
        rng = np.random.default_rng(1)
    log_n = np.log(np.array(n_values, dtype=float))

    def slope_from_var(var_hat):
        A = np.vstack([log_n, np.ones_like(log_n)]).T
        slope, intercept = np.linalg.lstsq(A, np.log(var_hat), rcond=None)[0]
        return slope, intercept

    point_var = np.array([per_n[n].var(ddof=1) for n in n_values])
    point_slope, point_intercept = slope_from_var(point_var)

    boot_slopes = np.empty(n_boot)
    for b in range(n_boot):
        var_hat = np.array([
            per_n[n][rng.integers(0, len(per_n[n]), size=len(per_n[n]))].var(ddof=1)
            for n in n_values
        ])
        s, _ = slope_from_var(var_hat)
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
                   "T": T_HORIZON, "n_values": N_VALUES, "n_outer": N_OUTER,
                   "inner_reps": INNER_REPS, "n_inner_steps": N_INNER_STEPS, "rho": RHO_MAIN,
                   "design": "fresh independent discretization at every n (item 3); hedge_pnl "
                             "corrected per attempt2 sec 2 (compensated_dV_increments)"},
        "by_H": [],
    }
    for hi, H in enumerate(H_VALUES):
        print(f"=== H={H} (rho={RHO_MAIN}) ===")
        seed = RNG_SEED_BASE + hi
        per_n_old, per_n_new = run_one_H(H, RHO_MAIN, seed)
        slope_new = bootstrap_slope(per_n_new, N_VALUES, rng=np.random.default_rng(500 + hi))
        slope_old = bootstrap_slope(per_n_old, N_VALUES, rng=np.random.default_rng(900 + hi))
        predicted = 1 - 4 * H
        print(f"  --> NEW-hedge log-log slope = {slope_new['point_slope']:.3f}  "
              f"95% CI = [{slope_new['bootstrap_ci_95'][0]:.3f}, "
              f"{slope_new['bootstrap_ci_95'][1]:.3f}]  predicted (1-4H) = {predicted:.3f}   "
              f"[OLD-hedge slope = {slope_old['point_slope']:.3f}, for reference]")
        out["by_H"].append({
            "H": H, "seed": seed,
            "predicted_slope_1_minus_4H": predicted,
            "var_new_by_n": {str(n): float(per_n_new[n].var(ddof=1)) for n in N_VALUES},
            "mean_new_by_n": {str(n): float(per_n_new[n].mean()) for n in N_VALUES},
            "var_old_by_n": {str(n): float(per_n_old[n].var(ddof=1)) for n in N_VALUES},
            "mean_old_by_n": {str(n): float(per_n_old[n].mean()) for n in N_VALUES},
            "slope_fit_new_hedge": slope_new,
            "slope_fit_old_hedge_reference": slope_old,
        })
        with open(os.path.join(RESULTS_DIR, "p15_hedging_sweep_results.json"), "w") as f:
            json.dump(out, f, indent=2)

    print("Saved results/p15_hedging_sweep_results.json")
