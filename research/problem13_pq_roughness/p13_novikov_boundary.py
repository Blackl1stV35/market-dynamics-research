# Problem 13: probe the boundary of Girsanov admissibility itself (a DIFFERENT
# question from roughness invariance). Push the Heston-style market-price-of-
# risk theta_t = lambda*sqrt(V_t)/nu to larger lambda, and separately try a
# textbook example of a NON-Novikov theta that blows up approaching the
# horizon (theta_t = c/sqrt(T-t)), and track the empirical Radon-Nikodym
# normalization E_P[Z_T] (should be 1 for a genuine equivalent measure change;
# a numerically visible drop below 1, or an exploding variance/effective
# sample size, signals the loss of the true-martingale property -- i.e. "Q"
# as naively written is not actually a probability measure any more).
#
# This does NOT construct a counterexample to roughness invariance: when Z
# fails to be a true martingale, Q is not well-defined as an equivalent
# probability measure in the first place, so there is nothing for the
# invariance theorem to apply to (or to fail to apply to).

import json
import time
import numpy as np
import p13_lib as L

RESULTS_PATH = "results/p13_novikov_boundary_results.json"

N_STEPS = 4096
# Reduced from the originally-planned N_PATHS=2000 to N_PATHS=500 for practical
# runtime. p13_lib.simulate_volterra_sqrt_with_z's per-step loop is a genuine
# sequential Volterra recursion (V[k] depends on a convolution of the FULL
# drift/diffusion history up to k, which is only known once V[0..k-1] have
# themselves been computed) -- it is already vectorized across paths (each
# w @ drift_hist[:k] is a single BLAS call spanning all N_PATHS columns), so
# there is no easy additional numpy vectorization available without replacing
# the O(n_steps^2) Euler/left-point convolution with a different (e.g.
# FFT-based hybrid-scheme) discretization -- which would change the numerical
# method itself and was judged out of scope/too risky to introduce and
# re-validate against sections 7.1-7.4's numbers within this pass. At
# N_PATHS=2000 this script did not finish in ~40 minutes on a loaded machine
# (see notes/problem13_pq_roughness/attempt1.md Sec 7.5); N_PATHS=500 below
# reflects this reduced, still-meaningful setting instead. Results below
# reflect N_PATHS=500, not the originally-planned 2000.
N_PATHS = 500
T = 1.0
H = 0.15
KAPPA, B, NU, V0 = 2.0, 0.04, 0.30, 0.04
SEED = 777


def effective_sample_size(Z):
    # ESS = (sum Z)^2 / sum(Z^2); ESS/N -> 1 for a "healthy" (low-variance) weight,
    # collapses toward 0 when Z is dominated by a few huge outliers (a classic
    # symptom of a near-failing/failing martingale property).
    return float((Z.sum() ** 2) / np.sum(Z ** 2) / len(Z))


def main():
    dt = T / N_STEPS
    rng = np.random.default_rng(SEED)
    rows = []
    t_start = time.time()

    print("--- Heston-style theta_t = lambda*sqrt(V_t)/nu, sweeping lambda ---")
    for lam in [0.0, 0.5, 1.0, 1.5, 1.9, 1.99, 2.0, 2.5, 3.5, 5.0]:
        theta_fn = (lambda t, V, lam=lam: lam * np.sqrt(V) / NU)
        _, V_P, Z_T = L.simulate_volterra_sqrt_with_z(H, KAPPA, B, NU, V0, T,
                                                        N_STEPS, N_PATHS, rng, theta_fn)
        row = {"family": "heston", "param": lam,
               "EP_Z_T": float(Z_T.mean()), "std_Z_T": float(Z_T.std()),
               "max_Z_T": float(Z_T.max()), "ess_frac": effective_sample_size(Z_T),
               "kappa_minus_lambda": KAPPA - lam}
        rows.append(row)
        print(f"lambda={lam:5.2f}  E[Z_T]={row['EP_Z_T']:.4f}  std={row['std_Z_T']:.3f}  "
              f"max={row['max_Z_T']:.2f}  ESS/N={row['ess_frac']:.4f}  "
              f"(kappa-lambda={row['kappa_minus_lambda']:.2f})")

    print("\n--- Singular theta_t = c / sqrt(T-t) (classical non-Novikov shape), sweeping c ---")
    eps = dt  # avoid exact division by zero at the final grid point
    for c in [0.0, 0.2, 0.5, 1.0, 2.0, 4.0]:
        def theta_fn(t, V, c=c):
            return c / np.sqrt(max(T - t, eps))
        _, V_P, Z_T = L.simulate_volterra_sqrt_with_z(H, KAPPA, B, NU, V0, T,
                                                        N_STEPS, N_PATHS, rng, theta_fn)
        row = {"family": "blowup_sqrt", "param": c,
               "EP_Z_T": float(Z_T.mean()), "std_Z_T": float(Z_T.std()),
               "max_Z_T": float(Z_T.max()), "ess_frac": effective_sample_size(Z_T)}
        rows.append(row)
        print(f"c={c:5.2f}  E[Z_T]={row['EP_Z_T']:.4f}  std={row['std_Z_T']:.3f}  "
              f"max={row['max_Z_T']:.2f}  ESS/N={row['ess_frac']:.4f}")

    out = {
        "description": "Empirical Radon-Nikodym / Novikov-admissibility boundary "
                        "exploration: E_P[Z_T] and effective sample size as theta "
                        "grows more singular. NOT a roughness counterexample search.",
        "n_steps": N_STEPS, "n_paths": N_PATHS, "T": T, "H": H,
        "kappa": KAPPA, "b": B, "nu": NU, "v0": V0, "seed": SEED,
        "rows": rows,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print("\nWrote", RESULTS_PATH, " total time", out["runtime_sec"])


if __name__ == "__main__":
    main()
