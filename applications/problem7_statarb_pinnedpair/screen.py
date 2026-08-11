"""
Screening pass for the problem-7 round-4 (structurally pinned beta) test.

Runs ONLY on the designated screening subsample (chronologically first 40 % of each
pair's common history).  Computes no PnL, and never indexes past the split.

Clock: one TRADING DAY = one unit of time, Delta = 1.  Theta := kappa * T with T in
trading days.

Costs are MEASURED, not assumed:
  * half-spread per leg from Corwin-Schultz (2012) daily high/low estimator and from
    Roll (1984) on daily closes, both on the screening subsample only; the larger of
    the two is the primary (conservative);
  * SEC Section 31 fee 27.80 USD per 1e6 USD of sales -> 0.278 bp, sell side only;
  * FINRA TAF 0.000166 USD/share sold (negligible, included at the screening price);
  * commission 0 (US zero-commission retail tier); an IBKR-Pro 0.0035 USD/share arm
    is reported as the expensive tier.
"""
import json
import os
import sys

import numpy as np
from statsmodels.tsa.stattools import adfuller, coint

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "pinnedpair")
RES = os.path.join(HERE, "results")

# frozen universe (survivors of the fetch; the 404s are reported, not replaced)
PAIRS = [
    ("GOOG_GOOGL", "GOOG", "GOOGL"),
    ("FOX_FOXA", "FOX", "FOXA"),
    ("NWS_NWSA", "NWS", "NWSA"),
    ("BRKA_BRKB", "BRK_A", "BRK_B"),
    ("HEI_HEIA", "HEI", "HEI_A"),
    ("LEN_LENB", "LEN", "LEN_B"),
    ("MOGA_MOGB", "MOG_A", "MOG_B"),
    ("BFA_BFB", "BF_A", "BF_B"),
    ("GEF_GEFB", "GEF", "GEF_B"),
    ("BIO_BIOB", "BIO", "BIO_B"),
    ("CENT_CENTA", "CENT", "CENTA"),
    ("Z_ZG", "Z", "ZG"),
    ("RUSHA_RUSHB", "RUSHA", "RUSHB"),
    ("CRDA_CRDB", "CRD_A", "CRD_B"),
    ("HVT_HVTA", "HVT", "HVT_A"),
    ("AGM_AGMA", "AGM", "AGM_A"),
    ("WSO_WSOB", "WSO", "WSO_B"),
    ("TAP_TAPA", "TAP", "TAP_A"),
    ("UHAL_UHALB", "UHAL", "UHAL_B"),
]
MISSING = ["CUK (Carnival plc DLC leg)", "CWEN-A", "LGF-A", "LGF-B", "PARAA", "STZ-B"]

SPLIT = 0.40
T_GRID = [126, 252, 504, 756]      # trading days
T_MAX = 504
TAU = 63                            # trading days (~3 months)
BLOCK = 252                         # kappa-variability block


def load(t):
    d = np.load(os.path.join(DATA, t + ".npz"))
    return {k: d[k] for k in d.files}


def ar1_mle_kappa(x):
    """Exact Gaussian AR(1) MLE reduced to the OLS slope with an intercept."""
    x = np.asarray(x, float)
    if x.size < 20:
        return np.nan
    y, z = x[1:], x[:-1]
    zc = z - z.mean()
    yc = y - y.mean()
    den = float(zc @ zc)
    if den <= 0:
        return np.nan
    rho = float(zc @ yc) / den
    rho = min(max(rho, 1e-12), 1 - 1e-12)
    return -np.log(rho)


def corwin_schultz(high, low):
    """CS (2012) two-day high-low half-spread estimator; returns the mean of the
    non-negative daily estimates, as a fraction of price (half-spread)."""
    hi, lo = np.asarray(high, float), np.asarray(low, float)
    ok = np.isfinite(hi) & np.isfinite(lo) & (lo > 0)
    hi, lo = hi[ok], lo[ok]
    if hi.size < 30:
        return np.nan
    b = (np.log(hi[1:] / lo[1:]) ** 2 + np.log(hi[:-1] / lo[:-1]) ** 2)
    h2 = np.maximum(hi[1:], hi[:-1])
    l2 = np.minimum(lo[1:], lo[:-1])
    g = np.log(h2 / l2) ** 2
    k = 3 - 2 * np.sqrt(2.0)
    alpha = (np.sqrt(2 * b) - np.sqrt(b)) / k - np.sqrt(g / k)
    s = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
    s = s[np.isfinite(s)]
    s = np.maximum(s, 0.0)
    return float(np.mean(s)) / 2.0            # half-spread


def roll_half(close):
    dp = np.diff(np.log(np.asarray(close, float)))
    dp = dp[np.isfinite(dp)]
    if dp.size < 30:
        return np.nan
    c = float(np.cov(dp[1:], dp[:-1])[0, 1])
    return float(np.sqrt(-c)) if c < 0 else 0.0


def a_star(c):
    """Bertram threshold: root of c = 2a - 2D(a), D(a)=sqrt(2)*dawson(a/sqrt2)."""
    from scipy.special import dawsn
    lo, hi = 1e-8, 60.0
    f = lambda a: 2 * a - 2 * np.sqrt(2.0) * dawsn(a / np.sqrt(2.0)) - c
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def reversals(x, mu, half):
    """count of alpha<->beta band traversals of the frozen double-threshold policy"""
    up, dn = mu + half, mu - half
    state, n = 0, 0
    for v in x:
        if state <= 0 and v >= up:
            if state == -1:
                n += 1
            state = 1
        elif state >= 0 and v <= dn:
            if state == 1:
                n += 1
            state = -1
    return n


def main():
    os.makedirs(RES, exist_ok=True)
    out = {"split": SPLIT, "tau": TAU, "T_grid": T_GRID, "T_max": T_MAX,
           "missing_tickers": MISSING, "pairs": {}}
    for tag, ta, tb in PAIRS:
        try:
            A, B = load(ta), load(tb)
        except FileNotFoundError as e:
            out["pairs"][tag] = {"error": f"missing file {e}"}
            continue
        ts, ia, ib = np.intersect1d(A["ts"], B["ts"], return_indices=True)
        ca, cb = A["close"][ia], B["close"][ib]
        aa, ab = A["adjclose"][ia], B["adjclose"][ib]
        ok = np.isfinite(ca) & np.isfinite(cb) & (ca > 0) & (cb > 0) \
            & np.isfinite(aa) & np.isfinite(ab) & (aa > 0) & (ab > 0)
        ts, ca, cb, aa, ab = ts[ok], ca[ok], cb[ok], aa[ok], ab[ok]
        ia2, ib2 = ia[ok], ib[ok]
        n = ts.size
        rec = {"n_common": int(n),
               "first": int(ts[0]) if n else None, "last": int(ts[-1]) if n else None}
        if n < 1500:
            rec["skip"] = "fewer than 1500 common trading days"
            out["pairs"][tag] = rec
            continue
        sn = int(SPLIT * n)
        rec["n_screen"] = sn
        rec["n_heldout"] = n - sn
        # ---- orientation: inherited round-3 rule, more negative EG t is (A,B) ----
        pa, pb = np.log(ca), np.log(cb)
        t_ab = coint(pa[:sn], pb[:sn], trend="c", maxlag=0, autolag=None)[0]
        t_ba = coint(pb[:sn], pa[:sn], trend="c", maxlag=0, autolag=None)[0]
        flip = t_ba < t_ab
        if flip:
            pa, pb = pb, pa
            ca, cb = cb, ca
            aa, ab = ab, aa
            ta, tb = tb, ta
            ia2, ib2 = ib2, ia2
            A, B = B, A
        rec["A"], rec["B"], rec["flipped"] = ta, tb, bool(flip)
        # ---- the structurally pinned spread, beta_0 = 1 ----
        x = pa - pb                                   # modelled spread (raw closes)
        xadj = np.log(aa) - np.log(ab)                # dividend-adjusted variant
        xs = x[:sn]
        rec["EG_t"] = float(min(t_ab, t_ba))
        rec["EG_p"] = float(coint(pa[:sn], pb[:sn], trend="c", maxlag=0,
                                  autolag=None)[1])
        adf = adfuller(xs, maxlag=0, regression="c", autolag=None)
        rec["ADF_p_beta0"] = float(adf[1])
        rec["ADF_t_beta0"] = float(adf[0])
        # OLS beta on the screening subsample (what the EG trader would get)
        zb = pb[:sn] - pb[:sn].mean()
        rec["beta_hat_screen"] = float(zb @ (pa[:sn] - pa[:sn].mean()) / (zb @ zb))
        rec["s"] = float(np.std(xs, ddof=1))
        kap = ar1_mle_kappa(xs)
        rec["kappa_screen"] = float(kap)
        rec["halflife_screen_td"] = float(np.log(2) / kap) if kap > 0 else np.nan
        # ---- kappa VARIABILITY: disjoint blocks across the screening subsample ----
        ks = [ar1_mle_kappa(xs[i:i + BLOCK]) for i in range(0, sn - BLOCK + 1, BLOCK)]
        ks = np.array([k for k in ks if np.isfinite(k) and k > 0])
        rec["n_blocks"] = int(ks.size)
        if ks.size >= 3:
            rec["kappa_block_q10"] = float(np.quantile(ks, 0.10))
            rec["kappa_block_med"] = float(np.median(ks))
            rec["kappa_block_q90"] = float(np.quantile(ks, 0.90))
            rec["kappa_block_min"] = float(ks.min())
            rec["hl_block_q10_td"] = float(np.log(2) / rec["kappa_block_q10"])
            rec["hl_block_med_td"] = float(np.log(2) / rec["kappa_block_med"])
        # ---- Model M nuisance parameters, screening only ----
        dx = np.diff(xs)
        dpb = np.diff(pb[:sn])
        rec["sigma_B"] = float(np.std(dpb, ddof=1))
        rec["chi_hat"] = float(np.corrcoef(dx, dpb)[0, 1])
        rec["driftB_t"] = float(abs(dpb.mean()) * np.sqrt(dpb.size) / dpb.std(ddof=1))
        # traded-vs-modelled wedge (dividends): modelled increment vs traded increment
        rec["corr_u_dx"] = float(np.corrcoef(np.diff(xadj[:sn]), dx)[0, 1])
        # liquidity
        va = A["volume"][ia2][:sn] * A["close"][ia2][:sn]
        vb = B["volume"][ib2][:sn] * B["close"][ib2][:sn]
        rec["dollar_vol_A_med"] = float(np.nanmedian(va))
        rec["dollar_vol_B_med"] = float(np.nanmedian(vb))
        # ---- measured costs ----
        csA = corwin_schultz(A["high"][ia2][:sn], A["low"][ia2][:sn])
        csB = corwin_schultz(B["high"][ib2][:sn], B["low"][ib2][:sn])
        rlA, rlB = roll_half(A["close"][ia2][:sn]), roll_half(B["close"][ib2][:sn])
        rec["hs_CS"] = [csA, csB]
        rec["hs_Roll"] = [rlA, rlB]
        hsA = float(np.nanmax([csA, rlA]))
        hsB = float(np.nanmax([csB, rlB]))
        SEC = 27.80e-6                     # sell side only
        kA = hsA + 0.5 * SEC
        kB = hsB + 0.5 * SEC
        ctilde = 2.0 * (kA + kB)           # beta_0 = 1
        rec["k_leg"] = [kA, kB]
        rec["c_tilde"] = float(ctilde)
        rec["c"] = float(ctilde / rec["s"])
        ast = a_star(rec["c"])
        rec["a_star"] = float(ast)
        # observed band reversals per tau on the screening subsample
        half = ast * rec["s"]
        nrev = reversals(xs, float(np.mean(xs)), half)
        rec["reversals_per_tau_obs"] = float(nrev * TAU / max(sn, 1))
        # OU-implied reversals per tau
        from scipy.special import erfi
        G = np.sqrt(np.pi / 2) * erfi(ast / np.sqrt(2))
        rec["reversals_per_tau_OU"] = float(kap * TAU / (np.sqrt(2 * np.pi) * G)) \
            if kap > 0 else np.nan
        for T in T_GRID:
            rec[f"Theta@{T}"] = float(kap * T)
            if "kappa_block_q10" in rec:
                rec[f"Theta_q10@{T}"] = float(rec["kappa_block_q10"] * T)
        out["pairs"][tag] = rec
        print(f"{tag:12s} n={n:5d} HL={rec.get('halflife_screen_td',float('nan')):7.1f}td "
              f"s={rec['s']*100:6.2f}% c={rec['c']:7.4f} ADFp={rec['ADF_p_beta0']:.4f} "
              f"Th@504={rec['Theta@504']:7.1f} Th_q10@504={rec.get('Theta_q10@504',float('nan')):7.1f} "
              f"rev/tau={rec['reversals_per_tau_obs']:5.1f} chi={rec['chi_hat']:+.3f}")
    with open(os.path.join(RES, "screen.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("wrote results/screen.json")


if __name__ == "__main__":
    main()
