"""N4 — the CONTAMINATED control, properly normalised.

The first pass added iid noise of sd `q` on top of a unit-sd OU, so the simulated
series had total sd sqrt(1+q^2) while `c` and the oracle rate were those of the OU
component: the reported R/Pi* ratios were uninterpretable (though their SIGNS were
not).  Here the control is normalised so the TOTAL stationary sd is 1:

    x_t = sqrt(1-w) * OU_t(kappa, sd 1) + sqrt(w) * eta_t ,   w = q^2/(1+q^2)

so `c = c_tilde / s_total` is the instrument's real standardised cost, the band is
sized from the same sd the real policy sees, and R is normalised by the oracle rate
of the OU COMPONENT (the best any policy could do on the tradeable part).
`q` is calibrated per instrument to reproduce that instrument's observed kappa_h
flatness on the screening subsample.

This is the control the first applied test did not have: matched on the feature most
likely to decide the outcome.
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

GRID = np.concatenate([[0.0], np.logspace(-2, 1.4, 40)])


def flat(x):
    kh = lib.kappa_h(x)
    fin = [v for v in kh.values() if np.isfinite(v)]
    return max(fin) / min(fin)


def contaminated(n, kappa, q, rng):
    w = q * q / (1 + q * q)
    return (np.sqrt(1 - w) * PB.ou_path(n, kappa, 0.0, 1.0, rng)
            + np.sqrt(w) * rng.standard_normal(n))


def calibrate(kappa, target, rng, n=20000, reps=3):
    prev = (0.0, 1.0)
    for q in GRID:
        f = float(np.median([flat(contaminated(n, kappa, q, rng)) for _ in range(reps)]))
        if f >= target:
            return (q, f) if abs(f - target) < abs(prev[1] - target) else prev
        prev = (q, f)
    return prev


def run(kappa, c, q, rng, reps=40, lag=1):
    w = q * q / (1 + q * q)
    kap_ou = kappa
    Pi = PB.oracle_rate(kap_ou, np.sqrt(2 * kap_ou) * np.sqrt(1 - w),
                        c)          # oracle of the TRADEABLE (OU) component
    acc = []
    for _ in range(reps):
        x = contaminated(SV.N, kappa, q, rng)
        dx = np.diff(x)
        anc = SV.anchors_for(SV.N)
        g = PB.run_grid(x, dx, anc, SV.T_GRID, SV.TAU, c, dx=dx, lag=lag,
                        variants=("full",))
        acc.append(SV.net(g).mean(axis=0))
    return (np.mean(acc, axis=0) / Pi).tolist(), float(Pi)


def main():
    panel = json.loads((lib.RES / "panel2.json").read_text())
    rows = {z["symbol"]: z for z in panel["rows"] if not z.get("bad")}
    out = {"grid_max_q": float(GRID[-1]), "per_symbol": {}}
    for sym in panel["panel"]:
        r = rows[sym]
        kappa, c = float(r["kappa_eff_bw168"]), float(r["maker_bnb"]["c"])
        rng = np.random.default_rng(SV.SEED + abs(hash("n4" + sym)) % 100000)
        q, f = calibrate(kappa, r["kappa_flatness"], rng)
        r0, _ = run(kappa, c, q, rng, lag=0)
        r1, Pi = run(kappa, c, q, rng, lag=1)
        rc, _ = run(kappa, c, 0.0, rng, lag=1)        # clean OU, same normalisation
        out["per_symbol"][sym] = dict(
            kappa=kappa, c=c, q=q, noise_var_share=float(q * q / (1 + q * q)),
            flatness_achieved=f, flatness_observed=float(r["kappa_flatness"]),
            R_over_Pi_lag0=r0, R_over_Pi_lag1=r1, R_over_Pi_clean_lag1=rc,
            oracle_of_ou_component=Pi)
        print(f"{sym:10s} q={q:6.3f} noise var share={q*q/(1+q*q):.3f} "
              f"flat {f:6.1f} vs obs {r['kappa_flatness']:6.1f}")
        print(f"   clean lag1: {[round(z,3) for z in rc]}")
        print(f"   N4    lag0: {[round(z,3) for z in r0]}")
        print(f"   N4    lag1: {[round(z,3) for z in r1]}", flush=True)
    (lib.RES / "n4_control.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
