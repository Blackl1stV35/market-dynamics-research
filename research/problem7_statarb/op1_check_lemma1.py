"""
Verification of Lemma 1 (asymmetric cycle-time identity) and of the realised-rate formula
Phi(alpha,beta;c), by three independent routes:

  V1  closed form  E[T] = sqrt(2pi)(G(alpha)-G(beta))   vs  Bertram's series
  V2  closed form                                        vs  two-sided first-passage quadrature
  V3  closed form                                        vs  direct Monte-Carlo simulation of
      the OU process actually being traded (Euler-Maruyama at fine dt), measuring realised
      profit per unit time of the (alpha,beta) threshold policy.

V3 is the load-bearing check: it never uses any of the analytics.
"""
import json
import os
import numpy as np

from op1_core import (G, SQRT2PI, expected_cycle_time, expected_cycle_time_quad,
                      bertram_series, Phi_ab, a_star, Pi_star)

out = {}

# ------------------------------------------------------------------ V1: vs Bertram series
print("V1  E[T](alpha,beta) = sqrt(2pi)[G(alpha)-G(beta)]   vs   Bertram (2010) Thm-1 series")
print(f"    {'alpha':>7} {'beta':>7} {'closed form':>18} {'series':>18} {'rel err':>10}")
rows = []
for alpha, beta in [(0.5, -0.5), (1.0, -1.0), (2.0, -2.0), (3.0, -3.0),
                    (1.0, 0.0), (1.5, 0.3), (2.0, -0.5), (2.5, 1.0), (3.0, 2.0), (0.2, -1.7)]:
    cf = expected_cycle_time(alpha, beta)
    sr = bertram_series(alpha, beta)
    rows.append({"alpha": alpha, "beta": beta, "closed": float(cf), "series": float(sr),
                 "rel_err": float(abs(cf / sr - 1.0))})
    print(f"    {alpha:7.2f} {beta:7.2f} {cf:18.10e} {sr:18.10e} {abs(cf/sr-1.0):10.2e}")
out["V1_vs_bertram_series"] = rows

# ------------------------------------------------------------------ V2: vs quadrature
print("\nV2  closed form  vs  two-sided first-passage quadrature (scale/speed measure)")
print(f"    {'alpha':>7} {'beta':>7} {'closed form':>18} {'quadrature':>18} {'rel err':>10}")
rows = []
for alpha, beta in [(1.0, -1.0), (2.0, -2.0), (1.5, 0.3), (2.0, -0.5), (3.0, 2.0), (0.2, -1.7)]:
    cf = expected_cycle_time(alpha, beta)
    qd = expected_cycle_time_quad(alpha, beta)
    rows.append({"alpha": alpha, "beta": beta, "closed": float(cf), "quad": float(qd),
                 "rel_err": float(abs(cf / qd - 1.0))})
    print(f"    {alpha:7.2f} {beta:7.2f} {cf:18.10e} {qd:18.10e} {abs(cf/qd-1.0):10.2e}")
out["V2_vs_quadrature"] = rows


# (V3 -- direct trading Monte Carlo -- lives in op1_check_lemma1_mc.py; it is slow.)

# ------------------------------------------------------------ V4: optimality & self-protection
print("\nV4  a*(c) maximises Phi(A,0;c) over A, and 2 Psi(rho) - c > 0 for ALL rho > 0")
rows = []
for c in (0.01, 0.1, 0.5, 1.0, 2.0, 4.0, 8.0):
    a = a_star(c)
    grid = np.linspace(max(c / 2 + 1e-9, 1e-6), a + 6.0, 400001)
    vals = 2.0 * (2.0 * grid - c) / (SQRT2PI * 2.0 * G(grid))
    a_num = grid[np.argmax(vals)]
    margin = []
    for rho in (0.02, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 25.0, 200.0):
        A = rho * a_star(c / rho)
        margin.append(2.0 * A - c)
    rows.append({"c": c, "a_star": a, "a_argmax_grid": float(a_num),
                 "Pi_star": float(Pi_star(c)), "Pi_grid_max": float(vals.max()),
                 "min_margin_2A_minus_c": float(min(margin))})
    print(f"    c={c:5.2f}  a*={a:8.5f}  grid argmax={a_num:8.5f}  "
          f"Pi*={Pi_star(c):.8f} grid max={vals.max():.8f}  "
          f"min(2A-c) over rho in [0.02,200] = {min(margin):.3e}")
out["V4_optimality_and_margin"] = rows

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "op1_check_lemma1_results.json")
with open(path, "w", encoding="utf8") as fh:
    json.dump(out, fh, indent=2)
print(f"\nresults written to {path}")
