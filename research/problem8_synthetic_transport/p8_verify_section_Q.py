"""Problem 8 -- section Q: independent adversarial verification of section P.

Read-only, CPU-only, numpy + scipy, ~30 s.  Consumes ONLY the committed
artefacts `results/dev_signals.npz`, `results/dir_clarify.json`,
`results/gate_dev.json` and `results/gate_v2.json`.

Written INDEPENDENTLY of `p8_dir_clarify.py` (which produced the numbers) and of
`p8_verify_section_P.py` (which section P wrote to check itself): every statistic
below is re-derived from the raw arrays with its own OLS / HAC / bootstrap code.
`p8_verify_section_P.py` is not imported and its assertions are not reused.

What this adds beyond re-checking arithmetic -- six checks section P does not
make, each of which could have overturned it:

  Q.1  Is the "significantly negative" rho_vs_D_residual a construction
       artefact?  Three independent ways it could have been: (i) residualisation
       over-fitting -- there IS no residualisation, the statistic is a plain
       corr(m_hat, Y - D); (ii) a units/scale mismatch between f^D and Y --
       ruled out by recomputing everything in sigma-hat units; (iii) a
       lag/index bug in arm D -- ruled out by D's correlation structure.

  Q.2  Is arm D's OOS R^2 = -0.41 real, or is it an artefact of D_ret being
       (a constant bias) x sigma_hat?  Regressing D on [1, sigma] answers it.

  Q.3  Section P's own decomposition table (P.2.1) mixes sampling draws:
       s_loc and s_disp are saved from draw "a" ONLY (p8_gate_run.py line ~457,
       `if tag == "a"`), while s_dir and s_shape are two-draw means, so the
       s_dir = s_loc + s_disp + s_shape identity does NOT hold for the arrays P
       decomposed.  Redone consistently on draw a, where it holds exactly.

  Q.4  The plug-in CRPS sensitivity that section L.1.5 made a STANDING
       requirement on any quote of the skill_d4 headline, and which section P
       does not carry for run 4.

  Q.5  The mechanism of rho(s_mag, Y_logrv) = -0.190, which section P defers to
       a future work item.  It is answerable from the committed npz in one line.

  Q.6  Nonlinear / rank channels, which section P.3.3 item 4 flags as an
       un-probed scope limit, and a suppression bound on how much a REPAIRED
       arm D could move the DIR answer.

Run:  python p8_verify_section_Q.py
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from scipy import stats

OUT = pathlib.Path(__file__).resolve().parent / "results"
FAILURES: list[str] = []


def chk(name, got, want, tol=5e-4):
    ok = abs(float(got) - float(want)) <= tol
    print(f"  [{'ok ' if ok else 'FAIL'}] {name:52s} got {float(got):.6g} want {float(want):.6g}")
    if not ok:
        FAILURES.append(name)


def corr(x, y):
    return float(np.corrcoef(np.asarray(x, float), np.asarray(y, float))[0, 1])


def resid(y, X=None):
    y = np.asarray(y, float)
    cols = [np.ones(len(y))]
    if X is not None and np.size(X):
        cols.append(np.asarray(X, float).reshape(len(y), -1))
    Xf = np.column_stack(cols)
    return y - Xf @ np.linalg.lstsq(Xf, y, rcond=None)[0]


def nw(y, X, lag=2):
    """OLS + Newey-West HAC; t on the LAST regressor, and its Frisch-Waugh partial rho."""
    y = np.asarray(y, float)
    Xf = np.column_stack([np.ones(len(y)), np.asarray(X, float).reshape(len(y), -1)])
    b = np.linalg.lstsq(Xf, y, rcond=None)[0]
    u = y - Xf @ b
    XtXi = np.linalg.pinv(Xf.T @ Xf)
    S = (Xf * u[:, None]).T @ (Xf * u[:, None])
    for L in range(1, lag + 1):
        G = (Xf[L:] * u[L:, None]).T @ (Xf[:-L] * u[:-L, None])
        S += (1 - L / (lag + 1)) * (G + G.T)
    V = XtXi @ S @ XtXi
    k = Xf.shape[1] - 1
    Z = Xf[:, :-1]
    ry = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    rx = Xf[:, -1] - Z @ np.linalg.lstsq(Z, Xf[:, -1], rcond=None)[0]
    return float(b[k] / np.sqrt(V[k, k])), float(np.corrcoef(ry, rx)[0, 1])


def mbb_ci(fn, n, block=24, B=2000, seed=11):
    """Moving-block bootstrap percentile CI of fn(idx)."""
    L = int(min(block, n))
    starts = np.arange(0, n - L + 1)
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    d = np.empty(B)
    for i in range(B):
        ch = rng.choice(starts, size=nb, replace=True)
        d[i] = fn(np.concatenate([np.arange(s, s + L) for s in ch])[:n])
    return float(np.quantile(d, .025)), float(np.quantile(d, .975)), float(d.std())


# ----------------------------------------------------------------- load
sig = dict(np.load(OUT / "dev_signals.npz"))
dc = json.load(open(OUT / "dir_clarify.json"))
gd = json.load(open(OUT / "gate_dev.json"))
gv = json.load(open(OUT / "gate_v2.json"))

Y = sig["Y_ret"].astype(float)
Dr = sig["D_ret"].astype(float)
Yl = sig["Y_logrv"].astype(float)
Dl = sig["D_lrv"].astype(float)
m = sig["mu_mean"].astype(float)
z = sig["z_t"].astype(float)
a = sig["a_t"].astype(float)
sg = sig["sigma"].astype(float)
n = Y.size
e = Y - Dr
A6 = np.column_stack([z, a, a * z])
sda, sdb = sig["s_dir_a"].astype(float), sig["s_dir_b"].astype(float)
sd2 = 0.5 * (sda + sdb)
ssa, ssb = sig["s_shape_a"].astype(float), sig["s_shape_b"].astype(float)
ss2 = 0.5 * (ssa + ssb)
sl, sdp = sig["s_loc"].astype(float), sig["s_disp"].astype(float)
sm2 = 0.5 * (sig["s_mag_a"].astype(float) + sig["s_mag_b"].astype(float))

print("=" * 78)
print("Q.1  MEASUREMENT 1 -- is the negative number a construction artefact?")
print("=" * 78)
m1 = dc["measurement_1_rho_mhat_y"]
chk("rho(m_hat, Y) reproduces from the npz", corr(m, Y), m1["rho_raw"], 1e-9)
chk("rho(m_hat, Y-f^D) reproduces from the npz", corr(m, e), m1["rho_vs_D_residual"], 1e-9)

sY, sD, sE = Y.std(), Dr.std(), e.std()
t_truth = corr(m, Y) * sY / sE
t_agree = -corr(m, Dr) * sD / sE
print(f"\n  exact decomposition   rho(m,Y-D) = rho(m,Y)*sdY/sdE - rho(m,D)*sdD/sdE")
print(f"    truth term      {t_truth:+.6f}")
print(f"    agreement term  {t_agree:+.6f}   [rho(m_hat, f^D) = {corr(m, Dr):+.6f}]")
chk("decomposition closes exactly", t_truth + t_agree, corr(m, e), 1e-12)
print(f"    |agreement| / (|truth|+|agreement|) = {abs(t_agree)/(abs(t_truth)+abs(t_agree))*100:.2f}%"
      f"   <- section P's '96.0 %'")
print(f"    |agreement| / |statistic|           = {abs(t_agree)/abs(t_truth+t_agree)*100:.2f}%"
      f"   <- the statistic itself is SMALLER than the agreement term,")
print(f"       because the truth term has the OPPOSITE sign to it.")
chk("P's 96.0 % is |agree|/(|truth|+|agree|)",
    abs(t_agree) / (abs(t_truth) + abs(t_agree)), 0.9596, 1e-3)

print("\n  three ways the negative sign could have been spurious, each tested:")
print("   (i)   residualisation over-fitting: there IS no residualisation.  The statistic is")
print(f"         np.corrcoef(m_hat, Y - D_ret); f^D enters at a FORCED coefficient of 1,")
print(f"         zero degrees of freedom are fitted, so 3,000 events cannot over-fit it.")
print(f"   (ii)  units mismatch between f^D and Y -- recomputed in sigma-hat units:")
ys, ds = Y / sg, Dr / sg
print(f"         sd(Y/sig)={ys.std():.4f}  sd(D/sig)={ds.std():.4f}  ratio={ds.std()/ys.std():.4f}"
      f"  (raw-unit ratio {sD/sY:.4f})")
print(f"         corr(D/sig, Y/sig) = {corr(ds, ys):+.5f}   R2 in sigma units ="
      f" {1 - ((ys-ds)**2).mean()/ys.var():+.5f}")
print(f"   (iii) a lag/index bug in arm D (e.g. predicting the CURRENT block):")
print(f"         corr(f^D, z_t) = {corr(Dr, z):+.5f}  -- a one-block look-back bug would put this")
print(f"         near 1, not near 0.  corr(f^D, a_t) = {corr(Dr, a):+.5f}.")
print("\n  => the sign is real arithmetic on a broken baseline, not an estimation artefact.")
print(f"     A REAL negative directional effect would need rho(m_hat, Y) < 0; it is"
      f" {corr(m, Y):+.5f}.")

print("\n" + "=" * 78)
print("Q.2  ARM D -- is R^2 = -0.41 real, and is it localised to the return head?")
print("=" * 78)
chk("arm D return-head OOS R2", 1 - ((Y - Dr) ** 2).mean() / Y.var(), -0.405926, 1e-5)
chk("sd(f^D)/sd(Y)", sD / sY, 0.633360, 1e-5)
chk("rho(f^D, Y)", corr(Dr, Y), -0.003160, 1e-5)
chk("optimal shrinkage Cov(f^D,Y)/Var(f^D)", np.cov(Dr, Y)[0, 1] / Dr.var(), -0.004991, 1e-5)
chk("rho(Y-f^D, f^D)  (0 iff efficient)", corr(e, Dr), -0.536971, 1e-5)
chk("arm D log-RV-head OOS R2", 1 - ((Yl - Dl) ** 2).mean() / Yl.var(), 0.285056, 1e-5)
chk("arm D log-RV-head rho", corr(Dl, Yl), 0.594492, 1e-5)

print("\n  ALTERNATIVE: is D_ret merely (a constant bias) x sigma_hat?  If so the negative R2")
print("  would be a scaling artefact, not over-fitting.  It is not:")
print(f"    mean(f^D/sig) = {(Dr/sg).mean():+.5f}   sd(f^D/sig) = {(Dr/sg).std():.5f}"
      f"   |mean|/sd = {abs((Dr/sg).mean())/(Dr/sg).std():.4f}")
r2_sig = 1 - resid(Dr, sg[:, None]).var() / Dr.var()
chk("R2 of f^D on [1, sigma_hat]  (~0 => not a scaling artefact)", r2_sig, 0.0008, 5e-4)

print("\n  CORROBORATION section P does not use: the GENERATOR's own location head, same F_t,")
print("  same backbone, same budget, is properly shrunk where arm D's is not --")
print(f"    sd(m_hat)/sd(Y) = {m.std()/sY:.4f}      sd(f^D)/sd(Y) = {sD/sY:.4f}"
      f"   ({sD/m.std():.2f}x)")
print(f"    R2 of m_hat as a forecast = {1-((Y-m)**2).mean()/Y.var():+.5f}"
      f"    R2 of f^D = {1-((Y-Dr)**2).mean()/Y.var():+.5f}")
print("    => not 'the target is unforecastable so every arm looks bad'.  The flow's reference")
print("       measure anchors S's location; arm D's free quantile head has no such anchor.")

print("\n" + "=" * 78)
print("Q.3  P.1.4 / P.1.5 / P.2 -- the tables, and the mixed-draw decomposition")
print("=" * 78)
for nm, s in (("m_hat", m), ("s_minus", sig["s_minus"]), ("s_loc", sl),
              ("s_dir(2-draw)", sd2), ("s_shape(2-draw)", ss2)):
    t1, r1 = nw(e, np.column_stack([A6, np.asarray(s, float)]))
    t2, r2 = nw(Y, np.column_stack([Dr, A6, np.asarray(s, float)]))
    print(f"    {nm:16s} P1 as designed t={t1:+7.3f} rho={r1:+.4f}"
          f" | with f^D free t={t2:+7.3f} rho={r2:+.4f}")
chk("m_hat P1 as designed (A6 controls)", nw(e, np.column_stack([A6, m]))[1], -0.07091, 1e-4)
chk("m_hat P1 with f^D free", nw(Y, np.column_stack([Dr, A6, m]))[1], 0.00573, 1e-4)

print("\n  CONTROL_ONLY z_t decomposition:")
chk("rho(e, z_t)", corr(e, z), 0.07029, 1e-4)
chk("  its truth leg  rho(Y,z)*sdY/sdE", corr(Y, z) * sY / sE, 0.02096, 1e-4)
chk("  its f^D leg   -rho(D,z)*sdD/sdE", -corr(Dr, z) * sD / sE, 0.04933, 1e-4)
chk("  f^D leg's share of the statistic", abs(corr(Dr, z) * sD / sE) / abs(corr(e, z)), 0.7018, 1e-3)
chk("rho(Y, z_t)   (the real momentum)", corr(Y, z), 0.02485, 1e-4)
chk("rho(Y, a_t*z_t)", corr(Y, a * z), 0.03686, 1e-4)

print("\n  measurement 3 (two-draw, as reported):")
r_full = resid(sd2, A6)
chk("residual sd on [1,z,a,a*z]", r_full.std(), 0.472537, 1e-5)
chk("ratio to sd(s_loc)", r_full.std() / sl.std(), 3.45121, 1e-4)
chk("s_disp lies exactly in span[z, a*z]", resid(sdp, A6).std(), 0.0, 1e-6)

print("\n  *** CORRECTION TO P.2.1: the component table mixes sampling draws. ***")
print(f"    max|s_loc+s_disp+s_shape_a - s_dir_a| = {np.abs(sl+sdp+ssa-sda).max():.2e}  (exact)")
print(f"    max|s_loc+s_disp+s_shape_b - s_dir_b| = {np.abs(sl+sdp+ssb-sdb).max():.2e}  (NOT exact)")
print(f"    max|s_loc+s_disp+s_shape_2 - s_dir_2| = {np.abs(sl+sdp+ss2-sd2).max():.2e}  (NOT exact)")
print("    -- s_loc/s_disp are written only under `if tag == \"a\"`.  P's shares (0.946 + 0.082")
print("       = 1.028) therefore do not come from a consistent decomposition.  Redone on draw a,")
print("       where the identity is exact:")
rA, rl, rp, rs = resid(sda, A6), resid(sl, A6), resid(sdp, A6), resid(ssa, A6)
chk("  draw-a residuals are exactly additive", np.abs(rA - (rl + rp + rs)).max(), 0.0, 1e-5)
sh_s, sh_l = rs.var() / rA.var(), rl.var() / rA.var()
sh_x = 2 * np.cov(rs, rl)[0, 1] / rA.var()
print(f"    variance shares: s_shape {sh_s:.4f}  s_loc {sh_l:.4f}  cross {sh_x:.4f}"
      f"  sum {sh_s+sh_l+sh_x:.4f}")
chk("  draw-a shares sum to 1 (exact decomposition)", sh_s + sh_l + sh_x, 1.0, 1e-4)
chk("  s_shape still carries the residual (draw a)", sh_s, 0.899, 2e-3)
print("    => P's CONCLUSION is unchanged and the consistent version is cleaner: what survives")
print("       the A6 control set is s_shape, not a_t*z_t leakage.")

half = resid(0.5 * (sda - sdb), A6)
chk("signal share of the surviving residual (P: 81 %)", 1 - half.var() / r_full.var(), 0.814, 3e-3)

sn = float((sda - sdb).std() / np.sqrt(2))
for nmc, X in (("[z]", z[:, None]), ("[z,a,a*z]", A6)):
    ss_ = np.sqrt(max(resid(sd2, X).var() - sn ** 2 / 2, 0.0))
    lam = ss_ / np.hypot(ss_, sn)
    print(f"    V2c on {nmc:10s}: sigma_signal={ss_:.6f}  lambda={lam:.6f}"
          f"  N*={int(np.ceil(256*(sn/(ss_/(0.868/np.sqrt(1-0.868**2))))**2))}")
chk("V2c lambda on the A6 control set", np.sqrt(max(resid(sd2, A6).var() - sn**2/2, 0))
    / np.hypot(np.sqrt(max(resid(sd2, A6).var() - sn**2/2, 0)), sn), 0.8214, 1e-4)

print("\n" + "=" * 78)
print("Q.4  BASELINE-FREE DIR (P.3.1) + the plug-in sensitivity section P omits")
print("=" * 78)
for nm, s in (("s_dir", sd2), ("s_shape", ss2), ("s_loc", sl), ("s_minus", sig["s_minus"]),
              ("s_static", sig["s_static"]), ("m_hat", m), ("s_disp", sdp)):
    s = np.asarray(s, float)
    lo, hi, _ = mbb_ci(lambda i, s=s: float(np.corrcoef(s[i], Y[i])[0, 1]), n, seed=7)
    rs_, ry_ = resid(s, A6), resid(Y, A6)
    lo2, hi2, _ = mbb_ci(lambda i: float(np.corrcoef(rs_[i], ry_[i])[0, 1]), n, seed=8)
    print(f"    rho({nm:8s},Y) = {corr(s,Y):+.4f} [{lo:+.4f},{hi:+.4f}]"
          f"  | A6-partial {corr(rs_,ry_):+.4f} [{lo2:+.4f},{hi2:+.4f}]")
chk("baseline-free rho(s_dir, Y)", corr(sd2, Y), 0.00174, 1e-4)
chk("baseline-free A6-partial rho(s_dir, Y)", corr(resid(sd2, A6), resid(Y, A6)), -0.01196, 1e-4)
chk("baseline-free rho(m_hat, Y)", corr(m, Y), 0.00380, 1e-4)

print("\n  section L.1.5 made the PLUG-IN CRPS sensitivity a standing condition on any quote of")
print("  the skill_d4 headline.  Section P.4.1 quotes +0.852 % without it.  For run 4:")


def _sk(num, den):
    return 1 - np.mean(num) / np.mean(den)


def _sk_ci(num, den, block=24, B=4000, seed=3):
    d = np.asarray(num, float) - np.asarray(den, float)
    L, dm = block, np.asarray(den, float)
    starts = np.arange(0, n - L + 1)
    nb = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for i in range(B):
        ch = rng.choice(starts, size=nb, replace=True)
        idx = np.concatenate([np.arange(s, s + L) for s in ch])[:n]
        out[i] = -d[idx].mean() / dm[idx].mean()
    return float(np.quantile(out, .025)), float(np.quantile(out, .975)), float((out <= 0).mean())


for nm, num, den in (("fair   model vs R3", sig["crps_model"], sig["crps_ref_shape"]),
                     ("PLUGIN model vs R3", sig["crps_model_plugin"], sig["crps_ref_shape"]),
                     ("PLUGIN model vs R1", sig["crps_model_plugin"], sig["crps_ref_gauss"])):
    lo, hi, p = _sk_ci(num, den)
    print(f"    {nm}: {_sk(num,den)*100:+.4f} %  CI [{lo*100:+.3f},{hi*100:+.3f}]  p_le_zero={p:.4f}")
chk("fair primary skill_d4 (P: +0.852 %)", _sk(sig["crps_model"], sig["crps_ref_shape"]), 0.008515, 1e-5)
chk("PLUG-IN primary skill_d4 -- would NOT pass",
    _sk(sig["crps_model_plugin"], sig["crps_ref_shape"]), 0.004586, 1e-5)
chk("corrected scale channel (P: +0.723 %)",
    _sk(sig["crps_ref_shape_locscale"], sig["crps_ref_shape_loc"]), 0.007230, 1e-5)
chk("corrected shape channel (P: +0.703 %)",
    _sk(sig["crps_model"], sig["crps_ref_shape_locscale"]), 0.007029, 1e-5)
chk("location channel (P: -0.577 %)",
    _sk(sig["crps_ref_shape_loc"], sig["crps_ref_shape"]), -0.005775, 1e-5)

print("\n" + "=" * 78)
print("Q.5  MAG -- P.4.2's artefact, and the MECHANISM of rho(s_mag, Y_logrv) = -0.190")
print("=" * 78)
el = Yl - Dl
chk("rho(s_mag, Y_logrv - f^D_lrv)  [P1 as designed]", corr(sm2, el), 0.04704, 1e-4)
chk("rho(s_mag, Y_logrv)  baseline-free", corr(sm2, Yl), -0.18999, 1e-4)
chk("partial rho with f^D_lrv free [A10 form]", nw(Yl, np.column_stack([Dl, sm2]))[1], -0.03926, 1e-4)
chk("gate_dev MAG:S_vs_D t", gd["dev_p1_diagnostic"]["MAG:S_vs_D"]["t"], 2.8108, 1e-3)

ls = np.log(sg)
print("\n  section P defers the -0.190 anomaly to a work item ('CPU, hours').  It is answerable")
print("  from the committed npz right now, and the answer is a functional property, not a bug:")
print(f"    rho(s_mag, log sigma_hat) = {corr(sm2, ls):+.5f}")
print(f"    rho(Y_logrv, log sigma_hat) = {corr(Yl, ls):+.5f}")
print(f"    product of the two          = {corr(sm2, ls)*corr(Yl, ls):+.5f}"
      f"   (observed marginal {corr(sm2, Yl):+.5f})")
pr = corr(resid(sm2, ls[:, None]), resid(Yl, ls[:, None]))
chk("PARTIAL rho(s_mag, Y_logrv | log sigma) -- POSITIVE, the right sign", pr, 0.0751, 3e-3)
print(f"    rho(s_mag, a_t) = {corr(sm2, a):+.5f}  -- s_mag is close to a monotone map of the")
print(f"      dispersion ratio: it is LARGE when the conditional law is narrow against the pooled")
print(f"      trailing law, i.e. when current volatility is low, and low volatility predicts low")
print(f"      future realised volatility.  The 'wrong sign' is entirely sigma-hat-mediated.")

print("\n" + "=" * 78)
print("Q.6  Two checks section P leaves as scope limits")
print("=" * 78)
print("  (a) P.3.3 item 4 flags LINEARITY as an un-probed scope limit.  Probed:")
worst = 0.0
for nm, s in (("s_dir", sd2), ("s_shape", ss2), ("s_loc", sl), ("s_minus", sig["s_minus"]),
              ("s_static", sig["s_static"]), ("m_hat", m)):
    s = np.asarray(s, float)
    sp = stats.spearmanr(s, Y)
    kt = stats.kendalltau(s, Y)
    sa = float(np.mean(np.sign(s - np.median(s)) == np.sign(Y)))
    worst = max(worst, abs(sp.statistic))
    print(f"    {nm:9s} pearson {corr(s,Y):+.4f}  spearman {sp.statistic:+.4f} (p={sp.pvalue:.3f})"
          f"  kendall {kt.statistic:+.4f}  sign-agree {sa:.4f}")
chk("largest |Spearman| over the ladder (all null)", worst, 0.031, 3e-3)

print("\n  (b) could a REPAIRED arm D move the DIR answer?  Suppression bound on")
print("      partial rho(s_dir, Y | f^D) = [r_sY - r_sD*r_DY] / sqrt((1-r_sD^2)(1-r_DY^2)):")
r_sY = corr(sd2, Y)
for r_DY in (0.03, 0.05, 0.10):
    for r_sD in (0.14, 0.30):
        pr_ = (r_sY - r_sD * r_DY) / np.sqrt((1 - r_sD ** 2) * (1 - r_DY ** 2))
        print(f"      if a fixed arm D had rho(f^D,Y)={r_DY:.2f} and rho(s,f^D)={r_sD:.2f}"
              f"  ->  {pr_:+.5f}")
print("      Even at an implausible rho(f^D,Y)=0.10 the partial stays inside the +-0.05 CI and")
print("      has the WRONG SIGN for H1.  Section P's 'fixing arm D cannot rescue DIR' is")
print("      quantitatively correct, not merely asserted.")

print("\n" + "=" * 78)
print("Q.7  Gate flags that gate any verdict, straight from the JSONs")
print("=" * 78)
print(f"  gate_dev.pass = {gd['pass']}   fidelity.pass = {gd['fidelity']['pass']}"
      f"  (lags inside CI: {gd['fidelity']['acf_lags_inside_ci']} full-dev,"
      f" {gd['fidelity']['acf_lags_inside_ci_eval_window']} eval-window;"
      f" legs_agree={gd['fidelity']['acf_legs_agree']})")
print(f"  calibration.pass = {gd['calibration']['pass']}   skill_d4.pass = {gd['skill_d4']['pass']}"
      f"   directional_component_significant = {gd['skill_d4']['directional_component_significant']}")
print(f"  v2c_real_s_dir.pass = {gd['v2c_real_s_dir']['pass']}"
      f"   s_shape {gd['v2c_real_s_shape']['pass']}   s_mag {gd['v2c_real_s_mag']['pass']}")
vv = gv.get("verdict", {})
print("  gate_v2 verdict flags: " + ", ".join(
    f"{k}={v if not isinstance(v, dict) else v.get('pass')}" for k, v in vv.items()))
print(f"  frozen (bins, sigma) = ({gd['_config']['bins']}, {gd['_config']['sigma_smooth']})"
      f"   <- first SMOOTHED pair in the project's history")
print(f"  dev_p1_diagnostic n_controls on DIR rows ="
      f" {gd['dev_p1_diagnostic']['DIR:S_vs_D']['n_controls']}"
      f"   <- STILL the A5 [z_t]-only control; section N's A6 decision is NOT yet in the pipeline")

print("\n" + "=" * 78)
print("ALL CHECKS PASS" if not FAILURES else f"FAILURES: {FAILURES}")
print("=" * 78)
raise SystemExit(1 if FAILURES else 0)
