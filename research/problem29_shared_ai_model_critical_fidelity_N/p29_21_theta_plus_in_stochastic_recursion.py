"""p29_21: does the stochastic recursion (E) with N sellers and finite batch settle at the closed-form theta_+(N, rho) of claim C3?
Quadratic mean-field families (Table-1 based), rho = 0.85, theta_0 = 0.5, b = 64, alpha = 1, beta = 2/3, 3000 retraining steps, 300 paths.
Prediction (p29_13 closed form): (C_H,C_L) = (0.3,0): theta_+ = 0.94574 (N=2), 0.93679 (N=6); (0,0.3): 0.75836 (N=2), 0.78060 (N=6).
Mean over paths of the final theta is compared with the prediction (paths that lock into theta = 0 are reported separately)."""
from p29_common import *
from p29_rc import *
import numpy as np

start("p29_21")
rng = np.random.default_rng(2121)
rho = 0.85
r = 1.5
TSTEPS = 3000
ALPHA, BETA = 1.0, 2.0 / 3.0


def run(N, b, theta0, R, piH, piL):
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


def theta_plus(piH, piL):
    D0, a, b = abD(piH, piL, rho)
    t = 2 * rho - 1
    kappa = (t * D0 + a * rho + b * (1 - rho)) / (rho * (1 - rho))
    z = np.sort(np.roots([kappa, b - a - kappa, a]).real)
    return (z - (1 - rho)) / t


out = {}
for (CH, CL) in ((0.3, 0.0), (0.0, 0.3)):
    fH = lambda x, CH=CH: r + r * x + CH * x * x
    fL = lambda x, CL=CL: 2 + r * x + CL * x * x
    for N in (2, 6):
        piH, piL = mf_pair(fH, fL, N)
        tm, tp = theta_plus(piH, piL)
        th = run(N, 64, 0.5, 300, piH, piL)
        hi = th[th > 0.5]
        out[f"({CH},{CL}) N={N}"] = {"theta_plus_pred": float(tp), "theta_minus_pred": float(tm), "n_collusive": int(len(hi)), "mean_final_theta_collusive": float(hi.mean()) if len(hi) else None,
                                     "sd_final": float(hi.std()) if len(hi) else None}
        print(f"(C_H,C_L)=({CH},{CL}) N={N}: predicted theta_+={tp:.4f}  simulated mean final theta (collusive paths, n={len(hi)}) = {hi.mean():.4f}  sd {hi.std():.4f}", flush=True)
save_json(out, os.path.join(RES, "21_theta_plus_in_stochastic_recursion.json"))
