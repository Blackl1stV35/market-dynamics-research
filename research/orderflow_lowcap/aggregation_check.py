"""The one artifact that could overturn the step-2 gate result.

q_t = (2*takerBuy - volume)/volume is a per-bar SAMPLE imbalance.  A thin market
has far fewer trades per minute than BTC, so its q carries more sampling noise
around the underlying flow intensity -- and classical errors-in-variables
attenuation would then depress its measured coherence with returns for purely
mechanical reasons, producing exactly the observed pattern.

Test: aggregate to coarser bars (5, 15, 60 min).  Trades per bar rise by the
same factor for every symbol, but the thin symbols gain the most in absolute
measurement quality, so if attenuation is the explanation the BTC/ETH-vs-
candidate gap must SHRINK with aggregation.  If the gap persists (or widens),
the lower flow share of the small pairs is a property of those markets.

Output: results/aggregation_check.json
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
DATA = ROOT / "data" / "crypto_lowcap"

SYMS = ["BTCUSDT", "ETHUSDT", "1000PEPEUSDT", "LINKUSDT", "XMRUSDT",
        "ARBUSDT", "NEARUSDT"]
AGGS = [1, 5, 15, 60]
NPERSEG = 2 ** 12


def series(sym: str, k: int) -> tuple[np.ndarray, np.ndarray]:
    d = np.load(DATA / f"{sym}_1m.npz")
    t = d["open_ms"].astype(np.int64)
    c = d["close"].astype(np.float64)
    v = d["volume"].astype(np.float64)
    b = d["taker_buy"].astype(np.float64)
    t0 = t[0]
    n = int((t[-1] - t0) // 60_000) + 1
    idx = ((t - t0) // 60_000).astype(np.int64)
    C = np.full(n, np.nan)
    V = np.zeros(n)
    B = np.zeros(n)
    C[idx], V[idx], B[idx] = c, v, b
    have = ~np.isnan(C)
    C = C[np.maximum.accumulate(np.where(have, np.arange(n), 0))]
    m = (n // k) * k
    C, V, B = C[:m], V[:m], B[:m]
    Ck = C.reshape(-1, k)[:, -1]                 # last close in each block
    Vk = V.reshape(-1, k).sum(1)
    Bk = B.reshape(-1, k).sum(1)
    r = np.diff(np.log(Ck))
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.where(Vk > 0, (2 * Bk - Vk) / np.maximum(Vk, 1e-300), 0.0)[1:]
    r = r - r.mean()
    # diurnal profile in units of the aggregated bar
    per = 1440 // k if 1440 % k == 0 else None
    if per:
        mod = np.arange(r.size) % per
        cnt = np.bincount(mod, minlength=per)
        q = q - (np.bincount(mod, weights=q, minlength=per) / np.maximum(cnt, 1))[mod]
    return r, q - q.mean()


def main() -> None:
    out: dict = {}
    print(f"{'symbol':<14}" + "".join(f"{f'{k}m':>9}" for k in AGGS))
    for s in SYMS:
        row = {}
        for k in AGGS:
            r, q = series(s, k)
            nps = min(NPERSEG, 1 << int(np.floor(np.log2(r.size / 16))))
            sp = core.welch_spectra(r, q, nps)
            S_flow = np.maximum(np.abs(sp["S_rq"]) ** 2
                                - sp["S_rr"] * sp["S_qq"] / sp["nseg"], 0.0) / sp["S_qq"]
            row[k] = dict(share=float(np.trapz(S_flow, sp["w"])
                                      / np.trapz(sp["S_rr"], sp["w"])),
                          nperseg=int(nps), nseg=int(sp["nseg"]),
                          corr=float(np.corrcoef(r, q)[0, 1]))
        out[s] = row
        print(f"{s:<14}" + "".join(f"{row[k]['share']:>9.3f}" for k in AGGS))
    base = {k: np.mean([out[s][k]["share"] for s in SYMS[:2]]) for k in AGGS}
    print("\nratio candidate / mean(BTC,ETH)")
    print(f"{'symbol':<14}" + "".join(f"{f'{k}m':>9}" for k in AGGS))
    for s in SYMS[2:]:
        print(f"{s:<14}" + "".join(f"{out[s][k]['share'] / base[k]:>9.3f}"
                                   for k in AGGS))
    out["_baseline_mean"] = {str(k): float(v) for k, v in base.items()}
    json.dump(out, open(HERE / "results" / "aggregation_check.json", "w"), indent=1)


if __name__ == "__main__":
    main()
