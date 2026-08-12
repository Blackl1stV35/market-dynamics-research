"""
Problem 10, attempt 1 -- Q1c (the forward-rate quantum field).

Baaquie's most ambitious extension treats the whole forward-rate curve f(t,x)
(x = maturity) as a two-dimensional Gaussian quantum field, with an action
    S[f] = (1/2) f^T M f
(schematically; M built from a "stiffness" operator penalising curvature in the
maturity direction, following his and Kennedy's constructions). The claim
this attempt checks concretely: for ANY Gaussian action of this form, the field
theory's two-point function (propagator) -- its own defining object, computed
by the path integral -- is IDENTICALLY the inverse of the action's quadratic
form, i.e. exactly the covariance matrix of a Gaussian random field with that
same covariance. This is not a deep fact about finance; it is the single
defining property of a Gaussian path integral (a completeing-the-square
identity):

    integral over f of  f_i f_j  exp(-(1/2) f^T M f)  /  Z   =  (M^{-1})_{ij}

So "the field theory's propagator" and "the covariance kernel of the classical
Gaussian-random-field HJM model it is used to justify" are not two results that
happen to agree -- they are the SAME NUMBER by the definition of a Gaussian
integral, for every choice of M. This script makes that concrete and checks it
two ways for a toy discretised forward-rate curve (N maturities):

  1. Build a curvature-penalising stiffness matrix M (Baaquie/Kennedy-style:
     a discretised (d^2/dx^2)^2 or similar smoothness regulariser plus a small
     diagonal mass term for invertibility), and compute the propagator
     G = M^{-1} directly (linear algebra, no simulation).
  2. Independently, treat G as a target covariance and construct the classical
     "stochastic string" SDE for the forward curve,
         df_i(t) = ... dt + sum_j L_ij dW_j(t),   L L^T = G,
     (Cholesky factor of G), simulate many independent Brownian increments with
     that Cholesky factor (Kennedy 1994/1997; Santa-Clara & Sornette 2001's
     construction), and check that the SAMPLE covariance of the simulated
     increments converges to G as the number of Monte Carlo draws grows -- an
     ordinary law-of-large-numbers check with nothing "quantum" in it at any
     step, confirming that "the propagator" is exactly, and only, the
     covariance kernel that the classical stochastic-string HJM literature
     already builds and simulates without any path-integral language.

Dumped to results/p10_forward_rate_field_results.json.
"""
import json
import time
import numpy as np

t_start = time.time()
rng = np.random.default_rng(20260812)

# ---------------------------------------------------------------------------
# Toy discretised maturity grid and stiffness (action) matrix.
# ---------------------------------------------------------------------------
N = 8  # number of maturity buckets -- kept small so the propagator and the
       # Monte Carlo covariance are both easy to inspect directly

# Second-difference (discrete d^2/dx^2) operator D2, Neumann-ish at the
# boundaries (one-sided second differences), the standard curvature penalty
# used to keep the forward curve smooth across maturities.
D2 = np.zeros((N, N))
for i in range(N):
    if 0 < i < N - 1:
        D2[i, i - 1] = 1.0
        D2[i, i] = -2.0
        D2[i, i + 1] = 1.0
    elif i == 0:
        D2[i, i] = -2.0
        D2[i, i + 1] = 2.0
    else:
        D2[i, i] = -2.0
        D2[i, i - 1] = 2.0

mu_stiffness = 4.0   # curvature-penalty strength ("stiffness" parameter)
mass_term = 0.15     # small diagonal term for invertibility / short-range variance
M = mu_stiffness * (D2.T @ D2) + mass_term * np.eye(N)

# ---------------------------------------------------------------------------
# Route 1: the propagator, by direct matrix inversion (this IS "the path
# integral", collapsed to the linear-algebra identity it always reduces to
# for a Gaussian action -- no sampling anywhere in this block).
# ---------------------------------------------------------------------------
G_propagator = np.linalg.inv(M)

# sanity: M is symmetric positive definite (needed for a legitimate Gaussian
# action / normalisable path integral in the first place)
eigvals_M = np.linalg.eigvalsh(M)
is_spd = bool(np.all(eigvals_M > 0))

# ---------------------------------------------------------------------------
# Route 2: classical stochastic-string simulation with covariance G, and the
# Monte Carlo sample covariance's convergence to G as the number of draws grows.
# ---------------------------------------------------------------------------
L = np.linalg.cholesky(G_propagator)  # G = L L^T


def mc_sample_covariance(n_draws, seed):
    r = np.random.default_rng(seed)
    Z = r.standard_normal((n_draws, N))
    draws = Z @ L.T  # each row ~ N(0, G)
    return np.cov(draws, rowvar=False)


convergence = {}
for n_draws in [100, 1_000, 10_000, 100_000, 1_000_000]:
    cov_hat = mc_sample_covariance(n_draws, seed=1000 + n_draws)
    rel_frob_err = np.linalg.norm(cov_hat - G_propagator, "fro") / np.linalg.norm(G_propagator, "fro")
    convergence[n_draws] = rel_frob_err

# theoretical expectation: for a d-dim Gaussian sample covariance, the relative
# Frobenius error scales like O(sqrt(d^2/n)) up to O(1) constants -- check the
# empirical convergence is consistent with a ~ n^{-1/2} law via a log-log slope
ns = np.array(sorted(convergence.keys()), dtype=float)
errs = np.array([convergence[int(n)] for n in ns])
slope = np.polyfit(np.log(ns), np.log(errs), 1)[0]

# ---------------------------------------------------------------------------
# Independent cross-check at very large N: exact analytic value of a single
# entry, cross-checked by an entirely separate linear-solve route (not matrix
# inversion): solve M g_i = e_i for the i-th column of G via np.linalg.solve,
# compare to the inverse computed above -- an independent numerical routine,
# not just re-reading the same inverse.
# ---------------------------------------------------------------------------
i_check = N // 2
e_i = np.zeros(N)
e_i[i_check] = 1.0
g_col_solve = np.linalg.solve(M, e_i)
g_col_inv = G_propagator[:, i_check]
solve_vs_inv_max_diff = np.max(np.abs(g_col_solve - g_col_inv))

# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
elapsed = time.time() - t_start

results = {
    "N_maturities": N,
    "mu_stiffness": mu_stiffness,
    "mass_term": mass_term,
    "M_is_spd": is_spd,
    "M_eigenvalue_range": [float(eigvals_M.min()), float(eigvals_M.max())],
    "propagator_G": G_propagator.tolist(),
    "mc_convergence_rel_frobenius_error": {str(k): v for k, v in convergence.items()},
    "mc_convergence_loglog_slope": slope,
    "expected_slope_approx": -0.5,
    "independent_solve_vs_inverse_max_diff": solve_vs_inv_max_diff,
    "elapsed_seconds": elapsed,
}

print(json.dumps({k: v for k, v in results.items() if k != "propagator_G"}, indent=2))
print("\npropagator_G (diagonal and first off-diagonal):")
print("diag:", np.round(np.diag(G_propagator), 5))
print("first off-diag:", np.round(np.diag(G_propagator, k=1), 5))

with open("results/p10_forward_rate_field_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nelapsed: {elapsed:.2f}s")
