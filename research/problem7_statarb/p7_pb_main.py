"""The pre-registered EXPLORATORY single-instrument run (DOGEUSDT, Delta = 15 min).

Pre-registration section 9.3, verbatim: "The primary test is NOT RUN. ... A single-instrument
EXPLORATORY run on DOGEUSDT will be executed and reported with the full statistical
apparatus, and is labelled exploratory throughout: it cannot produce CONFIRMING,
REFUTING or AMBIGUOUS, and no claim about the theorem's applicability may be drawn
from it."

This script computes exactly that apparatus: P1 (self-protection), P2a/P2b (the 1/T
law and its functional form), P3a/P3b (the predicted curve and break-even constant)
and P4 (the mu/s channel decomposition), at every pre-registered cost arm, against
N1 (batch-means Student-t) and N2 (increment permutation, primary) and with the
N3 / N4a / N4b attribution controls.

The decision rule of section 9.1 is also evaluated mechanically, and reported as
what it is: an arithmetic exercise that CANNOT produce a verdict, because
section 9.2 requires a strict majority of at least three panel instruments.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402
import pb_engine as PB                                              # noqa: E402


def load_null(kind):
    p = L.RES / f"pb_null_{kind}.json"
    return json.loads(p.read_text()) if p.exists() else None


def pvals(real, draws, side="ge"):
    """p = (1 + #{null >= real}) / (n+1)  (or <=), elementwise over the T grid."""
    d = np.asarray(draws, float)
    r = np.asarray(real, float)
    n = d.shape[0]
    cnt = (d >= r).sum(axis=0) if side == "ge" else (d <= r).sum(axis=0)
    return (1.0 + cnt) / (n + 1.0)


def placebo_size(draws, alpha=0.05):
    """Leave-one-out size of the N2 placebo at nominal `alpha`, per span."""
    d = np.asarray(draws, float)
    n = d.shape[0]
    rank = (d[:, None, :] >= d[None, :, :]).sum(axis=1)     # includes self
    p = rank / n
    return (p <= alpha).mean(axis=0)


def main():
    fz = L.frozen()
    s15 = fz["screen15"]
    ss = s15["s_bp"] * 1e-4
    kap = s15["kappa_eff"]
    arms = L.cost_arms(fz)
    d = L.load()
    smp = L.sample(d, "heldout")
    anc = L.anchors(smp["n"])
    n2 = load_null("N2")
    n3 = load_null("N3")
    v4 = load_null("V4")

    res = {"label": "EXPLORATORY -- one instrument; section 9.2 forbids any verdict",
           "symbol": L.SYMBOL, "freq": "15m", "seed": L.SEED,
           "T_grid": L.T_GRID, "T_days": L.T_DAYS, "tau": L.TAU,
           "n_anchors": int(anc.size), "s_screen": ss, "kappa_eff_screen": kap,
           "arms_bp": {k: v * 1e4 for k, v in arms.items()}, "arms": {}}

    n2d = {a: np.array([z[a]["full"] for z in n2["draws"]]) for a in arms} if n2 else {}
    n2mu = {a: np.array([z[a]["mu"] for z in n2["draws"]]) for a in arms} if n2 else {}
    n2s = {a: np.array([z[a]["s"] for z in n2["draws"]]) for a in arms} if n2 else {}

    for arm, ct in arms.items():
        g, _ = L.run_case(smp, ct)
        A = {}
        rho_full = L.rho(g, ss, v="full")                       # (n_anchors, n_T)
        rho_mu = L.rho(g, ss, v="mu")
        rho_s = L.rho(g, ss, v="s")
        rho_model = L.rho(g, ss, v="full", stream="model_pnl")
        rho_carry = (g["full"]["price_pnl"] - g["full"]["cost"]
                     + g["full"]["carry_pnl"]) / ss
        bar = rho_full.mean(axis=0)
        A["rho_bar"] = bar.tolist()
        A["rho_bar_model_stream"] = rho_model.mean(axis=0).tolist()
        A["rho_bar_with_carry"] = rho_carry.mean(axis=0).tolist()
        A["sign_agreement_traded_vs_modelled"] = int(
            np.sum(np.sign(bar) == np.sign(rho_model.mean(axis=0))))
        A["gross_price_pnl_per_bar_over_s"] = (
            g["full"]["price_pnl"].mean(axis=0) / ss).tolist()
        A["cost_per_bar_over_s"] = (g["full"]["cost"].mean(axis=0) / ss).tolist()
        A["reversals_per_tau"] = g["full"]["reversals"].mean(axis=0).tolist()
        A["units_per_tau"] = g["full"]["units"].mean(axis=0).tolist()
        A["frac_in_market"] = g["full"]["frac_in_market"].mean(axis=0).tolist()
        A["frac_anchors_positive"] = (rho_full > 0).mean(axis=0).tolist()
        A["median_rho"] = np.median(rho_full, axis=0).tolist()

        # ---- N1 (secondary): batch-means Student-t, every anchor used
        for nb in (2, 3):
            m, lo, hi = L.batch_t_interval(rho_full, nb)
            A[f"N1_nb{nb}"] = dict(centre=m.tolist(), lo=lo.tolist(), hi=hi.tolist(),
                                   spans_excluding_positive=int(np.sum(hi < 0)),
                                   spans_excluding_zero_above=int(np.sum(lo > 0)))

        # ---- P1 self-protection
        if n2:
            p_ge = pvals(bar, n2d[arm], "ge")               # is real > placebo?
            p_le = pvals(bar, n2d[arm], "le")               # is real < placebo?
            A["P1"] = dict(p_placebo_ge_real=p_ge.tolist(),
                           holm=L.holm(p_ge).tolist(),
                           holm_rejections=int(np.sum(L.holm(p_ge) < 0.05)),
                           p_placebo_le_real=p_le.tolist(),
                           holm_le=L.holm(p_le).tolist(),
                           holm_le_rejections=int(np.sum(L.holm(p_le) < 0.05)),
                           spans_rho_bar_positive=int(np.sum(bar > 0)),
                           placebo_size_at_5pct=placebo_size(n2d[arm]).tolist(),
                           placebo_mean=n2d[arm].mean(axis=0).tolist())

        # ---- P2 the 1/T law
        cs = L.curve_stats(bar)
        A["P2b_sse"] = {f: cs[f]["sse"] for f in PB.FORMS}
        A["P2b_winner"] = cs["sse_winner"]
        A["P2a"] = dict(slope=cs["inv_T"]["slope"], intercept=cs["inv_T"]["intercept"],
                        a_hat_bars=cs["inv_T"]["a_hat"])
        if n2:
            sl = np.array([PB.fit_curve(z, L.T_GRID)["slope"] for z in n2d[arm]])
            A["P2a"]["n2_frac_slope_neg"] = float(np.mean(sl < 0))
            A["P2a"]["n2_slope_q"] = [float(np.percentile(sl, q))
                                      for q in (5, 50, 95)]
            A["P2a"]["p_slope_neg"] = float((1 + np.sum(sl <= cs["inv_T"]["slope"]))
                                            / (sl.size + 1))
            A["P2a"]["p_slope_pos"] = float((1 + np.sum(sl >= cs["inv_T"]["slope"]))
                                            / (sl.size + 1))

        # ---- P3 predicted curve / break-even
        c = ct / ss
        Ac, share_th, psip, astar, Q = L.script_A(c, kap)
        oracle = L.oracle_rho(kap, ss, ct)
        A["P3"] = dict(c=c, a_star=astar, script_A=Ac, share_s_theory=share_th,
                       kappa_T_star=Ac / 0.10, T_star_bars=Ac / 0.10 / kap,
                       T_star_days=Ac / 0.10 / kap / 96.0,
                       oracle_rho_per_bar=oracle,
                       a_pred_bars=Ac / kap,
                       P_hat_over_oracle=cs["inv_T"]["intercept"] / oracle,
                       rho_bar_over_oracle=(bar / oracle).tolist())
        if cs["inv_T"]["intercept"] > 0:
            A["P3"]["a_hat_over_a_pred"] = cs["inv_T"]["a_hat"] / (Ac / kap)
            A["P3"]["V4_band_frozen"] = [0.30, 0.69]
        else:
            A["P3"]["a_hat_over_a_pred"] = None
            A["P3"]["note"] = ("P_hat <= 0, so a_hat/a_pred is arithmetic without "
                               "content -- exactly the case P3 was reformulated for")

        # ---- P4 channel decomposition
        ref = rho_full[:, -1].mean()
        dmu = ref - rho_mu.mean(axis=0)
        dsv = ref - rho_s.mean(axis=0)
        A["P4"] = dict(ref=float(ref), delta_mu=dmu.tolist(), delta_s=dsv.tolist(),
                       diff=(dmu - dsv).tolist(),
                       share_s=(dsv / (dsv + dmu)).tolist(),
                       idx_primary=L.P4_IDX,
                       diff_primary=float(dmu[L.P4_IDX] - dsv[L.P4_IDX]))
        if n2:
            nref = n2d[arm][:, -1]
            nd = (nref[:, None] - n2mu[arm]) - (nref[:, None] - n2s[arm])
            A["P4"]["p_diff_gt_0"] = pvals(dmu - dsv, nd, "ge").tolist()
            A["P4"]["n2_frac_diff_pos"] = float(np.mean(nd[:, L.P4_IDX] > 0))
        res["arms"][arm] = A

    # ---- attribution controls, primary arm
    bar = np.array(res["arms"]["T2_primary"]["rho_bar"])
    ctrl = {}
    for kind in ("N3", "N4a", "N4b", "N3h", "N4ah"):
        z = load_null(kind)
        if not z:
            continue
        M = np.array([q["full"] for q in z["draws"]])
        rev = np.array([q["reversals"] for q in z["draws"]])
        sl = np.array([PB.fit_curve(m, L.T_GRID)["slope"] for m in M])
        ctrl[kind] = dict(n=int(M.shape[0]),
                          median=np.median(M, axis=0).tolist(),
                          q05=np.percentile(M, 5, axis=0).tolist(),
                          q95=np.percentile(M, 95, axis=0).tolist(),
                          frac_positive=(M > 0).mean(axis=0).tolist(),
                          frac_slope_neg=float(np.mean(sl < 0)),
                          reversals_per_tau=rev.mean(axis=0).tolist(),
                          real_over_control_median=(bar / np.median(M, axis=0)).tolist(),
                          spans_real_inside_5_95=int(np.sum(
                              (bar >= np.percentile(M, 5, axis=0))
                              & (bar <= np.percentile(M, 95, axis=0)))))
    res["controls"] = ctrl
    if n3:
        res["arms"]["T2_primary"]["P3"]["P3a_ratio_to_N3_median"] = \
            ctrl["N3"]["real_over_control_median"]
        res["arms"]["T2_primary"]["P3"]["P3a_spans_inside_N3_5_95"] = \
            ctrl["N3"]["spans_real_inside_5_95"]

    # ---- V4 recomputed at the primary frequency (the frozen band was calibrated
    #      on the HOURLY matched cell; this is the same calculation at 15 min)
    if v4:
        M = np.array([q["full"] for q in v4["draws"]])
        Mmu = np.array([q["mu"] for q in v4["draws"]])
        Ms = np.array([q["s"] for q in v4["draws"]])
        ah, sl, win = [], [], []
        for m in M:
            f = PB.fit_curve(m, L.T_GRID)
            ah.append(f["a_hat"]); sl.append(f["slope"])
            win.append(min(PB.FORMS, key=lambda q: PB.fit_curve(m, L.T_GRID, q)["sse"]))
        ah = np.array(ah)
        Ac, share_th, _, _, _ = L.script_A(L.CTILDE_T2 / ss, kap)
        apred = Ac / kap
        dmu = M[:, -1][:, None] - Mmu
        dsv = M[:, -1][:, None] - Ms
        res["V4_15min"] = dict(
            n=int(M.shape[0]), a_pred_bars=float(apred),
            a_hat_q=[float(np.nanpercentile(ah, q)) for q in (5, 25, 50, 75, 95)],
            ratio_q=[float(np.nanpercentile(ah / apred, q)) for q in (5, 50, 95)],
            frac_slope_neg=float(np.mean(np.array(sl) < 0)),
            sse_winner_counts={w: int(sum(1 for z in win if z == w))
                               for w in PB.FORMS},
            R_over_oracle_median=(np.median(M, axis=0)
                                  / L.oracle_rho(kap, ss, L.CTILDE_T2)).tolist(),
            frac_dmu_gt_ds=float(np.mean(dmu[:, L.P4_IDX] > dsv[:, L.P4_IDX])),
            share_s_theory=float(share_th),
            share_s_q=[float(np.nanpercentile(
                dsv[:, L.P4_IDX] / (dsv[:, L.P4_IDX] + dmu[:, L.P4_IDX]), q))
                for q in (5, 50, 95)])

    # ---- decision rule, evaluated mechanically (cannot produce a verdict)
    P = res["arms"]["T2_primary"]
    conf = dict(
        P1_holm_ge_6_of_8=bool(P["P1"]["holm_rejections"] >= 6),
        P1_majority_of_instruments=bool(False),
        P2a_slope_neg_p_lt_05=bool(P["P2a"]["slope"] < 0
                                   and P["P2a"]["p_slope_neg"] < 0.05),
        P4_diff_pos_p_lt_05=bool(P["P4"]["diff_primary"] > 0
                                 and P["P4"]["p_diff_gt_0"][L.P4_IDX] < 0.05),
        traded_modelled_sign_agree_ge_6=bool(
            P["sign_agreement_traded_vs_modelled"] >= 6))
    refu = dict(
        rho_le_0_and_N1_excludes_positive_ge_5=bool(
            P["N1_nb2"]["spans_excluding_positive"] >= 5),
        majority_of_instruments=bool(False),
        N2_p_placebo_le_real_lt_05_ge_5=bool(
            np.sum(np.array(P["P1"]["p_placebo_le_real"]) < 0.05) >= 5),
        or_P2a_slope_pos_p_lt_05=bool(P["P2a"]["slope"] > 0
                                      and P["P2a"]["p_slope_pos"] < 0.05))
    res["decision_rule_mechanical"] = dict(
        CONFIRMING=conf, REFUTING=refu,
        verdict="NONE -- section 9.2: a panel of fewer than 3 instruments can "
                "produce neither verdict.  Reported for completeness only.")

    (L.RES / "pb_primary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "arms"}, indent=1)[:4000])
    print(json.dumps(res["arms"]["T2_primary"], indent=1))


if __name__ == "__main__":
    main()
