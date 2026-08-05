"""
Attempt 5, section 6.2 -- structural check on the loop operator T of attempt 4 Def 5.1.

Claim: for FROZEN coefficients T is multiplication by -beta*Gamma (self-adjoint on H^2);
for ADAPTED coefficients it is neither self-adjoint nor a multiplication operator, which
is why indefiniteness of <(I-T)d,d> says nothing about ker(I-T).

Also reports sigma_min(I-T) alongside the coercivity constant
  c = lambda_min( sym part of (I-T) ),
so the two can be compared directly on the same data.

Path-dependent binomial tree (exact martingale representation).
Run: python loop_operator_structure.py
"""
import numpy as np
import math
from riccati_rho_g1prime import (tree_zeros, parent_mean, parent_vol, forward_e,
                                 loop_operator, const_field, det_field,
                                 random_adapted, solve_dloop_riccati)


def gram(alphabar, beta, thetabar, T, n):
    """Matrix of (I - T) in the orthonormal-up-to-weights node basis, plus the H^2 weights.
    H^2 inner product <f,g> = sum_k sum_j 2^{-k} f_kj g_kj dt."""
    dt = T / n
    idx = [(k, j) for k in range(n) for j in range(1 << k)]
    dim = len(idx)
    # orthonormal basis: phi_{kj} = 2^{k/2} / sqrt(dt) * indicator(k,j)
    Wt = np.concatenate([np.full(1 << k, 2.0 ** (-k) * dt) for k in range(n)])
    Sc = np.sqrt(Wt)                                   # basis scaling to orthonormal
    M = np.zeros((dim, dim))
    for c, (k0, j0) in enumerate(idx):
        d = [np.zeros(1 << k) for k in range(n)]
        d[k0][j0] = 1.0 / Sc[c]
        Td, _ = loop_operator(d, alphabar, beta, thetabar, T)
        col = np.concatenate([d[k] - Td[k] for k in range(n)]) * Sc
        M[:, c] = col
    return M


def report(tag, alphabar, beta, thetabar, T, n):
    M = gram(alphabar, beta, thetabar, T, n)
    asym = np.max(np.abs(M - M.T))
    sym = 0.5 * (M + M.T)
    cmin = np.linalg.eigvalsh(sym).min()
    smin = np.linalg.svd(M, compute_uv=False).min()
    # off-diagonality: how far is M from a diagonal (multiplication) operator?
    offd = np.max(np.abs(M - np.diag(np.diag(M))))
    U, rho, err = solve_dloop_riccati(alphabar, beta, thetabar, T)
    rmin = min(r.min() for r in rho) if err is None else float('nan')
    print("  %-28s : ||M-M^T||_max = %.3e   max off-diag = %.3e   coercivity c = %8.4f"
          "   sigma_min(I-T) = %7.4f   min rho = %.6f"
          % (tag, asym, offd, cmin, smin, rmin))


if __name__ == "__main__":
    print("=" * 108)
    print("L1  is (I - T) self-adjoint / a multiplication operator?   n = 9, path-dependent tree")
    print("=" * 108)
    rng = np.random.default_rng(4242)
    n = 9
    for T in (2.0, 3.0):
        A = det_field([0.8] * (n + 1), n); B = det_field([0.9] * (n + 1), n)
        C = det_field([0.3] * (n + 1), n)
        report("FROZEN (0.8,0.9,0.3) T=%.0f" % T, A, B, C, T, n)
        A2 = det_field([0.8] * (n + 1), n); B2 = det_field([0.9] * (n + 1), n)
        C2 = det_field([0.0] * (n + 1), n)
        report("FROZEN (0.8,0.9,0.0) T=%.0f" % T, A2, B2, C2, T, n)
        for r in range(3):
            Aa = random_adapted(n, 0.0, 1.0, rng)
            Bb = random_adapted(n, 0.0, 1.0, rng)
            Cc = random_adapted(n, -1.0, 1.0, rng)
            report("ADAPTED random #%d  T=%.0f" % (r, T), Aa, Bb, Cc, T, n)
    print()
    print("  Reading: for frozen data M is symmetric AND diagonal to machine precision")
    print("  (multiplication by h), so c = min h = sigma_min.  For adapted data M is")
    print("  visibly non-symmetric and strongly off-diagonal, c and sigma_min separate,")
    print("  and min rho stays >= 1 regardless (Theorem 2.2).")
