"""
Pre-freeze power of the PRIMARY statistic (round-4), on exact Model M.

P1 (the signed primary):   Bhat := mean over DISJOINT training windows of
        (beta_hat_T - beta_0) * kappa * sigma_B * T / s ,      beta_0 = 1 KNOWN
Model M / Prop 1:  E[Bhat] -> chi * g1 / 2 .   OP1-only (beta known): identically 0.

This statistic is available for the first time in this programme because beta_0 is
structurally pinned, so `e` is EXACT rather than the nested-window proxy round 3 had
to use.  It is a FIRST moment, so it is not trivially non-negative -- round 3's P4
was, and its sign test was near-tautological (99.5 % of the pooled value came from a
per-anchor non-negative quadratic term).

Seeds: explicit integer keys (pair INDEX, not len() or hash()), so every draw is
reproducible and no two pairs share a stream.
"""
import json
import os
import sys

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
sys.path.insert(0, HERE)
from powercheck import sim_model_m, chi_inn_for                  # noqa: E402

G1 = 10.758257848201532
SEED = 20260812
R = 1500
T = 504

# (tag, n_heldout, kappa_inf, s, sigma_B, chi_hat)  -- all measured, screening only
CASES = [
    ("SPY_IVV",  2502, 0.04150, 0.00170, 0.01100, -0.035),
    ("SPY_VOO",  2399, 0.03940, 0.00160, 0.01100, -0.056),
    ("VTI_SCHB", 2502, 0.02230, 0.00200, 0.01130, +0.018),
    ("MDY_IJH",  2502, 0.02440, 0.00140, 0.01240, -0.118),
    ("Z_ZG",     1659, 0.02200, 0.02880, 0.02430, -0.205),
    ("EEM_IEMG", 2076, 0.00654, 0.00980, 0.01190, +0.371),
    ("HEI_HEIA", 2502, 0.00815, 0.06990, 0.01800, -0.202),
    ("GOOG_GOOGL", 2502, 0.00490, 0.01140, 0.01700, -0.006),
]


def bhat(rng, n_h, T, kap, s, sB, ci):
    PA, PB, _ = sim_model_m(rng, n_h, kap, s, sB, ci)
    vals = []
    for st in range(0, n_h - T + 1, T):          # DISJOINT windows only
        y, z = PA[st:st + T], PB[st:st + T]
        zc = z - z.mean()
        vals.append((zc @ (y - y.mean()) / (zc @ zc) - 1.0) * kap * sB * T / s)
    return float(np.mean(vals)), len(vals)


def main():
    out = {"seed": SEED, "R": R, "T": T, "g1": G1, "pairs": {}}
    print(f"{'pair':12s} {'Theta':>6s} {'chi':>7s} {'E[B] limit':>11s} "
          f"{'sim mean':>9s} {'sim sd':>8s} {'attn':>6s} {'n_win':>5s} {'z':>7s}")
    zs = []
    for idx, (tag, n_h, kap, s, sB, chi) in enumerate(CASES):
        ci = chi_inn_for(chi, kap, s, sB, seed=SEED + 7)
        vals = np.empty(R)
        for r in range(R):
            rng = np.random.default_rng([SEED, 101, idx, r])
            vals[r], nw = bhat(rng, n_h, T, kap, s, sB, ci)
        lim = chi * G1 / 2
        z = vals.mean() / vals.std()
        zs.append(z)
        out["pairs"][tag] = {"Theta": kap * T, "chi": chi, "limit": lim,
                             "sim_mean": float(vals.mean()),
                             "sim_sd": float(vals.std()),
                             "attenuation": float(vals.mean() / lim) if lim else None,
                             "n_disjoint_windows": nw, "z": float(z)}
        print(f"{tag:12s} {kap*T:6.1f} {chi:+7.3f} {lim:11.3f} {vals.mean():9.4f} "
              f"{vals.std():8.4f} "
              f"{(vals.mean()/lim if lim else float('nan')):6.3f} {nw:5d} {z:+7.3f}")
    zp = float(np.sqrt(np.sum(np.array(zs) ** 2)))
    power = float(norm.cdf(zp - 1.96) + norm.cdf(-zp - 1.96))
    out["pooled_z"] = zp
    out["pooled_power_5pct_two_sided"] = power
    print(f"\npooled |z| over the {len(CASES)}-pair panel = {zp:.2f}")
    print(f"pooled power at two-sided 5 %            = {power:.3f}   "
          f"(this repo's validation gates require >= 0.80)")
    with open(os.path.join(RES, "statpower.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("wrote results/statpower.json")


if __name__ == "__main__":
    main()
