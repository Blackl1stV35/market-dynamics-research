"""
Second-referee pass (2026-09-25, branch ...-r2) -- a small PROBE of hypothesis (V4-loc) of Theorem L1.  Fresh code
(own generator, own estimator, Philox RNG with seeds not used in Exps 1-6), light: d = 300, float32 panel <= 20 MB,
single process.  Nothing here PROVES or REFUTES L1; it looks at one family only.

(V4-loc) says  ||Qhat - Q|| = O_p(d^{alpha_r(u0) - alpha_1(u0)})  for a WHOLE-SAMPLE Qhat while the strengths drift.
The proof of L1 (step 2) uses only M = Q'Qhat, and for the upper bound R = O_p(1) it only needs the strong->weak
entries |M_1j| = O_p(sqrt(dbar_j/dbar_1)), i.e. HALF of V4-loc's exponent (algebra in the note, Second referee pass).
This probe records, for r = 2, alpha_1 = 1, C = 1:
   e_j   = ||Qhat_j - Q_j||  (sign-aligned)          M12 = |Q_1'Qhat_2|,  M21 = |Q_2'Qhat_1|
   b     = d^{alpha_2(u0) - 1}  (V4-loc rate),  sqrt(b) (half exponent)
   R_j   = Shat_jj / dbar_j  and  alphahat_j(u0;h) - alpha_j(u0)  (vs 1/log d)
Configurations (u0 = 0.5, h = 0.17 so that theta*L*h <= 1 with L = 1):
   const05 : alpha_2 = 0.5 everywhere (a Chen-Lam-type constant-strength control at their boundary alpha_r = alpha_1/2)
   dip     : alpha_2(u) = min(0.9, 0.5 + |u - 0.5|)     (local strength 0.5 at u0, whole-sample dominated by 0.9)
   peak    : alpha_2(u) = max(0.5, 0.9 - |u - 0.5|)     (local strength 0.9 at u0)
NOTE: the referee's own stress design (alpha_2 dipping to 0.3 at u0) violates (V5-loc) alpha_r >= alpha_1/2; the dip
here (0.5) satisfies it with equality.
"""
import json
import time

import numpy as np

OUT = "results/p24_r2_check_v4loc_probe.json"
D = 300
SIGMA = 1.0
U0 = 0.5
H = 0.17
TS = [1000, 4000, 16000]
N_SEEDS = 5
CHUNK = 4000


def alpha2(cfg, u):
    if cfg == "const05":
        return np.full_like(u, 0.5)
    if cfg == "dip":
        return np.minimum(0.9, 0.5 + np.abs(u - 0.5))
    if cfg == "peak":
        return np.maximum(0.5, 0.9 - np.abs(u - 0.5))
    raise ValueError(cfg)


def one_run(cfg, T, seed):
    rng = np.random.Generator(np.random.Philox(np.random.SeedSequence([7_240_925, seed, T, 17])))
    Qraw = rng.standard_normal((D, 2))
    Q, _ = np.linalg.qr(Qraw)                      # D x 2, Q'Q = I
    u = (np.arange(1, T + 1) - 0.5) / T
    sd = np.stack([np.sqrt(float(D)) * np.ones(T), np.sqrt(float(D) ** alpha2(cfg, u))], axis=1)   # T x 2
    X = np.empty((T, D), dtype=np.float32)
    for lo in range(0, T, CHUNK):
        hi = min(T, lo + CHUNK)
        F = rng.standard_normal((hi - lo, 2)) * sd[lo:hi]
        E = SIGMA * rng.standard_normal((hi - lo, D))
        X[lo:hi] = (F @ Q.T + E).astype(np.float32)
    S = np.zeros((D, D))
    for lo in range(0, T, CHUNK):
        xb = X[lo:lo + CHUNK].astype(np.float64)
        S += xb.T @ xb
    S /= T
    w, V = np.linalg.eigh(S)
    Qh = V[:, ::-1][:, :2]
    for j in range(2):
        if Qh[:, j] @ Q[:, j] < 0:
            Qh[:, j] = -Qh[:, j]
    M = Q.T @ Qh
    e = [float(np.linalg.norm(Qh[:, j] - Q[:, j])) for j in range(2)]
    win = np.where(np.abs(u - U0) <= H)[0]
    Y = X[win].astype(np.float64) @ Qh
    Sh = (Y ** 2).mean(0)
    theta = np.log(D)
    dbar = np.array([float(D) * 1.0, float(np.mean(float(D) ** alpha2(cfg, u[win])))])
    a_true = np.array([1.0, float(alpha2(cfg, np.array([U0]))[0])])
    a_hat = np.log(Sh) / theta
    return {"e1": e[0], "e2": e[1], "M12": abs(float(M[0, 1])), "M21": abs(float(M[1, 0])),
            "R": (Sh / dbar).tolist(), "alpha_err": (a_hat - a_true).tolist(), "n_window": int(len(win)),
            "alpha2_u0": float(a_true[1])}


def main():
    t0 = time.time()
    rows = []
    theta = np.log(D)
    for cfg in ["const05", "dip", "peak"]:
        for T in TS:
            runs = [one_run(cfg, T, s) for s in range(N_SEEDS)]
            a2u0 = runs[0]["alpha2_u0"]
            b = float(D ** (a2u0 - 1.0))
            row = {
                "config": cfg, "T": T, "n_window": runs[0]["n_window"], "d^gamma": float(D ** (1 + 1 - 2 * a2u0)),
                "V4loc_rate_d^(a2(u0)-1)": b, "half_exponent_rate": float(np.sqrt(b)),
                "e1_mean": float(np.mean([r["e1"] for r in runs])), "e2_mean": float(np.mean([r["e2"] for r in runs])),
                "M12_mean": float(np.mean([r["M12"] for r in runs])), "M12_max": float(np.max([r["M12"] for r in runs])),
                "M21_mean": float(np.mean([r["M21"] for r in runs])),
                "R1_mean": float(np.mean([r["R"][0] for r in runs])), "R2_mean": float(np.mean([r["R"][1] for r in runs])),
                "R2_min": float(np.min([r["R"][1] for r in runs])),
                "alpha_err2_mean": float(np.mean([r["alpha_err"][1] for r in runs])),
                "alpha_err2_absmax": float(np.max(np.abs([r["alpha_err"][1] for r in runs]))),
                "alpha_err1_mean": float(np.mean([r["alpha_err"][0] for r in runs])),
                "one_over_logd": float(1 / theta),
            }
            rows.append(row)
            print({k: (round(v, 5) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
    json.dump({"d": D, "sigma": SIGMA, "u0": U0, "h": H, "n_seeds": N_SEEDS, "rows": rows,
               "elapsed_s": time.time() - t0}, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
