"""
Problem 19 applied bridge, steps 4-5: the real chain-cost duality bound, its
semi-static hedge, the naive benchmarks, and the sanity checks.

Experiments
  E1  grid convergence of the model-free band [inf, sup] for the locally
      capped/floored cliquet, martingale cone, method-A marginals
  E2  duality gap (primal vs pathwise semi-static dual) at every grid size
  E3  DEGENERATE SANITY CHECK: a payoff that is a single quoted vanilla at one
      maturity -- the LP band must collapse to that option's own price, and that
      price must land inside the option's real quoted bid/ask
  E4  naive benchmark: Black-Scholes with piecewise-constant forward vol matched
      to each maturity's own ATM implied vol (MC), against the model-free band
  E5  the semi-static hedge itself: static vanilla portfolios lambda_i at the
      quoted maturities plus the adapted dynamic rule H; verified to dominate
      the payoff on EVERY path of the discrete space, at cost equal to the bound
  E6  robustness: method-B marginals; supermartingale vs martingale cone;
      cap/floor sensitivity; a forward-start call
"""

import json
import os
import sys
import time

import numpy as np

from p19b_inspect import RES, load_chain, parse_options
from p19b_lp import (build_drift_rows, build_marginal_rows, cliquet_cost,
                     forward_start_cost, mot_dual, mot_primal,
                     path_index_arrays, path_states, vanilla_cost)
from p19b_marginals import (SELECTION, build_common_grid, density_B,
                            exact_mean_fix, load_slices, project_barycentric)

SPOT = 7674.3701
CAP, FLOOR = 0.05, -0.05

OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def make_marginals(thetas, n, slices=None, method="A"):
    grid = build_common_grid(thetas, n)
    qs, moved = [], []
    for i, th in enumerate(thetas):
        if method == "A":
            q = project_barycentric(th, grid)
        else:
            q, _ = density_B(slices[i], grid)
        q, d = exact_mean_fix(q, grid)
        qs.append(q)
        moved.append(d)
    return grid, qs, moved


def band(states, qs, cost, martingale=True):
    hi = mot_primal(states, qs, cost, martingale=martingale)
    lo = mot_primal(states, qs, -np.asarray(cost), martingale=martingale)
    return hi, lo


# ------------------------------------------------------------------------ E1/E2
def e1_e2(slices, thetas, F, ns):
    log("=" * 96)
    log("E1/E2  MODEL-FREE BAND FOR THE 4-PERIOD LOCALLY CAPPED/FLOORED CLIQUET")
    log("=" * 96)
    log(f"  payoff  sum_{{i=1..4}} min({CAP:+.2f}, max({FLOOR:+.2f}, S_(T_i)/S_(T_(i-1)) - 1))")
    log(f"  maturities {[s['expiry'] for s in slices]}, S_(T_0) = spot = {SPOT}")
    log(f"  {'n':>4}{'paths':>9}{'rows':>8}{'sup':>12}{'inf':>12}{'width':>10}"
        f"{'dual(sup)':>12}{'gap':>11}{'wall_s':>9}")
    rows = []
    for n in ns:
        grid, qs, moved = make_marginals(thetas, n)
        states = [grid] * len(thetas)
        cost = cliquet_cost(states, F, CAP, FLOOR)
        t0 = time.time()
        hi, lo = band(states, qs, cost)
        du = mot_dual(states, qs, cost)
        w = time.time() - t0
        if not (hi["ok"] and lo["ok"] and du["ok"]):
            log(f"  {n:>4}  FAILED  hi={hi.get('status')} lo={lo.get('status')} "
                f"dual={du.get('status')}")
            continue
        r = dict(n=len(grid), n_paths=hi["n_paths"], n_rows=hi["n_rows"],
                 sup=hi["value"], inf=-lo["value"], width=hi["value"] + lo["value"],
                 dual_sup=du["value"], gap=du["value"] - hi["value"], wall=w,
                 mean_fix_mass=moved)
        rows.append(r)
        log(f"  {len(grid):>4}{hi['n_paths']:>9}{hi['n_rows']:>8}{hi['value']:>12.6f}"
            f"{-lo['value']:>12.6f}{hi['value']+lo['value']:>10.6f}"
            f"{du['value']:>12.6f}{du['value']-hi['value']:>11.2e}{w:>9.1f}")
    OUT["E1_E2"] = rows
    return rows


# --------------------------------------------------------------------------- E3
def e3_degenerate(slices, thetas, F, n, i_mat=2):
    """
    The LP evaluated on a payoff that is a SINGLE quoted vanilla at one maturity
    must collapse: sup = inf = mu_i((x-kappa)^+), and that value must sit inside
    the real quoted bid/ask of the actual SPX option at that strike.
    """
    log()
    log("=" * 96)
    log("E3  DEGENERATE SANITY CHECK -- does the LP reproduce a QUOTED option price?")
    log("=" * 96)
    grid, qs, _ = make_marginals(thetas, n)
    states = [grid] * len(thetas)
    sl = slices[i_mat]
    Fi, Di = sl["F"], sl["D"]
    log(f"  maturity {sl['expiry']} (dte {sl['dte']}), F = {Fi:.2f}, D = {Di:.5f}")
    log(f"  {'K':>8}{'kappa':>8}{'LP sup':>12}{'LP inf':>12}{'->price':>11}"
        f"{'mkt bid':>10}{'mkt ask':>10}{'inside?':>9}{'err/hs':>9}")
    res = []
    quotes = {round(q["K"], 4): q for q in sl["quotes"]}
    Ks = [K for K in sorted(quotes) if 0.93 * Fi <= K <= 1.07 * Fi]
    for K in Ks[:: max(1, len(Ks) // 6)][:6]:
        q = quotes[K]
        kap = K / Fi
        cost = vanilla_cost(states, i_mat + 1, kap, cp=q["cp"])
        hi, lo = band(states, qs, cost)
        if not (hi["ok"] and lo["ok"]):
            continue
        price = Di * Fi * hi["value"]
        hs = max(0.5 * (q["ask"] - q["bid"]), 0.025)
        inside = q["bid"] <= price <= q["ask"]
        r = dict(K=K, cp=q["cp"], kappa=kap, lp_sup=hi["value"], lp_inf=-lo["value"],
                 collapse=hi["value"] + lo["value"], price=price,
                 bid=q["bid"], ask=q["ask"], inside=bool(inside),
                 err_halfspreads=float((price - q["mid"]) / hs))
        res.append(r)
        log(f"  {K:>8.0f}{kap:>8.4f}{hi['value']:>12.7f}{-lo['value']:>12.7f}"
            f"{price:>11.3f}{q['bid']:>10.2f}{q['ask']:>10.2f}"
            f"{'YES' if inside else 'no':>9}{(price-q['mid'])/hs:>9.2f}")
    collapse = max(abs(r["collapse"]) for r in res) if res else None
    log(f"  max |sup - inf| over the six strikes = {collapse:.3e}  "
        f"(must be 0: a single-maturity vanilla is a STATIC hedge, so the")
    log(f"   model-free band has to collapse to a point)")
    log(f"  {sum(r['inside'] for r in res)}/{len(res)} LP prices inside the real quoted bid/ask")
    OUT["E3_degenerate"] = dict(expiry=sl["expiry"], n=len(grid), rows=res,
                                max_collapse=collapse)
    return res


# --------------------------------------------------------------------------- E4
def e4_benchmark(slices, thetas, F, npaths=4_000_000, seed=20260822):
    """
    The practitioner's benchmark: Black-Scholes with PIECEWISE-CONSTANT forward
    volatility calibrated so that each selected maturity's own ATM implied vol is
    matched exactly.  Priced by Monte Carlo with antithetics.  This model matches
    four numbers off the surface; the LP band uses the whole surface.
    """
    log()
    log("=" * 96)
    log("E4  NAIVE BENCHMARK -- Black-Scholes, piecewise-constant vol on the ATM term structure")
    log("=" * 96)
    Ts = np.array([s["T"] for s in slices])
    atm = []
    for th in thetas:
        a, b, rho, m, s = th
        atm.append(np.sqrt((a + b * (rho * (0 - m) + np.sqrt(m * m + s * s)))))
    w_atm = np.array(atm) ** 2                     # total variance at k = 0
    fwd_var = np.diff(np.concatenate([[0.0], w_atm]))
    log(f"  ATM total variance w_i    : {np.round(w_atm, 6).tolist()}")
    log(f"  forward variance per leg  : {np.round(fwd_var, 6).tolist()}")
    if np.any(fwd_var <= 0):
        log("  WARNING: non-monotone ATM total variance -> negative forward variance")
    log(f"  implied ATM vols          : {[f'{100*v/np.sqrt(t):.2f}%' for v, t in zip(atm, Ts)]}")
    fwd_vol = np.sqrt(np.maximum(fwd_var, 0.0))
    rng = np.random.default_rng(seed)
    half = npaths // 2
    Z = rng.standard_normal((half, len(Ts)))
    Z = np.concatenate([Z, -Z], axis=0)
    Fa = np.asarray(F)
    ratio = Fa[1:] / Fa[:-1]
    R = ratio[None, :] * np.exp(-0.5 * fwd_var[None, :] + fwd_vol[None, :] * Z) - 1.0
    pay = np.minimum(CAP, np.maximum(FLOOR, R)).sum(axis=1)
    est, se = float(pay.mean()), float(pay.std(ddof=1) / np.sqrt(npaths))
    log(f"  BS cliquet value = {est:.6f}  (MC s.e. {se:.2e}, {npaths:,} antithetic paths)")
    OUT["E4_bs_benchmark"] = dict(atm_vols=[float(v) for v in atm],
                                  fwd_var=[float(v) for v in fwd_var],
                                  value=est, se=se, npaths=npaths, seed=seed)
    return est, se


# --------------------------------------------------------------------------- E5
def e5_hedge(slices, thetas, F, n):
    """Extract and independently verify the semi-static superhedge."""
    log()
    log("=" * 96)
    log("E5  THE SEMI-STATIC SUPERHEDGE THAT ATTAINS THE UPPER BOUND")
    log("=" * 96)
    grid, qs, _ = make_marginals(thetas, n)
    states = [grid] * len(thetas)
    cost = cliquet_cost(states, F, CAP, FLOOR)
    hi = mot_primal(states, qs, cost)
    du = mot_dual(states, qs, cost)
    if not du["ok"]:
        log("  dual failed: " + str(du.get("status")))
        return None
    x = du["x"]
    nm = du["nmarg"]
    z = x[0]
    lam = []
    off = 1
    for j, s in enumerate(states):
        lam.append(x[off:off + len(s)])
        off += len(s)
    H = x[off:]

    # independent pathwise verification of the domination constraint
    sizes = [len(s) for s in states]
    idx = path_index_arrays(sizes)
    Ad, _, _ = build_drift_rows(states, sizes, idx, 1.0)
    Am, _, _ = build_marginal_rows(sizes, idx)
    lam_flat = np.concatenate(lam)
    hedge = z + Am.T @ lam_flat + Ad.T @ H
    slack = hedge - cost
    cost_of_hedge = z + sum(float(l @ q) for l, q in zip(lam, qs))
    log(f"  grid n = {len(grid)}, {len(cost):,} paths")
    log(f"  cash z                       = {z:+.8f}")
    log(f"  cost of the hedge  z + sum mu_i(lambda_i) = {cost_of_hedge:.8f}")
    log(f"  LP primal (worst-case value)              = {hi['value']:.8f}")
    log(f"  difference                                = {cost_of_hedge - hi['value']:+.3e}")
    log(f"  pathwise domination  min_path (hedge - payoff) = {slack.min():+.3e}  "
        f"(must be >= 0)")
    log(f"  paths where the hedge BINDS (slack < 1e-9)     = "
        f"{int(np.sum(slack < 1e-9)):,} / {len(slack):,}")
    log(f"  dynamic rule H: {len(H):,} nodes, range [{H.min():+.4f}, {H.max():+.4f}], "
        f"{int(np.sum(np.abs(H) > 1e-9)):,} nonzero")
    log("  static leg (units of the normalised vanilla payoff basis, per maturity):")
    for j, (s, l) in enumerate(zip(slices, lam)):
        log(f"    {s['expiry']}: mu_i(lambda_i) = {float(lam[j] @ qs[j]):+.6f}  "
            f"lambda range [{l.min():+.5f}, {l.max():+.5f}]")
    OUT["E5_hedge"] = dict(n=len(grid), z=float(z),
                           hedge_cost=float(cost_of_hedge),
                           primal=float(hi["value"]),
                           min_slack=float(slack.min()),
                           n_binding=int(np.sum(slack < 1e-9)),
                           n_paths=int(len(slack)),
                           static_legs=[float(lam[j] @ qs[j]) for j in range(len(qs))],
                           lambda_curves=[[float(v) for v in l] for l in lam],
                           grid=[float(g) for g in grid],
                           H_stats=dict(n=int(len(H)), min=float(H.min()),
                                        max=float(H.max()),
                                        nnz=int(np.sum(np.abs(H) > 1e-9))))
    return du


# --------------------------------------------------------------------------- E6
def e6_robustness(slices, thetas, F, n):
    log()
    log("=" * 96)
    log("E6  ROBUSTNESS")
    log("=" * 96)
    out = {}

    # (a) method-B marginals (no SVI anywhere)
    gA, qA, _ = make_marginals(thetas, n)
    gB, qB, _ = make_marginals(thetas, n, slices=slices, method="B")
    stA, stB = [gA] * len(thetas), [gB] * len(thetas)
    cA = cliquet_cost(stA, F, CAP, FLOOR)
    cB = cliquet_cost(stB, F, CAP, FLOOR)
    hA, lA = band(stA, qA, cA)
    hB, lB = band(stB, qB, cB)
    log("  (a) extraction method")
    log(f"      A (SVI + analytic Breeden-Litzenberger):  [{-lA['value']:.6f}, "
        f"{hA['value']:.6f}]  width {hA['value']+lA['value']:.6f}")
    log(f"      B (direct arbitrage-free fit, no SVI)  :  [{-lB['value']:.6f}, "
        f"{hB['value']:.6f}]  width {hB['value']+lB['value']:.6f}")
    out["method"] = dict(A=[-lA["value"], hA["value"]], B=[-lB["value"], hB["value"]])

    # (b) supermartingale cone (attempts 1-7's default) vs martingale cone
    hS, lS = band(stA, qA, cA, martingale=False)
    log("  (b) cone")
    log(f"      K = {{0}}  (martingale, correct for a forward-normalised index): "
        f"[{-lA['value']:.6f}, {hA['value']:.6f}]")
    if hS["ok"] and lS["ok"]:
        log(f"      K = R_-   (supermartingale, attempts 1-7's default)         : "
            f"[{-lS['value']:.6f}, {hS['value']:.6f}]")
        out["cone"] = dict(martingale=[-lA["value"], hA["value"]],
                           supermartingale=[-lS["value"], hS["value"]])
    else:
        log(f"      K = R_- : sup {hS.get('status')} / inf {lS.get('status')}")
        out["cone"] = dict(martingale=[-lA["value"], hA["value"]],
                           supermartingale_status=[hS.get("status"), lS.get("status")])

    # (c) cap/floor sensitivity
    log("  (c) cap/floor sensitivity (martingale cone, method A)")
    caps = []
    for cap, flo in [(0.02, -0.02), (0.05, -0.05), (0.10, -0.10), (0.05, -1.0)]:
        c = cliquet_cost(stA, F, cap, flo)
        h, l = band(stA, qA, c)
        caps.append(dict(cap=cap, floor=flo, inf=-l["value"], sup=h["value"],
                         width=h["value"] + l["value"]))
        log(f"      cap {cap:+.2f} floor {flo:+.2f}: [{-l['value']:+.6f}, {h['value']:+.6f}]"
            f"   width {h['value']+l['value']:.6f}")
    out["cap_floor"] = caps

    # (d) forward-start ATM call T1 -> T2
    log("  (d) forward-start ATM call  (S_(T_2)/S_(T_1) - 1)^+   [a 2-maturity chain payoff]")
    c = forward_start_cost(stA, F, 1, 2, 1.0)
    h, l = band(stA, qA, c)
    log(f"      model-free band: [{-l['value']:.6f}, {h['value']:.6f}]  "
        f"width {h['value']+l['value']:.6f}")
    out["forward_start"] = dict(inf=-l["value"], sup=h["value"])
    OUT["E6_robustness"] = out
    return out


def main():
    ns = [int(a) for a in sys.argv[1:]] or [8, 10, 12, 14, 16, 18, 20]
    slices = load_slices()
    thetas = [s["svi"]["theta"] for s in slices]
    F = [SPOT] + [s["F"] for s in slices]
    t0 = time.time()
    e1_e2(slices, thetas, F, ns)
    nfix = min(max(ns), 16)
    e3_degenerate(slices, thetas, F, nfix)
    e4_benchmark(slices, thetas, F)
    e5_hedge(slices, thetas, F, nfix)
    e6_robustness(slices, thetas, F, nfix)
    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log(f"\ntotal wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, "bound_results.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "bound_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
