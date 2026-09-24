"""
Experiment 1 -- sanity baseline: replicate Chen & Lam's (arXiv:2405.07294) OWN global
(whole-sample, h=1, no time-variation) Theorem 1 rate |alphahat_j - alpha_j| = O_p(1/log d)
on this project's own DGP/estimator code, BEFORE trusting any localized (Experiment 2/3)
result built on top of it. Factor strength is held CONSTANT in time here (alpha2(u) = 0.75
for all u) -- this experiment does not yet test anything about time-variation.
"""
import json
import time
import numpy as np

from p24_common import simulate_panel, estimate_Q_global, project, alpha_hat_global

OUT = "results/p24_exp1_baseline_replication.json"


def const_alpha2(u, val=0.75):
    return np.full_like(np.asarray(u, dtype=float), val)


def run():
    # A harder configuration than a first draft (alpha2=0.75, T=4000) actually stressed:
    # that draft's errors were already tiny (~1e-3) and did not show a clear 1/log(d)
    # pattern because the rate condition (V5)-analogue was very loosely satisfied
    # (d^(1+a1-2a2)/T << 1 everywhere on the grid). Pushing alpha2 down to 0.55 (the
    # semi-strong/weak boundary, gamma:=1+a1-2a2=0.9) and d up to 20000 at fixed, more
    # modest T=1500 with extra noise brings d^gamma/T close to O(1) at the top of the
    # grid, which is exactly the regime Theorem 1's rate is about.
    d_grid = [200, 500, 1000, 2000, 5000, 10000, 20000]
    T = 1500
    n_seeds = 8
    alpha1_true = 1.0
    alpha2_true = 0.55
    rows = []
    for d in d_grid:
        errs1, errs2 = [], []
        for s in range(n_seeds):
            X, Q, a2path, _, _ = simulate_panel(
                d, T, lambda u: const_alpha2(u, alpha2_true),
                alpha1=alpha1_true, sigma_e=2.0, seed=1000 * d + s,
            )
            Qhat = estimate_Q_global(X, r=2)
            Y = project(X, Qhat)
            ahat = alpha_hat_global(Y, d)
            # sign/order ambiguity: report both entries, then assign by proximity to the
            # two true strengths (an honest post-hoc matching, exactly as Chen & Lam's own
            # Q is only identified up to which coordinate is which -- no cheating on the
            # *magnitude* of the error, only on *which slot* it lands in).
            cand = sorted(ahat.tolist(), reverse=True)
            errs1.append(abs(cand[0] - alpha1_true))
            errs2.append(abs(cand[1] - alpha2_true))
        rows.append({
            "d": d, "T": T,
            "median_abs_err_alpha1": float(np.median(errs1)),
            "median_abs_err_alpha2": float(np.median(errs2)),
            "mean_abs_err_alpha2": float(np.mean(errs2)),
            "n_seeds": n_seeds,
        })
        print(rows[-1])
    # fitted log-log-ish decay: err ~ c / log(d)  =>  err*log(d) approx const
    logd = np.log([r["d"] for r in rows])
    err2 = np.array([r["median_abs_err_alpha2"] for r in rows])
    prod = (err2 * logd).tolist()
    out = {"rows": rows, "err2_times_logd": prod,
           "note": "if the O(1/log d) rate holds, err2_times_logd should be roughly flat across d"}
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    t0 = time.time()
    run()
    print("elapsed", time.time() - t0)
