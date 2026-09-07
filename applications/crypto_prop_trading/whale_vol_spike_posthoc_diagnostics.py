"""POST-HOC DIAGNOSTICS for the whale-transfer -> vol-spike candidate.

EVERYTHING IN HERE IS EXPLICITLY *NOT* GATE-ELIGIBLE.  It was written AFTER the
pre-registered arm sweep had already been run and its verdict recorded (DOES NOT CLEAR).
Its purpose is the rigor gate's "a strongly negative result is a reason to check harder,
not to stop checking" clause, plus one loose end the main run's own numbers raised:

  [M1] cost monotonicity audit -- zero < optimistic < typical < pessimistic must hold in
       EVERY arm, or the cost sign is wrong somewhere.
  [M2] the ETH conditional-return lift.  The main run found mean next-day open-to-open
       return of +34.10 bp on predicted-spike days vs +4.94 bp otherwise -- a 29 bp gap
       against a 23.6 bp round trip.  Is that gap statistically real (HAC t-stat), and
       does an UNFILTERED "long on any predicted spike" rule monetise it?  That rule is
       NOT one of the paper's four and was NOT pre-registered, so it can only ever be an
       observation for a follow-up, never a pass.
  [M3] trade-count / power audit -- how thin is the primary arm really.
  [M4] does the classifier's genuine skill (BTC AUC 0.689) concentrate in the whale
       features or the price technicals?  Per-feature standardised logit coefficients
       from a single full-sample fit (descriptive only, deliberately in-sample).

Run:  python whale_vol_spike_posthoc_diagnostics.py
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import paper_candidate_whale_transfer_vol_spike_overlay as W

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results_whale_vol_spike"
OUT: list[str] = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    OUT.append(s)


def hac_t(x: np.ndarray, lags: int = 5) -> float:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = x.size
    m = x.mean()
    e = x - m
    g0 = (e @ e) / n
    v = g0
    for L in range(1, lags + 1):
        g = (e[L:] @ e[:-L]) / n
        v += 2 * (1 - L / (lags + 1)) * g
    return float(m / np.sqrt(v / n)) if v > 0 else float("nan")


def main() -> None:
    say("=" * 96)
    say("POST-HOC DIAGNOSTICS -- NOT GATE-ELIGIBLE, run after the pre-registered verdict was fixed")
    say("=" * 96)
    res = json.loads((RES / "whale_vol_spike_results.json").read_text())
    cm = json.loads(W.COST_JSON.read_text())

    # ---------------------------------------------------------------- [M1]
    say("\n[M1] COST-MONOTONICITY AUDIT (a sign error in the cost block would break this)")
    order = ["zero_cost_DIAGNOSTIC_NOT_GATE_ELIGIBLE", "optimistic", "typical", "pessimistic"]
    bad = 0
    for a in ("btc", "eth"):
        for rule in ("rule2_momentum", "rule3_meanrev", "rule1_blsh", "rule4_bh"):
            vals = []
            for scen in order:
                k = f"{a}|{rule}|full|logit|baserate|spot|{scen}|h0|flat"
                vals.append(res["arms"][k]["total_net"])
            ok = all(vals[i] >= vals[i + 1] - 1e-12 for i in range(3))
            bad += 0 if ok else 1
            say(f"  {a} {rule:16s} net: " + "  ".join(f"{v:+.4f}" for v in vals) +
                f"   monotone_decreasing={ok}")
    say(f"  -> violations: {bad}/8  {'PASS' if bad == 0 else 'FAIL -- COST SIGN BUG'}")

    # ---------------------------------------------------------------- panels / preds
    panels = {a: W.build_panel(a, s) for a, s in W.ASSETS.items()}
    tds, preds = {}, {}
    for a, pan in panels.items():
        td = pan.loc[W.TRADE_START:W.TRADE_END].index
        td = td[pan["ret_oo"].reindex(td).notna()]
        tds[a] = td
        preds[a] = W.walk_forward_pred(pan, W.FEAT_FULL, "logit", td)

    # ---------------------------------------------------------------- [M2]
    say("\n[M2] IS THE CONDITIONAL-RETURN LIFT REAL, AND DOES AN UNFILTERED RULE MONETISE IT?")
    say("     (the unfiltered 'long on ANY predicted spike' rule is NOT one of the paper's four")
    say("      and was NOT pre-registered -- reported as an observation, never as a pass)")
    m2 = {}
    for a, pan in panels.items():
        td, pv = tds[a], preds[a]
        roo = pan["ret_oo"].reindex(td).values.astype(float)
        pr = pv["pred"].fillna(0).values.astype(bool)
        lift = np.nanmean(roo[pr]) - np.nanmean(roo[~pr])
        t_sig = hac_t(roo[pr])
        # difference-in-means HAC t via a dummy regression residual proxy
        d = np.where(pr, 1.0, 0.0)
        d = d - d.mean()
        t_diff = hac_t(d * (roo - np.nanmean(roo)) / max(d.std(), 1e-12))
        c_t, _ = W.cost_oneway(W.ASSETS[a], "spot", "typical", cm)
        w = pd.Series(np.where(pr, 1.0, 0.0), index=td)
        sim = W.simulate(w, pan["ret_oo"].reindex(td), c_t)
        st = W.mbb_ci(sim["net"].values)
        st["by_year"] = W.by_year(sim["net"].values, td)
        clears = W.clears_gate(st)
        yrs = {y: v["total"] for y, v in st["by_year"].items()}
        best = max(yrs, key=yrs.get)
        st_db = W.mbb_ci(sim["net"].values[td.year != best])
        say(f"  {a.upper()}: signal days={int(pr.sum())}  mean ret|signal={np.nanmean(roo[pr])*1e4:+7.2f} bp "
            f"(HAC t={t_sig:+.2f})  lift over non-signal={lift*1e4:+7.2f} bp (HAC t_diff={t_diff:+.2f})")
        say(f"         vs typical round-trip cost {2*c_t*1e4:.2f} bp; "
            f"per-position-day cost drag = {2*c_t/1*1e4:.2f} bp")
        say(f"         UNFILTERED arm: Sharpe={st['sharpe_point']:+.3f} "
            f"CI[{st['sharpe_lo']:+.3f},{st['sharpe_hi']:+.3f}]  PF={st['pf_point']:.3f} "
            f"CI[{st['pf_lo']:.3f},{st['pf_hi']:.3f}]  entries="
            f"{int(((sim['w']>0)&(sim['w'].shift(1).fillna(0)==0)).sum())}  "
            f"-> gate4 {'PASS' if clears else 'FAIL'}")
        say(f"         drop-best-year ({best}): Sharpe CIlo={st_db['sharpe_lo']:+.3f} "
            f"PF CIlo={st_db['pf_lo']:.3f} -> gate5 "
            f"{'PASS' if W.clears_gate(st_db) else 'FAIL'}")
        say("         by year: " + "  ".join(f"{y}:{v['total']:+.3f}"
                                             for y, v in st["by_year"].items()))
        m2[a] = dict(mean_signal_bp=float(np.nanmean(roo[pr]) * 1e4), lift_bp=float(lift * 1e4),
                     hac_t_signal=t_sig, hac_t_diff=t_diff,
                     unfiltered_sharpe=st["sharpe_point"], unfiltered_sharpe_lo=st["sharpe_lo"],
                     unfiltered_pf=st["pf_point"], unfiltered_pf_lo=st["pf_lo"],
                     gate4=bool(clears), gate5=bool(W.clears_gate(st_db)))

    # ---------------------------------------------------------------- [M3]
    say("\n[M3] STATISTICAL-POWER AUDIT of the pre-registered primary arm")
    for a in W.ASSETS:
        k = f"{a}|rule2_momentum|full|logit|baserate|spot|typical|h0|flat"
        st = res["arms"][k]
        n_e = st["n_entries"]
        say(f"  {a.upper()}: {n_e:.0f} entries / {st['n_position_days']:.0f} position-days over "
            f"2037 calendar days ({st['n_position_days']/2037:.1%} time in market)")
        say(f"         gross={st['total_gross']:+.4f}  cost={st['total_cost']:.4f}  "
            f"net={st['total_net']:+.4f}  -- costs consumed "
            f"{abs(st['total_cost'])/max(abs(st['total_gross']),1e-9):.0%} of |gross|")
        say(f"         thinnest year had {min(v['n_trades_days'] for v in st['by_year'].values())} "
            f"position-days -- per-year Sharpe figures at that count are near-meaningless")

    # ---------------------------------------------------------------- [M4]
    say("\n[M4] WHERE DOES THE CLASSIFIER'S SKILL COME FROM? (in-sample descriptive fit, NOT a test)")
    m4 = {}
    for a, pan in panels.items():
        X = pan[W.FEAT_FULL].astype(float)
        y = pan["spike"].shift(-1)
        m = np.isfinite(X.values).all(axis=1) & np.isfinite(y.values)
        Xv, yv = X.values[m], y.values[m]
        mu, sd = Xv.mean(0), np.where(Xv.std(0) > 0, Xv.std(0), 1)
        lr = LogisticRegression(C=1.0, max_iter=2000).fit((Xv - mu) / sd, yv)
        co = dict(sorted(zip(W.FEAT_FULL, lr.coef_[0]), key=lambda kv: -abs(kv[1])))
        m4[a] = {k: float(v) for k, v in co.items()}
        say(f"  {a.upper()} standardised |coef| ranking:")
        for k2, v2 in co.items():
            tag = "TECH " if k2 in W.FEAT_TECHONLY else "WHALE"
            say(f"      {tag} {k2:22s} {v2:+.4f}")
    say("\n  NOTE: the pre-registered ablation in the main run is the decisive one, not this fit --")
    say("  techonly (NO whale data) beat the full feature set on BOTH assets, and the [J] null")
    say("  control put the real whale features at the 20th/40th percentile of a whale-feature")
    say("  block-shuffle null.  Both say the whale data contributes nothing tradeable here.")

    (RES / "posthoc_diagnostics.json").write_text(
        json.dumps(dict(M1_cost_monotonicity_violations=bad, M2=m2, M4_coefs=m4),
                   indent=1, default=str), encoding="utf-8")
    (RES / "posthoc_diagnostics_log.txt").write_text("\n".join(OUT), encoding="utf-8")
    say(f"\nwrote {RES/'posthoc_diagnostics.json'}")


if __name__ == "__main__":
    main()
