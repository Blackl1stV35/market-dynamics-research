"""
NOTE (added after adversarial review; see the note, section 5 item 4): prediction (a) below
("a d^gamma/T_eff threshold") and the "slope 2 after subtracting a floor" method in (c) were
over-readings; p24_analysis1_first_principles.py replaces them with an exact first-principles
decomposition (smoothing bias + deterministic idiosyncratic-noise bias + sqrt(2/T_eff)/log d
sampling error). The raw results file is unchanged.

Experiment 2 -- the central test. Factor 2's strength drifts smoothly and LINEARLY over
time, alpha2(u) = 0.55 + 0.15*u for u in [0,1] (Lipschitz/Hoelder-1, slope=0.15). We
estimate alpha2(u0=0.5) with the local (kernel-boxcar) estimator across a wide grid of
bandwidths h, and check three predictions from the attempt note's Theorem L1 / Remark
(bonus symmetric-kernel refinement):

  (a) for h below a theory-predicted threshold h_min(d,T) ~ d^gamma / T_eff (the local
      analogue of Chen & Lam's own rate condition V5, gamma := 1+alpha1-2*alpha2(u0)),
      the estimator should be noticeably noisier / less reliable than just above it
      (an empirical stand-in for "the proof technique's own validity threshold", not a
      claim that h_min is a sharp phase transition in the estimator's actual behavior --
      flagged honestly in the note);
  (b) for h well above h_min, error should GROW with h (smoothing bias from averaging
      over the drifting alpha2(u) inside the window);
  (c) SPECIFICALLY for this linear, symmetric-kernel, interior-u0 configuration, the
      note's bonus remark predicts the bias should scale like h^2 (NOT h^1), because the
      first-order Jensen-gap term cancels by symmetry for a differentiable path -- this
      is the single sharpest, most falsifiable numerical prediction in the note, and is
      checked here via a log-log fit of (error - noise-floor-proxy) vs h in the
      bias-dominated region.

A separate "matched-global" benchmark (a plain, non-time-varying DGP with alpha2 fixed at
the TRUE alpha2(u0) value, same d/T_eff/noise) is also run at the best-performing h, to
show how close the localized estimator gets to Chen & Lam's own best-case (whole-sample)
precision "for free" at that effective sample size -- the note's main qualitative claim.
"""
import json
import time
import numpy as np

from p24_common import (simulate_panel, estimate_Q_global, project,
                         alpha_hat_local, alpha2_linear_ramp)

OUT = "results/p24_exp2_smooth_drift_bandwidth_sweep.json"


def run():
    d = 3000
    T = 20000
    sigma_e = 2.0
    alpha1_true = 1.0
    a_lo, a_hi = 0.55, 0.70
    u0 = 0.5
    alpha2_u0_true = a_lo + (a_hi - a_lo) * u0  # = 0.625
    n_seeds = 8

    h_grid = [0.001, 0.0015, 0.002, 0.003, 0.005, 0.008, 0.012, 0.02, 0.03,
              0.05, 0.08, 0.12, 0.18, 0.25, 0.35, 0.45]

    u_grid_full = (np.arange(1, T + 1) - 0.5) / T
    gamma_u0 = 1 + alpha1_true - 2 * alpha2_u0_true

    # Simulate ONCE per seed (expensive: sim + SVD), then sweep ALL bandwidths cheaply
    # against the same projected series Y -- avoids n_seeds*n_h redundant simulations.
    per_h_errs = {h: [] for h in h_grid}
    per_h_Teff = {h: [] for h in h_grid}
    for s in range(n_seeds):
        X, Q, a2path, d1p, d2p = simulate_panel(
            d, T, lambda u: alpha2_linear_ramp(u, a_lo, a_hi),
            alpha1=alpha1_true, sigma_e=sigma_e, seed=2000 + 97 * s,
        )
        Qhat = estimate_Q_global(X, r=2)
        Y = project(X, Qhat)
        for h in h_grid:
            ahat, T_eff = alpha_hat_local(Y, u_grid_full, u0, h, d)
            if ahat is None:
                continue
            cand = sorted(ahat.tolist(), reverse=True)
            per_h_errs[h].append(abs(cand[1] - alpha2_u0_true))  # weaker factor slot
            per_h_Teff[h].append(T_eff)
        print(f"seed {s} done")

    rows = []
    for h in h_grid:
        errs, T_effs = per_h_errs[h], per_h_Teff[h]
        rows.append({
            "h": h, "T_eff_mean": float(np.mean(T_effs)) if T_effs else None,
            "median_abs_err": float(np.median(errs)) if errs else None,
            "mean_abs_err": float(np.mean(errs)) if errs else None,
            "n_ok": len(errs),
            "d_gamma_over_Teff": float((d ** gamma_u0) / np.mean(T_effs)) if T_effs else None,
        })
        print(rows[-1])

    # matched-global benchmark: whole-sample estimator on a panel with alpha2 FIXED at
    # the true local value, at the effective sample size of the best local h found above.
    valid = [r for r in rows if r["median_abs_err"] is not None]
    best = min(valid, key=lambda r: r["median_abs_err"])
    from p24_common import alpha_hat_global
    bench_errs = []
    for s in range(n_seeds):
        Teff_bench = max(int(round(best["T_eff_mean"])), 20)
        Xb, Qb, _, _, _ = simulate_panel(
            d, Teff_bench, lambda u: np.full_like(np.asarray(u, dtype=float), alpha2_u0_true),
            alpha1=alpha1_true, sigma_e=sigma_e, seed=5000 + 31 * s,
        )
        Qhatb = estimate_Q_global(Xb, r=2)
        Yb = project(Xb, Qhatb)
        ahatb = alpha_hat_global(Yb, d)
        candb = sorted(ahatb.tolist(), reverse=True)
        bench_errs.append(abs(candb[1] - alpha2_u0_true))

    out = {
        "config": {"d": d, "T": T, "sigma_e": sigma_e, "alpha1": alpha1_true,
                   "a_lo": a_lo, "a_hi": a_hi, "u0": u0,
                   "alpha2_u0_true": alpha2_u0_true, "n_seeds": n_seeds,
                   "gamma_u0": 1 + alpha1_true - 2 * alpha2_u0_true},
        "rows": rows,
        "best_h": best["h"],
        "best_h_median_abs_err": best["median_abs_err"],
        "matched_global_benchmark": {
            "T_eff_used": best["T_eff_mean"],
            "median_abs_err": float(np.median(bench_errs)),
            "mean_abs_err": float(np.mean(bench_errs)),
        },
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT)
    print("best h:", best)
    print("matched global benchmark:", out["matched_global_benchmark"])


if __name__ == "__main__":
    t0 = time.time()
    run()
    print("elapsed", time.time() - t0)
