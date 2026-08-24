"""
p19j_book -- the same book abstraction round 5's `p19i_core` builds, extended to
carry a PAYOFF axis alongside the forward-variant and cost-bundle axes.

Round 5's `load_btc(variant, bundle)` reads round 4's committed records, which
have exactly one payoff in them (the naked forward-start call).  This round's
records carry several (`naked`, `m4`, `m2`, ...), so the loader takes a payoff
name as well and returns a book of exactly the same shape.  Every statistic
function is IMPORTED from `p19i_core` rather than re-implemented, so the
portfolio numbers this round reports are produced by round 5's own code.
"""
import json
import os
from datetime import timedelta

import numpy as np

from p19i_core import (BOOK_NOTIONAL, BUNDLES, CADENCE_D, H1D, H2D, RES, _d,
                       autocorr, loss_stats, max_drawdown, nw_se)


def payoff_names(path=None, ccy="btc", tag=""):
    suf = f"_{tag}" if tag else ""
    p = path or os.path.join(RES, f"spread_backtest_{ccy}{suf}.json")
    with open(p) as f:
        d = json.load(f)
    return list(d["records"][0]["p"].keys()), d


def load_spread(payoff="naked", variant="futlock", bundle="fees_funding",
                ccy="btc", tag="", cadence=None):
    """One book: 275 trials of ONE payoff under ONE forward under ONE bundle."""
    suf = f"_{tag}" if tag else ""
    with open(os.path.join(RES, f"spread_backtest_{ccy}{suf}.json")) as f:
        d = json.load(f)
    assert variant in d["variants"], (variant, d["variants"])
    assert payoff in d["records"][0]["p"], (payoff, list(d["records"][0]["p"]))
    fields = BUNDLES[bundle]
    step = cadence if cadence is not None else d["step"]
    out = []
    for r in d["records"]:
        v = r["p"][payoff][variant]
        cost = float(sum(v[f] for f in fields))
        t = _d(r["t"])
        out.append(dict(
            t=t, W=t + timedelta(days=H1D), E=t + timedelta(days=H2D),
            dvol=float(r["dvol"]), sig=float(r["sig"]), k=float(r["k"]),
            k2=float(r["pay"][payoff]["k2"]), S_t=float(r["S_t"]),
            payoff=float(r["pay"][payoff]["payoff"]),
            sup=float(v["sup"]), inf=float(v["inf"]),
            width=float(v["sup"] - v["inf"]),
            slack_up=float(v["slack_up"]), cost=cost,
            fee_opt=float(v["sup_fee_opt"]), fees=float(v["sup_fees"]),
            fund_net=float(v["sup_fund_net"]),
            contracts=float(v["sup_contracts"]),
            delta_max=float(v["sup_delta_max"]),
            node_min_slack=float(v.get("node_min_slack", float("nan"))),
            XW=float(v["XW"]), XE=float(v["XE"]),
            pnl=float(v["slack_up"]) - cost,
        ))
    out.sort(key=lambda r: r["t"])
    return out, d


def tolerance_curve(fric, tolls_bp):
    """How many trials a flat toll of `t` bp pushes below zero."""
    x = np.asarray(fric, float)
    return [int((x < t * 1e-4).sum()) for t in tolls_bp]
