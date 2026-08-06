"""The thirteen pre-registered robustness arms (section 10).

"Reported always; cannot upgrade any verdict" -- and here there is no verdict to
upgrade, because section 9.2 forbids one on a one-instrument panel.  Two arms turn out
to be vacuous on this sample and that is reported rather than quietly skipped
(arm 8's FTX window and arm 13's relaxed panel).

A clearly-labelled block at the end goes BEYOND the pre-registration: the same
backtest on the four panel members that fail a 15-minute gate.  It exists because
the diagnostics raise a question -- is the held-out collapse of the basis's own
scale specific to DOGEUSDT? -- that no DOGEUSDT-only statistic can answer.  It is
not part of any pre-registered read-out and no decision depends on it.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import p7_pb_lib as L                                               # noqa: E402
import pb_engine as PB                                              # noqa: E402


def curve(bar):
    f = PB.fit_curve(bar, L.T_GRID)
    return dict(slope=f["slope"], intercept=f["intercept"], a_hat=f["a_hat"])


def summarise(g, ss, T_grid=None, tag=""):
    T_grid = T_grid or L.T_GRID
    r = (g["full"]["price_pnl"] - g["full"]["cost"]) / ss
    bar = r.mean(axis=0)
    f = PB.fit_curve(bar, T_grid)
    return dict(tag=tag, rho_bar=bar.tolist(),
                spans_positive=int(np.sum(bar > 0)),
                slope=f["slope"], intercept=f["intercept"], a_hat=f["a_hat"],
                reversals_per_tau=g["full"]["reversals"].mean(axis=0).tolist(),
                frac_in_market=g["full"]["frac_in_market"].mean(axis=0).tolist(),
                n_anchors=int(r.shape[0]))


def main():
    fz = L.frozen()
    ss = fz["screen15"]["s_bp"] * 1e-4
    ct = L.CTILDE_T2
    d = L.load()
    smp = L.sample(d, "heldout")
    out = {"reference": None, "arms": {}}
    g0, anc0 = L.run_case(smp, ct)
    out["reference"] = summarise(g0, ss, tag="primary 15m, tau=17280, lag=1, moment")

    # ---- arm 1: other sampling frequencies
    for freq in ("1h", "5m"):
        try:
            dd = L.load(L.SYMBOL, freq)
        except Exception as e:                                    # noqa: BLE001
            out["arms"][f"1_freq_{freq}"] = {"skipped": str(e)}
            continue
        des = L.design(freq)
        sf = L.sample(dd, "heldout")
        scr = L.sample(dd, "screen")
        ssf = float(scr["x"].std(ddof=1))
        g, anc = L.run_case(sf, ct, T_grid=des["T_grid"], tau=des["tau"],
                            step=des["step"], variants=("full",))
        r = summarise(g, ssf, des["T_grid"], tag=f"Delta={freq}")
        r["s_screen_bp"] = ssf * 1e4
        r["kappa_eff_screen"] = float(L.kappa_eff(scr["x"], 168 * L.BARS_PER_HOUR[freq]))
        r["n_bars_total"] = int(dd["x"].size)
        out["arms"][f"1_freq_{freq}"] = r

    # ---- arm 2: evaluation horizon
    for m, tag in ((0.5, "tau_half"), (2.0, "tau_double")):
        tau = int(L.TAU * m)
        g, _ = L.run_case(smp, ct, tau=tau, variants=("full",))
        out["arms"][f"2_{tag}"] = summarise(g, ss, tag=f"tau={tau}")

    # ---- arm 3: exact Gaussian AR(1) MLE estimator + the Lemma 2 spec test
    g, _ = L.run_case(smp, ct, fitter="mle", variants=("full",))
    out["arms"]["3_mle_estimator"] = summarise(g, ss, tag="estimator=AR(1) MLE")

    # ---- arm 4: execution lag
    for lag in (0, 2):
        g, _ = L.run_case(smp, ct, lag=lag, variants=("full",))
        out["arms"][f"4_lag{lag}"] = summarise(g, ss, tag=f"lag={lag}")

    # ---- arm 5: cost arms -- computed in p7_pb_main.py, cross-referenced here
    out["arms"]["5_cost_arms"] = {"see": "pb_primary.json -> arms"}

    # ---- arm 6: replication on the screening 40 %
    scr = L.sample(d, "screen")
    g, ancs = L.run_case(scr, ct, variants=("full",))
    out["arms"]["6_screening_replication"] = summarise(
        g, ss, tag="screening 40 % replication")

    # ---- arm 7: anchor step
    for st, tag in ((336, "step_half"), (1344, "step_double")):
        g, _ = L.run_case(smp, ct, step=st, variants=("full",))
        out["arms"][f"7_{tag}"] = summarise(g, ss, tag=f"step={st}")

    # ---- arm 8: era split, and the 2022 H2 (FTX) exclusion
    anc = L.anchors(smp["n"])
    mid = anc.size // 2
    for tag, aa in (("era_early", anc[:mid]), ("era_late", anc[mid:])):
        g, _ = L.run_case(smp, ct, anc=aa, variants=("full",))
        out["arms"][f"8_{tag}"] = summarise(g, ss, tag=tag)
    ftx_lo, ftx_hi = 1656633600000.0, 1672444800000.0        # 2022-07-01 .. 2023-01-01
    drop = np.array([np.any((smp["t"][e:e + L.TAU] >= ftx_lo)
                            & (smp["t"][e:e + L.TAU] < ftx_hi)) for e in anc])
    out["arms"]["8_ftx_excluded"] = dict(
        n_anchors_dropped=int(drop.sum()), n_anchors_kept=int((~drop).sum()),
        vacuous=bool(drop.sum() == 0),
        note="the held-out subsample begins 2023-03-27, so no evaluation window "
             "touches 2022 H2; the arm is vacuous by construction and is reported "
             "as such rather than omitted")

    # ---- arm 9: read-out on the modelled increment stream
    r = (g0["full"]["model_pnl"] - g0["full"]["cost"]) / ss
    bar = r.mean(axis=0)
    out["arms"]["9_modelled_stream"] = dict(
        rho_bar=bar.tolist(), spans_positive=int(np.sum(bar > 0)), **curve(bar),
        sign_agreement_with_traded=int(np.sum(
            np.sign(bar) == np.sign(np.array(out["reference"]["rho_bar"])))))

    # ---- arm 10: kappa_eff Bartlett bandwidth
    k10 = {}
    for bwh in (24, 72, 168, 336):
        ke = L.kappa_eff(L.sample(d, "screen")["x"], bwh * 4)
        Ac, share, _, _, _ = L.script_A(ct / ss, ke)
        k10[f"bw{bwh}h"] = dict(kappa_eff=float(ke), script_A=float(Ac),
                                a_pred_bars=float(Ac / ke),
                                T_star_days=float(Ac / 0.10 / ke / 96),
                                oracle_rho=float(L.oracle_rho(ke, ss, ct)),
                                share_s_theory=float(share))
    out["arms"]["10_kappa_eff_bandwidth"] = k10

    # ---- arm 11: curve fit restricted to T >= 5376
    bar0 = np.array(out["reference"]["rho_bar"])
    keep = [i for i, T in enumerate(L.T_GRID) if T >= 5376]
    f = PB.fit_curve(bar0[keep], [L.T_GRID[i] for i in keep])
    out["arms"]["11_fit_T_ge_5376"] = dict(slope=f["slope"], intercept=f["intercept"],
                                           a_hat=f["a_hat"], n_points=len(keep))

    # ---- arm 12: full P&L including carry
    a12 = {}
    for br, tag in ((0.0, "borrow_0"), (0.0002 / 96, "borrow_2bp_per_day")):
        g, _ = L.run_case(smp, ct, with_funding=True, borrow=br, variants=("full",))
        rr = (g["full"]["price_pnl"] - g["full"]["cost"] + g["full"]["carry_pnl"]) / ss
        b = rr.mean(axis=0)
        a12[tag] = dict(rho_bar=b.tolist(), spans_positive=int(np.sum(b > 0)),
                        carry_only=(g["full"]["carry_pnl"].mean(axis=0) / ss).tolist(),
                        **curve(b))
    out["arms"]["12_with_carry"] = a12

    # ---- arm 13: the G3a-relaxed panel
    s15 = {r["symbol"]: r for r in
           json.loads((L.RES / "screen15_results.json").read_text())}
    relaxed = [s for s, r in s15.items()
               if not [q for q in r["fail"] if q != "G3a"] and r["rev_per_tau"] >= 5.0]
    out["arms"]["13_G3a_relaxed_panel"] = dict(
        panel=sorted(relaxed), size=len(relaxed),
        vacuous=bool(sorted(relaxed) == [L.SYMBOL]),
        note="relaxing G3a from 8 to 5 expected reversals per window admits nobody "
             "new at 15 minutes: the other four panel members fail G2 (BNB, FIL, "
             "KNC) or G3b (THETA), neither of which this arm relaxes")

    # ---- BEYOND THE PRE-REGISTRATION: the four gate-failing names
    extra = {}
    for sym in ("BNBUSDT", "FILUSDT", "THETAUSDT", "KNCUSDT"):
        dd = L.load(sym)
        sf = L.sample(dd, "heldout")
        sc2 = L.sample(dd, "screen")
        ss2 = float(sc2["x"].std(ddof=1))
        g, _ = L.run_case(sf, ct, variants=("full",))
        rec = summarise(g, ss2, tag=sym)
        rec["s_screen_bp"] = ss2 * 1e4
        rec["s_heldout_bp"] = float(sf["x"].std(ddof=1) * 1e4)
        rec["gates_failed_at_15m"] = s15[sym]["fail"]
        extra[sym] = rec
    out["NOT_PREREGISTERED_gate_failing_names"] = dict(
        label="NOT pre-registered; information only; no read-out depends on it",
        rows=extra)

    (L.RES / "pb_robustness.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:6000])


if __name__ == "__main__":
    main()
