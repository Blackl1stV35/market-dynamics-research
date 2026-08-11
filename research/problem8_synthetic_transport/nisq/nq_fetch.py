"""Retrieve the hardware job and persist its RAW counts.  Consumes no extra QPU time.

Saves two things and nothing derived:
  * results/hw_counts.npz   -- one length-2^13 integer histogram per circuit,
    indexed by ISING SITE (the circuit measures qubit q into clbit = site, so
    the counts key already is the state index).  Raw shots are stored so that
    changing an ESTIMATOR later never costs a re-run -- which on hardware would
    cost QPU seconds.
  * results/hw_job.json     -- job metadata, the real usage seconds the platform
    charged, and per-circuit shot totals.

Analysis lives in nq_compare.py.  Keeping retrieval and analysis apart is what
makes "do not resubmit to fix an analysis bug" enforceable.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import nq_circuit as C
from nq_creds import get_service
from nq_usage import redact

RESULTS = Path(__file__).resolve().parent / "results"
N = C.N_Q
D = 1 << N
TERMINAL = {"DONE", "ERROR", "CANCELLED"}


def counts_vector(counts: dict) -> np.ndarray:
    v = np.zeros(D, dtype=np.int64)
    for key, c in counts.items():
        v[int(str(key).replace(" ", ""), 2)] += int(c)
    return v


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", default=None)
    ap.add_argument("--wait", type=int, default=1800, help="max seconds to poll")
    args = ap.parse_args()

    sub = json.loads((RESULTS / "submission.json").read_text())
    job_id = args.job or sub["job_id"]
    service = get_service()
    job = service.job(job_id)

    t0 = time.time()
    status = str(job.status())
    while status not in TERMINAL and time.time() - t0 < args.wait:
        print(f"  [{time.time()-t0:6.0f}s] status={status}", flush=True)
        time.sleep(15)
        status = str(job.status())
    print(f"final status={status} after {time.time()-t0:.0f}s")
    if status != "DONE":
        print(json.dumps(redact(job.error_message() or {}), default=str))
        return 1

    res = job.result()
    metrics = redact(job.metrics() or {})
    raw, per = {}, []
    for i, (pub_res, spec) in enumerate(zip(res, sub["circuits"])):
        creg = next(iter(pub_res.data.__dict__)) if hasattr(pub_res.data, "__dict__") else "c"
        arr = getattr(pub_res.data, creg)
        counts = arr.get_counts()
        v = counts_vector(counts)
        tag = f"{spec['role']}_s{spec['state']}_g{spec['gamma']}_t{spec['t']}"
        raw[tag] = v
        per.append({"index": i, "tag": tag, "role": spec["role"],
                    "gamma": spec["gamma"], "t": spec["t"],
                    "state": spec["state"], "mirror": spec["mirror"],
                    "creg": creg, "total_shots": int(v.sum()),
                    "distinct_outcomes": int((v > 0).sum()),
                    "p_self_return": float(v[spec["state"]] / v.sum())})
        print(f"  {tag:<44} shots={v.sum():>6} distinct={int((v>0).sum()):>5} "
              f"P(s0)={v[spec['state']]/v.sum():.5f}")

    np.savez_compressed(RESULTS / "hw_counts.npz", **raw)
    out = {"job_id": job_id, "backend": sub["backend"], "status": status,
           "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "shots_per_circuit": sub["shots_per_circuit"],
           "options": sub["options"], "initial_layout": sub["initial_layout"],
           "metrics": metrics,
           "usage_seconds_real": ((metrics or {}).get("usage", {}) or {}).get(
               "qpu_charge_time_seconds"),
           "circuits_execution_time_s": (
               (metrics or {}).get("circuits_execution_time_ns") or 0) / 1e9,
           "cost_estimate_s": sub["cost_estimate_s"],
           "execution_estimate_s": sub["execution_estimate_s"],
           "per_circuit": per}
    (RESULTS / "hw_job.json").write_text(json.dumps(out, indent=1, default=str),
                                         encoding="utf-8")
    print(f"\nreal usage seconds: {out['usage_seconds_real']} "
          f"(estimated {sub['cost_estimate_s']:.1f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
