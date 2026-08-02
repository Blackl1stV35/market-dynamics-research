"""Pre-registered roll-window test. Implements preregistration.md EXACTLY.

Usage:
  python analysis.py --validate-null   # synthetic AR(1)+GARCH(1,1)-t5 size check (gate)
  python analysis.py --run             # real test; refuses to run unless gate passed
  python analysis.py --run --variants  # labeled robustness variants (after primary)

Design: for every eligible anchor day i we precompute the event statistics
(z^W_i, z^P_i, product_i, era) once; real events and each placebo replication are then
just index lookups + means. The placebo null preserves volatility clustering by
construction (real series, resampled dates).
"""
import argparse
import json
import calendar as pycal
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data" / "futures"
RES = HERE / "results"
RES.mkdir(exist_ok=True)

ERA_CUT = pd.Timestamp("2016-01-01")
R_PLACEBO = 4000
WINSOR = 6.0
MIN_HIST = 80          # changes needed before anchor
MAX_FWD = 8            # changes needed after anchor (>= max P offset)
STD_LO, STD_HI = -74, -15   # 60 changes for s_e
SPACING = 15           # min trading days between placebo anchors
EXCL_REAL = 8          # placebo anchor must be >= this many td from any real anchor

SPEC = {
    "ES": dict(W=(-4, -3, -2), P=(-1, 0, 1, 2, 3, 4), Z=tuple(range(-6, -1))),
    "GC": dict(W=(-2, -1, 0), P=(1, 2, 3, 4, 5), Z=tuple(range(-5, 1))),
}


def load_basis(asset):
    def ld(n):
        return pd.read_csv(DATA / f"{n}.csv", parse_dates=["date"]).set_index("date")
    if asset == "ES":
        f, c = ld("es_f"), ld("gspc")
        b = (np.log(f["close"]) - np.log(c["close"])).dropna()
        vol = f["volume"].reindex(b.index)
    else:
        f, c = ld("gc_f"), ld("gld")
        b = (np.log(f["close"]) - np.log(10.0 * c["close"])).dropna()
        vol = f["volume"].reindex(b.index)
    return b, vol


def third_friday(y, m):
    cal = pycal.Calendar()
    fridays = [d for d in cal.itermonthdates(y, m) if d.month == m and d.weekday() == 4]
    return pd.Timestamp(fridays[2])


def real_anchor_indices(asset, idx):
    """Map the public roll calendar to joint-calendar indices (latest day <= date)."""
    anchors = []
    years = range(idx[0].year, idx[-1].year + 1)
    if asset == "ES":
        dates = [third_friday(y, m) for y in years for m in (3, 6, 9, 12)]
    else:
        # FND proxy: last joint trading day of Jan/Mar/May/Jul/Sep/Nov
        dates = []
        for y in years:
            for m in (1, 3, 5, 7, 9, 11):
                last = pd.Timestamp(y, m, pycal.monthrange(y, m)[1])
                dates.append(last)
    pos_ok = []
    for d in dates:
        i = idx.searchsorted(d, side="right") - 1
        if i < 0:
            continue
        if asset == "GC" and idx[i].month != d.month:
            continue  # no trading day in that month within series
        pos_ok.append(i)
    return sorted(set(pos_ok))


def precompute(db, spec, censor=True, standardize=True, winsorize=True, p_shift=0):
    """Per-anchor event stats for every index i (NaN where infeasible). Vectorized.

    db: numpy array of daily basis changes, db[t] = b[t]-b[t-1], db[0]=nan.
    Returns dict of arrays indexed by anchor position i (in b-space).
    """
    T = len(db)
    W = np.array(spec["W"])
    P = np.array(spec["P"]) + p_shift
    Z = np.array(spec["Z"])
    lo = MIN_HIST
    hi = T - 1 - max(MAX_FWD, int(P.max()))
    n = hi - lo + 1
    ii = np.arange(lo, hi + 1)

    def cols(offs):
        return db[ii[:, None] + offs[None, :]]  # (n, k)

    Wc, Pc = cols(W), cols(P)
    sW, sP = Wc.sum(1), Pc.sum(1)
    kW = np.full(n, float(len(W)))
    kP = np.full(n, float(len(P)))
    if censor:
        Zc = cols(Z)
        cen_pos = np.argmax(np.abs(Zc), axis=1)
        cen_off = Z[cen_pos]
        cen_val = Zc[np.arange(n), cen_pos]
        inW = np.isin(cen_off, W)
        inP = np.isin(cen_off, P)
        sW = sW - np.where(inW, cen_val, 0.0)
        kW = kW - inW
        sP = sP - np.where(inP, cen_val, 0.0)
        kP = kP - inP
    if standardize:
        d2 = pd.Series(db ** 2).rolling(60).mean().to_numpy()
        s = np.sqrt(d2[ii + STD_HI])  # rolling window ends at i-15, covers i-74..i-15
        zWv = sW / (s * np.sqrt(kW))
        zPv = sP / (s * np.sqrt(kP))
    else:
        zWv = sW / np.sqrt(kW)
        zPv = sP / np.sqrt(kP)
    if winsorize:
        zWv = np.clip(zWv, -WINSOR, WINSOR)
        zPv = np.clip(zPv, -WINSOR, WINSOR)
    zW = np.full(T, np.nan)
    zP = np.full(T, np.nan)
    zW[ii], zP[ii] = zWv, zPv
    return dict(zW=zW, zP=zP, prod=zW * zP, lo=lo, hi=hi)


def draw_placebo(rng, eligible, n, blocked, spacing=SPACING):
    """Sample n indices from eligible with min spacing, shuffled-greedy, O(1) checks.

    blocked: shared boolean scratch array (shifted by `spacing`), lets successive draws
    within one replication respect spacing jointly.
    """
    order = rng.permutation(len(eligible))
    chosen = []
    for j in order:
        c = eligible[j]
        if not blocked[c + spacing]:
            chosen.append(c)
            blocked[c + 1: c + 2 * spacing] = True
            if len(chosen) == n:
                return np.array(chosen)
    raise RuntimeError("placebo pool exhausted")


def placebo_pvals(pre, real_idx, era_real, idx, rng, R=R_PLACEBO):
    """Returns stats + one-sided placebo p-values for S1, S2, S3."""
    prod, zP = pre["prod"], pre["zP"]
    feasible = np.where(np.isfinite(prod))[0]
    mask = np.ones(len(feasible), bool)
    for a in real_idx:
        mask &= np.abs(feasible - a) >= EXCL_REAL
    eligible = feasible[mask]
    era_elig = idx[eligible] < ERA_CUT

    S1 = float(np.mean(prod[real_idx]))
    S2 = float(np.mean(zP[real_idx]))
    n_pre = int(era_real.sum())
    n_post = len(real_idx) - n_pre
    S3 = (float(np.mean(prod[np.array(real_idx)[era_real]]))
          - float(np.mean(prod[np.array(real_idx)[~era_real]]))) if 0 < n_pre < len(real_idx) else np.nan

    s1s, s2s, s3s = [], [], []
    pool_pre, pool_post = eligible[era_elig], eligible[~era_elig]
    blk_len = len(prod) + 2 * SPACING + 2
    for _ in range(R):
        blocked = np.zeros(blk_len, bool)
        if not np.isnan(S3):
            c_pre = draw_placebo(rng, pool_pre, n_pre, blocked)
            c_post = draw_placebo(rng, pool_post, n_post, blocked)
            ch = np.concatenate([c_pre, c_post])
            s3s.append(np.mean(prod[c_pre]) - np.mean(prod[c_post]))
        else:
            ch = draw_placebo(rng, eligible, len(real_idx), blocked)
        s1s.append(np.mean(prod[ch]))
        s2s.append(np.mean(zP[ch]))
    s1s, s2s = np.array(s1s), np.array(s2s)
    out = dict(
        S1=S1, S2=S2, S3=None if np.isnan(S3) else S3,
        n_events=len(real_idx), n_pre_2016=n_pre,
        p_S1=float(np.mean(s1s <= S1)),
        p_S2=float(np.mean(s2s <= S2)),
        placebo_S1_mean=float(s1s.mean()), placebo_S1_sd=float(s1s.std()),
        placebo_S2_mean=float(s2s.mean()), placebo_S2_sd=float(s2s.std()),
    )
    if not np.isnan(S3):
        s3s = np.array(s3s)
        out["p_S3"] = float(np.mean(s3s <= S3))
        out["placebo_S3_mean"] = float(s3s.mean())
        out["placebo_S3_sd"] = float(s3s.std())
    return out


def run_asset(asset, seed, R=R_PLACEBO, **prevars):
    b, vol = load_basis(asset)
    idx = b.index
    db = b.diff().to_numpy()
    pre = precompute(db, SPEC[asset], **prevars)
    anchors = [i for i in real_anchor_indices(asset, idx)
               if pre["lo"] <= i <= pre["hi"] and np.isfinite(pre["prod"][i])]
    era_real = np.array([idx[i] < ERA_CUT for i in anchors])
    rng = np.random.default_rng(seed)
    out = placebo_pvals(pre, anchors, era_real, idx, rng, R=R)
    out["asset"] = asset
    out["first_event"], out["last_event"] = str(idx[anchors[0]].date()), str(idx[anchors[-1]].date())
    return out, (b, vol, idx, db, pre, anchors)


# ---------------- T4 (conditional size-scaling) ----------------

def t4_scaling(asset, ctx, seed):
    b, vol, idx, db, pre, anchors = ctx
    spec = SPEC[asset]
    offs = np.array(spec["W"] + spec["P"])
    v = vol.to_numpy(dtype=float)
    v[v == 0] = np.nan
    trail = pd.Series(v).rolling(250, min_periods=200).mean().to_numpy()
    xs, ys = [], []
    for i in anchors:
        wv = v[i + offs]
        tr = trail[i + STD_HI]  # trailing mean ending at A-15
        impact = abs(pre["zP"][i]) * np.sqrt(
            np.nanmean(db[i + STD_LO: i + STD_HI + 1] ** 2))  # de-standardized |sum P|/sqrt(k)
        if np.any(~np.isfinite(wv)) or not np.isfinite(tr) or tr <= 0 or impact <= 0:
            continue
        xs.append(np.log(np.sum(wv) / tr))
        ys.append(np.log(impact))
    xs, ys = np.array(xs), np.array(ys)
    if len(xs) < 30:
        return dict(n=len(xs), note="too few events with volume")
    A = np.vstack([np.ones_like(xs), xs]).T
    coef = np.linalg.lstsq(A, ys, rcond=None)[0]
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(4000):
        s = rng.integers(0, len(xs), len(xs))
        boots.append(np.linalg.lstsq(A[s], ys[s], rcond=None)[0][1])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(n=len(xs), zeta=float(coef[1]), ci95=[float(lo), float(hi)])


# ---------------- null validation (synthetic ground truth) ----------------

def fit_ar1(x):
    x0, x1 = x[:-1], x[1:]
    phi = float(np.dot(x0 - x0.mean(), x1 - x1.mean()) / np.dot(x0 - x0.mean(), x0 - x0.mean()))
    resid = x1 - x1.mean() - phi * (x0 - x0.mean())
    return phi, float(np.var(resid)), float(x.mean())


def simulate_basis(T, phi, sig2, mu, rng):
    alpha, beta = 0.08, 0.90
    omega = sig2 * (1 - alpha - beta)
    h = sig2
    e = np.empty(T)
    z = rng.standard_t(5, size=T) * np.sqrt(3.0 / 5.0)  # unit-variance t(5)
    for t in range(T):
        e[t] = np.sqrt(h) * z[t]
        h = omega + alpha * e[t] ** 2 + beta * h
    b = np.empty(T)
    b[0] = mu
    for t in range(1, T):
        b[t] = mu + phi * (b[t - 1] - mu) + e[t]
    return b


def validate_null(M=300, R=500, alpha_nom=0.05, seed0=12345):
    report = {}
    for asset in ("ES", "GC"):
        b, _ = load_basis(asset)
        idx = b.index
        phi, sig2, mu = fit_ar1(b.to_numpy())
        anchors_cal = real_anchor_indices(asset, idx)
        rejects = 0
        used = 0
        for m in range(M):
            rng = np.random.default_rng(seed0 + 1000 * m + (0 if asset == "ES" else 7))
            bs = simulate_basis(len(b), phi, sig2, mu, rng)
            db = np.diff(bs, prepend=np.nan)
            pre = precompute(db, SPEC[asset])
            anchors = [i for i in anchors_cal
                       if pre["lo"] <= i <= pre["hi"] and np.isfinite(pre["prod"][i])]
            era_real = np.array([idx[i] < ERA_CUT for i in anchors])
            out = placebo_pvals(pre, anchors, era_real, idx, rng, R=R)
            used += 1
            if out["p_S1"] <= alpha_nom:
                rejects += 1
        rate = rejects / used
        report[asset] = dict(M=used, rejections=rejects, rate=rate,
                             ar1_phi=phi, resid_var=sig2,
                             passed=bool(0.02 <= rate <= 0.09))
        print(f"[null-validation] {asset}: rejection rate {rate:.3f} "
              f"({rejects}/{used}) at nominal {alpha_nom} -> "
              f"{'PASS' if report[asset]['passed'] else 'FAIL'}")
    report["all_passed"] = bool(all(report[a]["passed"] for a in ("ES", "GC")))
    with open(RES / "null_validation.json", "w") as f:
        json.dump(report, f, indent=1)
    return report


# ---------------- main ----------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate-null", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--variants", action="store_true")
    args = ap.parse_args()

    if args.validate_null:
        validate_null()
        return

    if args.run:
        gate = RES / "null_validation.json"
        if not gate.exists() or not json.load(open(gate)).get("all_passed"):
            raise SystemExit("Null validation gate missing or failed -- refusing to run real test.")
        results = {}
        ctxs = {}
        for asset, seed in (("ES", 2026), ("GC", 8022026)):
            out, ctx = run_asset(asset, seed)
            results[asset] = out
            ctxs[asset] = ctx
            print(f"[{asset}] n={out['n_events']} S1={out['S1']:+.4f} "
                  f"(placebo {out['placebo_S1_mean']:+.4f}±{out['placebo_S1_sd']:.4f}) p={out['p_S1']:.4f} | "
                  f"S2={out['S2']:+.4f} p={out['p_S2']:.4f} | "
                  f"S3={out['S3'] if out['S3'] is None else round(out['S3'],4)} p={out.get('p_S3','-')}")
        # Stouffer combination of T1 across assets (events at distinct dates; indep. approx)
        from scipy.stats import norm
        zs = [norm.ppf(np.clip(results[a]["p_S1"], 1e-6, 1 - 1e-6)) for a in ("ES", "GC")]
        p_comb = float(norm.cdf(sum(zs) / np.sqrt(2)))
        results["combined_T1_stouffer_p"] = p_comb
        print(f"[combined] Stouffer T1 p = {p_comb:.4f}")
        # conditional T4
        for asset in ("ES", "GC"):
            trig = results[asset]["p_S1"] < 0.05 or results[asset]["p_S2"] < 0.05
            results[asset]["T4_triggered"] = bool(trig)
            if trig:
                results[asset]["T4"] = t4_scaling(asset, ctxs[asset], seed=99)
                print(f"[{asset}] T4: {results[asset]['T4']}")
        with open(RES / "results.json", "w") as f:
            json.dump(results, f, indent=1)

        if args.variants:
            variants = {
                "uncensored": dict(censor=False),
                "p_shift_minus1": dict(p_shift=-1),
                "p_shift_plus1": dict(p_shift=1),
                "unstandardized": dict(standardize=False),
                "unwinsorized": dict(winsorize=False),
            }
            vres = {}
            for name, kw in variants.items():
                vres[name] = {}
                for asset, seed in (("ES", 2026), ("GC", 8022026)):
                    out, _ = run_asset(asset, seed, R=1000, **kw)
                    vres[name][asset] = {k: out[k] for k in
                                         ("S1", "p_S1", "S2", "p_S2", "n_events")}
                    print(f"[variant {name}] {asset}: S1={out['S1']:+.4f} p={out['p_S1']:.4f} "
                          f"S2={out['S2']:+.4f} p={out['p_S2']:.4f}")
            # GC excluding 2020
            b, vol = load_basis("GC")
            idx = b.index
            db = b.diff().to_numpy()
            pre = precompute(db, SPEC["GC"])
            anchors = [i for i in real_anchor_indices("GC", idx)
                       if pre["lo"] <= i <= pre["hi"] and np.isfinite(pre["prod"][i])
                       and idx[i].year != 2020]
            era_real = np.array([idx[i] < ERA_CUT for i in anchors])
            rng = np.random.default_rng(555)
            out = placebo_pvals(pre, anchors, era_real, idx, rng, R=1000)
            vres["gc_excl_2020"] = {k: out[k] for k in ("S1", "p_S1", "S2", "p_S2", "n_events")}
            print(f"[variant gc_excl_2020]: S1={out['S1']:+.4f} p={out['p_S1']:.4f}")
            with open(RES / "variants.json", "w") as f:
                json.dump(vres, f, indent=1)


if __name__ == "__main__":
    main()
