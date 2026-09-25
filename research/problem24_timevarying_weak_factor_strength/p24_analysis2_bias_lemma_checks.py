"""
Analysis 2 (adversarial round 1, deterministic half) -- fresh code, independent of Analysis 1,
that tries to REFUTE the note's purely deterministic claims about the smoothing bias. No panel
simulation; tiny memory.

LABEL NOTE (2026-09-25, second referee pass): the labels "L1", "L2", "L3" below (and the JSON keys "L1", "L3_...")
are THIS SCRIPT's own numbering.  "L1" here is the Bias Lemma = the note's Proposition 1, and "L3" is the ramp closed form =
the note's Proposition 2a.  It is NOT the note's Theorem L1 (the local-rate theorem, which is a conditional proof sketch and
is not tested by anything in this script).  The JSON keys are left as stored so that results/ stays reproducible.

Claims under test (m := mean over window of d^{alpha(u)} * C(u), theta := log d, B := log(m)/theta - alpha(u0)):

 (L1 [= note Prop. 1], sandwich "Bias Lemma")  If |alpha(u)-alpha(u0)| <= L|u-u0|^beta and c_lo <= C(u) <= c_hi
      on the window |u-u0|<=h, then  |B| <= L h^beta + max(|log c_lo|,|log c_hi|)/theta  EXACTLY,
      with NO condition of the type h^beta*log(d) -> 0.   [Test: random Hoelder paths, incl.
      adversarial cusps, huge theta*L*h^beta.  Any violation refutes the Bias Lemma.]
 (L2, tightness)  For the symmetric cusp alpha(u)=a0+L|u-u0|^beta, B -> L h^beta - O(log(theta L h^beta)/theta)
      as theta*L*h^beta -> infinity, i.e. the sandwich is sharp in the exponent (not improvable
      to o(h^beta) in general).
 (L3, closed form) Linear ramp slope s, symmetric boxcar window half-width h:
      B(h,d) = (1/theta) log( sinh(theta s h) / (theta s h) ).  Regimes:
      theta s h << 1: B ~ theta s^2 h^2 / 6 (quadratic);   theta s h >> 1: B ~ s h - log(2 theta s h)/theta (LINEAR).
      In particular at FIXED h, B(h,d) -> s*h (first order!) as d -> infinity: the "O(h^2)" improvement is a
      small-(theta s h) phenomenon only.  [Test: closed form vs brute-force discrete window sums.]
"""
import json
import numpy as np

rng = np.random.default_rng(20260924)


def B_discrete(alpha_vals, logC_vals, a0, theta):
    """log-mean-exp computed stably: (1/theta) * log( mean( exp(theta*alpha + logC) ) ) - a0."""
    z = theta * alpha_vals + logC_vals
    zmax = z.max()
    lme = zmax + np.log(np.mean(np.exp(z - zmax)))
    return lme / theta - a0


def main():
    out = {}
    # ---- L1: random adversarial Hoelder paths ----
    viol = 0
    worst = -np.inf
    n_tests = 0
    for trial in range(4000):
        beta = rng.uniform(0.15, 1.0)
        L = rng.uniform(0.05, 1.0)
        h = 10 ** rng.uniform(-3, -0.3)
        theta = rng.uniform(2, 60)
        a0 = rng.uniform(0.3, 0.7)
        n = 400
        v = np.linspace(-h, h, n)
        # random path obeying the Hoelder envelope: a0 + L*|v|^beta * w, w in [-1,1] random per point
        # (need a genuine Hoelder function of v around u0 only at the centre: use envelope w.r.t. u0)
        w = rng.uniform(-1, 1, n)
        w[n // 2] = 0.0
        alpha_vals = a0 + L * np.abs(v) ** beta * w
        c_lo, c_hi = rng.uniform(0.2, 1.0), rng.uniform(1.0, 5.0)
        logC = np.log(rng.uniform(c_lo, c_hi, n))
        B = B_discrete(alpha_vals, logC, a0, theta)
        bound = L * h ** beta + max(abs(np.log(c_lo)), abs(np.log(c_hi))) / theta
        n_tests += 1
        slack = bound - abs(B)
        worst = max(worst, abs(B) - bound)
        if abs(B) > bound + 1e-12:
            viol += 1
    out["L1"] = {"n_tests": n_tests, "violations": viol, "max(|B|-bound) (should be <=0)": float(worst)}
    print("L1 sandwich:", out["L1"])

    # ---- L2: tightness on the symmetric cusp ----
    rows = []
    for beta in [0.5, 1.0]:
        for x in [0.1, 1.0, 10.0, 100.0, 1000.0]:  # x := theta*L*h^beta
            L, h = 0.4, 0.05
            theta = x / (L * h ** beta)
            n = 200001
            v = np.linspace(-h, h, n)
            B = B_discrete(0.5 + L * np.abs(v) ** beta, np.zeros(n), 0.5, theta)
            rows.append({"beta": beta, "x_theta_L_h^beta": x, "B": float(B), "L*h^beta": L * h ** beta,
                         "B/(L h^beta)": float(B / (L * h ** beta))})
    out["L2_cusp_tightness"] = rows
    print("L2 cusp: B/(L h^beta) should -> 1 as x -> inf (sandwich sharp), and be << 1... (order h^beta) for small x:")
    for r in rows:
        print(r)

    # ---- L3: closed form for the linear ramp ----
    rows3 = []
    for s in [0.15, 0.30]:
        for h in [0.02, 0.1, 0.45]:
            for d in [1e2, 3e3, 1e6, 1e12, 1e50, 1e150]:
                theta = np.log(d)
                n = 400001
                v = np.linspace(-h, h, n)
                B_bf = B_discrete(0.5 + s * v, np.zeros(n), 0.5, theta)
                x = theta * s * h
                # stable closed form: log(sinh x / x) = x + log((1-exp(-2x))/2) - log x
                B_cf = (x + np.log1p(-np.exp(-2 * x)) - np.log(2) - np.log(x)) / theta if x > 1e-6 else theta * s * s * h * h / 6
                B_quad = theta * s * s * h * h / 6
                B_lin = s * h - np.log(2 * x) / theta if x > 1 else float("nan")
                rows3.append({"s": s, "h": h, "d": d, "theta": float(theta), "x": float(x),
                              "B_bruteforce": float(B_bf), "B_closed_form": float(B_cf),
                              "B_quadratic_regime_formula": float(B_quad), "B_linear_regime_formula": float(B_lin),
                              "s*h (fixed-h large-d limit)": s * h})
    out["L3_closed_form"] = rows3
    maxrel = max(abs(r["B_bruteforce"] - r["B_closed_form"]) / max(abs(r["B_closed_form"]), 1e-12) for r in rows3)
    out["L3_max_rel_err_bruteforce_vs_closedform"] = float(maxrel)
    print("L3 max relative error brute-force vs closed form:", maxrel)
    for r in rows3:
        if r["s"] == 0.30 and r["h"] == 0.45:
            print({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
    with open("results/p24_analysis2_bias_lemma_checks.json", "w") as f:
        json.dump(out, f, indent=2)
    print("wrote results/p24_analysis2_bias_lemma_checks.json")


if __name__ == "__main__":
    main()
