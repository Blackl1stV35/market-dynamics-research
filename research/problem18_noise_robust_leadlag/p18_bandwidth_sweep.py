"""
Problem 18, repair round -- fresh, fixed-n bandwidth sweep.

Purpose: independently validate the RE-DERIVED bandwidth-optimality condition
in notes/problem18_noise_robust_leadlag/attempt2_bandwidth_rate_repair.md
Section 2 (delay-LOCALIZATION resolution is monotonically DEGRADING in kn,
throughout the whole range, not maximized at CKP's own covariance-optimal
kn~sqrt(n); the estimator is only useless below a DETECTABILITY floor
kn* ~ (log n)^{1/3} n^{1/3}, not at kn~sqrt(n)).

This is a fresh, independently-seeded design (own seed, own kn grid), run at
a SINGLE fixed n so kn is swept directly rather than through a gamma
exponent -- this isolates the bandwidth question from the sample-size
question, mirroring adversarial verifier 1's own fresh sweep (which is what
first caught attempt1's error; this script reproduces that check with new
code, not by re-running verifier 1's).

Nothing here is hand-transcribed into the note: every number quoted in the
note is read out of results/p18_bandwidth_sweep_results.json.
"""
import json
import time

import numpy as np

from p18_lib import simulate_leadlag, add_noise, preaveraged_contrast

OUT = "results/p18_bandwidth_sweep_results.json"

N_FIXED = 20000
THETA_TRUE = 0.05
SIGMA1, SIGMA2, RHO = 1.0, 1.0, 0.6
OMEGA = 0.05
REPS = 500
SEED = 20260815          # deliberately DIFFERENT from the main rate experiment's
                          # 20260814 seed -- an independent draw, not a re-use.

# log-spaced kn grid from very small (near kn=1, i.e. essentially raw) up to
# a bit beyond sqrt(N_FIXED)=141 (CKP's own covariance-optimal point), so the
# sweep covers "clearly undetectable", "the detectability transition", "the
# resolution-optimal region this note re-derives (~ n^{1/3}=27)", "CKP's own
# optimum (~sqrt(n)=141)", and "well past both".
KN_GRID = sorted(set(
    int(round(k)) for k in np.geomspace(3, 1600, 34)
))


def theory_kn_star(n, a, omega, psi2_0=1.0 / 12.0, log_factor=True):
    """
    The note's own re-derived, heuristic detectability-threshold bandwidth
    (Section 2.3-2.4 of attempt2): kn* solves  A*kn*psi2(0) ~ c(n)*sigma_v(kn)
    in the noise-dominated branch sigma_v(kn) ~ omega^2*sqrt(n/kn), giving

        kn* = [ omega^2 * c(n) / (A*psi2_0) ]^(2/3) * n^(1/3)

    with c(n)=1 for the bare (no union-bound margin) threshold, or
    c(n)=sqrt(2*log(n)) for a rough extreme-value safety margin accounting
    for the argmax being taken over ~n candidate grid points (the log-factor
    HRY's own rigorous six-moment/Borel-Cantelli argument would supply
    exactly, and that this note's own heuristic argument can only gesture
    at -- flagged explicitly in the note as not rigorously derived).
    """
    c = np.sqrt(2.0 * np.log(n)) if log_factor else 1.0
    return ((omega ** 2) * c / (a * psi2_0)) ** (2.0 / 3.0) * n ** (1.0 / 3.0)


def run_kn(n, kn, rng):
    k0 = int(round(THETA_TRUE * n))
    m_max = max(300, 6 * k0)
    err = np.empty(REPS)
    for r in range(REPS):
        dX, dY = simulate_leadlag(n, k0, SIGMA1, SIGMA2, RHO, m_search=m_max, rng=rng)
        dXt, dYt = add_noise(dX, dY, OMEGA, OMEGA, rng)
        c_pa = preaveraged_contrast(dXt, dYt, kn, m_max=m_max, m_min=0)
        m_hat = int(np.argmax(np.abs(c_pa)))
        err[r] = m_hat - k0                     # TICK units (n is fixed here,
                                                  # so tick and calendar units
                                                  # differ only by the constant
                                                  # factor 1/n -- ticks are the
                                                  # more natural unit for a
                                                  # fixed-n bandwidth sweep).
    return {
        "kn": kn,
        "bias_ticks": float(np.mean(err)),
        "rmse_ticks": float(np.sqrt(np.mean(err ** 2))),
        "std_ticks": float(np.std(err)),
        "median_abs_err_ticks": float(np.median(np.abs(err))),
        "frac_within_kn_of_k0": float(np.mean(np.abs(err) <= kn)),  # crude
        # "detected at all" proxy: landed inside the true peak's own support.
    }


def main():
    rng = np.random.default_rng(SEED)
    k0 = int(round(THETA_TRUE * N_FIXED))
    results = []
    t0 = time.time()
    for kn in KN_GRID:
        t_kn = time.time()
        res = run_kn(N_FIXED, kn, rng)
        res["wall_time_sec"] = time.time() - t_kn
        results.append(res)
        print(f"kn={kn:5d}  RMSE(ticks)={res['rmse_ticks']:9.2f}  "
              f"bias(ticks)={res['bias_ticks']:8.2f}  "
              f"frac_within_kn={res['frac_within_kn_of_k0']:.3f}  "
              f"[{res['wall_time_sec']:.1f}s]")

    rmses = np.array([r["rmse_ticks"] for r in results])
    kns = np.array([r["kn"] for r in results])
    kn_at_min_rmse = int(kns[np.argmin(rmses)])

    # is RMSE monotonically non-decreasing in kn once past the argmin?
    idx_min = int(np.argmin(rmses))
    tail_rmses = rmses[idx_min:]
    n_monotone_violations = int(np.sum(np.diff(tail_rmses) < 0))

    kn_star_bare = theory_kn_star(N_FIXED, RHO * SIGMA1 * SIGMA2, OMEGA, log_factor=False)
    kn_star_logmargin = theory_kn_star(N_FIXED, RHO * SIGMA1 * SIGMA2, OMEGA, log_factor=True)

    summary = {
        "config": {
            "n_fixed": N_FIXED, "theta_true": THETA_TRUE, "k0": k0,
            "sigma1": SIGMA1, "sigma2": SIGMA2, "rho": RHO, "omega": OMEGA,
            "reps": REPS, "seed": SEED, "kn_grid": KN_GRID,
        },
        "per_kn": results,
        "analysis": {
            "kn_at_empirical_min_rmse": kn_at_min_rmse,
            "n_monotone_violations_past_argmin": n_monotone_violations,
            "note": "n_monotone_violations_past_argmin counts strict RMSE decreases "
                    "for kn beyond the empirical arg-min -- 0 means RMSE(kn) is exactly "
                    "monotone non-decreasing past the minimum, confirming the note's "
                    "'smaller kn always better, once past the detectability floor' claim.",
            "theory_kn_star_bare_threshold": kn_star_bare,
            "theory_kn_star_with_log_margin": kn_star_logmargin,
            "sqrt_n_ckp_optimum": float(np.sqrt(N_FIXED)),
            "cube_root_n": float(N_FIXED ** (1.0 / 3.0)),
        },
        "total_wall_time_sec": time.time() - t0,
    }
    with open(OUT, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\nempirical arg-min RMSE at kn={kn_at_min_rmse}  "
          f"(theory bare threshold kn*~{kn_star_bare:.1f}, "
          f"with log-margin kn*~{kn_star_logmargin:.1f}, "
          f"n^(1/3)={N_FIXED**(1/3):.1f}, sqrt(n)={np.sqrt(N_FIXED):.1f})")
    print(f"monotone-past-argmin violations: {n_monotone_violations} "
          f"(0 = perfectly monotone increasing RMSE for kn beyond the minimum)")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
