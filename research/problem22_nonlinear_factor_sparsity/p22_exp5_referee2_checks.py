"""
Experiment 5 (second referee round, 2026-09-25): fresh-code recomputation of the numbers
the SECOND independent referee disputed or could not tie to the note. Numpy/scipy only (no
torch), own DGP code (does NOT import p22_common's simulator), seeds disjoint from Exp 1-4.

Stages (run one at a time; each writes results/p22_exp5_<stage>.json):
  angles : back-solved rotation angles of Exp 3's raw contamination from the STORED raw
           values (unrounded; the note's first corrected figure used rounded 0.52 / 0.84).
  plaut  : is the decoder-SVD read-out (left singular vectors of the decoder weight matrix,
           the recovery rule of Plaut 2018, v3 "Hypothesis") invariant to the GL(r) gauge of
           the UNREGULARISED linear AE? Compared with the product-SVD fix of Proposition 5.
  sweep  : how far can the product-SVD fix degrade when the fitted rank-2 product is NOT the
           best rank-2 approximation? Adversarial family: rotate the 2nd singular pair
           (u2, v2) toward the 3rd (u3, v3) by angle phi, keeping (s1, s2). Two loading
           designs (positive Uniform[1,2] as in Exp 1-4; random-sign Uniform[1,2]).
  decay  : (`decay` = 8 seeds; `decay 24` = 24 seeds, seeds 200-223) PCA decay of |Q_21| and of the strong-only weak-column contamination vs N for the
           two loading designs (positive vs random-sign), plus the loading-column
           correlation (the support-overlap term).
  boot   : bootstrap intervals for the 24-seed decay exponents and the level ratios.
Every number quoted from these stages in the note is emitted here.
"""
import json
import os
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import scipy.linalg as sla  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
A1, A2, SIG = 0.9, 0.6, 0.4


def dgp(N, T, seed, signed):
    """Fresh simulator. r=2, supports of size round(N^a1), round(N^a2) drawn independently
    (overlap allowed); magnitudes Uniform[1,2]; if `signed`, an independent random sign per
    nonzero loading; F ~ N(0, I_2); e ~ N(0, SIG^2)."""
    rng = np.random.default_rng([20260925, seed, N, int(signed)])
    n1, n2 = min(N, int(round(N ** A1))), min(N, int(round(N ** A2)))
    s1 = np.sort(rng.choice(N, n1, replace=False))
    s2 = np.sort(rng.choice(N, n2, replace=False))
    L = np.zeros((N, 2))
    L[s1, 0] = rng.uniform(1, 2, n1) * (rng.choice([-1, 1], n1) if signed else 1)
    L[s2, 1] = rng.uniform(1, 2, n2) * (rng.choice([-1, 1], n2) if signed else 1)
    F = rng.standard_normal((T, 2))
    X = L @ F.T
    for j in range(0, T, 500):  # add noise in column chunks (memory)
        X[:, j:j + 500] += SIG * rng.standard_normal((N, min(500, T - j)))
    strong_only = np.setdiff1d(s1, s2)
    return X, F, L, strong_only


def pca_top2(X):
    """Bai-Ng / Wei-Zhang PC estimator (uncentred): F~ = sqrt(T) top-2 eigvecs of X'X/(NT)."""
    N, T = X.shape
    G = X.T @ X / (N * T)
    w, V = sla.eigh(G, subset_by_index=[T - 2, T - 1])
    V = V[:, ::-1]
    F = np.sqrt(T) * V
    return F, X @ F / T


def stage_angles():
    d = json.load(open(os.path.join(RES, "p22_exp4_B.json")))["by_delta"]
    alg = json.load(open(os.path.join(RES, "p22_exp4_algebra.json")))
    lam = alg["angle_backsolve"]["median_lambda1_used"]
    lam500 = [r for r in alg["median_lambda1"] if r["N"] == 500][0]["median_lambda1_strong_only"]
    raw0 = [r["ae_raw_contam"] for r in d["0.0"]]
    rawall = [r["ae_raw_contam"] for dl in d for r in d[dl]]
    span2 = [r["span"]["cos_principal"][1] for dl in d for r in d[dl]]
    span1 = [r["span"]["cos_principal"][0] for dl in d for r in d[dl]]
    deg = lambda c, l: float(np.degrees(np.arcsin(c / l)))
    out = {
        "median_lambda1_used": lam, "median_lambda1_N500": lam500,
        "raw_delta0_min_max": [min(raw0), max(raw0)],
        "raw_alldelta_min_max": [min(rawall), max(rawall)],
        "deg_delta0_lam_used": [deg(min(raw0), lam), deg(max(raw0), lam)],
        "deg_alldelta_lam_used": [deg(min(rawall), lam), deg(max(rawall), lam)],
        "deg_alldelta_lam_N500": [deg(min(rawall), lam500), deg(max(rawall), lam500)],
        "span_cos_first_min_max": [min(span1), max(span1)],
        "span_cos_second_min_max": [min(span2), max(span2)],
        "n_runs": len(rawall),
    }
    return out


def rand_gl2(rng, cond_max=40.0):
    while True:
        G = rng.standard_normal((2, 2))
        c = np.linalg.cond(G)
        if 1.2 < c < cond_max:
            return G


def stage_plaut():
    out = {}
    N, T = 500, 1000
    for signed in (False, True):
        X, F, L, so = dgp(N, T, 1, signed)
        Xc = X - X.mean(axis=1, keepdims=True)  # AE has biases -> row-centred data
        U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
        Ur, Sr, Vr = U[:, :2], S[:2], Vt[:2].T
        B0, Z0 = Ur * Sr, Vr  # a particular factorisation of the best rank-2 fit
        P = B0 @ Z0.T
        lam_pca = Ur * Sr / np.sqrt(T)
        pca_c = float(np.median(np.abs(lam_pca[so, 1])))
        rng = np.random.default_rng(777)
        rows = []
        for _ in range(25):
            G = rand_gl2(rng)
            B, Z = B0 @ np.linalg.inv(G), Z0 @ G.T  # B Z' = P exactly
            prod_err = float(np.abs(B @ Z.T - P).max())
            # (i) product-SVD (Proposition 5)
            Up, Sp, _ = np.linalg.svd(B @ Z.T, full_matrices=False)
            lam_prod = Up[:, :2] * Sp[:2] / np.sqrt(T)
            e_prod = float(np.linalg.norm(np.abs(lam_prod) - np.abs(lam_pca)) / np.linalg.norm(lam_pca))
            # (ii) decoder-SVD (Plaut 2018 recovery rule): left singular vectors of B
            Ub, _, _ = np.linalg.svd(B, full_matrices=False)
            cosm = np.abs(Ur.T @ Ub[:, :2])  # 2x2, identity iff same directions up to sign
            lam_dec = Ub[:, :2] * Sr / np.sqrt(T)  # decoder-SVD directions, PCA singular values as scale
            e_dec = float(np.linalg.norm(np.abs(lam_dec) - np.abs(lam_pca)) / np.linalg.norm(lam_pca))
            rows.append(dict(cond=float(np.linalg.cond(G)), prod_err=prod_err, rel_err_product_svd=e_prod,
                             dec_cos_diag=[float(cosm[0, 0]), float(cosm[1, 1])],
                             dec_cos_offdiag_max=float(max(cosm[0, 1], cosm[1, 0])),
                             rel_err_decoder_svd=e_dec,
                             contam_decoder_svd=float(np.median(np.abs(lam_dec[so, 1])))))
        out["signed" if signed else "positive"] = dict(
            pca_contam=pca_c,
            max_prod_err=max(r["prod_err"] for r in rows),
            max_rel_err_product_svd=max(r["rel_err_product_svd"] for r in rows),
            median_rel_err_decoder_svd=float(np.median([r["rel_err_decoder_svd"] for r in rows])),
            max_rel_err_decoder_svd=max(r["rel_err_decoder_svd"] for r in rows),
            min_dec_cos_diag=min(min(r["dec_cos_diag"]) for r in rows),
            median_contam_decoder_svd=float(np.median([r["contam_decoder_svd"] for r in rows])),
            max_contam_decoder_svd=max(r["contam_decoder_svd"] for r in rows),
            n_G=len(rows), rows=rows)
    return out


def stage_sweep():
    out = {}
    T = 800
    phis = [0.0, 0.05, 0.1, 0.2, 0.4, 0.8]
    for signed in (False, True):
        for N in (300, 800):
            per_phi = {p: dict(excess=[], excess_rel_noise=[], contam=[]) for p in phis}
            pca_contam = []
            for seed in range(5):
                X, F, L, so = dgp(N, T, 100 + seed, signed)
                Xc = X - X.mean(axis=1, keepdims=True)
                U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
                mse_pca = float(((Xc - (U[:, :2] * S[:2]) @ Vt[:2]) ** 2).mean())
                for p in phis:
                    c, s = np.cos(p), np.sin(p)
                    u2 = c * U[:, 1] + s * U[:, 2]
                    v2 = c * Vt[1] + s * Vt[2]
                    fit = S[0] * np.outer(U[:, 0], Vt[0]) + S[1] * np.outer(u2, v2)
                    mse = float(((Xc - fit) ** 2).mean())
                    Uf, Sf, _ = np.linalg.svd(fit, full_matrices=False)  # product-SVD fix
                    lam = Uf[:, :2] * Sf[:2] / np.sqrt(T)
                    per_phi[p]["excess"].append(mse - mse_pca)
                    per_phi[p]["excess_rel_noise"].append((mse - mse_pca) / SIG ** 2)
                    per_phi[p]["contam"].append(float(np.median(np.abs(lam[so, 1]))))
                    if p == 0.0:
                        pca_contam.append(per_phi[p]["contam"][-1])
            key = f"{'signed' if signed else 'positive'}_N{N}"
            out[key] = dict(
                pca_contam_median=float(np.median(pca_contam)),
                by_phi={str(p): dict(
                    excess_mse_median=float(np.median(v["excess"])),
                    excess_over_noise_var_median=float(np.median(v["excess_rel_noise"])),
                    contam_median=float(np.median(v["contam"])),
                    contam_min=float(min(v["contam"])), contam_max=float(max(v["contam"])),
                    ratio_to_pca_median=float(np.median(np.array(v["contam"]) / np.array(pca_contam))))
                    for p, v in per_phi.items()})
    return out


def stage_decay(n_seeds=8):
    out = {}
    T = 2000
    Ns = [200, 500, 1000, 2000, 4000]
    for signed in (False, True):
        rec = {}
        for N in Ns:
            q21, ct, gc, l1 = [], [], [], []
            for seed in range(n_seeds):
                X, F, L, so = dgp(N, T, 200 + seed, signed)
                Ft, Lt = pca_top2(X)
                Q = Ft.T @ F / T
                q21.append(abs(Q[1, 0]))
                ct.append(float(np.median(np.abs(Lt[so, 1]))))
                l1.append(float(np.median(np.abs(L[so, 0]))))
                gc.append(abs(float(L[:, 0] @ L[:, 1] / np.sqrt((L[:, 0] @ L[:, 0]) * (L[:, 1] @ L[:, 1])))))
                del X, Ft, Lt
            rec[N] = dict(q21_median=float(np.median(q21)), contam_median=float(np.median(ct)),
                          loading_col_corr_median=float(np.median(gc)), lam1_strong_only_median=float(np.median(l1)),
                          q21_all=q21, contam_all=ct)
        lx = np.log(Ns)
        slope = lambda k: float(np.polyfit(lx, np.log([rec[N][k] for N in Ns]), 1)[0])
        out["signed" if signed else "positive"] = dict(
            by_N=rec, exponent_q21=slope("q21_median"), exponent_contam=slope("contam_median"), T=T, n_seeds=n_seeds)
    return out


def stage_boot():
    """Bootstrap (over seeds within each N, 2000 resamples, rng seed 5) 95% interval of the fitted
    log-log exponents of the 24-seed decay run, and the positive/random-sign level ratios."""
    d = json.load(open(os.path.join(RES, "p22_exp5_decay24.json")))
    Ns = [200, 500, 1000, 2000, 4000]
    lx = np.log(Ns)
    rng = np.random.default_rng(5)
    out = {}
    for k in ("positive", "signed"):
        for key, allk in (("q21", "q21_all"), ("contam", "contam_all")):
            arr = {N: np.array(d[k]["by_N"][str(N)][allk]) for N in Ns}
            sl = [np.polyfit(lx, np.log([np.median(rng.choice(arr[N], len(arr[N]))) for N in Ns]), 1)[0]
                  for _ in range(2000)]
            out[f"{k}_{key}_exponent_ci95"] = [float(x) for x in np.percentile(sl, [2.5, 97.5])]
    out["level_ratio_positive_over_signed"] = {
        str(N): dict(q21=d["positive"]["by_N"][str(N)]["q21_median"] / d["signed"]["by_N"][str(N)]["q21_median"],
                     contam=d["positive"]["by_N"][str(N)]["contam_median"] / d["signed"]["by_N"][str(N)]["contam_median"])
        for N in Ns}
    cc = [d["positive"]["by_N"][str(N)]["loading_col_corr_median"] for N in Ns]
    out["positive_loading_col_corr_exponent"] = float(np.polyfit(lx, np.log(cc), 1)[0])
    return out


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "decay" and len(sys.argv) > 2:  # `decay 24`: more seeds (seeds 200.. reuse the 8-seed run's first 8)
        res, stage = stage_decay(int(sys.argv[2])), f"decay{int(sys.argv[2])}"
    else:
        res = dict(angles=stage_angles, plaut=stage_plaut, sweep=stage_sweep, decay=stage_decay,
                   boot=stage_boot)[stage]()
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, f"p22_exp5_{stage}.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("by_N",)}, indent=1)[:6000])
