"""
Problem 19 applied bridge, crypto round 4: the forward-construction VARIANTS,
and the one generalisation of round 3's cost model they need.

Round 3's `perp_leg_cost` takes a single scalar `carry_ex_ante_daily` and forms
the carry credit as `S_open * (exp(c * n_days) - 1)`.  That is exactly right for
round 2's construction, in which ONE rate is held flat over every horizon, and
it is not general enough for a curve: a dated-futures curve gives a different
implied rate at 30 days and at 60 days, and a third one over the leg [W, E].

`leg_rates` below is the generalisation.  It is written so that when the curve
IS flat -- i.e. `F_W = S_t exp(c h1)`, `F_E = S_t exp(c h2)` -- all three rates
collapse to `c` and every downstream number reproduces round 3 bit for bit.
That equivalence is asserted numerically by `run_fwd_backtest.py`'s H0 check,
not assumed.

=== THE VARIANTS ==========================================================
  r2        round 2's own: day t's perpetual funding, held flat to 30 and 60 d
  last      the same, using day t-1 -- isolates the 1-day look-ahead (D2)
  trail7 /
  trail30 /
  trail60   strictly-trailing mean perpetual funding over N days
  fut       the forward read off Deribit's DATED FUTURES curve, interpolated
            to 30 and 60 days; the hedge is still implemented on the PERPETUAL,
            so this isolates "a better forward estimate" from "a different
            instrument"
  futlock   the same forward, with the forward legs implemented on the DATED
            FUTURES themselves.  The carry is then LOCKED at trade time, so the
            two static legs' carry-forecast error is EXACTLY zero and the
            dynamic leg's residual is the only thing left: the error in
            forecasting, at t, the forward basis that will actually be quoted
            at W.  That residual is measurable from the futures history and is
            what round 3's audit item B5 said could not be measured.
"""

import numpy as np

from p19g_costs import FEE_PERP_TAKER
from p19h_forward import est_r2, est_trailing
from p19h_futcurve import forwards_from_futures

# Deribit fee page, same fetch as round 3 section 1.1: BTC/ETH futures delivery
# is 2.5 bps of the underlying (weekly futures exempt).  Trading fees on futures
# are the same 1.5/3.5 bps maker/taker as perpetuals.
FEE_FUT_DELIVERY = 2.5e-4
# Live 2026-08-23 futures curve (`run_fwd_futcheck.py` K4): median quoted
# relative spread across the 12 dated contracts, against the perpetual's 0.06 bp.
# Used ONLY for the separately-reported, clearly-labelled slippage line.
MKT_FUT_REL_SPREAD = 1.62e-4
MKT_PERP_REL_SPREAD = 0.6e-5


def leg_rates(S_t, F_W, F_E, h1=30.0, h2=60.0):
    """The three per-day carry rates round 3's three perpetual legs each need.

        phi's linear leg   [t, W)   ln(F_W / S_t) / h1
        psi's linear leg   [t, E)   ln(F_E / S_t) / h2
        the dynamic leg    [W, E)   ln(F_E / F_W) / (h2 - h1)

    Flat-carry check: with F_u = S_t exp(c u) all three equal `c`.
    """
    return (float(np.log(F_W / S_t) / h1),
            float(np.log(F_E / S_t) / h2),
            float(np.log(F_E / F_W) / (h2 - h1)))


def forwards(kind, ctx):
    """(F_W, F_E, diag) for one variant on one date.

    `ctx` carries everything the estimators may need, all of it dated strictly
    at or before the trial's own observation instant (24:00 UTC of day t-1):
      cd     the daily-carry array, i   the trial's index into it,
      S_t    the index close of day t-1,
      obs    the date string of day t-1,   by_date  the futures curve archive.
    """
    cd, i, S_t, h1, h2 = ctx["cd"], ctx["i"], ctx["S_t"], ctx["h1"], ctx["h2"]
    if kind in ("fut", "futlock"):
        # `bar` is day t-2: its 08:00-UTC close falls on day t-1, sixteen hours
        # BEFORE the instant `S_t` is observed.  See p19h_futcurve's header.
        F_W, F_E, dg = forwards_from_futures(ctx["by_date"], ctx["perp"],
                                             ctx["bar"], S_t, h1, h2)
        return F_W, F_E, dg
    if kind == "r2":
        c = est_r2(cd, i)
    elif kind == "last":
        c = float(cd[i - 1]) if i >= 1 else float(cd[i])
    elif kind.startswith("trail"):
        c = est_trailing(cd, i, int(kind[5:]))
    else:
        raise ValueError(kind)
    return (float(S_t * np.exp(c * h1)), float(S_t * np.exp(c * h2)),
            dict(ok=True, flat_carry=c))


# ------------------------------------------------------------- implementations
def perp_programme(s_phi, s_psi, dlt, F_W, F_E, S_t, S_W, S_E,
                   idx, fnd, rates, h1, h2):
    """Round 3's implementation, generalised to a per-leg carry rate.

    Returns (ticket_fee, funding_gross, carry_credit, traded_notional).
    With a flat carry this is `run_fee_backtest.py`'s own arithmetic verbatim.
    """
    cW, cE, cLeg = rates
    legs = ((s_phi, F_W, S_t, idx[:h1], fnd[:h1], cW, h1),
            (s_psi, F_E, S_t, idx, fnd, cE, h2),
            (dlt, F_E, S_W, idx[h1:], fnd[h1:], cLeg, h2 - h1))
    gross = credit = 0.0
    for u, F, S_open, ip, fp, c, nd in legs:
        gross += u / F * float(np.dot(ip, fp))
        credit += u / F * S_open * (np.exp(c * nd) - 1.0)
    # the three legs are ONE Deribit perpetual position; only the net change
    # is ever sent to the exchange (round 3's section 4.2, its own 5x correction)
    q1 = s_phi / F_W + s_psi / F_E
    q2 = s_psi / F_E + dlt / F_E
    q = np.array([0.0, q1, q2, 0.0])
    dq = np.abs(np.diff(q))
    S = np.array([S_t, S_W, S_E], float)
    return (float((FEE_PERP_TAKER * dq * S).sum()), float(gross), float(credit),
            float((dq * S).sum()))


def futures_programme(s_phi, s_psi, dlt, F_W, F_E, S_t, S_W, S_E,
                      fut_WE, rates, h1, h2):
    """The dated-futures implementation.

    Two instruments, not one:
      A  the future delivering at W   -- carries phi's linear part from t to W
      B  the future delivering at E   -- carries psi's linear part from t to E
                                         and the dynamic leg from W to E

    Consequences, both of which are real and pull in opposite directions:

    (+) The carry is LOCKED at trade time.  A and B are bought at exactly the
        prices F_W and F_E the forward curve was read from, so their carry
        credit and their carry cost are the SAME NUMBER and cancel identically
        -- the two static legs contribute exactly zero carry-forecast error.
        The dynamic leg is opened at W at the forward `fut_WE` the market quotes
        THEN, so its residual is `dlt/F_E * (fut_WE - S_W F_E/F_W)`: the error
        in forecasting, at t, the basis that would be quoted at W.  Nothing else
        remains.

    (-) A and B are DIFFERENT instruments, so phi's long linear part and psi's
        short one no longer net inside one position.  Round 3 measured that
        netting at 3-5x of the ticket bill, so this is a real cost and it is
        charged here in full rather than waved away.

    Held to delivery, each pays Deribit's 2.5 bp futures delivery fee (round 3
    section 1.2's own fetched schedule); closing early would cost 3.5 bp taker
    instead, so delivery is the cheaper choice and is what is modelled.
    """
    cW, cE, cLeg = rates
    qA = s_phi / F_W                       # BTC per unit notional, delivers at W
    qB1 = s_psi / F_E                      # delivers at E, held t -> W
    qB2 = s_psi / F_E + dlt / F_E          # delivers at E, held W -> E
    tick = FEE_PERP_TAKER * (abs(qA) * S_t + abs(qB1) * S_t
                             + abs(qB2 - qB1) * S_W)
    deliv = FEE_FUT_DELIVERY * (abs(qA) * S_W + abs(qB2) * S_E)
    # carry: static legs cancel exactly; only the dynamic leg has a residual
    resid = dlt / F_E * (fut_WE - S_W * F_E / F_W) if fut_WE is not None else None
    traded = abs(qA) * S_t + abs(qB1) * S_t + abs(qB2 - qB1) * S_W
    slip = MKT_FUT_REL_SPREAD * 0.5 * traded
    return (float(tick), float(deliv), (None if resid is None else float(resid)),
            float(traded), float(slip))
