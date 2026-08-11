"""Problem 8 -- the gate-stage driver.

Sub-commands, each writing results/gate_<name>.json so a crash loses at most one
stage (the previous attempt at this work was lost to an uncommitted state):

  ladder   capacity selection on the DEVELOPMENT REGION only (design §3.3/§6.1)
  pc       §7.3 positive control: HAR-RV (arm E) must beat arm U on MAG, on real
           data, before any DIR read-out.  No GPU.
  dev      train the default-rung generator on the development region and run
           everything that needs a real trained generator:
             §7.4 fidelity gate, V2c-real (the decisive half of the stop
             condition), the n_eff / trigger-(iii) measurement, and the serial
             structure V3 needs.
  v0       recovery gate on the planted-effect DGP
  v1       size + sharp control on GARCH(1,1)
  v3       interval coverage, driven by the serial structure measured in `dev`
  v4       surrogate size (N1/N2) + the shared-generator shortcut's inflation

Resource discipline (6-core / 7.3 GB / GTX 1650): one process, no worker pools,
float32, OOS processed in chunks so the (E, N, 60) path tensor is never
materialised for a whole fold.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import sys
import time

import numpy as np
import torch

import p8_data as D
import p8_dgp as DGP
import p8_gen as G
import p8_pipeline as PL
import p8_skill as SK
import p8_transport as TR
import p8_windows as W

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

RHO_FLOOR = 0.025
ALPHA = 0.0125                     # Holm-adjusted level, design §5.1
N_EFF_DESIGN = 23_652              # design §6.3, BTCUSDT pooled
N_POOLED = 39_420
HAIRCUT_DESIGN = 0.6
NEFF_REQ_RHO03 = 12_390            # design §7.6(iii)

# ---- §7.4(b) resolution, FROZEN and decoupled from n_paths (§G.6) -----------
# The first implementation built the simulated ACF from `absim[::97]` and
# bootstrapped the real CI at `n_draw = that count`.  Both are proportional to
# `n_paths`, so raising N -- a signal-quality lever §F.6 item 3 plans to pull --
# would have silently halved the fidelity CI and doubled the strictness of a
# PRE-REGISTERED criterion for a reason that has nothing to do with fidelity.
#
# 4,054 is the count the §7.4(b) pre-registration was reasoned about: the
# fidelity subsample is the first 1,536 evaluation events, at N = 256 paths and
# a ::97 stride over the concatenated (event, path) rows.  It is now a constant:
# BOTH legs -- the simulated point estimate and the bootstrap resample size --
# use it at every N, so the criterion is a function of the generator only.
#
# Two properties worth recording, because they are the reason a *fixed* count is
# also the right count and not merely a reproducible one:
#   * the simulated windows are 256 paths within each of 1,536 events, so the
#     nominal window count over-states the number of independent draws by a
#     large factor.  The N-proportional version was buying spurious precision.
#   * the fixed budget is spent by even spacing over the concatenated rows, which
#     keeps every event represented and drops paths-per-event as N rises -- event
#     diversity, not path count, is what carries information about the law.
ACF_N_WINDOWS = 4_054              # simulated windows entered into the gated mean
ACF_CI_N_DRAW = 4_054              # bootstrap resample size for the real CI


def _now():
    return time.strftime("%H:%M:%S")


# ------------------------------------------------------- frozen configuration
class GateConfigError(RuntimeError):
    """A gate stage was asked to run on a configuration that was never validated.

    This exists because the first dev-scale run silently did exactly that: the
    old `_frozen()` read results/gate_v2.json inside a bare `except Exception:`
    and fell back to `(bins = 8, sigma = 0.25)` -- the pair gate V2 had
    explicitly REJECTED (-40 % relative bias, 10 % resolution 1.99 sd vs 2.68) --
    so every s_mag number in gate_dev.json was computed with a rejected
    estimator and nothing in the output said so.  See gate_stage_results.md
    §D.5 and §E.1.  A gate that can silently run on a rejected configuration is
    not a gate, so the fallback is gone and this is raised instead.
    """


_CFG = None


def frozen_cfg(refresh: bool = False) -> dict:
    """Resolve the V2-frozen transport configuration, or RAISE.

    Checks, in order: the file exists; it parses; it carries the selection keys;
    the selected pair is one V2 actually evaluated in its own sweep; and V2's
    fixed regularisations agree with the ones this code will use.  Any failure
    is a hard stop, never a default."""
    global _CFG
    if _CFG is not None and not refresh:
        return _CFG
    p = OUT / "gate_v2.json"
    if not p.exists():
        raise GateConfigError(
            f"{p} is missing: gate V2 selects (bins, sigma) and MUST be run and "
            f"committed before any stage that computes s_mag.  Run "
            f"`python p8_gate_v2.py` (or sync results/) -- do NOT proceed with a "
            f"default: the (8, 0.25) default is the pair V2 rejected.")
    try:
        j = json.loads(p.read_text())
    except json.JSONDecodeError as ex:
        raise GateConfigError(f"{p} does not parse: {ex}") from ex
    missing = [k for k in ("bins_selected", "sigma_selected", "eps_dir", "eps_nested")
               if k not in j]
    if missing:
        raise GateConfigError(f"{p} is missing required key(s) {missing}; it was "
                              f"probably written by an older or partial V2 run.")
    bins, sigma = int(j["bins_selected"]), float(j["sigma_selected"])
    sweep = j.get("v2b_sweep") or []
    seen = {(int(r["bins"]), float(r["sigma"])) for r in sweep
            if isinstance(r, dict) and "bins" in r and "sigma" in r}
    if seen and (bins, sigma) not in seen:
        raise GateConfigError(
            f"{p} selects (bins={bins}, sigma={sigma}) but its own sweep only "
            f"evaluated {sorted(seen)}.  The selection does not match what was "
            f"validated; refusing to run.")
    for key, val in (("eps_dir", TR.EPS_DIR), ("eps_nested", TR.EPS_NESTED)):
        if abs(float(j[key]) - float(val)) > 1e-12:
            raise GateConfigError(
                f"{p} validated {key}={j[key]} but p8_transport.{key.upper()} is "
                f"{val}.  The code would not run the configuration V2 checked.")
    _CFG = {"bins": bins, "sigma_smooth": sigma,
            "eps_dir": TR.EPS_DIR, "eps_nested": TR.EPS_NESTED,
            "sink_iters": TR.SINK_ITERS,
            "ref_measure": G.REF_MEASURE, "ode_method": G.ODE_METHOD,
            "ode_steps": G.ODE_STEPS,
            "nfe": G.ODE_STEPS * (2 if G.ODE_METHOD == "heun" else 1),
            "rho_floor": RHO_FLOOR, "alpha": ALPHA,
            # §G.6: §7.4(b)'s resolution is frozen here, not inferred from the
            # run's n_paths, and it is stamped into every output so a fidelity
            # verdict can never be compared against one computed at another
            # strictness without the difference being visible.
            "acf_n_windows": ACF_N_WINDOWS, "acf_ci_n_draw": ACF_CI_N_DRAW,
            "gate_v2_verdict": j.get("verdict"),
            "gate_v2_sha256": hashlib.sha256(p.read_bytes()).hexdigest()[:16],
            "device": DEVICE, "git": _git_rev()}
    return _CFG


def frozen_v3() -> dict:
    """The V3-measured interval geometry (design §5.2 N3), or RAISE.

    Same discipline as `frozen_cfg`: gate_v3.json was once produced against a
    *fallback* serial geometry (phi_s = 0.3, inflation 1.3) because cmd_v3 read
    gate_dev.json inside a bare except, and the result was recorded as INVALID
    (gate_stage_results.md §D.6).  Consumers must not be able to pick up a
    default silently."""
    p = OUT / "gate_v3.json"
    if not p.exists():
        raise GateConfigError(f"{p} is missing: gate V3 fixes the batch-means "
                              f"block length design §5.2/N3 requires.")
    j = json.loads(p.read_text())
    if not j.get("pass", False):
        raise GateConfigError(f"{p} records pass={j.get('pass')}: the interval "
                              f"geometry it measured did not clear design §7.2's "
                              f"[0.85, 0.95] coverage band.")
    if j.get("driven_by") != "gate_dev.json":
        raise GateConfigError(f"{p} was not driven by a measured dev geometry "
                              f"(driven_by={j.get('driven_by')!r}); re-run "
                              f"`python p8_gate_run.py v3` after `dev`.")
    return j


def _git_rev() -> str:
    try:
        import subprocess
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              cwd=str(OUT.parents[2]), capture_output=True,
                              text=True, timeout=10).stdout.strip() or "?"
    except Exception:
        return "?"


def save(name, obj):
    """Write a stage result, stamping the resolved configuration into it.

    §D.5's second requirement: "the resolved (bins, sigma, eps, N, seed) must be
    written into every output JSON so a result cannot be separated from its
    configuration".  `_CFG` is only stamped if it has already been resolved, so
    a CPU-only stage that never touches the transport layer (pc, v3) still runs
    without gate_v2.json."""
    obj = dict(obj)
    obj["_config"] = dict(_CFG) if _CFG is not None else {"resolved": False,
                                                          "git": _git_rev()}
    obj["_written"] = time.strftime("%Y-%m-%d %H:%M:%S")
    p = OUT / f"gate_{name}.json"
    p.write_text(json.dumps(obj, indent=2, default=float))
    print(f"[{_now()}] wrote {p}", flush=True)


def power(rho, n_eff, alpha=ALPHA):
    from scipy.stats import norm
    zc = norm.ppf(1 - alpha / 2)
    d = abs(rho) * np.sqrt(n_eff)
    return float(1 - norm.cdf(zc - d) + norm.cdf(-zc - d))


def acf(x, lags=10):
    x = np.asarray(x, float)
    x = x - x.mean()
    v = float((x * x).mean())
    return [float((x[l:] * x[:-l]).mean() / max(v, 1e-300)) for l in range(1, lags + 1)]


def acf_windowed(w, lags=10):
    """Per-window ACF (n_windows, lags), demeaned INSIDE each window.

    This is the estimator `cmd_dev` applies to each 60-step simulated path.  The
    real series MUST be measured the same way or the comparison is meaningless:
    the first dev run compared a per-window demeaned 60-sample ACF against a
    full-series ACF over 1.05 M bars and read the difference as a generator
    defect (gate_stage_results.md §D.2)."""
    w = np.asarray(w, float)
    m = w - w.mean(1, keepdims=True)
    v = np.maximum((m * m).mean(1), 1e-300)
    return np.stack([(m[:, l:] * m[:, :-l]).mean(1) / v for l in range(1, lags + 1)], 1)


def acf_ci(per, n_draw=ACF_CI_N_DRAW, B=400, seed=0, level=0.95):
    """Bootstrap CI of the MEAN windowed ACF, resampling `n_draw` windows per
    replicate.  Design §7.4(b) asks for "the realised bootstrap CI"; sizing the
    resample at the number of windows the *simulated* estimate is built from is
    what makes the interval a statement about the comparison's resolution rather
    than about the 17,519-window archive's precision.

    `n_draw` is FROZEN at `ACF_CI_N_DRAW` rather than read off the run's actual
    simulated window count (§G.6): the latter is proportional to `n_paths`, so a
    change of N would move a pre-registered threshold by 1/sqrt(N) for reasons
    unrelated to fidelity."""
    rng = np.random.default_rng(seed)
    n = per.shape[0]
    boot = np.stack([per[rng.integers(0, n, n_draw)].mean(0) for _ in range(B)])
    q = (1 - level) / 2
    return np.quantile(boot, q, 0), np.quantile(boot, 1 - q, 0)


def fixed_windows(w, n=ACF_N_WINDOWS):
    """Evenly-spaced subsample of `n` rows of `w`, independent of `w`'s length.

    Even spacing over rows ordered (event, path) keeps every event represented at
    any `n_paths`; a head slice or a stride would not."""
    w = np.asarray(w)
    if w.shape[0] <= n:
        return w
    return w[np.linspace(0, w.shape[0] - 1, n).astype(np.int64)]


def neff_from(z, lags=10):
    """Effective sample size of the mean of z (the tested moment s_t * e_t).

    `haircut_capped` is the figure the §7.6(iii) trigger must use.  A Bartlett
    inflation factor below 1 (negative estimated autocorrelation, which at small
    n is mostly estimation noise) makes the raw haircut exceed 1 and would claim
    MORE effective observations than there are observations -- anti-conservative
    for a trigger whose whole job is to catch under-powering.  The raw figures
    are kept for the record; the capped one drives the decision.
    """
    a = acf(z, lags)
    f = 1.0 + 2.0 * sum((1.0 - (l + 1) / (lags + 1)) * a[l] for l in range(lags))
    f = max(f, 1e-3)
    return {"acf": a, "inflation": float(f), "haircut": float(1.0 / f),
            "haircut_capped": float(min(1.0 / f, 1.0)),
            "n": int(len(z)), "n_eff": float(len(z) / f),
            "n_eff_capped": float(len(z) * min(1.0 / f, 1.0))}


# ------------------------------------------------------------------ ladder
def cmd_ladder(epochs=10, seeds=(0, 1), rungs=("small", "mid", "large")):
    bars = D.load_bars()
    s = W.Series(bars, "BTCUSDT")
    t_all = s.train_t(0, D.DEV_BLOCKS, 15)
    nval = t_all.size // 10
    t_fit, t_val = t_all[:-nval], t_all[-nval:]
    res = {"epochs": epochs, "n_fit": int(t_fit.size), "n_val": int(t_val.size),
           "runs": []}
    for rung in rungs:
        for arm in ("S", "D"):
            for sd in (seeds if rung != "large" else seeds[:1]):
                m = G.GenS(rung) if arm == "S" else G.GenD(rung)
                npar = G.n_params(m)
                t0 = time.time()
                h = G.train(m, s, t_fit, epochs=epochs, seed=sd, device=DEVICE,
                            val_t=t_val)
                dt = time.time() - t0
                r = {"rung": rung, "arm": arm, "seed": sd, "params": npar,
                     "params_per_indep_sample": npar / D.DEV_BLOCKS,
                     "sec": dt, "sec_per_epoch": dt / epochs,
                     "val": h[-1]["val"], "train": h[-1]["train"],
                     "val_curve": [x["val"] for x in h]}
                res["runs"].append(r)
                print(f"[{_now()}] ladder {rung:6s} {arm} seed{sd} params={npar:,} "
                      f"val={r['val']:.5f} {dt/60:.1f} min", flush=True)
                del m
                torch.cuda.empty_cache()
                save("ladder", res)
    best = {}
    for arm in ("S", "D"):
        rows = [r for r in res["runs"] if r["arm"] == arm]
        by = {}
        for r in rows:
            by.setdefault(r["rung"], []).append(r["val"])
        best[arm] = {k: float(np.mean(v)) for k, v in by.items()}
        best[arm + "_argmin"] = min(by, key=lambda k: float(np.mean(by[k])))
    res["summary"] = best
    save("ladder", res)
    return res


# ------------------------------------------------------------------ §7.3
def cmd_pc():
    """Positive control: HAR-RV must beat the unconditional floor by a large,
    unambiguous margin on the MAG family.  Development region only."""
    bars = D.load_bars()
    s = W.Series(bars, "BTCUSDT")
    b = s.event_blocks(0, D.DEV_BLOCKS)
    cut = int(b.size * 0.75)
    b_tr, b_te = b[:cut], b[cut:]
    fit = PL.fit_econ(s, b_tr)
    ap = PL.apply_econ(s, b_te, fit)
    y = s.targets(b_te)["logrv"]
    sse_u = float(((y - ap["U_lrv"]) ** 2).sum())
    sse_e = float(((y - ap["E_lrv"]) ** 2).sum())
    r2 = 1 - sse_e / sse_u
    # DIR floor for comparison: AR(1) vs unconditional
    yd = s.targets(b_te)["ret"]
    r2d = 1 - float(((yd - ap["E_ret"]) ** 2).sum()) / float(((yd - ap["U_ret"]) ** 2).sum())
    d = np.array((y - ap["U_lrv"]) ** 2 - (y - ap["E_lrv"]) ** 2)
    t = float(d.mean() / (d.std() / np.sqrt(d.size)))
    res = {"n_train_blocks": int(b_tr.size), "n_test_blocks": int(b_te.size),
           "MAG_R2_HARRV_vs_U": r2, "MAG_dm_t": t,
           "DIR_R2_AR1_vs_U": r2d,
           "har_coef": list(map(float, fit["har"])),
           "pass": bool(r2 > 0.30 and t > 10.0)}
    print(json.dumps(res, indent=2), flush=True)
    save("pc", res)
    return res


# ------------------------------------------------------------------ dev / §7.4
def cmd_dev(epochs=30, rung="mid", seed=0, n_ev=3000, n_paths=256, stride=15,
            out_tag="dev"):
    """Train the default-rung generator on the development region and run the
    gates that require a real trained generator.

    `stride` is the training-anchor stride and is FROZEN at 15 (design §6.1) for
    any reported run; it is exposed only so a smoke test can walk the identical
    code path at a fraction of the cost.

    Only the development region is loaded.  Holding all 3.46 M bars alongside a
    CUDA context is what got the first attempt OS-killed on this 7.9 GB machine
    (see gate_stage_results.md §7)."""
    import gc
    cfg = frozen_cfg()
    BINS, SIGMA = cfg["bins"], cfg["sigma_smooth"]
    bars = D.load_bars(hi=D.DEV_BLOCKS * D.H)
    s = W.Series(bars, "BTCUSDT")
    del bars
    gc.collect()
    ev_all = s.event_blocks(0, D.DEV_BLOCKS)
    cut = ev_all.size - n_ev                      # last n_ev dev blocks = held out
    tr_hi = int(ev_all[cut])
    t_fit = s.train_t(0, tr_hi, stride)
    nval = t_fit.size // 10
    t_fit, t_val = t_fit[:-nval], t_fit[-nval:]
    S = G.GenS(rung)
    Dm = G.GenD(rung)
    t0 = time.time()
    hs = G.train(S, s, t_fit, epochs=epochs, seed=seed, device=DEVICE, val_t=t_val)
    ts = time.time() - t0
    t0 = time.time()
    hd = G.train(Dm, s, t_fit, epochs=epochs, seed=seed, device=DEVICE, val_t=t_val)
    td = time.time() - t0
    print(f"[{_now()}] dev train S {ts/60:.1f} min, D {td/60:.1f} min", flush=True)
    S.eval(); Dm.eval()

    b_te = ev_all[cut:]
    res = {"rung": rung, "epochs": epochs, "stride": stride,
           "n_paths": n_paths, "n_train_anchors": int(t_fit.size),
           "sec_train_S": ts, "sec_train_D": td, "n_eval_events": int(b_te.size),
           "params_S": G.n_params(S), "params_D": G.n_params(Dm),
           "val_S": hs[-1]["val"], "val_D": hd[-1]["val"],
           "generator": S.config()}

    # ---- §7.4(d4) marginal-shape reference (design amendment A7) -------------
    # `W` is the pooled standardised next-block outcome `Y_{b+1} / (sigma_hat_b
    # * sqrt(60))` over the TRAINING region only -- everything the generator was
    # handed for free, and nothing else.  Estimating it there rather than on the
    # scored events keeps it out-of-sample in the same sense the weights are, and
    # every atom is realised strictly before the first event it scores.
    b_tr = ev_all[:cut]
    w_tr = (s.read[b_tr + 1, 0].astype(np.float64)
            / (s.sig[W.Series.t_of_block(b_tr)] * math.sqrt(D.H)))
    shape_ref = SK.ShapeCRPS(w_tr)

    # ---- signals, twice, with independent sampling seeds (V2c-real) ----
    sig = {k: np.empty(b_te.size) for k in
           ("s_dir_a", "s_dir_b", "s_mag_a", "s_mag_b", "s_static", "s_minus",
            "D_ret", "D_lrv", "sigma", "z_t", "a_t", "s_loc", "s_disp",
            "s_shape_a", "s_shape_b", "pit", "cov50", "cov90",
            # §7.4(d4): per-event CRPS of the generator and of every reference
            "crps_model", "crps_model_plugin", "crps_ref_gauss", "crps_ref_nu",
            "crps_ref_shape", "crps_ref_shape_loc", "crps_ref_shape_locscale",
            # "_unstd" is the PRE-FIX (§M.2/§O) R5 call, kept for audit -- see the
            # ShapeCRPS.atom_sd comment in p8_skill.py.  "crps_ref_shape_locscale"
            # itself is now the CORRECTED (atom_sd-standardised) R5.
            "crps_ref_shape_locscale_unstd",
            "mu_mean", "mu_sd")}
    ker_sim, ker_real = [], []
    acf_sim, nn_sim, nn_hold = [], [], []
    ode_lo, ode_hi = [], []          # §7.4(d3) discretisation check
    acf_ode_lo, acf_ode_hi = [], []  # §J.3.4 item 1, on the same CRN paths
    g_ode = torch.Generator(device=DEVICE).manual_seed(7000)
    train_paths = torch.from_numpy(s.paths[ev_all[:cut][-4000:]]).to(DEVICE)
    train_paths = train_paths / train_paths.std(dim=1, keepdim=True).clamp_min(1e-12)
    ga = torch.Generator(device=DEVICE).manual_seed(1000)
    gb = torch.Generator(device=DEVICE).manual_seed(2000)
    t0 = time.time()
    CH = 64
    for i in range(0, b_te.size, CH):
        j = min(i + CH, b_te.size)
        bb = b_te[i:j]
        batch = s.batch(W.Series.t_of_block(bb), device=DEVICE, want_target=False)
        sg = batch["sig"]
        real_read = torch.from_numpy(s.nu(bb)).to(DEVICE)
        rp = torch.from_numpy(s.nu_paths(bb)).to(DEVICE) / sg[:, None, None]
        for tag, gg in (("a", ga), ("b", gb)):
            P = S.sample(batch, n_paths, None, gg, chunk=16)
            Praw = P * sg[:, None, None]
            sr = W.readout(Praw)
            dd_ = TR.s_dir(sr, real_read)
            sig[f"s_dir_{tag}"][i:j] = dd_["s_dir"].cpu().numpy()
            sig[f"s_shape_{tag}"][i:j] = dd_["s_shape"].cpu().numpy()
            sig[f"s_mag_{tag}"][i:j] = TR.aw2_smoothed(
                P.contiguous(), rp.contiguous(), sigma=SIGMA,
                bins=BINS, seed=1234 + i).cpu().numpy()
            if tag == "a":
                for k in ("z_t", "a_t", "s_loc", "s_disp"):
                    sig[k][i:j] = dd_[k].cpu().numpy()
                sig["s_static"][i:j] = TR.s_static(sr, real_read).cpu().numpy()
                nsd = real_read[:, :, 0].std(1).clamp_min(1e-12)
                sig["s_minus"][i:j] = (sr[:, :, 0].mean(1) / nsd).cpu().numpy()
                # ---- §7.4(d) calibration: PIT and central-interval coverage ----
                yr = torch.from_numpy(
                    s.read[bb + 1, 0].astype(np.float64)).to(DEVICE).double()
                simret = sr[:, :, 0].double()
                sig["pit"][i:j] = ((simret <= yr[:, None]).double().mean(1)
                                   .cpu().numpy())
                for lv, key in ((0.50, "cov50"), (0.90, "cov90")):
                    q = torch.quantile(
                        simret,
                        torch.tensor([0.5 - lv / 2, 0.5 + lv / 2],
                                     device=DEVICE, dtype=torch.float64), dim=1)
                    sig[key][i:j] = ((yr >= q[0]) & (yr <= q[1])).double().cpu().numpy()
                # ---- §7.4(d4) CRPS SKILL (design amendment A7) ----
                # Per-event CRPS of mu_hat_t and of the conditionally
                # uninformative references, all in raw return units.  No extra
                # sampling: `simret` is the draw the rest of (d) already uses.
                mu_np = simret.cpu().numpy()                    # (E, N)
                y_np = yr.cpu().numpy()
                bs_np = (sg.double() * math.sqrt(D.H)).cpu().numpy()
                nu_np = real_read[:, :, 0].double().cpu().numpy()   # (E, K)
                m_hat = mu_np.mean(1)
                s_hat = np.maximum(mu_np.std(1), 1e-30)
                sig["crps_model"][i:j] = SK.crps_ensemble(mu_np, y_np, fair=True)
                sig["crps_model_plugin"][i:j] = SK.crps_ensemble(mu_np, y_np,
                                                                 fair=False)
                sig["crps_ref_gauss"][i:j] = SK.crps_gaussian(y_np, 0.0, bs_np)
                sig["crps_ref_nu"][i:j] = SK.crps_ensemble(nu_np, y_np, fair=False)
                sig["crps_ref_shape"][i:j] = shape_ref.crps(y_np, 0.0, bs_np)
                sig["crps_ref_shape_loc"][i:j] = shape_ref.crps(y_np, m_hat, bs_np)
                # R5 = m_hat + s_hat * W is supposed to have sd EXACTLY s_hat, but
                # W's atoms are not standardised (shape_ref.atom_sd ~ 1.19 on real
                # BTCUSDT), so the naive call's effective width is
                # atom_sd * s_hat -- a real, ~19% systematic inflation identified
                # in gate_stage_results.md §M.2.  Dividing by atom_sd is the fix
                # (see p8_skill.ShapeCRPS.atom_sd); "_unstd" keeps the PRE-FIX
                # number for audit so the correction's effect size is always
                # re-derivable rather than silently overwritten.
                sig["crps_ref_shape_locscale_unstd"][i:j] = shape_ref.crps(
                    y_np, m_hat, s_hat)
                sig["crps_ref_shape_locscale"][i:j] = shape_ref.crps(
                    y_np, m_hat, s_hat / shape_ref.atom_sd)
                sig["mu_mean"][i:j] = m_hat
                sig["mu_sd"][i:j] = s_hat
                if i < 64 * 24:                      # fidelity subsample
                    ker_sim.append(sr[:, :, 0].cpu().numpy())
                    st = torch.diff(P, dim=2, prepend=torch.zeros_like(P[:, :, :1]))
                    st = st.reshape(-1, D.H)
                    a = np.abs(st.cpu().numpy())
                    acf_sim.append(a)
                    pn = P / P.std(dim=2, keepdim=True).clamp_min(1e-12)
                    fl = pn.reshape(-1, D.H)[::7]
                    dd = torch.cdist(fl, train_paths).min(1).values
                    nn_sim.append(dd.cpu().numpy())
                    hp = rp / rp.std(dim=2, keepdim=True).clamp_min(1e-12)
                    dh = torch.cdist(hp.reshape(-1, D.H)[::5], train_paths).min(1).values
                    nn_hold.append(dh.cpu().numpy())
                if i < 64 * 4:      # §7.4(d3): dispersion vs ODE step count
                    # COMMON RANDOM NUMBERS (gate_stage_results.md §G.7 item 5,
                    # §J.2.2).  The two legs used to be drawn from INDEPENDENT
                    # base noise -- the 1x leg reused the main `ga` draw and the
                    # 4x leg re-seeded a fresh generator at 1000 in every chunk
                    # -- so the measured drift carried a sampling term that has
                    # nothing to do with the step count.  That is why a +4.10 %
                    # reading could not be reconciled with §F.2's -3.3 %
                    # Heun-8-vs-Heun-32 measurement, and why §J.2.2 had to leave
                    # the sign unresolved.  Both legs now integrate the SAME base
                    # draw, so the comparison is paired per event and the only
                    # thing that varies is `steps`.  Cost: one extra 1x sample on
                    # 4 chunks, i.e. ~0.1 % of the run's sampling.
                    nsd0 = real_read[:, :, 0].std(1).clamp_min(1e-12)
                    zbase = torch.randn(j - i, n_paths, D.H, device=DEVICE,
                                        generator=g_ode)
                    P1c = S.sample(batch, n_paths, None, None, chunk=16, base=zbase)
                    P4c = S.sample(batch, n_paths, S.ode_steps * 4, None,
                                   chunk=16, base=zbase)
                    sr1 = W.readout(P1c * sg[:, None, None])
                    sr4 = W.readout(P4c * sg[:, None, None])
                    ode_lo.append((sr1[:, :, 0].std(1) / nsd0).cpu().numpy())
                    ode_hi.append((sr4[:, :, 0].std(1) / nsd0).cpu().numpy())
                    # §J.3.4 item 1, and it is free: the |per-minute increment|
                    # ACF on the SAME paths at both step counts.  REPORTED, never
                    # a criterion.  It is the cheap discriminator between "the
                    # §7.4(b) amplitude deficit is discretisation truncating fine
                    # structure" (the signature that identified the dispersion
                    # bug) and "it is structural to marginal-velocity flow
                    # matching" -- the fork §I.3 identified and sent 12 GPU-hours
                    # of capacity ladder at.
                    for P_, acc in ((P1c, acf_ode_lo), (P4c, acf_ode_hi)):
                        st_ = torch.diff(P_, dim=2,
                                         prepend=torch.zeros_like(P_[:, :, :1]))
                        acc.append(np.abs(st_.reshape(-1, D.H).cpu().numpy()))
                    del P1c, P4c, sr1, sr4, zbase
        qr, qv, _, _ = Dm.predict(batch)
        sig["D_ret"][i:j] = (qr * sg).cpu().numpy()
        sig["D_lrv"][i:j] = (qv + torch.log(sg)).cpu().numpy()
        sig["sigma"][i:j] = sg.cpu().numpy()
        del P, Praw, sr, rp
    res["sec_signals"] = time.time() - t0
    print(f"[{_now()}] dev signals {(res['sec_signals'])/60:.1f} min", flush=True)

    # ---- V2c-real: attenuation at the design's operating point ----
    # nu_t is DATA (design §4: the empirical law of the K=128 realised blocks),
    # so the only Monte-Carlo error is the N-sampling of mu_hat_t.  Two
    # independent path draws against the same F_t isolate it exactly.
    nu = s.nu(b_te)
    xz = ((nu[:, -1, 0] - nu[:, :, 0].mean(1))
          / np.maximum(nu[:, :, 0].std(1), 1e-12)).astype(np.float64)
    for nm in ("s_dir", "s_mag", "s_shape"):
        a, b_ = sig[f"{nm}_a"], sig[f"{nm}_b"]
        d = a - b_
        sn = float(d.std() / np.sqrt(2.0))
        st = float(np.sqrt(max(0.5 * (a.var() + b_.var()) - sn ** 2, 0.0)))
        lam = st / np.sqrt(st ** 2 + sn ** 2) if st > 0 else 0.0
        # split the signal into the part a trailing-state regressor already
        # carries (x_t's z-score, which arm D also sees) and the rest
        c = 0.5 * (a + b_)
        X = np.stack([np.ones_like(xz), xz], 1)
        rs = c - X @ np.linalg.lstsq(X, c, rcond=None)[0]
        so = float(np.sqrt(max(rs.var() - 0.5 * sn ** 2, 0.0)))
        lo = so / np.sqrt(so ** 2 + sn ** 2) if so > 0 else 0.0
        # AMENDMENT A5: the BINDING criterion is the orthogonalised one.  Gating
        # on the raw lambda measures the resolution of a statistic that was 97 %
        # a raw input arm D already has at the first dev-scale generator; the
        # quantity the study must be able to resolve is the transport-specific
        # component (gate_stage_results.md §D.1, §E.3).  `pass_raw` is retained
        # for continuity with the first run.
        #
        # WARNING (§H.3.3, design A6): once `a_t` varies -- which the Brownian
        # reference measure forces -- ~99.9 % of what survives this LINEAR
        # orthogonalisation is the `a_t * z_t` interaction, itself F_t-measurable
        # and fed to arm D.  A `pass` here therefore certifies RESOLUTION, not
        # transport content, and must not be reported as clearing §7.6(i) on its
        # own until A6's control-set decision has been taken.
        res[f"v2c_real_{nm}"] = {
            "sd_total": float(0.5 * (a.std() + b_.std())),
            "sigma_noise_MC": sn, "sigma_signal": st, "lambda_att": float(lam),
            "rho_floor_attenuated": float(RHO_FLOOR * lam),
            "pass_raw": bool(RHO_FLOOR * lam >= 0.0217),
            "corr_two_draws": float(np.corrcoef(a, b_)[0, 1]),
            "corr_with_x_t_zscore": float(np.corrcoef(c, xz)[0, 1]),
            "r2_on_x_t_zscore": float(np.corrcoef(c, xz)[0, 1] ** 2),
            "sigma_signal_orthogonal_to_x_t": so,
            "lambda_att_orthogonal": float(lo),
            "rho_floor_attenuated_orthogonal": float(RHO_FLOOR * lo),
            "pass": bool(RHO_FLOOR * lo >= 0.0217),
            "N_for_lambda_0868": (int(np.ceil(n_paths * (sn / (so / 1.74803)) ** 2))
                                  if so > 0 else None)}

    # ---- §7.4 fidelity ----
    simret = np.concatenate(ker_sim).reshape(-1)
    realret = s.read[b_te, 0].astype(np.float64)
    realret = realret / realret.std()
    sk = simret / simret.std()

    def kurt(x):
        return float(((x - x.mean()) ** 4).mean() / ((x - x.mean()) ** 2).mean() ** 2)

    ku_s, ku_r = kurt(sk), kurt(realret)
    rng = np.random.default_rng(5)
    boot = [kurt(realret[rng.integers(0, realret.size, realret.size)]) for _ in range(200)]
    absim = np.concatenate(acf_sim)
    # §G.6: the gated simulated estimate is built from a FIXED number of windows
    # (`ACF_N_WINDOWS`), evenly spaced over the concatenated (event, path) rows,
    # so neither leg of §7.4(b) moves when `n_paths` moves.  The all-windows mean
    # is reported alongside; it is more precise and it is NOT what `pass_acf`
    # reads, exactly so that precision cannot drift with an unrelated lever.
    sim_windows = fixed_windows(absim, ACF_N_WINDOWS)
    acf_s = acf_windowed(sim_windows, 10).mean(0)
    acf_s_all = acf_windowed(absim[::97], 10).mean(0) if absim.shape[0] > 97 else acf_s
    # ---- §7.4(b), ACTUALLY IMPLEMENTED (gate_stage_results.md §D.2 / §E.2) ----
    # The real |per-minute return| ACF measured with the SAME within-block,
    # per-window-demeaned estimator, over the same dev-region blocks the events
    # are drawn from, with a bootstrap CI at the frozen §7.4(b) resolution.
    #
    # THIRD §7.4(b) item, found while making the §G.6 edit and fixed in the same
    # place because the criterion is outcome-determining: the real windows were
    # `abs(diff(logc)).reshape(nblk, 60)`, whose row k is the minute returns at
    # bar indices [60k, 60k+59].  `p8_data.block_paths` defines block k from the
    # last close BEFORE it, so the block's own 60 increments are [60k-1, 60k+58]
    # -- the real leg was shifted one minute against the block grid the simulated
    # leg lives on.  Both legs now use the identical construction: the per-minute
    # increments of the block path, `diff(path, prepend=0)`, which is literally
    # the same expression `acf_sim` applies to `P`.
    lrm = np.abs(np.diff(s.logc))                        # full-series diagnostic only
    real_win = np.abs(np.diff(s.paths.astype(np.float64), axis=1,
                              prepend=np.zeros((s.paths.shape[0], 1))))
    nblk = real_win.shape[0]
    per_real = acf_windowed(real_win, 10)
    acf_r_win = per_real.mean(0)
    lo_ci, hi_ci = acf_ci(per_real, n_draw=ACF_CI_N_DRAW, B=400, seed=11)
    inside = (acf_s >= lo_ci) & (acf_s <= hi_ci)
    # §G.6 second item: the BINDING leg is the full dev region (what design
    # §7.4(b) says and what §F.3 pre-registered).  The eval-window-only leg --
    # the ~1,536 target blocks the simulated events actually correspond to --
    # is computed and reported as a like-for-like robustness check.  It is NOT
    # promoted to binding after the fact.  PRE-REGISTERED RULE: if the two legs
    # disagree on `pass_acf`, the difference is about non-stationarity between
    # the 24-month archive and the 4-month evaluation tail rather than about
    # generator fidelity, and §7.4(b) is declared INCONCLUSIVE (§7.6(iv) fires)
    # rather than adjudicated in either direction.
    ev_fid = b_te[:min(b_te.size, 64 * 24)] + 1          # simulated target blocks
    ev_rows = ev_fid[(ev_fid >= 0) & (ev_fid < nblk)]
    per_eval = per_real[ev_rows]
    acf_r_eval = per_eval.mean(0)
    lo_ev, hi_ev = acf_ci(per_eval, n_draw=ACF_CI_N_DRAW, B=400, seed=11)
    inside_ev = (acf_s >= lo_ev) & (acf_s <= hi_ev)
    rngf = np.random.default_rng(0)
    acf_floor = acf_windowed(np.abs(rngf.standard_normal((20000, D.H))), 10).mean(0)
    nn_s = np.concatenate(nn_sim); nn_h = np.concatenate(nn_hold)
    res["fidelity"] = {
        "kurt_sim": ku_s, "kurt_real": ku_r, "kurt_ratio": ku_s / ku_r,
        "kurt_real_boot_ci": [float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))],
        "acf_absret_sim": list(map(float, acf_s)),
        "acf_absret_sim_all_windows": list(map(float, acf_s_all)),
        "acf_absret_real_windowed": list(map(float, acf_r_win)),
        "acf_absret_real_eval_window": list(map(float, acf_r_eval)),
        "acf_absret_real_fullseries": acf(lrm, 10),
        "acf_iid_floor_windowed": list(map(float, acf_floor)),
        "acf_ci_lo": list(map(float, lo_ci)), "acf_ci_hi": list(map(float, hi_ci)),
        "acf_ci_lo_eval_window": list(map(float, lo_ev)),
        "acf_ci_hi_eval_window": list(map(float, hi_ev)),
        "acf_ci_n_draw": int(ACF_CI_N_DRAW),
        "acf_n_windows_sim": int(sim_windows.shape[0]),
        "acf_n_windows_sim_available": int(absim.shape[0]),
        "acf_n_events_sim": int(absim.shape[0] // max(n_paths, 1)),
        "acf_n_windows_real": int(per_real.shape[0]),
        "acf_n_windows_real_eval": int(per_eval.shape[0]),
        "acf_lags_inside_ci": int(inside.sum()),
        "acf_inside_ci": list(map(bool, inside)),
        "acf_lags_inside_ci_eval_window": int(inside_ev.sum()),
        "acf_inside_ci_eval_window": list(map(bool, inside_ev)),
        "pass_acf_eval_window": bool(inside_ev.all()),
        "acf_legs_agree": bool(inside.all() == inside_ev.all()),
        "nn_sim_to_train_median": float(np.median(nn_s)),
        "nn_holdout_to_train_median": float(np.median(nn_h)),
        "nn_ratio": float(np.median(nn_s) / max(np.median(nn_h), 1e-12)),
        "pass_kurt": bool(0.5 <= ku_s / ku_r <= 2.0),
        "pass_acf": bool(inside.all()),
        "pass_memorisation": bool(np.median(nn_s) >= 0.85 * np.median(nn_h)),
    }
    res["fidelity"]["pass"] = bool(res["fidelity"]["pass_kurt"]
                                   and res["fidelity"]["pass_acf"]
                                   and res["fidelity"]["pass_memorisation"])
    # §J.3.4 item 1 -- REPORTED, NOT A CRITERION.  The §7.4(d3) legs are drawn
    # with common random numbers, so these two ACFs differ ONLY by the ODE step
    # count: a rise from 1x to 4x says the §7.4(b) amplitude deficit is
    # discretisation truncating fine structure (raise the step count); flat says
    # the explanation is structural and the capacity ladder is the next spend.
    if acf_ode_lo and acf_ode_hi:
        a1_, a4_ = np.concatenate(acf_ode_lo), np.concatenate(acf_ode_hi)
        nw_ = int(min(ACF_N_WINDOWS, a1_.shape[0], a4_.shape[0]))
        acf1_ = acf_windowed(fixed_windows(a1_, nw_), 10).mean(0)
        acf4_ = acf_windowed(fixed_windows(a4_, nw_), 10).mean(0)
        res["fidelity"]["acf_ode_paired"] = {
            "note": "REPORTED, not a criterion (gate_stage_results.md §J.3.4)",
            "steps_1x": int(S.ode_steps), "steps_4x": int(S.ode_steps * 4),
            "n_windows": nw_, "n_events": int(a1_.shape[0] // max(n_paths, 1)),
            "acf_absret_sim_1x": list(map(float, acf1_)),
            "acf_absret_sim_4x": list(map(float, acf4_)),
            "excess_ratio_4x_over_1x": [
                float((b - f) / (a - f)) if abs(a - f) > 1e-12 else None
                for a, b, f in zip(acf1_, acf4_, acf_floor)]}

    # ---- §7.4(d) CALIBRATION / DISPERSION (new; design amendment A4) ----
    # The three original §7.4 criteria are all scale-invariant (kurtosis on
    # simret/sd, ACF normalised by its own variance, NN distances on paths
    # divided by their own sd), so a generator whose conditional law is 3.9x too
    # narrow passes all of them -- which is exactly what happened
    # (gate_stage_results.md §E.3).  These criteria are not scale-invariant.
    pit, a_t = sig["pit"], sig["a_t"]
    ynext = s.read[b_te + 1, 0].astype(np.float64)
    z_next = (ynext - nu[:, :, 0].mean(1)) / np.maximum(nu[:, :, 0].std(1), 1e-12)
    a_gen = float(np.sqrt((a_t ** 2).mean()))
    a_real = float(z_next.std())
    a_real_rv = float(np.median(s.read[b_te, 1].astype(np.float64)
                                / np.maximum(nu[:, :, 0].std(1), 1e-12)))
    hist, _ = np.histogram(np.clip(pit, 0.0, 1.0), bins=10, range=(0.0, 1.0))
    chi2 = float(((hist - pit.size / 10.0) ** 2 / (pit.size / 10.0)).sum())
    ol, oh = np.concatenate(ode_lo), np.concatenate(ode_hi)
    # the headline statistic is unchanged (aggregate dispersion at 4x over 1x, so
    # it stays comparable with §I/§J's arithmetic); what changed is its noise.
    ode_drift = float(oh.mean() / max(ol.mean(), 1e-12) - 1.0)
    # With CRN the legs are paired per event, so the per-event ratio is a
    # meaningful quantity and its bootstrap CI is the honest resolution of
    # §7.4(d3) -- previously unavailable, because the pairing did not exist.
    ode_ratio = oh / np.maximum(ol, 1e-12)
    _rb = np.random.default_rng(4242)
    _bs = np.array([float(ode_ratio[_rb.integers(0, ode_ratio.size,
                                                 ode_ratio.size)].mean()) - 1.0
                    for _ in range(2000)])
    cov50, cov90 = float(sig["cov50"].mean()), float(sig["cov90"].mean())

    # ---- §7.4(d4) CRPS SKILL (design amendment A7) --------------------------
    # The ONLY criterion in §7.4 that scores mu_hat_t's CONDITIONAL law against
    # the information the generator is handed for free.  Everything else in the
    # suite -- including the calibration block immediately above -- is passed by
    # a zero-velocity generator (§G.3, §H.3, §J.2.1).  Full rationale, reference
    # family and pre-registered pass rule: p8_skill.py.
    res["skill_d4"] = SK.d4_report(
        {SK.MODEL: sig["crps_model"], SK.MODEL_PLUGIN: sig["crps_model_plugin"],
         SK.REF_GAUSS: sig["crps_ref_gauss"], SK.REF_NU: sig["crps_ref_nu"],
         SK.REF_SHAPE: sig["crps_ref_shape"],
         SK.REF_SHAPE_LOC: sig["crps_ref_shape_loc"],
         SK.REF_SHAPE_LOCSCALE: sig["crps_ref_shape_locscale"]},
        extra={"shape_reference": {
            "source": "pooled standardised next-block outcome, TRAINING region",
            "n_atoms": int(w_tr.size),
            "train_blocks": [int(b_tr[0]), int(b_tr[-1])],
            "eval_blocks": [int(b_te[0]), int(b_te[-1])],
            "atom_sd": float(w_tr.std()), "atom_mean": float(w_tr.mean()),
            "atom_kurtosis": float(((w_tr - w_tr.mean()) ** 4).mean()
                                   / max(w_tr.var() ** 2, 1e-300))},
            "generator_law": {"mu_mean_sd": float(sig["mu_mean"].std()),
                              "mu_sd_mean": float(sig["mu_sd"].mean()),
                              "mu_sd_sd": float(sig["mu_sd"].std())},
            # §M.2/§O: the R5 fix, made auditable rather than a silent overwrite.
            # "ratio" should equal atom_sd (up to the affine y-loc term, which is
            # why this is reported as a mean over events, not asserted exactly --
            # the exact identity only holds at y == loc; see
            # p8_skill._t_shape_locscale_standardised for the exact-case unit test).
            "r5_correction": {
                "note": "crps_ref_shape_locscale is now atom_sd-standardised "
                        "(FIXED); crps_ref_shape_locscale_unstd is the PRE-FIX "
                        "call, kept for audit.",
                "atom_sd": float(w_tr.std()),
                "crps_mean_unstd": float(sig["crps_ref_shape_locscale_unstd"].mean()),
                "crps_mean_fixed": float(sig["crps_ref_shape_locscale"].mean())}})

    res["calibration"] = {
        "cov50": cov50, "cov90": cov90,
        "pit_mean": float(pit.mean()), "pit_sd": float(pit.std()),
        "pit_hist10": list(map(int, hist)), "pit_chi2_10bin": chi2,
        "dispersion_a_gen_rms": a_gen,
        "dispersion_a_real_sd_of_standardised_outcome": a_real,
        "dispersion_a_real_median_rv_ratio": a_real_rv,
        "dispersion_ratio": float(a_gen / max(a_real, 1e-12)),
        "dispersion_ratio_vs_rv_benchmark": float(a_gen / max(a_real_rv, 1e-12)),
        "ode_steps": int(S.ode_steps), "ode_method": S.ode_method,
        "ode_dispersion_at_1x": float(ol.mean()),
        "ode_dispersion_at_4x": float(oh.mean()),
        "ode_relative_drift": ode_drift,
        "ode_common_random_numbers": True,
        "ode_n_events": int(ol.size),
        "ode_drift_paired_mean": float(ode_ratio.mean() - 1.0),
        "ode_drift_paired_sd": float(ode_ratio.std()),
        "ode_drift_paired_ci": [float(np.quantile(_bs, 0.025)),
                                float(np.quantile(_bs, 0.975))],
        "pass_coverage": bool(abs(cov50 - 0.50) <= 0.05 and abs(cov90 - 0.90) <= 0.05),
        "pass_dispersion": bool(0.75 <= a_gen / max(a_real, 1e-12) <= 1.33),
        "pass_ode": bool(abs(ode_drift) <= 0.05),
        # §7.4(d4) lives in criterion (d) and therefore gates with it (A7);
        # the detail is in res["skill_d4"].
        "pass_skill_d4": bool(res["skill_d4"]["pass"]),
    }
    res["calibration"]["pass"] = bool(res["calibration"]["pass_coverage"]
                                      and res["calibration"]["pass_dispersion"]
                                      and res["calibration"]["pass_ode"]
                                      and res["calibration"]["pass_skill_d4"])

    # ---- n_eff / trigger (iii) ----
    y = s.targets(b_te)
    e_dir = y["ret"] - sig["D_ret"]
    e_mag = y["logrv"] - sig["D_lrv"]
    # AMENDMENT A5: the DIR haircut is measured on the moment P1 actually tests,
    # i.e. the one built from the x_t-orthogonalised signal (§D.3's third caveat).
    Xz = np.stack([np.ones_like(sig["z_t"]), sig["z_t"]], 1)
    s_perp = sig["s_dir_a"] - Xz @ np.linalg.lstsq(Xz, sig["s_dir_a"], rcond=None)[0]
    res["neff"] = {
        "DIR": neff_from((s_perp - s_perp.mean()) * e_dir),
        "DIR_raw_signal": neff_from((sig["s_dir_a"] - sig["s_dir_a"].mean()) * e_dir),
        "MAG": neff_from((sig["s_mag_a"] - sig["s_mag_a"].mean()) * e_mag),
        "acf_s_dir": acf(sig["s_dir_a"], 10),
        "acf_s_dir_perp": acf(s_perp, 10),
        "acf_s_mag": acf(sig["s_mag_a"], 10),
        "acf_e_dir": acf(e_dir, 10),
        "acf_e_mag": acf(e_mag, 10),
        "design_haircut": HAIRCUT_DESIGN,
    }
    for f in ("DIR", "DIR_raw_signal", "MAG"):
        h = res["neff"][f]["haircut_capped"]
        res["neff"][f]["n_eff_pooled_implied"] = float(N_POOLED * h)
        res["neff"][f]["pass"] = bool(N_POOLED * h >= NEFF_REQ_RHO03)

    # dev-region signal statistics, for V3 and for the record
    res["dev_signal_stats"] = {
        k: {"mean": float(sig[k].mean()), "sd": float(sig[k].std())}
        for k in ("s_dir_a", "s_mag_a", "s_static", "s_minus", "s_shape_a",
                  "s_loc", "s_disp", "z_t", "a_t")}
    # AMENDMENT A5: P1 controls for z_t (the shared trailing-state input).  The
    # uncontrolled statistic is reported alongside, never as the read-out.
    res["dev_p1_diagnostic"] = {
        "DIR:S_vs_D": PL.p1(y["ret"], sig["D_ret"], sig["s_dir_a"],
                            controls=sig["z_t"]),
        "DIR:Sshape_vs_D": PL.p1(y["ret"], sig["D_ret"], sig["s_shape_a"],
                                 controls=sig["z_t"]),
        "DIR:Sminus_vs_D": PL.p1(y["ret"], sig["D_ret"], sig["s_minus"],
                                 controls=sig["z_t"]),
        "MAG:S_vs_D": PL.p1(y["logrv"], sig["D_lrv"], sig["s_mag_a"]),
        "UNCONTROLLED_DIR:S_vs_D": PL.p1(y["ret"], sig["D_ret"], sig["s_dir_a"]),
        "CONTROL_ONLY_DIR:z_t_vs_D": PL.p1(y["ret"], sig["D_ret"], sig["z_t"]),
    }
    res["pass"] = bool(res["fidelity"]["pass"] and res["calibration"]["pass"]
                       and res["v2c_real_s_dir"]["pass"]
                       and res["v2c_real_s_mag"]["pass"]
                       and res["neff"]["DIR"]["pass"] and res["neff"]["MAG"]["pass"])
    torch.save({"S": S.state_dict(), "D": Dm.state_dict(),
                "config": S.config(), "gate_config": cfg},
               OUT / f"{out_tag}_models.pt")
    # ---- SAVE THE RAW SIGNALS (gate_stage_results.md §L.7/§M.7 item 1, §O) ----
    # Asked for in SIX prior sections (§D.7, §E.5, §G.8, §I.6.3, §K.4, §L.7/§M.7)
    # and never actually committed, because the field this fix adds -- the
    # realised outcome Y itself -- was computed locally (`y = s.targets(b_te)`
    # above) but never written to `sig`, so every prior `{out_tag}_signals.npz`
    # was missing the one array every one of the four free measurements needs.
    # Also saved: `w_tr`, the training-region shape-reference atoms, so the
    # measurements that re-score CRPS references (the shrunk-location scan, the
    # corrected-R5 recomputation, the level-optimised R3 lower bound) can rebuild
    # ShapeCRPS exactly as `cmd_dev` did, without reloading any bar data.
    # `p8_dir_clarify.py` is the consumer; see its module docstring for exactly
    # which of these fields each of the four measurements uses.
    np.savez_compressed(
        OUT / f"{out_tag}_signals.npz", **sig, blocks=b_te,
        Y_ret=y["ret"], Y_rv=y["rv"], Y_logrv=y["logrv"],
        w_tr=w_tr, atom_sd=np.float64(w_tr.std()),
        H=np.int64(D.H),
        train_block_lo=np.int64(b_tr[0]), train_block_hi=np.int64(b_tr[-1]),
        eval_block_lo=np.int64(b_te[0]), eval_block_hi=np.int64(b_te[-1]),
        rho_floor=np.float64(RHO_FLOOR))
    save(out_tag, res)
    return res


# ------------------------------------------------------------------ V0 / V1
def _synth_run(bars, name, *, tr_months=24, oos_months, epochs, rung, seed,
               n_paths=256, chunks=20, mag_stride=1, stride=15):
    import gc
    s = W.Series(bars, name)
    bars.clear()
    gc.collect()
    tr_hi = D.BLOCKS_PER_MONTH * tr_months
    oos_hi = tr_hi + D.BLOCKS_PER_MONTH * oos_months
    t0 = time.time()
    r = PL.run(s, (0, tr_hi), (tr_hi, oos_hi), rung=rung, seed=seed,
               epochs=epochs, n_paths=n_paths, device=DEVICE,
               aw_bins=frozen_cfg()["bins"],
               sigma_smooth=frozen_cfg()["sigma_smooth"],
               mag_stride=mag_stride, stride=stride)
    sec = time.time() - t0
    out = {"sec": sec, "n_oos": int(r["blocks"].size),
           "summary": PL.summarise(r),
           "val_S": r["hist_S"][-1]["val"] if r["hist_S"] else None,
           "val_D": r["hist_D"][-1]["val"] if r["hist_D"] else None}
    # split into non-overlapping sub-samples: many quasi-independent draws
    #
    # §G.5: these per-chunk statistics MUST be the same statistic §7.6 reads.
    # They were uncontrolled while `summarise` (and hence the decision rule) was
    # z_t-controlled, so V1's size gate mixed an uncontrolled rejection rate with
    # a controlled partial rho inside one criterion.  The DIR families now carry
    # `controls = z_t`, exactly as `PL.summarise` does; the MAG families carry
    # none, also exactly as `PL.summarise` does (A5 controls the DIR family only,
    # because corr(s_mag, z_t) = -0.002).  The pre-amendment DIR statistic is kept
    # under `DIR_uncontrolled` so the size of the *old* statistic is still on the
    # record and can never be mistaken for the read-out.
    n = r["blocks"].size
    m = n // chunks
    zt = r.get("z_t")
    sub = {}
    for fam, y, f, sg, ct in (("DIR", r["y_ret"], r["D_ret"], r["s_dir"], zt),
                              ("DIR_vs_E", r["y_ret"], r["E_ret"], r["s_dir"], zt),
                              ("DIR_uncontrolled", r["y_ret"], r["D_ret"],
                               r["s_dir"], None),
                              ("MAG", r["y_lrv"], r["D_lrv"], r["s_mag"], None),
                              ("MAG_vs_E", r["y_lrv"], r["E_lrv"], r["s_mag"], None)):
        ts = [PL.p1(y[k * m:(k + 1) * m], f[k * m:(k + 1) * m], sg[k * m:(k + 1) * m],
                    controls=(None if ct is None else ct[k * m:(k + 1) * m]))
              for k in range(chunks)]
        # A window can be entirely non-finite (s_mag is NaN off the mag_stride
        # grid), so p1 returns NaN there.  Rejection rates MUST be computed over
        # the usable windows only: counting a NaN window as "not significant"
        # would silently deflate the V1 size gate and the V4 surrogate gate.
        tv = np.array([x["t"] for x in ts], dtype=float)
        ok = np.isfinite(tv)
        tf = tv[ok]
        sub[fam] = {"t": list(map(float, tv)), "rho": [x["rho"] for x in ts],
                    "n_controls": int(ts[0]["n_controls"]) if ts else 0,
                    "n_windows": int(tv.size), "n_windows_usable": int(tf.size),
                    "mean_t": float(tf.mean()) if tf.size else float("nan"),
                    "sd_t": (float(tf.std(ddof=1)) if tf.size > 1 else float("nan")),
                    "frac_abs_t_gt_1p96": (float(np.mean(np.abs(tf) > 1.96))
                                           if tf.size else float("nan")),
                    "frac_abs_t_gt_2p498": (float(np.mean(np.abs(tf) > 2.498))
                                            if tf.size else float("nan"))}
    out["subsamples"] = sub
    out["arrays"] = {k: r[k] for k in ("s_dir", "s_mag", "y_ret", "y_lrv",
                                       "D_ret", "D_lrv", "E_ret", "E_lrv")}
    return out


def cmd_v0(rho=0.08, tent=0.5, oos_months=18, epochs=14, rung="mid", seed=0,
           mag_stride=4, tr_months=24, stride=15, n_paths=256, chunks=20,
           out_tag="v0"):
    """`tr_months`/`stride`/`n_paths`/`chunks` are frozen at (24, 15, 256, 20) for
    any reported run; they are exposed only so a smoke test can walk the identical
    code path at a fraction of the cost."""
    nb = D.BLOCKS_PER_MONTH * (tr_months + oos_months) + 200
    bars = DGP.planted(nb, seed=seed, rho=rho, tent=tent)
    orc = DGP.planted_oracle(bars)
    print(f"[{_now()}] V0 DGP oracle rho={orc['oracle_rho']:.4f}", flush=True)
    r = _synth_run(bars, "V0", tr_months=tr_months, oos_months=oos_months,
                   epochs=epochs, rung=rung, seed=seed, mag_stride=mag_stride,
                   stride=stride, n_paths=n_paths, chunks=chunks)
    a = r.pop("arrays")
    z = (a["s_dir"] - a["s_dir"].mean()) * (a["y_ret"] - a["E_ret"])
    ne = neff_from(z)
    res = {"planted_rho": rho, "tent": tent, "oracle": orc, "epochs": epochs, "rung": rung,
           "tr_months": tr_months, "stride": stride, "n_paths": n_paths,
           "sec": r["sec"], "n_oos": r["n_oos"], "summary": r["summary"],
           "subsamples": r["subsamples"], "neff": ne}
    for tag, key in (("vs_E", "DIR:S_vs_E"), ("vs_D", "DIR:S_vs_D"),
                     ("Sminus_vs_E", "DIR:Sminus_vs_E"),
                     ("Sstatic_vs_E", "DIR:Sstatic_vs_E")):
        st = r["summary"].get(key)
        if st:
            res[f"power_{tag}"] = power(st["rho"], N_EFF_DESIGN)
    res["pass"] = bool(res.get("power_vs_E", 0.0) >= 0.80)
    print(json.dumps({k: v for k, v in res.items() if k != "subsamples"},
                     indent=2, default=float), flush=True)
    save(out_tag, res)
    return res


def cmd_v1(oos_months=18, epochs=14, rung="mid", seed=0, mag_stride=4):
    nb = D.BLOCKS_PER_MONTH * (24 + oos_months) + 200
    bars = DGP.garch(nb, seed=seed)
    r = _synth_run(bars, "V1", oos_months=oos_months, epochs=epochs, rung=rung,
                   seed=seed, mag_stride=mag_stride)
    a = r.pop("arrays")
    res = {"epochs": epochs, "rung": rung, "sec": r["sec"], "n_oos": r["n_oos"],
           "summary": r["summary"], "subsamples": r["subsamples"]}
    dirs = r["summary"]["DIR:S_vs_D"]
    dire = r["summary"]["DIR:S_vs_E"]
    mag = r["summary"]["MAG:S_vs_E"]
    magd = r["summary"]["MAG:S_vs_D"]
    res["DIR_size_pooled_t"] = [dirs["t"], dire["t"]]
    res["MAG_power_pooled_t"] = [magd["t"], mag["t"]]
    # §G.5: both terms of this criterion are now the z_t-CONTROLLED statistic --
    # the per-chunk rejection rate from `_synth_run` (which now passes
    # `controls = z_t` for the DIR families) and the partial rho from
    # `PL.summarise`.  Before the fix the first term was uncontrolled and the
    # second controlled, so a single pass/fail flag was a function of two
    # different statistics, neither of which was the one §7.6 reads throughout.
    res["pass_DIR_size"] = bool(r["subsamples"]["DIR"]["frac_abs_t_gt_1p96"] <= 0.15
                                and abs(dirs["rho"]) < 0.03)
    # reported, never the verdict: the size of the pre-amendment statistic
    res["DIR_size_uncontrolled"] = {
        "frac_abs_t_gt_1p96":
            r["subsamples"]["DIR_uncontrolled"]["frac_abs_t_gt_1p96"],
        "rho_pooled": dirs.get("uncontrolled", {}).get("rho")}
    res["pass_MAG_detect"] = bool(abs(mag["t"]) > 4.0)
    res["pass"] = bool(res["pass_DIR_size"] and res["pass_MAG_detect"])
    print(json.dumps({k: v for k, v in res.items() if k != "subsamples"},
                     indent=2, default=float), flush=True)
    save("v1", res)
    return res


# ------------------------------------------------------------------ V3
def cmd_v3(reps=4000, n=6570, alpha=0.10, batches=20):
    """Batch-means Student-t coverage under the measured serial geometry.

    The geometry MUST come from a completed `dev` stage.  The first gate_v3.json
    was produced before gate_dev.json existed and silently used a fallback
    (phi_s = 0.3, inflation 1.3) against the measured (0.0566, 1.4811), which is
    why §D.6 records it as INVALID.  Same discipline as `frozen_cfg`: raise."""
    p = OUT / "gate_dev.json"
    if not p.exists():
        raise GateConfigError(
            f"{p} is missing: V3 must be driven by the serial geometry the `dev` "
            f"stage measures, not by a default.  Run `dev` first.")
    dev = json.loads(p.read_text())
    try:
        a_s = dev["neff"]["acf_s_dir_perp"][0]
        a_e = dev["neff"]["acf_e_dir"][0]
        z_inf = dev["neff"]["DIR"]["inflation"]
    except KeyError as ex:
        raise GateConfigError(
            f"{p} does not carry the measured serial geometry ({ex}); it was "
            f"written by an older `dev` stage.  Re-run `dev`.") from ex
    from scipy.stats import t as tdist
    from scipy.signal import lfilter
    rng = np.random.default_rng(0)
    res = {"phi_s": a_s, "phi_e": a_e, "measured_inflation": z_inf,
           "driven_by": "gate_dev.json", "dev_written": dev.get("_written"),
           "n": n, "batches": batches, "nominal": 1 - alpha, "cases": []}
    burn = 200
    tq = tdist.ppf(1 - alpha / 2, batches - 1)
    zq = 1.6448536269514722
    m = n // batches
    for beta in (0.0, 0.03):
        cov_bm = cov_naive = 0
        wid = []
        for c in range(0, reps, 250):          # vectorised in blocks, RAM-bounded
            r = min(250, reps - c)
            sA = lfilter([np.sqrt(1 - a_s ** 2)], [1, -a_s],
                         rng.standard_normal((r, n + burn)), axis=1)[:, burn:]
            eA = lfilter([np.sqrt(1 - a_e ** 2)], [1, -a_e],
                         rng.standard_normal((r, n + burn)), axis=1)[:, burn:]
            y = beta * sA + eA
            sc = sA - sA.mean(1, keepdims=True)
            v = (sc * sc).mean(1)
            bh = (sc * y).mean(1) / v
            z = sc * (y - bh[:, None] * sc)
            bm = z[:, : m * batches].reshape(r, batches, m).mean(2)
            se = bm.std(1, ddof=1) / np.sqrt(batches) / v
            lo, hi = bh - tq * se, bh + tq * se
            cov_bm += int(((lo <= beta) & (beta <= hi)).sum())
            wid.extend((hi - lo).tolist())
            g0 = (z ** 2).mean(1)
            acc = g0.copy()
            for l in (1, 2):
                acc = acc + 2.0 * (1 - l / 3.0) * (z[:, l:] * z[:, :-l]).mean(1)
            se_n = np.sqrt(np.maximum(acc, 1e-300) / n) / v
            cov_naive += int(((bh - zq * se_n <= beta)
                              & (beta <= bh + zq * se_n)).sum())
        res["cases"].append({"beta": beta, "coverage_batchmeans": cov_bm / reps,
                             "coverage_hac_normal": cov_naive / reps,
                             "mean_width": float(np.mean(wid))})
    res["pass"] = bool(all(0.85 <= c["coverage_batchmeans"] <= 0.95
                           for c in res["cases"]))
    print(json.dumps(res, indent=2), flush=True)
    save("v3", res)
    return res


# ------------------------------------------------------------------ V4
def cmd_v4(n_retrain=12, n_shared=12, n_n2=8, oos_months=9, epochs=8,
           rung="small", seed=0, n_paths=256):
    nb = D.BLOCKS_PER_MONTH * (24 + oos_months) + 200
    base = DGP.martingale(nb, seed=seed)
    res = {"rung": rung, "epochs": epochs, "oos_months": oos_months,
           "n_retrain": n_retrain, "n_shared": n_shared, "n_n2": n_n2,
           "dgp": "martingale (i.i.d. Gaussian minute returns)"}

    def stat(bars, sd, models=None, want_models=False):
        s = W.Series(bars, "V4")
        tr_hi = D.BLOCKS_PER_MONTH * 24
        r = PL.run(s, (0, tr_hi), (tr_hi, tr_hi + D.BLOCKS_PER_MONTH * oos_months),
                   rung=rung, seed=sd, epochs=epochs, n_paths=n_paths,
                   device=DEVICE, models=models,
                   aw_bins=frozen_cfg()["bins"],
                   sigma_smooth=frozen_cfg()["sigma_smooth"])
        # §G.5: V4 validates N1, which is §5.2's PRIMARY significance null for
        # §7.6 -- so the surrogate size it measures has to be the size of the
        # statistic §7.6 actually reads.  A5 made that the z_t-controlled P1, so
        # the DIR rows carry `controls = z_t` (MAG does not, matching
        # `PL.summarise`).  Measuring N1's size on the uncontrolled statistic
        # would certify a null distribution for a test that is never run.
        o = {"DIR": PL.p1(r["y_ret"], r["D_ret"], r["s_dir"], controls=r["z_t"]),
             "DIR_E": PL.p1(r["y_ret"], r["E_ret"], r["s_dir"], controls=r["z_t"]),
             "DIR_uncontrolled": PL.p1(r["y_ret"], r["D_ret"], r["s_dir"]),
             "MAG": PL.p1(r["y_lrv"], r["D_lrv"], r["s_mag"])}
        return (o, r["models"]) if want_models else o

    t0 = time.time()
    res["real"], _ = stat(base, seed, want_models=True)
    res["sec_per_run"] = time.time() - t0
    print(f"[{_now()}] V4 real t={res['real']['DIR']['t']:+.3f} "
          f"({res['sec_per_run']/60:.1f} min/run)", flush=True)
    save("v4", res)

    res["n1_retrained"] = []
    shared_models = None
    for i in range(n_retrain):
        sur = DGP.n1_block_permute(base, seed=9000 + i)
        o, mo = stat(sur, seed + 100 + i, want_models=True)
        res["n1_retrained"].append(o)
        if i == 0:
            shared_models, shared_bars = mo, sur
        print(f"[{_now()}] V4 N1 retrain {i} t={o['DIR']['t']:+.3f}", flush=True)
        save("v4", res)

    res["n1_shared"] = []
    for i in range(n_shared):
        o = stat(shared_bars, seed + 500 + i, models=shared_models)
        res["n1_shared"].append(o)
        print(f"[{_now()}] V4 N1 shared {i} t={o['DIR']['t']:+.3f}", flush=True)
        save("v4", res)

    res["n2"] = []
    for i in range(n_n2):
        sur = DGP.n2_phase_randomise(base, seed=7000 + i)
        o = stat(sur, seed + 300 + i)
        res["n2"].append(o)
        print(f"[{_now()}] V4 N2 {i} t={o['DIR']['t']:+.3f}", flush=True)
        save("v4", res)

    def agg(rows, key="DIR"):
        b = np.array([r[key]["beta"] for r in rows])
        t = np.array([r[key]["t"] for r in rows])
        rho = np.array([r[key]["rho"] for r in rows])
        return {"n": len(rows), "beta_mean": float(b.mean()), "beta_sd": float(b.std(ddof=1)),
                "t_mean": float(t.mean()), "t_sd": float(t.std(ddof=1)),
                "rho_mean": float(rho.mean()), "rho_sd": float(rho.std(ddof=1)),
                "frac_abs_t_gt_1p96": float(np.mean(np.abs(t) > 1.96))}

    res["agg"] = {k: agg(res[k]) for k in ("n1_retrained", "n1_shared", "n2")
                  if res[k]}
    # §G.5: the pre-amendment statistic's surrogate size, reported for the record
    # so the two can be compared, never entering `pass`.
    res["agg_uncontrolled"] = {k: agg(res[k], "DIR_uncontrolled")
                               for k in ("n1_retrained", "n1_shared", "n2")
                               if res[k]}
    if res["n1_retrained"] and res["n1_shared"]:
        res["shared_generator_variance_inflation"] = (
            res["agg"]["n1_shared"]["beta_sd"] / res["agg"]["n1_retrained"]["beta_sd"])
    nb_ = np.array([r["DIR"]["beta"] for r in res["n1_retrained"]])
    res["surrogate_p_of_real"] = float(
        (1 + np.sum(np.abs(nb_) >= abs(res["real"]["DIR"]["beta"]))) / (1 + nb_.size))
    res["pass"] = bool(res["agg"]["n1_retrained"]["frac_abs_t_gt_1p96"] <= 0.25
                       and abs(res["agg"]["n1_retrained"]["t_mean"]) < 1.0)
    print(json.dumps({k: v for k, v in res.items()
                      if k in ("agg", "surrogate_p_of_real",
                               "shared_generator_variance_inflation", "pass")},
                     indent=2, default=float), flush=True)
    save("v4", res)
    return res


# ------------------------------------------------------------------ single-instance lock
LOCK = OUT / "p8_gate_run.lock"


def _pid_alive(pid: int) -> bool:
    """True if `pid` is a live process.  NOTE: os.kill(pid, 0) is NOT usable here
    -- on Windows os.kill maps a non-CTRL signal straight onto TerminateProcess,
    so the "is it alive?" probe would kill the very process it is asking about."""
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)     # QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return bool(ok) and code.value == 259       # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def acquire_lock(cmd: str):
    """Refuse to start while another p8_gate_run is alive.

    Both machine crashes in this research programme were made worse by the SAME
    script being launched twice concurrently (typically once per interpreter, as
    a silent retry).  On a 7.3 GB / 4 GB-VRAM laptop two copies of a gate stage
    is an OOM or a thermal event, not a slowdown.  Make it impossible by
    accident rather than by discipline."""
    if LOCK.exists():
        try:
            info = json.loads(LOCK.read_text())
        except Exception:
            info = {}
        pid = int(info.get("pid", -1))
        if _pid_alive(pid):
            raise SystemExit(
                f"REFUSING TO START: p8_gate_run is already running "
                f"(pid={pid}, cmd={info.get('cmd')}, started {info.get('started')}).\n"
                f"Kill it first, or delete {LOCK} if you are certain it is stale.")
        print(f"[{_now()}] removing stale lock (pid {pid} not alive)", flush=True)
    LOCK.write_text(json.dumps({"pid": os.getpid(), "cmd": cmd,
                                "started": time.strftime("%Y-%m-%d %H:%M:%S")}))


if __name__ == "__main__":
    cmd = sys.argv[1]
    kw = {}
    for a in sys.argv[2:]:
        k, v = a.split("=")
        kw[k] = int(v) if v.lstrip("-").isdigit() else (
            float(v) if v.replace(".", "").isdigit() else v)
    acquire_lock(f"{cmd} {kw}")
    try:
        print(f"[{_now()}] {cmd} device={DEVICE} kw={kw}", flush=True)
        globals()[f"cmd_{cmd}"](**kw)
    finally:
        try:
            LOCK.unlink()
        except OSError:
            pass
