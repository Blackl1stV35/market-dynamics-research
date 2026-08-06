"""Data layer, design constants, nulls and statistics for the perp-basis execution
of the problem 7 / OP1 test.

Everything here follows `applications/problem7_statarb_perpbasis_preregistration.md`
(frozen at commit 198301a).  Nothing in this module chooses a threshold, a gate, a
frequency, an estimator or a cost tier: every such quantity is READ from the frozen
document's committed JSON artefacts (`results/screen15_results.json`,
`results/cost_model.json`, `results/panel2.json`, `results/matched_validation.json`,
`results/n4_twocomp.json`) rather than re-typed here.

The pre-registration's own §9.3 consequence is that the PRIMARY test is NOT RUN (a
one-instrument panel cannot produce a verdict).  What this module supports is the
single labelled-EXPLORATORY run on DOGEUSDT that §9.3 does prescribe, plus the
robustness arms of §10 and the attribution controls of §7.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np

# --------------------------------------------------------------------- paths
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
APP = REPO / "applications" / "problem7_statarb_perpbasis"
RES = APP / "results"
RES.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(APP))
sys.path.insert(0, str(REPO / "applications" / "problem7_statarb"))

# The 274 MB of raw klines are .gitignored and live in the MAIN checkout's data
# directory; a git worktree does not get them.  Resolve, in order: an explicit
# env var, this checkout, the main checkout.
_CANDS = [os.environ.get("P7PB_DATA"), REPO / "data" / "crypto_perpbasis",
          pathlib.Path("D:/market-dynamics-research/data/crypto_perpbasis")]
DATA = next(pathlib.Path(p) for p in _CANDS
            if p and (pathlib.Path(p) / "manifest.json").exists()
            and list(pathlib.Path(p).glob("*_15m.csv")))
CACHE = DATA / "_cache"
CACHE.mkdir(exist_ok=True)

import pb_engine as PB                                             # noqa: E402
from engine import D, a_star, oracle_rate, script_A                # noqa: E402,F401

# ------------------------------------------------------- frozen design (§2,§6)
SYMBOL = "DOGEUSDT"
SCREEN_FRAC = 0.40
BARS_PER_HOUR = {"5m": 12, "15m": 4, "1h": 1}
# §6: T grid in bars at 15 min = 7,14,28,56,112,182,273,365 days
T_GRID = [672, 1344, 2688, 5376, 10752, 17472, 26208, 35040]
TAU = 17280                       # 180 days at 15 min
STEP = 672                        # anchor step = 7 days
T_DAYS = [t / 96 for t in T_GRID]
CTILDE_T2 = 2 * (0.00100 * 0.75 + 0.00020 * 0.90)       # 18.60 bp, maker + BNB
SEED = 20260807                   # §11: "the exploratory real run will use 20260807"
N2_REPS, N3_REPS, N4_REPS = 999, 999, 200
P4_IDX = 3                        # T = 5376 bars; index 3 of the grid, as in V4


def bars_per_hour(freq):
    return BARS_PER_HOUR[freq]


def scale(freq):
    """Multiplier taking an hourly quantity to `freq` bars."""
    return BARS_PER_HOUR[freq]


def design(freq="15m"):
    """The frozen 15-minute design, expressed in bars of `freq` (same calendar)."""
    m = BARS_PER_HOUR[freq] / BARS_PER_HOUR["15m"]
    return dict(T_grid=[int(round(t * m)) for t in T_GRID],
                tau=int(round(TAU * m)), step=int(round(STEP * m)))


# --------------------------------------------------------------------- data
_COLS = ("open_time_ms", "open", "high", "low", "close", "volume",
         "close_time_ms", "quote_volume", "n_trades")


def _read_klines(path: pathlib.Path):
    """Fast CSV read with a .npy cache (np.genfromtxt on 18 MB takes ~60 s).

    Only `open_time_ms` and `close` are retained: this runs in 4-10 worker
    processes on a 7 GB machine and the other seven columns are never used."""
    cf = CACHE / (path.stem + "_tc.npy")
    if cf.exists() and cf.stat().st_mtime >= path.stat().st_mtime:
        a = np.load(cf)
    else:
        a = np.loadtxt(path, delimiter=",", skiprows=1,
                       usecols=(_COLS.index("open_time_ms"), _COLS.index("close")))
        np.save(cf, a)
    return {"open_time_ms": a[:, 0], "close": a[:, 1]}


def load(sym=SYMBOL, freq="15m"):
    """Aligned panel: bars exist only where BOTH books printed the same open_time."""
    p = _read_klines(DATA / f"{sym}_perp_{freq}.csv")
    s = _read_klines(DATA / f"{sym}_spot_{freq}.csv")
    common, ip, is_ = np.intersect1d(p["open_time_ms"], s["open_time_ms"],
                                     return_indices=True)
    F, S = p["close"][ip], s["close"][is_]
    fr = np.loadtxt(DATA / f"{sym}_funding.csv", delimiter=",", skiprows=1,
                    usecols=(0, 2))
    return dict(sym=sym, freq=freq, t=common, F=F, S=S,
                x=np.log(F) - np.log(S),
                perp_gap=int(p["open_time_ms"].size - common.size),
                spot_gap=int(s["open_time_ms"].size - common.size),
                f_t=fr[:, 0], f_r=fr[:, 1])


def split(n):
    ns = int(SCREEN_FRAC * n)
    return slice(0, ns), slice(ns, n)


def sample(d, which="heldout"):
    """The evaluation array: x, the EXACT traded stream u, the modelled stream dx,
    and the funding stamps mapped onto bar indices of this sample."""
    sc, ho = split(d["x"].size)
    sl = ho if which == "heldout" else sc
    x = d["x"][sl].copy()
    F, S = d["F"][sl], d["S"][sl]
    u = PB.book_return(F, S)                    # length len(x)-1, exact book P&L
    dx = np.diff(x)
    t = d["t"][sl]
    fi = np.searchsorted(t, d["f_t"])           # bar index at/after each stamp
    ok = (d["f_t"] >= t[0]) & (d["f_t"] <= t[-1])
    return dict(x=x, u=u, dx=dx, t=t, f_idx=fi[ok].astype(int), f_rate=d["f_r"][ok],
                which=which, n=x.size)


def anchors(n, T_grid=None, tau=TAU, step=STEP):
    T_grid = T_grid or T_GRID
    return np.arange(max(T_grid), n - tau + 1, step)


# ------------------------------------------------ frozen screening constants
def frozen(sym=SYMBOL):
    """Screening constants, read (never re-typed) from the committed JSON."""
    s15 = {r["symbol"]: r for r in
           json.loads((RES / "screen15_results.json").read_text())}[sym]
    cm = json.loads((RES / "cost_model.json").read_text())
    pan = json.loads((RES / "panel2.json").read_text())
    row = {z["symbol"]: z for z in pan["rows"] if not z.get("bad")}[sym]
    mv = json.loads((RES / "matched_validation.json").read_text())["per_symbol"][sym]
    tc = json.loads((RES / "n4_twocomp.json").read_text())["per_symbol"][sym]
    return dict(screen15=s15, cost=cm["ctilde"][sym], cost_detail=cm["per_symbol"][sym],
                hourly_row=row, matched_hourly=mv, twocomp_hourly=tc)


def cost_arms(fz):
    """§10 arm 5.  The primary tier is T2 (the frozen branch rule fell to it), so the
    multiplicative arms are multiples of the PRIMARY; the measured T1 taker tier and
    the `quoted_today` tier are absolute alternatives from the committed cost model."""
    c = fz["cost"]
    return {"T2_primary": CTILDE_T2, "T2_x0.5": 0.5 * CTILDE_T2,
            "T2_x2": 2 * CTILDE_T2, "T2_x4": 4 * CTILDE_T2,
            "T1_taker_measured": c["primary"], "quoted_today": c["quoted_today"]}


# ---------------------------------------------------------------- read-outs
def net(g, v="full", with_carry=False, stream="price_pnl"):
    d = g[v]
    r = d[stream] - d["cost"]
    return r + d["carry_pnl"] if with_carry else r


def rho(g, s_screen, **kw):
    """rho_hat(T): per-anchor net rate per bar, in units of the SCREENING sd."""
    return net(g, **kw) / s_screen


def run_case(smp, ctilde, T_grid=None, tau=TAU, step=STEP, lag=1, fitter="moment",
             variants=("full", "mu", "s"), with_funding=False, borrow=0.0,
             anc=None):
    T_grid = T_grid or T_GRID
    if anc is None:
        anc = anchors(smp["n"], T_grid, tau, step)
    fi, fr = (smp["f_idx"], smp["f_rate"]) if with_funding else (None, None)
    return PB.run_grid(smp["x"], smp["u"], anc, T_grid, tau, ctilde, dx=smp["dx"],
                       f_idx=fi, f_rate=fr, borrow_rate_per_bar=borrow, lag=lag,
                       fitter=fitter, variants=variants), anc


# -------------------------------------------------------------------- nulls
def batches(n_anchors, n_b):
    """np.array_split: contiguous, near-equal, and uses EVERY anchor.  The first
    applied test's REFUTING verdict was an artifact of a floor-division batching
    that silently discarded the most recent third of one instrument's anchors."""
    return np.array_split(np.arange(n_anchors), n_b)


def batch_t_interval(R, n_b=2, alpha=0.10):
    """N1: non-overlapping batch-means Student-t, `mean +- t sd/sqrt(n_b)`."""
    from scipy.stats import t as tdist
    bm = np.array([R[b].mean(axis=0) for b in batches(R.shape[0], n_b)])
    m, sd = bm.mean(axis=0), bm.std(axis=0, ddof=1)
    h = tdist.ppf(1 - alpha / 2, n_b - 1) * sd / np.sqrt(n_b)
    return m, m - h, m + h


def permute_increments(smp, rng):
    """N2: rebuild x from a permutation of its increments, applying the SAME
    permutation to the traded stream u, so the marginal increment law and the
    u-dx relationship survive and only the temporal ordering is destroyed."""
    k = rng.permutation(smp["dx"].size)
    dxp = smp["dx"][k]
    up = smp["u"][k]
    xp = np.concatenate([[smp["x"][0]], smp["x"][0] + np.cumsum(dxp)])
    return dict(x=xp, u=up, dx=dxp, t=smp["t"], f_idx=smp["f_idx"],
                f_rate=smp["f_rate"], which=smp["which"] + "_perm", n=xp.size)


def ou_sample(n, kappa, mu, s, rng, template):
    x = PB.ou_path(n, kappa, mu, s, rng)
    dx = np.diff(x)
    return dict(x=x, u=dx, dx=dx, t=template["t"], f_idx=np.array([], int),
                f_rate=np.array([]), which="N3", n=n)


def two_comp_sample(n, wf, kf, ks, mu, s, rng, template):
    x = mu + s * (np.sqrt(wf) * PB.ou_path(n, kf, 0.0, 1.0, rng)
                  + np.sqrt(1 - wf) * PB.ou_path(n, ks, 0.0, 1.0, rng))
    dx = np.diff(x)
    return dict(x=x, u=dx, dx=dx, t=template["t"], f_idx=np.array([], int),
                f_rate=np.array([]), which="N4a", n=n)


def ou_noise_sample(n, kappa, q, mu, s, rng, template):
    """N4b: OU + iid noise, re-specified (correction (b) of the pre-registration's
    §8) so that the TOTAL sd is s, not s*sqrt(1+q^2)."""
    z = (PB.ou_path(n, kappa, 0.0, 1.0, rng) + q * rng.standard_normal(n))
    x = mu + s * z / np.sqrt(1.0 + q * q)
    dx = np.diff(x)
    return dict(x=x, u=dx, dx=dx, t=template["t"], f_idx=np.array([], int),
                f_rate=np.array([]), which="N4b", n=n)


# ---------------------------------------------------------------- statistics
def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = p.size
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(o):
        run = max(run, (m - i) * p[j])
        adj[j] = min(run, 1.0)
    return adj


def curve_stats(R, T_grid=None):
    T_grid = T_grid or T_GRID
    out = {f: PB.fit_curve(R, T_grid, f) for f in PB.FORMS}
    out["sse_winner"] = min(PB.FORMS, key=lambda f: out[f]["sse"])
    return out


def kappa_h(x, lags=(1, 2, 4, 8, 16, 32, 64, 96, 192, 384, 672)):
    z = x - x.mean()
    v = float(z @ z / z.size)
    out = {}
    for h in lags:
        r = float(z[:-h] @ z[h:] / (z.size - h) / v)
        out[h] = float(-np.log(r) / h) if r > 0 else float("nan")
    return out


def lrv_bartlett(z, bw):
    n = z.size
    tot = float(z @ z) / n
    for h in range(1, bw + 1):
        tot += 2.0 * (1.0 - h / (bw + 1.0)) * float(z[:-h] @ z[h:]) / n
    return tot


def kappa_eff(x, bw):
    z = x - x.mean()
    s2 = float(z @ z / z.size)
    lrv = lrv_bartlett(z, bw)
    return 2.0 * s2 / lrv if lrv > 0 else float("nan")


def ols_t(y, X, bw):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    XtXi = np.linalg.pinv(X.T @ X)
    S = (X * r[:, None]).T @ (X * r[:, None])
    for h in range(1, bw + 1):
        w = 1.0 - h / (bw + 1.0)
        A = (X[h:] * r[h:, None]).T @ (X[:-h] * r[:-h, None])
        S += w * (A + A.T)
    V = XtXi @ S @ XtXi
    se = np.sqrt(np.maximum(np.diag(V), 0))
    return b, b / np.where(se > 0, se, np.nan)


def oracle_rho(kappa, s, ctilde):
    """Oracle rate Pi~*(ctilde) per bar, expressed in rho units (sd per bar)."""
    return oracle_rate(kappa, s * np.sqrt(2 * kappa), ctilde) / s
