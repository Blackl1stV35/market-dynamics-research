"""Problem 27 / real-data check -- does the tail index / moment scale of real hourly returns DRIFT ACROSS REGIMES?

What this tests (and what it does NOT):
  The joint problem of the note has two unknowns that a learner faces on financial returns: the tail exponent eps and the moment
  scale u = E|X|^{1+eps}, and both could change with the regime.  We measure, on existing repo data only, whether
  (i)  the moment scale s_eps = (E|r|^{1+eps})^{1/(1+eps)} varies materially across regimes (calendar years; realised-vol terciles);
  (ii) the Hill tail index of |r| varies across calendar years by more than its own block-bootstrap sampling error.
  It does NOT test any regret bound, and it cannot say anything about a bandit reward (returns are not an arm-selection problem here).
Data hygiene reported (lesson of problem 24): calendar continuity, duplicate timestamps, filler/zero-return share, return
  spans over gaps, and single-observation dominance of the moment sums (share of the largest |r|^{1+eps} in the regime).
XAUUSD: 1-min bars_2020_2026.csv -> weekend filler bars (tick_volume==1) dropped (documented quirk of problem 20/25) -> hourly last.
BTC: BTCUSDT_spot_1h_full.csv (24/7).
"""
import os
os.environ.update(OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import gc, json, math
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
XAU = r"D:\xauusd_system\bars_2020_2026.csv"
BTC = r"D:\market-dynamics-research\data\crypto_whalealert\BTCUSDT_spot_1h_full.csv"
rng = np.random.Generator(np.random.PCG64DXSM(2026092501))

def load_xau_hourly():
    parts = []; n_raw = 0; n_filler = 0
    for ch in pd.read_csv(XAU, usecols=["datetime", "close", "tick_volume"], chunksize=400_000):
        n_raw += len(ch); n_filler += int((ch["tick_volume"] <= 1).sum())
        ch = ch[ch["tick_volume"] > 1]
        dt = pd.to_datetime(ch["datetime"], format="%Y.%m.%d %H:%M")
        s = pd.Series(ch["close"].values.astype(np.float64), index=dt.dt.floor("h"))
        parts.append(s.groupby(level=0).last())
        del ch, dt, s; gc.collect()
    s = pd.concat(parts)
    dup = int(s.index.duplicated(keep="last").sum())
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s, dict(n_raw_1min=n_raw, n_filler_dropped=n_filler, dup_hour_stamps_merged=dup)

def load_btc_hourly():
    df = pd.read_csv(BTC, usecols=["open_time_ms", "close"]).sort_values("open_time_ms")
    dup = int(df["open_time_ms"].duplicated().sum())
    df = df.drop_duplicates("open_time_ms", keep="last")
    s = pd.Series(df["close"].values.astype(np.float64), index=pd.to_datetime(df["open_time_ms"].values, unit="ms"))
    return s, dict(dup_stamps_dropped=dup)

def to_returns(s, max_gap_hours):
    idx = s.index
    gap = np.diff(idx.values).astype("timedelta64[m]").astype(float) / 60.0
    r = np.diff(np.log(s.values))
    keep = gap <= max_gap_hours
    diag = dict(n_bars=len(s), first=str(idx[0]), last=str(idx[-1]), n_returns=len(r), n_dropped_gt_gap=int((~keep).sum()),
                max_gap_hours=float(gap.max()), share_gap_eq_1h=float(np.mean(gap == 1.0)),
                share_zero_return=float(np.mean(r[keep] == 0.0)), max_abs_return=float(np.abs(r[keep]).max()))
    return r[keep], idx[1:][keep], gap[keep], diag

def hill(x_abs, frac):
    x = np.sort(x_abs[x_abs > 0])[::-1]
    k = max(20, int(frac * len(x)))
    k = min(k, len(x) - 1)
    return 1.0 / np.mean(np.log(x[:k] / x[k]))

def block_boot_idx(n, blk):
    nb = int(math.ceil(n / blk))
    st = rng.integers(0, n - blk + 1, size=nb)
    return (st[:, None] + np.arange(blk)[None, :]).reshape(-1)[:n]

def regime_stats(r, label, nboot=300, blk=24):
    a = np.abs(r); n = len(a)
    out = dict(regime=label, n=int(n))
    for e in (0.5, 1.0):
        m = a ** (1 + e)
        out[f"scale_e{e}"] = float(m.mean() ** (1 / (1 + e)))
        out[f"top1_share_e{e}"] = float(m.max() / m.sum())
        out[f"top3_share_e{e}"] = float(np.sort(m)[-3:].sum() / m.sum())
        out[f"scale_e{e}_drop_top1"] = float((np.sort(m)[:-1].mean()) ** (1 / (1 + e)))
    for frac in (0.03, 0.05, 0.08):
        out[f"hill_{int(frac*100)}pct"] = float(hill(a, frac))
    hs = []; ss = []
    for _ in range(nboot):
        b = a[block_boot_idx(n, blk)]
        hs.append(hill(b, 0.05)); ss.append(float((b ** 1.5).mean() ** (1 / 1.5)))
    out["hill_5pct_boot_se"] = float(np.std(hs)); out["scale_e0.5_boot_se"] = float(np.std(ss))
    return out

def analyse(name, s, max_gap):
    r, idx, gap, diag = to_returns(s, max_gap)
    res = dict(name=name, diag=diag, years=[], vol_terciles=[])
    yrs = pd.Series(idx.year)
    for y in sorted(set(yrs)):
        m = (yrs == y).values
        if m.sum() < 800:
            continue
        res["years"].append(regime_stats(r[m], str(y)))
        print(name, res["years"][-1]["regime"], "n", res["years"][-1]["n"], "scale_e.5 %.5f" % res["years"][-1]["scale_e0.5"],
              "hill5 %.2f +- %.2f" % (res["years"][-1]["hill_5pct"], res["years"][-1]["hill_5pct_boot_se"]),
              "top1share_e.5 %.3f" % res["years"][-1]["top1_share_e0.5"], flush=True)
    # realised-vol regimes: trailing 30-day (720 return) RMS, tercile cutpoints on PAST-only trailing vol; regime label at time t uses data < t
    rv = pd.Series(r ** 2).rolling(720, min_periods=720).mean().shift(1).values ** 0.5
    ok = ~np.isnan(rv)
    q1, q2 = np.quantile(rv[ok], [1 / 3, 2 / 3])
    for lab, m in (("low_vol", ok & (rv <= q1)), ("mid_vol", ok & (rv > q1) & (rv <= q2)), ("high_vol", ok & (rv > q2))):
        res["vol_terciles"].append(regime_stats(r[m], lab, nboot=200))
        print(name, lab, "n", res["vol_terciles"][-1]["n"], "scale_e.5 %.5f" % res["vol_terciles"][-1]["scale_e0.5"],
              "hill5 %.2f +- %.2f" % (res["vol_terciles"][-1]["hill_5pct"], res["vol_terciles"][-1]["hill_5pct_boot_se"]), flush=True)
    sc = np.array([y["scale_e0.5"] for y in res["years"]])
    h = np.array([y["hill_5pct"] for y in res["years"]]); se = np.array([y["hill_5pct_boot_se"] for y in res["years"]])
    wbar = np.sum(h / se ** 2) / np.sum(1 / se ** 2)
    Q = float(np.sum((h - wbar) ** 2 / se ** 2))
    res["summary"] = dict(scale_ratio_max_over_min_years=float(sc.max() / sc.min()), scale_ratio_max_over_median_years=float(sc.max() / np.median(sc)),
                          hill_years=h.tolist(), hill_se=se.tolist(), hill_heterogeneity_Q=Q, df=int(len(h) - 1),
                          vol_tercile_scale_ratio_high_over_low=float(res["vol_terciles"][2]["scale_e0.5"] / res["vol_terciles"][0]["scale_e0.5"]))
    print(name, "SUMMARY", res["summary"], flush=True)
    return res

def main():
    out = {}
    sx, dx = load_xau_hourly()
    out["XAUUSD"] = analyse("XAUUSD", sx, 6.0); out["XAUUSD"]["load_diag"] = dx
    del sx; gc.collect()
    sb, db = load_btc_hourly()
    out["BTCUSDT"] = analyse("BTCUSDT", sb, 1.0); out["BTCUSDT"]["load_diag"] = db
    json.dump(out, open(os.path.join(HERE, "results", "p27_real_data_check.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
