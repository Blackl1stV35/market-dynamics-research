"""
Independent re-derivation (verifier #2, NOT reusing a21_symbolic.py's code) of:
 (1) Theorem V.0's dXbar, dsig1 from attempt 1 Sec 3's exact difference system by
     coalescence substitution -- done by hand already; re-derive symbolically here too.
 (2) Theorem V.1's p1,p2,rho_gen.
 (3) Theorem V.2's drift(Lambda^i) = Mtilde . nu identity (the load-bearing
     cancellation) -- built completely independently: I derive (Q_R) myself from the
     "u^i = ..." formula given in the note's Definition 4.1, substitute, and check the
     xi-coefficient vanishes and the remainder matches a Mtilde I compute independently.
"""
import sympy as sp

th1, th2, b1, b2, X = sp.symbols('theta1 theta2 beta1 beta2 x', real=True)
xi, Z1, Z2, nu1, nu2 = sp.symbols('xi Z1 Z2 nu1 nu2', real=True)
U1, U2, uh1, uh2 = sp.symbols('U1 U2 uh1 uh2', real=True)

Xbar = X*th1 + (1-X)*th2
sig_eq = X*(1-X)*(th1-th2)

def dXbar_of(xi_, Z1_, Z2_):
    dZh1 = Z1_ - 2*xi_
    dZh2 = Z2_ - 2*xi_
    return sp.expand(xi_*th1 - xi_*th2 + X*b1*dZh1 + (1-X)*b2*dZh2)

def dsig1_of(xi_, Z1_, Z2_):
    dZh1 = Z1_ - 2*xi_
    dXb = dXbar_of(xi_, Z1_, Z2_)
    return sp.expand(xi_*(th1-Xbar) + X*(b1*dZh1 - dXb))

# general (xi,Z1,Z2) point
dXbar_gen = dXbar_of(xi, Z1, Z2)
dsig1_gen = dsig1_of(xi, Z1, Z2)

p0 = sp.diff(dsig1_gen, xi)
p1 = sp.diff(dsig1_gen, Z1)
p2 = sp.diff(dsig1_gen, Z2)
r0 = sp.diff(dXbar_gen, xi)
r1 = sp.diff(dXbar_gen, Z1)
r2 = sp.diff(dXbar_gen, Z2)

print("p1 =", sp.factor(p1), " (expect x(1-x)beta1)")
print("p2 =", sp.factor(p2), " (expect -x(1-x)beta2)")
rho_gen = sp.expand(1 - p1*U1 - p2*U2)
print("rho_gen =", sp.factor(rho_gen))
psi_prime = X*(1-X)*(b1*U1 - b2*U2)
print("rho_gen - (1-psi'):", sp.simplify(rho_gen - (1 - psi_prime)))

S = sp.together((p0 + p1*uh1 + p2*uh2)/rho_gen)
D1 = U1*S + uh1
D2 = U2*S + uh2
R = sp.together(r0 + r1*D1 + r2*D2)

# ---- independent construction of (Q_R): I derive it myself from the requirement
# that drift(Lambda^i) have NO xi-term, i.e. solve for u^i (the drift of dU^i) from
# that requirement, rather than copying the note's displayed formula.
u1s, u2s = sp.symbols('u1s u2s', real=True)  # unknowns: drift(U^i)

Z1a = nu1 + D1*xi
Z2a = nu2 + D2*xi
dXbar_a = dXbar_of(xi, Z1a, Z2a)
dsig1_a = dsig1_of(xi, Z1a, Z2a)

drift1 = sp.together(-th1*(Z1a - 2*xi) + U1*(dsig1_a*Xbar + sig_eq*dXbar_a)
                      - u1s*xi - uh1*dsig1_a)
drift2 = sp.together(-th2*(Z2a - 2*xi) + U2*(dsig1_a*Xbar + sig_eq*dXbar_a)
                      - u2s*xi - uh2*dsig1_a)

n1, dd1 = sp.fraction(drift1)
n2, dd2 = sp.fraction(drift2)
n1e = sp.expand(n1)
n2e = sp.expand(n2)

# solve xi-coefficient = 0 for u1s, u2s independently (treating nu1,nu2 as free ->
# xi-coeff must vanish for ALL nu1,nu2, so collect polynomial in nu1,nu2,xi and solve
# coefficient of xi^1 * nu1^0 * nu2^0 etc simultaneously)
poly1 = sp.Poly(n1e, xi)
poly2 = sp.Poly(n2e, xi)
# xi appears to first power (linear system) -- coefficient of xi^1:
coeff_xi_1 = sp.expand(poly1.coeff_monomial(xi))
coeff_xi_2 = sp.expand(poly2.coeff_monomial(xi))
sol = sp.solve([sp.Eq(coeff_xi_1, 0), sp.Eq(coeff_xi_2, 0)], [u1s, u2s], dict=True)
print("\nIndependent solve for (u1,u2) making xi-coeff vanish (should be unique, matching (Q_R)):")
print(sol)

QR1_indep = sol[0][u1s]
QR2_indep = sol[0][u2s]
print("\nQR1 (independent) =", sp.simplify(QR1_indep))
print("QR2 (independent) =", sp.simplify(QR2_indep))

# compare to the note's displayed (Q_R): u^i = U^i(S Xbar + sig R) - uh^i S - th^i(D^i-2)
QR1_note = U1*(S*Xbar + sig_eq*R) - uh1*S - th1*(D1 - 2)
QR2_note = U2*(S*Xbar + sig_eq*R) - uh2*S - th2*(D2 - 2)
print("\nQR1_note - QR1_indep residual:", sp.simplify(QR1_note - QR1_indep))
print("QR2_note - QR2_indep residual:", sp.simplify(QR2_note - QR2_indep))

# Now substitute QR1_note (=QR1_indep, just confirmed) back and confirm drift(Lambda^i)
# has NO xi term (already true by construction) AND recompute Mtilde independently by
# reading off coefficients of nu1, nu2 in the xi=0 remainder.
drift1_sub = sp.together(-th1*(Z1a - 2*xi) + U1*(dsig1_a*Xbar + sig_eq*dXbar_a)
                          - QR1_note*xi - uh1*dsig1_a)
drift2_sub = sp.together(-th2*(Z2a - 2*xi) + U2*(dsig1_a*Xbar + sig_eq*dXbar_a)
                          - QR2_note*xi - uh2*dsig1_a)
n1s, d1s = sp.fraction(drift1_sub)
n2s, d2s = sp.fraction(drift2_sub)
n1se = sp.expand(n1s)
n2se = sp.expand(n2s)
print("\nxi-coeff of numerator after substituting QR_note (must be 0):",
      sp.simplify(sp.Poly(n1se, xi).coeff_monomial(xi)),
      sp.simplify(sp.Poly(n2se, xi).coeff_monomial(xi)))

# remainder at xi=0 (drift should now be purely linear in nu1,nu2 with coefficients
# Mtilde, and denominator should cancel to give a POLYNOMIAL, not a rational function,
# in nu1,nu2 -- i.e. Mtilde must be bounded / rho_gen-free):
rem1 = sp.simplify(drift1_sub.subs(xi, 0))
rem2 = sp.simplify(drift2_sub.subs(xi, 0))
print("\ndrift(Lambda^1) at xi=0 (should be M11*nu1+M12*nu2, RATIONAL FUNCTION FREE):")
print(" ", rem1)
print("drift(Lambda^2) at xi=0:")
print(" ", rem2)

M11 = sp.diff(rem1, nu1)
M12 = sp.diff(rem1, nu2)
M21 = sp.diff(rem2, nu1)
M22 = sp.diff(rem2, nu2)
print("\nM11 =", sp.simplify(M11))
print("M12 =", sp.simplify(M12))
print("M21 =", sp.simplify(M21))
print("M22 =", sp.simplify(M22))

# check these do NOT contain rho_gen in denominator (i.e. Mtilde is bounded given
# U,uh in L^infty -- the note's claim "M contains no rho_gen at all")
for name, expr in [('M11', M11), ('M12', M12), ('M21', M21), ('M22', M22)]:
    has_rho_denom = rho_gen in sp.denom(sp.together(expr)).atoms() or \
                     sp.simplify(sp.denom(sp.together(expr)) - 1) != 0
    print(f"{name} denominator (after together):", sp.denom(sp.together(expr)))

# finally check the linearity: is rem1 EXACTLY M11*nu1+M12*nu2 (no other terms)?
print("\nrem1 - (M11*nu1+M12*nu2) residual:", sp.simplify(rem1 - (M11*nu1+M12*nu2)))
print("rem2 - (M21*nu1+M22*nu2) residual:", sp.simplify(rem2 - (M21*nu1+M22*nu2)))

# compare to the note's displayed Mtilde formula:
#  Mtilde^i_j = -th_i delta_ij + U^i(Xbar p_j + sig_eq r_j) - uh^i p_j
Mt_note = sp.zeros(2,2)
ths = [th1, th2]; Us = [U1, U2]; uhs = [uh1, uh2]; ps = [p1, p2]; rs = [r1, r2]
for i in range(2):
    for j in range(2):
        Mt_note[i,j] = (-ths[i]*(1 if i==j else 0) + Us[i]*(Xbar*ps[j] + sig_eq*rs[j])
                        - uhs[i]*ps[j])
print("\nM11_note - M11 residual:", sp.simplify(Mt_note[0,0] - M11))
print("M12_note - M12 residual:", sp.simplify(Mt_note[0,1] - M12))
print("M21_note - M21 residual:", sp.simplify(Mt_note[1,0] - M21))
print("M22_note - M22 residual:", sp.simplify(Mt_note[1,1] - M22))
