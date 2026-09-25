"""
Second-referee-round check (2026-09-25) of ONE disputed number: the ETP / CR-ETP mean-regret
ratio at T=80,000 on the four constant / fast_osc rows.

Why: the note quoted the 12-seed rerun range "3.3-5.1" as the fresh range, and the second
referee's independent implementation (paper timing, disjoint seeds, 12 seeds) reported
4.1-6.9. CR-ETP's seed-to-seed standard error is large (se 8-10 on means of 25-65), so a
single 12-seed ratio is uncertain by roughly +-15-30%. This script adds one more disjoint
seed set with the SAME code (p21_algorithms.etp / cr_etp, unchanged) and pools it with the
rerun's per-seed values in results/p21_referee_rerun.json (seeds [424242, s, T]).

New seeds: default_rng([313131, s, 80000]), s = 0..11 (disjoint from the stored 1000*s+T
seeds, from [424242, s, T], and from the first referee's 7001+ seeds). T=80000 only.
Only this one T is run (the rest of the T grid is not re-run).
Output: results/p21_referee2_ratio_check.json. Run ONE python process at a time.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p21_common import make_F, m_fast_oscillation, m_constant, regret
from p21_algorithms import etp, cr_etp

T = 80000
N_SEEDS = 12
BASE = 313131
N_BOOT = 2000
HERE = os.path.dirname(__file__)

_M = {"constant": lambda T: m_constant(T, 0.5), "fast_osc": lambda T: m_fast_oscillation(T)}

prev = json.load(open(os.path.join(HERE, "results", "p21_referee_rerun.json")))
rng_boot = np.random.default_rng(2026)
out = {}
t0 = time.time()
for f_kind in ("beta22", "beta2020"):
    cdf, sampler = make_F(f_kind)
    for m_name, m_fn in _M.items():
        M = m_fn(T)
        e = np.zeros(N_SEEDS)
        c = np.zeros(N_SEEDS)
        for s in range(N_SEEDS):
            seq = [BASE, s, T]
            B1, A1 = etp(cdf, sampler, M, np.random.default_rng(seq))
            e[s] = regret(cdf, B1, A1, M)
            B2, A2 = cr_etp(cdf, sampler, M, np.random.default_rng(seq))
            c[s] = regret(cdf, B2, A2, M)
        key = f"{f_kind}__{m_name}"
        # previous rerun per-seed values at the last T (index -1 of T_values)
        pe = np.array(prev[key]["etp_per_seed"][-1])
        pc = np.array(prev[key]["cr_per_seed"][-1])
        assert prev[key]["T_values"][-1] == T
        d = e - c
        pool_e = np.concatenate([e, pe])
        pool_c = np.concatenate([c, pc])
        rat = []
        n = len(pool_e)
        for _ in range(N_BOOT):
            ie = rng_boot.integers(0, n, n)
            ic = rng_boot.integers(0, n, n)
            den = pool_c[ic].mean()
            if den > 0:
                rat.append(pool_e[ie].mean() / den)
        rat = np.array(rat)
        out[key] = {
            "T": T, "seed_scheme": f"default_rng([{BASE}, s, {T}])", "n_seeds": N_SEEDS,
            "etp_per_seed": e.tolist(), "cr_per_seed": c.tolist(),
            "etp_mean": float(e.mean()), "etp_se": float(e.std(ddof=1) / np.sqrt(N_SEEDS)),
            "cr_mean": float(c.mean()), "cr_se": float(c.std(ddof=1) / np.sqrt(N_SEEDS)),
            "ratio_new_set": float(e.mean() / c.mean()),
            "paired_z_new_set": float(d.mean() / (d.std(ddof=1) / np.sqrt(N_SEEDS))),
            "ratio_previous_rerun_set": float(pe.mean() / pc.mean()),
            "pooled_24_seed_ratio": float(pool_e.mean() / pool_c.mean()),
            "pooled_24_seed_ratio_boot90": [float(np.percentile(rat, 5)), float(np.percentile(rat, 95))],
            "pooled_etp_mean": float(pool_e.mean()), "pooled_cr_mean": float(pool_c.mean()),
            "pooled_cr_se": float(pool_c.std(ddof=1) / np.sqrt(n)),
        }
        r = out[key]
        print(key, "new set: ETP %.1f+-%.1f CR %.1f+-%.1f ratio %.2f z %.1f | prev-rerun ratio %.2f | pooled24 ratio %.2f %s | t=%.0fs" % (
            r["etp_mean"], r["etp_se"], r["cr_mean"], r["cr_se"], r["ratio_new_set"], r["paired_z_new_set"],
            r["ratio_previous_rerun_set"], r["pooled_24_seed_ratio"], np.round(r["pooled_24_seed_ratio_boot90"], 2).tolist(),
            time.time() - t0), flush=True)
        with open(os.path.join(HERE, "results", "p21_referee2_ratio_check.json"), "w") as f:
            json.dump(out, f, indent=1)
print("total time", time.time() - t0)
