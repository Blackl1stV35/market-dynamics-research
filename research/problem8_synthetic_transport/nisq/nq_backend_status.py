"""Queue depth + timing metadata for the candidate backends.  Consumes NO QPU time.

Reads only public configuration/calibration fields.  Nothing here submits a job.
Credentials are loaded via nq_creds.get_service() and never touched directly.

Writes results/backend_status.json.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from nq_creds import get_service

RESULTS = Path(__file__).resolve().parent / "results"
CANDIDATES = ("ibm_marrakesh", "ibm_fez", "ibm_kingston")


def _dur(target, name):
    vals = [p.duration for _, p in target[name].items()
            if p is not None and p.duration is not None] if name in target.operation_names else []
    return float(sorted(vals)[len(vals) // 2]) if vals else None


def main():
    service = get_service()
    out = {"fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "backends": {}}
    names = []
    for b in service.backends(operational=True):
        names.append(b.name)
    out["operational"] = sorted(names)

    for name in CANDIDATES:
        try:
            b = service.backend(name)
        except Exception as e:
            out["backends"][name] = {"error": type(e).__name__}
            continue
        cfg = getattr(b, "configuration", lambda: None)()
        st = b.status()
        tgt = b.target
        rec = {
            "num_qubits": int(b.num_qubits),
            "operational": bool(st.operational),
            "status_msg": str(st.status_msg),
            "pending_jobs": int(st.pending_jobs),
            "dt_s": float(tgt.dt) if tgt.dt else None,
            "median_duration_s": {g: _dur(tgt, g) for g in ("sx", "x", "cz", "measure")},
            "basis_gates": sorted(tgt.operation_names),
        }
        for attr in ("default_rep_delay", "rep_delay_range", "max_shots",
                     "max_experiments", "processor_type"):
            v = getattr(cfg, attr, None)
            if v is not None:
                rec[attr] = v if not hasattr(v, "tolist") else v.tolist()
        out["backends"][name] = rec

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "backend_status.json").write_text(json.dumps(out, indent=1, default=str),
                                                 encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
