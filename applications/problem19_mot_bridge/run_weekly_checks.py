"""
Round 2 driver, step 7: the sanity checks, redone on the dense weekly calendar.

Round 1 ran all of these on four monthly maturities; none of them is automatic
once 23 maturities, two roots and a calendar repair are in the pipeline.

K1  cross-round identity: the M4 calendar must reproduce round 1's published
    band bit-for-bit, or nothing else in this note is comparable
K2  degenerate case: a payoff that is a single quoted WEEKLY (SPXW) vanilla must
    collapse the band to a point and land on that option's real quoted price
K3  leg 1 must have exactly zero width (S(T_0) is today's known spot)
K4  LP duality: the per-leg duals of the chain decomposition assemble into a
    genuine semi-static superhedge of the whole 23-leg chain cost.  Its cost must
    equal the primal bound, and it must dominate PATHWISE.  Because both the
    payoff and the hedge decompose leg by leg, checking every (x, y) grid pair on
    every leg verifies domination on all n^23 discrete paths at once; a genuine
    simulated path sample is checked as well.
"""

import json
import os
import time

import numpy as np

from p19b_chain import chain_bound, cliquet_leg, two_marginal_mot
from p19b_inspect import RES
from p19c_bench import cliquet_leg_vec
from p19c_calendars import CALENDARS
from p19c_repair import repair_calendar
from p19c_slices import SPOT, forwards, leg_vols, load_slices_for, marginals_for

CAP, FLOOR = 0.05, -0.05
N_BAND = int(os.environ.get("P19C_N", "128"))
N_DEG = 256
ROUND1 = dict(inf=-0.01243220, sup=+0.06673588, width=0.07916808)
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def prep(name, n):
    slices = load_slices_for(CALENDARS[name], verbose=False)
    grid, qs = marginals_for(slices, n)
    qs, rep = repair_calendar(grid, qs)
    return slices, grid, qs, forwards(slices)


def main():
    t0 = time.time()

    # ------------------------------------------------------------------ K1
    log("=" * 112)
    log("K1  CROSS-ROUND IDENTITY: the M4 calendar against round 1's published band")
    log("=" * 112)
    slices, grid, qs, F = prep("M4", 256)
    leg = cliquet_leg(F, CAP, FLOOR)
    hi = chain_bound([grid] * 4, qs, leg, maximise=True)
    lo = chain_bound([grid] * 4, qs, leg, maximise=False)
    k1 = dict(sup=hi["value"], inf=lo["value"], width=hi["value"] - lo["value"],
              round1=ROUND1,
              d_sup=hi["value"] - ROUND1["sup"], d_inf=lo["value"] - ROUND1["inf"])
    log(f"  round 2, M4, n=256 : [{lo['value']:+.8f}, {hi['value']:+.8f}]  "
        f"width {hi['value']-lo['value']:.8f}")
    log(f"  round 1, published : [{ROUND1['inf']:+.8f}, {ROUND1['sup']:+.8f}]  "
        f"width {ROUND1['width']:.8f}")
    log(f"  difference         :  {k1['d_inf']:+.2e} / {k1['d_sup']:+.2e}")
    log(f"  (the M4 marginals need no calendar repair -- 0 violations -- so this is an")
    log(f"   exact re-run of round 1's own pipeline through round 2's code path.)")
    OUT["K1_cross_round"] = k1

    # ------------------------------------------------------------------ K2/K3
    slices, grid, qs, F = prep("W23", N_DEG)
    log()
    log("=" * 112)
    log(f"K2  DEGENERATE CHECK on a WEEKLY slice (n = {N_DEG}): a single quoted SPXW vanilla")
    log("=" * 112)
    i_mat = [i for i, s in enumerate(slices) if s["expiry"] == "2026-12-31"][0]
    sl = slices[i_mat]
    Fi, Di = sl["F"], sl["D"]
    log(f"  maturity {sl['expiry']} {sl['root']} (dte {sl['dte']}), F = {Fi:.2f}, D = {Di:.5f}, "
        f"leg index {i_mat+1} of {len(slices)}")
    log(f"  {'K':>8}{'kappa':>9}{'LP sup':>13}{'LP inf':>13}{'|sup-inf|':>12}{'LP price':>11}"
        f"{'bid':>9}{'ask':>9}{'inside':>8}{'err/hs':>9}")
    quotes = {round(q["K"], 4): q for q in sl["quotes"]}
    Ks = [K for K in sorted(quotes) if 0.94 * Fi <= K <= 1.06 * Fi]
    rows = []
    for K in Ks[:: max(1, len(Ks) // 8)][:8]:
        q = quotes[K]
        kap = K / Fi

        def vleg(i, xa, xb, kap=kap, cp=q["cp"], im=i_mat + 1):
            if i != im:
                return np.zeros((len(xa), len(xb)))
            if cp == "C":
                return np.tile(np.maximum(xb - kap, 0.0), (len(xa), 1))
            return np.tile(np.maximum(kap - xb, 0.0), (len(xa), 1))

        h = chain_bound([grid] * len(qs), qs, vleg, maximise=True, skip_zero_legs=True)
        l = chain_bound([grid] * len(qs), qs, vleg, maximise=False, skip_zero_legs=True)
        price = Di * Fi * h["value"]
        hs = max(0.5 * (q["ask"] - q["bid"]), 0.025)
        inside = q["bid"] <= price <= q["ask"]
        rows.append(dict(K=K, cp=q["cp"], kappa=kap, sup=h["value"], inf=l["value"],
                         collapse=abs(h["value"] - l["value"]), price=price,
                         bid=q["bid"], ask=q["ask"], mid=q["mid"], inside=bool(inside),
                         err_pts=float(price - q["mid"]),
                         err_hs=float((price - q["mid"]) / hs)))
        log(f"  {K:>8.0f}{kap:>9.4f}{h['value']:>13.8f}{l['value']:>13.8f}"
            f"{abs(h['value']-l['value']):>12.2e}{price:>11.3f}{q['bid']:>9.2f}"
            f"{q['ask']:>9.2f}{'YES' if inside else 'no':>8}"
            f"{(price-q['mid'])/hs:>9.2f}")
    log(f"  max |sup - inf| = {max(r['collapse'] for r in rows):.2e}  (must be 0)   "
        f"inside the quoted market: {sum(r['inside'] for r in rows)}/{len(rows)}")
    log(f"  RMS pricing error vs mid: "
        f"{np.sqrt(np.mean([r['err_pts']**2 for r in rows])):.3f} index points = "
        f"{np.sqrt(np.mean([r['err_hs']**2 for r in rows])):.2f} half-spreads")
    OUT["K2_degenerate_weekly"] = dict(expiry=sl["expiry"], root=sl["root"], n=N_DEG,
                                       rows=rows)

    # ------------------------------------------------------------------ K3/K4
    log()
    log("=" * 112)
    log(f"K3/K4  THE SEMI-STATIC SUPERHEDGE FROM THE CHAIN DUALS (W23, n = {N_BAND})")
    log("=" * 112)
    slices, grid, qs, F = prep("W23", N_BAND)
    lg = cliquet_leg(F, CAP, FLOOR)
    xa, qa = np.array([1.0]), np.array([1.0])
    total, cost_hedge, min_slack, legs = 0.0, 0.0, np.inf, []
    for i in range(len(qs)):
        xb, qb = grid, qs[i]
        f = lg(i + 1, xa, xb)
        r = two_marginal_mot(xa, qa, xb, qb, f, maximise=True, martingale=True)
        du = np.asarray(r["duals"])
        na, nb = len(xa), len(xb)
        phi, psi, h = -du[:na], -du[na:na + nb], -du[na + nb:]
        slack = (phi[:, None] + psi[None, :] + h[:, None] * (xb[None, :] - xa[:, None])) - f
        c = float(phi @ qa + psi @ qb)
        total += r["value"]
        cost_hedge += c
        min_slack = min(min_slack, float(slack.min()))
        legs.append(dict(leg=i + 1, dte=slices[i]["dte"], value=r["value"],
                         hedge_cost=c, min_slack=float(slack.min()),
                         n_binding=int(np.sum(slack < 1e-9)), n_pairs=int(slack.size),
                         static_cost_start=float(phi @ qa), static_cost_end=float(psi @ qb),
                         h_min=float(h.min()), h_max=float(h.max())))
        xa, qa = xb, qb
    log(f"  primal (chain-decomposed sup)          = {total:.10f}")
    log(f"  cost of the assembled semi-static hedge = {cost_hedge:.10f}")
    log(f"  duality gap                             = {cost_hedge-total:+.3e}")
    log(f"  min pathwise slack over ALL {sum(l['n_pairs'] for l in legs):,} leg-pairs")
    log(f"    (= domination on every one of the {len(grid)}^{len(qs)} discrete paths) = "
        f"{min_slack:+.3e}   (must be >= 0)")
    log(f"  leg 1 width (must be exactly 0): ", )
    hi1 = chain_bound([grid] * len(qs), qs, lg, maximise=True)
    lo1 = chain_bound([grid] * len(qs), qs, lg, maximise=False)
    w1 = hi1["legs"][0]["value"] - lo1["legs"][0]["value"]
    log(f"    sup {hi1['legs'][0]['value']:.10f}  inf {lo1['legs'][0]['value']:.10f}  "
        f"width {w1:.2e}")

    # genuine simulated path sample
    lv = leg_vols(slices)
    rng = np.random.default_rng(20260822)
    npath = 200_000
    fv = lv["fwd_var"]
    Z = rng.standard_normal((npath, len(qs)))
    Fa = np.asarray(F)
    X = np.cumprod(np.exp(-0.5 * fv[None, :] + np.sqrt(fv)[None, :] * Z), axis=1)
    S = SPOT * X * (Fa[1:] / Fa[0])[None, :] / np.exp(0.0)
    Snorm = np.column_stack([np.full(npath, SPOT), S])
    Xn = S / Fa[1:][None, :]
    Xn = np.clip(Xn, grid[0], grid[-1])
    R = Snorm[:, 1:] / Snorm[:, :-1] - 1.0
    payoff = np.minimum(CAP, np.maximum(FLOOR, R)).sum(axis=1)
    hedge = np.zeros(npath)
    xa_prev = np.full(npath, 1.0)
    for i, L in enumerate(legs):
        xb = Xn[:, i]
        r = two_marginal_mot(np.array([1.0]) if i == 0 else grid,
                             np.array([1.0]) if i == 0 else qs[i - 1],
                             grid, qs[i],
                             lg(i + 1, np.array([1.0]) if i == 0 else grid, grid),
                             maximise=True, martingale=True)
        du = np.asarray(r["duals"])
        na = 1 if i == 0 else len(grid)
        phi, psi, h = -du[:na], -du[na:na + len(grid)], -du[na + len(grid):]
        ia = np.zeros(npath, dtype=int) if i == 0 else np.searchsorted(grid, xa_prev)
        ia = np.clip(ia, 0, na - 1)
        ib = np.clip(np.searchsorted(grid, xb), 0, len(grid) - 1)
        xa_val = np.full(npath, 1.0) if i == 0 else grid[ia]
        hedge += phi[ia] + psi[ib] + h[ia] * (grid[ib] - xa_val)
        xa_prev = grid[ib]
    # payoff recomputed on the SNAPPED grid path, which is what the hedge dominates
    Xg = np.column_stack([np.full(npath, 1.0)] + [grid[np.clip(np.searchsorted(grid, Xn[:, i]), 0, len(grid)-1)] for i in range(len(qs))])
    Rg = (Xg[:, 1:] * Fa[1:][None, :]) / (Xg[:, :-1] * Fa[:-1][None, :]) - 1.0
    payoff_g = np.minimum(CAP, np.maximum(FLOOR, Rg)).sum(axis=1)
    sl_mc = hedge - payoff_g
    log(f"  simulated path sample: {npath:,} Black-Scholes paths snapped to the grid")
    log(f"    min (hedge - payoff) over the sample = {sl_mc.min():+.3e}")
    log(f"    mean hedge {hedge.mean():.6f} vs mean payoff {payoff_g.mean():.6f} "
        f"vs primal sup {total:.6f}")
    OUT["K3_K4_hedge"] = dict(n=len(grid), primal=total, hedge_cost=cost_hedge,
                              duality_gap=cost_hedge - total, min_slack=min_slack,
                              leg1_width=float(w1), legs=legs,
                              mc_min_slack=float(sl_mc.min()), mc_paths=npath,
                              mc_mean_hedge=float(hedge.mean()),
                              mc_mean_payoff=float(payoff_g.mean()))

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log("")
    log(f"total wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "weekly_checks.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "weekly_checks_log.txt"), "w") as f:
        f.write(chr(10).join(LOG) + chr(10))


if __name__ == "__main__":
    main()
