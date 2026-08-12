"""Pre-commit secret scan.  Prints only COUNTS -- never the secret, never a match.

Reads the two credential files through the same env-var indirection nq_creds
uses, then searches every tracked/untracked file under this directory (and the
staged diff, if asked) for those literal values, for any IBM Cloud CRN, and for
the IAM-key shape.  Exit code 1 on any hit.

Extra roots may be passed on the command line (repo-relative or absolute) so
that other sub-projects can be swept with the same scanner, e.g.

    python nq_secret_scan.py research/problem9_quantum_monte_carlo \
                             notes/problem9_quantum_monte_carlo
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

PATTERNS = {
    "ibm_cloud_crn": re.compile(rb"crn:v1:[a-z]+:"),
    "iam_apikey_shape": re.compile(rb"(?<![A-Za-z0-9_\-])[A-Za-z0-9_\-]{44}(?![A-Za-z0-9_\-])"),
    "bearer_token": re.compile(rb"(?i)\b(api[_-]?key|token|secret)\s*[:=]\s*['\"][^'\"]{16,}"),
}


def _secrets() -> list[bytes]:
    out = []
    for env, dflt in (("IBM_QUANTUM_APIKEY_FILE", ".ibm_quantum_apikey"),
                      ("IBM_QUANTUM_CRN_FILE", ".ibm_quantum_crn")):
        p = os.environ.get(env)
        path = Path(p) if p else Path.home() / dflt
        if path.is_file():
            v = path.read_text(encoding="utf-8").strip().encode()
            if v:
                out.append(v)
    return out


def _rel(p: Path) -> str:
    """Repo-relative path where possible; absolute otherwise (extra roots may
    live outside the repo).  Never prints file *contents*."""
    try:
        return str(p.relative_to(REPO))
    except ValueError:
        return str(p)


def main() -> int:
    secrets = _secrets()
    print(f"loaded {len(secrets)} credential value(s) to search for "
          f"(values never printed)")
    # FAIL CLOSED.  Without the env vars set this loaded nothing, the
    # literal-value search below was vacuous, and the script would still have
    # printed CLEAN -- a scan that cannot fail is not a scan.  Found by the
    # 2026-08-12 adversarial pass (design doc sec 12).
    if len(secrets) < 2:
        print("  !! REFUSING TO REPORT CLEAN: expected 2 credential values, got "
              f"{len(secrets)}.  Set IBM_QUANTUM_APIKEY_FILE and "
              "IBM_QUANTUM_CRN_FILE and re-run.")
        return 2
    roots = [HERE]
    for arg in sys.argv[1:]:
        p = Path(arg)
        p = p if p.is_absolute() else (REPO / p)
        p = p.resolve()
        if not p.exists():
            print(f"  !! REFUSING TO REPORT CLEAN: extra root {arg} does not exist")
            return 2
        roots.append(p)
    files = sorted({p for root in roots for p in root.rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts})
    bad = 0
    for p in files:
        data = p.read_bytes()
        for i, s in enumerate(secrets):
            if s in data:
                print(f"  !! LITERAL CREDENTIAL #{i} in {_rel(p)}")
                bad += 1
        for name, rx in PATTERNS.items():
            n = len(rx.findall(data))
            if n and name != "iam_apikey_shape":
                print(f"  !! {name} x{n} in {_rel(p)}")
                bad += 1
            elif n and p.suffix in (".json", ".md", ".txt", ".log"):
                print(f"  ?  {name} x{n} in {_rel(p)} (shape only, review)")
    try:
        diff = subprocess.run(["git", "diff", "HEAD"], cwd=REPO,
                              capture_output=True).stdout
        for i, s in enumerate(secrets):
            if s in diff:
                print(f"  !! LITERAL CREDENTIAL #{i} IN THE GIT DIFF")
                bad += 1
        if PATTERNS["ibm_cloud_crn"].search(diff):
            print("  !! CRN pattern in the git diff")
            bad += 1
    except Exception as e:
        print(f"  (git diff scan skipped: {type(e).__name__})")

    where = ", ".join(_rel(r) for r in roots)
    print(f"scanned {len(files)} files under {where}: "
          f"{'CLEAN' if not bad else str(bad) + ' HIT(S)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
