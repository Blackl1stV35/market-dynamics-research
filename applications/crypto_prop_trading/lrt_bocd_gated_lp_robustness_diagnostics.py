#!/usr/bin/env python
"""
ADVERSARIAL ROBUSTNESS DIAGNOSTICS for the BOCD-gated LST/LRT LP tail-exit overlay.

The headline run reports a decisive NEGATIVE (panel Sharpe ~ -4.4, PF ~ 0.03, every gate FAIL).
A negative that large invites exactly one objection: "you crippled it with a hair-trigger
calibration".  The frozen, causally-clean calibration does fire often (9.4 alerts / 60 quiet days
was the LOWEST false-alarm rate any (hazard, threshold) pair achieved while still detecting both
training depegs).  So this script asks the three questions that decide whether the negative is
real or an artifact:

  A) ZERO-COST SIGNAL TEST.  Strip out ALL slippage and ALL gas.  If the gate still loses to
     always-on passive LP with zero frictions, the signal itself has no tail-avoidance value and
     the verdict has nothing to do with the cost model.  This is the decisive decomposition.

  B) EX-POST BEST-CALIBRATION SWEEP.  Sweep hazard x threshold x K_reentry ON THE TEST PANEL,
     i.e. deliberately cheating with hindsight, and report the BEST achievable panel result.
     This is NOT a rescue attempt and is NOT eligible to be the headline -- it is the opposite:
     if even the best hindsight-tuned configuration fails gates 4 and 7, the negative cannot be
     blamed on the pre-registered calibration point.

  C) $25k TIER -inf DIAGNOSIS.  The headline run printed Sharpe=nan / ann=-inf at the $25k tier.
     Locate the cause and confirm it cannot contaminate the $250k headline.

Nothing here is permitted to change the headline verdict.  Output is a disclosed diagnostic.
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import paper_candidate_lrt_bocd_depeg_gated_lp as M  # noqa: E402

OUT = M.ROOT / "research" / "out"
STAMP = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_LINES: list[str] = []


def log(msg: str = "") -> None:
    print(msg, flush=True)
    LOG_LINES.append(msg)


def report(tag: str, r: pd.Series) -> dict:
    a = np.asarray(r.dropna().values, float)
    sh, pf, ann = M.sharpe_pf(a)
    sl, sh_hi, pl, ph = M.block_bootstrap(a)
    log(f"    {tag:38s} n={a.size:5d}  Sharpe={sh:7.2f} CI[{sl:7.2f},{sh_hi:7.2f}]  "
        f"PF={pf:6.2f} CI[{pl:5.2f},{ph:7.2f}]  ann={ann * 100:7.2f}%  "
        f"gate4={'PASS' if M.gate4(sl, pl) else 'FAIL'} gate7={'PASS' if M.gate7(sl, pl) else 'FAIL'}")
    return {"n": int(a.size), "sharpe": sh, "sharpe_ci": [sl, sh_hi], "pf": pf, "pf_ci": [pl, ph],
            "ann": ann, "gate4": M.gate4(sl, pl), "gate7": M.gate7(sl, pl)}


def main() -> None:
    log("=" * 100)
    log("ADVERSARIAL ROBUSTNESS DIAGNOSTICS -- BOCD-gated LST/LRT LP tail-exit overlay")
    log("=" * 100)

    # ---------------------------------------------------------------- load (all from cache)
    meta = M.stage_a_metadata()
    grid = M.stage_b_grid(meta["head"])
    gas_units_raw = M.stage_d_gas(meta)
    gasp = M.stage_d_basefee(grid)
    gu = {"_tip_ratio": gas_units_raw.get("_tip_ratio",
                                          {"p25": 1.05, "p50": 1.15, "p75": 1.40, "n": 0})}
    for k in ("curve_add", "curve_rm", "curve_swap", "bal_swap", "bal_joinexit"):
        gu[k] = gas_units_raw.get(k, {"p25": 150_000.0, "p50": 220_000.0, "p75": 320_000.0, "n": 0})

    sers, AF = {}, {}
    for key, *_ in M.PANEL:
        raw = M.stage_c_pool(key, meta, grid)
        s = M.build_series(key, meta, raw)
        if s is None:
            continue
        sers[key] = s
        AF[key] = M.stage_c2_ampfee(key, meta, grid, s["ts"].values)
    test_keys = [k for k, *_ in M.PANEL if k in sers]
    log(f"    test panel loaded: {test_keys}")

    def ME(key: str) -> dict:
        return {"A": AF[key]["A"].values, "fee": AF[key]["fee"].values,
                "rate_r": AF[key]["rate_r"].values, "rate_x": AF[key]["rate_x"].values,
                "venue": meta[key]["venue"]}

    ethp = M.ROOT / "data" / "crypto_perpbasis"
    ef = []
    for f in sorted(ethp.glob("ETHUSDT_spot_1h*.csv")):
        dd = pd.read_csv(f)
        if "open_time_ms" in dd.columns and "close" in dd.columns:
            ef.append(pd.DataFrame({"ts": (dd["open_time_ms"] // 1000).astype(np.int64),
                                    "usd": dd["close"].astype(float)}))
    ethser = pd.concat(ef).drop_duplicates("ts").sort_values("ts")

    WSTETH = "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0".lower()
    ref_eth = {}
    for key in test_keys:
        if str(meta[key]["coin_ref"]).lower() == WSTETH:
            b = int(sers[key]["block"].iloc[0])
            w = M.words(M.rpc_batch([M.call(WSTETH, M.SEL["stEthPerToken()"], b)])[0])
            ref_eth[key] = (w[0] / 1e18) if w else 1.15
        else:
            ref_eth[key] = 1.0

    def notional_for(key: str, usd: float) -> float:
        t0 = int(sers[key]["ts"].iloc[0])
        px = float(np.interp(t0, ethser["ts"].values, ethser["usd"].values,
                             left=ethser["usd"].values[0], right=ethser["usd"].values[-1]))
        return usd / (px * ref_eth[key])

    CAL = json.loads((M.DATA / "bocd_calibration_frozen.json").read_text())
    TYP = {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 1.25, "extra_delay_h": 0}
    FREE = {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 0.0, "extra_delay_h": 0}
    gasp_zero = pd.Series(0.0, index=gasp.index)

    def panel_diff(alerts_: dict, thr: float, scen: dict, gp: pd.Series, k_re: int,
                   tier: float = 250_000.0, keys=None) -> pd.Series:
        cols = {}
        for key in (keys or test_keys):
            sim = M.simulate(sers[key], alerts_[key], thr, ME(key), gp, gu,
                             notional_for(key, tier), scen, k_reentry=k_re)
            cols[key] = M.daily_diff(sers[key], sim)
        return pd.DataFrame(cols).mean(axis=1, skipna=True).dropna()

    # ================================================================ A) ZERO-COST SIGNAL TEST
    log("\n[A] ZERO-COST SIGNAL TEST -- frozen calibration, ALL slippage and ALL gas removed")
    log("    If the gate loses with zero frictions, the cost model is not what killed it.")
    al_frozen = {k: M.bocd_alert(sers[k]["z"].values, CAL["hazard"], CAL["mu0"], CAL["kappa0"],
                                 CAL["alpha0"], CAL["beta0"], r0=CAL["r0"]) for k in test_keys}
    res = {}
    res["full_cost_typical"] = report("full-cost (typical)",
                                      panel_diff(al_frozen, CAL["thr"], TYP, gasp, CAL["k_reentry_h"]))
    res["zero_cost"] = report("ZERO-cost (no slip, no gas)",
                              panel_diff(al_frozen, CAL["thr"], FREE, gasp_zero, CAL["k_reentry_h"]))
    res["no_gas_only"] = report("slippage only (gas removed)",
                                panel_diff(al_frozen, CAL["thr"], TYP, gasp_zero, CAL["k_reentry_h"]))
    res["no_slip_only"] = report("gas only (slippage removed)",
                                 panel_diff(al_frozen, CAL["thr"], FREE, gasp, CAL["k_reentry_h"]))

    log("\n    per-pool ZERO-COST total diff (gated minus passive, whole span):")
    zc_pool = {}
    for key in test_keys:
        sim = M.simulate(sers[key], al_frozen[key], CAL["thr"], ME(key), gasp_zero, gu,
                         notional_for(key, 250_000.0), FREE, k_reentry=CAL["k_reentry_h"])
        tot = sim["gated"][-1] / sim["passive"][-1] - 1.0
        n_ex = sum(1 for t in sim["trades"] if t["kind"] == "exit")
        out_frac = float((sim["state"] == 0).mean())
        zc_pool[key] = {"zero_cost_total_diff_pct": tot * 100, "exits": n_ex,
                        "out_frac": out_frac}
        log(f"      {key:16s} exits={n_ex:4d} out={out_frac * 100:5.1f}%  "
            f"zero-cost diff = {tot * 100:+8.2f}%")
    res["zero_cost_per_pool"] = zc_pool

    # ================================================================ B) EX-POST BEST CALIBRATION
    log("\n[B] EX-POST BEST-CALIBRATION SWEEP (hindsight-cheating; NOT eligible as a headline)")
    log("    Purpose: prove the negative is not an artifact of the pre-registered calibration.")
    hazards = [1e-3, 3e-4, 1e-4, 3e-5, 1e-5, 3e-6, 1e-6]
    thrs = [0.30, 0.50, 0.70, 0.80, 0.90, 0.95, 0.99]
    kres = [24, 72, 168]
    al_by_hz = {}
    for hz in hazards:
        al_by_hz[hz] = {k: M.bocd_alert(sers[k]["z"].values, hz, CAL["mu0"], CAL["kappa0"],
                                        CAL["alpha0"], CAL["beta0"], r0=CAL["r0"])
                        for k in test_keys}
        log(f"      BOCD computed for hazard=1/{1 / hz:.0f}")
    sweep = []
    best = None
    for hz in hazards:
        for thr in thrs:
            for k_re in kres:
                d = panel_diff(al_by_hz[hz], thr, TYP, gasp, k_re)
                if d.size < 30:
                    continue
                sh, pf, ann = M.sharpe_pf(np.asarray(d.values, float))
                row = {"hazard": hz, "thr": thr, "k_reentry": k_re, "n": int(d.size),
                       "sharpe": sh, "pf": pf, "ann": ann}
                sweep.append(row)
                if np.isfinite(sh) and (best is None or sh > best["sharpe"]):
                    best = dict(row, series=d)
    sweep_sorted = sorted([r for r in sweep if np.isfinite(r["sharpe"])],
                          key=lambda r: -r["sharpe"])
    log(f"    swept {len(sweep)} (hazard, threshold, K_reentry) combinations, full typical costs")
    log("    top 8 by in-sample-cheating Sharpe:")
    for r in sweep_sorted[:8]:
        log(f"      hazard=1/{1 / r['hazard']:<8.0f} thr={r['thr']:.2f} K={r['k_reentry']:3d}h  "
            f"Sharpe={r['sharpe']:7.2f}  PF={r['pf']:6.3f}  ann={r['ann'] * 100:7.2f}%")
    if best is not None:
        log("\n    FULL bootstrap CI on the BEST hindsight-tuned configuration:")
        res["expost_best"] = report(
            f"best: hz=1/{1 / best['hazard']:.0f} thr={best['thr']:.2f} K={best['k_reentry']}h",
            best["series"])
        res["expost_best_params"] = {k: best[k] for k in ("hazard", "thr", "k_reentry", "sharpe",
                                                          "pf", "ann", "n")}
    res["expost_sweep"] = [{k: v for k, v in r.items() if k != "series"} for r in sweep]
    n_pos = sum(1 for r in sweep if np.isfinite(r["sharpe"]) and r["sharpe"] > 0)
    log(f"    combinations with ANY positive Sharpe: {n_pos} / {len(sweep)}")
    res["expost_n_positive"] = n_pos

    # also: ex-post best with ZERO cost, to bound the very best case conceivable
    log("\n    ex-post best under ZERO cost (upper bound on anything this signal could do):")
    bestz = None
    for hz in hazards:
        for thr in thrs:
            d = panel_diff(al_by_hz[hz], thr, FREE, gasp_zero, 24)
            if d.size < 30:
                continue
            sh, pf, ann = M.sharpe_pf(np.asarray(d.values, float))
            if np.isfinite(sh) and (bestz is None or sh > bestz["sharpe"]):
                bestz = {"hazard": hz, "thr": thr, "sharpe": sh, "pf": pf, "ann": ann, "series": d}
    if bestz is not None:
        res["expost_best_zerocost"] = report(
            f"ZERO-cost best: hz=1/{1 / bestz['hazard']:.0f} thr={bestz['thr']:.2f}", bestz["series"])

    # ================================================================ C) $25k -inf DIAGNOSIS
    log("\n[C] $25k TIER DIAGNOSIS (headline run printed Sharpe=nan / ann=-inf there)")
    for key in test_keys:
        sim = M.simulate(sers[key], al_frozen[key], CAL["thr"], ME(key), gasp, gu,
                         notional_for(key, 25_000.0), TYP, k_reentry=CAL["k_reentry_h"])
        g = sim["gated"]
        nonpos = int(np.sum(g <= 0))
        log(f"      {key:16s} $25k: min gated value = {g.min():.6g} ref-units, "
            f"hours at <=0: {nonpos}, final/initial = {g[-1] / g[0]:.4g}")
        res.setdefault("tier25k", {})[key] = {"min_gated": float(g.min()),
                                              "hours_nonpositive": nonpos,
                                              "final_over_initial": float(g[-1] / g[0])}

    p = OUT / f"lrt_bocd_robustness_diag_{STAMP}.json"
    p.write_text(json.dumps(res, indent=1, default=float))
    (OUT / f"lrt_bocd_robustness_diag_{STAMP}.log").write_text("\n".join(LOG_LINES), encoding="utf-8")
    log(f"\n    written -> {p}")


if __name__ == "__main__":
    main()
