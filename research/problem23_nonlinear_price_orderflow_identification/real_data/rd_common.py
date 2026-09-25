"""
Problem 23 real-data scoping -- shared helpers (read-only use of the crypto_bookdepth data).

Nothing here writes into D:\\market-dynamics-research\\data.  Only numeric arrays are loaded
(allow_pickle=False); the pickled 'missing_days' object array of the bookdepth files is never read.

Conventions
-----------
* Bar t is the 1-minute perp bar with open time open_ms[t] (multiples of 60,000 ms, UTC).
* Return  y_t = ln(close_t / close_{t-1})  -- close-to-close over exactly the same minute as the flow of bar t,
  valid only if bar t-1 exists (60,000 ms earlier) and neither bar t nor bar t-1 is filler.
* Flow    x_t = 2*taker_buy_t - volume_t  (base asset, BTC or ETH);  x_usd_t = x_t * hlc3_t.
* Filler bar: volume == 0 or count <= 1 (this project's definition).  A filler bar's own row is excluded,
  and so is the row AFTER it (its close-to-close return would span more than one minute).
"""
import datetime as dt
import os

import numpy as np

DATA = r"D:\market-dynamics-research\data\crypto_bookdepth"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)
MS_DAY = 86_400_000


def utc(ms):
    return dt.datetime.fromtimestamp(int(ms) / 1000.0, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def load_perp(sym):
    z = np.load(os.path.join(DATA, f"{sym}_perp_1m.npz"), allow_pickle=False)
    return {k: z[k] for k in ("open_ms", "open", "high", "low", "close", "volume", "taker_buy", "count")}


def build(sym):
    """Return dict with proxies and full accounting of every excluded row."""
    d = load_perp(sym)
    t = d["open_ms"]
    n = len(t)
    vol, tb, cnt, c = d["volume"], d["taker_buy"], d["count"], d["close"]
    prev_ok_time = np.r_[False, np.diff(t) == 60_000]                # bar t-1 exists exactly one minute earlier
    filler = (vol == 0) | (cnt <= 1)
    prev_filler = np.r_[True, filler[:-1]]
    ret = np.full(n, np.nan)
    ret[1:] = np.log(c[1:] / c[:-1])
    valid = prev_ok_time & (~filler) & (~prev_filler)
    x = 2.0 * tb - vol
    hlc3 = (d["high"] + d["low"] + d["close"]) / 3.0
    acct = {
        "rows": int(n),
        "first_row_no_previous_bar": int((~prev_ok_time).sum()),
        "gap_rows_(previous_bar_not_60s_earlier)": int((~prev_ok_time).sum() - 1),
        "filler_rows_volume0_or_count_le1": int(filler.sum()),
        "filler_volume0": int((vol == 0).sum()),
        "filler_count_le1_volume_gt0": int(((cnt <= 1) & (vol > 0)).sum()),
        "rows_after_a_filler_row_(return_spans_>1min)_not_itself_filler": int((prev_filler & ~filler & prev_ok_time).sum()),
        "valid_rows": int(valid.sum()),
        "excluded_total": int((~valid).sum()),
        "exact_zero_return_rows_among_valid": int((valid & (ret == 0)).sum()),
        "exact_zero_flow_rows_among_valid": int((valid & (x == 0)).sum()),
    }
    return {"t": t, "y": ret, "x": x, "x_usd": x * hlc3, "vol": vol, "count": cnt, "close": c,
            "valid": valid, "filler": filler, "acct": acct}


def day_index(t):
    return (t // MS_DAY).astype(np.int64)


def year_of(t):
    return t.astype("datetime64[ms]").astype("datetime64[Y]").astype(int) + 1970


# ------------------------------------------------------------------ sufficient statistics
# per (day, regime): n, sum y, sum x, sum yy, sum xy, sum xx   (y = return, x = flow)
STAT_NAMES = ("n", "Sy", "Sx", "Syy", "Sxy", "Sxx")


def daily_stats(day, reg, y, x, nreg, ndays):
    """day: int day index from 0, reg: int regime label (-1 = not in any regime), y, x float arrays (valid rows only)."""
    m = reg >= 0
    key = day[m] * nreg + reg[m]
    ym, xm = y[m], x[m]
    out = np.zeros((ndays * nreg, 6))
    size = ndays * nreg
    out[:, 0] = np.bincount(key, minlength=size)
    out[:, 1] = np.bincount(key, weights=ym, minlength=size)
    out[:, 2] = np.bincount(key, weights=xm, minlength=size)
    out[:, 3] = np.bincount(key, weights=ym * ym, minlength=size)
    out[:, 4] = np.bincount(key, weights=ym * xm, minlength=size)
    out[:, 5] = np.bincount(key, weights=xm * xm, minlength=size)
    return out.reshape(ndays, nreg, 6)


def moments_from_stats(S):
    """S: (..., nreg, 6) summed stats -> means (..., nreg, 2) [y, x] and covariance (..., nreg, 2, 2) with order (y, x)."""
    n = S[..., 0]
    my = S[..., 1] / n
    mx = S[..., 2] / n
    vyy = S[..., 3] / n - my * my
    vxy = S[..., 4] / n - my * mx
    vxx = S[..., 5] / n - mx * mx
    corr = n / (n - 1.0)                                          # unbiased scaling
    mean = np.stack([my, mx], axis=-1)
    cov = np.stack([np.stack([vyy, vxy], -1), np.stack([vxy, vxx], -1)], -2) * corr[..., None, None]
    return n, mean, cov


# ------------------------------------------------------------------ Rigobon identification helpers
# Model in (y, x) order:  y = b x + eta_r ,  x = c y + eta_f ;  A [y, x]^T = [eta_r, eta_f]^T,
# A = [[1, -b], [-c, 1]] ;  Sigma_s = A^{-1} D_s A^{-T},  D_s = diag(tau_r_s^2, tau_f_s^2).

def rigobon_eig2(cov1, cov2):
    """Exactly identified S = 2 solution from the generalised eigenproblem of Sigma1^{-1} Sigma2.
    Returns dict with b, c, bc, the two generalised eigenvalues (= structural variance ratios of the two shocks,
    price-equation shock first) and the labelling chosen by the stability condition |bc| < 1.
    Returns None if the eigenvalues are complex or no labelling satisfies |bc| < 1."""
    M = np.linalg.solve(cov1, cov2)
    w, V = np.linalg.eig(M)
    if np.iscomplexobj(w) and np.max(np.abs(w.imag)) > 1e-12:
        return None
    w, V = np.real(w), np.real(V)
    # eigenvectors are (v_y, v_x) with A^T columns: price-eq row of A = (1, -b), flow-eq row = (-c, 1)
    e1, e2 = V[:, 0], V[:, 1]
    if abs(e1[0]) < 1e-300 or abs(e2[1]) < 1e-300 or abs(e2[0]) < 1e-300 or abs(e1[1]) < 1e-300:
        return None
    # labelling L1: e1 is the price equation, e2 the flow equation
    b1, c1 = -e1[1] / e1[0], -e2[0] / e2[1]
    # labelling L2: e2 is the price equation, e1 the flow equation
    b2, c2 = -e2[1] / e2[0], -e1[0] / e1[1]
    cands = [(b1, c1, w[0], w[1]), (b2, c2, w[1], w[0])]
    ok = [cd for cd in cands if abs(cd[0] * cd[1]) < 1.0]
    if len(ok) != 1:
        return None
    b, c, lam_r, lam_f = ok[0]
    return {"b": float(b), "c": float(c), "bc": float(b * c), "lam_price_shock": float(lam_r), "lam_flow_shock": float(lam_f)}


def eig_gap(cov1, cov2):
    """Generalised eigenvalues of Sigma1^{-1} Sigma2 (structural variance ratios), returned sorted, and log-gap."""
    M = np.linalg.solve(cov1, cov2)
    w = np.linalg.eigvals(M)
    if np.iscomplexobj(w):
        return None
    w = np.sort(np.real(w))
    return float(w[0]), float(w[1]), float(np.log(w[1]) - np.log(w[0]))


def rigobon_ls(covs, start=None):
    """Least-squares Rigobon fit for S >= 2 regimes: parameters (b, c, tau_r^2_s, tau_f^2_s), residuals on the 3S
    covariance elements scaled by each regime's mean variance.  Start from the S=2 eigen solution of the first
    and last regime when available.  Returns dict or None."""
    from scipy.optimize import least_squares
    S = len(covs)
    scale = np.array([0.5 * (cv[0, 0] + cv[1, 1]) for cv in covs])

    def res(th):
        b, c = th[0], th[1]
        su, sv = th[2:2 + S], th[2 + S:]
        g = 1 - b * c
        out = []
        for s in range(S):
            # Sigma in (y, x) order: Var y = (su + b^2 sv)/g^2, Cov = (c su + b sv)/g^2, Var x = (c^2 su + sv)/g^2
            out += [((su[s] + b * b * sv[s]) / g**2 - covs[s][0, 0]) / scale[s],
                    ((c * su[s] + b * sv[s]) / g**2 - covs[s][0, 1]) / scale[s],
                    ((c * c * su[s] + sv[s]) / g**2 - covs[s][1, 1]) / scale[s]]
        return np.array(out)

    starts = []
    if start is not None:
        starts.append(start)
    e = rigobon_eig2(covs[0], covs[-1])
    if e is not None:
        starts.append((e["b"], e["c"]))
    starts += [(0.0, 0.0)]
    best = None
    for b0, c0 in starts:
        g0 = 1 - b0 * c0
        x0 = np.concatenate([[b0, c0], [cv[0, 0] * 0.5 for cv in covs], [cv[1, 1] * 0.5 for cv in covs]])
        lo = np.concatenate([[-50, -50], np.full(2 * S, 1e-30)])
        hi = np.concatenate([[50, 50], np.full(2 * S, np.inf)])
        try:
            r = least_squares(res, x0, bounds=(lo, hi), x_scale="jac", xtol=1e-12, ftol=1e-12, gtol=1e-12, max_nfev=400)
        except Exception:
            continue
        if abs(r.x[0] * r.x[1]) >= 0.999:
            continue
        if best is None or r.cost < best.cost:
            best = r
    if best is None:
        return None
    return {"b": float(best.x[0]), "c": float(best.x[1]), "bc": float(best.x[0] * best.x[1]),
            "resid_rms": float(np.sqrt(np.mean(best.fun**2))), "tau_r2": best.x[2:2 + S].tolist(),
            "tau_f2": best.x[2 + S:].tolist()}


def mean_map_pq(b, c, mean, cov):
    """Proposition D pipeline given (b, c): (p, q) from the differences of regime means of the FIRST and LAST regime in
    the (y, x) order used here.  Curvature is in the note's convention  y = b x + p x^2 + ...,  x = c y + q y^2 + ...
        E[x|s] = (c p Vx_s + q Vy_s)/g ,   E[y|s] = (p Vx_s + b q Vy_s)/g .
    mean: (S,2) [y, x];  cov: (S,2,2) in (y, x) order.  Uses regimes 0 and S-1.  Returns (p, q)."""
    g = 1 - b * c
    dEy, dEx = mean[-1][0] - mean[0][0], mean[-1][1] - mean[0][1]
    dVy, dVx = cov[-1][0, 0] - cov[0][0, 0], cov[-1][1, 1] - cov[0][1, 1]
    Mm = np.array([[c * dVx, dVy], [dVx, b * dVy]])
    p, q = np.linalg.solve(Mm, g * np.array([dEx, dEy]))
    return float(p), float(q)
