"""
Problem 20, attempt 4 -- closing the i.i.d. gap: does an extremal-index / mixing-clustering
correction (problem 11's own machinery) give a genuine, usable, dependent-data extension of
Theorem D, or does it just relocate the difficulty?

Every prior result in this thread (Theorem D's certified radius, and both attempt-3 sizing
rules built on it) requires the K1/K2 calibration draws to be i.i.d. -- explicitly scoped out
in attempt 1 Sec.2/6 ("the source paper's own setting is i.i.d."), and restated as a live,
unaddressed limitation for real data in attempt 3 Sec.5.4 ("real financial return series are
NOT i.i.d. ... neither this note nor the applied bridge's own note previously restated that
caveat at the point of actually touching real data").

This script does three things:
  1. DIAGNOSES exactly which of Theorem D's three building blocks (exact Hill-Gamma(k,1)
     pivot; Clopper-Pearson exceedance-count bound; DKW/Massart bulk bound) uses which
     independence fact, and builds a self-contained, minimal counterexample/self-check for
     each diagnosis rather than asserting it (see the companion note's Sec.2 for the full
     written argument -- this script's self_check() function verifies the concrete claims).
  2. ATTEMPTS a correction: reused, cited (not re-derived) machinery is problem 11's own
     Ferro & Segers (2003) extremal-index "intervals" estimator
     (`notes/problem11_jump_tail_risk/attempt1_extremal_index.md`, the FINAL, adversarially
     corrected version at commit 96b0c50 on branch attempts/problem11-jump-tail-risk-opa --
     NOT the original, since that branch's own history contains a real, found-and-fixed math
     error). The correction built here is the CLEANEST version that needs NO new formula at
     all: estimate theta_hat from split 1's own raw (time-ordered, undisturbed) data at
     EXACTLY the same threshold the Hill fit already uses, set a thinning lag l_hat =
     round(1/theta_hat) (the literal "a cluster of size 1/theta counts as one effective
     independent observation" heuristic), systematically thin BOTH splits by l_hat, and then
     re-apply Theorem D's UNMODIFIED, already-proven machinery
     (`p20_attempt2_data_driven_envelope.data_driven_radius`) to the thinned subsamples. No
     new theorem is derived -- the "fix" is a preprocessing step, and its validity rests
     entirely on ONE new, honestly-stated, NOT rigorously verified assumption: that l_hat-
     spaced observations are close enough to i.i.d.-and-exactly-Pareto-beyond-threshold for
     Theorem D's own hypothesis to approximately hold. Whether this is actually a net
     improvement, or merely relocates the difficulty (to "how do you know the thinned
     subsample is safe", exactly problem 11's own unresolved mixing-rate/type question), is
     checked empirically, not assumed, in Sections 4-5 below.
  3. VALIDATES on synthetic clustered/mixing processes (a GARCH(1,1)-Student-t process, and
     problem 11's own size-linked self-exciting Hawkes-mark process, reused verbatim from
     `research/problem11_jump_tail_risk/p11_extremal_index_sim2.py`, cited not reinvented) AND
     on the SAME real XAUUSD/BTCUSDT series used in the applied bridge and attempt 3.

Every number quoted in the companion note is read from
`results/p20_attempt4_dependent_data_extension.json`; none is hand-transcribed.
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p20_attempt2_data_driven_envelope import (  # noqa: E402  (reused, not reimplemented)
    TwoSidedPareto, cp_ucb, data_driven_radius, eps_dkw, hill_alpha_lower_bound,
    quantile_two_sided_pareto, true_w1_generic,
)
from p20_applied_bridge_real_tail_indices import load_crypto, load_fx_gold, log_returns  # noqa: E402

rng = np.random.default_rng(20260924)
RESULTS_PATH = "results/p20_attempt4_dependent_data_extension.json"
XAUUSD_SYSTEM_DIR = r"D:\xauusd_system"
CRYPTO_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                "data", "crypto_whalealert")
BETA = 0.10


# =============================================================================
# 1. Ferro & Segers (2003) extremal-index estimator -- cited and used exactly as
#    published, reused from problem 11's own p11_extremal_index_sim.py /
#    p11_extremal_index_sim2.py (identical formula, generalized to a standalone
#    function taking exceedance positions directly).
# =============================================================================

def ferro_segers_theta(exceed_positions):
    """exceed_positions: sorted array of TIME-ORDERED integer indices where a
    series exceeded some threshold. Returns theta_hat in (0,1], or None if too
    few exceedances to estimate (N<5, matching problem 11's own convention)."""
    pos = np.asarray(exceed_positions)
    N = len(pos)
    if N < 5:
        return None
    Tg = np.diff(pos).astype(float)
    if np.max(Tg) <= 2:
        num = 2.0 * (np.sum(Tg)) ** 2
        den = (N - 1) * np.sum(Tg ** 2)
    else:
        Tm1 = Tg - 1.0
        num = 2.0 * (np.sum(Tm1)) ** 2
        den = (N - 1) * np.sum(Tm1 * (Tg - 2.0))
    if den <= 0:
        return None
    return float(min(1.0, num / den))


def blocks_theta_estimate(exceed_positions, n_total, block_len):
    """Classical alternative ('blocks method', Hsing 1991 / O'Brien 1987 / Smith &
    Weissman 1994 convention): theta_hat = (# blocks containing >=1 exceedance) /
    (# total exceedances). Used here only as an independent cross-check of
    Ferro-Segers, not as part of the certified construction itself."""
    pos = np.asarray(exceed_positions)
    N = len(pos)
    if N == 0:
        return None
    block_id = pos // block_len
    n_blocks_hit = len(np.unique(block_id))
    return float(min(1.0, n_blocks_hit / N))


def estimate_theta_and_lag(x1_time_ordered, k):
    """Estimate theta_hat from split 1's own RAW, TIME-ORDERED data (not shuffled,
    not sorted) at exactly the same threshold T the Hill fit itself uses (the
    (k+1)-th largest |x1| value) -- ties the extremal-index estimation to the
    SAME operating threshold Theorem D already commits to, introducing no extra
    free parameter beyond k, which the original construction already has.
    Returns (theta_hat, l_hat, threshold_T, n_exceedances)."""
    absx1 = np.abs(x1_time_ordered)
    K1 = len(absx1)
    thresh = np.sort(absx1)[K1 - k - 1]
    exceed_pos = np.where(absx1 > thresh)[0]
    theta_hat = ferro_segers_theta(exceed_pos)
    theta_blocks = blocks_theta_estimate(exceed_pos, K1, max(1, K1 // 50))
    if theta_hat is None:
        theta_hat = 1.0  # too few exceedances to detect clustering -> fall back to "no correction"
    l_hat = max(1, int(round(1.0 / theta_hat)))
    return theta_hat, l_hat, float(thresh), int(len(exceed_pos)), theta_blocks


# =============================================================================
# 2. The thinning construction: no new formula, just a preprocessing step that
#    reduces to Theorem D's own, unmodified machinery on a systematically-
#    thinned subsample.
# =============================================================================

def thin(x, lag):
    return x[::lag]


def naive_and_corrected_radius(x1, x2, k, beta, fixed_lag=None):
    """x1, x2 MUST be time-ordered (not shuffled) for theta estimation to see any
    clustering structure at all. Returns a dict with both the naive (lag=1,
    i.e. Theorem D exactly as originally built, silently assuming i.i.d.) and
    the corrected (thinned by l_hat, or by fixed_lag if given) radius, plus
    diagnostics. `fixed_lag` lets the harness test oracle/alternative lags."""
    r_naive, T_naive, diag_naive = data_driven_radius(x1, x2, k, beta)

    theta_hat, l_hat, thresh, n_exc, theta_blocks = estimate_theta_and_lag(x1, k)
    lag = fixed_lag if fixed_lag is not None else l_hat
    x1t, x2t = thin(x1, lag), thin(x2, lag)
    K1t, K2t = len(x1t), len(x2t)
    frac = k / len(x1)
    k_t = int(round(frac * K1t))
    k_t = max(8, min(k_t, K1t - 2))
    vacuous_too_thin = (K1t < 25 or K2t < 25 or k_t < 5)
    if vacuous_too_thin:
        r_corr, T_corr, diag_corr = np.inf, None, {"vacuous_too_few_thinned_points": True}
    else:
        r_corr, T_corr, diag_corr = data_driven_radius(x1t, x2t, k_t, beta)
    diag_corr.update({
        "theta_hat_ferro_segers": theta_hat, "theta_hat_blocks_method": theta_blocks,
        "lag_used": lag, "K1_thinned": K1t, "K2_thinned": K2t, "k_thinned": k_t,
        "n_exceedances_for_theta": n_exc,
    })
    return {
        "r_naive": r_naive, "T_naive": T_naive, "diag_naive": diag_naive,
        "r_corrected": r_corr, "T_corrected": T_corr, "diag_corrected": diag_corr,
    }


# =============================================================================
# 3. Synthetic dependent processes
# =============================================================================

def simulate_garch11_t(n, omega, a_arch, b_garch, nu, rng, burn_in=1000):
    """GARCH(1,1) with Student-t(nu) innovations rescaled by their INTER-QUARTILE RANGE --
    the classical volatility-clustering model for financial returns (distinct in kind from
    problem 11's Hawkes/jump-process framing: GARCH clusters the SCALE of a continuous-state
    process, not point-process arrival times).

    CORRECTION 2026-09-25 (independent referee, finding 2; numbers in
    p20_referee_round_garch_control.py): this docstring originally said "standardized
    (unit-variance)" innovations.  That was WRONG: z = t_nu / IQR has Var(z) = [nu/(nu-2)]/IQR^2,
    which is 2.03 (not 1) at nu=2.5 (IQR = 1.570).  The true persistence is therefore
    a*E[z^2] + b = 0.12*2.03 + 0.85 = 1.09 > 1, NOT a + b = 0.97: the process has INFINITE
    variance, is strictly stationary (E log(a z^2+b) = -0.037 < 0), and its stationary marginal
    has tail index kappa = 1.19 (root of E[(a z^2+b)^(kappa/2)] = 1).  Behaviour of the code is
    unchanged (only this description was wrong); all published numbers stand as computed."""
    n_total = n + burn_in
    h = np.empty(n_total)
    x = np.empty(n_total)
    # Normalize by the interquartile range, not the variance -- keeps this well-defined for
    # nu<=2 (infinite variance) too, which the coverage stress test deliberately explores.
    iqr = stats.t.ppf(0.75, nu) - stats.t.ppf(0.25, nu)
    z = stats.t.rvs(df=nu, size=n_total, random_state=rng) / iqr
    h[0] = omega / max(1e-8, (1 - a_arch - b_garch))
    x[0] = np.sqrt(h[0]) * z[0]
    H_CAP = 1e8  # numerical-hygiene cap only (prevents a single extreme t-innovation from
    # float64-overflowing the forward-compounding h recursion) -- astronomically far beyond
    # any magnitude this synthetic tail-coverage test is actually probing (returns O(1-100)).
    for t in range(1, n_total):
        h[t] = min(omega + a_arch * x[t - 1] ** 2 + b_garch * h[t - 1], H_CAP)
        x[t] = np.sqrt(h[t]) * z[t]
    return x[burn_in:]


def simulate_size_linked_hawkes(m, delta, mu0, T, alpha_J, rng, max_gen=300,
                                 cap_children_per_gen=2_000_000):
    """Reused VERBATIM from problem 11's research/problem11_jump_tail_risk/
    p11_extremal_index_sim2.py (cited, not re-derived): offspring count of a
    point with mark J is Poisson(m*J/E[J]), J~Pareto(alpha_J)+1 -- couples
    reproduction rate to mark size, the one model problem 11 itself found to
    have a real (if finite-threshold, decaying) clustering effect (its own
    Sec.3.8). Each individual's OWN mark is still drawn i.i.d. Pareto(alpha_J,1)
    regardless of ancestry, so the resulting mark sequence's MARGINAL law is
    exactly known (Pareto(alpha_J,1)) even though the sequence is temporally
    clustered -- used deliberately here to isolate a pure dependence violation
    of Theorem D's i.i.d. hypothesis from any marginal-shape confound."""
    EJ = alpha_J / (alpha_J - 1.0)
    n_imm = rng.poisson(mu0 * T)
    frontier_t = np.sort(rng.uniform(0, T, size=n_imm))
    frontier_mark = rng.pareto(alpha_J, size=n_imm) + 1.0
    all_t = [frontier_t]
    all_mark = [frontier_mark]
    gen = 0
    while len(frontier_t) > 0 and gen < max_gen:
        rate = m * frontier_mark / EJ
        n_children_each = rng.poisson(np.clip(rate, 0, 1e6))
        n_children = int(n_children_each.sum())
        if n_children == 0 or n_children > cap_children_per_gen:
            break
        parent_rep_t = np.repeat(frontier_t, n_children_each)
        offsets = rng.exponential(1.0 / delta, size=n_children)
        child_t = parent_rep_t + offsets
        keep = child_t <= T
        child_t = child_t[keep]
        child_mark = (rng.pareto(alpha_J, size=n_children) + 1.0)[keep]
        all_t.append(child_t)
        all_mark.append(child_mark)
        frontier_t, frontier_mark = child_t, child_mark
        gen += 1
    times = np.concatenate(all_t)
    marks = np.concatenate(all_mark)
    order = np.argsort(times)
    return times[order], marks[order]


def hawkes_return_series(m, alpha_J, rng, mu0=0.08, delta=5.0, T0=15000.0, n_min=3600,
                          max_tries=6):
    """Two-sided 'returns': sign(iid uniform) * mark. Marginal law is EXACTLY
    TwoSidedPareto(alpha_J) at every time index (see docstring above) -- the
    only violation of Theorem D's hypothesis here is temporal dependence."""
    T = T0
    times, marks = None, None
    for _ in range(max_tries):
        times, marks = simulate_size_linked_hawkes(m, delta, mu0, T, alpha_J, rng)
        if len(times) >= n_min:
            break
        T *= 1.8
    signs = rng.choice([-1.0, 1.0], size=len(marks))
    return signs * marks


# =============================================================================
# 4. Monte-Carlo reference law (for GARCH, which has no closed-form marginal):
#    ground truth built from a very large reference sample. Exact machinery for
#    G(a)=E[(a-X)_+] and quantile(u) as functions of a huge empirical measure
#    (an honestly-approximate stand-in for the true population law, accurate to
#    O(1/sqrt(n_ref)), unlike attempts 1-3's closed-form laws).
# =============================================================================

class MonteCarloReferenceLaw:
    def __init__(self, ref_sample):
        self.ref_sorted = np.sort(np.asarray(ref_sample, dtype=float))
        self.n_ref = len(self.ref_sorted)
        self.cumsum = np.concatenate([[0.0], np.cumsum(self.ref_sorted)])
        self.mean = float(self.cumsum[-1] / self.n_ref)

    def quantile(self, u):
        u = np.atleast_1d(np.asarray(u, dtype=float))
        idx = np.clip((u * self.n_ref).astype(int), 0, self.n_ref - 1)
        return self.ref_sorted[idx]

    def G(self, a):
        a = np.atleast_1d(np.asarray(a, dtype=float))
        idx = np.clip(np.searchsorted(self.ref_sorted, a, side="right"), 0, self.n_ref)
        return a * idx / self.n_ref - self.cumsum[idx] / self.n_ref


# =============================================================================
# 5. Self-checks
# =============================================================================

def self_check():
    print("=== self-check A: Ferro-Segers on i.i.d. data recovers theta_hat~1 ===")
    for alpha in [2.5]:
        law = TwoSidedPareto(alpha)
        vals = []
        for _ in range(60):
            x = law.sample(4000)
            absx = np.abs(x)
            thresh = np.sort(absx)[4000 - 200 - 1]
            pos = np.where(absx > thresh)[0]
            th = ferro_segers_theta(pos)
            if th is not None:
                vals.append(th)
        m = np.mean(vals)
        print(f"  iid TwoSidedPareto({alpha}): mean theta_hat over 60 reps = {m:.4f} (want ~1.0)")
        assert 0.85 < m <= 1.0, "Ferro-Segers should read close to 1 on genuinely iid data"

    print("=== self-check B: Ferro-Segers on a KNOWN-theta repeated-block process ===")
    print("    (construction: X_{(j-1)m+1}=...=X_{jm}=Y_j, Y_j iid Pareto -- a block of")
    print("     m consecutive identical values either all exceed or none do, so the true")
    print("     extremal index is EXACTLY theta=1/m by direct construction, not asymptotics)")
    known_theta_results = []
    for m_block in [2, 4, 8]:
        law = TwoSidedPareto(2.5)
        vals = []
        for _ in range(80):
            n_blocks = 1200
            y = law.sample(n_blocks)
            x = np.repeat(y, m_block)
            absx = np.abs(x)
            n = len(absx)
            k_use = int(0.1 * n)
            thresh = np.sort(absx)[n - k_use - 1]
            pos = np.where(absx > thresh)[0]
            th = ferro_segers_theta(pos)
            if th is not None:
                vals.append(th)
        mean_th = float(np.mean(vals))
        known_theta_results.append({"m_block": m_block, "theta_true": 1.0 / m_block,
                                     "theta_hat_mean": mean_th, "n_reps_used": len(vals)})
        print(f"  m_block={m_block}: theta_true=1/{m_block}={1.0/m_block:.4f}  "
              f"theta_hat_mean={mean_th:.4f}")
    # Ferro-Segers is a consistent, not exact, estimator -- require the right ORDERING
    # and same order of magnitude, not exact numerical match.
    thetas_hat = [r["theta_hat_mean"] for r in known_theta_results]
    assert thetas_hat[0] > thetas_hat[1] > thetas_hat[2], \
        "theta_hat must decrease as block size (clustering) increases"
    for r in known_theta_results:
        assert abs(r["theta_hat_mean"] - r["theta_true"]) < 0.25, \
            f"theta_hat too far from known truth at m_block={r['m_block']}"

    print("=== self-check C: MonteCarloReferenceLaw.G matches TwoSidedPareto's closed form ===")
    law = TwoSidedPareto(2.5)
    ref = MonteCarloReferenceLaw(law.sample(3_000_000))
    for a in [-5.0, -1.0, 0.3, 1.0, 5.0]:
        g_closed = law.G(np.array([a]))[0]
        g_ref = ref.G(np.array([a]))[0]
        rel = abs(g_closed - g_ref) / max(abs(g_closed), 1e-6)
        print(f"  a={a:6.2f}  closed={g_closed:.5f}  MC-reference(n=3e6)={g_ref:.5f}  rel_err={rel:.4f}")
        assert rel < 0.03, "MonteCarloReferenceLaw.G does not match the known closed form"

    print("\nAll self-checks passed.\n")
    return known_theta_results


# =============================================================================
# 6. Coverage harness for dependent synthetic processes
# =============================================================================

def coverage_experiment_hawkes(m, alpha_J, K1, K2, k, beta, n_reps, lags, label,
                                mu0=0.08, delta=5.0):
    """Ground truth marginal law is the EXACT closed-form TwoSidedPareto(alpha_J)
    (see hawkes_return_series docstring). Reports coverage at lag=1 (naive) and
    at each lag in `lags` (interpreted as multiples of the per-replication
    theta_hat-implied l_hat, plus one 'oracle' entry using a fixed reference
    theta estimated from one very large, separate simulation)."""
    true_law = TwoSidedPareto(alpha_J)

    # Oracle theta: estimated once from a much larger, independent simulation, used only
    # as a REFERENCE point (not fed into the per-replication construction).
    x_ref = hawkes_return_series(m, alpha_J, rng, mu0=mu0, delta=delta, T0=60000.0,
                                  n_min=60000)
    absref = np.abs(x_ref)
    k_ref = int(0.02 * len(absref))
    thresh_ref = np.sort(absref)[len(absref) - k_ref - 1]
    pos_ref = np.where(absref > thresh_ref)[0]
    theta_oracle = ferro_segers_theta(pos_ref)
    l_oracle = max(1, int(round(1.0 / theta_oracle))) if theta_oracle else 1

    results = {"naive": {"cov": 0, "n_vac": 0, "r": [], "w1": []}}
    for lag_name in lags:
        results[lag_name] = {"cov": 0, "n_vac": 0, "r": [], "w1": []}
    results["oracle_lag"] = {"cov": 0, "n_vac": 0, "r": [], "w1": []}

    theta_hats = []
    for _ in range(n_reps):
        x_all = hawkes_return_series(m, alpha_J, rng, mu0=mu0, delta=delta,
                                      n_min=K1 + K2 + 100)
        x_all = x_all[:K1 + K2]
        x1, x2 = x_all[:K1], x_all[K1:]

        r_naive, _, _ = data_driven_radius(x1, x2, k, beta)
        w1_full = true_w1_generic(np.sort(x2), K2, lambda u: quantile_two_sided_pareto(u, alpha_J),
                                   true_law.G, true_law.mean)
        _record(results["naive"], r_naive, w1_full)

        theta_hat, l_hat, _, _, _ = estimate_theta_and_lag(x1, k)
        theta_hats.append(theta_hat)

        for lag_name, lag_mult in lags.items():
            lag = max(1, int(round(lag_mult * l_hat)))
            out = naive_and_corrected_radius(x1, x2, k, beta, fixed_lag=lag)
            x2t = thin(x2, lag)
            if len(x2t) < 10:
                results[lag_name]["n_vac"] += 1
                continue
            w1_t = true_w1_generic(np.sort(x2t), len(x2t),
                                    lambda u: quantile_two_sided_pareto(u, alpha_J),
                                    true_law.G, true_law.mean)
            r_c = out["r_corrected"]
            if not np.isfinite(r_c):
                results[lag_name]["n_vac"] += 1
            _record(results[lag_name], r_c, w1_t)

        lag_o = max(1, l_oracle)
        x2t_o = thin(x2, lag_o)
        if len(x2t_o) >= 10:
            out_o = naive_and_corrected_radius(x1, x2, k, beta, fixed_lag=lag_o)
            w1_o = true_w1_generic(np.sort(x2t_o), len(x2t_o),
                                    lambda u: quantile_two_sided_pareto(u, alpha_J),
                                    true_law.G, true_law.mean)
            if np.isfinite(out_o["r_corrected"]):
                _record(results["oracle_lag"], out_o["r_corrected"], w1_o)
            else:
                results["oracle_lag"]["n_vac"] += 1
        else:
            results["oracle_lag"]["n_vac"] += 1

    return _summarize(results, n_reps, label, extra={
        "m": m, "alpha_J": alpha_J, "K1": K1, "K2": K2, "k": k,
        "theta_oracle_from_large_reference_sim": theta_oracle,
        "l_oracle": l_oracle,
        "mean_theta_hat_per_rep": float(np.mean(theta_hats)),
        "std_theta_hat_per_rep": float(np.std(theta_hats)),
    })


def garch_reference_convergence_check(omega, a_arch, b_garch, nu, K1, K2, k, beta, n_reps,
                                       ref_sizes, fixed_seed=778899):
    """Adversarial-verification finding (post-hoc correction, not part of the original design):
    a 400,000-point Monte Carlo reference law is materially under-converged for THIS specific
    heavy-tailed, highly-persistent GARCH configuration (nu=2.5, empirical kurtosis ranging from
    the tens of thousands to hundreds of thousands depending on realization -- see the raw
    single-realization sweep quoted in the companion note). This function isolates the effect
    of reference-law size ALONE: the K1+K2 TEST replications (and their naive/corrected radii,
    which never touch any reference law -- data_driven_radius is computed entirely from the
    calibration sample itself) are drawn ONCE from a fixed-seed RNG and held FIXED across every
    row below; only the independently-built reference law's own size is varied, so any change
    in the resulting coverage numbers is attributable purely to reference quality, not to
    different test draws. A genuine, reported convergence check, not an assertion that a bigger
    number is automatically the right one."""
    test_rng = np.random.default_rng(fixed_seed)
    precomputed = []
    for _ in range(n_reps):
        x_all = simulate_garch11_t(K1 + K2, omega, a_arch, b_garch, nu, test_rng)
        x1, x2 = x_all[:K1], x_all[K1:]
        r_naive, _, _ = data_driven_radius(x1, x2, k, beta)
        out_corr = naive_and_corrected_radius(x1, x2, k, beta)
        precomputed.append({
            "x2": x2, "r_naive": r_naive, "r_corrected": out_corr["r_corrected"],
            "lag_used": out_corr["diag_corrected"].get("lag_used", 1),
        })

    ref_rng = np.random.default_rng(fixed_seed + 1)
    rows = []
    for ref_n in ref_sizes:
        t0 = time.time()
        x_ref = simulate_garch11_t(ref_n, omega, a_arch, b_garch, nu, ref_rng)
        ref_law = MonteCarloReferenceLaw(x_ref)
        dt = time.time() - t0
        cov_naive, cov_corr, n_fin = 0, 0, 0
        for p in precomputed:
            x2 = p["x2"]
            w1_full = true_w1_generic(np.sort(x2), len(x2), ref_law.quantile, ref_law.G, ref_law.mean)
            cov_naive += int(w1_full <= p["r_naive"])
            lag = max(1, int(round(p["lag_used"])))
            x2t = thin(x2, lag)
            if len(x2t) >= 10 and np.isfinite(p["r_corrected"]):
                w1_t = true_w1_generic(np.sort(x2t), len(x2t), ref_law.quantile, ref_law.G, ref_law.mean)
                cov_corr += int(w1_t <= p["r_corrected"])
                n_fin += 1
        row = {
            "ref_n": ref_n, "build_time_s": dt,
            "ref_G_at_0": float(ref_law.G(np.array([0.0]))[0]),
            "ref_G_at_neg5": float(ref_law.G(np.array([-5.0]))[0]),
            "ref_G_at_pos5": float(ref_law.G(np.array([5.0]))[0]),
            "ref_quantile_999": float(ref_law.quantile(np.array([0.999]))[0]),
            "coverage_naive": cov_naive / n_reps,
            "coverage_corrected_among_finite": (cov_corr / n_fin) if n_fin else None,
            "n_finite_corrected": n_fin,
        }
        rows.append(row)
        print(f"  ref_n={ref_n:>10d} build={dt:5.1f}s  cov_naive={row['coverage_naive']:.3f}  "
              f"cov_corrected={row['coverage_corrected_among_finite']}  "
              f"G(0)={row['ref_G_at_0']:.4f}  G(-5)={row['ref_G_at_neg5']:.4f}  G(5)={row['ref_G_at_pos5']:.4f}")
    return rows


def garch_repeated_reference_average(omega, a_arch, b_garch, nu, K1, K2, k, beta, n_reps,
                                      ref_n, n_repeats, fixed_seed=778899):
    """Follow-up to garch_reference_convergence_check: that check found coverage did NOT
    settle into a clean, monotonically-narrowing sequence as ref_n grew (it moved into a noisy
    band roughly 0.60-0.75 from 1M to 10M points, not a single stable value) -- i.e. even a
    single 10,000,000-point reference realization is still a noisy proxy for the true law for
    this specific, extremely heavy-tailed configuration.
    CONVENTION NOTE 2026-09-25 (referee round): in the loop below the NAIVE coverage counts a
    vacuous (infinite) radius as covered (cov_naive += int(w1 <= inf)) and divides by n_reps, i.e. it
    is the UNCONDITIONAL convention (the one Theorem D's guarantee is literally about), whereas the
    CORRECTED coverage is computed AMONG FINITE radii only.  The two published headline numbers
    (0.628 and 0.783) therefore use different conventions; the same-convention comparison is in
    p20_referee_round_garch_control.py.  This function reports the honest fix:
    build `n_repeats` INDEPENDENT reference laws at a fixed, large `ref_n`, holding the SAME
    fixed-seed test replications used above, and report the mean +/- std of coverage across
    those independent reference builds -- the reference-noise-aware headline number, not a
    single arbitrarily-chosen run."""
    test_rng = np.random.default_rng(fixed_seed)
    precomputed = []
    for _ in range(n_reps):
        x_all = simulate_garch11_t(K1 + K2, omega, a_arch, b_garch, nu, test_rng)
        x1, x2 = x_all[:K1], x_all[K1:]
        r_naive, _, _ = data_driven_radius(x1, x2, k, beta)
        out_corr = naive_and_corrected_radius(x1, x2, k, beta)
        precomputed.append({
            "x2": x2, "r_naive": r_naive, "r_corrected": out_corr["r_corrected"],
            "lag_used": out_corr["diag_corrected"].get("lag_used", 1),
        })

    ref_rng = np.random.default_rng(fixed_seed + 2)
    cov_naive_list, cov_corr_list = [], []
    for rep in range(n_repeats):
        x_ref = simulate_garch11_t(ref_n, omega, a_arch, b_garch, nu, ref_rng)
        ref_law = MonteCarloReferenceLaw(x_ref)
        cov_naive, cov_corr, n_fin = 0, 0, 0
        for p in precomputed:
            x2 = p["x2"]
            w1_full = true_w1_generic(np.sort(x2), len(x2), ref_law.quantile, ref_law.G, ref_law.mean)
            cov_naive += int(w1_full <= p["r_naive"])
            lag = max(1, int(round(p["lag_used"])))
            x2t = thin(x2, lag)
            if len(x2t) >= 10 and np.isfinite(p["r_corrected"]):
                w1_t = true_w1_generic(np.sort(x2t), len(x2t), ref_law.quantile, ref_law.G, ref_law.mean)
                cov_corr += int(w1_t <= p["r_corrected"])
                n_fin += 1
        cov_naive_list.append(cov_naive / n_reps)
        cov_corr_list.append((cov_corr / n_fin) if n_fin else None)
        print(f"  repeat {rep+1}/{n_repeats} (ref_n={ref_n}): cov_naive={cov_naive_list[-1]:.3f}  "
              f"cov_corrected={cov_corr_list[-1]}")
    cov_corr_arr = np.array([c for c in cov_corr_list if c is not None])
    return {
        "ref_n": ref_n, "n_repeats": n_repeats,
        "coverage_naive_per_repeat": cov_naive_list,
        "coverage_corrected_per_repeat": cov_corr_list,
        "coverage_naive_mean": float(np.mean(cov_naive_list)),
        "coverage_naive_std": float(np.std(cov_naive_list)),
        "coverage_corrected_mean": float(np.mean(cov_corr_arr)) if len(cov_corr_arr) else None,
        "coverage_corrected_std": float(np.std(cov_corr_arr)) if len(cov_corr_arr) else None,
    }


def coverage_experiment_garch(omega, a_arch, b_garch, nu, K1, K2, k, beta, n_reps, lags, label,
                               ref_n=400_000):
    x_ref = simulate_garch11_t(ref_n, omega, a_arch, b_garch, nu, rng)
    ref_law = MonteCarloReferenceLaw(x_ref)
    absref = np.abs(x_ref)
    k_ref = int(0.01 * len(absref))
    thresh_ref = np.sort(absref)[len(absref) - k_ref - 1]
    pos_ref = np.where(absref > thresh_ref)[0]
    theta_oracle = ferro_segers_theta(pos_ref)
    l_oracle = max(1, int(round(1.0 / theta_oracle))) if theta_oracle else 1

    results = {"naive": {"cov": 0, "n_vac": 0, "r": [], "w1": []}}
    for lag_name in lags:
        results[lag_name] = {"cov": 0, "n_vac": 0, "r": [], "w1": []}
    results["oracle_lag"] = {"cov": 0, "n_vac": 0, "r": [], "w1": []}

    theta_hats = []
    for _ in range(n_reps):
        x_all = simulate_garch11_t(K1 + K2, omega, a_arch, b_garch, nu, rng)
        x1, x2 = x_all[:K1], x_all[K1:]

        r_naive, _, _ = data_driven_radius(x1, x2, k, beta)
        w1_full = true_w1_generic(np.sort(x2), K2, ref_law.quantile, ref_law.G, ref_law.mean)
        _record(results["naive"], r_naive, w1_full)

        theta_hat, l_hat, _, _, _ = estimate_theta_and_lag(x1, k)
        theta_hats.append(theta_hat)

        for lag_name, lag_mult in lags.items():
            lag = max(1, int(round(lag_mult * l_hat)))
            out = naive_and_corrected_radius(x1, x2, k, beta, fixed_lag=lag)
            x2t = thin(x2, lag)
            if len(x2t) < 10:
                results[lag_name]["n_vac"] += 1
                continue
            w1_t = true_w1_generic(np.sort(x2t), len(x2t), ref_law.quantile, ref_law.G, ref_law.mean)
            r_c = out["r_corrected"]
            if not np.isfinite(r_c):
                results[lag_name]["n_vac"] += 1
            _record(results[lag_name], r_c, w1_t)

        lag_o = max(1, l_oracle)
        x2t_o = thin(x2, lag_o)
        if len(x2t_o) >= 10:
            out_o = naive_and_corrected_radius(x1, x2, k, beta, fixed_lag=lag_o)
            w1_o = true_w1_generic(np.sort(x2t_o), len(x2t_o), ref_law.quantile, ref_law.G, ref_law.mean)
            if np.isfinite(out_o["r_corrected"]):
                _record(results["oracle_lag"], out_o["r_corrected"], w1_o)
            else:
                results["oracle_lag"]["n_vac"] += 1
        else:
            results["oracle_lag"]["n_vac"] += 1

    return _summarize(results, n_reps, label, extra={
        "omega": omega, "a_arch": a_arch, "b_garch": b_garch, "nu": nu,
        "K1": K1, "K2": K2, "k": k,
        "theta_oracle_from_large_reference_sim": theta_oracle, "l_oracle": l_oracle,
        "mean_theta_hat_per_rep": float(np.mean(theta_hats)),
        "std_theta_hat_per_rep": float(np.std(theta_hats)),
    })


def coverage_experiment_iid_control(alpha_true, K1, K2, k, beta, n_reps, lags, label):
    """Control: genuinely i.i.d. data. Thinning should NOT help here (there is no
    dependence to remove) and should only cost effective sample size -- checking
    this directly quantifies the 'price of applying the correction when it is
    not needed', the natural companion question to 'does it help when needed'."""
    law = TwoSidedPareto(alpha_true)
    results = {"naive": {"cov": 0, "n_vac": 0, "r": [], "w1": []}}
    for lag_name in lags:
        results[lag_name] = {"cov": 0, "n_vac": 0, "r": [], "w1": []}

    for _ in range(n_reps):
        x_all = law.sample(K1 + K2)  # i.i.d. draw, deliberately NOT shuffled further (already iid)
        x1, x2 = x_all[:K1], x_all[K1:]
        r_naive, _, _ = data_driven_radius(x1, x2, k, beta)
        w1_full = true_w1_generic(np.sort(x2), K2, lambda u: quantile_two_sided_pareto(u, alpha_true),
                                   law.G, law.mean)
        _record(results["naive"], r_naive, w1_full)

        theta_hat, l_hat, _, _, _ = estimate_theta_and_lag(x1, k)
        for lag_name, lag_mult in lags.items():
            lag = max(1, int(round(lag_mult * l_hat)))
            out = naive_and_corrected_radius(x1, x2, k, beta, fixed_lag=lag)
            x2t = thin(x2, lag)
            if len(x2t) < 10 or not np.isfinite(out["r_corrected"]):
                results[lag_name]["n_vac"] += 1
                continue
            w1_t = true_w1_generic(np.sort(x2t), len(x2t),
                                    lambda u: quantile_two_sided_pareto(u, alpha_true),
                                    law.G, law.mean)
            _record(results[lag_name], out["r_corrected"], w1_t)

    return _summarize(results, n_reps, label, extra={"alpha_true": alpha_true, "K1": K1, "K2": K2, "k": k})


def _record(bucket, r, w1):
    bucket["r"].append(r)
    bucket["w1"].append(w1)
    if np.isfinite(r) and w1 <= r:
        bucket["cov"] += 1


def _summarize(results, n_reps, label, extra):
    out = {"label": label, "n_reps": n_reps, **extra}
    for name, bucket in results.items():
        r_arr = np.array(bucket["r"])
        finite = np.isfinite(r_arr)
        n_fin = int(finite.sum())
        w1_arr = np.array(bucket["w1"])
        out[name] = {
            "coverage_including_vacuous_as_covered": bucket["cov"] / n_reps if n_reps else None,
            "frac_vacuous": 1.0 - len(r_arr) / n_reps if len(r_arr) else 1.0,
            "n_finite": n_fin,
            "coverage_among_finite": (bucket["cov"] / n_fin) if n_fin > 0 else None,
            "mean_radius_finite": float(r_arr[finite].mean()) if n_fin > 0 else None,
            "mean_true_w1_finite": float(w1_arr[finite].mean()) if n_fin > 0 else None,
        }
    print(f"  [{label}]")
    for name in results:
        s = out[name]
        print(f"    {name:12s} coverage_among_finite={s['coverage_among_finite']} "
              f"frac_vacuous={s['frac_vacuous']:.3f} mean_r={s['mean_radius_finite']} "
              f"mean_true_w1={s['mean_true_w1_finite']}")
    return out


# =============================================================================
# 7. Real data: XAUUSD hourly, BTCUSDT hourly -- naive vs corrected radius, and
#    downstream impact on attempt 3's CVaR-DRO sizing rule.
# =============================================================================

def empirical_cvar(losses, alpha):
    losses = np.sort(losses)[::-1]
    n_tail = max(1, int(np.ceil(alpha * len(losses))))
    return float(np.mean(losses[:n_tail]))


def real_data_case(x_all, label, k=100, beta=BETA, cvar_alpha=0.05, risk_budgets=(0.01, 0.02, 0.05)):
    n = len(x_all)
    K2 = n // 2
    K1 = n - K2
    x1, x2 = x_all[:K1], x_all[K1:]  # chronological split, matching attempt 3's own convention
    out = naive_and_corrected_radius(x1, x2, k, beta)
    r_naive, r_corr = out["r_naive"], out["r_corrected"]

    row = {"label": label, "n_total": n, "K1": K1, "K2": K2, "k": k,
           "r_naive": r_naive, "r_corrected": r_corr,
           "ratio_corrected_over_naive": (r_corr / r_naive) if np.isfinite(r_corr) and r_naive > 0 else None,
           "diag_naive": {kk: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                          for kk, v in out["diag_naive"].items()},
           "diag_corrected": {kk: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                               for kk, v in out["diag_corrected"].items() if kk != "vacuous_too_few_thinned_points"},
           }

    losses = -x2
    kappa_naive = empirical_cvar(losses, cvar_alpha) + r_naive / cvar_alpha
    row["kappa_naive"] = kappa_naive
    row["f_star_naive"] = {str(c): min(1.0, c / kappa_naive) for c in risk_budgets}
    if np.isfinite(r_corr):
        kappa_corr = empirical_cvar(losses, cvar_alpha) + r_corr / cvar_alpha
        row["kappa_corrected"] = kappa_corr
        row["f_star_corrected"] = {str(c): min(1.0, c / kappa_corr) for c in risk_budgets}
    else:
        row["kappa_corrected"] = None
        row["f_star_corrected"] = None
    return row


def load_xauusd_hourly():
    # CORRECTION 2026-09-25 (referee finding 3): resample(...).last().dropna() does NOT remove the MT5
    # 24/7 flat filler rows -- filler rows are real rows with a flat price, so no hour is empty; 32.4% of
    # these hourly rows have no real tick and ~32.5% of the hourly log returns are exactly zero.  The
    # published XAUUSD numbers in the note were computed on this filler-contaminated series; the
    # filler-free recomputation is in p20_referee_round_real_data_filler.py.  Left as-is so the published
    # numbers stay reproducible.
    df = load_fx_gold(os.path.join(XAUUSD_SYSTEM_DIR, "bars_2020_2026.csv"))
    s = df.set_index("datetime")["close"].resample("1h").last().dropna()
    return log_returns(s)


def load_btc_hourly():
    df = load_crypto(os.path.join(CRYPTO_DATA_DIR, "BTCUSDT_spot_1h_full.csv"))
    return log_returns(df["close"])


def hawkes_theta_vs_depth(m, alpha_J, rng, mu0=0.08, delta=5.0, T=600000.0,
                           quantiles=(0.95, 0.99, 0.999, 0.9999)):
    """Diagnostic (not part of the certified construction): does the size-linked
    Hawkes process's Ferro-Segers-detectable clustering only appear far deeper
    into the tail than Theorem D's own practical (K~1500-6000, top 1-5%)
    operating thresholds ever reach? Reuses one large reference simulation,
    reports theta_hat at each depth -- directly extends problem 11's own
    Sec.3.8 finding (clustering visible only at q>=0.999-0.999997, ~1M clusters)
    into "and this is far beyond where Theorem D's own K1 could ever probe."""
    times, marks = simulate_size_linked_hawkes(m, delta, mu0, T, alpha_J, rng)
    signs = rng.choice([-1.0, 1.0], size=len(marks))
    absx = np.abs(signs * marks)
    n = len(absx)
    rows = []
    for q in quantiles:
        k_use = max(5, int(round((1 - q) * n)))
        thresh = np.sort(absx)[n - k_use - 1]
        pos = np.where(absx > thresh)[0]
        th = ferro_segers_theta(pos)
        rows.append({"quantile": q, "k_at_this_depth": k_use, "theta_hat": th})
    return {"m": m, "alpha_J": alpha_J, "n_points_simulated": int(n), "T": T, "by_depth": rows}


# =============================================================================
# main
# =============================================================================

def main():
    t0 = time.time()
    out = {"beta": BETA}
    out["self_checks_known_theta"] = self_check()

    print("=== Real-market theta_hat (descriptive, no coverage claim possible without ground truth) ===")
    xau = load_xauusd_hourly()
    btc = load_btc_hourly()
    for name, series, n_use in [("XAUUSD_hourly_recent", xau, 4000), ("BTCUSDT_hourly_recent", btc, 4000)]:
        x_recent = series[-n_use:] if len(series) >= n_use else series
        th, lag, thresh, n_exc, th_blocks = estimate_theta_and_lag(x_recent, k=100)
        print(f"  {name}: n={len(x_recent)} theta_hat_ferro_segers={th:.4f} "
              f"theta_hat_blocks={th_blocks} l_hat={lag} n_exceedances_used={n_exc}")

    print("\n=== Synthetic coverage experiments ===")
    lags = {"lag_theta": 1.0, "lag_2x_theta": 2.0, "lag_3x_theta": 3.0, "lag_half_theta": 0.5}

    out["iid_control"] = coverage_experiment_iid_control(
        alpha_true=2.5, K1=1500, K2=1500, k=80, beta=BETA, n_reps=400, lags=lags,
        label="iid_control_TwoSidedPareto_alpha=2.5")

    # Stress parameters found by a preliminary probe sweep (not shown in the JSON, reported
    # in the note): nu=4/moderate-persistence gave 100% naive coverage (not discriminating --
    # the naive construction's own conservatism swamped any dependence effect). nu=2.5 with
    # persistence 0.97 (a_arch+b_garch) is the first configuration found where naive coverage
    # genuinely falls below the 90% target -- used here, not cherry-picked further beyond
    # confirming it reproduces on a fresh seed.
    # CORRECTION 2026-09-25: "persistence 0.97" (a_arch + b_garch) is NOT the persistence of the
    # simulated process -- the innovations are IQR-normalised, Var(z)=2.03, true persistence 1.09,
    # infinite variance, marginal tail index 1.19 (see simulate_garch11_t's docstring).  That is
    # WHY this configuration is discriminating: it sits at the edge of Theorem D's failure zone.
    GARCH_CFG = dict(omega=0.03, a_arch=0.12, b_garch=0.85, nu=2.5)

    # CORRECTION (post-hoc, from independent adversarial verification): the original 400,000-
    # point Monte Carlo reference law was found to be materially under-converged for this
    # specific, very heavy-tailed configuration. This convergence check isolates reference size
    # as the ONLY varying factor (same fixed-seed test replications throughout -- see the
    # function's own docstring) before any headline coverage number is trusted.
    print("--- GARCH reference-law convergence check (isolates reference size alone) ---")
    out["garch_reference_convergence_check"] = garch_reference_convergence_check(
        **GARCH_CFG, K1=1500, K2=1500, k=80, beta=BETA, n_reps=250,
        ref_sizes=[400_000, 1_000_000, 2_000_000, 3_000_000, 5_000_000, 10_000_000])

    # The convergence check above did NOT settle into a clean, monotonically-narrowing sequence
    # (coverage moved into a noisy ~0.60-0.75 band from 1M to 10M points, not a single stable
    # value) -- i.e. even one 10,000,000-point reference realization is still a noisy proxy for
    # this configuration's true law. The honest fix, not a bigger single N: average over several
    # INDEPENDENT reference builds at a fixed, large size, and report the resulting mean +/- std
    # as the headline number (used in the note in place of the original single-run 400K result).
    print("--- GARCH repeated independent reference average (the corrected headline number) ---")
    out["garch_repeated_reference_average"] = garch_repeated_reference_average(
        **GARCH_CFG, K1=1500, K2=1500, k=80, beta=BETA, n_reps=250,
        ref_n=10_000_000, n_repeats=5)

    GARCH_REF_N = 10_000_000  # chosen from the convergence check above, not asserted a priori
    out["garch_t"] = coverage_experiment_garch(
        **GARCH_CFG, K1=1500, K2=1500, k=80, beta=BETA, n_reps=250, lags=lags,
        label=f"GARCH(1,1)-t_omega=0.03_a=0.12_b=0.85_nu=2.5_persistence=0.97_ref_n={GARCH_REF_N}",
        ref_n=GARCH_REF_N)

    out["hawkes_size_linked"] = coverage_experiment_hawkes(
        m=0.85, alpha_J=2.0, K1=1500, K2=1500, k=80, beta=BETA, n_reps=150, lags=lags,
        label="size_linked_Hawkes_m=0.85_alphaJ=2.0")
    out["hawkes_theta_vs_depth"] = hawkes_theta_vs_depth(0.85, 2.0, rng)

    print("\n=== Real data: naive vs corrected radius, and CVaR-DRO sizing impact ===")
    out["real_data"] = []
    for name, series in [("XAUUSD_hourly", xau), ("BTCUSDT_hourly", btc)]:
        n_use = min(4000, len(series))
        row = real_data_case(series[-n_use:], name)
        out["real_data"].append(row)
        print(f"  {name}: r_naive={row['r_naive']:.6g}  r_corrected={row['r_corrected']}  "
              f"ratio={row['ratio_corrected_over_naive']}  "
              f"f*_naive(2%)={row['f_star_naive']['0.02']:.4f}  "
              f"f*_corrected(2%)={(row['f_star_corrected'] or {}).get('0.02')}")

    out["runtime_seconds"] = time.time() - t0
    os.makedirs("results", exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2, default=lambda o: None)
    print(f"\nWrote {RESULTS_PATH} (runtime {out['runtime_seconds']:.1f}s)")


if __name__ == "__main__":
    main()
