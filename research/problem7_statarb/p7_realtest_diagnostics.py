"""Problem 7 applied test -- DESCRIPTIVE DIAGNOSTICS AND ATTRIBUTION SUPPORT.

Everything here is descriptive.  None of it is part of the frozen decision rule; it
exists to make the primary result interpretable and to feed the mandatory attribution
step (pre-registration section 7, "Attribution, mandatory in every branch").

D-A  PnL decomposition per instrument and span: gross, trading cost, roll cost,
     trades per year, fraction of time in market, per-anchor dispersion.
D-B  POST-HOC: the section-3 OU diagnostics recomputed on the HELD-OUT sample.  These
     were deliberately NOT computed before the test (they are the hold-out); they are
     computed now, after the primary statistics are frozen, purely to attribute a
     failure to the OU specification rather than to the theorem or the test design.
D-C  dose-response against the pre-registered OU-fidelity ranking NG < HO < CL < RB.

Writes applications/problem7_statarb/results/diagnostics.json
"""
import json
import os

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller, kpss

import p7_realtest_lib as L
from engine import a_star, band, prefix_moments
from engine import fit_window_moment


def decompose(x, hand, anchors, T, tau, ctilde):
    """Gross / cost / roll decomposition of the frozen primary policy."""
    P = prefix_moments(x)
    k = ctilde / 2.0
    rows = []
    for e in anchors:
        _, mh, sh, _ = fit_window_moment(P, e - T, e)
        lo, hi, H = band(sh, mh, ctilde)
        p = x[e:e + tau]
        hv = hand[e:e + tau]
        n = p.size
        sig = np.where(p >= hi, -1, np.where(p <= lo, 1, 0)).astype(np.int8)
        nz = sig != 0
        idx = np.maximum.accumulate(np.where(nz, np.arange(n), 0))
        pos = np.where(np.cumsum(nz) > 0, sig[idx], 0).astype(np.int8)
        dp = np.where(hv[1:], 0.0, np.diff(p))
        gross = float(np.sum(pos[:-1] * dp))
        dpos = np.diff(np.concatenate([[0], pos]))
        u_trade = float(np.sum(np.abs(dpos)))
        u_term = float(abs(pos[-1]))
        u_roll = float(np.sum(np.abs(pos[:-1][hv[1:]])))
        rows.append((gross, k * u_trade, k * u_term, k * u_roll,
                     float(np.sum(np.abs(dpos) == 2)), float(np.mean(pos != 0)),
                     H, sh, mh,
                     gross - k * (u_trade + u_term + u_roll)))
    a = np.array(rows)
    lab = ["gross", "cost_trade", "cost_terminal", "cost_roll", "reversals",
           "frac_in_mkt", "H", "s_hat", "mu_hat", "pnl"]
    out = {l: float(a[:, j].mean()) for j, l in enumerate(lab)}
    out["pnl_median"] = float(np.median(a[:, -1]))
    out["pnl_q05"] = float(np.quantile(a[:, -1], 0.05))
    out["pnl_q95"] = float(np.quantile(a[:, -1], 0.95))
    out["frac_anchor_pnl_positive"] = float(np.mean(a[:, -1] > 0))
    out["trades_per_year"] = float(a[:, 4].mean() * 252 / tau)
    out["n_anchors"] = int(len(anchors))
    return out


def lrv_bartlett(x, K):
    z = x - x.mean()
    n = z.size
    g0 = float(np.dot(z, z) / n)
    tot = g0
    for k in range(1, K + 1):
        tot += 2 * (1 - k / (K + 1)) * float(np.dot(z[:-k], z[k:]) / n)
    return tot, g0


def ou_diagnostics(x, dates, hand, bdom):
    """Exactly the section-3 screening diagnostics, applied to whatever series is given."""
    lags = [1, 2, 5, 10, 21, 42, 63]
    z = x - x.mean()
    d0 = float(np.dot(z, z))
    kap = {}
    for h in lags:
        r = float(np.dot(z[:-h], z[h:]) / d0)
        kap[h] = float(-np.log(r) / h) if r > 0 else np.nan
    kv = np.array([kap[h] for h in lags if np.isfinite(kap[h])])
    y0, y1 = x[:-1], x[1:]
    zz0, zz1 = y0 - y0.mean(), y1 - y1.mean()
    rho1 = float(np.dot(zz0, zz1) / np.dot(zz0, zz0))
    lrv, g0 = lrv_bartlett(x, 250)
    db = np.diff(x)
    h = hand[1:]
    s = float(np.std(x, ddof=1))
    try:
        kp = float(kpss(x, regression="c", nlags="auto")[1])
    except Exception:
        kp = np.nan
    mon = pd.get_dummies(pd.DatetimeIndex(dates).month).values.astype(float)
    bm, *_ = np.linalg.lstsq(mon, x, rcond=None)
    r2m = float(1 - np.sum((x - mon @ bm) ** 2) / np.sum((x - x.mean()) ** 2))
    bd = pd.get_dummies(np.minimum(bdom, 22)).values.astype(float)
    bb, *_ = np.linalg.lstsq(bd, x, rcond=None)
    r2b = float(1 - np.sum((x - bd @ bb) ** 2) / np.sum((x - x.mean()) ** 2))
    return dict(n=int(x.size), s=s,
                adf_p=float(adfuller(x, regression="c", autolag="AIC")[1]), kpss_p=kp,
                kappa_h={str(k_): v for k_, v in kap.items()},
                kappa_flatness=float(np.nanmax(kv) / np.nanmin(kv)),
                kappa_lag1=float(-np.log(rho1)) if rho1 > 0 else np.nan,
                kappa_eff=float(2 * g0 / lrv) if lrv > 0 else np.nan,
                half_life_eff=float(np.log(2) * lrv / (2 * g0)) if lrv > 0 else np.nan,
                hand_mean_over_s=float(db[h].mean() / s),
                hand_t=float(db[h].mean() / (db[h].std(ddof=1) / np.sqrt(h.sum()))),
                var_frac_from_handover=float(h.sum() * db[h].var() / (db.size * db.var())),
                r2_month=r2m, r2_bdom=r2b,
                range_over_s=float((x.max() - x.min()) / s))


def main():
    res = dict(DA={}, DB={}, DC={})
    for i in L.INSTS:
        S = L.get_sample(i)
        anc = L.anchors_for(S["n"])
        ct = L.ctilde_of(i)
        res["DA"][i] = {}
        for T in (40, 100, 250, 1000):
            d = decompose(S["x"], S["hand"], anc, T, L.TAU, ct)
            d["rho"] = d["pnl"] / L.TAU / L.SCREEN[i]["s"]
            d["H_over_ctilde"] = d["H"] / ct
            res["DA"][i][str(T)] = d

        # D-B: post-hoc hold-out diagnostics, and the screening ones recomputed the same way
        raw = L.load_raw(i)
        n = len(raw); sn = int(round(L.SCREEN_FRAC * n))
        for tag, sl in (("screening", slice(0, sn)), ("heldout", slice(sn, n))):
            d = raw.iloc[sl].reset_index(drop=True)
            b = (d["c2"] - d["c1"]).values.astype(float)
            hd = d["is_handover"].astype(str).str.lower().eq("true").values
            res["DB"].setdefault(i, {})[tag] = ou_diagnostics(
                b, d["date"].values, hd, d["bdom"].values)
        res["DB"][i]["level_shift_over_s"] = float(
            (res["DB"][i]["heldout"]["s"] * 0 +
             np.mean(L.get_sample(i, "primary")["raw"]) -
             np.mean(L.get_sample(i, "screening")["raw"])) / L.SCREEN[i]["s"])

    # D-D: how often does an OU with the screening kappa_eff say the band is crossed,
    # versus how often it actually is?  Lemma 1: E[cycle] = sqrt(2 pi)*2*G(a*)/kappa.
    from scipy.integrate import quad
    res["DD"] = {}
    for i in L.INSTS:
        p = L.a_pred_days(i)
        G = quad(lambda u: np.exp(u * u / 2), 0.0, p["a_star"])[0]
        obs = {T: res["DA"][i][T]["reversals"] for T in ("40", "100", "250", "1000")}
        d = dict(a_star=p["a_star"],
                 observed_reversals_per_tau=obs,
                 s_heldout_over_s_screening=float(
                     res["DB"][i]["heldout"]["s"] / L.SCREEN[i]["s"]))
        # Reported for BOTH reversion speeds: kappa_eff (the theorem's Var(mu_hat) speed,
        # but inflated here by the un-removed annual seasonality, declared violation #2)
        # and kappa_lag1.  The conclusion must not depend on which one is used.
        for tag, k in (("eff", L.SCREEN[i]["kappa_eff"]),
                       ("lag1", L.SCREEN[i]["kappa_lag1"])):
            cyc = np.sqrt(2 * np.pi) * 2 * G / k           # calendar days per full cycle
            d[f"kappa_{tag}"] = float(k)
            d[f"ou_cycle_days_{tag}"] = float(cyc)
            d[f"ou_reversals_per_tau_{tag}"] = float(2 * L.TAU / cyc)
            d[f"ratio_at_T1000_{tag}"] = float(obs["1000"] / (2 * L.TAU / cyc))
        res["DD"][i] = d
    # D-E: Lemma 2 says the sample sd and the exact AR(1) MLE have the SAME first-order
    # variance under a true OU, so the theorem is insensitive to which the trader uses.
    # Robustness arm 9.2 changes the answer materially, so measure the divergence directly:
    # s_hat_AR1 / s_hat_moment on the actual training windows.
    res["DE"] = {}
    for i in L.INSTS:
        S = L.get_sample(i)
        anc = L.anchors_for(S["n"])
        P = prefix_moments(S["x"])
        Q = L.ar1_prefix(S["x"], ~S["hand"])
        row = {}
        for T in (100, 1000):
            r, rho_h = [], []
            for e in anc:
                _, _, sm, _ = fit_window_moment(P, e - T, e)
                _, _, sa, rh = L.ar1_window(Q, e - T, e)
                if np.isfinite(sa) and sm > 0:
                    r.append(sa / sm); rho_h.append(rh)
            r, rho_h = np.array(r), np.array(rho_h)
            row[str(T)] = dict(median=float(np.median(r)),
                               q05=float(np.quantile(r, .05)),
                               q95=float(np.quantile(r, .95)),
                               median_rho_hat=float(np.median(rho_h)),
                               rho_hat_q=[float(np.quantile(rho_h, q))
                                          for q in (.05, .25, .5, .75, .95)],
                               frac_rho_hat_ge_1=float(np.mean(rho_h >= 1.0)),
                               frac_above_1p5=float(np.mean(r > 1.5)))
        res["DE"][i] = row
    res["DC"] = dict(fidelity_rank=L.FIDELITY_RANK,
                     note="rank 1 = most OU-faithful (section 3); "
                          "dose-response read-out is rho_bar and a_hat by rank")
    os.makedirs(L.RESULTS, exist_ok=True)
    with open(os.path.join(L.RESULTS, "diagnostics.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)

    print("D-A  PnL decomposition (primary cost arm), per evaluation window of 504 d")
    hdr = f"{'inst':4s} {'T':>5s} {'gross':>9s} {'c_trade':>8s} {'c_roll':>7s} {'c_term':>7s}" \
          f" {'pnl':>9s} {'rho/day':>9s} {'tr/yr':>6s} {'inmkt':>6s} {'H/c~':>6s} {'q05':>8s} {'q95':>8s} {'f>0':>5s}"
    print(hdr)
    for i in L.INSTS:
        for T in ("40", "100", "250", "1000"):
            d = res["DA"][i][T]
            print(f"{i:4s} {T:>5s} {d['gross']:9.4f} {d['cost_trade']:8.4f} {d['cost_roll']:7.4f}"
                  f" {d['cost_terminal']:7.4f} {d['pnl']:9.4f} {d['rho']:9.5f}"
                  f" {d['trades_per_year']:6.1f} {d['frac_in_mkt']:6.3f} {d['H_over_ctilde']:6.2f}"
                  f" {d['pnl_q05']:8.3f} {d['pnl_q95']:8.3f} {d['frac_anchor_pnl_positive']:5.2f}")
    print("\nD-B  OU diagnostics: screening (pre-registered) vs held-out (POST HOC)")
    for i in L.INSTS:
        for tag in ("screening", "heldout"):
            d = res["DB"][i][tag]
            print(f"  {i:3s} {tag:10s} n={d['n']:5d} adf_p={d['adf_p']:.2e} "
                  f"kappa_flat={d['kappa_flatness']:6.2f} k_lag1={d['kappa_lag1']:.4f} "
                  f"k_eff={d['kappa_eff']:.4f} hl_eff={d['half_life_eff']:6.1f} "
                  f"s={d['s']:.5f} range/s={d['range_over_s']:5.1f} r2_month={d['r2_month']:.3f}")
        print(f"      mean level shift held-out minus screening = "
              f"{res['DB'][i]['level_shift_over_s']:+.2f} screening sd")
    print("\nD-D  band-crossing rate: OU prediction vs reality, per 504 d evaluation window")
    print(f"{'inst':5s} {'a*':>6s} {'k_eff':>7s} {'cyc':>7s} {'rev/tau':>8s} "
          f"{'k_lag1':>7s} {'cyc':>7s} {'rev/tau':>8s} {'observed':>9s} "
          f"{'ratio_eff':>10s} {'ratio_lag1':>11s} {'sHO/sSC':>8s}")
    for i in L.INSTS:
        d = res["DD"][i]
        print(f"{i:5s} {d['a_star']:6.3f} {d['kappa_eff']:7.4f} "
              f"{d['ou_cycle_days_eff']:7.1f} {d['ou_reversals_per_tau_eff']:8.1f} "
              f"{d['kappa_lag1']:7.4f} {d['ou_cycle_days_lag1']:7.1f} "
              f"{d['ou_reversals_per_tau_lag1']:8.1f} "
              f"{d['observed_reversals_per_tau']['1000']:9.1f} "
              f"{d['ratio_at_T1000_eff']:10.3f} {d['ratio_at_T1000_lag1']:11.3f} "
              f"{d['s_heldout_over_s_screening']:8.2f}")
    print("\nD-E  Lemma 2 equivalence on real windows: s_hat(AR1 MLE) / s_hat(sample sd)")
    print(f"{'inst':5s} {'T':>5s} {'ratio q05':>10s} {'median':>10s} "
          f"{'rho_hat med':>12s} {'frac rho>=1':>12s} {'frac ratio>1.5':>15s}")
    for i in L.INSTS:
        for T in ("100", "1000"):
            d = res["DE"][i][T]
            print(f"{i:5s} {T:>5s} {d['q05']:10.3f} {d['median']:10.4g} "
                  f"{d['median_rho_hat']:12.4f} {d['frac_rho_hat_ge_1']:12.3f} "
                  f"{d['frac_above_1p5']:15.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
