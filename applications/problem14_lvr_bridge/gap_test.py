"""
Problem 14 LVR capture-division bridge -- S9-S10's frozen primary comparison, run as the
PRODUCTION statistic/decision script (`preregistration.md` S16's own reproduction table,
`gap_test.py ... [TO BE WRITTEN]`) -- AS AMENDED (Amendment 1's window extension + V-BOOT2
bootstrap calibration, Amendment 2's live re-validation of V-EVENT/V-RELAY/V-DECODE at that
scale). Nothing in S1-S8 or S9-S10's own DEFINITIONS is changed here; this script only
COMPUTES what those frozen sections specify, against the real, joined `events_panel.json`
(S3+S4: block, V0_hat, arb_direction) and `mev_panel.json` (S5+S6: N_proxy, Paid_proposer,
gas_frac) panels `detect_events.py`/`build_v0_hat.py`/`build_n_proxy.py`/`build_paid_proposer.py`
already built and committed.

======================================================================================
Two REAL, disclosed construction decisions this script must make that preregistration.md's
own text does not literally spell out (both stated here, in full, before any real number
below is computed, and BOTH argued to be conservative -- i.e. neither is a free choice that
could have been picked to help either verdict):
======================================================================================

1. **`V0_hat(e) == 0` (the `arb_direction == "no_trade_band"` case) makes `observed_share(e)
   := Paid_proposer(e)/V0_hat(e)` UNDEFINED (division by zero), not merely extreme.**
   `build_v0_hat.py`'s real run found 31 of the real 84 capped events (37%) fall in this band
   -- P(prev) was already within the pool's own 0.05% fee of the real Binance close at the
   event's own timestamp, i.e. no "textbook" CPMM arbitrage opportunity (S4's own formula,
   `p14_lib.cpmm_arb_profit`, returns exactly 0 inside the no-trade band by construction, cited
   not re-derived) existed for a searcher to have captured at that moment, even though S3's
   mechanical rule still flagged the block as a same-block dislocation-and-reversion "event"
   from its own intra-block price swing alone. This is EXACTLY the false-positive risk
   preregistration.md S3/S11 point 4 already, explicitly, pre-registered as a known limit of
   the mechanical rule ("It will ... include ordinary volatile trading that happens to
   round-trip within a block without being genuine cross-venue arbitrage") -- this script's
   real data is the first place that risk shows up as a concrete number, not a new problem.
   **Decision, disclosed:** events with `V0_hat_usd == 0` are EXCLUDED from both the full and
   clean panels used for `Resid`/`T`/`T_all` (S9.1-S9.2), the same way S5's "no relay match"
   and S6's "no `Paid_proposer` match" cases are already excluded (S10.5's own attrition-table
   discipline, extended here to cover this additional, real, necessary case). **Why this is the
   conservative choice, not merely the only well-defined one**: leaving these events IN with
   `observed_share` treated as `+infinity` (since `Paid_proposer(e) > 0` for a real block
   almost always) would make `Resid(e) = +infinity`, trivially satisfying the CONFIRMING null
   for every such event -- a data-ARTIFACT inflation of `T` toward CONFIRMING, not real
   evidence about the theory's own division prediction. Excluding them removes an
   upward/CONFIRMING-favoring artifact, structurally the same direction of caution S6's own
   `gas_frac` filter and S11.1's own `N_proxy`-undercount argument already apply elsewhere in
   this design.

2. **S10.1/S10.2's own text asks for a "95% block-bootstrap CI"; S8.4/V-BOOT2's own calibration
   validated coverage of a NOMINAL-90% CI (the 5th/95th percentile, `preflight_checks.
   _circular_block_bootstrap_ci_days`'s own hardcoded convention, inherited unmodified by
   `vboot2_validation.py`).** This script computes the S10-mandated 95% CI (2.5th/97.5th
   percentile) using the IDENTICAL circular-block-bootstrap-over-calendar-days algorithm
   V-BOOT2 validated (same day-block resampling mechanism, same chosen block length -- 1
   calendar day, S:A5's own "minimum candidate that passes" choice -- same `5,000`-rep count
   the frozen-constants table's own "Bootstrap" row specifies), generalized only to report an
   arbitrary percentile pair instead of a hardcoded one (`circular_block_bootstrap_ci` below is
   a literal, disclosed parametrization of `_circular_block_bootstrap_ci_days`, not a new or
   untested method). The 90%-nominal CI V-BOOT2 actually calibrated is ALSO computed and
   reported alongside, for direct comparison, so a reader can see both. This is disclosed here,
   not glossed over, precisely because it is a real, if narrow, gap between what was calibrated
   and what S10 asks the calibrated machinery to produce.

======================================================================================
Resource-scoped robustness arms (S12) -- what was and was not computed with fresh live data,
disclosed precisely, not silently approximated:
======================================================================================
Arms 2 (reference-price) and 4 (gas_frac threshold) are fully LOCAL recomputations over the
already-fetched real panel (S12's own text permits this -- both only re-slice/re-derive
already-real numbers, no new real-world quantity is being measured). Arm 3 (relay-set) needs a
small FRESH live fetch (2 relays x 84 events, cheap). Arms 1 (theta sensitivity) and 5 (event
cap) need V0_hat/N_proxy/Paid_proposer/gas_frac for REAL blocks never before downloaded by this
project's committed panels (the 84 real qualifying events S3's frozen cap dropped, plus a
36-block band of real candidates that fail the frozen 0.15% revert filter but pass a loosened
0.25% one, plus -- for the loosened theta_move=0.3% sub-arm only -- a fresh live rescan of the
full real 181-day window at a lower move threshold). This script performs that additional real
data collection directly (S14's own "reused, not re-derived" discipline extended to mean:
reuse the SAME already-written, already-verified per-event functions from `build_v0_hat.py`/
`build_n_proxy.py`/`build_paid_proposer.py`, imported not reimplemented, applied to a larger
real block set), with disk caching (`results/gap_test_extra_blocks_cache.json`) so a repeated
run does not re-fetch already-real data. Every one of S12's 5 arms is explicitly barred by
S13 from upgrading a verdict on its own -- reported for context only, exactly as specified.

Reads (does not modify): `results/events_panel.json`, `results/mev_panel.json`,
`results/vevent2_results.json`, `results/preflight_results_v2.json`.
Writes: `results/gap_test_results.json` (this script's own full output),
`results/gap_test_extra_blocks_cache.json` (disk cache for S12 arms 1/5's extra real blocks).

Reproduction:
    py gap_test.py
"""
from __future__ import annotations

import datetime
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"

sys.path.insert(0, str(HERE))
import fetch_mev_data as fmd  # noqa: E402
import fetch_uniswap_pool as fup  # noqa: E402
import preflight_checks as pc  # noqa: E402
import build_v0_hat as bv0  # noqa: E402 -- reused: compute_v0_hat_for_event, _load_p14_lib_at_runtime
import build_n_proxy as bnp  # noqa: E402 -- reused: process_event (N_proxy), RELAY_NAMES
import build_paid_proposer as bpp  # noqa: E402 -- reused: _fetch_paid_proposer, _fetch_gas_frac

# ==================================================================================================
# Frozen constants -- copied from preregistration.md's own tables/text (AS AMENDED), never
# re-tuned here.
# ==================================================================================================

GAMMA = 0.0005                     # S4 -- the pool's own fee tier
ALPHA_LO, ALPHA_HI = 1.001, 1.0e4  # S7's frozen sweep range, reused verbatim for S9.3's envelope
N_ALPHA_GRID = 25                  # S7's frozen grid size
EFFECT_SIZE_FLOOR = 0.05           # S9.1/S10's frozen floor on Resid
GAS_FRAC_CLEAN_THRESHOLD = 0.10    # S6's frozen clean-panel threshold

CLEAN_PANEL_FLOOR = 8              # S10's admissibility floor
FULL_PANEL_FLOOR = 15              # S10's admissibility floor
NOT_RUN_FLOOR_TOTAL_QUALIFYING = 5  # S10.4

AMENDED_WINDOW_START_UTC = "2026-02-14T00:00:00Z"  # Amendment 1 S:A5
AMENDED_WINDOW_END_UTC = "2026-08-14T00:00:00Z"    # same

BLOCK_LEN_DAYS_CHOSEN = 1          # Amendment 1 S:A5's own chosen block length (V-BOOT2)
N_BOOT_PRIMARY = 5000              # frozen-constants table, "Bootstrap" row
MASTER_SEED = 20260814             # project convention, reused verbatim (preflight_checks.py, vboot2_validation.py)

EVENT_CAP_THRESHOLD = 100          # S3's frozen cap

EXTRA_CACHE_PATH = RESULTS_DIR / "gap_test_extra_blocks_cache.json"


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _jsonify(obj):
    if isinstance(obj, dict):
        return {k: _jsonify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonify(v) for v in obj]
    if isinstance(obj, (np.generic,)):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


def _write(name: str, obj: dict) -> dict:
    (RESULTS_DIR / name).write_text(json.dumps(_jsonify(obj), indent=2))
    return obj


# ==================================================================================================
# S1.3's derived formula and S7's alpha grid (cited, not re-derived -- attempt1.md S4.4's already-
# verified P_agg closed form, and its own alpha->1+ limit, both algebra on an already-proven result).
# ==================================================================================================

def p_agg(N: float, alpha: float) -> float:
    """attempt1.md S4.4's boxed aggregate-share formula, cited verbatim: P_agg(N,alpha) = 1 - N/(alpha+N-1)^2."""
    return 1.0 - N / (alpha + N - 1.0) ** 2


def lower_bound(N: float) -> float:
    """S1.3's derived alpha-free lower bound: lim_{alpha->1+} P_agg(N,alpha) = 1 - 1/N."""
    return 1.0 - 1.0 / N


ALPHA_GRID = np.logspace(np.log10(ALPHA_LO), np.log10(ALPHA_HI), N_ALPHA_GRID)


# ==================================================================================================
# Generalized circular block bootstrap over calendar-day blocks -- S8.4/V-BOOT2's own validated
# algorithm (preflight_checks._circular_block_bootstrap_ci_days), reused by direct structural
# parity, generalized ONLY to report an arbitrary percentile pair instead of a hardcoded 5/95
# (see module docstring, decision 2).
# ==================================================================================================

def day_universe(start_iso: str, end_iso: str) -> list[str]:
    start = datetime.date.fromisoformat(start_iso[:10])
    end = datetime.date.fromisoformat(end_iso[:10])
    days = []
    d = start
    while d < end:
        days.append(d.isoformat())
        d += datetime.timedelta(days=1)
    return days


def bucket_by_day(rows: list[dict], days: list[str], value_key: str = "resid") -> tuple[list[np.ndarray], dict]:
    idx = {d: i for i, d in enumerate(days)}
    buckets: list[list[float]] = [[] for _ in days]
    n_outside = 0
    outside_examples = []
    for r in rows:
        day = r["block_timestamp_utc"][:10]
        i = idx.get(day)
        if i is None:
            n_outside += 1
            if len(outside_examples) < 5:
                outside_examples.append({"block": r.get("block"), "day": day})
            continue
        buckets[i].append(r[value_key])
    return [np.array(b, dtype=float) for b in buckets], {"n_outside_window": n_outside, "examples": outside_examples}


def circular_block_bootstrap_ci(events_by_day: list[np.ndarray], block_len: int, n_boot: int,
                                 rng: np.random.Generator, ci_levels: list[tuple[float, float]]) -> dict:
    """Structural, disclosed parametrization of preflight_checks._circular_block_bootstrap_ci_days:
    identical circular-block-over-calendar-days resampling algorithm, generalized to report an
    arbitrary list of (lo_pct, hi_pct) percentile pairs instead of one hardcoded (5,95) pair."""
    n_days = len(events_by_day)
    n_blocks = int(np.ceil(n_days / block_len))
    starts = rng.integers(0, n_days, size=(n_boot, n_blocks))
    means = np.full(n_boot, np.nan)
    for i in range(n_boot):
        parts = [events_by_day[(s + off) % n_days] for s in starts[i] for off in range(block_len)]
        allv = np.concatenate(parts) if parts else np.array([])
        if len(allv):
            means[i] = allv.mean()
    means = means[~np.isnan(means)]
    out = {"n_valid_boot_reps": int(len(means)), "n_boot_requested": int(n_boot), "block_len_days": int(block_len)}
    for lo_p, hi_p in ci_levels:
        key = f"ci_{lo_p:g}_{hi_p:g}"
        if len(means) == 0:
            out[key] = [None, None]
        else:
            lo, hi = np.percentile(means, [lo_p * 100, hi_p * 100])
            out[key] = [float(lo), float(hi)]
    out["bootstrap_mean_of_means"] = float(means.mean()) if len(means) else None
    return out


def bootstrap_stat(rows: list[dict], days: list[str], seed_offset: int, value_key: str = "resid") -> dict:
    """Full S9.1/S9.2 statistic construction for one panel (clean or full): sample-mean point
    estimate + circular block-bootstrap 95% CI (S10's own literal text) and 90% CI (the level
    V-BOOT2 actually calibrated, for direct comparison -- decision 2 above)."""
    n = len(rows)
    if n == 0:
        return {
            "n_events": 0, "point_estimate": None, "sign": 0,
            "bootstrap": None, "note": "empty panel",
        }
    values = np.array([r[value_key] for r in rows], dtype=float)
    point = float(values.mean())
    buckets, outside = bucket_by_day(rows, days, value_key=value_key)
    rng = np.random.default_rng(MASTER_SEED + seed_offset)
    boot = circular_block_bootstrap_ci(buckets, BLOCK_LEN_DAYS_CHOSEN, N_BOOT_PRIMARY, rng,
                                        ci_levels=[(0.025, 0.975), (0.05, 0.95)])
    return {
        "n_events": n,
        "point_estimate": point,
        "sign": (1 if point > 0 else (-1 if point < 0 else 0)),
        "bootstrap": boot,
        "ci_95": boot["ci_0.025_0.975"],
        "ci_90_vboot2_level": boot["ci_0.05_0.95"],
        "day_bucketing_note": outside,
    }


# ==================================================================================================
# Load + join the real panels (S3+S4 events_panel.json, S5+S6 mev_panel.json), on `block` --
# reconcile honestly (S10.5's own discipline).
# ==================================================================================================

def load_and_join() -> tuple[list[dict], dict]:
    ev = json.loads((RESULTS_DIR / "events_panel.json").read_text())
    mv = json.loads((RESULTS_DIR / "mev_panel.json").read_text())
    ev_by_block = {e["block"]: e for e in ev["events"]}
    mv_by_block = {e["block"]: e for e in mv["events"]}

    only_ev = sorted(set(ev_by_block) - set(mv_by_block))
    only_mv = sorted(set(mv_by_block) - set(ev_by_block))
    reconciliation = {
        "n_events_panel": len(ev_by_block),
        "n_mev_panel": len(mv_by_block),
        "blocks_only_in_events_panel": only_ev,
        "blocks_only_in_mev_panel": only_mv,
        "exact_match": (not only_ev and not only_mv and len(ev_by_block) == len(mv_by_block)),
        "note": (
            "Both panels are built from the SAME S3-capped, ascending-block-number-ordered "
            "84-event list (detect_events.py's own cap application, reused verbatim by "
            "build_n_proxy.py's load_capped_event_list()) -- join key is the real, unique "
            "on-chain block number. Reconciled: " +
            ("exact match, no honest-disagreement resolution needed." if not only_ev and not only_mv
             else "MISMATCH FOUND -- see blocks_only_in_* above; only the intersection is used below.")
        ),
    }

    common_blocks = sorted(set(ev_by_block) & set(mv_by_block))
    joined = []
    for b in common_blocks:
        e = ev_by_block[b]
        m = mv_by_block[b]
        v0 = e.get("V0_hat_usd")
        n_proxy = m.get("n_proxy")
        paid_eth = m.get("paid_proposer_eth")
        p_ext = e.get("P_ext_binance")
        gas_frac = m.get("gas_frac")

        row = {
            "block": b,
            "slot": m.get("slot"),
            "block_timestamp_utc": e.get("block_timestamp_utc") or m.get("block_timestamp_utc"),
            "P_prev": e.get("P_prev"), "P_peak": e.get("P_peak"), "P_end": e.get("P_end"),
            "move_pct": e.get("move_pct"), "revert_pct": e.get("revert_pct"),
            "L_real": e.get("L_real"), "P_ext_binance": p_ext,
            "V0_hat_usd": v0, "arb_direction": e.get("arb_direction"),
            "n_proxy": n_proxy, "no_relay_data": m.get("no_relay_data"),
            "paid_proposer_eth": paid_eth, "paid_proposer_wei": m.get("paid_proposer_wei"),
            "gas_frac": gas_frac, "n_distinct_event_txs": m.get("n_distinct_event_txs"),
            "in_full_panel_mev": bool(m.get("in_full_panel")), "in_clean_panel_mev": bool(m.get("in_clean_panel")),
            "has_n_proxy": bool(m.get("has_n_proxy")), "has_paid_proposer": bool(m.get("has_paid_proposer")),
        }

        v0_ok = (v0 is not None) and (v0 > 0)
        row["v0_hat_zero_or_missing"] = not v0_ok
        if v0_ok and paid_eth is not None and p_ext is not None and n_proxy is not None and n_proxy >= 1:
            paid_usd = paid_eth * p_ext
            observed_share = paid_usd / v0
            lb = lower_bound(n_proxy)
            row["paid_proposer_usd"] = paid_usd
            row["observed_share"] = observed_share
            row["lower_bound"] = lb
            row["resid"] = observed_share - lb
            row["resid_computable"] = True
        else:
            row["resid_computable"] = False
            row["paid_proposer_usd"] = None
            row["observed_share"] = None
            row["lower_bound"] = None
            row["resid"] = None

        joined.append(row)

    return joined, reconciliation


def build_panels(joined: list[dict]) -> tuple[list[dict], list[dict], dict]:
    """Final full/clean panels for S9.1/S9.2: mev_panel's own in_full_panel/in_clean_panel flags
    (S5/S6 attrition) intersected with this script's own necessary V0_hat>0 filter (decision 1)."""
    full = [r for r in joined if r["in_full_panel_mev"] and r["resid_computable"]]
    clean = [r for r in joined if r["in_clean_panel_mev"] and r["resid_computable"]]

    n84 = len(joined)
    n_v0_zero = sum(1 for r in joined if r["v0_hat_zero_or_missing"])
    n_mev_full = sum(1 for r in joined if r["in_full_panel_mev"])
    n_mev_clean = sum(1 for r in joined if r["in_clean_panel_mev"])

    attrition = {
        "n_qualifying_events_before_cap_real": 168,   # vevent2_results.json / Amendment 2 S:B2
        "n_events_after_S3_cap_real": n84,             # detect_events.py's own real cap application
        "n_has_n_proxy": sum(1 for r in joined if r["has_n_proxy"]),
        "n_has_paid_proposer": sum(1 for r in joined if r["has_paid_proposer"]),
        "n_in_full_panel_per_mev_panel_S5_S6": n_mev_full,
        "n_in_clean_panel_per_mev_panel_S5_S6_gas_frac_ge_0.10": n_mev_clean,
        "n_V0_hat_zero_no_trade_band_excluded_of_84": n_v0_zero,
        "n_full_panel_final_mev_full_and_V0_hat_gt_0": len(full),
        "n_clean_panel_final_mev_clean_and_V0_hat_gt_0": len(clean),
        "n_dropped_from_full_by_V0_hat_zero": n_mev_full - len(full),
        "n_dropped_from_clean_by_V0_hat_zero": n_mev_clean - len(clean),
        "note": (
            "V0_hat==0 (arb_direction=='no_trade_band') exclusion is this script's own necessary, "
            "disclosed construction decision -- see module docstring, decision 1. It is applied "
            "on TOP of mev_panel.json's own S5/S6 attrition (has_n_proxy, has_paid_proposer, "
            "gas_frac>=0.10), not instead of it."
        ),
    }
    return full, clean, attrition


# ==================================================================================================
# S9.3 -- context-only diagnostics: CoverageRate (swept-alpha envelope), rho_N (Spearman), and
# the full 25-point alpha-grid sweep (for context, demonstrating S9.3's own disclosed near-
# vacuity at the grid's upper end with real numbers rather than mere assertion).
# ==================================================================================================

def section_9_3(clean_rows: list[dict]) -> dict:
    if not clean_rows:
        return {"note": "clean panel empty -- S9.3 diagnostics not computable", "coverage_rate": None, "rho_N": None}

    n_in = 0
    per_event = []
    for r in clean_rows:
        N = r["n_proxy"]
        lo = p_agg(N, ALPHA_LO)
        hi = p_agg(N, ALPHA_HI)
        inside = lo <= r["observed_share"] <= hi
        n_in += int(inside)
        per_event.append({
            "block": r["block"], "n_proxy": N, "observed_share": r["observed_share"],
            "envelope_lo_alpha1.001": lo, "envelope_hi_alpha1e4": hi, "inside_envelope": inside,
        })
    coverage_rate = n_in / len(clean_rows)

    ns = [r["n_proxy"] for r in clean_rows]
    shares = [r["observed_share"] for r in clean_rows]
    if len(clean_rows) >= 3:
        rho, pval = spearmanr(ns, shares)
        rho_N = {"rho": float(rho), "p_value": float(pval), "n": len(clean_rows)}
    else:
        rho_N = {"rho": None, "p_value": None, "n": len(clean_rows), "note": "too few clean events for Spearman"}

    alpha_sweep = []
    for a in ALPHA_GRID:
        vals = [r["observed_share"] <= p_agg(r["n_proxy"], a) for r in clean_rows]
        alpha_sweep.append({
            "alpha": float(a),
            "frac_observed_share_le_Pagg_N_alpha": float(np.mean(vals)),
            "mean_Pagg_N_alpha_over_panel": float(np.mean([p_agg(r["n_proxy"], a) for r in clean_rows])),
        })

    return {
        "coverage_rate": coverage_rate,
        "coverage_rate_n_inside": n_in,
        "coverage_rate_n_total": len(clean_rows),
        "coverage_rate_per_event": per_event,
        "rho_N": rho_N,
        "alpha_grid_sweep_context_only": alpha_sweep,
        "disclosed_near_vacuity_note": (
            "P_agg(N,1e4) is near 1 for every real N_proxy in this panel (min real N_proxy="
            f"{min(ns)}, at which P_agg(N,1e4) = {p_agg(min(ns), ALPHA_HI):.9f}) -- the envelope's "
            "upper edge is near-vacuous exactly as S9.3 pre-registered it would be; CoverageRate's "
            "real information comes almost entirely from the lower edge (S1.3's own alpha-free "
            "bound), which is why Resid/T, not CoverageRate, is the primary statistic (S9.1)."
        ),
    }


# ==================================================================================================
# S10 decision rule.
# ==================================================================================================

def decide(T: dict, Tall: dict, n_clean: int, n_full: int, preflight_all_pass: bool,
           n_total_qualifying_real: int) -> dict:
    reasons = {"refuting": [], "confirming": [], "ambiguous": [], "not_run": []}

    if not preflight_all_pass:
        reasons["not_run"].append("preflight gate (V-EVENT, V-RELAY, V-BOOT/V-BOOT2) did not all PASS")
        return {"verdict": "NOT_RUN", "reasons": reasons, "precedence_note": PRECEDENCE_NOTE}
    if n_total_qualifying_real < NOT_RUN_FLOOR_TOTAL_QUALIFYING:
        reasons["not_run"].append(f"fewer than {NOT_RUN_FLOOR_TOTAL_QUALIFYING} total qualifying events in the real window")
        return {"verdict": "NOT_RUN", "reasons": reasons, "precedence_note": PRECEDENCE_NOTE}

    t_lo, t_hi = T["ci_95"]
    tall_lo, tall_hi = Tall["ci_95"]

    # --- REFUTING (S10.2, "any of") -- checked FIRST, per this script's own disclosed precedence
    # decision (see PRECEDENCE_NOTE below): S9.2's own text frames a T_all-driven REFUTING result
    # as "stronger, not weaker" evidence than T alone, which only makes sense as an OVERRIDE over
    # an otherwise-CONFIRMING-looking clean-panel read, not as a tiebreak checked only after
    # CONFIRMING has already been ruled out.
    if t_hi is not None and t_hi < -EFFECT_SIZE_FLOOR:
        reasons["refuting"].append(
            f"S10.2(1): clean-panel T's 95% CI upper bound ({t_hi:.4f}) < -{EFFECT_SIZE_FLOOR}"
        )
    if tall_hi is not None and tall_hi < 0:
        reasons["refuting"].append(
            f"S10.2(2): full-panel T_all's 95% CI upper bound ({tall_hi:.4f}) < 0 -- per S9.2, "
            "treated as STRONGER evidence than (1) alone, since S6's whole-block-conflation bias "
            "runs upward (favors CONFIRMING), so even the biased-upward statistic failing the "
            "floor cannot be explained by that bias."
        )
    if reasons["refuting"]:
        return {"verdict": "REFUTING", "reasons": reasons, "precedence_note": PRECEDENCE_NOTE}

    # --- CONFIRMING (S10.1, "all of")
    confirming_ok = True
    if t_lo is not None and t_lo >= -EFFECT_SIZE_FLOOR:
        reasons["confirming"].append(f"S10.1(1) satisfied: clean-panel T's 95% CI lower bound ({t_lo:.4f}) >= -{EFFECT_SIZE_FLOOR}")
    else:
        confirming_ok = False
        reasons["confirming"].append(f"S10.1(1) NOT satisfied: clean-panel T's 95% CI lower bound ({t_lo}) < -{EFFECT_SIZE_FLOOR}")

    sign_agree = (T["sign"] == Tall["sign"]) or T["sign"] == 0 or Tall["sign"] == 0
    if sign_agree:
        reasons["confirming"].append(f"S10.1(2) satisfied: sign agreement (T sign={T['sign']}, T_all sign={Tall['sign']})")
    else:
        confirming_ok = False
        reasons["confirming"].append(f"S10.1(2) NOT satisfied: sign disagreement (T sign={T['sign']}, T_all sign={Tall['sign']})")

    if n_clean >= CLEAN_PANEL_FLOOR and n_full >= FULL_PANEL_FLOOR:
        reasons["confirming"].append(f"S10.1(3) satisfied: panel size clean={n_clean}>={CLEAN_PANEL_FLOOR}, full={n_full}>={FULL_PANEL_FLOOR}")
    else:
        confirming_ok = False
        reasons["confirming"].append(f"S10.1(3) NOT satisfied: panel size clean={n_clean}, full={n_full}")

    reasons["confirming"].append("S10.1(4) satisfied: V-EVENT, V-RELAY, V-BOOT2 all PASS (preflight_results_v2.json)")

    if confirming_ok:
        return {"verdict": "CONFIRMING", "reasons": reasons, "precedence_note": PRECEDENCE_NOTE}

    # --- AMBIGUOUS (S10.3, catch-all + named cases)
    if T["sign"] != Tall["sign"] and T["sign"] != 0 and Tall["sign"] != 0:
        reasons["ambiguous"].append("T and T_all disagree in sign")
    if t_lo is not None and t_hi is not None and t_lo < -EFFECT_SIZE_FLOOR <= t_hi and t_hi >= 0:
        reasons["ambiguous"].append("clean-panel T's CI spans both >=0 and <-0.05 territory without excluding either")
    if n_clean < CLEAN_PANEL_FLOOR:
        reasons["ambiguous"].append(f"clean-panel size ({n_clean}) under the S10 admissibility floor ({CLEAN_PANEL_FLOOR})")
    if not reasons["ambiguous"]:
        reasons["ambiguous"].append("does not meet all S10.1 CONFIRMING conditions and does not meet any S10.2 REFUTING condition (S10.3 catch-all)")
    return {"verdict": "AMBIGUOUS", "reasons": reasons, "precedence_note": PRECEDENCE_NOTE}


PRECEDENCE_NOTE = (
    "preregistration.md S10 lists CONFIRMING (S10.1) before REFUTING (S10.2) before AMBIGUOUS "
    "(S10.3) but does not literally state an evaluation ORDER for a real CI that could "
    "satisfy S10.1's clean-panel condition while ALSO satisfying S10.2's full-panel condition "
    "(a real possibility given the two panels' disclosed bias asymmetry, S9.2). This script's "
    "own, disclosed procedural decision: REFUTING is checked FIRST and, if triggered, overrides "
    "an otherwise-satisfied CONFIRMING read -- because S9.2's own text ('a REFUTING result via "
    "T_all is treated as stronger, not weaker, evidence') only has force as an override, not as "
    "a tiebreak reached after CONFIRMING has already been accepted. This precedence choice is "
    "stated here explicitly so it can be audited, not left implicit in code."
)


# ==================================================================================================
# S12 -- robustness arms. All 5 arms are reported for CONTEXT ONLY (S13: none may upgrade a
# verdict). Arms 2 and 4 are fully local recomputations over the already-fetched real panel.
# Arm 3 needs a small fresh live fetch (2 relays x the real 84-event panel). Arms 1 and 5 need
# V0_hat/N_proxy/Paid_proposer/gas_frac for REAL blocks this project's committed panels never
# downloaded before -- fetched here via the SAME already-written, already-verified per-event
# functions from build_v0_hat.py/build_n_proxy.py/build_paid_proposer.py (imported, not
# reimplemented), with disk caching so a repeat run does not re-fetch already-real data.
# ==================================================================================================

def _load_extra_cache() -> dict:
    if EXTRA_CACHE_PATH.exists():
        return json.loads(EXTRA_CACHE_PATH.read_text())
    return {}


def _save_extra_cache(cache: dict) -> None:
    EXTRA_CACHE_PATH.write_text(json.dumps(_jsonify(cache), indent=2))


def fetch_downstream_for_blocks(block_rows: list[dict], lib, cache: dict, label: str = "") -> dict:
    """block_rows: list of candidate_detail-shaped dicts (block, P_prev, P_peak, P_end, move_pct,
    revert_pct, n_swaps, is_qualifying). Returns {str(block): merged_record} for every requested
    block, using `cache` (mutated in place, block-number-keyed) to skip already-fetched blocks.
    Three sequential stages (V0_hat, N_proxy, Paid_proposer+gas_frac), each internally
    parallelized (ThreadPoolExecutor, 10 workers) -- mirrors build_v0_hat.py/build_n_proxy.py/
    build_paid_proposer.py's own proven pattern, just applied to a caller-supplied block list."""
    to_fetch = [r for r in block_rows if str(r["block"]) not in cache]
    print(f"  [downstream:{label}] {len(block_rows)} requested, {len(to_fetch)} not yet cached")
    if not to_fetch:
        return {str(r["block"]): cache[str(r["block"])] for r in block_rows}

    t0 = time.time()
    v0_results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(bv0.compute_v0_hat_for_event, lib, r): r["block"] for r in to_fetch}
        n = 0
        for fut in as_completed(futs):
            b = futs[fut]
            v0_results[b] = fut.result()
            n += 1
            if n % 20 == 0 or n == len(to_fetch):
                print(f"    [{label}] V0_hat {n}/{len(to_fetch)} ({time.time()-t0:.1f}s)")

    detail_by_block = {r["block"]: r for r in to_fetch}
    np_results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(bnp.process_event, b, detail_by_block[b]): b for b in detail_by_block}
        n = 0
        for fut in as_completed(futs):
            b = futs[fut]
            np_results[b] = fut.result()
            n += 1
            if n % 20 == 0 or n == len(to_fetch):
                print(f"    [{label}] N_proxy {n}/{len(to_fetch)} ({time.time()-t0:.1f}s)")

    def _pp(b):
        npe = np_results[b]
        block_hash = npe.get("block_hash")
        block_gas_used = npe.get("block_gas_used")
        if block_hash is None or block_gas_used is None:
            return {"block": b, "error": "no block_hash/block_gas_used", "paid_proposer_wei": None, "gas_frac": None}
        try:
            pp = bpp._fetch_paid_proposer(b, block_hash)
        except Exception as e:  # noqa: BLE001
            pp = {"paid_proposer_wei": None, "error": f"paid_proposer: {e}"}
        try:
            gf = bpp._fetch_gas_frac(b, block_gas_used)
        except Exception as e:  # noqa: BLE001
            gf = {"gas_frac": None, "error": f"gas_frac: {e}"}
        out = {"block": b}
        out.update(pp)
        out.update(gf)
        return out

    pp_results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(_pp, b): b for b in np_results}
        n = 0
        for fut in as_completed(futs):
            b = futs[fut]
            pp_results[b] = fut.result()
            n += 1
            if n % 20 == 0 or n == len(to_fetch):
                print(f"    [{label}] Paid_proposer+gas_frac {n}/{len(to_fetch)} ({time.time()-t0:.1f}s)")

    for r in to_fetch:
        b = r["block"]
        v0e = v0_results.get(b, {})
        npe = np_results.get(b, {})
        ppe = pp_results.get(b, {})
        n_proxy = npe.get("n_proxy")
        has_n_proxy = n_proxy is not None and not npe.get("no_relay_data", True)
        paid_wei = ppe.get("paid_proposer_wei")
        has_paid_proposer = paid_wei is not None
        gas_frac = ppe.get("gas_frac")
        in_full_panel = bool(has_n_proxy and has_paid_proposer)
        in_clean_panel = bool(in_full_panel and gas_frac is not None and gas_frac >= GAS_FRAC_CLEAN_THRESHOLD)
        merged = {
            "block": b, "slot": npe.get("slot"),
            "block_timestamp_utc": v0e.get("block_timestamp_utc") or npe.get("block_timestamp_utc"),
            "P_prev": r.get("P_prev"), "P_peak": r.get("P_peak"), "P_end": r.get("P_end"),
            "move_pct": r.get("move_pct"), "revert_pct": r.get("revert_pct"),
            "L_real": v0e.get("L_real"), "P_ext_binance": v0e.get("P_ext_binance"),
            "V0_hat_usd": v0e.get("V0_hat_usd"), "arb_direction": v0e.get("arb_direction"),
            "n_proxy": n_proxy, "no_relay_data": npe.get("no_relay_data"),
            "paid_proposer_eth": ppe.get("paid_proposer_eth"), "paid_proposer_wei": paid_wei,
            "gas_frac": gas_frac, "n_distinct_event_txs": ppe.get("n_distinct_event_txs"),
            "in_full_panel_mev": in_full_panel, "in_clean_panel_mev": in_clean_panel,
            "has_n_proxy": has_n_proxy, "has_paid_proposer": has_paid_proposer,
        }
        v0_ok = merged["V0_hat_usd"] is not None and merged["V0_hat_usd"] > 0
        merged["v0_hat_zero_or_missing"] = not v0_ok
        if v0_ok and merged["paid_proposer_eth"] is not None and merged["P_ext_binance"] is not None and n_proxy is not None and n_proxy >= 1:
            paid_usd = merged["paid_proposer_eth"] * merged["P_ext_binance"]
            observed_share = paid_usd / merged["V0_hat_usd"]
            lb = lower_bound(n_proxy)
            merged["paid_proposer_usd"] = paid_usd
            merged["observed_share"] = observed_share
            merged["lower_bound"] = lb
            merged["resid"] = observed_share - lb
            merged["resid_computable"] = True
        else:
            merged["resid_computable"] = False
            merged["paid_proposer_usd"] = None
            merged["observed_share"] = None
            merged["lower_bound"] = None
            merged["resid"] = None
        cache[str(b)] = merged

    _save_extra_cache(cache)
    print(f"  [downstream:{label}] done in {time.time()-t0:.1f}s, cache now has {len(cache)} blocks total")
    return {str(r["block"]): cache[str(r["block"])] for r in block_rows}


# --- Arm 2: reference-price sensitivity (local, no live fetch) ---

def arm2_reference_price(joined: list[dict], lib, days: list[str]) -> dict:
    alt_rows = []
    for r in joined:
        P_prev, P_peak, L = r["P_prev"], r["P_peak"], r["L_real"]
        alt_v0 = float(lib.cpmm_arb_profit(P_prev, P_peak, GAMMA, L)) if (P_prev is not None and P_peak is not None and L is not None) else None
        row = dict(r)
        row["V0_hat_usd_alt_ref_peak"] = alt_v0
        v0_ok = alt_v0 is not None and alt_v0 > 0
        if v0_ok and r["paid_proposer_eth"] is not None and r["P_ext_binance"] is not None and r["n_proxy"] is not None and r["n_proxy"] >= 1:
            # Paid_proposer's ETH->USD conversion is KEPT at the real Binance close (S6's own
            # construction, unrelated to which reference price feeds V0_hat's own formula) --
            # disclosed, not silently changed alongside V0_hat's own P_ext substitution.
            paid_usd = r["paid_proposer_eth"] * r["P_ext_binance"]
            observed_share = paid_usd / alt_v0
            lb = lower_bound(r["n_proxy"])
            row["resid"] = observed_share - lb
            row["resid_computable"] = True
        else:
            row["resid_computable"] = False
            row["resid"] = None
        alt_rows.append(row)

    full_alt = [r for r in alt_rows if r["in_full_panel_mev"] and r["resid_computable"]]
    clean_alt = [r for r in alt_rows if r["in_clean_panel_mev"] and r["resid_computable"]]
    T = bootstrap_stat(clean_alt, days, seed_offset=200)
    Tall = bootstrap_stat(full_alt, days, seed_offset=201)
    n_v0_zero_alt = sum(1 for r in alt_rows if alt_rows and r.get("V0_hat_usd_alt_ref_peak") == 0.0)
    return {
        "description": "S12 arm 2: V0_hat recomputed using P(b_peak) instead of Binance as P_ext (S4/S11 venue-basis sensitivity). Paid_proposer's USD conversion is unchanged (still Binance).",
        "n_full_panel": len(full_alt), "n_clean_panel": len(clean_alt),
        "n_no_trade_band_under_alt_ref": n_v0_zero_alt,
        "T": T, "T_all": Tall,
    }


# --- Arm 3: relay-set sensitivity (small live fetch: 2 relays x 84 events) ---

def _fetch_n_proxy_2relay(slot) -> dict:
    relay_names = ("flashbots", "ultrasound")
    builder_union: set[str] = set()
    per_relay = {}
    for name in relay_names:
        base = fmd.RELAYS[name]
        try:
            status, body, raw = bnp._retry(fmd._get, f"{base}/relay/v1/data/bidtraces/builder_blocks_received?slot={slot}")
        except Exception as e:  # noqa: BLE001
            per_relay[name] = {"error": str(e), "n_distinct_builders": 0}
            continue
        if isinstance(body, list):
            builders = {b["builder_pubkey"] for b in body}
            builder_union |= builders
            per_relay[name] = {"n_bid_records": len(body), "n_distinct_builders": len(builders)}
        else:
            per_relay[name] = {"n_bid_records": 0, "n_distinct_builders": 0}
    return {"n_proxy_2relay": len(builder_union), "per_relay": per_relay}


def arm3_relay_subset(joined: list[dict], days: list[str]) -> dict:
    rows_needing = [r for r in joined if r["resid_computable"]]  # only rows with a real V0_hat/Paid_proposer already
    t0 = time.time()
    results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(_fetch_n_proxy_2relay, r["slot"]): r["block"] for r in rows_needing}
        for fut in as_completed(futs):
            b = futs[fut]
            results[b] = fut.result()
    print(f"  [arm3] fetched 2-relay N_proxy for {len(rows_needing)} events in {time.time()-t0:.1f}s")

    alt_rows = []
    for r in rows_needing:
        res = results[r["block"]]
        alt_n = res["n_proxy_2relay"]
        row = dict(r)
        row["n_proxy_2relay"] = alt_n
        if alt_n >= 1:
            lb = lower_bound(alt_n)
            row["resid"] = r["observed_share"] - lb  # SAME observed_share (V0_hat/Paid_proposer unchanged)
            row["resid_computable_2relay"] = True
        else:
            row["resid_computable_2relay"] = False
            row["resid"] = None
        alt_rows.append(row)

    full_alt = [r for r in alt_rows if r["in_full_panel_mev"] and r["resid_computable_2relay"]]
    clean_alt = [r for r in alt_rows if r["in_clean_panel_mev"] and r["resid_computable_2relay"]]
    T = bootstrap_stat(clean_alt, days, seed_offset=210)
    Tall = bootstrap_stat(full_alt, days, seed_offset=211)
    n_no_relay_2 = sum(1 for r in alt_rows if not r["resid_computable_2relay"])
    return {
        "description": "S12 arm 3: N_proxy recomputed using ONLY Flashbots+Ultra Sound (the two most liquid relays), instead of the full 6-relay union. V0_hat/Paid_proposer unchanged.",
        "n_full_panel": len(full_alt), "n_clean_panel": len(clean_alt),
        "n_events_with_zero_builders_among_these_2_relays": n_no_relay_2,
        "T": T, "T_all": Tall,
    }


# --- Arm 4: gas_frac clean-panel threshold sensitivity (local, no live fetch) ---

def arm4_gas_frac_thresholds(full_panel: list[dict], days: list[str]) -> dict:
    out = {}
    for i, thr in enumerate((0.05, 0.20, 0.30)):
        sub = [r for r in full_panel if r["gas_frac"] is not None and r["gas_frac"] >= thr]
        out[str(thr)] = {"n_clean_panel": len(sub), "T": bootstrap_stat(sub, days, seed_offset=220 + i)}
    return {
        "description": "S12 arm 4: clean-panel gas_frac threshold swept over {0.05, 0.20, 0.30} instead of the primary 0.10, over the (V0_hat>0-filtered) full panel.",
        "primary_threshold_0.10_n_clean_panel_for_reference": None,  # filled by caller
        "by_threshold": out,
    }


# --- Arm 1: theta_move / theta_revert sensitivity ---

def arm1_theta_sensitivity(candidate_detail_440: list[dict], joined_kept84: list[dict],
                            dropped84_records: dict, lib, cache: dict, days: list[str]) -> dict:
    """Three combos are derivable from the ALREADY-known 440-row candidate_detail (raising
    theta_move or tightening theta_revert only SUBSETS the frozen 168-qualifying-event
    population, S3's own frozen candidate/qualifying logic proves this -- both conditions are
    monotone restrictions); one combo (theta_move=0.3%, looser than frozen) needs a fresh live
    rescan since blocks with move in [0.3%,0.5%) were never candidates under the frozen 0.5%
    gate and so were never recorded at all."""
    cd_by_block = {r["block"]: r for r in candidate_detail_440}
    kept_by_block = {r["block"]: r for r in joined_kept84}
    out = {}

    # Fixed, deterministic seed offsets per combo -- NOT Python's built-in hash() (str hashing
    # is randomized per-process by default, PYTHONHASHSEED, which would make this arm's
    # reported T/T_all silently non-reproducible across runs; this project's own convention,
    # reused everywhere else in this script, is a fixed MASTER_SEED + a fixed disclosed offset).
    SEED_OFFSETS = {
        "A": (310, 311),  # move=1.0%, revert=0.15% (frozen)
        "B": (320, 321),  # move=0.5% (frozen), revert=0.10%
        "C": (330, 331),  # move=0.5% (frozen), revert=0.25%
    }

    def build_combo(name: str, move_thr_pct: float, revert_thr_pct: float, extra_records: dict | None = None):
        qual_blocks = sorted(b for b, r in cd_by_block.items() if r["move_pct"] >= move_thr_pct and r["revert_pct"] <= revert_thr_pct)
        n_qual = len(qual_blocks)
        k = math.ceil(n_qual / EVENT_CAP_THRESHOLD) if n_qual > EVENT_CAP_THRESHOLD else 1
        kept = qual_blocks[::k]

        rows = []
        for b in kept:
            if b in kept_by_block and kept_by_block[b]["resid_computable"] is not None:
                rows.append(kept_by_block[b])
            elif extra_records and str(b) in extra_records:
                rows.append(extra_records[str(b)])
            elif str(b) in cache:
                rows.append(cache[str(b)])
            else:
                rows.append(None)  # not fetched -- disclosed below

        missing = [b for b, r in zip(kept, rows) if r is None]
        available = [r for r in rows if r is not None]
        full_c = [r for r in available if r.get("in_full_panel_mev") and r.get("resid_computable")]
        clean_c = [r for r in available if r.get("in_clean_panel_mev") and r.get("resid_computable")]
        off_t, off_tall = SEED_OFFSETS[name]
        T = bootstrap_stat(clean_c, days, seed_offset=off_t)
        Tall = bootstrap_stat(full_c, days, seed_offset=off_tall)
        return {
            "theta_move_pct": move_thr_pct, "theta_revert_pct": revert_thr_pct,
            "n_qualifying_events_real": n_qual, "cap_step_k": k, "n_kept_after_cap": len(kept),
            "n_missing_downstream_data": len(missing), "missing_blocks_sample": missing[:10],
            "n_full_panel": len(full_c), "n_clean_panel": len(clean_c),
            "T": T, "T_all": Tall,
        }

    # combo A: theta_move=1.0%, theta_revert=0.15% (frozen) -- subset of the real 168
    out["move_1.0pct_revert_0.15pct_frozen"] = build_combo("A", 1.0, 0.15)
    # combo B: theta_move=0.5% (frozen), theta_revert=0.10% -- subset of the real 168
    out["move_0.5pct_frozen_revert_0.10pct"] = build_combo("B", 0.5, 0.10)
    # combo C: theta_move=0.5% (frozen), theta_revert=0.25% -- SUPERSET of the real 168 (needs
    # the "extra" candidates with revert in (0.15%,0.25%], fetched by the caller into `cache`
    # before this function is called -- see main()).
    out["move_0.5pct_frozen_revert_0.25pct"] = build_combo("C", 0.5, 0.25)

    return out


def arm1_theta_move_loosened_live(lib, cache: dict, covered_blocks: set[int], days: list[str],
                                   joined_kept84: list[dict]) -> dict:
    """The 4th S12-arm-1 combo: theta_move=0.3% (looser than the frozen 0.5%), theta_revert=0.15%
    (frozen, unchanged). Requires a fresh LIVE rescan of the real 181-day window at the lower
    move threshold (candidates with move in [0.3%,0.5%) were never recorded under the frozen
    gate) -- reuses vevent2_validation's own already-verified streaming rule class and the
    SAME real window boundaries already found (Amendment 2 S:B2), skipping the binary-search
    step since those exact boundary blocks are already real and on record."""
    vevent2 = json.loads((RESULTS_DIR / "vevent2_results.json").read_text())
    w = vevent2["window"]
    start_block, end_block = w["start_block"], w["end_block"]

    rescan_cache_path = RESULTS_DIR / "gap_test_arm1_move0.3pct_rescan_cache.json"
    if rescan_cache_path.exists():
        cached = json.loads(rescan_cache_path.read_text())
        if cached.get("start_block") == start_block and cached.get("end_block") == end_block \
                and cached.get("theta_move") == 0.003 and cached.get("theta_revert") == 0.0015:
            print("  [arm1-live] REUSING cached rescan result (real, immutable historical block "
                  f"data -- a re-scan of the identical, already-finalized block range at the "
                  f"identical thresholds can only reproduce the same answer; "
                  f"{rescan_cache_path.name}, generated {cached.get('generated_utc')})")
            result = cached["result"]
            elapsed = cached["elapsed_seconds"]
            n_req = [cached["n_requests"]]
        else:
            result = elapsed = n_req = None
    else:
        result = elapsed = n_req = None

    if result is None:
        import vevent2_validation as vv  # noqa: E402 -- imported lazily, network-heavy
        print(f"  [arm1-live] rescanning real blocks [{start_block},{end_block}] at theta_move=0.3%, theta_revert=0.15% (frozen)...")
        t0 = time.time()
        state = vv._StreamEventRuleState(theta_move=0.003, theta_revert=0.0015)
        n_req = [0]

        def progress(cf, ct, n_logs, n_r):
            n_req[0] = n_r
            if n_r % 5 == 0:
                print(f"    [arm1-live] req#{n_r} blocks[{cf},{ct}] n_swaps_cum={state.n_swaps_total+n_logs} ({time.time()-t0:.1f}s)")

        for _, _, decoded in vv._adaptive_chunked_swap_iter(start_block, end_block, progress_cb=progress):
            state.consume_chunk(decoded)
        result = state.result()
        elapsed = time.time() - t0
        print(f"  [arm1-live] rescan done: {result['n_candidate_blocks']} candidates, {result['n_qualifying_events']} qualifying ({elapsed:.1f}s, {n_req[0]} requests)")
        rescan_cache_path.write_text(json.dumps({
            "start_block": start_block, "end_block": end_block,
            "theta_move": 0.003, "theta_revert": 0.0015,
            "generated_utc": _now_iso(), "elapsed_seconds": elapsed, "n_requests": n_req[0],
            "result": result,
        }, indent=2))

    qual_rows = [r for r in result["candidate_detail"] if r["is_qualifying"]]
    qual_rows.sort(key=lambda r: r["block"])
    n_qual = len(qual_rows)
    k = math.ceil(n_qual / EVENT_CAP_THRESHOLD) if n_qual > EVENT_CAP_THRESHOLD else 1
    kept_rows = qual_rows[::k]
    kept_blocks = [r["block"] for r in kept_rows]

    new_blocks_needed = [r for r in kept_rows if r["block"] not in covered_blocks and str(r["block"]) not in cache]
    print(f"  [arm1-live] {len(kept_blocks)} kept after cap (k={k}); {len(new_blocks_needed)} need fresh downstream fetch")

    fetched = {}
    if new_blocks_needed:
        fetched = fetch_downstream_for_blocks(new_blocks_needed, lib, cache, label="arm1-move0.3pct")

    # BUGFIX (disclosed): `cache` (results/gap_test_extra_blocks_cache.json) only ever holds
    # blocks fetched via fetch_downstream_for_blocks (the cap-dropped-84 + revert-loosened-37 +
    # any block newly discovered by THIS live rescan) -- it does NOT contain the original,
    # already-committed kept-84 panel (events_panel.json/mev_panel.json), which lives in
    # `joined_kept84` instead. A block that qualifies at theta_move=0.3% AND happens to already
    # be one of the original kept-84 must be looked up there, not (only) in `cache`, or it is
    # wrongly reported as "missing downstream data" even though its real data has been on disk
    # since detect_events.py/build_v0_hat.py/build_n_proxy.py/build_paid_proposer.py ran.
    joined_lookup = {r["block"]: r for r in joined_kept84}
    rows = []
    for b in kept_blocks:
        if b in joined_lookup:
            rows.append(joined_lookup[b])
        elif str(b) in cache:
            rows.append(cache[str(b)])
        else:
            rows.append(None)
    missing = [b for b, r in zip(kept_blocks, rows) if r is None]
    available = [r for r in rows if r is not None]
    full_c = [r for r in available if r.get("in_full_panel_mev") and r.get("resid_computable")]
    clean_c = [r for r in available if r.get("in_clean_panel_mev") and r.get("resid_computable")]
    T = bootstrap_stat(clean_c, days, seed_offset=390)
    Tall = bootstrap_stat(full_c, days, seed_offset=391)

    return {
        "theta_move_pct": 0.3, "theta_revert_pct": 0.15,
        "live_rescan_elapsed_seconds": elapsed, "live_rescan_n_requests": n_req[0],
        "n_candidate_blocks_real": result["n_candidate_blocks"],
        "n_qualifying_events_real": n_qual, "cap_step_k": k, "n_kept_after_cap": len(kept_blocks),
        "n_new_blocks_fetched_fresh": len(new_blocks_needed),
        "n_missing_downstream_data": len(missing), "missing_blocks_sample": missing[:10],
        "n_full_panel": len(full_c), "n_clean_panel": len(clean_c),
        "T": T, "T_all": Tall,
    }


# --- Arm 5: event-cap sensitivity (uncapped 168-event panel) ---

def arm5_event_cap(joined_kept84: list[dict], cache: dict, days: list[str]) -> dict:
    kept_by_block = {r["block"]: r for r in joined_kept84}
    dropped_blocks = json.loads((RESULTS_DIR / "mev_panel.json").read_text())["event_cap"]["dropped_blocks_by_cap"]
    all_rows = list(joined_kept84)
    for b in dropped_blocks:
        rec = cache.get(str(b))
        if rec is not None:
            all_rows.append(rec)

    n_found = sum(1 for b in dropped_blocks if str(b) in cache)
    full_c = [r for r in all_rows if r.get("in_full_panel_mev") and r.get("resid_computable")]
    clean_c = [r for r in all_rows if r.get("in_clean_panel_mev") and r.get("resid_computable")]
    T = bootstrap_stat(clean_c, days, seed_offset=400)
    Tall = bootstrap_stat(full_c, days, seed_offset=401)
    return {
        "description": "S12 arm 5: T/T_all recomputed over the FULL real, uncapped 168-qualifying-event population (the 84 kept by S3's frozen cap, plus the 84 the cap dropped), instead of the capped 84.",
        "n_dropped_by_cap_total": len(dropped_blocks), "n_dropped_with_downstream_data": n_found,
        "n_uncapped_full_panel": len(full_c), "n_uncapped_clean_panel": len(clean_c),
        "T_uncapped": T, "T_all_uncapped": Tall,
    }


# ==================================================================================================
# Orchestration
# ==================================================================================================

def main(run_robustness_arms: bool = True) -> dict:
    t_start = time.time()
    print("== gap_test.py: S9-S10 primary comparison (AS AMENDED) ==")

    joined, reconciliation = load_and_join()
    print(f"  joined {len(joined)} events; reconciliation exact_match={reconciliation['exact_match']}")

    full, clean, attrition = build_panels(joined)
    print(f"  final full panel n={len(full)}, final clean panel n={len(clean)}")
    print(f"  attrition: {json.dumps(attrition, indent=2)}")

    days = day_universe(AMENDED_WINDOW_START_UTC, AMENDED_WINDOW_END_UTC)
    print(f"  day universe: {len(days)} real calendar days ({days[0]} .. {days[-1]})")

    T = bootstrap_stat(clean, days, seed_offset=90)
    Tall = bootstrap_stat(full, days, seed_offset=91)
    print(f"  T (clean, primary):  point={T['point_estimate']:.4f}  ci95={T['ci_95']}  ci90={T['ci_90_vboot2_level']}  n={T['n_events']}")
    print(f"  T_all (full):        point={Tall['point_estimate']:.4f}  ci95={Tall['ci_95']}  ci90={Tall['ci_90_vboot2_level']}  n={Tall['n_events']}")

    resid_median_clean = float(np.median([r["resid"] for r in clean])) if clean else None
    share_median_clean = float(np.median([r["observed_share"] for r in clean])) if clean else None
    extra_diagnostics = {
        "note": (
            "T's point estimate is the SAMPLE MEAN of Resid(e) (S9.1's own literal 'mean'), which "
            "this real panel's own extreme right skew (a handful of near-zero-V0_hat denominators "
            "blowing up observed_share) makes very different from the panel's MEDIAN -- both "
            "reported here for honesty, not to substitute one for the frozen statistic."
        ),
        "clean_panel_resid_median": resid_median_clean,
        "clean_panel_observed_share_median": share_median_clean,
        "clean_panel_observed_share_min": float(min(r["observed_share"] for r in clean)) if clean else None,
        "clean_panel_observed_share_max": float(max(r["observed_share"] for r in clean)) if clean else None,
        "clean_panel_n_events_observed_share_lt_1": sum(1 for r in clean if r["observed_share"] < 1) if clean else None,
        "top_5_observed_share_drivers": sorted(
            [{"block": r["block"], "V0_hat_usd": r["V0_hat_usd"], "paid_proposer_usd": r["paid_proposer_usd"], "observed_share": r["observed_share"]} for r in clean],
            key=lambda x: -x["observed_share"],
        )[:5] if clean else [],
    }

    s93 = section_9_3(clean)
    print(f"  CoverageRate={s93['coverage_rate']}  rho_N={s93['rho_N']}")

    preflight = json.loads((RESULTS_DIR / "preflight_results_v2.json").read_text())
    preflight_pass = bool(preflight["all_four_checks_pass"])
    n_total_qualifying_real = 168  # vevent2_results.json / Amendment 2 S:B2, cited not re-derived

    decision = decide(T, Tall, len(clean), len(full), preflight_pass, n_total_qualifying_real)
    print(f"  VERDICT: {decision['verdict']}")
    for k, v in decision["reasons"].items():
        if v:
            print(f"    {k}: {v}")

    out = {
        "script": "gap_test.py", "prereg_sections": "9-10, AS AMENDED (Amendment 1 window/V-BOOT2, Amendment 2 live re-validation)",
        "generated_utc": _now_iso(),
        "reconciliation": reconciliation,
        "attrition": attrition,
        "day_universe": {"start": days[0], "end": days[-1], "n_days": len(days)},
        "bootstrap_config": {"n_boot": N_BOOT_PRIMARY, "block_len_days": BLOCK_LEN_DAYS_CHOSEN, "master_seed": MASTER_SEED,
                              "note": "block_len_days=1 is V-BOOT2's own chosen block length (Amendment 1 S:A5); ci_95 is S10's own literal text, ci_90 is the level V-BOOT2 actually calibrated -- see module docstring decision 2."},
        "primary": {"T_clean_panel": T, "T_all_full_panel": Tall},
        "extra_diagnostics_not_part_of_frozen_rule": extra_diagnostics,
        "section_9_3_context_only": s93,
        "preflight_gate": {"source": "results/preflight_results_v2.json", "all_four_checks_pass": preflight_pass,
                            "individual_verdicts": preflight["individual_verdicts"]},
        "decision": decision,
        "effect_size_floor": EFFECT_SIZE_FLOOR,
        "admissibility_floors": {"clean_panel_floor": CLEAN_PANEL_FLOOR, "full_panel_floor": FULL_PANEL_FLOOR,
                                  "not_run_floor_total_qualifying": NOT_RUN_FLOOR_TOTAL_QUALIFYING},
    }
    _write("gap_test_results.json", out)
    print(f"  wrote partial results/gap_test_results.json ({time.time()-t_start:.1f}s so far)")

    if not run_robustness_arms:
        return out

    # ==============================================================================================
    # S12 robustness arms
    # ==============================================================================================
    print("\n== S12 robustness arms ==")
    print("  loading p14_lib at runtime (git show, unmerged branch -- S14's own explicit mechanism)...")
    lib, _src = bv0._load_p14_lib_at_runtime()

    arms: dict = {}

    print("  -- arm 2 (reference price, local) --")
    arms["arm2_reference_price"] = arm2_reference_price(joined, lib, days)

    print("  -- arm 4 (gas_frac thresholds, local) --")
    a4 = arm4_gas_frac_thresholds(full, days)
    a4["primary_threshold_0.10_n_clean_panel_for_reference"] = len(clean)
    arms["arm4_gas_frac_thresholds"] = a4

    print("  -- arm 3 (relay subset, live: 2 relays x real panel) --")
    try:
        arms["arm3_relay_subset"] = arm3_relay_subset(joined, days)
    except Exception as e:  # noqa: BLE001
        arms["arm3_relay_subset"] = {"error": f"{type(e).__name__}: {e}"}
    _write("gap_test_results.json", {**out, "robustness_arms_S12": arms})

    # --- Arms 1 (three free combos) + 5: need real downstream data for the 84 cap-dropped
    # blocks and the ~37 "extra" (move>=0.5%, revert in (0.15%,0.25%]) blocks, per module
    # docstring. Cached to results/gap_test_extra_blocks_cache.json.
    print("  -- preparing arm 1 (theta sweep, free combos) + arm 5 (event cap) real block set --")
    vevent2 = json.loads((RESULTS_DIR / "vevent2_results.json").read_text())
    candidate_detail_440 = vevent2["candidate_detail"]
    mev_panel = json.loads((RESULTS_DIR / "mev_panel.json").read_text())
    dropped_blocks = set(mev_panel["event_cap"]["dropped_blocks_by_cap"])
    kept_blocks = set(r["block"] for r in joined)

    extra_37_rows = [r for r in candidate_detail_440
                      if r["move_pct"] >= 0.5 and 0.15 < r["revert_pct"] <= 0.25]
    dropped_84_rows = [r for r in candidate_detail_440 if r["block"] in dropped_blocks]
    print(f"  dropped-by-cap real blocks: {len(dropped_84_rows)}; revert-loosening 'extra' real blocks: {len(extra_37_rows)}")

    cache = _load_extra_cache()
    try:
        fetch_downstream_for_blocks(dropped_84_rows + extra_37_rows, lib, cache, label="arm1+arm5-batch")
    except Exception as e:  # noqa: BLE001
        print(f"  [WARN] downstream fetch for arm1/arm5 batch raised {type(e).__name__}: {e} -- proceeding with whatever is cached")
        _save_extra_cache(cache)

    print("  -- arm 5 (event cap) --")
    try:
        arms["arm5_event_cap"] = arm5_event_cap(joined, cache, days)
    except Exception as e:  # noqa: BLE001
        arms["arm5_event_cap"] = {"error": f"{type(e).__name__}: {e}"}
    _write("gap_test_results.json", {**out, "robustness_arms_S12": arms})

    print("  -- arm 1 (theta sweep, 3 free combos) --")
    try:
        arms["arm1_theta_sensitivity_free_combos"] = arm1_theta_sensitivity(
            candidate_detail_440, joined, {str(r["block"]): cache.get(str(r["block"])) for r in dropped_84_rows}, lib, cache, days,
        )
    except Exception as e:  # noqa: BLE001
        arms["arm1_theta_sensitivity_free_combos"] = {"error": f"{type(e).__name__}: {e}"}
    _write("gap_test_results.json", {**out, "robustness_arms_S12": arms})

    print("  -- arm 1 (theta_move=0.3%, live rescan) --")
    covered_blocks = kept_blocks | dropped_blocks | set(r["block"] for r in extra_37_rows)
    try:
        arms["arm1_theta_move_0.3pct_live"] = arm1_theta_move_loosened_live(lib, cache, covered_blocks, days, joined)
    except Exception as e:  # noqa: BLE001
        arms["arm1_theta_move_0.3pct_live"] = {"error": f"{type(e).__name__}: {e}", "note": "NOT COMPUTED -- see error"}

    out["robustness_arms_S12"] = arms
    _write("gap_test_results.json", out)
    print(f"\nTotal elapsed: {time.time()-t_start:.1f}s")
    print(f"FINAL VERDICT: {decision['verdict']}")
    return out


if __name__ == "__main__":
    main()
