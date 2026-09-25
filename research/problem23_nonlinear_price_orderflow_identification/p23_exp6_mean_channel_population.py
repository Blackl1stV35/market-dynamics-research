"""
Problem 23, Experiment 6 -- deterministic (no Monte Carlo noise) check of the referee's
finding 2 (regime-mean channel).  Population moments of the EXACT quadratic system under
independent Gaussian shocks are computed by 2-D Gauss-Hermite quadrature (n = 90 nodes per
axis, weights of non-converged / far-tail nodes are set to 0 and reported), then the same
single-scale pipeline as exp5 part 2 is applied to those population moments:

    (b,c) from the two regime covariance matrices (Rigobon least squares), then
    (p,q) from the regime difference of the means with the leading-order formula
        E[x] = (c p Var x + q Var y)/gamma ,   E[y] = (p Var x + b q Var y)/gamma .

This separates the finite-e bias of the procedure from the sampling noise of exp5.
Run: python p23_exp6_mean_channel_population.py
Output: results/p23_exp6_mean_channel_population.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p23_exp5_referee_recheck_montecarlo import (  # noqa: E402
    solve_curved, rigobon_fit, pq_from_means, draw_gauss, Acc, BATCH, B, C, P, Q, OUT_DIR)


def population_moments(e, su, sv, n=90):
    z, w = np.polynomial.hermite_e.hermegauss(n)
    w = w / np.sqrt(2 * np.pi)
    U, V = np.meshgrid(np.sqrt(su) * z, np.sqrt(sv) * z, indexing="ij")
    W = np.outer(w, w)
    x, y, ok = solve_curved(e * U.ravel(), e * V.ravel())
    W = W.ravel().copy()
    # nodes whose Newton solve did not converge, or that jumped far from the linear (local) branch, get weight 0
    x0 = (C * e * U.ravel() + e * V.ravel()) / (1 - B * C)
    branch_ok = np.abs(x - x0) < 0.5 * (np.abs(x0) + 5 * e)
    keep = ok & branch_ok
    dropped_weight = float(W[~keep].sum())
    x, y, W = x[keep], y[keep], W[keep]
    W = W / W.sum()
    Ex, Ey = (W * x).sum(), (W * y).sum()
    Vx = (W * (x - Ex) ** 2).sum()
    Vy = (W * (y - Ey) ** 2).sum()
    Cxy = (W * (x - Ex) * (y - Ey)).sum()
    return np.array([Ex, Ey]), np.array([[Vx, Cxy], [Cxy, Vy]]), dropped_weight


def mc_replications(e, regs, nrep=6, nb=8, entropy=20260926):
    """independent Monte Carlo replications (seed stream different from exp5) of the full single-scale pipeline"""
    ss = np.random.SeedSequence(entropy).spawn(nrep * len(regs) * nb)
    it = iter(ss)
    rows = []
    for _ in range(nrep):
        accs = [Acc(), Acc()]
        for s, (su, sv) in enumerate(regs):
            for _b in range(nb):
                r = np.random.default_rng(next(it))
                u, v = draw_gauss(BATCH, su, sv, r)
                x, y, ok = solve_curved(e * u, e * v)
                accs[s].add(x[ok], y[ok])
        covs = [a.cov() for a in accs]
        means = [a.mean() for a in accs]
        sol, _n = rigobon_fit(covs)
        ph, qh = pq_from_means(sol[0], sol[1], means, covs)
        rows.append([sol[0], sol[1], ph, qh])
    rows = np.array(rows)
    return {"e": e, "n_per_regime_per_replication": nb * BATCH, "replications": nrep,
            "mean(b,c,p,q)": rows.mean(axis=0).tolist(),
            "sd_across_replications(b,c,p,q)": rows.std(axis=0, ddof=1).tolist(),
            "se_of_mean(b,c,p,q)": (rows.std(axis=0, ddof=1) / np.sqrt(nrep)).tolist(),
            "replication_rows(b,c,p,q)": rows.tolist()}


def main():
    regs = [(1.0, 1.3), (2.2, 0.6)]
    out = {"true(b,c,p,q)": [B, C, P, Q], "regimes(su,sv)": regs, "quadrature_nodes_per_axis": 90, "per_e": []}
    for e in (0.06, 0.05, 0.04, 0.03, 0.02, 0.015, 0.01, 0.0075, 0.005):
        means, covs, dropped = [], [], []
        for su, sv in regs:
            m, cv, dw = population_moments(e, su, sv)
            means.append(m)
            covs.append(cv)
            dropped.append(dw)
        sol, nroots = rigobon_fit(covs)
        bh, ch = sol[0], sol[1]
        ph, qh = pq_from_means(bh, ch, means, covs)
        ptrue_bc = pq_from_means(B, C, means, covs)
        out["per_e"].append({
            "e": e, "b_hat": bh, "c_hat": ch, "p_hat": ph, "q_hat": qh,
            "p_hat_using_true_bc": ptrue_bc[0], "q_hat_using_true_bc": ptrue_bc[1],
            "rel_err_p": (ph - P) / abs(P), "rel_err_q": (qh - Q) / abs(Q),
            "rel_err_over_e2_p": (ph - P) / abs(P) / e**2, "rel_err_over_e2_q": (qh - Q) / abs(Q) / e**2,
            "dropped_quadrature_weight": dropped,
        })
        print(e, ph, qh, dropped, flush=True)
    out["mc_replications_independent_seeds"] = mc_replications(0.03, regs)
    print(out["mc_replications_independent_seeds"]["mean(b,c,p,q)"], out["mc_replications_independent_seeds"]["se_of_mean(b,c,p,q)"])
    with open(os.path.join(OUT_DIR, "p23_exp6_mean_channel_population.json"), "w") as fh:
        json.dump(out, fh, indent=2)


if __name__ == "__main__":
    main()
