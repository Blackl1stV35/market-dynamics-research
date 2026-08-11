"""
Core library for the real-pair (estimated-beta) test of the hedge-ratio theorem.

Pre-registration: applications/problem7_statarb_realpair_preregistration.md
Theorem:          notes/problem7_statistical_arbitrage/attempt2_hedgeratio.md

Everything the design needs from a pair of log-price series is a *windowed*
second-moment functional (OLS of P^A on (1,P^B), the residual's variance, its
lag-1 autocovariance, the increment variance of P^B).  All of them are linear
combinations of eight prefix sums, so the whole per-anchor pipeline is O(n) per
replication no matter how many anchors and spans are evaluated.  That is what
makes 6 pairs x 4 spans x 171 anchors x 4800 matched-null draws feasible on a
7.5 GB machine without any multiprocessing at all.

float64 everywhere on price LEVELS (demeaned log-price levels are large and the
regression loses accuracy in float32 -- the pre-registration's own rule);
float32 only for stored null arrays.
"""
import numpy as np
from scipy.signal import lfilter

BARS_PER_DAY = 24
G1_CONST = 10.758257848201532
G2_CONST = 2.0
G3_CONST = 197.129138132965


# --------------------------------------------------------------------------
# theorem constants
# --------------------------------------------------------------------------
def phi_mu(x):
    return (x / 2.0) / np.tanh(x / 2.0) if x > 0 else 1.0


def gamma2(chi, kdt):
    """Gamma_2 = (1-chi^2) g1 phi_mu(kdt) + chi^2 g3/4   (Prop 2 + Prop 6)."""
    return (1 - chi ** 2) * G1_CONST * phi_mu(kdt) + chi ** 2 * G3_CONST / 4.0


def gamma0_plus_2gamma1(chi, kdt):
    """Gamma_0 + 2 Gamma_1 = 2 phi_mu (1-chi^2) + (2+g1) chi^2   (Theorem 4)."""
    return 2 * phi_mu(kdt) * (1 - chi ** 2) + (2 + G1_CONST) * chi ** 2


# --------------------------------------------------------------------------
# prefix sums
# --------------------------------------------------------------------------
def _cumsum_blocked(a, block=1024):
    """Two-level cumulative sum.

    np.cumsum is a naive sequential accumulation, so its error grows like
    n*eps*|partial sum|.  Over n = 48 898 bars of squared log prices that is
    enough to move the AR(1) rho by ~2e-10, which -- because kappa = -ln(rho)
    with rho = 0.998 -- is a 1e-7 relative error in kappa.  Summing inside
    blocks with numpy's pairwise reduction and then cumulating only the block
    totals cuts the error by ~n/(block+n/block).
    """
    n = a.size
    nb = (n + block - 1) // block
    pad = nb * block - n
    b = np.concatenate([a, np.zeros(pad)]).reshape(nb, block)
    inner = np.cumsum(b, axis=1)
    tot = b.sum(axis=1)
    offs = np.concatenate(([0.0], np.cumsum(tot)[:-1]))
    return np.concatenate(([0.0], (inner + offs[:, None]).ravel()[:n]))


class Prefix:
    """Prefix sums of a (PA, PB) pair.

    Level sums   S*[k]  = sum over i in [0,k)
    Lag-1 sums   Q*[k]  = sum over i in [1,k)  of  x_i * y_{i-1}
                 so a window [a,b) contributes  Q[b] - Q[a+1].

    Both series are shifted to zero mean first.  EVERY statistic this module
    computes is invariant under P^A -> P^A + c_A, P^B -> P^B + c_B (the OLS
    slope is; and the three band centres FULL / OP1 / reference each shift by
    exactly c_A, so their differences m_full, m_op1 do not move), so the shift
    is free -- and it removes the dominant cancellation in Sxx - Sx^2/m.
    """

    __slots__ = ("n", "PA", "PB", "S1", "S2", "S11", "S22", "S12",
                 "QAA", "QBB", "QAB", "QBA", "QDB2")

    def __init__(self, PA, PB):
        PA = np.ascontiguousarray(PA, dtype=np.float64)
        PB = np.ascontiguousarray(PB, dtype=np.float64)
        PA = PA - PA.mean()
        PB = PB - PB.mean()
        n = PA.size
        self.n, self.PA, self.PB = n, PA, PB
        z = _cumsum_blocked
        self.S1, self.S2 = z(PA), z(PB)
        self.S11, self.S22, self.S12 = z(PA * PA), z(PB * PB), z(PA * PB)
        lag = lambda x, y: np.concatenate(([0.0], z(x[1:] * y[:-1])))
        self.QAA, self.QBB = lag(PA, PA), lag(PB, PB)
        self.QAB, self.QBA = lag(PA, PB), lag(PB, PA)
        d = PB[1:] - PB[:-1]
        self.QDB2 = np.concatenate(([0.0], z(d * d)))


def win_ols(P, a, b):
    """OLS of P^A on (1, P^B) over [a,b).  Vectorised over array a, b."""
    m = (b - a).astype(np.float64)
    Sy = P.S1[b] - P.S1[a]
    Sx = P.S2[b] - P.S2[a]
    Syy = P.S11[b] - P.S11[a]
    Sxx = P.S22[b] - P.S22[a]
    Sxy = P.S12[b] - P.S12[a]
    den = Sxx - Sx * Sx / m
    beta = (Sxy - Sx * Sy / m) / den
    mu = (Sy - beta * Sx) / m
    ss = Syy - 2 * beta * Sxy + beta * beta * Sxx - m * mu * mu
    return beta, mu, ss / (m - 1.0)


def win_mu_given(P, a, b, beta):
    """Window mean of P^A - beta P^B for a beta supplied from elsewhere."""
    m = (b - a).astype(np.float64)
    return ((P.S1[b] - P.S1[a]) - beta * (P.S2[b] - P.S2[a])) / m


def win_resid_var_given(P, a, b, beta):
    m = (b - a).astype(np.float64)
    Sy = P.S1[b] - P.S1[a]
    Sx = P.S2[b] - P.S2[a]
    Syy = P.S11[b] - P.S11[a]
    Sxx = P.S22[b] - P.S22[a]
    Sxy = P.S12[b] - P.S12[a]
    mu = (Sy - beta * Sx) / m
    ss = Syy - 2 * beta * Sxy + beta * beta * Sxx - m * mu * mu
    return ss / (m - 1.0)


def win_kappa_ar1(P, a, b, beta):
    """Exact Gaussian AR(1) MLE of kappa on the residual P^A - beta P^B over [a,b).

    Identical arithmetic to screen2.ar1_mle_kappa (demean by the window mean,
    rho = z@y / z@z with y = r[1:]-m, z = r[:-1]-m), assembled from prefix sums.
    """
    m = (b - a).astype(np.float64)
    Sy = P.S1[b] - P.S1[a]
    Sx = P.S2[b] - P.S2[a]
    Syy = P.S11[b] - P.S11[a]
    Sxx = P.S22[b] - P.S22[a]
    Sxy = P.S12[b] - P.S12[a]
    sumR = Sy - beta * Sx
    sumR2 = Syy - 2 * beta * Sxy + beta * beta * Sxx
    mu = sumR / m
    ra = P.PA[a] - beta * P.PB[a]
    rb = P.PA[b - 1] - beta * P.PB[b - 1]
    lagAA = P.QAA[b] - P.QAA[a + 1]
    lagBB = P.QBB[b] - P.QBB[a + 1]
    lagAB = P.QAB[b] - P.QAB[a + 1]
    lagBA = P.QBA[b] - P.QBA[a + 1]
    cross = lagAA - beta * (lagAB + lagBA) + beta * beta * lagBB
    num = cross - mu * ((sumR - ra) + (sumR - rb)) + (m - 1.0) * mu * mu
    den = (sumR2 - rb * rb) - 2 * mu * (sumR - rb) + (m - 1.0) * mu * mu
    rho = np.clip(num / np.maximum(den, 1e-300), 1e-9, 1 - 1e-12)
    return -np.log(rho)


def win_sigB(P, a, b):
    """sd and mean of Delta P^B over [a,b) (m-1 increments, ddof=1)."""
    m = (b - a).astype(np.float64)
    tot = P.PB[b - 1] - P.PB[a]
    ss = P.QDB2[b] - P.QDB2[a + 1]
    ss = ss - 0.0        # placeholder to keep shape
    # sum of squares of increments minus (sum)^2/(m-1), over m-1 increments
    var = (ss - tot * tot / (m - 1.0)) / (m - 2.0)
    return np.sqrt(np.maximum(var, 0.0)), tot / (m - 1.0)


def win_var_level(P, a, b, which):
    """Population variance of a level series over [a,b).  which in {'A','B'}."""
    m = (b - a).astype(np.float64)
    if which == "B":
        s, ss = P.S2[b] - P.S2[a], P.S22[b] - P.S22[a]
    else:
        s, ss = P.S1[b] - P.S1[a], P.S11[b] - P.S11[a]
    return ss / m - (s / m) ** 2


def win_var_spread(P, a, b, beta):
    """Population variance of P^A - beta P^B over [a,b)."""
    m = (b - a).astype(np.float64)
    Sy = P.S1[b] - P.S1[a]
    Sx = P.S2[b] - P.S2[a]
    Syy = P.S11[b] - P.S11[a]
    Sxx = P.S22[b] - P.S22[a]
    Sxy = P.S12[b] - P.S12[a]
    s = Sy - beta * Sx
    ss = Syy - 2 * beta * Sxy + beta * beta * Sxx
    return ss / m - (s / m) ** 2


# --------------------------------------------------------------------------
# the per-anchor statistics -- the ONE function used identically on real data
# and on every matched null
# --------------------------------------------------------------------------
def anchor_stats(P, anchors, n_T, n_L, tau, sig_from="T"):
    """All pre-registered per-anchor quantities, for one training span n_T.

    FULL arm  band centre  mu_T(b_T) + b_T P^B_e
    OP1 arm   band centre  mu_T(b_L) + b_L P^B_e     (beta not re-estimated)
    reference             mu_L(b_L) + b_L P^B_e
    m_full = (FULL - ref)/s_L ,  m_op1 = (OP1 - ref)/s_L
    e_hat  = b_T - b_L

    Returns a dict of float64 arrays, one entry per anchor.
    """
    e = np.asarray(anchors, dtype=np.int64)
    aT, aL = e - n_T, np.maximum(e - n_L, 0)
    bT, muT, _ = win_ols(P, aT, e)
    bL, muL, vL = win_ols(P, aL, e)
    sL = np.sqrt(np.maximum(vL, 1e-300))
    muT_op1 = win_mu_given(P, aT, e, bL)
    pbe = P.PB[e - 1]                       # last observed P^B in the window
    m_full = ((muT + bT * pbe) - (muL + bL * pbe)) / sL
    m_op1 = (muT_op1 - muL) / sL
    ehat = bT - bL
    kap = win_kappa_ar1(P, aT, e, bT)
    if sig_from == "T":
        sigB, driftB = win_sigB(P, aT, e)
    else:
        sigB, driftB = win_sigB(P, aL, e)
    f = np.minimum(e + tau, P.n)
    varB_ev = win_var_level(P, e, f, "B")
    varX_ev = win_var_spread(P, e, f, bT)
    rw = ehat ** 2 * varB_ev / np.maximum(varX_ev, 1e-300)
    nu = m_full - m_op1                     # = ehat*(P^B_e - mean_T P^B)/s_L
    return dict(b_T=bT, b_L=bL, e_hat=ehat, mu_T=muT, mu_L=muL, s_L=sL,
                m_full=m_full, m_op1=m_op1, nu=nu, kappa=kap, sigB=sigB,
                driftB=driftB, rw=rw, TL_eff=(e - aL).astype(np.float64),
                var_ev_B=varB_ev, var_ev_X=varX_ev)


def d_trip_terms(st, kappa_scalar=None, n_T=None):
    """D_trip = Theta_hat * mean(m_full^2 - m_op1^2)/2, and its two pieces."""
    kap = st["kappa"] if kappa_scalar is None else np.full_like(st["kappa"],
                                                               kappa_scalar)
    Th = kap * float(n_T)
    per = Th * (st["m_full"] ** 2 - st["m_op1"] ** 2) / 2.0
    quad = Th * st["nu"] ** 2 / 2.0
    cross = Th * st["m_op1"] * st["nu"]
    return per, quad, cross


def g2_hat(st, n_T):
    """Ghat_2 = mean(e^2) sigB^2 kappa T^2 / (2 s^2)  -- per anchor, then averaged."""
    return (st["e_hat"] ** 2 * st["sigB"] ** 2 * st["kappa"] * float(n_T) ** 2
            / (2.0 * st["s_L"] ** 2))


# --------------------------------------------------------------------------
# Model M simulation (exact bar transition, no Euler sub-stepping)
# --------------------------------------------------------------------------
def simulate_modelM(rng, reps, n, kappa, s, sigB, chi, driftB=0.0,
                    beta0_rw_sd=0.0, two_comp=None, dtype=np.float64):
    """Returns PA (reps,n), PB (reps,n).

    dP^B = sigB dW^B + driftB           (leg B: I(1), drift as measured)
    dX   = kappa(mu - X)dt + sigma dW,  d<W,W^B> = chi dt
    P^A  = X + beta0_t P^B              (beta0_t constant 0 unless beta0_rw_sd>0)

    two_comp = (w, kappa_f, kappa_s): x = sqrt(w) OU(kappa_f) + sqrt(1-w) OU(kappa_s),
    each with stationary sd s, driven by independent Brownian motions; the
    chi-coupling is applied to the slow component (the one the estimator sees).
    """
    z1 = rng.standard_normal((reps, n))
    dPB = sigB * z1 + driftB
    PB = np.cumsum(dPB, axis=1, dtype=dtype)
    if two_comp is None:
        X = _ou_exact(rng, z1, kappa, s, chi, reps, n, dtype)
    else:
        w, kf, ks = two_comp
        z2 = rng.standard_normal((reps, n))
        Xf = _ou_exact_indep(rng, z2, kf, s, reps, n, dtype)
        Xs = _ou_exact(rng, z1, ks, s, chi, reps, n, dtype)
        X = np.sqrt(w) * Xf + np.sqrt(1 - w) * Xs
    if beta0_rw_sd > 0:
        b0 = np.cumsum(rng.standard_normal((reps, n)) * beta0_rw_sd, axis=1)
        PA = X + b0 * PB
    else:
        PA = X
    return PA, PB


def _ou_exact(rng, z1, kappa, s, chi, reps, n, dtype):
    """OU with exact bar transition, innovation correlated with z1 at level chi."""
    ek = np.exp(-kappa)
    sd_i = s * np.sqrt(1 - ek ** 2)
    r = np.sqrt(2.0) * (1 - ek) / (np.sqrt(kappa) * np.sqrt(1 - ek ** 2))
    rho = float(np.clip(chi * r, -0.999999, 0.999999))
    z2 = rng.standard_normal((reps, n))
    inn = sd_i * (rho * z1 + np.sqrt(1 - rho ** 2) * z2)
    x0 = rng.standard_normal(reps) * s
    inn[:, 0] += ek * x0
    return lfilter([1.0], [1.0, -ek], inn, axis=1).astype(dtype, copy=False)


def _ou_exact_indep(rng, z, kappa, s, reps, n, dtype):
    ek = np.exp(-kappa)
    sd_i = s * np.sqrt(1 - ek ** 2)
    inn = sd_i * z
    x0 = rng.standard_normal(reps) * s
    inn = inn.copy()
    inn[:, 0] += ek * x0
    return lfilter([1.0], [1.0, -ek], inn, axis=1).astype(dtype, copy=False)


# --------------------------------------------------------------------------
# batch means (every anchor used -- test 1's REFUTING artifact was a
# floor-division batching that discarded a third of one instrument's anchors)
# --------------------------------------------------------------------------
def batch_means(x, n_b):
    x = np.asarray(x, dtype=np.float64)
    return np.array([b.mean() for b in np.array_split(x, n_b)])


def batch_t(x, n_b):
    """One-sided t statistic of mean(x) > 0 from n_b non-overlapping batch means."""
    bm = batch_means(x, n_b)
    m = bm.mean()
    sd = bm.std(ddof=1)
    if sd <= 0:
        return m, np.inf if m > 0 else -np.inf, len(bm)
    return m, m / (sd / np.sqrt(len(bm))), len(bm)


def batch_ci(x, n_b, level=0.90):
    from scipy.stats import t as tdist
    bm = batch_means(x, n_b)
    m, sd, k = bm.mean(), bm.std(ddof=1), len(bm)
    h = tdist.ppf(0.5 + level / 2.0, k - 1) * sd / np.sqrt(k)
    return m - h, m + h


def holm(pvals):
    """Holm-corrected p-values, order preserved."""
    p = np.asarray(pvals, dtype=np.float64)
    k = p.size
    order = np.argsort(p)
    adj = np.empty(k)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, (k - i) * p[j])
        adj[j] = min(run, 1.0)
    return adj
