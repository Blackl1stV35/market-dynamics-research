"""Steel-manned (gamma, t) scan + classical baselines, memory-frugally.

Same science as nq_scan.py -- give the quantum kernel its best configuration,
chosen with exact knowledge of the target, an advantage no honest comparison
would grant it, and see whether it still loses.  The differences are engineering
only: the kernel is built column-block-wise (nq_exact) into ONE reused 268 MB
buffer, and the whole run streams to results/scan_gamma_t.json incrementally so
a crash costs one grid point rather than the run.

Precision note: the kernel and the symmetrised chain are held in float32, so
eigenvalues are trustworthy to ~1e-5 and gaps below ~1e-4 should be read as
"indistinguishable from zero", not as their printed value.  Every gap that
matters here is >= 1e-3.
"""

from __future__ import annotations

import gc
import json
import time
from pathlib import Path

import numpy as np

import nq_exact as X
import nq_kernels as K
import nq_model as M

RESULTS = Path(__file__).resolve().parent / "results"
OUT = RESULTS / "scan_gamma_t.json"

GAMMAS = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
TS = [1.0, 2.0, 3.0, 5.0, 8.0, 13.0]
LAYDEN_G = (0.25, 0.6)
LAYDEN_T = (2.0, 20.0)


def main(n_layden: int = 16):
    d = np.load(RESULTS / "target_model.npz")
    E, f, J = d["E"], d["f"], d["J"]
    rbm = M.RBM(W=d["W"], a=d["a"], b=d["b"])
    n = M.N_Q
    alpha = K.alpha_scale(f, J)

    # resume: a crash or a kill costs one grid point, not the run
    out = {"alpha": float(alpha), "n_qubits": n, "grid": [], "baselines": {}}
    if OUT.is_file():
        try:
            prev = json.loads(OUT.read_text())
            if prev.get("n_qubits") == n:
                out = prev
                print(f"resuming with {len(out['grid'])} grid points already done",
                      flush=True)
        except Exception:
            pass
    done = {(r["gamma"], r["t"]) for r in out["grid"]}

    if "block_gibbs_sweep" not in out["baselines"]:
        out["baselines"]["block_gibbs_sweep"] = K.block_gibbs_gap(rbm)
        out["baselines"]["single_spin_flip"] = K.local_flip_chain_gap(E, n)
    print("block gibbs / local flip done", flush=True)

    buf = np.empty((1 << n, 1 << n), dtype=np.float32)

    def gap_from(Q):
        S = K._metropolis_symmetrised(Q, E)
        return K.spectral_gap_dense(S)

    if "uniform_proposal" not in out["baselines"]:
        buf.fill(np.float32(1.0 / (1 << n)))
        out["baselines"]["uniform_proposal"] = gap_from(buf)
    print("baselines:", json.dumps(out["baselines"], indent=1), flush=True)
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")

    best = out.get("best_fixed")
    for g in GAMMAS:
        for t in TS:
            if (g, t) in done:
                continue
            t0 = time.time()
            X.proposal_Q_frugal(E, n, g, t, alpha, out=buf)
            res = gap_from(buf)
            rec = {"gamma": g, "t": t, **res, "sec": round(time.time() - t0, 1)}
            out["grid"].append(rec)
            if best is None or res["gap"] > best["gap"]:
                best = rec
            print(f"  gamma={g:.2f} t={t:5.1f} gap={res['gap']:.5f} "
                  f"tau={res['relaxation_steps']:9.1f} ({rec['sec']:.0f}s)", flush=True)
            out["best_fixed"] = best
            OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")

    # Layden's ACTUAL algorithm: (gamma, t) redrawn every step, so the effective
    # kernel is the mixture, not any single pair.
    rng = np.random.default_rng(0)
    pairs = [(float(rng.uniform(*LAYDEN_G)), float(rng.uniform(*LAYDEN_T)))
             for _ in range(n_layden)]
    acc = np.zeros((1 << n, 1 << n), dtype=np.float32)
    for (g, t) in pairs:
        X.proposal_Q_frugal(E, n, g, t, alpha, out=buf)
        acc += buf
    del buf
    gc.collect()
    acc *= np.float32(1.0 / len(pairs))
    out["layden_randomised"] = {"n_draws": len(pairs), "gamma_range": list(LAYDEN_G),
                                "t_range": list(LAYDEN_T), **gap_from(acc)}
    del acc
    gc.collect()
    print("layden randomised:", json.dumps(out["layden_randomised"], indent=1),
          flush=True)
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("best fixed:", json.dumps(best, indent=1))


if __name__ == "__main__":
    main()
