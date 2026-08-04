"""Round 3: print the tables that go into round3_confirmatory.md.

Pure reporting -- reads results/round3_detect.json + round3_tests.json +
round3_trades.csv + round3_events.csv and formats them. No inference here.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

RES = pathlib.Path(__file__).resolve().parent / "results"

d = json.load(open(RES / "round3_detect.json"))
det = d["assets"]
t = json.load(open(RES / "round3_tests.json"))
ev = pd.read_csv(RES / "round3_events.csv", parse_dates=["date"])

print("=" * 78)
print("PANEL")
syms = [s for s, v in det.items() if "skipped" not in v]
nb = [det[s]["n_bars"] for s in syms]
print(f"assets={len(syms)}  bars {min(nb)}-{max(nb)}  "
      f"span {min(det[s]['first'] for s in syms)}..{max(det[s]['last'] for s in syms)}")
print(f"episodes(min5) total = {sum(len(det[s]['episodes_cv95_min5']) for s in syms)}")
print(f"mean share of days above cv95 = "
      f"{np.mean([det[s]['share_days_above_cv95'] for s in syms]):.4f}")
print(f"median pointwise cv95 MC SE = "
      f"{np.median([det[s]['cv95_mc_se_median'] for s in syms]):.3f}")

print("\n" + "=" * 78)
print("S1  whole-sample GSADF, wild bootstrap")
print(json.dumps(t["S1_gsadf"], indent=1))
ps = sorted((det[s]["gsadf_wild_p"], s, det[s]["gsadf_obs"]) for s in syms)
print("lowest 12 p-values:")
for p, s, g in ps[:12]:
    print(f"   {s:12s} GSADF={g:6.2f}  p={p:.3f}")

print("\n" + "=" * 78)
print("S3 / S2  event hit rates")
print(json.dumps(t["S3_hit_rates"], indent=1))
print(json.dumps(t["S2_crash_rule_min2days"], indent=1))
print(f"events per asset: mean {len(ev)/len(syms):.1f}")

print("\n" + "=" * 78)
print("TEST A")
print(json.dumps(t["TEST_A"]["A1_pooled_mw"], indent=1))
a2 = {k: v for k, v in t["TEST_A"]["A2_cluster_wilcoxon"].items() if k != "clusters"}
print(json.dumps(a2, indent=1))
print("clusters used:")
for c in t["TEST_A"]["A2_cluster_wilcoxon"].get("clusters", []):
    print(f"   {c['span']}  hits={c['n_hit']:3d} miss={c['n_miss']:3d}  "
          f"S_hit={c['mean_S_hit']:+.3f} S_miss={c['mean_S_miss']:+.3f}  "
          f"d={c['d']:+.3f}")
print("TEST_A_pass =", t["TEST_A"]["TEST_A_pass"])

print("\n" + "=" * 78)
print("TEST B  (R3-TRADE)")
b = t["TEST_B"]
for k in ("n_trades", "n_assets", "first_entry", "last_entry",
          "mean_gross_short", "mean_funding_recv", "mean_net_primary_30bp",
          "median_net_primary_30bp", "win_rate", "std_net",
          "mean_net_optimistic_20bp", "mean_net_stressed_50bp"):
    print(f"   {k:28s} {b.get(k)}")
print("   B1", json.dumps(b.get("B1_block_bootstrap")))
print("   B2", json.dumps(b.get("B2_placebo")))
print("   B3", json.dumps(b.get("B3_magnitude_gate")))
print("   TEST_B_pass =", b.get("TEST_B_pass"))
print("   S4 by year:")
for y, r in b.get("S4_decomposition", {}).get("by_year", {}).items():
    print(f"      {y}  n={r['n']:3d}  net={r['mean_net']:+.4f}  "
          f"price={r['mean_price']:+.4f}  carry={r['mean_carry']:+.4f}")

print("\n" + "=" * 78)
print("S5  funding-only ablation")
a = t["S5_funding_only_ablation"]
for k in ("n_trades", "n_assets", "mean_gross_short", "mean_funding_recv",
          "mean_net_primary_30bp", "win_rate", "mean_net_optimistic_20bp",
          "mean_net_stressed_50bp"):
    print(f"   {k:28s} {a.get(k)}")
print("   B1-style", json.dumps(a.get("B1_block_bootstrap")))

if (RES / "round3_trades.csv").exists():
    tr = pd.read_csv(RES / "round3_trades.csv", parse_dates=["entry", "exit"])
    print("\n   R3-TRADE trade list:")
    for _, r in tr.sort_values("entry").iterrows():
        print(f"      {r.symbol:12s} {r.entry.date()} F={r.F_entry:+.2f} "
              f"price={r.gross_short:+.4f} carry={r.funding_recv:+.4f} "
              f"net={r.net_primary:+.4f}")
