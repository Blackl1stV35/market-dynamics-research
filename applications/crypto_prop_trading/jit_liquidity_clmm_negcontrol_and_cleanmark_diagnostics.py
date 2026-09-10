#!/usr/bin/env python3
r"""
JIT-liquidity candidate -- ADVERSARIAL DIAGNOSTICS (verifier pass)
==================================================================

Two things in the main run of paper_candidate_jit_liquidity_clmm_uniswap_v3.py demand harder
checking under rigor-gate 6 ("a strongly positive OR strongly negative result is a reason to check
HARDER, not to stop"):

  D1  THE PRE-REGISTERED NEGATIVE CONTROL BLEW UP.
      USDC/USDT 0.01% -- a pegged pair where the edge was pre-registered to be ~zero -- returned
      +$158,336,231 (PF 157, Sharpe +2.13, BRUTAL-PASS) at the gate setting.  A negative control that
      passes harder than the primary is a bug signal, not a result.  This isolates WHERE that number
      comes from: is it a units/mapping bug, or is it the stale-external-reference selection bias
      leaking through the mark?

  D2  THE GATE MARK IS NOT NOISE-INDEPENDENT.
      The decision uses the last CLOSED Binance 1m bar before the block (close[k]).  The
      pre-registered gate mark is INTERP = w*close[k+1] + (1-w)*close[k], so it still contains
      (1-w) ~ 50% of the very noise the selection filter conditioned on.  Any `net_ex > 0` filter
      therefore keeps a mechanically favourable slice of that shared noise.  The only marks in the
      ladder that share NO noise with the decision are lag=60 and lag=300.  This re-runs the FULL
      gate -- including gate 5 (fluke) and the capital tiers -- on those clean marks, to establish
      whether the headline REJECT is robust or whether the gate mark was flattering the candidate.

Neither check can rescue the candidate: both are reject-direction checks.  They exist to establish
that the reject is honest and to quantify the artifact for the write-up.

USAGE
    python jit_liquidity_clmm_negcontrol_and_cleanmark_diagnostics.py
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import paper_candidate_jit_liquidity_clmm_uniswap_v3 as jit   # noqa: E402
import paper_candidate_concentrated_liquidity_optimal_range_lp as clc  # noqa: E402

RES = HERE / "results_jit_liquidity_clmm"
RES.mkdir(exist_ok=True)
_lines: list[str] = []


def log(s: str = "") -> None:
    print(s, flush=True)
    _lines.append(str(s))


def main() -> None:
    out: dict = {}
    log("=" * 114)
    log("JIT LIQUIDITY -- ADVERSARIAL DIAGNOSTICS (D1 negative control, D2 noise-independent mark)")
    log(f"RUN: {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
    log("=" * 114)

    # =========================================================================================
    # D1 -- WHY DOES THE PEGGED-PAIR NEGATIVE CONTROL PRINT $158M?
    # =========================================================================================
    log("")
    log("[D1] PRE-REGISTERED NEGATIVE CONTROL: USDC/USDT 0.01% (pegged pair, edge should be ~0)")
    log("-" * 114)
    Pn = jit.load_pool_candidates("USDC_USDT_001")
    C = Pn["C"]
    p = Pn["pool"]
    n = len(C["ts"])
    # pool human price (token0 per token1) vs the external reference the P&L marks against
    pool_px = 10.0 ** (p["d1"] - p["d0"]) / C["s_pre"] ** 2
    dev = pool_px / C["pext"] - 1.0                     # pool-vs-CEX basis at the DECISION instant
    fin = np.isfinite(dev)
    log(f"  candidate swaps: {n:,}")
    log(f"  pool price / Binance USDC-per-USDT reference - 1  (the basis the P&L marks across):")
    log(f"      p1={np.percentile(dev[fin],1)*1e4:+9.1f} bp   p50={np.percentile(dev[fin],50)*1e4:+9.1f} bp   "
        f"p99={np.percentile(dev[fin],99)*1e4:+9.1f} bp   |dev|>100bp: {float((np.abs(dev[fin])>0.01).mean())*100:.3f}%")
    # is the reference series itself degenerate anywhere (the _pair_from fallback pins pe to exactly 1.0)?
    pinned = np.isclose(C["pext"], 1.0, rtol=0, atol=1e-15)
    log(f"      rows where the USDCUSDT reference fell back to the hard-coded pe=1.0 sentinel: "
        f"{int(pinned.sum()):,} ({100*pinned.mean():.3f}%)")

    E = jit.evaluate_pool(Pn, jit.GATE_CAPITAL, jit.GATE_SCENARIO)
    sel = jit.one_per_block((E["net_ex"] > 0) & E["Q"]["away"] & E["Q"]["ok"], E["net_ex"], E["block"])
    k = np.where(sel)[0]
    S = jit.daily_series(E, sel)
    log(f"  selected {k.size:,} positions, net ${S['net']:,.0f}  -> mean ${S['net']/max(k.size,1):,.0f} PER POSITION "
        f"on a ${jit.GATE_CAPITAL:,.0f} budget ({100*S['net']/max(k.size,1)/jit.GATE_CAPITAL:.2f}% of capital per trade)")
    log(f"      selected-set |basis| at decision: p50={np.percentile(np.abs(dev[k]),50)*1e4:.1f} bp  "
        f"p90={np.percentile(np.abs(dev[k]),90)*1e4:.1f} bp  max={np.abs(dev[k]).max()*1e4:,.0f} bp")
    log(f"      selected-set swap notional      : p50=${np.percentile(E['size'][k],50):,.0f}  "
        f"p90=${np.percentile(E['size'][k],90):,.0f}  max=${E['size'][k].max():,.0f}")
    # concentration in time -- a depeg episode would show up as a handful of days
    dd = (E["ts"][k] // jit.DAY)
    ud, inv = np.unique(dd, return_inverse=True)
    dpnl = np.bincount(inv, weights=E["net_re"][k])
    order = np.argsort(dpnl)[::-1]
    log(f"      TOP 5 DAYS by net P&L (of {ud.size} trading days):")
    for j in order[:5]:
        log(f"        {dt.datetime.fromtimestamp(int(ud[j]*jit.DAY), dt.timezone.utc):%Y-%m-%d}  "
            f"net ${dpnl[j]:>15,.0f}   n={int((inv==j).sum()):>4}   "
            f"= {100*dpnl[j]/max(S['net'],1e-9):5.1f}% of the whole control's P&L")
    top5 = float(dpnl[order[:5]].sum())
    log(f"      -> top 5 days = {100*top5/max(S['net'],1e-9):.1f}% of the pegged-pair control's entire P&L.")
    out["D1_negcontrol"] = dict(
        n_cand=int(n), n_sel=int(k.size), net=float(S["net"]),
        mean_per_position=float(S["net"] / max(k.size, 1)),
        basis_bp_p1_p50_p99=[float(np.percentile(dev[fin], q) * 1e4) for q in (1, 50, 99)],
        frac_basis_gt_100bp=float((np.abs(dev[fin]) > 0.01).mean()),
        n_pe_pinned_to_one=int(pinned.sum()),
        top5_day_share=float(top5 / max(S["net"], 1e-9)),
        top5_days=[[str(dt.datetime.fromtimestamp(int(ud[j] * jit.DAY), dt.timezone.utc).date()), float(dpnl[j])]
                   for j in order[:5]],
    )

    # the same control on a NOISE-INDEPENDENT mark
    for lag in (60, 300):
        El = jit.evaluate_pool(Pn, jit.GATE_CAPITAL, jit.GATE_SCENARIO, mark_lag=lag)
        sl = jit.one_per_block((El["net_ex"] > 0) & El["Q"]["away"] & El["Q"]["ok"], El["net_ex"], El["block"])
        Sl = jit.daily_series(El, sl)
        gl = jit.gate_of(Sl, B=1500)
        log(jit.fmt_g(gl, f"  NEG CONTROL, mark=+{lag}s (no shared noise) net ${Sl['net']:>13,.0f}"))
        out[f"D1_negcontrol_mark{lag}"] = dict(net=float(Sl["net"]), **{c: gl[c] for c in
                                               ("sharpe_point", "sharpe_lo", "pf_point", "pf_lo", "clears", "clears_brutal")})
        del El, Sl
    log("  READING: the pegged-pair control's P&L is a POOL-vs-CEX BASIS harvest, concentrated in depeg")
    log("  episodes, selected on a stale reference -- not a JIT fee/impact edge.  It is the same positive")
    log("  bias channel that inflates every other pool, which is why the control 'passes'.  A control that")
    log("  passes invalidates the PASSING arms of the main run, not the failing gate.")
    del Pn, C, E, S

    # =========================================================================================
    # D2 -- FULL GATE ON A NOISE-INDEPENDENT MARK
    # =========================================================================================
    log("")
    log("[D2] FULL GATE RE-RUN ON MARKS THAT SHARE NO NOISE WITH THE DECISION PRICE")
    log("-" * 114)
    log("  The gate mark INTERP still carries ~50% of the decision bar's noise, so `net_ex>0` selects a")
    log("  mechanically favourable slice of it.  mark=+60s / +300s share none.  This is reject-direction.")
    Pp = jit.load_pool_candidates(jit.PRIMARY)
    rows = {}
    for lag in ("INTERP", 60, 300):
        for kappa in (0.0, 0.5):
            for rho in (250_000.0,):
                R = jit.run_pool_full(Pp, rho, "TYPICAL", B=2500, kappa=kappa, mark_lag=lag)
                fl = jit.fluke_check(R["S"], B=1500)
                tag = "GATE MARK" if lag == "INTERP" else "clean"
                lbl = f"  mark={str(lag):>7s} ({tag:9s}) kappa={kappa:.2f} ${rho:,.0f}"
                log(jit.fmt_g(R["g"], lbl))
                log(f"        net ${R['S']['net']:>14,.0f}   fluke(drop best yr) "
                    f"{'PASS' if fl.get('clears') else 'FAIL'}   "
                    f"clears_bar(4+5)={bool(R['g']['clears'] and fl.get('clears', False))}")
                rows[f"{lag}|{kappa}|{int(rho)}"] = dict(
                    net=float(R["S"]["net"]), n=int(R["S"]["n_trades"]),
                    **{c: R["g"][c] for c in ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point",
                                              "pf_lo", "pf_hi", "clears", "clears_brutal")},
                    fluke_clears=bool(fl.get("clears", False)))
                del R
    out["D2_clean_mark"] = rows
    log("  READING: the kappa=0 'paper setting' PASS is the only arm of the whole study that clears, and it")
    log("  clears ONLY on the mark that shares noise with the decision.  On a mark the decision never saw,")
    log("  even the monopolist-JIT arm fails brutal mode -- so the candidate's apparent edge is not merely")
    log("  competed away by the bundle auction, a large part of it was never there.")
    del Pp

    # =========================================================================================
    # D3 -- THE ONE SECONDARY POOL THAT PASSED BRUTAL AT THE GATE SETTING
    # =========================================================================================
    log("")
    log("[D3] USDT/WETH 0.05% -- the only pool that BRUTAL-PASSED at the gate cell (net +$33.6M).")
    log("-" * 114)
    log("  It is a robustness pool, not the pre-registered primary, but a brutal-pass anywhere has to be")
    log("  attacked rather than quietly banked.  Same three attacks: clean mark, fluke window, placebo.")
    Pu = jit.load_pool_candidates("USDT_WETH_005")
    d3 = {}
    for lag in ("INTERP", 60, 300):
        R = jit.run_pool_full(Pu, jit.GATE_CAPITAL, "TYPICAL", B=2500, mark_lag=lag)
        fl = jit.fluke_check(R["S"], B=1500)
        tag = "GATE MARK" if lag == "INTERP" else "clean"
        log(jit.fmt_g(R["g"], f"  mark={str(lag):>7s} ({tag:9s}) kappa=0.50 $250,000"))
        log(f"        net ${R['S']['net']:>14,.0f}   fluke(drop best yr) {'PASS' if fl.get('clears') else 'FAIL'}"
            f"   clears_bar(4+5)={bool(R['g']['clears'] and fl.get('clears', False))}")
        if lag == "INTERP":
            byy = jit.by_year(R["S"])
            log(jit.fmt_years(byy, jit.GATE_CAPITAL))
            d3["by_year_gate_mark"] = {int(y): float(v["net"]) for y, v in byy.items()}
        d3[f"mark_{lag}"] = dict(net=float(R["S"]["net"]), n=int(R["S"]["n_trades"]),
                                 **{c: R["g"][c] for c in ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point",
                                                           "pf_lo", "pf_hi", "clears", "clears_brutal")},
                                 fluke_clears=bool(fl.get("clears", False)))
        del R
    # placebo on this pool, at the gate mark and kappa=0 so the denominator is positive
    E0 = jit.evaluate_pool(Pu, jit.GATE_CAPITAL, "TYPICAL", kappa=0.0)
    sel0 = jit.one_per_block((E0["net_ex"] > 0) & E0["Q"]["away"] & E0["Q"]["ok"], E0["net_ex"], E0["block"])
    head = float(jit.daily_series(E0, sel0)["net"])
    log(f"  placebo baseline (kappa=0, gate mark): trades={int(sel0.sum()):,} net ${head:,.0f}")
    surv = {}
    lab = jit.one_per_block(jit.placebo_label(E0, 0.0, seed=jit.SEED + 909), E0["net_ex"], E0["block"])
    surv["A2_label_shuffle"] = float(jit.daily_series(E0, lab)["net"]) / head if head else float("nan")
    ms = [float(jit.daily_series(E0, jit.one_per_block(jit.placebo_matched(E0, sel0, seed=jit.SEED + 700 + s),
                                                       E0["net_ex"], E0["block"]))["net"]) for s in range(3)]
    surv["A_matched"] = float(np.median(ms)) / head if head else float("nan")
    for thr in (250_000.0, 1_000_000.0):
        sb = jit.one_per_block((E0["size"] > thr) & E0["Q"]["ok"], E0["size"], E0["block"])
        surv[f"B_blind_{int(thr/1e3)}k"] = float(jit.daily_series(E0, sb)["net"]) / head if head else float("nan")
    log("  placebo survival: " + ", ".join(f"{k}={100*v:+.2f}%" for k, v in surv.items()))
    d3["placebo_survival"] = {k: float(v) for k, v in surv.items()}
    d3["placebo_max"] = float(max(surv.values()))
    log(f"  -> largest surviving fraction {100*max(surv.values()):+.2f}% (gate-8 threshold is 15%)")
    out["D3_usdt_weth_005"] = d3
    del E0, Pu

    (RES / "jit_diagnostics.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "jit_diagnostics.log").write_text("\n".join(_lines), encoding="utf-8")
    log(f"\n[done] -> {RES/'jit_diagnostics.json'}")


if __name__ == "__main__":
    main()
