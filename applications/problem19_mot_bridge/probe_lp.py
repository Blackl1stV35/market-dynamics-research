"""Timing + self-consistency probe for the LP on the real marginals."""
import sys
import time

import numpy as np

from p19b_lp import (cliquet_cost, mot_dual, mot_primal, path_states,
                     vanilla_cost)
from p19b_marginals import (build_common_grid, exact_mean_fix, load_slices,
                            project_barycentric)

n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
nmat = int(sys.argv[2]) if len(sys.argv) > 2 else 4

sl = load_slices()[:nmat]
th = [s["svi"]["theta"] for s in sl]
grid = build_common_grid(th, n)
qs = []
for t in th:
    q, d = project_barycentric(t, grid), None
    q, d = exact_mean_fix(q, grid)
    qs.append(q)
    print(f'  mean fix moved {d:.3e} mass; mean now {q@grid-1:+.3e}, mass {q.sum()-1:+.3e}')
F = [7674.3701] + [s["F"] for s in sl]
states = [grid] * nmat
print(f"grid nodes {len(grid)}, maturities {nmat}, paths {len(grid)**nmat}")

cost = cliquet_cost(states, F, 0.05, -0.05)
print("cliquet payoff range on the path space: "
      f"[{cost.min():.6f}, {cost.max():.6f}]")

t0 = time.time()
P = mot_primal(states, qs, cost, martingale=True)
print("PRIMAL martingale:", {k: v for k, v in P.items() if k != "plan"})
t1 = time.time()
D = mot_dual(states, qs, cost, martingale=True)
print("DUAL   martingale:", {k: v for k, v in D.items() if k != "x"})
if P.get("ok") and D.get("ok"):
    print(f"  gap = {D['value'] - P['value']:.3e}")
print(f"total wall {time.time()-t0:.1f}s (primal {t1-t0:.1f}s)")
