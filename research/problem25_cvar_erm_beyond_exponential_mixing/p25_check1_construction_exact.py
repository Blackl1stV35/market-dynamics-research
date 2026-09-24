"""
Problem 25, check 1 -- EXACT (enumeration) checks of the lower-bound construction in
notes/problem25_cvar_erm_beyond_exponential_mixing/attempt1_*.md, sections 4.2-4.5.
Nothing here is Monte Carlo: every number is an exact finite sum.

1a. beta(k) upper bound (Claim 4.2).  The true beta(k) is a supremum over the whole past/future
    sigma-fields, so it CANNOT be computed by enumeration; but the total-variation distance between
    the joint law and the product law of two FINITE windows is a lower bound on beta(k).  The
    analytic claim beta(k) <= 2 (m-k) th p0 must therefore be >= every window-TV.  A window-TV that
    exceeded the analytic bound would refute Claim 4.2.
1b. Exact TV(P_1^(n), P_2^(n)) of the observed vector Z_1..Z_n for small n, compared with the
    Pinsker/KL bound of section 4.4, and with the i.i.d. Bernoulli(p_th) analogue at n and at n/m.
1c. Closed-form ingredients of section 4.3/4.5: R_alpha(h_B) = p b / alpha by direct numerical
    minimisation, moment constraints, (hypothesis h_A = c*1{U<=alpha} with an auxiliary independent uniform coordinate U; only p_2 <= alpha is needed) and the inequality
        Delta >= 0.1875 * alpha^-1 M^(1/(1+eps)) (m/(5n))^(eps/(1+eps))
    over a wide parameter grid (with the assumption checks 2 <= m <= 5n/8 and p_2 <= alpha; NOTE the first draft required p_2 <= alpha^(1+1/eps) because h_A was a constant loss -- see note section 4.3 and round-1 correction).
"""
import itertools
import json
import math
import os
import numpy as np

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "p25_check1_construction_exact.json")


def zpatterns_from_xi(nbits, m, n_z, z_start):
    """All 2^nbits xi-configurations (xi index 0..nbits-1 correspond to time indices `xi0..`),
    returns for each configuration the integer code of Z_{z_start..z_start+n_z-1}, where
    Z_t = 1 iff any xi_s = 1 for s in (t-m, t], with the xi array indexed from time `xi0`
    such that array index j <-> time xi0 + j.  Here xi0 is chosen by the caller through z_start:
    the first Z time z_start needs xi times z_start-m+1 .. ; we pass arrays already aligned so that
    array index j <-> time (z_start - m + 1 + j)."""
    N = 1 << nbits
    idx = np.arange(N, dtype=np.int64)
    bits = ((idx[:, None] >> np.arange(nbits)[None, :]) & 1).astype(np.int8)  # N x nbits
    code = np.zeros(N, dtype=np.int64)
    for r in range(n_z):
        # Z_{z_start+r} uses array indices r .. r+m-1
        z = bits[:, r:r + m].max(axis=1)
        code |= (z.astype(np.int64) << r)
    return bits, code


def config_prob(bits, q):
    k = bits.sum(axis=1)
    L = bits.shape[1]
    return (q ** k) * ((1.0 - q) ** (L - k))


def check_1a(m, L, q_list):
    out = []
    for q in q_list:                      # q = th * p0
        for k in range(1, m):
            # Past: Z_{-L+1..0}; Future: Z_{k..k+L-1}. xi times needed: from (-L+1)-(m-1) to k+L-1.
            t_lo = -L + 1 - (m - 1)
            t_hi = k + L - 1
            nb = t_hi - t_lo + 1
            N = 1 << nb
            idx = np.arange(N, dtype=np.int64)
            bits = ((idx[:, None] >> np.arange(nb)[None, :]) & 1).astype(np.int8)
            pr = config_prob(bits, q)
            # array index j <-> time t_lo + j
            def zt(t):
                lo = (t - m + 1) - t_lo
                return bits[:, lo:lo + m].max(axis=1).astype(np.int64)
            pc = np.zeros(N, dtype=np.int64)
            for r, t in enumerate(range(-L + 1, 1)):
                pc |= (zt(t) << r)
            fc = np.zeros(N, dtype=np.int64)
            for r, t in enumerate(range(k, k + L)):
                fc |= (zt(t) << r)
            J = np.zeros((1 << L, 1 << L))
            np.add.at(J, (pc, fc), pr)
            Pm = J.sum(axis=1)
            Fm = J.sum(axis=0)
            tv = 0.5 * np.abs(J - np.outer(Pm, Fm)).sum()
            bound = 2.0 * (m - k) * q
            out.append({"m": m, "L": L, "q": q, "k": k, "window_TV": float(tv), "analytic_bound": bound,
                        "ratio_TV_over_bound": float(tv / bound), "violated": bool(tv > bound + 1e-15)})
    return out


def exact_tv_and_kl_1b(n, m, p0):
    # xi times 2-m..n  -> nb = n+m-1 bits ; Z_1..Z_n ; array index j <-> time 2-m+j
    nb = n + m - 1
    N = 1 << nb
    idx = np.arange(N, dtype=np.int64)
    bits = ((idx[:, None] >> np.arange(nb)[None, :]) & 1).astype(np.int8)
    code = np.zeros(N, dtype=np.int64)
    for r in range(n):
        z = bits[:, r:r + m].max(axis=1).astype(np.int64)
        code |= (z << r)
    res = {}
    laws = {}
    for th in (1, 2):
        pr = config_prob(bits, th * p0)
        law = np.bincount(code, weights=pr, minlength=1 << n)
        laws[th] = law
    tv = 0.5 * np.abs(laws[1] - laws[2]).sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        kl_z_21 = float(np.sum(np.where(laws[2] > 0, laws[2] * np.log(laws[2] / laws[1]), 0.0)))
        kl_z_12 = float(np.sum(np.where(laws[1] > 0, laws[1] * np.log(laws[1] / laws[2]), 0.0)))
    a = p0
    kl_xi_21 = (n + m - 1) * (2 * a * math.log(2) + (1 - 2 * a) * math.log((1 - 2 * a) / (1 - a)))
    pin_z = math.sqrt(kl_z_21 / 2)
    pin_xi = math.sqrt(kl_xi_21 / 2)
    # iid Bernoulli(p_th) analogues (n samples and floor(n/m) samples)
    def iid_tv(nn, p1, p2):
        tot = 0.0
        for kk in range(nn + 1):
            a1 = math.comb(nn, kk) * p1 ** kk * (1 - p1) ** (nn - kk)
            a2 = math.comb(nn, kk) * p2 ** kk * (1 - p2) ** (nn - kk)
            tot += abs(a1 - a2)
        return 0.5 * tot
    p1 = 1 - (1 - p0) ** m
    p2 = 1 - (1 - 2 * p0) ** m
    return {"n": n, "m": m, "p0": p0, "TV_exact": float(tv), "KL_Z_(2||1)": kl_z_21, "KL_Z_(1||2)": kl_z_12,
            "KL_xi_(2||1)": kl_xi_21, "pinsker_from_KL_Z": pin_z, "pinsker_from_KL_xi": pin_xi,
            "chain_TV<=pinsker_Z<=pinsker_xi": bool(tv <= pin_z + 1e-12 and pin_z <= pin_xi + 1e-12),
            "iid_TV_n": iid_tv(n, p1, p2), "iid_TV_n_over_m": iid_tv(max(1, n // m), p1, p2),
            "p1": p1, "p2": p2}


def cvar_two_point(p, b, alpha):
    """direct numerical minimisation of the RU objective for the two-point loss X in {0,b}, P(X=b)=p."""
    ts = np.linspace(-0.5 * b, 1.5 * b, 200001)
    G = ts + (p * np.maximum(b - ts, 0) + (1 - p) * np.maximum(0 - ts, 0)) / alpha
    return float(G.min())


def a_c(n, betabar, c, amax=None):
    a = 1
    amax = amax or n
    # betabar is a callable; monotone -> use doubling then bisection on n*betabar(a) <= c*a
    def ok(a):
        return n * betabar(a) <= c * a
    if ok(1):
        return 1
    hi = 2
    while not ok(hi):
        hi *= 2
        if hi > 10 * amax:
            return None
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def check_1c():
    rows = []
    worst = None
    n_bad = 0
    for gamma in (0.5, 1.0, 2.0, 3.0):
        for c0 in (1.0, 0.3):
            bb = lambda k, g=gamma, c=c0: min(1.0, c * k ** (-g))
            for n in (10 ** 3, 10 ** 4, 10 ** 6, 10 ** 9, 10 ** 12):
                m = a_c(n, bb, 4.0 / 5.0)
                a_up = a_c(n, bb, 1.0 / 8.0)
                for eps in (0.2, 0.5, 0.9):
                    for alpha in (0.05, 0.1, 0.25):
                        M = 1.0
                        p0 = 1.0 / (5 * n)
                        assum = (m is not None and m >= 2 and m <= 5 * n / 8.0)
                        if not assum:
                            rows.append({"gamma": gamma, "c0": c0, "n": n, "eps": eps, "alpha": alpha, "skipped": "m outside [2,5n/8]", "m": m})
                            continue
                        p1 = 1 - (1 - p0) ** m
                        p2 = 1 - (1 - 2 * p0) ** m
                        ok_p = p2 <= alpha        # corrected condition (round-1 finding): auxiliary-coordinate h_A needs only p2 <= alpha
                        # mixing constraint of Claim 4.2 with th=2 at every k<m
                        mix_ok = all(2 * (m - k) * 2 * p0 <= bb(k) + 1e-18 for k in range(1, m)) if m <= 5000 else (4 * (m - 1) * p0 <= bb(m - 1))
                        if not ok_p:
                            rows.append({"gamma": gamma, "c0": c0, "n": n, "eps": eps, "alpha": alpha, "skipped": "p2 > alpha", "m": m, "p2": p2})
                            continue
                        b = (M / p2) ** (1 / (1 + eps))
                        c = (p1 + p2) * b / (2 * alpha)
                        mom_ok = (p2 * b ** (1 + eps) <= M * (1 + 1e-12)) and (alpha * c ** (1 + eps) <= M * (1 + 1e-12))   # h_A = c*1{U<=alpha}: E l^(1+eps) = alpha c^(1+eps)
                        Delta = (p2 - p1) * b / (2 * alpha)
                        bound = 0.1875 * alpha ** -1 * M ** (1 / (1 + eps)) * (m / (5.0 * n)) ** (eps / (1 + eps))
                        ratio = Delta / bound
                        r = {"gamma": gamma, "c0": c0, "n": n, "eps": eps, "alpha": alpha, "m": m, "a_up": a_up,
                             "a_up_over_m": a_up / m, "Delta": Delta, "bound": bound, "Delta_over_bound": ratio,
                             "mixing_constraint_ok": bool(mix_ok), "moment_ok": bool(mom_ok)}
                        if ratio < 1 or not mix_ok or not mom_ok:
                            n_bad += 1
                        if worst is None or ratio < worst:
                            worst = ratio
                        rows.append(r)
    # direct RU minimisation spot-checks
    spot = []
    rng = np.random.default_rng(11)
    for _ in range(6):
        p = float(rng.uniform(1e-4, 0.05)); alpha = float(rng.uniform(max(p * 1.2, 0.06), 0.3)); b = float(rng.uniform(0.5, 30))
        spot.append({"p": p, "alpha": alpha, "b": b, "R_numeric": cvar_two_point(p, b, alpha), "R_closed_form": p * b / alpha})
    return rows, worst, n_bad, spot



def check_1d():
    """crossing-length ratio a_{1/8}/a_{4/5} for exponential and polynomial betabar (claim (M) needs it bounded)."""
    rows = []
    for c0, c1 in ((1.0, 1.0), (1.0, 0.2), (5.0, 1.0)):
        bb = lambda k, a=c0, b=c1: min(1.0, a * math.exp(-b * k))
        for n in (10 ** 3, 10 ** 5, 10 ** 8, 10 ** 12, 10 ** 15):
            lo_, up_ = a_c(n, bb, 4.0 / 5.0), a_c(n, bb, 1.0 / 8.0)
            rows.append({"family": "exp", "c0": c0, "c1": c1, "n": n, "a_4/5": lo_, "a_1/8": up_, "ratio": up_ / lo_})
    for g in (0.25, 0.5, 1.0, 2.0, 5.0):
        bb = lambda k, gg=g: min(1.0, k ** (-gg))
        for n in (10 ** 3, 10 ** 6, 10 ** 12):
            lo_, up_ = a_c(n, bb, 4.0 / 5.0), a_c(n, bb, 1.0 / 8.0)
            rows.append({"family": "poly", "gamma": g, "n": n, "a_4/5": lo_, "a_1/8": up_, "ratio": up_ / lo_,
                         "theory_(32/5)^(1/(1+g))": (32.0 / 5.0) ** (1.0 / (1 + g))})
    return rows

def main():
    out = {}
    print("== 1a: window-TV vs analytic beta bound ==")
    a1 = []
    for m, L, ql in ((3, 6, (0.02, 0.1, 0.2)), (4, 6, (0.02, 0.05, 0.1))):
        a1 += check_1a(m, L, ql)
    viol = [r for r in a1 if r["violated"]]
    for r in a1:
        print(f"m={r['m']} L={r['L']} q={r['q']:<5} k={r['k']}  windowTV={r['window_TV']:.5f}  bound={r['analytic_bound']:.5f}  ratio={r['ratio_TV_over_bound']:.3f}")
    print("violations:", len(viol))
    out["check_1a"] = {"rows": a1, "n_violations": len(viol),
                       "max_ratio": max(r["ratio_TV_over_bound"] for r in a1)}

    print("== 1b: exact TV(P1^n,P2^n) ==")
    b1 = []
    for (n, m, p0) in ((14, 3, 0.03), (14, 5, 0.03), (16, 4, 0.05), (16, 6, 0.02)):
        r = exact_tv_and_kl_1b(n, m, p0)
        b1.append(r)
        print({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
    out["check_1b"] = b1

    print("== 1c: closed-form ingredients over a parameter grid ==")
    rows, worst, n_bad, spot = check_1c()
    used = [r for r in rows if "Delta" in r]
    skipped = [r for r in rows if "skipped" in r]
    print("cells used:", len(used), " skipped (assumption fails):", len(skipped), " min Delta/bound:", worst, " violations:", n_bad)
    print("a_up/m range:", min(r["a_up_over_m"] for r in used), max(r["a_up_over_m"] for r in used))
    print("RU spot checks (numeric vs closed form):")
    for s in spot:
        print("  ", {k: round(v, 6) for k, v in s.items()})
    out["check_1c"] = {"n_cells_used": len(used), "n_cells_skipped": len(skipped), "min_Delta_over_bound": worst,
                       "n_violations": n_bad, "a_up_over_m_min": min(r["a_up_over_m"] for r in used),
                       "a_up_over_m_max": max(r["a_up_over_m"] for r in used), "ru_spot_checks": spot,
                       "skipped_examples": skipped[:6], "rows": used}
    print("== 1d: crossing-length ratios ==")
    d1 = check_1d()
    for r in d1:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    out["check_1d"] = d1
    os.makedirs(os.path.dirname(RES), exist_ok=True)
    with open(RES, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", RES)


if __name__ == "__main__":
    main()
