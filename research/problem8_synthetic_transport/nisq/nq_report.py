"""Emit the markdown tables for notes/.../nisq_validation_design.md.

Every number in the design document is produced here from the result JSONs, so
none of them is hand-transcribed.
"""

from __future__ import annotations

import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"


def j(name):
    p = RESULTS / name
    return json.loads(p.read_text()) if p.is_file() else None


def main():
    scan = j("scan_gamma_t.json")
    ver = j("verify_model.json")
    tm = j("target_model.json")
    best = scan["best_fixed"]
    g, t = best["gamma"], best["t"]
    val = j(f"validate_circuit_g{g}_t{t}.json")
    dry = j(f"dryrun_g{g}_t{t}.json")
    nc = j("noise_curve.json")
    plan = j("hw_plan.json")
    st = j("backend_status.json")

    print("### TABLE: ground truth\n")
    print("| check | value |\n|---|---|")
    for k in ("energy_shift_ptp", "tv_binary_vs_ising_gibbs",
              "tv_stored_pi_vs_recomputed", "max_abs_err_f", "max_abs_err_J",
              "logZ_abs_err", "tv_visible_marginal_vs_analytic",
              "entropy_nats", "max_prob", "support_99pct_states",
              "ALL_CHECKS_PASS"):
        print(f"| `{k}` | {ver[k]} |")
    print(f"| `nll_nats_per_sample` | {tm['nll_nats_per_sample']:.6f} |")
    print(f"| `nll_uniform_baseline` | {tm['nll_uniform_baseline']:.6f} |")

    print("\n### TABLE: circuit gate (noiseless vs exact)\n")
    print(f"operating point gamma={g} t={t}\n")
    print("| comparison | max TV | min classical fidelity |\n|---|---|---|")
    for key, lab in (("B_logical_circuit_vs_exact", "all-to-all circuit"),
                     ("C_line_swapnetwork_vs_exact", "line swap network"),
                     ("D_transpiled_line_vs_exact", "transpiled to CZ/SX/RZ"),
                     ("E_shot_sampled_vs_exact", "8192-shot sample (floor)")):
        r = val[key]
        print(f"| {lab} | {r['tvd_max']:.3e} | {r['fidelity_min']:.12f} |")
    print("\ngate counts:", json.dumps(val["gate_counts"]))

    print("\n### TABLE: spectral gaps\n")
    print("| sampler | gap | relaxation steps |\n|---|---|---|")
    order = [("block_gibbs_sweep", "block Gibbs sweep (what RBM training uses)"),
             ("uniform_proposal", "uniform-proposal independence Metropolis"),
             ("single_spin_flip", "single-spin-flip Metropolis")]
    for k, lab in order:
        b = scan["baselines"][k]
        print(f"| {lab} | {b['gap']:.6f} | {b['relaxation_steps']:.1f} |")
    print(f"| **quantum, best (gamma={g}, t={t}), steel-manned** | "
          f"**{best['gap']:.6f}** | **{best['relaxation_steps']:.1f}** |")
    lay = scan.get("layden_randomised")
    if lay:
        print(f"| quantum, Layden randomised mixture ({lay['n_draws']} draws, "
              f"gamma in {lay['gamma_range']}, t in {lay['t_range']}) | "
              f"{lay['gap']:.6f} | {lay['relaxation_steps']:.1f} |")

    print("\ntop grid points:\n")
    print("| gamma | t | gamma*t | gap |\n|---|---|---|---|")
    for r in sorted(scan["grid"], key=lambda r: -r["gap"])[:8]:
        print(f"| {r['gamma']} | {r['t']} | {r['gamma']*r['t']:.2f} | {r['gap']:.5f} |")

    if dry:
        print("\n### TABLE: noisy dry run\n")
        print(json.dumps({k: dry[k] for k in
                          ("counts", "depth", "cz_depth", "scheduled_duration_s",
                           "physical_line_order", "readout_asymmetry",
                           "shots_per_state")}, indent=1))
        print("\n| state | pi | noiseless TV (floor) | noisy TV | noisy fidelity | "
              "lam_XEB | lam_MLE | exact gap bound | measured gap bound |")
        print("|---|---|---|---|---|---|---|---|---|")
        for r in dry["per_state"]:
            n_, c_ = r["noisy"], r["noiseless"]
            print(f"| {r['state']} | {r['pi']:.2e} | {c_['tvd']:.4f} | "
                  f"{n_['tvd']:.4f} | {n_['fidelity']:.4f} | "
                  f"{n_['lam_xeb']:.4f}+-{n_['lam_xeb_se']:.4f} | "
                  f"{n_['lam_mle']:.4f} | {r['exact_gap_upper_bound']:.5f} | "
                  f"{n_['gap_upper_bound']:.5f}+-{n_['gap_upper_bound_se']:.5f} |")
        print("\nsummary:", json.dumps(dry["summary"], indent=1))

    if nc:
        print("\n### TABLE: gap vs depolarizing fraction\n")
        print("| lambda | gap | relaxation steps |\n|---|---|---|")
        for r in nc["gap_vs_lambda"]:
            print(f"| {r['lam']} | {r['gap']:.6f} | {r['relaxation_steps']:.1f} |")
        print("\ncrossings:", json.dumps(nc["lambda_at_which_quantum_falls_below"]))
        print("exact escape:", json.dumps(nc["exact_escape_rate"], indent=1))
        print("stationary bias (readout only):",
              json.dumps(nc["stationary_bias_asymmetric_readout"]))
        if "stationary_bias_readout_plus_T1" in nc:
            print("stationary bias (readout + T1):",
                  json.dumps(nc["stationary_bias_readout_plus_T1"]))

    if plan:
        print("\n### TABLE: hardware plan\n")
        print(json.dumps({k: v for k, v in plan.items() if k != "circuits"}, indent=1))
        print("\n| role | gamma | t | state | CZ | CZ depth | duration |")
        print("|---|---|---|---|---|---|---|")
        for c in plan["circuits"]:
            print(f"| {c['role']} | {c['gamma']} | {c['t']} | {c['state']} | "
                  f"{c['cz_13q']} | {c['cz_depth_13q']} | "
                  f"{c['scheduled_duration_s']*1e6:.2f} us |")
    print("\n### TABLE: error budget and the 94-unit extrapolation\n")
    snap = j("backend_snapshot_ibm_marrakesh.json")
    errs = [v["error"] for v in snap["edges"].values()]
    e2 = sum(errs) / len(errs)
    sx = [v["sx_error"] for v in snap["qubits"].values()]
    ro = [v["readout_error"] for v in snap["qubits"].values()]
    t1 = sorted(v["T1_s"] for v in snap["qubits"].values())
    t2 = sorted(v["T2_s"] for v in snap["qubits"].values())
    ncz13 = val["gate_counts"]["line_transpiled"]["cz"]
    nsx13 = val["gate_counts"]["line_transpiled"]["sx"]
    # published finance RBM: Kondratyev-Schwarz 64 visible + 30 hidden
    nv94, nh94 = 64, 30
    blocks94 = nv94 * nh94
    ncz94 = 3 * blocks94
    layers94 = nv94 + nh94 - 1
    dur94 = layers94 * 3 * snap["edges"][next(iter(snap["edges"]))]["duration_s"]
    print("| quantity | value |\n|---|---|")
    print(f"| chosen-subgraph mean CZ error | {e2:.5f} |")
    print(f"| device median CZ error | {snap['device_median']['two_qubit_error']:.5f} |")
    print(f"| mean SX error | {sum(sx)/len(sx):.6f} |")
    print(f"| mean readout error | {sum(ro)/len(ro):.5f} |")
    print(f"| T1 min / median (us) | {t1[0]*1e6:.1f} / {t1[len(t1)//2]*1e6:.1f} |")
    print(f"| T2 min / median (us) | {t2[0]*1e6:.1f} / {t2[len(t2)//2]*1e6:.1f} |")
    print(f"| this experiment: CZ count | {ncz13} |")
    print(f"| this experiment: CZ-only survival (1-e)^n | {(1-e2)**ncz13:.4f} |")
    print(f"| this experiment: SX-only survival | "
          f"{(1-sum(sx)/len(sx))**nsx13:.4f} |")
    print(f"| this experiment: readout-only survival | "
          f"{(1-sum(ro)/len(ro))**13:.4f} |")
    print(f"| K(64,30) published finance RBM: fused 2q blocks | {blocks94} |")
    print(f"| K(64,30): CZ count (3 per block, line swap network) | {ncz94} |")
    print(f"| K(64,30): CZ-only survival at the same error rate | "
          f"{(1-e2)**ncz94:.3e} |")
    print(f"| K(64,30): CZ-layer duration lower bound | {dur94*1e6:.1f} us "
          f"(vs T2 median {t2[len(t2)//2]*1e6:.1f} us) |")

    if st:
        print("\n### backend status\n", json.dumps(
            {k: {kk: v[kk] for kk in ("pending_jobs", "num_qubits", "status_msg")}
             for k, v in st["backends"].items()}, indent=1),
            "\nfetched", st["fetched_utc"])


if __name__ == "__main__":
    main()
