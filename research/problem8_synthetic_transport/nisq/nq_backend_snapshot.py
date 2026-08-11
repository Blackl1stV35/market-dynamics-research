"""Fetch a calibration snapshot of an IBM Heron backend.  Consumes NO QPU time.

Downloads the backend ``Target`` (T1/T2, per-gate error rates and durations,
readout errors, coupling map), selects a low-error connected 13-qubit subgraph,
and writes a JSON snapshot used to build (a) the local Aer noise model and
(b) the ``initial_layout`` for the eventual hardware job.

Only public calibration data is written.  No credentials touch the output.

Usage:
    python nq_backend_snapshot.py [--backend ibm_marrakesh] [--nq 13]
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from nq_creds import get_service

RESULTS = Path(__file__).resolve().parent / "results"


def _edge_errors(target):
    """Return {(a,b): error} for the two-qubit entangling gate on the device."""
    for name in ("cz", "ecr", "cx"):
        if name in target.operation_names:
            props = target[name]
            out = {}
            for qubits, prop in props.items():
                if prop is None or prop.error is None:
                    continue
                out[tuple(int(q) for q in qubits)] = float(prop.error)
            if out:
                return name, out
    raise RuntimeError("no two-qubit gate with error data found in target")


def _one_qubit_errors(target, name):
    out = {}
    if name not in target.operation_names:
        return out
    for qubits, prop in target[name].items():
        if prop is None or prop.error is None:
            continue
        out[int(qubits[0])] = float(prop.error)
    return out


def _durations(target, name):
    out = {}
    if name not in target.operation_names:
        return out
    for qubits, prop in target[name].items():
        if prop is None or prop.duration is None:
            continue
        key = tuple(int(q) for q in qubits)
        out[key if len(key) > 1 else key[0]] = float(prop.duration)
    return out


def _subgraph_edges(nodes, edge_err):
    ns = sorted(nodes)
    return [(a, b) for i, a in enumerate(ns) for b in ns[i + 1:]
            if (a, b) in edge_err]


def _cost(nodes, edge_err, ro_err, sx_err):
    """Total error weight the noise model will actually see.

    Extra connectivity is worth real CZ gates: on heavy-hex the RBM's complete
    bipartite coupling graph must be SWAP-routed, and each missing edge costs
    roughly one extra routed CZ layer.  Weighted accordingly.
    """
    edges = _subgraph_edges(nodes, edge_err)
    e_mean = sum(edge_err[e] for e in edges) / max(len(edges), 1)
    ro_mean = sum(ro_err.get(q, 0.05) for q in nodes) / len(nodes)
    sx_mean = sum(sx_err.get(q, 5e-4) for q in nodes) / len(nodes)
    return e_mean + ro_mean + 10.0 * sx_mean - 0.0015 * len(edges)


def grow_subgraph(nq, adj, edge_err, ro_err, sx_err, beam=600):
    """Beam search for a low-error, well-connected ``nq``-qubit subgraph.

    Connectivity is scored explicitly (see ``_cost``) because on a heavy-hex
    lattice the dominant cost of this experiment is SWAP routing of the RBM's
    complete bipartite coupling graph, not raw per-gate error.
    """
    states = {frozenset([q]) for q in adj}
    for _ in range(nq - 1):
        nxt = {}
        for st in states:
            frontier = {r for q in st for r in adj[q]} - st
            for r in frontier:
                cand = frozenset(st | {r})
                if cand not in nxt:
                    nxt[cand] = _cost(cand, edge_err, ro_err, sx_err)
        if not nxt:
            break
        states = set(sorted(nxt, key=nxt.get)[:beam])
    best_nodes = min(states, key=lambda s: _cost(s, edge_err, ro_err, sx_err))
    if len(best_nodes) < nq:
        raise RuntimeError(f"could not grow a connected {nq}-qubit subgraph")
    return (_cost(best_nodes, edge_err, ro_err, sx_err),
            sorted(best_nodes), _subgraph_edges(best_nodes, edge_err))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="ibm_marrakesh")
    ap.add_argument("--nq", type=int, default=13)
    ap.add_argument("--out", default=None)
    ap.add_argument("--qubits", default=None,
                    help="comma-separated physical qubits to snapshot INSTEAD of "
                         "running the beam search.  Used at submission time to "
                         "re-fetch calibration for the PRE-REGISTERED layout, so "
                         "that a daily recalibration cannot silently move the "
                         "experiment onto different qubits.")
    args = ap.parse_args()

    RESULTS.mkdir(parents=True, exist_ok=True)
    service = get_service()

    print("operational backends:")
    for b in service.backends(operational=True):
        try:
            pend = b.status().pending_jobs
        except Exception:
            pend = "?"
        print(f"  {b.name:<20} nq={b.num_qubits:<5} pending={pend}")

    backend = service.backend(args.backend)
    target = backend.target
    gate2, edge_err = _edge_errors(target)
    # symmetrise: heavy-hex directed pairs -> undirected
    und = {}
    for (a, b), e in edge_err.items():
        k = (min(a, b), max(a, b))
        und[k] = min(und.get(k, math.inf), e)

    adj: dict[int, set[int]] = {}
    for (a, b) in und:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    sx_err = _one_qubit_errors(target, "sx")
    x_err = _one_qubit_errors(target, "x")
    ro_err = _one_qubit_errors(target, "measure")

    if args.qubits:
        chosen = sorted(int(x) for x in args.qubits.split(","))
        missing = [q for q in chosen if q not in adj]
        if missing:
            raise RuntimeError(f"requested qubits absent from the live coupling "
                               f"map / have no calibration: {missing}")
        edges = _subgraph_edges(chosen, und)
        score = _cost(frozenset(chosen), und, ro_err, sx_err)
        print(f"\nusing FIXED (pre-registered) qubits, beam search skipped")
    else:
        score, chosen, edges = grow_subgraph(args.nq, adj, und, ro_err, sx_err)

    # Asymmetric readout: p(meas 1 | prep 0) and p(meas 0 | prep 1).  These are
    # NOT interchangeable for this experiment -- an asymmetric readout channel
    # breaks the symmetry of the quantum proposal kernel, which is exactly the
    # property Metropolis correctness rests on.  Fetch them separately.
    asym = {}
    try:
        props = backend.properties()
    except Exception:
        props = None
    if props is not None:
        for q in chosen:
            try:
                p = props.qubit_property(q)
                asym[q] = (float(p["prob_meas1_prep0"][0]),
                           float(p["prob_meas0_prep1"][0]))
            except Exception:
                pass

    qprops = target.qubit_properties
    snap = {
        "backend": backend.name,
        "num_qubits_device": backend.num_qubits,
        "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "two_qubit_gate": gate2,
        "basis_gates": sorted(target.operation_names),
        "dt_seconds": float(target.dt) if target.dt else None,
        "subgraph_score": score,
        "physical_qubits": chosen,
        "physical_edges": [list(e) for e in edges],
        "device_median": {
            "two_qubit_error": sorted(und.values())[len(und) // 2],
            "sx_error": (sorted(sx_err.values())[len(sx_err) // 2]
                         if sx_err else None),
            "readout_error": (sorted(ro_err.values())[len(ro_err) // 2]
                              if ro_err else None),
        },
        "qubits": {},
        "edges": {},
        "device_edges": {f"{a}_{b}": v for (a, b), v in sorted(und.items())},
    }
    d1 = _durations(target, "sx")
    d2 = _durations(target, gate2)
    dm = _durations(target, "measure")
    for q in chosen:
        qp = qprops[q] if qprops and q < len(qprops) else None
        snap["qubits"][str(q)] = {
            "T1_s": float(qp.t1) if qp and qp.t1 else None,
            "T2_s": float(qp.t2) if qp and qp.t2 else None,
            "frequency_Hz": float(qp.frequency) if qp and qp.frequency else None,
            "sx_error": sx_err.get(q),
            "x_error": x_err.get(q),
            "readout_error": ro_err.get(q),
            "prob_meas1_prep0": asym.get(q, (None, None))[0],
            "prob_meas0_prep1": asym.get(q, (None, None))[1],
            "sx_duration_s": d1.get(q),
            "measure_duration_s": dm.get(q),
        }
    for (a, b) in edges:
        e = und[(a, b)]
        dur = d2.get((a, b), d2.get((b, a)))
        snap["edges"][f"{a}_{b}"] = {"error": e, "duration_s": dur}

    out = Path(args.out) if args.out else RESULTS / f"backend_snapshot_{backend.name}.json"
    out.write_text(json.dumps(snap, indent=1), encoding="utf-8")
    print(f"\nselected {args.nq} physical qubits on {backend.name}: {chosen}")
    print(f"  internal edges: {edges}")
    print(f"  mean 2q error on subgraph: "
          f"{sum(und[e] for e in edges)/len(edges):.5f} "
          f"(device median {snap['device_median']['two_qubit_error']:.5f})")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
