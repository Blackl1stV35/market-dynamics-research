"""Exp 6 -- what if the learner sees ONLY the scalar realised shortfall of each episode? (Proposition C
context: NOT a proof.)  OW family, (lambda, a) both unknown.
  L1 dither-and-fit: x_k = x*(a_hat) + s_k*zeta_k*u, zeta_k = c*k^(-1/4), u = tangent direction; profile-MLE
     of (lambda,a) on all cost data (sufficient statistics: J is linear in the schedule autocorrelations).
  L2 block-then-CE: episode 1 plays the block (X0,0,..,0) (cost 0.5*lambda*X0^2 with ZERO timing noise, so
     lambda is revealed up to the observation floor), then plain certainty equivalence with lambda_hat.
Cost noise = timing noise sigma_tau*sum_u eps_u*(X0-X_u) (design dependent) + floor noise N(0, floor^2).
Predictions: floor>0: L1 ~ K^(1/2), L2 stalls (linear regret, incomplete learning); floor=0: L2 ~ log K."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *
import importlib.util
spec = importlib.util.spec_from_file_location("h3", os.path.join(os.path.dirname(__file__), "p26_exp3a_helpers.py"))
h3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(h3)

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)
K = int(sys.argv[1]) if len(sys.argv) > 1 else 30000
R = int(sys.argv[2]) if len(sys.argv) > 2 else 100
FLOOR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.01
CZ = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 91
SIGT = float(sys.argv[6]) if len(sys.argv) > 6 else 0.1
m, sig_tau, X0 = 10, SIGT, 1.0
a_c, ell = 0.7, 0.2
a_lo, a_hi = a_c - ell / 2, a_c + ell / 2
rng = np.random.default_rng(SEED)

gridp = np.linspace(a_lo, a_hi, 20001)
pdf = (2 / ell) * np.cos(np.pi * (gridp - a_c) / ell) ** 2
cdf = np.cumsum(pdf); cdf /= cdf[-1]
a_true = np.interp(rng.uniform(size=R), cdf, gridp)
lam_true = rng.uniform(0.7, 1.4, size=R)
idx = np.arange(m); Dm = np.abs(np.subtract.outer(idx, idx))
Gam_true = lam_true[:, None, None] * a_true[:, None, None] ** Dm[None]
xs_true = np.stack([h3.xstar_ow(m, a, X0) for a in a_true])
Gg = 300
agrid = np.linspace(a_lo, a_hi, Gg)
w = np.ones(m) * 2; w[0] = 1
phi = 0.5 * w[None, :] * agrid[:, None] ** np.arange(m)[None, :]          # (G,m): J^(x;a) = sum_l phi_l(a) c_l(x)
Xgrid = np.stack([h3.xstar_ow(m, a, X0) for a in agrid])
u = np.zeros(m); u[0] = u[-1] = m - 2; u[1:-1] = -2; u /= np.linalg.norm(u)

def autocorr(x):
    return np.stack([(x[:, : m - l] * x[:, l:]).sum(axis=1) for l in range(m)], axis=1)   # (R,m)

def excess(x):
    d = x - xs_true
    return 0.5 * np.einsum('ri,rij,rj->r', d, Gam_true, d)

def cost_draw(x, eps):
    Jx = 0.5 * np.einsum('ri,rij,rj->r', x, Gam_true, x)
    Xc = np.cumsum(x, axis=1)                                             # X_u
    timing = sig_tau * np.sum(eps[:, : m - 1] * (X0 - Xc[:, : m - 1]), axis=1)
    return Jx + timing + FLOOR * rng.standard_normal(R)

class CStats:
    def __init__(self):
        self.sy = np.zeros((R, m)); self.Scc = np.zeros((R, m, m)); self.syy = np.zeros(R)
    def add(self, x, y):
        c = autocorr(x)
        self.sy += y[:, None] * c; self.Scc += c[:, :, None] * c[:, None, :]; self.syy += y * y
    def a_hat(self, lam_fixed=None):
        N = self.sy @ phi.T                                                # (R,G)
        Dq = np.einsum('gi,rij,gj->rg', phi, self.Scc, phi)
        if lam_fixed is None:
            lam_hat = np.clip(N / np.maximum(Dq, 1e-300), 0.3, 3.0)
        else:
            lam_hat = lam_fixed[:, None] * np.ones((1, Gg))
        S = self.syy[:, None] - 2 * lam_hat * N + lam_hat ** 2 * Dq
        i = np.argmin(S, axis=1)
        return agrid[i], lam_hat[np.arange(R), i]

def xstar_of(a_hat):
    w_ = 2 + (m - 2) * (1 - a_hat)
    x = np.tile(((1 - a_hat) / w_)[:, None], (1, m)); x[:, 0] = 1 / w_; x[:, -1] = 1 / w_
    return x * X0

upd = sorted(set(list(range(1, 31)) + [int(np.ceil(30 * 1.04 ** j)) for j in range(1, 400) if 30 * 1.04 ** j <= K]))
rec = sorted(set(int(v) for v in np.unique(np.round(np.logspace(0, np.log10(K), 40)))))
algs = ["L1-dither", "L2-block-then-CE"]
cum = {n: np.zeros(R) for n in algs}
rows = {n: [] for n in algs}
st = {n: CStats() for n in algs}
x1 = np.tile(h3.xstar_ow(m, a_c, X0), (R, 1))
x2 = np.tile(np.eye(m)[0] * X0, (R, 1))                                    # first episode: block
lam2 = None
for k in range(1, K + 1):
    eps = rng.standard_normal((R, m))
    # L1
    zeta = CZ * k ** (-0.25)
    s = rng.choice([-1.0, 1.0], size=R)
    xa = x1 + (s * zeta)[:, None] * u[None, :]
    cum["L1-dither"] += excess(xa)
    st["L1-dither"].add(xa, cost_draw(xa, eps))
    # L2
    cum["L2-block-then-CE"] += excess(x2)
    y2 = cost_draw(x2, eps)
    st["L2-block-then-CE"].add(x2, y2)
    if k == 1:
        lam2 = 2 * y2 / X0 ** 2                                              # revealed scale (timing noise = 0 for the block)
    if k in upd:
        a_h, _ = st["L1-dither"].a_hat(); x1 = xstar_of(a_h)
        a_h2, _ = st["L2-block-then-CE"].a_hat(lam_fixed=lam2); x2 = xstar_of(a_h2)
    if k in rec:
        for n in algs:
            rows[n].append((k, float(cum[n].mean()), float(cum[n].std(ddof=1) / np.sqrt(R))))
out = dict(K=K, R=R, floor=FLOOR, c_zeta=CZ, sig_tau=SIGT, seed=SEED, algs={})
for n in algs:
    ks = np.array([r_[0] for r_ in rows[n]], float); cs = np.array([r_[1] for r_ in rows[n]])
    sel = ks >= K / 30
    p = float(np.polyfit(np.log(ks[sel]), np.log(cs[sel]), 1)[0])
    A = np.polyfit(np.log(ks[sel]), cs[sel], 1)
    resid_log = float(np.sqrt(np.mean((np.polyval(A, np.log(ks[sel])) - cs[sel]) ** 2)))
    # power-law fit cs = b*K^0.5
    b = float(np.sum(cs[sel] * np.sqrt(ks[sel])) / np.sum(ks[sel]))
    resid_sqrt = float(np.sqrt(np.mean((b * np.sqrt(ks[sel]) - cs[sel]) ** 2)))
    # local exponent between K/10 and K
    kk = [r_ for r_ in rows[n]]
    out["algs"][n] = dict(loglog_slope=p, rmse_log_model=resid_log, rmse_sqrt_model=resid_sqrt,
                          rows=[dict(k=r_[0], cum=r_[1], se=r_[2]) for r_ in rows[n]])
    print(n, "floor", FLOOR, "loglog slope of cum regret", round(p, 3), "rmse(A ln K + B)", round(resid_log, 4),
          "rmse(b sqrt K)", round(resid_sqrt, 4), "final cum", round(cs[-1], 3), flush=True)
json.dump(out, open(os.path.join(OUT, f"p26_exp6_cost_only_sig{SIGT}_floor{FLOOR}_c{CZ}_seed{SEED}.json"), "w"), indent=1)
