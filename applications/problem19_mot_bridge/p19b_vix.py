"""
Stretch goal (scoped, not the core deliverable): what the VIX side of a joint
SPX+VIX mixed-cone problem would need, and the one piece of it that CAN be
settled with this snapshot -- whether the VIX marginals satisfy the ORDER
condition attempt 4's mixed-cone collapse requires.

Why the SPX machinery does not transfer verbatim.  Each VIX option expiring at T
settles against VIX_T (equivalently against the T-expiry VIX future at its own
settlement), so the marginals extracted are the laws of VIX_T for a sequence of
T -- a family of laws of the SAME index at different dates, exactly the SMOT
setup.  But VIX is mean-reverting and NOT traded, so (VIX_T)_T is not a
martingale in T: the futures curve is in contango, E^Q[VIX_T] = F_vix(T) is
INCREASING, so the relevant cone is K = R_+ (submartingale) rather than the
K = {0} of SPX or the K = R_- the supermartingale statements default to.
Attempt 4's trichotomy covers general cones, so the right hypothesis test is
INCREASING CONVEX ORDER:
        kappa -> E[(VIX_T - kappa)^+]   nondecreasing in T,
which is the calendar-spread condition on the VIX call surface itself.

V1  per-expiry VIX forward and discount from put-call parity on live quotes
V2  the increasing-convex-order / calendar check on the raw VIX call quotes
"""

import json
import os
from collections import defaultdict
from datetime import date

import numpy as np

from p19b_inspect import RES, is_live, load_chain, parse_options
from p19b_parity import mid, parity_fit

ASOF = date(2026, 8, 22)
LOG = []
OUT = {}


def log(m=""):
    print(m)
    LOG.append(str(m))


def main():
    raw = load_chain("vix_cboe_raw.json")
    spot = raw["data"]["current_price"]
    opts = parse_options(raw)
    by = defaultdict(lambda: defaultdict(dict))
    for o in opts:
        if is_live(o):
            by[o["expiry"]][o["K"]][o["cp"]] = o

    log("=" * 96)
    log("V1  VIX per-expiry forward (= the T-expiry VIX future) from put-call parity")
    log("=" * 96)
    log(f"  VIX spot {spot}")
    log(f"  {'expiry':<12}{'dte':>5}{'pairs':>7}{'F_vix':>9}{'D':>9}{'F/spot':>9}"
        f"{'residRMS':>10}{'K range':>14}")
    fits = []
    for exp in sorted(by):
        dte = (exp - ASOF).days
        if dte <= 0:
            continue
        f = parity_fit(by[exp])
        if f is None:
            continue
        fits.append((exp, dte, f))
        krange = f"{int(f['K_lo'])}-{int(f['K_hi'])}"
        log(f"  {str(exp):<12}{dte:>5}{f['n_pairs']:>7}{f['F']:>9.3f}{f['D']:>9.5f}"
            f"{f['F']/spot:>9.3f}{f['resid_rms']:>10.4f}{krange:>14}")
    OUT["V1"] = [dict(expiry=str(e), dte=d, **f) for e, d, f in fits]

    log()
    log("=" * 96)
    log("V2  INCREASING CONVEX ORDER on the raw VIX call quotes (calendar spreads)")
    log("=" * 96)
    log("  test: kappa -> C_T(kappa)/D(T) nondecreasing in T, on ABSOLUTE strikes")
    log("  (VIX is not forward-normalised -- it is not a traded martingale)")
    rows = []
    for a in range(len(fits) - 1):
        (ea, da, fa), (eb, db, fb) = fits[a], fits[a + 1]
        ca, cb, ba, ab = {}, {}, {}, {}
        for K, d in by[ea].items():
            if "C" in d:
                ca[K] = mid(d["C"]) / fa["D"]
                ba[K] = d["C"]["bid"] / fa["D"]
        for K, d in by[eb].items():
            if "C" in d:
                cb[K] = mid(d["C"]) / fb["D"]
                ab[K] = d["C"]["ask"] / fb["D"]
        ks = np.array(sorted(set(ca) & set(cb)))
        if len(ks) < 5:
            continue
        va = np.array([ca[k] for k in ks])
        vb = np.array([cb[k] for k in ks])
        d = vb - va
        de = np.array([ab[k] for k in ks]) - np.array([ba[k] for k in ks])
        r = dict(pair=f"{ea} -> {eb}", n=len(ks), violations=int(np.sum(d < -1e-12)),
                 worst=float(d.min()), worst_K=float(ks[int(np.argmin(d))]),
                 executable_violations=int(np.sum(de < -1e-12)),
                 executable_worst=float(de.min()),
                 executable_worst_K=float(ks[int(np.argmin(de))]),
                 F_a=fa["F"], F_b=fb["F"])
        rows.append(r)
        log(f"  {ea} -> {eb}  ({len(ks)} strikes, F {fa['F']:.2f} -> {fb['F']:.2f}): "
            f"mid {r['violations']} viol (worst {d.min():+.4f} at K={r['worst_K']:.0f}); "
            f"executable {r['executable_violations']} viol (worst {de.min():+.4f} at "
            f"K={r['executable_worst_K']:.0f}) -> "
            f"{'CLEAN' if r['executable_violations']==0 else 'EXECUTABLE VIOLATION'}")
    OUT["V2"] = rows
    with open(os.path.join(RES, "vix_check.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=str)
    with open(os.path.join(RES, "vix_check_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
