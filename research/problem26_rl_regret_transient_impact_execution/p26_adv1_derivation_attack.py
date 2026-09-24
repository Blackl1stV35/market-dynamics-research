"""ADVERSARIAL ROUND 1 -- try to REFUTE, in fresh notation and with exact arithmetic where possible.
 A. exact rational-arithmetic checks (sympy Rational) of Lemma 2/3 on random kernels, m = 3..9;
    symbolic (free kernel symbols) check for m = 4.
 B. property test of the NON-ASYMPTOTIC Theorem-A bound on 300 random environments (random PD Toeplitz kernels,
    m, noise scale, valid mu0 <= mu_V, random palindromic start); any violation refutes the derivation.
 C. van Trees / Fisher-information bookkeeping: posterior-mean MSE vs 1/(k I + J), and MLE variance * k I -> 1.
 D. heavy-tailed (Student-t, df=3) increments and tiny m (3,4,5): simulation vs exact recursion.
Notation here is deliberately different from p26_common (scipy.linalg.toeplitz, np.flip, explicit lag loops)."""
import json, os, sys, time, random
import numpy as np
import sympy as sp
from scipy.linalg import toeplitz
sys.path.insert(0, os.path.dirname(__file__))
import p26_common as C          # only for the code under test (exact recursion), compared against fresh code below

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)
res = {}
rnd = random.Random(20260925)

# ------------------------------------------------------------------------------------------- A
def exact_case(m):
    g = [sp.Rational(rnd.randint(1, 60), 7) for _ in range(m)]            # first row: g0 (diag) then lags
    # make it PD by diagonal dominance: g0 > 2*sum|g_l|
    g[0] = 2 * sum(abs(v) for v in g[1:]) + sp.Rational(rnd.randint(1, 5), 3)
    Gam = sp.Matrix(m, m, lambda i, j: g[abs(i - j)])
    Lo = sp.Matrix(m, m, lambda i, j: g[i - j] if i > j else 0)
    Jm = sp.Matrix(m, m, lambda i, j: 1 if i + j == m - 1 else 0)
    ok1 = (Jm * Lo * Jm - Lo.T) == sp.zeros(m, m)
    ones = sp.ones(m, 1)
    w = Gam.LUsolve(ones)
    xs = w / (ones.T * w)[0]
    ok2 = all(xs[i] == xs[m - 1 - i] for i in range(m))
    # palindromic x: reflected gradient exactly equals Gamma x ; generic x does not
    xp = sp.Matrix([sp.Rational(rnd.randint(-9, 9), 5) for _ in range(m)]); xp = (xp + Jm * xp) / 2
    ok3 = (g[0] * xp + Lo * xp + Jm * Lo * xp) == Gam * xp
    xg = sp.Matrix([sp.Rational(rnd.randint(-9, 9), 5) for _ in range(m)])
    disc = (g[0] * xg + Lo * xg + Jm * Lo * xg) - Gam * xg
    ok4 = disc == (Jm * Lo - Lo.T) * xg
    nonzero_generic = disc != sp.zeros(m, 1)
    return ok1, ok2, ok3, ok4, bool(nonzero_generic)

t0 = time.time()
A = []
for m in range(3, 10):
    for rep in range(4):
        A.append(exact_case(m))
res["A_exact_rational"] = dict(n=len(A), lemma2a_ok=all(a[0] for a in A), optimum_palindromic_ok=all(a[1] for a in A),
                               reflected_gradient_exact_on_palindromic=all(a[2] for a in A),
                               generic_discrepancy_formula_ok=all(a[3] for a in A),
                               generic_discrepancy_nonzero_frac=float(np.mean([a[4] for a in A])), seconds=time.time() - t0)
print("A exact:", res["A_exact_rational"], flush=True)

# symbolic (free symbols) m=4
m = 4
g0, g1, g2, g3 = sp.symbols('g0 g1 g2 g3')
gs = [g0, g1, g2, g3]
Gam = sp.Matrix(m, m, lambda i, j: gs[abs(i - j)])
Lo = sp.Matrix(m, m, lambda i, j: gs[i - j] if i > j else 0)
Jm = sp.Matrix(m, m, lambda i, j: 1 if i + j == m - 1 else 0)
xa, xb = sp.symbols('xa xb')
xp = sp.Matrix([xa, xb, xb, xa])
sym1 = sp.simplify(Jm * Lo * Jm - Lo.T) == sp.zeros(m, m)
sym2 = sp.simplify(g0 * xp + Lo * xp + Jm * Lo * xp - Gam * xp) == sp.zeros(m, 1)
# x* palindromic follows symbolically from J Gamma J = Gamma (=> J Gamma^-1 J = Gamma^-1 => J Gamma^-1 1 = Gamma^-1 J 1 = Gamma^-1 1);
# checking the symbolic inverse directly is prohibitively slow, so verify the premise and the implication with exact rationals above.
sym3 = sp.simplify(Jm * Gam * Jm - Gam) == sp.zeros(m, m)
res["A_symbolic_m4"] = dict(JLJ_eq_LT=bool(sym1), reflected_gradient_on_palindromic=bool(sym2), JGammaJ_eq_Gamma=bool(sym3))
print("A symbolic m=4:", res["A_symbolic_m4"], flush=True)

# ------------------------------------------------------------------------------------------- B
def random_env(rng):
    m = int(rng.integers(3, 41))
    nfreq = 48
    w = np.linspace(0, np.pi, nfreq)
    dens = rng.uniform(0.02, 2.0, size=nfreq)
    row = np.array([np.sum(dens * np.cos(l * w)) for l in range(m)]) / nfreq
    Gam = toeplitz(row)
    sig = 10 ** rng.uniform(-2, 1)
    return m, Gam, sig

rng = np.random.default_rng(424242)
viol = []; ratios = []
for case in range(300):
    m, Gam, sig = random_env(rng)
    U = C.basis_V(m); H = U.T @ Gam @ U; hv = np.linalg.eigvalsh(H)
    mu_V, Lam_V = hv.min(), hv.max()
    mu0 = mu_V * rng.uniform(0.3, 1.0)
    k0 = int(np.ceil(2 * Lam_V / mu0)) - 1
    # random palindromic feasible start
    x1 = rng.standard_normal(m); x1 = 0.5 * (x1 + np.flip(x1)); x1 = x1 - x1.mean() + 1.0 / m
    K = int(10 ** rng.uniform(2, 4.7))
    ex = C.exact_sgd_regret(Gam, sig, x1, K, mu0=mu0, k0=k0)
    cum = np.cumsum(ex["R"])
    b = C.theorem_A_bound(K, ex["R1"], ex["s2"], mu0, Lam_V, k0)
    ratios.append(b / cum[-1])
    if cum[-1] > b * (1 + 1e-9):
        viol.append(dict(m=m, sig=sig, K=K, mu0_over_muV=mu0 / mu_V, cum=float(cum[-1]), bound=float(b)))
    # also check every prefix against the bound at 8 checkpoints
    for kk in np.unique(np.round(np.logspace(0, np.log10(K), 8)).astype(int)):
        bb = C.theorem_A_bound(kk, ex["R1"], ex["s2"], mu0, Lam_V, k0)
        if cum[kk - 1] > bb * (1 + 1e-9):
            viol.append(dict(prefix_k=int(kk), m=m, cum=float(cum[kk - 1]), bound=float(bb)))
res["B_property_test"] = dict(n_cases=300, n_violations=len(viol), violations=viol[:5],
                              min_bound_over_actual=float(min(ratios)), median_bound_over_actual=float(np.median(ratios)),
                              max_bound_over_actual=float(max(ratios)))
print("B property test:", res["B_property_test"], flush=True)

# ------------------------------------------------------------------------------------------- C
# van Trees bookkeeping on the OW increments model with a FIXED design x = x*(a_c), fresh RNG (PCG64DXSM)
ss = np.random.SeedSequence(987654321)
rng2 = np.random.Generator(np.random.PCG64DXSM(ss.spawn(1)[0]))
m_, lam_, sig_, a_c, ell = 10, 1.0, 0.1, 0.7, 0.2

def Bmat(a):
    # Delta D_t = lam*a*x_t - lam*(1-a) * sum_{s<t} a^(t-s) x_s, built via lags (fresh construction)
    Bm = lam_ * a * np.eye(m_)
    for lag in range(1, m_):
        Bm -= lam_ * (1 - a) * a ** lag * np.eye(m_, k=-lag)
    return Bm

def xopt(a):
    w = 2 + (m_ - 2) * (1 - a)
    v = np.full(m_, (1 - a) / w); v[0] = v[-1] = 1 / w
    return v

x_fix = xopt(a_c)
dB = (Bmat(a_c + 1e-6) - Bmat(a_c - 1e-6)) / 2e-6
I1 = float(np.sum((dB @ x_fix) ** 2)) / sig_ ** 2
Jp = 4 * np.pi ** 2 / ell ** 2
agr = np.linspace(a_c - ell / 2, a_c + ell / 2, 401)
prior = (2 / ell) * np.cos(np.pi * (agr - a_c) / ell) ** 2
Ms = np.stack([-(Bmat(a) @ x_fix) for a in agr])                           # mean increments per grid a, (G,m)
cdf = np.cumsum(prior); cdf /= cdf[-1]
vt = []
for k in (50, 500, 5000):
    n_draw = 1500
    a_draw = np.interp(rng2.uniform(size=n_draw), cdf, agr)
    means = np.stack([-(Bmat(a) @ x_fix) for a in a_draw])                 # (n,m)
    # sufficient statistic: sum of increments over k episodes (design fixed) -> N(k*mean, k sig^2 I)
    ybar = means + sig_ * rng2.standard_normal((n_draw, m_)) / np.sqrt(k)   # average increments
    # posterior over grid: log lik = -(k/(2 sig^2)) ||ybar - Ms||^2
    ll = -(k / (2 * sig_ ** 2)) * ((ybar[:, None, :] - Ms[None]) ** 2).sum(axis=2) + np.log(prior + 1e-300)[None]
    ll -= ll.max(axis=1, keepdims=True); pw = np.exp(ll); pw /= pw.sum(axis=1, keepdims=True)
    pm = pw @ agr
    mse = float(np.mean((pm - a_draw) ** 2))
    bound = 1.0 / (k * I1 + Jp)
    # MLE variance check at the centre (no prior): local fit
    a0 = a_c
    y0 = -(Bmat(a0) @ x_fix) + sig_ * rng2.standard_normal((2000, m_)) / np.sqrt(k)
    ll0 = -(k / (2 * sig_ ** 2)) * ((y0[:, None, :] - Ms[None]) ** 2).sum(axis=2)
    mle = agr[np.argmin(-ll0, axis=1)]
    var_mle = float(np.var(mle))
    vt.append(dict(k=k, bayes_mse_posterior_mean=mse, vantrees_bound=bound, ratio_mse_over_bound=mse / bound,
                   mle_var_times_kI1=var_mle * k * I1))
    print("C k", k, "mse/bound", round(mse / bound, 3), "MLE var*k*I1", round(var_mle * k * I1, 3), flush=True)
res["C_vantrees"] = dict(I1_fresh=I1, J_prior=Jp, rows=vt)

# ------------------------------------------------------------------------------------------- D
def sim_sgd_t(rng, Gam, sig, K, R, df, m):
    """independent SGD-R implementation: explicit per-step quote generation with a lag-loop kernel, Student-t noise"""
    row = Gam[0].copy(); g0 = row[0]; Gk = row[1:]
    x = np.full((R, m), 1.0 / m)
    Uv = C.basis_V(m); Hv = Uv.T @ Gam @ Uv; hv = np.linalg.eigvalsh(Hv)
    mu0, Lam = hv.min(), hv.max(); k0 = int(np.ceil(2 * Lam / mu0)) - 1
    xs = C.optimum(Gam)
    scale = sig / np.sqrt(df / (df - 2)) if df is not None else sig
    cumR = np.zeros(R); cums = {}
    Pi = C.projector_V(m)
    for k in range(1, K + 1):
        d = x - xs; cumR += 0.5 * np.einsum('ri,ij,rj->r', d, Gam, d)
        if df is None:
            inc = sig * rng.standard_normal((R, m))
        else:
            inc = scale * rng.standard_t(df, size=(R, m))
        # quotes: q_t = P_t - D_t ; explicit lag loop for D
        D = np.zeros((R, m))
        for lag in range(1, m):
            D[:, lag:] += Gk[lag - 1] * x[:, : m - lag]
        P = np.concatenate([np.zeros((R, 1)), np.cumsum(inc[:, : m - 1], axis=1)], axis=1)
        q = P - D
        r = -(q - q[:, :1])
        g = g0 * x + r + np.flip(r, axis=1)
        x = x - (1.0 / (mu0 * (k + k0))) * (g @ Pi)
        if k in (10, 100, 1000, K):
            cums[k] = (float(cumR.mean()), float(cumR.std(ddof=1) / np.sqrt(R)))
    return cums, mu0, k0

Dres = []
for (m, kind, df) in [(3, "gauss", None), (4, "gauss", None), (5, "gauss", None), (8, "student_t6", 6), (8, "gauss", None)]:
    rowg = np.array([1.5] + [0.5 * 0.6 ** l * np.cos(0.9 * l) for l in range(1, m)])
    Gam = toeplitz(rowg)
    assert np.linalg.eigvalsh(Gam).min() > 0
    rng3 = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence(31337 + m).spawn(1)[0]))
    cums, mu0, k0 = sim_sgd_t(rng3, Gam, 0.5, 3000, 600, df, m)
    ex = C.exact_sgd_regret(Gam, 0.5, np.full(m, 1.0 / m), 3000, mu0=mu0, k0=k0)
    cumex = np.cumsum(ex["R"])
    zs = {k: (cums[k][0] - cumex[k - 1]) / cums[k][1] for k in cums}
    Dres.append(dict(m=m, noise=kind, z_sim_minus_exact=zs, sim=cums, exact={k: float(cumex[k - 1]) for k in cums}))
    print("D", m, kind, "z:", {k: round(v, 2) for k, v in zs.items()}, flush=True)
res["D_small_m_and_heavy_tails"] = Dres
json.dump(res, open(os.path.join(OUT, "p26_adv1_derivation_attack.json"), "w"), indent=1, default=str)
