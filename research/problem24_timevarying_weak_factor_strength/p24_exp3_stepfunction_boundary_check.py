"""
Experiment 3 -- adversarial/boundary check. alpha2(u) is a DISCONTINUOUS step
(0.55 for u<0.5, 0.85 for u>=0.5), which deliberately VIOLATES Theorem L1's Hoelder-
continuity hypothesis. This does not contradict the theorem (whose hypothesis explicitly
excludes this case) -- it is a targeted check of what breaks when that hypothesis fails,
in the same spirit as this project's other "does the mechanism reverse/vanish exactly
where theory says it should" checks (e.g. problem 22's whitening-sweep experiment).

Two predictions, both falsifiable:
  (a) AWAY from the jump (e.g. u0=0.25, h small enough the window never reaches u=0.5),
      the local estimator should recover the correct REGIME-CONSTANT alpha (0.55) just as
      well as Experiment 1's plain baseline -- i.e. nothing is broken away from the
      discontinuity.
  (b) AT the jump (u0=0.5, any h>0 straddles both regimes), the bias should NOT vanish as
      h -> 0 the way it does in Experiment 2 -- and, more specifically, because the
      estimator averages d^alpha (not alpha) before taking logs, a large-d asymptotic
      argument predicts the STRONGER regime (alpha_hi=0.85) should dominate an exactly
      symmetric split, pulling the local estimate MUCH closer to 0.85 than to the naive
      midpoint 0.70 = (0.55+0.85)/2 -- a "regime-domination" effect that is itself a
      direct, if less central, consequence of the same exp(alpha * log d) mechanism
      behind Experiment 2's h^2-bias finding.
"""
import json
import time
import numpy as np

from p24_common import (simulate_panel, estimate_Q_global, project,
                         alpha_hat_local, alpha2_step)

OUT = "results/p24_exp3_stepfunction_boundary_check.json"


def run():
    d = 3000
    T = 20000
    sigma_e = 2.0
    alpha1_true = 1.0
    a_lo, a_hi, u_break = 0.55, 0.85, 0.5
    n_seeds = 8
    u_grid_full = (np.arange(1, T + 1) - 0.5) / T

    # (a) away from the jump: u0=0.25, small bandwidths only (window stays inside [0,0.5))
    h_grid_away = [0.01, 0.02, 0.05, 0.1, 0.15, 0.2]
    u0_away = 0.25

    # (b) at the jump: u0=0.5, sweep h from small to moderate (always straddles the jump)
    h_grid_jump = [0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3]
    u0_jump = 0.5

    def sweep(u0, h_grid, true_val_fn):
        per_h_errs = {h: [] for h in h_grid}
        per_h_est = {h: [] for h in h_grid}
        for s in range(n_seeds):
            X, Q, a2path, d1p, d2p = simulate_panel(
                d, T, lambda u: alpha2_step(u, a_lo, a_hi, u_break),
                alpha1=alpha1_true, sigma_e=sigma_e, seed=3000 + 97 * s,
            )
            Qhat = estimate_Q_global(X, r=2)
            Y = project(X, Qhat)
            for h in h_grid:
                ahat, T_eff = alpha_hat_local(Y, u_grid_full, u0, h, d)
                if ahat is None:
                    continue
                cand = sorted(ahat.tolist(), reverse=True)
                est = cand[1]
                per_h_est[h].append(est)
                per_h_errs[h].append(abs(est - true_val_fn(u0)))
        rows = []
        for h in h_grid:
            rows.append({
                "h": h,
                "median_est": float(np.median(per_h_est[h])) if per_h_est[h] else None,
                "median_abs_err_vs_regime_local": float(np.median(per_h_errs[h])) if per_h_errs[h] else None,
            })
        return rows

    rows_away = sweep(u0_away, h_grid_away, lambda u: a_lo)
    rows_jump = sweep(u0_jump, h_grid_jump, lambda u: (a_lo + a_hi) / 2)  # vs naive midpoint, for contrast

    print("AWAY from jump (u0=0.25):")
    for r in rows_away:
        print(r)
    print("AT the jump (u0=0.5), error measured vs naive midpoint 0.70 for contrast only:")
    for r in rows_jump:
        print(r)

    out = {
        "config": {"d": d, "T": T, "sigma_e": sigma_e, "alpha1": alpha1_true,
                   "a_lo": a_lo, "a_hi": a_hi, "u_break": u_break, "n_seeds": n_seeds},
        "away_from_jump": {"u0": u0_away, "true_alpha2": a_lo, "rows": rows_away},
        "at_jump": {"u0": u0_jump, "naive_midpoint": (a_lo + a_hi) / 2,
                    "regime_domination_prediction": "estimate should sit closer to a_hi=0.85 than to the midpoint 0.70",
                    "rows": rows_jump},
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    t0 = time.time()
    run()
    print("elapsed", time.time() - t0)
