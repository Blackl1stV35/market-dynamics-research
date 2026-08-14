# Problem 15, REPAIR ROUND (attempt2 sec 3): reconciliation of Conjecture 4's true exponent
# under the CORRECTED (driftless) hedge, addressing repair item 2.
#
# Uses a smooth, DETERMINISTIC test function C(t,S,V) := practitioner Black-Scholes call price
# BS_call(S,K,T-t,vol=sqrt(V)) -- NOT claimed to be the true price of an option in the (RH)
# model (it ignores mean-reversion/vol-of-vol entirely), but a genuine C in C^{2,2,2} with
# non-degenerate Gamma_VV, used exactly the way Theorem 3's own derivation needs: ANY smooth C,
# not necessarily the note's primary frozen-kernel nested-MC price. This gives Delta analytically
# and Vega/Gamma_VV via tiny centered finite differences of a DETERMINISTIC function -- i.e.
# essentially ZERO Monte-Carlo noise in the GREEKS (only the underlying (S,V) path itself is
# simulated), letting n_outer be pushed far higher and n far past 32 at negligible extra cost,
# exactly per the task's own instruction to use "low-MC-noise pricers ... where practical,
# extended to n well beyond 32". FRESH discretization at every n throughout (item 3 -- no
# shared-fine-grid subsampling anywhere in this script).
#
# For BOTH hedge conventions (OLD: hedge_pnl = Delta*dS + Vega*(full dV); NEW: hedge_pnl =
# Delta*dS + Vega*M, M = p15_lib.compensated_dV_increments), reports across an H-sweep and an
# n-sweep: mean(eps_n) (verifier 2's growth check) and Var(eps_n), with log-log slope fits on
# both the FULL n-range and the LARGEST-n sub-window, compared against FOUR candidate exponents
# derived/discussed in attempt2 sec 3:
#   1-4H   (Theorem 3 / original Conjecture 4, the pure fluctuation-only rate -- PROVEN to survive
#           unchanged under the hedge fix, since the martingale-difference part d_i is IDENTICAL
#           under old and new hedge -- see attempt2 sec 2.3)
#   2-4H   (verifier 1's alternative: Var[Sigma m_i] under a "no covariance decay" / fully
#           persistent-bias regime)
#   1-2H   (this note's own new candidate: Var[Sigma (Vega_i * R_i)] under a Hypothesis-M-style
#           SHORT-RANGE covariance decay of R_i = D_i+A_i, the newly-exposed memory/drift-history
#           term under the corrected hedge -- see attempt2 sec 3.2)
#   2-2H   (this note's own new candidate: same object, under NO covariance decay / persistent
#           correlation, matching verifier 1's own empirical finding for a structurally similar
#           quantity)

import json
import math
import os
import sys

import numpy as np
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import simulate_joint, compensated_dV_increments  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

KAPPA = 2.0
THETA = 0.04
B = KAPPA * THETA
NU = 0.25
S0 = 100.0
K_STRIKE = 100.0
T_HORIZON = 0.5
RHO = -0.3

N_VALUES = [8, 16, 32, 64, 128, 256, 512]
N_OUTER = 30_000
H_VALUES = [0.02, 0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.49]
N_BOOTSTRAP = 600
SEED_BASE = 62026081


# --------------------------- practitioner-BS test function C(t,S,V) --------------------------

def bs_call(S, K, tau, vol):
    S = np.asarray(S, dtype=np.float64)
    vol = np.maximum(np.asarray(vol, dtype=np.float64), 1e-6)
    tau = np.maximum(np.asarray(tau, dtype=np.float64), 1e-12)
    d1 = (np.log(S / K) + 0.5 * vol ** 2 * tau) / (vol * np.sqrt(tau))
    d2 = d1 - vol * np.sqrt(tau)
    return S * norm.cdf(d1) - K * norm.cdf(d2)


def bs_delta(S, K, tau, vol):
    S = np.asarray(S, dtype=np.float64)
    vol = np.maximum(np.asarray(vol, dtype=np.float64), 1e-6)
    tau = np.maximum(np.asarray(tau, dtype=np.float64), 1e-12)
    d1 = (np.log(S / K) + 0.5 * vol ** 2 * tau) / (vol * np.sqrt(tau))
    return norm.cdf(d1)


def C_price_delta_vega(S, K, tau, V, h_v_rel=1e-3, h_v_floor=1e-7):
    """price, Delta (analytic), Vega (tiny centered finite difference, deterministic)."""
    V = np.asarray(V, dtype=np.float64)
    tau_arr = np.broadcast_to(np.asarray(tau, dtype=np.float64), V.shape)
    h = np.maximum(h_v_rel * V, h_v_floor)
    vol = np.sqrt(np.maximum(V, 0.0))
    price = bs_call(S, K, tau_arr, vol)
    delta = bs_delta(S, K, tau_arr, vol)
    vol_hi = np.sqrt(np.maximum(V + h, 0.0))
    vol_lo = np.sqrt(np.maximum(V - h, 0.0))
    price_hi = bs_call(S, K, tau_arr, vol_hi)
    price_lo = bs_call(S, K, tau_arr, vol_lo)
    vega = (price_hi - price_lo) / (2 * h)
    return price, delta, vega


def terminal_payoff(S):
    return np.maximum(S - K_STRIKE, 0.0)


# --------------------------------- fresh-per-n hedging sweep ----------------------------------

def run_one_n(H, n_steps, n_outer, seed):
    rng = np.random.default_rng(seed)
    v0_vec = np.full(n_outer, THETA)
    times, V, L, dW = simulate_joint(H, KAPPA, B, NU, RHO, v0_vec, T_HORIZON, n_steps, n_outer,
                                      rng, return_dW=True)
    S = S0 * np.exp(L)
    dt = T_HORIZON / n_steps
    M = compensated_dV_increments(H, NU, dt, V, dW)   # shape (n_steps, n_outer)

    Price = np.zeros((n_steps + 1, n_outer))
    Delta = np.zeros((n_steps, n_outer))
    Vega = np.zeros((n_steps, n_outer))
    for i in range(n_steps):
        tau = T_HORIZON - times[i]
        Price[i], Delta[i], Vega[i] = C_price_delta_vega(S[i], K_STRIKE, tau, V[i])
    Price[n_steps] = terminal_payoff(S[n_steps])

    dS = S[1:] - S[:-1]
    dV = V[1:] - V[:-1]
    dC = Price[1:] - Price[:-1]

    hedge_old = Delta * dS + Vega * dV
    hedge_new = Delta * dS + Vega * M

    eps_old = (dC - hedge_old).sum(axis=0)
    eps_new = (dC - hedge_new).sum(axis=0)
    return eps_old, eps_new


def slope_boot(per_n, n_values, n_boot, rng):
    log_n = np.log(np.array(n_values, dtype=float))

    def fit(idx):
        v = np.array([per_n[n][idx].var(ddof=1) for n in n_values])
        A = np.vstack([log_n, np.ones_like(log_n)]).T
        s, _ = np.linalg.lstsq(A, np.log(v), rcond=None)[0]
        return s

    n_outer = len(next(iter(per_n.values())))
    point = fit(np.arange(n_outer))
    boots = np.array([fit(rng.integers(0, n_outer, size=n_outer)) for _ in range(n_boot)])
    ci = np.percentile(boots, [2.5, 97.5])
    return float(point), [float(ci[0]), float(ci[1])]


if __name__ == "__main__":
    out = {"params": {"kappa": KAPPA, "theta": THETA, "nu": NU, "S0": S0, "K": K_STRIKE,
                       "T": T_HORIZON, "rho": RHO, "n_values": N_VALUES, "n_outer": N_OUTER,
                       "test_function": "practitioner BS_call(S,K,T-t,sqrt(V)) -- NOT the note's "
                                        "primary nested-MC frozen-kernel price"},
           "rows": []}

    for hi, H in enumerate(H_VALUES):
        per_n_old, per_n_new = {}, {}
        for ni, n in enumerate(N_VALUES):
            seed = SEED_BASE + 10007 * hi + 131 * ni
            eps_old, eps_new = run_one_n(H, n, N_OUTER, seed)
            per_n_old[n] = eps_old
            per_n_new[n] = eps_new

        rng = np.random.default_rng(5000 + hi)
        slope_old_full, ci_old_full = slope_boot(per_n_old, N_VALUES, N_BOOTSTRAP, rng)
        slope_new_full, ci_new_full = slope_boot(per_n_new, N_VALUES, N_BOOTSTRAP, rng)
        n_large = N_VALUES[-3:]
        slope_old_large, ci_old_large = slope_boot(per_n_old, n_large, N_BOOTSTRAP, rng)
        slope_new_large, ci_new_large = slope_boot(per_n_new, n_large, N_BOOTSTRAP, rng)

        pred_1m4H = 1 - 4 * H
        pred_2m4H = 2 - 4 * H
        pred_1m2H = 1 - 2 * H
        pred_2m2H = 2 - 2 * H

        mean_new_by_n = {str(n): float(per_n_new[n].mean()) for n in N_VALUES}
        mean_old_by_n = {str(n): float(per_n_old[n].mean()) for n in N_VALUES}
        var_new_by_n = {str(n): float(per_n_new[n].var(ddof=1)) for n in N_VALUES}
        var_old_by_n = {str(n): float(per_n_old[n].var(ddof=1)) for n in N_VALUES}

        print(f"=== H={H:.2f} ===  predicted: 1-4H={pred_1m4H:+.3f} 2-4H={pred_2m4H:+.3f} "
              f"1-2H={pred_1m2H:+.3f} 2-2H={pred_2m2H:+.3f}")
        print(f"  OLD hedge: slope[full]={slope_old_full:+.3f} CI={ci_old_full}  "
              f"slope[{n_large}]={slope_old_large:+.3f} CI={ci_old_large}")
        print(f"  NEW hedge: slope[full]={slope_new_full:+.3f} CI={ci_new_full}  "
              f"slope[{n_large}]={slope_new_large:+.3f} CI={ci_new_large}")
        print(f"  mean(eps_new) by n: {mean_new_by_n}")
        print(f"  mean(eps_old) by n: {mean_old_by_n}")

        out["rows"].append({
            "H": H,
            "predicted_1_minus_4H": pred_1m4H, "predicted_2_minus_4H": pred_2m4H,
            "predicted_1_minus_2H": pred_1m2H, "predicted_2_minus_2H": pred_2m2H,
            "mean_old_by_n": mean_old_by_n, "mean_new_by_n": mean_new_by_n,
            "var_old_by_n": var_old_by_n, "var_new_by_n": var_new_by_n,
            "slope_old_full": {"slope": slope_old_full, "ci95": ci_old_full},
            "slope_new_full": {"slope": slope_new_full, "ci95": ci_new_full},
            "slope_old_large_n": {"n_subset": n_large, "slope": slope_old_large, "ci95": ci_old_large},
            "slope_new_large_n": {"n_subset": n_large, "slope": slope_new_large, "ci95": ci_new_large},
        })
        with open(os.path.join(RESULTS_DIR, "p15_bias_reconciliation_results.json"), "w") as f:
            json.dump(out, f, indent=2)

    print("\nSaved results/p15_bias_reconciliation_results.json")
