"""
Deliverable tables for OP1 + two external cross-checks.

  X1  the shortfall constant A(c) and its two asymptotic regimes
  X2  break-even spans: the asymptotic  kappa T* = A(c)/delta  vs the EXACT (Gaussian-limit)
      break-even obtained by inverting  R(kappa T)/Pi* = 1 - delta
  X3  cross-check against Amaral (2026, arXiv:2608.00885), "Optimal Trading of Microstructure
      Mean Reversion", whose optimal half-width solves  theta*(theta* - phi) = s^2, i.e.
      a D(a) = 1 in the present notation -- which is exactly the LARGE-COST asymptotic of the
      exact Bertram condition  c = 2a - 2 D(a),  since  D(a) = 1/a + 1/a^3 + O(a^{-5}).
  X4  worked calibration examples (half-life / cost / vol -> required calendar span)
"""
import json
import os
import numpy as np
from scipy.optimize import brentq

from op1_core import (a_star, D, Pi_star, Qcurv, Psi_prime, A_rel, R_over_oracle_gauss,
                      break_even_kappaT)

out = {}

print("X1  the shortfall constant A(c)   [continuous record, kappa*Delta -> 0]")
print("    R = Pi~*(c) [ 1 - A(c)/(kappa T) + O(T^-2) ],   c = c_tilde / s,  s = sigma/sqrt(2 kappa)")
print(f"    {'c':>8} {'a*(c)':>10} {'D*':>9} {'Q=a*/D*':>9} {'Psi_prime':>10} {'A(c)':>10} "
      f"{'1+(4/9)a*^2':>12} {'2+c^2/4':>10}")
rows = []
for c in (0.0, 0.001, 0.01, 0.05, 0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 50.0):
    a = a_star(c)
    d = a - c / 2 if c > 0 else 0.0
    rows.append({"c": c, "a_star": a, "D_star": d, "Q": float(Qcurv(c)),
                 "Psi_prime": float(Psi_prime(c)), "A": float(A_rel(c)),
                 "small_c_approx": 1 + 4 * a * a / 9, "large_c_approx": 2 + c * c / 4})
    print(f"    {c:8.3f} {a:10.5f} {d:9.5f} {Qcurv(c):9.4f} {Psi_prime(c):10.5f} "
          f"{A_rel(c):10.4f} {1+4*a*a/9:12.4f} {2+c*c/4:10.4f}")
out["X1_A_of_c"] = rows

print("\n    CHANNEL SPLIT.  A = Q*[ Psi'^2/4 (the s-hat channel)  +  1 (the mu-hat channel) ].")
grid = np.concatenate([np.linspace(1e-6, 6, 60001), np.linspace(6, 400, 40001)])
psis = np.array([Psi_prime(x) for x in grid])
i = int(np.argmax(psis))
print(f"      sup_c Psi'(c) = {psis[i]:.6f}  attained at c = {grid[i]:.4f}")
print(f"      => the s-hat channel contributes at most Psi'^2/4 = {psis[i]**2/4:.4f} of the")
print(f"         mu-hat channel, i.e. at most {100*psis[i]**2/4/(1+psis[i]**2/4):.1f}% of A(c),")
print("         AT EVERY COST LEVEL.  Estimating the long-run MEAN is the binding constraint,")
print("         not estimating the reversion speed.")
out["X1b_channel_split"] = {"sup_Psi_prime": float(psis[i]), "argmax_c": float(grid[i]),
                            "max_s_channel_share": float(psis[i] ** 2 / 4 / (1 + psis[i] ** 2 / 4))}

print("\n    sampling-frequency factors  phi_s(x)=x coth x,  phi_mu(x)=(x/2)coth(x/2), x=kappa*Delta")
from op1_core import phi_s, phi_mu
for x in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0):
    print(f"      kappa*Delta={x:5.2f}:  phi_s={float(phi_s(x)):7.4f}  phi_mu={float(phi_mu(x)):7.4f}"
          f"   A(1.0, kD)={A_rel(1.0, x):7.4f}")

print("\nX2  break-even spans.  kappa T*(delta) : smallest span with R >= (1-delta) Pi~*.")
print("    'asympt' = A(c)/delta ;  'exact' = inversion of the Gaussian-limit R (no 1/T expansion)")
print(f"    {'c':>7} {'delta':>7} {'asympt kT*':>11} {'exact kT*':>10} {'ratio':>7} "
      f"{'T* (yrs), t_half=5d':>20}")
rows = []
for c in (0.3, 1.0, 3.0, 8.0):
    for delta in (0.02, 0.05, 0.10, 0.25):
        asym = A_rel(c) / delta
        try:
            ex = break_even_kappaT(c, delta)
        except Exception:
            ex = float("nan")
        # 5-trading-day half-life -> kappa = ln2/5 per day; 252 trading days per year
        kappa_day = np.log(2) / 5.0
        yrs = ex / kappa_day / 252.0
        rows.append({"c": c, "delta": delta, "kT_asymptotic": float(asym), "kT_exact": float(ex),
                     "ratio": float(ex / asym), "years_if_halflife_5d": float(yrs)})
        print(f"    {c:7.2f} {delta:7.2f} {asym:11.2f} {ex:10.2f} {ex/asym:7.3f} {yrs:20.2f}")
out["X2_break_even"] = rows

print("\nX3  cross-check vs Amaral (2026, arXiv:2608.00885):  their  theta*(theta*-phi)=s^2")
print("    <=>  a(a - c/2) = 1  <=>  a D_A(a) = 1 with D_A(a):=1/a, vs exact D(a)=sqrt2 F(a/sqrt2)")
print(f"    {'c':>8} {'a* exact':>10} {'a* Amaral':>10} {'rel diff':>10} {'Pi* exact':>11} "
      f"{'Pi* Amaral':>11} {'rel diff':>10}")
rows = []
for c in (0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0):
    ae = a_star(c)
    aa = (c + np.sqrt(c * c + 16.0)) / 4.0          # root of a(a-c/2)=1
    pe = Pi_star(c)
    pa = np.sqrt(2 / np.pi) * np.exp(-aa * aa / 2)
    rows.append({"c": c, "a_exact": ae, "a_amaral": float(aa), "rel_a": float(abs(aa / ae - 1)),
                 "Pi_exact": float(pe), "Pi_amaral": float(pa), "rel_Pi": float(abs(pa / pe - 1))})
    print(f"    {c:8.2f} {ae:10.5f} {aa:10.5f} {abs(aa/ae-1):10.2e} {pe:11.4e} {pa:11.4e} "
          f"{abs(pa/pe-1):10.2e}")
print("    => the two threshold equations agree to O(c^-2) relative; Amaral's closed form is the")
print("       large-cost asymptotic of the exact Bertram optimum (and is exact for the profit-rate")
print("       FORM Pi* = sqrt(2/pi) exp(-a^2/2), which holds at either threshold definition).")
out["X3_amaral_crosscheck"] = rows

print("\nX4  worked calibrations.  T*(delta=0.10) = (1/delta)[A(c)/kappa],  c = c_tilde/s,")
print("    s = sigma/sqrt(2 kappa) = stationary sd of the spread in price units.")
print(f"    {'half-life':>10} {'sigma/day':>10} {'c_tilde':>9} {'s':>8} {'c':>7} {'A(c)':>8} "
      f"{'T* (days)':>10} {'T* (yrs)':>9}")
rows = []
for hl_days, sig_day, ct in ((5.0, 0.010, 0.0005), (5.0, 0.010, 0.0020), (5.0, 0.010, 0.0050),
                             (21.0, 0.010, 0.0020), (1.0, 0.010, 0.0020), (5.0, 0.030, 0.0020)):
    kap = np.log(2) / hl_days
    s = sig_day / np.sqrt(2 * kap)
    c = ct / s
    A = A_rel(c)
    Tst = A / (0.10 * kap)
    rows.append({"half_life_days": hl_days, "sigma_per_day": sig_day, "c_tilde": ct,
                 "s": float(s), "c": float(c), "A": float(A), "T_star_days": float(Tst),
                 "T_star_years": float(Tst / 252)})
    print(f"    {hl_days:10.1f} {sig_day:10.4f} {ct:9.4f} {s:8.5f} {c:7.3f} {A:8.3f} "
          f"{Tst:10.1f} {Tst/252:9.2f}")
out["X4_calibrations"] = rows
print("    (sigma/day and c_tilde in the SAME price units, e.g. log-spread units;")
print("     c_tilde is the ROUND-TRIP cost of one leg.)")

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "op1_tables_results.json")
with open(p, "w", encoding="utf8") as fh:
    json.dump(out, fh, indent=2)
print(f"\nwritten to {p}")
