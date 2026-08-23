"""
Problem 19 applied bridge, crypto round 4: the DATED-FUTURES forward curve.

Candidate fix (b): instead of forecasting the perpetual's funding rate at all,
read the forward straight off Deribit's own quoted DATED FUTURES.  A dated
future's price IS the market's forward -- the carry is locked at trade time,
not accrued daily -- so the carry-forecast error round 3 measured is not merely
reduced, it is structurally removed for any leg actually run on the future.

=== THE 08:00 PROBLEM, WHICH THIS ROUND FOUND THE HARD WAY =================
Deribit's `get_tradingview_chart_data` daily bars are **08:00-UTC aligned**, not
midnight-aligned -- they run [08:00 day d, 08:00 day d+1), matching Deribit's
own 08:00 expiry/settlement time.  Verified two ways: every `ticks` entry in
`btc_perp_daily.json` is stamped 08:00, and `BTC-31DEC21`'s last traded bar is
dated 2021-12-30 while its expiry is 08:00 on 2021-12-31 -- i.e. the bar dated
`d` closes exactly at 08:00 on `d+1`.

The funding archive's `index_close`, which round 2 uses as `S_t`, is the LAST
HOURLY PRINT OF THE UTC CALENDAR DAY (~23:00).  Mixing the two is wrong twice
over, and the first draft of this module did exactly that:

  (1) LOOK-AHEAD.  The bar dated `t-1` closes at 08:00 on day `t` -- eight hours
      AFTER the 00:00 instant at which `S_t` is observed.  Reading it would use
      information that has not happened.
  (2) A SPURIOUS BASIS.  `ln(futures_bar_close / index_close)` compares prices
      nine hours apart, so on a fast-moving day the WHOLE futures strip shifts
      against the index.  Measured against the perpetual's own bar from the same
      endpoint, that mismatch has a standard deviation of **158 bp** and reaches
      -1201/+966 bp.  On 2021-04-22 it made a contract expiring in eight hours
      look 7% below spot, which is impossible in a functioning market.

  It hid, and the reason it hid is worth recording: the mismatch is a COMMON
  shift of the whole strip, so it CANCELS in `b(60) - b(30)` -- which is exactly
  and only what the LP's payoff matrix sees (`Rm = (g_j/g_i)(F_E/F_W)`).  The
  bound was never affected.  What was affected is `X_W = S_W/F_W`,
  `X_E = S_E/F_E`, the option strikes, and the futures-implementation residual.

=== THE FIX, AND THE TIMING CONVENTION IT PINS ============================
Both problems are removed by the same two changes:

  * READ THE BAR DATED `t-2`.  Its close is 08:00 UTC on day `t-1`, which is 16
    hours BEFORE the 00:00-on-day-`t` instant at which `S_t` is observed.
    Strictly ex ante, with a margin, rather than by eight hours too late.
  * MEASURE THE BASIS AGAINST THE PERPETUAL'S OWN BAR FROM THE SAME ENDPOINT
    AND THE SAME BAR DATE.  Numerator and denominator are then the same clock
    and the mismatch cancels identically instead of statistically.

What comes out is a CARRY RATE, not a price, and that rate is then applied to
round 2's own `S_t` over round 2's own horizons -- exactly as the funding-rate
variants do.  This keeps all seven variants structurally identical and differing
only in where the rate comes from:

    observation instant   08:00 UTC on day t-1   (close of the bar dated t-2)
    a contract expiring 08:00 UTC on date E has  tau = (E - bar_date).days - 1
    the W target, 00:00 UTC on day t+30, is      tau = 30 + 2/3  days away
    the E target, 00:00 UTC on day t+60, is      tau = 60 + 2/3  days away

    c_W = b(30 + 2/3) / (30 + 2/3),   F_W = S_t exp(c_W * 30)
    c_E = b(60 + 2/3) / (60 + 2/3),   F_E = S_t exp(c_E * 60)
"""

import json
import os
from datetime import date, datetime, timedelta, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
# a bar dated d closes at 08:00 UTC on d+1; the observation instant round 2 uses
# is 00:00 UTC on day t.  Reading the bar dated t-2 puts the observation 16 h
# early, and the extra 2/3 of a day is added to every target maturity.
BAR_LAG_DAYS = 2            # read the bar dated t - BAR_LAG_DAYS
TARGET_SHIFT = 2.0 / 3.0    # 16 h, from 08:00 on t-1 to 00:00 on t


def _d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def load_perp_closes(path=None):
    """{bar_date_str: close} for BTC-PERPETUAL, from the SAME chart endpoint and
    therefore the SAME 08:00 clock as the dated futures.  This is the basis
    denominator; using the funding archive's index instead is the (1)/(2) bug."""
    p = path or os.path.join(DATA, "btc_perp_daily.json")
    with open(p) as f:
        o = json.load(f)
    r = o.get("result", o)
    out = {}
    for i, ms in enumerate(r["ticks"]):
        t = datetime.fromtimestamp(ms / 1000, timezone.utc)
        out[t.strftime("%Y-%m-%d")] = float(r["close"][i])
    return out


def load_futures(path=None):
    """{bar_date_str: [(tau_days, F_close, instrument), ...]} sorted by tau.

    `tau` is measured from the bar's own CLOSE instant, 08:00 UTC on the day
    after `bar_date`, to the contract's 08:00 UTC expiry -- so for a contract
    expiring on date E, `tau = (E - bar_date).days - 1`.  Only bars that
    actually traded (volume > 0, enforced at fetch time) and still have
    `tau > 0` are kept.
    """
    p = path or os.path.join(DATA, "btc_dated_futures_daily.json")
    with open(p) as f:
        obj = json.load(f)
    by_date = {}
    for nm, rec in obj["instruments"].items():
        E = _d(rec["expiry"])
        for dstr, close, vol in rec["bars"]:
            tau = float((E - _d(dstr)).days - 1)
            if tau <= 0.0:
                continue
            by_date.setdefault(dstr, []).append((tau, float(close), nm))
    for k in by_date:
        by_date[k].sort()
    return by_date, obj


def basis_at(curve_row, S_ref, taus):
    """Log basis b(tau) = ln(F/S_ref) at each requested tau, from one bar date.

    `S_ref` MUST be the perpetual's close from the same bar date, so that
    numerator and denominator share the 08:00 clock.  Returns (b_list,
    mode_list) with mode in {"interp", "extrap_long", "extrap_short", "none"};
    extrapolation holds the RATE b/tau constant, never the basis itself.
    """
    if not curve_row:
        return [None] * len(taus), ["none"] * len(taus)
    t = np.array([r[0] for r in curve_row], float)
    b = np.log(np.array([r[1] for r in curve_row], float) / S_ref)
    out, mode = [], []
    for tt in taus:
        if tt < t[0]:
            out.append(b[0] * tt / t[0])
            mode.append("extrap_short")
        elif tt > t[-1]:
            out.append(b[-1] * tt / t[-1])
            mode.append("extrap_long")
        else:
            out.append(float(np.interp(tt, t, b)))
            mode.append("interp")
    return out, mode


def forwards_from_futures(by_date, perp, bar_date, S_t, h1=30.0, h2=60.0):
    """(F_W, F_E, diagnostics) from the dated-futures curve on `bar_date`.

    `bar_date` must be day `t - 2`, whose close is 08:00 UTC on day `t-1` --
    strictly before the 00:00-on-day-`t` instant at which `S_t` is observed.
    The curve supplies a RATE; the rate is applied to round 2's own `S_t` over
    round 2's own horizons, so this variant differs from the funding-rate
    variants in nothing but where the rate came from.
    """
    row = by_date.get(bar_date, [])
    S_ref = perp.get(bar_date)
    if S_ref is None or not row:
        return None, None, dict(ok=False, n_contracts=len(row))
    tW, tE = h1 + TARGET_SHIFT, h2 + TARGET_SHIFT
    (bW, bE), (mW, mE) = basis_at(row, S_ref, [tW, tE])
    cW, cE = bW / tW, bE / tE
    return (float(S_t * np.exp(cW * h1)), float(S_t * np.exp(cE * h2)),
            dict(ok=True, n_contracts=len(row), mode_W=mW, mode_E=mE,
                 tau_min=row[0][0], tau_max=row[-1][0],
                 S_ref=S_ref, basis_W=bW, basis_E=bE, carry_W=cW, carry_E=cE,
                 used=[r[2] for r in row][:8]))


def implied_leg_carry(F_W, F_E, h1=30.0, h2=60.0):
    """The forward-implied carry rate over the LEG [W, E], per day.

    This is the only thing about the forward curve the LP's payoff matrix sees:
    `Rm = (g_j/g_i) * (F_E/F_W)`.  A dated-futures construction lets the leg
    carry differ from the front carry; round 2's flat extrapolation forces them
    equal by construction.
    """
    return float(np.log(F_E / F_W) / (h2 - h1))
