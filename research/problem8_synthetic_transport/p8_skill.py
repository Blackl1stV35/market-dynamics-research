"""Problem 8 -- design §7.4(d4): the CRPS SKILL gate on `mu_hat_t`.

design amendment A7 (2026-08-11).  Specified in gate_stage_results.md §G.3,
re-raised as load-bearing in §H.4 item 1, and named "the single highest-value
outstanding item" in §J.2.1.  It is the only criterion in the suite that scores
the generator's CONDITIONAL law against the information the generator is handed
for free, and it is therefore the only one that can tell

    "mu_hat_t carries real but weak conditional information"
                                   apart from
    "mu_hat_t reproduces the marginal law and nothing else".

WHY THE REST OF §7.4 CANNOT DO THIS (§G.3, §H.3, §J.2.1).  Every other criterion
is satisfied by a ZERO-VELOCITY generator -- one whose learned velocity field is
identically zero, so its output law *is* the flow's reference measure
`N(0, sigma_hat_t * sqrt(60))`:

  (a) kurtosis, (b) ACF of |r|, (c) memorisation      scale-invariant, and (b)
      only says the generator is not the zero-velocity null -- it is a statement
      about within-block VOLATILITY memory, not about F_t-dependence;
  (d1) coverage, (d2) dispersion, (d3) ODE stability  all pass at 1.078 / 0.896 /
      0.000 for the zero-velocity null, and give it the correct pooled *shape*
      and it sweeps them by construction;
  V2c-orthogonal                                      passes for the same null at
      N ~ 45, resolving 99.9 % `a_t * z_t`.

All of that is downstream of one fact: the reference measure is already scaled by
`sigma_hat_t`, so a model that has learned NOTHING conditional still produces a
`a_t` that tracks realised volatility (correlation 0.43) and a varying `s_loc`.
Any check built on those quantities is scoring the free lunch.

WHAT THIS MODULE SCORES INSTEAD.  A proper scoring rule -- CRPS -- of the
generator's own predictive law for the realised next-block return `Y_{t+h}`, on
HELD-OUT dev-region events, against a family of references that are all
`F_t`-measurable and all conditionally UNINFORMATIVE beyond the trailing state:

  R1  `N(0, sigma_hat_t*sqrt(60))`   the flow's reference measure -- §G.3's
                                     literal pre-registration.  Closed form.
  R2  `nu_t`                         design §4's trailing empirical law of the
                                     K = 128 completed blocks, i.e. the exact law
                                     the transport step compares mu_hat against.
  R3  `sigma_hat_t*sqrt(60) * W`     the MARGINAL-SHAPE null: `W` is the pooled
                                     standardised outcome law estimated on the
                                     TRAINING region only.  This is the
                                     zero-velocity null upgraded with the correct
                                     pooled shape -- §G.3's "give the same
                                     conditionally-uninformative model the
                                     correct pooled shape and it scores a clean
                                     sweep of §7.4(d)".  PRIMARY.

R3 is the binding reference and R1 is retained because it is the literal
pre-registration; dropping it would be a weakening.  R3 is STRICTLY HARDER than
R1 in the way that matters: R1 can be beaten by learning the unconditional fat
tail, which is free, whereas beating R3 requires the conditional law to move with
`F_t` in a way a fixed shape at the trailing scale does not.  Choosing the harder
reference is made HERE, before the criterion has ever been computed, and in the
same direction §7.4(b)'s pre-registration was made ("both choices are made in the
direction that makes the gate harder to pass").

THE DECOMPOSITION, and why the directional part is REPORTED and not BINDING.
Two further references isolate *where* any skill comes from, using the
generator's own predicted location and scale on the pooled shape:

  R4  `m_hat_t + sigma_hat_t*sqrt(60) * W`   location from the generator
  R5  `m_hat_t + (s_hat_t/atom_sd) * W`      location and scale from the generator
                                     -- CORRECTED 2026-08-11 (gate_stage_results.md
                                     §M.2, §O).  `W`'s atoms are NOT standardised
                                     (atom_sd ~ 1.19 on real BTCUSDT), so the naive
                                     `m_hat_t + s_hat_t * W` has effective width
                                     `atom_sd * s_hat_t`, not `s_hat_t` -- a ~19%
                                     systematic inflation, the same size as the
                                     entire "shape" channel and up to 58% of the
                                     "scale" channel in the one dev-scale run this
                                     was measured on.  Dividing by `atom_sd` (now
                                     `ShapeCRPS.atom_sd`) makes R5's law have sd
                                     EXACTLY `s_hat_t`, matching its stated
                                     definition.  The un-standardised value is
                                     still computed by callers (as
                                     `crps_ref_shape_locscale_unstd`) for audit.

  skill(R4 | R3)      DIRECTIONAL / location content  -- the half of §H.4 the
                      DIR family actually needs (§J.2.1)
  skill(R5 | R4)      conditional DISPERSION content
  skill(model | R5)   conditional SHAPE content beyond location and scale

`skill(R4 | R3)` is NOT a pass criterion, and the reason is a circularity the
gate must not walk into: at the design's own detectable effect size
(rho ~ 0.025-0.03) a location-only CRPS gain is ~rho^2/2 ~ 5e-4, and its test
statistic is, to first order, the same `rho*sqrt(n)` the primary P1 regression
computes.  Making it binding would gate the fidelity check on the effect under
test -- the gate would pass only if the hypothesis were already true.  It is
reported with its CI, and §7.4(d4)'s INTERPRETATION RULE, pre-registered here,
is: **a (d4) pass carried entirely by dispersion certifies conditional
information in the MAG direction only, and the DIR family's premise remains
untested; it may not be reported as answering §H.4.**

ESTIMATORS.
* Model ensemble (N = 256 sampled paths): the FAIR (unbiased) ensemble CRPS,
  `mean|x_i - y| - (1/(2N(N-1))) sum_ij |x_i - x_j|`.  The plug-in form scores
  the finite 256-atom cloud rather than the law it approximates, and is
  penalised by `E|X - X'|/(2N)`; using it would (i) hand the references -- whose
  atom sets are 14k (R3) or exact (R1) -- a spurious edge and (ii) make the
  criterion's strictness a function of `n_paths`, which is exactly the coupling
  §G.6 had to remove from §7.4(b).  The plug-in value is reported alongside as a
  sensitivity, so the size of that correction is always visible.
* R1: the Gaussian closed form.
* R2: the PLUG-IN form, because `nu_t` IS the empirical law by design §4 ("nu_t
  is DATA, not a sample from a population a bigger K would approximate better"),
  so its CRPS is exact rather than an estimate.
* R3/R4/R5: exact CRPS of the atom set `W` under the affine map, using
  CRPS(aF+b, ay+b) = a*CRPS(F, y) -- one sorted atom array, O(E log n).

INFERENCE.  The skill score is `1 - mean(CRPS_model)/mean(CRPS_ref)`; its CI is a
MOVING-BLOCK bootstrap over events (the events are consecutive hourly blocks and
CRPS differences inherit volatility clustering, so an iid bootstrap would be
anti-conservative).  Block length 24 events = one day, frozen here; the whole
grid {1, 6, 24, 72} is reported so the sensitivity is visible and cannot be
chosen after the fact.  A Diebold-Mariano statistic with a Bartlett/Newey-West
HAC variance at 10 lags is reported alongside as a parametric cross-check.

CPU-only, numpy-only, ~1 s for the whole block at E = 3,000.
"""
from __future__ import annotations

import math

import numpy as np

# ---- frozen inference configuration (pre-registered; do not tune after a run) --
SKILL_BLOCK_LEN = 24               # events == hours; the binding block length
SKILL_BLOCK_GRID = (1, 6, 24, 72)  # reported sensitivity grid
SKILL_B = 4000                     # bootstrap resamples
SKILL_SEED = 20260811
SKILL_LEVEL = 0.95
SKILL_HAC_LAGS = 10

REF_GAUSS = "gauss_sigma_hat"          # R1
REF_NU = "nu_trailing"                 # R2
REF_SHAPE = "marginal_shape"           # R3  (PRIMARY)
REF_SHAPE_LOC = "shape_gen_location"   # R4
REF_SHAPE_LOCSCALE = "shape_gen_location_scale"   # R5
MODEL = "model"
MODEL_PLUGIN = "model_plugin"

# (name, numerator, denominator, binding?)  -- the full pre-registered read-out
COMPARISONS = (
    ("model_vs_marginal_shape", MODEL, REF_SHAPE, True),
    ("model_vs_gauss_reference", MODEL, REF_GAUSS, True),
    ("model_vs_nu_trailing", MODEL, REF_NU, False),
    ("location_vs_marginal_shape", REF_SHAPE_LOC, REF_SHAPE, False),
    ("locscale_vs_location", REF_SHAPE_LOCSCALE, REF_SHAPE_LOC, False),
    ("model_vs_locscale", MODEL, REF_SHAPE_LOCSCALE, False),
    ("model_plugin_vs_marginal_shape", MODEL_PLUGIN, REF_SHAPE, False),
    ("gauss_vs_marginal_shape", REF_GAUSS, REF_SHAPE, False),
)

try:                                    # scipy is already a dependency elsewhere
    from scipy.special import ndtr as _ndtr
except Exception:                       # pragma: no cover - fallback only
    def _ndtr(z):
        return 0.5 * (1.0 + np.vectorize(math.erf)(np.asarray(z, float)
                                                   / math.sqrt(2.0)))


# --------------------------------------------------------------------- CRPS
def crps_ensemble(x: np.ndarray, y: np.ndarray, fair: bool = True) -> np.ndarray:
    """CRPS of an ensemble forecast, per event.

    x : (E, N) ensemble members       y : (E,) realised outcomes

    `fair=True` gives the unbiased estimator of the CRPS of the LAW the ensemble
    is drawn from; `fair=False` gives the exact CRPS of the ensemble's own
    empirical measure.  Use `fair` for a Monte-Carlo sample (the generator),
    plug-in for an object that IS the measure (nu_t).

    The pairwise term uses the sorted identity
    `sum_ij |x_i - x_j| = 2 * sum_i (2i - N + 1) x_(i)`, so this is O(N log N)
    rather than O(N^2)."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if x.ndim != 2:
        raise ValueError(f"x must be (E, N), got {x.shape}")
    if y.shape != (x.shape[0],):
        raise ValueError(f"y must be (E,) matching x, got {y.shape} vs {x.shape}")
    E, N = x.shape
    if N < 2:
        raise ValueError("ensemble CRPS needs N >= 2")
    xs = np.sort(x, axis=1)
    t1 = np.abs(xs - y[:, None]).mean(axis=1)
    w = 2.0 * np.arange(N, dtype=np.float64) - (N - 1.0)
    pair = 2.0 * (xs * w[None, :]).sum(axis=1)          # sum_ij |x_i - x_j|
    denom = 2.0 * N * (N - 1.0) if fair else 2.0 * N * N
    return t1 - pair / denom


def crps_gaussian(y: np.ndarray, mu, sigma) -> np.ndarray:
    """Closed-form CRPS of N(mu, sigma^2):
    sigma * [ w(2*Phi(w) - 1) + 2*phi(w) - 1/sqrt(pi) ],  w = (y - mu)/sigma."""
    y = np.asarray(y, dtype=np.float64)
    mu = np.asarray(mu, dtype=np.float64)
    sigma = np.asarray(sigma, dtype=np.float64)
    if np.any(sigma <= 0):
        raise ValueError("crps_gaussian needs sigma > 0")
    w = (y - mu) / sigma
    pdf = np.exp(-0.5 * w * w) / math.sqrt(2.0 * math.pi)
    return sigma * (w * (2.0 * _ndtr(w) - 1.0) + 2.0 * pdf - 1.0 / math.sqrt(math.pi))


class ShapeCRPS:
    """Exact CRPS of the affine family `loc + scale * W` for a FIXED atom set W.

    Uses positive homogeneity, CRPS(aF + b, ay + b) = a * CRPS(F, y), so the
    atom set is sorted once and every event costs O(log n).  `W` is the pooled
    standardised outcome law; it must be estimated on data strictly earlier than
    the events it is scored on (in `cmd_dev`: the training region)."""

    def __init__(self, atoms: np.ndarray):
        w = np.sort(np.asarray(atoms, dtype=np.float64).reshape(-1))
        if w.size < 2 or not np.all(np.isfinite(w)):
            raise ValueError("ShapeCRPS needs >= 2 finite atoms")
        self.w = w
        self.n = w.size
        # gate_stage_results.md §M.2 (2026-08-11): `w` is NOT standardised -- its
        # own sd is a real, estimable quantity (~1.19 on the pooled standardised
        # BTCUSDT outcome law: realised vol runs a bit ahead of the trailing-scale
        # estimate on average).  Exposing it here is what lets a caller build a
        # reference whose sd is EXACTLY a chosen scale parameter (`scale / atom_sd
        # * W` has sd == `scale`) instead of `atom_sd * scale` -- the mix-up R5
        # made, scoring `m_hat + s_hat * W` (effective width `atom_sd * s_hat`,
        # not `s_hat`) against the generator's own predicted conditional scale.
        self.atom_sd = float(w.std())
        self.cum = np.concatenate([[0.0], np.cumsum(w)])
        i = np.arange(self.n, dtype=np.float64)
        # mean_ij |w_i - w_j|, the (constant) spread term of the plug-in CRPS
        self.mean_pair = 2.0 * float((w * (2.0 * i - (self.n - 1.0))).sum()) / (self.n ** 2)

    def _mean_abs(self, u: np.ndarray) -> np.ndarray:
        """mean_i |w_i - u|, vectorised over u."""
        u = np.asarray(u, dtype=np.float64)
        k = np.searchsorted(self.w, u, side="left")
        below = self.cum[k]
        total = self.cum[-1]
        return (k * u - below + (total - below) - (self.n - k) * u) / self.n

    def crps(self, y, loc=0.0, scale=1.0) -> np.ndarray:
        y = np.asarray(y, dtype=np.float64)
        loc = np.asarray(loc, dtype=np.float64)
        scale = np.asarray(scale, dtype=np.float64)
        if np.any(scale <= 0):
            raise ValueError("ShapeCRPS.crps needs scale > 0")
        return scale * (self._mean_abs((y - loc) / scale) - 0.5 * self.mean_pair)


# ------------------------------------------------------------------ inference
def skill_score(num: np.ndarray, den: np.ndarray) -> float:
    """1 - mean(CRPS_model) / mean(CRPS_reference).  Positive == model better."""
    d = float(np.mean(den))
    if d <= 0:
        return float("nan")
    return float(1.0 - float(np.mean(num)) / d)


def _block_sums(x: np.ndarray, L: int) -> np.ndarray:
    """All contiguous length-L sums, i.e. the moving-block bootstrap's atoms."""
    c = np.concatenate([[0.0], np.cumsum(np.asarray(x, dtype=np.float64))])
    return c[L:] - c[:-L]


def block_bootstrap_ci(num: np.ndarray, den: np.ndarray, block: int = SKILL_BLOCK_LEN,
                       B: int = SKILL_B, seed: int = SKILL_SEED,
                       level: float = SKILL_LEVEL) -> dict:
    """Moving-block bootstrap percentile CI for the skill score.

    Resampling whole blocks of consecutive events preserves the serial
    dependence the per-event CRPS differences inherit from volatility
    clustering; `block = 1` reduces to the iid bootstrap.  Implemented on
    precomputed block sums, so memory is O(B * n/block) rather than O(B * n)."""
    num = np.asarray(num, dtype=np.float64)
    den = np.asarray(den, dtype=np.float64)
    n = num.size
    L = int(max(1, min(block, n)))
    nb = int(math.ceil(n / L))
    bs_n, bs_d = _block_sums(num, L), _block_sums(den, L)
    m = bs_n.size
    rng = np.random.default_rng(seed)
    lo_q, hi_q = (1.0 - level) / 2.0, 1.0 - (1.0 - level) / 2.0
    out = np.empty(B, dtype=np.float64)
    step = max(1, min(B, 500))
    for i in range(0, B, step):
        r = min(step, B - i)
        idx = rng.integers(0, m, size=(r, nb))
        sn = bs_n[idx].sum(axis=1)
        sd = bs_d[idx].sum(axis=1)
        out[i:i + r] = 1.0 - sn / np.where(sd > 0, sd, np.nan)
    return {"block": L, "n_blocks": nb, "B": int(B),
            "lo": float(np.nanquantile(out, lo_q)),
            "hi": float(np.nanquantile(out, hi_q)),
            "se": float(np.nanstd(out)),
            "p_le_zero": float(np.mean(out <= 0.0))}


def dm_hac_t(d: np.ndarray, lags: int = SKILL_HAC_LAGS) -> dict:
    """Diebold-Mariano statistic on the per-event score difference
    `d_t = CRPS_ref - CRPS_model`, with a Bartlett (Newey-West) HAC variance.
    Positive t == the model scores better."""
    d = np.asarray(d, dtype=np.float64)
    n = d.size
    m = float(d.mean())
    e = d - m
    g = float((e * e).mean())
    for l in range(1, min(lags, n - 1) + 1):
        g += 2.0 * (1.0 - l / (lags + 1.0)) * float((e[l:] * e[:-l]).mean())
    var = max(g, 1e-300)
    se = math.sqrt(var / n)
    return {"mean_diff": m, "hac_se": se, "t": m / se if se > 0 else float("nan"),
            "lags": int(lags), "n": int(n)}


# --------------------------------------------------------------- the (d4) block
def d4_report(crps: dict, *, block_len: int = SKILL_BLOCK_LEN,
              block_grid=SKILL_BLOCK_GRID, B: int = SKILL_B,
              seed: int = SKILL_SEED, level: float = SKILL_LEVEL,
              hac_lags: int = SKILL_HAC_LAGS, extra: dict | None = None) -> dict:
    """Assemble §7.4(d4) from per-event CRPS arrays.

    `crps` maps each name in {model, model_plugin, gauss_sigma_hat, nu_trailing,
    marginal_shape, shape_gen_location, shape_gen_location_scale} to an (E,)
    array of per-event CRPS values, all on the SAME events and the same units.

    The pass rule is fixed here and is not a function of anything measured:
        (d4) passes iff BOTH binding comparisons have a positive skill score AND
        a moving-block bootstrap CI (at the frozen block length) whose lower
        bound excludes zero.
    A failure fires design §7.6(iv) -- INCONCLUSIVE, "the hypothesis was not
    tested" -- exactly like the rest of §7.4."""
    need = {MODEL, MODEL_PLUGIN, REF_GAUSS, REF_NU, REF_SHAPE, REF_SHAPE_LOC,
            REF_SHAPE_LOCSCALE}
    missing = sorted(need - set(crps))
    if missing:
        raise ValueError(f"d4_report is missing per-event CRPS for {missing}")
    arrs = {k: np.asarray(v, dtype=np.float64).reshape(-1) for k, v in crps.items()}
    sizes = {k: v.size for k, v in arrs.items()}
    if len(set(sizes.values())) != 1:
        raise ValueError(f"per-event CRPS arrays disagree in length: {sizes}")
    for k, v in arrs.items():
        if not np.all(np.isfinite(v)):
            raise ValueError(f"non-finite CRPS in {k!r}")

    res = {
        "n_events": int(next(iter(arrs.values())).size),
        "crps_mean": {k: float(v.mean()) for k, v in arrs.items()},
        "crps_sd": {k: float(v.std()) for k, v in arrs.items()},
        "inference": {"block_len_binding": int(block_len),
                      "block_grid": [int(b) for b in block_grid],
                      "bootstrap_B": int(B), "bootstrap_seed": int(seed),
                      "level": float(level), "hac_lags": int(hac_lags),
                      "bootstrap": "moving-block, percentile, over events"},
        "comparisons": {},
        "binding": [c[0] for c in COMPARISONS if c[3]],
    }
    for name, a, b, binding in COMPARISONS:
        num, den = arrs[a], arrs[b]
        ss = skill_score(num, den)
        cis = {str(int(L)): block_bootstrap_ci(num, den, block=int(L), B=B,
                                               seed=seed + 13 * int(L), level=level)
               for L in sorted({int(x) for x in block_grid} | {int(block_len)})}
        res["comparisons"][name] = {
            "numerator": a, "denominator": b, "binding": bool(binding),
            "skill": ss,
            "ci": cis[str(int(block_len))],
            "ci_by_block": cis,
            "dm": dm_hac_t(den - num, lags=hac_lags),
            "pass": bool(ss > 0.0 and cis[str(int(block_len))]["lo"] > 0.0),
        }
    res["pass"] = bool(all(res["comparisons"][n]["pass"]
                           for n in res["binding"]))
    # INTERPRETATION RULE, pre-registered (see the module docstring): a pass that
    # is not accompanied by positive location skill certifies MAG-direction
    # conditional information only, and leaves §H.4's directional half untested.
    loc = res["comparisons"]["location_vs_marginal_shape"]
    res["directional_component_significant"] = bool(loc["skill"] > 0.0
                                                    and loc["ci"]["lo"] > 0.0)
    res["interpretation"] = (
        "PASS with directional component significant: mu_hat_t carries "
        "conditional information including a directional part."
        if res["pass"] and res["directional_component_significant"] else
        "PASS on the conditional law but NOT on the location component: (d4) "
        "certifies conditional information in the MAG direction only; the DIR "
        "family's premise (that mu_hat_t's LOCATION moves with F_t) remains "
        "untested and this must not be reported as answering §H.4."
        if res["pass"] else
        "FAIL: mu_hat_t does not beat a conditionally-uninformative law built "
        "from what the generator is handed for free.  §7.6(iv) fires -- "
        "INCONCLUSIVE, the hypothesis was not tested.")
    if extra:
        res.update(extra)
    return res


# ------------------------------------------------------------------- self-tests
def _t_gauss_closed_form(tol=0.02):
    rng = np.random.default_rng(0)
    y = np.array([-2.0, -0.5, 0.0, 0.7, 3.0])
    x = rng.standard_normal((y.size, 40000))
    a = crps_ensemble(x, y, fair=True)
    b = crps_gaussian(y, 0.0, 1.0)
    rel = np.abs(a - b) / b
    assert rel.max() < tol, f"ensemble CRPS vs closed form: rel {rel.max():.3e}"
    return float(rel.max())


def _t_fair_unbiased(tol=0.02):
    """The fair estimator is unbiased for the CRPS of the LAW at small N; the
    plug-in scores the finite cloud instead and is penalised by
    `E|X - X'| / (2N)`.  This is why the model (N = 256 paths) must use the fair
    form when scored against references with far larger atom sets -- and why the
    plug-in would make the criterion's strictness a function of `n_paths`."""
    rng = np.random.default_rng(1)
    N = 4
    y = np.zeros(20000)
    x = rng.standard_normal((y.size, N))
    fair = crps_ensemble(x, y, fair=True).mean()
    plug = crps_ensemble(x, y, fair=False).mean()
    exact = float(crps_gaussian(np.zeros(1), 0.0, 1.0)[0])
    assert abs(fair / exact - 1.0) < tol, f"fair CRPS biased: {fair/exact:.4f}"
    assert plug > fair, "the plug-in must PENALISE a small ensemble"
    # predicted penalty: E|X-X'|/(2N) with E|X-X'| = 2/sqrt(pi) for N(0,1)
    pred = exact + (2.0 / math.sqrt(math.pi)) / (2.0 * N)
    assert abs(plug - pred) < 0.01, f"plug-in {plug:.4f} vs predicted {pred:.4f}"
    return float(fair / exact)


def _t_shape_locscale_standardised(tol=0.03):
    """§M.2 / §O regression test.  `atom_sd` must be the atoms' own sd, and
    scoring at `scale = s / atom_sd` must give the SAME empirical CRPS as scoring
    a version of the atoms pre-divided by their own sd at `scale = s` -- i.e. the
    corrected R5 call is exactly "the generator's predicted scale applied to a
    UNIT-sd copy of the shape", which is what "location and scale from the
    generator" is supposed to mean.  Also checks atom_sd is not accidentally 1
    (that would make the bug undetectable by this test)."""
    rng = np.random.default_rng(9)
    atoms = 1.7 * rng.standard_t(6, size=20000)          # deliberately NOT unit sd
    sh_raw = ShapeCRPS(atoms)
    sh_unit = ShapeCRPS(atoms / atoms.std())
    assert abs(sh_raw.atom_sd - atoms.std()) < 1e-9
    assert abs(sh_raw.atom_sd - 1.0) > 0.3, "toy atoms are accidentally unit-sd"
    y = np.array([-3.0, -0.5, 0.2, 1.4, 4.0])
    loc = np.array([0.3, -0.1, 0.0, 0.5, -0.2])
    s_hat = np.array([0.8, 1.5, 0.4, 2.0, 1.0])
    a = sh_raw.crps(y, loc, s_hat / sh_raw.atom_sd)       # the FIXED call
    b = sh_unit.crps(y, loc, s_hat)                       # scale applied to unit-sd shape
    rel = np.abs(a - b) / np.maximum(np.abs(b), 1e-12)
    assert rel.max() < 1e-9, f"corrected R5 call mismatch: rel {rel.max():.3e}"
    # And the OLD (buggy) call must differ from the corrected one by EXACTLY
    # atom_sd, confirming the bug is real and the fix changes the number by the
    # claimed factor rather than being a no-op.  CRPS(y, loc, scale) is only
    # proportional to `scale` in general AT y == loc (where (y-loc)/scale == 0
    # for every scale, so the nonlinear `_mean_abs` term is scale-independent);
    # away from that point the y-loc gap itself interacts with scale
    # nonlinearly, so the exact-ratio check must be done at y == loc.
    old_at_yloc = sh_raw.crps(loc, loc, s_hat)            # the PRE-FIX call
    fix_at_yloc = sh_raw.crps(loc, loc, s_hat / sh_raw.atom_sd)
    ratio = float((old_at_yloc / fix_at_yloc).mean())
    assert abs(ratio - sh_raw.atom_sd) / sh_raw.atom_sd < tol, (ratio, sh_raw.atom_sd)
    return {"atom_sd": sh_raw.atom_sd, "fixed_vs_unit_relerr": float(rel.max()),
            "old_over_fixed_ratio_at_y_eq_loc": ratio}


def _t_shape_affine(tol=1e-10):
    rng = np.random.default_rng(2)
    atoms = rng.standard_t(4, size=5000)
    sh = ShapeCRPS(atoms)
    y = np.array([-1.3, 0.0, 2.2, 11.0])
    loc = np.array([0.1, -0.4, 0.0, 2.0])
    scale = np.array([1.0, 0.3, 5.0, 0.7])
    got = sh.crps(y, loc, scale)
    want = np.array([crps_ensemble((loc[i] + scale[i] * atoms)[None, :],
                                   y[i:i + 1], fair=False)[0]
                     for i in range(y.size)])
    rel = np.abs(got - want) / want
    assert rel.max() < 1e-9, f"affine CRPS mismatch rel {rel.max():.3e}"
    return float(rel.max())


def _t_skill_detects_location():
    """A forecaster that knows a fraction of the location must score positive
    skill, and the CI must exclude zero when the effect is real and large."""
    rng = np.random.default_rng(3)
    n, N = 3000, 256
    mu = 0.4 * rng.standard_normal(n)
    y = mu + rng.standard_normal(n)
    good = crps_gaussian(y, mu, 1.0)
    ref = crps_gaussian(y, 0.0, math.sqrt(1.0 + 0.16))
    ss = skill_score(good, ref)
    ci = block_bootstrap_ci(good, ref, block=24, B=1000, seed=5)
    t = dm_hac_t(ref - good)["t"]
    assert ss > 0.0 and ci["lo"] > 0.0 and t > 3.0, (ss, ci, t)
    return ss, ci["lo"], t


def _t_skill_null_is_centred():
    """A 256-member ensemble drawn from the reference law itself must score ZERO
    skill against that law's closed form -- the fair estimator's unbiasedness in
    situ -- and the CI must straddle zero.  This is the size check for (d4)."""
    rng = np.random.default_rng(4)
    n, N = 3000, 256
    y = rng.standard_normal(n)
    model = crps_ensemble(rng.standard_normal((n, N)), y, fair=True)
    ref = crps_gaussian(y, 0.0, 1.0)
    ss = skill_score(model, ref)
    ci = block_bootstrap_ci(model, ref, block=24, B=1000, seed=6)
    assert abs(ss) < 5e-3, f"fair CRPS is not size-correct: skill {ss:.5f}"
    assert ci["lo"] <= 0.0 <= ci["hi"], ci
    return {"skill": ss, "lo": ci["lo"], "hi": ci["hi"]}


def _t_block_bootstrap_widens():
    """On serially dependent data the block bootstrap must be WIDER than the iid
    one -- the reason block = 24 is the binding choice."""
    rng = np.random.default_rng(7)
    n = 3000
    e = rng.standard_normal(n)
    ar = np.empty(n)
    ar[0] = e[0]
    for i in range(1, n):
        ar[i] = 0.9 * ar[i - 1] + e[i]
    den = 10.0 + np.abs(ar)
    num = den - 0.02 * np.abs(ar)
    w1 = block_bootstrap_ci(num, den, block=1, B=800, seed=8)
    w24 = block_bootstrap_ci(num, den, block=24, B=800, seed=8)
    assert w24["se"] > 1.3 * w1["se"], (w1["se"], w24["se"])
    return w1["se"], w24["se"]


def _t_d4_report_end_to_end():
    """THE POWER CHECK.  A zero-velocity generator -- whose output law IS the
    flow's reference measure `N(0, sigma_hat*sqrt(60))`, i.e. the model that
    sweeps every other criterion in §7.4 (§G.3) -- must FAIL (d4); a generator
    that knows the conditional location must PASS.  This is the discrimination
    §J.2.1 says the existing checks cannot make, exercised end to end.

    The toy mirrors the real construction: the marginal-shape atoms are drawn
    from the SAME pooled standardised-outcome law a training region would
    supply, so R3 is the correctly-specified unconditional null and nothing
    else."""
    rng = np.random.default_rng(11)
    n, N = 3000, 256
    sig = np.exp(0.3 * rng.standard_normal(n))           # trailing scale sigma_hat
    tsd = math.sqrt(5.0 / 3.0)                           # sd of a raw t_5 draw
    m_c = 0.30 * rng.standard_normal(n)                  # conditional mean, sigma units
    y = sig * (m_c + rng.standard_t(5, size=n) / tsd)    # realised next block
    atoms = (0.30 * rng.standard_normal(20000)
             + rng.standard_t(5, size=20000) / tsd)      # pooled standardised law
    sh = ShapeCRPS(atoms)
    nu = sig[:, None] * (0.30 * rng.standard_normal((n, 128))
                         + rng.standard_t(5, size=(n, 128)) / tsd)

    def block(x):
        m, s = x.mean(1), x.std(1).clip(1e-12)
        return {MODEL: crps_ensemble(x, y, fair=True),
                MODEL_PLUGIN: crps_ensemble(x, y, fair=False),
                REF_GAUSS: crps_gaussian(y, 0.0, sig),
                REF_NU: crps_ensemble(nu, y, fair=False),
                REF_SHAPE: sh.crps(y, 0.0, sig),
                REF_SHAPE_LOC: sh.crps(y, m, sig),
                REF_SHAPE_LOCSCALE: sh.crps(y, m, s)}

    zero_vel = sig[:, None] * rng.standard_normal((n, N))      # == the reference law
    real = sig[:, None] * (m_c[:, None]
                           + rng.standard_t(5, size=(n, N)) / tsd)
    r_null = d4_report(block(zero_vel), B=600)
    r_real = d4_report(block(real), B=600)
    assert not r_null["pass"], "zero-velocity null must fail (d4)"
    assert r_null["comparisons"]["model_vs_marginal_shape"]["skill"] < 0.0,         "the shape-matched null must BEAT a zero-velocity generator"
    assert r_real["pass"], "a conditional generator must pass (d4)"
    assert r_real["directional_component_significant"], r_real["comparisons"][
        "location_vs_marginal_shape"]
    return {"null_vs_shape": r_null["comparisons"]["model_vs_marginal_shape"]["skill"],
            "null_vs_gauss": r_null["comparisons"]["model_vs_gauss_reference"]["skill"],
            "real_vs_shape": r_real["comparisons"]["model_vs_marginal_shape"]["skill"],
            "real_location": r_real["comparisons"]["location_vs_marginal_shape"]["skill"],
            "real_locscale_over_location":
                r_real["comparisons"]["locscale_vs_location"]["skill"]}


def self_test():
    out = {
        "gauss_closed_form_relerr": _t_gauss_closed_form(),
        "fair_unbiased_ratio": _t_fair_unbiased(),
        "shape_affine_relerr": _t_shape_affine(),
        "shape_locscale_standardised": _t_shape_locscale_standardised(),
        "skill_detects_location": _t_skill_detects_location(),
        "skill_null_centred": _t_skill_null_is_centred(),
        "block_bootstrap_se_iid_vs_24": _t_block_bootstrap_widens(),
        "d4_null_vs_real_skill": _t_d4_report_end_to_end(),
    }
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(self_test(), indent=2, default=float))
