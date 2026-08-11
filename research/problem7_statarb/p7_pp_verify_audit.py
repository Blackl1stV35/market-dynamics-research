"""
Round-4 (structurally pinned beta) ADVERSARIAL VERIFICATION -- part 1: arithmetic
audits and the look-ahead / seed / reproducibility scan.

Imports NOTHING from applications/problem7_statarb_pinnedpair/*.py.  Every screening
quantity that this part checks is recomputed from the RAW .npz bars with independently
written code (its own Corwin-Schultz, Roll, Abdi-Ranaldo, AR(1) MLE, a*(c) by brentq on
the Dawson form, its own reversal counter and its own kappa_h ladder), and compared
against the committed JSONs.

Outputs results/verify_audit.json under the round-4 application directory.
"""
import json
import os
import re

import numpy as np
from scipy.optimize import brentq
from scipy.special import dawsn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
APP = os.path.join(ROOT, "applications", "problem7_statarb_pinnedpair")
RES = os.path.join(APP, "results")
DATA = os.path.join(ROOT, "data", "pinnedpair")
OUT = os.path.join(RES, "verify_audit.json")

START_TS = 1262304000       # 2010-01-01
SPLIT = 0.40
TAU = 63
H_LADDER = [1, 2, 5, 10, 21, 42, 63]


# --------------------------------------------------------------------------
# independent primitives
# --------------------------------------------------------------------------
def a_star_v(c):
    """Bertram optimum: unique root of c = 2a - 2*sqrt(2)*Dawson(a/sqrt(2))."""
    f = lambda a: 2.0 * a - 2.0 * np.sqrt(2.0) * dawsn(a / np.sqrt(2.0)) - c
    lo, hi = 1e-9, 1.0
    while f(hi) < 0:
        hi *= 2.0
        if hi > 1e6:
            return np.nan
    return brentq(f, lo, hi, xtol=1e-14, rtol=1e-15)


def ar1_mle_kappa_v(x):
    """Exact-Gaussian AR(1) with intercept -> kappa = -ln(rho).  Plain OLS form."""
    x = np.asarray(x, float)
    y, z = x[1:], x[:-1]
    zc = z - z.mean()
    rho = float(zc @ (y - y.mean()) / (zc @ zc))
    if not (0.0 < rho < 1.0):
        return np.nan
    return float(-np.log(rho))


def corwin_schultz_v(high, low):
    """CS (2012) two-day high-low half-spread; mean of non-negative daily values."""
    h, l = np.asarray(high, float), np.asarray(low, float)
    ok = np.isfinite(h) & np.isfinite(l) & (l > 0)
    h, l = np.log(h[ok]), np.log(l[ok])
    if h.size < 40:
        return np.nan
    b = (h[:-1] - l[:-1]) ** 2 + (h[1:] - l[1:]) ** 2
    h2 = np.maximum(h[:-1], h[1:])
    l2 = np.minimum(l[:-1], l[1:])
    g = (h2 - l2) ** 2
    k = 3.0 - 2.0 * np.sqrt(2.0)
    a = (np.sqrt(2.0 * b) - np.sqrt(b)) / k - np.sqrt(g / k)
    s = 2.0 * (np.exp(a) - 1.0) / (1.0 + np.exp(a))
    s = s[np.isfinite(s)]
    return float(np.mean(np.maximum(s, 0.0))) / 2.0


def roll_half_v(close):
    c = np.asarray(close, float)
    c = np.log(c[np.isfinite(c) & (c > 0)])
    d = np.diff(c)
    if d.size < 40:
        return np.nan
    cov = float(np.cov(d[:-1], d[1:])[0, 1])
    return float(np.sqrt(-cov)) if cov < 0 else 0.0


def abdi_ranaldo_v(close, high, low):
    c, h, l = (np.asarray(v, float) for v in (close, high, low))
    ok = np.isfinite(c) & np.isfinite(h) & np.isfinite(l) & (l > 0)
    c, h, l = np.log(c[ok]), np.log(h[ok]), np.log(l[ok])
    if c.size < 40:
        return np.nan
    eta = 0.5 * (h + l)
    s2 = 4.0 * (c[:-1] - eta[:-1]) * (c[:-1] - eta[1:])
    s2 = s2[np.isfinite(s2)]
    return float(np.sqrt(np.mean(np.maximum(s2, 0.0)))) / 2.0


def reversals_v(x, mu, half):
    """Count band reversals: alternating crossings of mu +/- half."""
    n = 0
    state = 0
    for v in x:
        if state <= 0 and v >= mu + half:
            state = 1
            n += 1
        elif state >= 0 and v <= mu - half:
            state = -1
            n += 1
    return max(n - 1, 0)


def trim_prefix_v(ca, cb):
    diff = ~np.isclose(ca, cb, rtol=1e-9, atol=0.0)
    w = 60
    for i in range(0, diff.size - w):
        if diff[i:i + w].mean() >= 0.95:
            return i
    return diff.size


def load_v(t):
    return np.load(os.path.join(DATA, t.replace("-", "_") + ".npz"))


def kappa_inf_from_ladder(lad):
    hs = np.array([float(h) for h in lad], float)
    ks = np.array([lad[h] for h in lad], float)
    m = ks > 0
    hs, ks = hs[m], ks[m]
    X = np.column_stack([np.ones_like(hs), 1.0 / hs])
    b, *_ = np.linalg.lstsq(X, ks, rcond=None)
    kinf = max(float(b[0]), 1e-6)
    r = float(np.exp(max(float(b[1]), 0.0)) - 1.0)
    return kinf, r / (1.0 + r)


# --------------------------------------------------------------------------
def rebuild_pair(ta, tb):
    """Independent rebuild of the screening record for one ordered pair."""
    A, B = load_v(ta), load_v(tb)
    ts, ia, ib = np.intersect1d(A["ts"], B["ts"], return_indices=True)
    sel = ts >= START_TS
    ts, ia, ib = ts[sel], ia[sel], ib[sel]
    ca, cb = A["close"][ia], B["close"][ib]
    ok = np.isfinite(ca) & np.isfinite(cb) & (ca > 0) & (cb > 0)
    ts, ia, ib, ca, cb = ts[ok], ia[ok], ib[ok], ca[ok], cb[ok]
    i0 = trim_prefix_v(ca, cb)
    ts, ia, ib, ca, cb = ts[i0:], ia[i0:], ib[i0:], ca[i0:], cb[i0:]
    n = ts.size
    if n < 1500:
        return {"skip": True, "n_common": int(n)}
    sn = int(SPLIT * n)
    pa, pb = np.log(ca), np.log(cb)
    x = pa - pb
    xs = x[:sn]
    xc = xs - xs.mean()
    v0 = float(xc @ xc)
    lad = {}
    for h in H_LADDER:
        if xc.size > h + 30:
            r = float(xc[h:] @ xc[:-h]) / v0
            lad[h] = float(-np.log(max(r, 1e-9)) / h)
    vals = np.array([v for v in lad.values() if v > 0])
    kinf, nshare = kappa_inf_from_ladder(lad)
    zb = pb[:sn] - pb[:sn].mean()
    beta = float(zb @ (pa[:sn] - pa[:sn].mean()) / (zb @ zb))
    s = float(np.std(xs, ddof=1))

    def bh(h):
        y = x[h + 1:sn] - x[h:sn - 1]
        z = xc[:y.size]
        return float(z @ y / (z @ z))
    b0, b1 = bh(0), bh(1)
    est = {}
    for lab, cl, hi, lo in (("A", ca[:sn], A["high"][ia][:sn], A["low"][ia][:sn]),
                            ("B", cb[:sn], B["high"][ib][:sn], B["low"][ib][:sn])):
        est[lab] = {"CS": corwin_schultz_v(hi, lo), "Roll": roll_half_v(cl),
                    "CHL": abdi_ranaldo_v(cl, hi, lo)}
    SEC = 27.80e-6
    hi_ = {k: float(np.nanmax(list(d.values()))) for k, d in est.items()}
    lo_ = {k: float(np.nanmin([v for v in d.values() if np.isfinite(v)]))
           for k, d in est.items()}
    cT1 = float(2 * (hi_["A"] + hi_["B"] + SEC)) / s
    cT2 = float(2 * (lo_["A"] + lo_["B"] + SEC)) / s
    ast = a_star_v(cT1)
    nrev = reversals_v(xs, float(xs.mean()), ast * s)
    dpb = np.diff(pb[:sn])
    return {"skip": False, "n_common": int(n), "n_screen": int(sn),
            "n_heldout": int(n - sn), "s": s, "beta_hat_screen": beta,
            "kappa_screen": ar1_mle_kappa_v(xs),
            "kappa_h21": float(lad.get(21, np.nan)),
            "kappa_inf": kinf, "noise_share": nshare,
            "ladder_flatness": float(vals.max() / vals.min()),
            "lag1_over_lag0": float(b1 / b0), "c_T1": cT1, "c_T2": cT2,
            "a_star_T1": float(ast),
            "rev_per_tau_obs": float(nrev * TAU / sn),
            "sigma_B": float(np.std(dpb, ddof=1)),
            "chi_hat": float(np.corrcoef(np.diff(xs), dpb)[0, 1]),
            "dvol_A_musd": float(np.nanmedian(A["volume"][ia][:sn] * ca[:sn]) / 1e6),
            "dvol_B_musd": float(np.nanmedian(B["volume"][ib][:sn] * cb[:sn]) / 1e6)}


def main():
    out = {}
    scr = {"dualclass": json.load(open(os.path.join(RES, "screen2.json"))),
           "etf": json.load(open(os.path.join(RES, "screen2_etf.json")))}
    ki = json.load(open(os.path.join(RES, "kappa_inf.json")))
    pc2 = json.load(open(os.path.join(RES, "powercheck2.json")))

    # ---- 1. universe bookkeeping ----
    man = json.load(open(os.path.join(RES, "fetch_manifest.json")))
    mane = json.load(open(os.path.join(RES, "fetch_manifest_etf.json")))
    bad = sorted([t for t, v in man["tickers"].items() if "error" in v]
                 + [t for t, v in mane["tickers"].items() if "error" in v])
    uni1 = [u for u in man["universe"]]
    uni2 = [u for u in mane.get("universe", mane.get("universe2", []))]
    obtainable1 = sum(1 for tag, a, b, _ in uni1
                      if "error" not in man["tickers"].get(a, {})
                      and "error" not in man["tickers"].get(b, {}))
    d1 = scr["dualclass"]["pairs"]
    d2 = scr["etf"]["pairs"]
    out["universe"] = {
        "family1_enumerated": len(uni1), "family2_enumerated": len(uni2),
        "family1_both_legs_obtainable": obtainable1,
        "family1_screened": sum(1 for v in d1.values()
                                if "skip" not in v and "error" not in v),
        "family2_screened": sum(1 for v in d2.values()
                                if "skip" not in v and "error" not in v),
        "non_resolving_tickers": bad,
        "family1_skipped": {k: v.get("skip") or v.get("error")
                            for k, v in d1.items()
                            if "skip" in v or "error" in v},
        "family2_skipped": {k: v.get("skip") or v.get("error")
                            for k, v in d2.items()
                            if "skip" in v or "error" in v},
        "total_screened": len(ki)}

    # ---- 2. independent rebuild of every screened pair ----
    reb = {}
    worst = {}
    for fam, uni, dd in (("dualclass", uni1, d1), ("etf", uni2, d2)):
        for row in uni:
            tag, a, b = row[0], row[1], row[2]
            if tag not in dd or "skip" in dd[tag] or "error" in dd[tag]:
                continue
            v = dd[tag]
            # the screen may have flipped the orientation; rebuild in the same one
            ta, tb = (v["A"], v["B"])
            try:
                r = rebuild_pair(ta, tb)
            except FileNotFoundError:
                continue
            if r["skip"]:
                continue
            cmp = {}
            for key, jkey in (("s", "s"), ("c_T1", "c_T1"), ("c_T2", "c_T2"),
                              ("beta_hat_screen", "beta_hat_screen"),
                              ("kappa_h21", "kappa_h21"),
                              ("ladder_flatness", "ladder_flatness"),
                              ("lag1_over_lag0", "lag1_over_lag0"),
                              ("chi_hat", "chi_hat"), ("sigma_B", "sigma_B"),
                              ("rev_per_tau_obs", "rev_per_tau_obs")):
                a_, b_ = r[key], v[jkey]
                if a_ is None or b_ is None or not np.isfinite(a_) or not np.isfinite(b_):
                    continue
                cmp[key] = float(abs(a_ - b_) / max(abs(b_), 1e-12))
            # kappa_inf / noise share against kappa_inf.json
            if tag in ki:
                cmp["kappa_inf"] = float(abs(r["kappa_inf"] - ki[tag]["kinf"])
                                         / max(ki[tag]["kinf"], 1e-12))
                cmp["noise_share"] = float(abs(r["noise_share"]
                                               - ki[tag]["noise_share"]))
            reb[tag] = {"family": fam, "rebuilt": r, "reldiff": cmp}
            for k, val in cmp.items():
                worst[k] = max(worst.get(k, 0.0), val)
    out["independent_rebuild"] = {
        "n_pairs": len(reb), "worst_relative_diff_by_field": worst,
        "worst_overall": max(worst.values()) if worst else None}
    out["rebuild_detail"] = {k: v["reldiff"] for k, v in reb.items()}

    # ---- 3. ranges quoted in the pre-registration ----
    allv = {}
    for fam, dd in (("dualclass", d1), ("etf", d2)):
        for k, v in dd.items():
            if "skip" in v or "error" in v:
                continue
            allv[k] = (fam, v)
    betas = [v["beta_hat_screen"] for _, v in allv.values()]
    cT1 = [v["c_T1"] for _, v in allv.values()]
    revs = [v["rev_per_tau_obs"] for _, v in allv.values()]
    out["quoted_ranges"] = {
        "beta_hat_screen": [float(min(betas)), float(max(betas))],
        "c_T1": [float(min(cT1)), float(max(cT1))],
        "c_T1_family1": [float(min(v["c_T1"] for f, v in allv.values()
                                   if f == "dualclass")),
                         float(max(v["c_T1"] for f, v in allv.values()
                                   if f == "dualclass"))],
        "c_T1_family2": [float(min(v["c_T1"] for f, v in allv.values()
                                   if f == "etf")),
                         float(max(v["c_T1"] for f, v in allv.values()
                                   if f == "etf"))],
        "rev_per_tau_obs": [float(min(revs)), float(max(revs))],
        "n_pairs": len(allv),
        "rev_max_pair": max(allv, key=lambda k: allv[k][1]["rev_per_tau_obs"]),
        "noise_share": [float(min(v["noise_share"] for v in ki.values())),
                        float(max(v["noise_share"] for v in ki.values()))]}

    # ---- 4. THE DECISION CLAUSES, re-evaluated from the raw JSONs ----
    NOISE_MAX, LAG_MIN, MINW = 0.10, 0.50, 12
    rows = []
    for tag, rec in pc2["pairs"].items():
        best = None
        for T, g in rec["gate"].items():
            pf = g.get("pass_frac_median")
            w = max(g["windows_tau63"], g["windows_tau42"])
            if pf is None:
                continue
            if best is None or pf > best[1]:
                best = (T, pf, w)
        rows.append({
            "pair": tag, "family": rec["family"],
            "noise": rec["noise_share"], "flat": rec["ladder_flatness"],
            "lag10": rec["lag1_over_lag0"], "liquid": rec["liquid_both_legs"],
            "clean": bool(rec["noise_share"] <= NOISE_MAX
                          and rec["lag1_over_lag0"] >= LAG_MIN),
            "best_T": None if best is None else best[0],
            "best_pass": None if best is None else best[1],
            "best_windows": None if best is None else best[2],
            "theta_504": rec["gate"]["T504"]["Theta_inf"],
            "theta_1008": rec["gate"]["T1008"]["Theta_inf"],
            "theta_1512": rec["gate"]["T1512"]["Theta_inf"]})
    qual = [r for r in rows if r["clean"] and r["liquid"]
            and r["best_pass"] is not None and r["best_pass"] >= 0.50
            and r["best_windows"] >= MINW]
    relaxed = [r for r in rows if r["liquid"] and r["noise"] <= 0.25
               and r["best_pass"] is not None and r["best_pass"] >= 0.50
               and r["best_windows"] >= MINW]

    def symbols(tag):
        return set(re.split(r"[_]", tag))
    # greedy symbol-disjoint maximum for the relaxed set
    def max_disjoint(rs):
        best = []
        def rec_(i, used, cur):
            nonlocal best
            if i == len(rs):
                if len(cur) > len(best):
                    best = list(cur)
                return
            s = symbols(rs[i]["pair"])
            if not (s & used):
                rec_(i + 1, used | s, cur + [rs[i]["pair"]])
            rec_(i + 1, used, cur)
        rec_(0, set(), [])
        return best
    out["clause_1"] = {
        "fidelity_rule": {"noise_share_max": NOISE_MAX,
                          "lag1_over_lag0_min": LAG_MIN,
                          "min_nonoverlapping_windows": MINW},
        "clean_and_liquid_pairs": sorted(r["pair"] for r in rows
                                         if r["clean"] and r["liquid"]),
        "qualifying_pairs": sorted(r["pair"] for r in qual),
        "n_qualifying": len(qual),
        "requirement": 3,
        "FIRES": len(qual) < 3,
        "relaxed_noise25_qualifying": sorted(r["pair"] for r in relaxed),
        "relaxed_noise25_max_symbol_disjoint": max_disjoint(relaxed),
        "relaxed_noise25_flatness": {r["pair"]: r["flat"] for r in relaxed}}
    out["frontier_rows"] = sorted(rows, key=lambda r: -r["theta_504"])

    sp = json.load(open(os.path.join(RES, "statpower.json")))
    zs = [v["z"] for v in sp["pairs"].values()]
    zp = float(np.sqrt(np.sum(np.square(zs))))
    from scipy.stats import norm
    out["clause_2"] = {
        "pooled_z_recomputed": zp,
        "pooled_z_committed": sp["pooled_z"],
        "power_two_sided_recomputed": float(norm.cdf(zp - 1.959964)
                                            + norm.cdf(-zp - 1.959964)),
        "power_committed": sp["pooled_power_5pct_two_sided"],
        "power_one_sided_5pct": float(norm.sf(1.644854 - zp)),
        "requirement": 0.80,
        "FIRES": sp["pooled_power_5pct_two_sided"] < 0.80,
        "attenuations": {k: v["attenuation"] for k, v in sp["pairs"].items()},
        "per_pair_z": {k: v["z"] for k, v in sp["pairs"].items()}}

    # statpower inputs vs the screen (were the hardcoded CASES faithful?)
    caseslike = {}
    for tag, v in sp["pairs"].items():
        key = tag.replace("HEIA", "HEIA")
        src = None
        for k2, r2 in ki.items():
            if k2.replace("-", "_").replace("/", "_").upper() == tag.upper():
                src = (k2, r2)
        caseslike[tag] = {"chi_used": v["chi"], "Theta_used": v["Theta"],
                          "matched_kappa_inf_pair": src[0] if src else None,
                          "kappa_inf_json": src[1]["kinf"] if src else None,
                          "chi_json": src[1]["chi"] if src else None}
    out["statpower_input_audit"] = caseslike

    # ---- 5. look-ahead scan ----
    scan = {}
    for fn in sorted(os.listdir(APP)):
        if not fn.endswith(".py"):
            continue
        src = open(os.path.join(APP, fn)).read()
        scan[fn] = {
            "uses_python_hash": bool(re.search(r"(?<![A-Za-z_])hash\(", src)),
            "heldout_slices": re.findall(r"\[\s*sn\s*:\s*\]|\[\s*sn\s*:[^\]]", src),
            "reads_n_heldout": "n_heldout" in src,
            "reads_raw_data": "load(" in src or "np.load" in src}
    out["lookahead_scan"] = scan
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1, default=float)

    # ---- print ----
    print("== universe ==")
    print(json.dumps(out["universe"], indent=1)[:1200])
    print("\n== independent rebuild from raw bars ==")
    print("pairs rebuilt:", out["independent_rebuild"]["n_pairs"])
    for k, v in sorted(worst.items(), key=lambda kv: -kv[1]):
        print(f"  worst rel. diff  {k:20s} {v:.3e}")
    print("\n== quoted ranges ==")
    print(json.dumps(out["quoted_ranges"], indent=1))
    print("\n== CLAUSE 1 ==")
    c1 = out["clause_1"]
    print("clean+liquid:", c1["clean_and_liquid_pairs"])
    print("qualifying (>=50% gate, >=12 windows):", c1["qualifying_pairs"])
    print("FIRES:", c1["FIRES"])
    print("relaxed(noise<=25%) qualifying:", c1["relaxed_noise25_qualifying"])
    print("  max symbol-disjoint subset:", c1["relaxed_noise25_max_symbol_disjoint"])
    print("\n== CLAUSE 2 ==")
    print(json.dumps(out["clause_2"], indent=1))
    print("\n== look-ahead scan ==")
    for k, v in scan.items():
        print(f"  {k:20s} hash()={v['uses_python_hash']} "
              f"heldout_slices={v['heldout_slices']}")
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
