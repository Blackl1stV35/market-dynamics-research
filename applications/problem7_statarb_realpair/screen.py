"""
Engle-Granger screen of all 1596 unordered pairs from the frozen 57-symbol universe,
on the SCREENING SUBSAMPLE ONLY (chronologically first 40 % of the aligned sample).

Computes no PnL of any kind.  Every quantity here is a property of the training-side
data: cointegration, the OU fit of the residual, the leg-correlation chi, the
drift-to-noise of the I(1) leg, band-crossing feasibility at a lower-bound cost, and
the three regime-stability sub-statistics.  The held-out 60 % is never opened.

Outputs results/screen_all_pairs.json (+ .csv) with one row per unordered pair.
"""
import itertools
import json
import os

import numpy as np
from statsmodels.tsa.stattools import adfuller, coint

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "realpair_spot")
OUTD = os.path.join(HERE, "results")
SCREEN_FRAC = 0.40
BARS_PER_DAY = 24
T_MAX_D = 224                      # longest training span in the frozen grid, days
TAU_D = 28                         # evaluation window, days
FEE = 0.00075                      # Binance spot VIP0 with 25 % BNB discount, per leg
HAC_BW = 24                        # hours, for G2


def load():
    syms, data = [], {}
    for f in sorted(os.listdir(DATA)):
        if not f.endswith("_spot_1h.npz"):
            continue
        s = f.replace("_spot_1h.npz", "")
        z = np.load(os.path.join(DATA, f))
        if z["open_time_ms"].size < 40000:
            continue
        data[s] = (z["open_time_ms"], z["close"].astype(np.float64),
                   z["quote_volume"].astype(np.float64))
        syms.append(s)
    return syms, data


def align(a, b):
    ta, ca, va = a
    tb, cb, vb = b
    t, ia, ib = np.intersect1d(ta, tb, return_indices=True)
    return t, ca[ia], cb[ib], va[ia], vb[ib]


def bartlett_lrv(x, bw):
    x = x - x.mean()
    n = x.size
    g0 = float(x @ x) / n
    s = g0
    for h in range(1, bw + 1):
        w = 1.0 - h / (bw + 1.0)
        s += 2.0 * w * float(x[h:] @ x[:-h]) / n
    return s, g0


def hac_t(y, z, bw):
    """OLS y = a + b z ; HAC (Bartlett, bw lags) t-statistic of b."""
    z = z - z.mean()
    y = y - y.mean()
    szz = float(z @ z)
    b = float(z @ y) / szz
    e = y - b * z
    u = z * e
    n = u.size
    s = float(u @ u)
    for h in range(1, bw + 1):
        w = 1.0 - h / (bw + 1.0)
        s += 2.0 * w * float(u[h:] @ u[:-h])
    var_b = s / szz ** 2
    return b, b / np.sqrt(max(var_b, 1e-300))


def a_star(c):
    """Root of c = 2a - 2*sqrt(2)*dawsn(a/sqrt(2)); small-c series for tiny c."""
    from scipy.optimize import brentq
    from scipy.special import dawsn
    if c <= 0:
        return 0.0
    f = lambda a: 2 * a - 2 * np.sqrt(2) * dawsn(a / np.sqrt(2)) - c
    lo, hi = 1e-8, 1.0
    while f(hi) < 0:
        hi *= 2
        if hi > 1e4:
            return hi
    return brentq(f, lo, hi, xtol=1e-12)


def ou_stats(x, bw_hours=168):
    lrv, g0 = bartlett_lrv(x, bw_hours)
    kappa = 2.0 * g0 / lrv if lrv > 0 else np.nan       # per bar
    return kappa, np.sqrt(g0)


def crossings(x, lo, hi):
    """Completed band reversals: alternating touches of the two thresholds."""
    sig = np.zeros(x.size, dtype=np.int8)
    sig[x >= hi] = -1
    sig[x <= lo] = +1
    nz = sig[sig != 0]
    if nz.size == 0:
        return 0
    ch = np.count_nonzero(np.diff(nz) != 0)
    return ch


def pair_row(A, B, t, pa, pb, va, vb, ns):
    la, lb = np.log(pa), np.log(pb)
    la_s, lb_s = la[:ns], lb[:ns]
    # --- Engle-Granger step 1, both orientations; pick the more negative EG t ---
    out = {}
    best = None
    for (yl, xl, ysym, xsym) in ((la_s, lb_s, A, B), (lb_s, la_s, B, A)):
        try:
            tstat, pval, _ = coint(yl, xl, trend="c", maxlag=24, autolag=None)
        except Exception:                                    # noqa: BLE001
            continue
        if best is None or tstat < best[0]:
            best = (tstat, pval, ysym, xsym, yl, xl)
    if best is None:
        return None
    eg_t, eg_p, symA, symB, y, x = best
    z = x - x.mean()
    beta = float(z @ (y - y.mean())) / float(z @ z)
    mu = float(y.mean() - beta * x.mean())
    resid = y - beta * x - mu
    kappa, s = ou_stats(resid)
    if not np.isfinite(kappa) or kappa <= 0:
        return None
    hl_h = np.log(2) / kappa
    # --- chi: correlation of the OU driver with the I(1) leg's driver ---
    dr, dx = np.diff(resid), np.diff(x)
    chi = float(np.corrcoef(dr, dx)[0, 1])
    sigB = float(dx.std(ddof=1))
    driftB = float(dx.mean())
    tmaxb = T_MAX_D * BARS_PER_DAY
    drift_tn = abs(driftB) * tmaxb / (sigB * np.sqrt(tmaxb))
    # --- leg B unit-root check (Model M requires I(1)) ---
    try:
        adfB_p = float(adfuller(x, maxlag=24, autolag=None, regression="c")[1])
    except Exception:                                        # noqa: BLE001
        adfB_p = np.nan
    # --- cost, lower bound (maker/fee-only, both legs) ---
    ctil = 2.0 * FEE * (1.0 + abs(beta))
    c = ctil / s
    ast = a_star(c)
    # --- G2 tradeable reversion, one-bar execution lag ---
    b_lag1, t_lag1 = hac_t(resid[2:] - resid[1:-1], resid[:-2] - resid.mean(), HAC_BW)
    b_lag0, t_lag0 = hac_t(resid[1:] - resid[:-1], resid[:-1] - resid.mean(), HAC_BW)
    # --- G3 band crossings per evaluation window ---
    taub = TAU_D * BARS_PER_DAY
    nrev = crossings(resid, mu * 0 - ast * s, ast * s)
    rev_per_tau = nrev * taub / resid.size
    # OU-implied reversal rate: kappa * Pi*(c) / (2a*-c) ... use cycle time formula
    from scipy.special import erfi
    G = lambda a: np.sqrt(np.pi / 2) * erfi(a / np.sqrt(2))
    cyc = np.sqrt(2 * np.pi) * (G(ast) - G(-ast)) / kappa    # bars per full cycle
    rev_impl = 2.0 * taub / cyc if cyc > 0 else np.nan
    # --- regime stability over 3 screening blocks ---
    nb = ns // 3
    betas, cs, egp = [], [], []
    for k in range(3):
        yb, xb = y[k * nb:(k + 1) * nb], x[k * nb:(k + 1) * nb]
        zb = xb - xb.mean()
        bb = float(zb @ (yb - yb.mean())) / float(zb @ zb)
        rb = yb - bb * xb
        rb = rb - rb.mean()
        kb, sb = ou_stats(rb, bw_hours=168)
        betas.append(bb)
        cs.append(2.0 * FEE * (1.0 + abs(bb)) / sb if sb > 0 else np.nan)
        try:
            egp.append(float(coint(yb, xb, trend="c", maxlag=24, autolag=None)[1]))
        except Exception:                                    # noqa: BLE001
            egp.append(np.nan)
    beta_spread = (max(betas) - min(betas)) / max(abs(beta), 1e-12)
    c_ratio = max(cs) / min(cs) if min(cs) > 0 else np.inf
    eg_blocks = int(np.sum(np.array(egp) <= 0.05))
    # --- traded-vs-modelled increment (the test-1 defect class) ---
    #  book: long 1 USDT of A, short beta USDT of B  =>  u = dA/A - beta*dB/B
    u = np.diff(np.exp(y)) / np.exp(y[:-1]) - beta * np.diff(np.exp(x)) / np.exp(x[:-1])
    dxres = np.diff(resid)
    corr_u = float(np.corrcoef(u, dxres)[0, 1])
    out.update(dict(
        A=symA, B=symB, eg_t=float(eg_t), eg_p=float(eg_p), beta=beta,
        s=float(s), kappa=float(kappa), hl_h=float(hl_h), chi=chi, sigB=sigB,
        drift_tn=float(drift_tn), adfB_p=adfB_p, ctil=float(ctil), c=float(c),
        a_star=float(ast), theta_max=float(kappa * tmaxb),
        b_lag1=float(b_lag1), t_lag1=float(t_lag1),
        b_lag0=float(b_lag0), t_lag0=float(t_lag0),
        rev_per_tau=float(rev_per_tau), rev_implied=float(rev_impl),
        rev_ratio=float(rev_per_tau / rev_impl) if rev_impl else np.nan,
        beta_spread=float(beta_spread), c_ratio=float(c_ratio),
        eg_blocks=eg_blocks, corr_u=corr_u,
        vol=float(min(va[:ns].sum(), vb[:ns].sum())), nbars=int(t.size),
    ))
    return out


def main():
    os.makedirs(OUTD, exist_ok=True)
    syms, data = load()
    print(f"{len(syms)} symbols loaded", flush=True)
    rows = []
    pairs = list(itertools.combinations(syms, 2))
    for i, (A, B) in enumerate(pairs):
        t, pa, pb, va, vb = align(data[A], data[B])
        if t.size < 40000:
            continue
        ns = int(t.size * SCREEN_FRAC)
        try:
            r = pair_row(A, B, t, pa, pb, va, vb, ns)
        except Exception as e:                               # noqa: BLE001
            print(f"  {A}/{B} error {e}", flush=True)
            continue
        if r:
            r["screen_bars"] = ns
            rows.append(r)
        if (i + 1) % 100 == 0:
            print(f"  {i+1}/{len(pairs)} pairs, {len(rows)} kept", flush=True)
    with open(os.path.join(OUTD, "screen_all_pairs.json"), "w") as f:
        json.dump(rows, f)
    keys = list(rows[0].keys())
    with open(os.path.join(OUTD, "screen_all_pairs.csv"), "w") as f:
        f.write(",".join(keys) + "\n")
        for r in rows:
            f.write(",".join(str(r[k]) for k in keys) + "\n")
    print(f"wrote {len(rows)} rows", flush=True)


if __name__ == "__main__":
    main()
