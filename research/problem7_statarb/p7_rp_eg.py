"""
A fast Engle-Granger p-value, bit-checked against statsmodels.tsa.stattools.coint.

statsmodels' coint costs ~77 ms on a 17 520-bar window, which is fine for the
1 026 real-data calls but not for the ~10^5 calls needed to measure the SAME
gate's pass rate under exact Model M (the diagnostic that decides whether the
real data's low G7 pass rate means decayed cointegration or merely low
Engle-Granger power at these kappa).  This rebuilds the identical computation
from normal equations: OLS of y on (1, x); then ADF of the residual with
`regression="n"`, `maxlag` lags, `autolag=None`; then MacKinnon's p-value at
N = 2 with the cointegrating regression's own trend.
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from statsmodels.tsa.adfvalues import mackinnonp


def eg_pvalue(y, x, maxlag=24, trend="c"):
    y = np.asarray(y, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    xc = x - x.mean()
    b = float(xc @ (y - y.mean())) / float(xc @ xc)
    r = y - b * x
    r = r - r.mean()
    dr = np.diff(r)
    k = maxlag
    m = dr.size - k
    # design: [ r_{t-1} , dr_{t-1} ... dr_{t-k} ] ,  response dr_t , no constant
    Z = np.empty((m, k + 1))
    Z[:, 0] = r[k:-1]
    if k:
        lags = sliding_window_view(dr[:-1], k)[-m:]        # rows: dr_{t-k..t-1}
        Z[:, 1:] = lags[:, ::-1]
    yv = dr[k:]
    G = Z.T @ Z
    rhs = Z.T @ yv
    try:
        coef = np.linalg.solve(G, rhs)
        Gi = np.linalg.inv(G)
    except np.linalg.LinAlgError:                            # pragma: no cover
        return np.nan
    e = yv - Z @ coef
    s2 = float(e @ e) / (m - (k + 1))
    se = np.sqrt(s2 * Gi[0, 0])
    tstat = coef[0] / se
    return float(mackinnonp(tstat, regression=trend, N=2)), float(tstat)


def selftest():
    import os
    import sys
    import time

    from statsmodels.tsa.stattools import coint
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from p7_rp_real import load_pair
    rng = np.random.default_rng(7)
    worst_p = worst_t = 0.0
    tsm = tfa = 0.0
    for A, B in (("IOSTUSDT", "KSMUSDT"), ("ADAUSDT", "XTZUSDT"),
                 ("AVAXUSDT", "NEARUSDT")):
        _, PA, PB = load_pair(A, B)
        for _ in range(12):
            e = int(rng.integers(20000, PA.size - 700))
            for w in (17520, 5376):
                a = e - w
                t0 = time.time()
                p1 = float(coint(PA[a:e], PB[a:e], trend="c", maxlag=24,
                                 autolag=None)[1])
                t1 = float(coint(PA[a:e], PB[a:e], trend="c", maxlag=24,
                                 autolag=None)[0])
                tsm += time.time() - t0
                t0 = time.time()
                p2, t2 = eg_pvalue(PA[a:e], PB[a:e])
                tfa += time.time() - t0
                worst_p = max(worst_p, abs(p1 - p2))
                worst_t = max(worst_t, abs(t1 - t2) / max(abs(t1), 1e-12))
    print(f"max |p_sm - p_fast| = {worst_p:.3e}")
    print(f"max rel |t_sm - t_fast| = {worst_t:.3e}")
    print(f"statsmodels {tsm/72*1e3:.1f} ms/call ; fast {tfa/72*1e3:.1f} ms/call "
          f"({tsm/max(tfa,1e-9):.1f}x)")
    return worst_p < 1e-10 and worst_t < 1e-10


if __name__ == "__main__":
    import sys
    sys.exit(0 if selftest() else 1)
