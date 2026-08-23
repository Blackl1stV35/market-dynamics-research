"""
S4: the model-free band for a 4-period locally capped-and-floored cliquet on BTC,
via round 1's EXACT chain-decomposed LP (`p19b_chain.chain_bound`), plus the
naive Black-Scholes benchmark, plus the two sanity checks round 1 ran
(degenerate-payoff collapse; leg-1 zero width).

Two products are priced:
  (a) the IDENTICAL +-5% product round 1 priced on SPX -- direct comparability;
  (b) a VOL-MATCHED product whose cap/floor are scaled by the ratio of BTC's own
      average forward vol to SPX's, so the caps sit at the same number of
      per-leg standard deviations.  Without (b) the comparison is dominated by
      the trivial fact that a +-5% cap is nearly always binding on a 40%-vol
      asset and rarely binding on a 14%-vol one.
"""
import json
import os
from datetime import date

import numpy as np

from p19b_chain import chain_bound, cliquet_leg, forward_start_leg
from p19b_marginals import (KGRID, build_common_grid, exact_mean_fix,
                            project_barycentric)
from p19b_svi import svi_density_k, svi_w
from p19e_deribit import RES, dump_log, load_chain, log, spot_index
from p19e_slices import build_slice, fit_slice

CCY = "btc"
SEL = [date(2026, 9, 25), date(2026, 10, 30), date(2026, 12, 25), date(2027, 3, 26)]

# round 1's SPX reference (spx_first_test.md sections 5.3 / 6.2), n = 320
SPX = dict(sup=0.06681533, inf=-0.01245703, width=0.07927237, bs=0.008741,
           fwd_vols=[0.1226, 0.1391, 0.1582, 0.1699],
           dtes=[27, 55, 118, 209], atm=[0.1226, 0.1313, 0.1463, 0.1570])

rows, asof, stamp = load_chain(CCY)
S = spot_index(CCY)
today = asof.date()
slices = [fit_slice(build_slice(rows, e, S, today)) for e in SEL]
thetas = [sl["svi"]["theta"] for sl in slices]
F = [S] + [sl["F"] for sl in slices]        # F[0] = spot, F[i] = forward at T_i

log(f"BTC bound run.  spot = {S:,.2f}   asof {today}")
log(f"  maturities: " + ", ".join(f"{sl['expiry']}({sl['dte']}d)" for sl in slices))
log(f"  forwards  : " + ", ".join(f"{f:,.1f}" for f in F))

# ---------------------------------------------------------------- vol matching
atm = [sl["svi"]["atm_iv"] for sl in slices]
T = [sl["T"] for sl in slices]
tv = [a * a * t for a, t in zip(atm, T)]
fv, prevT, prevW = [], 0.0, 0.0
for w, t in zip(tv, T):
    fv.append(np.sqrt(max(w - prevW, 1e-12) / (t - prevT)))
    prevW, prevT = w, t
log("")
log("  vol matching (forward vols from the ATM total-variance term structure)")
log(f"    {'leg':>4} {'BTC atm':>8} {'BTC fwd vol':>12} {'SPX fwd vol':>12}")
for i in range(4):
    log(f"    {i+1:4d} {100*atm[i]:7.2f}% {100*fv[i]:11.2f}% {100*SPX['fwd_vols'][i]:11.2f}%")
volratio = float(np.mean(fv) / np.mean(SPX["fwd_vols"]))
cap_vm = 0.05 * volratio
log(f"    mean BTC forward vol {100*np.mean(fv):.2f}%  /  SPX {100*np.mean(SPX['fwd_vols']):.2f}%"
    f"  = {volratio:.3f}x   ->  vol-matched cap = {100*cap_vm:.2f}%")

# ---------------------------------------------------------------- grids
def grids_for(n):
    g = build_common_grid(thetas, n)
    out = []
    for th in thetas:
        q = project_barycentric(th, g)
        q, moved = exact_mean_fix(q, g)
        out.append((g, q, float(moved)))
    return out

# ---------------------------------------------------------------- BS benchmark
def bs_cliquet(cap, floor, npaths=4_000_000, seed=20260823):
    rng = np.random.default_rng(seed)
    drift = np.array([F[i + 1] / F[i] for i in range(4)])
    dT = np.diff([0.0] + T)
    tot = np.zeros(npaths)
    for i in range(4):
        z = rng.standard_normal(npaths // 2)
        z = np.concatenate([z, -z])
        s = fv[i] * np.sqrt(dT[i])
        R = drift[i] * np.exp(-0.5 * s * s + s * z) - 1.0
        tot += np.minimum(cap, np.maximum(floor, R))
    return float(tot.mean()), float(tot.std(ddof=1) / np.sqrt(npaths))

out = dict(spot=S, asof=str(today), maturities=[sl["expiry"] for sl in slices],
           dtes=[sl["dte"] for sl in slices], forwards=F, atm_iv=atm,
           fwd_vol=[float(v) for v in fv], vol_ratio_vs_spx=volratio,
           cap_volmatched=float(cap_vm), spx_reference=SPX)

# ---------------------------------------------------------------- the bands
for tag, cap in (("cap5", 0.05), ("capVM", round(cap_vm, 4))):
    log("")
    log(f"  ===== product {tag}: 4-leg cliquet, local cap/floor +-{100*cap:.2f}% =====")
    bs, se = bs_cliquet(cap, -cap)
    log(f"    naive BS (piecewise-constant forward vol, ATM-matched, 4e6 antithetic): "
        f"{bs:.6f}  (s.e. {se:.2e})")
    log(f"    {'n':>5} {'sup':>13} {'inf':>13} {'width':>12} {'d sup':>11} {'d inf':>11} {'wall':>7}")
    rowsn, prev = [], None
    for n in (16, 32, 64, 128, 192, 256, 320):
        gm = grids_for(n)
        gr = [g for g, q, _ in gm]
        mg = [q for g, q, _ in gm]
        f = cliquet_leg(F, cap, -cap)
        hi = chain_bound(gr, mg, f, maximise=True, martingale=True, x0=1.0)
        lo = chain_bound(gr, mg, f, maximise=False, martingale=True, x0=1.0)
        assert hi["ok"] and lo["ok"], (hi, lo)
        w = hi["value"] - lo["value"]
        ds = "" if prev is None else f"{hi['value']-prev[0]:+11.2e}"
        di = "" if prev is None else f"{lo['value']-prev[1]:+11.2e}"
        log(f"    {n:5d} {hi['value']:13.8f} {lo['value']:13.8f} {w:12.8f} {ds:>11} {di:>11} "
            f"{hi['wall']+lo['wall']:6.1f}s")
        rowsn.append(dict(n=n, sup=hi["value"], inf=lo["value"], width=w,
                          legs_sup=[l["value"] for l in hi["legs"]],
                          legs_inf=[l["value"] for l in lo["legs"]]))
        prev = (hi["value"], lo["value"])
    r = rowsn[-1]
    log(f"    CONVERGED (n={r['n']}):  [{100*r['inf']:+.3f}%, {100*r['sup']:+.3f}%] of notional, "
        f"width {100*r['width']:.3f}%")
    log(f"    width / |BS point estimate| = {r['width']/abs(bs):.2f}x   "
        f"(SPX round 1: {SPX['width']/SPX['bs']:.2f}x)")
    log(f"    leg attribution (sup): " + ", ".join(f"{100*v:.3f}%" for v in r["legs_sup"]))
    log(f"    leg attribution (inf): " + ", ".join(f"{100*v:.3f}%" for v in r["legs_inf"]))
    out[tag] = dict(cap=cap, bs=bs, bs_se=se, grid=rowsn,
                    converged=r, ratio=r["width"] / abs(bs))

with open(os.path.join(RES, "crypto_bound.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log("crypto_bound_log.txt")
