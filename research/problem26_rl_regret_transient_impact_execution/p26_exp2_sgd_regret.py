"""Exp 2 -- SGD-R regret: Monte Carlo (explicit quote simulation) vs the EXACT covariance recursion
vs the Theorem-A non-asymptotic bound, on several kernels.  Pre-registered predictions P1, P5(part)."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *

OUT = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(OUT, exist_ok=True)

KMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
R = int(sys.argv[2]) if len(sys.argv) > 2 else 300
m = 10
sig_tau = 1.0

cases = {
    "OW_a0.5_lam1": (1.0, ow_kernel(1.0, 0.5, m)),
    "OW_a0.7_lam1": (1.0, ow_kernel(1.0, 0.7, m)),
    "OW_a0.7_g0=1.5(temp impact)": (1.5, ow_kernel(1.0, 0.7, m)),
    "powerlaw_gamma0.45_g0=1.2": (1.2, powerlaw_kernel(0.4, 0.45, m)),
    "oscillating_g0=1.0": (1.0, 0.6 * 0.8 ** np.arange(1, m) * np.cos(1.3 * np.arange(1, m))),
}
rec_idx = sorted(set(int(v) for v in np.unique(np.round(np.logspace(0, np.log10(KMAX), 40)))))
results = {}
for ci, (name, (g0, G)) in enumerate(cases.items()):
    Gam, L = build_kernel(g0, G)
    ev = np.linalg.eigvalsh(Gam)
    assert ev.min() > 0
    xs = optimum(Gam)
    x1 = np.ones(m) / m
    t0 = time.time()
    ex = exact_sgd_regret(Gam, sig_tau, x1, KMAX)
    cumex = np.cumsum(ex["R"])
    rng = np.random.default_rng(1000 + ci)
    per, cum, meta = simulate_sgd_R(rng, Gam, L, g0, sig_tau, KMAX, R, record=rec_idx)
    rows = []
    for k in rec_idx:
        rows.append(dict(k=k,
                         sim_R=per[k][0], sim_R_se=per[k][1], exact_R=float(ex["R"][k - 1]),
                         sim_cum=cum[k][0], sim_cum_se=cum[k][1], exact_cum=float(cumex[k - 1]),
                         thmA_bound=float(theorem_A_bound(k, ex["R1"], ex["s2"], ex["mu0"], ex["Lam"], ex["k0"]))))
    # least squares slope of exact cumulative regret against ln k on the last two decades
    ks = np.array([r["k"] for r in rows]); cs = np.array([r["exact_cum"] for r in rows])
    sel = ks >= KMAX / 100
    slope_exact = np.polyfit(np.log(ks[sel]), cs[sel], 1)[0]
    cs2 = np.array([r["sim_cum"] for r in rows])
    slope_sim = np.polyfit(np.log(ks[sel]), cs2[sel], 1)[0]
    zmax = max(abs(r["sim_cum"] - r["exact_cum"]) / max(r["sim_cum_se"], 1e-12) for r in rows if r["k"] > 1)
    zper = max(abs(r["sim_R"] - r["exact_R"]) / max(r["sim_R_se"], 1e-12) for r in rows if r["k"] > 1)
    results[name] = dict(g0=g0, m=m, mu_V=ex["mu"], Lam_V=ex["Lam"], kappa=ex["Lam"] / ex["mu"], k0=ex["k0"],
                         s2=ex["s2"], c_asym=ex["c_asym"], s2_over_2mu=ex["s2"] / (2 * ex["mu"]),
                         half_trHinvS=ex["half_trHinvS"], R1=ex["R1"],
                         slope_exact_cum_vs_lnK=slope_exact, slope_sim_cum_vs_lnK=slope_sim,
                         max_abs_z_cum_sim_vs_exact=zmax, max_abs_z_per_sim_vs_exact=zper,
                         bound_over_exact_at_Kmax=float(rows[-1]["thmA_bound"] / rows[-1]["exact_cum"]),
                         rows=rows, seconds=time.time() - t0)
    print(name, "kappa", round(ex["Lam"] / ex["mu"], 2), "c_asym", round(ex["c_asym"], 3),
          "slope_exact", round(slope_exact, 3), "slope_sim", round(slope_sim, 3),
          "zcum", round(zmax, 2), "zper", round(zper, 2),
          "bound/exact", round(rows[-1]["thmA_bound"] / rows[-1]["exact_cum"], 2),
          "t", round(time.time() - t0, 1), flush=True)

json.dump(dict(m=m, sig_tau=sig_tau, KMAX=KMAX, R=R, results=results),
          open(os.path.join(OUT, "p26_exp2_sgd_regret.json"), "w"), indent=1)
