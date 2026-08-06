"""Problem 7 applied test on real data -- shared library.

Implements exactly the frozen specification in
`applications/problem7_statarb_test_preregistration.md`.

The primary path calls `applications/problem7_statarb/engine.py` AS-IS (that file was
frozen with the pre-registration and used for the synthetic validation).  Everything
added here is either (a) data plumbing, (b) the statistics of section 7, or (c) the
robustness arms of section 9 that engine.py does not cover (AR(1) MLE with handover-pair
exclusion; forced-liquidation handover rule).

Deviations from the frozen spec that reality forced are marked `DEVIATION Dn` and are
listed in the results write-up.
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
APP = os.path.join(ROOT, "applications", "problem7_statarb")
DATA = os.path.join(ROOT, "data", "futures", "eia_nymex")
RESULTS = os.path.join(APP, "results")
sys.path.insert(0, APP)

from engine import (FORMS, _ar1, a_star, backtest_multi, band, fit_curve,  # noqa: E402
                    fit_moment, fit_ou, prefix_moments, run_grid, script_A)

INSTS = ["CL", "HO", "RB", "NG"]
T_GRID = [40, 63, 100, 160, 250, 400, 630, 1000]
TAU = 504
STEP = 21
SCREEN_FRAC = 0.40
SEED = 20260807                     # pre-registered seed for the real-data run
COST_ARMS = [1.0, 0.5, 2.0, 4.0]    # primary first
N1_BLOCK = 72                       # frozen: non-overlapping batch means, n_b = 2
N1_BLOCK_ALT = 48                   # secondary (2-6 pp under-covering, per section 8b)
NREP_N2 = 999
NREP_N3 = 999

# ---- section 6 cost model: k = g + 2 F / (contract size); c~ = 2k -------------
#      g = max(contract tick, published EIA price grid); F = $1.60/contract.
COST_SPEC = {"CL": (0.01, 1.60, 1000.0),
             "HO": (0.001, 1.60, 42000.0),
             "RB": (0.001, 1.60, 42000.0),
             "NG": (0.001, 1.60, 10000.0)}

# ---- section 3 screening-subsample constants (frozen, computed by screen3.py) --
#      s = stationary sd; kappa_eff = 2 s^2 / LRV (Bartlett, bandwidth 250).
#      Read from the committed JSON so no constant is ever re-derived or re-typed here.
def _load_screen():
    import json
    rows = json.load(open(os.path.join(APP, "screen3_results.json")))
    scr, bw = {}, {}
    for r in rows:
        i = r["inst"]
        scr[i] = dict(s=float(r["s"]), kappa_eff=float(r["kappa_eff"]["250"]),
                      kappa_lag1=float(r["kappa_lag1"]))
        bw[i] = {int(k): float(v) for k, v in r["kappa_eff"].items()}
    return scr, bw


SCREEN, KEFF_BW = _load_screen()
FIDELITY_RANK = ["NG", "HO", "CL", "RB"]     # most OU-faithful -> least (section 3)


def ctilde_of(inst, mult=1.0):
    g, F, size = COST_SPEC[inst]
    return mult * 2.0 * (g + 2.0 * F / size)


# ------------------------------------------------------------------ data layer
def load_raw(inst):
    df = pd.read_csv(os.path.join(DATA, f"{inst}.csv"), parse_dates=["date"])
    df = df.dropna(subset=["c1", "c2"]).reset_index(drop=True)
    return df


def get_sample(inst, which="primary", spread="dollar"):
    """Return the analysis series for one instrument.

    which  : 'primary'   -> held-out last 60 % of rows (section 4)
             'screening' -> first 40 % (replication arm, section 9.5)
    spread : 'dollar' -> b = c2 - c1 ; 'log' -> log(c2/c1)  (robustness arm 9.8)

    The series is CENTRED by its own sample mean.  PnL, sd and every band decision are
    invariant to a constant shift; centring only conditions the O(1) prefix sums used by
    engine.fit_window_moment (verified: max |prefix - direct| < 1.3e-11 uncentred).
    """
    df = load_raw(inst)
    n = len(df)
    sn = int(round(SCREEN_FRAC * n))
    d = df.iloc[sn:] if which == "primary" else df.iloc[:sn]
    d = d.reset_index(drop=True)
    if spread == "dollar":
        b = (d["c2"] - d["c1"]).values.astype(float)
    else:
        b = np.log(d["c2"].values.astype(float) / d["c1"].values.astype(float))
    hand = d["is_handover"].astype(str).str.lower().eq("true").values
    return dict(inst=inst, x=b - b.mean(), raw=b, hand=hand,
                dates=pd.DatetimeIndex(d["date"]), c1=d["c1"].values.astype(float),
                n=len(b), n_screen=sn, n_total=n)


def anchors_for(n, Tmax=max(T_GRID), tau=TAU, step=STEP):
    return list(range(Tmax, n - tau + 1, step))


# ------------------------------------------------- extra estimators / backtests
def ar1_prefix(x, valid):
    """Prefix sums for an AR(1) fit that uses only pairs (t-1, t) with valid[t] True."""
    y0, y1 = x[:-1], x[1:]
    w = valid[1:].astype(float)
    z = np.zeros(1)
    cs = lambda v: np.concatenate([z, np.cumsum(v)])
    return dict(N=cs(w), S0=cs(w * y0), S1=cs(w * y1), Q0=cs(w * y0 * y0),
                Q1=cs(w * y1 * y1), SC=cs(w * y0 * y1))


def ar1_window(P, a, b):
    """Exact Gaussian AR(1) MLE on x[a:b] using only the valid pairs (handover dropped)."""
    lo, hi = a, b - 1                      # pair index j means (x[j], x[j+1])
    g = lambda k: P[k][hi] - P[k][lo]
    n = g("N")
    if n < 10:
        return np.nan, np.nan, np.nan, np.nan
    return _ar1(n, g("S0"), g("S1"), g("Q0"), g("Q1"), g("SC"))


def backtest_multi_forced(p, lower, upper, ctilde, handover):
    """Robustness arm 9.3: force-liquidate at the last settlement before each handover.

    Position is set flat on the day preceding every handover day (and hence pays the
    exit cost through the |dpos| accounting); it restarts from flat afterwards.  It always
    charges at least as much cost as the primary carry-and-zero rule (realised PnL on an
    individual window can still be higher, since it also exits some losing carries).
    Terminal position is still force-liquidated at the end of the evaluation window.
    """
    lower = np.asarray(lower, float)[:, None]
    upper = np.asarray(upper, float)[:, None]
    m, n = lower.size, p.size
    k = ctilde / 2.0
    row = np.broadcast_to(p, (m, n))
    sig = np.where(row >= upper, -1, np.where(row <= lower, 1, 0)).astype(np.int8)
    ar = np.arange(n)
    seg_start = np.maximum.accumulate(np.where(handover, ar, 0))
    seg_start[0] = 0
    last_nz = np.maximum.accumulate(np.where(sig != 0, ar[None, :], -1), axis=1)
    pos = np.where(last_nz >= seg_start[None, :],
                   np.take_along_axis(sig, np.maximum(last_nz, 0), axis=1), 0).astype(np.int8)
    seg_end = np.zeros(n, bool)                    # last day of each segment
    seg_end[:-1] = handover[1:]
    pos[:, seg_end] = 0                            # forced flat before every roll
    dp = np.diff(p).astype(float)
    gross = (pos[:, :-1] * dp[None, :]).sum(axis=1)
    dpos = np.diff(np.concatenate([np.zeros((m, 1), np.int8), pos], axis=1), axis=1)
    units = np.abs(dpos).sum(axis=1).astype(float) + np.abs(pos[:, -1])
    return gross - k * units


def run_grid_custom(x, anchors, T_grid, tau, ctilde, hand, estimator="moment",
                    handover_rule="carry", variants=("full", "mu", "s")):
    """run_grid with the two robustness-arm switches engine.run_grid does not carry.

    estimator     : 'moment' (primary) | 'ar1'  (exact AR(1) MLE, handover pairs dropped)
    handover_rule : 'carry'  (primary) | 'forced'
    With ('moment','carry') this is identical to engine.run_grid(..., fitter=fit_moment).
    """
    T_grid = np.asarray(T_grid, int)
    Tref = int(T_grid.max())
    if estimator == "moment":
        from engine import fit_window_moment
        P = prefix_moments(x)
        fw = lambda a, b: fit_window_moment(P, a, b)
    else:
        Q = ar1_prefix(x, ~hand)
        fw = lambda a, b: ar1_window(Q, a, b)
    out = {v: np.full((len(anchors), len(T_grid)), np.nan) for v in variants}
    for i, e in enumerate(anchors):
        kr, mr, sr, _ = fw(e - Tref, e)
        ev = x[e:e + tau]
        hv = hand[e:e + tau]
        est = [fw(e - T, e) for T in T_grid]
        for v in variants:
            los, his = [], []
            for (kt, mt, st, _) in est:
                s_use, m_use = (st, mt) if v == "full" else ((sr, mt) if v == "mu" else (st, mr))
                lo, hi, _ = band(s_use, m_use, ctilde)
                los.append(lo); his.append(hi)
            if handover_rule == "carry":
                pnl = backtest_multi(ev, los, his, ctilde, None, hv)
            else:
                pnl = backtest_multi_forced(ev, los, his, ctilde, hv)
            out[v][i] = pnl / tau
    return out


# ---------------------------------------------------------------- null builders
def permute_increments(x, hand, rng):
    """N2 placebo: rebuild x as x0 + cumsum(permute(dx)), STRATIFIED by handover status.

    Handover-day increments are permuted only among handover positions and non-handover
    increments only among non-handover positions, so the monthly jump structure (a
    nuisance) survives and only the temporal ordering (the signal) is destroyed.
    """
    d = np.diff(x)
    h = hand[1:]
    out = np.empty_like(d)
    for m in (h, ~h):
        idx = np.flatnonzero(m)
        out[idx] = d[rng.permutation(idx)]
    return np.concatenate([[x[0]], x[0] + np.cumsum(out)])


def ou_path(n, kappa, sigma, mu, rng):
    from scipy.signal import lfilter
    rho = np.exp(-kappa)
    sd = sigma * np.sqrt((1 - rho ** 2) / (2 * kappa))
    e = rng.normal(0.0, sd, n)
    e[0] = rng.normal(0.0, sigma / np.sqrt(2 * kappa))
    return mu + lfilter([1.0], [1.0, -rho], e)


# ------------------------------------------------------------------- statistics
def batch_t(vals, block, alpha=0.10):
    """N1 (frozen, section 8b): non-overlapping batch means + Student-t.

    vals: (n_anchors, n_T).  Returns (lo, hi, n_b) or None when n_b < 2.
    """
    n = vals.shape[0]
    nb = n // block
    if nb < 2:
        return None
    bm = vals[:nb * block].reshape(nb, block, vals.shape[1]).mean(axis=1)
    m = bm.mean(axis=0)
    se = bm.std(axis=0, ddof=1) / np.sqrt(nb)
    q = student_t.ppf(1 - alpha / 2, nb - 1)
    return m - q * se, m + q * se, nb


def batch_means(vals, block):
    n = vals.shape[0]
    nb = n // block
    if nb < 2:
        return None
    return vals[:nb * block].reshape(nb, block, vals.shape[1]).mean(axis=1)


def t_interval(v, alpha=0.10):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if v.size < 2:
        return np.nan, np.nan, int(v.size)
    q = student_t.ppf(1 - alpha / 2, v.size - 1)
    se = v.std(ddof=1) / np.sqrt(v.size)
    return float(v.mean() - q * se), float(v.mean() + q * se), int(v.size)


def holm(p):
    """Holm-Bonferroni adjusted p-values (monotone), same order as input."""
    p = np.asarray(p, float)
    m = p.size
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * p[i])
        adj[i] = min(run, 1.0)
    return adj


def curve_stats(rho_curve, T_grid=T_GRID):
    """P2a/P2b: OLS on (1, f(T)) for each functional form; a_hat from the 1/T fit."""
    out = {k: fit_curve(np.asarray(rho_curve, float), T_grid, k) for k in FORMS}
    return out


def a_pred_days(inst, mult=1.0, keff=None):
    """a_pred = A(c, kappa_eff * Delta) / kappa_eff, in trading days (Delta = 1 day)."""
    k = SCREEN[inst]["kappa_eff"] if keff is None else keff
    c = ctilde_of(inst, mult) / SCREEN[inst]["s"]
    A, share, psip, ast, Q = script_A(c, k)
    return dict(c=float(c), A=float(A), a_pred=float(A / k), a_star=float(ast),
                share_s_theory=float(share), kappa_eff=float(k),
                kappaT_star_10pct=float(A / 0.10),
                T_star_days_10pct=float(A / 0.10 / k),
                oracle_rho_per_day=float(k * np.sqrt(2 / np.pi) * np.exp(-ast * ast / 2)))
