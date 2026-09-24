"""
Problem 23 -- shared machinery for the nonlinear simultaneous price/order-flow
identification attempt.

Structural system (deviations from a reference fixed point (f0, r0), so the
model is written in x = f - f0, y = r - r0 with phi(0) = psi(0) = 0):

    y = phi(x) + h * eta_r        (price/return equation: impact of order flow x on
                                    return y, local impact function phi, shock scale h)
    x = psi(y) + h * eta_f        (order-flow equation: response of order flow x to
                                    contemporaneous return y, local response psi)

phi(x) = b*x + p*x**2  (truncated to exactly quadratic -- see note for why this is
                         an exact, not approximate, choice for the numerical check)
psi(y) = c*y + q*y**2

eta_r, eta_f are independent, mean-zero shocks with regime-dependent variances
(tau_r2, tau_f2) and third moments (mu3_r, mu3_f). h is a common shock-scale
parameter; sending h -> 0 is the "local/small-shock" regime the attempt note's
perturbation theorem is about.

This module provides:
  - moment-table expectation calculus (exact, via sympy) for E[.] of polynomials
    in independent mean-zero eta_r, eta_f -- used by exp1 (symbolic check).
  - a numeric fixed-point solver for the *exact* (not perturbative) nonlinear
    system, and Monte Carlo regime-covariance estimation -- used by exp2.
"""
import numpy as np


# ----------------------------------------------------------------------------
# Exact fixed-point solver for the nonlinear simultaneous system
# ----------------------------------------------------------------------------
def solve_fixed_point(b, p, c, q, eps_r, eps_f, tol=1e-12, maxit=60):
    """
    Solve, for arrays eps_r, eps_f (elementwise, vectorised over Monte Carlo draws):
        y = b*x + p*x**2 + eps_r
        x = c*y + q*y**2 + eps_f
    for (x, y), given |b*c| < 1 (local contraction / stability condition).

    Solved by damped Newton's method on the single-variable residual
        G(x) = x - [c*Y + q*Y**2 + eps_f],   Y = Y(x) = b*x + p*x**2 + eps_r
        G'(x) = 1 - c*Y' - 2*q*Y*Y',          Y'(x) = b + 2*p*x
    starting from the O(h) linear (Rigobon) solution x0 = (c*eps_r+eps_f)/(1-b*c),
    which is already correct to leading order in the shock scale, so Newton's
    quadratic local convergence applies robustly across essentially the whole
    Monte Carlo sample even with sizeable curvature (p,q). Plain (undamped)
    Picard fixed-point iteration was tried first and diverges/overflows for a
    non-negligible tail of large draws (a quadratic map is not a global
    contraction) -- Newton from the linear-order initial guess fixes this.

    A tiny minority of extreme-tail draws can still fail to converge to
    tolerance (rare, and by construction lie outside the local/small-shock
    regime the theorem describes); these are flagged via the returned mask
    and excluded from moment estimation, with the excluded fraction reported.
    """
    eps_r = np.asarray(eps_r, dtype=np.float64)
    eps_f = np.asarray(eps_f, dtype=np.float64)
    gamma = 1.0 - b * c
    x = (c * eps_r + eps_f) / gamma  # leading-order (O(h)) initial guess

    for _ in range(maxit):
        Y = b * x + p * x**2 + eps_r
        Yp = b + 2 * p * x
        G = x - (c * Y + q * Y**2 + eps_f)
        Gp = 1 - c * Yp - 2 * q * Y * Yp
        # guard against near-zero derivative (extremely rare)
        Gp_safe = np.where(np.abs(Gp) < 1e-10, np.sign(Gp) * 1e-10 + 1e-10, Gp)
        step = G / Gp_safe
        x = x - step
        if np.max(np.abs(step)) < tol:
            break

    y = b * x + p * x**2 + eps_r
    resid_check = x - (c * y + q * y**2 + eps_f)
    converged = np.abs(resid_check) < 1e-6
    return x, y, resid_check, converged


def regime_moments_mc(b, p, c, q, h, tau_r2, tau_f2, shock_family, n=4_000_000, seed=0):
    """
    Monte Carlo estimate of Var(x), Cov(x,y), Var(y) in one regime with shock
    scale h and per-shock variances (tau_r2, tau_f2), using a specified
    zero-mean shock family ('gaussian' = symmetric, mu3=0 exactly by symmetry;
    'skew' = a shifted/scaled gamma, asymmetric, mu3 != 0).

    Returns dict with sample moments plus the *realised* (tau_r2, tau_f2, mu3_r, mu3_f)
    of the underlying eta_r, eta_f draws (checked against nominal targets), so
    that exp2 can compare against the closed-form prediction using the *actual*
    realised third moments rather than only their theoretical target values.
    """
    rng = np.random.default_rng(seed)

    def draw(n_, var_, family):
        if family == "gaussian":
            return rng.normal(0.0, np.sqrt(var_), size=n_)
        elif family == "skew":
            # Standardised Gamma(k=2) shifted to mean 0, scaled to the target
            # variance. Skewness of Gamma(k) is 2/sqrt(k); k=2 -> skew ~1.414,
            # a clearly non-trivial, exactly-known-in-closed-form asymmetry.
            k = 2.0
            g = rng.gamma(shape=k, scale=1.0, size=n_)
            g0 = (g - k) / np.sqrt(k)  # mean 0, var 1
            return g0 * np.sqrt(var_)
        else:
            raise ValueError(family)

    eta_r = draw(n, tau_r2, shock_family)
    eta_f = draw(n, tau_f2, shock_family)
    eps_r = h * eta_r
    eps_f = h * eta_f

    x, y, resid, converged = solve_fixed_point(b, p, c, q, eps_r, eps_f)
    n_excluded = int(np.sum(~converged))
    if n_excluded:
        eta_r, eta_f = eta_r[converged], eta_f[converged]
        x, y = x[converged], y[converged]
        resid = resid[converged]
    max_resid = float(np.max(np.abs(resid))) if resid.size else float("nan")

    out = {
        "n": n,
        "n_excluded_nonconverged": n_excluded,
        "excluded_fraction": n_excluded / n,
        "h": h,
        "b": b, "p": p, "c": c, "q": q,
        "tau_r2_target": tau_r2, "tau_f2_target": tau_f2,
        "tau_r2_realised": float(np.var(eta_r)),
        "tau_f2_realised": float(np.var(eta_f)),
        "mu3_r_realised": float(np.mean(eta_r**3)),
        "mu3_f_realised": float(np.mean(eta_f**3)),
        "max_fixed_point_residual": max_resid,
        "Var_x": float(np.var(x)),
        "Var_y": float(np.var(y)),
        "Cov_xy": float(np.cov(x, y)[0, 1]),
        "Ex": float(np.mean(x)),
        "Ey": float(np.mean(y)),
    }
    return out


# ----------------------------------------------------------------------------
# Closed-form perturbative predictions (from the hand derivation in the attempt
# note), used as the target that both the symbolic check (exp1) and the Monte
# Carlo check (exp2) are compared against.
# ----------------------------------------------------------------------------
def linear_ITH_covariance(b, c, tau_r2, tau_f2):
    """Rigobon (2003) classical linear-SVAR-ITH reduced-form covariance matrix,
    i.e. the exact O(h^2) coefficient Sigma^{(1)} of the nonlinear system's
    regime covariance matrix as h -> 0."""
    gamma = 1.0 - b * c
    var_y1 = (tau_r2 + b**2 * tau_f2) / gamma**2
    var_x1 = (c**2 * tau_r2 + tau_f2) / gamma**2
    cov_xy1 = (c * tau_r2 + b * tau_f2) / gamma**2
    return {"Var_x1": var_x1, "Var_y1": var_y1, "Cov_x1y1": cov_xy1}


def cubic_ITH_coefficient_cov_xy(b, c, p, q, mu3_r, mu3_f):
    """
    Closed-form O(h^3) coefficient of Cov(x,y), derived by hand (see attempt
    note Sec 3): C3 = Cov(x1,y2) + Cov(x2,y1), with
        C3 = [ (2*p*c**3 + q*(1+b*c)) * mu3_r + (p*(1+b*c) + 2*b**3*q) * mu3_f ] / gamma**4
    """
    gamma = 1.0 - b * c
    term_r = (2 * p * c**3 + q * (1 + b * c)) * mu3_r
    term_f = (p * (1 + b * c) + 2 * b**3 * q) * mu3_f
    return (term_r + term_f) / gamma**4


def cubic_ITH_coefficient_var_x(b, c, p, q, mu3_r, mu3_f):
    """Closed-form O(h^3) coefficient of Var(x) = 2*Cov(x1,x2), derived by hand:
        2*Cov(x1,x2) = 2*[ (p*c**4 + q*c) * mu3_r + (p*c + q*b**2) * mu3_f ] / gamma**4
    """
    gamma = 1.0 - b * c
    term_r = (p * c**4 + q * c) * mu3_r
    term_f = (p * c + q * b**2) * mu3_f
    return 2.0 * (term_r + term_f) / gamma**4
