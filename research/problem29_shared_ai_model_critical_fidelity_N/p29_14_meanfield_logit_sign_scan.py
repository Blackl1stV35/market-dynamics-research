"""p29_14: mean-field logit  phi_a(x) = K_a/(c + x e_H + (1-x) e_L),  e_a = exp(-p_a), K_a = p_a e_a  (beta = 1 WLOG).
Scan (pH, pL, c): classify the LARGE-N direction (sign of rho_c(200) - rho_c(50)) and the sign of K* (curvature law B6) and of rho_c(N) - rho_inf for all N in a list,
and whether the sequence is monotone in N.  Purpose: is there a mean-field logit parameter set with a DEcreasing large-N direction (K* < 0)?"""
from p29_common import *
from p29_rc import *
import numpy as np

start("p29_14")
NS_ALL = [2, 3, 4, 6, 10, 20, 50, 200]
rows = []
cnt = {"valid": 0, "large_N_up": 0, "large_N_down": 0, "K_pos": 0, "K_neg": 0, "pred_agree": 0, "pred_disagree": 0, "all_below_inf": 0,
       "all_above_inf": 0, "monotone_in_N_all": 0, "sign_reversal_in_N": 0}
ex_down = None
for pH in (1.5, 2.0, 2.6, 3.4, 4.5, 6.0):
    for pL in (0.4, 0.6, 0.8, 1.0):
        for c in (0.001, 0.01, 0.05, 0.2, 1.0):
            eH, eL = np.exp(-pH), np.exp(-pL)
            KH, KL = pH * eH, pL * eL
            den = lambda x: c + x * eH + (1 - x) * eL
            fH = lambda x: KH / den(x)
            fL = lambda x: KL / den(x)
            xs = np.linspace(0, 1, 2001)
            if not (np.all(fH(xs) < fL(xs)) and fH(1.0) > fL(0.0)):
                continue
            cnt["valid"] += 1
            seq = [rho_c_first(*mf_pair(fH, fL, N), ngrid=500) for N in NS_ALL]
            if not np.all(np.isfinite(seq)):
                continue
            # rho_inf from a very large N
            rinf = rho_c_first(*mf_pair(fH, fL, 6001), ngrid=700)
            # K* by the curvature law at (theta*, rho_inf)
            def parts(rho):
                D0 = fH(1 - rho) - fL(1 - rho); a = fH(rho) - fH(1 - rho); b = fL(rho) - fL(1 - rho)
                return D0, a, b
            D0, a, b = parts(rinf + 1e-9)
            t = 2 * (rinf + 1e-9) - 1
            zs = np.sqrt(a) / (np.sqrt(a) + np.sqrt(b))
            th = (zs - (1 - rinf)) / t
            wH, wL = post_weights(th, rinf)
            d2 = lambda K, x: 2 * K * (eL - eH)**2 / den(x)**3
            Kst = rinf * (1 - rinf) * ((wH * d2(KH, rinf) + (1 - wH) * d2(KH, 1 - rinf)) - (wL * d2(KL, rinf) + (1 - wL) * d2(KL, 1 - rinf)))
            d = np.diff(seq)
            large_up = seq[-1] > seq[-2]
            cnt["large_N_up"] += int(large_up); cnt["large_N_down"] += int(not large_up)
            cnt["K_pos"] += int(Kst > 0); cnt["K_neg"] += int(Kst < 0)
            agree = (Kst > 0) == large_up
            cnt["pred_agree"] += int(agree); cnt["pred_disagree"] += int(not agree)
            cnt["all_below_inf"] += int(all(x < rinf + 1e-9 for x in seq))
            cnt["all_above_inf"] += int(all(x > rinf - 1e-9 for x in seq))
            mono = bool(np.all(d > 0) or np.all(d < 0))
            cnt["monotone_in_N_all"] += int(mono)
            cnt["sign_reversal_in_N"] += int(not mono)
            rows.append({"pH": pH, "pL": pL, "c": c, "rho_c": [float(x) for x in seq], "rho_inf": float(rinf), "K_star": float(Kst), "large_N_up": bool(large_up)})
            if not large_up and ex_down is None:
                ex_down = rows[-1]
print(cnt, flush=True)
print("example with DEcreasing large-N direction:", ex_down, flush=True)
save_json({"counts": cnt, "example_down": ex_down, "rows": rows}, os.path.join(RES, "14_meanfield_logit_sign_scan.json"))
