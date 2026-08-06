"""N3 attribution sensitivity: does the parametric-OU band stay positive whichever
reversion speed you match it to?

The pre-registered N3 matches (kappa_eff at Bartlett bandwidth 250, mu, sigma) to the
screening subsample.  If the OU band's positivity depended on that particular choice, the
attribution argument would be fragile.  This runs the identical pipeline on OU paths
matched to kappa_lag1 and to kappa_eff at bandwidths 63 / 126 / 500 as well.  Descriptive
support for the mandatory attribution step; not part of the decision rule.

Writes applications/problem7_statarb/results/n3_sensitivity.json
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import p7_realtest_lib as L

_S = None
KAPPAS = {"kappa_lag1": (11, lambda i: L.SCREEN[i]["kappa_lag1"]),
          "kappa_eff_bw63": (12, lambda i: L.KEFF_BW[i][63]),
          "kappa_eff_bw126": (13, lambda i: L.KEFF_BW[i][126]),
          "kappa_eff_bw500": (14, lambda i: L.KEFF_BW[i][500])}


def _init():
    global _S
    _S = {i: L.get_sample(i) for i in L.INSTS}


def _rep(args):
    name, r = args
    seed_tag, kap_of = KAPPAS[name]
    rng = np.random.default_rng([L.SEED, seed_tag, r])
    out = np.empty((len(L.INSTS), len(L.T_GRID)))
    for k, i in enumerate(L.INSTS):
        S = _S[i]
        kap = kap_of(i)
        sig = L.SCREEN[i]["s"] * np.sqrt(2 * kap)
        y = L.ou_path(S["n"], kap, sig, 0.0, rng)
        anc = L.anchors_for(S["n"])
        G = L.run_grid(y, anc, L.T_GRID, L.TAU, L.ctilde_of(i), fitter=L.fit_moment,
                       handover=S["hand"], variants=("full",))
        out[k] = G["full"].mean(axis=0) / L.SCREEN[i]["s"]
    return r, out


def run(name, nrep, workers):
    kap_of = KAPPAS[name][1]
    acc = np.empty((nrep, len(L.INSTS), len(L.T_GRID)))
    if workers <= 1:
        _init()
        for r, v in map(_rep, [(name, r) for r in range(nrep)]):
            acc[r] = v
    else:
        with ProcessPoolExecutor(max_workers=workers, initializer=_init) as ex:
            for r, v in ex.map(_rep, [(name, r) for r in range(nrep)], chunksize=4):
                acc[r] = v
    pool = acc.mean(axis=1)
    return dict(nrep=nrep, name=name,
                kappa={i: float(kap_of(i)) for i in L.INSTS},
                pooled_median=np.median(pool, axis=0).tolist(),
                pooled_q05=np.quantile(pool, 0.05, axis=0).tolist(),
                frac_pooled_positive=np.mean(pool > 0, axis=0).tolist(),
                by_inst_median={i: np.median(acc[:, k], axis=0).tolist()
                                for k, i in enumerate(L.INSTS)},
                by_inst_frac_positive={i: np.mean(acc[:, k] > 0, axis=0).tolist()
                                       for k, i in enumerate(L.INSTS)})


def main():
    nrep = int(os.environ.get("P7_NREP_SENS", 200))
    workers = int(os.environ.get("P7_WORKERS", max(1, (os.cpu_count() or 4) - 1)))
    res = {name: run(name, nrep, workers) for name in KAPPAS}
    os.makedirs(L.RESULTS, exist_ok=True)
    with open(os.path.join(L.RESULTS, "n3_sensitivity.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    print(f"N3 sensitivity, {nrep} paths each; pooled median rho by T, and frac>0")
    for k, v in res.items():
        print(f"{k:18s} median " + " ".join(f"{x:+.4f}" for x in v["pooled_median"]))
        print(f"{'':18s} f>0    " + " ".join(f"{x:6.2f} " for x in v["frac_pooled_positive"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
