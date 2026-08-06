"""
V3 of the Lemma-1 verification: DIRECT Monte-Carlo of the traded OU process.

This check uses none of the analytics.  The OU is stepped with its EXACT Gaussian
transition (no Euler drift error), monitored on a grid of spacing dt; the only remaining
discretisation error is the classical discrete-monitoring bias (a barrier monitored
discretely is effectively further away).  The Broadie-Glasserman-Kou (1997) continuity
correction says the effective barrier is displaced OUTWARD by

        beta_BGK * sigma_loc * sqrt(dt),   beta_BGK = -zeta(1/2)/sqrt(2pi) = 0.5826,

with sigma_loc = sqrt(2) here.  We therefore compare the MC mean cycle time against the
Lemma-1 closed form evaluated at the WIDENED thresholds
        alpha_eff = alpha + d,  beta_eff = beta - d,   d = 0.5826*sqrt(2*dt),
and separately show the raw residual shrinking like sqrt(dt).
"""
import json
import os
import numpy as np

from op1_core import expected_cycle_time, Phi_ab

BGK = 0.5825971579
SQ2 = np.sqrt(2.0)


def mc_first_passage(y0, target, downward, n_paths, dt, rng, max_time=400.0):
    """E_{y0}[T_target] for dY = -Y dt + sqrt(2) dB, exact transition, grid monitoring."""
    a = np.exp(-dt)
    sd = np.sqrt(1.0 - a * a)          # stationary var = 1 for dY=-Ydt+sqrt2 dB
    y = np.full(n_paths, float(y0))
    hit_t = np.full(n_paths, np.nan)
    alive = np.ones(n_paths, dtype=bool)
    step, max_steps = 0, int(max_time / dt)
    while alive.any() and step < max_steps:
        na = int(alive.sum())
        ya = y[alive] * a + sd * rng.standard_normal(na)
        y[alive] = ya
        step += 1
        newly = (ya <= target) if downward else (ya >= target)
        if newly.any():
            idx = np.flatnonzero(alive)[newly]
            hit_t[idx] = step * dt
            alive[idx] = False
    n_cens = int(alive.sum())
    if n_cens:
        hit_t[alive] = max_steps * dt
    return float(np.nanmean(hit_t)), float(np.nanstd(hit_t, ddof=1) / np.sqrt(n_paths)), n_cens


def cycle_mc(alpha, beta, n_paths, dt, rng):
    d1, se1, n1 = mc_first_passage(alpha, beta, True, n_paths, dt, rng)
    d2, se2, n2 = mc_first_passage(beta, alpha, False, n_paths, dt, rng)
    return d1 + d2, float(np.hypot(se1, se2)), n1 + n2


if __name__ == "__main__":
    rng = np.random.default_rng(20260806)
    out = []
    print("V3  direct MC of the traded OU  (exact transition, grid-monitored barriers)")
    print(f"{'alpha':>6} {'beta':>6} {'dt':>8} {'MC E[T]':>9} {'+-se':>7} {'closed':>9} "
          f"{'raw err':>8} {'BGK-corr':>9} {'err vs BGK':>10} {'c':>5} {'MC rate':>9} "
          f"{'closed rate':>11}")
    for alpha, beta, c in [(1.0, -1.0, 0.30), (1.5, 0.30, 0.50), (0.8, -1.6, 0.40)]:
        for dt in (4e-3, 1e-3, 2.5e-4):
            m, se, ncens = cycle_mc(alpha, beta, 20000, dt, rng)
            cf = float(expected_cycle_time(alpha, beta))
            d = BGK * SQ2 * np.sqrt(dt)
            cf_bgk = float(expected_cycle_time(alpha + d, beta - d))
            rate_mc = 2.0 * ((alpha - beta) - c) / m
            out.append({"alpha": alpha, "beta": beta, "c": c, "dt": dt, "mc_ET": m, "se": se,
                        "closed_ET": cf, "closed_ET_bgk": cf_bgk, "n_censored": ncens,
                        "raw_rel_err": abs(m / cf - 1.0), "bgk_rel_err": abs(m / cf_bgk - 1.0),
                        "mc_rate": rate_mc, "closed_rate": float(Phi_ab(alpha, beta, c))})
            print(f"{alpha:6.2f} {beta:6.2f} {dt:8.1e} {m:9.4f} {se:7.4f} {cf:9.4f} "
                  f"{abs(m/cf-1):8.2e} {cf_bgk:9.4f} {abs(m/cf_bgk-1):10.2e} {c:5.2f} "
                  f"{rate_mc:9.5f} {Phi_ab(alpha, beta, c):11.5f}")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "op1_check_lemma1_mc_results.json")
    with open(path, "w", encoding="utf8") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nwritten to {path}")
