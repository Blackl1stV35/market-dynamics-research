"""
Problem 20 -- Theorem C: constructive, finite-sample-certified W_1 radius for an unbounded,
heavy-tailed reference distribution, GIVEN a known deterministic tail envelope (not estimated
from the calibration sample). Numerically validated on a synthetic two-sided Pareto dataset.

Setup (matches the note's Theorem C exactly).
  Reference: X = S*Y, S in {-1,+1} w.p. 1/2 each, Y ~ Pareto(alpha_true, x_m) (support Y>=x_m).
  CDF in closed form:
    F(t) = 0.5*(x_m/(-t))^alpha_true      for t <= -x_m
    F(t) = 0.5                             for -x_m < t < x_m
    F(t) = 1 - 0.5*(x_m/t)^alpha_true     for t >= x_m
  Quantile function:
    F^{-1}(u) = -x_m*(2u)^{-1/alpha_true}       for 0 < u <= 0.5
    F^{-1}(u) =  x_m*(2(1-u))^{-1/alpha_true}   for 0.5 < u < 1

  Assumed KNOWN envelope (fixed in advance, not fit to the calibration sample): for a KNOWN
  alpha0 > 1 and c0 > 0 and T >= t0, assume P(X>t) <= (c0/t)^alpha0 and P(X<-t) <= (c0/t)^alpha0
  for all t >= T. (For this synthetic law, this holds with alpha0=alpha_true iff
  c0 >= x_m*(0.5)^{1/alpha_true}; we deliberately also test a MISSPECIFIED c0 that violates
  this, to check the construction actually fails validity when its own hypothesis is false --
  the adversarial self-check the task calls for.)

  Certified radius (Theorem C, DKW/Massart two-sided bound + exact tail-integral identities +
  the known envelope, NO estimation of tail behaviour from data at any point):
    r_K(beta) = 2*T*eps_K(beta)
              + (1/K) sum_i (X_i - T)_+ + (1/K) sum_i (-T - X_i)_+          [exact, from data]
              + 2 * c0^alpha0 * T^(1-alpha0) / (alpha0 - 1)                  [deterministic]
    eps_K(beta) = sqrt(ln(2/beta) / (2K))                                    [Massart's DKW bound]

  Claim: P^K( W_1(P_hat_K, P) <= r_K(beta) ) >= 1 - beta, whenever P is in the envelope class.

True W_1 is computed EXACTLY (not by discretisation), via a closed-form per-order-statistic
decomposition of W_1(P_hat_K, P) = integral_R |F_hat_K(x) - F(x)| dx, using the closed-form
antiderivative E[(a-X)_+] of F (see E_a_minus_X_plus below). REVISION 2026-09-23 (adversarial
verification round): the original version of this script used a coarse Riemann-sum
discretisation of integral_0^1 |F_hat_K^{-1}(u)-F^{-1}(u)| du with 20*K grid points, which
independent verification found understates true W_1 by 1-2% at alpha=2.5 but by 12-14% at
alpha=1.5 and up to ~76% at alpha=1.05 (worse precisely where it mattered most). Replaced with
the exact closed form below, cross-checked against scipy.integrate.quad to 8-10 decimal places
at alpha in {1.05, 1.5} (see scratchpad test, not committed --- this is now the sole method).
"""
import json
import numpy as np

rng = np.random.default_rng(20260923)
RESULTS_PATH = "results/p20_theorem_c_envelope_radius.json"

ALPHA_TRUE = 2.5
X_M = 1.0
BETA = 0.10


def sample_two_sided_pareto(k, alpha=ALPHA_TRUE, x_m=X_M):
    s = rng.choice([-1.0, 1.0], size=k)
    y = (rng.pareto(alpha, size=k) + 1.0) * x_m  # numpy's pareto is Lomax; shift to Pareto-I
    return s * y


def quantile_two_sided_pareto(u, alpha=ALPHA_TRUE, x_m=X_M):
    u = np.asarray(u, dtype=float)
    out = np.empty_like(u)
    left = u <= 0.5
    out[left] = -x_m * (2.0 * u[left]) ** (-1.0 / alpha)
    out[~left] = x_m * (2.0 * (1.0 - u[~left])) ** (-1.0 / alpha)
    return out




def eps_dkw(K, beta):
    return np.sqrt(np.log(2.0 / beta) / (2.0 * K))


def required_c0_min(alpha=ALPHA_TRUE, x_m=X_M):
    """Smallest c0 (at alpha0=alpha_true) for which the envelope actually dominates this
    synthetic law's true tail for all t>=x_m: (c0/t)^alpha >= 0.5*(x_m/t)^alpha
    <=> c0 >= x_m*0.5^(1/alpha)."""
    return x_m * (0.5 ** (1.0 / alpha))


def radius(x_sorted, K, T, alpha0, c0, beta):
    eps = eps_dkw(K, beta)
    right_tail_empirical = np.mean(np.maximum(x_sorted - T, 0.0))
    left_tail_empirical = np.mean(np.maximum(-T - x_sorted, 0.0))
    envelope_term = 2.0 * (c0 ** alpha0) * (T ** (1.0 - alpha0)) / (alpha0 - 1.0)
    return 2.0 * T * eps + right_tail_empirical + left_tail_empirical + envelope_term, {
        "bulk_dkw_term": 2.0 * T * eps,
        "empirical_tail_terms": right_tail_empirical + left_tail_empirical,
        "envelope_term": envelope_term,
    }


def E_a_minus_X_plus(a, alpha=ALPHA_TRUE, x_m=X_M):
    """Closed form for E[(a-X)_+] = integral_{-infty}^a F(x) dx, X two-sided Pareto(alpha,x_m).
    Vectorized over a. Derived and cross-checked against scipy.integrate.quad (agrees to
    8-10 decimal places, including at alpha as low as 1.05) -- see module docstring."""
    a = np.atleast_1d(np.asarray(a, dtype=float))
    out = np.empty_like(a)
    left = a <= -x_m
    mid = (a > -x_m) & (a <= x_m)
    right = a > x_m
    out[left] = 0.5 * x_m ** alpha * np.abs(a[left]) ** (1.0 - alpha) / (alpha - 1.0)
    out[mid] = 0.5 * x_m / (alpha - 1.0) + 0.5 * (a[mid] + x_m)
    out[right] = a[right] + 0.5 * x_m ** alpha * a[right] ** (1.0 - alpha) / (alpha - 1.0)
    return out


def true_w1(x_sorted, K, alpha=ALPHA_TRUE, x_m=X_M):
    """EXACT W_1(P_hat_K, P) = integral_R |F_hat_K(x)-F(x)| dx against the TRUE data-generating
    law (alpha = the actual generating shape, which may differ from the alpha0 assumed by the
    radius construction being tested). Decomposes into: (i) K-1 exact per-interval integrals
    between consecutive order statistics, each split at the exact crossing point x* where
    F(x*) equals that interval's F_hat_K level, using E_a_minus_X_plus as the antiderivative
    of F; (ii) the two exact outer-tail integrals beyond X_(1) and X_(K)."""
    j = np.arange(1, K)                       # levels j=1..K-1 (F_hat_K = j/K between order stats)
    Xj, Xj1 = x_sorted[:-1], x_sorted[1:]      # X_(j), X_(j+1), 0-indexed
    p = j / K
    xstar = np.clip(quantile_two_sided_pareto(p, alpha=alpha, x_m=x_m), Xj, Xj1)
    E_Xj = E_a_minus_X_plus(Xj, alpha, x_m)
    E_Xj1 = E_a_minus_X_plus(Xj1, alpha, x_m)
    E_xstar = E_a_minus_X_plus(xstar, alpha, x_m)
    part_below = p * (xstar - Xj) - (E_xstar - E_Xj)          # integral of (p - F) on [Xj, xstar]
    part_above = (E_Xj1 - E_xstar) - p * (Xj1 - xstar)        # integral of (F - p) on [xstar, Xj1]
    inner = np.sum(part_below + part_above)
    left_tail = E_a_minus_X_plus(x_sorted[0], alpha, x_m)[0]        # integral_{-inf}^{X_(1)} F
    right_tail = E_a_minus_X_plus(-x_sorted[-1], alpha, x_m)[0]     # integral_{X_(K)}^{inf} (1-F)
    return float(inner + left_tail + right_tail)


def optimal_T(K, beta, alpha0, c0):
    """T* minimizing the deterministic part of r_K (bulk DKW term + envelope term), derived
    in closed form in the note: T* = c0 * eps_K(beta)^(-1/alpha0)."""
    eps = eps_dkw(K, beta)
    return c0 * eps ** (-1.0 / alpha0)


def run_coverage_experiment(K, T, alpha0, c0, n_reps, label, alpha_data=ALPHA_TRUE):
    """alpha_data = the TRUE data-generating shape; alpha0 = the shape ASSUMED by the radius
    construction. They match in Experiments 1-2 (testing scale/c0 misspecification only) and
    deliberately differ in Experiment 3 (testing shape/alpha0 misspecification)."""
    covered = 0
    r_list, w1_list = [], []
    for _ in range(n_reps):
        x = sample_two_sided_pareto(K, alpha=alpha_data)
        x.sort()
        r, _ = radius(x, K, T, alpha0, c0, BETA)
        w1 = true_w1(x, K, alpha=alpha_data)
        covered += int(w1 <= r)
        r_list.append(r)
        w1_list.append(w1)
    r_arr, w1_arr = np.array(r_list), np.array(w1_list)
    return {
        "label": label, "K": K, "T": T, "alpha0": alpha0, "c0": c0,
        "alpha_data": alpha_data, "n_reps": n_reps,
        "empirical_coverage": covered / n_reps,
        "target_coverage": 1.0 - BETA,
        "mean_radius": float(r_arr.mean()),
        "mean_true_W1": float(w1_arr.mean()),
        "mean_radius_over_mean_true_W1": float(r_arr.mean() / w1_arr.mean()),
    }


def main():
    out = {"alpha_true": ALPHA_TRUE, "x_m": X_M, "beta": BETA}
    c0_min = required_c0_min()
    out["required_c0_min_for_validity_at_alpha0_eq_alpha_true"] = c0_min

    # --- Experiment 1: coverage under correctly-specified, tight, and misspecified envelopes ---
    K1, T1, n_reps1 = 2000, 5.0, 2000
    exp1 = []
    exp1.append(run_coverage_experiment(K1, T1, ALPHA_TRUE, 1.2, n_reps1,
                                         "correctly_specified_c0_with_margin (c0=1.2)"))
    exp1.append(run_coverage_experiment(K1, T1, ALPHA_TRUE, c0_min, n_reps1,
                                         "borderline_tight_c0 (c0=c0_min)"))
    exp1.append(run_coverage_experiment(K1, T1, ALPHA_TRUE, 0.3, n_reps1,
                                         "deliberately_misspecified_c0 (c0=0.3 < c0_min)"))
    out["experiment_1_coverage_by_envelope_specification"] = exp1

    # --- Experiment 2: does a fixed T leave an irreducible floor as K grows, and does the
    #     closed-form optimal T_K recover a shrinking radius? ---
    Ks = [500, 2000, 8000, 32000]
    n_reps2 = 500
    c0_fixed = 1.2
    exp2_fixedT, exp2_optimalT = [], []
    for K in Ks:
        exp2_fixedT.append(run_coverage_experiment(K, T1, ALPHA_TRUE, c0_fixed, n_reps2,
                                                     f"fixed_T={T1}_K={K}"))
        T_opt = optimal_T(K, BETA, ALPHA_TRUE, c0_fixed)
        exp2_optimalT.append(run_coverage_experiment(K, T_opt, ALPHA_TRUE, c0_fixed, n_reps2,
                                                       f"optimal_T={T_opt:.3f}_K={K}"))
    out["experiment_2_fixed_T_radius_by_K"] = exp2_fixedT
    out["experiment_2_optimal_T_radius_by_K"] = exp2_optimalT
    out["experiment_2_optimal_T_schedule"] = [
        {"K": K, "T_opt": optimal_T(K, BETA, ALPHA_TRUE, c0_fixed)} for K in Ks
    ]

    # predicted asymptotic rate exponent for the optimal-T radius: -(alpha0-1)/(2*alpha0)
    predicted_exponent = -(ALPHA_TRUE - 1.0) / (2.0 * ALPHA_TRUE)
    # empirical exponent from a log-log fit of mean_radius vs K across the optimal-T rows
    logK = np.log(np.array(Ks, dtype=float))
    logR = np.log(np.array([r["mean_radius"] for r in exp2_optimalT]))
    # NOTE 2026-09-25 (referee round): for a law that is exactly Pareto beyond x_m <= T*_K, EVERY term
    # of r_K(T*_K) scales exactly as K^{-(alpha0-1)/(2 alpha0)} in expectation (bulk 2T*eps, envelope, and the
    # expectation of the empirical tail term), so this fitted exponent matches -0.3 by algebra.  It checks
    # the implementation of the closed form; it is not an independent confirmation of the rate or of
    # tightness (the true W1 decays like K^-0.457 here, so radius/W1 grows from 5.3 to 10.1 across K).
    empirical_exponent = float(np.polyfit(logK, logR, 1)[0])
    out["optimal_T_radius_rate"] = {
        "predicted_exponent_-(alpha0-1)/(2*alpha0)": predicted_exponent,
        "empirical_log_log_fit_exponent": empirical_exponent,
    }

    # --- Experiment 3: SHAPE (not just scale) misspecification. Data is genuinely heavier-
    #     tailed (alpha_data=1.5, infinite variance: E[(X-T)_+^2] = infinity, so the empirical
    #     tail-sum term itself no longer concentrates at a benign rate and the envelope term's
    #     correctness actually matters) than the shape alpha0 the construction assumes. ---
    alpha_data_heavy = 1.5
    T3, K3, n_reps3 = 5.0, 2000, 3000
    c0_matched = required_c0_min(alpha=alpha_data_heavy) * 1.3   # correctly-shaped, comfortable margin
    exp3 = []
    exp3.append(run_coverage_experiment(
        K3, T3, alpha_data_heavy, c0_matched, n_reps3,
        f"matched_shape_control (alpha0=alpha_data={alpha_data_heavy}, c0={c0_matched:.3f})",
        alpha_data=alpha_data_heavy))
    exp3.append(run_coverage_experiment(
        K3, T3, ALPHA_TRUE, 1.2, n_reps3,
        f"MISMATCHED_shape (alpha_data={alpha_data_heavy}, assumed alpha0={ALPHA_TRUE}, c0=1.2)",
        alpha_data=alpha_data_heavy))
    out["experiment_3_shape_alpha0_misspecification"] = exp3
    out["experiment_3_note"] = (
        "alpha_data=1.5 has infinite variance in (X-T)_+ (E[(X-T)_+^2] requires alpha_data>2 "
        "to be finite), so the empirical tail-sum term in the radius no longer concentrates "
        "at a well-behaved rate on its own -- this is the regime where the deterministic "
        "envelope term is doing real, load-bearing work, unlike Experiment 1 (alpha=2.5, "
        "finite variance) where the empirical term alone already tracked the truth closely "
        "enough that even a wrong c0 (same shape) did not visibly break coverage at these "
        "sample sizes."
    )

    # --- Experiment 4: misspecification SWEEP. Fixes the assumed envelope (alpha0=2.5, c0=1.2,
    #     T=5 -- literally the same "confident" construction from Experiment 1/3) and sweeps the
    #     TRUE data-generating alpha_data from 1.5 down to 1.05, to map where coverage actually
    #     collapses, rather than reporting a single (alpha_data=1.5) point as if it generalized.
    #     Added after independent adversarial verification found the single-point Experiment 3
    #     result ("still 100% coverage") does not generalize to more extreme mismatches. ---
    alpha_data_grid = [1.5, 1.4, 1.3, 1.25, 1.2, 1.15, 1.1, 1.05]
    K4, T4, n_reps4 = 2000, 5.0, 1500
    alpha0_fixed, c0_fixed4 = ALPHA_TRUE, 1.2
    exp4 = []
    for ad in alpha_data_grid:
        exp4.append(run_coverage_experiment(
            K4, T4, alpha0_fixed, c0_fixed4, n_reps4,
            f"sweep_alpha_data={ad}_assumed_alpha0={alpha0_fixed}_c0={c0_fixed4}",
            alpha_data=ad))
    out["experiment_4_misspecification_sweep"] = exp4
    out["experiment_4_note"] = (
        "Fixed assumed envelope (alpha0=2.5, c0=1.2, T=5, K=2000, beta=0.1) throughout; only "
        "the TRUE data-generating alpha_data varies. Maps the actual coverage-collapse boundary "
        "as the mismatch between assumed and true tail shape widens, rather than relying on the "
        "single alpha_data=1.5 point tested in Experiment 3."
    )

    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: v for k, v in out.items() if k not in
                       ("experiment_2_fixed_T_radius_by_K", "experiment_2_optimal_T_radius_by_K")},
                      indent=2))
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
