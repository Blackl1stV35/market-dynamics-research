"""Attribution diagnostics for the perp-basis exploratory run.

Two of these are the checks the first applied test's adversarial verification said a
genuine test would need, and they are the reason this write-up says what it says:

  D2  the band-crossing gate G3a, recomputed period by period.  G3a is the gate that
      produced the pre-registration's NO-GO and that admitted DOGEUSDT.  It is
      evaluated on the pooled screening window; here it is evaluated on every
      sub-period, INCLUDING sub-periods of the screening window itself, which is
      where its non-transferability is visible without touching held-out data.
  D4  ADF on the MODELLED level and on the cumulated TRADED stream, both subsamples,
      with and without a trend term -- the first test's downgrade A in the form it
      can take here (nothing is deleted, but the two streams are still not the same
      series and the difference must be measured, not assumed).

Everything below is a diagnostic.  None of it enters any pre-registered statistic.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from statsmodels.tsa.stattools import adfuller

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402
import pb_engine as PB                                              # noqa: E402

BPH = 4                                     # bars per hour at 15 min
DAY = 96


def g3a_stat(x, ct, tau=L.TAU):
    """The frozen G3a construction: band from THIS window's own (mean, sd), no
    execution lag, reversals counted and scaled to one evaluation window."""
    s = float(x.std(ddof=1))
    mu = float(x.mean())
    a = L.a_star(ct / s)
    lo, hi = mu - s * a, mu + s * a
    sig = np.where(x >= hi, -1, np.where(x <= lo, 1, 0))
    nz = sig != 0
    j = np.maximum.accumulate(np.where(nz, np.arange(x.size), 0))
    pos = np.where(np.cumsum(nz) > 0, sig[j], 0)
    rev = int(np.sum(np.abs(np.diff(pos)) == 2))
    ke = L.kappa_eff(x, min(168 * BPH, x.size // 8))
    G = float(np.exp(a * a / 2) * L.D(a))
    ou = ke * tau / (np.sqrt(2 * np.pi) * G)
    return dict(n=int(x.size), s_bp=s * 1e4, mean_bp=mu * 1e4, c=ct / s, a_star=a,
                band_bp=s * a * 1e4, reversals=rev,
                rev_per_tau=rev * tau / x.size, kappa_eff=ke,
                ou_implied_rev=ou, cross_ratio=rev * tau / x.size / ou if ou else np.nan)


def g2_stat(x, y=None, bw=24 * BPH):
    """HAC t of beta in  (PnL-bearing increment)_{t+1} = a + b (x_t - xbar).
    `y` defaults to the modelled increment; pass the traded stream to gate on it."""
    z = x - x.mean()
    dy = np.diff(x) if y is None else y
    b1, t1 = L.ols_t(dy[1:], np.column_stack([np.ones(x.size - 2), z[:-2]]), bw)
    b0, t0 = L.ols_t(dy, np.column_stack([np.ones(x.size - 1), z[:-1]]), bw)
    return dict(beta_nolag=float(b0[1]), t_nolag=float(t0[1]),
                beta_lag1=float(b1[1]), t_lag1=float(t1[1]))


def main():
    fz = L.frozen()
    s15 = fz["screen15"]
    ss = s15["s_bp"] * 1e-4
    ct = L.CTILDE_T2
    d = L.load()
    sc, ho = L.split(d["x"].size)
    xs, xh = d["x"][sc], d["x"][ho]
    smp = L.sample(d, "heldout")
    scr = L.sample(d, "screen")
    anc = L.anchors(smp["n"])
    out = {}

    # ---- D1  the level's own scale, quarter by quarter
    q = DAY * 91
    rows = []
    for i in range(0, d["x"].size - q, q):
        seg = d["x"][i:i + q]
        rows.append(dict(
            start_ms=float(d["t"][i]),
            subsample=("screen" if i + q <= sc.stop
                       else ("straddle" if i < sc.stop else "heldout")),
            s_bp=float(seg.std(ddof=1) * 1e4), mean_bp=float(seg.mean() * 1e4),
            c_at_T2=float(ct / seg.std(ddof=1))))
    out["D1_quarterly_scale"] = rows
    out["D1_summary"] = dict(
        s_screen_bp=float(xs.std(ddof=1) * 1e4), s_heldout_bp=float(xh.std(ddof=1) * 1e4),
        mean_screen_bp=float(xs.mean() * 1e4), mean_heldout_bp=float(xh.mean() * 1e4),
        ratio_s_heldout_over_screen=float(xh.std(ddof=1) / xs.std(ddof=1)),
        c_screen=float(ct / xs.std(ddof=1)), c_heldout=float(ct / xh.std(ddof=1)),
        s_screen_first_half_bp=float(xs[:xs.size // 2].std(ddof=1) * 1e4),
        s_screen_second_half_bp=float(xs[xs.size // 2:].std(ddof=1) * 1e4),
        s_screen_last_quarter_bp=float(xs[-xs.size // 4:].std(ddof=1) * 1e4),
        s_heldout_last_year_bp=float(xh[-DAY * 365:].std(ddof=1) * 1e4))

    # ---- D2  the crossing gate, period by period
    g3 = {"screen_pooled_FROZEN_GATE": g3a_stat(xs, ct),
          "screen_first_half": g3a_stat(xs[:xs.size // 2], ct),
          "screen_second_half": g3a_stat(xs[xs.size // 2:], ct),
          "screen_last_quarter": g3a_stat(xs[-xs.size // 4:], ct),
          "heldout_pooled": g3a_stat(xh, ct)}
    for k in range(3):
        seg = xh[k * DAY * 365:(k + 1) * DAY * 365]
        if seg.size > DAY * 30:
            g3[f"heldout_year{k}"] = g3a_stat(seg, ct)
    # the same statistic on each evaluation window actually used
    per_anchor = [g3a_stat(smp["x"][e:e + L.TAU], ct)["rev_per_tau"] for e in anc]
    g3["per_eval_window_insample_band_q"] = [float(np.percentile(per_anchor, p))
                                             for p in (5, 50, 95)]
    out["D2_crossing_gate"] = g3

    # ---- D3  the tradeable-reversion gate G2, period by period, both streams
    out["D3_G2"] = {
        "screen_modelled_FROZEN_GATE": g2_stat(xs),
        "screen_traded_stream": g2_stat(xs, scr["u"]),
        "heldout_modelled": g2_stat(xh),
        "heldout_traded_stream": g2_stat(xh, smp["u"]),
        "screen_last_quarter_modelled": g2_stat(xs[-xs.size // 4:]),
        "heldout_last_year_modelled": g2_stat(xh[-DAY * 365:])}

    # ---- D4  unit-root behaviour of the modelled vs the traded level
    def adf_pair(x, u, thin):
        xt = np.concatenate([[x[0]], x[0] + np.cumsum(u)])
        return dict(
            thin=thin,
            adf_c_modelled=float(adfuller(x[::thin], regression="c", autolag="AIC")[1]),
            adf_c_traded=float(adfuller(xt[::thin], regression="c", autolag="AIC")[1]),
            adf_ct_modelled=float(adfuller(x[::thin], regression="ct", autolag="AIC")[1]),
            adf_ct_traded=float(adfuller(xt[::thin], regression="ct", autolag="AIC")[1]),
            total_change_modelled_over_s=float((x[-1] - x[0]) / ss),
            total_change_traded_over_s=float((xt[-1] - xt[0]) / ss),
            cum_wedge_over_s=float(np.sum(u - np.diff(x)) / ss),
            corr_u_dx=float(np.corrcoef(u, np.diff(x))[0, 1]))
    out["D4_unit_root"] = {
        "screen": {f"thin{t}": adf_pair(xs, scr["u"], t) for t in (4, 16)},
        "heldout": {f"thin{t}": adf_pair(xh, smp["u"], t) for t in (4, 16)}}

    # ---- D5  what the policy actually did
    g, _ = L.run_case(smp, ct)
    f = g["full"]
    Ac, share_th, _, astar, _ = L.script_A(ct / ss, s15["kappa_eff"])
    ke_h = L.kappa_eff(xh, 168 * BPH)
    G = float(np.exp(astar * astar / 2) * L.D(astar))
    out["D5_policy"] = dict(
        reversals_per_tau=f["reversals"].mean(axis=0).tolist(),
        reversals_q=[np.percentile(f["reversals"], p, axis=0).tolist()
                     for p in (5, 50, 95)],
        units_per_tau=f["units"].mean(axis=0).tolist(),
        frac_in_market=f["frac_in_market"].mean(axis=0).tolist(),
        ou_implied_rev_screening_kappa=float(
            s15["kappa_eff"] * L.TAU / (np.sqrt(2 * np.pi) * G)),
        ou_implied_rev_heldout_kappa=float(ke_h * L.TAU / (np.sqrt(2 * np.pi) * G)),
        frozen_G3a_screening_value=float(s15["rev_per_tau"]),
        G3a_threshold=8.0,
        preregistration_negative_rate_floor="below ~2 completed reversals per "
                                            "evaluation window the pipeline returns "
                                            "a NEGATIVE rate on exact-OU data (V1/V4)")

    # ---- D6  band geometry vs the level's own scale
    P = PB.prefix_moments(smp["x"])
    Hs, sh, sr, mdev = [], [], [], []
    for e in anc:
        sd_ev = float(smp["x"][e:e + L.TAU].std(ddof=1))
        mu_ev = float(smp["x"][e:e + L.TAU].mean())
        for T in L.T_GRID:
            _, mu, s_, _ = PB.fit_window_moment(P, e - T, e)
            _, _, H = PB.band(s_, mu, ct)
            Hs.append(H); sh.append(s_); sr.append(sd_ev)
            mdev.append(abs(mu - mu_ev) / sd_ev)
    Hs, sh, sr, mdev = map(np.array, (Hs, sh, sr, mdev))
    out["D6_band_geometry"] = dict(
        H_bp_q=[float(np.percentile(Hs, p) * 1e4) for p in (5, 50, 95)],
        H_over_ctilde_q=[float(np.percentile(Hs / ct, p)) for p in (5, 50, 95)],
        s_hat_bp_q=[float(np.percentile(sh, p) * 1e4) for p in (5, 50, 95)],
        eval_window_sd_bp_q=[float(np.percentile(sr, p) * 1e4) for p in (5, 50, 95)],
        H_over_eval_sd_q=[float(np.percentile(Hs / sr, p)) for p in (5, 50, 95)],
        band_in_eval_sds_median=float(np.median(Hs / sr)),
        mu_hat_dev_in_eval_sds_q=[float(np.percentile(mdev, p)) for p in (5, 50, 95)],
        note="a Bertram band placed at a*(c) x s_hat is crossed at a useful rate "
             "only if s_hat tracks the scale of the evaluation window")

    # ---- D7  Lemma 2 specification test (known null: s_MLE/s_sample = 1)
    rat, rho_hat = [], []
    for e in anc:
        for T in L.T_GRID:
            _, _, sm, _ = PB.fit_window_moment(P, e - T, e)
            _, _, sl, rh = PB.fit_window(P, e - T, e)
            rat.append(sl / sm); rho_hat.append(rh)
    rat, rho_hat = np.array(rat), np.array(rho_hat)
    per_T = {}
    for i, T in enumerate(L.T_GRID):
        r = rat[i::len(L.T_GRID)]
        rh = rho_hat[i::len(L.T_GRID)]
        per_T[T] = dict(median_ratio=float(np.median(r)),
                        frac_rho_ge_1=float(np.mean(rh >= 1)),
                        q=[float(np.percentile(r, p)) for p in (5, 50, 95)])
    out["D7_lemma2_spec_test"] = dict(overall_median=float(np.median(rat)),
                                      frac_rho_ge_1=float(np.mean(rho_hat >= 1)),
                                      per_T=per_T)

    # ---- D8  P&L decomposition and episodes
    rho = L.rho(g, ss)
    yr = np.array([int(np.floor(smp["t"][e] / 1000 / 86400 / 365.25 + 1970))
                   for e in anc])
    out["D8_episodes"] = dict(
        gross_over_s=(f["price_pnl"].mean(axis=0) / ss).tolist(),
        cost_over_s=(f["cost"].mean(axis=0) / ss).tolist(),
        model_gross_over_s=(f["model_pnl"].mean(axis=0) / ss).tolist(),
        carry_over_s=(f["carry_pnl"].mean(axis=0) / ss).tolist(),
        gross_positive_at_all_spans=bool(np.all(f["price_pnl"].mean(axis=0) > 0)),
        frac_anchors_positive=(rho > 0).mean(axis=0).tolist(),
        median_rho=np.median(rho, axis=0).tolist(),
        mean_excl_worst_10pct=[float(np.mean(np.sort(rho[:, i])[
            int(np.ceil(0.1 * rho.shape[0])):])) for i in range(len(L.T_GRID))],
        by_year={int(y): dict(n=int(np.sum(yr == y)),
                              rho=rho[yr == y].mean(axis=0).tolist())
                 for y in sorted(set(yr.tolist()))},
        wedge_effect_on_pnl_over_s=((f["price_pnl"] - f["model_pnl"]).mean(axis=0)
                                    / ss).tolist())

    # ---- D9  carry economics (excluded from the primary, reported for completeness)
    gf, _ = L.run_case(smp, ct, with_funding=True)
    out["D9_carry"] = dict(
        carry_per_bar_over_s=(gf["full"]["carry_pnl"].mean(axis=0) / ss).tolist(),
        carry_annualised_pct=(gf["full"]["carry_pnl"].mean(axis=0)
                              * 96 * 365.25 * 100).tolist(),
        net_with_carry_over_s=((gf["full"]["price_pnl"] - gf["full"]["cost"]
                                + gf["full"]["carry_pnl"]).mean(axis=0) / ss).tolist(),
        heldout_funding_mean_bp_per_8h=float(np.mean(smp["f_rate"]) * 1e4),
        heldout_funding_frac_positive=float(np.mean(smp["f_rate"] > 0)),
        corr_funding_basis=float(np.corrcoef(
            smp["f_rate"], smp["x"][np.clip(smp["f_idx"], 0, smp["n"] - 1)])[0, 1]),
        n_stamps=int(smp["f_idx"].size))

    # ---- D10  is the scale collapse specific to DOGEUSDT?  (no PnL computed)
    others = {}
    for sym in ("BNBUSDT", "FILUSDT", "THETAUSDT", "KNCUSDT"):
        dd = L.load(sym)
        s2, h2 = L.split(dd["x"].size)
        a, b = dd["x"][s2], dd["x"][h2]
        others[sym] = dict(
            s_screen_bp=float(a.std(ddof=1) * 1e4),
            s_heldout_bp=float(b.std(ddof=1) * 1e4),
            ratio=float(b.std(ddof=1) / a.std(ddof=1)),
            s_heldout_last_year_bp=float(b[-DAY * 365:].std(ddof=1) * 1e4),
            c_screen=float(ct / a.std(ddof=1)), c_heldout=float(ct / b.std(ddof=1)),
            G3a_screen=g3a_stat(a, ct)["rev_per_tau"],
            G3a_heldout=g3a_stat(b, ct)["rev_per_tau"])
    others["DOGEUSDT"] = dict(
        s_screen_bp=float(xs.std(ddof=1) * 1e4),
        s_heldout_bp=float(xh.std(ddof=1) * 1e4),
        ratio=float(xh.std(ddof=1) / xs.std(ddof=1)),
        s_heldout_last_year_bp=float(xh[-DAY * 365:].std(ddof=1) * 1e4),
        c_screen=float(ct / xs.std(ddof=1)), c_heldout=float(ct / xh.std(ddof=1)),
        G3a_screen=g3["screen_pooled_FROZEN_GATE"]["rev_per_tau"],
        G3a_heldout=g3["heldout_pooled"]["rev_per_tau"])
    out["D10_scale_collapse_panelwide"] = others

    # ---- D11  what the paired anchor design silently excludes
    #      (the first applied test was downgraded because a pooled statistic
    #       dropped a third of one instrument's anchors without saying so; the
    #       analogous audit here is: which calendar time does the design never
    #       actually evaluate, and is it representative?)
    a0, a1 = int(anc[0]), int(anc[-1])
    ev = smp["x"][a0:a1 + L.TAU]
    head = smp["x"][:a0]
    tail = smp["x"][a1 + L.TAU:]
    p15 = L._read_klines(L.DATA / f"{L.SYMBOL}_perp_15m.csv")
    s15m = L._read_klines(L.DATA / f"{L.SYMBOL}_spot_15m.csv")
    missing = np.setdiff1d(p15["open_time_ms"], s15m["open_time_ms"])
    out["D11_design_coverage"] = dict(
        heldout_start_ms=float(smp["t"][0]), heldout_end_ms=float(smp["t"][-1]),
        evaluated_start_ms=float(smp["t"][a0]),
        evaluated_end_ms=float(smp["t"][a1 + L.TAU - 1]),
        n_bars_heldout=int(smp["n"]),
        n_bars_never_evaluated_head=int(a0),
        n_bars_never_evaluated_tail=int(smp["n"] - (a1 + L.TAU)),
        frac_of_heldout_evaluated=float((a1 + L.TAU - a0) / smp["n"]),
        s_bp_evaluated=float(ev.std(ddof=1) * 1e4),
        s_bp_head_training_only=float(head.std(ddof=1) * 1e4),
        s_bp_tail=float(tail.std(ddof=1) * 1e4) if tail.size > 2 else None,
        mean_bp_evaluated=float(ev.mean() * 1e4),
        note="T_max = 35 040 bars = 365 days, so the first calendar year of the "
             "held-out subsample is consumed as training for the first anchor and "
             "is never evaluated.  The evaluated span is therefore the LAST ~2.3 "
             "years, which is also the lowest-basis-volatility era in the sample.",
        n_bars_dropped_by_leg_alignment=int(missing.size),
        alignment_drops_all_before_heldout=bool((missing < smp["t"][0]).all()),
        heldout_bars_dropped_by_alignment=int(np.sum(missing >= smp["t"][0])))

    (L.RES / "pb_diagnostics.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:9000])


if __name__ == "__main__":
    main()
