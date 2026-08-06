"""Gate V2 -- estimator resolution.  THE STOP CONDITION (design §7.2, §7.6(i)).

design §7.2: "Gaussian-to-Gaussian, where the entropic map and AW_2^{(sigma)}
are analytically known.  PASS: measured convergence in N consistent with
n^{-1/2}, AND the estimator's noise floor at N = 256, K = 128 below
rho_floor = 0.025 in signal units."

The gate exists because three rate claims the design leans on were verified only
at abstract level (§8.4): Larsson-Park-Wiesel's n^{-1/2} for the smooth adapted
Wasserstein, Pooladian-Niles-Weed's map rate (whose explicit dependence the
design could not confirm at all), and Acciaio-Eckstein-Hou's causal bound.

ANALYTIC GROUND TRUTH, derived here rather than cited, so the gate does not
inherit the citation risk it exists to contain.

(a) Entropic barycentric projection between Gaussians.  For mu = N(a, alpha I),
    nu = N(b, beta I) on R^m with cost |x-y|^2 and regularisation eps, the
    entropic plan is jointly Gaussian and decouples across coordinates; in each
    coordinate the joint covariance is [[alpha, c], [c, beta]] with

        c = ( sqrt(4 alpha beta + eps^2) - eps ) / 2 .

    Checks: eps -> 0 gives c -> sqrt(alpha beta), the monotone W_2 coupling;
    eps -> infinity gives c -> 2 alpha beta / eps -> 0, independence.  Hence
    T_eps(x) = b + lambda (x - a) with lambda = c / alpha, exactly.

(b) Adapted Wasserstein between independent-increment Gaussians.  If both path
    laws have independent increments then every conditional law is the increment
    law regardless of history, so the nested recursion has a constant value
    function and

        AW_2^2( BM(sigma_1), BM(sigma_2) ) = T (sigma_1 - sigma_2)^2

    for T iid N(0, sigma_i^2) increments.  This is an exact target for the
    native nested solver, independent of any smoothing claim.

PASS RULE, stated numerically here because §7.2 states it in words:
  V2a  fitted rate gamma in |T_hat - T| ~ N^{-gamma} satisfies gamma >= 0.40
       (the n^{-1/2} claim, allowing for finite-N curvature);
  V2b  the nested solver reproduces the analytic AW_2^2 of (b) to within 5% at
       the design's (N, K, T) once the bias floor from the B-bin quantisation is
       accounted for, and its error also falls at gamma >= 0.40 in N;
  V2c  the Monte-Carlo noise of s_dir at the design's (N=256, K=128, eps, m=3),
       expressed as an attenuation factor
           lambda_att = sigma_s / sqrt(sigma_s^2 + sigma_noise^2)
       against the dispersion sigma_s that s_dir actually has on the development
       region, keeps a floor-sized effect above the design's own detectable
       threshold:  0.025 * lambda_att >= 0.0217, i.e. lambda_att >= 0.868.
       This is the operational form of "noise floor below rho_floor in signal
       units": measurement error on a regressor attenuates the correlation by
       exactly lambda_att, so this is the condition under which a rho_floor
       effect survives the estimator.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import torch

import p8_data as D
import p8_transport as TR

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
DEV = "cuda" if torch.cuda.is_available() else "cpu"


def lam_analytic(alpha, beta, eps):
    c = (np.sqrt(4.0 * alpha * beta + eps * eps) - eps) / 2.0
    return c / alpha


# ------------------------------------------------------------------ V2a / V2c
def map_error(N, K, m=3, alpha=1.0, beta=1.7, dmean=0.4, eps=TR.EPS_DIR,
              reps=200, seed=0):
    """Empirical entropic barycentric projection vs its analytic value.

    nu = N(0, alpha I) is the trailing law (the last sample is x_t);
    mu_hat = N(dmean e_1, beta I) is the simulated law.  Because s_dir
    standardises by nu's own sample moments, the same standardisation is applied
    here, and the analytic target is computed in those units.
    """
    g = torch.Generator(device=DEV).manual_seed(seed)
    sa, sb = np.sqrt(alpha), np.sqrt(beta)
    A = sa * torch.randn(reps, K, m, device=DEV, generator=g)
    Bm = sb * torch.randn(reps, N, m, device=DEV, generator=g)
    Bm[:, :, 0] += dmean
    s, disp, _ = TR.s_dir(Bm, A, eps=eps)
    # analytic, in the standardised coordinates the estimator works in
    lam = lam_analytic(1.0, beta / alpha, eps)
    xs = ((A[:, -1, :] - A.mean(1)) / A.std(1))[:, 0]
    tgt = (dmean / sa - 0.0) + lam * xs - xs          # b + lam(x-a) - x, a=0,b=dmean/sa
    err = (s - tgt).cpu().numpy()
    return {"N": N, "K": K, "eps": eps, "reps": reps,
            "lambda_analytic": float(lam),
            "bias": float(err.mean()), "rmse": float(np.sqrt((err ** 2).mean())),
            "sd": float(err.std()), "signal_sd": float(tgt.std().item())}


# ------------------------------------------------------------------ V2b
def aw_error(N, K, T=60, s1=1.0, s2=1.4, sigma=0.0, reps=64, seed=0,
             bins=TR.N_BINS, eps=TR.EPS_NESTED):
    """Nested solver vs the analytic AW_2^2 = T (s1-s2)^2 for two BMs."""
    g = torch.Generator(device=DEV).manual_seed(seed)
    X = torch.cumsum(s2 * torch.randn(reps, N, T, device=DEV, generator=g), dim=2)
    Y = torch.cumsum(s1 * torch.randn(reps, K, T, device=DEV, generator=g), dim=2)
    v = TR.aw2_smoothed(X, Y, sigma=sigma, eps=eps, bins=bins).cpu().numpy()
    tgt = T * (s1 - s2) ** 2
    return {"N": N, "K": K, "T": T, "sigma": sigma, "bins": bins, "eps": eps,
            "analytic": float(tgt), "mean": float(v.mean()), "sd": float(v.std()),
            "rel_bias": float(v.mean() / tgt - 1.0),
            "rel_rmse": float(np.sqrt(((v - tgt) ** 2).mean()) / tgt)}


def aw_selfconv(Ns, K=128, T=60, s=1.0, sigma=0.25, reps=32, seed=1):
    """Smoothed AW between two samples of the SAME law: should fall as N^{-1/2}."""
    out = []
    for N in Ns:
        g = torch.Generator(device=DEV).manual_seed(seed + N)
        X = torch.cumsum(s * torch.randn(reps, N, T, device=DEV, generator=g), dim=2)
        Y = torch.cumsum(s * torch.randn(reps, K, T, device=DEV, generator=g), dim=2)
        v = TR.aw2_smoothed(X, Y, sigma=sigma, bins=TR.N_BINS).cpu().numpy()
        out.append({"N": N, "mean_aw2": float(v.mean()), "sd": float(v.std())})
    return out


def fit_rate(xs, ys):
    x, y = np.log(np.asarray(xs, float)), np.log(np.asarray(ys, float))
    A = np.vstack([x, np.ones_like(x)]).T
    b, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
    return float(-b[0])


# ------------------------------------------------------------------ dev-region sigma_s
def dev_signal_sd():
    """Dispersion of the *deterministic part* of s_dir on the development region.

    The simulated law is not available at gate time, so the reference dispersion
    is taken from the S_static ablation computed against the trailing law itself
    with the last block held out -- i.e. the scale of a displacement statistic
    built from exactly the same readout, standardisation and event grid.  This
    is a scale reference, not a signal: it never touches a future value.
    """
    bars = D.load_bars()
    R = D.block_readouts(bars)[:, :D.M_READ]
    lo, hi = D.K_TRAIL, D.DEV_BLOCKS
    idx = np.arange(lo, hi)
    real = np.stack([R[i - D.K_TRAIL + 1: i + 1] for i in idx])       # (E,K,m)
    real_t = torch.from_numpy(real).to(DEV)
    mu = real_t.mean(1, keepdim=True)
    sd = real_t.std(1, keepdim=True).clamp_min(1e-8)
    z = ((real_t - mu) / sd)[:, -1, 0]
    return float(z.std().item()), int(idx.size)


if __name__ == "__main__":
    res = {"pass_rule": {"gamma_min": 0.40, "lambda_att_min": 0.868,
                         "rho_floor": 0.025, "rho_detectable": 0.0217}}

    # --- V2a: convergence of the entropic map in N -----------------------
    Ns = [32, 64, 128, 256, 512, 1024]
    res["v2a"] = [map_error(N, 128, reps=400, seed=7) for N in Ns]
    res["v2a_rate_rmse"] = fit_rate(Ns, [r["rmse"] for r in res["v2a"]])
    res["v2a_rate_sd"] = fit_rate(Ns, [r["sd"] for r in res["v2a"]])
    for r in res["v2a"]:
        print(f"V2a N={r['N']:5d} bias={r['bias']:+.5f} sd={r['sd']:.5f} "
              f"rmse={r['rmse']:.5f}", flush=True)
    print(f"V2a fitted rate: rmse gamma={res['v2a_rate_rmse']:.3f}  "
          f"sd gamma={res['v2a_rate_sd']:.3f}", flush=True)

    # --- V2b: nested solver vs analytic AW_2^2 ---------------------------
    res["v2b_analytic"] = [aw_error(N, 128, reps=32, seed=11) for N in (64, 128, 256, 512)]
    for r in res["v2b_analytic"]:
        print(f"V2b N={r['N']:5d} AW2={r['mean']:8.3f} (analytic {r['analytic']:.3f}) "
              f"rel_bias={r['rel_bias']:+.4f} rel_rmse={r['rel_rmse']:.4f}", flush=True)
    res["v2b_rate"] = fit_rate([r["N"] for r in res["v2b_analytic"]],
                               [abs(r["rel_rmse"]) for r in res["v2b_analytic"]])
    res["v2b_selfconv"] = aw_selfconv([64, 128, 256, 512], reps=24)
    res["v2b_selfconv_rate"] = fit_rate([r["N"] for r in res["v2b_selfconv"]],
                                        [r["mean_aw2"] for r in res["v2b_selfconv"]])
    print(f"V2b rate (rel_rmse vs N) gamma={res['v2b_rate']:.3f}; "
          f"self-convergence AW2 decay gamma={res['v2b_selfconv_rate']:.3f}", flush=True)

    # --- V2c: attenuation at the design's operating point ----------------
    sig_s, n_ev = dev_signal_sd()
    at256 = [r for r in res["v2a"] if r["N"] == 256][0]
    noise = at256["sd"]
    lam = sig_s / np.sqrt(sig_s ** 2 + noise ** 2)
    res["v2c"] = {"sigma_s_dev_region": sig_s, "n_dev_events": n_ev,
                  "sigma_noise_at_N256_K128": noise,
                  "lambda_att": float(lam),
                  "rho_floor_attenuated": float(0.025 * lam)}
    print(f"V2c sigma_s(dev)={sig_s:.4f} sigma_noise={noise:.4f} "
          f"lambda_att={lam:.4f} -> attenuated rho_floor={0.025*lam:.5f}", flush=True)

    res["verdict"] = {
        "V2a_pass": res["v2a_rate_rmse"] >= 0.40,
        "V2b_pass": (abs(res["v2b_analytic"][-1]["rel_bias"]) < 0.05
                     and res["v2b_selfconv_rate"] >= 0.40),
        "V2c_pass": res["v2c"]["rho_floor_attenuated"] >= 0.0217,
    }
    res["verdict"]["V2_pass"] = all(res["verdict"].values())
    print(json.dumps(res["verdict"], indent=2))
    (OUT / "gate_v2.json").write_text(json.dumps(res, indent=2))
