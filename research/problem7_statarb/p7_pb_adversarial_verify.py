"""Adversarial verification of the perp-basis exploratory run (problem 7 / OP1, round 2).

Same discipline as `p7_realtest_adversarial_verify.py` for the first applied test:
the reproduction half imports **nothing** from `pb_engine.py` / `p7_pb_lib.py`.  It
re-reads the raw klines, rebuilds the log-basis and the exact traded stream from the
formulas in the pre-registration text, gets `a*(c)` from `c = 2a - 2*sqrt(2)*dawson(a/sqrt2)`
by bisection (scipy.optimize.brentq on scipy.special.dawsn -- the committed engine uses a
400 001-point interpolation grid), and runs a plain-Python-loop backtest.

It then checks the things a reproduction cannot: what the write-up did NOT report.

Blocks
------
A  independent rebuild of the primary read-out and the lag ladder
B  the N2b null -- computed, committed, and never reported: its p-values, and the
   demonstration that it is *itself* invalid (within-block permutation pins the
   placebo level to the REAL level at every block boundary, so each evaluation
   window is a Brownian bridge and the placebo acquires reversion at exactly the
   band scale)
C  N2's level-scale defect, re-measured independently (the write-up's own section 7.3)
D  arithmetic audits: realised cost per completed reversal, the lag1->lag2 gross
   multiplier, cross-frequency unit comparability
E  near-miss scan of the frozen decision rule over every cost arm and both batchings

Writes `applications/problem7_statarb_perpbasis/results/pb_adversarial_verification.json`.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
from scipy.optimize import brentq
from scipy.special import dawsn

REPO = pathlib.Path(__file__).resolve().parents[2]
RES = REPO / "applications" / "problem7_statarb_perpbasis" / "results"
_CANDS = [REPO / "data" / "crypto_perpbasis",
          pathlib.Path("D:/market-dynamics-research/data/crypto_perpbasis")]
DATA = next(p for p in _CANDS if (p / "manifest.json").exists()
            and list(p.glob("*_15m.csv")))

# ---- constants re-typed from the PRE-REGISTRATION TEXT, not read from any JSON
SYMBOL = "DOGEUSDT"
SCREEN_FRAC = 0.40                                    # section 2
T_GRID = [672, 1344, 2688, 5376, 10752, 17472, 26208, 35040]      # section 6
TAU, STEP = 17280, 672                                # section 6
CTILDE = 2 * (0.00100 * 0.75 + 0.00020 * 0.90)        # section 3.2, tier T2 = 18.60 bp


def a_star(c):
    """Unique root of c = 2a - 2D(a), D(a) = sqrt(2) dawson(a/sqrt(2))."""
    return brentq(lambda a: 2 * a - 2 * np.sqrt(2) * dawsn(a / np.sqrt(2)) - c,
                  1e-12, 200.0, xtol=1e-14, rtol=1e-15)


def read(path):
    a = np.loadtxt(path, delimiter=",", skiprows=1, usecols=(0, 4))
    return a[:, 0], a[:, 1]


def backtest(xw, uw, dxw, lo, hi, k, lag=1):
    """Plain loop.  sig -> running state -> position held `lag` bars later."""
    sig = np.where(xw >= hi, -1, np.where(xw <= lo, 1, 0))
    state = np.zeros(xw.size, int)
    cur = 0
    for j in range(xw.size):
        if sig[j] != 0:
            cur = sig[j]
        state[j] = cur
    held = np.zeros(xw.size - 1, int)
    held[lag:] = state[: xw.size - 1 - lag]
    prev = np.concatenate([[0], held])
    d = np.abs(np.diff(prev))
    return (float(held @ uw), float(held @ dxw),
            k * float(d.sum() + abs(held[-1])), float(d.sum() + abs(held[-1])),
            int((d == 2).sum()), float((held != 0).mean()))


def main():
    out = {"label": "independent adversarial verification; imports no project code"}

    tp, F = read(DATA / f"{SYMBOL}_perp_15m.csv")
    ts, S = read(DATA / f"{SYMBOL}_spot_15m.csv")
    common, ip, is_ = np.intersect1d(tp, ts, return_indices=True)
    F, S = F[ip], S[is_]
    x = np.log(F) - np.log(S)
    n = x.size
    ns = int(SCREEN_FRAC * n)
    s_screen = float(x[:ns].std(ddof=1))
    xh, Fh, Sh = x[ns:], F[ns:], S[ns:]
    u = (Fh[1:] - Fh[:-1]) / Sh[:-1] - (Sh[1:] - Sh[:-1]) / Sh[:-1]
    dx = np.diff(xh)
    anch = np.arange(max(T_GRID), xh.size - TAU + 1, STEP)

    # ------------------------------------------------------------ A  rebuild
    def run_all(lag):
        R = {k: np.zeros((anch.size, len(T_GRID))) for k in
             ("price", "model", "cost", "units", "rev", "fim")}
        for i, e in enumerate(anch):
            xw, uw, dxw = xh[e:e + TAU], u[e:e + TAU - 1], dx[e:e + TAU - 1]
            for j, T in enumerate(T_GRID):
                tr = xh[e - T:e]
                mu, sh = tr.mean(), tr.std(ddof=1)
                H = sh * a_star(CTILDE / sh)
                p_, m_, c_, un, rv, fm = backtest(xw, uw, dxw, mu - H, mu + H,
                                                  CTILDE / 2.0, lag)
                R["price"][i, j] = p_; R["model"][i, j] = m_; R["cost"][i, j] = c_
                R["units"][i, j] = un; R["rev"][i, j] = rv; R["fim"][i, j] = fm
        return R

    R1 = run_all(1)
    rho = (R1["price"] - R1["cost"]) / TAU / s_screen
    committed = json.loads((RES / "pb_primary.json").read_text())
    cbar = np.array(committed["arms"]["T2_primary"]["rho_bar"])
    A = dict(
        n_total_bars=int(n), n_screen=int(ns), n_heldout=int(xh.size),
        s_screen_bp=s_screen * 1e4, s_heldout_bp=float(xh.std(ddof=1) * 1e4),
        n_anchors=int(anch.size), first_anchor=int(anch[0]),
        last_evaluated_bar=int(anch[-1] + TAU - 1),
        rho_bar=rho.mean(axis=0).tolist(),
        max_abs_diff_vs_committed=float(np.max(np.abs(rho.mean(axis=0) - cbar))),
        gross_over_s=(R1["price"].mean(axis=0) / TAU / s_screen).tolist(),
        cost_over_s=(R1["cost"].mean(axis=0) / TAU / s_screen).tolist(),
        reversals_per_tau=R1["rev"].mean(axis=0).tolist(),
        units_per_tau=R1["units"].mean(axis=0).tolist(),
        frac_windows_zero_reversals=(R1["rev"] == 0).mean(axis=0).tolist())
    lad = {}
    for lg in (0, 2):
        Rl = run_all(lg)
        lad[f"lag{lg}"] = dict(
            gross=(Rl["price"].mean(axis=0) / TAU / s_screen).tolist(),
            net=((Rl["price"] - Rl["cost"]).mean(axis=0) / TAU / s_screen).tolist(),
            cost_bit_identical_to_lag1=bool(np.array_equal(Rl["cost"], R1["cost"])))
    g1 = R1["price"].mean(axis=0)
    lad["gross_ratio_lag0_over_lag1"] = float(
        (np.array(lad["lag0"]["gross"]) * TAU * s_screen / g1).mean())
    lad["gross_ratio_lag2_over_lag1_per_span"] = (
        np.array(lad["lag2"]["gross"]) * TAU * s_screen / g1).tolist()
    A["lag_ladder"] = lad
    out["A_independent_rebuild"] = A

    # ---------------------------------------------------- B  the unreported N2b
    n2b = np.array([d["full"] for d in
                    json.loads((RES / "pb_null_N2b.json").read_text())["draws"]])
    N = n2b.shape[0]

    def holm(p):
        p = np.asarray(p, float); o = np.argsort(p); m = p.size
        adj = np.empty(m); run = 0.0
        for i, j in enumerate(o):
            run = max(run, (m - i) * p[j]); adj[j] = min(run, 1.0)
        return adj

    p_ge = (1 + (n2b >= cbar).sum(0)) / (N + 1.0)
    p_le = (1 + (n2b <= cbar).sum(0)) / (N + 1.0)

    def slope(r):
        f = 1.0 / np.asarray(T_GRID, float)
        X = np.column_stack([np.ones(f.size), f])
        return float(np.linalg.lstsq(X, r, rcond=None)[0][1])

    sl = np.array([slope(d) for d in n2b])
    # is N2b pinned to the real path at every block boundary?
    parts = np.array_split(np.arange(dx.size), int(np.ceil(dx.size / TAU)))
    bnd = np.cumsum([p.size for p in parts])[:-1]
    rng = np.random.default_rng(20260807)
    kb = np.concatenate([rng.permutation(p) for p in parts])
    xpb = np.concatenate([[xh[0]], xh[0] + np.cumsum(dx[kb])])
    out["B_N2b_unreported"] = dict(
        n_draws=int(N),
        placebo_mean=n2b.mean(0).tolist(), placebo_median=np.median(n2b, 0).tolist(),
        p_placebo_ge_real=p_ge.tolist(), p_placebo_le_real=p_le.tolist(),
        holm_le=holm(p_le).tolist(),
        spans_p_le_below_05=int((p_le < 0.05).sum()),
        holm_le_rejections=int((holm(p_le) < 0.05).sum()),
        real_slope=slope(cbar),
        placebo_slope_q=[float(np.percentile(sl, q)) for q in (5, 50, 95)],
        frac_placebo_slope_neg=float((sl < 0).mean()),
        p_slope_neg=float((1 + (sl <= slope(cbar)).sum()) / (N + 1.0)),
        p_slope_pos=float((1 + (sl >= slope(cbar)).sum()) / (N + 1.0)),
        block_bars=TAU, n_blocks=len(parts),
        level_pinned_to_real_at_block_boundaries=bool(
            np.allclose(xpb[bnd], xh[bnd], atol=1e-15)),
        max_abs_level_gap_at_boundaries_bp=float(
            np.max(np.abs(xpb[bnd] - xh[bnd])) * 1e4),
        note="within-block permutation preserves each block's increment SUM, so the "
             "placebo level equals the real level at every block boundary: each "
             "evaluation window is a Brownian bridge and the placebo therefore "
             "acquires mean reversion at exactly the band scale.  N2b is better "
             "scaled than N2 but is NOT a valid no-signal null either.")

    # --------------------------------------------- C  N2's level-scale defect
    lv, sh7, shL, lvb, locb = [], [], [], [], []
    sub = anch[::8]
    for _ in range(30):
        k = rng.permutation(dx.size)
        xp = np.concatenate([[xh[0]], xh[0] + np.cumsum(dx[k])])
        lv.append(xp.std(ddof=1))
        sh7.append(np.median([xp[e - T_GRID[0]:e].std(ddof=1) for e in anch]))
        shL.append(np.median([xp[e - T_GRID[-1]:e].std(ddof=1) for e in anch]))
        kb2 = np.concatenate([rng.permutation(p) for p in parts])
        xb2 = np.concatenate([[xh[0]], xh[0] + np.cumsum(dx[kb2])])
        lvb.append(xb2.std(ddof=1))
        locb.append(np.mean([xb2[e:e + TAU].std(ddof=1) for e in sub]))
    out["B_N2b_unreported"]["placebo_level_sd_bp_mean"] = float(np.mean(lvb) * 1e4)
    out["B_N2b_unreported"]["placebo_within_window_sd_bp_mean"] = float(
        np.mean(locb) * 1e4)
    out["B_N2b_unreported"]["real_within_window_sd_bp_mean"] = float(
        np.mean([xh[e:e + TAU].std(ddof=1) for e in sub]) * 1e4)
    out["C_N2_scale"] = dict(
        real_level_sd_bp=float(xh.std(ddof=1) * 1e4),
        placebo_level_sd_bp_mean=float(np.mean(lv) * 1e4),
        placebo_level_sd_bp_q=[float(np.percentile(lv, q) * 1e4) for q in (5, 50, 95)],
        real_median_s_hat_bp_T7d=float(np.median(
            [xh[e - T_GRID[0]:e].std(ddof=1) for e in anch]) * 1e4),
        real_median_s_hat_bp_T365d=float(np.median(
            [xh[e - T_GRID[-1]:e].std(ddof=1) for e in anch]) * 1e4),
        placebo_median_s_hat_bp_T7d=float(np.mean(sh7) * 1e4),
        placebo_median_s_hat_bp_T365d=float(np.mean(shL) * 1e4),
        n_draws=30)

    # ------------------------------------------------------ D  arithmetic audits
    gross_bp = np.array(A["gross_over_s"]) * s_screen * TAU * 1e4
    cost_bp = np.array(A["cost_over_s"]) * s_screen * TAU * 1e4
    rev = np.array(A["reversals_per_tau"])
    out["D_arithmetic"] = dict(
        gross_bp_per_window=gross_bp.tolist(), cost_bp_per_window=cost_bp.tolist(),
        gross_bp_per_completed_reversal=(gross_bp / rev).tolist(),
        realised_cost_bp_per_completed_reversal=(cost_bp / rev).tolist(),
        definitional_cost_bp_per_reversal=CTILDE * 1e4,
        units_per_completed_reversal=(np.array(A["units_per_tau"]) / rev).tolist(),
        gross_over_cost=(gross_bp / cost_bp).tolist(),
        note="the write-up's section 1 table compares gross/reversal with the "
             "DEFINITIONAL 18.60 bp; the realised cost per completed reversal is "
             "cost/rev, larger because 34-37 % of windows complete no reversal yet "
             "still pay entry and forced terminal liquidation.")
    rb = json.loads((RES / "pb_robustness.json").read_text())["arms"]
    out["D_cross_frequency_units"] = dict(
        note="Table 8 tabulates PER-BAR rates on 5/15/60-minute bars normalised by "
             "different screening sds; the arms are not on a common scale.",
        rho_1h_as_tabulated=rb["1_freq_1h"]["rho_bar"],
        rho_1h_per_15min_equivalent=[v / 4 for v in rb["1_freq_1h"]["rho_bar"]],
        rho_5m_as_tabulated=rb["1_freq_5m"]["rho_bar"],
        rho_5m_per_15min_equivalent=[v * 3 for v in rb["1_freq_5m"]["rho_bar"]],
        s_screen_bp_1h=rb["1_freq_1h"]["s_screen_bp"],
        s_screen_bp_5m=rb["1_freq_5m"]["s_screen_bp"],
        s_screen_bp_15m=s_screen * 1e4)

    # ----------------------------------------------- E  near-miss scan, all arms
    scan = {}
    for arm, Z in committed["arms"].items():
        scan[arm] = dict(
            c=Z["P3"]["c"], spans_rho_positive=Z["P1"]["spans_rho_bar_positive"],
            N1_nb2_spans_excluding_positive=Z["N1_nb2"]["spans_excluding_positive"],
            N1_nb3_spans_excluding_positive=Z["N1_nb3"]["spans_excluding_positive"],
            N2_spans_p_le_below_05=int(
                np.sum(np.array(Z["P1"]["p_placebo_le_real"]) < 0.05)),
            slope=Z["P2a"]["slope"], p_slope_pos=Z["P2a"]["p_slope_pos"],
            REFUTING_clause1_fires=bool(Z["N1_nb2"]["spans_excluding_positive"] >= 5),
            REFUTING_slope_clause_fires=bool(
                Z["P2a"]["slope"] > 0 and Z["P2a"]["p_slope_pos"] < 0.05))
    out["E_decision_rule_scan"] = dict(
        by_arm=scan,
        note="the frozen primary arm is T2_primary and the frozen batching is n_b=2; "
             "every other cell here is a section 10 robustness arm or a secondary "
             "construction and cannot create a verdict.  Reported because the "
             "write-up discloses only two of the three near-misses.")

    (RES / "pb_adversarial_verification.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:6000])


if __name__ == "__main__":
    main()
