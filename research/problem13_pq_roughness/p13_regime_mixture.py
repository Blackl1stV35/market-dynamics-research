# Problem 13: the explicit "how CAN an equivalent measure change move a
# roughness-type statistic at all" illustration.
#
# Take a model where the Hurst parameter itself is NOT a.s. deterministic but
# a latent two-point regime: H = H1 with probability p, H = H2 (!= H1) with
# probability 1-p, the regime draw independent of the driving Brownian motion
# used inside each regime. Reweighting the regime probability p -> q via
#     dQ/dP = (q/p) 1{regime=H1} + ((1-q)/(1-p)) 1{regime=H2}
# is a textbook bounded, equivalent (0<p,q<1) change of measure -- it needs no
# Girsanov/Brownian machinery at all, just a reweighting of a single discrete
# random variable.
#
# Prediction from Theorem 1's own logic: because Hhat(V) is NOT a.s. constant
# under either P or Q in this model (it equals H1 on a positive-probability
# event under BOTH P and Q, and H2 on the complementary positive-probability
# event under BOTH), the very premise of "the P-a.s. Hurst exponent" breaks
# down, and nothing stops the LAW (distribution) of Hhat(V) from differing
# between P and Q -- while, event-by-event, P and Q still agree exactly on
# which sample paths get which exponent (shared null sets: {regime=H1} has
# probability p>0 under P and q>0 under Q, never 0 under one and >0 under the
# other, as required by equivalence).

import json
import time
import numpy as np
import p13_lib as L

RESULTS_PATH = "results/p13_regime_mixture_results.json"

N_STEPS = 4096
N_PATHS = 1200
T = 1.0
J_LO, J_HI = 4, 10
H1, H2 = 0.10, 0.35
P_PHYSICAL = 0.70   # P(regime = H1) under P
Q_TARGET = 0.25      # P(regime = H1) under Q (the reweighted target)
SEED = 31415


def main():
    dt = T / N_STEPS
    rng = np.random.default_rng(SEED)
    t_start = time.time()

    # Draw regime labels ONCE (this is the "sample space": which paths are
    # which). Reweighting later only changes which of these outcomes are
    # considered LIKELY, never which are possible/which regime a given
    # simulated path realizes.
    regime_is_H1 = rng.uniform(size=N_PATHS) < P_PHYSICAL  # physical draw, prob P_PHYSICAL

    # Simulate a Riemann-Liouville-type path for EACH path index under its own
    # drawn regime's H (no drift needed for this illustration -- the point is
    # about the regime-selection reweighting, not about the sqrt-SDE).
    V = np.zeros((N_STEPS + 1, N_PATHS))
    idx_H1 = np.where(regime_is_H1)[0]
    idx_H2 = np.where(~regime_is_H1)[0]
    if len(idx_H1) > 0:
        _, X1 = L.simulate_rl_process(H1, T, N_STEPS, len(idx_H1), rng)
        V[:, idx_H1] = X1
    if len(idx_H2) > 0:
        _, X2 = L.simulate_rl_process(H2, T, N_STEPS, len(idx_H2), rng)
        V[:, idx_H2] = X2

    Hhat = L.estimate_hurst_ensemble(V, dt, j_lo=J_LO, j_hi=J_HI)

    # Radon-Nikodym weights for the regime reweighting p -> q.
    w = np.where(regime_is_H1, Q_TARGET / P_PHYSICAL,
                 (1.0 - Q_TARGET) / (1.0 - P_PHYSICAL))
    EP_w = float(w.mean())  # sanity check: should be 1 exactly (it's exact, not MC, here)

    # P-law of Hhat: just the empirical distribution of the N_PATHS draws.
    # Q-law of Hhat: importance-reweight the SAME draws by w (self-normalized).
    def weighted_mean(x, wt):
        return float(np.sum(wt * x) / np.sum(wt))

    def frac_near(x, target, tol, wt=None):
        near = np.abs(x - target) < tol
        if wt is None:
            return float(near.mean())
        return float(np.sum(wt * near) / np.sum(wt))

    tol = 0.5 * abs(H2 - H1)  # a path is "classified" as H1-regime if closer to H1 than H2
    P_frac_H1 = frac_near(Hhat, H1, tol)
    Q_frac_H1 = frac_near(Hhat, H1, tol, wt=w)

    P_mean = weighted_mean(Hhat, np.ones(N_PATHS))
    Q_mean = weighted_mean(Hhat, w)

    # Event-level invariance check: does ANY path move from "possible" to
    # "impossible" (probability 0) between P and Q? By construction, no --
    # every path has strictly positive weight under both (w>0 everywhere).
    min_weight = float(w.min())

    out = {
        "description": "Two-regime latent-H mixture: bounded reweighting of the "
                        "regime probability shifts the LAW of Hhat while preserving "
                        "shared null sets (every path keeps positive probability "
                        "under both P and Q).",
        "n_steps": N_STEPS, "n_paths": N_PATHS, "T": T, "j_lo": J_LO, "j_hi": J_HI,
        "H1": H1, "H2": H2, "p_physical": P_PHYSICAL, "q_target": Q_TARGET, "seed": SEED,
        "EP_reweight_factor": EP_w,          # should be ~1.0 (exact algebraic identity here)
        "min_RN_weight": min_weight,          # >0 confirms equivalence (no path killed)
        "P_frac_near_H1": P_frac_H1,          # should be ~ P_PHYSICAL
        "Q_frac_near_H1": Q_frac_H1,          # should be ~ Q_TARGET
        "P_mean_Hhat": P_mean,
        "Q_mean_Hhat": Q_mean,
        "runtime_sec": time.time() - t_start,
    }
    with open(RESULTS_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
    print("Wrote", RESULTS_PATH)


if __name__ == "__main__":
    main()
