#!/usr/bin/env python3
"""How reliable is the ETH+BTC executable headline?  (crypto candidate B, $500)

    crypto_500_reliability.png
        (a) executable return by calendar year with the number of days in each year and the Sharpe ratio of that year, plus the
            trailing 365-day and 180-day returns; part-year bars are hatched
        (b) end equity by modelling convention (dot plot, $500 start line)
        (c) share of 365-day bootstrap paths ending below $500 as a function of how many standard errors the true mean is below
            the in-sample mean (0, 1, 2, 3, 4 and demeaned)
        (d) minimum pre-rotation margin coverage by convention with the zero line (negative = margin exhausted between top-ups)

Every number drawn is read from D:/xauusd_system/research/deploy500/out/fig_inputs_v2.json, built by build_fig_inputs_v2.py from
paper_trading/deploy500/verify/verify_summary.json (and the compute-stage crypto_500_results.json).  Nothing is typed in except labels.

Output: out/crypto_500_reliability.png here, and a copy in D:/xauusd_system/research/deploy500/out/.
Run:    python make_figure_crypto_reliability.py      (one process, a few seconds, < 250 MB RAM)
"""
from __future__ import annotations

import json
import re
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import make_figure_crypto as mc
from make_figure_crypto import (COPY_TO, CRIT, DPI, GRID, INK, INK2, MIN_FS, MUTED, OUT, SURFACE, V, V1, V2, hair_axes, setup_style, usd)

INPUTS = mc.INPUTS
DAYS_PER_YEAR = None   # days per year of the annual rates, read from the inputs' rule parameters in main()


def sgn_pct(x: float, dec: int = 1) -> str:
    return ("+" if x >= 0 else "\u2212") + f"{abs(x):.{dec}f}%"


def share_txt(p_pct: float) -> str:
    """Bootstrap shares depend on the random seed, so they are not printed to two decimals."""
    if p_pct < 0.1:
        return "<0.1%"
    if p_pct < 10:
        return f"{p_pct:.1f}%"
    return f"{p_pct:.0f}%"


# ------------------------------------------------------------------------------------------ (a)
def panel_years(ax, IC) -> None:
    py = IC["per_year"]
    tr = IC["trailing"]
    win = IC["window"]
    items = []
    for y, d in py.items():
        days = V(d["days"])
        lab = f"{y}" + (" to date" if y == max(py) else "")
        items.append(dict(x=len(items), lab=f"{lab}\n{days} days\nSharpe {V(d['sharpe']):.1f}", v=V(d["ret_pct"]), ann=V(d["ann_equiv_pct"]),
                          col=V1, partial=bool(V(d["is_part_year"]))))
    gap = 0.7
    for key in ("last_365d_pct", "last_180d_pct"):   # trailing windows; the length in days is the number in the key
        n_days = int(re.search(r"last_(\d+)d", key).group(1))
        items.append(dict(x=len(items) + gap, lab=f"last {n_days}\ndays", v=V(tr[key]), ann=None, col=V2, partial=n_days < DAYS_PER_YEAR))
    head = V(IC["headline_ann_ret"]) * 100
    top = max([it["v"] for it in items] + [it["ann"] for it in items if it["ann"] is not None] + [head]) * 1.5
    bw = 0.62
    for it in items:
        hatched = it["partial"] and it["col"] == V1
        ax.bar(it["x"], it["v"], width=bw, color=it["col"], zorder=3, hatch="////" if hatched else None,
               edgecolor="white" if hatched else SURFACE, lw=0)
        if hatched:
            ax.text(it["x"], it["v"] / 2, sgn_pct(it["v"]), ha="center", va="center", fontsize=MIN_FS + 0.4, fontweight="bold", color=INK,
                    bbox=dict(fc=SURFACE, ec="none", pad=1.0), zorder=7)
        else:
            ax.text(it["x"], it["v"] + 0.012 * top, sgn_pct(it["v"]), ha="center", va="bottom", fontsize=MIN_FS + 0.4, fontweight="bold", color=INK)
        if it["ann"] is not None and it["partial"]:
            # annualised equivalent of a part-year period: a hollow diamond above the bar, joined to it by a dotted line
            ax.plot([it["x"], it["x"]], [it["v"], it["ann"]], color=INK2, lw=0.8, ls=(0, (1.5, 1.5)), zorder=2)
            ax.plot([it["x"]], [it["ann"]], "D", ms=7, mfc=SURFACE, mec=INK, mew=1.4, zorder=6)
            ax.text(it["x"], it["ann"] + 0.03 * top, f"{it['ann']:.1f}%/yr\nann. equiv.", ha="center", va="bottom", fontsize=MIN_FS, color=INK,
                    linespacing=1.15)
        if not it["partial"]:
            # headline rate: drawn only over the 12-month bars, where it is comparable
            ax.plot([it["x"] - bw / 2 - 0.05, it["x"] + bw / 2 + 0.05], [head, head], color=INK, lw=1.3, ls=(0, (4, 2)), zorder=5)
    r = V(IC["rolling_365d_return_pct"])
    ax.text(0.015, 0.975, f"rolling 365-day return over the window: min {sgn_pct(r['min'])}, median {sgn_pct(r['median'])}, max {sgn_pct(r['max'])}\n"
                          f"({r['n_windows']} overlapping windows)", transform=ax.transAxes, ha="left", va="top", fontsize=MIN_FS, color=INK2, linespacing=1.4,
            bbox=dict(fc=SURFACE, ec="none", pad=1.5), zorder=8)
    ax.set_xticks([it["x"] for it in items])
    ax.set_xticklabels([it["lab"] for it in items], fontsize=MIN_FS, linespacing=1.2)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, top)
    ax.set_xlim(-0.6, items[-1]["x"] + 0.6)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.set_ylabel("return over the period,\n% of the period's opening equity (bars);\nannualised equivalent, %/yr (diamonds, dashed line)", fontsize=8.0)
    hair_axes(ax)
    ax.legend(handles=[Patch(facecolor=V1, label="full calendar year"),
                       Patch(facecolor=V1, hatch="////", edgecolor="white", lw=0, label="part-year period"),
                       Patch(facecolor=V2, label=f"trailing window ending {V(win['last'])}"),
                       Line2D([0], [0], marker="D", color="none", mfc=SURFACE, mec=INK, mew=1.4, ms=7, label="annualised equivalent of a part-year period"),
                       Line2D([0], [0], color=INK, lw=1.3, ls=(0, (4, 2)), label=f"headline {head:.1f}% a year (compounded, whole window)")],
              loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, fontsize=MIN_FS, handletextpad=0.5, columnspacing=1.4)


# ------------------------------------------------------------------------------------------ (b), (d) by convention
def panel_conventions(ax_b, ax_d, IC) -> None:
    rows = IC["conventions_eth_btc"]
    n = len(rows)
    ys = {r["id"]: n - 1 - i for i, r in enumerate(rows)}
    start = V(IC["capital_usd"])
    head = V(IC["headline_end_equity"])
    rng = V(IC["convention_end_equity_range"])
    xspan = rng["max"] - start
    # ---- (b) end equity: labels sit on the side of the dot that faces away from the headline line, so no label crosses it
    ax_b.axvline(start, color=INK2, lw=0.9, zorder=1)
    ax_b.axvline(head, color=V1, lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax_b.axvspan(rng["min"], rng["max"], color=V1, alpha=0.07, lw=0, zorder=0)
    for r in rows:
        y = ys[r["id"]]
        v = V(r["end_equity"])
        if r["id"] == "headline":
            ax_b.plot([v], [y], "D", ms=8, color=V1, mec=INK, mew=1.3, zorder=5)
        else:
            ax_b.plot([v], [y], "o", ms=7.5, color=V1, mec=SURFACE, mew=1.0, zorder=4)
        left = v < head - 1e-9
        ax_b.annotate(usd(v, 2), xy=(v, y), xytext=(-9 if left else 9, 0), textcoords="offset points", ha="right" if left else "left", va="center",
                      fontsize=MIN_FS, color=INK, fontweight="bold" if r["id"] == "headline" else "normal", zorder=7,
                      bbox=dict(fc=SURFACE, ec="none", pad=0.8, alpha=0.92))
        ax_b.text(-0.045, y, r["label"], transform=ax_b.get_yaxis_transform(), ha="right", va="center", fontsize=MIN_FS, color=INK,
                  fontweight="bold" if r["id"] == "headline" else "normal")
    ax_b.set_ylim(-1.15, n - 0.3)
    ax_b.set_yticks([])
    ax_b.set_xlim(start - 0.05 * xspan, rng["max"] + 0.26 * xspan)
    ax_b.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: usd(v)))
    ax_b.set_xlabel(f"end equity from {usd(start)}, USD")
    hair_axes(ax_b, ygrid=False, xgrid=True)
    ax_b.spines["left"].set_visible(False)
    ax_b.text(start + 0.01 * xspan, -1.10, f"{usd(start)} start", ha="left", va="bottom", fontsize=MIN_FS, color=INK2)
    # ---- (d) minimum pre-rotation coverage
    lo_x = min(V(r["min_coverage"]) for r in rows)
    hi_x = max(V(r["min_coverage"]) for r in rows)
    span_d = hi_x - min(lo_x, 0.0)
    ax_d.axvspan(min(lo_x, 0.0) - 0.15 * span_d, 0.0, color=CRIT, alpha=0.07, lw=0, zorder=0)
    ax_d.axvline(0.0, color=INK, lw=1.1, zorder=2)
    for r in rows:
        y = ys[r["id"]]
        v = V(r["min_coverage"])
        neg = v < 0
        if neg:
            ax_d.plot([v], [y], "o", ms=7.5, mfc=SURFACE, mec=CRIT, mew=1.8, zorder=5)
        elif r["id"] == "headline":
            ax_d.plot([v], [y], "D", ms=8, color=V1, mec=INK, mew=1.3, zorder=5)
        else:
            ax_d.plot([v], [y], "o", ms=7.5, color=V1, mec=SURFACE, mew=1.0, zorder=4)
        lab = f"{'\u2212' if neg else ''}{abs(v):.3f}" + ("  \u2715" if neg else "")
        ax_d.annotate(lab, xy=(v, y), xytext=(-9 if neg else 9, 0), textcoords="offset points", ha="right" if neg else "left", va="center",
                      fontsize=MIN_FS, color=CRIT if neg else INK, fontweight="bold" if (neg or r["id"] == "headline") else "normal")
    ax_d.set_ylim(-1.15, n - 0.3)
    ax_d.set_yticks([])
    ax_d.set_xlim(min(lo_x, 0.0) - 0.30 * span_d, hi_x + 0.30 * span_d)
    ax_d.set_xlabel("min. margin coverage before a rotation (00:00 marks only)")
    hair_axes(ax_d, ygrid=False, xgrid=True)
    ax_d.spines["left"].set_visible(False)
    ax_d.text(-0.005 * span_d, n - 0.32, "below zero: margin exhausted\nbetween top-ups (\u2715)", ha="right", va="bottom", fontsize=MIN_FS, color=CRIT,
              linespacing=1.25)


# ------------------------------------------------------------------------------------------ (c)
def panel_bootstrap(ax, IC) -> None:
    B = IC["bootstrap"]
    mean = V(B["annual_mean_pct"])
    shift = V(B["annualised_mean_shift_per_se_pct"])
    pts = B["points"]
    npaths = V(B["n_paths"])
    xs, labs = [], []
    pmax = max(V(p["p_final_lt_start"]) * 100 for p in pts)
    for i, p in enumerate(pts):
        pv = V(p["p_final_lt_start"]) * 100
        k = V(p["se_shift"]) if p["se_shift"] is not None else None
        x = i if k is not None else i + 0.45
        col = V1 if k is not None else MUTED
        ax.bar(x, pv, width=0.6, color=col, zorder=3)
        txt = share_txt(pv)
        if pv == 0:
            txt = f"0 of\n{npaths:,}"
        ax.text(x, pv + 0.012 * pmax, txt, ha="center", va="bottom", fontsize=MIN_FS + 0.2 if pv else MIN_FS, fontweight="bold", color=INK, linespacing=1.15)
        sub = "0%" if k is None else f"{mean - k * shift:.1f}%"
        xs.append(x)
        labs.append(f"{p['label']}\n{sub}".replace("in-sample mean", "in-sample\nmean").replace(" lower", "\nlower"))
    ax.set_xticks(xs)
    ax.set_xticklabels(labs, fontsize=MIN_FS, linespacing=1.2)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, pmax * 1.55)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.set_ylabel(f"share of {V(B['horizon_days'])}-day resampled paths ending below the start")
    ax.set_xlabel(f"assumed true mean, % per year (simple mean x {DAYS_PER_YEAR})")
    hair_axes(ax)
    tr = V(IC["trailing"]["last_365d_pct"])
    ax.text(0.02, 0.985, f"true mean, in standard errors below the in-sample mean\n(1 SE = {shift:.1f} points a year); last 365 days realised {sgn_pct(tr)}\n"
                         f"block bootstrap, {V(B['block_days'])}-day blocks, {npaths:,} paths",
            transform=ax.transAxes, ha="left", va="top", fontsize=MIN_FS, color=INK2, linespacing=1.4,
            bbox=dict(fc=SURFACE, ec="none", pad=1.5), zorder=8)


def main() -> None:
    setup_style()
    I = json.loads(INPUTS.read_text(encoding="utf-8"))
    IC = I["crypto"]
    global DAYS_PER_YEAR
    DAYS_PER_YEAR = V(I["rule_parameters"]["days_per_year"])
    OUT.mkdir(exist_ok=True)
    H = 11.45
    fig = plt.figure(figsize=(10, H), dpi=DPI, facecolor=SURFACE)

    def fy(inch: float) -> float:
        return 1.0 - inch / H

    def rect(left, top, right, bottom):
        return [left, fy(bottom), right - left, (bottom - top) / H]

    win = IC["window"]
    cap = V(IC["capital_usd"])
    fig.text(0.04, fy(0.15), f"{usd(cap)} on the GM-pool LP + perp hedge, ETH+BTC executable: year split, conventions and resampling", fontsize=13.5,
             fontweight="bold", ha="left", va="top")
    fig.text(0.04, fy(0.52),
             f"In-sample window {V(win['first'])} to {V(win['last'])} ({V(win['n_daily_returns']):,} daily returns); headline end equity "
             f"{usd(V(IC['headline_end_equity']), 2)}, {V(IC['headline_ann_ret']) * 100:.1f}% a year (compounded).\n"
             f"Sharpe {V(IC['sharpe_daily']):.2f} on daily returns, iid standard error {V(IC['sharpe_iid_se']):.2f} "
             f"(iid 95% interval {V(IC['sharpe_95ci'])[0]:.1f} to {V(IC['sharpe_95ci'])[1]:.1f}).",
             fontsize=8.3, ha="left", va="top", color=INK2, linespacing=1.35)

    ax_a = fig.add_axes(rect(0.105, 1.70, 0.56, 4.60))
    ax_c = fig.add_axes(rect(0.665, 1.70, 0.965, 4.60))
    fig.text(0.04, fy(1.22), "(a) Return by calendar year and trailing windows", fontsize=9.8, fontweight="bold", ha="left", va="top")
    fig.text(0.60, fy(1.22), f"(c) Share of paths ending below {usd(cap)}", fontsize=9.8, fontweight="bold", ha="left", va="top")
    panel_years(ax_a, IC)
    panel_bootstrap(ax_c, IC)

    fig.text(0.04, fy(6.55), "(b) End equity by modelling convention", fontsize=9.8, fontweight="bold", ha="left", va="top")
    fig.text(0.63, fy(6.55), "(d) Minimum margin coverage by convention", fontsize=9.8, fontweight="bold", ha="left", va="top")
    rng_b = V(IC["convention_end_equity_range"])
    fig.text(0.04, fy(6.87), f"shaded: convention range {usd(rng_b['min'])} to {usd(rng_b['max'])}; dashed: headline", fontsize=MIN_FS, ha="left", va="top", color=INK2)

    ax_b = fig.add_axes(rect(0.31, 7.05, 0.60, 10.50))
    ax_d = fig.add_axes(rect(0.68, 7.05, 0.965, 10.50))
    panel_conventions(ax_b, ax_d, IC)

    fig.text(0.04, 0.006, mc.neutral_footer(cap, gm_span=(V(win["first"]), V(win["last"]))), fontsize=MIN_FS, ha="left", va="bottom", color=MUTED)
    p = OUT / "crypto_500_reliability.png"
    fig.savefig(p, dpi=DPI)
    plt.close(fig)
    print("wrote", p.as_posix())
    COPY_TO.mkdir(parents=True, exist_ok=True)
    q = COPY_TO / p.name
    shutil.copyfile(p, q)
    print("wrote", q.as_posix())


if __name__ == "__main__":
    main()
