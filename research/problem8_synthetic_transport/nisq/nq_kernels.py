"""Exact transition kernels and spectral gaps for every sampler being compared.

The object under test is the quantum-enhanced Markov chain of Layden, Mazzola,
Mishmash, Motta, Wocjan, Kim & Sheldon, *Nature* 619, 282 (2023) -- the one
quantum-sampling proposal the problem-8 survey (Sec. 3.4, "honest counterweight")
identified as still standing after the annealer literature was rejected.

The algorithm: from the current state s, run a shallow quantum evolution under

    H(gamma, t) = (1 - gamma) * alpha * H_prob  +  gamma * sum_i X_i

and measure in the computational basis to get a PROPOSAL s'.  Then accept or
reject s' with the ordinary classical Metropolis rule using the EXACT classical
energies.  Two consequences matter and both are load-bearing here:

  1. Correctness is classical.  Provided the proposal kernel Q is SYMMETRIC,
     Q(s'|s) = Q(s|s'), the chain has the exact Gibbs measure as its stationary
     distribution no matter how bad the quantum circuit is.  Noise cannot bias
     the answer -- it can only slow the chain down.  We therefore preserve the
     symmetry exactly: we use a SECOND-ORDER (symmetric) Trotter step
     U = e^{-i Hx t/2} e^{-i Hz t} e^{-i Hx t/2}.  Hx and Hz are real symmetric
     matrices, so each factor is a complex SYMMETRIC matrix, so U = U^T
     exactly, so |<s'|U|s>|^2 = |<s|U|s'>|^2 exactly -- for ANY t, with no
     Trotter-error caveat.
  2. Therefore the ONLY thing a quantum advantage can consist of is a larger
     spectral gap of the resulting chain.  That is the quantity this module
     computes exactly, at 13 qubits, for the quantum kernel and for every
     classical competitor.

The one way noise CAN break correctness is if it makes Q asymmetric.  Global
depolarizing noise cannot (the uniform distribution is symmetric).  ASYMMETRIC
READOUT ERROR can, and does -- see ``readout_channel`` and ``stationary_bias``.
"""

from __future__ import annotations

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import LinearOperator, eigsh, eigs


# --------------------------------------------------------------------------
# the quantum proposal kernel, exactly
# --------------------------------------------------------------------------

def alpha_scale(f: np.ndarray, J: np.ndarray) -> float:
    """Layden et al.'s energy normalisation: put H_prob on the scale of sum_i X_i."""
    n = f.size
    sq = float((f ** 2).sum() + 0.5 * (J ** 2).sum())   # J stored symmetric
    return float(np.sqrt(n / sq))


def _apply_1q_left(M: np.ndarray, R: np.ndarray, i: int, n: int) -> None:
    """In-place M <- (I..R_i..I) @ M, acting on the ROW index's qubit i."""
    D = M.shape[1]
    X = M.reshape(1 << (n - 1 - i), 2, 1 << i, D)
    x0 = X[:, 0].copy()
    x1 = X[:, 1]
    X[:, 0] = R[0, 0] * x0 + R[0, 1] * x1
    X[:, 1] = R[1, 0] * x0 + R[1, 1] * x1


def proposal_Q(E: np.ndarray, n: int, gamma: float, t: float,
               alpha: float) -> np.ndarray:
    """Exact Q(s'|s) = |<s'| U(gamma,t) |s>|^2 for all 2^n x 2^n pairs.

    Built as U = A B A with A = tensor product of RX(gamma*t) and B diagonal,
    so no 2^n x 2^n matrix product is ever formed -- cost is 2n single-qubit
    sweeps over a 2^n x 2^n array instead of two 2^n cubed matmuls.
    """
    dim = 1 << n
    th = gamma * t
    R = np.array([[np.cos(th / 2), -1j * np.sin(th / 2)],
                  [-1j * np.sin(th / 2), np.cos(th / 2)]], dtype=np.complex64)
    M = np.eye(dim, dtype=np.complex64)
    for i in range(n):
        _apply_1q_left(M, R, i, n)
    phase = np.exp(-1j * t * (1.0 - gamma) * alpha * E).astype(np.complex64)
    M *= phase[:, None]                      # rows: B @ (A)
    for i in range(n):
        _apply_1q_left(M, R, i, n)           # A @ (B A)
    Q = (M.real.astype(np.float32) ** 2 + M.imag.astype(np.float32) ** 2)
    del M
    return Q


# --------------------------------------------------------------------------
# Metropolis chain and its spectral gap
# --------------------------------------------------------------------------

def _metropolis_symmetrised(Q: np.ndarray, E: np.ndarray,
                            block: int = 512) -> np.ndarray:
    """S = D^{1/2} P D^{-1/2} for Metropolis with symmetric proposal Q.

    Closed form, numerically exact even for a very peaked target:
        S[i,j] = Q[i,j] * exp(-|E_i - E_j| / 2)          (i != j)
        S[i,i] = 1 - sum_{j!=i} Q[i,j] * exp(-(E_j - E_i)_+)
    Operates in row blocks and writes into Q in place (Q is destroyed).
    """
    dim = Q.shape[0]
    Ef = E.astype(np.float32)
    for lo in range(0, dim, block):
        hi = min(lo + block, dim)
        dE = Ef[lo:hi, None] - Ef[None, :]              # E_i - E_j
        acc = np.exp(np.minimum(dE, 0.0))               # min(1, e^{-(E_j-E_i)})
        rowq = Q[lo:hi]
        off = rowq * acc
        diag_idx = np.arange(lo, hi)
        rej = 1.0 - (off.sum(axis=1) - off[np.arange(hi - lo), diag_idx])
        rowq *= np.exp(-0.5 * np.abs(dE))
        rowq[np.arange(hi - lo), diag_idx] = rej
        Q[lo:hi] = rowq
    return Q


def spectral_gap_dense(S: np.ndarray, exact: bool = False) -> dict:
    """Absolute spectral gap 1 - max(|lam_2|, |lam_min|) of a reversible chain."""
    dim = S.shape[0]
    if exact:
        ev = np.linalg.eigvalsh(S.astype(np.float64))
        lam1, lam2, lammin = float(ev[-1]), float(ev[-2]), float(ev[0])
    else:
        op = LinearOperator((dim, dim), matvec=lambda x: S @ x.astype(np.float32),
                            dtype=np.float64)
        la = eigsh(op, k=3, which="LA", return_eigenvectors=False, tol=1e-8)
        sa = eigsh(op, k=1, which="SA", return_eigenvectors=False, tol=1e-8)
        la = np.sort(la)[::-1]
        lam1, lam2, lammin = float(la[0]), float(la[1]), float(sa[0])
    slem = max(abs(lam2), abs(lammin))
    return {"lambda_1": lam1, "lambda_2": lam2, "lambda_min": lammin,
            "slem": slem, "gap": 1.0 - slem,
            "relaxation_steps": float("inf") if slem >= 1 else 1.0 / (1.0 - slem)}


def quantum_chain_gap(E, n, gamma, t, alpha, p_depol=0.0, exact=False):
    """Gap of the Metropolis chain driven by the quantum proposal.

    ``p_depol`` mixes in the global-depolarizing limit: a depolarizing channel
    before measurement gives exactly Q_noisy = (1-p) Q + p/2^n, which is still
    symmetric, so the chain is still exactly correct -- only slower.
    """
    Q = proposal_Q(E, n, gamma, t, alpha)
    if p_depol > 0:
        Q *= np.float32(1.0 - p_depol)
        Q += np.float32(p_depol / (1 << n))
    S = _metropolis_symmetrised(Q, E)
    out = spectral_gap_dense(S, exact=exact)
    del S, Q
    return out


# --------------------------------------------------------------------------
# classical competitors
# --------------------------------------------------------------------------

def uniform_chain_gap(E, n, exact=False):
    """Independence Metropolis with a uniform proposal.

    This is the p_depol -> 1 limit of the quantum chain, i.e. the floor that
    hardware noise drags the quantum sampler down to.  It is also a legitimate
    classical algorithm in its own right, which is why 'quantum beats noise'
    is not the same claim as 'quantum beats classical'.
    """
    dim = 1 << n
    Q = np.full((dim, dim), np.float32(1.0 / dim))
    S = _metropolis_symmetrised(Q, E)
    return spectral_gap_dense(S, exact=exact)


def local_flip_chain_gap(E, n):
    """Single-spin-flip Metropolis: the textbook classical local sampler."""
    dim = 1 << n
    rows, cols, vals = [], [], []
    diag = np.ones(dim)
    idx = np.arange(dim)
    for i in range(n):
        j = idx ^ (1 << i)
        acc = np.exp(np.minimum(E[idx] - E[j], 0.0)) / n   # P[i,j]
        s = np.exp(-0.5 * np.abs(E[idx] - E[j])) / n       # S[i,j]
        rows.append(idx); cols.append(j); vals.append(s)
        diag -= acc
    rows.append(idx); cols.append(idx); vals.append(diag)
    S = csr_matrix((np.concatenate(vals),
                    (np.concatenate(rows), np.concatenate(cols))),
                   shape=(dim, dim))
    la = np.sort(eigsh(S, k=3, which="LA", return_eigenvectors=False, tol=1e-10))[::-1]
    sa = eigsh(S, k=1, which="SA", return_eigenvectors=False, tol=1e-10)
    slem = max(abs(float(la[1])), abs(float(sa[0])))
    return {"lambda_1": float(la[0]), "lambda_2": float(la[1]),
            "lambda_min": float(sa[0]), "slem": slem, "gap": 1.0 - slem,
            "relaxation_steps": float("inf") if slem >= 1 else 1.0 / (1.0 - slem)}


def block_gibbs_gap(rbm):
    """Block Gibbs (v|h then h|v) -- the sampler RBM training actually uses.

    This is the competitor that matters.  CD-k is k steps of exactly this chain,
    and Arm Q0 showed the exact negative phase (no sampling at all) beats it.

    Closed form: after a full sweep from (v,h) the next state is
        P[(v,h) -> (v',h')] = p(h'|v) p(v'|h'),
    which does not depend on h, so the non-unit spectrum equals that of the
    collapsed 2^{n_v} x 2^{n_v} chain  P_v = A B  with  A[v,h']=p(h'|v),
    B[h',v']=p(v'|h').  Exact and cheap.
    """
    n_v, n_h = rbm.n_v, rbm.n_h
    V = ((np.arange(1 << n_v)[:, None] >> np.arange(n_v)[None, :]) & 1).astype(float)
    H = ((np.arange(1 << n_h)[:, None] >> np.arange(n_h)[None, :]) & 1).astype(float)
    ph = 1.0 / (1.0 + np.exp(-(V @ rbm.W + rbm.b)))          # (2^nv, n_h)
    A = np.prod(np.where(H[None, :, :] == 1, ph[:, None, :], 1 - ph[:, None, :]),
                axis=2)                                        # (2^nv, 2^nh)
    pv = 1.0 / (1.0 + np.exp(-(H @ rbm.W.T + rbm.a)))         # (2^nh, n_v)
    B = np.prod(np.where(V[None, :, :] == 1, pv[:, None, :], 1 - pv[:, None, :]),
                axis=2)                                        # (2^nh, 2^nv)
    P = A @ B
    ev = np.linalg.eigvals(P)
    ev = np.sort(np.abs(ev))[::-1]
    slem = float(ev[1])
    return {"lambda_1": float(ev[0]), "slem": slem, "gap": 1.0 - slem,
            "relaxation_steps": float("inf") if slem >= 1 else 1.0 / (1.0 - slem)}


# --------------------------------------------------------------------------
# the one way noise can break CORRECTNESS: asymmetric readout
# --------------------------------------------------------------------------

def readout_channel_apply(Q: np.ndarray, n: int, p10: np.ndarray,
                          p01: np.ndarray, block: int = 512) -> np.ndarray:
    """Q <- Q @ C^T where C is the tensor-product readout confusion channel.

    C[b -> b'] per qubit is [[1-p10, p10], [p01, 1-p01]].  When p10 != p01 the
    channel is not symmetric, so Q C^T is not symmetric even though Q is:
    the Metropolis rule, which assumes symmetry, then targets the wrong
    distribution.  Readout-error MITIGATION cannot rescue this, because a
    proposal must be an actual sampled bitstring -- mitigation corrects
    histograms, not individual draws.
    """
    dim = 1 << n
    out = Q
    for i in range(n):
        a, b = float(p10[i]), float(p01[i])
        C = np.array([[1 - a, a], [b, 1 - b]], dtype=np.float32)  # C[true, meas]
        X = out.reshape(dim, 1 << (n - 1 - i), 2, 1 << i)
        x0 = X[:, :, 0].copy()
        x1 = X[:, :, 1]
        X[:, :, 0] = C[0, 0] * x0 + C[1, 0] * x1
        X[:, :, 1] = C[0, 1] * x0 + C[1, 1] * x1
    return out


def stationary_bias(Q: np.ndarray, E: np.ndarray) -> dict:
    """Stationary distribution of Metropolis run with an ASYMMETRIC proposal.

    Builds P[i,j] = Q[i,j] min(1, e^{-(E_j-E_i)}) (+ rejection on the diagonal),
    finds its left Perron vector, and reports how far it is from the true Gibbs
    measure.  Q is consumed.
    """
    dim = Q.shape[0]
    Ef = E.astype(np.float32)
    for lo in range(0, dim, 512):
        hi = min(lo + 512, dim)
        dE = Ef[lo:hi, None] - Ef[None, :]
        row = Q[lo:hi] * np.exp(np.minimum(dE, 0.0))
        d = np.arange(hi - lo)
        row[d, np.arange(lo, hi)] = 0.0
        row[d, np.arange(lo, hi)] = 1.0 - row.sum(axis=1)
        Q[lo:hi] = row
    op = LinearOperator((dim, dim), dtype=np.float64,
                        matvec=lambda x: Q.T @ x.astype(np.float32))
    val, vec = eigs(op, k=1, which="LM", tol=1e-10, maxiter=20000)
    p = np.abs(np.real(vec[:, 0]))
    p /= p.sum()
    pi = np.exp(-(E - E.min())); pi /= pi.sum()
    tv = 0.5 * float(np.abs(p - pi).sum())
    kl = float((p * (np.log(p + 1e-300) - np.log(pi + 1e-300))).sum())
    return {"perron_eigenvalue": float(np.real(val[0])), "tv_from_gibbs": tv,
            "kl_from_gibbs": kl}
