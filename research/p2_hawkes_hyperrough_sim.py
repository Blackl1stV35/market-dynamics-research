# Problem 2 (Hawkes exponent gap): numerical experiments for the hyper-rough regime
# alpha in (0,1/2], vs control alpha > 1/2.
#
# Setup follows Jaisson-Rosenbaum 2016 (arXiv 1504.03100) exactly:
#   phi(x)   = alpha * (1+x)^{-(1+alpha)}    (||phi||_1 = 1, tail K = alpha, delta = Gamma(1-alpha))
#   phi_T    = a_T * phi,   a_T = 1 - lam*delta*T^{-alpha}          (Assumption 2, first part)
#   mu_T     = mu_star * T^{alpha-1} / delta                        (Assumption 2, second part)
#   X^T_t    = (1-a_T)/(T^alpha * mu_star * delta^{-1}) * N_{tT}    (JR2016 normalization)
# Stationary mean intensity: mu_T/(1-a_T) = (mu_star/(lam*delta^2)) * T^{2alpha-1}.
#
# Tested predictions (derived in notes/problem2_hawkes_exponent_gap/attempt1.md):
#  P-A: Var(X_{t+h}-X_t) ~ h^{2alpha+1} for h << 1 (L2-Holder exponent alpha+1/2), alpha<1/2.
#  P-B: sup_t (X_{t+h}-X_t) ~ h^{2alpha} (burst/uniform exponent; JR2016 bound sharp),
#       strictly below the typical exponent alpha+1/2 -> multifractality.
#  P-C: RV-proxy variogram m2(l) = 2[V(D)+sq - C(l)]/D^2 with two-point function
#       gamma(u) = Gamma0 * u^{2alpha-1}, Gamma0 = lam*G(1-2a)/(mu*G(a)G(1-a));
#       apparent GJR Hurst Hhat = chord slope /2 ~ 0.03-0.15 for alpha in (0.15,0.45),
#       NOT alpha - 1/2 < 0.
#  P-D: spot intensity normalized to mean one has Var ~ T^{1-2alpha} -> infinity (alpha<1/2)
#       and O(1) for alpha>1/2.
#
# Run:  python p2_hawkes_hyperrough_sim.py

import numpy as np
from math import gamma as G
import json, time

rng = np.random.default_rng(20260802)


def simulate_hawkes_cluster(alpha, T, U, lam=1.0, mu_star=1.0, seed=None):
    """Branching simulation. Returns event times on [0, U*T] (real time)."""
    r = np.random.default_rng(seed)
    delta = G(1.0 - alpha)
    aT = 1.0 - lam * delta * T ** (-alpha)
    assert 0 < aT < 1
    muT = mu_star * T ** (alpha - 1.0) / delta
    S = U * T
    n0 = r.poisson(muT * S)
    parents = r.uniform(0.0, S, size=n0)
    all_events = [parents]
    gen = parents
    while gen.size > 0:
        counts = r.poisson(aT, size=gen.size)
        base = np.repeat(gen, counts)
        if base.size == 0:
            break
        u = r.uniform(size=base.size)
        delays = u ** (-1.0 / alpha) - 1.0
        child = base + delays
        child = child[child < S]
        all_events.append(child)
        gen = child
    ev = np.concatenate(all_events)
    ev.sort()
    return ev, aT, muT, delta


def rescaled_increments(ev, alpha, T, U, mu_star, lam, binsize, t0):
    """Counts on rescaled grid of width `binsize` starting at rescaled time t0,
    multiplied by the JR2016 space normalization -> increments of X^T."""
    delta = G(1.0 - alpha)
    aT = 1.0 - lam * delta * T ** (-alpha)
    quantum = (1.0 - aT) / (T ** alpha * mu_star / delta)   # X-mass per event
    tt = ev / T
    tt = tt[(tt >= t0) & (tt < U)]
    nbins = int(round((U - t0) / binsize))
    idx = ((tt - t0) / binsize).astype(np.int64)
    idx = idx[idx < nbins]
    counts = np.bincount(idx, minlength=nbins)
    return counts * quantum, quantum


def variogram(dX, binsize, hs):
    """Var of X-increments over spans h (multiples of binsize)."""
    X = np.concatenate([[0.0], np.cumsum(dX)])
    out = {}
    for h in hs:
        k = int(round(h / binsize))
        if k < 1 or k >= len(X) - 1:
            continue
        inc = X[k:] - X[:-k]
        out[h] = float(np.var(inc))
    return out


def sup_increment(dX, binsize, hs):
    X = np.concatenate([[0.0], np.cumsum(dX)])
    out = {}
    for h in hs:
        k = int(round(h / binsize))
        if k < 1 or k >= len(X) - 1:
            continue
        inc = X[k:] - X[:-k]
        out[h] = float(np.max(inc))
    return out


def loglog_slope(d, xmin, xmax):
    xs = np.array(sorted([x for x in d if xmin <= x <= xmax]))
    if len(xs) < 3:
        return np.nan
    ys = np.array([d[x] for x in xs])
    return float(np.polyfit(np.log(xs), np.log(ys), 1)[0])


def gjr_pipeline(RV, lags, qs):
    """GJR-style m_q(l) = mean |log RV_{k+l} - log RV_k|^q ; returns zeta_q fits."""
    lRV = np.log(RV)
    m = {q: {} for q in qs}
    for l in lags:
        d = np.abs(lRV[l:] - lRV[:-l])
        for q in qs:
            m[q][l] = float(np.mean(d ** q))
    zeta = {}
    for q in qs:
        ls = np.array(lags, dtype=float)
        ys = np.array([m[q][l] for l in lags])
        zeta[q] = float(np.polyfit(np.log(ls), np.log(ys), 1)[0])
    return m, zeta


def predicted_m2_linear(alpha, lam, mu_star, D, ells, sq):
    """Predicted linear-RV variogram from gamma(u) = Gamma0 u^{2a-1} (pure-power regime),
    plus point-process quantum noise sq (per-window variance, X units)."""
    Gamma0 = lam * G(1 - 2 * alpha) / (mu_star * G(alpha) * G(1 - alpha))
    def GG(x):
        return 0.0 if x <= 0 else x ** (2 * alpha + 1) / (2 * alpha * (2 * alpha + 1))
    V = Gamma0 * D ** (2 * alpha + 1) / (alpha * (2 * alpha + 1))
    out = {}
    for l in ells:
        lD = l * D
        C = Gamma0 * (GG(lD + D) - 2 * GG(lD) + GG(lD - D))
        out[l] = 2.0 * (V + sq - C) / D ** 2
    return out


def chord_H(alpha, x1, x2):
    """Predicted apparent Hurst: chord slope of log m2 between lags x1,x2 (units of D), /2."""
    c = alpha * (2 * alpha + 1)
    f = lambda x: 1.0 - c * x ** (2 * alpha - 1.0)
    return 0.5 * np.log(f(x2) / f(x1)) / np.log(x2 / x1)


def main_run(alpha, T, U, lam, mu_star, seed, label, light=False):
    t_start = time.time()
    ev, aT, muT, delta = simulate_hawkes_cluster(alpha, T, U, lam, mu_star, seed)
    res = {"label": label, "alpha": alpha, "T": T, "U": U, "mu_star": mu_star,
           "n_events": int(ev.size), "one_minus_aT": 1 - aT}
    binsize = 0.005
    t0 = min(300.0, 0.15 * U)  # burn-in (rescaled units)
    dX, quantum = rescaled_increments(ev, alpha, T, U, mu_star, lam, binsize, t0)
    res["quantum"] = quantum
    res["mean_rate_X"] = float(np.mean(dX) / binsize)  # ~ F^{alpha,lam}(t) ~ 1

    # P-A: variogram of X
    hs = [binsize * 2 ** k for k in range(0, 12)]
    vg = variogram(dX, binsize, hs)
    res["variogram"] = {f"{h:g}": v for h, v in vg.items()}
    res["variogram_slope_fit"] = loglog_slope(vg, 0.01, 0.7)
    res["variogram_slope_pred"] = min(2 * alpha + 1, 2.0)

    # P-B: sup increments
    sup = sup_increment(dX, binsize, hs)
    res["sup_slope_fit"] = loglog_slope(sup, 0.02, 2.6)
    res["sup_slope_pred_burst"] = min(2 * alpha, 1.0)
    res["sup_slope_typical"] = min(alpha + 0.5, 1.0)
    # local (pairwise dyadic) slopes to expose pre-asymptotic drift
    hs_sorted = sorted(vg)
    res["variogram_local_slopes"] = [
        round(float(np.log2(vg[hs_sorted[i + 1]] / vg[hs_sorted[i]])), 3)
        for i in range(len(hs_sorted) - 1)]
    if light:
        res["runtime_s"] = round(time.time() - t_start, 1)
        return res

    # P-C: RV pipeline, D = 0.02 rescaled ("1 day", crossover ~ 50 days)
    D = 0.02
    k = int(round(D / binsize))
    nwin = (len(dX) // k) * k
    RV = dX[:nwin].reshape(-1, k).sum(axis=1) / D
    # multiplicative detrend at scale 50 units (2500 windows) to remove ML mean drift
    w = 2500
    kernel = np.ones(w) / w
    ma = np.convolve(RV, kernel, mode="same")
    RVd = RV / np.maximum(ma, 1e-12)
    res["events_per_window"] = float(np.mean(RV) * D / quantum)

    lags = list(range(1, 61))
    m2_emp = {}
    for l in lags:
        d = RV[l:] - RV[:-l]
        m2_emp[l] = float(np.var(d))
    sq = quantum * float(np.mean(RV)) * D  # quantum noise variance per window (X^2 units)
    m2_pred = predicted_m2_linear(alpha, lam, mu_star, D, lags, sq) if alpha < 0.5 else None
    res["m2_linear_emp_1_10_50"] = [m2_emp[1], m2_emp[10], m2_emp[50]]
    if m2_pred:
        res["m2_linear_pred_1_10_50"] = [m2_pred[1], m2_pred[10], m2_pred[50]]
    mq, zeta = gjr_pipeline(np.maximum(RVd, 1e-12), list(range(1, 41)), [0.5, 1.0, 2.0, 3.0])
    res["zeta_q"] = {str(q): z for q, z in zeta.items()}
    res["H_gjr_q05"] = zeta[0.5] / 0.5
    res["H_gjr_q1"] = zeta[1.0] / 1.0
    res["H_gjr_q2"] = zeta[2.0] / 2.0
    res["H_gjr_q3"] = zeta[3.0] / 3.0
    if alpha < 0.5:
        res["H_pred_chord_1_40"] = float(chord_H(alpha, 1, 40))
        res["H_naive"] = alpha - 0.5
    else:
        res["H_pred"] = alpha - 0.5

    # RV autocorrelation decay exponent
    RV0 = RVd - np.mean(RVd)
    ac = {}
    for l in range(1, 41):
        ac[l * D] = float(np.mean(RV0[l:] * RV0[:-l]) / np.var(RV0))
    pos = {x: v for x, v in ac.items() if v > 0}
    res["rv_autocorr_slope"] = loglog_slope(pos, 2 * D, 0.3)
    res["rv_autocorr_slope_pred"] = -(1 - 2 * alpha) if alpha < 0.5 else -(1 - 2 * alpha)
    res["runtime_s"] = round(time.time() - t_start, 1)
    return res


def spot_variance_scan(alpha, Ts, U, lam, mu_star, w_real, seed0):
    """P-D: spot-intensity degeneracy. The spot object lives at FIXED REAL time scale:
    counts in real-time windows of fixed length w_real, normalized to mean one.
    Prediction (alpha < 1/2): Var(C) ~ T^{1-2alpha} -> infinity and P(C < eps) -> 1
    (sparse-spike structure). For alpha > 1/2: Var(C) = O(1)."""
    out = []
    for i, T in enumerate(Ts):
        ev, aT, muT, delta = simulate_hawkes_cluster(alpha, T, U, lam, mu_star, seed0 + i)
        t0 = 100.0 * T  # burn-in in real time
        tt = ev[ev >= t0] - t0
        nb = int((U * T - t0) / w_real)
        idx = (tt / w_real).astype(np.int64)
        idx = idx[idx < nb]
        counts = np.bincount(idx, minlength=nb).astype(float)
        C = counts / np.mean(counts)  # mean-one normalization
        out.append({"T": T, "var_C": float(np.var(C)),
                    "P(C<0.1)": float(np.mean(C < 0.1)),
                    "mean_counts_per_window": float(np.mean(counts)),
                    "n_events": int(ev.size)})
    return out


if __name__ == "__main__":
    results = []
    print("=== main runs ===")
    for (alpha, T, U, mu_star, seed, label, light) in [
        (0.30, 1e5, 2000, 3.0, 1, "hyper-rough alpha=0.30", False),
        (0.45, 3e4, 800, 1.0, 2, "hyper-rough alpha=0.45", False),
        (0.70, 3e3, 200, 1.0, 3, "rough control alpha=0.70", False),
        (0.30, 1e7, 500, 3.0, 11, "exponent check alpha=0.30 T=1e7", True),
        (0.30, 1e6, 800, 3.0, 12, "exponent check alpha=0.30 T=1e6", True),
    ]:
        r = main_run(alpha, T, U, 1.0, mu_star, seed, label, light)
        results.append(r)
        print(json.dumps(r, indent=1, default=str))

    print("=== spot variance scan (alpha=0.3), real windows w=20, predict Var ~ T^{0.4} ===")
    scan = spot_variance_scan(0.30, [1e3, 1e4, 1e5], 500, 1.0, 3.0, 20.0, 100)
    print(json.dumps(scan, indent=1))
    ratios = [scan[i + 1]["var_C"] / scan[i]["var_C"] for i in range(len(scan) - 1)]
    print("Var ratios per decade of T:", ratios, " predicted: ", 10 ** (1 - 2 * 0.30))

    print("=== spot variance scan (alpha=0.7 control), real windows w=20, predict Var = O(1) ===")
    scan2 = spot_variance_scan(0.70, [3e2, 3e3, 3e4], 200, 1.0, 1.0, 20.0, 200)
    print(json.dumps(scan2, indent=1))

    with open("p2_sim_results.json", "w") as f:
        json.dump({"main": results, "spot_scan_a03": scan, "spot_scan_a07": scan2}, f, indent=1)
    print("saved p2_sim_results.json")
