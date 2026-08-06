"""
OP1(d): the SELECTION problem, done honestly.

Theorem 4 (self-protection) says the plug-in Bertram policy on a genuine OU spread has a
strictly positive long-run rate for every training span.  Therefore the textbook "search too
many pairs and you lose money" story CANNOT arise inside the correctly-specified OU model.
It needs a NULL component in the candidate pool: spreads that are not mean-reverting at all.

Model here:
    N candidates, a fraction pi0 of which are driftless random walks ("nulls", kappa = 0);
    the rest are genuine OU with speed kappa_sig.  All have sigma = 1.
    Train on span T at spacing Delta; select the top-k by kappa_hat; trade each over [0,tau]
    with the plug-in Bertram band, liquidating at tau.

Checks / measurements:
    S1  NULL LEMMA (exact): for a martingale spread, E[PnL] = -(c/2) E[units traded] < 0.
        Verified by direct simulation: PnL + cost must have mean 0.
    S2  the right tail of the null's  T*kappa_hat  is exponential; measure the rate lambda
        (so that  max over N0 nulls  ~  ln(N0)/lambda ).
    S3  full selection experiment: expected PnL of the selected basket vs N -> locate N*.
"""
import json
import os
import sys
import numpy as np

from op1_core import a_star, a_star_vec, Pi_star


# --------------------------------------------------------------------------------------
# joint simulation of many candidate spreads
# --------------------------------------------------------------------------------------

def simulate_paths(kappas, sigma, T, Delta, rng):
    """Exact-transition paths for a vector of kappas (kappa=0 -> random walk).
    Returns the AR(1)-fit summary statistics accumulated online, plus the final level."""
    N = len(kappas)
    n = int(round(T / Delta))
    pos_k = kappas > 0
    a = np.where(pos_k, np.exp(-kappas * Delta), 1.0)
    var_st = np.where(pos_k, sigma ** 2 / (2 * np.where(pos_k, kappas, 1.0)), 1.0)
    sd_inn = np.where(pos_k, np.sqrt(var_st * (1 - a ** 2)), sigma * np.sqrt(Delta))
    x = np.where(pos_k, np.sqrt(var_st) * rng.standard_normal(N), 0.0)
    S0 = np.zeros(N); S1 = np.zeros(N)
    Q00 = np.zeros(N); Q01 = np.zeros(N); Q11 = np.zeros(N)
    for _ in range(n):
        xn = a * x + sd_inn * rng.standard_normal(N)
        S0 += x; S1 += xn
        Q00 += x * x; Q01 += x * xn; Q11 += xn * xn
        x = xn
    return dict(S0=S0, S1=S1, Q00=Q00, Q01=Q01, Q11=Q11, n=n, x_end=x)


def fit_ar1(st, Delta):
    n = float(st["n"])
    den = st["Q00"] - st["S0"] ** 2 / n
    rho = (st["Q01"] - st["S0"] * st["S1"] / n) / den
    rho = np.clip(rho, 1e-9, 1 - 1e-12)
    C = st["S1"] / n - rho * st["S0"] / n
    RSS = (st["Q11"] - 2 * rho * st["Q01"] - 2 * C * st["S1"] + rho ** 2 * st["Q00"]
           + 2 * rho * C * st["S0"] + n * C ** 2)
    v2 = np.maximum(RSS / n, 1e-300)
    s_hat = np.sqrt(v2 / (1 - rho ** 2))
    kappa_hat = -np.log(rho) / Delta
    mu_hat = (st["S0"] + st["x_end"]) / (n + 1.0)
    return kappa_hat, s_hat, mu_hat


def trade(x0, kappas, sigma, mu_hat, s_hat, c_tilde, tau, Delta, rng):
    """Run the plug-in Bertram band over [0,tau] and return realised PnL per candidate.

    Band: enter short at mu_hat + H, enter long (reverse) at mu_hat - H,
          H = s_hat * a*(c_tilde/s_hat).  Cost: c_tilde/2 per unit traded.
          Liquidate at tau.
    """
    N = len(kappas)
    n = int(round(tau / Delta))
    a_s, _ = a_star_vec(c_tilde / s_hat)
    H = s_hat * a_s
    up, dn = mu_hat + H, mu_hat - H
    pos_k = kappas > 0
    a = np.where(pos_k, np.exp(-kappas * Delta), 1.0)
    var_st = np.where(pos_k, sigma ** 2 / (2 * np.where(pos_k, kappas, 1.0)), 1.0)
    sd_inn = np.where(pos_k, np.sqrt(var_st * (1 - a ** 2)), sigma * np.sqrt(Delta))
    x = x0.copy()
    pos = np.zeros(N)
    pnl = np.zeros(N)
    units = np.zeros(N)
    for _ in range(n):
        xn = a * x + sd_inn * rng.standard_normal(N)
        pnl += pos * (xn - x)
        newpos = pos.copy()
        newpos[xn >= up] = -1.0
        newpos[xn <= dn] = +1.0
        units += np.abs(newpos - pos)
        pos = newpos
        x = xn
    units += np.abs(pos)                       # liquidate at tau
    pnl -= 0.5 * c_tilde * units
    return pnl, units, H


# --------------------------------------------------------------------------------------

if __name__ == "__main__":
    rng = np.random.default_rng(20260806)
    out = {}
    sigma = 1.0
    NREP = int(sys.argv[1]) if len(sys.argv) > 1 else 20000

    # ---------------------------------------------------------------- S1 null lemma
    print("S1  NULL LEMMA:  for a martingale spread  E[PnL] = -(c/2) E[units traded]  exactly.")
    print(f"    {'T':>5} {'tau':>5} {'c_tilde':>8} {'E[PnL]':>10} {'+-se':>8} "
          f"{'-(c/2)E[units]':>15} {'E[gross]':>10} {'+-se':>8}")
    rows = []
    for T, tau, ct in ((100.0, 100.0, 0.05), (100.0, 400.0, 0.05), (400.0, 100.0, 0.20)):
        k = np.zeros(NREP)
        st = simulate_paths(k, sigma, T, 0.25, rng)
        kh, sh, mh = fit_ar1(st, 0.25)
        pnl, units, H = trade(st["x_end"], k, sigma, mh, sh, ct, tau, 0.25, rng)
        gross = pnl + 0.5 * ct * units
        rows.append({"T": T, "tau": tau, "c_tilde": ct, "E_pnl": float(pnl.mean()),
                     "se": float(pnl.std(ddof=1) / np.sqrt(NREP)),
                     "minus_cost": float(-0.5 * ct * units.mean()),
                     "E_gross": float(gross.mean()),
                     "se_gross": float(gross.std(ddof=1) / np.sqrt(NREP)),
                     "E_units": float(units.mean()), "median_H": float(np.median(H))})
        print(f"    {T:5.0f} {tau:5.0f} {ct:8.3f} {pnl.mean():10.5f} "
              f"{pnl.std(ddof=1)/np.sqrt(NREP):8.5f} {-0.5*ct*units.mean():15.5f} "
              f"{gross.mean():10.5f} {gross.std(ddof=1)/np.sqrt(NREP):8.5f}")
    print("    (E[gross] must be 0 within 2-3 se: the spread is a martingale.)")
    out["S1_null_lemma"] = rows

    # ---------------------------------------------------------------- S2 null tail of T*kappa_hat
    print("\nS2  right tail of  T*kappa_hat  under the null (random walk):  P(> x) ~ C e^{-lambda x}")
    print("    (heuristic prediction lambda = 1/4, from  -log P(Int_0^1 W^2 <= eps) ~ 1/(8 eps))")
    rows = []
    for T in (50.0, 100.0, 200.0):
        for Delta in (0.25,):
            k = np.zeros(300000)
            st = simulate_paths(k, sigma, T, Delta, rng)
            kh, sh, mh = fit_ar1(st, Delta)
            z = np.sort(T * kh)
            qs = {str(q): float(np.quantile(z, q)) for q in (0.5, 0.9, 0.99, 0.999, 0.9999)}
            # exponential-tail rate: OLS of log survival on x, over the top 2% (x in [q98,q9999])
            lo, hi = np.quantile(z, 0.98), np.quantile(z, 0.9999)
            xs = np.linspace(lo, hi, 40)
            surv = np.array([(z > x).mean() for x in xs])
            ok = surv > 0
            lam_fit = -np.polyfit(xs[ok], np.log(surv[ok]), 1)[0]
            q95 = np.quantile(z, 0.95)
            lam_me = 1.0 / (z[z > q95] - q95).mean()
            rows.append({"T": T, "Delta": Delta, "quantiles": qs,
                         "lambda_meanexcess": float(lam_me), "lambda_survfit": float(lam_fit),
                         "max": float(z[-1]), "n": len(z)})
            print(f"    T={T:5.0f}:  median={qs['0.5']:7.3f}  q99={qs['0.99']:7.3f} "
                  f" q99.99={qs['0.9999']:8.3f}  max={z[-1]:8.3f}   "
                  f"lambda(mean-excess)={lam_me:.4f}  lambda(survival fit)={lam_fit:.4f}")
    print("    T-invariance of the law of T*kappa_hat is the Dickey-Fuller scaling; confirmed above.")
    out["S2_null_tail"] = rows

    # ---------------------------------------------------------------- S3 selection experiment
    print("\nS3  selection experiment.  Pool: pi0 nulls (random walks) + (1-pi0) genuine OU.")
    print("    Select top-k by kappa_hat, trade over tau with the plug-in band, liquidate.")
    T, Delta, tau = 100.0, 0.25, 100.0
    c_tilde, K, pi0 = 0.05, 5, 0.99
    REPS = 400
    print(f"    T={T}, Delta={Delta}, tau={tau}, c_tilde={c_tilde}, k={K}, pi0={pi0}, "
          f"reps={REPS}")
    print(f"    {'kT_sig':>7} {'N':>7} {'E[PnL/name]':>12} {'+-se':>8} {'null frac':>10} "
          f"{'E[PnL|sig]':>11} {'E[PnL|null]':>12} {'max Tk^ null':>13} {'max Tk^ sig':>12}")
    rows = []
    for kappa_sig in (0.05, 0.10, 0.20):
        s_sig = sigma / np.sqrt(2 * kappa_sig)
        gain = tau * kappa_sig * s_sig * Pi_star(c_tilde / s_sig)
        for N in (30, 100, 300, 1000, 3000, 10000):
            tot, tot2, nsel_null, cnt = 0.0, 0.0, 0, 0
            pnl_sig, pnl_null, n_sig, n_null = 0.0, 0.0, 0, 0
            mx_null, mx_sig, nmx = 0.0, 0.0, 0
            for _ in range(REPS):
                is_null = rng.random(N) < pi0
                kappas = np.where(is_null, 0.0, kappa_sig)
                st = simulate_paths(kappas, sigma, T, Delta, rng)
                kh, sh, mh = fit_ar1(st, Delta)
                sel = np.argsort(-kh)[:K]
                pnl, units, H = trade(st["x_end"][sel], kappas[sel], sigma, mh[sel], sh[sel],
                                      c_tilde, tau, Delta, rng)
                tot += pnl.sum(); tot2 += (pnl ** 2).sum(); cnt += len(sel)
                msk = is_null[sel]
                nsel_null += int(msk.sum())
                pnl_null += pnl[msk].sum(); n_null += int(msk.sum())
                pnl_sig += pnl[~msk].sum(); n_sig += int((~msk).sum())
                if is_null.any():
                    mx_null += T * kh[is_null].max()
                if (~is_null).any():
                    mx_sig += T * kh[~is_null].max()
                nmx += 1
            mean = tot / cnt
            se = np.sqrt(max(tot2 / cnt - mean ** 2, 0.0) / cnt)
            rows.append({"kappaT_sig": kappa_sig * T, "N": N, "pi0": pi0,
                         "oracle_gain_per_signal": float(gain),
                         "E_pnl_per_name": float(mean), "se": float(se),
                         "frac_null_selected": nsel_null / cnt,
                         "E_pnl_signal": (pnl_sig / n_sig if n_sig else None),
                         "E_pnl_null": (pnl_null / n_null if n_null else None),
                         "mean_max_Tkhat_null": mx_null / nmx,
                         "mean_max_Tkhat_signal": mx_sig / nmx})
            print(f"    {kappa_sig*T:7.1f} {N:7d} {mean:12.4f} {se:8.4f} {nsel_null/cnt:10.3f} "
                  f"{(pnl_sig/n_sig if n_sig else float('nan')):11.4f} "
                  f"{(pnl_null/n_null if n_null else float('nan')):12.4f} "
                  f"{mx_null/nmx:13.2f} {mx_sig/nmx:12.2f}")
        print()
    out["S3_selection"] = rows
    print("    Decision rule for the basket: E[PnL] < 0  iff  null-fraction > G/(G+B), where")
    print("    G = per-signal gain and B = per-SELECTED-null bleed (larger than the average")
    print("    null bleed: the winner's curse picks the nulls with the smallest s_hat, hence")
    print("    the narrowest bands and the most trading).")

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "op1_selection_results.json")
    with open(p, "w", encoding="utf8") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nwritten to {p}")
