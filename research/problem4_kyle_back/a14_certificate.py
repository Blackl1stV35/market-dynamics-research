"""
a14_certificate.py -- numerics for attempt 14 (characteristic certificate and its frontier).

N1  Rate accounting at the reference staged family (a=2, b=4, theta=1, kappa=-3),
    cbar = midpoint of U_F's range (-54.445): int_0^t1 G(u) du and ln(w(0)/w(t1))
    on a grid of t1, vs the closed bounds Gbar*t1 and 2|kappa|*t1 + C0.

N2  Certificate comparison table.  Four sufficient conditions for stage-1 kernel
    triviality (each: 'value < 1'), and the largest certified t1 at omega in
    {0.02, 0.2} by bisection:
      (i)   attempt 13 Theorem M.3 as stated:      (4/3) w^2 C_e e^{2(4G+c_w)t1}
      (ii)  verifier-tightened M.3:                (4/3) w^2 C_e e^{(4G+c_w)t1}
      (iii) characteristic, closed bound:          8 w^2 C_e e^{(Gbar+2|k|)t1 + C0}
      (iv)  characteristic, exact E_g:             8 w^2 C_e E_g(t1),
            E_g = exp( int_0^t1 G du + ln(w(0)/w(t1)) )   [exact quantities, numeric]
    Also all four evaluated at the reference beyond-tau* point (t1=1.57, omega=16.484):
    every certificate must FAIL there (Proposition M.5 logic).

N3  Frontier fractions 2|kappa|/Xi:
      M.3: 6/74; tightened: 6/40; characteristic closed: 6/(Gbar+4|kappa|) = 6/16;
      characteristic exact-asymptotic: 6/(lim_t1 (int G + lnratio)/t1 + 2|kappa|)
      (measured at t1 = 3).

N4  Girsanov / characteristic-representation validation (quadrature + Monte Carlo):
    for constant G = c^2 (c = 2), t1 = 1.5:
      (a) representation:  E[ E(cB)_t1 * cos(B_t1) ] = e^{-t1/2} cos(c t1)
          (Cameron-Martin), checked by 1-d Gauss quadrature and by MC (2*10^5 paths);
      (b) density second moment:  E[ E(cB)_t1^2 ] = e^{c^2 t1}, checked by quadrature;
      (c) sharpness:  sup_{|xi|_2=1} |E[E(cB)_t1 xi]| = |E(cB)_t1|_{L2} = e^{c^2 t1/2},
          attained at xi = E(cB)_t1 / |E(cB)_t1|_2  (printed as exact arithmetic).
"""
import numpy as np

a, b, th = 2.0, 4.0, 1.0
kap = th*(th-b)             # -3
ak = abs(kap)
Gbar = a*max(a, th)         # 4
c_w = 2*ak + a*b + b*th     # 18
C0 = np.log(1+a*b/ak) + np.log(1+th*b/ak)
v0, eta = 1e-2, 0.3
cbar_ref = -(2/b)*(1/(v0*(1-eta**2)) - 1)      # -54.445
omega_ref = 2*eta/(b*v0*(1-eta**2))            # 16.484
delta0 = 1.04e-4                               # attempt 8's family-uniform horizon (Theta=2,L1=4)

def U(tau, cbar):
    return np.exp(-kap*tau)*cbar - (2*a/kap)*(1-np.exp(-kap*tau))

def rate_pieces(t1, cbar, n=200001):
    t = np.linspace(0.0, t1, n)
    tau = t1 - t
    Uv = U(tau, cbar)
    rho = 1 - 0.5*b*Uv
    V = 1/rho
    phi = a + th*(rho-1)
    G = a*(a*V + th*(1-V))
    w = phi*rho/a
    intG = np.trapezoid(G, t)
    lnratio = np.log(w[0]/w[-1])
    return intG, lnratio

def C_e(t1):
    return 0.5*b**2*np.exp(2*ak*t1)*max(1.0, th**2*t1)

def cert(t1, om, kind, cbar=cbar_ref):
    G4cw = 4*Gbar + c_w
    if kind == 'M3':
        return (4/3)*om**2*C_e(t1)*np.exp(2*G4cw*t1)
    if kind == 'M3tight':
        return (4/3)*om**2*C_e(t1)*np.exp(G4cw*t1)
    if kind == 'char_closed':
        return 8*om**2*C_e(t1)*np.exp((Gbar+2*ak)*t1 + C0)
    if kind == 'char_exact':
        intG, lnr = rate_pieces(t1, cbar, n=20001)
        return 8*om**2*C_e(t1)*np.exp(intG + lnr)
    raise ValueError(kind)

def max_t1(om, kind):
    lo, hi = 1e-6, 2.0
    if cert(lo, om, kind) >= 1:
        return 0.0
    for _ in range(200):
        mid = 0.5*(lo+hi)
        if cert(mid, om, kind) < 1:
            lo = mid
        else:
            hi = mid
    return lo

print("== N1: rate accounting at the reference family (cbar = %.3f) ==" % cbar_ref)
print(f"constants: a={a} b={b} theta={th} kappa={kap}  Gbar={Gbar}  c_w={c_w}  C0={C0:.4f}")
for t1 in (0.5, 1.0, 1.57, 3.0):
    intG, lnr = rate_pieces(t1, cbar_ref)
    print(f"t1={t1:5.2f}: int G = {intG:8.4f} (Gbar*t1 = {Gbar*t1:6.2f}) ; "
          f"ln(w0/w1) = {lnr:8.4f} (2|k|t1+C0 = {2*ak*t1+C0:6.2f}) ; "
          f"per-t1 rate (intG+lnr)/t1 + 2|k| = {(intG+lnr)/t1 + 2*ak:7.4f}")

print()
print("== N2: certificate comparison ==")
print("largest certified t1 (bisection):")
for om in (0.02, 0.2):
    row = [f"omega={om:5.2f}:"]
    for kind, label in (('M3','M.3'), ('M3tight','M.3-tight'), ('char_closed','char-closed'),
                        ('char_exact','char-exact')):
        tmax = max_t1(om, kind)
        row.append(f"{label} {tmax:.4f} ({tmax/delta0:6.0f}x delta0)")
    print("  " + " | ".join(row))
print("values at the reference beyond-tau* point (t1=1.57, omega=%.3f):" % omega_ref)
for kind, label in (('M3','M.3'), ('M3tight','M.3-tight'), ('char_closed','char-closed'),
                    ('char_exact','char-exact')):
    v = cert(1.57, omega_ref, kind)
    print(f"  {label:12s}: log10(value) = {np.log10(v):8.2f}  (must be >= 0, i.e. certificate FAILS: "
          f"{'OK' if v >= 1 else 'UNEXPECTED'})")

print()
print("== N3: frontier fractions 2|kappa|/Xi ==")
Xi_m3 = 2*(4*Gbar + c_w) + 2*ak
Xi_tight = (4*Gbar + c_w) + 2*ak
Xi_char = Gbar + 4*ak
intG3, lnr3 = rate_pieces(3.0, cbar_ref)
Xi_exact = (intG3 + lnr3)/3.0 + 2*ak
print(f"  M.3 (note):        Xi = {Xi_m3:5.1f}  fraction = {2*ak/Xi_m3:.4f}")
print(f"  M.3 (tightened):   Xi = {Xi_tight:5.1f}  fraction = {2*ak/Xi_tight:.4f}")
print(f"  characteristic (closed bound):  Xi = {Xi_char:5.1f}  fraction = {2*ak/Xi_char:.4f}")
print(f"  characteristic (exact, t1=3):   Xi = {Xi_exact:5.2f}  fraction = {2*ak/Xi_exact:.4f}")
print(f"  universal cap: fraction < 1/2 for every family (Xi_char >= 4|kappa| + Gbar > 4|kappa|)")

print()
print("== N4: Girsanov / characteristic-representation validation ==")
c, t1 = 2.0, 1.5
# quadrature nodes for N(0, t1)
x, wq = np.polynomial.hermite_e.hermegauss(201)
x = x*np.sqrt(t1); wq = wq/np.sum(wq)
E_rep_quad = np.sum(wq*np.exp(c*x - 0.5*c**2*t1)*np.cos(x))
E_rep_exact = np.exp(-0.5*t1)*np.cos(c*t1)
rng = np.random.default_rng(0)
Bs = rng.normal(0, np.sqrt(t1), size=200000)
E_rep_mc = np.mean(np.exp(c*Bs - 0.5*c**2*t1)*np.cos(Bs))
print(f"(a) E[E(cB)cos(B)] : exact {E_rep_exact:.6f} | quadrature {E_rep_quad:.6f} "
      f"(diff {abs(E_rep_quad-E_rep_exact):.2e}) | MC {E_rep_mc:.4f}")
E2_quad = np.sum(wq*np.exp(2*c*x - c**2*t1))
E2_exact = np.exp(c**2*t1)
print(f"(b) E[E(cB)^2]     : exact {E2_exact:.4f} | quadrature {E2_quad:.4f} "
      f"(rel diff {abs(E2_quad-E2_exact)/E2_exact:.2e})")
print(f"(c) sharpness: sup_(|xi|=1) |E[E(cB) xi]| = |E(cB)|_2 = e^(c^2 t1/2) = {np.exp(0.5*c**2*t1):.4f}, "
      f"attained at xi = E(cB)/|E(cB)|_2  (exact arithmetic: E[E^2]/|E|_2 = |E|_2)")
print()
print("done")
