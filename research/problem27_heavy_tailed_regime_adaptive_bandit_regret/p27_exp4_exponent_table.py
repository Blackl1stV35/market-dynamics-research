"""Problem 27 / experiment 4 -- exponent bookkeeping (pure arithmetic, no simulation).

With Upsilon = T^beta write every rate as T^{exponent} (Upsilon-dependence folded in):
  LB(a)  stationary unknown-scale bound        : d      = (1+e)/(1+2e)
  LB(b)  known-scale switching bound           : (1 + beta e)/(1+e)
  LB     = max of the two (Theorem 1)
  A      additive conjecture                   : max(d, (1+beta e)/(1+e))          (same exponent as LB, up to constants)
  H      'joint' heuristic = oracle-restart / forced-exploration-detection rate  Upsilon^{e/(1+2e)} T^{d}
                                               : (1 + e + beta e)/(1+2e)
  R      Theorem 2 (oblivious restarts, e known)  Upsilon^{e/(1+3e)} T^{(1+2e)/(1+3e)}
                                               : (1 + 2e + beta e)/(1+3e)
  R'     Theorem 2, e unknown (zeta = 2/3)       Upsilon^{2e/(3+5e)} T^{(3+3e)/(3+5e)}
                                               : (3 + 3e + 2 beta e)/(3 + 5e)
Also: numerical vacuity of the explicit Theorem-2 constant (T needed before the bound drops below the trivial regret 2 s T).
"""
import os
import json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def exps(e, beta):
    d = (1 + e) / (1 + 2 * e)
    lb_b = (1 + beta * e) / (1 + e)
    return dict(beta=beta, LB=max(d, lb_b), LB_a=d, LB_b=lb_b, H=(1 + e + beta * e) / (1 + 2 * e),
                R=(1 + 2 * e + beta * e) / (1 + 3 * e), R_unknown_eps=(3 + 3 * e + 2 * beta * e) / (3 + 5 * e))


def vacuity(e, known=True, ups=1):
    """smallest T (Upsilon fixed) for which the explicit Theorem-2 bound  (T/H+1)*(12+2H^z+192 L^{e/(1+e)} H^{a}) + 2*ups*H
    (H tuned as (T/ups)^{1/(2-a)}) is below the trivial 2*T (in units of s)."""
    z = (1 + e) / (1 + 2 * e) if known else 2.0 / 3.0
    a = max(z, 1 - z * e / (1 + e))
    lo, hi = 1e3, 1e40
    def bound(T):
        H = max(8.0, (T / ups) ** (1.0 / (2 - a)))
        L = 0.125 + math.log(H)
        return (T / H + 1) * (12 + 2 * H ** z + 192 * L ** (e / (1 + e)) * H ** a) + 2 * ups * H
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if bound(mid) < 2 * mid:
            hi = mid
        else:
            lo = mid
    return hi


def main():
    out = {"exponents": {}, "vacuity": []}
    for e in (1.0, 0.5, 0.25):
        out["exponents"][str(e)] = [exps(e, b) for b in (0.0, 0.1, 0.25, 1 / 3, 0.5, 0.75, 1.0)]
        print("eps", e)
        for r in out["exponents"][str(e)]:
            print("  beta=%.2f  LB=%.3f  H=%.3f  R=%.3f  R(eps unknown)=%.3f  gap R-LB=%.3f  gap H-LB=%.3f" % (
                r["beta"], r["LB"], r["H"], r["R"], r["R_unknown_eps"], r["R"] - r["LB"], r["H"] - r["LB"]))
        gaps = [(r["R"] - r["LB"], r["beta"]) for r in out["exponents"][str(e)]]
        out["exponents"][str(e)].append(dict(max_gap_R_minus_LB=max(gaps)[0], at_beta=max(gaps)[1]))
    for e in (1.0, 0.5, 0.25):
        for known in (True, False):
            for ups in (1, 10):
                T0 = vacuity(e, known, ups)
                out["vacuity"].append(dict(eps=e, eps_known=known, Upsilon=ups, T_nonvacuous=T0))
                print("vacuity eps=%.2f known=%s Upsilon=%d : Theorem-2 bound below trivial 2sT only for T > %.2e" % (e, known, ups, T0))
    json.dump(out, open(os.path.join(HERE, "results", "p27_exp4_exponent_table.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
