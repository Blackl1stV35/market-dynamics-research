"""
Main Monte Carlo validation for problem 18.

Plants a fixed calendar-time lead-lag delay theta_true (X leads Y by
theta_true, a fixed fraction of the [0,1] time horizon -- so the *tick*
delay k0 = round(theta_true * n) GROWS with n, the standard asymptotic
regime), adds FIXED-MAGNITUDE additive iid microstructure noise (independent
of n -- the standard Zhang-Mykland-Ait-Sahalia / CKP asymptotic regime),
and for an increasing sequence of sample sizes n:

  (a) runs HRY's own raw, noise-blind contrast estimator on the NOISY data,
  (b) runs the pre-averaged, noise-robustified estimator (this problem's own
      construction) at three pre-averaging bandwidth exponents kn ~ n^gamma,
      gamma in {0.35, 0.5, 0.65} (0.5 = CKP's own covariance-optimal
      bandwidth; the other two probe this note's own bandwidth-vs-delay-
      resolution refinement, Section 4.4 of the note),

and records bias / RMSE (in calendar-time units, theta_hat - theta_true) so
that (i) the raw estimator's failure to improve with n can be checked
directly, and (ii) the pre-averaged estimator's empirical RMSE-vs-n slope
can be checked against the derived rate.

All numbers below are written to results/p18_rate_results.json; nothing is
hand-transcribed into the note.
"""
import json
import time

import numpy as np

from p18_lib import simulate_leadlag, add_noise, hry_contrast_raw, preaveraged_contrast

OUT = "results/p18_rate_results.json"

THETA_TRUE = 0.05
SIGMA1, SIGMA2, RHO = 1.0, 1.0, 0.6
OMEGA = 0.05          # fixed noise std, independent of n
N_VALUES = [2000, 4000, 8000, 16000, 32000, 64000, 128000]
REPS = 400
GAMMAS = [0.35, 0.5, 0.65]
KN_CONST = 2.0
SEED = 20260814

# a point (n, gamma) is in the "clean" asymptotic regime used for the
# headline rate fit only once kn < k0 (pre-averaging window narrower than
# the delay being estimated -- see the note, Section 4.3, for why points
# with kn >= k0 are excluded from the quantitative slope fit).


def kn_for(n, gamma):
    return max(4, int(round(KN_CONST * n ** gamma)))


def run_n(n, rng):
    k0 = int(round(THETA_TRUE * n))
    m_max = max(300, 6 * k0)
    kns = {g: kn_for(n, g) for g in GAMMAS}

    err_raw = np.empty(REPS)
    err_pa = {g: np.empty(REPS) for g in GAMMAS}

    for r in range(REPS):
        dX, dY = simulate_leadlag(n, k0, SIGMA1, SIGMA2, RHO, m_search=m_max, rng=rng)
        dXt, dYt = add_noise(dX, dY, OMEGA, OMEGA, rng)

        c_raw = hry_contrast_raw(dXt, dYt, m_max=m_max, m_min=0)
        m_hat_raw = int(np.argmax(np.abs(c_raw)))
        err_raw[r] = (m_hat_raw - k0) / n

        for g in GAMMAS:
            kn = kns[g]
            c_pa = preaveraged_contrast(dXt, dYt, kn, m_max=m_max, m_min=0)
            m_hat_pa = int(np.argmax(np.abs(c_pa)))
            err_pa[g][r] = (m_hat_pa - k0) / n

    def stats(err):
        return {
            "bias": float(np.mean(err)),
            "rmse": float(np.sqrt(np.mean(err ** 2))),
            "std": float(np.std(err)),
            "mean_abs_err": float(np.mean(np.abs(err))),
            "median_abs_err": float(np.median(np.abs(err))),
        }

    result = {
        "n": n,
        "k0": k0,
        "m_max": m_max,
        "kn": kns,
        "raw": stats(err_raw),
        "preaveraged": {str(g): stats(err_pa[g]) for g in GAMMAS},
    }
    return result


def main():
    rng = np.random.default_rng(SEED)
    results = []
    t_start = time.time()
    for n in N_VALUES:
        t0 = time.time()
        res = run_n(n, rng)
        dt = time.time() - t0
        res["wall_time_sec"] = dt
        results.append(res)
        print(f"n={n:6d}  k0={res['k0']:5d}  kn(gamma=0.5)={res['kn'][0.5]:4d}  "
              f"raw RMSE={res['raw']['rmse']:.5f}  "
              f"PA(0.35) RMSE={res['preaveraged']['0.35']['rmse']:.5f}  "
              f"PA(0.5) RMSE={res['preaveraged']['0.5']['rmse']:.5f}  "
              f"PA(0.65) RMSE={res['preaveraged']['0.65']['rmse']:.5f}  "
              f"[{dt:.1f}s]")

    # --- rate-matching regressions: log(RMSE) vs log(n) ---
    # Only points with kn < k0 (pre-averaging window narrower than the
    # planted delay itself) are used for the quantitative slope fit -- see
    # the note, Section 4.3, for why kn >= k0 is an edge regime outside the
    # derivation's own assumptions (not a fitting convenience: it is checked
    # per (n, gamma) below and the excluded points are reported explicitly).
    def slope_fit(ns_arr, rmses_arr):
        ns_arr = np.asarray(ns_arr, dtype=float)
        rmses_arr = np.asarray(rmses_arr, dtype=float)
        mask = rmses_arr > 0
        ns_arr, rmses_arr = ns_arr[mask], rmses_arr[mask]
        if ns_arr.shape[0] < 3:
            return None
        x = np.log(ns_arr)
        y = np.log(rmses_arr)
        A = np.vstack([x, np.ones_like(x)]).T
        slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
        yhat = A @ np.array([slope, intercept])
        ss_res = np.sum((y - yhat) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
        return float(slope), float(intercept), float(r2), int(ns_arr.shape[0])

    all_ns = [r["n"] for r in results]
    slopes = {}
    slopes["raw_all_n"] = slope_fit(all_ns, [r["raw"]["rmse"] for r in results])
    for g in GAMMAS:
        clean_ns, clean_rmse, excluded = [], [], []
        for r in results:
            kn_g = r["kn"][g]
            if kn_g < r["k0"]:
                clean_ns.append(r["n"])
                clean_rmse.append(r["preaveraged"][str(g)]["rmse"])
            else:
                excluded.append(r["n"])
        fit = slope_fit(clean_ns, clean_rmse)
        slopes[f"preaveraged_gamma_{g}_clean_regime"] = fit
        slopes[f"preaveraged_gamma_{g}_excluded_n_kn_ge_k0"] = excluded
        # also report the all-n fit for comparison/honesty
        slopes[f"preaveraged_gamma_{g}_all_n"] = slope_fit(all_ns, [r["preaveraged"][str(g)]["rmse"] for r in results])

    def fmt_slope(v):
        if v is None:
            return {"slope": None, "intercept": None, "r2": None, "n_points": None}
        if isinstance(v, list):
            return v
        return {"slope": v[0], "intercept": v[1], "r2": v[2], "n_points": v[3]}

    summary = {
        "config": {
            "theta_true": THETA_TRUE, "sigma1": SIGMA1, "sigma2": SIGMA2, "rho": RHO,
            "omega": OMEGA, "n_values": N_VALUES, "reps": REPS, "gammas": GAMMAS,
            "kn_const": KN_CONST, "seed": SEED,
        },
        "per_n": results,
        "loglog_slopes_rmse_vs_n": {
            "note": "fit log(RMSE) = slope*log(n) + intercept via OLS. 'clean_regime' fits use "
                    "only (n,gamma) points where kn < k0 (see note Sec 4.3 for why this is the "
                    "derivation's own scope); 'all_n' fits use every point for comparison/honesty. "
                    "Theory (Sec 4.2's upper-bound argument) predicts slope <= (gamma-1) "
                    "(-0.65 at gamma=0.35, -0.5 at gamma=0.5, -0.35 at gamma=0.65) for the "
                    "pre-averaged estimator, and no systematic improvement (slope ~ 0 or worse) "
                    "for the noise-blind raw estimator.",
            "slopes": {k: fmt_slope(v) for k, v in slopes.items()},
        },
        "total_wall_time_sec": time.time() - t_start,
    }

    with open(OUT, "w") as f:
        json.dump(summary, f, indent=2)

    print("\n--- log-log slope fits (log RMSE vs log n) ---")
    for k, v in slopes.items():
        fv = fmt_slope(v)
        if isinstance(fv, list):
            print(f"{k:40s} excluded n = {fv}")
        elif fv["slope"] is None:
            print(f"{k:40s} insufficient clean points")
        else:
            print(f"{k:40s} slope={fv['slope']:+.3f}  intercept={fv['intercept']:+.3f}  "
                  f"R^2={fv['r2']:.4f}  (n_points={fv['n_points']})")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
