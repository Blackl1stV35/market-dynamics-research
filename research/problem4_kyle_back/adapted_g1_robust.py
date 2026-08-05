"""
Gap G1 attempt 4 -- robustness / anti-artifact pass for adapted_g1_tree.py.

Questions this answers (all of them are "is the headline a discretisation artifact?"):

  Q1  Frozen coefficients: does sigma_min(Phi) stay bounded away from 0 as n grows?
      (If it went to 0 for frozen too, the adapted near-singularity would be noise.)
  Q2  Frozen: does (I - T)d = h*d converge at O(dt)?  Does lambda_min(sym(I-T)) -> 1?
  Q3  Adapted: best sigma_min found, as a function of n and T.  Is the near-kernel
      vector a genuine spread-out process, or one degenerate node?
  Q4  Coercivity constant lambda_min(sym(I-T)) for optimised adapted coefficients,
      as a function of T: does it cross 0?
  Q5  Direct residual check on the best near-kernel: ||Phi(d,s)|| / ||(d,s)||, and
      whether the corresponding (e, delta, sigma) really solve the three equations.
"""

import numpy as np
from numpy.linalg import svd, eigvalsh
from adapted_g1_tree import (frozen_coefs, gamma_weight, loop_operator_apply,
                             full_system_apply, forward_e, operator_matrix,
                             h2_weights, h2_inner, flatten, unflatten,
                             coercivity_constant, full_sigma_min)


def sec(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


def rand_adapted(rng, n, Theta, L1):
    return {
        "alphabar": [rng.uniform(0, Theta, 2 ** k) for k in range(n)],
        "beta": [rng.uniform(0, L1, 2 ** k) for k in range(n)],
        "thetabar": [rng.uniform(-Theta, Theta, 2 ** k) for k in range(n)],
    }


def clip(c, n, Theta, L1):
    for k in range(n):
        c["alphabar"][k] = np.clip(c["alphabar"][k], 0.0, Theta)
        c["beta"][k] = np.clip(c["beta"][k], 0.0, L1)
        c["thetabar"][k] = np.clip(c["thetabar"][k], -Theta, Theta)
    return c


def search(objective, n, T, Theta, L1, rng, restarts=5, iters=250):
    dt = T / n
    best, best_c = np.inf, None
    for _ in range(restarts):
        c = clip(rand_adapted(rng, n, Theta, L1), n, Theta, L1)
        val = objective(c, n, dt)
        step = 0.6
        for it in range(iters):
            cand = {kk: [v.copy() for v in c[kk]] for kk in c}
            key = ["alphabar", "beta", "thetabar"][it % 3]
            for k in range(n):
                cand[key][k] += rng.normal(0, step, 2 ** k)
            cand = clip(cand, n, Theta, L1)
            v2 = objective(cand, n, dt)
            if v2 < val:
                val, c = v2, cand
            else:
                step *= 0.99
        if val < best:
            best, best_c = val, c
    return best, best_c


def obj_sigma(c, n, dt):
    return full_sigma_min(c, n, dt)[0]


def obj_coerc(c, n, dt):
    return coercivity_constant(c, n, dt)[0]


def main():
    rng = np.random.default_rng(7)

    # ------------------------------------------------------------------ Q1 + Q2
    sec("Q1/Q2  FROZEN baseline vs n  (T = 3, alphabar=.8, beta=.9, thetabar=.5)")
    T = 3.0
    print("   n     sigma_min(Phi)   lambda_min(sym(I-T))   min h    rel.err (I-T)d vs h*d")
    for n in [4, 5, 6, 7, 8, 9]:
        dt = T / n
        cf = frozen_coefs(n, dt, lambda t: 0.8, lambda t: 0.9, lambda t: 0.5)
        sm, _ = full_sigma_min(cf, n, dt)
        cc, _ = coercivity_constant(cf, n, dt)
        Gam, _ = gamma_weight(cf, n, dt)
        hv = [float((1 + cf["beta"][k] * Gam[k])[0]) for k in range(n)]
        d = [rng.normal(size=2 ** k) for k in range(n)]
        Td = loop_operator_apply(d, cf, n, dt)
        rel = max(float(np.max(np.abs((d[k] - Td[k]) - hv[k] * d[k]))
                        / max(1e-12, np.max(np.abs(hv[k] * d[k])))) for k in range(n))
        print(f"  {n:2d}     {sm:11.6f}      {cc:11.6f}        {min(hv):.5f}    {rel:.4f}")

    # ---------------------------------------------------------------------- Q3
    sec("Q3  ADAPTED search: best sigma_min(Phi) vs n   (T = 3, Theta = L1 = 1)")
    print("   n     best sigma_min (adapted)     frozen ref")
    store = {}
    for n in [4, 5, 6, 7]:
        dt = T / n
        cf = frozen_coefs(n, dt, lambda t: 0.8, lambda t: 0.9, lambda t: 0.5)
        fr, _ = full_sigma_min(cf, n, dt)
        b, bc = search(obj_sigma, n, T, 1.0, 1.0, rng,
                       restarts=(5 if n < 7 else 3), iters=(250 if n < 7 else 160))
        store[n] = (b, bc)
        print(f"  {n:2d}     {b:.3e}                  {fr:.6f}")

    # ---------------------------------------------------------------------- Q5
    sec("Q5  Is the best near-kernel a genuine nonzero solution?  (n = 6)")
    n = 6
    dt = T / n
    b, bc = store[6]
    M = operator_matrix(lambda d, s: tuple(
        ([full_system_apply(d, s, bc, n, dt)[0][k] - d[k] for k in range(n)],
         [full_system_apply(d, s, bc, n, dt)[1][k] - s[k] for k in range(n)])),
        n, dt, blocks=2)
    U, S, Vt = svd(M)
    v = Vt[-1]                      # H^2-orthonormal coords of the near-kernel
    w = flatten(h2_weights(n, dt))
    N = w.size
    d = unflatten(v[:N] / np.sqrt(w), n)
    s = unflatten(v[N:] / np.sqrt(w), n)
    Zd, Zs = full_system_apply(d, s, bc, n, dt)
    res = np.sqrt(h2_inner([Zd[k] - d[k] for k in range(n)], [Zd[k] - d[k] for k in range(n)], n, dt)
                  + h2_inner([Zs[k] - s[k] for k in range(n)], [Zs[k] - s[k] for k in range(n)], n, dt))
    nrm = np.sqrt(h2_inner(d, d, n, dt) + h2_inner(s, s, n, dt))
    print(f"  smallest singular value                 = {S[-1]:.3e}")
    print(f"  ||Phi(d,s)||_H2 / ||(d,s)||_H2          = {res/nrm:.3e}")
    print(f"  ||d||^2 / ||(d,s)||^2                   = {h2_inner(d,d,n,dt)/nrm**2:.4f}")
    print(f"  ||s||^2 / ||(d,s)||^2                   = {h2_inner(s,s,n,dt)/nrm**2:.4f}")
    frac = [h2_inner([d[j] if j == k else np.zeros(2**j) for j in range(n)],
                     [d[j] if j == k else np.zeros(2**j) for j in range(n)], n, dt) / nrm**2
            for k in range(n)]
    print(f"  H2 mass of d by time level              = {['%.3f' % f for f in frac]}")
    e = forward_e(d, s, bc, n, dt)
    print(f"  max |e| over the tree                   = {max(float(np.abs(x).max()) for x in e):.4f}")
    Gam, Zet = gamma_weight(bc, n, dt)
    print(f"  min h at the minimiser                  = "
          f"{min(float((1+bc['beta'][k]*Gam[k]).min()) for k in range(n)):.4f}   (>= 1 as proven)")
    print(f"  max |zeta| at the minimiser             = "
          f"{max(float(np.abs(Zet[k]).max()) for k in range(n)):.4f}")
    ab_neg = min(float(bc["alphabar"][k].min()) for k in range(n))
    print(f"  min alphabar at the minimiser           = {ab_neg:.4f}   (>= 0: NO bluffing)")

    # ---------------------------------------------------------------------- Q4
    sec("Q4  Coercivity constant lambda_min(sym(I-T)) for optimised adapted coefs vs T")
    print("   T      n     best lambda_min      frozen value")
    for (TT, nn) in [(1.0, 6), (3.0, 6), (6.0, 6), (12.0, 6), (24.0, 6), (48.0, 6)]:
        ddt = TT / nn
        cf = frozen_coefs(nn, ddt, lambda t: 1.0, lambda t: 1.0, lambda t: 0.0)
        fr, _ = coercivity_constant(cf, nn, ddt)
        b, _ = search(obj_coerc, nn, TT, 1.0, 1.0, rng, restarts=4, iters=200)
        print(f"  {TT:5.1f}  {nn:3d}     {b:12.6f}       {fr:.6f}")


if __name__ == "__main__":
    main()
