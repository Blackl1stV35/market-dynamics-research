"""
Analysis 1 (adversarial round 1, numerical half) -- NO simulation of panels; pure
first-principles prediction of what Experiments 2 and 3 SHOULD have measured, compared to
what they actually stored.

Population model of the local estimator (fixed Q, accurate global Qhat, iid Gaussian
noise): the projected coordinate y_2 = sqrt(d_2(t)) f_t2 + N(0, sigma^2), so
E[y_2^2 | t] = d^{alpha2(t/T)} + sigma^2, and the window-mean second moment has
population value  m(u0,h) = mean_{t in window}( d^{alpha2(t/T)} ) + sigma^2.
Predicted population estimator  alphahat*(u0,h) = log(m)/log(d).
Sampling error: y_2^2 is (scaled) chi2_1, so the window mean has relative sd
sqrt(2/T_eff) and alphahat has sampling sd ~ sqrt(2/T_eff)/log(d).
Predicted |error| median = median |N(alphahat* - alpha2(u0), (sqrt(2/T_eff)/log d)^2)|.
"""
import json
import numpy as np

rng = np.random.default_rng(424242)


def pred_median_abs(bias, sd, n=40000):
    z = rng.standard_normal(n) * sd + bias
    return float(np.median(np.abs(z)))


def window_mean_pop(alpha_fn, d, T, u0, h, sigma2):
    u = (np.arange(1, T + 1) - 0.5) / T
    m = np.abs(u - u0) <= h
    return float(np.mean(d ** alpha_fn(u[m])) + sigma2), int(m.sum())


def main():
    out = {}
    # ---- Experiment 2 re-derived from first principles ----
    e2 = json.load(open("results/p24_exp2_smooth_drift_bandwidth_sweep.json"))
    c = e2["config"]
    d, T, sig2 = c["d"], c["T"], c["sigma_e"] ** 2
    a_lo, a_hi, u0 = c["a_lo"], c["a_hi"], c["u0"]
    a_true = a_lo + (a_hi - a_lo) * u0
    fn = lambda u: a_lo + (a_hi - a_lo) * u
    rows = []
    for r in e2["rows"]:
        h = r["h"]
        m, Teff = window_mean_pop(fn, d, T, u0, h, sig2)
        bias_total = np.log(m) / np.log(d) - a_true
        # decomposition: pure smoothing bias (sigma2 -> 0) vs deterministic noise bias
        m0, _ = window_mean_pop(fn, d, T, u0, h, 0.0)
        bias_smooth = np.log(m0) / np.log(d) - a_true
        bias_noise = bias_total - bias_smooth
        sd = np.sqrt(2.0 / Teff) / np.log(d)
        pred = pred_median_abs(bias_total, sd)
        rows.append({"h": h, "T_eff": Teff, "obs_median_abs_err": r["median_abs_err"],
                     "pred_median_abs_err": pred, "bias_total": bias_total,
                     "bias_smoothing_part": bias_smooth, "bias_idiosyncratic_noise_part": bias_noise,
                     "sampling_sd": sd})
    out["exp2"] = rows
    print("EXP2: h, T_eff, observed, predicted, smoothing-bias, noise-bias, sampling-sd")
    for r in rows:
        print(f"{r['h']:.4f} {r['T_eff']:6d} obs={r['obs_median_abs_err']:.5f} pred={r['pred_median_abs_err']:.5f} "
              f"sm={r['bias_smoothing_part']:.5f} nz={r['bias_idiosyncratic_noise_part']:.5f} sd={r['sampling_sd']:.5f}")
    obs = np.array([r["obs_median_abs_err"] for r in rows]); pr = np.array([r["pred_median_abs_err"] for r in rows])
    out["exp2_summary"] = {"corr_obs_pred": float(np.corrcoef(obs, pr)[0, 1]),
                           "median_ratio_obs_over_pred": float(np.median(obs / pr)),
                           "max_ratio": float(np.max(obs / pr)), "min_ratio": float(np.min(obs / pr))}
    print("EXP2 summary:", out["exp2_summary"])

    # smoothing-bias slope in h (pure analytic), and the log(d)-scaling of it
    hs = np.array([0.05, 0.1, 0.2, 0.4])
    smooth = []
    for h in hs:
        m0, _ = window_mean_pop(fn, d, 200000, u0, h, 0.0)
        smooth.append(np.log(m0) / np.log(d) - a_true)
    slope = np.polyfit(np.log(hs), np.log(smooth), 1)[0]
    print("analytic smoothing-bias slope in log h (linear ramp):", slope)
    out["analytic_smoothing_slope_in_h"] = float(slope)

    # ---- Experiment 3 at the jump ----
    e3 = json.load(open("results/p24_exp3_stepfunction_boundary_check.json"))
    c3 = e3["config"]
    d, T, sig2 = c3["d"], c3["T"], c3["sigma_e"] ** 2
    step = lambda u: np.where(u < c3["u_break"], c3["a_lo"], c3["a_hi"])
    jrows = []
    for r in e3["at_jump"]["rows"]:
        h = r["h"]
        m, Teff = window_mean_pop(step, d, T, e3["at_jump"]["u0"], h, sig2)
        jrows.append({"h": h, "obs_median_est": r["median_est"], "pred_est": float(np.log(m) / np.log(d))})
    out["exp3_jump"] = jrows
    print("EXP3 at jump: h, observed median estimate, first-principles prediction")
    for r in jrows:
        print(f"{r['h']:.3f} obs={r['obs_median_est']:.4f} pred={r['pred_est']:.4f}")
    arows = []
    for r in e3["away_from_jump"]["rows"]:
        h = r["h"]
        m, Teff = window_mean_pop(step, d, T, e3["away_from_jump"]["u0"], h, sig2)
        arows.append({"h": h, "obs_median_est": r["median_est"], "pred_est": float(np.log(m) / np.log(d))})
    out["exp3_away"] = arows
    print("EXP3 away from jump:")
    for r in arows:
        print(f"{r['h']:.3f} obs={r['obs_median_est']:.4f} pred={r['pred_est']:.4f}")

    with open("results/p24_analysis1_first_principles.json", "w") as f:
        json.dump(out, f, indent=2)
    print("wrote results/p24_analysis1_first_principles.json")


if __name__ == "__main__":
    main()
