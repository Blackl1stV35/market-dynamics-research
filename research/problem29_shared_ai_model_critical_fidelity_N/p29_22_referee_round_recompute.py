"""p29_22 (referee round 2026-09-25): fresh recomputation of the few numbers where the independent referee's figures differed slightly
from the note's, or where the note's wording was loose.  Nothing here changes a theorem or an earlier number; it only settles the comparisons.
Fresh code (only p29_common.start / save_json are reused; the mathematics below is re-typed, not imported).

A. Var(R_N | theta) for the additive class (Table 1, r = 1.5, rho = 0.85) at the ROUNDED thetas of the note (0.154, 0.5, 0.846) AND at the exact
   separatrices theta_pm = 1/2 +- (1/2) sqrt(1-s); N = 2, 6, 26, 2000 and the N -> infinity limit theta(1-theta) delta^2.  The referee's 26.41 at N = 2
   used the exact theta_+ = 0.84626, the note's 26.40 used the rounded 0.846.
B. B8 convergence check: N (rho_c(N) - rho_inf) for exact-logit family A (pH, pL, c) = (1.3, 1.0, 1) at N = 100, 400, 800, with rho_c from a direct
   numerical maximisation over theta of the three-number drift (NOT the closed form (3)); and family B (1.6, 1.2, v = 1) rho_c(N), N = 2, 3, 4, 6, 10.
C. Example-2 Monte Carlo (paper's Figure 3; N = 2, rho = 0.85, r = 1.5, theta0 = 1/2, alpha = 1, beta = 2/3, 1000 steps), 20000 paths (5000 for b = 64),
   NEW seed, classification theta_T > 1/2; plus the exact binomial probability that a 20-path sample would show <= 3 collusive paths.
One python process, BelowNormal priority, single-threaded numpy, small memory."""
from p29_common import *
import numpy as np
from scipy.stats import binom

start("p29_22")
out = {}
r, rho = 1.5, 0.85

# ------------------------------------------------------------------ A
def score_var(N, theta):
    n = N - 1
    m = np.arange(n + 1)
    piH = r + r * m / n
    piL = 2 + r * m / n
    pH = theta * rho + (1 - theta) * (1 - rho)
    pL = 1 - pH
    k = np.arange(N + 1)
    RH = np.where(k >= 1, k * piH[np.clip(k - 1, 0, n)] / pH, 0.0)
    RL = np.where(k <= n, (N - k) * piL[np.clip(k, 0, n)] / pL, 0.0)
    R = (RH - RL) / N
    pk = theta * binom.pmf(k, N, rho) + (1 - theta) * binom.pmf(k, N, 1 - rho)
    mean = float(pk @ R)
    return float(pk @ R**2 - mean**2), mean

def var_limit(theta):
    pH = theta * rho + (1 - theta) * (1 - rho)
    pL = 1 - pH
    def v(q):
        return q * (r + r * q) / pH - (1 - q) * (2 + r * q) / pL
    delta = v(rho) - v(1 - rho)
    return theta * (1 - theta) * delta**2

s = 2 * (2 - r) * rho * (1 - rho) / ((r - 1) * (2 * rho - 1)**2)
th_minus, th_plus = 0.5 - 0.5 * np.sqrt(1 - s), 0.5 + 0.5 * np.sqrt(1 - s)
print(f"s = {s:.6f}  theta_- = {th_minus:.6f}  theta_+ = {th_plus:.6f}", flush=True)
A = {}
for label, ths in (("rounded (note)", (0.154, 0.5, 0.846)), ("exact separatrices", (th_minus, 0.5, th_plus))):
    A[label] = {}
    for N in (2, 6, 26, 2000):
        A[label][f"N={N}"] = [score_var(N, th)[0] for th in ths]
    A[label]["N=inf"] = [var_limit(th) for th in ths]
    print(f"Var(R_N | theta), theta = {[round(float(t), 5) for t in ths]}   [{label}]", flush=True)
    for key, vals in A[label].items():
        print("   %-8s %s" % (key, "  ".join("%.4f" % x for x in vals)), flush=True)
sd = lambda v: v ** 0.5
print("sd ratio at theta_-: sd(N=inf)/sd(N=2) = %.4f  (sd %.4f -> %.4f)" % (
    sd(A["exact separatrices"]["N=inf"][0]) / sd(A["exact separatrices"]["N=2"][0]),
    sd(A["exact separatrices"]["N=2"][0]), sd(A["exact separatrices"]["N=inf"][0])), flush=True)
print("max |E[R_N] - Delta| over these N is tested in p29_06; here mean(N=2, theta_-) =", score_var(2, th_minus)[1], flush=True)
out["A"] = A

# ------------------------------------------------------------------ B
def three(piH, piL, q_hi, q_lo):
    n = len(piH) - 1
    m = np.arange(n + 1)
    hi, lo = binom.pmf(m, n, q_hi), binom.pmf(m, n, q_lo)
    BH_hi, BH_lo, BL_hi, BL_lo = piH @ hi, piH @ lo, piL @ hi, piL @ lo
    return BH_lo - BL_lo, BH_hi - BH_lo, BL_hi - BL_lo          # D0, a, b

def F_numeric(D0, a, b, rho_):
    """max over theta in [0,1] of D0 + wH a - wL b, numerically (grid then golden section); no closed form."""
    th = np.linspace(1e-6, 1 - 1e-6, 4001)
    pH = th * rho_ + (1 - th) * (1 - rho_)
    wH = th * rho_ / pH
    wL = th * (1 - rho_) / (1 - pH)
    f = D0 + wH * a - wL * b
    i = int(np.argmax(f))
    lo, hi = th[max(i - 1, 0)], th[min(i + 1, len(th) - 1)]
    g = lambda x: D0 + (x * rho_ / (x * rho_ + (1 - x) * (1 - rho_))) * a - (x * (1 - rho_) / (x * (1 - rho_) + (1 - x) * rho_)) * b
    gr = (5 ** 0.5 - 1) / 2
    for _ in range(80):
        c1, c2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
        if g(c1) > g(c2):
            hi = c2
        else:
            lo = c1
    return max(float(f[i]), g(0.5 * (lo + hi)), D0, D0 + a - b)

def first_crossing(Ffun, lo=0.505, hi=0.9995, ngrid=1500):
    grid = np.linspace(lo, hi, ngrid)
    prev = None
    for g in grid:
        if Ffun(g) > 0:
            if prev is None:
                return None
            a_, b_ = prev, g
            for _ in range(60):
                mid = 0.5 * (a_ + b_)
                if Ffun(mid) > 0:
                    b_ = mid
                else:
                    a_ = mid
            return 0.5 * (a_ + b_)
        prev = g
    return None

def familyA(pH, pL, c, N):
    eH, eL = np.exp(-pH), np.exp(-pL)
    KH, KL = pH * eH, pL * eL
    n = N - 1
    m = np.arange(n + 1)
    base = c + (m * eH + (n - m) * eL) / N
    return KH / (base + eH / N), KL / (base + eL / N)

def familyB(pH, pL, v, N):
    eH, eL = np.exp(-pH), np.exp(-pL)
    KH, KL = pH * eH, pL * eL
    n = N - 1
    m = np.arange(n + 1)
    base = v + m * eH + (n - m) * eL
    return KH / (base + eH), KL / (base + eL)

def rho_c_of(arrfun, N):
    piH, piL = arrfun(N)
    assert np.all(piL > piH) and piH[-1] > piL[0], "(D),(P) fail"
    def Ff(rho_):
        D0, a, b = three(piH, piL, rho_, 1 - rho_)
        return F_numeric(D0, a, b, rho_)
    return first_crossing(Ff)

# mean-field limit of family A (pH, pL, c) = (1.3, 1.0, 1)
pH_, pL_, c_ = 1.3, 1.0, 1.0
eH, eL = np.exp(-pH_), np.exp(-pL_)
KH, KL = pH_ * eH, pL_ * eL
phiH = lambda x: KH / (c_ + x * eH + (1 - x) * eL)
phiL = lambda x: KL / (c_ + x * eH + (1 - x) * eL)
def F_inf(rho_):
    D0 = phiH(1 - rho_) - phiL(1 - rho_)
    a = phiH(rho_) - phiH(1 - rho_)
    b = phiL(rho_) - phiL(1 - rho_)
    return F_numeric(D0, a, b, rho_)
rho_inf = first_crossing(F_inf)
print(f"\nB. family A (1.3, 1.0, c=1): rho_inf = {rho_inf:.12f}", flush=True)
B = {"rho_inf": rho_inf, "A_X": {}}
X = {}
for N in (100, 400, 800):
    rc = rho_c_of(lambda NN: familyA(pH_, pL_, c_, NN), N)
    X[N] = N * (rc - rho_inf)
    B["A_X"][N] = {"rho_c": rc, "N(rho_c-rho_inf)": X[N]}
    print(f"   N = {N:4d}: rho_c = {rc:.10f}   N (rho_c - rho_inf) = {X[N]:+.5f}", flush=True)
L12 = (400 * X[400] - 100 * X[100]) / 300.0
L23 = (800 * X[800] - 400 * X[400]) / 400.0
print(f"   two-point 1/N extrapolation of N(rho_c - rho_inf): from (100,400) {L12:+.5f}, from (400,800) {L23:+.5f}  (note's B8 prediction -0.1662)", flush=True)
B["A_extrap"] = {"100_400": L12, "400_800": L23}
fb = []
for N in (2, 3, 4, 6, 10):
    fb.append(rho_c_of(lambda NN: familyB(1.6, 1.2, 1.0, NN), N))
print("   family B (1.6, 1.2, v=1) rho_c at N = 2, 3, 4, 6, 10:", [round(x, 4) for x in fb], flush=True)
B["B_rho_c"] = dict(zip([2, 3, 4, 6, 10], fb))
out["B"] = B

# ------------------------------------------------------------------ C
rng = np.random.default_rng(20260925)
TST = 1000
alpha, beta = 1.0, 2.0 / 3.0
def mc(b, R):
    z = np.zeros(R)
    for step in range(TST):
        theta = 1 / (1 + np.exp(-z))
        pH = theta * rho + (1 - theta) * (1 - rho)
        pL = 1 - pH
        # N = 2: k = number of H recommendations, payoff of an H-seller Pi(H;k-1), of an L-seller Pi(L;k); Table 1
        # k=0: both L, each earns 2 -> R = -(1/2)(2*2/pL) ; k=1: H earns r, L earns 2+r ; k=2: both H earn 2r
        R0 = -(2 * 2.0 / pL) / 2
        R1 = (1 * r / pH - 1 * (2 + r) / pL) / 2
        R2 = (2 * 2 * r / pH) / 2
        mode = rng.random((R, b)) < theta[:, None]
        q = np.where(mode, rho, 1 - rho)
        k = rng.binomial(2, q)
        Rv = np.where(k == 0, R0[:, None], np.where(k == 1, R1[:, None], R2[:, None]))
        z = z + alpha / (step + 1) ** beta * Rv.mean(axis=1)
    return 1 / (1 + np.exp(-z))
C = {}
for b, R in ((1, 20000), (4, 20000), (16, 20000), (64, 5000)):
    th = mc(b, R)
    p = float(np.mean(th > 0.5))
    se = (p * (1 - p) / R) ** 0.5
    C[b] = {"paths": R, "P(theta_T>1/2)": p, "se": se}
    print(f"\nC. Example 2, N=2, b={b:2d}: P(theta_T > 1/2) = {p:.4f}  (se {se:.4f}, {R} paths)   [paper: {dict([(1,.15),(4,.70),(16,.95),(64,1.0)])[b]} of 20 paths; note (2000 paths): {dict([(1,.386),(4,.651),(16,.889),(64,.992)])[b]}]", flush=True)
p1 = C[1]["P(theta_T>1/2)"]
tail = float(binom.cdf(3, 20, p1))
print(f"   exact P(<= 3 of 20 paths collusive | p = {p1:.3f}) = {tail:.4f}", flush=True)
C["tail_le3_of_20_at_b1"] = tail
out["C"] = C
save_json(out, os.path.join(RES, "22_referee_round_recompute.json"))
print("done", flush=True)
