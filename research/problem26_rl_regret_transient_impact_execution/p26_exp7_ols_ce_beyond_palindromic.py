"""Exp 7 (EXPLORATORY, not part of a theorem) -- a kernel-estimating certainty-equivalent learner (OLS on the
increment regression, nonparametric in the m-1 kernel values) versus SGD-R.
  * risk-neutral (phi=0): compares the constants of OLS-CE and SGD-R;
  * risk-averse (phi>0, optimum NOT palindromic): SGD-R fails (exp5); does OLS-CE still give log-K-like regret?
Nothing here is proved.  The point is to avoid asserting a rate for the non-palindromic case that the numerics contradict."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *
import importlib.util
spec = importlib.util.spec_from_file_location("h3", os.path.join(os.path.dirname(__file__), "p26_exp3a_helpers.py"))
h3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(h3)
OUT = os.path.join(os.path.dirname(__file__), "results"); os.makedirs(OUT, exist_ok=True)

K = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
R = int(sys.argv[2]) if len(sys.argv) > 2 else 200
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 606
m, lam, a, sig, X0 = 10, 1.0, 0.7, 0.1, 1.0
g0 = lam
rng = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence(SEED).spawn(1)[0]))
G_true = ow_kernel(lam, a, m)
Gam0, L0 = build_kernel(g0, G_true)
S = np.tril(np.ones((m, m)), k=-1)
Pi = projector_V(m)
U = basis_V(m)


def make_problem(phi):
    Gam_r = Gam0 + phi * S.T @ S
    b = phi * X0 * S.T @ np.ones(m)
    KKT = np.block([[Gam_r, np.ones((m, 1))], [np.ones((1, m)), np.zeros((1, 1))]])
    xs = np.linalg.solve(KKT, np.concatenate([b, [X0]]))[:m]
    def Jf(x):
        return 0.5 * np.einsum('...i,ij,...j->...', x, Gam0, x) + 0.5 * phi * np.sum((X0 - x @ S.T) ** 2, axis=-1)
    return Gam_r, b, xs, Jf


def solve_qp(Gam_hat, phi, b):
    Gm = Gam_hat + phi * S.T @ S
    KKT = np.block([[Gm, np.ones((m, 1))], [np.ones((1, m)), np.zeros((1, 1))]])
    return np.linalg.solve(KKT, np.concatenate([b, [X0]]))[:m]


def diff_design_batch(x):
    """Batched A_d[r, t, j] = dx[r, t-j] for t >= j else 0 (j = l-1), dx_u = x_u - x_{u-1}, x_{-1} = 0; shape (R, m-1, m-1)."""
    dx = np.diff(np.concatenate([np.zeros((x.shape[0], 1)), x], axis=1), axis=1)
    T_, J_ = np.meshgrid(np.arange(m - 1), np.arange(m - 1), indexing='ij')
    idx = T_ - J_
    return np.where((idx >= 0)[None], dx[:, np.clip(idx, 0, None)], 0.0)


def run(phi, use_sgd, label):
    Gam_r, b, xs, Jf = make_problem(phi)
    Jstar = Jf(xs)
    x = np.tile(np.ones(m) * X0 / m, (R, 1))
    cum = np.zeros(R); rows = []
    rec = sorted(set(int(v) for v in np.unique(np.round(np.logspace(0, np.log10(K), 40)))))
    if use_sgd:
        Uv = basis_V(m); hv = np.linalg.eigvalsh(Uv.T @ Gam_r @ Uv); mu0, Lam0 = hv.min(), hv.max()
        k0 = int(np.ceil(2 * Lam0 / mu0)) - 1
    else:
        SAA = np.zeros((R, m - 1, m - 1)); SAy = np.zeros((R, m - 1))
        Ad_b = diff_design_batch(x); AtA_b = np.einsum('rtj,rtl->rjl', Ad_b, Ad_b)
        upd = set(list(range(1, 31)) + [int(np.ceil(30 * 1.04 ** j)) for j in range(1, 400) if 30 * 1.04 ** j <= K])
    for k in range(1, K + 1):
        cum += Jf(x) - Jstar
        eps = rng.standard_normal((R, m))
        if use_sgd:
            M = np.zeros((R, m)); M[:, 1:] = sig * np.cumsum(eps[:, : m - 1], axis=1)
            r = x @ L0.T - M
            g = g0 * x + r + r[:, ::-1] + (phi * (x @ S.T @ S - X0 * (np.ones(m) @ S)) if phi > 0 else 0.0)
            x = x - (1.0 / (mu0 * (k + k0))) * (g @ Pi)
        else:
            # increments of quotes q_{t+1}-q_t, t=0..m-2, for each replicate
            D = x @ L0.T                                                    # D_t (pre-trade impact), t = 0..m-1
            Dnext = np.concatenate([D[:, 1:], (a * (D[:, -1] + lam * x[:, -1]))[:, None]], axis=1)
            y_full = sig * eps - (Dnext - D)
            y = y_full[:, : m - 1]
            SAA += AtA_b
            SAy += np.einsum('rtj,rt->rj', Ad_b, y)
            if k in upd:
                xn = np.empty_like(x)
                for rr in range(R):
                    Gh = -np.linalg.solve(SAA[rr] + 1e-9 * np.eye(m - 1), SAy[rr])
                    Gm, _ = build_kernel(g0, Gh)
                    w, V = np.linalg.eigh(Gm); w = np.maximum(w, 0.05); Gm = (V * w) @ V.T
                    xn[rr] = solve_qp(Gm - g0 * 0 + 0, phi, b)                # Gm already includes g0 on the diagonal
                x = xn
                Ad_b = diff_design_batch(x); AtA_b = np.einsum('rtj,rtl->rjl', Ad_b, Ad_b)
        if k in rec:
            rows.append(dict(k=k, cum=float(cum.mean()), se=float(cum.std(ddof=1) / np.sqrt(R)),
                             per_episode=float((Jf(x) - Jstar).mean())))
    ks = np.array([r_["k"] for r_ in rows], float); cs = np.array([r_["cum"] for r_ in rows])
    sel = ks >= K / 30
    slope = float(np.polyfit(np.log(ks[sel]), cs[sel], 1)[0]); ll = float(np.polyfit(np.log(ks[sel]), np.log(cs[sel]), 1)[0])
    print(label, "phi", phi, "slope vs lnK", round(slope, 4), "loglog", round(ll, 3), "final cum", round(cs[-1], 4),
          "per-episode at end", round(rows[-1]["per_episode"], 8), flush=True)
    return dict(label=label, phi=phi, slope_vs_lnK=slope, loglog_slope=ll, rows=rows, J_star=float(Jstar),
                xstar_asymmetry=float(np.abs(xs - xs[::-1]).max()))

t0 = time.time()
res = dict(K=K, R=R, seed=SEED, m=m, a=a, lam=lam, sig=sig, runs=[])
res["runs"].append(run(0.0, False, "OLS-CE"))
res["runs"].append(run(0.0, True, "SGD-R"))
res["runs"].append(run(0.15, False, "OLS-CE"))
res["runs"].append(run(0.15, True, "SGD-R(reflected; biased)"))
ex = exact_sgd_regret(Gam0, sig, np.ones(m) / m, 2)
res["c_asym_SGD_riskneutral"] = ex["c_asym"]
print("SGD c_asym (risk-neutral)", ex["c_asym"], "seconds", round(time.time() - t0, 1))
json.dump(res, open(os.path.join(OUT, f"p26_exp7_ols_ce_beyond_palindromic_seed{SEED}.json"), "w"), indent=1)
