"""Convention + correctness tests for core.py, run before touching real data.

The point of (T3) in particular: the whole test hinges on reading tau_G and
beta off an *empirical* transfer function, so the sign/phase convention has to
be verified against a synthetic series built in the TIME domain from a known
causal impact kernel -- not assumed.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from scipy import integrate, special

import core

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(20260804)
res: dict = {}


# ---- T1: kernel constants against attempt2 Lemma 2 -------------------------
val, _ = integrate.quad(lambda y: core.kernel_N(np.array([y]))[0], -40, 40,
                        limit=800)
yy = np.linspace(-12, 12, 400001)
nu = np.pi * core.kernel_N(yy) * np.exp(np.abs(yy))
res["T1_kernel"] = dict(
    integral=float(val), ln2=float(np.log(2)),
    nu_min=float(nu.min()), nu_min_at=float(yy[nu.argmin()]),
    nu_max=float(nu.max()), nu_max_at=float(yy[nu.argmax()]),
    nu_at_0=float(np.pi * core.kernel_N(np.array([0.0]))[0]),
    reference=dict(nu_min=0.60818, nu_min_at=1.4964, nu_max=1.81796,
                   nu_max_at=0.78176, nu_at_0=0.82191))

# ---- T2: A(l) identity -- ACF route vs direct product estimator ------------
n = 400_000
# an MA(2)+AR(1) return series with genuinely non-trivial short-lag structure
e = rng.standard_normal(n + 10)
x = e[2:n + 2] + 0.3 * e[1:n + 1] - 0.5 * e[0:n]
acf = core.acf_from_series(x, 4000)
lags = np.array([1, 2, 5, 13, 40, 137, 500, 1500])
A_acf = core.A_from_acf(acf, lags)
A_dir = []
xd = x - x.mean()
cs = np.concatenate([[0.0], np.cumsum(xd)])
for ell in lags:
    p = cs
    a = p[ell:len(p) - ell] - p[0:len(p) - 2 * ell]
    b = p[2 * ell:] - p[ell:len(p) - ell]
    A_dir.append(float(np.mean(a * b)))
A_dir = np.array(A_dir)
res["T2_A_identity"] = dict(
    lags=lags.tolist(), A_from_acf=A_acf.tolist(), A_direct=A_dir.tolist(),
    max_rel_err=float(np.max(np.abs(A_acf - A_dir) / np.abs(A_dir))))

# ---- T3: transfer-function convention, TIME-domain synthesis --------------
# ground truth: G(t) = G_inf + g t^{-beta}/Gamma(1-beta), g = G_inf tau_G^beta
G_INF, TAU_G, BETA = 1.0, 50.0, 0.30
KMAX = 20000
g = G_INF * TAU_G ** BETA
k = np.arange(KMAX + 1, dtype=float)
G = np.empty_like(k)
G[0] = G_INF + g / special.gamma(1 - BETA)          # t=0 regularised at t=1
G[1:] = G_INF + g * k[1:] ** (-BETA) / special.gamma(1 - BETA)
h = np.concatenate([[G[0]], np.diff(G)])            # r_t = sum_k h_k q_{t-k}

# long-memory flow with a Matern spectrum (gamma=0.4, tau_m=300 min)
N = 2 ** 21
wfull = 2 * np.pi * np.fft.rfftfreq(N)
Sq = core.S_flow_matern(np.maximum(wfull, 1e-9), 1.0, 0.4, 300.0)
z = (rng.standard_normal(Sq.size) + 1j * rng.standard_normal(Sq.size)) / np.sqrt(2)
q = np.fft.irfft(z * np.sqrt(Sq), N) * np.sqrt(N)
r = np.convolve(q, h)[:N]
r += 0.5 * r.std() * rng.standard_normal(N)          # independent news noise
q, r = q[KMAX:], r[KMAX:]                            # drop filter warm-up

sp = core.welch_spectra(r, q, nperseg=2 ** 17)
wb, Tb, Sqb, cnt = core.logbin(sp["w"], sp["T"], sp["S_qq"], nbins=90)
ft = core.fit_transfer(wb, Tb, w_max=1.0)
fq = core.fit_flow_matern(wb, Sqb, w_max=1.0)
res["T3_transfer_recovery"] = dict(
    truth=dict(G_inf=G_INF, tau_G=TAU_G, beta=BETA, gamma=0.4, tau_m=300.0),
    fitted_T=ft, fitted_Sq=fq,
    im_T_positive_frac=float(np.mean(Tb.imag > 0)))

# ---- T4: model-spectrum route to A vs positive-kernel route ---------------
wg = np.logspace(-7, np.log10(np.pi), 6000)
Smod = np.abs(core.T_impact(wg, 1.0, 50.0, 0.3)) ** 2 * \
    core.S_flow_matern(wg, 1.0, 0.4, 300.0)
lags2 = np.array([2, 5, 20, 80, 300, 1200])
acfm = core.acf_from_spectrum(Smod, wg, 2 * int(lags2[-1]))
A_disc = core.A_from_acf(acfm, lags2)
A_pk = np.array([core.A_positive_kernel(float(l), wg, Smod) for l in lags2])
res["T4_A_routes"] = dict(
    lags=lags2.tolist(), A_discrete_acf=A_disc.tolist(),
    A_positive_kernel=A_pk.tolist(),
    sign_agreement=int(np.sum(np.sign(A_disc) == np.sign(A_pk))),
    ratio=(A_disc / A_pk).tolist())

# theory's own first-flip prediction on this synthetic ground truth
res["T4_h1"] = dict(
    closed_form_4_1=core.h1_star_closed(0.4, 300.0, 50.0),
    exact_theta_root=core.h1_star_exact_root(0.4, 300.0, 50.0, 0.3),
    A_flips=[list(x) for x in core.all_sign_changes(
        np.unique(np.round(np.logspace(0, 4.2, 90)).astype(int)),
        core.A_from_acf(core.acf_from_spectrum(Smod, wg, 2 * 15850),
                        np.unique(np.round(np.logspace(0, 4.2, 90)).astype(int))))])

(OUT / "test_core_results.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
