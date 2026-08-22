"""
Problem 19 applied bridge, step 1: load the REAL CBOE SPX/VIX chain snapshot and
report data quality honestly BEFORE any modelling.

Checks:
  I1  snapshot metadata (timestamp, spot, session state)
  I2  per-expiry contract counts, and how many have a genuinely LIVE two-sided
      quote (bid > 0 AND ask > bid) rather than a stale/zero placeholder
  I3  strike range / moneyness coverage actually available per expiry
  I4  put-call parity on the live quotes -> implied forward F(T) and implied
      discount factor, plus the parity residual as a data-quality statistic
  I5  the maturity selection for the chain-cost test, and why

Outputs results/inspect_results.json and prints a human-readable report.
"""

import json
import os
import re
from collections import defaultdict
from datetime import date, datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)

OUT = {}
LOG = []


def log(m=""):
    print(m)
    LOG.append(str(m))


OCC = re.compile(r"^([A-Z^]+?)(\d{6})([CP])(\d{8})$")


def load_chain(fn):
    with open(os.path.join(DATA, fn)) as f:
        return json.load(f)


def parse_options(raw, roots=None):
    """Return list of dicts with parsed OCC fields, optionally filtered by root."""
    out = []
    for o in raw["data"]["options"]:
        m = OCC.match(o["option"])
        if not m:
            continue
        root, yymmdd, cp, k8 = m.groups()
        if roots is not None and root not in roots:
            continue
        exp = date(2000 + int(yymmdd[:2]), int(yymmdd[2:4]), int(yymmdd[4:6]))
        out.append(
            dict(
                root=root,
                expiry=exp,
                cp=cp,
                K=int(k8) / 1000.0,
                bid=float(o["bid"]),
                ask=float(o["ask"]),
                iv=float(o["iv"]),
                delta=float(o["delta"]),
                oi=float(o["open_interest"]),
                vol=float(o["volume"]),
                last=float(o["last_trade_price"]),
                theo=float(o["theo"]),
            )
        )
    return out


def is_live(o):
    """A genuinely two-sided live quote: positive bid, ask strictly above it."""
    return o["bid"] > 0.0 and o["ask"] > o["bid"]


# ------------------------------------------------------------------ I1 metadata
def i1():
    log("=" * 78)
    log("I1  SNAPSHOT METADATA")
    log("=" * 78)
    meta = {}
    for name, fn in [("SPX", "spx_cboe_raw.json"), ("VIX", "vix_cboe_raw.json")]:
        raw = load_chain(fn)
        d = raw["data"]
        meta[name] = dict(
            pulled=raw["timestamp"],
            symbol=d["symbol"],
            spot=d["current_price"],
            underlying_bid=d["bid"],
            underlying_ask=d["ask"],
            last_trade_time=d["last_trade_time"],
            iv30=d["iv30"],
            n_contracts=len(d["options"]),
        )
        log(f"  {name}: pulled {raw['timestamp']} UTC-ish, spot {d['current_price']}, "
            f"underlying bid/ask {d['bid']}/{d['ask']}, last trade {d['last_trade_time']}, "
            f"iv30 {d['iv30']}, {len(d['options'])} contracts")
    log()
    log("  NOTE: the pull timestamp is a Saturday (2026-08-22) and the underlying's last")
    log("  trade is Friday 2026-08-21 16:14:59 -- i.e. this is a WEEKEND / market-closed")
    log("  snapshot.  Whether the option bid/ask fields carry the Friday CLOSING two-sided")
    log("  market or are zeroed out is exactly what I2 measures.")
    OUT["I1"] = meta
    return meta


# --------------------------------------------------- I2 liveness per expiry
def i2(opts, label, spot, asof):
    log()
    log("=" * 78)
    log(f"I2  {label}: LIVE TWO-SIDED QUOTE COVERAGE PER EXPIRY")
    log("=" * 78)
    by = defaultdict(list)
    for o in opts:
        by[o["expiry"]].append(o)
    rows = []
    log(f"  {'expiry':<12}{'dte':>5}{'root(s)':<12}{'n':>6}{'live':>6}{'liveC':>7}{'liveP':>7}"
        f"{'live%':>7}{'medspr%':>9}{'K_lo':>9}{'K_hi':>9}{'m_lo':>7}{'m_hi':>7}")
    for exp in sorted(by):
        os_ = by[exp]
        live = [o for o in os_ if is_live(o)]
        lc = [o for o in live if o["cp"] == "C"]
        lp = [o for o in live if o["cp"] == "P"]
        dte = (exp - asof).days
        roots = "/".join(sorted({o["root"] for o in os_}))
        if live:
            spr = np.median([(o["ask"] - o["bid"]) / (0.5 * (o["ask"] + o["bid"])) for o in live])
            ks = sorted({o["K"] for o in live})
            klo, khi = ks[0], ks[-1]
        else:
            spr, klo, khi = float("nan"), float("nan"), float("nan")
        r = dict(expiry=str(exp), dte=dte, roots=roots, n=len(os_), n_live=len(live),
                 n_live_call=len(lc), n_live_put=len(lp),
                 live_frac=len(live) / max(len(os_), 1),
                 median_rel_spread=None if live == [] else float(spr),
                 K_live_lo=None if live == [] else klo, K_live_hi=None if live == [] else khi,
                 m_lo=None if live == [] else klo / spot, m_hi=None if live == [] else khi / spot,
                 n_strikes_live=len({o["K"] for o in live}))
        rows.append(r)
        log(f"  {str(exp):<12}{dte:>5}{roots:<12}{len(os_):>6}{len(live):>6}{len(lc):>7}"
            f"{len(lp):>7}{100*r['live_frac']:>6.1f}%"
            f"{'' if live==[] else '%8.2f%%'%(100*spr)}"
            f"{'' if live==[] else '%9.0f'%klo}{'' if live==[] else '%9.0f'%khi}"
            f"{'' if live==[] else '%7.2f'%(klo/spot)}{'' if live==[] else '%7.2f'%(khi/spot)}")
    OUT.setdefault("I2", {})[label] = rows
    return rows, by


def main():
    meta = i1()
    asof = date(2026, 8, 22)
    spx_raw = load_chain("spx_cboe_raw.json")
    vix_raw = load_chain("vix_cboe_raw.json")
    spx = parse_options(spx_raw)
    vix = parse_options(vix_raw)
    log()
    log(f"  parsed SPX contracts: {len(spx)} (roots {sorted({o['root'] for o in spx})})")
    log(f"  parsed VIX contracts: {len(vix)} (roots {sorted({o['root'] for o in vix})})")
    i2(spx, "SPX", meta["SPX"]["spot"], asof)
    i2(vix, "VIX", meta["VIX"]["spot"], asof)
    with open(os.path.join(RES, "inspect_results.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=str)
    with open(os.path.join(RES, "inspect_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
