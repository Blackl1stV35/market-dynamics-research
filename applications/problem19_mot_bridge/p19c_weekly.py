"""
Problem 19 applied bridge, ROUND 2 (weekly-calendar test), step 1:
extract the WEEKLY `SPXW` expiry calendar from the already-committed raw CBOE
snapshot and assess its quote quality with exactly the same criteria round 1
applied to the standard monthly `SPX` root.

Round 1 used only four widely spaced third-Friday `SPX` expiries (27 / 55 / 118 /
209 dte) and left the 42 `SPXW` weeklies in the same snapshot untouched.  Its own
diagnosis (spx_first_test.md 8.2b) was that 49% of the model-free band came from
the single 91-day gap between the last two of those maturities, and that the
lever on the width is "quoting density along the calendar".  This round tests
that claim directly, so the first thing that has to be established is whether the
weekly quotes are good enough to carry the test at all.

W1  per weekly expiry: contract count, live two-sided coverage, median relative
    spread, strike range and near-the-money strike density (the statistic that
    actually matters for Breeden-Litzenberger, and which round 1 never had to
    look at because the monthlies are uniformly dense)
W2  put-call parity per weekly expiry -> implied F(T), D(T), parity residual,
    and the fraction of strikes where the residual escapes the quoted spread
W3  a side-by-side of the weekly slices against round 1's four monthlies on the
    same statistics, so any degradation is visible rather than assumed
"""

import json
import os
from collections import defaultdict
from datetime import date

import numpy as np

from p19b_inspect import RES, load_chain, parse_options, is_live
from p19b_parity import build_pairs, mid, parity_fit

ASOF = date(2026, 8, 22)
MONTHLY_R1 = [date(2026, 9, 18), date(2026, 10, 16),
              date(2026, 12, 18), date(2027, 3, 19)]

OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def near_money_density(pairs_at_K, F, band=0.05):
    """
    Number of live two-sided strikes inside +-`band` of the forward, and the
    median strike spacing there, in index points and in % of F.  This is the
    statistic Breeden-Litzenberger accuracy actually depends on.
    """
    Ks = np.array(sorted(K for K, cp in pairs_at_K.items() if "C" in cp or "P" in cp))
    m = (Ks >= (1 - band) * F) & (Ks <= (1 + band) * F)
    Kn = Ks[m]
    if len(Kn) < 2:
        return dict(n=int(len(Kn)), spacing=None, spacing_rel=None)
    d = np.median(np.diff(Kn))
    return dict(n=int(len(Kn)), spacing=float(d), spacing_rel=float(d / F))


def slice_stats(opts_by_key, key, spot):
    """(expiry, root) -> full data-quality row, or None if too thin to fit."""
    exp, root = key
    dte = (exp - ASOF).days
    at_K = opts_by_key[key]
    fit = parity_fit(at_K)
    if fit is None:
        return None
    F = fit["F"]
    live = [o for cp in at_K.values() for o in cp.values()]
    spr = np.median([(o["ask"] - o["bid"]) / (0.5 * (o["ask"] + o["bid"])) for o in live])
    nm = near_money_density(at_K, F)
    return dict(expiry=str(exp), root=root, dte=dte, T=dte / 365.25,
                n_live=len(live), n_pairs=fit["n_pairs"],
                median_rel_spread=float(spr),
                K_lo=fit["K_lo"], K_hi=fit["K_hi"],
                kappa_lo=fit["K_lo"] / F, kappa_hi=fit["K_hi"] / F,
                F=F, D=fit["D"], fwd_over_spot=F / spot - 1.0,
                resid_rms=fit["resid_rms"],
                resid_bp_of_F=1e4 * fit["resid_rms"] / F,
                frac_outside_spread=fit["frac_outside_spread"],
                nm_strikes=nm["n"], nm_spacing=nm["spacing"],
                nm_spacing_rel=nm["spacing_rel"])


def main():
    raw = load_chain("spx_cboe_raw.json")
    spot = raw["data"]["current_price"]
    spx = parse_options(raw)
    pairs = build_pairs(spx)                       # live quotes only

    log("=" * 108)
    log("W1/W2  THE WEEKLY (SPXW) EXPIRY CALENDAR IN THE ROUND-1 SNAPSHOT")
    log("=" * 108)
    log(f"  snapshot pulled {raw['timestamp']}, spot {spot}")
    roots = defaultdict(set)
    for o in spx:
        roots[o["root"]].add(o["expiry"])
    for r in sorted(roots):
        fut = sorted(e for e in roots[r] if (e - ASOF).days > 0)
        log(f"  root {r}: {len(roots[r])} expiries, {len(fut)} in the future, "
            f"dte {min((e-ASOF).days for e in fut)}..{max((e-ASOF).days for e in fut)}")
    log()

    rows = []
    for key in sorted(pairs):
        exp, root = key
        if (exp - ASOF).days <= 0:
            continue
        r = slice_stats(pairs, key, spot)
        if r is not None:
            rows.append(r)
    OUT["W1_all_slices"] = rows

    hdr = (f"  {'expiry':<12}{'root':<6}{'dte':>5}{'live':>6}{'pairs':>7}{'medspr':>8}"
           f"{'kap_lo':>8}{'kap_hi':>8}{'F':>9}{'D':>8}{'resid':>8}{'bp':>6}"
           f"{'out%':>6}{'nmK':>5}{'dK':>6}{'dK%':>7}")
    log("  ALL live-quoted future expiries (both roots), sorted by dte:")
    log(hdr)
    for r in rows:
        star = " *" if (date.fromisoformat(r["expiry"]) in MONTHLY_R1) else "  "
        log(f"  {r['expiry']:<12}{r['root']:<6}{r['dte']:>5}{r['n_live']:>6}{r['n_pairs']:>7}"
            f"{100*r['median_rel_spread']:>7.2f}%{r['kappa_lo']:>8.3f}{r['kappa_hi']:>8.3f}"
            f"{r['F']:>9.1f}{r['D']:>8.5f}{r['resid_rms']:>8.3f}{r['resid_bp_of_F']:>6.1f}"
            f"{100*r['frac_outside_spread']:>5.1f}%{r['nm_strikes']:>5}"
            f"{(r['nm_spacing'] or 0):>6.0f}{100*(r['nm_spacing_rel'] or 0):>6.2f}%{star}")
    log("  (* = one of round 1's four selected monthly maturities)")

    with open(os.path.join(RES, "weekly_calendar.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, "weekly_calendar_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
