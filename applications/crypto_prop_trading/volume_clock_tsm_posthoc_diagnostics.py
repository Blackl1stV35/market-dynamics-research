#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""POST-HOC DIAGNOSTICS for paper_candidate_intraday_volume_clock_tsm_shen.py.

Run AFTER the main file.  These are NOT gate arms and can never change the verdict --
they exist because the pooled test of Shen/Urquhart/Wang's core claim came back small
but MARGINALLY SIGNIFICANT (pooled corr(r_first, r_last) = +0.031, t = +2.42 over 6,283
symbol-days), and a weakly positive number in a sample that contains a large bull market
is exactly the case where you check harder rather than stop.

Three questions:
  Q1  Is the positive gross just DRIFT (beta)?  The rule is long whenever r_first > 0.
      If r_first > 0 more often than not in a rising market, sign(r_first) is a dressed-up
      long bias and the "momentum" P&L is unconditional drift.  Decompose:
          mean(side * r_hold) = mean(side) * mean(r_hold)  +  cov(side, r_hold)
      Only the covariance term is the paper's mechanism.
  Q2  Does the effect survive DEMEANING r_hold within each symbol-year (removing all
      drift, leaving only the conditional signal)?
  Q3  How large would the effect have to be to pay for costs?  Report the required
      correlation implied by the round-trip cost and the observed dispersion of r_hold.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_intraday_volume_clock_tsm_shen as M   # noqa: E402

OUT_P = M.RES / "volume_clock_tsm_posthoc.json"
LINES: list[str] = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LINES.append(s)


def main():
    frozen = json.loads(M.COST_JSON.read_text())
    rows = []
    log("=" * 100)
    log("POST-HOC DIAGNOSTICS -- is the small positive gross MOMENTUM or DRIFT?")
    log("=" * 100)
    log(f"{'symbol':13s} {'variant':10s} {'n':>5s} {'long%':>6s} {'mean r_hold':>12s} "
        f"{'drift term':>11s} {'cov term':>10s} {'total':>9s} {'demeaned':>10s} {'t_dm':>6s}")

    for sym in M.SYM_PRIMARY + M.SYM_LOWCAP:
        d = M.load_symbol(sym)
        fms, frt, _ = M.load_funding(sym)
        hs, _ = M.halfspread_for(sym, d, frozen)
        for variant in ("CAUSAL_A", "CAUSAL_B", "REFERENCE"):
            vc = M.volume_clock(d, variant)
            tr = M.build_trades(d, vc)
            ok = tr["ok"]
            if ok.sum() < 60:
                continue
            side = tr["side"][ok]
            rh = tr["r_hold"][ok]
            yr = d["year"][ok]
            n = rh.size
            longpct = float((side > 0).mean())
            mrh = float(rh.mean())
            drift = float(side.mean() * mrh)                  # beta / drift component
            cov = float(np.mean((side - side.mean()) * (rh - mrh)))   # the actual signal
            tot = float((side * rh).mean())
            # Q2: demean r_hold WITHIN each symbol-year, killing all drift
            rh_dm = rh.copy()
            for y in np.unique(yr):
                i = yr == y
                rh_dm[i] = rh[i] - rh[i].mean()
            g_dm = side * rh_dm
            t_dm = float(g_dm.mean() / (g_dm.std(ddof=1) / np.sqrt(n)))
            log(f"{sym:13s} {variant:10s} {n:5d} {longpct*100:5.1f}% "
                f"{mrh*1e4:+11.3f} {drift*1e4:+10.3f} {cov*1e4:+9.3f} {tot*1e4:+8.3f} "
                f"{g_dm.mean()*1e4:+9.3f} {t_dm:+6.2f}   (bp)")
            rows.append(dict(symbol=sym, variant=variant, n=int(n), long_frac=longpct,
                             mean_r_hold_bp=mrh * 1e4, drift_term_bp=drift * 1e4,
                             cov_term_bp=cov * 1e4, total_bp=tot * 1e4,
                             demeaned_bp=float(g_dm.mean() * 1e4), demeaned_t=t_dm,
                             sd_r_hold_bp=float(rh.std(ddof=1) * 1e4),
                             round_trip_cost_bp=float(2 * (M.FEE_PERP_TAKER + hs) * 1e4)))

    log("\n  POOLED (all 7 symbols), per variant:")
    df = pd.DataFrame(rows)
    pooled = {}
    for variant in ("CAUSAL_A", "CAUSAL_B", "REFERENCE"):
        s = df[df.variant == variant]
        N = s.n.sum()
        w = s.n / N
        pooled[variant] = dict(
            n=int(N),
            long_frac=float((w * s.long_frac).sum()),
            drift_bp=float((w * s.drift_term_bp).sum()),
            cov_bp=float((w * s.cov_term_bp).sum()),
            total_bp=float((w * s.total_bp).sum()),
            demeaned_bp=float((w * s.demeaned_bp).sum()))
        p = pooled[variant]
        log(f"    {variant:10s} n {p['n']:5d}  long {p['long_frac']*100:.1f}%  "
            f"total {p['total_bp']:+.3f} bp  =  DRIFT {p['drift_bp']:+.3f} bp  +  "
            f"SIGNAL(cov) {p['cov_bp']:+.3f} bp   |   after within-year demeaning: "
            f"{p['demeaned_bp']:+.3f} bp")

    # ---- Q3: the correlation the rule would NEED to pay for costs
    log("\n  Q3 -- HOW BIG WOULD THE EFFECT HAVE TO BE?")
    log("     For the sign rule, E[side*r_hold] ~= sqrt(2/pi) * rho * sd(r_hold) when")
    log("     (r_first, r_hold) are jointly ~normal.  Inverting that for the cost gives the")
    log("     correlation the published mechanism would need in order merely to break even:")
    req = []
    for _, r in df[df.variant == "CAUSAL_B"].iterrows():
        rho_needed = r.round_trip_cost_bp / (np.sqrt(2 / np.pi) * r.sd_r_hold_bp)
        req.append(dict(symbol=r.symbol, sd_r_hold_bp=r.sd_r_hold_bp,
                        cost_bp=r.round_trip_cost_bp, rho_needed=float(rho_needed)))
        log(f"       {r.symbol:13s} sd(r_hold) {r.sd_r_hold_bp:7.2f} bp,  cost "
            f"{r.round_trip_cost_bp:6.2f} bp  ->  needs rho >= {rho_needed:+.4f}")
    log("     Observed pooled rho is about +0.03. The break-even rho is an order of")
    log("     magnitude larger on every symbol.")

    res = dict(per_symbol=rows, pooled=pooled, required_rho=req)
    OUT_P.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    (M.RES / "volume_clock_tsm_posthoc_log.txt").write_text("\n".join(LINES), encoding="utf-8")
    log(f"\nwrote {OUT_P}")


if __name__ == "__main__":
    main()
