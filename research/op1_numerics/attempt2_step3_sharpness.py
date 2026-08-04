# Step 3: sharpness of the masking threshold on the canonical three-band spectrum
#
#   theta(m) = +theta_out       m < -delta/2      (momentum, semi-infinite)
#            = -theta_in        |m| < delta/2     (the sandwiched reversal band)
#            = +theta_out       m > +delta/2      (momentum, semi-infinite)
#
# sigma = exp(-int theta).  We compute F(L) = A(e^L)/e^L = int theta sigma N(m+L) dm
# exactly (kernel N from attempt2_kernel) and locate
#
#   delta*(theta_in, theta_out) = inf{ delta : exists L with F(L) < 0 }
#
# and compare with two analytic predictions derived in the note:
#   (i)  the model-kernel (pi N = e^{-|y|}) centre-probe formula
#          th_in[(1-p)/(1+th_in) + (1-q)/(1-th_in)] > th_out[p/(1-th_out) + q/(1+th_out)]
#          p = e^{-(1+th_in)d/2}, q = e^{-(1-th_in)d/2}
#   (ii) its small-slope reduction  delta_c = 2 ln(1 + theta_out/theta_in).
#
# Also: a smoothed variant (logistic corners) to show the effect is not an artifact
# of the piecewise-constant profile.

import json, os
import numpy as np
from math import pi, log, exp

from attempt2_kernel import N_kernel

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}

MLIM, HSTEP = 200.0, 0.01
NM = int(2 * MLIM / HSTEP) + 1
if NM % 2 == 0:
    NM += 1
M = np.linspace(-MLIM, MLIM, NM)
H = M[1] - M[0]
SIMP = np.ones(NM); SIMP[1:-1:2] = 4.0; SIMP[2:-1:2] = 2.0; SIMP *= H / 3.0
DIFF = np.arange(-(NM - 1), NM) * H
NTAB = N_kernel(DIFF)
NTAB0 = np.exp(-np.abs(DIFF)) / pi          # model kernel, for comparison


def shift(tab, j):
    return tab[(NM - 1) - j: (2 * NM - 1) - j]


def theta_profile(delta, th_in, th_out, smooth=0.0):
    if smooth <= 0:
        return np.where(np.abs(M) < delta / 2, -th_in, th_out)
    # logistic corners of width `smooth` (nats)
    a = 1.0 / smooth
    ramp = 1.0 / (1 + np.exp(-a * (np.abs(M) - delta / 2)))
    return -th_in + (th_in + th_out) * ramp


def F_of_L(delta, th_in, th_out, smooth=0.0, tab=None, probe_idx=None):
    """F(L) = int theta sigma N(m+L) dm on a set of probes (grid indices)."""
    tab = NTAB if tab is None else tab
    th = theta_profile(delta, th_in, th_out, smooth)
    # ln sigma(m) = -int_0^m theta  (cumulative trapezoid), normalised at m=0
    ln_sig = -np.concatenate([[0.0], np.cumsum(0.5 * (th[1:] + th[:-1]) * H)])
    ln_sig -= ln_sig[NM // 2]
    ts = th * np.exp(ln_sig)
    if probe_idx is None:
        k0 = NM // 2
        span = max(3, int(delta / 2 / H))
        probe_idx = np.unique(np.linspace(k0 - span, k0 + span, 61).astype(int))
    return np.array([float(np.dot(SIMP, ts * shift(tab, int(k)))) for k in probe_idx])


def masked(delta, th_in, th_out, smooth=0.0, tab=None):
    """True if A(l) never turns negative anywhere inside the band."""
    return float(np.min(F_of_L(delta, th_in, th_out, smooth, tab))) >= 0.0


def critical_delta(th_in, th_out, smooth=0.0, tab=None, lo=0.02, hi=30.0):
    if not masked(lo, th_in, th_out, smooth, tab):
        return lo
    if masked(hi, th_in, th_out, smooth, tab):
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if masked(mid, th_in, th_out, smooth, tab):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---- analytic model-kernel centre-probe threshold
def delta_c_model(th_in, th_out):
    def gap(d):
        p = exp(-(1 + th_in) * d / 2)
        q = exp(-(1 - th_in) * d / 2)
        lhs = th_in * ((1 - p) / (1 + th_in) + (1 - q) / (1 - th_in))
        rhs = th_out * (p / (1 - th_out) + q / (1 + th_out))
        return lhs - rhs
    lo, hi = 1e-6, 60.0
    if gap(lo) > 0:
        return lo
    if gap(hi) < 0:
        return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if gap(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# --------------------------------------------------------------- validation
# V5: closed-form model-kernel F(0) vs numeric model-kernel F(0)
v5 = {}
for (d, ti, to) in [(1.0, 0.4, 0.4), (2.0, 0.2, 0.6), (3.0, 0.5, 0.3)]:
    num = float(F_of_L(d, ti, to, tab=NTAB0, probe_idx=[NM // 2])[0])
    p = exp(-(1 + ti) * d / 2); q = exp(-(1 - ti) * d / 2)
    closed = (to * (p / (1 - to) + q / (1 + to))
              - ti * ((1 - p) / (1 + ti) + (1 - q) / (1 - ti))) / pi
    v5[f"d={d},th_in={ti},th_out={to}"] = dict(numeric=num, closed_form=closed,
                                               rel_err=abs(num - closed) / abs(closed))
OUT["V5_model_kernel_closed_form"] = v5

# --------------------------------------------------------------- the map
grid_in = [0.1, 0.2, 0.3, 0.5, 0.7]
grid_out = [0.1, 0.2, 0.3, 0.5, 0.7, 0.9]
table = {}
for ti in grid_in:
    for to in grid_out:
        d_exact = critical_delta(ti, to)
        d_model = delta_c_model(ti, to)
        d_small = 2 * log(1 + to / ti)
        table[f"th_in={ti},th_out={to}"] = dict(
            delta_star_exact=d_exact, delta_c_model_kernel=d_model,
            delta_c_smallslope=d_small,
            ratio_model_over_exact=(d_model / d_exact) if (d_exact and d_model) else None,
            ratio_small_over_exact=(d_small / d_exact) if d_exact else None,
            decades_exact=(d_exact / log(10)) if d_exact else None)
        print(f"th_in={ti:<4} th_out={to:<4} delta*={d_exact if d_exact is None else round(d_exact,3)} "
              f"(={None if d_exact is None else round(d_exact/log(10),2)} dec)  "
              f"model-kernel bound={None if d_model is None else round(d_model,3)}  "
              f"2ln(1+r)={round(d_small,3)}")
OUT["S1_critical_width_map"] = table

# --------------------------------------------------------------- smoothing
sm = {}
for s in [0.0, 0.1, 0.3, 0.6]:
    d = critical_delta(0.3, 0.5, smooth=s)
    sm[f"smooth={s}"] = d
    print(f"smoothing {s}: delta* = {d}")
OUT["S2_smoothed_corners"] = sm

# ------------------------------------------------- openness / robustness
rob = {}
base = dict(th_in=0.3, th_out=0.6, delta=1.4)
for dti in [-0.05, 0.0, 0.05]:
    for dto in [-0.1, 0.0, 0.1]:
        for dd in [-0.15, 0.0, 0.15]:
            ti, to, d = base["th_in"] + dti, base["th_out"] + dto, base["delta"] + dd
            rob[f"th_in={ti:.2f},th_out={to:.2f},delta={d:.2f}"] = bool(masked(d, ti, to))
OUT["S3_openness"] = rob
print("openness: masked in", sum(rob.values()), "of", len(rob), "perturbations of "
      "(th_in,th_out,delta)=(0.3,0.6,1.4)")

with open(os.path.join(HERE, "attempt2_step3_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
