"""Validate the pipeline and the statistical null against SYNTHETIC OU GROUND TRUTH,
before any held-out real number exists.  Uses no real prices; the only real inputs
are the design geometry (n, T grid, tau, anchor step) and the (kappa, c) cells that
bracket the screening-subsample estimates.

Gates
  V0  the pipeline reproduces Theorem 3 through the EXACT long-run-rate formula
  V1  finite-tau + forced terminal liquidation + the 1-bar execution lag: how far
      below the asymptote the MEASURED constant sits (this is why P3's band must be
      calibrated, not theoretical)
  V2  coverage of the interval construction under the real overlapping-anchor
      design.  All candidate constructions here use EVERY anchor -- the first
      applied test's verification found its frozen batching silently discarded the
      most recent third of one instrument's anchors and flipped the verdict.
  V3  size of the increment-permutation placebo on a random-walk DGP
  V4  recovery / power at the real sample size; fixes P3's tolerance band and P2b's
      read-out distribution
  V5  microstructure-noise contamination: does a 1-bar execution lag protect the
      policy from trading bid-ask bounce, and does the tradeable-increment gate see
      through it?
  V6  funding contamination: with funding in the P&L, does a NON-mean-reverting
      placebo also look profitable?  (If yes, funding must be excluded from the
      primary read-out -- decided here, before the data.)
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pb_engine as PB                                              # noqa: E402
import lib                                                          # noqa: E402

SEED = 20260806
T_GRID = [168, 336, 672, 1344, 2688, 4368, 6552, 8760]
TAU = 4320                     # 180 days: the screening scan shows that at the real
STEP = 168                     # cost (c = 1.4-4.2) a shorter window contains too few
                               # completed Bertram cycles for an ergodic rate to run
N = 29339                      # held-out length of the real hourly panel
CELLS = [dict(tag="fast_cheap", kappa=0.030, c=1.20),
         dict(tag="mid", kappa=0.0164, c=2.50),
         dict(tag="slow_dear", kappa=0.0164, c=4.20)]


def anchors_for(n, Tmax=max(T_GRID), tau=TAU, step=STEP):
    return np.arange(Tmax, n - tau + 1, step)


def one_path(kappa, c, rng, n=N, lag=1, noise_sd=0.0, funding=None):
    x = PB.ou_path(n, kappa, 0.0, 1.0, rng)
    if noise_sd:
        x = x + noise_sd * rng.standard_normal(n)
    dx = np.diff(x)
    anc = anchors_for(n)
    fi = fr = None
    if funding is not None:
        fi = np.arange(0, n, 8)
        fr = funding[0] + funding[1] * rng.standard_normal(fi.size)
    g = PB.run_grid(x, dx, anc, T_GRID, TAU, c, dx=dx, f_idx=fi, f_rate=fr, lag=lag)
    return g, anc


def net(g, v="full", with_carry=False):
    d = g[v]
    r = d["price_pnl"] - d["cost"]
    return r + d["carry_pnl"] if with_carry else r


# ------------------------------------------------------------------------- V0
def v0(cell, reps=20000, rng=None):
    """Exact long-run rate of the plug-in band, averaged over independent training
    draws -- no backtest, so the trading side contributes zero MC error."""
    kappa, c = cell["kappa"], cell["c"]
    A, share, psip, a, Q = PB.script_A(c, kappa)
    Pi = PB.oracle_rate(kappa, np.sqrt(2 * kappa), c)      # sigma s.t. s = 1
    out = {}
    for T in T_GRID:
        vals, chunk = [], max(1, min(reps, int(4e6 // max(T, 1))))
        left = reps
        while left > 0:
            m = min(chunk, left)
            xt = PB.ou_path(T, kappa, 0.0, 1.0, rng, reps=m)
            mu, s = xt.mean(axis=1), xt.std(axis=1, ddof=1)
            _, _, H = PB.band_vec(s, mu, c)
            vals.append(PB.long_run_rate_vec(H, mu, c, kappa, 1.0))
            left -= m
        R = float(np.concatenate(vals).mean())
        out[T] = dict(R_over_Pi=float(R / Pi),
                      A_emp=float((1 - R / Pi) * kappa * T))
    return dict(A_theory=float(A), share_s_theory=float(share), a_star=float(a),
                oracle=float(Pi), per_T=out)


# ------------------------------------------------------------------------- V1
def v1(cell, reps=60, rng=None):
    kappa, c = cell["kappa"], cell["c"]
    Pi = PB.oracle_rate(kappa, np.sqrt(2 * kappa), c)
    acc = {lag: [] for lag in (0, 1)}
    revs = []
    for _ in range(reps):
        for lag in (0, 1):
            g, _ = one_path(kappa, c, rng, lag=lag)
            acc[lag].append(net(g).mean(axis=0))
            if lag == 1:
                revs.append(g["full"]["reversals"].mean(axis=0))
    return {f"lag{lag}_R_over_Pi": (np.mean(acc[lag], axis=0) / Pi).tolist()
            for lag in (0, 1)} | {
        "reversals_per_tau": np.mean(revs, axis=0).tolist(),
        "ou_implied_rev_per_tau": float(
            kappa * TAU / (np.sqrt(2 * np.pi) * np.exp(PB.a_star(c)**2 / 2)
                           * PB.D(PB.a_star(c))))}


# ------------------------------------------------------------------------- V2
def batches(n_anchors, n_b):
    """Contiguous, near-equal batches that use EVERY anchor (no floor-division
    truncation -- the defect the first test's verification found)."""
    return np.array_split(np.arange(n_anchors), n_b)


def v2(cell, reps=200, rng=None, pilot=120):
    """Coverage of the candidate interval constructions for the LEVEL statistic
    rho_bar(T), under the real overlapping-anchor design.

    The estimand is E[rho_hat(T)] for this DGP and this design; it is estimated
    first from an independent pilot run (`pilot` paths) and then held fixed, so
    coverage is measured against a truth that does not depend on the path being
    tested.  Every construction uses EVERY anchor.
    """
    kappa, c = cell["kappa"], cell["c"]
    from scipy.stats import t as tdist
    acc = []
    for _ in range(pilot):
        g, _ = one_path(kappa, c, rng)
        acc.append(net(g).mean(axis=0))
    truth = np.mean(acc, axis=0)
    cov = {f"batch{nb}": np.zeros(len(T_GRID)) for nb in (2, 3, 4, 6)}
    cov["percentile_block"] = np.zeros(len(T_GRID))
    step_iid = int(np.ceil(TAU / STEP))
    for r in range(reps):
        g, anc = one_path(kappa, c, rng)
        R = net(g)                                    # (n_anchors, n_T)
        for nb in (2, 3, 4, 6):
            bm = np.array([R[b].mean(axis=0) for b in batches(R.shape[0], nb)])
            m, sd = bm.mean(axis=0), bm.std(axis=0, ddof=1)
            h = tdist.ppf(0.95, nb - 1) * sd / np.sqrt(nb)
            cov[f"batch{nb}"] += ((m - h <= truth) & (truth <= m + h)) * 1.0
        blk = step_iid
        nbk = int(np.ceil(R.shape[0] / blk))
        st = rng.integers(0, R.shape[0], size=(2000, nbk))
        idx = (st[:, :, None] + np.arange(blk)[None, None, :]
               ).reshape(2000, -1)[:, :R.shape[0]] % R.shape[0]
        bs = R[idx].mean(axis=1)
        lo, hi = np.percentile(bs, [5, 95], axis=0)
        cov["percentile_block"] += ((lo <= truth) & (truth <= hi)) * 1.0
    out = {k: (v / reps).tolist() for k, v in cov.items()}
    out["truth"] = truth.tolist()
    return out


# ------------------------------------------------------------------------- V3
def v3(cell, paths=40, perms=299, rng=None):
    """Size of the increment-permutation placebo on a random walk (no reversion)."""
    c = cell["c"]
    rej = np.zeros(len(T_GRID))
    for _ in range(paths):
        d = rng.standard_normal(N)
        x = np.cumsum(d) * 0.02
        dx = np.diff(x)
        anc = anchors_for(N)
        vr = ("full",)
        real = net(PB.run_grid(x, dx, anc, T_GRID, TAU, c, dx=dx, variants=vr)
                   ).mean(axis=0)
        nullv = np.empty((perms, len(T_GRID)))
        for p in range(perms):
            xp = np.concatenate([[x[0]], x[0] + np.cumsum(rng.permutation(dx))])
            dxp = np.diff(xp)
            nullv[p] = net(PB.run_grid(xp, dxp, anc, T_GRID, TAU, c, dx=dxp,
                                       variants=vr)).mean(axis=0)
        p1 = (1 + (nullv >= real).sum(axis=0)) / (perms + 1)
        rej += (p1 < 0.05)
    return (rej / paths).tolist()


# ------------------------------------------------------------------------- V4
def v4(cell, reps=300, rng=None):
    kappa, c = cell["kappa"], cell["c"]
    A, share_th, _, _, _ = PB.script_A(c, kappa)
    a_pred = A / kappa
    ah, sl, win, sh, dmu, ds = [], [], [], [], [], []
    forms = list(PB.FORMS)
    for _ in range(reps):
        g, _ = one_path(kappa, c, rng)
        R = net(g).mean(axis=0)
        f = PB.fit_curve(R, T_GRID)
        ah.append(f["a_hat"]); sl.append(f["slope"])
        win.append(forms[int(np.argmin([PB.fit_curve(R, T_GRID, q)["sse"]
                                        for q in forms]))])
        ref = net(g)[:, -1].mean()
        i100 = 3                                        # T = 1344 bars = 8 weeks
        dm = ref - net(g, "mu")[:, i100].mean()
        dsv = ref - net(g, "s")[:, i100].mean()
        dmu.append(dm); ds.append(dsv)
        sh.append(dsv / (dsv + dm) if (dsv + dm) != 0 else np.nan)
    ah = np.array(ah); sl = np.array(sl)
    q = lambda v, p: float(np.nanpercentile(v, p))                    # noqa: E731
    return dict(a_pred_bars=float(a_pred), A_theory=float(A),
                a_hat_q=[q(ah, p) for p in (5, 25, 50, 75, 95)],
                ratio_q=[q(ah / a_pred, p) for p in (5, 50, 95)],
                frac_slope_neg=float(np.mean(sl < 0)),
                sse_winner_counts={w: int(sum(1 for z in win if z == w))
                                   for w in forms},
                share_s_theory=float(share_th),
                share_s_q=[q(np.array(sh), p) for p in (5, 50, 95)],
                frac_dmu_gt_ds=float(np.mean(np.array(dmu) > np.array(ds))),
                dmu_q=[q(np.array(dmu), p) for p in (5, 50, 95)],
                ds_q=[q(np.array(ds), p) for p in (5, 50, 95)])


# ------------------------------------------------------------------------- V5
def v5(cell, reps=60, rng=None, noise_ratios=(0.0, 0.3, 0.6)):
    """Microstructure noise: x_obs = x_true + eta.  Reports the observed kappa_h
    flatness (the real screening value is 55-84), the realised rate with and without
    the 1-bar execution lag, and the tradeable-increment loading."""
    kappa, c = cell["kappa"], cell["c"]
    Pi = PB.oracle_rate(kappa, np.sqrt(2 * kappa), c)
    out = {}
    for nr in noise_ratios:
        r0, r1, flat, b0, b1 = [], [], [], [], []
        for _ in range(reps):
            g0, _ = one_path(kappa, c, rng, lag=0, noise_sd=nr)
            g1, _ = one_path(kappa, c, rng, lag=1, noise_sd=nr)
            r0.append(net(g0).mean(axis=0)); r1.append(net(g1).mean(axis=0))
            x = PB.ou_path(N, kappa, 0.0, 1.0, rng) + nr * rng.standard_normal(N)
            kh = lib.kappa_h(x)
            fin = [v for v in kh.values() if np.isfinite(v)]
            flat.append(max(fin) / min(fin))
            z = x - x.mean()
            bb0, _ = lib.ols_t(np.diff(x),
                               np.column_stack([np.ones(N - 1), z[:-1]]))
            bb1, tt1 = lib.ols_t(x[2:] - x[1:-1],
                                 np.column_stack([np.ones(N - 2), z[:-2]]))
            b0.append(bb0[1]); b1.append((bb1[1], tt1[1]))
        out[f"noise{nr}"] = dict(
            kappa_flatness_median=float(np.median(flat)),
            R_over_Pi_lag0=(np.mean(r0, axis=0) / Pi).tolist(),
            R_over_Pi_lag1=(np.mean(r1, axis=0) / Pi).tolist(),
            beta_nolag_median=float(np.median(b0)),
            beta_lag1_median=float(np.median([z[0] for z in b1])),
            t_lag1_median=float(np.median([z[1] for z in b1])))
    return out


# ------------------------------------------------------------------------- V6
def v6(cell, reps=40, rng=None, f_mean=1.6e-4, f_sd=1.2e-4):
    """Funding contamination.  Random-walk (NO reversion) basis + a realistic
    funding stream whose sign tracks the basis level; is the placebo profitable
    once funding enters the P&L?"""
    c = cell["c"]
    price, carry = [], []
    for _ in range(reps):
        x = np.cumsum(rng.standard_normal(N)) * 0.02
        dx = np.diff(x)
        anc = anchors_for(N)
        fi = np.arange(0, N, 8)
        # funding tracks the basis level (real corr(f, x) is 0.55-0.79)
        z = (x[fi] - x[fi].mean()) / max(x[fi].std(), 1e-12)
        fr = f_mean + f_sd * (0.7 * z + 0.71 * rng.standard_normal(fi.size))
        g = PB.run_grid(x, dx, anc, T_GRID, TAU, c, dx=dx, f_idx=fi, f_rate=fr)
        price.append(net(g).mean(axis=0))
        carry.append(g["full"]["carry_pnl"].mean(axis=0))
    return dict(price_only=np.mean(price, axis=0).tolist(),
                carry_only=np.mean(carry, axis=0).tolist(),
                with_carry=(np.mean(price, axis=0)
                            + np.mean(carry, axis=0)).tolist(),
                frac_with_carry_positive=float(np.mean(
                    (np.array(price) + np.array(carry)) > 0)))


def main():
    which = sys.argv[1:] or ["V0", "V1", "V2", "V3", "V4", "V5", "V6"]
    res = {"seed": SEED, "T_grid": T_GRID, "tau": TAU, "step": STEP, "N": N,
           "cells": CELLS}
    for cell in CELLS:
        rng = np.random.default_rng(SEED + abs(hash(cell["tag"])) % 10000)
        r = {}
        if "V0" in which:
            r["V0"] = v0(cell, reps=4000, rng=rng)
        if "V1" in which:
            r["V1"] = v1(cell, reps=40, rng=rng)
        if "V2" in which:
            r["V2"] = v2(cell, reps=150, rng=rng)
        if "V3" in which:
            r["V3"] = v3(cell, paths=25, perms=199, rng=rng)
        if "V4" in which:
            r["V4"] = v4(cell, reps=250, rng=rng)
        if "V5" in which:
            r["V5"] = v5(cell, reps=30, rng=rng)
        if "V6" in which:
            r["V6"] = v6(cell, reps=30, rng=rng)
        res[cell["tag"]] = r
        print(f"--- {cell['tag']} done", flush=True)
        print(json.dumps(r, indent=1)[:4000], flush=True)
    (lib.RES / "synthetic_validation.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
