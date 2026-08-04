"""Follow-up to measure_real.py: is the measured short-horizon REVERSAL genuine,
or is it the microstructure pedestal that attempt1's (P1) wrongly claims is
harmless?

WHY THIS IS NOT POST-HOC FISHING.  measure_real.py's header declared, before
any real data was touched, that the non-flow return component being non-white
is a known misspecification of (F4) and would be reported as a diagnostic.
This script is that diagnostic, and it is a test that can only make the theory
look BETTER, never worse: it removes a term whose sign is negative and whose
removal can only push A(l) upward, i.e. toward the momentum the theory
predicts at short horizons.  If the short-horizon sign is STILL negative after
the correction, the refutation is airtight.

The exact statement (see core.A_from_acf docstring):
    p_obs = p_true + eps,  eps i.i.d.  =>  r_obs = r_true + (eps_t - eps_{t-1})
    => C_obs(1) = C_true(1) - sigma_eps^2,  C_obs(h) = C_true(h) for h >= 2
    => A_obs(l) = A_true(l) - sigma_eps^2   for EVERY l >= 1
because lag 1 enters A(l) with weight l - |1 - l| = 1 independent of l.
So i.i.d. price noise is a constant negative pedestal under A(l), not a
short-horizon-only effect, and A restricted to lags >= 2 is exactly immune.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

import core
import measure_real as M

OUT = pathlib.Path(__file__).resolve().parent / "results"
LAGS = M.LAGS
NBOOT = 2000
RNG = np.random.default_rng(7)


def flips(lags, vals):
    ok = np.isfinite(vals)
    return [list(x) for x in core.all_sign_changes(lags[ok], vals[ok])]


def run(sym: str) -> dict:
    d = M.load(sym)
    r, n = d["r"], d["n"]
    maxlag = 2 * int(LAGS[-1]) + 2
    acf = core.acf_from_series(r, maxlag)
    out = {"symbol": sym, "C0": float(acf[0]),
           "rho_r": {str(h): float(acf[h] / acf[0]) for h in range(1, 11)}}

    p = np.concatenate([[0.0], np.cumsum(r)])
    V = np.array([float(np.mean((p[int(l):] - p[:p.size - int(l)]) ** 2))
                  for l in LAGS])

    for mlag in (1, 2, 3, 6):
        A = core.A_from_acf(acf, LAGS, min_lag=mlag)
        out[f"minlag{mlag}"] = dict(
            flips=flips(LAGS, A),
            rho={str(int(l)): float(a / v)
                 for l, a, v in zip(LAGS, A, V) if np.isfinite(a)},
            A_at_small_l={str(int(l)): float(a) for l, a in zip(LAGS, A)
                          if l <= 60 and np.isfinite(a)},
            sign_at_l={str(int(l)): int(np.sign(a))
                       for l, a in zip(LAGS, A)
                       if np.isfinite(a) and l in (1, 2, 5, 10, 30, 100,
                                                   300, 1000, 3000, 10000)})

    # implied i.i.d.-price-noise scale, if ALL of C(1) were noise
    out["sigma_eps_over_sigma_r"] = float(np.sqrt(max(-acf[1], 0.0) / acf[0]))

    # ---- chunk bootstrap of the min_lag=2 variant --------------------------
    for nch in (32, 8):
        L = LAGS[(LAGS <= (n // nch) // 20) & (LAGS >= 2)]  # A|min_lag=2 undefined at l=1
        ml = 2 * int(L[-1]) + 2
        rows = []
        m = n // nch
        for c in range(nch):
            rc = r[c * m:(c + 1) * m]
            rc = rc - rc.mean()
            rows.append(core.A_from_acf(core.acf_from_series(rc, ml), L,
                                        min_lag=2))
        rows = np.array(rows)
        Am = np.nanmean(rows, axis=0)
        Ase = np.nanstd(rows, axis=0, ddof=1) / np.sqrt(nch)
        hit_mr, hit_rm, nfl = [], [], []
        for _ in range(NBOOT):
            idx = RNG.integers(0, nch, nch)
            Ab = np.nanmean(rows[idx], axis=0)
            fl = core.all_sign_changes(L, Ab)
            nfl.append(len(fl))
            a = [f[0] for f in fl if (f[1], f[2]) == (1, -1)]
            b = [f[0] for f in fl if (f[1], f[2]) == (-1, 1)]
            if a:
                hit_mr.append(a[0])
            if b:
                hit_rm.append(b[0])
        out[f"boot{nch}"] = dict(
            max_lag=int(L[-1]), chunk_minutes=int(m),
            flips_mean=flips(L, Am),
            mean_nflips=float(np.mean(nfl)),
            # is the SHORTEST-horizon sign positive (theory) or negative?
            sign_at_shortest=int(np.sign(Am[0])),
            frac_chunks_positive_at_shortest=float(np.mean(rows[:, 0] > 0)),
            t_at_shortest=float(Am[0] / Ase[0]),
            t_stats={str(int(l)): float(mm / ss) if ss > 0 else None
                     for l, mm, ss in zip(L, Am, Ase)},
            first_mom_to_rev=dict(
                frac=len(hit_mr) / NBOOT,
                median=float(np.median(hit_mr)) if hit_mr else None,
                ci68=[float(np.quantile(hit_mr, .16)),
                      float(np.quantile(hit_mr, .84))] if len(hit_mr) > 20 else None),
            first_rev_to_mom=dict(
                frac=len(hit_rm) / NBOOT,
                median=float(np.median(hit_rm)) if hit_rm else None,
                ci68=[float(np.quantile(hit_rm, .16)),
                      float(np.quantile(hit_rm, .84))] if len(hit_rm) > 20 else None))
    return out


def main():
    res = {s: run(s) for s in ("BTCUSDT", "ETHUSDT")}
    (OUT / "noise_robust_results.json").write_text(json.dumps(res, indent=2))
    for s, v in res.items():
        print("=" * 70)
        print(s, "rho_r(1..6)", [round(v["rho_r"][str(h)], 5) for h in range(1, 7)])
        print("  sigma_eps/sigma_r if all of C(1) were noise:",
              round(v["sigma_eps_over_sigma_r"], 4))
        for m in (1, 2, 3, 6):
            k = v[f"minlag{m}"]
            print(f"  min_lag={m}: signs {k['sign_at_l']}")
            print(f"            flips {[[round(a,1),b,c] for a,b,c in k['flips']]}")
        for nch in (32, 8):
            b = v[f"boot{nch}"]
            print(f"  boot{nch} (maxlag {b['max_lag']}): sign@shortest="
                  f"{b['sign_at_shortest']} t={b['t_at_shortest']:.2f} "
                  f"frac_chunks_pos={b['frac_chunks_positive_at_shortest']:.2f} "
                  f"mean_nflips={b['mean_nflips']:.1f}")
            print(f"        flips_mean {[[round(a,1),c,e] for a,c,e in b['flips_mean']]}")
            print("        first mom->rev", b["first_mom_to_rev"],
                  "\n        first rev->mom", b["first_rev_to_mom"])


if __name__ == "__main__":
    main()
