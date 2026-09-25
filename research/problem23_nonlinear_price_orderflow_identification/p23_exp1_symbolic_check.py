"""
Problem 23, Experiment 1 -- INDEPENDENT symbolic re-derivation (sympy) of the
perturbative Taylor coefficients claimed in the attempt note, Section 3.

This does NOT reuse the by-hand algebra. It re-derives x1,y1,x2,y2 from scratch
via sympy's own linear solver applied to the order-h^1 and order-h^2 matching
equations, then computes the required expectations via an explicit moment
table for independent mean-zero (eta_r, eta_f), and finally checks (via
sympy.simplify to exactly 0, not numerically) that the results agree with the
closed-form formulas in p23_common.py. This is verification round 1 of 2.

CORRECTION 2026-09-25 (independent referee round, finding F4/F7): this is the
author's own self-check, not an independent one, and it verifies the algebra of the
h^3 coefficients GIVEN independent shocks. expectation() below factorises every
moment as E[eta_r^a]*E[eta_f^b] and has no entry for mixed third moments, so
independence is built into the check by construction; it cannot detect that
E[eta_r^2*eta_f] and E[eta_r*eta_f^2] (zero for independent shocks, not necessarily
zero for merely uncorrelated ones) enter the h^3 covariance coefficient. See
p23_exp4_referee_recheck_symbolic.py for the general-third-moment derivation. The
outputs of this script were not regenerated.

REFEREE-2 2026-09-25 (second independent referee, minor finding on stale wording): the
header line "INDEPENDENT symbolic re-derivation" and the emitted string 'this is the
curvature-blindness claim, checked independently here' were still stale.  The emitted
string in the code was reworded and results/p23_exp1_symbolic_check.json was regenerated
by re-running this script; only that one string differs from the earlier output (checked
with a diff).  The header line is left as written: the check is not independent of the
note.  The dictionary key 'symmetric_shock_blindness_check' is a legacy name kept unchanged.

Run: python p23_exp1_symbolic_check.py
"""
import sympy as sp
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from p23_common import cubic_ITH_coefficient_cov_xy, cubic_ITH_coefficient_var_x  # noqa: E402


def expectation(expr, eta_r, eta_f, tau_r2, tau_f2, mu3_r, mu3_f):
    """
    E[.] of a polynomial in independent, mean-zero (eta_r, eta_f), using the
    moment table  E[eta^0]=1, E[eta^1]=0, E[eta^2]=tau2, E[eta^3]=mu3.
    Raises if a monomial of total eta-degree >= 4 in either variable appears
    (not needed for this check; guards against silently wrong results if the
    expansion order is ever extended without extending the moment table).
    """
    expr = sp.expand(expr)
    poly = sp.Poly(expr, eta_r, eta_f)
    moment_r = {0: sp.Integer(1), 1: sp.Integer(0), 2: tau_r2, 3: mu3_r}
    moment_f = {0: sp.Integer(1), 1: sp.Integer(0), 2: tau_f2, 3: mu3_f}
    total = sp.Integer(0)
    for monom, coeff in poly.terms():
        a, d = monom
        if a > 3 or d > 3:
            raise ValueError(f"degree too high for moment table: eta_r^{a} eta_f^{d}")
        total += coeff * moment_r[a] * moment_f[d]
    return sp.simplify(total)


def main():
    b, c, p, q = sp.symbols("b c p q", real=True)
    tau_r2, tau_f2, mu3_r, mu3_f = sp.symbols("tau_r2 tau_f2 mu3_r mu3_f", real=True)
    eta_r, eta_f = sp.symbols("eta_r eta_f", real=True)

    # ---- Order h^1: linear system  y1 = b*x1 + eta_r ,  x1 = c*y1 + eta_f ----
    x1s, y1s = sp.symbols("x1s y1s")
    sol1 = sp.linsolve(
        [sp.Eq(y1s, b * x1s + eta_r), sp.Eq(x1s, c * y1s + eta_f)],
        [x1s, y1s],
    )
    (x1_expr, y1_expr), = sol1
    x1_expr = sp.simplify(x1_expr)
    y1_expr = sp.simplify(y1_expr)
    gamma = 1 - b * c

    # sanity: matches the closed form x1=(c*eta_r+eta_f)/gamma, y1=(eta_r+b*eta_f)/gamma
    assert sp.simplify(x1_expr - (c * eta_r + eta_f) / gamma) == 0
    assert sp.simplify(y1_expr - (eta_r + b * eta_f) / gamma) == 0

    # ---- Order h^2: linear (in x2,y2) system given x1,y1 ----
    #   y2 = b*x2 + p*x1^2 ,   x2 = c*y2 + q*y1^2
    x2s, y2s = sp.symbols("x2s y2s")
    sol2 = sp.linsolve(
        [sp.Eq(y2s, b * x2s + p * x1_expr**2), sp.Eq(x2s, c * y2s + q * y1_expr**2)],
        [x2s, y2s],
    )
    (x2_expr, y2_expr), = sol2
    x2_expr = sp.expand(x2_expr)
    y2_expr = sp.expand(y2_expr)

    # ---- The claimed O(h^3) coefficient of Cov(x,y): E[x1*y2] + E[x2*y1] ----
    C3_derived = expectation(x1_expr * y2_expr, eta_r, eta_f, tau_r2, tau_f2, mu3_r, mu3_f) \
        + expectation(x2_expr * y1_expr, eta_r, eta_f, tau_r2, tau_f2, mu3_r, mu3_f)
    C3_derived = sp.simplify(C3_derived)

    C3_claimed = cubic_ITH_coefficient_cov_xy(b, c, p, q, mu3_r, mu3_f)
    diff_cov = sp.simplify(sp.together(C3_derived - C3_claimed))

    # ---- The claimed O(h^3) coefficient of Var(x): 2*E[x1*x2] ----
    varx3_derived = sp.simplify(2 * expectation(x1_expr * x2_expr, eta_r, eta_f,
                                                 tau_r2, tau_f2, mu3_r, mu3_f))
    varx3_claimed = cubic_ITH_coefficient_var_x(b, c, p, q, mu3_r, mu3_f)
    diff_var = sp.simplify(sp.together(varx3_derived - varx3_claimed))

    # ---- Also record the O(h^2) (Rigobon) leading terms for completeness ----
    var_x1 = sp.simplify(expectation(x1_expr**2, eta_r, eta_f, tau_r2, tau_f2, mu3_r, mu3_f))
    var_y1 = sp.simplify(expectation(y1_expr**2, eta_r, eta_f, tau_r2, tau_f2, mu3_r, mu3_f))
    cov_x1y1 = sp.simplify(expectation(x1_expr * y1_expr, eta_r, eta_f, tau_r2, tau_f2, mu3_r, mu3_f))

    results = {
        "order_h2_leading_terms": {
            "Var_x1": str(var_x1),
            "Var_y1": str(var_y1),
            "Cov_x1y1": str(cov_x1y1),
        },
        "order_h3_cov_xy": {
            "derived_by_sympy_from_scratch": str(C3_derived),
            "claimed_closed_form": str(C3_claimed),
            "difference_simplified": str(diff_cov),
            "matches_exactly": diff_cov == 0,
        },
        "order_h3_var_x": {
            "derived_by_sympy_from_scratch": str(varx3_derived),
            "claimed_closed_form": str(varx3_claimed),
            "difference_simplified": str(diff_var),
            "matches_exactly": diff_var == 0,
        },
        "symmetric_shock_blindness_check": {
            "note": "setting mu3_r=mu3_f=0 in the derived (not claimed) O(h^3) "
                     "coefficients must annihilate them identically, for ANY p,q -- "
                     "this checks the ALGEBRA of the order-h^3 curvature drop-out under independent "
                     "shocks (the author's own check, not independent of the note; "
                     "[REFEREE-2 2026-09-25] wording corrected from 'the curvature-blindness claim, "
                     "checked independently here'; the key name symmetric_shock_blindness_check is a "
                     "legacy name kept unchanged).",
            "C3_derived_at_mu3_zero": str(sp.simplify(C3_derived.subs({mu3_r: 0, mu3_f: 0}))),
            "varx3_derived_at_mu3_zero": str(sp.simplify(varx3_derived.subs({mu3_r: 0, mu3_f: 0}))),
        },
    }

    print(json.dumps(results, indent=2))

    out_dir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "p23_exp1_symbolic_check.json"), "w") as fh:
        json.dump(results, fh, indent=2)

    ok = (diff_cov == 0 and diff_var == 0
          and results["symmetric_shock_blindness_check"]["C3_derived_at_mu3_zero"] == "0"
          and results["symmetric_shock_blindness_check"]["varx3_derived_at_mu3_zero"] == "0")
    print("\nALL SYMBOLIC CHECKS PASSED" if ok else "\nSYMBOLIC CHECK FAILURE -- SEE ABOVE")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
