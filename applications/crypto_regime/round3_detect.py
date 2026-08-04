"""Round 3: run the FROZEN round-2 detector on the out-of-sample perp panel.

Nothing here is a new design choice. Every parameter is copied from
round3_preregistration.md sections 2-3, which was committed before
round3_fetch.py ever ran:

    BSADF, lag 0, w_min = 90, on log close of the PERP's own daily klines
    wild (Rademacher) bootstrap null, HLST 2016, 500 reps per asset
    pointwise cv95
    episode = >=5 consecutive days above cv95   (primary)
    episode = >=2 consecutive days above cv95   (pre-declared S2 crash rule)
    turning points = Bry-Boschan / Pagan-Sossounov "PS-half" (121/243/61/30)

Causality note (pre-registration section 2): the wild null path
y*_s = sum_{j<=s} w_j r_j uses only returns through s, and BSADF_t of that path
uses only y*_0..y*_t, so cv95_t is a function of returns through day t alone.
The detector is strictly causal -- required, because round3_tests.py trades it.

Outputs -> results/round3/<SYM>.csv        date, close, bsadf, cv95, above
           results/round3_detect.json      per-asset GSADF p, episodes, turns
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from estimate import bsadf_sequence, episodes_from, W_MIN  # noqa: E402
from events_round2 import bry_boschan, PARAMS  # noqa: E402

ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto" / "round3_perp"
RES = HERE / "results"
OUTDIR = RES / "round3"
OUTDIR.mkdir(parents=True, exist_ok=True)

N_WILD = 500              # pre-registered
MIN_EPISODE = 5           # pre-registered primary
MIN_EPISODE_CRASH = 2     # pre-registered S2 (troughs only)
MIN_BARS = 1200           # pre-registered
SEED0 = 20260804


def load_perp(sym: str) -> pd.Series:
    df = pd.read_csv(DATA / f"{sym}_1d.csv", parse_dates=["date"])
    df = df.drop_duplicates("date").set_index("date").sort_index()
    c = df["close"].astype(float)
    return c[c > 0]


def wild_null(r: np.ndarray, T: int, n_mc: int, rng) -> np.ndarray:
    stats = np.full((n_mc, T), np.nan)
    for k in range(n_mc):
        w = rng.integers(0, 2, size=T - 1) * 2 - 1
        y = np.concatenate(([0.0], np.cumsum(w * r)))
        stats[k] = bsadf_sequence(y, W_MIN)
    return stats


def run_asset(args) -> dict:
    sym, seed = args
    t0 = time.time()
    close = load_perp(sym)
    if len(close) < MIN_BARS:
        return {"symbol": sym, "skipped": "too_few_bars", "n_bars": len(close)}
    p = np.log(close.values)
    dates = close.index
    r = np.diff(p)
    T = len(p)

    bs = bsadf_sequence(p, W_MIN)
    gsadf_obs = float(np.nanmax(bs))

    rng = np.random.default_rng(seed)
    stats = wild_null(r, T, N_WILD, rng)
    cv95 = np.nanquantile(stats, 0.95, axis=0)
    gnull = np.nanmax(stats, axis=1)
    n_ge = int(np.sum(gnull >= gsadf_obs))
    pval = (n_ge + 1) / (N_WILD + 1)
    # MC SE of the pointwise cv95 (bootstrap over the 500 null draws)
    b = np.empty((100, T))
    for i in range(100):
        idx = rng.integers(0, N_WILD, size=N_WILD)
        b[i] = np.nanquantile(stats[idx], 0.95, axis=0)
    cv95_se = float(np.nanmedian(np.nanstd(b, axis=0)))

    above = (bs > cv95) & ~np.isnan(bs) & ~np.isnan(cv95)
    pd.DataFrame({"date": dates, "close": close.values, "bsadf": bs,
                  "cv95": cv95, "above": above.astype(int)}
                 ).to_csv(OUTDIR / f"{sym}.csv", index=False)

    eps5 = episodes_from(dates, bs, cv95, MIN_EPISODE)
    eps2 = episodes_from(dates, bs, cv95, MIN_EPISODE_CRASH)

    prm = PARAMS["PS_half"]
    turns = bry_boschan(p, prm["window"], prm["min_cycle"], prm["min_phase"],
                        prm["move_span"])
    events = [{"date": str(dates[t].date()), "type": typ,
               "close": round(float(close.values[t]), 6)} for t, typ in turns]

    return {"symbol": sym, "n_bars": T,
            "first": str(dates[0].date()), "last": str(dates[-1].date()),
            "gsadf_obs": round(gsadf_obs, 3),
            "gsadf_wild_p": round(pval, 4),
            "gsadf_wild_q95": round(float(np.quantile(gnull, 0.95)), 3),
            "share_days_above_cv95": round(float(np.nanmean(above[W_MIN:])), 4),
            "cv95_mc_se_median": round(cv95_se, 3),
            "episodes_cv95_min5": eps5,
            "episodes_cv95_min2": eps2,
            "events_PS_half": events,
            "secs": round(time.time() - t0, 1)}


def main():
    man = json.load(open(DATA / "manifest.json"))
    syms = [s["symbol"] for s in man["symbols"]]
    print(f"{len(syms)} symbols; {N_WILD} wild reps each")
    jobs = [(s, SEED0 + i) for i, s in enumerate(syms)]
    out = {}
    with ProcessPoolExecutor(max_workers=10) as ex:
        for res in ex.map(run_asset, jobs):
            out[res["symbol"]] = res
            if "skipped" in res:
                print(f"  {res['symbol']:12s} SKIPPED ({res['skipped']})",
                      flush=True)
            else:
                print(f"  {res['symbol']:12s} T={res['n_bars']} "
                      f"GSADF={res['gsadf_obs']:.2f} p={res['gsadf_wild_p']:.3f} "
                      f"exc95={res['share_days_above_cv95']:.3f} "
                      f"eps5={len(res['episodes_cv95_min5'])} "
                      f"turns={len(res['events_PS_half'])} "
                      f"({res['secs']}s)", flush=True)

    with (RES / "round3_detect.json").open("w") as f:
        json.dump({"config": {"n_wild": N_WILD, "w_min": W_MIN,
                              "min_episode": MIN_EPISODE,
                              "min_episode_crash": MIN_EPISODE_CRASH,
                              "dating": PARAMS["PS_half"], "seed0": SEED0},
                   "assets": out}, f, indent=1)
    print("wrote", RES / "round3_detect.json")


if __name__ == "__main__":
    main()
