"""Steel-man the quantum sampler: find the (gamma, t) with the largest gap.

We are trying to REJECT a quantum advantage, so the quantum method must be
given its best configuration, chosen with exact knowledge of the target -- an
advantage no honest classical/quantum comparison would normally grant it.
Only if it still loses is the conclusion safe.

Also computes the gap of the RANDOMISED kernel Qbar = E_{gamma,t}[Q(gamma,t)]
over Layden et al.'s stated sampling ranges (gamma in [0.25, 0.6],
t in [2, 20]), because that -- not a fixed pair -- is their actual algorithm.

Writes results/scan_gamma_t.json.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

import nq_kernels as K
import nq_model as M

RESULTS = Path(__file__).resolve().parent / "results"

GAMMAS = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
TS = [1.0, 2.0, 3.0, 5.0, 8.0, 13.0]
LAYDEN_G = (0.25, 0.6)
LAYDEN_T = (2.0, 20.0)


def main():
    d = np.load(RESULTS / "target_model.npz")
    E, f, J = d["E"], d["f"], d["J"]
    rbm = M.RBM(W=d["W"], a=d["a"], b=d["b"])
    n = M.N_Q
    alpha = K.alpha_scale(f, J)

    out = {"alpha": alpha, "n_qubits": n, "grid": [], "baselines": {}}
    out["baselines"]["block_gibbs_sweep"] = K.block_gibbs_gap(rbm)
    out["baselines"]["single_spin_flip"] = K.local_flip_chain_gap(E, n)
    out["baselines"]["uniform_proposal"] = K.uniform_chain_gap(E, n)
    print("baselines:", json.dumps(out["baselines"], indent=1))

    # randomised (Layden) kernel accumulator
    acc = np.zeros((1 << n, 1 << n), dtype=np.float32)
    n_acc = 0
    rng = np.random.default_rng(0)
    layden_pairs = [(float(rng.uniform(*LAYDEN_G)), float(rng.uniform(*LAYDEN_T)))
                    for _ in range(24)]

    best = None
    for g in GAMMAS:
        for t in TS:
            t0 = time.time()
            Q = K.proposal_Q(E, n, g, t, alpha)
            S = K._metropolis_symmetrised(Q, E)
            res = K.spectral_gap_dense(S)
            del S, Q
            rec = {"gamma": g, "t": t, **res, "sec": time.time() - t0}
            out["grid"].append(rec)
            if best is None or res["gap"] > best["gap"]:
                best = rec
            print(f"  gamma={g:.2f} t={t:5.1f} gap={res['gap']:.5f} "
                  f"tau={res['relaxation_steps']:8.1f} ({rec['sec']:.0f}s)")

    for (g, t) in layden_pairs:
        acc += K.proposal_Q(E, n, g, t, alpha)
        n_acc += 1
    acc /= np.float32(n_acc)
    S = K._metropolis_symmetrised(acc, E)
    out["layden_randomised"] = {
        "n_draws": n_acc,
        "gamma_range": LAYDEN_G, "t_range": LAYDEN_T,
        **K.spectral_gap_dense(S),
    }
    del S, acc
    out["best_fixed"] = best
    print("best fixed:", json.dumps(best, indent=1))
    print("layden randomised:", json.dumps(out["layden_randomised"], indent=1))

    (RESULTS / "scan_gamma_t.json").write_text(json.dumps(out, indent=1),
                                               encoding="utf-8")


if __name__ == "__main__":
    main()
