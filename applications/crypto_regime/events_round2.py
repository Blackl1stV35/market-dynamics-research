"""Round 2, Task 2: pre-registered SYMMETRIC event list + honest scoring.

Problem being fixed (VERIFICATION.md #1): round 1's event table mapped
detections to narratives (post-hoc), cited 2 crash-side hits without
disclosing 3 crash-side misses, and headlined a mechanical peak-date
coincidence. Fix: date the cycle turning points with an INDEPENDENT,
citable, fully algorithmic rule — no reference to any detector output —
then score the detector against every event, both sides, reporting all
misses.

Dating rule: Bry-Boschan turning-point algorithm with the Pagan & Sossounov
(2003, J. Applied Econometrics 18(1), 23-46) equity-market parameters,
translated from months to calendar days (crypto trades 7 days/week):

    PRIMARY ("PS"):    local-extremum window +/-8 months (243d);
                       alternation (keep higher peak / lower trough);
                       minimum full cycle 16 months (487d) peak-to-peak and
                       trough-to-trough; minimum phase 4 months (122d) unless
                       the phase contains a >=20% log-price move within any
                       30-day span (PS's "20% in a single month" exception).
    VARIANT ("PS-half"): all four calendar parameters halved (window 121d,
                       cycle 243d, phase 61d, end-implied censoring halved),
                       20% override unchanged. Motivation: crypto cycles run
                       faster than the postwar equity cycles PS calibrated
                       on; halving is the obvious single-knob translation and
                       is declared here BEFORE scoring, not tuned on results.
                       PS-half is also what gives the funding test (task 3)
                       a usable event count.

The window requirement (full +/-W data) subsumes PS's 6-month endpoint
censoring. Ties: first date. All parameters fixed above; nothing below
depends on detector output.

Scoring rule (pre-specified):
    HIT  = >=1 day of a qualifying episode (>=5 consecutive days with
           BSADF > pointwise WILD-bootstrap cv95 — the round-2 primary null)
           inside [turn-30d, turn+30d].
    Sensitivities reported: +/-60d window; wild cv99; round-1 IID cv95.
    Sign congruence reported per hit (log-price change over the episode:
    positive expected for peaks, negative for troughs) but NOT required for
    the primary hit count.
    False alarms: wild-cv95 episodes not within 30d of ANY turning point
    (union of both scales).

Outputs -> results/round2_events.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

from estimate import load_close

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"

LOG20 = np.log(1.2)

PARAMS = {
    "PS": {"window": 243, "min_cycle": 487, "min_phase": 122, "move_span": 30},
    "PS_half": {"window": 121, "min_cycle": 243, "min_phase": 61,
                "move_span": 30},
}
HIT_WINDOW = 30
HIT_WINDOW_SENS = 60


def local_extrema(p: np.ndarray, w: int):
    """Candidate peaks/troughs: strict window max/min with full +/-w data."""
    T = len(p)
    peaks, troughs = [], []
    for t in range(w, T - w):
        seg = p[t - w:t + w + 1]
        if p[t] >= seg.max() and np.argmax(seg) == w:
            peaks.append(t)
        if p[t] <= seg.min() and np.argmin(seg) == w:
            troughs.append(t)
    return peaks, troughs


def alternate(turns, p):
    """Collapse consecutive same-type turns: keep higher peak/lower trough."""
    out = []
    for t, typ in turns:
        if out and out[-1][1] == typ:
            if typ == "P":
                if p[t] > p[out[-1][0]]:
                    out[-1] = (t, typ)
            else:
                if p[t] < p[out[-1][0]]:
                    out[-1] = (t, typ)
        else:
            out.append((t, typ))
    return out


def phase_has_20pct_move(p: np.ndarray, a: int, b: int, span: int) -> bool:
    for u in range(a, b):
        hi = p[u:min(u + span + 1, b + 1)].max()
        lo = p[u:min(u + span + 1, b + 1)].min()
        if hi - p[u] >= LOG20 or p[u] - lo >= LOG20:
            return True
    return False


def bry_boschan(p: np.ndarray, window: int, min_cycle: int, min_phase: int,
                move_span: int):
    peaks, troughs = local_extrema(p, window)
    turns = sorted([(t, "P") for t in peaks] + [(t, "T") for t in troughs])
    turns = alternate(turns, p)

    changed = True
    while changed:
        changed = False
        # minimum full cycle (same-type to same-type)
        for i in range(len(turns) - 2):
            (t1, y1), (t2, y2) = turns[i], turns[i + 2]
            if y1 == y2 and t2 - t1 < min_cycle:
                # delete less-extreme member of the same-type pair
                if y1 == "P":
                    drop = i if p[t1] < p[t2] else i + 2
                else:
                    drop = i if p[t1] > p[t2] else i + 2
                del turns[drop]
                turns = alternate(turns, p)
                changed = True
                break
        if changed:
            continue
        # minimum phase, with the 20%-move override
        for i in range(len(turns) - 1):
            (t1, _), (t2, _) = turns[i], turns[i + 1]
            if t2 - t1 < min_phase and not phase_has_20pct_move(
                    p, t1, t2, move_span):
                del turns[i + 1]
                turns = alternate(turns, p)
                changed = True
                break
    return turns


def score_events(events, episodes, dates_index, close, hit_window):
    """episodes: list of dicts with start/end (str). Returns per-event rows."""
    rows = []
    for ev in events:
        d = pd.Timestamp(ev["date"])
        lo, hi = d - pd.Timedelta(days=hit_window), d + pd.Timedelta(days=hit_window)
        hits = []
        for e in episodes:
            s, t = pd.Timestamp(e["start"]), pd.Timestamp(e["end"])
            if s <= hi and t >= lo:
                i0 = dates_index.get_indexer([s])[0]
                i1 = dates_index.get_indexer([t])[0]
                dlog = float(np.log(close[i1]) - np.log(close[i0]))
                hits.append({"start": e["start"], "end": e["end"],
                             "episode_log_move": round(dlog, 3),
                             "sign_congruent": bool(
                                 (dlog > 0) == (ev["type"] == "P"))})
        rows.append({**ev, "hit": bool(hits), "matching_episodes": hits})
    return rows


def main():
    out = {"pre_specified": {
        "dating": PARAMS,
        "hit_rule": f"episode day (>=5 consecutive days above pointwise wild "
                    f"cv95) within +/-{HIT_WINDOW}d of turn; sensitivities: "
                    f"+/-{HIT_WINDOW_SENS}d, wild cv99, iid cv95",
    }}
    sig = json.load(open(RES / "round2_significance.json")) \
        if (RES / "round2_significance.json").exists() else None

    for asset in ("btc", "eth"):
        close = load_close(asset)
        p = np.log(close.values)
        dates = close.index
        asset_out = {}
        all_turn_dates = []

        for scale, prm in PARAMS.items():
            turns = bry_boschan(p, prm["window"], prm["min_cycle"],
                                prm["min_phase"], prm["move_span"])
            events = [{"date": str(dates[t].date()), "type": typ,
                       "close": round(float(close.values[t]), 2)}
                      for t, typ in turns]
            asset_out[scale] = {"events": events}
            all_turn_dates += [pd.Timestamp(e["date"]) for e in events]
            print(f"[{asset}][{scale}] {len(events)} turning points:")
            for e in events:
                print(f"    {e['type']} {e['date']}  {e['close']}")

        if sig is not None:
            nulls = sig[asset]["nulls"]
            ep_sets = {
                "wild_cv95": nulls["wild"]["episodes_cv95"],
                "wild_cv99": nulls["wild"]["episodes_cv99"],
                "iid_cv95": nulls["iid"]["episodes_cv95"],
            }
            for scale in PARAMS:
                events = asset_out[scale]["events"]
                scored = {}
                for null_name, eps in ep_sets.items():
                    for hw, tag in ((HIT_WINDOW, ""),
                                    (HIT_WINDOW_SENS, "_w60")):
                        key = f"{null_name}{tag}"
                        rows = score_events(events, eps, dates, close.values,
                                            hw)
                        n_hit = sum(r["hit"] for r in rows)
                        scored[key] = {
                            "hits": n_hit, "total": len(rows),
                            "peaks": f"{sum(r['hit'] for r in rows if r['type']=='P')}"
                                     f"/{sum(1 for r in rows if r['type']=='P')}",
                            "troughs": f"{sum(r['hit'] for r in rows if r['type']=='T')}"
                                       f"/{sum(1 for r in rows if r['type']=='T')}",
                        }
                        if key == "wild_cv95":
                            scored["detail_wild_cv95"] = rows
                asset_out[scale]["scoring"] = scored

            # luck baseline: share of arbitrary dates whose +/-30d window
            # contains a wild-cv95 episode day (what the hit rate must beat)
            ind = pd.Series(False, index=dates)
            for e in ep_sets["wild_cv95"]:
                ind.loc[e["start"]:e["end"]] = True
            pad = np.convolve(ind.values.astype(int),
                              np.ones(2 * HIT_WINDOW + 1, int), "same")
            asset_out["luck_baseline_wild_cv95"] = round(
                float((pad > 0).mean()), 3)

            # false alarms: wild cv95 episodes not near ANY turn (both scales)
            fa = []
            for e in ep_sets["wild_cv95"]:
                s, t = pd.Timestamp(e["start"]), pd.Timestamp(e["end"])
                near = any(s - pd.Timedelta(days=HIT_WINDOW) <= d
                           <= t + pd.Timedelta(days=HIT_WINDOW)
                           for d in all_turn_dates)
                if not near:
                    fa.append(e)
            asset_out["false_alarms_wild_cv95"] = fa

        out[asset] = asset_out

    with (RES / "round2_events.json").open("w") as f:
        json.dump(out, f, indent=1)
    print("wrote", RES / "round2_events.json")


if __name__ == "__main__":
    main()
