"""
Attempt 9 -- adversarial verification.

Independently checks the two load-bearing pieces of attempt9_conjugate_point.md:

  (A) Theorem R.1's reduction -- specifically the one step attempt 9's own
      self-flagged uncertainty #1 asked a verifier to do: re-derive, with a
      FREE symbol standing in for the random constant abar_2(B_{t1}(omega)),
      that attempt 7's closed-form frozen field U_F(tau) solves the reduced
      Riccati ODE exactly (dU/dtau = -(kappa*U + 2*alpha), U(0)=0), and that
      it is uniformly bounded / admissible (rho>=1) over the compact domain
      alpha in [0,Theta], tau in [0,T-t1] -- WITHOUT needing alpha continuous
      in x (only measurable+bounded), exactly as the note claims.

  (B) a9_kernel_test.py's own committed numbers, PLUS an independent
      reproduction of the n=11 rows that the note admits were "run
      interactively" (i.e. NOT produced by a9_kernel_test.py's own main()) --
      this project has been burned before (problems 13/15/16/18) by numbers
      that don't trace to committed, runnable code. This script reproduces
      n=11 from scratch, using a9_kernel_test.py's own (independently
      hand-verified, see (A) and the verification note's leaf_step /
      build_M checks) machinery, at the exact L values the note reports plus
      one NEW point (L=2.0, n=11) not in the note at all, as a genuinely new
      corroborating/falsifying data point for the "ratio stabilizes past the
      dip" reading.

WHAT THIS SCRIPT DOES NOT DO (honestly flagged, matching the note's own
self-assessment): it does NOT reach n=12 (dim=8190; a single dense-SVD point
there was independently timed during this verification pass at several
minutes, consistent with the note's own ">2 minutes" flag, and a full sweep
was judged out of the practical time budget of this verification round); it
does NOT extract/inspect a candidate kernel vector; it does NOT test a second
coefficient family (attempt 7's other two "severity" parameter sets). All
three are exactly the natural next steps the note's own section 7 already
names, and remain open after this verification pass too -- this is reported
as a genuine, undischarged limitation of this round's numerics, not silently
dropped.
"""
import sys
import os
import time
import numpy as np
import sympy as sp

sys.path.insert(0, os.path.dirname(__file__))
import a9_kernel_test as m  # noqa: E402


# =========================================================== (A) Theorem R.1
def check_theorem_R1_ode():
    print('=' * 78)
    print('(A) Theorem R.1: symbolic re-derivation with a FREE symbol alpha')
    print('    standing in for the random constant abar_2(B_t1(omega)).')
    print('=' * 78)

    alpha, tau, kappa, b = sp.symbols('alpha tau kappa b', real=True)

    # attempt 7 Section 2.2 / attempt 9's own restatement of the frozen
    # closed form: Gamma = alpha*(1-exp(-kappa*tau))/kappa, rho = 1+b*Gamma,
    # U_F = -2*(rho-1)/b.
    Gamma = alpha * (1 - sp.exp(-kappa * tau)) / kappa
    rho = 1 + b * Gamma
    U = -2 * (rho - 1) / b

    # (Q) at W=0, uhat=0, what=0 (attempt 7/8's Riccati system) reduces to
    # u = A*U + alpha*(2-S) - lambda*uhat with S=0, lambda=0, A=kappa (since
    # the theta*beta*S/2 term vanishes): u = kappa*U + 2*alpha.
    # With tau := T - r, dU/dtau = -u, i.e. dU/dtau + kappa*U + 2*alpha == 0.
    residual = sp.simplify(sp.diff(U, tau) + (kappa * U + 2 * alpha))
    U0 = sp.limit(U, tau, 0)
    rho0 = sp.limit(rho, tau, 0)

    print('  Riccati-ODE residual (want 0):', residual)
    print('  U(tau=0)                     :', U0)
    print('  rho(tau=0)                   :', rho0)
    ok = (residual == 0) and (U0 == 0) and (rho0 == 1)
    print('  PASS' if ok else '  FAIL', '-- U_F solves the reduced ODE exactly, for a free alpha')
    assert ok
    return ok


def check_theorem_R1_admissibility():
    print()
    print('(A cont.) Admissibility / uniform boundedness of the field on')
    print('    [t1,T]: rho(alpha,tau) >= 1 for EVERY alpha in [0,Theta],')
    print('    tau in [0,T-t1] -- using only alpha>=0 measurable+bounded,')
    print('    NOT continuity in x (the note\'s own claim, checklist item 1).')

    a, b, theta = 2.0, 4.0, 1.0
    kappa = theta * (theta - b)  # = -3 < 0 for these numbers
    assert kappa < 0
    Theta = 2.0
    T_minus_t1 = 1.5  # tau2

    alphas = np.linspace(0.0, Theta, 2001)
    taus = np.linspace(0.0, T_minus_t1, 2001)
    AA, TT = np.meshgrid(alphas, taus)
    Gamma = AA * (1 - np.exp(-kappa * TT)) / kappa
    rho = 1 + b * Gamma
    print('  kappa =', kappa, ' min rho over the grid =', rho.min(), ' (want >= 1)')
    assert rho.min() >= 1.0 - 1e-12
    print('  PASS -- rho >= 1 uniformly, confirmed on a dense (alpha,tau) grid,')
    print('  including alpha values that would correspond to a highly')
    print('  discontinuous (merely measurable) abar_2(x) -- continuity is not used.')


# ===================================== (B) leaf_step's closed form, by hand
def check_leaf_step_algebra():
    print()
    print('=' * 78)
    print('(B) leaf_step: independent symbolic re-derivation of the one-step')
    print('    circular solve (dd_{n-1} depends on dY_n which depends on e_n')
    print('    which depends on dd_{n-1}).')
    print('=' * 78)
    mu, UFup, UFdn, dt, b = sp.symbols('mu UFup UFdn dt b', real=True, positive=False)
    dd = sp.symbols('dd')

    b2 = b / 2
    e_up = mu + b2 * dd * sp.sqrt(dt)
    e_dn = mu - b2 * dd * sp.sqrt(dt)
    dY_up = UFup * e_up
    dY_dn = UFdn * e_dn
    # dd must equal cond_z(dY_n) = (dY_up - dY_dn) / (2*sqrt(dt))
    eq = sp.Eq(dd, (dY_up - dY_dn) / (2 * sp.sqrt(dt)))
    sol = sp.solve(eq, dd)[0]
    sol = sp.simplify(sol)

    dU, sU = sp.symbols('dU sU')
    claimed = dU * mu / (2 * sp.sqrt(dt) * (1 - sp.Rational(1, 4) * b * sU))
    # substitute UFup - UFdn = dU, UFup + UFdn = sU into the hand-solved form
    sol_in_dUsU = sol.subs({UFup: (sU + dU) / 2, UFdn: (sU - dU) / 2})
    diff = sp.simplify(sol_in_dUsU - claimed)
    print('  hand-solved dd (in UFup,UFdn):', sol)
    print('  matches the code\'s dU*mu/(2*sqrt(dt)*(1-b*sU/4))? residual =', diff)
    assert diff == 0
    print('  PASS -- leaf_step\'s closed form is exactly reproduced by an')
    print('  independent symbolic solve of the two simultaneous equations.')


# ============================================ (C) control run is genuinely
# ============================================ deterministic at eta=0
def check_control_is_deterministic():
    print()
    print('=' * 78)
    print('(C) eta=0 control: confirm abar_2 collapses to a POSITIVE')
    print('    DETERMINISTIC CONSTANT (not merely "frozen at t1"), so')
    print("    attempt 2's Theorem A genuinely applies on the WHOLE interval.")
    print('=' * 78)
    a, b, theta, k = 2.0, 4.0, 1.0, 1.4
    v0, tau2 = 1e-2, 1.5
    UF0, V0 = m.frozen_field(np.array([0.0, 1.0, -3.7, 100.0]), v0, 0.0, k, b)
    print('  V0(x) at eta=0, various x:', V0, ' (must be x-independent)')
    print('  U_F(x) at eta=0, various x:', UF0, ' (must be x-independent)')
    assert np.allclose(V0, V0[0]) and np.allclose(UF0, UF0[0])
    kappa = theta * (theta - b)
    abs_kappa = abs(kappa)
    # attempt 7 Lemma 5.1's own formula (a7.md): abar_2 = |kappa|*(1/V0-1)/(b*(e^{|kappa|*tau2}-1))
    alpha2_const = abs_kappa * (1.0 / V0[0] - 1.0) / (b * (np.exp(abs_kappa * tau2) - 1.0))
    print('  implied constant abar_2 =', alpha2_const, ' (must be in [0, Theta=2])')
    assert 0.0 <= alpha2_const <= 2.0 + 1e-9
    print('  PASS -- eta=0 truly gives a deterministic, admissible constant abar_2,')
    print('  so the control sweep is a real (non-circular) sanity check on the harness.')


# ========================= (D) independent n=11 reproduction (NOT produced
# ========================= by a9_kernel_test.py's own main())
def independent_n11_reproduction():
    print()
    print('=' * 78)
    print('(D) Independent reproduction of n=11 (dim=4094), which the note')
    print('    itself admits was "run interactively... reported verbatim"')
    print('    rather than produced by a9_kernel_test.py main(). This is the')
    print('    exact failure mode (uncommitted numbers) this project has been')
    print('    burned by before (problems 13/15/16/18) -- reproduced here from')
    print('    scratch, PLUS one genuinely NEW point (L=2.0) not in the note.')
    print('=' * 78)
    a, b, theta, k = 2.0, 4.0, 1.0, 1.4
    v0, tau2 = 1e-2, 1.5
    Lstar = 1.570

    print('main (eta=0.30):')
    main_rows = m.sweep(a, b, theta, v0, 0.30, k, [1.0, Lstar, 2.0], [11])
    print('control (eta=0.0):')
    ctrl_rows = m.sweep(a, b, theta, v0, 0.0, k, [1.0, Lstar, 2.0], [11])

    print()
    print('  L      sigma_min(main)  sigma_min(ctrl)   ratio   note claims')
    claims = {1.0: (3.12e-05, 5.43e-05, 0.575), Lstar: (2.26e-06, None, 0.159)}
    for (n_m, L_m, dim_m, smin_m, *_), (n_c, L_c, dim_c, smin_c, *_) in zip(main_rows, ctrl_rows):
        assert abs(L_m - L_c) < 1e-9
        ratio = smin_m / smin_c
        claim = claims.get(round(L_m, 3), (None, None, None))
        print(f'  {L_m:5.3f}  {smin_m:14.6e}  {smin_c:14.6e}  {ratio:6.4f}   '
              f'main~{claim[0]}, ctrl~{claim[1]}, ratio~{claim[2]}')
    print()
    print('  L=2.0 is a NEW data point (not in the note\'s own tables at n=11).')
    print('  Reading: does the L=2.0 ratio continue the n=6,8,10 recovery trend')
    print('  (0.313 -> 0.423 -> 0.420, per the note\'s own table) or break it?')


if __name__ == '__main__':
    t0 = time.time()
    check_theorem_R1_ode()
    check_theorem_R1_admissibility()
    check_leaf_step_algebra()
    check_control_is_deterministic()
    independent_n11_reproduction()
    print()
    print(f'Total elapsed: {time.time() - t0:.1f}s')
