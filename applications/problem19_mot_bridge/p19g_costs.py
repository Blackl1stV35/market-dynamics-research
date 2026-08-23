"""
Problem 19 applied bridge, crypto round 3: a REAL, ITEMISED transaction-cost
model for round 2's semi-static superhedge, built on Deribit's own published
fee schedule and funding specification.

Round 2 (`deribit_btc_shortchain_backtest.md`) closed with audit item A8: "No
transaction costs, anywhere."  This module supplies them.  Nothing here is
estimated from memory; every rate is transcribed from the two Deribit pages
cited in section 1 of `deribit_btc_fee_aware_check.md` and reproduced verbatim
in the constants below.

=== WHAT THE HEDGE ACTUALLY TRADES ==========================================
Round 2's semi-static superhedge, read off the LP dual, is

    H(X_W, X_E) = phi(X_W) + psi(X_E) + delta(X_W) * (X_E - X_W),

with X_u = S_u / F_{t,u} the forward-normalised price and phi, psi, delta
piecewise-linear interpolants of node vectors on the common grid.  Implemented
on Deribit that is FOUR distinct traded objects, and it is worth being explicit
because the trade schedule is what the cost model prices:

  at t   a strip of W-expiry options replicating phi's curvature,
         a strip of E-expiry options replicating psi's curvature,
         a forward/perp position for phi's and psi's LINEAR parts;
  at W   the phi strip settles (delivery fees on whatever is ITM),
         phi's forward leg closes,
         the DYNAMIC leg opens: delta(X_W) units of forward exposure;
  at E   the psi strip settles, psi's forward leg closes,
         the dynamic leg closes.

The dynamic leg is therefore a SINGLE BUY-AND-HOLD position -- opened once at W
and closed once at E -- not a continuously rebalanced delta hedge.  That is what
"semi-static" means, and it is the single most important structural fact for
costing: the dynamic leg's exposure to TRADING fees is two tickets per trial,
while its exposure to FUNDING is 30 days of carry on a position that round 2's
section 6 C1 measures running to +72 units of notional at the grid's low end.

=== THE UNITS, STATED ONCE ==================================================
Everything is a fraction of the structure's USD notional N.  A Deribit inverse
option contract pays (S_T - K)^+ USD, i.e. F * (x - kappa)^+ in normalised
units, so replicating N * w * (x - kappa)^+ takes  w * N / F  contracts.  A
Deribit fee of `r` (a fraction of the underlying, e.g. 3 bps) charged per
contract is r * S_trade USD, so as a fraction of N it is

    w * (N / F) * r * S_trade / N  =  w * r * S_trade / F,

and the option cap `min(fee, 12.5% of premium)` becomes, per contract,
min(r * S_trade / F, 0.125 * c) with c the option's price in normalised units.
Both terms are then multiplied by |w|.  This is why the cap is grid-robust: the
sum over breakpoints is a Riemann sum of  integral |phi''(x)| min(r S/F, 0.125
c(x)) dx  and converges as the grid refines (verified in the note's section 3).
"""

import numpy as np

# ------------------------------------------------------------------ FEE TABLE
# https://support.deribit.com/hc/en-us/articles/25944746248989-Fees
# page "Updated August 17, 2026", retrieved 2026-08-23.  STANDARD (non-VIP) tier.
FEE_OPT_MAKER = 3.0e-4        # 3 bps of the UNDERLYING
FEE_OPT_TAKER = 3.0e-4        # identical for maker and taker on options
FEE_OPT_CAP = 0.125           # "can never be higher than 12.5% of the option's value"
FEE_OPT_DELIVERY = 1.5e-4     # settlement at expiry; same 12.5%-of-premium cap
FEE_PERP_MAKER = 1.5e-4       # 1.5 bps of the underlying
FEE_PERP_TAKER = 3.5e-4       # 3.5 bps
FEE_BLOCK_OPT = 3.0e-4        # block trades: maker == taker
FEE_BLOCK_PERP = 2.5e-4

# Round 2 section 3.2's MEASURED market, used only for the (separately reported,
# clearly-labelled) execution-slippage line -- it is not a fee.
MKT_SPREAD_FRAC_SPOT = 0.0010     # median quoted spread, 2026-10-30 BTC chain
MKT_REL_SPREAD = 0.0253           # median (ask-bid)/mid on the same chain
TICK_FRAC_UNDERLYING = 1.0e-4     # Deribit option tick = 0.0001 BTC


# ------------------------------------------------------- static-leg strip
def strip_weights(x, f, ref=1.0):
    """
    Exact decomposition of the piecewise-linear interpolant of `f` on nodes `x`
    into cash + forward + a strip of OTM European options struck at the interior
    nodes:

        f(u) = f(ref) + s(ref) (u - ref)
                      + sum_{x_j > ref} w_j (u - x_j)^+
                      + sum_{x_j < ref} w_j (x_j - u)^+ ,

        w_j = s_j - s_{j-1}   (the jump in slope at the interior node x_j).

    This is exact for a piecewise-linear f -- the "second derivative" is a sum of
    point masses at the breakpoints -- so no replication error is introduced by
    the decomposition itself.  Only the two END nodes are not breakpoints: the
    interpolant is extended linearly beyond them, whereas round 2's
    `hedge_value_at` CLIPS.  Round 2 reports 0/275 dates with the realised pair
    outside the grid, so the two agree on every date that is actually costed.

    Returns (kappa, w, f_ref, s_ref) with kappa the interior nodes.
    """
    x = np.asarray(x, float)
    f = np.asarray(f, float)
    s = np.diff(f) / np.diff(x)                    # slope of each segment
    w = np.diff(s)                                 # jump at interior nodes
    kap = x[1:-1]
    j = int(np.clip(np.searchsorted(x, ref, side="right") - 1, 0, len(s) - 1))
    return kap, w, float(np.interp(ref, x, f)), float(s[j])


def otm_prices(grid, q, kappa, ref=1.0):
    """
    The undiscounted OTM European price at each strike, taken from the SAME
    discrete marginal the LP prices with -- puts below `ref`, calls above.  Using
    the LP's own marginal rather than a separate pricer is what makes the fee cap
    internally consistent: the cap is 12.5% of the premium a market that agrees
    with the quoted smile would charge.
    """
    grid = np.asarray(grid, float)
    q = np.asarray(q, float)
    kap = np.asarray(kappa, float)
    d = grid[None, :] - kap[:, None]
    call = (q[None, :] * np.maximum(d, 0.0)).sum(axis=1)
    put = (q[None, :] * np.maximum(-d, 0.0)).sum(axis=1)
    return np.where(kap >= ref, call, put)


def option_leg_cost(grid, q, node_vals, F, S_trade, ref=1.0,
                    fee=FEE_OPT_TAKER, cap=FEE_OPT_CAP,
                    slip_abs=None, slip_rel=None, tick=TICK_FRAC_UNDERLYING):
    """
    Cost of putting on one static leg (`phi` at W or `psi` at E), as a fraction
    of the structure's notional.

    Returns a dict with the fee, the (separately reported) execution slippage,
    the strip's total contract count per unit notional, and the diagnostics the
    note's section 3 tabulates.
    """
    kap, w, f_ref, s_ref = strip_weights(grid, node_vals, ref)
    c = otm_prices(grid, q, kap, ref)
    aw = np.abs(w)
    per_contract_fee = np.minimum(fee * S_trade / F, cap * c)
    fee_tot = float((aw * per_contract_fee).sum())
    uncapped = float((aw * (fee * S_trade / F)).sum())

    out = dict(n_strikes=int((aw > 1e-12).sum()),
               contracts=float(aw.sum()),         # per unit notional
               fee=fee_tot, fee_uncapped=uncapped,
               cap_saving=uncapped - fee_tot,
               frac_capped=float((cap * c < fee * S_trade / F).mean()
                                 if len(c) else 0.0),
               fwd_units=s_ref, cash=f_ref,
               premium=float((w * c).sum()))
    if slip_abs is not None:
        # half-spread per contract, floored at half a tick, bracketed by the
        # measured ABSOLUTE median half-spread and the measured RELATIVE one.
        half_tick = 0.5 * tick * S_trade / F
        hi = np.full(len(kap), max(0.5 * slip_abs * S_trade / F, half_tick))
        lo = np.maximum(0.5 * slip_rel * c, half_tick)
        out["slip_abs"] = float((aw * hi).sum())
        out["slip_rel"] = float((aw * lo).sum())
    return out


def option_delivery_cost(grid, node_vals, F, S_settle, X_real, ref=1.0,
                         fee=FEE_OPT_DELIVERY, cap=FEE_OPT_CAP):
    """
    Deribit charges a delivery fee on settlement at expiry (1.5 bps of the
    underlying, same 12.5%-of-value cap; daily options exempt).  A superhedge is
    held to expiry, so every strike that finishes IN the money pays it -- long or
    short.  Priced on the REALISED path, which is what makes it path-dependent
    and why it is computed here rather than at trade time.
    """
    kap, w, _, _ = strip_weights(grid, node_vals, ref)
    intr = np.where(kap >= ref, np.maximum(X_real - kap, 0.0),
                    np.maximum(kap - X_real, 0.0))
    itm = intr > 0.0
    per = np.minimum(fee * S_settle / F, cap * intr)
    return float((np.abs(w) * np.where(itm, per, 0.0)).sum()), int(itm.sum())


# ------------------------------------------------------- dynamic / perp leg
def perp_leg_cost(units, F, S_open, S_close, idx_path, fund_path,
                  carry_ex_ante_daily, n_days,
                  fee_open=FEE_PERP_TAKER, fee_close=FEE_PERP_TAKER):
    """
    Cost of one buy-and-hold perpetual leg of `units` units of F-forward
    exposure, opened at `S_open` and closed at `S_close`, over `n_days` days
    whose realised index levels are `idx_path` and whose realised per-day funding
    sums are `fund_path` (Deribit's own `interest_1h`, summed over each UTC day
    -- the project already holds 48,026 of these records).

    Three numbers come back and the distinction between them is the whole point:

      fee      trading fees on the two tickets (open + close).  Deribit charges
               1.5 bps maker / 3.5 bps taker of the underlying notional.

      funding_gross
               the funding ACTUALLY paid over the window,
                   units / F * sum_d S_d * f_d,
               with longs paying when f > 0.  This is the real cash that moves,
               and it is the number that has never appeared anywhere in rounds
               1-2.

      carry_credit
               the carry round 2's own arithmetic ALREADY gave the hedge.  The
               backtest normalises by forwards F_u = S_t exp(carry_t * u), so the
               dynamic term delta * (X_E - X_W) is a fair, zero-cost forward
               trade whose P&L is already net of the carry priced at t:
                   units / F * S_open * (exp(carry_t * n_days) - 1).

      funding_net = funding_gross - carry_credit
               the INCREMENTAL cost relative to round 2's own accounting -- i.e.
               the carry-forecast error, realised funding minus the funding the
               forward curve was built from.  This, not the gross figure, is what
               must be subtracted from round 2's numbers, and reporting the gross
               figure alone would overstate the damage exactly as reporting only
               the net figure would hide the size of the position being run.
    """
    u = float(units)
    notional_open = abs(u) * S_open / F
    notional_close = abs(u) * S_close / F
    fee = fee_open * notional_open + fee_close * notional_close
    gross = u / F * float(np.dot(idx_path, fund_path))
    credit = u / F * S_open * (np.exp(carry_ex_ante_daily * n_days) - 1.0)
    return dict(fee=float(fee), funding_gross=float(gross),
                carry_credit=float(credit), funding_net=float(gross - credit),
                notional=float(abs(u) * S_open / F), units=u)


def perp_tickets(qs, idx_at_change, fee=FEE_PERP_TAKER):
    """
    Ticket cost of the NETTED perpetual programme.

    `perp_leg_cost` prices each forward leg separately, which is right for
    funding and for the carry credit -- both are linear in the position, so
    netting cannot change them -- and WRONG for trading fees, which are paid on
    what is actually sent to the exchange.  A single perpetual is a single
    Deribit position: phi's long linear part and psi's short one offset inside
    it, and only the net change is ever traded.  Not netting overstates the
    ticket bill by a large factor (measured at ~5x on the live 2026-08-23 chain),
    so it is corrected here rather than left as a conservative fudge.

    `qs` is the net position (BTC per unit of structure notional) held over each
    consecutive sub-window; `idx_at_change` the index level at each change point,
    one longer than `qs` (the last entry is the close).  Returns the total fee as
    a fraction of notional, plus the traded sizes so the note can report them.
    """
    q = np.concatenate([[0.0], np.asarray(qs, float), [0.0]])
    dq = np.abs(np.diff(q))
    S = np.asarray(idx_at_change, float)
    return float((fee * dq * S).sum()), dq, (dq * S)
