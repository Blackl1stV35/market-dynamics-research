"""Independent re-implementation cross-check of the backtest engine.

A deliberately naive, loop-based, from-scratch implementation of the pre-registered
policy (section 5), written without reference to `engine.backtest_multi`, run on real
windows and compared to the vectorised engine output.  Catches a vectorisation bug in
the one place where the whole result would silently change sign.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import erfi

import p7_realtest_lib as L
from engine import backtest_multi, prefix_moments, fit_window_moment, band


def a_star_erfi(c):
    """Root of c = 2a - 2 D(a) with D(a) = e^{-a^2/2} sqrt(pi/2) erfi(a/sqrt2).

    Uses erfi, not scipy's dawsn, so it shares no code path with engine.a_star.
    """
    D = lambda a: np.exp(-a * a / 2) * np.sqrt(np.pi / 2) * erfi(a / np.sqrt(2))
    return brentq(lambda a: 2 * a - 2 * D(a) - c, 1e-12, max(4.0, 2 * c + 4), xtol=1e-15)


def naive_backtest(p, hand, lo, hi, ctilde):
    """Plain Python loop.  Position rule, dp zeroing at handover, roll cost, terminal
    liquidation -- all written directly from the pre-registration text."""
    k = ctilde / 2.0
    pos = 0
    pnl = 0.0
    for t in range(len(p)):
        if t > 0:
            if not hand[t]:                       # handover day: delta b is not PnL
                pnl += pos * (p[t] - p[t - 1])
            else:
                if pos != 0:
                    pnl -= k                      # roll cost for an open position
        new = -1 if p[t] >= hi else (1 if p[t] <= lo else pos)
        if new != pos:
            pnl -= k * abs(new - pos)
            pos = new
    if pos != 0:
        pnl -= k * abs(pos)                       # forced terminal liquidation
        pos = 0
    return pnl


def main():
    rng = np.random.default_rng(7)
    worst_band, worst_pnl = 0.0, 0.0
    for i in L.INSTS:
        S = L.get_sample(i)
        anc = L.anchors_for(S["n"])
        P = prefix_moments(S["x"])
        ct = L.ctilde_of(i)
        pick = rng.choice(len(anc), size=min(12, len(anc)), replace=False)
        for j in pick:
            e = anc[j]
            for T in L.T_GRID:
                w = S["x"][e - T:e]
                mu, sd = float(w.mean()), float(w.std(ddof=1))
                a2 = a_star_erfi(ct / sd)
                lo2, hi2 = mu - sd * a2, mu + sd * a2
                _, mh, sh, _ = fit_window_moment(P, e - T, e)
                lo1, hi1, H = band(sh, mh, ct)
                worst_band = max(worst_band, abs(lo1 - lo2), abs(hi1 - hi2))
                ev, hv = S["x"][e:e + L.TAU], S["hand"][e:e + L.TAU]
                v1 = float(backtest_multi(ev, [lo1], [hi1], ct, None, hv)[0])
                v2 = naive_backtest(ev, hv, lo2, hi2, ct)
                worst_pnl = max(worst_pnl, abs(v1 - v2))
                assert 2 * H > ct                 # Theorem 4 self-protection
        print(f"  {i}: checked {len(pick)*len(L.T_GRID)} (anchor,span) cells")
    print(f"max |band difference| (dawsn vs erfi root)      = {worst_band:.3e}")
    print(f"max |PnL difference|  (vectorised vs naive loop)= {worst_pnl:.3e}")
    ok = worst_band < 1e-9 and worst_pnl < 1e-9
    print("CROSS-CHECK PASS" if ok else "*** CROSS-CHECK FAILURE ***")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
