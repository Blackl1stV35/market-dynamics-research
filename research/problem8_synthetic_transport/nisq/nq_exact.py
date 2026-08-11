"""Memory-frugal exact construction of the 2^13 x 2^13 proposal kernel.

nq_kernels.proposal_Q materialises a complex64 2^n x 2^n matrix (537 MB at
n = 13) and then several float32 temporaries of half that size again, peaking
near 1.9 GB.  On a 7.3 GB laptop with a browser and an editor open that is what
killed the earlier scan.

This builds the SAME matrix column-block by column-block, writing float32
probabilities straight into a preallocated (2^n, 2^n) array: peak extra memory
is one (2^n, block) complex64 buffer.  At block = 512 the peak is ~320 MB total
instead of ~1.9 GB.

Q is exactly symmetric (U = A B A with A, B complex symmetric => U = U^T), so a
column block is also a row block and the two conventions never need
disentangling.  ``check_against_reference`` proves this implementation equals
nq_kernels.proposal_Q at small n, so the frugal path inherits its validation.
"""

from __future__ import annotations

import numpy as np


def _apply_rx_rows(M: np.ndarray, c: complex, s: complex, i: int, n: int) -> None:
    """In-place M <- (I .. RX_i .. I) @ M, acting on the ROW index's qubit i."""
    D = M.shape[1]
    X = M.reshape(1 << (n - 1 - i), 2, 1 << i, D)
    x0 = X[:, 0].copy()
    x1 = X[:, 1].copy()
    X[:, 0] = c * x0 + s * x1
    X[:, 1] = s * x0 + c * x1


def proposal_Q_frugal(E: np.ndarray, n: int, gamma: float, t: float,
                      alpha: float, block: int = 512,
                      out: np.ndarray | None = None) -> np.ndarray:
    dim = 1 << n
    if out is None:
        out = np.empty((dim, dim), dtype=np.float32)
    th = gamma * t
    c = np.complex64(np.cos(th / 2))
    s = np.complex64(-1j * np.sin(th / 2))
    phase = np.exp(-1j * t * (1.0 - gamma) * alpha * E).astype(np.complex64)
    for lo in range(0, dim, block):
        hi = min(lo + block, dim)
        nb = hi - lo
        M = np.zeros((dim, nb), dtype=np.complex64)
        M[np.arange(lo, hi), np.arange(nb)] = 1.0
        for i in range(n):
            _apply_rx_rows(M, c, s, i, n)
        M *= phase[:, None]
        for i in range(n):
            _apply_rx_rows(M, c, s, i, n)
        out[:, lo:hi] = M.real ** 2 + M.imag ** 2
        del M
    return out


def check_against_reference(n: int = 7, seed: int = 3) -> dict:
    """Prove the frugal builder == nq_kernels.proposal_Q, and that Q is symmetric
    and row-stochastic, on a small random instance."""
    import nq_kernels as K

    rng = np.random.default_rng(seed)
    f = rng.normal(0, 0.3, n)
    J = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            J[i, j] = J[j, i] = rng.normal(0, 0.25)
    k = np.arange(1 << n, dtype=np.int64)
    S = 2.0 * ((k[:, None] >> np.arange(n)[None, :]) & 1).astype(np.float64) - 1.0
    E = -(S @ f) - 0.5 * np.einsum("ki,ij,kj->k", S, J, S)
    alpha = K.alpha_scale(f, J)
    g, t = 0.4, 3.0
    Qr = K.proposal_Q(E, n, g, t, alpha)
    Qf = proposal_Q_frugal(E, n, g, t, alpha, block=16)
    return {
        "n": n,
        "max_abs_diff_vs_nq_kernels": float(np.abs(Qr - Qf).max()),
        "max_asymmetry": float(np.abs(Qf - Qf.T).max()),
        "max_row_sum_dev": float(np.abs(Qf.sum(axis=1) - 1.0).max()),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(check_against_reference(), indent=1))
