"""
Algorithms under test:
  - etp(...):     the paper's own Explore-Then-Perturb, Section 5 / Theorem 5, exactly
                   as specified (kappa = ceil(log(3T)^(1/3) T^(2/3)) pure-exploration
                   rounds with B=0,A=1, freeze F-hat, then one-shot FTPL with
                   eps ~ Unif(0,T^-1/2) for the remaining rounds).
  - cr_etp(...):  "Continual-Refinement ETP" (this note's own candidate): identical
                   FTPL/eps machinery, but F-hat is a coverage-weighted estimator
                   updated EVERY round (not frozen after a one-shot exploration
                   phase), using the fact -- Theorem CR-1 in the note [REFEREE-2
                   2026-09-25: was labelled "proved in p21 Lemma CR-1", stale; it is the
                   source paper's own identity, see the correction below] --
                   that for any grid point x with x in [B_t,A_t], BOTH a trade and a
                   no-trade round give a fully valid indicator 1(V_t<=x), not just
                   no-trade rounds. [CORRECTION 2026-09-25, independent referee round:
                   this per-round identity is stated verbatim in the source paper's own
                   text just before its Proposition 1 ("If x in [B_t,A_t], then
                   {V_t^clip <= x} corresponds to {V_t <= x}, whichever the value of
                   V_t"), so it is NOT a new lemma and not a generalization the authors
                   lacked. The paper's Prop. 1 is restricted to the monotone intersection
                   only because its estimator divides by t rather than by a coverage
                   count. Also: because the band depends on past F-hat, F-hat_t(x) is an
                   ADAPTIVELY-STOPPED mean and is not, conditionally on N_t(x), a mean of
                   N_t(x) iid draws; see the note's corrected Corollary CR-1'.]
Both use the same sqrt(T)-sized decision grid A as the paper's own OPSR/ETP.
"""
import numpy as np


def _grid(T):
    N = int(np.ceil(np.sqrt(T)))
    return np.linspace(0.0, 1.0, N + 1)


def etp(cdf, sampler, M, rng, kappa=None):
    """Published ETP. Returns (B, A) realized arrays of length T."""
    T = len(M)
    A_grid = _grid(T)
    if kappa is None:
        kappa = int(np.ceil((np.log(3 * T)) ** (1.0 / 3.0) * T ** (2.0 / 3.0)))
    kappa = min(kappa, T)

    B = np.empty(T)
    Aq = np.empty(T)
    V = sampler(rng, T)

    # Phase 1: pure exploration, B=0, A=1 (guarantees full-precision V_t observation
    # a.s., since P(V_t in {0,1}) = 0 for our continuous F's).
    B[:kappa] = 0.0
    Aq[:kappa] = 1.0

    if kappa < T:
        Vexp = V[:kappa]
        Fhat = np.array([np.mean(Vexp <= x) for x in A_grid])
        Shat = 1.0 - Fhat
        eps = rng.uniform(0.0, T ** (-0.5))
        mu_run = 0.0
        for t in range(kappa, T):
            n_seen = t - kappa  # M_t's seen so far in phase 2 (0-indexed at entry)
            if n_seen == 0:
                mu_hat = 0.0
            else:
                mu_hat = mu_run / n_seen
            b_t = A_grid[np.argmax(Fhat * (mu_hat + eps - A_grid))]
            a_t = A_grid[np.argmax(Shat * (A_grid + eps - mu_hat))]
            B[t] = b_t
            Aq[t] = a_t
            mu_run += M[t]

    return B, Aq


def cr_etp(cdf, sampler, M, rng, kappa0=None, safe_kappa=False):
    """Continual-Refinement ETP (this note's candidate). Same FTPL rule as ETP,
    but F-hat is updated every round from ALL rounds' coverage-valid indicators,
    not frozen after a short burn-in.

    kappa0 controls the burn-in length:
      - if safe_kappa=True (CR-ETP-safe): kappa0 defaults to ETP's OWN T^(2/3)
        burn-in. [CORRECTION 2026-09-25: an earlier version of this docstring said a
        "monotonicity argument (Theorem CR-2)" shows this variant can never do
        asymptotically worse than plain ETP. That was WRONG: no such theorem exists
        in the note; ETP's P1 telescoping step assumes a frozen F-hat and was not
        redone for a time-varying F-hat_t. The "never worse" property is only an
        empirical observation on the tested instances.]
      - else (CR-ETP, the aggressive/uncapped test): kappa0 defaults to a much
        smaller ceil(sqrt(T)) burn-in, to test whether continual refinement can
        substitute for most of ETP's long burn-in. Observed numerically (12-seed
        rerun, see the note's corrections): lower mean regret than ETP on constant
        and fast-oscillating M_t; on the one-shot ramp the evidence is mixed and
        heavy-tailed. No regret upper bound is proved for either CR-ETP variant."""
    T = len(M)
    A_grid = _grid(T)
    N1 = len(A_grid)
    if kappa0 is None:
        if safe_kappa:
            kappa0 = int(np.ceil((np.log(3 * T)) ** (1.0 / 3.0) * T ** (2.0 / 3.0)))
        else:
            kappa0 = int(np.ceil(np.sqrt(T)))
    kappa0 = min(kappa0, T)

    B = np.empty(T)
    Aq = np.empty(T)
    V = sampler(rng, T)

    counts = np.zeros(N1)   # N_t(x): number of rounds x has been covered so far
    sums = np.zeros(N1)     # running sum of 1(V_tau <= x) over covered rounds

    # Phase 0: pure exploration, B=0,A=1 -> covers every grid point every round.
    B[:kappa0] = 0.0
    Aq[:kappa0] = 1.0
    for t in range(kappa0):
        indicator = (V[t] <= A_grid).astype(float)
        counts += 1.0
        sums += indicator

    eps = rng.uniform(0.0, T ** (-0.5))
    mu_run = 0.0
    n_seen = 0
    for t in range(kappa0, T):
        mu_hat = 0.0 if n_seen == 0 else mu_run / n_seen
        with np.errstate(invalid="ignore", divide="ignore"):
            Fhat = np.where(counts > 0, sums / np.maximum(counts, 1), 0.5)
        Shat = 1.0 - Fhat
        b_t = A_grid[np.argmax(Fhat * (mu_hat + eps - A_grid))]
        a_t = A_grid[np.argmax(Shat * (A_grid + eps - mu_hat))]
        B[t] = b_t
        Aq[t] = a_t

        # Update coverage: every grid point x in [b_t,a_t] gets a fresh, exactly
        # valid indicator this round, trade or no-trade (see Theorem CR-1 in the note;
        # [REFEREE-2 2026-09-25] the paper's own identity, label was "Lemma CR-1").
        mask = (A_grid >= b_t) & (A_grid <= a_t)
        indicator = (V[t] <= A_grid).astype(float)
        counts[mask] += 1.0
        sums[mask] += indicator[mask]

        mu_run += M[t]
        n_seen += 1

    return B, Aq
