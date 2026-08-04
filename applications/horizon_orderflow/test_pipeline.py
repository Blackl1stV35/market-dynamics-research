"""End-to-end validation of the measurement pipeline on SYNTHETIC data where
attempt1's fast-layer model holds exactly.

Guard against the obvious failure mode: if the pipeline cannot recover the
first flip horizon on data generated *by the theory itself*, then any mismatch
on real BTC/ETH is a pipeline artifact and proves nothing.  Four routes to the
flip horizon are compared:

  C (truth)          exact model spectrum |T|^2 S_u with the true parameters
  A (parametric)     spectrum rebuilt from the FITTED (gamma,tau_m,G,tau_G,beta)
  B (nonparametric)  |That|^2 Shat_qq straight off the Welch estimates
  D (direct)         sample A(l) of the simulated return series itself

Also checks the exact additive decomposition
    A_data(l) = A_flow(l) + A_residual(l),
which holds because A is linear in the spectrum and S_rr = |T|^2 S_qq + S_res.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from scipy import signal, special

import core

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(11)

G_INF, TAU_G, BETA = 1.0, 50.0, 0.30
GAMMA, TAU_M = 0.4, 300.0
KMAX = 20000
NPERSEG = 2 ** 17
LAGS = np.unique(np.round(np.logspace(0, np.log10(20000), 110)).astype(int))
WGRID = np.logspace(-7, np.log10(np.pi), 8000)

# ---- simulate -------------------------------------------------------------
g = G_INF * TAU_G ** BETA
k = np.arange(KMAX + 1, dtype=float)
G = np.empty_like(k)
G[0] = G_INF + g / special.gamma(1 - BETA)
G[1:] = G_INF + g * k[1:] ** (-BETA) / special.gamma(1 - BETA)
h = np.concatenate([[G[0]], np.diff(G)])

N = 2 ** 22
wfull = np.maximum(2 * np.pi * np.fft.rfftfreq(N), 1e-9)
Sq = core.S_flow_matern(wfull, 1.0, GAMMA, TAU_M)
z = (rng.standard_normal(Sq.size) + 1j * rng.standard_normal(Sq.size)) / np.sqrt(2)
q = np.fft.irfft(z * np.sqrt(Sq), N) * np.sqrt(N)
r = signal.fftconvolve(q, h)[:N]   # 20001-tap kernel: direct convolve is ~1e11 ops
r = r + 0.7 * r.std() * rng.standard_normal(N)   # white-in-returns news noise
q, r = q[KMAX:], r[KMAX:]

# ---- C: truth -------------------------------------------------------------
S_true = np.abs(core.T_impact(WGRID, G_INF, TAU_G, BETA)) ** 2 * \
    core.S_flow_matern(WGRID, 1.0, GAMMA, TAU_M)
acf_true = core.acf_from_spectrum(S_true, WGRID, 2 * int(LAGS[-1]))
A_true = core.A_from_acf(acf_true, LAGS)

# ---- fit ------------------------------------------------------------------
sp = core.welch_spectra(r, q, nperseg=NPERSEG)
wb, Tb, Sqb, Srb, Srq, cnt = core.logbin(sp["w"], sp["T"], sp["S_qq"],
                                         sp["S_rr"], sp["S_rq"], nbins=100)
fq = core.fit_flow_matern(wb, Sqb, w_max=1.0)
ft = core.fit_transfer(wb, Tb, w_max=1.0)

# ---- A: parametric --------------------------------------------------------
S_par = np.abs(core.T_impact(WGRID, ft["G_inf"], ft["tau_G"], ft["beta"])) ** 2 * \
    core.S_flow_matern(WGRID, fq["c_u"], fq["gamma"], fq["tau_m"])
A_par = core.A_from_acf(core.acf_from_spectrum(S_par, WGRID, 2 * int(LAGS[-1])), LAGS)

# ---- B: nonparametric (only where Welch has support) ----------------------
# Capped at NPERSEG/16: below w = 2*pi/NPERSEG the Welch estimate carries no
# information, and the unresolved band contributes ~c*l^2 to A(l).
w_np = sp["w"]
S_np = np.abs(sp["T"]) ** 2 * sp["S_qq"]
lag_np = LAGS[LAGS <= NPERSEG // 16]
A_np = core.A_from_acf(
    core.acf_from_uniform_spectrum(S_np, NPERSEG, 2 * int(lag_np[-1])), lag_np)

# ---- D: direct sample A(l) of the simulated returns -----------------------
acf_r = core.acf_from_series(r, 2 * int(LAGS[-1]))
A_dir = core.A_from_acf(acf_r, LAGS)

# ---- decomposition check: A_data = A_flow + A_resid -----------------------
S_res = np.maximum(sp["S_rr"] - np.abs(sp["T"]) ** 2 * sp["S_qq"], 0.0)
ML = 2 * int(lag_np[-1])
A_flow_np = core.A_from_acf(
    core.acf_from_uniform_spectrum(S_np, NPERSEG, ML), lag_np)
A_res_np = core.A_from_acf(
    core.acf_from_uniform_spectrum(S_res, NPERSEG, ML), lag_np)
A_tot_np = core.A_from_acf(
    core.acf_from_uniform_spectrum(sp["S_rr"], NPERSEG, ML), lag_np)

res = dict(
    truth=dict(G_inf=G_INF, tau_G=TAU_G, beta=BETA, gamma=GAMMA, tau_m=TAU_M),
    fitted_Sq=fq, fitted_T=ft,
    flip_C_truth=core.all_sign_changes(LAGS, A_true),
    flip_A_parametric=core.all_sign_changes(LAGS, A_par),
    flip_B_nonparametric=core.all_sign_changes(lag_np, A_np),
    flip_D_direct=core.all_sign_changes(LAGS, A_dir),
    h1_closed_true=core.h1_star_closed(GAMMA, TAU_M, TAU_G),
    h1_closed_fitted=core.h1_star_closed(fq["gamma"], fq["tau_m"], ft["tau_G"]),
    h1_root_true=core.h1_star_exact_root(GAMMA, TAU_M, TAU_G, BETA),
    h1_root_fitted=core.h1_star_exact_root(fq["gamma"], fq["tau_m"],
                                           ft["tau_G"], ft["beta"]),
    decomposition_max_rel_err=float(
        np.max(np.abs(A_tot_np - A_flow_np - A_res_np) /
               np.maximum(np.abs(A_tot_np), 1e-30))),
    band_share_at_flip=None,
)
fl = res["flip_C_truth"]
if fl:
    lc = fl[0][0]
    res["band_share_at_flip"] = dict(
        probe=lc,
        R_in_over_R_out_highfreq_band=core.band_share(lc, WGRID, S_true,
                                                      1.0 / TAU_M, np.pi))

(OUT / "test_pipeline_results.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
