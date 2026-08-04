"""STAGE-1 SCOPING TEST of OP1 (attempt1 + attempt2) against REAL signed order flow.

=============================================================================
PRE-REGISTRATION -- this header was written and committed BEFORE the script was
run on real data.  The decision rule below is frozen.
=============================================================================

WHAT THE THEORY ACTUALLY PREDICTS (read off attempt1.md, not paraphrased)

  attempt1 sec 6 sign sequence, in increasing horizon:
      momentum (l < h1*) -> reversal (h1* < l < h2*) -> momentum -> reversal
  so the FIRST flip h1* is MOMENTUM -> REVERSAL (A > 0 below, A < 0 above).
  [The task brief called it "reversal-to-momentum"; that is h2*, which
   attempt1 Table (sec 6) shows depends on tau_c, kappa_f, tau_f -- behavioural
   parameters NOT measurable from order flow.  h1* is the only flip the theory
   derives from order-flow primitives alone, so h1* is what is tested here.]

  attempt1 eq. (4.1):   h1* = tau_m * sqrt((1-mu)/mu)
                        mu  = (c_b z + z^2)/(1 + 2 c_b z + z^2)
                        z   = (tau_G/tau_m)^beta,  c_b = cos(pi beta / 2)
                        beta = (1-gamma)/2                        [(F3) balance]
  attempt2 Theorem 6: this particular flip is UNCONDITIONALLY safe from the
  masking pathology (the fast layer has a single theta-crossing), so a failure
  here cannot be blamed on masking.  That is exactly why h1* is the right thing
  to test first.

  Note the formula is stiff in tau_G: over tau_G/tau_m in [2, 100] and
  beta ~ 0.25, h1*/tau_m only moves over ~[0.55, 0.91].  The theory's real
  content is therefore "the first flip sits just below the order-flow memory
  cutoff tau_m", which is a sharp, falsifiable claim.

PRIMITIVES AND HOW THEY ARE MEASURED
  q_t := (2*takerBuyBase_t - volume_t)/volume_t  in [-1,1]  (per-minute signed
         order-flow imbalance from Binance's genuine aggressor-side field)
  r_t := log(close_t) - log(close_{t-1}),  DEMEANED (drift would inject a
         spurious +mu^2 l^2 momentum term into A(l)).
  tau_m, gamma  : PRIMARY   = (F1) Matern fit to the Welch flow spectrum S_qq,
                              PLUS a white component (~88% of 1-minute flow
                              variance is uncorrelated, so bare (F1) is
                              misspecified by construction -- this choice is
                              made on that a-priori ground, before seeing any
                              flip horizon)
                  SECONDARY = truncated-power-law fit
                              C_q(k) = a k^-g e^{-k/tau_m} + c
                  The flow is diurnally deseasonalised first (minute-of-day
                  mean removed); returns are not.
                  If the estimators disagree by more than a factor of ~2 the
                  result is reported as a RANGE and the verdict is capped at
                  MARGINAL.
  tau_G, beta   : complex fit of (F2) to the empirical transfer function
                  T(w) = S_rq(w)/S_qq(w)
  Everything in MINUTES.

MEASURED FLIP
  A(l) = Cov(p_{t+l}-p_t, p_{t+2l}-p_{t+l}), the exact functional of attempt1
  Definition 1, by the direct overlapping product estimator on demeaned
  returns; cross-checked against the ACF route of attempt2.
  Uncertainty: 32 contiguous non-overlapping chunks (~45 days each), bootstrap
  over chunks.  "The flip" := a sign change of A(l) in increasing l.  ALL sign
  changes on the tested range are reported; no post-hoc selection.

FROZEN DECISION RULE
  Let d := |ln(h1*_measured / h1*_predicted)| in nats.
  GO       if the qualitative pattern is right (A > 0 below the flip, A < 0
           above it) AND d <= 1.0 (within a factor e ~ 2.7) for at least one
           of BTC/ETH and d <= 2.3 for both.
  MARGINAL if d <= 2.3 (same order of magnitude) for both but the factor-2.7
           bar is missed.
  NO-GO    if d > 2.3 for either symbol, or the sign pattern is inverted
           (reversal below / momentum above), or no flip exists.
  Both symbols are analysed; neither may be dropped after the fact.

KNOWN MODEL-MISSPECIFICATION RISK, DECLARED IN ADVANCE
  (F4) assumes the non-flow return component is WHITE, which is what makes A
  invariant to it (attempt1 P1 / attempt2 Cor 3.2).  Real 1-minute returns
  carry bid-ask bounce, which is MA(1), not white, and contributes genuine
  negative A at the shortest horizons.  This is a documented gap in the
  theory's fast layer, not a measurement error.  It is therefore reported as a
  diagnostic (residual-spectrum whiteness + the flip of the flow-driven
  component |T|^2 S_qq alone), and the PRIMARY number remains the total A(l).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

import core

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)

NPERSEG = 2 ** 17          # 131072 min = 91 d  -> lowest resolved horizon ~2e4 min
NBINS = 90
NCHUNK = 32
NBOOT = 2000
RNG = np.random.default_rng(20260804)

# horizon grid, minutes
LAGS = np.unique(np.round(np.logspace(0, np.log10(60000), 110)).astype(int))


# ---------------------------------------------------------------------------


def load(sym: str) -> dict:
    d = np.load(ROOT / "data" / "crypto_m1" / f"{sym}_1m.npz")
    t = d["open_ms"].astype(np.int64)
    close = d["close"].astype(np.float64)
    vol = d["volume"].astype(np.float64)
    tb = d["taker_buy"].astype(np.float64)

    # keep the longest contiguous 1-minute run (data has one 81-min outage)
    step = np.diff(t) // 60_000
    brk = np.flatnonzero(step != 1)
    edges = np.concatenate([[0], brk + 1, [t.size]])
    seg = int(np.argmax(np.diff(edges)))
    a, b = edges[seg], edges[seg + 1]
    close, vol, tb, t = close[a:b], vol[a:b], tb[a:b], t[a:b]

    r = np.diff(np.log(close))
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.where(vol > 0, (2.0 * tb - vol) / np.maximum(vol, 1e-300), 0.0)
    q = q[1:]                     # align with r: flow during the return bar
    r = r - r.mean()              # kill drift  (see header)
    tt = t[1:]

    # Diurnal deseasonalisation of the flow: crypto is 24/7 but taker
    # buy/sell imbalance has a deterministic minute-of-day profile (Asia vs US
    # hours).  Left in, it puts a 1440-min ripple and a constant pedestal into
    # C_q, both of which corrupt tau_m.  Returns are NOT deseasonalised: the
    # diurnal pattern there is in volatility, which does not enter A(l).
    mod = ((tt // 60_000) % 1440).astype(np.int64)
    prof = np.bincount(mod, weights=q, minlength=1440) / np.bincount(mod, minlength=1440)
    q_ds = q - prof[mod]

    return dict(t=tt, r=r, q=q_ds - q_ds.mean(), q_raw_ds=q - q.mean(),
                n=r.size, diurnal_amp=float(prof.std()),
                q_sign=np.sign(q_ds - np.median(q_ds)))


def A_direct(r: np.ndarray, lags: np.ndarray) -> np.ndarray:
    """A(l) = E[(p_{t+l}-p_t)(p_{t+2l}-p_{t+l})], overlapping, r already demeaned."""
    p = np.concatenate([[0.0], np.cumsum(r)])
    out = np.empty(lags.size)
    for k, ell in enumerate(lags):
        ell = int(ell)
        if 2 * ell >= p.size - 1:
            out[k] = np.nan
            continue
        a = p[ell:p.size - ell] - p[:p.size - 2 * ell]
        b = p[2 * ell:] - p[ell:p.size - ell]
        out[k] = float(np.mean(a * b))
    return out


def chunk_A(r: np.ndarray, lags: np.ndarray, nchunk: int) -> np.ndarray:
    """Per-chunk A(l); rows = chunks.  Chunks are contiguous and disjoint."""
    n = r.size // nchunk
    rows = []
    for c in range(nchunk):
        rc = r[c * n:(c + 1) * n]
        rc = rc - rc.mean()
        rows.append(A_direct(rc, lags))
    return np.array(rows)


def boot_flip(rows: np.ndarray, lags: np.ndarray, nboot: int,
              want: tuple[int, int] = (1, -1)) -> dict:
    """Bootstrap over chunks -> distribution of the flip horizon with the
    requested sign transition (default momentum -> reversal)."""
    nc = rows.shape[0]
    hits, all_flips = [], []
    for _ in range(nboot):
        idx = RNG.integers(0, nc, nc)
        A = np.nanmean(rows[idx], axis=0)
        ok = np.isfinite(A)
        fl = core.all_sign_changes(lags[ok], A[ok])
        all_flips.append(len(fl))
        m = [f[0] for f in fl if (f[1], f[2]) == want]
        if m:
            hits.append(m[0])
    hits = np.array(hits)
    return dict(
        frac_with_flip=float(hits.size / nboot),
        median=float(np.median(hits)) if hits.size else None,
        ci68=[float(np.quantile(hits, 0.16)), float(np.quantile(hits, 0.84))]
        if hits.size > 20 else None,
        ci95=[float(np.quantile(hits, 0.025)), float(np.quantile(hits, 0.975))]
        if hits.size > 20 else None,
        mean_nflips=float(np.mean(all_flips)))


def analyse(sym: str) -> dict:
    d = load(sym)
    r, q, n = d["r"], d["q"], d["n"]
    out: dict = dict(symbol=sym, n_minutes=int(n),
                     years=float(n / (60 * 24 * 365.25)),
                     r_std=float(r.std()), q_std=float(q.std()),
                     diurnal_amp=d["diurnal_amp"])

    # ---- spectra -----------------------------------------------------------
    sp = core.welch_spectra(r, q, nperseg=NPERSEG)
    wb, Tb, Sqb, Srb, Srqb, cnt = core.logbin(
        sp["w"], sp["T"], sp["S_qq"], sp["S_rr"], sp["S_rq"], nbins=NBINS)
    cohb = np.abs(Srqb) ** 2 / (Srb * Sqb)
    out["nseg"] = int(sp["nseg"])
    out["coherence_median"] = float(np.median(cohb))
    out["coherence_lowfreq"] = float(np.median(cohb[wb < 1e-3]))

    # ---- tau_m : PRIMARY spectral Matern fit -------------------------------
    # PRIMARY = with_floor: ~88% of 1-minute flow variance is uncorrelated
    # (rho_q(1) ~ 0.12), so a pure (F1) Matern with no white component is
    # misspecified by construction.  All four variants are reported.
    for wmax, tag in ((1.0, "wmax1"), (0.3, "wmax0.3")):
        out[f"fit_Sq_nofloor_{tag}"] = core.fit_flow_matern(wb, Sqb, w_max=wmax)
        out[f"fit_Sq_{tag}"] = core.fit_flow_matern(wb, Sqb, w_max=wmax,
                                                    with_floor=True)
    fq = out["fit_Sq_wmax1"]

    # ---- tau_m : SECONDARY time-domain ACF fit -----------------------------
    acq = core.acf_from_series(q, 60000)
    acq_raw = core.acf_from_series(d["q_raw_ds"], 60000)
    out["q_acf_rho1"] = float(acq[1] / acq[0])
    neg = np.flatnonzero(acq[1:] <= 0)
    out["q_acf_first_nonpositive_lag"] = int(neg[0] + 1) if neg.size else None
    out["q_acf_seasonality_1440_before_deseason"] = [
        float(acq_raw[k] / acq_raw[0]) for k in (720, 1440, 2160)]
    out["q_acf_seasonality_1440_after_deseason"] = [
        float(acq[k] / acq[0]) for k in (720, 1440, 2160)]
    for L in (2000, 10000, 40000):
        LL = L
        if out["q_acf_first_nonpositive_lag"] and LL >= out["q_acf_first_nonpositive_lag"]:
            LL = out["q_acf_first_nonpositive_lag"] - 1
        out[f"fit_qacf_L{L}"] = core.fit_flow_acf(acq, LL, with_floor=True)
        out[f"fit_qacf_nofloor_L{L}"] = core.fit_flow_acf(acq, LL)
    out["q_acf_sample"] = {str(k): float(acq[k] / acq[0])
                           for k in (1, 2, 5, 10, 30, 60, 120, 360, 720, 1440,
                                     2880, 5760, 11520, 23040, 46080)}
    # model-free power-law exponent over the clean decades 1..512 min
    kk = np.arange(1, 513)
    cc = acq[1:513] / acq[0]
    out["gamma_loglog_1_512"] = float(-np.polyfit(np.log(kk[cc > 0]),
                                                  np.log(cc[cc > 0]), 1)[0])

    # robustness: sign-only flow
    acs = core.acf_from_series(d["q_sign"], 40000)
    out["fit_qsign_acf"] = core.fit_flow_acf(acs, 20000, with_floor=True)

    # ---- tau_G, beta -------------------------------------------------------
    out["fit_T_wmax1"] = core.fit_transfer(wb, Tb, w_max=1.0)
    out["fit_T_wmax0.3"] = core.fit_transfer(wb, Tb, w_max=0.3)
    ft = out["fit_T_wmax1"]

    # (F3) diffusivity-balance check: is beta = (1-gamma)/2 in the data?
    out["F3_balance"] = dict(beta_measured=ft["beta"],
                             beta_implied_by_gamma=(1 - fq["gamma"]) / 2,
                             gamma_measured=fq["gamma"],
                             gamma_implied_by_beta=1 - 2 * ft["beta"])

    # ---- THEORY PREDICTION -------------------------------------------------
    pred = {}
    for tag, gam, tm in (("spectral", fq["gamma"], fq["tau_m"]),
                         ("acf", out["fit_qacf_L10000"]["gamma"],
                          out["fit_qacf_L10000"]["tau_m"])):
        pred[tag] = dict(
            gamma=gam, tau_m=tm, tau_G=ft["tau_G"],
            ordering="I (tau_m<tau_G)" if tm < ft["tau_G"] else "II (tau_G<tau_m)",
            h1_closed=core.h1_star_closed(gam, tm, ft["tau_G"]),
            h1_root=core.h1_star_exact_root(gam, tm, ft["tau_G"],
                                            (1 - gam) / 2),
            h1_root_measured_beta=core.h1_star_exact_root(gam, tm, ft["tau_G"],
                                                          ft["beta"]),
        )
    # sensitivity: tau_G off by x10 either way, tau_m off by x2 either way
    pred["sensitivity"] = {
        f"tauG_x{f}": core.h1_star_closed(fq["gamma"], fq["tau_m"], ft["tau_G"] * f)
        for f in (0.1, 0.5, 2.0, 10.0)}
    pred["sensitivity"].update({
        f"tauM_x{f}": core.h1_star_closed(fq["gamma"], fq["tau_m"] * f, ft["tau_G"])
        for f in (0.5, 2.0)})
    out["prediction"] = pred

    # ---- MEASURED A(l) -----------------------------------------------------
    A = A_direct(r, LAGS)
    ok = np.isfinite(A)
    # V(l) with the SAME overlapping convention as A(l), so rho = A/V is the
    # normalised predictability of attempt1 sec 7
    p = np.concatenate([[0.0], np.cumsum(r)])
    V = np.array([float(np.mean((p[int(l):] - p[:p.size - int(l)]) ** 2))
                  if 3 * l < n else np.nan for l in LAGS])
    out["A_full"] = {str(int(l)): float(a) for l, a in zip(LAGS[ok], A[ok])}
    out["rho_full"] = {str(int(l)): float(a / v) if np.isfinite(v) and v > 0 else None
                       for l, a, v in zip(LAGS[ok], A[ok], V[ok])}
    out["A_flips_full"] = [list(x) for x in core.all_sign_changes(LAGS[ok], A[ok])]

    # cross-check via the ACF route (attempt2 machinery)
    maxlag = int(2 * LAGS[LAGS <= 20000][-1])
    acr = core.acf_from_series(r, maxlag)
    lg = LAGS[LAGS <= 20000]
    A_acf = core.A_from_acf(acr, lg)
    out["A_flips_acf_route"] = [list(x) for x in core.all_sign_changes(lg, A_acf)]
    out["A_route_max_rel_diff"] = float(np.max(
        np.abs(A_acf - A[:lg.size]) / np.maximum(np.abs(A[:lg.size]), 1e-30)))

    # ---- uncertainty -------------------------------------------------------
    # Two chunkings: many short chunks (tight CIs, short horizons) and few long
    # chunks (loose CIs, long horizons).  Both reported; neither selected after
    # the fact.
    for nch in (NCHUNK, 8):
        lag_c = LAGS[LAGS <= (n // nch) // 20]
        rows = chunk_A(r, lag_c, nch)
        Am = np.nanmean(rows, axis=0)
        Ase = np.nanstd(rows, axis=0, ddof=1) / np.sqrt(nch)
        out[f"chunk{nch}"] = dict(
            nchunk=nch, chunk_minutes=int(n // nch), max_lag=int(lag_c[-1]),
            lags=[int(x) for x in lag_c],
            A_mean=[float(x) for x in Am],
            t_stat=[float(m / s) if s > 0 else None for m, s in zip(Am, Ase)],
            frac_chunks_positive=[float(np.mean(rows[:, j] > 0))
                                  for j in range(lag_c.size)],
            flips=[list(x) for x in core.all_sign_changes(lag_c, Am)],
            boot_mom_to_rev=boot_flip(rows, lag_c, NBOOT, want=(1, -1)),
            boot_rev_to_mom=boot_flip(rows, lag_c, NBOOT, want=(-1, 1)))

    # ---- diagnostics: is the non-flow residual white? ----------------------
    S_flow = np.abs(sp["T"]) ** 2 * sp["S_qq"]
    S_res = np.maximum(sp["S_rr"] - S_flow, 0.0)
    # capped at NPERSEG/16: Welch resolves nothing below w = 2*pi/NPERSEG and
    # the unresolved band would enter A(l) as an uncontrolled c*l^2 term
    lg2 = LAGS[LAGS <= NPERSEG // 16]
    acf_flow = core.acf_from_uniform_spectrum(S_flow, NPERSEG, 2 * int(lg2[-1]))
    acf_res = core.acf_from_uniform_spectrum(S_res, NPERSEG, 2 * int(lg2[-1]))
    A_flow = core.A_from_acf(acf_flow, lg2)
    A_res = core.A_from_acf(acf_res, lg2)
    _, Sresb, _ = core.logbin(sp["w"], S_res, nbins=NBINS)
    out["residual"] = dict(
        flat_ratio_hi_over_lo=float(np.median(Sresb[-15:]) / np.median(Sresb[:15])),
        var_share_flow=float(np.trapz(S_flow, sp["w"]) / np.trapz(sp["S_rr"], sp["w"])),
        A_flow_flips=[list(x) for x in core.all_sign_changes(lg2, A_flow)],
        A_res_flips=[list(x) for x in core.all_sign_changes(lg2, A_res)],
        r_acf_lag1=float(acr[1] / acr[0]),
        r_acf_lag2=float(acr[2] / acr[0]),
        r_acf_lag3=float(acr[3] / acr[0]))

    # attempt2 Theorem 4 band-share at the predicted flip, on the FITTED model
    wg = np.logspace(-7, np.log10(np.pi), 6000)
    Smod = np.abs(core.T_impact(wg, ft["G_inf"], ft["tau_G"], ft["beta"])) ** 2 * \
        core.S_flow_matern(wg, fq["c_u"], fq["gamma"], fq["tau_m"])
    h1 = pred["spectral"]["h1_closed"]
    out["band_share_model_at_h1"] = core.band_share(
        h1, wg, Smod, 1.0 / fq["tau_m"], np.pi)
    return out


def main() -> None:
    syms = sys.argv[1].split(",") if len(sys.argv) > 1 else ["BTCUSDT", "ETHUSDT"]
    res = {}
    for s in syms:
        print(f"=== {s} ===", flush=True)
        res[s] = analyse(s)
        print(json.dumps({k: v for k, v in res[s].items()
                          if k not in ("A_full", "rho_full", "chunk32",
                                       "chunk8")}, indent=2), flush=True)
    (OUT / "real_results.json").write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
