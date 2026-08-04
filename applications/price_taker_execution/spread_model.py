r"""
The time-varying execution-cost model.

    s(sym, t) = L(sym, month(t)) * Phi(sym, ny_bucket(t))

  L    calendar-month spread LEVEL, from the full-window monthly hourly-candle files
       (`data/price_taker/hourly/{SYM}_{SIDE}_h1.npz`), bias-corrected by k(sym)
       because an hourly candle's close samples only the :59 minute of each hour.
  Phi  intraday SHAPE in America/New_York local time, 5-minute buckets (288/day),
       estimated from the stratified M1 BID+ASK day sample
       (`data/price_taker/m1_sample/raw/*.npy`), day-normalised before pooling so
       that the 2020->2026 level drift cannot contaminate the shape, hence mean 1.

Both inputs are real measured Dukascopy quotes; nothing here is an assumed constant.

Also provides `commission_series()` implementing the pre-registered T1 commission.
"""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

DATA = Path(__file__).resolve().parents[2] / "data" / "price_taker"
NY = ZoneInfo("America/New_York")
DIV = 1000.0
BUCKET_MIN = 5
NB = 1440 // BUCKET_MIN

# every 4th sample day is held out of the shape fit and used only for validation
HOLDOUT_STRIDE = 4


# ---------------------------------------------------------------- NY clock ---
def ny_offset_minutes(day_ordinals):
    """UTC->NY offset in minutes for each proleptic-Gregorian day ordinal."""
    out = np.empty(len(day_ordinals), dtype=np.int32)
    cache = {}
    for i, o in enumerate(day_ordinals):
        o = int(o)
        if o not in cache:
            d = date.fromordinal(o)
            dt = datetime(d.year, d.month, d.day, 12, tzinfo=timezone.utc)
            cache[o] = int(dt.astimezone(NY).utcoffset().total_seconds() // 60)
        out[i] = cache[o]
    return out


def ny_bucket(keys):
    """minute_key (UTC) -> NY 5-minute-of-day bucket index in [0, 288)."""
    keys = np.asarray(keys, dtype=np.int64)
    day = keys // 1440
    mod = keys % 1440
    off = ny_offset_minutes(np.unique(day))
    lut = {int(d): int(o) for d, o in zip(np.unique(day), off)}
    offs = np.array([lut[int(d)] for d in day], dtype=np.int64)
    return (((mod + offs) % 1440) // BUCKET_MIN).astype(np.int32)


def ny_hour(keys):
    return (ny_bucket(keys) * BUCKET_MIN) // 60


# ------------------------------------------------------------- M1 sample -----
def load_m1_sample(sym):
    """-> dict day_iso -> (key, bid_c, ask_c, bid_h, bid_l, ask_h, ask_l) arrays."""
    raw = DATA / "m1_sample" / "raw"
    out = {}
    for p in sorted(raw.glob(f"{sym}_BID_*.npy")):
        d = p.stem.split("_")[-1]
        q = raw / f"{sym}_ASK_{d}.npy"
        if not q.exists():
            continue
        b = np.load(p)
        a = np.load(q)
        if b.size == 0 or a.size == 0:
            continue
        # columns: key, OPEN, CLOSE, LOW, HIGH
        kb, ka = b[:, 0], a[:, 0]
        common, ib, ia = np.intersect1d(kb, ka, return_indices=True)
        if len(common) < 60:
            continue
        out[d] = {"key": common,
                  "bid_c": b[ib, 2] / DIV, "ask_c": a[ia, 2] / DIV,
                  "bid_l": b[ib, 3] / DIV, "bid_h": b[ib, 4] / DIV,
                  "ask_l": a[ia, 3] / DIV, "ask_h": a[ia, 4] / DIV}
    return out


def fit_shape_from_hourly(hk, hs):
    """Fallback shape: NY-hour profile from the full-window hourly files, day-normalised.
    Coarser than the M1 shape and it misplaces the rollover spike (an hourly candle
    closes at :59, and the 17:00-NY widening straddles the hour boundary), so it is
    used only when a symbol has too few M1 sample days."""
    day = hk // 1440
    h = ny_hour(hk)
    num = np.zeros(24); cnt = np.zeros(24)
    for d in np.unique(day):
        m = day == d
        if m.sum() < 12:
            continue
        dm = hs[m].mean()
        if dm <= 0:
            continue
        np.add.at(num, h[m], hs[m] / dm)
        np.add.at(cnt, h[m], 1.0)
    ph = np.where(cnt > 0, num / np.maximum(cnt, 1), 1.0)
    phi = np.repeat(ph, 60 // BUCKET_MIN)
    return phi / phi.mean()


def fit_shape(sample, holdout_stride=HOLDOUT_STRIDE):
    """Mean-1 NY-bucket shape from day-normalised per-minute spreads."""
    days = sorted(sample)
    fit_days = [d for i, d in enumerate(days) if i % holdout_stride != 0]
    hold_days = [d for i, d in enumerate(days) if i % holdout_stride == 0]
    num = np.zeros(NB)
    cnt = np.zeros(NB)
    for d in fit_days:
        s = sample[d]
        spr = s["ask_c"] - s["bid_c"]
        good = spr > 0
        if good.sum() < 60:
            continue
        dm = spr[good].mean()
        if dm <= 0:
            continue
        b = ny_bucket(s["key"][good])
        np.add.at(num, b, spr[good] / dm)
        np.add.at(cnt, b, 1.0)
    phi = np.where(cnt > 0, num / np.maximum(cnt, 1), np.nan)
    # fill empty buckets (weekend edges) by nearest neighbour, then renormalise
    idx = np.arange(NB)
    ok = ~np.isnan(phi)
    phi = np.interp(idx, idx[ok], phi[ok], period=NB) if ok.sum() < NB else phi
    phi = phi / np.nanmean(phi)
    return phi, fit_days, hold_days


# ------------------------------------------------------------ hourly level ---
def load_hourly_spread(sym):
    """-> (hour_key int64, spread float) from the monthly hourly candle files."""
    hb = DATA / "hourly" / f"{sym}_BID_h1.npz"
    ha = DATA / "hourly" / f"{sym}_ASK_h1.npz"
    if not (hb.exists() and ha.exists()):
        return None, None
    b = np.load(hb)
    a = np.load(ha)
    common, ib, ia = np.intersect1d(b["key"], a["key"], return_indices=True)
    spr = (a["c"][ia].astype(np.float64) - b["c"][ib].astype(np.float64)) / DIV
    good = spr > 0
    return common[good], spr[good]


def fit_level(sym, sample, fit_days):
    """-> (month_index dict (y,m)->level, k_bias, diagnostics)."""
    hk, hs = load_hourly_spread(sym)
    if hk is None:
        return None, None, {"error": "no hourly files"}
    # k = (M1 whole-day MEAN spread) / (hour-close MEDIAN spread) on the same days.
    # The median is used on the hourly side because exactly one of the 24 hour-closes
    # lands on the rollover peak, giving that minute 1/24 weight instead of ~1/1440
    # and inflating the hourly mean several-fold; the median is immune to it.
    ratios = []
    hday = hk // 1440
    for d in fit_days:
        s = sample[d]
        spr = s["ask_c"] - s["bid_c"]
        spr = spr[spr > 0]
        if len(spr) < 60:
            continue
        o = date.fromisoformat(d).toordinal()
        m = hday == o
        if m.sum() < 12:
            continue
        ratios.append(float(spr.mean()) / float(np.median(hs[m])))
    k = float(np.median(ratios)) if ratios else 1.0
    months = {}
    ym = np.array([(date.fromordinal(int(o)).year, date.fromordinal(int(o)).month)
                   for o in np.unique(hday)])
    lut = {int(o): (date.fromordinal(int(o)).year, date.fromordinal(int(o)).month)
           for o in np.unique(hday)}
    keys_ym = np.array([lut[int(o)] for o in hday])
    for (y, m) in {tuple(x) for x in ym}:
        sel = (keys_ym[:, 0] == y) & (keys_ym[:, 1] == m)
        if sel.sum() >= 24:
            months[(int(y), int(m))] = float(np.median(hs[sel])) * k
    return months, k, {"k_bias": k, "n_ratio_days": len(ratios),
                       "n_months": len(months),
                       "hourly_bars": int(len(hk))}


# ---------------------------------------------------------------- model ------
class SpreadModel:
    def __init__(self, sym):
        self.sym = sym
        self.sample = load_m1_sample(sym)
        self.phi, self.fit_days, self.hold_days = fit_shape(self.sample)
        self.shape_source = "m1_sample"
        self.months, self.k, self.level_diag = fit_level(sym, self.sample, self.fit_days)
        if len(self.fit_days) < 8:
            hk, hs = load_hourly_spread(sym)
            if hk is not None:
                self.phi = fit_shape_from_hourly(hk, hs)
                self.shape_source = "hourly_fallback"
        if self.months:
            self._ms = sorted(self.months)
            self._mv = np.array([self.months[m] for m in self._ms])
            self._mi = np.array([y * 12 + m for y, m in self._ms])
        else:
            self._ms, self._mv, self._mi = [], np.array([]), np.array([])

    def level_at(self, month_idx):
        """nearest available month (months are contiguous in practice)."""
        if len(self._mi) == 0:
            return np.full(len(month_idx), np.nan)
        j = np.searchsorted(self._mi, month_idx)
        j = np.clip(j, 0, len(self._mi) - 1)
        jm = np.clip(j - 1, 0, len(self._mi) - 1)
        pick = np.where(np.abs(self._mi[j] - month_idx) <= np.abs(self._mi[jm] - month_idx), j, jm)
        return self._mv[pick]

    def spread_for_keys(self, keys):
        keys = np.asarray(keys, dtype=np.int64)
        day = keys // 1440
        uo = np.unique(day)
        lut = {int(o): date.fromordinal(int(o)) for o in uo}
        mi = np.array([lut[int(o)].year * 12 + lut[int(o)].month for o in day], dtype=np.int64)
        lvl = self.level_at(mi)
        return (lvl * self.phi[ny_bucket(keys)]).astype(np.float32)

    def validate(self):
        """Out-of-sample fit on the held-out days."""
        rows = []
        for d in self.hold_days:
            s = self.sample[d]
            meas = s["ask_c"] - s["bid_c"]
            good = meas > 0
            if good.sum() < 60:
                continue
            mod = self.spread_for_keys(s["key"][good])
            rows.append((d, float(meas[good].mean()), float(mod.mean()),
                         float(np.mean(np.abs(mod - meas[good]))),
                         float(np.corrcoef(mod, meas[good])[0, 1])))
        if not rows:
            return {}
        meas = np.array([r[1] for r in rows]); mod = np.array([r[2] for r in rows])
        # per-NY-hour aggregate on held-out days
        hh_meas, hh_mod, hh_n = np.zeros(24), np.zeros(24), np.zeros(24)
        for d in self.hold_days:
            s = self.sample.get(d)
            if s is None:
                continue
            m = s["ask_c"] - s["bid_c"]
            g = m > 0
            if g.sum() < 60:
                continue
            h = ny_hour(s["key"][g])
            mo = self.spread_for_keys(s["key"][g])
            np.add.at(hh_meas, h, m[g]); np.add.at(hh_mod, h, mo); np.add.at(hh_n, h, 1)
        return {"n_holdout_days": len(rows),
                "day_mean_bias_pct": float(100 * (mod.mean() / meas.mean() - 1)),
                "day_level_corr": float(np.corrcoef(mod, meas)[0, 1]) if len(rows) > 2 else None,
                "mean_abs_err_per_minute": float(np.mean([r[3] for r in rows])),
                "mean_minute_corr": float(np.mean([r[4] for r in rows])),
                "by_ny_hour": {int(h): {"measured": float(hh_meas[h] / max(hh_n[h], 1)),
                                        "modelled": float(hh_mod[h] / max(hh_n[h], 1)),
                                        "n": int(hh_n[h])}
                               for h in range(24) if hh_n[h] > 0}}

    def summary(self):
        ph = self.phi.reshape(24, 60 // BUCKET_MIN).mean(axis=1)
        return {"symbol": self.sym,
                "shape_source": self.shape_source,
                "n_sample_days": len(self.sample),
                "n_fit_days": len(self.fit_days), "n_holdout_days": len(self.hold_days),
                "level_diag": self.level_diag,
                "phi_by_ny_hour": {int(h): float(ph[h]) for h in range(24)},
                "phi_max_bucket_ny_time": "%02d:%02d" % (
                    (int(np.argmax(self.phi)) * BUCKET_MIN) // 60,
                    (int(np.argmax(self.phi)) * BUCKET_MIN) % 60),
                "phi_max": float(self.phi.max()), "phi_min": float(self.phi.min()),
                "level_by_year": self._level_by_year()}

    def _level_by_year(self):
        out = {}
        for (y, m), v in sorted(self.months.items()):
            out.setdefault(y, []).append(v)
        return {int(y): float(np.mean(v)) for y, v in out.items()}


# ------------------------------------------------------------- commission ----
def commission_series(sym, bar_keys, bar_close, usdjpy_lookup=None):
    """Pre-registered T1: round-turn commission in PRICE units, per bar."""
    if sym == "XAUUSD":
        return np.full(len(bar_keys), 0.10, dtype=np.float32)      # $10/lot / 100 oz
    if sym == "USDJPY":
        return (6.0 * bar_close / 100_000.0).astype(np.float32)    # $6/lot, 100k USD
    if sym == "GBPJPY":
        if usdjpy_lookup is None:
            rate = np.full(len(bar_keys), 140.0, dtype=np.float32)
        else:
            rate = usdjpy_lookup(bar_keys)
        return (6.0 * rate / 100_000.0).astype(np.float32)
    raise ValueError(sym)


if __name__ == "__main__":
    out = {}
    for sym in ("USDJPY", "XAUUSD", "GBPJPY"):
        try:
            m = SpreadModel(sym)
            out[sym] = {"summary": m.summary(), "validation": m.validate()}
        except Exception as e:                                       # noqa: BLE001
            out[sym] = {"error": f"{type(e).__name__}: {e}"}
        print(sym, "ok" if "error" not in out[sym] else out[sym]["error"], flush=True)
    Path(__file__).with_name("spread_model_fit.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
