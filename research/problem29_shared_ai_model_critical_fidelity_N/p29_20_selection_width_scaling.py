"""p29_20: Monte Carlo test of the finite-batch claims of Theorem D (D3-D5) on the additive class (N-independent mean ODE, theta_- = 0.1537, r = 1.5, rho = 0.85):
 (i) the width W_N(b) of the transition region (10%-90% of P(collusive | theta_0)) scales like 1/sqrt(b) for each N (Prop 4 (iii) survives with N),
 (ii) the ratio W_N(b)/W_2(b) is a bounded factor, compared with the heuristic noise ratio sd(R_N | theta_-)/sd(R_2 | theta_-) = 0.787 (N=26) (D4), (not a theorem).
Same recursion as p29_06 (alpha = 1, beta = 2/3, 1000 retraining steps, classification theta_T > 1/2)."""
from p29_common import *
import numpy as np

start("p29_20")
rng = np.random.default_rng(2020)
r = 1.5
rho = 0.85
TSTEPS = 1000
ALPHA, BETA = 1.0, 2.0 / 3.0


def additive(N):
    n = N - 1
    m = np.arange(n + 1)
    return r + r * m / n, 2 + r * m / n


def run_paths(N, b, theta0, R):
    piH, piL = additive(N)
    z = np.full(R, np.log(theta0 / (1 - theta0)))
    k = np.arange(N + 1)
    for step in range(TSTEPS):
        theta = 1 / (1 + np.exp(-z))
        pH = theta * rho + (1 - theta) * (1 - rho)
        pL = 1 - pH
        RH = np.where(k[None, :] >= 1, k[None, :] * piH[np.clip(k - 1, 0, N - 1)][None, :] / pH[:, None], 0.0)
        RL = np.where(k[None, :] <= N - 1, (N - k[None, :]) * piL[np.clip(k, 0, N - 1)][None, :] / pL[:, None], 0.0)
        Rk = (RH - RL) / N
        mode = rng.random((R, b)) < theta[:, None]
        q = np.where(mode, rho, 1 - rho)
        kk = rng.binomial(N, q)
        Dbar = np.take_along_axis(Rk, kk, axis=1).mean(axis=1)
        z = z + ALPHA / (step + 1)**BETA * Dbar
    return 1 / (1 + np.exp(-z))


def crossing(xs, ps, level):
    """smallest x at which the (monotonised) curve crosses `level`, linear interpolation"""
    ps = np.maximum.accumulate(ps)
    for i in range(1, len(xs)):
        if ps[i] >= level > ps[i - 1]:
            return xs[i - 1] + (level - ps[i - 1]) * (xs[i] - xs[i - 1]) / (ps[i] - ps[i - 1])
    return float("nan")


out = {}
grid = np.linspace(0.02, 0.60, 26)
for N in (2, 26):
    for b in (4, 16, 64):
        ps = np.array([float(np.mean(run_paths(N, b, float(t0), 500) > 0.5)) for t0 in grid])
        lo, mid, hi = crossing(grid, ps, 0.1), crossing(grid, ps, 0.5), crossing(grid, ps, 0.9)
        W = hi - lo
        out[f"N={N},b={b}"] = {"p": ps.tolist(), "theta_10": lo, "theta_50": mid, "theta_90": hi, "width": W, "width_x_sqrt_b": W * np.sqrt(b)}
        print(f"N={N:2d} b={b:2d}: theta_10={lo:.3f} theta_50={mid:.3f} theta_90={hi:.3f} width={W:.3f} width*sqrt(b)={W*np.sqrt(b):.3f}", flush=True)
for b in (4, 16, 64):
    a, c = out[f"N=2,b={b}"]["width"], out[f"N=26,b={b}"]["width"]
    print(f"b={b}: W_26/W_2 = {c/a:.3f}  (heuristic sd ratio 0.787)", flush=True)
save_json(out, os.path.join(RES, "20_selection_width_scaling.json"))
