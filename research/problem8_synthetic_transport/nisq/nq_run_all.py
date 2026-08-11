"""Driver: once the scan has picked the operating point, run the rest in order.

Sequential by design -- this laptop has 7.3 GB of RAM and the exact-kernel steps
hold a 268 MB float32 array each; running them concurrently is what killed an
earlier session.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def run(script, *args):
    cmd = [sys.executable, "-u", str(HERE / script), *[str(a) for a in args]]
    print(f"\n=== {' '.join(cmd[2:])} ===", flush=True)
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0:
        raise SystemExit(f"{script} failed with {r.returncode}")


def main():
    scan = json.loads((RESULTS / "scan_gamma_t.json").read_text())
    if "layden_randomised" not in scan:
        raise SystemExit("scan incomplete")
    g = scan["best_fixed"]["gamma"]
    t = scan["best_fixed"]["t"]
    shots = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    print(f"operating point: gamma={g} t={t} gap={scan['best_fixed']['gap']}",
          flush=True)
    if "--skip-validate" not in sys.argv:
        run("nq_validate_circuit.py", g, t)
    run("nq_dryrun.py", g, t, shots)
    run("nq_noise_curve.py", g, t)
    run("nq_hw_plan.py", "--shots", 20000)
    print("\nALL DONE", flush=True)


if __name__ == "__main__":
    main()
