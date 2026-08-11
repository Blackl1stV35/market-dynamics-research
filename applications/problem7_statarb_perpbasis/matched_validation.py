"""Per-instrument synthetic validation: run the identical pipeline on OU ground
truth MATCHED to each panel member's screening-subsample (kappa_eff, c), before any
held-out real number exists.

This is what fixes P3's tolerance band per instrument, and what makes the eventual
attribution honest: a prediction that fails on the real series but passes on its own
matched OU twin is a failure of the OU specification, not of the theorem.

Also runs the N4-style CONTAMINATED control: OU + iid measurement noise whose
amplitude is calibrated to reproduce that instrument's observed kappa_h flatness.
The first applied test's verification found that its OU control was NOT matched on
the feature that decided the outcome; this is the fix.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib                                                          # noqa: E402
# NOTE: import THIS package's synthetic_validation explicitly.  `pb_engine` puts
# applications/problem7_statarb on sys.path[0] (for the frozen oracle-side engine),
# and that directory contains a DIFFERENT synthetic_validation.py from the first
# applied test, which would otherwise shadow this one.
import importlib.util                                               # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "pb_synthetic_validation", HERE / "synthetic_validation.py")
SV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SV)
import pb_engine as PB                                              # noqa: E402


def flatness_of(x):
    kh = lib.kappa_h(x)
    fin = [v for v in kh.values() if np.isfinite(v)]
    return max(fin) / min(fin)


def calibrate_noise(kappa, target_flat, rng, n=20000):
    """Smallest iid-noise sd (in units of the OU's own stationary sd) whose observed
    kappa_h flatness matches the instrument's."""
    grid = np.concatenate([[0.0], np.logspace(-2, 0.7, 28)])
    best, bf = 0.0, 1.0
    for nr in grid:
        f = np.median([flatness_of(PB.ou_path(n, kappa, 0.0, 1.0, rng)
                                   + nr * rng.standard_normal(n)) for _ in range(3)])
        if f <= target_flat:
            best, bf = nr, f
        else:
            return float(nr), float(f)
    return float(best), float(bf)


def main():
    panel = json.loads((lib.RES / "panel2.json").read_text())
    tier = "maker_bnb" if panel["tier_selected"] == "maker_bnb_T2" else "taker_sel"
    rows = {z["symbol"]: z for z in panel["rows"] if not z.get("bad")}
    out = {"tier": tier, "T_grid": SV.T_GRID, "tau": SV.TAU, "step": SV.STEP,
           "N": SV.N, "per_symbol": {}}
    for sym in panel["panel"]:
        r = rows[sym]
        kappa = float(r["kappa_eff_bw168"])
        c = float(r[tier]["c"])
        rng = np.random.default_rng(SV.SEED + abs(hash(sym)) % 100000)
        cell = dict(tag=sym, kappa=kappa, c=c)
        rec = {"kappa_eff": kappa, "c": c, "a_star": float(r[tier]["a_star"]),
               "obs_flatness": float(r["kappa_flatness"]),
               "V0": SV.v0(cell, reps=3000, rng=rng),
               "V1": SV.v1(cell, reps=30, rng=rng),
               "V4": SV.v4(cell, reps=250, rng=rng)}
        nr, f = calibrate_noise(kappa, r["kappa_flatness"], rng)
        rec["N4_noise_sd"] = nr
        rec["N4_flatness_achieved"] = f
        Pi = PB.oracle_rate(kappa, np.sqrt(2 * kappa), c)
        acc0, acc1 = [], []
        for _ in range(30):
            g0, _ = SV.one_path(kappa, c, rng, lag=0, noise_sd=nr)
            g1, _ = SV.one_path(kappa, c, rng, lag=1, noise_sd=nr)
            acc0.append(SV.net(g0).mean(axis=0)); acc1.append(SV.net(g1).mean(axis=0))
        rec["N4_R_over_Pi_lag0"] = (np.mean(acc0, axis=0) / Pi).tolist()
        rec["N4_R_over_Pi_lag1"] = (np.mean(acc1, axis=0) / Pi).tolist()
        out["per_symbol"][sym] = rec
        print(f"--- {sym} kappa={kappa:.5f} c={c:.3f} noise={nr:.3f} "
              f"(flat {f:.1f} vs obs {r['kappa_flatness']:.1f})", flush=True)
        print(json.dumps(rec, indent=1)[:1800], flush=True)
    (lib.RES / "matched_validation.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
