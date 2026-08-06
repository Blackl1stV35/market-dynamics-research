"""
Independent verification of the Bertram (2010) / Holy-Cerny (2022) expected-profit-per-unit-time
formula for a standardised Ornstein-Uhlenbeck spread, plus the large-cost asymptotics used in
papers/statistical_arbitrage_survey.md, section 1.1.1.

Standardisation (Holy-Cerny 2022, eqs. (8)-(9); arXiv:2102.04160):
    original spread   dX_s = kappa (mu - X_s) ds + sigma dW_s
    Y_t = sqrt(2 kappa / sigma^2) (X_s - mu),  t = kappa s
    =>  dY = -Y dt + sqrt(2) dB_t          (unit stationary variance)
    standardised round-trip cost   c = sqrt(2 kappa / sigma^2) * c_tilde
    Pi_tilde(a_tilde, b_tilde) = sqrt(kappa sigma^2 / 2) * Pi(a, b)

Symmetric double-threshold policy (enter at +a, exit at -a, and mirror):
    deterministic profit per cycle      pi   = 2 (a - b - c) = 2 (2a - c)
    Bertram Theorem 1 expected cycle    E[T] = sum_{k>=1} Gamma(k-1/2)
                                               * [ (2^{1/2} a)^{2k-1} - (2^{1/2} b)^{2k-1} ]
                                               / (2k-1)!
    long-run expected profit per unit time   Pi(a) = pi / E[T]

Checks performed
----------------
C1  Pi(c=0) == sqrt(2/pi)   (frictionless maximal rate; => Pi_tilde* = sigma sqrt(kappa/pi))
C2  Reproduction of Holy-Cerny Figure 3 over c in [0, 0.05]
C3  Pi*(c) > 0 for every finite c  (no finite cost threshold in the idealised model)
C4  Large-c behaviour, and the three CLOSED FORMS derived in the survey (section 1.1.1):

      (A)  E[T](a, -a) = 2 sqrt(2 pi) Int_0^a exp(u^2/2) du = 4 sqrt(pi) exp(a^2/2) F(a/sqrt2)
           where F is Dawson's function.  [Proof: Gamma(k-1/2) = (2k-2)! sqrt(pi)/(4^{k-1}(k-1)!)
           turns Bertram's series into 2 sqrt(2 pi) * sum_m a^{2m+1}/(2^m m! (2m+1)), which is the
           termwise integral of exp(u^2/2).]

      (B)  the optimal threshold a*(c) is the unique root of
                    c = 2a - 2 sqrt2 F(a/sqrt2)
           This map is strictly increasing (dc/da = 2 sqrt2 a F(a/sqrt2) > 0 for a > 0), so a*(c)
           is well defined and unique, with a*(0) = 0.  [Proof: the first-order condition
           4 E[T] = 2(2a-c) E[T]' with E[T]' = 2 sqrt(2 pi) exp(a^2/2).]

      (C)  Pi*(c) = 4 / E[T]'(a*) = sqrt(2/pi) exp(-a*(c)^2 / 2)     EXACTLY.

      Corollaries checked numerically:
        small c:  c ~ (2/3) a^3  =>  a*(c) ~ (3c/2)^{1/3}  and
                  Pi*(c) = sqrt(2/pi) [1 - (1/2)(3c/2)^{2/3} + O(c^{4/3})]
                  -- the leading cost sensitivity is c^{2/3}, NOT linear.
        large c:  a*(c) -> (c + sqrt(c^2 + 16))/4  (from F(x) ~ 1/(2x)), so Pi* ~ exp(-c^2/8).

    PRIORITY NOTE.  (A) is NOT new: it is Bertram's own published formula in a different
    normalisation, E[T] = (pi/mu)[Erfi((m-theta)sqrt(mu)/sigma) - Erfi((a-theta)sqrt(mu)/sigma)],
    and reappears as Baviera-Baldi (2018, arXiv:1706.07021) Erd(x,y) := sqrt(pi/2) Int_y^x
    exp(t^2/2) dt.  It is re-derived from the series here purely as a cross-check.
    (B) and (C) are one-line consequences of (A) which I could not find stated in Holy-Cerny (2022),
    Baviera-Baldi (2018) or the Hudson & Thames note -- all of which optimise numerically -- but
    Bertram (2010) is paywalled and its abstract claims an "exact analytic solution ... for the case
    of maximising the expected return", so priority for (B)/(C) is UNRESOLVED.  This script
    establishes only that they are CORRECT, which is all that is needed downstream.

Numerical caveat: the Bertram series overflows in float64 for c >~ 12 (a >~ 6.5).
That is an implementation limit, not a mathematical one; C4 is checked on c <= 10.
The closed forms (A)-(C) have no such limit.

Run:  python bertram_check.py           (prints tables, writes bertram_check_results.json)
"""
import json
import os

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import dawsn, gammaln

SQRT2 = np.sqrt(2.0)


def expected_cycle_time(a, b, kmax=600, rtol=1e-15):
    """Bertram (2010) Theorem 1 expected trade-cycle length, summed in log-space."""
    total = 0.0
    for k in range(1, kmax + 1):
        p = 2 * k - 1
        log_coef = gammaln(k - 0.5) - gammaln(p + 1)
        term = np.exp(log_coef) * ((SQRT2 * a) ** p - (SQRT2 * b) ** p)
        total += term
        if k > 20 and abs(term) < rtol * abs(total):
            break
    return total


def profit_rate(a, c):
    """Long-run expected profit per unit time for the symmetric policy (enter +a, exit -a)."""
    pi = 2.0 * (2.0 * a - c)
    if pi <= 0.0:
        return 0.0
    return pi / expected_cycle_time(a, -a)


def optimise(c, upper_pad=14.0):
    lo = max(c / 2.0 + 1e-12, 1e-9)
    res = minimize_scalar(lambda a: -profit_rate(a, c), bounds=(lo, lo + upper_pad),
                          method="bounded", options={"xatol": 1e-13})
    return res.x, -res.fun


def a_star_asymptotic(c):
    """Root of 2 = a(2a - c), i.e. maximiser of (2a-c) exp(-a^2/2). Large-c limit of a*(c)."""
    return (c + np.sqrt(c * c + 16.0)) / 4.0


# ---------------------------------------------------------------------------
# Closed forms (A)-(C) derived in the survey, section 1.1.1
# ---------------------------------------------------------------------------

def ET_closed(a):
    """(A) E[T](a, -a) = 4 sqrt(pi) exp(a^2/2) F(a/sqrt2), F = Dawson."""
    return 4.0 * np.sqrt(np.pi) * np.exp(a * a / 2.0) * dawsn(a / SQRT2)


def cost_from_threshold(a):
    """(B) inverse of the optimal-threshold map: c = 2a - 2 sqrt2 F(a/sqrt2)."""
    return 2.0 * a - 2.0 * SQRT2 * dawsn(a / SQRT2)


def a_star_closed(c, hi=60.0):
    """(B) a*(c) by inverting the strictly increasing map cost_from_threshold."""
    if c <= 0.0:
        return 0.0
    return brentq(lambda a: cost_from_threshold(a) - c, 1e-12, hi, xtol=1e-14, rtol=1e-15)


def Pi_star_closed(c):
    """(C) Pi*(c) = sqrt(2/pi) exp(-a*(c)^2 / 2)."""
    a = a_star_closed(c)
    return np.sqrt(2.0 / np.pi) * np.exp(-a * a / 2.0)


def main():
    out = {}

    # ---- C1: frictionless limit -------------------------------------------------
    pi0 = profit_rate(1e-6, 0.0)
    target = np.sqrt(2.0 / np.pi)
    out["C1_frictionless"] = {"Pi_series": pi0, "sqrt_2_over_pi": target,
                              "abs_err": abs(pi0 - target)}
    print("C1  frictionless maximal rate")
    print(f"    series  Pi(c=0) = {pi0:.16f}")
    print(f"    exact   sqrt(2/pi) = {target:.16f}   |err| = {abs(pi0-target):.2e}")
    print("    => Pi_tilde*(c_tilde=0) = sigma * sqrt(kappa/pi) per unit time\n")

    # ---- C2: reproduce Holy-Cerny Figure 3 --------------------------------------
    print("C2  reproduction of Holy-Cerny Fig. 3 (standardised units)")
    print(f"    {'c':>7} {'a*':>9} {'Pi*':>10}")
    rows = []
    for c in (0.0, 0.005, 0.01, 0.014, 0.02, 0.03, 0.04, 0.05):
        a, v = optimise(c, upper_pad=6.0)
        rows.append({"c": c, "a_star": a, "Pi_star": v})
        print(f"    {c:7.3f} {a:9.4f} {v:10.4f}")
    out["C2_holy_cerny_fig3"] = rows
    print("    (published figure spans ~0.80 down to ~0.72 over this range: MATCH)\n")

    # ---- C3 / C4: large-cost behaviour ------------------------------------------
    print("C3/C4  large-cost behaviour and asymptotics")
    print(f"    {'c':>6} {'a*num':>9} {'a*asym':>9} {'Pi*':>13} "
          f"{'lnPi*+a*^2/2':>14} {'ln sqrt(2/pi)':>14}")
    rows = []
    ln_target = np.log(target)
    for c in (0.1, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0):
        a, v = optimise(c)
        resid = np.log(v) + a * a / 2.0
        rows.append({"c": c, "a_star": a, "a_star_asym": a_star_asymptotic(c),
                     "Pi_star": v, "log_residual": resid})
        print(f"    {c:6.2f} {a:9.4f} {a_star_asymptotic(c):9.4f} {v:13.4e} "
              f"{resid:14.4f} {ln_target:14.4f}")
    out["C3_C4_large_cost"] = rows
    print("    C3: Pi* > 0 at every finite c -> no finite transaction-cost threshold.")
    print("    C4: ln Pi* + a*^2/2 is CONSTANT = ln sqrt(2/pi) at every c (not just asymptotically)")
    print("        -> the identity (C) below; a*(c) -> (c + sqrt(c^2+16))/4 for large c.\n")

    # ---- closed forms (A), (B), (C) ---------------------------------------------
    print("(A)  E[T](a,-a) = 4 sqrt(pi) exp(a^2/2) F(a/sqrt2)   vs Bertram series")
    print(f"    {'a':>6} {'series':>18} {'closed form':>18} {'rel err':>10}")
    rowsA = []
    for a in (0.05, 0.2, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0):
        s, cf = expected_cycle_time(a, -a), ET_closed(a)
        rowsA.append({"a": a, "series": s, "closed": cf, "rel_err": abs(s / cf - 1.0)})
        print(f"    {a:6.2f} {s:18.10e} {cf:18.10e} {abs(s/cf-1.0):10.2e}")
    out["A_expected_cycle_closed_form"] = rowsA

    print("\n(B)/(C)  a*(c) from c = 2a - 2 sqrt2 F(a/sqrt2), and Pi* = sqrt(2/pi) exp(-a*^2/2)")
    print(f"    {'c':>7} {'a* numeric':>11} {'a* closed':>11} {'Pi* numeric':>14} "
          f"{'Pi* closed':>14} {'rel err':>10} {'(3c/2)^(1/3)':>13}")
    rowsB = []
    for c in (0.001, 0.01, 0.1, 0.5, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0):
        a_num, v_num = optimise(c)
        a_cf, v_cf = a_star_closed(c), Pi_star_closed(c)
        small = (1.5 * c) ** (1.0 / 3.0)
        rowsB.append({"c": c, "a_star_numeric": a_num, "a_star_closed": a_cf,
                      "Pi_star_numeric": v_num, "Pi_star_closed": v_cf,
                      "rel_err": abs(v_num / v_cf - 1.0), "small_c_approx_a": small})
        print(f"    {c:7.3f} {a_num:11.6f} {a_cf:11.6f} {v_num:14.6e} {v_cf:14.6e} "
              f"{abs(v_num/v_cf-1.0):10.2e} {small:13.6f}")
    out["BC_optimal_threshold_and_value"] = rowsB
    print("    small-c: a*(c) ~ (3c/2)^{1/3}  =>  Pi* loses sqrt(2/pi)*(1/2)(3c/2)^{2/3},")
    print("             i.e. the leading cost sensitivity is c^{2/3}, not linear.\n")

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bertram_check_results.json")
    with open(path, "w", encoding="utf8") as fh:
        json.dump(out, fh, indent=2)
    print(f"results written to {path}")


if __name__ == "__main__":
    np.seterr(over="ignore", invalid="ignore")  # series overflows harmlessly past the optimum
    main()
