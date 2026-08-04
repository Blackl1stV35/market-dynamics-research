"""Round 3 addenda.

Two kinds of thing live here, labelled as such and kept out of the verdict:

(a) One MECHANICAL FIX to a pre-registered secondary. S2 (crash-tuned rule,
    >=2-day episodes for troughs) was compared in round3_tests.py against the
    luck baseline computed from the >=5-day episode set. That is not
    apples-to-apples: a 2-day rule marks more days, so its luck baseline is
    mechanically higher. The matched baseline is computed here. This changes
    no test and no threshold.

(b) POST-HOC DESCRIPTIVES that cannot change the verdict, computed only
    because the pre-registered Test B failed and the reader is owed an honest
    account of *how* it failed:
      - the mirror (long) version of R3-TRADE vs its matched placebo;
      - how many pre-registered short trades exceed -100% (i.e. would have
        been liquidated at 1x on a perp);
      - median-based versions of the Test-B statistics, since the means are
        dominated by a handful of 2021 altcoin melt-ups;
      - the signal-vs-placebo forward-return differential with a CI.

Outputs -> results/round3_addenda.json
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
RES = HERE / "results"

from round3_tests import (Asset, COST_PRIMARY, HIT_WINDOW, N_PLACEBO,  # noqa: E402
                          block_bootstrap_mean, SEED)

rng = np.random.default_rng(SEED + 1)
det = json.load(open(RES / "round3_detect.json"))["assets"]
syms = [s for s, v in det.items() if "skipped" not in v]
assets = {s: Asset(s) for s in syms}
ev = pd.read_csv(RES / "round3_events.csv", parse_dates=["date"])
tr = pd.read_csv(RES / "round3_trades.csv", parse_dates=["entry", "exit"])
out = {}

# ---- (a) matched luck baseline for the >=2-day crash rule -------------------
luck5, luck2 = [], []
for s in syms:
    A = assets[s]
    for key, acc in (("episodes_cv95_min5", luck5), ("episodes_cv95_min2", luck2)):
        ind = pd.Series(False, index=A.dates)
        for e in det[s][key]:
            ind.loc[pd.Timestamp(e["start"]):pd.Timestamp(e["end"])] = True
        pad = np.convolve(ind.values.astype(int),
                          np.ones(2 * HIT_WINDOW + 1, int), "same")
        acc.append(float((pad > 0).mean()))
tro = ev[ev.type == "T"]
b5, b2 = float(np.mean(luck5)), float(np.mean(luck2))
out["S2_fixed_matched_baseline"] = {
    "note": "mechanical fix: the >=2-day crash rule must be scored against the "
            ">=2-day luck baseline, not the >=5-day one",
    "luck_baseline_min5": round(b5, 4),
    "luck_baseline_min2": round(b2, 4),
    "trough_rate_primary_min5": round(float(tro.hit.mean()), 4),
    "trough_rate_crash_min2": round(float(tro.hit_crashrule.mean()), 4),
    "binom_p_troughs_min5_vs_matched": round(float(sstats.binomtest(
        int(tro.hit.sum()), len(tro), b5, alternative="greater").pvalue), 4),
    "binom_p_troughs_min2_vs_matched": round(float(sstats.binomtest(
        int(tro.hit_crashrule.sum()), len(tro), b2, alternative="greater").pvalue), 4),
}

# ---- (b) post-hoc: mirror (long) rule and its placebo -----------------------
net_long = (-tr.gross_short - tr.funding_recv - COST_PRIMARY).values
pools = []
for _, r in tr.iterrows():
    A = assets[r.symbol]
    ok = np.where((A.years == r.entry.year) & A.valid)[0]
    if len(ok):
        pools.append(-A.gross[ok] - A.fund[ok] - COST_PRIMARY)
panel = np.array([np.mean([pl[rng.integers(0, len(pl))] for pl in pools])
                  for _ in range(N_PLACEBO)])
obs_long = float(net_long.mean())
means_long = block_bootstrap_mean(net_long, tr.entry, rng)
out["POSTHOC_mirror_long_rule"] = {
    "WARNING": "POST-HOC SIGN FLIP. The pre-registered direction was SHORT. "
               "This is reported only to show the flip is not a hidden edge.",
    "n_trades": int(len(tr)),
    "mean_net_long": round(obs_long, 5),
    "median_net_long": round(float(np.median(net_long)), 5),
    "block_boot_lower_95": round(float(np.quantile(means_long, 0.05)), 5),
    "matched_placebo_mean_net_long": round(float(np.mean(panel)), 5),
    "p_signal_beats_placebo_one_sided":
        round(float((np.sum(panel >= obs_long) + 1) / (N_PLACEBO + 1)), 4),
}

# ---- (b) ruin / liquidation and robust location -----------------------------
net_s = tr.net_primary.values
out["POSTHOC_short_rule_pathology"] = {
    "n_trades": int(len(tr)),
    "n_trades_worse_than_minus_100pct": int(np.sum(net_s < -1.0)),
    "worst_trade": round(float(net_s.min()), 4),
    "share_of_trades_in_2021": round(float((tr.entry.dt.year == 2021).mean()), 3),
    "mean_net_short": round(float(net_s.mean()), 5),
    "median_net_short": round(float(np.median(net_s)), 5),
    "mean_net_short_excluding_2021": round(float(
        net_s[(tr.entry.dt.year != 2021).values].mean()), 5),
    "n_trades_excluding_2021": int((tr.entry.dt.year != 2021).sum()),
}

# ---- (b) information content: signal vs placebo forward move ---------------
fwd_sig = -tr.gross_short.values                      # 30d simple price return
pools_p = []
for _, r in tr.iterrows():
    A = assets[r.symbol]
    ok = np.where((A.years == r.entry.year) & A.valid)[0]
    if len(ok):
        pools_p.append(-A.gross[ok])
diffs = np.array([np.mean(fwd_sig) - np.mean([pl[rng.integers(0, len(pl))]
                                              for pl in pools_p])
                  for _ in range(N_PLACEBO)])
out["POSTHOC_forward_return_vs_placebo"] = {
    "note": "how much LOWER is the 30d forward price return after a signal "
            "than after a random entry in the same asset-year",
    "mean_fwd_after_signal": round(float(np.mean(fwd_sig)), 5),
    "mean_fwd_after_placebo": round(float(np.mean(fwd_sig) - np.mean(diffs)), 5),
    "differential": round(float(np.mean(diffs)), 5),
    # p = P(a random-entry panel gives a mean forward return AT OR BELOW the
    # signal's), i.e. the fraction of placebo panels at least as "bearish"
    "p_one_sided_signal_lower": round(float((np.sum(diffs >= 0) + 1)
                                            / (N_PLACEBO + 1)), 4),
}

# ---- exact A1 p-value -------------------------------------------------------
evf = ev.dropna(subset=["S"])
u, p1 = sstats.mannwhitneyu(evf.loc[evf.hit, "S"], evf.loc[~evf.hit, "S"],
                            alternative="greater", method="asymptotic")
out["A1_exact_pvalue"] = {"p": float(p1), "U": float(u)}
out["A2_note"] = {
    "n_clusters": 6,
    "min_attainable_p_with_6_clusters": round(0.5 ** 6, 4),
    "comment": "A2 passed at 6/6 positive, i.e. exactly the floor of the "
               "signed-rank test at n=6. It has no margin: one negative "
               "cluster would have given p=0.109 and failed."}

with (RES / "round3_addenda.json").open("w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
