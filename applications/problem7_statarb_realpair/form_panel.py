"""
Apply the frozen gates of the pre-registration section 3.2 to the screening table
and form the panel by the frozen rule of section 3.5.  Screening data only.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "results")

G = dict(eg_p=0.01, adfB_p_min=0.10, drift_tn=1.5, corr_u=0.97, theta_max=60.0,
         beta_spread=0.25, c_ratio=2.0, eg_blocks=2, min_windows=12)
HELDOUT_BARS = 29339
TAU_BARS = 28 * 24


def gates(r):
    f = []
    if not (r["eg_p"] <= G["eg_p"]):
        f.append("G1")
    if not (r["adfB_p"] > G["adfB_p_min"]):
        f.append("G1b")
    if not (r["drift_tn"] <= G["drift_tn"]):
        f.append("G1c")
    if not (r["corr_u"] >= G["corr_u"]):
        f.append("G4")
    if not (r["theta_max"] >= G["theta_max"]):
        f.append("G5")
    if not (r["eg_blocks"] >= G["eg_blocks"] and
            r["beta_spread"] <= G["beta_spread"] and
            r["c_ratio"] <= G["c_ratio"]):
        f.append("G6")
    nwin = (HELDOUT_BARS - 224 * 24) / TAU_BARS
    if nwin < G["min_windows"]:
        f.append("G8")
    return f


def rate_gates(r):
    f = []
    if not (r["t_lag1"] <= -2.5):
        f.append("G2")
    if not (r["rev_per_tau"] >= 8):
        f.append("G3a")
    if not (0.25 <= r["rev_ratio"] <= 4):
        f.append("G3b")
    return f


def main():
    rows = json.load(open(os.path.join(OUTD, "screen_all_pairs.json")))
    for r in rows:
        r["fail"] = gates(r)
        r["fail_rate"] = rate_gates(r)
    ok = [r for r in rows if not r["fail"]]
    print(f"{len(rows)} pairs screened, {len(ok)} pass the moment-arm gates")
    from collections import Counter
    print("fail counts:", Counter(x for r in rows for x in r["fail"]))
    # strata on chi^2
    def stratum(r):
        c2 = r["chi"] ** 2
        return 0 if c2 < 0.05 else (1 if c2 < 0.20 else 2)
    panel, used = [], set()
    dxcache = {}
    for st in (0, 1, 2):
        cand = sorted([r for r in ok if stratum(r) == st], key=lambda r: r["eg_t"])
        take = 0
        for r in cand:
            if take >= 2:
                break
            if r["A"] in used or r["B"] in used:
                continue
            panel.append(r)
            used.update([r["A"], r["B"]])
            take += 1
    panel = sorted(panel, key=lambda r: r["chi"] ** 2)
    print(f"\npanel of {len(panel)}:")
    hdr = ("A", "B", "eg_t", "eg_p", "beta", "s", "hl_h", "chi", "c", "theta_max",
           "drift_tn", "corr_u", "beta_spread", "c_ratio", "eg_blocks",
           "t_lag1", "rev_per_tau", "rev_ratio")
    print(" | ".join(hdr))
    for r in panel:
        print(" | ".join(f"{r[k]:.4g}" if isinstance(r[k], float) else str(r[k])
                         for k in hdr), "|| rate-gate fails:", r["fail_rate"])
    json.dump(dict(gates=G, n_screened=len(rows), n_pass=len(ok),
                   panel=panel, admissible=ok[:200]),
              open(os.path.join(OUTD, "panel.json"), "w"), indent=1)
    # summary stats of the admissible set
    if ok:
        for k in ("c", "s", "hl_h", "chi", "theta_max", "eg_t", "drift_tn"):
            v = np.array([r[k] for r in ok])
            print(f"admissible {k}: min {v.min():.4g} q25 {np.quantile(v,.25):.4g} "
                  f"med {np.median(v):.4g} q75 {np.quantile(v,.75):.4g} max {v.max():.4g}")


if __name__ == "__main__":
    main()
