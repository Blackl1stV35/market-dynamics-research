"""
ADVERSARIAL VERIFICATION -- PART C: targeted counterexample hunting + the remaining claims.

C1  is  0 < Phi(A,m;c) <= Pi*(c)  really true for EVERY A > c/2 and every m?   (the note uses
    this to control the remainder in Theorem 3 and to bound the loss in Theorem 8)
C2  is the ONLY critical point of Phi the symmetric one? (scan for a second stationary point)
C3  the large-cost calendar-time form  T*(delta) ~ (1/delta)[2/kappa + c_tilde^2/(2 sigma^2)]
C4  the worked calibration table (half-life / vol / cost -> T*)
C5  does A(c) = Q[Psi'^2/4 + 1] ever exceed Q*1.2216 (the Corollary-5 bound) anywhere?
C6  hypothesis (H1) stress: do the moments E[u^2], E[u^4] of u = s_hat/s - 1 actually exist?
    (measure the empirical tail of s_hat; a Pareto-2 right tail would make E[u^2] infinite)
"""
import json
import os
import numpy as np
from scipy.special import erfi
from scipy.optimize import brentq

SQ2PI = np.sqrt(2 * np.pi)
OUT = {}


def G(a):
    return np.sqrt(np.pi / 2) * erfi(np.asarray(a, float) / np.sqrt(2))


def Dfun(a):
    a = np.asarray(a, float)
    return G(a) * np.exp(-a * a / 2)


def Dbig(a):
    """asymptotic D(a) = sum_k (2k-1)!!/a^{2k+1}, for a >= 12"""
    t, tot = 1.0 / a, 0.0
    for k in range(1, 45):
        tot += t
        t *= (2 * k - 1) / (a * a)
    return tot


def margin_star(c):
    """d*(c) = a*(c) - c/2, solved in the WELL-CONDITIONED margin variable:
    d = D(c/2 + d)."""
    f = lambda d: d - (float(Dfun(c / 2 + d)) if c / 2 + d < 12 else Dbig(c / 2 + d))
    return brentq(f, 1e-300, 0.766, xtol=1e-300, rtol=8.9e-16, maxiter=300)


def a_star(c):
    if c <= 0:
        return 0.0
    return c / 2 + margin_star(c)


def Q_of_margin(c):
    d = margin_star(c)
    return (c / 2 + d) / d


def Psi_prime_margin(c):
    d = margin_star(c)
    a = c / 2 + d
    return a - c / (2 * a * d)


def Pi_star(c):
    a = a_star(c)
    return np.sqrt(2 / np.pi) * np.exp(-a * a / 2)


def Phi(A, m, c):
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        return 2 * (2 * A - c) / (SQ2PI * (G(m + A) - G(m - A)))


def Q_of(c):
    a = a_star(c)
    return 2 * a / (2 * a - c)


def Psi_prime(c):
    a = a_star(c)
    return a - c / (a * (2 * a - c))


# ------------------------------------------------------------------ C1
print("=" * 96)
print("C1  is 0 < Phi(A,m;c) <= Pi*(c) for every A > c/2, every m?")
rows = []
for c in (0.01, 0.3, 1.0, 3.0, 8.0):
    P = Pi_star(c)
    worst, argw = -np.inf, None
    for A in np.linspace(c / 2 + 1e-6, c / 2 + 12.0, 4001):
        ms = np.linspace(0, 12.0, 601)
        v = Phi(A, ms, c)
        v = np.where(np.isfinite(v), v, 0.0)
        i = int(np.argmax(v))
        if v[i] > worst:
            worst, argw = float(v[i]), (float(A), float(ms[i]))
    rows.append(dict(c=c, Pi_star=P, sup_Phi=worst, arg=argw, excess=worst / P - 1))
    print(f"    c={c:6.2f}: Pi* = {P:.8f}   sup Phi = {worst:.8f}  at (A,m)={argw}   "
          f"sup/Pi* - 1 = {worst/P-1:+.2e}")
OUT["C1"] = rows

# ------------------------------------------------------------------ C2
print("\n" + "=" * 96)
print("C2  scan for a SECOND stationary point of Phi in (alpha,beta)")
rows = []
for c in (0.3, 1.0, 3.0):
    h = 1e-6
    al = np.linspace(c / 2 + 1e-3, c / 2 + 8, 900)
    be = np.linspace(-8, c / 2 - 1e-3, 900)
    AL, BE = np.meshgrid(al, be, indexing="ij")
    ok = (AL - BE) > c
    ga = (Phi((AL + h - BE) / 2, (AL + h + BE) / 2, c) -
          Phi((AL - h - BE) / 2, (AL - h + BE) / 2, c)) / (2 * h)
    gb = (Phi((AL - BE - h) / 2, (AL + BE + h) / 2, c) -
          Phi((AL - BE + h) / 2, (AL + BE - h) / 2, c)) / (2 * h)
    gn = np.hypot(ga, gb)
    gn = np.where(ok & np.isfinite(gn), gn, np.inf)
    # mask a disc around the known optimum
    a0 = a_star(c)
    far = (np.abs(AL - a0) > 0.25) | (np.abs(BE + a0) > 0.25)
    gm = np.where(far, gn, np.inf)
    i = np.unravel_index(np.argmin(gm), gm.shape)
    rows.append(dict(c=c, a_star=a0, min_grad_away_from_optimum=float(gm[i]),
                     at=(float(AL[i]), float(BE[i])),
                     grad_scale=float(np.nanmedian(gn[np.isfinite(gn)]))))
    print(f"    c={c:5.2f}: optimum at ({a0:.4f},{-a0:.4f}); smallest |grad Phi| anywhere else "
          f"on the grid = {gm[i]:.3e} at ({AL[i]:.3f},{BE[i]:.3f})  "
          f"[median |grad| = {np.nanmedian(gn[np.isfinite(gn)]):.3e}]")
OUT["C2"] = rows

# ------------------------------------------------------------------ C3/C4
print("\n" + "=" * 96)
print("C3  large-cost calendar form  T*(delta) = (1/delta)[2/kappa + c_tilde^2/(2 sigma^2)]")
rows = []
for kappa, sigma, ct in ((1.0, 1.0, 5.0), (0.2, 0.02, 0.05), (2.0, 0.5, 2.0)):
    s = sigma / np.sqrt(2 * kappa)
    c = ct / s
    A = Q_of(c) * (0.25 * Psi_prime(c) ** 2 + 1)
    dl = 0.1
    exact = A / (dl * kappa)
    approx = (1 / dl) * (2 / kappa + ct ** 2 / (2 * sigma ** 2))
    rows.append(dict(kappa=kappa, sigma=sigma, c_tilde=ct, c=c, A=A, T_star=exact,
                     T_star_largec=approx, ratio=approx / exact))
    print(f"    kappa={kappa:4.1f} sigma={sigma:5.2f} c~={ct:5.2f} -> c={c:8.3f}  A={A:10.3f}  "
          f"T*={exact:10.2f}  large-c form={approx:10.2f}  ratio={approx/exact:.4f}")
OUT["C3"] = rows

print("\nC4  worked calibrations (reproducing the note's table)")
print(f"    {'half-life':>10} {'sig/day':>8} {'c_tilde':>8} {'s':>9} {'c':>8} {'A(c)':>8} "
      f"{'T* days':>9}")
rows = []
for hl, sg, ct in ((5.0, 0.010, 0.0005), (5.0, 0.010, 0.0020), (5.0, 0.010, 0.0050),
                   (21.0, 0.010, 0.0020), (1.0, 0.010, 0.0020)):
    kap = np.log(2) / hl
    s = sg / np.sqrt(2 * kap)
    c = ct / s
    A = Q_of(c) * (0.25 * Psi_prime(c) ** 2 + 1)
    Ts = A / (0.10 * kap)
    rows.append(dict(hl=hl, sigma=sg, c_tilde=ct, s=s, c=c, A=A, T_star_days=Ts))
    print(f"    {hl:10.1f} {sg:8.4f} {ct:8.4f} {s:9.5f} {c:8.4f} {A:8.4f} {Ts:9.1f}")
OUT["C4"] = rows

# ------------------------------------------------------------------ C5
print("\n" + "=" * 96)
print("C5  is A(c)/Q(c) <= 1 + (sup Psi')^2/4 = 1.2216 everywhere?")
cs = np.concatenate([np.geomspace(1e-8, 1, 4000), np.geomspace(1, 1e6, 6000)[1:]])
rat = []
for c in cs:
    rat.append(1 + Psi_prime_margin(c) ** 2 / 4)
rat = np.array(rat)
i = int(np.argmax(rat))
print(f"    max_c A/Q = {rat[i]:.6f}  at c = {cs[i]:.5f}   (bound quoted in the note: 1.2216)")
print(f"    corresponding max s-hat-channel share = {100*(rat[i]-1)/rat[i]:.2f}%  "
      f"(note: 18.1%)")
OUT["C5"] = {"max_A_over_Q": float(rat[i]), "argmax_c": float(cs[i]),
             "max_share_pct": float(100 * (rat[i] - 1) / rat[i])}

# ------------------------------------------------------------------ C6
print("\n" + "=" * 96)
print("C6  hypothesis (H1) stress: do E[u^2], E[u^4] of u = s_hat/s - 1 exist?")
print("    (tail exponent of s_hat, from the empirical survival function; xi <= 2 => E[u^2]=inf)")
rng = np.random.default_rng(112358)
rows = []
for T, Dl in ((25.0, 0.25), (50.0, 0.25), (100.0, 0.25)):
    n = int(T / Dl)
    rho = np.exp(-Dl)
    s = 1 / np.sqrt(2)
    sd = s * np.sqrt(1 - rho ** 2)
    R = 400000
    x = s * rng.standard_normal(R)
    Sx = np.zeros(R); Sy = np.zeros(R); Sxx = np.zeros(R); Sxy = np.zeros(R); Syy = np.zeros(R)
    for _ in range(n):
        y = rho * x + sd * rng.standard_normal(R)
        Sx += x; Sy += y; Sxx += x * x; Sxy += x * y; Syy += y * y
        x = y
    N = float(n)
    b = (Sxy - Sx * Sy / N) / (Sxx - Sx * Sx / N)
    n_explosive = int((b >= 1).sum())
    bb = np.clip(b, 1e-12, 1 - 1e-12)
    c0 = Sy / N - bb * Sx / N
    rss = Syy - 2 * bb * Sxy - 2 * c0 * Sy + bb * bb * Sxx + 2 * bb * c0 * Sx + N * c0 * c0
    sh = np.sqrt(np.maximum(rss / N, 1e-300) / (1 - bb * bb)) / s
    z = np.sort(sh)
    # Hill estimator on the top 0.5%
    k = int(0.005 * R)
    tail = z[-k:]
    hill = 1.0 / (np.log(tail).mean() - np.log(z[-k - 1]))
    rows.append(dict(T=T, n_rhohat_ge_1=n_explosive, max_s_ratio=float(z[-1]),
                     q999=float(np.quantile(sh, 0.999)), hill_tail_index=float(hill),
                     emp_var=float(np.var(sh - 1, ddof=1)),
                     pred_var=float(Dl / (2 * T) / np.tanh(Dl) * (Dl / np.tanh(Dl)) ** 0)))
    print(f"    T={T:5.0f}: #(rho_hat >= 1) = {n_explosive:6d}/{R}   max(s_hat/s) = {z[-1]:9.2f}  "
          f"q99.9 = {np.quantile(sh,0.999):7.3f}   Hill tail index = {hill:6.3f}")
print("    (a Hill index near or below 2 means E[u^2] does not exist for that T -- the")
print("     literal form of hypothesis (H1) then needs truncated moments, which is what the")
print("     proof of Theorem 3 actually uses on the event E_eps.)")
OUT["C6"] = rows

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_attempt1_partC_results.json")
with open(p, "w", encoding="utf8") as fh:
    json.dump(OUT, fh, indent=2, default=float)
print(f"\nwritten to {p}")
