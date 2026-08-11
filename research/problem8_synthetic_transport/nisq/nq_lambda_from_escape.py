"""A third, independent reading of how depolarized the hardware run was.

Consumes no QPU time; reads results/hw_counts.npz only.

The escape-rate bound is LINEAR in the proposal distribution, so under the
global-depolarizing model  Q_noisy = (1-lam) Q + lam/2^n  the bound must satisfy

    bound(lam)  =  (1-lam) * bound_exact  +  lam * bound_uniform ,

where ``bound_uniform`` is the fully-depolarized (lam = 1) limit -- i.e. exactly
the uniform-proposal independence sampler.  Inverting this gives a lam estimated
from the PRIMARY observable rather than from the collision statistics that XEB
and MLE use, and it comes with a free falsification test of the depolarizing
model itself: a measured bound outside [bound_uniform, bound_exact] cannot be
produced by ANY depolarizing fraction.

Writes results/hw_lambda_from_escape.json and folds the result into
results/hw_comparison.json under "R2b_lambda_from_escape_rate".
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import nq_circuit as C
import nq_dryrun as DR
import nq_kernels as K

RESULTS = Path(__file__).resolve().parent / "results"


def independent_bound(f, J, pi, counts: np.ndarray, s0: int, shots: int) -> float:
    """Re-derive gap <= eps/(1-pi) sharing NO code with nq_dryrun / nq_kernels.

    Energies are rebuilt from (f, J) by an explicit loop and the acceptance is
    evaluated one outcome at a time with math.exp.  The design phase already lost
    one estimator to an inverted acceptance sign; the headline hardware number is
    worth deriving twice by hand-disjoint routes.
    """
    import math
    n = f.size
    tot = 0.0
    for k in np.nonzero(counts)[0]:
        k = int(k)
        if k == s0:
            continue
        s_k = np.array([2 * ((k >> i) & 1) - 1 for i in range(n)], dtype=float)
        s_0 = np.array([2 * ((s0 >> i) & 1) - 1 for i in range(n)], dtype=float)
        e_k = -(s_k @ f) - 0.5 * (s_k @ J @ s_k)
        e_0 = -(s_0 @ f) - 0.5 * (s_0 @ J @ s_0)
        tot += float(counts[k]) * min(1.0, math.exp(-(e_k - e_0)))
    return (tot / shots) / (1.0 - float(pi[s0]))


def main() -> int:
    d = np.load(RESULTS / "target_model.npz")
    f, J, E, pi = d["f"], d["J"], d["E"], d["pi"]
    alpha = K.alpha_scale(f, J)
    job = json.loads((RESULTS / "hw_job.json").read_text())
    hw = np.load(RESULTS / "hw_counts.npz")
    shots = int(job["shots_per_circuit"])
    D = E.size
    u = np.full(D, 1.0 / D)

    weight = np.array([bin(k).count("1") for k in range(D)], dtype=float)

    rows = []
    for spec in job["per_circuit"]:
        if spec["mirror"]:
            continue
        s0 = spec["state"]
        den = 1.0 - float(pi[s0])
        q = C.exact_column(f, J, spec["gamma"], spec["t"], alpha, s0)
        b_ex = DR.escape_rate(E, s0, q)[0] / den
        b_un = DR.escape_rate(E, s0, u)[0] / den
        p_hw = hw[spec["tag"]].astype(float) / shots
        eps, var = DR.escape_rate(E, s0, p_hw)
        b_hw, se = eps / den, float(np.sqrt(var / shots)) / den
        lam = (b_ex - b_hw) / (b_ex - b_un)
        # DIRECTIONAL bias signature.  T1 relaxation and the readout asymmetry
        # (mean p(0|1) = 0.0095 vs p(1|0) = 0.0037) both push measured bits
        # towards 0, so the mean Hamming weight of the hardware sample must come
        # out BELOW the ideal one.  A depolarizing channel would not do this --
        # it moves mass towards weight n/2 from both sides.  This is the sec 7.2
        # correctness-breaking bias, measured rather than modelled.
        w_id, w_hw = float((q * weight).sum()), float((p_hw * weight).sum())
        rows.append({
            "role": spec["role"], "state": s0,
            "gamma": spec["gamma"], "t": spec["t"],
            "bound_exact_lam0": b_ex, "bound_uniform_lam1": b_un,
            "bound_hardware": b_hw, "bound_hardware_se": se,
            "lam_from_escape_rate": float(lam),
            "lam_se": float(se / abs(b_ex - b_un)),
            "inside_depolarizing_reachable_range": bool(
                min(b_ex, b_un) <= b_hw <= max(b_ex, b_un)),
            "mean_hamming_weight_ideal": w_id,
            "mean_hamming_weight_hardware": w_hw,
            "mean_hamming_weight_shift": w_hw - w_id,
            "mean_energy_ideal": float((q * E).sum()),
            "mean_energy_hardware": float((p_hw * E).sum()),
        })
        b_ind = independent_bound(f, J, pi, hw[spec["tag"]], s0, shots)
        rows[-1]["bound_hardware_independent_rederivation"] = b_ind
        rows[-1]["independent_abs_diff"] = abs(b_ind - b_hw)
        if abs(b_ind - b_hw) > 1e-9:
            raise SystemExit(f"independent re-derivation disagrees at s={s0}: "
                             f"{b_ind} vs {b_hw}")
        print(f"{spec['role']:<24} s={s0:<5} exact={b_ex:.6f} uniform_limit={b_un:.6f} "
              f"HW={b_hw:.6f}+/-{se:.6f}  lam_escape={lam:6.3f}  "
              f"{'in range' if rows[-1]['inside_depolarizing_reachable_range'] else 'OUT OF RANGE'}")

    prim = [r for r in rows if r["role"] == "primary"]
    out = {"note": "lam inferred by inverting the linearity of the escape-rate "
                   "bound in the proposal distribution",
           "primary_lam_mean": float(np.mean([r["lam_from_escape_rate"] for r in prim])),
           "primary_lam_sd": float(np.std([r["lam_from_escape_rate"] for r in prim], ddof=1)),
           "all_primary_inside_range": bool(all(
               r["inside_depolarizing_reachable_range"] for r in prim)),
           "primary_mean_hamming_weight_shift": float(np.mean(
               [r["mean_hamming_weight_shift"] for r in prim])),
           "hamming_shift_negative_on_all_primary": bool(all(
               r["mean_hamming_weight_shift"] < 0 for r in prim)),
           "per_circuit": rows}
    (RESULTS / "hw_lambda_from_escape.json").write_text(
        json.dumps(out, indent=1), encoding="utf-8")

    cmp_path = RESULTS / "hw_comparison.json"
    if cmp_path.is_file():
        c = json.loads(cmp_path.read_text())
        c["R2b_lambda_from_escape_rate"] = out
        cmp_path.write_text(json.dumps(c, indent=1, default=str), encoding="utf-8")
        print("\nfolded into hw_comparison.json")
    print(json.dumps({k: v for k, v in out.items() if k != "per_circuit"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
