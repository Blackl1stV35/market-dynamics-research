"""Apply the pre-registered admissibility gates to the universe scan and emit the panel.

All gate inputs are SCREENING-subsample statistics; no PnL, no held-out data.
The thresholds are fixed in the pre-registration §3 and are justified by the
synthetic validation (§8), which uses no real data at all.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib                                                          # noqa: E402

TAU = 4320                       # evaluation window, bars (= hours) = 180 days
GATES = dict(
    G0_min_screen_bars=15000,
    G0_min_frac_contiguous=0.995,
    G1_adf_p_max=0.01,
    G2_t_lag1_max=-2.5,          # tradeable-increment loading, HAC(24) t
    G3_min_rev_per_tau=8.0,      # -> rev_per_1000h >= 8000/TAU = 1.852
    G3_cross_ratio_lo=0.25,
    G3_cross_ratio_hi=4.0,
    G4_min_corr_u_dx=0.97,
    G5_max_kurt=200.0,           # a level distribution dominated by a handful of
)                                # dislocations is not an OU in any useful sense
PANEL_SIZE = 5


def main():
    scan = json.loads((lib.RES / "scan_universe.json").read_text())
    rows = []
    for r in scan:
        if "error" in r or "skip" in r:
            rows.append({**r, "admissible": False, "fail": ["scan"]})
            continue
        fail = []
        if r["n_screen"] < GATES["G0_min_screen_bars"]:
            fail.append("G0")
        if r["adf_p"] > GATES["G1_adf_p_max"]:
            fail.append("G1")
        if r["t_lag1"] > GATES["G2_t_lag1_max"]:
            fail.append("G2")
        rev_tau = r["rev_per_1000h"] * TAU / 1000.0
        ratio = r["reversals"] / r["ou_implied_rev"] if r["ou_implied_rev"] > 0 else 0
        if rev_tau < GATES["G3_min_rev_per_tau"]:
            fail.append("G3a")
        if not (GATES["G3_cross_ratio_lo"] <= ratio <= GATES["G3_cross_ratio_hi"]):
            fail.append("G3b")
        if r["kurt"] > GATES["G5_max_kurt"]:
            fail.append("G5")
        rows.append({**r, "rev_per_tau": rev_tau, "cross_ratio": ratio,
                     "admissible": not fail, "fail": fail})
    rows.sort(key=lambda z: -z.get("screen_quote_volume", 0))
    adm = [z for z in rows if z["admissible"]]
    out = {"gates": GATES, "tau": TAU, "n_scanned": len(scan),
           "n_admissible": len(adm),
           "admissible": [z["symbol"] for z in adm],
           "panel": [z["symbol"] for z in adm[:PANEL_SIZE]],
           "rows": rows}
    (lib.RES / "panel.json").write_text(json.dumps(out, indent=1))
    print(f"scanned {len(scan)}  admissible {len(adm)}  panel {out['panel']}")
    print(f"{'symbol':12s} {'s_bp':>7s} {'c':>6s} {'rev/tau':>8s} {'ratio':>6s} "
          f"{'t_lag1':>7s} {'adf_p':>9s} {'kurt':>8s}  fail")
    for z in rows:
        if "error" in z or "skip" in z:
            print(f"{z['symbol']:12s} scan failed"); continue
        print(f"{z['symbol']:12s} {z['s_bp']:7.2f} {z['c']:6.3f} "
              f"{z['rev_per_tau']:8.2f} {z['cross_ratio']:6.2f} {z['t_lag1']:7.2f} "
              f"{z['adf_p']:9.1e} {z['kurt']:8.1f}  {','.join(z['fail'])}")


if __name__ == "__main__":
    main()
