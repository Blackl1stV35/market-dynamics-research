"""p29_06: claim C6 (mean-field limit numbers) and C7 (finite batch, N and batch size).
Part 1 (exact): per-round score R_N(k) = (1/N)[k Pi_H(k-1)/pH - (N-k) Pi_L(k)/pL],  k | M ~ Bin(N, q_M).  E[R_N] = Delta_N (checked),
                Var(R_N | theta) exactly by enumeration over k, its N -> infinity limit theta(1-theta) delta^2.
Part 2 (Monte Carlo of the actual recursion): reproduce the paper's Example 2 (N = 2, rho = .85, r = 1.5, theta_0 = 1/2, alpha = 1, beta = 2/3,
                1000 retraining steps; paper: 15%, 70%, 95%, 100% collusive for b = 1, 4, 16, 64 with 20 paths), then N = 6 and N = 26 for the SAME
                additive (N-independent-drift) payoffs.  Also the 50% point and 10-90% width of theta_0 for each N and b.
Seeds fixed. numpy only."""
from p29_common import *
import numpy as np
from scipy.stats import binom

start("p29_06")
out = {}
r = 1.5
rho = 0.85


def additive_arrays(N, r=r):
    n = N - 1
    m = np.arange(n + 1)
    return r + r * m / n, 2 + r * m / n            # Pi_H(m), Pi_L(m): pairwise average of Table 1


def R_table(N, theta, piH, piL, rho=rho):
    """R_N(k) for k = 0..N (k = number of H recommendations in the round)."""
    pH = theta * rho + (1 - theta) * (1 - rho)
    pL = 1 - pH
    k = np.arange(N + 1)
    RH = np.where(k >= 1, k * piH[np.clip(k - 1, 0, N - 1)] / pH, 0.0)
    RL = np.where(k <= N - 1, (N - k) * piL[np.clip(k, 0, N - 1)] / pL, 0.0)
    return (RH - RL) / N


def moments(N, theta, piH, piL, rho=rho):
    Rk = R_table(N, theta, piH, piL, rho)
    k = np.arange(N + 1)
    pk = theta * binom.pmf(k, N, rho) + (1 - theta) * binom.pmf(k, N, 1 - rho)
    mean = float(np.dot(pk, Rk))
    var = float(np.dot(pk, Rk**2) - mean**2)
    condH = float(np.dot(binom.pmf(k, N, rho), Rk))
    condL = float(np.dot(binom.pmf(k, N, 1 - rho), Rk))
    return mean, var, condH, condL


# ---- Part 1 ----
rows = []
for theta in (0.154, 0.5, 0.846):
    for N in (2, 3, 4, 6, 11, 26, 101, 1001, 5001):
        piH, piL = additive_arrays(N)
        mean, var, cH, cL = moments(N, theta, piH, piL)
        # Delta_N from the three-number formula (float)
        n = N - 1
        wH = theta * rho / (theta * rho + (1 - theta) * (1 - rho))
        wL = theta * (1 - rho) / (theta * (1 - rho) + (1 - theta) * rho)
        def B(pi, q):
            m = np.arange(n + 1)
            return float(np.dot(pi, binom.pmf(m, n, q)))
        Dl = wH * B(piH, rho) + (1 - wH) * B(piH, 1 - rho) - wL * B(piL, rho) - (1 - wL) * B(piL, 1 - rho)
        delta = cH - cL
        rows.append({"theta": theta, "N": N, "E[R]": mean, "Delta_N": Dl, "abs(E[R]-Delta_N)": abs(mean - Dl), "Var(R_N)": var, "sd": var**0.5,
                     "delta=E[R|M=H]-E[R|M=L]": delta, "theta(1-theta)delta^2": theta * (1 - theta) * delta**2})
out["part1"] = rows
print("Part 1 (additive class, rho=.85, r=1.5):  theta, N, E[R], Delta_N, Var(R_N), limit theta(1-theta)delta^2")
for x in rows:
    print("  th=%.3f N=%5d  E[R]=%.6f Delta=%.6f  |diff|=%.1e  Var=%.5f  sd=%.4f  lim=%.5f" %
          (x["theta"], x["N"], x["E[R]"], x["Delta_N"], x["abs(E[R]-Delta_N)"], x["Var(R_N)"], x["sd"], x["theta(1-theta)delta^2"]))
maxdiff = max(x["abs(E[R]-Delta_N)"] for x in rows)
print("max |E[R_N] - Delta_N| =", maxdiff, "(unbiasedness of the N-seller IPW score)")

# ---- Part 2: Monte Carlo of the stochastic recursion ----
rng = np.random.default_rng(29_06)
TSTEPS = 1000
ALPHA, BETA = 1.0, 2.0 / 3.0


def run_paths(N, b, theta0, R, piH=None, piL=None):
    if piH is None:
        piH, piL = additive_arrays(N)
    z = np.full(R, np.log(theta0 / (1 - theta0)))
    k = np.arange(N + 1)
    for step in range(TSTEPS):
        theta = 1 / (1 + np.exp(-z))
        pH = theta * rho + (1 - theta) * (1 - rho)
        pL = 1 - pH
        # per-path score table R_N(k): shape (R, N+1)
        RH = np.where(k[None, :] >= 1, k[None, :] * piH[np.clip(k - 1, 0, N - 1)][None, :] / pH[:, None], 0.0)
        RL = np.where(k[None, :] <= N - 1, (N - k[None, :]) * piL[np.clip(k, 0, N - 1)][None, :] / pL[:, None], 0.0)
        Rk = (RH - RL) / N
        mode = rng.random((R, b)) < theta[:, None]
        q = np.where(mode, rho, 1 - rho)
        kk = rng.binomial(N, q)
        Dbar = np.take_along_axis(Rk, kk, axis=1).mean(axis=1)
        z = z + ALPHA / (step + 1)**BETA * Dbar
    return 1 / (1 + np.exp(-z))


# paper's Example 2 reproduction (N = 2, theta0 = 1/2)
ex2 = {}
for b in (1, 4, 16, 64):
    th = run_paths(2, b, 0.5, 2000)
    p = float(np.mean(th > 0.5))
    ex2[b] = p
    print(f"Example-2 reproduction N=2 b={b}: fraction of paths with theta_T > 1/2 = {p:.3f}  (paper, 20 paths: {dict([(1,.15),(4,.70),(16,.95),(64,1.0)])[b]})", flush=True)
out["example2_reproduction_N2"] = ex2

# N dependence for the additive class at theta0 = 1/2 and around the separatrix
grid0 = np.array([0.08, 0.12, 0.16, 0.20, 0.24, 0.30, 0.40, 0.50])
tab = {}
for N in (2, 6, 26):
    for b in (1, 4, 16):
        ps = []
        for th0 in grid0:
            th = run_paths(N, b, float(th0), 800)
            ps.append(float(np.mean(th > 0.5)))
        tab[f"N={N},b={b}"] = ps
        print(f"N={N:2d} b={b:2d}  P(collusive | theta0) over theta0={list(grid0)}: {[round(p, 3) for p in ps]}", flush=True)
out["part2_selection_probability"] = {"theta0_grid": grid0.tolist(), "table": tab}
save_json(out, os.path.join(RES, "06_batch_noise_and_selection.json"))
