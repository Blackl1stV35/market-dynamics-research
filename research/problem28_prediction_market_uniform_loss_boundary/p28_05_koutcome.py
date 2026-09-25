"""Problem 28, script 05: K-outcome checks (claims K-a..K-c of CLAIMS_FROZEN_BEFORE_CODE.md).  PARTIAL / exploratory.

K1  neutral Wright-Fisher matrix A=diag(p)-pp^T:  -tr(A Hess V)=2V for V=sum_{i<j} c_ij p_i p_j (sympy, exact, K=3,4,5);
    concavity cone for K=3: sqrt(c) obey the triangle inequalities (numerical eigenvalue test, 20000 random triples).
K2  Gaussian ladder (thresholds c_1<..<c_{K-1}, S_T ~ N(S_t, T-t), sigma=1): pi_j=Phi((c_j-s)/sqrt(T-t)) is a martingale,
    A=v v^T with v_k=phi(a_{k-1})-phi(a_k), a_j=Phi^-1(p_1+..+p_j) a function of p alone; the pool
    V=sum_j m_j phi(a_j) satisfies  -v^T Hess V v = V  (b=1)  [directional 2nd derivative along v, mpmath 40 digits],
    equivalently LVR = -(V_t+V_ss/2) = V/(2(T-t)).
K3  concavity exploration of Widder pools V=tau^{b/2}(K_tau * nu) on the full 2-simplex (K=3), float64, grid test.
Run through runpy.ps1.
"""
import json, os, itertools
import numpy as np
import sympy as sp
import mpmath as mp
from scipy.special import ndtri, ndtr

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "results"), exist_ok=True)
OUT = {}

# ------------------------------------------------------------------ K1 exact WF identity
res = {}
for K in (3, 4, 5):
    ps = sp.symbols("p1:%d" % (K + 1))
    cs = {(i, j): sp.Symbol("c%d%d" % (i + 1, j + 1)) for i in range(K) for j in range(i + 1, K)}
    V = sum(cs[(i, j)] * ps[i] * ps[j] for (i, j) in cs)
    A = sp.Matrix(K, K, lambda i, j: (ps[i] if i == j else 0) - ps[i] * ps[j])
    H = sp.hessian(V, ps)
    trAH = sum(A[i, j] * H[i, j] for i in range(K) for j in range(K))
    resid = sp.expand(-trAH - 2 * V)
    res["K=%d" % K] = {"-tr(A Hess V) - 2V (ambient coordinates, no use of sum p=1)": str(resid)}
    assert resid == 0
    # A annihilates 1 ON THE SIMPLEX (sum p = 1) => the trace does not depend on the extension of V off the simplex
    # (as an ambient identity A*1 = p (1 - sum p) is NOT zero; substitute p_K = 1 - sum of the others)
    subK = {ps[K - 1]: 1 - sum(ps[:K - 1])}
    res["K=%d" % K]["A*1 == 0 on the simplex"] = bool(sp.simplify((A * sp.ones(K, 1)).subs(subK)) == sp.zeros(K, 1))
    res["K=%d" % K]["A*1 == 0 as an ambient identity (expected False)"] = bool(sp.simplify(A * sp.ones(K, 1)) == sp.zeros(K, 1))
# alternative decomposition  A = sum_{i<j} p_i p_j (e_i-e_j)(e_i-e_j)^T
K = 4
ps = sp.symbols("p1:5")
A = sp.Matrix(K, K, lambda i, j: (ps[i] if i == j else 0) - ps[i] * ps[j])
E = sp.zeros(K, K)
for i in range(K):
    for j in range(i + 1, K):
        d = sp.zeros(K, 1); d[i] = 1; d[j] = -1
        E += ps[i] * ps[j] * d * d.T
subK = {ps[K - 1]: 1 - sum(ps[:K - 1])}
res["A_equals_sum_pipj_(ei-ej)(ei-ej)^T on the simplex (K=4)"] = bool(sp.simplify((A - E).subs(subK)) == sp.zeros(K, K))
res["same as an ambient identity (expected False: needs sum p = 1)"] = bool(sp.simplify(A - E) == sp.zeros(K, K))
OUT["K1_exact"] = res

# POST-FREEZE ADDITION (derived by hand after CLAIMS_FROZEN_BEFORE_CODE.md; identity check only):
# K=3 uniqueness barrier.  h~ = sqrt(p1 p2 p3), A = diag(p) - p p^T.  Claims:
#   -tr(A Hess h~)/h~ = (1/4)(1/p1+1/p2+1/p3) + 3/4  (>= 3 on the simplex);   (A grad ln h~)_i = (1/2)(1 - 3 p_i) (using sum p = 1)
#   L~ = (1/2) tr(A Hess .) + (A grad ln h~).grad ;  psi = -sum ln p_i  =>  L~ psi = 3.
q1, q2, q3 = sp.symbols("q1 q2 q3", positive=True)
Q = (q1, q2, q3)
Aq = sp.Matrix(3, 3, lambda i, j: (Q[i] if i == j else 0) - Q[i] * Q[j])
ht = sp.sqrt(q1 * q2 * q3)
Hht = sp.hessian(ht, Q)
lhs = -sum(Aq[i, j] * Hht[i, j] for i in range(3) for j in range(3)) / ht
rhs = sp.Rational(1, 4) * (1 / q1 + 1 / q2 + 1 / q3) + sp.Rational(3, 4)
K3 = {"-tr(A Hess h~)/h~ - [(1/4) sum 1/p_i + 3/4]": str(sp.simplify(lhs - rhs))}
grad_ln = [sp.diff(sp.log(ht), v) for v in Q]
Ag = [sum(Aq[i, j] * grad_ln[j] for j in range(3)) for i in range(3)]
sub = {q3: 1 - q1 - q2}
K3["(A grad ln h~)_i - (1/2)(1-3p_i) on sum p = 1"] = [str(sp.simplify((Ag[i] - sp.Rational(1, 2) * (1 - 3 * Q[i])).subs(sub))) for i in range(3)]
psi = -(sp.log(q1) + sp.log(q2) + sp.log(q3))
Lpsi = sp.Rational(1, 2) * sum(Aq[i, j] * sp.diff(psi, Q[i], Q[j]) for i in range(3) for j in range(3)) + sum(sp.Rational(1, 2) * (1 - 3 * Q[i]) * sp.diff(psi, Q[i]) for i in range(3))
K3["L~ psi - 3 (drift written as (1/2)(1-3p_i))"] = str(sp.simplify(Lpsi - 3))
# minimum of (1/4) sum 1/p_i + 3/4 on the simplex equals 3 (at p_i = 1/3): numeric grid
gg = np.linspace(0.005, 0.99, 400)
mn = min(0.25 * (1 / a + 1 / b + 1 / (1 - a - b)) + 0.75 for a in gg for b in gg if a + b < 0.995)
K3["min over grid of (1/4) sum 1/p_i + 3/4"] = float(mn)
OUT["K3_uniqueness_barrier_identities"] = K3
assert K3["-tr(A Hess h~)/h~ - [(1/4) sum 1/p_i + 3/4]"] == "0"
assert K3["L~ psi - 3 (drift written as (1/2)(1-3p_i))"] == "0"

# concavity cone K=3: c12=a,c13=b,c23=c ; concave on T=1-perp iff sqrt(a),sqrt(b),sqrt(c) satisfy triangle inequalities
rng = np.random.default_rng(11)
Pm = np.eye(3) - np.ones((3, 3)) / 3
mism, n = 0, 20000
for _ in range(n):
    a, b, c = rng.exponential(1.0, 3) ** 2
    C = np.array([[0, a, b], [a, 0, c], [b, c, 0]])
    ev = np.linalg.eigvalsh(Pm @ C @ Pm)
    concave = ev.max() <= 1e-12
    x, y, z = np.sqrt([a, b, c])
    tri = (x <= y + z) and (y <= x + z) and (z <= x + y)
    if concave != tri:
        mism += 1
OUT["K1_concavity_cone_triangle_mismatches_of_20000"] = mism

# ------------------------------------------------------------------ K2 Gaussian ladder (mpmath)
mp.mp.dps = 40
Phi = lambda z: mp.ncdf(z)
phi = lambda z: mp.npdf(z)
Phinv = lambda p: mp.sqrt(2) * mp.erfinv(2 * p - 1)
cth = [mp.mpf("-1.0"), mp.mpf("0.3"), mp.mpf("1.5")]      # K=4 buckets
Tm = mp.mpf(1)
mw = [mp.mpf("0.7"), mp.mpf("1.3"), mp.mpf("0.4")]
piF = lambda j, s, t: Phi((cth[j] - s) / mp.sqrt(Tm - t))
marts = []
for (s0, t0) in [(mp.mpf("0.2"), mp.mpf("0.3")), (mp.mpf("-0.7"), mp.mpf("0.6")), (mp.mpf("1.1"), mp.mpf("0.1"))]:
    for j in range(3):
        f = lambda s, t, j=j: piF(j, s, t)
        marts.append(mp.nstr(abs(mp.diff(f, (s0, t0), (0, 1)) + mp.diff(f, (s0, t0), (2, 0)) / 2), 5))
OUT["K2_pi_backward_heat_residuals(max)"] = max(float(v) for v in marts)

def Vlad(pvec):
    cum = [sum(pvec[:j + 1]) for j in range(3)]
    return sum(mw[j] * phi(Phinv(cum[j])) for j in range(3))

def vfield(pvec):
    cum = [sum(pvec[:j + 1]) for j in range(3)]
    a = [mp.mpf(0)] + [Phinv(c) for c in cum] + [mp.mpf(0)]
    ph = [mp.mpf(0)] + [phi(a[j + 1]) for j in range(3)] + [mp.mpf(0)]
    # v_k = phi(a_{k-1}) - phi(a_k) with phi(a_0)=phi(a_K)=0 (k=1..K)
    return [ph[k] - ph[k + 1] for k in range(4)]

rows = []
for (s0, t0) in [(mp.mpf("0.2"), mp.mpf("0.3")), (mp.mpf("-0.7"), mp.mpf("0.6")), (mp.mpf("1.1"), mp.mpf("0.1")), (mp.mpf("0.0"), mp.mpf("0.9"))]:
    pvec = [piF(0, s0, t0)] + [piF(j, s0, t0) - piF(j - 1, s0, t0) for j in (1, 2)]
    pvec = pvec + [1 - sum(pvec)]
    v = vfield(pvec)
    # directional second derivative of V along v (v is tangent: sums to zero) -- V defined on first 3 coords, 4th eliminated
    def Vline(e):
        pp = [pvec[k] + e * v[k] for k in range(4)]
        return Vlad(pp[:3])
    d2 = mp.diff(Vline, 0, 2)
    Vv = Vlad(pvec[:3])
    # dynamic definition: V~(s,t)=V(pi(s,t)); LVR = -(V~_t + V~_ss/2) ; uniform b=1  <=>  LVR = V~/(2(T-t))
    Vt = lambda s, t: Vlad([piF(0, s, t), piF(1, s, t) - piF(0, s, t), piF(2, s, t) - piF(1, s, t)])
    lvr = -(mp.diff(Vt, (s0, t0), (0, 1)) + mp.diff(Vt, (s0, t0), (2, 0)) / 2)
    rows.append({"s": mp.nstr(s0, 4), "t": mp.nstr(t0, 4), "-v^T Hess V v / V": mp.nstr(-d2 / Vv, 20), "LVR*2(T-t)/V": mp.nstr(lvr * 2 * (Tm - t0) / Vv, 20)})
OUT["K2_ladder_pool_uniformity_beta1"] = rows

# ------------------------------------------------------------------ K3 concavity exploration on the 2-simplex (float64)
C1, C2 = -1.0, 1.0
DC = C2 - C1
def kern(x, tau):
    return np.exp(-x * x / (2 * tau)) / np.sqrt(2 * np.pi * tau)

def make_pool(kind, beta):
    def Vfun(p1, p2):
        a1 = ndtri(p1); a2 = ndtri(p1 + p2)
        q = (a2 - a1) / DC                # = 1/sqrt(tau)
        tau = 1.0 / q ** 2
        s = C1 - a1 / q
        if kind == "delta_c1+c2":
            U = kern(s - C1, tau) + kern(s - C2, tau)
        elif kind == "delta_mid":
            U = kern(s - 0.0, tau)
        elif kind == "delta_c1":
            U = kern(s - C1, tau)
        elif kind.startswith("gauss"):
            w2 = float(kind.split("_")[1]) ** 2
            U = kern(s, tau + w2)
        elif kind == "cauchy1":
            # Cauchy(0,1) * Gaussian kernel: use numerical integral
            from scipy.integrate import quad
            U = quad(lambda y: kern(s - y, tau) / (np.pi * (1 + y * y)), -np.inf, np.inf, limit=200)[0]
        else:
            raise ValueError(kind)
        return tau ** (beta / 2) * U
    return Vfun

def hess_maxeig(Vfun, p1, p2, h=2e-4):
    f = lambda a, b: Vfun(a, b)
    v0 = f(p1, p2)
    vxx = (f(p1 + h, p2) - 2 * v0 + f(p1 - h, p2)) / h ** 2
    vyy = (f(p1, p2 + h) - 2 * v0 + f(p1, p2 - h)) / h ** 2
    vxy = (f(p1 + h, p2 + h) - f(p1 + h, p2 - h) - f(p1 - h, p2 + h) + f(p1 - h, p2 - h)) / (4 * h * h)
    H = np.array([[vxx, vxy], [vxy, vyy]])
    return np.linalg.eigvalsh(H).max(), v0

table = []
grid = [(a, b) for a in np.linspace(0.03, 0.9, 16) for b in np.linspace(0.03, 0.9, 16) if a + b < 0.95]
for kind, beta in [("delta_c1", 1.0), ("delta_c1+c2", 1.0), ("delta_mid", 1.0), ("gauss_1.0", 1.0), ("gauss_0.3", 1.0), ("cauchy1", 1.0),
                   ("delta_c1+c2", 2.0), ("gauss_1.0", 2.0)]:
    Vf = make_pool(kind, beta)
    mx, nbad, worst = -np.inf, 0, None
    for (a, b) in grid:
        try:
            e, v0 = hess_maxeig(Vf, a, b)
        except Exception as ex:
            continue
        if e > 1e-7 * max(1.0, abs(v0)):
            nbad += 1
        if e > mx:
            mx, worst = e, (float(a), float(b))
    # vertex behaviour: value near the three vertices
    near = {}
    for name, (a, b) in {"e1(p1->1)": (0.995, 0.003), "e2(p2->1)": (0.002, 0.996), "e3(p3->1)": (0.002, 0.002),
                          "e2 sym path": (0.0005, 0.999)}.items():
        try:
            near[name] = float(Vf(a, b))
        except Exception:
            near[name] = None
    table.append({"nu": kind, "beta": beta, "max_eig_over_grid": float(mx), "n_grid_pts": len(grid), "n_points_with_positive_eig": nbad, "worst_point": worst, "V_near_vertices": near})
    print(table[-1], flush=True)
OUT["K3_concavity_grid"] = table

with open(os.path.join(here, "results", "05_koutcome.json"), "w") as f:
    json.dump(OUT, f, indent=1, default=str)
print("done")
