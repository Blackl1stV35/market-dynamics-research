"""
Attempt 9 -- direct numerical test of Theorem 5.1's dichotomy (attempt 8, Section 5).

BACKGROUND.  Attempt 7 exhibits an admissible coefficient family (Theta=2, L1=4,
a=2, b=4, theta=1, wavenumber k=1.4) whose Markov decoupling field blows up at a
finite horizon tau* ~ 3.07 (Theorem 5.2).  Attempt 8 Theorem 2.4 shows this is a
non-existence result in EVERY solution class (Markov or not).  Attempt 8's own
Theorem 5.1 (Section 5.2) proves: failure of the field on [t,T] means EITHER
  (i)  the homogeneous linear system K_t = {(H4)-solutions of (F)+(B+-) with
       e_t = 0, terminal 0} is NONTRIVIAL  -- genuine multiplicity, OP-A false
       for that family --  OR
  (ii) the inhomogeneous problem (e_t = x != 0) is unsolvable in the class --
       a technical non-existence artefact carrying NO information about
       equilibrium uniqueness.
Section 5.3 notes the finite-dimensional (ODE) analogue of this always resolves
as (i) (Riccati blow-up = conjugate point = nontrivial kernel, by finite-dim
linear algebra / the Fredholm alternative for square matrices).  Section 5.4
gives one piece of *heuristic* evidence for (ii) (the forward flow explodes).
Neither is a proof; deciding which branch holds for the ACTUAL infinite-
dimensional operator here is flagged in attempt 8 Section 8 as "scoped and not
attempted": the natural object is the smallest singular value of the
discretised linear map on the non-recombining path tree, which is
2*(2^n-1)-dimensional and was never computed.

THIS SCRIPT computes exactly that object -- for a REDUCED, exact sub-problem
that removes the main obstruction to feasibility (dimension).

THE REDUCTION (proved in attempt9_conjugate_point.md, Theorem R.1).  Attempt 7's
own explicit family (Lemma 5.1) is staged: on [t1,T] the coefficients beta, theta
stay the SAME constants as on [t, t1], and abar freezes to abar_2(B_{t1}) -- an
F_{t1}-measurable RANDOM CONSTANT, built so that the Markov field's boundary data
at t1 is the manufactured profile V_0(x) = v0*(1+eta*cos(k*x)).  Conditionally on
F_{t1} = x1, stage 2's coefficients are literally deterministic constants
(abar_2(x1) >= 0, beta = b >= 0), so attempt 2's Theorem A (deterministic-
coefficient rigidity, ALL horizons, no smallness) applies pathwise on [t1, T]:
conditionally on F_{t1}, the ONLY solution of the (H4)-class homogeneous problem
on [t1,T] is the FROZEN field itself (a closed form, attempt 7 Section 2.2):
  U_F(x1) = -2*(1/V_0(x1) - 1) / b,   W_F(x1) = 0.
Hence testing K_t for t < t1 reduces EXACTLY to testing the homogeneous problem
on [t, t1] ALONE, with coefficients the TRUE deterministic constants (a, b,
theta) of stage 1, and a *feedback* (not zero) terminal condition at t1:
  delta_Y(t1) = U_F(B_{t1}) * e(t1),   sigma_Y(t1) = 0.
This cuts the required tree duration from tau* (~3.07) to tau* - tau2
(~1.4 to 1.6 depending on the (v0, eta, tau2) choice), which is the difference
between an infeasible tree (2^30+ nodes) and a feasible one (2^8 .. 2^12 nodes).

WHAT THE SCRIPT DOES
  1. Builds the exact closed-form boundary data U_F(x), W_F(x)=0 at t1 from
     attempt 7 Lemma 5.1's V_0 profile.
  2. Builds the FULL discretised linear operator M for the stage-1 homogeneous
     problem (unknowns: (dY_k, sY_k) at every interior tree node, k=0..n-1;
     dimension 2*(2^n - 1)) on a non-recombining tree of duration L = tau_test,
     with the one-step circularity at the leaf transition (dd_{n-1} depends on
     dY_n which depends on e_n which depends on dd_{n-1}) resolved in closed
     form (see `leaf_step`).
  3. Computes the smallest singular value of M by dense SVD, for a ladder of L
     sweeping across the reduced blow-up point L* = tau* - tau2, and a ladder
     of tree depths n, exactly mirroring how attempt 8's own E1-E4 report
     convergence.
  4. A control: eta = 0 (x-independent boundary => truly deterministic
     coefficients throughout, i.e. Theorem A's own hypothesis satisfied on the
     WHOLE interval [t, T]) must show sigma_min bounded well away from 0 for
     every L -- this is attempt 2 Theorem A itself, and is the correctness
     check on the harness.
"""
import numpy as np
import time

np.seterr(over='ignore', invalid='ignore', divide='ignore')

# ============================================================ the path tree
# (same construction as a8_uniqueness.py's PathTree, reproduced standalone)


class PathTree:
    def __init__(self, T, n):
        self.T, self.n = T, n
        self.dt = T / n
        self.sq = np.sqrt(self.dt)
        self.B = [np.zeros(1)]
        for k in range(n):
            b = self.B[k]
            bu, bd = b + self.sq, b - self.sq
            nb = np.empty(2 * len(b))
            nb[0::2], nb[1::2] = bd, bu
            self.B.append(nb)

    @staticmethod
    def up(arr_next):
        return arr_next[0::2], arr_next[1::2]

    @classmethod
    def cond_mean(cls, arr_next):
        d, u = cls.up(arr_next)
        return 0.5 * (d + u)

    def cond_z(self, arr_next):
        d, u = self.up(arr_next)
        return 0.5 * (u - d) / self.sq


# =============================================== attempt 7 Lemma 5.1 boundary

def frozen_field(x, v0, eta, k, b):
    """U_F(x), W_F(x)=0: the closed-form frozen Riccati field at t1, from
    V0(x) = v0*(1+eta*cos(k x)), rho0 = 1/V0, U_F = -2*(rho0-1)/b."""
    V0 = v0 * (1.0 + eta * np.cos(k * x))
    rho0 = 1.0 / V0
    UF = -2.0 * (rho0 - 1.0) / b
    return UF, V0


# ===================================== stage-1 forward flow, with closed-form
# ===================================== resolution of the leaf circularity


def leaf_step(e_parent, x_up, x_down, a, b, theta, kappa, dt, v0, eta, k):
    """One (n-1 -> n) step with the FEEDBACK boundary dY_n = U_F(x) e_n,
    sY_n = 0, solved in closed form (see module docstring / the note's
    Theorem R.2 for the derivation):

      mu       = e_parent * (1 - kappa*dt)             [drift-only half-step;
                                                          ss_{n-1} == 0 always
                                                          since sY_n == 0]
      dd       = DeltaU * mu / (2 sqrt(dt) (1 - (b/2) SigmaU / 2))
      e_up/dn  = mu +/- (b/2) dd sqrt(dt)
      dY_n     = U_F(x) e_n     (at each child)
      sY_n     = 0

    Returns e_up, e_down, dY_up, dY_down (sY_up = sY_down = 0).
    """
    UF_up, _ = frozen_field(x_up, v0, eta, k, b)
    UF_dn, _ = frozen_field(x_down, v0, eta, k, b)
    mu = e_parent * (1.0 - kappa * dt)
    dU = UF_up - UF_dn
    sU = UF_up + UF_dn
    b2 = 0.5 * b
    denom = 1.0 - b2 * sU / 2.0
    dd = dU * mu / (2.0 * np.sqrt(dt) * denom)
    e_up = mu + b2 * dd * np.sqrt(dt)
    e_dn = mu - b2 * dd * np.sqrt(dt)
    dY_up = UF_up * e_up
    dY_dn = UF_dn * e_dn
    return e_up, e_dn, dY_up, dY_dn


def build_M(tree, a, b, theta, v0, eta, k, batch=64):
    """Dense matrix of the linear map
        x = {(dY_k, sY_k)}_{k=0}^{n-1}  |->  residual vector (same shape),
    where the residual at level k, node i is
        dY_k[i] - cond_mean(dY_{k+1})[i] - a*(ss_k[i] - 2 e_k[i])*dt   (for k<n-1)
        sY_k[i] - cond_mean(sY_{k+1})[i] - a*dd_k[i]*dt                (for k<n-1)
    and at k = n-1 uses `leaf_step`'s closed form instead of a free level n.
    e is built forward from e_0 = 0 using dd_j = cond_z(dY_{j+1}),
    ss_j = cond_z(sY_{j+1}) for j < n-1, and leaf_step's dd_{n-1} for j=n-1.
    This is exactly the discretisation of the homogeneous problem K_t (attempt
    8 Def./Thm 5.1) for stage 1 of the reduced family.  Kernel of M (up to
    discretisation) <-> genuine multiplicity; M invertible with sigma_min
    bounded away from 0 <-> rigidity survives discretely.
    """
    n = tree.n
    dt, sq = tree.dt, tree.sq
    kappa = theta * (theta - b)
    sizes = [2 ** kk for kk in range(n)]  # k = 0..n-1
    offsets = np.cumsum([0] + sizes)      # dY-block starts; sY-block mirrors, offset by total
    ntot = offsets[-1]
    dim = 2 * ntot

    def apply(xvec_batch):
        """xvec_batch: (dim, m) array of m input vectors. Returns (dim, m) residuals."""
        m = xvec_batch.shape[1]
        dY = [None] * n
        sY = [None] * n
        for kk in range(n):
            lo, hi = offsets[kk], offsets[kk + 1]
            dY[kk] = xvec_batch[lo:hi, :]                     # (2^kk, m)
            sY[kk] = xvec_batch[ntot + lo: ntot + hi, :]
        # forward pass for e (levels 0..n-1), batched over m
        e = [None] * n
        e[0] = np.zeros((1, m))
        dd = [None] * n
        ss = [None] * n
        for kk in range(n - 1):
            dd[kk] = tree.cond_z(dY[kk + 1])   # (2^kk, m)
            ss[kk] = tree.cond_z(sY[kk + 1])
            down = e[kk] * (1.0 - kappa * dt) - 0.5 * theta * b * ss[kk] * dt - 0.5 * b * dd[kk] * sq
            up = e[kk] * (1.0 - kappa * dt) - 0.5 * theta * b * ss[kk] * dt + 0.5 * b * dd[kk] * sq
            nxt = np.empty((2 ** (kk + 1), m))
            nxt[0::2, :], nxt[1::2, :] = down, up
            e[kk + 1] = nxt
        # last step (n-1 -> n) via the closed-form leaf boundary
        x_leaf = tree.B[n]                          # (2^n,)
        x_down, x_up = tree.up(x_leaf)               # each (2^(n-1),)
        e_up, e_dn, dYn_up, dYn_dn = leaf_step(
            e[n - 1], x_up[:, None], x_down[:, None], 0.0, b, theta, kappa, dt, v0, eta, k)
        UFup, _ = frozen_field(x_up, v0, eta, k, b)
        UFdn, _ = frozen_field(x_down, v0, eta, k, b)
        dd[n - 1] = ((dYn_up - dYn_dn) / (2.0 * sq))
        ss[n - 1] = np.zeros_like(dd[n - 1])         # sY_n == 0 identically
        dYn_mean = 0.5 * (dYn_up + dYn_dn)           # cond_mean(dY_n)
        sYn_mean = np.zeros_like(dYn_mean)           # cond_mean(sY_n) = 0
        # residuals, all levels k = 0..n-1
        res_dY = [None] * n
        res_sY = [None] * n
        for kk in range(n - 1):
            res_dY[kk] = dY[kk] - tree.cond_mean(dY[kk + 1]) - 0.0 * dt \
                - a * (ss[kk] - 2.0 * e[kk]) * dt
            res_sY[kk] = sY[kk] - tree.cond_mean(sY[kk + 1]) - a * dd[kk] * dt
        res_dY[n - 1] = dY[n - 1] - dYn_mean - a * (ss[n - 1] - 2.0 * e[n - 1]) * dt
        res_sY[n - 1] = sY[n - 1] - sYn_mean - a * dd[n - 1] * dt
        out = np.empty((dim, m))
        for kk in range(n):
            lo, hi = offsets[kk], offsets[kk + 1]
            out[lo:hi, :] = res_dY[kk]
            out[ntot + lo: ntot + hi, :] = res_sY[kk]
        return out

    M = np.empty((dim, dim))
    I = np.eye(dim)
    for start in range(0, dim, batch):
        end = min(start + batch, dim)
        M[:, start:end] = apply(I[:, start:end])
    return M, dim


# ==================================================================== driver


def sweep(a, b, theta, v0, eta, k, Ls, ns, verbose=True):
    rows = []
    for n in ns:
        for L in Ls:
            t0 = time.time()
            tree = PathTree(L, n)
            M, dim = build_M(tree, a, b, theta, v0, eta, k)
            sv = np.linalg.svd(M, compute_uv=False)
            smin, smax = sv[-1], sv[0]
            cond = smax / smin if smin > 0 else np.inf
            dt_el = time.time() - t0
            rows.append((n, L, dim, smin, smax, cond, dt_el))
            if verbose:
                print(f'  n={n:>3} L={L:>7.4f} dim={dim:>6} sigma_min={smin:>12.6e} '
                      f'sigma_max={smax:>12.6e} cond={cond:>12.4e}  ({dt_el:.1f}s)')
    return rows


def main():
    a, b, theta = 2.0, 4.0, 1.0
    kwn = 1.4
    v0, eta, tau2 = 1e-2, 0.30, 1.5
    # attempt 7 a7_wave.py L2/L8: tau* - tau2 ~ 1.567-1.572 for these params
    Lstar = 1.570

    print('#' * 78)
    print('# CONTROL: eta = 0 -- boundary data is x-INDEPENDENT, so the WHOLE')
    print('# interval has literally deterministic coefficients (Theorem A hypothesis)')
    print('# sigma_min must stay bounded well away from 0 for every L, n.')
    print('#' * 78)
    Ls_ctrl = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]
    sweep(a, b, theta, v0, 0.0, kwn, Ls_ctrl, [4, 6, 8])

    print()
    print('#' * 78)
    print('# MAIN TEST: eta = 0.30 (attempt 7 Thm 5.2 / Lemma 5.1 family).')
    print('# Sweep L across the reduced blow-up point L* = tau* - tau2 =', Lstar)
    print('#' * 78)
    Ls_main = [0.5, 1.0, 1.3, 1.45, 1.55, Lstar, 1.60, 1.65, 1.75, 2.0]
    sweep(a, b, theta, v0, eta, kwn, Ls_main, [6, 8, 10])


if __name__ == '__main__':
    main()
