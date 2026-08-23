"""
Problem 19 applied bridge, crypto round, step 1: load the real Deribit chain,
establish the BTC/USD quoting convention EMPIRICALLY, and measure data quality
the same way round 1 (`p19b_inspect.py`, `p19b_parity.py`) did for SPX.

Deribit instrument names: BTC-<DDMMMYY>-<STRIKE>-<C|P>, e.g. BTC-26JUN26-90000-C.
Prices (bid/ask/mark/mid) are in BTC.  Conversion to USD is the one convention
question that matters, and S1 settles it by put-call parity rather than by
reading documentation:

    candidate A :  P_USD = P_BTC * spot_index          (correct, see note)
    candidate B :  P_USD = P_BTC * underlying_price    (the per-expiry forward)

Under the correct convention the parity regression
    C_USD(K) - P_USD(K) = D*F - D*K
must be affine in K with a *tight* residual across every strike.  Under the
wrong one the residual is scaled by F/S which varies by expiry, so parity still
looks affine *within* an expiry but the implied D is off by exactly F/S -- which
shows up as a nonsensical discount factor (D > 1 in contango).  Both diagnostics
are reported.
"""

import json
import os
import re
from datetime import date, datetime, timezone

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data_crypto")
RES = os.path.join(HERE, "results_crypto")
os.makedirs(RES, exist_ok=True)

MONTHS = dict(JAN=1, FEB=2, MAR=3, APR=4, MAY=5, JUN=6,
              JUL=7, AUG=8, SEP=9, OCT=10, NOV=11, DEC=12)

_LOG = []


def log(m=""):
    print(m)
    _LOG.append(str(m))


def dump_log(fn):
    with open(os.path.join(RES, fn), "w") as f:
        f.write("\n".join(_LOG) + "\n")


def parse_name(n):
    m = re.match(r"^([A-Z]+)-(\d{1,2})([A-Z]{3})(\d{2})-(\d+(?:\.\d+)?)-([CP])$", n)
    if not m:
        return None
    ccy, dd, mon, yy, K, cp = m.groups()
    return dict(ccy=ccy, expiry=date(2000 + int(yy), MONTHS[mon], int(dd)),
                K=float(K), cp=cp)


def load_chain(ccy="btc"):
    with open(os.path.join(DATA, f"{ccy}_book_summary_options.json")) as f:
        raw = json.load(f)
    rows = []
    for r in raw["result"]:
        p = parse_name(r["instrument_name"])
        if p is None:
            continue
        rows.append(dict(name=r["instrument_name"], expiry=p["expiry"], K=p["K"],
                         cp=p["cp"],
                         bid=r.get("bid_price"), ask=r.get("ask_price"),
                         mark=r.get("mark_price"), mid=r.get("mid_price"),
                         mark_iv=r.get("mark_iv"),
                         fut=r.get("underlying_price"),
                         spot=r.get("estimated_delivery_price"),
                         oi=r.get("open_interest") or 0.0,
                         vol=r.get("volume") or 0.0))
    asof = datetime.fromisoformat(raw["pulled_utc"]).astimezone(timezone.utc)
    return rows, asof, raw["pulled_utc"]


def spot_index(ccy="btc"):
    with open(os.path.join(DATA, f"{ccy}_index.json")) as f:
        return float(json.load(f)["result"]["index_price"])


def is_live(o):
    return (o["bid"] is not None and o["ask"] is not None
            and o["bid"] > 0 and o["ask"] > o["bid"])


def build_pairs(rows, expiry):
    """{K: {'C': row, 'P': row}} for one expiry, live two-sided quotes only."""
    d = {}
    for r in rows:
        if r["expiry"] != expiry or not is_live(r):
            continue
        d.setdefault(r["K"], {})[r["cp"]] = r
    return d


def usd_mid(o, mult):
    return 0.5 * (o["bid"] + o["ask"]) * mult


def parity_fit(pairs, mult):
    """
    Least squares  C_USD(K) - P_USD(K) = a - b K  over strikes with both legs
    live.  Returns D = b, F = a/b, and residual statistics in USD and in
    fractions of the index.
    """
    Ks, ys, hw = [], [], []
    for K, d in sorted(pairs.items()):
        if "C" not in d or "P" not in d:
            continue
        Ks.append(K)
        ys.append(usd_mid(d["C"], mult) - usd_mid(d["P"], mult))
        hw.append(0.5 * ((d["C"]["ask"] - d["C"]["bid"]) +
                         (d["P"]["ask"] - d["P"]["bid"])) * mult)
    if len(Ks) < 3:
        return None
    Ks = np.array(Ks)
    ys = np.array(ys)
    hw = np.array(hw)
    A = np.column_stack([np.ones_like(Ks), -Ks])
    coef, *_ = np.linalg.lstsq(A, ys, rcond=None)
    a, b = coef
    resid = ys - A @ coef
    return dict(n=len(Ks), D=float(b), F=float(a / b),
                resid_rms=float(np.sqrt(np.mean(resid ** 2))),
                resid_max=float(np.max(np.abs(resid))),
                frac_inside_spread=float(np.mean(np.abs(resid) <= hw)),
                Ks=Ks, resid=resid, halfwidth=hw)
