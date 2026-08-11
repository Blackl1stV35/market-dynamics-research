"""GATE 1 -- does the actual circuit implement the exact kernel?

Chain of comparisons, each one closing a different way of being wrong:

  A. nq_kernels.proposal_Q  vs  nq_circuit.exact_column      (small n)
        -> the two independent exact implementations agree, and the
           energy/sign/bit-order conventions in nq_model are consistent with
           the ones nq_circuit derives from scratch.
  B. exact_column  vs  Qiskit ``logical_circuit`` statevector   (n = 13)
        -> the gate-level translation (RZ / RZZ angles and signs) is right.
  C. exact_column  vs  Qiskit ``line_circuit`` statevector      (n = 13)
        -> the bipartite swap network is right, including the final qubit
           permutation.
  D. exact_column  vs  the CZ/SX/RZ-TRANSPILED line circuit     (n = 13)
        -> what will actually be sent to hardware is still the right unitary
           after Qiskit's synthesis and optimisation passes.
  E. exact_column  vs  a finite-shot Aer sample of D            (n = 13)
        -> the measurement/classical-bit wiring is right, and it calibrates how
           much TV distance pure shot noise contributes at the planned shot
           count -- the floor any hardware number must be read against.

Failure of any of A-D means the hardware job would measure the wrong thing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.transpiler import CouplingMap
from qiskit_aer import AerSimulator

import nq_circuit as C
import nq_exact as X
import nq_kernels as K

RESULTS = Path(__file__).resolve().parent / "results"
N = C.N_Q
LINE = CouplingMap.from_line(N, bidirectional=True)
BASIS = ["cz", "rz", "sx", "x", "id"]
START_PERM = list(range(C.N_V, N)) + list(range(C.N_V))


def pick_states(pi: np.ndarray, k_random: int = 4, seed: int = 11) -> list[int]:
    """Gibbs mode, anti-mode, median state, plus draws from the target measure."""
    rng = np.random.default_rng(seed)
    order = np.argsort(pi)
    picks = [int(order[-1]), int(order[0]), int(order[len(order) // 2])]
    picks += [int(v) for v in rng.choice(len(pi), size=k_random, p=pi, replace=False)]
    return list(dict.fromkeys(picks))


def tvd(p, q):
    return 0.5 * float(np.abs(p - q).sum())


def fidelity(p, q):
    return float(np.sum(np.sqrt(np.clip(p, 0, None) * np.clip(q, 0, None))) ** 2)


def _permuted_probs(qc: QuantumCircuit, perm) -> np.ndarray:
    """|psi|^2 re-indexed from line-position bit order to Ising-site bit order."""
    p = np.abs(np.asarray(Statevector.from_instruction(qc).data)) ** 2
    out = np.zeros_like(p)
    np.add.at(out, C.statevector_index_map(perm), p)
    return out


def _final_perm_after_transpile(qc_t: QuantumCircuit, perm_line) -> list[int]:
    """Compose (transpiler's virtual->physical routing) with (line pos -> site)."""
    if qc_t.layout is None:
        return list(perm_line)
    out = [None] * len(perm_line)
    for virtual_q, phys in enumerate(qc_t.layout.final_index_layout()):
        out[phys] = perm_line[virtual_q]
    return out


def _prep(s0: int, order) -> QuantumCircuit:
    qc = QuantumCircuit(N, N)
    for q, site in enumerate(order):
        if (s0 >> site) & 1:
            qc.x(q)
    return qc


def main(gamma: float, t: float, shots: int = 8192) -> int:
    d = np.load(RESULTS / "target_model.npz")
    f, J, E, pi = d["f"], d["J"], d["E"], d["pi"]
    alpha = K.alpha_scale(f, J)
    rep = {"gamma": gamma, "t": t, "alpha": float(alpha), "shots": shots}

    # ---- A: two independent exact implementations ------------------------
    rep["A_frugal_vs_nq_kernels"] = X.check_against_reference(n=7)
    n_s = 7
    rng = np.random.default_rng(3)
    fs = rng.normal(0, 0.3, n_s)
    Js = np.zeros((n_s, n_s))
    for i in range(n_s):
        for j in range(i + 1, n_s):
            Js[i, j] = Js[j, i] = rng.normal(0, 0.25)
    ks = np.arange(1 << n_s, dtype=np.int64)
    Ss = 2.0 * ((ks[:, None] >> np.arange(n_s)[None, :]) & 1).astype(float) - 1.0
    Es = -(Ss @ fs) - 0.5 * np.einsum("ki,ij,kj->k", Ss, Js, Ss)
    al_s = K.alpha_scale(fs, Js)
    Qr = K.proposal_Q(Es, n_s, 0.4, 3.0, al_s)
    rep["A_exact_column_vs_proposal_Q_maxabs"] = max(
        float(np.abs(Qr[:, c] - C.exact_column(fs, Js, 0.4, 3.0, al_s, c)).max())
        for c in range(0, 1 << n_s, 7))
    del Qr

    ks13 = np.arange(1 << N, dtype=np.int64)
    S13 = 2.0 * ((ks13[:, None] >> np.arange(N)[None, :]) & 1).astype(float) - 1.0
    E_re = -(S13 @ f) - 0.5 * np.einsum("ki,ij,kj->k", S13, J, S13)
    rep["A_stored_E_vs_rederived_maxabs"] = float(np.abs(E_re - E).max())
    del S13, E_re

    states = pick_states(pi)
    rep["states"] = [{"index": int(s), "pi": float(pi[s]), "E": float(E[s])}
                     for s in states]

    # ---- circuits --------------------------------------------------------
    qc_log = C.logical_circuit(f, J, gamma, t, alpha, measure=False)
    qc_line, perm = C.line_circuit(f, J, gamma, t, alpha, measure=False)
    qc_line_m, _ = C.line_circuit(f, J, gamma, t, alpha, measure=True)
    qc_tm = transpile(qc_line_m, coupling_map=LINE, basis_gates=BASIS,
                      optimization_level=3, seed_transpiler=7)
    rep["gate_counts"] = {
        "logical_all_to_all_rzz": int(qc_log.count_ops().get("rzz", 0)),
        "line_pre_transpile": {k: int(v) for k, v in qc_line.count_ops().items()},
        "line_transpiled": {k: int(v) for k, v in qc_tm.count_ops().items()},
        "line_transpiled_depth": int(qc_tm.depth()),
        "line_transpiled_cz_depth": int(
            qc_tm.depth(lambda inst: inst.operation.name == "cz")),
    }

    sim = AerSimulator()
    rows = {"B": [], "C": [], "D": [], "E": []}
    for s0 in states:
        ref = C.exact_column(f, J, gamma, t, alpha, s0)

        pB = _permuted_probs(_prep(s0, range(N)).compose(qc_log), list(range(N)))
        prep_line = _prep(s0, START_PERM)
        pC = _permuted_probs(prep_line.compose(qc_line), perm)

        qt = transpile(prep_line.compose(qc_line), coupling_map=LINE,
                       basis_gates=BASIS, optimization_level=3, seed_transpiler=7)
        pD = _permuted_probs(qt, _final_perm_after_transpile(qt, perm))

        qmt = transpile(prep_line.compose(qc_line_m), coupling_map=LINE,
                        basis_gates=BASIS, optimization_level=3, seed_transpiler=7)
        counts = sim.run(qmt, shots=shots, seed_simulator=5).result().get_counts()
        pE = C.counts_to_probs(counts, N)

        for key, p in (("B", pB), ("C", pC), ("D", pD), ("E", pE)):
            rows[key].append((tvd(p, ref), fidelity(p, ref)))

    def summ(v):
        a = np.array(v)
        return {"tvd_max": float(a[:, 0].max()), "tvd_mean": float(a[:, 0].mean()),
                "fidelity_min": float(a[:, 1].min()),
                "fidelity_mean": float(a[:, 1].mean())}

    rep["B_logical_circuit_vs_exact"] = summ(rows["B"])
    rep["C_line_swapnetwork_vs_exact"] = summ(rows["C"])
    rep["D_transpiled_line_vs_exact"] = summ(rows["D"])
    rep["E_shot_sampled_vs_exact"] = summ(rows["E"])
    rep["E_note"] = (f"finite-shot floor: TV/fidelity a PERFECT device would still "
                     f"show at {shots} shots over 2^13 outcomes")

    ok = (rep["A_exact_column_vs_proposal_Q_maxabs"] < 1e-6
          and rep["A_stored_E_vs_rederived_maxabs"] < 1e-9
          and rep["B_logical_circuit_vs_exact"]["tvd_max"] < 1e-9
          and rep["C_line_swapnetwork_vs_exact"]["tvd_max"] < 1e-9
          and rep["D_transpiled_line_vs_exact"]["tvd_max"] < 1e-7)
    rep["GATE1_PASS"] = bool(ok)
    print(json.dumps(rep, indent=1))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"validate_circuit_g{gamma}_t{t}.json").write_text(
        json.dumps(rep, indent=1), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    g = float(sys.argv[1]) if len(sys.argv) > 1 else 0.4
    tt = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    raise SystemExit(main(g, tt))
