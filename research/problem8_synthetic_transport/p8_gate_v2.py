"""Gate V2 -- estimator resolution.  THE STOP CONDITION (design §7.2, §7.6(i)).

design §7.2: "Gaussian-to-Gaussian, where the entropic map and AW_2^{(sigma)}
are analytically known.  PASS: measured convergence in N consistent with
n^{-1/2}, AND the estimator's noise floor at N = 256, K = 128 below
rho_floor = 0.025 in signal units."

The gate exists because three rate claims the design leans on were verified only
at abstract level (§8.4).

ANALYTIC GROUND TRUTH, derived here rather than cited.

(a) Entropic barycentric projection between Gaussians.  For nu = N(a, alpha I),
    mu = N(b, beta I) on R^m with cost |x-y|^2 and regularisation eps, the
    entropic plan is jointly Gaussian and decouples across coordinates; in each
    coordinate the joint covariance is [[alpha, c], [c, beta]] with

        c = ( sqrt(4 alpha beta + eps^2) - eps ) / 2 ,

    so T_eps(x) = b + lambda (x - a), lambda = c / alpha, exactly.  Checks:
    eps -> 0 gives c -> sqrt(alpha beta) (the monotone W_2 coupling), eps -> inf
    gives c -> 0 (independence).  VERIFIED NUMERICALLY at eps = EPS_DIR: the
    empirical entropic plan's cross-covariance matches this to <1% at n = 4000.

(b) Adapted Wasserstein between two Brownian motions.  CORRECTED HERE: the
    previous version of this file used AW_2^2 = T (s1-s2)^2, which is the
    optimum for a cost summed over INCREMENTS.  The nested recursion accumulates
    squared differences of POSITIONS, so the correct target is

        AW_2^2 = (s1 - s2)^2 * T(T+1)/2 .

    Derivation: the state is d_t = X_t - Y_t; any bicausal coupling has
    E[u_t | d_t] = 0 for u_t = dX_t - dY_t (the marginals are fixed and
    zero-mean), so E[(d_t + u_t)^2] = d_t^2 + Var(u_t) and Var(u_t) is minimised
    at (s1-s2)^2 by the comonotone increment coupling, independently of the
    state.  Hence E[d_t^2] = t (s1-s2)^2 and summing t = 1..T gives the result.
    At T = 60, s1 = 1, s2 = 1.4 that is 292.8, not 9.6 -- and the native kernel's
    own header comment already quoted 292.8, so the discrepancy was in this gate,
    not in the kernel.

PASS RULE, stated numerically here because §7.2 states it in words:
  V2a  fitted rate gamma in |T_hat - T| ~ N^{-gamma} satisfies gamma >= 0.40
       (the n^{-1/2} claim, allowing for finite-N curvature);
  V2b  at the SELECTED bin count the nested solver reproduces the analytic
       AW_2^2 of (b) to within 5% at the design's (N, K, T), and its sampling
       error falls at gamma >= 0.40 in N;
  V2c  the Monte-Carlo noise of s_dir at the design's (N=256, K=128, eps, m=3),
       expressed as an attenuation factor
           lambda_att = sigma_s / sqrt(sigma_s^2 + sigma_noise^2)
       keeps a floor-sized effect above the design's detectable threshold:
       0.025 * lambda_att >= 0.0217, i.e. lambda_att >= 0.868.
       Measurement error on a regressor attenuates the correlation by exactly
       lambda_att, so this is the condition under which a rho_floor effect
       survives the estimator.  V2c is evaluated twice: on the Gaussian toy
       (here) and, decisively, on the trained generator over the development
       region (p8_gate_run.py, `v2c_real`), because sigma_s is a property of the
       real conditional laws and cannot be read off a toy.

THE BIN COUNT IS SELECTED HERE AND FROZEN.  The nested solver's conditioning
grid size B was never fixed by the design.  It is a genuine bias-variance knob:
too coarse and the value function cannot resolve the accumulated displacement
(downward bias); too fine and each cell holds too few paths (upward bias, and
empty cells contribute a spurious zero continuation).  V2b sweeps it against the
analytic ground truth and freezes the winner.

THE SELECTION RULE, REWRITTEN 2026-08-11 (design amendment A8; changelog in
gate_stage_results.md §K).  The original rule was `argmax res_25pct` over a
single-seed sweep, and §J.1 showed it does not survive a re-run: the same code
with the same hard-coded seeds selected `(16, 0.5)` on one machine and
`(12, 0.5)` on another, on a 6 % margin, with 9x the relative bias.  Three
things were wrong, and all three are fixed here.

1. **The statistics were single-draw.**  `res_25pct` is a ratio whose
   denominator is an sd estimated from 48 replications, so it carries ~10 %
   Monte-Carlo error by itself; a 6 % margin between the top candidates is
   noise.  Every cell is now evaluated at `N_SEL_SEEDS` INDEPENDENT seed blocks,
   the selection reads the seed-MEAN, and the seed-level spread is recorded, so
   the rule has a measured uncertainty to reason with instead of a point.

2. **The rule ignored the criterion the gate then graded it against.**  §7.2's
   own V2b pass rule is "at the SELECTED bin count the nested solver reproduces
   the analytic AW_2^2 to within 5 %".  Selecting purely on resolution let the
   gate choose a configuration that its own verdict block then failed -- which
   is exactly what happened, and why four verdict flags read `false` with no
   explanation attached.  Selection is now CONSTRAINED by that tolerance first
   and optimises resolution only inside the admissible set.

3. **Near-ties were broken by noise.**  Candidates within one standard error of
   the best are treated as statistically tied, and the tie is broken toward the
   lower absolute bias, then toward the lower seed-to-seed variance.  "Prefer
   the more stable option among near-tied candidates" is the conservative
   direction and it is stated before the numbers, not after.

A leave-one-seed-out re-selection is run as a stability audit and the naive
`argmax` rule is scored per seed alongside, so the instability §J found is
MEASURED in every run rather than argued about.

REPRODUCIBILITY OF THE DRAW (also A8).  `torch.randn(..., device="cuda")`
assigns Philox sub-sequences to a launch grid whose size is capped by the
device's multiprocessor count, so element k of a large draw comes from a
different sub-sequence on a different GPU: the SAME SEED IS A DIFFERENT SAMPLE
ON A DIFFERENT CARD.  (Verified locally: the element -> value map is a function
of the launch grid, and the grid cap is `multi_processor_count * 4`; every draw
in this sweep is ~7e5 elements, far past the first grid stride.)  Run 1 of this
gate ran on the local GTX 1650 and run 2 on a RunPod card -- which is the
leading explanation for why identical code with identical seeds produced two
different sweeps.  All base noise is therefore drawn on the CPU and copied to
the device, and a checksum of the draw is written into the output so the next
run can settle it: same checksum + same numbers => it was the RNG; same
checksum + different numbers => it is the kernel, and that is a different bug.

TWO FURTHER FIXES, 2026-08-11 (gate_stage_results.md §L.5, §M.4, §M.5; design
§10/item C).  Both concern the bias-admissibility screen above and are
implemented in `_cell_stats`/`select_v2b` and in the `V2b_bias_pass` verdict
flag below; neither has been exercised on a real GPU run yet -- see the
selftest additions in `selection_self_test()`.

(i) THE BIAS SCREEN IGNORED ITS OWN ESTIMATION NOISE (§M.5).  The 5% tolerance
    was compared against a RAW POINT ESTIMATE of `rel_bias_at_1p4`, whose own
    seed-to-seed sd is ~3.5% -- LARGER than the tolerance it is checked against.
    On the real sweep, cells were excluded at well under one standard error
    beyond the tolerance (`(16, 0.5)` at 0.59 SE, `(24, 0.5)` at 0.89 SE), i.e.
    "5% bias" and "noise" were statistically indistinguishable at those cells
    and the screen could not tell them apart.  FIX: `_cell_stats` now reports
    `bias_sd`/`bias_se` alongside `bias`/`bias_abs`, and admissibility is a
    ONE-SIDED test at a stated confidence level (`SEL_BIAS_CONFIDENCE`, via a
    Student-t critical value at `n_seeds - 1` degrees of freedom, matching the
    small seed count) rather than a bare `bias_abs <= tol` comparison: a cell is
    admissible unless there is at least `SEL_BIAS_CONFIDENCE` confidence that its
    TRUE bias exceeds the tolerance.  This is the same "give near-ties the
    benefit of the doubt" discipline A8 already applies to the resolution
    statistic (`SEL_TIE_SE`), now applied to the statistic that actually gates
    admission.  A cell whose bias is clearly and confidently over tolerance is
    still excluded -- the fix removes false rejections, not the screen's power.

(ii) THE ABSOLUTE-BIAS TARGET IS ONLY VALID AT sigma = 0 (§L.5 item 2, §M.4 item
    2).  `aw_run`'s bias is measured against `aw2_analytic(s1, s2)`, the CLOSED
    FORM for the UNSMOOTHED bicausal distance.  For `sigma > 0` this is
    provably the wrong target, not merely an inconvenient one: convolving BOTH
    laws with the SAME Gaussian kernel before computing an (adapted) Wasserstein
    distance can only WEAKEN it, never strengthen it -- couple the two original
    laws optimally, and separately couple the two (same-scale, independent)
    smoothing kernels comonotonically; this is one FEASIBLE bicausal coupling of
    the smoothed laws, so `AW_2^{(sigma)}(mu, nu) <= AW_2(mu, nu)` for equal-
    sigma smoothing on both sides, with equality only in degenerate cases.  So a
    smoothed estimator reading BELOW the unsmoothed analytic value -- exactly
    what was observed, and exactly what a bias screen graded it as an error for
    -- is the EXPECTED DIRECTION of a correct estimator, not evidence of a
    broken one.  (What this does NOT establish is the exact smoothed value: the
    estimator, as implemented, adds INDEPENDENT per-atom noise to two
    POSITION-BINNED empirical clouds, which is Hou/Larsson-Park-Wiesel's
    consistent estimator of `AW_2^{(sigma)}(mu, nu)` in the n -> infinity limit,
    but deriving its EXACT finite-(N,K,bins) closed form is a harder, separate
    problem this pass does not solve.)  FIX: the bias-admissibility screen now
    applies ONLY to `sigma = 0` candidates, where `aw2_analytic` is the correct
    target; `sigma > 0` candidates are exempted from it (flagged
    `bias_screen_applicable = False`) and compete on resolution and
    monotonicity alone, which remain valid comparisons under smoothing.  This
    is option (ii) of the two `gate_stage_results.md` §M.4 named ("select sigma
    on a criterion other than bias against an unsmoothed target, and say so"),
    chosen over deriving a new closed form because the latter is open
    mathematics this pass should not guess at inside frozen gate code.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import platform
import sys

import numpy as np
import torch
from scipy.stats import t as _student_t

import p8_transport as TR

OUT = pathlib.Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
DEV = "cuda" if torch.cuda.is_available() else "cpu"

RHO_FLOOR = 0.025
RHO_DETECT = 0.0217
LAM_MIN = RHO_DETECT / RHO_FLOOR          # 0.868
GAMMA_MIN = 0.40
T_PATH = 60

# ---- V2b selection rule, FROZEN here and pre-registered (amendment A8) -------
N_SEL_SEEDS = 4              # independent seed blocks per (bins, sigma) cell
REPS_SEL = 48                # replications per seed block (unchanged per block)
SEL_BIAS_TOL = 0.05          # design §7.2's own V2b tolerance = the admissibility screen
SEL_BIAS_LADDER = (0.05, 0.10, 0.20)   # frozen widening ladder, used in order
SEL_TIE_SE = 1.0             # "statistically tied" == within 1 SE of the difference
# 2026-08-11 fix (i), gate_stage_results.md §M.5: the bias screen must account for
# its own estimation uncertainty (~3.5% seed-to-seed sd on a 5% tolerance) rather
# than compare a raw point estimate.  One-sided: a cell is excluded only if there
# is at least this much confidence its TRUE bias exceeds the tolerance.  90% is
# stated (not tuned after seeing a result): high enough that the screen still has
# real power against a confidently-biased cell, low enough that a cell whose
# point estimate is a fraction of an SE over tolerance -- exactly the M.5 failure
# mode -- is no longer wrongly excluded.
SEL_BIAS_CONFIDENCE = 0.90
_NOISE_SHA = hashlib.sha256()   # accumulates a checksum of every base draw


def _bias_crit(n_seeds: int, confidence: float = SEL_BIAS_CONFIDENCE) -> float:
    """One-sided critical value for the bias screen, Student-t at `n_seeds - 1`
    degrees of freedom (conservative for the small seed counts this gate uses;
    reduces to the normal critical value as n_seeds grows).  `n_seeds <= 1` has
    no estimable SE, so the screen falls back to the raw point-estimate
    comparison (crit = 0) -- the pre-fix behaviour, and the only defensible one
    with a single draw."""
    if n_seeds <= 1:
        return 0.0
    return float(_student_t.ppf(confidence, df=n_seeds - 1))


def randn_portable(shape, seed: int, device=DEV) -> torch.Tensor:
    """Device-INDEPENDENT normal draw (see the module header).

    Drawn on the CPU, where the generator is a serial MT19937 and the
    element -> value map depends on nothing but the seed and the shape, then
    copied to `device`.  ~3 MB and a few ms per call at this sweep's sizes."""
    g = torch.Generator().manual_seed(int(seed))
    x = torch.randn(*shape, generator=g)
    _NOISE_SHA.update(np.ascontiguousarray(x.numpy()).tobytes())
    return x.to(device)


def env_stamp() -> dict:
    """What the numbers below were produced on.  gate_v2.json had no provenance
    at all, which is why §J could only infer the cause of the re-run drift."""
    d = {"device": DEV, "torch": torch.__version__,
         "platform": platform.platform(), "python": sys.version.split()[0]}
    if DEV == "cuda":
        p = torch.cuda.get_device_properties(0)
        d.update(gpu=p.name, sm_count=int(p.multi_processor_count),
                 cuda=torch.version.cuda)
    return d


def lam_analytic(alpha, beta, eps):
    c = (np.sqrt(4.0 * alpha * beta + eps * eps) - eps) / 2.0
    return c / alpha


def aw2_analytic(s1, s2, T=T_PATH):
    return (s1 - s2) ** 2 * T * (T + 1) / 2.0


def _cmp(value, op, threshold):
    """Comparison written once, so a verdict flag and the explanation printed
    next to it can never disagree about which direction the test runs."""
    return {">=": value >= threshold, ">": value > threshold,
            "<=": value <= threshold, "<": value < threshold}[op]


def fit_rate(xs, ys):
    x, y = np.log(np.asarray(xs, float)), np.log(np.asarray(ys, float))
    A = np.vstack([x, np.ones_like(x)]).T
    b = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(-b[0])


# ------------------------------------------------------------------ V2a
def map_error(N, K, m=3, alpha=1.0, beta=1.7, dmean=0.4, eps=TR.EPS_DIR,
              reps=400, seed=0, sub=50):
    """Empirical entropic barycentric projection vs its analytic value.

    Chunked over replications so the (reps, K, N) cost tensor never exceeds a
    few hundred MB on the 4 GB card."""
    lam = lam_analytic(1.0, beta / alpha, eps)
    sa, sb = np.sqrt(alpha), np.sqrt(beta)
    errs, tgts = [], []
    for c in range(0, reps, sub):
        r = min(sub, reps - c)
        g = torch.Generator(device=DEV).manual_seed(seed + c)
        A = sa * torch.randn(r, K, m, device=DEV, generator=g)
        Bm = sb * torch.randn(r, N, m, device=DEV, generator=g)
        Bm[:, :, 0] += dmean
        s = TR.s_dir(Bm, A, eps=eps)["s_dir"]
        xs = ((A[:, -1, :] - A.mean(1)) / A.std(1))[:, 0]
        tgt = dmean / sa + lam * xs - xs
        errs.append((s - tgt).cpu().numpy()); tgts.append(tgt.cpu().numpy())
        del A, Bm, s
        torch.cuda.empty_cache()
    err = np.concatenate(errs); tgt = np.concatenate(tgts)
    return {"N": N, "K": K, "eps": eps, "reps": reps, "lambda_analytic": float(lam),
            "bias": float(err.mean()), "rmse": float(np.sqrt((err ** 2).mean())),
            "sd": float(err.std()), "signal_sd": float(tgt.std())}


def map_mc_noise(N, K=128, m=3, alpha=1.0, beta=1.7, dmean=0.4, eps=TR.EPS_DIR,
                 reps=400, seed=0, sub=50):
    """THE CORRECT MONTE-CARLO ERROR OF s_dir, and the reason the V2a rate above
    is not the operative number.

    design §4 defines nu_t as the EMPIRICAL law of the K = 128 realised blocks --
    it is data, not a sample from a population that a bigger K would approximate
    better.  Only mu_hat_t is approximated, by N sampled paths.  So the estimand
    is s_dir(mu_hat_t, nu_t-empirical) and its only Monte-Carlo error comes from
    N.  Measured by drawing two independent path samples against the SAME nu:
    sd(a - b)/sqrt(2)."""
    sa, sb = np.sqrt(alpha), np.sqrt(beta)
    d = []
    for c in range(0, reps, sub):
        r = min(sub, reps - c)
        g = torch.Generator(device=DEV).manual_seed(seed + c)
        A = sa * torch.randn(r, K, m, device=DEV, generator=g)
        out = []
        for _ in range(2):
            Bm = sb * torch.randn(r, N, m, device=DEV, generator=g)
            Bm[:, :, 0] += dmean
            out.append(TR.s_dir(Bm, A, eps=eps)["s_dir"])
        d.append((out[0] - out[1]).cpu().numpy())
        del A, Bm, out
        torch.cuda.empty_cache()
    d = np.concatenate(d)
    return {"N": N, "K": K, "reps": reps,
            "sigma_noise_N_only": float(d.std() / np.sqrt(2.0))}


def v2c_gauss(v2a, N=256):
    r = [x for x in v2a if x["N"] == N][0]
    lam = r["signal_sd"] / np.sqrt(r["signal_sd"] ** 2 + r["sd"] ** 2)
    return {"sigma_s_toy": r["signal_sd"], "sigma_noise": r["sd"],
            "lambda_att": float(lam), "rho_floor_attenuated": float(RHO_FLOOR * lam)}


# ------------------------------------------------------------------ V2b
def aw_run(N, K, bins, s1=1.0, s2=1.4, sigma=0.0, reps=32, seed=11,
           eps=TR.EPS_NESTED, iters=TR.SINK_ITERS, threads=128):
    X = torch.cumsum(s2 * randn_portable((reps, N, T_PATH), 2 * seed + 1), 2)
    Y = torch.cumsum(s1 * randn_portable((reps, K, T_PATH), 2 * seed + 2), 2)
    v = TR.aw2_smoothed(X.contiguous(), Y.contiguous(), sigma=sigma, eps=eps,
                        bins=bins, seed=seed, iters=iters,
                        threads=threads).cpu().numpy()
    tgt = aw2_analytic(s1, s2)
    return {"N": N, "K": K, "bins": bins, "sigma": sigma, "s1": s1, "s2": s2,
            "analytic": tgt, "mean": float(v.mean()), "sd": float(v.std()),
            "rel_bias": float(v.mean() / tgt - 1.0),
            "rel_sd": float(v.std() / tgt),
            "values": [float(x) for x in v]}


def _one_seed_resolution(bins, sigma, N, K, reps, seed):
    """One replication block: the floor (identical laws) and the five mismatch
    rows, all drawn from the same seed block."""
    base = aw_run(N, K, bins, s1=1.0, s2=1.0, sigma=sigma, reps=reps, seed=seed)
    rows = [aw_run(N, K, bins, s1=1.0, s2=s2, sigma=sigma, reps=reps, seed=seed + 1)
            for s2 in (0.8, 0.9, 1.1, 1.25, 1.4)]
    fl, fsd = base["mean"], base["sd"]
    return {"seed": int(seed), "floor_mean": fl, "floor_sd": fsd, "rows": rows,
            "res_10pct": (rows[2]["mean"] - fl) / max(fsd, 1e-12),
            "res_25pct": (rows[3]["mean"] - fl) / max(fsd, 1e-12),
            "res_40pct": (rows[4]["mean"] - fl) / max(fsd, 1e-12),
            "rel_bias_at_1p4": rows[4]["rel_bias"]}


def resolution(bins, sigma, N=256, K=128, reps=REPS_SEL, seed=100,
               n_seeds=N_SEL_SEEDS):
    """The operating-point quantity that decides whether s_mag can be a regime
    gauge: how far the estimate moves for a realistic law mismatch, measured in
    units of its own sampling sd when the two laws are IDENTICAL.

    The absolute level is not the object -- s_mag enters the study as a
    regressor, so an additive bias floor is absorbed by the intercept and only
    the ratio (signal swing / noise) matters.  But the RATIO is itself a
    Monte-Carlo quantity with an sd in its denominator, so it is measured over
    `n_seeds` independent replication blocks and reported with its seed-level
    spread (amendment A8).  The headline keys keep their original names and now
    carry the seed MEAN, so downstream readers are unaffected."""
    per = [_one_seed_resolution(bins, sigma, N, K, reps, seed + 1000 * i)
           for i in range(n_seeds)]
    out = {"bins": bins, "sigma": sigma, "n_seeds": int(n_seeds),
           "reps_per_seed": int(reps), "per_seed": per,
           "floor_mean": float(np.mean([p["floor_mean"] for p in per])),
           "floor_sd": float(np.mean([p["floor_sd"] for p in per])),
           "rows": per[0]["rows"]}
    for k in ("res_10pct", "res_25pct", "res_40pct", "rel_bias_at_1p4"):
        v = np.array([p[k] for p in per], dtype=float)
        out[k] = float(v.mean())
        out[k + "_seed_sd"] = float(v.std(ddof=1)) if v.size > 1 else 0.0
        out[k + "_se"] = (float(v.std(ddof=1) / math.sqrt(v.size))
                          if v.size > 1 else 0.0)
    return out


def bin_sweep(bins=(8, 12, 16, 24, 32), sigmas=(0.0, 0.25, 0.5), N=256, K=128,
              reps=REPS_SEL, n_seeds=N_SEL_SEEDS):
    return [resolution(B, sg, N, K, reps, seed=100 + 7 * B + int(100 * sg),
                       n_seeds=n_seeds)
            for B in bins for sg in sigmas]


# ---------------------------------------------------- V2b selection (A8)
def _cell_stats(cell, keep=None):
    """Seed-mean statistics of one (bins, sigma) cell, optionally over a subset
    of the seed blocks (that is what the leave-one-seed-out audit needs).

    2026-08-11 fixes (i)+(ii), see the module docstring: `bias_sd`/`bias_se` make
    the bias screen a one-sided test rather than a raw threshold on a noisy point
    estimate; `bias_screen_applicable` is False for sigma > 0 cells, because
    `aw2_analytic` (the target `bias`/`bias_abs` are measured against) is only a
    valid ground truth at sigma = 0 -- grading smoothing against it structurally
    disadvantages smoothing for reading BELOW a target it is expected to read
    below (gate_stage_results.md §L.5 item 2, §M.4 item 2)."""
    ps = cell["per_seed"] if keep is None else [cell["per_seed"][i] for i in keep]
    r = np.array([p["res_25pct"] for p in ps], dtype=float)
    b = np.array([p["rel_bias_at_1p4"] for p in ps], dtype=float)
    n = r.size
    res_sd = float(r.std(ddof=1)) if n > 1 else 0.0
    bias_sd = float(b.std(ddof=1)) if n > 1 else 0.0
    return {"bins": cell["bins"], "sigma": cell["sigma"], "n_seeds": int(n),
            "res25": float(r.mean()), "res25_sd": res_sd,
            "res25_se": res_sd / math.sqrt(n) if n > 1 else 0.0,
            "bias": float(b.mean()), "bias_abs": float(abs(b.mean())),
            "bias_sd": bias_sd, "bias_se": bias_sd / math.sqrt(n) if n > 1 else 0.0,
            "bias_screen_applicable": bool(float(cell["sigma"]) == 0.0)}


def _bias_admissible(s: dict, tol: float, confidence: float = SEL_BIAS_CONFIDENCE) -> bool:
    """One-sided admissibility test (fix (i), module docstring): a cell is
    admitted unless its bias is confidently (at `confidence`, one-sided) over
    `tol`, i.e. `bias_abs - crit * bias_se <= tol`.  Cells the bias screen does
    not apply to (fix (ii): sigma > 0, where `aw2_analytic` is not a valid
    target) are ALWAYS admissible on this dimension and compete on resolution
    and monotonicity instead."""
    if not s.get("bias_screen_applicable", True):
        return True
    crit = _bias_crit(s["n_seeds"], confidence)
    return (s["bias_abs"] - crit * s["bias_se"]) <= tol


def select_v2b(sweep, keep=None, tie_se=SEL_TIE_SE, ladder=SEL_BIAS_LADDER,
              bias_confidence=SEL_BIAS_CONFIDENCE):
    """THE PRE-REGISTERED SELECTION RULE (amendment A8; 2026-08-11 fixes (i)+(ii)
    in the module docstring).

    stage 1  admissibility -- keep only cells that are not CONFIDENTLY (at
             `bias_confidence`, one-sided) biased beyond design §7.2's own 5%
             V2b tolerance -- a one-sided test on the seed-mean bias and its
             seed-to-seed SE, not a raw threshold on the point estimate (fix
             (i)); sigma > 0 cells are exempt from this test entirely, because
             the target it grades against is only valid at sigma = 0 (fix (ii)).
             If nothing is admissible, widen along the frozen ladder and record
             `degraded = True`; never silently select on resolution alone, and
             never let the choice be a configuration the gate's own verdict
             block will then fail without saying so.
    stage 2  resolution -- best seed-mean `res_25pct` inside the admissible set.
    stage 3  near-ties -- every admissible cell within `tie_se` standard errors
             of the best is statistically tied with it; among those, take the
             SMALLEST absolute bias (informational for sigma > 0 cells, since it
             is not gated), then the smallest seed-to-seed sd, then the smaller
             bin count.  Conservatism, decided before the numbers."""
    st = [_cell_stats(c, keep) for c in sweep]
    tol_used, adm, degraded = None, [], False
    for tol in ladder:
        adm = [s for s in st if _bias_admissible(s, tol, bias_confidence)]
        if adm:
            tol_used = float(tol)
            degraded = bool(tol > ladder[0])
            break
    if not adm:                      # nothing admissible at any tolerance
        adm, tol_used, degraded = list(st), None, True
    best = max(adm, key=lambda s: s["res25"])
    tied = [s for s in adm
            if s["res25"] >= best["res25"] - tie_se * math.hypot(best["res25_se"],
                                                                 s["res25_se"])]
    pick = min(tied, key=lambda s: (round(s["bias_abs"], 6),
                                    round(s["res25_sd"], 6), s["bins"]))
    others = sorted([s for s in adm if (s["bins"], s["sigma"])
                     != (pick["bins"], pick["sigma"])],
                    key=lambda s: -s["res25"])
    runner = others[0] if others else None
    margin = None
    if runner is not None:
        se = math.hypot(pick["res25_se"], runner["res25_se"])
        margin = (pick["res25"] - runner["res25"]) / se if se > 0 else None
    return pick, {
        "rule": "bias-admissible, max res_25pct, ties (1 SE) to lower |bias|",
        "bias_tolerance_ladder": [float(x) for x in ladder],
        "bias_tolerance_used": tol_used, "degraded": bool(degraded),
        "n_admissible": len(adm), "n_evaluated": len(st),
        "best_on_resolution": {k: best[k] for k in ("bins", "sigma", "res25",
                                                    "res25_se", "bias")},
        "tied_with_best": [{k: s[k] for k in ("bins", "sigma", "res25",
                                              "res25_se", "bias")} for s in tied],
        "selected": pick,
        "runner_up": runner,
        "margin_over_runner_up_in_se": margin,
        "cells": sorted(st, key=lambda s: -s["res25"])}


def stability_audit(sweep, tie_se=SEL_TIE_SE, ladder=SEL_BIAS_LADDER):
    """MEASURE the instability §J.1 found instead of arguing about it.

    Two probes: (i) leave-one-seed-out re-selection under the new rule, and
    (ii) the OLD rule -- `argmax res_25pct`, one seed, no bias screen -- scored
    separately on each seed block.  (ii) is the direct estimate of how often the
    original procedure would have picked a different pair, and it costs nothing
    because the seed blocks already exist."""
    n = int(sweep[0]["n_seeds"])
    loo = []
    for i in range(n):
        keep = [k for k in range(n) if k != i]
        pick, det = select_v2b(sweep, keep=keep, tie_se=tie_se, ladder=ladder)
        loo.append({"dropped_seed_index": i, "bins": pick["bins"],
                    "sigma": pick["sigma"], "res25": pick["res25"],
                    "bias": pick["bias"], "degraded": det["degraded"]})
    full, _ = select_v2b(sweep, tie_se=tie_se, ladder=ladder)
    naive = []
    for i in range(n):
        b = max(sweep, key=lambda c: c["per_seed"][i]["res_25pct"])
        naive.append({"seed_index": i, "bins": b["bins"], "sigma": b["sigma"],
                      "res_25pct": b["per_seed"][i]["res_25pct"],
                      "rel_bias_at_1p4": b["per_seed"][i]["rel_bias_at_1p4"]})
    wl = {(r["bins"], r["sigma"]) for r in loo} | {(full["bins"], full["sigma"])}
    wn = {(r["bins"], r["sigma"]) for r in naive}
    return {"n_seeds": n,
            "leave_one_seed_out": loo,
            "selection_stable": bool(len(wl) == 1),
            "distinct_winners_new_rule": len(wl),
            "naive_argmax_per_seed": naive,
            "distinct_winners_naive_rule": len(wn),
            "naive_rule_bias_range": [float(min(r["rel_bias_at_1p4"] for r in naive)),
                                      float(max(r["rel_bias_at_1p4"] for r in naive))],
            "note": "the naive rule is the pre-A8 procedure; the count of "
                    "distinct winners across independent seed blocks is the "
                    "direct measurement of the instability §J.1 reported."}


def aw_monotonicity(bins, sigma, N=256, K=128, reps=24):
    """Does the estimate track the true AW_2 as the vol ratio varies?  This --
    not the absolute level -- is what s_mag is used for (a regime gauge).

    `sigma` is now REQUIRED: it used to default to 0.0, so this check (and
    `aw_rate` below, which feeds `V2b_bias_pass`) graded a configuration that
    was not the one being selected whenever the selected sigma was non-zero --
    which it was in both runs so far.  A verdict flag measured at a different
    smoothing width than the frozen one is not a verdict about the frozen
    estimator (gate_stage_results.md §K item 2)."""
    rows = [aw_run(N, K, bins, s1=1.0, s2=s2, sigma=sigma, reps=reps, seed=7)
            for s2 in (0.6, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0)]
    a = np.array([r["analytic"] for r in rows])
    m = np.array([r["mean"] for r in rows])
    return {"bins": bins, "sigma": sigma, "rows": rows,
            "pearson_vs_analytic": float(np.corrcoef(a, m)[0, 1]),
            "spearman_ok": bool(np.all(np.diff(np.argsort(np.argsort(m))
                                               - np.argsort(np.argsort(a))) == 0))}


def aw_rate(bins, sigma, Ns=(64, 128, 256, 512, 1024), K=128, reps=24):
    """Sampling error of AW_2^2 in N against the analytic target, at the
    SELECTED (bins, sigma) -- see `aw_monotonicity` on why sigma is required."""
    rows = [aw_run(N, K, bins, sigma=sigma, reps=reps, seed=31 + N) for N in Ns]
    err = [abs(r["mean"] - r["analytic"]) / r["analytic"] for r in rows]
    sd = [r["rel_sd"] for r in rows]
    return {"bins": bins, "sigma": sigma, "rows": rows,
            "gamma_bias": fit_rate(Ns, np.maximum(err, 1e-4)),
            "gamma_sd": fit_rate(Ns, sd)}


# --------------------------------------------------- selection-rule self-tests
def _cell(bins, sigma, res25, bias, spread=0.0, bias_spread=0.0, n=4):
    """A synthetic sweep cell -- no GPU, no kernel, just the statistics the
    selection rule reads."""
    return {"bins": bins, "sigma": sigma, "n_seeds": n, "reps_per_seed": 48,
            "per_seed": [{"seed": i, "res_25pct": res25 + spread * (i - (n - 1) / 2),
                          "rel_bias_at_1p4": bias + bias_spread * (i - (n - 1) / 2),
                          "floor_mean": 100.0, "floor_sd": 6.0, "rows": []}
                         for i in range(n)],
            "res_25pct": res25, "rel_bias_at_1p4": bias,
            "floor_mean": 100.0, "floor_sd": 6.0, "rows": []}


def selection_self_test():
    """The rule must reproduce §J.1's own worked example the right way round,
    AT SIGMA = 0, where the bias screen is a valid test.  2026-08-11: replayed
    at sigma = 0 rather than 0.5 (the original §J.1 numbers), because fix (ii)
    below establishes that sigma > 0 is exempt from this screen entirely -- the
    admissibility mechanism this block tests is unchanged, only the sigma at
    which it is meaningful to test it.  Fix (ii) has its own dedicated test."""
    # §J.1's numbers, replayed at sigma = 0: the naive argmax takes the
    # biggest-resolution cell on a 6 % margin with 9x the bias of the runner-up.
    # Under A8 the bias screen removes it outright.
    sweep = [_cell(12, 0.0, 6.639, -0.2381, spread=0.9),
             _cell(24, 0.0, 6.260, +0.1017, spread=0.7),
             _cell(16, 0.0, 6.258, -0.0273, spread=0.5),
             _cell(32, 0.0, 5.972, +0.2004, spread=0.6)]
    pick, det = select_v2b(sweep)
    assert (pick["bins"], pick["sigma"]) == (16, 0.0), pick
    assert det["bias_tolerance_used"] == 0.05 and not det["degraded"]
    assert det["n_admissible"] == 1

    # near-tie inside the admissible set: resolution ties, bias breaks it
    tie = [_cell(16, 0.0, 6.30, -0.030, spread=0.8),
           _cell(24, 0.0, 6.40, +0.049, spread=0.8),
           _cell(8, 0.0, 2.10, -0.400)]
    pick2, det2 = select_v2b(tie)
    assert (pick2["bins"], pick2["sigma"]) == (16, 0.0), pick2
    assert len(det2["tied_with_best"]) == 2

    # a genuinely decisive margin must still win despite a slightly worse bias
    clear = [_cell(16, 0.0, 3.00, -0.010, spread=0.05),
             _cell(24, 0.0, 9.00, +0.040, spread=0.05)]
    pick3, _ = select_v2b(clear)
    assert (pick3["bins"], pick3["sigma"]) == (24, 0.0), pick3

    # nothing admissible at 5 %: widen along the ladder and SAY SO
    bad = [_cell(8, 0.0, 7.0, -0.51), _cell(12, 0.0, 6.0, -0.09)]
    pick4, det4 = select_v2b(bad)
    assert det4["bias_tolerance_used"] == 0.10 and det4["degraded"]
    assert (pick4["bins"], pick4["sigma"]) == (12, 0.0)

    # the audit must SEE instability that is really there
    unstable = [_cell(12, 0.0, 6.0, -0.02, spread=4.0),
                _cell(16, 0.0, 6.1, -0.03, spread=-4.0)]
    aud = stability_audit(unstable)
    assert aud["distinct_winners_naive_rule"] == 2, aud
    assert len(aud["leave_one_seed_out"]) == unstable[0]["n_seeds"]

    # ---- FIX (i), §M.5: one-sided, SE-aware bias screen (still at sigma = 0) --
    # A cell whose POINT-ESTIMATE bias is over the 5 % tolerance but whose
    # seed-to-seed noise makes that not statistically significant must now be
    # ADMITTED -- exactly the M.5 failure mode.  A cell that is CONFIDENTLY (low
    # SE) over tolerance must still be excluded: the fix removes false
    # rejections, it does not remove the screen's power.
    noisy_over_tol = _cell_stats(_cell(20, 0.0, 5.0, 0.059, bias_spread=0.14))
    confident_over_tol = _cell_stats(_cell(28, 0.0, 4.0, 0.090, bias_spread=0.01))
    clearly_fine = _cell_stats(_cell(16, 0.0, 3.0, 0.010, bias_spread=0.02))
    assert noisy_over_tol["bias_se"] > 0.03, noisy_over_tol   # sanity: noise is real
    assert _bias_admissible(noisy_over_tol, SEL_BIAS_TOL), \
        "a point estimate barely over tolerance, with large SE, must be admitted"
    assert not _bias_admissible(confident_over_tol, SEL_BIAS_TOL), \
        "a confidently-over-tolerance cell must still be excluded"
    assert _bias_admissible(clearly_fine, SEL_BIAS_TOL)

    # ---- FIX (ii), §L.5/§M.4: sigma > 0 is exempt from the bias screen -------
    # The SAME two cells as the fix-(i) noisy/confident pair above, but at
    # sigma = 0.5: both must now be admissible regardless of bias (the target
    # they would be graded against, aw2_analytic, is not valid at sigma > 0),
    # and the winner is decided by resolution alone.
    sigma_sweep = [_cell(20, 0.5, 6.639, -0.2381, spread=0.05),
                   _cell(16, 0.5, 6.258, -0.0273, spread=0.05)]
    pick5, det5 = select_v2b(sigma_sweep)
    assert det5["n_admissible"] == 2, \
        "sigma > 0 cells must bypass the bias screen entirely"
    assert (pick5["bins"], pick5["sigma"]) == (20, 0.5), pick5   # best res25 wins,
    # decisively (small spread => not a near-tie) despite 8.7x the bias
    # and mixing sigma = 0 and sigma > 0 in one sweep: only the sigma = 0 cell
    # is subject to exclusion.
    mixed = [_cell(12, 0.0, 6.0, -0.30, spread=0.2),    # sigma=0, confidently over
             _cell(12, 0.5, 6.5, -0.30, spread=0.2)]    # sigma=0.5, exempt
    pick6, det6 = select_v2b(mixed)
    assert det6["n_admissible"] == 1
    assert (pick6["bins"], pick6["sigma"]) == (12, 0.5), pick6

    return {"j1_example": (pick["bins"], pick["sigma"]),
            "tie_break": (pick2["bins"], pick2["sigma"]),
            "clear_margin": (pick3["bins"], pick3["sigma"]),
            "degraded_tolerance": det4["bias_tolerance_used"],
            "naive_distinct_winners": aud["distinct_winners_naive_rule"],
            "fix1_noisy_over_tol_admitted": True,
            "fix1_confident_over_tol_excluded": True,
            "fix2_sigma_gt0_bypasses_screen": (pick5["bins"], pick5["sigma"]),
            "fix2_mixed_sweep_excludes_only_sigma0": (pick6["bins"], pick6["sigma"])}


if __name__ == "__main__":
    if sys.argv[1:2] == ["selftest"]:            # CPU only, no kernel, no GPU
        print(json.dumps(selection_self_test(), indent=2, default=str))
        raise SystemExit(0)

    res = {"pass_rule": {"gamma_min": GAMMA_MIN, "lambda_att_min": LAM_MIN,
                         "rho_floor": RHO_FLOOR, "rho_detectable": RHO_DETECT},
           "selection_rule": {"n_seeds": N_SEL_SEEDS, "reps_per_seed": REPS_SEL,
                              "bias_tolerance_ladder": list(SEL_BIAS_LADDER),
                              "tie_se": SEL_TIE_SE,
                              "noise": "cpu-drawn, device-independent"},
           "eps_dir": TR.EPS_DIR, "eps_nested": TR.EPS_NESTED}

    # --- V2a(i): the rate claim, tested with BOTH samples growing ------------
    # Design §7.2 asks for "convergence in N".  With K pinned at 128 the map
    # error cannot converge to zero at all -- half the estimator's input stops
    # improving -- so the n^{-1/2} claim is tested on the joint sample size and
    # the fixed-K behaviour is reported separately as the operating point.
    pairs = [(64, 32), (128, 64), (256, 128), (512, 256), (1024, 512)]
    res["v2a_joint"] = [map_error(N, K, reps=400, seed=7) for N, K in pairs]
    res["v2a_joint_rate"] = fit_rate([p[1] for p in pairs],
                                     [r["rmse"] for r in res["v2a_joint"]])
    for r in res["v2a_joint"]:
        print(f"V2a(joint) N={r['N']:5d} K={r['K']:5d} bias={r['bias']:+.5f} "
              f"sd={r['sd']:.5f} rmse={r['rmse']:.5f}", flush=True)
    print(f"V2a joint-sample rate gamma={res['v2a_joint_rate']:.3f}", flush=True)

    Ns = [32, 64, 128, 256, 512, 1024]
    res["v2a"] = [map_error(N, 128, reps=400, seed=7) for N in Ns]
    res["v2a_rate_rmse"] = fit_rate(Ns, [r["rmse"] for r in res["v2a"]])
    for r in res["v2a"]:
        print(f"V2a(K=128) N={r['N']:5d} bias={r['bias']:+.5f} sd={r['sd']:.5f} "
              f"rmse={r['rmse']:.5f} sig_sd={r['signal_sd']:.4f}", flush=True)
    print(f"V2a fixed-K rate gamma={res['v2a_rate_rmse']:.3f}", flush=True)

    # --- V2b: resolution of the nested solver at the operating point ---------
    res["v2b_sweep"] = bin_sweep()
    for s in res["v2b_sweep"]:
        print(f"V2b bins={s['bins']:3d} sig={s['sigma']:.2f} floor={s['floor_mean']:8.2f}"
              f" +-{s['floor_sd']:6.2f}  res(25%)={s['res_25pct']:6.2f}"
              f" +-{s['res_25pct_se']:5.2f} res(40%)={s['res_40pct']:6.2f}"
              f" relbias@1.4={s['rel_bias_at_1p4']:+.3f}"
              f" +-{s['rel_bias_at_1p4_se']:.3f}", flush=True)
    pick, res["v2b_selection"] = select_v2b(res["v2b_sweep"])
    res["v2b_stability"] = stability_audit(res["v2b_sweep"])
    B, SG = int(pick["bins"]), float(pick["sigma"])
    res["bins_selected"], res["sigma_selected"] = B, SG
    print(f"V2b selected bins={B} sigma={SG} "
          f"(res25={pick['res25']:.2f}+-{pick['res25_se']:.2f}, "
          f"bias={pick['bias']:+.3f}, tol={res['v2b_selection']['bias_tolerance_used']}, "
          f"tied={len(res['v2b_selection']['tied_with_best'])}, "
          f"stable={res['v2b_stability']['selection_stable']}, "
          f"naive-rule winners={res['v2b_stability']['distinct_winners_naive_rule']}"
          f"/{res['v2b_stability']['n_seeds']})", flush=True)

    # both graded AT THE SELECTED (bins, sigma) -- they used to run at sigma = 0
    res["v2b_monotonicity"] = aw_monotonicity(B, SG)
    res["v2b_rate"] = aw_rate(B, SG)
    print(f"V2b monotone corr={res['v2b_monotonicity']['pearson_vs_analytic']:.4f}",
          flush=True)
    print(f"V2b gamma_bias={res['v2b_rate']['gamma_bias']:.3f} "
          f"gamma_sd={res['v2b_rate']['gamma_sd']:.3f}", flush=True)

    res["v2c_gauss"] = v2c_gauss(res["v2a"])
    print("V2c(toy) " + json.dumps(res["v2c_gauss"]), flush=True)

    # --- verdict, with every flag's value, threshold and consequence ---------
    # §J: "4 of gate_v2.json's own verdict flags read false without a clear
    # explanation of why an unstable/borderline selection is being accepted."
    # A bare boolean cannot say which trigger it fires or what would clear it, so
    # each flag now carries its measurement, its threshold, whether it is BINDING
    # for V2's verdict, and the pre-registered consequence of a failure.
    at = [r for r in res["v2b_rate"]["rows"] if r["N"] == 256][0]
    # 2026-08-11 fixes (i)+(ii), module docstring and gate_stage_results.md
    # §L.5 item 1 / §M.5.  V2b_bias_pass used to read `aw_rate`'s N=256 row --
    # 24 reps, a DIFFERENT seed and a DIFFERENT statistic than the one
    # `select_v2b` actually screened on (48 reps x 4 seeds) -- so the verdict
    # flag could (and did: §L.5 item 1) disagree with the selection that
    # produced it.  It now reads the SAME `pick["bias"]`/`pick["bias_se"]` the
    # selection used, graded by the SAME one-sided test (`_bias_admissible`),
    # so a `pass` here can never again be inconsistent with what was selected.
    # `aw_rate`'s N=256 row is retained as `v2b_rate_bias_at_256` for comparison
    # (it is a legitimate cross-check of the SAME cell at a different rep count,
    # just not the number the selection itself is graded against).
    bias_applicable = bool(SG == 0.0)
    bias_crit = _bias_crit(pick["n_seeds"])
    detail = {
        "V2a_joint_rate_pass": {
            "value": res["v2a_joint_rate"], "threshold": GAMMA_MIN, "op": ">=",
            "binding": True,
            "what": "fitted exponent of rmse(map error) in the JOINT sample size",
            "consequence": "design §7.2 asks V2a for convergence consistent with "
                           "n^-1/2; a failure means that rate claim is not "
                           "reproduced and V2 does not pass, so §7.6(i) fires "
                           "unless the deficit is explained on pre-registered "
                           "grounds.  The fixed-K rate is reported separately as "
                           "`v2a_rate_rmse` and is NOT a substitute."},
        "V2b_bias_pass": {
            # "value" is the ONE-SIDED LOWER CONFIDENCE BOUND on |bias| (fix (i)):
            # `bias_abs - crit * bias_se`, so the generic `_cmp(value, op,
            # threshold)` machinery below computes exactly `_bias_admissible`'s
            # test, and this flag can never disagree with what `select_v2b`
            # actually admitted.  The raw point estimate is `point_estimate`.
            "value": pick["bias_abs"] - bias_crit * pick["bias_se"],
            "point_estimate": pick["bias_abs"], "bias_se": pick["bias_se"],
            "threshold": SEL_BIAS_TOL, "op": "<=",
            "confidence": SEL_BIAS_CONFIDENCE,
            "binding": bias_applicable,
            "applicable": bias_applicable,
            "v2b_rate_bias_at_256_cross_check": abs(at["rel_bias"]),
            "what": ("|relative bias| of the nested solver vs the analytic "
                    "AW_2^2, at the SELECTED (bins, sigma) -- the SAME seed-mean "
                    "statistic (and its SE) `select_v2b` screened on, tested "
                    f"one-sidedly at {int(SEL_BIAS_CONFIDENCE*100)}% confidence"
                    if bias_applicable else
                    "NOT BINDING: the selected sigma is > 0, and aw2_analytic is "
                    "only a valid bias target at sigma = 0 (fix (ii); "
                    "gate_stage_results.md §L.5 item 2, §M.4 item 2 -- equal-"
                    "sigma smoothing on both laws can only WEAKEN an adapted-"
                    "Wasserstein distance, so a smoothed estimator reading below "
                    "aw2_analytic is the expected direction, not evidence of "
                    "estimator error).  Value/threshold are still reported for "
                    "the record; they do not gate the verdict."),
            "consequence": ("s_mag enters as a regressor so an additive level "
                           "bias is absorbed by the intercept, but a bias that "
                           "moves with the vol ratio is a slope distortion and "
                           "attenuates every MAG statistic.  Under A8 the "
                           "selection is constrained by this tolerance (one-"
                           f"sidedly, {int(SEL_BIAS_CONFIDENCE*100)}% confidence, "
                           "accounting for the screen's own seed-to-seed noise -- "
                           "fix (i)), so a failure here means every sigma = 0 "
                           "candidate in the sweep was confidently over "
                           "tolerance -- a statement about the estimator, not "
                           "about the choice."
                           if bias_applicable else
                           "not applicable at sigma > 0 -- see `what` above; no "
                           "consequence fires from this flag when it is not "
                           "binding.")},
        "V2b_resolves_25pct_at_2sd": {
            "value": pick["res25"], "threshold": 2.0, "op": ">=",
            "binding": True,
            "what": "seed-mean swing for a 25 % vol mismatch, in units of the "
                    "identical-laws sampling sd",
            "consequence": "below 2 sd the MAG family cannot act as a regime "
                           "gauge at the design's operating point and §7.6(i) "
                           "fires for s_mag."},
        "V2b_monotone_pass": {
            "value": res["v2b_monotonicity"]["pearson_vs_analytic"],
            "threshold": 0.99, "op": ">", "binding": True,
            "what": "correlation of the estimate with the analytic AW_2^2 across "
                    "vol ratios, at the SELECTED (bins, sigma)",
            "consequence": "a non-monotone gauge cannot be read as a regime "
                           "variable at all; this is the one V2b flag that is "
                           "about the functional rather than about resolution."},
        "V2c_toy_pass": {
            "value": res["v2c_gauss"]["rho_floor_attenuated"],
            "threshold": RHO_DETECT, "op": ">=", "binding": True,
            "what": "attenuated rho_floor on the GAUSSIAN TOY, where the "
                    "entropic map is analytically known",
            "consequence": "the toy is a different estimand from v2c_real and "
                           "does not transfer directly, but §E.4's lesson was "
                           "that its failure was dismissed once and should not "
                           "have been, and §J.3.2 reads it as evidence that the "
                           "risk in N is in the LEVEL and not only the exponent: "
                           "a failure argues for running the N in {256,512,1024} "
                           "sweep before committing to 512."},
    }
    res["verdict"] = {k: bool(_cmp(v["value"], v["op"], v["threshold"]))
                      for k, v in detail.items()}
    for k, v in detail.items():
        v["pass"] = res["verdict"][k]
    binding = [k for k, v in detail.items() if v["binding"]]
    res["verdict"]["V2_pass_pending_real_v2c"] = all(res["verdict"][k]
                                                     for k in binding)
    # informational, deliberately NOT part of the aggregate: they describe the
    # selection procedure's own health, not the estimator's.
    res["verdict"]["V2b_selection_stable"] = bool(
        res["v2b_stability"]["selection_stable"])
    res["verdict"]["V2b_selection_not_degraded"] = bool(
        not res["v2b_selection"]["degraded"])
    res["verdict_detail"] = detail
    res["verdict_binding_flags"] = binding
    res["_env"] = env_stamp()
    res["_noise_sha256"] = _NOISE_SHA.hexdigest()[:32]
    print(json.dumps(res["verdict"], indent=2))
    for k in binding:
        if not res["verdict"][k]:
            print(f"  FAIL {k}: {detail[k]['value']:.6g} not "
                  f"{detail[k]['op']} {detail[k]['threshold']:.6g} -- "
                  f"{detail[k]['consequence']}", flush=True)
    (OUT / "gate_v2.json").write_text(json.dumps(res, indent=2))
