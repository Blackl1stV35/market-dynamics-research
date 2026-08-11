"""The 13-qubit RBM target model, trained on real market data.

Why an RBM trained on real data rather than a random Ising instance: the whole
question is whether a quantum sampler helps *for this task class*, so the
coupling-strength distribution has to be the one an actual market-generator RBM
produces, not an arbitrary one.  Random couplings would let us tune the answer.

Architecture: n_v = 9 visible, n_h = 4 hidden, complete bipartite (36 couplings),
13 units total.  Rationale:
  * 13 = the exact-representation ceiling the survey's Sec. 4.1 identified
    (a thermal state needs the 2^n x 2^n density matrix; 13-14 qubits is where
    that stops fitting in this project's RAM), so this is the largest instance
    at which we still have exact ground truth.
  * n_v : n_h = 9 : 4 sits inside the 2:1 - 4:1 band of the published finance
    Boltzmann models (Kondratyev-Schwarz 64:30) and of Arm Q0's ladder (64:16,
    64:20).
  * Complete bipartite is not negotiable -- it is what makes an RBM an RBM, and
    it is exactly what maps badly onto a heavy-hex lattice.

Encoding: the Kondratyev-Schwarz scheme at reduced precision -- standardise the
1-minute log return, clip at +/- 4 sigma, affine-map to [0,1), take the top 9
bits of the fixed-point representation.

Training: the EXACT log-likelihood gradient.  With n_h = 4 the negative phase is
a sum over 16 hidden states; this is Arm Q0's "exact" arm, which that arm showed
beats CD-1 and CD-25 at every hidden-unit count tested.  Using it here keeps the
target model free of contrastive-divergence bias.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
DATA = ROOT.parent.parent.parent / "data" / "problem8" / "BTCUSDT_perp_1m.npz"

N_V = 9
N_H = 4
N_Q = N_V + N_H


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------

def load_bits(n_v: int = N_V, n_max: int = 400_000, seed: int = 0) -> np.ndarray:
    """Return an (N, n_v) uint8 array of encoded log returns."""
    d = np.load(DATA)
    close = d["close"].astype(np.float64)
    r = np.diff(np.log(close))
    r = r[np.isfinite(r)]
    r = r[r != 0.0]
    if r.size > n_max:
        r = r[-n_max:]
    z = (r - r.mean()) / r.std()
    z = np.clip(z, -4.0, 4.0)
    u = (z + 4.0) / 8.0
    q = np.minimum((u * (1 << n_v)).astype(np.int64), (1 << n_v) - 1)
    bits = ((q[:, None] >> np.arange(n_v - 1, -1, -1)[None, :]) & 1).astype(np.uint8)
    return bits


# --------------------------------------------------------------------------
# RBM with the exact gradient
# --------------------------------------------------------------------------

@dataclass
class RBM:
    W: np.ndarray   # (n_v, n_h)
    a: np.ndarray   # (n_v,) visible bias
    b: np.ndarray   # (n_h,) hidden bias

    @property
    def n_v(self) -> int:
        return self.W.shape[0]

    @property
    def n_h(self) -> int:
        return self.W.shape[1]


def _all_states(n: int) -> np.ndarray:
    idx = np.arange(1 << n, dtype=np.int64)
    return ((idx[:, None] >> np.arange(n - 1, -1, -1)[None, :]) & 1).astype(np.float64)


def _softplus(x):
    return np.logaddexp(0.0, x)


def free_energy(rbm: RBM, V: np.ndarray) -> np.ndarray:
    """-log p~(v), marginalising the hidden units analytically."""
    return -(V @ rbm.a) - _softplus(V @ rbm.W + rbm.b).sum(axis=1)


def log_Z(rbm: RBM) -> float:
    """Exact log partition function via the 2^n_h sum (Arm Q0's exact arm)."""
    H = _all_states(rbm.n_h)
    # log Z = log sum_h exp(b.h) prod_i (1 + exp(a_i + (W h)_i))
    t = H @ rbm.b + _softplus(H @ rbm.W.T + rbm.a).sum(axis=1)
    m = t.max()
    return float(m + np.log(np.exp(t - m).sum()))


def train_exact(bits: np.ndarray, n_h: int = N_H, steps: int = 4000,
                lr: float = 0.05, seed: int = 0, batch: int = 8192) -> RBM:
    rng = np.random.default_rng(seed)
    n_v = bits.shape[1]
    rbm = RBM(W=0.01 * rng.standard_normal((n_v, n_h)),
              a=np.zeros(n_v), b=np.zeros(n_h))
    H = _all_states(n_h)                       # (2^n_h, n_h)
    mW = np.zeros_like(rbm.W); ma = np.zeros_like(rbm.a); mb = np.zeros_like(rbm.b)
    V_all = bits.astype(np.float64)
    for step in range(steps):
        idx = rng.integers(0, V_all.shape[0], size=min(batch, V_all.shape[0]))
        V = V_all[idx]
        # positive phase (exact: p(h|v) factorises)
        ph = 1.0 / (1.0 + np.exp(-(V @ rbm.W + rbm.b)))
        pos_W = V.T @ ph / V.shape[0]
        pos_a = V.mean(axis=0)
        pos_b = ph.mean(axis=0)
        # negative phase, EXACT: enumerate h, v is conditionally independent
        t = H @ rbm.b + _softplus(H @ rbm.W.T + rbm.a).sum(axis=1)
        t -= t.max()
        w = np.exp(t); w /= w.sum()                       # p(h)
        pv = 1.0 / (1.0 + np.exp(-(H @ rbm.W.T + rbm.a)))  # (2^n_h, n_v) = E[v|h]
        neg_a = w @ pv
        neg_b = w @ H
        neg_W = pv.T @ (w[:, None] * H)
        gW, ga, gb = pos_W - neg_W, pos_a - neg_a, pos_b - neg_b
        mW = 0.9 * mW + gW; ma = 0.9 * ma + ga; mb = 0.9 * mb + gb
        rbm.W += lr * mW; rbm.a += lr * ma; rbm.b += lr * mb
    return rbm


# --------------------------------------------------------------------------
# RBM  ->  Ising, and the exact joint Gibbs distribution over 2^13 states
# --------------------------------------------------------------------------

def to_ising(rbm: RBM):
    """Binary RBM energy -> Ising fields/couplings on s in {-1,+1}^n.

    E_bin(v,h) = -(a.v + b.h + v^T W h),  v_i = (1+s_i)/2, h_j = (1+s_j')/2
      =>  E(s) = const - sum_i f_i s_i - sum_<ij> J_ij s_i s_j
    with  f_i        = a_i/2 + sum_j W_ij/4        (visible)
          f_{nv+j}   = b_j/2 + sum_i W_ij/4        (hidden)
          J_{i,nv+j} = W_ij/4
    """
    n_v, n_h = rbm.n_v, rbm.n_h
    n = n_v + n_h
    f = np.zeros(n)
    f[:n_v] = rbm.a / 2.0 + rbm.W.sum(axis=1) / 4.0
    f[n_v:] = rbm.b / 2.0 + rbm.W.sum(axis=0) / 4.0
    J = np.zeros((n, n))
    J[:n_v, n_v:] = rbm.W / 4.0
    J[n_v:, :n_v] = rbm.W.T / 4.0
    return f, J


def energies(f: np.ndarray, J: np.ndarray) -> np.ndarray:
    """E(s) for all 2^n basis states, in the qiskit bit order used everywhere.

    State index k has bit i (qubit i) = (k >> i) & 1.  We fix the spin
    convention s_i = 2*bit_i - 1 so that the measured qubit bit IS the RBM's
    binary unit (bit i < n_v -> visible unit i; bit n_v+j -> hidden unit j).
    That keeps hardware bitstrings directly interpretable as RBM samples.
    """
    n = f.size
    k = np.arange(1 << n, dtype=np.int64)
    S = 2.0 * ((k[:, None] >> np.arange(n)[None, :]) & 1).astype(np.float64) - 1.0
    E = -(S @ f)
    E -= 0.5 * np.einsum("ki,ij,kj->k", S, J, S)
    return E


def gibbs(E: np.ndarray) -> np.ndarray:
    p = np.exp(-(E - E.min()))
    return p / p.sum()


def build(seed: int = 0, steps: int = 4000, save: bool = True):
    """Train the reference model and return everything downstream needs."""
    bits = load_bits()
    rbm = train_exact(bits, steps=steps, seed=seed)
    f, J = to_ising(rbm)
    E = energies(f, J)
    pi = gibbs(E)
    if save:
        RESULTS.mkdir(parents=True, exist_ok=True)
        np.savez(RESULTS / "target_model.npz", W=rbm.W, a=rbm.a, b=rbm.b,
                 f=f, J=J, E=E, pi=pi)
        nll = float(free_energy(rbm, bits.astype(float)).mean() + log_Z(rbm))
        (RESULTS / "target_model.json").write_text(json.dumps({
            "n_v": N_V, "n_h": N_H, "n_qubits": N_Q,
            "n_samples": int(bits.shape[0]),
            "train_seed": seed, "train_steps": steps,
            "nll_nats_per_sample": nll,
            "nll_uniform_baseline": float(N_V * np.log(2)),
            "log_Z": log_Z(rbm),
            "abs_field_mean": float(np.abs(f).mean()),
            "abs_coupling_mean": float(np.abs(J[:N_V, N_V:]).mean()),
            "abs_coupling_max": float(np.abs(J[:N_V, N_V:]).max()),
            "entropy_nats": float(-(pi * np.log(pi + 1e-300)).sum()),
            "entropy_uniform_nats": float(N_Q * np.log(2)),
            "max_prob": float(pi.max()),
            "effective_support_99pct": int(
                np.searchsorted(np.cumsum(np.sort(pi)[::-1]), 0.99) + 1),
        }, indent=1), encoding="utf-8")
    return rbm, f, J, E, pi


if __name__ == "__main__":
    rbm, f, J, E, pi = build()
    print(json.dumps(json.loads((RESULTS / "target_model.json").read_text()), indent=1))
