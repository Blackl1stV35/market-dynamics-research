"""
Problem 7 / OP1 attempt 2 -- verification of the PROFIT-RATE theorem with hedge-ratio error.

Companion to p7_hr_beta_law.py (which verifies the law of beta_hat itself, claims C1-C6).
Here we test the thing the note actually claims about money:

    R(T, tau) / Pi_tilde*  =  1 - [ A(c, kD) + B(c, chi, kD) ] / Theta
                                - C(c, chi) * (kappa tau) / Theta^2  + h.o.t.

    Theta := kappa T          (training span in e-folding times)
    A(c,kD) = Q(c)[ (1/4) Psi'(c)^2 phi_s(kD) + phi_mu(kD) ]      (OP1 attempt 1, Thm 3)
    B(c,chi,kD) = Q(c) * [ Gamma0 + 2 Gamma1 ]
                = Q(c) * [ 2 phi_mu(kD) (1-chi^2) + (g2 + g1) chi^2 ] ,   g2 = 2
      (NB the (g2 + g1) chi^2, not g1 chi^2: Theorem 4 says Gamma0 + 2 Gamma1 = g2 + g1 chi^2
       in the continuous record, and phi_mu multiplies only the (1-chi^2) part.  The code
       below builds B from Gamma0 and Gamma1 directly and has always been correct; an
       earlier version of THIS COMMENT and of section 8 of the note dropped the 2 chi^2.)
    C(c,chi)    = Q(c) * Gamma2 / 2 ,   Gamma2 = (1-chi^2) g1 phi_mu(kD) + chi^2 g3/4

TWO EXPERIMENTS.

(R1) SEMI-EXACT.  Simulate only the TRAINING window; from each draw form the plug-in
     Engle-Granger policy (beta_hat, mu_hat, s_hat from the OLS residual).  Then evaluate
     the realised rate *without any trading Monte Carlo*, using OP1 Lemma 1's exact closed
     form Phi(A, m; c) for the long-run rate of a frozen double-threshold policy, averaged
     over the trading window under the ADIABATIC hypothesis

       (H3)  at calendar time t the traded spread X_hat = X - e P^B behaves as an OU with
             the same (kappa, sigma) and a centre displaced by -e (P^B_t - P^B_0),

     i.e.   R(tau) = kappa s * Int_0^1 E[ Phi( Psi(rho), m_hat + d sqrt(tau v) xi ; c ) ] dv,
     d := |e| sigma_B / s,  xi ~ N(0,1) independent of the training window.
     This isolates and tests the *expansion* (the constants, the Q-curvature, the split into
     static and dynamic channels) with zero trading-side Monte-Carlo error and zero
     discrete-monitoring bias -- exactly the design of op1_expansion_mc.py in attempt 1.

(R2) DIRECT.  Simulate training AND trading, and actually run the threshold strategy on the
     realised path, for three arms sharing common random numbers:
        arm A  full plug-in Engle-Granger  (beta_hat, mu_hat, s_hat from the residual)
        arm B  beta KNOWN, plug-in (mu_hat, s_hat) from X          <- OP1 attempt 1's setting
        arm C  oracle (beta, mu, s all known)
     This is the only test of (H3) itself.  Discrete monitoring biases every arm the same
     way (Broadie-Glasserman-Kou correction applied to all three), so the *differences*
     A - B and B - C are the informative statistics.

Run:  python p7_hr_rate_mc.py
"""
import json
import os
import numpy as np

import op1_core as OC

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "p7_hr_rate_mc_results.json")
SEED = 424_20260809

G1, G2, G3, G4, G5 = 10.75825784820153, 2.0, 197.1291381329655, 37.53561312480432, 3.374354567000453
BGK = 0.5825971579390106            # -zeta(1/2)/sqrt(2 pi)


def gammas(chi, pm):
    c2 = chi * chi
    return ((1 - c2) * pm * G2 + c2 / 4 * G4,          # Gamma0  (static)
            c2 / 2 * G5,                               # Gamma1  (cross with mu_hat)
            (1 - c2) * pm * G1 + c2 / 4 * G3)          # Gamma2  (dynamic)


def predicted(c, chi, Theta, kappa_tau, kD):
    """1 - A/Theta - B/Theta - C kappa_tau/Theta^2, plus the pieces."""
    Q = OC.Qcurv(c)
    A = OC.A_rel(c, kD)
    pm = float(OC.phi_mu(kD))
    Gam0, Gam1, Gam2 = gammas(chi, pm)
    B = Q * (Gam0 + 2 * Gam1)
    C = Q * Gam2 / 2.0
    return {"Q": Q, "A_own": A, "B_static": B, "C_dynamic": C,
            "Gamma0": Gam0, "Gamma1": Gam1, "Gamma2": Gam2,
            "R_over_oracle": 1.0 - A / Theta - B / Theta - C * kappa_tau / Theta ** 2,
            "shortfall_own": A / Theta, "shortfall_static": B / Theta,
            "shortfall_dynamic": C * kappa_tau / Theta ** 2}


# =======================================================================================
# training-window simulator: returns per-path (rho, m_hat, d) with no path storage
# =======================================================================================

def train_stats(kappa, sigma, sigma_B, chi, T, dt, n_rep, rng, budget=2_000_000):
    """Exact-transition OU + BM training simulation on [-T, 0].  Returns arrays
       rho    = s_hat_resid / s          (s_hat from the OLS residual, ML normalisation)
       m_hat  = (mu_hat - mu)/s          (mu_hat = OLS intercept = mean of the residual)
       d      = |e| sigma_B / s          (random-walk contamination per sqrt(calendar time))
       e_sc   = e * kappa sigma_B T/sigma  (the rescaled hedge-ratio error E of claim C1)
       rho0   = s_hat_X / s , m0 = (mean X - mu)/s   -- the beta-KNOWN (OP1 attempt 1) arm,
                carried so that R1 can be run as a control that must reproduce OP1's A(c).
    """
    n = int(round(T / dt))
    s = sigma / np.sqrt(2.0 * kappa)
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - np.exp(-2.0 * kappa * dt)) / (2.0 * kappa)
    cov_IB = (1.0 - ed) / kappa
    Lc = np.linalg.cholesky(np.array([[dt, cov_IB], [cov_IB, var_I]]))
    chunk = max(20, int(budget // max(n, 1)))
    out = {k: [] for k in ("rho", "m_hat", "d", "e_sc", "rho0", "m0")}
    done = 0
    while done < n_rep:
        b = min(chunk, n_rep - done)
        z = rng.standard_normal((b, n, 2)) @ Lc.T
        dWB, I_B = z[:, :, 0], z[:, :, 1]
        I = chi * I_B + np.sqrt(1.0 - chi * chi) * rng.standard_normal((b, n)) * np.sqrt(var_I)
        X = np.empty((b, n + 1))
        X[:, 0] = rng.standard_normal(b) * s
        Xc = X[:, 0].copy()
        for j in range(n):
            Xc = Xc * ed + sigma * I[:, j]
            X[:, j + 1] = Xc
        PB = np.empty((b, n + 1))
        PB[:, 0] = 0.0
        PB[:, 1:] = np.cumsum(sigma_B * dWB, axis=1)

        tPB = PB - PB.mean(axis=1, keepdims=True)
        tX = X - X.mean(axis=1, keepdims=True)
        e = (tPB * tX).sum(axis=1) / (tPB * tPB).sum(axis=1)
        resid = tX - e[:, None] * tPB
        s_hat = np.sqrt((resid ** 2).sum(axis=1) / (n + 1))
        m0 = X.mean(axis=1) / s                                  # mu = 0
        nu0 = -(e / s) * tPB[:, -1]
        out["rho"].append(s_hat / s)
        out["m_hat"].append(m0 - nu0)
        out["d"].append(np.abs(e) * sigma_B / s)
        out["e_sc"].append(e * (kappa * sigma_B * T / sigma))
        out["rho0"].append(np.sqrt((tX ** 2).sum(axis=1) / (n + 1)) / s)
        out["m0"].append(m0)
        done += b
    return {k: np.concatenate(v) for k, v in out.items()}


# =======================================================================================
# (R1) semi-exact rate evaluation
# =======================================================================================

def _Phi_vec(A, m, c):
    """Vectorised OP1 Lemma-1 rate  Phi(A,m;c) = 2(2A-c)/(sqrt(2pi)[G(m+A)-G(m-A)]).
    Underflow (astronomically bad policies) is mapped to 0, which is a LOWER bound, so
    the reported R is conservative; the count of such cells is returned."""
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        v = 2.0 * (2.0 * A - c) / (OC.SQRT2PI * (OC.G(m + A) - OC.G(m - A)))
    bad = ~np.isfinite(v)
    v = np.where(bad, 0.0, v)
    return np.maximum(v, 0.0), int(bad.sum())


def rate_semi_exact(st, c, kappa_tau, kappa=1.0, n_v=16, n_xi=24, arm="EG"):
    """R/Pi* under (H3), given per-path training statistics.  Gauss-Legendre in the
    trading-time fraction v = t/tau, Gauss-Hermite in the random-walk displacement.

    arm = "EG"    full Engle-Granger plug-in (rho, m_hat, d)
    arm = "beta0" beta KNOWN control: (rho0, m0, d = 0).  This must reproduce OP1
                  attempt 1 Theorem 3 exactly, and so validates the whole R1 machinery
                  against an already-verified result."""
    xv, wv = np.polynomial.legendre.leggauss(n_v)
    v = 0.5 * (xv + 1.0)
    wv = 0.5 * wv                                            # Int_0^1 . dv
    xh, wh = np.polynomial.hermite_e.hermegauss(n_xi)
    wh = wh / np.sqrt(2.0 * np.pi)                           # standard normal weights

    if arm == "EG":
        rho, mh, d = st["rho"], st["m_hat"], st["d"]
    else:
        rho, mh, d = st["rho0"], st["m0"], np.zeros_like(st["d"])
    A_all, _ = OC.a_star_vec(c / rho)
    A_all = rho * A_all
    # d is in units of s per sqrt(CALENDAR time); at trading-time fraction v the calendar
    # time is tau v = (kappa_tau/kappa) v, so the displacement sd is d sqrt(kappa_tau v/kappa)
    scale = np.sqrt(kappa_tau / kappa)
    tot, tot2, nbad, N = 0.0, 0.0, 0, len(rho)
    step = 2000
    for i0 in range(0, N, step):
        A = A_all[i0:i0 + step][:, None, None]
        M = mh[i0:i0 + step][:, None, None]
        Dd = d[i0:i0 + step][:, None, None] * scale
        sd = Dd * np.sqrt(v[None, :, None])
        m = M + sd * xh[None, None, :]
        val, nb = _Phi_vec(A, m, c)
        nbad += nb
        per_path = (val * wh[None, None, :]).sum(axis=2) @ wv
        tot += float(per_path.sum())
        tot2 += float((per_path ** 2).sum())
    mean = tot / N
    se = float(np.sqrt(max(tot2 / N - mean ** 2, 0.0) / N))
    Pi = OC.Pi_star(c)
    return mean / Pi, se / Pi, nbad


# =======================================================================================
# (R2) direct trading Monte Carlo, three arms with common random numbers
# =======================================================================================

def _step_arm(V, prevV, pos, H, PnL, cost_half):
    """One time-step update of a double-threshold arm (vectorised over paths).
    Mark-to-market PnL, reversal at +-H, cost c_tilde/2 per unit of |position change|
    (so a full reversal, |dpos| = 2, costs c_tilde -- the OP1 convention)."""
    PnL += pos * (V - prevV)
    newpos = np.where(V >= H, -1.0, np.where(V <= -H, 1.0, pos))
    PnL -= cost_half * np.abs(newpos - pos)
    return newpos, PnL


def _train_params(kappa, sigma, sigma_B, chi, T, dt, n_rep, rng, budget=2_000_000):
    """Training phase only; returns per-path frozen-policy parameters for the three arms."""
    n = int(round(T / dt))
    s = sigma / np.sqrt(2.0 * kappa)
    ed = np.exp(-kappa * dt)
    var_I = (1.0 - np.exp(-2.0 * kappa * dt)) / (2.0 * kappa)
    cov_IB = (1.0 - ed) / kappa
    Lc = np.linalg.cholesky(np.array([[dt, cov_IB], [cov_IB, var_I]]))
    chunk = max(20, int(budget // max(n, 1)))
    keys = ("e", "sA", "sB", "muA", "muB", "X0", "PB0")
    out = {k: [] for k in keys}
    done = 0
    while done < n_rep:
        b = min(chunk, n_rep - done)
        z = rng.standard_normal((b, n, 2)) @ Lc.T
        dWB, I_B = z[:, :, 0], z[:, :, 1]
        I = chi * I_B + np.sqrt(1.0 - chi * chi) * rng.standard_normal((b, n)) * np.sqrt(var_I)
        X = np.empty((b, n + 1))
        X[:, 0] = rng.standard_normal(b) * s
        Xc = X[:, 0].copy()
        for j in range(n):
            Xc = Xc * ed + sigma * I[:, j]
            X[:, j + 1] = Xc
        PB = np.empty((b, n + 1))
        PB[:, 0] = 0.0
        PB[:, 1:] = np.cumsum(sigma_B * dWB, axis=1)
        tPB = PB - PB.mean(axis=1, keepdims=True)
        tX = X - X.mean(axis=1, keepdims=True)
        e = (tPB * tX).sum(axis=1) / (tPB * tPB).sum(axis=1)
        resid = tX - e[:, None] * tPB
        out["e"].append(e)
        out["sA"].append(np.sqrt((resid ** 2).sum(axis=1) / (n + 1)))
        out["sB"].append(np.sqrt((tX ** 2).sum(axis=1) / (n + 1)))
        # OLS intercept, expressed in the P^A - beta0 P^B coordinate (beta0 cancels)
        out["muA"].append(X.mean(axis=1) - e * PB.mean(axis=1))
        out["muB"].append(X.mean(axis=1))
        out["X0"].append(X[:, -1].copy())
        out["PB0"].append(PB[:, -1].copy())
        done += b
    return {k: np.concatenate(v) for k, v in out.items()}


def direct_trading(kappa, sigma, sigma_B, chi, c_tilde, T, tau, dt_tr, dt_td, n_rep, rng):
    """Three arms (A: full EG plug-in, B: beta known, C: oracle) on common paths.

    The training phase is chunked (it stores whole paths); the trading phase keeps only a
    scalar state per path, so it runs all n_rep paths in one vectorised sweep."""
    s = sigma / np.sqrt(2.0 * kappa)
    c = c_tilde / s
    tp = _train_params(kappa, sigma, sigma_B, chi, T, dt_tr, n_rep, rng)
    b = len(tp["e"])
    n_td = int(round(tau / dt_td))
    ed = np.exp(-kappa * dt_td)
    var_I = (1.0 - np.exp(-2.0 * kappa * dt_td)) / (2.0 * kappa)
    cov_IB = (1.0 - ed) / kappa
    Lc = np.linalg.cholesky(np.array([[dt_td, cov_IB], [cov_IB, var_I]]))
    widen = BGK * sigma * np.sqrt(dt_td)          # Broadie-Glasserman-Kou, same for all arms
    e = tp["e"]
    HA = tp["sA"] * OC.a_star_vec(c_tilde / tp["sA"])[0] + widen
    HB = tp["sB"] * OC.a_star_vec(c_tilde / tp["sB"])[0] + widen
    HC = np.full(b, s * OC.a_star(c) + widen)
    muA, muB = tp["muA"], tp["muB"]

    posA = np.zeros(b); posB = np.zeros(b); posC = np.zeros(b)
    pnlA = np.zeros(b); pnlB = np.zeros(b); pnlC = np.zeros(b)
    Xc = tp["X0"].copy(); PBc = tp["PB0"].copy()
    vA = (Xc - e * PBc) - muA
    vB = Xc - muB
    vC = Xc
    ch = c_tilde / 2.0
    rt = np.sqrt(1.0 - chi * chi) * np.sqrt(var_I)
    for _ in range(n_td):
        zz = rng.standard_normal((b, 2)) @ Lc.T
        Ij = chi * zz[:, 1] + rt * rng.standard_normal(b)
        Xc = Xc * ed + sigma * Ij
        PBc = PBc + sigma_B * zz[:, 0]
        nvA = (Xc - e * PBc) - muA
        nvB = Xc - muB
        nvC = Xc
        posA, pnlA = _step_arm(nvA, vA, posA, HA, pnlA, ch)
        posB, pnlB = _step_arm(nvB, vB, posB, HB, pnlB, ch)
        posC, pnlC = _step_arm(nvC, vC, posC, HC, pnlC, ch)
        vA, vB, vC = nvA, nvB, nvC
    m = {"A": float(pnlA.mean()), "B": float(pnlB.mean()), "C": float(pnlC.mean())}
    st = np.vstack([pnlA, pnlB, pnlC])
    C = np.cov(st)
    cov = {"AA": C[0, 0], "BB": C[1, 1], "CC": C[2, 2],
           "AB": C[0, 1], "AC": C[0, 2], "BC": C[1, 2]}
    return m, cov, b


def main():
    rng = np.random.default_rng(SEED)
    res = {"R1_semi_exact": [], "R2_direct": []}
    kappa, sigma = 1.0, 1.0

    print("=" * 92)
    print("(R1) SEMI-EXACT rate under the adiabatic hypothesis (H3): "
          "exact Phi, no trading Monte Carlo")
    print("=" * 92)
    cells = [
        # c,   chi,  Theta,  kappa_tau, kappa*Delta, sigma_B, n_rep
        (0.3, 0.0, 400.0, 100.0, 0.05, 1.0, 40000),
        (0.3, 0.0, 400.0, 400.0, 0.05, 1.0, 40000),
        (0.3, 0.0, 1600.0, 400.0, 0.05, 1.0, 20000),
        (0.3, 0.5, 400.0, 100.0, 0.05, 1.0, 40000),
        (0.3, 0.8, 400.0, 100.0, 0.05, 1.0, 40000),
        (1.0, 0.0, 400.0, 100.0, 0.05, 1.0, 40000),
        (3.0, 0.0, 400.0, 100.0, 0.05, 1.0, 40000),
        (0.3, 0.0, 400.0, 100.0, 1.00, 1.0, 40000),
        (0.3, 0.0, 400.0, 100.0, 0.05, 4.0, 40000),
    ]
    cache = {}
    for c, chi, Theta, ktau, kD, sB, n_rep in cells:
        key = (chi, Theta, kD, sB, n_rep)
        if key not in cache:
            cache[key] = train_stats(kappa, sigma, sB, chi, Theta / kappa, kD / kappa,
                                     n_rep, rng)
        st = cache[key]
        r, se, nbad = rate_semi_exact(st, c, ktau, kappa)
        r0, se0, _ = rate_semi_exact(st, c, ktau, kappa, arm="beta0")
        p = predicted(c, chi, Theta, ktau, kD)
        emp_short = 1.0 - r
        pred_short = 1.0 - p["R_over_oracle"]
        # control: the beta-KNOWN arm must reproduce OP1 attempt 1's A(c, kD)/Theta
        ctrl_emp, ctrl_pred = 1.0 - r0, p["shortfall_own"]
        row = {"c": c, "chi": chi, "Theta": Theta, "kappa_tau": ktau, "kappa_Delta": kD,
               "sigma_B": sB, "n_rep": n_rep, "R_over_oracle_emp": r, "se": se,
               "underflow_cells": nbad, "pred": p,
               "shortfall_emp": emp_short, "shortfall_pred": pred_short,
               "ratio": emp_short / pred_short,
               "control_beta_known_shortfall_emp": ctrl_emp,
               "control_beta_known_shortfall_pred": ctrl_pred,
               "control_ratio": ctrl_emp / ctrl_pred,
               "hedge_only_emp": emp_short - ctrl_emp,
               "hedge_only_pred": p["shortfall_static"] + p["shortfall_dynamic"],
               "hedge_only_ratio": (emp_short - ctrl_emp)
                                   / (p["shortfall_static"] + p["shortfall_dynamic"])}
        res["R1_semi_exact"].append(row)
        print(f"c={c:<4} chi={chi:+.1f} Theta={Theta:<6.0f} k*tau={ktau:<5.0f} k*D={kD:<5.2f} "
              f"sigB={sB:<3.0f}")
        print(f"    R/Pi* emp = {r:.6f} +- {se:.6f}    pred = {p['R_over_oracle']:.6f}")
        print(f"    total shortfall  emp {emp_short:.6f}  pred {pred_short:.6f}  ratio "
              f"{emp_short/pred_short:.4f}")
        print(f"      OP1 control (beta known)  emp {ctrl_emp:.6f}  pred {ctrl_pred:.6f}  "
              f"ratio {ctrl_emp/ctrl_pred:.4f}")
        print(f"      hedge-ratio only          emp {emp_short-ctrl_emp:.6f}  pred "
              f"{row['hedge_only_pred']:.6f}  ratio {row['hedge_only_ratio']:.4f}   "
              f"[static {p['shortfall_static']:.5f} + dyn {p['shortfall_dynamic']:.5f}]",
              flush=True)

    print()
    print("=" * 92)
    print("(R2) DIRECT trading Monte Carlo -- the only test of the adiabatic hypothesis (H3)")
    print("=" * 92)
    d_cells = [
        # c_tilde/s = c, chi, Theta, kappa_tau, kappa*Delta_train, dt_trade, n_rep
        (0.3, 0.0, 100.0, 100.0, 0.05, 0.005, 60000),
        (0.3, 0.0, 50.0, 100.0, 0.05, 0.005, 60000),
        (0.3, 0.5, 100.0, 100.0, 0.05, 0.005, 60000),
    ]
    s = sigma / np.sqrt(2.0 * kappa)
    for c, chi, Theta, ktau, kD, dtt, n_rep in d_cells:
        c_tilde = c * s
        m, cov, N = direct_trading(kappa, sigma, 1.0, chi, c_tilde, Theta / kappa,
                                   ktau / kappa, kD / kappa, dtt / kappa, n_rep, rng)
        tau = ktau / kappa
        Pi_t = kappa * s * OC.Pi_star(c)
        rA, rB, rC = m["A"] / tau / Pi_t, m["B"] / tau / Pi_t, m["C"] / tau / Pi_t
        seA = np.sqrt(cov["AA"] / N) / tau / Pi_t
        seB = np.sqrt(cov["BB"] / N) / tau / Pi_t
        seC = np.sqrt(cov["CC"] / N) / tau / Pi_t
        d_AB = (m["A"] - m["B"]) / tau / Pi_t
        se_AB = np.sqrt((cov["AA"] + cov["BB"] - 2 * cov["AB"]) / N) / tau / Pi_t
        d_BC = (m["B"] - m["C"]) / tau / Pi_t
        se_BC = np.sqrt((cov["BB"] + cov["CC"] - 2 * cov["BC"]) / N) / tau / Pi_t
        p = predicted(c, chi, Theta, ktau, kD)
        pred_AB = -(p["shortfall_static"] + p["shortfall_dynamic"])
        pred_BC = -p["shortfall_own"]
        row = {"c": c, "chi": chi, "Theta": Theta, "kappa_tau": ktau, "dt_trade": dtt,
               "n_rep": N, "R_A": rA, "R_B": rB, "R_C": rC,
               "se_A": seA, "se_B": seB, "se_C": seC,
               "A_minus_B": d_AB, "se_A_minus_B": se_AB, "pred_A_minus_B": pred_AB,
               "B_minus_C": d_BC, "se_B_minus_C": se_BC, "pred_B_minus_C": pred_BC,
               "pred": p}
        res["R2_direct"].append(row)
        print(f"c={c} chi={chi:+.1f} Theta={Theta:.0f} k*tau={ktau:.0f} dt={dtt} n={N}")
        print(f"    arm C (oracle)      R/Pi* = {rC:.5f} +- {seC:.5f}   "
              f"(1 - this = start-up + monitoring bias, common to all arms)")
        print(f"    arm B (beta known)  R/Pi* = {rB:.5f} +- {seB:.5f}")
        print(f"    arm A (full EG)     R/Pi* = {rA:.5f} +- {seA:.5f}")
        print(f"    B - C = {d_BC:+.5f} +- {se_BC:.5f}   pred (OP1 own) {pred_BC:+.5f}   "
              f"z = {(d_BC - pred_BC)/se_BC:+.2f}")
        print(f"    A - B = {d_AB:+.5f} +- {se_AB:.5f}   pred (hedge ratio) {pred_AB:+.5f}   "
              f"z = {(d_AB - pred_AB)/se_AB:+.2f}", flush=True)

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwritten: {OUT}")


if __name__ == "__main__":
    main()
