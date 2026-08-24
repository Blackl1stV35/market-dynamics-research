"""
p19i_core -- shared loading and accounting for the institutional-synthesis round.

Everything here reads the ALREADY-COMMITTED per-trial records of rounds 2-4 and
re-expresses them as a trade book.  Nothing here re-solves an LP, re-fits a
smile, or re-fetches anything.

The two objects the rest of the round is built on:

  trial P&L        pnl_i = slack_up_i - cost_i
                   slack_up_i is the FRICTIONLESS superhedge slack on the
                   realised path (round 2's own quantity, hedge value at
                   (X_W, X_E) minus realised payoff); cost_i is the round-3
                   cost bundle recomputed per forward variant in round 4.
                   This is exactly round 4 section 4.5's "superhedge slack net
                   of costs", whose committed headline is 53/275 losers for
                   variant `futlock` on the fees+net-funding bundle.

  trade calendar   entry t_i, first monitoring date W_i = t_i + 30 d,
                   settlement E_i = t_i + 60 d.  Weekly cadence, so the book
                   carries 60/7 = 8.57 units of notional at any instant.

IMPORTANT accounting note, stated here because every downstream number depends
on it: P&L is recognised at SETTLEMENT (E_i), not marked to market during the
trial's life.  No intra-life marks exist in this repository -- there is no
historical option chain (round 2 A3) -- so a mark-to-market book curve cannot be
built without inventing one.  Section 4 of the note says what that costs.
"""
import json
import os
from datetime import date, timedelta

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results_crypto")

H1D, H2D = 30, 60          # the historical structure's own two horizons
CADENCE_D = 7              # round 2's weekly entry step for BTC
BOOK_NOTIONAL = H2D / CADENCE_D          # 8.571 units in flight at any instant

BUNDLES = {
    # name            -> fields of the record summed to give the trial's cost
    "fees_only":      ("sup_fees",),
    "fees_funding":   ("sup_fees", "sup_fund_net"),
    "fees_fund_slip": ("sup_fees", "sup_fund_net", "sup_slip_rel"),
    "harshest":       ("sup_fees", "sup_fund_net", "sup_slip_abs"),
    "frictionless":   (),
}


def _d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


def load_btc(variant="futlock", bundle="fees_funding"):
    """275 BTC trials from round 4's committed walk-forward, as a book."""
    with open(os.path.join(RES, "fwd_backtest_btc.json")) as f:
        d = json.load(f)
    assert variant in d["variants"], (variant, d["variants"])
    fields = BUNDLES[bundle]
    out = []
    for r in d["records"]:
        v = r["v"][variant]
        cost = float(sum(v[f] for f in fields))
        t = _d(r["t"])
        out.append(dict(
            t=t, W=t + timedelta(days=H1D), E=t + timedelta(days=H2D),
            dvol=float(r["dvol"]), sig=float(r["sig"]), k=float(r["k"]),
            S_t=float(r["S_t"]), payoff=float(r["payoff"]),
            sup=float(v["sup"]), inf=float(v["inf"]),
            width=float(v["sup"] - v["inf"]),
            slack_up=float(v["slack_up"]),
            cost=cost,
            fee_opt=float(v["sup_fee_opt"]),
            fees=float(v["sup_fees"]),
            fund_net=float(v["sup_fund_net"]),
            contracts=float(v["sup_contracts"]),
            delta_max=float(v["sup_delta_max"]),
            XW=float(v["XW"]), XE=float(v["XE"]),
            pnl=float(v["slack_up"]) - cost,
        ))
    out.sort(key=lambda r: r["t"])
    return out, d


def load_eth():
    """138 ETH trials from round 2's committed walk-forward (FRICTIONLESS only --
    rounds 3 and 4 never costed ETH; see the note's section 6)."""
    with open(os.path.join(RES, "shortchain_backtest_eth.json")) as f:
        d = json.load(f)
    out = []
    for r in d["records"]:
        t = _d(r["t"])
        out.append(dict(
            t=t, W=t + timedelta(days=H1D), E=t + timedelta(days=H2D),
            dvol=float(r["dvol"]), sig=float(r["sig"]), k=float(r["k"]),
            S_t=float(r["S_t"]), payoff=float(r["fs_payoff"]),
            sup=float(r["fs_sup"]), inf=float(r["fs_inf"]),
            width=float(r["fs_sup"] - r["fs_inf"]),
            slack_up=float(r["fs_slack_up"]),
            XW=float(r["XW"]), XE=float(r["XE"]),
        ))
    out.sort(key=lambda r: r["t"])
    return out, d


# ----------------------------------------------------------------- statistics

def loss_stats(pnl):
    p = np.asarray(pnl, float)
    if p.size == 0:
        return dict(n=0)
    return dict(n=int(p.size), mean_bp=1e4 * float(p.mean()),
                median_bp=1e4 * float(np.median(p)),
                sd_bp=1e4 * float(p.std(ddof=1)) if p.size > 1 else 0.0,
                n_loss=int((p < 0).sum()),
                loss_rate=float((p < 0).mean()),
                p5_bp=1e4 * float(np.percentile(p, 5)),
                p1_bp=1e4 * float(np.percentile(p, 1)),
                worst_bp=1e4 * float(p.min()),
                best_bp=1e4 * float(p.max()),
                total_bp=1e4 * float(p.sum()))


def nw_se(x, lag):
    """Newey-West standard error of the mean of x at the given lag."""
    x = np.asarray(x, float)
    n = x.size
    e = x - x.mean()
    s = float(e @ e) / n
    for L in range(1, lag + 1):
        w = 1.0 - L / (lag + 1.0)
        s += 2.0 * w * float(e[L:] @ e[:-L]) / n
    return float(np.sqrt(max(s, 0.0) / n))


def autocorr(x, maxlag):
    x = np.asarray(x, float)
    e = x - x.mean()
    d0 = float(e @ e)
    return [1.0] + [float(e[L:] @ e[:-L]) / d0 for L in range(1, maxlag + 1)]


def max_drawdown(cum):
    """Max drawdown of a cumulative P&L curve, in the curve's own units."""
    c = np.asarray(cum, float)
    peak = np.maximum.accumulate(c)
    dd = peak - c
    i = int(np.argmax(dd))
    return float(dd[i]), i
