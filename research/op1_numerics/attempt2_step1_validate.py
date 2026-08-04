# Step 1: validate the positive-kernel representation (Theorem 1) and measure the
# kernel constants used in the quantitative masking criterion.
#
# Checks:
#   V1  int N(y) dy = ln 2
#   V2  theta * int e^{-theta y} N(y) dy = (2^{1+th}-2) C_{1+th} / pi   (Lemma 1 recovered)
#   V3  A(l) via Theorem 1  ==  A(l) by direct oscillatory quadrature, for the
#       attempt-1 model spectra (T3, T4A, T4B configs), several horizons
#   V4  nu(y) = pi N(y) e^{|y|}: sup / inf (constants nu_+ / nu_- of the bounds)

import json, os
import numpy as np
from math import pi, log

from attempt2_kernel import (N_kernel, nu, A_powerlaw_closed, A_via_kernel,
                             A_direct_quad, make_model, LogGrid)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}

# ---------------------------------------------------------------- V1
yy = np.linspace(-60, 60, 4_000_001)
mass = np.trapz(N_kernel(yy), yy)
OUT["V1_mass"] = dict(numeric=float(mass), exact=float(np.log(2)),
                      rel_err=float(abs(mass - np.log(2)) / np.log(2)))

# ---------------------------------------------------------------- V2
v2 = {}
for th in [-0.8, -0.6, -0.4, -0.2, -0.05, 0.05, 0.2, 0.4, 0.6, 0.8]:
    # int e^{-th y} N(y) dy  (converges for |th|<1)
    yv = np.linspace(-80, 80, 8_000_001)
    integ = np.trapz(np.exp(-th * yv) * N_kernel(yv), yv)
    lhs = th * integ                       # = A(1) for S = w^{-th}
    rhs = A_powerlaw_closed(th, ell=1.0)   # attempt-1 Lemma 1
    v2[f"theta={th:+.2f}"] = dict(kernel_rep=float(lhs), lemma1=float(rhs),
                                  rel_err=float(abs(lhs - rhs) / abs(rhs)))
OUT["V2_powerlaw"] = v2

# ---------------------------------------------------------------- V4
ys = np.linspace(-30, 30, 3_000_001)
nv = nu(ys)
i_min, i_max = int(np.argmin(nv)), int(np.argmax(nv))
OUT["V4_nu"] = dict(nu_min=float(nv[i_min]), y_at_min=float(ys[i_min]),
                    nu_max=float(nv[i_max]), y_at_max=float(ys[i_max]),
                    nu_at_0=float(nu(np.array([0.0]))[0]))

# ---------------------------------------------------------------- V3
CFGS = {
    "T3_fast_orderI": dict(kf=0.0, kv=0.0, tau_m=5.0, tau_G=50.0, variant="A"),
    "T4A_masking":    dict(tau_m=5.0, tau_G=50.0, kf=0.5, tau_f=125.0, kv=1.0,
                           tau_v=1250.0, variant="A"),
    "T4B_visible":    dict(tau_m=5.0, tau_G=15.0, tau_c=60.0, kf=0.5, tau_f=125.0,
                           kv=1.0, tau_v=1250.0, variant="B"),
}
ells_chk = np.array([0.5, 2.0, 5.0, 20.0, 100.0, 400.0, 2000.0])
grid = LogGrid(-46.0, 46.0, 2 ** 17 + 1)
v3 = {}
for name, cfg in CFGS.items():
    S = make_model(**cfg)["S_r"]
    a_ker = A_via_kernel(S, ells_chk, grid=grid)
    a_dir = A_direct_quad(S, ells_chk, S_far=float(S(np.array([1e6]))[0]))
    v3[name] = dict(
        ells=[float(x) for x in ells_chk],
        A_kernel_rep=[float(x) for x in a_ker],
        A_direct_quad=[float(x) for x in a_dir],
        rel_err=[float(abs(a - b) / max(abs(a), abs(b))) for a, b in zip(a_ker, a_dir)],
        sign_agree=[bool(np.sign(a) == np.sign(b)) for a, b in zip(a_ker, a_dir)],
    )
OUT["V3_representation_vs_direct"] = v3

with open(os.path.join(HERE, "attempt2_step1_results.json"), "w") as f:
    json.dump(OUT, f, indent=2)
print(json.dumps(OUT, indent=2))
