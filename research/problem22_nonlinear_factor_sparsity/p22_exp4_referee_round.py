"""
Experiment 4 (2026-09-25 independent-referee round): checks added AFTER an independent
referee reviewed this problem's note. Nothing here changes Experiments 1-3; it re-runs
them with extra diagnostics and adds new fresh-code checks.

Stages (run ONE at a time, sequentially, `python p22_exp4_referee_round.py <stage>`):

  algebra : numpy-only, fresh seeds. (a) Corollary 1 shear: exact tie, contamination =
            c0*median(lambda1), and the sheared point violates PCA's own normalisations
            (F'F/T != I, Lambda'Lambda not diagonal). (b) the per-coordinate-standardised
            architecture of Exp 2/3 keeps a 2-dim gauge orbit (G with diag(G C G')=1)
            that still contaminates the weak column. (c) POST-HOC GAUGE FIX: for any
            GL(2) reparametrisation of PCA's own fit, an SVD/eigen-diagonalisation of
            the fitted product returns PCA's loadings exactly. (d) Sigma*_Lambda eigen-
            values of the DGP (Wei-Zhang Assumption 3(viii)) and the Assumption 5/7/8
            ratios on the grids actually used. (e) median |lambda1| on strong-only
            stocks (re-derives the back-solved rotation angles of note section 6).
  A       : re-trains Exp 2's exact AE (same seeds/datasets) and reports, per run, the
            raw readout contamination (Exp 2's number) next to the post-hoc gauge-fixed
            contamination, the principal-angle alignment of the AE bottleneck span with
            PCA's span, and the cross-correlation of the two standardised coordinates.
            Also a linear-decoder variant (c=0) where the fix is exact at the optimum.
  B       : re-trains Exp 3's exact whitened AE with the same diagnostics.
  D       : PCA only. Exp 1's design ("equal": both factors Uniform[1,2], Sigma*_Lambda
            ~ 7/3 * I, so Wei-Zhang's Assumption 3(viii) is violated in the limit) versus
            a "distinct" design (weak loadings x1.6) that satisfies it.

The post-hoc gauge fix uses ONLY the data X and the trained encoder's bottleneck span
(no decoder, no ground truth, no ex-post alignment): whiten the bottleneck, take OLS
loadings of X on it, rotate so the loading columns are orthogonal and ordered by norm.
This is the same pair of normalisations (F'F/T = I, Lambda'Lambda diagonal, ordered)
that defines Wei-Zhang's PC estimator.
"""
import json
import sys
import time
import numpy as np

from p22_common import (simulate_dgp, pca_estimate, rotation_Q, align_and_orient,
                        contamination_stat, make_supports)

ALPHA1, ALPHA2, SIGMA_E = 0.9, 0.6, 0.4
OUT = "results/p22_exp4_{}.json"


# ----------------------------------------------------------------------------- helpers
def whiten(Z):
    Zc = Z - Z.mean(axis=0, keepdims=True)
    C = Zc.T @ Zc / len(Zc)
    w, V = np.linalg.eigh(C)
    return Zc @ (V @ np.diag(w ** -0.5) @ V.T)


def posthoc_projection_fix(X, Z):
    """Gauge fix from X and the bottleneck span only. Returns (Lfix (N,2), Ffix (T,2))."""
    N, T = X.shape
    Zw = whiten(Z)
    L = X @ Zw / T                      # OLS loadings of X on the whitened bottleneck
    w, V = np.linalg.eigh(L.T @ L)
    V = V[:, np.argsort(w)[::-1]]
    return L @ V, Zw @ V


def posthoc_product_fix(M):
    """Gauge fix from the fitted N x T low-rank product only (exact for linear decoders)."""
    N, T = M.shape
    U, S, Vt = np.linalg.svd(M, full_matrices=False)
    return U[:, :2] * S[:2][None, :] / np.sqrt(T), np.sqrt(T) * Vt[:2].T


def col_match_err(L, Lref):
    """Relative Frobenius distance after sign-matching columns (same order)."""
    L = L.copy()
    for k in range(L.shape[1]):
        if np.dot(L[:, k], Lref[:, k]) < 0:
            L[:, k] *= -1
    return float(np.linalg.norm(L - Lref) / np.linalg.norm(Lref))


def span_diagnostics(Ftilde, Zw):
    """cos of principal angles between PCA span and AE bottleneck span; rotation angle."""
    T = len(Zw)
    Fc = Ftilde - Ftilde.mean(axis=0, keepdims=True)
    Fw = whiten(Fc)
    C = Fw.T @ Zw / T
    U, S, Vt = np.linalg.svd(C)
    O = U @ Vt
    det = float(np.linalg.det(O))
    Oc = O.copy()
    if det < 0:
        Oc[:, 1] *= -1
    ang = float(np.degrees(np.arctan2(Oc[1, 0], Oc[0, 0])))
    return dict(cos_principal=[float(S[0]), float(S[1])], rotation_deg=ang, det=det)


def strong_only_idx(dgp):
    return np.setdiff1d(dgp["supp1"], dgp["supp2"])


def contam_col(col, dgp):
    return contamination_stat(col, set(dgp["supp2"].tolist()), strong_only_idx(dgp),
                              dgp["Lambda0"][:, 0])["median"]


# ----------------------------------------------------------------------------- stage: algebra
def stage_algebra():
    out = {}
    rng = np.random.default_rng(20260925)

    # (a) Corollary 1 shear, fresh seeds
    rows = []
    for N in (500, 2000):
        dgp = simulate_dgp(N, 1000, ALPHA1, ALPHA2, SIGMA_E, seed=777_000 + N)
        L0, F0 = dgp["Lambda0"], dgp["F0"]
        c0 = 0.7
        R = np.array([[1.0, -c0], [0.0, 1.0]])
        Lr = L0 @ np.linalg.inv(R)          # loadings at the equivalent point
        Fr = F0 @ R.T                       # z_R = R z
        so = strong_only_idx(dgp)
        covF = Fr.T @ Fr / len(Fr)
        rows.append(dict(
            N=N,
            recon_maxabs_diff=float(np.max(np.abs(L0 @ F0.T - Lr @ Fr.T))),
            contam_median=float(np.median(np.abs(Lr[so, 1]))),
            c0_times_median_lambda1=float(c0 * np.median(np.abs(L0[so, 0]))),
            cov_Fr=covF.tolist(),
            cov_Fr_theory=[[1 + c0 ** 2, -c0], [-c0, 1.0]],
            FrFr_over_T_minus_I_fro=float(np.linalg.norm(covF - np.eye(2))),
            LrLr_offdiag_over_diag=float(abs((Lr.T @ Lr)[0, 1]) / np.sqrt((Lr.T @ Lr)[0, 0] * (Lr.T @ Lr)[1, 1])),
        ))
    out["shear"] = rows

    # (b) standardised-architecture orbit: G with diag(G C G') = 1, first row (1,t)/norm
    rows = []
    for N in (500, 2000):
        dgp = simulate_dgp(N, 1000, ALPHA1, ALPHA2, SIGMA_E, seed=778_000 + N)
        L0, F0 = dgp["Lambda0"], dgp["F0"]
        Z = (F0 - F0.mean(0)) / F0.std(0)              # per-coordinate standardised "aligned" bottleneck
        C = np.corrcoef(Z, rowvar=False)
        for t in (0.5, 1.0):
            u = np.array([1.0, t])
            g1 = u / np.sqrt(u @ C @ u)
            G = np.array([[g1[0], g1[1]], [0.0, 1.0]])
            Zg = Z @ G.T
            Lg = (L0 * F0.std(0)[None, :]) @ np.linalg.inv(G)   # loadings on standardised coords, then gauge
            so = strong_only_idx(dgp)
            rows.append(dict(
                N=N, t=t,
                recon_maxabs_diff=float(np.max(np.abs((L0 * F0.std(0)[None, :]) @ Z.T - Lg @ Zg.T))),
                var_Zg=[float(x) for x in Zg.var(0)],
                contam_median=float(np.median(np.abs(Lg[so, 1]))),
                predicted=float(abs(G[0, 1] / G[0, 0]) * np.median(np.abs(L0[so, 0]) * F0.std(0)[0])),
                corr_Zg=float(np.corrcoef(Zg, rowvar=False)[0, 1]),
            ))
    out["standardised_orbit"] = rows

    # (c) post-hoc gauge fix recovers PCA's loadings exactly from ANY GL(2) reparametrisation
    dgp = simulate_dgp(500, 1000, ALPHA1, ALPHA2, SIGMA_E, seed=779_500)
    X = dgp["X"] - dgp["X"].mean(axis=1, keepdims=True)   # row-centred: PCA factors are then exactly zero-mean
    Ft, Lt, ev = pca_estimate(X, r=2)                     # F'F/T = I and Lambda'Lambda diagonal, exactly
    Lt_c = Lt
    errs_proj, errs_prod, conds = [], [], []
    for _ in range(25):
        while True:
            R = rng.standard_normal((2, 2)) * 1.5
            if abs(np.linalg.det(R)) > 0.2:
                break
        conds.append(float(np.linalg.cond(R)))
        Zr = Ft @ R.T
        Lr = Lt_c @ np.linalg.inv(R)
        Lp, _ = posthoc_projection_fix(X, Zr)
        Ld, _ = posthoc_product_fix(Lr @ Zr.T)
        errs_proj.append(col_match_err(Lp, Lt_c))
        errs_prod.append(col_match_err(Ld, Lt_c))
    out["posthoc_fix_exactness"] = dict(
        n_random_GL2=25, cond_range=[min(conds), max(conds)],
        max_rel_err_projection_fix=float(max(errs_proj)),
        max_rel_err_product_fix=float(max(errs_prod)))

    # (d) Sigma*_Lambda,N eigenvalues (Assumption 3(viii) with Sigma_F = I) and A5/A7/A8 ratios
    rows = []
    for N in (200, 500, 1000, 2000, 4000, 100_000, 1_000_000):
        r2 = np.random.default_rng(31 + N)
        s1, s2, n1, n2 = make_supports(N, ALPHA1, ALPHA2, r2)
        l1 = r2.uniform(1.0, 2.0, n1)
        l2 = r2.uniform(1.0, 2.0, n2)
        S = np.zeros((2, 2))
        S[0, 0] = np.sum(l1 ** 2) / N ** ALPHA1
        S[1, 1] = np.sum(l2 ** 2) / N ** ALPHA2
        # overlap contribution to the off-diagonal
        common, i1, i2 = np.intersect1d(s1, s2, return_indices=True)
        S[0, 1] = S[1, 0] = np.sum(l1[i1] * l2[i2]) / np.sqrt(N ** (ALPHA1 + ALPHA2))
        ev = np.sort(np.linalg.eigvalsh(S))[::-1]
        rows.append(dict(N=N, eig=[float(ev[0]), float(ev[1])], gap=float(ev[0] - ev[1]),
                         offdiag=float(S[0, 1])))
    out["sigma_star_lambda_eigs"] = rows
    out["sigma_star_lambda_limit_diag"] = 7.0 / 3.0

    ratios = []
    for T, Ns in ((2000, (200, 500, 1000, 2000, 4000)), (1500, (200, 500, 1500))):
        for N in Ns:
            ratios.append(dict(T=T, N=N,
                               A5_N1malpha_over_sqrtT=float(N ** (1 - ALPHA2) / np.sqrt(T)),
                               A7_N15malpha_over_T=float(N ** (1.5 - ALPHA2) / T),
                               A8_sqrtT_N_a1m2a2=float(np.sqrt(T) * N ** (ALPHA1 - 2 * ALPHA2))))
    out["assumption_ratios"] = ratios

    # (e) median |lambda1| on strong-only stocks; back-solved rotation angles
    meds = []
    for N in (200, 500, 1500):
        vals = []
        for seed in range(5):
            dgp = simulate_dgp(N, 200, ALPHA1, ALPHA2, SIGMA_E, seed=5000 * N + seed)
            vals.append(float(np.median(np.abs(dgp["Lambda0"][strong_only_idx(dgp), 0]))))
        meds.append(dict(N=N, median_lambda1_strong_only=float(np.median(vals))))
    out["median_lambda1"] = meds
    m = float(np.mean([x["median_lambda1_strong_only"] for x in meds]))
    out["angle_backsolve"] = dict(
        median_lambda1_used=m,
        note_formula_deg=[float(np.degrees(np.arcsin(v))) for v in (0.52, 0.84)],
        corrected_deg=[float(np.degrees(np.arcsin(v / m))) for v in (0.52, 0.84)],
        corrected_sin=[0.52 / m, 0.84 / m])
    with open(OUT.format("algebra"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=1))


# ----------------------------------------------------------------------------- stage A
def stage_A():
    import torch
    import p22_exp2_ae_gauge as e2
    torch.set_num_threads(1)
    res = {"by_N": {}, "linear_decoder": {}}

    def diagnose(X, dgp, z_std, b, lin_only):
        Z = z_std.astype(np.float64)
        Ft, Lt, ev = pca_estimate(X, r=2)
        perm_p, sg_p, _ = align_and_orient(Ft, dgp["F0"])
        pca_raw = contam_col((Lt[:, perm_p] * sg_p[None, :])[:, 1], dgp)      # Exp 2's PCA number
        pca_ord = contam_col(Lt[:, 1], dgp)                                     # eigenvalue-ordered, no truth
        perm_a, sg_a, corr_a = align_and_orient(Z, dgp["F0"])
        ae_raw = contam_col((b[:, perm_a] * sg_a[None, :])[:, 1], dgp)          # Exp 2's AE number
        Lp, Fp = posthoc_projection_fix(X, Z)
        d = dict(pca_contam_exp2_style=pca_raw, pca_contam_eig_ordered=pca_ord,
                 ae_raw_contam=ae_raw,
                 ae_fixed_projection_contam=contam_col(Lp[:, 1], dgp),
                 fixed_vs_pca_rel_err=col_match_err(Lp, Lt),
                 zz_corr=float(np.corrcoef(Z, rowvar=False)[0, 1]),
                 span=span_diagnostics(Ft, whiten(Z)))
        if lin_only:
            M = (Z - Z.mean(0)) @ b.T
            Ld, _ = posthoc_product_fix(M.T)
            d["ae_fixed_product_contam"] = contam_col(Ld[:, 1], dgp)
            d["fixed_product_vs_pca_rel_err"] = col_match_err(Ld, Lt)
        return d

    for N in e2.N_GRID:
        runs = []
        for seed in range(e2.N_SEEDS):
            t0 = time.time()
            dgp = simulate_dgp(N, e2.T, ALPHA1, ALPHA2, SIGMA_E, seed=5000 * N + seed)
            X = dgp["X"]
            model, z_std, mse = e2.train_one(X, seed=seed)
            d = diagnose(X, dgp, z_std, model.b.detach().numpy().astype(np.float64), False)
            d.update(N=N, seed=seed, ae_mse=mse)
            runs.append(d)
            print(f"[A] N={N} seed={seed} mse={mse:.4f} raw={d['ae_raw_contam']:.3f} "
                  f"fixed={d['ae_fixed_projection_contam']:.3f} pca={d['pca_contam_exp2_style']:.3f} "
                  f"cos={d['span']['cos_principal']} rel_err_vs_pca={d['fixed_vs_pca_rel_err']:.3f} "
                  f"zz_corr={d['zz_corr']:.2f} ({time.time()-t0:.0f}s)", flush=True)
        res["by_N"][str(N)] = runs
        with open(OUT.format("A"), "w") as f:
            json.dump(res, f, indent=2)

    # linear-decoder variant: c == 0, so the decoder is exactly linear in the standardised bottleneck
    import torch.nn as nn
    for N in (200, 500):
        runs = []
        for seed in range(3):
            t0 = time.time()
            dgp = simulate_dgp(N, e2.T, ALPHA1, ALPHA2, SIGMA_E, seed=5000 * N + seed)
            X = dgp["X"]
            torch.manual_seed(seed)
            Xt = torch.tensor(X.T, dtype=torch.float32)
            model = e2.DisjointDecoderAE(N, e2.HIDDEN)
            with torch.no_grad():
                model.c.zero_()
            model.c.requires_grad_(False)
            opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=e2.LR)
            for ep in range(e2.EPOCHS):
                opt.zero_grad()
                Xhat, z_std_t = model(Xt)
                loss = ((Xhat - Xt) ** 2).mean()
                loss.backward()
                opt.step()
            with torch.no_grad():
                Xhat, z_std_t = model(Xt)
                mse = float(((Xhat - Xt) ** 2).mean().item())
            d = diagnose(X, dgp, z_std_t.numpy(), model.b.detach().numpy().astype(np.float64), True)
            d.update(N=N, seed=seed, ae_mse=mse)
            runs.append(d)
            print(f"[A-lin] N={N} seed={seed} mse={mse:.4f} raw={d['ae_raw_contam']:.3f} "
                  f"fixed_proj={d['ae_fixed_projection_contam']:.3f} fixed_prod={d['ae_fixed_product_contam']:.3f} "
                  f"pca={d['pca_contam_exp2_style']:.3f} rel_err_prod={d['fixed_product_vs_pca_rel_err']:.3f} "
                  f"({time.time()-t0:.0f}s)", flush=True)
        res["linear_decoder"][str(N)] = runs
        with open(OUT.format("A"), "w") as f:
            json.dump(res, f, indent=2)
    print("wrote", OUT.format("A"))


# ----------------------------------------------------------------------------- stage B
def stage_B():
    import torch
    import p22_exp3_whitening_sweep as e3
    torch.set_num_threads(1)
    res = {"by_delta": {}}
    for delta in e3.DELTA_GRID:
        runs = []
        for seed in range(e3.N_SEEDS):
            t0 = time.time()
            dgp = simulate_dgp(e3.N, e3.T, ALPHA1, ALPHA2, SIGMA_E, seed=9000 + 17 * seed)
            X = dgp["X"]
            model, z_std, mse, wh, nl_share, cov = e3.train_one(X, seed=seed, delta=delta)
            Z = z_std.astype(np.float64)
            b = model.b.detach().numpy().astype(np.float64)
            Ft, Lt, ev = pca_estimate(X, r=2)
            perm_a, sg_a, _ = align_and_orient(Z, dgp["F0"])
            raw = contam_col((b[:, perm_a] * sg_a[None, :])[:, 1], dgp)
            Lp, _ = posthoc_projection_fix(X, Z)
            d = dict(delta=delta, seed=seed, mse=mse, wh_resid=wh, nl_share=nl_share,
                     ae_raw_contam=raw, ae_fixed_projection_contam=contam_col(Lp[:, 1], dgp),
                     pca_contam=contam_col(Lt[:, 1], dgp), fixed_vs_pca_rel_err=col_match_err(Lp, Lt),
                     zz_corr=float(np.corrcoef(Z, rowvar=False)[0, 1]),
                     span=span_diagnostics(Ft, whiten(Z)),
                     rank1_mse_floor=float(SIGMA_E ** 2 + np.mean(np.sum(dgp["Lambda0"][:, 1:2] ** 2, axis=1))))
            runs.append(d)
            print(f"[B] delta={delta} seed={seed} mse={mse:.4f} (rank-1 floor {d['rank1_mse_floor']:.4f}) "
                  f"raw={raw:.3f} fixed={d['ae_fixed_projection_contam']:.3f} pca={d['pca_contam']:.3f} "
                  f"cos={d['span']['cos_principal']} rot={d['span']['rotation_deg']:.1f} "
                  f"({time.time()-t0:.0f}s)", flush=True)
        res["by_delta"][str(delta)] = runs
        with open(OUT.format("B"), "w") as f:
            json.dump(res, f, indent=2)
    print("wrote", OUT.format("B"))


# ----------------------------------------------------------------------------- stage D
def stage_D():
    T = 2000
    N_GRID = [200, 500, 1000, 2000, 4000]
    N_SEEDS = 8
    res = {"T": T, "n_seeds": N_SEEDS, "designs": {}}
    for name, s in (("equal", 1.0), ("distinct", 1.6)):
        by_N = {}
        for N in N_GRID:
            q21, contam = [], []
            for seed in range(N_SEEDS):
                dgp = simulate_dgp(N, T, ALPHA1, ALPHA2, SIGMA_E, seed=1000 * N + seed)
                X, L0, F0 = dgp["X"], dgp["Lambda0"], dgp["F0"]
                if s != 1.0:
                    X = X + (s - 1.0) * np.outer(L0[:, 1], F0[:, 1])
                    L0 = L0.copy()
                    L0[:, 1] *= s
                    dgp = dict(dgp, X=X, Lambda0=L0)
                Ft, Lt, ev = pca_estimate(X, r=2)
                perm, sg, _ = align_and_orient(Ft, F0)
                Fo = Ft[:, perm] * sg[None, :]
                Lo = Lt[:, perm] * sg[None, :]
                Q = rotation_Q(Fo, F0)
                q21.append(abs(float(Q[1, 0])))
                contam.append(contam_col(Lo[:, 1], dgp))
            by_N[str(N)] = dict(Q21_median=float(np.median(q21)), contam_median=float(np.median(contam)),
                                Q21_all=q21, contam_all=contam)
            print(f"[D] {name} N={N} |Q21|med={np.median(q21):.4f} contam med={np.median(contam):.4f}", flush=True)
        logN = np.log(np.array(N_GRID, float))
        sq = np.polyfit(logN, np.log([by_N[str(N)]["Q21_median"] for N in N_GRID]), 1)[0]
        sc = np.polyfit(logN, np.log([by_N[str(N)]["contam_median"] for N in N_GRID]), 1)[0]
        res["designs"][name] = dict(weak_scale=s, by_N=by_N, Q21_exponent=float(sq),
                                    contam_exponent=float(sc),
                                    sigma_star_lambda_limit=[7 / 3, 7 / 3 * s * s])
        print(f"[D] {name}: fitted exponents |Q21| {sq:.3f}, contam {sc:.3f}", flush=True)
        with open(OUT.format("D"), "w") as f:
            json.dump(res, f, indent=2)
    print("wrote", OUT.format("D"))


if __name__ == "__main__":
    {"algebra": stage_algebra, "A": stage_A, "B": stage_B, "D": stage_D}[sys.argv[1]]()
