"""
Part 3 -- is the READING (ii) headline finding ("genericity survives, but the
admissible range narrows from ~36-40% to ~20-25% of mean") an artifact of the
specific q_pos=q_ord=3.0 admissibility threshold chosen in
p17_admissibility_search.py, or does the same qualitative pattern hold at a
looser (q=2.0, ~2.3% one-sided violation probability) and a tighter (q=4.0,
~3e-5 one-sided violation probability) margin? Run at the same (kappa1,kappa2)
representative pair used for the note's headline numbers.
"""
import json
from p17_admissibility_search import run_reading, KAPPA1, KAPPA2

results = {}
for q in [2.0, 3.0, 4.0]:
    # mu is calibrated ONCE, always at q_cal=3.0 (matching the main search's headline
    # calibration) -- only the admissibility TEST threshold q_pos=q_ord=q varies here.
    # See run_reading's own docstring for why calibrating and testing at the SAME q
    # would make the sweep q-invariant by cancellation (an actual bug caught while
    # building this check, not a hypothetical).
    r = run_reading(f"THRESHOLD ROBUSTNESS: mu-FIXED, q_test={q} (q_cal=3.0 always)",
                     KAPPA1, KAPPA2, "fixed", q_pos=q, q_ord=q, n_random=1500,
                     q_cal_pos=3.0, q_cal_ord=3.0)
    s10 = r["spillover_summary"]["10"]
    results[str(q)] = dict(
        q=q, n_total=r["n_total"], n_admissible=r["n_admissible"],
        pct_admissible=100.0 * r["n_admissible"] / r["n_total"],
        full_range_pct=s10["full_range_pct_of_mean"],
        adm_range_pct=s10["adm_range_pct_of_mean"],
    )

print("\n" + "=" * 78)
print("THRESHOLD ROBUSTNESS SUMMARY (S(H=10) range, kappa1=0.10, kappa2=0.14)")
print("=" * 78)
for q, r in results.items():
    print(f"  q={q}: {r['pct_admissible']:5.1f}% admissible ({r['n_admissible']}/{r['n_total']})  "
          f"full_range={r['full_range_pct']:.2f}%  admissible_range={r['adm_range_pct']:.2f}%")

with open("results/p17_threshold_robustness_results.json", "w") as f:
    json.dump(results, f, indent=2, default=float)
print("\nWrote results/p17_threshold_robustness_results.json")
