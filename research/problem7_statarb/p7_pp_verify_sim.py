"""
Round-4 (structurally pinned beta) ADVERSARIAL VERIFICATION -- part 2: simulation.

Imports NOTHING from applications/problem7_statarb_pinnedpair/*.py.  Its own exact
Model-M simulator, its own windowed Dickey-Fuller (plain per-window OLS, no prefix
sums), its own noise-corrupted-OU generator.

S1  GROUND TRUTH FOR THE kappa ESTIMATOR.  The whole round turns on kappa_inf, the
    intercept of an OLS of the kappa_h ladder on 1/h.  If that estimator were biased
    LOW, the round's headline ("every Model-M-faithful pinned pair is too slow") would
    be an artifact.  Simulate (a) exact OU and (b) OU + i.i.d. print noise at known
    (kappa, r) and at the real screening lengths, and measure the recovery.

S2  INDEPENDENT CALIBRATION CURVE.  Gate pass rate on exact Model M vs Theta, at four
    observation counts spanning the same calendar window; fresh seed; DF t-statistic
    validated against statsmodels.adfuller.

S3  INDEPENDENT PER-PAIR GATE.  The five Model-M-faithful liquid pairs plus the four
    that a relaxed fidelity rule would admit, re-simulated.

S4  THE T-SWEEP THE ROUND DID NOT DO.  The signed primary's pre-freeze power was
    measured at ONE training span (T = 504).  z scales like (attenuation) x
    sqrt(n_windows), and the two move oppositely in T, so the round's 0.326 is not
    obviously the maximum.  Sweep it.  If some T reached 0.80 the round's clause 2
    would be avoidable (clause 1 would still fire).

S5  THE EIV CLAIM (section 8, violation 5), numerically.  Closing-print noise of
    variance omega^2 in the I(1) regressor should bias beta_hat by
    -beta_0 * omega^2 * g1 / (sigma_B^2 T), i.e. O(1/T) -- the same order as
    Proposition 1's endogeneity bias chi*g1*sigma/(2*kappa*sigma_B*T).
"""
import json
import os
import sys

import numpy as np
from scipy.signal import lfilter
from scipy.stats import norm
from statsmodels.tsa.adfvalues import mackinnonp
from statsmodels.tsa.stattools import adfuller

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RES = os.path.join(ROOT, "applications", "problem7_statarb_pinnedpair", "results")
OUT = os.path.join(RES, "verify_sim.json")

SEED = 77712026          # deliberately NOT the round's own 20260812
G1 = 10.758257848201532
H_LADDER = [1, 2, 5, 10, 21, 42, 63]
ALPHA = 0.05
DRIFT_T_MAX = 2.0


# --------------------------------------------------------------------------
def ou_paths(rng, R, n, kappa, s):
    """R exact-transition stationary OU paths of length n (vectorised)."""
    rho = np.exp(-kappa)
    sd = s * np.sqrt(1.0 - rho * rho)
    e = rng.standard_normal((R, n)) * sd
    e[:, 0] = rng.standard_normal(R) * s
    return lfilter([1.0], [1.0, -rho], e, axis=1)


def ou_paths_corr(rng, R, n, kappa, s, sigma_B, chi_inn):
    """Model M: returns (X, PB) with corr(innov_X, innov_B) = chi_inn."""
    rho = np.exp(-kappa)
    sd = s * np.sqrt(1.0 - rho * rho)
    z1 = rng.standard_normal((R, n))
    z2 = rng.standard_normal((R, n))
    eB = z1
    eX = chi_inn * z1 + np.sqrt(max(1.0 - chi_inn ** 2, 0.0)) * z2
    PB = np.cumsum(sigma_B * eB, axis=1)
    PB -= PB[:, [0]]
    inn = sd * eX
    inn[:, 0] = rng.standard_normal(R) * s
    X = lfilter([1.0], [1.0, -rho], inn, axis=1)
    return X, PB


def ladder_kappa_inf(x):
    """kappa_h ladder + OLS on 1/h.  Returns (kappa_inf, noise_share, flatness)."""
    xc = x - x.mean()
    v0 = float(xc @ xc)
    hs, ks = [], []
    for h in H_LADDER:
        if xc.size > h + 30:
            r = float(xc[h:] @ xc[:-h]) / v0
            k = -np.log(max(r, 1e-9)) / h
            if k > 0:
                hs.append(h); ks.append(k)
    if len(hs) < 3:
        return np.nan, np.nan, np.nan
    hs, ks = np.array(hs, float), np.array(ks, float)
    X = np.column_stack([np.ones_like(hs), 1.0 / hs])
    b, *_ = np.linalg.lstsq(X, ks, rcond=None)
    kinf = max(float(b[0]), 1e-6)
    r = float(np.exp(max(float(b[1]), 0.0)) - 1.0)
    return kinf, r / (1.0 + r), float(ks.max() / ks.min())


def df_t(x):
    """Dickey-Fuller t with a constant, no augmentation.  Plain per-window OLS."""
    y = x[:-1]
    d = np.diff(x)
    n = y.size
    if n < 30:
        return np.nan
    A = np.column_stack([np.ones(n), y])
    coef, res, *_ = np.linalg.lstsq(A, d, rcond=None)
    resid = d - A @ coef
    sse = float(resid @ resid)
    dof = n - 2
    XtX_inv = np.linalg.inv(A.T @ A)
    se = np.sqrt(sse / dof * XtX_inv[1, 1])
    return float(coef[1] / se)


def gate_pass(X, PB, T, ends, s_ref):
    """Admissible fraction (ADF at beta0 & drift & c-stability) for one path."""
    x = X                      # spread at the KNOWN beta_0 = 1 is exactly X
    dB = np.diff(PB)
    ok = 0
    for e in ends:
        w = x[e - T:e]
        t = df_t(w)
        if not np.isfinite(t):
            continue
        if mackinnonp(t, regression="c", N=1) > ALPHA:
            continue
        wb = dB[e - T:e - 1]
        if abs(wb.mean()) * np.sqrt(wb.size) / wb.std(ddof=1) > DRIFT_T_MAX:
            continue
        sw = np.std(w, ddof=1)
        if not (s_ref / 3.0 <= sw <= 3.0 * s_ref):
            continue
        ok += 1
    return ok / len(ends)


# --------------------------------------------------------------------------
def s1_kappa_ground_truth():
    """Does the ladder-OLS intercept recover kappa on data that obeys its model?"""
    rng = np.random.default_rng([SEED, 1])
    rows = []
    for n in (1000, 1667, 2000):
        for hl in (30, 85, 141, 238, 330):        # the panel's measured half-lives
            kappa = np.log(2) / hl
            for noise in (0.0, 0.05, 0.20, 0.40):
                R = 600
                X = ou_paths(rng, R, n, kappa, 1.0)
                if noise > 0:
                    # i.i.d. print noise with variance share `noise` of the total
                    om = np.sqrt(noise / (1.0 - noise))
                    X = X + om * rng.standard_normal((R, n))
                est = np.array([ladder_kappa_inf(X[r]) for r in range(R)])
                kin = est[:, 0]
                rows.append({
                    "n": n, "halflife_true": hl, "kappa_true": float(kappa),
                    "noise_share_true": noise,
                    "kappa_inf_median": float(np.nanmedian(kin)),
                    "kappa_inf_mean": float(np.nanmean(kin)),
                    "ratio_median_over_true": float(np.nanmedian(kin) / kappa),
                    "ratio_q05": float(np.nanquantile(kin, 0.05) / kappa),
                    "ratio_q95": float(np.nanquantile(kin, 0.95) / kappa),
                    "noise_share_est_median": float(np.nanmedian(est[:, 1])),
                    "flatness_median": float(np.nanmedian(est[:, 2]))})
    return rows


def s2_calibration():
    rng = np.random.default_rng([SEED, 2])
    # validate df_t against statsmodels first
    xx = np.cumsum(rng.standard_normal(1500)) * 0.01
    mine = [df_t(xx[a:a + 504]) for a in (0, 400, 900)]
    theirs = [adfuller(xx[a:a + 504], maxlag=0, regression="c", autolag=None)[0]
              for a in (0, 400, 900)]
    selfcheck = float(np.max(np.abs(np.array(mine) - np.array(theirs))))
    cols = [126, 504, 2016, 8064]
    thetas = [2, 6, 10, 12, 13, 14, 16, 20, 25, 30]
    R = 400
    tab = {}
    for Th in thetas:
        row = {}
        for n in cols:
            kappa = Th / n
            X = ou_paths(rng, R, n, kappa, 1.0)
            t = np.array([df_t(X[r]) for r in range(R)])
            p = np.array([mackinnonp(v, regression="c", N=1) for v in t])
            row[str(n)] = float(np.mean(p <= ALPHA))
        tab[str(Th)] = row
    means = {th: float(np.mean(list(v.values()))) for th, v in tab.items()}
    cross = next((int(th) for th in sorted(map(int, means))
                  if means[str(th)] >= 0.50), None)
    spread = {th: float(max(v.values()) - min(v.values())) for th, v in tab.items()}
    return {"selfcheck_df_vs_statsmodels": selfcheck, "table": tab,
            "row_means": means, "theta_50pct_crossing": cross,
            "max_spread_across_n": max(spread.values()),
            "spread_by_theta": spread}


def s3_per_pair(cases):
    rng = np.random.default_rng([SEED, 3])
    out = {}
    for tag, n_h, kap, s, sB, chi_inn, tgrid in cases:
        out[tag] = {"kappa_inf": kap, "n_heldout": n_h, "gate": {}}
        for T in tgrid:
            ends = np.arange(T, n_h - 42 + 1, 25)     # coarser anchor grid
            if ends.size < 15:
                out[tag]["gate"][f"T{T}"] = {"skip": "too few anchors"}
                continue
            R = 40
            fr = []
            X, PB = ou_paths_corr(rng, R, n_h, kap, s, sB, chi_inn)
            for r in range(R):
                fr.append(gate_pass(X[r], PB[r], T, ends, s))
            fr = np.array(fr)
            out[tag]["gate"][f"T{T}"] = {
                "Theta": float(kap * T), "n_anchors": int(ends.size),
                "pass_median": float(np.median(fr)),
                "pass_q05": float(np.quantile(fr, 0.05)),
                "pass_q95": float(np.quantile(fr, 0.95)),
                "PASS_50pct": bool(np.median(fr) >= 0.50)}
    return out


def bhat_stat(X, PB, T, kappa, s, sB):
    """B = mean over DISJOINT windows of (beta_hat - 1) * kappa * sigma_B * T / s."""
    PA = X + PB
    n = X.size
    vals = []
    for st in range(0, n - T + 1, T):
        y, z = PA[st:st + T], PB[st:st + T]
        zc = z - z.mean()
        vals.append((zc @ (y - y.mean()) / (zc @ zc) - 1.0) * kappa * sB * T / s)
    return float(np.mean(vals)), len(vals)


def s4_tsweep(cases4, tgrid):
    rng = np.random.default_rng([SEED, 4])
    res = {"per_T": {}}
    for T in tgrid:
        zs, det = [], {}
        for tag, n_h, kap, s, sB, chi, chi_inn in cases4:
            if n_h < 2 * T:
                det[tag] = {"skip": "fewer than 2 disjoint windows"}
                continue
            R = 700
            X, PB = ou_paths_corr(rng, R, n_h, kap, s, sB, chi_inn)
            vals = np.empty(R)
            nw = 0
            for r in range(R):
                vals[r], nw = bhat_stat(X[r], PB[r], T, kap, s, sB)
            lim = chi * G1 / 2
            z = float(vals.mean() / vals.std())
            zs.append(z)
            det[tag] = {"Theta": float(kap * T), "n_windows": nw,
                        "sim_mean": float(vals.mean()), "sim_sd": float(vals.std()),
                        "limit": float(lim),
                        "attenuation": float(vals.mean() / lim) if lim else None,
                        "z": z}
        zp = float(np.sqrt(np.sum(np.square(zs)))) if zs else 0.0
        res["per_T"][str(T)] = {
            "n_pairs": len(zs), "pooled_z": zp,
            "power_two_sided_5pct": float(norm.cdf(zp - 1.959964)
                                          + norm.cdf(-zp - 1.959964)),
            "power_one_sided_5pct": float(norm.sf(1.644854 - zp)),
            "detail": det}
    best = max(res["per_T"].items(),
               key=lambda kv: kv[1]["power_two_sided_5pct"])
    res["best_T"] = best[0]
    res["best_power_two_sided"] = best[1]["power_two_sided_5pct"]
    res["best_power_one_sided"] = best[1]["power_one_sided_5pct"]
    res["reaches_0.80"] = bool(best[1]["power_two_sided_5pct"] >= 0.80)
    return res


def s5_eiv():
    """Errors-in-variables in the I(1) regressor: sign, order and magnitude."""
    rng = np.random.default_rng([SEED, 5])
    kappa, s, sB = 0.0415, 0.0017, 0.0110
    rows = []
    for T in (252, 504, 1008, 2016):
        for chi, om_share in ((0.0, 0.0), (0.0, 0.10), (0.0, 0.30),
                              (-0.30, 0.0), (-0.30, 0.10)):
            R = 4000
            ci = chi                     # innovation corr ~= chi for small kappa
            X, PB = ou_paths_corr(rng, R, T, kappa, s, sB, ci)
            om = np.sqrt(om_share) * s   # print noise sd, as a share of s
            PBo = PB + om * rng.standard_normal((R, T))
            PA = X + PB                  # true A uses the TRUE B
            e = np.empty(R)
            for r in range(R):
                z = PBo[r] - PBo[r].mean()
                e[r] = z @ (PA[r] - PA[r].mean()) / (z @ z) - 1.0
            pred_endog = chi * G1 / 2 * s * np.sqrt(2 * kappa) / (kappa * sB * T)
            pred_eiv = -(om ** 2) * G1 / (sB ** 2 * T)
            rows.append({
                "T": T, "chi": chi, "omega2_over_s2": om_share,
                "mean_e": float(e.mean()), "se": float(e.std() / np.sqrt(R)),
                "pred_endogeneity": float(pred_endog),
                "pred_eiv": float(pred_eiv),
                "pred_total": float(pred_endog + pred_eiv)})
    return rows


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    out = {}
    if os.path.exists(OUT):
        out = json.load(open(OUT))
    ki = json.load(open(os.path.join(RES, "kappa_inf.json")))
    scr = {"dualclass": json.load(open(os.path.join(RES, "screen2.json")))["pairs"],
           "etf": json.load(open(os.path.join(RES, "screen2_etf.json")))["pairs"]}
    pc2 = json.load(open(os.path.join(RES, "powercheck2.json")))["pairs"]

    def params(tag):
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        return (v["n_h"], v["kinf"], sv["s"], sv["sigma_B"], sv["chi_hat"])

    if what in ("all", "s1"):
        print("== S1: kappa_inf on ground truth ==")
        out["S1_kappa_ground_truth"] = s1_kappa_ground_truth()
        print(f"{'n':>5s} {'HL_true':>8s} {'noise':>6s} {'k_inf/k_true med':>17s} "
              f"{'[q05,q95]':>20s} {'noise_est':>10s}")
        for r in out["S1_kappa_ground_truth"]:
            print(f"{r['n']:5d} {r['halflife_true']:8.0f} "
                  f"{r['noise_share_true']:6.2f} {r['ratio_median_over_true']:17.3f} "
                  f"  [{r['ratio_q05']:6.3f},{r['ratio_q95']:6.3f}] "
                  f"{r['noise_share_est_median']:10.3f}")
        json.dump(out, open(OUT, "w"), indent=1, default=float)

    if what in ("all", "s2"):
        print("\n== S2: independent calibration curve ==")
        out["S2_calibration"] = s2_calibration()
        c = out["S2_calibration"]
        print("df_t vs statsmodels adfuller, max|diff| =",
              c["selfcheck_df_vs_statsmodels"])
        print(f"{'Theta':>6s}" + "".join(f"{k:>9s}" for k in ["126", "504", "2016",
                                                              "8064"]) + "    mean")
        for th, row in c["table"].items():
            print(f"{th:>6s}" + "".join(f"{row[k]:9.3f}" for k in
                                        ["126", "504", "2016", "8064"])
                  + f"{c['row_means'][th]:9.3f}")
        print("50% crossing at Theta =", c["theta_50pct_crossing"],
              " max spread across n =", round(c["max_spread_across_n"], 3))
        json.dump(out, open(OUT, "w"), indent=1, default=float)

    if what in ("all", "s3"):
        print("\n== S3: independent per-pair gate ==")
        tags = ["Z_ZG", "HEI_HEIA", "EEM_IEMG", "GOOG_GOOGL", "EFA_IEFA",
                "SPY_IVV", "MDY_IJH", "VTI_SCHB", "VTI_ITOT"]
        cases = []
        for t in tags:
            n_h, kap, s, sB, chi = params(t)
            cases.append((t, n_h, kap, s, sB, float(np.clip(chi, -0.9, 0.9)),
                          [504, 1008, 1512]))
        out["S3_per_pair"] = s3_per_pair(cases)
        print(f"{'pair':12s} {'T':>5s} {'Theta':>7s} {'mine':>7s} {'round4':>7s}")
        for t, rec in out["S3_per_pair"].items():
            for T, g in rec["gate"].items():
                if "skip" in g:
                    continue
                ref = pc2[t]["gate"][T].get("pass_frac_median")
                print(f"{t:12s} {T:>5s} {g['Theta']:7.1f} {g['pass_median']:7.3f} "
                      f"{(ref if ref is not None else float('nan')):7.3f}")
        json.dump(out, open(OUT, "w"), indent=1, default=float)

    if what in ("all", "s4"):
        print("\n== S4: T-sweep of the signed primary's power ==")
        sp = json.load(open(os.path.join(RES, "statpower.json")))["pairs"]
        tags = ["SPY_IVV", "SPY_VOO", "VTI_SCHB", "MDY_IJH", "Z_ZG", "EEM_IEMG",
                "HEI_HEIA", "GOOG_GOOGL"]
        cases4 = []
        for t in tags:
            n_h, kap, s, sB, chi = params(t)
            cases4.append((t, n_h, kap, s, sB, chi, float(np.clip(chi, -0.9, 0.9))))
        out["S4_tsweep"] = s4_tsweep(cases4, [126, 252, 504, 756, 1008, 1250])
        for T, r in out["S4_tsweep"]["per_T"].items():
            print(f"T={T:>5s}  pairs={r['n_pairs']}  pooled|z|={r['pooled_z']:6.3f}  "
                  f"power2={r['power_two_sided_5pct']:.3f}  "
                  f"power1={r['power_one_sided_5pct']:.3f}")
        print("best T =", out["S4_tsweep"]["best_T"],
              " best two-sided power =",
              round(out["S4_tsweep"]["best_power_two_sided"], 3),
              " reaches 0.80:", out["S4_tsweep"]["reaches_0.80"])
        json.dump(out, open(OUT, "w"), indent=1, default=float)

    if what in ("all", "s5"):
        print("\n== S5: errors-in-variables in the I(1) regressor ==")
        out["S5_eiv"] = s5_eiv()
        print(f"{'T':>5s} {'chi':>6s} {'w2/s2':>6s} {'mean(e)':>12s} {'se':>10s} "
              f"{'pred_endog':>12s} {'pred_eiv':>12s} {'pred_tot':>12s}")
        for r in out["S5_eiv"]:
            print(f"{r['T']:5d} {r['chi']:6.2f} {r['omega2_over_s2']:6.2f} "
                  f"{r['mean_e']:12.3e} {r['se']:10.2e} {r['pred_endogeneity']:12.3e} "
                  f"{r['pred_eiv']:12.3e} {r['pred_total']:12.3e}")
        json.dump(out, open(OUT, "w"), indent=1, default=float)

    json.dump(out, open(OUT, "w"), indent=1, default=float)
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
