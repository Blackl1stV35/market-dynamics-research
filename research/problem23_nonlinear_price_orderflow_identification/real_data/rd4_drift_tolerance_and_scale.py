"""
Real-data scoping, step 4: the drift tolerance of Proposition D at the DATA's scale, and the small-shock mapping.

Part A  Re-derivation of the tolerance with fresh code (own 2-D Newton solver, own Gauss-Hermite quadrature, closed-form
        S = 2 Rigobon eigen-solution and the Proposition D mean map from rd_common).  System of the note:
            y = b x + p x^2 + h eta_r ,  x = c y + q y^2 + h eta_f ,  (b,c,p,q) = (0.35,-0.2,-1.8,0.9),
            regimes (tau_r^2, tau_f^2) = (1, 1.3) and (2.2, 0.6), independent Gaussian shocks.
        A differential drift m_f (eta_f) or m_r (eta_r) of regime 2 relative to regime 1 is added to the shock means.
        Reproduces the note's zero-drift and drifted values, then finds by root finding the drift that moves the
        curvature estimate (p-hat for an eta_r drift, q-hat for an eta_f drift) by 10% relative to its zero-drift value.
        First-order theory:   q-hat - q = m_f / dVy_tilde ,   p-hat - p = m_r / dVx_tilde   (standardised coordinates,
        where x~ = x/sd_x, y~ = y/sd_y, and p~ = p sd_x^2/sd_y, q~ = q sd_y^2/sd_x are the dimensionless curvature
        strengths).  Hence the 10% tolerance, in units of the overall flow (return) sd, is
            T_flow   = 0.1 |q~| |dVy~|     (eta_f drift, in units of sd_x),
            T_return = 0.1 |p~| |dVx~|     (eta_r drift, in units of sd_y),
        with dV~ the regime-2-minus-regime-1 difference of the regime variances in overall-sd^2 units.  The tolerance is
        proportional to the (unknown) curvature strength and to the variance contrast, and is independent of h except
        through q~, p~ (which scale with h): a 10% error needs a drift of only ~ 0.1 |curvature strength| standard
        deviations.
Part B  The same tolerance evaluated with the data's own variance contrasts (from rd3) for a grid of curvature strengths
        kappa, against the observed regime-mean differences and their bootstrap standard errors.
Part C  How small is the 'shock' relative to the operating point in the data (the mapping h = sd(shock)/operating scale)?
Part D  Sign-symmetry check of E[y | x]: the square-root law is an odd function, and the mean of signed flow is ~0 in
        the data, so the natural operating point of signed flow is f0 ~ 0, where an odd function has zero second-order
        Taylor coefficient.
Output: results/rd4_drift_tolerance_and_scale.json
"""
import json
import os

import numpy as np
from scipy.optimize import brentq

from rd_common import build, rigobon_eig2, mean_map_pq, OUT_DIR, MS_DAY
from rd_designs import year_days

B, C, P, Q = 0.35, -0.20, -1.8, 0.9
REGS = [(1.0, 1.3), (2.2, 0.6)]


def newton(er, ef):
    g = 1 - B * C
    x = (C * er + ef) / g
    y = (er + B * ef) / g
    for _ in range(60):
        f1 = y - B * x - P * x * x - er
        f2 = x - C * y - Q * y * y - ef
        a = -(B + 2 * P * x)
        d = -(C + 2 * Q * y)
        det = a * d - 1.0
        dx = (-f1 * d + f2) / det
        dy = (-f2 * a + f1) / det
        x, y = x + dx, y + dy
        if max(np.max(np.abs(dx)), np.max(np.abs(dy))) < 1e-15:
            break
    ok = (np.abs(y - B * x - P * x * x - er) < 1e-11) & (np.abs(x - C * y - Q * y * y - ef) < 1e-11)
    return x, y, ok


def pop(h, su, sv, mr=0.0, mf=0.0, n=90):
    z, w = np.polynomial.hermite_e.hermegauss(n)
    w = w / np.sqrt(2 * np.pi)
    U, V = np.meshgrid(np.sqrt(su) * z + mr, np.sqrt(sv) * z + mf, indexing="ij")
    W = np.outer(w, w).ravel()
    u, v = U.ravel(), V.ravel()
    x, y, ok = newton(h * u, h * v)
    x0 = (C * h * u + h * v) / (1 - B * C)
    keep = ok & (np.abs(x - x0) < 0.5 * (np.abs(x0) + 5 * h))
    dropped = float(W[~keep].sum())
    x, y, W = x[keep], y[keep], W[keep] / W[keep].sum()
    Ex, Ey = (W * x).sum(), (W * y).sum()
    Vx, Vy = (W * (x - Ex) ** 2).sum(), (W * (y - Ey) ** 2).sum()
    Cxy = (W * (x - Ex) * (y - Ey)).sum()
    return np.array([Ey, Ex]), np.array([[Vy, Cxy], [Cxy, Vx]]), dropped          # (y, x) order


def pipeline(h, drifts):
    means, covs, drops = [], [], []
    for (su, sv), (mr, mf) in zip(REGS, drifts):
        m, cv, d = pop(h, su, sv, mr, mf)
        means.append(m); covs.append(cv); drops.append(d)
    e = rigobon_eig2(covs[0], covs[1])
    p, q = mean_map_pq(e["b"], e["c"], np.array(means), np.array(covs))
    return {"b": e["b"], "c": e["c"], "p": p, "q": q, "means": means, "covs": covs, "dropped": max(drops)}


def partA():
    out = {"regimes": REGS, "true_bcpq": [B, C, P, Q], "baseline": {}, "note_values_to_compare": {}}
    for h in (0.06, 0.03, 0.01):
        r = pipeline(h, [(0, 0), (0, 0)])
        out["baseline"][str(h)] = {k: r[k] for k in ("b", "c", "p", "q", "dropped")}
    h = 0.03
    out["drift_scan_h=0.03_eta_f_drift_regime2"] = {}
    for m in (0.01, 0.05, 0.2):
        r = pipeline(h, [(0, 0), (0, m)])
        out["drift_scan_h=0.03_eta_f_drift_regime2"][str(m)] = {"q_hat": r["q"], "p_hat": r["p"], "b_hat": r["b"]}
    out["drift_scan_h=0.03_eta_r_drift_regime2"] = {}
    for m in (0.05, 0.2):
        r = pipeline(h, [(0, 0), (m, 0)])
        out["drift_scan_h=0.03_eta_r_drift_regime2"][str(m)] = {"q_hat": r["q"], "p_hat": r["p"]}
    out["note_referee2_values_(for_comparison_only,_copied_from_the_note_text)"] = {
        "q_hat_eta_f_drift_0.01_0.05_0.2": [1.235, 2.587, 7.604], "p_hat_eta_r_drift_0.05_0.2": [-4.758, -13.525],
        "zero_drift_(p,q)": [-1.805, 0.896]}
    # 10% tolerance by root finding, several h
    tol = {}
    for h in (0.06, 0.03, 0.02, 0.01):
        base = pipeline(h, [(0, 0), (0, 0)])
        sx = np.sqrt(0.5 * (base["covs"][0][1, 1] + base["covs"][1][1, 1]))
        sy = np.sqrt(0.5 * (base["covs"][0][0, 0] + base["covs"][1][0, 0]))
        # dimensionless curvature strengths in standardised coordinates
        pt, qt = P * sx**2 / sy, Q * sy**2 / sx
        dVy = (base["covs"][1][0, 0] - base["covs"][0][0, 0]) / sy**2
        dVx = (base["covs"][1][1, 1] - base["covs"][0][1, 1]) / sx**2
        rec = {"sd_x": sx, "sd_y": sy, "p_tilde": pt, "q_tilde": qt, "dVx_tilde": dVx, "dVy_tilde": dVy,
               "gamma": 1 - B * C}
        # eta_f drift -> q_hat
        f = lambda m: pipeline(h, [(0, 0), (0, m)])["q"] / base["q"] - 1.0 - 0.10
        m_f = brentq(f, 1e-6, 0.5, xtol=1e-12)
        r = pipeline(h, [(0, 0), (0, m_f)])
        dEx_shift = ((r["means"][1][1] - r["means"][0][1]) - (base["means"][1][1] - base["means"][0][1])) / sx
        rec["eta_f_drift_for_10pct_shift_in_q_hat"] = {
            "m_f_shock_units": m_f, "m_f_over_regime2_eta_f_sd": m_f / np.sqrt(REGS[1][1]),
            "resulting_shift_of_flow_mean_difference_over_sd_x": dEx_shift,
            "first_order_prediction_m_f_in_shock_units_(0.1*q_hat0*h*dVy_eta)": 0.10 * base["q"] * h * ((REGS[1][0] + B**2 * REGS[1][1]) - (REGS[0][0] + B**2 * REGS[0][1])) / (1 - B * C) ** 2,
            "std_coordinates_formula_T_flow=0.1|q_tilde||dVy_tilde|": 0.1 * abs(qt) * abs(dVy)}
        # eta_r drift -> p_hat
        g = lambda m: pipeline(h, [(0, 0), (m, 0)])["p"] / base["p"] - 1.0 - 0.10
        try:
            m_r = brentq(g, 1e-7, 0.5, xtol=1e-12)
        except ValueError:
            m_r = brentq(lambda m: g(-m), 1e-7, 0.5, xtol=1e-12) * -1
        r = pipeline(h, [(0, 0), (m_r, 0)])
        dEy_shift = ((r["means"][1][0] - r["means"][0][0]) - (base["means"][1][0] - base["means"][0][0])) / sy
        dEx_shift_r = ((r["means"][1][1] - r["means"][0][1]) - (base["means"][1][1] - base["means"][0][1])) / sx
        rec["eta_r_drift_for_10pct_shift_in_p_hat"] = {
            "m_r_shock_units": m_r, "m_r_over_regime2_eta_r_sd": m_r / np.sqrt(REGS[1][0]),
            "resulting_shift_of_return_mean_difference_over_sd_y": dEy_shift,
            "resulting_shift_of_flow_mean_difference_over_sd_x": dEx_shift_r,
            "std_coordinates_formula_T_return=0.1|p_tilde||dVx_tilde|": 0.1 * abs(pt) * abs(dVx)}
        tol[str(h)] = rec
        print("A", h, m_f, m_r, flush=True)
    out["tolerance_by_h"] = tol
    return out


def partB():
    r3 = json.load(open(os.path.join(OUT_DIR, "rd3_regime_variances_and_means.json")))
    out = {"kappa_grid": None, "rows": []}
    kap = {"note_h=0.03": None, "sqrt-law_h=0.03": 0.6 * 0.03 / 4, "sqrt-law_h=0.1": 0.6 * 0.1 / 4,
           "sqrt-law_h=0.3": 0.6 * 0.3 / 4, "sqrt-law_h=1": 0.6 * 1.0 / 4}
    # note-system curvature strengths in standardised coordinates at h = 0.03 (from part A recomputation)
    base = pipeline(0.03, [(0, 0), (0, 0)])
    sx = np.sqrt(0.5 * (base["covs"][0][1, 1] + base["covs"][1][1, 1]))
    sy = np.sqrt(0.5 * (base["covs"][0][0, 0] + base["covs"][1][0, 0]))
    kap["note_h=0.03"] = {"p_tilde_abs": abs(P * sx**2 / sy), "q_tilde_abs": abs(Q * sy**2 / sx)}
    out["kappa_grid"] = {"note_h=0.03_(|p~|,|q~|)": kap["note_h=0.03"],
                         "sqrt-law_reference_|b~|=|c~|=0.6_kappa=0.6*h/4_for_h=0.03,0.1,0.3,1": [kap[k] for k in ("sqrt-law_h=0.03", "sqrt-law_h=0.1", "sqrt-law_h=0.3", "sqrt-law_h=1")]}
    for sym in ("BTCUSDT", "ETHUSDT"):
        for dn, d in r3[sym]["designs"].items():
            for st in ("pooled", "2023", "2024", "2025", "2026"):
                e = d[st]
                if "skipped" in e:
                    continue
                pr = e["pairs"][f"0-{d['n_regimes'] - 1}"]
                dvy, dvx = abs(pr["delta_var_return_std_units"]), abs(pr["delta_var_flow_std_units"])
                dmx, dmy = abs(pr["delta_mean_flow_std_units"]), abs(pr["delta_mean_return_std_units"])
                # standard errors from the bootstrap sd of d (d is in pooled-pair-sd units, ~std units)
                se_x, se_y = pr["d_flow_boot_sd"], pr["d_return_boot_sd"]
                row = {"sym": sym, "design": dn, "stratum": st, "pair": f"0-{d['n_regimes'] - 1}",
                       "dVy_tilde": dvy, "dVx_tilde": dvx, "obs_abs_flow_mean_diff_over_sd_x": dmx, "flow_mean_diff_boot_se": se_x,
                       "obs_abs_return_mean_diff_over_sd_y": dmy, "return_mean_diff_boot_se": se_y,
                       "tolerance_flow_drift_T=0.1*kappa*dVy": {}, "tolerance_return_drift_T=0.1*kappa*dVx": {},
                       "ratio_obs_over_T_flow": {}, "ratio_obs_over_T_return": {}, "ratio_se_over_T_flow": {}, "ratio_se_over_T_return": {}}
                for kname, kv in kap.items():
                    kq = kv["q_tilde_abs"] if isinstance(kv, dict) else kv
                    kp = kv["p_tilde_abs"] if isinstance(kv, dict) else kv
                    Tx, Ty = 0.1 * kq * dvy, 0.1 * kp * dvx
                    row["tolerance_flow_drift_T=0.1*kappa*dVy"][kname] = Tx
                    row["tolerance_return_drift_T=0.1*kappa*dVx"][kname] = Ty
                    row["ratio_obs_over_T_flow"][kname] = dmx / Tx
                    row["ratio_obs_over_T_return"][kname] = dmy / Ty
                    row["ratio_se_over_T_flow"][kname] = se_x / Tx
                    row["ratio_se_over_T_return"][kname] = se_y / Ty
                out["rows"].append(row)
    return out


def partC():
    out = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        Bd = build(sym)
        t, y, x, valid = Bd["t"], Bd["y"], Bd["x"], Bd["valid"]
        day, nd, yr_day = year_days(t)
        yr_row = yr_day[day]
        rec = {}
        for st in ("pooled", 2023, 2024, 2025, 2026):
            m = valid if st == "pooled" else (valid & (yr_row == st))
            xs, ys = x[m], y[m]
            sdx, sdy = xs.std(), ys.std()
            rec[str(st)] = {
                "sd_flow": float(sdx), "mean_flow": float(xs.mean()), "median_abs_flow": float(np.median(np.abs(xs))), "mean_abs_flow": float(np.abs(xs).mean()),
                "h_flow_if_operating_point=|mean flow|": float(sdx / abs(xs.mean())),
                "h_flow_if_operating_point=median|flow|": float(sdx / np.median(np.abs(xs))),
                "h_flow_if_operating_point=mean|flow|": float(sdx / np.abs(xs).mean()),
                "h_flow_if_operating_point=99th_pct_of_|flow|": float(sdx / np.quantile(np.abs(xs), 0.99)),
                "sd_return": float(sdy), "mean_return": float(ys.mean()), "median_abs_return": float(np.median(np.abs(ys))),
                "h_return_if_operating_point=|mean return|": float(sdy / abs(ys.mean())),
                "h_return_if_operating_point=median|return|": float(sdy / np.median(np.abs(ys))),
                "h_return_if_operating_point=mean|return|": float(sdy / np.abs(ys).mean()),
            }
        out[sym] = rec
    return out


def partD():
    out = {}
    rng = np.random.default_rng(np.random.SeedSequence([20260926, 44]))
    for sym in ("BTCUSDT", "ETHUSDT"):
        Bd = build(sym)
        t, y, x, valid = Bd["t"], Bd["y"], Bd["x"], Bd["valid"]
        day, nd, _ = year_days(t)
        xv, yv, dv = x[valid], y[valid], day[valid]
        ax = np.abs(xv)
        edges = np.quantile(ax, [0.0, 0.5, 0.8, 0.95, 0.99, 1.0])
        edges[-1] = edges[-1] * (1 + 1e-12) + 1e-12
        rec = {"bin_edges_abs_flow_quantiles_0,50,80,95,99,100%": [float(e) for e in edges], "bins": []}
        nb_days = int(np.ceil(nd / 3))
        for k in range(len(edges) - 1):
            lo, hi = edges[k], edges[k + 1]
            pos = (xv >= lo) & (xv < hi) & (xv > 0)
            neg = (xv <= -lo) & (xv > -hi) & (xv < 0)
            # per-day sums for block bootstrap of  A = E[y|pos] + E[y|neg]  (0 for an odd conditional mean)
            def per_day(mask):
                s = np.bincount(dv[mask], weights=yv[mask], minlength=nd)
                c = np.bincount(dv[mask], minlength=nd).astype(float)
                return s, c
            sp, cp = per_day(pos)
            sn, cn = per_day(neg)
            blk = lambda a: np.add.reduceat(a, np.arange(0, nd, 3))
            SP, CP, SN, CN = blk(sp), blk(cp), blk(sn), blk(cn)
            mp, mn = SP.sum() / CP.sum(), SN.sum() / CN.sum()
            boot = []
            for _ in range(500):
                idx = rng.integers(0, len(SP), len(SP))
                boot.append(SP[idx].sum() / CP[idx].sum() + SN[idx].sum() / CN[idx].sum())
            rec["bins"].append({"bin": k, "n_pos": int(pos.sum()), "n_neg": int(neg.sum()), "mean_return_flow_positive_bin": float(mp),
                                "mean_return_flow_negative_bin": float(mn), "odd_symmetry_residual_A=m+ + m-": float(mp + mn),
                                "A_boot_sd": float(np.std(boot)), "A_over_(m+ - m-)/2": float((mp + mn) / ((mp - mn) / 2)),
                                "A_boot_sd_over_(m+ - m-)/2": float(np.std(boot) / ((mp - mn) / 2))})
        out[sym] = rec
    return out


def main():
    res = {"A_tolerance_rederivation": partA()}
    res["B_observed_vs_tolerance"] = partB()
    res["C_small_shock_mapping"] = partC()
    res["D_sign_symmetry_of_conditional_mean_return"] = partD()
    with open(os.path.join(OUT_DIR, "rd4_drift_tolerance_and_scale.json"), "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
