#!/usr/bin/env python
"""
Post-hoc attribution for the BOCD-gated LST/LRT LP overlay.

The headline is a decisive negative.  A negative headline is only useful if it says WHY, and if it
survives the obvious objection "you assumed too much cost".  So this script decomposes the loss and
stress-tests the cost assumptions downwards:

  A1  COST-FREE SIGNAL VALUE (explicitly NOT a headline; the gate forbids a cost-free headline).
      Zero gas, zero slippage.  If the overlay is still negative, the published rule's TIMING is
      what fails on LST/LRT pools, not the cost model.
  A2  LOSS DECOMPOSITION per pool: gas, slippage, and forgone LP value growth while out.
  A3  DIRECT-CALL GAS RE-MEASUREMENT.  The headline sampled gas from every tx that emitted the
      pool's swap event, which sweeps in aggregator/MEV bundles doing many other things.  Here gas
      is re-measured from receipts that look like a DIRECT pool interaction (few logs), which is
      the cheapest honest number, and the overlay is re-run with it.
  A4  ALERT COINCIDENCE.  The headline reports the FIRST alert in the 30 days before each pool's
      worst move.  With hundreds of alert episodes per pool that number is nearly meaningless, so
      this reports the alert RATE and the LAST alert before the move as well.

Run:  python lrt_bocd_gated_lp_cost_attribution.py [path/to/result.json]
"""

from __future__ import annotations

import glob
import importlib.util
import json
import pathlib
import sys

import numpy as np
import pandas as pd

SPEC = importlib.util.spec_from_file_location(
    "cand", str(pathlib.Path(__file__).parent / "paper_candidate_lrt_bocd_depeg_gated_lp.py"))
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)

OUTD = pathlib.Path("D:/market-dynamics-research/research/out")
DATA = pathlib.Path("D:/market-dynamics-research/data/lrt_bocd_lp")


def main() -> None:
    jf = (pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else
          pathlib.Path(sorted(glob.glob(str(OUTD / "lrt_bocd_depeg_gated_lp_*.json")))[-1]))
    R = json.loads(jf.read_text())
    meta = json.loads((DATA / "pool_meta.json").read_text())
    gas_raw = json.loads((DATA / "gas_measured.json").read_text())
    CAL = R["calibration_frozen"]
    grid = pd.read_csv(DATA / "hourly_block_grid.csv")
    gasp = C.stage_d_basefee(grid)
    keys = list(R["per_pool"].keys())
    print(f"attribution for {jf.name}\n")

    gu = {"_tip_ratio": gas_raw.get("_tip_ratio", {"p25": 1.0, "p50": 1.3, "p75": 2.7})}
    for k in ("curve_add", "curve_rm", "curve_swap", "bal_swap", "bal_joinexit"):
        gu[k] = gas_raw[k]
    gu_zero = {"_tip_ratio": {"p25": 0.0, "p50": 0.0, "p75": 0.0}}
    for k in ("curve_add", "curve_rm", "curve_swap", "bal_swap", "bal_joinexit"):
        gu_zero[k] = {"p25": 0.0, "p50": 0.0, "p75": 0.0, "n": 0}

    SC = dict(R.get("cost_scenarios_def", {}))
    typical = {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 1.25, "extra_delay_h": 0}
    nogas = {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 1.25, "extra_delay_h": 0}
    noslip = {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 0.0, "extra_delay_h": 0}
    free = {"gas_pct": "p50", "tip_pct": "p50", "slip_mult": 0.0, "extra_delay_h": 0}

    sers, alerts, AF = {}, {}, {}
    for k in keys:
        s = C.build_series(k, meta, pd.read_csv(DATA / f"hourly_{k}.csv"))
        sers[k] = s
        AF[k] = C.stage_c2_ampfee(k, meta, grid, s["ts"].values)
        alerts[k] = C.bocd_alert(s["z"].values, CAL["hazard"], CAL["mu0"], CAL["kappa0"],
                                 CAL["alpha0"], CAL["beta0"], r0=CAL["r0"])

    def ME(k):
        return {"A": AF[k]["A"].values, "fee": AF[k]["fee"].values,
                "rate_r": AF[k]["rate_r"].values, "rate_x": AF[k]["rate_x"].values,
                "venue": meta[k]["venue"]}

    def run(k, g, sc):
        n = R["per_pool"][k]["notional_ref_250k"]
        return C.simulate(sers[k], alerts[k], CAL["thr"], ME(k), gasp, g, n, sc)

    print("A1/A2  loss decomposition and the COST-FREE signal value "
          "(cost-free is a diagnostic, never a headline)")
    print(f"    {'pool':16s} {'full':>9s} {'no-gas':>9s} {'no-slip':>9s} {'COST-FREE':>10s}"
          f" {'gas%':>7s} {'slip%':>7s} {'forgone%':>9s} {'exits':>6s}")
    rows = {}
    for k in keys:
        n = R["per_pool"][k]["notional_ref_250k"]
        f_ = run(k, gu, typical)
        ng = run(k, gu_zero, nogas)
        ns = run(k, gu, noslip)
        fr = run(k, gu_zero, free)
        gsum = sum(t["gas_ref"] for t in f_["trades"]) / n * 100
        ssum = sum(t["slip_ref"] for t in f_["trades"]) / n * 100
        out = f_["state"] == 0
        vps = sers[k]["vps"].values
        gro = np.log(vps[1:] / vps[:-1])
        forg = float(np.nansum(gro[out[1:]]) * 100)

        def tot(sim):
            return 100.0 * (sim["gated"][-1] / sim["passive"][-1] - 1.0)
        rows[k] = {"full": tot(f_), "no_gas": tot(ng), "no_slip": tot(ns), "cost_free": tot(fr),
                   "gas_pct_of_notional": gsum, "slip_pct_of_notional": ssum,
                   "forgone_lp_growth_pct": forg,
                   "n_exits": sum(1 for t in f_["trades"] if t["kind"] == "exit")}
        print(f"    {k:16s} {tot(f_):+8.2f}% {tot(ng):+8.2f}% {tot(ns):+8.2f}% {tot(fr):+9.2f}%"
              f" {gsum:6.1f}% {ssum:6.1f}% {forg:+8.2f}% {rows[k]['n_exits']:6d}")

    # cost-free panel statistics
    cols = {k: C.daily_diff(sers[k], run(k, gu_zero, free)) for k in keys}
    pf_ = pd.DataFrame(cols)
    ex = R["capacity"].get("$250,000", {}).get("executable_pools", keys)
    ex = [e for e in ex if e in pf_.columns] or keys
    r = pf_[ex].mean(axis=1, skipna=True).dropna()
    sh, pf, ann = C.sharpe_pf(r.values)
    sl, shi, pl, phi = C.block_bootstrap(r.values)
    print(f"\n    COST-FREE panel (diagnostic only): n={r.size} Sharpe={sh:.2f} "
          f"CI[{sl:.2f},{shi:.2f}]  PF={pf:.3f} CI[{pl:.3f},{phi:.3f}]  ann={ann * 100:+.2f}%")
    print(f"    -> the overlay's TIMING is {'value-destroying' if sh < 0 else 'value-adding'} "
          f"before a single cent of cost is charged")

    # ---------------------------------------------------------------- A3 direct-call gas
    print("\nA3  gas re-measured from DIRECT pool interactions only (few-log receipts)")
    m = meta["curve_steth"]
    lg = C.get_logs(m["pool"], meta["head"] - 3_000_000, meta["head"], [C.TOPIC_CURVE_EX])
    txs = list(dict.fromkeys(l["transactionHash"] for l in lg))
    txs = txs[:: max(1, len(txs) // 500)][:500]
    rc = C.rpc_batch([("eth_getTransactionReceipt", [h]) for h in txs])
    direct = [int(x["gasUsed"], 16) for x in rc
              if isinstance(x, dict) and x.get("status") == "0x1" and len(x.get("logs", [])) <= 5]
    if direct:
        p25, p50 = float(np.percentile(direct, 25)), float(np.median(direct))
        print(f"    direct-swap receipts n={len(direct)} of {len(txs)} sampled: "
              f"p25={p25:,.0f} p50={p50:,.0f} gas  (headline used p50="
              f"{gas_raw['curve_swap']['p50']:,.0f})")
        gu_cheap = {kk: dict(vv) for kk, vv in gu.items()}
        gu_cheap["_tip_ratio"] = {"p25": 1.0, "p50": 1.0, "p75": 1.0}
        for kk in ("curve_swap", "bal_swap"):
            gu_cheap[kk] = {"p25": p25, "p50": p25, "p75": p25, "n": len(direct)}
        for kk in ("curve_add", "curve_rm", "bal_joinexit"):
            gu_cheap[kk] = {q: gu[kk]["p25"] for q in ("p25", "p50", "p75")}
        cols = {k: C.daily_diff(sers[k], run(k, gu_cheap, typical)) for k in keys}
        pc = pd.DataFrame(cols)
        rc2 = pc[[e for e in ex if e in pc.columns]].mean(axis=1, skipna=True).dropna()
        sh2, pf2, ann2 = C.sharpe_pf(rc2.values)
        sl2, _, pl2, _ = C.block_bootstrap(rc2.values)
        print(f"    panel with the CHEAPEST defensible gas: Sharpe={sh2:.2f} (CI low {sl2:.2f}), "
              f"PF={pf2:.3f} (CI low {pl2:.3f}), ann={ann2 * 100:+.2f}%")
        print(f"    -> verdict {'UNCHANGED' if (sl2 <= 0 or pl2 <= 1.0) else 'CHANGED'}")

    # ---------------------------------------------------------------- A4 alert coincidence
    print("\nA4  alert rate and coincidence (is a 'lead' informative, or just a frequent alarm?)")
    print(f"    {'pool':16s} {'episodes':>9s} {'per 30d':>8s} {'first lead':>11s} {'last lead':>10s}")
    for k in keys:
        s = sers[k]
        a = alerts[k]
        ep = int(np.sum((a[1:] >= CAL["thr"]) & (a[:-1] < CAL["thr"])))
        days = (s["ts"].values[-1] - s["ts"].values[0]) / 86400.0
        d24 = pd.Series(np.log(s["p"].values)).diff(24).values
        wi = int(np.nanargmin(d24))
        wts = int(s["ts"].values[wi])
        fired = s["ts"].values[a >= CAL["thr"]]
        pre = fired[(fired <= wts) & (fired > wts - 30 * 86400)]
        fl = (wts - pre[0]) / 3600.0 if pre.size else None
        ll = (wts - pre[-1]) / 3600.0 if pre.size else None
        print(f"    {k:16s} {ep:9d} {ep / max(days / 30.0, 1e-9):8.1f} "
              f"{('%.0fh' % fl) if fl is not None else 'none':>11s} "
              f"{('%.0fh' % ll) if ll is not None else 'none':>10s}")

    outp = OUTD / f"lrt_bocd_cost_attribution_{jf.stem.split('_')[-1]}.json"
    outp.write_text(json.dumps({"per_pool": rows,
                                "cost_free_panel": {"sharpe": sh, "sharpe_ci": [sl, shi],
                                                    "pf": pf, "pf_ci": [pl, phi], "ann": ann}},
                               indent=1, default=str))
    print(f"\nwrote {outp}")


if __name__ == "__main__":
    main()
