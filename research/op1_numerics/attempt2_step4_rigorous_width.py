# Step 4: the RIGOROUS width criterion, and how lossy it is.
#
# Theorem 5 (note):  band J = [b1,b2], probe at c in J, d1 = c-b1, d2 = b2-c,
#   theta <= -theta_in < 0 on J, |theta| <= Theta_out off J,
#   chord bound |ln sigma(m) - ln sigma(c)| <= Theta |m-c|  with Theta < 1.
# Then  A(e^{-c}) < 0  provided
#       theta_in * Q(d1,d2;Theta)  >  Theta_out * P(d1,d2;Theta),
#   Q = int_{-d1}^{d2} e^{-Theta|y|} N(y) dy,
#   P = int_{y<-d1} e^{Theta|y|}N + int_{y>d2} e^{Theta|y|}N.
#
# Here we (a) evaluate P,Q exactly, (b) solve for the critical symmetric width
# delta_c^rig, (c) compare with the measured exact threshold delta* from step 3 and
# with the crude closed-form corollary that replaces pi N(y) by nu_- / nu_+ e^{-|y|},
# (d) measure how tight the |sigma'|-share criterion is on the attempt-1 models
# (i.e. how much cancellation the outside integral actually enjoys).

import json, os
import numpy as np
from math import pi, log, exp

from attempt2_kernel import N_kernel, make_model

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}
NU_MINUS, NU_PLUS = 0.6081795685, 1.8179629504     # measured in step 1

YS = np.linspace(-260.0, 260.0, 5_200_001)
NYS = N_kernel(YS)
_CACHE = {}


def _cum(Theta):
    """cumulative integrals of e^{-Th|y|}N and e^{+Th|y|}N (cached per Theta)."""
    if Theta not in _CACHE:
        e = np.exp(-Theta * np.abs(YS))
        fq, fp = e * NYS, NYS / e
        dy = YS[1] - YS[0]
        cq = np.concatenate([[0.0], np.cumsum(0.5 * (fq[1:] + fq[:-1]) * dy)])
        cp = np.concatenate([[0.0], np.cumsum(0.5 * (fp[1:] + fp[:-1]) * dy)])
        _CACHE[Theta] = (cq, cp)
    return _CACHE[Theta]


def PQ(d1, d2, Theta):
    cq, cp = _cum(Theta)
    i1 = int(np.searchsorted(YS, -d1))
    i2 = int(np.searchsorted(YS, d2))
    Q = cq[i2] - cq[i1]
    P = (cp[i1] - cp[0]) + (cp[-1] - cp[i2])
    return float(P), float(Q)


def delta_c_rigorous(th_in, th_out, Theta=None):
    Theta = max(th_in, th_out) if Theta is None else Theta
    if Theta >= 1.0:
        return None

    def gap(d):
        P, Q = PQ(d / 2, d / 2, Theta)
        return th_in * Q - th_out * P
    lo, hi = 1e-3, 240.0
    if gap(lo) > 0:
        return lo
    if gap(hi) < 0:
        return None
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        if gap(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def delta_c_nu(th_in, th_out, Theta=None):
    """Closed-form corollary: pi N in [nu_- e^{-|y|}, nu_+ e^{-|y|}]."""
    Theta = max(th_in, th_out) if Theta is None else Theta
    if Theta >= 1.0:
        return None

    def gap(d):
        Q = (NU_MINUS / pi) * 2 * (1 - exp(-(1 + Theta) * d / 2)) / (1 + Theta)
        P = (NU_PLUS / pi) * 2 * exp(-(1 - Theta) * d / 2) / (1 - Theta)
        return th_in * Q - th_out * P
    lo, hi = 1e-3, 400.0
    if gap(lo) > 0:
        return lo
    if gap(hi) < 0:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if gap(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


prev = json.load(open(os.path.join(HERE, "attempt2_step3_results.json")))
star = prev["S1_critical_width_map"]

tab = {}
for key, rec in star.items():
    ti = float(key.split(",")[0].split("=")[1])
    to = float(key.split(",")[1].split("=")[1])
    d_rig = delta_c_rigorous(ti, to)
    d_nu = delta_c_nu(ti, to)
    d_ex = rec["delta_star_exact"]
    tab[key] = dict(delta_star_exact=d_ex, delta_c_rigorous_exactPQ=d_rig,
                    delta_c_nu_closed_form=d_nu,
                    loss_rig=(d_rig / d_ex) if (d_rig and d_ex) else None,
                    loss_nu=(d_nu / d_ex) if (d_nu and d_ex) else None)
    print(f"{key:<26} delta*={d_ex:6.3f}  rigorous={d_rig if d_rig is None else round(d_rig,3):>7}"
          f"  (x{tab[key]['loss_rig'] and round(tab[key]['loss_rig'],2)})"
          f"   nu-closed={d_nu if d_nu is None else round(d_nu,2):>7}"
          f"  (x{tab[key]['loss_nu'] and round(tab[key]['loss_nu'],2)})")
OUT["S4_rigorous_vs_exact_width"] = tab

# ------------------------------------------------------------------ tightness
# How close is  |int_{J^c} sigma' N|  to  int_{J^c} |sigma'| N  on real models?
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
tight = {}
for name, cfg in CFGS.items():
    S = make_model(**cfg)["S_r"]
    sig = S(np.exp(M))
    th = -np.gradient(np.log(sig), M)
    dsig = np.gradient(sig, M)
    sel = (M > -14) & (M < 8)
    ms, ths = M[sel], th[sel]
    roots = [0.5 * (ms[i] + ms[i - 1]) for i in range(1, len(ths))
             if ths[i - 1] * ths[i] < 0]
    edges = [-np.inf] + sorted(roots) + [np.inf]
    rows = []
    for j in range(len(edges) - 1):
        b1, b2 = edges[j], edges[j + 1]
        inb = (M > b1) & (M < b2)
        if inb.sum() < 10:
            continue
        c = 0.5 * (max(b1, -12.0) + min(b2, 6.0))
        Nw = N_kernel(M + (-c))
        out_abs = float(np.dot(SIMP, np.where(inb, 0.0, np.abs(dsig)) * Nw))
        out_sgn = abs(float(np.dot(SIMP, np.where(inb, 0.0, dsig) * Nw)))
        in_abs = float(np.dot(SIMP, np.where(inb, np.abs(dsig), 0.0) * Nw))
        rows.append(dict(horizon_lo=float(exp(-b2)) if np.isfinite(b2) else None,
                         horizon_hi=float(exp(-b1)) if np.isfinite(b1) else None,
                         R_in=in_abs, R_out_abs=out_abs, R_out_signed=out_sgn,
                         cancellation=out_sgn / out_abs,
                         criterion_pass=bool(in_abs > out_abs),
                         exact_pass=bool(in_abs > out_sgn)))
    tight[name] = rows
    print(f"\n{name}:")
    for r in rows:
        print(f"   h=({r['horizon_lo']}, {r['horizon_hi']}): |out|/out_abs = "
              f"{r['cancellation']:.3f}   crit={r['criterion_pass']} exact={r['exact_pass']}")
OUT["S5_leakage_cancellation"] = tight

# ------------------------------------------------------ is N log-concave?
ys = np.linspace(-8, 12, 400001)
lnN = np.log(N_kernel(ys))
d2 = np.gradient(np.gradient(lnN, ys), ys)
OUT["S6_logconcavity"] = dict(
    max_second_derivative=float(np.max(d2[2:-2])),
    y_at_max=float(ys[2:-2][np.argmax(d2[2:-2])]),
    frac_convex=float(np.mean(d2[2:-2] > 0)),
    log_concave=bool(np.max(d2[2:-2]) <= 0))
print("\nlog-concavity of N:", OUT["S6_logconcavity"])

with open(os.path.join(HERE, "attempt2_step4_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
