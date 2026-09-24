"""Exp 1 -- verify the three structural lemmas numerically (Lemma 1 regret identity, Lemma 2 time
reversal / palindromic optimum, Lemma 3 reflected-profile gradient) on many kernels, odd and even m,
and the control that the reflection is BIASED for non-palindromic x."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from p26_common import *

rng = np.random.default_rng(20260925)
out = {"cases": []}


def random_pd_toeplitz(rng, m, g0):
    """Random PD kernel: build Gamma from a positive random symbol (so PD by construction), then read
    off g0' and G(l) from its first row (g0 is then the diagonal of the result)."""
    w = np.linspace(0, np.pi, 64)
    dens = rng.uniform(0.1, 2.0, size=64)
    row = np.array([np.sum(dens * np.cos(l * w)) for l in range(m)]) / 64
    Gam = np.array([[row[abs(i - j)] for j in range(m)] for i in range(m)])
    return row[0], row[1:]


for m in (3, 4, 5, 8, 9):
    for name in ("OW", "powerlaw", "randomPD", "oscillating"):
        if name == "OW":
            g0 = 1.0; G = ow_kernel(1.0, 0.7, m)
        elif name == "powerlaw":
            G = powerlaw_kernel(0.4, 0.45, m); g0 = 1.0
        elif name == "randomPD":
            g0, G = random_pd_toeplitz(rng, m, 1.0)
        else:
            l = np.arange(1, m); G = 0.6 * 0.8 ** l * np.cos(1.3 * l); g0 = 1.0
        Gam, L = build_kernel(g0, G)
        ev = np.linalg.eigvalsh(Gam)
        Jr = reversal(m)
        rec = dict(m=m, kernel=name, mu=float(ev.min()), Lam=float(ev.max()))
        # Lemma 2a: J L J = L^T
        rec["JLJ_minus_LT"] = float(np.abs(Jr @ L @ Jr - L.T).max())
        # Lemma 2b: optimum is palindromic
        xs = optimum(Gam)
        rec["x_star_palindromic_err"] = float(np.abs(xs - xs[::-1]).max())
        rec["x_star_sum"] = float(xs.sum())
        # Lemma 1: J(x)-J(x*) = 0.5 (x-x*)' Gam (x-x*) for random feasible x
        errs = []
        for _ in range(20):
            x = rng.standard_normal(m); x = x - x.mean() + 1.0 / m   # sum = 1
            lhs = 0.5 * x @ Gam @ x - 0.5 * xs @ Gam @ xs
            rhs = 0.5 * (x - xs) @ Gam @ (x - xs)
            errs.append(abs(lhs - rhs))
        rec["lemma1_max_err"] = float(max(errs))
        # Lemma 3: E[ghat] = Gam x for palindromic x; biased otherwise.  Explicit quote simulation.
        sig_tau = 0.7
        Rn = 400000
        xp = rng.standard_normal(m); xp = 0.5 * (xp + xp[::-1]); xp = xp - xp.mean() + 1.0 / m  # palindromic
        xn = rng.standard_normal(m); xn = xn - xn.mean() + 1.0 / m                                 # generic
        res = {}
        for tag, xv in (("palindromic", xp), ("generic", xn)):
            X = np.tile(xv, (Rn, 1))
            M = draw_M(rng, Rn, m, sig_tau)
            r = observe_profile(X, L, M)
            g = reflected_gradient(X, r, g0)
            mean = g.mean(axis=0); se = g.std(axis=0, ddof=1) / np.sqrt(Rn)
            target = Gam @ xv
            z = (mean - target) / se
            bias_pred = (Jr @ L @ xv - L.T @ xv)       # predicted bias of reflected gradient
            res[tag] = dict(max_abs_z_vs_Gam_x=float(np.abs(z).max()),
                            max_abs_bias=float(np.abs(mean - target).max()),
                            predicted_bias_norm=float(np.abs(bias_pred).max()),
                            resid_vs_predicted_bias_z=float(np.abs((mean - target - bias_pred) / se).max()))
        rec["lemma3"] = res
        # noise covariance of the projected reflected-gradient noise: 4 Pi C Pi ; trace vs closed form
        Pi = projector_V(m)
        C = noise_cov(m, 1.0)
        s2 = float(np.trace(4 * Pi @ C @ Pi))
        rec["s2_unit_sigtau"] = s2
        rec["s2_over_(m^2/6)"] = s2 / (m ** 2 / 6.0)
        out["cases"].append(rec)
        print(m, name, "JLJ-LT", rec["JLJ_minus_LT"], "pal", rec["x_star_palindromic_err"],
              "L1", rec["lemma1_max_err"],
              "z_pal", round(res["palindromic"]["max_abs_z_vs_Gam_x"], 2),
              "z_gen", round(res["generic"]["max_abs_z_vs_Gam_x"], 1),
              "gen_resid_z", round(res["generic"]["resid_vs_predicted_bias_z"], 2), flush=True)

out["summary"] = dict(
    max_JLJ_err=max(c["JLJ_minus_LT"] for c in out["cases"]),
    max_palindromic_opt_err=max(c["x_star_palindromic_err"] for c in out["cases"]),
    max_lemma1_err=max(c["lemma1_max_err"] for c in out["cases"]),
    max_z_palindromic=max(c["lemma3"]["palindromic"]["max_abs_z_vs_Gam_x"] for c in out["cases"]),
    min_z_generic=min(c["lemma3"]["generic"]["max_abs_z_vs_Gam_x"] for c in out["cases"]),
    max_resid_generic_vs_predicted=max(c["lemma3"]["generic"]["resid_vs_predicted_bias_z"] for c in out["cases"]),
)
print(json.dumps(out["summary"], indent=1))
os.makedirs(os.path.join(os.path.dirname(__file__), "results"), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "results", "p26_exp1_identities.json"), "w"), indent=1)
