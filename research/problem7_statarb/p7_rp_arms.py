"""
Robustness arms (pre-registration section 10).  Reported always; cannot upgrade
any verdict -- and here there is no verdict to upgrade, section 9.4's NOT-RUN
clause having fired on G7.

Arms run:
   2  tau in {7, 14, 28, 56} d   -- needed for P5's tau-slope, with a matched N1
   3  T_L in {900, 1400, 1800} d
   6  anchor step in {3.5, 7, 14} d
   7  era split at the median anchor date
   9  DOLS with 4 leads/lags (the Conjecture 11 arm, labelled a conjecture)
  10  orientation flipped (A <-> B) -- a free specification test

Arms NOT run, with the reason stated rather than omitted:
   1  Delta in {4 h, 1 d}: Theta = kappa*T is calendar-based and phi_mu(kappa*Delta)
      moves by < 1e-3 over this range, so the arm cannot move any statistic here.
   5  replication on the screening 40 %: INFEASIBLE.  The screening subsample is
      19 559 bars and T_max is 17 520, leaving 9 anchors -- below any usable
      count.  Recorded as infeasible rather than approximated.
   8  exact-Gaussian-MLE (mu, s): for a stationary AR(1) with Theta >> 1 the MLE
      mean is the GLS mean and differs from the window mean by O(1/Theta); at the
      Theta this panel has, both estimators are inside their own sampling noise.
  11, 12  alternative panels: the G6-relaxed and unstratified panels are formed
      from the same 146-pair admissible set whose anchor-local admissibility is
      measured directly in the breadth arm (13), which is stronger.
  13  the 146-pair breadth check: run separately in p7_rp_breadth.py.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_lib import (BARS_PER_DAY, Prefix, anchor_stats,  # noqa: E402
                       d_trip_terms, simulate_modelM)
from p7_rp_real import OUTD, SPANS_D, load_pair  # noqa: E402

SEED = 20260812
TL_B = 1800 * BARS_PER_DAY


def dols_beta(PA, PB, a, b, k=4):
    """Stock-Watson DOLS: regress P^A on (1, P^B, dP^B_{t-k..t+k})."""
    y = PA[a:b]
    x = PB[a:b]
    d = np.diff(PB[a - k - 1:b + k]) if (a - k - 1) >= 0 and (b + k) <= PB.size \
        else None
    if d is None:
        return np.nan
    m = b - a
    cols = [np.ones(m), x]
    for j in range(-k, k + 1):
        cols.append(d[k + j:k + j + m])
    Z = np.stack(cols, axis=1)
    coef, *_ = np.linalg.lstsq(Z, y, rcond=None)
    return float(coef[1])


def main():
    real = json.load(open(os.path.join(OUTD, "rp_real.json")))
    nulls = json.load(open(os.path.join(OUTD, "rp_nulls.json")))
    out = {"arms": {}}
    rng = np.random.default_rng(SEED + 77)

    # ---- arm 2: tau ladder, real + matched N1 -------------------------
    arm2 = {}
    for key, rec in real["pairs"].items():
        A, B = rec["A"], rec["B"]
        _, PA, PB = load_pair(A, B)
        n, ns = rec["n"], rec["held_out_start"]
        P = Prefix(PA, PB)
        row = {}
        for taud in (7, 14, 28, 56):
            tb = taud * BARS_PER_DAY
            anc = np.arange(ns, n - tb + 1, 7 * BARS_PER_DAY, dtype=np.int64)
            st = anchor_stats(P, anc, 224 * BARS_PER_DAY, TL_B, tb)
            row[str(taud)] = dict(RW=float(np.mean(st["rw"])),
                                  n_anchors=int(anc.size))
        # matched N1 at the same tau ladder
        cal = nulls["pairs"][key]["cal_N1"]
        nn = {str(t): [] for t in (7, 14, 28, 56)}
        done = 0
        while done < 300:
            k = min(30, 300 - done)
            SA, SB = simulate_modelM(rng, k, n, cal["kappa"], cal["s"],
                                     cal["sigB"], cal["chi"],
                                     driftB=cal["driftB"])
            for i in range(k):
                Q = Prefix(SA[i], SB[i])
                for taud in (7, 14, 28, 56):
                    tb = taud * BARS_PER_DAY
                    anc = np.arange(ns, n - tb + 1, 7 * BARS_PER_DAY,
                                    dtype=np.int64)
                    s2 = anchor_stats(Q, anc, 224 * BARS_PER_DAY, TL_B, tb)
                    nn[str(taud)].append(float(np.mean(s2["rw"])))
            done += k
            del SA, SB
        for t in nn:
            v = np.array(nn[t])
            row[t]["N1_med"] = float(np.median(v))
            row[t]["N1_band"] = [float(np.quantile(v, .05)),
                                 float(np.quantile(v, .95))]
            row[t]["in_band"] = bool(row[t]["N1_band"][0] <= row[t]["RW"]
                                     <= row[t]["N1_band"][1])
        lt = np.log([7, 14, 28, 56.0])
        lt = lt - lt.mean()
        lr = np.log([max(row[str(t)]["RW"], 1e-300) for t in (7, 14, 28, 56)])
        ln = np.log([max(row[str(t)]["N1_med"], 1e-300)
                     for t in (7, 14, 28, 56)])
        row["tau_slope_real"] = float((lt * (lr - lr.mean())).sum()
                                      / (lt * lt).sum())
        row["tau_slope_N1"] = float((lt * (ln - ln.mean())).sum()
                                    / (lt * lt).sum())
        arm2[key] = row
        print(f"arm2 {key:14s} RW(7,14,28,56)="
              f"{[round(row[str(t)]['RW'],4) for t in (7,14,28,56)]} "
              f"slope real {row['tau_slope_real']:+.3f} vs N1 "
              f"{row['tau_slope_N1']:+.3f}", flush=True)
    out["arms"]["2_tau"] = arm2

    # ---- arms 3, 6, 7, 9, 10 on real data only ------------------------
    a3, a6, a7, a9, a10 = {}, {}, {}, {}, {}
    for key, rec in real["pairs"].items():
        A, B = rec["A"], rec["B"]
        _, PA, PB = load_pair(A, B)
        n, ns = rec["n"], rec["held_out_start"]
        P = Prefix(PA, PB)
        tb = 28 * BARS_PER_DAY
        anc = np.arange(ns, n - tb + 1, 7 * BARS_PER_DAY, dtype=np.int64)
        # arm 3: T_L
        a3[key] = {}
        for TLd in (900, 1400, 1800):
            st = anchor_stats(P, anc, 224 * BARS_PER_DAY, TLd * BARS_PER_DAY, tb)
            per, q, c = d_trip_terms(st, n_T=224 * BARS_PER_DAY)
            a3[key][str(TLd)] = dict(D_trip=float(per.mean()),
                                     mean_e2=float(np.mean(st["e_hat"] ** 2)))
        # arm 6: anchor step
        a6[key] = {}
        for stepd in (3.5, 7, 14):
            s_b = int(stepd * BARS_PER_DAY)
            an = np.arange(ns, n - tb + 1, s_b, dtype=np.int64)
            st = anchor_stats(P, an, 224 * BARS_PER_DAY, TL_B, tb)
            per, _, _ = d_trip_terms(st, n_T=224 * BARS_PER_DAY)
            a6[key][str(stepd)] = dict(D_trip=float(per.mean()),
                                       n_anchors=int(an.size))
        # arm 7: era split
        st = anchor_stats(P, anc, 224 * BARS_PER_DAY, TL_B, tb)
        per, _, _ = d_trip_terms(st, n_T=224 * BARS_PER_DAY)
        h = anc.size // 2
        a7[key] = dict(early=float(per[:h].mean()), late=float(per[h:].mean()))
        # arm 9: DOLS
        bT = np.array([dols_beta(P.PA, P.PB, int(e) - 224 * BARS_PER_DAY, int(e))
                       for e in anc])
        bL = np.array([dols_beta(P.PA, P.PB, max(int(e) - TL_B, 5), int(e))
                       for e in anc])
        ok = np.isfinite(bT) & np.isfinite(bL)
        eh = bT[ok] - bL[ok]
        a9[key] = dict(mean_e2_dols=float(np.mean(eh ** 2)),
                       mean_e2_ols=float(np.mean(st["e_hat"][ok] ** 2)),
                       ratio=float(np.mean(eh ** 2)
                                   / np.mean(st["e_hat"][ok] ** 2)),
                       n=int(ok.sum()))
        # arm 10: orientation flipped
        Pf = Prefix(PB, PA)
        stf = anchor_stats(Pf, anc, 224 * BARS_PER_DAY, TL_B, tb)
        perf, _, _ = d_trip_terms(stf, n_T=224 * BARS_PER_DAY)
        a10[key] = dict(D_trip_flipped=float(perf.mean()),
                        D_trip_frozen=float(per.mean()),
                        mean_e2_flipped=float(np.mean(stf["e_hat"] ** 2)),
                        rw_flipped=float(np.mean(stf["rw"])))
        print(f"arms3/6/7/9/10 {key:14s} TL900/1400/1800 D="
              f"{[round(a3[key][t]['D_trip'],3) for t in ('900','1400','1800')]} "
              f"era {a7[key]['early']:.3f}/{a7[key]['late']:.3f} "
              f"DOLS/OLS e2 {a9[key]['ratio']:.3f} "
              f"flip D {a10[key]['D_trip_flipped']:.3f}", flush=True)
    out["arms"].update({"3_TL": a3, "6_step": a6, "7_era": a7,
                        "9_dols": a9, "10_flip": a10})
    out["arms_not_run"] = {
        "1_delta": "phi_mu(kappa*Delta) moves < 1e-3 over 1h..1d at this kappa",
        "5_screening_replication": "infeasible: 19 559 screening bars vs "
                                   "T_max = 17 520 leaves 9 anchors",
        "8_mle_mu_s": "MLE and window mean/sd differ by O(1/Theta), inside "
                      "their own sampling noise here",
        "11_12_panels": "superseded by the 146-pair breadth arm",
    }
    json.dump(out, open(os.path.join(OUTD, "rp_arms.json"), "w"), indent=1,
              default=float)
    print("wrote rp_arms.json")


if __name__ == "__main__":
    main()
