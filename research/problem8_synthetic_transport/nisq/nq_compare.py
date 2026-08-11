"""The three-way comparison: REAL HARDWARE vs exact-classical vs noiseless-sim
vs noise-model-predicted.  Consumes NO QPU time -- it reads results/hw_counts.npz.

Every circuit that was submitted is re-simulated here at the SAME shot count as
the hardware run, twice (noiseless -> the shot-noise floor; with the marrakesh
noise model -> the pre-registered prediction), so all four columns of every table
are computed the same way from the same estimators.

Pre-registered readouts (design sec 9.2):
  R1  escape rate  ->  gap <= eps(s0)/(1-pi(s0)).  PRIMARY, assumption-free.
  R2  depolarizing fraction by XEB and by MLE, at the primary (gamma,t) and at
      the Layden draw; their disagreement is the goodness-of-fit of the
      depolarizing picture.
  R3  mirror control P(s0): model-free device fidelity on this circuit shape.
  R4  measured per-CZ penalty -> extrapolation to the published K(64,30) RBM.

The escape-rate self-check that caught an inverted acceptance during the design
phase is re-run here on the hardware data, and aborts on failure.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from qiskit import transpile
from qiskit.circuit import Delay
from qiskit_aer import AerSimulator
from qiskit_aer.noise import RelaxationNoisePass

import nq_circuit as C
import nq_dryrun as DR
import nq_kernels as K
import nq_noise as NZ
import nq_submit as SUB

RESULTS = Path(__file__).resolve().parent / "results"
N = C.N_Q
D = 1 << N
BASIS = ["cz", "rz", "sx", "x", "id"]
BLOCK_GIBBS_GAP = None          # read from scan_gamma_t.json


def sim_pair(full, line_target, noise, shots, seed=909):
    """Noiseless and noisy Aer histograms of the SAME transpiled payload."""
    small = transpile(full, target=line_target, basis_gates=BASIS,
                      optimization_level=3, seed_transpiler=7)
    sched = transpile(small, target=line_target, scheduling_method="asap",
                      optimization_level=0)
    relax = RelaxationNoisePass(
        t1s=[line_target.qubit_properties[q].t1 for q in range(N)],
        t2s=[line_target.qubit_properties[q].t2 for q in range(N)],
        dt=line_target.dt, op_types=Delay)
    sched = relax(sched)
    clean = AerSimulator(method="statevector")
    noisy = AerSimulator(method="statevector", noise_model=noise)
    cc = clean.run(small, shots=shots, seed_simulator=seed).result().get_counts()
    cn = noisy.run(sched, shots=shots, seed_simulator=seed + 1).result().get_counts()
    return DR_vec(cc), DR_vec(cn), small


def DR_vec(counts):
    v = np.zeros(D)
    for k, c in counts.items():
        v[int(str(k).replace(" ", ""), 2)] += c
    return v


def block(q, E, s0, pi_s0, vec, shots):
    """All estimators for one histogram against ideal column q."""
    lam_x, se_x = DR.lam_xeb(q, vec)
    lam_m = DR.lam_mle(q, vec)
    eps, var = DR.escape_rate(E, s0, vec / shots)
    denom = 1.0 - pi_s0
    se = float(np.sqrt(var / shots))
    return {"tvd": DR.tvd(vec / shots, q), "fidelity": DR.fidelity(vec / shots, q),
            "lam_xeb": lam_x, "lam_xeb_se": se_x, "lam_mle": lam_m,
            "lam_xeb_minus_mle": lam_x - lam_m,
            "p_self_return": float(vec[s0] / shots),
            "escape_rate": eps, "escape_rate_se": se,
            "gap_upper_bound": eps / denom, "gap_upper_bound_se": se / denom}


def main() -> int:
    d = np.load(RESULTS / "target_model.npz")
    f, J, E, pi = d["f"], d["J"], d["E"], d["pi"]
    alpha = K.alpha_scale(f, J)
    scan = json.loads((RESULTS / "scan_gamma_t.json").read_text())
    gibbs = float(scan["baselines"]["block_gibbs_sweep"]["gap"])
    unif = float(scan["baselines"]["uniform_proposal"]["gap"])
    qgap = float(scan["best_fixed"]["gap"])

    hw = np.load(RESULTS / "hw_counts.npz")
    job = json.loads((RESULTS / "hw_job.json").read_text())
    shots = int(job["shots_per_circuit"])
    snap = NZ.load_snapshot(SUB.SNAP)
    line_target, order = NZ.build_target(snap)
    noise = NZ.build_noise_model(snap, order, line_target)

    self_check = DR._sanity_escape(E, pi)
    if not self_check["PASS"]:
        raise SystemExit("escape-rate self-check FAILED on the hardware analysis: "
                         + json.dumps(self_check))

    rows, mirror = [], None
    for spec in job["per_circuit"]:
        s0 = spec["state"]
        full = SUB.build_full(spec, f, J, alpha)
        v_hw = hw[spec["tag"]].astype(float)
        v_cl, v_nz, small = sim_pair(full, line_target, noise, shots)

        if spec["mirror"]:
            q = np.zeros(D); q[s0] = 1.0
            ro = np.array([snap["qubits"][str(p)]["readout_error"] for p in order])
            gate_only = float(v_hw[s0] / shots) / float(np.prod(1.0 - ro))
            n_cz = int(small.count_ops().get("cz", 0))
            mirror = {
                "n_cz": n_cz,
                "hw_p_self_return": float(v_hw[s0] / shots),
                "noiseless_sim_p_self_return": float(v_cl[s0] / shots),
                "noisy_sim_p_self_return": float(v_nz[s0] / shots),
                "hw_lam_mirror": float((1 - v_hw[s0] / shots) / (1 - 1 / D)),
                "noisy_sim_lam_mirror": float((1 - v_nz[s0] / shots) / (1 - 1 / D)),
                "hw_implied_forward_fidelity": float(np.sqrt(v_hw[s0] / shots)),
                "noisy_sim_implied_forward_fidelity": float(np.sqrt(v_nz[s0] / shots)),
                "readout_survival_13q": float(np.prod(1.0 - ro)),
                "hw_gate_only_survival": gate_only,
                "hw_effective_per_cz_infidelity": float(1 - gate_only ** (1.0 / n_cz)),
                "calibrated_mean_cz_error": float(np.mean(
                    [snap["edges"][k]["error"] for k in snap["edges"]])),
            }
            mirror["measured_over_calibrated_penalty"] = (
                mirror["hw_effective_per_cz_infidelity"]
                / mirror["calibrated_mean_cz_error"])
            rows.append({"role": spec["role"], "state": s0, "gamma": spec["gamma"],
                         "t": spec["t"], "mirror": True, "mirror_stats": mirror})
            continue

        q = C.exact_column(f, J, spec["gamma"], spec["t"], alpha, s0)
        eps_ex, _ = DR.escape_rate(E, s0, q)
        rows.append({
            "role": spec["role"], "state": s0, "gamma": spec["gamma"],
            "t": spec["t"], "mirror": False, "pi": float(pi[s0]),
            "exact_escape_rate": eps_ex,
            "exact_gap_upper_bound": eps_ex / (1 - float(pi[s0])),
            "hardware": block(q, E, s0, float(pi[s0]), v_hw, shots),
            "noiseless_sim": block(q, E, s0, float(pi[s0]), v_cl, shots),
            "noisy_sim_predicted": block(q, E, s0, float(pi[s0]), v_nz, shots),
        })
        r = rows[-1]
        print(f"{spec['role']:<24} s={s0:<5} "
              f"bound: exact={r['exact_gap_upper_bound']:.6f}  "
              f"noiseless={r['noiseless_sim']['gap_upper_bound']:.6f}  "
              f"predicted={r['noisy_sim_predicted']['gap_upper_bound']:.6f}  "
              f"HW={r['hardware']['gap_upper_bound']:.6f}"
              f" +/- {r['hardware']['gap_upper_bound_se']:.6f}", flush=True)

    prim = [r for r in rows if r["role"] == "primary"]
    best = min(prim, key=lambda r: r["hardware"]["gap_upper_bound"])
    hb, hs = best["hardware"]["gap_upper_bound"], best["hardware"]["gap_upper_bound_se"]

    # R4: extrapolation using the MEASURED penalty rather than the calibrated one
    per_cz = mirror["hw_effective_per_cz_infidelity"]
    k9_4_cz, k64_30_cz = 106, 3 * 64 * 30
    r4 = {"measured_per_cz_infidelity": per_cz,
          "K(9,4)_cz": k9_4_cz, "K(64,30)_blocks": 64 * 30, "K(64,30)_cz": k64_30_cz,
          "survival_K(9,4)_measured": float((1 - per_cz) ** k9_4_cz),
          "survival_K(64,30)_measured": float((1 - per_cz) ** k64_30_cz),
          "survival_K(64,30)_calibrated_only": float(
              (1 - mirror["calibrated_mean_cz_error"]) ** k64_30_cz)}

    summary = {
        "job_id": job["job_id"], "backend": job["backend"],
        "shots_per_circuit": shots, "n_circuits": len(job["per_circuit"]),
        "escape_rate_self_check": self_check,
        "classical_baselines": {"block_gibbs_sweep": gibbs,
                                "uniform_proposal": unif,
                                "quantum_noiseless_exact_gap": qgap,
                                "layden_randomised_mixture":
                                    float(scan["layden_randomised"]["gap"])},
        "R1_primary": {
            "tightest_state": best["state"],
            "hardware_gap_upper_bound": hb,
            "hardware_gap_upper_bound_se": hs,
            "exact_gap_upper_bound": best["exact_gap_upper_bound"],
            "noiseless_sim": best["noiseless_sim"]["gap_upper_bound"],
            "noisy_sim_predicted": best["noisy_sim_predicted"]["gap_upper_bound"],
            "prediction_error_hw_minus_predicted":
                hb - best["noisy_sim_predicted"]["gap_upper_bound"],
            "sigma_below_block_gibbs": (gibbs - hb) / hs,
            "hardware_bound_below_block_gibbs": bool(hb < gibbs),
            "hardware_relaxation_steps": float(1.0 / hb),
            "block_gibbs_relaxation_steps": float(1.0 / gibbs),
        },
        "R2_depolarizing": {
            "hw_lam_xeb_primary_mean": float(np.mean(
                [r["hardware"]["lam_xeb"] for r in prim])),
            "hw_lam_mle_primary_mean": float(np.mean(
                [r["hardware"]["lam_mle"] for r in prim])),
            "predicted_lam_xeb_primary_mean": float(np.mean(
                [r["noisy_sim_predicted"]["lam_xeb"] for r in prim])),
            "predicted_lam_mle_primary_mean": float(np.mean(
                [r["noisy_sim_predicted"]["lam_mle"] for r in prim])),
            "hw_lam_xeb_layden": [r["hardware"]["lam_xeb"] for r in rows
                                  if r["role"] == "layden_randomised_draw"][0],
            "hw_lam_mle_layden": [r["hardware"]["lam_mle"] for r in rows
                                  if r["role"] == "layden_randomised_draw"][0],
            "max_abs_xeb_minus_mle_hw": float(np.max(
                [abs(r["hardware"]["lam_xeb_minus_mle"]) for r in rows
                 if not r["mirror"]])),
        },
        "R3_mirror_control": mirror,
        "R4_extrapolation": r4,
        "per_circuit": rows,
    }
    (RESULTS / "hw_comparison.json").write_text(
        json.dumps(summary, indent=1, default=str), encoding="utf-8")
    print("\n" + json.dumps({k: v for k, v in summary.items()
                             if k != "per_circuit"}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
