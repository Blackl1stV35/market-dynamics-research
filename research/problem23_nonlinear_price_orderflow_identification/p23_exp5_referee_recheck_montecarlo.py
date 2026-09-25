"""
Problem 23, Experiment 5 -- FRESH Monte Carlo re-check of the independent referee's
findings (2026-09-25).  Written from scratch: own 2-D Newton solver (the note's used a
1-D reduction), own accumulators, seeds and RNG streams different from exp2/exp3
(np.random.SeedSequence entropy 20260925 spawned per task).  Does not import p23_common.py.

Structural system (deviations from the reference point), e = shock scale:
    y = b x + p x^2 + e u ,   x = c y + q y^2 + e v ,   (b,c,p,q) = (0.35,-0.2,-1.8,0.9)
    linear comparison system: p = q = 0 (solved in closed form, no solver).

Parts
  1. Gaussian shocks, common random numbers, curved minus linear:  gap/e^4 with batch-based
     standard errors, against the closed-form e^4 coefficient from exp4 (referee finding 1,
     and the note's 'not derived in closed form' remark).
  2. Mean channel, END TO END at a single scale (referee finding 2): two Gaussian regimes,
     estimate (b,c) from the regime covariances only (Rigobon least squares), then (p,q)
     from the regime differences of sample MEANS using the leading-order formula
         E[x] = (c p Var x + q Var y)/gamma,   E[y] = (p Var x + b q Var y)/gamma .
  3. Single-scale Rigobon estimate of (b,c) under skewed (gamma) vs Gaussian shocks
     (referee finding 3: at one scale the h^3 term contaminates the 'leading-order' fit).
  4. Uncorrelated, marginally symmetric but NOT independent shocks with E[u^2 v] != 0
     (referee finding 4): the curvature term survives at order e^3.

Run: python p23_exp5_referee_recheck_montecarlo.py     (a few minutes, < 200 MB)
Output: results/p23_exp5_referee_recheck_montecarlo.json
"""
import json
import os
import time

import numpy as np
from scipy.optimize import least_squares

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)

B, C, P, Q = 0.35, -0.20, -1.8, 0.9
GAM = 1 - B * C
BATCH = 500_000
ROOT = np.random.SeedSequence(20260925)
_stream = iter(ROOT.spawn(10_000))


def rng():
    return np.random.default_rng(next(_stream))


# ------------------------------------------------------------------ solvers
def solve_curved(eps_r, eps_f, b=B, p=P, c=C, q=Q):
    """2-D Newton on F1 = y - b x - p x^2 - eps_r, F2 = x - c y - q y^2 - eps_f, from the linear solution."""
    g = 1 - b * c
    x = (c * eps_r + eps_f) / g
    y = (eps_r + b * eps_f) / g
    for _ in range(40):
        F1 = y - b * x - p * x * x - eps_r
        F2 = x - c * y - q * y * y - eps_f
        a11 = -(b + 2 * p * x)
        a22 = -(c + 2 * q * y)
        det = a11 * a22 - 1.0
        dx = (-F1 * a22 + F2) / det
        dy = (-F2 * a11 + F1) / det
        x += dx
        y += dy
        if max(np.max(np.abs(dx)), np.max(np.abs(dy))) < 1e-15:
            break
    F1 = y - b * x - p * x * x - eps_r
    F2 = x - c * y - q * y * y - eps_f
    ok = (np.abs(F1) < 1e-11) & (np.abs(F2) < 1e-11)
    return x, y, ok


def solve_linear(eps_r, eps_f, b=B, c=C):
    g = 1 - b * c
    return (c * eps_r + eps_f) / g, (eps_r + b * eps_f) / g


# ------------------------------------------------------------------ shocks
def draw_gauss(n, su, sv, r):
    return r.normal(0, np.sqrt(su), n), r.normal(0, np.sqrt(sv), n)


def draw_gamma(n, su, sv, r):
    k = 2.0
    g1 = (r.gamma(k, 1.0, n) - k) / np.sqrt(k)
    g2 = (r.gamma(k, 1.0, n) - k) / np.sqrt(k)
    return g1 * np.sqrt(su), g2 * np.sqrt(sv)


def draw_uncorr_dependent(n, su, sv, r):
    """u = sqrt(3 su) t, v = sqrt(12 sv)(|t| - 1/2), t ~ U(-1,1):
    Var u = su, Var v = sv, Cov(u,v) = 0, both marginally symmetric, NOT independent;
    E[u^2 v] = su * sqrt(12 sv)/4 != 0, all other third moments 0."""
    t = r.uniform(-1, 1, n)
    return np.sqrt(3 * su) * t, np.sqrt(12 * sv) * (np.abs(t) - 0.5)


# ------------------------------------------------------------------ accumulator (Chan pooling)
class Acc:
    def __init__(self):
        self.n = 0
        self.m = np.zeros(2)
        self.M2 = np.zeros((2, 2))

    def add(self, x, y):
        n = len(x)
        mb = np.array([x.mean(), y.mean()])
        d = np.vstack([x - mb[0], y - mb[1]])
        M2b = d @ d.T
        tot = self.n + n
        delta = mb - self.m
        self.M2 = self.M2 + M2b + np.outer(delta, delta) * self.n * n / tot
        self.m = self.m + delta * n / tot
        self.n = tot

    def mean(self):
        return self.m.copy()

    def cov(self):
        return self.M2 / (self.n - 1)


# ------------------------------------------------------------------ Rigobon LS
def rigobon_fit(covs, starts=((0.0, 0.0), (0.5, -0.5), (-0.5, 0.5), (0.3, 0.3))):
    """covs: list over regimes of 2x2 covariance matrices of (x, y).  Fit (b,c, su_s, sv_s)
    to the exact reduced form  Var x=(c^2 su+sv)/g^2, Cov=(c su+b sv)/g^2, Var y=(su+b^2 sv)/g^2.
    Variances are absorbed with the shock scale.  Returns best solution and #distinct roots with |bc|<1."""
    S = len(covs)
    scale = np.array([0.5 * (cv[0, 0] + cv[1, 1]) for cv in covs])

    def res(th):
        bb, cc = th[0], th[1]
        su_, sv_ = th[2:2 + S], th[2 + S:]
        g = 1 - bb * cc
        out = []
        for s in range(S):
            out += [((cc**2 * su_[s] + sv_[s]) / g**2 - covs[s][0, 0]) / scale[s],
                    ((cc * su_[s] + bb * sv_[s]) / g**2 - covs[s][0, 1]) / scale[s],
                    ((su_[s] + bb**2 * sv_[s]) / g**2 - covs[s][1, 1]) / scale[s]]
        return np.array(out)

    sols = []
    for b0, c0 in starts:
        x0 = np.concatenate([[b0, c0], [cv[1, 1] for cv in covs], [cv[0, 0] for cv in covs]])
        lo = np.concatenate([[-0.95, -0.95], np.full(2 * S, 1e-12)])
        hi = np.concatenate([[0.95, 0.95], np.full(2 * S, np.inf)])
        r_ = least_squares(res, x0, bounds=(lo, hi), xtol=1e-14, ftol=1e-14, gtol=1e-14)
        if np.max(np.abs(r_.fun)) < 1e-8 and abs(r_.x[0] * r_.x[1]) < 1:
            sols.append(r_.x)
    if not sols:
        return None, 0
    distinct = []
    for s_ in sols:
        if not any(np.allclose(s_[:2], d[:2], atol=1e-5) for d in distinct):
            distinct.append(s_)
    return distinct[0], len(distinct)


def pq_from_means(bh, ch, means, covs):
    """(p,q) from the regime-1 vs regime-2 differences of the sample means (leading-order formula)."""
    g = 1 - bh * ch
    dEx, dEy = means[1][0] - means[0][0], means[1][1] - means[0][1]
    dVx, dVy = covs[1][0, 0] - covs[0][0, 0], covs[1][1, 1] - covs[0][1, 1]
    M = np.array([[ch * dVx, dVy], [dVx, bh * dVy]])
    return np.linalg.solve(M, g * np.array([dEx, dEy]))


# ================================================================== PART 1
def part1():
    ref = None  # closed-form reference values are read from exp4's JSON if present
    p4 = os.path.join(OUT_DIR, "p23_exp4_referee_recheck_symbolic.json")
    if os.path.exists(p4):
        ref = json.load(open(p4))["fourth_order_e4_gaussian_b=0.35_c=-0.2"]["note_system_p=-1.8_q=0.9_su=1.0_sv=1.3"]
    su, sv = 1.0, 1.3
    out = {"closed_form_e4_gap_reference(from exp4)": ref, "per_e": []}
    for e, nb in [(0.05, 24), (0.03, 24), (0.02, 24), (0.012, 24), (0.006, 24)]:
        gaps = {"Var_x": [], "Cov_xy": [], "Var_y": []}
        excl = 0
        for _ in range(nb):
            r = rng()
            u, v = draw_gauss(BATCH, su, sv, r)
            xc, yc, ok = solve_curved(e * u, e * v)
            excl += int((~ok).sum())
            xl, yl = solve_linear(e * u, e * v)
            cc_, cl_ = np.cov(xc[ok], yc[ok]), np.cov(xl[ok], yl[ok])
            gaps["Var_x"].append((cc_[0, 0] - cl_[0, 0]) / e**4)
            gaps["Cov_xy"].append((cc_[0, 1] - cl_[0, 1]) / e**4)
            gaps["Var_y"].append((cc_[1, 1] - cl_[1, 1]) / e**4)
        rec = {"e": e, "n_total": nb * BATCH, "excluded_nonconverged": excl}
        for k, arr in gaps.items():
            arr = np.array(arr)
            rec[f"{k}_gap_over_e4_mean"] = float(arr.mean())
            rec[f"{k}_gap_over_e4_se"] = float(arr.std(ddof=1) / np.sqrt(len(arr)))
        out["per_e"].append(rec)
        print("part1", e, rec["Cov_xy_gap_over_e4_mean"], rec["Cov_xy_gap_over_e4_se"], flush=True)
    return out


# ================================================================== PART 2
def part2():
    out = {"regimes(su,sv)": [[1.0, 1.3], [2.2, 0.6]], "true(b,c,p,q)": [B, C, P, Q], "per_e": []}
    regs = [(1.0, 1.3), (2.2, 0.6)]
    for e, nb in [(0.03, 16), (0.015, 16)]:
        accs = [[Acc() for _ in range(nb)] for _ in regs]     # per-batch accumulators
        excl = 0
        for s, (su, sv) in enumerate(regs):
            for k in range(nb):
                r = rng()
                u, v = draw_gauss(BATCH, su, sv, r)
                x, y, ok = solve_curved(e * u, e * v)
                excl += int((~ok).sum())
                accs[s][k].add(x[ok], y[ok])
        # pipeline per batch and pooled
        def pipeline(acc_pair):
            covs = [a.cov() for a in acc_pair]
            means = [a.mean() for a in acc_pair]
            sol, nroots = rigobon_fit(covs)
            if sol is None:
                return None
            bh, ch = sol[0], sol[1]
            ph, qh = pq_from_means(bh, ch, means, covs)
            return [bh, ch, ph, qh, nroots]
        per_batch = [pipeline([accs[0][k], accs[1][k]]) for k in range(nb)]
        per_batch = np.array([z for z in per_batch if z is not None])
        pooled = []
        for s in range(2):
            A = Acc()
            for k in range(nb):
                # pool the batch accumulators exactly
                a = accs[s][k]
                tot = A.n + a.n
                delta = a.m - A.m
                A.M2 = A.M2 + a.M2 + np.outer(delta, delta) * A.n * a.n / max(tot, 1)
                A.m = A.m + delta * a.n / tot
                A.n = tot
            pooled.append(A)
        pooled_res = pipeline(pooled)
        # what the mean formula predicts for the true parameters, for reference (uses TRUE b,c and observed variances)
        covs_p = [a.cov() for a in pooled]
        means_p = [a.mean() for a in pooled]
        p_true_check = pq_from_means(B, C, means_p, covs_p)
        out["per_e"].append({
            "e": e, "n_per_regime": nb * BATCH, "excluded_nonconverged": excl,
            "pooled_estimate(b,c,p,q,n_distinct_roots)": pooled_res,
            "pooled_(p,q)_using_TRUE_(b,c)": p_true_check.tolist(),
            "batch_mean(b,c,p,q)": per_batch[:, :4].mean(axis=0).tolist(),
            "batch_sd(b,c,p,q)": per_batch[:, :4].std(axis=0, ddof=1).tolist(),
            "batch_se_of_mean(b,c,p,q)": (per_batch[:, :4].std(axis=0, ddof=1) / np.sqrt(len(per_batch))).tolist(),
            "n_batches": int(len(per_batch)),
            "pooled_regime_means(x,y)": [m.tolist() for m in means_p],
            "pooled_regime_variances(Vx,Vy)": [[cv[0, 0], cv[1, 1]] for cv in covs_p],
        })
        print("part2", e, pooled_res, flush=True)
    return out


# ================================================================== PART 3
def part3():
    out = {"regimes(su,sv)": [[1.0, 1.3], [2.2, 0.6]], "true(b,c)": [B, C], "cases": []}
    regs = [(1.0, 1.3), (2.2, 0.6)]
    for fam, drawer in [("gaussian", draw_gauss), ("gamma_k2_skewed", draw_gamma)]:
        for e in (0.05, 0.03, 0.015):
            accs = [Acc(), Acc()]
            for s, (su, sv) in enumerate(regs):
                for _ in range(8):
                    r = rng()
                    u, v = drawer(BATCH, su, sv, r)
                    x, y, ok = solve_curved(e * u, e * v)
                    accs[s].add(x[ok], y[ok])
            sol, nroots = rigobon_fit([a.cov() for a in accs])
            out["cases"].append({"family": fam, "e": e,
                                 "rigobon_b_c": None if sol is None else sol[:2].tolist(),
                                 "n_distinct_roots": nroots,
                                 "bias_b_c": None if sol is None else [sol[0] - B, sol[1] - C]})
            print("part3", fam, e, None if sol is None else sol[:2], flush=True)
    return out


# ================================================================== PART 4
def part4():
    su, sv = 1.0, 1.3
    m21 = su * np.sqrt(12 * sv) / 4
    coef_m21 = (2 * B**2 * C * Q + B * C**3 * P + 4 * B * Q + 5 * C**2 * P) / (B * C - 1)**4   # from exp4 sympy output
    out = {"regime(su,sv)": [su, sv], "E[u^2 v]_exact": m21,
           "formula_coefficient_of_m21_(exp4_sympy)": coef_m21,
           "predicted_e3_coefficient_of_Cov(x,y)_gap": coef_m21 * m21,
           "note_original_formula_prediction": 0.0, "per_e": []}
    for e, nb in [(0.02, 16), (0.01, 16), (0.005, 16)]:
        gaps, m21r, m30r, m03r, m12r, m11r = [], [], [], [], [], []
        for _ in range(nb):
            r = rng()
            u, v = draw_uncorr_dependent(BATCH, su, sv, r)
            xc, yc, ok = solve_curved(e * u, e * v)
            xl, yl = solve_linear(e * u, e * v)
            gaps.append((np.cov(xc[ok], yc[ok])[0, 1] - np.cov(xl[ok], yl[ok])[0, 1]) / e**3)
            m21r.append(np.mean(u**2 * v)); m30r.append(np.mean(u**3)); m03r.append(np.mean(v**3))
            m12r.append(np.mean(u * v**2)); m11r.append(np.mean(u * v))
        gaps = np.array(gaps)
        out["per_e"].append({
            "e": e, "n_total": nb * BATCH,
            "Cov_xy_gap_over_e3_mean": float(gaps.mean()),
            "Cov_xy_gap_over_e3_se": float(gaps.std(ddof=1) / np.sqrt(nb)),
            "realised_E[u^2 v]": float(np.mean(m21r)), "realised_E[u^3]": float(np.mean(m30r)),
            "realised_E[v^3]": float(np.mean(m03r)), "realised_E[u v^2]": float(np.mean(m12r)),
            "realised_E[u v]": float(np.mean(m11r)),
        })
        print("part4", e, gaps.mean(), flush=True)
    return out


def main():
    t0 = time.time()
    res = {"part1_gaussian_gap_over_e4": part1()}
    res["part2_mean_channel_end_to_end"] = part2()
    res["part3_single_scale_rigobon_bias"] = part3()
    res["part4_uncorrelated_dependent_shocks"] = part4()
    res["runtime_seconds"] = time.time() - t0
    with open(os.path.join(OUT_DIR, "p23_exp5_referee_recheck_montecarlo.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
