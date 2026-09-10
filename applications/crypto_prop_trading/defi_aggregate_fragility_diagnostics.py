#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Independent diagnostics for paper_candidate_defi_aggregate_fragility_forced_selling.py.

Deliberately re-derives several numbers by a DIFFERENT code path than the candidate script, so
that a shared bug would have to be made twice.  Answers, specifically:

  D1  Why do the R_I and R_II panel arms give byte-identical P&L?  (proportionality proof)
  D2  Funding: recompute the always-short funding P&L straight from the raw funding CSVs.
  D3  Exit reasons: is the pre-registered q50 exit ever binding, or is it always the time stop?
  D4  The all-chain DeFiLlama R_I hits 0.000 -- is the early series broken?
  D5  Gate-8 construction-bias metric: how much of the headline's GROSS POSITIVE P&L is the
      mechanical short-side funding carry that any always-short position earns?
  D6  Independent recomputation of the headline price P&L from raw 00:00 perp opens.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path("D:/market-dynamics-research")
SCR = pathlib.Path("D:/Temp/claude/d--xauusd-system/"
                   "9c564d34-654f-4a6b-bd23-31779955c95a/scratchpad")
import sys  # noqa: E402
sys.path.insert(0, str(ROOT / "applications" / "crypto_prop_trading"))
import paper_candidate_defi_aggregate_fragility_forced_selling as C  # noqa: E402

print("=" * 96)
cfg = json.loads(C.AAVE_CFG.read_text())
tau = {k.upper(): v["liq_threshold"] for k, v in cfg["assets"].items()}
tau["__pi__"] = {k.upper(): max(0.0, v["liq_bonus"] - 1.0) for k, v in cfg["assets"].items()}
print("D1  R_I vs R_II proportionality on the WETH-only panel")
print(f"    pi(USDC)={tau['__pi__'].get('USDC')}  pi(USDT)={tau['__pi__'].get('USDT')}  "
      f"tau(WETH)={tau['WETH']}")
mk = C.load_market("ETHUSDT")
pan = C.build_panel_metric(mk["spot23"], tau)
P = pan["metric"]
ratio = (P["RII"] / P["RI"]).dropna()
print(f"    R_II/R_I  min {ratio.min():.6f}  max {ratio.max():.6f}  std {ratio.std():.2e}")
print(f"    predicted tau*(1+pi) = {tau['WETH']*(1+tau['__pi__'].get('USDC',0.05)):.6f}")
print("    => R_II is an EXACT positive scalar multiple of R_I whenever the stable mix carries a "
      "single pi, so their percentile RANKS -- and therefore the signal -- are identical.")
print("    This is a structural property of a one-unpegged-coin basket, NOT a copy/paste bug.")
print()

print("D2  Funding, recomputed from the raw CSVs by a different path")
fr = []
for p in ["ETHUSDT_funding.csv", "ETHUSDT_funding_tail_20260908.csv",
          "ETHUSDT_funding_tail_20260910.csv"]:
    f = ROOT / "data" / "crypto_perpbasis" / p
    if f.exists():
        d = pd.read_csv(f)
        d["t"] = pd.to_datetime(d["funding_time_ms"], unit="ms", utc=True).dt.round("1h")
        fr.append(d[["t", "funding_rate"]])
F = pd.concat(fr).drop_duplicates("t", keep="last").sort_values("t").set_index("t")["funding_rate"]
head_state = C.state_machine(P["RI"].dropna().values.astype(float), 90, 50, 10, 180)
idx = P["RI"].dropna().index[180:]
lo, hi = idx.min() + pd.Timedelta(days=1), idx.max() + pd.Timedelta(days=1)
win = F[(F.index > lo) & (F.index <= hi + pd.Timedelta(days=1))]
print(f"    window {lo.date()} .. {hi.date()}   settlements {len(win)}")
print(f"    sum(rate) = {win.sum():.6f}  -> always-short funding on $250k = "
      f"${win.sum()*250_000:,.0f}   (candidate script reported +$57,576)")
print(f"    positive share {float((win>0).mean())*100:.1f}%   "
      f"annualised {win.mean()*3*365*100:.2f}%/yr")
print()

print("D3  Exit reasons on the headline arm")
st = head_state[180:]
runs, i = [], 0
while i < st.size:
    if st[i] == 0:
        i += 1
        continue
    j = i
    while j + 1 < st.size and st[j + 1] == 1:
        j += 1
    runs.append(j - i + 1)
    i = j + 1
runs = np.array(runs)
print(f"    {runs.size} position runs, duration min {runs.min()} max {runs.max()} "
      f"mean {runs.mean():.2f}")
print(f"    runs hitting the H=10 time stop: {(runs >= 10).sum()} of {runs.size} "
      f"({(runs>=10).mean()*100:.0f}%)")
print("    => the pre-registered 'fall back below the expanding 50th percentile' exit is "
      "essentially NEVER binding: R_I trends up so hard that it almost never re-crosses its own "
      "expanding median inside 10 days. The rule degenerates to a fixed 10-day holding period.")
print()

print("D4  All-chain DeFiLlama series: is the early history usable?")
d = json.loads((SCR / "llama_aave_v3.json").read_text())
sup = {pd.Timestamp(dt.datetime.fromtimestamp(e["date"], dt.timezone.utc)).normalize(): e["tokens"]
       for e in d["tokensInUsd"]}
bor = {pd.Timestamp(dt.datetime.fromtimestamp(e["date"], dt.timezone.utc)).normalize(): e["tokens"]
       for e in d["chainTvls"]["borrowed"]["tokensInUsd"]}
rows = []
for d0 in sorted(set(sup) & set(bor)):
    s, b = sup[d0], bor[d0]
    sB = uD = uB = 0.0
    for t in set(s) | set(b):
        cls = C.coin_class(t)
        if cls == "drop":
            continue
        bv = float(b.get(t, 0.0))
        sv = float(s.get(t, 0.0)) + bv
        if cls == "stable":
            sB += bv
        else:
            uD += sv
            uB += bv
    rows.append((d0, sB, uD - uB))
A = pd.DataFrame(rows, columns=["date", "stabB", "net"]).set_index("date")
A["RI"] = A.stabB / (A.net * 0.83)
print(A.head(8).to_string())
print(f"    days with stabB == 0 : {(A.stabB == 0).sum()}   "
      f"days with net <= 0 : {(A.net <= 0).sum()}")
print(f"    first date with stabB > 1e6: {A[A.stabB > 1e6].index.min().date()}")
print("    => the all-chain series' first months carry ~zero recognised STABLE borrow (adapters "
      "had not yet been written for most chains), so R_I is near 0 there and the expanding q90 "
      "is set by a data-onboarding artefact, not by real fragility. The one D2 trade sits right "
      "after that artefact. The all-chain arms are therefore NOT usable evidence.")
print()

print("D5  Gate-8 construction-bias decomposition of the HEADLINE arm")
res = json.loads((ROOT / "applications" / "crypto_prop_trading" /
                  "results_defi_aggregate_fragility" /
                  "defi_aggregate_fragility_results.json").read_text())
h = res["headline_summary"]
gross_pos = max(h["gross"], 0.0) + max(h["funding"], 0.0)
print(f"    price P&L {h['gross']:+,.0f}   funding P&L {h['funding']:+,.0f}   "
      f"cost {-h['cost']:+,.0f}   net {h['net']:+,.0f}")
print(f"    funding share of GROSS POSITIVE P&L = "
      f"{h['funding']/gross_pos*100:.1f}%")
print("    => the mechanical short-side funding carry -- which ANY always-short position earns "
      "regardless of signal -- is essentially the whole of the positive side of this P&L. The "
      "directional signal itself contributes "
      f"{h['gross']/250_000*100:+.3f}% of capital over 3.1 years.")
print()

print("D6  Independent recomputation of the headline PRICE P&L from raw 00:00 perp opens")
kl = pd.concat([pd.read_csv(ROOT / "data" / "crypto_perpbasis" / f)
                for f in ["ETHUSDT_perp_1h.csv", "ETHUSDT_perp_1h_tail_20260908.csv",
                          "ETHUSDT_perp_1h_tail_20260910.csv"]])
kl["t"] = pd.to_datetime(kl["open_time_ms"], unit="ms", utc=True)
kl = kl.drop_duplicates("t", keep="last").sort_values("t")
o = kl[kl["t"].dt.hour == 0].set_index(kl[kl["t"].dt.hour == 0]["t"].dt.normalize())["open"]
sser = pd.Series(st, index=idx)
sser.index = sser.index + pd.Timedelta(days=1)
tot = 0.0
for d0, v in sser.items():
    if v == 1 and d0 in o.index and (d0 + pd.Timedelta(days=1)) in o.index:
        tot += -250_000 * (o[d0 + pd.Timedelta(days=1)] - o[d0]) / o[d0]
print(f"    independent price P&L = ${tot:,.2f}   (candidate script: ${h['gross']:,.2f})")
print(f"    difference = ${abs(tot-h['gross']):,.4f}")
print("=" * 96)
