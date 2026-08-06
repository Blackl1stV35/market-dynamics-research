"""Render the committed JSON as the markdown tables used in
`applications/problem7_statarb_perpbasis_results.md`.

Every number in the write-up is produced here, from the committed JSON, so the
document cannot drift from the run.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402


def j(name):
    p = L.RES / name
    return json.loads(p.read_text()) if p.exists() else None


def row(label, vals, fmt="{:+.5f}"):
    return "| " + label + " | " + " | ".join(
        (fmt.format(v) if v is not None and np.isfinite(v) else "—") for v in vals) + " |"


def main():
    P = j("pb_primary.json")
    D = j("pb_diagnostics.json")
    R = j("pb_robustness.json")
    S = j("pb_selfcheck.json")
    days = P["T_days"]
    hdr = "| | " + " | ".join(f"{int(d)}" for d in days) + " |"
    sep = "|---" * (len(days) + 1) + "|"

    print("### Table 1 — the realised rate  rho_hat(T), T in DAYS, primary cost arm\n")
    print(hdr + "\n" + sep)
    A = P["arms"]["T2_primary"]
    print(row("**traded (primary)**", A["rho_bar"]))
    print(row("modelled stream", A["rho_bar_model_stream"]))
    print(row("gross price P&L", A["gross_price_pnl_per_bar_over_s"]))
    print(row("cost", A["cost_per_bar_over_s"]))
    print(row("N2 placebo mean", A["P1"]["placebo_mean"]))
    for k in ("N3", "N4a", "N4b", "N3h", "N4ah"):
        if k in P["controls"]:
            print(row(f"{k} control median", P["controls"][k]["median"]))
    print(row("oracle", [A["P3"]["oracle_rho_per_bar"]] * len(days)))
    print()

    print("### Table 2 — trading activity\n")
    print(hdr + "\n" + sep)
    print(row("reversals / window", A["reversals_per_tau"], "{:.2f}"))
    print(row("units / window", A["units_per_tau"], "{:.2f}"))
    print(row("frac. of time in market", A["frac_in_market"], "{:.3f}"))
    print(row("frac. anchors positive", A["frac_anchors_positive"], "{:.3f}"))
    for k in ("N3", "N4a"):
        if k in P["controls"]:
            print(row(f"{k} reversals / window",
                      P["controls"][k]["reversals_per_tau"], "{:.2f}"))
    print()

    print("### Table 3 — P1 (self-protection)\n")
    print(hdr + "\n" + sep)
    print(row("rho_bar", A["rho_bar"]))
    print(row("N2 p(placebo >= real)", A["P1"]["p_placebo_ge_real"], "{:.3f}"))
    print(row("Holm", A["P1"]["holm"], "{:.3f}"))
    print(row("N2 p(placebo <= real)", A["P1"]["p_placebo_le_real"], "{:.3f}"))
    print(row("N1 n_b=2 lower", A["N1_nb2"]["lo"]))
    print(row("N1 n_b=2 upper", A["N1_nb2"]["hi"]))
    print(row("placebo size @5%", A["P1"]["placebo_size_at_5pct"], "{:.3f}"))
    print(f"\nHolm rejections (positive direction): {A['P1']['holm_rejections']}/8; "
          f"(negative direction): {A['P1']['holm_le_rejections']}/8; "
          f"spans with rho_bar > 0: {A['P1']['spans_rho_bar_positive']}/8; "
          f"N1 spans excluding positive: {A['N1_nb2']['spans_excluding_positive']}/8\n")

    print("### Table 4 — cost arms\n")
    print("| arm | c_tilde (bp) | c = c_tilde/s | spans rho>0 | rho(7d) | rho(365d) "
          "| slope | N2 p(slope<0) | rev/window | sign agree |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for k, v in P["arms"].items():
        print(f"| {k} | {P['arms_bp'][k]:.2f} | {v['P3']['c']:.3f} | "
              f"{int(np.sum(np.array(v['rho_bar'])>0))}/8 | {v['rho_bar'][0]:+.5f} | "
              f"{v['rho_bar'][-1]:+.5f} | {v['P2a']['slope']:+.4f} | "
              f"{v['P2a']['p_slope_neg']:.3f} | "
              f"{np.mean(v['reversals_per_tau']):.2f} | "
              f"{v['sign_agreement_traded_vs_modelled']}/8 |")
    print()

    print("### Table 5 — P2 / P3 / P4, primary arm\n")
    p2, p3, p4 = A["P2a"], A["P3"], A["P4"]
    print(f"* P2a slope = {p2['slope']:+.5f}; N2 placebo slope quantiles "
          f"(5/50/95 %) = {p2['n2_slope_q'][0]:+.5f} / {p2['n2_slope_q'][1]:+.5f} / "
          f"{p2['n2_slope_q'][2]:+.5f}; frac(placebo slope < 0) = "
          f"{p2['n2_frac_slope_neg']:.3f}; p(slope < 0) = {p2['p_slope_neg']:.3f}, "
          f"p(slope > 0) = {p2['p_slope_pos']:.3f}")
    print(f"* P2b SSE winner = `{A['P2b_winner']}`; SSE = "
          + ", ".join(f"{k} {v:.3e}" for k, v in A["P2b_sse"].items()))
    if P.get("V4_15min"):
        v4 = P["V4_15min"]
        print(f"* V4 @15 min (matched OU, {v4['n']} paths): frac(slope<0) = "
              f"{v4['frac_slope_neg']:.3f}; a_hat/a_pred q(5/50/95) = "
              f"{v4['ratio_q'][0]:.3f}/{v4['ratio_q'][1]:.3f}/{v4['ratio_q'][2]:.3f}; "
              f"SSE winners {v4['sse_winner_counts']}; "
              f"frac(dmu>ds) = {v4['frac_dmu_gt_ds']:.3f}")
    print(f"* P3: c = {p3['c']:.3f}, a* = {p3['a_star']:.3f}, A = {p3['script_A']:.3f}, "
          f"kappa T* = {p3['kappa_T_star']:.1f}, T* = {p3['T_star_days']:.1f} days, "
          f"oracle = {p3['oracle_rho_per_bar']:+.5f}, P_hat/oracle = "
          f"{p3['P_hat_over_oracle']:+.3f}, a_hat/a_pred = {p3['a_hat_over_a_pred']}")
    print(f"* P3a ratio to N3 median: "
          + ", ".join(f"{v:+.3f}" for v in p3.get("P3a_ratio_to_N3_median", []))
          + f"; spans inside the N3 5-95 % band: "
            f"{p3.get('P3a_spans_inside_N3_5_95')}/8")
    print()
    print(hdr + "\n" + sep)
    print(row("Delta_mu", p4["delta_mu"]))
    print(row("Delta_s", p4["delta_s"]))
    print(row("Delta_mu - Delta_s", p4["diff"]))
    print(row("N2 p(diff > 0)", p4["p_diff_gt_0"], "{:.3f}"))
    print(row("share_s", p4["share_s"], "{:+.3f}"))
    print(f"\ntheoretical share_s = {p3['share_s_theory']:.3f}\n")

    print("### Table 6 — attribution controls (primary arm)\n")
    print("| control | median rho(7d) | median rho(365d) | frac draws > 0 (min over T)"
          " | frac slope < 0 | rev/window | real inside 5-95 % |")
    print("|---|---|---|---|---|---|---|")
    for k, v in P["controls"].items():
        print(f"| {k} | {v['median'][0]:+.5f} | {v['median'][-1]:+.5f} | "
              f"{min(v['frac_positive']):.3f} | {v['frac_slope_neg']:.3f} | "
              f"{np.mean(v['reversals_per_tau']):.2f} | "
              f"{v['spans_real_inside_5_95']}/8 |")
    print()

    print("### Table 7 — the crossing gate, period by period (diagnostic)\n")
    print("| window | n bars | s (bp) | c | band (bp) | reversals/tau | "
          "OU-implied | ratio |")
    print("|---|---|---|---|---|---|---|---|")
    for k, v in D["D2_crossing_gate"].items():
        if not isinstance(v, dict):
            continue
        print(f"| {k} | {v['n']} | {v['s_bp']:.2f} | {v['c']:.2f} | "
              f"{v['band_bp']:.2f} | {v['rev_per_tau']:.2f} | "
              f"{v['ou_implied_rev']:.1f} | {v['cross_ratio']:.3f} |")
    print()

    print("### Table 8 — robustness arms\n")
    print("| arm | spans rho>0 | rho(first) | rho(last) | slope | rev/window |")
    print("|---|---|---|---|---|---|")
    ref = R["reference"]
    print(f"| primary reference | {ref['spans_positive']}/8 | "
          f"{ref['rho_bar'][0]:+.5f} | {ref['rho_bar'][-1]:+.5f} | "
          f"{ref['slope']:+.4f} | {np.mean(ref['reversals_per_tau']):.2f} |")
    for k, v in R["arms"].items():
        if isinstance(v, dict) and "rho_bar" in v:
            print(f"| {k} | {v['spans_positive']}/8 | {v['rho_bar'][0]:+.5f} | "
                  f"{v['rho_bar'][-1]:+.5f} | {v['slope']:+.4f} | "
                  + (f"{np.mean(v['reversals_per_tau']):.2f} |"
                     if "reversals_per_tau" in v else "— |"))
        elif isinstance(v, dict) and "borrow_0" in v:
            for kk, vv in v.items():
                print(f"| {k}/{kk} | {vv['spans_positive']}/8 | "
                      f"{vv['rho_bar'][0]:+.5f} | {vv['rho_bar'][-1]:+.5f} | "
                      f"{vv['slope']:+.4f} | — |")
    print()

    print("### Table 9 — self-check\n")
    print(f"* anchors {S['C2_anchors']['n_anchors']} (pre-registered 97), "
          f"every window inside the held-out sample: "
          f"{S['C2_anchors']['every_window_inside_heldout']}")
    print(f"* independent naive-loop backtest, {S['C3_independent_loop']['n_cells']} "
          f"real cells: max |PnL diff| = "
          f"{S['C3_independent_loop']['max_abs_pnl_diff']:.2e}; band vs quadrature "
          f"a*: {S['C3_independent_loop']['max_abs_band_diff_quadrature']:.2e}")
    print(f"* screening constants recomputed from the raw CSVs: max relative "
          f"deviation from the committed JSON = "
          f"{S['C1_screening_constants']['max_rel_dev_vs_committed']:.2e}")
    print(f"* Theorem 4 self-protection: min 2H/c_tilde = "
          f"{S['C7_self_protection']['min_2H_over_ctilde']:.4f} over "
          f"{S['C7_self_protection']['n_cells']} cells; band half-width "
          f"q(5/50/95) = "
          + "/".join(f"{q:.2f}" for q in S['C7_self_protection']['band_halfwidth_bp_q'])
          + " bp")
    print(f"* every batching uses every anchor: "
          + str({k: v["uses_every_anchor"] for k, v in S["C5_batching"].items()
                 if isinstance(v, dict)}))


if __name__ == "__main__":
    main()
