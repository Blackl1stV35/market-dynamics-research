"""
Real-data pass: every pre-registered per-anchor quantity on the 6-pair panel,
held-out sample only (the last 60 %, from 2023-03-27).

NO PnL of any kind is computed anywhere in this file.  The rate arm (predictions
(v) and (vi)) was declared NOT RUN in the pre-registration, section 3.6, on
screening evidence.

Outputs
  results/rp_real_<PAIR>.npz    per-anchor arrays, per span
  results/rp_real.json          per-pair summary + all mandatory diagnostics
"""
import json
import os
import sys
import time

import numpy as np
from statsmodels.tsa.stattools import coint

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_lib import (BARS_PER_DAY, G1_CONST, G3_CONST, Prefix,  # noqa: E402
                       anchor_stats, win_ols)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data", "realpair_spot")
OUTD = os.path.join(ROOT, "applications", "problem7_statarb_realpair", "results")

SCREEN_FRAC = 0.40
SPANS_D = [112, 224, 448, 730]
T_MAX_D = 730
TL_D = 1800
TAU_D = 28
ANCHOR_STEP_D = 7
FEE = 0.00075


def load_pair(A, B):
    za = np.load(os.path.join(DATA, f"{A}_spot_1h.npz"))
    zb = np.load(os.path.join(DATA, f"{B}_spot_1h.npz"))
    t, ia, ib = np.intersect1d(za["open_time_ms"], zb["open_time_ms"],
                               return_indices=True)
    return (t, np.log(za["close"][ia].astype(np.float64)),
            np.log(zb["close"][ib].astype(np.float64)))


def anchors_for(n, tau_b, step_b, start):
    return np.arange(start, n - tau_b + 1, step_b, dtype=np.int64)


def g7_admissible(PA, PB, anchors, tmax_b, c_screen, verbose_every=40):
    """Anchor-local re-gating: EG p<=0.05, G1c drift-to-noise<=1.5, c within 3x."""
    eg_p = np.full(anchors.size, np.nan)
    drift_tn = np.full(anchors.size, np.nan)
    c_loc = np.full(anchors.size, np.nan)
    t0 = time.time()
    for i, e in enumerate(anchors):
        a = int(e) - tmax_b
        y, x = PA[a:e], PB[a:e]
        try:
            eg_p[i] = float(coint(y, x, trend="c", maxlag=24, autolag=None)[1])
        except Exception:                                       # noqa: BLE001
            eg_p[i] = np.nan
        xc = x - x.mean()
        beta = float(xc @ (y - y.mean())) / float(xc @ xc)
        r = y - beta * x
        s = float(r.std(ddof=1))
        d = np.diff(x)
        drift_tn[i] = abs(d.mean()) * np.sqrt(d.size) / d.std(ddof=1)
        c_loc[i] = 2.0 * FEE * (1.0 + abs(beta)) / s
        if verbose_every and (i + 1) % verbose_every == 0:
            print(f"    G7 {i+1}/{anchors.size}  ({time.time()-t0:.0f}s)",
                  flush=True)
    ok = (eg_p <= 0.05) & (drift_tn <= 1.5) & \
         (c_loc <= 3.0 * c_screen) & (c_loc >= c_screen / 3.0)
    return ok, eg_p, drift_tn, c_loc


def z_beta(PA, PB, lo, hi, chi, nblock=3):
    """Standardised block-to-block dispersion of beta_hat (screen2.py's C2)."""
    nb = (hi - lo) // nblock
    betas, sds = [], []
    for k in range(nblock):
        a, b = lo + k * nb, lo + (k + 1) * nb
        y, x = PA[a:b], PB[a:b]
        xc = x - x.mean()
        bb = float(xc @ (y - y.mean())) / float(xc @ xc)
        r = y - bb * x
        r = r - r.mean()
        sb = float(r.std(ddof=1))
        rho = float(r[:-1] @ r[1:]) / float(r[:-1] @ r[:-1])
        kb = -np.log(min(max(rho, 1e-9), 1 - 1e-12))
        sBb = float(np.diff(x).std(ddof=1))
        G2b = (1 - chi ** 2) * G1_CONST + chi ** 2 * G3_CONST / 4
        betas.append(bb)
        sds.append(sb * np.sqrt(2 * G2b) / (sBb * np.sqrt(max(kb, 1e-9)) * nb))
    return float(np.std(betas, ddof=1) / np.mean(sds)), betas


def hac_t(y, z, bw=24):
    z = z - z.mean()
    y = y - y.mean()
    szz = float(z @ z)
    b = float(z @ y) / szz
    e = y - b * z
    u = z * e
    s = float(u @ u)
    for h in range(1, bw + 1):
        s += 2.0 * (1.0 - h / (bw + 1.0)) * float(u[h:] @ u[:-h])
    return b, b / np.sqrt(max(s / szz ** 2, 1e-300))


def main():
    panel = json.load(open(os.path.join(OUTD, "panel_final.json")))["panel"]
    tau_b = TAU_D * BARS_PER_DAY
    step_b = ANCHOR_STEP_D * BARS_PER_DAY
    tmax_b = T_MAX_D * BARS_PER_DAY
    tl_b = TL_D * BARS_PER_DAY
    out = {"design": dict(spans_d=SPANS_D, T_max_d=T_MAX_D, TL_d=TL_D,
                          tau_d=TAU_D, anchor_step_d=ANCHOR_STEP_D,
                          screen_frac=SCREEN_FRAC, fee_per_leg=FEE),
           "pairs": {}}
    dx_store = {}
    for row in panel:
        A, B = row["A"], row["B"]
        key = f"{A[:-4]}/{B[:-4]}"
        t, PA, PB = load_pair(A, B)
        n = PA.size
        ns = int(n * SCREEN_FRAC)
        P = Prefix(PA, PB)
        anc = anchors_for(n, tau_b, step_b, ns)
        print(f"\n=== {key}: n={n} held-out from {ns}, {anc.size} anchors",
              flush=True)
        c_screen = 2.0 * FEE * (1.0 + abs(row["beta"])) / row["s"]
        ok, eg_p, dtn, c_loc = g7_admissible(PA, PB, anc, tmax_b, c_screen)
        print(f"    G7 admissible {ok.sum()}/{anc.size} = {ok.mean():.3f}",
              flush=True)
        rec = {"A": A, "B": B, "n": int(n), "held_out_start": int(ns),
               "n_anchors": int(anc.size),
               "admissible_frac": float(ok.mean()),
               "chi_screen": row["chi"], "beta_screen": row["beta"],
               "s_screen": row["s"], "kappa_screen": row["kappa_mle"],
               "sigB_screen": row["sigB"], "c_screen": float(c_screen),
               "eg_p_local": dict(q05=float(np.nanquantile(eg_p, .05)),
                                  med=float(np.nanmedian(eg_p)),
                                  q95=float(np.nanquantile(eg_p, .95))),
               "drift_tn_local": dict(med=float(np.nanmedian(dtn)),
                                      mx=float(np.nanmax(dtn))),
               "c_local": dict(q05=float(np.nanquantile(c_loc, .05)),
                               med=float(np.nanmedian(c_loc)),
                               q95=float(np.nanquantile(c_loc, .95))),
               "spans": {}}
        arrs = {"anchors": anc, "admissible": ok, "eg_p": eg_p,
                "drift_tn": dtn, "c_local": c_loc}
        for Td in SPANS_D:
            n_T = Td * BARS_PER_DAY
            st = anchor_stats(P, anc, n_T, tl_b, tau_b)
            for k, v in st.items():
                arrs[f"T{Td}_{k}"] = v
            m = ok
            rec["spans"][str(Td)] = dict(
                n_T=n_T,
                kappa_med=float(np.median(st["kappa"][m])),
                Theta_med=float(np.median(st["kappa"][m]) * n_T),
                TL_over_T=dict(min=float(st["TL_eff"][m].min() / n_T),
                               med=float(np.median(st["TL_eff"][m]) / n_T),
                               max=float(st["TL_eff"][m].max() / n_T)),
                mean_e2=float(np.mean(st["e_hat"][m] ** 2)),
                sL_med=float(np.median(st["s_L"][m])),
                sigB_med=float(np.median(st["sigB"][m])),
                mean_m_full2=float(np.mean(st["m_full"][m] ** 2)),
                mean_m_op12=float(np.mean(st["m_op1"][m] ** 2)),
                rw_med=float(np.median(st["rw"][m])),
            )
            print(f"    T={Td}d: Theta_med={rec['spans'][str(Td)]['Theta_med']:.1f} "
                  f"mean(e^2)={rec['spans'][str(Td)]['mean_e2']:.3e} "
                  f"TL/T={rec['spans'][str(Td)]['TL_over_T']['med']:.2f} "
                  f"RW_med={rec['spans'][str(Td)]['rw_med']:.4f}", flush=True)
        # ---- mandatory diagnostics -------------------------------------
        zb_h, betas_h = z_beta(PA, PB, ns, n, row["chi"])
        rec["z_beta_heldout"] = zb_h
        rec["betas_heldout_blocks"] = betas_h
        zb_s, _ = z_beta(PA, PB, 0, ns, row["chi"])
        rec["z_beta_screen_recomputed"] = zb_s
        # full-sample OLS residual, for the matched-null calibration
        bf, muf, vf = win_ols(P, np.array([0]), np.array([n]))
        rf = PA - bf[0] * PB
        rf = rf - rf.mean()
        rec["beta_full"] = float(bf[0])
        rec["s_full"] = float(rf.std(ddof=1))
        dfr, dxf = np.diff(rf), np.diff(PB)
        rec["chi_full"] = float(np.corrcoef(dfr, dxf)[0, 1])
        rec["sigB_full"] = float(dxf.std(ddof=1))
        rec["driftB_full"] = float(dxf.mean())
        rho = float(rf[:-1] @ rf[1:]) / float(rf[:-1] @ rf[:-1])
        rec["kappa_full"] = float(-np.log(rho))
        # held-out only
        rh = PA[ns:] - bf[0] * PB[ns:]
        rh = rh - rh.mean()
        rec["s_heldout"] = float(rh.std(ddof=1))
        dh, dxh = np.diff(rh), np.diff(PB[ns:])
        rec["chi_heldout"] = float(np.corrcoef(dh, dxh)[0, 1])
        rec["sigB_heldout"] = float(dxh.std(ddof=1))
        rec["driftB_heldout"] = float(dxh.mean())
        rho_h = float(rh[:-1] @ rh[1:]) / float(rh[:-1] @ rh[:-1])
        rec["kappa_heldout"] = float(-np.log(rho_h))
        # lag ladder on the held-out residual (test-1 / test-2 defect class)
        b0, t0_ = hac_t(rh[1:] - rh[:-1], rh[:-1])
        b1, t1_ = hac_t(rh[2:] - rh[1:-1], rh[:-2])
        rec["lag_ladder"] = dict(b_lag0=b0, t_lag0=t0_, b_lag1=b1, t_lag1=t1_,
                                 ratio=float(b0 / b1) if b1 else np.nan)
        # traded-vs-modelled increment correlation, held out (G4 class)
        y, x = PA[ns:], PB[ns:]
        u = (np.diff(np.exp(y)) / np.exp(y[:-1])
             - bf[0] * np.diff(np.exp(x)) / np.exp(x[:-1]))
        rec["corr_u_heldout"] = float(np.corrcoef(u, np.diff(rh))[0, 1])
        # kappa_h ladder, held out
        rr = rh - rh.mean()
        g0 = float(rr @ rr)
        rec["kappa_ladder_heldout"] = {
            str(h): float(-np.log(max(float(rr[h:] @ rr[:-h]) / g0, 1e-9)) / h)
            for h in (1, 6, 24, 72, 168, 720, 2160)}
        # c drift: screening / anchor-local / final year
        yf, xf = PA[-8760:], PB[-8760:]
        xcf = xf - xf.mean()
        bfy = float(xcf @ (yf - yf.mean())) / float(xcf @ xcf)
        sfy = float((yf - bfy * xf).std(ddof=1))
        rec["c_final_year"] = float(2.0 * FEE * (1.0 + abs(bfy)) / sfy)
        dx_store[key] = np.diff(PA[ns:] - bf[0] * PB[ns:])
        np.savez_compressed(os.path.join(OUTD, f"rp_real_{A[:-4]}_{B[:-4]}.npz"),
                            **arrs)
        out["pairs"][key] = rec
        print(f"    Z_beta held-out {zb_h:.2f} (screen {row['z_beta']:.2f}); "
              f"corr(u,dx) {rec['corr_u_heldout']:.4f}; "
              f"lag0/lag1 {rec['lag_ladder']['ratio']:.2f}; "
              f"c screen {c_screen:.4f} -> local med {rec['c_local']['med']:.4f} "
              f"-> final yr {rec['c_final_year']:.4f}", flush=True)
    # cross-pair co-movement (declared violation 8)
    ks = list(dx_store)
    cm = {}
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            cm[f"{ks[i]}|{ks[j]}"] = float(np.corrcoef(dx_store[ks[i]],
                                                       dx_store[ks[j]])[0, 1])
    out["cross_pair_corr"] = cm
    mx = max(abs(v) for v in cm.values())
    out["cross_pair_corr_max_abs"] = mx
    print(f"\nmax |corr(dx_i, dx_j)| = {mx:.3f} (gate 0.6): "
          f"{'OK' if mx <= 0.6 else 'VIOLATED'}")
    json.dump(out, open(os.path.join(OUTD, "rp_real.json"), "w"), indent=1)
    print("wrote rp_real.json")


if __name__ == "__main__":
    main()
