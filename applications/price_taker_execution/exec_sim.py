r"""
Execution-realistic trade simulator for a price taker.

This is `d:\xauusd_system\research\fast_sim.simulate_trades_fast` with exactly one
thing generalised: which side of the book each leg touches. Everything else --
MAX_HOLD=80, entry at the signal bar's close, SL-wins-ties, first-touch scan over
offsets 1..80, drop-signals-without-full-lookahead -- is inherited verbatim, and
`equivalence_check()` proves the generalisation collapses to the original when the
spread is identically zero.

Mechanics implemented (MT5, market orders, no own market impact):

              | SHORT (dir=-1)         | LONG (dir=+1)
  entry fill  | bid close              | ask close
  SL/TP set   | from the fill price    | from the fill price
  SL/TP test  | ask high / ask low     | bid high / bid low
  timeout     | ask close              | bid close
  P&L         | dir * (exit - entry), the two prices being on opposite sides

With ask = bid + spread this is implemented as a single additive shift `is_sell*s`
applied to the entry price, the trigger series and the timeout price -- so a flat
spread, a per-minute measured spread, or a modelled spread all drop into the same
code path.

IMPORTANT (see verify_ohlc_order.py): the xauusd_system `bars_*.csv` columns labelled
`high` and `close` are swapped relative to their contents -- Dukascopy's bi5 candle
record is (time, OPEN, CLOSE, LOW, HIGH, volume), not (time, open, high, low, close).
`load_bars()` exposes both readings so the effect can be measured rather than assumed.
"""
import gc

import numpy as np
import pandas as pd

MAX_HOLD = 80


def _parse_dt(series):
    idx = pd.to_datetime(series.to_numpy(), format="%Y.%m.%d %H:%M")
    return idx.values.astype("datetime64[m]")


def load_bars(path, labels="as_is"):
    """labels='as_is'    -> take the CSV header at face value (what the program does)
       labels='corrected'-> true High = CSV 'close' column, true Close = CSV 'high'
    Returns (dt datetime64[m], high f32, low f32, close f32)."""
    df = pd.read_csv(path, usecols=["datetime", "high", "low", "close"],
                     dtype={"high": np.float32, "low": np.float32, "close": np.float32})
    dt = _parse_dt(df["datetime"])
    col_h = df["high"].to_numpy(dtype=np.float32)
    col_l = df["low"].to_numpy(dtype=np.float32)
    col_c = df["close"].to_numpy(dtype=np.float32)
    del df
    gc.collect()
    if labels == "as_is":
        return dt, col_h, col_l, col_c
    if labels == "corrected":
        return dt, col_c, col_l, col_h          # high<-col_c, low<-col_l, close<-col_h
    raise ValueError(labels)


def load_signals(path, dir_col="direction_bias"):
    cols = ["datetime", dir_col, "signal_strength", "sl_pips", "tp_pips", "regime"]
    df = pd.read_csv(path, usecols=cols)
    di = df[dir_col].to_numpy(dtype=np.float32)
    stren = df["signal_strength"].to_numpy(dtype=np.float32)
    sl = df["sl_pips"].to_numpy(dtype=np.float32)
    tp = df["tp_pips"].to_numpy(dtype=np.float32)
    reg = df["regime"].to_numpy(dtype=np.float32)
    valid = (di != 0) & (stren != 0) & (sl > 0) & (tp > 0)
    dt = _parse_dt(df["datetime"])
    del df
    gc.collect()
    return {"dt": dt[valid], "dir": di[valid], "sl": sl[valid],
            "tp": tp[valid], "regime": reg[valid]}


def simulate(bars, sigs, spread=None, commission=None, max_hold=MAX_HOLD,
             batch_size=50_000):
    """bars: (dt, high, low, close) BID series.
       spread: float32 array aligned to bars (ask = bid + spread); None => 0.
       commission: float32 array aligned to bars (price units, round turn, charged
                   once per trade using the ENTRY bar's value); None => 0.
    Returns dict of per-trade arrays incl. entry/exit bar index."""
    bdt, high, low, close = bars
    n_bars = len(bdt)
    if spread is None:
        spread = np.zeros(n_bars, dtype=np.float32)

    pos = np.searchsorted(bdt, sigs["dt"])
    pos = np.clip(pos, 0, n_bars - 1)
    matched = bdt[pos] == sigs["dt"]
    matched &= (pos + max_hold < n_bars)

    bi = pos[matched]
    di = sigs["dir"][matched]
    sl = sigs["sl"][matched]
    tp = sigs["tp"][matched]
    reg = sigs["regime"][matched]
    entry_t = sigs["dt"][matched]
    n = len(bi)
    if n == 0:
        return None

    is_sell = (di < 0).astype(np.float32)
    is_buy = di > 0
    # entry: short fills on bid close, long fills on ask close = bid close + spread
    entry = close[bi] + (1.0 - is_sell) * spread[bi]
    sl_px = entry - di * sl
    tp_px = entry + di * tp

    outcome, exit_px, bars_held = barrier_scan(
        high, low, close, spread, bi, di, entry, sl_px, tp_px, max_hold, batch_size)

    pnl = di * (exit_px - entry)
    if commission is not None:
        pnl = pnl - commission[bi]
    exit_bi = bi + bars_held
    return {"entry_t": entry_t, "dir": di, "outcome": outcome, "pnl_px": pnl,
            "regime": reg, "bars_held": bars_held, "entry_bi": bi, "exit_bi": exit_bi,
            "entry_px": entry, "exit_px": exit_px}


def barrier_scan(high, low, close, spread, bi, di, entry, sl_px, tp_px,
                 max_hold=MAX_HOLD, batch_size=50_000):
    """First-touch SL/TP/timeout scan over offsets 1..max_hold, SL wins ties.
    Shorts are triggered on the ask (bid + spread), longs on the bid.
    Identical control flow to fast_sim.simulate_trades_fast's inner loop."""
    n = len(bi)
    is_sell = (di < 0).astype(np.float32)
    is_buy = di > 0
    outcome = np.zeros(n, dtype=np.int8)
    exit_px = np.empty(n, dtype=np.float32)
    bars_held = np.full(n, max_hold, dtype=np.int32)
    offsets = np.arange(1, max_hold + 1)
    for start in range(0, n, batch_size):
        end = min(start + batch_size, n)
        bi_b = bi[start:end]
        sell_b = is_sell[start:end][:, None]
        buy_b = is_buy[start:end]
        sl_b = sl_px[start:end][:, None]
        tp_b = tp_px[start:end][:, None]

        gidx = bi_b[:, None] + offsets[None, :]
        shift = spread[gidx] * sell_b          # shorts are triggered on the ask
        win_high = high[gidx] + shift
        win_low = low[gidx] + shift
        del gidx

        sl_hit = np.where(buy_b[:, None], win_low <= sl_b, win_high >= sl_b)
        tp_hit = np.where(buy_b[:, None], win_high >= tp_b, win_low <= tp_b)
        del win_high, win_low
        any_hit = sl_hit | tp_hit
        has_hit = any_hit.any(axis=1)
        first_step = np.argmax(any_hit, axis=1)
        row_ar = np.arange(end - start)
        sl_first = sl_hit[row_ar, first_step]
        del sl_hit, tp_hit, any_hit

        oc = np.zeros(end - start, dtype=np.int8)
        oc[has_hit & sl_first] = 1
        oc[has_hit & ~sl_first] = 2
        outcome[start:end] = oc

        ex = np.empty(end - start, dtype=np.float32)
        ex[oc == 1] = sl_px[start:end][oc == 1]
        ex[oc == 2] = tp_px[start:end][oc == 2]
        tmo = oc == 0
        if tmo.any():
            j = bi_b[tmo] + max_hold
            ex[tmo] = close[j] + is_sell[start:end][tmo] * spread[j]
        exit_px[start:end] = ex
        bars_held[start:end] = np.where(has_hit, first_step + 1, max_hold)
    return outcome, exit_px, bars_held


def metrics(pnl):
    pnl = np.asarray(pnl, dtype=np.float64)
    n = len(pnl)
    if n == 0:
        return {"n_trades": 0, "win_rate": 0.0, "profit_factor": 0.0,
                "total_pnl": 0.0, "avg_pnl": 0.0}
    gp = float(pnl[pnl > 0].sum())
    gl = float(-pnl[pnl < 0].sum())
    return {"n_trades": int(n),
            "win_rate": float((pnl > 0).mean()),
            "profit_factor": (gp / gl) if gl > 1e-9 else float("inf"),
            "total_pnl": float(pnl.sum()),
            "avg_pnl": float(pnl.mean()),
            "gross_profit": gp, "gross_loss": gl}


def equivalence_check(bars_path, sigs_path):
    """Gate G-E1: with spread == 0 this simulator must reproduce fast_sim exactly."""
    import importlib.util
    import sys
    spec = importlib.util.spec_from_file_location(
        "fast_sim", "d:/xauusd_system/research/fast_sim.py")
    fs = importlib.util.module_from_spec(spec)
    sys.modules["fast_sim"] = fs
    spec.loader.exec_module(fs)

    bars = fs.load_bars_arrays(bars_path)
    sigs = fs.load_signals_arrays(sigs_path, "direction_bias")
    ref = fs.simulate_trades_fast(bars, sigs)
    mine = simulate((bars[0], bars[1], bars[2], bars[3]), sigs, spread=None)
    same_n = len(ref["pnl_px"]) == len(mine["pnl_px"])
    same_oc = bool((ref["outcome"] == mine["outcome"]).all()) if same_n else False
    same_bh = bool((ref["bars_held"] == mine["bars_held"]).all()) if same_n else False
    rel = abs(float(ref["pnl_px"].sum()) - float(mine["pnl_px"].sum())) / \
        max(abs(float(ref["pnl_px"].sum())), 1e-9)
    return {"n_ref": int(len(ref["pnl_px"])), "n_new": int(len(mine["pnl_px"])),
            "same_n": bool(same_n), "identical_outcomes": same_oc,
            "identical_bars_held": same_bh, "rel_total_pnl_diff": float(rel),
            "pass": bool(same_n and same_oc and same_bh and rel < 1e-6)}


if __name__ == "__main__":
    import json
    jobs = [("XAUUSD", "d:/xauusd_system/bars_2020_2026.csv", "d:/xauusd_system/signals_v08_XAUUSD.csv"),
            ("USDJPY", "d:/xauusd_system/bars_USDJPY_full.csv", "d:/xauusd_system/signals_v08_USDJPY.csv"),
            ("GBPJPY", "d:/xauusd_system/bars_GBPJPY_full.csv", "d:/xauusd_system/signals_v08_GBPJPY.csv")]
    out = {}
    for sym, b, s in jobs:
        out[sym] = equivalence_check(b, s)
        print(sym, out[sym], flush=True)
        gc.collect()
    print(json.dumps(out, indent=1))
