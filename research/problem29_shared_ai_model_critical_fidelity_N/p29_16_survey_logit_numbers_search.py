"""p29_16: can the survey's three unrecorded logit results be reproduced by ONE of my three logit families (MF, A, B; see p29_05)?
Survey targets (papers/market_dynamics_survey_area12.md, section 1.2): rho_c(N=5)=0.701 -> rho_c(N=40)=0.757 (increasing);
rho_c(N=20)=0.948 -> rho_c(N=40)=0.915 (decreasing); rho_c(N=3)=0.954 -> rho_c(N=40)=0.901 (decreasing).
Random search over (pH, pL, c) with (D),(P) required for all N in {2,3,5,10,20,40}, then Nelder-Mead polish of the best candidates.
A close match would suggest (not prove) that the survey used the same family; failure to match proves nothing (other parametrisations exist)."""
from p29_common import *
from p29_rc import *
import numpy as np
from scipy.optimize import minimize

start("p29_16")
rng = np.random.default_rng(1616)
NCHK = [2, 3, 5, 10, 20, 40]


def fam(name, pH, pL, c):
    eH, eL = np.exp(-pH), np.exp(-pL)
    KH, KL = pH * eH, pL * eL

    def arr(N):
        n = N - 1
        m = np.arange(n + 1)
        if name == "MF":
            den = c + (m / n) * eH + (1 - m / n) * eL
            return KH / den, KL / den
        if name == "A":
            base = c + (m * eH + (n - m) * eL) / N
            return KH / (base + eH / N), KL / (base + eL / N)
        base = c + m * eH + (n - m) * eL
        return KH / (base + eH), KL / (base + eL)
    return arr


def valid(arr):
    for N in NCHK:
        H, L = arr(N)
        if not (np.all(L > H) and H[-1] > L[0]):
            return False
    return True


targets = {"T1 (5->40 up)": (5, 40, 0.701, 0.757), "T2 (20->40 down)": (20, 40, 0.948, 0.915), "T3 (3->40 down)": (3, 40, 0.954, 0.901)}
res = {}
for name in ("MF", "A", "B"):
    cand = []
    nvalid = 0
    for it in range(1400):
        pH = float(np.exp(rng.uniform(np.log(1.05), np.log(6.0))))
        pL = float(np.exp(rng.uniform(np.log(0.3), np.log(1.4))))
        c = float(np.exp(rng.uniform(np.log(0.003), np.log(4.0))))
        if pH <= pL:
            continue
        arr = fam(name, pH, pL, c)
        if not valid(arr):
            continue
        nvalid += 1
        r = {N: rho_c_first(*arr(N), ngrid=260) for N in (3, 5, 20, 40)}
        cand.append((pH, pL, c, r))
    out_f = {"n_valid": nvalid}
    for tname, (N1, N2, v1, v2) in targets.items():
        best = None
        for (pH, pL, c, r) in cand:
            if np.isfinite(r[N1]) and np.isfinite(r[N2]):
                e = (r[N1] - v1)**2 + (r[N2] - v2)**2
                if best is None or e < best[0]:
                    best = (e, pH, pL, c, r[N1], r[N2])
        if best is None:
            out_f[tname] = None
            continue
        # polish
        def obj(x):
            pH, pL, c = np.exp(x)
            if pH <= pL:
                return 1.0
            arr = fam(name, pH, pL, c)
            if not valid(arr):
                return 1.0
            a, b = rho_c_first(*arr(N1), ngrid=260), rho_c_first(*arr(N2), ngrid=260)
            if not (np.isfinite(a) and np.isfinite(b)):
                return 1.0
            return (a - v1)**2 + (b - v2)**2
        x0 = np.log([best[1], best[2], best[3]])
        sol = minimize(obj, x0, method="Nelder-Mead", options={"maxfev": 90, "xatol": 1e-3, "fatol": 1e-9})
        pH, pL, c = np.exp(sol.x)
        arr = fam(name, pH, pL, c)
        ok = valid(arr)
        a, b = (rho_c_first(*arr(N1), ngrid=260), rho_c_first(*arr(N2), ngrid=260)) if ok else (float("nan"), float("nan"))
        out_f[tname] = {"random_best_err": float(np.sqrt(best[0])), "polished": {"pH": float(pH), "pL": float(pL), "c": float(c), "rho_c_N1": float(a), "rho_c_N2": float(b),
                                                                             "rms_err": float(np.sqrt(((a - v1)**2 + (b - v2)**2) / 2)) if ok else None}}
        print(f"{name} {tname}: valid sets {nvalid}; polished (pH,pL,c)=({pH:.3f},{pL:.3f},{c:.4f}) -> ({a:.4f}, {b:.4f}) vs target ({v1}, {v2})", flush=True)
    res[name] = out_f
save_json(res, os.path.join(RES, "16_survey_logit_numbers_search.json"))
