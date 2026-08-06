"""Problem 7 applied test -- PRIMARY RUN (tests P1-P4 on the held-out 60 % sample).

Executes `applications/problem7_statarb_test_preregistration.md` sections 4-7 exactly.
Nulls: N2 (stratified increment-permutation placebo, PRIMARY significance null for every
test), N1 (non-overlapping batch-means Student-t, secondary, interval estimates),
N3 (parametric-OU bootstrap, attribution only).

Writes applications/problem7_statarb/results/primary_results.json
   and applications/problem7_statarb/results/primary_per_anchor.npz
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import p7_realtest_lib as L

VARIANTS = ("full", "mu", "s")
_S = None


# ------------------------------------------------------------------ null workers
def _init():
    global _S
    _S = {i: L.get_sample(i) for i in L.INSTS}


def _curves(x, hand, S, arms):
    """R_hat(T) means over anchors for every cost arm / variant.  Shape (arms, var, T).

    Calls the frozen `engine.run_grid` as-is (pre-registration section 5).
    """
    anc = L.anchors_for(len(x))
    out = np.empty((len(arms), len(VARIANTS), len(L.T_GRID)))
    for a, mult in enumerate(arms):
        G = L.run_grid(x, anc, L.T_GRID, L.TAU, L.ctilde_of(S["inst"], mult),
                       fitter=L.fit_moment, handover=hand, variants=VARIANTS)
        for v, name in enumerate(VARIANTS):
            out[a, v] = G[name].mean(axis=0)
    return out


def _rep(args):
    kind, rep = args
    rng = np.random.default_rng([L.SEED, 0 if kind == "N2" else 1, rep])
    arms = L.COST_ARMS if kind == "N2" else [1.0]
    res = np.empty((len(L.INSTS), len(arms), len(VARIANTS), len(L.T_GRID)))
    for k, i in enumerate(L.INSTS):
        S = _S[i]
        if kind == "N2":
            y = L.permute_increments(S["x"], S["hand"], rng)
        else:
            kap = L.SCREEN[i]["kappa_eff"]
            sig = L.SCREEN[i]["s"] * np.sqrt(2 * kap)
            y = L.ou_path(S["n"], kap, sig, 0.0, rng)
        res[k] = _curves(y, S["hand"], S, arms) / L.SCREEN[i]["s"]
    return rep, res


def run_null(kind, nrep, workers):
    arms = L.COST_ARMS if kind == "N2" else [1.0]
    out = np.empty((nrep, len(L.INSTS), len(arms), len(VARIANTS), len(L.T_GRID)))
    t0 = time.time()
    tasks = [(kind, i) for i in range(nrep)]
    if workers <= 1:
        _init()
        it = map(_rep, tasks)
        for n, (rep, r) in enumerate(it):
            out[rep] = r
            if (n + 1) % 50 == 0:
                el = time.time() - t0
                print(f"   {kind} {n+1}/{nrep}  {el:.0f}s  eta "
                      f"{el/(n+1)*(nrep-n-1):.0f}s", flush=True)
        return out
    with ProcessPoolExecutor(max_workers=workers, initializer=_init) as ex:
        for n, (rep, r) in enumerate(ex.map(_rep, tasks, chunksize=4)):
            out[rep] = r
            if (n + 1) % 50 == 0:
                el = time.time() - t0
                print(f"   {kind} {n+1}/{nrep}  {el:.0f}s  eta {el/(n+1)*(nrep-n-1):.0f}s",
                      flush=True)
    return out


# --------------------------------------------------------------------- statistics
def pval_ge(real, null):
    """One-sided placebo p: P(null >= real).  null shape (nrep, ...)."""
    return float((1 + np.sum(np.asarray(null) >= real)) / (len(null) + 1))


def pval_le(real, null):
    return float((1 + np.sum(np.asarray(null) <= real)) / (len(null) + 1))


def loo_size(null, side="ge", alpha=0.05):
    """Empirical size of the placebo test FOR THIS STATISTIC, from the same permutations.

    Leave-one-out: treat each permutation in turn as the 'observed' value and compute its
    placebo p against the other n-1.  Under a correct null these p's are ~Uniform, so
    mean(p <= 0.05) should be ~0.05.  Pre-registration section 8b requires this for the
    slope statistic; it is reported for every statistic.
    """
    v = np.asarray(null, float)
    n = v.size
    cmp_ = (v[None, :] >= v[:, None]) if side == "ge" else (v[None, :] <= v[:, None])
    p = (1 + cmp_.sum(axis=1) - 1) / n          # drop the self-comparison
    return float(np.mean(p <= alpha))


def a_hat_of(curve):
    f = L.fit_curve(np.asarray(curve, float), L.T_GRID, "inv_T")
    return f["a_hat"], f["slope"], f["intercept"]


def stats_for_arm(rho_anchor, null_rho, arm_idx, mult, n3_rho=None):
    """All of P1-P4 for one cost arm.

    rho_anchor : {inst: {variant: (n_anchors, nT)}}  real, in rho units
    null_rho   : (nrep, inst, arms, var, T)  N2 curves in rho units
    n3_rho     : (nrep, inst, 1, var, T) or None
    """
    nT = len(L.T_GRID)
    R = {i: {v: rho_anchor[i][v].mean(axis=0) for v in VARIANTS} for i in L.INSTS}
    pooled = {v: np.mean([R[i][v] for i in L.INSTS], axis=0) for v in VARIANTS}
    nb = null_rho[:, :, arm_idx]                       # (nrep, inst, var, T)
    nb_pool = nb.mean(axis=1)                          # (nrep, var, T)
    out = dict(mult=mult, T_grid=L.T_GRID,
               rho_pooled={v: pooled[v].tolist() for v in VARIANTS},
               rho_by_inst={i: {v: R[i][v].tolist() for v in VARIANTS} for i in L.INSTS},
               R_dollar_by_inst={i: (R[i]["full"] * L.SCREEN[i]["s"]).tolist()
                                 for i in L.INSTS})

    # ---------------- P1: rho_bar(T) > 0
    p_pool = np.array([pval_ge(pooled["full"][j], nb_pool[:, 0, j]) for j in range(nT)])
    p1 = dict(p_raw=p_pool.tolist(), p_holm=L.holm(p_pool).tolist(),
              n_reject_holm=int(np.sum(L.holm(p_pool) < 0.05)),
              placebo_size=[loo_size(nb_pool[:, 0, j]) for j in range(nT)],
              null_mean=nb_pool[:, 0, :].mean(axis=0).tolist(),
              by_inst={})
    for k, i in enumerate(L.INSTS):
        pi = np.array([pval_ge(R[i]["full"][j], nb[:, k, 0, j]) for j in range(nT)])
        hi = L.holm(pi)
        p1["by_inst"][i] = dict(p_raw=pi.tolist(), p_holm=hi.tolist(),
                                n_reject_holm=int(np.sum(hi < 0.05)),
                                n_positive=int(np.sum(R[i]["full"] > 0)))
    p1["n_inst_reject_ge6of8"] = int(sum(p1["by_inst"][i]["n_reject_holm"] >= 6
                                         for i in L.INSTS))
    out["P1"] = p1

    # ---------------- N1 interval (secondary) for the level
    n1 = {}
    for block, tag in ((L.N1_BLOCK, "block72"), (L.N1_BLOCK_ALT, "block48")):
        per, bms = {}, []
        for i in L.INSTS:
            bi = L.batch_means(rho_anchor[i]["full"], block)
            if bi is None:
                per[i] = None
            else:
                lo, hi, nbb = L.batch_t(rho_anchor[i]["full"], block)
                per[i] = dict(lo=lo.tolist(), hi=hi.tolist(), n_b=nbb)
                bms.append(bi)
        pooled_ci = None
        if bms:
            allb = np.concatenate(bms, axis=0)
            q = L.student_t.ppf(0.95, allb.shape[0] - 1)
            m = allb.mean(axis=0); se = allb.std(axis=0, ddof=1) / np.sqrt(allb.shape[0])
            pooled_ci = dict(lo=(m - q * se).tolist(), hi=(m + q * se).tolist(),
                             centre=m.tolist(), n_b=int(allb.shape[0]),
                             insts=[i for i in L.INSTS if per[i] is not None])
        n1[tag] = dict(by_inst=per, pooled=pooled_ci)
    # DEVIATION D1: RB has 62 anchors < 72, so the frozen block gives n_b = 0.  Reported
    # separately: block = n_anchors // 2 for every instrument (n_b = 2 everywhere).
    per, bms = {}, []
    for i in L.INSTS:
        blk = min(L.N1_BLOCK, rho_anchor[i]["full"].shape[0] // 2)
        lo, hi, nbb = L.batch_t(rho_anchor[i]["full"], blk)
        per[i] = dict(lo=lo.tolist(), hi=hi.tolist(), n_b=nbb, block=blk)
        bms.append(L.batch_means(rho_anchor[i]["full"], blk))
    allb = np.concatenate(bms, axis=0)
    q = L.student_t.ppf(0.95, allb.shape[0] - 1)
    m = allb.mean(axis=0); se = allb.std(axis=0, ddof=1) / np.sqrt(allb.shape[0])
    n1["halves_D1"] = dict(by_inst=per, pooled=dict(
        lo=(m - q * se).tolist(), hi=(m + q * se).tolist(), centre=m.tolist(),
        n_b=int(allb.shape[0]), insts=L.INSTS))
    out["N1"] = n1
    # REFUTING criterion (section 7): rho_bar(T) <= 0 with the N1 90 % CI excluding
    # positive values, at >= 5 of 8 spans.
    out["P1"]["n_T_n1_excludes_positive"] = int(sum(
        1 for j in range(nT) if n1["halves_D1"]["pooled"]["hi"][j] <= 0))
    out["P1"]["n_T_rho_le_zero"] = int(np.sum(pooled["full"] <= 0))

    # ---------------- P2a / P2b: the 1/T law
    a_r, sl_r, ic_r = a_hat_of(pooled["full"])
    null_sl = np.array([a_hat_of(nb_pool[r, 0])[1] for r in range(nb_pool.shape[0])])
    sse = {k: L.fit_curve(pooled["full"], L.T_GRID, k)["sse"] for k in L.FORMS}
    p2 = dict(slope=sl_r, intercept=ic_r, a_hat=a_r,
              p_slope_negative=pval_le(sl_r, null_sl),
              p_slope_positive=pval_ge(sl_r, null_sl),
              placebo_size_slope=loo_size(null_sl, side="le"),
              placebo_size_slope_positive=loo_size(null_sl, side="ge"),
              null_slope_q=[float(np.quantile(null_sl, q)) for q in (.05, .5, .95)],
              null_frac_slope_negative=float(np.mean(null_sl < 0)),
              sse=sse, sse_winner=min(sse, key=sse.get),
              sse_ratio_to_best={k: float(sse[k] / min(sse.values())) for k in sse},
              by_inst={})
    for k, i in enumerate(L.INSTS):
        ai, si, ii = a_hat_of(R[i]["full"])
        ns = np.array([a_hat_of(nb[r, k, 0])[1] for r in range(nb.shape[0])])
        ssei = {kk: L.fit_curve(R[i]["full"], L.T_GRID, kk)["sse"] for kk in L.FORMS}
        p2["by_inst"][i] = dict(slope=si, intercept=ii, a_hat=ai,
                                p_slope_negative=pval_le(si, ns),
                                p_slope_positive=pval_ge(si, ns),
                                sse_winner=min(ssei, key=ssei.get))
    # restricted fit, T >= 100 (robustness arm 9.10)
    j0 = L.T_GRID.index(100)
    Tr = L.T_GRID[j0:]
    p2["restricted_T_ge_100"] = dict(
        pooled=L.fit_curve(pooled["full"][j0:], Tr, "inv_T"),
        by_inst={i: L.fit_curve(R[i]["full"][j0:], Tr, "inv_T") for i in L.INSTS})
    out["P2"] = p2

    # ---------------- P3: the break-even constant
    ratios, det = [], {}
    for i in L.INSTS:
        pr = L.a_pred_days(i, mult)
        ai, si, ici = a_hat_of(R[i]["full"])
        det[i] = dict(a_hat=float(ai), a_pred=pr["a_pred"], ratio=float(ai / pr["a_pred"]),
                      c=pr["c"], A=pr["A"], kappa_eff=pr["kappa_eff"],
                      oracle_rho_per_day=pr["oracle_rho_per_day"],
                      intercept=float(ici),
                      intercept_over_oracle=float(ici / pr["oracle_rho_per_day"]))
        ratios.append(ai / pr["a_pred"])
    # batch-level ratios for the N1 interval (8 batches; construction disclosed, D2)
    bratio = []
    for i in L.INSTS:
        blk = min(L.N1_BLOCK, rho_anchor[i]["full"].shape[0] // 2)
        bm = L.batch_means(rho_anchor[i]["full"], blk)
        ap = L.a_pred_days(i, mult)["a_pred"]
        for b in range(bm.shape[0]):
            bratio.append(a_hat_of(bm[b])[0] / ap)
    lo, hi, nbb = L.t_interval(bratio)
    out["P3"] = dict(by_inst=det, ratios=[float(r) for r in ratios],
                     pooled_median_ratio=float(np.median(ratios)),
                     band=[0.33, 0.66],
                     n1_ci=[lo, hi], n1_nb=nbb,
                     batch_ratios=[float(b) for b in bratio],
                     pass_band=bool(np.isfinite(lo) and not (hi < 0.33 or lo > 0.66)))

    # ---------------- P4: channel decomposition
    def channels(cur):
        ref = cur[0][-1]                                   # full at T_max
        return ref - cur[1], ref - cur[2]                  # Delta_mu(T), Delta_s(T)

    dmu, ds = channels([pooled["full"], pooled["mu"], pooled["s"]])
    jj = L.T_GRID.index(100)
    sel = [L.T_GRID.index(t) for t in (63, 100, 160)]
    ndm, nds = [], []
    for r in range(nb_pool.shape[0]):
        a, b = channels([nb_pool[r, 0], nb_pool[r, 1], nb_pool[r, 2]])
        ndm.append(a); nds.append(b)
    ndm, nds = np.array(ndm), np.array(nds)
    diff_r = float(dmu[jj] - ds[jj])
    diff_avg = float(np.mean(dmu[sel] - ds[sel]))
    nd = ndm[:, jj] - nds[:, jj]
    nd_avg = (ndm[:, sel] - nds[:, sel]).mean(axis=1)
    tot = dmu[jj] + ds[jj]
    bdiff = []
    for i in L.INSTS:
        blk = min(L.N1_BLOCK, rho_anchor[i]["full"].shape[0] // 2)
        bmf = L.batch_means(rho_anchor[i]["full"], blk)
        bmm = L.batch_means(rho_anchor[i]["mu"], blk)
        bms_ = L.batch_means(rho_anchor[i]["s"], blk)
        for b in range(bmf.shape[0]):
            a_, b_ = channels([bmf[b], bmm[b], bms_[b]])
            bdiff.append(a_[jj] - b_[jj])
    lo4, hi4, nb4 = L.t_interval(bdiff)
    out["P4"] = dict(
        delta_mu=dmu.tolist(), delta_s=ds.tolist(),
        delta_mu_T100=float(dmu[jj]), delta_s_T100=float(ds[jj]),
        diff_T100=diff_r, diff_avg_63_100_160=diff_avg,
        p_diff_positive=pval_ge(diff_r, nd),
        p_diff_positive_avg=pval_ge(diff_avg, nd_avg),
        placebo_size_diff=loo_size(nd),
        share_s_T100=float(ds[jj] / tot) if tot != 0 else float("nan"),
        share_s_theory=L.a_pred_days("CL", mult)["share_s_theory"],
        n1_ci_diff=[lo4, hi4], n1_nb=nb4,
        by_inst={})
    for k, i in enumerate(L.INSTS):
        a_, b_ = channels([R[i]["full"], R[i]["mu"], R[i]["s"]])
        ni = np.empty(nb.shape[0])
        for r in range(nb.shape[0]):
            u, w = channels([nb[r, k, 0], nb[r, k, 1], nb[r, k, 2]])
            ni[r] = u[jj] - w[jj]
        out["P4"]["by_inst"][i] = dict(delta_mu_T100=float(a_[jj]), delta_s_T100=float(b_[jj]),
                                       diff_T100=float(a_[jj] - b_[jj]),
                                       p_diff_positive=pval_ge(float(a_[jj] - b_[jj]), ni))

    # ---------------- N3 attribution band (primary cost arm only)
    if n3_rho is not None:
        n3p = n3_rho[:, :, 0].mean(axis=1)                 # (nrep, var, T)
        a3 = np.array([a_hat_of(n3p[r, 0])[0] for r in range(n3p.shape[0])])
        s3 = np.array([a_hat_of(n3p[r, 0])[1] for r in range(n3p.shape[0])])
        d3 = []
        w3 = []
        for r in range(n3p.shape[0]):
            a_, b_ = channels([n3p[r, 0], n3p[r, 1], n3p[r, 2]])
            d3.append(a_[jj] - b_[jj])
            ss = {k: L.fit_curve(n3p[r, 0], L.T_GRID, k)["sse"] for k in L.FORMS}
            w3.append(min(ss, key=ss.get))
        qs = (.05, .25, .5, .75, .95)
        out["N3"] = dict(
            rho_q={str(q): np.quantile(n3p[:, 0], q, axis=0).tolist() for q in qs},
            frac_rho_positive=np.mean(n3p[:, 0] > 0, axis=0).tolist(),
            a_hat_q=[float(np.nanquantile(a3, q)) for q in qs],
            slope_q=[float(np.quantile(s3, q)) for q in qs],
            frac_slope_negative=float(np.mean(s3 < 0)),
            diff_T100_q=[float(np.quantile(d3, q)) for q in qs],
            frac_diff_positive=float(np.mean(np.array(d3) > 0)),
            sse_winner_counts={k: int(sum(w == k for w in w3)) for k in L.FORMS},
            by_inst_rho_q={i: {str(q): np.quantile(n3_rho[:, k, 0, 0], q, axis=0).tolist()
                               for q in (.05, .5, .95)} for k, i in enumerate(L.INSTS)})
    return out


def main():
    L.NREP_N2 = int(os.environ.get("P7_NREP", L.NREP_N2))
    L.NREP_N3 = int(os.environ.get("P7_NREP", L.NREP_N3))
    workers = int(os.environ.get("P7_WORKERS", max(1, (os.cpu_count() or 4) - 1)))
    print(f"workers={workers}  seed={L.SEED}", flush=True)
    S = {i: L.get_sample(i) for i in L.INSTS}
    anch = {i: L.anchors_for(S[i]["n"]) for i in L.INSTS}

    # ---- real data, all cost arms
    real = {}
    for a, mult in enumerate(L.COST_ARMS):
        real[a] = {}
        for i in L.INSTS:
            G = L.run_grid_custom(S[i]["x"], anch[i], L.T_GRID, L.TAU,
                                  L.ctilde_of(i, mult), S[i]["hand"], variants=VARIANTS)
            real[a][i] = {v: G[v] / L.SCREEN[i]["s"] for v in VARIANTS}
    print("real data done", flush=True)

    n2 = run_null("N2", L.NREP_N2, workers)
    print("N2 done", flush=True)
    n3 = run_null("N3", L.NREP_N3, workers)
    print("N3 done", flush=True)

    res = dict(meta=dict(seed=L.SEED, T_grid=L.T_GRID, tau=L.TAU, step=L.STEP,
                         nrep_N2=L.NREP_N2, nrep_N3=L.NREP_N3,
                         cost_arms=L.COST_ARMS, sample="primary (held-out last 60%)",
                         anchors={i: len(anch[i]) for i in L.INSTS},
                         anchors_total=int(sum(len(anch[i]) for i in L.INSTS)),
                         dates={i: f"{S[i]['dates'][0].date()}..{S[i]['dates'][-1].date()}"
                                for i in L.INSTS},
                         screening={i: L.SCREEN[i] for i in L.INSTS},
                         ctilde={i: L.ctilde_of(i) for i in L.INSTS}),
               arms={})
    for a, mult in enumerate(L.COST_ARMS):
        res["arms"][str(mult)] = stats_for_arm(real[a], n2, a, mult,
                                               n3_rho=n3 if a == 0 else None)
    os.makedirs(L.RESULTS, exist_ok=True)
    with open(os.path.join(L.RESULTS, "primary_results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    np.savez_compressed(os.path.join(L.RESULTS, "primary_per_anchor.npz"),
                        **{f"{i}_{v}_arm{a}": real[a][i][v]
                           for a in real for i in L.INSTS for v in VARIANTS},
                        n2_summary=n2, n3_summary=n3)

    p = res["arms"]["1.0"]
    print("\n=== PRIMARY COST ARM ===")
    print("rho_bar(T)      ", np.round(p["rho_pooled"]["full"], 6))
    print("P1 p_holm       ", np.round(p["P1"]["p_holm"], 4),
          " rejects:", p["P1"]["n_reject_holm"], "/8;  insts>=6/8:",
          p["P1"]["n_inst_reject_ge6of8"])
    print("P2a slope       ", f"{p['P2']['slope']:.6g}  p={p['P2']['p_slope_negative']:.4f}"
          f"  a_hat={p['P2']['a_hat']:.1f}d  winner={p['P2']['sse_winner']}")
    print("P3 ratios       ", np.round(p["P3"]["ratios"], 3),
          " median", round(p["P3"]["pooled_median_ratio"], 3), " CI", np.round(p["P3"]["n1_ci"], 3))
    print("P4 dmu,ds@100   ", f"{p['P4']['delta_mu_T100']:.6g} {p['P4']['delta_s_T100']:.6g}"
          f"  diff p={p['P4']['p_diff_positive']:.4f}")
    print("N3 rho median   ", np.round(p["N3"]["rho_q"]["0.5"], 6))
    return 0


if __name__ == "__main__":
    sys.exit(main())
