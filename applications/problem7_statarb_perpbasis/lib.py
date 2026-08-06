"""Data layer + shared definitions for the perp-basis test of problem 7 / OP1.

Nothing here computes a PnL statistic on the held-out sample; the screening scripts
import it and slice to the screening subsample themselves.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "crypto_perpbasis"
RES = pathlib.Path(__file__).resolve().parent / "results"
RES.mkdir(exist_ok=True)

SCREEN_FRAC = 0.40           # chronologically first 40 % = screening subsample
HOURS_PER_YEAR = 24 * 365.25


def symbols() -> list[str]:
    man = json.loads((DATA / "manifest.json").read_text())
    return [c["symbol"] for c in man["chosen"]]


def _read_klines(path: pathlib.Path) -> dict[str, np.ndarray]:
    raw = np.genfromtxt(path, delimiter=",", names=True, dtype=None, encoding="utf-8")
    return {n: np.asarray(raw[n], float) for n in raw.dtype.names}


def load(sym: str) -> dict:
    """Aligned hourly panel for one symbol.

    Returns t (open_time_ms), F (perp close), S (spot close), x = ln F - ln S,
    plus the funding schedule (times and rates) and per-bar trade counts.
    Alignment is the INTERSECTION of the two legs' open_time_ms: a bar exists only
    if both venues printed it, so F and S are always the same wall-clock hour.
    """
    p = _read_klines(DATA / f"{sym}_perp_1h.csv")
    s = _read_klines(DATA / f"{sym}_spot_1h.csv")
    tp, ts = p["open_time_ms"], s["open_time_ms"]
    common, ip, is_ = np.intersect1d(tp, ts, return_indices=True)
    F = p["close"][ip]
    S = s["close"][is_]
    fr = np.genfromtxt(DATA / f"{sym}_funding.csv", delimiter=",", names=True,
                       dtype=None, encoding="utf-8")
    return dict(sym=sym, t=common, F=F, S=S, x=np.log(F) - np.log(S),
                n_trades_perp=p["n_trades"][ip], n_trades_spot=s["n_trades"][is_],
                perp_gap=(tp.size - common.size), spot_gap=(ts.size - common.size),
                f_t=np.asarray(fr["funding_time_ms"], float),
                f_r=np.asarray(fr["funding_rate"], float))


def split(n: int) -> tuple[slice, slice]:
    ns = int(SCREEN_FRAC * n)
    return slice(0, ns), slice(ns, n)


# ------------------------------------------------------------------ diagnostics
def kappa_h(x: np.ndarray, lags=(1, 2, 4, 8, 16, 24, 48, 96, 168)) -> dict:
    z = x - x.mean()
    v = np.dot(z, z) / z.size
    out = {}
    for h in lags:
        r = np.dot(z[:-h], z[h:]) / (z.size - h) / v
        out[h] = float(-np.log(r) / h) if r > 0 else float("nan")
    return out


def lrv_bartlett(z: np.ndarray, bw: int) -> float:
    n = z.size
    g0 = np.dot(z, z) / n
    tot = g0
    for h in range(1, bw + 1):
        w = 1.0 - h / (bw + 1.0)
        tot += 2.0 * w * np.dot(z[:-h], z[h:]) / n
    return float(tot)


def kappa_eff(x: np.ndarray, bw: int) -> float:
    """kappa such that Var(mu_hat) = 2 s^2 / (kappa T), T in BARS (Delta = 1 bar)."""
    z = x - x.mean()
    s2 = float(np.dot(z, z) / z.size)
    lrv = lrv_bartlett(z, bw)
    return 2.0 * s2 / lrv if lrv > 0 else float("nan")


def ols_t(y: np.ndarray, X: np.ndarray, bw: int = 24) -> tuple[np.ndarray, np.ndarray]:
    """OLS with HAC (Newey-West) standard errors.

    `bw` is in BARS and must be passed as 24 HOURS' worth of bars, not a constant
    24: the first 15-minute screen used the hourly default and the G2 t-statistics
    collapsed purely because the HAC window had shrunk from 24 h to 6 h.  Corrected
    and re-frozen 2026-08-06, before any held-out number existed.
    """
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    n, k = X.shape
    XtXi = np.linalg.pinv(X.T @ X)
    S = (X * r[:, None]).T @ (X * r[:, None])
    for h in range(1, bw + 1):
        w = 1.0 - h / (bw + 1.0)
        A = (X[h:] * r[h:, None]).T @ (X[:-h] * r[:-h, None])
        S += w * (A + A.T)
    V = XtXi @ S @ XtXi
    se = np.sqrt(np.maximum(np.diag(V), 0))
    return b, b / np.where(se > 0, se, np.nan)
