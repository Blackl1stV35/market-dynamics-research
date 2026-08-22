"""
Problem 19 applied bridge, ROUND 2: the maturity calendars under test.

All four span the SAME payoff horizon -- today (S_0 = spot) out to 2027-03-19,
209 calendar days -- and differ ONLY in how densely that horizon is subdivided by
quoted maturities.  That is the whole experiment: round 1's own diagnosis
(spx_first_test.md 8.2b, 10(d)) was that the model-free width is bought down by
"quoting density along the calendar", with 49% of its band coming from a single
91-day gap.  Holding the horizon fixed and sweeping the density is the direct
test of that claim.

  M4   round 1's exact calendar        4 legs, gaps 27/28/63/91   mean gap 52.2
  M7   every standard SPX monthly      7 legs, gaps 27..35        mean gap 29.9
  W12  ~fortnightly, mixed roots      12 legs, gaps 10..28        mean gap 17.4
  W23  every quoted expiry available  23 legs, gaps  1..28        mean gap  9.1

Root choice: at each date the root with MORE live two-sided pairs is used, so
`SPX` (third-Friday, AM-settled) at the monthly dates and `SPXW` (PM-settled)
elsewhere.  Mixing is legitimate for a chain cost -- the monitoring times are
still strictly increasing (a Friday AM settlement print precedes that day's
close, and no two selected maturities share a date) -- and the resulting
half-session timing wobble is ~0.5/365 of a year, i.e. 0.05% of sqrt(T) at the
27-day maturity and less further out.  It is recorded in the note's audit rather
than smoothed over.
"""

from datetime import date

D = date

# (expiry, root, dte-as-of-2026-08-22)
M4 = [(D(2026, 9, 18), "SPX"),
      (D(2026, 10, 16), "SPX"),
      (D(2026, 12, 18), "SPX"),
      (D(2027, 3, 19), "SPX")]

M7 = [(D(2026, 9, 18), "SPX"),      # 27
      (D(2026, 10, 16), "SPX"),     # 55
      (D(2026, 11, 20), "SPX"),     # 90
      (D(2026, 12, 18), "SPX"),     # 118
      (D(2027, 1, 15), "SPX"),      # 146
      (D(2027, 2, 19), "SPX"),      # 181
      (D(2027, 3, 19), "SPX")]      # 209

W12 = [(D(2026, 9, 18), "SPX"),     # 27
       (D(2026, 9, 30), "SPXW"),    # 39
       (D(2026, 10, 16), "SPX"),    # 55
       (D(2026, 10, 30), "SPXW"),   # 69
       (D(2026, 11, 20), "SPX"),    # 90
       (D(2026, 11, 30), "SPXW"),   # 100
       (D(2026, 12, 18), "SPX"),    # 118
       (D(2026, 12, 31), "SPXW"),   # 131
       (D(2027, 1, 15), "SPX"),     # 146
       (D(2027, 1, 29), "SPXW"),    # 160
       (D(2027, 2, 19), "SPX"),     # 181
       (D(2027, 3, 19), "SPX")]     # 209

W23 = [(D(2026, 9, 18), "SPX"),     # 27
       (D(2026, 9, 21), "SPXW"),    # 30
       (D(2026, 9, 22), "SPXW"),    # 31
       (D(2026, 9, 23), "SPXW"),    # 32
       (D(2026, 9, 24), "SPXW"),    # 33
       (D(2026, 9, 25), "SPXW"),    # 34
       (D(2026, 9, 28), "SPXW"),    # 37
       (D(2026, 9, 29), "SPXW"),    # 38
       (D(2026, 9, 30), "SPXW"),    # 39
       (D(2026, 10, 2), "SPXW"),    # 41
       (D(2026, 10, 5), "SPXW"),    # 44
       (D(2026, 10, 16), "SPX"),    # 55
       (D(2026, 10, 30), "SPXW"),   # 69
       (D(2026, 11, 3), "SPXW"),    # 73
       (D(2026, 11, 4), "SPXW"),    # 74
       (D(2026, 11, 20), "SPX"),    # 90
       (D(2026, 11, 30), "SPXW"),   # 100
       (D(2026, 12, 18), "SPX"),    # 118
       (D(2026, 12, 31), "SPXW"),   # 131
       (D(2027, 1, 15), "SPX"),     # 146
       (D(2027, 1, 29), "SPXW"),    # 160
       (D(2027, 2, 19), "SPX"),     # 181
       (D(2027, 3, 19), "SPX")]     # 209

CALENDARS = {"M4": M4, "M7": M7, "W12": W12, "W23": W23}
ASOF = D(2026, 8, 22)


def gaps(cal):
    """Gap in days between consecutive monitoring dates, leg 1 measured from today."""
    dtes = [(e - ASOF).days for e, _ in cal]
    return [dtes[0]] + [b - a for a, b in zip(dtes, dtes[1:])]


def describe(cal):
    g = gaps(cal)
    return dict(n_legs=len(cal), dte_first=(cal[0][0] - ASOF).days,
                dte_last=(cal[-1][0] - ASOF).days, gaps=g,
                mean_gap=sum(g) / len(g), max_gap=max(g),
                roots=sorted({r for _, r in cal}))
