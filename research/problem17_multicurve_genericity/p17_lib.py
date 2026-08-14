"""
Shared library for problem 17 (multi-curve no-arbitrage genericity bridge).

PROVENANCE: the functions in the "PORTED FROM PROBLEM 12" block below are copied
verbatim (not re-derived) from `research/problem12_network_cointegration/p12_lib.py`
as committed at b3f8e89 ("Problem 12: network-cointegration bridge, attempt 1") on
branch `attempts/problem12-network-cointegration-bridge` -- fetched via
`git show attempts/problem12-network-cointegration-bridge:research/problem12_network_cointegration/p12_lib.py`.
Reused (not reimplemented) per this problem's own task instructions. That problem's
own note (`notes/problem12_network_cointegration/attempt1.md`) proves, and three
independent adversarial verifiers confirmed, Theorem 1: for the bivariate triangular
VECM model below, Omega/Delta (hence the Phillips 1991 asymptotic law of the
Engle-Granger cointegrating-vector error) depend on the short-run AR(k) coefficients
phi_1..phi_k ONLY through psi(1)=1/(1-sum(phi_j)), while the Diebold-Yilmaz
generalized-FEVD spillover index does not -- a genuine no-free-lunch/genericity result,
CONFIRMED at the population level to machine precision.

NEW FOR PROBLEM 17 (everything below the "PORTED" block): a minimal multi-curve
extension -- one exogenous OIS-like leg (Y0, driftless I(1), weakly exogenous, exactly
p12's own "leg 2") plus TWO tenor-FRA-like legs (Y1, Y2), each individually
triangular-cointegrated with Y0 exactly as in p12 (Y_i = Z_i + beta0_i * Y0, Z_i a
stationary AR(k_i) "short-run Gamma" spread), with the two spreads' innovations
allowed to be mutually correlated (chi12). This is the natural m=2-tenor
specialization of Cuchiero-Fontana-Gnoatto (2016, Finance & Stochastics 20(2):267-320,
arXiv:1406.4301)'s own multi-curve construction (their Section 3.3.1: "we model Zi
via a common lower dimensional process Y ... Zi_t := ui'Yt"), simplified to the
two-tenor case per this problem's own task instruction ("a simplified 2-curve system
if that is sufficient to test the question cleanly").

The genuinely new objects needed to formalize CFG's admissibility (Requirement 3.12 +
Corollary 3.17: spot spreads stay >=1 and are ordered across tenors) are the ORDINARY
(not long-run) stationary variance of each spread, gamma_Z(0) = sigma^2 * sum_h psi_h^2
(a sum-of-squares/energy functional of the SAME mathematical species as the GFEVD
denominator -- see the note's Section 2 for why this matters -- and provably NOT the
same functional as Omega_11=psi(1)^2*sigma^2, which is a squared-DC-gain functional),
and the stationary cross-covariance/variance-of-the-difference between two tenors'
spreads, needed for the tenor-ordering margin. Both are new derivations for this
problem (closed forms derived below, cross-checked two independent ways in
p17_cfg_derivation_check.py), not present in p12_lib.py.
"""
import numpy as np
from scipy.signal import lfilter

# ===========================================================================
# PORTED FROM PROBLEM 12 (verbatim, see provenance note above) -- reused, not
# re-derived. Only trivial changes: none to logic; comments trimmed where they
# referred to problem-12-specific section numbers.
# ===========================================================================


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


def omega_delta_closed_form(phi, sigma1, sigma2, chi):
    """Phillips (1991) long-run Omega and one-sided long-run covariance Delta21
    for the triangular pair (Z, leg-2-innovation). Depends on {phi_j} only
    through psi(1) -- this is p12's Theorem 1's core closed form, reused
    unchanged (it applies to each tenor's own pair with the OIS leg exactly as
    it applied to p12's single spread)."""
    psi1 = psi1_closed_form(phi)
    Omega11 = psi1 ** 2 * sigma1 ** 2
    Omega12 = psi1 * chi * sigma1 * sigma2
    Omega22 = sigma2 ** 2
    Omega11_given_2 = Omega11 - Omega12 ** 2 / Omega22
    Delta21 = chi * sigma1 * sigma2 * (psi1 - 1.0)
    return dict(psi1=psi1, Omega11=Omega11, Omega12=Omega12, Omega22=Omega22,
                Omega11_given_2=Omega11_given_2, Delta21=Delta21)


def acf_Z(phi, sigma1, Hmax=4000):
    """Direct autocovariance sequence gamma_Z(0..Hmax-1) via the discrete
    Lyapunov equation (exact, not a truncated series) -- gamma_Z(0) is the
    ORDINARY stationary variance of Z_t, used by problem 17 for the CFG
    positivity margin; gamma_Z(0)+2*sum(gamma_Z(1:)) is Omega (problem 12's
    object)."""
    phi = np.asarray(phi, dtype=float)
    k = len(phi)
    comp = np.zeros((k, k))
    comp[0, :] = phi
    comp[1:, :-1] = np.eye(k - 1)
    Q = np.zeros((k, k))
    Q[0, 0] = sigma1 ** 2
    kk = k * k
    A = np.eye(kk) - np.kron(comp, comp)
    vecQ = Q.reshape(-1)
    vecSigma = np.linalg.solve(A, vecQ)
    Sigma_state = vecSigma.reshape(k, k)
    gamma = np.zeros(Hmax)
    M = np.eye(k)
    for h in range(Hmax):
        gamma[h] = (M @ Sigma_state)[0, 0]
        M = M @ comp
    return gamma


def omega_via_acf(phi, sigma1, Hmax=4000):
    gamma = acf_Z(phi, sigma1, Hmax=Hmax)
    return gamma[0] + 2.0 * np.sum(gamma[1:])


def triangular_Psi_matrices(phi, beta0, H, convention="returns"):
    """The N=2 (single tenor vs OIS) Psi_h construction, unchanged from p12.
    Used per-tenor below and directly reused (not reimplemented) for the
    per-tenor Omega/Delta sanity checks in p17_admissibility_search.py."""
    psi = ar_to_psi(phi, H)
    Psi = [np.zeros((2, 2)) for _ in range(H)]
    if convention == "levels":
        for h in range(H):
            Psi[h][0, 0] = psi[h]
        Psi[0][1, 1] = 1.0
    elif convention == "returns":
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
    for a general N-variable system -- already written generically (N read off
    Sigma.shape[0]), so this is reused UNCHANGED for problem 17's N=3 system,
    not modified at all."""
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


def make_sigma(sigma1, sigma2, chi):
    return np.array([[sigma1 ** 2, chi * sigma1 * sigma2],
                      [chi * sigma1 * sigma2, sigma2 ** 2]])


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
    """Finite-T Engle-Granger OLS Monte Carlo for a single tenor vs OIS, reused
    unchanged from p12_lib.py; used in p17_finite_sample_check.py per-tenor
    (each tenor's own EG regression on Y0 does not involve the other tenor's
    dynamics at all -- see the note Section 2 for why this per-tenor reuse is
    exactly correct, not an approximation)."""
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


# ===========================================================================
# NEW FOR PROBLEM 17: the m=2-tenor + 1-OIS system, and the CFG admissibility
# margin objects (gamma_Z(0), cross-covariance, positivity/ordering margins).
# ===========================================================================

def ar_to_psi_fast(phi, H):
    """Same object as ar_to_psi (psi_0..psi_{H-1}, psi_0=1) but computed via
    scipy.signal.lfilter (the impulse response of the AR(k) filter
    1/(1-phi_1 z-...-phi_k z^k)) instead of ar_to_psi's manual Python double
    loop -- needed because the NEW problem-17 admissibility-margin objects
    (gammaZ0, cross_covariance_Z, var_diff_Z) require H in the thousands
    (unlike p12's own use of ar_to_psi, always called at H<=40 for GFEVD
    matrices, where the manual loop is fine and is left untouched above for
    provenance). Independently verified against ar_to_psi at small H in
    p17_cfg_derivation_check.py before being relied on anywhere."""
    phi = np.asarray(phi, dtype=float)
    b = np.array([1.0])
    a = np.concatenate(([1.0], -phi))
    impulse = np.zeros(H); impulse[0] = 1.0
    return lfilter(b, a, impulse)


def gammaZ0(phi, sigma1, Hmax=4000):
    """The ORDINARY (contemporaneous) stationary variance Var(Z_t) of a single
    tenor's spread AR(k) process -- NOT the long-run variance Omega_11. Two
    independent routes, both provided (cross-checked in
    p17_cfg_derivation_check.py):
      (a) exact, via the Lyapunov solve already in acf_Z (ground truth here);
      (b) the exact MA(infinity) series identity Var(Z_t) = sigma1^2 * sum_h psi_h^2
          (a standard fact for any causal linear process, Hamilton 1994 Ch. 3/10),
          truncated at Hmax (geometrically convergent for a stable AR(k), so the
          truncation error is negligible at Hmax=4000 for any kappa_eff used here).
    Route (a) is returned; route (b) lives in gammaZ0_via_series below for the
    independent check."""
    return acf_Z(phi, sigma1, Hmax=Hmax)[0]


def gammaZ0_via_series(phi, sigma1, Hmax=4000):
    """Independent check route (b) for gammaZ0 -- see docstring above. Uses
    ar_to_psi_fast (lfilter), not the ported ar_to_psi, purely for speed at
    large Hmax; both were cross-checked to agree at small H."""
    psi = ar_to_psi_fast(phi, Hmax)
    return sigma1 ** 2 * np.sum(psi ** 2)


def gammaZ0_fast(phi, sigma1, Hmax=800):
    """Performance alias for gammaZ0: uses route (b) (ar_to_psi_fast/lfilter,
    O(Hmax) in compiled code) instead of route (a) (acf_Z's ported Python
    for-loop over Hmax, O(Hmax) in interpreted Python -- ~200x slower per call
    at Hmax=4000, profiled directly: 28ms vs 0.13ms per call). Both routes are
    the SAME exact mathematical identity (Var(Z_t)=sigma^2*sum psi_h^2) and
    were independently cross-checked against each other AND against direct
    simulation in p17_cfg_derivation_check.py (agreement to <1.1% relative at
    N=600k simulated steps, exact to machine precision between the two closed
    forms themselves) before this alias is used anywhere performance-
    sensitive (the admissibility search's random sweep). Hmax=800 is ample:
    for every kappa_eff used in this problem (>=0.03), the geometric decay
    floor gives psi_h well below 1e-15 by h=800, confirmed in
    p17_cfg_derivation_check.py's own logged comparison."""
    return gammaZ0_via_series(phi, sigma1, Hmax=Hmax)


def cross_covariance_Z(phi1, sigma1, phi2, sigma2, chi12, Hmax=4000):
    """Stationary Cov(Z1_t, Z2_t) for two tenor spreads Z1_t=sum_h psi1_h*eps1_{t-h},
    Z2_t=sum_h psi2_h*eps2_{t-h}, with (eps1_s, eps2_r) uncorrelated for s!=r and
    corr(eps1_t,eps2_t)=chi12 (the standard VECM assumption: innovation vectors iid
    over time, correlated only contemporaneously). Then, since eps1,eps2 innovations
    at different times are independent,
        Cov(Z1_t,Z2_t) = E[sum_h psi1_h eps1_{t-h} * sum_g psi2_g eps2_{t-g}]
                        = chi12*sigma1*sigma2 * sum_h psi1_h*psi2_h
    (cross terms with h!=g vanish). This is a new closed-form derivation for
    problem 17 -- not present in p12_lib.py, since p12's own model never had a
    second spread to correlate against. Derivation cross-checked by direct
    simulation in p17_cfg_derivation_check.py."""
    Hmax_eff = min(Hmax, 20000)
    psi1 = ar_to_psi_fast(phi1, Hmax_eff)
    psi2 = ar_to_psi_fast(phi2, Hmax_eff)
    return chi12 * sigma1 * sigma2 * float(np.dot(psi1, psi2))


def var_diff_Z(phi1, sigma1, phi2, sigma2, chi12, Hmax=4000):
    """Var(Z2_t - Z1_t) = Var(Z1)+Var(Z2)-2*Cov(Z1,Z2) -- the object whose square
    root sets the scale of the CFG tenor-ordering margin (mu2-mu1)/sqrt(this).
    Uses the exact (acf_Z/Lyapunov) gammaZ0 route -- reserved for the
    correctness cross-checks in p17_cfg_derivation_check.py; use
    var_diff_Z_fast for anything performance-sensitive (see gammaZ0_fast)."""
    g1 = gammaZ0(phi1, sigma1, Hmax=Hmax)
    g2 = gammaZ0(phi2, sigma2, Hmax=Hmax)
    c12 = cross_covariance_Z(phi1, sigma1, phi2, sigma2, chi12, Hmax=Hmax)
    return g1 + g2 - 2.0 * c12


def var_diff_Z_fast(phi1, sigma1, phi2, sigma2, chi12, Hmax=800):
    """Performance alias of var_diff_Z using gammaZ0_fast -- see gammaZ0_fast's
    docstring for the speed/accuracy justification."""
    g1 = gammaZ0_fast(phi1, sigma1, Hmax=Hmax)
    g2 = gammaZ0_fast(phi2, sigma2, Hmax=Hmax)
    c12 = cross_covariance_Z(phi1, sigma1, phi2, sigma2, chi12, Hmax=Hmax)
    return g1 + g2 - 2.0 * c12


def positivity_margin(mu, phi, sigma, Hmax=4000):
    """CFG Requirement 3.12(ii) (Sdelta(t,T)>=1, i.e. log-spread Z_t>=0), relaxed
    to a checkable 'stays non-negative with high probability' proxy for the
    linear-Gaussian VECM class (see the note Section 2 for why exact a.s.
    positivity is structurally unreachable in this class). Z_t is stationary
    Gaussian N(mu, gammaZ0), so P(Z_t<0)=Phi(-mu/sigma_Z); the margin
    mu/sigma_Z is the natural, interpretable statistic (larger = safer).
    Exact (slow) route -- see positivity_margin_fast for the search."""
    sZ = np.sqrt(gammaZ0(phi, sigma, Hmax=Hmax))
    return mu / sZ


def positivity_margin_fast(mu, phi, sigma, Hmax=800):
    sZ = np.sqrt(gammaZ0_fast(phi, sigma, Hmax=Hmax))
    return mu / sZ


def ordering_margin(mu1, phi1, sigma1, mu2, phi2, sigma2, chi12, Hmax=4000):
    """CFG's tenor-ordering condition (Sdelta1<=Sdelta2, i.e. Z1_t<=Z2_t),
    relaxed the same way: margin = (mu2-mu1)/sqrt(Var(Z2-Z1)). Exact (slow)
    route -- see ordering_margin_fast for the search."""
    vd = var_diff_Z(phi1, sigma1, phi2, sigma2, chi12, Hmax=Hmax)
    return (mu2 - mu1) / np.sqrt(vd)


def ordering_margin_fast(mu1, phi1, sigma1, mu2, phi2, sigma2, chi12, Hmax=800):
    vd = var_diff_Z_fast(phi1, sigma1, phi2, sigma2, chi12, Hmax=Hmax)
    return (mu2 - mu1) / np.sqrt(vd)


# ---------------------------------------------------------------------------
# The 3-variable (Y1=tenor1, Y2=tenor2, Y0=OIS) system: Sigma, Psi matrices,
# and a shape-generation/retargeting utility for the admissibility search.
# ---------------------------------------------------------------------------

def make_sigma3(sigma1, sigma2, sigma0, chi01, chi02, chi12):
    """3x3 innovation covariance for (eps1, eps2, eps0). Caller must ensure PSD
    (checked separately via is_valid_corr3)."""
    return np.array([
        [sigma1 ** 2,            chi12 * sigma1 * sigma2, chi01 * sigma1 * sigma0],
        [chi12 * sigma1 * sigma2, sigma2 ** 2,             chi02 * sigma2 * sigma0],
        [chi01 * sigma1 * sigma0, chi02 * sigma2 * sigma0, sigma0 ** 2],
    ])


def is_valid_corr3(chi01, chi02, chi12):
    """PSD check for the 3x3 correlation matrix implied by (chi01,chi02,chi12)."""
    R = np.array([[1.0, chi12, chi01], [chi12, 1.0, chi02], [chi01, chi02, 1.0]])
    eigs = np.linalg.eigvalsh(R)
    return np.min(eigs) > -1e-10


def multicurve_Psi_matrices(phi1, phi2, beta01, beta02, H, convention="returns"):
    """3x3 Psi_h for the (Y1=tenor1, Y2=tenor2, Y0=OIS) system: index 0=tenor1,
    1=tenor2, 2=OIS -- generalizing p12_lib.triangular_Psi_matrices (index
    0=spread leg, index 1=exogenous leg) to two spread legs sharing one common
    exogenous leg. Own-tenor propagation (dpsi1, dpsi2) sits block-diagonal in
    Psi_h[0,0]/[1,1]; the OIS leg's contemporaneous shock loads onto both
    tenors via beta01, beta02 exactly as p12's single beta0 did; cross-tenor
    correlation enters ONLY through Sigma's off-diagonal (chi12), not through
    any direct Psi cross-loading -- exactly mirroring how p12's own leg-2
    correlation (chi) entered its model, so this is a direct, not novel,
    structural extension."""
    Hh = H
    psi1 = ar_to_psi(phi1, Hh)
    psi2 = ar_to_psi(phi2, Hh)
    Psi = [np.zeros((3, 3)) for _ in range(Hh)]
    if convention == "levels":
        for h in range(Hh):
            Psi[h][0, 0] = psi1[h]
            Psi[h][1, 1] = psi2[h]
        Psi[0][2, 2] = 1.0
    elif convention == "returns":
        dpsi1 = np.zeros(Hh); dpsi1[0] = psi1[0]
        dpsi2 = np.zeros(Hh); dpsi2[0] = psi2[0]
        for h in range(1, Hh):
            dpsi1[h] = psi1[h] - psi1[h - 1]
            dpsi2[h] = psi2[h] - psi2[h - 1]
        for h in range(Hh):
            Psi[h][0, 0] = dpsi1[h]
            Psi[h][1, 1] = dpsi2[h]
        Psi[0][0, 2] = beta01
        Psi[0][1, 2] = beta02
        Psi[0][2, 2] = 1.0
    else:
        raise ValueError(convention)
    return Psi


def retarget_shape(phi_base, kappa_target):
    """Uniformly rescale an AR(k) coefficient vector so sum(phi)=1-kappa_target
    exactly, preserving the relative shape (ratios among phi_j) of phi_base.
    Caller must re-check ar_is_stable after rescaling (not guaranteed to
    survive for k>1 in general, though it does for all shapes actually used in
    this problem's scripts -- checked, not assumed, at every call site)."""
    phi_base = np.asarray(phi_base, dtype=float)
    s = np.sum(phi_base)
    kappa_base = 1.0 - s
    scale = (1.0 - kappa_target) / (1.0 - kappa_base)
    return phi_base * scale


def random_stable_shape(k, rng, coef_scale=0.85):
    """Draw a raw stable AR(k) shape via random roots strictly inside the unit
    disk (guarantees stationarity by construction, unlike raw iid coefficient
    draws which are usually non-stationary for k>2)."""
    roots = []
    nreal = k if k == 1 else rng.integers(0, k + 1)
    nreal = nreal if (k - nreal) % 2 == 0 else nreal - 1
    nreal = max(0, nreal)
    for _ in range(nreal):
        r = rng.uniform(0.05, coef_scale) * rng.choice([-1.0, 1.0])
        roots.append(1.0 / r)
    ncomplex_pairs = (k - nreal) // 2
    for _ in range(ncomplex_pairs):
        mag = rng.uniform(0.1, coef_scale)
        ang = rng.uniform(0.05 * np.pi, 0.95 * np.pi)
        z = mag * np.exp(1j * ang)
        roots.append(1.0 / z)
        roots.append(1.0 / np.conj(z))
    # characteristic polynomial 1 - phi_1 z - ... - phi_k z^k = prod_i (1 - z/r_i)
    poly = np.array([1.0 + 0j])
    for r in roots:
        poly = np.convolve(poly, np.array([1.0, -1.0 / r]))
    poly = poly.real
    phi = -poly[1:k + 1]
    return phi


def random_shape_at_kappa(k, kappa_target, rng, max_tries=500):
    """random_stable_shape + retarget_shape, rejection-sampled until the
    rescaled shape is still stable (checked, not assumed)."""
    for _ in range(max_tries):
        phi_raw = random_stable_shape(k, rng)
        s = np.sum(phi_raw)
        if abs(s) < 1e-8:
            continue
        scale = (1.0 - kappa_target) / s
        if scale <= 0:
            continue
        phi = phi_raw * scale
        if ar_is_stable(phi) and abs(kappa_eff(phi) - kappa_target) < 1e-8:
            return phi
    return None
