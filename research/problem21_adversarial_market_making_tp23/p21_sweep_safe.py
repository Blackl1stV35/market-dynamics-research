"""
Head-to-head: ETP vs CR-ETP-safe (same T^(2/3) burn-in as ETP, but continues
refining F-hat afterward instead of freezing it). Empirically probes whether it is
ever visibly worse than ETP and whether it improves on returning/oscillating
oblivious sequences. [CORRECTION 2026-09-25: an earlier version of this docstring
called the "never worse" property "Theorem CR-2". No such theorem is proved in the
note; it is an empirical observation only.]
"""
import json
import time
import numpy as np
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from p21_common import make_F, m_ramp, m_block, m_fast_oscillation, m_constant, regret
from p21_algorithms import etp, cr_etp

T_VALUES = [1000, 2500, 6000, 15000, 35000, 80000]
N_SEEDS = 6

M_DESIGNS = {
    "ramp": lambda T: m_ramp(T),
    "block8": lambda T: m_block(T, 8),
    "fast_osc": lambda T: m_fast_oscillation(T),
    "constant": lambda T: m_constant(T, 0.5),
}
F_DESIGNS = ["beta22", "beta2020"]


def fit_slope(T_values, mean_regrets):
    pos = [r > 0 for r in mean_regrets]
    if sum(pos) >= 3:
        logR = np.log([r for r, p in zip(mean_regrets, pos) if p])
        logT_pos = np.log([t for t, p in zip(T_values, pos) if p])
        slope, _ = np.polyfit(logT_pos, logR, 1)
        return float(slope)
    return float("nan")


results = {}
t_start = time.time()
for f_kind in F_DESIGNS:
    cdf, sampler = make_F(f_kind)
    for m_name, m_fn in M_DESIGNS.items():
        key = f"{f_kind}__{m_name}"
        etp_regrets, safe_regrets = [], []
        never_worse_violations = 0
        for T in T_VALUES:
            M = m_fn(T)
            regs_etp, regs_safe = [], []
            for s in range(N_SEEDS):
                seed = 1000 * s + T
                rng1 = np.random.default_rng(seed)
                B1, A1 = etp(cdf, sampler, M, rng1)
                r1 = regret(cdf, B1, A1, M)
                regs_etp.append(r1)

                rng2 = np.random.default_rng(seed)  # paired: identical V,eps draws
                B2, A2 = cr_etp(cdf, sampler, M, rng2, safe_kappa=True)
                r2 = regret(cdf, B2, A2, M)
                regs_safe.append(r2)
                if r2 > r1 + 1e-9:
                    never_worse_violations += 1
            etp_regrets.append(float(np.mean(regs_etp)))
            safe_regrets.append(float(np.mean(regs_safe)))
        slope_etp = fit_slope(T_VALUES, etp_regrets)
        slope_safe = fit_slope(T_VALUES, safe_regrets)
        results[key] = {
            "T_values": T_VALUES,
            "etp_mean_regret": etp_regrets,
            "cr_etp_safe_mean_regret": safe_regrets,
            "etp_loglog_slope": slope_etp,
            "cr_etp_safe_loglog_slope": slope_safe,
            "paired_seed_never_worse_violations": never_worse_violations,
            "paired_seed_total": len(T_VALUES) * N_SEEDS,
        }
        print(f"{key}:")
        print(f"  ETP         regret={etp_regrets}  slope={slope_etp:.3f}")
        print(f"  CR-ETP-safe regret={safe_regrets}  slope={slope_safe:.3f}")
        print(f"  paired-seed violations of 'safe never worse': {never_worse_violations}/{len(T_VALUES)*N_SEEDS}")

print("total time", time.time() - t_start)
os.makedirs(os.path.join(os.path.dirname(__file__), "results"), exist_ok=True)
with open(os.path.join(os.path.dirname(__file__), "results", "p21_safe_comparison.json"), "w") as f:
    json.dump(results, f, indent=2)
