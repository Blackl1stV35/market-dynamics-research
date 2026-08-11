"""V-F — the frequency-feasibility gate, on the two-component control.

The hourly design fails on its own matched control (`n4_twocomp.py`): with a band
sized from the TOTAL stationary sd and a 1-bar execution lag, a two-component OU
fitted to each instrument's own screening ACF returns a NEGATIVE realised rate at
almost every span, on a DGP where both components are fully tradeable and the
theorem is exactly true.  Mechanism: the band sits at +-a* x total sd, which the
SLOW component (half-life 314-587 h) rarely reaches on its own; the crossings are
supplied by the FAST component (half-life 0.5-1.1 h), and one hour is 0.6-1.4
e-folding times of that component, so by the time the lagged order is executed the
excursion has already reverted.

The fix is not a different estimator, it is a different EXPERIMENT: sample at a
spacing that resolves the component actually being traded.  This script re-runs the
identical pipeline on the SAME fitted continuous-time processes sampled `mult` times
finer per hour, with the same calendar T grid and tau, and no new data.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib                                                          # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "pb_synthetic_validation", HERE / "synthetic_validation.py")
SV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SV)
import pb_engine as PB                                              # noqa: E402
from n4_twocomp import two_comp_path                                # noqa: E402

MULTS = [1, 4, 12]                     # bars per hour: 1 h, 15 min, 5 min
TAU_H = 4320
N_H = 29339
REPS = 20


def main():
    tc = json.loads((lib.RES / "n4_twocomp.json").read_text())["per_symbol"]
    out = {"mults": MULTS, "tau_hours": TAU_H, "per_symbol": {}}
    for sym, z in tc.items():
        rec = {}
        for m in MULTS:
            kf, ks = z["kappa_fast"] / m, z["kappa_slow"] / m
            wf, c = z["w_fast"], z["c"]
            tau, N = TAU_H * m, N_H * m
            T_grid = [t * m for t in SV.T_GRID]
            anc = np.arange(max(T_grid), N - tau + 1, SV.STEP * m)
            rng = np.random.default_rng(SV.SEED + abs(hash(f"f{sym}{m}")) % 100000)
            ke = None
            acc = {0: [], 1: []}
            revs = []
            for _ in range(REPS):
                for lag in (0, 1):
                    x = two_comp_path(N, wf, kf, ks, rng)
                    dx = np.diff(x)
                    if ke is None:
                        ke = lib.kappa_eff(x[:60000], 168 * m)
                    g = PB.run_grid(x, dx, anc, T_grid, tau, c, dx=dx, lag=lag,
                                    variants=("full",))
                    acc[lag].append(SV.net(g).mean(axis=0))
                    if lag == 1:
                        revs.append(g["full"]["reversals"].mean(axis=0))
            Pi = PB.oracle_rate(ke, np.sqrt(2 * ke), c)              # per BAR
            rec[f"mult{m}"] = dict(
                kappa_eff_per_bar=float(ke), oracle_per_bar=float(Pi),
                R_over_Pi_lag0=(np.mean(acc[0], axis=0) / Pi).tolist(),
                R_over_Pi_lag1=(np.mean(acc[1], axis=0) / Pi).tolist(),
                reversals_per_tau=np.mean(revs, axis=0).tolist(),
                n_anchors=int(anc.size))
            r = rec[f"mult{m}"]
            print(f"{sym:10s} mult={m:2d} rev/tau={r['reversals_per_tau'][3]:7.1f} "
                  f"lag0={[round(q,3) for q in r['R_over_Pi_lag0']]}")
            print(f"{'':10s}          {'':12s} "
                  f"lag1={[round(q,3) for q in r['R_over_Pi_lag1']]}", flush=True)
        out["per_symbol"][sym] = rec
    (lib.RES / "freq_check.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
