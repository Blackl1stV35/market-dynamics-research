"""Layer 1 (reduced-form): operationalizing the BH ergodic/transient boundary.

Theory link (notes/problem3_stochastic_brock_hommes/attempt1.md, Model D):
    x_{t+1} = A_{t+1} x_t + eps,   A_{t+1} = (g/R) * n_{2,t+1} in (0, g/R).
The ergodic/transient dichotomy is g < R^2 vs g > R^2, i.e. sup_t A = g/R < R.
Since n_2 <= 1, an OBSERVED local autoregressive root of the deviation process
above R is a *sufficient* condition (within the model) for g > R^2 — the
transient regime. At daily frequency R ~= 1.0001-1.0003, so the boundary is
empirically the explosive-root boundary "root > 1(+2r)".

Two estimators, both on daily close (UTC):

(1a) Rolling AR(1) on the deviation from a causal EWMA fundamental proxy:
     F_t = lam*F_{t-1} + (1-lam)*p_t (half-life H days), x_t = p_t - F_{t-1}.
     Under a pure random-walk null this gives x_{t+1} = lam*x_t + r_{t+1}
     exactly, so the mechanical null slope is lam = 2^(-1/H) < 1, NOT 1:
     measured slope > 1 cannot be produced by the filter alone.

(2b) PSY-style BSADF (backward sup ADF, Phillips-Shi-Yu 2015) on raw log
     price: BSADF_t = sup over window starts s of the right-tailed ADF t-stat
     over [s, t], min window w_min. Critical values by Monte Carlo under an
     IID-bootstrap random-walk null (increments resampled from the asset's own
     demeaned daily returns + its mean, preserving fat tails, killing
     autocorrelation). This avoids the fundamental-proxy choice entirely.

Outputs -> applications/crypto_regime/results/:
    layer1_{asset}.csv      per-day: bsadf, cv95, cv99, roll_ar, roll_ar_se
    layer1_episodes.json    explosive episodes (start, end, peak stat) + config
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto"
RES = HERE / "results"
RES.mkdir(exist_ok=True)

W_MIN = 90          # minimal ADF window (days)
AR_WIN = 90         # rolling AR(1) window
EWMA_HALFLIFE = 365 # fundamental-proxy half-life (days)
N_MC = 200          # Monte Carlo replications for BSADF critical values
MIN_EPISODE = 5     # min consecutive days above cv95 to count as an episode
SEED = 20260802


def load_close(asset: str) -> pd.Series:
    df = pd.read_csv(DATA / f"{asset}_1d.csv", parse_dates=["date"])
    df = df.drop_duplicates("date").set_index("date").sort_index()
    return df["close"].astype(float)


def load_daily_R() -> pd.Series:
    """Daily gross reference return R_t from 3M T-bill (fwd-filled)."""
    y = pd.read_csv(DATA / "dgs3mo.csv", parse_dates=["date"]).set_index("date")
    daily = y["yield_pct"].resample("D").ffill().ffill() / 100.0
    return (1.0 + daily) ** (1.0 / 365.0)


# ---------------------------------------------------------------- BSADF ----

def bsadf_sequence(y: np.ndarray, w_min: int = W_MIN) -> np.ndarray:
    """BSADF_t = sup_{s <= t-w_min} ADF-tstat over [s, t] (lag order 0).

    ADF regression: dy_i = alpha + delta*y_{i-1} + e_i, i in (s, t].
    Right-tailed t-stat of delta. Computed for all s at once per t via
    prefix sums. Returns array of len(y) with NaN before w_min.
    """
    T = len(y)
    dy = np.diff(y)                      # dy[i] = y[i+1]-y[i], i=0..T-2
    x = y[:-1]                           # regressor y_{i-1}
    # prefix sums, index k = number of leading obs included
    c1 = np.concatenate(([0.0], np.cumsum(np.ones(T - 1))))
    cx = np.concatenate(([0.0], np.cumsum(x)))
    cxx = np.concatenate(([0.0], np.cumsum(x * x)))
    cd = np.concatenate(([0.0], np.cumsum(dy)))
    cxd = np.concatenate(([0.0], np.cumsum(x * dy)))
    cdd = np.concatenate(([0.0], np.cumsum(dy * dy)))

    out = np.full(T, np.nan)
    for t in range(w_min, T):
        # windows [s, t] use obs pairs indices s..t-1 in (x, dy)
        s = np.arange(0, t - w_min + 2)  # s..t-1 has >= w_min-1 >= 60 pairs
        n = c1[t] - c1[s]
        sx = cx[t] - cx[s]
        sxx = cxx[t] - cxx[s]
        sd = cd[t] - cd[s]
        sxd = cxd[t] - cxd[s]
        sdd = cdd[t] - cdd[s]
        sxx_c = sxx - sx * sx / n
        sxy_c = sxd - sx * sd / n
        syy_c = sdd - sd * sd / n
        with np.errstate(divide="ignore", invalid="ignore"):
            delta = sxy_c / sxx_c
            rss = syy_c - delta * sxy_c
            s2 = rss / (n - 2)
            tstat = delta / np.sqrt(s2 / sxx_c)
        out[t] = np.nanmax(tstat)
    return out


def mc_critical_values(returns: np.ndarray, T: int, w_min: int, n_mc: int,
                       rng: np.random.Generator) -> dict:
    """Null: RW whose increments are IID draws from the observed daily
    returns (demeaned) plus the observed mean — fat tails preserved,
    serial dependence destroyed. Returns pointwise cv95/cv99 arrays and
    the GSADF (max over t) null quantiles."""
    mu = returns.mean()
    pool = returns - mu
    stats = np.full((n_mc, T), np.nan)
    for k in range(n_mc):
        inc = mu + rng.choice(pool, size=T - 1, replace=True)
        y = np.concatenate(([0.0], np.cumsum(inc)))
        stats[k] = bsadf_sequence(y, w_min)
    cv95 = np.nanquantile(stats, 0.95, axis=0)
    cv99 = np.nanquantile(stats, 0.99, axis=0)
    gsadf_null = np.nanmax(stats, axis=1)
    return {"cv95": cv95, "cv99": cv99,
            "gsadf_null_q95": float(np.quantile(gsadf_null, 0.95)),
            "gsadf_null_q99": float(np.quantile(gsadf_null, 0.99))}


# ------------------------------------------------------- rolling AR(1) ----

def rolling_ar1(p: np.ndarray, halflife: int, win: int):
    """AR(1) slope (no intercept: model's deviation is zero-mean around the
    fundamental) of x_t = p_t - F_{t-1}, F = causal EWMA(halflife)."""
    lam = 0.5 ** (1.0 / halflife)
    F = np.empty_like(p)
    F[0] = p[0]
    for i in range(1, len(p)):
        F[i] = lam * F[i - 1] + (1 - lam) * p[i]
    x = np.empty_like(p)
    x[0] = 0.0
    x[1:] = p[1:] - F[:-1]

    T = len(p)
    a = np.full(T, np.nan)
    se = np.full(T, np.nan)
    xx = x[:-1] * x[:-1]
    xy = x[:-1] * x[1:]
    cxx = np.concatenate(([0.0], np.cumsum(xx)))
    cxy = np.concatenate(([0.0], np.cumsum(xy)))
    cyy = np.concatenate(([0.0], np.cumsum(x[1:] * x[1:])))
    for t in range(win, T):
        sxx = cxx[t] - cxx[t - win]
        sxy = cxy[t] - cxy[t - win]
        syy = cyy[t] - cyy[t - win]
        if sxx <= 0:
            continue
        ah = sxy / sxx
        rss = syy - ah * sxy
        s2 = max(rss, 0.0) / (win - 1)
        a[t] = ah
        se[t] = np.sqrt(s2 / sxx)
    return a, se, lam, x


# ------------------------------------------------------------- episodes ----

def episodes_from(dates, stat, cv, min_len: int):
    above = (stat > cv) & ~np.isnan(stat) & ~np.isnan(cv)
    eps = []
    i = 0
    T = len(above)
    while i < T:
        if above[i]:
            j = i
            while j + 1 < T and above[j + 1]:
                j += 1
            if j - i + 1 >= min_len:
                k = i + int(np.nanargmax(stat[i:j + 1]))
                eps.append({"start": str(dates[i].date()),
                            "end": str(dates[j].date()),
                            "days": int(j - i + 1),
                            "peak_stat": round(float(stat[k]), 3),
                            "peak_date": str(dates[k].date())})
            i = j + 1
        else:
            i += 1
    return eps


def main():
    rng = np.random.default_rng(SEED)
    all_eps = {}
    for asset in ("btc", "eth"):
        close = load_close(asset)
        p = np.log(close.values)
        dates = close.index
        r = np.diff(p)

        print(f"[{asset}] T={len(p)}  {dates[0].date()}..{dates[-1].date()}")
        bs = bsadf_sequence(p)
        cvs = mc_critical_values(r, len(p), W_MIN, N_MC, rng)
        a, se_a, lam, x = rolling_ar1(p, EWMA_HALFLIFE, AR_WIN)

        Rt = load_daily_R().reindex(dates).ffill().bfill().values

        df = pd.DataFrame({
            "date": dates, "close": close.values,
            "log_dev_ewma": x,
            "bsadf": bs, "cv95": cvs["cv95"], "cv99": cvs["cv99"],
            "roll_ar": a, "roll_ar_se": se_a,
            "R_daily": Rt, "R_sq": Rt ** 2,
        })
        df.to_csv(RES / f"layer1_{asset}.csv", index=False)

        eps95 = episodes_from(dates, bs, cvs["cv95"], MIN_EPISODE)
        eps99 = episodes_from(dates, bs, cvs["cv99"], MIN_EPISODE)
        # supplementary: days where the rolling AR root itself exceeds R
        ar_expl = episodes_from(dates, a, Rt + 0.0 * a, MIN_EPISODE)
        gsadf = float(np.nanmax(bs))
        all_eps[asset] = {
            "config": {"w_min": W_MIN, "ar_win": AR_WIN,
                       "ewma_halflife": EWMA_HALFLIFE, "n_mc": N_MC,
                       "min_episode_days": MIN_EPISODE,
                       "mechanical_null_slope_lam": round(lam, 6)},
            "gsadf": round(gsadf, 3),
            "gsadf_null_q95": round(cvs["gsadf_null_q95"], 3),
            "gsadf_null_q99": round(cvs["gsadf_null_q99"], 3),
            "episodes_cv95": eps95,
            "episodes_cv99": eps99,
            "episodes_rollAR_gt_R": ar_expl,
        }
        print(f"  GSADF={gsadf:.2f} vs null q95={cvs['gsadf_null_q95']:.2f} "
              f"q99={cvs['gsadf_null_q99']:.2f}; "
              f"{len(eps95)} episodes at cv95, {len(eps99)} at cv99, "
              f"{len(ar_expl)} rolling-AR>R episodes")

    with (RES / "layer1_episodes.json").open("w") as f:
        json.dump(all_eps, f, indent=1)
    print("wrote", RES / "layer1_episodes.json")


if __name__ == "__main__":
    main()
