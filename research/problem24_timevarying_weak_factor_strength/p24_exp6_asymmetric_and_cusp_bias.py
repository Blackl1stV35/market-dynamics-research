"""
Experiment 6 -- adversarial round 3 (bonus), light. Tries to refute the note's claim that the
symmetric-interior "quadratic bias" of a smooth path is NOT a general property: the Bias Lemma (note Prop. 1; "L1" in analysis2's script-local numbering, NOT Theorem L1) says
the general (asymmetric window or non-differentiable path) bias is first-order, O(h^beta), and is
sharp. Two configurations, fresh code path (float32, Philox, fresh seeds), d=1000, T=6000:

  (A) linear ramp, ASYMMETRIC window near the left boundary (u0=0.05, h=0.10 => window [0,0.15]):
      first-principles predicted bias is FIRST order (~ s * (window centre - u0)), vs the symmetric
      interior window u0=0.5,h=0.10 (predicted quadratic, ~ theta s^2 h^2 / 6).
  (B) cusp path alpha(u) = 0.55 + 0.25*sqrt(|u-0.5|/0.5) (Hoelder beta=1/2, non-differentiable at
      u0=0.5), symmetric windows of half-width h: predicted bias ~ h^{1/2}, NOT h^2.

Predictions are computed from first principles (window mean of d^alpha + sigma^2), never fitted.
"""
import json
import time
import numpy as np

from p24_exp5_adversarial_logd_bias_check import simulate_light, qhat_and_project

OUT = "results/p24_exp6_asymmetric_and_cusp_bias.json"


def first_principles(fn, d, T, u0, h, sigma2):
    u = (np.arange(1, T + 1) - 0.5) / T
    mk = np.abs(u - u0) <= h
    m = np.mean(d ** fn(u[mk])) + sigma2
    return float(np.log(m) / np.log(d) - float(fn(np.array([u0]))[0])), int(mk.sum())


def run():
    d, T, sigma_e, alpha1, n_seeds = 1000, 6000, 0.5, 1.0, 10
    ramp = lambda u: 0.5 + 0.3 * u
    cusp = lambda u: 0.55 + 0.25 * np.sqrt(np.abs(u - 0.5) / 0.5)
    cases = [
        ("ramp_symmetric_interior", ramp, 0.5, 0.10),
        ("ramp_asymmetric_boundary", ramp, 0.05, 0.10),
        ("cusp_h0.02", cusp, 0.5, 0.02),
        ("cusp_h0.05", cusp, 0.5, 0.05),
        ("cusp_h0.10", cusp, 0.5, 0.10),
        ("cusp_h0.20", cusp, 0.5, 0.20),
    ]
    # simulate each path type once per seed, evaluate all its cases on the same projected series
    res = {name: [] for name, *_ in cases}
    for path_name, fn, names in [("ramp", ramp, ["ramp_symmetric_interior", "ramp_asymmetric_boundary"]),
                                 ("cusp", cusp, ["cusp_h0.02", "cusp_h0.05", "cusp_h0.10", "cusp_h0.20"])]:
        for k in range(n_seeds):
            X, u, a2 = simulate_light(d, T, fn, alpha1, sigma_e, seed=555000 + 7919 * k + (0 if path_name == "ramp" else 31))
            Y = qhat_and_project(X)
            del X
            for (name, f, u0, h) in cases:
                if name not in names:
                    continue
                mk = np.abs(u - u0) <= h
                S = (Y[mk].T @ Y[mk]) / mk.sum()
                est = np.sort(np.log(np.clip(np.diag(S), 1e-12, None)) / np.log(d))[::-1]
                res[name].append(float(est[1] - float(f(np.array([u0]))[0])))
            print(path_name, "seed", k, flush=True)
    rows = []
    for name, fn, u0, h in cases:
        pred, Teff = first_principles(fn, d, T, u0, h, sigma_e ** 2)
        v = np.array(res[name])
        rows.append({"case": name, "u0": u0, "h": h, "T_eff": Teff,
                     "mean_signed_err": float(v.mean()), "se": float(v.std(ddof=1) / np.sqrt(len(v))),
                     "pred_first_principles": pred, "n": len(v)})
        print(rows[-1])
    out = {"config": {"d": d, "T": T, "sigma_e": sigma_e, "n_seeds": n_seeds, "seed_base": 555000, "rng": "Philox"},
           "rows": rows}
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", OUT)


if __name__ == "__main__":
    t0 = time.time()
    run()
    print("elapsed", time.time() - t0)
