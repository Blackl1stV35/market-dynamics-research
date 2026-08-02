"""Round 2 sanity check: is the IID-bootstrap null really anti-conservative
under volatility clustering, and does the wild bootstrap fix the size?

Independent verification of the HLST-2016 mechanism the round-2 correction
rests on, run on synthetic data where the truth is known:

    DGP: driftless random walk with GARCH(1,1) increments
         (omega, alpha, beta) = (0.05, 0.10, 0.88), t5-scaled shocks —
         volatility clustering, fat tails, NO explosive episodes, NO drift.
         The null hypothesis "not explosive" is TRUE by construction.

    For each of N_SIM paths: compute GSADF. Then for a subset of paths,
    compute the IID-bootstrap cv95 and the wild-bootstrap cv95 from that
    path's own increments (as the real pipeline does) and record whether
    GSADF exceeds each — i.e., the empirical size of each test at nominal 5%.

Expected if HLST/verifier are right: IID size >> 5%, wild size ~ 5%.

Output -> results/round2_size_check.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from estimate import bsadf_sequence, W_MIN

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"

T = 3000
N_SIM = 60          # GARCH paths (each needs 2 bootstrap nulls -> costly)
N_BOOT = 60         # bootstrap reps per path per null (cv95 only, coarse)
SEED = 20260802 + 7


def garch_path(T, rng):
    omega, alpha, beta = 0.05, 0.10, 0.88
    h = omega / (1 - alpha - beta)
    r = np.empty(T - 1)
    for t in range(T - 1):
        z = rng.standard_t(5) / np.sqrt(5 / 3)
        r[t] = np.sqrt(h) * z
        h = omega + alpha * r[t] ** 2 + beta * h
    return np.concatenate(([0.0], np.cumsum(r))), r


def cv95(r, kind, rng):
    g = np.empty(N_BOOT)
    mu = r.mean()
    pool = r - mu
    for k in range(N_BOOT):
        if kind == "wild":
            inc = (rng.integers(0, 2, size=len(r)) * 2 - 1) * r
        else:
            inc = mu + rng.choice(pool, size=len(r), replace=True)
        y = np.concatenate(([0.0], np.cumsum(inc)))
        g[k] = np.nanmax(bsadf_sequence(y, W_MIN))
    return np.quantile(g, 0.95)


def main():
    rng = np.random.default_rng(SEED)
    rej_iid, rej_wild, gs = [], [], []
    for i in range(N_SIM):
        y, r = garch_path(T, rng)
        g = float(np.nanmax(bsadf_sequence(y, W_MIN)))
        gs.append(g)
        rej_iid.append(g > cv95(r, "iid", rng))
        rej_wild.append(g > cv95(r, "wild", rng))
        if (i + 1) % 10 == 0:
            print(f"sim {i+1}/{N_SIM}: size_iid={np.mean(rej_iid):.3f} "
                  f"size_wild={np.mean(rej_wild):.3f}", flush=True)
    out = {"T": T, "n_sim": N_SIM, "n_boot": N_BOOT,
           "garch": [0.05, 0.10, 0.88], "innov": "t5 (scaled)",
           "empirical_size_iid_cv95": round(float(np.mean(rej_iid)), 3),
           "empirical_size_wild_cv95": round(float(np.mean(rej_wild)), 3),
           "size_mc_se": round(float(np.sqrt(0.05 * 0.95 / N_SIM)), 3),
           "gsadf_garch_null_q50_q95": [round(float(np.quantile(gs, q)), 3)
                                        for q in (0.5, 0.95)]}
    with (RES / "round2_size_check.json").open("w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
