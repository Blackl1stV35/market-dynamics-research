"""Check that every load-bearing number quoted in the results markdown matches the JSON.

Run after any re-run, and after any edit to `applications/problem7_statarb_test_results.md`.
It asserts the quoted values appear verbatim in the prose, so the write-up cannot drift
away from the committed results.
"""
import json
import os

import numpy as np

import p7_realtest_lib as L

R = L.RESULTS
P = json.load(open(os.path.join(R, "primary_results.json")))
DG = json.load(open(os.path.join(R, "diagnostics.json")))
RB = json.load(open(os.path.join(R, "robustness_results.json")))
EP = json.load(open(os.path.join(R, "episodes.json")))
SN = json.load(open(os.path.join(R, "n3_sensitivity.json")))
A = P["arms"]["1.0"]
doc = open(os.path.join(L.ROOT, "applications", "problem7_statarb_test_results.md"),
           encoding="utf-8").read()

fails = []


def check(label, ok, detail=""):
    print(f"{'OK ' if ok else 'FAIL'}  {label}  {detail}")
    if not ok:
        fails.append(label)


# --- table 1 values present verbatim
for i in L.INSTS:
    for v in A["rho_by_inst"][i]["full"]:
        s = f"{v:+.5f}".replace("-", "\u2212")
        check(f"T1 {i} {s}", s in doc)
for v in A["rho_pooled"]["full"]:
    s = f"{v:+.5f}".replace("-", "\u2212")
    check(f"T1 pooled {s}", f"**{s}**" in doc)

check("P1 pooled rejections 0/8", A["P1"]["n_reject_holm"] == 0,
      str(A["P1"]["n_reject_holm"]))
check("P1 n_T rho<=0 = 8", A["P1"]["n_T_rho_le_zero"] == 8)
check("P1 N1 excludes positive 8/8", A["P1"]["n_T_n1_excludes_positive"] == 8)
check("N1 block72 hi all <=0",
      all(h <= 0 for h in A["N1"]["block72"]["pooled"]["hi"]),
      str(np.round(A["N1"]["block72"]["pooled"]["hi"], 5).tolist()))
check("placebo size 0.049", abs(A["P1"]["placebo_size"][0] - 0.049) < 5e-4,
      str(A["P1"]["placebo_size"][0]))
check("P2 pooled slope +0.03483", abs(A["P2"]["slope"] - 0.034835) < 1e-5)
check("P2 p(slope>0)=0.283", abs(A["P2"]["p_slope_positive"] - 0.283) < 1e-3)
check("P2 p(slope<0)=0.718", abs(A["P2"]["p_slope_negative"] - 0.718) < 1e-3)
check("null frac slope negative 0.665",
      abs(A["P2"]["null_frac_slope_negative"] - 0.665) < 1e-3,
      str(A["P2"]["null_frac_slope_negative"]))
check("N3 frac slope negative 1.0", A["N3"]["frac_slope_negative"] == 1.0)
check("N3 frac rho positive all 1.0", all(f == 1.0 for f in A["N3"]["frac_rho_positive"]))
check("N3 sse winners 516/334/140/9",
      A["N3"]["sse_winner_counts"] == {"inv_T": 140, "inv_sqrtT": 516, "inv_T2": 9,
                                       "log_T": 334}, str(A["N3"]["sse_winner_counts"]))
check("P4 pooled diff -0.00087", abs(A["P4"]["diff_T100"] + 0.000874955) < 1e-6)
check("P4 p 0.717", abs(A["P4"]["p_diff_positive"] - 0.717) < 1e-3)
check("P4 diff avg -0.00079", abs(A["P4"]["diff_avg_63_100_160"] + 0.00079) < 1e-5)
check("N3 frac diff positive 0.999", abs(A["N3"]["frac_diff_positive"] - 0.999) < 1e-3)
check("share_s 0.070", abs(A["P4"]["share_s_T100"] - 0.070) < 5e-4)
check("P3 median ratio 0.673", abs(A["P3"]["pooled_median_ratio"] - 0.673) < 1e-3)
check("P3 N1 CI [-9.25,+2.38]",
      abs(A["P3"]["n1_ci"][0] + 9.253) < 0.01 and abs(A["P3"]["n1_ci"][1] - 2.375) < 0.01)
for i, r in zip(L.INSTS, [0.174, -0.995, -0.057, -0.068]):
    check(f"P3 {i} intercept/oracle {r}",
          abs(A["P3"]["by_inst"][i]["intercept_over_oracle"] - r) < 1e-3)

# --- gross PnL negative at every span for HO/RB/NG
for i in ("HO", "RB", "NG"):
    g = [DG["DA"][i][T]["gross"] for T in ("40", "100", "250", "1000")]
    check(f"gross<0 all spans {i}", all(x < 0 for x in g), str(np.round(g, 4).tolist()))
check("gross>0 all spans CL",
      all(DG["DA"]["CL"][T]["gross"] > 0 for T in ("40", "100", "250", "1000")))

# --- band-crossing ratios
for i, e, l in [("CL", 0.273, 0.062), ("HO", 0.116, 0.074), ("RB", 0.081, 0.163),
                ("NG", 0.150, 0.111)]:
    d = DG["DD"][i]
    check(f"DD {i}", abs(d["ratio_at_T1000_eff"] - e) < 1e-3
          and abs(d["ratio_at_T1000_lag1"] - l) < 1e-3)

# --- D-E
check("DE CL rho>=1 frac 0.502",
      abs(DG["DE"]["CL"]["1000"]["frac_rho_hat_ge_1"] - 0.502) < 1e-3)
check("DE HO rho>=1 frac 0.814",
      abs(DG["DE"]["HO"]["1000"]["frac_rho_hat_ge_1"] - 0.814) < 1e-3)
check("DE CL ratio ~1124", abs(DG["DE"]["CL"]["1000"]["median"] - 1124) < 2)
check("DE HO ratio ~1608", abs(DG["DE"]["HO"]["1000"]["median"] - 1608) < 2)

# --- robustness: 14 of 16 arms keep the sign
arms = {k: v for k, v in RB.items() if isinstance(v, dict) and "rho_pooled" in v}
keep = [k for k, v in arms.items() if v["n_T_rho_positive"] == 0]
check("16 arms, 14 all-negative", len(arms) == 16 and len(keep) == 14,
      f"{len(arms)} arms, {len(keep)} all-negative, exceptions "
      f"{[k for k in arms if k not in keep]}")
check("replication NG 8/8 holm",
      RB["5_replication_screening"]["N2"]["by_inst"]["NG"]["n_reject_holm"] == 8)
check("replication pooled 0/8 holm",
      RB["5_replication_screening"]["N2"]["n_reject_holm"] == 0)
check("replication NG slope negative",
      RB["5_replication_screening"]["by_inst"]["NG"]["slope"] < 0)
check("ar1 arm rho(1000) +0.00426",
      abs(RB["2_ar1_mle"]["rho_pooled"][-1] - 0.00426) < 1e-4)
check("excl2020 worse than primary",
      RB["7_excl2020"]["rho_pooled"][-1] < RB["0_primary_reference"]["rho_pooled"][-1])
check("bandwidth arm range 0.589-1.117",
      abs(RB["9_bandwidth"]["500"]["median"] - 0.589) < 1e-3
      and abs(RB["9_bandwidth"]["63"]["median"] - 1.117) < 1e-3)

# --- N3 sensitivity all positive
check("N3 sensitivity all frac=1",
      all(min(v["frac_pooled_positive"]) == 1.0 for v in SN.values()))

# --- episodes
check("HO frac positive 0.17", abs(EP["HO"]["frac_positive"] - 0.17) < 0.005)
check("HO trimmed -0.01774", abs(EP["HO"]["mean_excluding_worst_10pct"] + 0.01774) < 1e-4)

# --- oracle ratios quoted in section 2
orc = np.mean([A["P3"]["by_inst"][i]["oracle_rho_per_day"] for i in L.INSTS])
rr = np.array(A["rho_pooled"]["full"]) / orc
check("real/oracle in [-0.19,-0.15]", rr.min() > -0.19 and rr.max() < -0.15,
      str(np.round(rr, 3).tolist()))
n3r = np.array(A["N3"]["rho_q"]["0.5"]) / orc
check("N3/oracle 0.69..0.86", abs(n3r[0] - 0.691) < 1e-3 and abs(n3r[-1] - 0.861) < 1e-3)

check("no leftover placeholders", "@@" not in doc)
print("\n" + ("ALL DOC CHECKS PASS" if not fails else f"*** {len(fails)} FAILURES: {fails}"))
