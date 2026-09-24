"""Problem 27, independent-referee round (2026-09-25): my own recomputation of the numerics the referee disputed.

Reads only results/p27_real_data_check.json (no raw data, no network). Light: < 1 s, tiny memory.
Three checks:
 (1) Corollary guard.  Theorem 1(a) gives F >= min{T/64, c_a T^d}.  c_a T^d <= T/64  <=>  T^{eps/(1+2eps)} >= 64 c_a.
     Closed form: 64 c_a = 2^{(1+4eps)/(1+2eps)}, hence the threshold is T >= 2^{4+1/eps}.  Checked by brute force over integers.
 (2) Real-data headline sensitivity to partial calendar years (XAUUSD 2026 = Jan-Jun only; BTCUSDT 2018 = Aug-Dec, 2026 = Jan-Aug):
     scale max/min, max/median, and the Hill heterogeneity Q (same formula as p27_real_data_check.py: inverse-variance weighted
     Cochran Q on the per-year Hill(5%) estimates with the per-year block-bootstrap SEs stored in the JSON), full-years-only.
 (3) Exponent difference between the proved RMETC rate and the standard restart rate  Upsilon^{1/3} T^{2/3}  at eps = 1.
"""
import os
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "1"
try:                                    # BelowNormal priority on Windows
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
import json
import numpy as np
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))


def c_a(e):
    return 8.0 ** (-e / (1 + 2 * e)) * 32.0 ** (-(1 + e) / (1 + 2 * e))


def part1():
    print("=== (1) Corollary guard: smallest T0 with c_a T^d <= T/64 for all T >= T0 ===")
    Ts = np.arange(2, 400001, dtype=np.float64)
    for e in (1.0, 0.5, 0.25, 0.1):
        d = (1 + e) / (1 + 2 * e)
        ok = c_a(e) * Ts ** d <= Ts / 64.0          # monotone in T (T^{1-d} increasing), so a single crossing
        first_ok = int(Ts[np.argmax(ok)]) if ok.any() else None
        assert ok[np.argmax(ok):].all()
        print("eps %.2f  d %.4f  c_a %.5f  64*c_a %.4f  closed form 2^{(1+4eps)/(1+2eps)} = %.4f  |  T0 closed form 2^{4+1/eps} = %.1f  brute-force T0 = %s"
              % (e, d, c_a(e), 64 * c_a(e), 2 ** ((1 + 4 * e) / (1 + 2 * e)), 2 ** (4 + 1 / e), first_ok))


def cochran_q(h, se):
    h = np.asarray(h, float); se = np.asarray(se, float)
    w = 1.0 / se ** 2
    hb = np.sum(h * w) / np.sum(w)
    q = float(np.sum(w * (h - hb) ** 2)); df = len(h) - 1
    return q, df, float(chi2.sf(q, df))


def part2():
    print("\n=== (2) Real-data headline sensitivity to partial years (per-year rows of results/p27_real_data_check.json) ===")
    d = json.load(open(os.path.join(HERE, "results", "p27_real_data_check.json")))
    drop = {"XAUUSD": {"2026"}, "BTCUSDT": {"2018", "2026"}}
    for name in ("XAUUSD", "BTCUSDT"):
        yrs = d[name]["years"]
        lab = [str(y["regime"]) for y in yrs]
        n = [y["n"] for y in yrs]
        sc = np.array([y["scale_e0.5"] for y in yrs])
        h = [y["hill_5pct"] for y in yrs]; se = [y["hill_5pct_boot_se"] for y in yrs]
        print("\n%s per-year: " % name + "; ".join("%s n=%d scale=%.6f hill=%.2f+-%.2f" % (l, k, s, a, b) for l, k, s, a, b in zip(lab, n, sc, h, se)))
        q, df, p = cochran_q(h, se)
        print("  ALL years   : scale max/min %.3f (max %s, min %s)  max/median %.3f  |  Hill Q %.2f (df %d) p %.4g   [note: 2.50 / 2.14 / 16.8 / 0.010 (XAU), 2.16 / 1.41 / 29.9 / 2e-4 (BTC)]"
              % (sc.max() / sc.min(), lab[int(sc.argmax())], lab[int(sc.argmin())], sc.max() / np.median(sc), q, df, p))
        keep = [i for i, l in enumerate(lab) if l not in drop[name]]
        s2 = sc[keep]; h2 = [h[i] for i in keep]; e2 = [se[i] for i in keep]
        q2, df2, p2 = cochran_q(h2, e2)
        print("  FULL years %s: scale max/min %.3f (max %.6f, min %.6f)  max/median %.3f (median %.6f)  |  Hill range %.2f-%.2f  Q %.2f (df %d) p %.4g"
              % ([lab[i] for i in keep], s2.max() / s2.min(), s2.max(), s2.min(), s2.max() / np.median(s2), np.median(s2), min(h2), max(h2), q2, df2, p2))
    x = d["XAUUSD"]["years"]
    a, b = x[0]["scale_e0.5"], x[3]["scale_e0.5"]
    print("\nreferee's rounded-log check: 0.00201/0.00136 = %.3f ; unrounded 2020 %.6f / 2023 %.6f = %.3f" % (0.00201 / 0.00136, a, b, a / b))
    y26 = x[-1]
    print("XAU 2026: n %d, scale %.6f, scale with top-1 |r|^1.5 term dropped %.6f (ratio %.3f) -> the high 2026 scale is not a single-bar artefact"
          % (y26["n"], y26["scale_e0.5"], y26["scale_e0.5_drop_top1"], y26["scale_e0.5_drop_top1"] / y26["scale_e0.5"]))


def part3():
    print("\n=== (3) eps = 1: exponent of T in RMETC rate Upsilon^{1/4} T^{3/4} vs standard restart rate Upsilon^{1/3} T^{2/3}, Upsilon = T^beta ===")
    for beta in (0.0, 0.1, 0.25, 1 / 3, 0.5, 0.75, 1.0):
        R = (3 + beta) / 4; RU = (2 + beta) / 3
        print("beta %.3f  R %.4f  restart %.4f  diff %.4f  (1-beta)/12 = %.4f" % (beta, R, RU, R - RU, (1 - beta) / 12))


if __name__ == "__main__":
    part1(); part2(); part3()
