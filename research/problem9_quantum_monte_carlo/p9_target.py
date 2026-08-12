"""
Problem 9, Gate T -- pin down the TARGET TASK, exactly, from this repo's own
statistical machinery.

The target is not invented for this study.  It is the null-tail probability
that `applications/problem7_statarb_realpair_results.md` section 4 (iii) reports for the
decisive contrast P4:

    p(pair, T) = P_{N1}[ D_trip^sim >= D_trip^obs ]

where N1 is the *matched Model-M null* -- a simulation of Model M at the pair's
own measured (kappa, s, sigma_B, chi, drift_B), run through the IDENTICAL
estimator over the IDENTICAL anchor geometry as the real data.  2 000
replications were run per pair.  Six pairs are Holm-corrected, so the decision
threshold on the smallest p is 0.05/6 = 0.008333.

This script emits, with nothing hand-transcribed:

  1. the observed D_trip, the empirical null tail p, and its Monte Carlo
     standard error at the 2 000 replications actually run;
  2. the precision `eps` the *decision* actually needs (resolve p against the
     Holm threshold), and the classical replication count that buys it;
  3. the MEASURED cost of one replication of the null oracle -- wall clock,
     random-number consumption, and a conservative floating-point-operation
     count -- because that cost is what a quantum oracle would have to
     reproduce coherently and reversibly;
  4. the same for the G7-filtered variant, which is the workload the study
     actually could not afford (deviation D3: "an Engle-Granger test at every
     anchor of every replication (171 x 2 000 per pair) ... affordable at 100
     replications ... but not at 2 000").

Run:  python p9_target.py
Writes results/p9_target.json
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "research", "problem7_statarb"))
sys.path.insert(0, os.path.join(ROOT, "applications", "problem7_statarb_realpair"))

RESD = os.path.join(HERE, "results")
P7D = os.path.join(ROOT, "applications", "problem7_statarb_realpair", "results")

BARS_PER_DAY = 24
SPANS_D = [112, 224, 448, 730]
TAU_B = 28 * BARS_PER_DAY
STEP_B = 7 * BARS_PER_DAY
TL_B = 1800 * BARS_PER_DAY
TMAX_B = 730 * BARS_PER_DAY

Z975 = 1.959963984540054
N_PAIRS = 6
HOLM_TIGHTEST = 0.05 / N_PAIRS


def empirical_tail(draws, obs):
    """One-sided empirical null tail with the standard +1/+1 correction."""
    draws = np.asarray(draws, dtype=np.float64)
    n = draws.size
    k = int((draws >= obs).sum())
    p_plain = k / n
    p_plus1 = (k + 1) / (n + 1)
    se = float(np.sqrt(max(p_plain * (1 - p_plain), 1e-16) / n))
    return dict(n=n, n_exceed=k, p=p_plain, p_plus1=p_plus1, se=se)


def classical_n_for(p, eps, z=Z975):
    """Replications for a two-sided normal CI of half-width eps on a Bernoulli."""
    return z * z * p * (1 - p) / (eps * eps)


def classical_n_for_rel(p, rel, z=Z975):
    """Replications for RELATIVE half-width `rel` on a Bernoulli tail p."""
    return z * z * (1 - p) / (p * rel * rel)


def main():
    os.makedirs(RESD, exist_ok=True)
    out = {"what": "problem 9 target task, taken from problem 7's real-pair null engine"}

    # ------------------------------------------------------------------
    # 1. The target statistic, its null draws, and the tail probability.
    # ------------------------------------------------------------------
    stats = json.load(open(os.path.join(P7D, "rp_stats.json")))
    nulls = json.load(open(os.path.join(P7D, "rp_nulls.json")))
    pairs = list(nulls["pairs"].keys())

    tails = {}
    for pair in pairs:
        tag = pair.replace("/", "_")
        z = np.load(os.path.join(P7D, f"rp_null_{tag}.npz"))
        row = {}
        for Td in SPANS_D:
            obs = stats["anchor_sets"]["ALL"]["pairs"][pair]["P4"][str(Td)]["D_trip"]
            row[str(Td)] = dict(obs=float(obs), **empirical_tail(z[f"N1_D{Td}"], obs))
        tails[pair] = row
    out["null_tails"] = tails
    out["reps_run"] = nulls["reps"]

    # The primary span is 224 d (the pre-registered primary; results doc section 4 (iii)).
    prim = {p: tails[p]["224"] for p in pairs}
    p_min_pair = min(prim, key=lambda p: prim[p]["p_plus1"])
    out["primary_span_d"] = 224
    out["smallest_tail_pair"] = p_min_pair
    out["smallest_tail"] = prim[p_min_pair]
    out["holm_tightest_threshold"] = HOLM_TIGHTEST

    # ------------------------------------------------------------------
    # 2. What precision the DECISION needs.
    # ------------------------------------------------------------------
    p_star = prim[p_min_pair]["p_plus1"]
    prec = {}
    # (a) the precision actually achieved at 2 000 reps
    prec["achieved_se_at_2000"] = prim[p_min_pair]["se"]
    # (b) to separate the observed p from the Holm threshold at 2 sigma
    gap = abs(p_star - HOLM_TIGHTEST)
    eps_dec = gap / 2.0
    prec["eps_for_holm_decision"] = eps_dec
    prec["N_classical_for_holm_decision"] = classical_n_for(p_star, eps_dec)
    # (c) the resolution floor: with R replications no empirical p below 1/(R+1) exists
    prec["resolution_floor_at_2000"] = 1.0 / 2001.0
    # (d) the aspirational target: a Holm-survivable p, i.e. p ~ 1e-3 to 1e-4,
    #     resolved to 10 % relative -- this is the regime survey section 5.4 identifies as
    #     the only one where QAE would help.
    for p_t in (1e-2, 1e-3, 1e-4):
        prec[f"N_classical_rel10pct_p{p_t:g}"] = classical_n_for_rel(p_t, 0.10)
        prec[f"N_classical_rel3pct_p{p_t:g}"] = classical_n_for_rel(p_t, 0.03)
    out["precision"] = prec

    # ------------------------------------------------------------------
    # 3. MEASURE the cost of ONE replication of the oracle.
    # ------------------------------------------------------------------
    from p7_rp_lib import Prefix, anchor_stats, d_trip_terms, simulate_modelM
    from p7_rp_eg import eg_pvalue

    cal = nulls["pairs"][p_min_pair]["cal_N1"]
    # n and the anchor grid: taken from the study's OWN committed artifacts, not
    # reconstructed, so the cost model is the cost of the workload that ran.
    real = json.load(open(os.path.join(P7D, "rp_real.json")))
    n_bars = int(real["pairs"][p_min_pair]["n"])
    npz_real = np.load(os.path.join(P7D, f"rp_real_{p_min_pair.replace('/', '_')}.npz"))
    anchors = np.asarray(npz_real["anchors"], dtype=np.int64)
    spans_b = [d * BARS_PER_DAY for d in SPANS_D]

    rng = np.random.default_rng(20260812)
    REPS_TIMED = 8

    t0 = time.perf_counter()
    PA, PB = simulate_modelM(rng, REPS_TIMED, n_bars, cal["kappa"], cal["s"],
                             cal["sigB"], cal["chi"], driftB=cal["driftB"])
    t_sim = (time.perf_counter() - t0) / REPS_TIMED

    t0 = time.perf_counter()
    for r in range(REPS_TIMED):
        P = Prefix(PA[r], PB[r])
        for Td, n_T in zip(SPANS_D, spans_b):
            n_L = min(TL_B, n_bars)
            st = anchor_stats(P, anchors, n_T, n_L, TAU_B)
            per, quad, cross = d_trip_terms(st, n_T=n_T)
            _ = float(np.mean(per))
    t_est = (time.perf_counter() - t0) / REPS_TIMED

    # G7-filtered variant: one Engle-Granger test per anchor per replication.
    t0 = time.perf_counter()
    NEG = 12
    for i in range(NEG):
        e = int(anchors[i % anchors.size])
        a = max(e - TMAX_B, 0)
        eg_pvalue(PA[0][a:e], PB[0][a:e])
    t_eg = (time.perf_counter() - t0) / NEG

    cost = dict(
        n_bars=n_bars,
        n_anchors=int(anchors.size),
        spans_d=SPANS_D,
        t_simulate_s=t_sim,
        t_estimator_s=t_est,
        t_replication_s=t_sim + t_est,
        t_eg_call_s=t_eg,
        t_replication_g7_s=t_sim + t_est + t_eg * int(anchors.size),
    )
    # random-number consumption, counted from the source of simulate_modelM:
    #   z1 (reps,n); inside _ou_exact: z2 (reps,n) and x0 (reps)
    cost["gaussians_per_replication"] = 2 * n_bars + 1
    # a conservative floating-point-op count.  Prefix builds 12 length-n arrays
    # (each ~2 flops/element for the products plus 1 for the cumulative sum);
    # simulate_modelM is ~10 flops/bar plus one lfilter (2 flops/bar); the
    # per-anchor work is O(1) per anchor per span and is negligible beside O(n).
    flops_sim = 12.0 * n_bars          # generous-to-quantum LOWER bound
    flops_prefix = 36.0 * n_bars
    flops_anchor = 60.0 * anchors.size * len(SPANS_D)
    cost["flops_per_replication_lowerbound"] = flops_sim + flops_prefix + flops_anchor
    # ... plus the cost of the Gaussians themselves.  A Ziggurat/inverse-CDF
    # normal costs >= ~20 flops classically; reversibly it is far worse (see
    # p9_oracle.py).
    cost["flops_per_replication_incl_rng"] = (cost["flops_per_replication_lowerbound"]
                                              + 20.0 * cost["gaussians_per_replication"])
    out["oracle_cost_measured"] = cost

    # ------------------------------------------------------------------
    # 4. What the classical bill is at each target precision.
    # ------------------------------------------------------------------
    bill = {}
    tr = cost["t_replication_s"]
    trg = cost["t_replication_g7_s"]
    for name, N in (("as_run_2000", 2000.0),
                    ("holm_decision", prec["N_classical_for_holm_decision"]),
                    ("p1e-3_rel10pct", prec["N_classical_rel10pct_p0.001"]),
                    ("p1e-4_rel10pct", prec["N_classical_rel10pct_p0.0001"])):
        bill[name] = dict(N=N, seconds=N * tr, hours=N * tr / 3600.0,
                          seconds_g7=N * trg, hours_g7=N * trg / 3600.0)
    out["classical_bill"] = bill

    with open(os.path.join(RESD, "p9_target.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)

    # ---- console summary ----
    print(f"pairs: {pairs}")
    print(f"primary span 224 d, tightest tail: {p_min_pair}")
    for p in pairs:
        d = prim[p]
        print(f"  {p:11s} D_trip={d['obs']:8.3f}  exceed {d['n_exceed']:4d}/{d['n']}"
              f"  p={d['p_plus1']:.4f}  se={d['se']:.4f}")
    print(f"Holm tightest threshold  = {HOLM_TIGHTEST:.6f}")
    print(f"resolution floor at 2000 = {prec['resolution_floor_at_2000']:.6f}")
    print(f"eps for the Holm decision= {prec['eps_for_holm_decision']:.6f}"
          f"  -> N = {prec['N_classical_for_holm_decision']:.4g} replications")
    print(f"n_bars={n_bars}  n_anchors={anchors.size}")
    print(f"MEASURED  t_sim={t_sim*1e3:.2f} ms   t_est={t_est*1e3:.2f} ms"
          f"   t_rep={cost['t_replication_s']*1e3:.2f} ms")
    print(f"MEASURED  t_eg={t_eg*1e3:.2f} ms/call  -> G7 replication"
          f" {cost['t_replication_g7_s']*1e3:.1f} ms")
    print(f"gaussians/replication = {cost['gaussians_per_replication']:,}")
    print(f"flops/replication  >= {cost['flops_per_replication_incl_rng']:.3e}")
    for k, v in bill.items():
        print(f"  {k:16s} N={v['N']:.4g}  plain {v['hours']:.3g} h   G7 {v['hours_g7']:.4g} h")
    return 0


if __name__ == "__main__":
    sys.exit(main())
