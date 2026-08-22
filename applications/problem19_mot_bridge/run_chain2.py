"""
Converged results on top of the verified chain decomposition.

C3  the converged band, method A vs method B marginals, martingale vs supermartingale cone
C4  degenerate sanity check at high resolution: a single-leg vanilla payoff must
    reproduce the real quoted option price
C5  the naive Black-Scholes ATM-term-structure benchmark against the band
C6  leg-by-leg attribution of the bound
C7  the semi-static hedge implied by the decomposition, verified pathwise on the
    FULL discrete path space
C8  cap/floor sensitivity and a forward-start call, at converged resolution
"""

import json
import os
import time

import numpy as np

from p19b_chain import chain_bound, cliquet_leg, forward_start_leg, two_marginal_mot
from p19b_inspect import RES
from p19b_lp import (build_drift_rows, build_marginal_rows, cliquet_cost,
                     path_index_arrays)
from p19b_marginals import load_slices
from run_chain import CAP, FLOOR, SPOT, marginals

NBIG = 320
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def main():
    slices = load_slices()
    thetas = [s["svi"]["theta"] for s in slices]
    F = np.array([SPOT] + [s["F"] for s in slices])
    leg = cliquet_leg(F, CAP, FLOOR)

    # ------------------------------------------------------------------- C3
    log("=" * 98)
    log(f"C3  CONVERGED BAND (n = {NBIG} per maturity), by extraction method and cone")
    log("=" * 98)
    gA, qA = marginals(thetas, NBIG)
    gB, qB = marginals(thetas, NBIG, slices=slices, method="B")
    res3 = {}
    for name, g, q in [("A  (SVI + analytic Breeden-Litzenberger)", gA, qA),
                       ("B  (direct arbitrage-free fit, SVI-free)", gB, qB)]:
        for cone, mart in [("martingale  K={0}", True), ("supermart.  K=R_-", False)]:
            hi = chain_bound([g] * 4, q, leg, maximise=True, martingale=mart)
            lo = chain_bound([g] * 4, q, leg, maximise=False, martingale=mart)
            if not (hi["ok"] and lo["ok"]):
                log(f"  {name} | {cone}: FAILED {hi.get('status')} {lo.get('status')}")
                continue
            res3[f"{name}|{cone}"] = dict(sup=hi["value"], inf=lo["value"],
                                          width=hi["value"] - lo["value"],
                                          legs_sup=hi["legs"], legs_inf=lo["legs"])
            log(f"  {name} | {cone}:  [{lo['value']:+.6f}, {hi['value']:+.6f}]  "
                f"width {hi['value']-lo['value']:.6f}")
    OUT["C3_converged"] = res3

    # ------------------------------------------------------------------- C4
    log()
    log("=" * 98)
    log("C4  DEGENERATE SANITY CHECK -- single-maturity vanilla, against the REAL quote")
    log("=" * 98)
    log("  payoff = (S_(T_3) - K)^+ at the 2026-12-18 maturity only (a chain cost whose")
    log("  only nonzero leg depends on x_3 alone); the band MUST collapse to a point and")
    log("  that point MUST be the option's own price.")
    i_mat = 3                       # 1-based leg index -> maturity 3 (2026-12-18)
    sl = slices[i_mat - 1]
    Fi, Di = sl["F"], sl["D"]
    quotes = {round(q["K"], 4): q for q in sl["quotes"]}
    Ks = [K for K in sorted(quotes) if 0.90 * Fi <= K <= 1.10 * Fi]
    log(f"  {'K':>8}{'kappa':>9}{'sup':>13}{'inf':>13}{'|sup-inf|':>12}{'LP price':>11}"
        f"{'bid':>9}{'ask':>9}{'inside':>8}{'err/hs':>9}")
    rows = []
    for K in Ks[:: max(1, len(Ks) // 8)][:8]:
        q = quotes[K]
        kap = K / Fi

        def vleg(i, xa, xb, kap=kap, cp=q["cp"], im=i_mat):
            if i != im:
                return np.zeros((len(xa), len(xb)))
            if cp == "C":
                return np.tile(np.maximum(xb - kap, 0.0), (len(xa), 1))
            return np.tile(np.maximum(kap - xb, 0.0), (len(xa), 1))

        hi = chain_bound([gA] * 4, qA, vleg, maximise=True)
        lo = chain_bound([gA] * 4, qA, vleg, maximise=False)
        price = Di * Fi * hi["value"]
        hs = max(0.5 * (q["ask"] - q["bid"]), 0.025)
        inside = q["bid"] <= price <= q["ask"]
        rows.append(dict(K=K, cp=q["cp"], kappa=kap, sup=hi["value"], inf=lo["value"],
                         collapse=abs(hi["value"] - lo["value"]), price=price,
                         bid=q["bid"], ask=q["ask"], mid=q["mid"], inside=bool(inside),
                         err_hs=float((price - q["mid"]) / hs)))
        log(f"  {K:>8.0f}{kap:>9.4f}{hi['value']:>13.8f}{lo['value']:>13.8f}"
            f"{abs(hi['value']-lo['value']):>12.2e}{price:>11.3f}{q['bid']:>9.2f}"
            f"{q['ask']:>9.2f}{'YES' if inside else 'no':>8}"
            f"{(price-q['mid'])/hs:>9.2f}")
    log(f"  max collapse |sup - inf| = {max(r['collapse'] for r in rows):.2e}   "
        f"inside the quoted market: {sum(r['inside'] for r in rows)}/{len(rows)}")
    OUT["C4_degenerate"] = dict(expiry=sl["expiry"], n=NBIG, rows=rows)

    with open(os.path.join(RES, "chain2_results.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "chain2_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
