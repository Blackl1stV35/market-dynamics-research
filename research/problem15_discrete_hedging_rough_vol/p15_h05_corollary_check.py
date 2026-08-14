# Problem 15, REPAIR ROUND (attempt2 sec 2/4.1): DECISIVE, essentially-zero-Monte-Carlo-noise
# check of Corollary 1.1' (the corrected driftless-hedge H=0.5 self-consistency requirement).
#
# At H=0.5, (RH) collapses exactly to ordinary Heston (K(t)=1), so p15_heston_exact.py's
# closed-form pricer gives EXACT Price/Delta/Vega (no nested-MC noise anywhere). This isolates
# the hedge-CONSTRUCTION question (old buggy hedge vs corrected driftless hedge) from every
# other numerical confound attempt1.md sec 5.3.1 struggled to disentangle (nested-MC
# Greek-estimation noise, aggregation-vs-fresh-discretization, subdominant classical Gamma).
#
# Reports, for BOTH hedge conventions, at every n:
#   OLD (attempt1's bug):     hedge_pnl = Delta*dS + Vega*(FULL dV)
#   NEW (corrected):          hedge_pnl = Delta*dS + Vega*(dV - kappa*(theta-V)*dt)
#                                        = Delta*dS + Vega*M   (M = compensated_dV_increments,
#                                          which at H=0.5 reduces EXACTLY to nu*sqrt(V)*dW,
#                                          i.e. dV - kappa(theta-V)dt -- see p15_lib.py docstring)
# mean(eps_n), var(eps_n), and the log-log slope of var(eps_n) vs n, with bootstrap CIs, and the
# explicit uncancelled-drift bias term B_n := sum[-kappa(theta-V_i)*Vega_i*dt_i] (verifier 3's
# own diagnostic quantity) to check eps_n[OLD] - eps_n[NEW] == B_n as a pure algebraic identity.
# This identity holds to machine precision (~1e-14) for n>=128, but shows a real, DIAGNOSED,
# shrinking-with-n residual at n<128: the simulator below applies full-truncation clipping
# (Vk=max(V[k],0)) when building V[k+1], but B_n's drift term and eps_n[OLD]-eps_n[NEW] compare
# against the RAW (unclipped) V[k+1]-V[k] -- whenever a path transiently dips below 0 (only
# possible at large dt / small n; the Feller condition 2*kappa*theta=0.16>=nu^2=0.0625 holds here,
# so this is rare and dt-vanishing, not dt=0-impossible under discrete Euler), the two differ by
# exactly max(V[k],0)-V[k]. This is an artifact of THIS diagnostic's own simplified simulator, not
# of compensated_dV_increments itself (validated separately, to 4e-17, against p15_lib.py's own
# internal bookkeeping -- see attempt2 sec 2.2), and does not affect the headline eps_old/eps_new
# slope numbers, which use the realized, self-consistent hedge P&Ls directly.

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_heston_exact import heston_price_delta_vega_batch, heston_price_batch  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

KAPPA = 2.0
THETA = 0.04
NU = 0.25
S0 = 100.0
K_STRIKE = 100.0
T_HORIZON = 0.5
RHO = -0.3

N_VALUES = [8, 16, 32, 64, 128, 256, 512]
N_OUTER = 4000
SEED = 271828


def simulate_outer_path(n_steps, n_paths, rng):
    """Ordinary (H=0.5) Heston SDE, Euler scheme -- exactly what (RH) reduces to at H=0.5, per
    Corollary 1.1. FRESH discretization (this script only ever runs ONE n_steps value per call,
    matching the fresh-per-n design item 3 of the repair mandates throughout)."""
    dt = T_HORIZON / n_steps
    sqdt = math.sqrt(dt)
    V = np.empty((n_steps + 1, n_paths))
    L = np.zeros((n_steps + 1, n_paths))
    V[0] = THETA
    dW = rng.standard_normal((n_steps, n_paths)) * sqdt
    dWperp = rng.standard_normal((n_steps, n_paths)) * sqdt
    dB = RHO * dW + math.sqrt(1 - RHO ** 2) * dWperp
    for k in range(n_steps):
        Vk = np.maximum(V[k], 0.0)
        sqrtVk = np.sqrt(Vk)
        V[k + 1] = Vk + KAPPA * (THETA - Vk) * dt + NU * sqrtVk * dW[k]
        L[k + 1] = L[k] + sqrtVk * dB[k] - 0.5 * Vk * dt
    return V, L, dW


def run_one_n(n_steps, n_outer, seed):
    """FRESH discretization at this specific n_steps (item 3's design), corrected AND old hedge
    computed side by side from the SAME simulated path. Price/Delta/Vega computed ONCE per
    rebalancing index i=0..n_steps-1 (not twice, as an i vs i+1 pair would) -- Price[i+1] for
    step i is exactly Price[i] for step i+1, reused directly; only the terminal payoff at
    i=n_steps needs no pricer call at all."""
    rng = np.random.default_rng(seed + 97 * n_steps)
    V, L, dW = simulate_outer_path(n_steps, n_outer, rng)
    S = S0 * np.exp(L)
    dt = T_HORIZON / n_steps

    Price = np.zeros((n_steps + 1, n_outer))
    Delta = np.zeros((n_steps, n_outer))
    Vega = np.zeros((n_steps, n_outer))
    for i in range(n_steps):
        T_remain = T_HORIZON - i * dt
        Price[i], Delta[i], Vega[i] = heston_price_delta_vega_batch(
            S[i], V[i], T_remain, K_STRIKE, KAPPA, THETA, NU, RHO)
    Price[n_steps] = np.maximum(S[n_steps] - K_STRIKE, 0.0)  # terminal payoff, no pricer call

    dS = S[1:] - S[:-1]                 # shape (n_steps, n_outer)
    dV = V[1:] - V[:-1]
    V_clip = np.maximum(V[:-1], 0.0)    # simulate_outer_path's OWN full-truncation convention
    # (Vk = np.maximum(V[k],0.0) is what the recursion actually uses for BOTH the drift and
    # diffusion terms -- V[k+1]-V[k] only equals kappa(theta-Vk_clip)dt + M exactly if the SAME
    # clipped Vk is used here too; using raw (unclipped) V[:-1] would silently break the
    # eps_old-eps_new==bias_B identity below whenever a path dips below 0, which the Euler
    # scheme (unlike p13_lib's simulator) does not prevent from happening transiently)
    M = NU * np.sqrt(V_clip) * dW                              # compensated increment at H=0.5
    b_step = -KAPPA * (THETA - V_clip) * Vega * dt              # verifier 3's diagnosed term

    hedge_old = Delta * dS + Vega * dV
    hedge_new = Delta * dS + Vega * M
    dC = Price[1:] - Price[:-1]

    eps_old = (dC - hedge_old).sum(axis=0)
    eps_new = (dC - hedge_new).sum(axis=0)
    bias_B = b_step.sum(axis=0)

    return eps_old, eps_new, bias_B


def slope_and_boot(var_by_n, n_values, n_boot, rng):
    """var_by_n: dict n -> array of per-path eps (NOT variances) so we can bootstrap properly."""
    log_n = np.log(np.array(n_values, dtype=float))

    def fit(idx):
        v = np.array([var_by_n[n][idx].var(ddof=1) for n in n_values])
        A = np.vstack([log_n, np.ones_like(log_n)]).T
        s, _ = np.linalg.lstsq(A, np.log(v), rcond=None)[0]
        return s

    n_outer = len(next(iter(var_by_n.values())))
    point = fit(np.arange(n_outer))
    boots = np.array([fit(rng.integers(0, n_outer, size=n_outer)) for _ in range(n_boot)])
    ci = np.percentile(boots, [2.5, 97.5])
    return float(point), [float(ci[0]), float(ci[1])]


if __name__ == "__main__":
    per_n_old, per_n_new, per_n_bias = {}, {}, {}
    max_identity_violation = 0.0

    for n in N_VALUES:
        eps_old, eps_new, bias_B = run_one_n(n, N_OUTER, SEED)
        per_n_old[n] = eps_old
        per_n_new[n] = eps_new
        per_n_bias[n] = bias_B
        # exact algebraic identity: eps_old - eps_new == bias_B  (hedge_new - hedge_old =
        # vega*(M-dV) = -vega*(dV-M) = -vega*R = bias_B by construction at H=0.5, R=D_i exactly)
        identity_resid = np.max(np.abs((eps_old - eps_new) - bias_B))
        max_identity_violation = max(max_identity_violation, identity_resid)
        print(f"n={n:4d}: mean(eps_old)={eps_old.mean():+.6f} mean(eps_new)={eps_new.mean():+.6f} "
              f"mean(bias_B)={bias_B.mean():+.6f}  var(eps_old)={eps_old.var(ddof=1):.6f} "
              f"var(eps_new)={eps_new.var(ddof=1):.8f}  var(bias_B)={bias_B.var(ddof=1):.6f}  "
              f"identity_resid={identity_resid:.2e}")

    rng = np.random.default_rng(1)
    slope_old_full, ci_old_full = slope_and_boot(per_n_old, N_VALUES, 1000, rng)
    slope_new_full, ci_new_full = slope_and_boot(per_n_new, N_VALUES, 1000, rng)
    slope_old_large, ci_old_large = slope_and_boot(per_n_old, [128, 256, 512], 1000, rng)
    slope_new_large, ci_new_large = slope_and_boot(per_n_new, [128, 256, 512], 1000, rng)
    slope_bias_full, ci_bias_full = slope_and_boot(per_n_bias, N_VALUES, 1000, rng)
    slope_bias_large, ci_bias_large = slope_and_boot(per_n_bias, [128, 256, 512], 1000, rng)

    print(f"\nSlope Var[eps_OLD] vs n, full range {N_VALUES}: {slope_old_full:.4f} CI={ci_old_full}"
          f"  (predicted -1 if hedge were correct)")
    print(f"Slope Var[eps_NEW] vs n, full range {N_VALUES}: {slope_new_full:.4f} CI={ci_new_full}"
          f"  (predicted -1, corrected hedge)")
    print(f"Slope Var[eps_OLD] vs n, n in [128,256,512]: {slope_old_large:.4f} CI={ci_old_large}")
    print(f"Slope Var[eps_NEW] vs n, n in [128,256,512]: {slope_new_large:.4f} CI={ci_new_large}")
    print(f"Slope Var[bias_B]  vs n, full range: {slope_bias_full:.4f} CI={ci_bias_full}"
          f"  (predicted ~0: bias_B converges to a fixed r.v. as n->inf, a genuine floor)")
    print(f"Slope Var[bias_B]  vs n, n in [128,256,512]: {slope_bias_large:.4f} CI={ci_bias_large}")
    print(f"\nMax |((eps_old-eps_new) - bias_B)| across all n, all paths: {max_identity_violation:.3e}"
          f"  (should be ~0: exact algebraic identity, not a numerical fit)")

    frac_var_from_bias_at_512 = float(per_n_bias[512].var(ddof=1) / per_n_old[512].var(ddof=1))
    print(f"Fraction of OLD hedge's Var[eps_512] explained by Var[bias_B] alone: "
          f"{frac_var_from_bias_at_512 * 100:.1f}%")

    out = {
        "params": {"kappa": KAPPA, "theta": THETA, "nu": NU, "S0": S0, "K": K_STRIKE,
                   "T": T_HORIZON, "rho": RHO, "n_values": N_VALUES, "n_outer": N_OUTER,
                   "seed": SEED, "pricer": "closed-form Heston characteristic function "
                   "(p15_heston_exact.py), essentially zero Monte-Carlo noise"},
        "var_mean_by_n": {
            str(n): {
                "mean_eps_old": float(per_n_old[n].mean()), "mean_eps_new": float(per_n_new[n].mean()),
                "mean_bias_B": float(per_n_bias[n].mean()),
                "var_eps_old": float(per_n_old[n].var(ddof=1)),
                "var_eps_new": float(per_n_new[n].var(ddof=1)),
                "var_bias_B": float(per_n_bias[n].var(ddof=1)),
            } for n in N_VALUES},
        "slope_eps_old_full_range": {"slope": slope_old_full, "ci95": ci_old_full},
        "slope_eps_new_full_range": {"slope": slope_new_full, "ci95": ci_new_full},
        "slope_eps_old_n_128_256_512": {"slope": slope_old_large, "ci95": ci_old_large},
        "slope_eps_new_n_128_256_512": {"slope": slope_new_large, "ci95": ci_new_large},
        "slope_bias_B_full_range": {"slope": slope_bias_full, "ci95": ci_bias_full},
        "slope_bias_B_n_128_256_512": {"slope": slope_bias_large, "ci95": ci_bias_large},
        "max_identity_violation_eps_old_minus_eps_new_minus_biasB": max_identity_violation,
        "frac_var_eps512_old_explained_by_bias_B": frac_var_from_bias_at_512,
    }
    with open(os.path.join(RESULTS_DIR, "p15_h05_corollary_check_results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved results/p15_h05_corollary_check_results.json")
