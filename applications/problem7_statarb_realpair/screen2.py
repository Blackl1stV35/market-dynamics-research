"""
Screen, pass 2 -- three CORRECTIONS to pass 1, each recorded in place in the
pre-registration (section 3.4), all made on screening data only, with no held-out
quantity in existence.

C1  kappa_eff by Bartlett LRV at bandwidth 168 h is BANDWIDTH-CAPPED, not measured:
    every one of the 244 pairs that passed pass-1's G1..G5 reported a half-life of
    51-57 h, i.e. 2/168 h in kappa units, while their observed band-crossing counts
    were 10x below what an OU with that kappa implies (rev_ratio median 0.10).  A
    truncated LRV cannot see relaxation slower than its own bandwidth.  Pass 2
    reports kappa from four routes -- Bartlett at 168/720/2160 h, the exact
    Gaussian AR(1) MLE, and the ACF ladder kappa_h = -ln ACF(h)/h -- and uses the
    AR(1) MLE as primary with the ladder as the declared two-timescale diagnostic.

C2  the beta-stability gate of pass 1 (block spread <= 25 % of |beta|) demands LESS
    dispersion than Proposition 1 itself predicts for a block of that length
    (predicted ~0.22 at the median pair against a 0.25 threshold): it required the
    data to violate the theorem in order to be admitted.  Replaced by the
    STANDARDISED statistic Z_beta = sd(beta_k over blocks) / sd_pred(Prop 1), whose
    null distribution is measured on exact Model M rather than assumed.

C3  the c-stability gate of pass 1 (max c / min c <= 2) is inherited from test 2,
    where it mattered because A(c) is steep at c = 1.3-4.9.  Here c = 0.003-0.019,
    where A_eff is flat in c to <1 %.  A raw ratio gate is measuring something with
    no consequence; it is replaced by a gate on the consequence itself,
    max |A_eff(c_k) - A_eff(c_full)| / A_eff(c_full).
"""
import json
import os

import numpy as np
from scipy.optimize import brentq
from scipy.special import dawsn

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "realpair_spot")
OUTD = os.path.join(HERE, "results")
SCREEN_FRAC = 0.40
G1c_g, G3c_g = 10.758257848201532, 197.129138132965
NBLOCK = 3
T_MAX_B = 224 * 24


def a_star(c):
    if c <= 0:
        return 0.0
    f = lambda a: 2 * a - 2 * np.sqrt(2) * dawsn(a / np.sqrt(2)) - c
    hi = 1.0
    while f(hi) < 0:
        hi *= 2
    return brentq(f, 1e-10, hi, xtol=1e-13)


def A_eff(c, chi, kdt, tau_over_T):
    ast = a_star(c)
    Q = 2 * ast / (2 * ast - c)
    psi = ast - c / (ast * (2 * ast - c))
    phis = kdt / np.tanh(kdt) if kdt > 0 else 1.0
    phim = (kdt / 2) / np.tanh(kdt / 2) if kdt > 0 else 1.0
    A = Q * (0.25 * psi ** 2 * phis + phim)
    B = Q * (2 * phim * (1 - chi ** 2) + (2 + G1c_g) * chi ** 2)
    G2 = (1 - chi ** 2) * G1c_g * phim + chi ** 2 * G3c_g / 4
    C = Q * G2 / 2
    return A + B + C * tau_over_T, A, B, C, G2


def ar1_mle_kappa(x):
    """Exact Gaussian AR(1) MLE of the mean-reversion rate, per bar."""
    x = np.asarray(x, dtype=np.float64)
    m = x.mean()
    y, z = x[1:] - m, x[:-1] - m
    rho = float(z @ y) / float(z @ z)
    rho = min(max(rho, 1e-9), 1 - 1e-12)
    return -np.log(rho), rho


def kappa_ladder(x, hs=(1, 6, 24, 72, 168, 720, 2160)):
    x = x - x.mean()
    g0 = float(x @ x)
    out = {}
    for h in hs:
        if h >= x.size // 3:
            continue
        r = float(x[h:] @ x[:-h]) / g0
        out[h] = float(-np.log(max(r, 1e-9)) / h)
    return out


def bartlett_kappa(x, bw):
    x = x - x.mean()
    n = x.size
    g0 = float(x @ x) / n
    s = g0
    for h in range(1, bw + 1):
        s += 2.0 * (1 - h / (bw + 1.0)) * float(x[h:] @ x[:-h]) / n
    return 2.0 * g0 / s if s > 0 else np.nan


def main():
    rows = json.load(open(os.path.join(OUTD, "screen_all_pairs.json")))
    cache = {}

    def series(sym):
        if sym not in cache:
            z = np.load(os.path.join(DATA, f"{sym}_spot_1h.npz"))
            cache[sym] = (z["open_time_ms"], np.log(z["close"].astype(np.float64)))
        return cache[sym]

    out = []
    for i, r in enumerate(rows):
        ta, la = series(r["A"])
        tb, lb = series(r["B"])
        t, ia, ib = np.intersect1d(ta, tb, return_indices=True)
        y, x = la[ia], lb[ib]
        ns = int(t.size * SCREEN_FRAC)
        y, x = y[:ns], x[:ns]
        z = x - x.mean()
        beta = float(z @ (y - y.mean())) / float(z @ z)
        res = y - beta * x
        res = res - res.mean()
        s = float(res.std(ddof=1))
        k_mle, rho = ar1_mle_kappa(res)
        lad = kappa_ladder(res)
        k168 = bartlett_kappa(res, 168)
        k720 = bartlett_kappa(res, 720)
        k2160 = bartlett_kappa(res, 2160)
        dx = np.diff(x)
        sigB = float(dx.std(ddof=1))
        chi = float(np.corrcoef(np.diff(res), dx)[0, 1])
        # --- Z_beta: block dispersion of beta vs Prop-1 predicted dispersion ---
        nb = ns // NBLOCK
        betas, sds = [], []
        for kk in range(NBLOCK):
            yb, xb = y[kk * nb:(kk + 1) * nb], x[kk * nb:(kk + 1) * nb]
            zb = xb - xb.mean()
            bb = float(zb @ (yb - yb.mean())) / float(zb @ zb)
            rb = yb - bb * xb
            rb = rb - rb.mean()
            sb = float(rb.std(ddof=1))
            kb, _ = ar1_mle_kappa(rb)
            sBb = float(np.diff(xb).std(ddof=1))
            G2b = (1 - chi ** 2) * G1c_g + chi ** 2 * G3c_g / 4
            sd_pred = sb * np.sqrt(2 * G2b) / (sBb * np.sqrt(max(kb, 1e-9)) * nb)
            betas.append(bb)
            sds.append(sd_pred)
        z_beta = float(np.std(betas, ddof=1) / np.mean(sds)) if np.mean(sds) > 0 \
            else np.inf
        out.append(dict(A=r["A"], B=r["B"], eg_t=r["eg_t"], eg_p=r["eg_p"],
                        beta=beta, s=s, chi=chi, sigB=sigB,
                        kappa_mle=float(k_mle), hl_mle_h=float(np.log(2) / k_mle),
                        k168=float(k168), k720=float(k720), k2160=float(k2160),
                        ladder={str(k): v for k, v in lad.items()},
                        theta_mle=float(k_mle * T_MAX_B),
                        z_beta=z_beta, betas=betas,
                        drift_tn=r["drift_tn"], corr_u=r["corr_u"],
                        adfB_p=r["adfB_p"], eg_blocks=r["eg_blocks"],
                        c_ratio=r["c_ratio"], beta_spread=r["beta_spread"],
                        t_lag1=r["t_lag1"]))
        if (i + 1) % 400 == 0:
            print(f"  {i+1}/{len(rows)}", flush=True)
    json.dump(out, open(os.path.join(OUTD, "screen2.json"), "w"))
    v = lambda k, sub: np.array([r[k] for r in sub], dtype=float)
    g1 = [r for r in out if r["eg_p"] <= 0.01]
    print(f"\n{len(out)} pairs; {len(g1)} with EG p<=0.01")
    for k in ("hl_mle_h", "theta_mle", "z_beta", "chi", "s"):
        a = v(k, g1)
        print(f"  {k}: q05 {np.quantile(a,.05):.4g} q25 {np.quantile(a,.25):.4g} "
              f"med {np.median(a):.4g} q75 {np.quantile(a,.75):.4g} "
              f"q95 {np.quantile(a,.95):.4g}")
    lad = {h: np.median([r["ladder"].get(str(h), np.nan) for r in g1])
           for h in (1, 6, 24, 72, 168, 720, 2160)}
    print("  median kappa_h ladder:", {k: round(x, 6) for k, x in lad.items()})
    print("  median k168/k720/k2160:", np.median(v("k168", g1)),
          np.median(v("k720", g1)), np.median(v("k2160", g1)))
    for th in (10, 20, 40, 60):
        print(f"  theta_mle >= {th}: {int((v('theta_mle',g1)>=th).sum())}")
    for zb in (2, 3, 5, 10):
        print(f"  z_beta <= {zb}: {int((v('z_beta',g1)<=zb).sum())}")


if __name__ == "__main__":
    main()
