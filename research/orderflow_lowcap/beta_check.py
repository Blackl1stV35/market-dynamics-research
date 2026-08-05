"""Why is the flow share LOWER on the small pairs, not higher?

Candidate explanation: a low-cap alt's 1-minute return is heavily driven by the
market factor (BTC), which arrives as a quote revision with no matching taker
print on the alt's own book -- so it is return variance that is by construction
incoherent with the alt's own signed flow.  If that is the mechanism, then
removing the contemporaneous BTC component should raise the alt's flow share.

Reports, per symbol: R^2 of r on r_BTC, the flow share of the raw return, and
the flow share of the BTC-residualised return, all on the same window and the
same Welch settings.

Output: results/beta_check.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "applications" / "horizon_orderflow"))
import core  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from flowshare import load, flow_decomposition, NPERSEG_ALT  # noqa: E402

SYMS = ["BTCUSDT", "ETHUSDT", "1000PEPEUSDT", "LINKUSDT", "XMRUSDT",
        "ARBUSDT", "NEARUSDT"]


def main() -> None:
    base = load("BTCUSDT")
    rb = base["r"]
    out = {}
    print(f"{'symbol':<14}{'R2 on BTC':>11}{'share raw':>11}{'share resid':>13}"
          f"{'delta':>8}")
    for s in SYMS:
        d = load(s)
        r, q = d["r"], d["q"]
        n = min(r.size, rb.size)
        r, q, x = r[:n], q[:n], rb[:n]
        b = float(np.dot(x, r) / np.dot(x, x))
        res = r - b * x
        r2 = 1.0 - res.var() / r.var()
        s_raw = flow_decomposition(r, q, NPERSEG_ALT)["flow_share_debiased"]
        s_res = flow_decomposition(res - res.mean(), q,
                                   NPERSEG_ALT)["flow_share_debiased"]
        out[s] = dict(beta=b, r2_on_btc=float(r2), share_raw=s_raw,
                      share_btc_residualised=s_res)
        print(f"{s:<14}{r2:>11.3f}{s_raw:>11.3f}{s_res:>13.3f}{s_res - s_raw:>8.3f}")
    json.dump(out, open(HERE / "results" / "beta_check.json", "w"), indent=1)


if __name__ == "__main__":
    main()
