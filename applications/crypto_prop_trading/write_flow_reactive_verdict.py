#!/usr/bin/env python
"""Assemble VERDICT.json for the Oracle-Free Flow-Reactive Asymmetric AMM Fee candidate."""
import json
import pathlib

R = pathlib.Path(__file__).resolve().parent / "results_amm_flow_reactive_fee"


def load(n):
    p = R / n
    return json.loads(p.read_text()) if p.exists() else None


prim = load("primary_typical.json")
scen = load("primary_scenarios.json")
allp = load("allpools_typical.json")
opt = load("primary_optimistic_controls.json")
neg = load("negcontrol_typical.json")
caps = {c: load(f"cap_{c}.json") for c in (10000, 250000, 5000000, 50000000)}

P = prim["pools"]["USDC_WETH_030"]["TYPICAL"]
g, fl, c8 = P["gate"], P["fluke"], P["gate8"]
ctl = P["controls"]

bypool = {}
for src in (prim, allp):
    if not src:
        continue
    for k, v in src["pools"].items():
        r = v.get("TYPICAL", {})
        if "gate" not in r:
            continue
        bypool[k] = dict(
            role=r.get("pool"), n_swaps=r["n_swaps"], tier_bp=r["tier_bp"],
            sharpe=r["gate"]["sharpe_point"], sharpe_ci=[r["gate"]["sharpe_lo"], r["gate"]["sharpe_hi"]],
            pf=r["gate"]["pf_point"], pf_ci=[r["gate"]["pf_lo"], r["gate"]["pf_hi"]],
            clears=r["gate"]["clears"], brutal=r["gate"]["clears_brutal_margin"],
            fluke_clears=r["fluke"].get("clears"),
            deal_vwap_bp=r["deal_vwap_fee_bp"], budget_max_ratio=r["budget_audit"]["max_ratio"],
            calibration=r["endogenised_static_fee_over_real_fee"],
            path_corr=r["static_arm_vs_real_path"]["corr_daily_logret"],
            dir_repeat_rate=r["flow_autocorr"]["repeat_rate"],
            dir_lag1_rho=r["flow_autocorr"]["autocorr"]["1"],
            armB_sharpe=r["arms"]["ARM-B Block-Adaptive"]["sharpe"],
            armC_sharpe=r["arms"]["ARM-C Oracle-Based (REFERENCE, not oracle-free)"]["sharpe"])

by_scen = {"TYPICAL": dict(sharpe=g["sharpe_point"], sharpe_ci=[g["sharpe_lo"], g["sharpe_hi"]],
                           pf=g["pf_point"], pf_ci=[g["pf_lo"], g["pf_hi"]], clears=g["clears"],
                           brutal=g["clears_brutal_margin"], gradeable=True)}
if scen:
    for s, v in scen["pools"]["USDC_WETH_030"].items():
        gg = v["gate"]
        by_scen[s] = dict(sharpe=gg["sharpe_point"], sharpe_ci=[gg["sharpe_lo"], gg["sharpe_hi"]],
                          pf=gg["pf_point"], pf_ci=[gg["pf_lo"], gg["pf_hi"]], clears=gg["clears"],
                          brutal=gg["clears_brutal_margin"],
                          gradeable=s not in ("OPTIMISTIC", "ZERO_COST"))

capsweep = {}
for c, v in caps.items():
    if not v:
        continue
    r = v["pools"]["USDC_WETH_030"]["TYPICAL"]
    capsweep[str(c)] = dict(sharpe=r["gate"]["sharpe_point"],
                            sharpe_ci=[r["gate"]["sharpe_lo"], r["gate"]["sharpe_hi"]],
                            pf=r["gate"]["pf_point"], pf_ci=[r["gate"]["pf_lo"], r["gate"]["pf_hi"]],
                            clears=r["gate"]["clears"], brutal=r["gate"]["clears_brutal_margin"],
                            lp_share_of_active_liquidity=r["lp_share_of_active_liquidity_median"])

opt8 = opt["pools"]["USDC_WETH_030"]["OPTIMISTIC"]["gate8"] if opt else None
neg8 = neg["pools"]["USDC_USDT_001"]["TYPICAL"].get("gate8") if neg else None

V = {
 "candidate": "Oracle-Free Flow-Reactive Asymmetric AMM Fee (Deal/Block-Adaptive)",
 "angle": "Uniswap v4 hooks / dynamic-fee AMM mechanics",
 "paper": ("Lebedeva, Umnov, Yanovich, Melnikov, Ovchinnikov, 'Dynamic Fee for Reducing Impermanent "
           "Loss in Decentralized Exchanges', arXiv:2506.03001 (Jun 2025) -- Deal-Adaptive, "
           "Block-Adaptive and Oracle-Based schemes"),
 "script": "applications/crypto_prop_trading/paper_candidate_amm_flow_reactive_asymmetric_fee.py",
 "run_utc": prim["run_utc"],
 "graded_arm": "ARM A Deal-Adaptive, budget-enforced, USDC/WETH 0.30%, TYPICAL costs, $250,000 LP",
 "data_span": "2021-05-05 .. 2026-09-08 (6 calendar years, real Uniswap v3 swap tapes + real Binance 1m reference)",

 "headline_gate": dict(sharpe_point=g["sharpe_point"], sharpe_lo=g["sharpe_lo"], sharpe_hi=g["sharpe_hi"],
                       pf_point=g["pf_point"], pf_lo=g["pf_lo"], pf_hi=g["pf_hi"], n=g["n"],
                       clears=g["clears"], brutal=g["clears_brutal_margin"]),
 "headline_fluke": dict(sharpe_point=fl["sharpe_point"], sharpe_lo=fl["sharpe_lo"], sharpe_hi=fl["sharpe_hi"],
                        pf_point=fl["pf_point"], pf_lo=fl["pf_lo"], pf_hi=fl["pf_hi"],
                        excluded_year=fl["excluded_year"], clears=fl["clears"]),
 "by_year": P["by_year"],
 "by_scenario_primary": by_scen,
 "by_pool_TYPICAL": bypool,
 "capital_sweep_primary_TYPICAL": capsweep,

 "clears_bar": False,
 "clears_bar_reason": ("Gate 4 fails outright on the graded arm: Sharpe CI [%.2f, %.2f] straddles 0 on "
                       "the low side and PF CI [%.3f, %.3f] straddles 1.0.  Gate 5 (drop the best year, "
                       "2026) fails harder.  The candidate fails in ALL SEVEN pools and at ALL FOUR "
                       "capital tiers under the graded TYPICAL scenario."
                       % (g["sharpe_lo"], g["sharpe_hi"], g["pf_lo"], g["pf_hi"])),
 "brutal_margin_passed": False,
 "is_capital_deployable_position": True,
 "capacity_250k_cleared": False,
 "clears_brutal_bar": False,

 "gate8_placebo": {
   "design": ("DIRECTION-SHUFFLE: the fee state machine is driven by a random permutation of the real "
              "swap-direction sequence (marginal direction mix preserved exactly, serial correlation "
              "destroyed) while the fee APPLIED to each swap is still keyed to that swap's real "
              "direction.  Plus a sign-flipped arm, a fair-coin random-walk fee, a budget-off arm and "
              "a flat-fee sweep."),
   "headline_net_usd": c8["headline_net"],
   "shuffle_placebo_mean_net_usd": c8["placebo_shuffle_mean_net"],
   "shuffle_placebo_nets_usd": c8["placebo_shuffle_nets"],
   "signflip_net_usd": c8["signflip_net"],
   "randomwalk_net_usd": c8["randomwalk_net"],
   "value_added_by_the_real_signal_usd": c8["signal_value_usd"],
   "verdict": c8["verdict"],
   "optimistic_scenario_same_test": opt8,
   "artefact_fraction_statement": ("MORE THAN 100% of any positive number this construction can "
                                   "produce is a mechanical fee-dispersion artefact.  In the graded "
                                   "TYPICAL scenario the real signal returns -$596 while its own "
                                   "no-information placebo returns +$4,292.  In the (non-gradeable) "
                                   "OPTIMISTIC scenario, where the candidate DOES clear gates 4/5/7 "
                                   "with Sharpe +3.93 [+2.84,+5.24] and PF 2.085 [1.756,2.512], the "
                                   "placebo returns +$7,394 against the real signal's +$2,338 -- so "
                                   "that pass is 316% artefact and is withheld.")},

 "mechanism_explanation": {
   "why_dispersion_pays_without_signal": (
       "LP fee income is convex in the fee rate once the arbitrageur's response is endogenised, so a "
       "MEAN-PRESERVING SPREAD of the fee across the two directions is worth money by Jensen alone, "
       "with no information whatever.  This is why the fair-coin random walk (+$735) and the shuffled "
       "signal (+$4,292) both make money: the shuffle inherits the real 53/47 direction mix, so its "
       "fee state drifts to the [F/3, 3F] clips and disperses more than the fair coin does."),
   "why_the_paper_s_sign_loses": (
       "Under the budget the realised volume-weighted fee is pinned at F, so LP fee income is F x "
       "total volume x LP share.  Raising the fee on the side that JUST traded, when direction is "
       "82.7% autocorrelated, puts the high fee on the side that carries nearly all the next volume; "
       "the governor then rescales the whole schedule down, and the rare side receives a deep "
       "discount on very little volume.  The sign-flipped arm (+$4,420) and the shuffle (+$4,292) are "
       "statistically indistinguishable, so the flip is not a discovery -- it is the same artefact "
       "with the harmful conditioning removed."),
   "why_the_IL_channel_is_empty": (
       "In a constant-capital markout accounting the inventory term telescopes: both arms' pool "
       "prices are pinned inside the arbitrage band around the SAME external price, so V(s) differs "
       "only at second order in the band width and the cumulative inventory difference over 1,950 "
       "days is -$1.3 on a $250,000 position.  The paper's impermanent-loss-reduction claim therefore "
       "cannot produce a P&L stream here; 99.8% of the difference series is fee income."),
   "premise_is_real_but_wrong_signed": (
       "Direction autocorrelation, the paper's economic premise, is overwhelmingly present in the real "
       "tapes (repeat rate 55%-90%, lag-1 rho +0.10 to +0.79, z = 136 to 645).  It is the pools with "
       "the STRONGEST autocorrelation (WBTC/WETH 89.6%, WBTC/USDC 86.5%) that lose the most, which is "
       "the opposite of the paper's prediction.")},

 "bug_class_checks": {
   "a_off_by_one_lookahead": (
       "The graded arm charges the pre-swap state.  Running the deliberate off-by-one (post-swap "
       "state) moves the number materially in BOTH sign conventions: paper sign -$596 -> -$709 "
       "(19% worse), flipped sign +$4,420 -> +$4,537 (better, as look-ahead must be where the "
       "conditioning has value).  A causal/look-ahead pair that differ prove the graded arm really "
       "uses only swaps 1..i-1.  The brief's expectation that look-ahead be BETTER holds only in the "
       "sign convention where the signal has positive value; under the paper's own sign the signal's "
       "realised value is negative, so look-ahead correctly amplifies the loss."),
   "b_update_sign": ("Sign-flip run: +$4,420 vs the paper's -$596.  Flipping the sign is not merely "
                     "'equally good', it is better -- and it is indistinguishable from the "
                     "no-information shuffle (+$4,292), so the conclusion is noise plus artefact, "
                     "not a tradeable inverted rule."),
   "c_budget_enforcement": (
       "FOUND AND FIXED A REAL BUG.  The first implementation rescaled by tier/VWAP_APPLIED, a "
       "proportional controller whose fixed point is sqrt(mean(f_raw)*tier), not tier: the measured "
       "realised VWAP was 41.9bp against a 30bp budget (ratio 1.49) and the headline was +$6,568 / "
       "Sharpe +10.05, i.e. the same fee-LEVEL artefact that killed the inventory/oracle candidate.  "
       "Rescaling instead against the trailing VWAP of the RAW SCHEDULE fixes the fixed point.  "
       "Audited realised VWAP per calendar year: primary pool 29.84-30.07bp against a 30.00bp budget, "
       "worst-year ratio 1.0022.  Residual over-charge in the thinner pools reaches 1.0087 "
       "(WBTC/WETH) and 1.0222 (USDC/USDT) -- disclosed, and it biases the candidate FAVOURABLY, "
       "which it still loses through."),
   "d_cost_gas_sign_and_units": (
       "Gas is monotone in the cost scenario ($9.47 / $16.46 / $22.69 mean per-swap USD for "
       "OPTIMISTIC / TYPICAL / PESSIMISTIC).  Headline Sharpe is monotone decreasing in cost "
       "(ZERO_COST +3.82, OPTIMISTIC +3.93, TYPICAL -0.76, PESSIMISTIC -5.34).  fee0/fee1 convention "
       "re-asserted on 200k real swaps: token0-in lowers sqrtPriceX96 in 99.976% of swaps, token1-in "
       "raises it in 99.996%, and the single-tick CPMM update reproduces the next sqrtPriceX96 to a "
       "median relative error of 0.0 (p99 8.1e-06).  The arbitrage band closed form matches brute "
       "force to 5.1e-07 and widens with both the CEX cost and the pool fee."),
   "e_fluke_window": ("Dropping the best calendar year (2026, the only positive one at +$302) leaves "
                      "Sharpe -1.27 [-1.93,-0.41] and PF 0.749 [0.631,0.923] -- fails harder, not "
                      "less."),
   "f_placebo": "See gate8_placebo above.",
   "g_state_machine_unit_tests": (
       "1,000 consecutive same-direction swaps drive the state exactly to the [F/3, 3F] clips; 1,000 "
       "alternating swaps return it exactly to F (no drift by construction); the budget governor "
       "returns 1.0 below the tier and tier/VWAP above it."),
   "h_counterfactual_calibration": (
       "The endogenised static arm reproduces 84.6% of the pool's true historical LP fee income and "
       "tracks the real pool path with median |log gap| 7.5e-04 and daily-log-return correlation "
       "0.9915 on the primary.  The pegged-pair negative control is NOT well calibrated (fee ratio "
       "0.455, path correlation -0.036), the same limitation the inventory/oracle candidate "
       "disclosed, so its null is not independent evidence.")},

 "arm_results_primary_TYPICAL": {
   "ARM_A_deal_adaptive_GRADED": dict(sharpe=g["sharpe_point"], pf=g["pf_point"], net_usd=c8["headline_net"]),
   "ARM_B_block_adaptive": P["arms"]["ARM-B Block-Adaptive"],
   "ARM_C_oracle_reference_NOT_ORACLE_FREE": P["arms"]["ARM-C Oracle-Based (REFERENCE, not oracle-free)"],
   "ARM_A0_mechanism_only_hook_costs_off_DIAGNOSTIC": P["arms"]["ARM-A0 mechanism only (hook costs off)"],
   "hook_cost_usd_over_the_window": P["hook_cost_usd"],
   "note": ("ARM C, the paper's own Oracle-Based UPPER BOUND, is the WORST arm in every 30bp pool "
            "(primary Sharpe -4.07, PF 0.245).  Under a hard average-fee budget, perfect knowledge of "
            "which side is toxic does not help: charging 1.5F toxic forces a 0.5F discount on the "
            "benign side, which is where the reliable revenue is.")},

 "controls_primary_TYPICAL": ctl,
 "negative_control_gate8": neg8,

 "external_validity_limits": [
   "Setting the fee requires BEING the pool / Uniswap v4 hook operator; a newly deployed v4 pool would "
   "not inherit the historical flow this backtest replays, and any fee uplift accrues pro-rata to ALL "
   "LPs in the pool, not to the operator alone.",
   "The counterfactual is a single-tick CPMM using the real active liquidity; it reproduces real "
   "post-swap prices to a median relative error of 0.0 but ignores tick-crossing liquidity changes on "
   "very large trades.",
   "Uninformed flow is replayed at historical size (times the scenario haircut) rather than modelled "
   "as elastic.  The elasticity controls were run and they make the candidate look BETTER, but their "
   "own placebo is better still (E1 eps=1.0 +$89,610 vs its shuffle +$166,492), so they change "
   "nothing.",
   "The pegged-pair negative control's counterfactual is poorly calibrated, so its clean null is not "
   "independent confirmation.",
   "The measured real fee elasticity of flow across the two USDC/WETH tiers is ~1.2 (the 5bp pool did "
   "8.96x the volume of the 30bp pool for a 6x lower fee) while the pre-registered endogenisation "
   "implies ~0.01 for arbitrage flow -- inherited from the inventory/oracle candidate and disclosed "
   "again here.  It biases the candidate favourably; it still fails."],

 "relationship_to_candidate_1": (
   "The two candidates share ~80% of the engine by design and were built to be cross-identifying.  "
   "Candidate 1 (Baggiani et al., inventory/oracle-conditioned) mechanically cleared gates 4/5/7 and "
   "was rejected because ~98% of its edge was a fee-LEVEL artefact.  This candidate carries the "
   "paper's own volume-weighted-average-fee budget, which DOES remove that failure mode -- the "
   "budget-off arm here reproduces it exactly (+$66,090, realised VWAP 52.8bp) and the budget-on arm "
   "collapses to -$596.  The cross-identification is therefore conclusive in the negative direction: "
   "NEITHER oracle latency NOR toxic-flow clustering is a monetisable driver of LP dynamic-fee P&L "
   "once the fee LEVEL is held fixed.  Fee level was the only lever in either paper, and it is not a "
   "trading edge -- it is a pool-parameter choice that Uniswap already offers as discrete tiers, and "
   "the real cross-tier data show the cheaper tier earns MORE total fee income."),
}
(R / "VERDICT.json").write_text(json.dumps(V, indent=1, default=str))
print(json.dumps({k: V[k] for k in ("clears_bar", "brutal_margin_passed",
                                    "is_capital_deployable_position", "capacity_250k_cleared",
                                    "clears_brutal_bar")}, indent=1))
print("wrote", R / "VERDICT.json")
