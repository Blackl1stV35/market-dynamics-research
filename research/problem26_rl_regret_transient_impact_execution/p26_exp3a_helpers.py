"""Helper functions for the Obizhaeva-Wang family (imported by exp3a/exp3b and the adversarial scripts)."""
import numpy as np


def B_matrix(m, lam, a):
    """Delta D = B(a) x, x arbitrary (D_{t+1}-D_t, t=0..m-1)."""
    Bm = np.zeros((m, m))
    for t in range(m):
        Bm[t, t] = lam * a
        for s in range(t):
            Bm[t, s] = -lam * (1 - a) * a ** (t - s)
    return Bm


def dB_matrix(m, lam, a):
    Dm = np.zeros((m, m))
    for t in range(m):
        Dm[t, t] = lam
        for s in range(t):
            l = t - s
            Dm[t, s] = lam * a ** (l - 1) * (a - l * (1 - a))
    return Dm


def xstar_ow(m, a, X0=1.0):
    w = 2 + (m - 2) * (1 - a)
    x = np.full(m, X0 * (1 - a) / w); x[0] = x[-1] = X0 / w
    return x


def dxstar_ow(m, a, X0=1.0):
    w = 2 + (m - 2) * (1 - a)
    d = np.full(m, -2.0); d[0] = d[-1] = m - 2
    return X0 * d / w ** 2


def check_B_derivative(m=7, lam=1.3, a=0.6):
    h = 1e-6
    num = (B_matrix(m, lam, a + h) - B_matrix(m, lam, a - h)) / (2 * h)
    return float(np.abs(num - dB_matrix(m, lam, a)).max())


def check_B_vs_recursion(m=7, lam=1.3, a=0.6, seed=3):
    """B(a) x reproduces D_{t+1}-D_t computed by the state recursion D_{t+1}=a(D_t+lam x_t)."""
    x = np.random.default_rng(seed).standard_normal(m)
    D = 0.0; dd = []
    for t in range(m):
        Dn = a * (D + lam * x[t]); dd.append(Dn - D); D = Dn
    return float(np.abs(np.array(dd) - B_matrix(m, lam, a) @ x).max())


def LB_solve(K, c_R, beta, Bc, Jp):
    """smallest S with S >= F(S), F(S)=(c_R/beta) ln[(Jp+Bc S+beta(K+1))/(Jp+Bc S+beta)]."""
    F = lambda S: (c_R / beta) * np.log((Jp + Bc * S + beta * (K + 1)) / (Jp + Bc * S + beta))
    lo, hi = 0.0, F(0.0) + 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid >= F(mid):
            hi = mid
        else:
            lo = mid
    return hi


def lb_tangent(m, lam, sig_tau, a_c, ell, nu, X0=1.0, ngrid=801):
    """Constants of the tangent-functional lower bound on window W=[a_c-ell/2,a_c+ell/2].
    v = Gamma(a_c) t_c, t_c = d x*/da (a_c).  R >= <x-x*(a),v>^2 /(2 v'Gamma(a)^{-1} v)  (Cauchy-Schwarz),
    van Trees for the functional theta(a)=<x*(a),v>: E(T-theta)^2 >= (E theta')^2/(E info + J)."""
    a_lo, a_hi = a_c - ell / 2, a_c + ell / 2
    grid = np.linspace(a_lo, a_hi, ngrid)
    idx = np.arange(m)
    Gam = lambda a: lam * a ** np.abs(np.subtract.outer(idx, idx))
    tc = dxstar_ow(m, a_c, X0)
    v = Gam(a_c) @ tc
    n_max = max(float(v @ np.linalg.solve(Gam(a), v)) for a in grid)
    th_min = min(float(dxstar_ow(m, a, X0) @ v) for a in grid)
    c_Rp = th_min ** 2 / (2 * n_max)
    Ibar = max(float(np.sum((dB_matrix(m, lam, a) @ xstar_ow(m, a, X0)) ** 2)) for a in grid) / sig_tau ** 2
    lam_B = max(float(np.linalg.norm(dB_matrix(m, lam, a), 2) ** 2) for a in grid)
    mu_min = lam * (1 - a_hi) / (1 + a_hi)
    beta = (1 + nu) * Ibar
    Bc = (1 + 1 / nu) * lam_B * (2 / mu_min) / sig_tau ** 2
    Jp = 4 * np.pi ** 2 / ell ** 2
    I1c = float(np.sum((dB_matrix(m, lam, a_c) @ xstar_ow(m, a_c, X0)) ** 2)) / sig_tau ** 2
    c_sharp = 0.5 * tc @ Gam(a_c) @ tc / I1c
    return dict(m=m, lam=lam, sig_tau=sig_tau, a_c=a_c, ell=ell, nu=nu, n_max=n_max, theta_prime_min=th_min,
                c_Rprime=c_Rp, I_bar=Ibar, lambda_B=lam_B, mu_min=mu_min, beta=beta, B_coef=Bc, J_prior=Jp,
                slope_LB=c_Rp / beta, c_sharp_at_center=float(c_sharp), ratio_slopeLB_over_csharp=float(c_Rp / beta / c_sharp))
