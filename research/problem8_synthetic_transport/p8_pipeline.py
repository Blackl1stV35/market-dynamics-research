"""Problem 8 -- the end-to-end pipeline: train -> sample -> transport -> test.

One function, `run`, takes a bar series (real or synthetic, it cannot tell) plus
a train/OOS block split and returns the per-event arrays every gate and every
arm needs.  Gates V0/V1/V4 call it on synthetic DGPs; §7.3/§7.4 call it on the
development region.  Nothing here reads a fold outside the split it is given.

ARMS (design §3.2), all on the identical F_t built by p8_windows:
  U       unconditional floor  -- training-window mean (the point forecast of the
                                  stationary block bootstrap of 60-min blocks)
  E       econometric control  -- AR(1) for DIR, HAR-RV for MAG
  D       matched forecaster   -- same backbone/seed/budget, quantile-CRPS head
  S       transport signal     -- s_dir (DIR) / s_mag (MAG)
  S^-     ablation             -- the generator's own conditional mean / mean log RV
  S_static ablation            -- plain 1-D monotone-rearrangement displacement

RAM (design §6.2's "one hard local constraint"): OOS events are processed in
chunks and only the pre-registered functionals are retained; the (E, N, 60) path
tensor is never materialised for the whole fold.
"""
from __future__ import annotations

import numpy as np
import torch

import p8_data as D
import p8_gen as G
import p8_transport as TR
import p8_windows as W


# ------------------------------------------------------------------ econometric arms
def _har_design(logrv: np.ndarray, b: np.ndarray) -> np.ndarray:
    c = np.concatenate([[0.0], np.cumsum(logrv)])
    m24 = (c[b + 1] - c[b - 23]) / 24.0
    m128 = (c[b + 1] - c[b - 127]) / 128.0
    return np.stack([np.ones_like(m24), logrv[b], m24, m128], axis=1)


def fit_econ(series: W.Series, b_tr: np.ndarray) -> dict:
    r = series.read[:, 0].astype(np.float64)
    lv = np.log(np.maximum(series.read[:, 1].astype(np.float64), 1e-12))
    X = _har_design(lv, b_tr)
    coef_har = np.linalg.lstsq(X, lv[b_tr + 1], rcond=None)[0]
    Xa = np.stack([np.ones_like(b_tr, dtype=np.float64), r[b_tr]], axis=1)
    coef_ar = np.linalg.lstsq(Xa, r[b_tr + 1], rcond=None)[0]
    return {"har": coef_har, "ar": coef_ar,
            "mu_ret": float(r[b_tr + 1].mean()), "mu_lrv": float(lv[b_tr + 1].mean())}


def apply_econ(series: W.Series, b: np.ndarray, fit: dict) -> dict:
    r = series.read[:, 0].astype(np.float64)
    lv = np.log(np.maximum(series.read[:, 1].astype(np.float64), 1e-12))
    return {"E_ret": np.stack([np.ones_like(b, dtype=np.float64), r[b]], 1) @ fit["ar"],
            "E_lrv": _har_design(lv, b) @ fit["har"],
            "U_ret": np.full(b.size, fit["mu_ret"]),
            "U_lrv": np.full(b.size, fit["mu_lrv"])}


# ------------------------------------------------------------------ statistics
def nw_se(x: np.ndarray, lag: int = 2) -> float:
    n = x.size
    if n <= lag + 1:
        return float("nan")
    g0 = float((x ** 2).mean())
    s = g0
    for l in range(1, lag + 1):
        gl = float((x[l:] * x[:-l]).mean())
        s += 2.0 * (1.0 - l / (lag + 1.0)) * gl
    return float(np.sqrt(max(s, 1e-300) / n))


def p1(y: np.ndarray, f: np.ndarray, s: np.ndarray, lag: int = 2) -> dict:
    """OLS of the baseline's forecast error on the signal (design §5.1 P1)."""
    m = np.isfinite(y) & np.isfinite(f) & np.isfinite(s)
    if not m.all():
        y, f, s = y[m], f[m], s[m]
    # A sub-sample can be entirely non-finite -- e.g. s_mag is NaN outside the
    # mag_stride grid, so any window narrower than mag_stride * pipeline-chunk
    # events filters down to nothing.  Report NaN rather than dividing by zero:
    # a single degenerate window must not kill a multi-hour gate run at its
    # last step.
    if y.size <= lag + 2:
        return {"beta": float("nan"), "se": float("nan"), "t": float("nan"),
                "rho": float("nan"), "n": int(y.size)}
    e = y - f
    sc = s - s.mean()
    v = float((sc ** 2).mean())
    beta = float((sc * e).mean() / max(v, 1e-300))
    res = e - e.mean() - beta * sc
    se = nw_se(sc * res, lag) / max(v, 1e-300)
    rho = float(np.corrcoef(s, e)[0, 1]) if s.std() > 0 and e.std() > 0 else 0.0
    return {"beta": beta, "se": se, "t": beta / max(se, 1e-300), "rho": rho,
            "n": int(y.size)}


def delta_r2_oos(y, f, s, burn: int = 500) -> float:
    """OOS R^2 gain of f + beta_hat*s over f, with beta estimated recursively on
    strictly prior events only (design §5.1 P2)."""
    m = np.isfinite(y) & np.isfinite(f) & np.isfinite(s)
    if not m.all():
        y, f, s = y[m], f[m], s[m]
    n = y.size
    if n <= burn + 50:
        return float("nan")
    e = y - f
    sc = s - s[:burn].mean()
    num = np.cumsum(sc * e)
    den = np.cumsum(sc * sc)
    pred = np.empty(n)
    pred[:] = np.nan
    for i in range(burn, n):
        b = num[i - 1] / max(den[i - 1], 1e-300)
        pred[i] = b * sc[i]
    m = ~np.isnan(pred)
    sse_d = float((e[m] ** 2).sum())
    sse_s = float(((e[m] - pred[m]) ** 2).sum())
    return 1.0 - sse_s / max(sse_d, 1e-300)


# ------------------------------------------------------------------ the pipeline
def run(series: W.Series, tr: tuple, oos: tuple, *, rung="mid", seed=0, epochs=12,
        stride=15, n_paths=256, ode=8, device="cuda", chunk=64, models=None,
        keep_paths=0, log=None, sigma_smooth=TR.SIGMA_SMOOTH, aw_bins=None,
        train_D=True, mag_stride=1):
    """tr, oos: (lo_block, hi_block) half-open block ranges."""
    t_tr = series.train_t(tr[0], tr[1], stride)
    nval = max(256, t_tr.size // 10)
    t_fit, t_val = t_tr[:-nval], t_tr[-nval:]

    if models is None:
        S = G.GenS(rung)
        hist_s = G.train(S, series, t_fit, epochs=epochs, seed=seed, device=device,
                         val_t=t_val, log=log)
        Dm = None
        hist_d = None
        if train_D:
            Dm = G.GenD(rung)
            hist_d = G.train(Dm, series, t_fit, epochs=epochs, seed=seed,
                             device=device, val_t=t_val, log=log)
    else:
        S, Dm, hist_s, hist_d = models["S"], models.get("D"), None, None
    S.eval()
    if Dm is not None:
        Dm.eval()

    b_oos = series.event_blocks(oos[0], oos[1])
    b_tr = series.event_blocks(tr[0], tr[1])
    econ = apply_econ(series, b_oos, fit_econ(series, b_tr))
    tgt = series.targets(b_oos)

    out = {k: np.empty(b_oos.size) for k in
           ("s_dir", "s_mag", "s_static", "s_minus_ret", "s_minus_lrv",
            "D_ret", "D_lrv", "sig")}
    kept = []
    gen = torch.Generator(device=device).manual_seed(seed + 20261)
    for i in range(0, b_oos.size, chunk):
        j = min(i + chunk, b_oos.size)
        bb = b_oos[i:j]
        batch = series.batch(W.Series.t_of_block(bb), device=device, want_target=False)
        sig = batch["sig"]
        P = S.sample(batch, n_paths, ode, gen, chunk=16)               # (E,n,60), σ̂ units
        Praw = P * sig[:, None, None]
        sim_read = W.readout(Praw)
        real_read = torch.from_numpy(series.nu(bb)).to(device)
        sd, _, _ = TR.s_dir(sim_read, real_read)
        out["s_dir"][i:j] = sd.cpu().numpy()
        out["s_static"][i:j] = TR.s_static(sim_read, real_read).cpu().numpy()
        nsd = real_read[:, :, 0].std(1).clamp_min(1e-12)
        out["s_minus_ret"][i:j] = (sim_read[:, :, 0].mean(1) / nsd).cpu().numpy()
        out["s_minus_lrv"][i:j] = torch.log(
            sim_read[:, :, 1].mean(1).clamp_min(1e-12)).cpu().numpy()
        rp = torch.from_numpy(series.nu_paths(bb)).to(device) / sig[:, None, None]
        if (i // chunk) % mag_stride == 0:
            kw = {} if aw_bins is None else {"bins": aw_bins}
            out["s_mag"][i:j] = TR.aw2_smoothed(P.contiguous(), rp.contiguous(),
                                                sigma=sigma_smooth, seed=seed + i,
                                                **kw).cpu().numpy()
        else:
            out["s_mag"][i:j] = np.nan
        out["sig"][i:j] = sig.cpu().numpy()
        if Dm is not None:
            qr, qv, _, _ = Dm.predict(batch)
            out["D_ret"][i:j] = (qr * sig).cpu().numpy()
            out["D_lrv"][i:j] = (qv + torch.log(sig)).cpu().numpy()
        if len(kept) * chunk < keep_paths:
            kept.append(Praw[:min(8, j - i)].cpu().numpy())
        del P, Praw, sim_read, rp
    if Dm is None:
        out["D_ret"][:] = np.nan
        out["D_lrv"][:] = np.nan
    out.update(econ)
    out["y_ret"] = tgt["ret"]
    out["y_lrv"] = tgt["logrv"]
    out["blocks"] = b_oos
    out["hist_S"] = hist_s
    out["hist_D"] = hist_d
    out["paths"] = np.concatenate(kept) if kept else None
    out["models"] = {"S": S, "D": Dm}
    return out


def summarise(r: dict, burn: int = 500) -> dict:
    """The design's P1/P2/P3/P4 statistics for both target families."""
    o = {}
    fam = {
        "DIR": (r["y_ret"], {"D": r["D_ret"], "E": r["E_ret"], "U": r["U_ret"]},
                {"S": r["s_dir"], "Sminus": r["s_minus_ret"], "Sstatic": r["s_static"]}),
        "MAG": (r["y_lrv"], {"D": r["D_lrv"], "E": r["E_lrv"], "U": r["U_lrv"]},
                {"S": r["s_mag"], "Sminus": r["s_minus_lrv"]}),
    }
    for f, (y, base, sig) in fam.items():
        for bn, bv in base.items():
            if np.all(np.isnan(bv)):
                continue
            for sn, sv in sig.items():
                st = p1(y, bv, sv)
                st["dR2"] = delta_r2_oos(y, bv, sv, burn)
                o[f"{f}:{sn}_vs_{bn}"] = st
        # forecast-quality floors (design §7.3 uses MAG:E vs U)
        for bn, bv in base.items():
            if np.all(np.isnan(bv)):
                continue
            o[f"{f}:R2_{bn}"] = 1.0 - float(((y - bv) ** 2).sum()
                                            / ((y - y.mean()) ** 2).sum())
    return o
