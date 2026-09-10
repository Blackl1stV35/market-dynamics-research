#!/usr/bin/env python3
r"""
JIT liquidity -- TIGHT CAPTURE-BOUND AUDIT (verifier pass, 2026-09-10)
=====================================================================

After the pe=1.0 sentinel fix, the PRE-REGISTERED NEGATIVE CONTROL (USDC/USDT 0.01%) still prints
+$149,284,679 over 1,974 positions = $75,625 per position on a $250,000 budget -- 30.25% of the
whole capital budget captured inside ONE block, on a PEGGED PAIR.  That is arithmetically impossible
for a real LP position, so there must be a second defect.

THE ECONOMIC IDENTITY A JIT LP MUST OBEY
    The position deposits rho USD split across the range [sl, sh) at price s0:
        deposit_token0 = Lown * (1/s0 - 1/sh)      deposit_token1 = Lown * (s0 - sl)
    During the swap it can only ever PAY OUT the leg it holds, and never more than it deposited:
        payout <= deposit  (of the relevant leg)
    so the USD it puts at risk in the block is bounded by rho, and its capture is bounded by
        |capture| <= payout_usd * (|pool-vs-external basis| + fee tier)   <=   rho * (|basis| + f)

This script measures, on real rows, for BOTH the negative control and the primary pool:
    A1  payout_usd / deposit_usd            (must be <= 1)
    A2  payout_usd / rho                    (must be <= 1: the block-risk bound)
    A3  capture / (payout_usd * (|basis|+f))(must be <= ~1: the tight capture bound)
and reports where the engine violates them.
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


def audit(key: str, rho: float = 250_000.0) -> dict:
    log("")
    log(f"[{key}]  rho=${rho:,.0f}")
    log("-" * 110)
    P = jit.load_pool_candidates(key)
    p = P["pool"]; C = P["C"]
    d0, d1 = p["d0"], p["d1"]; f = p["fee_ppm"] / 1e6
    P0, P1 = 10.0 ** d0, 10.0 ** d1
    Q = jit.jit_position(C, p, rho, 0)
    E = jit.evaluate_pool(P, rho, "TYPICAL")
    sel = jit.one_per_block((E["net_ex"] > 0) & Q["away"] & Q["ok"], E["net_ex"], E["block"])
    k = np.where(sel)[0]
    log(f"  selected positions: {k.size:,}")

    s0 = C["s_pre"][k]; pe = C["pext"][k]; u0 = C["u0"][k]
    Lown = Q["Lown"][k]; s1p = Q["s1p"][k]; in1 = Q["in1"][k]
    sl_ = 1.0001 ** (Q["lo"][k] / 2.0); sh_ = 1.0001 ** (Q["hi"][k] / 2.0)

    # deposited legs (USD) -- by construction these must sum to rho
    dep0 = Lown * (1.0 / s0 - 1.0 / sh_) / P0 * u0
    dep1 = Lown * (s0 - sl_) / P1 * pe * u0
    dep_tot = dep0 + dep1
    log(f"  A0  deposit_total / rho          p50={np.percentile(dep_tot/rho,50):.6f}  "
        f"p99={np.percentile(dep_tot/rho,99):.6f}   (must be 1.0 by construction)")

    # the leg actually paid out during the swap, in USD
    pay = np.where(in1,
                   Lown * (1.0 / s0 - 1.0 / s1p) / P0 * u0,          # price up -> pays token0
                   Lown * (s0 - s1p) / P1 * pe * u0)                 # price down -> pays token1
    dep_leg = np.where(in1, dep0, dep1)
    r_dep = pay / np.maximum(dep_leg, 1e-12)
    r_rho = pay / rho
    log(f"  A1  payout / deposit_of_that_leg p50={np.percentile(r_dep,50):.6f}  "
        f"p99={np.percentile(r_dep,99):.6f}  max={r_dep.max():.6f}   (must be <= 1)")
    log(f"      violations (>1+1e-9): {int((r_dep > 1+1e-9).sum()):,} of {k.size:,}")
    log(f"  A2  payout / rho                 p50={np.percentile(r_rho,50):.6f}  "
        f"p90={np.percentile(r_rho,90):.6f}  p99={np.percentile(r_rho,99):.6f}  max={r_rho.max():,.3f}")
    log(f"      positions risking MORE than the whole budget in one block: "
        f"{int((r_rho > 1+1e-9).sum()):,} ({100*float((r_rho>1+1e-9).mean()):.2f}%)")

    # tight capture bound
    pool_px = 10.0 ** (d1 - d0) / s0 ** 2
    basis = np.abs(pool_px / pe - 1.0)
    cap = jit.mark_value({c: Q[c][k] for c in ("leg0", "leg1")}, pe, u0)
    bound = pay * (basis + f) + 1e-9
    ratio = cap / np.maximum(bound, 1e-12)
    log(f"  A3  capture / (payout*(|basis|+f)) p50={np.percentile(ratio,50):.4f}  "
        f"p99={np.percentile(ratio,99):.4f}  max={ratio.max():,.2f}")
    log(f"      violations (>1.01): {int((ratio > 1.01).sum()):,} ({100*float((ratio>1.01).mean()):.2f}%)")
    log(f"      mean capture ${cap.mean():,.2f}   mean payout ${pay.mean():,.0f}   "
        f"mean |basis| {basis.mean()*1e4:,.1f} bp")
    log(f"      swap notional of selected p50=${np.percentile(E['size'][k],50):,.0f} "
        f"max=${E['size'][k].max():,.0f}")
    out = dict(
        key=key, n_sel=int(k.size),
        A0_dep_over_rho_p50=float(np.percentile(dep_tot / rho, 50)),
        A1_pay_over_dep_max=float(r_dep.max()), A1_violations=int((r_dep > 1 + 1e-9).sum()),
        A2_pay_over_rho_p50=float(np.percentile(r_rho, 50)),
        A2_pay_over_rho_max=float(r_rho.max()),
        A2_frac_over_budget=float((r_rho > 1 + 1e-9).mean()),
        A3_ratio_max=float(ratio.max()), A3_frac_violating=float((ratio > 1.01).mean()),
        mean_capture=float(cap.mean()), mean_payout=float(pay.mean()),
        mean_basis_bp=float(basis.mean() * 1e4),
    )
    del P, E, Q
    return out


def main() -> None:
    log("=" * 110)
    log("TIGHT CAPTURE-BOUND AUDIT -- can a $250k JIT position really intermediate these swaps?")
    log(f"RUN: {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
    log("=" * 110)
    out = {}
    for key in ("USDC_USDT_001", "USDC_WETH_005"):
        out[key] = audit(key)
    log("")
    log("READING")
    log("-" * 110)
    log("  A2 is the decisive line.  `payout / rho` is the USD the position actually has to hand over")
    log("  inside the block.  If that exceeds 1, the engine is letting a rho-sized position settle more")
    log("  than rho of flow -- i.e. the capital budget is not binding the way gate 10 assumes, and the")
    log("  'return on $250k' is not a return on $250k at all.")
    (RES / "jit_capture_bound_audit.json").write_text(json.dumps(out, indent=1, default=str))
    (RES / "jit_capture_bound_audit.log").write_text("\n".join(_lines), encoding="utf-8")
    log(f"\n[done] -> {RES/'jit_capture_bound_audit.json'}")


if __name__ == "__main__":
    main()
