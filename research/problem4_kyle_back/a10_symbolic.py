"""Attempt 10 symbolic checks (sympy).

Three independent machine checks for attempt10_chaos_duality.md:

  S1. The duality pairing: for the primal linear system (F)+(B-)+(B+) at the
      symmetric freeze and the adjoint system

        dq1 = (abar*q2 - (b/2)*P) dB
        dq2 = ((th*b/2)*p + abar*q1) dB
        dp  = (kappa*p - 2*abar*q1) dt + P dB,

      the drift of S := p*e + q1*dY + q2*sY vanishes IDENTICALLY in all jet
      variables (e, dY, sY, d, s, q1, q2, p, P, abar, b, th).  [Theorem D.1]

  S2. The adjoint Riccati system (Q*): substituting the decoupling ansatz
      p = m1*q1 + m2*q2 (dm_i = mu_i dt + mhat_i dB) into the adjoint system
      and eliminating P yields the drift conditions (mu1, mu2) stated in the
      note; the residuals of the two matching equations are identically 0.
      [Proposition D.3, derivation half]

  S3. The involution: (m1, m2, mhat1, mhat2, mu1, mu2)
        = (-U, -W, -uhat, -what, -u, -w)
      maps solutions of the primal Riccati system (Q) (attempt 5/6/7/8's,
      b0 = 0) to solutions of (Q*), and conversely; the two residuals of (Q*)
      under this substitution, reduced modulo (Q), are identically 0.
      [Theorem D.4]

All three checks carry every quantity as a free symbol; nothing is evaluated
numerically.  Output: a10_symbolic_out.txt (redirect) or stdout.
"""

import sympy as sp

# ----------------------------------------------------------------------------
# Free symbols
# ----------------------------------------------------------------------------
e, dY, sY, d, s = sp.symbols('e deltaY sigmaY d s')          # primal solution
q1, q2, p, P = sp.symbols('q1 q2 p P')                        # adjoint solution
abar, b, th = sp.symbols('alphabar beta thetabar')            # coefficients
kappa = th * (th - b)

U, W, uh, wh = sp.symbols('U W uhat what')                    # primal field
u_dr, w_dr = sp.symbols('u w')                                # primal field drifts
m1, m2, mh1, mh2 = sp.symbols('m1 m2 mhat1 mhat2')            # adjoint field
mu1, mu2 = sp.symbols('mu1 mu2')                              # adjoint field drifts

print("=" * 72)
print("S1: duality pairing -- drift of S = p e + q1 deltaY + q2 sigmaY")
print("=" * 72)

# Primal dynamics (symmetric freeze, b0 = 0), attempt 7/8 Section 1.1:
#   de   = (b/2) d dB - (kappa e + (th b/2) s) dt
#   ddY  = -abar (s - 2 e) dt + d dB
#   dsY  = -abar d dt + s dB
drift_e = -(kappa * e + sp.Rational(1, 2) * th * b * s)
diff_e = sp.Rational(1, 2) * b * d
drift_dY = -abar * (s - 2 * e)
diff_dY = d
drift_sY = -abar * d
diff_sY = s

# Adjoint dynamics (Definition D.1 of the note):
diff_q1 = abar * q2 - sp.Rational(1, 2) * b * P
diff_q2 = sp.Rational(1, 2) * th * b * p + abar * q1
drift_q1 = sp.Integer(0)
drift_q2 = sp.Integer(0)
drift_p = kappa * p - 2 * abar * q1
diff_p = P

# Ito product rule: drift(XY) = X drift(Y) + Y drift(X) + diff(X) diff(Y)
drift_S = (p * drift_e + e * drift_p + diff_p * diff_e) \
        + (q1 * drift_dY + dY * drift_q1 + diff_q1 * diff_dY) \
        + (q2 * drift_sY + sY * drift_q2 + diff_q2 * diff_sY)

drift_S = sp.expand(drift_S)
print("drift(S) expanded and simplified:", sp.simplify(drift_S))
assert sp.simplify(drift_S) == 0, "S1 FAILED"
print("S1 PASSED: pairing drift identically 0.\n")

print("=" * 72)
print("S2: adjoint Riccati (Q*) -- derivation residuals")
print("=" * 72)

# Ansatz p = m1 q1 + m2 q2, dm_i = mu_i dt + mhat_i dB.
# Under the ansatz, P is eliminated from the diffusion-matching condition:
#   diff(p) = q1*mhat1 + m1*diff(q1) + q2*mhat2 + m2*diff(q2)  must equal P.
# diff(q1) itself contains P, so solve:
#   P = q1 mhat1 + m1 (abar q2 - (b/2) P) + q2 mhat2 + m2 ((th b/2) p + abar q1)
# with p = m1 q1 + m2 q2:
rho_star = 1 + sp.Rational(1, 2) * b * m1
p_sub = m1 * q1 + m2 * q2
P_eq = sp.Eq(P, q1 * mh1 + m1 * (abar * q2 - sp.Rational(1, 2) * b * P)
                + q2 * mh2 + m2 * (sp.Rational(1, 2) * th * b * p_sub + abar * q1))
P_solved = sp.solve(P_eq, P)[0]
P_solved = sp.simplify(P_solved)

# Note's closed form: P = V* (A1 q1 + A2 q2), V* = 1/rho*,
#   A1 = mhat1 + abar m2 + (th b/2) m1 m2
#   A2 = mhat2 + abar m1 + (th b/2) m2^2
A1 = mh1 + abar * m2 + sp.Rational(1, 2) * th * b * m1 * m2
A2 = mh2 + abar * m1 + sp.Rational(1, 2) * th * b * m2 ** 2
P_note = (A1 * q1 + A2 * q2) / rho_star
res_P = sp.simplify(P_solved - P_note)
print("residual of P closed form:", res_P)
assert res_P == 0, "S2 (P formula) FAILED"

# Drift matching:  drift(p) from the backward equation must equal the Ito
# drift of m1 q1 + m2 q2:
#   drift(m q) = q mu + mhat * diff(q)   (q's have zero drift)
lhs_drift = kappa * p_sub - 2 * abar * q1
diff_q1_sub = (abar * q2 - sp.Rational(1, 2) * b * P_note)
diff_q2_sub = (sp.Rational(1, 2) * th * b * p_sub + abar * q1)
rhs_drift = q1 * mu1 + q2 * mu2 + mh1 * diff_q1_sub + mh2 * diff_q2_sub

match = sp.expand(sp.together(lhs_drift - rhs_drift))
# Collect coefficients of q1 and q2 (they are free symbols; both must vanish)
match = sp.simplify(match)
poly = sp.Poly(sp.numer(sp.together(match)), q1, q2)
c10 = poly.coeff_monomial(q1)
c01 = poly.coeff_monomial(q2)
denom = sp.denom(sp.together(match))

# The note's (Q*):
#   mu1 = kappa m1 - 2 abar + (b/2) V* A1 mhat1 - (abar + (th b/2) m1) mhat2
#   mu2 = kappa m2 - abar mhat1 + (b/2) V* A2 mhat1 - (th b/2) m2 mhat2
Vs = 1 / rho_star
mu1_note = kappa * m1 - 2 * abar + sp.Rational(1, 2) * b * Vs * A1 * mh1 \
    - (abar + sp.Rational(1, 2) * th * b * m1) * mh2
mu2_note = kappa * m2 - abar * mh1 + sp.Rational(1, 2) * b * Vs * A2 * mh1 \
    - sp.Rational(1, 2) * th * b * m2 * mh2

res1 = sp.simplify(c10.subs({mu1: mu1_note}))
res2 = sp.simplify(c01.subs({mu2: mu2_note}))
print("residual of q1-coefficient under note's mu1:", res1)
print("residual of q2-coefficient under note's mu2:", res2)
assert res1 == 0 and res2 == 0, "S2 (drift matching) FAILED"
print("S2 PASSED: (Q*) is exactly as stated in the note.\n")

print("=" * 72)
print("S3: the involution (m1,m2,mhat1,mhat2,mu1,mu2) = -(U,W,uhat,what,u,w)")
print("=" * 72)

# Primal Riccati (Q), attempt 5/6/7/8, b0 = 0:
#   rho = 1 - (b/2) U, V = 1/rho, D = uhat V, lam = (b/2) D,
#   S = lam W + what, A = kappa + (th b/2) S,
#   u = A U + abar (2 - S) - lam uhat
#   w = A W - abar uhat V - lam what
rho = 1 - sp.Rational(1, 2) * b * U
V = 1 / rho
D = uh * V
lam = sp.Rational(1, 2) * b * D
S_p = lam * W + wh
A_p = kappa + sp.Rational(1, 2) * th * b * S_p
u_Q = A_p * U + abar * (2 - S_p) - lam * uh
w_Q = A_p * W - abar * uh * V - lam * wh

subs_inv = {m1: -U, m2: -W, mh1: -uh, mh2: -wh}
res_inv1 = sp.simplify(mu1_note.subs(subs_inv) - (-u_Q))
res_inv2 = sp.simplify(mu2_note.subs(subs_inv) - (-w_Q))
print("residual of mu1 + u under involution:", res_inv1)
print("residual of mu2 + w under involution:", res_inv2)
assert res_inv1 == 0 and res_inv2 == 0, "S3 FAILED"

# Also: rho* under the involution equals the primal rho.
res_rho = sp.simplify(rho_star.subs(subs_inv) - rho)
print("residual of rho* - rho under involution:", res_rho)
assert res_rho == 0, "S3 (rho) FAILED"
print("S3 PASSED: (Q*) is the image of (Q) under negation; rho* = rho.\n")

print("ALL SYMBOLIC CHECKS PASSED (S1, S2, S3).")
