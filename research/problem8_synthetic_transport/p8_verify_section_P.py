"""Problem 8 -- independent re-derivation of every number in
`notes/problem8_synthetic_market_transport/gate_stage_results.md` section P.

Read-only.  numpy only.  ~20 s on a CPU.  Consumes exactly two committed
artefacts and nothing else:

    results/dev_signals.npz    (run 4, commit a99d238)
    results/gate_dev.json      (run 4, commit a99d238)

It re-derives, independently of `p8_dir_clarify.py` and `p8_gate_run.py`:

  * measurement 1's `rho_raw` and `rho_vs_D_residual`, and the EXACT identity
    that splits the latter into a "truth" term and an "agreement-with-D" term;
  * arm D's own out-of-sample skill on both target families;
  * the same statistics with `f^D` entered as a FREE regressor (the
    Chong-Hendry / Fair-Shiller form) rather than differenced out at a
    coefficient forced to 1, which is what design section 5.1's P1 does;
  * measurement 3's residual-on-controls ladder, its decomposition into the
    `s_loc + s_disp + s_shape` components, and the exact-span identity
    `s_disp = -z_t + a_t*z_t` that design amendment A6 option (a) rests on;
  * V2c-real's attenuation criterion re-stated on the A6-binding control set
    (the number section N.1.6 said the A6 decision needed and did not have);
  * the baseline-free correlations of every DIR-family signal with the realised
    outcome.

Run:  python p8_verify_section_P.py
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

OUT = pathlib.Path(__file__).resolve().parent / "results"
BLOCK = 24          # moving-block bootstrap block length, as p8_skill.py / p8_dir_clarify.py
B_BOOT = 2000
LAM_MIN = 0.868     # V2c attenuation criterion, gate_stage_results.md section 4.4
LAM_CONST = 1.74803  # lambda / sqrt(1 - lambda^2) at lambda = 0.868

_checks: list[tuple[str, bool, str]] = []


def check(name: str, got: float, want: float, tol: float = 5e-4) -> None:
    ok = abs(got - want) <= tol
    _checks.append((name, ok, f"got {got:.6g} want {want:.6g}"))


# --------------------------------------------------------------- data
def load():
    z = np.load(OUT / "dev_signals.npz")
    g = {k: z[k].astype(np.float64) if z[k].dtype.kind == "f" else z[k] for k in z.files}
    j = json.load(open(OUT / "gate_dev.json"))
    return g, j


def corr(a, b):
    if a.std() <= 0 or b.std() <= 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def resid(y, X):
    """Residual of y on [1] + X (list of regressors)."""
    A = np.column_stack([np.ones(len(y))] + list(X))
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    return y - A @ b


def partial(a, b, ctl):
    return corr(resid(a, ctl), resid(b, ctl))


def _mb_index(n, block, B, seed):
    L = int(max(1, min(block, n)))
    starts = np.arange(0, n - L + 1)
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    for _ in range(B):
        ch = rng.choice(starts, size=nb, replace=True)
        yield np.concatenate([np.arange(s, s + L) for s in ch])[:n]


def boot(fn, n, seed, B=B_BOOT):
    d = np.array([fn(i) for i in _mb_index(n, BLOCK, B, seed)])
    return (float(fn(np.arange(n))), float(np.quantile(d, 0.025)),
            float(np.quantile(d, 0.975)), float(d.std()))


def nw_t(y, x, ctl, lags=2):
    """Newey-West t on the coefficient of `x`, as PL.p1 does."""
    A = np.column_stack([np.ones(len(y)), x] + list(ctl))
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    u = y - A @ b
    Ai = np.linalg.pinv(A.T @ A)
    S = (A * u[:, None]).T @ (A * u[:, None])
    for L in range(1, lags + 1):
        w = 1.0 - L / (lags + 1)
        M = (A[L:] * u[L:, None]).T @ (A[:-L] * u[:-L, None])
        S += w * (M + M.T)
    V = Ai @ S @ Ai
    return float(b[1] / np.sqrt(V[1, 1]))


# --------------------------------------------------------------- main
def main() -> None:
    s, j = load()
    Y, D, m = s["Y_ret"], s["D_ret"], s["mu_mean"]
    e = Y - D
    zt, at = s["z_t"], s["a_t"]
    n = Y.size
    sdir = 0.5 * (s["s_dir_a"] + s["s_dir_b"])
    half = 0.5 * (s["s_dir_a"] - s["s_dir_b"])           # MC-noise half-difference
    sshape = 0.5 * (s["s_shape_a"] + s["s_shape_b"])
    smag = 0.5 * (s["s_mag_a"] + s["s_mag_b"])
    sloc, sdisp, sminus, sstat = s["s_loc"], s["s_disp"], s["s_minus"], s["s_static"]
    Ylr, Dlr = s["Y_logrv"], s["D_lrv"]
    elr = Ylr - Dlr
    C_A5 = [zt]
    C_A6 = [zt, at, at * zt]

    print(f"n_events = {n}\n")

    # ---------------------------------------------------- P.1 measurement 1
    print("=" * 74)
    print("P.1  MEASUREMENT 1 -- what the negative residual actually is")
    print("=" * 74)
    r_raw, lo1, hi1, se1 = boot(lambda i: corr(m[i], Y[i]), n, 20260811)
    r_par, lo2, hi2, se2 = boot(lambda i: corr(m[i], e[i]), n, 20260812)
    print(f"  rho(m_hat, Y)      = {r_raw:+.6f}  CI95 [{lo1:+.4f}, {hi1:+.4f}]  se {se1:.4f}")
    print(f"  rho(m_hat, Y - D)  = {r_par:+.6f}  CI95 [{lo2:+.4f}, {hi2:+.4f}]  se {se2:.4f}"
          f"   |z| = {abs(r_par/se2):.2f}")
    check("M1 rho_raw", r_raw, 0.00379661, 1e-5)
    check("M1 rho_vs_D_residual", r_par, -0.07287644, 1e-5)

    # the exact identity
    t_truth = corr(m, Y) * Y.std() / e.std()
    t_agree = -corr(m, D) * D.std() / e.std()
    print(f"\n  EXACT identity  rho(m,e) = rho(m,Y)*sd(Y)/sd(e)  -  rho(m,D)*sd(D)/sd(e)")
    print(f"                           = {t_truth:+.6f}          {t_agree:+.6f}"
          f"        = {t_truth + t_agree:+.6f}")
    print(f"  share of the statistic carried by the agreement-with-D term: "
          f"{abs(t_agree)/(abs(t_truth)+abs(t_agree))*100:.1f}%")
    print(f"  rho(m_hat, D_ret) = {corr(m, D):+.5f}")
    check("M1 identity closes", t_truth + t_agree, r_par, 1e-6)
    check("rho(m,D)", corr(m, D), 0.14239, 1e-4)

    # arm D's own skill
    print(f"\n  ARM D, return head (the DIR baseline every S-vs-D number is measured against):")
    r2_D = 1.0 - np.mean(e ** 2) / Y.var()
    shrink = np.cov(D, Y)[0, 1] / D.var()
    print(f"    sd(D)/sd(Y)          = {D.std()/Y.std():.4f}")
    print(f"    rho(D, Y)            = {corr(D, Y):+.5f}")
    print(f"    OOS R^2 (1 - MSE/Var)= {r2_D:+.4f}      <-- NEGATIVE: worse than a constant")
    print(f"    optimal shrinkage    = Cov(D,Y)/Var(D) = {shrink:+.5f}")
    print(f"    rho(e, D)            = {corr(e, D):+.5f}  (an efficient forecast has 0)")
    r2_Dlr = 1.0 - np.mean(elr ** 2) / Ylr.var()
    print(f"  ARM D, log-RV head (the MAG baseline), for contrast:")
    print(f"    rho(D_lrv, Y_logrv)  = {corr(Dlr, Ylr):+.5f}   OOS R^2 = {r2_Dlr:+.4f}"
          f"   optimal shrinkage = {np.cov(Dlr, Ylr)[0,1]/Dlr.var():+.4f}")
    check("arm D return-head OOS R2", r2_D, -0.4059, 1e-3)
    check("arm D logrv-head OOS R2", r2_Dlr, 0.2851, 1e-3)

    # is the replicated "D under-fits z_t" finding real?
    print(f"\n  The four-times-replicated CONTROL_ONLY z_t-vs-D finding, decomposed:")
    print(f"    rho(Y, z_t) = {corr(Y, zt):+.5f}   rho(D, z_t) = {corr(D, zt):+.5f}"
          f"   rho(e, z_t) = {corr(e, zt):+.5f}")
    share_D = (-corr(D, zt) * D.std() / e.std()) / corr(e, zt)
    print(f"    share of rho(e,z_t) contributed by D's own loading: {share_D*100:.1f}%")
    check("share of rho(e,z) from the D leg", share_D, 0.7018, 2e-3)

    # ---------------------------------------------------- corrected P1
    print("\n" + "=" * 74)
    print("P.1.5  P1 AS DESIGNED  vs  P1 WITH f^D AS A FREE REGRESSOR")
    print("=" * 74)
    print(f"  {'signal':10s} | {'e ~ s + [z,a,az]':>26s} | {'e ~ s + [z,a,az] + D':>26s}")
    for nm, sig in [("s_dir", sdir), ("s_shape", sshape), ("s_loc", sloc),
                    ("s_minus", sminus), ("m_hat", m)]:
        t_o, rp_o = nw_t(e, sig, C_A6), partial(sig, e, C_A6)
        t_n, rp_n = nw_t(e, sig, C_A6 + [D]), partial(sig, e, C_A6 + [D])
        print(f"  {nm:10s} | t {t_o:+6.3f}  rho {rp_o:+.4f}   | t {t_n:+6.3f}  rho {rp_n:+.4f}")
    check("m_hat P1 as designed (A6)", partial(m, e, C_A6), -0.07091, 1e-4)
    check("m_hat P1 with D free", partial(m, e, C_A6 + [D]), 0.00573, 1e-4)

    # MAG, whose baseline head is sane
    print(f"\n  MAG family (its baseline head is sane, so the same test is meaningful):")
    p_o, lo, hi, se = boot(lambda i: corr(smag[i] - smag[i].mean(), elr[i] - elr[i].mean()),
                           n, 13)
    print(f"    rho(s_mag, Y_logrv - D_lrv)                = {p_o:+.5f}"
          f"  CI95 [{lo:+.4f}, {hi:+.4f}]  |z| {abs(p_o/se):.2f}")
    p_n, lo, hi, se = boot(lambda i: partial(smag[i], elr[i], [Dlr[i]]), n, 14)
    print(f"    rho(s_mag, Y_logrv - D_lrv | D_lrv free)   = {p_n:+.5f}"
          f"  CI95 [{lo:+.4f}, {hi:+.4f}]  |z| {abs(p_n/se):.2f}")
    p_b, lo, hi, se = boot(lambda i: corr(smag[i], Ylr[i]), n, 15)
    print(f"    baseline-free rho(s_mag, Y_logrv)          = {p_b:+.5f}"
          f"  CI95 [{lo:+.4f}, {hi:+.4f}]   <-- WRONG SIGN vs design section 4.2")
    check("MAG P1 as designed", p_o, 0.04704, 2e-3)
    check("MAG P1 with D_lrv free", p_n, -0.03926, 2e-3)

    # ---------------------------------------------------- P.2 measurement 3
    print("\n" + "=" * 74)
    print("P.2  MEASUREMENT 3 -- what survives the A6 control set, and what it is")
    print("=" * 74)
    r_sdir = resid(sdir, C_A6)
    r_sloc = resid(sloc, C_A6)
    r_sshape = resid(sshape, C_A6)
    r_sdisp = resid(sdisp, C_A6)
    print(f"  sd(resid s_dir  | [1,z,a,az]) = {r_sdir.std():.6f}   (dir_clarify.json: 0.4725370)")
    print(f"  ratio to s_loc's own sd       = {r_sdir.std()/sloc.std():.4f}   "
          f"(dir_clarify.json: 3.4512)")
    print(f"  sd(resid s_disp | [1,z,a,az]) = {r_sdisp.std():.4g}   <-- the A6/N.1.4 exact-span "
          f"identity, confirmed")
    print(f"  variance share of resid(s_dir) from s_shape = {r_sshape.var()/r_sdir.var():.3f}")
    print(f"  variance share of resid(s_dir) from s_loc   = {r_sloc.var()/r_sdir.var():.3f}")
    print(f"  corr(resid s_dir, resid s_shape) = {corr(r_sdir, r_sshape):+.4f};  "
          f"corr(resid s_dir, resid s_loc) = {corr(r_sdir, r_sloc):+.4f}")
    check("M3 residual sd on A6 controls", r_sdir.std(), 0.4725370, 1e-5)
    check("M3 ratio to s_loc", r_sdir.std() / sloc.std(), 3.4512130, 1e-4)
    check("s_disp lies exactly in span[z, a*z]", r_sdisp.std(), 0.0, 1e-6)
    check("s_shape variance share of the residual", r_sshape.var() / r_sdir.var(), 0.946, 2e-3)

    # V2c on the A6-binding residual -- the number section N.1.6 said was missing
    sig_n = half.std() * np.sqrt(2.0)          # single-draw MC noise, the gate's convention
    print(f"\n  V2c-real re-stated on each control set (gate convention: sigma_noise = ONE draw)")
    print(f"  sigma_noise (single draw) = {sig_n:.6f}   (gate_dev.json: "
          f"{j['v2c_real_s_dir']['sigma_noise_MC']:.6f})")
    check("sigma_noise reproduces", sig_n, j["v2c_real_s_dir"]["sigma_noise_MC"], 1e-5)
    for nm, ctl in [("[z]      (A5, what the gate reports)", C_A5),
                    ("[z,a,az] (A6, now binding)", C_A6)]:
        r = resid(sdir, ctl)
        sg = np.sqrt(max(r.var() - sig_n ** 2 / 2.0, 0.0))
        lam = sg / np.hypot(sg, sig_n)
        Ns = 256.0 * (sig_n / (sg / LAM_CONST)) ** 2 if sg > 0 else float("inf")
        print(f"    s_dir | {nm:36s}: sigma_s {sg:.4f}  lambda {lam:.4f}  "
              f"{'PASS' if lam >= LAM_MIN else 'FAIL'}  floor {0.025*lam:.5f}  N* {Ns:.0f}")
    r = resid(sdir, C_A5)
    sg = np.sqrt(max(r.var() - sig_n ** 2 / 2.0, 0.0))
    check("V2c lambda on [z] reproduces the gate",
          sg / np.hypot(sg, sig_n), j["v2c_real_s_dir"]["lambda_att_orthogonal"], 1e-3)
    r6 = resid(sdir, C_A6)
    sg6 = np.sqrt(max(r6.var() - sig_n ** 2 / 2.0, 0.0))
    check("V2c lambda on the A6 control set", sg6 / np.hypot(sg6, sig_n), 0.8214, 2e-3)

    # ---------------------------------------------------- P.3 baseline-free DIR
    print("\n" + "=" * 74)
    print("P.3  BASELINE-FREE DIR -- does any transport signal correlate with Y at all?")
    print("=" * 74)
    for nm, sig in [("s_dir", sdir), ("s_shape", sshape), ("s_loc", sloc),
                    ("s_minus", sminus), ("s_static", sstat), ("m_hat", m),
                    ("s_disp", sdisp)]:
        p, lo, hi, se = boot(lambda i, x=sig: corr(x[i], Y[i]), n, 21)
        q, qlo, qhi, qse = boot(lambda i, x=sig: partial(x[i], Y[i], [c[i] for c in C_A6]), n, 22)
        print(f"  rho({nm:8s}, Y) = {p:+.5f} CI [{lo:+.4f},{hi:+.4f}]  |  "
              f"A6-partial {q:+.5f} CI [{qlo:+.4f},{qhi:+.4f}]  |z| {abs(q/qse):.2f}")
    check("baseline-free rho(s_dir, Y)", corr(sdir, Y), 0.00174, 1e-4)
    check("baseline-free A6-partial rho(s_dir, Y)", partial(sdir, Y, C_A6), -0.01196, 1e-4)
    check("baseline-free rho(m_hat, Y)", corr(m, Y), 0.00380, 1e-4)

    # ---------------------------------------------------- verdict
    print("\n" + "=" * 74)
    bad = [c for c in _checks if not c[1]]
    for nm, ok, detail in _checks:
        print(f"  [{'ok ' if ok else 'FAIL'}] {nm:48s} {detail}")
    print("=" * 74)
    print("ALL CHECKS PASS" if not bad else f"{len(bad)} CHECK(S) FAILED")


if __name__ == "__main__":
    main()
