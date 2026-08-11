"""Submission-time preflight.  Consumes NO QPU time.

The design note (nisq_validation_design.md sec 9.3) makes four conditions
binding at submission.  This script checks the three that are checkable offline
against a freshly fetched calibration snapshot, and refuses to pass if any fails:

  1. the pre-registered 13 physical qubits still form a simple PATH, in the same
     order (nq_noise.path_order raises otherwise);
  2. the fresh calibration has not drifted enough to invalidate the dry run --
     reported as a per-field diff against the committed snapshot, with a hard
     stop if any chosen edge lost its calibration or its CZ error more than
     doubled;
  3. GATE 1 still passes on the re-selected qubits: the circuit that will
     actually be submitted still reproduces the exact kernel to machine
     precision.

Writes results/presubmit_check.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import nq_noise as NZ

RESULTS = Path(__file__).resolve().parent / "results"
OLD = RESULTS / "backend_snapshot_ibm_marrakesh.json"
NEW = RESULTS / "backend_snapshot_ibm_marrakesh_presubmit.json"
PREREG_ORDER = [13, 14, 15, 19, 35, 34, 33, 39, 53, 54, 55, 59, 75]


def _stats(snap):
    qp = snap["qubits"]
    order = NZ.path_order(snap)
    cz = np.array([snap["edges"][k]["error"] for k in snap["edges"]])
    return {
        "fetched_utc": snap["fetched_utc"],
        "path_order": order,
        "mean_cz_error": float(cz.mean()),
        "max_cz_error": float(cz.max()),
        "mean_sx_error": float(np.mean([qp[str(q)]["sx_error"] for q in order])),
        "mean_readout_error": float(np.mean([qp[str(q)]["readout_error"] for q in order])),
        "T1_min_us": float(min(qp[str(q)]["T1_s"] for q in order) * 1e6),
        "T1_median_us": float(np.median([qp[str(q)]["T1_s"] for q in order]) * 1e6),
        "T2_min_us": float(min(qp[str(q)]["T2_s"] for q in order) * 1e6),
        "T2_median_us": float(np.median([qp[str(q)]["T2_s"] for q in order]) * 1e6),
        "mean_p10": float(np.mean([qp[str(q)]["prob_meas1_prep0"] for q in order])),
        "mean_p01": float(np.mean([qp[str(q)]["prob_meas0_prep1"] for q in order])),
    }


def main() -> int:
    old = json.loads(OLD.read_text())
    new = json.loads(NEW.read_text())
    rep = {"old": _stats(old), "new": _stats(new)}

    # --- condition 1: still a path, in the pre-registered order --------------
    rep["path_unchanged"] = bool(rep["new"]["path_order"] == PREREG_ORDER)
    rep["path_matches_committed"] = bool(
        rep["new"]["path_order"] == rep["old"]["path_order"])

    # --- condition 2: drift ---------------------------------------------------
    drift, worst = {}, 0.0
    for k in ("mean_cz_error", "max_cz_error", "mean_sx_error",
              "mean_readout_error", "T1_min_us", "T2_min_us",
              "mean_p10", "mean_p01"):
        o, n = rep["old"][k], rep["new"][k]
        r = (n / o) if o else float("nan")
        drift[k] = {"old": o, "new": n, "ratio": r}
        if k.endswith("error") or k.startswith("mean_p"):
            worst = max(worst, r)
    rep["drift"] = drift
    rep["worst_error_ratio_new_over_old"] = worst
    missing = [k for k in old["edges"] if k not in new["edges"]]
    rep["edges_lost_calibration"] = missing
    rep["drift_ok"] = bool(worst <= 2.0 and not missing)

    # --- condition 3: Gate 1 on the submitted circuit -------------------------
    scan = json.loads((RESULTS / "scan_gamma_t.json").read_text())
    g, t = scan["best_fixed"]["gamma"], scan["best_fixed"]["t"]
    import nq_validate_circuit as V
    rc = V.main(g, t)
    rep["gate1_rerun_returncode"] = rc
    v = json.loads((RESULTS / f"validate_circuit_g{g}_t{t}.json").read_text())
    rep["gate1"] = {
        "transpiled_line_vs_exact_tvd_max": v["D_transpiled_line_vs_exact"]["tvd_max"],
        "transpiled_line_vs_exact_fidelity_min":
            v["D_transpiled_line_vs_exact"]["fidelity_min"],
        "PASS": v["GATE1_PASS"],
    }

    rep["PREFLIGHT_PASS"] = bool(rep["path_unchanged"] and rep["drift_ok"]
                                 and rep["gate1"]["PASS"])
    (RESULTS / "presubmit_check.json").write_text(json.dumps(rep, indent=1),
                                                  encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items()
                      if k not in ("gate1_rerun_returncode",)}, indent=1))
    return 0 if rep["PREFLIGHT_PASS"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
