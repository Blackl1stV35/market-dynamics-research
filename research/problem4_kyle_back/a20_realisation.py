"""Attempt 20 -- the equilibrium-realisation gap (a8 Sec 5.5):
the diagonal-slice probe.

Context.  Attempt 19 (twice CONFIRMED) proved the linearized crossing
(1 in spec_p(T), hence K_0 != {0}) for attempt 7's staged family
(a,b,theta) = (2,4,1), kw = 1.4.  Attempt 20's note (this round) proves that
the Frechet linearization of the [QZ] equilibrium system at any SINGLE
equilibrium has alpha_bar == theta_bar identically (the chord slopes of H
collapse to the derivative dH/dz, which IS the rate theta): the "diagonal
constraint".  The staged family has alpha_bar != theta_bar (2 vs 1 on stage 1;
alpha2(B_t1) vs 1 on stage 2), so it is NOT the linearization of any
equilibrium, and the bifurcation route cannot start from it directly.

This script asks the natural follow-up: does the crossing MECHANISM survive on
the diagonal slice alpha_bar = theta_bar (the mildest of the three
realizability constraints of the note)?  Concretely, for the diagonal staged
families

    D1: (a, b, theta) = (1, 4, 1),  kw = 1.55   (kappa = -3,  window (2.25, 3))
    D2: (a, b, theta) = (2, 4, 2),  kw = 1.70   (kappa = -4,  window (4/3, 4))

(same v0 = 1e-2, eta = 0.3, same manufactured profile V0 and hence the SAME
boundary weight U_F -- Theorem R.1 makes the stage-1 operator depend on stage 2
only through U_F), run the a17/a18/a19 pipeline:

  S0: control -- reproduce the committed REF numbers (lambda*, C_F, q, c_j)
      with this script's parametric constants and the patched engine.
  S1: lambda*(t1) sweeps for D1, D2 (exact per-mode ODE, a17.lambda_star).
  S2: parametric a18 constants along the sweep: C_F, q < 1 ?, tail-margin.
  S3: the closing criterion c2+c3+c4 > -(lambda*-1)/2 at auto-selected window
      points for D1 and D2 (a19 Engine with patched family globals), with the
      proven mode-truncation and j>=5 Neumann-tail arithmetic.
  S4: stage-1 blow-up check: direct (V,P) solver (attempt 7 Sec 2.3's system)
      for REF (control, expect L* ~= 1.571), D1, D2 -> L* values.

The wavenumber windows: mode-1 slowest + oscillatory requires
    max(|kappa|/3, kappa^2/(4 a theta)) < kw^2 < |kappa|
(attempt 7 Theorem 5.2).  D1: max(1, 2.25) < kw^2 < 3 -> kw = 1.55 (2.4025).
D2: max(4/3, 1) < kw^2 < 4 -> kw = 1.70 (2.89).

Run:  python a20_realisation.py [stage]  with stage in {S0,S1,S2,S3,S4,all}.
"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a17_spectral as a17
import a18_feshbach as a18
import a19_moments as a19
from a17_spectral import family, fourier_coeffs_UF, lambda_star

REF = a17.REF
D1 = family(a=1.0, b=4.0, th=1.0, kw=1.55)
D2 = family(a=2.0, b=4.0, th=2.0, kw=1.70)


# ------------------------------------------------- family patching (globals)
def set_family(fam):
    """Point the a18 and a19 module-level family constants at `fam`.

    Both modules bind their constants at import time from REF; every function
    used here reads them from module scope at call time, so patching the
    module attributes retargets the whole pipeline.  (Verified by S0: at REF
    the patched pipeline reproduces the committed numbers bit-for-bit.)"""
    a, b, th, ak, cbar = fam['a'], fam['b'], fam['th'], fam['ak'], fam['cbar']
    # ---- a18_feshbach
    a18.F = fam
    a18.A_, a18.B_, a18.TH = a, b, th
    a18.K_ = ak
    a18.CBAR = cbar
    a18.RINF = 0.5 * b * (abs(cbar) + 2 * a / ak)
    a18.R0 = a * b / ak - 1.0
    a18.MPLUS = 1.0 / (a18.RINF - a18.R0)
    a18.OMEGA = 2 * fam['eta'] / (b * fam['v0'] * (1 - fam['eta'] ** 2))
    a18.CTIL = th * a18.MPLUS * (abs(a18.R0) + a * th / ak)
    a18.A1_ = a * a18.MPLUS
    a18.B1_ = th * a18.RINF
    a18.LAMT = np.sqrt(ak ** 2 + 2 * (a18.A1_ * a18.B1_) ** 2)
    # ---- a19_moments
    a19.F = fam
    a19.A_, a19.B_, a19.TH = a, b, th
    a19.AK = ak
    a19.KW = fam['kw']
    a19.CBAR = cbar
    a19.RINF = a18.RINF
    a19.R0 = a18.R0
    a19.S_ = np.sqrt(1 - fam['eta'] ** 2)
    a19.W0 = (2.0 / (b * fam['v0'])) * (1.0 / a19.S_ ** 2 - 1.0 / a19.S_)
    a19.RGEO = (1 - a19.S_) / fam['eta']
    a19.OMEGA = a18.OMEGA          # a19 imported OMEGA by value


def fam_name(fam):
    return (f"(a,b,th)=({fam['a']:g},{fam['b']:g},{fam['th']:g}), "
            f"kw={fam['kw']:g}, v0={fam['v0']:g}, eta={fam['eta']:g}")


def r0_check(fam):
    r0 = fam['a'] * fam['b'] / fam['ak'] - 1.0
    return r0


# ------------------------------------------------------------------- stages
def S0():
    print("=" * 78)
    print("S0: control -- patched pipeline at REF vs committed rounds 17-19")
    print("=" * 78)
    set_family(REF)
    lam = lambda_star([1.90], F=REF, Mmax=12, nsteps=60000)[0]
    print(f"  lambda*(1.90)          = {lam:.10f}   "
          f"(a19 MAIN committed threshold -(lam*-1)/2 = -0.1103154 -> "
          f"lam* = {1 + 2 * 0.1103154:.7f})")
    for t1 in (1.57, 1.7, 1.9, 2.0, 2.05):
        print(f"  t1={t1:5.2f}: C_F = {a18.C_F(t1):.5f}   "
              f"q = {a18.q_bound(t1):.5f}   s_W = {a18.s_W(t1):.5f}")
    print("  (a18 committed: C_F(1.57) = 0.01907, C_F(2.0) = 0.01932)")
    eng = a19.Engine(1.90, M=10, J=4)
    mus = eng.run(nsteps=8000)
    c2, c3, c4 = a19.connected(mus)
    print(f"  Engine REF t1=1.90 M=10 nst=8000:")
    print(f"    mu1..4 = " + " ".join(f"{np.real(m):+.10f}" for m in mus))
    print(f"    c2={c2:+.10f} c3={c3:+.10f} c4={c4:+.10f}")
    print("    (a19 committed headline M=14 nst=40000: c2=-0.0552946668"
          " c3=+0.0301907685 c4=-0.0026260462)")
    eps, tb = a19.trunc_bound(1.90, 10)
    nt = a19.neumann_tail(1.90)
    print(f"    trunc_bound(M=10) = {tb:.3e}   neumann_tail = {nt:.6f}"
          f"   (a19 committed tail at 1.90 ~ 0.0698)")


def S1():
    print("=" * 78)
    print("S1: lambda*(t1) sweeps on the diagonal slice alpha_bar = theta_bar")
    print("=" * 78)
    for fam, nm, tmax in ((D1, "D1", 6.0), (D2, "D2", 4.0)):
        print(f"  {nm}: {fam_name(fam)}   kappa={fam['kap']:g}  "
              f"r0={r0_check(fam):.4f} (needs > 0 for a18's proven C_F)")
        t1s = [round(0.2 * i, 2) for i in range(1, int(tmax / 0.2) + 1)]
        lams = lambda_star(t1s, F=fam, Mmax=10, nsteps=60000)
        cross = None
        peak_t, peak_v = None, -1e9
        for t1, lam in zip(t1s, lams):
            if lam > peak_v:
                peak_t, peak_v = t1, lam
        for t1, lam in zip(t1s, lams):
            mark = " <-- lam* > 1" if lam > 1 else ""
            print(f"    t1={t1:5.2f}: lam* = {lam:+.6f}{mark}")
            if cross is None and lam > 1:
                cross = t1
        print(f"    first grid point with lam* > 1: {cross}")
        print(f"    sweep peak: lam*({peak_t}) = {peak_v:.6f}")
        print()


def S2():
    print("=" * 78)
    print("S2: parametric a18 constants along the candidate windows")
    print("=" * 78)
    for fam, nm, t1s in ((D1, "D1", (2.0, 2.5, 3.0, 3.5, 4.0)),
                         (D2, "D2", (1.5, 2.0, 2.5, 3.0, 3.2))):
        set_family(fam)
        print(f"  {nm}: {fam_name(fam)}")
        lams = lambda_star(list(t1s), F=fam, Mmax=10, nsteps=60000)
        for t1, lam in zip(t1s, lams):
            q = a18.q_bound(t1)
            nt = a19.neumann_tail(t1) if q < 1 else float('nan')
            half = 0.5 * (lam - 1)
            ok = (q < 1) and (lam > 1) and (nt < half)
            print(f"    t1={t1:5.2f}: lam*={lam:+.6f}  C_F={a18.C_F(t1):.5f}"
                  f"  q={q:.4f}  tail5={nt:.6f}  (lam*-1)/2={half:+.6f}"
                  f"   {'window-OK' if ok else '--'}")
        print()


def _criterion_at(fam, t1, M, nst):
    set_family(fam)
    lam = lambda_star([t1], F=fam, Mmax=12, nsteps=60000)[0]
    eng = a19.Engine(t1, M=M, J=4)
    mus = eng.run(nsteps=nst)
    c2, c3, c4 = a19.connected(mus)
    s = c2 + c3 + c4
    thr = -(lam - 1) / 2
    eps, tb = a19.trunc_bound(t1, M)
    q = a18.q_bound(t1)
    nt = a19.neumann_tail(t1)
    half = 0.5 * (lam - 1)
    ok = (q < 1) and (s - tb > thr) and (nt < half)
    print(f"    t1={t1:5.2f} (M={M}, nst={nst}):")
    print(f"      mu1..4 = " + " ".join(f"{np.real(m):+.8f}" for m in mus)
          + f"   |Im| max = {max(abs(np.imag(m)) for m in mus):.1e}")
    print(f"      c2={c2:+.8f} c3={c3:+.8f} c4={c4:+.8f}  sum={s:+.8f}")
    print(f"      threshold -(lam*-1)/2 = {thr:+.8f}   margin = {s-thr:+.8f}")
    print(f"      trunc<= {tb:.2e}   q={q:.4f}   tail5={nt:.6f} vs "
          f"(lam*-1)/2={half:+.6f}")
    print(f"      ==> {'*** CRITERION HOLDS (diagonal crossing) ***' if ok else 'not conclusive at this point'}")
    return ok, s, thr


def S3():
    print("=" * 78)
    print("S3: the closing criterion on the diagonal slice")
    print("=" * 78)
    # points chosen from S1/S2/S4 output: above L* (S4: L*(D1) = 1.918,
    # L*(D2) = 1.922), with lam* > 1 and q < 1; D1's proven-tail window is
    # [~1.95, ~2.7]; D2 has no proven-tail-feasible point (S2) and its two
    # points are run for information only (its lam* > 1 lobe is [2.9, 3.7]).
    picks = {"D1": (D1, [2.0, 2.2, 2.5]),
             "D2": (D2, [3.0, 3.2])}
    results = {}
    for nm, (fam, t1s) in picks.items():
        print(f"  {nm}: {fam_name(fam)}")
        res = []
        for t1 in t1s:
            nst = max(8000, int(5000 * t1))
            ok, s, thr = _criterion_at(fam, t1, M=10, nst=nst)
            res.append((t1, ok, s, thr))
        results[nm] = res
        print()
    # refinement spot check at one point per family
    print("  refinement spot checks (M=12, nst x2):")
    for nm, (fam, t1s) in picks.items():
        t1 = t1s[1]
        nst = 2 * max(8000, int(5000 * t1))
        print(f"  {nm} refined:")
        _criterion_at(fam, t1, M=12, nst=nst)
    return results


def S4():
    print("=" * 78)
    print("S4: stage-1 blow-up horizon L* -- direct (V,P) solver (a7 Sec 2.3)")
    print("=" * 78)
    for fam, nm in ((REF, "REF (control; committed L* = 1.5709)"),
                    (D1, "D1"), (D2, "D2")):
        for N in (192, 384):
            Ls = blowup_VP(fam, N=N, taumax=8.0)
            print(f"  {nm}  N={N}: L* = "
                  + (f"{Ls:.4f}" if Ls is not None else "none found <= 8.0"))
        print()


def blowup_VP(fam, N=256, taumax=8.0, cfl=0.2):
    """Integrate a7 Sec 2.3's (V,P) system on the periodic cell [0, 2pi/kw)
    with constant stage-1 coefficients alpha=a, beta=b, theta_bar=th, from the
    manufactured data V(0,x) = v0 (1 + eta cos kw x), P(0,x) = 0.
    Returns first tau with min_x V <= 0 (or None)."""
    a, b, th, kap = fam['a'], fam['b'], fam['th'], fam['kap']
    v0, eta, kw = fam['v0'], fam['eta'], fam['kw']
    L = 2 * np.pi / kw
    dx = L / N
    x = np.arange(N) * dx
    V = v0 * (1 + eta * np.cos(kw * x))
    P = np.zeros(N)
    dt = cfl * dx * dx
    nst = int(taumax / dt)

    def dxc(f):
        return (np.roll(f, -1) - np.roll(f, 1)) / (2 * dx)

    def dxx(f):
        return (np.roll(f, -1) - 2 * f + np.roll(f, 1)) / (dx * dx)

    def rhs(V, P):
        Px = dxc(P)
        Vx = dxc(V)
        c = (kap + b * a) * V + 0.5 * (th - a) * Px
        dV = (0.5 * dxx(V) + 0.5 * (th - (th - a) * V) * Px
              + (kap + b * a) * V * (1 - V) - b * a * V)
        dP = 0.5 * dxx(P) + 2 * a * Vx - c * P
        return dV, dP

    tau = 0.0
    for i in range(nst):
        k1 = rhs(V, P)
        k2 = rhs(V + 0.5 * dt * k1[0], P + 0.5 * dt * k1[1])
        k3 = rhs(V + 0.5 * dt * k2[0], P + 0.5 * dt * k2[1])
        k4 = rhs(V + dt * k3[0], P + dt * k3[1])
        V = V + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        P = P + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        tau += dt
        if V.min() <= 0.0:
            return tau
    return None


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    if stage in ("S0", "all"):
        S0()
    if stage in ("S1", "all"):
        S1()
    if stage in ("S2", "all"):
        S2()
    if stage in ("S3", "all"):
        S3()
    if stage in ("S4", "all"):
        S4()
