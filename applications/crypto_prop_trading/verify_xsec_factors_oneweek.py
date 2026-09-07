#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Independent one-week re-derivation for paper_candidate_xsec_size_momentum_volume_factors.py.

Re-computes, from the RAW per-symbol CSVs with pandas (a different code path from the
numpy reshape engine), the MOM1 DV-weighted long/short quintile portfolio for a handful of
holding weeks and compares the gross long-leg and short-basket returns and the member sets
with what the engine produced.  Also re-derives the funding credit for the short leg from the
raw funding CSVs.  Any disagreement > 1e-9 is a bug in one of the two.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paper_candidate_xsec_size_momentum_volume_factors as X  # noqa: E402

DAY_MS = 86_400_000


def main():
    P = X.load_panel()
    Wk = X.weekly_from_daily(P)
    ch = X.characteristics(Wk)
    elig = X.eligibility(Wk, X.FLOOR_PRIMARY)
    HR = X.holding_returns(P, Wk, lag=0)
    perp_of, _ = X.load_perp_meta(P)
    perp_ok, fund_sym = X.perp_feasible(P, perp_of)
    Fw, _ = X.load_funding(P, fund_sym)
    borrow = X.load_borrow(P)
    hs, _ = X.load_halfspreads(P)
    o = X.run_sort(P, Wk, ch, elig, HR, perp_ok, Fw, borrow, hs, "MOM1", "DV", "perp", "lag0")
    syms = P["syms"]
    grid0 = P["grid0"]
    raw = {s: pd.read_csv(X.SPOT_DIR / f"{s}.csv") for s in syms}
    um = json.loads(X.UM_META.read_text())

    # pick 6 holding weeks spread over the sample
    picks = [int(o["h"][i]) for i in np.linspace(5, o["h"].size - 2, 6).astype(int)]
    worst = 0.0
    for h in picks:
        w = h - 1
        sun_w = pd.Timestamp(grid0 + 7 * w * DAY_MS, unit="ms", tz="UTC")     # ranking week Sunday
        sat_w = sun_w + pd.Timedelta(days=6)
        ent = sun_w + pd.Timedelta(days=7)                                      # holding-week Sunday
        ext = ent + pd.Timedelta(days=7)
        rows = []
        for s in syms:
            df = raw[s]
            t = pd.to_datetime(df["open_time_ms"], unit="ms", utc=True)
            d = df.set_index(t)
            # eligibility: 5 full weeks (w-4..w), 28-day median QV >= 1M
            win5 = d.loc[sun_w - pd.Timedelta(days=28): sat_w]
            if len(win5) != 35 or (win5["close"] <= 0).any():
                continue
            win4 = d.loc[sun_w - pd.Timedelta(days=21): sat_w]
            if len(win4) != 28 or np.median(win4["quote_volume"]) < X.FLOOR_PRIMARY:
                continue
            c_w = d.loc[sun_w: sat_w]["close"].iloc[-1]
            c_w1 = d.loc[sun_w - pd.Timedelta(days=7): sun_w - pd.Timedelta(days=1)]["close"].iloc[-1]
            mom1 = c_w / c_w1 - 1.0
            dv = d.loc[sun_w: sat_w]["quote_volume"].sum()
            hold = d.loc[ent: ext - pd.Timedelta(days=1)]
            if hold.empty:
                continue
            entry = hold["open"].iloc[0]
            nxt = d.loc[ext: ext + pd.Timedelta(days=6)]
            exitp = nxt["open"].iloc[0] if not nxt.empty else hold["close"].iloc[-1]
            rows.append(dict(sym=s, mom1=mom1, dv=dv, r=exitp / entry - 1.0))
        df = pd.DataFrame(rows).sort_values("mom1", kind="stable").reset_index(drop=True)
        n = len(df)
        q = (np.arange(n) * 5) // n
        df["q"] = q
        lo, hi = np.percentile(df["dv"], [1, 99])
        df["dvw"] = df["dv"].clip(lo, hi)
        L = df[df.q == 4]
        S = df[df.q == 0]
        rL = float((L.dvw / L.dvw.sum() * L.r).sum())
        # perp feasibility for the short set
        feas = []
        for s in S.sym:
            if s in perp_of:
                f, l, ps = perp_of[s]
                f_day = pd.Timestamp(grid0 + f * DAY_MS, unit="ms", tz="UTC")
                l_day = pd.Timestamp(grid0 + l * DAY_MS, unit="ms", tz="UTC")
                feas.append(f_day <= ent and l_day >= ext - pd.Timedelta(days=1))
            else:
                feas.append(False)
        S = S[np.array(feas, bool)]
        rS = float((S.dvw / S.dvw.sum() * S.r).sum()) if len(S) else 0.0
        # funding credit from the raw funding CSVs: settlements in (ent, ext]
        fS = 0.0
        if len(S):
            for s, wgt in zip(S.sym, S.dvw / S.dvw.sum()):
                ps = perp_of[s][2]
                f = pd.read_csv(X.FUND_DIR / f"{ps}.csv")
                ct = pd.to_datetime(f["calc_time"], unit="ms", utc=True)
                m = (ct > ent) & (ct <= ext)
                fS += wgt * f.loc[m, "last_funding_rate"].sum()
        i = int(np.flatnonzero(o["h"] == h)[0])
        dL = abs(rL - o["rL"][i]); dS = abs(rS - o["rS"][i]); dF = abs(fS - o["fundS"][i])
        worst = max(worst, dL, dS, dF)
        print(f"h={h} entry {ent.date()}  n_elig raw {n} engine {o['n_elig'][i]}  "
              f"long raw {len(L)} engine {o['n_long'][i]}  short raw {len(S)} engine {o['n_short'][i]}  "
              f"rL raw {rL:+.6f} engine {o['rL'][i]:+.6f}  rS raw {rS:+.6f} engine {o['rS'][i]:+.6f}  "
              f"fund raw {fS:+.6f} engine {o['fundS'][i]:+.6f}")
        assert n == o["n_elig"][i] and len(L) == o["n_long"][i] and len(S) == o["n_short"][i]
    print(f"max abs discrepancy over {len(picks)} weeks: {worst:.2e}")
    assert worst < 1e-9
    print("INDEPENDENT ONE-WEEK RE-DERIVATION: PASS")


if __name__ == "__main__":
    main()
