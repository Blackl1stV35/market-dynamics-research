"""Theory-corrected (hyper-rough Heston) autocovariance of DAILY realized variance.

This is the forecasting-relevant object implied by notes/problem2_hawkes_exponent_gap
/attempt1.md.  The key corrections that note establishes, and that this module honours:

  * For empirical Hawkes kernel exponents alpha in (0, 1/2] the SPOT variance does not
    exist (Prop. 1: the rescaled intensity degenerates into a sparse spike field), so
    there is no "local Hurst of volatility" to estimate.  Only the INTEGRATED variance
    X is an honest process -- i.e. only realized variance aggregated over a window is
    a legitimate observable.  We therefore work exclusively with daily RV.
  * H = alpha - 1/2 < 0 is NOT a Holder exponent; it is the exponent of the volatility
    two-point function gamma(u) ~ c_alpha u^{2H} (Prop. 3), which diverges on the
    diagonal.  Feeding H<0 into an fBm/RFSV kernel is exactly the error the note
    diagnoses.  The correct object is gamma itself.
  * gamma(u) = int_0^inf f(v) f(v+u) dv with f = f^{alpha,lambda} the Mittag-Leffler
    density (Laplace transform lambda/(lambda + z^alpha)).  Equivalently, gamma is the
    autocovariance of the stationary process with spectral density
        S(w) = |lambda/(lambda + (i w)^alpha)|^2,
    which is how we compute it here (the Mittag-Leffler power series is unusable for
    alpha < 1/2; the note used a spectral quadrature for the same reason).
  * Daily RV is the increment of X over a day, so its autocovariance is gamma
    convolved with the Fejer (triangular) kernel of the aggregation window:
        C(l) = (1/pi) int_0^inf S(w) * 2(1-cos w)/w^2 * cos(w l) dw     (Delta = 1 day)
    C(0) = Var, and the note's point-process "quantum noise" sigma_q^2 -- plus, in a
    real dataset, RV estimation error -- enters only at lag 0, as a nugget.

Everything below is scale-free: only the CORRELATIONS C(l)/C(0) are used, so the
overall level (Fbar/(mu* lambda)) never has to be calibrated.

Parameters of the model, all calibrated in-sample only:
    alpha  in (0,1)   Hawkes kernel tail exponent  (alpha <= 1/2 = hyper-rough)
    lambda > 0        mean-reversion scale of the Mittag-Leffler kernel, per day
    nugget in [0,1)   share of daily-RV variance that is lag-0-only noise
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "results", "hr_acf_cache.npz")

# frequency grid for the cosine transform: dw = 2*pi/M so that cos(w_j l) folds
# exactly onto an M-point real FFT (aliasing fold, then one rfft gives all lags)
_M = 4096
_DW = 2.0 * np.pi / _M
_WMAX = 600.0
_NW = int(_WMAX / _DW)

ALPHA_GRID = np.round(np.arange(0.05, 0.9601, 0.02), 4)
LOGLAM_GRID = np.round(np.arange(-4.0, 2.001, 0.10), 4)
MAXLAG = 200


def _C_of_lags(alpha, lam, maxlag=MAXLAG):
    """C(l), l = 0..maxlag, up to an irrelevant common factor."""
    w = (np.arange(1, _NW + 1)) * _DW          # skip w=0 (integrand -> finite, measure 0)
    wa = w ** alpha
    ca, sa = np.cos(np.pi * alpha / 2.0), np.sin(np.pi * alpha / 2.0)
    S = lam ** 2 / ((lam + wa * ca) ** 2 + (wa * sa) ** 2)
    K = 2.0 * (1.0 - np.cos(w)) / w ** 2       # Fejer kernel of the 1-day window
    g = S * K
    # alias-fold onto M points, then a single real FFT gives sum_j g_j cos(w_j l)
    npad = (-len(g)) % _M
    if npad:
        g = np.concatenate([g, np.zeros(npad)])
    folded = g.reshape(-1, _M).sum(axis=0)
    C = np.fft.rfft(folded).real * (_DW / np.pi)
    return C[:maxlag + 1]


def build_cache(force=False):
    """Precompute C(l)/C(0) on the (alpha, lambda) grid.  Data-independent."""
    if os.path.exists(CACHE) and not force:
        z = np.load(CACHE)
        return z["rho"], z["alpha"], z["loglam"]
    rho = np.empty((len(ALPHA_GRID), len(LOGLAM_GRID), MAXLAG + 1))
    for i, a in enumerate(ALPHA_GRID):
        for j, ll in enumerate(LOGLAM_GRID):
            C = _C_of_lags(a, 10.0 ** ll)
            rho[i, j] = C / C[0]
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    np.savez_compressed(CACHE, rho=rho, alpha=ALPHA_GRID, loglam=LOGLAM_GRID)
    return rho, ALPHA_GRID, LOGLAM_GRID


def level_to_log_acf(rho_lev, sig2):
    """Map a LEVEL autocorrelation of RV to the autocorrelation of log RV under the
    (empirically excellent) lognormal marginal:  for Y = exp(X),
        corr(Y_1,Y_2) = (exp(sig2 * r_log) - 1)/(exp(sig2) - 1).
    """
    cv2 = np.expm1(sig2)
    return np.log1p(np.clip(rho_lev, -0.999, None) * cv2) / sig2


def fit_hyperrough(x, nlags=120, nugget_grid=None, alpha_max=None):
    """Calibrate (alpha, lambda, nugget) to the empirical log-RV autocorrelation.

    x : 1-D array of log RV over the TRAINING window only.
    alpha_max : if given, restrict alpha <= alpha_max.  Setting alpha_max = 0.45
        confines the model to the *hyper-rough* regime that microstructure studies
        actually measure (Hardiman-Bouchaud alpha ~ 0.45; empirical range 0.15-0.45),
        which is the regime problem 2 is about.
    Returns dict with the fitted parameters and the fitted log-ACF (lags 0..MAXLAG).
    """
    rho_tab, ag, lg = build_cache()
    if alpha_max is not None:
        keep = ag <= alpha_max + 1e-9
        rho_tab, ag = rho_tab[keep], ag[keep]
    x = np.asarray(x, float)
    xc = x - x.mean()
    n = len(xc)
    denom = float(xc @ xc)
    emp = np.array([float(xc[:n - l] @ xc[l:]) / denom for l in range(nlags + 1)])
    sig2 = float(np.var(x))

    if nugget_grid is None:
        nugget_grid = np.arange(0.0, 0.90, 0.02)

    lev = rho_tab[:, :, :nlags + 1]                       # (A, L, lag)
    # nugget: rho_lev_with_noise(l>=1) = (1-nug) * rho_lev(l)
    best = (np.inf, None)
    for nug in nugget_grid:
        cand_lev = (1.0 - nug) * lev
        cand_log = level_to_log_acf(cand_lev, sig2)
        sse = ((cand_log[:, :, 1:] - emp[None, None, 1:]) ** 2).sum(axis=2)
        i, j = np.unravel_index(np.argmin(sse), sse.shape)
        if sse[i, j] < best[0]:
            best = (float(sse[i, j]), (i, j, float(nug)))
    i, j, nug = best[1]
    full_lev = (1.0 - nug) * rho_tab[i, j]
    full_lev[0] = 1.0
    acf_log = level_to_log_acf(full_lev, sig2)
    acf_log[0] = 1.0
    return {"alpha": float(ag[i]), "lam": float(10.0 ** lg[j]), "nugget": nug,
            "sse": best[0], "acf_log": acf_log, "emp_acf": emp, "sig2": sig2}


def gjr_hurst(x, lags=range(1, 31), q=2.0):
    """Apparent Hurst from the standard Gatheral-Jaisson-Rosenbaum pipeline on log RV:
    m(q,l) = mean |x_{t+l} - x_t|^q ;  slope of log m vs log l  = zeta_q ;  H = zeta_q/q.
    This is the estimator whose output the problem-2 note reconciles with alpha < 1/2.
    """
    x = np.asarray(x, float)
    ls, ms = [], []
    for l in lags:
        d = np.abs(x[l:] - x[:-l]) ** q
        ls.append(np.log(l))
        ms.append(np.log(d.mean()))
    A = np.vstack([np.ones(len(ls)), np.array(ls)]).T
    coef, *_ = np.linalg.lstsq(A, np.array(ms), rcond=None)
    return float(coef[1] / q)


if __name__ == "__main__":
    import time
    t0 = time.time()
    rho, a, l = build_cache(force=True)
    print(f"cache built {rho.shape} in {time.time()-t0:.1f}s")
    # sanity: small-u power law of gamma should reproduce the theory exponent 2*alpha-1
    for alpha in (0.10, 0.30, 0.45, 0.70):
        C = _C_of_lags(alpha, 1.0, maxlag=64)
        print(f"alpha={alpha}: rho(1)={C[1]/C[0]:.4f} rho(8)={C[8]/C[0]:.4f} "
              f"rho(32)={C[32]/C[0]:.4f}")
