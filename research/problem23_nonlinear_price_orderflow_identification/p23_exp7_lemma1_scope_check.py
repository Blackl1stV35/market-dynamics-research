"""
Problem 23, Experiment 7 -- scope check of Lemma 1 (referee finding 5).
Lemma 1 (globally Lipschitz phi, psi with L_phi*L_psi < 1 => unique solution for EVERY shock
draw) is a correct Banach argument but does not apply to the exactly quadratic system that
exp2/exp5 simulate.  This script measures, for that quadratic system
    y = b x + p x^2 + eps_r ,  x = c y + q y^2 + eps_f ,   (b,c,p,q) = (0.35,-0.2,-1.8,0.9),
how many real solutions the underlying quartic in x has, (i) at zero shocks and (ii) over
Gaussian shock draws of scale e, and how often a real root exists near the linear O(e) solution
(the branch the perturbation series describes).

Run: python p23_exp7_lemma1_scope_check.py    (about a minute)
Output: results/p23_exp7_lemma1_scope_check.json
"""
import json
import os

import numpy as np

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT_DIR, exist_ok=True)
B, C, P, Q = 0.35, -0.20, -1.8, 0.9


def quartic_real_roots(er, ef):
    """real roots x of  x - c*y - q*y^2 - ef = 0  with  y = b x + p x^2 + er   (numpy poly, ascending powers)"""
    y = np.array([er, B, P])
    y2 = np.polynomial.polynomial.polymul(y, y)
    rhs = np.zeros(5)
    rhs[:3] += C * y
    rhs[:5] += Q * y2
    rhs[0] += ef
    g = -rhs
    g[1] += 1.0                      # + x
    roots = np.polynomial.polynomial.polyroots(g)
    return np.sort(roots[np.abs(roots.imag) < 1e-9].real)


def main():
    out = {"system(b,c,p,q)": [B, C, P, Q]}
    out["real_roots_at_zero_shocks"] = quartic_real_roots(0.0, 0.0).tolist()
    rng = np.random.default_rng(np.random.SeedSequence(20260925).spawn(1)[0])
    rows = []
    for su, sv in [(1.0, 1.3), (2.5, 1.3)]:
        for e in (0.05, 0.1, 0.2, 0.3):
            n = 60_000
            u = rng.normal(0, np.sqrt(su), n) * e
            v = rng.normal(0, np.sqrt(sv), n) * e
            cnt = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
            local_exists = 0
            for i in range(n):
                r = quartic_real_roots(u[i], v[i])
                cnt[len(r)] += 1
                x0 = (C * u[i] + v[i]) / (1 - B * C)
                # 'local branch' = a real root within 0.5|x0| + 3e of the linear O(e) solution x0
                if len(r) and np.min(np.abs(r - x0)) < 0.5 * abs(x0) + 3 * e:
                    local_exists += 1
            rows.append({"su": su, "sv": sv, "e": e, "n": n,
                         "count_of_draws_by_number_of_real_roots": cnt,
                         "fraction_with_a_real_root_near_the_linear_solution": local_exists / n,
                         "fraction_with_no_real_root": cnt[0] / n,
                         "fraction_with_4_real_roots": cnt[4] / n})
            print(rows[-1], flush=True)
    out["gaussian_draws"] = rows
    with open(os.path.join(OUT_DIR, "p23_exp7_lemma1_scope_check.json"), "w") as fh:
        json.dump(out, fh, indent=2)


if __name__ == "__main__":
    main()
