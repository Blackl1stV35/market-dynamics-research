"""
Verification of Theorem 2 (the local geometry of the profit-rate surface) and of the
resulting first-order shortfall constant A_rel(c).

Claims checked
--------------
T2a  Hess_{(alpha,beta)} Phi at the optimum (a*,-a*) equals  -(Q Pi*/2) * I_2  EXACTLY,
     i.e. the profit-rate surface is locally ISOTROPIC in the two threshold levels,
     with  Q(c) = a*/D* = 2a*/(2a* - c).
T2b  equivalently Hess_{(A,m)} = -Q Pi* I_2 : Phi_AA = Phi_mm = -Q Pi*, Phi_Am = 0.
T2c  Psi'(1) = a* - c a*'(c) = a* - c/(a*(2a*-c)), where Psi(rho) = rho a*(c/rho);
     and Psi'(1) = d/ds [ s a*(c_tilde/s) ] |_{s=1}.
T2d  the envelope identity  d/drho [ Phi(Psi(rho),0;c) ] |_{rho=1} = 0.
T2e  A_rel(c) = Q(c)[Psi'(c)^2/4 + 1]  and its asymptotics
     A_rel = 1 + (4/9) a*(c)^2 + O(a*^4)  (c->0)   and   A_rel = 2 + c^2/4 + O(c^-2) (c->inf).
     [The two asymptotic labels printed by N3 below were mis-stated in the original commit
      (1/3 instead of 4/9; 1+c^2/4 instead of 2+c^2/4) and were corrected by the adversarial
      verification pass 2026-08-06.  No stored number changes: the JSON records A_rel itself.
      The note's own statements (attempt1.md Cor. 7) and op1_tables.py were already correct.]

Routes: sympy (symbolic differentiation of the exact expression) + high-accuracy
numerical differentiation with mpmath-free central differences on the closed forms.
"""
import json
import os
import numpy as np
import sympy as sp

from op1_core import (a_star, Pi_star, Phi, Phi_ab, Qcurv, Psi_prime, Psi, A_rel, D, G,
                      cost_of_threshold)

out = {}

# ---------------------------------------------------------------- symbolic part (sympy)
print("S1  sympy: FOC, Q, Psi', and the Hessian isotropy, symbolically")
al, be, cc, a = sp.symbols('alpha beta c a', real=True)
u = sp.symbols('u', real=True)
Gs = sp.Function('G')                      # G' = exp(x^2/2)


def Gexpr(x):
    return sp.Integral(sp.exp(u**2 / 2), (u, 0, x))


Phi_s = 2 * ((al - be) - cc) / (sp.sqrt(2 * sp.pi) * (Gexpr(al) - Gexpr(be)))
dPhi_al = sp.simplify(sp.diff(Phi_s, al).doit())
dPhi_be = sp.simplify(sp.diff(Phi_s, be).doit())

# impose the symmetric optimum alpha=a, beta=-a and the FOC c = 2a - 2 D(a)
Gsym = sp.Symbol('Gv', positive=True)      # stands for G(a)
subs_sym = {al: a, be: -a}


def collapse(expr):
    """substitute alpha=a, beta=-a, then replace Integral(...,(u,0,a)) by Gv and
    Integral(...,(u,0,-a)) by -Gv."""
    e = expr.subs(subs_sym)
    e = e.replace(sp.Integral(sp.exp(u**2 / 2), (u, 0, a)), Gsym)
    e = e.replace(sp.Integral(sp.exp(u**2 / 2), (u, 0, -a)), -Gsym)
    return sp.simplify(e)


foc_al = collapse(dPhi_al)
foc_be = collapse(dPhi_be)
print("    dPhi/dalpha at (a,-a) =", sp.simplify(foc_al))
print("    dPhi/dbeta  at (a,-a) =", sp.simplify(foc_be))
# both vanish  <=>  2 Gv = (2a - c) exp(a^2/2)
foc = sp.Eq(2 * Gsym, (2 * a - cc) * sp.exp(a**2 / 2))
print("    => FOC :", foc, "   i.e.  c = 2a - 2 G(a)exp(-a^2/2) = 2a - 2D(a)")

H = sp.Matrix([[sp.diff(Phi_s, al, 2), sp.diff(Phi_s, al, be)],
               [sp.diff(Phi_s, al, be), sp.diff(Phi_s, be, 2)]])
Hc = H.applyfunc(lambda e: collapse(e.doit()))
# now impose the FOC by eliminating c:  c = 2a - 2 Gv exp(-a^2/2)
c_of_a = 2 * a - 2 * Gsym * sp.exp(-a**2 / 2)
Hopt = Hc.applyfunc(lambda e: sp.simplify(e.subs(cc, c_of_a)))
# sympy leaves G(a) in two guises: the symbol Gv and sqrt(pi/2)*erfi(a/sqrt2).
# They are the SAME function; identify them before comparing.
ident = {sp.erfi(sp.sqrt(2) * a / 2): Gsym * sp.sqrt(2 / sp.pi)}
Hopt = Hopt.applyfunc(lambda e: sp.simplify(e.subs(ident)))
print("    Hessian in (alpha,beta) at the optimum (after identifying G(a) with erfi):")
sp.pprint(sp.simplify(Hopt))
Q_sym = a / (Gsym * sp.exp(-a**2 / 2))                   # Q = a*/D*
Pistar_sym = sp.sqrt(2 / sp.pi) * sp.exp(-a**2 / 2)      # Pi*(c)
target = -Q_sym * Pistar_sym / 2
resid = sp.simplify(sp.expand(Hopt - target * sp.eye(2)))
print("    Hessian  +  (Q Pi*/2) I  =", resid)
is_zero = bool(sp.simplify(resid) == sp.zeros(2, 2))
out["S1_symbolic"] = {
    "dPhi_dalpha_at_sym": str(sp.simplify(foc_al)),
    "hessian_minus_target_is_zero": is_zero,
    "hessian_entries": [str(sp.simplify(x)) for x in Hopt],
}
print(f"    ISOTROPY EXACT (symbolically)?  {is_zero}")

# ---------------------------------------------------------------- numeric cross-check
print("\nN1  numeric Hessian of Phi in (A,m) at (a*,0) vs -Q(c) Pi*(c) I_2")
print(f"    {'c':>7} {'Phi_AA':>13} {'Phi_mm':>13} {'Phi_Am':>11} {'-Q Pi*':>13} "
      f"{'relerr AA':>10} {'relerr mm':>10}")
rows = []
for c in (0.01, 0.05, 0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0):
    a = a_star(c)
    h = 1e-4
    f = lambda A, m: Phi(A, m, c)
    fAA = (f(a + h, 0) - 2 * f(a, 0) + f(a - h, 0)) / h ** 2
    fmm = (f(a, h) - 2 * f(a, 0) + f(a, -h)) / h ** 2
    fAm = (f(a + h, h) - f(a + h, -h) - f(a - h, h) + f(a - h, -h)) / (4 * h ** 2)
    tgt = -Qcurv(c) * Pi_star(c)
    rows.append({"c": c, "Phi_AA": float(fAA), "Phi_mm": float(fmm), "Phi_Am": float(fAm),
                 "minus_Q_Pistar": float(tgt), "rel_AA": float(abs(fAA / tgt - 1)),
                 "rel_mm": float(abs(fmm / tgt - 1))})
    print(f"    {c:7.3f} {fAA:13.6f} {fmm:13.6f} {fAm:11.2e} {tgt:13.6f} "
          f"{abs(fAA/tgt-1):10.2e} {abs(fmm/tgt-1):10.2e}")
out["N1_hessian"] = rows

# ---------------------------------------------------------------- Psi' and the envelope
print("\nN2  Psi'(1) closed form, envelope identity, and A_rel(c)")
print(f"    {'c':>7} {'a*':>9} {'Psi_num':>10} {'Psi_cf':>10} {'dR/drho@1':>11} "
      f"{'Q':>10} {'A_rel':>10} {'1+c^2/4':>9}")
rows = []
for c in (0.001, 0.01, 0.05, 0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, 20.0):
    h = 1e-5
    dPsi = (Psi(1 + h, c) - Psi(1 - h, c)) / (2 * h)
    dR = (Phi(Psi(1 + h, c), 0.0, c) - Phi(Psi(1 - h, c), 0.0, c)) / (2 * h)
    rows.append({"c": c, "a_star": a_star(c), "Psi_prime_num": float(dPsi),
                 "Psi_prime_closed": float(Psi_prime(c)),
                 "envelope_dRdrho": float(dR), "Q": float(Qcurv(c)),
                 "A_rel": float(A_rel(c)), "one_plus_c2_4": 1 + c * c / 4})
    print(f"    {c:7.3f} {a_star(c):9.5f} {dPsi:10.6f} {Psi_prime(c):10.6f} {dR:11.2e} "
          f"{Qcurv(c):10.4f} {A_rel(c):10.4f} {1+c*c/4:9.4f}")
out["N2_psi_envelope_Arel"] = rows
print("    (dR/drho at rho=1 must be 0 to numerical-differentiation accuracy: envelope thm)")

# ---------------------------------------------------------------- asymptotics of A_rel
print("\nN3  asymptotics of A_rel(c)")
for c in (1e-4, 1e-3, 1e-2, 1e-1):
    print(f"    c={c:8.1e}  A_rel={A_rel(c):.8f}   (-> 1 as c->0; "
          f"1 + (4/9)a*^2 = {1 + 4*a_star(c)**2/9:.8f})")
for c in (10.0, 20.0, 50.0, 100.0, 400.0):
    print(f"    c={c:8.1f}  A_rel={A_rel(c):.6f}   2+c^2/4 = {2+c*c/4:.6f}   "
          f"ratio = {A_rel(c)/(2+c*c/4):.6f}")
out["N3_asymptotics"] = {
    "small_c": [{"c": c, "A_rel": float(A_rel(c))} for c in (1e-4, 1e-3, 1e-2, 1e-1)],
    "large_c": [{"c": c, "A_rel": float(A_rel(c)), "ratio_to_1_plus_c2_4":
                 float(A_rel(c) / (1 + c * c / 4))} for c in (10.0, 20.0, 50.0, 100.0, 400.0)],
}

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "op1_check_curvature_results.json")
with open(path, "w", encoding="utf8") as fh:
    json.dump(out, fh, indent=2)
print(f"\nresults written to {path}")
