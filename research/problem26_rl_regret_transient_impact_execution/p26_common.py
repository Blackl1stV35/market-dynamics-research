"""Problem 26 -- shared model code.

Discrete-time, risk-neutral, episodic liquidation with a stationary transient-impact kernel.
Notation (matches the note):
  m slices, slice length tau, T = m*tau; trade vector x in R^m, sum x = X0.
  D_t = sum_{s<t} G(t-s) x_s ;  quote q_t = P_t - D_t ;  P_t = P_0 + M_t, M_t = sig_tau*sum_{u<t} eps_u.
  Gamma = g0*I + L + L',  L[t,s] = G(t-s) 1{t>s};  J(x) = 0.5 x' Gamma x;  x* = argmin_{1'x=X0} J.
  Jrev = time reversal; Pi = projector on V = {d : 1'd=0, Jrev d = d}.
"""
import numpy as np

X0_DEFAULT = 1.0


def build_kernel(g0, G):
    """G = array of kernel values for lags 1..m-1. Returns (Gamma, L)."""
    G = np.asarray(G, dtype=float)
    m = len(G) + 1
    L = np.zeros((m, m))
    for l in range(1, m):
        L += G[l - 1] * np.eye(m, k=-l)          # L[t, t-l] = G(l)
    Gam = g0 * np.eye(m) + L + L.T
    return Gam, L


def ow_kernel(lam, a, m):
    """Obizhaeva-Wang exponential kernel G(l)=lam*a^l, l=1..m-1."""
    return lam * a ** np.arange(1, m)


def powerlaw_kernel(lam, gamma, m):
    return lam * np.arange(1, m, dtype=float) ** (-gamma)


def optimum(Gam, X0=X0_DEFAULT):
    one = np.ones(Gam.shape[0])
    w = np.linalg.solve(Gam, one)
    return X0 * w / (one @ w)


def reversal(m):
    return np.eye(m)[::-1].copy()


def projector_V(m):
    Jr = reversal(m)
    return 0.5 * (np.eye(m) + Jr) - np.ones((m, m)) / m


def basis_V(m):
    Pi = projector_V(m)
    ev, U = np.linalg.eigh(Pi)
    return U[:, ev > 0.5]


def noise_cov(m, sig_tau):
    idx = np.arange(m)
    return sig_tau ** 2 * np.minimum(idx[:, None], idx[None, :]).astype(float)


def excess(x, xs, Gam):
    d = x - xs
    return 0.5 * np.einsum('...i,ij,...j->...', d, Gam, d)


def draw_M(rng, R, m, sig_tau):
    eps = rng.standard_normal((R, m))
    M = np.zeros((R, m))
    M[:, 1:] = sig_tau * np.cumsum(eps[:, : m - 1], axis=1)
    return M


def observe_profile(x, L, M):
    """r_t = -(q_t - q_0) with q_t = P_t - D_t, q_0 = P_0 (D_0 = 0).  x: (R,m)."""
    D = x @ L.T
    return D - M


def reflected_gradient(x, r, g0):
    return g0 * x + r + r[:, ::-1]


def exact_sgd_regret(Gam, sig_tau, x1, K, mu0=None, k0=None, X0=X0_DEFAULT):
    """Deterministic (exact) expected per-episode regret of SGD-R via the covariance recursion.
    Returns dict with arrays R_k (k=1..K) and constants."""
    m = Gam.shape[0]
    U = basis_V(m)
    H = U.T @ Gam @ U
    hv = np.linalg.eigvalsh(H)
    mu, Lam = hv.min(), hv.max()
    mu0 = mu if mu0 is None else mu0
    if k0 is None:
        k0 = int(np.ceil(2 * Lam / mu0)) - 1
    C = noise_cov(m, sig_tau)
    Sig = 4.0 * U.T @ C @ U
    xs = optimum(Gam, X0)
    e1 = U.T @ (x1 - xs)
    E = np.outer(e1, e1)
    d = H.shape[0]
    I = np.eye(d)
    Rk = np.empty(K)
    for k in range(1, K + 1):
        Rk[k - 1] = 0.5 * np.trace(H @ E)
        eta = 1.0 / (mu0 * (k + k0))
        A = I - eta * H
        E = A @ E @ A + eta ** 2 * Sig
    ev, W = np.linalg.eigh(H)
    Sig_eig = np.diag(W.T @ Sig @ W)
    beta = ev / mu0
    s2 = float(np.trace(Sig))
    c_asym = float(np.sum(Sig_eig * beta / (2 * mu0 * (2 * beta - 1))))
    return dict(R=Rk, mu=mu, Lam=Lam, mu0=mu0, k0=k0, s2=s2, c_asym=c_asym,
                R1=float(Rk[0]), half_trHinvS=float(0.5 * np.trace(np.linalg.solve(H, Sig))))


def theorem_A_bound(K, R1, s2, mu0, Lam, k0):
    t1 = k0 + 1
    return (1 + t1) * R1 + np.e * s2 / (2 * mu0) * np.log(1 + K / k0)


def simulate_sgd_R(rng, Gam, L, g0, sig_tau, K, R, mu0=None, k0=None, record=None, X0=X0_DEFAULT,
                   x1=None, gradient_fn=None):
    """Monte-Carlo SGD-R; returns mean and std-error of the per-episode expected excess cost at
    the record indices (array of episode numbers, 1-based), averaged over R replicates."""
    m = Gam.shape[0]
    Pi = projector_V(m)
    xs = optimum(Gam, X0)
    U = basis_V(m)
    H = U.T @ Gam @ U
    hv = np.linalg.eigvalsh(H)
    mu0 = hv.min() if mu0 is None else mu0
    Lam = hv.max()
    if k0 is None:
        k0 = int(np.ceil(2 * Lam / mu0)) - 1
    x = np.tile((X0 / m) * np.ones(m) if x1 is None else x1, (R, 1))
    rec = set(int(k) for k in record) if record is not None else set()
    out = {}
    cum = np.zeros(R)
    cum_rec = {}
    for k in range(1, K + 1):
        ex = excess(x, xs, Gam)
        cum += ex
        if k in rec:
            out[k] = (ex.mean(), ex.std(ddof=1) / np.sqrt(R))
            cum_rec[k] = (cum.mean(), cum.std(ddof=1) / np.sqrt(R))
        M = draw_M(rng, R, m, sig_tau)
        r = observe_profile(x, L, M)
        if gradient_fn is None:
            g = reflected_gradient(x, r, g0)
        else:
            g = gradient_fn(x, r, M)
        eta = 1.0 / (mu0 * (k + k0))
        x = x - eta * (g @ Pi)
    return out, cum_rec, dict(mu0=mu0, Lam=Lam, k0=k0)
