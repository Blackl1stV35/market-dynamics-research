"""T4 (H4: dislocation-vs-roll-size elasticity) + descriptive era profile.

T4 is the ONLY pre-registered prediction that discriminates the N-player OW/Campbell-Nutz
structure (flow pinned LINEARLY in inventory => elasticity zeta ~ 1) from generic
transient-impact / square-root-law stories (zeta ~ 0.5). It is conditional on the primary
A1 test rejecting, which it did.

Roll-size regressor (pre-registered): CFTC disaggregated COT swap-dealer gross LONG
positions (the standard proxy for commodity-index inventory that must be rolled), on the
last report date before trading-day-of-month 5, divided by its trailing 52-week mean.
Free CFTC data, 2006-06 onward.

Usage: python round2_t4_and_eras.py --cot <cot_energy.csv>
"""
import argparse
import json

import numpy as np
import pandas as pd

import round2_analysis as A


def eras_profile():
    per_inst, master = {}, None
    for inst in A.INSTRUMENTS:
        df, b, db = A.load(inst)
        per_inst[inst] = (df, A.precompute(db, A.SPEC["A1"]))
        master = df.index if master is None else master.union(df.index)
    aligned = A.build_pool(master, per_inst)
    real_pos, real_dates = {}, {}
    for inst in A.INSTRUMENTS:
        df, pre = per_inst[inst]
        a = A.anchors_A1(df)
        a = a[np.isfinite(pre["prod"][a]) & np.isfinite(pre["zP"][a])]
        real_pos[inst] = master.searchsorted(df.index[a])
        real_dates[inst] = df.index[a]
    elig = {i: np.where(np.isfinite(aligned[i]["prod"])
                        & np.isfinite(aligned[i]["zP"]))[0] for i in A.INSTRUMENTS}
    pools, n_keys = A.cycle_pools(elig, real_pos, master)

    buckets = [(1985, 1995), (1995, 2005), (2005, 2013), (2013, 2019), (2019, 2025)]
    rng = np.random.default_rng(9)
    # one placebo draw set reused across buckets keeps the comparison internally consistent
    draws = [A.draw_cycle(rng, pools, n_keys) for _ in range(2000)]
    out = []
    for y0, y1 in buckets:
        m = {i: (real_dates[i].year >= y0) & (real_dates[i].year < y1) for i in A.INSTRUMENTS}
        if sum(v.sum() for v in m.values()) < 40:
            continue
        real = A.pooled_stats(aligned, {i: real_pos[i][m[i]] for i in A.INSTRUMENTS})
        pl1, pl2 = [], []
        for ch in draws:
            st = A.pooled_stats(aligned, {i: ch[i][m[i]] for i in A.INSTRUMENTS})
            pl1.append(st["S1"]); pl2.append(st["S2"])
        pl1, pl2 = np.array(pl1), np.array(pl2)
        out.append(dict(era=f"{y0}-{y1 - 1}", n=real["n"], S1=real["S1"], S2=real["S2"],
                        mean_zW=real["mean_zW"],
                        p_S1=float(np.mean(pl1 <= real["S1"])),
                        p_S2=float(np.mean(pl2 <= real["S2"])),
                        placebo_S1_mean=float(pl1.mean()),
                        placebo_S2_mean=float(pl2.mean())))
    return out


def t4(cot_path):
    cot = pd.read_csv(cot_path, parse_dates=["date"])
    res = {}
    for inst in A.INSTRUMENTS:
        c = cot[cot["inst"] == inst].sort_values("date").reset_index(drop=True)
        if len(c) < 100:
            res[inst] = dict(note="insufficient COT rows", n=len(c))
            continue
        c["trail"] = c["swap_long"].rolling(52, min_periods=40).mean()
        df, b, db = A.load(inst)
        pre = A.precompute(db, A.SPEC["A1"])
        a = A.anchors_A1(df)
        a = a[np.isfinite(pre["prod"][a]) & np.isfinite(pre["zP"][a])]
        xs, ys, dropped = [], [], 0
        cd = c["date"].to_numpy()
        for i in a:
            d = df.index[i]
            j = np.searchsorted(cd, np.datetime64(d), side="right") - 1   # last report < anchor
            if j < 0 or not np.isfinite(c["trail"].iloc[j]) or c["trail"].iloc[j] <= 0:
                dropped += 1
                continue
            size = c["swap_long"].iloc[j] / c["trail"].iloc[j]
            disloc = abs(pre["sumP"][i]) / pre["scale"][i]   # |sum dB(P)| in vol units
            if not np.isfinite(size) or size <= 0 or not np.isfinite(disloc) or disloc <= 0:
                dropped += 1
                continue
            xs.append(np.log(size)); ys.append(np.log(disloc))
        xs, ys = np.array(xs), np.array(ys)
        if len(xs) < 30:
            res[inst] = dict(n=len(xs), note="too few events")
            continue
        X = np.vstack([np.ones_like(xs), xs]).T
        coef = np.linalg.lstsq(X, ys, rcond=None)[0]
        rng = np.random.default_rng(4)
        boots = [np.linalg.lstsq(X[s := rng.integers(0, len(xs), len(xs))], ys[s],
                                 rcond=None)[0][1] for _ in range(4000)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        res[inst] = dict(n=int(len(xs)), dropped=int(dropped), zeta=float(coef[1]),
                         ci95=[float(lo), float(hi)],
                         first=str(df.index[a][0].date()), last=str(df.index[a][-1].date()),
                         covers_1=bool(lo <= 1.0 <= hi), covers_05=bool(lo <= 0.5 <= hi),
                         covers_0=bool(lo <= 0.0 <= hi))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cot", required=True)
    args = ap.parse_args()

    eras = eras_profile()
    print("Era profile (A1, pooled; descriptive -- placebo p from the same phase null):")
    for r in eras:
        print(f"  {r['era']}: n={r['n']:4d} S1={r['S1']:+.4f} (placebo {r['placebo_S1_mean']:+.4f}) "
              f"p={r['p_S1']:.3f} | S2={r['S2']:+.4f} p={r['p_S2']:.3f} | zW={r['mean_zW']:+.4f}")
    t = t4(args.cot)
    print("\nT4 (zeta: 1 = linear/flow-pinning, 0.5 = square-root law):")
    for k, v in t.items():
        if "zeta" in v:
            print(f"  {k}: n={v['n']} zeta={v['zeta']:+.3f} CI[{v['ci95'][0]:+.3f},"
                  f"{v['ci95'][1]:+.3f}] covers1={v['covers_1']} covers0.5={v['covers_05']} "
                  f"covers0={v['covers_0']}  ({v['first']}..{v['last']})")
        else:
            print(f"  {k}: {v}")
    with open(A.RES / "t4_and_eras.json", "w") as f:
        json.dump(dict(eras=eras, t4=t), f, indent=1)
