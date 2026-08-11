"""
FAMILY 2 of the round-4 universe: same-benchmark ETF pairs.

DISCLOSURE ON ORDERING (recorded in place, not absorbed).  Family 1 (dual-class /
DLC share pairs, `fetch_equities.py`) was enumerated and fetched first.  Family 2 was
enumerated and fetched AFTER family 1's screening pass had been read.  It is not a
post-hoc widening chosen to rescue a result: the round-4 brief named "an ETF against
its own disclosed underlying basket/index future" as one of the three candidate
families to evaluate, so evaluating an ETF family was in scope from the start.  What
family 1's screen changed is the ORDER, and that is disclosed here and in the
pre-registration.  The enumeration below was written before any ETF price series was
downloaded, and no pair has been added or removed since.

UNIVERSE RULE (frozen before the first family-2 fetch):

    A candidate is an unordered pair {A, B} of US-listed exchange-traded funds with
      (R1') A and B track the SAME published benchmark index, or hold the same single
            physical commodity, so that their creation/redemption baskets are the same
            portfolio;
      (R2') both are listed on NYSE Arca / NASDAQ in USD and trade the same regular
            session;
      (R3') consequently their NAVs stand in a FIXED ratio up to the deterministic
            difference of two contractual expense ratios (2-20 bp per year), so the
            log-price cointegrating vector is exactly (1, -1) with a known,
            deterministic, sub-basis-point-per-day trend.

(R3') is a STRONGER structural pin than family 1's: the authorised-participant
creation/redemption mechanism enforces it mechanically every day, whereas a dual-class
premium is only bounded by the charter in the limit.  beta_0 is still ESTIMATED by the
Engle-Granger trader, which is the non-negotiable design constraint from round 3.

The known expense-ratio drift is the one Model-M violation this family introduces
(Model M's leg B is driftless and the spread has no trend).  It is handled the same
way round 3 handled leg-B drift: a drift-to-noise gate, and every matched null
simulates the pair's own MEASURED drift so the bias is common to data and null.
"""
import json
import os
import time

import numpy as np

from fetch_equities import fetch, OUT, UA                     # noqa: F401

UNIVERSE2 = [
    ("SPY_IVV", "SPY", "IVV", "S&P 500; SPDR UIT vs iShares 1940-Act, same basket"),
    ("SPY_VOO", "SPY", "VOO", "S&P 500"),
    ("IVV_VOO", "IVV", "VOO", "S&P 500"),
    ("QQQ_QQQM", "QQQ", "QQQM", "Nasdaq-100; same issuer, same index"),
    ("GLD_IAU", "GLD", "IAU", "allocated gold bullion, fixed ounces per share"),
    ("GLD_GLDM", "GLD", "GLDM", "allocated gold, same sponsor"),
    ("SLV_SIVR", "SLV", "SIVR", "allocated silver bullion"),
    ("VTI_ITOT", "VTI", "ITOT", "total US market (CRSP vs S&P TMI -- near-identical)"),
    ("VTI_SCHB", "VTI", "SCHB", "total US market"),
    ("EFA_IEFA", "EFA", "IEFA", "MSCI EAFE / EAFE IMI, same sponsor"),
    ("EEM_IEMG", "EEM", "IEMG", "MSCI EM / EM IMI, same sponsor"),
    ("AGG_BND", "AGG", "BND", "US aggregate bond index"),
    ("IWM_VTWO", "IWM", "VTWO", "Russell 2000"),
    ("MDY_IJH", "MDY", "IJH", "S&P MidCap 400"),
    ("IJR_VIOO", "IJR", "VIOO", "S&P SmallCap 600"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    tickers = sorted({t for _, a, b, _ in UNIVERSE2 for t in (a, b)})
    man = {}
    for t in tickers:
        path = os.path.join(OUT, t + ".npz")
        if os.path.exists(path):
            d = np.load(path)
            man[t] = {"n": int(d["ts"].size), "cached": True}
            print(f"{t:6s} cached n={d['ts'].size}")
            continue
        try:
            d = fetch(t)
            res = d["chart"]["result"][0]
            ts = np.asarray(res["timestamp"], dtype=np.int64)
            q = res["indicators"]["quote"][0]
            np.savez_compressed(
                path, ts=ts,
                close=np.asarray(q["close"], dtype=np.float64),
                high=np.asarray(q["high"], dtype=np.float64),
                low=np.asarray(q["low"], dtype=np.float64),
                volume=np.asarray(q["volume"], dtype=np.float64),
                adjclose=np.asarray(res["indicators"]["adjclose"][0]["adjclose"],
                                    dtype=np.float64))
            man[t] = {"n": int(ts.size), "first": int(ts[0]), "last": int(ts[-1])}
            print(f"{t:6s} OK n={ts.size} {ts[0]}..{ts[-1]}")
        except Exception as e:                                   # noqa: BLE001
            man[t] = {"error": repr(e)}
            print(f"{t:6s} FAIL {e}")
        time.sleep(1.2)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results", "fetch_manifest_etf.json"), "w") as f:
        json.dump({"universe2": [list(u) for u in UNIVERSE2], "tickers": man}, f,
                  indent=1)
    print("wrote manifest")


if __name__ == "__main__":
    main()
