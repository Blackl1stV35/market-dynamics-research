"""p29_09  ADVERSARIAL ROUND 2 (new seeds; attacks the CLAIMS with random families and a from-scratch data-generating-process simulation).
 A. individual-seller Monte Carlo of the N-seller retraining data: is the IPW score unbiased for Delta_N, is Var(round average) = formula?
 B. K* prediction vs computed sign of rho_c(N) - rho_inf on random smooth (D)(P) families (cubic polynomials, random coefficients)
 C. opposed-convexity theorem (C5.2): random convex-H / concave-L pairs, pointwise monotonicity of Delta_N in N and monotone rho_c
 D. curvature-separation sufficient condition:  inf phi_H'' >= sup phi_L''  =>  rho_c(N) <= rho_inf for all N   (and the mirror)
 E. does the sign of rho_c(N+1)-rho_c(N) change with N within a family?  count (random cubic families)
"""
from p29_common import *
from p29_rc import *
import numpy as np
from scipy.stats import binom

start("p29_09")
rng = np.random.default_rng(9090)
out = {}

# ---------------- A: individual-seller simulation ----------------
def sim_check(N, rho, theta, piH, piL, rounds=400000, chunk=100000):
    n = N - 1
    pH = theta * rho + (1 - theta) * (1 - rho)
    pL = 1 - pH
    sumD = 0.0; sumD2 = 0.0; cnt = 0
    sumR = 0.0; sumR2 = 0.0
    for _ in range(rounds // chunk):
        mode = rng.random(chunk) < theta
        q = np.where(mode, rho, 1 - rho)
        S = rng.random((chunk, N)) < q[:, None]            # True = recommended H
        k = S.sum(axis=1)
        m = k[:, None] - S.astype(int)                    # rivals at H, per seller
        pay = np.where(S, piH[m], piL[m])
        D = pay * np.where(S, 1 / pH, -1 / pL)
        R = D.mean(axis=1)
        sumD += D.sum(); cnt += D.size
        sumR += R.sum(); sumR2 += (R**2).sum()
    meanD = sumD / cnt
    nR = rounds
    meanR = sumR / nR
    varR = sumR2 / nR - meanR**2
    return meanD, meanR, varR, nR

eH, eL = np.exp(-1.6), np.exp(-1.0)
def phi_a(K, x):
    return K / (0.05 + x * eH + (1 - x) * eL)
rowsA = []
for N, rho, theta in ((2, 0.85, 0.5), (5, 0.8, 0.3), (9, 0.9, 0.6)):
    piH, piL = mf_pair(lambda x: phi_a(1.6 * eH, x), lambda x: phi_a(1.0 * eL, x), N)
    D0, a, b = abD(piH, piL, rho)
    wH, wL = post_weights(theta, rho)
    delta = D0 + wH * a - wL * b
    meanD, meanR, varR, nR = sim_check(N, rho, theta, piH, piL)
    # exact variance from the k-table (independent of the simulation)
    pH = theta * rho + (1 - theta) * (1 - rho); pL = 1 - pH
    k = np.arange(N + 1)
    RH = np.where(k >= 1, k * piH[np.clip(k - 1, 0, N - 1)] / pH, 0.0)
    RL = np.where(k <= N - 1, (N - k) * piL[np.clip(k, 0, N - 1)] / pL, 0.0)
    Rk = (RH - RL) / N
    pk = theta * binom.pmf(k, N, rho) + (1 - theta) * binom.pmf(k, N, 1 - rho)
    varR_exact = float(np.dot(pk, Rk**2) - np.dot(pk, Rk)**2)
    se = (varR_exact / nR)**0.5
    rowsA.append({"N": N, "rho": rho, "theta": theta, "Delta_N": delta, "MC_mean_D": meanD, "z_mean": (meanD - delta) / se,
                  "Var_exact": varR_exact, "Var_MC": varR, "rel_var_err": varR / varR_exact - 1})
    print("A: N=%d rho=%.2f theta=%.2f  Delta_N=%.5f  MC mean D=%.5f (z=%.2f)  Var exact=%.4f MC=%.4f (rel %.3f)" %
          (N, rho, theta, delta, meanD, (meanD - delta) / se, varR_exact, varR, varR / varR_exact - 1), flush=True)
out["A_individual_seller_MC"] = rowsA

# ---------------- B/D/E: random cubic families ----------------
def Finf_curve(cH, cL, rhos):
    fH = lambda x: cH[0] + cH[1] * x + cH[2] * x**2 + cH[3] * x**3
    fL = lambda x: cL[0] + cL[1] * x + cL[2] * x**2 + cL[3] * x**3
    return fH, fL

def rho_inf_and_parts(fH, fL):
    def Fi(rho):
        D0 = fH(1 - rho) - fL(1 - rho); a = fH(rho) - fH(1 - rho); b = fL(rho) - fL(1 - rho)
        t = 2 * rho - 1
        end = max(D0, D0 + rho * a - (1 - rho) * b)
        if a > 0 and b > 0:
            sa, sb = np.sqrt(a), np.sqrt(b)
            if rho * sa >= (1 - rho) * sb and rho * sb >= (1 - rho) * sa:
                return max(end, D0 + (rho * sa - (1 - rho) * sb)**2 / t), sa / (sa + sb)
        return end, None
    grid = np.linspace(0.505, 0.9995, 1500)
    prev = None
    for g in grid:
        if Fi(g)[0] > 0:
            if prev is None:
                return None
            lo, hi = prev, g
            break
        prev = g
    else:
        return None
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if Fi(mid)[0] > 0:
            hi = mid
        else:
            lo = mid
    rinf = 0.5 * (lo + hi)
    Fp = (Fi(rinf + 1e-6)[0] - Fi(rinf - 1e-6)[0]) / 2e-6
    zs = Fi(rinf + 1e-9)[1]
    return rinf, Fp, zs

statB = {"families": 0, "usable": 0, "sign_agree": 0, "sign_disagree": 0, "rel_slope_err_median": None}
statD = {"sep_cond_true": 0, "sep_pred_holds": 0, "violations": 0}
statE = {"families": 0, "sign_changes_in_N": 0, "example": None}
rel_errs = []
for it in range(160):
    while True:
        cH = rng.normal(0, 0.6, 4); cL = rng.normal(0, 0.6, 4)
        cH[0] = rng.uniform(0.5, 2.5); cL[0] = cH[0] + rng.uniform(0.1, 1.0)
        fH, fL = Finf_curve(cH, cL, None)
        xs = np.linspace(0, 1, 1001)
        if np.all(fH(xs) < fL(xs)) and fH(1.0) > fL(0.0):
            break
    statB["families"] += 1
    ip = rho_inf_and_parts(fH, fL)
    if ip is None:
        continue
    rinf, Fp, zs = ip
    if zs is None or Fp <= 1e-3:
        continue
    statB["usable"] += 1
    t = 2 * rinf - 1
    th = (zs - (1 - rinf)) / t
    wH, wL = post_weights(th, rinf)
    d2H = lambda x: 2 * cH[2] + 6 * cH[3] * x
    d2L = lambda x: 2 * cL[2] + 6 * cL[3] * x
    Kst = rinf * (1 - rinf) * ((wH * d2H(rinf) + (1 - wH) * d2H(1 - rinf)) - (wL * d2L(rinf) + (1 - wL) * d2L(1 - rinf)))
    Nb = 300
    rc = rho_c_first(*mf_pair(fH, fL, Nb), ngrid=350)
    emp = (rc - rinf) * (Nb - 1)
    pred = -Kst / (2 * Fp)
    if abs(pred) > 1e-4:
        if np.sign(emp) == np.sign(pred):
            statB["sign_agree"] += 1
        else:
            statB["sign_disagree"] += 1
        rel_errs.append(abs(emp - pred) / abs(pred))
    # D: curvature separation
    xs2 = np.linspace(0, 1, 401)
    infH, supH = np.min(d2H(xs2)), np.max(d2H(xs2))
    infL, supL = np.min(d2L(xs2)), np.max(d2L(xs2))
    if infH >= supL:                      # H curvature dominates L curvature everywhere => rho_c(N) <= rho_inf for all N
        statD["sep_cond_true"] += 1
        Ns_ = (2, 3, 5, 9, 20, 60)
        ok = all(rho_c_first(*mf_pair(fH, fL, N), ngrid=350) <= rinf + 1e-9 for N in Ns_)
        statD["sep_pred_holds"] += int(ok); statD["violations"] += int(not ok)
    if supH <= infL:                      # mirror
        statD["sep_cond_true"] += 1
        Ns_ = (2, 3, 5, 9, 20, 60)
        ok = all(rho_c_first(*mf_pair(fH, fL, N), ngrid=350) >= rinf - 1e-9 for N in Ns_)
        statD["sep_pred_holds"] += int(ok); statD["violations"] += int(not ok)
    # E: sign changes of rho_c(N+1)-rho_c(N)
    seq = [rho_c_first(*mf_pair(fH, fL, N), ngrid=350) for N in (2, 3, 4, 5, 6, 8, 12, 20, 40)]
    d = np.diff(seq)
    if np.all(np.isfinite(d)):
        statE["families"] += 1
        sg = np.sign(d[np.abs(d) > 1e-10])
        if len(sg) > 1 and not np.all(sg == sg[0]):
            statE["sign_changes_in_N"] += 1
            if statE["example"] is None:
                statE["example"] = {"cH": cH.tolist(), "cL": cL.tolist(), "rho_c": seq}
statB["rel_slope_err_median"] = float(np.median(rel_errs)) if rel_errs else None
print("B: random cubic (D)(P) families:", statB, flush=True)
print("D: curvature-separation sufficient condition:", statD, flush=True)
print("E: within-family sign changes of rho_c(N+1)-rho_c(N) over N=2..40:", {k: v for k, v in statE.items() if k != 'example'}, flush=True)
if statE["example"]:
    print("   example:", [round(x, 5) for x in statE["example"]["rho_c"]], flush=True)
out["B_K_star_prediction"] = statB
out["D_curvature_separation"] = statD
out["E_sign_changes_within_family"] = statE

# ---------------- C: opposed convexity, random pairs ----------------
statC = {"pairs": 0, "pointwise_viol_HconvLconc": 0, "rho_c_nonmono_viol": 0, "checks": 0}
Ns = list(range(2, 13))
for it in range(120):
    # H convex: a + b x + sum of positive multiples of x^p (p>=2) and exp(k x);  L concave: a + b x + positive multiples of sqrt/ log1p / -x^p
    while True:
        aH = rng.uniform(0.3, 2.0); aL = aH + rng.uniform(0.2, 1.5)
        bH, bL = rng.uniform(0.2, 2.0, 2)
        cvx = rng.uniform(0.05, 1.5); ccv = rng.uniform(0.05, 1.5)
        pw = rng.uniform(2.0, 4.0)
        fH = lambda x, aH=aH, bH=bH, cvx=cvx, pw=pw: aH + bH * x + cvx * x**pw
        fL = lambda x, aL=aL, bL=bL, ccv=ccv: aL + bL * x + ccv * np.sqrt(x)
        xs = np.linspace(0, 1, 1001)
        if np.all(fH(xs) < fL(xs)) and fH(1.0) > fL(0.0):
            break
    statC["pairs"] += 1
    rcs = []
    for N in Ns:
        rcs.append(rho_c_first(*mf_pair(fH, fL, N), ngrid=350))
    if np.all(np.isfinite(rcs)) and not all(rcs[i] <= rcs[i + 1] + 1e-9 for i in range(len(rcs) - 1)):
        statC["rho_c_nonmono_viol"] += 1
    for th in (0.15, 0.5, 0.85):
        for rho in (0.6, 0.8, 0.95):
            vals = []
            for N in Ns:
                piH, piL = mf_pair(fH, fL, N)
                D0, a, b = abD(piH, piL, rho)
                wH, wL = post_weights(th, rho)
                vals.append(D0 + wH * a - wL * b)
            statC["checks"] += 1
            if not all(vals[i] >= vals[i + 1] - 1e-12 for i in range(len(vals) - 1)):
                statC["pointwise_viol_HconvLconc"] += 1
print("C: opposed convexity (H convex, L concave), random pairs:", statC, flush=True)
out["C_opposed_convexity_random"] = statC
save_json(out, os.path.join(RES, "09_adv2_attack.json"))
