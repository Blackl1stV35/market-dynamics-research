"""
Attempt 8 -- SYMBOLIC verification of the two lemmas that compose into
Riccati uniqueness (Theorem 1 of attempt8_nonmarkov.md).

Nothing here is numerical.  Every check below is an identity in free symbols,
verified by sympy after full expansion.

Ito bookkeeping convention.  An Ito process X is carried as a pair
(drift(X), integrand(X)) meaning dX = drift(X) dt + integrand(X) dB.  Then
    drift(XY) = X drift(Y) + Y drift(X) + integrand(X) integrand(Y)
    integrand(XY) = X integrand(Y) + Y integrand(X).

THE SYSTEM (attempt 4 SS1.1 / attempt 5 SS1.1 / attempt 6 SS1.1), N = 2,
in e := v.DX, d := DZ1-DZ2, s := DZ1+DZ2, dY := DY1-DY2, sY := DY1+DY2:

  (F)  de   = (b0 e + 1/2 beta d) dB - (kappa e + 1/2 thbar beta s) dt,
  (B-) ddY  = -abar (s - 2e) dt + d dB,     dY(T) = 0,
  (B+) dsY  = -abar d dt + s dB,            sY(T) = 0,
       kappa = thbar (thbar - beta).

b0 = 0 is the SYMMETRIC freeze (attempts 2-7); b0 != 0 bounded is the
ASYMMETRIC freeze (attempt 2 SS3 Remark 4, attempt 4 Cor 2.4).

THE RICCATI SYSTEM.  Decoupling ansatz dY = U e, sY = W e,
dU = u dt + uh dB, dW = w dt + wh dB, U_T = W_T = 0.  Matching gives, for
general b0,

  rho := 1 - 1/2 beta U,  V := 1/rho,  D := (uh + b0 U) V,   (d = D e)
  lam := 1/2 beta D,      S := (lam + b0) W + wh,             (s = S e)
  A   := kappa + 1/2 thbar beta S,
  (Qb) u = A U + abar (2 - S) - (lam + b0) uh,
       w = A W - abar D       - (lam + b0) wh.

At b0 = 0 this is exactly attempt 5/6/7's (Q) with D = uh V.

CHECKS PERFORMED
  L1  Lemma A (generation; attempt 6 Lemma 2.2 and its b0-extension):
      a (Qb)-solution manufactures a solution of (F)+(B-)+(B+) with
      e a positive exponential.  Six residuals (drift+integrand of each
      of the three equations) must vanish identically.
  L2  Lemma B (verification; attempt 5 Thm 5.3's computation and its
      b0-extension): for an ARBITRARY solution of (F)+(B-)+(B+) and an
      ARBITRARY (Qb)-solution, Lam1 := dY - U e and Lam2 := sY - W e satisfy
      dLam = M nu dt + nu dB with nu = (nu1, nu2) and M built from bounded
      quantities.  Four residuals must vanish identically.
  L3  The matrix M is exhibited explicitly (b0 = 0 and b0 != 0).
"""
import sympy as sp

# ---------------------------------------------------------------- symbols
ab, be, th, b0 = sp.symbols('abar beta thbar b0')
kap = th * (th - be)


def field_symbols(tag=''):
    """an arbitrary Riccati field (U, W, uh, wh) and its derived quantities"""
    U, W, uh, wh = sp.symbols(f'U{tag} W{tag} uh{tag} wh{tag}')
    rho = 1 - be * U / 2
    V = 1 / rho
    D = (uh + b0 * U) * V
    lam = be * D / 2
    S = (lam + b0) * W + wh
    A = kap + th * be * S / 2
    u = A * U + ab * (2 - S) - (lam + b0) * uh
    w = A * W - ab * D - (lam + b0) * wh
    return dict(U=U, W=W, uh=uh, wh=wh, rho=rho, V=V, D=D, lam=lam, S=S,
                A=A, u=u, w=w)


def zero(expr):
    return sp.simplify(sp.together(sp.expand(expr)))


# ---------------------------------------------------- L1: Lemma A (generation)
def lemma_A(b0val):
    F = field_symbols()
    U, W, uh, wh = F['U'], F['W'], F['uh'], F['wh']
    D, S, A, lam, V, rho = F['D'], F['S'], F['A'], F['lam'], F['V'], F['rho']
    u, w = F['u'], F['w']

    e = sp.Symbol('e')
    # the manufactured flow: de = e ((b0 + 1/2 beta D) dB - A dt)
    dr_e = -A * e
    ig_e = (b0 + be * D / 2) * e
    d = D * e
    s = S * e
    # dY := U e, sY := W e  (Ito product rule)
    dr_dY = U * dr_e + e * u + uh * ig_e
    ig_dY = U * ig_e + e * uh
    dr_sY = W * dr_e + e * w + wh * ig_e
    ig_sY = W * ig_e + e * wh

    res = {
        '(F) drift': dr_e - (-(kap * e + th * be * s / 2)),
        '(F) integrand': ig_e - (b0 * e + be * d / 2),
        '(B-) drift': dr_dY - (-ab * (s - 2 * e)),
        '(B-) integrand': ig_dY - d,
        '(B+) drift': dr_sY - (-ab * d),
        '(B+) integrand': ig_sY - s,
    }
    return {k: zero(v.subs(b0, b0val)) for k, v in res.items()}


# ------------------------------------------------- L2: Lemma B (verification)
def lemma_B(b0val):
    F = field_symbols()
    U, W, uh, wh = F['U'], F['W'], F['uh'], F['wh']
    D, S, A, lam, V, rho = F['D'], F['S'], F['A'], F['lam'], F['V'], F['rho']
    u, w = F['u'], F['w']

    # an ARBITRARY solution of (F)+(B-)+(B+).  Parametrise it by the free
    # symbols (e, nu1, mu) via d = V nu1 + D e, s = mu + S e -- an invertible
    # change of unknowns, so (e, d, s) still range over everything.
    e, n1, mu = sp.symbols('e nu1 mu')
    d = V * n1 + D * e
    s = mu + S * e
    dr_e = -(kap * e + th * be * s / 2)
    ig_e = b0 * e + be * d / 2
    dr_dY = -ab * (s - 2 * e)
    ig_dY = d
    dr_sY = -ab * d
    ig_sY = s

    n2 = mu - be * V * W * n1 / 2                       # nu2

    # Lam1 = dY - U e ;  Lam2 = sY - W e
    dr_L1 = dr_dY - (U * dr_e + e * u + uh * ig_e)
    ig_L1 = ig_dY - (U * ig_e + e * uh)
    dr_L2 = dr_sY - (W * dr_e + e * w + wh * ig_e)
    ig_L2 = ig_sY - (W * ig_e + e * wh)

    res = {
        'integrand(Lam1) - nu1': ig_L1 - n1,
        'integrand(Lam2) - nu2': ig_L2 - n2,
        # THE load-bearing claim: both drifts are linear in (nu1, nu2) with
        # NO free-e term, i.e. d/de of each drift vanishes identically.
        'd/de drift(Lam1)': sp.diff(dr_L1, e),
        'd/de drift(Lam2)': sp.diff(dr_L2, e),
    }
    out = {k: zero(v.subs(b0, b0val)) for k, v in res.items()}
    # and record the resulting M: substitute mu = nu2 + 1/2 beta V W nu1 and
    # read off the coefficients (the e-terms have just been shown to vanish).
    nn2 = sp.Symbol('nu2')
    rep = {mu: nn2 + be * V * W * n1 / 2}
    dr1 = sp.expand(dr_L1.subs(rep).subs(e, 0))
    dr2 = sp.expand(dr_L2.subs(rep).subs(e, 0))
    out['_M'] = sp.simplify(sp.Matrix([[dr1.coeff(n1), dr1.coeff(nn2)],
                                       [dr2.coeff(n1), dr2.coeff(nn2)]]).subs(b0, b0val))
    # sanity: the reconstruction must be exact
    out['M-reconstruction err'] = zero(
        (dr1 - (out['_M'][0, 0] * n1 + out['_M'][0, 1] * nn2)).subs(b0, b0val)
        + (dr2 - (out['_M'][1, 0] * n1 + out['_M'][1, 1] * nn2)).subs(b0, b0val))
    return out


if __name__ == '__main__':
    for lbl, b0val in (('SYMMETRIC freeze (b0 = 0)', 0), ('ASYMMETRIC freeze (b0 free)', b0)):
        print('=' * 74)
        print(lbl)
        print('=' * 74)
        print('-- L1  Lemma A (a Riccati field manufactures a system solution)')
        for k, v in lemma_A(b0val).items():
            print(f'   residual {k:20s} : {v}')
        print('-- L2  Lemma B (verification identity, arbitrary system solution)')
        outB = lemma_B(b0val)
        for k, v in outB.items():
            if k != '_M':
                print(f'   residual {k:24s} : {v}')
        print('-- L3  the drift matrix M  (dLam = M nu dt + nu dB), entries in')
        print('       U, W, uh, wh, V = 1/rho, abar, beta, thbar, b0 only:')
        sp.pprint(outB['_M'])
        print()
