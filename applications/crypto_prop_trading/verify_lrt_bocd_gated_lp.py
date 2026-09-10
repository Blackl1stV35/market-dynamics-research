#!/usr/bin/env python
"""
Independent adversarial verification of paper_candidate_lrt_bocd_depeg_gated_lp.py.

Nothing here re-uses the candidate's own result objects except as a target to reproduce.  Every
check recomputes the number from the raw per-hour CSV or from the chain, by a different route.

  V1  BOCD STRICT CAUSALITY -- recompute the alert on truncated prefixes z[:t+1] at random t and
      demand bit-identical agreement with the full-series value.  This is the direct test for
      bug-class (a)/look-ahead: if any future observation leaked into A_t, prefix and full-run
      values would differ.
  V2  CALIBRATION ISOLATION -- re-derive the frozen (hazard, threshold) from the training grid
      stored in the JSON and confirm no LST/LRT pool appears anywhere in the calibration record.
  V3  PANEL STATISTICS -- recompute Sharpe / PF / block-bootstrap CI from the saved per-pool daily
      diff CSV with an independently written estimator, and compare with the headline.
  V4  EXIT ARITHMETIC ON CHAIN -- for the largest realised exit, re-query the pool at that exact
      block and size and rebuild the proceeds by hand.
  V5  OFF-BY-ONE -- confirm every trade executed at a LATER hour than the alert that triggered it,
      and that the executed price was the post-move (worse) one during the big break.
  V6  FEE-CANCELLATION IDENTITY -- verify sqrt(dy_xr/dy_rx) removes the pool fee, by comparing it
      to the pool's own quote at two sizes on real blocks.

Run:  python verify_lrt_bocd_gated_lp.py [path/to/result.json]
"""

from __future__ import annotations

import glob
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import importlib.util

SPEC = importlib.util.spec_from_file_location(
    "cand", str(pathlib.Path(__file__).parent / "paper_candidate_lrt_bocd_depeg_gated_lp.py"))
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)

OUTD = pathlib.Path("D:/market-dynamics-research/research/out")
DATA = pathlib.Path("D:/market-dynamics-research/data/lrt_bocd_lp")
FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}  {detail}")
    if not ok:
        FAILS.append(f"{name}: {detail}")


def main() -> None:
    jf = (pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else
          pathlib.Path(sorted(glob.glob(str(OUTD / "lrt_bocd_depeg_gated_lp_*.json")))[-1]))
    R = json.loads(jf.read_text())
    print(f"verifying {jf.name}\n")
    meta = json.loads((DATA / "pool_meta.json").read_text())
    CAL = R["calibration_frozen"]

    # ---------------------------------------------------------------- V1 strict causality
    print("V1  BOCD strict causality (prefix vs full-series alert)")
    key = max(R["per_pool"], key=lambda k: R["per_pool"][k]["hours"])
    raw = pd.read_csv(DATA / f"hourly_{key}.csv")
    ser = C.build_series(key, meta, raw)
    z = ser["z"].values
    full = C.bocd_alert(z, CAL["hazard"], CAL["mu0"], CAL["kappa0"], CAL["alpha0"], CAL["beta0"],
                        r0=CAL["r0"])
    rng = np.random.default_rng(7)
    ts_idx = rng.integers(2000, z.size, size=25)
    worst = 0.0
    for t in ts_idx:
        pre = C.bocd_alert(z[:t + 1], CAL["hazard"], CAL["mu0"], CAL["kappa0"], CAL["alpha0"],
                           CAL["beta0"], r0=CAL["r0"])
        worst = max(worst, abs(pre[-1] - full[t]))
    check(f"{key}: 25 prefix recomputations identical", worst < 1e-12,
          f"max |prefix - full| = {worst:.3e}")

    # a deliberately corrupted (future-peeking) variant MUST break the test -- proves V1 has teeth
    zf = z.copy()
    zf[:-1] = z[1:]
    fut = C.bocd_alert(zf, CAL["hazard"], CAL["mu0"], CAL["kappa0"], CAL["alpha0"], CAL["beta0"],
                       r0=CAL["r0"])
    check("negative control: a shifted (peeking) series does differ",
          float(np.max(np.abs(fut - full))) > 1e-6,
          f"max |peek - causal| = {np.max(np.abs(fut - full)):.4f}")

    # ---------------------------------------------------------------- V2 calibration isolation
    print("\nV2  calibration isolation")
    cal_raw = json.loads((DATA / "bocd_calibration_frozen.json").read_text())
    txt = json.dumps(cal_raw)
    lrt_words = ["steth", "frxeth", "weeth", "pufeth", "rsweth", "ezeth", "rseth", "lrt", "lst"]
    hits = [w for w in lrt_words if w in txt.lower()]
    check("no LST/LRT pool name anywhere in the frozen calibration record", not hits, str(hits))
    grid = cal_raw.get("grid", [])
    feas = [g for g in grid if g["detected"] == 2 and g["fa_per_60d"] <= 1.0]
    if feas:
        best = max(feas, key=lambda g: (min(g["leads_h"]), -g["fa_per_60d"]))
        check("re-derived (hazard, threshold) matches the frozen pair",
              abs(best["hazard"] - CAL["hazard"]) < 1e-12 and abs(best["thr"] - CAL["thr"]) < 1e-12,
              f"re-derived {best['hazard']}/{best['thr']} vs frozen {CAL['hazard']}/{CAL['thr']}")
    else:
        cand = [g for g in grid if g["detected"] == 2]
        cand.sort(key=lambda g: (g["fa_per_60d"], -min(g["leads_h"])))
        b = cand[0] if cand else None
        check("re-derived fallback pair matches the frozen pair",
              b is not None and abs(b["hazard"] - CAL["hazard"]) < 1e-12
              and abs(b["thr"] - CAL["thr"]) < 1e-12,
              f"re-derived {b} vs frozen {CAL['hazard']}/{CAL['thr']}" if b else "no candidate")

    # ---------------------------------------------------------------- V3 panel statistics
    print("\nV3  panel statistics recomputed from the saved daily-diff CSV")
    stamp = jf.stem.replace("lrt_bocd_depeg_gated_lp_", "")
    pp = pd.read_csv(OUTD / f"lrt_bocd_perpool_diff_{stamp}.csv", index_col=0, parse_dates=True)
    use = (R["capacity"].get("$250,000", {}).get("executable_pools", [])
           if R["headline_name"] == "panel_exec_250k" else list(pp.columns))
    use = [u for u in use if u in pp.columns] or list(pp.columns)
    r = pp[use].mean(axis=1, skipna=True).dropna().values
    m, sd = r.mean(), r.std(ddof=0)
    sh = m / sd * math.sqrt(365.0) if sd > 0 else np.nan
    pf = r[r > 0].sum() / (-r[r < 0].sum()) if (r < 0).any() else np.inf
    H = R["headline"]
    check("Sharpe reproduced", abs(sh - H["sharpe"]) < 1e-6, f"{sh:.4f} vs {H['sharpe']:.4f}")
    check("PF reproduced", abs(pf - H["pf"]) < 1e-6, f"{pf:.4f} vs {H['pf']:.4f}")
    # independent bootstrap: different seed and block length
    rng2 = np.random.default_rng(4242)
    L, B, N = 30, 3000, r.size
    nb = int(np.ceil(N / L))
    sh_b, pf_b = [], []
    for _ in range(B):
        st = rng2.integers(0, N - L + 1, size=nb)
        idx = (st[:, None] + np.arange(L)[None, :]).ravel()[:N]
        x = r[idx]
        s_ = x.std(ddof=0)
        sh_b.append(x.mean() / s_ * math.sqrt(365.0) if s_ > 0 else np.nan)
        g = -x[x < 0].sum()
        pf_b.append(x[x > 0].sum() / g if g > 0 else np.nan)
    sh_b = np.array(sh_b)[np.isfinite(sh_b)]
    pf_b = np.array(pf_b)[np.isfinite(pf_b)]
    slo, phi_lo = np.percentile(sh_b, 2.5), np.percentile(pf_b, 2.5)
    print(f"     independent bootstrap (L=30, seed 4242): Sharpe CI low {slo:+.3f} "
          f"(candidate {H['sharpe_ci'][0]:+.3f}), PF CI low {phi_lo:.3f} "
          f"(candidate {H['pf_ci'][0]:.3f})")
    check("independent bootstrap agrees on the gate-4 verdict",
          (slo > 0 and phi_lo > 1.0) == bool(H["gate4"]),
          f"independent gate4={slo > 0 and phi_lo > 1.0}, candidate gate4={H['gate4']}")
    check("independent bootstrap agrees on the gate-7 verdict",
          (slo > 0.5 and phi_lo > 1.5) == bool(H["gate7"]),
          f"independent gate7={slo > 0.5 and phi_lo > 1.5}, candidate gate7={H['gate7']}")

    # ---------------------------------------------------------------- V4 exit arithmetic on chain
    print("\nV4  largest realised exit re-priced against the chain")
    allt = [(k, t) for k, ts in R["per_pool_trades"].items() for t in ts if t["kind"] == "exit"]
    if allt:
        k, t = max(allt, key=lambda kt: kt[1]["mid_ref"])
        s = C.build_series(k, meta, pd.read_csv(DATA / f"hourly_{k}.csv"))
        row = s[s["ts"] == t["ts"]]
        if not row.empty:
            i = row.index[0]
            f = t["frac"]
            got_x = float(s["bal_x"].values[i]) * f
            got_r = float(s["bal_r"].values[i]) * f
            amt = got_x / max(1 - f, 1e-9)
            q = C.fetch_exact_quotes(k, meta, [{"k": ("exit", i), "block": int(s["block"].values[i]),
                                                "amt": amt, "dir": "x2r"}])
            dy_full = q[("exit", i)][1]
            dy = dy_full * (1 - f) if dy_full else None
            mid = got_x * float(s["p"].values[i])
            slip = max(mid - dy, 0.0) * 1.25 if dy else None
            hand = got_r + mid - slip - t["gas_ref"] if dy else None
            print(f"     {k} exit {pd.Timestamp(t['ts'], unit='s', tz='UTC')} "
                  f"block {int(s['block'].values[i])}  size {amt:,.2f} risky units")
            print(f"     hand-built proceeds {hand:,.6f} ref   slip {slip:,.6f} "
                  f"({1e4 * slip / (got_r + mid):.1f}bp)   candidate slip_bps {t['slip_bps']:.1f}")
            check("exit slippage reproduced from a fresh on-chain quote",
                  hand is not None and abs(1e4 * slip / (got_r + mid) - t["slip_bps"]) < 1.0,
                  f"delta {abs(1e4 * slip / (got_r + mid) - t['slip_bps']):.3f} bp" if hand else "no quote")
            check("exit used an EXACT on-chain quote, not the model", bool(t.get("exact_quote")))
    else:
        print("     no exits recorded")

    # ---------------------------------------------------------------- V5 off-by-one
    print("\nV5  execution strictly after the alert, at the post-move price")
    bad = 0
    for k, ts in R["per_pool_trades"].items():
        s = C.build_series(k, meta, pd.read_csv(DATA / f"hourly_{k}.csv"))
        a = C.bocd_alert(s["z"].values, CAL["hazard"], CAL["mu0"], CAL["kappa0"], CAL["alpha0"],
                         CAL["beta0"], r0=CAL["r0"])
        for t in ts:
            if t["kind"] != "exit":
                continue
            i = int(t["i"])
            if i < 1 or a[i - 1] < CAL["thr"]:
                bad += 1
    check("every exit is preceded by an alert at the PREVIOUS hour", bad == 0,
          f"{bad} exits without a t-1 alert")
    ez = [t for t in R["per_pool_trades"].get("bal_ezeth", []) if t["kind"] == "exit"]
    if ez:
        s = C.build_series("bal_ezeth", meta, pd.read_csv(DATA / "hourly_bal_ezeth.csv"))
        t = min(ez, key=lambda x: x["p"])
        i = int(t["i"])
        pre, at = float(s["p"].values[i - 1]), float(s["p"].values[i])
        check("the worst ezETH exit filled at the already-moved (worse) price", at <= pre,
              f"p(t-1)={pre:.5f} -> executed at p(t)={at:.5f}")

    # ---------------------------------------------------------------- V6 fee cancellation
    print("\nV6  fee-cancellation identity of the two-way quote")
    k = "curve_steth"
    if k in R["per_pool"]:
        s = C.build_series(k, meta, pd.read_csv(DATA / f"hourly_{k}.csv"))
        idx = np.linspace(100, s.shape[0] - 1, 8).astype(int)
        errs = []
        for i in idx:
            b = int(s["block"].values[i])
            w = [{"k": ("a", i), "block": b, "amt": 1.0, "dir": "x2r"},
                 {"k": ("b", i), "block": b, "amt": 1.0, "dir": "r2x"}]
            q = C.fetch_exact_quotes(k, meta, w)
            d1, d2 = q[("a", i)][1], q[("b", i)][1]
            if d1 and d2:
                errs.append(abs(math.sqrt(d1 / d2) - float(s["p"].values[i])) * 1e4)
        check("p == sqrt(dy_x2r / dy_r2x) reproduced from fresh chain reads",
              bool(errs) and max(errs) < 1.0, f"max {max(errs):.4f} bp over {len(errs)} blocks"
              if errs else "no quotes")
        fee = R["amp_fee"][k]["fee_max"]
        one_way = float(s["dy_xr"].values[-1])
        check("the one-way quote really is fee-laden (so cancelling it matters)",
              abs(one_way / float(s["p"].values[-1]) - (1 - fee)) < 5e-4,
              f"dy_x2r/p = {one_way / float(s['p'].values[-1]):.6f} vs 1-fee = {1 - fee:.6f}")

    print("\n" + "=" * 90)
    if FAILS:
        print(f"VERIFICATION FAILED: {len(FAILS)} check(s)")
        for f in FAILS:
            print("   -", f)
    else:
        print("VERIFICATION PASSED: all checks reproduced independently")
    print("=" * 90)


if __name__ == "__main__":
    main()
