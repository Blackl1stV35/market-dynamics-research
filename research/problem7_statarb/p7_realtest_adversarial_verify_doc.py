"""Assert every number quoted in section 10 of the results write-up against the
committed `adversarial_verification.json` (and, where the section quotes the original
run, against `primary_results.json` / `primary_per_anchor.npz`).

Same role as `p7_realtest_verify_doc.py` plays for sections 0-9.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RES = os.path.join(ROOT, "applications", "problem7_statarb", "results")
A = json.load(open(os.path.join(RES, "adversarial_verification.json")))
P = json.load(open(os.path.join(RES, "primary_results.json")))["arms"]["1.0"]
Z = np.load(os.path.join(RES, "primary_per_anchor.npz"))
INSTS = ["CL", "HO", "RB", "NG"]
T_GRID = ["40", "63", "100", "160", "250", "400", "630", "1000"]
FAIL = []


def chk(name, got, want, tol=5e-3, rel=False):
    ok = (abs(got - want) <= tol * max(abs(want), 1e-12)) if rel else (abs(got - want) <= tol)
    print(f"{'OK  ' if ok else 'FAIL'} {name:52s} got {got!r:>14}  want {want!r}")
    if not ok:
        FAIL.append(name)


V = A["V1_V2"]

# --- 10.1 the independent rebuild reproduces the section 2 table ------------
for i in INSTS:
    real = Z[f"{i}_full_arm0"].mean(axis=0)
    for j, T in enumerate(T_GRID):
        chk(f"10.1 rebuild {i} rho(T={T})", V[i]["rho"][T], float(real[j]), tol=2e-5)
pool = [float(np.mean([V[i]["rho"][T] for i in INSTS])) for T in T_GRID]
pool_run = np.mean([Z[f"{i}_full_arm0"].mean(axis=0) for i in INSTS], axis=0)
chk("10.1 rebuild pooled rho(T=40)", pool[0], float(pool_run[0]), tol=2e-5)
chk("10.1 rebuild pooled rho(T=1000)", pool[-1], float(pool_run[-1]), tol=2e-5)
for i, n in zip(INSTS, (211, 145, 62, 146)):
    chk(f"10.1 anchors {i}", V[i]["n_anchors"], n)
for k, v in A["V6_reproducibility"].items():
    chk(f"10.1 byte-repro {k}", v, 0.0, tol=0.0)

# --- 10.2 modelled vs traded ------------------------------------------------
for i, adf_b, adf_g, dl, dg in (("CL", 4.6e-12, 0.216, +0.39, -14.40),
                                ("HO", 2.3e-06, 0.923, -0.02, -1.40),
                                ("RB", 3.7e-08, 0.734, -0.24, -0.82),
                                ("NG", 9.1e-15, 0.132, +0.03, -6.15)):
    chk(f"10.2 {i} ADF(modelled)", V[i]["adf_p_modelled_level"], adf_b, tol=0.15, rel=True)
    chk(f"10.2 {i} ADF(traded)", V[i]["adf_p_traded_series"], adf_g, tol=1e-3)
    chk(f"10.2 {i} level total change", V[i]["level_total_change"], dl, tol=0.02)
    chk(f"10.2 {i} traded total change", V[i]["traded_total_change"], dg, tol=0.02)
for i, bn, tn, bh, th, sh, dl in (("CL", -0.3446, -33.5, -0.526, -16.0, 0.071, +0.93),
                                  ("HO", +0.0053, +1.30, -0.545, -27.5, 1.237, -0.24),
                                  ("RB", -0.0026, -0.95, -0.636, -9.4, 0.925, +0.075),
                                  ("NG", -0.0192, -6.2, -0.476, -8.5, 0.553, +0.45)):
    chk(f"10.2 {i} beta_nonhandover", V[i]["beta_nonhandover"], bn, tol=1e-3)
    chk(f"10.2 {i} t_nonhandover", V[i]["t_nonhandover"], tn, tol=0.06)
    chk(f"10.2 {i} beta_handover", V[i]["beta_handover"], bh, tol=1e-3)
    chk(f"10.2 {i} t_handover", V[i]["t_handover"], th, tol=0.06)
    chk(f"10.2 {i} reversion share in roll", V[i]["reversion_share_in_roll"], sh, tol=1e-3)
    chk(f"10.2 {i} reversion delivered to PnL", V[i]["reversion_delivered_to_pnl"], dl, tol=5e-3)
for i, s in (("CL", 0.039), ("HO", 0.385), ("RB", 0.778), ("NG", 0.581)):
    chk(f"10.2 {i} handover var share", V[i]["handover_var_share"], s, tol=1e-3)
for i, lo, hi in (("CL", 1.15, 2.73), ("HO", 0.28, 0.30), ("RB", 0.42, 0.68), ("NG", 0.79, 0.94)):
    lk = [V[i]["leak"][T] for T in T_GRID]
    chk(f"10.2 {i} leak min", min(lk), lo, tol=0.01)
    chk(f"10.2 {i} leak max", max(lk), hi, tol=0.01)
chk("10.2 full-run min H/ctilde", min(V[i]["H_over_ctilde_min"] for i in INSTS), 0.93, tol=0.01)
chk("10.2 full-run max H/ctilde", max(V[i]["H_over_ctilde_max"] for i in INSTS), 56.3, tol=0.1)
W = A["V7_roll_reverting_control"]
chk("10.2 V7 HO median rho(40)", W["HO"]["median"][0], -0.0124, tol=5e-5)
chk("10.2 V7 HO median rho(1000)", W["HO"]["median"][-1], -0.0145, tol=5e-5)
chk("10.2 V7 HO frac+ min", min(W["HO"]["frac_positive"]), 0.045, tol=1e-3)
chk("10.2 V7 HO frac+ max", max(W["HO"]["frac_positive"]), 0.085, tol=1e-3)
chk("10.2 V7 HO median ADF p", W["HO"]["median_adf_p"], 1.4e-15, tol=0.1, rel=True)
chk("10.2 V7 HO sim sd", W["HO"]["sim_sd_level"], 0.0647, tol=1e-3)
chk("10.2 V7 RB median rho(1000)", W["RB"]["median"][-1], 0.00064, tol=5e-5)
chk("10.2 V7 NG median rho(40)", W["NG"]["median"][0], 0.01186, tol=5e-5)
chk("10.2 V7 NG median rho(1000)", W["NG"]["median"][-1], 0.01510, tol=5e-5)
chk("10.2 V7 CL median rho(40)", W["CL"]["median"][0], 0.576, tol=2e-3)
n3ho = P["N3"]["by_inst_rho_q"]["HO"]["0.5"]
chk("10.2 N3 HO median(40)", n3ho[0], 0.0127, tol=5e-5)
chk("10.2 N3 HO median(1000)", n3ho[-1], 0.0173, tol=5e-5)
moved = (n3ho[-1] - W["HO"]["median"][-1]) / (n3ho[-1] - (-0.023069))
chk("10.2 fraction of gap closed (T=1000)", moved, 0.79, tol=0.01)
chk("10.2 fast-path a_star equivalence < 1e-10",
    float(A["V7_fast_path_equivalence"]["a_star_maxdiff"] < 1e-10), 1.0)
chk("10.2 fast-path backtest equivalence < 1e-10",
    float(A["V7_fast_path_equivalence"]["backtest_maxdiff"] < 1e-10), 1.0)

# --- 10.3 the N1 batching ---------------------------------------------------
B = A["V3_N1_batching"]
chk("10.3 as implemented, spans excluding +",
    B["as_implemented"]["n_T_excludes_positive"], 8)
chk("10.3 as implemented centre(T=40)", B["as_implemented"]["centre"][0], -0.00769, tol=5e-6)
chk("10.3 as implemented hi(T=40)", B["as_implemented"]["hi"][0], -0.00087, tol=5e-6)
chk("10.3 pooled rho_bar(T=40)", B["pooled_rho_bar"][0], -0.0058, tol=5e-6)
for nb, hi in ((2, 0.00140), (3, 0.00112), (4, 0.00095), (5, 0.00070)):
    k = f"all_anchors_{nb}_batches"
    chk(f"10.3 all anchors {nb} batches, spans excluding +",
        B[k]["n_T_excludes_positive"], 0)
    chk(f"10.3 all anchors {nb} batches hi(T=40)", B[k]["hi"][0], hi, tol=5e-6)
d = B["as_implemented"]["detail"]
chk("10.3 CL dropped", d["CL"]["dropped"], 67)
chk("10.3 CL used", d["CL"]["used"], 144)
chk("10.3 CL dropped mean rho(40)", d["CL"]["dropped_mean"][0], 0.0174, tol=5e-5)
chk("10.3 CL dropped mean rho(1000)", d["CL"]["dropped_mean"][-1], 0.0220, tol=5e-5)
chk("10.3 CL kept mean rho(40)", d["CL"]["kept_mean"][0], -0.0072, tol=5e-5)
chk("10.3 CL kept mean rho(1000)", d["CL"]["kept_mean"][-1], -0.0036, tol=5e-5)
chk("10.3 HO dropped", d["HO"]["dropped"], 1)
chk("10.3 NG dropped", d["NG"]["dropped"], 2)
chk("10.3 RB dropped", d["RB"]["dropped"], 0)

# --- 10.4 placebo direction + pooling weights -------------------------------
C = A["V4_V5"]
chk("10.4 pooled p(placebo<=real) T=40", C["pooled_p_placebo_le_real"][0], 0.219, tol=5e-4)
chk("10.4 pooled p(placebo<=real) T=100", C["pooled_p_placebo_le_real"][2], 0.234, tol=5e-4)
chk("10.4 pooled p(placebo<=real) T=250", C["pooled_p_placebo_le_real"][4], 0.191, tol=5e-4)
chk("10.4 pooled p(placebo<=real) T=1000", C["pooled_p_placebo_le_real"][-1], 0.159, tol=5e-4)
chk("10.4 pooled p min", min(C["pooled_p_placebo_le_real"]), 0.159, tol=5e-4)
chk("10.4 pooled p max", max(C["pooled_p_placebo_le_real"]), 0.234, tol=5e-4)
chk("10.4 HO p max", max(C["by_inst"]["HO"]), 0.031, tol=5e-4)
chk("10.4 HO p min", min(C["by_inst"]["HO"]), 0.018, tol=5e-4)
chk("10.4 HO share (screening scaling)",
    C["HO_share_of_pooled_screening_scaling"], 0.914, tol=1e-3)
chk("10.4 HO share (hold-out scaling)",
    C["HO_share_of_pooled_holdout_scaling"], 0.692, tol=1e-3)
for i, r in (("CL", 2.48), ("HO", 2.45), ("RB", 1.17), ("NG", 1.02)):
    chk(f"10.4 {i} holdout/screening sd ratio", C["scaling"][i]["ratio"], r, tol=5e-3)
chk("10.4 rescaled pooled max", max(C["pooled_rescaled_by_holdout_sd"]), -0.00269, tol=5e-6)
chk("10.4 rescaled pooled min", min(C["pooled_rescaled_by_holdout_sd"]), -0.00345, tol=5e-6)

# --- 10.6 economics ---------------------------------------------------------
SZ = {"CL": 1000.0, "HO": 42000.0, "RB": 42000.0, "NG": 10000.0}
for i, usd in (("CL", 1127), ("HO", -10806), ("RB", -5610), ("NG", -2913)):
    chk(f"10.6 {i} net $/contract/504d at T=1000",
        V[i]["R_per_window"]["1000"] * SZ[i], usd, tol=2.0)

print()
if FAIL:
    print(f"*** {len(FAIL)} DOC CHECKS FAILED ***")
    for f in FAIL:
        print("   ", f)
    raise SystemExit(1)
print("ALL SECTION-10 DOC CHECKS PASS")
