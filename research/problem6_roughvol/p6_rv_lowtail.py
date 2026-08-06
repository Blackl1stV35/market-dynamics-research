"""
Problem 6 applied scoping, part B.

Does the fat-Cantor boundary structure (attempt1 Thm B + Cor B', CONFIRMED) leave any
signature in realised variance that a real high-frequency series could be tested against?

Three pieces, all on the SAME statistic so they are directly comparable:

  (B1) simulate rough Heston at published-style calibrations, on a 1-minute grid, and
       measure how much time the variance spends at/near the boundary (checks that the
       simulation reproduces the Bourdon-Jeannin atom order of magnitude);
  (B2) turn each simulated variance path into 1-minute returns and compute the
       normalised realised-variance low-tail statistic;
  (B3) compute the identical statistic on real Binance 1-minute closes and on a
       no-atom control (log-normal spot variance with matched dispersion, no boundary),
       plus the pure chi-square sampling-noise null.

If (B2) and (B3) are indistinguishable, the boundary structure has no testable
realised-variance footprint -- which is the scoping question.

Scheme.  V_t = v0 + int K(t-s)(b - kappa V_s) ds + nu int K(t-s) sqrt(V_s) dW_s,
K(t)=t^{H-1/2}/Gamma(H+1/2).  Explicit Euler on a uniform grid with
  * exact cell integrals for the drift:  a_m = G(m dt) - G((m-1) dt),  G(x)=x^{H+1/2}/Gamma(H+3/2)
  * L2-matched cell weights for the noise: c_m = sqrt( (1/dt) int_{(m-1)dt}^{m dt} K(u)^2 du )
    (avoids the K(0)=inf blow-up of a naive left-point rule and preserves each cell's variance)
  * truncation V -> max(V,0), the standard fix; its bias is checked by halving dt.

Deterministic given the seeds printed below.  Writes results/rv_lowtail.json.
"""
import json
import os
import numpy as np
from scipy.special import gamma as G
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
DATA = r"D:/market-dynamics-research/data/crypto_lowcap"

MIN_PER_YEAR = 365.25 * 24 * 60.0
CHUNK_MIN = 20000           # ~13.9 days: one simulated path = one real-data chunk
WINDOWS = [5, 15, 60, 240]  # realised-variance window lengths, minutes
EPS = [0.05, 0.10, 0.25, 0.50]
QS = [0.01, 0.05, 0.10, 0.25, 0.50]


# ------------------------------------------------------------------ simulation
def simulate_rough_heston(H, nu, v0, kappa, theta, n, dt, n_paths, seed):
    """Euler-with-truncation for the Volterra square-root SDE.  Returns V (n+1, n_paths)."""
    b = kappa * theta
    m = np.arange(1, n + 1) * dt
    Gm = m ** (H + 0.5) / G(H + 1.5)
    a = np.diff(np.concatenate([[0.0], Gm]))                      # drift cell integrals
    k2 = (np.arange(0, n + 1) * dt) ** (2 * H) / (2 * H * G(H + 0.5) ** 2)
    c = np.sqrt(np.diff(k2) / dt)                                 # L2-matched noise weights

    rng = np.random.default_rng(seed)
    dW = rng.normal(0.0, np.sqrt(dt), size=(n, n_paths))
    V = np.empty((n + 1, n_paths))
    V[0] = v0
    drift_src = np.empty((n, n_paths))       # (b - kappa V_j)
    diff_src = np.empty((n, n_paths))        # nu sqrt(V_j) dW_j
    for i in range(n):
        drift_src[i] = b - kappa * V[i]
        diff_src[i] = nu * np.sqrt(V[i]) * dW[i]
        # V[i+1] = v0 + sum_{j<=i} a[i-j] drift_src[j] + sum_{j<=i} c[i-j] diff_src[j]
        w_a = a[i::-1]
        w_c = c[i::-1]
        V[i + 1] = v0 + w_a @ drift_src[:i + 1] + w_c @ diff_src[:i + 1]
        np.maximum(V[i + 1], 0.0, out=V[i + 1])
    return V


def boundary_occupation(V, theta):
    """Fraction of grid time with V at / near the boundary."""
    return {
        "frac_V_eq_0": float(np.mean(V == 0.0)),
        "frac_V_lt_1pct_theta": float(np.mean(V < 0.01 * theta)),
        "frac_V_lt_10pct_theta": float(np.mean(V < 0.10 * theta)),
        "frac_V_lt_50pct_theta": float(np.mean(V < 0.50 * theta)),
        "median_V_over_theta": float(np.median(V) / theta),
    }


# ------------------------------------------------------------------ statistic
def lowtail_stat(rets, chunk=CHUNK_MIN):
    """rets: 1-d array of 1-minute returns.  Chunk it, RV over each window length,
    normalise by the within-chunk median, return low-tail quantiles and frac(u<=eps)."""
    n_chunks = len(rets) // chunk
    out = {}
    for W in WINDOWS:
        us = []
        for ci in range(n_chunks):
            r = rets[ci * chunk:(ci + 1) * chunk]
            nb = len(r) // W
            rv = (r[:nb * W].reshape(nb, W) ** 2).sum(axis=1)
            med = np.median(rv)
            if med <= 0:
                continue
            us.append(rv / med)
        if not us:
            continue
        u = np.concatenate(us)
        d = {"n_windows": int(u.size), "n_chunks": int(n_chunks)}
        for q in QS:
            d[f"q{int(q*100):02d}"] = float(np.quantile(u, q))
        for e in EPS:
            d[f"frac_le_{e}"] = float(np.mean(u <= e))
        out[str(W)] = d
    return out


def chi2_null():
    """Pure sampling noise: RV over W iid N(0,v) returns -> chi2_W / W, median-normalised."""
    out = {}
    for W in WINDOWS:
        med = chi2.ppf(0.5, W)
        d = {}
        for q in QS:
            d[f"q{int(q*100):02d}"] = float(chi2.ppf(q, W) / med)
        for e in EPS:
            d[f"frac_le_{e}"] = float(chi2.cdf(e * med, W))
        out[str(W)] = d
    return out


# ------------------------------------------------------------------ real data
def load_real(sym):
    d = np.load(os.path.join(DATA, f"{sym}_1m.npz"))
    c = d["close"].astype(float)
    ms = d["open_ms"]
    ok = np.isfinite(c) & (c > 0)
    c, ms = c[ok], ms[ok]
    r = np.diff(np.log(c))
    gap = np.diff(ms) != 60000                    # drop returns spanning a data gap
    r = r[~gap]
    return r


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {"windows": WINDOWS, "chunk_minutes": CHUNK_MIN}
    dt = 1.0 / MIN_PER_YEAR

    print("=" * 100)
    print("B1. Rough Heston simulated on a 1-minute grid: boundary occupation")
    print("=" * 100)
    sims = [
        # label,                    H,    nu,   v0,    kappa, theta, n,     paths, seed
        ("H=0.10 nu=0.30 (SPX-ish)", 0.10, 0.30, 0.040, 0.30, 0.040, 20000, 16, 20260806),
        ("H=0.05 nu=0.30",           0.05, 0.30, 0.040, 0.30, 0.040, 20000, 16, 20260807),
        ("H=0.10 nu=0.15 (small nu)", 0.10, 0.15, 0.040, 0.30, 0.040, 20000, 16, 20260808),
    ]
    res["sim"] = {}
    sim_rets = {}
    for label, H, nu, v0, kappa, theta, n, npaths, seed in sims:
        V = simulate_rough_heston(H, nu, v0, kappa, theta, n, dt, npaths, seed)
        occ = boundary_occupation(V, theta)
        rng = np.random.default_rng(seed + 1)
        Z = rng.normal(size=(n, npaths))
        r = np.sqrt(np.maximum(V[:-1], 0.0) * dt) * Z
        sim_rets[label] = r.T.reshape(-1)          # concatenate paths
        res["sim"][label] = {"params": dict(H=H, nu=nu, v0=v0, kappa=kappa, theta=theta,
                                            n=n, n_paths=npaths, dt_years=dt, seed=seed),
                             "occupation": occ}
        print(f"  {label:<28} V==0 {occ['frac_V_eq_0']:.3f} | V<1%th {occ['frac_V_lt_1pct_theta']:.3f}"
              f" | V<10%th {occ['frac_V_lt_10pct_theta']:.3f} | V<50%th {occ['frac_V_lt_50pct_theta']:.3f}"
              f" | med(V)/th {occ['median_V_over_theta']:.3f}")

    # step-size check on the leading calibration (does truncation drive the occupation?)
    print("\n  step-size check (H=0.10, nu=0.30), same total horizon:")
    res["sim_dt_check"] = {}
    for mult, n in ((1, 10000), (2, 20000), (4, 40000)):
        dtc = (1.0 / MIN_PER_YEAR) * (4 // mult)
        V = simulate_rough_heston(0.10, 0.30, 0.040, 0.30, 0.040, n, dtc, 8, 424242 + mult)
        occ = boundary_occupation(V, 0.040)
        res["sim_dt_check"][f"dt={4//mult}min,n={n}"] = occ
        print(f"    dt = {4//mult:>2} min, n = {n:>6}:  V==0 {occ['frac_V_eq_0']:.3f} | "
              f"V<10%th {occ['frac_V_lt_10pct_theta']:.3f} | med(V)/th {occ['median_V_over_theta']:.3f}")

    # ------------------------------------------------------------------ control
    print()
    print("=" * 100)
    print("B2/B3. Normalised realised-variance low tail: model vs real data vs no-atom control")
    print("=" * 100)

    # no-atom control: log-normal spot variance, no boundary, dispersion matched to the
    # H=0.10 nu=0.30 simulation's log-variance dispersion.
    Vref = simulate_rough_heston(0.10, 0.30, 0.040, 0.30, 0.040, 20000, dt, 16, 20260806)
    sd_log = float(np.std(np.log(np.maximum(Vref, 1e-12))[Vref > 0]))
    rng = np.random.default_rng(777)
    ln_V = 0.040 * np.exp(sd_log * rng.normal(size=(20000, 16)) - 0.5 * sd_log ** 2)
    ln_r = np.sqrt(ln_V * dt) * rng.normal(size=(20000, 16))
    sim_rets["log-normal V control (iid)"] = ln_r.T.reshape(-1)
    res["control_sd_log_V"] = sd_log

    rows = {}
    for label, r in sim_rets.items():
        rows[label] = lowtail_stat(r)
    for sym in ("BTCUSDT", "ETHUSDT", "XMRUSDT", "NEARUSDT"):
        try:
            rows[f"REAL {sym}"] = lowtail_stat(load_real(sym))
        except Exception as exc:                                    # pragma: no cover
            print(f"  ! {sym}: {exc}")
    rows["chi2 sampling-noise null"] = chi2_null()
    res["lowtail"] = rows

    for W in WINDOWS:
        print(f"\n  window = {W} min   (normalised RV u = RV / within-chunk median)")
        hdr = (f"    {'series':<30}" + "".join(f"{'q'+str(int(q*100)):>8}" for q in QS)
               + "".join(f"{'<='+str(e):>9}" for e in EPS) + f"{'n':>10}")
        print(hdr)
        print("    " + "-" * (len(hdr) - 4))
        for label, d in rows.items():
            if str(W) not in d:
                continue
            e = d[str(W)]
            n = e.get("n_windows", 0)
            print(f"    {label:<30}"
                  + "".join(f"{e['q%02d' % int(q*100)]:>8.3f}" for q in QS)
                  + "".join(f"{e['frac_le_%s' % s]:>9.3f}" for s in EPS)
                  + (f"{n:>10}" if n else f"{'-':>10}"))

    with open(os.path.join(OUT, "rv_lowtail.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwrote {os.path.join(OUT, 'rv_lowtail.json')}")


if __name__ == "__main__":
    main()
