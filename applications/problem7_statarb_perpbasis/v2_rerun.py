"""Re-run gate V2 only, with the corrected coverage definition, and merge.

The first execution of `synthetic_validation.py` measured coverage of ZERO instead
of coverage of the estimand E[rho_hat(T)] -- a bug in the gate itself, caught and
fixed BEFORE any real held-out number was computed.  The corrected `v2` estimates
the truth from an independent pilot run and then holds it fixed.
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib                                                          # noqa: E402
import synthetic_validation as SV                                   # noqa: E402

res = json.loads((lib.RES / "synthetic_validation.json").read_text())
for cell in SV.CELLS:
    rng = np.random.default_rng(SV.SEED + abs(hash(cell["tag"])) % 10000)
    res[cell["tag"]]["V2"] = SV.v2(cell, reps=150, rng=rng, pilot=120)
    print(cell["tag"], json.dumps(res[cell["tag"]]["V2"], indent=1), flush=True)
res["V2_note"] = ("V2 re-run 2026-08-06 with the corrected estimand (coverage of "
                  "E[rho_hat], estimated from an independent 120-path pilot); the "
                  "first pass measured coverage of zero.")
(lib.RES / "synthetic_validation.json").write_text(json.dumps(res, indent=1))
print("merged")
