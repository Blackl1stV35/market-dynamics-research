"""
Problem 13 P/Q roughness bridge -- mandatory blocking pre-flight validation, S5 of
`preregistration.md`. Implements EXACTLY the three synthetic validations required to be run
BEFORE any real Deribit option data or real BTC panel is touched: V-IV (S5.1), V-P (S5.2), and
V-BOOT (S5.4). V-DVOL (S5.3) is deliberately NOT implemented here: it requires the real implied
panel to exist first (it cross-validates the Black-Scholes inversion against real DVOL), so per
the pre-registration's own sequencing it belongs to the later Test-phase build
(`build_implied_panel.py`), not this synthetic-only, zero-real-data pre-flight gate. Nothing in
this script fetches, reads, or touches any real market data -- every input is a Monte Carlo
draw from a model whose ground truth is known by construction, matching S0's "nothing computed
against real data" discipline extended to this step.

Reused verbatim, not re-derived:
  * `DeribitClient`, `fmt_deribit_date` -- imported from `fetch_deribit_options.py` (same
    directory). `DeribitClient` is imported for future use by `build_implied_panel.py` (which
    DOES need it) and to honor the reuse mandate at the code level; NO method of it is called
    here -- this script makes zero network requests. `fmt_deribit_date` is used only to attach
    realistic, cosmetic instrument-name labels to synthetic strikes (never used in any
    computation).
  * The 13-point relative-moneyness strike grid -- extracted programmatically (via
    `inspect.getsource` + regex, not retyped by hand) from
    `fetch_deribit_options.probe_option_chain_density`, so any future edit to that grid cannot
    silently drift out of sync with this script without the assertion below catching it.
  * `gjr_hurst` -- imported, unmodified, at run time from
    `applications/vol_forecasting/hyperrough.py` on branch
    `applications/volatility-forecasting-rough-vol` (NOT merged into this branch), exactly per
    S4.1's citation and S12's disclosed discipline ("that import ... happens at run time, not in
    this commit"): the source is pulled via `git show <branch>:<path>` and exec'd into a fresh
    module namespace, so the literal function object from that branch is what gets called --
    no re-implementation, no copy-paste drift.

Disclosed modeling substitutions (both explicitly permitted by S5.1's own text: "if a
closed-form small-maturity skew asymptotic is used instead for tractability, that substitution
is disclosed explicitly as a modeling choice, not silently swapped in"):
  * V-IV does not run a full rough-Bergomi/rough-Heston Monte-Carlo option-pricing engine.
    It uses the closed-form small-maturity ATM-skew power law that IS the pipeline's own
    Step-2 model (S3.4): psi(tau) ~ C * tau_yr^(H-1/2) (Bayer-Friz-Gatheral / GJR asymptotic,
    cited in S3's design sentence and S4.1's own citation list), generates a per-strike IV
    surface at the exact S3.1 strike/tenor grid consistent with that skew plus i.i.d. noise,
    and runs the REAL S3.3 (cross-sectional OLS) and S3.4 (term-structure OLS) regression code
    exactly as written -- i.e. the estimator under test (the regression pipeline) is run
    unmodified; only the *chain-generation* step substitutes the closed form for a full MC
    pricer, exactly the substitution S5.1 anticipates and permits.
  * V-P does not simulate a full continuous-time rough-vol price process. It builds a synthetic
    daily-RV series via S4.2's own exact aggregation convention (RV_t := sum of squared 1-minute
    log returns over UTC day t) from a spot-variance path whose LOG is an exact fractional
    Brownian motion of the target Hurst H (constructed via Davies-Harte circulant embedding,
    validated below against the closed-form fGn autocovariance before use), i.e. within-day
    variance is treated as constant (no intra-day roughness layered on top of the day-to-day
    fBm) -- disclosed as a simplifying approximation, not a silent one.

All synthetic-generation constants (noise levels, skew-amplitude scale, baseline vol level,
etc.) are fixed once below, BEFORE the formal validation run this script performs, and are not
retuned after inspecting results.
"""
from __future__ import annotations

import importlib.util
import inspect
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
RESULTS_DIR = HERE / "results"
RESULTS_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
from fetch_deribit_options import DeribitClient, fmt_deribit_date, probe_option_chain_density  # noqa: E402, F401

MASTER_SEED = 20260813  # today's date at time of writing, fixed once, not re-rolled

# ======================================================================================
# 0. Verbatim reuse plumbing
# ======================================================================================


def load_gjr_hurst():
    """Runtime import of the literal `gjr_hurst` function object from
    `applications/vol_forecasting/hyperrough.py` on branch
    `applications/volatility-forecasting-rough-vol` (not merged into this branch), per S4.1's
    exact citation and S12's disclosed run-time-import discipline. Pulls the source via
    `git show <branch>:<path>` and exec's it into a fresh module namespace -- the function
    called below is the real one, unmodified, not a re-implementation."""
    branch = "applications/volatility-forecasting-rough-vol"
    relpath = "applications/vol_forecasting/hyperrough.py"
    proc = subprocess.run(
        ["git", "show", f"{branch}:{relpath}"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError(
            f"could not fetch {branch}:{relpath} via git show (rc={proc.returncode}): "
            f"{proc.stderr[:500]}"
        )
    src = proc.stdout
    mod_name = "hyperrough_runtime_import"
    spec = importlib.util.spec_from_loader(mod_name, loader=None)
    module = importlib.util.module_from_spec(spec)
    module.__dict__["__file__"] = str(REPO_ROOT / relpath)  # so HERE/CACHE assignment doesn't NameError
    exec(compile(src, f"{branch}:{relpath}", "exec"), module.__dict__)
    sys.modules[mod_name] = module
    if not hasattr(module, "gjr_hurst"):
        raise RuntimeError("gjr_hurst not found in the imported hyperrough.py source")
    return module.gjr_hurst


GJR_HURST = load_gjr_hurst()


def _extract_verbatim_rel_grid():
    """Programmatically extract the 13-point relative-moneyness grid from
    `probe_option_chain_density`'s own source (not retyped by hand), so this script's strike
    grid cannot silently drift out of sync with S3.1's "reused verbatim" mandate."""
    src = inspect.getsource(probe_option_chain_density)
    m = re.search(r"rel = \[([^\]]+)\]", src)
    if not m:
        raise RuntimeError(
            "could not locate the verbatim rel-grid list inside "
            "probe_option_chain_density's source -- refusing to silently guess it"
        )
    return [float(x.strip()) for x in m.group(1).split(",")]


REL_GRID_BASE = _extract_verbatim_rel_grid()
assert REL_GRID_BASE == [0.70, 0.80, 0.85, 0.90, 0.95, 0.975, 1.0, 1.025, 1.05, 1.10, 1.15, 1.20, 1.30], (
    "extracted rel-grid does not match the value this script was written against -- "
    "probe_option_chain_density's grid changed; re-check before proceeding"
)
# S3.1's frozen extension for tau in {14,30}: "two additional moneyness offsets +/-0.40, +/-0.50"
REL_GRID_EXT_14_30 = [0.40, 0.50, 1.40, 1.50]
TENOR_DAYS = [1, 2, 7, 14, 30]  # S3.1
H_GRID = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40]  # S5.1's frozen grid, reused verbatim for S5.2


def strike_grid(spot: float, tenor_days: int) -> list[int]:
    """S3.1's strike-grid rule: `probe_option_chain_density`'s 13-point relative-moneyness grid
    at two roundings ($100, $1000), extended with S3.1's frozen +/-0.40/+/-0.50 offsets for
    tau in {14,30}."""
    rel = list(REL_GRID_BASE)
    if tenor_days in (14, 30):
        rel = rel + REL_GRID_EXT_14_30
    raw = {round(spot * f, -2) for f in rel} | {round(spot * f, -3) for f in rel}
    return sorted(int(s) for s in raw if s > 0)


def _ols(x: np.ndarray, y: np.ndarray):
    """Plain OLS with intercept; returns (intercept, slope, R^2)."""
    A = np.vstack([np.ones(len(x)), x]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ coef
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return float(coef[0]), float(coef[1]), r2


# ======================================================================================
# 1. Exact fractional Gaussian noise generator (Davies-Harte circulant embedding),
#    validated against the closed-form fGn autocovariance before any use below.
# ======================================================================================


def fgn_davies_harte(n: int, H: float, rng: np.random.Generator) -> np.ndarray:
    """Exact fractional Gaussian noise (unit variance, Hurst H) of length n, via Davies-Harte
    circulant embedding (Davies & Harte 1987; Wood & Chan 1994). Used as the ground-truth
    generator for both V-P (S5.2) and V-BOOT's (S5.4) physical-side simulation."""
    def gamma(k):
        k = np.asarray(k, dtype=float)
        return 0.5 * (np.abs(k - 1) ** (2 * H) - 2 * np.abs(k) ** (2 * H) + np.abs(k + 1) ** (2 * H))

    m = 2 * (n - 1)
    c = np.zeros(m)
    c[:n] = gamma(np.arange(n))
    c[n:m] = gamma(np.arange(n - 2, 0, -1))
    lam = np.fft.fft(c).real
    lam = np.clip(lam, 0, None)  # guard tiny numerical negatives; Davies-Harte guarantees lam>=0 for H in (0,1)

    Zr = rng.standard_normal(m)
    Zi = rng.standard_normal(m)
    W = np.zeros(m, dtype=complex)
    W[0] = np.sqrt(lam[0]) * Zr[0]
    if m % 2 == 0:
        W[m // 2] = np.sqrt(lam[m // 2]) * Zr[m // 2]
        idx = np.arange(1, m // 2)
    else:
        idx = np.arange(1, (m + 1) // 2)
    W[idx] = np.sqrt(lam[idx] / 2) * (Zr[idx] + 1j * Zi[idx])
    W[m - idx] = np.conj(W[idx])
    x = np.fft.ifft(W).real * np.sqrt(m)
    return x[:n]


def _selftest_fgn():
    """Internal correctness check of the fGn generator: empirical variance and lag-1
    autocorrelation must match the closed-form theory before this generator is trusted for
    V-P/V-BOOT. Not a S5 validation itself -- a code-correctness precondition for one."""
    rng = np.random.default_rng(MASTER_SEED + 1)
    report = []
    for H in H_GRID:
        R, N = 60, 20000
        samples = np.stack([fgn_davies_harte(N, H, rng) for _ in range(R)])
        emp_var = float(samples.var())
        emp_lag1 = float(np.mean([np.corrcoef(s[:-1], s[1:])[0, 1] for s in samples]))
        theo_lag1 = 2 ** (2 * H - 1) - 1
        ok = abs(emp_var - 1.0) < 0.02 and abs(emp_lag1 - theo_lag1) < 0.01
        report.append({"H": H, "empirical_var": emp_var, "empirical_lag1_acf": emp_lag1,
                        "theoretical_lag1_acf": theo_lag1, "ok": ok})
        if not ok:
            raise RuntimeError(f"fGn generator self-test FAILED at H={H}: {report[-1]}")
    return report


# ======================================================================================
# 2. V-IV -- synthetic validation of the implied-side skew-regression estimator (S5.1)
# ======================================================================================

# Synthetic-generation constants, fixed now, not retuned after inspecting results.
VIV_C_MAG = 0.0458   # |psi(7d)| ~ 0.15 at the grid midpoint H=0.20 -- a back-of-envelope
                      # target magnitude for a plausible short-dated BTC ATM skew slope,
                      # chosen for realistic order of magnitude only; does not affect recovery
                      # of the exponent H (only the regression intercept), except through the
                      # signal-to-noise ratio against VIV_NOISE_STD below.
VIV_SIGN = -1.0       # realistic negative (put) skew; sign is discarded by S3.4's log|psi| step
VIV_C0 = 0.65         # arbitrary flat ATM level (65% ann. vol, plausible BTC scale); irrelevant
                      # to slope recovery, discarded after S3.3's Step-1 regression
VIV_NOISE_STD = 0.02  # 2 vol points of i.i.d. per-strike IV noise, standing in for combined
                      # mark-price/BS-inversion noise (S8 threat #3 of data_feasibility.md)
VIV_SPOT_LO, VIV_SPOT_HI = 27000.0, 105000.0  # real historical BTC spot range actually
                      # observed across the panel window, data_feasibility.md S5's table
                      # (27,202.90 in 2023 to 104,599.50 in 2025)
VIV_N_REPLICATES = 1000


def viv_one_replicate(H: float, rng: np.random.Generator, c_mag: float = VIV_C_MAG):
    """One synthetic (date, full 5-tenor chain) draw: generate IV via the closed-form
    small-maturity skew asymptotic at the known H, run the REAL S3.3/S3.4 regression code,
    apply the REAL S3.5 gate G-IV. Returns (Hhat_Q or None, R2 or None, n_tenors_survived).
    `c_mag` overrides the module-level skew-amplitude constant (used by V-BOOT's implied-side
    'persistent regime' proxy without mutating shared state)."""
    spot = rng.uniform(VIV_SPOT_LO, VIV_SPOT_HI)
    psi_hats = {}
    for tau in TENOR_DAYS:
        strikes = np.array(strike_grid(spot, tau), dtype=float)
        k = np.log(strikes / spot)  # S3.3's k_i := ln(K_i/F_t), F_t = spot here (synthetic, r=0)
        n_neg, n_pos = int((k < 0).sum()), int((k > 0).sum())
        if len(k) < 3 or n_neg < 1 or n_pos < 1:  # S3.3's minimum-strike-count rule
            continue
        tau_yr = tau / 365.0
        psi_true = VIV_SIGN * c_mag * tau_yr ** (H - 0.5)  # S3's psi(tau) ~ tau^(H-1/2)
        iv = VIV_C0 + psi_true * k + rng.normal(0.0, VIV_NOISE_STD, size=len(k))
        _, psi_hat, _ = _ols(k, iv)  # S3.3 Step-1 cross-sectional regression
        psi_hats[tau] = psi_hat
    if len(psi_hats) < 4:  # S3.5 G-IV criterion 1: >=4 of 5 tenors must survive
        return None, None, len(psi_hats)
    taus = np.array(sorted(psi_hats.keys()))
    logtau = np.log(taus / 365.0)
    logpsi = np.log(np.abs(np.array([psi_hats[t] for t in taus])))
    a, b, r2 = _ols(logtau, logpsi)  # S3.4 Step-2 term-structure regression
    if not (r2 >= 0.30):  # S3.5 G-IV criterion 2
        return None, r2, len(psi_hats)
    Hhat_Q = 0.5 + b  # S3.4
    return Hhat_Q, r2, len(psi_hats)


def run_viv():
    rng = np.random.default_rng(MASTER_SEED + 10)
    per_H = []
    for H in H_GRID:
        ests, r2s, n_surv_list = [], [], []
        n_gate_fail = 0
        for _ in range(VIV_N_REPLICATES):
            Hhat, r2, n_surv = viv_one_replicate(H, rng)
            n_surv_list.append(n_surv)
            if Hhat is None:
                n_gate_fail += 1
                continue
            ests.append(Hhat)
            r2s.append(r2)
        ests = np.array(ests)
        n_pass = len(ests)
        rec = {
            "H_true": H,
            "n_replicates": VIV_N_REPLICATES,
            "n_gate_pass": n_pass,
            "n_gate_fail": n_gate_fail,
            "gate_pass_rate": n_pass / VIV_N_REPLICATES,
            "mean_Hhat_Q": float(ests.mean()) if n_pass else None,
            "bias": float(ests.mean() - H) if n_pass else None,
            "rmse": float(np.sqrt(np.mean((ests - H) ** 2))) if n_pass else None,
            "std": float(ests.std()) if n_pass else None,
            "mean_R2_step2": float(np.mean(r2s)) if n_pass else None,
        }
        per_H.append(rec)
    return per_H


# ======================================================================================
# 3. V-P -- synthetic validation of gjr_hurst on a known-H synthetic RV series (S5.2)
# ======================================================================================

VP_N_DAYS = 750          # matches S4.3's own trailing-window length, for direct comparability
VP_MU_LOGVAR = -6.76     # log(daily variance) baseline ~ (0.65 ann. vol)^2/365, plausible BTC scale
VP_NU = 0.4              # scale of the log-variance fBm (daily-lag increment std); fixed once,
                         # not tuned to the eventual RMSE
VP_MINUTES = 1440
VP_N_REPLICATES = 500


def vp_one_replicate(H: float, rng: np.random.Generator) -> float:
    """S4.2's exact aggregation convention applied to a synthetic spot-variance path whose log
    is an exact fBm of Hurst H: RV_t := sum of squared 1-minute log returns over day t, then
    gjr_hurst UNMODIFIED on log(RV_t)."""
    fgn = fgn_davies_harte(VP_N_DAYS, H, rng)
    fbm = np.cumsum(fgn)
    logvar = VP_MU_LOGVAR + VP_NU * fbm
    var_t = np.exp(logvar)
    Z = rng.standard_normal((VP_N_DAYS, VP_MINUTES))
    r = np.sqrt(var_t / VP_MINUTES)[:, None] * Z
    RV = (r ** 2).sum(axis=1)
    logRV = np.log(RV)
    return float(GJR_HURST(logRV, lags=range(1, 31), q=2.0))  # S4.1's exact call signature


def run_vp():
    rng = np.random.default_rng(MASTER_SEED + 20)
    per_H = []
    for H in H_GRID:
        ests = np.array([vp_one_replicate(H, rng) for _ in range(VP_N_REPLICATES)])
        per_H.append({
            "H_true": H,
            "n_replicates": VP_N_REPLICATES,
            "mean_Hhat_P": float(ests.mean()),
            "bias": float(ests.mean() - H),
            "rmse": float(np.sqrt(np.mean((ests - H) ** 2))),
            "std": float(ests.std()),
        })
    return per_H


# ======================================================================================
# 4. V-BOOT -- block-bootstrap coverage calibration (S5.4)
# ======================================================================================

VBOOT_N_MONTHS = 64                 # S2.4's frozen candidate-date count (2021-04 .. 2026-07)
VBOOT_TRAIL_DAYS = 750              # S4.3
VBOOT_DAYS_PER_MONTH = 30.44
VBOOT_H0 = 0.15                     # single-H ground truth for this calibration, S5.4's own
                                     # framing ("a single-H ground-truth process"); chosen as a
                                     # mid-grid, literature-plausible value (S1's own cited
                                     # realized-vol range Hhat~0.1, S3's rough-vol-survey range)
VBOOT_BLOCK_LENGTHS_MONTHS = [1, 2, 3, 4, 6]  # S5.4's frozen candidate grid, verbatim
VBOOT_COVERAGE_BAND = (0.85, 0.95)  # S5.4's frozen PASS band, verbatim
VBOOT_OUTER_REPS = 500
VBOOT_INNER_BOOTSTRAP_REPS = 2000
VBOOT_REGIME_AMPLITUDE = 0.3        # Q-side "persistent market regime" proxy: fraction by which
                                     # the skew amplitude C_MAG is perturbed by a persistent
                                     # (6-month moving-average) regime factor, disclosed below
VBOOT_REGIME_MONTHS = 6

VBOOT_TOTAL_DAYS = VBOOT_TRAIL_DAYS + int(np.ceil((VBOOT_N_MONTHS - 1) * VBOOT_DAYS_PER_MONTH)) + 5


def _vboot_physical_side(rng: np.random.Generator) -> np.ndarray:
    """One long single-H0 physical simulation, with Hhat_P(t) computed on the REAL, genuinely
    overlapping trailing-750-day windows (S4.3) -- not an approximated proxy: this is the
    actual mechanism that induces the panel's physical-side serial correlation."""
    fgn = fgn_davies_harte(VBOOT_TOTAL_DAYS, VBOOT_H0, rng)
    fbm = np.cumsum(fgn)
    logvar = VP_MU_LOGVAR + VP_NU * fbm
    var_t = np.exp(logvar)
    Z = rng.standard_normal((VBOOT_TOTAL_DAYS, VP_MINUTES))
    r = np.sqrt(var_t / VP_MINUTES)[:, None] * Z
    RV = (r ** 2).sum(axis=1)
    logRV = np.log(RV)
    month_end_day = np.round(np.arange(VBOOT_N_MONTHS) * VBOOT_DAYS_PER_MONTH).astype(int) + VBOOT_TRAIL_DAYS
    Hp = np.empty(VBOOT_N_MONTHS)
    for i, end_day in enumerate(month_end_day):
        window = logRV[end_day - VBOOT_TRAIL_DAYS:end_day]
        Hp[i] = GJR_HURST(window, lags=range(1, 31), q=2.0)
    return Hp


def _vboot_implied_side(rng: np.random.Generator) -> np.ndarray:
    """64 monthly V-IV-style draws at the same single H0, with a persistent (6-month
    moving-average) 'market regime' factor perturbing the skew amplitude across adjacent
    months -- the disclosed proxy for S5.4's 'persistent market regimes' on the Q-side."""
    burn = VBOOT_REGIME_MONTHS
    e_regime = rng.standard_normal(VBOOT_N_MONTHS + burn)
    csum = np.concatenate([[0.0], np.cumsum(e_regime)])
    regime = np.empty(VBOOT_N_MONTHS)
    for t in range(VBOOT_N_MONTHS):
        idx = t + burn
        lo = idx - VBOOT_REGIME_MONTHS + 1
        regime[t] = (csum[idx + 1] - csum[lo]) / VBOOT_REGIME_MONTHS

    Hq = np.empty(VBOOT_N_MONTHS)
    for t in range(VBOOT_N_MONTHS):
        c_mag_t = VIV_C_MAG * (1.0 + VBOOT_REGIME_AMPLITUDE * regime[t])
        Hhat, r2, n_surv = viv_one_replicate(VBOOT_H0, rng, c_mag=c_mag_t)
        if Hhat is None:
            # Not expected at H0=0.15 (V-IV shows ~100% gate-pass there); if it ever happens,
            # resample once rather than silently inserting a NaN into the panel.
            Hhat, r2, n_surv = viv_one_replicate(VBOOT_H0, rng, c_mag=c_mag_t)
            if Hhat is None:
                raise RuntimeError(f"V-BOOT implied-side G-IV gate failed twice at month {t}")
        Hq[t] = Hhat
    return Hq


def _circular_block_bootstrap_ci(x: np.ndarray, block_len: int, n_boot: int, rng: np.random.Generator):
    n = len(x)
    n_blocks = int(np.ceil(n / block_len))
    starts = rng.integers(0, n, size=(n_boot, n_blocks))
    idx = (starts[:, :, None] + np.arange(block_len)[None, None, :]) % n
    idx = idx.reshape(n_boot, -1)[:, :n]
    means = x[idx].mean(axis=1)
    lo, hi = np.percentile(means, [5, 95])  # nominal-90% interval
    return float(lo), float(hi)


def run_vboot():
    rng = np.random.default_rng(MASTER_SEED + 30)
    # Determine the DGP's true mean gap once, precisely, from a large number of fresh panels
    # (the single-H0 world's Ehat[Gap] is bias_Q(H0)-bias_P(H0), not necessarily exactly 0 --
    # measuring it directly, rather than assuming 0, is the correct coverage target).
    calib_rng = np.random.default_rng(MASTER_SEED + 31)
    n_calib = 300
    calib_means = np.empty(n_calib)
    for i in range(n_calib):
        Hp = _vboot_physical_side(calib_rng)
        Hq = _vboot_implied_side(calib_rng)
        calib_means[i] = (Hq - Hp).mean()
    true_mean_gap = float(calib_means.mean())

    coverage = {L: 0 for L in VBOOT_BLOCK_LENGTHS_MONTHS}
    example_panel = None
    for rep in range(VBOOT_OUTER_REPS):
        Hp = _vboot_physical_side(rng)
        Hq = _vboot_implied_side(rng)
        gap = Hq - Hp
        if example_panel is None:
            example_panel = gap.tolist()
        for L in VBOOT_BLOCK_LENGTHS_MONTHS:
            lo, hi = _circular_block_bootstrap_ci(gap, L, VBOOT_INNER_BOOTSTRAP_REPS, rng)
            if lo <= true_mean_gap <= hi:
                coverage[L] += 1

    coverage_frac = {int(L): c / VBOOT_OUTER_REPS for L, c in coverage.items()}
    per_length = []
    any_pass = False
    for L in VBOOT_BLOCK_LENGTHS_MONTHS:
        cov = coverage_frac[L]
        ok = VBOOT_COVERAGE_BAND[0] <= cov <= VBOOT_COVERAGE_BAND[1]
        any_pass = any_pass or ok
        per_length.append({"block_length_months": L, "coverage": cov, "pass": ok})

    return {
        "H0": VBOOT_H0,
        "n_months": VBOOT_N_MONTHS,
        "true_mean_gap_this_DGP": true_mean_gap,
        "outer_reps": VBOOT_OUTER_REPS,
        "inner_bootstrap_reps": VBOOT_INNER_BOOTSTRAP_REPS,
        "coverage_band": list(VBOOT_COVERAGE_BAND),
        "per_block_length": per_length,
        "any_block_length_passes": any_pass,
        "chosen_block_length_months": (
            min((r["block_length_months"] for r in per_length if r["pass"]), default=None)
        ),
        "example_gap_panel": example_panel,
    }


# ======================================================================================
# 5. Pass/fail determination and the S6.3 effect-size floor
# ======================================================================================

# S5.1/S5.2 state, in their own words, only that the estimator "must complete" and "must be
# shown to recover a known answer on synthetic data" -- neither subsection states an explicit
# numeric bias/RMSE threshold (unlike S5.3's explicit 0.80/25% gate and S5.4's explicit
# [0.85,0.95] band). The two criteria below are THIS SCRIPT's own disclosed operationalization
# of "recovers a known answer," fixed here before inspecting the final formal run's numbers,
# built from principled, pre-existing document constants rather than invented ad hoc:
#   (a) monotonicity -- mean recovered Hhat must be non-decreasing across the ordered H grid.
#       This is a direct, sharp test against the specific degenerate failure mode the
#       pre-registration itself names as the null result S6's bias-correction machinery exists
#       to rule out (S0's explanation (D): Fukasawa-Takabatake-Westphal's "Hhat~0.1 regardless
#       of the true H").
#   (b) mean absolute bias across the grid <= 0.05 -- borrowed directly from S6.3's own
#       independently-fixed absolute floor constant (0.05), on the reasoning that an estimator
#       whose own average recovery error exceeds the smallest gap size the test would ever
#       call "real" is not fit to feed that floor's calculation.
VIV_VP_BIAS_BOUND = 0.05


def _pass_criteria(per_H: list[dict], hhat_key: str):
    valid = [r for r in per_H if r[hhat_key] is not None]
    if len(valid) < len(per_H):
        return False, "one or more H grid points had zero gate-admissible replicates"
    means = [r[hhat_key] for r in valid]
    biases = [r["bias"] for r in valid]
    monotone = all(means[i] <= means[i + 1] for i in range(len(means) - 1))
    mean_abs_bias = float(np.mean(np.abs(biases)))
    bias_ok = mean_abs_bias <= VIV_VP_BIAS_BOUND
    passed = monotone and bias_ok
    detail = (f"monotone={monotone}, mean_abs_bias={mean_abs_bias:.4f} "
              f"(bound {VIV_VP_BIAS_BOUND}), pass={passed}")
    return passed, detail


def compute_effect_size_floor_table(viv_per_H, vp_per_H):
    """S6.3's rule: floor := max(0.05, 2*max(RMSE_Q(H*), RMSE_P(H*))). H* is the REAL panel's
    own median Hhat_P(t) (S6.2) -- data-dependent, and that real panel does not exist yet (out
    of scope for this pre-flight script, S0's discipline). What CAN be produced now is the
    RMSE-vs-H lookup this rule needs; the Test phase must evaluate it at the real H* it
    measures. The per-grid-H 'floor_if_H_star_were_here' values below are illustrative only,
    NOT the applied floor -- explicitly not a final number."""
    rmse_q = {r["H_true"]: r["rmse"] for r in viv_per_H}
    rmse_p = {r["H_true"]: r["rmse"] for r in vp_per_H}
    table = []
    for H in H_GRID:
        rq, rp = rmse_q.get(H), rmse_p.get(H)
        floor_here = None
        if rq is not None and rp is not None:
            floor_here = max(0.05, 2 * max(rq, rp))
        table.append({"H": H, "RMSE_Q": rq, "RMSE_P": rp, "floor_if_H_star_were_here": floor_here})
    return {
        "rule": "floor := max(0.05, 2 * max(RMSE_Q(H*), RMSE_P(H*)))",
        "absolute_floor_component": 0.05,
        "status": "NOT FINALIZED -- H* is data-dependent (S6.2: real panel's own median "
                  "Hhat_P(t)) and the real implied/physical panel has not been built in this "
                  "pre-flight step (out of scope per task sequencing, V-DVOL S5.3 deferred). "
                  "The Test phase must evaluate this table's RMSE_Q(H)/RMSE_P(H) at the real "
                  "H* it measures (interpolating between grid points if needed) to obtain the "
                  "final scalar floor.",
        "rmse_lookup_table": table,
    }


# ======================================================================================
# main
# ======================================================================================


def main():
    t0 = time.time()
    print("Self-testing fGn generator (Davies-Harte) against closed-form theory...")
    fgn_selftest = _selftest_fgn()
    print(f"  fGn self-test OK for all H in {H_GRID}")

    print(f"Running V-IV ({VIV_N_REPLICATES} replicates x {len(H_GRID)} H values)...")
    viv_per_H = run_viv()
    for r in viv_per_H:
        print(f"  H={r['H_true']}: n_pass={r['n_gate_pass']}/{r['n_replicates']} "
              f"bias={r['bias']} rmse={r['rmse']}")
    viv_pass, viv_detail = _pass_criteria(viv_per_H, "mean_Hhat_Q")
    print(f"  V-IV operational pass={viv_pass} ({viv_detail})")

    print(f"Running V-P ({VP_N_REPLICATES} replicates x {len(H_GRID)} H values)...")
    vp_per_H = run_vp()
    for r in vp_per_H:
        print(f"  H={r['H_true']}: bias={r['bias']} rmse={r['rmse']}")
    vp_pass, vp_detail = _pass_criteria(vp_per_H, "mean_Hhat_P")
    print(f"  V-P operational pass={vp_pass} ({vp_detail})")

    print(f"Running V-BOOT ({VBOOT_OUTER_REPS} outer x {VBOOT_INNER_BOOTSTRAP_REPS} inner reps)...")
    vboot = run_vboot()
    for r in vboot["per_block_length"]:
        print(f"  block_length={r['block_length_months']}mo: coverage={r['coverage']:.4f} "
              f"pass={r['pass']}")
    vboot_pass = vboot["any_block_length_passes"]
    print(f"  V-BOOT pass (>=1 candidate block length in [0.85,0.95])={vboot_pass}")

    floor_table = compute_effect_size_floor_table(viv_per_H, vp_per_H)

    all_pass = viv_pass and vp_pass and vboot_pass
    primary_status = (
        "PRE-FLIGHT CLEARED for V-IV/V-P/V-BOOT -- primary test (S6-S9) may proceed once "
        "V-DVOL (S5.3) is also run against the real implied panel (out of scope here)."
        if all_pass else
        "NOT_RUN -- per S5's own rule ('If any of V-IV, V-P, V-DVOL, V-BOOT fails its stated "
        "criterion, the primary test is NOT RUN'), the primary S6-S9 test must not be run on "
        "real data until every blocking pre-flight validation passes."
    )

    results = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_seconds": time.time() - t0,
        "scope": (
            "Blocking pre-flight gate only: V-IV (S5.1), V-P (S5.2), V-BOOT (S5.4). "
            "V-DVOL (S5.3) intentionally NOT run here -- it requires the real implied panel "
            "to exist first, per the pre-registration's own sequencing; deferred to the later "
            "Test-phase build."
        ),
        "master_seed": MASTER_SEED,
        "gjr_hurst_source": "applications/vol_forecasting/hyperrough.py @ "
                            "applications/volatility-forecasting-rough-vol (runtime import, not merged)",
        "fgn_selftest": fgn_selftest,
        "V_IV": {
            "section": "preregistration.md S5.1",
            "document_criterion_quote": (
                "\"run the identical S3.1-S3.4 pipeline, and report the recovered-Hhat_Q vs "
                "true-H bias/RMSE table. Must complete before S8's primary test uses any real "
                "skew number.\" -- no explicit numeric bias/RMSE threshold is stated in S5.1 "
                "itself; see 'operational_pass_criterion' below for this script's own disclosed "
                "reading of 'recover a known answer.'"
            ),
            "operational_pass_criterion": (
                f"monotone mean-Hhat_Q across the H grid AND mean|bias| <= {VIV_VP_BIAS_BOUND} "
                "(this script's own disclosed operationalization, not a literal document number)"
            ),
            "modeling_substitution_disclosed": (
                "closed-form small-maturity ATM-skew asymptotic psi(tau)~C*tau_yr^(H-1/2) used "
                "in place of full rough-Bergomi/rough-Heston Monte-Carlo option pricing, per "
                "S5.1's own explicit permission for this substitution"
            ),
            "params": {
                "C_MAG": VIV_C_MAG, "SIGN": VIV_SIGN, "C0": VIV_C0,
                "noise_std": VIV_NOISE_STD, "spot_range": [VIV_SPOT_LO, VIV_SPOT_HI],
                "n_replicates_per_H": VIV_N_REPLICATES,
            },
            "per_H": viv_per_H,
            "pass": viv_pass,
            "pass_detail": viv_detail,
        },
        "V_P": {
            "section": "preregistration.md S5.2",
            "document_criterion_quote": (
                "\"run gjr_hurst unmodified, and report the same bias/RMSE table for the "
                "physical side.\" -- no explicit numeric bias/RMSE threshold is stated in S5.2 "
                "itself; see 'operational_pass_criterion' below."
            ),
            "operational_pass_criterion": (
                f"monotone mean-Hhat_P across the H grid AND mean|bias| <= {VIV_VP_BIAS_BOUND} "
                "(this script's own disclosed operationalization, not a literal document number)"
            ),
            "modeling_substitution_disclosed": (
                "spot-variance path's log constructed as an exact fBm(H) (Davies-Harte), "
                "within-day variance held constant (no additional intra-day roughness layered "
                "on top); RV_t built from 1440 simulated 1-minute returns per day via S4.2's "
                "exact aggregation formula"
            ),
            "params": {
                "n_days": VP_N_DAYS, "mu_logvar": VP_MU_LOGVAR, "nu": VP_NU,
                "minutes_per_day": VP_MINUTES, "n_replicates_per_H": VP_N_REPLICATES,
            },
            "per_H": vp_per_H,
            "pass": vp_pass,
            "pass_detail": vp_detail,
        },
        "V_BOOT": {
            "section": "preregistration.md S5.4",
            "document_criterion_quote": (
                "\"checking nominal-90% interval coverage against a grid of candidate block "
                "lengths {1, 2, 3, 4, 6} months, PASS = coverage in [0.85, 0.95]\""
            ),
            "modeling_note": (
                "Physical side: ONE long single-H0 simulation with Hhat_P(t) computed on the "
                "REAL, genuinely-overlapping trailing-750-day gjr_hurst windows (not an "
                "approximated proxy). Implied side: 64 monthly V-IV-pipeline draws at the same "
                "H0, with a disclosed 6-month moving-average 'regime' factor perturbing the "
                "skew amplitude, standing in for S5.4's 'persistent market regimes.' True mean "
                "gap for coverage purposes is measured directly (not assumed to be exactly 0), "
                "since a single-H world still has Ehat[Gap_raw] = bias_Q(H0)-bias_P(H0) != 0 "
                "in general."
            ),
            **vboot,
            "pass": vboot_pass,
        },
        "effect_size_floor": floor_table,
        "overall_gate": {
            "V_IV_pass": viv_pass,
            "V_P_pass": vp_pass,
            "V_BOOT_pass": vboot_pass,
            "V_DVOL_status": "NOT RUN -- deferred to Test phase per task scope (requires real implied panel)",
            "all_blocking_synthetic_validations_pass": all_pass,
            "primary_test_status": primary_status,
        },
    }

    out_path = RESULTS_DIR / "synthetic_validation_results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nWrote {out_path}")
    print(f"Total elapsed: {time.time()-t0:.1f}s")
    print(f"\nOVERALL: V-IV pass={viv_pass}, V-P pass={vp_pass}, V-BOOT pass={vboot_pass}")
    print(f"Primary test status: {primary_status}")
    return results


if __name__ == "__main__":
    main()
