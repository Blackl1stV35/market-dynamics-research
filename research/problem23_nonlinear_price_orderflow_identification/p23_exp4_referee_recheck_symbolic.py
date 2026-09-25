"""
Problem 23, Experiment 4 -- FRESH re-check of the independent referee's findings
(2026-09-25).  Symbolic / linear-algebra half.  Written from scratch in new
notation; it does NOT import p23_common.py or reuse exp1's derivation route
(exp1 used sympy.linsolve on order-matched equations; this script builds the
formal power series by iterating the two structural equations and truncating).

Notation here (differs on purpose from the note's):
    e      shock scale (the note's h)
    u, v   structural shocks (the note's eta_r, eta_f);  u drives the y-equation
    Y = b X + p X^2 + r3 X^3 + r4 X^4 + e u          (y = return deviation)
    X = c Y + q Y^2 + t3 Y^3 + t4 Y^4 + e v          (x = order-flow deviation)
    (r3,t3,r4,t4 are extra Taylor coefficients the note's quadratic system sets to 0;
     carried as free symbols to test the referee's "general jet" caveat.)
    su = Var(u), sv = Var(v);   gamma = 1 - b c

Two stages, chosen for cost (a first all-symbolic order-4 attempt exhausted RAM and was killed):
  STAGE A  (b, c, p, q fully symbolic, series to e^3):
     1. e^2 mean shifts E[x], E[y]                                 (referee finding 2)
     2. e^3 coefficient of Cov(x,y), Var(x), Var(y) with GENERAL joint third moments of
        (u,v) (uncorrelated, zero-mean) -> which third moments matter, what
        independence buys                                          (referee finding 4)
     5. equation/unknown counting and numerical Jacobian rank of the single-scale
        'Sigma1 + C3' model with known third moments               (referee finding 3)
  STAGE B  (b = 7/20, c = -1/5 exact rationals, p,q,r3,t3,r4,t4 symbolic, series to e^4):
     3. e^4 coefficients of Var(x), Cov(x,y), Var(y) for Gaussian shocks; quartic
        coefficients r4,t4 shown to drop out; e^4 linear in (r3,t3)   (referee finding 1)
     4. Jacobian tests (numpy): can the e^4 curvature signature of an S-regime Gaussian
        system be absorbed by re-parametrising the LINEAR model (b, c and every regime
        variance)?  S = 2,3,4,5; exact-quadratic system and quadratic + cubic nuisance.

Run: python p23_exp4_referee_recheck_symbolic.py
Output: results/p23_exp4_referee_recheck_symbolic.json
"""
import json
import os

import numpy as np
import sympy as sp

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)

p, q, r3, t3, r4, t4 = sp.symbols("p q r3 t3 r4 t4", real=True)
e, u, v = sp.symbols("e u v", real=True)
su, sv = sp.symbols("su sv", positive=True)


# ---------------------------------------------------------------- series solve
# A truncated series in e is a list [k0, k1, ..., k_order] of sympy coefficients of e^k.
def smul(A, B, order):
    C = [sp.Integer(0)] * (order + 1)
    for i, a in enumerate(A):
        if a == 0:
            continue
        for j, b_ in enumerate(B):
            if i + j > order:
                break
            if b_ == 0:
                continue
            C[i + j] = sp.expand(C[i + j] + a * b_)
    return C


def sadd(*As):
    n = len(As[0])
    return [sp.expand(sum(A[k] for A in As)) for k in range(n)]


def sscale(A, k):
    return [sp.expand(k * a) for a in A]


def solve_series(bb, cc, G, order, cubic):
    """formal series solution to e^order of
           Y = bb X + p X^2 + r3 X^3 + r4 X^4 + e u ,   X = cc Y + q Y^2 + t3 Y^3 + t4 Y^4 + e v
    solved ORDER BY ORDER.  At order k the linear parts are coupled, so
        Ny_k = [p X^2 + r3 X^3 + r4 X^4 + e u]_k ,  Nx_k = [q Y^2 + t3 Y^3 + t4 Y^4 + e v]_k
    (built from orders < k only) and, with G = 1/(1 - bb*cc),
        X_k = G (cc Ny_k + Nx_k) ,   Y_k = G (bb Nx_k + Ny_k)."""
    R3, T3, R4, T4 = (r3, t3, r4, t4) if cubic else (0, 0, 0, 0)
    zero = [sp.Integer(0)] * (order + 1)
    X, Y = list(zero), list(zero)
    for k in range(1, order + 1):
        X2 = smul(X, X, order); X3 = smul(X2, X, order); X4 = smul(X3, X, order)
        Y2 = smul(Y, Y, order); Y3 = smul(Y2, Y, order); Y4 = smul(Y3, Y, order)
        Ny = p * X2[k] + R3 * X3[k] + R4 * X4[k] + (u if k == 1 else 0)
        Nx = q * Y2[k] + T3 * Y3[k] + T4 * Y4[k] + (v if k == 1 else 0)
        X[k] = sp.expand(G * (cc * Ny + Nx))
        Y[k] = sp.expand(G * (bb * Nx + Ny))
    return X, Y


def residual_check(X, Y, bb, cc, order, cubic):
    """max abs coefficient of the structural-equation residuals through e^order (should be 0)"""
    R3, T3, R4, T4 = (r3, t3, r4, t4) if cubic else (0, 0, 0, 0)
    X2 = smul(X, X, order); X3 = smul(X2, X, order); X4 = smul(X3, X, order)
    Y2 = smul(Y, Y, order); Y3 = smul(Y2, Y, order); Y4 = smul(Y3, Y, order)
    bad = []
    for k in range(1, order + 1):
        ry = Y[k] - (bb * X[k] + p * X2[k] + R3 * X3[k] + R4 * X4[k] + (u if k == 1 else 0))
        rx = X[k] - (cc * Y[k] + q * Y2[k] + T3 * Y3[k] + T4 * Y4[k] + (v if k == 1 else 0))
        bad += [sp.simplify(ry), sp.simplify(rx)]
    return all(z == 0 for z in bad)


# --------------------------------------------------------------- expectations
def expect(expr, table):
    """E[expr] for a polynomial in u,v with joint-moment table {(i,j): E[u^i v^j]}."""
    poly = sp.Poly(sp.expand(expr), u, v)
    tot = sp.Integer(0)
    for (i, j), co in poly.terms():
        if (i, j) not in table:
            raise KeyError(f"moment E[u^{i} v^{j}] missing from table")
        tot += co * table[(i, j)]
    return sp.expand(tot)


def gaussian_table(maxdeg=8):
    """independent zero-mean Gaussians, variances su, sv"""
    def gm(k, s):
        if k == 0:
            return sp.Integer(1)
        if k % 2:
            return sp.Integer(0)
        return sp.factorial2(k - 1) * s ** (k // 2)
    return {(i, j): gm(i, su) * gm(j, sv) for i in range(maxdeg + 1) for j in range(maxdeg + 1)}


def general_third_table():
    """uncorrelated, zero-mean, second moments su,sv, GENERAL joint third moments."""
    m30, m21, m12, m03 = sp.symbols("m30 m21 m12 m03", real=True)
    tab = {(0, 0): 1, (1, 0): 0, (0, 1): 0, (2, 0): su, (0, 2): sv, (1, 1): 0,
           (3, 0): m30, (2, 1): m21, (1, 2): m12, (0, 3): m03}
    return tab, (m30, m21, m12, m03)


def cov_var_coeffs(X, Y, k, table, order):
    """e^k coefficients of Var(x), Cov(x,y), Var(y):  sum_{i+j=k} E[A_i B_j] - E[A_i]E[B_j]."""
    def order_parts(Z):
        return {j: Z[j] for j in range(1, order + 1)}
    Xp, Yp = order_parts(X), order_parts(Y)

    def cov(Ap, Bp):
        tot = sp.Integer(0)
        for i in range(1, k):
            j = k - i
            tot += expect(Ap[i] * Bp[j], table) - expect(Ap[i], table) * expect(Bp[j], table)
        return sp.expand(tot)
    return cov(Xp, Xp), cov(Xp, Yp), cov(Yp, Yp)


def main():
    out = {}
    b, c = sp.symbols("b c", real=True)
    gam = 1 - b * c

    # ================================================================ STAGE A
    G = sp.Symbol("G")
    XA, YA = solve_series(b, c, G, 3, cubic=False)
    XA = [sp.expand(z.subs(G, 1 / gam)) for z in XA]   # restore the 1/gamma denominators
    YA = [sp.expand(z.subs(G, 1 / gam)) for z in YA]
    out["stageA_series_solves_structural_equations_through_e3"] = bool(residual_check(XA, YA, b, c, 3, False))
    gt = gaussian_table()
    Xc = {k: XA[k] for k in range(1, 4)}
    Yc = {k: YA[k] for k in range(1, 4)}
    Ex2, Ey2 = expect(Xc[2], gt), expect(Yc[2], gt)
    Vx1 = (c**2 * su + sv) / gam**2
    Vy1 = (su + b**2 * sv) / gam**2
    my_Ex2 = (c * p * Vx1 + q * Vy1) / gam
    my_Ey2 = (p * Vx1 + b * q * Vy1) / gam
    ref_Ex2 = -(b**2 * q * sv + c**3 * p * su + c * p * sv + q * su) / (b * c - 1)**3
    out["means_e2"] = {
        "E[x]_e2": str(sp.factor(Ex2)),
        "E[y]_e2": str(sp.factor(Ey2)),
        "series_minus_hand_formula_Ex": str(sp.simplify(Ex2 - my_Ex2)),
        "series_minus_hand_formula_Ey": str(sp.simplify(Ey2 - my_Ey2)),
        "series_minus_referee_formula_Ex": str(sp.simplify(Ex2 - ref_Ex2)),
        "E[x]_e3_gaussian": str(sp.simplify(expect(Xc[3], gt))),
        "E[y]_e3_gaussian": str(sp.simplify(expect(Yc[3], gt))),
    }
    dVx, dVy = sp.symbols("dVx dVy")
    Mmat = sp.Matrix([[c * dVx, dVy], [dVx, b * dVy]]) / gam
    out["means_e2"]["mean_difference_matrix_det_over_(dVx*dVy)"] = str(sp.simplify(Mmat.det() / (dVx * dVy)))

    tab3, (m30, m21, m12, m03) = general_third_table()
    vx3, cxy3, vy3 = cov_var_coeffs(XA, YA, 3, tab3, 3)
    note_cxy3 = ((2 * p * c**3 + q * (1 + b * c)) * m30 + (p * (1 + b * c) + 2 * b**3 * q) * m03) / gam**4
    note_vx3 = 2 * ((p * c**4 + q * c) * m30 + (p * c + q * b**2) * m03) / gam**4
    out["third_order_e3"] = {
        "Cov_xy_e3_general": str(sp.factor(cxy3)),
        "Var_x_e3_general": str(sp.factor(vx3)),
        "Var_y_e3_general": str(sp.factor(vy3)),
        "Cov_e3_minus_note_formula_when_mixed_moments_zero": str(
            sp.simplify(cxy3.subs({m21: 0, m12: 0}) - note_cxy3)),
        "Var_x_e3_minus_note_formula_when_mixed_moments_zero": str(
            sp.simplify(vx3.subs({m21: 0, m12: 0}) - note_vx3)),
        "Cov_xy_e3_coefficient_of_m21": str(sp.factor(sp.diff(cxy3, m21))),
        "Cov_xy_e3_coefficient_of_m12": str(sp.factor(sp.diff(cxy3, m12))),
    }

    # ---- single-scale counting (finding 3)
    lead = [Vx1, (c * su + b * sv) / gam**2, Vy1]
    m3r, m3f = sp.symbols("m3r m3f")
    third = [z.subs({m21: 0, m12: 0}).subs({m30: m3r, m03: m3f}) for z in (vx3, cxy3, vy3)]
    model = [lead[i] + third[i] for i in range(3)]
    Fm = sp.lambdify((b, c, p, q, su, sv, m3r, m3f), model, "numpy")
    rk_report = {}
    rng2 = np.random.default_rng(7)
    for S in (2, 3, 4, 5):
        ranks = []
        for _ in range(50):
            sus = rng2.uniform(0.5, 2.5, S)
            svs = rng2.uniform(0.5, 2.5, S)
            m3rs = rng2.uniform(-1.5, 1.5, S)
            m3fs = rng2.uniform(-1.5, 1.5, S)

            def F(th):
                bb, cc, pp, qq = th[:4]
                s_u, s_v = th[4:4 + S], th[4 + S:]
                return np.concatenate([np.array(Fm(bb, cc, pp, qq, s_u[s], s_v[s], m3rs[s], m3fs[s]), dtype=float)
                                       for s in range(S)])
            th0 = np.concatenate([[0.35, -0.2, -1.8, 0.9], sus, svs])
            Jn = np.zeros((3 * S, len(th0)))
            for k in range(len(th0)):
                dth = np.zeros_like(th0)
                dth[k] = 1e-6 * max(1.0, abs(th0[k]))
                Jn[:, k] = (F(th0 + dth) - F(th0 - dth)) / (2 * dth[k])
            sv_ = np.linalg.svd(Jn, compute_uv=False)
            ranks.append(int(np.sum(sv_ > 1e-7 * sv_[0])))
        rk_report[f"S={S}"] = {"equations": 3 * S, "unknowns": 4 + 2 * S,
                               "jacobian_rank_min_max_over_50_random_draws": [min(ranks), max(ranks)]}
    out["single_scale_model_counting"] = rk_report
    out["single_scale_model_note"] = (
        "Truncated model 'Sigma1 + C3' with third moments treated as KNOWN numbers per regime; "
        "Jacobian rank is a local, numerical, heuristic count on the TRUNCATED model (it ignores the "
        "O(h^4) terms of the exact covariance), not a proof of identification of the true system.")

    # ================================================================ STAGE B
    bv, cv = sp.Rational(7, 20), sp.Rational(-1, 5)
    XB, YB = solve_series(bv, cv, 1 / (1 - bv * cv), 4, cubic=True)
    out["stageB_series_solves_structural_equations_through_e4"] = bool(residual_check(XB, YB, bv, cv, 4, True))
    vx4, cxy4, vy4 = cov_var_coeffs(XB, YB, 4, gt, 4)
    vx4, cxy4, vy4 = [sp.expand(z) for z in (vx4, cxy4, vy4)]
    lin_check = [sp.simplify(z.subs({p: 0, q: 0, r3: 0, t3: 0})) for z in (vx4, cxy4, vy4)]
    quartic_free = [bool(sp.simplify(sp.diff(z, r4)) == 0 and sp.simplify(sp.diff(z, t4)) == 0)
                    for z in (vx4, cxy4, vy4)]
    lin_in_cubic = all(sp.simplify(sp.diff(z, s1, s2)) == 0
                       for z in (vx4, cxy4, vy4) for s1 in (r3, t3) for s2 in (r3, t3))
    pars = {p: -1.8, q: 0.9, r3: 0, t3: 0, su: 1.0, sv: 1.3}
    out["fourth_order_e4_gaussian_b=0.35_c=-0.2"] = {
        "Var_x_e4": str(sp.factor(vx4)), "Cov_xy_e4": str(sp.factor(cxy4)), "Var_y_e4": str(sp.factor(vy4)),
        "e4_coeffs_with_p=q=r3=t3=0": [str(z) for z in lin_check],
        "quartic_coefficients_r4_t4_drop_out_of_all_three": quartic_free,
        "e4_coefficient_is_linear_in_(r3,t3)": bool(lin_in_cubic),
        "note_system_p=-1.8_q=0.9_su=1.0_sv=1.3": {
            "Cov_xy_e4_gap_curved_minus_linear": float(cxy4.subs(pars)),
            "Var_x_e4_gap": float(vx4.subs(pars)),
            "Var_y_e4_gap": float(vy4.subs(pars)),
        },
    }

    f_all = sp.lambdify((p, q, r3, t3, su, sv), [vx4, cxy4, vy4], "numpy")
    dr3 = sp.lambdify((p, q, su, sv), [sp.diff(z, r3).subs({r3: 0, t3: 0}) for z in (vx4, cxy4, vy4)], "numpy")
    dt3 = sp.lambdify((p, q, su, sv), [sp.diff(z, t3).subs({r3: 0, t3: 0}) for z in (vx4, cxy4, vy4)], "numpy")
    bf, cf = float(bv), float(cv)
    g = 1 - bf * cf

    def lead_num(s_u, s_v):
        return np.array([(cf**2 * s_u + s_v) / g**2, (cf * s_u + bf * s_v) / g**2, (s_u + bf**2 * s_v) / g**2])

    lead_sym = sp.lambdify((b, c, su, sv), lead, "numpy")
    grad_sym = sp.lambdify((b, c, su, sv), sp.Matrix(lead).jacobian([b, c, su, sv]), "numpy")

    def jac_for(sus, svs):
        S = len(sus)
        J = np.zeros((3 * S, 2 + 2 * S))
        for s in range(S):
            gr = np.array(grad_sym(bf, cf, sus[s], svs[s]), dtype=float)  # 3x4 (b,c,su,sv)
            J[3 * s:3 * s + 3, 0] = gr[:, 0]
            J[3 * s:3 * s + 3, 1] = gr[:, 1]
            J[3 * s:3 * s + 3, 2 + s] = gr[:, 2]
            J[3 * s:3 * s + 3, 2 + S + s] = gr[:, 3]
        return J

    def target(pv, qv, sus, svs):
        return np.concatenate([np.array(f_all(pv, qv, 0.0, 0.0, sus[s], svs[s]), dtype=float)
                               for s in range(len(sus))])

    def nuis(pv, qv, sus, svs):
        cols = []
        for fn in (dr3, dt3):
            cols.append(np.concatenate([np.array(fn(pv, qv, sus[s], svs[s]), dtype=float)
                                        for s in range(len(sus))]))
        return np.column_stack(cols)

    def regime_scale(sus, svs):
        out_ = []
        for s in range(len(sus)):
            lv = lead_num(sus[s], svs[s])
            out_ += [0.5 * (lv[0] + lv[2])] * 3
        return np.array(out_)

    def rel_resid(A, y, scale):
        As, ys = A / scale[:, None], y / scale
        z, *_ = np.linalg.lstsq(As, ys, rcond=None)
        r = ys - As @ z
        return float(np.linalg.norm(r) / np.linalg.norm(ys)), int(np.linalg.matrix_rank(As, tol=1e-9))

    pv, qv = -1.8, 0.9
    regime_pool = [(1.0, 1.3), (2.2, 0.6), (0.5, 2.0), (1.7, 1.7), (0.8, 0.9)]
    named = {}
    for S in (2, 3, 4, 5):
        sus = [regime_pool[i][0] for i in range(S)]
        svs = [regime_pool[i][1] for i in range(S)]
        J = jac_for(sus, svs)
        D = target(pv, qv, sus, svs)
        N = nuis(pv, qv, sus, svs)
        sc = regime_scale(sus, svs)
        res_quad, rk_quad = rel_resid(J, D, sc)
        res_quad_raw, _ = rel_resid(J, D, np.ones_like(sc))
        res_cubic, rk_cubic = rel_resid(np.hstack([J, N]), D, sc)
        named[f"S={S}"] = {
            "regimes(su,sv)": [list(map(float, r_)) for r_ in regime_pool[:S]],
            "equations": 3 * S, "linear_model_unknowns": 2 + 2 * S,
            "rank_of_J_(equation-scaled)": rk_quad,
            "rel_residual_exact_quadratic_scaled": res_quad,
            "rel_residual_exact_quadratic_unscaled": res_quad_raw,
            "unknowns_if_cubic_nuisance_added": 2 + 2 * S + 2,
            "rank_of_[J|cubic]_(scaled)": rk_cubic,
            "rel_residual_with_cubic_nuisance_scaled": res_cubic,
        }
    out["absorption_tests_named_regimes"] = named

    rng = np.random.default_rng(20260925)
    randsum = {}
    for S in (2, 3, 4, 5):
        rq, rc = [], []
        for _ in range(300):
            sus = rng.uniform(0.4, 3.0, S)
            svs = rng.uniform(0.4, 3.0, S)
            J = jac_for(sus, svs)
            D = target(pv, qv, sus, svs)
            N = nuis(pv, qv, sus, svs)
            sc = regime_scale(sus, svs)
            rq.append(rel_resid(J, D, sc)[0])
            rc.append(rel_resid(np.hstack([J, N]), D, sc)[0])
        rq, rc = np.array(rq), np.array(rc)
        randsum[f"S={S}"] = {
            "n_random_regime_sets": 300,
            "exact_quadratic_rel_residual_quantiles(min,10%,50%,90%,max)": np.quantile(rq, [0, .1, .5, .9, 1]).tolist(),
            "with_cubic_nuisance_rel_residual_quantiles(min,10%,50%,90%,max)": np.quantile(rc, [0, .1, .5, .9, 1]).tolist(),
        }
    out["absorption_tests_random_regimes"] = randsum

    with open(os.path.join(OUT_DIR, "p23_exp4_referee_recheck_symbolic.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
