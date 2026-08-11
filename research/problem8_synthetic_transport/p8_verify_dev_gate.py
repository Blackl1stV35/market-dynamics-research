"""Adversarial re-derivation of every headline number in results/gate_dev.json.

Nothing here trusts the gate script or the interpretation in
notes/problem8_synthetic_market_transport/gate_stage_results.md §D.  Every
quantity is recomputed from the raw JSON (and, for the fidelity part, from the
primary instrument's kline archive) by an independent route.

Two parts:

  PART A (no data needed) -- V2c attenuation, the n_eff/Bartlett arithmetic, the
  detectable-rho table, the P1 t-statistic decomposition, the N-sweep behind the
  "raise N to 512" recommendation, and the s_dir degeneracy algebra.

  PART B (needs data/problem8/BTCUSDT_perp_1m.npz) -- design §7.4(b) done
  properly: the real |r| ACF recomputed with the *simulator's own* windowed
  estimator, the iid floor of that estimator, AND the bootstrap CI the design
  criterion actually asks for.  This is the part that decides whether §7.6(iv)
  fires, and it is the part `cmd_dev` does not implement.

Read-only.  Run:  python p8_verify_dev_gate.py
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
J = json.loads((HERE / "results" / "gate_dev.json").read_text())

RHO_FLOOR = 0.025
RHO_DETECT = 0.0217        # design §6.3, BTCUSDT, alpha = 0.0125, 80 % power
N_POOLED = 39_420
NEFF_REQ = 12_390          # design §7.6(iii)


def hdr(s):
    print("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


# =============================================================== PART A
def part_a():
    hdr("A1. V2c attenuation (design §7.2 stop condition / §4.4 criterion)")
    print(f"criterion: RHO_FLOOR*lambda >= {RHO_DETECT}  <=>  lambda >= "
          f"{RHO_DETECT / RHO_FLOOR:.6f}")
    for nm in ("s_dir", "s_mag"):
        v = J[f"v2c_real_{nm}"]
        st, sn = v["sigma_signal"], v["sigma_noise_MC"]
        lam = st / math.sqrt(st ** 2 + sn ** 2)
        lo = v["lambda_att_orthogonal"]
        R2 = v["corr_with_x_t_zscore"] ** 2
        so2 = (st ** 2 + 0.5 * sn ** 2) * (1 - R2) - 0.5 * sn ** 2
        print(f"\n  [{nm}]")
        print(f"    lambda        = {lam:.9f}  (file {v['lambda_att']:.9f})  "
              f"floor {RHO_FLOOR * lam:.7f}  {'PASS' if RHO_FLOOR * lam >= RHO_DETECT else 'FAIL'}")
        print(f"    lambda_orth   = {lo:.9f}                        "
              f"floor {RHO_FLOOR * lo:.7f}  "
              f"{'PASS' if RHO_FLOOR * lo >= RHO_DETECT else 'FAIL'}"
              f"   ({(RHO_FLOOR * lo / RHO_DETECT - 1) * 100:+.3f} % vs threshold)")
        print(f"    sigma_orth reconstructed from corr_with_x_t alone = "
              f"{math.sqrt(max(so2, 0)):.9f}  (file {v['sigma_signal_orthogonal_to_x_t']:.9f})")
        print(f"    variance share: x_t z-score {R2 * 100:6.3f} %   remainder "
              f"{so2 / st ** 2 * 100:6.3f} %")

    print("\n  NOTE -- `corr_two_draws == lambda^2` is NOT an independent check.")
    print("  sn^2 := var(a-b)/2 and st^2 := (var_a+var_b)/2 - sn^2  ==>  st^2 == cov(a,b)")
    print("  exactly, so lambda^2 = cov/[(var_a+var_b)/2] and corr = cov/(sd_a sd_b);")
    print("  the two differ only by the AM-GM gap between sd_a*sd_b and (var_a+var_b)/2.")
    v = J["v2c_real_s_dir"]
    print(f"  measured gap for s_dir: lambda^2/corr - 1 = "
          f"{v['lambda_att'] ** 2 / v['corr_two_draws'] - 1:.3e}  (i.e. an identity)")

    hdr("A2. n_eff / §7.6(iii)")
    from scipy.stats import norm
    for fam in ("DIR", "MAG"):
        d = J["neff"][fam]
        a = d["acf"]
        L = len(a)
        f = 1 + 2 * sum((1 - (l + 1) / (L + 1)) * a[l] for l in range(L))
        print(f"  {fam}: Bartlett-{L} inflation {f:.8f} (file {d['inflation']:.8f}); "
              f"haircut {1 / f:.6f}; capped {min(1 / f, 1):.6f}; "
              f"pooled {N_POOLED * min(1 / f, 1):.1f} "
              f"{'>=' if N_POOLED * min(1 / f, 1) >= NEFF_REQ else '<'} {NEFF_REQ}")
    zc, zb = norm.ppf(1 - 0.0125 / 2), norm.ppf(0.80)
    for ne, tag in ((23_652, "design planning (0.6 haircut)"),
                    (J["neff"]["DIR"]["n_eff_pooled_implied"], "measured DIR haircut")):
        print(f"  detectable rho at n_eff={ne:>9.0f} [{tag}] = {(zc + zb) / math.sqrt(ne):.6f}")
    print(f"  trigger (iii) fires below haircut {NEFF_REQ / N_POOLED:.6f}; measured "
          f"{J['neff']['DIR']['haircut_capped']:.4f} clears it by "
          f"{J['neff']['DIR']['haircut_capped'] / (NEFF_REQ / N_POOLED):.2f}x")
    print("  DISCIPLINE: the measured haircut lowers detectable rho to 0.0205, which would")
    print("  retroactively convert A1's orthogonalised FAIL into a pass.  That is post-hoc")
    print("  threshold shopping; rho_floor stays 0.025 and the threshold stays 0.0217.")

    hdr("A3. dev P1 diagnostic -- what the t-statistic is actually made of")
    for k, d in J["dev_p1_diagnostic"].items():
        n, rho, t = d["n"], d["rho"], d["t"]
        t_iid = rho * math.sqrt(n) / math.sqrt(1 - rho ** 2)
        print(f"  {k}: rho={rho:+.6f}  t_file={t:+.4f}  t_classicalOLS={t_iid:+.4f}")
        print(f"     -> reported SE is {abs(t_iid / t):.3f}x classical "
              f"(variance inflation {(t_iid / t) ** 2:.2f}x)")
    a = J["neff"]["DIR"]["acf"]
    f2 = 1 + 2 * sum((1 - (l + 1) / 3.0) * a[l] for l in range(2))
    f10 = J["neff"]["DIR"]["inflation"]
    t = J["dev_p1_diagnostic"]["DIR:S_vs_D"]["t"]
    print(f"\n  moment's Bartlett-2 inflation {f2:.4f} vs Bartlett-10 {f10:.4f}")
    print(f"  DIR t rescaled lag2 -> lag10: {t * math.sqrt(f2 / f10):+.4f} "
          f"(|t| {abs(t * math.sqrt(f2 / f10)):.4f} vs 1.96 -> "
          f"{(abs(t * math.sqrt(f2 / f10)) / 1.96 - 1) * 100:+.2f} %)")
    print(f"  Newey-West rule-of-thumb lag at n=3000: 4*(n/100)^(2/9) = "
          f"{4 * (3000 / 100) ** (2 / 9):.2f}  (design §5.1 pre-registers a SHORT lag)")
    print(f"  DECISIVE: the design's own primary level is Holm alpha=0.0125, needing "
          f"|t| >= {zc:.4f}.")
    print(f"  The dev P1 |t| = {abs(t):.4f} is nowhere near it, at any HAC lag.  The")
    print("  1.95-vs-1.96 argument is beside the point.")

    hdr("A4. the 'raise N to 512' fix and its sensitivity to the measured rate")
    so = J["v2c_real_s_dir"]["sigma_signal_orthogonal_to_x_t"]
    sn = J["v2c_real_s_dir"]["sigma_noise_MC"]
    v2 = json.loads((HERE / "results" / "gate_v2.json").read_text())
    for gamma, tag in ((0.5, "asymptotic n^-1/2"),
                       (v2["v2c_mc_only_rate"], "V2's own measured rate")):
        print(f"  gamma = {gamma:.4f} [{tag}]")
        for N in (256, 267, 512, 1024):
            s = sn * (N / 256) ** (-gamma)
            lam = so / math.sqrt(so ** 2 + s ** 2)
            print(f"    N={N:5d}  noise={s:.6f}  lambda_orth={lam:.6f}  "
                  f"floor={RHO_FLOOR * lam:.6f}  "
                  f"{'OK' if RHO_FLOOR * lam >= RHO_DETECT else 'FAIL'}")
    print("  => N=512 clears under both rates; the N=267 'break-even' row does NOT.")

    hdr("A5. s_dir degeneracy algebra")
    ds = J["dev_signal_stats"]
    for k, v in ds.items():
        print(f"  {k:10s} mean={v['mean']:+12.6f}  sd={v['sd']:.6f}")
    r = J["v2c_real_s_dir"]["corr_with_x_t_zscore"]
    print(f"  corr(s_dir, x_t z) = {r:.5f}  ->  R^2 = {r * r:.5f}")
    print(f"  sd(s_dir)/sd(s_minus) = {ds['s_dir_a']['sd'] / ds['s_minus']['sd']:.2f}x; "
          f"sd(s_dir)/sd(s_static) = {ds['s_dir_a']['sd'] / ds['s_static']['sd']:.3f}")

    hdr("A6. configuration provenance")
    log = (HERE / "results" / "gate_dev_run.log").read_text().splitlines()[0]
    print(f"  run log line 1: {log.strip()}")
    print(f"  gate_v2.json froze bins={v2['bins_selected']} sigma={v2['sigma_selected']}")
    import p8_transport as TR
    print(f"  p8_transport defaults (None since the 2026-08-09 fix): "
          f"bins={TR.N_BINS} sigma={TR.SIGMA_SMOOTH}")
    print("  => the run used the FALLBACK, i.e. exactly the (8, 0.25) configuration V2")
    print("     rejected at -43 % analytic error.  Every s_mag number is on it.")
    print("  => gate_dev.json records NO configuration fields at all (no bins, sigma,")
    print("     eps, seed, N-sampling seed) -- a result cannot be tied to its config.")


# =============================================================== PART B
SIM = np.array(J["fidelity"]["acf_absret_sim"])


def acf_full(x, lags=10):
    x = np.asarray(x, float) - np.asarray(x, float).mean()
    v = float((x * x).mean())
    return np.array([float((x[l:] * x[:-l]).mean() / max(v, 1e-300))
                     for l in range(1, lags + 1)])


def acf_per_window(w, lags=10):
    """Per-window rho_k of a (n_windows, 60) block matrix, demeaned INSIDE each
    window -- exactly `cmd_dev`'s `acf(absim[k], 10)` loop over simulated paths.
    The mean over windows is the estimator `acf_absret_sim` reports."""
    m = w - w.mean(1, keepdims=True)
    v = np.maximum((m * m).mean(1), 1e-300)
    return np.stack([(m[:, l:] * m[:, :-l]).mean(1) / v for l in range(1, lags + 1)], 1)


def boot_ci(per, B=2000, seed=1):
    r = np.random.default_rng(seed)
    idx = r.integers(0, per.shape[0], (B, per.shape[0]))
    bs = per[idx].mean(1)
    return np.quantile(bs, 0.025, axis=0), np.quantile(bs, 0.975, axis=0)


def part_b():
    import p8_data as D
    # this file is often run from a git worktree, where data/ (gitignored, 103 MB)
    # lives only in the primary checkout; fall back to it read-only rather than
    # forcing a re-download.
    if not (D.DATA / "BTCUSDT_perp_1m.npz").exists():
        for c in (HERE.parents[2] / "market-dynamics-research" / "data" / "problem8",):
            if (c / "BTCUSDT_perp_1m.npz").exists():
                print(f"[data not in this worktree; reading {c} read-only]")
                D.DATA = c
                break
    hdr("B. design §7.4(b) -- the criterion cmd_dev does not implement")
    bars = D.load_bars(hi=D.DEV_BLOCKS * D.H)
    a = np.abs(np.diff(np.log(bars["close"].astype(np.float64))))
    del bars
    nb = a.size // D.H
    blk = a[:nb * D.H].reshape(nb, D.H)
    rng = np.random.default_rng(0)
    floor = acf_per_window(np.abs(rng.standard_normal((40000, D.H)))).mean(0)

    np.set_printoptions(precision=4, suppress=True, linewidth=200)
    print("\nB1. the two estimators cmd_dev prints side by side are NOT the same estimator")
    print("  real, FULL-SERIES (what gate_dev reports as 'real'):", acf_full(a))
    print("  real, WINDOWED    (what the sim is measured with)  :", acf_per_window(blk[::7]).mean(0))
    print("  iid |N(0,1)| under the windowed estimator          :", floor)
    print("  sim                                                :", SIM)
    print("\n  => 'sim goes negative by lag 3' is the -1/60 demeaning bias of a 60-sample")
    print("     demeaned ACF, not anti-persistence.  Real BTCUSDT under the same estimator")
    print("     also goes negative.  `acf_sim_positive_all10` is a statistic real data")
    print("     fails too, so it could never have been a pass criterion.")

    print("\nB2. like-for-like clustering, lag by lag and in aggregate")
    for tag, w in (("every 7th block", blk[::7]), ("all blocks", blk),
                   ("the 3000 eval blocks", blk[-3000:])):
        r = acf_per_window(w).mean(0)
        ex = r - floor
        print(f"  real [{tag:>21s}]  lag1 excess {ex[0]:.4f}  lag2 {ex[1]:.4f}  "
              f"sum(1..10) {ex.sum():.4f}   sim/real: lag1 "
              f"{(SIM[0] - floor[0]) / ex[0]:.2f}x  lag2 {(SIM[1] - floor[1]) / ex[1]:.2f}x  "
              f"total {(SIM - floor).sum() / ex.sum():.2f}x")
    print(f"  sim                              lag1 excess {SIM[0] - floor[0]:.4f}  "
          f"lag2 {SIM[1] - floor[1]:.4f}  sum(1..10) {(SIM - floor).sum():.4f}")
    print("  => TOO MUCH clustering at lag 1 (1.6-1.7x), about HALF at lag 2, none from")
    print("     lag 3 on; in aggregate the generator carries ~60 % of the real within-hour")
    print("     clustering.  The 'sim has 1.58x too much' headline is the one lag where")
    print("     the sign of the error is positive.")

    print("\nB3. the criterion as written: is the simulated ACF inside the realised CI?")
    verdicts = []
    for tag, w in (("windowed, every 7th block", blk[::7]),
                   ("windowed, all blocks", blk),
                   ("windowed, the 3000 eval blocks", blk[-3000:])):
        per = acf_per_window(w)
        lo, hi = boot_ci(per)
        inside = (SIM >= lo) & (SIM <= hi)
        verdicts.append(bool(inside.all()))
        print(f"\n  [{tag}]  n_windows={per.shape[0]}")
        print("    CI lo :", lo)
        print("    CI hi :", hi)
        print("    inside:", inside.astype(int), " ALL 10 inside?", bool(inside.all()),
              f"  lag-1 gap = {(SIM[0] - per.mean(0)[0]) / ((hi[0] - lo[0]) / 2):.1f} CI half-widths")

    print("\n  [full-series estimator, moving-block bootstrap L=1440] -- the literal reading")
    L = 1440
    nblk = a.size // L
    A = a[:nblk * L].reshape(nblk, L)
    r = np.random.default_rng(2)
    bs = np.array([acf_full(A[r.integers(0, nblk, nblk)].reshape(-1)) for _ in range(200)])
    lo, hi = np.quantile(bs, 0.025, axis=0), np.quantile(bs, 0.975, axis=0)
    print("    CI lo :", lo)
    print("    CI hi :", hi)
    print("    inside:", ((SIM >= lo) & (SIM <= hi)).astype(int))

    print("\n  [the only reading that passes] per-window PREDICTION interval, not a CI:")
    per = acf_per_window(blk)
    lo, hi = np.quantile(per, 0.025, axis=0), np.quantile(per, 0.975, axis=0)
    inside = (SIM >= lo) & (SIM <= hi)
    print("    2.5 % :", lo)
    print("    97.5 %:", hi)
    print("    inside:", inside.astype(int), " ALL 10 inside?", bool(inside.all()),
          f"  (per-window sd of rho_1 = {per[:, 0].std():.4f})")

    print("\n  CONCLUSION.  Under every commensurable *confidence-interval* pairing the")
    print("  simulated ACF is outside the realised CI at all 10 lags; under a")
    print("  prediction-interval reading it is inside at all 10.  The estimator+interval")
    print("  choice is OUTCOME-DETERMINING for §7.6(iv), so it must be pre-registered")
    print("  BEFORE it is next computed.  As it stands §7.4(b) is UNEVALUATED, not passed.")


if __name__ == "__main__":
    part_a()
    try:
        part_b()
    except FileNotFoundError as e:
        print(f"\n[PART B skipped -- {e}; regenerate with p8_fetch_data.py]")
