"""ADVERSARIAL VERIFICATION of the pre-registered real-data test of OP1.

Run 2026-08-06 against commit 14284c2 (`applications/problem7-statarb-test`).
Write-up under test: `applications/problem7_statarb_test_results.md`.

Design rule for this file: the reproduction half (V1) imports NOTHING from
`engine.py` / `p7_realtest_lib.py`.  It re-reads the CSVs, re-types the cost model and
the screening constants from the PRE-REGISTRATION text, obtains `a*(c)` by direct
quadrature of `int_0^a e^{u^2/2}du` plus bisection (no `dawsn`, no `erfi`), and runs a
plain Python-loop backtest.  Only V6 (byte-reproducibility of the committed null draws)
imports the run's own modules, which is the point of that check.

Sections
  V1  independent rebuild of the headline rho-hat curve, gross PnL, reversals, H/ctilde
  V2  MODELLED series vs TRADED series: ADF, drift, handover variance share, and the
      conditional-mean decomposition that locates the mean reversion
  V3  the N1 batch-means construction that fires the REFUTING criterion
  V4  the negative-direction placebo p-value the write-up does not report
  V5  pooling weights (how much of the pooled statistic is one instrument)
  V6  bit-exact reproduction of the committed N2/N3 draws from the frozen seed
  V7  the control the test did not run: a stationary, unit-root-rejecting DGP whose
      reversion sits in the handover increment that the PnL rule deletes

Writes `applications/problem7_statarb/results/adversarial_verification.json`.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "data", "futures", "eia_nymex")
RESULTS = os.path.join(ROOT, "applications", "problem7_statarb", "results")

INSTS = ["CL", "HO", "RB", "NG"]
T_GRID = [40, 63, 100, 160, 250, 400, 630, 1000]
TAU, STEP, SCREEN_FRAC = 504, 21, 0.40
NREP_V7 = 200

# cost model re-typed from PRE-REGISTRATION section 6:  k = g + 2F/size, ctilde = 2k
COST = {"CL": 2 * (0.01 + 2 * 1.60 / 1000.0),
        "HO": 2 * (0.001 + 2 * 1.60 / 42000.0),
        "RB": 2 * (0.001 + 2 * 1.60 / 42000.0),
        "NG": 2 * (0.001 + 2 * 1.60 / 10000.0)}
# screening stationary sd re-typed from PRE-REGISTRATION section 3 table
S_PREREG = {"CL": 0.4975, "HO": 0.02213, "RB": 0.06783, "NG": 0.2105}
# screening kappa_eff (bw 250) re-typed from section 3 table (half-lives 30.9/21.7/8.1/14.1)
KEFF = {"CL": 0.0225, "HO": 0.0320, "RB": 0.0856, "NG": 0.0491}
CONTRACT = {"CL": 1000.0, "HO": 42000.0, "RB": 42000.0, "NG": 10000.0}


# ------------------------------------------------------- oracle side, from scratch
def D_quad(a):
    """D(a) = e^{-a^2/2} int_0^a e^{u^2/2} du, by quadrature."""
    if a == 0:
        return 0.0
    v, _ = quad(lambda u: np.exp((u * u - a * a) / 2.0), 0.0, a, limit=200)
    return v


def a_star(c, _cache={}):
    """root of c = 2a - 2D(a), by bisection on a strictly increasing function."""
    if c <= 0:
        return 0.0
    key = round(float(c), 12)
    if key in _cache:
        return _cache[key]
    f = lambda a: 2 * a - 2 * D_quad(a) - c
    lo, hi = 1e-12, 1.0
    while f(hi) < 0:
        hi *= 2.0
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    _cache[key] = 0.5 * (lo + hi)
    return _cache[key]


def a_star_fast(c):
    """Same root, via scipy's dawsn + brentq.  Used ONLY inside V7 (a new simulation
    experiment, not part of the reproduction), where the quadrature route would need
    ~900k independent root solves.  Agreement with `a_star` is asserted in `main`."""
    from scipy.optimize import brentq
    from scipy.special import dawsn
    sq2 = np.sqrt(2.0)
    f = lambda a: 2 * a - 2 * sq2 * dawsn(a / sq2) - c
    hi = max(2.0, c)
    while f(hi) < 0:
        hi *= 2.0
    return brentq(f, 1e-13, hi, xtol=1e-14, rtol=8.9e-16)


def bt_multi(p, lo, hi, ct, hand):
    """Vectorised twin of `loop_backtest`'s net PnL, over m bands.  Used only in V7;
    equality with the loop is asserted in `main`."""
    lo = np.asarray(lo, float)[:, None]
    hi = np.asarray(hi, float)[:, None]
    m, n = lo.size, p.size
    k = ct / 2.0
    row = np.broadcast_to(p, (m, n))
    sig = np.where(row >= hi, -1, np.where(row <= lo, 1, 0)).astype(np.int8)
    nz = sig != 0
    idx = np.maximum.accumulate(np.where(nz, np.arange(n)[None, :], 0), axis=1)
    pos = np.where(np.cumsum(nz, axis=1) > 0,
                   np.take_along_axis(sig, idx, axis=1), 0).astype(np.int8)
    dp = np.where(hand[1:], 0.0, np.diff(p))
    gross = (pos[:, :-1] * dp[None, :]).sum(axis=1)
    dpos = np.diff(np.concatenate([np.zeros((m, 1), np.int8), pos], axis=1), axis=1)
    units = np.abs(dpos).sum(axis=1).astype(float) + np.abs(pos[:, -1])
    units += np.abs(pos[:, :-1][:, hand[1:]]).sum(axis=1)
    return gross - k * units


def load(inst, which="primary"):
    df = pd.read_csv(os.path.join(DATA, f"{inst}.csv"), parse_dates=["date"])
    df = df.dropna(subset=["c1", "c2"]).reset_index(drop=True)
    n = len(df)
    sn = int(round(SCREEN_FRAC * n))
    d = (df.iloc[sn:] if which == "primary" else df.iloc[:sn]).reset_index(drop=True)
    return ((d["c2"] - d["c1"]).values.astype(float),
            d["is_handover"].astype(str).str.lower().eq("true").values,
            pd.DatetimeIndex(d["date"]))


def anchors_of(n):
    return list(range(max(T_GRID), n - TAU + 1, STEP))


def loop_backtest(p, lo, hi, ct, hand):
    """Plain loop, written from PRE-REGISTRATION section 5.

    Returns net PnL, gross PnL, the handover 'leakage' (what the deleted increments
    would have contributed), units traded, reversals, time in market, mean position.
    """
    k = ct / 2.0
    n = len(p)
    pos, units, gross, leak, revs, inmkt, possum = 0, 0.0, 0.0, 0.0, 0, 0, 0
    for t in range(n):
        new = -1 if p[t] >= hi else (1 if p[t] <= lo else pos)
        if new != pos:
            units += abs(new - pos)
            revs += (abs(new - pos) == 2)
            pos = new
        inmkt += pos != 0
        possum += pos
        if t + 1 < n:
            dp = p[t + 1] - p[t]
            if hand[t + 1]:
                leak += pos * dp                 # deleted from PnL by the primary rule
                if pos != 0:
                    units += 1                   # roll cost
            else:
                gross += pos * dp
    units += abs(pos)                            # forced terminal liquidation
    return gross - k * units, gross, leak, units, revs, inmkt / n, possum / n


def ols(y, x):
    X = np.column_stack([np.ones(x.size), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    s2 = r @ r / (x.size - 2)
    se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    return float(b[0]), float(b[1]), float(b[1] / se), float(r.std(ddof=1))


# ================================================================ V1 + V2
def v1_v2():
    out = {}
    for inst in INSTS:
        b, hand, dates = load(inst)
        n = len(b)
        anc = anchors_of(n)
        ct = COST[inst]
        rho, gross, leak, revs, frac, mpos, hc = ({T: [] for T in T_GRID} for _ in range(7))
        for e in anc:
            ev, hv = b[e:e + TAU], hand[e:e + TAU]
            for T in T_GRID:
                w = b[e - T:e]
                mu, s = w.mean(), w.std(ddof=1)
                H = s * a_star(ct / s)
                pnl, g, lk, u, rv, fi, mp = loop_backtest(ev, mu - H, mu + H, ct, hv)
                rho[T].append(pnl / TAU)
                gross[T].append(g)
                leak[T].append(lk)
                revs[T].append(rv)
                frac[T].append(fi)
                mpos[T].append(mp)
                hc[T].append(H / ct)
        mean = lambda d: {str(T): float(np.mean(d[T])) for T in T_GRID}
        db, hd = np.diff(b), hand[1:]
        z = b[:-1] - b[:-1].mean()
        a_n, be_n, t_n, sd_n = ols(db[~hd], z[~hd])
        a_h, be_h, t_h, sd_h = ols(db[hd], z[hd])
        a_a, be_a, t_a, _ = ols(db, z)
        traded = np.concatenate([[b[0]], b[0] + np.cumsum(np.where(hd, 0.0, db))])
        try:
            from statsmodels.tsa.stattools import adfuller
            adf_b = float(adfuller(b, regression="c", autolag="AIC")[1])
            adf_g = float(adfuller(traded, regression="c", autolag="AIC")[1])
        except Exception:
            adf_b = adf_g = float("nan")
        out[inst] = dict(
            n=n, n_anchors=len(anc), ctilde=ct,
            dates=f"{dates[0].date()}..{dates[-1].date()}",
            rho={str(T): float(np.mean(rho[T]) / S_PREREG[inst]) for T in T_GRID},
            R_per_window={str(T): float(np.mean(rho[T]) * TAU) for T in T_GRID},
            gross=mean(gross), leak=mean(leak), reversals=mean(revs),
            frac_in_market=mean(frac), mean_position=mean(mpos),
            H_over_ctilde_min=float(min(min(hc[T]) for T in T_GRID)),
            H_over_ctilde_max=float(max(max(hc[T]) for T in T_GRID)),
            # ---- V2: modelled series vs traded series
            adf_p_modelled_level=adf_b, adf_p_traded_series=adf_g,
            level_total_change=float(b[-1] - b[0]),
            traded_total_change=float(traded[-1] - traded[0]),
            handover_var_share=float(np.sum(db[hd] ** 2) / np.sum(db ** 2)),
            beta_all=be_a, t_all=t_a,
            beta_nonhandover=be_n, t_nonhandover=t_n, sd_nonhandover=sd_n,
            alpha_nonhandover=a_n,
            beta_handover=be_h, t_handover=t_h, sd_handover=sd_h, alpha_handover=a_h,
            # decomposition of the day-weighted reversion into its two channels:
            #   total = (n_h beta_h + n_nh beta_nh) / n ;  only the second reaches PnL
            reversion_share_in_roll=float(hd.sum() * be_h /
                                          (hd.sum() * be_h + (~hd).sum() * be_n)),
            reversion_delivered_to_pnl=float((~hd).sum() * be_n /
                                             (hd.sum() * be_h + (~hd).sum() * be_n)),
        )
        r = out[inst]
        print(f"V1 {inst}: anchors {len(anc)}  rho "
              f"{[round(r['rho'][str(T)], 5) for T in T_GRID]}", flush=True)
        print(f"   V2 ADF(modelled b) p={adf_b:.2e}  ADF(traded series) p={adf_g:.3f}  "
              f"beta_nonhand={be_n:+.5f} (t {t_n:+.2f})  beta_hand={be_h:+.4f} "
              f"(t {t_h:+.1f})  reversion delivered to PnL = "
              f"{r['reversion_delivered_to_pnl']:.3f}", flush=True)
    out["_pooled_rho"] = {str(T): float(np.mean([out[i]["rho"][str(T)] for i in INSTS]))
                          for T in T_GRID}
    print("V1 POOLED", [round(out["_pooled_rho"][str(T)], 6) for T in T_GRID])
    return out


# ================================================================ V3
def v3():
    Z = np.load(os.path.join(RESULTS, "primary_per_anchor.npz"))
    A = {i: Z[f"{i}_full_arm0"] for i in INSTS}

    def ci(bms):
        allb = np.concatenate(bms, axis=0)
        m = allb.mean(axis=0)
        se = allb.std(axis=0, ddof=1) / np.sqrt(allb.shape[0])
        tq = student_t.ppf(0.95, allb.shape[0] - 1)
        return m, m - tq * se, m + tq * se

    res = {}
    # as implemented: block = min(72, n//2), n_b = n // block  (floor -> truncation)
    bms, drop = [], {}
    for i in INSTS:
        n = A[i].shape[0]
        blk = min(72, n // 2)
        nb = n // blk
        bms.append(A[i][:nb * blk].reshape(nb, blk, 8).mean(axis=1))
        d = A[i][nb * blk:]
        drop[i] = dict(n=n, block=blk, n_b=nb, used=nb * blk, dropped=n - nb * blk,
                       dropped_mean=(d.mean(axis=0).tolist() if d.shape[0] else None),
                       kept_mean=A[i][:nb * blk].mean(axis=0).tolist())
    m, lo, hi = ci(bms)
    res["as_implemented"] = dict(centre=m.tolist(), hi=hi.tolist(),
                                 n_T_excludes_positive=int(np.sum(hi <= 0)), detail=drop)
    # fix: batches that use EVERY anchor
    for nbp in (2, 3, 4, 5):
        bx = []
        for i in INSTS:
            n = A[i].shape[0]
            ed = np.linspace(0, n, nbp + 1).astype(int)
            bx.append(np.stack([A[i][ed[j]:ed[j + 1]].mean(axis=0) for j in range(nbp)]))
        m2, lo2, hi2 = ci(bx)
        res[f"all_anchors_{nbp}_batches"] = dict(
            centre=m2.tolist(), hi=hi2.tolist(),
            n_T_excludes_positive=int(np.sum(hi2 <= 0)))
    res["pooled_rho_bar"] = np.mean([A[i].mean(axis=0) for i in INSTS], axis=0).tolist()
    print("V3 as implemented: excludes positive at",
          res["as_implemented"]["n_T_excludes_positive"], "/8;  centre[0]",
          round(res["as_implemented"]["centre"][0], 6),
          " vs rho_bar[0]", round(res["pooled_rho_bar"][0], 6))
    for nbp in (2, 3, 4, 5):
        k = f"all_anchors_{nbp}_batches"
        print(f"   all anchors, {nbp} batches/inst: excludes positive at "
              f"{res[k]['n_T_excludes_positive']}/8")
    print("   CL dropped", drop["CL"]["dropped"], "of", drop["CL"]["n"],
          "anchors; their mean rho(T=40,1000) =",
          [round(drop["CL"]["dropped_mean"][j], 5) for j in (0, 7)],
          "; kept mean =", [round(drop["CL"]["kept_mean"][j], 5) for j in (0, 7)])
    return res


# ================================================================ V4 + V5
def v4_v5():
    Z = np.load(os.path.join(RESULTS, "primary_per_anchor.npz"))
    n2 = Z["n2_summary"][:, :, 0, 0, :]
    n2p = n2.mean(axis=1)
    real = {i: Z[f"{i}_full_arm0"].mean(axis=0) for i in INSTS}
    realp = np.mean([real[i] for i in INSTS], axis=0)
    res = dict(pooled_p_placebo_le_real=[float((1 + np.sum(n2p[:, j] <= realp[j])) / 1000)
                                         for j in range(8)],
               by_inst={})
    for k, i in enumerate(INSTS):
        res["by_inst"][i] = [float((1 + np.sum(n2[:, k, j] <= real[i][j])) / 1000)
                             for j in range(8)]
    # V5 pooling weights
    w = {}
    for i in INSTS:
        b, _, _ = load(i)
        w[i] = dict(s_screen=S_PREREG[i], s_holdout=float(b.std(ddof=1)),
                    ratio=float(b.std(ddof=1) / S_PREREG[i]))
    res["scaling"] = w
    res["HO_share_of_pooled_screening_scaling"] = float(real["HO"][-1] / 4 / realp[-1])
    resc = np.mean([real[i] * S_PREREG[i] / w[i]["s_holdout"] for i in INSTS], axis=0)
    res["pooled_rescaled_by_holdout_sd"] = resc.tolist()
    res["HO_share_of_pooled_holdout_scaling"] = float(
        real["HO"][-1] * S_PREREG["HO"] / w["HO"]["s_holdout"] / 4 / resc[-1])
    print("V4 pooled p(placebo <= real):", np.round(res["pooled_p_placebo_le_real"], 3))
    print("   per inst HO:", np.round(res["by_inst"]["HO"], 3))
    print("V5 HO share of pooled statistic:",
          round(res["HO_share_of_pooled_screening_scaling"], 3),
          "(screening scaling) /",
          round(res["HO_share_of_pooled_holdout_scaling"], 3), "(hold-out scaling)")
    return res


# ================================================================ V6
def v6():
    sys.path.insert(0, HERE)
    sys.path.insert(0, os.path.join(ROOT, "applications", "problem7_statarb"))
    import p7_realtest_main as M
    Z = np.load(os.path.join(RESULTS, "primary_per_anchor.npz"))
    M._init()
    res = {}
    for kind, key in (("N2", "n2_summary"), ("N3", "n3_summary")):
        for rep in (0, 5):
            _, o = M._rep((kind, rep))
            res[f"{kind}_rep{rep}_maxabsdiff"] = float(np.max(np.abs(o - Z[key][rep])))
    print("V6 committed null draws reproduce from the frozen seed:", res)
    return res


# ================================================================ V7
def v7(v1out):
    """DGP: piecewise conditional mean fitted to each instrument's own held-out sample.

    E[db_t | b_{t-1}] = alpha_c + beta_c (b_{t-1}-mu), c = handover / non-handover.
    Exactly stationary, rejects a unit root -- but its reversion sits where the PnL
    rule deletes it.  Everything downstream of the series is the primary pipeline.
    """
    res = {}
    for inst in INSTS:
        b, hand, _ = load(inst)
        n = len(b)
        anc = anchors_of(n)
        ct = COST[inst]
        mu = float(b.mean())
        r = v1out[inst]
        a_n, be_n, sd_n = r["alpha_nonhandover"], r["beta_nonhandover"], r["sd_nonhandover"]
        a_h, be_h, sd_h = r["alpha_handover"], r["beta_handover"], r["sd_handover"]
        rng = np.random.default_rng(424242)
        C = np.zeros((NREP_V7, len(T_GRID)))
        sdl, adfs = [], []
        for rep in range(NREP_V7):
            x = np.empty(n)
            x[0] = mu
            eh = rng.normal(0, sd_h, n)
            en = rng.normal(0, sd_n, n)
            for t in range(1, n):
                if hand[t]:
                    x[t] = x[t - 1] + a_h + be_h * (x[t - 1] - mu) + eh[t]
                else:
                    x[t] = x[t - 1] + a_n + be_n * (x[t - 1] - mu) + en[t]
            acc = np.zeros(len(T_GRID))
            for e in anc:
                ev, hv = x[e:e + TAU], hand[e:e + TAU]
                los, his = [], []
                for T in T_GRID:
                    w = x[e - T:e]
                    m2, s2 = w.mean(), w.std(ddof=1)
                    H = s2 * a_star_fast(ct / max(s2, 1e-12))
                    los.append(m2 - H)
                    his.append(m2 + H)
                acc += bt_multi(ev, los, his, ct, hv) / TAU
            C[rep] = acc / len(anc) / S_PREREG[inst]
            if rep < 20:
                sdl.append(float(x.std(ddof=1)))
                try:
                    from statsmodels.tsa.stattools import adfuller
                    adfs.append(float(adfuller(x, regression="c", autolag="AIC")[1]))
                except Exception:
                    pass
        res[inst] = dict(median=np.median(C, axis=0).tolist(),
                         frac_positive=np.mean(C > 0, axis=0).tolist(),
                         sim_sd_level=float(np.mean(sdl)),
                         real_sd_level=float(b.std(ddof=1)),
                         median_adf_p=float(np.median(adfs)) if adfs else None)
        print(f"V7 {inst}: sim sd {res[inst]['sim_sd_level']:.4f} (real "
              f"{res[inst]['real_sd_level']:.4f})  median ADF p "
              f"{res[inst]['median_adf_p']:.1e}  median rho "
              f"{np.round(res[inst]['median'], 5)}  frac+ "
              f"{np.round(res[inst]['frac_positive'], 3)}", flush=True)
    res["_pooled_median"] = np.mean([res[i]["median"] for i in INSTS], axis=0).tolist()
    print("V7 POOLED median rho:", np.round(res["_pooled_median"], 6))
    return res


def _assert_fast_paths_equal():
    """V7's two speed-ups must be exactly equivalent to V1's from-scratch versions."""
    da = max(abs(a_star(c) - a_star_fast(c))
             for c in (0.0125, 0.0317, 0.0531, 0.0973, 0.5, 3.0))
    rng = np.random.default_rng(1)
    p = np.cumsum(rng.normal(0, 1, 500))
    hand = rng.random(500) < 0.05
    ct = 0.7
    lo = [p.mean() - h for h in (1.0, 2.0, 3.0)]
    hi = [p.mean() + h for h in (1.0, 2.0, 3.0)]
    dv = max(abs(bt_multi(p, lo, hi, ct, hand)[j] -
                 loop_backtest(p, lo[j], hi[j], ct, hand)[0]) for j in range(3))
    print(f"V7 fast-path equivalence: max |a_star - a_star_fast| = {da:.2e}; "
          f"max |bt_multi - loop_backtest| = {dv:.2e}")
    assert da < 1e-10 and dv < 1e-10
    return dict(a_star_maxdiff=float(da), backtest_maxdiff=float(dv))


def main():
    out = {}
    print("=" * 78)
    out["V7_fast_path_equivalence"] = _assert_fast_paths_equal()
    print("=" * 78)
    out["V1_V2"] = v1_v2()
    print("=" * 78)
    out["V3_N1_batching"] = v3()
    print("=" * 78)
    out["V4_V5"] = v4_v5()
    print("=" * 78)
    out["V6_reproducibility"] = v6()
    print("=" * 78)
    out["V7_roll_reverting_control"] = v7(out["V1_V2"])
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "adversarial_verification.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=float)
    print("\nwritten:", os.path.join(RESULTS, "adversarial_verification.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
