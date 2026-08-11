"""Re-run the screening gates on 15-minute bars (the primary frequency).

Identical statistics and identical thresholds to `screen.py` / `select_panel2.py`,
computed on the chronologically first 40 % of the aligned 15-minute panel.  The
cost tier is T2 (maker + BNB, flat 18.60 bp).  No PnL, no held-out data.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from statsmodels.tsa.stattools import adfuller, kpss

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "problem7_statarb"))
import lib                                                          # noqa: E402
from engine import D, a_star                                        # noqa: E402

BARS_PER_HOUR = 4
TAU_BARS = 4320 * BARS_PER_HOUR
CT = 2 * (0.00100 * 0.75 + 0.00020 * 0.90)          # 18.60 bp, maker + BNB
# G5 (kurtosis <= 200) is RETIRED as a gate and demoted to a declared violation.
# Reason, recorded before any held-out number existed: the kurtosis of a fixed
# continuous-time process is not invariant to the sampling interval (it rises as
# the interval shrinks), so a single numeric threshold cannot be part of a rule
# that is applied at two frequencies.  Fat-tailedness is declared in section 5 and
# enters the OU-fidelity ranking instead, exactly as the first applied test handled
# annual seasonality.  Retiring a gate that cannot mean the same thing at two
# frequencies is a correction; loosening its threshold would have been tuning.
GATES = dict(G1_adf_p_max=0.01, G2_t_lag1_max=-2.5, G3_min_rev_per_tau=8.0,
             G3_cross_ratio_lo=0.25, G3_cross_ratio_hi=4.0,
             G4_min_corr_u_dx=0.97)
HAC_BW = 24 * BARS_PER_HOUR                     # 24 HOURS, in bars


def load15(sym):
    p = lib._read_klines(lib.DATA / f"{sym}_perp_15m.csv")
    s = lib._read_klines(lib.DATA / f"{sym}_spot_15m.csv")
    common, ip, is_ = np.intersect1d(p["open_time_ms"], s["open_time_ms"],
                                     return_indices=True)
    F, S = p["close"][ip], s["close"][is_]
    return dict(t=common, F=F, S=S, x=np.log(F) - np.log(S),
                perp_gap=p["open_time_ms"].size - common.size,
                spot_gap=s["open_time_ms"].size - common.size)


def main():
    panel = json.loads((lib.RES / "panel2.json").read_text())["panel"]
    out = []
    for sym in panel:
        d = load15(sym)
        n = d["x"].size
        sc, _ = lib.split(n)
        x, S, F = d["x"][sc], d["S"][sc], d["F"][sc]
        s = float(x.std(ddof=1)); mu = float(x.mean()); z = x - mu
        ke = lib.kappa_eff(x, 168 * BARS_PER_HOUR)
        c = CT / s
        a = a_star(c)
        lo, hi = mu - s * a, mu + s * a
        sig = np.where(x >= hi, -1, np.where(x <= lo, 1, 0))
        nz = sig != 0
        j = np.maximum.accumulate(np.where(nz, np.arange(x.size), 0))
        pos = np.where(np.cumsum(nz) > 0, sig[j], 0)
        rev = int(np.sum(np.abs(np.diff(pos)) == 2))
        u = (F[1:] - F[:-1]) / S[:-1] - (S[1:] - S[:-1]) / S[:-1]
        dx = np.diff(x)
        b1, t1 = lib.ols_t(x[2:] - x[1:-1],
                           np.column_stack([np.ones(x.size - 2), z[:-2]]), HAC_BW)
        b0, t0 = lib.ols_t(dx, np.column_stack([np.ones(x.size - 1), z[:-1]]), HAC_BW)
        kh = lib.kappa_h(x, lags=(1, 2, 4, 8, 16, 32, 64, 96, 192, 384, 672))
        fin = [v for v in kh.values() if np.isfinite(v)]
        ad = adfuller(x[::4], regression="c", autolag="AIC")   # thinned for speed
        kp = kpss(x[::4], regression="c", nlags="auto")
        G = float(np.exp(a * a / 2) * D(a))
        ou_rev = ke * x.size / (np.sqrt(2 * np.pi) * G)
        rec = dict(symbol=sym, n_total=int(n), n_screen=int(x.size),
                   frac_contig=float(np.mean(np.diff(d["t"][sc]) == 900_000)),
                   s_bp=s * 1e4, mean_bp=mu * 1e4,
                   skew=float((z**3).mean() / s**3), kurt=float((z**4).mean() / s**4),
                   adf_p=float(ad[1]), kpss_p=float(kp[1]),
                   kappa_eff=float(ke), halflife_eff_h=float(np.log(2) / ke / BARS_PER_HOUR),
                   kappa_flatness=float(max(fin) / min(fin)),
                   kappa_h={str(k): v for k, v in kh.items()},
                   beta_nolag=float(b0[1]), t_nolag=float(t0[1]),
                   beta_lag1=float(b1[1]), t_lag1=float(t1[1]),
                   corr_u_dx=float(np.corrcoef(u, dx)[0, 1]),
                   wedge_rms_per_bar_over_s=float(np.std(u - dx) / s),
                   wedge_drift_over_s=float((u.sum() - (x[-1] - x[0])) / s),
                   ctilde_bp=CT * 1e4, c=float(c), a_star=float(a),
                   band_halfwidth_bp=float(s * a * 1e4),
                   reversals=rev, rev_per_tau=float(rev * TAU_BARS / x.size),
                   ou_implied_rev=float(ou_rev),
                   cross_ratio=float(rev / ou_rev) if ou_rev > 0 else float("nan"),
                   frac_in_market=float(np.mean(pos != 0)))
        fail = []
        if rec["adf_p"] > GATES["G1_adf_p_max"]:
            fail.append("G1")
        if rec["t_lag1"] > GATES["G2_t_lag1_max"]:
            fail.append("G2")
        if rec["rev_per_tau"] < GATES["G3_min_rev_per_tau"]:
            fail.append("G3a")
        if not (GATES["G3_cross_ratio_lo"] <= rec["cross_ratio"] <= GATES["G3_cross_ratio_hi"]):
            fail.append("G3b")
        if rec["corr_u_dx"] < GATES["G4_min_corr_u_dx"]:
            fail.append("G4")
        rec["fail"] = fail
        rec["admissible"] = not fail
        out.append(rec)
        print(f"{sym:10s} n={n} s={rec['s_bp']:6.2f}bp c={c:5.3f} a*={a:5.3f} "
              f"band=±{rec['band_halfwidth_bp']:5.2f}bp rev={rev:5d} "
              f"rev/tau={rec['rev_per_tau']:7.1f} ratio={rec['cross_ratio']:5.2f} "
              f"b0={b0[1]:+.4f}(t{t0[1]:+.1f}) b1={b1[1]:+.5f}(t{t1[1]:+.1f}) "
              f"flat={rec['kappa_flatness']:5.1f} hl={rec['halflife_eff_h']:5.1f}h "
              f"kurt={rec['kurt']:7.1f} adf={rec['adf_p']:.1e} corr={rec['corr_u_dx']:.4f} "
              f"{','.join(fail) or 'PASS'}")
    (lib.RES / "screen15_results.json").write_text(json.dumps(out, indent=1))
    print("admissible:", [r["symbol"] for r in out if r["admissible"]])


if __name__ == "__main__":
    main()
