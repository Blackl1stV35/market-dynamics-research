"""E1/E2 at the largest full path-space grids this machine reaches (n = 18, 20, 22).

Split out of run_bound.py so the expensive rows can be reproduced without
re-running E3-E6.  n = 24 (331,776 paths) was attempted and killed after ~40 min
without completing -- see spx_first_test.md audit A5.
"""
import json
import os

import run_bound as R
from p19b_inspect import RES

slices = R.load_slices()
thetas = [s["svi"]["theta"] for s in slices]
F = [R.SPOT] + [s["F"] for s in slices]
R.e1_e2(slices, thetas, F, [18, 20, 22])
with open(os.path.join(RES, "bound_large_results.json"), "w") as f:
    json.dump(R.OUT, f, indent=1, default=float)
with open(os.path.join(RES, "bound_large_log.txt"), "w") as f:
    f.write("\n".join(R.LOG) + "\n")
