"""Exp 3b -- Bayes regret of four learners on the Obizhaeva-Wang family, common random numbers.
  a ~ cos^2 prior on W=[a_c-ell/2, a_c+ell/2]; lambda known (=1) for algorithms 1-3, unknown for 4.
  Algorithms: (1) SGD-R (nonparametric, uses only the reflected profile), (2) CE-MLE for a (lambda known),
  (3) Bayes-CE (posterior-mean schedule, lambda known), (4) CE-MLE for (lambda, a).
Checks P3 (no learner beats the Theorem-B tangent lower bound) and compares slopes in ln K with the
sharp heuristic constant E_prior[c_sharp(a)]."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *
import importlib.util

spec = importlib.util.spec_from_file_location("c3a", os.path.join(os.path.dirname(__file__), "p26_exp3a_helpers.py"))
h3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(h3)

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)
K = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
R = int(sys.argv[2]) if len(sys.argv) > 2 else 400
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 777
SIG = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
m, lam, sig_tau, X0 = 10, 1.0, SIG, 1.0
a_c, ell = 0.7, 0.2
a_lo, a_hi = a_c - ell / 2, a_c + ell / 2
rng = np.random.default_rng(SEED)

# --- prior draws: inverse-CDF sampling of cos^2 prior on W: F(u)= (u + (ell/(2 pi)) sin(2 pi u/ell + pi ... )) handled numerically
gridp = np.linspace(a_lo, a_hi, 20001)
pdf = (2 / ell) * np.cos(np.pi * (gridp - a_c) / ell) ** 2
cdf = np.cumsum(pdf); cdf /= cdf[-1]
a_true = np.interp(rng.uniform(size=R), cdf, gridp)

idx = np.arange(m)
Dm = np.subtract.outer(idx, idx)                                   # t-s
KMS_true = a_true[:, None, None] ** np.abs(Dm)[None]               # (R,m,m)
Gam_true = lam * KMS_true
L_true = np.where(Dm[None] > 0, lam * a_true[:, None, None] ** np.maximum(Dm, 0)[None], 0.0)
xs_true = np.stack([h3.xstar_ow(m, a, X0) for a in a_true])
B_true = np.stack([h3.B_matrix(m, lam, a) for a in a_true])        # (R,m,m)

# grid for likelihood-based methods
Gg = 400
agrid = np.linspace(a_lo, a_hi, Gg)
Bgrid = np.stack([h3.B_matrix(m, 1.0, a) for a in agrid])          # unit-lambda B~(a)
Bflat = Bgrid.reshape(Gg, m * m)
BBflat = np.einsum('gij,gik->gjk', Bgrid, Bgrid).reshape(Gg, m * m)
Xgrid = np.stack([h3.xstar_ow(m, a, X0) for a in agrid])           # (G,m)
logprior = np.log((2 / ell) * np.cos(np.pi * (agrid - a_c) / ell) ** 2 + 1e-300)

# SGD-R class constants (learner knows only the class [mu_min over window])
mus, Lams = [], []
for a in np.linspace(a_lo, a_hi, 41):
    Gm = lam * a ** np.abs(Dm)
    U = basis_V(m); H = U.T @ Gm @ U; ev = np.linalg.eigvalsh(H); mus.append(ev.min()); Lams.append(ev.max())
mu0, Lam0 = min(mus), max(Lams)
k0 = int(np.ceil(2 * Lam0 / mu0)) - 1
Pi = projector_V(m)

def excess_r(x):
    d = x - xs_true
    return 0.5 * np.einsum('ri,rij,rj->r', d, Gam_true, d)

class Stats:
    def __init__(self):
        self.Sxy = np.zeros((R, m, m)); self.Sxx = np.zeros((R, m, m)); self.Syy = np.zeros(R)
    def add(self, x, y):
        self.Sxy += x[:, :, None] * y[:, None, :]
        self.Sxx += x[:, :, None] * x[:, None, :]
        self.Syy += np.sum(y * y, axis=1)
    def S_grid(self, lam_fixed=None):
        # S(a) = Syy + 2*lam*<B~,Sxy> + lam^2 <B~^T B~, Sxx>  where <B, Sxy> = sum_ts B_ts (Sxy)_{ts}? see note below
        # y_j' B x_j = sum_{t,s} y_{j,t} B_{ts} x_{j,s} = sum_{ts} B_ts (Syx)_{ts}, with Syx = sum y x'  = Sxy'
        Syx = np.transpose(self.Sxy, (0, 2, 1)).reshape(R, m * m)
        Sxx = self.Sxx.reshape(R, m * m)
        lin = Syx @ Bflat.T                                          # (R,G)  sum_j y_j' B~ x_j
        quad = Sxx @ BBflat.T                                        # (R,G)  sum_j x_j' B~'B~ x_j
        return lin, quad

def mle_a(stats):
    lin, quad = stats.S_grid()
    S = self_S = stats.Syy[:, None] + 2 * lam * lin + lam ** 2 * quad
    return agrid[np.argmin(S, axis=1)], S

def mle_lam_a(stats, lam_lo=0.4, lam_hi=2.5):
    lin, quad = stats.S_grid()
    lam_hat = np.clip(-lin / np.maximum(quad, 1e-300), lam_lo, lam_hi)
    S = stats.Syy[:, None] + 2 * lam_hat * lin + lam_hat ** 2 * quad
    return agrid[np.argmin(S, axis=1)]

def bayes_x(stats):
    _, S = mle_a(stats)
    lp = -S / (2 * sig_tau ** 2) + logprior[None]
    lp -= lp.max(axis=1, keepdims=True)
    w = np.exp(lp); w /= w.sum(axis=1, keepdims=True)
    return w @ Xgrid

def xstar_of(a_hat):
    w = 2 + (m - 2) * (1 - a_hat)
    x = np.tile(((1 - a_hat) / w)[:, None], (1, m)); x[:, 0] = 1 / w; x[:, -1] = 1 / w
    return x * X0

upd = sorted(set(list(range(1, 31)) + [int(np.ceil(30 * 1.03 ** j)) for j in range(1, 400) if 30 * 1.03 ** j <= K]))
rec = sorted(set(int(v) for v in np.unique(np.round(np.logspace(0, np.log10(K), 45)))))

algs = ["SGD-R", "CE-MLE(a)", "Bayes-CE(a)", "CE-MLE(lam,a)"]
state = {n: dict(cum=np.zeros(R), rows=[]) for n in algs}
# initial schedules
x_sgd = np.tile(np.ones(m) * X0 / m, (R, 1))
x_ce = {n: np.tile(h3.xstar_ow(m, a_c, X0), (R, 1)) for n in algs[1:]}
stats = {n: Stats() for n in algs[1:]}
t0 = time.time()
for k in range(1, K + 1):
    eps = rng.standard_normal((R, m))                                # common random numbers: increments dP_t/sig_tau, t=0..m-1
    # ---- SGD-R
    ex = excess_r(x_sgd); state["SGD-R"]["cum"] += ex
    M = np.zeros((R, m)); M[:, 1:] = sig_tau * np.cumsum(eps[:, : m - 1], axis=1)
    D = np.einsum('rts,rs->rt', L_true, x_sgd)
    r = D - M
    g = lam * x_sgd + r + r[:, ::-1]                                  # g0 = lam
    eta = 1.0 / (mu0 * (k + k0))
    x_sgd_new = x_sgd - eta * (g @ Pi)
    # ---- CE learners: observe increments y = sig*eps - B x
    for n in algs[1:]:
        ex = excess_r(x_ce[n]); state[n]["cum"] += ex
        y = sig_tau * eps - np.einsum('rts,rs->rt', B_true, x_ce[n])
        stats[n].add(x_ce[n], y)
    x_sgd = x_sgd_new
    if k in upd:
        a_hat, _ = mle_a(stats["CE-MLE(a)"]); x_ce["CE-MLE(a)"] = xstar_of(a_hat)
        x_ce["Bayes-CE(a)"] = bayes_x(stats["Bayes-CE(a)"])
        x_ce["CE-MLE(lam,a)"] = xstar_of(mle_lam_a(stats["CE-MLE(lam,a)"]))
    if k in rec:
        for n in algs:
            c = state[n]["cum"]
            state[n]["rows"].append((k, float(c.mean()), float(c.std(ddof=1) / np.sqrt(R))))
print("sim seconds", round(time.time() - t0, 1), flush=True)

# ---- lower bound & sharp constants
lbc = h3.lb_tangent(m, lam, sig_tau, a_c, ell, 0.25)
LBs = {k: float(h3.LB_solve(k, lbc["c_Rprime"], lbc["beta"], lbc["B_coef"], lbc["J_prior"])) for k in rec}
csharp_prior = 0.0
w_acc = 0.0
for a, p in zip(gridp[::10], pdf[::10]):
    Gm = lam * a ** np.abs(Dm); dx = h3.dxstar_ow(m, a, X0)
    I1 = float(np.sum((h3.dB_matrix(m, lam, a) @ h3.xstar_ow(m, a, X0)) ** 2)) / sig_tau ** 2
    csharp_prior += p * 0.5 * dx @ Gm @ dx / I1; w_acc += p
csharp_prior /= w_acc
ex_sgd = exact_sgd_regret(lam * a_c ** np.abs(Dm), sig_tau, np.ones(m) / m, 2, mu0=mu0, k0=k0)
res = dict(m=m, K=K, R=R, seed=SEED, a_c=a_c, ell=ell, mu0=mu0, Lam0=Lam0, k0=k0, csharp_prior_mean=float(csharp_prior),
           lb_constants=lbc, algs={})
for n in algs:
    rows = state[n]["rows"]
    ks = np.array([r_[0] for r_ in rows]); cs = np.array([r_[1] for r_ in rows]); se = np.array([r_[2] for r_ in rows])
    sel = ks >= K / 30
    slope = float(np.polyfit(np.log(ks[sel]), cs[sel], 1)[0])
    # log-log slope of cumulative regret (1.0 = linear regret; small = sublinear/log)
    ll = float(np.polyfit(np.log(ks[sel]), np.log(cs[sel]), 1)[0])
    viol = [(int(k_), float(c_), LBs[int(k_)]) for k_, c_, s_ in zip(ks, cs, se) if c_ + 3 * s_ < LBs[int(k_)]]
    res["algs"][n] = dict(rows=[dict(k=int(a_), cum=b_, se=c_, LB=LBs[int(a_)]) for a_, b_, c_ in rows],
                          slope_vs_lnK=slope, loglog_slope=ll, LB_violations=viol)
    print(n, "slope vs lnK", round(slope, 3), "loglog slope", round(ll, 3), "final cum", round(cs[-1], 2),
          "LB viol", len(viol), flush=True)
res["sharp_heuristic_slope"] = float(csharp_prior)
res["SGD_asym_constant_at_center"] = ex_sgd["c_asym"]
print("E_prior c_sharp", csharp_prior, "SGD c_asym(center)", ex_sgd["c_asym"])
json.dump(res, open(os.path.join(OUT, f"p26_exp3b_bayes_simulation_sig{SIG}_seed{SEED}.json"), "w"), indent=1)
