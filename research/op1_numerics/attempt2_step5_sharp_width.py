# Step 5: the SHARP rigorous width criterion (Theorem 5' of the note), which keeps
# the band's own attenuation instead of replacing sigma by a single global envelope.
#
# Hypotheses on the band J=[b1,b2], probe c in J, d1=c-b1, d2=b2-c:
#   (i)   theta <= -theta_in < 0 on J, and |theta| <= Theta_J on J
#   (ii)  |theta| <= Theta_lk off J                (leakage amplitude; may exceed 1)
#   (iii) chord slope of ln sigma off J bounded by Theta_env < 1   (convergence)
# Then A(e^{-c}) < 0 provided
#
#   theta_in * Jk(Theta_J,d1,d2)
#        >  Theta_lk * [ e^{-theta_in d1} Im(Theta_env,d1) + e^{Theta_J d2} Ip(Theta_env,d2) ]
#
#   Jk(a,d1,d2) = int_{-d1}^{d2} e^{-a|y|} N(y) dy
#   Ip(a,d)     = int_{d}^{inf}  e^{ a(y-d)} N(y) dy
#   Im(a,d)     = int_{-inf}^{-d} e^{-a(y+d)} N(y) dy
#
# Part A: loss factor of this criterion vs the measured exact threshold delta*.
# Part B: both criteria applied to attempt-1's own configurations.

import json, os
import numpy as np
from math import pi, log, exp

from attempt2_kernel import N_kernel, make_model

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}

YS = np.linspace(-320.0, 320.0, 6_400_001)
DY = YS[1] - YS[0]
NYS = N_kernel(YS)
_C = {}


def _cum(a):
    key = round(float(a), 10)
    if key not in _C:
        fp = np.exp(a * YS) * NYS          # for Ip
        fm = np.exp(-a * YS) * NYS         # for Im
        fj = np.exp(-a * np.abs(YS)) * NYS  # for Jk
        cs = lambda f: np.concatenate([[0.0], np.cumsum(0.5 * (f[1:] + f[:-1]) * DY)])
        _C[key] = (cs(fp), cs(fm), cs(fj))
    return _C[key]


def Jk(a, d1, d2):
    _, _, cj = _cum(a)
    return float(cj[int(np.searchsorted(YS, d2))] - cj[int(np.searchsorted(YS, -d1))])


def Ip(a, d):
    cp, _, _ = _cum(a)
    return float(exp(-a * d) * (cp[-1] - cp[int(np.searchsorted(YS, d))]))


def Im(a, d):
    _, cm, _ = _cum(a)
    return float(exp(-a * d) * (cm[int(np.searchsorted(YS, -d))] - cm[0]))


def sharp_gap(theta_in, Theta_J, Theta_lk, Theta_env, d1, d2):
    lhs = theta_in * Jk(Theta_J, d1, d2)
    rhs = Theta_lk * (exp(-theta_in * d1) * Im(Theta_env, d1)
                      + exp(Theta_J * d2) * Ip(Theta_env, d2))
    return lhs - rhs


def delta_c_sharp(th_in, th_out):
    """symmetric probe, canonical 3-band model: Theta_J=th_in, Th_lk=Th_env=th_out."""
    if th_out >= 1.0:
        return None

    def gap(d):
        return sharp_gap(th_in, th_in, th_out, th_out, d / 2, d / 2)
    lo, hi = 1e-3, 200.0
    if gap(lo) > 0:
        return lo
    if gap(hi) < 0:
        return None
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if gap(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ------------------------------------------------------------------ Part A
prev3 = json.load(open(os.path.join(HERE, "attempt2_step3_results.json")))
prev4 = json.load(open(os.path.join(HERE, "attempt2_step4_results.json")))
tab = {}
print("Part A: sharp rigorous width vs measured exact threshold\n")
for key, rec in prev3["S1_critical_width_map"].items():
    ti = float(key.split(",")[0].split("=")[1])
    to = float(key.split(",")[1].split("=")[1])
    d_ex = rec["delta_star_exact"]
    d_sharp = delta_c_sharp(ti, to)
    d_env = prev4["S4_rigorous_vs_exact_width"][key]["delta_c_rigorous_exactPQ"]
    tab[key] = dict(delta_star_exact=d_ex, delta_c_sharp=d_sharp,
                    delta_c_global_envelope=d_env,
                    loss_sharp=(d_sharp / d_ex) if (d_sharp and d_ex) else None,
                    small_slope_formula=2 * log(1 + to / ti))
    print(f"{key:<26} delta*={d_ex:6.3f}  sharp-rigorous={d_sharp if d_sharp is None else round(d_sharp,3):>7}"
          f"  (x{tab[key]['loss_sharp'] and round(tab[key]['loss_sharp'],2)})"
          f"   global-envelope={d_env if d_env is None else round(d_env,2)}")
OUT["S7_sharp_width"] = tab

# ------------------------------------------------------------------ Part B
NM = 2 ** 15 + 1
M = np.linspace(-48.0, 48.0, NM)
H = M[1] - M[0]
SIMP = np.ones(NM); SIMP[1:-1:2] = 4.0; SIMP[2:-1:2] = 2.0; SIMP *= H / 3.0

CFGS = {
    "T4A_masking": dict(tau_m=5.0, tau_G=50.0, kf=0.5, tau_f=125.0, kv=1.0,
                        tau_v=1250.0, variant="A"),
    "T4B_visible": dict(tau_m=5.0, tau_G=15.0, tau_c=60.0, kf=0.5, tau_f=125.0,
                        kv=1.0, tau_v=1250.0, variant="B"),
}
partB = {}
print("\nPart B: criteria on attempt-1's own configurations\n")
for name, cfg in CFGS.items():
    S = make_model(**cfg)["S_r"]
    sig = S(np.exp(M))
    lnsig = np.log(sig)
    th = -np.gradient(lnsig, M)
    sel = (M > -14) & (M < 8)
    ms, ths = M[sel], th[sel]
    roots = sorted(0.5 * (ms[i] + ms[i - 1]) for i in range(1, len(ths))
                   if ths[i - 1] * ths[i] < 0)
    # global chord slope of ln sigma (the convergence hypothesis)
    sub = np.arange(0, NM, 37)
    Ls, Ms_ = lnsig[sub], M[sub]
    dd = Ms_[:, None] - Ms_[None, :]
    ll = Ls[:, None] - Ls[None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        chord = np.abs(ll / dd)
    chord[~np.isfinite(chord)] = 0.0
    rows = []
    edges = [-np.inf] + roots + [np.inf]
    for j in range(len(edges) - 1):
        b1, b2 = edges[j], edges[j + 1]
        if not (np.isfinite(b1) and np.isfinite(b2)):
            continue
        inb = (M > b1) & (M < b2)
        c = 0.5 * (b1 + b2)
        d1, d2 = c - b1, b2 - c
        thb = th[inb]
        sgn = 1.0 if np.mean(thb) > 0 else -1.0
        # core slope: use the median |theta| on the middle half of the band
        core = (M > b1 + 0.25 * (b2 - b1)) & (M < b2 - 0.25 * (b2 - b1))
        theta_in = float(np.min(np.abs(th[core])))
        Theta_J = float(np.max(np.abs(thb)))
        off = (~inb) & sel
        Theta_lk = float(np.max(np.abs(th[off])))
        # chord slope measured from the probe c to every off-band point
        ic = int(np.argmin(np.abs(Ms_ - c)))
        mask_off = (Ms_ < b1) | (Ms_ > b2)
        Theta_env = float(np.max(chord[ic][mask_off]))
        # criterion (widths measured on the core, conservative)
        d1c, d2c = 0.25 * (b2 - b1), 0.25 * (b2 - b1)
        gap = (sharp_gap(theta_in, Theta_J, Theta_lk, Theta_env, d1c, d2c)
               if Theta_env < 1 else None)
        # invariant share criterion at the same probe
        dsig = np.gradient(sig, M)
        Nw = N_kernel(M - c)
        r_in = float(np.dot(SIMP, np.where(inb, np.abs(dsig), 0.0) * Nw))
        r_out = float(np.dot(SIMP, np.where(inb, 0.0, np.abs(dsig)) * Nw))
        rows.append(dict(horizon_lo=float(exp(-b2)), horizon_hi=float(exp(-b1)),
                         width=float(b2 - b1), theta_sign=int(sgn),
                         theta_in_core=theta_in, Theta_J=Theta_J,
                         Theta_lk=Theta_lk, Theta_env=Theta_env,
                         width_criterion_gap=gap,
                         width_criterion_pass=bool(gap is not None and gap > 0),
                         share_criterion_pass=bool(r_in > r_out),
                         share_ratio=r_in / r_out))
        print(f"  {name} band h=({rows[-1]['horizon_lo']:.2f},{rows[-1]['horizon_hi']:.2f}) "
              f"w={rows[-1]['width']:.2f} sgn={sgn:+.0f}: th_in_core={theta_in:.3f} "
              f"Th_J={Theta_J:.3f} Th_lk={Theta_lk:.3f} Th_env={Theta_env:.3f} "
              f"|| width-crit={rows[-1]['width_criterion_pass']} "
              f"share-crit={rows[-1]['share_criterion_pass']} (ratio {r_in/r_out:.2f})")
    partB[name] = rows
OUT["S8_criteria_on_attempt1_models"] = partB

with open(os.path.join(HERE, "attempt2_step5_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
