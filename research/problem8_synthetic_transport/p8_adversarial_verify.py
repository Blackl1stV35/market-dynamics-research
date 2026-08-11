"""Adversarial verification of the dev-scale gate run (results/gate_dev.json).

Written independently of `p8_gate_run.py` and of `p8_fidelity_acf_check.py`: every
derived quantity is recomputed from the committed JSON (or from the raw kline
archive) rather than taken from either the gate script or the §D write-up.

Four blocks, matching §E of notes/problem8_synthetic_market_transport/gate_stage_results.md:

  E.1  arithmetic re-derivation of V2c, n_eff, the power table and the P1 t-stat
  E.2  design §7.4(b) ACTUALLY IMPLEMENTED -- the realised |r| ACF measured with
       the simulator's own windowed estimator, with a bootstrap CI, versus the
       simulated ACF.  This is the criterion the gate computes numbers for but
       never tests.
  E.3  the implied barycentric slope `a` = sd(mu_hat)/sd(nu) in the return
       coordinate, and the real-data benchmark for what `a` should be
  E.4  the consequence for V2c: what lambda_att would be at a calibrated `a`

Read-only.  Run:  python p8_adversarial_verify.py
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

import p8_data as D

HERE = pathlib.Path(__file__).resolve().parent
GATE = HERE / "results" / "gate_dev.json"
K = D.K_TRAIL
H = D.H

# the archive is gitignored (103 MB); look in this checkout first, then in any
# sibling checkout of the same repo, so the script runs from a worktree too.
_CANDS = [D.DATA] + [p / "data" / "problem8"
                     for p in HERE.parents[2].parent.iterdir()
                     if p.is_dir() and (p / "data" / "problem8").is_dir()]


def _bars(hi):
    for c in _CANDS:
        f = c / "BTCUSDT_perp_1m.npz"
        if f.exists():
            z = np.load(f)
            return z["close"][:hi].astype(np.float64)
    raise SystemExit(f"BTCUSDT_perp_1m.npz not found in any of {[str(c) for c in _CANDS]}\n"
                     "regenerate with p8_fetch_data.py")


def acf_full(x, lags=10):
    x = np.asarray(x, float) - np.asarray(x, float).mean()
    v = (x * x).mean()
    return np.array([(x[l:] * x[:-l]).mean() / v for l in range(1, lags + 1)])


def acf_win_per(w, lags=10):
    """Per-window ACF (n_windows, lags), demeaned INSIDE each window -- exactly
    what cmd_dev's `acf(absim[k], 10)` applies to each 60-step simulated path."""
    m = w - w.mean(1, keepdims=True)
    v = np.maximum((m * m).mean(1), 1e-300)
    return np.stack([(m[:, l:] * m[:, :-l]).mean(1) / v for l in range(1, lags + 1)], 1)


def main():
    J = json.loads(GATE.read_text())
    np.set_printoptions(precision=4, suppress=True, linewidth=200)
    from scipy.stats import norm
    zc, zp = norm.ppf(1 - 0.0125 / 2), norm.ppf(0.80)

    print("=" * 78, "\nE.1  ARITHMETIC RE-DERIVATION\n", "=" * 78)
    for nm in ("s_dir", "s_mag"):
        v = J[f"v2c_real_{nm}"]
        ss, sn, so = v["sigma_signal"], v["sigma_noise_MC"], v["sigma_signal_orthogonal_to_x_t"]
        lam, lo = ss / math.hypot(ss, sn), so / math.hypot(so, sn)
        print(f"[{nm}] lambda={lam:.9f} (rep {v['lambda_att']:.9f})  "
              f"0.025*lambda={0.025*lam:.7f} vs 0.0217 -> "
              f"{'PASS' if 0.025*lam >= 0.0217 else 'FAIL'}")
        print(f"       lambda_orth={lo:.9f} (rep {v['lambda_att_orthogonal']:.9f})  "
              f"0.025*lambda_orth={0.025*lo:.7f} -> "
              f"{'PASS' if 0.025*lo >= 0.0217 else 'FAIL'}"
              f"  ({100*(0.025*lo-0.0217)/0.0217:+.3f} %)")
        print(f"       NOTE corr_two_draws {v['corr_two_draws']:.7f} vs lambda^2 {lam**2:.7f}: "
              "an ALGEBRAIC IDENTITY of the estimator, not an independent check")
    a = np.array(J["neff"]["DIR"]["acf"])
    i10 = 1 + 2 * sum((1 - k / 11) * a[k - 1] for k in range(1, 11))
    i2 = 1 + 2 * sum((1 - k / 3) * a[k - 1] for k in range(1, 3))
    print(f"\nDIR Bartlett(10) inflation {i10:.9f} (rep {J['neff']['DIR']['inflation']:.9f}); "
          f"lag-2 {i2:.9f}")
    print(f"pooled n_eff {39420/i10:.1f} vs trigger(iii) 12,390 -> "
          f"{'PASS' if 39420/i10 >= 12390 else 'FIRE'} (clears by {(39420/i10)/12390:.2f}x)")
    print(f"detectable rho: design n_eff 23,652 -> {(zc+zp)/math.sqrt(23652):.6f} (design says 0.0217); "
          f"measured {39420/i10:.0f} -> {(zc+zp)/math.sqrt(39420/i10):.6f}")
    t = J["dev_p1_diagnostic"]["DIR:S_vs_D"]["t"]
    print(f"dev P1 DIR t = {t:.4f} (NW lag 2); rescaled to the file's own lag-10 dependence "
          f"t = {t*math.sqrt(i2/i10):.4f}  -> |t| {'<' if abs(t*math.sqrt(i2/i10)) < 1.96 else '>='} 1.96")
    print(f"  design alpha = 0.0125 (Holm) requires |t| >= {zc:.4f}; neither value reaches it")

    print("\n" + "=" * 78, "\nE.2  DESIGN 7.4(b), IMPLEMENTED\n", "=" * 78)
    c = _bars(D.DEV_BLOCKS * H)
    ar = np.abs(np.diff(np.log(c)))
    nb = ar.size // H
    blk = ar[: nb * H].reshape(nb, H)
    sim = np.array(J["fidelity"]["acf_absret_sim"])
    rep = np.array(J["fidelity"]["acf_absret_real"])
    full = acf_full(ar)
    print(f"real, FULL-SERIES estimator   : {full}")
    print(f"   gate_dev's acf_absret_real : {rep}   reproduces: {np.allclose(full, rep, atol=2e-4)}")
    per = acf_win_per(blk)
    win = per.mean(0)
    rng = np.random.default_rng(0)
    floor = acf_win_per(np.abs(rng.standard_normal((40000, H)))).mean(0)
    print(f"real, WINDOWED estimator      : {win}")
    print(f"iid |N(0,1)| windowed floor   : {floor}")
    print(f"SIMULATED (gate_dev)          : {sim}")
    print(f"excess over floor -- sim      : {sim - floor}")
    print(f"excess over floor -- real     : {win - floor}")
    print(f"lag-1 excess ratio sim/real   : {(sim[0]-floor[0])/(win[0]-floor[0]):.3f}  "
          "(the generator has MORE lag-1 clustering than the market, not less)")
    B, n = 400, per.shape[0]
    boot = np.stack([per[rng.integers(0, n, n)].mean(0) for _ in range(B)])
    lo_, hi_ = np.quantile(boot, 0.025, 0), np.quantile(boot, 0.975, 0)
    ins = (sim >= lo_) & (sim <= hi_)
    print(f"\nrealised bootstrap CI (n_windows={n}, B={B}):\n  lo {lo_}\n  hi {hi_}")
    print(f"  sim inside: {ins}  -> criterion (b) {'PASS' if ins.all() else 'FAIL'} "
          f"({int(ins.sum())}/10 lags)")
    sd_w = per.std(0)
    print(f"  z of sim vs real at the SIM's own window count (~4054): "
          f"{(sim-win)/(sd_w/math.sqrt(4054))}")
    print("  -> the failure is not a tight-CI artefact: it is 4-26 sd at the smaller n")

    print("\n" + "=" * 78, "\nE.3  IMPLIED GENERATOR DISPERSION\n", "=" * 78)
    st = J["dev_signal_stats"]
    sdz = math.sqrt((K - 1) / K)
    for nm, s in (("s_dir  (entropic, m=3)", st["s_dir_a"]["sd"]),
                  ("s_static (exact 1-D monotone rearrangement)", st["s_static"]["sd"])):
        print(f"{nm}: sd={s:.4f} -> |a-1|={s/sdz:.4f} -> a = sd(mu_hat)/sd(nu) = {1-s/sdz:.4f}")
    lr = np.diff(np.log(c))
    M = lr[: (lr.size // H) * H].reshape(-1, H)
    r, rv = M.sum(1), np.sqrt((M ** 2).sum(1))
    cs, cs2 = np.cumsum(np.r_[0.0, r]), np.cumsum(np.r_[0.0, r * r])
    b = np.arange(K, r.size - 1)
    mu = (cs[b + 1] - cs[b + 1 - K]) / K
    sdnu = np.sqrt(np.maximum((cs2[b + 1] - cs2[b + 1 - K]) / K - mu * mu, 1e-300))
    a_cal = float(np.median(rv[b] / sdnu))
    print(f"\nreal benchmark: median( block realised vol / trailing {K}-block sd ) = {a_cal:.4f}")
    print(f"  (this is what a CALIBRATED conditional law's `a` has to be)")
    print(f"  standardised next-block return sd = {((r[b+1]-mu)/sdnu).std():.4f}, "
          f"robust IQR/1.349 = {np.subtract(*np.percentile((r[b+1]-mu)/sdnu,[75,25]))/1.349:.4f}")
    a_obs = 1 - st["s_dir_a"]["sd"] / sdz
    print(f"=> observed a = {a_obs:.3f} against a calibrated {a_cal:.3f}: the generator's "
          f"conditional law is ~{a_cal/a_obs:.1f}x too NARROW")
    print(f"   even at a = {a_cal:.3f} the signal is still "
          f"{100*(abs(a_cal-1)*sdz)**2/((abs(a_cal-1)*sdz)**2+st['s_minus']['sd']**2):.0f} % "
          "collinear with x_t -- the collinearity is STRUCTURAL to design 4.1, not only a "
          "generator defect")

    print("\n" + "=" * 78, "\nE.4  WHAT V2c LOOKS LIKE ONCE THE GENERATOR IS CALIBRATED\n", "=" * 78)
    sn = J["v2c_real_s_dir"]["sigma_noise_MC"]
    ss_cal = abs(a_cal - 1) * sdz                       # signal shrinks as a -> 1
    sn_cal = sn * a_cal / a_obs                         # MC noise scales with sd(mu_hat)
    lam_cal = ss_cal / math.hypot(ss_cal, sn_cal)
    print(f"projected at a={a_cal:.3f}: sigma_signal {ss_cal:.4f}, sigma_noise(N=256) {sn_cal:.4f}"
          f" -> lambda {lam_cal:.4f}, attenuated floor {0.025*lam_cal:.5f} vs 0.0217 -> "
          f"{'PASS' if 0.025*lam_cal >= 0.0217 else 'FAIL'}")
    need = ss_cal / 1.74803                             # lambda >= 0.868
    print(f"  N needed for lambda >= 0.868: sigma_noise <= {need:.4f} -> "
          f"N ~ {256*(sn_cal/need)**2:.0f} (1/sqrt(N)) to "
          f"{256*(sn_cal/need)**(1/0.456):.0f} (measured gamma=0.456)")
    print(f"  cross-check: gate V2's Gaussian toy measured sigma_noise 0.3082 at N=256, "
          f"{0.3082/sn:.2f}x this run's {sn:.4f} -- the same ratio as a_cal/a_obs = {a_cal/a_obs:.2f}.")
    print("  The toy was not 'an artefact of an arbitrary mismatch'; it was operating near the")
    print("  CALIBRATED dispersion, and it FAILED V2c (lambda 0.634). This run passes V2c only")
    print("  because the generator is degenerate. N=512 does not fix it.")


if __name__ == "__main__":
    main()
