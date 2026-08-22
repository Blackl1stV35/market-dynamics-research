"""
Round 2 driver, step 5-6: WHAT the width actually scales with.

The four calendars differ in three things at once -- number of legs, gap size,
and (because the cap is a fixed +-5% while the per-leg standard deviation shrinks
with the gap) the position of the cap relative to each leg's own volatility.
Round 1's 8.3 already showed the last of those matters enormously: absolute width
peaks when the cap sits near 1.5 leg standard deviations and collapses on either
side.  So the literal +-5% comparison of run_weekly_bound.py cannot, on its own,
attribute anything.

S1  per-leg width attribution on every calendar: width against gap length and
    against cap/sigma, leg by leg
S2  the VOL-MATCHED cliquet: cap_i = c * sigma_i per leg, with the same c on
    every calendar, so the payoff's local geometry is identical and only the
    calendar differs.  Widths are reported normalised by sum_i cap_i, the
    payoff's own maximum range, which is the only scale-free comparison
    available once the cap is calendar-dependent.
S3  the resulting scaling law, fitted
"""

import json
import os
import time

import numpy as np

from p19b_chain import chain_bound
from p19b_inspect import RES
from p19c_bench import bs_cliquet, cliquet_leg_vec
from p19c_calendars import CALENDARS, describe, gaps
from p19c_repair import repair_calendar
from p19c_slices import forwards, leg_vols, load_slices_for, marginals_for

N = int(os.environ.get("P19C_N", "128"))
CAP, FLOOR = 0.05, -0.05
CS = [0.75, 1.0, 1.5]
OUT, LOG = {}, []


def log(m=""):
    print(m, flush=True)
    LOG.append(str(m))


def prep(name, n):
    slices = load_slices_for(CALENDARS[name], verbose=False)
    grid, qs = marginals_for(slices, n)
    qs, _ = repair_calendar(grid, qs)
    return slices, grid, qs, forwards(slices)


def band(grid, qs, F, caps, floors):
    leg = cliquet_leg_vec(F, caps, floors)
    hi = chain_bound([grid] * len(qs), qs, leg, maximise=True)
    lo = chain_bound([grid] * len(qs), qs, leg, maximise=False)
    return hi, lo


def main():
    t0 = time.time()
    log("=" * 118)
    log(f"S1  PER-LEG WIDTH ATTRIBUTION, +-5% CLIQUET (n = {N})")
    log("=" * 118)
    s1 = {}
    for name in ["M4", "M7", "W12", "W23"]:
        slices, grid, qs, F = prep(name, N)
        lv = leg_vols(slices)
        g = gaps(CALENDARS[name])
        hi, lo = band(grid, qs, F, np.full(len(qs), CAP), np.full(len(qs), FLOOR))
        ws = [h["value"] - l["value"] for h, l in zip(hi["legs"], lo["legs"])]
        tot = sum(ws)
        rows = [dict(leg=i + 1, dte=slices[i]["dte"], gap=g[i],
                     sigma=float(lv["sigma_leg"][i]),
                     cap_over_sigma=float(CAP / lv["sigma_leg"][i]),
                     width=ws[i], share=ws[i] / tot,
                     width_per_gap_day=ws[i] / g[i])
                for i in range(len(qs))]
        s1[name] = dict(total_width=tot, legs=rows)
        log(f"  {name}  total width {tot:.6f}")
        log(f"    {'leg':>4}{'dte':>6}{'gap':>6}{'sigma%':>9}{'cap/sig':>9}"
            f"{'width':>12}{'share':>9}{'w/gapday':>11}")
        for r in rows:
            log(f"    {r['leg']:>4}{r['dte']:>6}{r['gap']:>6}{100*r['sigma']:>8.2f}%"
                f"{r['cap_over_sigma']:>9.2f}{r['width']:>12.6f}{100*r['share']:>8.1f}%"
                f"{r['width_per_gap_day']:>11.2e}")
    OUT["S1_attribution"] = s1

    # ------------------------------------------------------------------ S2
    log()
    log("=" * 118)
    log(f"S2  VOL-MATCHED CLIQUET: cap_i = c * sigma_i, floor_i = -cap_i (n = {N})")
    log("=" * 118)
    log("  Identical local payoff geometry on every calendar; only the calendar differs.")
    s2 = {}
    for c in CS:
        log()
        log(f"  c = {c:.2f}  (cap sits at {c:.2f} leg standard deviations on every leg)")
        log(f"    {'cal':<6}{'legs':>6}{'sum cap':>10}{'inf':>12}{'sup':>12}{'width':>12}"
            f"{'w/sum cap':>12}{'BS':>11}{'w/BS':>9}")
        for name in ["M4", "M7", "W12", "W23"]:
            slices, grid, qs, F = prep(name, N)
            lv = leg_vols(slices)
            caps = c * lv["sigma_leg"]
            hi, lo = band(grid, qs, F, caps, -caps)
            if not (hi["ok"] and lo["ok"]):
                log(f"    {name:<6}  FAILED")
                continue
            bs, se, _ = bs_cliquet(slices, F, caps, -caps)
            w = hi["value"] - lo["value"]
            sc = float(caps.sum())
            s2.setdefault(f"c={c}", {})[name] = dict(
                n_legs=len(qs), sum_cap=sc, inf=lo["value"], sup=hi["value"], width=w,
                width_over_sum_cap=w / sc, bs=bs, bs_se=se, width_over_bs=w / bs,
                caps=[float(v) for v in caps])
            log(f"    {name:<6}{len(qs):>6}{sc:>10.4f}{lo['value']:>12.6f}"
                f"{hi['value']:>12.6f}{w:>12.6f}{w/sc:>12.4f}{bs:>11.6f}{w/bs:>9.2f}x")
    OUT["S2_vol_matched"] = s2

    # ------------------------------------------------------------------ S3
    log()
    log("=" * 118)
    log("S3  THE SCALING LAW")
    log("=" * 118)
    fits = {}
    for label, data, key in [("+-5% cliquet", {k: v["total_width"] for k, v in s1.items()},
                              None)] + \
                            [(f"vol-matched c={c}",
                              {k: v["width"] for k, v in s2[f"c={c}"].items()}, c)
                             for c in CS]:
        names = ["M4", "M7", "W12", "W23"]
        Ns = np.array([describe(CALENDARS[k])["n_legs"] for k in names], dtype=float)
        Ws = np.array([data[k] for k in names])
        # width ~ A * N^b   (horizon is held fixed, so gap = 209/N up to rounding)
        A = np.column_stack([np.ones(len(Ns)), np.log(Ns)])
        coef, *_ = np.linalg.lstsq(A, np.log(Ws), rcond=None)
        pred = np.exp(A @ coef)
        fits[label] = dict(names=names, n_legs=Ns.tolist(), width=Ws.tolist(),
                           exponent=float(coef[1]), amplitude=float(np.exp(coef[0])),
                           rel_resid=[float(p / w - 1) for p, w in zip(pred, Ws)])
        log(f"  {label:<22} width ~ {np.exp(coef[0]):.5f} * (n_legs)^{coef[1]:+.3f}   "
            f"max rel. fit error {max(abs(p/w-1) for p, w in zip(pred, Ws)):.1%}")
        log(f"      widths {[round(float(w), 6) for w in Ws]} at n_legs {[int(v) for v in Ns]}")
    OUT["S3_scaling"] = fits

    OUT["wall_seconds"] = round(time.time() - t0, 1)
    log("")
    log(f"total wall {OUT['wall_seconds']} s")
    with open(os.path.join(RES, f"weekly_scaling_n{N}.json"), "w") as f:
        json.dump(OUT, f, indent=1, default=float)
    with open(os.path.join(RES, f"weekly_scaling_n{N}_log.txt"), "w") as f:
        f.write(chr(10).join(LOG) + chr(10))


if __name__ == "__main__":
    main()
