"""ADVERSARIAL ROUND 2 -- independent implementation, fresh RNG/seeds.
 1. A trade-by-trade market simulator (no matrices for the kernel; explicit state recursion for OW and explicit history
    convolution for a power-law kernel) with explicit fill-price accounting.  Check E[realised shortfall] = 0.5 x'Gamma x
    (this tests the MODEL of the cost, i.e. that Gamma really is the cost matrix), for palindromic and generic schedules.
 2. SGD-R run against that simulator seeing ONLY quotes (never D, never the kernel); compare with the exact recursion.
 3. Fisher information of the OW increments model by Monte-Carlo score variance (numerical differentiation of the
    simulated log-likelihood) vs the closed-form quadratic form used in Theorem B.
 4. Step-by-step check of the lower-bound chain on real learner output:
        R_k  >=  c_R' / ( J_prior + I_tot(k) )          (Cauchy-Schwarz tangent functional + functional van Trees),
    with I_tot(k) the ACTUAL expected accumulated Fisher information of the learner's own designs (not the (1+nu) bound).
    A violation (beyond MC error) would refute the chain."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import p26_common as C
import importlib.util
spec = importlib.util.spec_from_file_location("h3", os.path.join(os.path.dirname(__file__), "p26_exp3a_helpers.py"))
h3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(h3)

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)
res = {}
mkrng = lambda s: np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence(s).spawn(1)[0]))


class Market:
    """Explicit trade-by-trade market.  kind='OW': D_{t+1} = a (D_t + lam x_t) ; kind='PL': D_t = sum_{s<t} G(t-s) x_s."""
    def __init__(self, kind, m, sig_tau, g0, lam=None, a=None, G=None):
        self.kind, self.m, self.sig_tau, self.g0, self.lam, self.a, self.G = kind, m, sig_tau, g0, lam, a, G

    def run(self, rng, x, P0=100.0):
        """x: (R,m).  Returns quotes q (R,m) and realised shortfall (R,)."""
        R, m = x.shape
        P = np.full(R, P0)
        D = np.zeros(R)
        hist = []                                   # for PL
        q = np.zeros((R, m)); proceeds = np.zeros(R)
        for t in range(m):
            q[:, t] = P - D                         # pre-trade quote
            fill = q[:, t] - 0.5 * self.g0 * x[:, t]
            proceeds += x[:, t] * fill
            # impact update after the trade
            if self.kind == "OW":
                D = self.a * (D + self.lam * x[:, t])
            else:
                hist.append(x[:, t])
                Dn = np.zeros(R)
                for s, xs_ in enumerate(hist):     # lag = (t+1) - s
                    lag = (t + 1) - s
                    if lag <= m - 1:
                        Dn += self.G[lag - 1] * xs_
                D = Dn
            P = P + self.sig_tau * rng.standard_normal(R)   # martingale move to the next slice
        X0 = x.sum(axis=1)
        shortfall = X0 * P0 - proceeds
        return q, shortfall


def gamma_from_kind(mk):
    m = mk.m
    if mk.kind == "OW":
        Gk = mk.lam * mk.a ** np.arange(1, m)
    else:
        Gk = mk.G
    idx = np.arange(m)
    Gam = mk.g0 * np.eye(m)
    for l in range(1, m):
        Gam = Gam + Gk[l - 1] * (np.eye(m, k=l) + np.eye(m, k=-l))
    return Gam


# --------------------------------------------------------------------------- 1. cost accounting check
m = 8
rows = []
for kind in ("OW", "PL"):
    if kind == "OW":
        mk = Market("OW", m, 0.4, g0=1.3, lam=1.3, a=0.65)      # OW: g0 = lam (self impact); temp part 0
    else:
        mk = Market("PL", m, 0.4, g0=1.1, G=0.5 * np.arange(1, m, dtype=float) ** -0.4)
    Gam = gamma_from_kind(mk)
    rng = mkrng(1001 if kind == "OW" else 1002)
    for tag in ("palindromic", "generic"):
        x = rng.standard_normal(m)
        if tag == "palindromic":
            x = 0.5 * (x + x[::-1])
        x = x - x.mean() + 1.0 / m
        Rn = 400000
        q, sf = mk.run(rng, np.tile(x, (Rn, 1)))
        target = 0.5 * x @ Gam @ x
        rows.append(dict(kind=kind, sched=tag, mean_shortfall=float(sf.mean()), se=float(sf.std(ddof=1) / np.sqrt(Rn)),
                         target_half_x_Gamma_x=float(target), z=float((sf.mean() - target) / (sf.std(ddof=1) / np.sqrt(Rn)))))
        print("1", rows[-1], flush=True)
res["1_cost_accounting"] = rows

# --------------------------------------------------------------------------- 2. SGD-R from quotes only
def sgd_from_quotes(mk, K, R, seed):
    m = mk.m
    Gam = gamma_from_kind(mk)
    Pi = C.projector_V(m)
    U = C.basis_V(m); hv = np.linalg.eigvalsh(U.T @ Gam @ U); mu0, Lam = hv.min(), hv.max()
    k0 = int(np.ceil(2 * Lam / mu0)) - 1
    xs = C.optimum(Gam)
    rng = mkrng(seed)
    x = np.full((R, m), 1.0 / m)
    cum = np.zeros(R); out = {}
    for k in range(1, K + 1):
        d = x - xs; cum += 0.5 * np.einsum('ri,ij,rj->r', d, Gam, d)
        q, _ = mk.run(rng, x)
        r = -(q - q[:, [0]])                            # ONLY quotes are used
        g = mk.g0 * x + r + r[:, ::-1]
        x = x - (1.0 / (mu0 * (k + k0))) * (g @ Pi)
        if k in (10, 100, 1000, K):
            out[k] = (float(cum.mean()), float(cum.std(ddof=1) / np.sqrt(R)))
    ex = C.exact_sgd_regret(Gam, mk.sig_tau, np.full(m, 1.0 / m), K, mu0=mu0, k0=k0)
    cumex = np.cumsum(ex["R"])
    return {k: dict(sim=v[0], se=v[1], exact=float(cumex[k - 1]), z=float((v[0] - cumex[k - 1]) / v[1])) for k, v in out.items()}

for kind in ("OW", "PL"):
    if kind == "OW":
        mk = Market("OW", 8, 0.4, g0=1.3, lam=1.3, a=0.65)
    else:
        mk = Market("PL", 8, 0.4, g0=1.1, G=0.5 * np.arange(1, 8, dtype=float) ** -0.4)
    t0 = time.time()
    out = sgd_from_quotes(mk, 1500, 500, seed=2024 if kind == "OW" else 2025)
    res[f"2_sgd_from_quotes_{kind}"] = out
    print("2", kind, {k: (round(v["sim"], 3), round(v["exact"], 3), round(v["z"], 2)) for k, v in out.items()}, round(time.time() - t0, 1), flush=True)

# --------------------------------------------------------------------------- 3. Fisher information by score variance
m, lam, sig, a0 = 10, 1.0, 0.1, 0.7
x = h3.xstar_ow(m, a0)
def mean_inc(a, xv):                               # explicit state recursion
    D = 0.0; out = []
    for t in range(m):
        Dn = a * (D + lam * xv[t]); out.append(-(Dn - D)); D = Dn
    return np.array(out)
rng = mkrng(3003)
Ns = 200000
y = mean_inc(a0, x)[None] + sig * rng.standard_normal((Ns, m))
h = 1e-5
def loglik(a): return -0.5 * np.sum((y - mean_inc(a, x)[None]) ** 2, axis=1) / sig ** 2
score = (loglik(a0 + h) - loglik(a0 - h)) / (2 * h)
I_mc = float(np.var(score)); I_closed = float(np.sum((h3.dB_matrix(m, lam, a0) @ x) ** 2) / sig ** 2)
res["3_fisher"] = dict(I_score_variance_MC=I_mc, se_rel=float(np.sqrt(2 / Ns)), I_closed_form=I_closed, ratio=I_mc / I_closed)
print("3 Fisher", res["3_fisher"], flush=True)

# --------------------------------------------------------------------------- 4. lower-bound chain on real learner output
m, lam, sig, X0 = 10, 1.0, 0.1, 1.0
a_c, ell = 0.7, 0.2
lbc = h3.lb_tangent(m, lam, sig, a_c, ell, 0.25)
c_Rp, Jp = lbc["c_Rprime"], lbc["J_prior"]
R_ = 600; K = 4000
rng = mkrng(4004)
gridp = np.linspace(a_c - ell / 2, a_c + ell / 2, 20001)
pdf = (2 / ell) * np.cos(np.pi * (gridp - a_c) / ell) ** 2
cdf = np.cumsum(pdf); cdf /= cdf[-1]
a_true = np.interp(rng.uniform(size=R_), cdf, gridp)
Gam_r = np.stack([lam * a ** np.abs(np.subtract.outer(np.arange(m), np.arange(m))) for a in a_true])
xs_r = np.stack([h3.xstar_ow(m, a, X0) for a in a_true])
dB_r = np.stack([h3.dB_matrix(m, lam, a) for a in a_true])
B_r = np.stack([h3.B_matrix(m, lam, a) for a in a_true])
agrid = np.linspace(a_c - ell / 2, a_c + ell / 2, 300)
Bg = np.stack([h3.B_matrix(m, 1.0, a) for a in agrid])
BBg = np.einsum('gij,gik->gjk', Bg, Bg)
Dm_ = np.subtract.outer(np.arange(m), np.arange(m))
L_all = np.where(Dm_[None] > 0, lam * a_true[:, None, None] ** np.maximum(Dm_, 0)[None], 0.0)
Xg = np.stack([h3.xstar_ow(m, a, X0) for a in agrid])
logprior = np.log((2 / ell) * np.cos(np.pi * (agrid - a_c) / ell) ** 2 + 1e-300)

def run_learner(name):
    """returns per-episode mean regret R_k (K,), per-episode mean information I_k (K,)"""
    Sxy = np.zeros((R_, m, m)); Sxx = np.zeros((R_, m, m))
    x = np.tile(h3.xstar_ow(m, a_c, X0), (R_, 1))
    Rk = np.zeros(K); Ik = np.zeros(K)
    r2 = mkrng(5005 if name == "bayes" else 5006)
    Pi = C.projector_V(m)
    U = C.basis_V(m)
    scan = [np.linalg.eigvalsh(U.T @ (lam * a_ ** np.abs(np.subtract.outer(np.arange(m), np.arange(m)))) @ U) for a_ in np.linspace(a_c - ell / 2, a_c + ell / 2, 21)]
    mu0 = min(e.min() for e in scan); Lam0 = max(e.max() for e in scan)
    k0 = int(np.ceil(2 * Lam0 / mu0)) - 1
    if name == "sgd":
        x = np.full((R_, m), X0 / m)
    for k in range(1, K + 1):
        d = x - xs_r
        Rk[k - 1] = float(np.mean(0.5 * np.einsum('ri,rij,rj->r', d, Gam_r, d)))
        u = np.einsum('rij,rj->ri', dB_r, x)                               # d(DeltaD)/da at the true a
        Ik[k - 1] = float(np.mean(np.sum(u * u, axis=1)) / sig ** 2)
        eps = r2.standard_normal((R_, m))
        if name == "bayes":
            y = sig * eps - np.einsum('rij,rj->ri', B_r, x)
            Sxy += x[:, :, None] * y[:, None, :]; Sxx += x[:, :, None] * x[:, None, :]
            if k in updates:
                # posterior over the grid, from sufficient statistics: sum_j ||y_j + B~ x_j||^2
                lin = np.einsum('rts,gts->rg', np.transpose(Sxy, (0, 2, 1)), Bg)
                quad = np.einsum('rjk,gjk->rg', Sxx, BBg)
                Syy_c = 0.0                                             # constant in a -> irrelevant to the posterior
                S = 2 * lam * lin + lam ** 2 * quad
                lp = -S / (2 * sig ** 2) + logprior[None]
                lp -= lp.max(axis=1, keepdims=True); w = np.exp(lp); w /= w.sum(axis=1, keepdims=True)
                x = w @ Xg
        else:
            M = np.zeros((R_, m)); M[:, 1:] = sig * np.cumsum(eps[:, : m - 1], axis=1)
            r = np.einsum('rts,rs->rt', L_all, x) - M
            g = lam * x + r + r[:, ::-1]
            x = x - (1.0 / (mu0 * (k + k0))) * (g @ Pi)
    return Rk, Ik

updates = set(list(range(1, 40)) + [int(np.ceil(40 * 1.05 ** j)) for j in range(1, 200) if 40 * 1.05 ** j <= K])
chain = {}
for name in ("bayes", "sgd"):
    t0 = time.time()
    Rk, Ik = run_learner(name)
    Itot = np.cumsum(Ik)
    rhs = c_Rp / (Jp + Itot)
    # windowed comparison to reduce MC noise: mean over [k, 1.3k]
    rows = []
    for k in (1, 5, 20, 100, 400, 1000, 2500, 3900):
        hi = int(min(K, np.ceil(1.3 * k)))
        lhs = float(Rk[k - 1:hi].mean()); r_ = float(rhs[k - 1:hi].mean())
        rows.append(dict(k=k, R_k_window=lhs, chain_rhs=r_, ratio_lhs_over_rhs=lhs / r_))
    chain[name] = dict(rows=rows, min_ratio=min(r["ratio_lhs_over_rhs"] for r in rows), seconds=time.time() - t0)
    print("4", name, "min ratio LHS/RHS =", round(chain[name]["min_ratio"], 2), [round(r["ratio_lhs_over_rhs"], 1) for r in rows], flush=True)
res["4_chain_check"] = chain
json.dump(res, open(os.path.join(OUT, "p26_adv2_independent_market.json"), "w"), indent=1, default=str)
