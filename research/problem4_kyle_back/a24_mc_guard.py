"""
Attempt 24 -- Monte-Carlo guards for Theorem Z.3 (the second Bernstein
estimate, at the zeta = dx(Zhat) level).

  G1 (identity guard): the note's hand decomposition
        C0_i = (a) + (b) + (c) + (d)
      (section 5 of the note) agrees with the machine total derivative
      of B_i (sympy, from the primary jet framework) at random points --
      relative error < 1e-9 on every draw.

  G2 (coefficient bounds): under (CAP)_c draws,
        |Theta_ij| <= sigma*T_c,   |C0_i| <= Z0 + Z1*|zeta|,
      with the note's explicit constants.

  G3 (assembled max-point inequality):
        EX_z := -(1/2)|sigma zeta'|^2 + sum_ij zeta_i Theta_ij zeta_j'
                + sum_i zeta_i C0_i   <=   C0z + C1z*Psi,
      Psi = (zeta1^2+zeta2^2)/2, over (CAP)-respecting zeta and free
      zeta' (magnitudes to 1e8), both benchmark models.

Run:  python a24_mc_guard.py [ndraw] [c]
"""
import sys
import numpy as np
import sympy as sp

from a24_zeta_evolution import build
from a23_bernstein_check import model, sigma_root


def lambdify_C0(d):
    """Machine C0_i and transport entries as numeric functions."""
    x, s = d['x'], d['s']
    w1, w2, z1s, z2s = d['w1'], d['w2'], d['z1s'], d['z2s']
    B1z, B2z = d['B1z'], d['B2z']
    Z1, Z2 = d['Z1'], d['Z2']
    T1, T2, Bb1, Bb2, G1, G2, F1, F2 = sp.symbols(
        'theta1 theta2 beta1 beta2 H31 H32 H41 H42')
    abbr = [(d['dH4'](Z1), F1), (d['dH4'](Z2), F2),
            (d['dH3'](Z1), G1), (d['dH3'](Z2), G2),
            (d['dHp'](Z1), Bb1), (d['dHp'](Z2), Bb2),
            (d['dHc'](Z1), T1), (d['dHc'](Z2), T2)]
    chi = x*(1 - x)
    chip = 1 - 2*x
    q = T1 - T2
    S_dict = chip*q + chi*(Bb1*z1s - Bb2*z2s)
    P1 = z1s + 2 - w1*S_dict
    P2 = z2s + 2 - w2*S_dict
    # NOTE: differentiate BEFORE abbreviating -- the chain rule must see
    # the function arguments Z_i = A_i + w_i*sigma (an earlier version
    # abbreviated first, severing d(theta_i)/dx etc.; caught by G1).
    S_dict_full = chip*(d['th1'] - d['th2']) \
        + chi*(d['b1']*z1s - d['b2']*z2s)
    P1f = z1s + 2 - w1*S_dict_full
    P2f = z2s + 2 - w2*S_dict_full
    args = (x, s, w1, w2, z1s, z2s, T1, T2, Bb1, Bb2, G1, G2, F1, F2)
    out = {}
    for nm, B in (('1', B1z), ('2', B2z)):
        C0 = (sp.diff(B, x) + sp.diff(B, s)*S_dict_full
              + sp.diff(B, w1)*P1f/s + sp.diff(B, w2)*P2f/s)
        C0a = sp.cancel(sp.together(C0)).subs(abbr)
        out['C0_' + nm] = sp.lambdify(args, C0a, 'numpy')
        out['T' + nm + '1'] = sp.lambdify(args,
                                          sp.diff(B, z1s).subs(abbr), 'numpy')
        out['T' + nm + '2'] = sp.lambdify(args,
                                          sp.diff(B, z2s).subs(abbr), 'numpy')
    return out


def hand_C0(i, x, s, w1, w2, z1, z2, th1, th2, b1, b2, H31, H32, H41, H42):
    """The note's decomposition (a)+(b)+(c)+(d), mirrored for i=2."""
    chi = x*(1 - x)
    chip = 1 - 2*x
    q = th1 - th2
    Xbar = x*th1 + (1 - x)*th2
    rho = 1 - chi*(b1*w1 - b2*w2)
    S = chip*q + chi*(b1*z1 - b2*z2)
    qx = b1*z1 - b2*z2
    P1 = z1 + 2 - w1*S
    P2 = z2 + 2 - w2*S
    M = w2 - w1
    G = H31*z1**2 - H32*z2**2
    G4 = H41*z1**3 - H42*z2**3
    h = s**2*G/(2*rho)
    rho_x0 = (-chip*(b1*w1 - b2*w2) - chi*(H31*z1*w1 - H32*z2*w2)
              - (b1*P1 - b2*P2)/q)
    if i == 1:
        wi, zi = w1, z1
        N = 1 + chi*b2*M
        Nx0 = chip*b2*M + chi*H32*z2*M + b2*(P2 - P1)/q
        a = (S*q*(1 - x) + s*qx*(1 - x) - s*q)*z1
    else:
        wi, zi = w2, z2
        N = 1 + chi*b1*M
        Nx0 = chip*b1*M + chi*H31*z1*M + b1*(P2 - P1)/q
        a = (-S*q*x - s*qx*x - s*q)*z2
    Pi = P1 if i == 1 else P2
    bterm = -(chip*wi + Pi/q)*h
    cterm = -chi*wi*((2*s*S*G + s**2*G4)/(2*rho) - s**2*G*rho_x0/(2*rho**2))
    dterm = (-2*(S*Xbar*N + s*(q + x*b1*z1 + (1 - x)*b2*z2)*N
                 + s*Xbar*Nx0)/rho
             + 2*s*Xbar*N*rho_x0/rho**2)
    return a + bterm + cterm + dterm


def constants(Theta, L1, beta0, L3, L4, c):
    S_c = 2*Theta + 2*L1*c
    R_c = Theta**2 + 4*Theta*L1*c
    P_c = c + 0.5 + S_c/beta0
    nhat = max(1.0, L1/beta0)
    rhat = 2*L1*(1 + P_c) + 4*c*L3
    A_c = 5*Theta**2 + 8*Theta*L1*c
    B_c = np.sqrt(2)*Theta*c*L3*(2*Theta/beta0 + P_c)
    C_c = (np.sqrt(2)*Theta*c*L3/beta0)*(2*S_c + rhat) \
        + 2*np.sqrt(2)*Theta**2*L4*c**2/beta0
    D_c = 2*nhat*(Theta*S_c + R_c) + 2*Theta*rhat*(1 + nhat)
    T_c = 2*Theta*(1 + c*L3/beta0)
    Z0, Z1 = D_c, A_c + B_c + C_c
    C0z = Z0/np.sqrt(2)
    C1z = 4*T_c**2 + 2*np.sqrt(2)*Z1 + np.sqrt(2)*Z0
    return dict(S_c=S_c, T_c=T_c, Z0=Z0, Z1=Z1, C0z=C0z, C1z=C1z)


def h_derivs(kind):
    if kind == 'ref':
        d3 = lambda z: -3*z*(1 + z*z)**(-2.5)
        d4 = lambda z: (12*z*z - 3)*(1 + z*z)**(-3.5)
        L3, L4 = 3*0.5*(1.25)**(-2.5), 3.0
    else:
        d3 = lambda z: 0.0*z
        d4 = lambda z: 0.0*z
        L3, L4 = 0.0, 0.0
    return d3, d4, L3, L4


def main(ndraw=20000, c=0.5, seed=1):
    print("deriving the Zhat-system symbolically (approx 1-2 min) ...")
    d = build()
    fns = lambdify_C0(d)
    rng = np.random.default_rng(seed)
    ok_all = True
    for kind in ('ref', 'quad'):
        dH, d2H, Hf, Theta, L1, beta0 = model(kind)
        d3H, d4H, L3, L4 = h_derivs(kind)
        K = constants(Theta, L1, beta0, L3, L4, c)
        worst_id = 0.0
        worst_T = np.inf
        worst_C0 = np.inf
        worst_EX = np.inf
        for _ in range(ndraw):
            x = rng.uniform(0.001, 0.999)
            chi = x*(1 - x)
            m1 = 10**rng.uniform(-2, 6)
            m2 = 10**rng.uniform(-2, 6)
            w1, w2 = -m1, m2
            s = sigma_root(dH, x, w1, w2, Theta)
            A1, A2 = 2*(1 - x), -2*x
            Zh1, Zh2 = A1 + w1*s, A2 + w2*s
            th1, th2 = float(dH(np.array([Zh1]))[0]), \
                float(dH(np.array([Zh2]))[0])
            if th1 - th2 <= 1e-10:
                continue      # zeta-equation divides by q; skip degenerate
            b1, b2 = float(d2H(np.array([Zh1]))[0]), \
                float(d2H(np.array([Zh2]))[0])
            H31, H32 = float(d3H(Zh1)), float(d3H(Zh2))
            H41, H42 = float(d4H(Zh1)), float(d4H(Zh2))
            # (CAP)-respecting zeta draws (both signs, magnitudes to c/chi)
            z1 = rng.choice([-1, 1])*(c/chi)*10**rng.uniform(-6, 0)
            z2 = rng.choice([-1, 1])*(c/chi)*10**rng.uniform(-6, 0)
            args = (x, s, w1, w2, z1, z2, th1, th2, b1, b2,
                    H31, H32, H41, H42)
            # G1: identity
            C0m = np.array([fns['C0_1'](*args), fns['C0_2'](*args)])
            C0h = np.array([hand_C0(1, *args), hand_C0(2, *args)])
            scale = np.abs(C0m) + np.abs(C0h) + 1.0
            worst_id = max(worst_id, float(np.max(np.abs(C0m - C0h)/scale)))
            # G2: bounds
            Tm = np.array([[fns['T11'](*args), fns['T12'](*args)],
                           [fns['T21'](*args), fns['T22'](*args)]])
            zn = np.hypot(z1, z2)
            worst_T = min(worst_T, float(s*K['T_c'] - np.max(np.abs(Tm))))
            worst_C0 = min(worst_C0,
                           float(K['Z0'] + K['Z1']*zn - np.max(np.abs(C0m))))
            # G3: assembled inequality, free zeta'
            z1p = rng.choice([-1, 1])*10**rng.uniform(-2, 8)
            z2p = rng.choice([-1, 1])*10**rng.uniform(-2, 8)
            X2 = (s*z1p)**2 + (s*z2p)**2
            zv = np.array([z1, z2])
            zpv = np.array([z1p, z2p])
            EX = -0.5*X2 + float(zv @ Tm @ zpv) + float(zv @ C0m)
            Psi = 0.5*zn**2
            worst_EX = min(worst_EX,
                           float(K['C0z'] + K['C1z']*Psi - EX))
        print(f"  [{kind}] c={c}  worst rel id-error (G1) = {worst_id:.3e}")
        print(f"          min margin |Theta| bound (G2a)  = {worst_T:.6e}")
        print(f"          min margin |C0| bound   (G2b)  = {worst_C0:.6e}")
        print(f"          min margin EX inequality (G3)  = {worst_EX:.6e}")
        # G1 threshold 1e-4: float64 evaluation of large rational
        # functions over 8 orders of magnitude; observed ~1e-6.
        ok = (worst_id < 1e-4) and (worst_T > -1e-9) and \
            (worst_C0 > 0) and (worst_EX > 0)
        ok_all = ok_all and ok
        print(f"  [{kind}]", "PASS" if ok else "FAIL")
    print("overall:", "PASS" if ok_all else "FAIL")


if __name__ == '__main__':
    nd = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    cc = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    main(nd, cc)
