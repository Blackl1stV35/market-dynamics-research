#!/usr/bin/env python3
r"""
JIT liquidity -- MODEL-ERROR SELECTION BIAS (verifier pass, 2026-09-10)
======================================================================

The capture-bound audit showed the engine's position sizing is sound (payout <= deposit <= rho,
0 violations, both pools) but that the marked capture is far larger than the pre-swap pool-vs-CEX
basis can explain: median capture / (payout x (|basis| + fee)) = 41.7 on the negative control and
1.09 on the primary, with p99 = 82,657 and 3.68 respectively.

That points at the ONE limitation the brief said to quantify rather than assume small:

    the swap-event log carries only the ACTIVE-RANGE liquidity, never the full tick map, so the
    post-swap price must be predicted as  s_hat = s0 + X(1-f)/L_active  (single active range).
    That approximation is WORST for the largest, multi-tick swaps -- and those are precisely the
    swaps the JIT rule selects, because a bigger predicted price move looks like a bigger profit.

So the selection rule is not just picking profitable swaps, it is preferentially picking swaps
whose profit the model OVERSTATES.  This is selection on model error.  It is not look-ahead (the
error is in the forward model, not in the data), but it is a mechanical positive bias.

THE TEST
    The actual post-swap sqrtP is on disk (`s_post`).  Restrict to swaps where the model's own
    prediction is right -- |s_hat/s_post - 1| < tol -- and re-run the gate.  If the apparent edge
    is real it should survive on the subset the model actually prices correctly; if it is model
    error, it should collapse.

    NOTE ON CAUSALITY: the tol filter uses s_post, which is only known AFTER the swap, so this is
    NOT a tradeable rule.  It is a VALIDITY check on the estimator, and it is reject-direction: it
    can only tell us the headline was too generous.  It is reported as a diagnostic, never as a
    strategy variant.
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


def main() -> None:
    out = {}
    log("=" * 116)
    log("MODEL-ERROR SELECTION BIAS -- does the JIT rule preferentially pick swaps the model misprices?")
    log(f"RUN: {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
    log("=" * 116)

    P = jit.load_pool_candidates(jit.PRIMARY)
    C = P["C"]
    rho = jit.GATE_CAPITAL

    E0 = jit.evaluate_pool(P, rho, "TYPICAL", kappa=0.0)
    Q = E0["Q"]
    relerr = np.abs(Q["s1_hat"] / C["s_post"] - 1.0)
    relerr = np.where(np.isfinite(relerr), relerr, np.inf)
    base = (E0["net_ex"] > 0) & Q["away"] & Q["ok"]
    sel0 = jit.one_per_block(base, E0["net_ex"], E0["block"])
    k0 = np.where(sel0)[0]

    # ---- is the error higher on SELECTED swaps than on the candidate population?
    log("")
    log("[1] IS THE SELECTION CORRELATED WITH MODEL ERROR?")
    log("-" * 116)
    log(f"  single-active-range error |s_hat/s_post - 1|")
    log(f"      ALL {len(relerr):,} candidate swaps : p50={np.percentile(relerr[np.isfinite(relerr)],50):.3e}  "
        f"p90={np.percentile(relerr[np.isfinite(relerr)],90):.3e}  p99={np.percentile(relerr[np.isfinite(relerr)],99):.3e}")
    log(f"      the {k0.size:,} SELECTED swaps      : p50={np.percentile(relerr[k0],50):.3e}  "
        f"p90={np.percentile(relerr[k0],90):.3e}  p99={np.percentile(relerr[k0],99):.3e}")
    # how much of the P&L sits on the mispriced tail?
    net = E0["net_re"][k0]
    for tol in (1e-6, 1e-4, 1e-3):
        bad = relerr[k0] > tol
        log(f"      swaps with error > {tol:.0e}: {100*bad.mean():6.2f}% of selected positions but "
            f"{100*net[bad].sum()/max(net.sum(),1e-9):7.2f}% of the net P&L")
        out[f"share_pnl_error_gt_{tol:.0e}"] = float(net[bad].sum() / max(net.sum(), 1e-9))
    out["relerr_selected_p50_p90_p99"] = [float(np.percentile(relerr[k0], q)) for q in (50, 90, 99)]

    # ---- re-run the gate restricted to swaps the model prices correctly
    log("")
    log("[2] GATE RESTRICTED TO SWAPS THE MODEL ACTUALLY PRICES CORRECTLY")
    log("-" * 116)
    log("  (diagnostic only -- the tol filter uses s_post and is therefore NOT tradeable)")
    rows = {}
    for tol in (np.inf, 1e-3, 1e-4, 1e-6):
        okm = relerr <= tol
        for kappa in (0.0, 0.5):
            E = jit.evaluate_pool(P, rho, "TYPICAL", kappa=kappa)
            sel = jit.one_per_block(base & okm, E["net_ex"], E["block"])
            S = jit.daily_series(E, sel)
            g = jit.gate_of(S, B=2000)
            fl = jit.fluke_check(S, B=1200)
            lbl = f"  tol={'none' if not np.isfinite(tol) else f'{tol:.0e}':>5s} kappa={kappa:.2f}"
            log(jit.fmt_g(g, lbl))
            log(f"        trades={S['n_trades']:>7,}  net ${S['net']:>14,.0f}   "
                f"fluke {'PASS' if fl.get('clears') else 'FAIL'}   "
                f"clears_bar(4+5)={bool(g['clears'] and fl.get('clears', False))}")
            rows[f"tol={tol}|kappa={kappa}"] = dict(
                net=float(S["net"]), n=int(S["n_trades"]),
                **{c: g[c] for c in ("sharpe_point", "sharpe_lo", "sharpe_hi", "pf_point", "pf_lo",
                                     "pf_hi", "clears", "clears_brutal")},
                fluke_clears=bool(fl.get("clears", False)))
            del E, S
    out["gate_by_model_error_tol"] = rows

    log("")
    log("READING")
    log("-" * 116)
    log("  If the kappa=0 'paper setting' PASS -- the single arm of the whole study that cleared -- shrinks")
    log("  sharply as the model-error tolerance tightens, then the apparent JIT edge is substantially an")
    log("  artifact of the single-active-range approximation overstating price impact on exactly the large")
    log("  multi-tick swaps the rule selects, and no amount of cost tuning would recover it.")
    (RES / "jit_model_error_selection_bias.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "jit_model_error_selection_bias.log").write_text("\n".join(_lines), encoding="utf-8")
    log(f"\n[done] -> {RES/'jit_model_error_selection_bias.json'}")


if __name__ == "__main__":
    main()
