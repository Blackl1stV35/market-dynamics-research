"""
Calibration sweep: confirm the ETP implementation reproduces the paper's own
Theorem 5 (E[R_T] = O(T^(2/3))) before trusting any comparison against a
candidate improvement. Runs ETP on several oblivious M_t designs and several F's,
fits the log-log slope of mean regret vs T, and dumps results to JSON.
"""
import json
import time
import numpy as np
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from p21_common import make_F, m_ramp, m_block, m_fast_oscillation, m_constant, regret
from p21_algorithms import etp

T_VALUES = [1000, 2500, 6000, 15000, 35000, 80000]
N_SEEDS = 12

M_DESIGNS = {
    "ramp": lambda T: m_ramp(T),
    "block8": lambda T: m_block(T, 8),
    "fast_osc": lambda T: m_fast_oscillation(T),
    "constant": lambda T: m_constant(T, 0.5),
}

F_DESIGNS = ["beta22", "beta2020"]

results = {}
t_start = time.time()
for f_kind in F_DESIGNS:
    cdf, sampler = make_F(f_kind)
    for m_name, m_fn in M_DESIGNS.items():
        key = f"{f_kind}__{m_name}"
        mean_regrets = []
        for T in T_VALUES:
            M = m_fn(T)
            regs = []
            for s in range(N_SEEDS):
                rng = np.random.default_rng(1000 * s + T)
                B, A = etp(cdf, sampler, M, rng)
                regs.append(regret(cdf, B, A, M))
            mean_regrets.append(float(np.mean(regs)))
        # log-log slope fit (only over T where mean regret > 0, else slope undefined)
        logT = np.log(T_VALUES)
        pos = [r > 0 for r in mean_regrets]
        if sum(pos) >= 3:
            logR = np.log([r for r, p in zip(mean_regrets, pos) if p])
            logT_pos = np.array([lt for lt, p in zip(logT, pos) if p])
            slope, intercept = np.polyfit(logT_pos, logR, 1)
        else:
            slope, intercept = float("nan"), float("nan")
        results[key] = {
            "T_values": T_VALUES,
            "mean_regret": mean_regrets,
            "loglog_slope": float(slope),
        }
        print(f"{key}: mean_regret={mean_regrets}  slope={slope:.3f}")

print("total time", time.time() - t_start)
os.makedirs(os.path.join(os.path.dirname(__file__), "results"), exist_ok=True)
with open(os.path.join(os.path.dirname(__file__), "results", "p21_calibration.json"), "w") as f:
    json.dump(results, f, indent=2)
