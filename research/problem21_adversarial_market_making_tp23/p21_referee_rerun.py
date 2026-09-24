"""
Referee-round rerun (2026-09-25). Re-runs the ETP vs CR-ETP (small burn-in) comparison
of p21_sweep_comparison.py with DISJOINT seeds (SeedSequence entropy [424242, s, T]
instead of the original integer seeds 1000*s+T), 12 seeds per point (original: 6), and
stores PER-SEED regrets so that standard errors, paired differences, ratios and
bootstrap intervals for the fitted slopes can be reported. Nothing from the original
results/*.json is overwritten; output goes to results/p21_referee_rerun.json.

Instances: the four constant/fast_osc rows the note's headline rests on, plus both ramp
rows (the note's failure-mode claim). Same algorithms, same regret definition.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from p21_common import make_F, m_ramp, m_block, m_fast_oscillation, m_constant, regret, true_optimum_J
from p21_algorithms import etp, cr_etp

T_VALUES = [1000, 2500, 6000, 15000, 35000, 80000]
N_SEEDS = 12
BASE = 424242
N_BOOT = 400

_ALL_M = {
    "constant": lambda T: m_constant(T, 0.5),
    "fast_osc": lambda T: m_fast_oscillation(T),
    "ramp": lambda T: m_ramp(T),
    "block8": lambda T: m_block(T, 8),
}
# Usage: `python p21_referee_rerun.py` runs constant/fast_osc/ramp -> results/p21_referee_rerun.json
#        `python p21_referee_rerun.py block8` runs only the named designs -> results/p21_referee_rerun_block8.json
_ARGS = sys.argv[1:]
M_DESIGNS = {k: _ALL_M[k] for k in (_ARGS if _ARGS else ["constant", "fast_osc", "ramp"])}
OUT_NAME = "p21_referee_rerun.json" if not _ARGS else "p21_referee_rerun_" + "_".join(_ARGS) + ".json"
F_DESIGNS = ["beta22", "beta2020"]


def slope_from_means(T_values, means):
    means = np.asarray(means, dtype=float)
    pos = means > 0
    if pos.sum() >= 3:
        s, _ = np.polyfit(np.log(np.asarray(T_values, dtype=float)[pos]), np.log(means[pos]), 1)
        return float(s)
    return float("nan")


def boot_slope(T_values, per_seed, rng):
    """per_seed: array (n_T, n_seeds). Bootstrap over seeds, independently per T."""
    n_T, n_s = per_seed.shape
    out = []
    for _ in range(N_BOOT):
        means = [per_seed[i, rng.integers(0, n_s, n_s)].mean() for i in range(n_T)]
        out.append(slope_from_means(T_values, means))
    out = np.array(out)
    out = out[np.isfinite(out)]
    if len(out) < 20:
        return [float("nan"), float("nan")], int(len(out))
    return [float(np.percentile(out, 5)), float(np.percentile(out, 95))], int(len(out))


results = {}
t0 = time.time()
for f_kind in F_DESIGNS:
    cdf, sampler = make_F(f_kind)
    for m_name, m_fn in M_DESIGNS.items():
        key = f"{f_kind}__{m_name}"
        etp_ps = np.zeros((len(T_VALUES), N_SEEDS))
        cr_ps = np.zeros((len(T_VALUES), N_SEEDS))
        for i, T in enumerate(T_VALUES):
            M = m_fn(T)
            for s in range(N_SEEDS):
                seq = [BASE, s, T]
                B1, A1 = etp(cdf, sampler, M, np.random.default_rng(seq))
                etp_ps[i, s] = regret(cdf, B1, A1, M)
                B2, A2 = cr_etp(cdf, sampler, M, np.random.default_rng(seq))
                cr_ps[i, s] = regret(cdf, B2, A2, M)
        brng = np.random.default_rng(99)
        e_mean, c_mean = etp_ps.mean(1), cr_ps.mean(1)
        e_se = etp_ps.std(1, ddof=1) / np.sqrt(N_SEEDS)
        c_se = cr_ps.std(1, ddof=1) / np.sqrt(N_SEEDS)
        d = etp_ps - cr_ps
        ci_e, ne = boot_slope(T_VALUES, etp_ps, brng)
        ci_c, nc = boot_slope(T_VALUES, cr_ps, brng)
        # bootstrap ratio ETP/CR-ETP at the largest T
        last_e, last_c = etp_ps[-1], cr_ps[-1]
        ratios = []
        for _ in range(N_BOOT):
            ie = brng.integers(0, N_SEEDS, N_SEEDS)
            ic = brng.integers(0, N_SEEDS, N_SEEDS)
            den = last_c[ic].mean()
            if den > 0:
                ratios.append(last_e[ie].mean() / den)
        ratios = np.array(ratios)
        _, _, Jstar = true_optimum_J(cdf, 0.5)
        results[key] = {
            "T_values": T_VALUES,
            "n_seeds": N_SEEDS,
            "seed_scheme": f"default_rng([{BASE}, s, T])",
            "etp_per_seed": etp_ps.tolist(),
            "cr_per_seed": cr_ps.tolist(),
            "etp_mean": e_mean.tolist(),
            "etp_se": e_se.tolist(),
            "cr_mean": c_mean.tolist(),
            "cr_se": c_se.tolist(),
            "etp_median": np.median(etp_ps, 1).tolist(),
            "cr_median": np.median(cr_ps, 1).tolist(),
            "paired_diff_etp_minus_cr_mean": d.mean(1).tolist(),
            "paired_diff_se": (d.std(1, ddof=1) / np.sqrt(N_SEEDS)).tolist(),
            "etp_slope": slope_from_means(T_VALUES, e_mean),
            "etp_slope_boot90": ci_e,
            "cr_slope": slope_from_means(T_VALUES, c_mean),
            "cr_slope_boot90": ci_c,
            "ratio_at_Tmax": float(e_mean[-1] / c_mean[-1]) if c_mean[-1] > 0 else float("nan"),
            "ratio_at_Tmax_boot90": [float(np.percentile(ratios, 5)), float(np.percentile(ratios, 95))]
            if len(ratios) > 20 else [float("nan"), float("nan")],
            "constant_M_deterministic_burnin_floor_at_Tmax": float(np.ceil(np.sqrt(T_VALUES[-1])) * Jstar)
            if m_name == "constant" else None,
        }
        print(key, "| ETP mean", np.round(e_mean, 1).tolist(), "slope %.3f" % results[key]["etp_slope"],
              ci_e, "| CR mean", np.round(c_mean, 1).tolist(), "slope %.3f" % results[key]["cr_slope"], ci_c,
              "| ratio@Tmax %.2f" % results[key]["ratio_at_Tmax"], results[key]["ratio_at_Tmax_boot90"],
              "| t=%.0fs" % (time.time() - t0), flush=True)
        with open(os.path.join(os.path.dirname(__file__), "results", OUT_NAME), "w") as f:
            json.dump(results, f, indent=1)
print("total time", time.time() - t0)
