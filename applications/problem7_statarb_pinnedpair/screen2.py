"""
Screening pass 2 -- problem-7 round-4 (structurally pinned beta).

Three corrections to pass 1, each made on screening evidence with NO held-out quantity
in existence, and each recorded in place in the pre-registration (C1-C3):

C1  Sample start capped at 2010-01-01 for every pair.  Pass 1 used each pair's whole
    history, so the "screening 40 %" of a 30-year series was 1980-2003 -- i.e. costs
    were being measured PRE-DECIMALISATION and applied to a 2016-2026 trading sample.
    That is exactly test 2's "the traded regime is not the screened regime" defect,
    seen before the fact instead of after.

C2  Degenerate-prefix trimming.  Yahoo back-fills the junior class with the senior
    class's own history before the classes existed (GOOG/GOOGL are bit-identical
    before 2014-04-03), which pass 1 read as a spread of exactly zero with a
    half-life of 0.04 days.  Frozen rule: the common sample starts at the first index
    at which the two raw closes differ on >= 95 % of the following 60 trading days.

C3  Two gates added, both from prior rounds' post-mortems rather than invented here:
    a LIQUIDITY gate (median dollar volume >= 1e6 on BOTH legs -- task requirement
    (b), and the thing that separates a real spread from a stale print), and a
    MICROSTRUCTURE gate on the kappa_h ladder flatness plus the execution-lag ratio
    (test 2 lost 71-91 % of its reversion to a one-bar lag; test 3 required and got
    a flatness of 1.20).
"""
import json
import os

import numpy as np
from scipy.special import dawsn, erfi
from statsmodels.tsa.stattools import adfuller, coint

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "pinnedpair")
RES = os.path.join(HERE, "results")

from screen import PAIRS, MISSING, ar1_mle_kappa, corwin_schultz, roll_half, \
    a_star, reversals, load                                            # noqa: E402

START_TS = 1262304000          # 2010-01-01T00:00:00Z   (C1)
SPLIT = 0.40
T_GRID = [126, 252, 504, 756]
T_MAX = 504
TAU = 63
BLOCK = 252
H_LADDER = [1, 2, 5, 10, 21, 42, 63]


def abdi_ranaldo(close, high, low):
    """CHL (2017) half-spread estimator, mean of non-negative daily estimates."""
    c, h, l = (np.asarray(v, float) for v in (close, high, low))
    ok = np.isfinite(c) & np.isfinite(h) & np.isfinite(l) & (l > 0)
    c, h, l = np.log(c[ok]), np.log(h[ok]), np.log(l[ok])
    if c.size < 40:
        return np.nan
    eta = 0.5 * (h + l)
    s2 = 4.0 * (c[:-1] - eta[:-1]) * (c[:-1] - eta[1:])
    s2 = s2[np.isfinite(s2)]
    val = np.mean(np.maximum(s2, 0.0))
    return float(np.sqrt(val)) / 2.0


def trim_prefix(ca, cb):
    """C2: first index where the two closes are genuinely distinct."""
    diff = ~np.isclose(ca, cb, rtol=1e-9, atol=0.0)
    n = diff.size
    w = 60
    for i in range(0, n - w):
        if diff[i:i + w].mean() >= 0.95:
            return i
    return n


def run(pair_list, outname, start_ts=START_TS):
    os.makedirs(RES, exist_ok=True)
    out = {"start_ts": start_ts, "split": SPLIT, "tau": TAU, "T_grid": T_GRID,
           "T_max": T_MAX, "missing_tickers": MISSING, "pairs": {}}
    for tag, ta, tb in pair_list:
        try:
            A, B = load(ta), load(tb)
        except FileNotFoundError:
            out["pairs"][tag] = {"error": "missing file"}
            continue
        ts, ia, ib = np.intersect1d(A["ts"], B["ts"], return_indices=True)
        sel = ts >= start_ts
        ts, ia, ib = ts[sel], ia[sel], ib[sel]
        ca, cb = A["close"][ia], B["close"][ib]
        ok = np.isfinite(ca) & np.isfinite(cb) & (ca > 0) & (cb > 0)
        ts, ia, ib, ca, cb = ts[ok], ia[ok], ib[ok], ca[ok], cb[ok]
        i0 = trim_prefix(ca, cb)                                       # C2
        ts, ia, ib, ca, cb = ts[i0:], ia[i0:], ib[i0:], ca[i0:], cb[i0:]
        n = ts.size
        rec = {"n_common": int(n), "prefix_trimmed": int(i0),
               "first": int(ts[0]) if n else None, "last": int(ts[-1]) if n else None}
        if n < 1500:
            rec["skip"] = f"n_common={n} < 1500 after 2010 cap and prefix trim"
            out["pairs"][tag] = rec
            continue
        sn = int(SPLIT * n)
        rec["n_screen"], rec["n_heldout"] = sn, n - sn
        pa, pb = np.log(ca), np.log(cb)
        t_ab = coint(pa[:sn], pb[:sn], trend="c", maxlag=0, autolag=None)[0]
        t_ba = coint(pb[:sn], pa[:sn], trend="c", maxlag=0, autolag=None)[0]
        flip = t_ba < t_ab
        if flip:
            pa, pb, ca, cb, ta, tb, ia, ib, A, B = \
                pb, pa, cb, ca, tb, ta, ib, ia, B, A
        rec["A"], rec["B"], rec["flipped"] = ta, tb, bool(flip)
        x = pa - pb
        xs = x[:sn]
        rec["EG_t"] = float(min(t_ab, t_ba))
        rec["EG_p"] = float(coint(pa[:sn], pb[:sn], trend="c", maxlag=0,
                                  autolag=None)[1])
        adf = adfuller(xs, maxlag=0, regression="c", autolag=None)
        rec["ADF_p_beta0"], rec["ADF_t_beta0"] = float(adf[1]), float(adf[0])
        zb = pb[:sn] - pb[:sn].mean()
        rec["beta_hat_screen"] = float(zb @ (pa[:sn] - pa[:sn].mean()) / (zb @ zb))
        rec["s"] = float(np.std(xs, ddof=1))
        kap = ar1_mle_kappa(xs)
        rec["kappa_screen"] = float(kap)
        rec["halflife_screen_td"] = float(np.log(2) / kap) if kap > 0 else np.nan
        # kappa_h ladder (microstructure diagnostic)
        xc = xs - xs.mean()
        v0 = float(xc @ xc)
        lad = {}
        for h in H_LADDER:
            if xc.size > h + 30:
                r = float(xc[h:] @ xc[:-h]) / v0
                lad[h] = float(-np.log(max(r, 1e-9)) / h)
        rec["kappa_ladder"] = lad
        vals = np.array([v for v in lad.values() if v > 0])
        rec["ladder_flatness"] = float(vals.max() / vals.min()) if vals.size else np.nan
        rec["kappa_h21"] = float(lad.get(21, np.nan))
        # execution-lag ratio: reversion available at lag h execution / at lag 0
        def bh(h):
            y = x[h + 1:sn] - x[h:sn - 1]
            z = xc[:y.size]
            return float(z @ y / (z @ z))
        rec["b_lag0"], rec["b_lag1"], rec["b_lag2"] = bh(0), bh(1), bh(2)
        rec["lag1_over_lag0"] = float(rec["b_lag1"] / rec["b_lag0"]) \
            if rec["b_lag0"] != 0 else np.nan
        # kappa variability across disjoint 252-day blocks
        ks = [ar1_mle_kappa(xs[i:i + BLOCK]) for i in range(0, sn - BLOCK + 1, BLOCK)]
        ks = np.array([k for k in ks if np.isfinite(k) and k > 0])
        rec["n_blocks"] = int(ks.size)
        if ks.size >= 3:
            rec["kappa_block_q10"] = float(np.quantile(ks, 0.10))
            rec["kappa_block_med"] = float(np.median(ks))
            rec["kappa_block_min"] = float(ks.min())
        dx = np.diff(xs)
        dpb = np.diff(pb[:sn])
        rec["sigma_B"] = float(np.std(dpb, ddof=1))
        rec["chi_hat"] = float(np.corrcoef(dx, dpb)[0, 1])
        rec["driftB_t"] = float(abs(dpb.mean()) * np.sqrt(dpb.size) / dpb.std(ddof=1))
        aa, ab = A["adjclose"][ia], B["adjclose"][ib]
        good = np.isfinite(aa) & np.isfinite(ab) & (aa > 0) & (ab > 0)
        xadj = np.full(n, np.nan)
        xadj[good] = np.log(aa[good]) - np.log(ab[good])
        m = good[:sn]
        d1, d2 = np.diff(xadj[:sn]), dx
        mm = np.isfinite(d1) & np.isfinite(d2)
        rec["corr_u_dx"] = float(np.corrcoef(d1[mm], d2[mm])[0, 1])
        va = A["volume"][ia][:sn] * ca[:sn]
        vb = B["volume"][ib][:sn] * cb[:sn]
        rec["dvol_A"] = float(np.nanmedian(va))
        rec["dvol_B"] = float(np.nanmedian(vb))
        # ---- measured costs, three estimators ----
        est = {}
        for lab, cl, hi, lo in (("A", ca[:sn], A["high"][ia][:sn], A["low"][ia][:sn]),
                                ("B", cb[:sn], B["high"][ib][:sn], B["low"][ib][:sn])):
            est[lab] = {"CS": corwin_schultz(hi, lo), "Roll": roll_half(cl),
                        "CHL": abdi_ranaldo(cl, hi, lo)}
        rec["half_spread_bp"] = {k: {e: (None if not np.isfinite(v) else v * 1e4)
                                     for e, v in d.items()} for k, d in est.items()}
        SEC = 27.80e-6
        hs_hi = {k: float(np.nanmax(list(d.values()))) for k, d in est.items()}
        hs_lo = {k: float(np.nanmin([v for v in d.values() if np.isfinite(v)]))
                 for k, d in est.items()}
        rec["c_tilde_T1"] = float(2 * (hs_hi["A"] + hs_hi["B"] + SEC))
        rec["c_tilde_T2"] = float(2 * (hs_lo["A"] + hs_lo["B"] + SEC))
        rec["c_T1"] = rec["c_tilde_T1"] / rec["s"]
        rec["c_T2"] = rec["c_tilde_T2"] / rec["s"]
        ast = a_star(rec["c_T1"])
        rec["a_star_T1"] = float(ast)
        nrev = reversals(xs, float(xs.mean()), ast * rec["s"])
        rec["rev_per_tau_obs"] = float(nrev * TAU / sn)
        G = np.sqrt(np.pi / 2) * erfi(ast / np.sqrt(2))
        k21 = rec["kappa_h21"]
        rec["rev_per_tau_OU_k21"] = float(k21 * TAU / (np.sqrt(2 * np.pi) * G)) \
            if np.isfinite(k21) and k21 > 0 else np.nan
        for T in T_GRID:
            rec[f"Theta@{T}"] = float(kap * T)
            rec[f"Theta21@{T}"] = float(k21 * T) if np.isfinite(k21) else np.nan
            if "kappa_block_q10" in rec:
                rec[f"Theta_q10@{T}"] = float(rec["kappa_block_q10"] * T)
        out["pairs"][tag] = rec
    with open(os.path.join(RES, outname), "w") as f:
        json.dump(out, f, indent=1, default=float)
    # report
    hdr = (f"{'pair':12s} {'A':6s} {'B':6s} {'n':>5s} {'HL':>6s} {'HL21':>6s} "
           f"{'s%':>6s} {'cT1':>7s} {'ADFp':>7s} {'Th@504':>7s} {'Thq10':>7s} "
           f"{'Th21':>6s} {'flat':>6s} {'lag1/0':>7s} {'$vA':>8s} {'$vB':>8s} "
           f"{'chi':>6s} {'rev':>5s}")
    print(hdr)
    for k, v in out["pairs"].items():
        if "skip" in v or "error" in v:
            print(f"{k:12s} -- {v.get('skip') or v.get('error')}")
            continue
        hl21 = np.log(2) / v["kappa_h21"] if v["kappa_h21"] > 0 else float("nan")
        print(f"{k:12s} {v['A']:6s} {v['B']:6s} {v['n_common']:5d} "
              f"{v['halflife_screen_td']:6.1f} {hl21:6.1f} {v['s']*100:6.2f} "
              f"{v['c_T1']:7.4f} {v['ADF_p_beta0']:7.4f} {v['Theta@504']:7.1f} "
              f"{v.get('Theta_q10@504', float('nan')):7.1f} {v['Theta21@504']:6.1f} "
              f"{v['ladder_flatness']:6.2f} {v['lag1_over_lag0']:7.3f} "
              f"{v['dvol_A']/1e6:8.2f} {v['dvol_B']/1e6:8.2f} {v['chi_hat']:+6.3f} "
              f"{v['rev_per_tau_obs']:5.2f}")
    print("wrote results/" + outname)
    return out


def main():
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "etf":
        from fetch_etfs import UNIVERSE2
        run([(t, a, b) for t, a, b, _ in UNIVERSE2], "screen2_etf.json")
    else:
        run(PAIRS, "screen2.json")


if __name__ == "__main__":
    main()
