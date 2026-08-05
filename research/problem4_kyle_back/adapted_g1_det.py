"""
Gap G1 attempt 4, section 7.3 -- the artifact-free singularity test.

The naive test ("is sigma_min(Phi) small?") is NOT discriminating: for FROZEN
coefficients, where attempt 2's Theorem A proves uniqueness, sigma_min(Phi) is already
~1e-3 on the tree (see adapted_g1_robust.py, Q1).  Replacement test:

    homotope alphabar -> lambda*alphabar, lambda in [0,1].  Every lambda keeps the
    coefficients admissible (0 <= lambda*alphabar <= Theta).  At lambda = 0 all drivers
    vanish, so Phi = -Id exactly and det Phi_0 = (-1)^dim != 0.  det Phi_lambda is a
    polynomial in lambda, hence continuous; a SIGN CHANGE therefore PROVES
    det Phi_{lambda*} = 0 for some lambda* in (0,1) -- a genuine nonzero solution of the
    full adapted system at admissible coefficients, independently of conditioning.

For FROZEN coefficients Theorem A forbids a sign change: that scan is the validation.
"""

import numpy as np
from numpy.linalg import slogdet, svd
from adapted_g1_tree import (frozen_coefs, gamma_weight, full_system_apply, forward_e,
                             operator_matrix, h2_weights, h2_inner, flatten, unflatten)


def phi_matrix(coefs, n, dt):
    def app(d, s):
        Zd, Zs = full_system_apply(d, s, coefs, n, dt)
        return [Zd[k] - d[k] for k in range(n)], [Zs[k] - s[k] for k in range(n)]
    return operator_matrix(app, n, dt, blocks=2)


def scaled(coefs, lam, n):
    return {"alphabar": [lam * coefs["alphabar"][k] for k in range(n)],
            "beta": [c.copy() for c in coefs["beta"]],
            "thetabar": [c.copy() for c in coefs["thetabar"]]}


def det_scan(coefs, n, dt, lams):
    sg, ld = [], []
    for lam in lams:
        s, l = slogdet(phi_matrix(scaled(coefs, lam, n), n, dt))
        sg.append(s); ld.append(l)
    return np.array(sg), np.array(ld)


def flips(sg):
    return int(sum(1 for i in range(1, len(sg)) if sg[i] != sg[i - 1]))


def rand_adapted(rng, n, Theta=1.0, L1=1.0):
    return {"alphabar": [rng.uniform(0, Theta, 2 ** k) for k in range(n)],
            "beta": [rng.uniform(0, L1, 2 ** k) for k in range(n)],
            "thetabar": [rng.uniform(-Theta, Theta, 2 ** k) for k in range(n)]}


def main():
    rng = np.random.default_rng(2026)
    lams = np.linspace(0.0, 1.0, 26)

    print("=" * 78)
    print("VALIDATION: frozen coefficients must show ZERO determinant sign changes")
    print("=" * 78)
    for (T, n) in [(1.0, 5), (3.0, 5), (3.0, 6), (6.0, 6), (12.0, 7)]:
        dt = T / n
        for (a0, b0, t0) in [(1.0, 1.0, 0.0), (1.0, 1.0, 1.0), (0.6, 0.9, -0.8)]:
            cf = frozen_coefs(n, dt, lambda t, a=a0: a, lambda t, b=b0: b,
                              lambda t, c=t0: c)
            sg, ld = det_scan(cf, n, dt, lams)
            print(f"  T={T:5.1f} n={n}  (ab,be,th)=({a0},{b0},{t0}):  sign changes = {flips(sg)}"
                  f"   min log|det| = {ld.min():8.2f}")

    print()
    print("=" * 78)
    print("TEST: adapted coefficients (alphabar>=0 -- no-bluffing sign IN FORCE)")
    print("=" * 78)
    hits = []
    for (T, n, ndraw) in [(1.0, 5, 25), (3.0, 5, 25), (3.0, 6, 20), (6.0, 6, 20),
                          (12.0, 6, 20), (24.0, 6, 20)]:
        dt = T / n
        cnt = 0
        for _ in range(ndraw):
            cf = rand_adapted(rng, n)
            sg, ld = det_scan(cf, n, dt, lams)
            f = flips(sg)
            if f:
                cnt += 1
                hits.append((T, n, dt, cf, sg, lams))
        print(f"  T={T:5.1f} n={n} dt={dt:.3f}:  draws with a determinant sign change = "
              f"{cnt} / {ndraw}")

    if not hits:
        print("\n  RESULT: no determinant sign change found in any adapted draw.")
        print("  => no discrete counterexample; the adapted system stayed nonsingular")
        print("     along every homotopy tested.  (Absence of evidence only.)")
        return

    print(f"\n  RESULT: {len(hits)} adapted draws produced a sign change.")
    T, n, dt, cf, sg, lams_ = hits[0]
    i = next(i for i in range(1, len(sg)) if sg[i] != sg[i - 1])
    lo, hi = lams_[i - 1], lams_[i]
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        s, _ = slogdet(phi_matrix(scaled(cf, mid, n), n, dt))
        if s == sg[i - 1]:
            lo = mid
        else:
            hi = mid
    lam = 0.5 * (lo + hi)
    cs = scaled(cf, lam, n)
    M = phi_matrix(cs, n, dt)
    U, S, Vt = svd(M)
    w = flatten(h2_weights(n, dt)); N = w.size
    v = Vt[-1]
    d = unflatten(v[:N] / np.sqrt(w), n)
    s_ = unflatten(v[N:] / np.sqrt(w), n)
    Zd, Zs = full_system_apply(d, s_, cs, n, dt)
    rd = [Zd[k] - d[k] for k in range(n)]
    rs = [Zs[k] - s_[k] for k in range(n)]
    res = np.sqrt(h2_inner(rd, rd, n, dt) + h2_inner(rs, rs, n, dt))
    nrm = np.sqrt(h2_inner(d, d, n, dt) + h2_inner(s_, s_, n, dt))
    Gam, Zet = gamma_weight(cs, n, dt)
    e = forward_e(d, s_, cs, n, dt)
    print(f"   first hit at T={T}, n={n};  bisected lambda* = {lam:.12f}")
    print(f"   sigma_min = {S[-1]:.3e}  (sigma_max = {S[0]:.3f}, cond = {S[0]/max(S[-1],1e-300):.2e})")
    print(f"   ||Phi(d,s)|| / ||(d,s)|| = {res/nrm:.3e}")
    print(f"   admissibility: min alphabar = "
          f"{min(float(cs['alphabar'][k].min()) for k in range(n)):.4f} (>=0), max = "
          f"{max(float(cs['alphabar'][k].max()) for k in range(n)):.4f} (<=1)")
    print(f"   min h = {min(float((1+cs['beta'][k]*Gam[k]).min()) for k in range(n)):.4f} (>=1, proven)")
    print(f"   max |zeta| = {max(float(np.abs(Zet[k]).max()) for k in range(n)):.4f}")
    print(f"   ||d||^2/||(d,s)||^2 = {h2_inner(d,d,n,dt)/nrm**2:.4f},  "
          f"max|e| = {max(float(np.abs(x).max()) for x in e):.4f}")


if __name__ == "__main__":
    main()
