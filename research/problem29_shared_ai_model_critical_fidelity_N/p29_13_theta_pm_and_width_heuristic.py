"""p29_13: how the separatrix theta_-(N,rho), the collusive level theta_+(N,rho) and a heuristic selection width move with N.
theta_pm from the CLOSED FORM (quadratic in z, claim C3) and checked against brute-force roots of the drift (delta_mix on a fine grid).
Heuristic width (NOT a theorem): w_N = sd(R_N | theta_-) / |Delta_N'(theta_-)|  (noise-to-slope ratio at the separatrix; the selection region has width ~ w_N / sqrt(b)).
Families: quadratic (C_H,C_L) = (0.3,0), (0,0.3); mean-field logit (pH,pL,c) = (1.6,1.0,0.05); additive class (control: theta_pm N-independent)."""
from p29_common import *
from p29_rc import *
import numpy as np
from scipy.stats import binom

start("p29_13")
out = {}
r = 1.5


def theta_pm_closed(piH, piL, rho):
    D0, a, b = abD(piH, piL, rho)
    t = 2 * rho - 1
    kappa = (t * D0 + a * rho + b * (1 - rho)) / (rho * (1 - rho))
    coef = [kappa, b - a - kappa, a]
    z = np.sort(np.roots(coef).real)
    return (z - (1 - rho)) / t


def drift_np(piH, piL, th, rho):
    D0, a, b = abD(piH, piL, rho)
    wH, wL = post_weights(th, rho)
    return D0 + wH * a - wL * b


def sd_R(piH, piL, theta, rho):
    N = len(piH)
    pH = theta * rho + (1 - theta) * (1 - rho)
    pL = 1 - pH
    k = np.arange(N + 1)
    RH = np.where(k >= 1, k * piH[np.clip(k - 1, 0, N - 1)] / pH, 0.0)
    RL = np.where(k <= N - 1, (N - k) * piL[np.clip(k, 0, N - 1)] / pL, 0.0)
    Rk = (RH - RL) / N
    pk = theta * binom.pmf(k, N, rho) + (1 - theta) * binom.pmf(k, N, 1 - rho)
    return float(np.sqrt(np.dot(pk, Rk**2) - np.dot(pk, Rk)**2))


fams = {
    "additive (Table 1, pairwise average)": (lambda x: r + r * x, lambda x: 2 + r * x),
    "quadratic (C_H,C_L)=(0.3,0)": (lambda x: r + r * x + 0.3 * x * x, lambda x: 2 + r * x),
    "quadratic (C_H,C_L)=(0,0.3)": (lambda x: r + r * x, lambda x: 2 + r * x + 0.3 * x * x),
    "mean-field logit (1.6,1.0,c=0.05)": (lambda x: 1.6 * np.exp(-1.6) / (0.05 + x * np.exp(-1.6) + (1 - x) * np.exp(-1.0)),
                                          lambda x: 1.0 * np.exp(-1.0) / (0.05 + x * np.exp(-1.6) + (1 - x) * np.exp(-1.0))),
}
rho = 0.85
for name, (fH, fL) in fams.items():
    rows = []
    for N in (2, 3, 6, 26, 101, 2001):
        piH, piL = mf_pair(fH, fL, N)
        F = F_of(piH, piL, rho)
        if F <= 0:
            rows.append({"N": N, "F": F, "note": "no collusive region at this rho"})
            continue
        tm, tp = theta_pm_closed(piH, piL, rho)
        # brute-force check: roots of the drift on a fine grid
        TH = np.linspace(0.0005, 0.9995, 4000)
        dv = np.array([drift_np(piH, piL, th, rho) for th in TH])
        idx = np.where(np.diff(np.sign(dv)) != 0)[0]
        # refine by linear interpolation
        roots = [TH[i] - dv[i] * (TH[i + 1] - TH[i]) / (dv[i + 1] - dv[i]) for i in idx]
        h = 1e-6
        slope = (drift_np(piH, piL, tm + h, rho) - drift_np(piH, piL, tm - h, rho)) / (2 * h)
        sd = sd_R(piH, piL, tm, rho)
        rows.append({"N": N, "theta_minus_closed": float(tm), "theta_plus_closed": float(tp), "grid_roots": [float(x) for x in roots],
                     "max_abs_diff": float(max(abs(np.array(roots) - np.array([tm, tp])))) if len(roots) == 2 else None,
                     "slope_at_theta_minus": slope, "sd_R_at_theta_minus": sd, "width_heuristic_sd_over_slope": sd / abs(slope)})
    out[name] = rows
    print(name, flush=True)
    for x in rows:
        if "theta_minus_closed" in x:
            print("   N=%5d theta_-=%.5f theta_+=%.5f (grid diff %.1e)  slope=%.4f sd=%.3f  sd/slope=%.3f" %
                  (x["N"], x["theta_minus_closed"], x["theta_plus_closed"], x["max_abs_diff"] if x["max_abs_diff"] is not None else float('nan'),
                   x["slope_at_theta_minus"], x["sd_R_at_theta_minus"], x["width_heuristic_sd_over_slope"]), flush=True)
        else:
            print("   N=%5d %s" % (x["N"], x.get("note")), flush=True)


# ---- explicit closed form for the quadratic family (claim B3 + eq. (3)) ----
#  F_N(rho) = (r-2) + dC (1-rho)^2 + rho(1-rho) dC/(N-1) + (2rho-1) (rho sqrt(r+C_H) - (1-rho) sqrt(r+C_L))^2,  z* = sqrt(r+C_H)/(sqrt(r+C_H)+sqrt(r+C_L))
from scipy.optimize import brentq
quad = {}
for (CH, CL) in ((0.3, 0.0), (0.0, 0.3), (0.6, 0.4), (0.4, 0.6), (0.5, 0.5)):
    fH = lambda x, CH=CH: r + r * x + CH * x * x
    fL = lambda x, CL=CL: 2 + r * x + CL * x * x
    dC = CH - CL
    sH, sL = np.sqrt(r + CH), np.sqrt(r + CL)
    zs = sH / (sH + sL)
    def Fq(rho, N):
        t = 2 * rho - 1
        return (r - 2) + dC * (1 - rho)**2 + rho * (1 - rho) * dC / (N - 1) + t * (rho * sH - (1 - rho) * sL)**2
    maxerr = 0.0
    rows = []
    for N in (2, 3, 6, 26):
        piH, piL = mf_pair(fH, fL, N)
        for rr in np.linspace(0.55, 0.98, 12):
            if 1 - rr <= zs <= rr:
                maxerr = max(maxerr, abs(Fq(rr, N) - F_of(piH, piL, float(rr))))
        # root of the explicit F on the branch where z* is in range
        rlo = max(zs, 1 - zs) + 1e-9
        try:
            rq = brentq(lambda x: Fq(x, N), rlo, 0.9999)
        except ValueError:
            rq = float("nan")
        rows.append({"N": N, "rho_c_explicit": rq, "rho_c_numeric": rho_c_first(piH, piL)})
    quad[f"(C_H,C_L)=({CH},{CL})"] = {"zstar": zs, "max_abs_err_F": maxerr, "rows": rows}
    print(f"quadratic ({CH},{CL}): z*={zs:.4f}  max|F_explicit - F_numeric| = {maxerr:.2e}  rho_c explicit vs numeric:",
          [(x['N'], round(x['rho_c_explicit'], 6), round(x['rho_c_numeric'], 6)) for x in rows], flush=True)
out["quadratic_explicit_F"] = quad

save_json(out, os.path.join(RES, "13_theta_pm_and_width_heuristic.json"))
