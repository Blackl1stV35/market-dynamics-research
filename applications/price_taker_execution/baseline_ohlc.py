r"""
Gate G-D3: what happens to the raw (pre-cost) edge when the bar files' swapped
`high`/`close` columns are un-swapped?

Runs the inherited trade simulation (exec_sim.simulate, spread=0, commission=0 --
identical to research/fast_sim by gate G-E1) twice per symbol:
  as_is      -- columns at face value; this is what every backtest in the program did
  corrected  -- true High = CSV 'close' column, true Close = CSV 'high' column

and reports full-sample metrics, per-calendar-year profit factor, and the SL/TP/timeout
outcome mix split by trade direction (the buy-vs-sell SL-hit-rate asymmetry the
xauusd_system project previously patched by widening the buy-side stop).

Usage: python baseline_ohlc.py SYMBOL
"""
import gc
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import exec_sim  # noqa: E402

JOBS = {"XAUUSD": ("d:/xauusd_system/bars_2020_2026.csv", "d:/xauusd_system/signals_v08_XAUUSD.csv"),
        "USDJPY": ("d:/xauusd_system/bars_USDJPY_full.csv", "d:/xauusd_system/signals_v08_USDJPY.csv"),
        "GBPJPY": ("d:/xauusd_system/bars_GBPJPY_full.csv", "d:/xauusd_system/signals_v08_GBPJPY.csv")}


def outcome_mix(tr, mask):
    oc = tr["outcome"][mask]
    n = len(oc)
    if n == 0:
        return {"n": 0}
    return {"n": int(n), "sl_rate": float((oc == 1).mean()),
            "tp_rate": float((oc == 2).mean()), "timeout_rate": float((oc == 0).mean()),
            "avg_pnl": float(tr["pnl_px"][mask].mean()),
            "mean_bars_held": float(tr["bars_held"][mask].mean())}


def per_year(tr):
    years = tr["entry_t"].astype("datetime64[Y]").astype(int) + 1970
    out = {}
    for y in np.unique(years):
        p = tr["pnl_px"][years == y].astype(np.float64)
        gp = float(p[p > 0].sum()); gl = float(-p[p < 0].sum())
        out[int(y)] = {"n": int(len(p)), "pf": (gp / gl) if gl > 1e-9 else None,
                       "total_pnl": float(p.sum()), "avg_pnl": float(p.mean())}
    return out


def run(sym):
    bars_p, sigs_p = JOBS[sym]
    sigs = exec_sim.load_signals(sigs_p)
    res = {}
    for labels in ("as_is", "corrected"):
        bars = exec_sim.load_bars(bars_p, labels=labels)
        tr = exec_sim.simulate(bars, sigs)
        m = exec_sim.metrics(tr["pnl_px"])
        buy = tr["dir"] > 0
        res[labels] = {"metrics": m,
                       "by_direction": {"buy": outcome_mix(tr, buy),
                                        "sell": outcome_mix(tr, ~buy)},
                       "per_year": per_year(tr),
                       "outcome_mix_all": outcome_mix(tr, np.ones(len(tr["dir"]), bool))}
        del bars, tr
        gc.collect()
    return res


if __name__ == "__main__":
    sym = sys.argv[1]
    out = run(sym)
    p = Path(__file__).with_name("baseline_ohlc_%s.json" % sym)
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
