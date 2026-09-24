"""Adversarial round 2b -- re-test the cost-accounting identity E[shortfall] = 0.5 x'Gamma x for the OW simulator with
several fresh seeds (round 2 showed one z = -2.2 out of four)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import importlib.util
spec = importlib.util.spec_from_file_location("adv2src", os.path.join(os.path.dirname(__file__), "p26_adv2_independent_market.py"))
src = open(os.path.join(os.path.dirname(__file__), "p26_adv2_independent_market.py")).read()
# import only the Market class and gamma_from_kind (skip the experiment body)
head = src.split("# --------------------------------------------------------------------------- 1. cost accounting check")[0]
ns = {"__file__": os.path.join(os.path.dirname(__file__), "p26_adv2_independent_market.py")}
exec(compile(head, "adv2_head", "exec"), ns)
Market, gamma_from_kind, mkrng = ns["Market"], ns["gamma_from_kind"], ns["mkrng"]
m = 8
out = []
for seed in range(10):
    for kind in ("OW",):
        mk = Market("OW", m, 0.4, g0=1.3, lam=1.3, a=0.65)
        Gam = gamma_from_kind(mk)
        rng = mkrng(8100 + seed)
        for tag in ("palindromic", "generic"):
            x = rng.standard_normal(m)
            if tag == "palindromic":
                x = 0.5 * (x + x[::-1])
            x = x - x.mean() + 1.0 / m
            Rn = 400000
            q, sf = mk.run(rng, np.tile(x, (Rn, 1)))
            target = 0.5 * x @ Gam @ x
            se = sf.std(ddof=1) / np.sqrt(Rn)
            out.append(dict(seed=seed, sched=tag, z=float((sf.mean() - target) / se), rel_err=float((sf.mean() - target) / target)))
zs = np.array([o["z"] for o in out])
summary = dict(n=len(out), mean_z=float(zs.mean()), sd_z=float(zs.std(ddof=1)), max_abs_z=float(np.abs(zs).max()),
               mean_rel_err=float(np.mean([o["rel_err"] for o in out])))
print(summary)
json.dump(dict(rows=out, summary=summary), open(os.path.join(os.path.dirname(__file__), "results", "p26_adv2b_accounting_recheck.json"), "w"), indent=1)
