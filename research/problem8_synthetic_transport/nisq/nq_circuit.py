"""The actual quantum circuit for the Layden proposal kernel, plus an
independent exact reference for it.

The kernel being implemented is EXACTLY the one nq_kernels.proposal_Q scores:

    U(gamma, t) = A . B . A ,   A = (x)_i RX(gamma t),
                                B = diag_s exp(-i t (1-gamma) alpha E(s))

Note this is a *definition*, not a Trotter approximation of e^{-iHt}: the
algorithm's correctness needs only that U be complex-symmetric, and A B A is
exactly symmetric for every (gamma, t).  So the noiseless circuit must reproduce
Q(s'|s) to machine precision -- there is no Trotter-error excuse available, and
that makes it a hard correctness gate.

Sign/ordering conventions, derived once and then checked numerically:
  * nq_model.energies fixes s_i = 2*bit_i - 1 with bit i = (k >> i) & 1, which
    is Qiskit's little-endian statevector index convention.
  * Qiskit's Z has eigenvalue +1 on |0>, so  Z_i = -s_i  as an operator.
  * E(s) = -sum_i f_i s_i - sum_{i<j} J_ij s_i s_j
         = +sum_i f_i Z_i - sum_{i<j} J_ij Z_i Z_j   (operator form)
  * with beta = t (1-gamma) alpha,
        exp(-i beta E) = prod_i RZ(2 beta f_i) . prod_{i<j} RZZ(-2 beta J_ij)
    using Qiskit's RZ(l) = e^{-i l Z/2}, RZZ(th) = e^{-i th ZZ/2}.

Two circuit builders are provided:
  * ``logical_circuit``  -- all-to-all, no routing.  The reference compilation.
  * ``line_circuit``     -- routed for a 13-qubit LINE, which is what the chosen
    ibm_marrakesh subgraph actually is.  Uses a bipartite swap network: the four
    hidden qubits are marched rightward through the nine visible qubits by an
    odd-even transposition sort, and every adjacent (hidden, visible)
    transposition carries its RZZ fused into the SWAP.  Each of the 36 couplings
    is realised exactly once, so the network needs exactly 36 two-qubit blocks
    -- versus the 78 a topology-blind all-to-all swap network would need.
"""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit

N_V, N_H = 9, 4
N_Q = N_V + N_H


# --------------------------------------------------------------------------
# independent exact reference (numpy; shares no code with nq_kernels)
# --------------------------------------------------------------------------

def exact_column(f: np.ndarray, J: np.ndarray, gamma: float, t: float,
                 alpha: float, s0: int) -> np.ndarray:
    """Exact Q(. | s0) = |<s'| A B A |s0>|^2, by statevector propagation.

    Built from f, J directly -- it re-derives the diagonal energies rather than
    importing them, so it also cross-checks nq_model.energies.
    """
    n = f.size
    dim = 1 << n
    k = np.arange(dim, dtype=np.int64)
    S = 2.0 * ((k[:, None] >> np.arange(n)[None, :]) & 1).astype(np.float64) - 1.0
    E = -(S @ f) - 0.5 * np.einsum("ki,ij,kj->k", S, J, S)

    psi = np.zeros(dim, dtype=np.complex128)
    psi[s0] = 1.0
    th = gamma * t
    c, sn = np.cos(th / 2), -1j * np.sin(th / 2)

    def apply_rx(v):
        for i in range(n):
            X = v.reshape(1 << (n - 1 - i), 2, 1 << i)
            a0 = X[:, 0].copy()
            a1 = X[:, 1].copy()
            X[:, 0] = c * a0 + sn * a1
            X[:, 1] = sn * a0 + c * a1
        return v

    psi = apply_rx(psi)
    psi *= np.exp(-1j * t * (1.0 - gamma) * alpha * E)
    psi = apply_rx(psi)
    return np.abs(psi) ** 2


# --------------------------------------------------------------------------
# circuits
# --------------------------------------------------------------------------

def _beta(gamma: float, t: float, alpha: float) -> float:
    return t * (1.0 - gamma) * alpha


def logical_circuit(f, J, gamma, t, alpha, measure=True) -> QuantumCircuit:
    """All-to-all reference compilation.  Qubit i == Ising site i."""
    n = f.size
    b = _beta(gamma, t, alpha)
    th = gamma * t
    qc = QuantumCircuit(n, n) if measure else QuantumCircuit(n)
    qc.rx(th, range(n))
    for i in range(n):
        if f[i] != 0.0:
            qc.rz(2.0 * b * float(f[i]), i)
    for i in range(n):
        for j in range(i + 1, n):
            if J[i, j] != 0.0:
                qc.rzz(-2.0 * b * float(J[i, j]), i, j)
    qc.rx(th, range(n))
    if measure:
        qc.measure(range(n), range(n))
    return qc


def _odd_even_swap_schedule(n_v=N_V, n_h=N_H):
    """Layers of adjacent (position, position) swaps that march the hidden block
    from the left end to the right end of a line.

    Returns (layers, pairs_per_swap_check).  ``layers`` is a list of lists of
    positions p meaning "swap positions p and p+1".
    """
    n = n_v + n_h
    # key 1 = hidden (must end on the right), key 0 = visible
    key = [1] * n_h + [0] * n_v
    layers, offset = [], 0
    while sorted(key) != key:
        layer = [p for p in range(offset, n - 1, 2) if key[p] > key[p + 1]]
        for p in layer:
            key[p], key[p + 1] = key[p + 1], key[p]
        if layer:
            layers.append(layer)
        offset ^= 1
    return layers


def line_circuit(f, J, gamma, t, alpha, measure=True, barriers=False):
    """Route the kernel onto a 13-qubit LINE (qubit p == line position p).

    Returns (circuit, final_perm) where final_perm[p] is the Ising site sitting
    at line position p at the end of the circuit.  With ``measure=True`` the
    classical bit index is already the Ising site, so counts keys are directly
    comparable to the exact kernel.
    """
    n = f.size
    b = _beta(gamma, t, alpha)
    th = gamma * t
    # position p -> Ising site.  Hidden sites (n_v..n-1) start on the left.
    perm = list(range(N_V, n)) + list(range(N_V))
    qc = QuantumCircuit(n, n) if measure else QuantumCircuit(n)

    qc.rx(th, range(n))
    for p in range(n):
        fi = float(f[perm[p]])
        if fi != 0.0:
            qc.rz(2.0 * b * fi, p)

    done = set()
    for layer in _odd_even_swap_schedule():
        for p in layer:
            i, j = perm[p], perm[p + 1]
            jij = float(J[i, j])
            if jij != 0.0:
                qc.rzz(-2.0 * b * jij, p, p + 1)
                done.add((min(i, j), max(i, j)))
            qc.swap(p, p + 1)
            perm[p], perm[p + 1] = perm[p + 1], perm[p]
        if barriers:
            qc.barrier()

    need = {(i, N_V + j) for i in range(N_V) for j in range(N_H)}
    if done != need:
        raise AssertionError(f"swap network missed couplings: {sorted(need - done)}"
                             f" / spurious: {sorted(done - need)}")

    qc.rx(th, range(n))
    if measure:
        for p in range(n):
            qc.measure(p, perm[p])
    return qc, perm


def statevector_index_map(perm) -> np.ndarray:
    """Map Aer statevector index (bit p = line position p) -> Ising-site index."""
    n = len(perm)
    m = np.arange(1 << n, dtype=np.int64)
    out = np.zeros_like(m)
    for p in range(n):
        out |= (((m >> p) & 1) << perm[p])
    return out


def counts_to_probs(counts: dict, n: int = N_Q) -> np.ndarray:
    """Qiskit counts (bitstring, classical bit 0 = rightmost) -> length-2^n probs."""
    p = np.zeros(1 << n, dtype=np.float64)
    tot = 0
    for key, c in counts.items():
        k = int(key.replace(" ", ""), 2)   # bit i of int == classical bit i
        p[k] += c
        tot += c
    return p / tot
