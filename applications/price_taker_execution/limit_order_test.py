r"""
Test B (pre-registered): does a passive limit entry — capturing the spread instead of
paying it, at the price of missing some trades — improve the net economics?

Policy (PREREGISTRATION.md §5), entry only, exits unchanged:
  short: post a sell limit at the current best ASK  = bid_close[t] + s[t]
  long : post a buy  limit at the current best BID  = bid_close[t]
  time in force W in {1,3,5,10} minutes; no fill => the trade is skipped.
  fill (primary, conservative): the OPPOSITE side of the book trades strictly through
      short: bid_high[u]  >  P            long: ask_low[u]  <  P   (ask = bid + s)
  fill (secondary, optimistic): >= / <=   (a touch fills)
  on fill at bar u: entry price = P, SL/TP recomputed from P, the 80-bar window
  starts at u, barriers/exits exactly as in the market-order simulator.

Economics of the policy: a short that entered passively at the ask and exits by
crossing the ask pays ask-to-ask, i.e. ~zero net spread; what replaces the spread cost
is adverse selection — the passive order fills preferentially when price is moving
against it. That is what the reported filled-subset-vs-all raw PF measures.

Usage: python limit_order_test.py SYMBOL
"""
import gc
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import exec_sim              # noqa: E402
import spread_model as sm    # noqa: E402
from cost_model_test import JOBS, summarise, usdjpy_lookup_factory  # noqa: E402

WS = [1, 3, 5, 10]
MAX_HOLD = 80


def find_fill(high, low, spread, bi, di, P, W, strict=True):
    """-> (filled bool, fill_offset int in 1..W). Vectorised over trades."""
    n = len(bi)
    filled = np.zeros(n, bool)
    off = np.zeros(n, np.int32)
    offs = np.arange(1, W + 1)
    B = 200_000
    for s0 in range(0, n, B):
        s1 = min(s0 + B, n)
        g = bi[s0:s1, None] + offs[None, :]
        sell = (di[s0:s1] < 0)[:, None]
        Pb = P[s0:s1][:, None]
        # short: needs the BID to trade through P ; long: needs the ASK to trade through P
        hit_short = (high[g] > Pb) if strict else (high[g] >= Pb)
        ask_low = low[g] + spread[g]
        hit_long = (ask_low < Pb) if strict else (ask_low <= Pb)
        hit = np.where(sell, hit_short, hit_long)
        del g, hit_short, hit_long, ask_low
        any_hit = hit.any(axis=1)
        first = np.argmax(hit, axis=1) + 1
        filled[s0:s1] = any_hit
        off[s0:s1] = np.where(any_hit, first, 0)
        del hit
    return filled, off


def run(sym, labels="corrected"):
    bars_p, sigs_p = JOBS[sym]
    model = sm.SpreadModel(sym)
    sigs = exec_sim.load_signals(sigs_p)
    bars = exec_sim.load_bars(bars_p, labels=labels)
    bdt, high, low, close = bars
    n_bars = len(bdt)
    bar_keys = (bdt.astype("datetime64[m]").astype(np.int64) +
                date(1970, 1, 1).toordinal() * 1440)
    spread = model.spread_for_keys(bar_keys)
    comm = sm.commission_series(sym, bar_keys, close,
                                usdjpy_lookup_factory() if sym == "GBPJPY" else None)

    pos = np.searchsorted(bdt, sigs["dt"])
    pos = np.clip(pos, 0, n_bars - 1)
    matched = (bdt[pos] == sigs["dt"]) & (pos + MAX_HOLD + max(WS) < n_bars)
    bi = pos[matched]
    di = sigs["dir"][matched]
    sl = sigs["sl"][matched]
    tp = sigs["tp"][matched]
    entry_t = sigs["dt"][matched]
    is_sell = di < 0

    # market-order reference on the identical trade subset
    ref_entry = close[bi] + (~is_sell) * spread[bi]
    oc, ex, bh = exec_sim.barrier_scan(high, low, close, spread, bi, di, ref_entry,
                                       ref_entry - di * sl, ref_entry + di * tp)
    ref_pnl = di * (ex - ref_entry)
    out = {"symbol": sym, "labels": labels,
           "market_order_reference": {
               "T0": summarise(entry_t, ref_pnl),
               "T1": summarise(entry_t, ref_pnl - comm[bi])},
           "policies": {}}
    del oc, ex, bh
    gc.collect()

    # passive limit price: the far touch
    P = np.where(is_sell, close[bi] + spread[bi], close[bi]).astype(np.float32)

    for strict in (True, False):
        for W in WS:
            filled, off = find_fill(high, low, spread, bi, di, P, W, strict=strict)
            k = filled.sum()
            tag = f"W{W}_{'strict' if strict else 'touch'}"
            if k == 0:
                out["policies"][tag] = {"fill_rate": 0.0}
                continue
            fbi = bi[filled] + off[filled]
            fdi = di[filled]
            fP = P[filled]
            oc, ex, bh = exec_sim.barrier_scan(
                high, low, close, spread, fbi, fdi, fP,
                fP - fdi * sl[filled], fP + fdi * tp[filled])
            pnl = fdi * (ex - fP)
            rec = {"fill_rate": float(filled.mean()),
                   "n_filled": int(k),
                   "mean_fill_delay_min": float(off[filled].mean()),
                   "T0": summarise(entry_t[filled], pnl),
                   "T1": summarise(entry_t[filled], pnl - comm[fbi]),
                   "market_order_on_filled_subset": summarise(entry_t[filled],
                                                              ref_pnl[filled]),
                   "adverse_selection_pf_gap": None}
            rec["adverse_selection_pf_gap"] = (
                rec["market_order_on_filled_subset"]["profit_factor"] -
                out["market_order_reference"]["T0"]["profit_factor"])
            out["policies"][tag] = rec
            del oc, ex, bh, pnl
            gc.collect()
            print(f"  {sym} {tag}: fill {rec['fill_rate']:.3f} "
                  f"PF(T0) {rec['T0']['profit_factor']:.4f} "
                  f"PF(T1) {rec['T1']['profit_factor']:.4f}", flush=True)
    return out


if __name__ == "__main__":
    sym = sys.argv[1]
    labels = sys.argv[2] if len(sys.argv) > 2 else "corrected"
    res = run(sym, labels)
    Path(__file__).with_name(f"limit_order_results_{sym}_{labels}.json").write_text(
        json.dumps(res, indent=1))
    print("saved", sym, labels)
