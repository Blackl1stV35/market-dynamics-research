"""
Regime designs a practitioner would use, the daily sufficient-statistic builder and the block bootstrap.

A design maps every 1-minute bar to a regime label in {0..R-1} or -1 (excluded).  All labels are functions of the
UTC clock or of PAST information only (see trailing_vol_labels), never of the bar's own return or flow.

  sessions3          UTC hour 0-8 Asia | 8-14 Europe | 14-24 US/late            (3 regimes)
  asia_vs_us2        UTC hour 0-8 Asia | 14-22 US                                 (2 regimes, the Rigobon S=2 case)
  weekend2           Mon-Fri UTC | Sat-Sun UTC                                    (2 regimes)
  trailvol3          terciles of the trailing 60-minute realised variance (bars t-60..t-1), tercile thresholds from the
                     previous 30 UTC days only, updated daily; first 30 days excluded  (3 regimes, past-only)
  trailvol_extremes2 bottom vs top tercile of the same variable (2 regimes)
  topofhour2         minute-of-hour 20-40 | minute-of-hour 0-2, all hours          (2 regimes, scheduled clock)
  funding2           minute 00 of hours other than 00/08/16 UTC | minute 00 of 00/08/16 UTC (Binance perp funding
                     settlement instants)                                          (2 regimes, scheduled event)
"""
import numpy as np

from rd_common import MS_DAY, daily_stats


def hour_min_dow(t):
    hour = ((t // 3_600_000) % 24).astype(np.int16)
    minute = ((t // 60_000) % 60).astype(np.int16)
    dow = (((t // MS_DAY) + 3) % 7).astype(np.int16)           # Monday = 0
    return hour, minute, dow


def trailing_vol_labels(t, y, valid, window=60, lookback_days=30, min_count=30):
    """Past-only trailing-volatility terciles.  Requires exactly 1440 rows per UTC day starting at 00:00 (checked in rd2).
    Returns (label3 in {0,1,2} or -1, rv) where rv is the trailing variance (NaN where undefined)."""
    n = len(t)
    assert n % 1440 == 0 and t[0] % MS_DAY == 0
    r2 = np.where(valid, y * y, 0.0)
    cs = np.concatenate([[0.0], np.cumsum(r2)])                 # cs[i] = sum of r2[:i]
    cv = np.concatenate([[0], np.cumsum(valid.astype(np.int64))])
    i = np.arange(n)
    lo = np.maximum(i - window, 0)
    s = cs[i] - cs[lo]                                          # bars lo..i-1  (strictly past)
    k = cv[i] - cv[lo]
    rv = np.full(n, np.nan)
    ok = (i >= window) & (k >= min_count)
    rv[ok] = s[ok] / k[ok]
    ndays = n // 1440
    R = rv.reshape(ndays, 1440)
    lab = np.full((ndays, 1440), -1, dtype=np.int8)
    thr = np.full((ndays, 2), np.nan)
    for d in range(lookback_days, ndays):
        past = R[d - lookback_days:d].ravel()
        past = past[np.isfinite(past)]
        q1, q2 = np.quantile(past, [1 / 3, 2 / 3])
        thr[d] = (q1, q2)
        cur = R[d]
        l = np.where(cur <= q1, 0, np.where(cur <= q2, 1, 2)).astype(np.int8)
        l[~np.isfinite(cur)] = -1
        lab[d] = l
    return lab.ravel(), rv, thr


def make_labels(t, y, valid):
    hour, minute, dow = hour_min_dow(t)
    n = len(t)
    L = {}
    a = np.full(n, -1, np.int8)
    a[hour < 8] = 0
    a[(hour >= 8) & (hour < 14)] = 1
    a[hour >= 14] = 2
    L["sessions3"] = (a, 3)
    a = np.full(n, -1, np.int8)
    a[hour < 8] = 0
    a[(hour >= 14) & (hour < 22)] = 1
    L["asia_vs_us2"] = (a, 2)
    a = np.zeros(n, np.int8)
    a[dow >= 5] = 1
    L["weekend2"] = (a, 2)
    lab3, rv, thr = trailing_vol_labels(t, y, valid)
    L["trailvol3"] = (lab3, 3)
    a = np.full(n, -1, np.int8)
    a[lab3 == 0] = 0
    a[lab3 == 2] = 1
    L["trailvol_extremes2"] = (a, 2)
    a = np.full(n, -1, np.int8)
    a[(minute >= 20) & (minute <= 40)] = 0
    a[minute <= 2] = 1
    L["topofhour2"] = (a, 2)
    a = np.full(n, -1, np.int8)
    a[(minute == 0) & ~np.isin(hour, (0, 8, 16))] = 0
    a[(minute == 0) & np.isin(hour, (0, 8, 16))] = 1
    L["funding2"] = (a, 2)
    return L, {"trailing_vol_first_valid_day_index": 30, "trailvol_thresholds_shape": list(thr.shape)}


DESIGN_NAMES = ("sessions3", "asia_vs_us2", "weekend2", "trailvol3", "trailvol_extremes2", "topofhour2", "funding2")


def year_days(t):
    """Return day index (0-based) for each row, the year of each day (array over days)."""
    day = (t // MS_DAY).astype(np.int64)
    d0 = day.min()
    day = day - d0
    nd = int(day.max()) + 1
    first_row = np.searchsorted(day, np.arange(nd))
    yr = (t[first_row].astype("datetime64[ms]").astype("datetime64[Y]").astype(int) + 1970)
    return day, nd, yr


def stats_for(label, nreg, day, nd, valid, y, x):
    m = valid & (label >= 0)
    return daily_stats(day[m], label[m].astype(np.int64), y[m], x[m], nreg, nd)


def block_sums(daily, day_mask, block_days=3):
    """daily: (nd, R, 6); select days in day_mask, then sum consecutive groups of `block_days` selected days."""
    sel = daily[day_mask]
    nsel = sel.shape[0]
    nb = int(np.ceil(nsel / block_days))
    bid = np.arange(nsel) // block_days
    out = np.zeros((nb,) + sel.shape[1:])
    np.add.at(out, bid, sel)
    return out


def boot_stats(blocks, B, rng):
    """blocks: (nb, R, 6) -> (B, R, 6) bootstrap sums (resample blocks with replacement)."""
    nb = blocks.shape[0]
    idx = rng.integers(0, nb, size=(B, nb))
    counts = np.zeros((B, nb))
    for b in range(B):
        counts[b] = np.bincount(idx[b], minlength=nb)
    return (counts @ blocks.reshape(nb, -1)).reshape((B,) + blocks.shape[1:])


def standardise(S, sy, sx):
    """rescale summed stats to y' = y/sy, x' = x/sx  (stats order n, Sy, Sx, Syy, Sxy, Sxx)."""
    T = S.copy()
    T[..., 1] = S[..., 1] / sy
    T[..., 2] = S[..., 2] / sx
    T[..., 3] = S[..., 3] / (sy * sy)
    T[..., 4] = S[..., 4] / (sy * sx)
    T[..., 5] = S[..., 5] / (sx * sx)
    return T
