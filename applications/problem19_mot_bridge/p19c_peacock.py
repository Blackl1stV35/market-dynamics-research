"""
Problem 19 applied bridge, ROUND 2: the convex-order / peacock check across ALL
consecutive pairs of an arbitrary maturity calendar.

This is a direct generalisation of p19b_calendar.py (round 1), which ran the same
three tests on exactly three consecutive pairs of widely spaced monthlies.  On
the dense weekly calendar there are 22 consecutive pairs, eight of them ONE
CALENDAR DAY apart -- a far more stringent test, because over one day the two
call curves differ by ~0.8% of a per-leg standard deviation and the required
inequality c_i(kappa) <= c_{i+1}(kappa) has almost no room.  If real quoted
weekly SPX options violate convex order anywhere, this is where it shows.

Tests per consecutive pair (identical definitions to round 1):
  C1  MID        : c_i^mid(kappa) <= c_j^mid(kappa) at every common quoted kappa,
                   the longer slice linearly interpolated (which OVERSTATES a
                   convex function, so detected violations are conservative)
  C2  EXECUTABLE : bid_i(kappa) > ask_j(kappa)?  -- the only version a trader
                   could actually lift
  C3  SVI        : the same test on the SVI-smoothed continuous densities, with
                   the violation region located against the fitted kappa range

Put quotes are converted to calls by exact put-call parity using each slice's own
fitted (D, F), so both wings are usable.
"""

import numpy as np

from p19b_calendar import normalised_call_curves
from p19b_marginals import KGRID
from p19b_svi import FIT_MAX_RELSPREAD, FIT_MIN_MID, svi_density_k


def fitted_kappa_range(s):
    q = [r for r in s["quotes"]
         if r["mid"] >= FIT_MIN_MID and (r["ask"] - r["bid"]) / r["mid"] <= FIT_MAX_RELSPREAD]
    return min(r["K"] for r in q) / s["F"], max(r["K"] for r in q) / s["F"]


def raw_quote_pairs(slices):
    """C1/C2 on the RAW quotes, for every consecutive pair of `slices`."""
    curves = [normalised_call_curves(s) for s in slices]
    out = []
    for i in range(len(slices) - 1):
        j = i + 1
        ki, bi, mi, ai = curves[i]
        kj, bj, mj, aj = curves[j]
        lo, hi = max(ki.min(), kj.min()), min(ki.max(), kj.max())
        sel = (ki >= lo) & (ki <= hi)
        kk = ki[sel]
        if len(kk) == 0:
            out.append(dict(pair=f"{slices[i]['expiry']} -> {slices[j]['expiry']}",
                            n_tested=0, skipped=True))
            continue
        d_mid = np.interp(kk, kj, mj) - mi[sel]
        d_exe = np.interp(kk, kj, aj) - bi[sel]
        w = int(np.argmin(d_mid))
        DF = slices[i]["D"] * slices[i]["F"]
        out.append(dict(
            pair=f"{slices[i]['expiry']} -> {slices[j]['expiry']}",
            dte_i=slices[i]["dte"], dte_j=slices[j]["dte"],
            gap_days=slices[j]["dte"] - slices[i]["dte"],
            root_i=slices[i]["root"], root_j=slices[j]["root"],
            kappa_lo=float(lo), kappa_hi=float(hi), n_tested=int(sel.sum()),
            mid_violations=int(np.sum(d_mid < 0)),
            mid_worst=float(d_mid.min()), mid_worst_kappa=float(kk[w]),
            mid_worst_index_points=float(d_mid.min() * DF),
            executable_violations=int(np.sum(d_exe < 0)),
            executable_worst=float(d_exe.min()),
            executable_worst_kappa=float(kk[int(np.argmin(d_exe))]),
            skipped=False))
    return out


def svi_put_curves(slices, kaps):
    """kappa -> E[(kappa - X)^+] under each slice's SVI density (method A)."""
    xx = np.exp(KGRID)
    out = []
    for s in slices:
        pk = svi_density_k(KGRID, s["svi"]["theta"])
        out.append(np.array([float(np.trapezoid(np.maximum(k - xx, 0.0) * pk, KGRID))
                             for k in kaps]))
    return out


def svi_pairs(slices, kaps=None):
    """C3 on the SVI-smoothed densities, for every consecutive pair."""
    if kaps is None:
        kaps = np.exp(np.linspace(np.log(0.04), np.log(3.0), 4000))
    puts = svi_put_curves(slices, kaps)
    out = []
    for i in range(len(slices) - 1):
        d = puts[i + 1] - puts[i]
        v = d < -1e-14
        fa, fb = fitted_kappa_range(slices[i]), fitted_kappa_range(slices[i + 1])
        out.append(dict(
            pair=f"{slices[i]['expiry']} -> {slices[i+1]['expiry']}",
            gap_days=slices[i + 1]["dte"] - slices[i]["dte"],
            n_tested=len(kaps), violations=int(v.sum()),
            worst=float(d.min()), worst_kappa=float(kaps[int(np.argmin(d))]),
            violation_kappa_lo=float(kaps[v].min()) if v.any() else None,
            violation_kappa_hi=float(kaps[v].max()) if v.any() else None,
            max_fitted_kappa=float(max(fa[1], fb[1])),
            min_fitted_kappa=float(min(fa[0], fb[0])),
            violations_inside_fitted=int(np.sum(
                v & (kaps >= min(fa[0], fb[0])) & (kaps <= max(fa[1], fb[1])))),
        ))
    return out


def discrete_pairs(grid, qs, labels):
    """The same check on the DISCRETISED marginals the LP actually consumes."""
    kaps = grid
    puts = [np.array([float(q @ np.maximum(k - grid, 0.0)) for k in kaps]) for q in qs]
    out = []
    for i in range(len(qs) - 1):
        d = puts[i + 1] - puts[i]
        out.append(dict(pair=f"{labels[i]} -> {labels[i+1]}",
                        n_tested=len(kaps),
                        violations=int(np.sum(d < -1e-12)),
                        worst=float(d.min()),
                        worst_kappa=float(kaps[int(np.argmin(d))]),
                        mean_i=float(qs[i] @ grid), mean_j=float(qs[i + 1] @ grid)))
    return out
