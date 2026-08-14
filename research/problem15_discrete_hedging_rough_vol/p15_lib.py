# Problem 15 (discrete hedging error under rough volatility): shared simulation library.
#
# Model (survey area10 sec.1 / problem6-13's own "(RH)"):
#   V_t = v0 + int_0^t K(t-s)(b - kappa V_s) ds + nu int_0^t K(t-s) sqrt(V_s) dW_s
#   K(t) = t^{H-1/2} / Gamma(H+1/2),   H in (0, 1/2)
#   dS_t/S_t = sqrt(V_t) dB_t,   dB_t = rho dW_t + sqrt(1-rho^2) dW_t^perp
# B and W share the SAME driving Brownian motion W that drives V (this is the model's only
# source of Delta/Vega correlation); W^perp is an independent Brownian motion.
#
# `kernel_weights` and `simulate_volterra_sqrt` below are VENDORED VERBATIM (no logic changed)
# from attempts/problem13-pq-roughness-invariance:research/problem13_pq_roughness/p13_lib.py
# (fetched via `git show` and copied by hand into this file on 2026-08-14; not committed as a
# runtime git-show dependency because the house style wants a self-contained, offline-runnable
# script, per the task's own allowance to "locally vendor" p13_lib). Both are unmodified from
# the original except for the docstring noting provenance; `simulate_volterra_sqrt`'s `v0`
# argument already accepts either a scalar or a length-n_paths array (plain numpy broadcasting
# on `V[0] = v0` and `V[k] = v0 + ...`), which is silently relied on below to give every
# nested-Monte-Carlo path its own starting variance -- checked to still work by
# `p15_moment_check.py`'s Part A before being trusted anywhere else.
#
# NEW in this file (problem 15's own work): a joint (V, log S) simulator that reuses the SAME
# driving noise dW for both legs (`simulate_joint`), a nested-Monte-Carlo European-call
# Delta/Vega/Gamma_VV pricer built on it (`price_call_nested`), and a Black-Scholes formula used
# only for the H=1/2, nu->0 degenerate-limit sanity check.
#
# Modeling choice, stated explicitly (see attempt1.md sec 2): every nested-MC price at a
# rebalancing point (t_i, S_i, V_i) is computed by RESTARTING the Volterra kernel at 0 with
# initial condition V_i -- i.e. treating V_i as if it were a sufficient Markovian statistic for
# pricing, exactly the same reduction the survey's own heuristic uses for the "Vega hedge
# against the state variable V_t". This is an explicit, disclosed approximation to the true
# Fukasawa-Horvath-Tankov complete-market hedge (which spans the whole forward-variance curve,
# not just its short end V_t) -- see attempt1.md sec 2.4 for the honest discussion of what this
# does and does not capture.
#
# REPAIR ROUND (attempt2, see notes/problem15_discrete_hedging_rough_vol/
# attempt2_driftless_hedge_repair.md sec 2): three independent adversarial verifiers found that
# `hedge_pnl = Delta*dS + Vega*(FULL dV)`, used throughout attempt1's scripts, is not a valid
# hedge P&L -- V_t is a state variable, not a traded asset, so a genuine Vega leg can only trade
# the DRIFTLESS (F_{t_i}-conditionally-mean-zero) part of the increment, matching
# Fukasawa-Horvath-Tankov's own variance-swap-type completing instrument. `compensated_dV_
# increments` below computes that driftless part EXACTLY for this repo's own Euler/left-point
# discretization (no PDE needed, no new machinery -- see the function's own docstring for the
# one-line derivation from Proposition 1's existing m=0/m>=1 split). `simulate_joint` gained an
# optional `return_dW` flag so callers can recover the exact noise draw needed to compute it.

import math
import numpy as np


def kernel_weights(H, dt, n_steps):
    """Kvec[m-1] = K(m*dt) for m = 1..n_steps.  K(t) = t^{H-1/2}/Gamma(H+1/2).
    Vendored verbatim from p13_lib.py."""
    m = np.arange(1, n_steps + 1, dtype=np.float64)
    return (m * dt) ** (H - 0.5) / math.gamma(H + 0.5)


def simulate_volterra_sqrt(H, kappa, b, nu, v0, T, n_steps, n_paths, rng,
                            theta_fn=None):
    """
    Simulate n_paths iid trajectories of (RH), Euler/left-point scheme,
    full truncation (V clipped at 0 before every use). Vendored verbatim from p13_lib.py
    (v0 may be a scalar or a length-n_paths array; see module docstring).

    Returns: times (n_steps+1,), V (n_steps+1, n_paths).
    """
    dt = T / n_steps
    times = dt * np.arange(n_steps + 1)
    Kvec = kernel_weights(H, dt, n_steps)

    V = np.zeros((n_steps + 1, n_paths))
    V[0] = v0
    drift_hist = np.zeros((n_steps, n_paths))
    diff_hist = np.zeros((n_steps, n_paths))
    dW = rng.normal(0.0, math.sqrt(dt), size=(n_steps, n_paths))

    for k in range(1, n_steps + 1):
        j = k - 1
        Vj = np.maximum(V[j], 0.0)
        sqrtVj = np.sqrt(Vj)
        theta_j = theta_fn(times[j], Vj) if theta_fn is not None else 0.0
        drift_hist[j] = b - kappa * Vj + nu * sqrtVj * theta_j
        diff_hist[j] = nu * sqrtVj * dW[j]
        w = Kvec[k - 1::-1]
        V[k] = v0 + dt * (w @ drift_hist[:k]) + (w @ diff_hist[:k])

    return times, V


def simulate_joint(H, kappa, b, nu, rho, v0, T, n_steps, n_paths, rng,
                    dW=None, dWperp=None, return_dW=False):
    """
    NEW (problem 15). Jointly simulate V_t (Volterra sqrt, same discretization as
    simulate_volterra_sqrt above -- the V-update lines are copied from it unchanged) and the
    cumulative log-return factor
        L_t := log(S_t/S_0) = int_0^t sqrt(V_u) dB_u - (1/2) int_0^t V_u du,
    using the SAME dW that drives V to build dB_t = rho dW_t + sqrt(1-rho^2) dW_t^perp (W^perp
    independent). v0 may be scalar or a length-n_paths array (see module docstring).

    dW, dWperp: optional pre-drawn noise arrays of shape (n_steps, n_paths). Passing the SAME
    arrays into two calls that differ only in v0 gives a common-random-numbers finite
    difference (needed for Vega/Gamma_VV -- see price_call_nested, and see the note in
    p15_pricer_sanity.py part 3 on why this was NOT optional: independently-drawn noise per
    bump level made the naive Gamma_VV finite difference catastrophically noisy, flipping sign
    between n_inner_steps=20 and 40 even at H=0.5). If omitted, fresh noise is drawn (used for
    the OUTER path and for Price/Delta, where no such cancellation is needed).

    return_dW: if True, also return the dW array actually used (needed by callers that want to
    compute the driftless/compensated Vega-hedge increment via compensated_dV_increments below
    -- see attempt2 note sec 2). Default False keeps the original 3-tuple return so existing
    internal callers (price_call_nested's nested-MC batches, which never hedge) are unaffected.

    Returns: times (n_steps+1,), V (n_steps+1, n_paths), L (n_steps+1, n_paths) [, dW], with
    L[0] = 0 and S_t = S_0 * exp(L_t).
    """
    dt = T / n_steps
    sqdt = math.sqrt(dt)
    times = dt * np.arange(n_steps + 1)
    Kvec = kernel_weights(H, dt, n_steps)

    V = np.zeros((n_steps + 1, n_paths))
    V[0] = v0
    L = np.zeros((n_steps + 1, n_paths))
    drift_hist = np.zeros((n_steps, n_paths))
    diff_hist = np.zeros((n_steps, n_paths))
    if dW is None:
        dW = rng.normal(0.0, sqdt, size=(n_steps, n_paths))
    if dWperp is None:
        dWperp = rng.normal(0.0, sqdt, size=(n_steps, n_paths))
    dB = rho * dW + math.sqrt(max(0.0, 1.0 - rho * rho)) * dWperp

    for k in range(1, n_steps + 1):
        j = k - 1
        Vj = np.maximum(V[j], 0.0)
        sqrtVj = np.sqrt(Vj)
        drift_hist[j] = b - kappa * Vj
        diff_hist[j] = nu * sqrtVj * dW[j]
        w = Kvec[k - 1::-1]
        V[k] = v0 + dt * (w @ drift_hist[:k]) + (w @ diff_hist[:k])
        # log-return increment uses V at the LEFT end of the interval (same Euler convention
        # as the V-update itself, i.e. consistent left-point discretization throughout)
        L[k] = L[j] + sqrtVj * dB[j] - 0.5 * Vj * dt

    if return_dW:
        return times, V, L, dW
    return times, V, L


def compensated_dV_increments(H, nu, dt, V, dW):
    """
    REPAIR ROUND (attempt2 sec 2): the driftless ('new-noise-only') part of the discrete
    Volterra-sqrt increment Delta V_k = V[k+1]-V[k], for every step k=0..n_steps-1 at once.

    Derivation (no PDE needed -- pure algebra on the SAME left-point Euler scheme
    `simulate_volterra_sqrt`/`simulate_joint` already implement, reusing Proposition 1's own
    m=0/m>=1 split): writing Delta V_k = D_k + A_k + M_k, where D_k is the deterministic
    drift-history increment, A_k := sum_{m>=1} c_m * diff_hist[k-m] is the F_{t_k}-measurable
    "memory" sum of ALREADY-REALIZED noise (Prop 1's own notation), and M_k := c_0 * diff_hist[k]
    is the single brand-new-noise (m=0) term -- E_k[Delta V_k] = D_k + A_k exactly (both
    F_{t_k}-measurable), so the UNIQUE part of Delta V_k with E_k[.]=0 (a true martingale
    difference, i.e. what a driftless variance-swap-type instrument's P&L over [t_k,t_k+dt]
    would track) is M_k alone. Since w = Kvec[k::-1] always puts weight Kvec[0] = K(dt) on the
    CURRENT step's diff_hist entry (the last slot of the reversed slice), M_k = K(dt) * nu *
    sqrt(V[k]) * dW[k] exactly -- no bookkeeping of drift_hist/diff_hist needed at all, just
    V (left endpoint) and the SAME dW draw used to build the path.

    At H=1/2 the kernel is constant (Corollary 1.1: c_m=0 for m>=1), so A_k=0 identically and
    D_k=kappa(theta-V_k)*dt exactly, giving M_k = nu*sqrt(V_k)*dW_k = the classical CIR/Heston
    compensated increment dV_k - kappa(theta-V_k)dt -- i.e. this formula reduces EXACTLY to the
    textbook driftless Vega hedge at H=1/2 (see attempt2 sec 2.2/4.1).

    V: (n_steps+1, n_paths) as returned by simulate_joint/simulate_volterra_sqrt.
    dW: (n_steps, n_paths), the SAME array used to produce V (pass return_dW=True to
    simulate_joint to recover it, or supply your own pre-drawn dW to both).

    Returns: M, shape (n_steps, n_paths); M[k] is the compensated increment for step k
    (interval [t_k, t_k+dt]).
    """
    K_dt = dt ** (H - 0.5) / math.gamma(H + 0.5)
    return K_dt * nu * np.sqrt(np.maximum(V[:-1], 0.0)) * dW


def bs_call_price(S, K, T, vol, r=0.0):
    """Standard Black-Scholes call price, vectorized over S (array) at fixed K,T,vol,r.
    Used only for the H=1/2, vol-of-vol->0 degenerate-limit sanity check."""
    from scipy.stats import norm
    S = np.asarray(S, dtype=np.float64)
    if T <= 0 or vol <= 0:
        return np.maximum(S - K, 0.0)
    sqrtT = math.sqrt(T)
    d1 = (np.log(S / K) + (r + 0.5 * vol * vol) * T) / (vol * sqrtT)
    d2 = d1 - vol * sqrtT
    return S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)


def price_call_nested(H, kappa, b, nu, rho, S_arr, V_arr, T_remain, K,
                       n_inner_steps, inner_reps, rng, h_v_rel=0.06,
                       h_v_floor=2e-4, compute_gamma_vv=False):
    """
    Nested-Monte-Carlo European call price + Delta + Vega (+ optionally Gamma_VV) at an array
    of "sites" (S_arr[i], V_arr[i]), each with the SAME remaining maturity T_remain (a scalar --
    callers with per-site maturities call this once per distinct T_remain value).

    Delta is obtained WITHOUT extra simulation, via the exact multiplicative scaling
    S_T = S_i * exp(L_T) (L_T independent of S_i, since d(log S) = sqrt(V)dB - (1/2)V dt has no
    S-dependence at all): one inner-MC batch at V_arr gives R_j := exp(L_T,j) per inner path,
    and Price(S_i +/- h_s) = mean_j payoff((S_i +/- h_s) * R_j) reuses the SAME R_j (a common-
    random-numbers central difference, no extra simulation).

    Vega needs two extra inner-MC batches at V_arr -/+ h_v (central difference, common random
    numbers via the SAME rng draw order -- see the paired-seed construction below). Gamma_VV
    (optional, used only by the sanity-check script) reuses the same three batches via the
    standard 3-point second difference.

    Returns a dict of arrays, each shape (n_sites,): 'price', 'delta', 'vega', and
    'gamma_vv' if requested.
    """
    S_arr = np.asarray(S_arr, dtype=np.float64)
    V_arr = np.asarray(V_arr, dtype=np.float64)
    n_sites = S_arr.shape[0]
    h_v = np.maximum(h_v_rel * V_arr, h_v_floor)

    # COMMON RANDOM NUMBERS across the three V-bump levels: draw dW/dWperp ONCE and reuse for
    # V-h, V, V+h, so each central difference is driven purely by the deterministic V0 shift,
    # not by independent Monte Carlo noise. This is not an optional refinement -- without it,
    # Gamma_VV (a second difference) is unusable (see p15_pricer_sanity.py part 3, sec 4 of
    # attempt1.md): sign-flipping and off by >1000% between n_inner_steps=20 and 40 at every H
    # tried, including H=0.5. With shared noise the whole simulation is deterministic given the
    # noise draw except for the O(h_v) shift in the initial condition, exactly as a textbook
    # pathwise/CRN Greek estimator requires.
    sqdt = math.sqrt(T_remain / n_inner_steps)
    dW_shared = rng.normal(0.0, sqdt, size=(n_inner_steps, n_sites * inner_reps))
    dWperp_shared = rng.normal(0.0, sqdt, size=(n_inner_steps, n_sites * inner_reps))

    def batch_R(v0_site):
        # tile each site's starting variance across inner_reps inner paths
        v0_vec = np.repeat(v0_site, inner_reps)
        _, _, L = simulate_joint(H, kappa, b, nu, rho, v0_vec, T_remain,
                                  n_inner_steps, n_sites * inner_reps, rng,
                                  dW=dW_shared, dWperp=dWperp_shared)
        R = np.exp(L[-1]).reshape(n_sites, inner_reps)
        return R

    R_mid = batch_R(V_arr)
    R_lo = batch_R(np.maximum(V_arr - h_v, 0.0))
    R_hi = batch_R(V_arr + h_v)

    S_col = S_arr[:, None]
    payoff_mid = np.maximum(S_col * R_mid - K, 0.0)
    payoff_lo = np.maximum(S_col * R_lo - K, 0.0)
    payoff_hi = np.maximum(S_col * R_hi - K, 0.0)

    price = payoff_mid.mean(axis=1)
    price_lo_V = payoff_lo.mean(axis=1)
    price_hi_V = payoff_hi.mean(axis=1)

    h_s = np.maximum(0.01 * S_arr, 1e-3)
    payoff_mid_Sup = np.maximum((S_arr + h_s)[:, None] * R_mid - K, 0.0)
    payoff_mid_Sdn = np.maximum((S_arr - h_s)[:, None] * R_mid - K, 0.0)
    delta = (payoff_mid_Sup.mean(axis=1) - payoff_mid_Sdn.mean(axis=1)) / (2 * h_s)

    vega = (price_hi_V - price_lo_V) / (2 * h_v)

    out = {"price": price, "delta": delta, "vega": vega}
    if compute_gamma_vv:
        out["gamma_vv"] = (price_hi_V - 2 * price + price_lo_V) / (h_v ** 2)
    return out
