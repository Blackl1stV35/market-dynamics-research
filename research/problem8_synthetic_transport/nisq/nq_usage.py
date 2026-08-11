"""Log real QPU-second consumption from the IBM account.  Consumes NO QPU time.

Called immediately BEFORE and AFTER the hardware job so the delta is measured
rather than assumed.  Appends to results/usage_log.json; never overwrites, so
the running tally against the 600-second monthly allowance survives a crash.

No credential value is ever printed -- only the usage numbers the platform
returns, plus the job-level ``usage_seconds`` when a job id is given.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from nq_creds import get_service

RESULTS = Path(__file__).resolve().parent / "results"
LOG = RESULTS / "usage_log.json"
BUDGET_S = 600.0


def redact(obj):
    """Strip anything that identifies the account before it is written or printed.

    ``service.usage()`` returns the service-instance CRN in ``instance_id`` and
    the plan id -- the CRN is one of the two secrets this directory's security
    contract (nq_creds) forbids ever reaching a file or a log.  Everything under
    version control passes through here first.
    """
    if isinstance(obj, dict):
        return {k: ("<redacted>" if k in _SECRET_KEYS else redact(v))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact(v) for v in obj]
    if isinstance(obj, str) and ("crn:v1" in obj or "/a/" in obj):
        return "<redacted>"
    return obj


_SECRET_KEYS = {"instance_id", "instance", "plan_id", "token", "api_key",
                "apikey", "crn", "backend_instance", "user_id", "account_id"}


def snapshot(service, tag: str, job_id: str | None = None) -> dict:
    rec = {"tag": tag,
           "utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        rec["usage"] = service.usage()
    except Exception as e:                              # pragma: no cover
        rec["usage_error"] = f"{type(e).__name__}: {e}"
    if job_id:
        rec["job_id"] = job_id
        try:
            j = service.job(job_id)
            rec["job_status"] = str(j.status())
            m = j.metrics()
            rec["job_metrics"] = m
            # the platform reports the billed figure as qpu_charge_time_seconds;
            # older field names are kept as fallbacks
            u = (m or {}).get("usage", {}) or {}
            rec["job_usage_seconds"] = (u.get("qpu_charge_time_seconds")
                                        or u.get("quantum_seconds")
                                        or u.get("seconds"))
        except Exception as e:
            rec["job_error"] = f"{type(e).__name__}: {e}"
    return rec


def append(rec: dict) -> list:
    RESULTS.mkdir(exist_ok=True)
    hist = json.loads(LOG.read_text()) if LOG.is_file() else []
    hist.append(rec)
    # redact the WHOLE history on every write, so a record appended before the
    # redactor existed is scrubbed too
    LOG.write_text(json.dumps(redact(hist), indent=1, default=str),
                   encoding="utf-8")
    return hist


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "manual"
    job_id = sys.argv[2] if len(sys.argv) > 2 else None
    rec = redact(snapshot(get_service(), tag, job_id))
    hist = append(rec)
    print(json.dumps(rec, indent=1, default=str))
    print(f"\n({len(hist)} usage snapshots logged; monthly allowance {BUDGET_S:.0f} s)")


if __name__ == "__main__":
    main()
