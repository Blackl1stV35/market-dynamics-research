"""
F1-F6: the adaptive, signal-driven filter -- and the combination with the book.

The second institutional principle the task names: a market maker does not trade
a fixed size on a fixed schedule.  It widens, shrinks or skips when a real-time
signal says adverse selection is high.  Here the "toxicity" signal has to be
computable at 00:00 UTC of the trial's own day t, which run_inst_signals.py's S1
shows is NOT true of the quantity the task proposed (the realised frictionless
slack).  So this script sweeps BOTH:

  ORACLE   the realised frictionless slack itself -- reported because it is what
           was asked for and because it is the CEILING on what any signal of it
           could achieve, explicitly labelled as unusable in real time;

  EX ANTE  the neutral-coupling slack distribution at entry (round 4 section
           6.2's own mechanism, evaluated per date), the model-free band width,
           the ex-ante option-strip fee, and DVOL.

Thresholds are swept as QUANTILES of the signal so the sweep is scale-free and
"how many trials get skipped" is the sweep variable itself.  F4 then re-runs the
survivors through a WALK-FORWARD threshold (expanding-window quantile, no
full-sample information) and F5 through a split-sample, because an in-sample
quantile is itself a mild use of the whole sample.

F6 combines filter and book on a CALENDAR aggregation rather than a
k-consecutive-trades one, because skipping trades SHRINKS the book -- a filter
that halves the trade count halves the number of positions in flight, and a
k-trades window would silently hide that.
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np

from p19e_deribit import RES, dump_log, log
from p19i_core import CADENCE_D, H2D, load_btc, loss_stats, max_drawdown, nw_se

VARIANT = sys.argv[1] if len(sys.argv) > 1 else "futlock"
BUNDLE = sys.argv[2] if len(sys.argv) > 2 else "fees_funding"
QGRID = [0, 10, 20, 30, 40, 50, 60, 70]
PER_YEAR = 365.25 / CADENCE_D
OVL = int(np.ceil(H2D / CADENCE_D)) - 1

with open(os.path.join(RES, "inst_signals_btc.json")) as f:
    S = json.load(f)
sig = {r["t"]: r for r in S["records"]}
book, _ = load_btc(VARIANT, BUNDLE)
rows = []
for b in book:
    s = sig.get(b["t"].isoformat())
    if s is None:
        continue
    rows.append((b, s))
log(f"F1  panel: {len(rows)} of {len(book)} trials carry an ex-ante signal "
    f"(variant {VARIANT}, bundle {BUNDLE})")

pnl = np.array([b["pnl"] for b, _ in rows], float)
base = loss_stats(pnl)
log(f"    unfiltered baseline: {base['n']} trials, mean {base['mean_bp']:.1f} bp, "
    f"{base['n_loss']}/{base['n']} losers ({100*base['loss_rate']:.1f}%), "
    f"p5 {base['p5_bp']:.1f}, worst {base['worst_bp']:.1f}")

# --------------------------------------------------------------------------
# the signals.  sign convention: HIGHER = SAFER, so a filter always skips the
# LOW tail.  Signals whose natural direction is the other way are negated here
# and the negation is stated in the label.
# --------------------------------------------------------------------------
SIGNALS = {
    # -------- EX ANTE (S1: bit-identical under a corrupted future) ----------
    "xa_nu_mean":   ("EX ANTE", "neutral-coupling MEAN slack",
                     lambda b, s: s["xa_nu_mean"]),
    "xa_nu_p5":     ("EX ANTE", "neutral-coupling 5th pct of slack",
                     lambda b, s: s["xa_nu_p5"]),
    "xa_nu_p10":    ("EX ANTE", "neutral-coupling 10th pct of slack",
                     lambda b, s: s["xa_nu_p10"]),
    "xa_nu_p25":    ("EX ANTE", "neutral-coupling 25th pct of slack",
                     lambda b, s: s["xa_nu_p25"]),
    "xa_nu_safe29": ("EX ANTE", "-(mass within 29 bp of contact set)",
                     lambda b, s: -s["xa_nu_mass"][4]),
    "xa_margin":    ("EX ANTE", "neutral mean slack - ex-ante strip fee",
                     lambda b, s: s["xa_nu_mean"] - s["xa_fee_opt"]),
    "xa_width":     ("EX ANTE", "model-free band width",
                     lambda b, s: s["xa_width"]),
    "xa_negfee":    ("EX ANTE", "-(ex-ante option-strip fee)",
                     lambda b, s: -s["xa_fee_opt"]),
    "xa_dvol":      ("EX ANTE", "DVOL at entry",
                     lambda b, s: s["dvol"]),
    "xa_negdvol":   ("EX ANTE", "-DVOL at entry",
                     lambda b, s: -s["dvol"]),
    # -------- ORACLE (S1: moves under a corrupted future) -------------------
    "xp_slack":     ("ORACLE", "REALISED frictionless slack (task's proposal)",
                     lambda b, s: b["slack_up"]),
}


def sweep(name, fn, pn, take_mask_only=False):
    v = np.array([fn(b, s) for b, s in rows], float)
    out = []
    for q in QGRID:
        thr = -np.inf if q == 0 else float(np.percentile(v, q))
        m = v >= thr
        st = loss_stats(pn[m])
        st.update(q=q, thr=float(thr), n_skipped=int((~m).sum()),
                  frac_skipped=float((~m).mean()))
        # what the skipped trials actually were, so the filter can be judged
        if (~m).sum():
            sk = loss_stats(pn[~m])
            st["skipped_mean_bp"] = sk["mean_bp"]
            st["skipped_loss_rate"] = sk["loss_rate"]
        else:
            st["skipped_mean_bp"] = float("nan")
            st["skipped_loss_rate"] = float("nan")
        out.append(st)
    return v, out


log("")
log("F2  THE THRESHOLD SWEEP.  'skip q%' means: skip the trials whose signal is")
log("    in the bottom q% of that signal's own distribution.  Every column is")
log("    computed AMONG THE TRIALS ACTUALLY TAKEN.  q = 0 is the baseline and")
log("    is repeated in every block so each block is self-contained.")

sweeps = {}
for key, (kind, label, fn) in SIGNALS.items():
    v, out = sweep(key, fn, pnl)
    sweeps[key] = dict(kind=kind, label=label, rows=out,
                       values=[float(x) for x in v])
    log("")
    log(f"    [{kind}] {key} -- {label}")
    log(f"    {'skip%':>6} {'taken':>6} {'losers':>8} {'loss rate':>10} "
        f"{'mean bp':>9} {'p5 bp':>8} {'worst bp':>9} {'total bp':>10} "
        f"{'skipped mean':>13}")
    for r in out:
        sm = "" if r["n_skipped"] == 0 else f"{r['skipped_mean_bp']:13.1f}"
        log(f"    {r['q']:6d} {r['n']:6d} {r['n_loss']:8d} "
            f"{100*r['loss_rate']:9.1f}% {r['mean_bp']:9.1f} {r['p5_bp']:8.1f} "
            f"{r['worst_bp']:9.1f} {r['total_bp']:10.1f} {sm}")

# --------------------------------------------------------------------------
# F3  is any ex-ante signal actually informative?  rank correlation + the
#     honest null (a random filter that skips the same number of trials)
# --------------------------------------------------------------------------
from scipy.stats import spearmanr

rng = np.random.default_rng(20260824)
log("")
log("F3  is the signal informative at all?  Spearman rank correlation with the")
log("    realised trial P&L, and the loss rate of a RANDOM filter skipping the")
log("    same count (2000 draws, 2.5-97.5 pct).  A signal whose filtered loss")
log("    rate sits inside the random band has done nothing.")
log("")
log(f"    {'signal':14} {'kind':8} {'rho':>7} {'p':>9} | "
    f"{'skip30 loss':>12} {'random band':>18} | {'skip50 loss':>12} "
    f"{'random band':>18}")
f3 = []
for key, (kind, label, fn) in SIGNALS.items():
    v = np.array(sweeps[key]["values"], float)
    rho, pv = spearmanr(v, pnl)
    row = dict(signal=key, kind=kind, rho=float(rho), p=float(pv))
    txt = ""
    for q in (30, 50):
        r = [x for x in sweeps[key]["rows"] if x["q"] == q][0]
        ntake = r["n"]
        draws = np.array([float((pnl[rng.choice(pnl.size, ntake, replace=False)]
                                 < 0).mean()) for _ in range(2000)])
        lo, hi = np.percentile(draws, [2.5, 97.5])
        row[f"skip{q}_loss"] = r["loss_rate"]
        row[f"skip{q}_rand_lo"] = float(lo)
        row[f"skip{q}_rand_hi"] = float(hi)
        row[f"skip{q}_beats_random"] = bool(r["loss_rate"] < lo)
        txt += (f"{100*r['loss_rate']:11.1f}% "
                f"[{100*lo:6.1f}%,{100*hi:6.1f}%] | ")
    f3.append(row)
    log(f"    {key:14} {kind:8} {rho:7.3f} {pv:9.4f} | {txt}")

# --------------------------------------------------------------------------
# F4  walk-forward threshold -- no full-sample quantile anywhere
# --------------------------------------------------------------------------
BURN = 52
log("")
log(f"F4  WALK-FORWARD threshold: at each trial the cut is the q-th percentile of")
log(f"    the signal values seen STRICTLY BEFORE it, after a {BURN}-trial burn-in")
log(f"    (the burn-in trials are all taken).  This removes F2's use of the")
log(f"    full-sample quantile, which is itself a mild look-ahead.")
log("")
log(f"    {'signal':14} {'q':>4} {'taken':>6} {'losers':>7} {'loss rate':>10} "
    f"{'mean bp':>9} {'worst bp':>9} | {'F2 in-sample loss':>18}")
f4 = []
for key in SIGNALS:
    v = np.array(sweeps[key]["values"], float)
    for q in (30, 50):
        m = np.ones(v.size, bool)
        for i in range(BURN, v.size):
            m[i] = v[i] >= np.percentile(v[:i], q)
        st = loss_stats(pnl[m])
        ins = [x for x in sweeps[key]["rows"] if x["q"] == q][0]["loss_rate"]
        st.update(signal=key, q=q, kind=SIGNALS[key][0],
                  insample_loss_rate=ins, burn=BURN)
        f4.append(st)
        log(f"    {key:14} {q:4d} {st['n']:6d} {st['n_loss']:7d} "
            f"{100*st['loss_rate']:9.1f}% {st['mean_bp']:9.1f} "
            f"{st['worst_bp']:9.1f} | {100*ins:17.1f}%")

# --------------------------------------------------------------------------
# F5  split sample -- calibrate on the first half, judge on the second
# --------------------------------------------------------------------------
half = len(rows) // 2
log("")
log(f"F5  SPLIT SAMPLE: threshold fixed on trials 0..{half-1} "
    f"({rows[0][0]['t']} .. {rows[half-1][0]['t']}), applied unchanged to "
    f"{half}..{len(rows)-1} ({rows[half][0]['t']} .. {rows[-1][0]['t']}).")
log("")
log(f"    {'signal':14} {'q':>4} | {'IS taken':>9} {'IS loss':>8} | "
    f"{'OOS taken':>10} {'OOS loss':>9} {'OOS mean bp':>12} {'OOS worst':>10}")
f5 = []
for key in SIGNALS:
    v = np.array(sweeps[key]["values"], float)
    for q in (30, 50):
        thr = float(np.percentile(v[:half], q))
        mi = v[:half] >= thr
        mo = v[half:] >= thr
        si, so = loss_stats(pnl[:half][mi]), loss_stats(pnl[half:][mo])
        f5.append(dict(signal=key, q=q, kind=SIGNALS[key][0], thr=thr,
                       IS=si, OOS=so,
                       OOS_base=loss_stats(pnl[half:])))
        log(f"    {key:14} {q:4d} | {si['n']:9d} {100*si['loss_rate']:7.1f}% | "
            f"{so['n']:10d} {100*so['loss_rate']:8.1f}% {so['mean_bp']:12.1f} "
            f"{so['worst_bp']:10.1f}")
ob = loss_stats(pnl[half:])
log(f"    {'(OOS baseline)':14} {'--':>4} | {'':9} {'':8} | "
    f"{ob['n']:10d} {100*ob['loss_rate']:8.1f}% {ob['mean_bp']:12.1f} "
    f"{ob['worst_bp']:10.1f}")

# --------------------------------------------------------------------------
# F6  FILTER + BOOK, on a CALENDAR aggregation
# --------------------------------------------------------------------------
def calendar_agg(mask, months):
    """settled P&L summed into disjoint `months`-month calendar buckets."""
    buck = defaultdict(float)
    for (b, _), m in zip(rows, mask):
        if not m:
            continue
        e = b["E"]
        key = (e.year, (e.month - 1) // months)
        buck[key] += b["pnl"]
    ks = sorted(buck)
    return np.array([buck[k] for k in ks], float), ks


log("")
log("F6  FILTER + BOOK.  Aggregation is by DISJOINT CALENDAR buckets, not by k")
log("    consecutive trades, because a filter that skips trades shrinks the book")
log("    and a k-trades window would hide that.  A skipped bucket (no trade")
log("    settled in it) is counted as a flat, not-losing period.")
log("")
log(f"    {'signal':14} {'q':>4} {'taken':>6} {'trial loss':>11} | "
    f"{'months':>7} {'buckets':>8} {'P(loss)':>9} {'mean bp':>9} {'worst bp':>10} "
    f"{'maxDD bp':>10} {'Sharpe':>8}")
f6 = []
combos = [("none", 0)] + [(k, q) for k in
                          ["xa_nu_mean", "xa_nu_p25", "xa_margin", "xa_width",
                           "xa_negdvol", "xp_slack"] for q in (30, 50)]
for key, q in combos:
    if key == "none":
        m = np.ones(len(rows), bool)
    else:
        v = np.array(sweeps[key]["values"], float)
        m = v >= float(np.percentile(v, q))
    st = loss_stats(pnl[m])
    for months in (1, 3, 12):
        agg, ks = calendar_agg(m, months)
        dd, _ = max_drawdown(np.cumsum(agg))
        sh = (float(agg.mean() / agg.std(ddof=1) * np.sqrt(12.0 / months))
              if agg.size > 2 and agg.std(ddof=1) > 0 else float("nan"))
        row = dict(signal=key, q=q, months=months, n_taken=st["n"],
                   trial_loss_rate=st["loss_rate"], n_buckets=int(agg.size),
                   p_loss=float((agg < 0).mean()),
                   mean_bp=1e4 * float(agg.mean()),
                   worst_bp=1e4 * float(agg.min()),
                   maxdd_bp=1e4 * dd, sharpe=sh,
                   total_bp=1e4 * float(agg.sum()))
        f6.append(row)
        log(f"    {key:14} {q:4d} {st['n']:6d} {100*st['loss_rate']:10.1f}% | "
            f"{months:7d} {agg.size:8d} {100*row['p_loss']:8.1f}% "
            f"{row['mean_bp']:9.1f} {row['worst_bp']:10.1f} "
            f"{row['maxdd_bp']:10.1f} {sh:8.2f}")

out = dict(variant=VARIANT, bundle=BUNDLE, n=len(rows), qgrid=QGRID,
           baseline=base, signals={k: dict(kind=v[0], label=v[1])
                                   for k, v in SIGNALS.items()},
           sweeps={k: dict(kind=v["kind"], label=v["label"], rows=v["rows"])
                   for k, v in sweeps.items()},
           signal_values={k: v["values"] for k, v in sweeps.items()},
           trial_dates=[b["t"].isoformat() for b, _ in rows],
           trial_pnl_bp=[1e4 * float(x) for x in pnl],
           informativeness=f3, walk_forward=f4, split_sample=f5,
           combined_calendar=f6)
with open(os.path.join(RES, f"inst_filter_{VARIANT}_{BUNDLE}.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
log("")
log(f"    -> results_crypto/inst_filter_{VARIANT}_{BUNDLE}.json")
dump_log(f"inst_filter_{VARIANT}_{BUNDLE}_log.txt")
