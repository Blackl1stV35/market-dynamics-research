"""Round 2, Task 3: funding-extremity as a discriminating variable.

Background (VERIFICATION.md #3): the verifier found that the two big MISSED
tops (Sep-Nov-2021, Jul-Oct-2025) had low perp-funding extremity (+22-24%,
+7% ann.) vs +88-113% during detected episodes — suggesting the detector's
misses are genuine regime differences (grinding/distribution tops without
positioning extremity), not power failures. That was two anecdotes. Here it
becomes a pre-specified test on the full symmetric event list of task 2.

Pre-specified design (fixed before computing any number below):

Sample: all PS_half turning points (task 2; superset of the primary PS list)
whose [turn-30d, turn] window lies inside the asset's funding sample.

Features per event:
    F = 365 * mean(daily funding over [turn-30d, turn])   (signed, annualized)
    S = F for peaks, -F for troughs                        ("toward-sign
        extremity": the BH mechanism n2 -> 1 predicts crowded longs at
        parabolic peaks, crowded shorts at capitulation troughs, so S > 0 and
        large iff the positioning mechanism is present)
    E = percentile of the event's trailing-30d mean funding within the
        distribution of rolling 30d means over [turn-395d, turn-31d]
        (>=120d of trailing data required, else null); for troughs the
        percentile is flipped (1 - pct). E is the secular-decline-robust
        version of S (the verifier's 2025 confound).

Detector hit status: task 2 primary rule (wild-cv95 episode day within
+/-30d). Secondary: the round-1 detector (iid cv95) — the verifier's
anecdotes were stated against that detector, and if wild cv95 leaves too few
hits the primary test is reported as underpowered, not silently swapped.

Tests (exact, small-N honest):
    T1  one-sided exact Mann-Whitney: S higher for hits than misses
        (same for E). Pooled BTC+ETH primary; per-asset reported; pooling
        caveat: BTC/ETH events near-coincide in time, so the pooled test
        overstates independent evidence — both are reported.
    T2  AUC of S (and E) for hit status (from the MW U statistic).
    T3  co-classification: would a funding-only rule E >= 0.8 flag exactly
        the events the detector flags? Fisher exact on the 2x2. This is the
        "does funding ADD power" question in falsifiable form: if misses are
        funding-quiet (agreement), funding CONFIRMS the regime reading and
        cannot rescue the misses; if misses are funding-extreme
        (disagreement), the misses were detector power failures and funding
        adds recall the price test lacks.
Descriptive (not a test): the verifier's within-2021 contrast and 2025,
recomputed with E to control the secular decline.

Outputs -> results/round2_funding.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from scipy import stats as sstats

from funding_check import daily_funding

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"

PRE_WIN = 30
TRAIL_LO, TRAIL_HI = 395, 31
TRAIL_MIN = 120
E_THRESHOLD = 0.8


def event_features(f: pd.Series, turn: pd.Timestamp, typ: str):
    w = f.loc[turn - pd.Timedelta(days=PRE_WIN):turn]
    if len(w) < PRE_WIN * 0.8:
        return None
    F = float(w.mean() * 365)
    S = F if typ == "P" else -F
    trail = f.loc[turn - pd.Timedelta(days=TRAIL_LO):
                  turn - pd.Timedelta(days=TRAIL_HI)]
    E = None
    if len(trail) >= TRAIL_MIN:
        roll = trail.rolling(PRE_WIN, min_periods=PRE_WIN).mean().dropna()
        if len(roll) >= 30:
            pct = float((roll < w.mean()).mean())
            E = pct if typ == "P" else 1.0 - pct
    return {"F_ann": round(F, 3), "S": round(S, 3),
            "E": None if E is None else round(E, 3)}


def mw_auc(x_hit, x_miss):
    """One-sided exact MW (hit > miss) + AUC."""
    if len(x_hit) == 0 or len(x_miss) == 0:
        return None, None
    u, p = sstats.mannwhitneyu(x_hit, x_miss, alternative="greater",
                               method="exact")
    return float(p), float(u / (len(x_hit) * len(x_miss)))


def main():
    ev = json.load(open(RES / "round2_events.json"))
    out = {"pre_specified": {
        "pre_window_days": PRE_WIN, "trailing_days": [TRAIL_LO, TRAIL_HI],
        "E_threshold_fisher": E_THRESHOLD,
        "detector_primary": "wild_cv95 +/-30d hit (task 2)",
        "detector_secondary": "iid_cv95 +/-30d hit (round-1 detector)"}}

    rows_all = []
    for asset in ("btc", "eth"):
        f = daily_funding(asset)
        f.index = pd.to_datetime(f.index)
        detail = ev[asset]["PS_half"]["scoring"]["detail_wild_cv95"]
        # secondary hit status: recompute from iid episodes
        sig = json.load(open(RES / "round2_significance.json"))
        iid_eps = sig[asset]["nulls"]["iid"]["episodes_cv95"]
        wild_eps = sig[asset]["nulls"]["wild"]["episodes_cv95"]

        l1 = pd.read_csv(RES / f"round2_null_{asset}.csv",
                         parse_dates=["date"]).set_index("date")

        for r in detail:
            turn = pd.Timestamp(r["date"])
            feat = event_features(f, turn, r["type"])
            if feat is None:
                continue
            lo = turn - pd.Timedelta(days=PRE_WIN)
            hi = turn + pd.Timedelta(days=PRE_WIN)
            win = l1.loc[lo:hi]
            hit_iid = any(pd.Timestamp(e["start"]) <= hi
                          and pd.Timestamp(e["end"]) >= lo for e in iid_eps)
            rows_all.append({
                "asset": asset, "date": r["date"], "type": r["type"],
                "close": r["close"], **feat,
                "hit_wild": r["hit"], "hit_iid": bool(hit_iid),
                "max_bsadf_window": round(float(win["bsadf"].max()), 3),
                "wild_cv95_at_max": round(float(
                    win.loc[win["bsadf"].idxmax(), "wild_cv95"]), 3)
                if len(win) else None,
            })

        # per-episode funding, corrected (wild) episode set, funding era
        ep_rows = []
        for e in wild_eps:
            s, t = pd.Timestamp(e["start"]), pd.Timestamp(e["end"])
            w = f.loc[s:t]
            if len(w) == 0:
                continue
            ep_rows.append({**e, "funding_ann": round(float(w.mean()*365), 3)})
        out[f"{asset}_wild_episodes_funding"] = ep_rows

    out["events"] = rows_all
    df = pd.DataFrame(rows_all)

    tests = {}
    for det in ("hit_wild", "hit_iid"):
        for feat in ("S", "E"):
            sub = df.dropna(subset=[feat])
            for scope, d in (("pooled", sub),
                             ("btc", sub[sub.asset == "btc"]),
                             ("eth", sub[sub.asset == "eth"])):
                x1 = d.loc[d[det], feat].values
                x0 = d.loc[~d[det], feat].values
                p, auc = mw_auc(x1, x0)
                tests[f"{det}_{feat}_{scope}"] = {
                    "n_hit": len(x1), "n_miss": len(x0),
                    "mw_p_one_sided": None if p is None else round(p, 4),
                    "auc": None if auc is None else round(auc, 3),
                    "hit_median": None if len(x1) == 0 else round(
                        float(np.median(x1)), 3),
                    "miss_median": None if len(x0) == 0 else round(
                        float(np.median(x0)), 3)}
        # T3 Fisher: E >= 0.8 vs detector
        sub = df.dropna(subset=["E"])
        a = int(((sub.E >= E_THRESHOLD) & sub[det]).sum())
        b = int(((sub.E >= E_THRESHOLD) & ~sub[det]).sum())
        c = int(((sub.E < E_THRESHOLD) & sub[det]).sum())
        dd = int(((sub.E < E_THRESHOLD) & ~sub[det]).sum())
        _, pf = sstats.fisher_exact([[a, b], [c, dd]], alternative="greater")
        tests[f"{det}_fisher_E{E_THRESHOLD}"] = {
            "table_[[extreme&hit,extreme&miss],[quiet&hit,quiet&miss]]":
                [[a, b], [c, dd]],
            "fisher_p_one_sided": round(float(pf), 4)}
    out["tests"] = tests

    # descriptive: verifier's within-2021 and 2025 contrasts with E
    desc = {}
    for asset in ("btc", "eth"):
        f = daily_funding(asset)
        f.index = pd.to_datetime(f.index)
        for label, lo, hi in (
                ("detected_2021JanFeb", "2021-01-01", "2021-02-25"),
                ("missed_runup_2021SepNov", "2021-09-08", "2021-11-08"),
                ("missed_runup_2025", "2025-07-01", "2025-10-06")):
            w = f.loc[lo:hi]
            trail = f.loc[pd.Timestamp(lo) - pd.Timedelta(days=TRAIL_LO):
                          pd.Timestamp(lo) - pd.Timedelta(days=TRAIL_HI)]
            E = None
            if len(trail) >= TRAIL_MIN:
                roll = trail.rolling(PRE_WIN, min_periods=PRE_WIN).mean().dropna()
                if len(roll) >= 30:
                    E = round(float((roll < w.mean()).mean()), 3)
            desc[f"{asset}_{label}"] = {
                "funding_ann": round(float(w.mean() * 365), 3),
                "E_vs_trailing_year": E}
    out["descriptive_contrasts"] = desc

    with (RES / "round2_funding.json").open("w") as fp:
        json.dump(out, fp, indent=1)
    for r in rows_all:
        print(f"{r['asset']} {r['type']} {r['date']}  F={r['F_ann']:+.2f} "
              f"S={r['S']:+.2f} E={r['E']}  wild_hit={r['hit_wild']} "
              f"iid_hit={r['hit_iid']} maxBSADF={r['max_bsadf_window']}")
    print(json.dumps(tests, indent=1))
    print("wrote", RES / "round2_funding.json")


if __name__ == "__main__":
    main()
