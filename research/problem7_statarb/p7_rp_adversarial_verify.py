"""
Adversarial verification of the real-pair (estimated-beta) test of the
hedge-ratio theorem -- 2026-08-11.

Imports NOTHING from p7_rp_* or from applications/problem7_statarb_realpair/*.
Own OLS, own ADF regression (statsmodels is used only for MacKinnon's N=2
p-value MAPPING, never for the statistic), own exact-transition Model-M
simulator, own batching, own one-sided t-test, own AR(1) fits.  It reads only
the committed raw arrays (`rp_real_*.npz`), the committed summaries
(`rp_real.json`, `rp_nulls.json`, `rp_breadth_g7.json`, `panel_final.json`)
and the raw klines under `data/realpair_spot`.

Usage
    python p7_rp_adversarial_verify.py            # everything except C
    python p7_rp_adversarial_verify.py a b d e f  # pick checks
    python p7_rp_adversarial_verify.py c IOST/KSM,AAVE/COMP 20

Checks
    A  D_trip / P2 / P5 / the Gamma0 + 2Gamma1 decomposition, recomputed from
       the raw per-anchor arrays with a hand-written two-way batch split; plus
       the quadratic term's share of the pooled D_trip, and the same statistics
       restricted to anchors whose TRAINING window lies entirely after the
       screening split.
    B  Engle-Granger and the G7 gate, with an ADF lag-length sweep (0/6/24/48),
       to test whether the NOT-RUN verdict is a specification artifact.
    C  V9 (the G7 pass rate on exact Model M) with a SUB-GATE breakdown, at
       three calibrations: kappa_full (what the code uses), kappa_heldout (what
       the results document says it uses) and kappa_screen (V9b).  Slow.
    D  The kappa collapse, on a fresh random 400-pair subsample, with two
       different kappa estimators.
    E  The Z_beta blindness sweep, extended two decades past the round's grid.
    F  The 146-pair chi-stability figures quoted in results section 4(ii)
       (corr 0.833 / Spearman 0.710 / 24 sign flips), which no committed script
       computes -- and the same figures at the FROZEN beta versus the
       FULL-SAMPLE refitted beta.

Verdict and the full list of findings: ROADMAP.md, section "Hedge-ratio
real-pair test -- adversarial verification, 2026-08-11".
"""
import itertools
import json
import os
import sys

import numpy as np
from scipy.signal import lfilter
from scipy.stats import spearmanr
from scipy.stats import t as tdist
from statsmodels.tsa.adfvalues import mackinnonp

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data", "realpair_spot")
OUTD = os.path.join(ROOT, "applications", "problem7_statarb_realpair", "results")
BPD, FEE = 24, 0.00075
SPANS = [112, 224, 448, 730]
G1_CONST = 10.758257848201532
G3_CONST = 197.129138132965


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def jload(name):
    return json.load(open(os.path.join(OUTD, name)))


def load_pair(A, B):
    za = np.load(os.path.join(DATA, f"{A}_spot_1h.npz"))
    zb = np.load(os.path.join(DATA, f"{B}_spot_1h.npz"))
    t, ia, ib = np.intersect1d(za["open_time_ms"], zb["open_time_ms"],
                               return_indices=True)
    return (t, np.log(za["close"][ia].astype(np.float64)),
            np.log(zb["close"][ib].astype(np.float64)))


def npz(key):
    return np.load(os.path.join(OUTD, f"rp_real_{key.replace('/', '_')}.npz"))


def ols_b(y, x):
    xc = x - x.mean()
    return float(xc @ (y - y.mean())) / float(xc @ xc)


def split2(x):
    """Hand-written two-way batch split (np.array_split is not used anywhere)."""
    h = (len(x) + 1) // 2
    return np.array([x[:h].mean(), x[h:].mean()])


def adf_t(r, nlag=24):
    """ADF t-statistic on r, constant + nlag lagged differences.  Own OLS."""
    dr = np.diff(r)
    n = dr.size
    y = dr[nlag:]
    cols = [r[nlag:-1], np.ones(y.size)] + [dr[nlag - j:n - j]
                                            for j in range(1, nlag + 1)]
    X = np.column_stack(cols)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    s2 = (e @ e) / (y.size - X.shape[1])
    return b[0] / np.sqrt(s2 * np.linalg.inv(X.T @ X)[0, 0])


def eg_p(y, x, nlag=24):
    b = ols_b(y, x)
    r = y - b * x
    return mackinnonp(adf_t(r - r.mean(), nlag), regression="c", N=2), b, r


def ar1_kappa(r):
    r = r - r.mean()
    rho = float(r[:-1] @ r[1:]) / float(r[:-1] @ r[:-1])
    return -np.log(min(max(rho, 1e-9), 1 - 1e-12))


def acf_kappa(r, h):
    r = r - r.mean()
    a = float(r[h:] @ r[:-h]) / float(r @ r)
    return -np.log(max(a, 1e-9)) / h


def sim_modelM(rng, reps, n, kappa, s, sigB, chi, drift, b0sd=0.0):
    """Exact bar transition; PA = X + beta0_t PB with beta0 a RW (0 if b0sd=0)."""
    z1 = rng.standard_normal((reps, n))
    PB = np.cumsum(sigB * z1 + drift, axis=1)
    ek = np.exp(-kappa)
    sd_i = s * np.sqrt(1 - ek ** 2)
    r = np.sqrt(2.0) * (1 - ek) / (np.sqrt(kappa) * np.sqrt(1 - ek ** 2))
    rho = float(np.clip(chi * r, -0.999999, 0.999999))
    z2 = rng.standard_normal((reps, n))
    inn = sd_i * (rho * z1 + np.sqrt(1 - rho ** 2) * z2)
    inn[:, 0] += ek * rng.standard_normal(reps) * s
    X = lfilter([1.0], [1.0, -ek], inn, axis=1)
    if b0sd > 0:
        b0 = np.cumsum(rng.standard_normal((reps, n)) * b0sd, axis=1)
        return X + b0 * PB, PB, b0
    return X, PB, np.zeros((reps, 1))


# --------------------------------------------------------------------------
# A -- the exploratory statistics, from the raw arrays
# --------------------------------------------------------------------------
def check_A():
    real = jload("rp_real.json")
    nulls = jload("rp_nulls.json")
    keys = list(real["pairs"])
    anc = npz(keys[0])["anchors"]
    ns = real["pairs"][keys[0]]["held_out_start"]

    print("\n== A1  D_trip per pair and pooled, own batching ==")
    for Td in SPANS:
        per, bms = [], []
        for k in keys:
            z = npz(k)
            d = (z[f"T{Td}_kappa"] * Td * BPD
                 * (z[f"T{Td}_m_full"] ** 2 - z[f"T{Td}_m_op1"] ** 2) / 2.0)
            per.append(d.mean())
            bms.append(split2(d))
        bm = np.concatenate(bms)
        t = bm.mean() / (bm.std(ddof=1) / np.sqrt(bm.size))
        print(f"  T={Td:4d}d pooled {np.mean(per):7.4f}  "
              f"{sum(x > 0 for x in per)}/6 positive  t={t:6.3f}  "
              f"p={1 - tdist.cdf(t, bm.size - 1):.4f}   "
              f"{[round(x, 3) for x in per]}")

    print("\n== A2  the decomposition: quadratic term's share of pooled D_trip ==")
    for Td in SPANS:
        q, c = [], []
        for k in keys:
            z = npz(k)
            Th = z[f"T{Td}_kappa"] * Td * BPD
            q.append(np.mean(Th * z[f"T{Td}_nu"] ** 2 / 2))
            c.append(np.mean(Th * z[f"T{Td}_m_op1"] * z[f"T{Td}_nu"]))
        print(f"  T={Td:4d}d  mean quad {np.mean(q):7.4f} (>= 0 anchor by "
              f"anchor)  mean cross {np.mean(c):+7.4f}  -> quad is "
              f"{100 * np.mean(q) / (np.mean(q) + np.mean(c)):5.1f} % of the pooled value")

    print("\n== A3  the cross term against the MATCHED NULL, not the closed form ==")
    for k in keys:
        z = npz(k)
        Th = z["T224_kappa"] * 224 * BPD
        rc = float(np.mean(Th * z["T224_m_op1"] * z["T224_nu"]))
        dc = nulls["pairs"][k]["N1"]["Dc224"]
        print(f"  {k:12s} real {rc:+7.3f}   N1 5-95 % "
              f"[{dc['q05']:+.3f},{dc['q95']:+.3f}]  "
              f"{'IN ' if dc['q05'] <= rc <= dc['q95'] else 'OUT'}")

    print("\n== A4  P2 (level of Gamma_2) and the width of the band it is graded in ==")
    for k in keys:
        z = npz(k)
        g2 = float(np.mean(z["T224_e_hat"] ** 2) * np.median(z["T224_sigB"]) ** 2
                   * np.median(z["T224_kappa"]) * (224 * BPD) ** 2
                   / (2 * np.median(z["T224_s_L"]) ** 2))
        nn = nulls["pairs"][k]["N1"]["G2_224"]
        lo, hi = nn["q05"] / nn["med"], nn["q95"] / nn["med"]
        print(f"  {k:12s} ratio {g2 / nn['med']:6.3f}  band [{lo:.3f},{hi:.3f}]"
              f" (a factor of {hi / lo:.1f})  "
              f"{'IN ' if lo <= g2 / nn['med'] <= hi else 'OUT'}")

    print("\n== A5  P5 (induced random-walk share) ==")
    for k in keys:
        nn = nulls["pairs"][k]["N1"]["rw_224"]
        rw = float(np.mean(npz(k)["T224_rw"]))
        print(f"  {k:12s} RW {rw:.4f}  N1 med {nn['med']:.4f} "
              f"[{nn['q05']:.4f},{nn['q95']:.4f}]  "
              f"{'IN ' if nn['q05'] <= rw <= nn['q95'] else 'OUT'}")

    print("\n== A6  does the null reproduce the REAL anchor-local kappa_hat? ==")
    for k in keys:
        rk = float(np.median(npz(k)["T224_kappa"]))
        nn = nulls["pairs"][k]["N1"]["kap_224"]
        print(f"  {k:12s} real {rk:.3e}  N1 [{nn['q05']:.3e},{nn['q95']:.3e}]"
              f"  {'IN ' if nn['q05'] <= rk <= nn['q95'] else 'OUT (high)'}"
              f"   (D_trip and Ghat_2 are both linear in Theta_hat = kappa_hat T)")

    print("\n== A7  training windows that reach back into the SCREENING sample ==")
    for Td in SPANS:
        print(f"  T={Td:4d}d: {100 * np.mean((anc - Td * BPD) < ns):5.1f} % of anchors")
    print("  restricted to anchors whose training window is entirely post-split:")
    for Td in SPANS:
        clean = (anc - Td * BPD) >= ns
        per, bms = [], []
        for k in keys:
            z = npz(k)
            d = (z[f"T{Td}_kappa"] * Td * BPD
                 * (z[f"T{Td}_m_full"] ** 2 - z[f"T{Td}_m_op1"] ** 2) / 2.0)[clean]
            per.append(d.mean())
            bms.append(split2(d))
        bm = np.concatenate(bms)
        t = bm.mean() / (bm.std(ddof=1) / np.sqrt(bm.size))
        print(f"    T={Td:4d}d  n={clean.sum():3d} anchors  pooled "
              f"{np.mean(per):7.4f}  {sum(x > 0 for x in per)}/6 positive  "
              f"p={1 - tdist.cdf(t, bm.size - 1):.4f}")


# --------------------------------------------------------------------------
# B -- G7 with an ADF lag sweep
# --------------------------------------------------------------------------
def check_B(lags=(0, 6, 24, 48)):
    print("\n== B  G7 (T_max = 730 d) with an independent EG and an ADF lag sweep ==")
    panel = jload("panel_final.json")["panel"]
    w = 730 * BPD
    for row in panel:
        A, B = row["A"], row["B"]
        key = f"{A[:-4]}/{B[:-4]}"
        _, PA, PB = load_pair(A, B)
        n = PA.size
        ns = int(n * 0.40)
        anc = np.arange(ns, n - 28 * BPD + 1, 7 * BPD)
        c_scr = 2 * FEE * (1 + abs(row["beta"])) / row["s"]
        cells = []
        for nlag in lags:
            ps = np.empty(anc.size)
            okc = np.empty(anc.size, bool)
            okd = np.empty(anc.size, bool)
            for i, e in enumerate(anc):
                y, x = PA[int(e) - w:e], PB[int(e) - w:e]
                p, b, r = eg_p(y, x, nlag)
                ps[i] = p
                cl = 2 * FEE * (1 + abs(b)) / float(r.std(ddof=1))
                okc[i] = (c_scr / 3.0) <= cl <= (3.0 * c_scr)
                d = np.diff(x)
                okd[i] = abs(d.mean()) * np.sqrt(d.size) / d.std(ddof=1) <= 1.5
            cells.append((nlag, (ps <= 0.05).mean(),
                          ((ps <= 0.05) & okc & okd).mean()))
        print(f"  {key:12s} " + "  ".join(
            f"lag{L}: EG {e:.3f} ALL {a:.3f}" for L, e, a in cells))
    print("  (section 9.4 fires iff a majority of pairs are below 0.50)")


# --------------------------------------------------------------------------
# C -- V9 with a sub-gate breakdown, at three calibrations
# --------------------------------------------------------------------------
def check_C(pairs, reps=20, stride=4):
    print("\n== C  V9 on exact Model M, sub-gate by sub-gate, three calibrations ==")
    real = jload("rp_real.json")
    w = 730 * BPD
    for key in pairs:
        rec = real["pairs"][key]
        n, ns = rec["n"], rec["held_out_start"]
        anc = np.arange(ns, n - 28 * BPD + 1, 7 * BPD)[::stride]
        c_scr = rec["c_screen"]
        cals = (("kappa_FULL (what the code uses)", "full"),
                ("kappa_HELDOUT (what the doc says)", "heldout"),
                ("kappa_SCREEN (V9b)", "screen"))
        for label, tag in cals:
            kap, s = rec[f"kappa_{tag}"], rec[f"s_{tag}"]
            sig, chi = rec[f"sigB_{tag}"], rec[f"chi_{tag}"]
            rng = np.random.default_rng(11)
            PAs, PBs, _ = sim_modelM(rng, reps, n, kap, s, sig, chi,
                                     rec["driftB_full"])
            A_, C_, D_, T_ = [], [], [], []
            for i in range(reps):
                eg = np.empty(anc.size)
                cc = np.empty(anc.size)
                dd = np.empty(anc.size)
                for j, e in enumerate(anc):
                    y, x = PAs[i][int(e) - w:e], PBs[i][int(e) - w:e]
                    p, b, r = eg_p(y, x)
                    eg[j] = p
                    cc[j] = 2 * FEE * (1 + abs(b)) / float(r.std(ddof=1))
                    d = np.diff(x)
                    dd[j] = abs(d.mean()) * np.sqrt(d.size) / d.std(ddof=1)
                g1, gc, gd = eg <= 0.05, (cc <= 3 * c_scr) & (cc >= c_scr / 3), dd <= 1.5
                A_.append(g1.mean())
                C_.append(gc.mean())
                D_.append(gd.mean())
                T_.append((g1 & gc & gd).mean())
            print(f"  {key:11s} {label:34s} EG {np.median(A_):.3f}  "
                  f"cGate {np.median(C_):.3f}  drift {np.median(D_):.3f}  "
                  f"ALL {np.median(T_):.3f} "
                  f"[{np.quantile(T_, .05):.3f},{np.quantile(T_, .95):.3f}]")
        print(f"  {key:11s} REAL admissible fraction {rec['admissible_frac']:.3f}")


# --------------------------------------------------------------------------
# D -- the kappa collapse on a fresh subsample
# --------------------------------------------------------------------------
def check_D(nsub=400, seed=3):
    print("\n== D  kappa collapse, fresh random subsample, two estimators ==")
    syms = sorted(f.replace("_spot_1h.npz", "") for f in os.listdir(DATA)
                  if f.endswith("_spot_1h.npz"))
    cache = {}
    for s in syms:
        z = np.load(os.path.join(DATA, f"{s}_spot_1h.npz"))
        cache[s] = (z["open_time_ms"], np.log(z["close"].astype(np.float64)))
    scr = {(r["A"], r["B"]): r for r in jload("screen2.json")}
    old = {(r["A"], r["B"]): r for r in jload("screen_all_pairs.json")}
    thr = jload("panel_final.json")["threshold"]
    rng = np.random.default_rng(seed)
    allp = list(itertools.combinations(syms, 2))
    sub = [allp[i] for i in rng.choice(len(allp), nsub, replace=False)]
    S, H, S2, H2, ADM = [], [], [], [], []
    for A, B in sub:
        r = scr.get((A, B)) or scr.get((B, A))
        if r is None:
            continue
        ta, la = cache[r["A"]]
        tb, lb = cache[r["B"]]
        t, ia, ib = np.intersect1d(ta, tb, return_indices=True)
        y, x = la[ia], lb[ib]
        ns = int(t.size * 0.40)
        b = ols_b(y[:ns], x[:ns])
        rs, rh = y[:ns] - b * x[:ns], y[ns:] - b * x[ns:]
        S.append(ar1_kappa(rs) * 17520)
        H.append(ar1_kappa(rh) * 17520)
        S2.append(acf_kappa(rs, 168) * 17520)
        H2.append(acf_kappa(rh, 168) * 17520)
        o = old[(r["A"], r["B"])]
        ADM.append(bool(r["eg_p"] <= 0.01 and o["adfB_p"] > 0.10
                        and o["drift_tn"] <= 1.5 and o["corr_u"] >= 0.97
                        and r["kappa_mle"] * 17520 >= 12 and r["z_beta"] <= thr))
    S, H, S2, H2, ADM = map(np.array, (S, H, S2, H2, ADM))
    print(f"  n={S.size}, admissible {ADM.sum()}")
    print(f"  AR(1) lag-1 : Theta@730d {np.median(S):7.2f} -> {np.median(H):6.2f}"
          f"   ratio {np.median(H / S):.3f}   frac >= 12 OOS {np.mean(H >= 12):.3f}")
    print(f"  ACF h=168   : Theta@730d {np.median(S2):7.2f} -> {np.median(H2):6.2f}"
          f"   ratio {np.median(H2 / S2):.3f}")
    for nm, m in (("admitted", ADM), ("rejected", ~ADM)):
        print(f"    {nm:9s} n={m.sum():4d}  {np.median(S[m]):7.2f} -> "
              f"{np.median(H[m]):6.2f}  ratio {np.median((H / S)[m]):.3f}  "
              f"frac >= 12 OOS {np.mean(H[m] >= 12):.3f}")


# --------------------------------------------------------------------------
# E -- Z_beta blindness, extended
# --------------------------------------------------------------------------
def check_E(key="IOST/KSM", reps=60):
    print("\n== E  Z_beta against a genuine beta0 random walk (extended sweep) ==")
    rec = jload("rp_real.json")["pairs"][key]
    n, ns = rec["n"], rec["held_out_start"]

    def zb(PA, PB, lo, hi):
        nb = (hi - lo) // 3
        bs, sp = [], []
        for k in range(3):
            a, b = lo + k * nb, lo + (k + 1) * nb
            y, x = PA[a:b], PB[a:b]
            bb = ols_b(y, x)
            r = y - bb * x
            r = r - r.mean()
            kbb = ar1_kappa(r)
            sp.append(float(r.std(ddof=1)) * np.sqrt(2 * G1_CONST)
                      / (float(np.diff(x).std(ddof=1)) * np.sqrt(max(kbb, 1e-9)) * nb))
            bs.append(bb)
        return (float(np.std(bs, ddof=1) / np.mean(sp)),
                float(np.std(bs, ddof=1)), float(np.mean(sp)))

    print(f"  {key} parameters; beta0 = {rec['beta_screen']:.3f}")
    print("  sigma_beta   beta0 wander   raw sd(beta_k)   sd_pred   median Z_beta")
    for b0 in (0.0, 1e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2):
        rng = np.random.default_rng(101)
        zs, rr, pp, ww = [], [], [], []
        done = 0
        while done < reps:
            k = min(20, reps - done)
            PA, PB, b = sim_modelM(rng, k, n, rec["kappa_full"], rec["s_full"],
                                   rec["sigB_full"], rec["chi_full"],
                                   rec["driftB_full"], b0)
            for i in range(k):
                z, r_, p_ = zb(PA[i], PB[i], ns, n)
                zs.append(z)
                rr.append(r_)
                pp.append(p_)
                ww.append(b[i].max() - b[i].min() if b0 > 0 else 0.0)
            done += k
        print(f"   {b0:9.1e}   {np.median(ww):10.3f}   {np.median(rr):12.3f}   "
              f"{np.median(pp):7.3f}   {np.median(zs):6.3f}")
    print("  real held-out Z_beta:", {k: round(v["z_beta_heldout"], 2)
                                      for k, v in jload("rp_real.json")["pairs"].items()})


# --------------------------------------------------------------------------
# F -- the chi-stability figures
# --------------------------------------------------------------------------
def check_F():
    print("\n== F  chi stability: 146 admissible pairs, and the panel, at two betas ==")
    cache = {}

    def ser(s):
        if s not in cache:
            z = np.load(os.path.join(DATA, f"{s}_spot_1h.npz"))
            cache[s] = (z["open_time_ms"], np.log(z["close"].astype(np.float64)))
        return cache[s]

    def halves(A, B):
        ta, la = ser(A)
        tb, lb = ser(B)
        t, ia, ib = np.intersect1d(ta, tb, return_indices=True)
        y, x = la[ia], lb[ib]
        ns = int(t.size * 0.40)
        bs = ols_b(y[:ns], x[:ns])
        bf = ols_b(y, x)
        cs = np.corrcoef(np.diff(y[:ns] - bs * x[:ns]), np.diff(x[:ns]))[0, 1]
        ch_frozen = np.corrcoef(np.diff(y[ns:] - bs * x[ns:]), np.diff(x[ns:]))[0, 1]
        ch_full = np.corrcoef(np.diff(y[ns:] - bf * x[ns:]), np.diff(x[ns:]))[0, 1]
        return cs, ch_frozen, ch_full

    rows = jload("rp_breadth_g7.json")["pairs"]
    a = np.array([halves(r["A"], r["B"]) for r in rows])
    print(f"  146 admissible pairs, held-out chi at the FROZEN screening beta: "
          f"corr {np.corrcoef(a[:, 0], a[:, 1])[0, 1]:+.3f}  "
          f"spearman(chi^2) {spearmanr(a[:, 0] ** 2, a[:, 1] ** 2).statistic:+.3f}  "
          f"sign flips {int((np.sign(a[:, 0]) != np.sign(a[:, 1])).sum())}/146")
    print(f"  same, at the FULL-SAMPLE refitted beta:                     "
          f"corr {np.corrcoef(a[:, 0], a[:, 2])[0, 1]:+.3f}  "
          f"spearman(chi^2) {spearmanr(a[:, 0] ** 2, a[:, 2] ** 2).statistic:+.3f}  "
          f"sign flips {int((np.sign(a[:, 0]) != np.sign(a[:, 2])).sum())}/146")
    real = jload("rp_real.json")["pairs"]
    p = np.array([halves(v["A"], v["B"]) for v in real.values()])
    print("  PANEL: screening chi   ", [round(x, 3) for x in p[:, 0]])
    print("         held-out @ frozen beta", [round(x, 3) for x in p[:, 1]],
          f" -> chi^2 range {(p[:, 1] ** 2).max() - (p[:, 1] ** 2).min():.3f}"
          f", corr {np.corrcoef(p[:, 0], p[:, 1])[0, 1]:+.3f}")
    print("         held-out @ full beta  ", [round(x, 3) for x in p[:, 2]],
          f" -> chi^2 range {(p[:, 2] ** 2).max() - (p[:, 2] ** 2).min():.3f}"
          f", corr {np.corrcoef(p[:, 0], p[:, 2])[0, 1]:+.3f}")
    print("  (results section 9.1 clause 4 requires a chi^2 range >= 0.15)")


if __name__ == "__main__":
    args = [a.lower() for a in sys.argv[1:]] or ["a", "b", "d", "e", "f"]
    if "a" in args:
        check_A()
    if "b" in args:
        check_B()
    if "c" in args:
        ps = sys.argv[sys.argv.index("c") + 1].split(",") \
            if len(sys.argv) > sys.argv.index("c") + 1 else ["IOST/KSM"]
        rp = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 20
        check_C(ps, rp)
    if "d" in args:
        check_D()
    if "e" in args:
        check_E()
    if "f" in args:
        check_F()
