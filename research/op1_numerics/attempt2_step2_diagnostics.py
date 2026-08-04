# Step 2: apply the band-share criterion of attempt2 to every configuration that
# attempt1 tested, and check that it discriminates "flip visible in A" from "masked".
#
# For each config:
#   * theta(m) on a fine log-frequency grid; its sign-change frequencies; sup|theta|
#   * A(l) recomputed with the (validated) positive-kernel representation
#   * for each theta-band J, the *invariant* share diagnostic
#         R_in(L)  = int_J    |sigma'| N(m+L) dm
#         R_out(L) = int_J^c  |sigma'| N(m+L) dm
#     evaluated at the log-centre probe and at the best probe inside J.
#     Criterion (D'):  R_in > R_out  ==>  sign A(e^{-L}) = sign theta on J.
#   * theta-form quantities theta_in = inf_J|theta|, Theta_out = sup_{J^c}|theta|
#
# Speed: probes are placed on grid nodes so N(m + L) is a pure array shift of one
# pre-tabulated difference kernel.

import json, os
import numpy as np
from math import pi, log, exp

from attempt2_kernel import N_kernel, A_via_kernel, make_model

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}

CFGS = {
    "T3_fast_orderI":   dict(kf=0.0, kv=0.0, tau_m=5.0, tau_G=50.0, variant="A"),
    "T3b_fast_orderII": dict(kf=0.0, kv=0.0, tau_m=20.0, tau_G=2.0, variant="A"),
    "T4A_masking":      dict(tau_m=5.0, tau_G=50.0, kf=0.5, tau_f=125.0, kv=1.0,
                             tau_v=1250.0, variant="A"),
    "T4B_visible":      dict(tau_m=5.0, tau_G=15.0, tau_c=60.0, kf=0.5, tau_f=125.0,
                             kv=1.0, tau_v=1250.0, variant="B"),
}
for kf_ in [0.2, 0.3, 0.5]:
    for tf_ in [250.0, 500.0]:
        for tG_ in [15.0, 40.0]:
            CFGS[f"sweep_kf{kf_}_tf{tf_:.0f}_tG{tG_:.0f}"] = dict(
                tau_m=2.0, tau_G=tG_, tau_c=4.0 * tG_, kf=kf_, tau_f=tf_,
                kv=1.0, tau_v=10.0 * tf_, variant="B")

# ------------------------------------------------------------------ grid
NM = 2 ** 15 + 1
M = np.linspace(-48.0, 48.0, NM)
H = M[1] - M[0]
SIMP = np.ones(NM)
SIMP[1:-1:2] = 4.0
SIMP[2:-1:2] = 2.0
SIMP *= H / 3.0
# difference-kernel table: NTAB[k] = N(M[i] - M[j]) with k = i - j + (NM-1)
DIFF = np.arange(-(NM - 1), NM) * H
NTAB = N_kernel(DIFF)


def N_shift(j):
    """array N(M - M[j]) i.e. the kernel with probe L = -M[j]."""
    return NTAB[(NM - 1) - j: (2 * NM - 1) - j]


def integ(f):
    return float(np.dot(SIMP, f))


def analyse(cfg):
    S = make_model(**cfg)["S_r"]
    sig = S(np.exp(M))
    th = -np.gradient(np.log(sig), M)
    dsig = np.gradient(sig, M)
    absd = np.abs(dsig)

    sel = (M > -14.0) & (M < 8.0)
    ms, ths = M[sel], th[sel]
    roots_m = [0.5 * (ms[i] + ms[i - 1]) for i in range(1, len(ths))
               if ths[i - 1] * ths[i] < 0]
    roots_h = sorted(float(exp(-r)) for r in roots_m)

    ells = np.geomspace(0.02, 1.0e6, 900)
    A = A_via_kernel(S, ells, grid=type("G", (), dict(m=M, h=H, w=SIMP,
                     integrate=staticmethod(integ)))())
    flips = [float(np.sqrt(ells[i] * ells[i - 1])) for i in range(1, len(A))
             if A[i - 1] * A[i] < 0]

    edges = [-np.inf] + sorted(roots_m) + [np.inf]
    bands = []
    for j in range(len(edges) - 1):
        b1, b2 = edges[j], edges[j + 1]
        inb = (M > b1) & (M < b2)
        if inb.sum() < 10:
            continue
        th_band = th[inb]
        sgn = 1.0 if np.mean(th_band) > 0 else -1.0
        d_in = np.where(inb, absd, 0.0)
        d_out = np.where(inb, 0.0, absd)
        lo, hi = max(b1, -12.0), min(b2, 6.0)
        idx = np.linspace(np.searchsorted(M, lo) + 2, np.searchsorted(M, hi) - 2,
                          41).astype(int)
        recs = []
        for k in idx:
            Nw = N_shift(int(k))
            r_in, r_out = integ(d_in * Nw), integ(d_out * Nw)
            recs.append((float(M[k]), r_in, r_out))
        best = max(recs, key=lambda r: r[1] / r[2] if r[2] > 0 else np.inf)
        mid = min(recs, key=lambda r: abs(r[0] - 0.5 * (lo + hi)))

        def pack(rec):
            c, r_in, r_out = rec
            ell = exp(-c)
            Aval = float(np.interp(ell, ells, A))
            return dict(m=c, ell=ell, R_in=r_in, R_out=r_out,
                        ratio=(r_in / r_out) if r_out > 0 else None,
                        criterion_pass=bool(r_in > r_out), A=Aval,
                        A_sign_correct=bool(np.sign(Aval) == sgn))

        bands.append(dict(
            horizon_lo=float(exp(-b2)) if np.isfinite(b2) else None,
            horizon_hi=float(exp(-b1)) if np.isfinite(b1) else None,
            width_nats=float(b2 - b1) if np.isfinite(b1) and np.isfinite(b2) else None,
            theta_sign=int(sgn),
            theta_in_min=float(np.min(np.abs(th_band[(M[inb] > -12) & (M[inb] < 6)]))
                               if np.any((M[inb] > -12) & (M[inb] < 6))
                               else np.min(np.abs(th_band))),
            theta_in_max=float(np.max(np.abs(th_band))),
            Theta_out=float(np.max(np.abs(th[(~inb) & sel]))),
            centre_probe=pack(mid), best_probe=pack(best)))

    return dict(theta_roots_horizon=roots_h,
                sup_abs_theta=float(np.max(np.abs(th[sel]))),
                A_flips=flips, n_A_flips=len(flips), bands=bands)


for name, cfg in CFGS.items():
    OUT[name] = dict(config=cfg, **analyse(cfg))
    b = OUT[name]
    print(f"\n{name}: theta-roots {['%.2f' % x for x in b['theta_roots_horizon']]}  "
          f"A-flips {['%.2f' % x for x in b['A_flips']]}  sup|th|={b['sup_abs_theta']:.3f}")
    for bd in b["bands"]:
        cp, bp = bd["centre_probe"], bd["best_probe"]
        w = bd["width_nats"]
        print(f"   band h=({bd['horizon_lo'] and round(bd['horizon_lo'],2)},"
              f"{bd['horizon_hi'] and round(bd['horizon_hi'],2)}) "
              f"w={w and round(w,2)} sgn={bd['theta_sign']:+d} "
              f"|th|in=[{bd['theta_in_min']:.3f},{bd['theta_in_max']:.3f}] "
              f"Th_out={bd['Theta_out']:.3f} || mid ratio="
              f"{cp['ratio'] and round(cp['ratio'],3)} pass={cp['criterion_pass']} "
              f"Aok={cp['A_sign_correct']} || best ratio="
              f"{bp['ratio'] and round(bp['ratio'],3)} pass={bp['criterion_pass']} "
              f"Aok={bp['A_sign_correct']}")

with open(os.path.join(HERE, "attempt2_step2_results.json"), "w") as f:
    json.dump(OUT, f, indent=2, default=float)
