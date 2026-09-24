"""Exp 5 -- failure controls (pre-registered P6) and the necessity of a valid mu lower bound (A5).
 (i)  time-inhomogeneous kernel (non-Toeplitz): optimum not palindromic -> SGD-R has LINEAR regret.
 (ii) risk-averse objective (known risk term added): optimum not palindromic -> LINEAR regret, both when the
      iterate is forced palindromic and when it is not (reflection then biased).
 (iii) step size built from mu0 = c*mu with c in {0.25,...,4}: exact recursion; predicted regret exponent
      1 - 2*beta_min for beta_min = mu/mu0 < 1/2 (polynomial), log^2 at 1/2, log for > 1/2."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *

OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)
m = 10; sig_tau = 0.3; X0 = 1.0
KMAX = 20000; R = 200
res = {}

def run_general(rng, Gam_true, L_true, g0, xs, project, K, R, mu0, k0, gradient_extra=None, reflect=True):
    """SGD with reflected gradient on a general (possibly non-Toeplitz) environment.
    project: matrix applied to the step (Pi for palindromic-constrained, I - 11'/m for sum-only)."""
    x = np.tile(np.ones(m) * X0 / m, (R, 1))
    rec = sorted(set(int(v) for v in np.unique(np.round(np.logspace(0, np.log10(K), 30)))))
    out = {}
    for k in range(1, K + 1):
        if k in rec:
            d = x - xs
            out[k] = float((0.5 * np.einsum('ri,ij,rj->r', d, Gam_true, d)).mean())
        M = draw_M(rng, R, m, sig_tau)
        D = x @ L_true.T
        r = D - M
        g = g0 * x + r + (r[:, ::-1] if reflect else 0)
        if gradient_extra is not None:
            g = g + gradient_extra(x)
        eta = 1.0 / (mu0 * (k + k0))
        x = x - eta * (g @ project)
    return out

# ---------------------------------------------------------------- (i) time-inhomogeneous kernel
a, lam, g0 = 0.7, 1.0, 2.0
lam_s = lam * (1 + 0.8 * np.arange(m) / (m - 1))                 # impact amplitude depends on the trade's time-of-day
L_ti = np.zeros((m, m))
for t in range(m):
    for s in range(t):
        L_ti[t, s] = lam_s[s] * a ** (t - s)
Gam_ti = g0 * np.eye(m) + L_ti + L_ti.T
ev = np.linalg.eigvalsh(Gam_ti)
assert ev.min() > 0, ev.min()
print("(i) Gamma_ti eigenvalue range", ev.min(), ev.max(), flush=True)
xs_ti = optimum(Gam_ti)
Pi = projector_V(m)
U = basis_V(m); Hm = U.T @ Gam_ti @ U; hv = np.linalg.eigvalsh(Hm)
mu0, Lam0 = hv.min(), hv.max(); k0 = int(np.ceil(2 * Lam0 / mu0)) - 1
# best palindromic point
x0 = np.ones(m) * X0 / m
v = -np.linalg.solve(Hm, U.T @ Gam_ti @ x0)
x_pal = x0 + U @ v
floor_i = float(0.5 * (x_pal - xs_ti) @ Gam_ti @ (x_pal - xs_ti))
rng = np.random.default_rng(51)
out_i = run_general(rng, Gam_ti, L_ti, g0, xs_ti, Pi, KMAX, R, mu0, k0)
res["time_inhomogeneous"] = dict(eig_min=float(ev.min()), palindromic_asymmetry_of_xstar=float(np.abs(xs_ti - xs_ti[::-1]).max()),
                                 linear_regret_floor_per_episode=floor_i, per_episode_regret=out_i)
print("(i) floor per-episode regret", floor_i, " sim at K:", {k: round(v_, 6) for k, v_ in list(out_i.items())[-4:]}, flush=True)

# ---------------------------------------------------------------- (ii) risk-averse
a, lam, g0 = 0.7, 1.0, 1.0
Gam0, L0 = build_kernel(g0, ow_kernel(lam, a, m))
S = np.tril(np.ones((m, m)), k=-1)                                # Q_t = X0 - sum_{s<t} x_s = X0 - (S x)_t
phi = 0.15
Grisk = phi * S.T @ S                                             # risk cost 0.5*phi*|Q|^2 -> Hessian phi S'S
lin_risk = lambda x: phi * (x @ S.T @ S - X0 * (np.ones(m) @ S))  # gradient of 0.5*phi*|X0 1 - S x|^2 = phi S'(S x - X0 1)
Gam_r = Gam0 + Grisk
def J_r(x): return 0.5 * x @ Gam0 @ x + 0.5 * phi * np.sum((X0 * np.ones(m) - S @ x) ** 2)
# optimum of the risk-averse problem: min over 1'x=X0
Aq = Gam_r; bq = phi * X0 * S.T @ np.ones(m)                        # minimise 0.5 x'Gam_r x - b'x  s.t. 1'x = X0
# KKT
KKT = np.block([[Aq, np.ones((m, 1))], [np.ones((1, m)), np.zeros((1, 1))]])
sol = np.linalg.solve(KKT, np.concatenate([bq, [X0]]))
xs_r = sol[:m]
def excess_r(x):
    return J_r(x) - J_r(xs_r)
Ur = basis_V(m)
def run_risk(rng, project, K, R, forced_pal):
    Hm2 = Ur.T @ Gam_r @ Ur; hv2 = np.linalg.eigvalsh(Hm2)
    mu0r, Lam0r = hv2.min(), hv2.max(); k0r = int(np.ceil(2 * Lam0r / mu0r)) - 1
    x = np.tile(np.ones(m) * X0 / m, (R, 1))
    rec = sorted(set(int(v) for v in np.unique(np.round(np.logspace(0, np.log10(K), 30)))))
    out = {}
    for k in range(1, K + 1):
        if k in rec:
            out[k] = float(np.mean([excess_r(xx) for xx in x[:50]]))
        M = draw_M(rng, R, m, sig_tau)
        D = x @ L0.T
        r = D - M
        g = g0 * x + r + r[:, ::-1] + lin_risk(x)
        eta = 1.0 / (mu0r * (k + k0r))
        x = x - eta * (g @ project)
    return out
rng = np.random.default_rng(52)
out_ii_pal = run_risk(rng, Pi, 5000, 100, True)
P_sum = np.eye(m) - np.ones((m, m)) / m
rng = np.random.default_rng(53)
out_ii_free = run_risk(rng, P_sum, 5000, 100, False)
# floor of the palindromic-constrained problem
Hm2 = Ur.T @ Gam_r @ Ur
x0v = np.ones(m) * X0 / m
gvec = Gam_r @ x0v - bq
vv = -np.linalg.solve(Hm2, Ur.T @ gvec)
x_pal_r = x0v + Ur @ vv
floor_ii = float(excess_r(x_pal_r))
res["risk_averse"] = dict(phi=phi, xstar_asymmetry=float(np.abs(xs_r - xs_r[::-1]).max()),
                          floor_palindromic_constrained=floor_ii, per_episode_regret_palindromic=out_ii_pal,
                          per_episode_regret_unconstrained_reflected=out_ii_free)
print("(ii) x* asymmetry", np.abs(xs_r - xs_r[::-1]).max(), "floor", floor_ii,
      "pal sim", {k: round(v_, 6) for k, v_ in list(out_ii_pal.items())[-3:]},
      "free sim", {k: round(v_, 6) for k, v_ in list(out_ii_free.items())[-3:]}, flush=True)

# ---------------------------------------------------------------- (iii) wrong mu0
a, lam, g0 = 0.7, 1.0, 1.0
Gam0, L0 = build_kernel(g0, ow_kernel(lam, a, m))
res["mu_misspecification"] = []
K3 = 200000
for c in (0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
    Uu = basis_V(m); Hh = Uu.T @ Gam0 @ Uu; hh = np.linalg.eigvalsh(Hh); mu_true = hh.min()
    mu0c = c * mu_true
    k0c = int(np.ceil(2 * hh.max() / mu0c)) - 1
    ex = exact_sgd_regret(Gam0, sig_tau, np.ones(m) / m, K3, mu0=mu0c, k0=k0c)
    cum = np.cumsum(ex["R"])
    ks = np.array([1e3, 1e4, 1e5, 2e5])
    cs = np.array([cum[int(k) - 1] for k in ks])
    slope_loglog = float(np.polyfit(np.log(ks[1:]), np.log(cs[1:]), 1)[0])
    beta_min = mu_true / mu0c
    pred = None if beta_min > 0.5 else 1 - 2 * beta_min
    res["mu_misspecification"].append(dict(c=c, beta_min=beta_min, cum_at=dict(zip(map(str, ks), cs.tolist())),
                                           loglog_slope_of_cumulative=slope_loglog, predicted_exponent=pred))
    print("(iii) mu0/mu =", c, "beta_min", round(beta_min, 3), "loglog slope cum regret", round(slope_loglog, 3),
          "pred exponent", pred, flush=True)
# (iii-b) asymptotic power-law decay of the second moment in the slowest direction (scalar recursion)
Uu = basis_V(m); Hh = Uu.T @ Gam0 @ Uu; hh = np.linalg.eigvalsh(Hh); mu_true = hh.min()
res["mu_misspecification_scalar"] = []
for c in (0.5, 1.0, 2.0, 3.0, 4.0):
    mu0c = c * mu_true; k0c = int(np.ceil(2 * hh.max() / mu0c)) - 1
    hmin = mu_true; sigma2 = 1.0
    a_t = 1.0; vals = {}
    for k in range(1, 2_000_001):
        t = k + k0c
        a_t = (1 - hmin / (mu0c * t)) ** 2 * a_t + sigma2 / (mu0c * t) ** 2
        if k in (100_000, 200_000, 500_000, 1_000_000, 2_000_000):
            vals[k] = a_t
    slope = float(np.log(vals[2_000_000] / vals[200_000]) / np.log(2_000_000 / 200_000))
    beta = hmin / mu0c
    res["mu_misspecification_scalar"].append(dict(c=c, beta=beta, loglog_slope_a_t=slope, predicted=-min(2 * beta, 1.0)))
    print("(iii-b) mu0/mu", c, "beta", round(beta, 3), "slope of a_t", round(slope, 3), "pred", -min(2 * beta, 1.0), flush=True)
json.dump(res, open(os.path.join(OUT, "p26_exp5_failure_controls.json"), "w"), indent=1)
