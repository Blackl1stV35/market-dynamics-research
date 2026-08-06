"""Universe-wide SCREENING scan (no PnL, screening subsample only).

The first pass fetched only the five highest-volume perps and found that at the
real retail cost (c_tilde ~= 30 bp) the plug-in Bertram band on BTC/ETH/XRP/SOL is
crossed ~0.2-0.6 times per 1000 h -- i.e. the ergodic rate the theorem describes
never runs, which is exactly the failure mode the first applied test's verification
flagged (§10.8 gate 2).  Volume-ranking selects the TIGHTEST basis, so it selects
against tradeability.

This script therefore computes the same screening statistics for EVERY
liquidity-qualified symbol, so that the panel can be chosen by pre-registered
gates rather than by volume alone.  Raw hourly data is held in memory and
discarded; only the derived screening summary is written.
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
from fetch_data import (API, END_MS, FAPI, START_MS, klines)         # noqa: E402
from engine import a_star, D                                        # noqa: E402

# fee side of the cost model is symbol-independent (Binance VIP-0)
FEE = 0.00100 + 0.00050            # spot taker + perp taker, one way


def G(a):
    return float(np.exp(a * a / 2.0) * D(a))


def scan(sym: str, tick_s: float, tick_p: float) -> dict:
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
    x, S, F = x[sc], S[sc], F[sc]
    if x.size < 5000:
        return {"symbol": sym, "n_screen": int(x.size), "skip": "too short"}
    s = float(x.std(ddof=1))
    med_s, med_p = float(np.median(S)), float(np.median(F))
    hs = 0.5 * tick_s / med_s + 0.5 * tick_p / med_p          # half-tick floor only
    ct = 2.0 * (FEE + hs)
    c = ct / s
    a = a_star(c)
    lo, hi = x.mean() - s * a, x.mean() + s * a
    sig = np.where(x >= hi, -1, np.where(x <= lo, 1, 0))
    nz = sig != 0
    pos = np.zeros(x.size, int)
    if nz.any():
        j = np.maximum.accumulate(np.where(nz, np.arange(x.size), 0))
        pos = np.where(np.cumsum(nz) > 0, sig[j], 0)
    rev = int(np.sum(np.abs(np.diff(pos)) == 2))
    ke = lib.kappa_eff(x, 168)
    z = x - x.mean()
    y1 = x[2:] - x[1:-1]
    b1, t1 = lib.ols_t(y1, np.column_stack([np.ones(y1.size), z[:-2]]))
    y0 = np.diff(x)
    b0, _ = lib.ols_t(y0, np.column_stack([np.ones(y0.size), z[:-1]]))
    ad = adfuller(x, regression="c", autolag="AIC")
    kh = lib.kappa_h(x)
    fin = [v for v in kh.values() if np.isfinite(v)]
    H = 168
    i = np.arange(0, x.size - H)
    traded = ((F[i + H] - S[i + H]) - (F[i] - S[i])) / S[i]
    wedge = float(np.std(traded - (x[i + H] - x[i])) / s)
    return {"symbol": sym, "n_screen": int(x.size), "s_bp": s * 1e4,
            "mean_bp": float(x.mean()) * 1e4,
            "skew": float(((x - x.mean())**3).mean() / s**3),
            "kurt": float(((x - x.mean())**4).mean() / s**4),
            "ctilde_bp": ct * 1e4, "c": c, "a_star": a,
            "adf_p": float(ad[1]), "kappa_eff_bw168": float(ke),
            "halflife_eff_h": float(np.log(2) / ke),
            "kappa_flatness": float(max(fin) / min(fin)),
            "beta_nolag": float(b0[1]), "beta_lag1": float(b1[1]),
            "t_lag1": float(t1[1]),
            "reversals": rev, "rev_per_1000h": 1000.0 * rev / x.size,
            "ou_implied_rev": float(ke * x.size / (np.sqrt(2 * np.pi) * G(a))),
            "wedge168_over_s": wedge}


def main():
    man = json.loads((lib.DATA / "manifest.json").read_text())
    cands = [r for r in man["ranking"] if r["spot_ok"]]
    import requests
    S_ = requests.Session()
    S_.headers.update({"User-Agent": "market-dynamics-research/0.1 (academic)"})
    fx = {s["symbol"]: s for s in
          S_.get(f"{FAPI}/fapi/v1/exchangeInfo", timeout=60).json()["symbols"]}
    sxr = S_.get(f"{API}/api/v3/exchangeInfo", timeout=60).json()["symbols"]
    sx = {s["symbol"]: s for s in sxr}
    out_path = lib.RES / "scan_universe.json"
    done = {r["symbol"]: r for r in json.loads(out_path.read_text())} \
        if out_path.exists() else {}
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
        out_path.write_text(json.dumps(list(done.values()), indent=1))
        print(f"[{i}/{len(cands)}] {sym:12s} " +
              (f"s={r.get('s_bp',float('nan')):7.2f}bp c={r.get('c',float('nan')):6.3f} "
               f"rev={r.get('reversals','-'):>4} "
               f"rev/1000h={r.get('rev_per_1000h',float('nan')):6.2f} "
               f"t_lag1={r.get('t_lag1',float('nan')):6.2f} "
               f"adf_p={r.get('adf_p',float('nan')):.1e}"
               if "error" not in r else f"ERROR {r['error'][:80]}"), flush=True)


if __name__ == "__main__":
    main()
