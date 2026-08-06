"""
Independent numerical check of two claims used in the survey:

(C1) For the OU process dX = -kappa*X dt + sigma dW (mu=0 known), the MLE of kappa
     from a continuous record on [0,T] has asymptotic variance 2*kappa/T --
     i.e. it depends on the calendar SPAN T only, NOT on the sampling frequency.
     Discretely-sampled exact-MLE (Gaussian AR(1) transition) should match this
     as Delta -> 0, and should NOT improve as Delta shrinks at fixed T.

(C2) Yu (2012)-type finite-sample bias of kappa-hat is O(1/T), not O(1/n).
"""
import numpy as np

rng_global = np.random.default_rng(20260806)


def simulate_ou(kappa, sigma, T, n, rng):
    """Exact simulation of OU (mu=0) at n+1 equally spaced points on [0,T], stationary start."""
    dt = T / n
    a = np.exp(-kappa * dt)
    s = sigma * np.sqrt((1 - a ** 2) / (2 * kappa))
    x = np.empty(n + 1)
    x[0] = rng.normal(0.0, sigma / np.sqrt(2 * kappa))  # stationary
    eps = rng.normal(0.0, 1.0, n)
    for i in range(n):
        x[i + 1] = a * x[i] + s * eps[i]
    return x


def mle_kappa(x, dt):
    """Exact discrete MLE for OU (mu=0): AR(1) coefficient a-hat = sum(x_i x_{i+1})/sum(x_i^2),
    kappa-hat = -log(a-hat)/dt."""
    x0 = x[:-1]
    x1 = x[1:]
    a_hat = np.dot(x0, x1) / np.dot(x0, x0)
    a_hat = min(max(a_hat, 1e-12), 1 - 1e-12)
    return -np.log(a_hat) / dt


def run(kappa, sigma, T, n, reps, seed):
    rng = np.random.default_rng(seed)
    est = np.array([mle_kappa(simulate_ou(kappa, sigma, T, n, rng), T / n) for _ in range(reps)])
    return est.mean(), est.std(ddof=1)


print("Claim C1/C2 check.  True kappa = 1.0, sigma = 1.0")
print(f"{'T':>6} {'n':>8} {'dt':>8} {'mean(k^)':>10} {'bias':>9} {'sd(k^)':>9} "
      f"{'sqrt(2k/T)':>11} {'pred bias 3/T':>13}")
kappa, sigma, reps = 1.0, 1.0, 4000
for T in (25.0, 50.0, 100.0, 200.0):
    for n_per_unit in (4, 16, 64):
        n = int(T * n_per_unit)
        m, s = run(kappa, sigma, T, n, reps, seed=abs(hash((T, n))) % (2**31))
        print(f"{T:6.0f} {n:8d} {T/n:8.4f} {m:10.4f} {m-kappa:9.4f} {s:9.4f} "
              f"{np.sqrt(2*kappa/T):11.4f} {3.0/T:13.4f}")
    print()

print("Interpretation targets:")
print(" - sd(k^) should track sqrt(2*kappa/T) and be ~flat across n at fixed T  -> C1")
print(" - bias should track ~c/T with c=O(1) and be ~flat across n at fixed T   -> C2")
