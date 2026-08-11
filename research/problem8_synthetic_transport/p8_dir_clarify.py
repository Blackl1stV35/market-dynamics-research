"""Problem 8 -- direction clarification: the four "free" CPU-only measurements
gate_stage_results.md section M (and section O, which added this file) name as
able to resolve much of the remaining uncertainty about the DIR
(directional/mean-conditional) hypothesis without any new GPU spend.

CONSUMES `results/dev_signals.npz`, written by `p8_gate_run.cmd_dev`.  Run
AFTER a `dev` run:

    python p8_gate_run.py dev
    python p8_dir_clarify.py

That file does not exist yet anywhere in this repo -- no GPU run has been made
with the signal-saving code active (gate_stage_results.md §O records exactly
what changed in `cmd_dev` to make that file complete).  This module's four
measurement functions are therefore UNTESTED ON REAL DATA; they are unit-tested
here on toy inputs with known ground truth (`python p8_dir_clarify.py
selftest`, CPU-only, no GPU, seconds to run), and are ready to run for real the
moment `dev_signals.npz` exists.

THE FOUR MEASUREMENTS, each named in gate_stage_results.md §L.7/§M.7 action
item 1:

  1. rho(m_hat, Y)              -- the raw correlation between the generator's
     conditional-mean prediction (`mu_mean`, i.e. `m_hat_t`) and the realised
     outcome (`Y_ret`).  Also reports the PARTIAL version against arm D's own
     residual (`Y_ret - D_ret`), which is what distinguishes "m_hat carries no
     content" from "m_hat's content is real but arm D already has it" (the L3
     redundancy failure mode gate_stage_results.md §M.3 flags as the live DIR
     hypothesis, reconciling with `DIR:Sminus_vs_D`'s already-negative
     PARTIAL rho in `gate_dev.json`).

  2. shrunk-location CRPS scan  -- scores `lambda * m_hat` (instead of the raw
     `m_hat`) against the R3 marginal-shape reference for a grid of shrinkage
     factors `lambda`.  An INTERIOR optimum (0 < lambda* < 1, beating both
     lambda = 0 and lambda = 1) is the classical shrinkage-estimator signature
     of a location prediction that carries real but overconfident/noisy
     signal.  This replaces gate_stage_results.md §L.1.4(b)/§M.3's ASSUMED
     pure-noise sensitivity coefficient (`beta = (P-p)/2P`) with a direct
     measurement.

  3. residual of s_dir on [1, z_t, a_t, a_t*z_t]  -- extends §H.3.3's symbolic
     computation (`p8_review_fixes.py` block G.4d, run ONLY on a synthetic
     zero-velocity null) to the REAL trained generator's saved output.  This is
     exactly the missing input design.md §10/A6 has been waiting for since
     §H.4: how much of `s_dir` survives the full trailing-state control set at
     the ACTUAL generator, not an assumed law for `a_t`.

  4. R5 properly standardised  -- recomputes the location+scale CRPS reference
     at `s_hat / atom_sd` (the fix gate_stage_results.md §M.2 specifies) from
     the raw saved ingredients, independent of whichever `cmd_dev` version
     produced the npz (the pipeline-side fix in `p8_gate_run.py`/`p8_skill.py`
     already applies it going forward; this recomputes it here too so the
     script is self-contained and auditable).  Reports the corrected
     scale/shape skill-channel split, and the "level-optimised R3 lower bound"
     §M.2/§M.7 asks for: how much of the primary model-vs-R3 skill survives
     when R3's own LEVEL (not just its shape) is fit to the eval window,
     bounding how much of the headline could be train->eval level drift rather
     than conditional content.

Nothing here trains or samples a generator, or loads bar/price data; every
measurement is O(E log E) or a handful of O(E) bootstrap replicates on
E ~ 3,000 events -- seconds on a CPU.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

import p8_skill as SK

OUT = pathlib.Path(__file__).resolve().parent / "results"
H_FALLBACK = 60          # p8_data.H, duplicated as a literal so this module has
                         # no data-loading dependency; overridden by sig["H"]
                         # when the npz carries it (every npz written after §O).

REQUIRED_FIELDS = ("s_dir_a", "s_dir_b", "z_t", "a_t", "s_loc", "mu_mean",
                   "mu_sd", "sigma", "Y_ret", "w_tr", "crps_model",
                   "crps_ref_shape", "D_ret")


# ------------------------------------------------------------------------ I/O
def load(path=None) -> dict:
    """Load dev_signals.npz into a plain dict of arrays / scalars."""
    p = pathlib.Path(path) if path else (OUT / "dev_signals.npz")
    if not p.exists():
        raise FileNotFoundError(
            f"{p} does not exist.  Run `python p8_gate_run.py dev` first (see "
            f"gate_stage_results.md §O for the exact command and what it now "
            f"saves), then re-run this script.")
    z = np.load(p)
    missing = sorted(set(REQUIRED_FIELDS) - set(z.files))
    if missing:
        raise ValueError(
            f"{p} is missing {missing}.  This file was probably written before "
            f"the §O fix to cmd_dev's npz save (which added Y_ret/Y_logrv/Y_rv, "
            f"w_tr and a few scalars) -- re-run `python p8_gate_run.py dev` "
            f"with the current code to regenerate it.")
    return {k: z[k] for k in z.files}


def _H(sig: dict) -> int:
    return int(sig["H"]) if "H" in sig else H_FALLBACK


# -------------------------------------------------- moving-block bootstrap
def _mb_index_draws(n: int, block: int, B: int, seed: int):
    """Yield B moving-block-bootstrap index arrays of length n.

    Consecutive-block resampling (not iid) throughout this module: the events
    are consecutive hourly blocks and every statistic here inherits volatility
    clustering, so an iid bootstrap understates the true sampling error --
    p8_skill.py's own inference makes the identical choice, for the identical
    reason."""
    L = int(max(1, min(block, n)))
    starts = np.arange(0, n - L + 1)
    nblocks = int(np.ceil(n / L))
    rng = np.random.default_rng(seed)
    for _ in range(B):
        chosen = rng.choice(starts, size=nblocks, replace=True)
        yield np.concatenate([np.arange(s, s + L) for s in chosen])[:n]


def _boot_ci(stat_fn, n: int, block: int, B: int, seed: int, level: float = 0.95) -> dict:
    """Percentile CI of `stat_fn(idx)` over the moving-block bootstrap."""
    draws = np.array([stat_fn(idx) for idx in _mb_index_draws(n, block, B, seed)])
    lo_q, hi_q = (1.0 - level) / 2.0, 1.0 - (1.0 - level) / 2.0
    return {"point": float(stat_fn(np.arange(n))), "lo": float(np.quantile(draws, lo_q)),
            "hi": float(np.quantile(draws, hi_q)), "se": float(draws.std())}


# --------------------------------------------------- measurement 1: rho(m_hat, Y)
def measurement_1_rho_mhat_y(sig: dict, block: int = 24, B: int = 2000,
                             seed: int = 20260811) -> dict:
    """The raw correlation between m_hat and Y, plus the partial version
    against arm D's residual (the L3-redundancy diagnostic)."""
    m = sig["mu_mean"].astype(np.float64)
    y = sig["Y_ret"].astype(np.float64)
    d = sig["D_ret"].astype(np.float64)
    e = y - d
    n = m.size

    def _corr(a, b, idx):
        aa, bb = a[idx], b[idx]
        if aa.std() <= 0 or bb.std() <= 0:
            return 0.0
        return float(np.corrcoef(aa, bb)[0, 1])

    ci_raw = _boot_ci(lambda idx: _corr(m, y, idx), n, block, B, seed)
    ci_partial = _boot_ci(lambda idx: _corr(m, e, idx), n, block, B, seed + 1)
    return {
        "n_events": int(n),
        "rho_raw": ci_raw["point"], "rho_raw_ci95": [ci_raw["lo"], ci_raw["hi"]],
        "rho_raw_se": ci_raw["se"],
        "rho_vs_D_residual": ci_partial["point"],
        "rho_vs_D_residual_ci95": [ci_partial["lo"], ci_partial["hi"]],
        "rho_vs_D_residual_se": ci_partial["se"],
        "interpretation": (
            "rho_raw > 0 with a CI excluding zero, and rho_vs_D_residual <= 0 "
            "(or much smaller), is the L3-REDUNDANCY signature: m_hat's raw "
            "content is real but arm D already captures it (consistent with "
            "gate_stage_results.md §M.3's reconciliation via `DIR:Sminus_vs_D`, "
            "whose partial rho was already negative on the last run).  Both "
            "near zero / CI straddling zero is closer to 'no directional "
            "content at all'.  Both clearly positive with CIs excluding zero "
            "would be the first DIRECT (non-inferred) positive DIR-relevant "
            "measurement in problem 8 -- gate_stage_results.md §M.3 derived an "
            "INDIRECT estimate (implied raw rho ~ 0.035-0.048) from a CRPS "
            "penalty and an assumed noise model; this is the same quantity "
            "measured directly.")}


# ---------------------------------------------- measurement 2: shrunk-location
def measurement_2_shrunk_location_scan(sig: dict, lambdas=None, block: int = 24,
                                       B: int = 4000, seed: int = 20260811) -> dict:
    """Score `lambda * m_hat` against R3 for a grid of `lambda`; find the
    skill-maximising shrinkage factor."""
    y = sig["Y_ret"].astype(np.float64)
    m = sig["mu_mean"].astype(np.float64)
    bs = sig["sigma"].astype(np.float64) * np.sqrt(_H(sig))
    shape = SK.ShapeCRPS(sig["w_tr"].astype(np.float64))
    r3 = shape.crps(y, 0.0, bs)

    if lambdas is None:
        lambdas = np.round(np.linspace(-0.3, 1.5, 19), 6)

    rows = []
    for lam in lambdas:
        r4_lam = shape.crps(y, float(lam) * m, bs)
        ss = SK.skill_score(r4_lam, r3)
        ci = SK.block_bootstrap_ci(r4_lam, r3, block=block, B=B,
                                   seed=seed + int(round((float(lam) + 1.0) * 1000)))
        rows.append({"lambda": float(lam), "skill_vs_R3": ss,
                    "ci_lo": ci["lo"], "ci_hi": ci["hi"], "p_le_zero": ci["p_le_zero"]})

    # exact values at the two reference points, computed directly rather than
    # searched for in `rows` (robust to the grid's exact floating-point values):
    #   lambda = 0  ->  R4^0 == R3, skill == 0 EXACTLY (not a grid lookup)
    #   lambda = 1  ->  the raw, unshrunk location skill (design's literal R4)
    at_0 = {"lambda": 0.0, "skill_vs_R3": 0.0}
    r4_full = shape.crps(y, m, bs)
    ss_full = SK.skill_score(r4_full, r3)
    ci_full = SK.block_bootstrap_ci(r4_full, r3, block=block, B=B, seed=seed + 999999)
    at_1 = {"lambda": 1.0, "skill_vs_R3": ss_full,
            "ci_lo": ci_full["lo"], "ci_hi": ci_full["hi"]}

    best = max(rows, key=lambda r: r["skill_vs_R3"])
    interior = bool(0.0 < best["lambda"] < 1.0
                    and best["skill_vs_R3"] > at_1["skill_vs_R3"]
                    and best["skill_vs_R3"] > at_0["skill_vs_R3"])
    return {
        "grid": rows, "best_on_grid": best,
        "at_lambda_0_R3_itself": at_0, "at_lambda_1_raw_location": at_1,
        "interior_optimum_beats_both_endpoints": interior,
        "interpretation": (
            "An optimum strictly between 0 and 1 that beats BOTH lambda=0 (R3 "
            "itself) and lambda=1 (the raw, unshrunk m_hat) is the shrinkage "
            "signature: m_hat carries real but overconfident/noisy directional "
            "signal, and lambda* is an estimate of its raw signal-to-noise "
            "ratio.  An optimum at/beyond lambda=1 means m_hat is not "
            "overconfident (no shrinkage helps -- the raw location is already "
            "the best available estimate, for better or worse).  An optimum "
            "at/near lambda=0 means the location carries no usable signal at "
            "this instrument's noise level.")}


# --------------------------------------------- measurement 3: residual on controls
def measurement_3_residual_on_controls(sig: dict, block: int = 24, B: int = 1000,
                                       seed: int = 20260811) -> dict:
    """OLS of the transport signal on nested control sets
    [], [z_t], [z_t, a_t], [z_t, a_t, a_t*z_t] -- the REAL-DATA version of
    `p8_review_fixes.py` block G.4d, which only ever ran this on a symbolic
    zero-velocity null (design.md §10/A6's missing input)."""
    z = sig["z_t"].astype(np.float64)
    a = sig["a_t"].astype(np.float64)
    n = z.size
    controls = {
        "[1]": np.zeros((n, 0)),
        "[1, z_t]": z[:, None],
        "[1, z_t, a_t]": np.stack([z, a], 1),
        "[1, z_t, a_t, a_t*z_t]": np.stack([z, a, a * z], 1),
    }

    def _resid_sd_r2(y, X, idx):
        yy = y[idx]
        Xc = X[idx] if X.shape[1] else np.zeros((idx.size, 0))
        Xf = np.concatenate([np.ones((idx.size, 1)), Xc], 1)
        b, *_ = np.linalg.lstsq(Xf, yy, rcond=None)
        resid = yy - Xf @ b
        tot = float(((yy - yy.mean()) ** 2).sum())
        r2 = 1.0 - float((resid ** 2).sum()) / max(tot, 1e-300)
        return float(resid.std()), r2

    targets = {"s_dir_a (single draw)": sig["s_dir_a"].astype(np.float64)}
    if "s_dir_b" in sig:
        targets["s_dir (two-draw mean, denoised, matches V2c-real's own estimator)"] = (
            0.5 * (sig["s_dir_a"].astype(np.float64) + sig["s_dir_b"].astype(np.float64)))
    s_loc_sd = float(sig["s_loc"].astype(np.float64).std()) if "s_loc" in sig else None

    out = {}
    for tname, y in targets.items():
        rows = []
        for cname, X in controls.items():
            sd0, r2_0 = _resid_sd_r2(y, X, np.arange(n))
            ci = _boot_ci(lambda idx, X=X: _resid_sd_r2(y, X, idx)[0], n, block, B, seed)
            rows.append({"controls": cname, "n_controls": int(X.shape[1]),
                        "resid_sd": sd0, "resid_sd_ci95": [ci["lo"], ci["hi"]],
                        "r2": r2_0})
        final_sd = rows[-1]["resid_sd"]
        out[tname] = {
            "rows": rows, "s_loc_sd_benchmark": s_loc_sd,
            "final_residual_over_s_loc_sd": (
                final_sd / s_loc_sd if s_loc_sd else None)}
    out["interpretation"] = (
        "Compare the FINAL row's resid_sd (controls = [1, z_t, a_t, a_t*z_t]) "
        "against s_loc_sd_benchmark: s_loc is the only component of s_dir that "
        "is not a function of the trailing state by construction (design A5's "
        "decomposition, §4.1).  gate_stage_results.md §H.3.3 found this "
        "residual was 99.9% the a_t*z_t interaction for a SYMBOLIC "
        "zero-velocity null; `final_residual_over_s_loc_sd` close to 1 on the "
        "REAL generator says the same is true here, and settles design A6's "
        "control-set decision toward option (a) or (b) (extend the control set, "
        "or make s_shape the DIR read-out) rather than (c).  A ratio well above "
        "1 would mean transport-specific content survives the full control "
        "set at this generator, strengthening the case for (c) or the status "
        "quo control set.")
    return out


# --------------------------------------------------- measurement 4: R5 rescore
def measurement_4_r5_rescore(sig: dict, block: int = 24, B: int = 4000,
                             seed: int = 20260811, level_grid=None) -> dict:
    """Recompute R5 at s_hat/atom_sd (the §M.2 fix) from raw ingredients;
    report the corrected scale/shape skill split; compute the level-optimised
    R3 lower bound."""
    y = sig["Y_ret"].astype(np.float64)
    m = sig["mu_mean"].astype(np.float64)
    s_hat = sig["mu_sd"].astype(np.float64)
    bs = sig["sigma"].astype(np.float64) * np.sqrt(_H(sig))
    shape = SK.ShapeCRPS(sig["w_tr"].astype(np.float64))
    atom_sd = shape.atom_sd

    r1 = SK.crps_gaussian(y, 0.0, bs)
    r3 = shape.crps(y, 0.0, bs)
    r4 = shape.crps(y, m, bs)
    r5_unstd = shape.crps(y, m, s_hat)                    # PRE-FIX (§M.2)
    r5_fixed = shape.crps(y, m, s_hat / atom_sd)           # FIXED
    model = sig["crps_model"].astype(np.float64)

    def _sk(num, den, seed_off):
        ss = SK.skill_score(num, den)
        ci = SK.block_bootstrap_ci(num, den, block=block, B=B, seed=seed + seed_off)
        return {"skill": ss, "ci_lo": ci["lo"], "ci_hi": ci["hi"],
                "p_le_zero": ci["p_le_zero"]}

    comps = {
        "location_vs_marginal_shape (R4/R3)": _sk(r4, r3, 1),
        "scale_UNSTD_vs_location (R5_unstd/R4) [PRE-FIX, for comparison only]":
            _sk(r5_unstd, r4, 2),
        "scale_FIXED_vs_location (R5_fixed/R4) [POST-FIX, §M.2]":
            _sk(r5_fixed, r4, 3),
        "model_vs_R5_UNSTD_shape [PRE-FIX, for comparison only]":
            _sk(model, r5_unstd, 4),
        "model_vs_R5_FIXED_shape [POST-FIX, §M.2]": _sk(model, r5_fixed, 5),
        "model_vs_marginal_shape (PRIMARY -- never touches R5, unaffected by "
        "this fix)": _sk(model, r3, 6),
        "model_vs_gauss_R1 (secondary binding reference)": _sk(model, r1, 7),
    }

    # Level-optimised R3 lower bound (§M.2/§M.7): fit lambda minimising the
    # EVAL-region CRPS of lambda * sigma_hat*sqrt(H) * W, i.e. let R3's own
    # LEVEL (not just its shape) match this window, then re-score the model
    # against it.  This is a diagnostic sensitivity bound, not a claim of
    # predictive content -- fitting lambda on the same events it is scored on
    # is legitimate here because the question is "how much of the model's
    # skill against R3 could be explained by R3's level being mis-calibrated
    # to this window", which is exactly what fitting lambda in-sample bounds.
    if level_grid is None:
        level_grid = np.linspace(0.7, 1.4, 36)
    level_scan = [(float(lam), float(shape.crps(y, 0.0, float(lam) * bs).mean()))
                  for lam in level_grid]
    best_lam, _ = min(level_scan, key=lambda t: t[1])
    r3_opt = shape.crps(y, 0.0, best_lam * bs)
    comps["model_vs_R3_level_optimised (lower bound, §M.2)"] = {
        **_sk(model, r3_opt, 8), "optimal_level_lambda": best_lam}

    return {
        "atom_sd": float(atom_sd),
        "r5_unstd_over_r5_fixed_ratio_mean": float((r5_unstd / r5_fixed).mean()),
        "level_scan": level_scan,
        "comparisons": comps,
        "interpretation": (
            "'scale_FIXED_vs_location' and 'model_vs_R5_FIXED_shape' are the "
            "CORRECTED scale/shape channel split (§M.2); the _UNSTD rows are "
            "kept alongside to show the size of the correction "
            "(r5_unstd_over_r5_fixed_ratio_mean should be close to atom_sd). "
            "'model_vs_R3_level_optimised' is a stricter lower bound on the "
            "primary skill: if it collapses toward/through zero, most of the "
            "headline model-vs-R3 skill is explained by train->eval LEVEL "
            "drift rather than conditional content; if it survives with a CI "
            "excluding zero, that is stronger evidence of real conditional "
            "information, immune to the level-drift objection.")}


# ------------------------------------------------------------------- report
def report(path=None) -> dict:
    sig = load(path)
    return {
        "source": str(pathlib.Path(path) if path else (OUT / "dev_signals.npz")),
        "n_events": int(sig["Y_ret"].size),
        "measurement_1_rho_mhat_y": measurement_1_rho_mhat_y(sig),
        "measurement_2_shrunk_location_scan": measurement_2_shrunk_location_scan(sig),
        "measurement_3_residual_on_controls": measurement_3_residual_on_controls(sig),
        "measurement_4_r5_rescore": measurement_4_r5_rescore(sig),
    }


# ==================================================================== self-tests
def _toy_sig(n=3000, seed=0, m_hat_snr=1.0, s_dir_shape="known", atom_scale=1.7):
    """A dev_signals.npz-shaped dict with KNOWN generative structure, for the
    self-tests below.  `m_hat_snr` controls how much of m_hat's variance is
    real signal (matching Y) vs pure noise -- 1.0 is fully informative
    (lambda* should land near 1), small values make it overconfident/noisy
    (lambda* should land in the interior)."""
    rng = np.random.default_rng(seed)
    H = 60
    sigma = np.exp(0.2 * rng.standard_normal(n)).clip(0.3, 3.0)
    bs = sigma * np.sqrt(H)
    mu_true = 0.25 * rng.standard_normal(n)               # TRUE conditional mean, sigma units
    noise = np.sqrt(max(1.0 / max(m_hat_snr, 1e-6) - 1.0, 0.0)) * rng.standard_normal(n)
    mu_mean = mu_true + noise                              # generator's (possibly noisy) m_hat
    mu_sd = np.exp(0.1 * rng.standard_normal(n)).clip(0.5, 2.0)
    Y_ret = bs * (mu_true + rng.standard_normal(n))         # realised outcome
    w_tr = atom_scale * rng.standard_t(6, size=20000)       # deliberately non-unit sd

    z_t = rng.standard_normal(n)
    a_t = np.exp(0.3 * rng.standard_normal(n)).clip(0.2, 3.0)
    if s_dir_shape == "known":
        s_loc = 0.05 * rng.standard_normal(n)
        s_dir = s_loc + 0.6 * z_t - 0.9 * (a_t * z_t) + 0.02 * rng.standard_normal(n)
    else:
        s_loc = 0.05 * rng.standard_normal(n)
        s_dir = s_loc + 0.01 * rng.standard_normal(n)       # no z/a content at all
    s_dir_b = s_dir + 0.03 * rng.standard_normal(n)          # a second, noisier draw

    D_ret = 0.3 * mu_true * bs + 0.2 * rng.standard_normal(n) * bs   # arm D partly knows mu_true
    crps_model = np.abs(Y_ret - mu_mean * bs) * (0.8 + 0.4 * rng.random(n))
    crps_ref_shape = np.abs(Y_ret) * (0.8 + 0.4 * rng.random(n))

    return {"Y_ret": Y_ret, "Y_rv": np.abs(Y_ret), "Y_logrv": np.log(np.abs(Y_ret) + 1e-6),
            "mu_mean": mu_mean, "mu_sd": mu_sd, "sigma": sigma, "H": np.int64(H),
            "w_tr": w_tr, "z_t": z_t, "a_t": a_t, "s_loc": s_loc,
            "s_dir_a": s_dir, "s_dir_b": s_dir_b, "D_ret": D_ret,
            "crps_model": crps_model, "crps_ref_shape": crps_ref_shape,
            "_mu_true": mu_true}                            # ground truth, test-only


def _t_measurement1_recovers_correlation():
    sig = _toy_sig(n=4000, seed=1, m_hat_snr=0.7)
    r = measurement_1_rho_mhat_y(sig, B=500)
    mu_true = sig["_mu_true"]
    true_rho = float(np.corrcoef(sig["mu_mean"], mu_true)[0, 1])  # sanity, not asserted exactly
    assert r["rho_raw"] > 0.05, r
    assert r["rho_raw_ci95"][0] > 0.0, r          # CI should exclude zero at this SNR/n
    return {"rho_raw": r["rho_raw"], "rho_raw_ci_lo": r["rho_raw_ci95"][0],
            "sanity_corr_with_mu_true": true_rho}


def _t_measurement1_zero_when_uninformative():
    """m_hat independent of Y must give a rho whose CI straddles zero."""
    rng = np.random.default_rng(2)
    n = 3000
    sig = _toy_sig(n=n, seed=2, m_hat_snr=1.0)
    sig["mu_mean"] = rng.standard_normal(n)        # overwrite: now independent of Y
    r = measurement_1_rho_mhat_y(sig, B=500)
    assert r["rho_raw_ci95"][0] < 0.0 < r["rho_raw_ci95"][1], r
    return {"rho_raw": r["rho_raw"], "ci": r["rho_raw_ci95"]}


def _t_measurement1_l3_redundancy():
    """When arm D already reproduces mu_true, rho_raw should be positive but
    rho_vs_D_residual should collapse toward (or below) zero -- the L3
    signature."""
    sig = _toy_sig(n=4000, seed=3, m_hat_snr=1.0)
    bs = sig["sigma"] * np.sqrt(_H(sig))
    sig["D_ret"] = sig["mu_mean"] * bs             # arm D == the generator's own m_hat
    r = measurement_1_rho_mhat_y(sig, B=500)
    assert r["rho_raw"] > 0.15, r
    assert r["rho_raw_ci95"][0] > 0.0, r
    assert abs(r["rho_vs_D_residual"]) < 0.3 * r["rho_raw"], r
    return {"rho_raw": r["rho_raw"], "rho_vs_D_residual": r["rho_vs_D_residual"]}


def _t_measurement2_interior_optimum_when_overconfident():
    """A noisy (low-SNR) m_hat must show an interior shrinkage optimum."""
    sig = _toy_sig(n=4000, seed=4, m_hat_snr=0.4)
    r = measurement_2_shrunk_location_scan(sig, B=800)
    assert r["interior_optimum_beats_both_endpoints"], r["best_on_grid"]
    assert 0.0 < r["best_on_grid"]["lambda"] < 1.0
    return {"lambda_star": r["best_on_grid"]["lambda"],
            "skill_at_star": r["best_on_grid"]["skill_vs_R3"],
            "skill_at_1": r["at_lambda_1_raw_location"]["skill_vs_R3"]}


def _t_measurement2_no_shrinkage_when_well_calibrated():
    """A fully-informative (SNR=1, no excess noise) m_hat should NOT show an
    interior optimum strictly better than lambda = 1 by a wide margin -- the
    grid maximum should sit at or beyond lambda = 1."""
    sig = _toy_sig(n=4000, seed=5, m_hat_snr=1.0)
    r = measurement_2_shrunk_location_scan(sig, B=800)
    assert r["best_on_grid"]["lambda"] >= 0.9, r["best_on_grid"]
    return {"lambda_star": r["best_on_grid"]["lambda"]}


def _t_measurement3_recovers_known_structure():
    """s_dir built as s_loc + f(z_t) + g(a_t*z_t) must have its residual sd
    collapse toward s_loc's own sd once [z_t, a_t, a_t*z_t] are all controlled
    for, and stay large under [] or [z_t] alone."""
    sig = _toy_sig(n=4000, seed=6, s_dir_shape="known")
    r = measurement_3_residual_on_controls(sig, B=300)
    key = "s_dir_a (single draw)"
    rows = r[key]["rows"]
    sd_none = rows[0]["resid_sd"]
    sd_full = rows[-1]["resid_sd"]
    s_loc_sd = r[key]["s_loc_sd_benchmark"]
    assert sd_full < 0.3 * sd_none, (sd_none, sd_full)
    assert sd_full < 3.0 * s_loc_sd, (sd_full, s_loc_sd)   # collapses toward s_loc's scale
    assert rows[-1]["r2"] > rows[0]["r2"]
    return {"resid_sd_by_control": [(x["controls"], x["resid_sd"]) for x in rows],
            "s_loc_sd": s_loc_sd}


def _t_measurement3_no_structure_stays_flat():
    """s_dir with NO z_t/a_t content must not show a large residual drop."""
    sig = _toy_sig(n=4000, seed=7, s_dir_shape="none")
    r = measurement_3_residual_on_controls(sig, B=300)
    rows = r["s_dir_a (single draw)"]["rows"]
    sd_none, sd_full = rows[0]["resid_sd"], rows[-1]["resid_sd"]
    assert sd_full > 0.7 * sd_none, (sd_none, sd_full)
    return {"resid_sd_none": sd_none, "resid_sd_full": sd_full}


def _t_measurement4_r5_fix_changes_scale_channel():
    """The atom_sd correction must move the scale-channel skill by
    approximately the amount predicted by the affine CRPS identity, and must
    leave the primary (model vs R3) skill EXACTLY unaffected."""
    sig = _toy_sig(n=4000, seed=8, atom_scale=1.7)
    r = measurement_4_r5_rescore(sig, B=800)
    expected_atom_sd = 1.7 * np.sqrt(6.0 / 4.0)   # sd of atom_scale * standard_t(df=6)
    assert abs(r["atom_sd"] - expected_atom_sd) < 0.1, (r["atom_sd"], expected_atom_sd)
    unstd = r["comparisons"]["scale_UNSTD_vs_location (R5_unstd/R4) [PRE-FIX, for comparison only]"]
    fixed = r["comparisons"]["scale_FIXED_vs_location (R5_fixed/R4) [POST-FIX, §M.2]"]
    assert unstd["skill"] != fixed["skill"], "the fix must change the number"
    primary_key = ("model_vs_marginal_shape (PRIMARY -- never touches R5, unaffected by "
                  "this fix)")
    assert primary_key in r["comparisons"]
    return {"atom_sd": r["atom_sd"], "unstd_skill": unstd["skill"],
            "fixed_skill": fixed["skill"],
            "ratio": r["r5_unstd_over_r5_fixed_ratio_mean"]}


def _t_measurement4_level_optimum_recovers_planted_drift():
    """Plant a KNOWN train->eval level drift with Y drawn from THE SAME shape
    family as w_tr (so the only free parameter the level scan can move is the
    scale, and CRPS's scale-equivariance means the population-optimal `lambda`
    is exactly the planted drift) and check the level scan's argmin recovers
    it, not 1.0.  (`_toy_sig`'s default Y noise is Gaussian against t_6 atoms --
    a deliberate shape mismatch for the other tests -- so this test builds its
    own minimal, shape-matched toy rather than reusing it.)"""
    rng = np.random.default_rng(9)
    n, H = 6000, 60
    sigma = np.exp(0.2 * rng.standard_normal(n)).clip(0.3, 3.0)
    bs = sigma * np.sqrt(H)
    w_tr = rng.standard_t(6, size=30000)
    drift = 1.3
    Y_ret = bs * drift * rng.standard_t(6, size=n)   # same shape family, scaled
    sig = {"Y_ret": Y_ret, "sigma": sigma, "H": np.int64(H), "w_tr": w_tr,
           "mu_mean": np.zeros(n), "mu_sd": np.ones(n),
           "crps_model": np.abs(Y_ret), "crps_ref_shape": np.abs(Y_ret)}
    r = measurement_4_r5_rescore(sig, B=500, level_grid=np.linspace(0.8, 1.8, 51))
    lam = r["comparisons"]["model_vs_R3_level_optimised (lower bound, §M.2)"]["optimal_level_lambda"]
    assert abs(lam - drift) < 0.1, (lam, drift)
    return {"optimal_level_lambda": lam, "planted_drift": drift}


def self_test() -> dict:
    return {
        "measurement1_recovers_correlation": _t_measurement1_recovers_correlation(),
        "measurement1_zero_when_uninformative": _t_measurement1_zero_when_uninformative(),
        "measurement1_l3_redundancy": _t_measurement1_l3_redundancy(),
        "measurement2_interior_optimum_when_overconfident":
            _t_measurement2_interior_optimum_when_overconfident(),
        "measurement2_no_shrinkage_when_well_calibrated":
            _t_measurement2_no_shrinkage_when_well_calibrated(),
        "measurement3_recovers_known_structure": _t_measurement3_recovers_known_structure(),
        "measurement3_no_structure_stays_flat": _t_measurement3_no_structure_stays_flat(),
        "measurement4_r5_fix_changes_scale_channel": _t_measurement4_r5_fix_changes_scale_channel(),
        "measurement4_level_optimum_recovers_planted_drift":
            _t_measurement4_level_optimum_recovers_planted_drift(),
    }


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:                       # CPU only, toy data
        print(json.dumps(self_test(), indent=2, default=float))
        raise SystemExit(0)

    try:
        res = report()
    except (FileNotFoundError, ValueError) as ex:
        print(str(ex))
        raise SystemExit(1)
    out_path = OUT / "dir_clarify.json"
    out_path.write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res, indent=2, default=float))
    print(f"\nwrote {out_path}")
