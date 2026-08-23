"""
Problem 19 applied bridge, crypto round 4: the FORWARD CONSTRUCTION.

Round 3 (`deribit_btc_fee_aware_check.md`) found that round 2's semi-static
superhedge stops dominating pathwise once Deribit's real fees and funding are
paid: 3/275 loss-making trials become 64-96/275.  Its section 6.3 traced part of
the damage to round 2's own forward construction, which takes ONE DAY's
perpetual funding rate and holds it flat for up to 60 days.  This module
supplies the alternatives and the machinery to measure them.

=== WHAT ROUND 2 ACTUALLY DOES (verbatim, `p19f_shortchain.walk_forward`
    lines 268-271 and `run_fee_backtest.py` lines 76-79) ====================

    nh      = max(ix[ds[i]][2], 1)            # hours of funding data on day t
    carry_d = ix[ds[i]][1] / nh * 24.0        # day t's OWN funding, as a daily rate
    F_W     = S_t * np.exp(carry_d * h1)      # h1 = 30
    F_E     = S_t * np.exp(carry_d * h2)      # h2 = 60

`ix[d] = (index_close_of_day_d, sum_of_interest_1h_over_day_d, n_hourly_records)`
(`p19e_fetch_funding.py`, `field_order`).  So `carry_d` is a SINGLE UTC DAY's
realised perpetual funding, annualised to a per-day rate, and it is then held
flat over 30 and 60 days.  Two separate defects follow, and only the first is
the one round 3 named:

  (D1) NOISE.  Crypto perpetual funding is volatile and mean-reverting; one
       day's print is a poor forecast of the 30- or 60-day average.  Section 3
       measures this.

  (D2) A ONE-DAY LOOK-AHEAD, found in this round and not previously recorded.
       `S_t = ix[ds[i-1]][0]` is the index close of day t-1, i.e. the level at
       00:00 UTC of day t -- correctly ex ante.  But `carry_d` sums day t's OWN
       `interest_1h` records, which are not complete until 24:00 UTC of day t.
       The forward at the trial's own start therefore uses up to 24 hours of
       information that had not happened yet.  It is small (one day of funding,
       ~1-2 bp of carry) and it does not touch the realised payoff, the strike,
       or the index path -- but it is real, and every estimator in this module
       is defined to be strictly trailing so that the fix removes it too.

=== THE THREE WINDOWS THE ESTIMATOR HAS TO FORECAST =======================
`run_fee_backtest.py` runs three perpetual legs, each with its own window:

  phi's linear part   [t,  W)   30 days   credited exp(carry_d * 30)
  psi's linear part   [t,  E)   60 days   credited exp(carry_d * 60)
  the DYNAMIC leg     [W,  E)   30 days   credited exp(carry_d * 30)

so the estimator is asked for a 30-day-ahead, a 60-day-ahead, AND a
30-day-ahead-starting-in-30-days average.  The third is the hardest and carries
the largest position; section 3 reports all three.
"""

import numpy as np

# --------------------------------------------------------------- daily carry
def daily_carry(ix, ds):
    """Per-UTC-day carry rate, as a daily rate, from the raw funding archive.

    `carry_day[i] = sum(interest_1h over day ds[i]) / n_hours * 24`, i.e. the
    day's realised funding expressed as a per-day rate.  This is exactly the
    quantity round 2 calls `carry_d` when it is evaluated on day `t` itself.
    Dividing by the day's own hour count and re-scaling to 24 handles the
    handful of partial days in the archive the same way round 2 does.
    """
    out = np.empty(len(ds), float)
    for i, d in enumerate(ds):
        v = ix[d]
        out[i] = v[1] / max(v[2], 1) * 24.0
    return out


def realised_carry(cd, i0, i1):
    """Sum of realised daily carry over the half-open day window [i0, i1).

    This is the log-carry the perpetual actually accrued, in the same units the
    forward's `carry * n_days` exponent lives in.  `run_fee_backtest.py`'s
    `funding_gross` weights each day by the realised index level as well; the
    unweighted sum here is the pure RATE forecast target, and section 3 reports
    the index-weighted cash version separately.
    """
    return float(cd[i0:i1].sum())


# --------------------------------------------------------------- estimators
def est_r2(cd, i, **_):
    """Round 2's own: day t's OWN funding, as a daily rate.  Peeks 24h (D2)."""
    return float(cd[i])


def est_last(cd, i, **_):
    """The last FULLY OBSERVED day, t-1.  Round 2's estimator with the peek
    removed and nothing else changed -- isolates D2 from D1."""
    return float(cd[i - 1]) if i >= 1 else float(cd[i])


def est_trailing(cd, i, n=30, **_):
    """Mean daily carry over the strictly-trailing window [t-n, t-1].

    Uses no observation dated t or later, so it is available in full at 00:00
    UTC of day t -- the same instant `S_t` is observed.  Shortened at the very
    start of the sample rather than dropping the date, which matters for only
    the first few dates and is recorded in section 5.
    """
    lo = max(0, i - n)
    hi = i
    if hi <= lo:
        return float(cd[max(i - 1, 0)])
    return float(cd[lo:hi].mean())


def make_estimator(kind, n=30):
    """Name -> callable(cd, i) -> daily carry rate."""
    if kind == "r2":
        return est_r2, "round 2's own (day t, 1-day peek)"
    if kind == "last":
        return est_last, "day t-1 only (peek removed)"
    if kind.startswith("trail"):
        nn = int(kind[5:]) if len(kind) > 5 else n
        return (lambda cd, i, _n=nn: est_trailing(cd, i, _n)), \
               f"trailing {nn}-day mean (strictly < t)"
    raise ValueError(kind)
