# Problem 15, REPAIR ROUND (attempt2): closed-form (characteristic-function) Heston call
# pricer, used ONLY at H=0.5 -- where (RH) collapses exactly to the ordinary Heston SDE
# (K(t)=1, ordinary CIR variance process) -- as a completely independent, essentially
# zero-Monte-Carlo-noise cross-check of Corollary 1.1's repaired statement (attempt2 sec 2/4.1):
# does the CORRECTED (driftless) Delta+Vega hedge cleanly recover Boyle-Emanuel's O(1/n) at
# H=0.5, with the log-log slope landing on -1 (not just "the right sign, CI excludes -1" the way
# attempt1's own nested-MC-noise-limited numerics did in sec 5.3.1)?
#
# Provenance: this is a light rewrite of one of THREE independent adversarial verifiers' own
# scripts for this exact purpose (their scratchpad path is recorded in
# notes/problem15_discrete_hedging_rough_vol/attempt2_driftless_hedge_repair.md sec 1), built on
# the same classical Heston (1993) two-probability characteristic-function representation and the
# same Gauss-Legendre-quadrature vectorization trick for speed; re-typed and re-commented here to
# live in this repo's own committed, runnable script per house convention (every reported number
# must come from committed code -- see attempt2 sec 5 / item 4's own discipline). Cross-validated
# below (`if __name__` block) against scipy.integrate.quad and against the nu->0 Black-Scholes
# degenerate limit, matching attempt1.md's own sec 5.2 sanity-check style.

import math
import numpy as np
from scipy.stats import norm

# 64 Gauss-Legendre nodes matches the 200-node quadrature to >=10 significant figures at every
# (S,V,T) site tested below (verified in the __main__ cross-check block) while being ~3x
# cheaper -- needed since the hedging-error checks that use this module call it O(1000) times
# over batches of thousands of paths (attempt2 sec 5).
_NODES, _WEIGHTS = np.polynomial.legendre.leggauss(64)
_U_MAX = 250.0
_U_MIN = 1e-6
_PHI = 0.5 * (_U_MAX - _U_MIN) * (_NODES + 1) + _U_MIN
_W = 0.5 * (_U_MAX - _U_MIN) * _WEIGHTS


def _cf_batch(phi, S0, V0, T, kappa, theta, nu, rho, j):
    """phi: shape (N,). S0,V0: shape (M,) broadcastable. Returns shape (N,M) complex
    characteristic-function values for probability j in {1,2} (Heston 1993)."""
    i = 1j
    a = kappa * theta
    if j == 1:
        u, b = 0.5, kappa - rho * nu
    else:
        u, b = -0.5, kappa
    phi_ = phi[:, None]
    x = np.log(S0)[None, :]
    V0_ = V0[None, :]
    d = np.sqrt((rho * nu * i * phi_ - b) ** 2 - nu ** 2 * (2 * u * i * phi_ - phi_ ** 2))
    g = (b - rho * nu * i * phi_ + d) / (b - rho * nu * i * phi_ - d)
    expdT = np.exp(d * T)
    C = (a / nu ** 2) * ((b - rho * nu * i * phi_ + d) * T - 2 * np.log((1 - g * expdT) / (1 - g)))
    D = (b - rho * nu * i * phi_ + d) / nu ** 2 * (1 - expdT) / (1 - g * expdT)
    return np.exp(C + D * V0_ + i * phi_ * x)


def _P_j_batch(S0, V0, T, K, kappa, theta, nu, rho, j):
    f = _cf_batch(_PHI, S0, V0, T, kappa, theta, nu, rho, j)
    integrand = (np.exp(-1j * _PHI * math.log(K))[:, None] * f / (1j * _PHI[:, None])).real
    val = (_W[:, None] * integrand).sum(axis=0)
    return 0.5 + val / math.pi


def heston_price_batch(S0, V0, T, K, kappa, theta, nu, rho):
    S0 = np.atleast_1d(np.asarray(S0, dtype=np.float64))
    V0 = np.atleast_1d(np.maximum(np.asarray(V0, dtype=np.float64), 1e-10))
    if T <= 1e-12:
        return np.maximum(S0 - K, 0.0)
    P1 = _P_j_batch(S0, V0, T, K, kappa, theta, nu, rho, 1)
    P2 = _P_j_batch(S0, V0, T, K, kappa, theta, nu, rho, 2)
    return S0 * P1 - K * P2


def heston_price_delta_vega_batch(S0, V0, T, K, kappa, theta, nu, rho,
                                   h_s_rel=0.01, h_v_rel=0.02, h_v_floor=1e-4):
    """Price via the closed-form characteristic-function integral; Delta/Vega via tiny centered
    finite differences on that SAME deterministic (quadrature, not simulated) price -- so these
    finite differences carry essentially zero noise (~1e-8 relative, quadrature-precision-limited
    only), unlike the nested-MC Greeks used elsewhere in this note."""
    S0 = np.atleast_1d(np.asarray(S0, dtype=np.float64))
    V0 = np.atleast_1d(np.maximum(np.asarray(V0, dtype=np.float64), 1e-10))
    if T <= 1e-12:
        price = np.maximum(S0 - K, 0.0)
        return price, (S0 > K).astype(float), np.zeros_like(S0)
    price = heston_price_batch(S0, V0, T, K, kappa, theta, nu, rho)
    h_s = np.maximum(h_s_rel * S0, 1e-3)
    p_sup = heston_price_batch(S0 + h_s, V0, T, K, kappa, theta, nu, rho)
    p_sdn = heston_price_batch(S0 - h_s, V0, T, K, kappa, theta, nu, rho)
    delta = (p_sup - p_sdn) / (2 * h_s)
    h_v = np.maximum(h_v_rel * V0, h_v_floor)
    p_vup = heston_price_batch(S0, V0 + h_v, T, K, kappa, theta, nu, rho)
    p_vdn = heston_price_batch(S0, np.maximum(V0 - h_v, 1e-8), T, K, kappa, theta, nu, rho)
    vega = (p_vup - p_vdn) / (2 * h_v)
    return price, delta, vega


def bs_call(S, K, T, vol):
    if T <= 0 or vol <= 0:
        return max(S - K, 0.0)
    d1 = (math.log(S / K) + 0.5 * vol * vol * T) / (vol * math.sqrt(T))
    d2 = d1 - vol * math.sqrt(T)
    return S * norm.cdf(d1) - K * norm.cdf(d2)


if __name__ == "__main__":
    from scipy.integrate import quad

    kappa, theta, S0, K = 2.0, 0.04, 100.0, 100.0

    # Cross-validate 64-node vs 200-node Gauss-Legendre (justifying the speed-up used
    # throughout the rest of this repair round's scripts).
    print("=== cross-validate 64-node vs 200-node Gauss-Legendre ===")
    _nodes200, _weights200 = np.polynomial.legendre.leggauss(200)
    _phi200 = 0.5 * (_U_MAX - _U_MIN) * (_nodes200 + 1) + _U_MIN
    _w200 = 0.5 * (_U_MAX - _U_MIN) * _weights200

    def _price_200node(S0_, V0_, T_, K_, kappa_, theta_, nu_, rho_):
        S0_ = np.atleast_1d(np.asarray(S0_, dtype=np.float64))
        V0_ = np.atleast_1d(np.asarray(V0_, dtype=np.float64))

        def P_j(j):
            f = _cf_batch(_phi200, S0_, V0_, T_, kappa_, theta_, nu_, rho_, j)
            integrand = (np.exp(-1j * _phi200 * math.log(K_))[:, None] * f
                         / (1j * _phi200[:, None])).real
            return 0.5 + (_w200[:, None] * integrand).sum(axis=0) / math.pi
        return S0_ * P_j(1) - K_ * P_j(2)

    rng0 = np.random.default_rng(1)
    S_c = rng0.uniform(85, 115, 6)
    V_c = rng0.uniform(0.01, 0.10, 6)
    p64 = heston_price_batch(S_c, V_c, 0.4, K, kappa, theta, 0.25, -0.3)
    p200 = _price_200node(S_c, V_c, 0.4, K, kappa, theta, 0.25, -0.3)
    for i in range(6):
        print(f"S={S_c[i]:.2f} V={V_c[i]:.4f}: 64-node={p64[i]:.10f} 200-node={p200[i]:.10f} "
              f"reldiff={abs(p64[i] - p200[i]) / abs(p200[i]):.2e}")

    # Cross-validate the Gauss-Legendre batch pricer against scipy.integrate.quad (the classical,
    # adaptive-quadrature reference) at a handful of random sites.
    print("\n=== cross-validate vs scipy.integrate.quad ===")

    def _P_j_quad(S0_, V0_, T_, K_, kappa_, theta_, nu_, rho_, j_):
        def integrand(phi):
            f = _cf_batch(np.array([phi]), np.array([S0_]), np.array([V0_]), T_, kappa_,
                          theta_, nu_, rho_, j_)[0, 0]
            val = np.exp(-1j * phi * math.log(K_)) * f / (1j * phi)
            return val.real
        val, _ = quad(integrand, 1e-8, 250.0, limit=400)
        return 0.5 + val / math.pi

    rng = np.random.default_rng(0)
    nu, rho = 0.25, -0.3
    S_test = rng.uniform(85, 115, 5)
    V_test = rng.uniform(0.01, 0.10, 5)
    T_test = 0.35
    p_batch = heston_price_batch(S_test, V_test, T_test, K, kappa, theta, nu, rho)
    for i in range(5):
        P1 = _P_j_quad(S_test[i], V_test[i], T_test, K, kappa, theta, nu, rho, 1)
        P2 = _P_j_quad(S_test[i], V_test[i], T_test, K, kappa, theta, nu, rho, 2)
        p_quad = S_test[i] * P1 - K * P2
        print(f"S={S_test[i]:.2f} V={V_test[i]:.4f}: batch={p_batch[i]:.6f} quad={p_quad:.6f} "
              f"diff={abs(p_batch[i] - p_quad):.2e}")

    print("\n=== degenerate limit: Heston (nu->1e-4) vs Black-Scholes ===")
    for T in [0.1, 0.3, 0.5]:
        for v0 in [0.03, 0.04, 0.06]:
            price, delta, vega = heston_price_delta_vega_batch(
                np.array([S0]), np.array([v0]), T, K, kappa, theta, 1e-4, -0.3)
            integral = theta * T + (v0 - theta) * (1 - math.exp(-kappa * T)) / kappa
            vol_eff = math.sqrt(max(integral, 0.0) / T)
            bsp = bs_call(S0, K, T, vol_eff)
            d1 = (math.log(S0 / K) + 0.5 * vol_eff ** 2 * T) / (vol_eff * math.sqrt(T))
            bsd = norm.cdf(d1)
            print(f"T={T} v0={v0}: heston={price[0]:.5f} bs={bsp:.5f} "
                  f"relerr={abs(price[0] - bsp) / bsp * 100:.3f}%  "
                  f"heston_delta={delta[0]:.5f} bs_delta={bsd:.5f} abs_err={abs(delta[0] - bsd):.5f}")
