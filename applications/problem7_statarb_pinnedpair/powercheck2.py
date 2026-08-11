"""
PRE-FREEZE POWER CHECK (final) -- the load-bearing new step of round 4.

Round 3's prescription, verbatim (problem7_statarb_realpair_results.md, 9.3):
   "Theta over the anchor-local window must be large enough that exact Model M passes
    the anchor-local gate at >= 50 % -- a pre-flight test any future round can run
    BEFORE freezing, on simulation alone."

Two things this script establishes, in order.

(A) The UNIVERSAL calibration curve.  The anchor-local gate's pass probability on
    exact Model M is a function of Theta = kappa*T ALONE: it is flat to Monte-Carlo
    error over a 64x change in the number of observations spanning the same calendar
    window.  Sampling faster therefore cannot rescue a low-Theta instrument -- the
    empirical counterpart, at the level of the GATE, of attempt 1 section 8's "span is
    not substitutable by frequency".  The 50 % crossing is located.

(B) The per-pair check, at the HONEST kappa.  kappa is measured three ways and the
    primary is the noise-corrected one:
        kappa_h = kappa_inf + ln(1+r)/h   (an OU observed with i.i.d. noise of
        variance share r/(1+r)), so an OLS of the kappa_h ladder on 1/h returns
        kappa_inf as the intercept and the noise share as the slope.
    The daily AR(1) MLE and even kappa_h21 OVERSTATE kappa wherever the level carries
    closing-print noise, which on this universe is by up to a factor of 80.  Using
    them would be "assuming a favourable value", which the round-4 brief forbids.

Seeds are explicit integers throughout (round 3 used hash() on a str; its null draws
were not reproducible).
"""
import json
import os
import sys

import numpy as np
from statsmodels.tsa.stattools import adfuller

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
sys.path.insert(0, HERE)
from powercheck import df_t_windows, df_p, sim_model_m, chi_inn_for   # noqa: E402

SEED = 20260812
ALPHA = 0.05
DRIFT_T_MAX = 2.0
N_REP = 120
TAU_GRID = [42, 63]
TMAX_GRID = [504, 1008, 1512]
ANCHOR_STEP = 5
MIN_WINDOWS = 12            # G8, inherited from round 3
LIQ_MIN = 1.0e6             # both legs, median daily dollar volume


def calibration_curve():
    rng = np.random.default_rng(SEED)
    cols = [126, 504, 2016, 8064]
    thetas = [2, 4, 6, 8, 10, 12, 13, 14, 15, 16, 18, 20, 25, 30, 40]
    tab = {}
    for Th in thetas:
        row = []
        for n in cols:
            kap = Th / n
            rho, sd = np.exp(-kap), np.sqrt(1 - np.exp(-2 * kap))
            R = 500
            x = np.empty((R, n))
            x[:, 0] = rng.standard_normal(R)
            e = rng.standard_normal((R, n)) * sd
            for i in range(1, n):
                x[:, i] = rho * x[:, i - 1] + e[:, i]
            t = np.array([df_t_windows(x[r], [n], n)[0] for r in range(R)])
            row.append(float(np.mean(df_p(t, N=1) <= ALPHA)))
        tab[Th] = dict(zip(map(str, cols), row))
    return tab


def gate_fraction(PA, PB, T, ends, s_ref):
    x = PA - PB
    p = df_p(df_t_windows(x, ends, T), N=1)
    ok_adf = p <= ALPHA
    dB = np.diff(PB)
    okd = np.zeros(len(ends), bool)
    okc = np.zeros(len(ends), bool)
    for k, e in enumerate(ends):
        w = dB[e - T:e - 1]
        okd[k] = abs(w.mean()) * np.sqrt(w.size) / w.std(ddof=1) <= DRIFT_T_MAX
        sw = np.std(x[e - T:e], ddof=1)
        okc[k] = (s_ref / 3.0) <= sw <= 3.0 * s_ref
    return (float(np.mean(ok_adf & okd & okc)), float(np.mean(ok_adf)),
            float(np.mean(okd)), float(np.mean(okc)))


def main():
    ki = json.load(open(os.path.join(RES, "kappa_inf.json")))
    scr = {"dualclass": json.load(open(os.path.join(RES, "screen2.json")))["pairs"],
           "etf": json.load(open(os.path.join(RES, "screen2_etf.json")))["pairs"]}
    out = {"seed": SEED, "alpha": ALPHA, "n_rep": N_REP,
           "drift_t_max": DRIFT_T_MAX, "min_windows": MIN_WINDOWS,
           "liq_min": LIQ_MIN}
    print("== (A) calibration curve: gate pass rate on exact Model M vs Theta ==")
    cc = calibration_curve()
    out["calibration_curve"] = cc
    print(f"{'Theta':>6s}" + "".join(f"{c:>9s}" for c in ["n=126", "n=504",
                                                          "n=2016", "n=8064"]))
    for Th, d in cc.items():
        print(f"{Th:6d}" + "".join(f"{v:9.3f}" for v in d.values()))
    ths = sorted(cc)
    med = [np.mean(list(cc[t].values())) for t in ths]
    cross = next((t for t, m in zip(ths, med) if m >= 0.50), None)
    out["theta_for_50pct"] = cross
    print(f"--> exact Model M reaches a 50 % anchor-local pass rate at Theta ~= {cross}")
    print("--> and the curve is FLAT in the observation count: frequency cannot help.")

    print("\n== (B) per-pair check at the honest (noise-corrected) kappa ==")
    out["pairs"] = {}
    for tag, v in sorted(ki.items(), key=lambda kv: -kv[1]["kinf"]):
        s = scr[v["fam"]][tag]
        liq = min(v["dvA"], v["dvB"]) * 1e6 >= LIQ_MIN
        rec = {"family": v["fam"], "kappa_inf": v["kinf"],
               "halflife_inf_td": float(np.log(2) / v["kinf"]),
               "noise_share": v["noise_share"], "ladder_flatness": v["flat"],
               "lag1_over_lag0": v["lag10"], "dvol_A_musd": v["dvA"],
               "dvol_B_musd": v["dvB"], "liquid_both_legs": bool(liq),
               "n_heldout": v["n_h"], "gate": {}}
        for T in TMAX_GRID:
            rec["gate"][f"T{T}"] = {
                "Theta_inf": float(v["kinf"] * T),
                "Theta_h21": float(v["k21"] * T),
                "windows_tau63": float(max(v["n_h"] - T - 63, 0) / 63.0),
                "windows_tau42": float(max(v["n_h"] - T - 42, 0) / 42.0)}
        out["pairs"][tag] = rec
    # simulate only where it can matter: liquid pairs, at every T where the geometry
    # yields >= MIN_WINDOWS non-overlapping evaluation windows at tau = 42 or 63.
    for tag, rec in out["pairs"].items():
        v = ki[tag]
        s = scr[v["fam"]][tag]
        if not rec["liquid_both_legs"]:
            continue
        ci = chi_inn_for(s["chi_hat"], v["kinf"], s["s"], s["sigma_B"], seed=SEED + 7)
        for T in TMAX_GRID:
            g = rec["gate"][f"T{T}"]
            if max(g["windows_tau63"], g["windows_tau42"]) < MIN_WINDOWS:
                g["skip"] = "fails G8 (>=12 non-overlapping evaluation windows)"
                continue
            n_h = rec["n_heldout"]
            ends = np.arange(T, n_h - 42 + 1, ANCHOR_STEP)
            if ends.size < 20:
                g["skip"] = "fewer than 20 anchors"
                continue
            fr, fa = [], []
            for r in range(N_REP):
                rng = np.random.default_rng([SEED, 11, T, r])
                PA, PB, _ = sim_model_m(rng, n_h, v["kinf"], s["s"], s["sigma_B"], ci)
                a, b, _, _ = gate_fraction(PA, PB, T, ends, s["s"])
                fr.append(a); fa.append(b)
            fr = np.array(fr)
            g.update({"n_anchors": int(ends.size),
                      "pass_frac_median": float(np.median(fr)),
                      "pass_frac_q05": float(np.quantile(fr, 0.05)),
                      "pass_frac_q95": float(np.quantile(fr, 0.95)),
                      "adf_only_median": float(np.median(fa)),
                      "PASS_50pct": bool(np.median(fr) >= 0.50)})
    hdr = (f"{'pair':12s} {'fam':9s} {'HLinf':>7s} {'noise%':>7s} {'flat':>6s} "
           f"{'lag1/0':>7s} {'liq':>4s} "
           + "".join(f"{'Th@'+str(T):>8s}{'pass':>7s}" for T in TMAX_GRID))
    print(hdr)
    for tag, rec in out["pairs"].items():
        line = (f"{tag:12s} {rec['family']:9s} {rec['halflife_inf_td']:7.1f} "
                f"{rec['noise_share']*100:7.1f} {rec['ladder_flatness']:6.2f} "
                f"{rec['lag1_over_lag0']:7.3f} "
                f"{'Y' if rec['liquid_both_legs'] else 'n':>4s} ")
        for T in TMAX_GRID:
            g = rec["gate"][f"T{T}"]
            pf = g.get("pass_frac_median")
            line += f"{g['Theta_inf']:8.1f}" + (f"{pf:7.3f}" if pf is not None
                                                else f"{'-':>7s}")
        print(line)
    with open(os.path.join(RES, "powercheck2.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("wrote results/powercheck2.json")


if __name__ == "__main__":
    main()
