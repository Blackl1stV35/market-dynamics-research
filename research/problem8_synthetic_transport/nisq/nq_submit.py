"""Build, VERIFY, price and submit the one real-hardware job.

This is the only script in the directory that spends QPU seconds.  It refuses to
run unless every guard passes, and it submits exactly once.

Guards, in order:
  G1  every circuit is verified BY STATEVECTOR against the exact kernel *after*
      transpilation -- not a proxy circuit, the literal payload.  The qubit ->
      Ising-site permutation is read out of the circuit's own measure
      instructions rather than from the transpiler's layout API, so the check
      cannot be fooled by a layout-bookkeeping mistake.
  G2  mapping the verified 13-qubit circuit onto the physical qubits is a pure
      RELABELLING: optimization_level=0 with an explicit initial_layout, and the
      operation counts must come out identical.  No routing, no re-synthesis and
      no VF2PostLayout (which only runs at levels 1-3) can silently move the
      experiment onto different qubits after it was verified.
  G3  the priced cost must be under 25 % of the 600-second MONTHLY allowance,
      and the account's live remaining seconds must be at least 3x the estimate.
  G4  --submit must be passed explicitly.

Twirling and dynamical decoupling are switched OFF on purpose.  Measurement
twirling would symmetrise the readout channel, and readout ASYMMETRY is the one
device effect that biases the Metropolis chain's stationary law (design sec 7.2);
symmetrising it would erase the very thing the run is pre-registered to measure,
and would also break comparability with the Aer dry run.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector

import nq_circuit as C
import nq_kernels as K
import nq_noise as NZ
import nq_validate_circuit as V

RESULTS = Path(__file__).resolve().parent / "results"
SNAP = RESULTS / "backend_snapshot_ibm_marrakesh_presubmit.json"
N = C.N_Q
D = 1 << N
BASIS = ["cz", "rz", "sx", "x", "id"]
REP_DELAY_S = 250e-6
JOB_OVERHEAD_S = 10.0
BUDGET_S = 600.0
HARD_CAP_FRACTION = 0.25
VERIFY_TVD_MAX = 1e-9


# --------------------------------------------------------------------------
# circuit construction (13 logical qubits, line-ordered)
# --------------------------------------------------------------------------

def build_full(spec, f, J, alpha) -> QuantumCircuit:
    """The untranspiled 13-qubit payload for one pub, measurements included.

    Classical bit index == Ising site, by construction, for both the forward and
    the mirror circuit -- that is what makes the counts directly comparable to
    the exact kernel without any re-indexing.
    """
    prep = QuantumCircuit(N, N)
    for p_line, site in enumerate(V.START_PERM):
        if (spec["state"] >> site) & 1:
            prep.x(p_line)
    if spec["mirror"]:
        body, _ = C.line_circuit(f, J, spec["gamma"], spec["t"], alpha,
                                 measure=False)
        full = prep.compose(body)
        full.barrier()                       # stops the transpiler cancelling U U^dag
        full = full.compose(body.inverse())
        for p_line, site in enumerate(V.START_PERM):
            full.measure(p_line, site)       # the inverse restores the start order
    else:
        qc, perm = C.line_circuit(f, J, spec["gamma"], spec["t"], alpha,
                                  measure=True)
        full = prep.compose(qc)
    return full


def measure_map(qc: QuantumCircuit) -> dict[int, int]:
    """{qubit index -> clbit index} read straight out of the measure instructions."""
    out = {}
    for inst in qc.data:
        if inst.operation.name == "measure":
            out[qc.find_bit(inst.qubits[0]).index] = qc.find_bit(inst.clbits[0]).index
    if len(out) != N:
        raise AssertionError(f"expected {N} measurements, found {len(out)}")
    return out


def ideal_probs_from_circuit(qc: QuantumCircuit) -> np.ndarray:
    """Exact output distribution of the TRANSPILED circuit, indexed by Ising site.

    Strips the final measurements, propagates the statevector, then re-indexes
    bit ``q`` of the statevector index to bit ``mmap[q]`` -- i.e. to the clbit the
    circuit itself measures that qubit into.  Independent of transpiler layout
    metadata.
    """
    mmap = measure_map(qc)
    bare = qc.remove_final_measurements(inplace=False)
    p = np.abs(np.asarray(Statevector.from_instruction(bare).data)) ** 2
    idx = np.arange(D, dtype=np.int64)
    out_idx = np.zeros(D, dtype=np.int64)
    for q, c in mmap.items():
        out_idx |= (((idx >> q) & 1) << c)
    out = np.zeros(D)
    np.add.at(out, out_idx, p)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", type=int, default=20000)
    ap.add_argument("--backend", default="ibm_marrakesh")
    ap.add_argument("--submit", action="store_true")
    args = ap.parse_args()

    d = np.load(RESULTS / "target_model.npz")
    f, J, E, pi = d["f"], d["J"], d["E"], d["pi"]
    alpha = K.alpha_scale(f, J)
    plan = json.loads((RESULTS / "hw_plan.json").read_text())
    snap = NZ.load_snapshot(SNAP)
    line_target, order = NZ.build_target(snap)
    if order != plan["initial_layout"]:
        raise SystemExit(f"layout drift: fresh path {order} != pre-registered "
                         f"{plan['initial_layout']}")

    specs = [{"role": c["role"], "gamma": c["gamma"], "t": c["t"],
              "state": c["state"], "mirror": c["mirror"]} for c in plan["circuits"]]

    from qiskit_ibm_runtime import QiskitRuntimeService  # noqa: F401
    from nq_creds import get_service
    service = get_service()
    backend = service.backend(args.backend)
    st = backend.status()
    print(f"{backend.name}: operational={st.operational} pending={st.pending_jobs}")

    isa, report = [], []
    for spec in specs:
        full = build_full(spec, f, J, alpha)
        small = transpile(full, target=line_target, basis_gates=BASIS,
                          optimization_level=3, seed_transpiler=7)

        # ---- G1: verify the literal payload against the exact kernel --------
        got = ideal_probs_from_circuit(small)
        if spec["mirror"]:
            ref = np.zeros(D)
            ref[spec["state"]] = 1.0
            what = "delta at s0 (U U^dag = I)"
        else:
            ref = C.exact_column(f, J, spec["gamma"], spec["t"], alpha,
                                 spec["state"])
            what = "exact_column Q(.|s0)"
        tv = 0.5 * float(np.abs(got - ref).sum())
        fid = float(np.sum(np.sqrt(np.clip(got, 0, None) * np.clip(ref, 0, None))) ** 2)
        if not (tv < VERIFY_TVD_MAX):
            raise SystemExit(f"G1 FAILED for {spec['role']} state={spec['state']}: "
                             f"TV={tv:.3e} vs {what}")

        # ---- G2: physical mapping must be a pure relabelling ----------------
        dev = transpile(small, backend=backend, initial_layout=order,
                        optimization_level=0, seed_transpiler=7)
        a = {k: v for k, v in small.count_ops().items()}
        b = {k: v for k, v in dev.count_ops().items()}
        if a != b:
            raise SystemExit(f"G2 FAILED for {spec['role']}: op counts changed "
                             f"under layout mapping {a} -> {b}")
        used = sorted({dev.find_bit(q).index for inst in dev.data
                       for q in inst.qubits})
        if used != sorted(order):
            raise SystemExit(f"G2 FAILED for {spec['role']}: circuit touches "
                             f"physical qubits {used}, expected {sorted(order)}")

        sched = transpile(small, target=line_target, scheduling_method="asap",
                          optimization_level=0)
        dur = float(sched.estimate_duration(line_target, unit="s"))

        isa.append(dev)
        report.append({**spec, "verify_tvd_vs_exact": tv,
                       "verify_fidelity_vs_exact": fid, "verify_against": what,
                       "ops": {k: int(v) for k, v in a.items()},
                       "cz": int(a.get("cz", 0)),
                       "cz_depth": int(small.depth(lambda i: i.operation.name == "cz")),
                       "depth": int(small.depth()),
                       "scheduled_duration_s": dur,
                       "measure_map_qubit_to_site": measure_map(small)})
        print(f"  OK {spec['role']:<24} state={spec['state']:>5} "
              f"cz={a.get('cz', 0):>4} TV_vs_exact={tv:.2e} fid={fid:.13f} "
              f"dur={dur*1e6:7.2f} us")

    # ---- G3: budget ------------------------------------------------------
    per_shot = [r["scheduled_duration_s"] + REP_DELAY_S for r in report]
    exec_s = float(args.shots * sum(per_shot))
    total_s = exec_s + JOB_OVERHEAD_S
    usage = service.usage()
    remaining = float(usage.get("usage_remaining_seconds", 0.0))
    print(f"\nestimated {total_s:.1f} s  ({100*total_s/BUDGET_S:.1f} % of {BUDGET_S:.0f} s "
          f"monthly);  account reports {remaining:.0f} s remaining")
    if total_s > HARD_CAP_FRACTION * BUDGET_S:
        raise SystemExit(f"G3 FAILED: {total_s:.1f} s exceeds "
                         f"{HARD_CAP_FRACTION:.0%} of the allowance")
    if remaining < 3.0 * total_s:
        raise SystemExit(f"G3 FAILED: only {remaining:.0f} s remaining, need 3x "
                         f"{total_s:.1f} s of headroom")

    out = {
        "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "backend": backend.name,
        "pending_jobs_at_submit": int(st.pending_jobs),
        "initial_layout": order,
        "shots_per_circuit": args.shots,
        "n_circuits": len(isa),
        "options": {"twirling_gates": False, "twirling_measure": False,
                    "dynamical_decoupling": False, "rep_delay_s": REP_DELAY_S},
        "cost_estimate_s": total_s,
        "execution_estimate_s": exec_s,
        "usage_remaining_s_before": remaining,
        "circuits": report,
        "GUARDS": {"G1_statevector_verify": "PASS", "G2_pure_relabelling": "PASS",
                   "G3_budget": "PASS"},
    }

    if not args.submit:
        out["submitted"] = False
        (RESULTS / "submission.json").write_text(json.dumps(out, indent=1, default=str),
                                                 encoding="utf-8")
        print("\nDRY: all guards passed, nothing submitted (pass --submit)")
        return 0

    from qiskit_ibm_runtime import SamplerV2
    sampler = SamplerV2(mode=backend)
    sampler.options.default_shots = args.shots
    sampler.options.twirling.enable_gates = False
    sampler.options.twirling.enable_measure = False
    sampler.options.dynamical_decoupling.enable = False
    sampler.options.execution.rep_delay = REP_DELAY_S

    job = sampler.run(isa)
    out["submitted"] = True
    out["job_id"] = job.job_id()
    out["session_id"] = getattr(job, "session_id", None)
    (RESULTS / "submission.json").write_text(json.dumps(out, indent=1, default=str),
                                             encoding="utf-8")
    print(f"\nSUBMITTED job_id={job.job_id()}  status={job.status()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
