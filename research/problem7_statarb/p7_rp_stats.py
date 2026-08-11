"""
P1-P5, the V-gate read-outs, and the frozen decision rule evaluated
mechanically.

Section 9.4's NOT-RUN clause has already fired on G7 (see rp_g7.json), so
everything below the decision-rule block is EXPLORATORY and cannot produce
CONFIRMING, REFUTING or AMBIGUOUS -- exactly the structure the perp-basis test
used when its own panel rule fired.  It is computed and reported in full
because a NOT RUN with no numbers behind it teaches nothing about why.

Both anchor sets are reported everywhere:
  ALL          all 171 anchors -- matched to the nulls, which cannot afford an
               Engle-Granger scan on every one of 2 000 replications
  ADMISSIBLE   the G7-admissible subset, which is what the design prescribes
               but which has no matched null at this rep count
"""
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr
from scipy.stats import t as tdist

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_lib import BARS_PER_DAY, batch_means, gamma2, holm  # noqa: E402
from p7_rp_real import OUTD, SPANS_D  # noqa: E402


def load():
    real = json.load(open(os.path.join(OUTD, "rp_real.json")))
    nulls = json.load(open(os.path.join(OUTD, "rp_nulls.json")))
    g7 = json.load(open(os.path.join(OUTD, "rp_g7.json")))
    arr = {}
    for key in real["pairs"]:
        f = key.replace("/", "_")
        arr[key] = dict(np.load(os.path.join(OUTD, f"rp_real_{f}.npz")))
        p = os.path.join(OUTD, f"rp_null_{f}.npz")
        arr[key]["_null"] = dict(np.load(p)) if os.path.exists(p) else None
    return real, nulls, g7, arr


def per_anchor_D(a, Td):
    """Theta_hat * (m_full^2 - m_op1^2) / 2, per anchor, at span Td."""
    kap = a[f"T{Td}_kappa"]
    Th = kap * Td * BARS_PER_DAY
    return Th * (a[f"T{Td}_m_full"] ** 2 - a[f"T{Td}_m_op1"] ** 2) / 2.0


def g2_real(a, Td, mask):
    e2 = np.mean(a[f"T{Td}_e_hat"][mask] ** 2)
    sb = np.median(a[f"T{Td}_sigB"][mask])
    kap = np.median(a[f"T{Td}_kappa"][mask])
    sl = np.median(a[f"T{Td}_s_L"][mask])
    return float(e2 * sb ** 2 * kap * (Td * BARS_PER_DAY) ** 2 / (2 * sl ** 2))


def slope_lnT(vals):
    lt = np.log(np.array([d * BARS_PER_DAY for d in SPANS_D], float))
    lt = lt - lt.mean()
    lv = np.log(np.maximum(np.asarray(vals, float), 1e-300))
    return float((lt * (lv - lv.mean())).sum() / (lt * lt).sum())


def main():
    real, nulls, g7, arr = load()
    keys = list(real["pairs"])
    res = {"anchor_sets": {}}
    for setname in ("ALL", "ADMISSIBLE"):
        R = {"pairs": {}}
        for key in keys:
            a = arr[key]
            nl = nulls["pairs"][key]
            m = np.ones(a["anchors"].size, bool) if setname == "ALL" \
                else a["admissible"].astype(bool)
            pr = {"n_anchors_used": int(m.sum())}
            if m.sum() < 8:
                pr["skipped"] = "fewer than 8 anchors"
                R["pairs"][key] = pr
                continue
            # ---------------- P4 -----------------------------------------
            nb = nl["V6"]["selected"] or 4
            pr["n_b"] = int(nb)
            p4 = {}
            for Td in SPANS_D:
                d = per_anchor_D(a, Td)[m]
                bm = batch_means(d, nb)
                t = bm.mean() / (bm.std(ddof=1) / np.sqrt(bm.size))
                p = float(1 - tdist.cdf(t, bm.size - 1))
                band = nl["N1"][f"D{Td}"]
                p4[str(Td)] = dict(D_trip=float(d.mean()), t=float(t), p=p,
                                   n_b=int(bm.size),
                                   N1_med=band["med"],
                                   N1_band=[band["q05"], band["q95"]],
                                   in_band=bool(band["q05"] <= d.mean()
                                                <= band["q95"]),
                                   ratio_to_N1=float(d.mean() / band["med"])
                                   if band["med"] else np.nan)
                # decomposition
                kap = a[f"T{Td}_kappa"][m] * Td * BARS_PER_DAY
                nu = a[f"T{Td}_nu"][m]
                p4[str(Td)]["quad"] = float(np.mean(kap * nu ** 2 / 2))
                p4[str(Td)]["cross"] = float(np.mean(kap * a[f"T{Td}_m_op1"][m]
                                                     * nu))
            pr["P4"] = p4
            # ---------------- P2 -----------------------------------------
            p2 = {}
            for Td in SPANS_D:
                gr = g2_real(a, Td, m)
                nn = nl["N1"][f"G2_{Td}"]
                p2[str(Td)] = dict(G2_real=gr, N1_med=nn["med"],
                                   ratio=float(gr / nn["med"]) if nn["med"]
                                   else np.nan,
                                   band_5_95=[nn["q05"] / nn["med"],
                                              nn["q95"] / nn["med"]],
                                   band_1_99=[nn["q01"] / nn["med"],
                                              nn["q99"] / nn["med"]],
                                   in_5_95=bool(nn["q05"] <= gr <= nn["q95"]),
                                   in_1_99=bool(nn["q01"] <= gr <= nn["q99"]))
            pr["P2"] = p2
            # ---------------- P1 -----------------------------------------
            e2 = [float(np.mean(a[f"T{Td}_e_hat"][m] ** 2)) for Td in SPANS_D]
            sl = slope_lnT(e2)
            n1s, n5s = nl["N1"]["P1_slope"], (nl.get("N5") or {}).get("P1_slope")
            n5r = nl["N5r"]["P1_slope"]
            pr["P1"] = dict(mean_e2=e2, slope=sl,
                            N1_band=[n1s["q05"], n1s["q95"]],
                            N1_med=n1s["med"],
                            in_N1=bool(n1s["q05"] <= sl <= n1s["q95"]),
                            N5_band=[n5s["q05"], n5s["q95"]] if n5s else None,
                            in_N5=bool(n5s["q05"] <= sl <= n5s["q95"])
                            if n5s else None,
                            N5r_band=[n5r["q05"], n5r["q95"]],
                            in_N5r=bool(n5r["q05"] <= sl <= n5r["q95"]))
            # ---------------- P5 -----------------------------------------
            p5 = {}
            for Td in SPANS_D:
                rw = float(np.mean(a[f"T{Td}_rw"][m]))
                nn = nl["N1"][f"rw_{Td}"]
                p5[str(Td)] = dict(RW=rw, N1_med=nn["med"],
                                   N1_band=[nn["q05"], nn["q95"]],
                                   in_band=bool(nn["q05"] <= rw <= nn["q95"]))
            pr["P5"] = p5
            # ---------------- N4 / N5 attribution ------------------------
            pr["attrib"] = {}
            for nm in ("N4", "N5", "N5r", "N2"):
                nn = nl.get(nm)
                if not nn:
                    continue
                pr["attrib"][nm] = {
                    "D224_med": nn["D224"]["med"],
                    "D224_band": [nn["D224"]["q05"], nn["D224"]["q95"]],
                    "G2_224_med": nn["G2_224"]["med"],
                    "P1_slope_band": [nn["P1_slope"]["q05"],
                                      nn["P1_slope"]["q95"]],
                }
            R["pairs"][key] = pr
        # ---------------- pooled + P3 -----------------------------------
        good = [k for k in keys if "P4" in R["pairs"][k]]
        pooled = {}
        for Td in SPANS_D:
            ds = [R["pairs"][k]["P4"][str(Td)]["D_trip"] for k in good]
            pooled[str(Td)] = dict(mean=float(np.mean(ds)),
                                   n_pos=int(sum(d > 0 for d in ds)),
                                   n=len(ds))
        # pooled batch-means t over all pairs' batches
        for Td in SPANS_D:
            bms = []
            for k in good:
                a = arr[k]
                m = np.ones(a["anchors"].size, bool) if setname == "ALL" \
                    else a["admissible"].astype(bool)
                bms.append(batch_means(per_anchor_D(a, Td)[m],
                                       R["pairs"][k]["n_b"]))
            bm = np.concatenate(bms)
            t = bm.mean() / (bm.std(ddof=1) / np.sqrt(bm.size))
            pooled[str(Td)]["pooled_t"] = float(t)
            pooled[str(Td)]["pooled_p"] = float(1 - tdist.cdf(t, bm.size - 1))
            pooled[str(Td)]["pooled_nb"] = int(bm.size)
            pooled[str(Td)]["holm_p"] = list(holm(
                [R["pairs"][k]["P4"][str(Td)]["p"] for k in good]))
        R["pooled_P4"] = pooled
        R["pooled_P1_slope"] = float(np.mean([R["pairs"][k]["P1"]["slope"]
                                              for k in good]))
        # P3 chi-grading
        rho, Rr, chis = [], [], []
        for k in good:
            rec = real["pairs"][k]
            chi = rec["chi_screen"]
            kdt = nulls["pairs"][k]["cal_N1"]["kappa"]
            rho.append(gamma2(chi, kdt) / gamma2(0.0, kdt))
            g2r = R["pairs"][k]["P2"]["224"]["G2_real"]
            n2m = nulls["pairs"][k]["N2"]["G2_224"]["med"]
            Rr.append(g2r / n2m if n2m else np.nan)
            chis.append(chi ** 2)
        rho, Rr, chis = np.array(rho), np.array(Rr), np.array(chis)
        S = float(((rho - 1) * (Rr - 1)).sum() / ((rho - 1) ** 2).sum())
        sp = spearmanr(Rr, chis)
        lo = [k for k, c in zip(good, chis) if c < 0.05]
        hi = [k for k, c in zip(good, chis) if c >= 0.05]
        dlo = np.mean([R["pairs"][k]["P4"]["224"]["D_trip"] for k in lo]) \
            if lo else np.nan
        dhi = np.mean([R["pairs"][k]["P4"]["224"]["D_trip"] for k in hi]) \
            if hi else np.nan
        R["P3"] = dict(pairs=good, rho=list(rho), R=list(Rr), chi2=list(chis),
                       S=S, crit=0.295, S_pass=bool(S > 0.295),
                       spearman_rho=float(sp.statistic),
                       spearman_p=float(sp.pvalue),
                       D_low_chi2=float(dlo), D_high_chi2=float(dhi),
                       D_ratio=float(dhi / dlo) if dlo else np.nan,
                       chi2_range=float(chis.max() - chis.min()))
        res["anchor_sets"][setname] = R
    # ---------------- V-gates + decision rule ---------------------------
    V = {}
    for k in keys:
        nl = nulls["pairs"][k]
        V[k] = dict(V6=nl["V6"], V7=dict(
            z_beta_real=nl["N5_cal"]["z_beta_real"],
            z_beta_N1_med=nl["N5_cal"]["z_beta_N1_med"],
            beta0_rw_sd=nl["N5_cal"]["beta0_rw_sd"],
            N1_slope=[nl["N1"]["P1_slope"]["q05"], nl["N1"]["P1_slope"]["q95"]],
            N5_slope=[nl["N5"]["P1_slope"]["q05"], nl["N5"]["P1_slope"]["q95"]]
            if nl.get("N5") else None,
            N5r_slope=[nl["N5r"]["P1_slope"]["q05"],
                       nl["N5r"]["P1_slope"]["q95"]],
            disjoint_N5=(bool(nl["N5"]["P1_slope"]["q05"]
                              > nl["N1"]["P1_slope"]["q95"]
                              or nl["N5"]["P1_slope"]["q95"]
                              < nl["N1"]["P1_slope"]["q05"])
                         if nl.get("N5") else False),
            disjoint_N5r=bool(nl["N5r"]["P1_slope"]["q05"]
                              > nl["N1"]["P1_slope"]["q95"]
                              or nl["N5r"]["P1_slope"]["q95"]
                              < nl["N1"]["P1_slope"]["q05"])),
            V8=dict(fit=nl["N4_fit"], D224=nl["N4"]["D224"],
                    G2_224=nl["N4"]["G2_224"],
                    P1_slope=nl["N4"]["P1_slope"]),
            V9=nl["V9"], V9b=nl.get("V9b"))
    res["V"] = V
    adm = [real["pairs"][k]["admissible_frac"] for k in keys]
    res["decision"] = dict(
        admissible_fracs=adm,
        n_below_50=int(sum(f < 0.5 for f in adm)),
        not_run_G7=bool(sum(f < 0.5 for f in adm) > len(adm) / 2),
        v6_pass=[bool(V[k]["V6"]["selected"] is not None) for k in keys],
        v7_pass_N5=[V[k]["V7"]["disjoint_N5"] for k in keys],
        v7_pass_N5r=[V[k]["V7"]["disjoint_N5r"] for k in keys],
        panel_size=len(keys))
    json.dump(res, open(os.path.join(OUTD, "rp_stats.json"), "w"), indent=1,
              default=float)
    # ---------------- print ---------------------------------------------
    for setname, R in res["anchor_sets"].items():
        print(f"\n######## anchor set = {setname} ########")
        print("\nP4  D_trip (pre-registered primary span 224 d in bold)")
        print("pair          " + "".join(f"  T={d:>4}d" for d in SPANS_D)
              + "   |  N1 median (224d)   band")
        for k in keys:
            pr = R["pairs"][k]
            if "P4" not in pr:
                print(f"{k:14s} skipped ({pr.get('skipped')})")
                continue
            row = "".join(f"  {pr['P4'][str(d)]['D_trip']:8.3f}"
                          for d in SPANS_D)
            b = pr["P4"]["224"]
            print(f"{k:14s}{row}   |  {b['N1_med']:8.3f}  "
                  f"[{b['N1_band'][0]:.3f},{b['N1_band'][1]:.3f}] "
                  f"{'IN' if b['in_band'] else 'OUT'}  p={b['p']:.3f}")
        p = R["pooled_P4"]["224"]
        print(f"POOLED 224d: mean {p['mean']:.3f}, {p['n_pos']}/{p['n']} pairs "
              f"positive, pooled t={p['pooled_t']:.2f} p={p['pooled_p']:.4f}")
        print("\nP2  G2_real / median_N1(G2)   [N1 5-95 % band]")
        for k in keys:
            pr = R["pairs"][k]
            if "P2" not in pr:
                continue
            q = pr["P2"]["224"]
            print(f"{k:14s} {q['ratio']:8.3f}  "
                  f"[{q['band_5_95'][0]:.3f},{q['band_5_95'][1]:.3f}] "
                  f"{'IN' if q['in_5_95'] else 'OUT'}   1-99 % "
                  f"{'IN' if q['in_1_99'] else 'OUT'}")
        print("\nP1  slope of ln mean(e^2) on ln T")
        for k in keys:
            pr = R["pairs"][k]
            if "P1" not in pr:
                continue
            q = pr["P1"]
            print(f"{k:14s} {q['slope']:+7.3f}   N1 "
                  f"[{q['N1_band'][0]:+.3f},{q['N1_band'][1]:+.3f}] "
                  f"{'IN' if q['in_N1'] else 'OUT'}   N5r "
                  f"[{q['N5r_band'][0]:+.3f},{q['N5r_band'][1]:+.3f}] "
                  f"{'IN' if q['in_N5r'] else 'OUT'}")
        print(f"POOLED slope {R['pooled_P1_slope']:+.3f}")
        print("\nP5  induced random-walk share (tau = 28 d)")
        for k in keys:
            pr = R["pairs"][k]
            if "P5" not in pr:
                continue
            q = pr["P5"]["224"]
            print(f"{k:14s} {q['RW']:8.4f}   N1 med {q['N1_med']:8.4f} "
                  f"[{q['N1_band'][0]:.4f},{q['N1_band'][1]:.4f}] "
                  f"{'IN' if q['in_band'] else 'OUT'}")
        q = R["P3"]
        print(f"\nP3  S = {q['S']:.3f} (crit 0.295) -> "
              f"{'PASS' if q['S_pass'] else 'FAIL'};  Spearman "
              f"{q['spearman_rho']:+.2f} (p={q['spearman_p']:.2f}); "
              f"D(high chi2)/D(low chi2) = {q['D_ratio']:.2f}; "
              f"chi^2 range {q['chi2_range']:.3f}")
        print("    rho_i =", [round(x, 3) for x in q["rho"]])
        print("    R_i   =", [round(x, 3) for x in q["R"]])
    print("\n######## V-gates ########")
    for k in keys:
        v = V[k]
        print(f"{k:14s} V6 n_b={v['V6']['selected']} cov="
              f"{ {a: round(b,3) for a,b in v['V6']['coverage'].items()} }")
    for k in keys:
        v = V[k]["V7"]
        print(f"{k:14s} V7 Zb_real={v['z_beta_real']:.2f} "
              f"Zb_N1={v['z_beta_N1_med']:.2f} sd_b0={v['beta0_rw_sd']:.2e} "
              f"N1slope {v['N1_slope'][0]:+.2f},{v['N1_slope'][1]:+.2f} "
              f"N5 {v['N5_slope']} disjoint={v['disjoint_N5']} | "
              f"N5r {[round(x,2) for x in v['N5r_slope']]} "
              f"disjoint={v['disjoint_N5r']}")
    for k in keys:
        v = V[k]
        print(f"{k:14s} V9 ModelM@heldout-kappa G7 "
              f"{v['V9']['g7_frac_med']:.3f} "
              f"[{v['V9']['g7_frac_q05']:.3f},{v['V9']['g7_frac_q95']:.3f}] "
              f"| @screening-kappa "
              f"{v['V9b']['g7_frac_med']:.3f} "
              f"[{v['V9b']['g7_frac_q05']:.3f},{v['V9b']['g7_frac_q95']:.3f}] "
              f"| REAL {real['pairs'][k]['admissible_frac']:.3f}")
    d = res["decision"]
    print(f"\nDECISION: admissible fracs {[round(x,3) for x in d['admissible_fracs']]}"
          f" -> {d['n_below_50']}/{d['panel_size']} below 50 % -> "
          f"section 9.4 NOT RUN = {d['not_run_G7']}")
    print("wrote rp_stats.json")


if __name__ == "__main__":
    main()
