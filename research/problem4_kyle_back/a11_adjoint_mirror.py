"""Attempt 11 -- the adjoint mirror of Theorem C: symbolic checks, the moment
structure of the (unbounded) adjoint comparison flow, and the Walsh profile of
the discrete LEFT near-kernel.

CONTEXT.  Attempt 10's verification #2 tried to build an "adjoint mirror of
Theorem C" (finite-chaos rigidity for the ADJOINT kernel beyond tau*) and found
the natural route blocked: the field-generated adjoint comparison solution on
stage 2 solves a driftless linear SDE dq = Theta q dB whose 2x2 generation
matrix Theta = [[0, c1], [c2, 0]] has c1*c2 >= 0 on the whole admissible grid
(numerically confirmed), hence REAL eigenvalues +-sqrt(c1 c2), hence a
hyperbolic (exponentially growing in B) flow that is NOT in Definition D.1's
bounded class -- so Theorem D.8 (stated for bounded adjoint solutions) could
not be invoked on the difference.

THIS ROUND (attempt 11) proves:
  (E.1)  the sign c1*c2 >= 0 is STRUCTURAL: c1 = abar/rho >= 0 and
         c2 = abar + theta*(rho-1) >= 0 are forced by no-bluffing (abar >= 0),
         theta > 0 (part of the staged family's own definition, and necessary
         for the blow-up mechanism), and rho >= 1 (attempt 6 Thm 2.3 / R.1);
  (E.2)  the involution field GENERATES a genuine adjoint solution (the mirror
         of attempt 8 Lemma 2.1) -- machine-checked below (S4);
  (E.3)  Theorem D.8 extends from the bounded class to the moments class
         (q1,q2,p in S^4, P in H^{2,4}) -- the flow's unboundedness is in
         L^infty ONLY; all polynomial moments are finite, which is all the
         pairing argument ever needed;
  (E.4)  hence the adjoint mirror of Theorem C HOLDS.

WHAT THIS SCRIPT DOES.
  S4  sympy: the adjoint generation identity.  For a GENERAL admissible primal
      field (U, W, uh, wh) solving (Q), the involution field m = (-U, -W, -uh,
      -wh) with P := (A1 q1 + A2 q2)/rho*, p := m1 q1 + m2 q2 and the closed
      driftless system for (q1, q2) satisfies the adjoint equation (A3)
      *identically* (drift and integrand residuals both 0 in all jet
      variables).  This is the algebra behind Lemma E.2.
  S5  sympy: the stage-2 specialisation.  With W = uh = wh = 0 (the frozen
      staged field), the closed system's matrix reduces EXACTLY to
      Theta = [[0, abar/rho], [abar + (1/2)*theta*beta*m1, 0]], and with
      m1 = 2(rho-1)/beta the lower-left entry is abar + theta*(rho-1).
      This is verifier 2's (c1, c2), now derived symbolically, not numerically.
  S6  sympy: the sign identity.  c1*c2 = abar*(abar + theta*g)/(1+g) with
      g := rho - 1 >= 0: manifestly >= 0 for abar >= 0, theta >= 0.  (The
      structural content of Theorem E.1; two lines, but machine-checked so the
      simplification is not hand-waved.)
  N1  Monte Carlo: the stage-2 comparison flow for attempt 7 Theorem 5.2's own
      family (a=2, b=4, theta=1, v0=1e-2, eta=0.30, tau2=1.5, x'=0).
      Confirms: (a) c1*c2 > 0 along the whole trajectory (independent
      reproduction of verifier 2's grid finding, on the actual path in time);
      (b) second and fourth moments of the flow are FINITE and stable under
      time-step refinement and sample-size growth (the moments-class premise
      of Theorem E.3);
      (c) the empirical pathwise sup grows without bound as the sample size
      grows (log-sup roughly linear in sqrt(log N)) -- the L^infty
      unboundedness that kills the bounded-class route, exactly as E.1(iii)
      says, coexisting with (b);
      (d) the deterministic Girsanov skeleton phi' = (-1/2 c1 c2 + lam*Theta)phi
      reaches arbitrarily large norms as lam grows -- the support-theorem
      half of E.1(iii), computed explicitly.
  N2  Walsh profile of the minimal LEFT singular vector of attempt 9's reduced
      stage-1 operator M (main family and control, n in {8,10}, L in {1.0,
      L*}).  The left near-kernel is the discrete shadow of the ADJOINT
      near-kernel (multipliers on the constraints); Theorem E.4 proves the
      continuum adjoint kernel is empty in the finite-chaos sector, so the
      relevant question is whether the discrete left near-null direction sits
      at bounded Walsh degree with no mass migration under refinement (like
      the right one measured in attempt 10, which is degree-0).  Companion
      diagnostic with full degree/level profiles: a11_left_diag.py.
      (Diagnostic only; the left-vector <-> adjoint-solution correspondence
      is exact only up to the discretisation's basis/scaling choices, and is
      labelled as such in the note.)

Output: a11_adjoint_mirror_out.txt (tee'd by the runner).
"""
import numpy as np
import sympy as sp
import time

from a9_kernel_test import PathTree, build_M
from a10_chaos_walsh import fwht, degree_profile


# ======================================================================= S4-S6

def symbolic_checks():
    print('=' * 74)
    print('S4: adjoint generation identity, GENERAL admissible field (sympy)')
    print('=' * 74)
    U, W, uh, wh = sp.symbols('U W uhat what')
    al, be, th = sp.symbols('alpha beta theta')
    q1, q2 = sp.symbols('q1 q2')
    kap = th * (th - be)

    # primal Riccati system (Q), attempt 8 Def 1.1 (b0 = 0):
    rho = 1 - be * U / 2
    V = 1 / rho
    D = uh * V
    lam = be * D / 2
    S = lam * W + wh
    A = kap + th * be * S / 2
    u = A * U + al * (2 - S) - lam * uh        # drift of U
    w = A * W - al * uh * V - lam * wh          # drift of W

    # involution field (Theorem D.6): m = (-U, -W, -uh, -wh), mu = (-u, -w)
    m1, m2 = -U, -W
    mh1, mh2 = -uh, -wh
    mu1, mu2 = -u, -w
    rhostar = 1 + be * m1 / 2                   # = rho identically
    print('rho* - rho == 0 :', sp.simplify(rhostar - rho) == 0)

    # Prop D.5's P-formula and the ansatz:
    A1 = mh1 + al * m2 + th * be * m1 * m2 / 2
    A2 = mh2 + al * m1 + th * be * m2 ** 2 / 2
    P = (A1 * q1 + A2 * q2) / rhostar
    p = m1 * q1 + m2 * q2

    # (A1)/(A2) integrands (these DEFINE the closed system for (q1,q2)):
    I1 = al * q2 - be * P / 2
    I2 = th * be * p / 2 + al * q1

    # Generation identity: p := m1 q1 + m2 q2 must satisfy (A3)
    #   dp = (kap p - 2 al q1) dt + P dB.
    # Ito on p (dm_i = mu_i dt + mh_i dB, dq_i = I_i dB, cross-var mh_i*I_i dt):
    drift_p = mu1 * q1 + mu2 * q2 + mh1 * I1 + mh2 * I2
    integ_p = mh1 * q1 + mh2 * q2 + m1 * I1 + m2 * I2
    r_drift = sp.simplify(sp.expand(sp.together(drift_p - (kap * p - 2 * al * q1))))
    r_integ = sp.simplify(sp.expand(sp.together(integ_p - P)))
    print('S4 residual, (A3) drift    :', r_drift)
    print('S4 residual, (A3) integrand:', r_integ)
    ok4 = (r_drift == 0) and (r_integ == 0)
    print('S4', 'PASSED' if ok4 else 'FAILED')
    print()

    print('=' * 74)
    print('S5: stage-2 specialisation (frozen field W = uhat = what = 0)')
    print('=' * 74)
    frz = {W: 0, uh: 0, wh: 0}
    I1f = sp.simplify(I1.subs(frz))
    I2f = sp.simplify(I2.subs(frz))
    c1_claim = al / rho
    c2_claim = al + th * be * (-U) / 2
    r5a = sp.simplify(I1f - c1_claim * q2)
    r5b = sp.simplify(I2f - c2_claim * q1)
    print('I1|frozen - (alpha/rho) q2                 :', r5a)
    print('I2|frozen - (alpha + th*be*m1/2) q1        :', r5b)
    # and with m1 = 2(rho-1)/beta  (i.e. U = -2(rho-1)/beta):
    g = sp.symbols('g', nonnegative=True)       # g := rho - 1 >= 0
    subU = {U: -2 * g / be}
    c2_sub = sp.simplify(c2_claim.subs(subU))
    print('c2 with m1 = 2(rho-1)/beta  ->', c2_sub, '   (claim: alpha + theta*g)')
    r5c = sp.simplify(c2_sub - (al + th * g))
    ok5 = (r5a == 0) and (r5b == 0) and (r5c == 0)
    print('S5', 'PASSED' if ok5 else 'FAILED')
    print()

    print('=' * 74)
    print('S6: the sign identity  c1*c2 = alpha*(alpha + theta*g)/(1+g), g = rho-1')
    print('=' * 74)
    c1_sub = sp.simplify(c1_claim.subs(subU))
    prod = sp.simplify(c1_sub * c2_sub)
    claim = al * (al + th * g) / (1 + g)
    r6 = sp.simplify(prod - claim)
    print('c1 =', c1_sub, ';  c2 =', c2_sub)
    print('c1*c2 - alpha*(alpha+theta*g)/(1+g) :', r6)
    ok6 = (r6 == 0)
    print('S6', 'PASSED' if ok6 else 'FAILED')
    print('   => for alpha >= 0, theta >= 0, g = rho-1 >= 0: c1*c2 >= 0 termwise;')
    print('      strict whenever alpha > 0.  (Theorem E.1: forced by no-bluffing +')
    print('      theta > 0 (staged-family definition) + rho >= 1 (attempt 6 Thm 2.3).)')
    print()
    return ok4 and ok5 and ok6


# ========================================================================== N1

def alpha2_profile(x, v0, eta, kwn, b, theta, tau2):
    """Attempt 7 Lemma 5.1's inversion: the F_{t1}-measurable stage-2 rate
    abar_2(x) manufacturing V0(x) = v0(1 + eta cos kx) at tau2."""
    kap = theta * (theta - b)               # < 0 for 0 < theta < b
    V0 = v0 * (1.0 + eta * np.cos(kwn * x))
    return np.abs(kap) * (1.0 / V0 - 1.0) / (b * (np.exp(np.abs(kap) * tau2) - 1.0)), V0


def stage2_coeffs(tau, a2, b, theta):
    """c1(tau), c2(tau) of the comparison flow at time-to-maturity tau in
    [0, tau2], for stage-2 rate a2 (a fixed real >= 0): rho = 1 + b*Gamma,
    Gamma = a2 (1 - e^{-kap tau})/kap, c1 = a2/rho, c2 = a2 + theta*(rho-1)."""
    kap = theta * (theta - b)
    Gamma = a2 * (1.0 - np.exp(-kap * tau)) / kap
    rho = 1.0 + b * Gamma
    return a2 / rho, a2 + theta * (rho - 1.0), rho


def mc_flow():
    print('=' * 74)
    print('N1: the stage-2 comparison flow -- hyperbolicity, moments, sup-growth')
    print('=' * 74)
    a, b, theta = 2.0, 4.0, 1.0
    kwn, v0, eta, tau2 = 1.4, 1e-2, 0.30, 1.5
    Theta_bound = 2.0

    # (a) hyperbolicity along the actual trajectory, and admissibility
    xs = np.linspace(-np.pi / kwn, np.pi / kwn, 481)
    a2s, V0s = alpha2_profile(xs, v0, eta, kwn, b, theta, tau2)
    print(f'admissibility: max abar_2 over x = {a2s.max():.6f}  (need <= Theta = {Theta_bound})')
    taus = np.linspace(1e-4, tau2, 600)
    c1c2_min = np.inf
    for a2 in (a2s.min(), a2s.max(), a2s[len(a2s) // 2]):
        c1, c2, rho = stage2_coeffs(taus, a2, b, theta)
        c1c2_min = min(c1c2_min, (c1 * c2).min())
    print(f'min over (x-extremes, tau-grid) of c1*c2 = {c1c2_min:.6e}  (> 0: hyperbolic everywhere)')
    print(f'  [independent reproduction, along the trajectory in tau, of verifier 2 grid finding]')

    # fix the spatial point x' = 0 (V0 max => a2 moderate) for the flow MC
    a2, V00 = alpha2_profile(np.array([0.0]), v0, eta, kwn, b, theta, tau2)
    a2 = float(a2[0])
    print(f"x'=0: V0 = {V00[0]:.4f}, abar_2 = {a2:.4f}")

    # (b)+(c) Euler-Maruyama on r in [t1, T], i.e. tau = tau2 - (r - t1)
    rng = np.random.default_rng(1234)
    for nsteps in (1500, 3000):
        dt = tau2 / nsteps
        for Npaths in (20000, 200000):
            q1 = np.ones(Npaths)
            q2 = np.zeros(Npaths)
            sup = np.ones(Npaths)
            for j in range(nsteps):
                tau = tau2 - j * dt
                c1, c2, _ = stage2_coeffs(tau, a2, b, theta)
                dB = rng.normal(0.0, np.sqrt(dt), Npaths)
                q1n = q1 + c1 * q2 * dB
                q2n = q2 + c2 * q1 * dB
                q1, q2 = q1n, q2n
                nrm = np.sqrt(q1 ** 2 + q2 ** 2)
                np.maximum(sup, nrm, out=sup)
            m2 = np.mean(q1 ** 2 + q2 ** 2)
            m4 = np.mean((q1 ** 2 + q2 ** 2) ** 2)
            print(f'  nsteps={nsteps:>5} N={Npaths:>7}: E|q_T|^2={m2:.4f}  E|q_T|^4={m4:.4f}  '
                  f'max_path sup|q|={sup.max():.3f}  q(0.999)-sup quantile={np.quantile(sup, 0.999):.3f}')
    print('  reading: moments stable across dt and N (moments-class premise of E.3);')
    print('  the sample max of sup|q| keeps growing with N (L^infty-unbounded, E.1(iii)).')

    # (d) the deterministic Girsanov skeleton
    print()
    print('  skeleton phi\' = (-(1/2) c1 c2 I + lam*Theta(tau)) phi,  phi(0) = (1,0):')
    for lam in (1.0, 2.0, 4.0, 8.0):
        nst = 20000
        dtb = tau2 / nst
        ph = np.array([1.0, 0.0])
        for j in range(nst):
            tau = tau2 - j * dtb
            c1, c2, _ = stage2_coeffs(tau, a2, b, theta)
            Th = np.array([[0.0, c1], [c2, 0.0]])
            ph = ph + dtb * (-(0.5 * c1 * c2) * ph + lam * (Th @ ph))
        print(f'    lam={lam:>4.1f}: |phi(tau2)| = {np.linalg.norm(ph):.6e}')
    print('  reading: reachable norm grows without bound in lam -- the support-theorem')
    print('  skeleton of Proposition E.1(iii), computed explicitly.')
    print()


# ========================================================================== N2

def left_vector_walsh():
    print('=' * 74)
    print('N2: Walsh profile of the minimal LEFT singular vector (adjoint shadow)')
    print('=' * 74)
    Lstar = 1.570
    for L in (1.0, Lstar):
        for n in (8, 10):
            for eta, tag in ((0.30, 'main'), (0.0, 'ctrl')):
                t0 = time.time()
                tree = PathTree(L, n)
                M, dim = build_M(tree, 2.0, 4.0, 1.0, 1e-2, eta, 1.4)
                Umat, sv, Vt = np.linalg.svd(M)
                smin = sv[-1]
                lvec = Umat[:, -1]           # minimal LEFT singular vector
                rvec = Vt[-1, :]             # minimal right (attempt 10's object)
                profL = degree_profile(lvec, n)
                profR = degree_profile(rvec, n)
                meanL = float(np.sum(np.arange(n) * profL))
                el = time.time() - t0
                print(f'L={L:<6.3f} n={n:<3} {tag} dim={dim:<5} sigma_min={smin:.3e} '
                      f'left: mass(deg<=3)={profL[:4].sum():.6f} mean_deg={meanL:.3f}  '
                      f'right: 1-mass(deg0)={1.0 - profR[0]:.3e}  ({el:.0f}s)')
        print()
    print('  reading (see a11_left_diag.py for full profiles): the left (adjoint-')
    print('  shadow) near-null direction is essentially pure Walsh DEGREE 1 (plus a')
    print('  small degree-3 residue), is IDENTICAL between main and control (where')
    print('  the continuum kernel is provably empty), and shows no chaos-mass')
    print('  migration under refinement -- i.e. it lies inside the finite-chaos')
    print('  sector Theorem E.4 proves kernel-free, and its main/control identity')
    print('  marks it as generic discretisation conditioning, not a forming mode.')


if __name__ == '__main__':
    ok = symbolic_checks()
    print('SYMBOLIC CHECKS:', 'ALL PASSED' if ok else '*** FAILURE ***')
    print()
    mc_flow()
    left_vector_walsh()
