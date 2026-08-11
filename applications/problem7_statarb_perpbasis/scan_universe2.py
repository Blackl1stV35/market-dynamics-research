"""Universe scan, pass 2: the same screening statistics, plus band-crossing counts
at BOTH pre-registered cost tiers and on a grid of standardised half-widths.

Pass 1 (`scan_universe.py`) gated at the taker tier and admitted 3 of 57; when the
taker tier is charged with the in-sample Roll half-spreads that the frozen cost
model actually uses, only ONE symbol survives.  The pre-registration's frozen
two-branch rule (§6) then falls to tier T2 = maker + BNB, which is a flat
18.60 bp for every symbol (a resting limit order crosses no spread) -- so tier T2
needs no per-symbol spread measurement and can be gated for all 57 candidates.

The a-grid is stored so that any other cost tier can be gated later without
refetching, and no PnL is computed anywhere.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from statsmodels.tsa.stattools import adfuller

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "problem7_statarb"))
import lib                                                          # noqa: E402
from fetch_data import API, END_MS, FAPI, START_MS, klines           # noqa: E402
from engine import D, a_star                                         # noqa: E402

FEE_TAKER = 0.00150                    # spot 0.100 % + perp 0.050 %, one way
CT_MAKER = 2 * (0.00100 * 0.75 + 0.00020 * 0.90)      # 18.60 bp, flat, no spread
A_GRID = [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4, 2.6, 3.0]


def G(a):
    return float(np.exp(a * a / 2.0) * D(a))


def reversals(x, mu, s, a):
    lo, hi = mu - s * a, mu + s * a
    sig = np.where(x >= hi, -1, np.where(x <= lo, 1, 0))
    nz = sig != 0
    if not nz.any():
        return 0
    j = np.maximum.accumulate(np.where(nz, np.arange(x.size), 0))
    pos = np.where(np.cumsum(nz) > 0, sig[j], 0)
    return int(np.sum(np.abs(np.diff(pos)) == 2))


def scan(sym, tick_s, tick_p):
    pk = klines(FAPI, "/fapi/v1/klines", sym, "1h", START_MS, END_MS)
    sk = klines(API, "/api/v3/klines", sym, "1h", START_MS, END_MS, limit=1000)
    tp = np.array([k[0] for k in pk], float)
    ts_ = np.array([k[0] for k in sk], float)
    common, ip, is_ = np.intersect1d(tp, ts_, return_indices=True)
    F = np.array([float(pk[i][4]) for i in ip])
    S = np.array([float(sk[i][4]) for i in is_])
    x = np.log(F) - np.log(S)
    n = x.size
    sc, _ = lib.split(n)
    x, S, F, tt = x[sc], S[sc], F[sc], common[sc]
    if x.size < 5000:
        return {"symbol": sym, "n_screen": int(x.size), "skip": "too short"}
    s = float(x.std(ddof=1)); mu = float(x.mean())
    ke = lib.kappa_eff(x, 168)
    ct_sel = 2.0 * (FEE_TAKER + 0.5 * tick_s / np.median(S) + 0.5 * tick_p / np.median(F))
    z = x - mu
    b1, t1 = lib.ols_t(x[2:] - x[1:-1], np.column_stack([np.ones(n := x.size - 2), z[:-2]]))
    b0, _ = lib.ols_t(np.diff(x), np.column_stack([np.ones(x.size - 1), z[:-1]]))
    ad = adfuller(x, regression="c", autolag="AIC")
    kh = lib.kappa_h(x)
    fin = [v for v in kh.values() if np.isfinite(v)]
    u = (F[1:] - F[:-1]) / S[:-1] - (S[1:] - S[:-1]) / S[:-1]
    dx = np.diff(x)
    out = {"symbol": sym, "n_screen": int(x.size), "s_bp": s * 1e4, "mean_bp": mu * 1e4,
           "skew": float((z**3).mean() / s**3), "kurt": float((z**4).mean() / s**4),
           "adf_p": float(ad[1]), "kappa_eff_bw168": float(ke),
           "halflife_eff_h": float(np.log(2) / ke),
           "kappa_flatness": float(max(fin) / min(fin)),
           "beta_nolag": float(b0[1]), "beta_lag1": float(b1[1]), "t_lag1": float(t1[1]),
           "corr_u_dx": float(np.corrcoef(u, dx)[0, 1]),
           "wedge_drift_over_s": float((u.sum() - (x[-1] - x[0])) / s),
           "wedge_rms_per_bar_over_s": float(np.std(u - dx) / s),
           "a_grid": {}, "tiers": {}}
    for a in A_GRID:
        out["a_grid"][str(a)] = reversals(x, mu, s, a)
    for tag, ct in (("taker_sel", ct_sel), ("maker_bnb", CT_MAKER)):
        c = ct / s
        a = a_star(c)
        rev = reversals(x, mu, s, a)
        out["tiers"][tag] = dict(ctilde_bp=ct * 1e4, c=c, a_star=a, reversals=rev,
                                 rev_per_1000h=1000.0 * rev / x.size,
                                 ou_implied=float(ke * x.size /
                                                  (np.sqrt(2 * np.pi) * G(a))))
    return out


def main():
    man = json.loads((lib.DATA / "manifest.json").read_text())
    cands = [r for r in man["ranking"] if r["spot_ok"]]
    import requests
    S_ = requests.Session()
    S_.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
    fx = {q["symbol"]: q for q in
          S_.get(f"{FAPI}/fapi/v1/exchangeInfo", timeout=60).json()["symbols"]}
    sx = {q["symbol"]: q for q in
          S_.get(f"{API}/api/v3/exchangeInfo", timeout=60).json()["symbols"]}
    path = lib.RES / "scan_universe2.json"
    done = {r["symbol"]: r for r in json.loads(path.read_text())} if path.exists() else {}
    for i, cd in enumerate(cands, 1):
        sym = cd["symbol"]
        if sym in done:
            continue
        try:
            tks = next(float(f["tickSize"]) for f in sx[sym]["filters"]
                       if f["filterType"] == "PRICE_FILTER")
            tkp = next(float(f["tickSize"]) for f in fx[sym]["filters"]
                       if f["filterType"] == "PRICE_FILTER")
            r = scan(sym, tks, tkp)
            r["screen_quote_volume"] = cd["screen_quote_volume"]
        except Exception as e:                                       # noqa: BLE001
            r = {"symbol": sym, "error": str(e)[:200]}
        done[sym] = r
        path.write_text(json.dumps(list(done.values()), indent=1))
        mk = r.get("tiers", {}).get("maker_bnb", {})
        print(f"[{i}/{len(cands)}] {sym:12s} s={r.get('s_bp', float('nan')):7.2f}bp "
              f"maker c={mk.get('c', float('nan')):6.3f} "
              f"rev/1000h={mk.get('rev_per_1000h', float('nan')):6.2f} "
              f"t_lag1={r.get('t_lag1', float('nan')):6.2f} "
              f"kurt={r.get('kurt', float('nan')):8.1f}", flush=True)


if __name__ == "__main__":
    main()
