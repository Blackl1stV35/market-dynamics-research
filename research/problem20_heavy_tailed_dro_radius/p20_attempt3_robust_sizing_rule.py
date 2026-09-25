"""
Problem 20, attempt 3 -- turning Theorem D's certified W_1 radius into an actual
position-sizing rule, with a genuine worst-case guarantee.

Context (NOT re-derived, only reused): attempt 1 proved Theorems A-C (W_infty is
impossible for unbounded support; no data-driven radius can certify a tail functional
uniformly over the unbounded class; a FIXED, pre-specified tail envelope gives a
certified W_1 radius). Attempt 2 proved Theorem D: a genuinely DATA-DRIVEN version of
that radius via sample-splitting (K1 for an exact, finite-sample Hill-Gamma(k,1) pivot;
K2 for DKW+Clopper-Pearson certification), valid for laws that are EXACTLY Pareto beyond
an (estimated) threshold, with a precisely mapped-out boundary of validity (clean for
true tail index nu>~1.1-1.2, silently failing for nu~1.0-1.05 [REFEREE-2 2026-09-25: "silently" = undercoverage conditional on
issuing a finite radius, attempt 2 section 4.4]). The applied bridge found
real FX/gold/crypto calm-market returns sit safely at nu~2.5-4.5; crypto-crisis returns
approach (but in every re-checked instance, did not confirm crossing into) the dangerous
boundary.

THIS ATTEMPT'S GOAL: convert Theorem D's radius r_K(beta) into an explicit bet-size
fraction f, with a proven finite-sample guarantee that COMPOSES with Theorem D's own
1-beta coverage event [REFEREE-2 2026-09-25: STALE as to the level; after the 2026-09-25 restatement of Theorem D the event has
probability >= 1 - beta - P(T < T_0) on the common-alpha class, see attempt 3 note section 2.3; the sizing layer itself still adds no
term] (same event, no extra union bound -- or an honest account of why
one is needed if it turns out to be).

Two approaches are built, in the order the task specified:

(1) DISTRIBUTIONALLY-ROBUST KELLY. The naive approach (cite the standard Wasserstein-DRO
    duality result for Lipschitz objectives -- Gao & Kleywegt 2016; Blanchet & Murthy
    2019) is: for a globally L-Lipschitz objective phi, sup_{Q:W1(P,Q)<=delta} E_Q[phi]
    = E_P[phi] + delta*L. THIS ATTEMPT FOUND, BY ITS OWN HAND, THAT THE NAIVE PORT OF
    THIS TO KELLY LOG-GROWTH IS WRONG for a finite empirical sample -- caught before
    being reported, not after (see the docstring of `dro_kelly_worst_case_value` and
    `solve_T_star` below, and SELF-CHECK 2). The correct, re-derived closed form requires
    solving a 1-D root-finding problem (a mean-excess equation of EXACTLY the same shape
    Theorem C/D's own tail-integral term uses) and then evaluates to an elegant censored/
    winsorized empirical-Kelly objective. Both the wrong first guess and the corrected
    fix are documented explicitly (not silently replaced), matching this thread's own
    standing practice (attempt 1 Sec 5.4, attempt 2 Sec 4.4).
    [REFEREE-2 2026-09-25: every "WRONG" in this file means "not tight": the naive formula
    E_hat[phi] - delta is a VALID but loose lower bound on the worst case (phi_kelly is 1-Lipschitz),
    not an invalid one -- see the CORRECTED 2026-09-25 wording in the note (section 0 row 1, 3.1) and in
    solve_T_star's docstring. The identifiers dro_kelly_naive_wrong_value / naive_wrong and
    the print labels are HISTORICAL names, kept unchanged; no behaviour or number changes.]

(2) CVAR-CONSTRAINED SIZING. Reuses the known closed-form worst-case-CVaR-under-
    Wasserstein-ambiguity result (Rockafellar-Uryasev CVaR representation is a
    Lipschitz-in-the-loss function with constant f/alpha; the standard Wasserstein-DRO
    duality for Lipschitz objectives applies EXACTLY here, with NO analogue of the Kelly
    subtlety above -- proven below, not just asserted, in Sec 2). This gives a genuinely
    simple, closed-form, linear-in-f sizing rule.

Both self-checked against an independent brute-force finite-grid optimal-transport LP
(scipy.optimize.linprog) before being trusted in any Monte Carlo loop or applied to real
data -- this project's own standing verification discipline (attempt 1's true_W1 bug,
attempt 2's three bugs, all caught by exactly this kind of independent, from-scratch
recomputation).

Scope boundary (restated per the task brief): this is pure math + "does the formula
produce sane numbers on real data" validation. No trading strategy, no backtest, no
live/demo account.
"""
import json
import os
import sys
import time

import numpy as np
from scipy import stats, optimize as spopt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p20_attempt2_data_driven_envelope import (   # noqa: E402  (reused, not reimplemented)
    TwoSidedPareto, TwoSidedStudentT, data_driven_radius, quantile_two_sided_pareto,
)
from p20_applied_bridge_real_tail_indices import (  # noqa: E402  (reused, not reimplemented)
    load_fx_gold, load_crypto, log_returns, resample_last, crisis_slice,
    XAUUSD_SYSTEM_DIR, CRYPTO_DATA_DIR, CRISIS_START, CRISIS_END,
)

rng = np.random.default_rng(20260924)
RESULTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "results", "p20_attempt3_robust_sizing_rule.json")

BETA = 0.10  # matches this project's standing 90%-target convention throughout


# =============================================================================
# APPROACH 2: CVaR-DRO sizing (built first below despite being "approach 2" in the
# task ordering, because its correctness proof is a clean prerequisite lemma that
# also clarifies EXACTLY why approach 1 needed the extra correction -- see Sec 3).
# =============================================================================

def empirical_cvar(losses, alpha):
    """Rockafellar-Uryasev plug-in empirical CVaR_alpha(L) := min_t{t + E_hat[(L-t)_+]/alpha}.
    For the empirical (discrete, equal-weight) distribution, the exact minimizer t* is the
    empirical (1-alpha)-quantile (standard R-U result: the subgradient condition is
    P(L<=t)>=1-alpha>=P(L<t), satisfied by any (1-alpha)-quantile) -- np.quantile's default
    linear interpolation is used, a standard (slightly smoothed, not the only valid) choice."""
    losses = np.asarray(losses, dtype=np.float64)
    t_star = float(np.quantile(losses, 1.0 - alpha))
    cvar = t_star + float(np.mean(np.maximum(losses - t_star, 0.0))) / alpha
    return cvar, t_star


def cvar_dro_kappa(X_split2, cvar_level, radius, direction="long"):
    """kappa (per unit of fraction f) such that worst-case CVaR_alpha(loss from an f-sized
    position) = f*kappa exactly (Theorem, Sec 2 of the companion note): kappa =
    CVaR_alpha(unit loss; empirical) + radius/alpha. direction='long': loss=-X (position
    loses when the log return X<0). direction='short': loss=+X."""
    losses = -X_split2 if direction == "long" else X_split2
    cvar_hat, t_star = empirical_cvar(losses, cvar_level)
    kappa = cvar_hat + radius / cvar_level
    return kappa, cvar_hat, t_star


def cvar_sizing_rule(X_split2, cvar_level, radius, risk_budget, f_max=1.0, direction="long"):
    """f* = min(f_max, risk_budget/kappa). If kappa<=0 (no meaningful tail risk observed or
    certified at this radius/level -- essentially never happens on real return data, but
    handled explicitly rather than dividing by a non-positive number), sizing defaults to
    f_max (the risk budget cannot be violated by ANY f<=f_max in that degenerate case)."""
    kappa, cvar_hat, t_star = cvar_dro_kappa(X_split2, cvar_level, radius, direction)
    if kappa <= 0:
        return f_max, kappa, cvar_hat
    f_star = min(f_max, risk_budget / kappa)
    return f_star, kappa, cvar_hat


# =============================================================================
# APPROACH 1: DRO-Kelly -- corrected derivation (the wrong first guess is preserved
# in the docstring, not deleted, per this thread's standing practice).
# =============================================================================

def phi_kelly(f, X):
    """Single-asset Kelly log-growth for a LONG position of fraction f in an asset with
    per-period LOG return X (so simple return R=exp(X)-1, wealth relative 1+f*R). Using
    log-returns (not simple returns) for the ambiguity ball is a DELIBERATE choice matching
    the existing Wasserstein-Kelly literature (Li 2023, "Wasserstein-Kelly Portfolios";
    Sun & Boyd 2018, "Distributional Robust Kelly Gambling") -- they explicitly note that
    building the ambiguity set on simple returns is the wrong move because R=exp(X)-1 is
    not globally Lipschitz in X (dR/dX=exp(X) is unbounded above), which would make a W_1
    ball transferred from log-return space to simple-return space blow up without bound.
    Building the ball directly on X (exactly what Theorem D already certifies -- the
    applied bridge's calibration data IS period-over-period log returns) avoids that.

    [REFEREE-2 2026-09-25 -- RETRACTED IN PLACE: the attribution in the first paragraph above (that Li and
    Sun & Boyd "explicitly note" that a simple-return ball is the wrong move because R=exp(X)-1 is not
    globally Lipschitz) is NOT supported by the primary texts. Li (arXiv 2302.13979) gives other reasons
    for a log-return ball and cites Sun & Boyd (2018, arXiv 1812.10371) as an EARLIER work that used a
    simple-return ball; neither text contains the word Lipschitz -- that argument is this note's own. See
    the CORRECTION comment inside this function body (2026-09-25, referee round 1) for the full statement;
    the docstring was not updated then, which the round-2 referee caught.]"""
    # numerical safety clip: exp(50)~5.2e21 is already >20 orders of magnitude beyond any
    # plausible real OR realistically-scaled-synthetic per-period log return; this guard only
    # ever engages for the deliberately-pathological extreme tail of a heavy-tailed synthetic
    # law used to stress-test Theorem D's own radius machinery at x_m=1 (a scale where a
    # "typical" tail draw is already a 100%+ single-period move) -- found necessary during
    # this attempt's own development (an uncaught "overflow encountered in expm1" runtime
    # warning surfaced while validating true_kelly_growth_two_sided_pareto against a fresh
    # Monte Carlo sample under alpha=1.5, where a single sampled log return around 30-100+ is
    # possible; without this guard, log1p(f*inf)=inf silently corrupts a sample mean).
    # CORRECTION 2026-09-25 (referee round, citation check against the primary texts): the sentence
    # above attributing "R=exp(X)-1 is not globally Lipschitz" to Li 2023 and Sun & Boyd 2018 is
    # NOT supported.  Li (2023, arXiv 2302.13979) argues for a log-return ball because (i) a ball on
    # simple returns admits distributions with 1+R.w < 0, outside the domain of log, (ii) the inner
    # minimisation is then generally unbounded, and (iii) simple returns are not the primary source of
    # uncertainty; he cites Sun & Boyd (2018) as an EARLIER work that used a simple-return ball (Li's
    # characterisation; Sun & Boyd's own text has no statement on log versus simple returns).  Neither text
    # contains the word Lipschitz: that argument is this note's own (correct as mathematics), not a quotation.
    Xc = np.clip(X, -50.0, 50.0)
    return np.log1p(f * np.expm1(Xc))


def phi_kelly_prime(f, T):
    """d/dX[log(1+f*(exp(X)-1))] = f*exp(X) / (1+f*(exp(X)-1)), evaluated at X=T. Bounded in
    (0, 1) for every finite T and every f in (0,1): -> 0 as T->-inf, -> 1 as T->+inf. This
    saturation at exactly 1 (independent of f) as T->infinity is the fact that makes the
    NAIVE global-Lipschitz argument below produce a WRONG closed form for finite samples --
    see solve_T_star's docstring. [REFEREE-2 2026-09-25: "WRONG" here means "not tight" (a valid but
    loose lower bound), as stated in solve_T_star's docstring.]"""
    eT = np.exp(np.clip(T, -700, 700))
    return f * eT / (1.0 + f * (eT - 1.0))


def mean_excess(X, T):
    return float(np.mean(np.maximum(X - T, 0.0)))


def solve_T_star(X, delta):
    """THE CORRECTED CENTRAL STEP OF APPROACH 1 -- documented including the wrong first
    attempt, not just the fix.

    CORRECTION 2026-09-25 (referee round): the "naive" formula below is NOT an incorrect
    certificate.  phi_kelly is 1-Lipschitz, so E_Q[phi] >= E_hat[phi] - delta holds for EVERY Q in the
    ball: the naive quantity is a VALID BUT LOOSE lower bound on the infimum.  What is false is the
    claim that it EQUALS the infimum (it is 0.111 too low on the 3-atom example: 0.1846 vs 0.2958).
    Read "WRONG" below as "not tight".  No downstream number changes.

    WRONG FIRST ATTEMPT (caught before being reported, via a direct hand check -- see
    SELF-CHECK 2 below, which is exactly the check that would have caught this had it been
    missed): phi_kelly(f,.) is globally 1-Lipschitz in X for every f in (0,1) (its
    derivative phi_kelly_prime ranges over (0,1), sup=1, approached only as X->+infinity).
    The STANDARD Wasserstein-DRO duality result for a Lipschitz objective phi says
    sup_{Q:W1<=delta} E_Q[phi] = E_hat[phi] + delta*Lip(phi) EXACTLY -- this identity is
    correct WHEN IT APPLIES. Naively porting it to the INF problem (worst-case = smallest
    expected growth, phi=phi_kelly) gives inf_Q E_Q[phi_kelly] =? E_hat[phi_kelly] - delta*1.
    THIS IS WRONG for a finite/bounded-range empirical sample. The reason: phi_kelly is
    ALSO bounded BELOW (by log(1-f), the "can't lose more than 100%" floor -- a spot price
    can never go negative, so a simple return can never be worse than -100% no matter how
    negative the log return gets), and the standard "lambda>=Lip(phi) is dual-optimal"
    argument (correct for the CVaR case below, Sec on cvar_dro_kappa) requires phi to be
    UNBOUNDED in the adversarial direction for lambda=Lip to remain optimal -- exactly the
    property phi_kelly's floor breaks. A direct numerical check (three points, hand
    -computed by calculator, see SELF-CHECK 2) confirmed the naive formula's implied
    "optimal adversarial move" (shift every point left by delta, using the SAME shift for
    every point) is NOT actually a worse (smaller-E[phi]) allocation than a DIFFERENT
    reallocation using the identical W_1 transport budget -- proving the naive closed form
    could not be the true infimum.

    THE CORRECT DERIVATION (Moreau/inf-convolution duality, properly worked through for a
    CONVEX increasing phi -- phi_kelly'' > 0 everywhere, checked directly below): the true
    worst-case adversary CENSORS (winsorizes) the right tail of the empirical sample at a
    single threshold T*, moving every X_i > T* down to exactly T*. T* is pinned by the
    W_1 TOTAL-TRANSPORT-BUDGET constraint alone (independent of f, and independent of the
    SHAPE of phi_kelly beyond its being increasing): T* solves
        mean_excess(X, T*) := (1/K2)*sum_i (X_i - T*)_+ = delta
    (identical mean-excess-equation SHAPE to Theorem C/D's own tail-integral term -- not a
    coincidence, both arise from the same "how much probability mass, at what average
    distance, does the W_1 budget buy" accounting). Given T*, the exact worst-case value is
        V(f) = E_hat[phi_kelly(f, min(X, T*))]
    i.e. literally: clip/winsorize the return sample at T* (an f-INDEPENDENT, precomputable
    number, depending only on the data and delta), then run PLAIN empirical Kelly
    optimization on the censored sample. Full derivation and the cancellation that produces
    this simplification are in the companion note; SELF-CHECK 2 below verifies this
    (V(f), not the naive E_hat[phi]-delta formula) against an independent brute-force
    finite-grid optimal-transport LP."""
    Xs = np.sort(np.asarray(X, dtype=np.float64))
    n = len(Xs)
    if delta <= 0:
        return float(Xs[-1])
    lo = float(Xs[0] - (Xs[-1] - Xs[0] + 1.0) * (mean_excess(Xs, Xs[0]) / delta + 2.0))
    hi = float(Xs[-1])
    if mean_excess(Xs, lo) < delta:
        # extremely defensive fallback: extend further left until bracketed (mean_excess is
        # continuous & strictly decreasing on (-inf, max(X)) with limit +inf as T->-inf, so
        # this loop always terminates for any finite delta>0)
        span = Xs[-1] - Xs[0] + 1.0
        k = 2.0
        while mean_excess(Xs, lo) < delta:
            lo = float(Xs[0] - span * k)
            k *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mean_excess(Xs, mid) > delta:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def dro_kelly_worst_case_value(X, f, T_star):
    return float(np.mean(phi_kelly(f, np.minimum(X, T_star))))


def dro_kelly_naive_wrong_value(X, f, delta):
    """The WRONG first-attempt formula, kept callable ONLY so self-checks/experiments can
    show numerically how and by how much it differs from the corrected one -- never used
    for an actual sizing decision below."""
    return float(np.mean(phi_kelly(f, X))) - delta


def plain_kelly_optimal_f(X, f_lo=1e-4, f_hi=0.999):
    res = spopt.minimize_scalar(lambda f: -np.mean(phi_kelly(f, X)),
                                 bounds=(f_lo, f_hi), method="bounded",
                                 options={"xatol": 1e-6})
    return float(res.x), float(-res.fun)


def dro_kelly_optimal_f(X, delta, f_lo=1e-4, f_hi=0.999):
    T_star = solve_T_star(X, delta)
    res = spopt.minimize_scalar(lambda f: -dro_kelly_worst_case_value(X, f, T_star),
                                 bounds=(f_lo, f_hi), method="bounded",
                                 options={"xatol": 1e-6})
    return float(res.x), float(-res.fun), T_star


# =============================================================================
# SELF-CHECKS -- brute-force finite-grid optimal-transport LP verification of BOTH closed
# forms, run BEFORE either is trusted in a Monte Carlo loop or on real data. This is the
# check that actually caught the wrong first-attempt Kelly formula during this attempt's
# own development (see solve_T_star's docstring) -- run here as a permanent, re-checkable
# guard, not just as a one-off manual calculation.
# =============================================================================

def brute_force_transport_extremum(x_atoms, weights, objective_fn, delta,
                                    grid_lo, grid_hi, n_grid, sense):
    """Solves, via a finite-grid LP, sup or inf over probability measures Q (approximated as
    supported on a fine grid `y_grid`) of E_Q[objective_fn(y)] subject to a coupling pi from
    the discrete source (x_atoms, weights) to y_grid with total transport cost <= delta.
    Since pi is a genuine coupling between the source empirical law and (the grid
    approximation of) Q, W_1(Q,source) <= cost(pi) <= delta for any feasible pi, so the LP's
    optimum is a valid (grid-resolution-limited) approximation to the true
    sup/inf_{Q:W_1<=delta} E_Q[objective_fn] -- exact in the limit of a fine, wide enough
    grid. sense: 'max' or 'min'."""
    from scipy.optimize import linprog
    n_atoms = len(x_atoms)
    y_grid = np.linspace(grid_lo, grid_hi, n_grid)
    obj_vals = objective_fn(y_grid)                      # (n_grid,)
    cost = np.abs(x_atoms[:, None] - y_grid[None, :])    # (n_atoms, n_grid)

    n_var = n_atoms * n_grid
    c = obj_vals[None, :].repeat(n_atoms, axis=0).ravel()
    if sense == "max":
        c = -c  # linprog minimizes

    # equality constraints: sum_j pi[i,j] = weights[i] for each atom i
    A_eq = np.zeros((n_atoms, n_var))
    for i in range(n_atoms):
        A_eq[i, i * n_grid:(i + 1) * n_grid] = 1.0
    b_eq = weights

    # inequality: sum_{i,j} pi[i,j]*cost[i,j] <= delta
    A_ub = cost.ravel()[None, :]
    b_ub = np.array([delta])

    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                   bounds=(0, None), method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")
    val = -res.fun if sense == "max" else res.fun
    return float(val)


def self_check():
    print("=== SELF-CHECK 1: CVaR-Wasserstein closed form vs brute-force transport LP ===")
    x_atoms = np.array([-3.5, -2.0, -1.1, -0.3, 0.2, 0.6, 1.4, 2.8])
    weights = np.full(8, 1.0 / 8.0)
    for f, alpha, delta in [(0.3, 0.05, 0.4), (0.6, 0.10, 0.2), (0.15, 0.05, 1.0)]:
        cvar_hat, t_star = empirical_cvar(-x_atoms, alpha)  # long position, loss=-X
        closed_form = f * (cvar_hat + delta / alpha)

        def psi(y, f=f, t_star=t_star, alpha=alpha):
            loss = -f * y
            return t_star * f + np.maximum(loss - f * t_star, 0.0) / alpha
            # NOTE: for a position of size f, loss=-f*y; the R-U representation at the SAME
            # t (scaled by f) gives t*f + (loss-f*t)_+/alpha = f*[t + (-y-t)_+/alpha], i.e.
            # exactly f*psi_{1,t}(y) -- so worst-case E_Q[psi] over the SAME ball scales by f
            # linearly, consistent with kappa's own f-linearity claimed above; the brute
            # force LP is run on this f-scaled function directly as an independent check
            # that does not presuppose that linearity.
        # grid must be wide enough that a SINGLE atom could spend the ENTIRE transport
        # budget alone (worst case: moving one atom of the smallest weight uses up to
        # delta/min(weight) of distance) -- too narrow a grid silently UNDERESTIMATES the
        # true sup by clipping off the optimal transport destination (found the hard way
        # on the delta=1.0 case below: a first attempt at this self-check used a
        # 3*delta-based margin and got a spurious 4.8% "mismatch" that vanished entirely
        # once the grid was widened to actually reach the true optimal destination --
        # a genuine self-caught test-harness bug, not a formula error, kept documented here
        # rather than silently widening the grid with no explanation).
        reach = delta / weights.min() + 2.0
        brute = brute_force_transport_extremum(
            x_atoms, weights, lambda y: psi(y), delta,
            grid_lo=x_atoms.min() - reach, grid_hi=x_atoms.max() + reach,
            n_grid=4000, sense="max")
        rel_err = abs(brute - closed_form) / max(abs(closed_form), 1e-9)
        print(f"  f={f}, alpha={alpha}, delta={delta}: closed_form={closed_form:.6f}  "
              f"brute_LP={brute:.6f}  rel_err={rel_err:.4%}")
        assert rel_err < 0.01, "CVaR closed-form vs brute-force LP mismatch"
    print("  PASSED: CVaR closed form matches brute-force transport LP to <1% on every case.\n")

    print("=== SELF-CHECK 2: DRO-Kelly -- WRONG naive formula vs CORRECTED formula vs "
          "brute-force transport LP (this is the check that caught the bug) ===")
    x_atoms2 = np.array([0.0, 1.0, 2.0])
    weights2 = np.full(3, 1.0 / 3.0)
    f_test, delta_test = 0.5, 0.5
    T_star = solve_T_star(x_atoms2, delta_test)
    corrected = dro_kelly_worst_case_value(x_atoms2, f_test, T_star)
    naive_wrong = dro_kelly_naive_wrong_value(x_atoms2, f_test, delta_test)
    brute = brute_force_transport_extremum(
        x_atoms2, weights2, lambda y: phi_kelly(f_test, y), delta_test,
        grid_lo=-30.0, grid_hi=x_atoms2.max() + 1.0, n_grid=6000, sense="min")
    print(f"  T* = {T_star:.6f} (solves mean_excess(X,T*)={delta_test})")
    print(f"  naive WRONG formula  (E_hat[phi]-delta)      = {naive_wrong:.6f}")
    print(f"  corrected formula    (censor at T*, mean phi) = {corrected:.6f}")
    print(f"  brute-force transport LP (grid, independent)  = {brute:.6f}")
    print(f"  |corrected - brute| = {abs(corrected-brute):.2e}   "
          f"|naive - brute| = {abs(naive_wrong-brute):.2e}")
    assert abs(corrected - brute) < 3e-3, \
        "Corrected DRO-Kelly formula does not match brute-force transport LP"
    assert abs(naive_wrong - brute) > 0.05, \
        "Naive formula should be VISIBLY wrong on this example -- if not, the check has no power"
    print("  PASSED: corrected formula matches the brute-force LP; naive formula is "
          "confirmed visibly wrong (this is the actual bug-catching check, not a formality).\n")

    print("=== SELF-CHECK 3: DRO-Kelly corrected formula on a SECOND, larger, less "
          "contrived example (8 atoms, asymmetric weights via repeated atoms) ===")
    x_atoms3 = np.array([-1.5, -0.8, -0.2, 0.1, 0.1, 0.4, 0.9, 1.6])
    weights3 = np.full(8, 1.0 / 8.0)
    for f_test2, delta_test2 in [(0.3, 0.3), (0.7, 0.15), (0.4, 0.6)]:
        T_star2 = solve_T_star(x_atoms3, delta_test2)
        corrected2 = dro_kelly_worst_case_value(x_atoms3, f_test2, T_star2)
        brute2 = brute_force_transport_extremum(
            x_atoms3, weights3, lambda y: phi_kelly(f_test2, y), delta_test2,
            grid_lo=-40.0, grid_hi=x_atoms3.max() + 1.0, n_grid=6000, sense="min")
        diff = abs(corrected2 - brute2)
        print(f"  f={f_test2}, delta={delta_test2}: T*={T_star2:.4f} corrected={corrected2:.6f} "
              f"brute_LP={brute2:.6f} diff={diff:.2e}")
        assert diff < 3e-3, "Corrected DRO-Kelly formula mismatch on second example"
    print("  PASSED.\n")

    print("=== SELF-CHECK 4: mean_excess / solve_T_star round-trips exactly ===")
    for _ in range(20):
        n = rng.integers(5, 50)
        x = rng.standard_t(3.0, size=n)
        delta = float(rng.uniform(1e-3, 3.0))
        T = solve_T_star(x, delta)
        me = mean_excess(x, T)
        assert abs(me - delta) < 1e-6, f"solve_T_star round-trip failed: {me} vs {delta}"
    print("  PASSED: solve_T_star inverts mean_excess to <1e-6 on 20 random cases.\n")

    print("All self-checks passed.\n")


# =============================================================================
# Ground-truth (population-level, exact) risk/growth functionals for the synthetic
# TwoSidedPareto law, used ONLY to check the SIZING RULE's finite-sample coverage claim
# against the true, known population object (not an approximation).
# =============================================================================

def true_cvar_two_sided_pareto(law, f, cvar_level, direction="long"):
    """Exact population CVaR_level(loss) for a position of fraction f in TwoSidedPareto law.
    loss = -f*X (long) or f*X (short). q_{1-level}(loss) = -f*q_level(X) (long) via the
    negation-quantile identity; loss's G-type term expressed via the law's own EXACT closed
    -form G(a)=E[(a-X)_+] (no approximation, no Monte Carlo)."""
    sgn = -1.0 if direction == "long" else 1.0
    q_X = quantile_two_sided_pareto(np.array([cvar_level]), law.alpha, law.x_m)[0]
    t_star = sgn * f * q_X  # = -f*q_level(X) for long
    # E[(loss - t_star)_+] where loss = sgn*f*X: (sgn*f*X - t_star)_+ = f*(sgn*X - sgn*q_X)_+
    # = f*sgn*(X - q_X)_+ if sgn=+1 [short: (X-q_X)_+], or f*(q_X - X)_+ if sgn=-1 [long].
    if direction == "long":
        excess = f * law.G(np.array([q_X]))[0]   # E[(q_X - X)_+] = G(q_X)
    else:
        excess = f * (law.mean - q_X + law.G(np.array([q_X]))[0])  # E[(X-q_X)_+]
    return float(t_star + excess / cvar_level)


def true_kelly_growth_two_sided_pareto(law, f, n_mc=300_000):
    """Population E_P[phi_kelly(f,X)] for X~TwoSidedPareto, via a large fresh i.i.d. Monte
    Carlo sample (not the calibration data -- an independent draw from the KNOWN true law).

    An earlier version of this function used a quantile-transform quadrature over u in
    (1e-7, 1-1e-7) -- caught, during this attempt's own development, to silently overflow for
    heavy tails: quantile_two_sided_pareto(1-1e-7, alpha=1.5) is approx 29000, and
    phi_kelly's exp(29000) is +inf in float64 (overflow boundary is exp(~709)), corrupting
    the trapezoid sum into +inf for alpha=1.5 specifically (alpha=2.5's own extreme quantile,
    approx 475, stayed just under the float64 overflow threshold, which is why the bug did not
    surface at every alpha_true tested -- exactly the kind of "checked at one comfortable
    parameter value, silently wrong at another" pattern this whole thread's own house rule
    warns about). A large-sample Monte Carlo estimate (matching the style already used for
    TwoSidedStudentT in Experiment 3) sidesteps this: phi_kelly's own internal safety clip
    (see its docstring) bounds any single extreme draw's contribution to a negligible
    O(1/n_mc) effect on the sample mean, rather than an uncontrolled overflow."""
    x = law.sample(n_mc)
    return float(np.mean(phi_kelly(f, x)))


# =============================================================================
# Experiment 1: synthetic end-to-end coverage test, CVaR-DRO sizing rule
# =============================================================================

def run_experiment_1_cvar_coverage(alpha_true, K1, K2, k, beta, cvar_level, risk_budget,
                                    n_reps, f_max=1.0):
    law = TwoSidedPareto(alpha_true)
    n_within_budget = 0
    n_vacuous = 0
    f_stars, kappas = [], []
    true_cvars = []
    for _ in range(n_reps):
        x_all = law.sample(K1 + K2)
        rng.shuffle(x_all)
        x1, x2 = x_all[:K1], x_all[K1:]
        r, T, diag = data_driven_radius(x1, x2, k, beta)
        if not np.isfinite(r):
            n_vacuous += 1
            continue
        f_star, kappa, cvar_hat = cvar_sizing_rule(x2, cvar_level, r, risk_budget, f_max)
        true_cvar = true_cvar_two_sided_pareto(law, f_star, cvar_level, "long")
        within = true_cvar <= risk_budget + 1e-9
        n_within_budget += int(within)
        f_stars.append(f_star); kappas.append(kappa); true_cvars.append(true_cvar)
    n_finite = n_reps - n_vacuous
    out = {
        "alpha_true": alpha_true, "K1": K1, "K2": K2, "k": k, "beta": beta,
        "cvar_level": cvar_level, "risk_budget": risk_budget, "n_reps": n_reps,
        "target_coverage": 1.0 - beta,
        "n_vacuous_alpha_L_leq_1": n_vacuous,
        "n_finite": n_finite,
        "coverage_among_finite": (n_within_budget / n_finite) if n_finite else None,
        "mean_f_star": float(np.mean(f_stars)) if f_stars else None,
        "mean_kappa": float(np.mean(kappas)) if kappas else None,
        "mean_true_cvar_at_f_star": float(np.mean(true_cvars)) if true_cvars else None,
    }
    return out


# =============================================================================
# Experiment 2: synthetic end-to-end coverage test, DRO-Kelly sizing rule
# =============================================================================

def run_experiment_2_dro_kelly_coverage(alpha_true, K1, K2, k, beta, n_reps, f_max=0.999):
    law = TwoSidedPareto(alpha_true)
    n_within_guarantee = 0
    n_vacuous = 0
    f_stars, guaranteed_vals, true_vals, plain_kelly_fs = [], [], [], []
    for _ in range(n_reps):
        x_all = law.sample(K1 + K2)
        rng.shuffle(x_all)
        x1, x2 = x_all[:K1], x_all[K1:]
        r, T, diag = data_driven_radius(x1, x2, k, beta)
        if not np.isfinite(r):
            n_vacuous += 1
            continue
        f_star, v_guaranteed, T_star = dro_kelly_optimal_f(x2, r, f_hi=f_max)
        true_growth = true_kelly_growth_two_sided_pareto(law, f_star)
        within = true_growth >= v_guaranteed - 1e-9
        n_within_guarantee += int(within)
        f_stars.append(f_star); guaranteed_vals.append(v_guaranteed); true_vals.append(true_growth)
        f_plain, _ = plain_kelly_optimal_f(x2, f_hi=f_max)
        plain_kelly_fs.append(f_plain)
    n_finite = n_reps - n_vacuous
    out = {
        "alpha_true": alpha_true, "K1": K1, "K2": K2, "k": k, "beta": beta, "n_reps": n_reps,
        "target_coverage": 1.0 - beta,
        "n_vacuous_alpha_L_leq_1": n_vacuous,
        "n_finite": n_finite,
        "coverage_among_finite": (n_within_guarantee / n_finite) if n_finite else None,
        "mean_f_star_dro_kelly": float(np.mean(f_stars)) if f_stars else None,
        "mean_f_star_plain_kelly": float(np.mean(plain_kelly_fs)) if plain_kelly_fs else None,
        "mean_guaranteed_value": float(np.mean(guaranteed_vals)) if guaranteed_vals else None,
        "mean_true_growth_at_dro_f_star": float(np.mean(true_vals)) if true_vals else None,
    }
    return out


# =============================================================================
# Experiment 3: boundary/degradation sweep across the true tail index nu (Student-t),
# reusing attempt 2's own TwoSidedStudentT class -- does the SIZING RULE inherit
# Theorem D's exact ~1.0-1.1 danger zone, or does something break earlier/differently?
# =============================================================================

def run_experiment_3_boundary_sweep(nus, K1, K2, k, beta, cvar_level, risk_budget, n_reps):
    out = []
    for nu in nus:
        law = TwoSidedStudentT(nu)
        n_vacuous = 0
        n_within_budget_cvar = 0
        f_stars_cvar, f_stars_kelly, kappas = [], [], []
        n_finite = 0
        for _ in range(n_reps):
            x_all = law.sample(K1 + K2)
            rng.shuffle(x_all)
            x1, x2 = x_all[:K1], x_all[K1:]
            r, T, diag = data_driven_radius(x1, x2, k, beta)
            if not np.isfinite(r):
                n_vacuous += 1
                continue
            n_finite += 1
            f_star, kappa, cvar_hat = cvar_sizing_rule(x2, cvar_level, r, risk_budget)
            f_stars_cvar.append(f_star); kappas.append(kappa)
            # "true" CVaR for Student-t via a large fresh i.i.d. sample (no closed form used
            # here -- Student-t's CVaR has no simple closed form the way Pareto's does; a
            # large (200k) fresh Monte Carlo sample gives a low-noise ground truth instead)
            fresh = law.sample(200_000)
            loss = -f_star * fresh
            cvar_true, _ = empirical_cvar(loss, cvar_level)
            n_within_budget_cvar += int(cvar_true <= risk_budget + 1e-6)
            f_dro_kelly, _, _ = dro_kelly_optimal_f(x2, r)
            f_stars_kelly.append(f_dro_kelly)
        out.append({
            "nu": nu, "n_reps": n_reps,
            "frac_vacuous": n_vacuous / n_reps,
            "n_finite": n_finite,
            "cvar_coverage_among_finite": (n_within_budget_cvar / n_finite) if n_finite else None,
            "mean_f_star_cvar": float(np.mean(f_stars_cvar)) if f_stars_cvar else None,
            "mean_f_star_dro_kelly": float(np.mean(f_stars_kelly)) if f_stars_kelly else None,
            "mean_kappa": float(np.mean(kappas)) if kappas else None,
        })
        print(f"  nu={nu}: vacuous={out[-1]['frac_vacuous']:.3f} "
              f"cvar_coverage={out[-1]['cvar_coverage_among_finite']} "
              f"mean_f_cvar={out[-1]['mean_f_star_cvar']} "
              f"mean_f_kelly={out[-1]['mean_f_star_dro_kelly']}")
    return out


# =============================================================================
# Experiment 4: real data
# =============================================================================

def apply_sizing_rules_to_real_series(returns, label, K1, K2, k, beta, cvar_level,
                                       risk_budgets, f_max=1.0):
    n = len(returns)
    if n < K1 + K2:
        K1 = K2 = n // 2
    # use the MOST RECENT K1+K2 observations (a realistic rolling-calibration-window choice)
    x_all = returns[-(K1 + K2):]
    x1, x2 = x_all[:K1], x_all[K1:]
    r, T, diag = data_driven_radius(x1, x2, k, beta)
    out = {"label": label, "n_total": int(n), "K1": K1, "K2": K2, "k": k,
           "radius": r if np.isfinite(r) else None, "threshold_T": T,
           "alpha_hill": diag["alpha_hill"], "alpha_L": diag["alpha_L"]}
    if not np.isfinite(r):
        out["vacuous"] = True
        return out
    out["vacuous"] = False

    f_plain_kelly, growth_plain = plain_kelly_optimal_f(x2)
    f_dro_kelly, v_dro_kelly, T_star_kelly = dro_kelly_optimal_f(x2, r)
    out["plain_kelly_f_star"] = f_plain_kelly
    out["plain_kelly_growth_at_f_star"] = growth_plain
    out["dro_kelly_f_star"] = f_dro_kelly
    out["dro_kelly_guaranteed_growth_at_f_star"] = v_dro_kelly
    out["dro_kelly_T_star"] = T_star_kelly
    out["dro_kelly_guaranteed_growth_at_plain_kelly_f"] = dro_kelly_worst_case_value(
        x2, f_plain_kelly, T_star_kelly)

    cvar_sizes = {}
    for cb in risk_budgets:
        f_star, kappa, cvar_hat = cvar_sizing_rule(x2, cvar_level, r, cb, f_max)
        cvar_sizes[f"budget_{cb}"] = {
            "f_star": f_star, "kappa": kappa, "empirical_cvar_unit_f": cvar_hat,
        }
    out[f"cvar_sizing_alpha={cvar_level}"] = cvar_sizes
    return out


def load_real_series():
    # CORRECTION 2026-09-25 (referee finding 3): the four XAUUSD series built below still contain
    # the MT5 24/7 flat filler (about 32% of hourly and 34% of 1-minute returns are exact zeros; the
    # daily series includes filler weekend days).  Published numbers are left reproducible; the
    # filler-free recomputation is p20_referee_round_real_data_filler.py.  Also: the note's "n" column
    # is the series length, but main() below uses only the LAST min(n, 8000) observations
    # (K1=K2<=4000) -- for the 1-minute row that is ~5.5 calendar days.
    series = {}

    print("  loading XAUUSD...")
    df = load_fx_gold(os.path.join(XAUUSD_SYSTEM_DIR, "bars_2020_2026.csv"))
    series["XAUUSD_1min_full"] = log_returns(df["close"])
    series["XAUUSD_hourly_full"] = log_returns(resample_last(df, "1h"))
    series["XAUUSD_daily_full"] = log_returns(resample_last(df, "1D"))
    df_crisis = crisis_slice(df)
    series["XAUUSD_hourly_covid_crisis"] = log_returns(resample_last(df_crisis, "1h"))
    del df, df_crisis

    print("  loading BTCUSDT...")
    dfb = load_crypto(os.path.join(CRYPTO_DATA_DIR, "BTCUSDT_spot_1h_full.csv"))
    series["BTCUSDT_hourly_full"] = log_returns(dfb["close"])
    dfb_crisis = crisis_slice(dfb)
    series["BTCUSDT_hourly_covid_crisis"] = log_returns(dfb_crisis["close"])
    del dfb, dfb_crisis

    return series


# =============================================================================
# Main
# =============================================================================

def main():
    t0 = time.time()
    self_check()

    out = {"beta": BETA}

    print("=== Experiment 1: synthetic end-to-end coverage, CVaR-DRO sizing rule "
          "(well-specified Pareto) ===")
    exp1 = []
    for alpha_true in [2.5, 1.5]:
        for cvar_level, risk_budget in [(0.05, 0.05), (0.01, 0.10)]:
            res = run_experiment_1_cvar_coverage(
                alpha_true, K1=1500, K2=1500, k=80, beta=BETA,
                cvar_level=cvar_level, risk_budget=risk_budget, n_reps=1500)
            print(f"  alpha_true={alpha_true} cvar_level={cvar_level} budget={risk_budget}: "
                  f"coverage={res['coverage_among_finite']} mean_f*={res['mean_f_star']} "
                  f"vacuous={res['n_vacuous_alpha_L_leq_1']}/{res['n_reps']}")
            exp1.append(res)
    out["experiment_1_cvar_synthetic_coverage"] = exp1

    print("\n=== Experiment 2: synthetic end-to-end coverage, DRO-Kelly sizing rule "
          "(well-specified Pareto) ===")
    exp2 = []
    for alpha_true in [2.5, 1.5]:
        res = run_experiment_2_dro_kelly_coverage(
            alpha_true, K1=1500, K2=1500, k=80, beta=BETA, n_reps=1000)
        print(f"  alpha_true={alpha_true}: coverage={res['coverage_among_finite']} "
              f"mean_f*_dro={res['mean_f_star_dro_kelly']} "
              f"mean_f*_plain={res['mean_f_star_plain_kelly']} "
              f"vacuous={res['n_vacuous_alpha_L_leq_1']}/{res['n_reps']}")
        exp2.append(res)
    out["experiment_2_dro_kelly_synthetic_coverage"] = exp2

    print("\n=== Experiment 3: boundary sweep across true tail index nu (Student-t stress) ===")
    nus = [4.0, 2.5, 1.5, 1.3, 1.2, 1.1, 1.05, 1.02, 1.01]
    exp3 = run_experiment_3_boundary_sweep(
        nus, K1=1500, K2=1500, k=80, beta=BETA, cvar_level=0.05, risk_budget=0.05, n_reps=400)
    out["experiment_3_boundary_sweep_student_t"] = exp3

    print("\n=== Experiment 4: real data ===")
    real_series = load_real_series()
    exp4 = []
    for label, x in real_series.items():
        K = min(len(x), 8000)
        K1 = K2 = K // 2
        k_real = max(30, min(300, K2 // 15))
        print(f"  {label}: n={len(x)}, using K1=K2={K2}, k={k_real}")
        res = apply_sizing_rules_to_real_series(
            x, label, K1, K2, k_real, BETA, cvar_level=0.05,
            risk_budgets=[0.01, 0.02, 0.05])
        print(f"    radius={res.get('radius')} alpha_hill={res.get('alpha_hill')} "
              f"plain_kelly_f*={res.get('plain_kelly_f_star')} "
              f"dro_kelly_f*={res.get('dro_kelly_f_star')} "
              f"cvar_f*(budget=0.02)={res.get('cvar_sizing_alpha=0.05', {}).get('budget_0.02', {}).get('f_star')}")
        exp4.append(res)
    out["experiment_4_real_data"] = exp4

    out["wall_clock_seconds"] = time.time() - t0
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2, default=str)
    print(f"\nWrote {RESULTS_PATH}  (total {out['wall_clock_seconds']:.1f}s)")


if __name__ == "__main__":
    main()
