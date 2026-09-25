"""
Problem 23, Experiment 8 -- recomputation of the numbers behind the SECOND independent
referee's minor findings (2026-09-25, referee-2 round).  Nothing here changes a theorem or an
earlier number; it re-derives the figures that the note now quotes so that no number written
into the note is copied from the referee's report.

Part A  (referee-2 finding 1: Proposition D and regime-mean drift).
    Same deterministic 2-D Gauss-Hermite quadrature and the same single-scale pipeline as
    p23_exp6 (Rigobon least squares for (b,c) from the regime covariances, then (p,q) from the
    regime difference of means), with a MEAN SHIFT (mu_r, mu_f) added to the shocks of one
    regime.  Shifts are in the SAME UNITS AS THE SHOCKS eta (not in units of the shock's own
    standard deviation; regime-2's eta_f has sd sqrt(0.6) = 0.775).
    Hand-derived first-order prediction (checked below): a differential drift enters the means
    at order e, curvature at order e^2, and
        q_hat - q  ~=  m_f / (e * dVy),      p_hat - p  ~=  m_r / (e * dVx),
    where dVx, dVy are the regime-2-minus-regime-1 differences of the leading-order variances
    (Theorem A) and m_r, m_f are the regime-2-minus-regime-1 shock-mean differences.
    (Derivation: the drift adds e*m*(c,1)/gamma (eta_r) or e*m*(1,b)/gamma (eta_f) to (E x, E y);
    the map (p,q) -> mean differences is e^2 * [[c dVx, dVy],[dVx, b dVy]]/gamma, and its inverse
    sends (c,1) to (1/dVx, 0) and (1,b) to (0, 1/dVy).)

Part B  (referee-2 finding 3: conditioning of the single-scale counting model).
    Numerical Jacobian of the truncated model  Sigma1 + e*C3  (e = 0.03; also e = 1, the
    note's plain 'Sigma1 + C3' counting) with respect to (b, c, p, q, tau_r,s^2, tau_f,s^2),
    equations and parameters UNSCALED.  Third moments either free known numbers (as in
    p23_exp4) or tied to the variances as for the standardised Gamma(k=2) shocks used in the
    note (mu3 = sqrt(2) * tau^3).  Reported: rank and the ratio of the smallest retained
    singular value to the largest, on the hand-picked regime pool of Proposition E and over
    50 random regime sets per S.

Run: python p23_exp8_referee2_recompute.py     (about 1-3 minutes, < 250 MB)
Output: results/p23_exp8_referee2_recompute.json
"""
import json
import os
import sys

import numpy as np
import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p23_exp5_referee_recheck_montecarlo as E5  # noqa: E402  (solve_curved, rigobon_fit, pq_from_means)
import p23_exp4_referee_recheck_symbolic as E4  # noqa: E402  (series machinery)

B, C, P, Q = E5.B, E5.C, E5.P, E5.Q
GAM = 1 - B * C
OUT_DIR = E5.OUT_DIR


# ------------------------------------------------------------------------ Part A
def pop_moments(e, su, sv, mu_r=0.0, mu_f=0.0, n=90):
    z, w = np.polynomial.hermite_e.hermegauss(n)
    w = w / np.sqrt(2 * np.pi)
    U, V = np.meshgrid(np.sqrt(su) * z + mu_r, np.sqrt(sv) * z + mu_f, indexing="ij")
    W = np.outer(w, w).ravel()
    u, v = U.ravel(), V.ravel()
    x, y, ok = E5.solve_curved(e * u, e * v)
    x0 = (C * e * u + e * v) / GAM
    keep = ok & (np.abs(x - x0) < 0.5 * (np.abs(x0) + 5 * e))
    dropped = float(W[~keep].sum())
    x, y, W = x[keep], y[keep], W[keep] / W[keep].sum()
    Ex, Ey = (W * x).sum(), (W * y).sum()
    Vx, Vy = (W * (x - Ex) ** 2).sum(), (W * (y - Ey) ** 2).sum()
    Cxy = (W * (x - Ex) * (y - Ey)).sum()
    return np.array([Ex, Ey]), np.array([[Vx, Cxy], [Cxy, Vy]]), dropped


def pipeline(e, regs, drifts):
    means, covs, drop = [], [], []
    for (su, sv), (mr, mf) in zip(regs, drifts):
        m, cv, d = pop_moments(e, su, sv, mr, mf)
        means.append(m)
        covs.append(cv)
        drop.append(d)
    sol, nroots = E5.rigobon_fit(covs)
    ph, qh = E5.pq_from_means(sol[0], sol[1], means, covs)
    return {"b_hat": float(sol[0]), "c_hat": float(sol[1]), "p_hat": float(ph), "q_hat": float(qh),
            "rigobon_roots_with_|bc|<1": int(nroots), "dropped_quadrature_weight_max": max(drop)}


def part_a():
    regs = [(1.0, 1.3), (2.2, 0.6)]
    dVx = ((C**2 * regs[1][0] + regs[1][1]) - (C**2 * regs[0][0] + regs[0][1])) / GAM**2
    dVy = ((regs[1][0] + B**2 * regs[1][1]) - (regs[0][0] + B**2 * regs[0][1])) / GAM**2
    out = {"regimes(tau_r^2,tau_f^2)": regs, "true(b,c,p,q)": [B, C, P, Q],
           "leading_order_dVx_dVy_regime2_minus_regime1": [dVx, dVy],
           "regime2_eta_f_sd": float(np.sqrt(regs[1][1])),
           "units": "mean shifts are in the units of the shocks eta, not in units of their own sd",
           "cases": []}

    def add(e, label, drifts, m_r_diff, m_f_diff):
        rec = pipeline(e, regs, drifts)
        rec.update({
            "e": e, "case": label, "drifts_(mu_r,mu_f)_per_regime": drifts,
            "predicted_first_order_p_hat": P + m_r_diff / (e * dVx),
            "predicted_first_order_q_hat": Q + m_f_diff / (e * dVy),
        })
        out["cases"].append(rec)
        print(e, label, round(rec["p_hat"], 4), round(rec["q_hat"], 4),
              "pred", round(rec["predicted_first_order_p_hat"], 4), round(rec["predicted_first_order_q_hat"], 4), flush=True)

    for e in (0.03, 0.02, 0.01):
        add(e, "no drift", [(0, 0), (0, 0)], 0.0, 0.0)
        for m in (0.01, 0.05, 0.2):
            add(e, f"eta_f drift {m} in regime 2 only", [(0, 0), (0, m)], 0.0, m)
    e = 0.03
    for m in (0.05, 0.2):
        add(e, f"eta_r drift {m} in regime 2 only", [(0, 0), (m, 0)], m, 0.0)
    add(e, "eta_f drift 0.05 in BOTH regimes (common drift)", [(0, 0.05), (0, 0.05)], 0.0, 0.0)
    add(e, "eta_f drift 0.05 in regime 1 only", [(0, 0.05), (0, 0)], 0.0, -0.05)
    # size of a differential eta_f drift that produces a 10% error in q_hat at each e (first order)
    out["first_order_m_f_giving_10pct_error_in_q_hat"] = {
        str(ee): 0.1 * Q * ee * dVy for ee in (0.03, 0.02, 0.01)}
    for ee in (0.03, 0.02, 0.01):
        m = 0.1 * Q * ee * dVy
        rec = pipeline(ee, regs, [(0, 0), (0, m)])
        out["first_order_m_f_giving_10pct_error_in_q_hat"][f"numerical_q_hat_at_e={ee}"] = rec["q_hat"]
    return out


# ------------------------------------------------------------------------ Part B
def build_model():
    b, c = sp.symbols("b c", real=True)
    gam = 1 - b * c
    G = sp.Symbol("G")
    XA, YA = E4.solve_series(b, c, G, 3, cubic=False)
    XA = [sp.expand(z.subs(G, 1 / gam)) for z in XA]
    YA = [sp.expand(z.subs(G, 1 / gam)) for z in YA]
    tab3, (m30, m21, m12, m03) = E4.general_third_table()
    vx3, cxy3, vy3 = E4.cov_var_coeffs(XA, YA, 3, tab3, 3)
    su, sv, p, q = E4.su, E4.sv, E4.p, E4.q
    lead = [(c**2 * su + sv) / gam**2, (c * su + b * sv) / gam**2, (su + b**2 * sv) / gam**2]
    m3r, m3f, h = sp.symbols("m3r m3f h")
    third = [z.subs({m21: 0, m12: 0}).subs({m30: m3r, m03: m3f}) for z in (vx3, cxy3, vy3)]
    model = [lead[i] + h * third[i] for i in range(3)]
    return sp.lambdify((b, c, p, q, su, sv, m3r, m3f, h), model, "numpy")


def jac_stats(Fm, sus, svs, m3rs, m3fs, hv, tied):
    S = len(sus)

    def F(th):
        bb, cc, pp, qq = th[:4]
        s_u, s_v = th[4:4 + S], th[4 + S:]
        out = []
        for s in range(S):
            a3 = np.sqrt(2.0) * s_u[s] ** 1.5 if tied else m3rs[s]
            f3 = np.sqrt(2.0) * s_v[s] ** 1.5 if tied else m3fs[s]
            out.append(np.array(Fm(bb, cc, pp, qq, s_u[s], s_v[s], a3, f3, hv), dtype=float))
        return np.concatenate(out)

    th0 = np.concatenate([[B, C, P, Q], sus, svs])
    J = np.zeros((3 * S, len(th0)))
    for k in range(len(th0)):
        d = np.zeros_like(th0)
        d[k] = 1e-6 * max(1.0, abs(th0[k]))
        J[:, k] = (F(th0 + d) - F(th0 - d)) / (2 * d[k])
    s_ = np.linalg.svd(J, compute_uv=False)
    rank = int(np.sum(s_ > 1e-7 * s_[0]))
    return rank, float(s_[rank - 1] / s_[0]), J.shape


def part_b():
    Fm = build_model()
    pool = [(1.0, 1.3), (2.2, 0.6), (0.5, 2.0), (1.7, 1.7), (0.8, 0.9)]
    rng = np.random.default_rng(np.random.SeedSequence(20260925).spawn(2)[1])
    out = {"model": "Sigma1 + h*C3 (independent shocks, m21=m12=0), unscaled equations and parameters",
           "hand_picked_pool": pool, "named": {}, "random": {}}
    for hv in (0.03, 1.0):
        for tied in (False, True):
            key = f"h={hv},third_moments={'tied_to_variance_sqrt2*tau^3' if tied else 'free_known(uniform(-1.5,1.5))'}"
            rec_named, rec_rand = {}, {}
            for S in (2, 3, 4, 5):
                sus = np.array([pool[i][0] for i in range(S)])
                svs = np.array([pool[i][1] for i in range(S)])
                m3r_ = np.array([0.9, -0.7, 1.2, -1.1, 0.4][:S])
                m3f_ = np.array([-0.5, 1.0, 0.8, -1.3, 0.6][:S])
                rk, ratio, shape = jac_stats(Fm, sus, svs, m3r_, m3f_, hv, tied)
                rec_named[f"S={S}"] = {"shape": list(shape), "rank": rk, "sv_ratio_smallest_retained_over_largest": ratio}
                ranks, ratios = [], []
                for _ in range(50):
                    sus_ = rng.uniform(0.5, 2.5, S)
                    svs_ = rng.uniform(0.5, 2.5, S)
                    m3r2 = rng.uniform(-1.5, 1.5, S)
                    m3f2 = rng.uniform(-1.5, 1.5, S)
                    rk2, ra2, _sh = jac_stats(Fm, sus_, svs_, m3r2, m3f2, hv, tied)
                    ranks.append(rk2)
                    ratios.append(ra2)
                rec_rand[f"S={S}"] = {"rank_min_max": [min(ranks), max(ranks)],
                                      "sv_ratio_quantiles(min,25%,50%,75%,max)": np.quantile(ratios, [0, .25, .5, .75, 1]).tolist()}
                print(key, S, rec_named[f"S={S}"]["rank"], ratio, rec_rand[f"S={S}"]["sv_ratio_quantiles(min,25%,50%,75%,max)"][2], flush=True)
            out["named"][key] = rec_named
            out["random"][key] = rec_rand
    return out


def main():
    out = {"part_A_drift_sensitivity_of_proposition_D": part_a()}
    out["part_B_conditioning_of_single_scale_counting_model"] = part_b()
    with open(os.path.join(OUT_DIR, "p23_exp8_referee2_recompute.json"), "w") as fh:
        json.dump(out, fh, indent=2)


if __name__ == "__main__":
    main()
