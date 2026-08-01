# Numerical verification v2 for notes/problem1_horizon_structure/attempt1.md
# Fixes vs v1:
#  - Lemma-1 quadrature: log-spaced grid near x=0 handles the x^(-theta) singularity
#    for theta > 0 (v1's linear grid failed there).
#  - Variant B truncation now respects tau_c > tau_G (v1 had tau_c < tau_G, which
#    makes the effective permanent impact negative -- documented, not a theory bug).
#  - Adds a small (kappa_f, tau_f, tau_G) sweep to find configs where all three
#    flips are visible in A(l) itself (v1 showed the trend loop can mask the
#    narrow fast reversal band in A even though the spectral slope flips).
#  - Reports normalized rho(l) = A(l)/V(l) for magnitude sanity.

import numpy as np
from math import gamma as Gamma, cos, pi
import json, os

OUT = {}
HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# (T1) Lemma 1 constant -- split quadrature: log grid on (1e-12, 1), linear beyond
# ----------------------------------------------------------------------------
def bracket(x):
    return -2.0 * (1.0 - np.cos(x)) + (1.0 - np.cos(2.0 * x))

def A_powerlaw_quad(theta, xmax=2.0e4, n_per_osc=60):
    xs = np.geomspace(1e-12, 1.0, 40000)
    I1 = np.trapz(xs ** (-theta - 2.0) * bracket(xs), xs)
    n = int(xmax / (2 * pi) * 2 * n_per_osc)
    xl = np.linspace(1.0, xmax, n)
    I2 = np.trapz(xl ** (-theta - 2.0) * bracket(xl), xl)
    return (I1 + I2) / pi   # A(1) for S=|w|^-theta

def C_s(s):
    if abs(s - 1.0) < 1e-12:
        return pi / 2.0
    return -Gamma(-s) * cos(pi * s / 2.0)

lemma1 = {}
for theta in [-0.6, -0.4, -0.2, 0.2, 0.4, 0.6]:
    pred = (1.0 / pi) * C_s(1.0 + theta) * (2.0 ** (1.0 + theta) - 2.0)
    num = A_powerlaw_quad(theta)
    lemma1[f"theta={theta:+.1f}"] = dict(numeric=num, closed_form=pred,
                                         rel_err=abs(num - pred) / abs(pred))
OUT["T1_lemma1_constant"] = lemma1

# ----------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------
def make_model(gamma_=0.5, G_inf=1.0, tau_G=50.0, tau_m=5.0,
               kf=0.5, tau_f=125.0, kv=1.0, tau_v=1250.0,
               S_xi=2.0, variant="A", tau_c=None):
    beta = (1.0 - gamma_) / 2.0
    gt = G_inf * tau_G ** beta
    def T(w):
        iw = 1j * w
        if variant == "A":
            return G_inf + gt * iw ** beta
        else:
            # truncated transient; requires tau_c > tau_G for positive
            # effective permanent impact  G_eff = G_inf - gt*tau_c^-beta > 0
            return G_inf + gt * ((1.0 / tau_c + iw) ** beta - tau_c ** (-beta))
    def S_u(w):
        return (tau_m ** (-2.0) + w ** 2.0) ** ((gamma_ - 1.0) / 2.0)
    def F(w):
        return (kf / G_inf) / (1.0 + 1j * w * tau_f) - (kv / G_inf) / (1.0 + 1j * w * tau_v)
    def S_r(w):
        Tw = T(w)
        D = 1.0 - Tw * F(w)
        return (np.abs(Tw) ** 2 * S_u(w) + S_xi) / np.abs(D) ** 2
    return T, S_u, F, S_r, beta, gt

def compute_A(S_r, wmax=512.0, N=2 ** 24, ells=None):
    dw = wmax / N
    w = np.arange(N) * dw
    w[0] = 1e-12
    S = S_r(w)
    c_inf = np.mean(S[int(N * 0.999):])
    Stil = S - c_inf
    M = 2 * N
    full = np.zeros(M)
    full[:N] = Stil
    Cfft = np.fft.rfft(full).real
    dtau = 2.0 * pi / (M * dw)
    tau = np.arange(len(Cfft)) * dtau
    C = Cfft * dw / pi
    I0 = np.concatenate([[0.0], np.cumsum((C[1:] + C[:-1]) * 0.5 * dtau)])
    uC = tau * C
    I1 = np.concatenate([[0.0], np.cumsum((uC[1:] + uC[:-1]) * 0.5 * dtau)])
    def itp(arr, x):
        return np.interp(x, tau, arr)
    if ells is None:
        ells = np.geomspace(0.05, 2.0e4, 500)
    A = (itp(I1, ells) + 2.0 * ells * (itp(I0, 2 * ells) - itp(I0, ells))
         - (itp(I1, 2 * ells) - itp(I1, ells)))
    # V(l) = c_inf*l + 2*int_0^l (l-u) C(u) du
    V = c_inf * ells + 2.0 * (ells * itp(I0, ells) - itp(I1, ells))
    return ells, A, V, c_inf

def sign_flips(ells, A, floor_frac=1e-6):
    floor = floor_frac * np.max(np.abs(A))
    s = np.where(np.abs(A) < floor, 0, np.sign(A))
    flips, last = [], 0
    for i in range(len(s)):
        if s[i] == 0:
            continue
        if last != 0 and s[i] != last:
            flips.append(float(np.sqrt(ells[i] * ells[i - 1])))
        last = s[i]
    return flips

def slope_roots(S_r, wlo=1e-6, whi=50.0):
    w = np.geomspace(wlo, whi, 6000)
    th = -np.gradient(np.log(S_r(w)), np.log(w))
    roots = []
    for i in range(1, len(th)):
        if th[i - 1] * th[i] < 0:
            roots.append(1.0 / float(np.sqrt(w[i] * w[i - 1])))
    return sorted(roots)

def summarize(name, cfg, sample_ls):
    _, _, _, S_r, beta, gt = make_model(**cfg)
    wchk = np.geomspace(1e-7, 100.0, 20000)
    Tfn, Sufn, Ffn, _, _, _ = make_model(**cfg)[0:1] + (None,) * 5 if False else (None,) * 6
    # stability
    T, S_u, F, S_r, beta, gt = make_model(**cfg)
    D2min = float(np.min(np.abs(1.0 - T(wchk) * F(wchk)) ** 2))
    ells, A, V, c_inf = compute_A(S_r)
    res = dict(
        config=cfg, min_abs_D2=D2min,
        A_signs={f"l={l:g}": int(np.sign(np.interp(l, ells, A))) for l in sample_ls},
        A_flips=sign_flips(ells, A),
        slope_root_horizons=slope_roots(S_r),
        rho=({f"l={l:g}": float(np.interp(l, ells, A) / np.interp(l, ells, V))
              for l in sample_ls}),
    )
    OUT[name] = res
    return res

SAMPLE = [0.1, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 400, 800, 1500, 3000, 8000, 15000]

# (T3) fast layer only, ordering I (tau_m < tau_G), untruncated
summarize("T3_fast_layer_orderI",
          dict(kf=0.0, kv=0.0, tau_m=5.0, tau_G=50.0, variant="A"), SAMPLE)

# (T3b) fast layer only, ordering II (tau_G < tau_m)
summarize("T3b_fast_layer_orderII",
          dict(kf=0.0, kv=0.0, tau_m=20.0, tau_G=2.0, variant="A"), SAMPLE)

# (T4A) full model, untruncated transient (baseline of v1)
r = summarize("T4_full_variant_A",
              dict(tau_m=5.0, tau_G=50.0, kf=0.5, tau_f=125.0, kv=1.0,
                   tau_v=1250.0, variant="A"), SAMPLE)

# (T4B) full model, truncated transient with consistent tau_c > tau_G
summarize("T4_full_variant_B",
          dict(tau_m=5.0, tau_G=15.0, tau_c=60.0, kf=0.5, tau_f=125.0, kv=1.0,
               tau_v=1250.0, variant="B"), SAMPLE)

# closed-form h3 for the B config
kf, kv, tau_f, tau_v = 0.5, 1.0, 125.0, 1250.0
a_f, a_v = (1 - kf) ** 2, (1 + kv) ** 2
OUT["h3_closed_form_sqrt"] = float(np.sqrt(tau_f * tau_v)
                                   * ((1 - a_f) / (a_f * (a_v - 1))) ** 0.25)

# (T5) sweep: where are all three flips visible in A itself?
sweep = {}
for kf_ in [0.2, 0.3, 0.5]:
    for tau_f_ in [250.0, 500.0]:
        for tau_G_ in [15.0, 40.0]:
            cfg = dict(tau_m=2.0, tau_G=tau_G_, tau_c=4.0 * tau_G_, kf=kf_,
                       tau_f=tau_f_, kv=1.0, tau_v=10.0 * tau_f_, variant="B")
            T, S_u, F, S_r, beta, gt = make_model(**cfg)
            ells, A, V, c_inf = compute_A(S_r)
            fl = sign_flips(ells, A)
            sr = slope_roots(S_r)
            sweep[f"kf={kf_},tau_f={tau_f_},tau_G={tau_G_}"] = dict(
                A_flips=[round(x, 1) for x in fl],
                slope_roots=[round(x, 1) for x in sr],
                n_A_flips=len(fl))
OUT["T5_visibility_sweep"] = sweep

with open(os.path.join(HERE, "verify_attempt1_v2_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
print(json.dumps(OUT, indent=2, default=float))
