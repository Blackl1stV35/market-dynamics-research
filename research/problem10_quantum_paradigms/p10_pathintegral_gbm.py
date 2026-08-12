"""
Problem 10, attempt 1 -- Q1a (base case).

Baaquie's path-integral option pricing (J. Physique I 7 (1997) 1733) is claimed by
this attempt's survey verdict to be a Feynman-Kac computational-bookkeeping dual of
the classical Black-Scholes-Merton diffusion PDE: same transition density, same
price, no new probabilistic content. This script makes that claim concrete and
numerically checks it four independent ways for the base (constant-coefficient)
case, rather than merely citing the theorem:

  (A) Black-Scholes closed form (the textbook classical answer).
  (B) The literal single-step "path integral": the propagator for Baaquie's
      Hamiltonian H = -(sigma^2/2) d^2/dx^2 - (r-sigma^2/2) d/dx is, by direct
      diagonalisation (Fourier), a single Gaussian in x = ln S. The "path integral"
      price is exp(-rT) * integral of the payoff against that Gaussian, evaluated
      by quadrature -- i.e. literally Baaquie's own derivation, carried out.
  (C) The multi-step path integral: discretise [0,T] into N Trotter slices, each
      one an application of the same short-time Gaussian propagator, composed by
      explicit numerical convolution (FFT) on a discretised x-grid, for
      N = 1,2,4,8,16,32,64. This is the actual sum/integral over paths that gives
      the formalism its name, done step by step rather than collapsed by hand into
      (B). If the duality is real, the N-step composition must reproduce (B) to
      the convolution grid's own discretisation error, for EVERY N -- because
      convolving N Gaussians is a closed-form identity, not an approximation that
      improves with the number of Trotter slices, unlike a genuine simulation.
  (D) An explicit finite-difference solution of the backward Kolmogorov PDE
      (Crank-Nicolson on a log-price grid) -- a route with NOTHING borrowed from
      path-integral machinery, included as an independent classical control with
      its own, different (O(dx^2, dt^2)), discretisation error, to show that a
      completely unrelated classical numerical method for the SAME PDE converges
      to the SAME number.

All four are printed and dumped to results/p10_gbm_results.json.
"""
import json
import time
import numpy as np
from scipy.stats import norm
from scipy.integrate import quad

t_start = time.time()

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
S0 = 100.0
K = 100.0
T = 1.0
r = 0.05
sigma = 0.20

x0 = np.log(S0)
mu_T = x0 + (r - 0.5 * sigma ** 2) * T   # mean of x_T under the risk-neutral measure
var_T = sigma ** 2 * T                    # variance of x_T
std_T = np.sqrt(var_T)

# ---------------------------------------------------------------------------
# (A) Black-Scholes closed form
# ---------------------------------------------------------------------------
d1 = (np.log(S0 / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
d2 = d1 - sigma * np.sqrt(T)
bs_price = S0 * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)

# ---------------------------------------------------------------------------
# (B) The single-step path integral: Baaquie's Gaussian propagator, integrated
#     against the payoff by quadrature. This is exactly his eq. for the
#     propagator of H = -(sigma^2/2) d^2/dx^2 - (r - sigma^2/2) d/dx:
#         G(x,T|x0,0) = (1/sqrt(2 pi sigma^2 T)) exp(-(x - mu_T)^2 / (2 sigma^2 T))
#     -- the free-particle-with-drift heat kernel -- times the discount e^{-rT}.
# ---------------------------------------------------------------------------
def payoff(x):
    return np.maximum(np.exp(x) - K, 0.0)


def gaussian_pdf(x, mean, var):
    return np.exp(-0.5 * (x - mean) ** 2 / var) / np.sqrt(2 * np.pi * var)


integrand = lambda x: payoff(x) * gaussian_pdf(x, mu_T, var_T)
# integrate over a wide window; the Gaussian tail beyond 15 std is < 1e-49
lo, hi = mu_T - 15 * std_T, mu_T + 15 * std_T
quad_val, quad_err = quad(integrand, lo, hi, limit=400)
pathintegral_single_step_price = np.exp(-r * T) * quad_val

# ---------------------------------------------------------------------------
# (C) The genuine multi-step path integral via FFT convolution of Gaussian
#     propagators on a discretised x-grid, for a range of Trotter slice counts N.
# ---------------------------------------------------------------------------
def multistep_path_integral_price(N, n_grid=1 << 16, half_width=25.0):
    """
    Discretise x on [x0-half_width, x0+half_width], represent the transition
    density as an array, start as a (numerically regularised) delta function at
    x0, and apply N Chapman-Kolmogorov convolution steps with the per-step
    Gaussian propagator of duration dt = T/N. Then discount the expected payoff
    under the resulting terminal density.
    """
    dt = T / N
    xs = np.linspace(x0 - half_width, x0 + half_width, n_grid, endpoint=False)
    dx = xs[1] - xs[0]

    # initial density: as fine a delta as the grid resolves, centred at x0
    density = np.zeros(n_grid)
    i0 = np.argmin(np.abs(xs - x0))
    density[i0] = 1.0 / dx

    # per-step kernel, centred at 0 in an index-shift sense; build once
    drift = (r - 0.5 * sigma ** 2) * dt
    var_step = sigma ** 2 * dt
    # kernel support: +/- 12 std of the step, sampled at the same dx
    k_half = int(np.ceil(12 * np.sqrt(var_step) / dx)) + 2
    k_idx = np.arange(-k_half, k_half + 1)
    kernel = gaussian_pdf(k_idx * dx, drift, var_step) * dx
    kernel /= kernel.sum()  # exact discrete probability normalisation

    for _ in range(N):
        density = np.convolve(density, kernel, mode="same")

    price = np.exp(-r * T) * np.sum(payoff(xs) * density) * dx
    return price


N_list = [1, 2, 4, 8, 16, 32, 64]
multistep_prices = {}
for N in N_list:
    multistep_prices[N] = multistep_path_integral_price(N)

# ---------------------------------------------------------------------------
# (D) Crank-Nicolson finite-difference solution of the backward Kolmogorov PDE,
#     independent of any path-integral machinery.
#         dC/dt + (r - sigma^2/2) dC/dx + (sigma^2/2) d2C/dx2 - r C = 0
#     solved backward from the terminal payoff. Standard tridiagonal CN scheme.
# ---------------------------------------------------------------------------
def crank_nicolson_price(n_x=2000, n_t=2000, half_width=8.0):
    xs = np.linspace(x0 - half_width, x0 + half_width, n_x)
    dx = xs[1] - xs[0]
    dt = T / n_t

    a = (sigma ** 2) / (2 * dx ** 2)
    b = (r - 0.5 * sigma ** 2) / (2 * dx)

    # tridiagonal coefficients for the operator L[C] = a2 C'' + a1 C' - r C
    alpha = a - b            # coefficient on C[i-1]
    beta = -2 * a - r        # coefficient on C[i]
    gamma = a + b            # coefficient on C[i+1]

    C = payoff(xs).copy()

    # build constant tridiagonal matrices for CN: (I - dt/2 L) C^{n} = (I + dt/2 L) C^{n+1}
    n = n_x
    lower = -0.5 * dt * alpha * np.ones(n)
    diag = (1 - 0.5 * dt * beta) * np.ones(n)
    upper = -0.5 * dt * gamma * np.ones(n)

    lower_rhs = 0.5 * dt * alpha
    diag_rhs = 1 + 0.5 * dt * beta
    upper_rhs = 0.5 * dt * gamma

    # Dirichlet boundary conditions consistent with the payoff's known limits
    # (call price -> 0 as x -> -inf, -> S - K e^{-r tau} as x -> +inf)
    from scipy.linalg import solve_banded

    ab = np.zeros((3, n))
    for step in range(n_t):
        tau_remaining_after = T - (step + 1) * dt  # time-to-maturity after this backward step
        rhs = np.empty(n)
        rhs[1:-1] = (lower_rhs * C[:-2] + diag_rhs * C[1:-1] + upper_rhs * C[2:])
        # boundary values (Dirichlet, analytic limits of the same PDE)
        rhs[0] = 0.0
        rhs[-1] = np.exp(xs[-1]) - K * np.exp(-r * tau_remaining_after)

        ab[0, 1:] = upper[:-1]
        ab[1, :] = diag
        ab[2, :-1] = lower[1:]
        # enforce Dirichlet rows exactly
        ab[1, 0] = 1.0
        ab[0, 1] = 0.0
        ab[1, -1] = 1.0
        ab[2, -2] = 0.0
        rhs[0] = 0.0
        rhs[-1] = np.exp(xs[-1]) - K * np.exp(-r * tau_remaining_after)

        C = solve_banded((1, 1), ab, rhs)

    return np.interp(x0, xs, C)


cn_prices = {}
for (nx, nt) in [(200, 200), (400, 400), (800, 800), (1600, 1600)]:
    cn_prices[f"{nx}x{nt}"] = crank_nicolson_price(n_x=nx, n_t=nt)

# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
elapsed = time.time() - t_start

results = {
    "params": {"S0": S0, "K": K, "T": T, "r": r, "sigma": sigma},
    "A_black_scholes_closed_form": bs_price,
    "B_pathintegral_single_step_quadrature": pathintegral_single_step_price,
    "B_minus_A_abs_diff": abs(pathintegral_single_step_price - bs_price),
    "C_multistep_path_integral": {str(k): v for k, v in multistep_prices.items()},
    "C_max_spread_across_N": max(multistep_prices.values()) - min(multistep_prices.values()),
    "C_vs_A_max_abs_diff": max(abs(v - bs_price) for v in multistep_prices.values()),
    "D_crank_nicolson": cn_prices,
    "D_vs_A_diffs": {k: abs(v - bs_price) for k, v in cn_prices.items()},
    "elapsed_seconds": elapsed,
}

print(json.dumps(results, indent=2))

with open("results/p10_gbm_results.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nelapsed: {elapsed:.2f}s")
