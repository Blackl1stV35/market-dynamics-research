"""Dollar-P&L phase profile: is the pre-registered trade's profit specific to the roll
window, or would shorting the calendar spread over ANY 5-day mid-cycle window pay?

For each entry phase e (trading-day-of-month) the identical trade is run:
  short 1 calendar spread at the settlement of trading-day-of-month e,
  cover at the settlement of trading-day-of-month e+5,
one contract of CL, HO, RB and NG per month, net of the pre-registered professional
costs. The pre-registered leg R is e = 9 (bd9 -> bd14). Months where a handover falls
inside the holding period are skipped for that instrument (same rule as the main test).
"""
import json
import numpy as np
import pandas as pd
import round2_analysis as A

COST = {"CL": 14.0, "NG": 14.0, "HO": 8.20, "RB": 8.20}


def leg(entry_bdom, hold=5):
    per_month = {}
    n_by_inst = {}
    for inst in A.INSTRUMENTS:
        df, b, db = A.load(inst)
        bdom = df["bdom"].to_numpy()
        hand = df["is_handover"].to_numpy(dtype=bool)
        mult = A.MULTIPLIER[inst]
        k = 0
        for i in np.where(bdom == entry_bdom)[0]:
            j = i + hold
            if j >= len(b):
                continue
            if hand[i + 1:j + 1].any():
                continue
            pnl = -(b[j] - b[i]) * mult - COST[inst]
            per_month.setdefault(df.index[i].to_period("M"), {})[inst] = pnl
            k += 1
        n_by_inst[inst] = k
    months = sorted(per_month)
    tot = np.array([sum(per_month[m].values()) for m in months])
    yr = np.array([m.year for m in months])
    rng = np.random.default_rng(11)
    bs = [tot[rng.integers(0, len(tot), len(tot))].mean() for _ in range(4000)]
    recent = tot[yr >= 2014]
    return dict(entry_bdom=int(entry_bdom), n_months=len(months), n_by_inst=n_by_inst,
                mean=float(tot.mean()), median=float(np.median(tot)),
                sd=float(tot.std()), hit=float(np.mean(tot > 0)),
                ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                ann_sharpe=float(tot.mean() / tot.std() * np.sqrt(12)),
                mean_2014plus=float(recent.mean()) if len(recent) > 12 else None,
                sharpe_2014plus=float(recent.mean() / recent.std() * np.sqrt(12))
                if len(recent) > 12 else None)


if __name__ == "__main__":
    rows = [leg(e) for e in range(1, 17)]
    for r in rows:
        mark = "   <== pre-registered leg R" if r["entry_bdom"] == 9 else ""
        m14 = f"{r['mean_2014plus']:+8.1f}" if r["mean_2014plus"] is not None else "     n/a"
        print(f"  enter bd{r['entry_bdom']:2d} -> bd{r['entry_bdom'] + 5:2d}: n={r['n_months']:3d} "
              f"mean ${r['mean']:+8.1f}/mo CI[{r['ci95'][0]:+8.1f},{r['ci95'][1]:+8.1f}] "
              f"hit {r['hit']:.3f} Sharpe {r['ann_sharpe']:+.2f} | 2014+ ${m14}/mo{mark}")
    with open(A.RES / "pnl_phase_profile.json", "w") as f:
        json.dump(rows, f, indent=1)
