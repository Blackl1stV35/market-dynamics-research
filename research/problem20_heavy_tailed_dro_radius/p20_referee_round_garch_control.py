"""
Problem 20 -- independent-referee round (2026-09-25), findings 1 and 2 (both MATERIAL).

FINDING 2 (what the attempt-4 GARCH law actually is).  `simulate_garch11_t` normalises its
Student-t(2.5) innovations by their INTER-QUARTILE RANGE (1.570), not by their standard
deviation, so Var(z) = [nu/(nu-2)]/IQR^2 = 5/2.465 = 2.03, NOT 1.  The persistence of the
process is therefore a*E[z^2] + b = 0.12*2.03 + 0.85 = 1.09 > 1 (the note said 0.97), so the
process has INFINITE variance; its stationary marginal has a regularly-varying tail whose index
kappa is the positive root of E[(a z^2 + b)^(kappa/2)] = 1 (Kesten-Goldie).  Section B below
solves that equation by quadrature (deterministic, no simulation) and cross-checks it with Hill
estimates on independent 3M-point stationary samples.

FINDING 1 (serial dependence is not what breaks Theorem D there).  Attempt 4 reported that the
naive Theorem D radius "silently undercovers under serial dependence" and that the theta-thinning
correction "helps".  There was no i.i.d. CONTROL with the same marginal law.  Section A adds
exactly that control, on the same simulated series: for each GARCH replication we also form a
random permutation of the SAME K1+K2 values (exactly i.i.d. with the identical marginal law; all
serial dependence destroyed), and run the identical pipeline on both.  Arms:
    orig_naive      Theorem D on the series in time order (attempt 4's "naive")
    shuf_naive      Theorem D on the permuted series (i.i.d., same marginal)
    orig_thin_lhat  attempt 4's correction: thin by l_hat = round(1/theta_hat) (theta_hat from
                    the time-ordered split 1), then Theorem D
    shuf_thin_lhat  the SAME lag applied to the permuted series (there is no dependence left to
                    remove, so any gain here is a pure "smaller effective sample / wider radius" effect)
    orig_thin_2 / shuf_thin_2   fixed lag 2 on each
plus a SECOND, cleaner control ("indep_*" arms): K1+K2 truly independent draws from the same
GARCH stationary law, obtained by running K1+K2 independent paths (vectorised) and keeping one
return per path.  A permutation of one finite window is exchangeable but still carries that
window's own dependence-inflated empirical distribution, so it can UNDERSTATE the dependence
effect; the independent-path sample carries none.  Neither control is perfect (the reference law
is Monte-Carlo and noisy), so both are reported and the dependence effect is bracketed.
Coverage is measured against an independently built Monte-Carlo reference law (3M points;
several independent builds, as attempt 4's own correction box recommends; the reference is noisy
for this law so the meaningful quantities are the PAIRED differences on identical test series).
We report coverage among finite radii (attempt 4's own headline convention), the vacuous
fraction, coverage counting vacuous radii as trivially covered, and the "confident-wrong" rate
P(finite radius AND W1 > r) over all replications.

A third block runs i.i.d. Student-t control laws with tail index near the GARCH kappa at the same
K1=K2=1500, k=80, so the reader can see that the GARCH marginal is a harder case than Student-t
of equal tail index (its tail is far from exactly Pareto at the k used).

All numbers quoted in the note come from `results/p20_referee_round_garch_control.json`.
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
from scipy import stats, integrate, optimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p20_attempt2_data_driven_envelope as a2  # noqa: E402
from p20_attempt2_data_driven_envelope import data_driven_radius, true_w1_generic, TwoSidedStudentT, run_experiment  # noqa: E402
from p20_attempt4_dependent_data_extension import (  # noqa: E402
    simulate_garch11_t, MonteCarloReferenceLaw, naive_and_corrected_radius, estimate_theta_and_lag, thin,
)

RESULTS_PATH = os.path.join(HERE, "results", "p20_referee_round_garch_control.json")
BETA = 0.10
CFG = dict(omega=0.03, a_arch=0.12, b_garch=0.85, nu=2.5)
K1 = K2 = 1500
K = 80
N_REPS = int(os.environ.get("P20_REF_NREPS", 600))
N_REF_BUILDS = int(os.environ.get("P20_REF_BUILDS", 4))
REF_N = int(os.environ.get("P20_REF_N", 3_000_000))


# ----------------------------------------------------------------------------------------
# B. What the simulated law actually is (deterministic)
# ----------------------------------------------------------------------------------------
def law_facts():
    a, b, nu = CFG["a_arch"], CFG["b_garch"], CFG["nu"]
    iqr = stats.t.ppf(0.75, nu) - stats.t.ppf(0.25, nu)
    var_t = nu / (nu - 2.0)
    var_z = var_t / iqr ** 2

    def Eg(fn):
        # E over T~t(nu) of fn(z), z=T/iqr; symmetric in T so 2*int_0^inf
        f = lambda t: fn(t / iqr) * stats.t.pdf(t, nu)
        v1, _ = integrate.quad(f, 0, 50, limit=400)
        v2, _ = integrate.quad(f, 50, np.inf, limit=400)
        return 2.0 * (v1 + v2)

    persist = a * var_z + b
    E_log = Eg(lambda z: np.log(a * z * z + b))
    g = lambda s: Eg(lambda z: (a * z * z + b) ** (s / 2.0)) - 1.0
    grid = np.linspace(0.05, 2.3, 46)
    gv = [g(s) for s in grid]
    sign_changes = [(float(grid[i]), float(grid[i + 1])) for i in range(len(grid) - 1) if gv[i] * gv[i + 1] < 0]
    kappa = optimize.brentq(g, sign_changes[0][0], sign_changes[0][1], xtol=1e-9) if sign_changes else None
    return {"iqr_of_t2.5": float(iqr), "var_t2.5": float(var_t), "var_z_as_simulated": float(var_z),
            "persistence_a_Ez2_plus_b": float(persist), "note_persistence_claimed_0.97": 0.97,
            "E_log_a_z2_plus_b(strict stationarity needs <0)": float(E_log),
            "g(s)=E[(a z^2+b)^(s/2)]-1 sign change brackets": sign_changes,
            "kappa_stationary_marginal_tail_index": None if kappa is None else float(kappa),
            "g_at_s=1": float(g(1.0)), "g_at_s=2": float(g(2.0)),
            "note": "kappa is the Kesten-Goldie tail index of the stationary law of h_t and, for the "
                    "return x_t=sqrt(h_t) z_t, of |x_t| (needs kappa<nu=2.5, true here)."}


def hill(sorted_abs, k):
    u = sorted_abs[-k - 1]
    return float(1.0 / np.mean(np.log(sorted_abs[-k:] / u)))


# ----------------------------------------------------------------------------------------
# A. i.i.d.-marginal control on the same series
# ----------------------------------------------------------------------------------------
ARMS = ["orig_naive", "shuf_naive", "indep_naive", "orig_thin_lhat", "shuf_thin_lhat", "indep_thin_lhat",
        "orig_thin_2", "shuf_thin_2", "indep_thin_2"]


def independent_stationary_draws(m, rng, burn_in=1000):
    """m TRULY i.i.d. draws from (an accurate approximation of) the stationary marginal of the
    same GARCH(1,1)-t law: m INDEPENDENT paths, each run burn_in+1 steps from the same starting
    variance as attempt 4's simulator, one return kept per path.  Vectorised across paths.
    This is the cleanest 'same marginal, no dependence' control: unlike a permutation of a
    finite time-ordered window (which stays exchangeable but keeps that window's own,
    dependence-inflated, empirical distribution), these draws carry no residual dependence."""
    om, a, b, nu = CFG["omega"], CFG["a_arch"], CFG["b_garch"], CFG["nu"]
    iqr = stats.t.ppf(0.75, nu) - stats.t.ppf(0.25, nu)
    H_CAP = 1e8  # same numerical-hygiene cap as simulate_garch11_t
    h = np.full(m, om / max(1e-8, 1 - a - b))
    for _ in range(burn_in + 1):
        x = np.sqrt(h) * (rng.standard_t(nu, size=m) / iqr)
        h = np.minimum(om + a * x * x + b * h, H_CAP)
    return x


def make_tests(n_reps, seed):
    rng = np.random.default_rng(seed)
    tests = []
    theta_orig, theta_shuf = [], []
    hill_diag = {"orig": [], "shuf": [], "indep": []}
    for _ in range(n_reps):
        x = simulate_garch11_t(K1 + K2, rng=rng, **CFG)
        y = rng.permutation(x)
        w = independent_stationary_draws(K1 + K2, rng)
        x1, x2 = x[:K1], x[K1:]
        y1, y2 = y[:K1], y[K1:]
        w1_, w2_ = w[:K1], w[K1:]
        th, lhat, _, _, _ = estimate_theta_and_lag(x1, K)
        ths, _, _, _, _ = estimate_theta_and_lag(y1, K)
        theta_orig.append(th)
        theta_shuf.append(ths)
        arms = {}
        for nm, (s1_, s2_) in (("orig", (x1, x2)), ("shuf", (y1, y2)), ("indep", (w1_, w2_))):
            r_, _, dg_ = data_driven_radius(s1_, s2_, K, BETA)
            arms[f"{nm}_naive"] = (s2_, r_)
            hill_diag[nm].append((dg_["alpha_hill"], dg_["alpha_L"]))
        for name, (s1, s2) in (("orig", (x1, x2)), ("shuf", (y1, y2)), ("indep", (w1_, w2_))):
            for tag, lag in (("thin_lhat", lhat), ("thin_2", 2)):
                out = naive_and_corrected_radius(s1, s2, K, BETA, fixed_lag=lag)
                arms[f"{name}_{tag}"] = (thin(s2, lag), out["r_corrected"])
        tests.append({"arms": arms, "lhat": lhat})
    return tests, theta_orig, theta_shuf, hill_diag


def marginal_validation(seed=31415, n=400):
    """Is the independent-path control really a draw from the same stationary marginal as the
    time-ordered simulator?  Compare pooled |x| quantiles and Hill indices of (i) n independent-path
    samples of size 3000, (ii) n time-ordered windows of size 3000 from attempt 4's own simulator,
    (iii) one 3M-point stationary path (the reference-law construction).  Also the per-window
    Hill(k=80, K1=1500) distribution, which is the statistic Theorem D's alpha_L is built from."""
    rng = np.random.default_rng(seed)
    W = np.concatenate([independent_stationary_draws(K1 + K2, rng) for _ in range(n)])
    X = np.concatenate([simulate_garch11_t(K1 + K2, rng=rng, **CFG) for _ in range(n)])
    R = simulate_garch11_t(3_000_000, rng=rng, **CFG)
    qs = (0.5, 0.9, 0.99, 0.999, 0.9995)
    out = {"n_windows": n, "abs_quantiles": {}}
    for q in qs:
        out["abs_quantiles"][str(q)] = {"independent_paths": float(np.quantile(np.abs(W), q)),
                                        "time_ordered_windows_pooled": float(np.quantile(np.abs(X), q)),
                                        "stationary_3M_path": float(np.quantile(np.abs(R), q))}
    for nm, a in (("independent_paths", W), ("time_ordered_windows_pooled", X), ("stationary_3M_path", R)):
        sa = np.sort(np.abs(a))
        out.setdefault("hill_pooled", {})[nm] = {"k=1%": hill(sa, len(sa) // 100), "k=0.1%": hill(sa, len(sa) // 1000)}

    def hw(x1):
        sx = np.sort(np.abs(x1)); u = sx[-K - 1]
        return float(1.0 / np.mean(np.log(sx[-K:] / u)))
    ho = np.array([hw(X[i * (K1 + K2): i * (K1 + K2) + K1]) for i in range(n)])
    hi = np.array([hw(W[i * (K1 + K2): i * (K1 + K2) + K1]) for i in range(n)])
    out["per_window_hill_k80_K1_1500"] = {
        "time_ordered": {"mean": float(ho.mean()), "median": float(np.median(ho)), "frac_gt_1.3": float((ho > 1.3).mean())},
        "independent": {"mean": float(hi.mean()), "median": float(np.median(hi)), "frac_gt_1.3": float((hi > 1.3).mean())},
        "theoretical_kappa": None}
    return out


def eval_against_reference(tests, ref_law):
    res = {a: {"n": 0, "n_fin": 0, "cov_fin": 0, "cov_all": 0, "wrong_conf": 0} for a in ARMS}
    for t in tests:
        for a in ARMS:
            xs, r = t["arms"][a]
            xs = np.sort(xs)
            w1 = true_w1_generic(xs, len(xs), ref_law.quantile, ref_law.G, ref_law.mean)
            d = res[a]
            d["n"] += 1
            if np.isfinite(r):
                d["n_fin"] += 1
                c = int(w1 <= r)
                d["cov_fin"] += c
                d["cov_all"] += c
                d["wrong_conf"] += 1 - c
            else:
                d["cov_all"] += 1
    out = {}
    for a, d in res.items():
        out[a] = {"coverage_among_finite": d["cov_fin"] / max(1, d["n_fin"]),
                  "frac_vacuous": 1 - d["n_fin"] / d["n"],
                  "coverage_vacuous_counted_covered": d["cov_all"] / d["n"],
                  "confident_wrong_rate": d["wrong_conf"] / d["n"], "n_finite": d["n_fin"]}
    return out


def main():
    t0 = time.time()
    out = {"cfg": CFG, "K1": K1, "K2": K2, "k": K, "beta": BETA, "n_reps": N_REPS,
           "n_reference_builds": N_REF_BUILDS, "reference_size": REF_N}
    print("B. law facts ...")
    out["law_facts"] = law_facts()
    print(json.dumps(out["law_facts"], indent=1))

    print("A. building test series ...")
    tests, th_o, th_s, hill_diag = make_tests(N_REPS, seed=20260925)
    out["per_window_hill_alpha_hat_split1"] = {
        nm: {"mean_alpha_hat": float(np.mean([h[0] for h in v])), "median_alpha_hat": float(np.median([h[0] for h in v])),
             "mean_alpha_L": float(np.mean([h[1] for h in v])), "frac_alpha_L_gt_1": float(np.mean([h[1] > 1.0 for h in v]))}
        for nm, v in hill_diag.items()}
    print("  per-window Hill:", json.dumps(out["per_window_hill_alpha_hat_split1"]))
    print("A0. control validity (marginals) ...")
    out["control_validity"] = marginal_validation()
    out["control_validity"]["per_window_hill_k80_K1_1500"]["theoretical_kappa"] = out["law_facts"]["kappa_stationary_marginal_tail_index"]
    print(json.dumps(out["control_validity"], indent=1))
    out["theta_hat_mean_orig"] = float(np.mean(th_o))
    out["theta_hat_mean_shuffled"] = float(np.mean(th_s))
    out["lhat_hist_orig"] = {int(k): int(v) for k, v in zip(*np.unique([t["lhat"] for t in tests], return_counts=True))}
    print("  theta_hat orig %.3f, shuffled %.3f" % (out["theta_hat_mean_orig"], out["theta_hat_mean_shuffled"]))

    per_build, hill_rows = [], []
    ref_rng = np.random.default_rng(987654321)
    for b in range(N_REF_BUILDS):
        tb = time.time()
        x_ref = simulate_garch11_t(REF_N, rng=ref_rng, **CFG)
        sa = np.sort(np.abs(x_ref))
        hill_rows.append({"build": b, "max_abs": float(sa[-1]),
                          "hill_k300": hill(sa, 300), "hill_k3000": hill(sa, 3000), "hill_k30000": hill(sa, 30000),
                          "excess_kurtosis": float(stats.kurtosis(x_ref))})
        ref = MonteCarloReferenceLaw(x_ref)
        del x_ref, sa
        res = eval_against_reference(tests, ref)
        per_build.append(res)
        del ref
        print(f"  build {b}: " + "  ".join(f"{a}={res[a]['coverage_among_finite']:.3f}(vac {res[a]['frac_vacuous']:.2f})" for a in ARMS)
              + f"  [{time.time()-tb:.0f}s]")
    out["hill_on_stationary_marginal_reference_builds"] = hill_rows

    # D. reference laws built from TRULY independent draws (variance ~ 1/n, unlike a single time-ordered path whose
    #    effective sample size in the far tail is tiny because extremes arrive in long clusters).  This is a much
    #    quieter yardstick for the absolute coverage level; it is more expensive, so fewer/smaller builds.
    n_iid_builds = int(os.environ.get("P20_REF_IID_BUILDS", 2))
    iid_n = int(os.environ.get("P20_REF_IID_N", 1_000_000))
    per_build_iid = []
    iid_rng = np.random.default_rng(555123)
    for b in range(n_iid_builds):
        tb = time.time()
        ref_draws = independent_stationary_draws(iid_n, iid_rng)
        ref = MonteCarloReferenceLaw(ref_draws)
        del ref_draws
        res = eval_against_reference(tests, ref)
        per_build_iid.append(res)
        del ref
        print(f"  iid-reference build {b}: " + "  ".join(f"{a}={res[a]['coverage_among_finite']:.3f}(vac {res[a]['frac_vacuous']:.2f})" for a in ARMS)
              + f"  [{time.time()-tb:.0f}s]")
    out["iid_reference_builds"] = {"n_builds": n_iid_builds, "n_draws_each": iid_n, "per_build": per_build_iid}

    summ = {}
    for a in ARMS:
        summ[a] = {}
        for m in ("coverage_among_finite", "frac_vacuous", "coverage_vacuous_counted_covered", "confident_wrong_rate"):
            v = np.array([pb[a][m] for pb in per_build])
            summ[a][m] = {"mean": float(v.mean()), "std_across_builds": float(v.std(ddof=1)) if len(v) > 1 else None,
                          "per_build": [float(z) for z in v]}
    out["summary_over_reference_builds"] = summ
    # Baseline for "does the correction help beyond simply abstaining more?": a data-INDEPENDENT abstainer that
    # turns a fraction of the naive finite radii into vacuous ones so as to match the corrected arm's vacuity.
    base = {}
    cw0 = summ["orig_naive"]["confident_wrong_rate"]["mean"]
    v0 = summ["orig_naive"]["frac_vacuous"]["mean"]
    for arm in ("orig_thin_lhat", "orig_thin_2"):
        v1 = summ[arm]["frac_vacuous"]["mean"]
        base[arm] = {"vacuity_naive": v0, "vacuity_arm": v1,
                     "confident_wrong_naive": cw0,
                     "confident_wrong_if_random_abstention_at_same_vacuity": float(cw0 * (1 - v1) / (1 - v0)),
                     "confident_wrong_actual": summ[arm]["confident_wrong_rate"]["mean"]}
    out["random_abstention_baseline"] = base
    out["paired_differences_mean_over_builds"] = {
        "dependence_effect_naive (orig_naive - shuf_naive), among finite":
            float(np.mean([pb["orig_naive"]["coverage_among_finite"] - pb["shuf_naive"]["coverage_among_finite"] for pb in per_build])),
        "dependence_effect_naive, vacuous counted covered":
            float(np.mean([pb["orig_naive"]["coverage_vacuous_counted_covered"] - pb["shuf_naive"]["coverage_vacuous_counted_covered"] for pb in per_build])),
        "shortfall_of_iid_shuffled_vs_target_0.90 (among finite)":
            float(np.mean([0.90 - pb["shuf_naive"]["coverage_among_finite"] for pb in per_build])),
        "shortfall_of_orig_vs_target_0.90 (among finite)":
            float(np.mean([0.90 - pb["orig_naive"]["coverage_among_finite"] for pb in per_build])),
        "gain_of_attempt4_correction_on_orig (thin_lhat - naive), among finite":
            float(np.mean([pb["orig_thin_lhat"]["coverage_among_finite"] - pb["orig_naive"]["coverage_among_finite"] for pb in per_build])),
        "gain_of_same_lag_thinning_on_SHUFFLED_iid (thin_lhat - naive), among finite":
            float(np.mean([pb["shuf_thin_lhat"]["coverage_among_finite"] - pb["shuf_naive"]["coverage_among_finite"] for pb in per_build])),
        "gain_thin_2_on_orig, among finite":
            float(np.mean([pb["orig_thin_2"]["coverage_among_finite"] - pb["orig_naive"]["coverage_among_finite"] for pb in per_build])),
        "gain_thin_2_on_shuffled, among finite":
            float(np.mean([pb["shuf_thin_2"]["coverage_among_finite"] - pb["shuf_naive"]["coverage_among_finite"] for pb in per_build])),
    }
    P = out["paired_differences_mean_over_builds"]
    for ctrl in ("shuf", "indep"):
        for conv, key in (("among finite", "coverage_among_finite"), ("vacuous counted covered", "coverage_vacuous_counted_covered"),
                          ("confident-wrong rate", "confident_wrong_rate")):
            P[f"[{ctrl}] dependence effect = orig_naive - {ctrl}_naive, {conv}"] = float(np.mean(
                [pb["orig_naive"][key] - pb[f"{ctrl}_naive"][key] for pb in per_build]))
            P[f"[{ctrl}] thinning at attempt-4 lag l_hat: gain on orig, {conv}"] = float(np.mean(
                [pb["orig_thin_lhat"][key] - pb["orig_naive"][key] for pb in per_build]))
            P[f"[{ctrl}] thinning at the SAME lag on the dependence-free {ctrl} sample: gain, {conv}"] = float(np.mean(
                [pb[f"{ctrl}_thin_lhat"][key] - pb[f"{ctrl}_naive"][key] for pb in per_build]))
    for k_, v in out["paired_differences_mean_over_builds"].items():
        print(f"  {k_}: {v:+.3f}")

    # i.i.d. Student-t controls at the same K1,K2,k, tail index near the GARCH kappa
    print("C. i.i.d. Student-t controls ...")
    a2.rng = np.random.default_rng(777001)
    out["iid_student_t_controls"] = {}
    for nu in (1.5, 1.2, 1.1):
        law = TwoSidedStudentT(nu)
        r = run_experiment(law, K1, K2, K, BETA, N_REPS, f"iid_student_t_nu={nu}_K1=K2=1500_k=80")
        out["iid_student_t_controls"][str(nu)] = r
        print(f"  nu={nu}: coverage among finite={r['coverage_among_finite_radius_reps']} vacuous={r['frac_vacuous_alpha_L_leq_1']:.3f} "
              f"unconditional={r['empirical_coverage_including_vacuous']:.3f}")
        del law

    out["runtime_seconds"] = time.time() - t0
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2, default=lambda o: str(o))
    print(f"wrote {RESULTS_PATH} ({out['runtime_seconds']:.0f}s)")


if __name__ == "__main__":
    main()
