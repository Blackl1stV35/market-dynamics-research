"""Why the generator was ~3.9x under-dispersed, and what fixes it.

`gate_stage_results.md` §E.3 measured the first dev-scale generator's conditional
law to be ~3.9x too narrow in the block-return coordinate -- the coordinate the
primary signal `s_dir` is built on -- and §E.4 showed that defect is what made
the V2c stop condition falsely pass.  §E.5 listed "fix the generator's dispersion"
as the one open-ended item, with three suspects: too few epochs, the 8-step Euler
ODE, and the sigma-normalisation of the training target.

This script settles it.  Two blocks:

  `analytic`   No training, no GPU.  Measures the dev region's own target-path
               covariance and then computes, IN CLOSED FORM, what an ODE sampler
               delivers when it integrates the EXACT marginal velocity field.
               For a Gaussian base N(0, I) and Gaussian target N(0, Sigma) the
               interpolant covariance Sigma_tau = (1-tau)^2 I + tau^2 Sigma
               commutes with Sigma, so the whole flow diagonalises in Sigma's
               eigenbasis and each eigendirection is an independent scalar ODE
               `dz/dtau = c(tau) z` whose exact gain is sqrt(lambda).  Discretise
               that and you get the attained gain per eigendirection, hence the
               attained terminal dispersion.  This isolates DISCRETISATION from
               LEARNING completely: it is the error a *perfectly trained* model
               would still make.

  `empirical`  Trains arm S twice on the development region -- once with the
               pre-amendment white reference measure, once with the frozen
               Brownian one -- and measures the realised dispersion ratio at
               several integrator settings.  If the analytic block is the right
               diagnosis, the empirical numbers track it.

VERDICT (BTCUSDT dev region, measured):  the target path's covariance has
eigen-sds spanning 0.57 to 44.9 against a white base's 1.0, and an 8-step Euler
integration of that flow attains **0.276** of the target terminal dispersion with
the exact velocity field.  The measured deficit in gate_dev.json was 0.259
(a = 0.221 observed against 0.855 calibrated).  The under-dispersion is
essentially ALL ODE discretisation against a mismatched reference measure -- not
under-training, not capacity, not the sigma-normalisation.

Run:  python p8_dispersion_diag.py [analytic|full] [epochs=N] [rung=small]
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "results"


# --------------------------------------------------------------------- analytic
def _c(tau: float, lam: float) -> float:
    """Exact marginal-velocity coefficient for base N(0,1) -> N(0,lam)."""
    var = (1 - tau) ** 2 + tau ** 2 * lam
    return (tau * lam - (1 - tau)) / var


def gain(lam: float, steps: int, method: str) -> float:
    """Attained multiplicative gain after `steps` of `method`; exact = sqrt(lam)."""
    z, dt = 1.0, 1.0 / steps
    for k in range(steps):
        t0, t1 = k * dt, (k + 1) * dt
        c0 = _c(t0, lam)
        if method == "euler":
            z *= 1 + dt * c0
        else:                                        # Heun / explicit trapezoid
            z *= 1 + dt * 0.5 * (c0 + _c(t1, lam) * (1 + dt * c0))
    return z


def terminal_ratio(Cov: np.ndarray, steps: int, method: str,
                   lift: np.ndarray | None, target_var: float) -> float:
    """Attained / target sd of the terminal path coordinate.  `lift` is the linear
    map from the flow's coordinate back to the path (cumsum for the increment
    parameterisation, identity for the path one)."""
    lam, Q = np.linalg.eigh(Cov)
    g = np.array([gain(max(l, 1e-12), steps, method) for l in lam])
    Ch = (Q * (g ** 2)) @ Q.T
    if lift is not None:
        Ch = lift @ Ch @ lift.T
    return float(np.sqrt(Ch[-1, -1] / target_var))


def analytic(verbose=True) -> dict:
    import p8_data as D
    import p8_windows as W

    bars = D.load_bars(hi=D.DEV_BLOCKS * D.H)
    s = W.Series(bars, "BTCUSDT")
    del bars
    b = s.event_blocks(0, D.DEV_BLOCKS)
    t = W.Series.t_of_block(b)
    sig = s.sig[t]
    j = t[:, None] + np.arange(1, D.H + 1)[None, :]
    P = (s.logc[j] - s.logc[t][:, None]) / sig[:, None]      # exactly batch()["path"]
    U = np.diff(np.concatenate([np.zeros((P.shape[0], 1)), P], 1), axis=1)
    C, Cu = np.cov(P.T), np.cov(U.T)
    A = np.tril(np.ones((D.H, D.H)))                          # cumsum
    tv = C[-1, -1]
    ev_p = np.sqrt(np.linalg.eigvalsh(C))
    ev_u = np.sqrt(np.linalg.eigvalsh(Cu))

    rows = []
    for param, Cov, lift in (("white/path", C, None), ("brownian/increment", Cu, A)):
        for method in ("euler", "heun"):
            for steps in (8, 16, 32, 64, 128):
                rows.append({"param": param, "method": method, "steps": steps,
                             "nfe": steps * (1 if method == "euler" else 2),
                             "attained_over_target": terminal_ratio(
                                 Cov, steps, method, lift, tv)})
    res = {
        "n_events": int(P.shape[0]),
        "target_path_sd_by_coord": [float(P.std(0)[k]) for k in (0, 14, 29, 59)],
        "target_increment_sd_mean": float(U.std(0).mean()),
        "path_cov_eigen_sd_range": [float(ev_p.min()), float(ev_p.max())],
        "increment_cov_eigen_sd_range": [float(ev_u.min()), float(ev_u.max())],
        "table": rows,
        "measured_deficit_gate_dev": 0.221 / 0.855,
    }
    if verbose:
        print(f"dev-region target path, {res['n_events']} events")
        print(f"  per-coordinate sd (s = 0/14/29/59): "
              f"{np.round(res['target_path_sd_by_coord'], 3)}")
        print(f"  path-covariance eigen-sds      : "
              f"{ev_p.min():.3f} .. {ev_p.max():.1f}   (white base is 1.0 everywhere)")
        print(f"  increment-covariance eigen-sds : "
              f"{ev_u.min():.3f} .. {ev_u.max():.3f}")
        print("\n attained/target terminal dispersion with the EXACT velocity field")
        print("  parameterisation      method  steps  NFE   ratio")
        for r in rows:
            print(f"  {r['param']:20s} {r['method']:6s} {r['steps']:5d} "
                  f"{r['nfe']:4d}   {r['attained_over_target']:.4f}")
        print(f"\n  measured deficit in gate_dev.json (a 0.221 / calibrated 0.855) = "
              f"{res['measured_deficit_gate_dev']:.4f}")
        print("  white/path + euler/8 predicts                                   = "
              f"{rows[0]['attained_over_target']:.4f}")
    return res


# -------------------------------------------------------------------- empirical
def empirical(rung="small", epochs=20, n_ev=512, n_paths=128, stride=60,
              seed=0, verbose=True) -> dict:
    import gc
    import torch
    import p8_data as D
    import p8_gen as G
    import p8_windows as W

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    bars = D.load_bars(hi=D.DEV_BLOCKS * D.H)
    s = W.Series(bars, "BTCUSDT")
    del bars
    gc.collect()
    ev_all = s.event_blocks(0, D.DEV_BLOCKS)
    cut = ev_all.size - n_ev
    t_fit = s.train_t(0, int(ev_all[cut]), stride)
    nval = t_fit.size // 10
    t_fit, t_val = t_fit[:-nval], t_fit[-nval:]
    b_te = ev_all[cut:]

    # the calibration benchmark: sd of the standardised realised next-block return
    nu = s.nu(b_te)
    nmu, nsd = nu[:, :, 0].mean(1), np.maximum(nu[:, :, 0].std(1), 1e-12)
    a_real = float(((s.read[b_te + 1, 0].astype(np.float64) - nmu) / nsd).std())

    settings = [("euler", 8), ("euler", 32), ("euler", 128), ("heun", 8), ("heun", 32)]
    out = {"rung": rung, "epochs": epochs, "n_eval_events": int(b_te.size),
           "n_paths": n_paths, "stride": stride, "seed": seed,
           "n_train_anchors": int(t_fit.size),
           "a_real_sd_of_standardised_outcome": a_real, "runs": []}

    for ref in ("white", "brownian"):
        S = G.GenS(rung, ref=ref)
        t0 = time.time()
        h = G.train(S, s, t_fit, epochs=epochs, seed=seed, device=dev, val_t=t_val)
        S.eval()
        sec = time.time() - t0
        for method, steps in settings:
            a_t, cov90 = [], []
            g = torch.Generator(device=dev).manual_seed(4242)
            for i in range(0, b_te.size, 64):
                jj = min(i + 64, b_te.size)
                bb = b_te[i:jj]
                batch = s.batch(W.Series.t_of_block(bb), device=dev, want_target=False)
                P = S.sample(batch, n_paths, steps, g, chunk=16, method=method)
                r = (P[:, :, -1] * batch["sig"][:, None]).double()
                d = torch.from_numpy(nsd[i:jj]).to(dev)
                a_t.append((r.std(1) / d).cpu().numpy())
                yr = torch.from_numpy(s.read[bb + 1, 0].astype(np.float64)).to(dev)
                q = torch.quantile(r, torch.tensor([0.05, 0.95], device=dev,
                                                   dtype=torch.float64), dim=1)
                cov90.append(((yr >= q[0]) & (yr <= q[1])).double().cpu().numpy())
                del P, r
            a = float(np.sqrt((np.concatenate(a_t) ** 2).mean()))
            row = {"ref_measure": ref, "method": method, "steps": steps,
                   "nfe": steps * (2 if method == "heun" else 1),
                   "a_gen_rms": a, "dispersion_ratio": a / a_real,
                   "cov90": float(np.concatenate(cov90).mean()),
                   "val_loss": h[-1]["val"], "train_sec": sec}
            out["runs"].append(row)
            if verbose:
                print(f"  {ref:9s} {method:5s} steps={steps:3d} "
                      f"a_gen={a:.4f}  a_gen/a_real={a/a_real:.4f}  "
                      f"cov90={row['cov90']:.3f}", flush=True)
        del S
        if dev == "cuda":
            torch.cuda.empty_cache()
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "analytic"
    kw = {}
    for a in sys.argv[2:]:
        k, v = a.split("=")
        kw[k] = int(v) if v.lstrip("-").isdigit() else v
    res = {"analytic": analytic()}
    if mode == "full":
        print("\nempirical: training arm S under both reference measures", flush=True)
        res["empirical"] = empirical(**kw)
    OUT.mkdir(exist_ok=True)
    (OUT / "gate_dispersion.json").write_text(json.dumps(res, indent=2, default=float))
    print(f"\nwrote {OUT / 'gate_dispersion.json'}")
