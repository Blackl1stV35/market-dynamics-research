"""
Problem 19 applied bridge, crypto round, step 4: the historical DVOL backtest --
data assembly and the estimators.

WHAT IS REAL AND WHAT IS NOT (this distinction is load-bearing; see the note S6):
  REAL  the DVOL series (Deribit's own published 30-day implied-vol index, the
        exact BTC/ETH analogue of VIX), 2021-03-24 .. 2026-08-23;
  REAL  the BTC/ETH index level, hourly, from the funding-rate history;
  REAL  the perpetual carry (`interest_1h`), which is what makes the FORWARD
        F_{W,E} computable rather than assumed;
  NOT   any historical option smile.  Deribit publishes no historical option
        chain on a free endpoint, so nothing below reconstructs a historical
        risk-neutral MARGINAL.  Every test here is therefore a test of the
        theory's identity/ordering structure, not of a historical LP bound.
        (The hedge backtest in `run_crypto_hedge.py` says exactly which of its
        inputs are approximated.)

AND THE ONE CAVEAT THAT GOVERNS EVERYTHING BELOW:
  the CBOE/Deribit identity (C') is a statement under Q.  A historical average
  of realised outcomes estimates a P-expectation.  A measured gap between them
  is therefore a measurement of the variance risk premium, NOT a refutation of
  the theorem.  What IS a genuine test of the theory's structure is (i) the
  ORDERING statements, which are measure-free once means are matched, and
  (ii) the SIZE of the P/Q wedge, which is what tells you whether historical
  data could ever be substituted for an option surface in this machinery.
"""
import json
import os
from datetime import datetime, timedelta, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
TAU = 30.0 / 365.0          # the CBOE / DVOL day count


# ------------------------------------------------------------------ loading
def load_dvol(ccy):
    """{date_str: close} from the 12h DVOL candles, taking the 00:00 UTC candle's
    OPEN, i.e. the index level observable at the start of the UTC day."""
    with open(os.path.join(DATA, f"dvol_{ccy}_daily.json")) as f:
        d = json.load(f)
    out = {}
    for ts, o, h, l, c in d["data"]:
        t = datetime.fromtimestamp(ts / 1000, timezone.utc)
        if t.hour == 0:
            out[t.strftime("%Y-%m-%d")] = float(o)
    return out


def load_index(ccy):
    """{date_str: (index_close_of_that_day, carry_over_that_day)}"""
    with open(os.path.join(DATA, f"{ccy}_index_funding_daily.json")) as f:
        d = json.load(f)
    return {r[0]: (float(r[1]), float(r[2]), int(r[3])) for r in d["data"]}


def build_panel(ccy, horizon=30):
    """
    One row per UTC date W with a complete 30-day-ahead outcome.

      Y      = -(1/2) (DVOL_W/100)^2 * tau            the DVOL-implied log contract
      S_W    = index level at 00:00 of W  (= previous day's last hourly print)
      S_E    = index level at 00:00 of E = W + horizon days
      carry_ex_post  = sum of realised interest_1h over [W, E)
      carry_ex_ante  = the funding observed on day W, annualised over the window
      R_*    = ln( S_E / (S_W * exp(carry_*)) )       the forward-normalised return
    """
    dv = load_dvol(ccy)
    ix = load_index(ccy)
    dates = sorted(set(dv) & set(ix))
    ds = sorted(ix)
    pos = {d: i for i, d in enumerate(ds)}
    rows = []
    for d in dates:
        i = pos.get(d)
        if i is None or i == 0:
            continue
        j = i + horizon - 1              # so that S_E is the 00:00 print of W+h
        if j >= len(ds):
            continue
        S_W = ix[ds[i - 1]][0]
        S_E = ix[ds[j]][0]
        carry_post = float(sum(ix[ds[k]][1] for k in range(i, j + 1)))
        nh_W = ix[ds[i]][2]
        carry_ante = ix[ds[i]][1] / max(nh_W, 1) * 24.0 * horizon
        V = dv[d] / 100.0
        rows.append(dict(
            W=d, E=ds[j], S_W=S_W, S_E=S_E, dvol=dv[d],
            Y=-0.5 * V * V * (horizon / 365.0),
            R_post=float(np.log(S_E / (S_W * np.exp(carry_post)))),
            R_ante=float(np.log(S_E / (S_W * np.exp(carry_ante)))),
            R_zero=float(np.log(S_E / S_W)),
            carry_post=carry_post, carry_ante=carry_ante))
    return rows


# ------------------------------------------------------------------ estimators
def nw_se(x, lag):
    """Newey-West standard error of the sample mean of an overlapping series."""
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    g0 = float(e @ e) / n
    s = g0
    for L in range(1, lag + 1):
        gl = float(e[L:] @ e[:-L]) / n
        s += 2.0 * (1.0 - L / (lag + 1.0)) * gl
    return float(np.sqrt(max(s, 0.0) / n))


def nw_ols(y, X, lag):
    """OLS with Newey-West (Bartlett) covariance.  X includes its own intercept."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ (X.T @ y)
    u = y - X @ b
    S = (X * u[:, None]).T @ (X * u[:, None]) / n
    for L in range(1, lag + 1):
        A = (X[L:] * u[L:, None]).T @ (X[:-L] * u[:-L, None]) / n
        S += (1.0 - L / (lag + 1.0)) * (A + A.T)
    V = n * XtXi @ S @ XtXi
    return b, np.sqrt(np.diag(V))


def call_transform(x, a):
    """empirical E[(x - a)^+]"""
    x = np.asarray(x, float)
    return np.array([np.mean(np.maximum(x - ai, 0.0)) for ai in np.atleast_1d(a)])


def cx_compare(small, big, ngrid=401, match_means=True):
    """
    Is `small` <=_cx `big`?  Compares empirical call transforms on a common grid.
    With match_means, `big` is shifted to `small`'s mean first, which isolates the
    DISPERSION claim from any difference in means (under P the means differ by the
    variance risk premium; convex order is only defined for equal means).
    """
    s = np.asarray(small, float)
    b = np.asarray(big, float)
    if match_means:
        b = b - b.mean() + s.mean()
    lo = min(s.min(), b.min())
    hi = max(s.max(), b.max())
    a = np.linspace(lo, hi, ngrid)
    cs, cb = call_transform(s, a), call_transform(b, a)
    d = cb - cs                                  # must be >= 0 for small <=_cx big
    return dict(n_grid=ngrid, n_viol=int((d < -1e-15).sum()),
                worst=float(d.min()), worst_a=float(a[int(np.argmin(d))]),
                max_gap=float(d.max()),
                sd_small=float(s.std(ddof=1)), sd_big=float(b.std(ddof=1)),
                mean_small=float(s.mean()), mean_big=float(np.asarray(big).mean()),
                holds=bool((d >= -1e-15).all()))
