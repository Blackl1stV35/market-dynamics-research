# Problem 13: SELF-ADVERSARIAL sweep, per this project's house rule (see
# ROADMAP.md problems 11/12 postmortems -- both attempts' headline claims were
# later found true only at the single point checked, false across the rest of
# the same stated hypothesis class). Before writing "confirmed" into the
# verdict table, actively sweep a real range of parameters/drift shapes within
# the theorem's stated scope (bounded, hence trivially Novikov-admissible,
# drift shifts on the driving Brownian motion, kernel untouched) and check the
# P/Q Hhat-invariance claim survives ALL of them, not just the handful of
# named specs in p13_pq_invariance_sweep.py.
#
# Design: many RANDOM drift specifications (random bounded constants, random
# amplitude/frequency/phase sinusoids, random-lambda Heston-style shifts
# safely inside the Feller/admissibility region) crossed with several H
# values. For each trial, Welch's t-test compares the P-ensemble and
# Q-ensemble Hhat distributions; under the theorem the null (no difference)
# should hold in every trial, so across many trials the z-statistics should
# look like draws from a standard normal (no systematic tail excess, no
# skew concentrated at one sign), NOT like a set of confident rejections.

import json
import time
import numpy as np
from scipy import stats
import p13_lib as L

RESULTS_PATH = "results/p13_selfadversarial_results.json"

N_STEPS = 2048
N_PATHS = 250
T = 1.0
J_LO, J_HI = 3, 9   # rescaled for the smaller N_STEPS (see estimator validation note)
H_GRID = [0.10, 0.20, 0.30]
KAPPA, B, NU, V0 = 2.0, 0.04, 0.30, 0.04
N_RANDOM_THETA_PER_H = 15
SEED = 90210


def draw_random_theta(rng):
    """Draw one of three random bounded (hence Novikov-admissible) drift shapes."""
    kind = rng.choice(["const", "sinusoid", "heston"])
    if kind == "const":
        c = rng.uniform(-2.5, 2.5)
        return ("const", {"c": c}), (lambda t, V, c=c: c)
    if kind == "sinusoid":
        amp = rng.uniform(0.2, 2.5)
        freq = rng.uniform(1.0, 12.0)
        phase = rng.uniform(0.0, 2 * np.pi)
        return ("sinusoid", {"amp": amp, "freq": freq, "phase": phase}), \
            (lambda t, V, amp=amp, freq=freq, phase=phase: amp * np.sin(freq * t + phase))
    lam = rng.uniform(-1.8, 1.8)  # keeps kappa - lambda > 0 (kappa=2) for stability
    return ("heston", {"lam": lam}), (lambda t, V, lam=lam: lam * np.sqrt(V) / NU)


def main():
    dt = T / N_STEPS
    rng = np.random.default_rng(SEED)
    rows = []
    t_start = time.time()

    for H in H_GRID:
        _, V_P = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, N_STEPS, N_PATHS,
                                           rng, theta_fn=None)
        Hhat_P = L.estimate_hurst_ensemble(V_P, dt, j_lo=J_LO, j_hi=J_HI)

        for trial in range(N_RANDOM_THETA_PER_H):
            (kind, params), theta_fn = draw_random_theta(rng)
            _, V_Q = L.simulate_volterra_sqrt(H, KAPPA, B, NU, V0, T, N_STEPS, N_PATHS,
                                               rng, theta_fn=theta_fn)
            Hhat_Q = L.estimate_hurst_ensemble(V_Q, dt, j_lo=J_LO, j_hi=J_HI)
            tstat, pval = stats.ttest_ind(Hhat_P, Hhat_Q, equal_var=False)
            row = {
                "H_true": H, "trial": trial, "theta_kind": kind, "theta_params": params,
                "Hhat_P_mean": float(Hhat_P.mean()), "Hhat_Q_mean": float(Hhat_Q.mean()),
                "diff_mean": float(Hhat_Q.mean() - Hhat_P.mean()),
                "welch_t": float(tstat), "welch_p": float(pval),
                "V_Q_min": float(V_Q.min()), "V_Q_max": float(V_Q.max()),
            }
            rows.append(row)
            print(f"H={H:.2f} trial={trial:2d} {kind:9s} {params} "
                  f"diff={row['diff_mean']:+.4f}  t={tstat:+.3f}  p={pval:.3f}")

    zs = np.array([r["welch_t"] for r in rows])
    n_sig = int(np.sum(np.array([r["welch_p"] for r in rows]) < 0.05))
    out = {
        "description": "Self-adversarial sweep: many random bounded drift shapes "
                        "(const / sinusoid / Heston-style) crossed with an H sweep, "
                        "trying to find ANY resolvable P vs Q Hhat difference within "
                        "the theorem's stated scope.",
        "n_steps": N_STEPS, "n_paths": N_PATHS, "T": T, "j_lo": J_LO, "j_hi": J_HI,
        "kappa": KAPPA, "b": B, "nu": NU, "v0": V0, "seed": SEED,
        "H_grid": H_GRID, "n_random_theta_per_H": N_RANDOM_THETA_PER_H,
        "n_trials": len(rows),
        "n_significant_at_0.05": n_sig,
        "expected_false_positives_at_0.05": 0.05 * len(rows),
        "welch_t_mean": float(zs.mean()), "welch_t_std": float(zs.std()),
        "rows": rows,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n{n_sig}/{len(rows)} trials significant at p<0.05 "
          f"(expect ~{out['expected_false_positives_at_0.05']:.1f} by chance)")
    print(f"welch_t across all trials: mean={zs.mean():.3f} std={zs.std():.3f} "
          f"(expect ~N(0,1) under the null)")
    print("Wrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
