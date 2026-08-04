"""Print the report tables from the committed result JSONs."""
import json
import sys
from pathlib import Path

D = Path(__file__).parent
SYMS = ["USDJPY", "XAUUSD", "GBPJPY"]


def g(p):
    try:
        return json.loads((D / p).read_text())
    except Exception:                                     # noqa: BLE001
        return None


def cost_tables():
    for sym in SYMS:
        r = g(f"cost_model_results_{sym}.json")
        if not r:
            print(f"-- {sym}: no results\n")
            continue
        sm_ = r["spread_model"]
        print(f"=== {sym}  shape={sm_['shape_source']} sampledays={sm_['n_sample_days']} "
              f"k={sm_['level_diag'].get('k_bias')} months={sm_['level_diag'].get('n_months')}")
        v = r.get("spread_model_validation") or {}
        if v:
            print(f"    holdout: n={v.get('n_holdout_days')} day-mean bias "
                  f"{v.get('day_mean_bias_pct'):+.1f}%  minute corr "
                  f"{v.get('mean_minute_corr'):.3f}")
        sa = r["spread_applied"]
        print(f"    modelled spread over all bars: mean {sa['mean']:.6f} "
              f"median {sa['median']:.6f} p95 {sa['p95']:.6f}")
        for lab in ("as_is", "corrected"):
            b = r["readings"][lab]
            print(f"  -- {lab}: raw PF {b['raw']['profit_factor']:.4f} "
                  f"edge {b['raw']['avg_pnl']:.6f} n {b['raw']['n_trades']:,}")
            print(f"     realised spread cost/trade {b['realised_spread_cost_per_trade']:.6f} "
                  f"(modelled spread at entry {b['modelled_spread_at_entry_mean']:.6f}), "
                  f"commission {b['mean_commission']:.6f}")
            ft = b["flat_typical"]
            print(f"     flat typical: PF {ft['profit_factor']:.4f} "
                  f"Sharpe {ft['sharpe_ann']:+.2f} years>=1 {ft['years_pf_ge_1']}/7")
            for tier in ("T0_spread_only", "T1_spread_plus_commission"):
                print(f"     {tier}:")
                for s, m in b[tier].items():
                    extra = ""
                    if "boot_p_sharpe_le_0" in m and m["boot_p_sharpe_le_0"] is not None:
                        extra = f" bootP(SR<=0) {m['boot_p_sharpe_le_0']:.4f}"
                    print(f"       {s:<26} keep {m['frac_trades_kept']*100:5.1f}%  "
                          f"PF {m['profit_factor']:.4f}  avg {m['avg_pnl']:+.6f}  "
                          f"SR {m['sharpe_ann']:+.2f}  yrs>=1 {m['years_pf_ge_1']}/7{extra}")
            print("     alpha sweep (T0, spread x alpha): " + "  ".join(
                f"{k.split('_')[1]}:PF{v2['profit_factor']:.4f}"
                for k, v2 in b["alpha_sweep_T0"].items()))
        print()


def limit_tables():
    for sym in SYMS:
        for lab in ("corrected", "as_is"):
            r = g(f"limit_order_results_{sym}_{lab}.json")
            if not r:
                continue
            mo = r["market_order_reference"]
            print(f"=== {sym} [{lab}] market order: T0 PF {mo['T0']['profit_factor']:.4f} "
                  f"avg {mo['T0']['avg_pnl']:+.6f} | T1 PF {mo['T1']['profit_factor']:.4f} "
                  f"avg {mo['T1']['avg_pnl']:+.6f}  n {mo['T0']['n_trades']:,}")
            for tag, p in r["policies"].items():
                if not p.get("n_filled"):
                    print(f"   {tag:<16} no fills")
                    continue
                print(f"   {tag:<16} fill {p['fill_rate']*100:5.1f}%  "
                      f"delay {p['mean_fill_delay_min']:.2f}m  "
                      f"T0 PF {p['T0']['profit_factor']:.4f} avg {p['T0']['avg_pnl']:+.6f}  "
                      f"T1 PF {p['T1']['profit_factor']:.4f} avg {p['T1']['avg_pnl']:+.6f}  "
                      f"| same-subset market PF {p['market_order_on_filled_subset']['profit_factor']:.4f} "
                      f"(adv.sel gap {p['adverse_selection_pf_gap']:+.4f})")
            print()


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("all", "cost"):
        cost_tables()
    if what in ("all", "limit"):
        limit_tables()
