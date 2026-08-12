"""
Problem 9, Gate 4 -- the classical control, run FIRST and costing zero QPU-seconds.

Problem 8's central methodological lesson was that a quantum method must be
benchmarked against the classical method actually in use, not a strawman
(there, block Gibbs).  The analogue here: before asking whether QAE could
resolve a null tail at p ~ 1e-3 to 1e-4, ask whether a variance-reduced or
extrapolated CLASSICAL estimator already can.  Survey section 7.3 Gate 4 calls this
"the highest-value item in the list".

WHAT THIS DOES.
  1. Generates a large reference sample of the real problem-7 N1 null for the
     tightest-tailed pair at the primary span (the same Model-M simulation, the
     same estimator, the same anchor geometry) -- big enough that its own
     empirical tail is ground truth at the 1e-3 level.
  2. Splits it into disjoint 2 000-replication blocks -- the budget the study
     actually spent -- and on each block estimates the tail probability at
     several thresholds by
        (a) the naive empirical tail  (which cannot resolve below 1/(R+1)), and
        (b) a peaks-over-threshold generalised-Pareto extrapolation, the
            standard device for permutation p-values (Knijnenburg et al.,
            Bioinformatics 25:i161, 2009).
  3. Measures each estimator's bias and spread against the reference, and
     converts the spread into the number of naive replications that would be
     needed to match it.  That ratio is the CLASSICAL speedup, obtained with no
     quantum computer, no new theory and no risk.

Run:  python p9_control.py [n_reference_replications]
Writes results/p9_control.json (+ p9_control_draws.npz)
"""
import json
import math
import os
import sys
import time

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "research", "problem7_statarb"))
RESD = os.path.join(HERE, "results")
P7D = os.path.join(ROOT, "applications", "problem7_statarb_realpair", "results")

BARS_PER_DAY = 24
SPANS_D = [112, 224, 448, 730]
TAU_B = 28 * BARS_PER_DAY
STEP_B = 7 * BARS_PER_DAY
TL_B = 1800 * BARS_PER_DAY
TMAX_B = 730 * BARS_PER_DAY
PRIMARY_TD = 224
SEED = 20260812 + 9
CHUNK = 25
Z975 = 1.959963984540054


def build_null_sample(pair, n_reps, seed=SEED):
    from p7_rp_lib import Prefix, anchor_stats, d_trip_terms, simulate_modelM
    nulls = json.load(open(os.path.join(P7D, "rp_nulls.json")))
    cal = nulls["pairs"][pair]["cal_N1"]
    real = json.load(open(os.path.join(P7D, "rp_real.json")))
    n_bars = int(real["pairs"][pair]["n"])
    npz_real = np.load(os.path.join(P7D, f"rp_real_{pair.replace('/', '_')}.npz"))
    anchors = np.asarray(npz_real["anchors"], dtype=np.int64)
    n_T = PRIMARY_TD * BARS_PER_DAY
    n_L = min(TL_B, n_bars)

    rng = np.random.default_rng(seed)
    vals = np.empty(n_reps, dtype=np.float64)
    t0 = time.perf_counter()
    done = 0
    while done < n_reps:
        c = min(CHUNK, n_reps - done)
        PA, PB = simulate_modelM(rng, c, n_bars, cal["kappa"], cal["s"],
                                 cal["sigB"], cal["chi"], driftB=cal["driftB"])
        for r in range(c):
            P = Prefix(PA[r], PB[r])
            st = anchor_stats(P, anchors, n_T, n_L, TAU_B)
            per, _, _ = d_trip_terms(st, n_T=n_T)
            vals[done + r] = float(np.mean(per))
        done += c
        if done % 5000 == 0:
            el = time.perf_counter() - t0
            print(f"    {done}/{n_reps}  {el:.0f}s  ({el/done*1e3:.1f} ms/rep)",
                  flush=True)
    return vals, dict(n_bars=n_bars, n_anchors=int(anchors.size),
                      seconds=time.perf_counter() - t0, cal=cal)


def cf_tail(draws, x):
    """P(X >= x) by a Cornish-Fisher (Edgeworth) expansion of the whole null.

    D_trip is an average over 171 anchors, so its null is close to -- but not
    exactly -- Gaussian.  This is the cheapest possible parametric tail and is
    included so that the extreme-value fit is not the only classical competitor.
    """
    d = np.asarray(draws, float)
    mu, sd = d.mean(), d.std(ddof=1)
    s, k = float(stats.skew(d)), float(stats.kurtosis(d))
    z = (x - mu) / sd
    # invert the Cornish-Fisher quantile expansion by a short bisection on the
    # standard-normal quantile that maps to z
    lo, hi = -12.0, 12.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        zc = (mid + (mid ** 2 - 1) * s / 6.0 + (mid ** 3 - 3 * mid) * k / 24.0
              - (2 * mid ** 3 - 5 * mid) * s * s / 36.0)
        if zc < z:
            lo = mid
        else:
            hi = mid
    return float(stats.norm.sf(0.5 * (lo + hi))), dict(mode="cornish_fisher",
                                                       skew=s, exkurt=k)


def gpd_tail(draws, x, q_thresh=0.90):
    """P(X >= x) by peaks-over-threshold with a generalised-Pareto tail."""
    draws = np.asarray(draws, float)
    u = float(np.quantile(draws, q_thresh))
    exc = draws[draws > u] - u
    if exc.size < 30 or x <= u:
        k = int((draws >= x).sum())
        return (k + 1.0) / (draws.size + 1.0), dict(mode="empirical", u=u)
    xi, loc, sc = stats.genpareto.fit(exc, floc=0.0)
    pu = exc.size / float(draws.size)
    p = pu * float(stats.genpareto.sf(x - u, xi, loc=0.0, scale=sc))
    return max(p, 0.0), dict(mode="gpd", u=u, xi=xi, scale=sc, p_u=pu,
                             n_exc=int(exc.size))


def main():
    os.makedirs(RESD, exist_ok=True)
    n_ref = int(sys.argv[1]) if len(sys.argv) > 1 else 40000

    tgt = json.load(open(os.path.join(RESD, "p9_target.json")))
    pair = tgt["smallest_tail_pair"]
    obs = tgt["null_tails"][pair][str(PRIMARY_TD)]["obs"]
    print(f"reference null sample: {pair}, span {PRIMARY_TD} d, "
          f"{n_ref} replications, observed D_trip = {obs:.4f}")

    cache = os.path.join(RESD, "p9_control_draws.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        if int(z["draws"].size) >= n_ref:
            draws, meta = z["draws"][:n_ref], json.loads(str(z["meta"]))
            print(f"  (loaded {draws.size} cached draws)")
        else:
            draws, meta = build_null_sample(pair, n_ref)
            np.savez_compressed(cache, draws=draws, meta=json.dumps(meta, default=float))
    else:
        draws, meta = build_null_sample(pair, n_ref)
        np.savez_compressed(cache, draws=draws, meta=json.dumps(meta, default=float))

    out = dict(pair=pair, span_d=PRIMARY_TD, obs_D_trip=obs, n_reference=int(draws.size),
               meta=meta)
    out["seconds_per_replication"] = meta["seconds"] / float(draws.size) \
        if "seconds" in meta else None

    # ---- reference tail, and the thresholds at which we test ----
    ref_sorted = np.sort(draws)[::-1]
    R = draws.size

    def ref_tail(x):
        k = int((draws >= x).sum())
        return (k + 1.0) / (R + 1.0), k

    targets = [1e-2, 3e-3, 1e-3, 5e-4]
    thresholds = []
    for pt in targets:
        idx = max(int(round(pt * R)) - 1, 0)
        thresholds.append(dict(p_target=pt, x=float(ref_sorted[idx]),
                               p_reference=ref_tail(float(ref_sorted[idx]))[0],
                               n_exceed_reference=ref_tail(float(ref_sorted[idx]))[1]))
    out["thresholds"] = thresholds
    out["reference_tail_at_observed"] = ref_tail(obs)[0]

    # ---- block experiment: 2 000-replication blocks, naive vs GPD ----
    B = R // 2000
    blocks = draws[:B * 2000].reshape(B, 2000)
    exp = []
    for th in thresholds:
        x, p_ref = th["x"], th["p_reference"]
        naive, gpd, cf = [], [], []
        for bi in range(B):
            d = blocks[bi]
            k = int((d >= x).sum())
            naive.append((k + 1.0) / 2001.0)
            gpd.append(gpd_tail(d, x)[0])
            cf.append(cf_tail(d, x)[0])
        naive, gpd, cf = np.array(naive), np.array(gpd), np.array(cf)
        rec = dict(p_target=th["p_target"], x=x, p_reference=p_ref, n_blocks=B)
        for nm, v in (("naive", naive), ("gpd", gpd), ("cf", cf)):
            v = np.maximum(v, 1e-12)
            rec[f"{nm}_mean"] = float(v.mean())
            rec[f"{nm}_sd"] = float(v.std(ddof=1))
            rec[f"{nm}_rel_bias"] = float(v.mean() / p_ref - 1.0)
            rec[f"{nm}_rel_rmse"] = float(np.sqrt(np.mean((v / p_ref - 1) ** 2)))
            rec[f"{nm}_rmse_log10"] = float(np.sqrt(np.mean(
                (np.log10(v) - np.log10(p_ref)) ** 2)))
        # theoretical naive relative RMSE at 2 000 replications
        rec["naive_rel_rmse_theory"] = float(math.sqrt((1 - p_ref) / (2000.0 * p_ref)))
        for nm in ("gpd", "cf"):
            r = rec[f"{nm}_rel_rmse"]
            rec[f"N_naive_to_match_{nm}"] = float((1 - p_ref) / (p_ref * r * r)) \
                if r > 0 else float("inf")
            rec[f"speedup_vs_theory_{nm}"] = rec[f"N_naive_to_match_{nm}"] / 2000.0
            rec[f"speedup_vs_measured_naive_{nm}"] = float(
                (rec["naive_rel_rmse"] / r) ** 2) if r > 0 else float("inf")
        rec["classical_speedup_at_2000"] = max(rec["speedup_vs_measured_naive_gpd"],
                                               rec["speedup_vs_measured_naive_cf"])
        exp.append(rec)
    out["block_experiment"] = exp

    # ---- what a full-precision naive run would cost, in hours ----
    spr = tgt["oracle_cost_measured"]["t_replication_s"]
    cost = []
    for pt in (1e-3, 1e-4):
        for rel in (0.10, 0.03):
            N = Z975 ** 2 * (1 - pt) / (pt * rel * rel)
            cost.append(dict(p=pt, rel=rel, N_naive=N, hours_naive=N * spr / 3600.0))
    out["naive_cost"] = cost

    with open(os.path.join(RESD, "p9_control.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)

    print(f"reference: {R} replications, empirical tail at observed = "
          f"{out['reference_tail_at_observed']:.5f}")
    print(f"blocks of 2 000: B = {B}")
    for r in exp:
        print(f"  p_ref={r['p_reference']:.2e} (x={r['x']:6.3f}): rel-RMSE  "
              f"naive {r['naive_rel_rmse']:.3f} (theory {r['naive_rel_rmse_theory']:.3f}) | "
              f"GPD {r['gpd_rel_rmse']:.3f} (bias {r['gpd_rel_bias']:+.3f}) | "
              f"CF {r['cf_rel_rmse']:.3f} (bias {r['cf_rel_bias']:+.3f})  -> best "
              f"classical gain {r['classical_speedup_at_2000']:.2f}x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
