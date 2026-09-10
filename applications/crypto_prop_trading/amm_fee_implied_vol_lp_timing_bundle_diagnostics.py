#!/usr/bin/env python
"""Second-stage diagnostic for the AMM fee-implied-vol LP timing candidate.

WHY THIS EXISTS.  In the main run the only arm that appeared to beat its benchmark was the
"beta-matched" variant, which parks in a 50/50 USDC/WETH bundle instead of in USDC while standing
aside.  That arm reported "+8.9%/yr vs always-LP, CI excluding zero".  A 50/50 bundle that is snapped
back to 50/50 at every signal transition is a CONSTANT-MIX portfolio, and a constant-mix portfolio on a
high-volatility asset earns a discrete-rebalancing (volatility-harvesting) premium of roughly
(1/2) w (1-w) sigma^2 per unit time that has nothing whatsoever to do with the fee-implied-volatility
signal.  This script tests exactly that, three ways:

  (1) BLOCK-SHUFFLE PLACEBO of the bundle-park arm -- if a randomly time-shuffled schedule with the same
      exposure and transition statistics earns the same excess, the excess is not the signal.
  (2) CONSTANT-MIX CONTROL -- never an LP at all, just rebalance to 50/50 on exactly the days the rule
      would have entered or exited (simulate_timing(opts={"rebalance_only": True})).  This strips out the
      LP position entirely and leaves only the rebalancing premium.
  (3) The bootstrapped SHARPE DIFFERENCE of the bundle arm vs both benchmarks.

Run:  python amm_fee_implied_vol_lp_timing_bundle_diagnostics.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_concentrated_liquidity_optimal_range_lp as lp   # noqa: E402
import paper_candidate_amm_fee_implied_vol_lp_timing as amm            # noqa: E402

RES = amm.RES
N_DRAWS = 300


def main() -> None:
    out_lines: list[str] = []

    def log(s=""):
        print(s, flush=True); out_lines.append(str(s))

    log("=" * 118)
    log(f"BUNDLE-PARK / CONSTANT-MIX DIAGNOSTIC   {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
    log("=" * 118)
    gasinfo = lp.load_fee_history()
    T = lp.load_table(amm.PRIMARY)
    fees = amm._fees_with_eth_lookup(T)
    D = lp.daily_inputs(T)
    sig = amm.build_signal(T, D, amm.W_PRIMARY)
    hold, d0 = amm.hold_from_vrp(sig["vrp"], amm.THETA_PRIMARY)
    always = np.ones(len(D["days"]), bool)
    SC, CAP = amm.GATE_SCENARIO, amm.CAPITAL

    def sim(h, park="bundle", opts=None):
        return amm.simulate_timing(T, D, h, d0, SC, CAP, gasinfo, fees, park=park, opts=opts)

    r_bundle = sim(hold)
    r_always = sim(always)
    r_cmix = sim(hold, opts={"rebalance_only": True})
    r_cmix_always = sim(always, opts={"rebalance_only": True})     # 50/50 once, then never touched = HODL bundle
    log(amm.summarise(r_bundle, "timing, park=50/50 bundle"))
    log(amm.summarise(r_always, "always-LP (full range)"))
    log(amm.summarise(r_cmix, "CONSTANT-MIX control (no LP at all)"))
    log(amm.summarise(r_cmix_always, "50/50 bundle bought once and held"))
    log(f"    sanity: constant-mix control earned fees {r_cmix['fees_total']:.6f} and IL {r_cmix['il_total']:.6f} "
        f"(both must be exactly 0 -- it never holds an LP position)")

    g_b = amm.grade(r_bundle, "timing park=bundle")
    g_a = amm.grade(r_always, "always-LP")
    g_c = amm.grade(r_cmix, "constant-mix control")
    sd_ba = amm.sharpe_diff_ci(r_bundle, r_always)
    sd_bc = amm.sharpe_diff_ci(r_bundle, r_cmix)
    ex_ba = lp.excess_vs(r_bundle, r_always)
    ex_bc = lp.excess_vs(r_bundle, r_cmix)
    log(f"  bundle vs ALWAYS-LP     : mean excess {ex_ba['mean_ann_pct']:+.2f}%/yr "
        f"CI [{ex_ba['lo_ann_pct']:+.2f},{ex_ba['hi_ann_pct']:+.2f}] beats={ex_ba['beats']};  "
        f"Sharpe diff {sd_ba['diff_point']:+.3f} CI [{sd_ba['diff_lo']:+.3f},{sd_ba['diff_hi']:+.3f}]")
    log(f"  bundle vs CONSTANT-MIX  : mean excess {ex_bc['mean_ann_pct']:+.2f}%/yr "
        f"CI [{ex_bc['lo_ann_pct']:+.2f},{ex_bc['hi_ann_pct']:+.2f}] beats={ex_bc['beats']};  "
        f"Sharpe diff {sd_bc['diff_point']:+.3f} CI [{sd_bc['diff_lo']:+.3f},{sd_bc['diff_hi']:+.3f}]")
    log("  ^ the second row is the one that matters: it asks whether BEING AN LP on the chosen days adds "
        "anything over simply rebalancing a 50/50 bundle on the same days.")

    rng = np.random.default_rng(amm.SEED + 31)
    nets, exc, shs = [], [], []
    for _ in range(N_DRAWS):
        h = amm.block_shuffle(hold, d0, amm.BOOT_L, rng)
        r = sim(h)
        nets.append(r["final_equity"] - r["start_equity"])
        shs.append(lp.sharpe(r["ret"]))
        exc.append(lp.excess_vs(r, r_always, B=200)["mean_ann_pct"])
    nets = np.array(nets); exc = np.array(exc); shs = np.array(shs)
    real_net = r_bundle["final_equity"] - r_bundle["start_equity"]
    log(f"  BLOCK-SHUFFLE PLACEBO of the bundle arm ({N_DRAWS} draws):")
    log(f"      real net {real_net:+,.0f}   placebo net median {np.median(nets):+,.0f} "
        f"[p05 {np.percentile(nets, 5):+,.0f}, p95 {np.percentile(nets, 95):+,.0f}]   "
        f"surviving {np.median(nets) / real_net * 100:.1f}%   p={float((nets >= real_net).mean()):.3f}")
    log(f"      real excess-vs-always {ex_ba['mean_ann_pct']:+.2f}%/yr   placebo excess median "
        f"{np.median(exc):+.2f}%/yr [p05 {np.percentile(exc, 5):+.2f}, p95 {np.percentile(exc, 95):+.2f}]   "
        f"p={float((exc >= ex_ba['mean_ann_pct']).mean()):.3f}")
    log(f"      real Sharpe {lp.sharpe(r_bundle['ret']):+.3f}   placebo Sharpe median {np.median(shs):+.3f}   "
        f"p={float((shs >= lp.sharpe(r_bundle['ret'])).mean()):.3f}")

    # ---- distinctness, shared-denominator decomposition -------------------------------------------------
    # The AMM VRP and the option VRP are both ratios over the SAME sigma_real, so part of their correlation is
    # mechanical.  Correlate the NUMERATORS (sigma_imp vs DVOL) to separate the two.
    log("\n  DISTINCTNESS decomposition (AMM fee-implied vol vs Deribit DVOL):")
    dv = json.loads(amm.DVOL_ETH.read_text())
    dmap = {int(row[0] // 1000): float(row[1]) for row in dv["data"]}
    days = D["days"]
    dvl = np.array([dmap.get(int(t) - amm.DAY, np.nan) for t in days]) / 100.0
    m = np.isfinite(dvl) & np.isfinite(sig["sigma_imp"]) & np.isfinite(sig["sigma_real"])
    c_num = float(np.corrcoef(sig["sigma_imp"][m], dvl[m])[0, 1])
    c_den = float(np.corrcoef(sig["sigma_real"][m], dvl[m])[0, 1])
    ovrp = dvl / sig["sigma_real"] - 1.0
    c_rat = float(np.corrcoef(sig["vrp"][m], ovrp[m])[0, 1])
    log(f"      n={int(m.sum())}   corr(sigma_imp, DVOL) = {c_num:+.3f}   corr(sigma_real, DVOL) = {c_den:+.3f}   "
        f"corr(AMM VRP, option VRP) = {c_rat:+.3f}")
    log("      the two VRP ratios share sigma_real in the denominator, so the ratio correlation overstates how "
        "related the two premia are; the numerator correlation is the honest number.")

    res = dict(run_utc=dt.datetime.now(dt.timezone.utc).isoformat(), capital=CAP, scenario=SC, n_draws=N_DRAWS,
               distinctness=dict(n=int(m.sum()), corr_sigma_imp_vs_dvol=c_num, corr_sigma_real_vs_dvol=c_den,
                                 corr_amm_vrp_vs_option_vrp=c_rat),
               bundle=dict(gate=g_b, final_equity=r_bundle["final_equity"]),
               always_lp=dict(gate=g_a, final_equity=r_always["final_equity"]),
               constant_mix=dict(gate=g_c, final_equity=r_cmix["final_equity"],
                                 fees_total=r_cmix["fees_total"], il_total=r_cmix["il_total"],
                                 n_transitions=r_cmix["n_transitions"]),
               bundle_hodl_final_equity=r_cmix_always["final_equity"],
               bundle_vs_always=dict(excess=ex_ba, sharpe_diff=sd_ba),
               bundle_vs_constant_mix=dict(excess=ex_bc, sharpe_diff=sd_bc),
               placebo=dict(real_net=float(real_net), net_median=float(np.median(nets)),
                            frac_surviving=float(np.median(nets) / real_net),
                            p_value_net=float((nets >= real_net).mean()),
                            real_excess_ann_pct=float(ex_ba["mean_ann_pct"]),
                            placebo_excess_median_ann_pct=float(np.median(exc)),
                            p_value_excess=float((exc >= ex_ba["mean_ann_pct"]).mean()),
                            p_value_sharpe=float((shs >= lp.sharpe(r_bundle["ret"])).mean())))
    (RES / "bundle_diagnostics.json").write_text(json.dumps(res, indent=1, default=float))
    (RES / "bundle_diagnostics.log").write_text("\n".join(out_lines), encoding="utf-8")
    log(f"\nwrote {RES / 'bundle_diagnostics.json'}")


if __name__ == "__main__":
    main()
