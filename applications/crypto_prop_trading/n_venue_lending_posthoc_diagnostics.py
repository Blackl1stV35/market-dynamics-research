#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Post-hoc diagnostics for paper_candidate_n_venue_lending_allocation_self_impact.py (run AFTER the main
script; nothing here changes the headline).  Two questions the main run raised:
  1. WHICH book-years carry the graded excess (G_ii = OPT minus NAIVE, G_iii = OPT minus EQUAL) at $1M?
  2. Does the edge survive when LAUNCH-PHASE pools are excluded?  Venue eligibility variants (a venue
     becomes eligible the first day its supply is >= $50M-equivalent, and stays eligible), and a relative
     rule S >= 20*xi (a full deposit moves utilisation by < 5%).  Applied identically to every policy.
Output is appended to the main results JSON under "posthoc" and to a separate log."""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("nv", HERE / "paper_candidate_n_venue_lending_allocation_self_impact.py")
nv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nv)

OUT_LOG = nv.OUT / "n_venue_lending_posthoc_log.txt"
lines = []


def log(m=""):
    print(m)
    sys.stdout.flush()
    lines.append(m)


def main():
    T0 = time.time()
    grid = pd.read_csv(nv.GRID_CSV)
    grid["date"] = pd.to_datetime(grid["date"], utc=True)
    grid = grid.set_index("date")
    panel = pd.read_csv(nv.PANEL_CSV, low_memory=False)
    panel["date"] = pd.to_datetime(panel["date"], utc=True)
    eth = nv.eth_price_2300utc(grid.index)
    prices = nv.token_prices_usd(grid.index, eth)
    llama = nv.load_llama()
    uq = nv.gas_unit_quantiles()
    gas = nv.gas_table(grid, eth, uq, "typical")
    idx = grid.index
    core = [v for v in nv.VENUES if v["group"] == "core"]

    def make_books(min_s_usd: float | None = None, rel_mult: float | None = None, tier: float = 1e6):
        books = {}
        for tok in nv.BOOKS:
            bk = nv.Book(tok, [v for v in core if v["token"] == tok], panel, grid, prices, llama)
            if min_s_usd is not None or rel_mult is not None:
                thr = (min_s_usd or 0.0)
                if rel_mult is not None:
                    thr = max(thr, rel_mult * tier)
                s_usd = bk.S * bk.price[:, None]
                ok = np.isfinite(s_usd) & (s_usd >= thr)
                latch = np.maximum.accumulate(ok.astype(int), axis=0).astype(bool)   # once eligible, stays eligible
                bk.exists &= latch
                both = bk.exists & np.r_[bk.exists[1:], np.zeros((1, bk.m), dtype=bool)]
                bk.ret[~both] = np.nan
            books[tok] = bk
        return books

    log("=" * 100)
    log(f"post-hoc diagnostics  {pd.Timestamp.now('UTC'):%Y-%m-%d %H:%M} UTC")
    log("=" * 100)
    res = {}

    # ---------------- 1. attribution at $1M, typical, headline configuration
    log("\n[1] Attribution of the graded excess at $1M (typical): per book x year, USD")
    books = make_books()
    R = {t: {p: nv.run_book(books[t], nv.HEADLINE_TIER, gas, p) for p in ("optimal", "naive_rot", "aware_rot", "equal")} for t in nv.BOOKS}
    _, live = nv.combine({t: R[t]["optimal"] for t in nv.BOOKS}, books)
    yrs = idx.year.to_numpy()
    att = {}
    for t in nv.BOOKS:
        att[t] = {}
        for y in sorted(set(yrs.tolist())):
            m = live & (yrs == y)
            att[t][int(y)] = dict(G_ii=float((R[t]["optimal"].pnl - R[t]["naive_rot"].pnl)[m].sum()),
                                  G_iii=float((R[t]["optimal"].pnl - R[t]["equal"].pnl)[m].sum()),
                                  G_iib=float((R[t]["optimal"].pnl - R[t]["aware_rot"].pnl)[m].sum()),
                                  opt=float(R[t]["optimal"].pnl[m].sum()), naive=float(R[t]["naive_rot"].pnl[m].sum()),
                                  aware=float(R[t]["aware_rot"].pnl[m].sum()), equal=float(R[t]["equal"].pnl[m].sum()))
        log(f"  {t}: " + " | ".join(f"{y}: G_ii {v['G_ii']:+,.0f} G_iii {v['G_iii']:+,.0f} G_iib {v['G_iib']:+,.0f}" for y, v in att[t].items()))
    tot2 = sum(v["G_ii"] for t in att for v in att[t].values())
    tot3 = sum(v["G_iii"] for t in att for v in att[t].values())
    top = sorted(((t, y, v["G_ii"]) for t in att for y, v in att[t].items()), key=lambda z: -abs(z[2]))[:4]
    log(f"  G_ii total {tot2:+,.0f}; top book-years: " + ", ".join(f"{t}-{y} {g:+,.0f} ({g / tot2 * 100:.0f}%)" for t, y, g in top))
    top3 = sorted(((t, y, v["G_iii"]) for t in att for y, v in att[t].items()), key=lambda z: -abs(z[2]))[:4]
    log(f"  G_iii total {tot3:+,.0f}; top book-years: " + ", ".join(f"{t}-{y} {g:+,.0f} ({g / tot3 * 100:.0f}%)" for t, y, g in top3))
    # where was the NAIVE rule parked when it lost the most?  (venue held on the worst 5% of G_ii days, per book)
    for t in nv.BOOKS:
        bk = books[t]
        g = (R[t]["optimal"].pnl - R[t]["naive_rot"].pnl)
        m = live & (g > 0)
        if m.sum() == 0:
            continue
        thr = np.quantile(g[m], 0.95)
        worst = np.where(live & (g >= thr))[0]
        held = R[t]["naive_rot"].pos[worst]
        venue_share = {bk.keys[j]: float((held[:, j] > 0).mean()) for j in range(bk.m)}
        s_held = [bk.S[d, int(np.argmax(held[i]))] * bk.price[d] for i, d in enumerate(worst) if held[i].sum() > 0]
        log(f"  {t}: NAIVE's venue on its worst-5% days (n={len(worst)}): {venue_share}; median pool size then ${np.median(s_held) / 1e6:,.1f}M; "
            f"G_ii share of those days {g[worst].sum() / max(g[live].sum(), 1e-9) * 100:.0f}%")
    res["attribution_1M"] = att

    # ---------------- 2. launch-phase exclusion variants
    log("\n[2] Venue-eligibility variants (applied to EVERY policy identically; typical costs)")
    var = {}
    for label, min_s, rel in (("S >= $50M ever (launch-phase excluded)", 50e6, None), ("S >= 20 x xi (relative, latched)", None, 20.0)):
        for tier in (nv.HEADLINE_TIER, nv.TIERS[-1]):
            bks = make_books(min_s, rel, tier)
            Rv = {t: {p: nv.run_book(bks[t], tier, gas, p) for p in ("optimal", "naive_rot", "aware_rot", "equal")} for t in nv.BOOKS}
            c = {p: nv.combine({t: Rv[t][p] for t in nv.BOOKS}, bks)[0] for p in ("optimal", "naive_rot", "aware_rot", "equal")}
            _, lv = nv.combine({t: Rv[t]["optimal"] for t in nv.BOOKS}, bks)
            yrs_ = lv.sum() / nv.PPY
            ann = {p: c[p][lv].sum() / yrs_ / (tier * 4) * 100 for p in c}
            out = {}
            for gname, bench in (("G_ii", "naive_rot"), ("G_iii", "equal"), ("G_iib", "aware_rot")):
                S = nv.full_stats(idx[lv], (c["optimal"] - c[bench])[lv], f"  {label} ${tier / 1e6:g}M {gname}", "year", quiet=True)
                out[gname] = S
                f = S["fluke"]
                log(f"  {label:40s} ${tier / 1e6:5.1f}M {gname:5s}: Sh {S['sharpe']:+7.2f} CI[{S['sharpe_ci'][0]:+.2f},{S['sharpe_ci'][1]:+.2f}] PF {S['pf']:6.2f} CI[{S['pf_ci'][0]:.2f},{S['pf_ci'][1]:.2f}] "
                    f"gate4={'PASS' if S['gate4'] else 'FAIL'} fluke(drop {f['best_period']})={'PASS' if f['gate4_after_drop'] else 'FAIL'}  total ${S['total_pnl_usd']:+,.0f}")
            log(f"  {'':40s} {'':7s} ann net: OPT {ann['optimal']:+.3f}%  NAIVE {ann['naive_rot']:+.3f}%  AWARE {ann['aware_rot']:+.3f}%  EQUAL {ann['equal']:+.3f}%;  live days {lv.sum()}; "
                + "venue live days " + str({t: dict(zip(bks[t].keys, bks[t].exists.sum(0).tolist())) for t in nv.BOOKS}))
            var[f"{label}|{int(tier)}"] = dict(stats=out, ann=ann, live_days=int(lv.sum()))
    res["eligibility_variants"] = var

    # ---------------- 3. OPT vs AWARE with NO self-impact grading, by tier (is there any timing content at all?)
    log("\n[3] Grading with NO self-impact (pure rate-chasing content), typical, by tier: OPT minus each benchmark")
    nsi = {}
    books = make_books()
    for tier in (nv.TIERS[0], nv.HEADLINE_TIER, nv.TIERS[-1]):
        Rv = {t: {p: nv.run_book(books[t], tier, gas, p, impact_grade="none") for p in ("optimal", "naive_rot", "aware_rot", "equal")} for t in nv.BOOKS}
        c = {p: nv.combine({t: Rv[t][p] for t in nv.BOOKS}, books)[0] for p in Rv["USDC"]}
        _, lv = nv.combine({t: Rv[t]["optimal"] for t in nv.BOOKS}, books)
        row = {}
        for gname, bench in (("G_ii", "naive_rot"), ("G_iii", "equal"), ("G_iib", "aware_rot")):
            S = nv.summarise((c["optimal"] - c[bench])[lv], "", quiet=True)
            row[gname] = S
        log(f"  ${tier / 1e6:5.2f}M: " + "  ".join(f"{g}: Sh {S['sharpe']:+.2f} CI[{S['sharpe_ci'][0]:+.2f},{S['sharpe_ci'][1]:+.2f}] PF {S['pf']:.2f}" for g, S in row.items()))
        nsi[int(tier)] = row
    res["no_self_impact_by_tier"] = nsi

    log(f"\ndone in {time.time() - T0:.0f}s")
    OUT_LOG.write_text("\n".join(lines), encoding="utf-8")
    j = json.loads(nv.RES_PATH.read_text())
    j["posthoc"] = nv.clean(res)
    nv.RES_PATH.write_text(json.dumps(j, indent=1))
    log(f"log -> {OUT_LOG}; results JSON updated under 'posthoc'")


if __name__ == "__main__":
    main()
