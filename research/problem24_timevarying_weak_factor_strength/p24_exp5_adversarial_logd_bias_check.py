"""
Experiment 5 -- adversarial round 2, numerical (LIGHT / memory-conscious rewrite; the first
draft of this script, d up to 13500 at T=20000 in float64 = 2.2 GB, was cut off by a machine
crash and was also unaffordable on a shared machine).

Purpose: a targeted test of a real error caught during the note's own derivation (note
Section 6, "Correction (bias formula)"). A first pass of the symmetric-kernel bias argument
concluded the smooth-path bias improves to O(h^2) with the log(d) of the estimator's
denominator CANCELLING the log(d) in the cumulant expansion. Re-deriving showed the log(d)
does NOT cancel: leading bias is (log d) * s^2 * h^2 / 6 (more exactly (1/theta) log(sinh x / x),
theta = log d, x = theta*s*h). Experiment 2's slope-2 check (bandwidth sweep AT FIXED d)
cannot distinguish the two, because log(d) is then a constant. This experiment fixes h and
sweeps d, which does distinguish them: corrected formula => bias grows with log d (here
~0.017 -> ~0.025); the original wrong claim => flat in d (~0.003).

Design choices to keep the test clean and cheap:
  * steeper ramp (a_lo=0.50, a_hi=0.80, slope s=0.30) and h=0.45 so the smoothing bias is
    large relative to sampling noise;
  * sigma_e = 0.5 so the (deterministic, d-dependent) idiosyncratic-noise bias
    log(1+sigma^2/d2)/log d, which Analysis 1 showed is a large part of Experiment 2's
    observed "floor", is small (and is in any case included in the first-principles
    prediction, computed from the actual simulated path, not fitted);
  * panel simulated in float32, in row-chunks, T=6000, d <= 5400 (<= ~130 MB);
  * fresh RNG family (Philox) and fresh seeds, independent of Experiments 1-3.
"""
import json
import time
import numpy as np

from p24_common import make_Q

OUT = "results/p24_exp5_adversarial_logd_bias_check.json"


def simulate_light(d, T, alpha_fn, alpha1, sigma_e, seed, chunk=500):
    rng = np.random.Generator(np.random.Philox(seed))
    Q = make_Q(d, 2, seed + 12345).astype(np.float32)
    X = np.empty((T, d), dtype=np.float32)
    u = (np.arange(1, T + 1) - 0.5) / T
    a2 = alpha_fn(u)
    s1 = np.sqrt(np.float64(d) ** alpha1)
    s2 = np.sqrt(np.float64(d) ** a2)
    for i0 in range(0, T, chunk):
        i1 = min(T, i0 + chunk)
        n = i1 - i0
        F = rng.standard_normal((n, 2))
        F[:, 0] *= s1
        F[:, 1] *= s2[i0:i1]
        X[i0:i1] = (F.astype(np.float32) @ Q.T) + (sigma_e * rng.standard_normal((n, d), dtype=np.float32))
    return X, u, a2


def qhat_and_project(X):
    from scipy.sparse.linalg import svds
    U, S, Vt = svds(X, k=2)
    order = np.argsort(-S)
    Qh = Vt[order, :].T.astype(np.float32)
    return (X @ Qh).astype(np.float64)


def run():
    T = 6000
    sigma_e = 0.5
    alpha1 = 1.0
    a_lo, a_hi = 0.50, 0.80
    s = a_hi - a_lo
    u0, h = 0.5, 0.45
    a_true = a_lo + s * u0
    n_seeds = 10
    d_grid = [300, 900, 2700, 5400]
    fn = lambda u: a_lo + s * u

    rows = []
    for d in d_grid:
        signed = []
        for k in range(n_seeds):
            X, u, a2 = simulate_light(d, T, fn, alpha1, sigma_e, seed=777000 + 1009 * k + d)
            Y = qhat_and_project(X)
            del X
            mask = np.abs(u - u0) <= h
            S = (Y[mask].T @ Y[mask]) / mask.sum()
            est = np.sort(np.log(np.clip(np.diag(S), 1e-12, None)) / np.log(d))[::-1]
            signed.append(float(est[1] - a_true))
        theta = np.log(d)
        u_ = (np.arange(1, T + 1) - 0.5) / T
        mk = np.abs(u_ - u0) <= h
        m_full = np.mean(d ** fn(u_[mk])) + sigma_e ** 2
        m_nonoise = np.mean(d ** fn(u_[mk]))
        pred_fp = np.log(m_full) / theta - a_true
        pred_smooth_only = np.log(m_nonoise) / theta - a_true
        x = theta * s * h
        pred_exact_closed = np.log(np.sinh(x) / x) / theta
        pred_quad_corrected = theta * s * s * h * h / 6
        pred_wrong_h2_only = s * s * h * h / 6
        noise_part = pred_fp - pred_smooth_only
        rows.append({
            "d": d, "log_d": float(theta),
            "median_signed_err": float(np.median(signed)),
            "mean_signed_err": float(np.mean(signed)),
            "se_of_mean": float(np.std(signed, ddof=1) / np.sqrt(len(signed))),
            "pred_first_principles_total": float(pred_fp),
            "pred_smoothing_part_exact_sum": float(pred_smooth_only),
            "pred_smoothing_closed_form_(1/theta)log(sinh x/x)": float(pred_exact_closed),
            "pred_smoothing_quadratic_corrected_(logd*s^2h^2/6)": float(pred_quad_corrected),
            "pred_smoothing_WRONG_original_(s^2h^2/6)": float(pred_wrong_h2_only),
            "pred_total_if_original_claim_were_true": float(pred_wrong_h2_only + noise_part),
            "x_theta_s_h": float(x),
            "n_ok": len(signed),
        })
        print(rows[-1], flush=True)

    logd_arr = np.array([r["log_d"] for r in rows])
    mean_arr = np.array([r["mean_signed_err"] for r in rows])
    fit = np.polyfit(logd_arr, mean_arr, 1)
    out = {
        "config": {"T": T, "sigma_e": sigma_e, "alpha1": alpha1, "a_lo": a_lo, "a_hi": a_hi,
                   "u0": u0, "h": h, "n_seeds": n_seeds, "alpha2_u0_true": a_true, "dtype": "float32",
                   "rng": "Philox", "seed_base": 777000},
        "rows": rows,
        "linear_fit_mean_signed_err_vs_logd": {"slope": float(fit[0]), "intercept": float(fit[1])},
        "verdict_rule": ("corrected formula supported iff observed mean signed error rises with "
                          "log d and lies near pred_first_principles_total, and the wrong original "
                          "claim is refuted iff observed values are far above "
                          "pred_total_if_original_claim_were_true."),
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT, " fit slope vs log d:", fit[0])


if __name__ == "__main__":
    t0 = time.time()
    run()
    print("elapsed", time.time() - t0)
