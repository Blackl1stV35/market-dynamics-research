"""
Second-referee pass (2026-09-25, branch ...-r2) -- deterministic checks and real-data hygiene.  Fresh code,
tiny memory, no simulation.  Descriptive / arithmetic only; nothing here tests Theorem L1.

Part A  Proposition 3 two-point pairs.  The data law depends on (alpha_j(u), C_j(u)) only through
        d_j(u) = C_j(u) d^{alpha_j(u)}.  Check (i) the pairing as originally written (up-shift partner:
        (alpha, C=1) vs (alpha + kappa0/theta, C=exp(-kappa0))) and (ii) the MIRROR pairing (down-shift
        partner: (alpha, C=exp(-kappa0)) vs (alpha - kappa0/theta, C=1)) give identical d_j, and record
        what each requires of the class (alpha <= 1, C in [exp(-kappa0), 1]).  The corner member
        (alpha=1, C=1) has NO partner inside the class in either direction.
Part B  Proposition 2a table: theta * B = log(sinh x / x), x = theta*s*h, versus the quadratic x^2/6 and the
        linear x, to make explicit that the admissible window (theta*B = O(1)) is x = O(1), i.e.
        h = O(1/(theta*s)) for any non-constant linear (hence smooth) path -- Holder exponent 1, not 2.
Part C  Hygiene for the corrected crypto panels (V1/V2) of Experiment 4b: duplicate timestamps, zero-volume
        and trades<=1 cells, non-positive prices, exactly-zero-return shares per column (V2 universe), and
        the count of windows in which one day supplies > 30% of some direction's window sum of squares
        (V1 and V2, from the stored diagnostic JSON).
Part D  Independent re-implementation (this script's own code, not exp4b's functions; same agent, same data files) of the
        V1 and V2 window statistics that the second referee listed as "not checked": rank-1 minus rank-2 spread, Pearson
        correlation of rank-1 and rank-2, top-6 largest row squared norms, single largest day per direction, plus the
        max abs difference of all window alphahat values against results/p24_exp4b_gap_artefact_diagnostic.json.
"""
import glob
import json
import os

import numpy as np
import pandas as pd

OUT = "results/p24_r2_check_deterministic_and_hygiene.json"
DATA_DIR = r"D:\market-dynamics-research\data\crypto_xsec_vision\spot_1d"


def part_a():
    rows = []
    for d in [300.0, 3000.0, 1e6]:
        th = np.log(d)
        for k0 in [0.25, 0.5, 1.0]:
            a = 0.6
            up_lhs = 1.0 * d ** a
            up_rhs = np.exp(-k0) * d ** (a + k0 / th)
            a1 = 1.0
            dn_lhs = np.exp(-k0) * d ** a1
            dn_rhs = 1.0 * d ** (a1 - k0 / th)
            rows.append({
                "d": d, "kappa0": k0,
                "up_pair_rel_diff_d_j": float(abs(up_lhs - up_rhs) / up_lhs),
                "mirror_pair_rel_diff_d_j_at_alpha1": float(abs(dn_lhs - dn_rhs) / dn_lhs),
                "mirror_partner_alpha_1": float(a1 - k0 / th),
                "up_pair_at_alpha1_needs_alpha": float(1.0 + k0 / th),
                "down_pair_at_corner_needs_C": float(np.exp(k0)),
            })
    return rows


def part_b():
    out = []
    for x in [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]:
        tb = np.log(np.sinh(x) / x)
        out.append({"x": x, "theta_times_B": float(tb), "quadratic_x2_over_6": x * x / 6.0,
                    "linear_x": x, "ratio_to_quadratic": float(tb / (x * x / 6.0)), "ratio_to_linear": float(tb / x)})
    return out


def load_prices_and_flags():
    raw = {}
    dup = {}
    flags = {}
    for f in sorted(glob.glob(os.path.join(DATA_DIR, "*.csv"))):
        sym = os.path.basename(f)[:-4]
        try:
            df = pd.read_csv(f, usecols=["open_time_ms", "close", "volume", "trades"])
        except Exception:
            continue
        if len(df) < 100:
            continue
        dup[sym] = int(df.duplicated("open_time_ms").sum())
        df = df.drop_duplicates("open_time_ms").set_index("open_time_ms").sort_index()
        raw[sym] = df
    return raw, dup


def part_c():
    raw, dup = load_prices_and_flags()
    gmax = max(df.index.max() for df in raw.values())
    cut = pd.Timestamp("2022-01-01").value // 10**6
    sel = [k for k, df in raw.items() if df.index.min() <= cut and df.index.max() >= gmax - 5 * 86400000]
    close = pd.DataFrame({k: raw[k]["close"] for k in sel})
    close = close[close.index >= cut]
    vol = pd.DataFrame({k: raw[k]["volume"] for k in sel}).reindex(close.index)
    trd = pd.DataFrame({k: raw[k]["trades"] for k in sel}).reindex(close.index)
    holed = sorted(c for c in close.columns if close[c].isna().any())
    v2 = [c for c in close.columns if c not in holed]
    P = close[v2]
    idx = pd.to_datetime(P.index, unit="ms")
    span = np.diff(idx.values).astype("timedelta64[D]").astype(int)
    res = {
        "n_selected_symbols": len(sel), "symbols_with_holes": holed, "V2_n_symbols": len(v2),
        "V2_price_rows": int(len(P)), "V2_all_consecutive_days": bool((span == 1).all()),
        "duplicate_open_time_rows_dropped_in_selected_files": int(sum(dup[s] for s in sel)),
        "V2_zero_volume_cells": int((vol[v2] == 0).sum().sum()),
        "V2_trades_le_1_cells": int((trd[v2] <= 1).sum().sum()),
        "V2_nonpositive_price_cells": int((P <= 0).sum().sum()),
        "V2_nan_volume_or_trades_cells": int(vol[v2].isna().sum().sum() + trd[v2].isna().sum().sum()),
    }
    ret = np.log(P.values[1:] / P.values[:-1])
    zero_share = (ret == 0).mean(0)
    order = np.argsort(-zero_share)
    tr = trd[v2].values[1:]
    vl = vol[v2].values[1:]
    top = []
    for j in order[:12]:
        z = ret[:, j] == 0
        top.append({"symbol": v2[j], "share_exact_zero_return": float(zero_share[j]), "n_zero_days": int(z.sum()),
                    "min_trades_on_zero_days": (int(tr[z, j].min()) if z.any() else None),
                    "min_volume_on_zero_days": (float(vl[z, j].min()) if z.any() else None)})
    res["V2_n_columns_with_ge_2pct_exact_zero_returns"] = int((zero_share >= 0.02).sum())
    res["V2_n_columns_with_gt_1pct_exact_zero_returns"] = int((zero_share > 0.01).sum())
    res["V2_min_trades_on_any_exact_zero_return_day"] = int(np.nanmin(np.where(ret == 0, tr, np.nan)))
    res["V2_min_volume_on_any_exact_zero_return_day"] = float(np.nanmin(np.where(ret == 0, vl, np.nan)))
    res["V2_top12_exact_zero_return_columns"] = top
    res["V2_total_exact_zero_return_share"] = float((ret == 0).mean())
    # single-day dominance counts from the stored diagnostic
    j = json.load(open("results/p24_exp4b_gap_artefact_diagnostic.json"))
    for name in ["V1_rows", "V2_rows"]:
        ok = [r for r in j[name] if not r.get("skipped")]
        n_gt = sum(1 for r in ok if max(r["max_single_day_share_by_direction"]) > 0.30)
        res[name + "_windows_total"] = len(j[name])
        res[name + "_windows_used"] = len(ok)
        res[name + "_windows_with_a_single_day_above_0.30"] = n_gt
        res[name + "_max_single_day_share"] = float(max(max(r["max_single_day_share_by_direction"]) for r in ok))
    P_v1_inner = close.dropna(axis=0, how="any")
    return res, P, P_v1_inner


def _windows_stats(Z, dates, d, min_rows, R=4, win=182, step=30):
    """Whole-sample SVD directions of the standardised panel Z; calendar windows [c-91d, c+90d] every 30 days
    starting 91 days after the first return date; windows with fewer than min_rows returns are skipped."""
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    Y = Z @ Vt[:R].T
    Y2 = Y ** 2
    out, share_rows, day_share = [], [], None
    c = dates[0] + pd.Timedelta(days=win // 2)
    while c + pd.Timedelta(days=win // 2 - 1) <= dates[-1]:
        lo, hi = c - pd.Timedelta(days=win // 2), c + pd.Timedelta(days=win // 2 - 1)
        rows = np.where((dates >= lo) & (dates <= hi))[0]
        if len(rows) < min_rows:
            out.append({"date": str(c.date()), "skipped": True})
        else:
            a = np.log(Y2[rows].mean(0)) / np.log(d)
            share = (Y2[rows].max(0) / Y2[rows].sum(0))
            out.append({"date": str(c.date()), "T_eff": int(len(rows)), "alpha_by_direction": a.tolist(),
                        "alpha_sorted_desc": sorted(a.tolist(), reverse=True), "max_share": float(share.max())})
        c = c + pd.Timedelta(days=step)
    return out, Y2, Z


def part_d(P_v2, P_v1_inner):
    j = json.load(open("results/p24_exp4b_gap_artefact_diagnostic.json"))
    res = {}
    for name, P, key, min_rows in (("V2", P_v2, "V2_rows", int(0.8 * 182)), ("V1", P_v1_inner, "V1_rows", int(0.8 * 182))):
        dts = pd.to_datetime(P.index, unit="ms")
        span = np.diff(dts.values).astype("timedelta64[D]").astype(int)
        ret = np.log(P.values[1:] / P.values[:-1])
        rdates = dts[1:]
        keep = span == 1
        ret, rdates = ret[keep], rdates[keep]
        Z = (ret - ret.mean(0)) / ret.std(0)
        d = Z.shape[1]
        rows, Y2, _ = _windows_stats(Z, rdates, d, min_rows)
        used = [r for r in rows if not r.get("skipped")]
        a1 = np.array([r["alpha_sorted_desc"][0] for r in used]); a2 = np.array([r["alpha_sorted_desc"][1] for r in used])
        ref = j[key]
        assert len(ref) == len(rows), (name, len(ref), len(rows))
        diffs = []
        for r, q in zip(rows, ref):
            assert bool(r.get("skipped")) == bool(q.get("skipped")), (name, r["date"])
            if not r.get("skipped"):
                diffs.append(np.max(np.abs(np.array(r["alpha_by_direction"]) - np.array(q["alpha_by_direction"]))))
        ss = (Z ** 2).sum(1)
        top6 = np.argsort(-ss)[:6]
        wd = Y2.sum(0)
        top_day = [{"direction": int(k + 1), "date": str(rdates[int(np.argmax(Y2[:, k]))].date()),
                    "share_of_whole_sample_SS": float(Y2[:, k].max() / wd[k])} for k in range(Y2.shape[1])]
        res[name] = {
            "shape": [int(Z.shape[0]), int(d)], "n_windows_total": len(rows), "n_windows_used": len(used),
            "max_abs_diff_alpha_vs_stored_json": float(np.max(diffs)),
            "rank1_minus_rank2_min_median_max": [float((a1 - a2).min()), float(np.median(a1 - a2)), float((a1 - a2).max())],
            "rank1_range": [float(a1.min()), float(a1.max())], "rank2_range": [float(a2.min()), float(a2.max())],
            "pearson_rank1_rank2": float(np.corrcoef(a1, a2)[0, 1]),
            "windows_with_single_day_share_gt_0.30": int(sum(1 for r in used if r["max_share"] > 0.30)),
            "max_row_sumsq_over_median": float(ss.max() / np.median(ss)),
            "top6_row_sumsq_days": [(str(rdates[k].date()), float(ss[k]), float(Z[k].mean())) for k in top6],
            "top_day_by_direction": top_day,
        }
    return res


def main():
    hyg, P_v2, P_v1 = part_c()
    out = {"partA_prop3_pairs": part_a(), "partB_ramp_theta_B": part_b(), "partC_hygiene": hyg,
           "partD_independent_recompute_V1_V2": part_d(P_v2, P_v1)}
    json.dump(out, open(OUT, "w"), indent=1)
    for nm, v in out["partD_independent_recompute_V1_V2"].items():
        print("PartD", nm, {k: v[k] for k in v if k not in ("top_day_by_direction",)})
        print("PartD", nm, "top_day_by_direction", v["top_day_by_direction"])
    print(json.dumps(out["partA_prop3_pairs"][:3], indent=1))
    for r in out["partB_ramp_theta_B"]:
        print(r)
    c = out["partC_hygiene"]
    for k, v in c.items():
        if k != "V2_top12_exact_zero_return_columns":
            print(k, v)
    for t in c["V2_top12_exact_zero_return_columns"]:
        print(t)
    print("max rel diff over all Part A pairs:",
          max(max(r["up_pair_rel_diff_d_j"], r["mirror_pair_rel_diff_d_j_at_alpha1"]) for r in out["partA_prop3_pairs"]))


if __name__ == "__main__":
    main()
