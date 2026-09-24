"""Adversarial round 1b -- the m=5 case in round 1 showed z ~ -2.5..-3.1 (sim below exact). Re-test with
20x more replicates, several independent seeds, odd and even m, to decide chance vs. a real discrepancy
between the simulator and the exact covariance recursion."""
import json, os, sys, time
import numpy as np
from scipy.linalg import toeplitz
sys.path.insert(0, os.path.dirname(__file__))
import p26_common as C
OUT = os.path.join(os.path.dirname(__file__), "results")
res = []
for m in (3, 5, 7, 4, 6):
    rowg = np.array([1.5] + [0.5 * 0.6 ** l * np.cos(0.9 * l) for l in range(1, m)])
    Gam = toeplitz(rowg); g0 = rowg[0]; G = rowg[1:]
    Gam2, L = C.build_kernel(g0, G)
    assert np.allclose(Gam, Gam2)
    for seed in (1, 2, 3):
        rng = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence(7000 + 10 * m + seed).spawn(1)[0]))
        K, R = 600, 20000
        per, cum, meta = C.simulate_sgd_R(rng, Gam, L, g0, 0.5, K, R, record=[10, 100, 600])
        ex = C.exact_sgd_regret(Gam, 0.5, np.ones(m) / m, K, mu0=meta["mu0"], k0=meta["k0"])
        cumex = np.cumsum(ex["R"])
        z = {k: float((cum[k][0] - cumex[k - 1]) / cum[k][1]) for k in cum}
        res.append(dict(m=m, seed=seed, z=z, sim={k: cum[k][0] for k in cum}, exact={k: float(cumex[k - 1]) for k in cum}))
        print(m, seed, {k: round(v, 2) for k, v in z.items()}, flush=True)
zs = np.array([[r["z"][k] for k in (10, 100, 600)] for r in res])
summary = dict(mean_z=float(zs.mean()), sd_z_across_runs=float(zs[:, 2].std(ddof=1)), n=len(res),
               odd_m_mean_z=float(np.mean([r["z"][600] for r in res if r["m"] % 2 == 1])),
               even_m_mean_z=float(np.mean([r["z"][600] for r in res if r["m"] % 2 == 0])))
print(summary)
json.dump(dict(rows=res, summary=summary), open(os.path.join(OUT, "p26_adv1b_odd_m_recheck.json"), "w"), indent=1)
