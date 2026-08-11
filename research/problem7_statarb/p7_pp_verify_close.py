"""
Round-4 (structurally pinned beta) ADVERSARIAL VERIFICATION -- part 3: the closing
pass.  Written after a session crash interrupted parts 1 (p7_pp_verify_audit.py) and
2 (p7_pp_verify_sim.py); this file closes the gaps those two left open and does NOT
redo what they already established.

Imports NOTHING from applications/problem7_statarb_pinnedpair/*.py.

  A  DATA AUTHENTICITY.  Parts 1-2 verified the round's arithmetic against its own
     .npz bars but never asked whether those bars are real prices.  Spot-check
     against publicly known US closes.

  B  A GENUINELY INDEPENDENT RECOMPUTATION.  Part 1's rebuild agreed to 0.0e0 --
     bit-identical -- which proves transcription fidelity but NOT independence.
     Redo beta_hat / s / the kappa_h ladder / ADF with statsmodels and with a
     different algebraic route, and report a nonzero, small, disagreement.

  C  IS THE STRUCTURAL PIN REAL?  The round's whole reason for existing is that
     beta_0 = 1 exactly.  Test that on SCREENING data only: (i) ADF on x = pA - pB;
     (ii) the measured beta_hat - 1 against its own exact-Model-M sampling
     distribution at the pair's measured (kappa_inf, s, sigma_B, chi).

  D  THE EIV CLAIM, AT REAL PARAMETERS.  The pre-registration asserts the
     errors-in-variables term is "= 0.13 of Proposition 1's endogeneity bias at
     SPY/IVV-like parameters".  Recompute the ratio at every pair's own measured
     noise share.

  E  BOUNDARY FOCUS RE-RUNS.  Part 2's S3 used R = 40 and disagreed with the round
     at HEI/HEI-A@1512 (0.539 vs 0.424) -- either value flips a PASS.  Re-run every
     near-boundary (pair, T) cell at high R.

  F  THE JOINT (T) FRONTIER -- the decisive test of "was NOT RUN avoidable?".  Part 2's
     S4 found the round's clause-2 power failure is AVOIDABLE: at T = 126 the pooled
     power is 0.889 = 0.80.  So the two NOT-RUN clauses must be evaluated at the SAME
     T.  Measure the anchor-local gate at every T on the same panel and ask whether
     ANY T satisfies clause 1 and clause 2 together.

  G  NON-TAUTOLOGY OF THE PRIMARY.  Round 3's P4 was near-tautological.  Check P1
     is identically zero under OP1-only (beta known) and flips sign with chi.

  H  KAPPA_INF BIAS, PAIR BY PAIR, AND THE BIAS-CORRECTED FRONTIER.  Part 2's S1
     showed the ladder-OLS intercept is biased HIGH by 1.14-3.75x.  Measure the bias
     at each pair's own (half-life, n_screen, noise share) and re-evaluate clause 1
     with the corrected Theta.

  I  A CORRECTED LOOK-AHEAD / SEED SCAN.  Part 1's regex flagged hash() in three
     scripts.  Rescan with an AST walk that ignores strings and comments.
"""
import ast
import datetime as dt
import json
import os
import sys

import numpy as np
from scipy.signal import lfilter
from scipy.stats import norm
from statsmodels.tsa.adfvalues import mackinnonp
from statsmodels.tsa.stattools import acf, adfuller
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
APP = os.path.join(ROOT, "applications", "problem7_statarb_pinnedpair")
RES = os.path.join(APP, "results")
DATA = os.path.join(ROOT, "data", "pinnedpair")
OUT = os.path.join(RES, "verify_close.json")

SEED = 424242024            # not the round's 20260812, not part 2's 77712026
G1 = 10.758257848201532
ALPHA = 0.05
DRIFT_T_MAX = 2.0
H_LADDER = [1, 2, 5, 10, 21, 42, 63]
START_TS = 1262304000
SPLIT = 0.40

FOCUS = ["Z_ZG", "HEI_HEIA", "EEM_IEMG", "GOOG_GOOGL", "EFA_IEFA",
         "SPY_IVV", "SPY_VOO", "MDY_IJH", "VTI_SCHB", "VTI_ITOT"]
PANEL8 = ["SPY_IVV", "SPY_VOO", "VTI_SCHB", "MDY_IJH", "Z_ZG", "EEM_IEMG",
          "HEI_HEIA", "GOOG_GOOGL"]

# publicly known US closes (split-adjusted, as Yahoo serves them)
KNOWN = [("SPY", "2020-01-02", 324.87), ("SPY", "2024-01-02", 472.65),
         ("BRK_B", "2020-01-02", 228.39), ("GOOGL", "2020-01-02", 68.434),
         ("GLD", "2020-01-02", 143.95), ("QQQ", "2020-01-02", 216.16),
         ("IVV", "2024-01-02", 475.31)]


# ---------------------------------------------------------------------------
def load(t):
    return np.load(os.path.join(DATA, t.replace("-", "_") + ".npz"))


def screen_series(ta, tb):
    """Common screening (first 40 %) log prices, rebuilt from raw bars."""
    A, B = load(ta), load(tb)
    ts, ia, ib = np.intersect1d(A["ts"], B["ts"], return_indices=True)
    sel = ts >= START_TS
    ts, ia, ib = ts[sel], ia[sel], ib[sel]
    ca, cb = A["close"][ia], B["close"][ib]
    ok = np.isfinite(ca) & np.isfinite(cb) & (ca > 0) & (cb > 0)
    ts, ca, cb = ts[ok], ca[ok], cb[ok]
    diff = ~np.isclose(ca, cb, rtol=1e-9, atol=0.0)
    i0 = diff.size
    for i in range(0, diff.size - 60):
        if diff[i:i + 60].mean() >= 0.95:
            i0 = i
            break
    ts, ca, cb = ts[i0:], ca[i0:], cb[i0:]
    n = ts.size
    sn = int(SPLIT * n)
    return ts, np.log(ca), np.log(cb), n, sn


# --- an independently-written prefix-sum DF, validated against plain OLS ------
def df_t_pref(x, ends, T):
    x = np.asarray(x, float)
    y, d = x[:-1], np.diff(x)
    n_ = y.size
    c = lambda v: np.concatenate(([0.0], np.cumsum(v)))
    S1 = np.arange(n_ + 1, dtype=float)
    Sy, Syy, Sd, Syd, Sdd = c(y), c(y * y), c(d), c(y * d), c(d * d)
    out = np.full(len(ends), np.nan)
    for k, e in enumerate(ends):
        lo, hi = e - T, e - 1
        if lo < 0 or hi > n_:
            continue
        m = S1[hi] - S1[lo]
        if m < 30:
            continue
        sy, syy = Sy[hi] - Sy[lo], Syy[hi] - Syy[lo]
        sd_, syd, sdd = Sd[hi] - Sd[lo], Syd[hi] - Syd[lo], Sdd[hi] - Sdd[lo]
        den = syy - sy * sy / m
        if den <= 0:
            continue
        num = syd - sy * sd_ / m
        b = num / den
        sse = (sdd - sd_ * sd_ / m) - b * num
        if sse <= 0 or m - 2 <= 0:
            continue
        out[k] = b / np.sqrt(sse / (m - 2) / den)
    return out


def ou_model_m(rng, R, n, kappa, s, sigma_B, chi_inn):
    """Exact-transition Model M, vectorised over R paths.  Returns (X, PB).

    The AR(1) recursion is done with `lfilter` rather than a Python loop -- same
    arithmetic, ~100x faster; checked against the explicit loop in `_selfcheck_ou`.
    """
    rho = np.exp(-kappa)
    sd = s * np.sqrt(1.0 - rho * rho)
    z1 = rng.standard_normal((R, n))
    z2 = rng.standard_normal((R, n))
    eX = chi_inn * z1 + np.sqrt(max(1.0 - chi_inn ** 2, 0.0)) * z2
    PB = np.cumsum(sigma_B * z1, axis=1)
    PB -= PB[:, [0]]
    inn = sd * eX
    inn[:, 0] = s * rng.standard_normal(R)
    X = lfilter([1.0], [1.0, -rho], inn, axis=1)
    return X, PB


def chi_inn_for(target, kappa, s=None, sigma_B=None, seed=5):
    """Innovation corr reproducing corr(dX, dPB) = target.

    CLOSED FORM, derived here rather than solved numerically:
        dX_t = (rho-1) X_{t-1} + sd * eX_t ,  dPB_t = sigma_B * eB_t
        cov(dX, dPB) = sd * chi_inn * sigma_B ,  sd = s*sqrt(1-rho^2)
        var(dX)      = (1-rho)^2 s^2 + sd^2 = 2 s^2 (1-rho)
      => corr(dX,dPB) = chi_inn * sqrt((1+rho)/2) .
    Scale-free in s and sigma_B, which the numerical solve also found but paid
    2.4M Python-loop steps per call for.  Validated against MC in `_selfcheck_chi`.
    """
    if not np.isfinite(target):
        return 0.0
    tgt = float(np.clip(target, -0.9, 0.9))
    rho = np.exp(-kappa)
    return float(np.clip(tgt / np.sqrt((1.0 + rho) / 2.0), -0.995, 0.995))


def _selfcheck_chi():
    """MC check of the closed-form chi_inn_for at three (kappa, chi) points."""
    rows = []
    for kap in (0.005, 0.022, 0.10):
        for tgt in (-0.35, 0.20):
            ci = chi_inn_for(tgt, kap)
            rng = np.random.default_rng([SEED, 99])
            X, PB = ou_model_m(rng, 1, 400000, kap, 0.02, 0.012, ci)
            got = float(np.corrcoef(np.diff(X[0]), np.diff(PB[0]))[0, 1])
            rows.append({"kappa": kap, "target": tgt, "chi_inn": ci,
                         "realised_corr": got, "abs_err": abs(got - tgt)})
    return rows


def _selfcheck_ou():
    """lfilter recursion vs an explicit Python loop, same innovations."""
    rng = np.random.default_rng([SEED, 98])
    kap, s, sB = 0.02, 0.03, 0.01
    X, PB = ou_model_m(np.random.default_rng([SEED, 97]), 3, 500, kap, s, sB, 0.3)
    rho = np.exp(-kap)
    Y = np.empty_like(X)
    Y[:, 0] = X[:, 0]
    inn = X[:, 1:] - rho * X[:, :-1]
    for i in range(1, X.shape[1]):
        Y[:, i] = rho * Y[:, i - 1] + inn[:, i - 1]
    return float(np.max(np.abs(X - Y)))


def gate_frac(X, PB, T, ends, s_ref):
    """Admissible fraction for ONE path: ADF at beta0=1, leg-B drift, c-stability."""
    t = df_t_pref(X, ends, T)
    ok = np.array([np.isfinite(v) and mackinnonp(v, regression="c", N=1) <= ALPHA
                   for v in t])
    dB = np.diff(PB)
    for k, e in enumerate(ends):
        if not ok[k]:
            continue
        w = dB[e - T:e - 1]
        if abs(w.mean()) * np.sqrt(w.size) / w.std(ddof=1) > DRIFT_T_MAX:
            ok[k] = False
            continue
        sw = np.std(X[e - T:e], ddof=1)
        if not (s_ref / 3.0 <= sw <= 3.0 * s_ref):
            ok[k] = False
    return float(np.mean(ok))


def ladder_kinf(x):
    xc = x - x.mean()
    v0 = float(xc @ xc)
    hs, ks = [], []
    for h in H_LADDER:
        if xc.size > h + 30:
            r = float(xc[h:] @ xc[:-h]) / v0
            k = -np.log(max(r, 1e-9)) / h
            if k > 0:
                hs.append(h); ks.append(k)
    if len(hs) < 3:
        return np.nan, np.nan
    hs, ks = np.array(hs, float), np.array(ks, float)
    b = np.linalg.lstsq(np.column_stack([np.ones_like(hs), 1.0 / hs]), ks,
                        rcond=None)[0]
    kinf = max(float(b[0]), 1e-6)
    r = float(np.exp(max(float(b[1]), 0.0)) - 1.0)
    return kinf, r / (1.0 + r)


# ===========================================================================
def part_A():
    rows = []
    for tick, day, ref in KNOWN:
        f = os.path.join(DATA, tick + ".npz")
        if not os.path.exists(f):
            rows.append({"ticker": tick, "date": day, "status": "no file"})
            continue
        z = np.load(f)
        tt = int(dt.datetime.strptime(day, "%Y-%m-%d")
                 .replace(tzinfo=dt.timezone.utc).timestamp())
        i = int(np.searchsorted(z["ts"], tt))
        got = float(z["close"][i])
        rows.append({"ticker": tick, "date": day,
                     "date_in_file": str(dt.datetime.fromtimestamp(
                         int(z["ts"][i]), dt.timezone.utc).date()),
                     "close_in_file": got, "public_close": ref,
                     "rel_err": abs(got - ref) / ref})
    return {"spot_checks": rows,
            "worst_rel_err": max((r["rel_err"] for r in rows if "rel_err" in r),
                                 default=None)}


def part_B(scr, ki):
    """statsmodels / different-algebra recomputation of the screening record."""
    rows = {}
    for tag in FOCUS:
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        ts, pa, pb, n, sn = screen_series(sv["A"], sv["B"])
        pas, pbs = pa[:sn], pb[:sn]
        # beta via statsmodels OLS with an explicit constant
        m = sm.OLS(pas, sm.add_constant(pbs)).fit()
        beta_sm = float(m.params[1])
        x = pas - pbs
        s_sm = float(np.sqrt(np.sum((x - x.mean()) ** 2) / (x.size - 1)))
        # kappa ladder via statsmodels acf (FFT-based, different algebra)
        a = acf(x, nlags=max(H_LADDER), fft=True)
        hs = np.array([h for h in H_LADDER if a[h] > 0], float)
        ks = np.array([-np.log(a[h]) / h for h in H_LADDER if a[h] > 0])
        b = np.linalg.lstsq(np.column_stack([np.ones_like(hs), 1.0 / hs]), ks,
                            rcond=None)[0]
        kinf_sm = max(float(b[0]), 1e-6)
        r = float(np.exp(max(float(b[1]), 0.0)) - 1.0)
        rows[tag] = {
            "n_common": int(n), "n_screen": int(sn),
            "beta_statsmodels": beta_sm, "beta_committed": sv["beta_hat_screen"],
            "beta_reldiff": abs(beta_sm - sv["beta_hat_screen"])
                            / abs(sv["beta_hat_screen"]),
            "s_statsmodels": s_sm, "s_committed": sv["s"],
            "s_reldiff": abs(s_sm - sv["s"]) / sv["s"],
            "kinf_acf_fft": kinf_sm, "kinf_committed": v["kinf"],
            "kinf_reldiff": abs(kinf_sm - v["kinf"]) / v["kinf"],
            "noise_acf_fft": r / (1.0 + r), "noise_committed": v["noise_share"],
            "n_common_committed": v["n"]}
    return {"per_pair": rows,
            "worst_beta_reldiff": max(r["beta_reldiff"] for r in rows.values()),
            "worst_s_reldiff": max(r["s_reldiff"] for r in rows.values()),
            "worst_kinf_reldiff": max(r["kinf_reldiff"] for r in rows.values())}


def part_C(scr, ki):
    """Is beta_0 = 1 empirically supported?  Screening data only."""
    rows = {}
    for tag in FOCUS:
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        ts, pa, pb, n, sn = screen_series(sv["A"], sv["B"])
        x = (pa - pb)[:sn]
        adf_pin = adfuller(x, maxlag=0, regression="c", autolag=None)
        # sub-block ADF, screening thirds
        blocks = []
        for j in range(3):
            xb = x[j * (sn // 3):(j + 1) * (sn // 3)]
            blocks.append(float(adfuller(xb, maxlag=0, regression="c",
                                         autolag=None)[1]))
        # the measured beta_hat - 1 against its own Model-M sampling law
        kap, s, sB = v["kinf"], sv["s"], sv["sigma_B"]
        ci = chi_inn_for(sv["chi_hat"], kap, s, sB, seed=SEED + 3)
        rng = np.random.default_rng([SEED, 31, len(tag)])
        R = 800
        X, PB = ou_model_m(rng, R, sn, kap, s, sB, ci)
        PA = X + PB
        e = np.empty(R)
        for r_ in range(R):
            z = PB[r_] - PB[r_].mean()
            e[r_] = z @ (PA[r_] - PA[r_].mean()) / (z @ z) - 1.0
        obs = sv["beta_hat_screen"] - 1.0
        rows[tag] = {
            "beta_hat_minus_1": obs,
            "adf_p_at_beta0_screening": float(adf_pin[1]),
            "adf_t_at_beta0_screening": float(adf_pin[0]),
            "adf_p_screening_thirds": blocks,
            "modelM_e_sd": float(e.std()), "modelM_e_mean": float(e.mean()),
            "z_vs_modelM": float((obs - e.mean()) / e.std()),
            "quantile_in_modelM": float(np.mean(e <= obs)),
            "pin_rejected_2sided_1pct": bool(abs((obs - e.mean()) / e.std())
                                             > 2.5758)}
    return rows


def part_D(scr, ki):
    """EIV term vs Proposition 1's endogeneity bias, at measured parameters."""
    rows = {}
    for tag, v in ki.items():
        sv = scr[v["fam"]][tag]
        kap, s, sB, chi = v["kinf"], sv["s"], sv["sigma_B"], sv["chi_hat"]
        ns = v["noise_share"]
        om2 = ns * s * s                       # print-noise variance in the level
        for T in (504, 1008):
            endog = chi * G1 / 2 * (s * np.sqrt(2 * kap)) / (kap * sB * T)
            eiv = -(om2) * G1 / (sB * sB * T)
            rows.setdefault(tag, {})[f"T{T}"] = {
                "pred_endogeneity": float(endog), "pred_eiv": float(eiv),
                "ratio_abs": float(abs(eiv) / abs(endog)) if endog else None}
        rows[tag]["noise_share"] = ns
        rows[tag]["chi_hat"] = chi
    ratios = {k: v["T504"]["ratio_abs"] for k, v in rows.items()
              if v["T504"]["ratio_abs"] is not None}
    return {"per_pair": rows,
            "ratio_T504_min": min(ratios.values()),
            "ratio_T504_max": max(ratios.values()),
            "ratio_T504_SPY_IVV": ratios.get("SPY_IVV"),
            "n_pairs_eiv_dominates": sum(1 for r in ratios.values() if r > 1.0),
            "n_pairs": len(ratios),
            "clean5_ratios": {k: ratios[k] for k in
                              ["Z_ZG", "HEI_HEIA", "EEM_IEMG", "GOOG_GOOGL",
                               "EFA_IEFA"] if k in ratios}}


def part_E(scr, ki, pc2, R=250):
    """High-R re-run of every near-boundary (pair, T) gate cell."""
    cells = []
    for tag in FOCUS:
        rec = pc2["pairs"][tag]
        for T, g in rec["gate"].items():
            pf = g.get("pass_frac_median")
            if pf is None:
                continue
            if 0.20 <= pf <= 0.80:
                cells.append((tag, int(T[1:]), pf))
    out = {}
    for tag, T, pf in cells:
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        kap, s, sB = v["kinf"], sv["s"], sv["sigma_B"]
        n_h = v["n_h"]
        ci = chi_inn_for(sv["chi_hat"], kap, s, sB, seed=SEED + 4)
        ends = np.arange(T, n_h - 42 + 1, 5)
        rng = np.random.default_rng([SEED, 51, T, len(tag)])
        fr = []
        B = 25
        for b0 in range(0, R, B):
            rr = min(B, R - b0)
            X, PB = ou_model_m(rng, rr, n_h, kap, s, sB, ci)
            for r_ in range(rr):
                fr.append(gate_frac(X[r_], PB[r_], T, ends, s))
        fr = np.array(fr)
        out[f"{tag}@{T}"] = {
            "Theta_inf": float(kap * T), "R": R, "n_anchors": int(ends.size),
            "median": float(np.median(fr)), "mean": float(fr.mean()),
            "q05": float(np.quantile(fr, 0.05)),
            "q95": float(np.quantile(fr, 0.95)),
            "round4_median": pf,
            "PASS_50pct": bool(np.median(fr) >= 0.50),
            "round4_PASS": bool(pf >= 0.50)}
        print(f"   E {tag}@{T}: mine {np.median(fr):.3f}  round4 {pf:.3f}")
    return out


def bhat_over_disjoint(PA, PB, T, kap, s, sB):
    n = PA.size
    vals = [((lambda z, y: z @ (y - y.mean()) / (z @ z) - 1.0)(
        PB[st:st + T] - PB[st:st + T].mean(), PA[st:st + T])) * kap * sB * T / s
        for st in range(0, n - T + 1, T)]
    return float(np.mean(vals)), len(vals)


def part_F(scr, ki, tgrid=(126, 252, 504, 756, 1008, 1512), R_gate=60, R_stat=600):
    """Clause 1 and clause 2 evaluated at the SAME T.  Is any T jointly feasible?"""
    ci_cache = {}
    for tag in PANEL8:
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        ci_cache[tag] = chi_inn_for(sv["chi_hat"], v["kinf"])
    per_T = {}
    for T in tgrid:
        gate, zs, det = {}, [], {}
        for tag in PANEL8:
            v = ki[tag]
            sv = scr[v["fam"]][tag]
            kap, s, sB, chi = v["kinf"], sv["s"], sv["sigma_B"], sv["chi_hat"]
            n_h = v["n_h"]
            ci = ci_cache[tag]
            # ---- clause 1 side: anchor-local gate at this T
            ends = np.arange(T, n_h - 42 + 1, 25)
            if ends.size >= 10:
                rng = np.random.default_rng([SEED, 61, T, len(tag), 1])
                fr = []
                X, PB = ou_model_m(rng, R_gate, n_h, kap, s, sB, ci)
                for r_ in range(R_gate):
                    fr.append(gate_frac(X[r_], PB[r_], T, ends, s))
                gm = float(np.median(fr))
            else:
                gm = None
            # ---- clause 2 side: power of the signed primary at this T
            if n_h >= 2 * T:
                rng = np.random.default_rng([SEED, 62, T, len(tag), 2])
                vals = np.empty(R_stat)
                nw = 0
                X, PB = ou_model_m(rng, R_stat, n_h, kap, s, sB, ci)
                PA = X + PB
                for r_ in range(R_stat):
                    vals[r_], nw = bhat_over_disjoint(PA[r_], PB[r_], T, kap, s, sB)
                z = float(vals.mean() / vals.std())
                zs.append(z)
                det[tag] = {"z": z, "n_windows": nw,
                            "attenuation": float(vals.mean() / (chi * G1 / 2))
                                           if chi else None}
            else:
                det[tag] = {"skip": "<2 disjoint windows"}
            gate[tag] = {"gate_median": gm, "Theta": float(kap * T),
                         "windows_tau63": float(max(n_h - T - 63, 0) / 63.0),
                         "windows_tau42": float(max(n_h - T - 42, 0) / 42.0)}
        zp = float(np.sqrt(np.sum(np.square(zs)))) if zs else 0.0
        pw = float(norm.cdf(zp - 1.959964) + norm.cdf(-zp - 1.959964))
        # clause 1 as frozen: clean+liquid pairs only, gate >= .50, >= 12 windows
        clean = ["Z_ZG", "HEI_HEIA", "EEM_IEMG", "GOOG_GOOGL", "EFA_IEFA"]
        n_qual = sum(1 for t_ in clean if t_ in gate
                     and gate[t_]["gate_median"] is not None
                     and gate[t_]["gate_median"] >= 0.50
                     and max(gate[t_]["windows_tau63"],
                             gate[t_]["windows_tau42"]) >= 12)
        n_qual_panel8 = sum(1 for t_, g in gate.items()
                            if g["gate_median"] is not None
                            and g["gate_median"] >= 0.50
                            and max(g["windows_tau63"], g["windows_tau42"]) >= 12)
        per_T[str(T)] = {
            "gate": gate, "pooled_z": zp, "power_two_sided_5pct": pw,
            "clause2_ok": bool(pw >= 0.80),
            "n_qualifying_clean_pairs": n_qual,
            "n_qualifying_any_panel8": n_qual_panel8,
            "clause1_ok": bool(n_qual >= 3),
            "JOINTLY_FEASIBLE": bool(pw >= 0.80 and n_qual >= 3),
            "detail_stat": det}
        print(f"   F T={T:5d}  power={pw:.3f}  clean-qualifying={n_qual}  "
              f"joint={per_T[str(T)]['JOINTLY_FEASIBLE']}")
    return {"per_T": per_T,
            "any_T_jointly_feasible": any(v["JOINTLY_FEASIBLE"]
                                          for v in per_T.values()),
            "best_power_T": max(per_T, key=lambda k: per_T[k]["power_two_sided_5pct"]),
            "best_clause1_T": max(per_T,
                                  key=lambda k: per_T[k]["n_qualifying_clean_pairs"])}


def part_G(scr, ki, T=504, R=800):
    """P1 non-tautology: zero under OP1-only; sign flips with chi."""
    out = {}
    for tag in ["Z_ZG", "EEM_IEMG", "HEI_HEIA"]:
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        kap, s, sB, chi = v["kinf"], sv["s"], sv["sigma_B"], sv["chi_hat"]
        n_h = v["n_h"]
        rec = {}
        for lab, chi_use in (("plus", abs(chi)), ("minus", -abs(chi)),
                             ("zero", 0.0)):
            ci = chi_inn_for(chi_use, kap, s, sB, seed=SEED + 8)
            rng = np.random.default_rng([SEED, 71, len(tag), int(lab == "minus"),
                                         int(lab == "zero")])
            X, PB = ou_model_m(rng, R, n_h, kap, s, sB, ci)
            PA = X + PB
            vals = np.array([bhat_over_disjoint(PA[r_], PB[r_], T, kap, s, sB)[0]
                             for r_ in range(R)])
            rec[lab] = {"mean": float(vals.mean()),
                        "se": float(vals.std() / np.sqrt(R)),
                        "limit": float(chi_use * G1 / 2)}
        # OP1-only: beta KNOWN, so e == 0 identically -> statistic == 0
        rec["op1_only_value"] = 0.0
        rec["sign_flips_with_chi"] = bool(
            np.sign(rec["plus"]["mean"]) == -np.sign(rec["minus"]["mean"])
            and abs(rec["plus"]["mean"]) > 2 * rec["plus"]["se"])
        rec["zero_chi_consistent_with_0"] = bool(
            abs(rec["zero"]["mean"]) < 3 * rec["zero"]["se"])
        out[tag] = rec
    return out


def part_H(scr, ki, R=400):
    """kappa_inf bias at each pair's own geometry; the bias-corrected frontier."""
    rows = {}
    for tag in FOCUS:
        v = ki[tag]
        sv = scr[v["fam"]][tag]
        n_screen = int(SPLIT * v["n"])
        kap, ns = v["kinf"], v["noise_share"]
        rng = np.random.default_rng([SEED, 81, len(tag)])
        # exact OU at kappa_inf plus i.i.d. noise of the measured share
        rho = np.exp(-kap)
        sd = np.sqrt(1 - rho * rho)
        X = np.empty((R, n_screen))
        X[:, 0] = rng.standard_normal(R)
        e = rng.standard_normal((R, n_screen)) * sd
        for i in range(1, n_screen):
            X[:, i] = rho * X[:, i - 1] + e[:, i]
        if ns > 0:
            om = np.sqrt(ns / max(1.0 - ns, 1e-9))
            X = X + om * rng.standard_normal((R, n_screen))
        est = np.array([ladder_kinf(X[r_])[0] for r_ in range(R)])
        bias = float(np.nanmedian(est) / kap)
        rows[tag] = {
            "kappa_inf_committed": kap, "n_screen": n_screen,
            "noise_share": ns, "halflife_td": float(np.log(2) / kap),
            "bias_median_ratio": bias,
            "kappa_inf_bias_corrected": float(kap / bias),
            "Theta_committed_1008": float(kap * 1008),
            "Theta_corrected_1008": float(kap / bias * 1008),
            "Theta_committed_1512": float(kap * 1512),
            "Theta_corrected_1512": float(kap / bias * 1512)}
    return {"per_pair": rows,
            "bias_range": [min(r["bias_median_ratio"] for r in rows.values()),
                           max(r["bias_median_ratio"] for r in rows.values())],
            "direction": "kappa_inf OVERSTATES kappa -> Theta is overstated -> the "
                         "round's frontier is if anything too generous"}


def part_I():
    """AST-based scan: real hash() calls, real held-out indexing, real fetches."""
    out = {}
    for fn in sorted(os.listdir(APP)):
        if not fn.endswith(".py"):
            continue
        src = open(os.path.join(APP, fn), encoding="utf-8").read()
        tree = ast.parse(src)
        calls = [n.func.id for n in ast.walk(tree)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        attrs = [n.func.attr for n in ast.walk(tree)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
        # slices of the form [sn:] / [n_screen:] / [-n_heldout:] anywhere in code
        heldout = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice):
                lo = n.slice.lower
                if isinstance(lo, ast.Name) and lo.id in ("sn", "n_screen",
                                                          "split", "i_split"):
                    heldout.append(ast.unparse(n))
        out[fn] = {
            "real_python_hash_calls": calls.count("hash"),
            "reads_npz": attrs.count("load") + calls.count("load"),
            "heldout_slices_in_code": heldout,
            "network_calls": sum(1 for a in attrs if a in ("urlopen", "get",
                                                           "request")),
        }
    return out


# ===========================================================================
def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    scr = {"dualclass": json.load(open(os.path.join(RES, "screen2.json")))["pairs"],
           "etf": json.load(open(os.path.join(RES, "screen2_etf.json")))["pairs"]}
    ki = json.load(open(os.path.join(RES, "kappa_inf.json")))
    pc2 = json.load(open(os.path.join(RES, "powercheck2.json")))

    def save():
        json.dump(out, open(OUT, "w"), indent=1, default=float)

    # sanity: my prefix-sum DF against statsmodels
    if what in ("all", "A"):
        rng = np.random.default_rng(1)
        xx = np.cumsum(rng.standard_normal(1600)) * 0.01
        mine = df_t_pref(xx, [600, 1100, 1500], 504)
        theirs = [adfuller(xx[e - 504:e], maxlag=0, regression="c",
                           autolag=None)[0] for e in (600, 1100, 1500)]
        out["selfcheck_df_vs_statsmodels"] = float(np.max(np.abs(mine
                                                                 - np.array(theirs))))
        print("== A: data authenticity ==")
        out["A_data_authenticity"] = part_A()
        for r in out["A_data_authenticity"]["spot_checks"]:
            print("  ", r)
        print("  worst rel err:", out["A_data_authenticity"]["worst_rel_err"])
        print("  df selfcheck:", out["selfcheck_df_vs_statsmodels"])
        save()

    if what in ("all", "B"):
        print("\n== B: independent (statsmodels) recomputation ==")
        out["B_independent_recompute"] = part_B(scr, ki)
        b = out["B_independent_recompute"]
        print("  worst beta reldiff:", b["worst_beta_reldiff"])
        print("  worst s    reldiff:", b["worst_s_reldiff"])
        print("  worst kinf reldiff:", b["worst_kinf_reldiff"])
        save()

    if what in ("all", "C"):
        print("\n== C: is the structural pin beta_0 = 1 empirically supported? ==")
        out["C_pin_test"] = part_C(scr, ki)
        for k, v in out["C_pin_test"].items():
            print(f"  {k:12s} b-1={v['beta_hat_minus_1']:+.4f} "
                  f"ModelM sd={v['modelM_e_sd']:.4f} z={v['z_vs_modelM']:+7.2f} "
                  f"ADF p(beta0)={v['adf_p_at_beta0_screening']:.4f} "
                  f"REJECTS PIN={v['pin_rejected_2sided_1pct']}")
        save()

    if what in ("all", "D"):
        print("\n== D: EIV vs Proposition-1 endogeneity, at measured parameters ==")
        out["D_eiv"] = part_D(scr, ki)
        d = out["D_eiv"]
        print("  |eiv/endog| at T=504: range", d["ratio_T504_min"], "-",
              d["ratio_T504_max"])
        print("  SPY_IVV:", d["ratio_T504_SPY_IVV"], " (pre-reg claimed ~0.13)")
        print("  pairs where EIV DOMINATES:", d["n_pairs_eiv_dominates"], "/",
              d["n_pairs"])
        print("  clean-5:", json.dumps(d["clean5_ratios"], indent=1))
        save()

    if what in ("all", "E"):
        print("\n== E: high-R re-run of near-boundary gate cells ==")
        out["E_boundary"] = part_E(scr, ki, pc2)
        save()

    if what in ("all", "F"):
        print("\n== F: joint (T) frontier -- clause 1 and clause 2 at the same T ==")
        out["F_joint_frontier"] = part_F(scr, ki)
        print("  ANY T jointly feasible:",
              out["F_joint_frontier"]["any_T_jointly_feasible"])
        save()

    if what in ("all", "G"):
        print("\n== G: P1 non-tautology ==")
        out["G_nontautology"] = part_G(scr, ki)
        for k, v in out["G_nontautology"].items():
            print(f"  {k:12s} +chi {v['plus']['mean']:+.4f} "
                  f"-chi {v['minus']['mean']:+.4f} chi=0 {v['zero']['mean']:+.4f} "
                  f"flips={v['sign_flips_with_chi']} "
                  f"zero_ok={v['zero_chi_consistent_with_0']}")
        save()

    if what in ("all", "H"):
        print("\n== H: kappa_inf bias per pair, and the corrected frontier ==")
        out["H_kappa_bias"] = part_H(scr, ki)
        for k, v in out["H_kappa_bias"]["per_pair"].items():
            print(f"  {k:12s} HL={v['halflife_td']:6.1f} bias={v['bias_median_ratio']:5.2f} "
                  f"Th@1008 {v['Theta_committed_1008']:6.1f} -> "
                  f"{v['Theta_corrected_1008']:6.1f}")
        save()

    if what in ("all", "I"):
        print("\n== I: AST-based look-ahead / seed scan ==")
        out["I_ast_scan"] = part_I()
        print(json.dumps(out["I_ast_scan"], indent=1))
        save()

    save()
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
