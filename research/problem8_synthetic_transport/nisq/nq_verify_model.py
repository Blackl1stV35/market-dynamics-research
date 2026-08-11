"""Independent re-derivation of the preserved 13-qubit target model.

This does NOT trust results/target_model.npz.  It re-computes every derived
quantity from the three primitive arrays (W, a, b) by a route that shares no
code with nq_model.py, and asserts agreement.  Specifically:

  * the RBM -> Ising map is checked by brute force: for all 2^13 (v,h) pairs,
    the binary RBM energy  E_bin = -(a.v + b.h + v^T W h)  and the Ising energy
    E(s) must differ by a CONSTANT (they define the same Gibbs measure).
  * log Z from the 2^n_h hidden sum must equal log Z from the full 2^13 sum.
  * the visible marginal of the joint Gibbs measure over 13 spins must equal
    the RBM's own p(v) = e^{-F(v)}/Z.

Any of these failing means the ground truth is wrong and nothing downstream is
worth running.  Prints a JSON verdict; exits non-zero on failure.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

RESULTS = Path(__file__).resolve().parent / "results"

N_V, N_H = 9, 4
N_Q = N_V + N_H


def main() -> int:
    d = np.load(RESULTS / "target_model.npz")
    W, a, b = d["W"], d["a"], d["b"]
    assert W.shape == (N_V, N_H) and a.shape == (N_V,) and b.shape == (N_H,)

    # ---- 1. brute-force binary energies over all 2^13 (v,h) --------------
    k = np.arange(1 << N_Q, dtype=np.int64)
    bits = ((k[:, None] >> np.arange(N_Q)[None, :]) & 1).astype(np.float64)
    V = bits[:, :N_V]                      # qubit i < n_v  ->  visible unit i
    H = bits[:, N_V:]                      # qubit n_v + j  ->  hidden unit j
    E_bin = -(V @ a) - (H @ b) - np.einsum("ki,ij,kj->k", V, W, H)

    # ---- 2. the stored Ising energies -----------------------------------
    E = d["E"]
    off = E_bin - E
    const_ok = bool(np.ptp(off) < 1e-9)

    # ---- 3. Gibbs measure from each route -------------------------------
    def gibbs(x):
        p = np.exp(-(x - x.min()))
        return p / p.sum()

    pi_bin = gibbs(E_bin)
    pi_ising = gibbs(E)
    pi_stored = d["pi"]
    tv_bin_ising = 0.5 * float(np.abs(pi_bin - pi_ising).sum())
    tv_stored = 0.5 * float(np.abs(pi_stored - pi_ising).sum())

    # ---- 4. re-derive f, J from W,a,b and compare -----------------------
    f = np.zeros(N_Q)
    f[:N_V] = a / 2.0 + W.sum(axis=1) / 4.0
    f[N_V:] = b / 2.0 + W.sum(axis=0) / 4.0
    J = np.zeros((N_Q, N_Q))
    J[:N_V, N_V:] = W / 4.0
    J[N_V:, :N_V] = W.T / 4.0
    f_err = float(np.abs(f - d["f"]).max())
    J_err = float(np.abs(J - d["J"]).max())

    # ---- 5. log Z two ways ----------------------------------------------
    # (a) full 2^13 sum of the binary energies
    m = (-E_bin).max()
    logZ_full = float(m + np.log(np.exp(-E_bin - m).sum()))
    # (b) the n_h = 4 hidden enumeration used in training
    Hs = ((np.arange(1 << N_H)[:, None] >> np.arange(N_H - 1, -1, -1)[None, :]) & 1
          ).astype(np.float64)
    t = Hs @ b + np.logaddexp(0.0, Hs @ W.T + a).sum(axis=1)
    mm = t.max()
    logZ_hidden = float(mm + np.log(np.exp(t - mm).sum()))
    logZ_err = abs(logZ_full - logZ_hidden)

    # ---- 6. visible marginal vs the analytic RBM p(v) --------------------
    Vs = ((np.arange(1 << N_V)[:, None] >> np.arange(N_V)[None, :]) & 1).astype(float)
    F = -(Vs @ a) - np.logaddexp(0.0, Vs @ W + b).sum(axis=1)
    p_v_analytic = np.exp(-(F - F.min())); p_v_analytic /= p_v_analytic.sum()
    p_v_marginal = pi_ising.reshape(1 << N_H, 1 << N_V).sum(axis=0)
    tv_marginal = 0.5 * float(np.abs(p_v_analytic - p_v_marginal).sum())

    ok = (const_ok and tv_bin_ising < 1e-12 and tv_stored < 1e-12
          and f_err < 1e-12 and J_err < 1e-12 and logZ_err < 1e-9
          and tv_marginal < 1e-12)

    verdict = {
        "ising_map_is_energy_shift": const_ok,
        "energy_shift_constant": float(off.mean()),
        "energy_shift_ptp": float(np.ptp(off)),
        "tv_binary_vs_ising_gibbs": tv_bin_ising,
        "tv_stored_pi_vs_recomputed": tv_stored,
        "max_abs_err_f": f_err,
        "max_abs_err_J": J_err,
        "logZ_full_2pow13": logZ_full,
        "logZ_hidden_enumeration": logZ_hidden,
        "logZ_abs_err": logZ_err,
        "tv_visible_marginal_vs_analytic": tv_marginal,
        "entropy_nats": float(-(pi_ising * np.log(pi_ising + 1e-300)).sum()),
        "max_prob": float(pi_ising.max()),
        "min_prob": float(pi_ising.min()),
        "support_99pct_states": int(
            np.searchsorted(np.cumsum(np.sort(pi_ising)[::-1]), 0.99) + 1),
        "ALL_CHECKS_PASS": ok,
    }
    print(json.dumps(verdict, indent=1))
    (RESULTS / "verify_model.json").write_text(json.dumps(verdict, indent=1),
                                               encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
