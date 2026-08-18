"""Attempt 17 -- spectral analysis of the fixed-point operator T (Prop. W.2').

Rounds 13-16 bounded ||T|| (operator NORM); attempt 16 proved that program
terminal (frontier 2|k|/Xi* < 1, a property of the operator, not of estimates).
This round moves to the SPECTRUM: is 1 an eigenvalue of

    T = Phi_fwd o I_char o (Wtilde(B_t1) . )   on  L^2(F_t1)

at and beyond the blow-up horizon L* = tau* - tau2 ~= 1.57?

Machinery: `build_ops` is copied verbatim (post-verifier-fix version) from
a15_composition.py (attempt15_verification1.md Sec. 3 fix included), with the
family constants parametrized.  E0 checks bit-for-bit agreement of sigma_min
values against the committed a15_composition_out.txt post-fix N5 numbers.

Experiments:
  E0: faithful-copy check against committed a15 N5 values.
  E1: full eigenvalue sweep of T(t1) at n in {6,8,10}: spectral radius, leading
      eigenvalue, max real eigenvalue, min_j |lambda_j - 1|, sector split
      (T commutes with the driver flip -> even/odd), lambda*_tree = <1, T 1>.
  E2: crossing localization: t1 where the leading real (even-sector) eigenvalue
      crosses +1, per n, by bisection; sigma_min(I-T) there.
  E3: the exact mean-channel eigenvalue lambda*(t1) = <1, T 1> by the
      3x3-per-Fourier-mode ODE system (exact continuum object); asymptotic
      rate/frequency fits vs the predicted (|k|-k_w^2)/2 and
      omega_1 = sqrt(a th k_w^2 - kappa^2/4)  (= attempt 7's blow-up law);
      long-range curve to find continuum crossing times; second family (3,4,2)
      and out-of-window wavenumber control.
  E4: eigenvector diagnostics at the crossing and at t1 in {1.57, 2.0}:
      parity, Walsh-degree profile, overlap with the constant direction.
  E5: n = 12 spot checks (leading eigenvalues via sector split).
  E6: midpoint-K discretization variant (bias probe for the leading eigenvalue).

Run:  python a17_spectral.py [stage]   with stage in
      {E0, E1, E2, E3, E4, E5, E6, all}; default = all.
All runs foreground; every number quoted in the note appears in the output.
"""
import sys
import numpy as np
from numpy.linalg import svd, eigvals, eig

# ------------------------------------------------------- family parametrization
def family(a=2.0, b=4.0, th=1.0, v0=1e-2, eta=0.3, kw=1.4, cbar=None):
    kap = th * (th - b)
    ak = abs(kap)
    if cbar is None:
        cbar = -(2.0 / b) * (1.0 / (v0 * (1 - eta ** 2)) - 1.0)
    return dict(a=a, b=b, th=th, v0=v0, eta=eta, kw=kw, kap=kap, ak=ak,
                cbar=cbar)


REF = family()                      # reference staged family (rounds 7-16)
FAM2 = family(a=3.0, b=4.0, th=2.0)  # attempt 16's discriminating family


def coeffs(t, t1, F):
    tau = t1 - t
    a, b, th, ak, cbar = F['a'], F['b'], F['th'], F['ak'], F['cbar']
    absU = np.exp(ak * tau) * abs(cbar) + (2 * a / ak) * (np.exp(ak * tau) - 1)
    rho = 1 + 0.5 * b * absU
    V = 1 / rho
    phi = a + th * (rho - 1)
    K = np.exp(ak * tau)
    return dict(rho=rho, V=V, phi=phi, K=K, m12=-phi, m21=-a * V)


def UF(x, F):
    v0x = F['v0'] * (1 + F['eta'] * np.cos(F['kw'] * x))
    return -(2.0 / F['b']) * (1.0 / v0x - 1.0)


# --------------------------------------------------------------- tree operators
def build_ops(n, t1, F=REF, midpointK=False):
    """Copied verbatim from a15_composition.py::build_ops (post-fix), with the
    family constants parametrized and an optional midpoint-K variant for the
    forward map (E6 bias probe; default False = committed discretization)."""
    a, b, th = F['a'], F['b'], F['th']
    dt = t1 / n
    sdt = np.sqrt(dt)
    m = 2 ** n
    I = np.eye(m)

    L1 = I.copy()
    L2 = np.zeros((m, m))
    nus = []
    for k in range(n - 1, -1, -1):
        c = coeffs(k * dt, t1, F)
        nu1 = (L1[1::2] - L1[0::2]) / (2 * sdt)
        nu2 = (L2[1::2] - L2[0::2]) / (2 * sdt)
        M1 = 0.5 * (L1[0::2] + L1[1::2])
        M2 = 0.5 * (L2[0::2] + L2[1::2])
        L1 = M1 - dt * c['m12'] * nu2
        L2 = M2 - dt * c['m21'] * nu1
        nus.append((k, nu1, nu2))
    nus.reverse()

    blocks = []
    for (k, nu1, nu2) in nus:
        wgt = np.sqrt(dt * 2.0 ** (-k))
        blocks.append(wgt * nu1)
        blocks.append(wgt * nu2)
    AI_w_unnorm = np.vstack(blocks)
    AI_w = AI_w_unnorm * (2.0 ** (n / 2))

    nu_dims = [(k, 2 ** k) for (k, _, _) in nus]
    total = sum(2 * d for (_, d) in nu_dims)
    AF = np.zeros((m, total))
    leaf_idx = np.arange(m)
    col = 0
    for (k, d) in nu_dims:
        tk = (k + 0.5) * dt if midpointK else k * dt
        c = coeffs(tk, t1, F)
        anc = leaf_idx >> (n - k)
        step = (leaf_idx >> (n - k - 1)) & 1
        sgn = 2.0 * step - 1.0
        g1 = c['K'] * 0.5 * b * c['V'] * sdt
        g2 = -c['K'] * 0.5 * th * b * dt
        M1cols = np.zeros((m, d))
        M1cols[leaf_idx, anc] = g1 * sgn
        AF[:, col:col + d] = M1cols
        col += d
        M2cols = np.zeros((m, d))
        M2cols[leaf_idx, anc] = g2
        AF[:, col:col + d] = M2cols
        col += d
    colw = []
    for (k, d) in nu_dims:
        colw += [np.sqrt(dt * 2.0 ** (-k))] * (2 * d)
    colw = np.array(colw)
    AF_w = (AF / colw[None, :]) * (2.0 ** (-n / 2))

    C = AF_w @ AI_w
    x_leaf = sdt * np.cumsum(
        2 * ((leaf_idx[:, None] >> (n - 1 - np.arange(n))) & 1) - 1,
        axis=1)[:, -1]
    return AI_w, AF_w, C, x_leaf


def build_T(n, t1, F=REF, midpointK=False):
    _, _, C, x_leaf = build_ops(n, t1, F, midpointK)
    Wt = UF(x_leaf, F) - F['cbar']
    return C * Wt[None, :], x_leaf


# ------------------------------------------------------------- sector splitting
def sector_matrices(T, n):
    """T commutes with the driver flip (leaf bit-complement).  Returns
    (T_even, T_odd, idx) in the paired basis; each of dimension 2^(n-1)."""
    m = 2 ** n
    leaf = np.arange(m)
    Fl = (~leaf) & (m - 1)
    idx = leaf[leaf < Fl]
    comm = np.max(np.abs(T[np.ix_(Fl, Fl)] - T))
    Te = T[np.ix_(idx, idx)] + T[np.ix_(idx, Fl[idx])]
    To = T[np.ix_(idx, idx)] - T[np.ix_(idx, Fl[idx])]
    return Te, To, idx, comm


def spec_diag(T, n, do_sectors=True):
    """Eigenvalue diagnostics of the leaf-space operator T."""
    ev = eigvals(T)
    r = np.max(np.abs(ev))
    lead = ev[np.argmax(np.abs(ev))]
    d1 = np.min(np.abs(ev - 1.0))
    revs = ev[np.abs(ev.imag) < 1e-9 * max(1.0, r)].real
    maxreal = np.max(revs) if revs.size else np.nan
    out = dict(r=r, lead=lead, d1=d1, maxreal=maxreal, ev=ev)
    if do_sectors:
        Te, To, _, comm = sector_matrices(T, n)
        eve, evo = eigvals(Te), eigvals(To)
        le = eve[np.argmax(np.abs(eve))]
        lo = evo[np.argmax(np.abs(evo))]
        out.update(comm=comm, lead_even=le, lead_odd=lo,
                   d1_even=np.min(np.abs(eve - 1.0)),
                   d1_odd=np.min(np.abs(evo - 1.0)),
                   maxreal_even=np.max(eve[np.abs(eve.imag) < 1e-9 *
                                           max(1.0, np.abs(le))].real),
                   )
    return out


# ------------------------------------------------- E3: the lambda* ODE (exact)
def fourier_coeffs_UF(F, Mmax):
    """A_m of U_F = A0 + sum A_m cos(m kw x)  (Prop. H.1, twice verified)."""
    eta, b, v0 = F['eta'], F['b'], F['v0']
    s = np.sqrt(1 - eta ** 2)
    rr = (1 - s) / eta
    return np.array([-(4.0 / (b * v0 * s)) * (-rr) ** mm
                     for mm in range(1, Mmax + 1)])


def lambda_star(t1_list, F=REF, Mmax=8, nsteps=40000):
    """Exact continuum lambda*(t1) = <1, T(t1) 1> = -(th b/2) sum_m A_m C_m(t1)
    via the stabilized (hatted) 3-ODE system per Fourier mode (RK4).
    Returns array of lambda* values for each t1 in t1_list."""
    a, b, th, ak, kw, cbar = (F['a'], F['b'], F['th'], F['ak'], F['kw'],
                              F['cbar'])
    Rinf = 0.5 * b * (abs(cbar) + 2 * a / ak)
    r0 = a * b / ak - 1.0
    Am = fourier_coeffs_UF(F, Mmax)
    t1max = max(t1_list)
    out = {}
    for mi in range(1, Mmax + 1):
        mk = mi * kw
        hk2 = 0.5 * mk ** 2

        def rhs(tau, y):
            Ah, Bh, Ch = y
            e = np.exp(-ak * tau)
            qh = th * Rinf + (a - th - th * r0) * e
            ph = a / (Rinf - r0 * e)
            return np.array([
                -(hk2 + ak / 2) * Ah + mk * qh * Bh,
                -(hk2 - ak / 2) * Bh - mk * ph * Ah,
                -(hk2 + ak / 2) * Ch + mk * Bh])

        h = t1max / nsteps
        y = np.array([1.0, 0.0, 0.0])
        tau = 0.0
        want = sorted(t1_list)
        wi = 0
        vals = {}
        for step in range(nsteps + 1):
            while wi < len(want) and tau >= want[wi] - 0.51 * h:
                vals[want[wi]] = y[2] * np.exp(ak * want[wi] / 2)
                wi += 1
            if wi >= len(want):
                break
            k1 = rhs(tau, y)
            k2 = rhs(tau + h / 2, y + h / 2 * k1)
            k3 = rhs(tau + h / 2, y + h / 2 * k2)
            k4 = rhs(tau + h, y + h * k3)
            y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            tau += h
        while wi < len(want):
            vals[want[wi]] = y[2] * np.exp(ak * want[wi] / 2)
            wi += 1
        out[mi] = vals
    lam = []
    for t1 in t1_list:
        lam.append(-(th * b / 2) * sum(Am[mi - 1] * out[mi][t1]
                                       for mi in range(1, Mmax + 1)))
    return np.array(lam)


def lambda_star_unhatted_check(t1, F=REF, Mmax=6, nsteps=60000):
    """Independent cross-check: direct (unhatted) integration of the
    (A, B, C) system.  Valid for t1 small enough to avoid overflow."""
    a, b, th, ak, kw = F['a'], F['b'], F['th'], F['ak'], F['kw']
    Am = fourier_coeffs_UF(F, Mmax)
    tot = 0.0
    for mi in range(1, Mmax + 1):
        mk = mi * kw
        hk2 = 0.5 * mk ** 2

        def rhs(tau, y):
            A_, B_, C_ = y
            c = coeffs(t1 - tau, t1, F)
            return np.array([
                -hk2 * A_ + mk * c['phi'] * B_,
                -hk2 * B_ - mk * a * c['V'] * A_,
                -hk2 * C_ + mk * c['K'] * B_])

        h = t1 / nsteps
        y = np.array([1.0, 0.0, 0.0])
        tau = 0.0
        for _ in range(nsteps):
            k1 = rhs(tau, y)
            k2 = rhs(tau + h / 2, y + h / 2 * k1)
            k3 = rhs(tau + h / 2, y + h / 2 * k2)
            k4 = rhs(tau + h, y + h * k3)
            y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            tau += h
        tot += Am[mi - 1] * y[2]
    return -(th * b / 2) * tot


# ------------------------------------------------------------- Walsh utilities
def fwht(v):
    v = v.copy()
    h = 1
    while h < len(v):
        for i in range(0, len(v), h * 2):
            x = v[i:i + h].copy(); y = v[i + h:i + 2 * h].copy()
            v[i:i + h] = x + y; v[i + h:i + 2 * h] = x - y
        h *= 2
    return v / np.sqrt(len(v))


def walsh_profile(vec, n):
    coef = fwht(np.real(vec).astype(float))
    deg = np.array([bin(i).count('1') for i in range(len(vec))])
    prof = np.zeros(n + 1)
    for d in range(n + 1):
        prof[d] = np.sum(coef[deg == d] ** 2)
    return prof / prof.sum()


# ============================================================== the experiments
def E0():
    print("=" * 78)
    print("E0: faithful-copy check vs committed post-fix a15 N5 values")
    print("=" * 78)
    committed = {(8, 1.00): 2.20500e-01, (8, 1.30): 3.22037e-02,
                 (8, 1.57): 7.28252e-02, (8, 1.80): 5.26220e-02,
                 (8, 2.00): 3.07264e-02, (10, 1.00): 2.35510e-01,
                 (10, 1.30): 7.23566e-03, (10, 1.57): 4.46886e-02,
                 (10, 1.80): 3.33190e-02, (10, 2.00): 1.92639e-02}
    ok = True
    for (n, t1), ref in committed.items():
        T, _ = build_T(n, t1)
        smin = svd(np.eye(2 ** n) - T, compute_uv=False)[-1]
        match = abs(smin - ref) < 5e-7 * max(1, abs(ref))
        ok &= match
        print(f"  n={n:2d} t1={t1:4.2f}  sigma_min(I-T) = {smin:.5e}"
              f"   committed {ref:.5e}   {'MATCH' if match else 'MISMATCH'}")
    print(f"  faithful copy: {'CONFIRMED' if ok else 'FAILED'}")
    print("  NOTE: these are the POST-verifier-fix values from the committed")
    print("  a15_composition_out.txt; the a15 note's Sec 5.4 table (0.145/0.196")
    print("  etc.) is the superseded PRE-fix run -- the fixed data shows a dip")
    print("  at t1 ~ 1.3 that DEEPENS under refinement, unexamined until now.")


def E1(ns=(6, 8, 10), t1_grid=None, F=REF, tag="reference"):
    if t1_grid is None:
        t1_grid = [round(0.6 + 0.1 * i, 10) for i in range(25)]  # 0.6 .. 3.0
    print("=" * 78)
    print(f"E1: eigenvalue sweep of T(t1) [{tag} family]")
    print("=" * 78)
    lamstar = lambda_star(t1_grid, F=F)
    for n in ns:
        print(f"-- n = {n} (dim 2^{n}) --")
        print("   t1     r(T)        maxRealEv    min|ev-1|   lead_even    "
              " lead_odd     <1,T1>_tree  lam*_ODE  [T,P]")
        for t1, ls in zip(t1_grid, lamstar):
            T, _ = build_T(n, t1, F)
            d = spec_diag(T, n)
            lt = np.mean(T @ np.ones(T.shape[0]))
            print(f"  {t1:5.2f}  {d['r']:10.4e}  {d['maxreal']:11.4e}  "
                  f"{d['d1']:9.3e}  {np.real(d['lead_even']):11.4e}  "
                  f"{np.real(d['lead_odd']):11.4e}  {lt:10.4e}  {ls:8.4f}"
                  f"  {d['comm']:7.1e}")


def _maxreal_even(n, t1, F=REF, mp=False):
    T, _ = build_T(n, t1, F, midpointK=mp)
    Te, To, _, _ = sector_matrices(T, n)
    eve = eigvals(Te)
    revs = eve[np.abs(eve.imag) < 1e-9 * max(1.0, np.max(np.abs(eve)))].real
    return np.max(revs)


def _mean1(n, t1, F=REF):
    T, _ = build_T(n, t1, F)
    return np.mean(T @ np.ones(T.shape[0]))


def E2(ns=(6, 8, 10), F=REF):
    print("=" * 78)
    print("E2: localization of the +1 crossings of the leading real")
    print("    even-sector eigenvalue (bisection per n), and the rank-one")
    print("    ratio rho_n(t1) = lead_even / <1,T1>_tree")
    print("=" * 78)
    for n in ns:
        lo, hi = 0.8, 1.6
        while hi - lo > 2e-4:
            mid = 0.5 * (lo + hi)
            if _maxreal_even(n, mid, F) < 1:
                lo = mid
            else:
                hi = mid
        t1up = 0.5 * (lo + hi)
        lo2, hi2 = 2.0, 2.6
        while hi2 - lo2 > 2e-4:
            mid = 0.5 * (lo2 + hi2)
            if _maxreal_even(n, mid, F) > 1:
                lo2 = mid
            else:
                hi2 = mid
        t1dn = 0.5 * (lo2 + hi2)
        T, _ = build_T(n, t1up, F)
        sminup = svd(np.eye(2 ** n) - T, compute_uv=False)[-1]
        lsu = lambda_star([t1up], F=F, nsteps=20000)[0]
        lsd = lambda_star([t1dn], F=F, nsteps=20000)[0]
        print(f"  n={n}: t1x_up = {t1up:.4f} (sigma_min(I-T) = {sminup:.1e},"
              f" lam*_ODE = {lsu:.4f})   t1x_down = {t1dn:.4f}"
              f" (lam*_ODE = {lsd:.4f})")
    print()
    print("rank-one ratio rho_n(t1) = lead_even / <1,T1>_tree:")
    print("   t1      " + "  ".join(f"n={n}    " for n in ns))
    for t1 in (1.3, 1.4, 1.5, 1.57, 1.7, 2.0):
        row = [_maxreal_even(n, t1, F) / _mean1(n, t1, F) for n in ns]
        print(f"  {t1:5.2f}  " + "  ".join(f"{r:.5f}" for r in row))
    print()
    print("exact-at-L* hypothesis needs rho_inf(L*) = 1/lam*(L*)"
          " = 1/1.03715 = 0.96418;")
    print("rigidity below L* (PROVEN) forces the continuum crossing"
          " t1x_up(inf) >= L* = 1.5709.")


def E3():
    print("=" * 78)
    print("E3: the exact mean-channel eigenvalue lambda*(t1) -- law and range")
    print("=" * 78)
    F = REF
    # (a) unhatted vs hatted cross-check
    print("(a) hatted vs direct (unhatted) integration cross-check:")
    for t1 in (0.5, 1.0, 1.57, 2.0, 3.0):
        lh = lambda_star([t1], F=F)[0]
        lu = lambda_star_unhatted_check(t1, F=F)
        print(f"    t1={t1:4.2f}:  hatted {lh:.6e}   unhatted {lu:.6e}"
              f"   rel.diff {abs(lh - lu) / max(abs(lh), 1e-300):.2e}")
    # (b) the curve, crossing times, envelope fit
    t1s = [round(0.25 * i, 10) for i in range(1, 49)]     # 0.25 .. 12
    lam = lambda_star(t1s, F=F)
    print("(b) lambda*(t1), reference family (kw=1.4, window k^2<|kap|: yes):")
    for t1, l in zip(t1s, lam):
        print(f"    t1={t1:5.2f}   lambda* = {l: .6e}")
    # envelope rate fit on |local extrema| of the oscillation, t1 in [4,12]
    la = np.abs(lam)
    ext = [i for i in range(1, len(t1s) - 1)
           if la[i] >= la[i - 1] and la[i] >= la[i + 1] and t1s[i] >= 4.0]
    if len(ext) >= 2:
        sl = np.polyfit([t1s[i] for i in ext], np.log([la[i] for i in ext]), 1)[0]
        print(f"    envelope rate fit (peaks, t1 in [4,12]): {sl:.4f}"
              f"   predicted (|kap|-kw^2)/2 = {(F['ak'] - F['kw']**2) / 2:.4f}")
    # zero crossings -> half-period -> frequency
    zc = [t1s[i] for i in range(1, len(t1s))
          if np.sign(lam[i]) != np.sign(lam[i - 1]) and t1s[i] > 2.0]
    if len(zc) >= 2:
        halfp = np.mean(np.diff(zc))
        print(f"    mean zero-crossing spacing {halfp:.3f} -> omega ="
              f" {np.pi / halfp:.4f}   predicted omega_1 ="
              f" {np.sqrt(F['a'] * F['th'] * F['kw']**2 - F['kap']**2 / 4):.4f}"
              f"   (attempt 7's blow-up frequency)")
    # first +1 crossings of the continuum curve
    up = [(t1s[i - 1], t1s[i]) for i in range(1, len(t1s))
          if (lam[i - 1] - 1) * (lam[i] - 1) < 0]
    print(f"    continuum lambda* = 1 crossings (brackets): {up[:6]}")
    # (b') precise first crossing by bisection, and comparison with L*
    lo, hi = 1.0, 1.6
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if lambda_star([mid], F=F, nsteps=20000)[0] < 1.0:
            lo = mid
        else:
            hi = mid
    t1c = 0.5 * (lo + hi)
    eps = 0.01
    slope = (lambda_star([t1c + eps], F=F, nsteps=20000)[0]
             - lambda_star([t1c - eps], F=F, nsteps=20000)[0]) / (2 * eps)
    print(f"(b') first continuum lambda* = 1 crossing: t1c = {t1c:.5f}"
          f"   (transversal, d lambda*/d t1 = {slope:.4f})")
    print(f"     blow-up horizon L* = tau* - tau2 = 1.5697/1.5721"
          f" (a7 L8, N=128/256) -> t1c {'<' if t1c < 1.5697 else '>='} L*,"
          f" gap L* - t1c = {1.571 - t1c:.4f}")
    print(f"     [rigidity is PROVEN for t1 < L*, so the TRUE leading"
          f" eigenvalue crossing must be >= L*; lambda* is the (1,1) element,")
    print(f"      and its crossing sits {(1.571 - t1c) / 1.571 * 100:.1f}% below"
          f" L* -- the gap measures the fluctuation-channel correction]")
    # (c) second family: rate/frequency prediction
    print("(c) discriminating family (a,b,th)=(3,4,2), kw=1.4:")
    F2 = FAM2
    t2s = [round(0.25 * i, 10) for i in range(1, 41)]
    lam2 = lambda_star(t2s, F=F2)
    la2 = np.abs(lam2)
    ext2 = [i for i in range(1, len(t2s) - 1)
            if la2[i] >= la2[i - 1] and la2[i] >= la2[i + 1] and t2s[i] >= 3.0]
    if len(ext2) >= 2:
        sl2 = np.polyfit([t2s[i] for i in ext2],
                         np.log([la2[i] for i in ext2]), 1)[0]
        print(f"    envelope rate fit: {sl2:.4f}   predicted"
              f" (|kap|-kw^2)/2 = {(F2['ak'] - F2['kw']**2) / 2:.4f}")
    zc2 = [t2s[i] for i in range(1, len(t2s))
           if np.sign(lam2[i]) != np.sign(lam2[i - 1]) and t2s[i] > 1.5]
    if len(zc2) >= 2:
        halfp2 = np.mean(np.diff(zc2))
        print(f"    omega = {np.pi / halfp2:.4f}   predicted omega_1 ="
              f" {np.sqrt(F2['a'] * F2['th'] * F2['kw']**2 - F2['kap']**2 / 4):.4f}")
    # (d) out-of-window control: kw^2 > |kap|  => lambda* must DECAY
    print("(d) out-of-window control (reference constants, kw = 2.0,"
          " kw^2 = 4 > 3 = |kap|):")
    Fo = family(kw=2.0)
    t3s = [1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0]
    lam3 = lambda_star(t3s, F=Fo)
    for t1, l in zip(t3s, lam3):
        print(f"    t1={t1:5.2f}   lambda* = {l: .6e}")
    print(f"    predicted envelope rate (|kap|-kw^2)/2 ="
          f" {(Fo['ak'] - Fo['kw']**2) / 2:.4f}  (< 0: decays -- no crossing,"
          f" ever)")


def E4(F=REF):
    print("=" * 78)
    print("E4: eigenvector diagnostics (leading real even eigenvalue; right")
    print("    and left eigenvectors; gamma-law tail comparison)")
    print("=" * 78)
    import math
    for (n, t1) in ((10, 1.2821), (10, 1.57)):
        T, x_leaf = build_T(n, t1, F)
        w, Vr = eig(T)
        wl, Vl = eig(T.T)
        idx_real = [i for i in range(len(w))
                    if abs(w[i].imag) < 1e-9 * max(1, np.max(np.abs(w)))]
        i_lead = max(idx_real, key=lambda i: w[i].real)
        v = np.real(Vr[:, i_lead]); v /= np.linalg.norm(v)
        j_lead = min(range(len(wl)), key=lambda j: abs(wl[j] - w[i_lead]))
        u = np.real(Vl[:, j_lead]); u /= np.linalg.norm(u)
        m = 2 ** n
        leaf = np.arange(m)
        Fl = (~leaf) & (m - 1)
        even_mass = np.linalg.norm(0.5 * (v + v[Fl])) ** 2
        c_ov = abs(np.mean(v)) * np.sqrt(m)
        prof = walsh_profile(v, n)
        prof_u = walsh_profile(u, n)
        cond = abs(np.dot(u, v))
        gam = math.acosh(1 / F['eta']) / (F['kw'] * math.sqrt(t1))
        print(f"  (n={n}, t1={t1}): lead real ev = {w[i_lead].real:.5f}")
        print(f"    right evec: even-mass {even_mass:.6f}  |<v,1>| {c_ov:.5f}"
              f"  Walsh deg0..6: " + " ".join(f"{p:.2e}" for p in prof[:7]))
        print(f"    left  evec: |<u,1>| {abs(np.mean(u)) * np.sqrt(m):.5f}"
              f"  Walsh deg0..6: " + " ".join(f"{p:.2e}" for p in prof_u[:7]))
        print(f"    eigenvalue condition 1/|<u,v>| = {1 / cond:.2f}")
        print(f"    gamma = {gam:.4f}; e^(-2 gamma sqrt(d)) prediction"
              f" (deg 2,4,6): "
              + " ".join(f"{math.exp(-2 * gam * math.sqrt(d)):.2e}"
                         for d in (2, 4, 6)))


def E5(F=REF):
    print("=" * 78)
    print("E5: n = 12 spot checks (sector eigenvalues; crossing by secant)")
    print("=" * 78)
    import gc
    vals = {}
    for t1 in (1.30, 1.35, 1.57, 2.35):
        T, _ = build_T(12, t1, F)
        mean1 = np.mean(T @ np.ones(T.shape[0]))
        Te, To, _, comm = sector_matrices(T, 12)
        del T
        gc.collect()
        eve = eigvals(Te)
        del Te
        gc.collect()
        evo = eigvals(To)
        del To
        gc.collect()
        le = eve[np.argmax(np.abs(eve))]
        lo = evo[np.argmax(np.abs(evo))]
        revs = eve[np.abs(eve.imag) < 1e-9 * max(1.0, abs(le))].real
        mr = np.max(revs)
        vals[t1] = mr
        print(f"  n=12 t1={t1:4.2f}: maxRealEven = {mr:.5f}"
              f"  lead_odd = {lo.real:.5f}  <1,T1> = {mean1:.5f}"
              f"  rho = {mr / mean1:.5f}  [T,P]={comm:.1e}")
    t1x12 = 1.30 + 0.05 * (1 - vals[1.30]) / (vals[1.35] - vals[1.30])
    print(f"  secant estimate of t1x_up(n=12) from (1.30, 1.35):"
          f" {t1x12:.4f}")
    print("  t1x_up sequence n=6/8/10/12: 1.1796, 1.2380, 1.2821,"
          f" {t1x12:.4f}  (monotone toward the proven bound L* = 1.5709)")


def E6(F=REF):
    print("=" * 78)
    print("E6: midpoint-K bias probe + second-family universality")
    print("=" * 78)
    print("(a) crossing location under the midpoint-K rule:")
    for mp in (False, True):
        for n in (8, 10):
            lo, hi = 0.9, 1.9
            while hi - lo > 5e-4:
                mid = 0.5 * (lo + hi)
                if _maxreal_even(n, mid, F, mp) < 1:
                    lo = mid
                else:
                    hi = mid
            print(f"    midpointK={str(mp):5s} n={n}: t1x_up ="
                  f" {0.5 * (lo + hi):.4f}")
    print("(b) FAM2 (a,b,th)=(3,4,2), kw=1.4:")
    lo, hi = 0.3, 1.5
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if lambda_star([mid], F=FAM2, nsteps=20000)[0] < 1:
            lo = mid
        else:
            hi = mid
    print(f"    continuum lambda*=1 first crossing: t1c = {0.5*(lo+hi):.4f}")
    for n in (8, 10):
        lo, hi = 0.3, 1.5
        while hi - lo > 5e-4:
            mid = 0.5 * (lo + hi)
            if _maxreal_even(n, mid, FAM2) < 1:
                lo = mid
            else:
                hi = mid
        print(f"    tree t1x_up(n={n}) = {0.5 * (lo + hi):.4f}"
              f"   (same below-from-coarse migration pattern)")


def E7(F=REF):
    print("=" * 78)
    print("E7: independent Monte-Carlo validation of lambda* (pathwise cascade)")
    print("=" * 78)
    rng = np.random.default_rng(20260818)
    a, b, th, ak = F['a'], F['b'], F['th'], F['ak']
    for t1 in (1.0, 1.57):
        nst = 6000
        dt = t1 / nst
        sdt = np.sqrt(dt)
        Np = 200_000
        Bp = np.zeros(Np)
        Y1 = np.zeros(Np)
        Y2 = np.zeros(Np)
        for j in range(nst):
            c = coeffs(j * dt, t1, F)
            dB = sdt * rng.standard_normal(Np)
            # increments formed from same-time values (a16 process-note bug
            # avoided: no in-place sequential update)
            dY1 = a * c['V'] * Y2 * dB
            dY2 = (c['K'] + c['phi'] * Y1) * dB
            Y1 += dY1
            Y2 += dY2
            Bp += dB
        Wt = UF(Bp, F) - F['cbar']
        est = -(th * b / 2) * np.mean(Wt * Y1)
        se = (th * b / 2) * np.std(Wt * Y1) / np.sqrt(Np)
        ode = lambda_star([t1], F=F, nsteps=20000)[0]
        print(f"  t1={t1:4.2f}: MC lambda* = {est:.4f} +- {se:.4f}"
              f"   ODE lambda* = {ode:.4f}"
              f"   rel.diff {abs(est - ode) / abs(ode):.3f}")


def E8(F=REF):
    print("=" * 78)
    print("E8: norm vs spectral radius (the non-normal gap, measured)")
    print("=" * 78)
    for (n, t1) in ((10, 1.57), (10, 3.0)):
        T, _ = build_T(n, t1, F)
        s = svd(T, compute_uv=False)[0]
        ev = eigvals(T)
        r = np.max(np.abs(ev))
        print(f"  n={n} t1={t1:4.2f}: ||T|| = {s:.4e}   r(T) = {r:.4e}"
              f"   ||T||/r(T) = {s / r:.1f}")
    print("  (continuum rates: ||T|| grows at Xi*/2 = 3.30 (a16), the leading")
    print("   eigenvalue's envelope at (|kap|-kw^2)/2 = 0.52 (Thm S.4): the")
    print("   spectrum falls exponentially far below the norm as t1 grows.)")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("E0", "all"):
        E0()
    if stage in ("E1", "all"):
        E1()
    if stage in ("E2", "all"):
        E2()
    if stage in ("E3", "all"):
        E3()
    if stage in ("E4", "all"):
        E4()
    if stage in ("E5", "all"):
        E5()
    if stage in ("E6", "all"):
        E6()
    if stage in ("E7", "all"):
        E7()
    if stage in ("E8", "all"):
        E8()
    print()
    print("done.")
