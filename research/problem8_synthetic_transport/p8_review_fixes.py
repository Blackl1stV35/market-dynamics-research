"""Adversarial review of the §F fix stage (gate_stage_results.md §G).

Written independently of `p8_dispersion_diag.py` and `p8_gate_run.py`.  Read-only:
it trains nothing and writes nothing.  Three blocks, matching §G:

  G.3  What does the ZERO-VELOCITY null model score on the new §7.4(d)
       calibration gate?  With the amended reference measure the null model's
       output *is* the reference measure -- a driftless Gaussian random walk at
       the trailing scale -- so this is the question of whether (d) can tell a
       trained conditional generator from an untrained one.

  G.4  Is §E.3/§E.4/A5's calibrated-`a` benchmark (0.855) the same object as
       `a_t = sd(mu_hat)/sd(nu)`?  It is not: 0.855 is a MEDIAN of a ratio whose
       rms is ~1.14 and whose sd is ~0.60.  The gate code uses the correct,
       moment-matched benchmark (`sd` of the standardised realised outcome); the
       design text uses the median.

  G.4b Given that, how collinear with `z_t` is `s_dir` at a calibrated
       generator?  A5 says ~92 %, derived by holding `a_t` CONSTANT at 0.855.
       Allowing `a_t` to vary as any calibrated conditional dispersion must
       collapses that figure.

Run:  python p8_review_fixes.py
"""
from __future__ import annotations

import pathlib

import numpy as np

import p8_data as D

H, K = D.H, D.K_TRAIL

_CANDS = [D.DATA] + [p / "data" / "problem8"
                     for p in pathlib.Path(__file__).resolve().parents[3].iterdir()
                     if p.is_dir() and (p / "data" / "problem8").is_dir()]


def _dev():
    """Dev-region block readouts + the trailing scale, at the dev gate's own
    3,000-event evaluation window."""
    for c in _CANDS:
        if (c / "BTCUSDT_perp_1m.npz").exists():
            D.DATA = c
            break
    else:
        raise SystemExit("BTCUSDT_perp_1m.npz not found; regenerate with p8_fetch_data.py")
    bars = D.load_bars(hi=D.DEV_BLOCKS * H)
    read = D.block_readouts(bars).astype(np.float64)
    sig_bar = np.maximum(D.fine_channels(bars)[:, 3].astype(np.float64), 1e-6)
    nb = read.shape[0]
    del bars
    b0 = max(K - 1, (D.L_CTX + H - 1) // H)
    b = np.arange(b0, nb - 1)[-3000:]
    sig = sig_bar[(b + 1) * H - 1]
    ci = b[:, None] - np.arange(K - 1, -1, -1)[None, :]
    nu = read[ci, 0]
    nsd = np.maximum(nu.std(1), 1e-12)
    return read, b, sig, nu.mean(1), nsd


def main():
    np.set_printoptions(precision=4, suppress=True)
    read, b, sig, nmu, nsd = _dev()
    z_t = (read[b, 0] - nmu) / nsd
    y = read[b + 1, 0]
    a_real = float(((y - nmu) / nsd).std())          # the gate's benchmark
    rv_ratio = read[b, 1] / nsd                      # E.3's object

    print("=" * 78, "\nG.4  WHICH BENCHMARK DOES A CALIBRATED a_t HAVE TO MATCH?\n", "=" * 78)
    print(f"  sd( (Y_next - mean nu) / sd nu )   = {a_real:.4f}   <- p8_gate_run gates on this")
    print(f"  median( block rv / sd nu )         = {np.median(rv_ratio):.4f}   "
          "<- E.3/E.4/A5's '0.855'")
    print(f"  mean(   block rv / sd nu )         = {rv_ratio.mean():.4f}")
    print(f"  rms(    block rv / sd nu )         = {np.sqrt((rv_ratio**2).mean()):.4f}")
    print(f"  sd(     block rv / sd nu )         = {rv_ratio.std():.4f}   "
          "<- a_t is NOT constant, and this is what A5 set to zero")
    print("  Var(z_next) = E[a_t^2] + Var(cond. mean/sd nu) and the second term is ~0,")
    print("  so rms(a_t) -- not median(a_t) -- is the moment the gate must match.")

    print("\n" + "=" * 78,
          "\nG.3  THE ZERO-VELOCITY NULL ON THE NEW 7.4(d) CALIBRATION GATE\n", "=" * 78)
    sd_base = sig * np.sqrt(H)                       # v == 0  =>  output = the base
    a_base = sd_base / nsd
    dr = float(np.sqrt((a_base ** 2).mean()) / a_real)
    print(f"  (d2) rms(a_t) = {np.sqrt((a_base**2).mean()):.4f}, ratio {dr:.4f} "
          f"in [0.75, 1.33] -> {'PASS' if 0.75 <= dr <= 1.33 else 'FAIL'}")
    u = y / sd_base
    for lv, zq in ((0.50, 0.674489750196), (0.90, 1.644853626951)):
        cov = float((np.abs(u) <= zq).mean())
        print(f"  (d1) cov{int(lv*100):02d} = {cov:.4f} vs {lv:.2f} +-0.05 -> "
              f"{'PASS' if abs(cov - lv) <= 0.05 else 'FAIL'}")
    print("  (d3) a zero-velocity field has no step dependence -> drift 0.000 -> PASS")
    q50 = np.quantile(u, [0.25, 0.75]); q90 = np.quantile(u, [0.05, 0.95])
    print(f"\n  and with the pooled SHAPE also right (still no conditional information "
          f"beyond sigma_hat):")
    print(f"  (d1) cov50 = {((u>=q50[0])&(u<=q50[1])).mean():.4f}  "
          f"cov90 = {((u>=q90[0])&(u<=q90[1])).mean():.4f}  -> PASS by construction")
    print(f"  (pooled standardised kurtosis {float(((u-u.mean())**4).mean()/u.var()**2):.1f}, "
          "which is why the Gaussian base misses cov50 and nothing else)")
    print("  => 7.4(d) is a MARGINAL-calibration gate.  It has no power against a")
    print("     generator that is marginally perfect and conditionally uninformative,")
    print("     which is exactly the failure mode the new reference measure enables.")

    print("\n" + "=" * 78,
          "\nG.4b  R^2(s_dir, z_t) AT A CALIBRATED GENERATOR, vs A5's 92 %\n", "=" * 78)
    sd_sloc = 0.0415                                  # s_minus sd from gate_dev.json
    rng = np.random.default_rng(0)
    for nm, a_t in (
            ("A5's assumption: a_t == 0.855, constant", np.full(b.size, 0.855)),
            ("a_t == a_real, constant", np.full(b.size, a_real)),
            ("a_t = trailing-vol forecast sigma_hat*sqrt(60)/sd nu", a_base),
            ("a_t = ex-post realised vol ratio (oracle bound)", read[b + 1, 1] / nsd)):
        s = -(1.0 - a_t) * z_t + sd_sloc * rng.standard_normal(b.size)
        print(f"  {nm:54s} sd(s_dir)={s.std():.4f}  R^2 on z_t={np.corrcoef(s, z_t)[0,1]**2:.3f}")
    print("  The 92 % is an artefact of sd(a_t) = 0.  It is not a property of design 4.1.")

    print("\n" + "=" * 78,
          "\nG.4c  E.4's V2c PROJECTION, RE-DONE WITH a_t ALLOWED TO VARY\n", "=" * 78)
    # E.4 projected sigma_noise by scaling the observed run's MC error with the
    # dispersion ratio (correct in form) but used the MEDIAN 0.855 and held a_t
    # constant (wrong functional).  sigma_noise_t ~ a_t / sqrt(N) per event, so
    # the pooled figure scales with rms(a_t) -- the SAME functional §7.4(d2)
    # gates on, which is a second reason the median was never the right object.
    SN_OBS, A_OBS, N_OBS = 0.0726, 0.221, 256      # gate_dev.json, dev run as run
    K_868 = 1.751                                  # sigma_s/sigma_n at lambda = 0.868
    print(f"  observed run: sigma_noise={SN_OBS} at N={N_OBS}, a_gen~{A_OBS} "
          f"(corr(s_dir,z_t)=-0.985, so a_t was near-constant there)")
    print(f"  {'a_t model':<44s} {'rms(a)':>7s} {'sd(s)':>7s} {'R2z':>6s} "
          f"{'s_orth':>7s} {'sig_n':>7s} {'lam_o':>6s} {'0.025L':>7s} {'N*':>7s}")
    for nm, a_t in (
            ("E.4/A5: a_t == 0.855, constant", np.full(b.size, 0.855)),
            ("a_t == a_real = 1.054, constant", np.full(b.size, a_real)),
            ("a_t = trailing-vol forecast (= v==0 null)", a_base),
            ("a_t = ex-post realised ratio (oracle)", read[b + 1, 1] / nsd)):
        s = -(1.0 - a_t) * z_t + sd_sloc * rng.standard_normal(b.size)
        X = np.stack([np.ones_like(z_t), z_t], 1)
        r_ = s - X @ np.linalg.lstsq(X, s, rcond=None)[0]
        rms_a = float(np.sqrt((a_t ** 2).mean()))
        sn = SN_OBS * rms_a / A_OBS                       # at N = 256
        so = float(np.sqrt(max(r_.var() - 0.5 * sn ** 2, 0.0)))
        lam = so / np.sqrt(so ** 2 + sn ** 2) if so > 0 else 0.0
        nstar = int(np.ceil(N_OBS * (sn / (so / K_868)) ** 2)) if so > 0 else -1
        print(f"  {nm:<44s} {rms_a:7.3f} {s.std():7.3f} "
              f"{np.corrcoef(s, z_t)[0,1]**2:6.3f} {so:7.3f} {sn:7.3f} {lam:6.3f} "
              f"{0.025*lam:7.4f} {nstar if nstar>0 else float('inf'):>7}")
    print("  criterion: lambda_orth >= 0.868, i.e. 0.025*lambda >= 0.0217.")
    print("  => E.4's 'N must rise to 3,000-3,800' holds ONLY in the constant-a_t")
    print("     world.  Once a_t varies -- which the Brownian reference measure")
    print("     forces, since the base is N(0, sigma_hat_t) increments -- V2c on")
    print("     the orthogonalised signal clears at N well below 256.")

    print("\n" + "=" * 78,
          "\nG.4d  WHAT IS THE SIGNAL V2c NOW RESOLVES?  (A5's LINEAR z_t CONTROL)\n",
          "=" * 78)
    # If V2c passes because sd(a_t) > 0, the resolvable component is the
    # a_t * z_t interaction.  A5 controls for z_t LINEARLY, so by Frisch-Waugh
    # that interaction survives the control -- design A5's own text concedes it
    # is "a genuine state x vol interaction", while claiming it is removed.
    for nm, a_t in (("zero-velocity null (a_t = sigma_hat*sqrt(60)/sd nu)", a_base),
                    ("oracle (a_t = ex-post realised ratio)", read[b + 1, 1] / nsd)):
        s = -(1.0 - a_t) * z_t + sd_sloc * rng.standard_normal(b.size)
        print(f"  {nm}")
        for lbl, cols in (("[1, z_t]                 (A5, as frozen)", [z_t]),
                          ("[1, z_t, a_t]", [z_t, a_t]),
                          ("[1, z_t, a_t, a_t*z_t]", [z_t, a_t, a_t * z_t])):
            X = np.stack([np.ones_like(z_t)] + cols, 1)
            rr = s - X @ np.linalg.lstsq(X, s, rcond=None)[0]
            print(f"      controls {lbl:42s} resid sd = {rr.std():.4f}  "
                  f"R^2 = {1 - rr.var()/s.var():.4f}")
        print(f"      s_loc (the only non-trailing-state term) has sd {sd_sloc}, i.e. "
              f"{sd_sloc**2 / (s - np.stack([np.ones_like(z_t), z_t],1) @ np.linalg.lstsq(np.stack([np.ones_like(z_t), z_t],1), s, rcond=None)[0]).var():.5f} "
              f"of the A5 residual's variance.")
    print("  => everything V2c resolves after the A5 control is a deterministic")
    print("     function of (sigma_hat_t, z_t), both F_t-measurable and both fed to")
    print("     arm D.  Resolving it is not evidence about transport.")


if __name__ == "__main__":
    main()
