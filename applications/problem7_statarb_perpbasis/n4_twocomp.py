"""N4 — the contaminated control, done right: a TWO-COMPONENT OU.

Why not iid noise.  `n4_control.py` calibrated an OU-plus-iid-noise control to the
observed kappa_h flatness and found the pipeline's realised rate is then hugely
positive without an execution lag and hugely negative with one.  But that model is
refuted by the data it is meant to mimic: under OU-plus-iid-noise the loading of the
LAGGED (PnL-bearing) increment on the level is beta_lag1 = -(1-w) * kappa_ou, which
for the screened w = 0.70-0.94 and kappa_eff = 0.023-0.027 would be -0.002 to -0.008.
The screening subsample measures -0.033 to -0.088 with t = -2.8 to -9.8, i.e. four to
twelve times larger.  So the fast structure in these bases is NOT pure bounce: a
genuine fast tradeable component exists.

The right control is therefore a sum of two independent OUs, fitted to the observed
autocorrelation function on the SCREENING subsample only:

    x_t = sqrt(w_f) * OU(kappa_f) + sqrt(1-w_f) * OU(kappa_s),   total sd 1
    rho(h) = w_f e^{-kappa_f h} + (1-w_f) e^{-kappa_s h}

Both components are tradeable, so this control is matched on the feature most likely
to decide the outcome (the two-timescale structure) WITHOUT assuming the fast scale
is untradeable.  The iid-noise control is retained as the opposite extreme.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib                                                          # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "pb_synthetic_validation", HERE / "synthetic_validation.py")
SV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SV)
import pb_engine as PB                                              # noqa: E402

LAGS = np.array([1, 2, 4, 8, 16, 24, 48, 96, 168, 336, 720], float)


def acf(x, lags=LAGS):
    z = x - x.mean()
    v = float(z @ z / z.size)
    return np.array([float(z[:-int(h)] @ z[int(h):] / (z.size - int(h)) / v)
                     for h in lags])


def fit_two(rho_obs, lags=LAGS):
    def resid(p):
        wf, lkf, lks = p
        wf = 1 / (1 + np.exp(-wf))
        kf, ks = np.exp(lkf), np.exp(lks)
        return (wf * np.exp(-kf * lags) + (1 - wf) * np.exp(-ks * lags)) - rho_obs
    best = None
    for w0 in (-1.0, 0.0, 1.0):
        for kf0 in (np.log(0.3), np.log(0.05)):
            r = least_squares(resid, [w0, kf0, np.log(0.002)], method="lm",
                              max_nfev=20000)
            if best is None or r.cost < best.cost:
                best = r
    wf = 1 / (1 + np.exp(-best.x[0]))
    return float(wf), float(np.exp(best.x[1])), float(np.exp(best.x[2])), float(best.cost)


def two_comp_path(n, wf, kf, ks, rng):
    return (np.sqrt(wf) * PB.ou_path(n, kf, 0.0, 1.0, rng)
            + np.sqrt(1 - wf) * PB.ou_path(n, ks, 0.0, 1.0, rng))


def main():
    panel = json.loads((lib.RES / "panel2.json").read_text())
    rows = {z["symbol"]: z for z in panel["rows"] if not z.get("bad")}
    out = {"lags": LAGS.tolist(), "per_symbol": {}}
    for sym in panel["panel"]:
        r = rows[sym]
        d = lib.load(sym)
        sc, _ = lib.split(d["x"].size)
        x = d["x"][sc]
        rho = acf(x)
        wf, kf, ks, cost = fit_two(rho)
        c = float(r["maker_bnb"]["c"])
        rng = np.random.default_rng(SV.SEED + abs(hash("2c" + sym)) % 100000)
        # simulated diagnostics, to check the fit reproduces what it must
        xs = two_comp_path(60000, wf, kf, ks, rng)
        kh = lib.kappa_h(xs)
        fin = [v for v in kh.values() if np.isfinite(v)]
        z = xs - xs.mean()
        b1, t1 = lib.ols_t(xs[2:] - xs[1:-1],
                           np.column_stack([np.ones(xs.size - 2), z[:-2]]))
        # the effective kappa the theorem's shortfall depends on
        ke_sim = lib.kappa_eff(xs, 168)
        acc = {0: [], 1: []}
        revs = []
        for _ in range(40):
            for lag in (0, 1):
                xp = two_comp_path(SV.N, wf, kf, ks, rng)
                dxp = np.diff(xp)
                g = PB.run_grid(xp, dxp, SV.anchors_for(SV.N), SV.T_GRID, SV.TAU, c,
                                dx=dxp, lag=lag, variants=("full",))
                acc[lag].append(SV.net(g).mean(axis=0))
                if lag == 1:
                    revs.append(g["full"]["reversals"].mean(axis=0))
        Pi = PB.oracle_rate(ke_sim, np.sqrt(2 * ke_sim), c)
        out["per_symbol"][sym] = dict(
            w_fast=wf, kappa_fast=kf, kappa_slow=ks, fit_cost=cost,
            halflife_fast_h=float(np.log(2) / kf),
            halflife_slow_h=float(np.log(2) / ks),
            acf_observed=rho.tolist(),
            acf_fitted=(wf * np.exp(-kf * LAGS) + (1 - wf) * np.exp(-ks * LAGS)).tolist(),
            sim_flatness=float(max(fin) / min(fin)),
            obs_flatness=float(r["kappa_flatness"]),
            sim_beta_lag1=float(b1[1]), sim_t_lag1=float(t1[1]),
            obs_beta_lag1=float(r["beta_lag1"]), obs_t_lag1=float(r["t_lag1"]),
            sim_kappa_eff=float(ke_sim), obs_kappa_eff=float(r["kappa_eff_bw168"]),
            c=c,
            R_over_Pi_lag0=(np.mean(acc[0], axis=0) / Pi).tolist(),
            R_over_Pi_lag1=(np.mean(acc[1], axis=0) / Pi).tolist(),
            reversals_per_tau=np.mean(revs, axis=0).tolist(),
            obs_reversals_per_tau=float(r["maker_bnb"]["rev_per_tau"]))
        o = out["per_symbol"][sym]
        print(f"{sym:10s} w_fast={wf:.3f} hl_fast={o['halflife_fast_h']:6.2f}h "
              f"hl_slow={o['halflife_slow_h']:8.1f}h | flat sim {o['sim_flatness']:6.1f} "
              f"obs {o['obs_flatness']:6.1f} | beta_lag1 sim {b1[1]:+.4f} "
              f"obs {r['beta_lag1']:+.4f} | ke sim {ke_sim:.5f} obs "
              f"{r['kappa_eff_bw168']:.5f}")
        print(f"   rev/tau sim {np.mean(revs, axis=0)[3]:.1f} obs "
              f"{o['obs_reversals_per_tau']:.1f}")
        print(f"   lag0: {[round(q,3) for q in o['R_over_Pi_lag0']]}")
        print(f"   lag1: {[round(q,3) for q in o['R_over_Pi_lag1']]}", flush=True)
    (lib.RES / "n4_twocomp.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
