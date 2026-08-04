"""Adversarial check (labeled EXPLORATORY, cannot upgrade the primary verdict).

If the trading-day-of-month-5 signal in the CALENDAR SPREAD were really a generic
mid-month calendar/announcement effect in energy prices, it should show up in the FLAT
PRICE too. The theory says the opposite: roll flow trades the SPREAD (sell c1, buy c2),
leaving the flat price untouched to first order. So the identical machinery is re-run
with the observable replaced by:
    (a) the front contract's own price   c1
    (b) the second contract's own price  c2
    (c) the calendar spread              c2 - c1   (the primary observable, for reference)
The handover mask is left in place for all three so the event samples are identical.
"""
import json
import numpy as np
import pandas as pd
import round2_analysis as A


def run(observable):
    per_inst, master = {}, None
    for inst in A.INSTRUMENTS:
        df = pd.read_csv(A.DATA / f"{inst}.csv", parse_dates=["date"]).set_index("date")
        b = observable(df).to_numpy(dtype=float)
        db = np.empty(len(b)); db[0] = np.nan; db[1:] = np.diff(b)
        db[df["is_handover"].to_numpy(dtype=bool)] = np.nan
        per_inst[inst] = (df, A.precompute(db, A.SPEC["A1"]))
        master = df.index if master is None else master.union(df.index)
    aligned = A.build_pool(master, per_inst)
    real_pos = {}
    for inst in A.INSTRUMENTS:
        df, pre = per_inst[inst]
        a = A.anchors_A1(df)
        a = a[np.isfinite(pre["prod"][a]) & np.isfinite(pre["zP"][a])]
        real_pos[inst] = master.searchsorted(df.index[a])
    elig = {i: np.where(np.isfinite(aligned[i]["prod"])
                        & np.isfinite(aligned[i]["zP"]))[0] for i in A.INSTRUMENTS}
    pools, n_keys = A.cycle_pools(elig, real_pos, master)
    real = A.pooled_stats(aligned, real_pos)
    rng = np.random.default_rng(2026)
    pl1, pl2 = [], []
    for _ in range(4000):
        st = A.pooled_stats(aligned, A.draw_cycle(rng, pools, n_keys))
        pl1.append(st["S1"]); pl2.append(st["S2"])
    pl1, pl2 = np.array(pl1), np.array(pl2)
    return dict(n=real["n"], S1=real["S1"], S2=real["S2"], mean_zW=real["mean_zW"],
                p_S1=float(np.mean(pl1 <= real["S1"])),
                p_S2=float(np.mean(pl2 <= real["S2"])),
                placebo_S1_mean=float(pl1.mean()), placebo_S1_sd=float(pl1.std()),
                placebo_S2_mean=float(pl2.mean()), placebo_S2_sd=float(pl2.std()))


if __name__ == "__main__":
    out = {}
    for name, f in (("front_price_c1", lambda d: d["c1"]),
                    ("second_price_c2", lambda d: d["c2"]),
                    ("calendar_spread", lambda d: d["spread"])):
        out[name] = run(f)
        r = out[name]
        print(f"  {name:16s}: n={r['n']} S1={r['S1']:+.4f} (placebo {r['placebo_S1_mean']:+.4f}"
              f"+-{r['placebo_S1_sd']:.4f}) p={r['p_S1']:.4f} | S2={r['S2']:+.4f} "
              f"p={r['p_S2']:.4f} | zW={r['mean_zW']:+.4f}")
    with open(A.RES / "observable_placebo.json", "w") as fh:
        json.dump(out, fh, indent=1)
