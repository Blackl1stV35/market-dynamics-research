"""Build a local Aer noise model + Target from the committed ibm_marrakesh snapshot.

Everything here is offline and reproducible from
results/backend_snapshot_ibm_marrakesh.json -- no network, no credentials, no
QPU time.  Its purpose is a DRY RUN: predict what the hardware will return
before spending any of the 600-second monthly budget.

Two things are done by hand rather than by NoiseModel.from_backend, and both
matter for this specific experiment:

  * The chosen 13 physical qubits form a PATH on the heavy-hex lattice
    (13-14-15-19-35-34-33-39-53-54-55-59-75; 12 edges, 13 nodes -> a tree).
    The snapshot lists them sorted, which is NOT the path order, so the line
    order is reconstructed from the edge list.  Getting this wrong would silently
    attach the wrong T1/T2/readout numbers to the wrong circuit position.
  * READOUT IS MODELLED ASYMMETRICALLY, from prob_meas1_prep0 and
    prob_meas0_prep1 separately.  A Target only carries one scalar measure
    error, so from_backend would symmetrise it -- and readout asymmetry is the
    one noise channel that can break the Metropolis chain's CORRECTNESS rather
    than merely its speed (nq_kernels.stationary_bias).  It must survive into
    the dry run.

Idle decoherence is included via RelaxationNoisePass on an ASAP-scheduled
circuit; with T2 as low as 20 us on one of the chosen qubits and a multi-
microsecond circuit, leaving it out would make the dry run optimistic.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from qiskit.circuit.library import CZGate, Measure, RZGate, SXGate, XGate
from qiskit.circuit import Delay, Parameter
from qiskit.transpiler import InstructionProperties, Target, QubitProperties
from qiskit_aer.noise import NoiseModel, ReadoutError
from qiskit_aer.noise.device import basic_device_gate_errors

RESULTS = Path(__file__).resolve().parent / "results"
SNAPSHOT = RESULTS / "backend_snapshot_ibm_marrakesh.json"

# marrakesh medians measured live 2026-08-11 (results/backend_status.json); the
# snapshot's Target reported sx_duration 0.0, which is a Target artefact, not a
# zero-length pulse.
SX_DURATION_S = 3.6e-08
MEASURE_DURATION_S = 2.684e-06


def load_snapshot(path: Path = SNAPSHOT) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def path_order(snap: dict) -> list[int]:
    """Reconstruct the linear order of the chosen physical qubits from its edges."""
    edges = [tuple(e) for e in snap["physical_edges"]]
    adj: dict[int, list[int]] = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    ends = [q for q, nb in adj.items() if len(nb) == 1]
    if len(ends) != 2 or len(edges) != len(adj) - 1:
        raise ValueError(f"chosen subgraph is not a simple path "
                         f"(nodes={len(adj)}, edges={len(edges)}, ends={ends})")
    order, prev, cur = [ends[0]], None, ends[0]
    while len(order) < len(adj):
        nxt = [q for q in adj[cur] if q != prev][0]
        order.append(nxt)
        prev, cur = cur, nxt
    return order


def build_target(snap: dict, order: list[int] | None = None) -> tuple[Target, list[int]]:
    """A 13-qubit LINE Target carrying the real marrakesh calibration numbers.

    Logical/line position p corresponds to physical qubit ``order[p]``.
    """
    order = order or path_order(snap)
    n = len(order)
    qmap = {phys: p for p, phys in enumerate(order)}
    qp = snap["qubits"]

    tgt = Target(num_qubits=n, dt=snap.get("dt_seconds") or 4e-9)
    tgt.qubit_properties = [
        QubitProperties(t1=qp[str(phys)]["T1_s"], t2=qp[str(phys)]["T2_s"],
                        frequency=qp[str(phys)]["frequency_Hz"] or 5e9)
        for phys in order
    ]

    sx_props, x_props, rz_props, m_props = {}, {}, {}, {}
    for p, phys in enumerate(order):
        e1 = qp[str(phys)]["sx_error"]
        sx_props[(p,)] = InstructionProperties(duration=SX_DURATION_S, error=e1)
        x_props[(p,)] = InstructionProperties(duration=SX_DURATION_S,
                                              error=qp[str(phys)]["x_error"])
        rz_props[(p,)] = InstructionProperties(duration=0.0, error=0.0)
        m_props[(p,)] = InstructionProperties(duration=MEASURE_DURATION_S,
                                              error=qp[str(phys)]["readout_error"])
    tgt.add_instruction(SXGate(), sx_props)
    tgt.add_instruction(XGate(), x_props)
    tgt.add_instruction(RZGate(Parameter("l")), rz_props)
    tgt.add_instruction(Measure(), m_props)
    tgt.add_instruction(Delay(Parameter("d")), {(p,): None for p in range(n)})

    cz_props = {}
    for key, rec in snap["edges"].items():
        a, b = (int(x) for x in key.split("_"))
        pa, pb = qmap[a], qmap[b]
        pr = InstructionProperties(duration=rec["duration_s"], error=rec["error"])
        cz_props[(pa, pb)] = pr
        cz_props[(pb, pa)] = pr
    tgt.add_instruction(CZGate(), cz_props)
    return tgt, order


def build_noise_model(snap: dict, order: list[int], target: Target,
                      thermal: bool = True, readout: bool = True) -> NoiseModel:
    nm = NoiseModel(basis_gates=["cz", "rz", "sx", "x", "id"])
    for name, qubits, err in basic_device_gate_errors(
            target=target, gate_error=True, thermal_relaxation=thermal):
        if err is not None and name != "measure":
            nm.add_quantum_error(err, name, qubits)
    if readout:
        qp = snap["qubits"]
        for p, phys in enumerate(order):
            r = qp[str(phys)]
            p10 = r.get("prob_meas1_prep0")
            p01 = r.get("prob_meas0_prep1")
            if p10 is None or p01 is None:
                e = r["readout_error"]
                p10 = p01 = e
            nm.add_readout_error(
                ReadoutError([[1 - p10, p10], [p01, 1 - p01]]), [p])
    return nm


def readout_asymmetry(snap: dict, order: list[int]) -> dict:
    qp = snap["qubits"]
    p10 = np.array([qp[str(q)]["prob_meas1_prep0"] for q in order], dtype=float)
    p01 = np.array([qp[str(q)]["prob_meas0_prep1"] for q in order], dtype=float)
    return {"p10": p10, "p01": p01,
            "mean_p10": float(p10.mean()), "mean_p01": float(p01.mean()),
            "max_abs_asymmetry": float(np.abs(p10 - p01).max())}


if __name__ == "__main__":
    s = load_snapshot()
    tgt, order = build_target(s)
    nm = build_noise_model(s, order, tgt)
    a = readout_asymmetry(s, order)
    print("line order (physical):", order)
    print("noise model instructions:", sorted(nm.noise_instructions))
    print("readout p10 mean %.5f  p01 mean %.5f  max|p10-p01| %.5f"
          % (a["mean_p10"], a["mean_p01"], a["max_abs_asymmetry"]))
