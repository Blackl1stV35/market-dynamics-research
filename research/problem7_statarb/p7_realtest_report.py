"""Problem 7 applied test -- render the committed JSON results as markdown tables.

Pure formatting: reads
  applications/problem7_statarb/results/{primary,robustness,diagnostics}_results.json
and prints the tables used in `applications/problem7_statarb_test_results.md`, plus a
mechanical evaluation of the pre-registered decision rule (section 7).
"""
import json
import os

import numpy as np

import p7_realtest_lib as L

R = L.RESULTS
P = json.load(open(os.path.join(R, "primary_results.json")))
DG = json.load(open(os.path.join(R, "diagnostics.json")))
try:
    RB = json.load(open(os.path.join(R, "robustness_results.json")))
except FileNotFoundError:
    RB = None
A = P["arms"]["1.0"]
TG = L.T_GRID


def row(vals, fmt="{:+.5f}"):
    return " | ".join(fmt.format(v) for v in vals)


print("### meta")
print(json.dumps(P["meta"], indent=1)[:1200])

print("\n### Table 1 -- realised scale-free rate rho_hat(T) [stationary sd per trading day]")
print("| series | " + " | ".join(str(t) for t in TG) + " |")
print("|---|" + "---|" * len(TG))
for i in L.INSTS:
    print(f"| {i} | " + row(A["rho_by_inst"][i]["full"]) + " |")
print("| **pooled** | " + row(A["rho_pooled"]["full"]) + " |")
print("| N3 OU median | " + row(A["N3"]["rho_q"]["0.5"]) + " |")
print("| N3 OU 5% | " + row(A["N3"]["rho_q"]["0.05"]) + " |")
print("| N2 placebo mean | " + row(A["P1"]["null_mean"]) + " |")

print("\n### Table 1b -- same, in dollars per contract-day")
for i in L.INSTS:
    print(f"| {i} | " + row(A["R_dollar_by_inst"][i], "{:+.6f}") + " |")

print("\n### Table 1c -- DESCRIPTIVE ONLY (not pre-registered): rho re-scaled by the")
print("HELD-OUT sd instead of the screening sd, because the held-out period is 1.0-2.5x")
print("more volatile.  Signs are unchanged; only the pooling weights move.")
alt = []
for i in L.INSTS:
    f = L.SCREEN[i]["s"] / DG["DB"][i]["heldout"]["s"]
    v = np.array(A["rho_by_inst"][i]["full"]) * f
    alt.append(v)
    print(f"| {i} (x{f:.2f}) | " + row(v) + " |")
print("| **pooled** | " + row(np.mean(alt, axis=0)) + " |")

print("\n### Table 2 -- P1 (prediction i): is rho > 0 ?")
print("| series | n(T) with rho>0 | N2 Holm rejections /8 | raw p at T=40 / 250 / 1000 |")
print("|---|---|---|---|")
for i in L.INSTS:
    b = A["P1"]["by_inst"][i]
    print(f"| {i} | {b['n_positive']}/8 | {b['n_reject_holm']}/8 | "
          f"{b['p_raw'][0]:.3f} / {b['p_raw'][4]:.3f} / {b['p_raw'][7]:.3f} |")
print(f"| **pooled** | {int(np.sum(np.array(A['rho_pooled']['full'])>0))}/8 | "
      f"{A['P1']['n_reject_holm']}/8 | {A['P1']['p_raw'][0]:.3f} / "
      f"{A['P1']['p_raw'][4]:.3f} / {A['P1']['p_raw'][7]:.3f} |")
print("placebo size (leave-one-out, nominal 0.05):",
      np.round(A["P1"]["placebo_size"], 3).tolist())
print("N1 pooled 90% CI (halves, n_b=8):")
print("  lo", np.round(A["N1"]["halves_D1"]["pooled"]["lo"], 5).tolist())
print("  hi", np.round(A["N1"]["halves_D1"]["pooled"]["hi"], 5).tolist())
print("N1 block72 pooled (frozen; RB undefined):",
      A["N1"]["block72"]["pooled"] and A["N1"]["block72"]["pooled"]["insts"])
if A["N1"]["block72"]["pooled"]:
    print("  lo", np.round(A["N1"]["block72"]["pooled"]["lo"], 5).tolist())
    print("  hi", np.round(A["N1"]["block72"]["pooled"]["hi"], 5).tolist())
print("per-instrument N1 (halves) hi at every T (<=0 means CI excludes positive):")
for i in L.INSTS:
    print(f"  {i}: lo {np.round(A['N1']['halves_D1']['by_inst'][i]['lo'],5).tolist()}")
    print(f"     hi {np.round(A['N1']['halves_D1']['by_inst'][i]['hi'],5).tolist()}")
print("REFUTING count (pooled N1 hi <= 0):", A["P1"]["n_T_n1_excludes_positive"], "/8")

print("\n### Table 3 -- P2a/P2b (prediction ii): the 1/T law")
p2 = A["P2"]
print("| series | slope | intercept P | a_hat (d) | N2 p(slope<0) | SSE winner |")
print("|---|---|---|---|---|---|")
for i in L.INSTS:
    b = p2["by_inst"][i]
    print(f"| {i} | {b['slope']:+.5g} | {b['intercept']:+.5g} | {b['a_hat']:.1f} | "
          f"{b['p_slope_negative']:.3f} | {b['sse_winner']} |")
print(f"| **pooled** | {p2['slope']:+.5g} | {p2['intercept']:+.5g} | {p2['a_hat']:.1f} | "
      f"{p2['p_slope_negative']:.3f} | {p2['sse_winner']} |")
print("SSE by form (pooled), ratio to best:",
      {k: round(v, 3) for k, v in p2["sse_ratio_to_best"].items()})
print("N2 null slope quantiles 5/50/95:", np.round(p2["null_slope_q"], 6).tolist(),
      " frac(null slope<0) =", round(p2["null_frac_slope_negative"], 3))
print(f"pooled N2 p(slope<0) = {p2['p_slope_negative']:.4f}; "
      f"p(slope>0) = {p2['p_slope_positive']:.4f}")
print("placebo size for the slope statistic (nominal 0.05): left tail",
      round(p2["placebo_size_slope"], 4), " right tail",
      round(p2["placebo_size_slope_positive"], 4))
print("N3 (true-OU) frac(slope<0) =", round(A["N3"]["frac_slope_negative"], 3),
      " N3 slope quantiles", np.round(A["N3"]["slope_q"], 6).tolist())
print("N3 SSE winner counts:", A["N3"]["sse_winner_counts"])
print("restricted T>=100 pooled fit:", {k: round(v, 6) if isinstance(v, float) else v
                                        for k, v in p2["restricted_T_ge_100"]["pooled"].items()})

print("\n### Table 4 -- P3 (prediction iii): the break-even constant")
print("| inst | c | A(c) | kappa_eff | a_pred (d) | a_hat (d) | ratio | T*(10%) pred (d) |")
print("|---|---|---|---|---|---|---|---|")
for i in L.INSTS:
    b = A["P3"]["by_inst"][i]
    print(f"| {i} | {b['c']:.4f} | {b['A']:.3f} | {b['kappa_eff']:.4f} | "
          f"{b['a_pred']:.1f} | {b['a_hat']:.1f} | {b['ratio']:.3f} | "
          f"{b['A']/0.10/b['kappa_eff']:.0f} |")
print(f"pooled median ratio = {A['P3']['pooled_median_ratio']:.3f}; "
      f"pre-registered band [0.33, 0.66]; N1 CI "
      f"{np.round(A['P3']['n1_ci'],3).tolist()} (n_b={A['P3']['n1_nb']}) -> "
      f"{'INTERSECTS' if A['P3']['pass_band'] else 'DISJOINT'}")
print("N3 (true OU, same estimator) a_hat quantiles 5/25/50/75/95:",
      np.round(A["N3"]["a_hat_q"], 2).tolist())
print("intercept / oracle rate per instrument:",
      {i: round(A["P3"]["by_inst"][i]["intercept_over_oracle"], 3) for i in L.INSTS})

print("\n### Table 5 -- P4 (prediction iv): which parameter binds")
p4 = A["P4"]
print("| series | Delta_mu(100) | Delta_s(100) | diff | N2 p(diff>0) |")
print("|---|---|---|---|---|")
for i in L.INSTS:
    b = p4["by_inst"][i]
    print(f"| {i} | {b['delta_mu_T100']:+.5f} | {b['delta_s_T100']:+.5f} | "
          f"{b['diff_T100']:+.5f} | {b['p_diff_positive']:.3f} |")
print(f"| **pooled** | {p4['delta_mu_T100']:+.5f} | {p4['delta_s_T100']:+.5f} | "
      f"{p4['diff_T100']:+.5f} | {p4['p_diff_positive']:.3f} |")
print("Delta_mu(T):", np.round(p4["delta_mu"], 5).tolist())
print("Delta_s(T): ", np.round(p4["delta_s"], 5).tolist())
print(f"avg over T in 63/100/160: diff = {p4['diff_avg_63_100_160']:+.5f}, "
      f"N2 p = {p4['p_diff_positive_avg']:.3f}")
print(f"share_s = {p4['share_s_T100']:.3f} (theory {p4['share_s_theory']:.3f}; "
      f"V4 says unidentified, excluded from the decision rule)")
print(f"N1 CI on the difference: {np.round(p4['n1_ci_diff'],5).tolist()} "
      f"(n_b={p4['n1_nb']})")
print("placebo size for the difference statistic:", round(p4["placebo_size_diff"], 4))
print("N3 (true OU) frac(diff>0) =", round(A["N3"]["frac_diff_positive"], 3),
      " diff quantiles", np.round(A["N3"]["diff_T100_q"], 5).tolist())

print("\n### Table 5b -- N3 parametric-OU band vs the synthetic calibration (section 8/V1)")
orc = {i: A["P3"]["by_inst"][i]["oracle_rho_per_day"] for i in L.INSTS}
pool_orc = float(np.mean(list(orc.values())))
n3med = np.array(A["N3"]["rho_q"]["0.5"])
print("pooled oracle rho per day =", round(pool_orc, 5),
      " per instrument", {i: round(v, 5) for i, v in orc.items()})
print("N3 median rho / oracle    :", np.round(n3med / pool_orc, 3).tolist())
print("pre-registration V1 (synthetic, c=0.12):",
      [0.663, 0.717, 0.782, 0.842, 0.876, 0.908, 0.927, 0.942])
print("real rho / oracle         :",
      np.round(np.array(A["rho_pooled"]["full"]) / pool_orc, 3).tolist())
print("N3 frac(rho>0) by T       :", np.round(A["N3"]["frac_rho_positive"], 3).tolist())
for i in L.INSTS:
    q = A["N3"]["by_inst_rho_q"][i]
    print(f"  {i}: N3 5%/50%/95% at T=1000 = "
          f"{q['0.05'][7]:+.5f} / {q['0.5'][7]:+.5f} / {q['0.95'][7]:+.5f}"
          f"   real {A['rho_by_inst'][i]['full'][7]:+.5f}   oracle {orc[i]:.5f}")

print("\n### Table 6 -- cost arms")
print("| arm | rho_bar(T=100) | rho_bar(T=1000) | P1 Holm rejects | P2a slope | "
      "P2a p | P4 diff | P4 p | P3 median ratio |")
print("|---|---|---|---|---|---|---|---|---|")
for m in ("1.0", "0.5", "2.0", "4.0"):
    a = P["arms"][m]
    print(f"| {m}x | {a['rho_pooled']['full'][2]:+.5f} | {a['rho_pooled']['full'][7]:+.5f} "
          f"| {a['P1']['n_reject_holm']}/8 | {a['P2']['slope']:+.5g} | "
          f"{a['P2']['p_slope_negative']:.3f} | {a['P4']['diff_T100']:+.5f} | "
          f"{a['P4']['p_diff_positive']:.3f} | {a['P3']['pooled_median_ratio']:.3f} |")

print("\n### Decision rule (section 7), evaluated mechanically on the primary cost arm")
conf1 = A["P1"]["n_reject_holm"] >= 6
conf1b = A["P1"]["n_inst_reject_ge6of8"] >= 3
conf2 = (A["P2"]["slope"] < 0) and (A["P2"]["p_slope_negative"] < 0.05)
conf3 = (A["P4"]["diff_T100"] > 0) and (A["P4"]["p_diff_positive"] < 0.05)
ref1 = (A["P1"]["n_T_rho_le_zero"] >= 5) and (A["P1"]["n_T_n1_excludes_positive"] >= 5)
ref2 = (A["P2"]["slope"] > 0) and (A["P2"]["p_slope_positive"] < 0.05)
print(f"CONFIRMING requires all of: P1 pooled >=6/8 [{conf1}], P1 >=3/4 instruments "
      f"[{conf1b}], P2a slope<0 with p<0.05 [{conf2}], P4 diff>0 with p<0.05 [{conf3}]")
print(f"REFUTING requires either: rho<=0 with N1 excluding positive at >=5/8 [{ref1}], "
      f"or P2a slope>0 with p<0.05 [{ref2}]")
verdict = ("CONFIRMING" if (conf1 and conf1b and conf2 and conf3)
           else "REFUTING" if (ref1 or ref2) else "AMBIGUOUS")
print("VERDICT:", verdict)

print("\n### Attribution: fidelity ranking (NG < HO < CL < RB, most OU-faithful first)")
print("| rank | inst | kappa flatness (screen/heldout) | rho(T=1000) | a_hat/a_pred |")
print("|---|---|---|---|---|")
for r, i in enumerate(L.FIDELITY_RANK, 1):
    print(f"| {r} | {i} | {DG['DB'][i]['screening']['kappa_flatness']:.2f} / "
          f"{DG['DB'][i]['heldout']['kappa_flatness']:.2f} | "
          f"{A['rho_by_inst'][i]['full'][7]:+.5f} | "
          f"{A['P3']['by_inst'][i]['ratio']:.3f} |")

if RB:
    print("\n### Table 7 -- robustness arms (section 9)")
    print("| arm | n(T) with rho>0 | slope | a_hat | median P3 ratio | rho(40) | rho(1000) |")
    print("|---|---|---|---|---|---|---|")
    for k in sorted(RB):
        v = RB[k]
        if not isinstance(v, dict) or "rho_pooled" not in v:
            continue
        print(f"| {k} | {v['n_T_rho_positive']}/8 | {v['slope']:+.4g} | {v['a_hat']:.1f} "
              f"| {v['pooled_median_ratio']:.3f} | {v['rho_pooled'][0]:+.5f} | "
              f"{v['rho_pooled'][-1]:+.5f} |")
    print("kappa_eff bandwidth sensitivity (P3 pooled median ratio):",
          {k: round(v["median"], 3) for k, v in RB["9_bandwidth"].items()})
    r5 = RB["5_replication_screening"]
    print(f"replication arm N2: Holm rejects {r5['N2']['n_reject_holm']}/8, "
          f"slope p {r5['N2']['p_slope_negative']:.3f}, "
          f"per-inst rejects "
          f"{ {i: r5['N2']['by_inst'][i]['n_reject_holm'] for i in L.INSTS} }")

print("\n### D-A/D-D mechanism")
print("| inst | gross(T=1000) | cost(T=1000) | trades/yr | frac in market | "
      "OU rev/tau (k_eff) | OU rev/tau (k_lag1) | observed | ratio (eff / lag1) |")
print("|---|---|---|---|---|---|---|---|---|")
for i in L.INSTS:
    d = DG["DA"][i]["1000"]
    e = DG["DD"][i]
    print(f"| {i} | {d['gross']:+.4f} | "
          f"{d['cost_trade']+d['cost_roll']+d['cost_terminal']:.4f} | "
          f"{d['trades_per_year']:.1f} | {d['frac_in_mkt']:.3f} | "
          f"{e['ou_reversals_per_tau_eff']:.1f} | {e['ou_reversals_per_tau_lag1']:.1f} | "
          f"{d['reversals']:.1f} | "
          f"{e['ratio_at_T1000_eff']:.3f} / {e['ratio_at_T1000_lag1']:.3f} |")

print("\n### D-E  Lemma 2's estimator equivalence, on the actual training windows")
print("| inst | T | median s(AR1)/s(sample) | frac windows with rho_hat >= 1 | "
      "rho_hat 5/50/95% |")
print("|---|---|---|---|---|")
for i in L.INSTS:
    for T in ("100", "1000"):
        d = DG["DE"][i][T]
        q = d["rho_hat_q"]
        print(f"| {i} | {T} | {d['median']:.4g} | {d['frac_rho_hat_ge_1']:.3f} | "
              f"{q[0]:.4f} / {q[2]:.4f} / {q[4]:.4f} |")

print("\n### Episode decomposition (T=1000, descriptive)")
EP = json.load(open(os.path.join(R, "episodes.json")))
print("| inst | mean rho | median rho | frac anchors>0 | mean excl. worst 10% | "
      "share of total from worst 5 | worst window start |")
print("|---|---|---|---|---|---|---|")
for i in L.INSTS:
    e = EP[i]
    print(f"| {i} | {e['mean_rho']:+.5f} | {e['median_rho']:+.5f} | "
          f"{e['frac_positive']:.2f} | {e['mean_excluding_worst_10pct']:+.5f} | "
          f"{e['share_of_total_from_worst_5_anchors']:+.2f} | {e['worst_anchor_start']} |")

try:
    SN = json.load(open(os.path.join(R, "n3_sensitivity.json")))
    print("\n### N3 sensitivity: OU band under other reversion-speed matches")
    print("| kappa used | pooled median rho(T=40) | rho(T=1000) | frac pooled >0 (min over T) |")
    print("|---|---|---|---|")
    for k, v in SN.items():
        print(f"| {k} | {v['pooled_median'][0]:+.5f} | {v['pooled_median'][-1]:+.5f} | "
              f"{min(v['frac_pooled_positive']):.3f} |")
except FileNotFoundError:
    pass
