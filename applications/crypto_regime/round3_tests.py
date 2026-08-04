"""Round 3: the pre-registered tests. Nothing here is chosen after seeing data.

Implements round3_preregistration.md sections 3-5 verbatim:

  TEST A  A1 pooled one-sided Mann-Whitney, S(hits) > S(misses), alpha .05
          A2 cluster-level one-sided Wilcoxon signed-rank on
             d = mean S(hits) - mean S(misses) within 45d single-linkage
             event clusters, alpha .05
          TEST A passes iff BOTH pass (conjunction declared in advance).

  TEST B  R3-TRADE: short at close of day t iff (1) t is the >=5th consecutive
          day above cv95, (2) episode is bull-side, (3) trailing-30d annualised
          funding >= +0.25.  Hold 30 calendar days.  One position per asset.
          Cost primary 30bp round-trip (7bp fee + 8bp slippage per side);
          declared sensitivities 20bp and 50bp.  Short RECEIVES funding.
          B1 mean net > 0 (30-day calendar-block bootstrap, one-sided .05)
          B2 beats asset-and-year-matched placebo entries (2000 panels, .05)
          B3 mean net >= +1.0% AND one-sided 95% lower bound > 0
          TEST B passes iff B1, B2 and B3 all pass.

  S1..S5  pre-declared secondaries (cannot change the verdict).

Outputs -> results/round3_tests.json, round3_trades.csv, round3_events.csv
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import stats as sstats

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
DATA = ROOT / "data" / "crypto" / "round3_perp"
RES = HERE / "results"
DET = RES / "round3"

PRE_WIN = 30              # funding window, frozen from round 2
MIN_FUND_OBS = 24         # round 2's "len(w) < PRE_WIN*0.8 -> drop" rule
HIT_WINDOW = 30
CLUSTER_LINK = 45
F_THRESHOLD = 0.25
HOLD_DAYS = 30
COST_PRIMARY = 0.0030
COST_SENS = {"optimistic_20bp": 0.0020, "stressed_50bp": 0.0050}
N_BOOT = 4000
N_PLACEBO = 2000
BLOCK_DAYS = 30
SEED = 20260804


def daily_funding(sym: str) -> pd.Series:
    df = pd.read_csv(DATA / f"{sym}_funding.csv")
    ts = pd.to_datetime(df["funding_time_utc"], format="ISO8601", utc=True)
    df["date"] = ts.dt.tz_convert(None).dt.normalize()
    return df.groupby("date")["funding_rate"].sum()   # daily carry


class Asset:
    """Everything the tests need for one symbol, precomputed once."""

    def __init__(self, sym: str):
        df = pd.read_csv(DET / f"{sym}.csv", parse_dates=["date"])
        self.sym = sym
        self.dates = pd.DatetimeIndex(df["date"])
        self.close = df["close"].values.astype(float)
        self.above = df["above"].values.astype(bool)
        self.bsadf = df["bsadf"].values
        T = len(df)

        f = daily_funding(sym)
        self.f_raw = f
        fd = f.reindex(self.dates)                  # NaN where no record
        self.fd = fd.fillna(0.0).values             # for accruals
        # trailing-30d annualised funding, >= MIN_FUND_OBS real observations
        self.F = (fd.rolling(PRE_WIN, min_periods=MIN_FUND_OBS).mean() * 365).values

        # 30-day-hold exit index, gross short return, funding received
        tgt = self.dates + pd.Timedelta(days=HOLD_DAYS)
        j = np.searchsorted(self.dates.values, tgt.values, side="left")
        self.valid = j < T
        jj = np.clip(j, 0, T - 1)
        self.exit_idx = jj
        self.gross = np.where(self.valid,
                              (self.close - self.close[jj]) / self.close, np.nan)
        cs = np.concatenate(([0.0], np.cumsum(self.fd)))
        # funding paid on days (i, exit] -> a short RECEIVES it when positive
        self.fund = np.where(self.valid, cs[jj + 1] - cs[np.arange(T) + 1], np.nan)

        # consecutive-run length of 'above', and index where the run started
        run = np.zeros(T, int)
        start = np.zeros(T, int)
        for i in range(T):
            if self.above[i]:
                run[i] = run[i - 1] + 1 if i and self.above[i - 1] else 1
                start[i] = start[i - 1] if i and self.above[i - 1] else i
        self.run = run
        self.run_start = start
        self.logc = np.log(self.close)
        self.years = self.dates.year.values


def event_S(f: pd.Series, turn: pd.Timestamp, typ: str):
    w = f.loc[turn - pd.Timedelta(days=PRE_WIN):turn]
    if len(w) < MIN_FUND_OBS:
        return None
    F = float(w.mean() * 365)
    return F if typ == "P" else -F


def hit(turn: pd.Timestamp, episodes, window=HIT_WINDOW) -> bool:
    lo = turn - pd.Timedelta(days=window)
    hi = turn + pd.Timedelta(days=window)
    return any(pd.Timestamp(e["start"]) <= hi and pd.Timestamp(e["end"]) >= lo
               for e in episodes)


# ------------------------------------------------------------------ Test A --

def test_A(events: pd.DataFrame) -> dict:
    x1 = events.loc[events.hit, "S"].values
    x0 = events.loc[~events.hit, "S"].values
    if len(x1) == 0 or len(x0) == 0:
        return {"A1_pooled_mw": {"n_hit": int(len(x1)), "n_miss": int(len(x0)),
                                 "note": "degenerate: one group empty",
                                 "pass": False},
                "A2_cluster_wilcoxon": {"pass": False},
                "TEST_A_pass": False}
    n = len(x1) + len(x0)
    method = "exact" if n <= 20 else "asymptotic"
    u, p1 = sstats.mannwhitneyu(x1, x0, alternative="greater", method=method)
    auc = float(u / (len(x1) * len(x0)))

    ev = events.sort_values("date").reset_index(drop=True)
    cid, cur, prev = [], 0, None
    for d in ev["date"]:
        if prev is not None and (d - prev).days > CLUSTER_LINK:
            cur += 1
        cid.append(cur)
        prev = d
    ev["cluster"] = cid
    ds, detail = [], []
    for c, g in ev.groupby("cluster"):
        h, m = g.loc[g.hit, "S"], g.loc[~g.hit, "S"]
        if len(h) and len(m):
            d = float(h.mean() - m.mean())
            ds.append(d)
            detail.append({"cluster": int(c),
                           "span": f"{g.date.min().date()}..{g.date.max().date()}",
                           "n_hit": int(len(h)), "n_miss": int(len(m)),
                           "mean_S_hit": round(float(h.mean()), 4),
                           "mean_S_miss": round(float(m.mean()), 4),
                           "d": round(d, 4)})
    p2 = None
    if len(ds) >= 3 and np.any(np.asarray(ds) != 0):
        p2 = float(sstats.wilcoxon(ds, alternative="greater").pvalue)
    return {"A1_pooled_mw": {"n_hit": int(len(x1)), "n_miss": int(len(x0)),
                             "method": method,
                             "mean_S_hit": round(float(np.mean(x1)), 4),
                             "mean_S_miss": round(float(np.mean(x0)), 4),
                             "median_S_hit": round(float(np.median(x1)), 4),
                             "median_S_miss": round(float(np.median(x0)), 4),
                             "auc": round(auc, 3),
                             "p_one_sided": round(float(p1), 4),
                             "pass": bool(p1 <= 0.05)},
            "A2_cluster_wilcoxon": {"n_clusters_used": len(ds),
                                    "n_clusters_total": int(ev.cluster.nunique()),
                                    "median_d": None if not ds else round(
                                        float(np.median(ds)), 4),
                                    "mean_d": None if not ds else round(
                                        float(np.mean(ds)), 4),
                                    "frac_d_positive": None if not ds else round(
                                        float(np.mean(np.asarray(ds) > 0)), 3),
                                    "p_one_sided": None if p2 is None else round(p2, 4),
                                    "pass": bool(p2 is not None and p2 <= 0.05),
                                    "clusters": detail},
            "TEST_A_pass": bool(p1 <= 0.05 and p2 is not None and p2 <= 0.05)}


# ------------------------------------------------------------------ Test B --

def build_trades(assets: dict, rule: str) -> pd.DataFrame:
    rows = []
    for sym, a in assets.items():
        open_until = -1
        for i in range(len(a.dates)):
            if i <= open_until or not a.valid[i]:
                continue
            if rule == "R3":
                if a.run[i] < 5:
                    continue
                if a.logc[i] - a.logc[a.run_start[i]] <= 0:
                    continue
            F = a.F[i]
            if not np.isfinite(F) or F < F_THRESHOLD:
                continue
            rows.append({"symbol": sym, "entry": a.dates[i],
                         "exit": a.dates[a.exit_idx[i]],
                         "F_entry": round(float(F), 4),
                         "gross_short": float(a.gross[i]),
                         "funding_recv": float(a.fund[i]),
                         "net_primary": float(a.gross[i] + a.fund[i]
                                              - COST_PRIMARY)})
            open_until = a.exit_idx[i]
    return pd.DataFrame(rows)


def block_bootstrap_mean(net, entries: pd.Series, rng) -> np.ndarray:
    t0 = entries.min()
    blk = ((entries - t0).dt.days // BLOCK_DAYS).values
    ids = np.unique(blk)
    idx_by_blk = [np.where(blk == b)[0] for b in ids]
    means = np.empty(N_BOOT)
    for k in range(N_BOOT):
        draw = rng.integers(0, len(ids), size=len(ids))
        sel = np.concatenate([idx_by_blk[b] for b in draw])
        means[k] = net[sel].mean()
    return means


def placebo_test(trades: pd.DataFrame, assets: dict, rng) -> dict:
    """B2: same asset, same calendar year, random entry day, same hold+cost."""
    pools = []
    for _, tr in trades.iterrows():
        a = assets[tr.symbol]
        ok = np.where((a.years == tr.entry.year) & a.valid)[0]
        if len(ok):
            pools.append(a.gross[ok] + a.fund[ok] - COST_PRIMARY)
    obs = float(trades.net_primary.mean())
    panel = np.empty(N_PLACEBO)
    for k in range(N_PLACEBO):
        panel[k] = float(np.mean([pl[rng.integers(0, len(pl))] for pl in pools]))
    p = (np.sum(panel >= obs) + 1) / (N_PLACEBO + 1)
    return {"n_matched": len(pools),
            "signal_mean_net": round(obs, 5),
            "placebo_mean_net_mean": round(float(np.mean(panel)), 5),
            "placebo_mean_net_q95": round(float(np.quantile(panel, 0.95)), 5),
            "p_one_sided": round(float(p), 4), "pass": bool(p <= 0.05)}


def test_B(trades: pd.DataFrame, assets: dict, rng, label="R3") -> dict:
    if len(trades) == 0:
        return {"n_trades": 0, "note": "no signals fired", "TEST_B_pass": False}
    net = trades.net_primary.values
    means = block_bootstrap_mean(net, trades.entry, rng)
    lo = float(np.quantile(means, 0.05))
    p_b1 = float(np.mean(means <= 0.0))
    out = {
        "n_trades": int(len(trades)),
        "n_assets": int(trades.symbol.nunique()),
        "first_entry": str(trades.entry.min().date()),
        "last_entry": str(trades.entry.max().date()),
        "mean_gross_short": round(float(trades.gross_short.mean()), 5),
        "mean_funding_recv": round(float(trades.funding_recv.mean()), 5),
        "mean_net_primary_30bp": round(float(net.mean()), 5),
        "median_net_primary_30bp": round(float(np.median(net)), 5),
        "win_rate": round(float(np.mean(net > 0)), 3),
        "std_net": round(float(net.std(ddof=1)), 5),
        "B1_block_bootstrap": {"lower_95_one_sided": round(lo, 5),
                               "p_one_sided": round(p_b1, 4),
                               "pass": bool(p_b1 <= 0.05)},
        "B3_magnitude_gate": {"threshold": 0.01,
                              "mean_net": round(float(net.mean()), 5),
                              "lower_bound_positive": bool(lo > 0),
                              "pass": bool(net.mean() >= 0.01 and lo > 0)},
    }
    for k, c in COST_SENS.items():
        out[f"mean_net_{k}"] = round(float((trades.gross_short
                                            + trades.funding_recv - c).mean()), 5)
    out["S4_decomposition"] = {
        "mean_price_component": round(float(trades.gross_short.mean()), 5),
        "mean_funding_carry": round(float(trades.funding_recv.mean()), 5),
        "by_year": {str(y): {"n": int(len(g)),
                             "mean_net": round(float(g.net_primary.mean()), 5),
                             "mean_price": round(float(g.gross_short.mean()), 5),
                             "mean_carry": round(float(g.funding_recv.mean()), 5)}
                    for y, g in trades.groupby(trades.entry.dt.year)},
    }
    if label == "R3":
        out["B2_placebo"] = placebo_test(trades, assets, rng)
        out["TEST_B_pass"] = bool(out["B1_block_bootstrap"]["pass"]
                                  and out["B2_placebo"]["pass"]
                                  and out["B3_magnitude_gate"]["pass"])
    return out


# ------------------------------------------------------------------ main ----

def main():
    rng = np.random.default_rng(SEED)
    detect_file = sys.argv[1] if len(sys.argv) > 1 else "round3_detect.json"
    det = json.load(open(RES / detect_file))["assets"]
    syms = [s for s, v in det.items() if "skipped" not in v]
    print(f"{len(syms)} assets in analysis", flush=True)
    assets = {s: Asset(s) for s in syms}

    rows, luck = [], []
    for sym in syms:
        a = det[sym]
        A = assets[sym]
        eps5, eps2 = a["episodes_cv95_min5"], a["episodes_cv95_min2"]
        for e in a["events_PS_half"]:
            turn = pd.Timestamp(e["date"])
            rows.append({"symbol": sym, "date": turn, "type": e["type"],
                         "S": event_S(A.f_raw, turn, e["type"]),
                         "hit": hit(turn, eps5),
                         "hit_crashrule": hit(turn, eps2)})
        ind = pd.Series(False, index=A.dates)
        for e in eps5:
            ind.loc[pd.Timestamp(e["start"]):pd.Timestamp(e["end"])] = True
        pad = np.convolve(ind.values.astype(int),
                          np.ones(2 * HIT_WINDOW + 1, int), "same")
        luck.append(float((pad > 0).mean()))

    ev_all = pd.DataFrame(rows)
    ev = ev_all.dropna(subset=["S"]).copy()
    print(f"{len(ev_all)} turning points, {len(ev)} with funding coverage",
          flush=True)

    out = {"n_assets": len(syms), "n_events_total": int(len(ev_all)),
           "n_events_with_funding": int(len(ev))}
    out["TEST_A"] = test_A(ev)
    print("TEST A done", flush=True)

    trades = build_trades(assets, "R3")
    out["TEST_B"] = test_B(trades, assets, rng, "R3")
    if len(trades):
        trades.to_csv(RES / "round3_trades.csv", index=False)
    print("TEST B done", flush=True)

    tr_f = build_trades(assets, "fundonly")
    out["S5_funding_only_ablation"] = test_B(tr_f, assets, rng, "fundonly")

    ps = np.array([det[s]["gsadf_wild_p"] for s in syms])
    k = int(np.sum(ps <= 0.05))
    out["S1_gsadf"] = {
        "n_assets": len(syms), "n_reject_5pct": k,
        "expected_by_chance": round(0.05 * len(syms), 2),
        "binomial_p_one_sided_IGNORING_cross_asset_dependence":
            round(float(sstats.binomtest(k, len(syms), 0.05,
                                         alternative="greater").pvalue), 4),
        "median_p": round(float(np.median(ps)), 3),
        "assets_rejecting": sorted([s for s in syms
                                    if det[s]["gsadf_wild_p"] <= 0.05])}

    tro = ev_all[ev_all.type == "T"]
    pks = ev_all[ev_all.type == "P"]
    out["S2_crash_rule_min2days"] = {
        "trough_hits_primary_rule": f"{int(tro.hit.sum())}/{len(tro)}",
        "trough_rate_primary": round(float(tro.hit.mean()), 3),
        "trough_hits_crash_rule": f"{int(tro.hit_crashrule.sum())}/{len(tro)}",
        "trough_rate_crash_rule": round(float(tro.hit_crashrule.mean()), 3)}
    out["S3_hit_rates"] = {
        "pooled": f"{int(ev_all.hit.sum())}/{len(ev_all)}",
        "pooled_rate": round(float(ev_all.hit.mean()), 3),
        "peaks": f"{int(pks.hit.sum())}/{len(pks)}",
        "peak_rate": round(float(pks.hit.mean()), 3),
        "troughs": f"{int(tro.hit.sum())}/{len(tro)}",
        "trough_rate": round(float(tro.hit.mean()), 3),
        "luck_baseline_mean": round(float(np.mean(luck)), 3),
        "binomial_p_vs_luck_IGNORING_dependence": round(float(
            sstats.binomtest(int(ev_all.hit.sum()), len(ev_all),
                             float(np.mean(luck)),
                             alternative="greater").pvalue), 4)}

    ev_all.to_csv(RES / "round3_events.csv", index=False)
    with (RES / "round3_tests.json").open("w") as fp:
        json.dump(out, fp, indent=1, default=str)

    show = {k: v for k, v in out.items() if k != "TEST_A"}
    print(json.dumps(show, indent=1, default=str)[:7000])
    print("\nTEST_A A1:", json.dumps(out["TEST_A"]["A1_pooled_mw"], default=str))
    print("TEST_A A2:", json.dumps({k: v for k, v in
                                    out["TEST_A"]["A2_cluster_wilcoxon"].items()
                                    if k != "clusters"}, default=str))
    print("TEST_A_pass:", out["TEST_A"]["TEST_A_pass"])
    print("wrote", RES / "round3_tests.json")


if __name__ == "__main__":
    main()
