"""
S1: Deribit BTC/ETH chain inventory, live-quote coverage, strike density, and
the put-call-parity convention test.  Mirrors round 1's `p19b_inspect`/`p19b_parity`.
"""
import json
import os
from datetime import date

import numpy as np

from p19e_deribit import (RES, build_pairs, dump_log, is_live, load_chain, log,
                          parity_fit, spot_index)

out = {}

for ccy in ("btc", "eth"):
    rows, asof, stamp = load_chain(ccy)
    S = spot_index(ccy)
    today = asof.date()
    log(f"===== {ccy.upper()} =====  pulled {stamp}   spot index = {S:,.2f}")
    log(f"  {len(rows)} option instruments parsed")

    exps = sorted({r['expiry'] for r in rows})
    log(f"  {len(exps)} expiries: {exps[0]} .. {exps[-1]}")

    log("")
    log(f"  {'expiry':>11} {'dte':>4} {'n':>5} {'live':>5} {'live%':>6} "
        f"{'nK':>4} {'Kmin':>9} {'Kmax':>9} {'fut':>10} {'OI':>10}")
    per = []
    for e in exps:
        rr = [r for r in rows if r["expiry"] == e]
        lv = [r for r in rr if is_live(r)]
        Ks = sorted({r["K"] for r in rr})
        fut = np.median([r["fut"] for r in rr if r["fut"]])
        oi = sum(r["oi"] for r in rr)
        dte = (e - today).days
        log(f"  {str(e):>11} {dte:4d} {len(rr):5d} {len(lv):5d} "
            f"{100*len(lv)/max(1,len(rr)):5.1f}% {len(Ks):4d} {Ks[0]:9,.0f} {Ks[-1]:9,.0f} "
            f"{fut:10,.1f} {oi:10,.1f}")
        per.append(dict(expiry=str(e), dte=dte, n=len(rr), n_live=len(lv),
                        n_strikes=len(Ks), Kmin=Ks[0], Kmax=Ks[-1],
                        fut=float(fut), oi=float(oi)))
    tot = len(rows)
    totlive = sum(1 for r in rows if is_live(r))
    log(f"  overall live two-sided: {totlive}/{tot} = {100*totlive/tot:.1f}%")

    # ---------------- convention test (BTC only, but run for both) ----------
    log("")
    log("  S1 put-call parity, two candidate USD conversions")
    log(f"    {'expiry':>11} {'nPair':>5} | {'A: xSpot':>28} | {'B: xFuture':>28}")
    log(f"    {'':>11} {'':>5} | {'D':>8} {'F':>10} {'rms/S':>7} | {'D':>8} {'F':>10} {'rms/S':>7}")
    conv = []
    for e in exps:
        pairs = build_pairs(rows, e)
        fut = np.median([r["fut"] for r in rows if r["expiry"] == e and r["fut"]])
        fa = parity_fit(pairs, S)
        fb = parity_fit(pairs, fut)
        if fa is None:
            continue
        log(f"    {str(e):>11} {fa['n']:5d} | {fa['D']:8.5f} {fa['F']:10,.1f} "
            f"{1e4*fa['resid_rms']/S:6.1f}bp | {fb['D']:8.5f} {fb['F']:10,.1f} "
            f"{1e4*fb['resid_rms']/S:6.1f}bp")
        conv.append(dict(expiry=str(e), n=fa["n"],
                         A=dict(D=fa["D"], F=fa["F"], rms_bp=1e4*fa["resid_rms"]/S,
                                inside=fa["frac_inside_spread"]),
                         B=dict(D=fb["D"], F=fb["F"], rms_bp=1e4*fb["resid_rms"]/S,
                                inside=fb["frac_inside_spread"]),
                         fut=float(fut)))
    out[ccy] = dict(spot=S, pulled=stamp, n_instruments=tot, n_live=totlive,
                    expiries=per, parity=conv)
    log("")

log("")
log("S1 DECISIVE TEST.  Parity alone cannot separate the two conventions through F")
log("(F = a/b is invariant under a common rescaling of the C-P differences), so use")
log("the spot/forward no-arbitrage identity instead:  D(T) * F(T) = S  exactly, for a")
log("non-dividend-paying asset.  Only the correct USD conversion can satisfy it.")
log(f"  {'ccy':>4} {'expiry':>11} {'dte':>4} | {'A: D*F/S - 1':>13} | {'B: D*F/S - 1':>13}")
for ccy in ("btc", "eth"):
    S = out[ccy]["spot"]
    c = out[ccy]["parity"]
    dtes = {e["expiry"]: e["dte"] for e in out[ccy]["expiries"]}
    eA, eB = [], []
    for x in c:
        ra = x["A"]["D"] * x["A"]["F"] / S - 1.0
        rb = x["B"]["D"] * x["B"]["F"] / S - 1.0
        eA.append(ra)
        eB.append(rb)
        log(f"  {ccy.upper():>4} {x['expiry']:>11} {dtes[x['expiry']]:4d} | "
            f"{1e4*ra:12.1f}bp | {1e4*rb:12.1f}bp")
        x["A"]["DFS_dev_bp"] = 1e4 * ra
        x["B"]["DFS_dev_bp"] = 1e4 * rb
    eA, eB = np.array(eA), np.array(eB)
    log(f"  {ccy.upper()}  max |D*F/S - 1|:  A = {1e4*np.max(np.abs(eA)):.1f} bp   "
        f"B = {1e4*np.max(np.abs(eB)):.1f} bp     "
        f"-> convention {'A' if np.max(np.abs(eA)) < np.max(np.abs(eB)) else 'B'}")
    out[ccy]["convention"] = dict(maxdev_A_bp=float(1e4*np.max(np.abs(eA))),
                                  maxdev_B_bp=float(1e4*np.max(np.abs(eB))))
    # implied USD rate under the winning convention
    rs = [(-np.log(x["A"]["D"]) / max(dtes[x["expiry"]], 1) * 365.0) for x in c]
    log(f"  {ccy.upper()}  implied USD rate under A, by expiry (dte>=30 only): "
        + ", ".join(f"{100*r:.2f}%" for r, x in zip(rs, c) if dtes[x["expiry"]] >= 30))

with open(os.path.join(RES, "crypto_inspect.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log("crypto_inspect_log.txt")
