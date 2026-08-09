"""
Problem 7 / OP1 attempt 2 -- tables for notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md

All numbers here are deterministic functions of the exact constants g1..g5 and of OP1
attempt 1's Q(c), Psi'(c), phi_s, phi_mu.  Nothing here is Monte Carlo.

    A(c,kD)      = Q(c)[ (1/4) Psi'(c)^2 phi_s(kD) + phi_mu(kD) ]          (OP1 Thm 3)
    B(c,chi,kD)  = Q(c)[ Gamma0 + 2 Gamma1 ] = Q(c)[ 2 phi_mu(kD)(1-chi^2) + (g2 + g1) chi^2 ]
                   (g2 = 2, so the chi^2 coefficient is 12.758, NOT g1 = 10.758; see the
                    erratum in section 8 of the note.  gammas() below and the identity_check
                    field have always used the correct right-hand side.)
    C(c,chi,kD)  = Q(c) Gamma2 / 2,  Gamma2 = (1-chi^2) g1 phi_mu(kD) + chi^2 g3/4

    R(T,tau)/Pi~* = 1 - (A + B)/Theta - C (kappa tau)/Theta^2 + h.o.t.,   Theta = kappa T

    break-even span at relative tolerance delta over a trading horizon tau:
        Theta*(delta, kappa tau) = [ (A+B) + sqrt( (A+B)^2 + 4 delta C kappa tau ) ] / (2 delta)
"""
import json
import os
import numpy as np
import op1_core as OC

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_tables_results.json")
G1, G2, G3, G4, G5 = 10.75825784820153, 2.0, 197.1291381329655, 37.53561312480432, 3.374354567000453


def channels(c, chi, kD=0.0):
    Q = OC.Qcurv(c)
    pm = float(OC.phi_mu(kD))
    A = OC.A_rel(c, kD)
    Gam0 = (1 - chi ** 2) * pm * G2 + chi ** 2 / 4 * G4
    Gam1 = chi ** 2 / 2 * G5
    Gam2 = (1 - chi ** 2) * pm * G1 + chi ** 2 / 4 * G3
    return {"Q": Q, "A": A, "B": Q * (Gam0 + 2 * Gam1), "C": Q * Gam2 / 2,
            "Gamma0": Gam0, "Gamma1": Gam1, "Gamma2": Gam2,
            "Gamma0_plus_2Gamma1": Gam0 + 2 * Gam1,
            "identity_check": Gam0 + 2 * Gam1 - ((1 - chi ** 2) * pm * G2 + chi ** 2 * (G2 + G1))}


def theta_star(delta, A, B, C, kappa_tau):
    """Smallest Theta with 1 - (A+B)/Theta - C kappa_tau/Theta^2 >= 1 - delta."""
    AB = A + B
    return (AB + np.sqrt(AB ** 2 + 4.0 * delta * C * kappa_tau)) / (2.0 * delta)


def main():
    res = {}

    print("=" * 100)
    print("T1.  The three constants, continuous record (kappa*Delta -> 0)")
    print("=" * 100)
    print(f"{'c':>6} {'a*':>8} {'Q':>8} {'A (OP1)':>10} {'B chi=0':>10} {'B/A':>7} "
          f"{'C chi=0':>10} {'B chi=.5':>10} {'B chi=.8':>10} {'C chi=.8':>10}")
    t1 = []
    for c in (0.01, 0.05, 0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 20.0):
        z0 = channels(c, 0.0)
        z5 = channels(c, 0.5)
        z8 = channels(c, 0.8)
        row = {"c": c, "a_star": OC.a_star(c), "Q": z0["Q"], "A": z0["A"],
               "B_chi0": z0["B"], "C_chi0": z0["C"], "B_chi05": z5["B"], "C_chi05": z5["C"],
               "B_chi08": z8["B"], "C_chi08": z8["C"], "B_over_A_chi0": z0["B"] / z0["A"]}
        t1.append(row)
        print(f"{c:>6} {row['a_star']:>8.4f} {z0['Q']:>8.4f} {z0['A']:>10.4f} "
              f"{z0['B']:>10.4f} {row['B_over_A_chi0']:>7.4f} {z0['C']:>10.4f} "
              f"{z5['B']:>10.4f} {z8['B']:>10.4f} {z8['C']:>10.4f}")
    res["T1_constants"] = t1
    print("\n  B/A is bounded below by 2/1.2216 = 1.6372 (Cor 5 of attempt 1 bounds A/Q <= 1.2216)")
    print(f"  and B/A -> 2/1 = 2 as c -> 0 and as c -> infinity (both give A/Q -> 1).")

    print()
    print("=" * 100)
    print("T2.  chi-dependence at c = 0.3 (a realistic cost), continuous record")
    print("=" * 100)
    print(f"{'chi':>6} {'Gamma0':>9} {'Gamma1':>9} {'G0+2G1':>9} {'2+g1 chi^2':>11} "
          f"{'Gamma2':>9} {'A':>8} {'B':>9} {'C':>9} {'(A+B)/A':>9}")
    t2 = []
    for chi in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99):
        z = channels(0.3, chi)
        ident = G2 + G1 * chi ** 2
        t2.append({"chi": chi, **{k: z[k] for k in
                                  ("Gamma0", "Gamma1", "Gamma2", "Gamma0_plus_2Gamma1",
                                   "A", "B", "C")},
                   "identity_rhs": ident, "identity_err": z["Gamma0_plus_2Gamma1"] - ident})
        print(f"{chi:>6.2f} {z['Gamma0']:>9.4f} {z['Gamma1']:>9.4f} "
              f"{z['Gamma0_plus_2Gamma1']:>9.4f} {ident:>11.4f} {z['Gamma2']:>9.4f} "
              f"{z['A']:>8.4f} {z['B']:>9.4f} {z['C']:>9.4f} {(z['A']+z['B'])/z['A']:>9.4f}")
    res["T2_chi"] = t2
    print(f"\n  max |Gamma0 + 2 Gamma1 - (2 + g1 chi^2)| over the table = "
          f"{max(abs(r['identity_err']) for r in t2):.3e}   (the exact identity g4/4+g5=g2+g1)")

    print()
    print("=" * 100)
    print("T3.  Break-even training span Theta* = kappa T*, delta = 10%, c = 0.3")
    print("=" * 100)
    t3 = []
    print(f"{'chi':>6} {'k*tau':>8} {'OP1 A/delta':>12} {'(A+B)/delta':>13} "
          f"{'Theta* full':>13} {'x OP1':>8} {'dyn share':>11}")
    for chi in (0.0, 0.5, 0.8):
        z = channels(0.3, chi)
        for ktau in (0.0, 10.0, 100.0, 1000.0, 10000.0):
            th = theta_star(0.10, z["A"], z["B"], z["C"], ktau)
            op1 = z["A"] / 0.10
            dyn = z["C"] * ktau / th ** 2
            t3.append({"chi": chi, "kappa_tau": ktau, "Theta_star": th, "OP1_only": op1,
                       "static_only": (z["A"] + z["B"]) / 0.10, "dyn_share_of_delta": dyn / 0.10})
            print(f"{chi:>6.1f} {ktau:>8.0f} {op1:>12.2f} {(z['A']+z['B'])/0.10:>13.2f} "
                  f"{th:>13.2f} {th/op1:>8.2f} {dyn/0.10:>11.3f}")
    res["T3_breakeven"] = t3

    print()
    print("=" * 100)
    print("T4.  How long may a frozen hedge ratio be traded?  kappa*tau_max such that the")
    print("     DYNAMIC term alone eats a fraction delta2 of the oracle rate")
    print("        kappa tau_max = delta2 Theta^2 / C")
    print("=" * 100)
    t4 = []
    print(f"{'chi':>6} {'Theta':>8} {'C':>9} " + "".join(f"{'d2='+str(d):>12}"
                                                        for d in (0.01, 0.05, 0.10)))
    for chi in (0.0, 0.5, 0.8):
        z = channels(0.3, chi)
        for Theta in (50.0, 100.0, 400.0, 1600.0):
            row = {"chi": chi, "Theta": Theta, "C": z["C"]}
            line = f"{chi:>6.1f} {Theta:>8.0f} {z['C']:>9.4f} "
            for d2 in (0.01, 0.05, 0.10):
                kt = d2 * Theta ** 2 / z["C"]
                row[f"ktau_max_{d2}"] = kt
                row[f"ratio_to_Theta_{d2}"] = kt / Theta
                line += f"{kt:>12.1f}"
            t4.append(row)
            print(line + f"    (k*tau_max/Theta at d2=5%: {row['ratio_to_Theta_0.05']:.2f})")
    res["T4_frozen_horizon"] = t4

    print()
    print("=" * 100)
    print("T5.  Worked calibrations (same five spreads as attempt 1 section 7), delta = 10%,")
    print("     trading horizon tau = training span T (i.e. kappa tau = Theta at the solution)")
    print("=" * 100)
    t5 = []
    print(f"{'half-life':>10} {'sig/day':>8} {'c~(bp)':>8} {'c':>7} {'A':>7} {'B':>7} "
          f"{'C':>8} {'T* OP1':>9} {'T* +HR stat':>12} {'T* full':>9}")
    for hl, sig, ctil_bp in ((5, 0.01, 5), (5, 0.01, 20), (5, 0.01, 50),
                             (21, 0.01, 20), (1, 0.01, 20)):
        kappa = np.log(2.0) / hl
        s = sig / np.sqrt(2.0 * kappa)
        c = (ctil_bp * 1e-4) / s
        z = channels(c, 0.0)
        T_op1 = z["A"] / 0.10 / kappa
        T_stat = (z["A"] + z["B"]) / 0.10 / kappa
        # self-consistent: trade for as long as you trained, kappa tau = Theta
        AB, C = z["A"] + z["B"], z["C"]
        Th = (AB + C / 0.10 * 0 + np.sqrt(AB ** 2 + 4 * 0.10 * C * 1.0 * 0)) / (2 * 0.10)
        for _ in range(80):                     # fixed point Theta = f(kappa tau = Theta)
            Th = theta_star(0.10, z["A"], z["B"], C, Th)
        T_full = Th / kappa
        t5.append({"half_life_days": hl, "sigma_per_day": sig, "c_tilde_bp": ctil_bp,
                   "c": c, "A": z["A"], "B": z["B"], "C": z["C"],
                   "T_star_OP1_days": T_op1, "T_star_static_days": T_stat,
                   "T_star_full_days": T_full})
        print(f"{hl:>10} {sig*100:>7.1f}% {ctil_bp:>8} {c:>7.4f} {z['A']:>7.3f} "
              f"{z['B']:>7.3f} {z['C']:>8.3f} {T_op1:>9.0f} {T_stat:>12.0f} {T_full:>9.0f}")
    res["T5_calibrations"] = t5
    print("\n  (T* in trading days; 'full' solves Theta = Theta*(delta, kappa tau = Theta),")
    print("   i.e. 'I will trade the frozen hedge ratio for as long as I trained it'.)")

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwritten: {OUT}")


if __name__ == "__main__":
    main()
