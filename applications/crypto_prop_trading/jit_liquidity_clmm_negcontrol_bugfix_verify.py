#!/usr/bin/env python3
r"""
JIT liquidity -- VERIFY THE NEGATIVE-CONTROL BUGFIX (verifier pass, 2026-09-10)
==============================================================================

The pre-registered NEGATIVE CONTROL (USDC/USDT 0.01%, a pegged pair whose edge should be ~zero)
returned +$158,336,231 / PF 157 / BRUTAL-PASS -- i.e. it passed harder than the primary.  D1 traced
that to a hard-coded `pe = 1.0` sentinel in the USDC_PER_USDT external-reference mapping: on 18.34%
of that pool's rows there was no usable Binance USDCUSDT quote and the code substituted the constant
1.0, so the strategy harvested a pool-vs-constant basis that does not exist.

Two edits were made to paper_candidate_jit_liquidity_clmm_uniswap_v3.py:
  * _pair_from()            : missing/out-of-range USDCUSDT -> NaN (row dropped), never 1.0
  * load_pool_candidates() : drop candidate rows whose DECISION-time pext is the 1.0 sentinel

This script checks BOTH directions of that fix:
  V1  the negative control now behaves like a control
  V2  the PRIMARY pool's gate numbers are bit-identical to the pre-fix run (the sentinel branch only
      ever fired for USDC_PER_USDT, so the headline REJECT must be completely unaffected)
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

RES = HERE / "results_jit_liquidity_clmm"
_lines: list[str] = []


def log(s: str = "") -> None:
    print(s, flush=True)
    _lines.append(str(s))


# the pre-fix numbers, copied from results_jit_liquidity_clmm/jit_liquidity_run.log
PREFIX_PRIMARY = dict(net=-1_348_785.0, n_trades=395_133, sharpe_point=-0.07, pf_point=0.908)
PREFIX_CONTROL = dict(net=158_336_231.0, n_trades=4_222, sharpe_point=2.13, pf_point=157.115)


def main() -> None:
    out = {}
    log("=" * 114)
    log("VERIFY THE NEGATIVE-CONTROL BUGFIX  (pe = 1.0 sentinel -> NaN)")
    log(f"RUN: {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
    log("=" * 114)

    # ---------------------------------------------------------------- V1: the control, post-fix
    log("")
    log("[V1] NEGATIVE CONTROL USDC/USDT 0.01% AFTER THE FIX")
    log("-" * 114)
    Pn = jit.load_pool_candidates("USDC_USDT_001")
    d = Pn["diag"]
    log(f"  candidates now {d['n_candidates']:,} (pre-fix 369,383); usable rows {d['n_usable']:,}")
    R = jit.run_pool_full(Pn, jit.GATE_CAPITAL, "TYPICAL", B=2500)
    fl = jit.fluke_check(R["S"], B=1500)
    log(jit.fmt_g(R["g"], "  gate cell (TYPICAL, $250k, kappa=0.50)"))
    log(f"        net ${R['S']['net']:>14,.0f}  ({R['S']['n_trades']:,} positions, "
        f"mean ${R['S']['net']/max(R['S']['n_trades'],1):,.0f} = "
        f"{100*R['S']['net']/max(R['S']['n_trades'],1)/jit.GATE_CAPITAL:.3f}% of budget per trade)")
    log(f"        fluke(drop best yr) {'PASS' if fl.get('clears') else 'FAIL'}   "
        f"clears_bar(4+5)={bool(R['g']['clears'] and fl.get('clears', False))}")
    log(f"  PRE-FIX was: net ${PREFIX_CONTROL['net']:,.0f}, {PREFIX_CONTROL['n_trades']:,} positions, "
        f"Sharpe {PREFIX_CONTROL['sharpe_point']:+.2f}, PF {PREFIX_CONTROL['pf_point']:.2f}, BRUTAL-PASS")
    killed = 1.0 - R["S"]["net"] / PREFIX_CONTROL["net"]
    log(f"  -> the fix removes {100*killed:.2f}% of the control's fictitious P&L.")
    out["V1_control_postfix"] = dict(net=float(R["S"]["net"]), n=int(R["S"]["n_trades"]),
                                     **{c: R["g"][c] for c in ("sharpe_point", "sharpe_lo", "sharpe_hi",
                                                               "pf_point", "pf_lo", "pf_hi", "clears", "clears_brutal")},
                                     fluke_clears=bool(fl.get("clears", False)),
                                     frac_of_prefix_removed=float(killed))
    del Pn, R

    # ---------------------------------------------------------------- V2: primary must be untouched
    log("")
    log("[V2] PRIMARY POOL USDC/WETH 0.05% -- MUST BE BIT-IDENTICAL (the sentinel never fired here)")
    log("-" * 114)
    Pp = jit.load_pool_candidates(jit.PRIMARY)
    Rp = jit.run_pool_full(Pp, jit.GATE_CAPITAL, "TYPICAL", B=jit.BOOT_B)
    log(jit.fmt_g(Rp["g"], "  gate cell (TYPICAL, $250k, kappa=0.50)"))
    log(f"        net ${Rp['S']['net']:>14,.0f}   trades={Rp['S']['n_trades']:,}")
    same = (abs(Rp["S"]["net"] - PREFIX_PRIMARY["net"]) < 0.5
            and Rp["S"]["n_trades"] == PREFIX_PRIMARY["n_trades"]
            and abs(Rp["g"]["pf_point"] - PREFIX_PRIMARY["pf_point"]) < 5e-4)
    log(f"  PRE-FIX was: net ${PREFIX_PRIMARY['net']:,.0f}, {PREFIX_PRIMARY['n_trades']:,} trades, "
        f"PF {PREFIX_PRIMARY['pf_point']:.3f}")
    log(f"  -> headline REJECT unchanged by the bugfix: {same}")
    out["V2_primary_unchanged"] = dict(net=float(Rp["S"]["net"]), n=int(Rp["S"]["n_trades"]),
                                       pf_point=float(Rp["g"]["pf_point"]),
                                       sharpe_point=float(Rp["g"]["sharpe_point"]), identical=bool(same))
    assert same, "the bugfix must not touch the primary pool"

    (RES / "jit_negcontrol_bugfix_verify.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "jit_negcontrol_bugfix_verify.log").write_text("\n".join(_lines), encoding="utf-8")
    log(f"\n[done] -> {RES/'jit_negcontrol_bugfix_verify.json'}")


if __name__ == "__main__":
    main()
