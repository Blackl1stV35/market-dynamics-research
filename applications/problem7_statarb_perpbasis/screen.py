"""SCREENING-SUBSAMPLE diagnostics for the perp-basis test (no PnL anywhere).

Computes, on the chronologically first 40 % of each aligned hourly series ONLY:
  * data QC (gaps, duplicate bars, tick grid)
  * stationarity: ADF (constant), KPSS (level)
  * OU fit: s, kappa from lag-1, kappa_eff from the Bartlett LRV, kappa_h flatness
  * the two gates the first applied test's verification said were missing:
      G_trade  -- regress the PnL-BEARING increment (1-bar execution lag) on the
                  lagged demeaned signal; the loading must be significantly negative
      G_cross  -- realised band crossings vs the OU-implied count
  * the modelled-vs-traded wedge (log-basis increments vs exact coin-matched PnL)
  * funding: cadence, sign, level, and its relation to the basis
Held-out data is never touched.
"""
from __future__ import annotations

import json
import sys
import pathlib

import numpy as np
from statsmodels.tsa.stattools import adfuller, kpss

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "problem7_statarb"))
import lib                                                          # noqa: E402
from engine import a_star, D                                        # noqa: E402


def G(a: float) -> float:
    return float(np.exp(a * a / 2.0) * D(a))


def screen_one(sym: str, ctilde_grid: dict) -> dict:
    d = lib.load(sym)
    n = d["x"].size
    sc, ho = lib.split(n)
    x = d["x"][sc]
    S = d["S"][sc]
    F = d["F"][sc]
    t = d["t"][sc]
    out = {"symbol": sym, "n_total": int(n), "n_screen": int(x.size),
           "n_holdout": int(n - x.size),
           "screen_start_ms": float(t[0]), "screen_end_ms": float(t[-1]),
           "perp_bars_dropped_by_alignment": int(d["perp_gap"]),
           "spot_bars_dropped_by_alignment": int(d["spot_gap"])}

    # ---- QC: calendar gaps in the aligned series
    dt_ms = np.diff(t)
    out["frac_bars_contiguous"] = float(np.mean(dt_ms == 3_600_000))
    out["max_gap_hours"] = float(dt_ms.max() / 3_600_000)

    # ---- level statistics
    out["mean_bp"] = float(x.mean() * 1e4)
    out["s_bp"] = float(x.std(ddof=1) * 1e4)
    s = float(x.std(ddof=1))
    out["skew"] = float(((x - x.mean()) ** 3).mean() / s**3)
    out["kurt"] = float(((x - x.mean()) ** 4).mean() / s**4)

    # ---- stationarity
    a = adfuller(x, regression="c", autolag="AIC")
    out["adf_stat"], out["adf_p"], out["adf_lags"] = float(a[0]), float(a[1]), int(a[2])
    k = kpss(x, regression="c", nlags="auto")
    out["kpss_stat"], out["kpss_p"] = float(k[0]), float(k[1])

    # ---- OU fit
    kh = lib.kappa_h(x)
    out["kappa_h"] = {str(h): v for h, v in kh.items()}
    fin = [v for v in kh.values() if np.isfinite(v)]
    out["kappa_flatness"] = float(max(fin) / min(fin))
    out["kappa_lag1"] = float(kh[1])
    out["halflife_lag1_h"] = float(np.log(2) / kh[1])
    for bw in (24, 72, 168, 336):
        ke = lib.kappa_eff(x, bw)
        out[f"kappa_eff_bw{bw}"] = float(ke)
        out[f"halflife_eff_bw{bw}_h"] = float(np.log(2) / ke)
    ke = out["kappa_eff_bw168"]

    # ---- G_trade: is the reversion available to a position holder?
    z = x - x.mean()
    # no lag: increment the naive backtest would earn if it could trade at the
    # same close that generated the signal
    y0 = np.diff(x)
    b0, t0 = lib.ols_t(y0, np.column_stack([np.ones(y0.size), z[:-1]]))
    # 1-bar execution lag (the pre-registered rule): signal at close t, execute at
    # close t+1, first increment earned is x[t+2]-x[t+1]
    y1 = x[2:] - x[1:-1]
    b1, t1 = lib.ols_t(y1, np.column_stack([np.ones(y1.size), z[:-2]]))
    out["beta_nolag"], out["t_nolag"] = float(b0[1]), float(t0[1])
    out["beta_lag1"], out["t_lag1"] = float(b1[1]), float(t1[1])
    out["reversion_share_lost_to_lag"] = float(1.0 - b1[1] / b0[1])

    # ---- modelled-vs-traded wedge over 24h / 168h holds (coin-matched, sized at entry)
    for H in (24, 168):
        i = np.arange(0, x.size - H)
        Di = F[i] - S[i]
        Dj = F[i + H] - S[i + H]
        traded = (Dj - Di) / S[i]
        modelled = x[i + H] - x[i]
        out[f"wedge_{H}h_rms_over_s"] = float(np.std(traded - modelled) / s)
        out[f"wedge_{H}h_corr"] = float(np.corrcoef(traded, modelled)[0, 1])

    # ---- funding
    fm = (d["f_t"] >= t[0]) & (d["f_t"] <= t[-1])
    ft, frr = d["f_t"][fm], d["f_r"][fm]
    gaps = np.diff(ft) / 3_600_000
    out["funding_n"] = int(ft.size)
    out["funding_interval_hours_mode"] = float(np.median(gaps))
    out["funding_interval_hours_min"] = float(gaps.min())
    out["funding_interval_hours_max"] = float(gaps.max())
    out["funding_mean_bp"] = float(frr.mean() * 1e4)
    out["funding_sd_bp"] = float(frr.std(ddof=1) * 1e4)
    out["funding_frac_positive"] = float(np.mean(frr > 0))
    # funding vs the basis level at the funding stamp
    idx = np.searchsorted(t, ft) - 1
    ok = (idx >= 0) & (idx < x.size)
    out["corr_funding_basis"] = float(np.corrcoef(frr[ok], x[idx[ok]])[0, 1])
    # annualised carry of a permanently short-perp (short-basis) position
    per_year = lib.HOURS_PER_YEAR / out["funding_interval_hours_mode"]
    out["funding_carry_short_perp_pa_pct"] = float(frr.mean() * per_year * 100)

    # ---- cost model -> c, a*, band-crossing gate
    out["cost"] = {}
    for tag, ct in ctilde_grid[sym].items():
        c = ct / s
        a = a_star(c)
        lo, hi = x.mean() - s * a, x.mean() + s * a
        sig = np.where(x >= hi, -1, np.where(x <= lo, 1, 0))
        nz = sig != 0
        pos = np.zeros(x.size, int)
        if nz.any():
            j = np.maximum.accumulate(np.where(nz, np.arange(x.size), 0))
            pos = np.where(np.cumsum(nz) > 0, sig[j], 0)
        rev = int(np.sum(np.abs(np.diff(pos)) == 2))
        ou_rev = ke * x.size / (np.sqrt(2 * np.pi) * G(a))
        out["cost"][tag] = dict(
            ctilde=float(ct), ctilde_bp=float(ct * 1e4), c=float(c), a_star=float(a),
            band_halfwidth_bp=float(s * a * 1e4),
            observed_reversals=rev, ou_implied_reversals=float(ou_rev),
            crossing_ratio=float(rev / ou_rev) if ou_rev > 0 else float("nan"),
            reversals_per_1000h=float(1000 * rev / x.size),
            frac_time_in_market=float(np.mean(pos != 0)))
    return out


def main():
    ct = json.loads((lib.RES / "cost_model.json").read_text())["ctilde"]
    res = [screen_one(s, ct) for s in lib.symbols()]
    (lib.RES / "screen_results.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(f"\n=== {r['symbol']}  n_screen={r['n_screen']}  "
              f"contig={r['frac_bars_contiguous']:.4f}")
        print(f"  mean={r['mean_bp']:+.3f}bp  s={r['s_bp']:.3f}bp  "
              f"skew={r['skew']:+.2f} kurt={r['kurt']:.1f}")
        print(f"  ADF p={r['adf_p']:.2e}  KPSS p={r['kpss_p']:.3f}  "
              f"flatness={r['kappa_flatness']:.2f}")
        print(f"  halflife lag1={r['halflife_lag1_h']:.2f}h  "
              f"eff(bw168)={r['halflife_eff_bw168_h']:.2f}h")
        print(f"  beta_nolag={r['beta_nolag']:+.5f} (t={r['t_nolag']:.1f})  "
              f"beta_lag1={r['beta_lag1']:+.5f} (t={r['t_lag1']:.1f})  "
              f"lost={r['reversion_share_lost_to_lag']:.3f}")
        print(f"  wedge24h/s={r['wedge_24h_rms_over_s']:.4f}  "
              f"wedge168h/s={r['wedge_168h_rms_over_s']:.4f}")
        print(f"  funding: n={r['funding_n']} every {r['funding_interval_hours_mode']:.0f}h "
              f"mean={r['funding_mean_bp']:+.3f}bp  frac+={r['funding_frac_positive']:.3f} "
              f"carry={r['funding_carry_short_perp_pa_pct']:+.1f}%pa  "
              f"corr(f,x)={r['corr_funding_basis']:.3f}")
        for tag, cc in r["cost"].items():
            print(f"   [{tag}] ctilde={cc['ctilde_bp']:.2f}bp c={cc['c']:.3f} "
                  f"a*={cc['a_star']:.3f} band=±{cc['band_halfwidth_bp']:.2f}bp "
                  f"rev_obs={cc['observed_reversals']} rev_OU={cc['ou_implied_reversals']:.1f} "
                  f"ratio={cc['crossing_ratio']:.3f} "
                  f"rev/1000h={cc['reversals_per_1000h']:.2f}")


if __name__ == "__main__":
    main()
