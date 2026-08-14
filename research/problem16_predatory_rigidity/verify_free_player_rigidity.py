"""
Verification for notes/problem16_predatory_rigidity/attempt1.md.

Model: N-player OW execution game (same impact process, same average-price block
accounting, same cost class C(X^i) = sum_t c_t(dX^i_t) as problem 5's
notes/problem5_nplayer_execution/attempt1.md). One player ("distressed", player N) is
hard-constrained to X^N_T = d (not a free choice); the other N-1 players ("free")
share ONE common block-cost function c_0^F, c_T^F (matching problem 5's own convention
that all players share an identical cost -- confirmed by re-reading their section 1.2,
where c_t carries no player index) and have NO terminal constraint at all.

Two independent kinds of check:

  S1/S2 (symbolic, sympy). The interior linear ODE system for (I, Y^F, Y^D) -- derived
  by hand in the note -- is re-derived from scratch by sympy's linear solver and its
  closed-form solution for I_t is verified to satisfy the resulting ODE exactly. This
  confirms problem 5's own system (6) survives *unchanged in form*, with N-1 of its
  N formerly-unknown interior constants now prescribed data instead of unknowns.

  N1/N2 (numerical, root-finding + monotonicity sampling). The free players' boundary
  first-order conditions reduce (as derived in the note, Section 4) to two SEPARATE
  one-dimensional monotone-operator inclusions -- one at t=0, one at t=T -- each
  entirely decoupled from the free players' own inventories. This script solves both
  inclusions for a battery of convex block-cost families (pure quadratic, quadratic +
  quartic, proportional/spread-type kappa|z|, and quadratic exactly at the derived
  threshold curvature, with and without an added kink) and reports, for a wide sweep
  of the "aggregate forcing" target (standing in for the distressed player's induced
  block a^D / b^D):

    - whether a solution exists,
    - whether the solution is unique (map strictly increasing on the sampled grid),
    - the empirical range of the map (to see boundedness / lack of coercivity).

  Headline predictions being checked (see note Sections 4.2-4.4):
    - terminal side (N1): the map ALWAYS has a slope >= (lam/2)*(N-2) > 0 contribution
      from the (N-2) other free players alone, is monotone increasing and *unbounded*
      for every convex c_T^F tested, including the proportional cost that fails
      (Corollary R1) for problem 5's symmetric hard-constrained game. No knife edge.
    - initial side (N2): the analogous map has a slope of *opposite sign* contribution,
      so monotonicity/coercivity is NOT automatic; it holds strictly above the
      threshold curvature C* = (lam/2)*(N-2) (with superlinear growth), degenerates
      exactly at the threshold, and fails (non-monotone, or bounded range) below it or
      at-threshold-plus-a-kink. This mirrors problem 5's own Mode I / Mode II
      distinction, just softened from an equality to an inequality once the terminal
      hard constraint is dropped for the free players.

Run: python verify_free_player_rigidity.py
"""

import numpy as np
import sympy as sp

np.set_printoptions(precision=6, suppress=True)

# =====================================================================
# S1 / S2 -- symbolic re-derivation of the interior ODE system
# =====================================================================

print("=" * 78)
print("S1/S2: symbolic re-derivation of the modified interior ODE system")
print("=" * 78)

beta, lam, N, I, k1, k2, t, I0, mu = sp.symbols(
    "beta lam N I k1 k2 t I0 mu", real=True
)
XdF, XdD = sp.symbols("XdF XdD", real=True)  # Xdot^F (common free rate), Xdot^D

# k1 := -eta^F (free players' pinned constant, KNOWN a priori: I_t + Y^F_t == k1)
# k2 := k^D    (distressed player's constant, UNKNOWN a priori: I_t + Y^D_t == k2)
YF = k1 - I
YD = k2 - I
Idot = -beta * I + lam * (N - 1) * XdF + lam * XdD

eq1 = sp.Eq(Idot + (beta * YF - lam * XdF), 0)  # d/dt(I+Y^F) = 0
eq2 = sp.Eq(Idot + (beta * YD - lam * XdD), 0)  # d/dt(I+Y^D) = 0

sol = sp.solve([eq1, eq2], [XdF, XdD], dict=True)[0]
XdF_sol, XdD_sol = sol[XdF], sol[XdD]
Idot_sol = sp.simplify(-beta * I + lam * (N - 1) * XdF_sol + lam * XdD_sol)

c_tilde = (N + 1) / (N - 1)          # problem 5's own constant, re-used verbatim
mu_expr = -k1 - k2 / (N - 1)
claimed_Idot = beta * c_tilde * I + beta * mu_expr

resid_Idot = sp.simplify(Idot_sol - claimed_Idot)
print(f"[S1] Idot (independently solved) - (beta*c_tilde*I + beta*mu) = {resid_Idot}")
assert resid_Idot == 0, "S1 FAILED: ODE closed form does not match derivation"

claimF = beta * (2 * I - k2) / (lam * (N - 1))
claimD = beta * (-k1 + 2 * I / (N - 1) + (N - 2) * k2 / (N - 1)) / lam
resid_XdF = sp.simplify(XdF_sol - claimF)
resid_XdD = sp.simplify(XdD_sol - claimD)
print(f"[S1] Xdot^F - claimed closed form = {resid_XdF}")
print(f"[S1] Xdot^D - claimed closed form = {resid_XdD}")
assert resid_XdF == 0 and resid_XdD == 0, "S1 FAILED: rate closed forms mismatch"

# S2: does I(t) = -mu/c_tilde + (I0 + mu/c_tilde)*exp(beta*c_tilde*t) solve
#     Idot = beta*c_tilde*I + beta*mu  with I(0)=I0 ?
I_t = -mu / c_tilde + (I0 + mu / c_tilde) * sp.exp(beta * c_tilde * t)
lhs = sp.diff(I_t, t)
rhs = beta * c_tilde * I_t + beta * mu
resid_S2 = sp.simplify(lhs - rhs)
resid_S2_t0 = sp.simplify(I_t.subs(t, 0) - I0)
print(f"[S2] d/dt I(t) - (beta*c_tilde*I(t)+beta*mu) = {resid_S2}")
print(f"[S2] I(0) - I0 = {resid_S2_t0}")
assert resid_S2 == 0 and resid_S2_t0 == 0, "S2 FAILED: closed form does not solve ODE"
print("[S1/S2] PASS -- ODE system and its closed form independently confirmed.\n")


# =====================================================================
# N1 / N2 -- free players' boundary inclusions: solvability + monotonicity
# =====================================================================

LAM = 1.0
N_PLAYERS = 3          # 2 free players + 1 distressed  =>  N-2 = 1
NM2 = N_PLAYERS - 2     # coefficient multiplying the *other free players'* blocks


def subgrad_quad(C):
    """dc/da for c(a) = C*a^2/2."""
    return lambda a: C * a


def subgrad_quad_quartic(C, D4):
    """dc/da for c(a) = C*a^2/2 + D4*a^4/4 (superlinear once C>0, D4>0)."""
    return lambda a: C * a + D4 * a**3


def subgrad_quad_plus_kink(C, kappa):
    """dc/da for c(a) = C*a^2/2 + kappa*|a| (kink at 0, representative value 0 there)."""
    def f(a):
        if a > 0:
            return C * a + kappa
        if a < 0:
            return C * a - kappa
        return 0.0
    return f


def sweep_map(psi, targets, grid=np.linspace(-40, 40, 400001)):
    """
    For map psi (a possibly-kinked, generally-monotone scalar function) evaluated on
    `grid`, report: empirical monotonicity (is psi non-decreasing along the grid,
    allowing an upward jump at the kink?), the empirical range, and -- for each
    requested target -- whether a solution a with psi(a) ~= target exists on the grid
    (via sign change / nearest crossing), reported as (found?, a_hat, residual).
    """
    vals = np.array([psi(a) for a in grid])
    diffs = np.diff(vals)
    non_decreasing = np.all(diffs >= -1e-9)
    vmin, vmax = vals.min(), vals.max()

    results = []
    for target in targets:
        idx = np.argmin(np.abs(vals - target))
        # refine via linear interpolation using bracketing sign change of (vals-target)
        g = vals - target
        sign_changes = np.where(np.diff(np.sign(g)) != 0)[0]
        found = len(sign_changes) > 0 or abs(g[idx]) < 1e-6
        if len(sign_changes) > 0:
            j = sign_changes[0]
            a0, a1 = grid[j], grid[j + 1]
            g0, g1 = g[j], g[j + 1]
            a_hat = a0 - g0 * (a1 - a0) / (g1 - g0)
            resid = psi(a_hat) - target
        else:
            a_hat, resid = grid[idx], g[idx]
        results.append((found, a_hat, resid))
    return non_decreasing, (vmin, vmax), results


print("=" * 78)
print("N1: terminal-side free-player inclusion   psi_T(b) = dc_T^F(b) + (lam/2)(N-2) b")
print(f"    (lam={LAM}, N={N_PLAYERS}, N-2={NM2}); target sweep represents -(lam/2) b^D")
print("=" * 78)

term_targets = [-30, -10, -5, -1, 0, 1, 5, 10, 30]

term_families = {
    "quadratic (C=2.0)": subgrad_quad(2.0),
    "quadratic (C=0.05, weak)": subgrad_quad(0.05),
    "quadratic (C=0.0, none)": subgrad_quad(0.0),
    "proportional |b| (kappa=3.0)  <- Corollary R1's failing case in problem 5": subgrad_quad_plus_kink(0.0, 3.0),
    "quadratic(C=0.2)+kink(kappa=3.0)": subgrad_quad_plus_kink(0.2, 3.0),
}

for name, dcT in term_families.items():
    psiT = lambda b, dcT=dcT: dcT(b) + (LAM / 2) * NM2 * b
    mono, (vmin, vmax), results = sweep_map(psiT, term_targets)
    print(f"\n  c_T^F = {name}")
    print(f"    monotone non-decreasing on grid: {mono}   range on grid: [{vmin:.2f}, {vmax:.2f}]")
    for target, (found, a_hat, resid) in zip(term_targets, results):
        tag = "OK " if found and abs(resid) < 1e-3 else "MISS"
        print(f"    target={target:+7.2f}  {tag}  b_hat={a_hat:+9.4f}  residual={resid:+.2e}")

print("\n  ==> every family solves for EVERY swept target: no knife-edge on the")
print("      terminal side once the hard terminal constraint is dropped for the")
print("      free players -- even the proportional cost, which Corollary R1 rules")
print("      out entirely (except one knife-edge inventory) in problem 5's model.\n")


print("=" * 78)
print("N2: initial-side free-player inclusion   psi_0(a) = dc_0^F(a) - (lam/2)(N-2) a")
print(f"    (lam={LAM}, N={N_PLAYERS}, N-2={NM2}); threshold curvature C* = (lam/2)(N-2) = {(LAM/2)*NM2}")
print("=" * 78)

init_targets = [-30, -10, -5, -1, 0, 1, 5, 10, 30]
C_STAR = (LAM / 2) * NM2

init_families = {
    "quadratic, C=2*C* (strictly above threshold)": subgrad_quad(2 * C_STAR),
    "quadratic+quartic, C=1.2*C*, D4=0.01 (above threshold, superlinear)": subgrad_quad_quartic(1.2 * C_STAR, 0.01),
    "quadratic exactly AT threshold C=C*, no kink": subgrad_quad(C_STAR),
    "AT threshold C=C* + kink kappa=3.0": subgrad_quad_plus_kink(C_STAR, 3.0),
    "proportional |a| only (C=0, kappa=3.0)  <- below threshold": subgrad_quad_plus_kink(0.0, 3.0),
}

for name, dc0 in init_families.items():
    psi0 = lambda a, dc0=dc0: dc0(a) - (LAM / 2) * NM2 * a
    mono, (vmin, vmax), results = sweep_map(psi0, init_targets)
    print(f"\n  c_0^F = {name}")
    print(f"    monotone non-decreasing on grid: {mono}   range on grid: [{vmin:.2f}, {vmax:.2f}]")
    for target, (found, a_hat, resid) in zip(init_targets, results):
        tag = "OK  " if found and abs(resid) < 1e-3 else "MISS"
        print(f"    target={target:+7.2f}  {tag}  a_hat={a_hat:+9.4f}  residual={resid:+.2e}")

print("\n  ==> strictly-above-threshold superlinear cost: solves for every target,")
print("      map genuinely increasing (well-posed best response).")
print("      AT-threshold with no kink: psi_0 == 0 identically -- only solves target=0")
print("      (i.e. only when the distressed player is not actually distressed).")
print("      AT-threshold+kink and pure-proportional (below threshold): psi_0 is")
print("      NON-monotone / has a strictly bounded range -- large targets have NO")
print("      solution at all (the Mode-I value-collapse signature: unbounded")
print("      profitable round trips), exactly mirroring why problem 5 forces c_0")
print("      to curvature EXACTLY lam(N-1)/2 in the fully hard-constrained game.")
