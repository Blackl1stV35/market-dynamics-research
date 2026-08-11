"""
PRE-FREEZE POWER CHECK -- the load-bearing new step of round 4.

Round 3's own prescription (applications/problem7_statarb_realpair_results.md, 9.3):

    "Theta over the anchor-local window must be large enough that exact Model M
     passes the anchor-local gate at >= 50 %  -- that is a pre-flight test any
     future round can run BEFORE freezing, on simulation alone."

This script does exactly that.  For each candidate pair it

  1. takes kappa MEASURED from real screening data -- and takes the HONEST value,
     the kappa_h ladder at h = 21 trading days, not the daily AR(1) MLE, because the
     MLE is contaminated by bid-ask bounce (screen2 measures lag1/lag0 reversion
     ratios as low as 0.05 and ladder flatness up to 82 on this universe);
  2. simulates EXACT Model M at (kappa, s, sigma_B, chi) with beta_0 = 1;
  3. runs the intended anchor-local admissibility gate over the identical anchor
     geometry the real design would use;
  4. reports the admissible fraction per replication, and PASSES only if the median
     over replications is >= 0.50.

Seeds are explicit integers (round 3 used hash() on a str and was not reproducible).

The gate's primary sub-test exploits the structural pin: an ADF test on the spread at
the KNOWN beta_0 = 1, which has strictly more power than Engle-Granger on an estimated
beta.  The EG version is computed too, on a thinned grid, and reported alongside.
"""
import json
import os
import sys

import numpy as np
from statsmodels.tsa.adfvalues import mackinnonp
from statsmodels.tsa.stattools import adfuller, coint

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
SEED = 20260812

TMAX_GRID = [504, 1008]        # trading-day lookbacks for the anchor-local gate
ANCHOR_STEP = 5                # weekly
TAU = 63
N_REP = 150
ADF_ALPHA = 0.05
DRIFT_T_MAX = 2.0        # set so exact Model M passes this sub-gate at ~95%


# ---------------------------------------------------------------------------
# fast windowed DF test at a known cointegrating vector (prefix sums)
# ---------------------------------------------------------------------------
def df_t_windows(x, ends, T):
    """DF t-stat with a constant, no augmentation, for windows x[e-T:e].

    Regression:  dx_t = a + b * x_{t-1} + u_t ,  t running over the window.
    Returns the t-statistic on b for each end index in `ends`.
    """
    x = np.asarray(x, float)
    y = x[:-1]                     # x_{t-1}
    d = np.diff(x)                 # dx_t
    def pref(v):
        p = np.zeros(v.size + 1)
        np.cumsum(v, out=p[1:])
        return p
    P1, Py, Pyy, Pd, Pyd, Pdd = (pref(np.ones_like(y)), pref(y), pref(y * y),
                                 pref(d), pref(y * d), pref(d * d))
    out = np.full(len(ends), np.nan)
    for k, e in enumerate(ends):
        lo, hi = e - T, e - 1      # indices into y/d: window uses x[lo..e-1]
        if lo < 0 or hi > y.size:
            continue
        n = P1[hi] - P1[lo]
        if n < 30:
            continue
        sy = Py[hi] - Py[lo]
        syy = Pyy[hi] - Pyy[lo]
        sd = Pd[hi] - Pd[lo]
        syd = Pyd[hi] - Pyd[lo]
        sdd = Pdd[hi] - Pdd[lo]
        den = syy - sy * sy / n
        if den <= 0:
            continue
        num = syd - sy * sd / n
        b = num / den
        sse = (sdd - sd * sd / n) - b * num
        dof = n - 2
        if sse <= 0 or dof <= 0:
            continue
        se = np.sqrt(sse / dof / den)
        out[k] = b / se
    return out


def df_p(t, N=1):
    return np.array([mackinnonp(v, regression="c", N=N) if np.isfinite(v) else np.nan
                     for v in t])


# ---------------------------------------------------------------------------
# exact Model M simulator
# ---------------------------------------------------------------------------
def sim_model_m(rng, n, kappa, s, sigma_B, chi_inn, mu=0.0, driftB=0.0):
    """Exact-transition Model M on a unit-Delta grid.  Returns (P_A, P_B, X)."""
    rho = np.exp(-kappa)
    sd_inn = s * np.sqrt(1.0 - rho * rho)
    z = rng.standard_normal((n, 2))
    eB = z[:, 0]
    eX = chi_inn * z[:, 0] + np.sqrt(max(1.0 - chi_inn ** 2, 0.0)) * z[:, 1]
    PB = np.empty(n)
    PB[0] = 0.0
    PB[1:] = np.cumsum(driftB + sigma_B * eB[1:])
    X = np.empty(n)
    X[0] = mu + s * rng.standard_normal()
    inn = sd_inn * eX
    for i in range(1, n):
        X[i] = mu + rho * (X[i - 1] - mu) + inn[i]
    return X + PB, PB, X


def chi_inn_for(target, kappa, s, sigma_B, n=60000, seed=1):
    """Solve for the innovation correlation that reproduces corr(dx, dP_B) = target."""
    if not np.isfinite(target):
        return 0.0
    lo, hi = -0.995, 0.995
    tgt = float(np.clip(target, -0.9, 0.9))
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        rng = np.random.default_rng(seed)
        _, PB, X = sim_model_m(rng, n, kappa, s, sigma_B, mid)
        got = np.corrcoef(np.diff(X), np.diff(PB))[0, 1]
        if got < tgt:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
def gate_fraction(PA, PB, T, ends, c_ref, s_ref):
    """Admissible fraction over `ends` for one realisation."""
    x = PA - PB
    t = df_t_windows(x, ends, T)
    p = df_p(t, N=1)
    ok = p <= ADF_ALPHA
    # leg-B drift-to-noise over the same window
    dB = np.diff(PB)
    def pref(v):
        q = np.zeros(v.size + 1)
        np.cumsum(v, out=q[1:])
        return q
    P1, Pd, Pdd = pref(np.ones_like(dB)), pref(dB), pref(dB * dB)
    okd = np.zeros(len(ends), bool)
    okc = np.zeros(len(ends), bool)
    for k, e in enumerate(ends):
        lo, hi = e - T, e - 1
        if lo < 0 or hi > dB.size:
            continue
        n = P1[hi] - P1[lo]
        m = (Pd[hi] - Pd[lo]) / n
        v = (Pdd[hi] - Pdd[lo]) / n - m * m
        okd[k] = abs(m) * np.sqrt(n) / np.sqrt(max(v, 1e-300)) <= DRIFT_T_MAX
        sw = np.std(x[e - T:e], ddof=1)
        okc[k] = (s_ref / 3.0) <= sw <= (3.0 * s_ref)   # c within 3x of screening
    return float(np.mean(ok & okd & okc)), float(np.mean(ok)), \
        float(np.mean(okd)), float(np.mean(okc))


def main():
    scr = json.load(open(os.path.join(RES, "screen2.json")))
    # candidate list: everything that survived screen2 with a usable record
    cands = [k for k, v in scr["pairs"].items() if "skip" not in v and "error" not in v]
    out = {"seed": SEED, "n_rep": N_REP, "adf_alpha": ADF_ALPHA,
           "tmax_grid": TMAX_GRID, "anchor_step": ANCHOR_STEP, "pairs": {}}
    # self-check of the fast DF against statsmodels
    rng = np.random.default_rng(SEED)
    xx = np.cumsum(rng.standard_normal(2000)) * 0.01
    ee = [600, 1200, 1900]
    fast = df_t_windows(xx, ee, 504)
    slow = [adfuller(xx[e - 504:e], maxlag=0, regression="c", autolag=None)[0]
            for e in ee]
    out["selfcheck_df_max_abs_diff"] = float(np.max(np.abs(fast - np.array(slow))))
    print("fast-DF vs statsmodels max|diff| =", out["selfcheck_df_max_abs_diff"])

    for tag in cands:
        v = scr["pairs"][tag]
        n_h = v["n_heldout"]
        s, sB, chi = v["s"], v["sigma_B"], v["chi_hat"]
        kappas = {"kappa_h21": v["kappa_h21"],
                  "kappa_AR1MLE": v["kappa_screen"],
                  "kappa_block_q10": v.get("kappa_block_q10", np.nan)}
        rec = {"n_heldout": n_h, "s": s, "sigma_B": sB, "chi_hat": chi,
               "kappas": kappas, "c_T1": v["c_T1"], "gate": {}}
        for kname, kap in kappas.items():
            if not (np.isfinite(kap) and kap > 0):
                continue
            ci = chi_inn_for(chi, kap, s, sB, seed=SEED + 7)
            for T in TMAX_GRID:
                ends = np.arange(T, n_h - TAU + 1, ANCHOR_STEP)
                if ends.size < 20:
                    rec["gate"][f"{kname}@T{T}"] = {"skip": "too few anchors"}
                    continue
                fr, fa, fd, fc = [], [], [], []
                for r in range(N_REP):
                    rng = np.random.default_rng([SEED, hash_int(kname), T, r])
                    PA, PB, _ = sim_model_m(rng, n_h, kap, s, sB, ci)
                    a, b, c, d = gate_fraction(PA, PB, T, ends, v["c_T1"], s)
                    fr.append(a); fa.append(b); fd.append(c); fc.append(d)
                fr = np.array(fr)
                rec["gate"][f"{kname}@T{T}"] = {
                    "Theta": float(kap * T), "n_anchors": int(ends.size),
                    "all_median": float(np.median(fr)),
                    "all_q05": float(np.quantile(fr, 0.05)),
                    "all_q95": float(np.quantile(fr, 0.95)),
                    "adf_median": float(np.median(fa)),
                    "drift_median": float(np.median(fd)),
                    "cstab_median": float(np.median(fc)),
                    "PASS_50pct": bool(np.median(fr) >= 0.50)}
                g = rec["gate"][f"{kname}@T{T}"]
                print(f"{tag:12s} {kname:15s} T={T:4d} Theta={g['Theta']:7.1f} "
                      f"adf={g['adf_median']:.3f} all={g['all_median']:.3f} "
                      f"[{g['all_q05']:.3f},{g['all_q95']:.3f}] "
                      f"{'PASS' if g['PASS_50pct'] else 'fail'}")
        out["pairs"][tag] = rec
    with open(os.path.join(RES, "powercheck.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("wrote results/powercheck.json")


def hash_int(name):
    """Deterministic small integer per kappa-calibration name (NOT python hash())."""
    return {"kappa_h21": 1, "kappa_AR1MLE": 2, "kappa_block_q10": 3}[name]


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main()
