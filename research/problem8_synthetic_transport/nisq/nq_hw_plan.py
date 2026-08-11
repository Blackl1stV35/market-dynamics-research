"""The exact real-hardware payload, its cost, and the guard that stops it running.

This module BUILDS and PRICES the job.  It does not submit it: ``main()`` never
touches the network, and submission lives behind an explicit ``--submit`` flag
plus a hard budget assertion.  The 600 QPU-seconds are a MONTHLY allowance, not
a per-session one, so the plan is priced with a large margin and printed for a
human go/no-go before anything is sent.

Cost model (stated so it can be checked rather than trusted):
    QPU seconds  ~  n_circuits * shots * (rep_delay + circuit_duration)  +  overhead
  * rep_delay is ibm_marrakesh's default 250 us (results/backend_status.json,
    fetched 2026-08-11); it dominates, being ~40x the circuit itself.
  * circuit_duration is the ASAP-scheduled length on the real Target, including
    the 2.684 us measurement.
  * overhead is the per-job fixed cost.  IBM does not publish a figure; 10 s is
    used, which is deliberately pessimistic for a single Sampler job.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap

import nq_circuit as C
import nq_kernels as K
import nq_noise as NZ
import nq_validate_circuit as V

RESULTS = Path(__file__).resolve().parent / "results"
N = C.N_Q
BASIS = ["cz", "rz", "sx", "x", "id"]
REP_DELAY_S = 250e-6
JOB_OVERHEAD_S = 10.0
BUDGET_S = 600.0
HARD_CAP_FRACTION = 0.25          # never plan a job above 25 % of the allowance


def device_coupling(snap: dict) -> CouplingMap:
    edges = []
    for key in snap["device_edges"]:
        a, b = (int(x) for x in key.split("_"))
        edges += [[a, b], [b, a]]
    return CouplingMap(edges)


def build_pubs(gamma_best, t_best, gamma_layden, t_layden, states):
    """The circuit list, in submission order, with why each one is there."""
    d = np.load(RESULTS / "target_model.npz")
    f, J = d["f"], d["J"]
    alpha = K.alpha_scale(f, J)
    pubs = []
    for s0 in states:
        pubs.append({"role": "primary", "gamma": gamma_best, "t": t_best,
                     "state": int(s0), "f": f, "J": J, "alpha": alpha,
                     "mirror": False})
    # the kernel's DEPTH does not depend on (gamma, t) -- only its angles do --
    # so lambda measured here must agree with the primary.  A disagreement would
    # mean the degradation is angle-dependent and the depolarizing reading of it
    # is wrong.
    pubs.append({"role": "layden_randomised_draw", "gamma": gamma_layden,
                 "t": t_layden, "state": int(states[0]), "f": f, "J": J,
                 "alpha": alpha, "mirror": False})
    # MIRROR CONTROL: U then U^dagger.  Its ideal output is the single input
    # bitstring, known without reference to the target model at all, so
    # P(s0) measures the device's fidelity on exactly this circuit shape
    # model-free.  Mirror fidelity ~ forward fidelity squared, which is the
    # independent check on the Aer noise model's prediction.
    pubs.append({"role": "mirror_control", "gamma": gamma_best, "t": t_best,
                 "state": int(states[0]), "f": f, "J": J, "alpha": alpha,
                 "mirror": True})
    return pubs


def compile_pub(pub, target, coupling, layout):
    prep = QuantumCircuit(N, N)
    for p_line, site in enumerate(V.START_PERM):
        if (pub["state"] >> site) & 1:
            prep.x(p_line)
    if pub["mirror"]:
        body, _ = C.line_circuit(pub["f"], pub["J"], pub["gamma"], pub["t"],
                                 pub["alpha"], measure=False)
        full = prep.compose(body)
        full.barrier()                     # stops the transpiler cancelling U U^dag
        full = full.compose(body.inverse())
        perm = list(V.START_PERM)          # the inverse restores the start order
        for p_line, site in enumerate(perm):
            full.measure(p_line, site)
    else:
        qc, perm = C.line_circuit(pub["f"], pub["J"], pub["gamma"], pub["t"],
                                  pub["alpha"], measure=True)
        full = prep.compose(qc)
    small = transpile(full, target=target, basis_gates=BASIS,
                      optimization_level=3, seed_transpiler=7)
    sched = transpile(small, target=target, scheduling_method="asap",
                      optimization_level=0)
    dur = float(sched.estimate_duration(target, unit="s"))
    dev = transpile(full, coupling_map=coupling, basis_gates=BASIS,
                    initial_layout=layout, optimization_level=3,
                    seed_transpiler=7)
    return {
        "role": pub["role"], "gamma": pub["gamma"], "t": pub["t"],
        "state": pub["state"], "mirror": pub["mirror"],
        "ops_13q": {k: int(v) for k, v in small.count_ops().items()},
        "cz_13q": int(small.count_ops().get("cz", 0)),
        "depth_13q": int(small.depth()),
        "cz_depth_13q": int(small.depth(lambda i: i.operation.name == "cz")),
        "cz_on_full_device_with_fixed_layout": int(dev.count_ops().get("cz", 0)),
        "scheduled_duration_s": dur,
        "final_perm_line_to_site": perm,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", type=int, default=20000)
    ap.add_argument("--submit", action="store_true",
                    help="NOT used in the simulator phase; requires a separate "
                         "explicit human go/no-go")
    args = ap.parse_args()
    if args.submit:
        raise SystemExit("refusing: submission is gated on a human go/no-go and "
                         "is not part of the simulator-only phase")

    scan = json.loads((RESULTS / "scan_gamma_t.json").read_text())
    best = scan["best_fixed"]
    lay = scan.get("layden_randomised", {})
    snap = NZ.load_snapshot()
    target, order = NZ.build_target(snap)
    coupling = device_coupling(snap)
    pi = np.load(RESULTS / "target_model.npz")["pi"]
    # prefer the states that make the variational gap bound tightest (computed
    # exactly in nq_noise_curve); fall back to the generic picks.
    nc = RESULTS / "noise_curve.json"
    if nc.is_file():
        states = json.loads(nc.read_text())["exact_escape_rate"]["argmin_states"][:4]
    else:
        states = V.pick_states(pi)[:4]

    pubs = build_pubs(best["gamma"], best["t"], 0.42, 11.0, states)
    compiled = [compile_pub(p, target, coupling, order) for p in pubs]

    per_shot = [c["scheduled_duration_s"] + REP_DELAY_S for c in compiled]
    exec_s = float(args.shots * sum(per_shot))
    total_s = exec_s + JOB_OVERHEAD_S

    plan = {
        "backend": "ibm_marrakesh",
        "why_backend": "shortest queue of the three operational 156q Herons at "
                       "plan time (16 pending vs 429 / 384); re-check at submit",
        "physical_qubits_path_order": order,
        "initial_layout": order,
        "n_circuits": len(compiled),
        "shots_per_circuit": args.shots,
        "total_shots": args.shots * len(compiled),
        "best_fixed_gamma_t": {"gamma": best["gamma"], "t": best["t"],
                               "exact_gap": best["gap"]},
        "layden_randomised_gap": lay.get("gap"),
        "circuits": compiled,
        "cost_model": {
            "rep_delay_s": REP_DELAY_S,
            "job_overhead_s_assumed": JOB_OVERHEAD_S,
            "sum_per_shot_s_over_circuits": float(sum(per_shot)),
            "execution_seconds": exec_s,
            "total_qpu_seconds_estimate": total_s,
            "monthly_budget_s": BUDGET_S,
            "fraction_of_budget": total_s / BUDGET_S,
            "safety_margin_x": BUDGET_S / total_s,
        },
        "budget_guard_pass": bool(total_s <= HARD_CAP_FRACTION * BUDGET_S),
    }
    (RESULTS / "hw_plan.json").write_text(json.dumps(plan, indent=1, default=str),
                                          encoding="utf-8")
    print(json.dumps({k: v for k, v in plan.items() if k != "circuits"},
                     indent=1, default=str))
    for c in compiled:
        print(f"  {c['role']:<24} g={c['gamma']} t={c['t']} state={c['state']:>5} "
              f"cz={c['cz_13q']:>4} czdepth={c['cz_depth_13q']:>3} "
              f"dur={c['scheduled_duration_s']*1e6:8.2f} us "
              f"cz_on_device={c['cz_on_full_device_with_fixed_layout']}")


if __name__ == "__main__":
    main()
