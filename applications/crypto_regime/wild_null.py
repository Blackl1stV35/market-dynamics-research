"""Round 2, Task 1: wild-bootstrap critical values as the PRIMARY null.

Motivation (VERIFICATION.md #2): round 1's IID bootstrap preserves fat tails
but destroys volatility clustering. Under non-stationary/clustered volatility
the sup-ADF family is over-sized against an IID-increment null — spurious
explosiveness (Harvey, Leybourne, Sollis & Taylor 2016, J. Empirical Finance
38, 548-574, who propose exactly the wild-bootstrap implementation used here).

Wild (Rademacher) bootstrap null, HLST scheme:
    y*_t = sum_{j<=t} w_j * r_j,   w_j IID Rademacher (+/-1),
where r_j are the asset's own daily log returns. The realized |r_j| path —
hence the entire volatility/clustering profile — is preserved EXACTLY; only
the signs (directional persistence, drift, any explosive signal) are
destroyed. This is the fair null for "explosive directional episodes beyond
what this volatility path alone produces".

Three nulls computed, 1000 reps each for the two that matter:
    wild      (primary)             w_j * r_j
    wild_mu   (robustness, 400)     mu + w_j*(r_j - mu)   [drift preserved]
    iid       (round-1 scheme, 1000) mu + resample(r - mu) [for comparison at
                                      matched MC precision; round 1 used 200]

Monte Carlo uncertainty: bootstrap-of-the-null-draws SEs for the GSADF
quantiles; per-day bootstrap SEs for the pointwise cv95/cv99 (200 resamples).
Exceedance shares and >=5-day episodes are recomputed under each null.

Outputs -> results/:
    round2_null_{asset}.csv    per-day bsadf + pointwise cvs (all nulls) + SEs
    round2_significance.json   GSADF quantiles/SEs/p-values, exceedance,
                               episode lists under wild cv95/cv99
    round2_null_gsadf_{asset}.npz   raw null GSADF draws (reproducibility)
"""
from __future__ import annotations

import json
import pathlib
import time

import numpy as np
import pandas as pd

from estimate import bsadf_sequence, load_close, episodes_from, W_MIN, MIN_EPISODE

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"

N_WILD = 1000
N_WILD_MU = 400
N_IID = 1000
N_CV_BOOT = 200      # bootstrap resamples for cv MC-uncertainty
SEED = 20260802 + 2  # round-2 stream, independent of round 1 and verifier


def null_stats(r: np.ndarray, T: int, n_mc: int, kind: str,
               rng: np.random.Generator) -> np.ndarray:
    """(n_mc, T) matrix of BSADF sequences under the chosen null."""
    mu = r.mean()
    pool = r - mu
    stats = np.full((n_mc, T), np.nan)
    t0 = time.time()
    for k in range(n_mc):
        if kind == "wild":
            w = rng.integers(0, 2, size=T - 1) * 2 - 1
            inc = w * r
        elif kind == "wild_mu":
            w = rng.integers(0, 2, size=T - 1) * 2 - 1
            inc = mu + w * pool
        elif kind == "iid":
            inc = mu + rng.choice(pool, size=T - 1, replace=True)
        else:
            raise ValueError(kind)
        y = np.concatenate(([0.0], np.cumsum(inc)))
        stats[k] = bsadf_sequence(y, W_MIN)
        if (k + 1) % 100 == 0:
            print(f"    {kind} rep {k+1}/{n_mc}  ({time.time()-t0:.0f}s)",
                  flush=True)
    return stats


def quantile_with_se(draws: np.ndarray, qs, n_boot: int,
                     rng: np.random.Generator) -> dict:
    """Quantiles of 1-D null draws + bootstrap SEs."""
    draws = draws[~np.isnan(draws)]
    out = {}
    bidx = rng.integers(0, len(draws), size=(n_boot, len(draws)))
    boot = draws[bidx]
    for q in qs:
        est = float(np.quantile(draws, q))
        se = float(np.std(np.quantile(boot, q, axis=1)))
        out[f"q{int(q*100)}"] = round(est, 3)
        out[f"q{int(q*100)}_mc_se"] = round(se, 3)
    return out


def pointwise_cvs_with_se(stats: np.ndarray, rng: np.random.Generator):
    """Pointwise cv95/cv99 across reps + bootstrap SEs (per day)."""
    cv95 = np.nanquantile(stats, 0.95, axis=0)
    cv99 = np.nanquantile(stats, 0.99, axis=0)
    n = stats.shape[0]
    b95 = np.empty((N_CV_BOOT, stats.shape[1]))
    b99 = np.empty((N_CV_BOOT, stats.shape[1]))
    for b in range(N_CV_BOOT):
        idx = rng.integers(0, n, size=n)
        sub = stats[idx]
        b95[b] = np.nanquantile(sub, 0.95, axis=0)
        b99[b] = np.nanquantile(sub, 0.99, axis=0)
    return cv95, cv99, np.std(b95, axis=0), np.std(b99, axis=0)


def main():
    rng = np.random.default_rng(SEED)
    out = {}
    for asset in ("btc", "eth"):
        close = load_close(asset)
        p = np.log(close.values)
        dates = close.index
        r = np.diff(p)
        T = len(p)
        bs = bsadf_sequence(p)
        gsadf_obs = float(np.nanmax(bs))
        print(f"[{asset}] T={T}  GSADF_obs={gsadf_obs:.3f}", flush=True)

        asset_out = {"gsadf_obs": round(gsadf_obs, 3), "nulls": {}}
        df = pd.DataFrame({"date": dates, "close": close.values, "bsadf": bs})

        for kind, n_mc in (("wild", N_WILD), ("wild_mu", N_WILD_MU),
                           ("iid", N_IID)):
            stats = null_stats(r, T, n_mc, kind, rng)
            gnull = np.nanmax(stats, axis=1)
            qres = quantile_with_se(gnull, (0.90, 0.95, 0.99), 4000, rng)
            n_ge = int(np.sum(gnull >= gsadf_obs))
            pval = (n_ge + 1) / (n_mc + 1)
            pval_se = float(np.sqrt(pval * (1 - pval) / n_mc))

            cv95, cv99, se95, se99 = pointwise_cvs_with_se(stats, rng)
            exc95 = float(np.nanmean((bs > cv95)[W_MIN:]))
            exc99 = float(np.nanmean((bs > cv99)[W_MIN:]))
            eps95 = episodes_from(dates, bs, cv95, MIN_EPISODE)
            eps99 = episodes_from(dates, bs, cv99, MIN_EPISODE)

            asset_out["nulls"][kind] = {
                "n_mc": n_mc,
                "gsadf_null": qres,
                "p_value_gsadf": round(pval, 4),
                "p_value_mc_se": round(pval_se, 4),
                "n_null_ge_obs": n_ge,
                "share_days_above_cv95": round(exc95, 4),
                "share_days_above_cv99": round(exc99, 4),
                "pointwise_cv95_mc_se_median": round(float(np.nanmedian(se95)), 3),
                "pointwise_cv99_mc_se_median": round(float(np.nanmedian(se99)), 3),
                "episodes_cv95": eps95,
                "episodes_cv99": eps99,
            }
            df[f"{kind}_cv95"] = cv95
            df[f"{kind}_cv99"] = cv99
            df[f"{kind}_cv95_se"] = se95
            df[f"{kind}_cv99_se"] = se99
            np.savez_compressed(RES / f"round2_null_gsadf_{asset}_{kind}.npz",
                                gsadf_null=gnull)
            print(f"  [{kind}] q95={qres['q95']}(±{qres['q95_mc_se']}) "
                  f"q99={qres['q99']}(±{qres['q99_mc_se']}) "
                  f"p={pval:.4f}  exc95={exc95:.3f} exc99={exc99:.3f} "
                  f"eps95={len(eps95)} eps99={len(eps99)}", flush=True)

        df.to_csv(RES / f"round2_null_{asset}.csv", index=False)
        out[asset] = asset_out

    out["config"] = {"w_min": W_MIN, "min_episode_days": MIN_EPISODE,
                     "n_wild": N_WILD, "n_wild_mu": N_WILD_MU, "n_iid": N_IID,
                     "seed": SEED,
                     "wild_scheme": "HLST2016: y*_t = cumsum(w_j * r_j), "
                                    "w Rademacher"}
    with (RES / "round2_significance.json").open("w") as f:
        json.dump(out, f, indent=1)
    print("wrote", RES / "round2_significance.json", flush=True)


if __name__ == "__main__":
    main()
