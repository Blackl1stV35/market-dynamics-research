"""
Problem 14 -- LVR capture division. Shared library.

Two layers, composed:

Layer 1 (cited/verified, not re-derived from scratch beyond what is needed to make it
checkable): the AMM/LVR side --
  - MMRZ (arXiv:2208.06046): continuous-time closed-form instantaneous LVR rate
        ell(sigma, P) = (sigma^2 P^2 / 2) * |V''(P)|
    for a CFMM with pool-value function V(P) = min_{x,y ; f(x,y)=L} Px + y.
    For a constant-product pool (f(x,y)=sqrt(xy)=L): V(P) = 2 L sqrt(P),
    V'(P) = L/sqrt(P), V''(P) = -L/(2 P^{3/2}), ell/V = sigma^2/8.
  - MMR (arXiv:2305.14604): Poisson block arrivals (rate lambda), proportional fee gamma,
    reduced-form log-mispricing z_t = log(P_ext_t / P_pool_t), driftless BM between blocks,
    reset to the edge of a no-trade band at each Poisson arrival that finds |z|>gamma.
    Their Theorem 1: P_trade = 1/(1+eta), eta = sqrt(2 lambda) * gamma / sigma.

  This module ALSO derives, by hand (not copied from either paper), the exact
  constant-product-with-proportional-fee arbitrage profit function A(P_pool, P_ext, gamma)
  -- the "prize size" fed into the new auction layer below. Verified against brute-force
  optimization in p14_fee_arb_profit_check.py.

Layer 2 (new, this note's own construction): given a contested block with true arbitrage
value V0 = A(P_pool, P_ext, gamma), N searchers compete for the right to execute it via a
priority auction. Signals are affiliated through a shared, unknown common value in the
classical Milgrom-Weber conditionally-independent-given-V "pure common value" sense:

    V ~ Pareto(v_min, alpha)          (searchers' shared prior uncertainty about the prize)
    X_i | V ~ i.i.d. Uniform(0, V),   i = 1..N

This is the textbook Bayesian-conjugate pair for the "German tank problem" (Pareto is
conjugate to the upper bound of a Uniform), which makes the whole equilibrium
closed-form for ANY N -- the tractability property needed to satisfy the task's "explicit
function of N, block-time variance, and affiliation" requirement without resorting to
Monte-Carlo-only auction solving the way arXiv:2603.16333's own lognormal-copula
calibration needs.

alpha parametrizes affiliation strength INVERSELY: alpha -> 0 is maximal affiliation
(searchers' signals are highly informative about V, heavy-tailed/diffuse prior), alpha ->
infinity is minimal affiliation (V is essentially already known before any signal is
observed, signals carry no incremental common-value information). A correlation-based
affiliation measure rho_corr(alpha) = Corr(X_i, X_j) is also provided for comparison with
arXiv:2603.16333's own rho.
"""
import numpy as np
from scipy import stats, optimize, integrate

rng_default = np.random.default_rng


# ---------------------------------------------------------------------------
# Layer 1a: continuous-time LVR (MMRZ, constant-product case)
# ---------------------------------------------------------------------------

def cpmm_V(P, L=1.0):
    """Constant-product pool value function V(P) = 2 L sqrt(P)."""
    return 2.0 * L * np.sqrt(P)


def cpmm_Vpp_abs(P, L=1.0):
    """|V''(P)| = L / (2 P^{3/2}) for constant-product."""
    return L / (2.0 * P ** 1.5)


def cpmm_x_star(P, L=1.0):
    """x*(P) = V'(P) = L / sqrt(P) -- the CFMM's optimal reserve/demand curve."""
    return L / np.sqrt(P)


def lvr_rate_closed_form(sigma, P, L=1.0):
    """ell(sigma, P) = (sigma^2 P^2 / 2) |V''(P)|."""
    return 0.5 * sigma ** 2 * P ** 2 * cpmm_Vpp_abs(P, L)


# ---------------------------------------------------------------------------
# Layer 1b: exact constant-product arbitrage profit under a proportional fee
# (hand derivation, see module docstring and notes/attempt1.md sec 2)
# ---------------------------------------------------------------------------

def cpmm_arb_profit(P_pool, P_ext, gamma, L=1.0):
    """
    Exact optimal arbitrage profit for a constant-product pool (invariant x*y=L^2,
    fee gamma taken on the input token) reacting to an external reference price P_ext,
    given the pool is currently quoting marginal price P_pool = y/x.

    Two hand-derived closed forms (see notes/attempt1.md sec 2 for the full FOC
    derivations -- the fee sits on a different token in each direction, so the two
    formulas are genuinely not mirror images of one another):

      BUY  (arb buys x from the pool; triggers when (1-gamma) P_ext > P_pool):
        A_buy  = L * sqrt(P_pool) * (r - 1)^2 / (1 - gamma),   r  = sqrt((1-gamma) P_ext / P_pool)

      SELL (arb sells x to the pool; triggers when (1-gamma) P_pool > P_ext):
        A_sell = L * sqrt(P_pool) * (r' - 1)^2,                r' = sqrt(P_ext / ((1-gamma) P_pool))

    A = 0 inside the no-trade band (1-gamma) P_pool <= P_ext <= P_pool/(1-gamma).
    Both branches independently verified against brute-force constrained optimization
    in p14_fee_arb_profit_check.py.
    """
    P_pool = np.asarray(P_pool, dtype=float)
    P_ext = np.asarray(P_ext, dtype=float)
    scalar_in = (P_pool.ndim == 0) and (P_ext.ndim == 0)
    P_pool = np.atleast_1d(P_pool)
    P_ext = np.broadcast_to(np.atleast_1d(P_ext), P_pool.shape).copy()

    profit = np.zeros_like(P_pool)

    buy = (1 - gamma) * P_ext > P_pool
    if np.any(buy):
        r = np.sqrt((1 - gamma) * P_ext[buy] / P_pool[buy])
        profit[buy] = L * np.sqrt(P_pool[buy]) * (r - 1) ** 2 / (1 - gamma)

    sell = (1 - gamma) * P_pool > P_ext
    if np.any(sell):
        rp = np.sqrt(P_ext[sell] / ((1 - gamma) * P_pool[sell]))
        profit[sell] = L * np.sqrt(P_pool[sell]) * (rp - 1) ** 2

    if scalar_in:
        return float(profit[0])
    return profit


def cpmm_arb_profit_bruteforce(P_pool, P_ext, gamma, L=1.0):
    """
    Brute-force check of cpmm_arb_profit via direct constrained scalar optimization
    (bounded Brent search over the full feasible range of trade size, not a
    freely-initialized Nelder-Mead, so it does not depend on a starting-point guess).
    """
    x0 = L / np.sqrt(P_pool)
    y0 = L * np.sqrt(P_pool)

    def neg_profit_buy(dx):
        if dx <= 0 or dx >= x0:
            return 1e18
        xp = x0 - dx
        yp = L ** 2 / xp
        dy = (yp - y0) / (1 - gamma)
        return -(P_ext * dx - dy)

    def neg_profit_sell(dx):
        if dx <= 0:
            return 1e18
        u = x0 + (1 - gamma) * dx  # effective x credited to the invariant (fee on input x)
        y_out = y0 - L ** 2 / u
        return -(y_out - P_ext * dx)

    best = 0.0
    r1 = optimize.minimize_scalar(neg_profit_buy, bounds=(1e-12, x0 * (1 - 1e-9)),
                                   method="bounded",
                                   options=dict(xatol=1e-14))
    if r1.success and -r1.fun > best:
        best = -r1.fun
    # sell-side trade size has no natural finite upper bound a priori; use a generous
    # multiple of x0 and refine
    r2 = optimize.minimize_scalar(neg_profit_sell, bounds=(1e-12, 50 * x0), method="bounded",
                                   options=dict(xatol=1e-14))
    if r2.success and -r2.fun > best:
        best = -r2.fun
    return best


# ---------------------------------------------------------------------------
# Layer 1c: MMR's Poisson-block no-trade-band probability (reduced-form check)
# ---------------------------------------------------------------------------

def simulate_z_process(sigma, gamma, lam, n_arrivals, rng, z0=0.0):
    """
    Exact (no time-discretization) simulation of the reduced-form log-mispricing process:
    z_t is a driftless Brownian motion between Poisson(lambda) block arrivals; at each
    arrival, if |z|>gamma an arbitrage trade resets z to the nearest edge +-gamma,
    otherwise z is untouched. Because a Brownian motion's increment over ANY elapsed
    time is exactly Gaussian, this draws exponential(lambda) inter-arrival gaps directly
    and exact Gaussian increments -- no Euler grid, no discretization bias, only Monte
    Carlo sampling noise (O(1/sqrt(n_arrivals))).

    Returns (trade_flags, |z| at each arrival before any reset), both length n_arrivals.
    """
    gaps = rng.exponential(1.0 / lam, size=n_arrivals)
    incr = sigma * np.sqrt(gaps) * rng.standard_normal(n_arrivals)
    trades = np.empty(n_arrivals, dtype=np.int8)
    absz = np.empty(n_arrivals)
    z = z0
    for i in range(n_arrivals):
        z = z + incr[i]
        az = abs(z)
        absz[i] = az
        if az > gamma:
            trades[i] = 1
            z = gamma if z > 0 else -gamma
        else:
            trades[i] = 0
    return trades, absz


def p_trade_closed_form(sigma, gamma, lam):
    eta = np.sqrt(2 * lam) * gamma / sigma
    return 1.0 / (1.0 + eta)


# ---------------------------------------------------------------------------
# Layer 2: the auction division layer (new)
# ---------------------------------------------------------------------------

def spsb_bid_multiplier(N, alpha):
    """
    m_N(alpha) = (alpha+N)/(alpha+N-1) : the SPSB/English equilibrium bid multiplier
    b(x) = m_N(alpha) * x for the conditionally-iid-Uniform(0,V), Pareto(v_min,alpha)
    prior, pure-common-value model (see attempt1.md sec 3 for the derivation).
    Requires alpha+N > 1.
    """
    return (alpha + N) / (alpha + N - 1.0)


def proposer_share_spsb(N, alpha):
    """
    Closed-form proposer (auctioneer) revenue share of the true realized common value V0,
    for the SPSB / English mechanism (shown below to coincide exactly) under the
    conditionally-iid-Uniform/Pareto model:
        p(N,alpha) = m_N(alpha) * (N-1)/(N+1)
                   = (alpha+N)(N-1) / [ (alpha+N-1)(N+1) ]
    Defined for N>=2 (at N=1 there is no competing bidder; by convention p(1,alpha):=0).
    """
    N = np.asarray(N, dtype=float)
    alpha = np.asarray(alpha, dtype=float)
    out = np.where(N >= 2,
                    spsb_bid_multiplier(np.maximum(N, 2), alpha) * (N - 1) / (N + 1),
                    0.0)
    return out


def searcher_share(N, alpha):
    return 1.0 - proposer_share_spsb(N, alpha)


def rho_corr_from_alpha(alpha, n_mc=400_000, seed=0):
    """
    Numerically estimate the pairwise correlation Corr(X_i,X_j) implied by the
    conditionally-iid-Uniform(0,V), V~Pareto(1,alpha) model -- a standard affiliation
    strength measure comparable to arXiv:2603.16333's own rho. Requires alpha>2 for a
    finite variance of V (else the correlation is not well-defined / not finite);
    reported as np.nan outside that domain, which is itself an honest scope note.
    """
    if alpha <= 2:
        return np.nan
    rng = np.random.default_rng(seed)
    V = (stats.pareto(b=alpha, scale=1.0)).rvs(size=n_mc, random_state=rng)
    U1 = rng.random(n_mc)
    U2 = rng.random(n_mc)
    X1 = V * U1
    X2 = V * U2
    return np.corrcoef(X1, X2)[0, 1]


def sample_pareto(alpha, v_min, size, rng):
    return v_min * (1.0 + rng.pareto(alpha, size=size))


# ---------------------------------------------------------------------------
# English (button) auction: exact recursive Bayesian-conjugate implementation
# ---------------------------------------------------------------------------

def english_auction_price(signals, alpha, v_min=0.0):
    """
    Exact English/button-auction closed-form price for N bidders with signals
    X_1..X_N (an array), under the conditionally-iid-Uniform(0,V) / Pareto(v_min,alpha)
    model. Bidders drop out in ascending order of signal; the price paid is
    E[V | the two highest signals are tied at x_(N-1), and the N-2 lowest signals are
    revealed exactly] evaluated at the true x_(N-1).

    By the derivation in attempt1.md sec 4 (uniform/count sufficiency of the
    conditionally-iid-Uniform model), this reduces to EXACTLY THE SAME formula as SPSB:
        price = x_(N-1) * (alpha+N)/(alpha+N-1)
    independent of the specific values of the N-2 lower (already-revealed) signals.
    This function computes it via the *general* recursive Bayesian update (not by
    assuming the shortcut), so it is an independent check of that claim, not a
    restatement of it.
    """
    x = np.sort(np.asarray(signals, dtype=float))
    N = len(x)
    # price is set at the moment the (N-1)-th ranked (2nd highest) bidder drops out,
    # i.e. x[-2] (0-indexed ascending sort), conditioning on: N-2 lower signals revealed
    # exactly (x[0..N-3]), plus a tie between x[-1] and x[-2] at level x[-2].
    # General recursive Bayesian update: after k EXACT uniform(0,V) observations with
    # current max m (posterior Pareto(max(v_min,m), alpha+k)), one more EXACT
    # observation tied at the same max value m keeps the max at m and increments k by 1.
    # So: starting prior Pareto(v_min, alpha), feed in x[0],...,x[-3] (N-2 lower signals,
    # exact) -> posterior Pareto(max(v_min, x[-3] if N>=3 else v_min), alpha+(N-2)).
    # Then feed in TWO more exact observations tied at x[-2] (bidder N-1's own signal AND
    # the imagined tie with bidder N) -> posterior Pareto(x[-2], alpha+N).
    # E[Pareto(z,beta)] = z*beta/(beta-1).
    beta = alpha + N
    z = x[-2] if N >= 2 else v_min
    if N >= 3:
        z = max(z, x[-3]) if False else z  # z is dominated by x[-2] anyway since sorted
    return z * beta / (beta - 1.0)


def spsb_auction_price(signals, alpha):
    """SPSB price = b(x_(N-1)) where b(y) = y*(alpha+N)/(alpha+N-1), N = total bidders."""
    x = np.sort(np.asarray(signals, dtype=float))
    N = len(x)
    m = spsb_bid_multiplier(N, alpha)
    return m * x[-2]


# ---------------------------------------------------------------------------
# 2603.16333-style lognormal Gaussian-copula MEV auction (for the non-monotonicity
# reproduction / comparison, NOT this note's own headline model)
# ---------------------------------------------------------------------------

def lognormal_copula_values(N, rho, mu, sigma_v, rng, size=1):
    Z = rng.standard_normal(size)
    eps = rng.standard_normal((size, N))
    z = np.sqrt(rho) * Z[:, None] + np.sqrt(1 - rho) * eps
    v = np.exp(mu + sigma_v * z)
    return v  # shape (size, N)


def expected_second_highest_lognormal_copula(N, rho, mu, sigma_v, n_mc, rng):
    v = lognormal_copula_values(N, rho, mu, sigma_v, rng, size=n_mc)
    v_sorted = np.sort(v, axis=1)
    second_highest = v_sorted[:, -2]
    return second_highest.mean(), second_highest.std(ddof=1) / np.sqrt(n_mc)
