"""Steps 2 and 3 of the low-cap order-flow scoping gate.

STEP 2 (the load-bearing premise).  Reproduce, symbol by symbol and with the
SAME estimator the BTC/ETH run used, the coherence decomposition of return
variance against signed taker flow:

    T(w)      = S_rq(w) / S_qq(w)                       (Wiener transfer fn)
    S_flow(w) = |T|^2 S_qq = |S_rq|^2 / S_qq = coh(w) S_rr(w)
    S_res(w)  = S_rr - S_flow
    flow share = int S_flow dw / int S_rr dw            (= var_share_flow in
                 applications/horizon_orderflow/measure_real.py)

The hypothesis under test says a thinner, less algorithmic market should have a
MATERIALLY HIGHER flow share than BTC/ETH.  Welch coherence is upward biased by
~1/nseg per bin, so the debiased share is reported alongside; every symbol is
run with identical n, nperseg and preprocessing so the bias is common.

STEP 3 (only for symbols that pass step 2).  A(l) of the flow-driven component
alone, exactly as in the prior branch (acf_from_uniform_spectrum -> A_from_acf),
its momentum->reversal flip, and the economic size of the band expressed the
same way the prior branch's own verification did:

    edge_bp(l) = 1e4 * |A(l)| / sqrt(V_total(l))

i.e. the gross expected move per round trip of a sign-of-past-return rule
(E[sign(X)Y] = sqrt(2/pi) Cov(X,Y)/sd(X); the sqrt(2/pi) is dropped, matching
the prior branch, so this is the OPTIMISTIC reading).  V_total is used in the
denominator, not V_flow: only the flow-driven part of the covariance is
predictable, but a trader must still cross the full return variance.

Usage: python flowshare.py SYM [SYM ...]
Output: results/flowshare.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "applications" / "horizon_orderflow"))
import core  # noqa: E402  (the prior branch's validated machinery, unmodified)

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(parents=True, exist_ok=True)
DATA = ROOT / "data" / "crypto_lowcap"

NPERSEG_MAIN = 2 ** 17     # 91 d, matches the BTC/ETH run
NPERSEG_ALT = 2 ** 12      # 2.8 d, the prior branch's robustness setting
NBINS = 90
NCHUNK = 12
LAGS = np.unique(np.round(np.logspace(0, np.log10(20000), 90)).astype(int))


def load(sym: str) -> dict:
    """Grid-filled 1-minute series.

    Binance omits klines for minutes with no trades.  For thin symbols that is
    a real property of the market, not a data defect, so the minute grid is
    completed with r = 0, q = 0 (price unchanged, no flow) instead of splicing
    the gaps out -- splicing would corrupt every horizon-indexed quantity.
    """
    d = np.load(DATA / f"{sym}_1m.npz")
    t = d["open_ms"].astype(np.int64)
    close = d["close"].astype(np.float64)
    vol = d["volume"].astype(np.float64)
    tb = d["taker_buy"].astype(np.float64)

    t0, t1 = t[0], t[-1]
    n = int((t1 - t0) // 60_000) + 1
    idx = ((t - t0) // 60_000).astype(np.int64)
    c = np.full(n, np.nan)
    v = np.zeros(n)
    b = np.zeros(n)
    c[idx], v[idx], b[idx] = close, vol, tb
    have = ~np.isnan(c)
    filled = int((~have).sum())
    if filled:
        # step fill: carry the last observed close forward (r = 0 on empty
        # minutes).  have[0] is True by construction, so the index is valid.
        c = c[np.maximum.accumulate(np.where(have, np.arange(n), 0))]

    r = np.diff(np.log(c))
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.where(v > 0, (2.0 * b - v) / np.maximum(v, 1e-300), 0.0)
    q = q[1:]
    r = r - r.mean()
    tt = t0 + 60_000 * np.arange(1, n)

    mod = ((tt // 60_000) % 1440).astype(np.int64)
    cnt = np.bincount(mod, minlength=1440)
    prof = np.bincount(mod, weights=q, minlength=1440) / np.maximum(cnt, 1)
    q_ds = q - prof[mod]

    # Robustness variants of the flow series.  The [-1,1] imbalance ratio is
    # what the BTC/ETH run used and is the primary; raw signed base volume is
    # the obvious alternative (coherence is scale-invariant, so no further
    # normalisation is needed) and answers the objection that dividing by a
    # small, wildly varying per-minute volume injects extra noise into q for
    # thin symbols -- which would bias their flow share DOWN.
    qraw = (2.0 * b - v)[1:]
    qraw_ds = qraw - (np.bincount(mod, weights=qraw, minlength=1440)
                      / np.maximum(cnt, 1))[mod]
    qsgn = np.sign(q_ds - np.median(q_ds))

    return dict(r=r, q=q_ds - q_ds.mean(), n=r.size,
                q_raw=qraw_ds - qraw_ds.mean(),
                q_sign=qsgn - qsgn.mean(),
                empty_minute_frac=filled / n,
                zero_vol_frac=float(np.mean(v[1:] <= 0)),
                r_std=float(r.std()), q_std=float(q.std()),
                corr_rq=float(np.corrcoef(r, q_ds)[0, 1]),
                corr_rq_raw=float(np.corrcoef(r, qraw_ds)[0, 1]),
                corr_rq_lag1=float(np.corrcoef(r[1:], q_ds[:-1])[0, 1]),
                diurnal_amp=float(prof.std()))


def flow_decomposition(r, q, nperseg) -> dict:
    sp = core.welch_spectra(r, q, nperseg)
    w, S_rr, S_qq, S_rq = sp["w"], sp["S_rr"], sp["S_qq"], sp["S_rq"]
    nseg = sp["nseg"]
    S_flow = np.abs(S_rq) ** 2 / S_qq
    # bias-corrected cross spectrum: E|S_rq|^2 = |S_rq_true|^2 + S_rr S_qq/nseg
    S_flow_db = np.maximum(np.abs(S_rq) ** 2 - S_rr * S_qq / nseg, 0.0) / S_qq
    tot = np.trapz(S_rr, w)

    def share(mask=None):
        if mask is None:
            return float(np.trapz(S_flow, w) / tot), float(np.trapz(S_flow_db, w) / tot)
        num = np.trapz(np.where(mask, S_flow, 0.0), w)
        numd = np.trapz(np.where(mask, S_flow_db, 0.0), w)
        den = np.trapz(np.where(mask, S_rr, 0.0), w)
        return float(num / den), float(numd / den)

    hi = w >= 2 * np.pi / 10.0        # periods < 10 min
    mid = (w >= 2 * np.pi / 120.0) & (w < 2 * np.pi / 10.0)
    lo = w < 2 * np.pi / 120.0
    s_all, s_all_db = share()
    s_hi, s_hi_db = share(hi)
    s_mid, s_mid_db = share(mid)
    s_lo, s_lo_db = share(lo)
    return dict(nseg=nseg, nperseg=nperseg,
                flow_share=s_all, flow_share_debiased=s_all_db,
                flow_share_hi=s_hi, flow_share_hi_debiased=s_hi_db,
                flow_share_mid=s_mid, flow_share_mid_debiased=s_mid_db,
                flow_share_lo=s_lo, flow_share_lo_debiased=s_lo_db,
                coh_median=float(np.median(sp["coh"])),
                coh_median_debiased=float(np.median(
                    np.maximum(sp["coh"] - 1.0 / nseg, 0.0) / (1.0 - 1.0 / nseg))),
                _sp=sp, _S_flow=S_flow, _S_flow_db=S_flow_db)


def band_test(r, q, nperseg, S_key="_S_flow") -> dict:
    """A(l) of the flow-driven component + the total-variance economics."""
    dec = flow_decomposition(r, q, nperseg)
    S_flow = dec[S_key]
    lags = LAGS[LAGS <= nperseg // 16]
    acf_flow = core.acf_from_uniform_spectrum(S_flow, nperseg, 2 * int(lags[-1]))
    A_flow = core.A_from_acf(acf_flow, lags)
    acf_r = core.acf_from_series(r, 2 * int(lags[-1]) + 2)
    V_tot = core.V_from_acf(acf_r, lags)
    A_tot = core.A_from_acf(acf_r, lags)
    edge = 1e4 * np.abs(A_flow) / np.sqrt(V_tot)
    return dict(nperseg=nperseg, nseg=dec["nseg"],
                lags=[int(x) for x in lags],
                A_flow=[float(x) for x in A_flow],
                A_total=[float(x) for x in A_tot],
                V_total=[float(x) for x in V_tot],
                edge_total_bp=[float(x) for x in
                               1e4 * np.abs(A_tot) / np.sqrt(V_tot)],
                rho_flow_over_total=[float(a / v) for a, v in zip(A_flow, V_tot)],
                edge_bp=[float(x) for x in edge],
                flow_flips=[list(x) for x in core.all_sign_changes(lags, A_flow)],
                total_flips=[list(x) for x in core.all_sign_changes(lags, A_tot)],
                peak_edge_bp_in_momentum_band=float(
                    max([e for e, a in zip(edge, A_flow) if a > 0], default=0.0)))


def chunk_sign(r, q, nperseg, nchunk=NCHUNK) -> dict:
    """Sign stability of A_flow at the shortest horizons across disjoint chunks."""
    n = r.size // nchunk
    lags = np.array([2, 3, 5, 8, 13, 21])
    rows = []
    for c in range(nchunk):
        rc, qc = r[c * n:(c + 1) * n], q[c * n:(c + 1) * n]
        if rc.size < nperseg:
            continue
        sp = core.welch_spectra(rc - rc.mean(), qc - qc.mean(), nperseg)
        S = np.abs(sp["S_rq"]) ** 2 / sp["S_qq"]
        acf = core.acf_from_uniform_spectrum(S, nperseg, 2 * int(lags[-1]))
        rows.append(core.A_from_acf(acf, lags))
    R = np.array(rows)
    mu, sd = R.mean(0), R.std(0, ddof=1)
    return dict(lags=[int(x) for x in lags], nchunk=int(R.shape[0]),
                mean=[float(x) for x in mu],
                t=[float(m / (s / np.sqrt(R.shape[0]))) for m, s in zip(mu, sd)],
                frac_pos=[float(x) for x in (R > 0).mean(0)])


def main(syms: list[str]) -> None:
    res = {}
    for s in syms:
        p = DATA / f"{s}_1m.npz"
        if not p.exists():
            print(f"{s}: no data, skipped")
            continue
        d = load(s)
        o = dict(symbol=s, n_minutes=int(d["n"]),
                 years=float(d["n"] / (365.25 * 1440)),
                 empty_minute_frac=d["empty_minute_frac"],
                 zero_vol_frac=d["zero_vol_frac"],
                 r_std=d["r_std"], q_std=d["q_std"],
                 corr_rq=d["corr_rq"], corr_rq_raw=d["corr_rq_raw"],
                 corr_rq_lag1=d["corr_rq_lag1"],
                 diurnal_amp=d["diurnal_amp"])
        for tag, np_ in (("main", NPERSEG_MAIN), ("alt", NPERSEG_ALT)):
            dec = flow_decomposition(d["r"], d["q"], np_)
            o[f"dec_{tag}"] = {k: v for k, v in dec.items() if not k.startswith("_")}
        for tag, key in (("raw", "q_raw"), ("sign", "q_sign")):
            dec = flow_decomposition(d["r"], d[key], NPERSEG_ALT)
            o[f"dec_alt_q{tag}"] = {k: v for k, v in dec.items()
                                    if not k.startswith("_")}
        o["band_main"] = band_test(d["r"], d["q"], NPERSEG_MAIN)
        o["band_alt"] = band_test(d["r"], d["q"], NPERSEG_ALT)
        o["band_alt_debiased"] = band_test(d["r"], d["q"], NPERSEG_ALT,
                                           S_key="_S_flow_db")
        o["chunk_alt"] = chunk_sign(d["r"], d["q"], NPERSEG_ALT)
        # stability of the gate quantity: flow share per half-year sub-period
        nsub = 4
        m = d["n"] // nsub
        o["share_subperiods"] = [
            flow_decomposition(d["r"][i * m:(i + 1) * m] - d["r"][i * m:(i + 1) * m].mean(),
                               d["q"][i * m:(i + 1) * m] - d["q"][i * m:(i + 1) * m].mean(),
                               NPERSEG_ALT)["flow_share_debiased"]
            for i in range(nsub)]
        res[s] = o
        dm, da = o["dec_main"], o["dec_alt"]
        print(f"{s:<12} yrs={o['years']:.2f} empty={o['empty_minute_frac']:.3f} "
              f"share(2^17)={dm['flow_share']:.3f}/{dm['flow_share_debiased']:.3f} "
              f"share(2^12)={da['flow_share']:.3f}/{da['flow_share_debiased']:.3f} "
              f"qraw={o['dec_alt_qraw']['flow_share_debiased']:.3f} "
              f"qsign={o['dec_alt_qsign']['flow_share_debiased']:.3f} "
              f"corr_rq={o['corr_rq']:.3f}/{o['corr_rq_raw']:.3f} "
              f"flowflips={o['band_alt']['flow_flips']}")
    old = {}
    p = OUT / "flowshare.json"
    if p.exists():
        old = json.load(open(p))
    old.update(res)
    json.dump(old, open(p, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
