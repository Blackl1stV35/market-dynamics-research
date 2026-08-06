"""N2b -- an era-stratified increment-permutation placebo.  NOT PRE-REGISTERED.

Why it exists.  The frozen N2 permutes the increments of the whole held-out sample
uniformly.  That preserves the POOLED marginal increment law and destroys the
temporal ordering, which is what a placebo for mean reversion must do.  But it also
destroys the increment-variance PATH, and on this instrument that path is the single
most important feature of the sample: the basis's own stationary sd falls by a factor
2.8 between the screening and held-out subsamples and by a further factor ~3 inside
the held-out subsample.  A uniform permutation therefore builds a placebo that is far
more volatile than the real series over the calendar span the design actually
evaluates, which biases the comparison in an uncontrolled direction.

N2b permutes increments only WITHIN contiguous blocks of tau bars (the evaluation
window length), using `np.array_split`, so every increment is used exactly once and
the local variance profile survives while the ordering inside each block does not.
It is reported beside N2, never instead of it, and no pre-registered read-out uses it.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402

G = {}
BLOCK = L.TAU


def init():
    d = L.load()
    fz = L.frozen()
    smp = L.sample(d, "heldout")
    G.update(smp=smp, anc=L.anchors(smp["n"]),
             s_screen=fz["screen15"]["s_bp"] * 1e-4)


def block_permute(smp, rng, block=BLOCK):
    n = smp["dx"].size
    idx = np.arange(n)
    parts = np.array_split(idx, int(np.ceil(n / block)))
    k = np.concatenate([rng.permutation(p) for p in parts])
    assert np.array_equal(np.sort(k), idx)          # every increment used exactly once
    dxp, up = smp["dx"][k], smp["u"][k]
    xp = np.concatenate([[smp["x"][0]], smp["x"][0] + np.cumsum(dxp)])
    return dict(x=xp, u=up, dx=dxp, t=smp["t"], f_idx=smp["f_idx"],
                f_rate=smp["f_rate"], which="N2b", n=xp.size)


def job(rep):
    rng = np.random.default_rng([L.SEED, 424242, rep])
    pm = block_permute(G["smp"], rng)
    g, _ = L.run_case(pm, L.CTILDE_T2, anc=G["anc"])
    return rep, {v: (np.nanmean(g[v]["price_pnl"] - g[v]["cost"], axis=0)
                     / G["s_screen"]).tolist() for v in g}


def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 999
    t0 = time.time()
    acc = {}
    with mp.Pool(int(os.environ.get("P7PB_PROCS", "4")), initializer=init) as pool:
        for i, (r, res) in enumerate(pool.imap_unordered(job, range(reps), 2)):
            acc[r] = res
            if (i + 1) % 100 == 0:
                print(f"{i+1}/{reps} {time.time()-t0:7.1f}s", flush=True)
    (L.RES / "pb_null_N2b.json").write_text(json.dumps(
        {"meta": {"seed": L.SEED, "reps": reps, "block": BLOCK,
                  "label": "NOT PRE-REGISTERED"},
         "draws": [acc[r] for r in sorted(acc)]}))
    print("wrote", len(acc), f"{time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
