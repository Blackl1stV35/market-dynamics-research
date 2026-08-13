# Problem 13 (P/Q roughness invariance): shared simulation + estimation library.
#
# Model (survey area9 sec.3 / problem6 attempt1.md, "(RH)"):
#   V_t = v0 + int_0^t K(t-s)(b - kappa V_s) ds + nu int_0^t K(t-s) sqrt(V_s) dW_s
#   K(t) = t^{H-1/2} / Gamma(H+1/2),   H in (0, 1/2)
#
# Girsanov Q: dW_t = dWhat_t + theta_t dt  (What a Q-Brownian motion), kernel K
# untouched, only the drift is shifted:
#   V_t = v0 + int_0^t K(t-s)(b - kappa V_s + nu sqrt(V_s) theta_s) ds
#            + nu int_0^t K(t-s) sqrt(V_s) dWhat_s
#
# Both SDEs are simulated with the SAME Euler/left-point discretization of the
# Volterra convolution (full-truncation for the sqrt), using the process's own
# native driving noise in each case -- i.e. simulating under Q means running
# the drift-shifted equation with FRESH iid N(0,dt) increments (which are, by
# construction, the Q-Brownian increments). This is the standard way to sample
# from Law(V | Q) without any importance reweighting.
#
# Also provided: a driftless "Riemann-Liouville process" X_t = int_0^t K(t-s) dW_s
# (same kernel, no sqrt/mean-reversion) used ONLY to validate the Hurst
# estimator against a KNOWN ground-truth exponent before trusting it on (RH).
# RL-fBm has the same local Holder regularity as Hurst-H fBm (Molchan-Golosov /
# Mandelbrot-Van Ness representations differ only by a smooth kernel remainder;
# both give H-1/2 kernel singularity and the same H-Holder local scaling).
#
# Estimator: dyadic realized-q-variation ("structure function") scaling, the
# exact pathwise analogue of Gatheral-Jaisson-Rosenbaum's m(q,Delta) ~ Delta^{qH}
# regression, applied along dyadic block sizes of a SINGLE path (q=2 default).

import math
import numpy as np


def kernel_weights(H, dt, n_steps):
    """Kvec[m-1] = K(m*dt) for m = 1..n_steps.  K(t) = t^{H-1/2}/Gamma(H+1/2)."""
    m = np.arange(1, n_steps + 1, dtype=np.float64)
    return (m * dt) ** (H - 0.5) / math.gamma(H + 0.5)


def simulate_volterra_sqrt(H, kappa, b, nu, v0, T, n_steps, n_paths, rng,
                            theta_fn=None):
    """
    Simulate n_paths iid trajectories of (RH), Euler/left-point scheme,
    full truncation (V clipped at 0 before every use).

    theta_fn(t, V) -> array broadcastable to (n_paths,): the Girsanov drift
    shift theta_t (possibly state-dependent). theta_fn=None => plain P-dynamics.
    In all cases the increments used are FRESH iid N(0,dt) -- i.e. this always
    samples from the law of the process under its OWN measure (P if
    theta_fn is None, Q if theta_fn is the Girsanov shift), never by
    reweighting a P-path.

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
        w = Kvec[k - 1::-1]  # [K(k*dt), K((k-1)*dt), ..., K(dt)] matches i=0..k-1
        V[k] = v0 + dt * (w @ drift_hist[:k]) + (w @ diff_hist[:k])

    return times, V


def simulate_rl_process(H, T, n_steps, n_paths, rng):
    """
    X_t = int_0^t K(t-s) dW_s, same kernel as (RH), no drift/sqrt.  Used only
    to validate the Hurst estimator against a known ground truth H.
    Vectorized via a dense lower-triangular Toeplitz matrix multiply (exact,
    not FFT-approximate).
    """
    from scipy.linalg import toeplitz

    dt = T / n_steps
    times = dt * np.arange(n_steps + 1)
    Kvec = kernel_weights(H, dt, n_steps)  # Kvec[m-1] = K(m dt)
    first_row = np.zeros(n_steps)
    first_row[0] = Kvec[0]
    M = toeplitz(Kvec, first_row)  # M[r,i] = Kvec[r-i] for r>=i, else 0
    dW = rng.normal(0.0, math.sqrt(dt), size=(n_steps, n_paths))
    X = np.zeros((n_steps + 1, n_paths))
    X[1:, :] = M @ dW
    return times, X


def radon_nikodym_terminal(theta_fn, times, V_P):
    """
    Z_T = exp( int_0^T theta_s dW_s - 1/2 int_0^T theta_s^2 ds ), evaluated
    along P-paths (V_P, driven by the SAME dW that produced V_P -- so this
    function must be called with the dW actually used; see
    simulate_volterra_sqrt_with_z below which returns both).
    Kept separate for clarity; not used directly (see *_with_z variant).
    """
    raise NotImplementedError("use simulate_volterra_sqrt_with_z")


def simulate_volterra_sqrt_with_z(H, kappa, b, nu, v0, T, n_steps, n_paths, rng,
                                   theta_fn):
    """
    Simulate under P (native P-noise) while ALSO accumulating the terminal
    Radon-Nikodym derivative Z_T = dQ/dP for the given theta_fn, along the
    SAME P-path/SAME driving increments. Used purely as an empirical
    admissibility diagnostic: E_P[Z_T] should be 1 if theta_fn is genuinely
    Novikov/martingale-admissible; a numerically detectable E_P[Z_T] < 1
    signals loss of the martingale property (mass leakage), i.e. Q as naively
    defined is not a bona fide probability measure.
    """
    dt = T / n_steps
    times = dt * np.arange(n_steps + 1)
    Kvec = kernel_weights(H, dt, n_steps)

    V = np.zeros((n_steps + 1, n_paths))
    V[0] = v0
    drift_hist = np.zeros((n_steps, n_paths))
    diff_hist = np.zeros((n_steps, n_paths))
    dW = rng.normal(0.0, math.sqrt(dt), size=(n_steps, n_paths))

    log_Z = np.zeros(n_paths)

    for k in range(1, n_steps + 1):
        j = k - 1
        Vj = np.maximum(V[j], 0.0)
        sqrtVj = np.sqrt(Vj)
        theta_j = theta_fn(times[j], Vj)
        theta_j = np.broadcast_to(np.asarray(theta_j, dtype=np.float64), (n_paths,))
        log_Z += theta_j * dW[j] - 0.5 * theta_j ** 2 * dt

        drift_hist[j] = b - kappa * Vj
        diff_hist[j] = nu * sqrtVj * dW[j]
        w = Kvec[k - 1::-1]
        V[k] = v0 + dt * (w @ drift_hist[:k]) + (w @ diff_hist[:k])

    Z_T = np.exp(log_Z)
    return times, V, Z_T


def structure_function_hurst(path, dt, q=2.0, j_lo=2, j_hi=None, return_fit=False):
    """
    Dyadic realized-q-variation Hurst estimator along a SINGLE path.

    For block size m_j = 2^j (j = 0..J, J = floor(log2(len(path)-1))):
        S_j = mean_k |path[(k+1) m_j] - path[k m_j]|^q   over non-overlapping blocks
    Regress log(S_j) on log(m_j * dt) for j in [j_lo, j_hi]; slope = q*H.

    j_lo/j_hi trim the smallest scales (discretization-noise-dominated) and
    largest scales (mean-reversion-saturated, if any) from the fit, exactly
    as GJR's own empirical practice trims micro-noise-dominated lags.
    """
    n = len(path) - 1
    J = int(math.floor(math.log2(n)))
    if j_hi is None:
        j_hi = J
    j_hi = min(j_hi, J)

    js2, log_lag, log_S = [], [], []
    for j in range(0, j_hi + 1):
        m = 2 ** j
        n_blocks = n // m
        if n_blocks < 4:
            break
        idx = np.arange(0, (n_blocks + 1) * m, m)
        vals = path[idx]
        incr = np.abs(np.diff(vals)) ** q
        S = incr.mean()
        if S <= 0:
            continue
        js2.append(j)
        log_lag.append(math.log(m * dt))
        log_S.append(math.log(S))
    log_lag = np.array(log_lag)
    log_S = np.array(log_S)

    mask = (np.array(js2) >= j_lo)
    if mask.sum() < 3:
        mask = np.ones_like(mask, dtype=bool)  # fall back: use everything available

    x = log_lag[mask]
    y = log_S[mask]
    A = np.vstack([x, np.ones_like(x)]).T
    slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
    Hhat = slope / q

    if not return_fit:
        return Hhat
    resid = y - (A @ np.array([slope, intercept]))
    ss_res = np.sum(resid ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return Hhat, {"log_lag": log_lag.tolist(), "log_S": log_S.tolist(),
                  "js": js2, "mask": mask.tolist(), "slope": float(slope),
                  "intercept": float(intercept), "r2": float(r2)}


def estimate_hurst_ensemble(V, dt, q=2.0, j_lo=2, j_hi=None):
    """Apply structure_function_hurst path-by-path across V's columns."""
    n_paths = V.shape[1]
    out = np.empty(n_paths)
    for p in range(n_paths):
        out[p] = structure_function_hurst(V[:, p], dt, q=q, j_lo=j_lo, j_hi=j_hi)
    return out
