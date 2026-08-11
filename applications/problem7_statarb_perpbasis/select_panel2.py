"""Apply the frozen two-branch cost rule and the admissibility gates (pass 2).

Branch rule (pre-registration §6, fixed before either tier was gated):
  T1 = taker on both legs, in-sample Roll half-spreads.  If >= 3 symbols are
       admissible at T1, the panel is formed at T1.
  T2 = maker + BNB, a flat 18.60 bp (a resting limit order at the band crosses no
       spread; the Bertram double-threshold policy IS a resting-limit-order policy).
       Used only if T1 admits < 3, and then the "no-go at the retail taker tier"
       result is itself reported as a finding.

Gate thresholds are fixed in §3.1 and justified by the synthetic validation (§8),
which uses no real data.  All gate inputs are screening-subsample statistics.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib                                                          # noqa: E402

TAU = 4320
GATES = dict(G0_min_screen_bars=15000, G1_adf_p_max=0.01, G2_t_lag1_max=-2.5,
             G3_min_rev_per_tau=8.0, G3_cross_ratio_lo=0.25, G3_cross_ratio_hi=4.0,
             G4_min_corr_u_dx=0.97, G5_max_kurt=200.0)
PANEL_SIZE = 5


def gate(r, tier):
    t = r["tiers"][tier]
    fail = []
    if r["n_screen"] < GATES["G0_min_screen_bars"]:
        fail.append("G0")
    if r["adf_p"] > GATES["G1_adf_p_max"]:
        fail.append("G1")
    if r["t_lag1"] > GATES["G2_t_lag1_max"]:
        fail.append("G2")
    rev_tau = t["rev_per_1000h"] * TAU / 1000.0
    ratio = t["reversals"] / t["ou_implied"] if t["ou_implied"] > 0 else 0.0
    if rev_tau < GATES["G3_min_rev_per_tau"]:
        fail.append("G3a")
    if not (GATES["G3_cross_ratio_lo"] <= ratio <= GATES["G3_cross_ratio_hi"]):
        fail.append("G3b")
    if r["corr_u_dx"] < GATES["G4_min_corr_u_dx"]:
        fail.append("G4")
    if r["kurt"] > GATES["G5_max_kurt"]:
        fail.append("G5")
    return fail, rev_tau, ratio


def main():
    scan = json.loads((lib.RES / "scan_universe2.json").read_text())
    cost = json.loads((lib.RES / "cost_model.json").read_text())
    rows = []
    for r in scan:
        if "error" in r or "skip" in r:
            rows.append({"symbol": r["symbol"], "bad": True}); continue
        row = {k: r[k] for k in ("symbol", "s_bp", "mean_bp", "kurt", "skew", "adf_p",
                                 "kappa_eff_bw168", "halflife_eff_h", "kappa_flatness",
                                 "beta_nolag", "beta_lag1", "t_lag1", "corr_u_dx",
                                 "wedge_drift_over_s", "wedge_rms_per_bar_over_s",
                                 "n_screen", "screen_quote_volume")}
        for tier in ("taker_sel", "maker_bnb"):
            f, rt, ra = gate(r, tier)
            row[tier] = {**r["tiers"][tier], "rev_per_tau": rt, "cross_ratio": ra,
                         "fail": f, "admissible": not f}
        # the ACTUAL primary taker tier uses the measured Roll half-spreads; it is
        # available only for the symbols whose cost model was built, and is always
        # >= taker_sel, so taker_sel admissibility is an UPPER bound on T1's
        if r["symbol"] in cost["ctilde"]:
            row["ctilde_T1_measured_bp"] = cost["ctilde"][r["symbol"]]["primary"] * 1e4
        rows.append(row)
    rows.sort(key=lambda z: -z.get("screen_quote_volume", 0))
    good = [z for z in rows if not z.get("bad")]
    # T1 admissibility, done correctly.  `taker_sel` charges fees + half a tick,
    # which is a strict LOWER bound on the primary taker cost (fees + the measured
    # in-sample Roll half-spread).  G3a is monotone decreasing in cost, so only the
    # `taker_sel`-admissible symbols can possibly be admissible at the real T1 cost.
    # Those few are re-gated at the MEASURED cost, from screen_results.json, so the
    # gate is applied at exactly the cost that will be charged.
    scr = {z["symbol"]: z for z in
           json.loads((lib.RES / "screen_results.json").read_text())}
    a1 = []
    for z in good:
        if not z["taker_sel"]["admissible"]:
            continue
        sy = z["symbol"]
        if sy not in scr:
            z["T1_measured"] = {"fail": ["not-measured"], "admissible": False}
            continue
        cc = scr[sy]["cost"]["primary"]
        rt = cc["reversals_per_1000h"] * TAU / 1000.0
        ra = cc["crossing_ratio"]
        f = []
        if rt < GATES["G3_min_rev_per_tau"]:
            f.append("G3a")
        if not (GATES["G3_cross_ratio_lo"] <= ra <= GATES["G3_cross_ratio_hi"]):
            f.append("G3b")
        z["T1_measured"] = {"ctilde_bp": cc["ctilde_bp"], "c": cc["c"],
                            "rev_per_tau": rt, "cross_ratio": ra,
                            "fail": f, "admissible": not f}
        if not f:
            a1.append(z)
    a2 = [z for z in good if z["maker_bnb"]["admissible"]]
    tier = "taker_T1" if len(a1) >= 3 else "maker_bnb_T2"
    adm = a1 if tier == "taker_T1" else a2
    out = {"gates": GATES, "tau": TAU, "n_scanned": len(scan),
           "n_admissible_T1_measured": len(a1),
           "n_admissible_taker_lowerbound": sum(1 for z in good if z["taker_sel"]["admissible"]), "n_admissible_maker": len(a2),
           "tier_selected": tier,
           "admissible_T1_measured": [z["symbol"] for z in a1],
           "T1_measured_detail": {z["symbol"]: z["T1_measured"] for z in good if "T1_measured" in z},
           "admissible_maker": [z["symbol"] for z in a2],
           "panel": [z["symbol"] for z in adm[:PANEL_SIZE]], "rows": rows}
    (lib.RES / "panel2.json").write_text(json.dumps(out, indent=1))
    print(f"scanned {len(scan)}  admissible@T1(measured) {len(a1)}  "
          f"admissible@maker {len(a2)}  -> tier {tier}  panel {out['panel']}")
    print(f"{'symbol':11s}{'s_bp':>7s}{'flat':>7s}{'kurt':>9s}{'t_lag1':>8s}"
          f"{'corr':>7s} | {'c_tk':>6s}{'rev/tau':>8s}{'ratio':>6s} tk_fail |"
          f" {'c_mk':>6s}{'rev/tau':>8s}{'ratio':>6s} mk_fail")
    for z in good:
        tk, mk = z["taker_sel"], z["maker_bnb"]
        print(f"{z['symbol']:11s}{z['s_bp']:7.2f}{z['kappa_flatness']:7.1f}"
              f"{z['kurt']:9.1f}{z['t_lag1']:8.2f}{z['corr_u_dx']:7.3f} | "
              f"{tk['c']:6.3f}{tk['rev_per_tau']:8.2f}{tk['cross_ratio']:6.2f} "
              f"{','.join(tk['fail']) or '-':10s} | "
              f"{mk['c']:6.3f}{mk['rev_per_tau']:8.2f}{mk['cross_ratio']:6.2f} "
              f"{','.join(mk['fail']) or '-'}")


if __name__ == "__main__":
    main()
