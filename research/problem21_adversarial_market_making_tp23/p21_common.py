"""
Shared environment / regret utilities for problem 21 (adversarial market making,
action-dependent feedback, Maran & Restelli COLT 2026, arXiv:2605.19584).

Notation matches the paper exactly:
  V_t ~ F iid (valuations), M_t = market price sequence (oblivious adversarial here).
  J_t(b,a) = F(b)(M_t-b) + S(a)(a-M_t),  S = 1-F.
  Static regret R_T = sup_{b,a in [0,1]} sum_t J_t(b,a) - sum_t J_t(B_t,A_t).

Because J_t(b,a;M_t) is affine (separable) in M_t for fixed (b,a):
  sup_{b,a} sum_t J_t(b,a) = T * [ sup_b (mu_hat_T - b) F(b)  +  sup_a (a - mu_hat_T) S(a) ]
with mu_hat_T = (1/T) sum_t M_t. Each 1-D sup is computed on a fine grid (not the
algorithms' own sqrt(T) decision grid) so the regret benchmark is a faithful
approximation of the true continuum sup_{b,a in [0,1]}, independent of whatever
discretization an algorithm under test happens to use internally.
"""
import numpy as np
from scipy import stats

FINE_GRID = np.linspace(0.0, 1.0, 4001)


def make_F(kind: str):
    """Returns (cdf(x)->array, sampler(rng, n)->array) for a valuation law F on [0,1]."""
    if kind == "beta22":
        # Beta(2,2): bounded density on [0,1], min density = 1.5 at endpoints (>0 everywhere).
        dist = stats.beta(2, 2)
    elif kind == "uniform":
        dist = stats.uniform(0, 1)
    elif kind == "beta2020":
        # Beta(20,20): heavily concentrated near 0.5, very low density near the edges,
        # a "thin / near-degenerate" stress instance.
        dist = stats.beta(20, 20)
    elif kind == "beta0505":
        # Beta(0.5,0.5): U-shaped, density -> infinity at both endpoints (unbounded density,
        # opposite pathology, included as an extra stress case).
        dist = stats.beta(0.5, 0.5)
    else:
        raise ValueError(kind)

    def cdf(x):
        return dist.cdf(x)

    def sampler(rng, n):
        return dist.rvs(size=n, random_state=rng)

    return cdf, sampler


def true_optimum_J(cdf, mu: float):
    """sup_{b,a in [0,1]} J(b,a;mu) via fine-grid search on the separable 1-D pieces.
    Returns (b_star, a_star, J_star)."""
    Fb = cdf(FINE_GRID)
    term_b = (mu - FINE_GRID) * Fb
    ib = int(np.argmax(term_b))
    b_star = FINE_GRID[ib]

    Sa = 1.0 - cdf(FINE_GRID)
    term_a = (FINE_GRID - mu) * Sa
    ia = int(np.argmax(term_a))
    a_star = FINE_GRID[ia]

    return b_star, a_star, float(term_b[ib] + term_a[ia])


def realized_sum_J(cdf, B, A, M):
    """sum_t J_t(B_t,A_t) = sum_t F(B_t)(M_t-B_t) + S(A_t)(A_t-M_t), vectorized."""
    Fb = cdf(B)
    Sa = 1.0 - cdf(A)
    return float(np.sum(Fb * (M - B) + Sa * (A - M)))


def regret(cdf, B, A, M):
    """Exact static regret R_T for a realized (B_t,A_t,M_t) path, benchmark computed
    from the realized mu_hat_T (equation 5 of the paper)."""
    T = len(M)
    mu_hat_T = float(np.mean(M))
    _, _, Jstar = true_optimum_J(cdf, mu_hat_T)
    return T * Jstar - realized_sum_J(cdf, B, A, M)


# ---------------------------------------------------------------------------
# Oblivious adversarial M_t sequence generators (all deterministic given T;
# "oblivious" = fixed in advance, independent of any algorithm randomness).
# ---------------------------------------------------------------------------

def m_ramp(T):
    """Slow linear ramp 0 -> 1 across the whole horizon."""
    return np.linspace(0.0, 1.0, T)


def m_block(T, n_blocks):
    """Piecewise-constant, alternating 0.1 / 0.9 across n_blocks equal blocks."""
    M = np.empty(T)
    edges = np.linspace(0, T, n_blocks + 1).astype(int)
    for i in range(n_blocks):
        lo, hi = edges[i], edges[i + 1]
        M[lo:hi] = 0.9 if i % 2 == 0 else 0.1
    return M


def m_fast_oscillation(T):
    """Fastest possible adversarial noise: alternates every single round.
    [REFEREE-2 2026-09-25] Deterministic period-2 alternation 0.9/0.1 (mean 0.5). It is an
    oblivious sequence, but it also satisfies the paper's Assumption 6 (global mean
    reversion) with mu=0.5, so it lies inside the paper's mean-reverting class, where
    LazyOPSR has an O~(sqrt T) w.h.p. bound (Theorem 4). It is not shown to be a hard
    instance for the paper's Theorem 5 setting in any proved sense."""
    M = np.empty(T)
    M[0::2] = 0.9
    M[1::2] = 0.1
    return M


def m_constant(T, level=0.5):
    return np.full(T, level)
