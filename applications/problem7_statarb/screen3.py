"""
Problem 7 applied test — SCREENING round 3: the two things that decide the design.

(A) Contract-handover structure. b = c2 - c1 is a CONSTANT-MATURITY spread whose
    underlying pair resets monthly. Measure: is the handover-day change a systematic
    level shift (a deterministic time-to-expiry effect, which would break the constant-mu
    assumption) or a mean-zero jump (a Levy-OU innovation, which does not)?
    Also: R^2 of trading-day-of-month dummies on the LEVEL.
(B) kappa_eff := 2 s^2 / LRV, the reversion speed implied by the long-run variance --
    i.e. the one that actually governs Var(mu_hat) = 2 s^2/(kappa T), which is what the
    theorem's A/(kappa T) shortfall depends on. Under a true OU this equals kappa_lag1.

Screening subsample only (first 40% of rows). No profitability computed.
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "futures", "eia_nymex")
SCREEN_FRAC = 0.40


def lrv_bartlett(x, K):
    z = x - x.mean()
    n = z.size
    g0 = np.dot(z, z) / n
    tot = g0
    for k in range(1, K + 1):
        tot += 2 * (1 - k / (K + 1)) * np.dot(z[:-k], z[k:]) / n
    return float(tot), float(g0)


def main():
    rows = []
    for inst in ["CL", "HO", "RB", "NG"]:
        df = pd.read_csv(os.path.join(DATA, f"{inst}.csv"), parse_dates=["date"])
        df = df.dropna(subset=["c1", "c2"]).reset_index(drop=True)
        n = len(df)
        sn = int(round(SCREEN_FRAC * n))
        d = df.iloc[:sn].reset_index(drop=True)
        b = (d["c2"] - d["c1"]).values
        s = float(np.std(b, ddof=1))
        hand = d["is_handover"].astype(str).str.lower().eq("true").values
        db = np.diff(b)
        hd = db[hand[1:]]
        od = db[~hand[1:]]

        # (A) systematic vs mean-zero handover jump
        t_stat = float(hd.mean() / (hd.std(ddof=1) / np.sqrt(hd.size)))
        # (A2) within-month (time-to-expiry) cycle in the LEVEL
        bd = np.minimum(d["bdom"].values, 22)
        dm = pd.get_dummies(bd).values.astype(float)
        bb, *_ = np.linalg.lstsq(dm, b, rcond=None)
        r2_bdom = float(1 - np.sum((b - dm @ bb) ** 2) / np.sum((b - b.mean()) ** 2))
        # (A3) same for the annual cycle, for comparison
        mo = pd.DatetimeIndex(d["date"]).month
        dmm = pd.get_dummies(mo).values.astype(float)
        bm, *_ = np.linalg.lstsq(dmm, b, rcond=None)
        r2_month = float(1 - np.sum((b - dmm @ bm) ** 2) / np.sum((b - b.mean()) ** 2))

        # (B) kappa_eff from the long-run variance, several bandwidths
        keff = {}
        for K in (63, 126, 250, 500):
            lrv, g0 = lrv_bartlett(b, K)
            keff[K] = float(2 * g0 / lrv) if lrv > 0 else np.nan
        y0, y1 = b[:-1], b[1:]
        z0, z1 = y0 - y0.mean(), y1 - y1.mean()
        rho1 = float(np.dot(z0, z1) / np.dot(z0, z0))
        rows.append(dict(
            inst=inst, n_screen=sn, s=s,
            hand_mean=float(hd.mean()), hand_mean_over_s=float(hd.mean() / s),
            hand_t=t_stat, hand_sd_over_s=float(hd.std(ddof=1) / s),
            other_sd_over_s=float(od.std(ddof=1) / s), n_hand=int(hd.size),
            r2_bdom=r2_bdom, r2_month=r2_month,
            kappa_lag1=float(-np.log(rho1)), half_life_lag1=float(np.log(2) / -np.log(rho1)),
            kappa_eff=keff, half_life_eff_K250=float(np.log(2) / keff[250]),
            var_frac_from_handover=float(hd.size * hd.var() / (len(db) * db.var()))))
    with open(os.path.join(HERE, "screen3_results.json"), "w") as fh:
        json.dump(rows, fh, indent=1, default=float)
    t = pd.DataFrame(rows)
    print(t[["inst", "n_screen", "s", "hand_mean_over_s", "hand_t", "hand_sd_over_s",
             "other_sd_over_s", "var_frac_from_handover", "r2_bdom", "r2_month",
             "kappa_lag1", "half_life_lag1", "half_life_eff_K250"]]
          .to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print("\nkappa_eff by Bartlett bandwidth K:")
    for r in rows:
        print(f"  {r['inst']}: " + "  ".join(f"K={K}:{r['kappa_eff'][str(K)] if isinstance(list(r['kappa_eff'])[0],str) else r['kappa_eff'][K]:.5f}"
                                             for K in (63, 126, 250, 500)))


if __name__ == "__main__":
    main()
