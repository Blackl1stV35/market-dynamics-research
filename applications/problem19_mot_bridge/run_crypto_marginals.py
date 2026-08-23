"""
S2/S3: fit the four chosen BTC (and ETH) maturities, verify the extracted
densities, and run the peacock / convex-order check across consecutive pairs --
both on the RAW QUOTES and on the SVI-smoothed densities, exactly as round 1 did.
"""
import json
import os
from datetime import date

import numpy as np

from p19b_marginals import (KGRID, build_common_grid, exact_mean_fix,
                            project_barycentric)
from p19b_svi import svi_density_k
from p19e_deribit import RES, build_pairs, dump_log, load_chain, log, spot_index
from p19e_slices import build_slice, fit_slice

# Chosen to mirror round 1's SPX horizons (27/55/118/209 dte) as closely as the
# Deribit calendar allows.
SEL = {"btc": [date(2026, 9, 25), date(2026, 10, 30),
               date(2026, 12, 25), date(2027, 3, 26)],
       "eth": [date(2026, 9, 25), date(2026, 10, 30),
               date(2026, 12, 25), date(2027, 3, 26)]}

out = {}
np.set_printoptions(suppress=True)

for ccy in ("btc", "eth"):
    rows, asof, stamp = load_chain(ccy)
    S = spot_index(ccy)
    today = asof.date()
    log(f"===================== {ccy.upper()} =====================")
    slices = []
    for e in SEL[ccy]:
        sl = fit_slice(build_slice(rows, e, S, today))
        slices.append(sl)
        s = sl["svi"]
        log(f"  {sl['expiry']}  dte={sl['dte']:4d} T={sl['T']:.4f} F={sl['F']:,.1f} "
            f"D={sl['D']:.5f}  nq={s['n_quotes']:3d}  k in [{s['k_lo']:+.3f},{s['k_hi']:+.3f}]")
        log(f"      SVI theta = {[round(t,6) for t in s['theta']]}")
        log(f"      ATM iv = {100*s['atm_iv']:.2f}%   price RMSE ${s['price_rmse']:,.1f} "
            f"= {s['price_rmse_in_halfspreads']:.2f} half-spreads;  "
            f"{100*s['frac_model_inside_spread']:.1f}% inside quoted spread;  "
            f"iv RMSE {1e4*s['iv_rmse']:.0f} bp")
        log(f"      Durrleman min g = {s['durrleman_min']:.3e} at k={s['durrleman_min_k']:+.3f} "
            f"-> butterfly-free {s['butterfly_free']}")

    # ---------------- density verification (round 1 M1) --------------------
    log("")
    log("  M1  density verification on the continuum SVI density")
    log(f"      {'expiry':>11} {'int p':>10} {'min p':>12} {'E[x]-1':>12} {'sd':>8} "
        f"{'E|ln x|':>9} {'E[ln x]':>10}")
    for sl in slices:
        th = sl["svi"]["theta"]
        pk = svi_density_k(KGRID, th)
        Z = np.trapezoid(pk, KGRID)
        x = np.exp(KGRID)
        m1 = np.trapezoid(x * pk, KGRID) / Z
        sd = np.sqrt(np.trapezoid((x - m1) ** 2 * pk, KGRID) / Z)
        mlog = np.trapezoid(KGRID * pk, KGRID) / Z
        amlog = np.trapezoid(np.abs(KGRID) * pk, KGRID) / Z
        sl["cont"] = dict(Z=float(Z), minp=float(pk.min()), mean=float(m1),
                          sd=float(sd), mean_log=float(mlog))
        log(f"      {sl['expiry']:>11} {Z:10.6f} {pk.min():12.3e} {m1-1:+12.3e} "
            f"{sd:8.4f} {amlog:9.4f} {mlog:+10.5f}")

    # ---------------- peacock on raw quotes (round 1 section 4.1) ----------
    log("")
    log("  P1  convex order on the RAW QUOTES, consecutive maturity pairs")
    log("      test: normalised put price  D^-1 P(K)/F  at kappa = K/F must be")
    log("      non-decreasing in T, at mid AND at executable bid/ask.")
    peac_raw = []
    for a, b in zip(slices[:-1], slices[1:]):
        ka = np.array([q["k"] for q in a["quotes"]])
        kb = np.array([q["k"] for q in b["quotes"]])
        lo, hi = max(ka.min(), kb.min()), min(ka.max(), kb.max())

        def norm_put(sl, kap, which):
            """normalised put price at moneyness kappa=K/F, from quotes only
            (calls converted by parity), linearly interpolated in k."""
            ks, ps, pl, pu = [], [], [], []
            for q in sl["quotes"]:
                if q["cp"] == "P":
                    p, blo, bhi = q["mid"], q["bid"], q["ask"]
                else:  # parity: P = C - D(F-K)
                    off = sl["D"] * (sl["F"] - q["K"])
                    p, blo, bhi = q["mid"] - off, q["bid"] - off, q["ask"] - off
                ks.append(q["k"])
                ps.append(p / (sl["D"] * sl["F"]))
                pl.append(blo / (sl["D"] * sl["F"]))
                pu.append(bhi / (sl["D"] * sl["F"]))
            ks = np.array(ks)
            v = dict(mid=np.array(ps), lo=np.array(pl), hi=np.array(pu))[which]
            o = np.argsort(ks)
            return np.interp(np.log(kap), ks[o], v[o])

        kaps = np.exp(np.linspace(lo, hi, 400))
        res = {}
        for which_a, which_b, tag in (("mid", "mid", "mid"), ("hi", "lo", "exec")):
            # "exec": the most adverse executable pair -- buy the near (ask),
            # sell the far (bid); a violation here is a tradable calendar arb.
            va = norm_put(a, kaps, which_a)
            vb = norm_put(b, kaps, which_b)
            d = vb - va
            res[tag] = dict(n=len(kaps), n_viol=int((d < -1e-12).sum()),
                            worst=float(d.min()))
        log(f"      {a['expiry']} -> {b['expiry']}   kappa in [{np.exp(lo):.3f},{np.exp(hi):.3f}]"
            f"   mid: {res['mid']['n_viol']}/{res['mid']['n']} viol (worst {res['mid']['worst']:+.3e})"
            f"   exec: {res['exec']['n_viol']}/{res['exec']['n']} (worst {res['exec']['worst']:+.3e})")
        peac_raw.append(dict(a=a["expiry"], b=b["expiry"], **res))

    # ---------------- peacock on smoothed densities (round 1 4.2) ----------
    log("")
    log("  P2  convex order on the SVI-smoothed continuum densities")
    peac_smooth = []
    kaps = np.exp(np.linspace(-1.5, 1.5, 601))
    def put_cont(th, kaps):
        pk = svi_density_k(KGRID, th)
        Z = np.trapezoid(pk, KGRID)
        x = np.exp(KGRID)
        return np.array([np.trapezoid(np.maximum(kp - x, 0.0) * pk, KGRID) / Z
                         for kp in kaps])
    puts = [put_cont(sl["svi"]["theta"], kaps) for sl in slices]
    for i, (a, b) in enumerate(zip(slices[:-1], slices[1:])):
        d = puts[i + 1] - puts[i]
        nv = int((d < -1e-12).sum())
        wk = float(kaps[int(np.argmin(d))])
        log(f"      {a['expiry']} -> {b['expiry']}:  {nv}/{len(kaps)} violations, "
            f"worst {d.min():+.3e} at kappa={wk:.3f}")
        peac_smooth.append(dict(a=a["expiry"], b=b["expiry"], n=len(kaps),
                                n_viol=nv, worst=float(d.min()), worst_kappa=wk))

    out[ccy] = dict(spot=S, asof=str(today),
                    slices=[{k: v for k, v in sl.items() if k != "quotes"}
                            for sl in slices],
                    peacock_raw=peac_raw, peacock_smooth=peac_smooth)
    log("")

with open(os.path.join(RES, "crypto_marginals.json"), "w") as f:
    json.dump(out, f, indent=1, default=float)
dump_log("crypto_marginals_log.txt")
