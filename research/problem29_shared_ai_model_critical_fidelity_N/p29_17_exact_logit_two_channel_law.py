"""p29_17: two-channel first-order law for an EXACT N-seller family Pi_N(a;m) = Phi_a(m/(N-1), eps),  eps = 1/N  (explicit N-dependence besides the sampling of rivals):
   N (rho_c(N) - rho_inf)  ->  - [ K_curv/2 + K_expl ] / F_inf'(rho_inf),
   K_curv = rho(1-rho) [ E_{muH} phi_H'' - E_{muL} phi_L'' ],   K_expl = E_{muH} dPhi_H/d eps - E_{muL} dPhi_L/d eps    (all at eps = 0, at (theta*, rho_inf))
(derivation: B4/B6 plus the explicit epsilon term; here tested numerically).
Family A:  Phi_a = K_a/(c + (1-eps) y(x) + eps e_a),          y(x) = x e_H + (1-x) e_L      (limit eps=0: mean-field logit with outside weight c)
Family B:  Phi_a = K_a/(v eps + (1-eps) y(x) + eps e_a)       (fixed outside good v; limit eps=0: mean-field logit with c = 0)
Uses the (D),(P)-valid parameter sets of p29_05's grid (also required at N = 800)."""
from p29_common import *
from p29_rc import *
import numpy as np

start("p29_17")
out = {"A": [], "B": []}


def make(name, pH, pL, c):
    eH, eL = np.exp(-pH), np.exp(-pL)
    KH, KL = pH * eH, pL * eL
    c0 = c if name == "A" else 0.0
    y = lambda x: x * eH + (1 - x) * eL
    den0 = lambda x: c0 + y(x)
    phi = {"H": lambda x: KH / den0(x), "L": lambda x: KL / den0(x)}
    d2 = {"H": lambda x: 2 * KH * (eL - eH)**2 / den0(x)**3, "L": lambda x: 2 * KL * (eL - eH)**2 / den0(x)**3}
    if name == "A":
        de = {"H": lambda x: -KH * (eH - y(x)) / den0(x)**2, "L": lambda x: -KL * (eL - y(x)) / den0(x)**2}
    else:
        de = {"H": lambda x: -KH * (c - y(x) + eH) / den0(x)**2, "L": lambda x: -KL * (c - y(x) + eL) / den0(x)**2}

    def arr(N):
        n = N - 1
        m = np.arange(n + 1)
        if name == "A":
            base = c + (m * eH + (n - m) * eL) / N
            return KH / (base + eH / N), KL / (base + eL / N)
        base = c + m * eH + (n - m) * eL
        return KH / (base + eH), KL / (base + eL)
    return phi, d2, de, arr


def valid(arr, Ns):
    return all(np.all(arr(N)[1] > arr(N)[0]) and arr(N)[0][-1] > arr(N)[1][0] for N in Ns)


def Finf_fn(phi):
    def Finf(rho):
        D0 = phi["H"](1 - rho) - phi["L"](1 - rho)
        a = phi["H"](rho) - phi["H"](1 - rho)
        b = phi["L"](rho) - phi["L"](1 - rho)
        t = 2 * rho - 1
        end = max(D0, D0 + a - b)
        if a > 0 and b > 0:
            sa, sb = np.sqrt(a), np.sqrt(b)
            if rho * sa >= (1 - rho) * sb and rho * sb >= (1 - rho) * sa:
                return max(end, D0 + (rho * sa - (1 - rho) * sb)**2 / t), sa / (sa + sb)
        return end, None
    return Finf


for name in ("A", "B"):
    for pH in (1.3, 1.6, 2.0, 2.6, 3.4):
        for pL in (0.6, 0.8, 1.0, 1.2):
            for c in (0.02, 0.1, 0.3, 1.0):
                phi, d2, de, arr = make(name, pH, pL, c)
                if not valid(arr, [2, 3, 5, 10, 20, 50, 200, 800]):
                    continue
                Finf = Finf_fn(phi)
                grid = np.linspace(0.505, 0.9995, 2500)
                prev = None
                lo_ = hi_ = None
                for g in grid:
                    if Finf(g)[0] > 0:
                        lo_, hi_ = prev, g
                        break
                    prev = g
                if lo_ is None:
                    continue
                for _ in range(100):
                    mid = 0.5 * (lo_ + hi_)
                    if Finf(mid)[0] > 0:
                        hi_ = mid
                    else:
                        lo_ = mid
                rinf = 0.5 * (lo_ + hi_)
                Fp = (Finf(rinf + 1e-6)[0] - Finf(rinf - 1e-6)[0]) / 2e-6
                zs = Finf(rinf + 1e-9)[1]
                if zs is None or Fp <= 1e-3:
                    continue
                t = 2 * rinf - 1
                th = (zs - (1 - rinf)) / t
                wH, wL = post_weights(th, rinf)
                E = lambda w, f: w * f(rinf) + (1 - w) * f(1 - rinf)
                Kc = rinf * (1 - rinf) * (E(wH, d2["H"]) - E(wL, d2["L"]))
                Ke = E(wH, de["H"]) - E(wL, de["L"])
                pred = -(Kc / 2 + Ke) / Fp
                Nb = 800
                rc = rho_c_first(*arr(Nb), ngrid=900)
                emp = (rc - rinf) * Nb
                # curvature-only prediction (what B6 alone would say)
                pred_curv_only = -(Kc / 2) / Fp
                out[name].append({"pH": pH, "pL": pL, "c": c, "rho_inf": rinf, "K_curv": Kc, "K_expl": Ke, "pred_two_channel": pred,
                                  "pred_curvature_only": pred_curv_only, "empirical_N_times_diff": emp})
                print(f"{name} (pH,pL,c)=({pH},{pL},{c}) rho_inf={rinf:.4f} K_curv/2={Kc/2:+.4f} K_expl={Ke:+.4f} | predicted N(rho_c-rho_inf)={pred:+.4f} "
                      f"(curvature only {pred_curv_only:+.4f}) | computed at N=800: {emp:+.4f}", flush=True)
save_json(out, os.path.join(RES, "17_exact_logit_two_channel_law.json"))
