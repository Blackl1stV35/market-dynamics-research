"""The four nulls / controls of pre-registration section 7, plus the matched
synthetic recovery run (V4) recomputed at the PRIMARY frequency.

  N1  batch-means Student-t          -- computed in `p7_pb_main.py` (no simulation)
  N2  increment-permutation placebo  -- PRIMARY significance null, 999 reps, all
                                        cost arms, both tails
  N3  parametric single-OU control   -- (kappa_eff, mu, sigma) matched to the
                                        SCREENING subsample, 999 draws
  N4a two-component OU control       -- fitted to the instrument's own screening ACF
  N4b OU + iid noise control         -- re-specified so the TOTAL sd is s
  V4  matched-OU recovery/power at the real sample size and the real geometry

Two clearly-labelled ADDITIONS, both simulation-only and neither used to change any
pre-registered statistic:

  N3h  the same single-OU control matched to the HELD-OUT stationary sd instead of
       the screening one.  The first applied test's adversarial verification found
       that its OU control "was not matched on the feature that decided the
       outcome"; on this instrument that feature turns out to be the collapse of
       the basis's own scale between the two subsamples, and N3h is the control
       that is matched on it.
  N4ah the two-component control with the same held-out scale.

Run:  python p7_pb_nulls.py [N2 N3 N4a N4b V4 N3h N4ah]
"""
from __future__ import annotations

import json
import multiprocessing as mp
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402
import pb_engine as PB                                              # noqa: E402

G = {}


def init():
    d = L.load()
    fz = L.frozen()
    smp = L.sample(d, "heldout")
    s15 = fz["screen15"]
    tc = fz["twocomp_hourly"]
    G.update(
        smp=smp, anc=L.anchors(smp["n"]), arms=L.cost_arms(fz),
        s_screen=s15["s_bp"] * 1e-4, mu_screen=s15["mean_bp"] * 1e-4,
        kappa_screen=s15["kappa_eff"],
        # held-out scale (used only by the clearly-labelled N3h / N4ah additions)
        s_heldout=float(smp["x"].std(ddof=1)), mu_heldout=float(smp["x"].mean()),
        kappa_heldout=float(L.kappa_eff(smp["x"], 168 * 4)),
        # two-component parameters: the frozen hourly ACF fit, converted to 15-min
        # bars exactly as the frozen V-F feasibility gate did (kappa / 4).
        wf=tc["w_fast"], kf=tc["kappa_fast"] / 4.0, ks=tc["kappa_slow"] / 4.0,
        q_noise=None)
    # N4b amplitude: smallest iid-noise ratio reproducing the observed kappa_h
    # flatness of the 15-minute screening sample.
    rng = np.random.default_rng(L.SEED + 7)
    target = float(s15["kappa_flatness"])
    q = 0.0
    for cand in np.concatenate([[0.0], np.logspace(-2, 1.2, 40)]):
        z = PB.ou_path(60000, G["kappa_screen"], 0.0, 1.0, rng) \
            + cand * rng.standard_normal(60000)
        kh = [v for v in L.kappa_h(z).values() if np.isfinite(v)]
        q = cand
        if max(kh) / min(kh) > target:
            break
    G["q_noise"] = float(q)


def _means(g, sfac):
    return {v: (np.nanmean(g[v]["price_pnl"] - g[v]["cost"], axis=0) / sfac).tolist()
            for v in g}


def job(spec):
    """Retry a transient allocation failure rather than killing the pool: this ran
    on a 7 GB machine and a 1 MB allocation can fail under other applications'
    pressure.  The computation is deterministic in (kind, rep), so a retry is
    bit-identical to the first attempt."""
    for attempt in range(6):
        try:
            return _job(spec)
        except MemoryError:
            import gc
            gc.collect()
            time.sleep(5.0 * (attempt + 1))
    return _job(spec)


def _job(spec):
    kind, rep = spec
    rng = np.random.default_rng([L.SEED, abs(hash(kind)) % 99991, rep])
    anc, smp = G["anc"], G["smp"]
    ss = G["s_screen"]
    if kind == "N2":
        pm = L.permute_increments(smp, rng)
        out = {}
        for name, ct in G["arms"].items():
            g, _ = L.run_case(pm, ct, anc=anc)
            out[name] = _means(g, ss)
        return kind, rep, out
    n = smp["n"]
    if kind == "N3":
        sy = L.ou_sample(n, G["kappa_screen"], G["mu_screen"], ss, rng, smp)
    elif kind == "N3h":
        sy = L.ou_sample(n, G["kappa_heldout"], G["mu_heldout"], G["s_heldout"],
                         rng, smp)
    elif kind == "N4a":
        sy = L.two_comp_sample(n, G["wf"], G["kf"], G["ks"], G["mu_screen"], ss,
                               rng, smp)
    elif kind == "N4ah":
        sy = L.two_comp_sample(n, G["wf"], G["kf"], G["ks"], G["mu_heldout"],
                               G["s_heldout"], rng, smp)
    elif kind == "N4b":
        sy = L.ou_noise_sample(n, G["kappa_screen"], G["q_noise"], G["mu_screen"],
                               ss, rng, smp)
    elif kind == "V4":
        sy = L.ou_sample(n, G["kappa_screen"], G["mu_screen"], ss, rng, smp)
    else:
        raise ValueError(kind)
    vr = ("full", "mu", "s") if kind == "V4" else ("full",)
    g, _ = L.run_case(sy, L.CTILDE_T2, anc=anc, variants=vr)
    res = _means(g, ss)
    res["reversals"] = np.nanmean(g["full"]["reversals"], axis=0).tolist()
    res["frac_in_market"] = np.nanmean(g["full"]["frac_in_market"], axis=0).tolist()
    return kind, rep, res


def main():
    """Checkpointed and resumable: every finished replication is appended to a
    JSONL file immediately, so an interrupted run continues where it stopped and
    the committed draws are exactly the ones that were computed."""
    import os
    which = sys.argv[1:] or ["N2", "N3", "N4a", "N4b", "V4", "N3h", "N4ah"]
    reps = {"N2": L.N2_REPS, "N3": L.N3_REPS, "N4a": L.N4_REPS, "N4b": L.N4_REPS,
            "V4": 250, "N3h": L.N4_REPS, "N4ah": L.N4_REPS}
    acc = {k: {} for k in which}
    for k in which:                                   # resume from the checkpoint
        cp = L.RES / f"pb_null_{k}.jsonl"
        if cp.exists():
            for line in cp.read_text().splitlines():
                if line.strip():
                    z = json.loads(line)
                    acc[k][z["rep"]] = z["res"]
    jobs = [(k, r) for k in which for r in range(reps[k]) if r not in acc[k]]
    print(f"{len(jobs)} jobs to do "
          f"({ {k: len(v) for k, v in acc.items()} } already on disk)", flush=True)
    t0 = time.time()
    nproc = int(os.environ.get("P7PB_PROCS", "3"))
    fh = {k: (L.RES / f"pb_null_{k}.jsonl").open("a") for k in which}
    try:
        with mp.Pool(nproc, initializer=init, maxtasksperchild=20) as pool:
            for i, (k, r, res) in enumerate(pool.imap_unordered(job, jobs, 1)):
                acc[k][r] = res
                fh[k].write(json.dumps({"rep": r, "res": res}) + "\n")
                fh[k].flush()
                if (i + 1) % 50 == 0:
                    print(f"{i+1}/{len(jobs)}  {time.time()-t0:7.1f}s", flush=True)
    finally:
        for f in fh.values():
            f.close()
    init()
    meta = dict(seed=L.SEED, reps=reps, arms=L.cost_arms(L.frozen()),
                q_noise=G["q_noise"], wf=G["wf"], kappa_fast_per_bar=G["kf"],
                kappa_slow_per_bar=G["ks"], s_screen=G["s_screen"],
                mu_screen=G["mu_screen"], kappa_screen=G["kappa_screen"],
                s_heldout=G["s_heldout"], mu_heldout=G["mu_heldout"],
                kappa_heldout=G["kappa_heldout"], T_grid=L.T_GRID, tau=L.TAU,
                n_anchors=int(G["anc"].size))
    for k in which:
        if len(acc[k]) == reps[k]:
            (L.RES / f"pb_null_{k}.json").write_text(json.dumps(
                {"meta": meta, "draws": [acc[k][r] for r in sorted(acc[k])]}))
            print("wrote", k, len(acc[k]))
        else:
            print("INCOMPLETE", k, len(acc[k]), "/", reps[k])
    print(f"total {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
