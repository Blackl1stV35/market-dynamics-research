"""Robustness of the single fact that decides this scoping test:

    the sign of A(l) at the SHORTEST horizons.

attempt1's fast layer (F1)-(F4) forces A(l) > 0 as l -> 0, in BOTH orderings.
Reason (attempt1 sec 4.2, Band HF): as w -> inf,
    theta_u -> 2b - 2b (w tau_m)^-2,   theta_T -> -2b + 2b c_b (w tau_G)^-b
    => theta(w) ~ 2b c_b (w tau_G)^-b - 2b (w tau_m)^-2 -> 0+   since b < 2.
So the high-frequency band is a MOMENTUM band no matter what tau_m, tau_G are,
and by attempt2 Theorem 6 (single crossing) the resulting first flip cannot be
masked.  If the data says A(l) < 0 at short l, the fast layer is refuted at
these scales regardless of any parameter fit.

Checks run here:
  (1) per-calendar-year sign of A(l) at l = 2, 5, 30, 300, 1000 min
  (2) same with the microstructure-immune min_lag = 2 estimator
  (3) the model's own A(l), built from the FITTED real primitives, to confirm
      it really is positive at small l (i.e. the contradiction is with the
      theory as calibrated to this data, not with a strawman)
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib

import numpy as np

import core
import measure_real as M

OUT = pathlib.Path(__file__).resolve().parent / "results"
PROBE = np.array([2, 5, 30, 300, 1000])


def main():
    real = json.load(open(OUT / "real_results.json"))
    res = {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        d = M.load(sym)
        r, t = d["r"], d["t"]
        yr = np.array([dt.datetime.fromtimestamp(x / 1000, dt.timezone.utc).year
                       for x in t])
        per = {}
        for y in sorted(set(yr.tolist())):
            m = yr == y
            if m.sum() < 200_000:
                continue
            rc = r[m] - r[m].mean()
            ac = core.acf_from_series(rc, 2 * int(PROBE[-1]) + 4)
            per[str(y)] = dict(
                n=int(m.sum()),
                A_minlag1=[float(x) for x in core.A_from_acf(ac, PROBE)],
                A_minlag2=[float(x) for x in core.A_from_acf(ac, PROBE, min_lag=2)])

        # model A(l) from the FITTED real primitives
        v = real[sym]
        fq, ft = v["fit_Sq_wmax1"], v["fit_T_wmax1"]
        wg = np.logspace(-7, np.log10(np.pi), 6000)
        Smod = np.abs(core.T_impact(wg, ft["G_inf"], ft["tau_G"], ft["beta"])) ** 2 * \
            core.S_flow_matern(wg, fq["c_u"], fq["gamma"], fq["tau_m"])
        acm = core.acf_from_spectrum(Smod, wg, 2 * int(PROBE[-1]) + 4)
        A_model = core.A_from_acf(acm, PROBE)
        # and with the ACF-route tau_m instead
        fa = v["fit_qacf_L10000"]
        Smod2 = np.abs(core.T_impact(wg, ft["G_inf"], ft["tau_G"], ft["beta"])) ** 2 * \
            core.S_flow_matern(wg, 1.0, fa["gamma"], fa["tau_m"])
        acm2 = core.acf_from_spectrum(Smod2, wg, 2 * int(PROBE[-1]) + 4)
        A_model2 = core.A_from_acf(acm2, PROBE)

        res[sym] = dict(
            probes=[int(x) for x in PROBE], per_year=per,
            model_A_spectral_taum=[float(x) for x in A_model],
            model_A_acf_taum=[float(x) for x in A_model2],
            model_sign_spectral=[int(np.sign(x)) for x in A_model],
            model_sign_acf=[int(np.sign(x)) for x in A_model2])

    (OUT / "robustness_results.json").write_text(json.dumps(res, indent=2))
    for s, v in res.items():
        print("=" * 72)
        print(s, "probes l =", v["probes"])
        print("  MODEL (fitted primitives) sign of A: spectral tau_m",
              v["model_sign_spectral"], " acf tau_m", v["model_sign_acf"])
        print("  DATA, per calendar year, sign of A(l):")
        for y, p in v["per_year"].items():
            print(f"    {y} n={p['n']:>7}  minlag1 "
                  f"{[int(np.sign(x)) for x in p['A_minlag1']]}   minlag2 "
                  f"{[int(np.sign(x)) for x in p['A_minlag2']]}")


if __name__ == "__main__":
    main()
