"""
Problem 19 applied bridge, step 2: arbitrage-free risk-neutral marginals from the
REAL SPX chain, via an SVI implied-total-variance fit + analytic
Breeden-Litzenberger.

Pipeline per selected maturity T:
  S1  put-call parity least squares on live two-sided pairs -> (D(T), F(T))
      [reused from p19b_parity]
  S2  build the OTM price curve: puts for K < F, calls for K > F, mid quotes;
      keep only quotes with bid > 0, ask > bid, mid >= MIN_PRICE
  S3  invert Black-76 implied total variance w = sigma^2 T at each surviving K
      (own inversion off our own D, F -- NOT the vendor `iv` field; the vendor
      field is kept only as a cross-check)
  S4  fit raw SVI  w(k) = a + b(rho(k-m) + sqrt((k-m)^2 + s^2)),  k = log(K/F),
      by vega-weighted least squares on PRICES (not on IVs), under the
      Gatheral-Jacquier no-arbitrage parameter constraints, then verify the
      Durrleman function g(k) >= 0 on a wide k-range (butterfly-arbitrage-free)
  S5  analytic Breeden-Litzenberger: the risk-neutral density of k = log(S_T/F)
      is  p(k) = g(k)/sqrt(2 pi w(k)) * exp(-d2(k)^2/2)   (Gatheral's formula),
      hence the density of x = S_T/F is p(k)/x.
  S6  verify: integral = 1, p >= 0 everywhere, mean E[x] = 1 (the forward), and
      the model call prices reproduce the market OTM quotes inside the spread.

All quantities are in FORWARD-NORMALISED units x = S_T / F(T): under Q with
deterministic rates/dividends the process t -> S_t e^{-(r-q)t} is a martingale,
so X_i := S_{T_i}/F(T_i) has E[X_i] = 1 for every i and (X_i) is exactly the
martingale-normalised object problem 19's cones are stated for.
"""

import json
import os
from datetime import date

import numpy as np
from scipy.optimize import brentq, least_squares
from scipy.special import ndtr
from scipy.stats import norm

from p19b_inspect import RES, load_chain, parse_options, is_live
from p19b_parity import build_pairs, mid, parity_fit

ASOF = date(2026, 8, 22)
MIN_PRICE = 0.05          # minimum OTM mid to survive into the raw quote table
MIN_TOTVAR = 1e-8

# --- quote-quality filter actually used for the SVI fit (see results note S2) ---
FIT_MIN_MID = 0.50        # index points; below this the quote is a 0.05-tick lottery
FIT_MAX_RELSPREAD = 0.60  # (ask-bid)/mid
PEN_W = 3.0e3             # Durrleman no-butterfly penalty weight
GEPS = 2.0e-3             # enforce g >= GEPS (strict margin; a one-sided penalty at
                          # exactly 0 stalls on the kink and leaves g slightly < 0)
PEN_K = (-3.0, 1.2)       # k-range on which g >= 0 is enforced


# ---------------------------------------------------------------- Black-76
def bs76(F, K, w, D, cp):
    """Undiscounted-by-D forward Black price times D.  w = total variance."""
    if w <= MIN_TOTVAR:
        intrinsic = max(F - K, 0.0) if cp == "C" else max(K - F, 0.0)
        return D * intrinsic
    sw = np.sqrt(w)
    d1 = (np.log(F / K) + 0.5 * w) / sw
    d2 = d1 - sw
    if cp == "C":
        return D * (F * ndtr(d1) - K * ndtr(d2))
    return D * (K * ndtr(-d2) - F * ndtr(-d1))


def bs76_vega_w(F, K, w, D):
    """d(price)/dw  (same for call and put)."""
    if w <= MIN_TOTVAR:
        return 0.0
    sw = np.sqrt(w)
    d1 = (np.log(F / K) + 0.5 * w) / sw
    return D * F * norm.pdf(d1) / (2.0 * sw)


def implied_totvar(price, F, K, D, cp):
    """Invert Black-76 for total variance w.  Returns None if out of no-arb range."""
    lo_intr = max(F - K, 0.0) if cp == "C" else max(K - F, 0.0)
    hi = F if cp == "C" else K
    p = price / D
    if not (lo_intr + 1e-10 < p < hi - 1e-10):
        return None
    f = lambda w: bs76(F, K, w, 1.0, cp) - p
    try:
        return brentq(f, 1e-10, 30.0, xtol=1e-14, rtol=1e-14, maxiter=300)
    except ValueError:
        return None


# ---------------------------------------------------------------- SVI
def svi_w(k, p):
    a, b, rho, m, s = p
    return a + b * (rho * (k - m) + np.sqrt((k - m) ** 2 + s * s))


def svi_wp(k, p):
    a, b, rho, m, s = p
    return b * (rho + (k - m) / np.sqrt((k - m) ** 2 + s * s))


def svi_wpp(k, p):
    a, b, rho, m, s = p
    return b * s * s / ((k - m) ** 2 + s * s) ** 1.5


def durrleman_g(k, p):
    """Gatheral's g(k); g >= 0  <=>  no butterfly arbitrage for the slice."""
    w = svi_w(k, p)
    wp = svi_wp(k, p)
    wpp = svi_wpp(k, p)
    return (1.0 - k * wp / (2.0 * w)) ** 2 - (wp ** 2 / 4.0) * (1.0 / w + 0.25) + wpp / 2.0


def svi_density_k(k, p):
    """Risk-neutral density of k = log(S_T/F), via analytic Breeden-Litzenberger."""
    w = svi_w(k, p)
    g = durrleman_g(k, p)
    d2 = -k / np.sqrt(w) - 0.5 * np.sqrt(w)
    return g / np.sqrt(2.0 * np.pi * w) * np.exp(-0.5 * d2 ** 2)


def fit_svi(k, w_mkt, F, K, D, cp, price_mid, price_spread, T, seed_scale=1.0):
    """
    Vega-weighted least squares in PRICE space with a Durrleman penalty.
    Residual_i = (model_price_i - market_mid_i) / max(half_spread_i, tick)
    so the objective is "how many bid-ask half-widths away", the natural
    market-consistent metric.
    """
    tick = 0.025
    denom = np.maximum(0.5 * price_spread, tick)
    kg = np.linspace(PEN_K[0], PEN_K[1], 601)

    def resid(theta):
        a, b, rho, m, s = theta
        pp = (a, b, rho, m, s)
        wm = svi_w(k, pp)
        if np.any(wm <= 0):
            return np.full(len(k) + len(kg), 1e3)
        model = np.array([bs76(F, Ki, wi, D, ci) for Ki, wi, ci in zip(K, wm, cp)])
        r = (model - price_mid) / denom
        g = durrleman_g(kg, pp)
        pen = PEN_W * np.minimum(g - GEPS, 0.0)   # push g >= GEPS > 0
        return np.concatenate([r, pen])

    best, best_cost = None, np.inf
    a0 = float(np.median(w_mkt))
    for b0 in (0.05, 0.15, 0.4):
        for rho0 in (-0.9, -0.6, -0.3):
            for m0 in (-0.05, 0.0, 0.05):
                for s0 in (0.05, 0.15, 0.4):
                    th0 = np.array([max(a0 - b0 * s0, 1e-6), b0, rho0, m0, s0])
                    try:
                        r = least_squares(
                            resid, th0, method="trf",
                            bounds=([-5.0, 1e-8, -0.999, -3.0, 1e-4],
                                    [5.0, min(4.0 / T, 50.0), 0.999, 3.0, 5.0]),
                            xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=4000)
                    except Exception:
                        continue
                    if r.cost < best_cost:
                        best_cost, best = r.cost, r
    return best


# ---------------------------------------------------------------- driver
def build_slice(expiry, root, spx_opts, verbose=True):
    pairs = build_pairs(spx_opts)
    key = (expiry, root)
    fit = parity_fit(pairs[key])
    D, F = fit["D"], fit["F"]
    T = (expiry - ASOF).days / 365.25

    rows = []
    for K, cp_d in sorted(pairs[key].items()):
        cp = "P" if K < F else "C"
        if cp not in cp_d:
            continue
        o = cp_d[cp]
        pm = mid(o)
        if pm < MIN_PRICE:
            continue
        w = implied_totvar(pm, F, K, D, cp)
        if w is None or w <= 0:
            continue
        rows.append(dict(K=K, cp=cp, mid=pm, bid=o["bid"], ask=o["ask"],
                         spread=o["ask"] - o["bid"], w=w,
                         iv=np.sqrt(w / T), vendor_iv=o["iv"], k=np.log(K / F),
                         oi=o["oi"], vol=o["vol"]))
    rows.sort(key=lambda r: r["K"])
    return dict(expiry=str(expiry), root=root, dte=(expiry - ASOF).days, T=T,
                D=D, F=F, parity=fit, quotes=rows)


def fit_slice(sl):
    allq = sl["quotes"]
    q = [r for r in allq
         if r["mid"] >= FIT_MIN_MID and (r["ask"] - r["bid"]) / r["mid"] <= FIT_MAX_RELSPREAD]
    sl["n_quotes_raw"] = len(allq)
    sl["n_quotes_fit"] = len(q)
    k = np.array([r["k"] for r in q])
    w = np.array([r["w"] for r in q])
    K = np.array([r["K"] for r in q])
    cp = [r["cp"] for r in q]
    pm = np.array([r["mid"] for r in q])
    sp = np.array([r["spread"] for r in q])
    res = fit_svi(k, w, sl["F"], K, sl["D"], cp, pm, sp, sl["T"])
    theta = res.x
    model = np.array([bs76(sl["F"], Ki, svi_w(ki, theta), sl["D"], ci)
                      for Ki, ki, ci in zip(K, k, cp)])
    inside = np.array([r["bid"] <= mi <= r["ask"] for mi, r in zip(model, q)])
    kg = np.linspace(PEN_K[0], PEN_K[1], 12001)
    g = durrleman_g(kg, theta)
    sl["svi"] = dict(theta=[float(t) for t in theta],
                     n_quotes=len(q), n_quotes_raw=len(allq),
                     price_rmse=float(np.sqrt(np.mean((model - pm) ** 2))),
                     price_rmse_in_halfspreads=float(
                         np.sqrt(np.mean(((model - pm) / np.maximum(0.5 * sp, 0.025)) ** 2))),
                     frac_model_inside_spread=float(inside.mean()),
                     iv_rmse=float(np.sqrt(np.mean(
                         (np.sqrt(svi_w(k, theta) / sl["T"]) - np.sqrt(w / sl["T"])) ** 2))),
                     durrleman_min=float(g.min()),
                     durrleman_min_k=float(kg[int(np.argmin(g))]),
                     butterfly_free=bool(g.min() >= 0.0),
                     k_lo=float(k.min()), k_hi=float(k.max()))
    return sl


if __name__ == "__main__":
    spx = parse_options(load_chain("spx_cboe_raw.json"))
    sel = [(date(2026, 9, 18), "SPX"), (date(2026, 10, 16), "SPX"),
           (date(2026, 12, 18), "SPX"), (date(2027, 3, 19), "SPX")]
    out = []
    for e, r in sel:
        sl = fit_slice(build_slice(e, r, spx))
        s = sl["svi"]
        print(f"{sl['expiry']} {r}  dte={sl['dte']:4d}  T={sl['T']:.4f}  F={sl['F']:.1f} "
              f"D={sl['D']:.5f}  nq={s['n_quotes']:4d}  k in [{s['k_lo']:.2f},{s['k_hi']:.2f}]")
        print(f'    quotes used {sl["n_quotes_fit"]}/{sl["n_quotes_raw"]} after the mid>={FIT_MIN_MID}/relspread<={FIT_MAX_RELSPREAD} filter')
        print(f"    SVI theta = {[round(t,6) for t in s['theta']]}")
        print(f"    price RMSE {s['price_rmse']:.4f} pts = {s['price_rmse_in_halfspreads']:.2f} "
              f"half-spreads;  {100*s['frac_model_inside_spread']:.1f}% of model prices inside "
              f"the quoted spread;  IV RMSE {1e4*s['iv_rmse']:.1f} bp")
        print(f"    Durrleman min g = {s['durrleman_min']:.6e} at k={s['durrleman_min_k']:.3f} "
              f"-> butterfly-arbitrage-free: {s['butterfly_free']}")
        out.append({kk: vv for kk, vv in sl.items() if kk != "quotes"})
    with open(os.path.join(RES, "svi_fits.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
