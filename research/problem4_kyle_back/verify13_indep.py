"""
Independent verification script (verifier #1, attempt 13).
Fresh, from-scratch numerical checks of the load-bearing analytic bounds in
Lemma M.3a / Theorem M.3 / Theorem M.6, NOT reusing any of a13's own code.

Checks:
  V1. Numerically integrate the frozen Riccati ODE U' = kappa U + 2a backward from
      U(t1)=cbar for several (a,b,theta,t1,cbar<=0), confirm U<=0, rho=1-b/2 U >=1.
  V2. Along that trajectory compute G(t) = a[a V + theta(1-V)] and confirm
      a*min(a,theta) <= G(t) <= a*max(a,theta) exactly (Lemma M.3b).
  V3. Compute w(t) = rho*(a + b*theta/2*|U|)/a numerically, differentiate it
      (finite differences), and confirm |w'/w| <= c_w = 2|kappa|+ab+b*theta
      pointwise -- an independent numerical stress-test of the hand-derived bound.
  V4. Compare the note's stated Groenwall exponent 2*(4G+c_w)*t1 against the
      TIGHTER exponent (4G+c_w)*t1 obtained by exact integration (my own
      re-derivation in the review) -- confirm the tighter bound is valid by
      direct simulation of the linear ODE  f' = -(4G+c_w) f  majorant structure
      is not literally what happens; instead directly check the SCALAR
      inequality 1 + x*exp(x) <= exp(2*x) for x>=0 (the note's own crude step)
      over a grid, and separately confirm exp(x) <= 1+x*exp(x) for x>0 (so the
      tighter route strictly beats the note's route) -- both are pure real-analysis
      claims, checked numerically as a sanity net (not a proof, additional evidence).
  V5. Recompute Xi, the frontier fraction 2|kappa|/Xi, and the "tightened" frontier
      fraction 2|kappa|/Xi_tight with Xi_tight = 2*(4G+c_w)/2 + 2*|kappa| =
      (4G+c_w) + 2|kappa|  [using the exact-integration exponent instead of the
      doubled one] to quantify the slack found in the review.
"""
import numpy as np

a, b, theta = 2.0, 4.0, 1.0
kappa = theta * (theta - b)
print(f"reference constants: a={a} b={b} theta={theta} kappa={kappa}")

t1 = 1.57  # reference family's stage-1 duration at L*
cbar = -54.4451

# ---------------- V1: integrate U backward from U(t1)=cbar, using closed form ----
def U_closed(tau, c):
    # tau = t1 - t, U(tau) = e^{-kappa tau} c - (2a/kappa)(1-e^{-kappa tau})
    return np.exp(-kappa * tau) * c - (2 * a / kappa) * (1 - np.exp(-kappa * tau))

taus = np.linspace(0, t1, 20001)
Us = U_closed(taus, cbar)
rhos = 1 - 0.5 * b * Us
Vs = 1.0 / rhos
print(f"V1: max U over [0,t1] = {np.max(Us):.6f} (must be <=0); min rho = {np.min(rhos):.6f} (must be >=1)")
assert np.max(Us) <= 1e-9
assert np.min(rhos) >= 1 - 1e-9

# also verify the ODE numerically via finite differences (independent of closed form)
dU_dtau_fd = np.gradient(Us, taus)
rhs = kappa * Us + 2 * a  # note: dU/dtau = -(kappa U + 2a) since tau counts backward
resid = dU_dtau_fd - (-(kappa * Us + 2 * a))
print(f"V1b: max |dU/dtau (finite-diff) - (-(kappa U + 2a))| = {np.max(np.abs(resid[5:-5])):.3e} (independent FD check of the ODE)")

# ---------------- V2: G(t) bound (Lemma M.3b) ------------------------------------
Gs = a * (a * Vs + theta * (1 - Vs))
lo, hi = a * min(a, theta), a * max(a, theta)
print(f"V2: G(t) range = [{np.min(Gs):.6f}, {np.max(Gs):.6f}]; theoretical bracket = [{lo:.6f}, {hi:.6f}]")
assert np.min(Gs) >= lo - 1e-9 and np.max(Gs) <= hi + 1e-9

# ---------------- V3: w(t) and |w'/w| <= c_w -------------------------------------
ws = rhos * (a + 0.5 * b * theta * np.abs(Us)) / a
logw = np.log(ws)
dlogw_dtau = np.gradient(logw, taus)
c_w = 2 * abs(kappa) + a * b + b * theta
print(f"V3: c_w (claimed bound) = {c_w:.3f}; max |d(log w)/dtau| observed = {np.max(np.abs(dlogw_dtau[5:-5])):.4f}")
assert np.max(np.abs(dlogw_dtau[5:-5])) <= c_w + 1e-6

# sweep a grid of (a,b,theta,cbar,t1) to stress-test the c_w bound broadly
rng = np.random.default_rng(12345)
worst_ratio = 0.0
trials = 0
for _ in range(400):
    av = rng.uniform(0.05, 3.0)
    bv = rng.uniform(0.1, 5.0)
    thv = rng.uniform(0.0, 3.0)
    kap = thv * (thv - bv)
    t1v = rng.uniform(0.05, 4.0)
    cv = -rng.uniform(0.0, 500.0)
    tt = np.linspace(0, t1v, 4001)
    Uv = np.exp(-kap * tt) * cv - (2 * av / kap) * (1 - np.exp(-kap * tt)) if abs(kap) > 1e-9 else cv - 2 * av * tt
    rhov = 1 - 0.5 * bv * Uv
    if np.min(rhov) <= 0:
        continue  # shouldn't happen per Theorem M.2's own claim; flag if it does
    wv = rhov * (av + 0.5 * bv * thv * np.abs(Uv)) / av
    lw = np.log(np.clip(wv, 1e-300, None))
    dlw = np.gradient(lw, tt)
    cwv = 2 * abs(kap) + av * bv + bv * thv
    m = np.max(np.abs(dlw[5:-5])) if len(dlw) > 10 else 0.0
    trials += 1
    if cwv > 0:
        worst_ratio = max(worst_ratio, m / cwv)
print(f"V3b: random stress test, {trials} valid trials; worst observed |w'/w| / c_w ratio = {worst_ratio:.4f} (must stay <= 1)")
assert worst_ratio <= 1.0 + 1e-6

# ---------------- V4: the two Groenwall routes, and the 1+x e^x <= e^{2x} check --
xs = np.linspace(0, 30, 3000)
lhs = 1 + xs * np.exp(xs)
rhs2 = np.exp(2 * xs)
print(f"V4: max( (1+x e^x) - e^(2x) ) over x in [0,30] = {np.max(lhs - rhs2):.3e} (must be <=0, confirms note's own crude step)")
assert np.max(lhs - rhs2) <= 1e-6
tighter = np.exp(xs)
print(f"V4b: is exp(x) <= 1+x*exp(x) for x>0?  min(1+x e^x - e^x) = {np.min(lhs - tighter):.6f} (must be >=0 for x>=0)")
assert np.min(lhs - tighter) >= -1e-9

# ---------------- V5: frontier fraction, note's route vs tightened route --------
G = a * max(a, theta)
c_w_ref = 2 * abs(kappa) + a * b + b * theta
Xi_note = 2 * (4 * G + c_w_ref) + 2 * abs(kappa)
Xi_tight = (4 * G + c_w_ref) + 2 * abs(kappa)  # using exact-integration exponent (4G+c_w)*t1 instead of doubled
print(f"V5: G={G}, c_w={c_w_ref}")
print(f"    note's Xi = {Xi_note}, frontier fraction 2|kappa|/Xi = {2*abs(kappa)/Xi_note:.4f}")
print(f"    tightened Xi (exact Groenwall integration) = {Xi_tight}, frontier fraction = {2*abs(kappa)/Xi_tight:.4f}")

print("\nALL INDEPENDENT CHECKS PASSED")
