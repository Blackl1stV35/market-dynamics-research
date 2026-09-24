"""
Shared DGP + estimator utilities for problem 24 (time-varying weak-factor-strength
estimation theory).

DGP (Section 3 of the attempt note): a vector approximate factor model with r=2 factors,
rescaled-time-varying factor strength on factor 2, and a FIXED loading-direction matrix Q
(assumption TV1' in the note -- only the strength/scale of factor 2 drifts over time, not
which assets load on it):

    x_t = Q @ diag(sqrt(D(t/T))) @ f_t + eps_t,   t = 1..T,  x_t in R^d

D(u) = diag(d^alpha1, C2(u) * d^alpha2(u)), alpha1 = 1 fixed (strong factor), alpha2(u) in
(0,1) a smoothly time-varying weak-factor strength path (Hoelder-beta in rescaled time
u=t/T). f_t ~ iid N(0, I_2) (satisfies Chen & Lam's Assumption V2 in the iid special
case). eps_t ~ iid N(0, sigma_e^2 I_d) (satisfies their Assumption V3 via the standard
Marchenko-Pastur bound on iid sample covariance: ||E^T E / T|| = O_p(1 + d/T)).

Q is a d x 2 matrix with orthonormal columns, drawn once (QR of a random Gaussian d x 2
matrix) and held fixed across all t -- this is what makes "factor strength" attributable
entirely to the diagonal D(t/T), cleanly separating it from any loading-direction drift
(an explicit, flagged restriction; see note Section 3, assumption TV1').

Estimator (local analogue of Chen & Lam arXiv:2405.07294 eq. 2.3, Theorem 1):
  1. Estimate Q once from the WHOLE sample via the top-r left-singular-vectors of the
     T x d data matrix X (equivalently, top-r eigenvectors of the full-sample covariance)
     -- valid because Q itself does not vary with t in this DGP.
  2. Project: y_t := Qhat^T x_t in R^r (cheap, r-dimensional series).
  3. For a target rescaled time u0 and bandwidth h, form the boxcar-kernel local second
     moment Shat(u0,h) := (1/T_eff) * sum_{t: |t/T-u0|<=h} y_t y_t^T, T_eff = #{such t}.
  4. alphahat_j(u0;h) := log(Shat(u0,h)_jj) / log(d).

No number in the note is hand-transcribed; every experiment script writes its own JSON
results file under results/.
"""
import numpy as np


def make_Q(d, r, seed):
    rng = np.random.default_rng(seed)
    G = rng.standard_normal((d, r))
    Q, _ = np.linalg.qr(G)
    return Q[:, :r]


def alpha2_linear_ramp(u, a_lo=0.65, a_hi=0.80):
    """Hoelder-1 (Lipschitz) ramp: alpha2(u) = a_lo + (a_hi-a_lo)*u, u in [0,1]."""
    return a_lo + (a_hi - a_lo) * u


def alpha2_step(u, a_lo=0.55, a_hi=0.85, u_break=0.5):
    """Discontinuous step -- deliberately VIOLATES the Hoelder-continuity hypothesis,
    used only in the adversarial/boundary-check experiment (Experiment 3)."""
    u = np.asarray(u, dtype=float)
    return np.where(u < u_break, a_lo, a_hi)


def simulate_panel(d, T, alpha2_fn, alpha1=1.0, C1=1.0, C2=1.0, sigma_e=1.0, seed=0,
                    q_seed=None):
    """Simulate the T x d data matrix X and return (X, Q_true, alpha2_path).

    alpha2_fn: callable, rescaled time u in [0,1] (array) -> alpha2(u) array.
    """
    if q_seed is None:
        q_seed = seed + 900001
    rng = np.random.default_rng(seed)
    Q = make_Q(d, 2, q_seed)
    u_grid = (np.arange(1, T + 1) - 0.5) / T  # midpoint rescaled time for each t
    alpha2_path = alpha2_fn(u_grid)
    d1_path = C1 * (d ** alpha1) * np.ones(T)
    d2_path = C2 * (d ** alpha2_path)
    F = rng.standard_normal((T, 2))  # f_t ~ iid N(0, I_2)
    # common component: x_t = Q @ diag(sqrt(D_t)) @ f_t
    scaled_F = F.copy()
    scaled_F[:, 0] *= np.sqrt(d1_path)
    scaled_F[:, 1] *= np.sqrt(d2_path)
    common = scaled_F @ Q.T  # T x d
    eps = rng.standard_normal((T, d)) * sigma_e
    X = common + eps
    return X, Q, alpha2_path, d1_path, d2_path


def estimate_Q_global(X, r=2):
    """Top-r left singular vectors' corresponding right-singular directions, i.e. top-r
    eigenvectors of the full-sample d x d covariance, obtained without ever forming that
    d x d matrix explicitly (memory-conscious: uses truncated SVD of the T x d matrix)."""
    from scipy.sparse.linalg import svds
    # svds wants k < min(shape)-1 typically; fine for our sizes.
    U, S, Vt = svds(X, k=r)
    order = np.argsort(-S)
    Vt = Vt[order, :]
    Qhat = Vt.T  # d x r, orthonormal columns
    return Qhat


def project(X, Qhat):
    return X @ Qhat  # T x r


def local_S_diag(Y, u_grid, u0, h):
    """Boxcar-kernel local second moment's diagonal, using the projected series Y (T x r)
    and per-row rescaled times u_grid (T,). Returns (diag_S, T_eff)."""
    mask = np.abs(u_grid - u0) <= h
    T_eff = int(mask.sum())
    if T_eff < 5:
        return None, T_eff
    Yw = Y[mask, :]
    S = (Yw.T @ Yw) / T_eff
    return np.diag(S).copy(), T_eff


def alpha_hat_local(Y, u_grid, u0, h, d):
    diag_S, T_eff = local_S_diag(Y, u_grid, u0, h)
    if diag_S is None:
        return None, T_eff
    diag_S = np.clip(diag_S, 1e-12, None)
    return np.log(diag_S) / np.log(d), T_eff


def alpha_hat_global(Y, d):
    """Whole-sample (h=1, i.e. no localization) estimator -- the direct Chen & Lam
    replication used as the Experiment-1 sanity baseline."""
    T = Y.shape[0]
    S = (Y.T @ Y) / T
    diag_S = np.clip(np.diag(S), 1e-12, None)
    return np.log(diag_S) / np.log(d)
