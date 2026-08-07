"""
Problem 7 / OP1 attempt 2 -- hedge-ratio error.

The five universal Brownian constants that carry the hedge-ratio channel.

Setting (see notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md, section 3):
let  Wc  be a standard BM on [0,1] (the rescaled second-leg driver),
     Wt(r) := Wc(r) - Int_0^1 Wc      (demeaned over the training window)
     J     := Int_0^1 Wt(r)^2 dr
     Lp    := Wt(1)^2 - Wt(0)^2 + 1        (= Lambda + 2; E[Lp] = 1)
     zeta  := J^{-1/2} Int_0^1 Wt dV,  V an independent BM  (=> zeta | Wc ~ N(0,1))

The rescaled hedge-ratio error is

    E := ( chi*Lp/2 + sqrt(1-chi^2) * sqrt(J) * zeta ) / J ,     e_hat = sigma/(kappa sigma_B T) * E

and the three constants that enter the profit-rate expansion are

    Gamma2 = E[ E^2 ]                       (dynamic  channel)
    Gamma0 = E[ Wt(1)^2 E^2 ]               (static   channel)
    Gamma1 = E[ eta * Wt(1) * E ]           (cross with the mu-hat channel)

which decompose into five chi-free numbers

    g1 = E[1/J]                    g2 = E[Wt(1)^2 / J]
    g3 = E[Lp^2 / J^2]             g4 = E[Wt(1)^2 Lp^2 / J^2]
    g5 = E[Wc(1) Wt(1) Lp / J]

    Gamma2 = (1-chi^2) g1 + chi^2/4 * g3
    Gamma0 = (1-chi^2) g2 + chi^2/4 * g4
    Gamma1 = chi^2/2 * g5

g1 and g2 are computed TWICE: (A) deterministically, from the Karhunen-Loeve spectrum of
the demeaned Brownian motion via

    E[h(Wt(1)) / J] = Int_0^inf E[ h(...) exp(-alpha J) ] d alpha ,
    E[exp(-alpha J)]            = Prod_k (1 + 2 alpha lam_k)^{-1/2}
    E[Wt(1)^2 exp(-alpha J)]    = Prod_k (...)^{-1/2} * Sum_k a_k^2/(1 + 2 alpha lam_k),
                                  a_k := sqrt(lam_k) phi_k(1),  Sum a_k^2 = K(1,1) = 1/3

and (B) by Monte Carlo, which also delivers g3, g4, g5.  Agreement of (A) and (B) on g1, g2
validates the Monte Carlo for the other three.

Run:  python p7_hr_constants.py
"""
import json
import os
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p7_hr_constants_results.json")
SEED = 20260807


# ---------------------------------------------------------------------------------------
# (A) Karhunen-Loeve spectrum of the demeaned Brownian motion on [0,1]
#     covariance  K(r,u) = min(r,u) - r + r^2/2 - u + u^2/2 + 1/3
# ---------------------------------------------------------------------------------------

def kernel(r, u):
    R, U = np.meshgrid(r, u, indexing="ij")
    return np.minimum(R, U) - R + R * R / 2.0 - U + U * U / 2.0 + 1.0 / 3.0


def kl_spectrum(n):
    """Nystrom (midpoint rule) eigen-decomposition.  Returns (lam, a) with
    lam = eigenvalues (descending) and a_k = sqrt(lam_k) phi_k(1)."""
    r = (np.arange(n) + 0.5) / n
    K = kernel(r, r) / n
    w, v = np.linalg.eigh(K)                      # ascending
    idx = np.argsort(w)[::-1]
    w, v = w[idx], v[:, idx]
    # orthonormal in L^2[0,1]:  (1/n) sum phi_i^2 = 1  <=>  ||v||_2 = sqrt(n)
    phi = v * np.sqrt(n)
    # phi_k(1) by the Nystrom extension  phi(r) = (1/lam) Int K(r,u) phi(u) du
    krow = kernel(np.array([1.0]), r)[0]          # K(1, u_j)
    phi1 = (krow @ phi) / n / w
    a = np.sqrt(np.maximum(w, 0.0)) * phi1
    return w, a


def g1_g2_deterministic(n=3000, n_alpha=40000, alpha_max=None):
    """g1 = E[1/J], g2 = E[Wt(1)^2/J] by alpha-integration of the KL Laplace transform."""
    lam, a = kl_spectrum(n)
    keep = lam > 1e-13
    lam, a = lam[keep], a[keep]
    if alpha_max is None:
        # L(alpha) ~ prod (2 alpha lam_k)^{-1/2}: decays fast; find where it is < 1e-18
        alpha_max = 1.0
        while True:
            L = np.exp(-0.5 * np.sum(np.log1p(2.0 * alpha_max * lam)))
            if L < 1e-18:
                break
            alpha_max *= 2.0
    # substitution alpha = alpha_max * t^3 concentrates nodes near 0 where L ~ 1
    t = (np.arange(n_alpha) + 0.5) / n_alpha
    alpha = alpha_max * t ** 3
    dalpha = alpha_max * 3.0 * t ** 2 / n_alpha
    lg = np.log1p(2.0 * np.outer(alpha, lam))
    L = np.exp(-0.5 * lg.sum(axis=1))
    g1 = float(np.sum(L * dalpha))
    S = (a ** 2)[None, :] / (1.0 + 2.0 * np.outer(alpha, lam))
    g2 = float(np.sum(L * S.sum(axis=1) * dalpha))
    return g1, g2, float(np.sum(a ** 2)), float(np.sum(lam))


# ---------------------------------------------------------------------------------------
# (B) Monte Carlo over Brownian paths
# ---------------------------------------------------------------------------------------

def mc_constants(n_steps, n_paths, chunk, rng):
    """Returns running sums for g1..g5 plus E[J], E[Wt(1)^2], E[Lp] (sanity)."""
    keys = ["g1", "g2", "g3", "g4", "g5", "J", "W1t2", "Lp", "one"]
    tot = {k: 0.0 for k in keys}
    tot2 = {k: 0.0 for k in keys}
    done = 0
    dt = 1.0 / n_steps
    while done < n_paths:
        b = min(chunk, n_paths - done)
        inc = rng.standard_normal((b, n_steps)) * np.sqrt(dt)
        W = np.cumsum(inc, axis=1)                     # W at r = dt, 2dt, ..., 1
        # trapezoid-consistent mean over [0,1] including W(0)=0
        Wfull = np.concatenate([np.zeros((b, 1)), W], axis=1)
        mean = np.trapz(Wfull, dx=dt, axis=1)
        Wt = Wfull - mean[:, None]
        J = np.trapz(Wt ** 2, dx=dt, axis=1)
        Wt1 = Wt[:, -1]
        Wt0 = Wt[:, 0]
        Lp = Wt1 ** 2 - Wt0 ** 2 + 1.0
        W1 = Wfull[:, -1]
        vals = {
            "g1": 1.0 / J,
            "g2": Wt1 ** 2 / J,
            "g3": Lp ** 2 / J ** 2,
            "g4": Wt1 ** 2 * Lp ** 2 / J ** 2,
            "g5": W1 * Wt1 * Lp / J,
            "J": J,
            "W1t2": Wt1 ** 2,
            "Lp": Lp,
            "one": np.ones(b),
        }
        for k in keys:
            tot[k] += float(vals[k].sum())
            tot2[k] += float((vals[k] ** 2).sum())
        done += b
    out = {}
    for k in keys:
        m = tot[k] / n_paths
        v = max(tot2[k] / n_paths - m * m, 0.0)
        out[k] = m
        out[k + "_se"] = float(np.sqrt(v / n_paths))
    return out


def gammas(g, chi):
    c2 = chi * chi
    return {
        "Gamma2": (1 - c2) * g["g1"] + c2 / 4.0 * g["g3"],
        "Gamma0": (1 - c2) * g["g2"] + c2 / 4.0 * g["g4"],
        "Gamma1": c2 / 2.0 * g["g5"],
    }


def main():
    res = {}

    # ---- deterministic g1, g2, with a grid-refinement check
    det = {}
    for n in (750, 1500, 3000):
        g1, g2, sa2, slam = g1_g2_deterministic(n=n)
        det[str(n)] = {"g1": g1, "g2": g2, "sum_a2": sa2, "sum_lam": slam}
    # Richardson in 1/n (Nystrom midpoint on a kernel with a |r-u| kink is O(1/n^2)
    # in the eigenvalues but we extrapolate in 1/n to be safe and report both)
    g1a, g1b = det["1500"]["g1"], det["3000"]["g1"]
    g2a, g2b = det["1500"]["g2"], det["3000"]["g2"]
    det["richardson_1overn"] = {"g1": 2 * g1b - g1a, "g2": 2 * g2b - g2a}
    det["exact_checks"] = {"sum_a2_should_be_1/3": det["3000"]["sum_a2"],
                           "sum_lam_should_be_1/6": det["3000"]["sum_lam"]}
    res["deterministic"] = det

    # ---- Monte Carlo, three resolutions for a discretisation check
    rng = np.random.default_rng(SEED)
    mc = {}
    for n_steps, n_paths in ((512, 400_000), (2048, 400_000), (8192, 200_000)):
        chunk = max(1, int(4_000_000 / n_steps))
        mc[str(n_steps)] = mc_constants(n_steps, n_paths, chunk, rng)
        mc[str(n_steps)]["n_paths"] = n_paths
    res["monte_carlo"] = mc

    # ---- Gamma tables over chi, using the finest MC for g3,g4,g5 and the
    #      deterministic values for g1,g2
    gbest = dict(mc["8192"])
    gbest["g1_mc"] = gbest["g1"]
    gbest["g2_mc"] = gbest["g2"]
    gbest["g1"] = det["richardson_1overn"]["g1"]
    gbest["g2"] = det["richardson_1overn"]["g2"]
    res["g_used"] = {k: gbest[k] for k in ("g1", "g2", "g3", "g4", "g5", "g1_mc", "g2_mc")}
    res["gamma_table"] = {}
    for chi in (0.0, 0.2, 0.4, 0.6, 0.8, 0.9):
        res["gamma_table"][f"{chi:.1f}"] = gammas(gbest, chi)

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)

    print("=== deterministic (KL spectrum) ===")
    for n in ("750", "1500", "3000"):
        print(f"  n={n:>5}  g1={det[n]['g1']:.6f}  g2={det[n]['g2']:.6f}"
              f"  sum a^2={det[n]['sum_a2']:.8f} (1/3={1/3:.8f})"
              f"  sum lam={det[n]['sum_lam']:.8f} (1/6={1/6:.8f})")
    print(f"  Richardson: g1={det['richardson_1overn']['g1']:.6f}"
          f"  g2={det['richardson_1overn']['g2']:.6f}")
    print("\n=== Monte Carlo ===")
    for k, v in mc.items():
        print(f"  n_steps={k:>5} n={v['n_paths']}:  "
              f"g1={v['g1']:.4f}+-{v['g1_se']:.4f}  g2={v['g2']:.4f}+-{v['g2_se']:.4f}  "
              f"g3={v['g3']:.4f}+-{v['g3_se']:.4f}  g4={v['g4']:.4f}+-{v['g4_se']:.4f}  "
              f"g5={v['g5']:.4f}+-{v['g5_se']:.4f}")
        print(f"      sanity: E[J]={v['J']:.6f} (1/6={1/6:.6f})  "
              f"E[Wt(1)^2]={v['W1t2']:.6f} (1/3={1/3:.6f})  E[Lp]={v['Lp']:.6f} (1)")
    print("\n=== Gamma(chi) ===")
    print("  chi   Gamma0(static)  Gamma1(cross)  Gamma2(dynamic)")
    for chi, g in res["gamma_table"].items():
        print(f"  {chi}   {g['Gamma0']:12.4f}  {g['Gamma1']:12.4f}  {g['Gamma2']:12.4f}")
    print(f"\nwritten: {OUT}")


if __name__ == "__main__":
    main()
