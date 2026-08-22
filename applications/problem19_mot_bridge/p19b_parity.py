"""
Problem 19 applied bridge, step 1b: strike-grid coverage per (expiry, root) and
the put-call-parity sanity check on the LIVE quotes.

I3  per (expiry, root): number of live strikes, strike spacing, moneyness range
I4  put-call parity  C(K) - P(K) = D(T) * (F(T) - K)  on mid quotes:
    least-squares fit over live call/put PAIRS gives (D(T), F(T)); the residual
    scatter is the honest microstructure-noise measurement.  Also reports the
    bid/ask-consistent parity band, i.e. the fraction of strikes at which the
    parity relation is violated OUTSIDE the quoted spread (a genuine arbitrage
    flag / stale-quote flag).
"""

import json
import os
from collections import defaultdict
from datetime import date

import numpy as np

from p19b_inspect import DATA, RES, load_chain, parse_options, is_live

OUT = {}
LOG = []


def log(m=""):
    print(m)
    LOG.append(str(m))


ASOF = date(2026, 8, 22)


def build_pairs(opts):
    """(expiry, root) -> {K: {'C': o, 'P': o}} restricted to live quotes."""
    d = defaultdict(lambda: defaultdict(dict))
    for o in opts:
        if is_live(o):
            d[(o["expiry"], o["root"])][o["K"]][o["cp"]] = o
    return d


def mid(o):
    return 0.5 * (o["bid"] + o["ask"])


def parity_fit(pairs_at_K):
    """Fit C - P = a + b*K on live two-sided pairs.  Returns dict."""
    Ks, y, spr = [], [], []
    for K, cp in sorted(pairs_at_K.items()):
        if "C" in cp and "P" in cp:
            Ks.append(K)
            y.append(mid(cp["C"]) - mid(cp["P"]))
            # width of the parity band implied by the two quoted spreads
            spr.append((cp["C"]["ask"] - cp["C"]["bid"]) + (cp["P"]["ask"] - cp["P"]["bid"]))
    if len(Ks) < 5:
        return None
    Ks = np.array(Ks); y = np.array(y); spr = np.array(spr)
    A = np.column_stack([np.ones_like(Ks), Ks])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    a, b = coef
    resid = y - A @ coef
    D = -b
    F = a / D if D > 0 else float("nan")
    # how many strikes have |resid| bigger than half the combined spread
    outside = int(np.sum(np.abs(resid) > 0.5 * spr))
    return dict(n_pairs=len(Ks), D=float(D), F=float(F),
                resid_rms=float(np.sqrt(np.mean(resid ** 2))),
                resid_max=float(np.abs(resid).max()),
                resid_rms_rel_F=float(np.sqrt(np.mean(resid ** 2)) / F) if F == F else None,
                n_outside_spread=outside,
                frac_outside_spread=outside / len(Ks),
                K_lo=float(Ks.min()), K_hi=float(Ks.max()),
                median_spacing=float(np.median(np.diff(Ks))))


def main():
    spx = parse_options(load_chain("spx_cboe_raw.json"))
    spot = load_chain("spx_cboe_raw.json")["data"]["current_price"]
    pairs = build_pairs(spx)

    log("=" * 100)
    log("I3/I4  SPX: per (expiry, root) live-strike coverage and put-call parity")
    log("=" * 100)
    log(f"  spot (Fri close) = {spot}")
    log()
    log(f"  {'expiry':<12}{'root':<6}{'dte':>5}{'pairs':>7}{'Klo':>7}{'Khi':>7}{'dK':>6}"
        f"{'m_lo':>7}{'m_hi':>7}{'impl F':>10}{'impl D':>9}{'r(F/S-1)':>10}"
        f"{'residRMS':>10}{'RMS/F':>9}{'outside':>9}")
    rows = []
    for (exp, root) in sorted(pairs):
        fit = parity_fit(pairs[(exp, root)])
        if fit is None:
            continue
        dte = (exp - ASOF).days
        if dte <= 0:
            continue
        r = dict(expiry=str(exp), root=root, dte=dte, **fit)
        r["fwd_over_spot_minus1"] = fit["F"] / spot - 1.0
        r["m_lo"] = fit["K_lo"] / spot
        r["m_hi"] = fit["K_hi"] / spot
        rows.append(r)
        log(f"  {str(exp):<12}{root:<6}{dte:>5}{fit['n_pairs']:>7}{fit['K_lo']:>7.0f}"
            f"{fit['K_hi']:>7.0f}{fit['median_spacing']:>6.0f}"
            f"{fit['K_lo']/spot:>7.2f}{fit['K_hi']/spot:>7.2f}"
            f"{fit['F']:>10.1f}{fit['D']:>9.4f}{100*r['fwd_over_spot_minus1']:>9.2f}%"
            f"{fit['resid_rms']:>10.3f}{1e4*fit['resid_rms']/fit['F']:>8.1f}bp"
            f"{100*fit['frac_outside_spread']:>8.1f}%")
    OUT["I3_I4_spx"] = rows
    OUT["spot"] = spot
    with open(os.path.join(RES, "parity_results.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=str)
    with open(os.path.join(RES, "parity_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
