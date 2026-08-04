r"""
Stage 2 main test: does a real, time-varying, execution-mechanics-correct cost model
change the cost-adjusted verdict?

For each symbol and each bar-column reading (`as_is` / `corrected`, see
PREREGISTRATION_ADDENDUM.md §B):

  raw        spread = 0, commission = 0              (the pre-cost edge)
  flat       raw minus the program's flat scalar     (stage4_cost_adjusted.py:50)
  T0         modelled per-minute spread, no commission
  T1         modelled per-minute spread + commission (the primary decision tier)
  alpha      T0 with the whole spread series scaled by alpha in {0, .05, .1, .25, .5}
             -- "how much cheaper than reality would execution have to be?"

and, within T0/T1, the six pre-registered session variants S0..S5 (America/New_York).

Usage: python cost_model_test.py SYMBOL
"""
import gc
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
import exec_sim              # noqa: E402
import spread_model as sm    # noqa: E402

ANNUALIZATION = 252.0
MAX_HOLD = 80
N_BOOT, BLOCK = 5000, 20

JOBS = {"XAUUSD": ("d:/xauusd_system/bars_2020_2026.csv", "d:/xauusd_system/signals_v08_XAUUSD.csv"),
        "USDJPY": ("d:/xauusd_system/bars_USDJPY_full.csv", "d:/xauusd_system/signals_v08_USDJPY.csv"),
        "GBPJPY": ("d:/xauusd_system/bars_GBPJPY_full.csv", "d:/xauusd_system/signals_v08_GBPJPY.csv")}
FLAT = {"XAUUSD": {"optimistic": 0.15, "typical": 0.35, "pessimistic": 0.612},
        "USDJPY": {"optimistic": 0.005, "typical": 0.015, "pessimistic": 0.030},
        "GBPJPY": {"optimistic": 0.010, "typical": 0.025, "pessimistic": 0.050}}
ALPHAS = [0.0, 0.05, 0.10, 0.25, 0.50]


# ---- statistics, transcribed from research/stage4_cost_adjusted.py -----------
def sharpe_ann_from_daily(v):
    m, sd = v.mean(), v.std(ddof=1)
    return float((m / sd) * np.sqrt(ANNUALIZATION)) if sd > 1e-12 else 0.0


def daily_series(entry_t, pnl):
    day = entry_t.astype("datetime64[D]").astype(int)
    if len(day) == 0:
        return np.zeros(1)
    lo, hi = day.min(), day.max()
    out = np.zeros(hi - lo + 1)
    np.add.at(out, day - lo, pnl.astype(np.float64))
    return out


def block_bootstrap_p(x, seed=42):
    rng = np.random.default_rng(seed)
    T = len(x)
    if T < BLOCK * 2:
        return None, None, None
    nb = int(np.ceil(T / BLOCK))
    sh = np.empty(N_BOOT)
    for b in range(N_BOOT):
        st = rng.integers(0, T - BLOCK + 1, size=nb)
        s = np.concatenate([x[i:i + BLOCK] for i in st])[:T]
        sd = s.std(ddof=1)
        sh[b] = (s.mean() / sd) * np.sqrt(ANNUALIZATION) if sd > 1e-12 else 0.0
    lo, hi = np.percentile(sh, [2.5, 97.5])
    return float((sh <= 0).mean()), float(lo), float(hi)


def summarise(entry_t, pnl, with_boot=False):
    m = exec_sim.metrics(pnl)
    d = daily_series(entry_t, pnl)
    m["sharpe_ann"] = sharpe_ann_from_daily(d)
    yr = entry_t.astype("datetime64[Y]").astype(int) + 1970
    py = {}
    for y in np.unique(yr):
        p = pnl[yr == y].astype(np.float64)
        gp = float(p[p > 0].sum()); gl = float(-p[p < 0].sum())
        py[int(y)] = round((gp / gl) if gl > 1e-9 else float("inf"), 4)
    m["per_year_pf"] = py
    m["years_pf_ge_1"] = int(sum(1 for v in py.values() if v >= 1.0))
    if with_boot:
        p0, lo, hi = block_bootstrap_p(d)
        m["boot_p_sharpe_le_0"], m["boot_ci"] = p0, [lo, hi]
    return m


# ---- pre-registered session masks (America/New_York) -------------------------
def session_masks(bar_keys, tr):
    ent_k = bar_keys[tr["entry_bi"]]
    ex_k = bar_keys[tr["exit_bi"]]
    is_sell = tr["dir"] < 0
    cross_k = np.where(is_sell, ex_k, ent_k)       # the ask-crossing leg
    h_ent = sm.ny_hour(ent_k)
    h_cross = sm.ny_hour(cross_k)
    # S2: does [entry, entry+80] intersect 17:00-18:00 NY?
    b_ent = sm.ny_bucket(ent_k) * sm.BUCKET_MIN     # NY minute-of-day of entry
    roll0, roll1 = 17 * 60, 18 * 60
    end = b_ent + MAX_HOLD
    # an 80-minute window can only reach the 17:00-18:00 NY band on the same NY day
    # (or wrap past midnight, which cannot reach 17:00), so a same-day test suffices
    touch = (b_ent < roll1) & (end > roll0)
    return {
        "S0_all": np.ones(len(ent_k), bool),
        "S1_no_rollover_crossing": ~((h_cross == 17)),
        "S2_no_rollover_window": ~touch,
        "S3_liquid_day": (h_ent >= 3) & (h_ent < 16),
        "S4_ny_london_overlap": (h_ent >= 8) & (h_ent < 12),
        "S5_avoid_asia": ~((h_ent >= 18) | (h_ent < 3)),
    }


def usdjpy_lookup_factory():
    df = pd.read_csv("d:/xauusd_system/bars_USDJPY_full.csv", usecols=["datetime", "close"],
                     dtype={"close": np.float32})
    dt = pd.to_datetime(df["datetime"].to_numpy(), format="%Y.%m.%d %H:%M")
    ordi = (dt.view("int64") // (60 * 10 ** 9)) + \
        (date(1970, 1, 1).toordinal() * 1440)
    k = np.asarray(ordi, dtype=np.int64)
    v = df["close"].to_numpy(dtype=np.float32)
    del df

    def look(keys):
        j = np.clip(np.searchsorted(k, keys), 0, len(k) - 1)
        return v[j]
    return look


def run(sym):
    bars_p, sigs_p = JOBS[sym]
    model = sm.SpreadModel(sym)
    sigs = exec_sim.load_signals(sigs_p)
    res = {"symbol": sym, "spread_model": model.summary(),
           "spread_model_validation": model.validate(), "readings": {}}

    # bar minute-keys (same convention as stage4_cost_adjusted._parse_datekey)
    dt0 = exec_sim.load_bars(bars_p, labels="as_is")[0]
    bar_keys = (dt0.astype("datetime64[m]").astype(np.int64) +
                date(1970, 1, 1).toordinal() * 1440)
    spread_all = model.spread_for_keys(bar_keys)
    res["spread_applied"] = {
        "mean": float(spread_all.mean()), "median": float(np.median(spread_all)),
        "p05": float(np.percentile(spread_all, 5)), "p95": float(np.percentile(spread_all, 95)),
        "n_bars": int(len(spread_all))}
    del dt0
    gc.collect()

    for labels in ("as_is", "corrected"):
        bars = exec_sim.load_bars(bars_p, labels=labels)
        comm = sm.commission_series(sym, bar_keys, bars[3],
                                    usdjpy_lookup_factory() if sym == "GBPJPY" else None)
        block = {}

        tr0 = exec_sim.simulate(bars, sigs, spread=None)
        block["raw"] = summarise(tr0["entry_t"], tr0["pnl_px"], with_boot=False)
        for name, c in FLAT[sym].items():
            block["flat_" + name] = summarise(tr0["entry_t"], tr0["pnl_px"] - c,
                                              with_boot=(name == "typical"))
        block["breakeven_cost"] = block["raw"]["avg_pnl"]

        tr = exec_sim.simulate(bars, sigs, spread=spread_all)
        masks = session_masks(bar_keys, tr)
        comm_tr = comm[tr["entry_bi"]]
        block["mean_commission"] = float(comm_tr.mean())
        for tier, pnl in (("T0_spread_only", tr["pnl_px"]),
                          ("T1_spread_plus_commission", tr["pnl_px"] - comm_tr)):
            block[tier] = {}
            for sname, msk in masks.items():
                block[tier][sname] = summarise(
                    tr["entry_t"][msk], pnl[msk],
                    with_boot=(sname == "S0_all"))
                block[tier][sname]["frac_trades_kept"] = float(msk.mean())
        # per-trade realised cost decomposition
        d0 = tr0["pnl_px"].astype(np.float64)
        d1 = tr["pnl_px"].astype(np.float64)
        block["realised_spread_cost_per_trade"] = float((d0 - d1).mean())
        block["modelled_spread_at_entry_mean"] = float(spread_all[tr["entry_bi"]].mean())
        del tr
        gc.collect()

        block["alpha_sweep_T0"] = {}
        for a in ALPHAS:
            tra = exec_sim.simulate(bars, sigs, spread=(spread_all * a).astype(np.float32))
            block["alpha_sweep_T0"]["alpha_%.2f" % a] = summarise(tra["entry_t"], tra["pnl_px"])
            del tra
            gc.collect()

        res["readings"][labels] = block
        del bars, tr0, comm
        gc.collect()
        print(f"  {sym} {labels} done", flush=True)
    return res


if __name__ == "__main__":
    sym = sys.argv[1]
    out = run(sym)
    Path(__file__).with_name(f"cost_model_results_{sym}.json").write_text(json.dumps(out, indent=1))
    print("saved", sym)
