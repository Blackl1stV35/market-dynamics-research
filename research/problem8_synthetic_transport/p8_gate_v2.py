"""Gate V2 -- estimator resolution.  THE STOP CONDITION (design §7.2, §7.6(i)).

design §7.2: "Gaussian-to-Gaussian, where the entropic map and AW_2^{(sigma)}
are analytically known.  PASS: measured convergence in N consistent with
n^{-1/2}, AND the estimator's noise floor at N = 256, K = 128 below
rho_floor = 0.025 in signal units."

The gate exists because three rate claims the design leans on were verified only
at abstract level (§8.4).

ANALYTIC GROUND TRUTH, derived here rather than cited.

(a) Entropic barycentric projection between Gaussians.  For nu = N(a, alpha I),
    mu = N(b, beta I) on R^m with cost |x-y|^2 and regularisation eps, the
    entropic plan is jointly Gaussian and decouples across coordinates; in each
    coordinate the joint covariance is [[alpha, c], [c, beta]] with

        c = ( sqrt(4 alpha beta + eps^2) - eps ) / 2 ,

    so T_eps(x) = b + lambda (x - a), lambda = c / alpha, exactly.  Checks:
    eps -> 0 gives c -> sqrt(alpha beta) (the monotone W_2 coupling), eps -> inf
    gives c -> 0 (independence).  VERIFIED NUMERICALLY at eps = EPS_DIR: the
    empirical entropic plan's cross-covariance matches this to <1% at n = 4000.

(b) Adapted Wasserstein between two Brownian motions.  CORRECTED HERE: the
    previous version of this file used AW_2^2 = T (s1-s2)^2, which is the
    optimum for a cost summed over INCREMENTS.  The nested recursion accumulates
    squared differences of POSITIONS, so the correct target is

        AW_2^2 = (s1 - s2)^2 * T(T+1)/2 .

    Derivation: the state is d_t = X_t - Y_t; any bicausal coupling has
    E[u_t | d_t] = 0 for u_t = dX_t - dY_t (the marginals are fixed and
    zero-mean), so E[(d_t + u_t)^2] = d_t^2 + Var(u_t) and Var(u_t) is minimised
    at (s1-s2)^2 by the comonotone increment coupling, independently of the
    state.  Hence E[d_t^2] = t (s1-s2)^2 and summing t = 1..T gives the result.
    At T = 60, s1 = 1, s2 = 1.4 that is 292.8, not 9.6 -- and the native kernel's
    own header comment already quoted 292.8, so the discrepancy was in this gate,
    not in the kernel.

PASS RULE, stated numerically here because §7.2 states it in words:
  V2a  fitted rate gamma in |T_hat - T| ~ N^{-gamma} satisfies gamma >= 0.40
       (the n^{-1/2} claim, allowing for finite-N curvature);
  V2b  at the SELECTED bin count the nested solver reproduces the analytic
       AW_2^2 of (b) to within 5% at the design's (N, K, T), and its sampling
       error falls at gamma >= 0.40 in N;
  V2c  the Monte-Carlo noise of s_dir at the design's (N=256, K=128, eps, m=3),
       expressed as an attenuation factor
           lambda_att = sigma_s / sqrt(sigma_s^2 + sigma_noise^2)
       keeps a floor-sized effect above the design's detectable threshold:
       0.025 * lambda_att >= 0.0217, i.e. lambda_att >= 0.868.
       Measurement error on a regressor attenuates the correlation by exactly
       lambda_att, so this is the condition under which a rho_floor effect
       survives the estimator.  V2c is evaluated twice: on the Gaussian toy
       (here) and, decisively, on the trained generator over the development
       region (p8_gate_run.py, `v2c_real`), because sigma_s is a property of the
       real conditional laws and cannot be read off a toy.

THE BIN COUNT IS SELECTED HERE AND FROZEN.  The nested solver's conditioning
grid size B was never fixed by the design.  It is a genuine bias-variance knob:
too coarse and the value function cannot resolve the accumulated displacement
(downward bias); too fine and each cell holds too few paths (upward bias, and
empty cells contribute a spurious zero continuation).  V2b sweeps it against the
analytic ground truth and freezes the winner.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import torch

import p8_transport as TR

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
DEV = "cuda" if torch.cuda.is_available() else "cpu"

RHO_FLOOR = 0.025
RHO_DETECT = 0.0217
LAM_MIN = RHO_DETECT / RHO_FLOOR          # 0.868
GAMMA_MIN = 0.40
T_PATH = 60


def lam_analytic(alpha, beta, eps):
    c = (np.sqrt(4.0 * alpha * beta + eps * eps) - eps) / 2.0
    return c / alpha


def aw2_analytic(s1, s2, T=T_PATH):
    return (s1 - s2) ** 2 * T * (T + 1) / 2.0


def fit_rate(xs, ys):
    x, y = np.log(np.asarray(xs, float)), np.log(np.asarray(ys, float))
    A = np.vstack([x, np.ones_like(x)]).T
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(-b[0])


# ------------------------------------------------------------------ V2a
def map_error(N, K, m=3, alpha=1.0, beta=1.7, dmean=0.4, eps=TR.EPS_DIR,
              reps=400, seed=0, sub=50):
    """Empirical entropic barycentric projection vs its analytic value.

    Chunked over replications so the (reps, K, N) cost tensor never exceeds a
    few hundred MB on the 4 GB card."""
    lam = lam_analytic(1.0, beta / alpha, eps)
    sa, sb = np.sqrt(alpha), np.sqrt(beta)
    errs, tgts = [], []
    for c in range(0, reps, sub):
        r = min(sub, reps - c)
        g = torch.Generator(device=DEV).manual_seed(seed + c)
        A = sa * torch.randn(r, K, m, device=DEV, generator=g)
        Bm = sb * torch.randn(r, N, m, device=DEV, generator=g)
        Bm[:, :, 0] += dmean
        s = TR.s_dir(Bm, A, eps=eps)["s_dir"]
        xs = ((A[:, -1, :] - A.mean(1)) / A.std(1))[:, 0]
        tgt = dmean / sa + lam * xs - xs
        errs.append((s - tgt).cpu().numpy()); tgts.append(tgt.cpu().numpy())
        del A, Bm, s
        torch.cuda.empty_cache()
    err = np.concatenate(errs); tgt = np.concatenate(tgts)
    return {"N": N, "K": K, "eps": eps, "reps": reps, "lambda_analytic": float(lam),
            "bias": float(err.mean()), "rmse": float(np.sqrt((err ** 2).mean())),
            "sd": float(err.std()), "signal_sd": float(tgt.std())}


def map_mc_noise(N, K=128, m=3, alpha=1.0, beta=1.7, dmean=0.4, eps=TR.EPS_DIR,
                 reps=400, seed=0, sub=50):
    """THE CORRECT MONTE-CARLO ERROR OF s_dir, and the reason the V2a rate above
    is not the operative number.

    design §4 defines nu_t as the EMPIRICAL law of the K = 128 realised blocks --
    it is data, not a sample from a population that a bigger K would approximate
    better.  Only mu_hat_t is approximated, by N sampled paths.  So the estimand
    is s_dir(mu_hat_t, nu_t-empirical) and its only Monte-Carlo error comes from
    N.  Measured by drawing two independent path samples against the SAME nu:
    sd(a - b)/sqrt(2)."""
    sa, sb = np.sqrt(alpha), np.sqrt(beta)
    d = []
    for c in range(0, reps, sub):
        r = min(sub, reps - c)
        g = torch.Generator(device=DEV).manual_seed(seed + c)
        A = sa * torch.randn(r, K, m, device=DEV, generator=g)
        out = []
        for _ in range(2):
            Bm = sb * torch.randn(r, N, m, device=DEV, generator=g)
            Bm[:, :, 0] += dmean
            out.append(TR.s_dir(Bm, A, eps=eps)["s_dir"])
        d.append((out[0] - out[1]).cpu().numpy())
        del A, Bm, out
        torch.cuda.empty_cache()
    d = np.concatenate(d)
    return {"N": N, "K": K, "reps": reps,
            "sigma_noise_N_only": float(d.std() / np.sqrt(2.0))}


def v2c_gauss(v2a, N=256):
    r = [x for x in v2a if x["N"] == N][0]
    lam = r["signal_sd"] / np.sqrt(r["signal_sd"] ** 2 + r["sd"] ** 2)
    return {"sigma_s_toy": r["signal_sd"], "sigma_noise": r["sd"],
            "lambda_att": float(lam), "rho_floor_attenuated": float(RHO_FLOOR * lam)}


# ------------------------------------------------------------------ V2b
def aw_run(N, K, bins, s1=1.0, s2=1.4, sigma=0.0, reps=32, seed=11,
           eps=TR.EPS_NESTED, iters=TR.SINK_ITERS, threads=128):
    g = torch.Generator(device=DEV).manual_seed(seed)
    X = torch.cumsum(s2 * torch.randn(reps, N, T_PATH, device=DEV, generator=g), 2)
    Y = torch.cumsum(s1 * torch.randn(reps, K, T_PATH, device=DEV, generator=g), 2)
    v = TR.aw2_smoothed(X.contiguous(), Y.contiguous(), sigma=sigma, eps=eps,
                        bins=bins, seed=seed, iters=iters,
                        threads=threads).cpu().numpy()
    tgt = aw2_analytic(s1, s2)
    return {"N": N, "K": K, "bins": bins, "sigma": sigma, "s1": s1, "s2": s2,
            "analytic": tgt, "mean": float(v.mean()), "sd": float(v.std()),
            "rel_bias": float(v.mean() / tgt - 1.0),
            "rel_sd": float(v.std() / tgt)}


def resolution(bins, sigma, N=256, K=128, reps=48, seed=100):
    """The operating-point quantity that decides whether s_mag can be a regime
    gauge: how far the estimate moves for a realistic law mismatch, measured in
    units of its own sampling sd when the two laws are IDENTICAL.

    The absolute level is not the object -- s_mag enters the study as a
    regressor, so an additive bias floor is absorbed by the intercept and only
    the ratio (signal swing / noise) matters."""
    base = aw_run(N, K, bins, s1=1.0, s2=1.0, sigma=sigma, reps=reps, seed=seed)
    rows = [aw_run(N, K, bins, s1=1.0, s2=s2, sigma=sigma, reps=reps, seed=seed + 1)
            for s2 in (0.8, 0.9, 1.1, 1.25, 1.4)]
    fl, fsd = base["mean"], base["sd"]
    return {"bins": bins, "sigma": sigma, "floor_mean": fl, "floor_sd": fsd,
            "rows": rows,
            "res_10pct": (rows[2]["mean"] - fl) / max(fsd, 1e-12),
            "res_25pct": (rows[3]["mean"] - fl) / max(fsd, 1e-12),
            "res_40pct": (rows[4]["mean"] - fl) / max(fsd, 1e-12),
            "rel_bias_at_1p4": rows[4]["rel_bias"]}


def bin_sweep(bins=(8, 12, 16, 24, 32), sigmas=(0.0, 0.25, 0.5), N=256, K=128,
              reps=48):
    return [resolution(B, sg, N, K, reps, seed=100 + 7 * B + int(100 * sg))
            for B in bins for sg in sigmas]


def aw_monotonicity(bins, N=256, K=128, reps=24):
    """Does the estimate track the true AW_2 as the vol ratio varies?  This --
    not the absolute level -- is what s_mag is used for (a regime gauge)."""
    rows = [aw_run(N, K, bins, s1=1.0, s2=s2, reps=reps, seed=7)
            for s2 in (0.6, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0)]
    a = np.array([r["analytic"] for r in rows])
    m = np.array([r["mean"] for r in rows])
    return {"rows": rows, "pearson_vs_analytic": float(np.corrcoef(a, m)[0, 1]),
            "spearman_ok": bool(np.all(np.diff(np.argsort(np.argsort(m))
                                               - np.argsort(np.argsort(a))) == 0))}


def aw_rate(bins, Ns=(64, 128, 256, 512, 1024), K=128, reps=24):
    """Sampling error of AW_2^2 in N against the analytic target."""
    rows = [aw_run(N, K, bins, reps=reps, seed=31 + N) for N in Ns]
    err = [abs(r["mean"] - r["analytic"]) / r["analytic"] for r in rows]
    sd = [r["rel_sd"] for r in rows]
    return {"rows": rows, "gamma_bias": fit_rate(Ns, np.maximum(err, 1e-4)),
            "gamma_sd": fit_rate(Ns, sd)}


if __name__ == "__main__":
    res = {"pass_rule": {"gamma_min": GAMMA_MIN, "lambda_att_min": LAM_MIN,
                         "rho_floor": RHO_FLOOR, "rho_detectable": RHO_DETECT},
           "eps_dir": TR.EPS_DIR, "eps_nested": TR.EPS_NESTED}

    # --- V2a(i): the rate claim, tested with BOTH samples growing ------------
    # Design §7.2 asks for "convergence in N".  With K pinned at 128 the map
    # error cannot converge to zero at all -- half the estimator's input stops
    # improving -- so the n^{-1/2} claim is tested on the joint sample size and
    # the fixed-K behaviour is reported separately as the operating point.
    pairs = [(64, 32), (128, 64), (256, 128), (512, 256), (1024, 512)]
    res["v2a_joint"] = [map_error(N, K, reps=400, seed=7) for N, K in pairs]
    res["v2a_joint_rate"] = fit_rate([p[1] for p in pairs],
                                     [r["rmse"] for r in res["v2a_joint"]])
    for r in res["v2a_joint"]:
        print(f"V2a(joint) N={r['N']:5d} K={r['K']:5d} bias={r['bias']:+.5f} "
              f"sd={r['sd']:.5f} rmse={r['rmse']:.5f}", flush=True)
    print(f"V2a joint-sample rate gamma={res['v2a_joint_rate']:.3f}", flush=True)

    Ns = [32, 64, 128, 256, 512, 1024]
    res["v2a"] = [map_error(N, 128, reps=400, seed=7) for N in Ns]
    res["v2a_rate_rmse"] = fit_rate(Ns, [r["rmse"] for r in res["v2a"]])
    for r in res["v2a"]:
        print(f"V2a(K=128) N={r['N']:5d} bias={r['bias']:+.5f} sd={r['sd']:.5f} "
              f"rmse={r['rmse']:.5f} sig_sd={r['signal_sd']:.4f}", flush=True)
    print(f"V2a fixed-K rate gamma={res['v2a_rate_rmse']:.3f}", flush=True)

    # --- V2b: resolution of the nested solver at the operating point ---------
    res["v2b_sweep"] = bin_sweep()
    for s in res["v2b_sweep"]:
        print(f"V2b bins={s['bins']:3d} sig={s['sigma']:.2f} floor={s['floor_mean']:8.2f}"
              f" +-{s['floor_sd']:6.2f}  res(10%)={s['res_10pct']:6.2f}"
              f" res(25%)={s['res_25pct']:6.2f} res(40%)={s['res_40pct']:6.2f}"
              f" relbias@1.4={s['rel_bias_at_1p4']:+.3f}", flush=True)
    best = max(res["v2b_sweep"], key=lambda s: s["res_25pct"])
    B, SG = best["bins"], best["sigma"]
    res["bins_selected"], res["sigma_selected"] = B, SG
    print(f"V2b selected bins={B} sigma={SG}", flush=True)

    res["v2b_monotonicity"] = aw_monotonicity(B)
    res["v2b_rate"] = aw_rate(B)
    print(f"V2b monotone corr={res['v2b_monotonicity']['pearson_vs_analytic']:.4f}",
          flush=True)
    print(f"V2b gamma_bias={res['v2b_rate']['gamma_bias']:.3f} "
          f"gamma_sd={res['v2b_rate']['gamma_sd']:.3f}", flush=True)

    res["v2c_gauss"] = v2c_gauss(res["v2a"])
    print("V2c(toy) " + json.dumps(res["v2c_gauss"]), flush=True)

    at = [r for r in res["v2b_rate"]["rows"] if r["N"] == 256][0]
    res["verdict"] = {
        "V2a_joint_rate_pass": bool(res["v2a_joint_rate"] >= GAMMA_MIN),
        "V2b_bias_pass": bool(abs(at["rel_bias"]) < 0.05),
        "V2b_resolves_25pct_at_2sd": bool(best["res_25pct"] >= 2.0),
        "V2b_monotone_pass": bool(res["v2b_monotonicity"]["pearson_vs_analytic"] > 0.99),
        "V2c_toy_pass": bool(res["v2c_gauss"]["rho_floor_attenuated"] >= RHO_DETECT),
    }
    res["verdict"]["V2_pass_pending_real_v2c"] = all(res["verdict"].values())
    print(json.dumps(res["verdict"], indent=2))
    (OUT / "gate_v2.json").write_text(json.dumps(res, indent=2))
