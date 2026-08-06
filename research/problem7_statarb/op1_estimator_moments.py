"""
Estimation-side inputs to OP1.  Verifies, by exact-transition simulation of the OU process:

  E1  Var(log s_hat) = (Delta/(2T)) coth(kappa Delta)          [ = phi_s(kD)/(2 kappa T) ]
  E2  Var(mu_hat)/s^2 = (Delta/T) coth(kappa Delta/2)          [ = 2 phi_mu(kD)/(kappa T) ]
  E3  the MLE plug-in  s_hat = sigma_hat/sqrt(2 kappa_hat)  and the plain sample sd have the
      SAME first-order variance (they are both first-order efficient for s at every Delta)
  E4  bias:  E[kappa_hat] - kappa ~ b_kappa/T  with b_kappa ~ 4 (unknown mu) / 2 (known mu);
      E[log s_hat] - log s ~ -b_kappa/(2 kappa T)  (downward)  --- recorded, but NOT used by
      the main theorem (the envelope identity kills it at first order).

Estimator: conditional (OLS) Gaussian AR(1) MLE on the exactly-discretised OU, plus the
sample mean / sample sd as the alternative. n = T/Delta observations.
"""
import json
import os
import numpy as np

from op1_core import phi_s, phi_mu


def simulate_estimates(kappa, sigma, mu, T, Delta, reps, rng, chunk=20000):
    """Return arrays (s_hat_mle, s_hat_sample, mu_hat_mean, mu_hat_ar, kappa_hat)."""
    n = int(round(T / Delta))
    a = np.exp(-kappa * Delta)
    s = sigma / np.sqrt(2.0 * kappa)
    sd_inn = s * np.sqrt(1.0 - a * a)
    res = {k: [] for k in ("s_mle", "s_samp", "mu_mean", "mu_ar", "kappa")}
    done = 0
    while done < reps:
        r = min(chunk, reps - done)
        x = mu + s * rng.standard_normal(r)                 # stationary start
        S0 = np.zeros(r); S1 = np.zeros(r)
        Q00 = np.zeros(r); Q01 = np.zeros(r); Q11 = np.zeros(r)
        x0_first = x.copy()
        for _ in range(n):
            xn = mu + a * (x - mu) + sd_inn * rng.standard_normal(r)
            S0 += x; S1 += xn
            Q00 += x * x; Q01 += x * xn; Q11 += xn * xn
            x = xn
        nn = float(n)
        den = Q00 - S0 * S0 / nn
        rho = (Q01 - S0 * S1 / nn) / den
        rho = np.clip(rho, 1e-9, 1 - 1e-9)
        C = S1 / nn - rho * S0 / nn
        mu_ar = C / (1.0 - rho)
        RSS = (Q11 - 2 * rho * Q01 - 2 * C * S1 + rho * rho * Q00
               + 2 * rho * C * S0 + nn * C * C)
        v2 = np.maximum(RSS / nn, 1e-300)
        s_mle = np.sqrt(v2 / (1.0 - rho * rho))
        kappa_hat = -np.log(rho) / Delta
        # sample moments over all n+1 points
        tot = S0 + x + (0.0)                                # S0 covers x_0..x_{n-1}; add x_n
        totsq = Q00 + x * x
        mbar = tot / (nn + 1.0)
        vbar = totsq / (nn + 1.0) - mbar * mbar
        res["s_mle"].append(s_mle); res["s_samp"].append(np.sqrt(np.maximum(vbar, 1e-300)))
        res["mu_mean"].append(mbar); res["mu_ar"].append(mu_ar); res["kappa"].append(kappa_hat)
        done += r
        _ = x0_first
    return {k: np.concatenate(v) for k, v in res.items()}


if __name__ == "__main__":
    rng = np.random.default_rng(7770806)
    kappa, sigma, mu = 1.0, 1.0, 0.0
    s = sigma / np.sqrt(2 * kappa)
    out = []
    print("E1-E4  OU estimator moments.  kappa=1, sigma=1, mu=0  =>  s = 1/sqrt(2) = 0.70711")
    print(f"{'T':>6} {'Delta':>7} {'n':>7} {'Var(ln s_mle)':>14} {'Var(ln s_samp)':>15} "
          f"{'pred':>11} {'Var(mu)/s^2':>12} {'pred':>10} {'bias k^*T':>10} "
          f"{'bias ln s *kT':>13}")
    for T in (50.0, 100.0, 200.0, 400.0):
        for Delta in (1.0, 0.25, 0.0625):
            e = simulate_estimates(kappa, sigma, mu, T, Delta, 60000, rng)
            v_mle = np.var(np.log(e["s_mle"]), ddof=1)
            v_samp = np.var(np.log(e["s_samp"]), ddof=1)
            pred_v = phi_s(kappa * Delta) / (2 * kappa * T)
            v_mu = np.var(e["mu_mean"], ddof=1) / s ** 2
            pred_mu = 2 * phi_mu(kappa * Delta) / (kappa * T)
            bk = (e["kappa"].mean() - kappa) * T
            bs = (np.log(e["s_mle"]).mean() - np.log(s)) * kappa * T
            out.append({"T": T, "Delta": Delta, "n": int(T / Delta),
                        "var_log_s_mle": float(v_mle), "var_log_s_samp": float(v_samp),
                        "pred_var_log_s": float(pred_v), "var_mu_over_s2": float(v_mu),
                        "pred_var_mu": float(pred_mu), "bias_kappa_times_T": float(bk),
                        "bias_log_s_times_kT": float(bs)})
            print(f"{T:6.0f} {Delta:7.4f} {int(T/Delta):7d} {v_mle:14.6f} {v_samp:15.6f} "
                  f"{pred_v:11.6f} {v_mu:12.6f} {pred_mu:10.6f} {bk:10.3f} {bs:13.3f}")
        print()
    print("targets:  Var(ln s_hat) -> phi_s(kD)/(2kT) ;  Var(mu_hat)/s^2 -> 2 phi_mu(kD)/(kT)")
    print("          bias(kappa_hat)*T -> ~4 (unknown mu, continuous record)")
    print("          bias(ln s_hat)*kT -> ~ -b_kappa/2 ~ -2")
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "op1_estimator_moments_results.json")
    with open(p, "w", encoding="utf8") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nwritten to {p}")
