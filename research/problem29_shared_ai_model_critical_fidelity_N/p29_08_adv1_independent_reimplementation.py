"""p29_08  ADVERSARIAL ROUND 1 (fresh code, fresh notation, fresh seeds; imports NOTHING from p29_common / p29_rc).
Independent route: the joint law of (own recommendation, number of rivals recommended H) is built by DYNAMIC-PROGRAMMING CONVOLUTION of
Bernoulli(u) draws (no Bernstein formula, no closed form, no z-parametrisation); the threshold is found by a theta-grid + ternary
refinement + rho bisection in multiprecision (mpmath).  Purpose: try to break (i) additive N-independence, (ii) the MF-logit non-monotone
sequence, (iii) the exact-logit 'down' example, (iv) the non-(Mon) re-crossing of F, (v) quadratic-class signs, (vi) the un-normalised closed form.
"""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
import ctypes
try:
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
from mpmath import mp, mpf, sqrt, exp
mp.dps = 25
HERE = os.path.dirname(os.path.abspath(__file__))


def drift(payH, payL, th, rho):
    """E[pi | S1=H] - E[pi | S1=L]; payH[m], payL[m] payoffs when m of the N-1 rivals recommended H."""
    n = len(payH) - 1
    th, rho = mpf(th), mpf(rho)
    num = {"H": mpf(0), "L": mpf(0)}
    prob = {"H": mpf(0), "L": mpf(0)}
    for pm, u in ((th, rho), (1 - th, 1 - rho)):       # (P(mode), P(a rival says H | mode)); mode H has u = rho, mode L has u = 1-rho
        dp = [mpf(1)] + [mpf(0)] * n                   # distribution of the number of rivals saying H, built by convolution
        for _ in range(n):
            new = [mpf(0)] * (n + 1)
            for k in range(n + 1):
                if dp[k] != 0:
                    new[k] += dp[k] * (1 - u)
                    if k + 1 <= n:
                        new[k + 1] += dp[k] * u
            dp = new
        for k in range(n + 1):
            num["H"] += pm * u * dp[k] * payH[k]
            prob["H"] += pm * u * dp[k]
            num["L"] += pm * (1 - u) * dp[k] * payL[k]
            prob["L"] += pm * (1 - u) * dp[k]
    return num["H"] / prob["H"] - num["L"] / prob["L"]


def F_max(payH, payL, rho, ngrid=90):
    best, arg = None, None
    for i in range(1, ngrid):
        t = mpf(i) / ngrid
        v = drift(payH, payL, t, rho)
        if best is None or v > best:
            best, arg = v, t
    lo, hi = max(arg - mpf(1) / ngrid, mpf(10)**-6), min(arg + mpf(1) / ngrid, 1 - mpf(10)**-6)
    for _ in range(40):                                # ternary refinement (drift is unimodal near its maximum)
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if drift(payH, payL, m1, rho) < drift(payH, payL, m2, rho):
            lo = m1
        else:
            hi = m2
    return drift(payH, payL, (lo + hi) / 2, rho), (lo + hi) / 2


def rho_c(payH, payL, ngrid_rho=45, iters=42):
    prev = None
    for i in range(1, ngrid_rho + 1):
        rho = mpf("0.5") + mpf("0.4999") * i / ngrid_rho
        if F_max(payH, payL, rho)[0] > 0:
            if prev is None:
                return None
            lo, hi = prev, rho
            for _ in range(iters):
                mid = (lo + hi) / 2
                if F_max(payH, payL, mid)[0] > 0:
                    hi = mid
                else:
                    lo = mid
            return (lo + hi) / 2
        prev = rho
    return None


def show(x, d=6):
    return "None" if x is None else mp.nstr(x, d)


res = {}
t0 = time.time()
r = mpf("1.5")

# T1: additive (pairwise-averaged Table 1), N = 2..8: same threshold to ~1e-11, equal to (1+sqrt((2-r)/r))/2
rows = []
for N in (2, 3, 4, 5, 8):
    n = N - 1
    payH = [r + r * mpf(m) / n for m in range(n + 1)]
    payL = [2 + r * mpf(m) / n for m in range(n + 1)]
    rc = rho_c(payH, payL)
    rows.append((N, show(rc, 14)))
    print("T1 N=%d rho_c=%s   (closed form %s)  [%.0fs]" % (N, show(rc, 14), mp.nstr((1 + sqrt((2 - r) / r)) / 2, 14), time.time() - t0), flush=True)
res["T1_additive"] = rows

# T2: mean-field logit, pH=1.3, pL=0.8, c=0.02 : is rho_c(N) non-monotone (N=2 > N=3 < N=4 < ...)?
def mf_logit(N, pH, pL, c):
    eH, eL = exp(-mpf(pH)), exp(-mpf(pL))
    KH, KL = mpf(pH) * eH, mpf(pL) * eL
    n = N - 1
    xs = [mpf(m) / n for m in range(n + 1)]
    return [KH / (mpf(c) + x * eH + (1 - x) * eL) for x in xs], [KL / (mpf(c) + x * eH + (1 - x) * eL) for x in xs]

rows = []
for N in (2, 3, 4, 5, 6, 8):
    pH_, pL_ = mf_logit(N, "1.3", "0.8", "0.02")
    assert all(a < b for a, b in zip(pH_, pL_)) and pH_[-1] > pL_[0]
    rc = rho_c(pH_, pL_)
    rows.append((N, show(rc, 8)))
    print("T2 MF-logit(1.3,0.8,0.02) N=%d rho_c=%s  [%.0fs]" % (N, show(rc, 8), time.time() - t0), flush=True)
res["T2_mf_logit_nonmonotone"] = rows

# T3: exact fixed-outside-option logit (family B), pH=1.6, pL=1.2, v=1.0
def logitB(N, pH, pL, v):
    eH, eL = exp(-mpf(pH)), exp(-mpf(pL))
    KH, KL = mpf(pH) * eH, mpf(pL) * eL
    n = N - 1
    base = [mpf(v) + m * eH + (n - m) * eL for m in range(n + 1)]
    return [KH / (b + eH) for b in base], [KL / (b + eL) for b in base]

rows = []
for N in (2, 3, 4, 6, 10):
    pH_, pL_ = logitB(N, "1.6", "1.2", "1.0")
    ok = all(a < b for a, b in zip(pH_, pL_)) and pH_[-1] > pL_[0]
    rc = rho_c(pH_, pL_) if ok else None
    rows.append((N, ok, show(rc, 8)))
    print("T3 logit-B(1.6,1.2,v=1) N=%d D&P=%s rho_c=%s  [%.0fs]" % (N, ok, show(rc, 8), time.time() - t0), flush=True)
res["T3_logitB_down"] = rows

# T4: an arbitrary (non-monotone) payoff array satisfying (D),(P) where F(rho) is positive on (0.6,0.86) and negative on (0.87,0.999)
_d = json.load(open(os.path.join(HERE, "results", "03_verified_recross_array_N7.json")))
piH, piL = _d["piH"], _d["piL"]          # full-precision array found by the hunt in p29_03 (float64 repr), saved before the p29_03 rerun
payH = [mpf(x) for x in piH]
payL = [mpf(x) for x in piL]
assert all(a < b for a, b in zip(payH, payL)) and payH[-1] > payL[0]
rows = []
for rho in ("0.55", "0.60", "0.70", "0.80", "0.85", "0.875", "0.90", "0.95", "0.99", "0.999", "0.99999", "0.9999999"):
    F, arg = F_max(payH, payL, mpf(rho), ngrid=120)
    rows.append((rho, show(F, 6), show(arg, 5)))
    print("T4 rho=%s  F=%s  argmax theta=%s" % (rho, show(F, 6), show(arg, 5)), flush=True)
res["T4_recross_nonMon"] = rows

# T5: quadratic class (C_H, C_L) = (0.3, 0) and (0, 0.3), r = 1.5
def quad(N, CH, CL):
    n = N - 1
    return [r + r * mpf(m) / n + mpf(CH) * (mpf(m) / n)**2 for m in range(n + 1)], [2 + r * mpf(m) / n + mpf(CL) * (mpf(m) / n)**2 for m in range(n + 1)]

rows = []
for (CH, CL) in (("0.3", "0"), ("0", "0.3")):
    seq = []
    for N in (2, 3, 5):
        pH_, pL_ = quad(N, CH, CL)
        seq.append((N, show(rho_c(pH_, pL_), 8)))
    rows.append(((CH, CL), seq))
    print("T5 quadratic (C_H,C_L)=", (CH, CL), seq, "[%.0fs]" % (time.time() - t0), flush=True)
res["T5_quadratic"] = rows

# T6: un-normalised additive class, closed form (1+sqrt((2-r)/(r(N-1))))/2
rows = []
for N in (2, 3, 4, 7):
    n = N - 1
    pH_ = [r + r * m for m in range(n + 1)]
    pL_ = [2 + r * m for m in range(n + 1)]
    rc = rho_c(pH_, pL_)
    rows.append((N, show(rc, 10), mp.nstr((1 + sqrt((2 - r) / (r * n))) / 2, 10)))
    print("T6 N=%d numeric %s closed form %s" % (N, rows[-1][1], rows[-1][2]), flush=True)
res["T6_unnormalised"] = rows
with open(os.path.join(HERE, "results", "08_adv1_independent_reimplementation.json"), "w") as f:
    json.dump(res, f, indent=1, default=str)
print("done in %.0fs" % (time.time() - t0))
