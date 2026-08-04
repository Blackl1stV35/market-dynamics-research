# Step 6: the single-crossing case.  Claim (Theorem 6 of the note): if theta changes
# sign exactly once, masking is impossible -- A(l) must change sign too -- and the
# A-zero sits within a bounded log-distance of the theta-zero.
#
# Two-band model:  theta(m) = th_lo  for m<0,  th_hi for m>0, opposite signs.
# We locate the A-zero and measure  offset = ln(l_A) - ln(l_theta)  (l_theta = 1).
#
# Also: the same measurement for the multi-band configurations of attempt 1 that
# pass the share criterion (how good is "nearby" in practice).

import json, os
import numpy as np
from math import pi, log, exp

from attempt2_kernel import N_kernel, make_model

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}

MLIM, HSTEP = 220.0, 0.01
NM = int(2 * MLIM / HSTEP) + 1
if NM % 2 == 0:
    NM += 1
M = np.linspace(-MLIM, MLIM, NM)
H = M[1] - M[0]
SIMP = np.ones(NM); SIMP[1:-1:2] = 4.0; SIMP[2:-1:2] = 2.0; SIMP *= H / 3.0
DIFF = np.arange(-(NM - 1), NM) * H
NTAB = N_kernel(DIFF)


def shift(j):
    return NTAB[(NM - 1) - j: (2 * NM - 1) - j]


def two_band_F(th_lo, th_hi, probes_m):
    th = np.where(M < 0, th_lo, th_hi)
    ln_sig = -np.concatenate([[0.0], np.cumsum(0.5 * (th[1:] + th[:-1]) * H)])
    ln_sig -= ln_sig[NM // 2]
    ts = th * np.exp(ln_sig)
    idx = [int(np.argmin(np.abs(M - p))) for p in probes_m]
    return np.array([float(np.dot(SIMP, ts * shift(k))) for k in idx])


probes = np.linspace(-14, 14, 561)
res = {}
worst = 0.0
for th_lo in [-0.9, -0.7, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.7, 0.9]:
    for th_hi in [-0.9, -0.7, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.7, 0.9]:
        if th_lo * th_hi >= 0:
            continue          # not a sign change
        F = two_band_F(th_lo, th_hi, probes)
        sgn = np.sign(F)
        changes = [0.5 * (probes[i] + probes[i - 1]) for i in range(1, len(F))
                   if sgn[i] * sgn[i - 1] < 0]
        # probes[0] = deep low frequency (m<<0, band th_lo);
        # probes[-1] = deep high frequency (m>>0, band th_hi)
        ok_ends = (np.sign(F[0]) == np.sign(th_lo)) and (np.sign(F[-1]) == np.sign(th_hi))
        # probes_m = c = ln(omega) = -ln(l); offset in log-horizon = -c
        offs = [-c for c in changes]
        res[f"th_lo={th_lo},th_hi={th_hi}"] = dict(
            n_A_zeros=len(changes), A_zero_log_horizon_offset=offs,
            ends_match_band_signs=bool(ok_ends))
        if offs:
            worst = max(worst, max(abs(o) for o in offs))
        print(f"th_lo={th_lo:+.1f} th_hi={th_hi:+.1f}: n_A_zeros={len(changes)} "
              f"offset(nats)={[round(o,3) for o in offs]} ends_ok={ok_ends}")
OUT["S9_two_band"] = res
OUT["S9_max_abs_offset_nats"] = worst
print(f"\nmax |offset| over all single-crossing two-band models: {worst:.3f} nats "
      f"({worst/log(10):.3f} decades)")

# ------------------------------------------------- attempt-1 multi-band offsets
NM2 = 2 ** 15 + 1
M2 = np.linspace(-48.0, 48.0, NM2)
H2 = M2[1] - M2[0]
S2 = np.ones(NM2); S2[1:-1:2] = 4.0; S2[2:-1:2] = 2.0; S2 *= H2 / 3.0
CFGS = {
    "T3_fast_orderI": dict(kf=0.0, kv=0.0, tau_m=5.0, tau_G=50.0, variant="A"),
    "T3b_fast_orderII": dict(kf=0.0, kv=0.0, tau_m=20.0, tau_G=2.0, variant="A"),
    "T4B_visible": dict(tau_m=5.0, tau_G=15.0, tau_c=60.0, kf=0.5, tau_f=125.0,
                        kv=1.0, tau_v=1250.0, variant="B"),
}
off = {}
for name, cfg in CFGS.items():
    S = make_model(**cfg)["S_r"]
    sig = S(np.exp(M2))
    th = -np.gradient(np.log(sig), M2)
    dsig = np.gradient(sig, M2)
    sel = (M2 > -14) & (M2 < 8)
    ms, ths = M2[sel], th[sel]
    roots_h = sorted(exp(-0.5 * (ms[i] + ms[i - 1])) for i in range(1, len(ths))
                     if ths[i - 1] * ths[i] < 0)
    ells = np.geomspace(0.05, 5e4, 1200)
    A = np.array([-l * float(np.dot(S2, dsig * N_kernel(M2 + log(l)))) for l in ells])
    fl = [float(np.sqrt(ells[i] * ells[i - 1])) for i in range(1, len(A))
          if A[i - 1] * A[i] < 0]
    pairs = []
    for f in fl:
        r = min(roots_h, key=lambda x: abs(log(f / x)))
        pairs.append(dict(A_flip=f, nearest_theta_root=r, offset_nats=log(f / r)))
    off[name] = dict(theta_roots=roots_h, A_flips=fl, pairs=pairs)
    print(f"\n{name}: theta-roots {[round(x,2) for x in roots_h]}  A-flips "
          f"{[round(x,2) for x in fl]}  offsets "
          f"{[round(p['offset_nats'],3) for p in pairs]}")
OUT["S10_multiband_offsets"] = off

with open(os.path.join(HERE, "attempt2_step6_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
