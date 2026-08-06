"""Problem 7 applied test -- ROBUSTNESS ARMS (pre-registration section 9).

All ten arms.  These are reported always and CANNOT upgrade the primary verdict.
Each arm reports the pooled scale-free curve rho_bar(T), the P2a slope and a_hat, the
P3 ratios, and the N1 (batch-means Student-t, n_b = 2 per instrument) interval on the
level.  The N2 placebo is re-run only for arm 5 (the screening-sample replication),
which is the one arm that is a genuine second sample rather than a re-specification.

Writes applications/problem7_statarb/results/robustness_results.json
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import p7_realtest_lib as L
from p7_realtest_main import a_hat_of, pval_ge, pval_le, VARIANTS

_REPL = None


# --------------------------------------------------------------------- helpers
def lrv_bartlett(x, K=250):
    z = x - x.mean()
    n = z.size
    g0 = float(np.dot(z, z) / n)
    tot = g0
    for k in range(1, K + 1):
        tot += 2 * (1 - k / (K + 1)) * float(np.dot(z[:-k], z[k:]) / n)
    return tot, g0


def _fit(curve, T_grid, fit_T_min=None):
    """(a_hat, slope, intercept) of the OLS of `curve` on (1, 1/T), optionally T >= min."""
    Tf = [t for t in T_grid if fit_T_min is None or t >= fit_T_min]
    jf = [T_grid.index(t) for t in Tf]
    f = L.fit_curve(np.asarray(curve, float)[jf], Tf, "inv_T")
    return f["a_hat"], f["slope"], f["intercept"]


def arm(name, insts, sample="primary", spread="dollar", mult=1.0, tau=L.TAU,
        step=L.STEP, estimator="moment", handover_rule="carry", T_grid=None,
        anchor_filter=None, scale=None, keff=None, ct_override=None, fit_T_min=None):
    """Run one robustness arm and return its summary."""
    T_grid = T_grid or L.T_GRID
    per, rho_all, ratios, anchors_n = {}, [], [], {}
    for i in insts:
        S = L.get_sample(i, sample, spread)
        anc = L.anchors_for(S["n"], max(T_grid), tau, step)
        if anchor_filter is not None:
            anc = [e for e in anc if anchor_filter(i, S, e, tau)]
        if len(anc) < 4:
            continue
        ct = ct_override(i) if ct_override else L.ctilde_of(i, mult)
        G = L.run_grid_custom(S["x"], anc, T_grid, tau, ct, S["hand"],
                              estimator=estimator, handover_rule=handover_rule,
                              variants=VARIANTS)
        sc = scale(i, S) if scale else L.SCREEN[i]["s"]
        rho = {v: G[v] / sc for v in VARIANTS}
        cur = rho["full"].mean(axis=0)
        ah, sl, ic = _fit(cur, T_grid, fit_T_min)
        blk = min(L.N1_BLOCK, rho["full"].shape[0] // 2)
        ci = L.batch_t(rho["full"], blk) if blk >= 1 else None
        ap = (L.a_pred_days(i, mult, keff=keff(i) if keff else None)["a_pred"]
              if spread == "dollar" else np.nan)
        per[i] = dict(rho=cur.tolist(), a_hat=float(ah), slope=float(sl),
                      intercept=float(ic), a_pred=float(ap),
                      ratio=float(ah / ap) if np.isfinite(ap) else np.nan,
                      n_anchors=len(anc),
                      n1_lo=ci[0].tolist() if ci else None,
                      n1_hi=ci[1].tolist() if ci else None,
                      n1_nb=ci[2] if ci else None)
        rho_all.append(cur)
        if np.isfinite(ap):
            ratios.append(ah / ap)
        anchors_n[i] = len(anc)
    pooled = np.mean(rho_all, axis=0)
    ah, sl, ic = _fit(pooled, T_grid, fit_T_min)
    sse = {k: L.fit_curve(pooled, T_grid, k)["sse"] for k in L.FORMS}
    return dict(name=name, insts=list(per), T_grid=T_grid, tau=tau, step=step, mult=mult,
                estimator=estimator, handover_rule=handover_rule, sample=sample,
                spread=spread, anchors=anchors_n,
                rho_pooled=pooled.tolist(), n_T_rho_positive=int(np.sum(pooled > 0)),
                slope=float(sl), a_hat=float(ah), intercept=float(ic),
                sse_winner=min(sse, key=sse.get),
                pooled_median_ratio=float(np.median(ratios)) if ratios else np.nan,
                ratios=[float(r) for r in ratios], by_inst=per)


# ---------------- arm 5 needs its own N2 placebo (genuine second sample) --------
def _init_repl():
    global _REPL
    _REPL = {i: L.get_sample(i, "screening") for i in L.INSTS}


def _repl_rep(rep):
    rng = np.random.default_rng([L.SEED, 5, rep])
    out = np.empty((len(L.INSTS), len(L.T_GRID)))
    for k, i in enumerate(L.INSTS):
        S = _REPL[i]
        y = L.permute_increments(S["x"], S["hand"], rng)
        anc = L.anchors_for(S["n"])
        G = L.run_grid(y, anc, L.T_GRID, L.TAU, L.ctilde_of(i), fitter=L.fit_moment,
                       handover=S["hand"], variants=("full",))
        out[k] = G["full"].mean(axis=0) / L.SCREEN[i]["s"]
    return rep, out


def replication_null(nrep, workers):
    out = np.empty((nrep, len(L.INSTS), len(L.T_GRID)))
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_repl) as ex:
        for rep, r in ex.map(_repl_rep, range(nrep), chunksize=4):
            out[rep] = r
    return out


def main():
    nrep = int(os.environ.get("P7_NREP", 999))
    workers = int(os.environ.get("P7_WORKERS", max(1, (os.cpu_count() or 4) - 1)))
    R = {}

    # --- 1. evaluation horizon
    for tau in (252, 756):
        R[f"1_tau{tau}"] = arm(f"tau={tau}", L.INSTS, tau=tau)
    # --- 2. exact AR(1) MLE, handover pairs dropped
    R["2_ar1_mle"] = arm("AR(1) MLE estimator", L.INSTS, estimator="ar1")
    # --- 3. forced liquidation at every roll
    R["3_forced_roll"] = arm("forced liquidation at roll", L.INSTS, handover_rule="forced")
    # --- 4. cost arms (level curves; the primary run has the full statistics)
    for m in (0.5, 2.0, 4.0):
        R[f"4_cost{m}x"] = arm(f"cost {m}x", L.INSTS, mult=m)
    # --- 5. replication on the screening 40 %
    R["5_replication_screening"] = arm("screening-sample replication", L.INSTS,
                                       sample="screening")
    # --- 6. anchor step
    for st in (5, 63):
        R[f"6_step{st}"] = arm(f"anchor step {st}", L.INSTS, step=st)
    # --- 7. era split and 2020 exclusion
    med = {}
    for i in L.INSTS:
        S = L.get_sample(i)
        a = L.anchors_for(S["n"])
        med[i] = int(np.median(a))
    R["7_era_early"] = arm("era: early half", L.INSTS,
                           anchor_filter=lambda i, S, e, t: e <= med[i])
    R["7_era_late"] = arm("era: late half", L.INSTS,
                          anchor_filter=lambda i, S, e, t: e > med[i])

    def not2020(i, S, e, t):
        d = S["dates"][e:e + t]
        return not ((d.year == 2020).any())
    R["7_excl2020"] = arm("2020 evaluation windows excluded", L.INSTS,
                          anchor_filter=not2020)
    # --- 8. log(c2/c1) for HO/RB/NG
    logs = {}
    for i in ("HO", "RB", "NG"):
        raw = L.load_raw(i)
        n = len(raw); sn = int(round(L.SCREEN_FRAC * n))
        d = raw.iloc[:sn]
        lg = np.log(d["c2"].values / d["c1"].values)
        lrv, g0 = lrv_bartlett(lg)
        logs[i] = dict(s=float(np.std(lg, ddof=1)),
                       keff=float(2 * g0 / lrv),
                       price=float(np.mean(d["c1"].values)))
    R["8_log_spread"] = arm("log(c2/c1) spread", ["HO", "RB", "NG"], spread="log",
                            scale=lambda i, S: logs[i]["s"],
                            ct_override=lambda i: L.ctilde_of(i) / logs[i]["price"])
    R["8_log_spread"]["log_params"] = logs
    # --- 9. kappa_eff bandwidth (affects a_pred / P3 only)
    prim = R.setdefault("0_primary_reference", arm("primary reference", L.INSTS))
    R["9_bandwidth"] = {}
    for K in (63, 126, 250, 500):
        rr = {i: prim["by_inst"][i]["a_hat"] / L.a_pred_days(i, 1.0, keff=L.KEFF_BW[i][K])["a_pred"]
              for i in L.INSTS}
        R["9_bandwidth"][str(K)] = dict(ratios=rr, median=float(np.median(list(rr.values()))))
    # --- 10. curve fit restricted to T >= 100
    R["10_fit_T_ge_100"] = arm("fit restricted to T>=100", L.INSTS, fit_T_min=100)

    # --- N2 placebo for the replication arm
    nullr = replication_null(nrep, workers)
    rep = R["5_replication_screening"]
    pool_real = np.array(rep["rho_pooled"])
    npool = nullr.mean(axis=1)
    p = np.array([pval_ge(pool_real[j], npool[:, j]) for j in range(len(L.T_GRID))])
    sl_null = np.array([a_hat_of(npool[r])[1] for r in range(npool.shape[0])])
    rep["N2"] = dict(nrep=nrep, p_raw=p.tolist(), p_holm=L.holm(p).tolist(),
                     n_reject_holm=int(np.sum(L.holm(p) < 0.05)),
                     p_slope_negative=pval_le(rep["slope"], sl_null),
                     by_inst={i: dict(p_raw=[pval_ge(rep["by_inst"][i]["rho"][j],
                                                     nullr[:, k, j])
                                             for j in range(len(L.T_GRID))])
                              for k, i in enumerate(L.INSTS)})
    for i in L.INSTS:
        pr = np.array(rep["N2"]["by_inst"][i]["p_raw"])
        rep["N2"]["by_inst"][i]["n_reject_holm"] = int(np.sum(L.holm(pr) < 0.05))

    os.makedirs(L.RESULTS, exist_ok=True)
    with open(os.path.join(L.RESULTS, "robustness_results.json"), "w") as fh:
        json.dump(R, fh, indent=1, default=float)

    print(f"{'arm':34s} {'n_rho>0':>7s} {'slope':>11s} {'a_hat':>8s} {'medratio':>9s}"
          f"  rho_bar(T=40..1000)")
    for k in sorted(R):
        v = R[k]
        if not isinstance(v, dict) or "rho_pooled" not in v:
            continue
        print(f"{k:34s} {v['n_T_rho_positive']:7d} {v['slope']:11.4g} {v['a_hat']:8.2f}"
              f" {v['pooled_median_ratio']:9.3f}  "
              + " ".join(f"{x:+.4f}" for x in v["rho_pooled"]))
    print("\narm 9 (kappa_eff bandwidth) pooled median P3 ratio:",
          {k: round(v["median"], 3) for k, v in R["9_bandwidth"].items()})
    print("arm 5 replication N2:", "holm rejects", rep["N2"]["n_reject_holm"], "/8;",
          "slope p", round(rep["N2"]["p_slope_negative"], 4))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
