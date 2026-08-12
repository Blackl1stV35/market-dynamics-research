"""
Problem 10, attempt 1 -- Q2 (quantum walks: the ballistic-to-diffusive collapse
under decoherence, measured directly rather than only cited).

Konno's weak-limit theorem (proven, real math) says a fully coherent 1D
discrete-time quantum walk (Hadamard coin) has Var(X_t) ~ c t^2 -- ballistic,
non-Gaussian, a genuinely different universality class from the classical
random walk's Var(X_t) ~ t. Kendon & Tregenna (Phys. Rev. A 67, 042315, 2003)
proved that ANY nonzero per-step decoherence collapses this back to classical
diffusive scaling. This script does not re-derive either theorem; it BUILDS
the walk, in both regimes, and measures the collapse directly with a real
simulation on this laptop -- the same discipline problem 9 used for its own
circuits (Gate 0: "does the circuit reproduce the closed-form amplitude?").

Two things are measured:
  (1) The unmeasured (p=0) walk's variance growth exponent, checked against
      Konno's known closed-form ballistic constant c = 1 - 1/sqrt(2) for the
      symmetric Hadamard walk starting from (|up> + i|down>)/sqrt(2).
  (2) The SAME walk with a per-step probability p of an intermediate position
      measurement (the Kendon-Tregenna / "quantum trajectory" decoherence
      model: simulate an ensemble of stochastic trajectories, each of which
      unitarily evolves except that, independently at every step with
      probability p, the walker's position is projectively measured -- i.e.
      the amplitude collapses to a single position, sampled from |amplitude|^2,
      exactly as a market tick "measures" a price). Var(X_T) is estimated
      from the ensemble at several T for each p, and the log-log slope
      d ln Var / d ln T is fit -- the ballistic-to-diffusive collapse is the
      claim that this slope falls from ~2 (p=0) to ~1 (p=1) as p increases
      from 0 to 1, continuously.

This is the numerical instantiation of the survey's Q2 answer and of this
note's synthesis point: the walk's only genuinely non-classical regime
requires exactly the condition (no intermediate observation) that a
continuously-quoted market violates by construction.

Dumped to results/p10_quantum_walk_results.json.
"""
import json
import time
import numpy as np

t_start = time.time()

INV_SQRT2 = 1.0 / np.sqrt(2.0)


def hadamard_step(up, down):
    """Coin (Hadamard) + conditional shift, vectorised over an ensemble axis.
    up, down: arrays of shape (n_traj, n_pos), position index maps to actual
    position x = index - center.
    """
    new_up = INV_SQRT2 * (up + down)
    new_down = INV_SQRT2 * (up - down)
    # shift: up-component moves +1 (toward higher index), down-component -1
    shifted_up = np.zeros_like(new_up)
    shifted_up[:, 1:] = new_up[:, :-1]
    shifted_down = np.zeros_like(new_down)
    shifted_down[:, :-1] = new_down[:, 1:]
    return shifted_up, shifted_down


def run_ensemble(T, p_measure, n_traj, seed, n_pos=None):
    """Simulate n_traj independent quantum-trajectory realisations of a 1D
    Hadamard walk for T steps, with a per-step probability p_measure of a
    projective position measurement (decoherence). Returns final positions
    (as displacement from the origin) for each trajectory.
    """
    rng = np.random.default_rng(seed)
    if n_pos is None:
        n_pos = 2 * T + 5
    center = n_pos // 2

    up = np.zeros((n_traj, n_pos), dtype=complex)
    down = np.zeros((n_traj, n_pos), dtype=complex)
    up[:, center] = INV_SQRT2
    down[:, center] = 1j * INV_SQRT2  # symmetric initial coin state (Nayak-Vishwanath)

    positions = np.arange(n_pos)

    for _ in range(T):
        up, down = hadamard_step(up, down)

        if p_measure > 0:
            do_measure = rng.random(n_traj) < p_measure
            n_meas = int(do_measure.sum())
            if n_meas > 0:
                idx = np.where(do_measure)[0]
                probs = (np.abs(up[idx, :]) ** 2 + np.abs(down[idx, :]) ** 2)
                probs_sum = probs.sum(axis=1, keepdims=True)
                probs_sum[probs_sum == 0] = 1.0  # guard (shouldn't occur; norm is conserved)
                probs = probs / probs_sum
                # sample a collapse position for each measured trajectory
                cdf = np.cumsum(probs, axis=1)
                u = rng.random(n_meas)[:, None]
                collapse_idx = np.sum(cdf < u, axis=1)
                collapse_idx = np.clip(collapse_idx, 0, n_pos - 1)

                pu = up[idx, collapse_idx]
                pd = down[idx, collapse_idx]
                norm = np.sqrt(np.abs(pu) ** 2 + np.abs(pd) ** 2)
                norm[norm == 0] = 1.0

                up[idx, :] = 0.0
                down[idx, :] = 0.0
                up[idx, collapse_idx] = pu / norm
                down[idx, collapse_idx] = pd / norm

    prob_final = np.abs(up) ** 2 + np.abs(down) ** 2
    prob_final /= prob_final.sum(axis=1, keepdims=True)
    disp = positions[None, :] - center
    # sample final positions from the returned distribution to get an
    # unbiased Monte Carlo estimate of Var(X_T) from a finite ensemble;
    # equivalently compute Var directly from prob_final (population, not
    # sample), which is what is used below (more accurate, no extra MC noise
    # beyond the n_traj trajectories already run for the decoherence process
    # itself).
    mean_x = np.sum(disp * prob_final, axis=1)
    var_x = np.sum(disp ** 2 * prob_final, axis=1) - mean_x ** 2
    return mean_x, var_x


# ---------------------------------------------------------------------------
# (1) Coherent (p=0) ballistic check against Konno's exact constant.
# ---------------------------------------------------------------------------
konno_c = 1 - INV_SQRT2  # exact large-t limit of Var(X_t)/t^2 for this walk

T_list_coherent = [50, 100, 200, 400, 800]
coherent_results = {}
for T in T_list_coherent:
    mean_x, var_x = run_ensemble(T, p_measure=0.0, n_traj=1, seed=1)
    coherent_results[T] = {
        "mean_x": float(mean_x[0]),
        "var_x": float(var_x[0]),
        "var_over_Tsq": float(var_x[0] / T ** 2),
    }

slope_coherent = np.polyfit(
    np.log(T_list_coherent),
    np.log([coherent_results[T]["var_x"] for T in T_list_coherent]),
    1,
)[0]

# ---------------------------------------------------------------------------
# (2) Decoherence sweep: variance scaling exponent as a function of p.
# ---------------------------------------------------------------------------
T_list_decoh = [20, 40, 80, 160]
p_list = [0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0]
N_TRAJ = 3000

decoherence_results = {}
for p in p_list:
    var_by_T = {}
    for T in T_list_decoh:
        mean_x, var_x = run_ensemble(T, p_measure=p, n_traj=N_TRAJ, seed=int(1000 * p) + T)
        # Law of total variance: the TOTAL variance of the final observed
        # position, across the whole trajectory ensemble, is the average
        # within-trajectory quantum-residual variance PLUS the variance,
        # across trajectories, of each trajectory's own quantum mean. Using
        # only mean(var_x) silently drops the between-trajectory term, which
        # is the ENTIRE signal once p is large enough that most trajectories
        # are fully collapsed by the final step (var_x -> 0 there).
        within = float(var_x.mean())
        between = float(np.var(mean_x, ddof=1))
        var_by_T[T] = within + between
    slope = np.polyfit(np.log(T_list_decoh), np.log(list(var_by_T.values())), 1)[0]
    decoherence_results[p] = {"var_by_T": var_by_T, "loglog_slope": float(slope)}

# ---------------------------------------------------------------------------
# (3) Pure classical control: p=1 (measure every step) should give slope = 1
#     to high precision (it is then literally a classical random walk driven
#     by |amplitude|^2 at each step, which for the Hadamard coin from this
#     symmetric initial state is an unbiased +/-1 coin flip each step).
# ---------------------------------------------------------------------------
classical_slope = decoherence_results[1.0]["loglog_slope"]

elapsed = time.time() - t_start

results = {
    "konno_exact_constant_1_minus_1_over_sqrt2": konno_c,
    "coherent_p0": {
        "per_T": coherent_results,
        "loglog_slope_var_vs_T": slope_coherent,
        "expected_slope": 2.0,
    },
    "decoherence_sweep": {
        str(p): v for p, v in decoherence_results.items()
    },
    "classical_limit_p1_slope": classical_slope,
    "n_traj_per_decoherence_cell": N_TRAJ,
    "elapsed_seconds": elapsed,
}

print(json.dumps({k: v for k, v in results.items()}, indent=2, default=str))

with open("results/p10_quantum_walk_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nelapsed: {elapsed:.2f}s")
print(f"coherent (p=0) slope: {slope_coherent:.4f} (expected ~2)")
for p in p_list:
    print(f"p={p:5.2f}  slope={decoherence_results[p]['loglog_slope']:.4f}")
print(f"Konno constant 1-1/sqrt2 = {konno_c:.6f}, "
      f"measured var/T^2 at T=800: {coherent_results[800]['var_over_Tsq']:.6f}")
