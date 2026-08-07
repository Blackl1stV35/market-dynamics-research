"""
Problem 7 / OP1 attempt 2 -- EXACT values of the five Brownian constants.

The demeaned Brownian motion  Wt(r) = W(r) - Int_0^1 W  has the Karhunen-Loeve expansion

        Wt(r) = sum_{k>=1} sqrt(lam_k) xi_k phi_k(r),
        lam_k = 1/(k pi)^2 ,   phi_k(r) = sqrt(2) cos(k pi r) ,   xi_k iid N(0,1)

(proof: the covariance K(r,u) = min(r,u) - r + r^2/2 - u + u^2/2 + 1/3 satisfies
 lam phi'' = -phi + Int phi, K.1 = 0 forces Int phi = 0, and both boundary terms
 d/dr K(r,u) vanish at r = 0 and r = 1, i.e. Neumann at BOTH ends; hence cosines.)

Write   P := Wt(1) = sum p_k xi_k,  p_k = sqrt2 (-1)^k/(k pi)
        Q := Wt(0) = sum q_k xi_k,  q_k = sqrt2 /(k pi)        (note W(1) = P - Q)
        J := Int_0^1 Wt^2 = sum lam_k xi_k^2
        Lp:= P^2 - Q^2 + 1                                     (= 2 Int Wt dW + 2)

Under the exponential tilt e^{-alpha J} the xi_k stay independent Gaussian with variances
tau_k = (1 + 2 alpha lam_k)^{-1} and total mass L(alpha) = prod tau_k^{1/2}.  With u :=
sqrt(2 alpha),

        L(alpha) = (u / sinh u)^{1/2}
        S1(u) := E_tau[P^2] = E_tau[Q^2] = coth(u)/u - 1/u^2
        S2(u) := E_tau[P Q]                = 1/(u sinh u) - 1/u^2

and Wick's theorem gives every constant as a single integral over u (d alpha = u du):

  g1 = E[1/J]                = Int u^{3/2} (sinh u)^{-1/2} du
  g2 = E[P^2/J]              = Int L S1 u du            == 2   EXACTLY (S1 = -2 (log L)')
  g3 = E[Lp^2/J^2]           = Int (u^3/2) L [4(S1^2-S2^2) + 1] du
  g4 = E[P^2 Lp^2/J^2]       = Int (u^3/2) L [12 S1 (S1^2-S2^2) + 4(S1^2-S2^2) + S1] du
  g5 = E[W(1) P Lp / J]      = Int L [2(S1^2-S2^2) + S1 - S2] u du

Everything here is checked against the independent Monte Carlo in p7_hr_constants.py.
"""
import json
import os
import mpmath as mp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_constants_exact_results.json")


def _S(u):
    u = mp.mpf(u)
    S1 = mp.coth(u) / u - 1 / u ** 2
    S2 = 1 / (u * mp.sinh(u)) - 1 / u ** 2
    return S1, S2


def _L(u):
    u = mp.mpf(u)
    return mp.sqrt(u / mp.sinh(u))


def integrand(name):
    def f(u):
        u = mp.mpf(u)
        if u < mp.mpf("1e-12"):                     # series limits: S1->1/3, S2->-1/6, L->1
            S1, S2, L = mp.mpf(1) / 3, -mp.mpf(1) / 6, mp.mpf(1)
        else:
            S1, S2 = _S(u)
            L = _L(u)
        d = S1 ** 2 - S2 ** 2
        if name == "g1":
            return L * u
        if name == "g2":
            return L * S1 * u
        if name == "g3":
            return u ** 3 / 2 * L * (4 * d + 1)
        if name == "g4":
            return u ** 3 / 2 * L * (12 * S1 * d + 4 * d + S1)
        if name == "g5":
            return L * (2 * d + S1 - S2) * u
        raise KeyError(name)
    return f


def compute(dps=40):
    mp.mp.dps = dps
    out = {}
    for name in ("g1", "g2", "g3", "g4", "g5"):
        v = mp.quad(integrand(name), [0, 1, 5, 20, 60, mp.inf])
        out[name] = v
    return out


def g1_series(nmax=400, dps=40):
    """g1 = 6 sqrt(pi) sum_{n>=0} C(2n,n) 4^{-n} (4n+1)^{-5/2}   (binomial expansion of
    (sinh u)^{-1/2} term by term).  Independent of the quadrature above."""
    mp.mp.dps = dps
    tot = mp.mpf(0)
    for n in range(nmax):
        tot += mp.binomial(2 * n, n) / mp.mpf(4) ** n / mp.mpf(4 * n + 1) ** mp.mpf("2.5")
    return 6 * mp.sqrt(mp.pi) * tot


def gammas(g, chi):
    c2 = chi * chi
    return {"Gamma0": (1 - c2) * g["g2"] + c2 / 4 * g["g4"],
            "Gamma1": c2 / 2 * g["g5"],
            "Gamma2": (1 - c2) * g["g1"] + c2 / 4 * g["g3"]}


def main():
    g = compute()
    gs = g1_series()
    res = {"exact": {k: float(v) for k, v in g.items()},
           "exact_str": {k: mp.nstr(v, 20) for k, v in g.items()},
           "g1_series_crosscheck": float(gs),
           "g1_quad_minus_series": float(g["g1"] - gs),
           "g2_minus_2": float(g["g2"] - 2)}
    res["gamma_table"] = {f"{chi:.2f}": {k: float(v) for k, v in
                                         gammas({kk: g[kk] for kk in g}, mp.mpf(chi)).items()}
                          for chi in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95)}
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)

    print("EXACT Brownian constants (mpmath, 40 dps):")
    for k in ("g1", "g2", "g3", "g4", "g5"):
        print(f"   {k} = {mp.nstr(g[k], 16)}")
    print(f"\n   g2 - 2                  = {mp.nstr(g['g2'] - 2, 5)}   (proved exactly = 2)")
    print(f"   g1 (binomial series)    = {mp.nstr(gs, 16)}")
    print(f"   g1 quad - series        = {mp.nstr(g['g1'] - gs, 5)}")
    print("\n   Monte-Carlo comparison (p7_hr_constants.py, n_steps=2048, 4e5 paths):")
    print("     g1 10.7490+-0.0133   g2 1.9994+-0.0035   g3 196.74+-0.56"
          "   g4 37.506+-0.130   g5 3.3711+-0.0082")
    print("\n   chi   Gamma0(static)  Gamma1(cross)  Gamma2(dynamic)")
    for chi, v in res["gamma_table"].items():
        print(f"   {chi}  {v['Gamma0']:12.4f}  {v['Gamma1']:12.4f}  {v['Gamma2']:12.4f}")
    print(f"\nwritten: {OUT}")


if __name__ == "__main__":
    main()
