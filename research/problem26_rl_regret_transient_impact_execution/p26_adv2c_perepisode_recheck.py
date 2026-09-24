"""Adversarial 2c: exp2 showed an isolated per-episode z = -3.98 (OW a=0.7, k=35, R=300). Recheck with R=40000 and
several seeds at k in {35, 1194, 1604}: is the exact recursion right at the per-episode level?"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *
m, sig_tau = 10, 1.0
g0, G = 1.0, ow_kernel(1.0, 0.7, m)
Gam, L = build_kernel(g0, G)
ex = exact_sgd_regret(Gam, sig_tau, np.ones(m) / m, 2000)
out = []
for seed in range(6):
    rng = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence(9100 + seed).spawn(1)[0]))
    per, cum, meta = simulate_sgd_R(rng, Gam, L, g0, sig_tau, 1700, 40000, record=[35, 1194, 1604])
    for k in (35, 1194, 1604):
        out.append(dict(seed=seed, k=k, z=float((per[k][0] - ex["R"][k - 1]) / per[k][1]), sim=per[k][0], exact=float(ex["R"][k - 1])))
    print(seed, {o["k"]: round(o["z"], 2) for o in out if o["seed"] == seed}, flush=True)
zs = np.array([o["z"] for o in out])
print("mean z", zs.mean(), "sd", zs.std(ddof=1), "n", len(zs))
json.dump(dict(rows=out, mean_z=float(zs.mean()), sd_z=float(zs.std(ddof=1))), open(os.path.join(os.path.dirname(__file__), "results", "p26_adv2c_perepisode_recheck.json"), "w"), indent=1)
