"""
Problem 7 / OP1 attempt 2 -- numerical test of THEOREM 9 (self-protection, restated).

Theorem 9 is the only major claim of attempt2_hedgeratio.md with no numerical support: it is
argued analytically from Levy's downcrossing theorem and the oscillation of Brownian motion.
This script tests its three parts directly, by trading the actual threshold strategy on the
actual contaminated path for a fixed hedge-ratio error.

Setting.  Fix a realisation of the training data, i.e. fix e (hence the wander volatility) and
fix the plug-in half-width H.  The traded signal is

        V_t = X_t + w_t ,      dX = -kappa X dt + sigma dW  (stationary),
                               w  = a driftless BM with volatility  v = d * s
                                    ( d := |e| sigma_B / s , in units of s per sqrt(time) )

which is exactly X_hat - mu_hat once mu_hat is absorbed (Theorem 9 conditions on the training
draw, so mu_hat is a constant offset and is set to 0 WLOG).  d = 0 reproduces attempt 1.

CLAIMS UNDER TEST.

  (9a) SIGN SURVIVES.  Every band alternation banks exactly 2H - c_tilde > 0, so cumulative
       PnL is strictly increasing along the hitting times and PnL(tau) -> +infinity a.s.
       Test: E[PnL(tau)] increasing in tau without bound, and P(PnL(tau) > 0) -> 1.

  (9b) RATE DOES NOT SURVIVE.  N(tau) ~ L_tau/H with L_tau the local time of the wander, so
       N(tau) = Theta(sqrt(tau)) and PnL(tau)/tau -> 0 like tau^{-1/2}.
       Test: PnL(tau)/sqrt(tau) -> const  (equivalently log-log slope of PnL(tau)/tau -> -1/2),
       CONTRASTED against the d = 0 control where PnL(tau)/tau -> Pi~* > 0.

  (9c) DRAWDOWN DOES NOT SURVIVE.  The interim mark-to-market of the open position has
       infimum -infinity a.s.  Test: E[worst open-position mark-to-market over [0,tau]] grows
       like sqrt(tau) rather than saturating (it saturates for d = 0).

Everything is measured at several tau from ONE simulated path per replication, by checkpointing
-- so the tau-comparisons share random numbers and the discrete-monitoring bias is common.

Run:  python p7_hr_theorem9_mc.py
"""
import json
import os

import numpy as np
from scipy.special import dawsn
from scipy.optimize import brentq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_theorem9_mc_results.json")
SEED = 90909_20260810
BGK = 0.5825971579390106                      # -zeta(1/2)/sqrt(2 pi)


def a_star(c):
    f = lambda a: 2 * a - 2 * np.sqrt(2) * dawsn(a / np.sqrt(2)) - c
    hi = 1.0
    while f(hi) < 0:
        hi *= 2
    return brentq(f, 1e-12, hi, xtol=1e-15, rtol=8.9e-16)


def Pi_star(c):
    return np.sqrt(2.0 / np.pi) * np.exp(-a_star(c) ** 2 / 2)


def run(kappa, sigma, c, d, kappa_tau_max, kdt, n_rep, checkpoints, rng, chunk=2000):
    """Trade V = X + w with a frozen band +-H; checkpoint the statistics."""
    s = sigma / np.sqrt(2 * kappa)
    c_tilde = c * s
    dt = kdt / kappa
    n_steps = int(round(kappa_tau_max / kdt))
    ed = np.exp(-kappa * dt)
    sd_ou = sigma * np.sqrt((1 - np.exp(-2 * kappa * dt)) / (2 * kappa))
    v = d * s                                          # wander volatility
    sd_w = v * np.sqrt(dt)
    # total local diffusion of V, used for the Broadie-Glasserman-Kou barrier widening
    sd_tot = np.sqrt(sigma ** 2 + v ** 2) * np.sqrt(dt)
    H = s * a_star(c) + BGK * sd_tot
    ck_steps = [int(round(kt / kdt)) for kt in checkpoints]

    acc = {kt: {"pnl": 0.0, "pnl2": 0.0, "n": 0.0, "pos_frac": 0.0, "dd": 0.0, "dd2": 0.0,
                "reps": 0.0} for kt in checkpoints}
    done = 0
    while done < n_rep:
        b = min(chunk, n_rep - done)
        X = rng.standard_normal(b) * s
        w = np.zeros(b)
        V = X + w
        pos = np.zeros(b)
        pnl = np.zeros(b)
        nrev = np.zeros(b)
        entryV = np.zeros(b)                            # V at the time the position was opened
        mtm_min = np.zeros(b)                           # worst open-position mark-to-market
        step = 0
        for kt, ns in zip(checkpoints, ck_steps):
            while step < ns:
                X = X * ed + sd_ou * rng.standard_normal(b)
                w = w + sd_w * rng.standard_normal(b)
                Vn = X + w
                pnl += pos * (Vn - V)
                mtm = pos * (Vn - entryV)
                mtm_min = np.minimum(mtm_min, np.where(pos != 0.0, mtm, 0.0))
                newpos = np.where(Vn >= H, -1.0, np.where(Vn <= -H, 1.0, pos))
                flip = newpos != pos
                pnl -= (c_tilde / 2.0) * np.abs(newpos - pos)
                nrev += flip
                entryV = np.where(flip, Vn, entryV)
                pos = newpos
                V = Vn
                step += 1
            a = acc[kt]
            a["pnl"] += float(pnl.sum()); a["pnl2"] += float((pnl ** 2).sum())
            a["n"] += float(nrev.sum())
            a["pos_frac"] += float((pnl > 0).sum())
            a["dd"] += float(mtm_min.sum()); a["dd2"] += float((mtm_min ** 2).sum())
            a["reps"] += b
        done += b

    out = []
    for kt in checkpoints:
        a = acc[kt]
        R = a["reps"]
        m = a["pnl"] / R
        se = np.sqrt(max(a["pnl2"] / R - m * m, 0.0) / R)
        dd = a["dd"] / R
        ddse = np.sqrt(max(a["dd2"] / R - dd * dd, 0.0) / R)
        tau = kt / kappa
        out.append({"kappa_tau": kt, "PnL": m, "PnL_se": se, "PnL_over_tau": m / tau,
                    "PnL_over_sqrt_tau": m / np.sqrt(tau),
                    "rate_over_oracle": m / tau / (kappa * s * Pi_star(c)),
                    "n_reversals": a["n"] / R, "frac_PnL_positive": a["pos_frac"] / R,
                    "worst_mtm": dd, "worst_mtm_se": ddse,
                    "worst_mtm_over_sqrt_tau": dd / np.sqrt(tau)})
    return {"H": H, "c_tilde": c_tilde, "band_edge_margin_2H_minus_c": 2 * H - c_tilde,
            "s": s, "wander_vol": v, "rows": out}


def loglog_slope(x, y):
    x, y = np.log(np.asarray(x, float)), np.log(np.abs(np.asarray(y, float)))
    return float(np.polyfit(x, y, 1)[0])


def main():
    rng = np.random.default_rng(SEED)
    kappa, sigma, c = 1.0, 1.0, 0.3
    kdt = 0.01
    cps = [25, 50, 100, 200, 400, 800, 1600, 3200, 6400]
    res = {"c": c, "kappa_dt": kdt, "checkpoints": cps, "arms": {}}
    print("Theorem 9 test.  V = X + w,  X ~ OU(kappa=1, sigma=1),  w = BM with vol d*s")
    print(f"c = {c},  kappa*dt = {kdt},  Pi* = {Pi_star(c):.6f}\n")
    for d, n_rep in ((0.0, 6000), (0.05, 6000), (0.10, 6000)):
        r = run(kappa, sigma, c, d, cps[-1], kdt, n_rep, cps, rng)
        res["arms"][f"{d:.2f}"] = r
        print(f"--- d = |e| sigma_B / s = {d}   (H = {r['H']:.5f}, "
              f"2H - c~ = {r['band_edge_margin_2H_minus_c']:.5f} > 0)")
        print(f"    {'k*tau':>7} {'E[PnL]':>10} {'PnL/tau':>10} {'/oracle':>9} "
              f"{'PnL/sqrt(tau)':>14} {'#rev':>8} {'P(PnL>0)':>9} {'worst MtM':>10} "
              f"{'MtM/sqrt(t)':>12}")
        for row in r["rows"]:
            print(f"    {row['kappa_tau']:>7} {row['PnL']:>10.4f} {row['PnL_over_tau']:>10.6f} "
                  f"{row['rate_over_oracle']:>9.4f} {row['PnL_over_sqrt_tau']:>14.5f} "
                  f"{row['n_reversals']:>8.1f} {row['frac_PnL_positive']:>9.4f} "
                  f"{row['worst_mtm']:>10.4f} {row['worst_mtm_over_sqrt_tau']:>12.5f}")
        tail = r["rows"][4:]
        sl_rate = loglog_slope([x["kappa_tau"] for x in tail], [x["PnL_over_tau"] for x in tail])
        sl_dd = loglog_slope([x["kappa_tau"] for x in tail], [x["worst_mtm"] for x in tail])
        r["loglog_slope_rate_tail"] = sl_rate
        r["loglog_slope_drawdown_tail"] = sl_dd
        print(f"    log-log slope over the last 5 points:  d log(PnL/tau)/d log tau = "
              f"{sl_rate:+.4f}   (Thm 9b predicts -1/2; d = 0 predicts 0)")
        print(f"                                           d log|worst MtM|/d log tau = "
              f"{sl_dd:+.4f}   (Thm 9c predicts +1/2; d = 0 predicts 0)\n", flush=True)

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
