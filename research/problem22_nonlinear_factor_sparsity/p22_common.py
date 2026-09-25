"""
Shared simulation utilities for problem 22 (nonlinear/autoencoder analogue of the PCA
sparse-weak-factor near-sparsity preservation theorem).

DGP: the Wei & Zhang (arXiv:2305.05934) sparse weak factor model, specialized to r=2
factors. [Docstring corrected 2026-09-25, referee round: this used to say "exactly". It is
NOT exactly inside their assumptions: with Sigma_F = I and Uniform[1,2] loadings on both
factors, Sigma*_Lambda -> (7/3) I, so the eigenvalues of Sigma*_Lambda Sigma_F are tied in
the limit (their Assumption 3(viii) requires them distinct); at finite N they are separated
only by the random support overlap, which decays like N^{-1/4}. Their Assumptions 5, 7, 8
(N^{1-alpha_r}/sqrt(T)->0, N^{3/2-alpha_r}/T->0, sqrt(T) N^{alpha_1-2 alpha_r}->0) are also
not small on the N,T grids used. See the note, referee-round section and results/
p22_exp4_algebra.json. No code below was changed.]

    X_it = lambda0_i1 * F0_t1 + lambda0_i2 * F0_t2 + e_it,   i=1..N, t=1..T

Factor 1 is "strong" (support size ~ N^alpha1), factor 2 is "weak" (support size ~
N^alpha2), alpha1 > alpha2 (gap zeta = alpha1 - alpha2 > 0). Nonzero loadings are drawn
Uniform[1,2] in magnitude (matching the paper's own Remark-1 example), zero off support.
Factors F0_t ~ iid N(0, I_2) (pre-whitened truth, a normalization choice flagged in the
note). Idiosyncratic noise e_it ~ iid N(0, sigma_e^2).

All randomness is seeded explicitly. No numbers are hand-transcribed anywhere downstream
of this file -- every script that imports it writes its outputs to JSON.
"""
import numpy as np


def make_supports(N, alpha1, alpha2, rng):
    """Random supports of size ~N^alpha1, ~N^alpha2 (independent uniform subsets of
    {0,...,N-1}, allowed to overlap -- Wei-Zhang's Assumption 2 does not require
    disjoint supports, and overlap is the more generic/realistic case)."""
    n1 = max(2, int(round(N ** alpha1)))
    n2 = max(2, int(round(N ** alpha2)))
    n1 = min(n1, N)
    n2 = min(n2, N)
    supp1 = rng.choice(N, size=n1, replace=False)
    supp2 = rng.choice(N, size=n2, replace=False)
    return np.sort(supp1), np.sort(supp2), n1, n2


def simulate_dgp(N, T, alpha1, alpha2, sigma_e, seed):
    """Returns dict with X (N,T), F0 (T,2), Lambda0 (N,2), supp1, supp2 (index arrays)."""
    rng = np.random.default_rng(seed)
    supp1, supp2, n1, n2 = make_supports(N, alpha1, alpha2, rng)

    Lambda0 = np.zeros((N, 2))
    Lambda0[supp1, 0] = rng.uniform(1.0, 2.0, size=n1)
    Lambda0[supp2, 1] = rng.uniform(1.0, 2.0, size=n2)

    F0 = rng.standard_normal((T, 2))  # iid N(0,I_2): pre-whitened truth
    e = sigma_e * rng.standard_normal((N, T))

    X = Lambda0 @ F0.T + e  # (N,T)

    return dict(X=X, F0=F0, Lambda0=Lambda0, supp1=supp1, supp2=supp2,
                n1=n1, n2=n2, N=N, T=T, alpha1=alpha1, alpha2=alpha2,
                sigma_e=sigma_e, seed=seed)


def pca_estimate(X, r=2):
    """Standard PC estimator per Bai-Ng / Wei-Zhang convention:
    Ftilde = sqrt(T) * (top-r eigenvectors of X'X/(N*T)), in decreasing eigenvalue order;
    Lambda_tilde = X @ Ftilde / T.
    Returns Ftilde (T,r), Lambda_tilde (N,r), eigenvalues (r,) of X'X/(N*T)."""
    N, T = X.shape
    XtX = X.T @ X / (N * T)  # (T,T), Bai-Ng convention
    eigvals, eigvecs = np.linalg.eigh(XtX)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order][:r]
    eigvecs = eigvecs[:, order][:, :r]
    Ftilde = np.sqrt(T) * eigvecs  # (T,r), so Ftilde'Ftilde/T = I_r exactly
    Lambda_tilde = X @ Ftilde / T  # (N,r)
    return Ftilde, Lambda_tilde, eigvals


def rotation_Q(Ftilde, F0):
    """Q = T^{-1} Ftilde' F0, exactly as defined in Wei-Zhang Section 3.2."""
    T = Ftilde.shape[0]
    return (Ftilde.T @ F0) / T


def align_and_orient(Ftilde, F0):
    """Ex-post, evaluation-only alignment: find which column of Ftilde best matches
    which column of F0 (by absolute correlation) and fix signs. Returns a permutation
    perm (len r) and signs (len r) such that Ftilde[:, perm] * signs[None,:] is the
    'factor-1-then-factor-2' oriented version of Ftilde. This mirrors the standard
    practice of aligning an unordered/unsigned learned representation to a known ground
    truth for evaluation purposes; it is NEVER used during training/estimation."""
    r = Ftilde.shape[1]
    C = np.corrcoef(np.concatenate([Ftilde, F0], axis=1), rowvar=False)[:r, r:]  # (r,r)
    # greedy assignment maximizing |corr|
    C_abs = np.abs(C).copy()
    perm = [-1] * r
    used_true = set()
    order = np.dstack(np.unravel_index(np.argsort(-C_abs, axis=None), C_abs.shape))[0]
    for est_idx, true_idx in order:
        est_idx, true_idx = int(est_idx), int(true_idx)
        if perm[est_idx] == -1 and true_idx not in used_true:
            perm[est_idx] = true_idx
            used_true.add(true_idx)
        if len(used_true) == r:
            break
    perm = np.array(perm)
    signs = np.sign([C[i, perm[i]] for i in range(r)])
    signs[signs == 0] = 1.0
    return perm, signs, C


def contamination_stat(loadings, supp_weak_idx_set, supp_strong_only_idx, true_lambda1_strong):
    """Median |loading on the weak-factor readout| for stocks that are ON the strong
    support but OFF the weak support (i.e. true weak loading is exactly zero). This is
    the direct empirical readout of Wei-Zhang's own diagnostic quantity
    (their Remark discussing lambda*_{i2} = Q_21 lambda0_{i1} + Q_22 lambda0_{i2}):
    on this specific set of stocks lambda0_{i2}=0, so any systematic nonzero reading is
    contamination from factor 1, not signal."""
    vals = np.abs(loadings[supp_strong_only_idx])
    return dict(
        median=float(np.median(vals)) if len(vals) else float("nan"),
        mean=float(np.mean(vals)) if len(vals) else float("nan"),
        p90=float(np.percentile(vals, 90)) if len(vals) else float("nan"),
        n=int(len(vals)),
    )
