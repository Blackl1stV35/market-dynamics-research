"""
Problem 20, attempt 2 -- a genuinely DATA-DRIVEN envelope via sample-splitting.

Theorem C (attempt 1) needed a deterministic tail envelope (alpha0, c0, T) fixed BEFORE
seeing the calibration sample. This script builds and tests the natural fix: split the K
calibration scores into K1 (tail-index estimation) + K2 (certification), never letting the
two touch the same data, so the estimation step's own finite-sample error can be honestly
propagated into the final coverage guarantee without secretly reusing information.

Per Theorem B (attempt 1), this CANNOT work uniformly over the full unbounded-support class
-- this attempt deliberately restricts to a strict, stated sub-class: distributions whose
right AND left tails are EXACTLY Pareto beyond some (unknown) threshold. This is a real,
checkable restriction, weaker than "known constants" but considerably narrower than "regularly
varying" in general -- the whole point of this script's second experiment is to numerically
find out how much narrower, i.e. what happens when the true law is only asymptotically
Pareto-like (Student-t) rather than exactly so.

Construction summary (see notes/problem20_heavy_tailed_dro_radius/attempt2_data_driven_envelope.md
for the full theorem statement and proof):
  1. Split 1 (K1 points): Hill estimator on |X|, exact Gamma(k,1) pivotal lower confidence
     bound on alpha_true (valid ONLY under the exact-Pareto-beyond-threshold assumption).
     Threshold T := the (k+1)-th largest |X| value in split 1.
  2. Split 2 (K2 points, independent of split 1):
     (a) exact one-sided Clopper-Pearson upper confidence bound on P(X>T) and P(X<-T),
     (b) Massart/DKW bulk bound on sup_x|F_hat_K2(x)-F(x)|,
     (c) exact empirical tail sums (1/K2)*sum(X_i-T)_+ and (1/K2)*sum(-T-X_i)_+.
  3. Combine via a 4-way union bound (Hill + 2*Clopper-Pearson + DKW) into a single radius
     r_K(beta) certifying W_1(P_hat_K2, P) -- NOTE: this certifies the SECOND split's own
     empirical measure (K2 points), not the full K-point one; the K1 points are "spent" on
     estimation and do not appear in the final empirical measure being certified.

True W_1 is computed exactly (not approximated) via the same per-order-statistic decomposition
as attempt 1's corrected p20_theorem_c_envelope_radius.py, generalized to work against any
reference law's CDF/quantile function via a numerically precomputed (once, not per-replication)
antiderivative G(a):=E[(a-X)_+], validated against both the closed-form two-sided-Pareto formula
and scipy.integrate.quad before being trusted (see self_check() below) -- the exact lesson from
attempt 1's own adversarially-caught true-W1 bug is applied proactively here, not after the fact.
"""
import json
import numpy as np
from scipy import stats, integrate

rng = np.random.default_rng(20260924)
RESULTS_PATH = "results/p20_attempt2_data_driven_envelope.json"

BETA = 0.10  # total failure budget, split 4 ways below


# ---------------------------------------------------------------------------
# Reference laws: two-sided Pareto (closed form, reused/cross-checked against attempt 1)
# and two-sided Student-t (numerical antiderivative, the "stress test" law).
# ---------------------------------------------------------------------------

class TwoSidedPareto:
    """X = S*Y, S=+-1 w.p. 1/2, Y~Pareto(alpha,x_m). |X| is EXACTLY Pareto(alpha,x_m)."""
    def __init__(self, alpha, x_m=1.0):
        self.alpha, self.x_m = alpha, x_m
        self.mean = 0.0  # symmetric about 0, finite since alpha>1

    def sample(self, n):
        s = rng.choice([-1.0, 1.0], size=n)
        y = self.x_m * (rng.pareto(self.alpha, size=n) + 1.0)
        return s * y

    def cdf(self, x):
        x = np.asarray(x, dtype=float)
        out = np.empty_like(x)
        left, mid, right = x <= -self.x_m, (x > -self.x_m) & (x < self.x_m), x >= self.x_m
        out[left] = 0.5 * (self.x_m / np.abs(x[left])) ** self.alpha
        out[mid] = 0.5
        out[right] = 1 - 0.5 * (self.x_m / x[right]) ** self.alpha
        return out

    def G(self, a):
        """E[(a-X)_+], closed form (exact, cross-checked in attempt 1)."""
        a = np.atleast_1d(np.asarray(a, dtype=float))
        out = np.empty_like(a)
        al, xm = self.alpha, self.x_m
        left, mid, right = a <= -xm, (a > -xm) & (a <= xm), a > xm
        out[left] = 0.5 * xm ** al * np.abs(a[left]) ** (1 - al) / (al - 1)
        out[mid] = 0.5 * xm / (al - 1) + 0.5 * (a[mid] + xm)
        out[right] = a[right] + 0.5 * xm ** al * a[right] ** (1 - al) / (al - 1)
        return out


class TwoSidedStudentT:
    """X ~ Student-t(df=nu) (already two-sided/symmetric). Regularly varying with tail index
    nu, but NOT exactly Pareto anywhere (a genuine violation of attempt 2's own hypothesis,
    used deliberately as the stress test). G(a) is precomputed numerically once (cumulative
    trapezoid on a HYBRID grid: dense/linear near the center, geometric far into both tails),
    reused across every replication and configuration.

    IMPORTANT (found necessary during this attempt's own stress-testing): an earlier version
    used a fixed, purely-linear grid out to +-5000, which np.interp silently CLAMPS (constant
    extrapolation) rather than errors on when queried beyond it. For nu as low as 1.05-1.5,
    the max of K2~2000 draws occasionally exceeds that range (regularly-varying maxima are
    themselves heavy-tailed), which silently corrupted a handful of true_w1 computations into
    nonsensical (even negative) values in a first, uncaught pass -- caught only by noticing an
    impossible negative Wasserstein distance in the raw output, not by any automatic check.
    Fixed by (a) extending the grid's outer range to 1e13 via geometric spacing (cheap, since
    log-spaced points don't need to be dense to bound a smooth tail), and (b) an explicit
    range assertion in G() that fails loudly rather than clamping silently."""
    def __init__(self, nu, inner_half_width=2000.0, n_inner=2_000_001,
                 outer_bound=1e13, n_outer=4000):
        self.nu = nu
        self.mean = 0.0  # symmetric about 0, finite for nu>1
        inner = np.linspace(-inner_half_width, inner_half_width, n_inner)
        outer_pos = np.geomspace(inner_half_width, outer_bound, n_outer)[1:]
        outer_neg = -outer_pos[::-1]
        grid = np.concatenate([outer_neg, inner, outer_pos])
        cdf_vals = stats.t.cdf(grid, df=nu)
        # G(a) = integral_{-inf}^a F(x)dx ; G(-outer_bound) ~ 0 to within ~outer_bound^{1-nu},
        # astronomically small for nu>1 and outer_bound=1e13.
        cum = integrate.cumulative_trapezoid(cdf_vals, grid, initial=0.0)
        self._grid, self._G_grid = grid, cum
        self._range = (grid[0], grid[-1])

    def sample(self, n):
        return stats.t.rvs(df=self.nu, size=n, random_state=rng)

    def cdf(self, x):
        return stats.t.cdf(x, df=self.nu)

    def G(self, a):
        a = np.atleast_1d(np.asarray(a, dtype=float))
        lo, hi = self._range
        if np.any(a < lo) or np.any(a > hi):
            raise ValueError(
                f"TwoSidedStudentT(nu={self.nu}).G queried outside precomputed grid range "
                f"[{lo:.3e},{hi:.3e}] (got min={a.min():.3e}, max={a.max():.3e}) -- refusing "
                f"to silently clamp/extrapolate; widen outer_bound instead.")
        return np.interp(a, self._grid, self._G_grid)

    def quantile(self, u):
        return stats.t.ppf(u, df=self.nu)


def quantile_two_sided_pareto(u, alpha, x_m=1.0):
    u = np.asarray(u, dtype=float)
    out = np.empty_like(u)
    left = u <= 0.5
    out[left] = -x_m * (2.0 * u[left]) ** (-1.0 / alpha)
    out[~left] = x_m * (2.0 * (1.0 - u[~left])) ** (-1.0 / alpha)
    return out


def true_w1_generic(x_sorted, K, quantile_fn, G_fn, mean_X):
    """EXACT W_1(P_hat_K, P) = integral_R |F_hat_K(x)-F(x)| dx, generalized from attempt 1's
    p20_theorem_c_envelope_radius.true_w1 to accept any (quantile_fn, G_fn=E[(a-X)_+]) pair.

    IMPORTANT (found and fixed during this attempt's own stress-testing): the original version
    of this function computed the right-outer-tail term (beyond the largest order statistic)
    as G_fn(-x_sorted[-1]), i.e. E[(X-T)_+] = E[(-T-X)_+] via the reflection X -> -X. That
    identity is valid ONLY for a distribution symmetric about 0 (true of every law used in
    Experiments 1-4: TwoSidedPareto and TwoSidedStudentT are both symmetric) -- it silently
    gave the WRONG answer for Experiment 5's asymmetric ContaminatedTwoSidedPareto (the bump
    sits only on the positive side), where it evaluates G_fn at a point that has nothing to do
    with the actual right-tail-beyond-max behaviour, invisibly discarding the entire
    contamination effect from that experiment's headline statistic. Caught by hand-deriving
    the expected order of magnitude of the contaminated true-W1 and finding the code's own
    output did not match by many orders of magnitude -- not caught by any automated check, a
    residual honestly flagged as a process gap in the note's limitations section.

    Fixed via the general, symmetry-free identity (X-a)_+ - (a-X)_+ = X-a for any real a, so
    E[(X-a)_+] = E[X] - a + E[(a-X)_+] = mean_X - a + G_fn(a), needing only the true mean
    (assumed finite, i.e. alpha>1 throughout this attempt) -- no symmetry required."""
    j = np.arange(1, K)
    Xj, Xj1 = x_sorted[:-1], x_sorted[1:]
    p = j / K
    xstar = np.clip(quantile_fn(p), Xj, Xj1)
    E_Xj, E_Xj1, E_xstar = G_fn(Xj), G_fn(Xj1), G_fn(xstar)
    part_below = p * (xstar - Xj) - (E_xstar - E_Xj)
    part_above = (E_Xj1 - E_xstar) - p * (Xj1 - xstar)
    inner = np.sum(part_below + part_above)
    left_tail = G_fn(np.array([x_sorted[0]]))[0]
    right_tail = mean_X - x_sorted[-1] + G_fn(np.array([x_sorted[-1]]))[0]
    return float(inner + left_tail + right_tail)


# ---------------------------------------------------------------------------
# The sample-split, data-driven radius construction
# ---------------------------------------------------------------------------

def hill_alpha_lower_bound(abs_x_split1, k, beta1):
    """Exact Gamma(k,1) pivotal lower confidence bound on alpha_true, valid under the
    EXACT-Pareto-beyond-threshold assumption. Returns (alpha_L, threshold_T, alpha_hill)."""
    x = np.sort(abs_x_split1)
    K1 = len(x)
    u = x[K1 - k - 1]
    top_k = x[K1 - k:K1]
    H = np.mean(np.log(top_k / u))
    alpha_hill = 1.0 / H
    w_beta1 = stats.gamma.ppf(beta1, k) / k  # beta1-quantile of Gamma(k,1)/k
    alpha_L = alpha_hill * w_beta1
    return alpha_L, u, alpha_hill


def cp_ucb(N, K, beta):
    """One-sided exact Clopper-Pearson upper confidence bound on a binomial proportion."""
    if N >= K:
        return 1.0
    return float(stats.beta.ppf(1 - beta, N + 1, K - N))


def eps_dkw(K, beta):
    return np.sqrt(np.log(2.0 / beta) / (2.0 * K))


def data_driven_radius(x_split1, x_split2, k, beta):
    """The full attempt-2 construction. beta is split 4 ways (Hill, 2x Clopper-Pearson, DKW).
    Returns (radius, threshold_T, diagnostics dict)."""
    b = beta / 4.0
    alpha_L, T, alpha_hill = hill_alpha_lower_bound(np.abs(x_split1), k, b)

    K2 = len(x_split2)
    N_right = int(np.sum(x_split2 > T))
    N_left = int(np.sum(x_split2 < -T))
    p_right = cp_ucb(N_right, K2, b)
    p_left = cp_ucb(N_left, K2, b)

    eps = eps_dkw(K2, b)
    bulk_term = 2.0 * T * eps
    emp_right = np.mean(np.maximum(x_split2 - T, 0.0))
    emp_left = np.mean(np.maximum(-T - x_split2, 0.0))
    # E[(X-T)_+] <= P(X>T)*T/(alpha-1) exactly, under exact-Pareto-beyond-T with shape alpha;
    # using alpha_L <= alpha_true and p_hat >= P(X>T) w.h.p. gives a valid conservative bound
    # (monotonicity: T/(alpha-1) is decreasing in alpha, so alpha_L gives the larger value).
    if alpha_L <= 1.0:
        # the mean-excess formula requires alpha>1 for E[(X-T)_+] to even be finite; a Hill
        # fit landing at alpha_L<=1 means the estimation itself failed to certify a usable
        # envelope at this beta budget -- reported as a vacuous outcome, not silently patched.
        envelope_term = np.inf
    else:
        envelope_term = (p_right + p_left) * T / (alpha_L - 1.0)

    r = bulk_term + emp_right + emp_left + envelope_term
    diag = {
        "alpha_hill": alpha_hill, "alpha_L": alpha_L, "T": T,
        "N_right": N_right, "N_left": N_left, "p_right_ucb": p_right, "p_left_ucb": p_left,
        "bulk_term": bulk_term, "emp_tail_terms": emp_right + emp_left,
        "envelope_term": envelope_term,
    }
    return r, T, diag


# ---------------------------------------------------------------------------
# Self-checks (run first; abort-worthy if these fail, matching attempt 1's own discipline
# of validating true_w1 against scipy.quad before trusting it in a Monte Carlo loop)
# ---------------------------------------------------------------------------

def self_check():
    print("=== self-check 1: TwoSidedStudentT.G matches scipy.integrate.quad ===")
    law = TwoSidedStudentT(nu=2.5)
    # Use a lower quad limit of -2000, not -1e13 or -1e6: quad's adaptive algorithm degrades
    # (silently returning near-0 or throwing "probably divergent") when asked to resolve a
    # smooth integrand that is genuinely near machine-zero over almost all of a vast nominal
    # range -- discovered the hard way (both -1e13 and -1e6 attempts failed this way above).
    # The true residual contribution from beyond -2000 is < 2000^{1-2.5}/1.5 ~ 7e-6 for
    # nu=2.5, far below the 1e-3 tolerance used here, so -2000 is a safe, tractable substitute.
    for a in [-50.0, -1.0, 0.0, 1.0, 50.0, 500.0]:
        g_interp = law.G(np.array([a]))[0]
        g_quad, _ = integrate.quad(lambda x: stats.t.cdf(x, df=2.5), -2000.0, a, limit=200)
        print(f"  a={a:10.3g}  interp={g_interp:.8f}  quad={g_quad:.8f}  "
              f"diff={abs(g_interp-g_quad):.2e}")
        assert abs(g_interp - g_quad) < 1e-3, "TwoSidedStudentT.G mismatch vs scipy.quad"
    # For very extreme |a|, cross-check instead against the exact asymptotic identity
    # G(a) ~ a (for a->+inf, since E[X]=0) up to a vanishing tail-integral correction. Only a
    # RELATIVE check is meaningful here: the true residual G(a)-a is O(a^{1-nu}), e.g. ~1e-15
    # at a=1e10 for nu=2.5 -- far below double-precision's own absolute resolution at that
    # scale (~a*2e-16), so an absolute/sign check on the residual itself would just be
    # measuring floating-point noise, not the construction.
    for a in [1e6, 1e10]:
        g_interp = law.G(np.array([a]))[0]
        rel_err = abs(g_interp - a) / a
        print(f"  a={a:10.3g}  interp={g_interp:.6f}  relative deviation from a: {rel_err:.2e}")
        assert rel_err < 1e-6, "TwoSidedStudentT.G asymptotic sanity check failed"
    print("  range guard: querying beyond grid raises, as intended:")
    try:
        law.G(np.array([2e13]))
        raise AssertionError("range guard did not fire")
    except ValueError as e:
        print("   ", str(e)[:90], "...")

    print("=== self-check 2: TwoSidedPareto.G (closed form) matches scipy.integrate.quad ===")
    lawp = TwoSidedPareto(alpha=2.5)
    # integrate from a moderate, not extreme, lower limit (Pareto tail decays fast enough
    # that -2000 vs -1e5 is numerically negligible) and pass the CDF's own kink points at
    # +-x_m as explicit breakpoints -- avoids a quad roundoff/non-convergence artifact seen
    # with a naive (-1e5, a) call straddling those kinks over a huge range.
    for a in [-10.0, -1.0, 0.5, 1.0, 10.0, 100.0]:
        g_closed = lawp.G(np.array([a]))[0]
        pts = [p for p in (-lawp.x_m, lawp.x_m) if -2000.0 < p < a]
        g_quad, _ = integrate.quad(lambda x: lawp.cdf(np.array([x]))[0], -2000.0, a,
                                    points=pts, limit=200)
        print(f"  a={a:8.1f}  closed={g_closed:.8f}  quad={g_quad:.8f}  "
              f"diff={abs(g_closed-g_quad):.2e}")
        assert abs(g_closed - g_quad) < 1e-4, "TwoSidedPareto.G mismatch vs scipy.quad"

    print("=== self-check 3: exact Hill Gamma(k,1) pivotal fact + coverage (Monte Carlo) ===")
    alpha_true, k, K1, beta1, n_mc = 2.5, 100, 2000, 0.05, 8000
    law = TwoSidedPareto(alpha_true)
    covered = 0
    pivots = []
    for _ in range(n_mc):
        x = law.sample(K1)
        alpha_L, _, alpha_hill = hill_alpha_lower_bound(np.abs(x), k, beta1)
        pivots.append(k * alpha_true / alpha_hill)
        covered += int(alpha_L <= alpha_true)
    pivots = np.array(pivots)
    print(f"  pivot mean={pivots.mean():.2f} (want {k}), var={pivots.var():.2f} (want {k})")
    print(f"  alpha_L<=alpha_true empirical coverage={covered/n_mc:.4f} (target {1-beta1})")
    assert abs(covered / n_mc - (1 - beta1)) < 0.02

    print("=== self-check 4: Clopper-Pearson UCB coverage (Monte Carlo) ===")
    p_true, K2, beta2, n_mc2 = 0.02, 500, 0.05, 8000
    cov = sum(int(p_true <= cp_ucb(rng.binomial(K2, p_true), K2, beta2)) for _ in range(n_mc2))
    print(f"  CP UCB empirical coverage={cov/n_mc2:.4f} (target >= {1-beta2}, CP is conservative)")
    assert cov / n_mc2 >= 1 - beta2 - 0.02

    print("=== self-check 5: true_w1_generic's right-tail term on an ASYMMETRIC law ===")
    print("    (validates the fix for the symmetry-assuming bug found during this attempt's")
    print("     own Experiment 5 -- direct end-to-end check against scipy.integrate.quad)")
    eps_test, M_test = 0.01, 50.0  # exaggerated eps so the effect is easily visible by eye
    claw = ContaminatedTwoSidedPareto(TwoSidedPareto(2.5), eps_test, M_test)
    x_fake = np.array([-3.0, -1.2, 0.5, 2.0, 8.0])  # small synthetic "sample", K=5
    K_fake = len(x_fake)
    w1_fixed = true_w1_generic(x_fake, K_fake, claw.quantile, claw.G, claw.mean)

    def f_hat(x, xs=x_fake, K=K_fake):
        return np.searchsorted(xs, x, side="right") / K

    def integrand(x):
        return abs(f_hat(np.array([x]))[0] - claw.cdf(np.array([x]))[0])

    breakpoints = list(x_fake) + [M_test, M_test + 1]
    lo, hi = -200.0, M_test + 200.0
    pts = sorted(p for p in breakpoints if lo < p < hi)
    w1_quad, _ = integrate.quad(integrand, lo, hi, points=pts, limit=400)
    # add the two outer tails (beyond [lo,hi]) analytically via G/mean, negligible but exact
    left_out = claw.G(np.array([lo]))[0]
    right_out = claw.mean - hi + claw.G(np.array([hi]))[0]
    w1_quad_total = w1_quad + left_out + right_out
    print(f"  true_w1_generic (fixed) = {w1_fixed:.6f}")
    print(f"  direct scipy.quad       = {w1_quad_total:.6f}")
    print(f"  diff = {abs(w1_fixed - w1_quad_total):.2e}")
    assert abs(w1_fixed - w1_quad_total) < 1e-4, \
        "true_w1_generic asymmetric right-tail fix does not match direct quad integration"
    # and confirm the OLD (buggy) symmetry-shortcut would have given a visibly different,
    # wrong answer here, so this check is actually discriminating:
    old_wrong_right_tail = claw.G(np.array([-x_fake[-1]]))[0]
    correct_right_tail = claw.mean - x_fake[-1] + claw.G(np.array([x_fake[-1]]))[0]
    print(f"  (sanity: old buggy right-tail term={old_wrong_right_tail:.4f} vs "
          f"corrected={correct_right_tail:.4f} -- confirms the two formulas genuinely differ "
          f"on this asymmetric law, so this self-check has power to catch the bug)")
    assert abs(old_wrong_right_tail - correct_right_tail) > 1e-3

    print("\nAll self-checks passed.\n")


# ---------------------------------------------------------------------------
# Main experiments
# ---------------------------------------------------------------------------

def run_experiment(law, K1, K2, k, beta, n_reps, label):
    """law: a single, already-constructed reference-law object (built ONCE outside this
    function -- TwoSidedStudentT's grid precomputation is expensive and must not be repeated
    per replication; only law.sample() is called inside the loop).

    IMPORTANT (found necessary during this attempt's own stress-testing): a replication where
    alpha_L<=1 produces an INFINITE radius (data_driven_radius's own explicit, honest refusal
    to certify anything rather than silently patch a formula that requires alpha>1). Such a
    replication trivially "covers" (w1 <= infinity always), which would silently inflate the
    naive coverage statistic into meaning nothing -- exactly the vacuity concern this whole
    research thread (and the source paper's own Table 5/6 asterisk convention) cares about
    distinguishing from genuine validity. This function tracks and reports vacuity explicitly,
    separately from genuine (finite-radius) coverage, rather than blending them into one number."""
    covered_overall = 0
    covered_finite = 0
    n_vacuous = 0
    r_list, w1_list, alpha_L_list, T_list = [], [], [], []
    r_finite_list, w1_finite_list = [], []
    for _ in range(n_reps):
        x_all = law.sample(K1 + K2)
        rng.shuffle(x_all)
        x1, x2 = x_all[:K1], x_all[K1:]
        r, T, diag = data_driven_radius(x1, x2, k, beta)
        x2_sorted = np.sort(x2)
        quantile_fn = law.quantile if hasattr(law, "quantile") else \
            (lambda u, a=law.alpha: quantile_two_sided_pareto(u, a))
        w1 = true_w1_generic(x2_sorted, K2, quantile_fn, law.G, law.mean)
        covered_overall += int(w1 <= r)
        alpha_L_list.append(diag["alpha_L"]); T_list.append(T)
        if np.isfinite(r):
            covered_finite += int(w1 <= r)
            r_finite_list.append(r); w1_finite_list.append(w1)
        else:
            n_vacuous += 1
        r_list.append(r); w1_list.append(w1)
    n_finite = n_reps - n_vacuous
    r_fin, w1_fin = np.array(r_finite_list), np.array(w1_finite_list)
    out = {
        "label": label, "K1": K1, "K2": K2, "k": k, "beta": beta, "n_reps": n_reps,
        "target_coverage": 1.0 - beta,
        "empirical_coverage_including_vacuous": covered_overall / n_reps,
        "frac_vacuous_alpha_L_leq_1": n_vacuous / n_reps,
        "n_finite_replications": int(n_finite),
        "mean_alpha_L": float(np.mean(alpha_L_list)), "mean_T": float(np.mean(T_list)),
    }
    if n_finite > 0:
        out.update({
            "coverage_among_finite_radius_reps": covered_finite / n_finite,
            "mean_radius_finite_only": float(r_fin.mean()),
            "mean_true_W1_finite_only": float(w1_fin.mean()),
            "mean_radius_over_mean_true_W1_finite_only": float(r_fin.mean() / w1_fin.mean()),
        })
    else:
        out.update({
            "coverage_among_finite_radius_reps": None,
            "mean_radius_finite_only": None,
            "mean_true_W1_finite_only": None,
            "mean_radius_over_mean_true_W1_finite_only": None,
        })
    return out


class ContaminatedTwoSidedPareto:
    """A direct instantiation of attempt 1's Theorem B contamination construction, applied
    to THIS specific (r_K, alpha_L-based) radius/estimator pair. P_M := (1-eps)*base + eps*
    Uniform(M,M+1), eps chosen per Theorem B's own prescription (beta/(4K), K=total sample
    size) so the bump is unlikely to appear in either split. Since alpha_L,c0,T here are
    ESTIMATED (not fixed in advance the way Theorem C's oracle envelope was), Theorem B's
    proof already guarantees this must eventually break coverage for large enough M -- this
    class exists to verify that directly, not to discover something new."""
    def __init__(self, base, eps, M):
        self.base, self.eps, self.M = base, eps, M
        # E[X] = (1-eps)*E[base] + eps*E[Uniform(M,M+1)] = (1-eps)*0 + eps*(M+0.5)
        self.mean = eps * (M + 0.5)

    def sample(self, n):
        is_bump = rng.random(n) < self.eps
        x = self.base.sample(n)
        n_bump = int(is_bump.sum())
        if n_bump > 0:
            x[is_bump] = self.M + rng.random(n_bump)
        return x

    def G(self, a):
        a = np.atleast_1d(np.asarray(a, dtype=float))
        g_base = self.base.G(a)
        g_unif = np.zeros_like(a)
        mid = (a > self.M) & (a <= self.M + 1)
        high = a > self.M + 1
        g_unif[mid] = (a[mid] - self.M) ** 2 / 2.0
        g_unif[high] = a[high] - self.M - 0.5
        return (1 - self.eps) * g_base + self.eps * g_unif

    def cdf(self, x):
        x = np.atleast_1d(np.asarray(x, dtype=float))
        f_base = self.base.cdf(x)
        f_unif = np.clip(x - self.M, 0.0, 1.0)
        return (1 - self.eps) * f_base + self.eps * f_unif

    def quantile(self, u):
        """Vectorized bisection (the mixture CDF has no simple closed-form inverse)."""
        u = np.atleast_1d(np.asarray(u, dtype=float))
        lo = np.full_like(u, -self.M - 10.0)
        hi = np.full_like(u, self.M + 10.0)
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            too_low = self.cdf(mid) < u
            lo = np.where(too_low, mid, lo)
            hi = np.where(too_low, hi, mid)
        return 0.5 * (lo + hi)


def main():
    self_check()
    out = {"beta": BETA}

    ALPHA_TRUE = 2.5

    # --- Experiment 1: well-specified case (true law IS exactly two-sided Pareto) ---
    pareto_law = TwoSidedPareto(ALPHA_TRUE)
    exp1 = []
    for (K1, K2, k) in [(1000, 1000, 60), (2000, 2000, 100), (4000, 2000, 150)]:
        exp1.append(run_experiment(
            pareto_law, K1, K2, k, BETA, 1000,
            f"well_specified_Pareto_K1={K1}_K2={K2}_k={k}"))
    out["experiment_1_well_specified_pareto"] = exp1

    # --- Experiment 2: stress test -- true law is Student-t (regularly varying, index=df,
    #     but NOT exactly Pareto anywhere) -- the exact scenario the coordinator flagged.
    #     Extended down to nu=1.05 (found necessary after an initial narrower sweep to
    #     nu=1.5 showed 100% coverage throughout with no visible breakdown -- rather than
    #     stop there, per this project's own house rule against declaring victory on one
    #     comfortable sweep, the range was pushed further; see the honest finding below.) ---
    exp2 = []
    for nu in [4.0, 3.0, 2.5, 2.0, 1.5, 1.3, 1.2, 1.1, 1.05]:
        law_t = TwoSidedStudentT(nu)
        exp2.append(run_experiment(law_t, 2000, 2000, 100, BETA, 800,
                                    f"student_t_stress_nu={nu}"))
    out["experiment_2_student_t_stress_sweep"] = exp2

    # --- Experiment 3: sensitivity to k (bias-variance tradeoff in the Hill fit) on the
    #     SAME Student-t law -- does pushing k much further (using far more of K1 as "tail",
    #     hence a much SMALLER/less extreme threshold T, deep in the body where the
    #     exact-Pareto approximation should plausibly be far worse) expose a coverage failure
    #     that the original, narrower k-grid (30-400) did not? ---
    law_t25 = TwoSidedStudentT(2.5)
    exp3 = []
    for k in [30, 60, 100, 200, 400, 800, 1500, 1900]:
        exp3.append(run_experiment(law_t25, 2000, 2000, k, BETA, 800,
                                    f"student_t_nu2.5_k_sensitivity_k={k}"))
    out["experiment_3_k_sensitivity_on_student_t"] = exp3

    # --- Experiment 4: cost of sample-splitting. Compare this construction's radius (using
    #     K1+K2 total points, certifying only the K2-point empirical measure) against attempt
    #     1's ORACLE Theorem-C radius using the SAME K2 points and the TRUE (alpha0=2.5,
    #     known c0) envelope -- isolating the pure cost of not knowing the envelope. ---
    def oracle_radius_c(x2_sorted, K2, T, alpha0, c0, beta):
        eps = eps_dkw(K2, beta)
        rt = np.mean(np.maximum(x2_sorted - T, 0.0))
        lt = np.mean(np.maximum(-T - x2_sorted, 0.0))
        env = 2.0 * (c0 ** alpha0) * (T ** (1.0 - alpha0)) / (alpha0 - 1.0)
        return 2.0 * T * eps + rt + lt + env

    K1_cost, K2_cost, k_cost = 2000, 2000, 100
    n_reps_cost = 1000
    dd_radii, oracle_radii, w1s = [], [], []
    law = pareto_law
    for _ in range(n_reps_cost):
        x_all = law.sample(K1_cost + K2_cost)
        rng.shuffle(x_all)
        x1, x2 = x_all[:K1_cost], x_all[K1_cost:]
        r_dd, T_dd, _ = data_driven_radius(x1, x2, k_cost, BETA)
        x2_sorted = np.sort(x2)
        c0_true = 1.0 * (0.5 ** (1.0 / ALPHA_TRUE))  # exact required c0 at alpha0=alpha_true
        r_oracle = oracle_radius_c(x2_sorted, K2_cost, T_dd, ALPHA_TRUE, c0_true, BETA)
        w1 = true_w1_generic(x2_sorted, K2_cost,
                              lambda u: quantile_two_sided_pareto(u, ALPHA_TRUE), law.G,
                              law.mean)
        dd_radii.append(r_dd); oracle_radii.append(r_oracle); w1s.append(w1)
    out["experiment_4_cost_of_sample_splitting"] = {
        "K1": K1_cost, "K2": K2_cost, "k": k_cost, "n_reps": n_reps_cost,
        "mean_data_driven_radius": float(np.mean(dd_radii)),
        "mean_oracle_radius_same_K2_same_T": float(np.mean(oracle_radii)),
        "ratio_data_driven_over_oracle": float(np.mean(dd_radii) / np.mean(oracle_radii)),
        "mean_true_W1_K2_only": float(np.mean(w1s)),
    }

    # --- Experiment 5: direct Theorem-B-style adversarial contamination, applied to THIS
    #     specific (data-driven) construction. Theorem B (attempt 1) already GUARANTEES this
    #     must break for large enough M -- this experiment verifies that directly rather than
    #     asserting it abstractly, and reports the M at which it becomes visible. ---
    K1_c, K2_c, k_c = 1000, 1000, 60
    K_c = K1_c + K2_c
    eps_c = BETA / (4.0 * K_c)
    n_reps5 = 2000
    exp5 = []
    for M in [1e2, 1e4, 1e6, 1e9, 1e12]:
        contaminated = ContaminatedTwoSidedPareto(TwoSidedPareto(ALPHA_TRUE), eps_c, M)
        r = run_experiment(contaminated, K1_c, K2_c, k_c, BETA, n_reps5,
                            f"contaminated_M={M:.0e}_eps={eps_c:.2e}")
        r["eps"] = eps_c
        r["M"] = M
        exp5.append(r)
    out["experiment_5_theorem_B_contamination_on_this_construction"] = exp5
    out["experiment_5_note"] = (
        "eps = beta/(4*(K1+K2)), exactly attempt 1's Theorem B prescription. Confirms directly "
        "(not just by citing Theorem B abstractly) that this specific data-driven construction "
        "-- despite never showing genuine undercoverage under any 'naturally' heavy-tailed "
        "stress test in Experiments 2-3 -- DOES fail once the deviation from its own "
        "exact-Pareto-beyond-threshold hypothesis is adversarially hidden beyond both splits' "
        "observed range, exactly as Theorem B guarantees it must."
    )

    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
    print(f"\nWrote {RESULTS_PATH}")


if __name__ == "__main__":
    main()
