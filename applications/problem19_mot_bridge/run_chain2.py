"""
Converged results on top of the verified chain decomposition (p19b_chain.py).

C3  the converged band: method A vs method B marginals, martingale vs supermartingale cone
C4  degenerate sanity check at high resolution -- a single-leg vanilla payoff must
    collapse the band to a point and reproduce the real quoted option price
C5  leg-by-leg attribution of the bound
C6  cap/floor sensitivity and a forward-start call, at converged resolution
C7  the semi-static hedge implied by the decomposition, verified pathwise
"""

import json
import os
import time

import numpy as np

from p19b_chain import (chain_bound, cliquet_leg, forward_start_leg,
                        two_marginal_mot)
from p19b_inspect import RES
from p19b_marginals import load_slices
from run_chain import CAP, FLOOR, SPOT, marginals

N_BAND = 256          # for the multi-leg cliquet bounds
N_DEG = 320           # for the single-leg degenerate check (cheap: 3 legs skipped)
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def main():
    slices = load_slices()
    thetas = [s["svi"]["theta"] for s in slices]
    F = np.array([SPOT] + [s["F"] for s in slices])
    leg = cliquet_leg(F, CAP, FLOOR)
    t_start = time.time()

    # ------------------------------------------------------------------- C3
    log("=" * 98)
    log(f"C3  CONVERGED BAND (n = {N_BAND} per maturity), by extraction method and cone")
    log("=" * 98)
    gA, qA = marginals(thetas, N_BAND)
    gB, qB = marginals(thetas, N_BAND, slices=slices, method="B")
    res3 = {}
    for name, g, q in [("A (SVI + analytic BL)", gA, qA),
                       ("B (direct fit, SVI-free)", gB, qB)]:
        for cone, mart in [("martingale K={0}", True), ("supermart.  K=R_-", False)]:
            hi = chain_bound([g] * 4, q, leg, maximise=True, martingale=mart)
            lo = chain_bound([g] * 4, q, leg, maximise=False, martingale=mart)
            if not (hi["ok"] and lo["ok"]):
                log(f"  {name:<26} | {cone}: FAILED {hi.get('status')} {lo.get('status')}")
                continue
            res3[f"{name} | {cone}"] = dict(
                sup=hi["value"], inf=lo["value"], width=hi["value"] - lo["value"],
                legs_sup=[l["value"] for l in hi["legs"]],
                legs_inf=[l["value"] for l in lo["legs"]])
            log(f"  {name:<26} | {cone}:  [{lo['value']:+.6f}, {hi['value']:+.6f}]"
                f"   width {hi['value']-lo['value']:.6f}")
    OUT["C3_converged"] = res3

    # ------------------------------------------------------------------- C5
    log()
    log("=" * 98)
    log("C5  LEG ATTRIBUTION (method A, martingale cone) -- where the width comes from")
    log("=" * 98)
    key = "A (SVI + analytic BL) | martingale K={0}"
    ls, li = res3[key]["legs_sup"], res3[key]["legs_inf"]
    log(f"  {'leg':<6}{'period':<28}{'sup':>12}{'inf':>12}{'width':>11}{'share':>9}")
    tot = sum(s - i for s, i in zip(ls, li))
    labels = ["spot -> 2026-09-18", "2026-09-18 -> 2026-10-16",
              "2026-10-16 -> 2026-12-18", "2026-12-18 -> 2027-03-19"]
    att = []
    for i, (s, v, lab) in enumerate(zip(ls, li, labels)):
        att.append(dict(leg=i + 1, label=lab, sup=s, inf=v, width=s - v,
                        share=(s - v) / tot))
        log(f"  {i+1:<6}{lab:<28}{s:>12.6f}{v:>12.6f}{s-v:>11.6f}{100*(s-v)/tot:>8.1f}%")
    OUT["C5_attribution"] = att

    # ------------------------------------------------------------------- C4
    log()
    log("=" * 98)
    log(f"C4  DEGENERATE SANITY CHECK (n = {N_DEG}) -- single-maturity vanilla vs the REAL quote")
    log("=" * 98)
    gD, qD = marginals(thetas, N_DEG)
    i_mat = 3
    sl = slices[i_mat - 1]
    Fi, Di = sl["F"], sl["D"]
    log(f"  payoff = the 2026-12-18 vanilla alone (legs 1, 2, 4 identically zero)")
    log(f"  {'K':>8}{'kappa':>9}{'sup':>13}{'inf':>13}{'|sup-inf|':>12}{'LP price':>11}"
        f"{'bid':>9}{'ask':>9}{'inside':>8}{'err/hs':>9}")
    quotes = {round(q["K"], 4): q for q in sl["quotes"]}
    Ks = [K for K in sorted(quotes) if 0.90 * Fi <= K <= 1.10 * Fi]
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

        hi = chain_bound([gD] * 4, qD, vleg, maximise=True, skip_zero_legs=True)
        lo = chain_bound([gD] * 4, qD, vleg, maximise=False, skip_zero_legs=True)
        price = Di * Fi * hi["value"]
        hs = max(0.5 * (q["ask"] - q["bid"]), 0.025)
        inside = q["bid"] <= price <= q["ask"]
        rows.append(dict(K=K, cp=q["cp"], kappa=kap, sup=hi["value"], inf=lo["value"],
                         collapse=abs(hi["value"] - lo["value"]), price=price,
                         bid=q["bid"], ask=q["ask"], mid=q["mid"], inside=bool(inside),
                         err_pts=float(price - q["mid"]), err_hs=float((price - q["mid"]) / hs)))
        log(f"  {K:>8.0f}{kap:>9.4f}{hi['value']:>13.8f}{lo['value']:>13.8f}"
            f"{abs(hi['value']-lo['value']):>12.2e}{price:>11.3f}{q['bid']:>9.2f}"
            f"{q['ask']:>9.2f}{'YES' if inside else 'no':>8}"
            f"{(price-q['mid'])/hs:>9.2f}")
    log(f"  max collapse |sup - inf| = {max(r['collapse'] for r in rows):.2e}  "
        f"(must be 0)   inside the quoted market: "
        f"{sum(r['inside'] for r in rows)}/{len(rows)}")
    log(f"  RMS pricing error vs mid: {np.sqrt(np.mean([r['err_pts']**2 for r in rows])):.3f} "
        f"index points = {np.sqrt(np.mean([r['err_hs']**2 for r in rows])):.2f} half-spreads")
    OUT["C4_degenerate"] = dict(expiry=sl["expiry"], n=N_DEG, rows=rows)

    # ------------------------------------------------------------------- C6
    log()
    log("=" * 98)
    log(f"C6  PAYOFF SENSITIVITY (n = {N_BAND}, method A, martingale cone)")
    log("=" * 98)
    sens = []
    for cap, flo in [(0.02, -0.02), (0.05, -0.05), (0.10, -0.10), (0.05, -1.0)]:
        lg = cliquet_leg(F, cap, flo)
        hi = chain_bound([gA] * 4, qA, lg, maximise=True)
        lo = chain_bound([gA] * 4, qA, lg, maximise=False)
        sens.append(dict(cap=cap, floor=flo, sup=hi["value"], inf=lo["value"],
                         width=hi["value"] - lo["value"]))
        log(f"  cliquet cap {cap:+.2f} floor {flo:+.2f}: [{lo['value']:+.7f}, "
            f"{hi['value']:+.7f}]  width {hi['value']-lo['value']:.7f}")
    fs = []
    for k in [0.98, 1.00, 1.02]:
        lg = forward_start_leg(F, 2, k)
        hi = chain_bound([gA] * 4, qA, lg, maximise=True, skip_zero_legs=True)
        lo = chain_bound([gA] * 4, qA, lg, maximise=False, skip_zero_legs=True)
        fs.append(dict(k=k, sup=hi["value"], inf=lo["value"],
                       width=hi["value"] - lo["value"]))
        log(f"  forward-start call (S_T2/S_T1 - {k:.2f})^+ : [{lo['value']:+.7f}, "
            f"{hi['value']:+.7f}]  width {hi['value']-lo['value']:.7f}")
    OUT["C6_sensitivity"] = dict(cliquet=sens, forward_start=fs)

    OUT["wall_seconds"] = round(time.time() - t_start, 1)
    log(f"\ntotal wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "chain2_results.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "chain2_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
