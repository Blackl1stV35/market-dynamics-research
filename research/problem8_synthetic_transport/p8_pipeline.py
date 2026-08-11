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


def _nw_cov(h: np.ndarray, lag: int) -> np.ndarray:
    """Newey-West long-run covariance of the score rows `h` (n, k), /n."""
    n = h.shape[0]
    S = h.T @ h / n
    for l in range(1, lag + 1):
        G = h[l:].T @ h[:-l] / n
        S = S + (1.0 - l / (lag + 1.0)) * (G + G.T)
    return S


def p1(y: np.ndarray, f: np.ndarray, s: np.ndarray, lag: int = 2,
       controls: np.ndarray | None = None) -> dict:
    """OLS of the baseline's forecast error on the signal (design §5.1 P1).

    `controls` (n, q), design amendment A5: additional regressors the *baseline*
    already has, entered alongside the signal so that beta measures the signal's
    content NET of them.  The frozen control set for the DIR family is `z_t`, the
    standardised trailing block return -- a coarse-branch input arm D receives
    byte for byte, and 97 % of raw s_dir at the first dev-scale generator.
    Without it a P1 rejection is not evidence about transport at all: it is
    evidence that arm D under-fits one of its own inputs.

    NOTE (gate_stage_results.md §H.3, design A6): §E.3's claim that this stays at
    ~92 % for a *calibrated* generator is withdrawn -- it held `a_t` constant.
    At a calibrated generator the share is ~24 %, and the residual this LINEAR
    control leaves is ~99.9 % the `a_t * z_t` interaction, which is also
    F_t-measurable and also fed to arm D.  Whether the control set grows to
    `[z_t, a_t, a_t*z_t]` is an open design decision (A6), not a bug here.

    `rho` is the PARTIAL correlation of the signal with the baseline's error
    given the controls (Frisch-Waugh), which is the quantity `rho_floor` and the
    §6.3 power table are statements about once controls are present.
    """
    m = np.isfinite(y) & np.isfinite(f) & np.isfinite(s)
    if controls is not None:
        controls = np.asarray(controls, float)
        if controls.ndim == 1:
            controls = controls[:, None]
        m = m & np.isfinite(controls).all(1)
    # A sub-sample can be entirely non-finite -- e.g. s_mag is NaN outside the
    # mag_stride grid, so any window narrower than mag_stride * pipeline-chunk
    # events filters down to nothing.  Report NaN rather than dividing by zero:
    # a single degenerate window must not kill a multi-hour gate run at its
    # last step.
    if not m.all():
        y, f, s = y[m], f[m], s[m]
        if controls is not None:
            controls = controls[m]
    nq = 0 if controls is None else controls.shape[1]
    if y.size <= lag + 3 + nq:
        return {"beta": float("nan"), "se": float("nan"), "t": float("nan"),
                "rho": float("nan"), "rho_raw": float("nan"), "n": int(y.size),
                "n_controls": nq}
    e = y - f
    cols = [np.ones_like(s)] + ([controls[:, k] for k in range(nq)] if nq else []) + [s]
    X = np.stack(cols, 1)
    b, *_ = np.linalg.lstsq(X, e, rcond=None)
    u = e - X @ b
    G = X.T @ X / X.shape[0]
    try:
        Gi = np.linalg.inv(G)
    except np.linalg.LinAlgError:
        Gi = np.linalg.pinv(G)
    V = Gi @ _nw_cov(X * u[:, None], lag) @ Gi / X.shape[0]
    j = X.shape[1] - 1
    se = float(np.sqrt(max(V[j, j], 1e-300)))
    beta = float(b[j])
    # partial correlation (Frisch-Waugh): residualise both legs on [1, controls]
    Z = X[:, :j]
    sr = s - Z @ np.linalg.lstsq(Z, s, rcond=None)[0]
    er = e - Z @ np.linalg.lstsq(Z, e, rcond=None)[0]
    rho = (float(np.corrcoef(sr, er)[0, 1]) if sr.std() > 0 and er.std() > 0 else 0.0)
    raw = (float(np.corrcoef(s, e)[0, 1]) if s.std() > 0 and e.std() > 0 else 0.0)
    return {"beta": beta, "se": se, "t": beta / max(se, 1e-300), "rho": rho,
            "rho_raw": raw, "n": int(y.size), "n_controls": nq}


def _recursive_pred(e: np.ndarray, X: np.ndarray, burn: int) -> np.ndarray:
    """Prediction of `e` from `X` with coefficients estimated on strictly prior
    events only (expanding window, ridge-stabilised)."""
    n, k = X.shape
    A = np.zeros((k, k))
    c = np.zeros(k)
    pred = np.full(n, np.nan)
    ridge = 1e-8 * np.eye(k)
    for i in range(n):
        if i >= burn:
            try:
                pred[i] = X[i] @ np.linalg.solve(A + ridge, c)
            except np.linalg.LinAlgError:
                pred[i] = 0.0
        A += np.outer(X[i], X[i])
        c += X[i] * e[i]
    return pred


def delta_r2_oos(y, f, s, burn: int = 500, controls: np.ndarray | None = None) -> float:
    """OOS R^2 gain from ADDING the signal, with every coefficient estimated
    recursively on strictly prior events only (design §5.1 P2).

    Amendment A5: when `controls` is given the comparison is
    (f + controls) vs (f + controls + s), so `dR2 > 0` means the signal beats a
    baseline that already exploits the shared input -- design §7.6 clause 3's
    guard is then a guard against the right thing.
    """
    m = np.isfinite(y) & np.isfinite(f) & np.isfinite(s)
    if controls is not None:
        controls = np.asarray(controls, float)
        if controls.ndim == 1:
            controls = controls[:, None]
        m = m & np.isfinite(controls).all(1)
    if not m.all():
        y, f, s = y[m], f[m], s[m]
        if controls is not None:
            controls = controls[m]
    n = y.size
    if n <= burn + 50:
        return float("nan")
    e = y - f
    base = [np.ones(n)] + ([controls[:, k] for k in range(controls.shape[1])]
                           if controls is not None else [])
    Xc = np.stack(base, 1)
    Xf = np.stack(base + [s], 1)
    pc, pf = _recursive_pred(e, Xc, burn), _recursive_pred(e, Xf, burn)
    ok = np.isfinite(pc) & np.isfinite(pf)
    sse_c = float(((e[ok] - pc[ok]) ** 2).sum())
    sse_f = float(((e[ok] - pf[ok]) ** 2).sum())
    return 1.0 - sse_f / max(sse_c, 1e-300)


# ------------------------------------------------------------------ the pipeline
def run(series: W.Series, tr: tuple, oos: tuple, *, rung="mid", seed=0, epochs=12,
        stride=15, n_paths=256, ode=None, device="cuda", chunk=64, models=None,
        keep_paths=0, log=None, sigma_smooth=None, aw_bins=None,
        train_D=True, mag_stride=1):
    """tr, oos: (lo_block, hi_block) half-open block ranges.

    `sigma_smooth` and `aw_bins` are mandatory -- pass p8_gate_run.frozen_cfg()'s
    values.  `ode=None` uses the generator's own frozen step count."""
    if sigma_smooth is None or aw_bins is None:
        raise ValueError("p8_pipeline.run requires an explicit (aw_bins, "
                         "sigma_smooth) from gate V2's selection; see "
                         "p8_gate_run.frozen_cfg()")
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
            "D_ret", "D_lrv", "sig", "z_t", "a_t", "s_shape", "s_loc", "s_disp")}
    kept = []
    gen = torch.Generator(device=device).manual_seed(seed + 20261)
    for i in range(0, b_oos.size, chunk):
        j = min(i + chunk, b_oos.size)
        bb = b_oos[i:j]
        batch = series.batch(W.Series.t_of_block(bb), device=device, want_target=False)
        sig = batch["sig"]
        P = S.sample(batch, n_paths, ode, gen, chunk=16)               # (E,n,60) cum. path, σ̂ units
        Praw = P * sig[:, None, None]
        sim_read = W.readout(Praw)
        real_read = torch.from_numpy(series.nu(bb)).to(device)
        dd = TR.s_dir(sim_read, real_read)
        for k in ("s_dir", "z_t", "a_t", "s_shape", "s_loc", "s_disp"):
            out[k][i:j] = dd[k].cpu().numpy()
        out["s_static"][i:j] = TR.s_static(sim_read, real_read).cpu().numpy()
        nsd = real_read[:, :, 0].std(1).clamp_min(1e-12)
        out["s_minus_ret"][i:j] = (sim_read[:, :, 0].mean(1) / nsd).cpu().numpy()
        out["s_minus_lrv"][i:j] = torch.log(
            sim_read[:, :, 1].mean(1).clamp_min(1e-12)).cpu().numpy()
        rp = torch.from_numpy(series.nu_paths(bb)).to(device) / sig[:, None, None]
        if (i // chunk) % mag_stride == 0:
            out["s_mag"][i:j] = TR.aw2_smoothed(P.contiguous(), rp.contiguous(),
                                                sigma=sigma_smooth, bins=aw_bins,
                                                seed=seed + i).cpu().numpy()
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


def summarise(r: dict, burn: int = 500, controls: bool = True) -> dict:
    """The design's P1/P2/P3/P4 statistics for both target families.

    Amendment A5: the DIR family is tested WITH `z_t` as a control regressor
    (design §5.1), because `z_t` is a coarse-branch input every arm receives and
    is 92-97 % of raw `s_dir`.  `controls=False` reproduces the pre-amendment
    statistic and is reported alongside, never as the verdict."""
    o = {}
    zt = r.get("z_t") if controls else None
    fam = {
        "DIR": (r["y_ret"], {"D": r["D_ret"], "E": r["E_ret"], "U": r["U_ret"]},
                {"S": r["s_dir"], "Sminus": r["s_minus_ret"],
                 "Sstatic": r["s_static"], "Sshape": r.get("s_shape")}, zt),
        "MAG": (r["y_lrv"], {"D": r["D_lrv"], "E": r["E_lrv"], "U": r["U_lrv"]},
                {"S": r["s_mag"], "Sminus": r["s_minus_lrv"]}, None),
    }
    for f, (y, base, sig, ctl) in fam.items():
        for bn, bv in base.items():
            if np.all(np.isnan(bv)):
                continue
            for sn, sv in sig.items():
                if sv is None:
                    continue
                st = p1(y, bv, sv, controls=ctl)
                st["dR2"] = delta_r2_oos(y, bv, sv, burn, controls=ctl)
                if ctl is not None:
                    st["uncontrolled"] = p1(y, bv, sv)
                o[f"{f}:{sn}_vs_{bn}"] = st
        # forecast-quality floors (design §7.3 uses MAG:E vs U)
        for bn, bv in base.items():
            if np.all(np.isnan(bv)):
                continue
            o[f"{f}:R2_{bn}"] = 1.0 - float(((y - bv) ** 2).sum()
                                            / ((y - y.mean()) ** 2).sum())
    return o
