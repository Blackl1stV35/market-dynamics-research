"""
Problem 7 / OP1 attempt 2 -- a clean test of the ADIABATIC HYPOTHESIS (H3) alone.

Theorem 7 has two separable ingredients:

   (1) the ADIABATIC MODEL: at calendar time t the traded spread X_hat = X - e P^B earns
       the frozen-policy rate kappa s Phi(A_hat, m_hat + (e/s)(P^B_t - P^B_0); c);
   (2) the EXPANSION of that model to leading order in 1/Theta and lambda = kappa tau/Theta^2,
       which produces the constants A, B, C.

p7_hr_rate_mc.py R1 evaluates (1) exactly and compares it with (2); p7_hr_dynamic_channel.py
isolates (2)'s dynamic constant.  Neither tests (1) itself.  Comparing a direct trading Monte
Carlo against the *expansion* conflates the two: at Theta = 100, kappa tau = 100 the expansion
parameter is lambda = 1e-2, where the dynamic channel's leading term is already known (from
p7_hr_dynamic_channel.py) to over-state the loss by ~29%.

So this script runs, at IDENTICAL parameters:

   R1  the adiabatic model, evaluated exactly through OP1 Lemma 1's closed form,
   R2  a direct trading Monte Carlo of the actual threshold strategy on the actual path,

and compares them to each other.  Both are differenced against a beta-KNOWN arm (OP1 attempt
1's setting) computed the same way, so the start-up transient and the discrete-monitoring bias
-- which the adiabatic model does not contain at all -- largely cancel:

   R1 statistic:  shortfall(EG) - shortfall(beta known)
   R2 statistic:  -(PnL_A - PnL_B) / (tau Pi_tilde*)

If (H3) holds, these agree.  Any gap is the adiabatic approximation error.

Run:  python p7_hr_adiabatic_test.py
"""
import json
import os
import numpy as np

import op1_core as OC
from p7_hr_rate_mc import train_stats, rate_semi_exact, direct_trading, predicted

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "p7_hr_adiabatic_test_results.json")
SEED = 31337_20260809


def main():
    rng = np.random.default_rng(SEED)
    kappa, sigma, sigma_B = 1.0, 1.0, 1.0
    s = sigma / np.sqrt(2.0 * kappa)
    res = {"cells": []}

    # c, chi, Theta, kappa_tau, kappa*Delta(train), dt_trade, n_rep_R1, n_rep_R2
    cells = [
        (0.3, 0.0, 100.0, 100.0, 0.05, 0.005, 60000, 60000),   # lambda = 1e-2
        (0.3, 0.0, 100.0, 25.0, 0.05, 0.005, 60000, 60000),    # lambda = 2.5e-3
        (0.3, 0.0, 400.0, 100.0, 0.05, 0.005, 40000, 40000),   # lambda = 6.25e-4
        (0.3, 0.5, 100.0, 100.0, 0.05, 0.005, 60000, 60000),   # lambda = 1e-2, chi != 0
        # --- added 2026-08-10: the chi != 0 arm of (H3) was previously tested ONLY at
        #     lambda = 1e-2, where it fails by 9.8%.  These two cells drive lambda down at
        #     fixed chi to separate "(H3) fails for correlated legs" from "(H3) fails when
        #     the displacement is large", which the single old cell cannot distinguish.
        (0.3, 0.5, 100.0, 25.0, 0.05, 0.005, 60000, 60000),    # lambda = 2.5e-3, chi = 0.5
        (0.3, 0.5, 400.0, 100.0, 0.05, 0.005, 40000, 40000),   # lambda = 6.25e-4, chi = 0.5
    ]
    print("Adiabatic-hypothesis test: the SAME statistic computed two ways.")
    print("  R1 = adiabatic model, exact Phi        R2 = direct trading Monte Carlo")
    print("  statistic = hedge-ratio-only shortfall = (EG arm) - (beta-known arm)\n")
    for c, chi, Theta, ktau, kD, dtt, nr1, nr2 in cells:
        c_tilde = c * s
        lam = ktau / Theta ** 2
        p = predicted(c, chi, Theta, ktau, kD)

        # ---- R1: the adiabatic model, evaluated exactly
        st = train_stats(kappa, sigma, sigma_B, chi, Theta / kappa, kD / kappa, nr1, rng)
        rEG, seEG, nbad = rate_semi_exact(st, c, ktau, kappa)
        rB0, seB0, _ = rate_semi_exact(st, c, ktau, kappa, arm="beta0")
        r1_stat = rB0 - rEG                       # = shortfall(EG) - shortfall(beta known)
        r1_se = np.sqrt(seEG ** 2 + seB0 ** 2)    # conservative (they are positively correlated)

        # ---- R2: the real thing
        m, cov, N = direct_trading(kappa, sigma, sigma_B, chi, c_tilde, Theta / kappa,
                                   ktau / kappa, kD / kappa, dtt / kappa, nr2, rng)
        tau = ktau / kappa
        Pi_t = kappa * s * OC.Pi_star(c)
        denom = tau * Pi_t
        r2_stat = (m["B"] - m["A"]) / denom
        r2_se = np.sqrt((cov["AA"] + cov["BB"] - 2 * cov["AB"]) / N) / denom
        rC = m["C"] / denom
        rB = m["B"] / denom
        r2_op1 = (m["C"] - m["B"]) / denom
        r2_op1_se = np.sqrt((cov["BB"] + cov["CC"] - 2 * cov["BC"]) / N) / denom

        gap = r2_stat - r1_stat
        gap_se = np.sqrt(r1_se ** 2 + r2_se ** 2)
        row = {"c": c, "chi": chi, "Theta": Theta, "kappa_tau": ktau, "lambda": lam,
               "kappa_Delta": kD, "dt_trade": dtt, "n_rep_R1": nr1, "n_rep_R2": N,
               "R1_hedge_only": r1_stat, "R1_se": r1_se,
               "R2_hedge_only": r2_stat, "R2_se": r2_se,
               "R2_over_R1": r2_stat / r1_stat,
               "gap": gap, "gap_se": gap_se, "gap_z": gap / gap_se,
               "leading_order_pred": p["shortfall_static"] + p["shortfall_dynamic"],
               "R1_over_leading": r1_stat / (p["shortfall_static"] + p["shortfall_dynamic"]),
               "R2_oracle_arm": rC, "R2_beta_known_arm": rB,
               "R2_OP1_own_channel": r2_op1, "R2_OP1_own_se": r2_op1_se,
               "OP1_own_pred": p["shortfall_own"], "underflow_cells": nbad}
        res["cells"].append(row)
        print(f"c={c} chi={chi:+.1f} Theta={Theta:.0f} k*tau={ktau:.0f} "
              f"lambda={lam:.2e}  (n_R1={nr1}, n_R2={N})")
        print(f"    leading-order prediction (A,B,C expansion) : {row['leading_order_pred']:.6f}")
        print(f"    R1  adiabatic model, exact                 : {r1_stat:.6f} +- {r1_se:.6f}"
              f"   ({row['R1_over_leading']:.4f} x leading order)")
        print(f"    R2  direct trading Monte Carlo             : {r2_stat:.6f} +- {r2_se:.6f}"
              f"   ({r2_stat/r1_stat:.4f} x R1)")
        print(f"    gap (R2 - R1) = {gap:+.6f} +- {gap_se:.6f}   z = {gap/gap_se:+.2f}"
              f"   <-- this is the (H3) error")
        print(f"    [sanity: oracle arm R/Pi* = {rC:.5f} (start-up + monitoring, common); "
              f"OP1 own channel R2 {r2_op1:.6f} vs pred {p['shortfall_own']:.6f}]",
              flush=True)
        print()

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
