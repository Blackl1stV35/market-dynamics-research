"""
Problem 20 -- independent-referee round (2026-09-25): finding 4 (MATERIAL) and the minor items.

FINDING 4.  Attempt 3 reported that DRO-Kelly's "certified bet is about zero on all 6 real series"
independently cross-validates this project's "no demonstrated edge" conclusions.  The referee's
argument, checked here: the ambiguity set is a W_1 ball of radius r (Theorem D) in LOG-RETURN
space, r ~ 1e-3 per hour.  Translating EVERY sample point down by r is a feasible move (W_1 cost
exactly r) and phi_f(x)=log(1+f(e^x-1)) is increasing, so
        V(f) := inf_{Q in ball} E_Q[phi_f(X)]  <=  E_Phat[phi_f(X - r)].
phi_f is concave in f with phi_0 = 0, so if the f-derivative at 0 is negative,
E_Phat[e^{X-r}] - 1 <= 0  <=>  r >= log E_Phat[e^X],  then V(f) < 0 for every f > 0 and the certified
optimum is f = 0 whatever the data are.  For hourly gold log E[e^X] ~ 3e-5 while r ~ 1e-3: the
radius is 25-40x the per-period mean.  The rule therefore returns "bet nothing" for ANY strategy
whose per-period growth is below ~r, real or not -- it has no power to detect or cross-validate the
absence of an edge.  Section 1 shows this with a synthetic POWER TEST (known genuine drift, actual
Theorem-D radius from the sample); section 2 repeats it at the synthetic scale of attempt 3 section
5.2; section 3 re-checks the note-3 section 3.1 wording about the "naive" Kelly duality.

MINOR ITEMS checked here: (4) probability that the data-driven threshold falls below the Pareto
onset (theorem D's unbudgeted event); (5) unconditional vs conditional-on-finite coverage of
attempt 2's Student-t sweep; (6) Theorem C's "exponent matches to 3 decimals" is an algebraic
identity, not confirmation of tightness.

All numbers quoted in the note come from `results/p20_referee_round_dro_kelly_and_minor.json`.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import ctypes
try:  # BELOW_NORMAL_PRIORITY_CLASS
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass

import json
import sys
import time

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p20_attempt2_data_driven_envelope as a2  # noqa: E402
from p20_attempt2_data_driven_envelope import data_driven_radius, TwoSidedPareto  # noqa: E402
from p20_attempt3_robust_sizing_rule import (  # noqa: E402
    plain_kelly_optimal_f, dro_kelly_optimal_f, dro_kelly_worst_case_value, dro_kelly_naive_wrong_value,
    solve_T_star, phi_kelly, brute_force_transport_extremum,
)

RESULTS_PATH = os.path.join(HERE, "results", "p20_referee_round_dro_kelly_and_minor.json")
BETA = 0.10


def certified(f_dro, v_dro):
    return bool(f_dro > 1e-3 and v_dro > 0)


def power_test_hourly_scale(n_reps=30):
    """Student-t(4) 'hourly gold-like' returns (sigma=2.33e-3, the measured hourly std), genuine
    per-hour drift mu, K1=K2=4000, k=266 (attempt 3's real-data settings), actual Theorem-D radius."""
    rng = np.random.default_rng(90210)
    sigma, nu = 2.33e-3, 4.0
    scale = sigma / np.sqrt(nu / (nu - 2.0))
    rows = []
    for mu in (0.0, 5e-5, 1e-4, 3e-4, 1e-3, 2e-3, 4e-3, 8e-3):
        rr, fd, fp, cert, shift_forces_zero, gd = [], [], [], 0, 0, []
        for _ in range(n_reps):
            x = mu + scale * rng.standard_t(nu, size=8000)
            x1, x2 = x[:4000], x[4000:]
            r, _, _ = data_driven_radius(x1, x2, 266, BETA)
            f_p, _ = plain_kelly_optimal_f(x2)
            f_d, v_d, _ = dro_kelly_optimal_f(x2, r)
            rr.append(r); fd.append(f_d); fp.append(f_p); gd.append(v_d)
            cert += certified(f_d, v_d)
            shift_forces_zero += int(np.mean(np.exp(x2 - r)) - 1.0 <= 0.0)
        # REFEREE-2 2026-09-25 (comment only): sqrt(8760) is a CALENDAR-hour annualisation.  sigma = 2.33e-3 agrees with the
        # 2020-2026 REAL-hour sd (2.3356e-3), and gold has about 5,889 real hours a year, so the coherent factor is sqrt(5889)
        # (~76.7, versus 93.6): the values below are ~22% higher than on that basis.  Both bases are tabulated in
        # p20_referee_round2_minor_checks.py / results/p20_referee_round2_minor_checks.json.  The JSON key keeps its round-1 name.
        rows.append({"mu_per_hour": mu, "annualised_sharpe_hourly_x_sqrt8760": mu / sigma * np.sqrt(8760.0),
                     "median_theorem_D_radius": float(np.median(rr)), "median_plain_kelly_f": float(np.median(fp)),
                     "median_dro_kelly_f": float(np.median(fd)), "median_dro_kelly_certified_growth": float(np.median(gd)),
                     "frac_reps_with_certified_positive_bet": cert / n_reps,
                     "frac_reps_where_shift_argument_alone_forces_f_star_0": shift_forces_zero / n_reps,
                     "mu_over_median_radius": float(mu / np.median(rr))})
    return {"sigma_per_hour": sigma, "t_df": nu, "K1": 4000, "K2": 4000, "k": 266, "n_reps": n_reps, "rows": rows}


def power_test_pareto_scale(n_reps=60):
    """Attempt 3 section 5.2's own synthetic setting (two-sided Pareto(2.5), x_m=1, K1=K2=1500, k=80) with a
    genuine positive drift added: does DRO-Kelly 'recover the true answer' only because the truth was 0?"""
    rng = np.random.default_rng(31337)
    a2.rng = np.random.default_rng(31338)
    law = TwoSidedPareto(2.5)
    rows = []
    for mu in (0.0, 0.05, 0.2, 0.5, 1.0, 3.0):
        rr, fd, fp, cert = [], [], [], 0
        for _ in range(n_reps):
            x = law.sample(3000) + mu
            x1, x2 = x[:1500], x[1500:]
            r, _, _ = data_driven_radius(x1, x2, 80, BETA)
            if not np.isfinite(r):
                continue
            f_p, _ = plain_kelly_optimal_f(x2)
            f_d, v_d, _ = dro_kelly_optimal_f(x2, r)
            rr.append(r); fd.append(f_d); fp.append(f_p); cert += certified(f_d, v_d)
        n = max(1, len(rr))
        rows.append({"true_drift_mu": mu, "n_finite": len(rr), "median_radius": float(np.median(rr)),
                     "median_plain_kelly_f": float(np.median(fp)), "median_dro_kelly_f": float(np.median(fd)),
                     "frac_certified_positive_bet": cert / n})
    return {"law": "two-sided Pareto(2.5), x_m=1, plus drift mu", "K1": 1500, "K2": 1500, "k": 80, "rows": rows}


def naive_kelly_wording_check():
    """Attempt 3 section 3.1: 'the naive Kelly duality E_Phat[phi]-delta is WRONG'.  phi_f is 1-Lipschitz, so
    E_Q[phi] >= E_Phat[phi] - delta for EVERY Q in the ball: the naive quantity is a VALID BUT LOOSE lower bound
    on the infimum, not an incorrect certificate.  What is wrong is the claim that it EQUALS the infimum.
    Check on the 3-atom example (uniform {0,1,2}, delta=0.5, f=0.5) with (i) the censoring formula, (ii) the
    brute-force LP, (iii) many random feasible pure-transport perturbations Q."""
    x = np.array([0.0, 1.0, 2.0]); f, delta = 0.5, 0.5
    Ts = solve_T_star(x, delta)
    tight = dro_kelly_worst_case_value(x, f, Ts)
    naive = dro_kelly_naive_wrong_value(x, f, delta)
    lp = brute_force_transport_extremum(x, np.full(3, 1 / 3), lambda y: phi_kelly(f, y), delta,
                                        grid_lo=-30.0, grid_hi=3.0, n_grid=6000, sense="min")
    rng = np.random.default_rng(5150)
    vals = []
    for _ in range(200_000):
        s = rng.normal(size=3)
        s = s / (np.abs(s).sum() / 3.0) * delta * rng.uniform(0.0, 1.0)  # transport cost (1/3) sum|s_i| <= delta
        vals.append(float(np.mean(phi_kelly(f, x + s))))
    vals = np.array(vals)
    return {"T_star": float(Ts), "tight_infimum_censoring_formula": float(tight), "naive_E_phat_phi_minus_delta": float(naive),
            "brute_force_LP_infimum": float(lp), "mean_phi_at_P_hat": float(np.mean(phi_kelly(f, x))),
            "min_over_200k_random_feasible_shifts": float(vals.min()),
            "all_random_feasible_shifts_above_naive_bound": bool((vals >= naive - 1e-12).all()),
            "all_random_feasible_shifts_above_tight_infimum": bool((vals >= tight - 1e-9).all()),
            "naive_is_valid_lower_bound_but_gap_to_infimum": float(tight - naive)}


def threshold_below_onset_table():
    """Theorem D's budget omits P(T < T_0), T_0 = onset of exact Pareto behaviour, T = the (k+1)-th largest |X| of
    split 1.  T >= T_0 iff at least k+1 of the K1 draws have |X| >= T_0, so P(T<T_0) = P(Bin(K1,q0) <= k),
    q0 = P(|X| >= T_0)."""
    rows = []
    for K1, k in ((1500, 80), (2000, 100), (4000, 266)):
        for q0 in (1.0, 0.20, 0.10, 0.08, k / K1, 0.05, 0.03):
            rows.append({"K1": K1, "k": k, "q0=P(|X|>=T0)": q0, "k/K1": k / K1,
                         "P_T_below_onset": float(stats.binom.cdf(k, K1, q0))})
    return rows


def studentt_conditional_vs_unconditional():
    d = json.load(open(os.path.join(HERE, "results", "p20_attempt2_data_driven_envelope.json")))
    out = []
    for r in d["experiment_2_student_t_stress_sweep"]:
        n = r["n_reps"]; nf = r["n_finite_replications"]; cf = r["coverage_among_finite_radius_reps"]
        out.append({"label": r["label"], "n_reps": n, "n_finite": nf, "frac_vacuous": r["frac_vacuous_alpha_L_leq_1"],
                    "coverage_among_finite": cf,
                    "coverage_unconditional_vacuous_counts_as_covered": r["empirical_coverage_including_vacuous"],
                    "confident_wrong_rate_over_all_reps": (nf * (1 - cf) / n) if cf is not None else None})
    return out


def theorem_c_exponent_is_algebraic():
    d = json.load(open(os.path.join(HERE, "results", "p20_theorem_c_envelope_radius.json")))
    rows = d["experiment_2_optimal_T_radius_by_K"]
    K = np.array([r["K"] for r in rows], float); R = np.array([r["mean_radius"] for r in rows])
    W = np.array([r["mean_true_W1"] for r in rows])
    alpha, c0, beta = 2.5, 1.2, 0.1
    eps = np.sqrt(np.log(2 / beta) / (2 * K)); T = c0 * eps ** (-1 / alpha)
    bulk = 2 * T * eps
    emp = 2 * 0.5 * T ** (1 - alpha) / (alpha - 1)      # E[(X-T)_+]+E[(-T-X)_+] for two-sided Pareto(2.5), x_m=1, T>=1
    env = 2 * c0 ** alpha * T ** (1 - alpha) / (alpha - 1)
    E = bulk + emp + env
    return {"K": K.tolist(), "T_star": T.tolist(), "simulated_mean_radius": R.tolist(),
            "closed_form_expected_radius": E.tolist(),
            "max_rel_diff_sim_vs_closed_form": float(np.max(np.abs(R - E) / E)),
            "fitted_exponent_simulated": float(np.polyfit(np.log(K), np.log(R), 1)[0]),
            "fitted_exponent_closed_form_expectation": float(np.polyfit(np.log(K), np.log(E), 1)[0]),
            "predicted_exponent": -(alpha - 1) / (2 * alpha),
            "mean_true_W1": W.tolist(), "fitted_exponent_true_W1": float(np.polyfit(np.log(K), np.log(W), 1)[0]),
            "radius_over_true_W1": (R / W).tolist(),
            "note": "every term of r_K(T*_K) scales exactly as K^{-(alpha0-1)/(2 alpha0)} in expectation for a law that is exactly "
                    "Pareto beyond x_m<=T*, so the fitted exponent matching -0.3 checks the implementation, not the theorem or its tightness"}


def main():
    t0 = time.time()
    out = {}
    print("1. hourly-scale power test ...")
    out["power_test_hourly_scale"] = power_test_hourly_scale()
    for r in out["power_test_hourly_scale"]["rows"]:
        print(f"   mu={r['mu_per_hour']:.0e} Sharpe~{r['annualised_sharpe_hourly_x_sqrt8760']:.1f} r~{r['median_theorem_D_radius']:.2e} "
              f"plain f={r['median_plain_kelly_f']:.3f} DRO f={r['median_dro_kelly_f']:.4f} certified={r['frac_reps_with_certified_positive_bet']:.2f}")
    print("2. Pareto-scale power test ...")
    out["power_test_pareto_scale"] = power_test_pareto_scale()
    for r in out["power_test_pareto_scale"]["rows"]:
        print("  ", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print("3. naive-Kelly wording check ...")
    out["naive_kelly_wording_check"] = naive_kelly_wording_check()
    print("  ", json.dumps(out["naive_kelly_wording_check"]))
    out["threshold_below_onset"] = threshold_below_onset_table()
    out["studentt_conditional_vs_unconditional"] = studentt_conditional_vs_unconditional()
    for r in out["studentt_conditional_vs_unconditional"]:
        print("  ", r["label"], "finite", r["n_finite"], "cov_fin", r["coverage_among_finite"], "uncond", r["coverage_unconditional_vacuous_counts_as_covered"],
              "conf-wrong", r["confident_wrong_rate_over_all_reps"])
    out["theorem_c_exponent"] = theorem_c_exponent_is_algebraic()
    print("  Theorem C:", {k: out["theorem_c_exponent"][k] for k in ("max_rel_diff_sim_vs_closed_form", "fitted_exponent_simulated",
                                                                     "fitted_exponent_closed_form_expectation", "fitted_exponent_true_W1")})
    out["runtime_seconds"] = time.time() - t0
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2, default=lambda o: str(o))
    print(f"wrote {RESULTS_PATH} ({out['runtime_seconds']:.0f}s)")


if __name__ == "__main__":
    main()
