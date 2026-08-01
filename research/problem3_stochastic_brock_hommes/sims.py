# Problem 3 (stochastic Brock-Hommes) -- numerical checks for notes/problem3_stochastic_brock_hommes/attempt1.md
#
# Pure stdlib (no numpy needed). Run:  python sims.py > results.txt
#
# Checks:
#  P1: Model N theory curves gamma(beta), kappa(beta) by quadrature (Gaussian eta).
#  P2: Model N simulation: Hill tail-index vs predicted kappa(beta); freezing check D=-1 at large |x|;
#      robustness of index to sigma_eps (Kesten index must not depend on additive-noise scale).
#  P3: Model D (canonical dollar-fitness BH98 + noise):
#      (a) g < R^2: bounded, thin tails (super-exponential): exceedance curve curvature + Hill drift.
#      (b) g > R^2, beta > 0: transience from a bubble-cone state; same start with beta = 0 collapses
#          (the beta-discontinuity at g in (R^2, 2R)).
#  P4: Model N instability window in beta when c0 > d (gamma(beta) > 0 on an interval).

import math, random, heapq

LOG2 = math.log(2.0)

def softplus(z):
    if z > 30.0: return z
    if z < -30.0: return math.exp(z)
    return math.log1p(math.exp(z))

def logG(z):  # log logistic
    return -softplus(-z)

def G(z):
    if z >= 0:
        return 1.0/(1.0 + math.exp(-z)) if z < 30 else 1.0
    e = math.exp(z)
    return e/(1.0+e)

# ---------- quadrature over eta ~ N(0,1) ----------
def gauss_grid(lo=-12.0, hi=12.0, n=24001):
    h = (hi-lo)/(n-1)
    zs, ws = [], []
    c = 1.0/math.sqrt(2*math.pi)
    for i in range(n):
        z = lo + i*h
        zs.append(z); ws.append(c*math.exp(-0.5*z*z)*h)
    s = sum(ws)
    ws = [w/s for w in ws]
    return zs, ws

ZS, WS = gauss_grid()

def gamma_beta(rho, beta, shift):
    # gamma(beta) = E log[rho*G(beta*(shift + eta))], shift = c0 - d (frozen branch)
    lr = math.log(rho)
    return sum(w*(lr + logG(beta*(shift+z))) for z, w in zip(ZS, WS))

def logE_Akappa(rho, beta, shift, kappa):
    # log E[(rho*G(beta*(shift+eta)))^kappa], computed stably via log-sum-exp
    lr = math.log(rho)
    terms = [kappa*(lr + logG(beta*(shift+z))) for z in ZS]
    m = max(terms)
    s = sum(w*math.exp(t-m) for t, w in zip(terms, WS))
    return m + math.log(s)

def kappa_beta(rho, beta, shift, kmax=500.0):
    # solve logE_Akappa = 0 in kappa > 0 (exists iff gamma<0 and P(A>1)>0)
    if gamma_beta(rho, beta, shift) >= 0: return None
    lo, hi = 1e-8, 1.0
    f = lambda k: logE_Akappa(rho, beta, shift, k)
    while f(hi) < 0:
        hi *= 2.0
        if hi > kmax: return float('inf')   # no root below kmax => extremely light tail
    for _ in range(200):
        mid = 0.5*(lo+hi)
        if f(mid) < 0: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)

# ---------- Hill estimator from top-order statistics ----------
def hill(top_sorted_desc, ks):
    out = {}
    n = len(top_sorted_desc)
    logs = [math.log(v) for v in top_sorted_desc if v > 0]
    for k in ks:
        if k+1 <= len(logs):
            m = sum(logs[:k])/k - logs[k]
            out[k] = (1.0/m if m > 0 else float('inf'))
    return out

# ---------- Model N simulation ----------
def sim_modelN(R, g, beta, d, c0, sig_eta, sig_eps, n, seed, topN=200000, freeze_thresh=25.0, cap=1e13):
    rho = g/R
    rng = random.Random(seed)
    gauss = rng.gauss
    x2 = x1 = x0 = 0.0   # x_{t-2}, x_{t-1}, x_t
    heap = []            # min-heap of top |x|
    hpush, hrep = heapq.heappush, heapq.heapreplace
    nfrozen = nlarge = 0
    escape_t = None
    # geometric threshold exceedance counts
    thr = [2.0**(j/2.0) for j in range(2, 61)]
    cnt = [0]*len(thr)
    for t in range(n):
        Darg = (x0 - R*x1)*x2
        D = -1.0 if Darg < 0 else (1.0 if Darg > 0 else 0.0)
        a = rho*G(beta*(d*D + c0 + sig_eta*gauss(0.0, 1.0)))
        xn = a*x0 + sig_eps*gauss(0.0, 1.0)
        x2, x1, x0 = x1, x0, xn
        ax = abs(xn)
        if ax > cap:
            escape_t = t
            break
        if min(abs(x0), abs(x1), abs(x2)) > freeze_thresh and x0*x1 > 0 and x1*x2 > 0:
            nlarge += 1
            if D == -1.0: nfrozen += 1
        if len(heap) < topN: hpush(heap, ax)
        elif ax > heap[0]: hrep(heap, ax)
        # exceedance counts (binary search unrolled: linear from top is fine, exceedances rare)
        if ax >= thr[0]:
            for j in range(len(thr)):
                if ax >= thr[j]: cnt[j] += 1
                else: break
    top = sorted(heap, reverse=True)
    return dict(top=top, freeze=(nfrozen, nlarge), escape=escape_t, thr=thr, cnt=cnt, n=n)

# ---------- Model D simulation (canonical BH98 dollar fitness + noise) ----------
def sim_modelD(R, g, beta, C, asig2, sig_eps, n, seed, x_init=(0.0,0.0,0.0), topN=100000, cap=1e10):
    rho = g/R
    rng = random.Random(seed)
    gauss = rng.gauss
    x0, x1, x2 = x_init   # x_t, x_{t-1}, x_{t-2}
    heap = []
    hpush, hrep = heapq.heappush, heapq.heapreplace
    thr = [2.0**(j/2.0) for j in range(2, 61)]
    cnt = [0]*len(thr)
    escape_t = None
    maxabs = 0.0
    for t in range(n):
        phi = (x0 - R*x1)*g*x2/asig2 + C
        n2 = G(beta*phi)
        xn = rho*n2*x0 + sig_eps*gauss(0.0, 1.0)
        x2, x1, x0 = x1, x0, xn
        ax = abs(xn)
        if ax > maxabs: maxabs = ax
        if ax > cap:
            escape_t = t
            break
        if len(heap) < topN: hpush(heap, ax)
        elif ax > heap[0]: hrep(heap, ax)
        if ax >= thr[0]:
            for j in range(len(thr)):
                if ax >= thr[j]: cnt[j] += 1
                else: break
    top = sorted(heap, reverse=True)
    return dict(top=top, escape=escape_t, thr=thr, cnt=cnt, maxabs=maxabs, n=n)

def print_tail(res, label):
    print(f"  [{label}] exceedance counts (M : count : log10 P(|x|>M)):")
    n = res['n']
    for M, c in zip(res['thr'], res['cnt']):
        if c > 0:
            print(f"    M={M:12.2f}  cnt={c:10d}  log10P={math.log10(c/n):8.3f}")

def main():
    random.seed(12345)

    # ============ P1: theory curves ============
    R, g = 1.5, 2.0
    rho = g/R
    d, c0 = 1.0, 0.8
    shift = c0 - d
    print("="*80)
    print(f"P1: Model N theory curves. R={R} g={g} rho=g/R={rho:.6f} R^2={R*R} d={d} c0={c0} eta~N(0,1)")
    p_inf = 0.5*math.erfc((d-c0)/math.sqrt(2.0))   # P(eta > d-c0)
    print(f"    beta->inf limit: p=P(eta>d-c0)={p_inf:.4f}, kappa_inf=log(1/p)/log(rho)={math.log(1/p_inf)/math.log(rho):.4f}")
    print("    beta    gamma(beta)   kappa(beta)")
    for beta in [0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 15.0, 20.0, 40.0]:
        gam = gamma_beta(rho, beta, shift)
        kap = kappa_beta(rho, beta, shift)
        ks = "None(gamma>=0)" if kap is None else (f"{kap:.4f}" if kap != float('inf') else ">500")
        print(f"    {beta:5.2f}   {gam:+.5f}     {ks}")

    # ============ P2: Model N sims vs prediction ============
    print("="*80)
    print("P2: Model N simulations (n=2e7 each). Hill vs predicted kappa.")
    for (beta, sig_eps, seed) in [(4.0, 1.0, 101), (10.0, 1.0, 202), (10.0, 0.5, 303)]:
        kap = kappa_beta(rho, beta, shift)
        gam = gamma_beta(rho, beta, shift)
        res = sim_modelN(R, g, beta, d, c0, 1.0, sig_eps, 20_000_000, seed)
        nf, nl = res['freeze']
        fr = nf/nl if nl else float('nan')
        print(f"  beta={beta} sig_eps={sig_eps}: predicted kappa={kap:.4f} (gamma={gam:+.4f}); escape={res['escape']}")
        print(f"    freezing check: D=-1 on {nf}/{nl} = {fr:.6f} of mature-large steps (|x|,lags>25, aligned)")
        h = hill(res['top'], [500, 1000, 2000, 5000, 10000, 50000])
        print("    Hill:", {k: round(v, 3) for k, v in h.items()})
        print_tail(res, f"modelN beta={beta} eps={sig_eps}")

    # ============ P3a: Model D ergodic thin-tail regime ============
    print("="*80)
    Rd, gd = 1.1, 1.18
    print(f"P3a: Model D R={Rd} g={gd} (R^2={Rd*Rd:.4f} > g: ergodic regime), beta=5, C=1, a*sig^2=1, n=4e6")
    res = sim_modelD(Rd, gd, 5.0, 1.0, 1.0, 1.0, 4_000_000, 404)
    print(f"    max|x| over run = {res['maxabs']:.3f}; escape={res['escape']}")
    h = hill(res['top'], [500, 1000, 2000, 5000, 10000])
    print("    Hill (should be large/increasing => no power law):", {k: round(v, 3) for k, v in h.items()})
    print_tail(res, "modelD ergodic")

    # ============ P3b: Model D transience for g > R^2, and beta-discontinuity ============
    print("="*80)
    gd2 = 1.25
    print(f"P3b: Model D R={Rd} g={gd2} > R^2={Rd*Rd:.4f} (but < 2R={2*Rd}): bubble-cone start x=(50,44,38.7)")
    for beta in [0.0, 0.25, 1.0, 5.0]:
        res = sim_modelD(Rd, gd2, beta, 1.0, 1.0, 1.0, 200_000, 505, x_init=(50.0, 44.0, 38.7))
        print(f"    beta={beta}: escape_t={res['escape']} max|x|={res['maxabs']:.4g}")
    print("  same params, start at origin, n=2e6 (does it find the cone?):")
    for beta in [1.0, 5.0]:
        res = sim_modelD(Rd, gd2, beta, 1.0, 1.0, 1.0, 2_000_000, 606)
        print(f"    beta={beta}: escape_t={res['escape']} max|x|={res['maxabs']:.4g}")

    # ============ P4: Model N instability window when c0 > d ============
    print("="*80)
    d4, c04 = 1.0, 2.0
    print(f"P4: Model N gamma(beta) scan, R={R} g={g} d={d4} c0={c04} (c0>d): look for gamma>0 window")
    win = []
    for i in range(0, 121):
        beta = i*0.1
        gam = gamma_beta(rho, beta, c04-d4) if beta > 0 else math.log(rho/2.0)
        if gam > 0: win.append(beta)
        if i % 5 == 0: print(f"    beta={beta:5.2f} gamma={gam:+.5f}")
    if win:
        print(f"    gamma>0 window approx: [{min(win):.2f}, {max(win):.2f}]")
        bmid = 0.5*(min(win)+max(win))
        res = sim_modelN(R, g, bmid, d4, c04, 1.0, 1.0, 500_000, 707)
        print(f"    sim at beta={bmid:.2f} from origin: escape_t={res['escape']}")
        res = sim_modelN(R, g, max(win)+3.0, d4, c04, 1.0, 1.0, 500_000, 808)
        kap = kappa_beta(rho, max(win)+3.0, c04-d4)
        print(f"    sim at beta={max(win)+3.0:.2f} (right of window): escape_t={res['escape']}, predicted kappa={kap}")
    else:
        print("    no gamma>0 window found for these params")

if __name__ == "__main__":
    main()
