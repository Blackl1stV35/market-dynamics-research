"""Turn one measured number into the scientific verdict.

Two exact calculations at 13 qubits, both consuming the 268 MB kernel buffer:

  1. GAP vs DEPOLARIZING FRACTION.  Noise on a symmetric proposal cannot bias
     Layden's chain -- only slow it.  In the global-depolarizing limit the noisy
     proposal is exactly  (1-lam) Q + lam/2^n, still symmetric, so the chain's
     spectral gap is an exact function of lam.  Computing gap(lam) once means the
     hardware run reduces to measuring a single scalar lam and reading off where
     it lands relative to the classical baselines.  The crossing points are
     pre-registered here, BEFORE any hardware data exists.

  2. STATIONARY BIAS FROM ASYMMETRIC READOUT.  The one channel that breaks
     correctness rather than speed.  Uses the real per-qubit prob_meas1_prep0 /
     prob_meas0_prep1 from the marrakesh snapshot.

Writes results/noise_curve.json.
"""

from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

import nq_exact as X
import nq_kernels as K
import nq_model as M
import nq_noise as NZ

RESULTS = Path(__file__).resolve().parent / "results"
LAMS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0]


def main(gamma: float, t: float):
    d = np.load(RESULTS / "target_model.npz")
    E, f, J = d["E"], d["f"], d["J"]
    rbm = M.RBM(W=d["W"], a=d["a"], b=d["b"])
    n = M.N_Q
    alpha = K.alpha_scale(f, J)
    dim = 1 << n

    base = json.loads((RESULTS / "scan_gamma_t.json").read_text())["baselines"]
    out = {"gamma": gamma, "t": t, "alpha": float(alpha), "baselines": base,
           "gap_vs_lambda": []}

    buf = np.empty((dim, dim), dtype=np.float32)
    Q0 = np.empty((dim, dim), dtype=np.float32)
    X.proposal_Q_frugal(E, n, gamma, t, alpha, out=Q0)

    # ---- exact escape rates, and the states that make the variational
    # bound  gap <= eps(s)/(1-pi(s))  tightest.  Those are the states the
    # hardware job should be run FROM: the bound holds for every s, so we are
    # free to pick the most informative one, and it is measurable with no
    # assumption about the noise channel.
    pi = np.exp(-(E - E.min())); pi /= pi.sum()
    Ef = E.astype(np.float32)
    eps = np.empty(dim, dtype=np.float64)
    for lo in range(0, dim, 512):
        # acceptance of i -> j is min(1, exp(-(E_j - E_i))) = exp(min(0, E_i-E_j));
        # row index i is the CURRENT state, column j the proposal.
        hi = min(lo + 512, dim)
        acc = np.exp(np.minimum(Ef[lo:hi, None] - Ef[None, :], 0.0))
        acc[np.arange(hi - lo), np.arange(lo, hi)] = 0.0
        eps[lo:hi] = (Q0[lo:hi] * acc).sum(axis=1)
    bound = eps / (1.0 - pi)
    top = np.argsort(bound)[:8]
    out["exact_escape_rate"] = {
        "min_gap_upper_bound": float(bound.min()),
        "argmin_states": [int(s) for s in top],
        "detail": [{"state": int(s), "pi": float(pi[s]), "E": float(E[s]),
                    "escape": float(eps[s]), "gap_upper_bound": float(bound[s]),
                    "self_return_Q_ss": float(Q0[s, s])} for s in top],
        "escape_at_gibbs_mode": float(eps[int(np.argmax(pi))]),
        "gibbs_mode_state": int(np.argmax(pi)),
    }
    print("tightest exact gap upper bound:", bound.min(),
          "at states", top[:4].tolist(), flush=True)

    for lam in LAMS:
        np.multiply(Q0, np.float32(1.0 - lam), out=buf)
        buf += np.float32(lam / dim)
        S = K._metropolis_symmetrised(buf, E)
        res = K.spectral_gap_dense(S)
        out["gap_vs_lambda"].append({"lam": lam, **res})
        print(f"  lam={lam:.2f} gap={res['gap']:.6f} tau={res['relaxation_steps']:9.1f}",
              flush=True)

    # crossing points, pre-registered
    lams = np.array([r["lam"] for r in out["gap_vs_lambda"]])
    gaps = np.array([r["gap"] for r in out["gap_vs_lambda"]])

    def cross(level):
        below = np.where(gaps < level)[0]
        if len(below) == 0:
            return None
        i = below[0]
        if i == 0:
            return 0.0
        x0, x1, y0, y1 = lams[i - 1], lams[i], gaps[i - 1], gaps[i]
        return float(x0 + (y0 - level) * (x1 - x0) / (y0 - y1))

    out["lambda_at_which_quantum_falls_below"] = {
        "block_gibbs_sweep": cross(base["block_gibbs_sweep"]["gap"]),
        "uniform_proposal": cross(base["uniform_proposal"]["gap"]),
        "single_spin_flip": cross(base["single_spin_flip"]["gap"]),
    }

    # ---- asymmetric readout -> stationary bias ---------------------------
    snap = NZ.load_snapshot()
    order = NZ.path_order(snap)
    a = NZ.readout_asymmetry(snap, order)
    # line position p carries Ising site given by the END of the swap network
    import nq_circuit as C
    _, perm = C.line_circuit(f, J, gamma, t, alpha, measure=True)
    p10 = np.zeros(n); p01 = np.zeros(n)
    for p_line, site in enumerate(perm):
        p10[site] = a["p10"][p_line]
        p01[site] = a["p01"][p_line]
    out["readout"] = {"p10_by_site": p10.tolist(), "p01_by_site": p01.tolist(),
                      "mean_p10": float(p10.mean()), "mean_p01": float(p01.mean())}

    # T1 is non-unital, so unlike depolarizing it ALSO breaks the symmetry of the
    # proposal, in the same direction as readout (both bias towards measuring 0).
    # Fold an effective amplitude-damping bit-flip over the scheduled circuit
    # duration into the same channel and re-run the bias calculation, so the
    # correctness question is answered for the real error budget rather than for
    # readout alone.
    dry = RESULTS / f"dryrun_g{gamma}_t{t}.json"
    T_circ = (json.loads(dry.read_text())["scheduled_duration_s"]
              if dry.is_file() else None)
    out["scheduled_duration_s"] = T_circ
    p01_eff = p01.copy()
    if T_circ:
        qp = snap["qubits"]
        for p_line, site in enumerate(perm):
            T1 = qp[str(order[p_line])]["T1_s"]
            damp = 1.0 - float(np.exp(-T_circ / T1))
            p01_eff[site] = p01[site] + (1.0 - p01[site]) * damp
        out["readout"]["p01_eff_with_T1_by_site"] = p01_eff.tolist()

    np.copyto(buf, Q0)
    K.readout_channel_apply(buf, n, p10, p01)
    out["stationary_bias_asymmetric_readout"] = K.stationary_bias(buf, E)
    if T_circ:
        np.copyto(buf, Q0)
        K.readout_channel_apply(buf, n, p10, p01_eff)
        out["stationary_bias_readout_plus_T1"] = K.stationary_bias(buf, E)
    del buf, Q0
    gc.collect()
    print(json.dumps(out["stationary_bias_asymmetric_readout"], indent=1))
    print(json.dumps(out["lambda_at_which_quantum_falls_below"], indent=1))
    (RESULTS / "noise_curve.json").write_text(json.dumps(out, indent=1),
                                              encoding="utf-8")


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]))
