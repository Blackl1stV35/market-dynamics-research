"""
Problem 19 applied bridge, crypto round 4: the DATED-FUTURES forward curve.

Candidate fix (b): instead of forecasting the perpetual's funding rate at all,
read the forward straight off Deribit's own quoted DATED FUTURE at (or around)
the horizon the hedge actually needs.  A dated future's price IS the market's
forward -- the carry is locked at trade time, not accrued daily -- so the
carry-forecast error that round 3 measured at 86-128 bp of dispersion is not
merely reduced, it is structurally removed.

=== THE TIMING CONVENTION, STATED ONCE, BECAUSE LOOK-AHEAD LIVES HERE ======
Round 2 observes the trial's spot as `S_t = ix[ds[i-1]][0]`, the index CLOSE of
day t-1, i.e. the level at 00:00 UTC of day t.  Every futures price used here is
therefore also the CLOSE of day t-1 -- the last print strictly before the same
instant.  No bar dated t or later is ever read.  The horizons are measured from
that same instant:

    observation   24:00 UTC on day t-1      ( = 00:00 UTC on day t )
    F_W  matures  00:00 UTC on day t+30     tau = 30.0 days
    F_E  matures  00:00 UTC on day t+60     tau = 60.0 days
    a dated future `BTC-<D><MON><YY>` expires 08:00 UTC on its date E, so
    seen from the observation instant its own tau is  (E - t).days - 2/3  days.

=== WHY AN INTERPOLATION IS NEEDED AT ALL =================================
Deribit lists weeklies, monthlies and quarterlies, so a future maturing exactly
30 or 60 days out almost never exists.  What does exist, on essentially every
date, is a pair that BRACKETS each target.  The quantity interpolated is the
LOG BASIS  b(tau) = ln(F(tau) / S),  linearly in tau, which is the standard
construction and is exact whenever the carry rate is piecewise constant in
maturity.  Extrapolation beyond the longest listed maturity is done at a
CONSTANT RATE (b/tau held flat), never at a constant basis, and every date
records which case it used so section 5 can report the mix.
"""

import json
import os
from datetime import date, timedelta

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
EXPIRY_HOUR_FRAC = 8.0 / 24.0


def _d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def load_futures(path=None):
    """{obs_date_str: [(tau_days, F_close, instrument), ...]} sorted by tau.

    `tau` is measured from 24:00 UTC of the observation date, which is the
    instant round 2 observes `S_t` at.  Only bars that actually traded (volume
    > 0, enforced at fetch time) and that still have `tau > 0` are kept.
    """
    p = path or os.path.join(DATA, "btc_dated_futures_daily.json")
    with open(p) as f:
        obj = json.load(f)
    by_date = {}
    for nm, rec in obj["instruments"].items():
        E = _d(rec["expiry"])
        for dstr, close, vol in rec["bars"]:
            tau = (E - _d(dstr)).days - (1.0 - EXPIRY_HOUR_FRAC)
            if tau <= 0.0:
                continue
            by_date.setdefault(dstr, []).append((float(tau), float(close), nm))
    for k in by_date:
        by_date[k].sort()
    return by_date, obj


def basis_at(curve_row, S, taus):
    """Log basis b(tau) = ln(F/S) at each requested tau, from one day's curve.

    Returns (b_list, mode_list) with mode in {"interp", "extrap_long",
    "extrap_short", "none"}.  `extrap_*` hold the RATE b/tau constant, which is
    the conservative choice: holding the basis itself constant would imply zero
    carry beyond the last listed maturity.
    """
    if not curve_row:
        return [None] * len(taus), ["none"] * len(taus)
    t = np.array([r[0] for r in curve_row], float)
    b = np.log(np.array([r[1] for r in curve_row], float) / S)
    out, mode = [], []
    for tt in taus:
        if tt <= t[0]:
            out.append(b[0] * tt / t[0])
            mode.append("extrap_short" if tt < t[0] else "interp")
        elif tt >= t[-1]:
            out.append(b[-1] * tt / t[-1])
            mode.append("extrap_long" if tt > t[-1] else "interp")
        else:
            out.append(float(np.interp(tt, t, b)))
            mode.append("interp")
    return out, mode


def forwards_from_futures(by_date, obs_date_str, S_t, h1=30.0, h2=60.0):
    """(F_W, F_E, diagnostics) from the dated-futures curve observed at the
    CLOSE of `obs_date_str` -- which must be the day BEFORE the trial date."""
    row = by_date.get(obs_date_str, [])
    (bW, bE), (mW, mE) = basis_at(row, S_t, [h1, h2])
    if bW is None or bE is None:
        return None, None, dict(ok=False, n_contracts=0)
    return (float(S_t * np.exp(bW)), float(S_t * np.exp(bE)),
            dict(ok=True, n_contracts=len(row), mode_W=mW, mode_E=mE,
                 tau_min=row[0][0], tau_max=row[-1][0],
                 basis_W=bW, basis_E=bE,
                 carry_W=bW / h1, carry_E=bE / h2,
                 used=[r[2] for r in row][:8]))


def implied_leg_carry(F_W, F_E, h1=30.0, h2=60.0):
    """The forward-implied carry rate over the LEG [W, E], per day.

    This is the only thing about the forward curve the LP's payoff matrix sees:
    `Rm = (g_j / g_i) * (F_E / F_W)`.  A dated-futures construction lets the leg
    carry differ from the front carry; round 2's flat extrapolation forces them
    to be equal by construction.
    """
    return float(np.log(F_E / F_W) / (h2 - h1))
