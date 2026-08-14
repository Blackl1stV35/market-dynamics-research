# Problem 15, self-check Part B: sanity-check the nested-MC option pricer BEFORE trusting it
# inside the hedging simulation.
#
# (1) Degenerate-limit check: H=0.5 (ordinary Heston kernel, K=1) with nu -> 0 (vol-of-vol
#     essentially switched off) makes V_t deterministic, V_t = theta + (v0-theta)exp(-kappa t)
#     (theta=b/kappa), so the model degenerates to Black-Scholes with the time-averaged
#     variance sigma_eff^2 = (1/T) int_0^T V_t dt. Compare the nested-MC price/delta/vega
#     against the closed-form BS price/delta/vega at that effective vol.
# (2) Monotonicity / arbitrage-sanity: price non-decreasing in S, Delta in [0,1], Vega >= 0,
#     across a small grid of (S,V) sites and H values actually used by the hedging sweep.
# (3) Gamma_VV: report it (finite, stable under an inner-step refinement) at a representative
#     site, for both the H=0.5 classical case and a genuinely rough H, since attempt1.md's
#     derivation needs Gamma_VV to be well-defined (even though the hedge itself never TRADES
#     Gamma_VV -- only Delta and Vega are hedged; Gamma_VV enters only the error analysis).

import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p15_lib import price_call_nested, bs_call_price  # noqa: E402

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

KAPPA = 2.0
THETA = 0.04
B = KAPPA * THETA
S0 = 100.0
K = 100.0
INNER_REPS = 20_000


def effective_bs_vol(kappa, theta, v0, T):
    if kappa == 0:
        return math.sqrt(v0)
    integral = theta * T + (v0 - theta) * (1 - math.exp(-kappa * T)) / kappa
    return math.sqrt(max(integral, 0.0) / T)


def part1_degenerate_limit():
    out = []
    for T_remain in [0.1, 0.3, 0.5]:
        for v0 in [0.03, 0.04, 0.06]:
            rng = np.random.default_rng(42)
            res = price_call_nested(0.5, KAPPA, B, nu := 1e-4, rho=-0.3,
                                     S_arr=np.array([S0]), V_arr=np.array([v0]),
                                     T_remain=T_remain, K=K, n_inner_steps=40,
                                     inner_reps=200_000, rng=rng)
            vol_eff = effective_bs_vol(KAPPA, THETA, v0, T_remain)
            bs_price = float(bs_call_price(S0, K, T_remain, vol_eff))
            # BS delta/vega closed form for cross-check too
            from scipy.stats import norm
            d1 = (math.log(S0 / K) + 0.5 * vol_eff ** 2 * T_remain) / (vol_eff * math.sqrt(T_remain))
            bs_delta = float(norm.cdf(d1))
            row = {
                "T_remain": T_remain, "v0": v0, "vol_eff": vol_eff,
                "mc_price": float(res["price"][0]), "bs_price": bs_price,
                "price_rel_err": abs(res["price"][0] - bs_price) / bs_price,
                "mc_delta": float(res["delta"][0]), "bs_delta": bs_delta,
                "delta_abs_err": abs(res["delta"][0] - bs_delta),
            }
            out.append(row)
            print(f"T={T_remain} v0={v0}: MC price={row['mc_price']:.4f} BS={bs_price:.4f} "
                  f"relerr={row['price_rel_err']*100:.2f}%  MC delta={row['mc_delta']:.4f} "
                  f"BS delta={bs_delta:.4f}")
    return out


def part2_monotonicity(H_values):
    out = []
    for H in H_values:
        rng = np.random.default_rng(7)
        S_grid = np.array([90.0, 95.0, 100.0, 105.0, 110.0])
        res = price_call_nested(H, KAPPA, B, 0.25, rho=-0.3, S_arr=S_grid,
                                 V_arr=np.full_like(S_grid, 0.04), T_remain=0.25, K=K,
                                 n_inner_steps=20, inner_reps=INNER_REPS, rng=rng)
        price_monotone = bool(np.all(np.diff(res["price"]) >= -1e-9))
        delta_in_range = bool(np.all((res["delta"] > -0.05) & (res["delta"] < 1.05)))

        rng2 = np.random.default_rng(8)
        V_grid = np.array([0.01, 0.02, 0.04, 0.08, 0.16])
        res2 = price_call_nested(H, KAPPA, B, 0.25, rho=-0.3, S_arr=np.full_like(V_grid, S0),
                                  V_arr=V_grid, T_remain=0.25, K=K, n_inner_steps=20,
                                  inner_reps=INNER_REPS, rng=rng2)
        vega_mostly_nonneg = float(np.mean(res2["vega"] >= -1e-3))

        row = {"H": H, "price_by_S": res["price"].tolist(), "delta_by_S": res["delta"].tolist(),
               "price_monotone_in_S": price_monotone, "delta_in_[0,1]ish": delta_in_range,
               "price_by_V": res2["price"].tolist(), "vega_by_V": res2["vega"].tolist(),
               "frac_vega_nonneg": vega_mostly_nonneg}
        out.append(row)
        print(f"H={H}: price monotone in S = {price_monotone}, delta in-range = {delta_in_range}, "
              f"frac(vega>=0) = {vega_mostly_nonneg:.2f}")
    return out


def part3_gamma_vv(H_values):
    out = []
    for H in H_values:
        for n_inner in [20, 40]:
            rng = np.random.default_rng(99)
            res = price_call_nested(H, KAPPA, B, 0.25, rho=-0.3, S_arr=np.array([S0]),
                                     V_arr=np.array([0.04]), T_remain=0.25, K=K,
                                     n_inner_steps=n_inner, inner_reps=INNER_REPS, rng=rng,
                                     compute_gamma_vv=True)
            out.append({"H": H, "n_inner_steps": n_inner, "price": float(res["price"][0]),
                        "vega": float(res["vega"][0]), "gamma_vv": float(res["gamma_vv"][0])})
            print(f"H={H} n_inner={n_inner}: price={res['price'][0]:.4f} vega={res['vega'][0]:.4f} "
                  f"gamma_vv={res['gamma_vv'][0]:.4f}")
    return out


if __name__ == "__main__":
    print("=== Part 1: degenerate limit (H=0.5, nu->0) vs Black-Scholes ===")
    p1 = part1_degenerate_limit()
    print("\n=== Part 2: monotonicity / sanity across H ===")
    p2 = part2_monotonicity([0.1, 0.2, 0.3, 0.5])
    print("\n=== Part 3: Gamma_VV finiteness / stability under inner-step refinement ===")
    p3 = part3_gamma_vv([0.15, 0.5])

    with open(os.path.join(RESULTS_DIR, "p15_pricer_sanity_results.json"), "w") as f:
        json.dump({"degenerate_limit": p1, "monotonicity": p2, "gamma_vv": p3}, f, indent=2)
    print("\nSaved results/p15_pricer_sanity_results.json")
