"""
Problem 6 applied scoping, part A.

Quantifies the ONLY empirically-loaded consequence of the confirmed problem-6 material:
the boundary occupation of the rough Heston variance process.

Sources (both audited CONFIRMED in ROADMAP.md's problem-6 row):
  * Bourdon-Jeannin arXiv 2606.07482 Thm 3 (constants verified verbatim in
    notes/problem6_volterra_pathwise/attempt1.md sec 2.1):

        P(V_T = 0) >= exp( - v0 * [4H G(1/2-H)^2 / (nu^2 G(1-2H)^2)] * T^{-2H}
                           - b  * [8H G(1/2-H)   / (nu^2 (1-2H) G(1-2H))] * T^{1/2-H} )

    for the equation
        V_t = v0 + int_0^t K(t-s)(b - kappa V_s) ds + nu int_0^t K(t-s) sqrt(V_s) dW_s,
        K(t) = t^{H-1/2}/Gamma(H+1/2),  H in (0,1/2).
    Note the bound does NOT depend on kappa.
  * attempt1 Cor B' (NEW, CONFIRMED): E[Leb Z_T] = int_0^T P(V_s=0) ds, and Z is closed,
    nowhere dense -> fat-Cantor.

Part A also computes the *local excursion scale* that decides whether the boundary
occupation has any footprint at an observable sampling frequency.  Self-consistency
(derived in the scoping note, sec 3): after a zero at time t0 the noise-driven amplitude
satisfies A h^{2H} ~ nu sqrt(A) h^{2H} * sqrt(B(2H,2H+1))/Gamma(H+1/2), i.e.

        V(t0+h) ~ A h^{2H},   A = nu^2 * B(2H, 2H+1) / Gamma(H+1/2)^2

(check: H=1/2 gives A = nu^2 B(1,2)/Gamma(1)^2 = nu^2/2 and V ~ nu^2 h/2, the correct
classical CIR/BESQ behaviour off zero).  The time to climb back to the typical level vbar
is h* = (vbar/A)^{1/(2H)} -- exponent 1/(2H) = 5..10, so h* is violently
parameter-sensitive, which is the whole question for testability.

Deterministic, no seeds.  Writes results/atom_bound.json.
"""
import json
import os
import numpy as np
from scipy.special import gamma as G, beta as Beta

YEAR_S = 365.25 * 24 * 3600.0
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")


def bj_atom_lower_bound(H, nu, v0, b, T):
    """Bourdon-Jeannin Thm 3 lower bound on P(V_T = 0)."""
    c1 = 4.0 * H * G(0.5 - H) ** 2 / (nu ** 2 * G(1.0 - 2 * H) ** 2)
    c2 = 8.0 * H * G(0.5 - H) / (nu ** 2 * (1.0 - 2 * H) * G(1.0 - 2 * H))
    expo = -v0 * c1 * T ** (-2.0 * H) - b * c2 * T ** (0.5 - H)
    return float(np.exp(expo)), float(c1), float(c2)


def excursion_amplitude(H, nu):
    """A in V(t0+h) ~ A h^{2H} just after a zero (noise-driven self-consistent scale)."""
    return float(nu ** 2 * Beta(2 * H, 2 * H + 1) / G(H + 0.5) ** 2)


def h_star(H, nu, vbar):
    """Time (years) for a post-zero excursion to climb back to the typical level vbar."""
    A = excursion_amplitude(H, nu)
    ratio = vbar / A
    if ratio >= 1.0:
        return float("inf"), A          # never reaches vbar within the local expansion
    return float(ratio ** (1.0 / (2 * H))), A


# ---------------------------------------------------------------- calibrations
# All published/standard rough-Heston-style calibrations, expressed in the (RH)
# convention above.  b = kappa * theta_bar (long-run variance level theta_bar).
CALIBS = [
    # name,                        H,     nu,   v0,     kappa, theta_bar
    ("SPX rough Heston (ER-type)", 0.10, 0.30, 0.040, 0.30, 0.040),
    ("SPX rough Heston, H=0.05",   0.05, 0.30, 0.040, 0.30, 0.040),
    ("FGW Table 1 params",         0.05, 0.30, 0.020, 0.30, 0.0667),  # b=0.02 as in FGW
    ("SPX low vol-of-vol nu=0.15", 0.10, 0.15, 0.040, 0.30, 0.040),
    ("SPX high vol-of-vol nu=0.6", 0.10, 0.60, 0.040, 0.30, 0.040),
    ("BTC-like (vol 60%, nu=1.0)", 0.10, 1.00, 0.360, 2.00, 0.360),
    ("BTC-like H=0.05",            0.05, 1.00, 0.360, 2.00, 0.360),
]

HORIZONS = [
    ("1 minute", 1.0 / (365.25 * 24 * 60)),
    ("1 hour", 1.0 / (365.25 * 24)),
    ("1 day", 1.0 / 365.25),
    ("1 month", 1.0 / 12),
    ("1 year", 1.0),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {"calibrations": []}
    print("=" * 108)
    print("A1. Bourdon-Jeannin verified lower bound on P(V_T = 0), and the post-zero excursion timescale")
    print("=" * 108)
    hdr = f"{'calibration':<30}{'H':>6}{'nu':>6}{'v0':>7}{'v0/nu^2':>9}" + "".join(
        f"{n:>10}" for n, _ in HORIZONS) + f"{'A':>9}{'h* (s)':>13}"
    print(hdr)
    print("-" * len(hdr))
    for name, H, nu, v0, kappa, theta in CALIBS:
        b = kappa * theta
        row = {"name": name, "H": H, "nu": nu, "v0": v0, "kappa": kappa,
               "theta_bar": theta, "b": b, "v0_over_nu2": v0 / nu ** 2, "atom_lb": {}}
        cells = []
        for hname, T in HORIZONS:
            p, c1, c2 = bj_atom_lower_bound(H, nu, v0, b, T)
            row["atom_lb"][hname] = p
            cells.append(f"{p:>10.3f}")
        hs, A = h_star(H, nu, vbar=theta)
        row["excursion_A"] = A
        row["h_star_years"] = hs
        row["h_star_seconds"] = hs * YEAR_S if np.isfinite(hs) else float("inf")
        hs_s = f"{hs*YEAR_S:.3g}" if np.isfinite(hs) else "inf"
        print(f"{name:<30}{H:>6.2f}{nu:>6.2f}{v0:>7.3f}{v0/nu**2:>9.3f}" + "".join(cells)
              + f"{A:>9.3f}{hs_s:>13}")
        res["calibrations"].append(row)

    print()
    print("h* = time for a post-zero excursion to climb back to the long-run variance level;")
    print("    'inf' means the local expansion never reaches it (A < theta_bar: excursions stay small).")
    print()

    # ------------------------------------------------------------------ A2
    # How sensitive is h* to nu?  exponent 1/(2H) = 5 (H=.1) or 10 (H=.05).
    print("=" * 108)
    print("A2. Sensitivity of the observable footprint: h* (post-zero recovery time) vs nu, v0=theta=0.04")
    print("=" * 108)
    sens = {}
    for H in (0.05, 0.10, 0.15):
        line = []
        sens[str(H)] = {}
        for nu in (0.10, 0.15, 0.20, 0.30, 0.45, 0.60, 1.00):
            hs, A = h_star(H, nu, vbar=0.04)
            sens[str(H)][str(nu)] = hs * YEAR_S if np.isfinite(hs) else None
            if not np.isfinite(hs):
                line.append(f"{'>1yr':>12}")
            else:
                s = hs * YEAR_S
                if s < 1:
                    line.append(f"{s*1e3:>9.2g} ms")
                elif s < 3600:
                    line.append(f"{s:>10.2g} s")
                elif s < 86400:
                    line.append(f"{s/3600:>10.2g} h")
                else:
                    line.append(f"{s/86400:>10.2g} d")
        print(f"H={H:<6}" + "".join(line))
    print("       " + "".join(f"{'nu='+str(n):>12}" for n in (0.10, 0.15, 0.20, 0.30, 0.45, 0.60, 1.00)))
    res["h_star_sensitivity_seconds"] = sens

    # ------------------------------------------------------------------ A3
    # Suppression factor actually visible at a given sampling window Delta:
    # a Delta-window sitting on the zero set has  IV/Delta ~ A Delta^{2H}/(1+2H).
    print()
    print("=" * 108)
    print("A3. Realised-variance suppression a Delta-window sitting ON the zero set would show,")
    print("    relative to the long-run level:  (A/theta) * Delta^{2H} / (1+2H)")
    print("=" * 108)
    windows = [("1 s", 1.0 / YEAR_S), ("10 s", 10.0 / YEAR_S), ("1 min", 60.0 / YEAR_S),
               ("5 min", 300.0 / YEAR_S), ("1 h", 3600.0 / YEAR_S), ("1 d", 86400.0 / YEAR_S)]
    supp = {}
    hdr = f"{'calibration':<30}" + "".join(f"{n:>10}" for n, _ in windows)
    print(hdr)
    print("-" * len(hdr))
    for name, H, nu, v0, kappa, theta in CALIBS:
        A = excursion_amplitude(H, nu)
        cells, d = [], {}
        for wn, D in windows:
            r = (A / theta) * D ** (2 * H) / (1 + 2 * H)
            d[wn] = float(r)
            cells.append(f"{r:>10.3g}")
        supp[name] = d
        print(f"{name:<30}" + "".join(cells))
    res["onzero_rv_suppression"] = supp
    print()
    print("Values >~ 1 mean: a window sitting exactly on the fat-Cantor zero set carries")
    print("MORE realised variance than a typical window -> the boundary has no low-RV signature at all.")

    # ------------------------------------------------------------------ A4
    # The decisive structural trade-off.  Put x = v0/nu^2 and take theta_bar = v0
    # (long-run level = spot level; b = kappa v0).  Then BOTH quantities are
    # exactly monotone functions of the single group x:
    #
    #   atom bound      P(V_T=0) >= exp(-C1(H,T,kappa) * x)
    #   on-zero suppr.  s(Delta) = C2(H,Delta) / x
    #
    # so eliminating x gives a PARAMETER-FREE trade-off curve
    #
    #   s(Delta) = C1 * C2 / (-log P) .
    #
    # i.e. demanding a big atom forces a weak (invisible) realised-variance signature.
    print()
    print("=" * 108)
    print("A4. The parameter-free trade-off:  s(Delta) = C1(H,T) * C2(H,Delta) / (-log P_atom)")
    print("    (theta_bar = v0, b = kappa*v0, so v0/nu^2 is the only free group; it cancels)")
    print("=" * 108)

    def C1(H, T, kappa):
        return (4.0 * H * G(0.5 - H) ** 2 / G(1.0 - 2 * H) ** 2) * T ** (-2.0 * H) \
             + kappa * (8.0 * H * G(0.5 - H) / ((1.0 - 2 * H) * G(1.0 - 2 * H))) * T ** (0.5 - H)

    def C2(H, D):
        return Beta(2 * H, 2 * H + 1) / G(H + 0.5) ** 2 * D ** (2 * H) / (1.0 + 2 * H)

    T_day = 1.0 / 365.25
    kappa = 0.30
    tradeoff = {}
    p_targets = [0.01, 0.05, 0.10, 0.25, 0.50, 0.75]
    for H in (0.05, 0.10, 0.15):
        c1 = C1(H, T_day, kappa)
        print(f"\n  H = {H}   (C1 at T=1 day, kappa={kappa}: {c1:.4g})")
        hdr = f"  {'P(V_day=0) >=':<16}{'implied v0/nu^2':>16}" + "".join(
            f"{n:>10}" for n, _ in windows)
        print(hdr)
        print("  " + "-" * (len(hdr) - 2))
        tradeoff[str(H)] = {}
        for P in p_targets:
            x = -np.log(P) / c1
            cells, d = [], {"v0_over_nu2": float(x)}
            for wn, D in windows:
                s = C2(H, D) / x
                d[wn] = float(s)
                cells.append(f"{s:>10.3g}")
            tradeoff[str(H)][str(P)] = d
            print(f"  {P:<16.2f}{x:>16.4g}" + "".join(cells))
    res["tradeoff_suppression_given_atom"] = tradeoff
    print()
    print("  Read: the entry is the realised variance of a window sitting exactly on the")
    print("  fat-Cantor zero set, as a fraction of the long-run level.  1.0 = no signature.")

    with open(os.path.join(OUT, "atom_bound.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwrote {os.path.join(OUT, 'atom_bound.json')}")


if __name__ == "__main__":
    main()
