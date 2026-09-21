#!/usr/bin/env python3
"""Figure 4 of the $500 evaluation for candidate B (naive full-delta-neutral GM-pool LP hedged with Binance USD-M perp shorts), revised.

    crypto_500_feasibility.png
        (a) data-coverage timeline 2014-2026 with the W2 start and the GMX v2 launch
        (b) hedge notional needed vs the smallest order Binance accepts, per pool at $500: today's filters AND the period-correct
            BTC minimum, with the placeable share of days under each
        (c) $500 equity paths over the in-sample window: idealised (model assumption of $5 per rotation, real per-action costs)
            vs executable, plus the convention range of the ETH+BTC end equity
        (d) cost stack and fixed-cost drag by capital, with the 3-pool and ETH+BTC fixed-cost thresholds
        (e) one-time costs of the crypto route as % of capital (compute-stage estimates; moved here from the FX cost-basis picture)

Every number drawn is read from out/crypto_500_results.json, out/crypto_500_equity.csv and the shared inputs file
D:/xauusd_system/research/deploy500/out/fig_inputs_v2.json (built by build_fig_inputs_v2.py from crypto_500_results.json,
crypto_500_hedge_daily.csv and verify/verify_summary.json, v5_sensitivities.json, v3_ledger.py).  Window dates of the FX candidate are read
from the FX compute-stage JSON.  Nothing is typed in.

Output: out/crypto_500_feasibility.png here, and a copy in D:/xauusd_system/research/deploy500/out/.
Run:    python make_figure_crypto.py      (one process, a few seconds, < 300 MB RAM)
"""
from __future__ import annotations

import json
import re
import shutil
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
C_JSON = OUT / "crypto_500_results.json"
C_EQ = OUT / "crypto_500_equity.csv"
FX_JSON = Path("D:/xauusd_system/research/deploy500/out/fx_500_results.json")
INPUTS = Path("D:/xauusd_system/research/deploy500/out/fig_inputs_v2.json")
COPY_TO = Path("D:/xauusd_system/research/deploy500/out")

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"  # categorical slots 1-3, validated; in these pictures they mean the windows W1-W3 (panel a only)
GOOD, WARN, SERIOUS, CRIT = "#0ca30c", "#fab219", "#ec835a", "#d03b3b"
# series colours outside panel (a): categorical slots 7, 5 and 4 of the same palette, never the window hues (no green: W3 is green in panel a)
V1, V2, V3 = "#4a3aa7", "#e87ba4", "#eda100"
DPI = 200
MIN_FS = 8.0  # smallest text size used in any picture


def V(node):
    return node["value"]


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 8.5,
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.labelcolor": INK2, "axes.labelsize": 8.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "xtick.major.width": 0.8, "ytick.major.width": 0.8, "xtick.major.size": 3, "ytick.major.size": 3,
        "text.color": INK, "legend.frameon": False, "legend.fontsize": 8, "hatch.linewidth": 0.7,
        "axes.unicode_minus": True, "text.parse_math": False,
    })


def usd(x: float, dec: int = 0, signed: bool = False) -> str:
    s = f"{abs(x):,.{dec}f}"
    if x < 0 and float(s.replace(",", "")) != 0:
        return "\u2212$" + s
    return ("+$" if signed and float(s.replace(",", "")) != 0 else "$") + s


def neutral_footer(capital: float, fx_span=None, gm_span=None) -> str:
    """One neutral data line for the foot of a picture: only the data sets the picture draws, with their date ranges."""
    parts = []
    if fx_span:
        parts.append(f"FX pairs {fx_span[0]} to {fx_span[1]}")
    if gm_span:
        parts.append(f"GM pools {gm_span[0]} to {gm_span[1]}")
    return f"Data: {usd(capital)} evaluation, " + ", ".join(parts) + "."


def hair_axes(ax, ygrid=True, xgrid=False) -> None:
    ax.grid(False)
    if ygrid:
        ax.yaxis.grid(True, color=GRID, lw=0.6, ls="-")
    if xgrid:
        ax.xaxis.grid(True, color=GRID, lw=0.6, ls="-")
    ax.set_axisbelow(True)
    ax.tick_params(length=3, width=0.8, colors=INK2)


MONTHS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}


def num_date(s) -> float:
    return mdates.date2num(pd.Timestamp(s))


# ------------------------------------------------------------------------------------------ (a) timeline
def panel_timeline(ax, C, FX) -> None:
    W = FX["windows"]
    cw = C["windows"]
    first, last = cw["full_history"]["first"], cw["full_history"]["last"]
    m = re.search(r"launched (\w{3}) (\d{4})", cw["pre_covid"]["reason"])
    launch_m, launch_y = MONTHS[m.group(1)], int(m.group(2))
    launch0 = pd.Timestamp(year=launch_y, month=launch_m, day=1)
    launch1 = launch0 + pd.offsets.MonthEnd(0)
    covid = W["W2"]["start"]
    assert pd.Timestamp(W["W1"]["end"]) + pd.Timedelta(days=1) == pd.Timestamp(covid)

    rows = [
        ("A  FX pairs   W1 pre-COVID", "data", W["W1"]["start"], W["W1"]["end"], S1, None),
        ("A  FX pairs   W2 post-pandemic", "data", W["W2"]["start"], W["W2"]["end"], S2, None),
        (f"A  FX pairs   W2b from {W['W2b']['start']}", "data", W["W2b"]["start"], W["W2b"]["end"], S2, "////"),
        ("A  FX pairs   W3 full history", "data", W["W3"]["start"], W["W3"]["end"], S3, None),
        ("B  GM-pool LP   W1 pre-COVID", "empty", W["W1"]["start"], W["W1"]["end"], S1, None),
        ("B  GM-pool LP   W2 post-pandemic", "both", W["W2"]["start"], last, S2, None),
        ("B  GM-pool LP   W3 full history", "both", W["W3"]["start"], last, S3, None),
    ]
    n = len(rows)
    for i, (lab, kind, a, b, col, hatch) in enumerate(rows):
        y = n - 1 - i
        if kind == "data":
            ax.barh(y, num_date(b) - num_date(a), left=num_date(a), height=0.56, color=col, hatch=hatch,
                    edgecolor="white" if hatch else SURFACE, lw=0, zorder=3)
            if hatch:
                ax.text(num_date(a) - 40, y, f"{a} to {b}", va="center", ha="right", fontsize=MIN_FS, color=INK, zorder=5)
            else:
                ax.text(num_date(a) + 40, y, f"{a} to {b}", va="center", ha="left", fontsize=MIN_FS, color=INK, zorder=5)
        elif kind == "empty":
            ax.add_patch(Rectangle((num_date(a), y - 0.28), num_date(b) - num_date(a), 0.56, fill=False, ec=col, lw=1.0,
                                   ls=(0, (3, 2)), zorder=3))
            ax.text((num_date(a) + num_date(b)) / 2, y, "empty: no GM pool exists (n/a)", va="center", ha="center", fontsize=MIN_FS, color=INK)
        else:
            ax.add_patch(Rectangle((num_date(a), y - 0.28), num_date(first) - num_date(a), 0.56, fill=False, ec=col, lw=1.0,
                                   ls=(0, (3, 2)), zorder=3))
            ax.text(num_date(a) + 25, y, f"no snapshot before {first}", va="center", ha="left", fontsize=MIN_FS, color=INK)
            ax.barh(y, num_date(last) - num_date(first), left=num_date(first), height=0.56, color=col, edgecolor=SURFACE, lw=0, zorder=3)
            ax.text(num_date(first) + 20, y, f"{first} to {last}", va="center", ha="left", fontsize=MIN_FS, color=INK, zorder=5)
    ax.axvline(num_date(covid), color=INK, lw=1.2, zorder=4)
    ax.axvspan(num_date(launch0), num_date(launch1) + 1, color=INK2, alpha=0.35, lw=0, zorder=2)
    ax.axvline(num_date(launch0) + 15, color=INK2, lw=1.2, ls=(0, (1.5, 1.5)), zorder=4)
    ax.text(num_date(covid) - 25, n - 0.30, f"W2 starts\n{covid}", ha="right", va="bottom", fontsize=MIN_FS, color=INK, linespacing=1.25)
    ax.text(num_date(launch0) - 25, n - 0.30, f"GMX v2 launch, {launch0:%b %Y}", ha="right", va="bottom",
            fontsize=MIN_FS, color=INK, linespacing=1.25)
    ax.set_ylim(-0.6, n + 1.25)
    x_first = min(pd.Timestamp(W[k]["start"]) for k in ("W1", "W2", "W2b", "W3"))
    x_last = pd.Timestamp(last)
    ax.set_xlim(num_date(pd.Timestamp(year=x_first.year, month=1, day=1)), num_date(x_last + pd.Timedelta(days=210)))
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
    ax.xaxis_date()
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="y", length=0)
    hair_axes(ax, ygrid=False, xgrid=True)
    ax.spines["left"].set_visible(False)
    hs = [Patch(facecolor=S1, label="W1 pre-COVID"), Patch(facecolor=S2, label="W2 post-pandemic"),
          Patch(facecolor=S2, hatch="////", edgecolor="white", lw=0, label=f"W2b from {W['W2b']['start']}"),
          Patch(facecolor=S3, label="W3 full history"),
          Patch(facecolor="none", edgecolor=INK2, ls=(0, (3, 2)), label="no data / n/a")]
    ax.legend(handles=hs, loc="lower right", bbox_to_anchor=(1.0, 1.01), ncol=5, fontsize=MIN_FS, handlelength=1.3, columnspacing=1.2)


# ------------------------------------------------------------------------------------------ (b) hedge feasibility
def panel_feasibility(ax, C, IC) -> None:
    F = IC["feasibility"]
    thr = V(IC["placeable_rule_fraction"])
    sched = V(IC["btc_min_notional_schedule"])
    mid = [s for s in sched if s["from_date"] and s["until_before"]][0]
    pc = V(IC["btc_minorder_period_correct"])
    step = 1.7
    rows = []
    for set_name, y0 in (("ETH+BTC+SOL", 4 * step + 0.55), ("ETH+BTC", 1 * step)):
        for k, pool in enumerate(set_name.split("+")):
            rows.append((y0 - k * step, set_name, pool))
    xmax = 0.0
    hdr_y = max(r[0] for r in rows) + 1.10
    ax.text(1.03, hdr_y, "share of days the hedge is placeable", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=MIN_FS,
            fontweight="bold", color=INK2)
    ax.text(1.03, hdr_y - 0.38, f"rule: at least {thr * 100:.0f}% of days", transform=ax.get_yaxis_transform(), ha="left", va="center",
            fontsize=MIN_FS, color=INK2)
    for y, set_name, pool in rows:
        f = F[set_name][pool]
        need = {q: V(f[f"needed_{q}"]) for q in ("p05", "median", "p95")}
        mine = {q: V(f[f"minorder_today_{q}"]) for q in ("p05", "median", "p95")}
        is_btc = pool == "BTC"
        ys = [y + 0.36, y, y - 0.36] if is_btc else [y + 0.17, y - 0.17]
        ax.barh(ys[0], need["p95"] - need["p05"], left=need["p05"], height=0.28, color=V1, zorder=3)
        ax.plot([need["median"]] * 2, [ys[0] - 0.14, ys[0] + 0.14], color=SURFACE, lw=1.6, zorder=4)
        # smallest order: range line plus a square at the median, so narrow ranges (ETH, SOL) stay visible
        ax.plot([mine["p05"], mine["p95"]], [ys[1], ys[1]], color=INK2, lw=2.6, solid_capstyle="butt", zorder=3)
        ax.plot([mine["median"]], [ys[1]], "s", ms=6.5, color=INK2, mec=SURFACE, mew=0.8, zorder=5)
        xmax = max(xmax, need["p95"], mine["p95"])
        if is_btc:
            ax.barh(ys[2], pc["p95"] - pc["p05"], left=pc["p05"], height=0.28, color=V2, zorder=3)
            ax.plot([pc["median"]] * 2, [ys[2] - 0.14, ys[2] + 0.14], color=SURFACE, lw=1.6, zorder=4)
            xmax = max(xmax, pc["p95"])
        p_today = V(f["placeable_today"])
        p_per = V(f["placeable_period_correct"])
        for yy, lab, p in ((y + 0.20, "today's filters", p_today), (y - 0.20, "period-correct", p_per)):
            ok = p >= thr
            ax.text(1.03, yy, lab, transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=MIN_FS, color=INK2)
            ax.text(1.20, yy, f"{'\u2713' if ok else '\u2715'} {p * 100:.1f}%", transform=ax.get_yaxis_transform(), ha="left", va="center",
                    fontsize=8.4, fontweight="bold", color=GOOD if ok else CRIT)
    ax.set_yticks([r[0] for r in rows])
    labs = []
    for _, set_name, pool in rows:
        f = F[set_name][pool]
        mn = V(f["min_notional_today"])
        st = V(f["step"])
        sub = f"min notional {usd(mn)} today, step {st:g} {pool}"
        if pool == "BTC":
            sub += f"\n{usd(mid['min_notional_usd'])} from {mid['from_date']} to {mid['until_before']}"
        labs.append(f"{pool}   ({set_name} set)\n{sub}")
    ax.set_yticklabels(labs, fontsize=MIN_FS, linespacing=1.35)
    ax.set_ylim(min(r[0] for r in rows) - 0.85, max(r[0] for r in rows) + 1.55)
    ax.set_xlim(0, np.ceil(xmax * 1.06 / 20.0) * 20.0)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: usd(v)))
    ax.set_xlabel("USD notional of one pool's perp hedge\nbars and lines = 5th to 95th percentile over the run\nwhite tick on a bar = median; grey square on a line = median")
    hair_axes(ax, ygrid=False, xgrid=True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    hs = [Patch(facecolor=V1, label="hedge notional needed"),
          Line2D([0], [0], color=INK2, lw=2.6, marker="s", ms=6.5, mec=SURFACE, label="smallest order, today's Binance filters"),
          Patch(facecolor=V2, label="smallest order, period-correct BTC minimum")]
    ax.legend(handles=hs, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, fontsize=MIN_FS, handlelength=1.3, columnspacing=1.3)
    # the consequence of the period-correct minimum for the set choice: a short subtitle under the panel heading
    pick = V(IC["rule_pick_period_correct"])
    ax.figure.text(0.04, ax.get_position().y1 + 0.0185, f"The {thr * 100:.0f}% rule selects {V(IC['rule_pick_today'])} under today's filters and {pick['set']} "
                                                        f"(end equity {usd(pick['end_equity'], 2)}) under period-correct minimums.",
                   ha="left", va="bottom", fontsize=MIN_FS, color=INK2)


# ------------------------------------------------------------------------------------------ (c) equity
def spread_labels(items, min_sep):
    order = sorted(items, key=lambda t: t[0])
    ys = [o[0] for o in order]
    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] < min_sep:
            ys[i] = ys[i - 1] + min_sep
    shift = np.mean([o[0] for o in order]) - np.mean(ys)
    ys = [v + shift for v in ys]
    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] < min_sep:
            ys[i] = ys[i - 1] + min_sep
    return {o[1]: y for o, y in zip(order, ys)}


def panel_equity(ax, C, E, IC) -> None:
    H = C["headline"]
    real_mean = V(IC["real_mean_fixed_cost_per_rotation"])
    model5 = V(IC["model_fixed_cost_per_rotation"])
    n_all = max(len(k.split("+")) for k in C["step2_hedge_feasibility_500"])
    # column, legend text, end-label name, colour, line style, line width, end equity, annual return
    series = [
        ("exec__ETH_BTC", "Executable, ETH+BTC (headline, in-sample)", "ETH+BTC exec", V1, "-", 1.9,
         H["end_equity_from_500"]["exec_headline"], H["ann_ret"]["exec_headline"]),
        ("exec__ETH_BTC_SOL", f"Executable, {n_all} pools", f"{n_all}-pool exec", V2, (0, (6, 2, 1, 2)), 1.6,
         H["end_equity_from_500"]["exec_3pool"], H["ann_ret"]["exec_3pool"]),
        ("ideal_real__ETH_BTC_SOL", f"Idealised, central-case per-action costs ({n_all} pools; mean {usd(real_mean, 2)} per rotation)",
         f"{n_all}-pool ideal, central-case costs", V3, (0, (1, 1.6)), 2.0,
         H["end_equity_from_500"]["ideal_real_3pool"], H["ann_ret"]["ideal_real_3pool"]),
        ("ideal_model5__ETH_BTC_SOL", f"Idealised, model assumption of {usd(model5)} per rotation ({n_all} pools)",
         f"{n_all}-pool ideal, {usd(model5)}/rotation model", MUTED, (0, (4, 2)), 1.6,
         H["end_equity_from_500"]["ideal_model5_3pool"], H["ann_ret"]["ideal_model5_3pool"]),
    ]
    x = E["date"]
    for col, lab, short, colr, ls, lw, end, ann in series:
        assert abs(float(E[col].iloc[-1]) - end) < 0.01, (col, E[col].iloc[-1], end)
        ax.plot(x, E[col], color=colr, lw=lw, ls=ls, zorder=3 if colr != MUTED else 2, solid_capstyle="round")
        ax.plot([x.iloc[-1]], [E[col].iloc[-1]], "o", ms=6, color=colr, mec=SURFACE, mew=1.3, zorder=5)
    cap0 = C["meta"]["capital_usd"]
    ax.axhline(cap0, color=INK2, lw=0.8, zorder=1)
    ax.text(x.iloc[-1] - pd.Timedelta(days=20), cap0 + 8, f"{usd(cap0)} start", fontsize=MIN_FS, color=INK2, ha="right", va="bottom")
    ymin_d = min(float(E[s[0]].min()) for s in series)
    ymax_d = max(float(E[s[0]].max()) for s in series)
    ylo = float(np.floor((ymin_d - 20.0) / 50.0) * 50.0)
    yhi = float(np.ceil((ymax_d + 0.55 * (ymax_d - ylo)) / 100.0) * 100.0)
    ax.set_ylim(ylo, yhi)
    lab_y = spread_labels([(float(E[s[0]].iloc[-1]), s[0]) for s in series], min_sep=(yhi - ylo) * 0.062)
    xend = x.iloc[-1]
    day = pd.Timedelta(days=1)
    x_bar = xend + 20 * day     # convention range bar: to the right of the end markers
    x_lab = xend + 62 * day     # end labels
    for col, lab, short, colr, ls, lw, end, ann in series:
        yl = lab_y[col]
        ax.plot([xend + 8 * day, x_lab - 4 * day], [float(E[col].iloc[-1]), yl], color=colr, lw=0.8, clip_on=False, zorder=2)
        ax.plot([x_lab, x_lab + 26 * day], [yl, yl], color=colr, lw=2.2, ls="-", clip_on=False, solid_capstyle="butt")
        ax.text(x_lab + 36 * day, yl, f"{short}: {usd(end, 2)} ({ann * 100:+.1f}%/yr)", fontsize=MIN_FS, ha="left", va="center", color=INK,
                clip_on=False, fontweight="bold" if col == "exec__ETH_BTC" else "normal")
    # convention range of the ETH+BTC end equity: bar to the right of the end markers
    rng = V(IC["convention_end_equity_range"])
    ax.plot([x_bar, x_bar], [rng["min"], rng["max"]], color=V1, lw=6, alpha=0.30, solid_capstyle="butt", clip_on=False, zorder=1)
    for yv in (rng["min"], rng["max"]):
        ax.plot([x_bar - 7 * day, x_bar + 7 * day], [yv, yv], color=V1, lw=1.3, clip_on=False, zorder=2)
    y_top = max(lab_y.values())
    ax.text(x_lab, y_top + (yhi - ylo) * 0.075, f"ETH+BTC exec after one-time costs: {usd(V(IC['end_equity_after_one_time_costs']), 2)} (estimate)",
            fontsize=MIN_FS, ha="left", va="center", color=INK2, clip_on=False)
    ax.set_xlim(x.iloc[0] - pd.Timedelta(days=8), xend)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: usd(v)))
    ax.set_ylabel("MTM equity, USD")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    hair_axes(ax)
    hs = [Line2D([0], [0], color=c, lw=lw, ls=ls, label=l) for _, l, _, c, ls, lw, _, _ in series]
    hs.append(Line2D([0], [0], color=V1, lw=6, alpha=0.30, label=f"bar at right: ETH+BTC exec, convention range {usd(rng['min'])} to {usd(rng['max'])}"))
    ax.legend(handles=hs, loc="upper left", ncol=1, fontsize=MIN_FS, handlelength=2.6, borderaxespad=0.5, labelspacing=0.35)


# ------------------------------------------------------------------------------------------ (d) capital ladder
def panel_ladder(ax, ax2, C, IC) -> tuple[list[str], list[str]]:
    A = C["capital_ladder_anchors"]
    grid = C["capital_ladder_grid"]
    pol = C["meta"]["policy"]
    L = IC["ladder"]
    n_pools_all = max(len(k.split("+")) for k in C["step2_hedge_feasibility_500"])   # the widest pool set is the one the ladder runs
    spacing = V(IC["ladder_grid_spacing_pct"])
    comps = [("fixed per-action costs (central case)", V1, lambda a: a["fixed_cost_drag_pct_per_year"]["central_proportional"]),
             ("proportional rotation cost", V2, lambda a: a["proportional_rotation_cost_pct_per_year"]),
             ("perp trading cost", V3, lambda a: a["perp_trading_cost_pct_per_year"])]
    caps = [a["capital"] for a in A]
    cap_case = C["meta"]["capital_usd"]
    xs = np.arange(len(A))
    for xi, a in zip(xs, A):
        bottom = 0.0
        for nm, colr, fn in comps:
            v = float(fn(a))
            ax.bar(xi, v, bottom=bottom, width=0.62, color=colr, edgecolor=SURFACE, lw=1.2, zorder=3)
            bottom += v
        ax.text(xi, bottom + 0.6, f"{bottom:.1f}%", ha="center", va="bottom", fontsize=MIN_FS, color=INK,
                fontweight="bold" if a["capital"] == cap_case else "normal")
    ax.set_xticks(xs)

    def cap_lab(c):
        return f"${c / 1000:g}k" if c >= 1000 else f"${c:g}"
    ax.set_xticklabels([cap_lab(c).lstrip("$") for c in caps], fontsize=MIN_FS)   # unit (USD) is in the axis label
    ic = caps.index(cap_case)
    ax.get_xticklabels()[ic].set_fontweight("bold")
    ax.axvspan(ic - 0.5, ic + 0.5, color=INK, alpha=0.06, lw=0, zorder=0)
    stack_top = max(sum(float(fn(a)) for _, _, fn in comps) for a in A)
    # the $500 bar is the 3-pool run; the headline pair's fixed-cost drag is drawn as a marker on the same bar
    drag_eb = V(IC["fixed_drag_pct_per_year"]["ETH+BTC"])
    ax.plot([ic], [drag_eb], "D", ms=7, mfc=SURFACE, mec=INK, mew=1.4, zorder=6)
    ax.annotate(f"{usd(cap_case)} bar = {n_pools_all}-pool run,\nnot the headline pair", xy=(ic + 0.05, sum(float(fn(A[ic])) for _, _, fn in comps) + 2.6),
                xytext=(0.30, 0.53), textcoords="axes fraction", ha="left", va="center", fontsize=MIN_FS, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8, shrinkA=2, shrinkB=0))
    ax.set_xlabel(f"capital deployed, USD ({n_pools_all}-pool executable run,\ncentral-case per-action fixed costs)")
    ax.set_ylabel("cost as % of capital per year")
    ax.set_ylim(0, stack_top * 1.16)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    hair_axes(ax)
    hs = [Patch(facecolor=c, label=n) for n, c, _ in comps]
    hs.append(Line2D([0], [0], marker="D", color="none", mfc=SURFACE, mec=INK, mew=1.4, ms=7,
                     label=f"ETH+BTC fixed drag at {usd(cap_case)}: {drag_eb:.2f}%/yr"))
    ax.legend(handles=hs, loc="upper right", fontsize=MIN_FS, handlelength=1.3, labelspacing=0.35)

    cg = np.array([g["capital"] for g in grid], float)
    real = np.array([g["fixed_cost_drag_pct_per_year"]["central_proportional"] for g in grid], float)
    model = np.array([g["fixed_cost_drag_pct_per_year"]["model_5usd_ideal"] for g in grid], float)
    ax2.plot(cg, real, color=V1, lw=1.5, zorder=3)
    ax2.plot(cg, model, color=MUTED, lw=1.5, ls=(0, (4, 2)), zorder=2)
    target = pol["fixed_drag_target_pct_per_year"]
    ax2.axhline(target, color=INK2, lw=0.8, zorder=1)
    ax2.text(cg[-1], target * 1.18, f"{target:g}%/yr target", ha="right", va="bottom", fontsize=MIN_FS, color=INK2)

    def curve_at(cx):
        return float(np.exp(np.interp(np.log(cx), np.log(cg), np.log(real))))
    ytop = float(max(real.max(), model.max())) * 2.0
    ybot = float(min(real.min(), model.min(), target)) / 3.0
    yc = ytop / 1.6
    c1, c2, c3 = V(L["today_ethbtc_placeable95"]), V(L["today_3pool_placeable95"]), V(L["fixed_lt1_3pool_central"])
    e1, e2 = V(L["fixed_lt1_ethbtc_first"]), V(L["fixed_lt1_ethbtc_stable"])
    for k, cx in ((1, c1), (2, c2), (3, c3)):
        ax2.plot([cx, cx], [curve_at(cx), yc], color=MUTED, lw=0.7, zorder=1)
        ax2.plot([cx], [yc], "o", ms=9.5, mfc=SURFACE, mec=INK, mew=0.9, zorder=5)
        ax2.text(cx, yc, str(k), ha="center", va="center", fontsize=MIN_FS, color=INK, zorder=6, fontweight="bold")
    # ETH+BTC fixed-cost threshold: first and stable capital, bracket (the plotted curve is the 3-pool run)
    xm = float(np.sqrt(e1 * e2))
    ax2.plot([e1, e2], [yc, yc], color=INK, lw=1.4, zorder=4)
    for ce in (e1, e2):
        ax2.plot([ce, ce], [yc / 2.2, yc], color=MUTED, lw=0.7, ls=(0, (2, 2)), zorder=1)
    ax2.plot([xm], [yc], "o", ms=9.5, mfc=SURFACE, mec=INK, mew=0.9, zorder=5)
    ax2.text(xm, yc, "4", ha="center", va="center", fontsize=MIN_FS, color=INK, zorder=6, fontweight="bold")
    ax2.plot([cap_case, cap_case], [curve_at(cap_case), yc], color=INK, lw=1.2, zorder=4)
    ax2.text(cap_case, curve_at(cap_case) / 2.2, usd(cap_case), ha="center", va="top", fontsize=MIN_FS, fontweight="bold", color=INK, zorder=6)
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlim(cg[0], cg[-1])
    ax2.set_ylim(ybot, ytop)
    ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: cap_lab(v)))
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax2.set_xlabel("capital deployed (log scale)")
    ax2.set_ylabel("fixed-cost drag, %/yr of capital (log)")
    hair_axes(ax2, ygrid=True, xgrid=False)
    hs = [Line2D([0], [0], color=V1, lw=1.5, label=f"central-case per-action costs ({n_pools_all}-pool executable)"),
          Line2D([0], [0], color=MUTED, lw=1.5, ls=(0, (4, 2)), label=f"model assumption: {usd(V(IC['model_fixed_cost_per_rotation']))} per rotation")]
    ax2.legend(handles=hs, loc="lower left", fontsize=MIN_FS, handlelength=2.4, borderaxespad=0.4)
    thr_pct = pol["fixed_drag_target_pct_per_year"]
    rule_pct = V(IC["placeable_rule_fraction"]) * 100
    key_trk = next(k for k in C["capital_ladder_thresholds"]["smallest_capital_by_pool_set_stable"]["ETH+BTC"] if k.startswith("mean_tracking_le_"))
    trk_pct = int(re.search(r"le_(\d+)pct", key_trk).group(1))
    gm = usd(V(IC["gm_action_cost_central"]), 2)
    col1 = [f"|   {usd(cap_case)}   case capital (black line)",
            f"1   {usd(c1)}   ETH+BTC executable*, today's filters ({spacing}% grid)",
            f"2   {usd(c2)}   all {n_pools_all} pools executable*, today's filters ({spacing}% grid)",
            f"3   {usd(c3)}   fixed costs below {thr_pct:g}%/yr, {n_pools_all}-pool set only"]
    col2 = [f"4   {usd(e1)} to {usd(e2)}   fixed costs below {thr_pct:g}%/yr, ETH+BTC",
            f"3 and 4 assume {gm} per GM action (unverified); 3 at low / high cost case: "
            f"{usd(V(L['fixed_lt1_3pool_low']))} / {usd(V(L['fixed_lt1_3pool_high']))}",
            f"* executable = hedge placeable on at least {rule_pct:.0f}% of days; mean tracking within {trk_pct}% needs "
            f"{usd(V(L['mean_tracking_le10_ethbtc']))} (ETH+BTC) / {usd(V(L['mean_tracking_le10_3pool']))} ({n_pools_all} pools)",
            f"period-correct BTC minimum: executable from {usd(V(L['period_correct_ethbtc_placeable95']))} (ETH+BTC), "
            f"{usd(V(L['period_correct_3pool_placeable95']))} ({n_pools_all} pools), coarse grid"]
    col2 = [textwrap.fill(t, width=74, subsequent_indent="    ") for t in col2]
    col1 = [textwrap.fill(t, width=62, subsequent_indent="    ") for t in col1]
    return col1, col2


# ------------------------------------------------------------------------------------------ (e) one-time costs
def panel_one_time(ax, IC) -> None:
    ref = IC["one_time_reference"]
    cap = V(ref["capital_usd"])
    bars = [("Thai ramp round trip", (V(ref["ramp_base"]), V(ref["ramp_base"]), V(ref["ramp_with_arbitrum"]))),
            ("All one-time costs, central", (V(ref["total_central"]), V(ref["total_low"]), V(ref["total_high"])))]
    hi_max = max(b[1][2] for b in bars) / cap * 100
    for i, (lab, (c, lo, hi)) in enumerate(bars):
        y = len(bars) - 1 - i
        ax.text(-0.02, y, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=MIN_FS, color=INK2)
        ax.barh(y, c / cap * 100, height=0.5, color=MUTED, zorder=3)
        ax.plot([lo / cap * 100, hi / cap * 100], [y, y], color=INK, lw=1.0, zorder=4)
        ax.plot([lo / cap * 100, hi / cap * 100], [y, y], "|", color=INK, ms=6, mew=1.0, zorder=4)
        ax.text(hi / cap * 100 + 0.04 * hi_max, y, f"{c / cap * 100:.2f}% ({usd(c, 2)})", fontsize=MIN_FS, va="center", ha="left", color=INK)
    ax.set_ylim(-0.6, len(bars) - 0.4)
    ax.set_xlim(0, hi_max * 1.75)
    ax.set_yticks([])
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.1f}%"))
    ax.set_xlabel(f"one-time cost, % of {usd(cap)} (bar = central; line = low to high)")
    hair_axes(ax, ygrid=False, xgrid=True)
    ax.spines["left"].set_visible(False)


# ------------------------------------------------------------------------------------------ assemble
def main() -> None:
    setup_style()
    C = json.loads(C_JSON.read_text(encoding="utf-8"))
    FX = json.loads(FX_JSON.read_text(encoding="utf-8"))
    E = pd.read_csv(C_EQ, parse_dates=["date"])
    I = json.loads(INPUTS.read_text(encoding="utf-8"))
    IC = I["crypto"]
    OUT.mkdir(exist_ok=True)

    H = 20.95   # the one-line footer needs less room than the earlier three-line source block
    fig = plt.figure(figsize=(10, H), dpi=DPI, facecolor=SURFACE)

    def fy(inch: float) -> float:
        return 1.0 - inch / H

    def rect(left, top, right, bottom):
        return [left, fy(bottom), right - left, (bottom - top) / H]

    meta = C["meta"]
    fig.text(0.04, fy(0.15), f"{usd(C['meta']['capital_usd'])} on the GM-pool LP + perp hedge: feasibility at this size, in-sample window", fontsize=13.5, fontweight="bold",
             ha="left", va="top")
    fig.text(0.04, fy(0.52),
             f"GMX v2 GM pools (ETH / BTC / SOL) delta-hedged with Binance USD-M perpetual shorts; capital ${meta['capital_usd']:,.0f}; "
             f"daily data {meta['data_first_snapshot']} to {meta['data_last_snapshot']} ({meta['n_daily_returns']:,} daily returns, {meta['years']:.2f} years).\n"
             f"Executable = Binance USD-M filters applied (min notional, lot step); it does not mean well hedged. Costs = per-action fees, central case.\n"
             f"Headline executable set = {C['headline_executable_set']} (widest set placeable on at least {meta['policy']['placeable_min_fraction'] * 100:.0f}% of days under today's filters).",
             fontsize=8.2, ha="left", va="top", color=INK2, linespacing=1.35)

    fig.text(0.04, fy(1.55), "(a) Data coverage: the pre-COVID window is empty for this candidate", fontsize=9.8, fontweight="bold", ha="left", va="top")
    panel_timeline(fig.add_axes(rect(0.27, 2.05, 0.965, 3.95)), C, FX)

    fig.text(0.04, fy(4.85), f"(b) Hedge notional needed vs the smallest order Binance accepts, per pool at {usd(meta['capital_usd'])}: "
                             f"today's filters and period-correct BTC minimum",
             fontsize=9.8, fontweight="bold", ha="left", va="top")
    panel_feasibility(fig.add_axes(rect(0.27, 5.70, 0.70, 9.55)), C, IC)

    fig.text(0.04, fy(10.65), f"(c) {usd(meta['capital_usd'])} equity over the in-sample window: idealised vs executable, central-case fixed costs", fontsize=9.8,
             fontweight="bold", ha="left", va="top")
    panel_equity(fig.add_axes(rect(0.08, 11.15, 0.60, 13.75)), C, E, IC)

    fig.text(0.04, fy(14.55), "(d) Cost stack and fixed-cost drag by capital (the capital ladder)", fontsize=9.8, fontweight="bold", ha="left", va="top")
    ax_l = fig.add_axes(rect(0.08, 15.05, 0.40, 16.95))
    ax_r = fig.add_axes(rect(0.52, 15.05, 0.965, 16.95))
    col1, col2 = panel_ladder(ax_l, ax_r, C, IC)
    fig.text(0.08, fy(17.80), "\n".join(col1), fontsize=MIN_FS, ha="left", va="top", color=INK, linespacing=1.5)
    fig.text(0.46, fy(17.80), "\n".join(col2), fontsize=MIN_FS, ha="left", va="top", color=INK, linespacing=1.5)

    fig.text(0.04, fy(19.05), "(e) One-time costs of the crypto route, % of capital (estimates)", fontsize=9.8, fontweight="bold", ha="left", va="top")
    panel_one_time(fig.add_axes(rect(0.30, 19.35, 0.965, 20.05)), IC)

    w3 = FX["windows"]["W3"]
    fig.text(0.04, 0.003, neutral_footer(meta["capital_usd"], fx_span=(w3["start"], w3["end"]),
                                         gm_span=(meta["data_first_snapshot"], meta["data_last_snapshot"])),
             fontsize=MIN_FS, ha="left", va="bottom", color=MUTED)
    p = OUT / "crypto_500_feasibility.png"
    fig.savefig(p, dpi=DPI)
    plt.close(fig)
    print("wrote", p.as_posix())
    COPY_TO.mkdir(parents=True, exist_ok=True)
    q = COPY_TO / p.name
    shutil.copyfile(p, q)
    print("wrote", q.as_posix())


if __name__ == "__main__":
    main()
