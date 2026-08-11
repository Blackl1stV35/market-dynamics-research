"""
Self-check: the prefix-sum windowed estimators of p7_rp_lib must agree, to
float64 round-off, with a plain-loop implementation that recomputes every window
from scratch -- on REAL panel data, not on synthetic data.

This is the analogue of the naive-loop backtest cross-check that the two prior
applied tests used, and it is run before any statistic is computed.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_rp_lib import (Prefix, anchor_stats, win_kappa_ar1, win_ols,  # noqa: E402
                       win_sigB, win_var_level, win_var_spread)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data", "realpair_spot")
OUTD = os.path.join(ROOT, "applications", "problem7_statarb_realpair", "results")


def load_pair(A, B):
    za = np.load(os.path.join(DATA, f"{A}_spot_1h.npz"))
    zb = np.load(os.path.join(DATA, f"{B}_spot_1h.npz"))
    t, ia, ib = np.intersect1d(za["open_time_ms"], zb["open_time_ms"],
                               return_indices=True)
    # centred, exactly as Prefix does -- every statistic is shift-invariant, and
    # the naive comparison must use the same origin for mu to be comparable
    la = np.log(za["close"][ia].astype(np.float64))
    lb = np.log(zb["close"][ib].astype(np.float64))
    return t, la - la.mean(), lb - lb.mean()


def naive(PA, PB, a, b):
    y, x = PA[a:b], PB[a:b]
    m = b - a
    xc = x - x.mean()
    beta = float(xc @ (y - y.mean())) / float(xc @ xc)
    mu = float(y.mean() - beta * x.mean())
    r = y - beta * x
    var = float(np.var(r, ddof=1))
    rr = r - r.mean()
    rho = float(rr[:-1] @ rr[1:]) / float(rr[:-1] @ rr[:-1])
    kap = -np.log(min(max(rho, 1e-9), 1 - 1e-12))
    d = np.diff(x)
    return beta, mu, var, kap, float(d.std(ddof=1)), float(d.mean()), m


def main():
    pairs = [("IOSTUSDT", "KSMUSDT"), ("ADAUSDT", "XTZUSDT"),
             ("STORJUSDT", "BATUSDT")]
    rng = np.random.default_rng(20260812)
    worst = {}
    for A, B in pairs:
        t, PA, PB = load_pair(A, B)
        P = Prefix(PA, PB)
        n = PA.size
        errs = {k: 0.0 for k in ("beta", "mu", "var", "kappa", "sigB", "driftB",
                                 "varB_ev", "varX_ev", "m_full", "m_op1")}
        for _ in range(60):
            span = int(rng.choice([2688, 5376, 10752, 17520, 43200]))
            e = int(rng.integers(max(span, 19559), n - 672))
            a = e - span
            b_, mu_, v_, k_, sg_, dr_, _ = naive(PA, PB, a, e)
            bb, mm, vv = win_ols(P, np.array([a]), np.array([e]))
            kk = win_kappa_ar1(P, np.array([a]), np.array([e]), bb)
            ss, dd = win_sigB(P, np.array([a]), np.array([e]))
            rel = lambda u, v: abs(u - v) / max(abs(v), 1e-12)
            errs["beta"] = max(errs["beta"], rel(bb[0], b_))
            errs["mu"] = max(errs["mu"], rel(mm[0], mu_))
            errs["var"] = max(errs["var"], rel(vv[0], v_))
            errs["kappa"] = max(errs["kappa"], rel(kk[0], k_))
            errs["sigB"] = max(errs["sigB"], rel(ss[0], sg_))
            errs["driftB"] = max(errs["driftB"],
                                 abs(dd[0] - dr_) / max(abs(sg_), 1e-300))
            # evaluation-window variances
            f = e + 672
            vB = win_var_level(P, np.array([e]), np.array([f]), "B")[0]
            vX = win_var_spread(P, np.array([e]), np.array([f]), bb)[0]
            errs["varB_ev"] = max(errs["varB_ev"], rel(vB, float(np.var(PB[e:f]))))
            errs["varX_ev"] = max(errs["varX_ev"],
                                  rel(vX, float(np.var(PA[e:f] - bb[0] * PB[e:f]))))
        # full anchor_stats vs an independent hand-built version
        anchors = np.arange(19559, n - 672 + 1, 168)
        st = anchor_stats(P, anchors, 5376, 43200, 672)
        for i in rng.choice(anchors.size, 12, replace=False):
            e = int(anchors[i])
            aT, aL = e - 5376, max(e - 43200, 0)
            bT, muT, _, _, _, _, _ = naive(PA, PB, aT, e)
            bL, muL, vL, _, _, _, _ = naive(PA, PB, aL, e)
            sL = np.sqrt(vL)
            muTo = float(np.mean(PA[aT:e] - bL * PB[aT:e]))
            pbe = PB[e - 1]
            mf = ((muT + bT * pbe) - (muL + bL * pbe)) / sL
            mo = (muTo - muL) / sL
            errs["m_full"] = max(errs["m_full"],
                                 abs(st["m_full"][i] - mf) / max(abs(mf), 1e-12))
            errs["m_op1"] = max(errs["m_op1"],
                                abs(st["m_op1"][i] - mo) / max(abs(mo), 1e-12))
        worst[f"{A}/{B}"] = errs
        print(f"{A}/{B}: " + " ".join(f"{k}={v:.2e}" for k, v in errs.items()),
              flush=True)
    mx = max(v for d in worst.values() for v in d.values())
    print(f"\nWORST relative discrepancy over all checks: {mx:.3e}")
    ok = mx < 1e-8
    print("SELF-CHECK", "PASS" if ok else "FAIL")
    json.dump(dict(worst=worst, max_rel=mx, pass_=bool(ok)),
              open(os.path.join(OUTD, "rp_selfcheck.json"), "w"), indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
