"""
Matched Model-M nulls N1-N5, the blocking validation gates V6/V7/V8, and the
added gate V9.

Every null is a simulation of Model M at the pair's own measured parameters,
run through the IDENTICAL estimator and the IDENTICAL anchor geometry as the
real data (same n, same held-out boundary, same 7-day anchor step, same
T_L = min(1800 d, e) rule, same four spans, same tau).  No null is a resampling
of real levels.

  N1  matched          chi = chi_hat
  N2  chi-blind        chi = 0 in the data generation, regressor held at the
                       real measured chi_hat (the null for prediction (ii))
  N3  beta known       the OP1-only model.  Paired by construction: the OP1 arm
                       of N1 IS N3, and D_trip is identically 0 under it.
  N4  two-component    x = sqrt(w) OU(k_f) + sqrt(1-w) OU(k_s) fitted to the
                       pair's own screening ACF ladder.  Attribution only.
  N5  beta0-drift      beta0 a random walk calibrated to the pair's measured
                       Z_beta excess over its OWN N1 median.
  V9  (ADDED, not pre-registered) the G7 pass rate under exact Model M, i.e.
                       what fraction of anchors an exactly-cointegrated pair
                       with this pair's own kappa would pass.

Resource discipline (pre-registration section 6.5): vectorised, chunked, no
multiprocessing at all, float32 for stored null arrays, float64 for every
regression on levels.  Peak RSS measured and printed.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_eg import eg_pvalue  # noqa: E402
from p7_rp_lib import (BARS_PER_DAY, G1_CONST, G3_CONST, Prefix,  # noqa: E402
                       anchor_stats, d_trip_terms, simulate_modelM)
from p7_rp_real import FEE, OUTD, SPANS_D, load_pair  # noqa: E402

SEED = 20260812
TAU_B = 28 * BARS_PER_DAY
STEP_B = 7 * BARS_PER_DAY
TL_B = 1800 * BARS_PER_DAY
TMAX_B = 730 * BARS_PER_DAY
NBLOCK = 3


def rss_mb():
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1e6
    except Exception:                                           # noqa: BLE001
        return float("nan")


def z_beta_sim(PA, PB, lo, hi, chi, nblock=NBLOCK):
    nb = (hi - lo) // nblock
    betas, sds = [], []
    for k in range(nblock):
        a, b = lo + k * nb, lo + (k + 1) * nb
        y, x = PA[a:b], PB[a:b]
        xc = x - x.mean()
        bb = float(xc @ (y - y.mean())) / float(xc @ xc)
        r = y - bb * x
        r = r - r.mean()
        sb = float(r.std(ddof=1))
        rho = float(r[:-1] @ r[1:]) / float(r[:-1] @ r[:-1])
        kb = -np.log(min(max(rho, 1e-9), 1 - 1e-12))
        sBb = float(np.diff(x).std(ddof=1))
        G2b = (1 - chi ** 2) * G1_CONST + chi ** 2 * G3_CONST / 4
        betas.append(bb)
        sds.append(sb * np.sqrt(2 * G2b) / (sBb * np.sqrt(max(kb, 1e-9)) * nb))
    return float(np.std(betas, ddof=1) / np.mean(sds))


def rep_stats(PA1, PB1, anchors, spans_b, c_screen, want_g7=False,
              want_zbeta=False, ns=None, n=None):
    """All per-replication aggregates from ONE simulated (PA, PB) path."""
    P = Prefix(PA1, PB1)
    out = {}
    if want_g7:
        ok = np.ones(anchors.size, dtype=bool)
        for j, e in enumerate(anchors):
            a = int(e) - TMAX_B
            y, x = P.PA[a:e], P.PB[a:e]
            p, _ = eg_pvalue(y, x)
            if not (p <= 0.05):
                ok[j] = False
                continue
            d = np.diff(x)
            if abs(d.mean()) * np.sqrt(d.size) / d.std(ddof=1) > 1.5:
                ok[j] = False
                continue
            xc = x - x.mean()
            b = float(xc @ (y - y.mean())) / float(xc @ xc)
            s = float((y - b * x).std(ddof=1))
            cl = 2.0 * FEE * (1.0 + abs(b)) / s
            if not (c_screen / 3.0 <= cl <= 3.0 * c_screen):
                ok[j] = False
        out["g7_frac"] = float(ok.mean())
        out["g7_eg_frac"] = np.nan
    for Td, n_T in zip(SPANS_D, spans_b):
        st = anchor_stats(P, anchors, n_T, TL_B, TAU_B)
        per, quad, cross = d_trip_terms(st, n_T=n_T)
        e2 = st["e_hat"] ** 2
        kap, sb, sl = np.median(st["kappa"]), np.median(st["sigB"]), \
            np.median(st["s_L"])
        out[f"D{Td}"] = float(per.mean())
        out[f"Dq{Td}"] = float(quad.mean())
        out[f"Dc{Td}"] = float(cross.mean())
        out[f"e2_{Td}"] = float(e2.mean())
        out[f"G2_{Td}"] = float(e2.mean() * sb ** 2 * kap * n_T ** 2
                                / (2.0 * sl ** 2))
        out[f"rw_{Td}"] = float(np.mean(st["rw"]))
        out[f"kap_{Td}"] = float(kap)
        if Td == 224:
            out["per_anchor_D224"] = per.astype(np.float32)
    if want_zbeta:
        out["z_beta"] = z_beta_sim(P.PA, P.PB, ns, n, 0.0)
    return out


def run_null(rng, cal, anchors, spans_b, reps, c_screen, chunk=40,
             want_g7=False, want_zbeta=False, ns=None, n=None, label=""):
    keys = None
    acc = {}
    pa = []
    t0 = time.time()
    done = 0
    while done < reps:
        k = min(chunk, reps - done)
        PA, PB = simulate_modelM(rng, k, n, cal["kappa"], cal["s"], cal["sigB"],
                                 cal["chi"], driftB=cal["driftB"],
                                 beta0_rw_sd=cal.get("beta0_rw_sd", 0.0),
                                 two_comp=cal.get("two_comp"))
        for i in range(k):
            r = rep_stats(PA[i], PB[i], anchors, spans_b, c_screen,
                          want_g7=want_g7, want_zbeta=want_zbeta, ns=ns, n=n)
            if keys is None:
                keys = [q for q in r if q != "per_anchor_D224"]
                acc = {q: [] for q in keys}
            for q in keys:
                acc[q].append(r[q])
            pa.append(r["per_anchor_D224"])
        done += k
        del PA, PB
        if label and (done % (chunk * 5) == 0 or done >= reps):
            print(f"      {label} {done}/{reps}  {time.time()-t0:.0f}s  "
                  f"rss {rss_mb():.0f} MB", flush=True)
    res = {q: np.asarray(acc[q], dtype=np.float64) for q in keys}
    res["per_anchor_D224"] = np.stack(pa).astype(np.float32)
    return res


def fit_two_component(ladder, hs=(1, 6, 24, 72, 168, 720, 2160)):
    """Fit w, k_f, k_s to an ACF ladder given as {h: kappa_h}."""
    tgt = np.array([np.exp(-ladder[str(h)] * h) for h in hs])
    hh = np.array(hs, dtype=float)
    best, bw, bf, bs = np.inf, 0.5, 0.01, 1e-4
    for w in np.linspace(0.05, 0.95, 19):
        for kf in np.geomspace(1e-3, 0.5, 25):
            for ks in np.geomspace(1e-6, 5e-3, 25):
                m = w * np.exp(-kf * hh) + (1 - w) * np.exp(-ks * hh)
                e = float(((m - tgt) ** 2).sum())
                if e < best:
                    best, bw, bf, bs = e, w, kf, ks
    return dict(w=float(bw), kappa_f=float(bf), kappa_s=float(bs),
                sse=float(best))


def main():
    reps_main = int(os.environ.get("RP_REPS", 2000))
    reps_small = int(os.environ.get("RP_REPS_SMALL", 400))
    reps_g7 = int(os.environ.get("RP_REPS_G7", 150))
    real = json.load(open(os.path.join(OUTD, "rp_real.json")))
    spans_b = [d * BARS_PER_DAY for d in SPANS_D]
    out = {"seed": SEED, "reps": dict(main=reps_main, small=reps_small,
                                      g7=reps_g7), "pairs": {}}
    for key, rec in real["pairs"].items():
        n, ns = rec["n"], rec["held_out_start"]
        anchors = np.arange(ns, n - TAU_B + 1, STEP_B, dtype=np.int64)
        c_screen = rec["c_screen"]
        cal = dict(kappa=rec["kappa_full"], s=rec["s_full"],
                   sigB=rec["sigB_full"], chi=rec["chi_full"],
                   driftB=rec["driftB_full"])
        print(f"\n=== {key}  N1 at kappa={cal['kappa']:.5f} s={cal['s']:.3f} "
              f"chi={cal['chi']:+.3f} sigB={cal['sigB']:.5f} "
              f"drift={cal['driftB']:+.2e}", flush=True)
        rng = np.random.default_rng(SEED + abs(hash(key)) % 100000)
        pr = {"cal_N1": cal}
        t0 = time.time()
        n1 = run_null(rng, cal, anchors, spans_b, reps_main, c_screen,
                      want_zbeta=True, ns=ns, n=n, label="N1")
        pr["N1"] = summarise(n1)
        pr["N1_zbeta"] = dict(med=float(np.median(n1["z_beta"])),
                              q95=float(np.quantile(n1["z_beta"], .95)),
                              q99=float(np.quantile(n1["z_beta"], .99)))
        cal2 = dict(cal, chi=0.0)
        n2 = run_null(rng, cal2, anchors, spans_b, reps_main, c_screen,
                      ns=ns, n=n, label="N2")
        pr["N2"] = summarise(n2)
        # ---- V6 coverage of the batch-means construction on N1 -------------
        pr["V6"] = v6_coverage(n1["per_anchor_D224"], rng)
        # ---- N4 two-component ---------------------------------------------
        tc = fit_two_component(rec["kappa_ladder_heldout"])
        cal4 = dict(cal, two_comp=(tc["w"], tc["kappa_f"], tc["kappa_s"]))
        n4 = run_null(rng, cal4, anchors, spans_b, reps_small, c_screen,
                      ns=ns, n=n, label="N4")
        pr["N4_fit"] = tc
        pr["N4"] = summarise(n4)
        # ---- N5 beta0-drift, calibrated to the pair's OWN N1 Z_beta median --
        zb_real = rec["z_beta_heldout"]
        zb_null = pr["N1_zbeta"]["med"]
        sd_b0, zb_ach, grid = calibrate_n5(rng, cal, anchors, spans_b, c_screen,
                                           ns, n, zb_real, zb_null)
        pr["N5_cal"] = dict(z_beta_real=zb_real, z_beta_N1_med=zb_null,
                            beta0_rw_sd=sd_b0, z_beta_achieved=zb_ach,
                            grid=grid)
        if sd_b0 > 0:
            cal5 = dict(cal, beta0_rw_sd=sd_b0)
            n5 = run_null(rng, cal5, anchors, spans_b, reps_small, c_screen,
                          ns=ns, n=n, label="N5")
            pr["N5"] = summarise(n5)
        else:
            pr["N5"] = None
        # ---- N5r: reference drift null at Z_beta = 2.0, for V7's power ------
        sd_ref, zr, gr = calibrate_n5(rng, cal, anchors, spans_b, c_screen, ns,
                                      n, 2.0, zb_null)
        cal5r = dict(cal, beta0_rw_sd=sd_ref)
        n5r = run_null(rng, cal5r, anchors, spans_b, reps_small, c_screen,
                       ns=ns, n=n, label="N5r")
        pr["N5r_cal"] = dict(target=2.0, beta0_rw_sd=sd_ref, achieved=zr,
                             grid=gr)
        pr["N5r"] = summarise(n5r)
        # ---- V9: the G7 pass rate under exact Model M ----------------------
        n1g = run_null(rng, cal, anchors, spans_b, reps_g7, c_screen,
                       want_g7=True, ns=ns, n=n, label="V9")
        pr["V9"] = dict(g7_frac_mean=float(n1g["g7_frac"].mean()),
                        g7_frac_q05=float(np.quantile(n1g["g7_frac"], .05)),
                        g7_frac_med=float(np.median(n1g["g7_frac"])),
                        g7_frac_q95=float(np.quantile(n1g["g7_frac"], .95)),
                        reps=int(n1g["g7_frac"].size),
                        real=rec["admissible_frac"])
        print(f"    V9  G7 pass rate under exact Model M @ held-out kappa: "
              f"{pr['V9']['g7_frac_med']:.3f} "
              f"[{pr['V9']['g7_frac_q05']:.3f},{pr['V9']['g7_frac_q95']:.3f}]  "
              f"vs REAL {rec['admissible_frac']:.3f}", flush=True)
        # V9b: the same, at the SCREENING parameters -- i.e. at the kappa the
        # gate was calibrated on, before any out-of-sample decay
        cal_s = dict(kappa=rec["kappa_screen"], s=rec["s_screen"],
                     sigB=rec["sigB_screen"], chi=rec["chi_screen"],
                     driftB=rec["driftB_full"])
        n1gs = run_null(rng, cal_s, anchors, spans_b, reps_g7, c_screen,
                        want_g7=True, ns=ns, n=n, label="V9b")
        pr["V9b"] = dict(cal=cal_s,
                         g7_frac_med=float(np.median(n1gs["g7_frac"])),
                         g7_frac_q05=float(np.quantile(n1gs["g7_frac"], .05)),
                         g7_frac_q95=float(np.quantile(n1gs["g7_frac"], .95)),
                         reps=int(n1gs["g7_frac"].size))
        pr["N1s"] = summarise(n1gs)
        print(f"    V9b G7 pass rate under exact Model M @ SCREENING kappa: "
              f"{pr['V9b']['g7_frac_med']:.3f} "
              f"[{pr['V9b']['g7_frac_q05']:.3f},{pr['V9b']['g7_frac_q95']:.3f}]",
              flush=True)
        np.savez_compressed(
            os.path.join(OUTD, f"rp_null_{key.replace('/','_')}.npz"),
            **{f"N1_{k}": v for k, v in n1.items() if k != "per_anchor_D224"},
            **{f"N2_{k}": v for k, v in n2.items() if k != "per_anchor_D224"},
            N1_per_anchor_D224=n1["per_anchor_D224"])
        out["pairs"][key] = pr
        print(f"    pair done in {time.time()-t0:.0f}s, rss {rss_mb():.0f} MB",
              flush=True)
        json.dump(out, open(os.path.join(OUTD, "rp_nulls.json"), "w"), indent=1,
                  default=float)
    print("wrote rp_nulls.json")


def summarise(d):
    o = {}
    for k, v in d.items():
        if k == "per_anchor_D224":
            continue
        o[k] = dict(mean=float(np.mean(v)), med=float(np.median(v)),
                    q01=float(np.quantile(v, .01)),
                    q05=float(np.quantile(v, .05)),
                    q95=float(np.quantile(v, .95)),
                    q99=float(np.quantile(v, .99)),
                    sd=float(np.std(v, ddof=1)), n=int(v.size))
    # P1 slope of ln mean(e^2) on ln T, per replication
    lt = np.log(np.array([d * BARS_PER_DAY for d in SPANS_D], dtype=float))
    ltc = lt - lt.mean()
    E = np.stack([np.log(np.maximum(d[f"e2_{Td}"], 1e-300)) for Td in SPANS_D])
    sl = (ltc[:, None] * (E - E.mean(axis=0))).sum(axis=0) / (ltc * ltc).sum()
    o["P1_slope"] = dict(mean=float(sl.mean()), med=float(np.median(sl)),
                         q05=float(np.quantile(sl, .05)),
                         q95=float(np.quantile(sl, .95)),
                         q01=float(np.quantile(sl, .01)),
                         q99=float(np.quantile(sl, .99)),
                         sd=float(np.std(sl, ddof=1)), n=int(sl.size))
    return o


def v6_coverage(per_anchor, rng, levels=(2, 3, 4, 6, 8, 12)):
    """Measured coverage of the 90 % batch-means interval for D_trip at the real
    overlapping-anchor geometry.  PASS = coverage in [0.85, 0.95]."""
    from scipy.stats import t as tdist
    truth = float(per_anchor.mean())
    out = {}
    for n_b in levels:
        cov = 0
        for r in range(per_anchor.shape[0]):
            bm = np.array([b.mean() for b in
                           np.array_split(per_anchor[r].astype(np.float64), n_b)])
            m, sd = bm.mean(), bm.std(ddof=1)
            h = tdist.ppf(0.95, n_b - 1) * sd / np.sqrt(n_b)
            if m - h <= truth <= m + h:
                cov += 1
        out[str(n_b)] = cov / per_anchor.shape[0]
    ok = [int(k) for k, v in out.items() if 0.85 <= v <= 0.95]
    return dict(truth=truth, coverage=out, passing_n_b=ok,
                selected=int(ok[0]) if ok else None)


def calibrate_n5(rng, cal, anchors, spans_b, c_screen, ns, n, target, base,
                 reps=60):
    """Find the beta0 random-walk sd whose simulated Z_beta matches `target`."""
    if target <= base:
        return 0.0, base, []
    # scale: beta0 wanders by sd*sqrt(n_block) over a block; Z_beta ~ ratio of
    # that to Prop-1's predicted dispersion.  Bracket geometrically.
    grid = []
    lo, hi = 1e-9, 1e-3
    for sd in np.geomspace(lo, hi, 10):
        zs = []
        c5 = dict(cal, beta0_rw_sd=float(sd))
        done = 0
        while done < reps:
            k = min(20, reps - done)
            PA, PB = simulate_modelM(rng, k, n, c5["kappa"], c5["s"],
                                     c5["sigB"], c5["chi"],
                                     driftB=c5["driftB"],
                                     beta0_rw_sd=c5["beta0_rw_sd"])
            for i in range(k):
                zs.append(z_beta_sim(PA[i], PB[i], ns, n, 0.0))
            done += k
            del PA, PB
        grid.append((float(sd), float(np.median(zs))))
        if grid[-1][1] > target * 1.5:
            break
    xs = np.array([g[0] for g in grid])
    ys = np.array([g[1] for g in grid])
    if ys.max() < target:
        return float(xs[-1]), float(ys[-1]), grid
    j = int(np.argmax(ys >= target))
    if j == 0:
        return float(xs[0]), float(ys[0]), grid
    w = (target - ys[j - 1]) / (ys[j] - ys[j - 1])
    sd = float(np.exp(np.log(xs[j - 1]) + w * (np.log(xs[j]) - np.log(xs[j - 1]))))
    return sd, float(target), grid


if __name__ == "__main__":
    main()
