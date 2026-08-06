"""
Problem 6 applied scoping, part C -- the confound control.

Part B found that rough Heston at nu = 0.30 has a realised-variance low tail far heavier
than any real series.  But nu also sets the overall dispersion of RV, so that gap could be
nothing but "nu = 0.30 is too big for BTC".  The boundary claim only survives if the low
tail is too heavy *at matched dispersion*.

So: scan nu, and for each simulated model plot the SCALE-FREE shape pair

        x = q25   (dispersion: 25th pct of RV / within-chunk median)
        y = q01 / q25 and q05 / q25   (left-tail curvature at that dispersion)

and check whether the model curve passes through the real (x, y) points.  If it does, the
low-tail gap is a calibration artefact and there is no boundary test.  If the model curve
lies systematically below the data at matched q25, the excess left tail is structural.

Two boundary-free controls with the same treatment:
  * log-normal spot variance, iid, dispersion swept   -> no memory, no boundary
  * log-normal spot variance with an AR(1)-in-log memory, dispersion swept
    (mimics vol clustering without ever approaching zero)

Deterministic given the printed seeds.  Writes results/shape_scan.json.
"""
import json
import os
import numpy as np

from p6_rv_lowtail import (simulate_rough_heston, lowtail_stat, load_real,
                           MIN_PER_YEAR, CHUNK_MIN)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
W_MAIN = 60          # minutes; long enough that chi2 sampling noise is not the low tail
N = 20000
NPATH = 16


def shape(d):
    q01, q05, q25 = d["q01"], d["q05"], d["q25"]
    return {"q25": q01 and q25 or q25, "q05": q05, "q01": q01,
            "q01_over_q25": q01 / q25 if q25 > 0 else float("nan"),
            "q05_over_q25": q05 / q25 if q25 > 0 else float("nan")}


def lognormal_control(sd_log, n, npaths, dt, seed, phi=0.0):
    """Boundary-free spot variance: log V is Gaussian (iid or AR(1)), same level."""
    rng = np.random.default_rng(seed)
    if phi == 0.0:
        g = rng.normal(size=(n, npaths))
    else:
        g = np.empty((n, npaths))
        g[0] = rng.normal(size=npaths)
        e = rng.normal(size=(n, npaths)) * np.sqrt(1 - phi ** 2)
        for i in range(1, n):
            g[i] = phi * g[i - 1] + e[i]
    V = 0.04 * np.exp(sd_log * g - 0.5 * sd_log ** 2)
    r = np.sqrt(V * dt) * rng.normal(size=(n, npaths))
    return r.T.reshape(-1)


def main():
    os.makedirs(OUT, exist_ok=True)
    dt = 1.0 / MIN_PER_YEAR
    res = {"window_minutes": W_MAIN, "n": N, "n_paths": NPATH, "chunk_minutes": CHUNK_MIN}

    rows = []

    print("=" * 104)
    print(f"C. Scale-free shape of the realised-variance low tail at {W_MAIN}-min windows")
    print("   (does the model's excess left tail survive matching the dispersion q25?)")
    print("=" * 104)
    print(f"{'series':<38}{'q25':>9}{'q05':>9}{'q01':>9}{'q05/q25':>10}{'q01/q25':>10}{'<=0.1':>9}")
    print("-" * 104)

    # ---- rough Heston, nu scan, two roughness levels
    res["rough_heston"] = {}
    for H in (0.10, 0.05):
        for nu in (0.10, 0.15, 0.20, 0.25, 0.30, 0.40):
            seed = int(20260806 + 1000 * H * 100 + 10 * nu * 100)
            V = simulate_rough_heston(H, nu, 0.040, 0.30, 0.040, N, dt, NPATH, seed)
            rng = np.random.default_rng(seed + 7)
            r = (np.sqrt(np.maximum(V[:-1], 0.0) * dt) * rng.normal(size=(N, NPATH))).T.reshape(-1)
            st = lowtail_stat(r)[str(W_MAIN)]
            lab = f"rHeston H={H:.2f} nu={nu:.2f}"
            sh = shape(st)
            sh["frac_le_0.1"] = st["frac_le_0.1"]
            sh["frac_V_eq_0"] = float(np.mean(V == 0.0))
            res["rough_heston"][lab] = sh
            rows.append((lab, sh))
            print(f"{lab:<38}{st['q25']:>9.3f}{st['q05']:>9.3f}{st['q01']:>9.3f}"
                  f"{sh['q05_over_q25']:>10.3f}{sh['q01_over_q25']:>10.3f}{st['frac_le_0.1']:>9.3f}"
                  f"    [V==0 {sh['frac_V_eq_0']:.3f}]")

    # ---- boundary-free controls, dispersion swept
    print("-" * 104)
    res["controls"] = {}
    for phi, tag in ((0.0, "iid"), (0.995, "AR1(.995)")):
        for sd in (0.5, 1.0, 1.5, 2.0, 3.0):
            r = lognormal_control(sd, N, NPATH, dt, seed=555 + int(100 * sd) + int(phi * 10), phi=phi)
            st = lowtail_stat(r)[str(W_MAIN)]
            lab = f"logN control {tag} sd(logV)={sd}"
            sh = shape(st)
            sh["frac_le_0.1"] = st["frac_le_0.1"]
            res["controls"][lab] = sh
            rows.append((lab, sh))
            print(f"{lab:<38}{st['q25']:>9.3f}{st['q05']:>9.3f}{st['q01']:>9.3f}"
                  f"{sh['q05_over_q25']:>10.3f}{sh['q01_over_q25']:>10.3f}{st['frac_le_0.1']:>9.3f}")

    # ---- real series
    print("-" * 104)
    res["real"] = {}
    for sym in ("BTCUSDT", "ETHUSDT", "XMRUSDT", "NEARUSDT", "LINKUSDT", "ARBUSDT", "1000PEPEUSDT"):
        try:
            st = lowtail_stat(load_real(sym))[str(W_MAIN)]
        except Exception as exc:                                     # pragma: no cover
            print(f"  ! {sym}: {exc}")
            continue
        sh = shape(st)
        sh["frac_le_0.1"] = st["frac_le_0.1"]
        res["real"][sym] = sh
        rows.append((f"REAL {sym}", sh))
        print(f"{'REAL '+sym:<38}{st['q25']:>9.3f}{st['q05']:>9.3f}{st['q01']:>9.3f}"
              f"{sh['q05_over_q25']:>10.3f}{sh['q01_over_q25']:>10.3f}{st['frac_le_0.1']:>9.3f}")

    # ---- the decisive read: interpolate each model family to the real q25 values
    print()
    print("=" * 104)
    print("C2. Model left-tail curvature INTERPOLATED to each real series' own dispersion q25")
    print("=" * 104)
    fams = {"rHeston H=0.10": [(v["q25"], v["q01_over_q25"], v["q05_over_q25"])
                               for k, v in res["rough_heston"].items() if "H=0.10" in k],
            "rHeston H=0.05": [(v["q25"], v["q01_over_q25"], v["q05_over_q25"])
                               for k, v in res["rough_heston"].items() if "H=0.05" in k],
            "logN iid": [(v["q25"], v["q01_over_q25"], v["q05_over_q25"])
                         for k, v in res["controls"].items() if "iid" in k],
            "logN AR1": [(v["q25"], v["q01_over_q25"], v["q05_over_q25"])
                         for k, v in res["controls"].items() if "AR1" in k]}
    for k in fams:
        fams[k] = sorted(fams[k])
    interp = {}
    for j, (stat, idx) in enumerate((("q05/q25", 2), ("q01/q25", 1))):
        print(f"\n  statistic = {stat}  (lower = heavier realised-variance left tail)")
        hdr = f"  {'real series':<20}{'its q25':>10}{'data':>10}" + "".join(f"{f:>18}" for f in fams)
        print(hdr)
        print("  " + "-" * (len(hdr) - 2))
        for sym, v in res["real"].items():
            dv = v["q05_over_q25"] if idx == 2 else v["q01_over_q25"]
            cells = []
            d = interp.setdefault(sym, {"q25": v["q25"]})
            d[stat] = {"data": dv}
            for fname, pts in fams.items():
                xs = np.array([p[0] for p in pts]);  ys = np.array([p[idx] for p in pts])
                if v["q25"] < xs.min() or v["q25"] > xs.max():
                    cells.append(f"{'(out of range)':>18}")
                    d[stat][fname] = None
                else:
                    y = float(np.interp(v["q25"], xs, ys))
                    d[stat][fname] = y
                    cells.append(f"{y:>13.3f}({dv/y:>3.1f}x)")
            print(f"  {sym:<20}{v['q25']:>10.3f}{dv:>10.3f}" + "".join(cells))
    res["interpolated_at_real_q25"] = interp
    print()
    print("  (Nx) = data / model:  1.0 means the model reproduces the real left-tail shape once")
    print("  its dispersion is matched.  A boundary atom should show up as a LARGE ratio for")
    print("  rough Heston and ~1 for the boundary-free controls.")

    # Monte-Carlo error on the model quantiles: how big is the ratio's own noise floor?
    print()
    print("  Monte-Carlo noise floor on the model quantiles (bootstrap, rHeston H=0.10 nu=0.25):")
    seed = int(20260806 + 1000 * 0.10 * 100 + 10 * 0.25 * 100)
    Vb = simulate_rough_heston(0.10, 0.25, 0.040, 0.30, 0.040, N, dt, NPATH, seed)
    rngb = np.random.default_rng(seed + 7)
    rb = (np.sqrt(np.maximum(Vb[:-1], 0.0) * dt) * rngb.normal(size=(N, NPATH))).T.reshape(-1)
    boot = {"q05_over_q25": [], "q01_over_q25": []}
    rs = np.random.default_rng(99)
    npaths_r = rb.reshape(NPATH, -1)
    for _ in range(200):
        pick = rs.integers(0, NPATH, NPATH)
        st = lowtail_stat(npaths_r[pick].reshape(-1))[str(W_MAIN)]
        boot["q05_over_q25"].append(st["q05"] / st["q25"])
        boot["q01_over_q25"].append(st["q01"] / st["q25"])
    res["mc_noise_floor"] = {}
    for k, v in boot.items():
        lo, hi = np.quantile(v, [0.05, 0.95])
        res["mc_noise_floor"][k] = {"p05": float(lo), "p95": float(hi), "mean": float(np.mean(v))}
        print(f"    {k:<14} mean {np.mean(v):.3f}   90% path-bootstrap band [{lo:.3f}, {hi:.3f}]"
              f"   (band width = {hi/lo:.2f}x)")

    with open(os.path.join(OUT, "shape_scan.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"\nwrote {os.path.join(OUT, 'shape_scan.json')}")


if __name__ == "__main__":
    main()
