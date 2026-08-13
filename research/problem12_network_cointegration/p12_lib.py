"""
Shared library for problem 12 (network-cointegration bridge).

Model (the "triangular design"): leg B is a driftless I(1) random walk,
    Y2_t = Y2_{t-1} + eps2_t ,   eps2_t iid
the cointegrating residual Z_t := Y1_t - beta0 * Y2_t follows a stationary
AR(k) ("the short-run Gamma dynamics", generalising problem 7's continuous-
time OU spread to a discrete VECM with k-1 extra lags beyond the pure
error-correction term):
    Z_t = sum_{j=1}^k phi_j Z_{t-j} + eps1_t ,   corr(eps1_t, eps2_t) = chi
and Y1_t := Z_t + beta0 * Y2_t.  This is *exactly* problem 7's model
(dX = -kappa(X-mu)dt + sigma dW, d<W,W^B>=chi dt) discretised, with
k=1, phi_1 = 1 - kappa*Delta, in the small-Delta limit -- see
p12_problem7_bridge.py for the explicit reduction.

"Gamma" (in the survey's VECM decomposition alpha*beta' + Gamma(L)) is
carried entirely by phi_2, ..., phi_k: the *extra* short-run lags beyond
the single error-correction term phi_1 that a bare AR(1) spread would
already have. kappa_eff := 1 - sum(phi_j) is the aggregate persistence
("alpha" in the classical decomposition, generalised).

Two GFEVD conventions are implemented and clearly distinguished:
  - "returns": the standard empirical Diebold-Yilmaz practice -- fit/read
    the spillover network off (dY1_t, dY2_t), i.e. off Delta-psi_h (h>=1)
    plus a beta0-loaded contemporaneous block. This is what almost every
    applied DY paper actually computes.
  - "levels": GFEVD computed directly off (Z_t, eps2_t), i.e. off psi_h
    itself. Not standard DY practice, but the object that lines up exactly
    with the Phillips (1991) Omega/Delta the cointegrating-regression
    asymptotics actually use. Reported for honesty/comparison only.

All formulas below are population (true-parameter) objects; Monte Carlo
verification against direct simulation is in the other p12_*.py scripts.
"""
import numpy as np


# ---------------------------------------------------------------------------
# AR(k) -> MA(infinity) for the scalar spread Z_t
# ---------------------------------------------------------------------------

def ar_to_psi(phi, H):
    """psi_0..psi_{H-1} for Z_t = sum_j phi_j Z_{t-j} + eps1_t. psi_0 = 1."""
    phi = np.asarray(phi, dtype=float)
    k = len(phi)
    psi = np.zeros(H)
    psi[0] = 1.0
    for h in range(1, H):
        s = 0.0
        for j in range(1, min(h, k) + 1):
            s += phi[j - 1] * psi[h - j]
        psi[h] = s
    return psi


def psi1_closed_form(phi):
    """psi(1) = sum_{h=0}^infty psi_h = 1 / (1 - sum(phi_j)), for a stable AR(k)."""
    return 1.0 / (1.0 - np.sum(phi))


def kappa_eff(phi):
    return 1.0 - np.sum(phi)


def ar_is_stable(phi):
    """Companion-matrix stability check for Z_t's AR(k) recursion."""
    phi = np.asarray(phi, dtype=float)
    k = len(phi)
    if k == 1:
        return abs(phi[0]) < 1.0
    comp = np.zeros((k, k))
    comp[0, :] = phi
    comp[1:, :-1] = np.eye(k - 1)
    eigs = np.linalg.eigvals(comp)
    return np.max(np.abs(eigs)) < 1.0 - 1e-10


# ---------------------------------------------------------------------------
# Closed-form Omega (long-run covariance) and Delta (one-sided long-run
# covariance) for the LEVELS pair (Z_t, eps2_t) -- the Phillips (1991)
# objects that govern the cointegrating-regression asymptotics.
# Derived by hand in the note; independently re-verified here by two other
# routes in p12_formula_check.py (direct ACF summation; long simulation).
# ---------------------------------------------------------------------------

def omega_delta_closed_form(phi, sigma1, sigma2, chi):
    psi1 = psi1_closed_form(phi)
    Omega11 = psi1 ** 2 * sigma1 ** 2
    Omega12 = psi1 * chi * sigma1 * sigma2
    Omega22 = sigma2 ** 2
    Omega11_given_2 = Omega11 - Omega12 ** 2 / Omega22   # = psi1^2 sigma1^2 (1-chi^2)
    Delta21 = chi * sigma1 * sigma2 * (psi1 - 1.0)
    return dict(psi1=psi1, Omega11=Omega11, Omega12=Omega12, Omega22=Omega22,
                Omega11_given_2=Omega11_given_2, Delta21=Delta21)


def acf_Z(phi, sigma1, Hmax=4000):
    """Direct autocovariance sequence gamma_Z(0..Hmax-1) via Yule-Walker +
    forward recursion, NOT using psi1_closed_form -- an independent route
    to Omega_Z = gamma_Z(0) + 2*sum_{h>=1} gamma_Z(h)."""
    phi = np.asarray(phi, dtype=float)
    k = len(phi)
    # Build the k x k Yule-Walker system for gamma_0..gamma_{k-1} using the
    # standard "extended companion" trick: solve for the first k autocovariances
    # from the k defining equations gamma_h = sum_j phi_j gamma_{h-j} (h=0..k-1
    # need the |h| symmetrized system). We solve via the companion-matrix
    # covariance (discrete Lyapunov) equation instead, which is exact and
    # avoids hand-built YW indexing bugs.
    comp = np.zeros((k, k))
    comp[0, :] = phi
    comp[1:, :-1] = np.eye(k - 1)
    Q = np.zeros((k, k))
    Q[0, 0] = sigma1 ** 2
    # Solve discrete Lyapunov: Sigma = comp @ Sigma @ comp.T + Q
    # via vectorization: vec(Sigma) = (I - comp kron comp)^{-1} vec(Q)
    kk = k * k
    A = np.eye(kk) - np.kron(comp, comp)
    vecQ = Q.reshape(-1)
    vecSigma = np.linalg.solve(A, vecQ)
    Sigma_state = vecSigma.reshape(k, k)
    gamma = np.zeros(Hmax)
    # state vector s_t = (Z_t, Z_{t-1}, ..., Z_{t-k+1}); gamma_Z(h) = [comp^h Sigma_state]_{0,0}
    M = np.eye(k)
    for h in range(Hmax):
        gamma[h] = (M @ Sigma_state)[0, 0]
        M = M @ comp
    return gamma


def omega_via_acf(phi, sigma1, Hmax=4000):
    gamma = acf_Z(phi, sigma1, Hmax=Hmax)
    return gamma[0] + 2.0 * np.sum(gamma[1:])


# ---------------------------------------------------------------------------
# The 2x2 MA representation Psi_h of (u1_t, u2_t) for the two GFEVD
# conventions, and the Pesaran-Shin (1998) generalized FEVD / Diebold-Yilmaz
# total spillover index built from it.
# ---------------------------------------------------------------------------

def triangular_Psi_matrices(phi, beta0, H, convention="returns"):
    psi = ar_to_psi(phi, H)
    Psi = [np.zeros((2, 2)) for _ in range(H)]
    if convention == "levels":
        # u1 = Z_t, u2 = eps2_t
        for h in range(H):
            Psi[h][0, 0] = psi[h]
        Psi[0][1, 1] = 1.0
    elif convention == "returns":
        # u1 = dY1_t = dZ_t + beta0*eps2_t, u2 = dY2_t = eps2_t
        dpsi = np.zeros(H)
        dpsi[0] = psi[0]
        for h in range(1, H):
            dpsi[h] = psi[h] - psi[h - 1]
        for h in range(H):
            Psi[h][0, 0] = dpsi[h]
        Psi[0][0, 1] = beta0
        Psi[0][1, 1] = 1.0
    else:
        raise ValueError(convention)
    return Psi


def gfevd(Psi_list, Sigma, H):
    """Pesaran-Shin (1998) generalized FEVD, theta^g_ij(H) (raw, unnormalized),
    for an N=2 system. Psi_list: list of Psi_0..Psi_{H-1} (2x2 each).
    Returns (theta_raw, theta_norm, total_spillover_pct)."""
    N = Sigma.shape[0]
    sigma_ii = np.diag(Sigma)
    num = np.zeros((N, N))
    den = np.zeros(N)
    for h in range(H):
        Ph = Psi_list[h]
        PhS = Ph @ Sigma
        for i in range(N):
            ei = np.zeros(N); ei[i] = 1.0
            den[i] += (ei @ Ph @ Sigma @ Ph.T @ ei)
            for j in range(N):
                ej = np.zeros(N); ej[j] = 1.0
                num[i, j] += (ei @ PhS @ ej) ** 2
    theta_raw = np.zeros((N, N))
    for i in range(N):
        theta_raw[i, :] = num[i, :] / (sigma_ii[i] * den[i])
    theta_norm = theta_raw / theta_raw.sum(axis=1, keepdims=True)
    off_diag_sum = theta_norm.sum() - np.trace(theta_norm)
    total_spillover_pct = 100.0 * off_diag_sum / N
    return theta_raw, theta_norm, total_spillover_pct


def var_psi_matrices(Gammas, H):
    """General 2x2 VAR(k)-in-differences: u_t = sum_j Gamma_j u_{t-j} + eps_t.
    Gammas: list of k (2x2) arrays. Returns Psi_0..Psi_{H-1} (2x2 each) via
    the standard VAR-to-MA recursion Psi_0=I, Psi_h = sum_{j=1}^{min(h,k)}
    Gamma_j Psi_{h-j}."""
    k = len(Gammas)
    Psi = [np.zeros((2, 2)) for _ in range(H)]
    Psi[0] = np.eye(2)
    for h in range(1, H):
        acc = np.zeros((2, 2))
        for j in range(1, min(h, k) + 1):
            acc = acc + Gammas[j - 1] @ Psi[h - j]
        Psi[h] = acc
    return Psi


def var_psi1_closed_form(Gammas):
    """Psi(1) = (I - sum_j Gamma_j)^{-1} for a stable VAR(k)-in-differences."""
    s = np.zeros((2, 2))
    for G in Gammas:
        s = s + G
    return np.linalg.inv(np.eye(2) - s)


def var_is_stable(Gammas):
    k = len(Gammas)
    comp = np.zeros((2 * k, 2 * k))
    for j, G in enumerate(Gammas):
        comp[0:2, 2 * j:2 * j + 2] = G
    if k > 1:
        comp[2:2 * k, 0:2 * (k - 1)] = np.eye(2 * (k - 1))
    eigs = np.linalg.eigvals(comp)
    return np.max(np.abs(eigs)) < 1.0 - 1e-10


def make_sigma(sigma1, sigma2, chi):
    return np.array([[sigma1 ** 2, chi * sigma1 * sigma2],
                      [chi * sigma1 * sigma2, sigma2 ** 2]])


# ---------------------------------------------------------------------------
# Finite-T simulation of the triangular system + Engle-Granger OLS
# ---------------------------------------------------------------------------

def _simulate_eg_ols_batch(phi, phi_rev, k, beta0, L, T, n_reps, rng, burn_in):
    N = burn_in + T
    eps = rng.standard_normal((n_reps, N, 2)) @ L.T
    Z = np.zeros((n_reps, N))
    for t in range(k, N):
        Z[:, t] = Z[:, t - k:t] @ phi_rev + eps[:, t, 0]
    dY2 = eps[:, :, 1]
    Y2 = np.cumsum(dY2, axis=1)
    Y1 = Z + beta0 * Y2
    y1 = Y1[:, burn_in:burn_in + T]
    y2 = Y2[:, burn_in:burn_in + T]
    y2c = y2 - y2.mean(axis=1, keepdims=True)
    y1c = y1 - y1.mean(axis=1, keepdims=True)
    beta_hat = np.sum(y2c * y1c, axis=1) / np.sum(y2c * y2c, axis=1)
    return beta_hat - beta0


def simulate_eg_ols(phi, beta0, sigma1, sigma2, chi, T, n_reps, rng,
                     burn_in=2000, max_cells_per_batch=40_000_000):
    """Simulate n_reps independent paths of length T (after burn-in) of the
    triangular system, run EG-OLS (Y1 ~ 1 + Y2) on each, return array of
    (beta_hat - beta0), length n_reps. Vectorized across replications within
    each batch (the only Python-level loop is over time, length burn_in+T);
    phi_rev is the reversed coefficient vector so the recursion is a single
    dot per step. Batched over reps (max_cells_per_batch caps the (n_reps,N,2)
    eps array's element count) to bound peak memory regardless of n_reps*T."""
    phi = np.asarray(phi, dtype=float)
    k = len(phi)
    phi_rev = phi[::-1].copy()
    Sigma = make_sigma(sigma1, sigma2, chi)
    L = np.linalg.cholesky(Sigma)
    N = burn_in + T
    batch = max(1, min(n_reps, max_cells_per_batch // (N * 2)))
    out = np.empty(n_reps)
    done = 0
    while done < n_reps:
        b = min(batch, n_reps - done)
        out[done:done + b] = _simulate_eg_ols_batch(phi, phi_rev, k, beta0, L, T, b, rng, burn_in)
        done += b
    return out
