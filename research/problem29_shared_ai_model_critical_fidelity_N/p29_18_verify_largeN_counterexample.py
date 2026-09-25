"""p29_18: independent verification (no Bernstein formula, no closed form, no z-parametrisation) of the N = 81 monotone-payoff array found by the p29_15 ES,
for which {rho : F(rho) > 0} is NOT an up-set.  Drift by dynamic-programming convolution of Bernoulli draws (float64 numpy on a fine theta grid, then multiprecision
mpmath at two rho values).  Also checks (D), (P), (Mon) on the array exactly."""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
import ctypes
try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
import numpy as np
from mpmath import mp, mpf
mp.dps = 25
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "results", "15_threshold_payoffs_upset_hunt.json")))["phase2"]
N = d["N"]
piH = np.array(d["piH"]); piL = np.array(d["piL"])
n = N - 1
print("N =", N, "| (D) L>H everywhere:", bool(np.all(piL > piH)), "| (P) Pi_H(n) > Pi_L(0):", bool(piH[-1] > piL[0]),
      "| (Mon) H nondecreasing:", bool(np.all(np.diff(piH) >= 0)), "L nondecreasing:", bool(np.all(np.diff(piL) >= 0)), flush=True)


def dist_rivals(u):
    dp = np.zeros(n + 1); dp[0] = 1.0
    for _ in range(n):
        new = dp * (1 - u)
        new[1:] += dp[:-1] * u
        dp = new
    return dp


def drift_np(theta, rho):
    numH = numL = pH = pL = 0.0
    for pm, u in ((theta, rho), (1 - theta, 1 - rho)):
        dp = dist_rivals(u)
        numH += pm * u * float(np.dot(dp, piH)); pH += pm * u
        numL += pm * (1 - u) * float(np.dot(dp, piL)); pL += pm * (1 - u)
    return numH / pH - numL / pL


TH = np.linspace(0.002, 0.998, 500)
res = {}
for rho in (0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.98):
    v = np.array([drift_np(float(t), rho) for t in TH])
    i = int(np.argmax(v))
    lo, hi = TH[max(i - 1, 0)], TH[min(i + 1, len(TH) - 1)]
    for _ in range(40):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if drift_np(float(m1), rho) < drift_np(float(m2), rho):
            lo = m1
        else:
            hi = m2
    F = drift_np(float(0.5 * (lo + hi)), rho)
    res[rho] = (F, 0.5 * (lo + hi))
    print(f"float64 DP: rho={rho:.2f}  F={F:+.5f}  argmax theta={0.5*(lo+hi):.4f}", flush=True)

# multiprecision confirmation at two points
def drift_mp(theta, rho):
    th, rh = mpf(theta), mpf(rho)
    numH = numL = pH = pL = mpf(0)
    for pm, u in ((th, rh), (1 - th, 1 - rh)):
        dp = [mpf(1)] + [mpf(0)] * n
        for _ in range(n):
            new = [dp[k] * (1 - u) + (dp[k - 1] * u if k > 0 else mpf(0)) for k in range(n + 1)]
            dp = new
        numH += pm * u * sum(dp[k] * mpf(float(piH[k])) for k in range(n + 1)); pH += pm * u
        numL += pm * (1 - u) * sum(dp[k] * mpf(float(piL[k])) for k in range(n + 1)); pL += pm * (1 - u)
    return numH / pH - numL / pL

t0 = time.time()
for rho in ("0.85", "0.90"):
    th0 = res[float(rho)][1]
    lo, hi = mpf(th0) - mpf("0.01"), mpf(th0) + mpf("0.01")
    for _ in range(30):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if drift_mp(m1, rho) < drift_mp(m2, rho):
            lo = m1
        else:
            hi = m2
    print(f"mpmath (25 digits) near the float argmax: rho={rho}  F={mp.nstr(drift_mp((lo+hi)/2, rho), 8)}  theta={mp.nstr((lo+hi)/2, 6)}  [{time.time()-t0:.0f}s]", flush=True)
json.dump({str(k): v for k, v in res.items()}, open(os.path.join(HERE, "results", "18_verify_largeN_counterexample.json"), "w"), indent=1)
