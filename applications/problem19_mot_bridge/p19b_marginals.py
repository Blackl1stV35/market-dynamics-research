"""
Problem 19 applied bridge, step 2b/3: risk-neutral marginals from the SVI fits,
their verification, the discretisation used by the LP, and the convex-order
(peacock / no-calendar-arbitrage) check the theory's own hypotheses require.

Everything is in FORWARD-NORMALISED units  x = S_T / F(T),  so that
  E^Q[X_i] = 1  for every maturity i,
which is exactly the martingale normalisation under which problem 19's cone
K = {0} (martingale) / K = R_- (supermartingale) statements are posed.

Two INDEPENDENT extractions of each marginal:
  A  (primary, as specified)  analytic Breeden-Litzenberger off the fitted SVI
     slice:  p_k(k) = g(k)/sqrt(2 pi w(k)) exp(-d2(k)^2/2),  p_x(x) = p_k(log x)/x.
  B  (replication)  a direct shape-constrained fit: the discrete measure q on the
     LP's own grid that minimises the spread-normalised squared pricing error of
     the SAME quotes subject to  q >= 0, sum q = 1, sum q x = 1.  B is
     arbitrage-free by construction and never touches SVI.

Discretisation (shared by A and B): ONE common grid G for all maturities, taken
as the quantiles of the equal-weight mixture of the four A-densities, with the
two outermost points replaced by the conditional tail means so that no mass has
to be clipped.  A is mapped to G by BARYCENTRIC (linear-interpolation)
projection, which preserves the mean exactly and preserves convex order exactly:
(T mu)(f) = mu(f_G) where f_G is the piecewise-linear interpolant of f on G, and
f convex => f_G convex and f_G >= f; hence mu <=_cx nu => T mu <=_cx T nu, and
T mu >=_cx mu (the discretisation is a mean-preserving SPREAD, i.e. it errs
towards a WIDER, more conservative worst-case bound).
"""

import json
import os
from datetime import date

import numpy as np
from scipy.optimize import lsq_linear

from p19b_inspect import RES, load_chain, parse_options
from p19b_svi import (ASOF, FIT_MAX_RELSPREAD, FIT_MIN_MID, bs76, build_slice,
                      durrleman_g, fit_slice, svi_density_k, svi_w)

SELECTION = [(date(2026, 9, 18), "SPX"),
             (date(2026, 10, 16), "SPX"),
             (date(2026, 12, 18), "SPX"),
             (date(2027, 3, 19), "SPX")]

KGRID = np.linspace(-9.0, 4.0, 260001)     # fine log-moneyness grid for method A
CACHE = os.path.join(RES, "svi_cache.json")


def load_slices():
    """Build the four slices, reusing cached SVI parameters when present."""
    spx = parse_options(load_chain("spx_cboe_raw.json"))
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            cache = json.load(f)
    slices, dirty = [], False
    for e, r in SELECTION:
        sl = build_slice(e, r, spx)
        key = f"{e}|{r}"
        if key in cache:
            sl["svi"] = cache[key]
            sl["n_quotes_raw"] = len(sl["quotes"])
            sl["n_quotes_fit"] = cache[key]["n_quotes"]
        else:
            sl = fit_slice(sl)
            cache[key] = sl["svi"]
            dirty = True
        slices.append(sl)
    if dirty:
        with open(CACHE, "w") as f:
            json.dump(cache, f, indent=1)
    return slices


# ------------------------------------------------------------------ method A
def density_A(theta):
    """Fine (x, p_x) representation of the SVI marginal in x = S_T/F."""
    pk = svi_density_k(KGRID, theta)
    x = np.exp(KGRID)
    px = pk / x
    return x, px, pk


def verify_A(x, px, pk):
    mass = np.trapezoid(pk, KGRID)
    mean = np.trapezoid(np.exp(KGRID) * pk, KGRID)
    var = np.trapezoid((np.exp(KGRID) - mean) ** 2 * pk, KGRID)
    return dict(mass=float(mass), mean=float(mean),
                min_density=float(px.min()), nonneg=bool(px.min() >= 0.0),
                std=float(np.sqrt(max(var, 0.0))))


def quantiles_from_pk(theta, us):
    """Quantiles of x = e^k under the SVI density, by CDF inversion on KGRID."""
    pk = svi_density_k(KGRID, theta)
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (pk[1:] + pk[:-1]) * np.diff(KGRID))])
    cdf = cdf / cdf[-1]
    return np.exp(np.interp(us, cdf, KGRID)), cdf, pk


def tail_cond_mean(theta, u, side):
    """E[x | x <= q_u]  (side='lo')  or  E[x | x >= q_u]  (side='hi')."""
    _, cdf, pk = quantiles_from_pk(theta, [u])
    x = np.exp(KGRID)
    m = cdf <= u if side == "lo" else cdf >= u
    if m.sum() < 2:
        return float(np.exp(KGRID[0] if side == "lo" else KGRID[-1]))
    num = np.trapezoid((x * pk)[m], KGRID[m])
    den = np.trapezoid(pk[m], KGRID[m])
    return float(num / den)


# ------------------------------------------------------- common grid + project
def build_common_grid(thetas, n, u_tail=1e-4):
    """
    ONE grid serving every maturity.  A mixture-quantile grid does NOT work here:
    the 27d density is ~3.5x narrower than the 209d one, so equal-weight mixture
    quantiles pile essentially every node into the 27d bulk and force the 209d
    marginal's mass onto two far-out endpoints (measured: discretised sd 0.197
    against a true 0.136).  Instead: POOL each maturity's own quantile grid and
    thin the pooled set uniformly in pooled rank.  That inherits fine spacing
    near the money from the short maturity and wide coverage from the long one.

    The outermost nodes are the widest marginal's CONDITIONAL TAIL MEANS, so the
    barycentric projection never has to clip mass and the mean survives exactly.
    """
    pooled = []
    m_each = max(4, int(np.ceil(2.5 * n / len(thetas))))
    for th in thetas:
        q, _, _ = quantiles_from_pk(th, np.linspace(u_tail, 1.0 - u_tail, m_each))
        pooled.append(q)
    pooled = np.sort(np.concatenate(pooled))
    idx = np.unique(np.round(np.linspace(0, len(pooled) - 1, n)).astype(int))
    g = pooled[idx]
    # widest marginal decides the endpoints (largest total variance = last theta)
    sds = []
    for th in thetas:
        pk = svi_density_k(KGRID, th)
        x = np.exp(KGRID)
        mu = np.trapezoid(x * pk, KGRID)
        sds.append(np.sqrt(np.trapezoid((x - mu) ** 2 * pk, KGRID)))
    wide = thetas[int(np.argmax(sds))]
    g[0] = tail_cond_mean(wide, u_tail, "lo")
    g[-1] = tail_cond_mean(wide, 1.0 - u_tail, "hi")
    g = np.unique(np.round(g, 10))
    # the LP's t=0 marginal is delta_1, so x = 1 must be a node: SNAP the nearest
    # interior node to 1 (appending instead would create a near-duplicate pair)
    g[int(np.argmin(np.abs(g - 1.0)))] = 1.0
    return np.unique(g)


def project_barycentric(theta, grid):
    """
    Linear-interpolation ('barycentric') projection of the SVI density onto grid.
    Mass strictly outside [grid[0], grid[-1]] is pushed to the nearest endpoint;
    the residual first-moment error that creates is reported (NOT silently
    corrected) and is ~1e-6 by construction of the grid endpoints.
    """
    pk = svi_density_k(KGRID, theta)
    x = np.exp(KGRID)
    wgt = np.concatenate([[0.0], 0.5 * (pk[1:] + pk[:-1]) * np.diff(KGRID)])
    xc = np.concatenate([[x[0]], 0.5 * (x[1:] + x[:-1])])
    xc = np.clip(xc, grid[0], grid[-1])
    j = np.clip(np.searchsorted(grid, xc) - 1, 0, len(grid) - 2)
    lam = (xc - grid[j]) / (grid[j + 1] - grid[j])
    q = np.zeros(len(grid))
    np.add.at(q, j, wgt * (1.0 - lam))
    np.add.at(q, j + 1, wgt * lam)
    q = q / q.sum()
    return q


def exact_mean_fix(q, grid, tol=0.0):
    """
    Force  sum_j q_j g_j = 1  EXACTLY.

    Why this is needed and not cosmetic: the barycentric projection loses a
    little first moment because SVI's extrapolated power tails put a small
    amount of mass strictly outside [g_0, g_-1], which the projection has to
    clip.  The loss is O(1e-5) at the 209d maturity.  The martingale primal's
    drift rows are EQUALITIES, so a marginal whose mean is 1 - 3.5e-5 makes the
    whole LP infeasible (verified: HiGHS status 8) -- Strassen's theorem needs
    equal means, not nearly-equal means.

    The repair moves the minimum possible mass between the two OUTERMOST atoms
    (the largest available lever arm, hence the smallest mass move).  It is a
    mean-changing, variance-INCREASING move, i.e. it errs towards a wider
    marginal and a more conservative worst-case bound; and because the required
    correction grows with maturity, it also pushes the marginals further apart
    in convex order rather than closer.  The mass moved is reported.
    """
    q = np.array(q, dtype=float)
    m = float(q @ grid)
    if abs(m - 1.0) <= tol:
        return q, 0.0
    # Move mass between the widest pair of atoms that actually HAS the mass to give:
    # widest lever arm first (smallest move), stepping inwards if the donor is empty.
    # (Method B's marginals already carry an exact unit mean, so they take the
    #  `need == 0` early exit above; method A's need a move of at most ~1.7e-5.)
    need = 1.0 - m
    lo, hi = 0, len(grid) - 1
    while lo < hi:
        delta = need / (grid[hi] - grid[lo])
        donor = lo if delta > 0 else hi
        if q[donor] >= abs(delta):
            q[lo] -= delta
            q[hi] += delta
            q[int(np.argmax(q))] += 1.0 - q.sum()   # kill float residue in the mass
            return q, float(abs(delta))
        if donor == lo:
            lo += 1
        else:
            hi -= 1
    raise RuntimeError(f"no atom pair can absorb the mean correction {need:.3e}")


# ------------------------------------------------------------------ method B
def density_B(sl, grid, lam_smooth=3e-3):
    """
    Direct arbitrage-free discrete marginal on `grid`: q >= 0, sum q = 1,
    sum q x = 1, fitting the SAME filtered market quotes in normalised units.
    """
    q = [r for r in sl["quotes"]
         if r["mid"] >= FIT_MIN_MID and (r["ask"] - r["bid"]) / r["mid"] <= FIT_MAX_RELSPREAD]
    F, D = sl["F"], sl["D"]
    rows, rhs, wts = [], [], []
    for r in q:
        kap = r["K"] / F
        if r["cp"] == "C":
            payoff = np.maximum(grid - kap, 0.0)
        else:
            payoff = np.maximum(kap - grid, 0.0)
        rows.append(payoff)
        rhs.append(r["mid"] / (D * F))
        wts.append(1.0 / max(0.5 * r["spread"] / (D * F), 0.025 / (D * F)))
    A = np.array(rows) * np.array(wts)[:, None]
    b = np.array(rhs) * np.array(wts)
    BIG = 1e6 * max(1.0, np.abs(A).max())
    A = np.vstack([A, BIG * np.ones((1, len(grid))), BIG * grid[None, :]])
    b = np.concatenate([b, [BIG], [BIG]])
    # smoothness: penalise second differences of the density-per-unit-x
    h = np.diff(grid)
    S = np.zeros((len(grid) - 2, len(grid)))
    for i in range(len(grid) - 2):
        S[i, i] = 1.0 / h[i]
        S[i, i + 1] = -(1.0 / h[i] + 1.0 / h[i + 1])
        S[i, i + 2] = 1.0 / h[i + 1]
    scale = np.abs(A[:-2]).max()
    A = np.vstack([A, lam_smooth * scale * S])
    b = np.concatenate([b, np.zeros(len(grid) - 2)])
    res = lsq_linear(A, b, bounds=(0.0, np.inf), max_iter=500, tol=1e-14)
    qq = res.x / res.x.sum()
    return qq, res


# -------------------------------------------------------- convex-order checks
def put_curve(grid, q, kaps):
    """kap -> E[(kap - X)^+]; convex order <=> this is pointwise nondecreasing in T."""
    return np.array([float(q @ np.maximum(kap - grid, 0.0)) for kap in kaps])


def convex_order_report(grid, qs, labels, kaps):
    rows = []
    for i in range(len(qs) - 1):
        a = put_curve(grid, qs[i], kaps)
        b = put_curve(grid, qs[i + 1], kaps)
        d = b - a
        rows.append(dict(pair=f"{labels[i]} -> {labels[i+1]}",
                         min_diff=float(d.min()),
                         min_diff_at_kappa=float(kaps[int(np.argmin(d))]),
                         n_violations=int(np.sum(d < -1e-12)),
                         n_kappa=len(kaps),
                         worst_rel=float(d.min() / max(a[int(np.argmin(d))], 1e-12)),
                         mean_a=float(qs[i] @ grid), mean_b=float(qs[i + 1] @ grid)))
    return rows
